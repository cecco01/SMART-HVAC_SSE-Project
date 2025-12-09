# ------------------------------------------------------------
# raw_session.py
# ------------------------------------------------------------
# This class represents a RAW SESSION from the Ingestion System.
# It processes raw data through:
#   1. Filling missing samples
#   2. Correcting outliers
#   3. Extracting features
# 
# And produces a PreparedSession object.
# ------------------------------------------------------------

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional
import statistics

from prepared_session import PreparedSession


@dataclass
class RawSessionData:
    """Represents a raw session with all its data."""
    
    uuid: str
    sensors: List[Dict[str, Any]]
    relay: List[Dict[str, Any]]
    hvac: Dict[str, Any]  # Single object, not a list
    label: Optional[str] = None

    @staticmethod
    def from_json(data: Dict[str, Any]) -> "RawSessionData":
        """
        Constructs a RawSessionData from the raw JSON received from Ingestion System.
        Expected format matches the raw_session_schema.json
        Note: sensor_record and relay_record have 'data' as arrays,
              but hvac_record has 'data' as a single object.
        """
        return RawSessionData(
            uuid=str(data["uuid"]),
            sensors=data.get("sensor_record", {}).get("data", []),
            relay=data.get("relay_record", {}).get("data", []),
            hvac=data.get("hvac_record", {}).get("data", {}),
            label=data.get("label", {}).get("value")
        )


    # ------------------------------------------------------------
    # FILL MISSING SAMPLES
    # ------------------------------------------------------------
    def fill_missing_samples(self) -> None:
        """
        Fills missing samples using forward-fill strategy.
        For sensor and relay (which are lists), if a field is None/null, it uses the last valid value.
        HVAC is a single object, so we don't need to fill it.
        """
        def forward_fill(records: List[Dict[str, Any]], fields: List[str]) -> None:
            """Forward-fill missing values in records for specified fields."""
            for field in fields:
                last_valid = None
                for record in records:
                    if field in record:
                        if record[field] is not None:
                            last_valid = record[field]
                        elif last_valid is not None:
                            record[field] = last_valid
        
        # Fill missing values in each source (only for arrays)
        forward_fill(self.sensors, ["genPower", "roomTemp", "outTemp"])
        forward_fill(self.relay, ["power_solar", "power_home"])
        # HVAC is a single object, no filling needed

    # ------------------------------------------------------------
    # CORRECT OUTLIERS
    # ------------------------------------------------------------
    def correct_outliers(self) -> None:
        """
        Corrects outliers using IQR (Interquartile Range) method.
        Values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR] are replaced with the median.
        Only applies to sensor and relay arrays. HVAC is a single value.
        """
        def correct_field_outliers(records: List[Dict[str, Any]], field: str) -> None:
            """Correct outliers in a specific numeric field using IQR method."""
            # Extract non-null numeric values
            values = [float(r[field]) for r in records if r.get(field) is not None]
            
            if len(values) < 4:  # Need at least 4 values for meaningful IQR
                return
            
            # Calculate Q1, Q3, and IQR
            values_sorted = sorted(values)
            n = len(values_sorted)
            q1_idx = n // 4
            q3_idx = 3 * n // 4
            q1 = values_sorted[q1_idx]
            q3 = values_sorted[q3_idx]
            iqr = q3 - q1
            
            # Calculate bounds
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            # Calculate median for replacement
            median = statistics.median(values)
            
            # Replace outliers with median
            for record in records:
                if record.get(field) is not None:
                    value = float(record[field])
                    if value < lower_bound or value > upper_bound:
                        record[field] = median
        
        # Correct outliers in numeric fields (only for arrays)
        for field in ["genPower", "roomTemp", "outTemp"]:
            correct_field_outliers(self.sensors, field)
        
        for field in ["power_solar", "power_home"]:
            correct_field_outliers(self.relay, field)
        
        # HVAC is a single object, no outlier correction needed

    # ------------------------------------------------------------
    # FEATURE EXTRACTION
    # ------------------------------------------------------------
    def extract_features(self, epsilon: float = 1e-6) -> PreparedSession:
        """
        Calculates features defined in the specification:
          (a)  meanGenPower
          (b)  solarShare
          (c)  dT_target
          (d)  dT_out
          (e)  n_target_temp_changes
          (f)  timeOfDay
          (g)  daySeason
          
        Returns:
            PreparedSession: Object with extracted features
        """
        
        # Ensure we have data to work with
        if not self.sensors or not self.relay or not self.hvac:
            raise ValueError("Cannot extract features from empty data")

        # ---- (a) meanGenPower ----
        gen_powers = [float(s["genPower"]) for s in self.sensors if s.get("genPower") is not None]
        mean_gen_power = statistics.fmean(gen_powers) if gen_powers else 0.0

        # ---- (b) solarShare ----
        power_solar = [float(r["power_solar"]) for r in self.relay if r.get("power_solar") is not None]
        power_home = [float(r["power_home"]) for r in self.relay if r.get("power_home") is not None]
        mean_solar = statistics.fmean(power_solar) if power_solar else 0.0
        mean_home = statistics.fmean(power_home) if power_home else 0.0

        solar_share = mean_solar / (mean_home + epsilon)

        # Last sensor sample and the single HVAC object
        last_sensor = self.sensors[-1]
        # hvac is already a single object, not a list
        last_hvac = self.hvac

        # ---- (c) dT_target ----
        target_temp = float(last_hvac.get("targetTemp", 0))
        room_temp = float(last_sensor.get("roomTemp", 0))
        dT_target = target_temp - room_temp

        # ---- (d) dT_out ----
        out_temp = float(last_sensor.get("outTemp", 0))
        dT_out = out_temp - room_temp

        # ---- (e) n_target_temp_changes ----
        # Since HVAC is a single object, we can't track changes
        # This feature doesn't make sense with a single HVAC record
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


        # Return the PreparedSession with all features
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