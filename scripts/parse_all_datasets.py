
import csv
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

from scripts.config import RAW_DATA_DIR, PROCESSED_DATA_DIR


EXPECTED_COLUMNS = [
    "year",
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec",
    "win", "spr", "sum", "aut", "ann",
]

MONTHS = EXPECTED_COLUMNS[1:13]
SEASONS = ["win", "spr", "sum", "aut"]
ANNUAL = ["ann"]

PERIOD_GROUPS = {
    "monthly": MONTHS,
    "seasonal": SEASONS,
    "annual": ANNUAL,
}


def parse_decimal(value):
    """Convert a source value into Decimal; return None for missing values."""
    value = value.strip()

    if not value or value in {"---", "-", "NA", "N/A"}:
        return None

    try:
        number = Decimal(value)

        if not number.is_finite():
            return None

        return number

    except InvalidOperation:
        return None


def find_header(lines):
    """Find the Met Office header and calculate fixed-width field boundaries."""
    for line_number, line in enumerate(lines):
        tokens = re.findall(r"\S+", line.lower())

        if tokens == EXPECTED_COLUMNS:
            matches = list(re.finditer(r"\S+", line))

            centers = [
                (match.start() + match.end()) / 2
                for match in matches
            ]

            boundaries = [0]

            for index in range(len(centers) - 1):
                midpoint = (centers[index] + centers[index + 1]) / 2
                boundaries.append(int(midpoint))

            boundaries.append(len(line))

            return line_number, boundaries

    raise ValueError("Could not locate the expected 18-column header.")


def extract_fields(line, boundaries):
    """Extract fixed-width fields while preserving blank columns."""
    expected_width = boundaries[-1]
    line = line.rstrip("\r\n").ljust(expected_width)

    fields = []

    for index in range(len(boundaries) - 1):
        start = boundaries[index]
        end = boundaries[index + 1]
        fields.append(line[start:end].strip())

    return fields


def parse_dataset(input_path):
    lines = input_path.read_text(
        encoding="utf-8-sig"
    ).splitlines()

    header_line, boundaries = find_header(lines)

    output_path = PROCESSED_DATA_DIR / f"{input_path.stem}.csv"

    total_records = 0
    skipped_values = 0
    skipped_rows = 0

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "year",
                "period_type",
                "period",
                "value",
            ],
        )

        writer.writeheader()

        for line_number, line in enumerate(
            lines[header_line + 1:],
            start=header_line + 2
        ):
            if not line.strip():
                continue

            fields = extract_fields(line, boundaries)

            year_text = fields[0]

            if not year_text.isdigit():
                continue

            if len(fields) != len(EXPECTED_COLUMNS):
                skipped_rows += 1
                print(
                    f"  WARNING: Invalid field count at line {line_number}"
                )
                continue

            year = int(year_text)

            for period_type, periods in PERIOD_GROUPS.items():

                for period in periods:
                    column_index = EXPECTED_COLUMNS.index(period)
                    value = parse_decimal(fields[column_index])

                    if value is None:
                        skipped_values += 1
                        continue

                    writer.writerow({
                        "year": year,
                        "period_type": period_type,
                        "period": period,
                        "value": value,
                    })

                    total_records += 1

    return {
        "output_path": output_path,
        "records": total_records,
        "skipped_values": skipped_values,
        "skipped_rows": skipped_rows,
    }


def main():
    print("=" * 65)
    print("UK MET OFFICE - MULTI-DATASET PARSER")
    print("=" * 65)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    input_files = sorted(
        RAW_DATA_DIR.glob("*_date_*.txt")
    )

    if not input_files:
        print("No source TXT files found.")
        return

    successful = 0
    failed = 0
    total_records = 0
    total_missing = 0

    for index, input_path in enumerate(input_files, start=1):
        print(f"\n[{index}/{len(input_files)}] Parsing {input_path.name}")

        try:
            result = parse_dataset(input_path)

            successful += 1
            total_records += result["records"]
            total_missing += result["skipped_values"]

            print(f"  SUCCESS: {result['records']:,} records")
            print(f"  Missing observations skipped: {result['skipped_values']:,}")
            print(f"  Output: {result['output_path'].name}")

            if result["skipped_rows"]:
                print(f"  Invalid rows skipped: {result['skipped_rows']}")

        except Exception as error:
            failed += 1
            print(f"  FAILED: {error}")

    print("\n" + "=" * 65)
    print("PARSING SUMMARY")
    print("=" * 65)
    print(f"Total files: {len(input_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total valid records: {total_records:,}")
    print(f"Missing observations skipped: {total_missing:,}")

    if failed:
        print("\nSome datasets failed parsing.")
    else:
        print("\nAll datasets parsed successfully.")


if __name__ == "__main__":
    main()
