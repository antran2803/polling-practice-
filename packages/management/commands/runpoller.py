from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from packages.services import synchronize_shop_packages


class Command(BaseCommand):
    help = "Chạy APScheduler polling định kỳ, không sử dụng Queue"

    def add_arguments(self, parser):
        parser.add_argument("--seconds", type=int, help="Chu kỳ giây để demo")
        parser.add_argument("--minutes", type=int, default=5, help="Chu kỳ phút")

    def handle(self, *args, **options):
        seconds = options["seconds"]
        if seconds is not None and seconds <= 0:
            raise ValueError("--seconds phải lớn hơn 0")
        if seconds is None and options["minutes"] <= 0:
            raise ValueError("--minutes phải lớn hơn 0")

        trigger = (
            IntervalTrigger(seconds=seconds)
            if seconds is not None
            else IntervalTrigger(minutes=options["minutes"])
        )
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_job(
            synchronize_shop_packages,
            trigger=trigger,
            id="sync_shop_packages",
            max_instances=1,
            coalesce=True,
            replace_existing=True,
            next_run_time=timezone.now(),
        )

        interval_text = f"{seconds} giây" if seconds else f"{options['minutes']} phút"
        self.stdout.write(f"Poller chạy mỗi {interval_text}. Nhấn Ctrl+C để dừng.")
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown(wait=False)
