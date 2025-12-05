"""
Module: testing_report.py
Author: Antonio Ciociola

Classes:
    TestingReport: model class to represent the testing report
"""


class TestingReport:
    """
    Class that represent the model of the TestingReport
    """
    def __init__(self, accuracy, precision, recall, f1_score, classifier=None, confusion_matrix=None):
        """
        Constructor of the TestingReport
        :param accuracy:
            Accuracy of the classifier on test set
        :param precision:
            Precision of the classifier on test set
        :param recall:
            Recall of the classifier on test set
        :param f1_score:
            F1 score of the classifier on test set
        :param classifier:
            The trained classifier object (optional)
        :param confusion_matrix:
            Confusion matrix of the classifier on test set (optional)
        """
        self._accuracy = accuracy
        self._precision = precision
        self._recall = recall
        self._f1_score = f1_score
        self._classifier = classifier
        self._confusion_matrix = confusion_matrix

    def get_accuracy(self):
        """
        :return:
            Accuracy metric
        """
        return self._accuracy

    def get_precision(self):
        """
        :return:
            Precision metric
        """
        return self._precision

    def get_recall(self):
        """
        :return:
            Recall metric
        """
        return self._recall

    def get_f1_score(self):
        """
        :return:
            F1 score metric
        """
        return self._f1_score
    
    def get_classifier(self):
        """
        :return:
            The trained classifier object
        """
        return self._classifier

    def get_confusion_matrix(self):
        """
        :return:
            Confusion matrix
        """
        return self._confusion_matrix

    def to_dict(self):
        """
        :return:
            A dictionary representing the testing report
        """
        return {
            'accuracy': self._accuracy,
            'precision': self._precision,
            'recall': self._recall,
            'f1_score': self._f1_score,
            'confusion_matrix': self._confusion_matrix
        }
