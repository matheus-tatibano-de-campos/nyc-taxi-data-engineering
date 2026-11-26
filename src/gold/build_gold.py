
import logging

import pandas as pd

from src.config.settings import (
    END_DATE,
    GOLD_DIR,
    MONTHS,
    REFERENCE_DIR,
    SILVER_DIR,
    START_DATE,
    YEAR,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def load_silver_data() -> pd.DataFrame:
    dataframes = []

    for month in MONTHS:
        file_name = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"
        file_path = SILVER_DIR / file_name

        logger.info("Carregando arquivo Silver: %s", file_name)

        df = pd.read_parquet(file_path)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)

    logger.info(
        "Dados Silver carregados: %s registros",
        len(combined_df),
    )

    return combined_df


def filter_analytical_period(df: pd.DataFrame) -> pd.DataFrame:
    logger.info(
        "Aplicando período analítico: %s até %s",
        START_DATE,
        END_DATE,
    )

    start_date = pd.Timestamp(START_DATE)
    end_date = pd.Timestamp(END_DATE) + pd.Timedelta(days=1)

    filtered_df = df.loc[
        (df["tpep_pickup_datetime"] >= start_date)
        & (df["tpep_pickup_datetime"] < end_date)
    ].copy()

    logger.info(
        "Registros dentro do período analítico: %s",
        len(filtered_df),
    )

    logger.info(
        "Registros fora do período analítico: %s",
        len(df) - len(filtered_df),
    )

    return filtered_df


