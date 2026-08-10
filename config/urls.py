from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("mock-shop/", include("mock_shop.urls")),
    path("api/", include("packages.urls")),
]
