
from io import StringIO
import pandas as pd


class MetOfficeParser:

    MONTHS = [
        "jan", "feb", "mar", "apr",
        "may", "jun", "jul", "aug",
        "sep", "oct", "nov", "dec"
    ]

    SEASONS = ["win", "spr", "sum", "aut"]

    ANNUAL = ["ann"]

    PERIOD_COLUMNS = MONTHS + SEASONS + ANNUAL

    def find_header(self, content):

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
            "Could not locate the expected data header."
        )

    def parse(self, content):

        header_index = self.find_header(content)

        table_content = "\n".join(
            content.splitlines()[header_index:]
        )

        df = pd.read_csv(
            StringIO(table_content),
            sep=r"\s+",
            dtype=str,
            na_values=["---", "NA", "nan"]
        )

        df.columns = [
            column.strip().lower()
            for column in df.columns
        ]

        if "year" not in df.columns:
            raise ValueError("Year column missing.")

        available_periods = [
            column
            for column in self.PERIOD_COLUMNS
            if column in df.columns
        ]

        if not available_periods:
            raise ValueError("No weather columns found.")

        df["year"] = pd.to_numeric(
            df["year"],
            errors="coerce"
        )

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

        df = df.dropna(subset=["year"]).copy()

        df["year"] = df["year"].astype(int)

        result = df.melt(
            id_vars=["year"],
            value_vars=available_periods,
            var_name="period",
            value_name="value"
        )

        result["period_type"] = result["period"].apply(
            lambda p:
                "monthly" if p in self.MONTHS
                else "seasonal" if p in self.SEASONS
                else "annual"
        )

        result = result.dropna(subset=["value"])

        result = result[
            ["year", "period_type", "period", "value"]
        ]

        result = result.sort_values(
            ["year", "period_type", "period"]
        ).reset_index(drop=True)

        return result
