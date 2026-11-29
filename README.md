# UK Climate Intelligence

A historical climate data analysis platform built with Python, Django, Django REST Framework and JavaScript. The application ingests UK Met Office climate observations, stores structured records, provides interactive annual/monthly/seasonal analysis, and includes a Gemini-powered AI assistant using retrieval-augmented generation (RAG), pgvector and database-backed climate function calling.

**Live application:** https://weather-intelligence-platform-irtm.onrender.com/

**GitHub repository:** https://github.com/AdityaJ87/weather-intelligence-platform

**Primary data source:** [UK Met Office — UK and regional climate series](https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series)

---

## Highlights

- Historical climate observations for UK, England, Scotland and Wales.
- Five parameters: maximum temperature (`Tmax`), minimum temperature (`Tmin`), mean temperature (`Tmean`), rainfall and sunshine duration.
- Annual, monthly and seasonal views with interactive Chart.js visualizations.
- Django REST API with filtering, pagination, metadata and statistical summaries.
- Gemini-powered climate assistant.
- RAG over curated Met Office/project climate documentation using Gemini embeddings and Neon PostgreSQL with pgvector.
- Gemini function calling for numerical analysis against the structured weather database.
- Separate database routing for weather observations and RAG documents.
- Render deployment with Gunicorn and WhiteNoise.

## AI Climate Assistant

The assistant combines two complementary information paths:

1. **RAG knowledge retrieval** supplies explanatory context about the dataset, climate parameters, regions, temporal structure, units, interpretation and limitations.
2. **Database-backed climate tools** calculate numerical summaries, compare regions, retrieve historical extremes and return time series from structured weather observations.

Gemini selects from an allowlist of backend functions when numerical data is needed. The backend validates arguments and executes the selected function. RAG does not replace the weather database and the vector store is not a copy of all observations.

### RAG technology

| Component | Implementation |
|---|---|
| Generation and function calling | Google Gemini API |
| Embeddings | `gemini-embedding-001` by default |
| Embedding dimensions | 768 |
| Vector database | Neon PostgreSQL + pgvector |
| Similarity | Cosine distance |
| Retrieval | Top 4 chunks in assistant endpoint |
| Ingestion | Hash-based deduplication, chunking and batched embeddings |

The repository includes `backend/ingest_climate_knowledge.py`, which ingests six curated knowledge documents. See [RAG Pipeline](docs/RAG_PIPELINE.md).

## System Architecture

![Climate Data Intelligence Platform Architecture](docs/screenshots/architecture.png)

### Data analytics path

1. Retrieve UK Met Office source datasets.
2. Parse fixed-width text files into normalized CSV records.
3. Validate values and preserve missing observations.
4. Import observations into the default relational database.
5. Expose records and summaries through Django REST Framework.
6. Render dashboard indicators and charts in the browser.

### AI assistant path

1. Receive a question at `POST /api/assistant/chat/`.
2. Embed the query with Gemini.
3. Retrieve relevant document chunks from Neon/pgvector.
4. Pass retrieved context to Gemini.
5. When required, execute validated climate functions against the default weather database.
6. Return a natural-language answer with retrieved knowledge source metadata.

See [Architecture](docs/ARCHITECTURE.md) for component-level details.

## Dashboard Preview

### Overview

![UK Climate Intelligence dashboard overview](docs/screenshots/dashboard-overview.png)

### Annual Rainfall Trends

![Annual rainfall trends for England](docs/screenshots/rainfall-annual-trends.png)

### Monthly and Seasonal Rainfall Analysis

![Monthly and seasonal rainfall analysis for England](docs/screenshots/rainfall-monthly-seasonal.png)

## Supported Climate Data

| Parameter | Description | Unit |
|---|---|---|
| `Tmax` | Maximum temperature | °C |
| `Tmin` | Minimum temperature | °C |
| `Tmean` | Mean temperature | °C |
| `Rainfall` | Rainfall | mm |
| `Sunshine` | Sunshine duration | hours |

Supported regions: `UK`, `England`, `Scotland`, `Wales`.

Supported period types:

- Annual — `ann`
- Monthly — `jan` through `dec`
- Seasonal — `win` (Winter), `spr` (Spring), `sum` (Summer), `aut` (Autumn)

The inspected project dataset contained 50,016 imported observations across 20 parameter-region combinations. Historical coverage differs by parameter and region; the API metadata endpoint reports the ranges present in the configured database. The source data is updated independently by the UK Met Office.

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.12, Django |
| REST API | Django REST Framework |
| Structured database | MySQL locally; PostgreSQL/Neon in production |
| RAG vector store | PostgreSQL/Neon, pgvector |
| AI | Google Gemini API, `google-genai` |
| Embeddings | Gemini Embedding API, 768 dimensions |
| Data processing | Pandas, Requests |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Static files / server | WhiteNoise, Gunicorn |
| Hosting | Render |
| Version control | Git, GitHub |

## Repository Structure

