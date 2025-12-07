# balancing_report_plot_view.py

import os
import json
import matplotlib.pyplot as plt


class BalancingReportPlotView:
    """
    Generates a bar plot for Smart HVAC class balancing report.
    """

    def __init__(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(base_dir, "data")
        self.img_dir = os.path.join(self.data_dir, "img")
        os.makedirs(self.img_dir, exist_ok=True)

    def generate_report_plot(self, report=None):
        if report is None:
            path = os.path.join(self.data_dir, "balancing_report.json")
            if not os.path.exists(path):
                return
            with open(path, "r", encoding="utf-8") as f:
                report = json.load(f)

        diff = report.get("differenceWRTAvg", {})
        if not diff:
            return

        classes = ["0", "1", "2"]
        labels = ["Off", "LowPower", "HighPower"]
        values = [diff.get(c, 0.0) for c in classes]

        plt.figure()
        plt.bar(labels, values)
        plt.xlabel("HVAC Habit Class")
        plt.ylabel("Observed - Target proportion")
        plt.title("Smart HVAC - Class Balancing")
        plt.tight_layout()

        out_path = os.path.join(self.img_dir, "balancing_report.png")
        plt.savefig(out_path)
        plt.close()

    def check_human_decision(self):
        """
        Placeholder: the real 'stop&go' is handled in JsonBasedIO by reading
        the balancing_decision.json written by the user.
        """
        pass
