"""
Module: learning_curve.py
Author: Antonio Ciociola

Classes:
    LearningCurve: model class to represent a learning curve
"""


class LearningCurve:
    """
    Model class to represent a learning curve object
    Simple list of training losses
    """
    def __init__(self, losses):
        """
        Constructor of a learning curve object
        :param losses:
            List of training losses (cross-entropy) over iterations
        """
        self.losses = losses

    def to_dict(self):
        """
        :return:
            dictionary representation of the learning curve
        """
        return {
            'losses': self.losses
        }
