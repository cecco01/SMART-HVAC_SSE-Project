"""
Module: validation_report.py
Author: Antonio Ciociola

Classes:
    ValidationReport: model class to represent the validation report with top 5 classifiers
"""


class ValidationReport:
    """
    Class that represent the model of the ValidationReport
    Stores top 5 classifiers and overfitting tolerance threshold
    """
    def __init__(self, best_classifiers, overfitting_tolerance):
        """
        Constructor of the ValidationReport
        :param best_classifiers:
            List of top 5 Classifier objects sorted by validation error (best first)
        :param overfitting_tolerance:
            Float threshold for acceptable overfitting (error difference between validation and training)
        """
        self.best_classifiers = best_classifiers
        self.overfitting_tolerance = overfitting_tolerance

    def to_dict(self):
        """
        :return:
            A dictionary representing the validation report
        """
        return {
            'best_classifiers': [classifier.to_dict() for classifier in self.best_classifiers],
            'overfitting_tolerance': self.overfitting_tolerance
        }
