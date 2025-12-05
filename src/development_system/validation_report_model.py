"""
Module: validation_report_model.py
Author: Antonio Ciociola

Classes:
    ValidationReportModel: class that manages validation report data
"""
from development_system._validation_report import ValidationReport


class ValidationReportModel:
    """
    This class is responsible for managing validation report data
    """
    def __init__(self):
        """
        Constructor of the validation report model
        """
        self._configurations = []
        self._scores = []

    def addDataValidationReport(self, configuration, score):
        """
        Add data to the validation report
        :param configuration:
            Dictionary of hyperparameters configuration
        :param score:
            Validation score for this configuration
        """
        self._configurations.append(configuration)
        self._scores.append(score)
        print(f"Added configuration with score: {score}")

    def generateReport(self):
        """
        Generate a ValidationReport object from collected data
        :return:
            ValidationReport object
        """
        return ValidationReport(self._configurations, self._scores)

    def reset(self):
        """
        Reset the collected data
        """
        self._configurations = []
        self._scores = []
