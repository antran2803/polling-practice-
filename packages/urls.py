from django.urls import path

from .views import active_packages


urlpatterns = [
    path("packages/", active_packages, name="active-packages"),
]
