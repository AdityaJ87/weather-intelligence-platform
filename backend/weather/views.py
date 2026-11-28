
from django.db.models import Avg, Min, Max, Count

from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WeatherRecord
from .serializers import WeatherRecordSerializer


# Display metadata for supported Met Office parameters.
PARAMETER_METADATA = {
    "Tmax": {
        "label": "Maximum temperature",
        "unit": "°C",
    },
    "Tmin": {
        "label": "Minimum temperature",
        "unit": "°C",
    },
    "Tmean": {
        "label": "Mean temperature",
        "unit": "°C",
    },
    "Rainfall": {
        "label": "Rainfall",
        "unit": "mm",
    },
    "Sunshine": {
        "label": "Sunshine duration",
        "unit": "hours",
    },
}

REGION_METADATA = {
    "UK": "United Kingdom",
    "England": "England",
    "Scotland": "Scotland",
    "Wales": "Wales",
}


class WeatherMetadataView(APIView):
    """
    GET /api/weather/metadata/

    Returns available parameters, regions, dataset combinations,
    measurement units and year ranges based on database records.
    """

    def get(self, request):

        datasets = (
            WeatherRecord.objects
            .values("parameter", "region")
            .annotate(
                total_records=Count("id"),
                min_year=Min("year"),
                max_year=Max("year"),
            )
            .order_by("parameter", "region")
        )

        combinations = []
        available_parameters = set()
        available_regions = set()

        for dataset in datasets:
            parameter = dataset["parameter"]
            region = dataset["region"]

            available_parameters.add(parameter)
            available_regions.add(region)

            parameter_info = PARAMETER_METADATA.get(
                parameter,
                {
                    "label": parameter,
                    "unit": "Unknown",
                },
            )

            combinations.append({
                "parameter": parameter,
                "parameter_label": parameter_info["label"],
                "unit": parameter_info["unit"],
                "region": region,
                "region_label": REGION_METADATA.get(
                    region,
                    region,
                ),
                "total_records": dataset["total_records"],
                "year_range": {
                    "min": dataset["min_year"],
                    "max": dataset["max_year"],
                },
            })

        parameters = [
            {
                "code": code,
                "label": PARAMETER_METADATA.get(
                    code,
                    {"label": code},
                )["label"],
                "unit": PARAMETER_METADATA.get(
                    code,
                    {"unit": "Unknown"},
                )["unit"],
            }
            for code in sorted(available_parameters)
        ]

        regions = [
            {
                "code": code,
                "label": REGION_METADATA.get(code, code),
            }
            for code in sorted(available_regions)
        ]

        year_range = WeatherRecord.objects.aggregate(
            min_year=Min("year"),
            max_year=Max("year"),
        )

        return Response({
            "parameters": parameters,
            "regions": regions,
            "combinations": combinations,
            "year_range": {
                "min": year_range["min_year"],
                "max": year_range["max_year"],
            },
            "total_records": WeatherRecord.objects.count(),
            "total_datasets": len(combinations),
        })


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
