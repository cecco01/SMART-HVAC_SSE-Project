"""
Module: testing_report_model.py
Author: Antonio Ciociola

Classes:
    TestingReportModel: class that manages testing report data
"""
from development_system._testing_report import TestingReport


class TestingReportModel:
    """
    This class is responsible for managing testing report data
    """
    def __init__(self):
        """
        Constructor of the testing report model
        """
        self._report = None

    def updateReport(self, accuracy, precision, recall, f1_score, confusion_matrix):
        """
        Update the testing report with new metrics
        :param accuracy:
            Accuracy metric
        :param precision:
            Precision metric
        :param recall:
            Recall metric
        :param f1_score:
            F1 score metric
        :param confusion_matrix:
            Confusion matrix
        """
        self._report = TestingReport(accuracy, precision, recall, f1_score, confusion_matrix)
        print("Testing report updated")

    def getReport(self):
        """
        :return:
            TestingReport object
        """
        return self._report
