
import logging

import pandas as pd

from src.config.settings import MONTHS, SILVER_DIR, YEAR


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


EXPECTED_COLUMNS = {
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee",
    "duration_minutes",
}


def validate_month(month: int) -> bool:
    file_name = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"
    file_path = SILVER_DIR / file_name

    logger.info("Iniciando validação: %s", file_name)

    if not file_path.exists():
        logger.error("Arquivo não encontrado: %s", file_path)
        return False

    try:
        df = pd.read_parquet(file_path)

        if df.empty:
            logger.error("Arquivo sem registros: %s", file_name)
            return False

        missing_columns = EXPECTED_COLUMNS - set(df.columns)

        if missing_columns:
            logger.error(
                "Colunas ausentes em %s: %s",
                file_name,
                sorted(missing_columns),
            )
            return False

        checks = {
            "pickup_datetime_null": df["tpep_pickup_datetime"].isna().sum(),
            "dropoff_datetime_null": df["tpep_dropoff_datetime"].isna().sum(),
            "invalid_fare": (df["fare_amount"] <= 0).sum(),
            "invalid_total_amount": (df["total_amount"] <= 0).sum(),
            "invalid_distance": (df["trip_distance"] <= 0).sum(),
            "invalid_duration": (df["duration_minutes"] <= 0).sum(),
            "high_fare_short_trip": (
                (df["fare_amount"] > 500)
                & (df["duration_minutes"] <= 5)
            ).sum(),
        }

        failed_checks = {
            name: int(count)
            for name, count in checks.items()
            if count > 0
        }

        if failed_checks:
            logger.error(
                "Validação reprovada em %s: %s",
                file_name,
                failed_checks,
            )
            return False

        logger.info(
            "Validação aprovada: %s | Registros: %s",
            file_name,
            len(df),
        )

        return True

    except Exception:
        logger.exception("Erro ao validar arquivo: %s", file_name)
        return False


def run_validation() -> None:
    results = []

    for month in MONTHS:
        results.append(validate_month(month))

    if not all(results):
        raise RuntimeError(
            "A validação da camada Silver apresentou falhas."
        )

    logger.info("Todos os arquivos Silver foram validados com sucesso.")


if __name__ == "__main__":
    run_validation()
