
from django.db.models import Avg, Min, Max, Count

from weather.models import WeatherRecord


# Valid values confirmed from your actual database.
VALID_PARAMETERS = {
    "Rainfall",
    "Sunshine",
    "Tmax",
    "Tmin",
    "Tmean",
}

VALID_REGIONS = {
    "UK",
    "England",
    "Scotland",
    "Wales",
}

VALID_PERIOD_TYPES = {
    "annual",
    "monthly",
    "seasonal",
}

VALID_PERIODS = {
    "annual": {"ann"},
    "monthly": {
        "jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "oct", "nov", "dec",
    },
    "seasonal": {"win", "spr", "sum", "aut"},
}

PERIOD_LABELS = {
    "ann": "Annual",
    "jan": "January",
    "feb": "February",
    "mar": "March",
    "apr": "April",
    "may": "May",
    "jun": "June",
    "jul": "July",
    "aug": "August",
    "sep": "September",
    "oct": "October",
    "nov": "November",
    "dec": "December",
    "win": "Winter",
    "spr": "Spring",
    "sum": "Summer",
    "aut": "Autumn",
}

UNITS = {
    "Tmax": "°C",
    "Tmin": "°C",
    "Tmean": "°C",
    "Rainfall": "mm",
    "Sunshine": "hours",
}

MIN_YEAR = 1836
MAX_YEAR = 2026


def _validate_filters(
    parameter,
    region=None,
    start_year=None,
    end_year=None,
    period_type=None,
    period=None,
):
    """Validate climate query arguments."""

    if parameter not in VALID_PARAMETERS:
        raise ValueError(
            f"Invalid parameter. Choose from {sorted(VALID_PARAMETERS)}."
        )

    if region is not None and region not in VALID_REGIONS:
        raise ValueError(
            f"Invalid region. Choose from {sorted(VALID_REGIONS)}."
        )

    for name, year in (
        ("start_year", start_year),
        ("end_year", end_year),
    ):
        if year is not None:
            if not isinstance(year, int) or isinstance(year, bool):
                raise ValueError(f"{name} must be an integer.")
            if not MIN_YEAR <= year <= MAX_YEAR:
                raise ValueError(
                    f"{name} must be between {MIN_YEAR} and {MAX_YEAR}."
                )

    if (
        start_year is not None
        and end_year is not None
        and start_year > end_year
    ):
        raise ValueError("start_year cannot exceed end_year.")

    if period_type is not None:
        if period_type not in VALID_PERIOD_TYPES:
            raise ValueError(
                f"Invalid period_type. Choose from {sorted(VALID_PERIOD_TYPES)}."
            )

    if period is not None:
        if period_type is None:
            raise ValueError(
                "period_type is required when period is specified."
            )

        if period not in VALID_PERIODS[period_type]:
            raise ValueError(
                f"Invalid period for {period_type}: {period}."
            )


def _base_queryset(
    parameter,
    region=None,
    start_year=None,
    end_year=None,
    period_type=None,
    period=None,
):
    """Build a validated queryset using the default weather database."""

    _validate_filters(
        parameter=parameter,
        region=region,
        start_year=start_year,
        end_year=end_year,
        period_type=period_type,
        period=period,
    )

    queryset = WeatherRecord.objects.filter(
        parameter=parameter,
        timescale="date",
    )

    if region:
        queryset = queryset.filter(region=region)

    if start_year is not None:
        queryset = queryset.filter(year__gte=start_year)

    if end_year is not None:
        queryset = queryset.filter(year__lte=end_year)

    if period_type:
        queryset = queryset.filter(period_type=period_type)

    if period:
        queryset = queryset.filter(period=period)

    return queryset


def _format_value(value):
    """Convert database Decimal values into JSON-friendly numbers."""
    return float(value) if value is not None else None


