"""
Module: testing_orchestrator.py
Author: Antonio Ciociola

Classes:
    TestingOrchestrator: class that handles testing of the classifier
"""
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from development_system._testing_report import TestingReport
from development_system.training_orchestrator import TrainingOrchestrator

import logging
import utility.colored_logging

class TestingOrchestrator:
    """
    This class handles the testing process of the classifier
    """
    def __init__(self):
        """
        Constructor of the testing orchestrator
        """
        self._classifier = None
        self._test_results = None

    def testClassifier(self, trained_classifier, learning_sets):
        """
        Test the pre-trained classifier and generate metrics
        :param trained_classifier:
            Trained classifier dictionary from validation (contains model and scaler)
        :param learning_sets:
            LearningSets object with test data
        :return:
            TestingReport with metrics
        """

        # Get test data
        X_test = learning_sets.get_test_features()
        y_test = learning_sets.get_test_labels()
        
        # Use the pre-trained classifier directly
        model = trained_classifier['model']
        scaler = trained_classifier['scaler']
        
        # Scale test data and make predictions
        X_test_scaled = scaler.transform(X_test)
        y_pred = model.predict(X_test_scaled)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        logging.debug(f"\nTest Results:")
        logging.debug(f"  Accuracy:  {accuracy:.4f}")
        logging.debug(f"  Precision: {precision:.4f}")
        logging.debug(f"  Recall:    {recall:.4f}")
        logging.debug(f"  F1 Score:  {f1:.4f}")
        
        # Create testing report
        testing_report = TestingReport(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            classifier=trained_classifier
        )
        
        self._classifier = trained_classifier
        self._test_results = testing_report
        return testing_report

    def getTestResults(self):
        """
        :return:
            Dictionary containing test results
        """
        return self._test_results
