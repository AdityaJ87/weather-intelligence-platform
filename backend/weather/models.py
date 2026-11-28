
from django.db import models


class WeatherRecord(models.Model):

    PERIOD_TYPE_CHOICES = [
        ("monthly", "Monthly"),
        ("seasonal", "Seasonal"),
        ("annual", "Annual"),
    ]

    year = models.PositiveSmallIntegerField()

    period = models.CharField(
        max_length=10,
        help_text="Month, season, or annual period (e.g. jan, win, ann)."
    )

    period_type = models.CharField(
        max_length=10,
        choices=PERIOD_TYPE_CHOICES
    )

    value = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    parameter = models.CharField(
        max_length=20,
        default="Tmax"
    )

    timescale = models.CharField(
        max_length=20,
        default="date"
    )

    region = models.CharField(
        max_length=50,
        default="UK"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "weather_records"

        ordering = ["year", "period"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "year",
                    "period",
                    "parameter",
                    "timescale",
                    "region",
                ],
                name="unique_weather_observation"
            )
        ]

        indexes = [
            models.Index(
                fields=["year", "period_type"],
                name="weather_year_type_idx"
            ),
            models.Index(
                fields=["parameter", "region"],
                name="weather_param_region_idx"
            ),
        ]

    def __str__(self):
        return (
            f"{self.parameter} - {self.region} - "
            f"{self.period} {self.year}: {self.value}"
        )
