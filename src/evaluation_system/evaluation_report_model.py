"""
Module: evaluation_report.py
Author: Francesco Barcherini

Classes:
    EvaluationReport: model class to represent the evaluation report
"""
from typing import List, Tuple

from evaluation_system.label import Label
from evaluation_system.configuration_parameters import ConfigurationParameters


class EvaluationReportModel:
    """
    Class used to handle the evaluation report
    """

    def __init__(self):
        """
        Constructor which initialize the number of evaluation report genereted
        since the beginning of the session
        """
        self._report_counter = 0
        self._total_errors = 0
        self._consecutive_errors = 0
        self._max_errors = None
        self._max_consecutive_errors = None
        self._labels = None

    def create_report(self, labels: List[Label]):
        """
        Method used to generate the evaluation report, which is stored as a json file
        :param
            labels: list of pairs of labels (classifier label, expert label)
        """
        # compute the total error of the current evaluation
        self._total_errors = self._compute_total_errors(labels)
        # compute the maximum consecutive errors of the current evaluation
        self._consecutive_errors = self._compute_consecutive_errors(labels)
        self._report_counter = self._report_counter + 1
        self._max_errors = ConfigurationParameters.MAX_ERRORS
        self._max_consecutive_errors = ConfigurationParameters.MAX_CONSECUTIVE_ERRORS
        self._labels = labels
        print("Evaluation report generated")

    @staticmethod
    def _compute_total_errors(labels):
        """
        Private method to compute the total number of errors of the evaluation report
        :param
            labels: list of pairs of labels (classifier label, expert label)
        :return:
            total_errors: total number of errors
        """
        total_errors = 0
        for (classifier_label, expert_label) in labels:
            if classifier_label.get_power_level() != expert_label.get_power_level():
                total_errors = total_errors + 1

        return total_errors

    @staticmethod
    def _compute_consecutive_errors(labels):
        """
        Private method to compute the maximum number of consecutive errors of the evaluation report
        :param
            labels: list of pairs of labels (classifier label, expert label)
        :return:
            max_consecutive_errors: maximum number of consecutive errors
        """
        consecutive_errors = 0
        max_consecutive_errors = 0
        for (classifier_label, expert_label) in labels:
            if classifier_label.get_power_level() != expert_label.get_power_level():
                consecutive_errors = consecutive_errors + 1
                max_consecutive_errors = max(consecutive_errors, max_consecutive_errors)
            else:
                consecutive_errors = 0

        return max_consecutive_errors

    def get_report_counter(self) -> int:
        """
        :return:
            report_counter: number of evaluation reports generated since the
            beginning of the session
        """
        return self._report_counter

    def get_total_errors(self):
        """
        :return:
            total_errors: number of errors of the evaluation report
        """
        return self._total_errors

    def get_consecutive_errors(self) -> int:
        """
        :return:
            consecutive_errors: consecutive number of errors of the evaluation report
        """
        return self._consecutive_errors

    def get_max_errors(self) -> int:
        """
        :return:
            max_errors: maximum number of errors allowed
        """
        return self._max_errors

    def get_max_consecutive_errors(self) -> int:
        """
        :return:
            max_consecutive_errors: maximum number of consecutive errors allowed
        """
        return self._max_consecutive_errors

    def get_labels(self) -> List[Tuple[Label, Label]]:
        """
        :return:
            labels: list of pairs of labels (classifier label, expert label)
        """
        return self._labels
