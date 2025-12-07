# json_based_io.py

import json
import os

try:
    import jsonschema
except ImportError:
    jsonschema = None  # validation becomes optional


class JsonBasedIO:
    """
    JSON I/O helper for Smart HVAC Segregation System.
    Handles:
    - reading prepared sessions from JSON
    - writing reports and learning sets
    - validating with JSON schemas (if jsonschema is available)
    """

    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, "data")
        self.schemas_dir = os.path.join(self.base_dir, "schemas")

        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "img"), exist_ok=True)

    # ---------- Generic helpers ----------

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
        schema = self._load_json(schema_path)
        jsonschema.validate(instance=obj, schema=schema)

    # ---------- API used by the controller ----------

    def receive_prepared_session(self):
        """
        Reads a prepared session from data/stop&go.json (or similar).
        In un contesto reale questo JSON verrebbe prodotto dal sistema precedente.
        Qui supponiamo che il file contenga un singolo oggetto.
        """
        path = os.path.join(self.data_dir, "stop&go.json")
        if not os.path.exists(path):
            return None

        obj = self._load_json(path)
        # validate
        self._validate(obj, "prepared_session_schema.json")
        return obj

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
        Expects a JSON file manually edited by the user, e.g.:
        - data/balancing_decision.json -> {"balanced": true/false}
        - data/coverage_decision.json  -> {"covered": true/false}
        """
        filename = f"{kind}_decision.json"
        path = os.path.join(self.data_dir, filename)
        if not os.path.exists(path):
            # Default conservative behaviour: not balanced / not covered
            if kind == "balancing":
                return {"balanced": False}
            return {"covered": False}

        return self._load_json(path)

    def send_learning_sets(self, learningset):
        self._validate(learningset, "learningsets_schema.json")
        path = os.path.join(self.data_dir, "learning_set.json")
        self._save_json(learningset, path)

    def send_configuration(self, cfg_dict):
        path = os.path.join(self.data_dir, "segregation_config_runtime.json")
        self._save_json(cfg_dict, path)
