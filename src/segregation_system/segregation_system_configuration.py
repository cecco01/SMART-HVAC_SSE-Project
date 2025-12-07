# segregation_system_configuration.py

import json
import os


class SegregationSystemConfiguration:
    """
    Smart HVAC - Segregation System Configuration.
    Reads parameters from configuration/segregation_configuration.json
    and exposes them as attributes.
    """

    def __init__(self, config_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        if config_path is None:
            config_path = os.path.join(base_dir, "configuration", "segregation_configuration.json")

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

        # Optional train/val/test ratios (defaults)
        self.train_ratio = cfg.get("trainRatio", 0.6)
        self.val_ratio = cfg.get("valRatio", 0.2)
        self.test_ratio = cfg.get("testRatio", 0.2)

    def to_dict(self):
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
