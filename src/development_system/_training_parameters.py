"""
Module: training_parameters.py
Author: Antonio Ciociola

Classes:
    TrainingParameters: model class to represent training parameters
"""


class TrainingParameters:
    """
    Model class to represent training parameters
    """
    def __init__(self, num_iterations, num_layers, num_neurons):
        """
        Constructor of training parameters
        :param num_iterations:
            Number of training iterations
        :param num_layers:
            Number of hidden layers
        :param num_neurons:
            Number of neurons per layer
        """
        self.num_iterations = num_iterations
        self.num_layers = num_layers
        self.num_neurons = num_neurons

    def to_dict(self):
        """
        :return:
            Dictionary representation of training parameters
        """
        return {
            'num_iterations': self.num_iterations,
            'num_layers': self.num_layers,
            'num_neurons': self.num_neurons
        }
