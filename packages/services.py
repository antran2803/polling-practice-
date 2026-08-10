import hashlib
import json
import logging
import threading
from contextlib import contextmanager

import requests
from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .models import Package, SyncRun


logger = logging.getLogger(__name__)
SQLITE_PROCESS_LOCK = threading.Lock()
POSTGRES_LOCK_ID = 92831001


class ShopDataError(Exception):
    pass


def create_http_session():
    retry = Retry(
        total=settings.SHOP_RETRY_TOTAL,
        connect=settings.SHOP_RETRY_TOTAL,
        read=settings.SHOP_RETRY_TOTAL,
        status=settings.SHOP_RETRY_TOTAL,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods={"GET"},
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session = requests.Session()
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def fetch_shop_packages():
    response = create_http_session().get(
        settings.SHOP_API_URL,
        headers={"Authorization": f"Bearer {settings.SHOP_API_TOKEN}"},
        timeout=(settings.SHOP_TIMEOUT_CONNECT, settings.SHOP_TIMEOUT_READ),
    )
    if response.status_code != 200:
        raise ShopDataError(f"Shop API trả HTTP {response.status_code}")

    payload = response.json()
    if payload.get("is_full_dataset") is not True:
        raise ShopDataError("Response không xác nhận là full dataset")

    items = payload.get("items")
    if not isinstance(items, list) or not items:
        raise ShopDataError("Danh sách gói rỗng hoặc sai cấu trúc")
    return items


def normalize_item(item):
    required_fields = ("id", "code", "name", "price")
    missing = [field for field in required_fields if item.get(field) in (None, "")]
    if missing:
        raise ShopDataError(f"Record thiếu field: {', '.join(missing)}")

    try:
        price = int(item["price"])
    except (TypeError, ValueError) as exc:
        raise ShopDataError(f"Giá của ref_id={item.get('id')} không hợp lệ") from exc
    if price < 0:
        raise ShopDataError(f"Giá của ref_id={item.get('id')} không được âm")

    normalized = {
        "ref_id": str(item["id"]),
        "code": str(item["code"]).strip(),
        "name": str(item["name"]).strip(),
        "price": price,
        "description": str(item.get("description", "")).strip(),
        "source_status": str(item.get("status", "active")).strip().lower(),
        "shop_url": str(item.get("shop_url", "")).strip(),
    }
    signature_input = json.dumps(
        normalized,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    normalized["content_signature"] = hashlib.sha256(
        signature_input.encode("utf-8")
    ).hexdigest()
    normalized["raw_payload"] = item
    return normalized


def normalize_all(items):
    normalized = [normalize_item(item) for item in items]
    ref_ids = [item["ref_id"] for item in normalized]
    if len(ref_ids) != len(set(ref_ids)):
        raise ShopDataError("Response có ref_id bị trùng")
    return normalized


@contextmanager
def synchronization_lock():
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(%s)", [POSTGRES_LOCK_ID])
            acquired = cursor.fetchone()[0]
        try:
            yield acquired
        finally:
            if acquired:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_unlock(%s)", [POSTGRES_LOCK_ID])
        return

    acquired = SQLITE_PROCESS_LOCK.acquire(blocking=False)
    try:
        yield acquired
    finally:
        if acquired:
            SQLITE_PROCESS_LOCK.release()


def apply_changes(items, sync_run):
    now = timezone.now()
    existing = {
        package.ref_id: package
        for package in Package.objects.filter(
            ref_id__in=[item["ref_id"] for item in items]
        )
    }
    counts = {
        "inserted": 0,
        "updated": 0,
        "unchanged": 0,
        "restored": 0,
    }

    for item in items:
        package = existing.get(item["ref_id"])
        if package is None:
            Package.objects.create(
                **item,
                status=Package.Status.ACTIVE,
                last_seen_sync_id=sync_run.id,
                last_seen_at=now,
                synced_at=now,
            )
            counts["inserted"] += 1
            continue

        was_archived = package.status == Package.Status.ARCHIVED
        content_changed = package.content_signature != item["content_signature"]

        if content_changed or was_archived:
            for field, value in item.items():
                setattr(package, field, value)
            package.status = Package.Status.ACTIVE
            package.archived_at = None
            package.synced_at = now
            counts["restored" if was_archived else "updated"] += 1
        else:
            counts["unchanged"] += 1

        package.last_seen_sync_id = sync_run.id
        package.last_seen_at = now
        package.save()

    archived_count = Package.objects.filter(status=Package.Status.ACTIVE).exclude(
        last_seen_sync_id=sync_run.id
    ).update(status=Package.Status.ARCHIVED, archived_at=now)
    counts["archived"] = archived_count
    return counts


def synchronize_shop_packages():
    sync_run = None
    with synchronization_lock() as acquired:
        if not acquired:
            logger.warning("Bỏ qua vì một lần đồng bộ khác đang chạy")
            return {"status": "skipped"}

        try:
            sync_run = SyncRun.objects.create(status=SyncRun.Status.RUNNING)
            raw_items = fetch_shop_packages()
            normalized_items = normalize_all(raw_items)

            with transaction.atomic():
                counts = apply_changes(normalized_items, sync_run)

            sync_run.status = SyncRun.Status.SUCCESS
            sync_run.finished_at = timezone.now()
            sync_run.received_count = len(normalized_items)
            sync_run.inserted_count = counts["inserted"]
            sync_run.updated_count = counts["updated"]
            sync_run.unchanged_count = counts["unchanged"]
            sync_run.archived_count = counts["archived"]
            sync_run.restored_count = counts["restored"]
            sync_run.save()
            logger.info("Đồng bộ thành công: %s", counts)
            return {"status": "success", **counts}

        except Exception as exc:
            if sync_run is not None:
                sync_run.status = SyncRun.Status.FAILED
                sync_run.finished_at = timezone.now()
                sync_run.error_message = str(exc)[:2000]
                sync_run.save()
            logger.exception("Đồng bộ thất bại; bảng package được giữ nguyên")
            return {"status": "failed", "error": str(exc)}
