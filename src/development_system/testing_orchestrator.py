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

    def testClassifier(self, classifier_params, learning_sets):
        """
        Test the classifier and generate metrics
        :param classifier_params:
            Parameters of the best classifier from validation
        :param learning_sets:
            LearningSets object with test data
        :return:
            TestingReport with metrics
        """
        print("\n=== Testing Classifier ===")
        
        # Get test data
        X_test = learning_sets.get_test_features()
        y_test = learning_sets.get_test_labels()
        
        # Train classifier with best parameters on full training+validation set
        trainer = TrainingOrchestrator()
        trainer.setParameters(classifier_params)
        
        # Combine training and validation data
        X_train_full = np.vstack([
            learning_sets.get_train_features(),
            learning_sets.get_validation_features()
        ])
        y_train_full = np.hstack([
            learning_sets.get_train_labels(),
            learning_sets.get_validation_labels()
        ])
        
        trainer.trainClassifier(X_train_full, y_train_full)
        
        # Make predictions on test set
        y_pred = trainer.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        print(f"\nTest Results:")
        print(f"  Accuracy:  {accuracy:.4f}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  F1 Score:  {f1:.4f}")
        
        # Create testing report
        testing_report = TestingReport(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            classifier=trainer.getClassifier()
        )
        
        self._classifier = trainer.getClassifier()
        self._test_results = testing_report
        return testing_report

    def getTestResults(self):
        """
        :return:
            Dictionary containing test results
        """
        return self._test_results
