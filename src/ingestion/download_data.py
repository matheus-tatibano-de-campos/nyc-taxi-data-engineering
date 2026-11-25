
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.config.settings import (
    BASE_URL,
    BRONZE_DIR,
    MONTHS,
    REFERENCE_DIR,
    TAXI_ZONE_URL,
    YEAR,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

MANIFEST_PATH = BRONZE_DIR / "ingestion_manifest.json"


def download_file(url: str, destination: Path) -> dict | None:
    if destination.exists():
        logger.info("Arquivo já existe: %s", destination.name)
        return None

    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = destination.with_suffix(
        destination.suffix + ".part"
    )

    sha256 = hashlib.sha256()
    file_size = 0

    try:
        with requests.get(
            url,
            stream=True,
            timeout=(15, 120),
        ) as response:
            response.raise_for_status()

            with temporary_file.open("wb") as file:
                for chunk in response.iter_content(
                    chunk_size=1024 * 1024
                ):
                    if chunk:
                        file.write(chunk)
                        sha256.update(chunk)
                        file_size += len(chunk)

        if destination.suffix == ".parquet":
            with temporary_file.open("rb") as file:
                header = file.read(4)
                file.seek(-4, 2)
                footer = file.read(4)

            if header != b"PAR1" or footer != b"PAR1":
                raise ValueError("Arquivo Parquet inválido.")

        temporary_file.replace(destination)

        metadata = {
            "file_name": destination.name,
            "source_url": url,
            "file_size_bytes": file_size,
            "sha256": sha256.hexdigest(),
            "ingested_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "status": "success",
        }

        logger.info("Download concluído: %s", destination.name)

        return metadata

    except Exception:
        temporary_file.unlink(missing_ok=True)
        logger.exception("Erro no download: %s", destination.name)
        raise


def save_manifest(records: list[dict]) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)

    existing_records = []

    if MANIFEST_PATH.exists():
        with MANIFEST_PATH.open("r", encoding="utf-8") as file:
            existing_records = json.load(file)

    existing_names = {
        record["file_name"] for record in existing_records
    }

    for record in records:
        if record["file_name"] not in existing_names:
            existing_records.append(record)

    with MANIFEST_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            existing_records,
            file,
            indent=4,
            ensure_ascii=False,
        )


def run_ingestion() -> None:
    ingestion_records = []

    # Ingestão dos arquivos mensais de viagens
    for month in MONTHS:
        file_name = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"

        url = f"{BASE_URL}/trip-data/{file_name}"
        destination = BRONZE_DIR / file_name

        logger.info("Iniciando ingestão: %s", file_name)

        metadata = download_file(url, destination)

        if metadata:
            ingestion_records.append(metadata)

    # Ingestão da tabela de referência geográfica
    zone_destination = REFERENCE_DIR / "taxi_zone_lookup.csv"

    logger.info("Iniciando ingestão da tabela Taxi Zones")

    metadata = download_file(
        TAXI_ZONE_URL,
        zone_destination,
    )

    if metadata:
        ingestion_records.append(metadata)

    if ingestion_records:
        save_manifest(ingestion_records)

    logger.info("Processo de ingestão finalizado.")


if __name__ == "__main__":
    run_ingestion()