def build_daily_metrics(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Construindo métricas diárias")

    daily_metrics = (
        df.groupby(df["tpep_pickup_datetime"].dt.date)
        .agg(
            total_trips=("VendorID", "size"),
            total_revenue=("total_amount", "sum"),
            average_fare=("fare_amount", "mean"),
            average_distance=("trip_distance", "mean"),
            average_duration=("duration_minutes", "mean"),
            total_passengers=("passenger_count", "sum"),
        )
        .reset_index()
        .rename(columns={"tpep_pickup_datetime": "trip_date"})
    )

    daily_metrics["trip_date"] = pd.to_datetime(
        daily_metrics["trip_date"]
    )

    return daily_metrics


def build_hourly_metrics(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Construindo métricas horárias")

    hourly_df = df.copy()

    hourly_df["pickup_hour"] = (
        hourly_df["tpep_pickup_datetime"].dt.hour
    )

    hourly_metrics = (
        hourly_df.groupby("pickup_hour")
        .agg(
            total_trips=("VendorID", "size"),
            total_revenue=("total_amount", "sum"),
            average_fare=("fare_amount", "mean"),
            average_duration=("duration_minutes", "mean"),
        )
        .reset_index()
        .sort_values("pickup_hour")
    )

    return hourly_metrics


def load_zone_lookup() -> pd.DataFrame:
    file_path = REFERENCE_DIR / "taxi_zone_lookup.csv"

    logger.info("Carregando referência de zonas: %s", file_path.name)

    zone_lookup = pd.read_csv(file_path)

    required_columns = {"LocationID", "Zone", "Borough"}

    missing_columns = required_columns - set(zone_lookup.columns)

    if missing_columns:
        raise ValueError(
            f"Colunas ausentes no arquivo de zonas: {missing_columns}"
        )

    zone_lookup = zone_lookup.rename(
        columns={
            "LocationID": "zone_id",
            "Zone": "zone",
            "Borough": "borough",
        }
    )

    zone_lookup = zone_lookup[
        ["zone_id", "zone", "borough"]
    ]

    if zone_lookup["zone_id"].duplicated().any():
        raise ValueError(
            "O arquivo de referência contém IDs de zonas duplicados."
        )

    return zone_lookup


def build_zone_metrics(
    df: pd.DataFrame,
    zone_lookup: pd.DataFrame,
) -> pd.DataFrame:
    logger.info("Construindo métricas geográficas")

    pickup_metrics = (
        df.groupby("PULocationID")
        .agg(
            total_trips=("VendorID", "size"),
            total_revenue=("total_amount", "sum"),
            average_distance=("trip_distance", "mean"),
        )
        .reset_index()
        .rename(columns={"PULocationID": "zone_id"})
    )

    pickup_metrics["movement_type"] = "pickup"

    dropoff_metrics = (
        df.groupby("DOLocationID")
        .agg(
            total_trips=("VendorID", "size"),
            total_revenue=("total_amount", "sum"),
            average_distance=("trip_distance", "mean"),
        )
        .reset_index()
        .rename(columns={"DOLocationID": "zone_id"})
    )

    dropoff_metrics["movement_type"] = "dropoff"

    zone_metrics = pd.concat(
        [pickup_metrics, dropoff_metrics],
        ignore_index=True,
    )

    zone_metrics = zone_metrics.merge(
        zone_lookup,
        on="zone_id",
        how="left",
    )

    unmatched_zones = zone_metrics["zone"].isna().sum()

    zone_metrics["zone"] = zone_metrics["zone"].fillna("Unknown")
    zone_metrics["borough"] = zone_metrics["borough"].fillna("Unknown")

    if unmatched_zones:
        logger.info(
            "Registros associados a zonas desconhecidas: %s",
            unmatched_zones,
        )

    zone_metrics = zone_metrics[
        [
            "zone_id",
            "zone",
            "borough",
            "movement_type",
            "total_trips",
            "total_revenue",
            "average_distance",
        ]
    ]

    zone_metrics = zone_metrics.sort_values(
        ["movement_type", "zone_id"]
    ).reset_index(drop=True)

    logger.info(
        "Métricas geográficas construídas: %s registros",
        len(zone_metrics),
    )

    return zone_metrics


def build_payment_metrics(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Construindo métricas por forma de pagamento")

    payment_metrics = (
        df.groupby("payment_type")
        .agg(
            total_trips=("VendorID", "size"),
            total_revenue=("total_amount", "sum"),
            average_fare=("fare_amount", "mean"),
        )
        .reset_index()
    )

    total_trips = payment_metrics["total_trips"].sum()

    payment_metrics["trip_percentage"] = (
        payment_metrics["total_trips"] / total_trips * 100
    )

    payment_metrics = payment_metrics.sort_values(
        "payment_type"
    ).reset_index(drop=True)

    return payment_metrics


def run_gold() -> None:
    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    df = load_silver_data()
    df = filter_analytical_period(df)

    zone_lookup = load_zone_lookup()

    daily_metrics = build_daily_metrics(df)
    hourly_metrics = build_hourly_metrics(df)
    zone_metrics = build_zone_metrics(df, zone_lookup)
    payment_metrics = build_payment_metrics(df)

    daily_path = GOLD_DIR / "gold_daily_metrics.parquet"
    hourly_path = GOLD_DIR / "gold_hourly_metrics.parquet"
    zone_path = GOLD_DIR / "gold_zone_metrics.parquet"
    payment_path = GOLD_DIR / "gold_payment_metrics.parquet"

    daily_metrics.to_parquet(
        daily_path,
        index=False,
        compression="snappy",
    )

    hourly_metrics.to_parquet(
        hourly_path,
        index=False,
        compression="snappy",
    )

    zone_metrics.to_parquet(
        zone_path,
        index=False,
        compression="snappy",
    )

    payment_metrics.to_parquet(
        payment_path,
        index=False,
        compression="snappy",
    )

    logger.info(
        "Métricas diárias salvas: %s registros",
        len(daily_metrics),
    )

    logger.info(
        "Métricas horárias salvas: %s registros",
        len(hourly_metrics),
    )

    logger.info(
        "Métricas geográficas salvas: %s registros",
        len(zone_metrics),
    )

    logger.info(
        "Métricas de pagamento salvas: %s registros",
        len(payment_metrics),
    )

    logger.info("Construção da Gold concluída.")


if __name__ == "__main__":
    run_gold()
