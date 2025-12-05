"""
Module: evaluation_report.py
Author: Francesco Barcherini

Classes:
    EvaluationReport: model class to represent the evaluation report
"""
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
        self.report_counter = 0
        self.total_errors = 0
        self.consecutive_errors = 0
        self.max_errors = None
        self.max_consecutive_errors = None
        self.labels = None

    def create_report(self, labels):
        """
        Method used to generate the evaluation report, which is stored as a json file
        :param
            labels: list of pairs of labels (classifier label, expert label)
        """
        # compute the total error of the current evaluation
        self.total_errors = self._compute_total_errors(labels)
        # compute the maximum consecutive errors of the current evaluation
        self.consecutive_errors = self._compute_consecutive_errors(labels)
        self.report_counter = self.report_counter + 1
        self.max_errors = ConfigurationParameters.MAX_ERRORS
        self.max_consecutive_errors = ConfigurationParameters.MAX_CONSECUTIVE_ERRORS
        self.labels = labels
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

    def get_report_counter(self):
        """
        :return:
            report_counter: number of evaluation reports generated since the
            beginning of the session
        """
        return self.report_counter

    def get_total_errors(self):
        """
        :return:
            total_errors: number of errors of the evaluation report
        """
        return self.total_errors

    def get_consecutive_errors(self):
        """
        :return:
            consecutive_errors: consecutive number of errors of the evaluation report
        """
        return self.consecutive_errors

    def get_max_errors(self):
        """
        :return:
            max_errors: maximum number of errors allowed
        """
        return self.max_errors

    def get_max_consecutive_errors(self):
        """
        :return:
            max_consecutive_errors: maximum number of consecutive errors allowed
        """
        return self.max_consecutive_errors

    def get_labels(self):
        """
        :return:
            labels: list of pairs of labels (classifier label, expert label)
        """
        return self.labels

# class EvaluationReport:
#     """
#     Class that represent the model of the EvaluationReport
#     """
#     def __init__(self, expert_labels, classifier_labels, total_errors,
#                  consecutive_errors, max_errors, max_consecutive_errors):
#         """
#         Constructor of the EvaluationReport
#         :param
#             expert_labels: list of labels classified by the expert
#         :param
#             classifier_labels: list of labels classified by the classifier
#         :param
#             total_errors: number of errors computed during evaluation process
#         :param
#             consecutive_errors: maximum number of consecutive errors computed
#             during evaluation process
#         :param
#             max_errors: maximum number of errors allowed
#         :param
#             max_consecutive_errors: maximum number of consecutive errors allowed
#         """
#         self._expert_labels = expert_labels
#         self._classifier_labels = classifier_labels
#         self._total_errors = total_errors
#         self._consecutive_errors = consecutive_errors
#         self._max_errors = max_errors
#         self._max_consecutive_errors = max_consecutive_errors

#     def get_expert_labels(self):
#         """
#         :return:
#             List of labels classified by the expert
#         """
#         return self._expert_labels

#     def get_classifier_labels(self):
#         """
#         :return:
#             List of labels classified by the classifier
#         """
#         return self._classifier_labels

#     def get_total_erros(self):
#         """
#         :return:
#             _total_errors: number of errors
#         """
#         return self._total_errors

#     def get_consecutive_errors(self):
#         """
#         :return:
#             _consecutive_errors: maximum number of consecutive errors
#         """
#         return self._consecutive_errors

#     def get_max_errors(self):
#         """
#         :return:
#             _max_errors: maximum number of errors allowed
#         """
#         return self._max_errors

#     def get_max_consecutive_errors(self):
#         """
#         :return:
#             _max_consecutive_errors: maximum number of consecutive errors allowed
#         """
#         return self._max_consecutive_errors

#     def to_dict(self):
#         """
#         :return:
#             A dictionary representing the evaluation report
#         """
#         return {
#             'expert_labels': self._expert_labels,
#             'classifier_labels': self._classifier_labels,
#             'total_errors': self._total_errors,
#             'consecutive_errors': self._consecutive_errors,
#             'max_errors': self._max_errors,
#             'max_consecutive_errors': self._max_consecutive_errors
#         }
