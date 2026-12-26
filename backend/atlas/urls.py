from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("countries/", views.countries),
    path("home-photos/", views.home_photos),
    path("prayers/", views.prayers),
    path("prayers/days/", views.prayer_days),
    path("moments/", views.moments),
    path("subscribe/", views.subscribe),
    path("subscribe/confirm/", views.confirm),
    path("facts/", views.facts),
    path("countries/<slug:slug>/", views.country),
    path("countries/<slug:slug>/history/", views.history),
    path("spread/", views.spread),
    path("places/", views.places),
    path("regions/", views.regions),
    path("regions/<slug:slug>/", views.region),
    path("topics/", views.topics),
    path("topics/<slug:slug>/", views.topic),
    path("countries/<slug:slug>/children/", views.childrens_page),
    path("children/", views.childrens_pages),
    path("guides/", views.guides),
    path("guides/<slug:key>/", views.guide),
    path("articles/", views.articles),
    path("articles/<slug:key>/", views.article),
    path("news/", views.news),
    path("news/sources/", views.news_sources),
    path("rankings/", views.rankings),
    path("needs/", views.needs),
    path("search/", views.search),
]
