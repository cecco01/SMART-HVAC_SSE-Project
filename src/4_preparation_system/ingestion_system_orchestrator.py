from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from .ingestion_config import IngestionConfig
from .record_database import RecordDatabase
from .session_raw import SessionRaw
from .prepared_session import PreparedSession


class IngestionSystemOrchestrator:
    """
    INGESTION SYSTEM ORCHESTRATOR (Application Logic Configure Systems).
    Implementa il flusso del sequence diagram.
    """

    def __init__(self, config_path: Optional[Path] = None) -> None:
        if config_path is None:
            config_path = Path(__file__).parent / "config" / "ingestion_config.json"

        self.ingestionConfig: IngestionConfig = IngestionConfig.from_json(config_path)
        self.database: RecordDatabase = RecordDatabase()

    # --- metodi del diagramma ---

    def storageInit(self) -> None:
        """Inizializza il RECORD DATABASE."""
        self.database = RecordDatabase()

    def ingestRecord(self, raw_record: Dict[str, Any]) -> None:
        """addRecord() nel diagramma."""
        self.database.addRecord(raw_record)

    def createRawSession(self, uuid: str) -> SessionRaw:
        """createRawSession() nel diagramma."""
        record = self.database.getRecordByUUID(uuid)
        if record is None:
            raise ValueError(f"No record found for UUID={uuid}")
        return SessionRaw.from_json(record, self.ingestionConfig)

    def deleteRawSession(self, uuid: str) -> None:
        """deleteRecord() nel diagramma."""
        self.database.deleteRecord(uuid)

    def run(self, raw_record: Dict[str, Any]) -> PreparedSession:
        """
        Implementa l'intero flusso del sequence diagram:

        run():
          addRecord()
          createRawSession()
          deleteRecord()
          checkSamples()
          correctSamples()
          extractFeatures() -> PreparedSession
        """
        uuid = str(raw_record["UUID"])

        # addRecord()
        self.ingestRecord(raw_record)

        # createRawSession()
        raw_session = self.createRawSession(uuid)

        # deleteRecord()
        self.deleteRawSession(uuid)

        # checkSamples()
        if not raw_session.checkSamples():
            raise ValueError("Not enough samples in raw session")

        # correctSamples()
        raw_session.correctSamples()

        # extractFeatures() + prepareSession
        prepared_session = raw_session.extractFeatures()

        return prepared_session
