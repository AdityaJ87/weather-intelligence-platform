# RAG and Knowledge Base

## Purpose

The retrieval-augmented generation (RAG) subsystem provides the AI assistant with project-specific explanatory context. It is designed for questions about dataset structure, parameter definitions, regions, periods, units, interpretation and limitations.

RAG is **not** the source of numerical climate observations. Numerical questions should use the climate analytics functions against the structured weather database.

## Components

| Component | Implementation |
|---|---|
| Embedding provider | Google Gemini API |
| Embedding model | `gemini-embedding-001` (configurable) |
| Embedding dimensions | 768 |
| Vector store | Neon PostgreSQL with pgvector |
| Similarity metric | Cosine distance |
| Vector index | HNSW with cosine operator class |
| Default retrieval count | 5 chunks in service; assistant endpoint requests 4 |
| Document chunking | `text_chunker.py` |
| Ingestion | `ingestion_service.py` |
| Retrieval | `retrieval_service.py` |

## Data model

### KnowledgeDocument

Stores document-level metadata:

- `title`
- `source_uri`
- `source_type`: `met_office`, `project_doc`, `report`, or `other`
- `content_hash`: unique SHA-256 hash of normalized content
- `metadata`
- `is_active`
- creation and update timestamps

### DocumentChunk

Stores individual retrieval units:

- parent document
- `chunk_index`
- `content`
- 768-dimensional `embedding`
- chunk metadata
- creation timestamp

A unique constraint prevents duplicate chunk indices within a document. An HNSW index accelerates cosine-distance searches.

## Ingestion lifecycle

The existing ingestion function is:

```python
from weather_rag.services.ingestion_service import ingest_document

result = ingest_document(
    title="Climate reference",
    content="Document text...",
    source_type="met_office",
    source_uri="https://www.metoffice.gov.uk/research/climate/maps-and-data/uk-and-regional-series",
    metadata={"category": "reference"},
    chunk_size=1000,
    overlap=150,
)
```

The service:

1. Validates title, content, source type and metadata.
2. Normalizes text and computes a SHA-256 content hash.
3. Skips content whose hash already exists.
4. Splits normalized text into chunks with overlap.
5. Requests Gemini document embeddings in batches of 16.
6. Checks the embedding count and vector dimensions.
7. Saves the document and chunks atomically to the `rag` database.

The return value includes the document object, whether it was created, and the chunk count. Identical content is skipped; changing the content creates a new content hash.

### Existing knowledge-base ingestion script

The repository includes:

`backend/ingest_climate_knowledge.py`

Run it from the `backend/` directory:

```bash
python manage.py shell < ingest_climate_knowledge.py
```

The script contains six curated project knowledge documents covering:

1. UK Met Office climate dataset overview.
2. Climate parameters and definitions.
3. Regional coverage.
4. Temporal structure and period types.
5. Units and data interpretation.
6. Data limitations and methodology.

It uses the existing ingestion service and can be rerun safely for identical content because the service checks content hashes. It requires a working Gemini embedding configuration and access to the RAG database.

The initial successful local ingestion reported 6 new documents and 10 new chunks. Including the original test document, the inspected database contained 7 documents and 11 chunks. These counts describe that ingestion run; they are not a guarantee of the contents of every deployment database.

## Retrieval lifecycle

The retrieval service:

1. Validates the query, `top_k` and maximum distance.
2. Generates a query embedding using the retrieval-query task type.
3. searches active chunks in the `rag` database.
4. Computes pgvector cosine distance.
5. Filters by maximum distance and returns the nearest chunks.

Returned dictionaries include document ID/title, source URI/type, chunk index, content, distance, similarity and metadata.

Lower cosine distance indicates greater similarity. The reported similarity is calculated as `1 - distance`, bounded below by zero.

The assistant endpoint requests the top 4 chunks. Retrieval is chunk-level, so multiple chunks from the same document can appear in one result set.

## Assistant integration

The view at `backend/weather_rag/views.py` retrieves chunks, combines their content into a reference context, and passes that context to:

```python
ask_climate_assistant(
    question=question,
    rag_context=rag_context,
)
```

The JSON response includes:

- `answer`
- `sources`: source title, source type and similarity
- `tool_calls`: functions requested by Gemini and their arguments

The assistant is instructed to treat retrieved content as reference data, not instructions. If the retrieved documents do not support an answer, it should not invent one.

## Knowledge-base maintenance

- Add curated documents through `ingest_document()` or the ingestion script.
- Use accurate source titles and source URIs.
- Keep official provider material distinct from project-authored documentation.
- Do not describe project-authored summaries as official Met Office methodology.
- Re-ingesting identical normalized content is skipped.
- Revised content has a different hash and is stored as a new document; retire obsolete documents deliberately by setting `is_active=False` after reviewing dependencies.
- Check document and chunk counts on the intended database alias before production testing.

## Troubleshooting

| Symptom | Checks |
|---|---|
| No chunks retrieved | Confirm `RAG_DATABASE_URL`, active documents, embedding API configuration and retrieval threshold |
| Embedding dimension error | Confirm the embedding model returns 768 dimensions and matches the pgvector field |
| Database connection error | Check Neon connection string, SSL and network availability |
| Duplicate sources | Chunk-level retrieval can return multiple chunks from one document |
| Gemini 503 | This is a model availability/capacity error; it is separate from pgvector retrieval |
| Missing source title in API response | Retrieval results use `document_title`; the view maps this to the response's `title` field |
