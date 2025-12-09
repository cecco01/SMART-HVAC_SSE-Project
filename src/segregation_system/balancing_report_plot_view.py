# balancing_report_plot_view.py

import os
import json
import matplotlib.pyplot as plt


class BalancingReportPlotView:
    """
    Generates a bar plot for Smart HVAC class balancing report.
    """

    def __init__(self):
        print("[BALANCING_VIEW] Inizializzazione BalancingReportPlotView...")

        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(base_dir, "data")
        self.img_dir = os.path.join(self.data_dir, "img")

        os.makedirs(self.img_dir, exist_ok=True)

        print(f"[BALANCING_VIEW] data_dir = {self.data_dir}")
        print(f"[BALANCING_VIEW] img_dir  = {self.img_dir}")

    def generate_report_plot(self, report=None):
        print("\n[BALANCING_VIEW] --- GENERAZIONE BALANCING REPORT PLOT ---")

        # Se report non passato → lo carico dal JSON
        if report is None:
            path = os.path.join(self.data_dir, "balancing_report.json")
            print(f"[BALANCING_VIEW] Nessun report passato, provo a leggere: {path}")

            if not os.path.exists(path):
                print("[BALANCING_VIEW] ATTENZIONE: balancing_report.json non trovato. Interrompo.")
                return

            with open(path, "r", encoding="utf-8") as f:
                report = json.load(f)
                print("[BALANCING_VIEW] balancing_report.json caricato correttamente.")

        # Estraggo differenze observed-target
        diff = report.get("differenceWRTAvg", {})
        if not diff:
            print("[BALANCING_VIEW] ATTENZIONE: campo differenceWRTAvg vuoto. Nessun grafico generato.")
            return

        print(f"[BALANCING_VIEW] differenceWRTAvg = {diff}")

        classes = ["0", "1", "2"]
        labels = ["Off", "LowPower", "HighPower"]
        values = [diff.get(c, 0.0) for c in classes]

        print("[BALANCING_VIEW] Valori da plottare:")
        for c, lab, val in zip(classes, labels, values):
            print(f"   - Classe {c} ({lab}): {val}")

        # Creazione grafico
        print("[BALANCING_VIEW] Creo il grafico a barre...")
        plt.figure()
        plt.bar(labels, values)
        plt.xlabel("HVAC Habit Class")
        plt.ylabel("Observed - Target proportion")
        plt.title("Smart HVAC - Class Balancing")
        plt.tight_layout()

        # Salvataggio immagine
        out_path = os.path.join(self.img_dir, "balancing_report.png")
        plt.savefig(out_path)
        plt.close()

        print(f"[BALANCING_VIEW] ✔ Grafico salvato in: {out_path}")

    def check_human_decision(self):
        """
        Placeholder: the real 'stop&go' is handled in JsonBasedIO by reading
        the balancing_decision.json written by the user.
        """
        print("[BALANCING_VIEW] check_human_decision() chiamato (placeholder).")
        pass
