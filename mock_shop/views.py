import json
import time
from pathlib import Path

from django.conf import settings
from django.http import JsonResponse


SNAPSHOT_FILE = Path(__file__).resolve().parent / "cache_snapshot.json"


def package_cache_api(request):
    expected = f"Bearer {settings.SHOP_API_TOKEN}"
    if request.headers.get("Authorization") != expected:
        return JsonResponse({"error": "unauthorized"}, status=401)

    if request.GET.get("fail") == "1":
        return JsonResponse({"error": "simulated cache failure"}, status=503)

    delay = float(request.GET.get("delay", "0"))
    if delay > 0:
        time.sleep(min(delay, 30))

    payload = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
    response = JsonResponse(
        {
            "source": "mock_shop_cache",
            "cache_ttl_seconds": 300,
            "is_full_dataset": True,
            "items": payload,
        }
    )
    response["X-Mock-Cache-TTL"] = "300"
    return response
