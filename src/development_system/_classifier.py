"""
Module: classifier.py
Author: Antonio Ciociola

Classes:
    Classifier: model class to represent a trained classifier
"""


class Classifier:
    """
    Model class to represent a trained classifier
    """
    def __init__(self, num_layers, num_neurons, training_error, validation_error, model):
        """
        Constructor of a classifier object
        :param num_layers:
            Number of hidden layers in the neural network
        :param num_neurons:
            Number of neurons per hidden layer
        :param training_error:
            Cross-entropy loss on training data
        :param validation_error:
            Cross-entropy loss on validation data
        :param model:
            The trained MLPClassifier model with scaler
        """
        self.num_layers = num_layers
        self.num_neurons = num_neurons
        self.training_error = training_error
        self.validation_error = validation_error
        self.model = model  # Dictionary with 'model' and 'scaler' keys

    def to_dict(self):
        """
        :return:
            Dictionary representation of the classifier
        """
        return {
            'num_layers': self.num_layers,
            'num_neurons': self.num_neurons,
            'training_error': self.training_error,
            'validation_error': self.validation_error
            # Note: model is not serialized
        }
