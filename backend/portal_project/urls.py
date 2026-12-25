"""Root URL configuration for the Exam Portal backend."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("exam_api.urls")),
]
