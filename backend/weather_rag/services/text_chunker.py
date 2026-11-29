
import re


DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 150


def normalize_text(text):
    """
    Normalize whitespace while preserving paragraph boundaries.
    """

    if not isinstance(text, str):
        raise TypeError("Document content must be a string.")

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def chunk_text(
    text,
    chunk_size=DEFAULT_CHUNK_SIZE,
    overlap=DEFAULT_CHUNK_OVERLAP,
):
    """
    Split document text into overlapping chunks.

    Args:
        text: Source document text.
        chunk_size: Maximum target characters per chunk.
        overlap: Number of overlapping characters between chunks.

    Returns:
        A list of non-empty text chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0:
        raise ValueError("overlap cannot be negative.")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    text = normalize_text(text)

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)

        if end < text_length:
            # Prefer breaking at a whitespace boundary.
            boundary = text.rfind(" ", start + chunk_size // 2, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(0, end - overlap)

        # Avoid getting stuck if a boundary produces no progress.
        if next_start <= start:
            next_start = start + chunk_size - overlap

        start = next_start

    return chunks
