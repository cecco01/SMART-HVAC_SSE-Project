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
        print("[COVERAGE_VIEW] Inizializzazione CoverageReportRadarPlotView...")

        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(base_dir, "data")
        self.img_dir = os.path.join(self.data_dir, "img")

        os.makedirs(self.img_dir, exist_ok=True)

        print(f"[COVERAGE_VIEW] data_dir = {self.data_dir}")
        print(f"[COVERAGE_VIEW] img_dir  = {self.img_dir}")

    def generate_coverage_report(self, report=None):
        print("\n[COVERAGE_VIEW] --- GENERAZIONE COVERAGE REPORT (RADAR PLOT) ---")

        # Se report non viene passato → lo carico dal JSON salvato
        if report is None:
            path = os.path.join(self.data_dir, "coverage_report.json")
            print(f"[COVERAGE_VIEW] Nessun report passato, provo a leggere: {path}")

            if not os.path.exists(path):
                print("[COVERAGE_VIEW] ATTENZIONE: coverage_report.json non trovato. Interrompo.")
                return

            with open(path, "r", encoding="utf-8") as f:
                report = json.load(f)
                print("[COVERAGE_VIEW] coverage_report.json caricato correttamente.")

        # Estraggo info
        details = report.get("details", {})
        present_classes = set(details.get("presentClasses", []))

        print(f"[COVERAGE_VIEW] Classi presenti nel coverage: {present_classes}")

        labels = ["Off", "LowPower", "HighPower"]
        classes = [0, 1, 2]

        # Genero vettore 1/0 per il radar
        values = [1.0 if c in present_classes else 0.0 for c in classes]

        print("[COVERAGE_VIEW] Valori radar (1=coperta, 0=non coperta):")
        for cls, lab, val in zip(classes, labels, values):
            print(f"   - Classe {cls} ({lab}): {val}")

        # Numero di variabili
        N = len(labels)

        # Angoli per ciascun asse
        angles = [n / float(N) * 2.0 * math.pi for n in range(N)]

        # Chiudo il poligono ripetendo il primo punto
        angles += angles[:1]
        values += values[:1]

        # Creazione grafico
        print("[COVERAGE_VIEW] Sto creando il radar plot...")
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

        # Salvataggio immagine
        out_path = os.path.join(self.img_dir, "coverage_report.png")
        plt.savefig(out_path)
        plt.close()

        print(f"[COVERAGE_VIEW] ✔ Radar plot generato e salvato in: {out_path}")

    def check_human_decision(self):
        """
        Placeholder: 'stop&go' handled via coverage_decision.json.
        """
        print("[COVERAGE_VIEW] check_human_decision() chiamato (placeholder).")
        pass
