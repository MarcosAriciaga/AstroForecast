# api/urls.py
from django.urls import path
from .views import HealthView, ScoreView, CalendarView

app_name = "api"  # 👈

urlpatterns = [
    path("health", HealthView.as_view(), name="health"),
    path("score", ScoreView.as_view(), name="score"),
    path("calendar", CalendarView.as_view(), name="calendar"),
]

