
"""
Supported Met Office climate datasets.

Only successfully downloaded and imported datasets
should be exposed as available in the dashboard.
"""

PARAMETERS = {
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

REGIONS = {
    "UK": "United Kingdom",
    "England": "England",
    "Scotland": "Scotland",
    "Wales": "Wales",
}

TIMESCALE = "date"


def get_dataset_combinations():
    """Return all configured parameter-region pairs."""

    return [
        {
            "parameter": parameter,
            "region": region,
            "timescale": TIMESCALE,
        }
        for parameter in PARAMETERS
        for region in REGIONS
    ]


def get_parameter_metadata(parameter):
    """Return display metadata for a parameter."""

    return PARAMETERS.get(parameter)


def get_region_label(region):
    """Return a readable region name."""

    return REGIONS.get(region, region)
