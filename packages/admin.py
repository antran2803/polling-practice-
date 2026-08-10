from django.contrib import admin

from .models import Package, SyncRun


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("id", "ref_id", "code", "name", "price", "status", "synced_at")
    list_filter = ("status", "source_status")
    search_fields = ("ref_id", "code", "name")


@admin.register(SyncRun)
class SyncRunAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "status",
        "started_at",
        "received_count",
        "inserted_count",
        "updated_count",
        "archived_count",
    )
    list_filter = ("status",)
