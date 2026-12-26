from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("countries/", views.countries),
    path("home-photos/", views.home_photos),
    path("prayers/", views.prayers),
    path("subscribe/", views.subscribe),
    path("subscribe/confirm/", views.confirm),
    path("facts/", views.facts),
    path("countries/<slug:slug>/", views.country),
    path("countries/<slug:slug>/history/", views.history),
    path("spread/", views.spread),
    path("news/", views.news),
    path("rankings/", views.rankings),
    path("needs/", views.needs),
    path("search/", views.search),
]
