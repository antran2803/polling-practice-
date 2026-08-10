from django.core.management.base import BaseCommand

from packages.models import Package, SyncRun


class Command(BaseCommand):
    help = "Hiển thị trạng thái package và lần sync gần nhất"

    def handle(self, *args, **options):
        self.stdout.write("\nPACKAGES")
        self.stdout.write("id | ref_id | code | price | status | signature đầu")
        for package in Package.objects.all():
            self.stdout.write(
                f"{package.id} | {package.ref_id} | {package.code} | "
                f"{package.price} | {package.status} | "
                f"{package.content_signature[:10]}"
            )

        latest = SyncRun.objects.first()
        self.stdout.write("\nLATEST SYNC")
        if latest is None:
            self.stdout.write("Chưa có lần sync nào")
            return
        self.stdout.write(
            f"status={latest.status}, received={latest.received_count}, "
            f"inserted={latest.inserted_count}, updated={latest.updated_count}, "
            f"unchanged={latest.unchanged_count}, archived={latest.archived_count}, "
            f"restored={latest.restored_count}, error={latest.error_message or '-'}"
        )
