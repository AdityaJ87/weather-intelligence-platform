
import csv

from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from weather.models import WeatherRecord


class Command(BaseCommand):
    help = "Import parsed Met Office weather data from a CSV file."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default=None,
            help="Path to the processed weather CSV file.",
        )

        parser.add_argument(
            "--parameter",
            type=str,
            default="Tmax",
            help="Weather parameter, e.g. Tmax or Tmin.",
        )

        parser.add_argument(
            "--timescale",
            type=str,
            default="date",
            help="Met Office timescale.",
        )

        parser.add_argument(
            "--region",
            type=str,
            default="UK",
            help="Geographical region.",
        )

        parser.add_argument(
            "--batch-size",
            type=int,
            default=1000,
            help="Number of records processed per batch.",
        )

    def handle(self, *args, **options):

        # --------------------------------------------------
        # 1. Resolve CSV file path
        # --------------------------------------------------

        base_dir = Path(__file__).resolve().parents[4]

        csv_path = (
            Path(options["file"])
            if options["file"]
            else base_dir / "data" / "processed" / "Tmax_date_UK.csv"
        )

        if not csv_path.is_file():
            raise CommandError(
                f"CSV file not found: {csv_path}"
            )

        parameter = options["parameter"]
        timescale = options["timescale"]
        region = options["region"]
        batch_size = options["batch_size"]

        if batch_size < 1:
            raise CommandError(
                "Batch size must be greater than zero."
            )

        self.stdout.write(
            self.style.NOTICE(
                f"Reading CSV: {csv_path}"
            )
        )

        # --------------------------------------------------
        # 2. Validate CSV structure and records
        # --------------------------------------------------

        required_columns = {
            "year",
            "period_type",
            "period",
            "value",
        }

        records = []
        invalid_rows = 0

        try:
            with csv_path.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:

                reader = csv.DictReader(csv_file)

                if not reader.fieldnames:
                    raise CommandError(
                        "CSV file is empty."
                    )

                missing_columns = (
                    required_columns - set(reader.fieldnames)
                )

                if missing_columns:
                    raise CommandError(
                        f"Missing CSV columns: "
                        f"{sorted(missing_columns)}"
                    )

                for line_number, row in enumerate(
                    reader,
                    start=2
                ):

                    try:
                        year = int(row["year"])

                        period_type = (
                            row["period_type"].strip().lower()
                        )

                        period = (
                            row["period"].strip().lower()
                        )

                        value = Decimal(
                            row["value"].strip()
                        )

                        # Validate year
                        if not 1000 <= year <= 9999:
                            raise ValueError(
                                "Invalid year"
                            )

                        # Validate period type
                        if period_type not in {
                            "monthly",
                            "seasonal",
                            "annual",
                        }:
                            raise ValueError(
                                "Invalid period type"
                            )

                        if not period:
                            raise ValueError(
                                "Period cannot be empty"
                            )

                        # Validate numerical value
                        if not value.is_finite():
                            raise ValueError(
                                "Invalid numerical value"
                            )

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
                        TypeError,
                        InvalidOperation,
                        AttributeError,
                    ):

                        invalid_rows += 1

                        self.stderr.write(
                            self.style.WARNING(
                                f"Skipping invalid CSV row: "
                                f"{line_number}"
                            )
                        )

        except OSError as exc:
            raise CommandError(
                f"Could not read CSV file: {exc}"
            ) from exc

        if not records:
            raise CommandError(
                "No valid weather records found."
            )

        self.stdout.write(
            f"Valid records: {len(records)}"
        )

        self.stdout.write(
            f"Invalid rows: {invalid_rows}"
        )

        # --------------------------------------------------
        # 3. Insert or update records in MySQL
        # --------------------------------------------------

        inserted_or_updated = 0

        try:

            with transaction.atomic():

                for start in range(
                    0,
                    len(records),
                    batch_size
                ):

                    batch = records[
                        start:start + batch_size
                    ]

                    # MySQL detects the unique constraint
                    # automatically during conflict updates.
                    WeatherRecord.objects.bulk_create(
                        batch,
                        batch_size=batch_size,
                        update_conflicts=True,
                        update_fields=["value"],
                    )

                    inserted_or_updated += len(batch)

                    self.stdout.write(
                        f"Processed "
                        f"{inserted_or_updated}/"
                        f"{len(records)} records"
                    )

        except Exception as exc:

            raise CommandError(
                f"Database import failed: {exc}"
            ) from exc

        # --------------------------------------------------
        # 4. Display import summary
        # --------------------------------------------------

        total_database_records = (
            WeatherRecord.objects.filter(
                parameter=parameter,
                timescale=timescale,
                region=region,
            ).count()
        )

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                "WEATHER DATA IMPORT COMPLETED"
            )
        )

        self.stdout.write(
            f"Records processed: {inserted_or_updated}"
        )

        self.stdout.write(
            f"Invalid rows skipped: {invalid_rows}"
        )

        self.stdout.write(
            f"Total records for dataset in database: "
            f"{total_database_records}"
        )
