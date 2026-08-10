import uuid

from django.db import models


class SyncRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=16, choices=Status.choices)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    received_count = models.PositiveIntegerField(default=0)
    inserted_count = models.PositiveIntegerField(default=0)
    updated_count = models.PositiveIntegerField(default=0)
    unchanged_count = models.PositiveIntegerField(default=0)
    archived_count = models.PositiveIntegerField(default=0)
    restored_count = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]


class Package(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        ARCHIVED = "archived", "Archived"

    id = models.BigAutoField(primary_key=True)
    ref_id = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=100, db_index=True)
    name = models.CharField(max_length=255)
    price = models.PositiveBigIntegerField()
    description = models.TextField(blank=True)
    source_status = models.CharField(max_length=50, default="active")
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    shop_url = models.URLField(max_length=500, blank=True)
    content_signature = models.CharField(max_length=64)
    last_seen_sync_id = models.UUIDField(null=True, blank=True)
    last_seen_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    synced_at = models.DateTimeField(null=True, blank=True)
    raw_payload = models.JSONField(default=dict)

    class Meta:
        ordering = ["ref_id"]

    def __str__(self):
        return f"{self.code} ({self.ref_id})"
