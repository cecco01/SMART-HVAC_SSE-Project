# segregation_system_orchestrator.py

from threading import Thread

from segregation_system_configuration import SegregationSystemConfiguration
from segregation_system_controller import SegregationSystemController
from segregation_system_json_io import SegregationSystemJsonIO
from json_based_io import JsonBasedIO


class SegregationSystemOrchestrator:
    """
    Orchestrator del Segregation System.

    - Carica la configurazione (parametri di segregazione + IP/porte globali).
    - Inizializza il JsonIO (Flask + comunicazione REST).
    - Inizializza il controller con tutte le dipendenze.
    - Avvia il listener Flask in un thread separato.
    - Esegue il loop principale del Segregation System.
    """

    def __init__(self) -> None:
        print("\n" + "=" * 80)
        print("[ORCHESTRATOR] SONO NELL'ORCHESTRATOR E STO INIZIALIZZANDO IL SISTEMA DI SEGREGAZIONE")
        print("=" * 80)

        # 1) Config: legge anche global_configuration.json
        self._config = SegregationSystemConfiguration()

        print("\n[ORCHESTRATOR] Parametri di dominio letti da segregation_configuration.json:")
        print(f"   - minNumSessionToCollect = {self._config.min_num_session_to_collect}")
        print(f"   - classBalanceProportion = {self._config.class_balance_proportion}")
        print(f"   - balancingTolerance     = {self._config.balancing_tolerance}")
        print(f"   - serviceFlag            = {self._config.service_flag}")
        print(f"   - train/val/test ratios  = "
              f"{self._config.train_ratio}/{self._config.val_ratio}/{self._config.test_ratio}")

        print("\n[ORCHESTRATOR] Configurazione di rete letta da global_configuration.json:")
        print(f"   - Segregation System: {self._config.segregation_ip}:{self._config.segregation_port}")
        print(f"   - Development System: {self._config.development_ip}:{self._config.development_port}")
        print(f"   - Service Class (Messaging): {self._config.service_class_ip}:{self._config.service_class_port}")

        # 2) Helper per conversioni/validazioni interne (JsonBasedIO)
        self._json_helper = JsonBasedIO()

        # 3) JsonIO di rete (singleton) per ricevere/madare JSON via HTTP
        self._json_io = SegregationSystemJsonIO.get_instance(
            config=self._config,
            json_helper=self._json_helper
        )

        # 4) Controller principale con tutta la logica STOP&GO
        self._controller = SegregationSystemController(
            io=self._json_io,
            config=self._config,
            json_helper=self._json_helper
        )

        print("\n[ORCHESTRATOR] Inizializzazione completata.")

    def run(self) -> None:
        """
        Avvia il listener Flask (in un thread) e manda in esecuzione
        il loop principale del controller.
        """
        # Thread per il server Flask
        print("\n[ORCHESTRATOR] STO AVVIANDO IL LISTENER FLASK PER /SegregationSystem ...")
        listener_thread = Thread(
            target=self._json_io.start_flask_listener,
            daemon=True
        )
        listener_thread.start()

        print("\n" + "=" * 80)
        print("[ORCHESTRATOR] FLASK AVVIATO. IL SEGREGATION SYSTEM È IN ASCOLTO.")
        print("[ORCHESTRATOR] ORA ENTRO NEL LOOP PRINCIPALE E LASCIO GIRARE IL CONTROLLER.")
        print("=" * 80)

        # Loop principale: ogni volta che arriva una prepared session, il controller la gestisce.
        while True:
            # Il controller, al suo interno, chiama io.recv_prepared_session()
            # e poi esegue balancing, coverage, split, ecc.
            self._controller.run()





if __name__ == "__main__":
    SegregationSystemOrchestrator().run()
