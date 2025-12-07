# ------------------------------------------------------------
# session_raw.py
# ------------------------------------------------------------
# Questa classe rappresenta SESSION RAW del data model.
#
# È costruita partendo dal raw JSON ricevuto dal sistema precedente,
# e contiene:
#   - Parametri (threshold, evaluation, development)
#   - Dati grezzi: sensors, relay, hvac, label
#
# Implementa i tre metodi principali richiesti dal sequence diagram:
#   ✓ checkSamples()
#   ✓ correctSamples()
#   ✓ extractFeatures()
#
# Alla fine produce un oggetto PreparedSession.
# ------------------------------------------------------------

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional
import statistics

from .ingestion_config import IngestionConfig
from .prepared_session import PreparedSession


@dataclass
class SessionRaw:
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
        Costruisce una SessionRaw dai dati grezzi (raw JSON) e dalla config.
        Se nel JSON mancano threshold/evaluation/development → usa i valori di default.
        """
        return SessionRaw(
            UUID=str(data["UUID"]),
            threshold=int(data.get("threshold", cfg.threshold)),
            evaluation=bool(data.get("evaluation", cfg.evaluation)),
            development=bool(data.get("development", cfg.development)),
            sensors=list(data.get("sensors", [])),
            relay=list(data.get("relay", [])),
            hvac=list(data.get("hvac", [])),
            label=data.get("label")
        )

    # ------------------------------------------------------------
    # CHECK SAMPLES
    # ------------------------------------------------------------
    def checkSamples(self) -> bool:
        """
        Verifica che ci siano almeno 'threshold' campioni per ciascuna sorgente.
        Se non è così → la sessione è considerata non valida.
        """
        return (
            len(self.sensors) >= self.threshold and
            len(self.relay)   >= self.threshold and
            len(self.hvac)    >= self.threshold
        )

    # ------------------------------------------------------------
    # CORRECT SAMPLES
    # ------------------------------------------------------------
    def correctSamples(self) -> None:
        """
        Pulisce i dati:
        - Rimuove i record con campi mancanti
        - Ordina ogni lista di record per timestamp
        """

        # Funzioni di validazione dei dati
        def _valid_sensor(s):
            return "timestamp" in s and all(k in s for k in ("genPower", "roomTemp", "outTemp"))

        def _valid_relay(r):
            return "timestamp" in r and all(k in r for k in ("power_solar", "power_home"))

        def _valid_hvac(h):
            return "timestamp" in h and all(k in h for k in ("powerConsumption", "status", "mode", "targetTemp"))

        # Parsing timestamp
        def _ts(item):
            return datetime.fromisoformat(str(item["timestamp"]))

        # Filtraggio + ordinamento
        self.sensors = sorted([s for s in self.sensors if _valid_sensor(s)], key=_ts)
        self.relay   = sorted([r for r in self.relay   if _valid_relay(r)],   key=_ts)
        self.hvac    = sorted([h for h in self.hvac    if _valid_hvac(h)],    key=_ts)

    # ------------------------------------------------------------
    # FEATURE EXTRACTION
    # ------------------------------------------------------------
    def extractFeatures(self, epsilon: float = 1e-6) -> PreparedSession:
        """
        Calcola le feature definite dal topic:
          (a)  meanGenPower
          (b)  solarShare
          (c)  dT_target
          (d)  dT_out
          (e)  n_target_temp_changes
          (f)  timeOfDay
          (g)  daySeason
        """

        # ---- (a) meanGenPower ----
        gen_powers = [float(s["genPower"]) for s in self.sensors]
        mean_gen_power = statistics.fmean(gen_powers) if gen_powers else 0.0

        # ---- (b) solarShare ----
        power_solar = [float(r["power_solar"]) for r in self.relay]
        power_home  = [float(r["power_home"])  for r in self.relay]
        mean_solar = statistics.fmean(power_solar) if power_solar else 0.0
        mean_home  = statistics.fmean(power_home)  if power_home  else 0.0

        solar_share = mean_solar / (mean_home + epsilon)

        # Ultimi campioni
        last_sensor = self.sensors[-1]
        last_hvac   = self.hvac[-1]

        # ---- (c) dT_target ----
        dT_target = float(last_hvac["targetTemp"]) - float(last_sensor["roomTemp"])

        # ---- (d) dT_out ----
        dT_out = float(last_sensor["outTemp"]) - float(last_sensor["roomTemp"])

        # ---- (e) n_target_temp_changes ----
        target_temps = [float(h["targetTemp"]) for h in self.hvac]
        n_changes = 0
        if target_temps:
            prev = target_temps[0]
            for t in target_temps[1:]:
                if t != prev:
                    n_changes += 1
                prev = t

        # ---- (f) timeOfDay ----
        last_ts = datetime.fromisoformat(str(last_hvac["timestamp"]))
        time_of_day = last_ts.strftime("%H:%M")

        # ---- (g) daySeason ----
        m = last_ts.month
        if   m in (3, 4, 5):   season = "spring"
        elif m in (6, 7, 8):   season = "summer"
        elif m in (9, 10, 11): season = "autumn"
