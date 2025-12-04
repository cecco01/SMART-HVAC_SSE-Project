"""
Module: learning_curve.py
Author: Antonio Ciociola

Classes:
    LearningCurve: model class to represent a learning curve
"""


class LearningCurve:
    """
    Model class to represent a learning curve object
    """
    def __init__(self, train_scores, val_scores, train_sizes):
        """
        Constructor of a learning curve object
        :param train_scores:
            Training scores for different training set sizes
        :param val_scores:
            Validation scores for different training set sizes
        :param train_sizes:
            Different training set sizes used
        """
        self._train_scores = train_scores
        self._val_scores = val_scores
        self._train_sizes = train_sizes

    def get_train_scores(self):
        """
        :return:
            _train_scores: training scores
        """
        return self._train_scores

    def get_val_scores(self):
        """
        :return:
            _val_scores: validation scores
        """
        return self._val_scores

    def get_train_sizes(self):
        """
        :return:
            _train_sizes: training set sizes
        """
        return self._train_sizes

    def set_train_scores(self, new_train_scores):
        """
        :param new_train_scores:
            new training scores to be set
        """
        self._train_scores = new_train_scores

    def set_val_scores(self, new_val_scores):
        """
        :param new_val_scores:
            new validation scores to be set
        """
        self._val_scores = new_val_scores

    def set_train_sizes(self, new_train_sizes):
        """
        :param new_train_sizes:
            new training sizes to be set
        """
        self._train_sizes = new_train_sizes

    def to_dict(self):
        """
        :return:
            dictionary representation of the learning curve
        """
        return {
            'train_scores': self._train_scores,
            'val_scores': self._val_scores,
            'train_sizes': self._train_sizes
        }
