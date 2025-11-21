# ui/urls.py
from django.urls import path
from .views import home_view, calendar_view

app_name = "ui"

urlpatterns = [
    path("", home_view, name="home"),
    path("calendar/", calendar_view, name="calendar"),
]