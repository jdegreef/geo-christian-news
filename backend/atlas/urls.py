from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("countries/", views.countries),
    path("home-photos/", views.home_photos),
    path("prayers/", views.prayers),
    path("prayers/days/", views.prayer_days),
    path("subscribe/", views.subscribe),
    path("subscribe/confirm/", views.confirm),
    path("facts/", views.facts),
    path("countries/<slug:slug>/", views.country),
    path("countries/<slug:slug>/history/", views.history),
    path("countries/<slug:slug>/children/", views.childrens_page),
    path("children/", views.childrens_pages),
    path("news/", views.news),
    path("search/", views.search),
]
