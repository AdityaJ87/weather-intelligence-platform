
from django.db.models import Avg, Min, Max, Count
from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WeatherRecord
from .serializers import WeatherRecordSerializer


class WeatherRecordListView(generics.ListAPIView):
    """
    GET /api/weather/

    Supports filtering by:
    year, start_year, end_year, parameter,
    region, period_type, period, timescale.
    """

    serializer_class = WeatherRecordSerializer

    def get_queryset(self):
        queryset = WeatherRecord.objects.all()

        year = self.request.query_params.get("year")
        start_year = self.request.query_params.get("start_year")
        end_year = self.request.query_params.get("end_year")

        parameter = self.request.query_params.get("parameter")
        region = self.request.query_params.get("region")
        period_type = self.request.query_params.get("period_type")
        period = self.request.query_params.get("period")
        timescale = self.request.query_params.get("timescale")

        if year:
            queryset = queryset.filter(year=year)

        if start_year:
            queryset = queryset.filter(year__gte=start_year)

        if end_year:
            queryset = queryset.filter(year__lte=end_year)

        if parameter:
            queryset = queryset.filter(parameter__iexact=parameter)

        if region:
            queryset = queryset.filter(region__iexact=region)

        if period_type:
            queryset = queryset.filter(
                period_type__iexact=period_type
            )

        if period:
            queryset = queryset.filter(period__iexact=period)

        if timescale:
            queryset = queryset.filter(timescale__iexact=timescale)

        return queryset.order_by("year", "period")


class WeatherYearView(generics.ListAPIView):
    """
    GET /api/weather/year/<year>/

    Returns all observations for a specific year.
    """

    serializer_class = WeatherRecordSerializer

    def get_queryset(self):
        year = self.kwargs["year"]

        queryset = WeatherRecord.objects.filter(year=year)

        return queryset.order_by("period")


class WeatherSummaryView(APIView):
    """
    GET /api/weather/summary/

    Returns statistical information for filtered records.
    """

    def get(self, request):

        queryset = WeatherRecord.objects.all()

        year = request.query_params.get("year")
        start_year = request.query_params.get("start_year")
        end_year = request.query_params.get("end_year")

        parameter = request.query_params.get("parameter")
        region = request.query_params.get("region")
        period_type = request.query_params.get("period_type")

        if year:
            queryset = queryset.filter(year=year)

        if start_year:
            queryset = queryset.filter(year__gte=start_year)

        if end_year:
            queryset = queryset.filter(year__lte=end_year)

        if parameter:
            queryset = queryset.filter(parameter__iexact=parameter)

        if region:
            queryset = queryset.filter(region__iexact=region)

        if period_type:
            queryset = queryset.filter(
                period_type__iexact=period_type
            )

        summary = queryset.aggregate(
            total_records=Count("id"),
            average_value=Avg("value"),
            minimum_value=Min("value"),
            maximum_value=Max("value"),
        )

        return Response({
            "filters": {
                "year": year,
                "start_year": start_year,
                "end_year": end_year,
                "parameter": parameter,
                "region": region,
                "period_type": period_type,
            },
            "summary": summary,
        })
