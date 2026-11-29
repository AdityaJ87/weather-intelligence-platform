# UK Climate Intelligence

A historical climate data analysis platform built with Python, Django, Django REST Framework, and JavaScript. The platform ingests climate observations published by the UK Met Office, parses and validates source datasets, stores structured records, and presents interactive annual, monthly, and seasonal climate analysis.

**Live application:** [UK Climate Intelligence Dashboard](https://weather-intelligence-platform-irtm.onrender.com/)

**GitHub repository:** [weather-intelligence-platform](https://github.com/AdityaJ87/weather-intelligence-platform)

**Data source:** [UK Met Office — UK and regional climate series](https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series)

---

## System Architecture

![Climate Data Intelligence Platform Architecture](docs/screenshots/architecture.png)

The application follows a data pipeline architecture:

1. UK Met Office climate datasets are retrieved from the official source.
2. A dataset catalog manages supported parameters and regions.
3. A fixed-width parser converts source text files into normalized CSV records.
4. Django management commands validate and import observations.
5. Relational databases store structured climate records.
6. Django REST Framework exposes filtered datasets and statistical summaries.
7. The frontend retrieves API data and renders interactive visualizations.

## Dashboard Preview

### Overview

![UK Climate Intelligence dashboard overview](docs/screenshots/dashboard-overview.png)

### Annual Rainfall Trends

![Annual rainfall trends for England](docs/screenshots/rainfall-annual-trends.png)

### Monthly and Seasonal Rainfall Analysis

![Monthly and seasonal rainfall analysis for England](docs/screenshots/rainfall-monthly-seasonal.png)

---

## Features

- Five climate parameters: maximum temperature (`Tmax`), minimum temperature (`Tmin`), mean temperature (`Tmean`), rainfall, and sunshine duration.
- Four supported regions: United Kingdom, England, Scotland, and Wales.
- Historical climate observations spanning different periods depending on the parameter and region.
- Automated downloading of UK Met Office climate datasets.
- Fixed-width text parsing and normalized CSV generation.
- Missing-value handling without replacing missing observations with zero.
- Relational database storage with uniqueness constraints for climate observations.
- MySQL support for local development and PostgreSQL support for production.
- Django REST APIs for metadata, filtering, pagination, year-specific observations, and statistical summaries.
- Interactive dashboard with dynamic parameter labels, units, year ranges, KPIs, and charts.
- Responsive frontend interface.

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.12, Django |
| API | Django REST Framework |
| Database | MySQL (local development), PostgreSQL (production on Neon) |
| Data processing | Pandas, Requests |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Configuration | python-dotenv, environment variables |
| Deployment | Render, Gunicorn, WhiteNoise |
| Database connectivity | mysqlclient, psycopg, dj-database-url |
| Version control | Git, GitHub |

## Supported Datasets

The platform supports five climate parameters across four UK regions.

| Parameter | Description | Unit | Records per region |
|---|---|---|---:|
| `Tmax` | Maximum temperature | °C | 2,426 |
| `Tmin` | Minimum temperature | °C | 2,426 |
| `Tmean` | Mean temperature | °C | 2,426 |
| `Rainfall` | Rainfall | mm | 3,242 |
| `Sunshine` | Sunshine duration | hours | 1,984 |

**Dataset coverage:**

- Parameters: 5
- Regions: 4
- Parameter-region combinations: 20
- Total imported observations: 50,016
- Missing observations skipped during parsing: 100

Historical coverage differs by parameter:

- Temperature datasets begin in 1884.
- Rainfall datasets begin in 1836.
- Sunshine datasets begin in 1910.

The current source datasets extend to 2026. Actual year coverage depends on the selected parameter and region.

## Project Structure

```text
weather-intelligence-platform/
│
├── backend/
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── ...
│   │
│   ├── manage.py
│   │
│   └── weather/
│       ├── management/
│       │   └── commands/
│       │       ├── import_weather.py
│       │       └── import_all_weather.py
│       │
│       ├── migrations/
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       └── tests.py
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── index.html
│
├── scripts/
│   ├── config.py
│   ├── data_parser.py
│   ├── dataset_catalog.py
│   ├── download_all_datasets.py
│   ├── metoffice_client.py
│   ├── parse_all_datasets.py
│   └── main.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   └── screenshots/
│       ├── architecture.png
│       ├── dashboard-overview.png
│       ├── rainfall-annual-trends.png
│       └── rainfall-monthly-seasonal.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Data Pipeline

The platform processes climate datasets through the following stages.

1. **Dataset catalog:** Defines supported climate parameters, timescale, and geographical regions.
2. **Download:** Retrieves the source text files from the UK Met Office.
3. **Parse:** Reads the fixed-width source layout and generates normalized CSV files.
4. **Validate:** Handles blank and `---` values as missing observations.
5. **Import:** Loads processed observations into the configured relational database through Django management commands.
6. **Serve:** Django REST Framework exposes climate observations and statistical summaries to the frontend.
7. **Visualize:** JavaScript and Chart.js render interactive climate charts and dashboard indicators.

Each normalized observation contains:

- Year
- Period
- Period type (monthly, seasonal, or annual)
- Value
- Parameter
- Timescale
- Region

The application supports MySQL for local development and PostgreSQL for production deployment. Database-specific upsert handling is implemented in the bulk import command.

## Getting Started

### Prerequisites

- Python 3.12
- MySQL Server for local development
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

Create a private `.env` file in the project root using `.env.example` as a template.

Configure the Django secret key and local MySQL database connection values using the variable names expected by:

```text
backend/config/settings.py
```

Create the configured MySQL database before running migrations.

**Security:** Never commit `.env`, database passwords, or Django secret keys to version control.

### 5. Apply database migrations

From the project root:

```bash
cd backend

python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open the dashboard:

```text
http://127.0.0.1:8000/
```

## Downloading and Importing Datasets

Run the following commands from the project root with the Python environment activated.

### 1. Download source datasets

```bash
python scripts/download_all_datasets.py
```

### 2. Parse the source datasets

```bash
python scripts/parse_all_datasets.py
```

The parser generates normalized CSV files in:

```text
data/processed/
```

### 3. Import observations

Move into the backend directory:

```bash
cd backend
```

Run the bulk import command:

```bash
python manage.py import_all_weather
```

The importer loads the processed datasets into the configured database.

The `.gitignore` excludes downloaded raw and processed datasets from version control.

## REST API Documentation

The application exposes REST endpoints through Django REST Framework.

**Base URL:**

```text
/api/weather/
```

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/weather/` | List climate observations |
| GET | `/api/weather/year/<year>/` | Retrieve observations for a specific year |
| GET | `/api/weather/summary/` | Retrieve statistical summaries |
| GET | `/api/weather/metadata/` | Retrieve available parameters, regions, units, coverage, and dataset counts |

### Observation API Filters

The observation endpoint supports:

| Parameter | Description |
|---|---|
| `year` | Filter by a specific year |
| `start_year` | Filter from a starting year |
| `end_year` | Filter up to an ending year |
| `parameter` | Filter by climate parameter |
| `region` | Filter by geographical region |
| `period_type` | Filter by monthly, seasonal, or annual observations |
| `period` | Filter by a specific period |
| `timescale` | Filter by timescale |

### Summary API Filters

The summary endpoint supports:

- `year`
- `start_year`
- `end_year`
- `parameter`
- `region`
- `period_type`

### Example API Requests

Retrieve available metadata:

```http
GET /api/weather/metadata/
```

Retrieve rainfall observations for England:

```http
GET /api/weather/?parameter=Rainfall&region=England
```

Retrieve UK maximum temperature observations between 2000 and 2020:

```http
GET /api/weather/?parameter=Tmax&region=UK&start_year=2000&end_year=2020
```

Retrieve rainfall observations for 2020:

```http
GET /api/weather/year/2020/?parameter=Rainfall&region=UK
```

Retrieve annual sunshine statistics:

```http
GET /api/weather/summary/?parameter=Sunshine&region=UK&period_type=annual
```

### Pagination

List responses use Django REST Framework pagination, configured for 50 records per page.

## Deployment Architecture

The production application is deployed using:

| Component | Service |
|---|---|
| Application hosting | Render |
| Database hosting | Neon PostgreSQL |
| Application server | Gunicorn |
| Static file serving | WhiteNoise |
| Source control | GitHub |

### Production Application

[Open the deployed UK Climate Intelligence Dashboard](https://weather-intelligence-platform-irtm.onrender.com/)

### Render Configuration

**Root Directory:**

```text
Leave blank
```

**Build Command:**

```bash
pip install -r requirements.txt && python backend/manage.py collectstatic --noinput && python backend/manage.py migrate
```

**Start Command:**

```bash
gunicorn --chdir backend config.wsgi:application
```

### Environment Variables

Configure the following variables in the Render service environment settings.

| Variable | Purpose |
|---|---|
| `DJANGO_DEBUG` | Set to `False` in production |
| `DJANGO_SECRET_KEY` | Private production Django secret key |
| `DJANGO_ALLOWED_HOSTS` | Render application hostname |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | HTTPS application origin |
| `DATABASE_URL` | Neon PostgreSQL connection string |

Never include actual secret values in this documentation or commit them to GitHub.

### Deployment Process

1. Push application changes to the GitHub `main` branch.
2. Render retrieves the latest repository changes.
3. Dependencies are installed from `requirements.txt`.
4. Django static files are collected.
5. Database migrations are applied.
6. Gunicorn starts the Django application.
7. The deployed dashboard serves requests using the Neon PostgreSQL database.

**Hosting note:** The application uses Render's free web service. Free services can spin down after inactivity, so the first request after a period of inactivity may take longer to respond.

## Testing

The backend includes Django tests covering the weather API functionality.

Run the following commands from the `backend/` directory:

### Django system check

```bash
python manage.py check
```

### Run backend tests

```bash
python manage.py test weather
```

### Verified Test Results

| Test | Result |
|---|---|
| Django system check | Passed |
| Backend weather tests | 9/9 passed |
| Test database creation and cleanup | Successful |

The test suite was successfully executed in the local development environment.

Re-run checks and tests after configuring a fresh environment or changing database configuration.

## Implementation Notes

- Met Office source files use fixed-width columns. Parsing them as ordinary whitespace-separated text can misalign values.
- Missing values are not converted to zero.
- The first winter observation can be missing because winter spans calendar years.
- Historical year coverage is parameter- and region-specific and is supplied by the metadata API.
- Annual summary statistics are calculated from annual observations.
- Total observation counts include monthly, seasonal, and annual records.
- Database upsert handling accounts for MySQL and PostgreSQL differences.

## Data Attribution

Climate observations are sourced from the **UK Met Office** and its UK and regional climate series.

This is an independent software and data-analysis project. Refer to the UK Met Office for authoritative dataset definitions, updates, and records.