def get_climate_summary(
    parameter,
    region=None,
    start_year=None,
    end_year=None,
    period_type="annual",
    period=None,
):
    """
    Calculate climate statistics for a selected parameter.

    Returns average, minimum, maximum and record count.
    """

    queryset = _base_queryset(
        parameter=parameter,
        region=region,
        start_year=start_year,
        end_year=end_year,
        period_type=period_type,
        period=period,
    )

    result = queryset.aggregate(
        average=Avg("value"),
        minimum=Min("value"),
        maximum=Max("value"),
        total_records=Count("id"),
        first_year=Min("year"),
        last_year=Max("year"),
    )

    return {
        "tool": "climate_summary",
        "parameter": parameter,
        "unit": UNITS[parameter],
        "region": region or "All regions",
        "period_type": period_type,
        "period": PERIOD_LABELS.get(period) if period else None,
        "average": _format_value(result["average"]),
        "minimum": _format_value(result["minimum"]),
        "maximum": _format_value(result["maximum"]),
        "total_records": result["total_records"],
        "first_year": result["first_year"],
        "last_year": result["last_year"],
    }


def compare_regions(
    parameter,
    start_year=None,
    end_year=None,
    period_type="annual",
    period=None,
):
    """
    Compare climate statistics across all four regions.
    """

    queryset = _base_queryset(
        parameter=parameter,
        start_year=start_year,
        end_year=end_year,
        period_type=period_type,
        period=period,
    )

    results = (
        queryset
        .values("region")
        .annotate(
            average=Avg("value"),
            minimum=Min("value"),
            maximum=Max("value"),
            total_records=Count("id"),
        )
        .order_by("region")
    )

    comparisons = []

    for row in results:
        comparisons.append({
            "region": row["region"],
            "average": _format_value(row["average"]),
            "minimum": _format_value(row["minimum"]),
            "maximum": _format_value(row["maximum"]),
            "total_records": row["total_records"],
        })

    return {
        "tool": "regional_comparison",
        "parameter": parameter,
        "unit": UNITS[parameter],
        "period_type": period_type,
        "period": PERIOD_LABELS.get(period) if period else None,
        "regions": comparisons,
    }


def get_historical_extremes(
    parameter,
    extreme="highest",
    region=None,
    start_year=None,
    end_year=None,
    period_type="annual",
    top_n=5,
):
    """
    Retrieve highest or lowest recorded climate observations.
    """

    if extreme not in {"highest", "lowest"}:
        raise ValueError("extreme must be 'highest' or 'lowest'.")

    if not isinstance(top_n, int) or isinstance(top_n, bool):
        raise ValueError("top_n must be an integer.")

    if not 1 <= top_n <= 20:
        raise ValueError("top_n must be between 1 and 20.")

    queryset = _base_queryset(
        parameter=parameter,
        region=region,
        start_year=start_year,
        end_year=end_year,
        period_type=period_type,
    )

    ordering = "-value" if extreme == "highest" else "value"

    results = (
        queryset
        .order_by(ordering, "year", "region", "period")[:top_n]
        .values(
            "year",
            "period",
            "period_type",
            "value",
            "region",
            "parameter",
        )
    )

    observations = []

    for row in results:
        observations.append({
            "year": row["year"],
            "period": PERIOD_LABELS.get(
                row["period"], row["period"]
            ),
            "period_code": row["period"],
            "period_type": row["period_type"],
            "value": _format_value(row["value"]),
            "region": row["region"],
        })

    return {
        "tool": "historical_extremes",
        "parameter": parameter,
        "unit": UNITS[parameter],
        "extreme": extreme,
        "observations": observations,
        "returned_records": len(observations),
    }


def get_trend_series(
    parameter,
    region="UK",
    start_year=None,
    end_year=None,
    period_type="annual",
    period=None,
):
    """
    Retrieve chronological observations for climate trend analysis.

    Maximum output: 200 observations.
    """

    queryset = _base_queryset(
        parameter=parameter,
        region=region,
        start_year=start_year,
        end_year=end_year,
        period_type=period_type,
        period=period,
    )

    total_available = queryset.count()

    results = (
        queryset
        .order_by("year", "period")
        .values(
            "year",
            "period",
            "period_type",
            "value",
            "region",
        )[:200]
    )

    observations = []

    for row in results:
        observations.append({
            "year": row["year"],
            "period": PERIOD_LABELS.get(
                row["period"], row["period"]
            ),
            "period_code": row["period"],
            "value": _format_value(row["value"]),
            "region": row["region"],
        })

    return {
        "tool": "climate_trend",
        "parameter": parameter,
        "unit": UNITS[parameter],
        "region": region,
        "period_type": period_type,
        "period": PERIOD_LABELS.get(period) if period else None,
        "observations": observations,
        "returned_records": len(observations),
        "total_available": total_available,
        "truncated": total_available > 200,
    }
