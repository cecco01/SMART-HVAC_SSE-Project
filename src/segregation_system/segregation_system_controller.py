# segregation_system_controller.py

from json_based_io import JsonBasedIO
from session_storage import SessionStorage
from segregation_system_configuration import SegregationSystemConfiguration
from prepared_session_manager import PreparedSessionManager
from learning_set_splitter import LearningSetSplitter
from balancing_report_plot_view import BalancingReportPlotView
from coverage_report_plot_view import CoverageReportRadarPlotView
from segregation_system_json_io import SegregationSystemJsonIO
import time

class SegregationSystemController:
    """
    Smart HVAC - Segregation System Controller.

    Implementa la logica STOP&GO per:
    - class balancing
    - coverage
    - generazione dei learning set

    Comunicazione di rete:
    - ricezione prepared session e invio learning set gestiti da SegregationSystemJsonIO.
    - JsonBasedIO usato per salvataggi locali (report, decisioni, config runtime).
    """

    def __init__(
        self,
        io,
        config,
        json_helper,
    ):
        # Componenti di configurazione / comunicazione
        self.io: SegregationSystemJsonIO = io
        self.config: SegregationSystemConfiguration = config
        self.json_helper: JsonBasedIO = json_helper

        # Storage e logica di dominio
        self.storage = SessionStorage()
        self.manager = PreparedSessionManager(self.storage, self.config)
        self.splitter = LearningSetSplitter()

        # Viste per i grafici
        self.balancing_view = BalancingReportPlotView()
        self.coverage_view = CoverageReportRadarPlotView()

        print("[CONTROLLER] Controller inizializzato con storage, manager, splitter e viste.")

    def run(self) -> None:
        """
        Esegue UN passo della logica STOP&GO.

        Tipicamente viene chiamato in un ciclo infinito dall'orchestrator.
        Ogni chiamata:
        - attende una nuova prepared session,
        - aggiorna lo storage,
        - se ci sono abbastanza dati, esegue balancing, coverage e,
          se tutto ok, genera/invia i learning set.
        """

        # ------------------------------------------------------------------
        # 1) Ricezione e memorizzazione di una nuova prepared session
        # ------------------------------------------------------------------
        print("\n[CONTROLLER] ---------------- NUOVO CICLO STOP&GO ----------------")
        print("[CONTROLLER] SONO NEL CONTROLLER E STO ASPETTANDO UNA PREPARED SESSION DAL JsonIO...")

        new_session = self.io.recv_prepared_session()
        if new_session is None:
            # In pratica non dovremmo mai arrivare qui (recv_prepared_session è
            # bloccante), ma per sicurezza gestiamo il caso.
            print("[CONTROLLER] ATTENZIONE: recv_prepared_session() ha restituito None. Esco dal ciclo.")
            return

         if self.config.service_flag:
            print("[CONTROLLER] Send 'Start' to Service Class")
            self.io.send_timestamp(time.time(), "start")

         try:
            uuid = new_session.get("UUID", "UNKNOWN")
            print(f"[CONTROLLER] Ho ricevuto una prepared session. UUID = {uuid}")
            print("[CONTROLLER] Aggiungo la sessione allo storage...")

            self.manager.add_session(new_session)
            num_sessions = len(self.storage.load_all_sessions())
            print(f"[CONTROLLER] Sessioni totali nello storage = {num_sessions}")

            # ------------------------------------------------------------------
            # 2) Verifica se abbiamo abbastanza sessioni per iniziare il balancing
            # ------------------------------------------------------------------
            min_needed = self.config.min_num_session_to_collect
            print(f"[CONTROLLER] Sto controllando il numero di sessioni rispetto alla soglia minima:")
            print(f"[CONTROLLER]   minNumSessionToCollect = {min_needed}")

            if not self.manager.has_sufficient_sessions():
                print("[CONTROLLER] NON ho ancora abbastanza sessioni per eseguire Data Balancing.")
                print("[CONTROLLER] STOP QUI: attendo che arrivino altre prepared session.")
                return

            print("[CONTROLLER] Soglia minima raggiunta: POSSO iniziare il DATA BALANCING.")

            # ------------------------------------------------------------------
            # 3) BALANCING
            # ------------------------------------------------------------------
            print("\n[CONTROLLER] *** INIZIO DATA BALANCING ***")
            balancing_report = self.manager.compute_balancing_report()

            # Salva report + grafico localmente
            self.json_helper.send_balancing_report(balancing_report)
            self.balancing_view.generate_report_plot(balancing_report)

            print("[CONTROLLER] Balancing report salvato (JSON) e grafico generato.")
            print(f"[CONTROLLER] differenceWRTAvg = {balancing_report.get('differenceWRTAvg')}")
            print(f"[CONTROLLER] absoluteCount    = {balancing_report.get('absoluteCount')}")

            # Decisione (umana o automatica)
            if not self.config.service_flag:
                print("[CONTROLLER] serviceFlag = False → STO ASPETTANDO DECISIONE UMANA (balancing_decision.json).")
                bal_decision = self.json_helper.receive_user_decision(kind="balancing")
            else:
                print("[CONTROLLER] serviceFlag = True → STO VALUTANDO IL DATA BALANCING IN MODO AUTOMATICO.")
                bal_decision = self.manager.auto_decision_balancing(balancing_report)

            print(f"[CONTROLLER] Risultato decisione sul Data Balancing = {bal_decision}")

            if not bal_decision.get("balanced", False):
                print("[CONTROLLER] ✘ DATA BALANCING NON APPROVATO.")
                print("[CONTROLLER] Aggiorno la configurazione runtime e (opzionale) avviso il Messaging System.")
                cfg = self.config.to_dict()
                self.json_helper.send_configuration(cfg)
                # opzionale: commenta questa riga se non vuoi contattare la Service Class
                self.io.send_runtime_configuration_to_messaging(
                    cfg, reason="balancing_not_satisfied"
                )
                print("[CONTROLLER] STOP QUI: aspetto nuove sessioni per migliorare il bilanciamento.")
                return

            print("[CONTROLLER] ✔ DATA BALANCING APPROVATO. Procedo al CHECK DI COVERAGE.")

            # ------------------------------------------------------------------
            # 4) COVERAGE
            # ------------------------------------------------------------------
            print("\n[CONTROLLER] *** INIZIO COVERAGE CHECK ***")
            print("[CONTROLLER] Sto controllando se tutte le classi {0,1,2} sono presenti in modo sufficiente...")
            coverage_report = self.manager.compute_coverage_report()

            # Salva report + grafico localmente
            self.json_helper.send_coverage_report(coverage_report)
            self.coverage_view.generate_coverage_report(coverage_report)

            print("[CONTROLLER] Coverage report salvato (JSON) e grafico generato.")
            print(f"[CONTROLLER] Risultato coverage_report = {coverage_report}")

            # Decisione coverage (umana o automatica)
            if not self.config.service_flag:
                print("[CONTROLLER] serviceFlag = False → STO ASPETTANDO DECISIONE UMANA (coverage_decision.json).")
                cov_decision = self.json_helper.receive_user_decision(kind="coverage")
            else:
                print("[CONTROLLER] serviceFlag = True → STO VALUTANDO LA COVERAGE IN MODO AUTOMATICO.")
                cov_decision = self.manager.auto_decision_coverage(coverage_report)

            print(f"[CONTROLLER] Risultato decisione sulla Coverage = {cov_decision}")

            if not cov_decision.get("covered", False):
                print("[CONTROLLER] ✘ COVERAGE NON SODDISFATTA (non tutte le classi sono correttamente coperte).")
                print("[CONTROLLER] Aggiorno la configurazione runtime e (opzionale) avviso il Messaging System.")
                cfg = self.config.to_dict()
                self.json_helper.send_configuration(cfg)
                # opzionale: commenta questa riga se non vuoi contattare la Service Class
                self.io.send_runtime_configuration_to_messaging(
                    cfg, reason="coverage_not_satisfied"
                )
                print("[CONTROLLER] STOP QUI: aspetto nuove sessioni per coprire tutte le classi.")
                return

            print("[CONTROLLER] ✔ COVERAGE APPROVATA. Procedo ALLA GENERAZIONE DEI LEARNING SETS.")

            # ------------------------------------------------------------------
            # 5) GENERAZIONE LEARNING SETS
            # ------------------------------------------------------------------
            all_sessions = self.storage.load_all_sessions()
            print(f"[CONTROLLER] SONO NELLA FASE DI GENERAZIONE DEI LEARNING SETS.")
            print(f"[CONTROLLER] Numero di sessioni usate = {len(all_sessions)}")

            learning_sets = self.splitter.generate_learning_sets(all_sessions, self.config)

            # Stampa dimensioni dei set (se possibile)
            try:
                tr = learning_sets["training_set"]["features"]
                va = learning_sets["validation_set"]["features"]
                te = learning_sets["test_set"]["features"]
                print(f"[CONTROLLER] Learning sets generati con successo:")
                print(f"[CONTROLLER]   Training   = {len(tr)} sessioni")
                print(f"[CONTROLLER]   Validation = {len(va)} sessioni")
                print(f"[CONTROLLER]   Test       = {len(te)} sessioni")
            except Exception as e:
                print(f"[CONTROLLER] WARNING: impossibile stampare le dimensioni dei learning sets: {e}")

            # Salva localmente per debug (usa schema learningsets_schema.json)
            self.json_helper.send_learning_sets(learning_sets)
            print("[CONTROLLER] Learning sets salvati localmente tramite JsonBasedIO.")

            # Invio al Development System via rete
            print("[CONTROLLER] STO INVIANDO I LEARNING SETS AL DEVELOPMENT SYSTEM...")
            cont = 0
            self.io.send_learning_sets(learning_sets)
            cont = cont +1
            print("quante volte", cont)
            print("[CONTROLLER] INVIO COMPLETATO. FINE DEL CICLO STOP&GO PER QUESTA SESSIONE.\n")

            # ⚠️ QUI: cancello tutte le prepared sessions dalla coda/DB
            print("[CONTROLLER] RIMOZIONE DELLE SESSIONI PREPARATE...")
            self.storage.remove_all_sessions()
            print("[CONTROLLER] ✔ Tutte le sessioni rimosse.\n")
    
        finally:
            # ✅ MODIFICA: end timestamp SEMPRE (anche in caso di return/errore), come nel Preparation System
            if self.config.service_flag:
                print("[CONTROLLER] Send 'End' to Service Class")
                self.io.send_timestamp(time.time(), "end")