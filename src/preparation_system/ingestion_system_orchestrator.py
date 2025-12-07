# ------------------------------------------------------------
# ingestion_system_orchestrator.py
# ------------------------------------------------------------
# Questa classe è la traduzione diretta del sequence diagram:
#
#   run()
#     → addRecord()
#     → createRawSession()
#     → deleteRecord()
#     → checkSamples()
#     → correctSamples()
#     → extractFeatures()
#
# L’orchestrator coordina l’intero Preparation System.
# ------------------------------------------------------------

from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, Optional

from .ingestion_config import IngestionConfig
from .record_database import RecordDatabase
from .session_raw import SessionRaw
from .prepared_session import PreparedSession


class IngestionSystemOrchestrator:
    def __init__(self, config_path: Optional[Path] = None) -> None:
        """
        All'avvio:
        - carica la configurazione JSON,
        - crea il RecordDatabase vuoto.
        """
        if config_path is None:
            config_path = Path(__file__).parent / "config" / "ingestion_config.json"

        self.ingestionConfig = IngestionConfig.from_json(config_path)
        self.database = RecordDatabase()

    # ------------------------------------------------------------
    def storageInit(self) -> None:
        """Reset del RECORD DATABASE (opzionale)."""
        self.database = RecordDatabase()

    # ------------------------------------------------------------
    def ingestRecord(self, raw_record: Dict[str, Any]) -> None:
        """addRecord() nel sequence diagram."""
        self.database.addRecord(raw_record)

    # ------------------------------------------------------------
    def createRawSession(self, uuid: str) -> SessionRaw:
        """createRawSession() nel diagramma."""
        record = self.database.getRecordByUUID(uuid)
        if record is None:
            raise ValueError(f"No record found for UUID={uuid}")
        return SessionRaw.from_json(record, self.ingestionConfig)

    # ------------------------------------------------------------
    def deleteRawSession(self, uuid: str) -> None:
        """deleteRecord() nel diagramma."""
        self.database.deleteRecord(uuid)

    # ------------------------------------------------------------
    def run(self, raw_record: Dict[str, Any]) -> PreparedSession:
        """
        Implementazione completa del sequence diagram.
        """
        uuid = str(raw_record["UUID"])   # identifichiamo la sessione

        # 1) addRecord()
        self.ingestRecord(raw_record)

        # 2) createRawSession()
        raw_session = self.createRawSession(uuid)

        # 3) deleteRecord()
        self.deleteRawSession(uuid)

        # 4) checkSamples()
        if not raw_session.checkSamples():
            raise ValueError("Not enough samples in raw session")

        # 5) correctSamples()
        raw_session.correctSamples()

        # 6) extractFeatures() → PreparedSession
        prepared_session = raw_session.extractFeatures()

        return prepared_session
