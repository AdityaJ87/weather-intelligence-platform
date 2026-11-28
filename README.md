# UK Climate Intelligence

A data-driven climate analysis platform built with Django, Django REST Framework, MySQL, and JavaScript. The platform collects historical UK climate observations published by the UK Met Office, parses the source datasets, stores validated observations, and exposes them through REST APIs and an interactive dashboard.

> **Data source:** [UK Met Office — UK and regional climate series](https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series)

## Repository

GitHub: https://github.com/AdityaJ87/weather-intelligence-platform

## Features

- **Five climate parameters:** maximum temperature (`Tmax`), minimum temperature (`Tmin`), mean temperature (`Tmean`), rainfall, and sunshine duration.
- **Four geographic regions:** United Kingdom, England, Scotland, and Wales.
- **Historical coverage:** coverage varies by parameter and region. The source datasets currently span 1836–2026.
- **Data ingestion:** downloads source text files and parses their fixed-width format into structured CSV datasets.
- **Data validation:** handles missing observations without replacing them with zero values.
- **Database storage:** stores observations in MySQL with a uniqueness constraint to prevent duplicate dataset records.
- **REST API:** supports metadata, filtering, pagination, year-specific records, and statistical summaries.
- **Interactive dashboard:** displays observation counts and annual, monthly, and seasonal climate patterns with parameter-aware labels and units.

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
│   │   ├── settings.py
│   │   └── urls.py
│   ├── manage.py
│   └── weather/
│       ├── management/commands/
│       │   ├── import_weather.py
│       │   └── import_all_weather.py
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
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Data pipeline

The ingestion workflow is designed around the UK Met Office regional climate series.

1. **Select datasets:** the dataset catalog defines the supported parameters, timescale, and regions.
2. **Download source files:** the download script retrieves the corresponding Met Office text files.
3. **Parse source data:** the parser reads the fixed-width source layout and converts valid observations into a normalized CSV structure.
4. **Handle missing values:** missing source observations are skipped rather than imputed as zero.
5. **Import into MySQL:** Django management commands load the processed CSV files into the database and update existing matching observations.

The normalized observation structure contains:

| Field | Description |
|---|---|
| `year` | Observation year |
| `period_type` | Monthly, seasonal, or annual |
| `period` | Month, season, or annual period |
| `value` | Recorded climate value |
| `parameter` | Climate parameter code |
| `timescale` | Source timescale |
| `region` | Geographic region code |

### Supported parameters and units

| Parameter | Description | Unit |
|---|---|---|
| `Tmax` | Maximum temperature | °C |
| `Tmin` | Minimum temperature | °C |
| `Tmean` | Mean temperature | °C |
| `Rainfall` | Rainfall | mm |
| `Sunshine` | Sunshine duration | hours |

### Dataset validation snapshot

The current imported dataset contains **50,016 observations across 20 parameter-region datasets**.

| Parameter group | Records per region | Coverage |
|---|---:|---|
| Tmax, Tmin, Tmean | 2,426 each | 1884–2026 |
| Rainfall | 3,242 | 1836–2026 |
| Sunshine | 1,984 | 1910–2026 |

A total of 100 missing observations were skipped during parsing. Coverage and record counts can vary by parameter; use the metadata API for the current database values.

## Getting started

### Prerequisites

- Python 3.12 (the project was developed with Python 3.12)
- MySQL Server
- Git
- Anaconda or Miniconda is recommended, but not required

### 1. Clone the repository

```bash
git clone https://github.com/AdityaJ87/weather-intelligence-platform.git
cd weather-intelligence-platform
```

### 2. Create and activate the environment

Using Conda:

```bash
conda create -n climate_env python=3.12
conda activate climate_env
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a private `.env` file in the project root using `.env.example` as the template. Set the Django secret key, database name, database user, database password, database host, and database port to match your local environment and the variable names read by `backend/config/settings.py`.

**Do not commit `.env` or publish database credentials.**

Create the MySQL database configured in your `.env` file before running migrations.

### 5. Apply database migrations

From the project root:

```bash
cd backend
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

Open the dashboard at:

```text
http://127.0.0.1:8000/
```

The API is available under:

```text
http://127.0.0.1:8000/api/weather/
```

## Downloading and importing datasets

Run these commands from the **project root** with the project environment activated.

### Download all configured datasets

```bash
python scripts/download_all_datasets.py
```

### Parse downloaded datasets

```bash
python scripts/parse_all_datasets.py
```

### Import parsed datasets into MySQL

```bash
cd backend
python manage.py import_all_weather
```

The import command uses the processed CSV files generated by the parsing step. Keep downloaded source files and generated datasets out of version control; the repository `.gitignore` excludes the data directories.

## REST API

Base URL:

```text
/api/weather/
```

| Endpoint | Purpose |
|---|---|
| `GET /api/weather/` | List observations |
| `GET /api/weather/year/<year>/` | Retrieve observations for a year |
| `GET /api/weather/summary/` | Retrieve statistical summaries |
| `GET /api/weather/metadata/` | Retrieve available parameters, regions, units, coverage, and dataset counts |

### Query parameters

The observation list supports these filters:

- `year`
- `start_year`
- `end_year`
- `parameter`
- `region`
- `period_type`
- `period`
- `timescale`

The summary endpoint supports:

- `year`
- `start_year`
- `end_year`
- `parameter`
- `region`
- `period_type`

### Example requests

```text
GET /api/weather/metadata/
GET /api/weather/?parameter=Rainfall&region=England
GET /api/weather/?parameter=Tmax&region=UK&start_year=2000&end_year=2020
GET /api/weather/year/2020/?parameter=Rainfall&region=UK
GET /api/weather/summary/?parameter=Sunshine&region=UK&period_type=annual
```

List responses use Django REST Framework pagination. The configured page size is 50 records.

## Testing and validation

Run Django system checks:

```bash
cd backend
python manage.py check
```

Run the backend test suite:

```bash
python manage.py test weather
```

The backend API test suite has previously passed **9 tests**. The imported database was also validated against the expected dataset counts and year coverage described above.

For a fresh environment, rerun the checks and tests after configuring the database and applying migrations.

## Important implementation notes

- The Met Office source files use a fixed-width text layout. Parsing them as ordinary whitespace-separated files can misalign values, particularly where recent-year fields are blank.
- Missing observations are not treated as zero.
- The first winter value may be unavailable because the winter season spans calendar years.
- The available year range depends on the selected parameter and region. The dashboard obtains this information from the metadata API.
- Annual summary statistics are calculated from annual observations; the total observation count includes monthly, seasonal, and annual records.

## Data attribution

Climate observations are sourced from the **UK Met Office** and its UK and regional climate series.

This project is an independent software and data-analysis implementation. Refer to the Met Office source for dataset definitions, updates, and authoritative climate records.


