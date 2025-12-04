# ------------------------------------------------------------
# prepared_session.py
# ------------------------------------------------------------
# Questa classe rappresenta PREPARED SESSION,
# il risultato finale del Preparation System.
#
# I campi sono identici a quelli del rettangolo "PREPARED SESSION"
# nel data model della documentazione.
#
# Questo oggetto verrà poi convertito in JSON e inviato
# al sistema successivo nella pipeline.
# ------------------------------------------------------------

from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class PreparedSession:
    UUID: str
    meanGenPower: float
    solarShare: float
    dT_target: float
    dT_out: float
    n_target_temp_changes: int
    timeOfDay: str          # formattato come "HH:MM"
    daySeason: str          # "spring", "summer", "autumn", "winter"
    label: Optional[str] = None  # opzionale

    def to_json(self) -> dict:
        """
        Converte l'oggetto in un dizionario Python pronto per jsonify/JSON.
        """
        return asdict(self)
