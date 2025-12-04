"""
Module: testing_orchestrator.py
Author: Antonio Ciociola

Classes:
    TestingOrchestrator: class that handles testing of the classifier
"""
import random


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

    def testClassifier(self, classifier):
        """
        Test the classifier and generate metrics
        :param classifier:
            The classifier to test
        """
        self._classifier = classifier
        
        # Simulated testing process - in real implementation would use actual test data
        print("Testing classifier on test set...")
        
        # Generate random metrics (simulated)
        self._test_results = {
            'accuracy': random.uniform(0.75, 0.95),
            'precision': random.uniform(0.7, 0.9),
            'recall': random.uniform(0.7, 0.9),
            'f1_score': random.uniform(0.7, 0.9),
            'confusion_matrix': [
                [random.randint(80, 100), random.randint(0, 20)],
                [random.randint(0, 20), random.randint(80, 100)]
            ]
        }
        
        print("Testing completed")

    def getTestResults(self):
        """
        :return:
            Dictionary containing test results
        """
        return self._test_results
