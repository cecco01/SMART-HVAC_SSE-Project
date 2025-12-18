# ------------------------------------------------------------
# raw_session.py
# ------------------------------------------------------------
# Questa classe rappresenta una RAW SESSION dal Ingestion System.
# Elabora i dati grezzi attraverso:
#   1. Riempimento dei campioni mancanti
#   2. Correzione degli outlier
#   3. Estrazione delle feature
# 
# E produce un oggetto PreparedSession.
# ------------------------------------------------------------

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional
import statistics

from prepared_session import PreparedSession


@dataclass
class RawSessionData:
    """Rappresenta una sessione grezza con tutti i suoi dati."""
    
    uuid: str
    sensors: List[Dict[str, Any]]
    relay: List[Dict[str, Any]]
    hvac: Dict[str, Any]  # Oggetto singolo, non una lista
    label: Optional[str] = None

    @staticmethod
    def from_json(data: Dict[str, Any]) -> "RawSessionData":
        """
        Costruisce un RawSessionData dal JSON grezzo ricevuto dal Ingestion System.
        Il formato atteso corrisponde a raw_session_schema.json
        Nota: sensor_record e relay_record hanno 'data' come array,
              ma hvac_record ha 'data' come oggetto singolo.
        """
        return RawSessionData(
            uuid=str(data["uuid"]),
            sensors=data.get("sensor_record", {}).get("data", []),
            relay=data.get("relay_record", {}).get("data", []),
            hvac=data.get("hvac_record", {}).get("data", {}),
            label=data.get("label", {}).get("value")
        )


    # ------------------------------------------------------------
    # RIEMPIMENTO CAMPIONI MANCANTI
    # ------------------------------------------------------------
    def fill_missing_samples(self) -> None:
        """
        Riempie i campioni mancanti usando una strategia forward-fill.
        Per sensori e relay (che sono liste), se un campo è None/null, usa l'ultimo valore valido.
        HVAC è un oggetto singolo, quindi non necessita di riempimento.
        """
        def forward_fill(records: List[Dict[str, Any]], fields: List[str]) -> None:
            """Forward-fill dei valori mancanti nei record per i campi specificati."""
            for field in fields:
                last_valid = None
                for record in records:
                    if field in record:
                        if record[field] is not None:
                            last_valid = record[field]
                        elif last_valid is not None:
                            record[field] = last_valid
        
        # Riempie i valori mancanti in ciascuna fonte (solo per array)
        forward_fill(self.sensors, ["genPower", "roomTemp", "outTemp"])
        forward_fill(self.relay, ["power_solar", "power_home"])
        # HVAC è un oggetto singolo, nessun riempimento necessario

    # ------------------------------------------------------------
    # CORREZIONE OUTLIER
    # ------------------------------------------------------------
    def correct_outliers(self) -> None:
        """
        Corregge gli outlier usando il metodo IQR (Interquartile Range).
        I valori al di fuori di [Q1 - 1.5*IQR, Q3 + 1.5*IQR] sono sostituiti con la mediana.
        Si applica solo agli array di sensori e relay. HVAC è un valore singolo.
        """
        def correct_field_outliers(records: List[Dict[str, Any]], field: str) -> None:
            """Corregge gli outlier in un campo numerico specifico usando il metodo IQR."""
            # Estrae i valori numerici non nulli
            values = [float(r[field]) for r in records if r.get(field) is not None]
            
            if len(values) < 4:  # Sono necessari almeno 4 valori per un IQR significativo
                return
            
            # Calcola Q1, Q3 e IQR
            values_sorted = sorted(values)
            n = len(values_sorted)
            q1_idx = n // 4
            q3_idx = 3 * n // 4
            q1 = values_sorted[q1_idx]
            q3 = values_sorted[q3_idx]
            iqr = q3 - q1
            
            # Calcola i limiti
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            # Calcola la mediana per la sostituzione
            median = statistics.median(values)
            
            # Sostituisce gli outlier con la mediana
            for record in records:
                if record.get(field) is not None:
                    value = float(record[field])
                    if value < lower_bound or value > upper_bound:
                        record[field] = median
        
        # Corregge gli outlier nei campi numerici (solo per array)
        for field in ["genPower", "roomTemp", "outTemp"]:
            correct_field_outliers(self.sensors, field)
        
        for field in ["power_solar", "power_home"]:
            correct_field_outliers(self.relay, field)
        
        # HVAC è un oggetto singolo, nessuna correzione degli outlier necessaria

    # ------------------------------------------------------------
    # ESTRAZIONE DELLE FEATURE
    # ------------------------------------------------------------
    def extract_features(self, epsilon: float = 1e-6) -> PreparedSession:
        """
        Calcola le feature definite nella specifica:
          (a)  meanGenPower
          (b)  solarShare
          (c)  dT_target
          (d)  dT_out
          (e)  n_target_temp_changes
          (f)  timeOfDay
          (g)  daySeason
          
        Returns:
            PreparedSession: Oggetto con le feature estratte
        """
        
        # Assicura che abbiamo dati con cui lavorare
        if not self.sensors or not self.relay or not self.hvac:
            raise ValueError("Impossibile estrarre le feature da dati vuoti")

        # ---- (a) meanGenPower ----
        gen_powers = [float(s["genPower"]) for s in self.sensors if s.get("genPower") is not None]
        mean_gen_power = statistics.fmean(gen_powers) if gen_powers else 0.0

        # ---- (b) solarShare ----
        power_solar = [float(r["power_solar"]) for r in self.relay if r.get("power_solar") is not None]
        power_home = [float(r["power_home"]) for r in self.relay if r.get("power_home") is not None]
        mean_solar = statistics.fmean(power_solar) if power_solar else 0.0
        mean_home = statistics.fmean(power_home) if power_home else 0.0

        solar_share = mean_solar / (mean_home + epsilon)

        # Ultimo campione sensore e l'unico oggetto HVAC
        last_sensor = self.sensors[-1]
        # hvac è già un oggetto singolo, non una lista
        last_hvac = self.hvac

        # ---- (c) dT_target ----
        target_temp = float(last_hvac.get("targetTemp", 0))
        room_temp = float(last_sensor.get("roomTemp", 0))
        dT_target = target_temp - room_temp

        # ---- (d) dT_out ----
        out_temp = float(last_sensor.get("outTemp", 0))
        dT_out = out_temp - room_temp

        # ---- (e) n_target_temp_changes ----
        # Poiché HVAC è un oggetto singolo, non possiamo tracciare i cambiamenti
        # Questa feature non ha senso con un singolo record HVAC
        n_changes = 0

        # ---- (f) timeOfDay ----
        last_ts = datetime.fromisoformat(str(last_hvac["timestamp"]))
        time_of_day = last_ts.hour*60 + last_ts.minute

        # ---- (g) daySeason ----
        m = last_ts.month
        if m in (3, 4, 5):
            season = 1
        elif m in (6, 7, 8):
            season = 2
        elif m in (9, 10, 11):
            season = 3
        else:  # m in (12, 1, 2)
            season = 0

        if self.label == "Off":
            label_value = 0
        elif self.label == "LowPower":
            label_value = 1
        elif self.label == "HighPower":
            label_value = 2


        # Ritorna la PreparedSession con tutte le feature
        return PreparedSession(
            UUID=self.uuid,
            meanGenPower=mean_gen_power,
            solarShare=solar_share,
            dT_target=dT_target,
            dT_out=dT_out,
            n_target_temp_changes=n_changes,
            timeOfDay=time_of_day,
            daySeason=season,
            label=label_value
        )