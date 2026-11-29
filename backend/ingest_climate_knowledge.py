
from weather_rag.services.ingestion_service import ingest_document

MET_OFFICE_URL = (
    "https://www.metoffice.gov.uk/research/climate/maps-and-data/"
    "uk-and-regional-series"
)

documents = [
    {
        "title": "UK Met Office Climate Dataset Overview",
        "source_type": "met_office",
        "source_uri": MET_OFFICE_URL,
        "metadata": {
            "category": "dataset_overview",
            "source": "UK Met Office",
        },
        "content": """
UK Met Office Historical Climate Dataset Overview

The UK Met Office publishes historical climate observations through
its UK and regional climate series.

The climate series provides historical observations for the United
Kingdom and its constituent regions. The dataset used by this project
contains the regions UK, England, Scotland and Wales.

The project retrieves historical climate data from Met Office text
dataset files. The application processes these records and stores
them in a structured weather database.

The application supports five climate parameters:
maximum temperature (Tmax), minimum temperature (Tmin), mean
temperature (Tmean), rainfall and sunshine duration.

The application supports annual, monthly and seasonal analysis.

Important interpretation note:
Historical coverage can differ between parameters, regions and
period types. Users should check the available date range before
comparing datasets. The application should not assume that every
parameter has identical historical coverage.

The original data provider is the UK Met Office. The application
is a separate data processing, storage and visualization layer.
        """,
    },
    {
        "title": "UK Climate Parameters and Definitions",
        "source_type": "met_office",
        "source_uri": MET_OFFICE_URL,
        "metadata": {
            "category": "climate_parameters",
            "units": {
                "temperature": "degrees Celsius",
                "rainfall": "millimetres",
                "sunshine": "hours",
            },
        },
        "content": """
UK Climate Parameters and Definitions

The application supports five climate parameters.

1. Tmax - Maximum temperature.
Represents the maximum temperature observation for the relevant
climate reporting period. Unit: degrees Celsius (°C).

2. Tmin - Minimum temperature.
Represents the minimum temperature observation for the relevant
climate reporting period. Unit: degrees Celsius (°C).

3. Tmean - Mean temperature.
Represents the mean temperature for the relevant climate reporting
period. Unit: degrees Celsius (°C).

4. Rainfall.
Represents recorded rainfall for the reporting period.
Unit: millimetres (mm).

5. Sunshine.
Represents recorded sunshine duration for the reporting period.
Unit: hours.

Temperature values must be interpreted in degrees Celsius.
Rainfall values must be interpreted in millimetres.
Sunshine values must be interpreted in hours.

These parameters measure different aspects of climate and should
not be compared directly with one another.

When answering a question, always identify the parameter and its
unit. Do not describe rainfall in temperature units or sunshine
duration in millimetres.
        """,
    },
    {
        "title": "UK Climate Regional Coverage",
        "source_type": "met_office",
        "source_uri": MET_OFFICE_URL,
        "metadata": {
            "category": "regional_coverage",
            "regions": ["UK", "England", "Scotland", "Wales"],
        },
        "content": """
UK Climate Regional Coverage

The application supports four regional selections:

1. UK - United Kingdom aggregate.
2. England - England regional series.
3. Scotland - Scotland regional series.
4. Wales - Wales regional series.

Regional climate observations allow users to compare climate
characteristics across the supported geographical areas.

Regional comparisons should use the same climate parameter,
reporting period and date range wherever possible.

For example, a comparison of rainfall should compare rainfall
values for England, Scotland, Wales and the UK over the same
period.

The UK aggregate and individual regional series represent
different geographical scopes. They should not be treated as
interchangeable.

The application uses the region field to filter climate records.
        """,
    },
    {
        "title": "Climate Temporal Structure and Period Types",
        "source_type": "project_doc",
        "source_uri": None,
        "metadata": {
            "category": "temporal_structure",
            "period_types": ["annual", "monthly", "seasonal"],
        },
        "content": """
Climate Temporal Structure in the Weather Intelligence Platform

The application supports three reporting period types.

1. Annual:
Annual records represent climate observations for a calendar year.
The annual period code used by the application is ann.

2. Monthly:
Monthly records represent climate observations for individual
calendar months. The application uses month names as period values.

3. Seasonal:
Seasonal records represent climate observations grouped by season.
The application uses the following codes:

win - Winter
spr - Spring
sum - Summer
aut - Autumn

The database stores the year, period, period_type, value,
parameter, timescale and region for weather observations.

Users can filter records by year range, parameter, region,
period type and period.

A valid climate comparison should use compatible reporting
periods. Annual observations should not be mixed with monthly
or seasonal observations without an explicit aggregation method.
        """,
    },
    {
        "title": "Climate Units and Data Interpretation Guide",
        "source_type": "project_doc",
        "source_uri": None,
        "metadata": {
            "category": "data_interpretation",
        },
        "content": """
Climate Units and Data Interpretation Guide

The weather intelligence platform uses the following units:

Temperature:
Tmax, Tmin and Tmean are measured in degrees Celsius (°C).

Rainfall:
Rainfall is measured in millimetres (mm).

Sunshine:
Sunshine duration is measured in hours.

Interpreting climate statistics:

Average:
An average summarizes values over a specified collection of
records. Always state the parameter, region and date range.

Minimum:
The minimum is the lowest value within the selected records.

Maximum:
The maximum is the highest value within the selected records.

Trend:
A trend describes how a climate variable changes over time.
A trend should be calculated from an appropriate time series
and should not be inferred from only two isolated observations.

Regional comparison:
Compare equivalent parameters and reporting periods across
regions. State the units and date range in the result.

Historical extremes:
An extreme value should be described together with its
parameter, region, reporting period and year.

Do not claim that a value is a historical record unless the
available dataset coverage has been checked.
        """,
    },
    {
        "title": "Weather Intelligence Platform Data Limitations",
        "source_type": "project_doc",
        "source_uri": None,
        "metadata": {
            "category": "data_limitations",
        },
        "content": """
Data Limitations and Interpretation Rules

The Weather Intelligence Platform processes historical climate
observations obtained from UK Met Office climate datasets.

Important limitations:

1. Historical coverage may vary by parameter, region and
reporting period.

2. Missing observations must not be treated as zero.

3. A comparison should use a consistent date range and
compatible reporting periods.

4. The UK aggregate and individual regional observations
represent different geographical scopes.

5. A correlation or trend does not automatically establish
causation.

6. Annual, monthly and seasonal values have different
temporal meanings.

7. Numerical answers should be calculated from the application's
weather database using its climate analytics functions.

8. Explanatory answers should use relevant retrieved
documentation when available.

9. If the available data does not support a conclusion,
the assistant should clearly state that limitation.

10. The AI assistant should never invent missing observations,
historical extremes, source references or numerical statistics.

The RAG knowledge base provides explanatory context.
The structured weather database remains the source for
numerical climate calculations.
        """,
    },
]

print("\nStarting UK Climate Knowledge Base ingestion...\n")

successful = 0
skipped = 0
failed = 0

for item in documents:
    try:
        result = ingest_document(
            title=item["title"],
            content=item["content"],
            source_type=item["source_type"],
            source_uri=item["source_uri"],
            metadata=item["metadata"],
            chunk_size=1000,
            overlap=150,
        )

        if result["created"]:
            successful += 1
            status = "INGESTED"
        else:
            skipped += 1
            status = "ALREADY EXISTS"

        print(
            f"[{status}] {item['title']} | "
            f"Chunks: {result['chunk_count']}"
        )

    except Exception as exc:
        failed += 1
        print(f"[FAILED] {item['title']}: {exc}")

print("\n========== INGESTION SUMMARY ==========")
print("New documents:", successful)
print("Skipped documents:", skipped)
print("Failed documents:", failed)

from weather_rag.models import KnowledgeDocument, DocumentChunk

print(
    "Total RAG documents:",
    KnowledgeDocument.objects.using("rag").count()
)
print(
    "Total RAG chunks:",
    DocumentChunk.objects.using("rag").count()
)
print("=======================================\n")
