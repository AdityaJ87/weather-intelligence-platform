
from rest_framework import serializers

from .models import WeatherRecord


class WeatherRecordSerializer(serializers.ModelSerializer):

    class Meta:
        model = WeatherRecord

        fields = [
            "id",
            "year",
            "period",
            "period_type",
            "value",
            "parameter",
            "timescale",
            "region",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
