import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError


SNAPSHOT_FILE = Path(__file__).resolve().parents[2] / "cache_snapshot.json"

SCENARIOS = {
    1: [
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
    ],
    2: [
        {
            "id": "1001",
            "code": "SIM4G-50",
            "name": "Gói SIM4G-50",
            "price": 45000,
            "description": "Data 4G tốc độ cao",
            "status": "active",
            "shop_url": "https://shop.example/packages/1001",
        },
        {
            "id": "1003",
            "code": "VIP200",
            "name": "Gói VIP200",
            "price": 200000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1003",
        },
    ],
    3: [
        {
            "id": "1001",
            "code": "SIM4G-50",
            "name": "Gói SIM4G-50",
            "price": 45000,
            "description": "Data 4G tốc độ cao",
            "status": "active",
            "shop_url": "https://shop.example/packages/1001",
        },
        {
            "id": "1002",
            "code": "DATA100",
            "name": "Gói DATA100 trở lại",
            "price": 90000,
            "description": "Gói được khôi phục",
            "status": "active",
            "shop_url": "https://shop.example/packages/1002",
        },
        {
            "id": "1003",
            "code": "VIP200",
            "name": "Gói VIP200",
            "price": 200000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1003",
        },
    ],
    4: [
        {
            "id": "1001",
            "code": "SIM4G-50",
            "name": "Gói SIM4G-50",
            "price": 45000,
            "description": "Data 4G tốc độ cao",
            "status": "active",
            "shop_url": "https://shop.example/packages/1001",
        },
        {
            "id": "1002",
            "code": "DATA100",
            "name": "Gói DATA100 trở lại",
            "price": 90000,
            "description": "Gói được khôi phục",
            "status": "active",
            "shop_url": "https://shop.example/packages/1002",
        },
        {
            "id": "1003",
            "code": "VIP200",
            "name": "Gói VIP200",
            "price": 200000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1003",
        },
        {
            "id": "1006",
            "code": "VIP360",
            "name": "Gói VIP360",
            "price": 360000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1006",
        },
        {
            "id": "1004",
            "code": "VIP104",
            "name": "Gói VIP104",
            "price": 104000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1004",
        },
        {
            "id": "1005",
            "code": "VIP720",
            "name": "Gói VIP720",
            "price": 720000,
            "description": "Data và thoại",
            "status": "active",
            "shop_url": "https://shop.example/packages/1005",
        },
    ],
    5: [
        {
            "id": "1001",
            "code": "SIM4G-50",
            "name": "Gói SIM4G-50",
            "price": 45000,
            "description": "Data 4G tốc độ cao",
            "status": "active",
            "shop_url": "https://shop.example/packages/1001",
        },
    ],
        6: [
        {
            "id": "1001",
            "code": "SIM4G-50",
            "name": "Gói SIM4G-50",
            "price": 49000,
            "description": "Data 4G tốc độ cao",
            "status": "active",
            "shop_url": "https://shop.example/packages/1001",
        },
    ],
    
}


class Command(BaseCommand):
    help = "Đổi dữ liệu cache Shop giả lập giữa các scenario khác nhau"

    def add_arguments(self, parser):
        parser.add_argument("scenario", type=int, choices=SCENARIOS.keys())

    def handle(self, *args, **options):
        scenario = options["scenario"]
        if scenario not in SCENARIOS:
            raise CommandError("Scenario không hợp lệ")
        SNAPSHOT_FILE.write_text(
            json.dumps(SCENARIOS[scenario], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self.stdout.write(self.style.SUCCESS(f"Đã chuyển Shop cache sang scenario {scenario}"))
