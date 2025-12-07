# segregation_system_controller.py

from json_based_io import JsonBasedIO
from session_storage import SessionStorage
from segregation_system_configuration import SegregationSystemConfiguration
from prepared_session_manager import PreparedSessionManager
from learning_set_splitter import LearningSetSplitter
from balancing_report_plot_view import BalancingReportPlotView
from coverage_report_radar_plot_view import CoverageReportRadarPlotView


class SegregationSystemController:
    """
    Smart HVAC - Segregation System Controller (orchestrator).
    Implements the STOP&GO interaction for:
    - class balancing
    - coverage
    - learning set generation
    """

    def __init__(self):
        self.io = JsonBasedIO()
        self.storage = SessionStorage()
        self.config = SegregationSystemConfiguration()
        self.manager = PreparedSessionManager(self.storage, self.config)
        self.splitter = LearningSetSplitter()
        self.balancing_view = BalancingReportPlotView()
        self.coverage_view = CoverageReportRadarPlotView()

    def run(self):
        """
        One run corresponds to one step in the STOP&GO workflow.
        """

        # 1) Receive and store a new prepared session (if any)
        new_session = self.io.receive_prepared_session()
        if new_session is not None:
            self.manager.add_session(new_session)

        # 2) Check if we have enough sessions to start balancing/coverage
        if not self.manager.has_sufficient_sessions():
            # Not enough data yet -> stop here
            return

        # 3) BALANCING
        balancing_report = self.manager.compute_balancing_report()
        self.io.send_balancing_report(balancing_report)
        self.balancing_view.generate_report_plot(balancing_report)

        if not self.config.service_flag:
            bal_decision = self.io.receive_user_decision(kind="balancing")
        else:
            bal_decision = self.manager.auto_decision_balancing(balancing_report)

        if not bal_decision.get("balanced", False):
            # Send config and stop: need more / different data
            self.io.send_configuration(self.config.to_dict())
            return

        # 4) COVERAGE
        coverage_report = self.manager.compute_coverage_report()
        self.io.send_coverage_report(coverage_report)
        self.coverage_view.generate_coverage_report(coverage_report)
 
        if not self.config.service_flag:
            cov_decision = self.io.receive_user_decision(kind="coverage")
        else:
            cov_decision = self.manager.auto_decision_coverage(coverage_report)
 
        if not cov_decision.get("covered", False):
            self.io.send_configuration(self.config.to_dict())
            return
 
        # 5) LEARNING SET GENERATION
        all_sessions = self.storage.load_all_sessions()
        learningset = self.splitter.generate_learning_sets(all_sessions, self.config)
        self.io.send_learning_sets(learningset)
        
