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

    def generateLearningCurve(self, training_orchestrator):
        """
        Generate a learning curve for the current classifier
        This tracks cross-entropy loss over different training iterations
        :return:
            LearningCurve object with training losses
        """
        losses = training_orchestrator._model.loss_curve_
        
        # Create LearningCurve object with just the losses
        learning_curve = LearningCurve(losses=list(losses))
        
        return learning_curve