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
    def __init__(self, num_iterations=100, learning_rate=0.01, batch_size=32):
        """
        Constructor of training parameters
        :param num_iterations:
            Number of training iterations
        :param learning_rate:
            Learning rate for training
        :param batch_size:
            Batch size for training
        """
        self._num_iterations = num_iterations
        self._learning_rate = learning_rate
        self._batch_size = batch_size

    def get_num_iterations(self):
        """
        :return:
            Number of iterations
        """
        return self._num_iterations

    def get_learning_rate(self):
        """
        :return:
            Learning rate
        """
        return self._learning_rate

    def get_batch_size(self):
        """
        :return:
            Batch size
        """
        return self._batch_size

    def set_num_iterations(self, num_iterations):
        """
        :param num_iterations:
            New number of iterations
        """
        self._num_iterations = num_iterations

    def to_dict(self):
        """
        :return:
            Dictionary representation of training parameters
        """
        return {
            'num_iterations': self._num_iterations,
            'learning_rate': self._learning_rate,
            'batch_size': self._batch_size
        }
