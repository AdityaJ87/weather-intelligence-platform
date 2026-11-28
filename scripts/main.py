
from scripts.metoffice_client import MetOfficeClient
from scripts.data_parser import MetOfficeParser

from scripts.config import (
    DEFAULT_PARAMETER,
    DEFAULT_TIMESCALE,
    DEFAULT_REGION,
    PROCESSED_DATA_DIR,
)


def run_pipeline():

    print("=" * 60)
    print("FARMSETU WEATHER INTELLIGENCE PLATFORM")
    print("=" * 60)

    client = MetOfficeClient()

    try:
        # STEP 1: Download source data
        print("\n[1/4] Fetching Met Office dataset...")

        raw_content = client.fetch_dataset(
            parameter=DEFAULT_PARAMETER,
            timescale=DEFAULT_TIMESCALE,
            region=DEFAULT_REGION,
        )

        print("Download successful.")

        # STEP 2: Parse source data
        print("\n[2/4] Parsing weather data...")

        parser = MetOfficeParser()
        weather_df = parser.parse(raw_content)

        print("Parsing successful.")

        # STEP 3: Validate records
        print("\n[3/4] Validating records...")

        if weather_df.empty:
            raise ValueError("No valid weather records found.")

        if weather_df["value"].isna().any():
            raise ValueError("Missing values found in parsed data.")

        print(f"Total records: {len(weather_df)}")

        print(
            f"Year range: {weather_df['year'].min()} - "
            f"{weather_df['year'].max()}"
        )

        print("\nPeriod distribution:")
        print(weather_df["period_type"].value_counts())

        # STEP 4: Save processed dataset
        print("\n[4/4] Saving processed dataset...")

        filename = (
            f"{DEFAULT_PARAMETER}_"
            f"{DEFAULT_TIMESCALE}_"
            f"{DEFAULT_REGION}.csv"
        )

        output_file = PROCESSED_DATA_DIR / filename

        weather_df.to_csv(
            output_file,
            index=False,
        )

        print(f"Saved to: {output_file}")

        print("\nFirst 10 records:")
        print(weather_df.head(10).to_string(index=False))

        print("\n" + "=" * 60)
        print("PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 60)

    finally:
        client.close()


if __name__ == "__main__":
    run_pipeline()
