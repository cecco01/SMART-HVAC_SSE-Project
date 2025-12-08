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
    - Avvia il listener Flask in un thread.
    - Esegue il loop principale del Segregation System.
    """

    def __init__(self) -> None:
        # Config: deve leggere anche global_configuration.json
        self._config = SegregationSystemConfiguration()

        # Helper per conversioni e validazioni interne
        self._json_helper = JsonBasedIO()

        # JsonIO di rete (singleton)
        self._json_io = SegregationSystemJsonIO.get_instance(
            config=self._config,
            json_helper=self._json_helper
        )

        # Controller principale (devi adattare il costruttore come indicato sotto)
        self._controller = SegregationSystemController(
            io=self._json_io,
            config=self._config,
            json_helper=self._json_helper
        )

    def run(self) -> None:
        """
        Avvia il listener Flask (in un thread) e manda in esecuzione
        il loop principale del controller.
        """
        # Thread per il server Flask
        listener_thread = Thread(
            target=self._json_io.start_flask_listener,
            daemon=True
        )
        listener_thread.start()

        print("[Segregation] Orchestrator started. Waiting for prepared sessions...")

        # Loop principale: ogni volta che arriva una prepared session, il controller la gestisce.
        while True:
            # Il controller, al suo interno, dovrà chiamare io.recv_prepared_session()
            # e poi eseguire balancing, coverage, split, ecc.
            self._controller.run()


if __name__ == "__main__":
    SegregationSystemOrchestrator().run()
