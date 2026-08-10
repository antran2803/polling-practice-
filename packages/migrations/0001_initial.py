import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="SyncRun",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("status", models.CharField(choices=[("running", "Running"), ("success", "Success"), ("failed", "Failed"), ("skipped", "Skipped")], max_length=16)),
                ("started_at", models.DateTimeField(auto_now_add=True)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
                ("received_count", models.PositiveIntegerField(default=0)),
                ("inserted_count", models.PositiveIntegerField(default=0)),
                ("updated_count", models.PositiveIntegerField(default=0)),
                ("unchanged_count", models.PositiveIntegerField(default=0)),
                ("archived_count", models.PositiveIntegerField(default=0)),
                ("restored_count", models.PositiveIntegerField(default=0)),
                ("error_message", models.TextField(blank=True)),
            ],
            options={"ordering": ["-started_at"]},
        ),
        migrations.CreateModel(
            name="Package",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("ref_id", models.CharField(max_length=100, unique=True)),
                ("code", models.CharField(db_index=True, max_length=100)),
                ("name", models.CharField(max_length=255)),
                ("price", models.PositiveBigIntegerField()),
                ("description", models.TextField(blank=True)),
                ("source_status", models.CharField(default="active", max_length=50)),
                ("status", models.CharField(choices=[("active", "Active"), ("archived", "Archived")], db_index=True, default="active", max_length=16)),
                ("shop_url", models.URLField(blank=True, max_length=500)),
                ("content_signature", models.CharField(max_length=64)),
                ("last_seen_sync_id", models.UUIDField(blank=True, null=True)),
                ("last_seen_at", models.DateTimeField(blank=True, null=True)),
                ("archived_at", models.DateTimeField(blank=True, null=True)),
                ("synced_at", models.DateTimeField(blank=True, null=True)),
                ("raw_payload", models.JSONField(default=dict)),
            ],
            options={"ordering": ["ref_id"]},
        ),
    ]
