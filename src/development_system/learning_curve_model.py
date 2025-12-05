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

    def generateLearningCurve(self):
        """
        Generate a learning curve for the current classifier
        This is a simulation that generates random scores
        :return:
            LearningCurve object
        """
        # Simulated learning curve generation
        train_sizes = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
        
        # Simulating increasing training scores (with some noise)
        train_scores = [0.5 + (i / 100) * 0.4 + random.uniform(-0.05, 0.05) 
                       for i in train_sizes]
        
        # Simulating validation scores (slightly lower than training)
        val_scores = [score - random.uniform(0.05, 0.15) for score in train_scores]
        
        learning_curve = LearningCurve(train_scores, val_scores, train_sizes)
        print("Learning curve generated")
        
        return learning_curve
