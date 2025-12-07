"""
Module: learning_curve_model.py
Author: Antonio Ciociola

Classes:
    LearningCurveModel: class that generates learning curves
"""
import random
from development_system._learning_curve import LearningCurve


class LearningCurveModel:
    """
    This class is responsible for generating learning curves for the classifier
    """
    def __init__(self):
        """
        Constructor of the learning curve model
        """
        pass

    def generateLearningCurve(self,training_orchestrator):
        """
        Generate a learning curve for the current classifier
        This tracks cross-entropy loss over different training iterations
        :return:
            List of tuples (iteration, cross_entropy_loss)
        """


        losses = training_orchestrator._model.loss_curve_
        return losses