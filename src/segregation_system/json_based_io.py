# json_based_io.py

import json
import os

try:
    import jsonschema
except ImportError:
    jsonschema = None


class JsonBasedIO:
    """
    JSON I/O helper for Smart HVAC Segregation System.
    CORRETTO per compatibilità con Preparation System e Development System.
    """

    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, "data")
        self.schemas_dir = os.path.join(self.base_dir, "schemas")

        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "img"), exist_ok=True)

    # ---------- LOW-LEVEL JSON HELPERS ----------

    def _load_json(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_json(self, obj, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)

    def _validate(self, obj, schema_file):
        if jsonschema is None:
            return
        schema_path = os.path.join(self.schemas_dir, schema_file)
        if not os.path.exists(schema_path):
            return
        schema = self._load_json(schema_path)
        jsonschema.validate(instance=obj, schema=schema)

    # ---------- CONVERSIONE INPUT da Preparation System ----------

    def _convert_preparation_to_internal(self, prep_session):
        """
        Converte il formato Preparation System al formato interno.

        INPUT (Preparation):
        - dT_target (number)
        - dT_out (number)
        - n_target_temp_changes (integer)
        - timeOfDay (string "HH:MM")
        - daySeason (string "spring"/"summer"/"autumn"/"winter")
        - label (string o null)

        OUTPUT (Interno):
        - deltaT_target (number)
        - deltaT_out (number)
        - numTargetTempChanges (integer)
        - timeOfDay (number, minuti 0-1439)
        - daySeason (number, 0-3)
        - label (integer 0-2)
        """
        converted = {}

        # Campi che rimangono uguali
        if "UUID" in prep_session:
            converted["UUID"] = prep_session["UUID"]
        if "meanGenPower" in prep_session:
            converted["meanGenPower"] = prep_session["meanGenPower"]
        if "solarShare" in prep_session:
            converted["solarShare"] = prep_session["solarShare"]

        # CONVERSIONE NOMI CAMPI
        if "dT_target" in prep_session:
            converted["deltaT_target"] = prep_session["dT_target"]
        if "dT_out" in prep_session:
            converted["deltaT_out"] = prep_session["dT_out"]
        if "n_target_temp_changes" in prep_session:
            converted["numTargetTempChanges"] = prep_session["n_target_temp_changes"]

        # timeOfDay: "HH:MM" -> minuti 0-1439
        tod = prep_session.get("timeOfDay", "00:00")
        if isinstance(tod, str) and ":" in tod:
            hh, mm = tod.split(":")
            minutes = int(hh) * 60 + int(mm)
        else:
            minutes = 0
        converted["timeOfDay"] = minutes

        # daySeason: "spring"/"summer"/"autumn"/"winter" -> 0..3
        season = prep_session.get("daySeason", "spring")
        if isinstance(season, str):
            season_map = {"spring": 0, "summer": 1, "autumn": 2, "winter": 3}
            converted["daySeason"] = season_map.get(season.lower(), 0)
        else:
            converted["daySeason"] = 0

        # label: string o numero -> intero {0,1,2}
        label = prep_session.get("label", None)
        if label is None:
            converted["label"] = 0
        else:
            if isinstance(label, str):
                # Possibili valori string: "0", "1", "2" o "Off", "LowPower", "HighPower"
                label_map = {
                    "0": 0,
                    "1": 1,
                    "2": 2,
                    "off": 0,
                    "lowpower": 1,
                    "highpower": 2,
                }
                converted["label"] = label_map.get(label.lower(), 0)
            elif isinstance(label, (int, float)):
                converted["label"] = int(label)
            else:
                converted["label"] = 0
        else:
            converted["label"] = 0  # Default se mancante

        return converted

    # ---------- API used by the controller ----------

    def receive_prepared_session(self):
        """
        LEGACY: legge una prepared session da data/stop&go.json e la converte.

        Nella pipeline finale con Flask questo metodo NON viene usato:
        le prepared session arrivano tramite SegregationSystemJsonIO.
        Lo manteniamo solo per eventuali test stand–alone.
        """
        path = os.path.join(self.data_dir, "stop&go.json")
        if not os.path.exists(path):
            return None

        obj = self._load_json(path)

        # Converti da formato Preparation a formato interno
        converted = self._convert_preparation_to_internal(obj)

        # Valida il formato interno
        self._validate(converted, "prepared_session_schema.json")
        return converted

    def send_balancing_report(self, report):
        self._validate(report, "balancing_report_schema.json")
        path = os.path.join(self.data_dir, "balancing_report.json")
        self._save_json(report, path)

    def send_coverage_report(self, report):
        self._validate(report, "coverage_report_schema.json")
        path = os.path.join(self.data_dir, "coverage_report.json")
        self._save_json(report, path)

    def receive_user_decision(self, kind):
        """
        kind: "balancing" or "coverage"
        """
        filename = f"{kind}_decision.json"
        path = os.path.join(self.data_dir, filename)
        if not os.path.exists(path):
            if kind == "balancing":
                return {"balanced": False}
            return {"covered": False}

        return self._load_json(path)

    def send_learning_sets(self, learningset):
        """
        Salva il learning set su data/learning_set.json per debug locale.

        L'invio al Development System via HTTP è gestito da
        SegregationSystemJsonIO.send_learning_sets().
        """
        self._validate(learningset, "learningsets_schema.json")
        path = os.path.join(self.data_dir, "learning_set.json")
        self._save_json(learningset, path)

    def send_configuration(self, cfg_dict):
        path = os.path.join(self.data_dir, "segregation_config_runtime.json")
        self._save_json(cfg_dict, path)
