
import logging
import os
from functools import lru_cache

from django.conf import settings
from google import genai
from google.genai import types, errors


logger = logging.getLogger(__name__)

EMBEDDING_DIMENSIONS = 768


class GeminiConfigurationError(Exception):
    """Raised when Gemini configuration is missing or invalid."""


class GeminiServiceError(Exception):
    """Raised when a Gemini API operation fails."""


@lru_cache(maxsize=1)
def get_gemini_client():
    """
    Create and reuse a Gemini API client.
    The API key is read from Django settings or environment variables.
    """

    api_key = getattr(settings, "GEMINI_API_KEY", None) or os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:
        raise GeminiConfigurationError(
            "GEMINI_API_KEY is not configured."
        )

    return genai.Client(api_key=api_key)


def get_chat_model():
    return (
        getattr(settings, "GEMINI_MODEL", None)
        or os.getenv("GEMINI_MODEL")
        or "gemini-3.8-flash"
    )


def get_embedding_model():
    return (
        getattr(settings, "GEMINI_EMBEDDING_MODEL", None)
        or os.getenv("GEMINI_EMBEDDING_MODEL")
        or "gemini-embedding-001"
    )


def embed_text(
    text,
    task_type="RETRIEVAL_DOCUMENT",
    title=None,
):
    """
    Generate a 768-dimensional embedding for one text input.

    Supported task types:
    - RETRIEVAL_DOCUMENT
    - RETRIEVAL_QUERY
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Embedding input must be a non-empty string.")

    allowed_tasks = {
        "RETRIEVAL_DOCUMENT",
        "RETRIEVAL_QUERY",
    }

    if task_type not in allowed_tasks:
        raise ValueError(
            f"Unsupported embedding task type: {task_type}"
        )

    if task_type == "RETRIEVAL_QUERY" and title:
        raise ValueError(
            "A title should only be provided for document embeddings."
        )

    config = types.EmbedContentConfig(
        task_type=task_type,
        output_dimensionality=EMBEDDING_DIMENSIONS,
        title=title if task_type == "RETRIEVAL_DOCUMENT" else None,
    )

    try:
        response = get_gemini_client().models.embed_content(
            model=get_embedding_model(),
            contents=text.strip(),
            config=config,
        )

        if not response.embeddings:
            raise GeminiServiceError(
                "Gemini returned no embedding."
            )

        vector = response.embeddings[0].values

        if len(vector) != EMBEDDING_DIMENSIONS:
            raise GeminiServiceError(
                "Unexpected embedding dimensions: "
                f"{len(vector)}; expected {EMBEDDING_DIMENSIONS}."
            )

        return list(vector)

    except errors.APIError as exc:
        logger.exception("Gemini embedding API request failed.")
        raise GeminiServiceError(
            "Gemini embedding request failed."
        ) from exc

    except GeminiServiceError:
        raise

    except Exception as exc:
        logger.exception("Unexpected Gemini embedding error.")
        raise GeminiServiceError(
            "Unable to generate text embedding."
        ) from exc


def embed_document(text, title=None):
    """Generate an embedding for a knowledge document chunk."""

    return embed_text(
        text=text,
        task_type="RETRIEVAL_DOCUMENT",
        title=title,
    )


def embed_documents(texts, title=None):
    """
    Generate embeddings for multiple document chunks in one API request.

    Returns a list of 768-dimensional vectors in input order.
    """

    if not isinstance(texts, (list, tuple)) or not texts:
        raise ValueError("texts must be a non-empty list.")

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("Every document chunk must contain text.")

    config = types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=EMBEDDING_DIMENSIONS,
        title=title,
    )

    try:
        response = get_gemini_client().models.embed_content(
            model=get_embedding_model(),
            contents=[text.strip() for text in texts],
            config=config,
        )

        if not response.embeddings:
            raise GeminiServiceError(
                "Gemini returned no document embeddings."
            )

        vectors = [
            list(embedding.values)
            for embedding in response.embeddings
        ]

        if len(vectors) != len(texts):
            raise GeminiServiceError(
                "Embedding count does not match input count."
            )

        if any(len(vector) != EMBEDDING_DIMENSIONS for vector in vectors):
            raise GeminiServiceError(
                "Gemini returned an unexpected embedding dimension."
            )

        return vectors

    except errors.APIError as exc:
        logger.exception("Gemini batch embedding request failed.")
        raise GeminiServiceError(
            "Gemini batch embedding request failed."
        ) from exc

    except GeminiServiceError:
        raise

    except Exception as exc:
        logger.exception("Unexpected batch embedding error.")
        raise GeminiServiceError(
            "Unable to generate document embeddings."
        ) from exc



def embed_query(text):
    """Generate an embedding for a user search query."""

    return embed_text(
        text=text,
        task_type="RETRIEVAL_QUERY",
    )


def generate_response(prompt, system_instruction=None):
    """Generate a text response using the configured Gemini model."""

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must be a non-empty string.")

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.2,
    )

    try:
        response = get_gemini_client().models.generate_content(
            model=get_chat_model(),
            contents=prompt.strip(),
            config=config,
        )

        if not response.text:
            raise GeminiServiceError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    except errors.APIError as exc:
        logger.exception("Gemini text generation API request failed.")
        raise GeminiServiceError(
            "Gemini text generation failed."
        ) from exc

    except GeminiServiceError:
        raise

    except Exception as exc:
        logger.exception("Unexpected Gemini generation error.")
        raise GeminiServiceError(
            "Unable to generate a response."
        ) from exc
