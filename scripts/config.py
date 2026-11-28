import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

METOFFICE_BASE_URL = os.getenv(
    "METOFFICE_BASE_URL",
    "https://www.metoffice.gov.uk/pub/data/weather/uk/climate/datasets"
)

DEFAULT_PARAMETER = os.getenv("DEFAULT_PARAMETER", "Tmax")
DEFAULT_TIMESCALE = os.getenv("DEFAULT_TIMESCALE", "date")
DEFAULT_REGION = os.getenv("DEFAULT_REGION", "UK")

REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)