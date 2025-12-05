"""
Module: validation_report.py
Author: Antonio Ciociola

Classes:
    ValidationReport: model class to represent the validation report
"""


class ValidationReport:
    """
    Class that represent the model of the ValidationReport
    """
    def __init__(self, best_params, best_score, all_scores, param_combinations):
        """
        Constructor of the ValidationReport
        :param best_params:
            Dictionary of best hyperparameters found
        :param best_score:
            Best validation score achieved
        :param all_scores:
            List of all validation scores for each configuration
        :param param_combinations:
            List of all parameter combinations tested
        """
        self._best_params = best_params
        self._best_score = best_score
        self._all_scores = all_scores
        self._param_combinations = param_combinations

    def get_best_params(self):
        """
        :return:
            Dictionary of best hyperparameters
        """
        return self._best_params

    def get_best_score(self):
        """
        :return:
            Best validation score
        """
        return self._best_score

    def get_all_scores(self):
        """
        :return:
            List of all validation scores
        """
        return self._all_scores
    
    def get_param_combinations(self):
        """
        :return:
            List of all parameter combinations tested
        """
        return self._param_combinations

    def get_configurations(self):
        """
        :return:
            List of hyperparameter configurations (alias for param_combinations)
        """
        return self._param_combinations

    def get_scores(self):
        """
        :return:
            List of validation scores (alias for all_scores)
        """
        return self._all_scores

    def to_dict(self):
        """
        :return:
            A dictionary representing the validation report
        """
        return {
            'best_params': self._best_params,
            'best_score': self._best_score,
            'all_scores': self._all_scores,
            'param_combinations': self._param_combinations
        }
