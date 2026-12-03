
import hashlib
import logging

from django.db import transaction

from weather_rag.models import KnowledgeDocument, DocumentChunk
from weather_rag.services.embedding_service import (
    embed_documents,
    EMBEDDING_DIMENSIONS,
    EmbeddingServiceError,
)
from weather_rag.services.text_chunker import (
    chunk_text,
    normalize_text,
)

logger = logging.getLogger(__name__)

RAG_DATABASE = "rag"
EMBEDDING_BATCH_SIZE = 16


class DocumentIngestionError(Exception):
    """Raised when document ingestion fails."""


def hash_content(content):
    """Generate a SHA-256 hash of normalized document content."""

    normalized = normalize_text(content)

    if not normalized:
        raise ValueError("Document content cannot be empty.")

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()


def ingest_document(
    title,
    content,
    source_type=KnowledgeDocument.SourceType.OTHER,
    source_uri=None,
    metadata=None,
    chunk_size=1000,
    overlap=150,
):
    """
    Split a document, generate NVIDIA embeddings,
    and store it in Neon PostgreSQL.

    Returns:
        {
            "document": KnowledgeDocument,
            "created": bool,
            "chunk_count": int
        }
    """

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Document title cannot be empty.")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Document content cannot be empty.")

    if source_type not in KnowledgeDocument.SourceType.values:
        raise ValueError("Invalid document source_type.")

    if metadata is not None and not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary.")

    title = title.strip()
    normalized_content = normalize_text(content)
    content_hash = hash_content(normalized_content)

    # Check whether identical content already exists.
    existing_document = (
        KnowledgeDocument.objects.using(RAG_DATABASE)
        .filter(content_hash=content_hash)
        .first()
    )

    if existing_document:
        logger.info(
            "Document already exists. Skipping ingestion: %s",
            title,
        )

        return {
            "document": existing_document,
            "created": False,
            "chunk_count": existing_document.chunks.using(
                RAG_DATABASE
            ).count(),
        }

    # Split document into overlapping chunks.
    chunks = chunk_text(
        normalized_content,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    if not chunks:
        raise DocumentIngestionError(
            "No valid chunks were generated."
        )

    # Generate NVIDIA embeddings in batches.
    embedded_chunks = []

    try:
        for start in range(0, len(chunks), EMBEDDING_BATCH_SIZE):

            batch = chunks[
                start:start + EMBEDDING_BATCH_SIZE
            ]

            vectors = embed_documents(batch)

            if len(vectors) != len(batch):
                raise DocumentIngestionError(
                    "Embedding count does not match chunk count."
                )

            for chunk_text_value, vector in zip(batch, vectors):

                if len(vector) != EMBEDDING_DIMENSIONS:
                    raise DocumentIngestionError(
                        "Invalid embedding dimensions."
                    )

                embedded_chunks.append({
                    "content": chunk_text_value,
                    "embedding": vector,
                })

    except Exception as exc:

        logger.exception(
            "Failed to generate document embeddings: %s",
            title,
        )

        if isinstance(exc, DocumentIngestionError):
            raise

        if isinstance(exc, EmbeddingServiceError):
            raise DocumentIngestionError(
                "Unable to generate NVIDIA embeddings."
            ) from exc

        raise DocumentIngestionError(
            "Unable to generate document embeddings."
        ) from exc

    # Save document and chunks atomically in Neon.
    try:

        with transaction.atomic(using=RAG_DATABASE):

            document, created = (
                KnowledgeDocument.objects.using(RAG_DATABASE)
                .get_or_create(
                    content_hash=content_hash,
                    defaults={
                        "title": title,
                        "source_uri": source_uri,
                        "source_type": source_type,
                        "metadata": metadata or {},
                        "is_active": True,
                    },
                )
            )

            if not created:

                return {
                    "document": document,
                    "created": False,
                    "chunk_count": document.chunks.using(
                        RAG_DATABASE
                    ).count(),
                }

            document_chunks = [
                DocumentChunk(
                    document=document,
                    chunk_index=index,
                    content=item["content"],
                    embedding=item["embedding"],
                    metadata={
                        "chunk_index": index,
                        "total_chunks": len(embedded_chunks),
                        "embedding_model": "nvidia/nemotron-3.5-embed-1b:free",
                    },
                )
                for index, item in enumerate(embedded_chunks)
            ]

            DocumentChunk.objects.using(
                RAG_DATABASE
            ).bulk_create(document_chunks)

        logger.info(
            "Document ingested successfully: %s (%s chunks)",
            title,
            len(document_chunks),
        )

        return {
            "document": document,
            "created": True,
            "chunk_count": len(document_chunks),
        }

    except Exception as exc:

        logger.exception(
            "Failed to save document to Neon: %s",
            title,
        )

        raise DocumentIngestionError(
            "Unable to save the document to the RAG database."
        ) from exc
