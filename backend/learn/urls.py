from django.urls import path

from . import views

urlpatterns = [
    path("", views.everything),
    path("words/", views.words),
    path("paths/<slug:key>/", views.path),
    path("courses/<slug:key>/", views.course),
    path("quizzes/<slug:key>/", views.quiz),
    path("family/<slug:key>/", views.sheet),
]
