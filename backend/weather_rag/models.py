
from django.db import models
from pgvector.django import VectorField, HnswIndex


EMBEDDING_DIMENSIONS = 768


class KnowledgeDocument(models.Model):
    """
    Stores metadata about a source document used by the RAG system.
    """

    class SourceType(models.TextChoices):
        MET_OFFICE = "met_office", "Met Office"
        PROJECT_DOC = "project_doc", "Project Documentation"
        REPORT = "report", "Climate Report"
        OTHER = "other", "Other"

    title = models.CharField(max_length=500)

    source_uri = models.URLField(
        max_length=1000,
        blank=True,
        null=True,
    )

    source_type = models.CharField(
        max_length=30,
        choices=SourceType.choices,
        default=SourceType.OTHER,
    )

    content_hash = models.CharField(
        max_length=64,
        unique=True,
    )

    metadata = models.JSONField(default=dict, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class DocumentChunk(models.Model):
    """
    Stores individual document chunks and their Gemini embeddings.
    """

    document = models.ForeignKey(
        KnowledgeDocument,
        on_delete=models.CASCADE,
        related_name="chunks",
    )

    chunk_index = models.PositiveIntegerField()

    content = models.TextField()

    embedding = VectorField(
        dimensions=EMBEDDING_DIMENSIONS,
    )

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_id", "chunk_index"]

        constraints = [
            models.UniqueConstraint(
                fields=["document", "chunk_index"],
                name="unique_document_chunk",
            )
        ]

        indexes = [
            HnswIndex(
                name="chunk_embedding_hnsw",
                fields=["embedding"],
                m=16,
                ef_construction=64,
                opclasses=["vector_cosine_ops"],
            )
        ]

    def __str__(self):
        return f"{self.document.title} - Chunk {self.chunk_index}"
