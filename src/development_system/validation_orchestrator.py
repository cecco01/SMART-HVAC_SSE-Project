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

import logging
import utility.colored_logging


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

    def gridSearch(self, grid_search_params, num_iterations, learning_sets, overfitting_tolerance):
        """
        Perform grid search over hyperparameters configurations
        :param grid_search_params:
            GridSearchParameters object with parameter combinations
        :param num_iterations:
            Number of training iterations
        :param learning_sets:
            LearningSets object with train/validation data
        :param overfitting_tolerance:
            Float threshold for acceptable overfitting
        :return:
            ValidationReport object with top 5 classifiers and overfitting tolerance
        """
        
        # Get all parameter combinations
        param_combinations = grid_search_params.get_parameter_combinations()
        logging.info(f"Testing {len(param_combinations)} parameter combinations")
        
        # Prepare data
        X_train = learning_sets.get_train_features()
        y_train = learning_sets.get_train_labels()
        X_val = learning_sets.get_validation_features()
        y_val = learning_sets.get_validation_labels()
        
        all_results = []
        
        # Test each parameter combination
        for idx, params in enumerate(param_combinations):
            logging.info(f"Testing configuration {idx + 1}/{len(param_combinations)}: {params}")
            
            # Extract architecture from params
            hidden_layer_sizes = params['hidden_layer_sizes']
            num_layers = len(hidden_layer_sizes)
            num_neurons = hidden_layer_sizes[0]  # All layers have same neurons

            # Train with these parameters
            from development_system._training_parameters import TrainingParameters
            training_params = TrainingParameters(
                num_iterations=num_iterations,
                num_layers=num_layers,
                num_neurons=num_neurons
            )
            
            trainer = TrainingOrchestrator()
            trainer.setParameters(training_params)
            trainer.setTrainData(X_train, y_train)
            train_error = trainer.trainClassifier()
            
            # Validate on validation set
            from sklearn.metrics import log_loss
            y_val_pred_proba = trainer._model.predict_proba(trainer._scaler.transform(X_val))
            
            try:
                val_error = log_loss(
                    y_val,
                    y_val_pred_proba,
                    labels=[0,1,2]
                )
            except ValueError as e:
                print(y_val)
                print(y_val_pred_proba)
                raise e

            # Calculate accuracy for logging
            predictions = trainer.predict(X_val)
            accuracy = np.mean(predictions == y_val)
            
            logging.debug(f"Training error (cross-entropy): {train_error:.4f}")
            logging.debug(f"Validation error (cross-entropy): {val_error:.4f}")
            logging.debug(f"Validation accuracy: {accuracy:.4f}")
            
            # Extract architecture info
            hidden_layer_sizes = params.get('hidden_layer_sizes')
            num_layers = len(hidden_layer_sizes)
            num_neurons = hidden_layer_sizes[0] if hidden_layer_sizes else 0
            
            # Create Classifier object
            from development_system._classifier import Classifier
            classifier_obj = Classifier(
                num_layers=num_layers,
                num_neurons=num_neurons,
                training_error=train_error,
                validation_error=val_error,
                model=trainer.getClassifier()
            )
            
            all_results.append({
                'params': params,
                'num_layers': num_layers,
                'num_neurons': num_neurons,
                'train_error': train_error,
                'val_error': val_error,
                'error_diff': abs(val_error - train_error),
                'accuracy': accuracy,
                'classifier': classifier_obj
            })
        
        # Sort by validation error (ascending - lower is better)
        all_results.sort(key=lambda x: x['val_error'])
        
        # Get top 5 models
        top_5_models = all_results[:5]
        
        logging.debug(f"\n=== Grid Search Complete ===")
        logging.debug(f"Best validation error: {top_5_models[0]['val_error']:.4f}")
        logging.debug(f"Best parameters: {top_5_models[0]['params']}")
        
        # Extract just the classifiers for the validation report
        top_5_classifiers = [model['classifier'] for model in top_5_models]
        
        # Create validation report with top 5 classifiers and overfitting tolerance
        validation_report = ValidationReport(top_5_classifiers, overfitting_tolerance)
        
        self._best_params = top_5_models[0]['params']
        return validation_report


