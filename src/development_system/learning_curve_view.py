"""
Module: learning_curve_view.py
Author: Antonio Ciociola

Classes:
    LearningCurveView: class used to display learning curves
"""
import json
import matplotlib.pyplot as plt
import numpy as np

import logging
import utility.colored_logging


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
        Method used to display the learning curve
        :param learning_curve:
            Array of tuples (iteration, cross_entropy_loss) representing the learning curve
        """
        import os
        
        self.curve_counter += 1
        
        # Learning curve is an array of the losses
        # Extract iterations and loss values
        loss_values = [loss for loss in learning_curve]
        iterations = list(range(1, len(loss_values) + 1))

        learning_curve_json = {
            "iterations": iterations,
            "cross_entropy_loss": loss_values
        }
        
        # Determine the correct path to data/reports
        # Try to find the development_system directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, "data", "reports")
        
        # Create directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)
        
        # Save JSON
        json_filepath = os.path.join(data_dir, f"learning_curve_{self.curve_counter}.json")
        with open(json_filepath, 'w', encoding='utf_8') as curve_file:
            json.dump(learning_curve_json, curve_file, indent=2)
        
        # Save PNG plot
        png_filepath = os.path.join(data_dir, f"learning_curve_{self.curve_counter}.png")
        
        # Create the plot
        plt.figure(figsize=(10, 6))
        
        plt.plot(iterations, loss_values, '-', label='Cross-Entropy Loss', color='red', linewidth=2, markersize=6)
        plt.gca().xaxis.set_major_locator(plt.MaxNLocator(integer=True))
        
        plt.xlabel('Iterations', fontsize=12)
        plt.ylabel('Cross-Entropy Loss', fontsize=12)
        plt.title(f'Learning Curve #{self.curve_counter}', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save the figure
        plt.savefig(png_filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        logging.debug(f"Learning curve saved to {json_filepath}")
        logging.debug(f"Learning curve plot saved to {png_filepath}")