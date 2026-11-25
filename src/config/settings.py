from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"

BRONZE_DIR = DATA_DIR / "bronze" / "yellow_taxi"

SILVER_DIR = DATA_DIR / "silver" / "yellow_taxi"

REFERENCE_DIR = DATA_DIR / "bronze" / "reference"

LOG_DIR = PROJECT_ROOT / "logs"

YEAR = 2025

MONTHS = [1, 2, 3]

BASE_URL = "https://d37ci6vzurychx.cloudfront.net"

TAXI_ZONE_URL = f"{BASE_URL}/misc/taxi_zone_lookup.csv"
