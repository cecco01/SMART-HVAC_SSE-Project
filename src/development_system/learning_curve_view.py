"""
Module: learning_curve_view.py
Author: Antonio Ciociola

Classes:
    LearningCurveView: class used to display learning curves
"""
import json


class LearningCurveView:
    """
    Class used to handle the representation of the learning curve
    """
    def __init__(self):
        """
        Constructor which initializes the curve counter
        """
        self.curve_counter = 0

    def showLearningCurve(self, learning_curve):
        """
        Method used to display the learning curve, which is stored as a json file
        :param learning_curve:
            LearningCurve object to be displayed
        """
        self.curve_counter += 1
        
        learning_curve_dict = learning_curve.to_dict()
        
        learning_curve_json = {
            "train_sizes": learning_curve_dict["train_sizes"],
            "train_scores": learning_curve_dict["train_scores"],
            "val_scores": learning_curve_dict["val_scores"]
        }
        
        # Save the learning curve
        with open(f"data/reports/learning_curve_{self.curve_counter}.json",
                  'w', encoding='utf_8') as curve_file:
            json.dump(learning_curve_json, curve_file, indent=2)
        
        print(f"Learning curve saved to data/reports/learning_curve_{self.curve_counter}.json")
