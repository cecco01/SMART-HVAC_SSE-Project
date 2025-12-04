# ------------------------------------------------------------
# record_database.py
# ------------------------------------------------------------
# RECORD DATABASE è un semplice contenitore in memoria
# per mantenere i raw record temporaneamente.
#
# Serve per rispettare il sequence diagram "Configure Systems":
#   addRecord → createRawSession → deleteRecord
#
# Non è un vero database: è una lista in Python.
# ------------------------------------------------------------

from typing import Any, Dict, List, Optional


class RecordDatabase:
    def __init__(self) -> None:
        # Lista interna di record JSON
        self._records: List[Dict[str, Any]] = []

    def addRecord(self, record: Dict[str, Any]) -> None:
        """Aggiunge un raw record nella memoria."""
        self._records.append(record)

    def deleteRecord(self, uuid: str) -> None:
        """Elimina dalla lista il record con quell'UUID."""
        self._records = [r for r in self._records if r.get("UUID") != uuid]

    def getRecords(self) -> List[Dict[str, Any]]:
        """Ritorna tutti i record."""
        return list(self._records)

    def getRecordByUUID(self, uuid: str) -> Optional[Dict[str, Any]]:
        """Restituisce il record che ha quell'UUID, se esiste."""
        for r in self._records:
            if r.get("UUID") == uuid:
                return r
        return None
