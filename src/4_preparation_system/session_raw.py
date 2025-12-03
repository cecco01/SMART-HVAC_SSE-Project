from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional
import statistics

from .ingestion_config import IngestionConfig
from .prepared_session import PreparedSession

@dataclass
class SessionRaw:
    """
    SESSION RAW (Application Logic).

    Tiene sia i parametri threshold/evaluation/development,
    sia i dati RAW che arrivano dal RECORD (LABELS, SENSORS, RELAY, HVAC).
    """
    UUID: str
    threshold: int
    evaluation: bool
    development: bool
    sensors: List[Dict[str, Any]]
    relay: List[Dict[str, Any]]
    hvac: List[Dict[str, Any]]
    label: Optional[str] = None

    @staticmethod
    def from_json(data: Dict[str, Any], cfg: IngestionConfig) -> "SessionRaw":
        """
        Costruisce una SessionRaw a partire dal JSON grezzo + config.
        Se nel JSON mancano threshold/evaluation/development, usa i valori di default.
        """
        return SessionRaw(
            UUID=str(data["UUID"]),
            threshold=int(data.get("threshold", cfg.threshold)),
            evaluation=bool(data.get("evaluation", cfg.evaluation)),
            development=bool(data.get("development", cfg.development)),
            sensors=list(data.get("sensors", [])),
            relay=list(data.get("relay", [])),
            hvac=list(data.get("hvac", [])),
            label=data.get("label"),
        )

    # ---------- Metodi richiesti dal diagramma ----------

    def checkSamples(self) -> bool:
        """
        Verifica che ci siano almeno 'threshold' campioni
        in ciascuna sorgente (sensors, relay, hvac).
        """
        return (
            len(self.sensors) >= self.threshold
            and len(self.relay) >= self.threshold
            and len(self.hvac) >= self.threshold
        )

    def correctSamples(self) -> None:
        """
        Corregge i campioni:
        - rimuove record incompleti
        - ordina ogni lista per timestamp
        """
        def _valid_sensor(s: Dict[str, Any]) -> bool:
            return "timestamp" in s and all(k in s for k in ("genPower", "roomTemp", "outTemp"))

        def _valid_relay(r: Dict[str, Any]) -> bool:
            return "timestamp" in r and all(k in r for k in ("power_solar", "power_home"))

        def _valid_hvac(h: Dict[str, Any]) -> bool:
            return "timestamp" in h and all(k in h for k in ("powerConsumption", "status", "mode", "targetTemp"))

        def _ts(item: Dict[str, Any]) -> datetime:
            return datetime.fromisoformat(str(item["timestamp"]))

        self.sensors = sorted([s for s in self.sensors if _valid_sensor(s)], key=_ts)
        self.relay   = sorted([r for r in self.relay if _valid_relay(r)], key=_ts)
        self.hvac    = sorted([h for h in self.hvac if _valid_hvac(h)], key=_ts)

    def extractFeatures(self, epsilon: float = 1e-6) -> PreparedSession:
        """
        Calcola le feature della PREPARED SESSION:
        - meanGenPower
        - solarShare
        - dT_target
        - dT_out
        - n_target_temp_changes
        - timeOfDay
        - daySeason
        """
        # meanGenPower
        gen_powers = [float(s["genPower"]) for s in self.sensors]
        mean_gen_power = statistics.fmean(gen_powers) if gen_powers else 0.0

        # solarShare = mean(power_solar) / (mean(power_home) + epsilon)
        power_solar = [float(r["power_solar"]) for r in self.relay]
        power_home  = [float(r["power_home"])  for r in self.relay]
        mean_solar  = statistics.fmean(power_solar) if power_solar else 0.0
        mean_home   = statistics.fmean(power_home)  if power_home  else 0.0
        solar_share = mean_solar / (mean_home + epsilon)

        # prendo l'ultimo campione come riferimento per temperature e tempo
        last_sensor = self.sensors[-1]
        last_hvac   = self.hvac[-1]

        # dT_target = targetTemp_last - roomTemp_last
        dT_target = float(last_hvac["targetTemp"]) - float(last_sensor["roomTemp"])

        # dT_out = outTemp_last - roomTemp_last
        dT_out = float(last_sensor["outTemp"]) - float(last_sensor["roomTemp"])

        # n_target_temp_changes = numero cambi in targetTemp
        target_temps = [float(h["targetTemp"]) for h in self.hvac]
        n_changes = 0
        if target_temps:
            prev = target_temps[0]
            for t in target_temps[1:]:
                if t != prev:
                    n_changes += 1
                prev = t

        # timeOfDay (ultimo timestamp HVAC) -> "HH:MM"
        last_ts = datetime.fromisoformat(str(last_hvac["timestamp"]))
        time_of_day = last_ts.strftime("%H:%M")

        # daySeason: "spring/summer/autumn/winter"
        m = last_ts.month
        if m in (3, 4, 5):
            season = "spring"
        elif m in (6, 7, 8):
            season = "summer"
        elif m in (9, 10, 11):
            season = "autumn"
        else:
            season = "winter"

        return PreparedSession(
            UUID=self.UUID,
            meanGenPower=mean_gen_power,
            solarShare=solar_share,
            dT_target=dT_target,
            dT_out=dT_out,
            n_target_temp_changes=n_changes,
            timeOfDay=time_of_day,
            daySeason=season,
            label=self.label,
        )
