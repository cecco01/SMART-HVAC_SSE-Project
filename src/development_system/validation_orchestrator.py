"""
Module: validation_orchestrator.py
Author: Antonio Ciociola

Classes:
    ValidationOrchestrator: class that handles validation of the classifier
"""
import numpy as np
from sklearn.model_selection import cross_val_score
from development_system._grid_search_parameters import GridSearchParameters
from development_system._validation_report import ValidationReport
from development_system.training_orchestrator import TrainingOrchestrator


class ValidationOrchestrator:
    """
    This class handles the validation process of the classifier through grid search
    """

    def __init__(self):
        """
        Initialization of Validation Orchestrator
        """
        self._best_params = None
        self._validation_results = []

    def retrieveAverageParameters(self):
        """
        Retrieve average parameters from previous validation runs or use defaults
        :return:
            Dictionary of average parameters
        """
        # Default parameters for HVAC MLPClassifier
        average_params = {
            'hidden_layer_sizes': (100, 50),
            'max_iter': 200,
            'learning_rate_init': 0.001
        }
        print(f"Retrieved average parameters: {average_params}")
        return average_params

    def gridSearch(self, grid_search_params, learning_sets):
        """
        Perform grid search over hyperparameters configurations
        :param grid_search_params:
            GridSearchParameters object with parameter combinations
        :param learning_sets:
            LearningSets object with train/validation data
        :return:
            ValidationReport object with results from grid search
        """
        print("\n=== Starting Grid Search Validation ===")
        
        # Get all parameter combinations
        param_combinations = grid_search_params.get_parameter_combinations()
        print(f"Testing {len(param_combinations)} parameter combinations")
        
        # Prepare data
        X_train = learning_sets.get_train_features()
        y_train = learning_sets.get_train_labels()
        X_val = learning_sets.get_validation_features()
        y_val = learning_sets.get_validation_labels()
        
        best_score = -1
        best_params = None
        all_scores = []
        
        # Test each parameter combination
        for idx, params in enumerate(param_combinations):
            print(f"\nTesting configuration {idx + 1}/{len(param_combinations)}: {params}")
            
            # Train with these parameters
            trainer = TrainingOrchestrator()
            trainer.setParameters(params)
            trainer.trainClassifier(X_train, y_train)
            
            # Validate on validation set
            predictions = trainer.predict(X_val)
            score = np.mean(predictions == y_val)
            all_scores.append(score)
            
            print(f"Validation accuracy: {score:.4f}")
            
            # Track best parameters
            if score > best_score:
                best_score = score
                best_params = params
                
        print(f"\n=== Grid Search Complete ===")
        print(f"Best validation score: {best_score:.4f}")
        print(f"Best parameters: {best_params}")
        
        # Create validation report
        validation_report = ValidationReport(
            best_params=best_params,
            best_score=best_score,
            all_scores=all_scores,
            param_combinations=param_combinations
        )
        
        self._best_params = best_params
        return validation_report


