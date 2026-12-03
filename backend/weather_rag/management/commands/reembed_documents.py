
import logging

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from weather_rag.models import DocumentChunk
from weather_rag.services.embedding_service import (
    embed_documents,
    EMBEDDING_DIMENSIONS,
)

logger = logging.getLogger(__name__)

RAG_DATABASE = "rag"
BATCH_SIZE = 16


class Command(BaseCommand):
    help = "Regenerate existing document embeddings using NVIDIA Nemotron."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview the number of chunks without modifying the database.",
        )

    def handle(self, *args, **options):
        chunks = list(
            DocumentChunk.objects.using(RAG_DATABASE)
            .select_related("document")
            .order_by("id")
        )

        total = len(chunks)

        self.stdout.write(
            self.style.SUCCESS(
                f"Found {total} chunks for re-embedding."
            )
        )

        if options["dry_run"]:
            self.stdout.write(
                self.style.WARNING(
                    "Dry run completed. No database changes made."
                )
            )
            return

        if total == 0:
            self.stdout.write("No chunks found.")
            return

        updated_count = 0

        try:
            for start in range(0, total, BATCH_SIZE):
                batch = chunks[start:start + BATCH_SIZE]

                texts = [chunk.content for chunk in batch]

                vectors = embed_documents(texts)

                if len(vectors) != len(batch):
                    raise CommandError(
                        "Embedding count does not match chunk count."
                    )

                for vector in vectors:
                    if len(vector) != EMBEDDING_DIMENSIONS:
                        raise CommandError(
                            "Invalid embedding dimensions."
                        )

                with transaction.atomic(using=RAG_DATABASE):
                    for chunk, vector in zip(batch, vectors):
                        chunk.embedding = vector

                    DocumentChunk.objects.using(
                        RAG_DATABASE
                    ).bulk_update(
                        batch,
                        ["embedding"],
                    )

                updated_count += len(batch)

                self.stdout.write(
                    f"Updated {updated_count}/{total} chunks."
                )

        except Exception as exc:
            logger.exception("Re-embedding failed.")

            raise CommandError(
                f"Re-embedding failed after {updated_count} chunks: {exc}"
            ) from exc

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully regenerated {updated_count} embeddings."
            )
        )
