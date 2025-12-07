"""
Module: grid_search_parameters.py
Author: Antonio Ciociola

Classes:
    GridSearchParameters: model class to represent grid search parameters
"""
import itertools


class GridSearchParameters:
    """
    Model class to represent grid search parameters using layer and neuron ranges
    """
    def __init__(self, min_layers, step_layers, max_layers, min_neurons, step_neurons, max_neurons):
        """
        Constructor of grid search parameters
        :param min_layers: Minimum number of hidden layers
        :param step_layers: Step size for number of layers
        :param max_layers: Maximum number of hidden layers
        :param min_neurons: Minimum number of neurons per layer
        :param step_neurons: Step size for number of neurons
        :param max_neurons: Maximum number of neurons per layer
        """
        self.min_layers = min_layers
        self.step_layers = step_layers
        self.max_layers = max_layers
        self.min_neurons = min_neurons
        self.step_neurons = step_neurons
        self.max_neurons = max_neurons
        
        # Generate the parameter grid from the layer/neuron specifications
        self._parameter_grid = self._generate_parameter_grid()

    def _generate_parameter_grid(self):
        """
        Generate parameter grid from layer and neuron specifications
        Only generates architectures where all layers have the same number of neurons
        (e.g., (50, 50), (100, 100), not (50, 100))
        :return:
            Dictionary with 'hidden_layer_sizes' key
        """
        hidden_layer_sizes = []
        
        # Generate all layer configurations
        for num_layers in range(self.min_layers, self.max_layers + 1, self.step_layers):
            # Generate configurations with same neurons per layer
            for num_neurons in range(self.min_neurons, self.max_neurons + 1, self.step_neurons):
                # Create tuple with same number of neurons for all layers
                hidden_layer_sizes.append(tuple([num_neurons] * num_layers))
        
        return {
            'hidden_layer_sizes': hidden_layer_sizes,
        }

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
            'min_layers': self.min_layers,
            'step_layers': self.step_layers,
            'max_layers': self.max_layers,
            'min_neurons': self.min_neurons,
            'step_neurons': self.step_neurons,
            'max_neurons': self.max_neurons,
            'parameter_grid': self._parameter_grid
        }
