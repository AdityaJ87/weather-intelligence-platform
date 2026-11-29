
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from weather.models import WeatherRecord


PROJECT_ROOT = Path(__file__).resolve().parents[4]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

REQUIRED_COLUMNS = {
    "year",
    "period_type",
    "period",
    "value",
}

VALID_PERIOD_TYPES = {"monthly", "seasonal", "annual"}

UNIQUE_FIELDS = [
    "year",
    "period",
    "parameter",
    "timescale",
    "region",
]


class Command(BaseCommand):
    help = "Import all parsed UK Met Office datasets into the database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--batch-size",
            type=int,
            default=1000,
            help="Number of records per database batch.",
        )

    def handle(self, *args, **options):
        batch_size = options["batch_size"]

        if batch_size < 1:
            raise CommandError("Batch size must be greater than zero.")

        if not PROCESSED_DATA_DIR.exists():
            raise CommandError(
                f"Processed data directory not found: {PROCESSED_DATA_DIR}"
            )

        csv_files = sorted(
            PROCESSED_DATA_DIR.glob("*_date_*.csv")
        )

        if not csv_files:
            raise CommandError("No processed dataset CSV files found.")

        self.stdout.write("=" * 65)
        self.stdout.write("UK MET OFFICE - BULK DATABASE IMPORT")
        self.stdout.write(
            f"Database backend: {connection.vendor}"
        )
        self.stdout.write("=" * 65)

        all_records = []
        dataset_summaries = []
        total_records = 0

        # Validate every CSV before starting the database transaction.
        for index, csv_path in enumerate(csv_files, start=1):
            parts = csv_path.stem.split("_")

            if len(parts) < 3:
                raise CommandError(
                    f"Unexpected dataset filename: {csv_path.name}"
                )

            parameter = parts[0]
            timescale = parts[1]
            region = "_".join(parts[2:])

            self.stdout.write(
                f"\n[{index}/{len(csv_files)}] Validating {csv_path.name}"
            )

            records = []

            with csv_path.open(
                "r",
                newline="",
                encoding="utf-8-sig",
            ) as csv_file:

                reader = csv.DictReader(csv_file)

                if not reader.fieldnames:
                    raise CommandError(
                        f"CSV has no header: {csv_path.name}"
                    )

                missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames)

                if missing_columns:
                    raise CommandError(
                        f"{csv_path.name} is missing columns: "
                        f"{sorted(missing_columns)}"
                    )

                for line_number, row in enumerate(reader, start=2):
                    try:
                        year = int(row["year"])
                        period = row["period"].strip().lower()
                        period_type = row["period_type"].strip().lower()
                        value = Decimal(row["value"].strip())

                        if year < 1:
                            raise ValueError("Invalid year")

                        if period_type not in VALID_PERIOD_TYPES:
                            raise ValueError("Invalid period type")

                        if not period:
                            raise ValueError("Empty period")

                        if not value.is_finite():
                            raise ValueError("Non-finite value")

                        records.append(
                            WeatherRecord(
                                year=year,
                                period=period,
                                period_type=period_type,
                                value=value,
                                parameter=parameter,
                                timescale=timescale,
                                region=region,
                            )
                        )

                    except (
                        ValueError,
                        InvalidOperation,
                        TypeError,
                        KeyError,
                    ) as error:
                        raise CommandError(
                            f"Invalid data in {csv_path.name}, "
                            f"line {line_number}: {error}"
                        ) from error

            if not records:
                raise CommandError(
                    f"No valid observations found in {csv_path.name}"
                )

            all_records.extend(records)
            total_records += len(records)

            dataset_summaries.append(
                (parameter, region, len(records))
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"  Validated: {len(records):,} records"
                )
            )

        self.stdout.write("\n" + "=" * 65)
        self.stdout.write(
            f"Validation complete: {len(csv_files)} datasets, "
            f"{total_records:,} records"
        )
        self.stdout.write("Starting database transaction...")
        self.stdout.write("=" * 65)

        # PostgreSQL requires explicit conflict-target fields.
        # MySQL uses the table's unique constraints automatically.
        upsert_options = {
            "update_conflicts": True,
            "update_fields": ["value"],
        }

        if connection.vendor == "postgresql":
            upsert_options["unique_fields"] = UNIQUE_FIELDS

        elif connection.vendor != "mysql":
            raise CommandError(
                f"Unsupported database backend for this importer: "
                f"{connection.vendor}"
            )

        # All datasets are imported in one transaction.
        try:
            with transaction.atomic():
                for start in range(0, len(all_records), batch_size):
                    batch = all_records[start:start + batch_size]

                    WeatherRecord.objects.bulk_create(
                        batch,
                        batch_size=batch_size,
                        **upsert_options,
                    )

                    imported_so_far = min(
                        start + batch_size,
                        total_records,
                    )

                    self.stdout.write(
                        f"  Processed {imported_so_far:,}/"
                        f"{total_records:,}"
                    )

        except Exception as error:
            raise CommandError(
                f"Database import failed. Transaction rolled back: {error}"
            ) from error

        self.stdout.write("\n" + "=" * 65)
        self.stdout.write(self.style.SUCCESS("IMPORT COMPLETED"))
        self.stdout.write("=" * 65)

        for parameter, region, count in dataset_summaries:
            self.stdout.write(
                f"{parameter:<12} {region:<12} {count:>8,} records"
            )

        database_count = WeatherRecord.objects.count()

        self.stdout.write("-" * 65)
        self.stdout.write(f"CSV records processed: {total_records:,}")
        self.stdout.write(f"Total database records: {database_count:,}")
        self.stdout.write(
            self.style.SUCCESS("All datasets imported successfully.")
        )
