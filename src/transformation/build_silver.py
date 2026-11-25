
import json
import logging
from datetime import datetime, timezone

import pandas as pd

from src.config.settings import BRONZE_DIR, MONTHS, SILVER_DIR, YEAR


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "trip_distance",
    "fare_amount",
    "total_amount",
]


def apply_rule(
    df: pd.DataFrame,
    invalid_mask: pd.Series,
    rule_name: str,
    metrics: dict,
) -> pd.DataFrame:
    removed = int(invalid_mask.sum())

    metrics[rule_name] = removed

    logger.info(
        "Regra %s: %s registros excluídos",
        rule_name,
        removed,
    )

    return df.loc[~invalid_mask].copy()


def transform_month(month: int) -> dict:
    file_name = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"
    source_path = BRONZE_DIR / file_name

    logger.info("Iniciando transformação: %s", file_name)

    df = pd.read_parquet(source_path)

    initial_count = len(df)
    metrics = {}

    # 1. Remover registros sem informações essenciais.
    missing_mask = df[REQUIRED_COLUMNS].isna().any(axis=1)

    df = apply_rule(
        df,
        missing_mask,
        "missing_required_fields",
        metrics,
    )

    # 2. Calcular a duração da viagem em minutos.
    duration = (
        df["tpep_dropoff_datetime"]
        - df["tpep_pickup_datetime"]
    )

    df["duration_minutes"] = (
        duration.dt.total_seconds() / 60
    )

    # 3. Remover tarifas negativas ou iguais a zero.
    df = apply_rule(
        df,
        df["fare_amount"] <= 0,
        "invalid_fare",
        metrics,
    )

    # 4. Remover valores totais negativos ou iguais a zero.
    df = apply_rule(
        df,
        df["total_amount"] <= 0,
        "invalid_total_amount",
        metrics,
    )

    # 5. Remover distâncias negativas ou iguais a zero.
    df = apply_rule(
        df,
        df["trip_distance"] <= 0,
        "invalid_distance",
        metrics,
    )

    # 6. Remover duração negativa ou igual a zero.
    df = apply_rule(
        df,
        df["duration_minutes"] <= 0,
        "invalid_duration",
        metrics,
    )

    # 7. Remover tarifas acima de US$ 500
    # em viagens com duração de até 5 minutos.
    high_fare_short_trip = (
        (df["fare_amount"] > 500)
        & (df["duration_minutes"] <= 5)
    )

    df = apply_rule(
        df,
        high_fare_short_trip,
        "high_fare_short_trip",
        metrics,
    )

    # 8. Salvar resultado na camada Silver.
    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    output_path = SILVER_DIR / file_name

    df.to_parquet(
        output_path,
        index=False,
        compression="snappy",
    )

    final_count = len(df)

    report = {
        "source_file": file_name,
        "processed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "initial_records": initial_count,
        "removed_by_rule": metrics,
        "total_removed": initial_count - final_count,
        "final_records": final_count,
    }

    logger.info(
        "Transformação concluída: %s | Entrada: %s | Saída: %s",
        file_name,
        initial_count,
        final_count,
    )

    return report


def run_silver():
    reports = []

    for month in MONTHS:
        report = transform_month(month)
        reports.append(report)

    report_path = SILVER_DIR / "quality_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            reports,
            file,
            indent=4,
            ensure_ascii=False,
        )

    logger.info("Relatório de qualidade salvo em: %s", report_path)


if __name__ == "__main__":
    run_silver()
