from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("countries/", views.countries),
    path("prayers/", views.prayers),
    path("countries/<slug:slug>/", views.country),
    path("search/", views.search),
]
