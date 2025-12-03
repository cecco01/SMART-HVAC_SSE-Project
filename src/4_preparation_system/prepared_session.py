from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class PreparedSession:
    """
    PREPARED SESSION (data model Configure Systems).

    UUID : text
    meanGenPower : float
    solarShare : float
    dT_target : float
    dT_out : float
    n_target_temp_changes : int
    timeOfDay : time  (qui come stringa "HH:MM")
    daySeason : text  (es. "winter")
    label : text (opzionale, dalla tabella LABELS)
    """
    UUID: str
    meanGenPower: float
    solarShare: float
    dT_target: float
    dT_out: float
    n_target_temp_changes: int
    timeOfDay: str
    daySeason: str
    label: Optional[str] = None

    def to_json(self) -> dict:
        """
        Converte l'oggetto in dizionario pronto per jsonify/JSON.
        """
        return asdict(self)
