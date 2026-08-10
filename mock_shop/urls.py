from django.urls import path

from .views import package_cache_api


urlpatterns = [
    path("api/packages/", package_cache_api, name="mock-shop-packages"),
]
