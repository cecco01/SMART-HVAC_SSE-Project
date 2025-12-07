# coverage_report_radar_plot_view.py

import os
import json
import math
import matplotlib.pyplot as plt


class CoverageReportRadarPlotView:
    """
    Generates a radar plot for Smart HVAC coverage report.
    Very simple example: shows presence (1) / absence (0) of each class.
    """

    def __init__(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(base_dir, "data")
        self.img_dir = os.path.join(self.data_dir, "img")
        os.makedirs(self.img_dir, exist_ok=True)

    def generate_coverage_report(self, report=None):
        if report is None:
            path = os.path.join(self.data_dir, "coverage_report.json")
            if not os.path.exists(path):
                return
            with open(path, "r", encoding="utf-8") as f:
                report = json.load(f)

        details = report.get("details", {})
        present_classes = set(details.get("presentClasses", []))

        labels = ["Off", "LowPower", "HighPower"]
        classes = [0, 1, 2]
        values = [1.0 if c in present_classes else 0.0 for c in classes]

        # Radar needs circular closing
        labels += [labels[0]]
        values += [values[0]]

        angles = [n / float(len(labels) - 1) * 2.0 * math.pi for n in range(len(labels))]
        angles += [angles[0]]

        plt.figure()
        ax = plt.subplot(111, polar=True)
        ax.plot(angles, values)
        ax.fill(angles, values, alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["Not covered", "Covered"])
        ax.set_title("Smart HVAC - Class Coverage")
        plt.tight_layout()

        out_path = os.path.join(self.img_dir, "coverage_report.png")
        plt.savefig(out_path)
        plt.close()

    def check_human_decision(self):
        """
        Placeholder: 'stop&go' handled via coverage_decision.json.
        """
        pass
