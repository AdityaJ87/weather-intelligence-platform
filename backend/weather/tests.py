
from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from .models import WeatherRecord


class WeatherAPITestCase(TestCase):

    @classmethod
    def setUpTestData(cls):
        records = [
            WeatherRecord(
                year=2020,
                period="jan",
                period_type="monthly",
                value=Decimal("7.50"),
                parameter="Tmax",
                timescale="date",
                region="UK",
            ),
            WeatherRecord(
                year=2020,
                period="feb",
                period_type="monthly",
                value=Decimal("8.50"),
                parameter="Tmax",
                timescale="date",
                region="UK",
            ),
            WeatherRecord(
                year=2020,
                period="ann",
                period_type="annual",
                value=Decimal("12.00"),
                parameter="Tmax",
                timescale="date",
                region="UK",
            ),
            WeatherRecord(
                year=2021,
                period="jan",
                period_type="monthly",
                value=Decimal("9.00"),
                parameter="Tmax",
                timescale="date",
                region="UK",
            ),
            WeatherRecord(
                year=2020,
                period="jan",
                period_type="monthly",
                value=Decimal("6.00"),
                parameter="Tmin",
                timescale="date",
                region="UK",
            ),
        ]

        WeatherRecord.objects.bulk_create(records)

    def setUp(self):
        self.client = APIClient()

    def test_weather_list(self):
        response = self.client.get("/api/weather/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 5)

    def test_filter_by_year(self):
        response = self.client.get(
            "/api/weather/",
            {"year": 2020}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 4)

        for record in response.data["results"]:
            self.assertEqual(record["year"], 2020)

    def test_filter_by_parameter(self):
        response = self.client.get(
            "/api/weather/",
            {"parameter": "Tmin"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_filter_by_region(self):
        response = self.client.get(
            "/api/weather/",
            {"region": "UK"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 5)

    def test_filter_by_period_type(self):
        response = self.client.get(
            "/api/weather/",
            {"period_type": "annual"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_year_endpoint(self):
        response = self.client.get(
            "/api/weather/year/2020/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 4)

    def test_summary_endpoint(self):
        response = self.client.get(
            "/api/weather/summary/"
        )

        self.assertEqual(response.status_code, 200)

        summary = response.data["summary"]

        self.assertEqual(summary["total_records"], 5)
        self.assertEqual(
            Decimal(str(summary["minimum_value"])),
            Decimal("6.00")
        )
        self.assertEqual(
            Decimal(str(summary["maximum_value"])),
            Decimal("12.00")
        )

    def test_summary_year_filter(self):
        response = self.client.get(
            "/api/weather/summary/",
            {"year": 2020}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["summary"]["total_records"],
            4
        )

    def test_invalid_year_path(self):
        response = self.client.get(
            "/api/weather/year/abcd/"
        )

        self.assertEqual(response.status_code, 404)
