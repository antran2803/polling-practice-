from django.http import JsonResponse

from .models import Package


def active_packages(request):
    packages = Package.objects.filter(status=Package.Status.ACTIVE).values(
        "ref_id",
        "code",
        "name",
        "price",
        "description",
        "shop_url",
        "synced_at",
    )
    return JsonResponse({"items": list(packages)})
