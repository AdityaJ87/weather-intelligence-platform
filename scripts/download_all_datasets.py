
"""
Download all configured UK Met Office climate datasets.

Successful downloads are stored in data/raw/.
A CSV manifest records successful and failed attempts.
"""

import csv
import time
from pathlib import Path

from scripts.dataset_catalog import get_dataset_combinations
from scripts.config import RAW_DATA_DIR, PROCESSED_DATA_DIR
from scripts.metoffice_client import MetOfficeClient


MANIFEST_FILE = PROCESSED_DATA_DIR / "dataset_download_manifest.csv"


def validate_download(content):
    """Perform basic validation on the downloaded text."""

    if not content or not content.strip():
        raise ValueError("Downloaded file is empty.")

    if "year" not in content.lower():
        raise ValueError("Expected year header was not found.")

    return True


def download_all_datasets():
    combinations = get_dataset_combinations()

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    client = MetOfficeClient()

    print("=" * 65)
    print("UK MET OFFICE - MULTI-DATASET DOWNLOADER")
    print("=" * 65)

    print(f"Total configured datasets: {len(combinations)}")
    print()

    try:
        for index, dataset in enumerate(combinations, start=1):

            parameter = dataset["parameter"]
            region = dataset["region"]
            timescale = dataset["timescale"]

            filename = f"{parameter}_{timescale}_{region}.txt"
            filepath = RAW_DATA_DIR / filename

            print(
                f"[{index}/{len(combinations)}] "
                f"Downloading {parameter} | {region} | {timescale}"
            )

            result = {
                "parameter": parameter,
                "region": region,
                "timescale": timescale,
                "status": "failed",
                "filename": filename,
                "size_bytes": 0,
                "message": "",
            }

            try:
                content = client.fetch_dataset(
                    parameter,
                    timescale,
                    region,
                    save=True,
                )

                validate_download(content)

                if not filepath.exists():
                    raise FileNotFoundError(
                        f"Expected download file not found: {filepath}"
                    )

                file_size = filepath.stat().st_size

                result["status"] = "downloaded"
                result["size_bytes"] = file_size
                result["message"] = "Download successful"

                print(
                    f"  SUCCESS | {file_size:,} bytes"
                )

            except Exception as error:

                result["message"] = str(error)

                print(f"  FAILED | {error}")

            results.append(result)

            # Small delay between requests
            time.sleep(0.5)

    finally:
        client.close()

    # Save download manifest
    with open(
        MANIFEST_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        fieldnames = [
            "parameter",
            "region",
            "timescale",
            "status",
            "filename",
            "size_bytes",
            "message",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(results)

    successful = sum(
        item["status"] == "downloaded"
        for item in results
    )

    failed = len(results) - successful

    print()
    print("=" * 65)
    print("DOWNLOAD SUMMARY")
    print("=" * 65)

    print(f"Total datasets : {len(results)}")
    print(f"Successful     : {successful}")
    print(f"Failed         : {failed}")

    print(f"\nManifest saved: {MANIFEST_FILE}")

    if failed:
        print("\nFailed datasets:")

        for item in results:
            if item["status"] == "failed":
                print(
                    f"- {item['parameter']} / {item['region']}: "
                    f"{item['message']}"
                )

    return results


if __name__ == "__main__":
    download_all_datasets()
