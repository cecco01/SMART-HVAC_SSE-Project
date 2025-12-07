"""
Module: validation_report_view.py
Author: Antonio Ciociola

Classes:
    ValidationReportView: class used to display validation reports with top 5 models
"""
import json

import logging
import utility.colored_logging


class ValidationReportView:
    """
    Class used to handle the representation of the validation report
    Shows top 5 models with their metrics
    """
    def __init__(self):
        """
        Constructor which initializes the report counter
        """
        self.report_counter = 0

    def showValidationReport(self, validation_report):
        """
        Method used to display the validation report showing top 5 models
        Each model shows: training error, validation error, error difference, and hyperparameters
        :param validation_report:
            ValidationReport object to be displayed
        """
        import os
        
        self.report_counter += 1
        
        best_classifiers = validation_report.best_classifiers
        overfitting_tolerance = validation_report.overfitting_tolerance
        
        # Create a formatted report
        validation_report_json = {
            "report_id": self.report_counter,
            "overfitting_tolerance": overfitting_tolerance,
            "top_5_models": []
        }
        
        for i, classifier in enumerate(best_classifiers):
            error_diff = abs(classifier.validation_error - classifier.training_error)
            validation_report_json["top_5_models"].append({
                "rank": i + 1,
                "num_layers": classifier.num_layers,
                "num_neurons": classifier.num_neurons,
                "training_error": round(classifier.training_error, 6),
                "validation_error": round(classifier.validation_error, 6),
                "error_difference": round(error_diff, 6)
                # Note: classifier model object is not serialized to JSON
            })
        
        # Determine the correct path to data/reports
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, "data", "reports")
        os.makedirs(data_dir, exist_ok=True)
        filepath = os.path.join(data_dir, f"validation_report_{self.report_counter}.json")
        
        # Save the validation report
        with open(filepath, 'w', encoding='utf_8') as report_file:
            json.dump(validation_report_json, report_file, indent=2)
        
        logging.debug(f"\n{'='*80}")
        logging.debug(f"VALIDATION REPORT - Top 5 Models")
        logging.debug(f"Overfitting Tolerance: {overfitting_tolerance:.6f}")
        logging.debug(f"{'='*80}")
        
        for i, classifier in enumerate(best_classifiers):
            error_diff = abs(classifier.validation_error - classifier.training_error)
            logging.debug(f"\nRank {i + 1}:")
            logging.debug(f"  Architecture: {classifier.num_layers} layers x {classifier.num_neurons} neurons")
            logging.debug(f"  Training Error (Cross-Entropy):   {classifier.training_error:.6f}")
            logging.debug(f"  Validation Error (Cross-Entropy): {classifier.validation_error:.6f}")
            logging.debug(f"  Error Difference (|Val - Train|): {error_diff:.6f}")
        
        logging.debug(f"\n{'='*80}")
        logging.debug(f"Validation report saved to {filepath}")
        logging.debug(f"{'='*80}\n")