```text
weather-intelligence-platform/
├── backend/
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── db_routers.py
│   ├── weather/
│   │   ├── management/commands/
│   │   ├── migrations/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests.py
│   ├── weather_rag/
│   │   ├── migrations/
│   │   ├── services/
│   │   │   ├── gemini_service.py
│   │   │   ├── text_chunker.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── retrieval_service.py
│   │   │   ├── climate_tools.py
│   │   │   └── gemini_tool_service.py
│   │   ├── models.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── ingest_climate_knowledge.py
│   └── manage.py
├── frontend/
│   ├── css/
│   ├── js/
│   └── index.html
├── scripts/
│   ├── config.py
│   ├── data_parser.py
│   ├── dataset_catalog.py
│   ├── download_all_datasets.py
│   ├── metoffice_client.py
│   ├── parse_all_datasets.py
│   └── main.py
├── data/                  # downloaded/generated data; not committed
├── docs/
│   ├── screenshots/
│   ├── ARCHITECTURE.md
│   ├── RAG_PIPELINE.md
│   ├── API_REFERENCE.md
│   └── DEPLOYMENT.md
├── .env.example
├── requirements.txt
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.12
- Git
- MySQL Server for local weather data (unless using a configured PostgreSQL `DATABASE_URL`)
- PostgreSQL with pgvector for the RAG database
- Gemini API key for assistant and embedding features
- Conda/Miniconda is recommended but not required

### 1. Clone and create an environment

```bash
git clone https://github.com/AdityaJ87/weather-intelligence-platform.git
cd weather-intelligence-platform

conda create -n climate_env python=3.12
conda activate climate_env
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a private `.env` file in the repository root. Use `.env.example` for dataset download settings and configure the application variables below.

Example variable names (supply your own local values):

```dotenv
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=replace-with-a-local-secret
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=

# Default weather database: use DATABASE_URL for PostgreSQL,
# or MYSQL_* variables when DATABASE_URL is absent.
DATABASE_URL=
MYSQL_DATABASE=your_local_database
MYSQL_USER=your_mysql_user
MYSQL_PASSWORD=your_mysql_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306

# Separate PostgreSQL database with pgvector for RAG.
RAG_DATABASE_URL=postgresql://user:password@host/database?sslmode=require

# Gemini configuration
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

The RAG database URL is required by the Django settings module. Keep `.env` private and never commit API keys, database passwords or Django secret keys.

### 4. Apply migrations

From the repository root:

```bash
python backend/manage.py migrate
python backend/manage.py migrate weather_rag --database=rag
```

The second command creates the RAG schema on the separate `rag` database alias. Ensure the PostgreSQL pgvector extension is available to the database user.

### 5. Start the application

```bash
cd backend
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Download and Import Met Office Datasets

Run from the repository root:

```bash
python scripts/download_all_datasets.py
python scripts/parse_all_datasets.py
```

The parser writes normalized CSV files under `data/processed/`. Then import the records:

```bash
cd backend
python manage.py import_all_weather
```

Raw and processed datasets are excluded from version control. Refer to the source and project scripts for current dataset availability and parser configuration.

## Populate the RAG Knowledge Base

After configuring the Gemini API and `RAG_DATABASE_URL`, run from the `backend/` directory:

```bash
python manage.py shell < ingest_climate_knowledge.py
```

The script ingests curated explanatory documents. It uses SHA-256 content hashes to skip identical content on reruns. It does not import the numerical weather observations into the vector store.

See [RAG Pipeline](docs/RAG_PIPELINE.md) for data models, retrieval, maintenance and troubleshooting.

## REST API

Weather endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/weather/` | Paginated climate observations |
| GET | `/api/weather/year/<year>/` | Observations for a year |
| GET | `/api/weather/summary/` | Filtered statistical summary |
| GET | `/api/weather/metadata/` | Available parameters, regions, units and coverage |

AI assistant:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/assistant/chat/` | RAG-grounded climate assistant with optional database function calling |

Examples and request/response details are in [API Reference](docs/API_REFERENCE.md).

## Deployment

The production service runs on Render. Its build command applies both the default database migrations and the RAG migrations:

```bash
pip install -r requirements.txt && python backend/manage.py collectstatic --noinput && python backend/manage.py migrate --noinput && python backend/manage.py migrate weather_rag --database=rag --noinput
```

Start command:

```bash
gunicorn --chdir backend config.wsgi:application
```

Configure `DATABASE_URL`, `RAG_DATABASE_URL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_EMBEDDING_MODEL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` in Render's environment settings.

See [Deployment Guide](docs/DEPLOYMENT.md) for the full configuration and production smoke-test checklist.

## Testing

From the `backend/` directory:

```bash
python manage.py check
python manage.py test weather weather_rag
```

The project validation run before the AI assistant deployment reported:

- Django system check: no issues.
- Django tests: 9 tests passed.
- Manual RAG retrieval: relevant climate-parameter chunks returned from Neon/pgvector.
- Manual assistant test: explanatory parameter/unit response with knowledge sources.
- Manual analytics test: regional rainfall comparison invoked the climate analytics function and returned database-backed values.

Manual checks are not a substitute for running the test suite in a fresh environment or verifying the current production service.

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [RAG and Knowledge Base](docs/RAG_PIPELINE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## Data Attribution

Climate observations are sourced from the **UK Met Office** and its UK and regional climate series. Refer to the Met Office for authoritative dataset definitions, updates and records.

This is an independent software and data-analysis project and is not an official UK Met Office product.
