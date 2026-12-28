from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("atlas.urls")),
    path("api/learn/", include("learn.urls")),
]
