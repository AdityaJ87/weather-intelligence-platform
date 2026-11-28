from pathlib import Path
from scripts.data_parser import MetOfficeParser

raw_file = Path("data/raw/Tmax_date_UK.txt")

content = raw_file.read_text(encoding="utf-8")

parser = MetOfficeParser()

df = parser.parse(content)

print("\nActual Met Office parsing results")
print("-" * 40)

print("Total records:", len(df))
print("First year:", df["year"].min())
print("Last year:", df["year"].max())

print("\nPeriod counts:")
print(df["period_type"].value_counts())

print("\nFirst 10 records:")
print(df.head(10).to_string(index=False))

output = Path("data/processed/Tmax_date_UK.csv")

df.to_csv(output, index=False)

print("\nCSV saved:", output)