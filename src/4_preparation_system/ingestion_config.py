from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class IngestionConfig:
    """
    Classe INGESTION CONFIG (data model Configure Systems).
    """
    threshold: int       # numero minimo di campioni per considerare valida la sessione
    evaluation: bool
    development: bool

    @staticmethod
    def from_json(path: Path) -> "IngestionConfig":
        """
        Carica la configurazione da un file JSON.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return IngestionConfig(
            threshold=int(data["threshold"]),
            evaluation=bool(data["evaluation"]),
            development=bool(data["development"]),
        )
