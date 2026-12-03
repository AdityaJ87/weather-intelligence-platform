
import os
from functools import lru_cache

from openai import OpenAI


# OpenRouter configuration
EMBEDDING_MODEL = os.getenv(
    "OPENROUTER_EMBEDDING_MODEL",
    "nvidia/nemotron-3.5-embed-1b:free"
)

EMBEDDING_DIMENSIONS = 768


class EmbeddingServiceError(Exception):
    """Raised when embedding generation fails."""


@lru_cache(maxsize=1)
def get_embedding_client():
    """
    Create and cache the OpenRouter API client.
    Uses the OpenAI-compatible API interface.
    """

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise EmbeddingServiceError(
            "OPENROUTER_API_KEY is not configured."
        )

    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=30.0,
        max_retries=2,
    )


def embed_documents(texts):
    """
    Generate embeddings for multiple documents.

    Returns:
        List of 768-dimensional embedding vectors.
    """

    if not texts:
        return []

    try:
        client = get_embedding_client()

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=texts,
            dimensions=EMBEDDING_DIMENSIONS,
            encoding_format="float",
        )

        # Maintain the original input order.
        ordered_embeddings = sorted(
            response.data,
            key=lambda item: item.index
        )

        embeddings = [
            item.embedding
            for item in ordered_embeddings
        ]

        # Validate dimensions.
        for embedding in embeddings:
            if len(embedding) != EMBEDDING_DIMENSIONS:
                raise EmbeddingServiceError(
                    f"Expected {EMBEDDING_DIMENSIONS} dimensions, "
                    f"received {len(embedding)}."
                )

        return embeddings

    except EmbeddingServiceError:
        raise

    except Exception as exc:
        raise EmbeddingServiceError(
            f"Document embedding failed: {exc}"
        ) from exc


def embed_query(text):
    """
    Generate an embedding for a user query.

    Returns:
        A 768-dimensional embedding vector.
    """

    if not text or not text.strip():
        raise ValueError("Query cannot be empty.")

    try:
        client = get_embedding_client()

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text.strip(),
            dimensions=EMBEDDING_DIMENSIONS,
            encoding_format="float",
        )

        embedding = response.data[0].embedding

        if len(embedding) != EMBEDDING_DIMENSIONS:
            raise EmbeddingServiceError(
                f"Expected {EMBEDDING_DIMENSIONS} dimensions, "
                f"received {len(embedding)}."
            )

        return embedding

    except EmbeddingServiceError:
        raise

    except Exception as exc:
        raise EmbeddingServiceError(
            f"Query embedding failed: {exc}"
        ) from exc
