"""
Module: grid_search_parameters.py
Author: Antonio Ciociola

Classes:
    GridSearchParameters: model class to represent grid search parameters
"""
import itertools


class GridSearchParameters:
    """
    Model class to represent grid search parameters
    """
    def __init__(self, parameter_grid):
        """
        Constructor of grid search parameters
        :param parameter_grid:
            Dictionary where keys are parameter names and values are lists of values to try
        """
        self._parameter_grid = parameter_grid

    def get_parameter_grid(self):
        """
        :return:
            Dictionary of parameter grid
        """
        return self._parameter_grid

    def set_parameter_grid(self, parameter_grid):
        """
        :param parameter_grid:
            New parameter grid to set
        """
        self._parameter_grid = parameter_grid

    def get_parameter_combinations(self):
        """
        Generate all combinations of parameters
        :return:
            List of dictionaries, each representing a parameter combination
        """
        keys = list(self._parameter_grid.keys())
        values = list(self._parameter_grid.values())
        
        combinations = []
        for combination in itertools.product(*values):
            combinations.append(dict(zip(keys, combination)))
        
        return combinations

    def to_dict(self):
        """
        :return:
            Dictionary representation of grid search parameters
        """
        return {
            'parameter_grid': self._parameter_grid
        }
