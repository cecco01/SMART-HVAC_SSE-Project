from typing import Any, Dict, List, Optional


class RecordDatabase:
    """
    RECORD DATABASE (Application Logic Configure Systems).

    Implementazione in memoria:
    - addRecord()
    - deleteRecord()
    - getRecords()
    - getRecordByUUID()
    """

    def __init__(self) -> None:
        self._records: List[Dict[str, Any]] = []

    def addRecord(self, record: Dict[str, Any]) -> None:
        self._records.append(record)

    def deleteRecord(self, uuid: str) -> None:
        self._records = [r for r in self._records if r.get("UUID") != uuid]

    def getRecords(self) -> List[Dict[str, Any]]:
        return list(self._records)

    def getRecordByUUID(self, uuid: str) -> Optional[Dict[str, Any]]:
        for r in self._records:
            if r.get("UUID") == uuid:
                return r
        return None
