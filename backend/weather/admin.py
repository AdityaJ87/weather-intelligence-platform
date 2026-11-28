
from django.contrib import admin
from .models import WeatherRecord


@admin.register(WeatherRecord)
class WeatherRecordAdmin(admin.ModelAdmin):

    list_display = (
        "year",
        "period",
        "period_type",
        "value",
        "parameter",
        "timescale",
        "region",
    )

    list_filter = (
        "year",
        "period_type",
        "parameter",
        "region",
    )

    search_fields = (
        "period",
        "parameter",
        "region",
    )

    ordering = ("-year", "period")

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_per_page = 50
