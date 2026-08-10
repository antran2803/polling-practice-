from unittest.mock import patch

from django.test import LiveServerTestCase, TestCase, override_settings

from .models import Package, SyncRun
from .services import ShopDataError, normalize_item, synchronize_shop_packages


SCENARIO_1 = [
    {
        "id": "1001",
        "code": "SIM4G-50",
        "name": "Gói SIM4G-50",
        "price": 50000,
        "description": "Data 4G tốc độ cao",
        "status": "active",
        "shop_url": "https://shop.example/packages/1001",
    },
    {
        "id": "1002",
        "code": "DATA100",
        "name": "Gói DATA100",
        "price": 100000,
        "description": "Gói data theo tháng",
        "status": "active",
        "shop_url": "https://shop.example/packages/1002",
    },
]

SCENARIO_2 = [
    {**SCENARIO_1[0], "price": 45000},
    {
        "id": "1003",
        "code": "VIP200",
        "name": "Gói VIP200",
        "price": 200000,
        "description": "Data và thoại",
        "status": "active",
        "shop_url": "https://shop.example/packages/1003",
    },
]


class SynchronizationTests(TestCase):
    @patch("packages.services.fetch_shop_packages", return_value=SCENARIO_1)
    def test_first_sync_inserts_packages(self, _fetch):
        result = synchronize_shop_packages()

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["inserted"], 2)
        self.assertEqual(Package.objects.filter(status="active").count(), 2)

    @patch("packages.services.fetch_shop_packages")
    def test_update_insert_and_archive(self, fetch):
        fetch.return_value = SCENARIO_1
        synchronize_shop_packages()
        old_internal_id = Package.objects.get(ref_id="1002").id

        fetch.return_value = SCENARIO_2
        result = synchronize_shop_packages()

        self.assertEqual(result["updated"], 1)
        self.assertEqual(result["inserted"], 1)
        self.assertEqual(result["archived"], 1)
        self.assertEqual(Package.objects.get(ref_id="1001").price, 45000)
        archived = Package.objects.get(ref_id="1002")
        self.assertEqual(archived.id, old_internal_id)
        self.assertEqual(archived.status, "archived")

    @patch("packages.services.fetch_shop_packages")
    def test_archived_package_is_restored_with_same_internal_id(self, fetch):
        fetch.return_value = SCENARIO_1
        synchronize_shop_packages()
        old_internal_id = Package.objects.get(ref_id="1002").id

        fetch.return_value = SCENARIO_2
        synchronize_shop_packages()

        fetch.return_value = SCENARIO_1
        result = synchronize_shop_packages()

        restored = Package.objects.get(ref_id="1002")
        self.assertEqual(result["restored"], 1)
        self.assertEqual(restored.id, old_internal_id)
        self.assertEqual(restored.status, "active")
        self.assertIsNone(restored.archived_at)

    @patch(
        "packages.services.fetch_shop_packages",
        side_effect=ShopDataError("timeout giả lập"),
    )
    def test_failed_fetch_does_not_change_packages(self, _fetch):
        Package.objects.create(
            ref_id="existing",
            code="OLD",
            name="Dữ liệu đang hiển thị",
            price=1000,
            content_signature="old-signature",
            status="active",
        )

        result = synchronize_shop_packages()

        self.assertEqual(result["status"], "failed")
        self.assertEqual(Package.objects.count(), 1)
        self.assertEqual(Package.objects.get().status, "active")
        self.assertEqual(SyncRun.objects.first().status, "failed")

    def test_signature_changes_only_when_content_changes(self):
        first = normalize_item(SCENARIO_1[0])
        same_fields_different_order = normalize_item(
            dict(reversed(list(SCENARIO_1[0].items())))
        )
        changed = normalize_item({**SCENARIO_1[0], "price": 45000})

        self.assertEqual(first["content_signature"], same_fields_different_order["content_signature"])
        self.assertNotEqual(first["content_signature"], changed["content_signature"])


class ApiTests(TestCase):
    def test_brand_api_only_returns_active_packages(self):
        common = {
            "price": 1000,
            "content_signature": "signature",
        }
        Package.objects.create(
            ref_id="active",
            code="ACTIVE",
            name="Active",
            status="active",
            **common,
        )
        Package.objects.create(
            ref_id="archived",
            code="ARCHIVED",
            name="Archived",
            status="archived",
            **common,
        )

        response = self.client.get("/api/packages/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["items"]), 1)
        self.assertEqual(response.json()["items"][0]["ref_id"], "active")

    def test_mock_shop_requires_token(self):
        unauthorized = self.client.get("/mock-shop/api/packages/")
        authorized = self.client.get(
            "/mock-shop/api/packages/",
            HTTP_AUTHORIZATION="Bearer practice-token",
        )

        self.assertEqual(unauthorized.status_code, 401)
        self.assertEqual(authorized.status_code, 200)
        self.assertTrue(authorized.json()["is_full_dataset"])


class HttpIntegrationTests(LiveServerTestCase):
    def test_real_http_flow_from_mock_shop_to_database(self):
        api_url = f"{self.live_server_url}/mock-shop/api/packages/"

        with override_settings(SHOP_API_URL=api_url):
            result = synchronize_shop_packages()

        self.assertEqual(result["status"], "success")
        self.assertEqual(Package.objects.filter(status="active").count(), 2)
