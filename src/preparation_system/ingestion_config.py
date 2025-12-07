# ------------------------------------------------------------
# ingestion_config.py
# ------------------------------------------------------------
# Questa classe rappresenta INGESTION CONFIG del data model.
# Serve per caricare dal file JSON i parametri di configurazione
# modificati manualmente dall’amministratore del sistema.
#
# Parametri:
#   - threshold: numero minimo di campioni richiesti in sensors/relay/hvac
#   - evaluation: flag di modalità evaluation
#   - development: flag di modalità development
#
# Il file JSON si trova in: 4_preparation_system/config/ingestion_config.json
# ------------------------------------------------------------

from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class IngestionConfig:
    threshold: int
    evaluation: bool
    development: bool

    @staticmethod
    def from_json(path: Path) -> "IngestionConfig":
        """
        Carica i parametri dal file JSON e costruisce l'oggetto IngestionConfig.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return IngestionConfig(
            threshold=int(data["threshold"]),
            evaluation=bool(data["evaluation"]),
            development=bool(data["development"])
        )
