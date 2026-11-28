
from io import StringIO
import pandas as pd


class MetOfficeParser:
    """
    Parser for UK Met Office climate datasets.

    Converts the original wide-format TXT dataset
    into normalized long-format weather records.
    """

    MONTHS = [
        "jan", "feb", "mar", "apr",
        "may", "jun", "jul", "aug",
        "sep", "oct", "nov", "dec"
    ]

    SEASONS = ["win", "spr", "sum", "aut"]

    ANNUAL = ["ann"]

    PERIOD_COLUMNS = MONTHS + SEASONS + ANNUAL

    def find_header(self, content):
        """
        Locate the table header after metadata lines.
        """

        lines = content.splitlines()

        for index, line in enumerate(lines):

            columns = line.strip().lower().split()

            if (
                columns
                and columns[0] == "year"
                and all(month in columns for month in self.MONTHS)
            ):
                return index

        raise ValueError(
            "Could not locate the expected year/month header."
        )

    def parse(self, content):
        """
        Parse raw Met Office TXT content into a DataFrame.
        """

        # Step 1: Find header
        header_index = self.find_header(content)

        # Step 2: Extract tabular data
        table_content = "\n".join(
            content.splitlines()[header_index:]
        )

        # Step 3: Read data using Pandas
        df = pd.read_csv(
            StringIO(table_content),
            sep=r"\s+",
            dtype=str,
            na_values=["---", "NA", "nan"]
        )

        # Step 4: Normalize column names
        df.columns = [
            column.strip().lower()
            for column in df.columns
        ]

        if "year" not in df.columns:
            raise ValueError("Year column is missing.")

        # Step 5: Identify available observation columns
        available_periods = [
            column
            for column in self.PERIOD_COLUMNS
            if column in df.columns
        ]

        if not available_periods:
            raise ValueError("No recognized weather columns found.")

        # Step 6: Convert year into numeric format
        df["year"] = pd.to_numeric(
            df["year"],
            errors="coerce"
        )

        # Step 7: Clean and convert weather values
        for column in available_periods:

            cleaned = (
                df[column]
                .astype("string")
                .str.replace("*", "", regex=False)
                .str.replace("#", "", regex=False)
                .str.strip()
            )

            df[column] = pd.to_numeric(
                cleaned,
                errors="coerce"
            )

        # Step 8: Remove invalid year records
        df = df.dropna(subset=["year"]).copy()

        df["year"] = df["year"].astype(int)

        # Step 9: Convert wide format into long format
        result = df.melt(
            id_vars=["year"],
            value_vars=available_periods,
            var_name="period",
            value_name="value"
        )

        # Step 10: Classify observation periods
        result["period_type"] = result["period"].apply(
            lambda period:
                "monthly" if period in self.MONTHS
                else "seasonal" if period in self.SEASONS
                else "annual"
        )

        # Step 11: Remove unavailable observations
        result = result.dropna(subset=["value"])

        # Step 12: Select final columns
        result = result[
            ["year", "period_type", "period", "value"]
        ].copy()

        # Step 13: Define chronological period ordering
        period_order = {
            period: index
            for index, period in enumerate(self.PERIOD_COLUMNS)
        }

        type_order = {
            "monthly": 0,
            "seasonal": 1,
            "annual": 2
        }

        result["_type_order"] = result["period_type"].map(
            type_order
        )

        result["_period_order"] = result["period"].map(
            period_order
        )

        # Step 14: Sort chronologically
        result = (
            result.sort_values(
                ["year", "_type_order", "_period_order"]
            )
            .drop(columns=["_type_order", "_period_order"])
            .reset_index(drop=True)
        )

        return result
