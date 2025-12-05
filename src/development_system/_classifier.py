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
    def __init__(self, model_type, parameters, trained=False):
        """
        Constructor of a classifier object
        :param model_type:
            Type of the classifier (e.g., 'RandomForest', 'SVM')
        :param parameters:
            Dictionary of parameters used to train the classifier
        :param trained:
            Boolean indicating if the classifier has been trained
        """
        self._model_type = model_type
        self._parameters = parameters
        self._trained = trained
        self._model = None

    def get_model_type(self):
        """
        :return:
            The type of the classifier
        """
        return self._model_type

    def get_parameters(self):
        """
        :return:
            Dictionary of classifier parameters
        """
        return self._parameters

    def is_trained(self):
        """
        :return:
            Boolean indicating if the classifier is trained
        """
        return self._trained

    def set_trained(self, trained):
        """
        :param trained:
            Boolean to set the trained status
        """
        self._trained = trained

    def get_model(self):
        """
        :return:
            The trained model object
        """
        return self._model

    def set_model(self, model):
        """
        :param model:
            The model object to set
        """
        self._model = model

    def to_dict(self):
        """
        :return:
            Dictionary representation of the classifier
        """
        return {
            'model_type': self._model_type,
            'parameters': self._parameters,
            'trained': self._trained
        }
