# prepared_session_manager.py

from collections import Counter


class PreparedSessionManager:
    """
    Logic layer for Smart HVAC prepared sessions:
    - check if enough sessions are collected
    - compute balancing report
    - compute coverage report
    - auto-decisions when service_flag is True
    """

    def __init__(self, storage, config):
        self.storage = storage
        self.config = config

    def add_session(self, prepared_session):
        self.storage.store_prepared_session(prepared_session)

    def has_sufficient_sessions(self):
        all_sessions = self.storage.load_all_sessions()
        return len(all_sessions) >= self.config.min_num_session_to_collect

    # ---------- BALANCING ----------

    def compute_balancing_report(self):
        sessions = self.storage.load_all_sessions()
        labels = [s["label"] for s in sessions]

        if not labels:
            diff = {str(k): 0.0 for k in self.config.class_balance_proportion.keys()}
        else:
            count = Counter(labels)
            total = len(labels)
            diff = {}
            for cls, target in self.config.class_balance_proportion.items():
                observed = count.get(cls, 0) / total
                diff[str(cls)] = observed - target

        return {"differenceWRTAvg": diff}

    def auto_decision_balancing(self, report):
        diff = report["differenceWRTAvg"]
        max_dev = max(abs(v) for v in diff.values()) if diff else 0.0
        balanced = max_dev <= self.config.balancing_tolerance
        return {"balanced": balanced}

    # ---------- COVERAGE ----------

    def compute_coverage_report(self):
        """
        Simple coverage: all three classes {0,1,2} appear at least once.
        You can extend this to consider timeOfDay/daySeason bins if needed.
        """
        sessions = self.storage.load_all_sessions()
        labels = {s["label"] for s in sessions}
        is_covered = labels.issuperset({0, 1, 2})
        details = {"presentClasses": sorted(list(labels))}
        return {"isCovered": is_covered, "details": details}

    def auto_decision_coverage(self, coverage_report):
        return {"covered": coverage_report["isCovered"]}
