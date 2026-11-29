# UK Climate Intelligence

A historical climate data analysis platform built with Django, Django REST Framework, MySQL, and JavaScript. It ingests climate observations published by the UK Met Office, parses the source datasets, stores validated records, and presents interactive annual, monthly, and seasonal analysis.

**Data source:** [UK Met Office — UK and regional climate series](https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series)

**GitHub repository:** https://github.com/AdityaJ87/weather-intelligence-platform

## System Architecture

![Climate Data Intelligence Platform Architecture](docs/screenshots/architecture.png)

## Dashboard preview

### Overview
![UK Climate Intelligence dashboard overview](docs/screenshots/dashboard-overview.png)

### Annual rainfall trends
![Annual rainfall trends for England](docs/screenshots/rainfall-annual-trends.png)

### Monthly and seasonal rainfall analysis
![Monthly and seasonal rainfall analysis for England](docs/screenshots/rainfall-monthly-seasonal.png)

## Features

- Five climate parameters: maximum temperature (`Tmax`), minimum temperature (`Tmin`), mean temperature (`Tmean`), rainfall, and sunshine duration.
- Four regions: United Kingdom, England, Scotland, and Wales.
- Historical coverage varies by parameter and region; current source datasets span 1836–2026.
- Automated download and parsing of UK Met Office fixed-width text datasets.
- Missing observations are preserved as missing rather than replaced with zero.
- MySQL storage with a uniqueness constraint for dataset observations.
- Django REST APIs for metadata, filtering, pagination, year-specific records, and statistical summaries.
- Interactive dashboard with parameter-aware units, labels, year ranges, KPIs, and charts.

## Technology stack

| Layer | Technologies |
|---|---|
| Backend | Python, Django |
| API | Django REST Framework |
| Database | MySQL |
| Data processing | Pandas, Requests |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Configuration | python-dotenv |

## Project structure

```text
weather-intelligence-platform/
├── backend/
│   ├── config/
│   ├── manage.py
│   └── weather/
│       ├── management/commands/
│       ├── migrations/
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       └── tests.py
├── frontend/
│   ├── css/style.css
│   ├── js/app.js
│   └── index.html
├── scripts/
│   ├── config.py
│   ├── data_parser.py
│   ├── dataset_catalog.py
│   ├── download_all_datasets.py
│   ├── metoffice_client.py
│   ├── parse_all_datasets.py
│   └── main.py
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   └── screenshots/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Supported datasets

| Parameter | Description | Unit | Records per region |
|---|---|---:|---:|
| `Tmax` | Maximum temperature | °C | 2,426 |
| `Tmin` | Minimum temperature | °C | 2,426 |
| `Tmean` | Mean temperature | °C | 2,426 |
| `Rainfall` | Rainfall | mm | 3,242 |
| `Sunshine` | Sunshine duration | hours | 1,984 |

The platform currently contains **20 parameter-region datasets** across the four supported regions, with **50,016 imported observations**. Dataset coverage differs by parameter: temperature series begin in 1884, rainfall in 1836, and sunshine in 1910. The current source data extends to 2026. During parsing, 100 missing observations were skipped rather than imputed.

## Data pipeline

1. **Dataset catalog:** defines the supported parameters, timescale, and regions.
2. **Download:** retrieves the source text files from the UK Met Office.
3. **Parse:** reads the fixed-width source layout and produces normalized CSV files.
4. **Validate:** handles blank and `---` values as missing observations.
5. **Import:** loads processed observations into MySQL through Django management commands.

Each normalized observation includes the year, period, period type (monthly, seasonal, or annual), value, parameter, timescale, and region.

## Getting started

### Prerequisites

- Python 3.12
- MySQL Server
- Git
- Conda or Miniconda (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/AdityaJ87/weather-intelligence-platform.git
cd weather-intelligence-platform
```

### 2. Create and activate an environment

```bash
conda create -n climate_env python=3.12
conda activate climate_env
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a private `.env` file in the project root using `.env.example` as a template. Set the Django secret key and MySQL connection values using the variable names expected by `backend/config/settings.py`.

Create the configured MySQL database before running migrations.

**Never commit `.env` or publish database credentials.**

### 5. Apply migrations and start the server

```bash
cd backend
python manage.py migrate
python manage.py runserver
```

Open the dashboard at http://127.0.0.1:8000/.

## Downloading and importing datasets

Run these commands from the project root with the environment activated:

```bash
python scripts/download_all_datasets.py
python scripts/parse_all_datasets.py
```

Then import the processed CSV files:

```bash
cd backend
python manage.py import_all_weather
```

The `.gitignore` excludes downloaded raw and processed datasets from version control.

## REST API

Base URL: `/api/weather/`

| Endpoint | Purpose |
|---|---|
| `GET /api/weather/` | List observations |
| `GET /api/weather/year/<year>/` | Retrieve observations for a year |
| `GET /api/weather/summary/` | Retrieve statistical summaries |
| `GET /api/weather/metadata/` | Retrieve available parameters, regions, units, coverage, and dataset counts |

The observation endpoint supports `year`, `start_year`, `end_year`, `parameter`, `region`, `period_type`, `period`, and `timescale` filters.

The summary endpoint supports `year`, `start_year`, `end_year`, `parameter`, `region`, and `period_type`.

Example requests:

```text
GET /api/weather/metadata/
GET /api/weather/?parameter=Rainfall&region=England
GET /api/weather/?parameter=Tmax&region=UK&start_year=2000&end_year=2020
GET /api/weather/year/2020/?parameter=Rainfall&region=UK
GET /api/weather/summary/?parameter=Sunshine&region=UK&period_type=annual
```

List responses use Django REST Framework pagination, configured for 50 records per page.

## Testing

From the `backend/` directory:

```bash
python manage.py check
python manage.py test weather
```

The backend API test suite previously passed 9 tests. Re-run checks and tests after configuring a fresh environment and database.

## Implementation notes

- Met Office source files use fixed-width columns; parsing them as ordinary whitespace-separated text can misalign values.
- Missing values are not converted to zero.
- The first winter observation can be missing because winter spans calendar years.
- Year coverage is parameter- and region-specific and is supplied by the metadata API.
- Annual summary statistics are calculated from annual observations. Total observation counts include monthly, seasonal, and annual records.

## Data attribution

Climate observations are sourced from the **UK Met Office** and its UK and regional climate series. This is an independent software and data-analysis project. Refer to the Met Office for authoritative dataset definitions, updates, and records.


