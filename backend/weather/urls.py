
from django.urls import path

from .views import (
    WeatherRecordListView,
    WeatherYearView,
    WeatherSummaryView,
)

urlpatterns = [
    path(
        "",
        WeatherRecordListView.as_view(),
        name="weather-list",
    ),

    path(
        "year/<int:year>/",
        WeatherYearView.as_view(),
        name="weather-by-year",
    ),

    path(
        "summary/",
        WeatherSummaryView.as_view(),
        name="weather-summary",
    ),
]
