# segregation_system_controller.py

from json_based_io import JsonBasedIO
from session_storage import SessionStorage
from segregation_system_configuration import SegregationSystemConfiguration
from prepared_session_manager import PreparedSessionManager
from learning_set_splitter import LearningSetSplitter
from balancing_report_plot_view import BalancingReportPlotView
from coverage_report_plot_view import CoverageReportRadarPlotView
from segregation_system_json_io import SegregationSystemJsonIO


class SegregationSystemController:
    """
    Smart HVAC - Segregation System Controller (orchestrator).

    Implementa la logica STOP&GO per:
    - class balancing
    - coverage
    - generazione dei learning set

    In questa versione aggiornata:
    - la comunicazione di rete (ricezione prepared session, invio learning set)
      è gestita da SegregationSystemJsonIO (self.io);
    - JsonBasedIO (self.json_helper) è usato solo per salvataggi locali
      (report, config, decisioni) e per eventuali test stand–alone.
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
        new_session = self.io.recv_prepared_session()
        if new_session is None:
            # In pratica non dovremmo mai arrivare qui (recv_prepared_session è
            # bloccante), ma per sicurezza gestiamo il caso.
            return

        # Aggiungi la sessione convertita allo storage
        self.manager.add_session(new_session)

        # ------------------------------------------------------------------
        # 2) Verifica se abbiamo abbastanza sessioni per iniziare il balancing
        # ------------------------------------------------------------------
        if not self.manager.has_sufficient_sessions():
            # Non abbiamo ancora raggiunto la soglia minima: STOP (GO in futuro)
            return

        # ------------------------------------------------------------------
        # 3) BALANCING
        # ------------------------------------------------------------------
        balancing_report = self.manager.compute_balancing_report()

        # Salva report + grafico localmente
        self.json_helper.send_balancing_report(balancing_report)
        self.balancing_view.generate_report_plot(balancing_report)

        # Decisione (umana o automatica)
        if not self.config.service_flag:
            bal_decision = self.json_helper.receive_user_decision(kind="balancing")
        else:
            bal_decision = self.manager.auto_decision_balancing(balancing_report)

        if not bal_decision.get("balanced", False):
            # Non ancora bilanciato: aggiorna la config runtime e termina il passo
            self.json_helper.send_configuration(self.config.to_dict())
            return

        # ------------------------------------------------------------------
        # 4) COVERAGE
        # ------------------------------------------------------------------
        coverage_report = self.manager.compute_coverage_report()

        # Salva report + grafico localmente
        self.json_helper.send_coverage_report(coverage_report)
        self.coverage_view.generate_coverage_report(coverage_report)

        # Decisione (umana o automatica)
        if not self.config.service_flag:
            cov_decision = self.json_helper.receive_user_decision(kind="coverage")
        else:
            cov_decision = self.manager.auto_decision_coverage(coverage_report)

        if not cov_decision.get("covered", False):
            # Copertura non sufficiente: aggiorna la config runtime e termina il passo
            self.json_helper.send_configuration(self.config.to_dict())
            return

        # ------------------------------------------------------------------
        # 5) GENERAZIONE LEARNING SETS
        # ------------------------------------------------------------------
        all_sessions = self.storage.load_all_sessions()
        learning_sets = self.splitter.generate_learning_sets(all_sessions, self.config)

        # Invio dei learning set al Development System via REST
        self.io.send_learning_sets(learning_sets)
