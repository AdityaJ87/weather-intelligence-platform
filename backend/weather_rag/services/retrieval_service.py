
import logging

from django.db.models import F
from pgvector.django import CosineDistance

from weather_rag.models import DocumentChunk
from weather_rag.services.embedding_service import (
    embed_query,
    EmbeddingServiceError,
)

logger = logging.getLogger(__name__)

RAG_DATABASE = "rag"

DEFAULT_TOP_K = 5
MAX_TOP_K = 20


class RetrievalError(Exception):
    """Raised when semantic retrieval fails."""


def retrieve_relevant_chunks(
    query,
    top_k=DEFAULT_TOP_K,
    max_distance=0.85,
):
    """
    Retrieve relevant document chunks using cosine distance.

    Args:
        query: User's natural-language question.
        top_k: Maximum number of chunks to retrieve.
        max_distance: Maximum accepted cosine distance.
                      Lower distance means greater similarity.

    Returns:
        A list of dictionaries containing chunk content,
        source details, and similarity scores.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not isinstance(top_k, int) or isinstance(top_k, bool):
        raise ValueError("top_k must be an integer.")

    if not 1 <= top_k <= MAX_TOP_K:
        raise ValueError(
            f"top_k must be between 1 and {MAX_TOP_K}."
        )

    if not isinstance(max_distance, (int, float)):
        raise ValueError("max_distance must be numeric.")

    if not 0 <= max_distance <= 2:
        raise ValueError("max_distance must be between 0 and 2.")

    try:
        # Generate embedding for the user's question.
        query_vector = embed_query(query.strip())

        # Search active documents in Neon using cosine distance.
        results = (
            DocumentChunk.objects.using(RAG_DATABASE)
            .filter(document__is_active=True)
            .annotate(
                distance=CosineDistance(
                    "embedding",
                    query_vector,
                )
            )
            .filter(distance__lte=max_distance)
            .order_by("distance")[:top_k]
        )

        retrieved_chunks = []

        for chunk in results:
            distance = float(chunk.distance)

            retrieved_chunks.append({
                "document_id": chunk.document_id,
                "document_title": chunk.document.title,
                "source_uri": chunk.document.source_uri,
                "source_type": chunk.document.source_type,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "distance": distance,
                "similarity": max(0.0, 1.0 - distance),
                "metadata": chunk.metadata,
            })

        logger.info(
            "Retrieved %s relevant chunks for a query.",
            len(retrieved_chunks),
        )

        return retrieved_chunks

    except EmbeddingServiceError as exc:
        logger.exception("Query embedding generation failed.")
        raise RetrievalError(
            "Unable to generate the search query embedding."
        ) from exc

    except RetrievalError:
        raise

    except Exception as exc:
        logger.exception("Semantic retrieval failed.")
        raise RetrievalError(
            "Unable to retrieve relevant knowledge."
        ) from exc
