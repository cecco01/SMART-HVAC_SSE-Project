"""
Module: validation_report.py
Author: Antonio Ciociola

Classes:
    ValidationReport: model class to represent the validation report
"""


class ValidationReport:
    """
    Class that represent the model of the ValidationReport
    """
    def __init__(self, configurations, scores):
        """
        Constructor of the ValidationReport
        :param configurations:
            List of hyperparameter configurations tested
        :param scores:
            List of validation scores for each configuration
        """
        self._configurations = configurations
        self._scores = scores

    def get_configurations(self):
        """
        :return:
            List of hyperparameter configurations
        """
        return self._configurations

    def get_scores(self):
        """
        :return:
            List of validation scores
        """
        return self._scores

    def to_dict(self):
        """
        :return:
            A dictionary representing the validation report
        """
        return {
            'configurations': self._configurations,
            'scores': self._scores
        }
