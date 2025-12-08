# segregation_system_configuration.py

import json
import os


class SegregationSystemConfiguration:
    """
    Smart HVAC - Segregation System Configuration.

    - Legge i parametri di dominio da:
        configuration/segregation_configuration.json
      (soglie, proporzioni di classe, ecc.)
    - Legge la configurazione globale di rete da:
        ../global_configuration.json
      (IP/porta del Segregation System, Development System, Service Class).
    """

    def __init__(self, config_path=None, global_config_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))

        # ------------------------------------------------------------------
        # 1) Configurazione di dominio (parametri di segregazione)
        # ------------------------------------------------------------------
        if config_path is None:
            config_path = os.path.join(
                base_dir, "configuration", "segregation_configuration.json"
            )

        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        # Basic parameters
        self.session_threshold = cfg["sessionThreshold"]
        self.tolerance_interval = cfg["toleranceInterval"]
        self.session_number = cfg["sessionNumber"]

        # Balancing parameters
        self.class_balance_proportion = {
            int(k): float(v) for k, v in cfg["classBalanceProportion"].items()
        }
        self.balancing_tolerance = float(cfg["balancingTolerance"])
        self.min_num_session_to_collect = cfg["minNumSessionToCollect"]
        self.min_num_session = cfg["minNumSession"]

        # Service / testing
        self.service_flag = bool(cfg["serviceFlag"])

        # Train/val/test ratios
        self.train_ratio = cfg.get("trainRatio", 0.6)
        self.val_ratio = cfg.get("valRatio", 0.2)
        self.test_ratio = cfg.get("testRatio", 0.2)

        # ------------------------------------------------------------------
        # 2) Configurazione globale di rete (IP/porte degli altri sistemi)
        # ------------------------------------------------------------------
        if global_config_path is None:
            global_config_path = os.path.join(base_dir, "..", "global_configuration.json")

        # Valori di default nel caso il file non esista (utile per test stand–alone)
        self.segregation_ip = "127.0.0.1"
        self.segregation_port = 0
        self.development_ip = "127.0.0.1"
        self.development_port = 0
        self.service_class_ip = "127.0.0.1"
        self.service_class_port = 0

        if os.path.exists(global_config_path):
            try:
                with open(global_config_path, "r", encoding="utf-8") as f:
                    gcfg = json.load(f)

                # Segregation System
                if "Segregation System" in gcfg:
                    self.segregation_ip = gcfg["Segregation System"].get(
                        "ip", self.segregation_ip
                    )
                    self.segregation_port = gcfg["Segregation System"].get(
                        "port", self.segregation_port
                    )

                # Development System
                if "Development System" in gcfg:
                    self.development_ip = gcfg["Development System"].get(
                        "ip", self.development_ip
                    )
                    self.development_port = gcfg["Development System"].get(
                        "port", self.development_port
                    )

                # Service Class (opzionale)
                if "Service Class" in gcfg:
                    self.service_class_ip = gcfg["Service Class"].get(
                        "ip", self.service_class_ip
                    )
                    self.service_class_port = gcfg["Service Class"].get(
                        "port", self.service_class_port
                    )
            except Exception as e:
                # In caso di errore teniamo i default e stampiamo un warning
                print(
                    "[SegregationConfig] WARNING: errore nella lettura di "
                    f"global_configuration.json: {e}"
                )

    def to_dict(self):
        """
        Restituisce un dizionario con i soli parametri di dominio
        (quelli che venivano già salvati prima). Gli IP/port globali
        servono solo internamente e non vengono serializzati qui.
        """
        return {
            "sessionThreshold": self.session_threshold,
            "toleranceInterval": self.tolerance_interval,
            "sessionNumber": self.session_number,
            "classBalanceProportion": {
                str(k): v for k, v in self.class_balance_proportion.items()
            },
            "balancingTolerance": self.balancing_tolerance,
            "minNumSessionToCollect": self.min_num_session_to_collect,
            "minNumSession": self.min_num_session,
            "serviceFlag": self.service_flag,
            "trainRatio": self.train_ratio,
            "valRatio": self.val_ratio,
            "testRatio": self.test_ratio,
        }
