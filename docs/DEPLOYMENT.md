# Deployment Guide

This project is deployed as a Django web service on Render. Production structured climate data and the RAG vector knowledge store are configured as separate PostgreSQL database connections.

## Production services

| Component | Configuration |
|---|---|
| Web hosting | Render Web Service |
| Source repository | `AdityaJ87/weather-intelligence-platform` |
| Branch | `main` |
| Application server | Gunicorn |
| Static assets | WhiteNoise |
| Default database | Neon PostgreSQL via `DATABASE_URL` |
| RAG database | Neon PostgreSQL with pgvector via `RAG_DATABASE_URL` |
| AI provider | Gemini API |

Live application: https://weather-intelligence-platform-irtm.onrender.com/

## Render service settings

The repository is configured for the project root as Render's root directory.

### Build command

The production build command used for the application and separate RAG schema is:

```bash
pip install -r requirements.txt && python backend/manage.py collectstatic --noinput && python backend/manage.py migrate --noinput && python backend/manage.py migrate weather_rag --database=rag --noinput
```

This sequence:

1. Installs Python dependencies.
2. Collects static files.
3. Applies default database migrations.
4. Applies the `weather_rag` migration specifically to the `rag` database alias.

### Start command

```bash
gunicorn --chdir backend config.wsgi:application
```

## Environment variables

Set values in Render's environment settings. Never commit secret values.

| Variable | Required | Description |
|---|---:|---|
| `DJANGO_DEBUG` | Yes | Set to `False` in production |
| `DJANGO_SECRET_KEY` | Yes | Strong private Django secret |
| `DJANGO_ALLOWED_HOSTS` | Yes | Comma-separated allowed hostnames; include the Render hostname |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Recommended | Comma-separated trusted HTTPS origins |
| `DATABASE_URL` | Yes | Default application database connection string |
| `RAG_DATABASE_URL` | Yes | Separate PostgreSQL connection string for the RAG database |
| `GEMINI_API_KEY` | Yes for AI features | Private Gemini API key |
| `GEMINI_MODEL` | Optional | Chat/generation model; code default is `gemini-3.8-flash` |
| `GEMINI_EMBEDDING_MODEL` | Optional | Embedding model; code default is `gemini-embedding-001` |

The settings module requires `RAG_DATABASE_URL` even when the weather database is configured separately. Both database URLs must point to the intended production databases.

For local MySQL development, when `DATABASE_URL` is absent, settings also read:

- `MYSQL_DATABASE`
- `MYSQL_USER`
- `MYSQL_PASSWORD`
- `MYSQL_HOST`
- `MYSQL_PORT`

The dataset download scripts use the variables documented in the root `.env.example`.

## Database setup and migrations

The default database stores weather observations and standard Django tables. The separate RAG database stores the `weather_rag` models and pgvector index.

Run migrations from the project root:

```bash
python backend/manage.py migrate --noinput
python backend/manage.py migrate weather_rag --database=rag --noinput
```

The RAG database must have the PostgreSQL pgvector extension available. The project uses the `pgvector` Python package and a 768-dimensional vector field with a cosine HNSW index.

**Important:** Schema migrations do not populate the knowledge base. Documents must be ingested separately using the ingestion script or application ingestion service. Ensure the production `RAG_DATABASE_URL` points to the database where the production knowledge documents and embeddings are stored.

## Deployment workflow

1. Validate changes locally:
   ```bash
   cd backend
   python manage.py check
   python manage.py test weather weather_rag
   ``
2. Review staged files and ensure `.env`, database exports and local datasets are excluded.
3. Commit and push to the configured GitHub branch.
4. Confirm Render deploys the intended commit. If auto-deploy is disabled, trigger **Manual Deploy → Deploy latest commit**.
5. Review build and runtime logs.
6. Confirm the deployment status is Live.
7. Test the dashboard, weather API and AI assistant in production.

## Production smoke tests

- Open the dashboard and confirm static CSS/JavaScript assets load.
- Request `/api/weather/metadata/` and confirm metadata is returned.
- Request a filtered weather query such as `/api/weather/?parameter=Rainfall&region=England`.
- Submit a CSRF-valid POST request to `/api/assistant/chat/`.
- Test a knowledge question to validate RAG retrieval and Gemini generation.
- Test a numerical question to validate Gemini function calling against the production weather database.
- Check Render logs for database, embedding or Gemini errors.

## Operational notes

- Render free instances can spin down after inactivity; the first request may be delayed.
- Gemini API availability errors such as HTTP 503 are distinct from RAG database failures.
- Do not run local ingestion against production accidentally. Verify the active `RAG_DATABASE_URL` before running the ingestion script.
- Do not print API keys or database connection strings in logs or documentation.
