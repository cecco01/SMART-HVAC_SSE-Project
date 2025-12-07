"""
Module: validation_report.py
Author: Antonio Ciociola

Classes:
    ValidationReport: model class to represent the validation report with top 5 models
"""


class ValidationReport:
    """
    Class that represent the model of the ValidationReport
    Stores top 5 models with their training error, validation error, and hyperparameters
    """
    def __init__(self, top_models):
        """
        Constructor of the ValidationReport
        :param top_models:
            List of dictionaries containing top 5 models, each with:
            - params: hyperparameters configuration
            - train_error: training cross-entropy loss
            - val_error: validation cross-entropy loss
            - error_diff: absolute difference between validation and training error
            - accuracy: validation accuracy (for reference)
            - classifier: trained classifier object
        """
        self._top_models = top_models

    def get_top_models(self):
        """
        :return:
            List of top 5 models with all their metrics
        """
        return self._top_models
    
    def get_model(self, index):
        """
        Get a specific model by index (0-4)
        :param index:
            Index of the model (0 for best, 4 for 5th best)
        :return:
            Dictionary with model metrics and parameters
        """
        if 0 <= index < len(self._top_models):
            return self._top_models[index]
        return None

    def get_best_params(self):
        """
        :return:
            Dictionary of best hyperparameters (from model with lowest validation error)
        """
        return self._top_models[0]['params']

    def get_best_score(self):
        """
        :return:
            Best validation error (lowest cross-entropy loss)
        """
        return self._top_models[0]['val_error']

    def get_all_scores(self):
        """
        :return:
            List of all validation errors for top 5 models
        """
        return [model['val_error'] for model in self._top_models]
    
    def get_param_combinations(self):
        """
        :return:
            List of hyperparameter configurations for top 5 models
        """
        return [model['params'] for model in self._top_models]

    def get_configurations(self):
        """
        :return:
            List of hyperparameter configurations (alias for param_combinations)
        """
        return self.get_param_combinations()

    def get_scores(self):
        """
        :return:
            List of validation errors (alias for all_scores)
        """
        return self.get_all_scores()

    def to_dict(self):
        """
        :return:
            A dictionary representing the validation report
        """
        return {
            'top_models': self._top_models,
            'best_params': self.get_best_params(),
            'best_val_error': self.get_best_score()
        }
