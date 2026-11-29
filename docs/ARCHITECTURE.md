# System Architecture

## Overview

UK Climate Intelligence is a Django application with two distinct data paths:

1. **Climate observation analytics** — structured historical observations are stored in the default Django database and queried through Django ORM analytics functions and REST endpoints.
2. **Knowledge retrieval and AI assistance** — explanatory climate and project documents are chunked, embedded with Gemini, stored in Neon PostgreSQL with pgvector, retrieved by semantic similarity, and supplied to Gemini as reference context.

Gemini can also call a restricted set of server-side climate functions. Numerical results come from the structured weather database, not from vector search.

## High-level flow

```text
UK Met Office datasets
        |
        v
Download -> Fixed-width parsing -> Validation -> Normalized CSV
                                                  |
                                                  v
                                      Django weather importer
                                                  |
                                                  v
                                   Default weather database
                                                  |
                           +----------------------+------------------+
                           |                                         |
                           v                                         v
                  Weather REST API                         Climate analytics tools
                           |                                         |
                           v                                         |
                    Dashboard UI                                    |
                                                                     |
Knowledge documents                                                |
        |                                                            |
        v                                                            |
Normalize -> Chunk -> Gemini embeddings                              |
        |                                                            |
        v                                                            |
Neon PostgreSQL + pgvector                                           |
        |                                                            |
        v                                                            |
Semantic retrieval                                                   |
        |                                                            |
        +--------------------------+---------------------------------+
                                   |
                                   v
                         Django assistant endpoint
                                   |
                                   v
                           Gemini generation
                                   |
                       optional function calling
                                   |
                                   v
                          Assistant response
```

## Backend components

| Component | Responsibility |
|---|---|
| `backend/config/settings.py` | Django settings, static files, database aliases and environment configuration |
| `backend/config/db_routers.py` | Routes `weather_rag` models to the `rag` database alias |
| `backend/weather/` | Structured climate observations, serializers, REST endpoints and tests |
| `backend/weather_rag/models.py` | Knowledge document and vector chunk models |
| `backend/weather_rag/services/ingestion_service.py` | Content hashing, chunking, embedding generation and document persistence |
| `backend/weather_rag/services/retrieval_service.py` | Query embedding and pgvector cosine-distance retrieval |
| `backend/weather_rag/services/climate_tools.py` | Validated database-backed climate analytics |
| `backend/weather_rag/services/gemini_tool_service.py` | Gemini prompt orchestration and allowlisted function calling |
| `backend/weather_rag/views.py` | HTTP endpoint joining retrieval and generation |

## Database separation

### Default database

The default database stores structured `WeatherRecord` observations. It uses:

- `DATABASE_URL` when configured (PostgreSQL in production).
- Local MySQL settings when `DATABASE_URL` is absent.

Weather REST endpoints and climate analytics query this database.

### RAG database

The separate Django database alias `rag` is configured with `RAG_DATABASE_URL` and PostgreSQL/pgvector. The database router sends `weather_rag` model reads and writes to this alias.

The RAG schema contains:

- `KnowledgeDocument`: title, source URI/type, content hash, metadata and active status.
- `DocumentChunk`: document relation, chunk index, text content, 768-dimensional embedding and metadata.

A cosine-distance HNSW index supports vector retrieval.

**Important:** The RAG database is not a copy of all weather observations. It stores explanatory knowledge documents. Numerical observations remain in the default weather database.

## AI request lifecycle

For `POST /api/assistant/chat/`:

1. Django validates the JSON question.
2. The retrieval service creates a Gemini query embedding.
3. pgvector searches active document chunks by cosine distance.
4. The view builds reference context and source metadata.
5. Gemini receives the question, retrieved context and approved climate function declarations.
6. For numerical questions, Gemini may request one or more allowlisted climate functions.
7. Django validates and executes those functions against the default weather database.
8. Function results are sent back to Gemini for the final natural-language response.
9. The API returns the answer, retrieved source list and tool-call metadata.

The assistant is instructed not to invent statistics, to preserve measurement units, and to distinguish observations from interpretations.

## Frontend

The dashboard is served as a Django template from `frontend/index.html`. Static assets are collected from the frontend directory and served in production through WhiteNoise.

The AI assistant interface uses:

- `frontend/css/assistant.css`
- `frontend/js/assistant.js`

The existing dashboard scripts and charts remain in `frontend/js/app.js`.

## External services

| Service | Usage |
|---|---|
| UK Met Office | Historical climate source datasets and reference information |
| Gemini API | Text generation, function calling and embeddings |
| Neon PostgreSQL | Production relational database and separate pgvector knowledge store |
| Render | Web service hosting |
| GitHub | Source control and deployment trigger |

## Design principles

- Keep numerical analytics in the structured database.
- Use RAG for explanatory and methodological reference material.
- Restrict Gemini function calling to explicitly allowlisted backend functions.
- Validate tool arguments in Python before database queries.
- Preserve missing observations as missing rather than treating them as zero.
- Keep credentials in environment variables, never in source control.
