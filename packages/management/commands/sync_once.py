from django.core.management.base import BaseCommand

from packages.services import synchronize_shop_packages


class Command(BaseCommand):
    help = "Chạy một lần đồng bộ để quan sát kết quả"

    def handle(self, *args, **options):
        result = synchronize_shop_packages()
        self.stdout.write(self.style.SUCCESS(str(result)))
