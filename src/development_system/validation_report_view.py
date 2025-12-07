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
        
        top_models = validation_report.get_top_models()
        
        # Create a formatted report
        validation_report_json = {
            "report_id": self.report_counter,
            "top_5_models": []
        }
        
        for i, model in enumerate(top_models):
            validation_report_json["top_5_models"].append({
                "rank": i + 1,
                "num_layers": model['num_layers'],
                "num_neurons": model['num_neurons'],
                "training_error": round(model['train_error'], 6),
                "validation_error": round(model['val_error'], 6),
                "error_difference": round(model['error_diff'], 6),
                "validation_accuracy": round(model['accuracy'], 4)
                # Note: classifier object is not serialized to JSON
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
        logging.debug(f"{'='*80}")
        
        for i, model in enumerate(top_models):
            logging.debug(f"\nRank {i + 1}:")
            logging.debug(f"  Architecture: {model['num_layers']} layers x {model['num_neurons']} neurons")
            logging.debug(f"  Training Error (Cross-Entropy):   {model['train_error']:.6f}")
            logging.debug(f"  Validation Error (Cross-Entropy): {model['val_error']:.6f}")
            logging.debug(f"  Error Difference (|Val - Train|): {model['error_diff']:.6f}")
            logging.debug(f"  Validation Accuracy:               {model['accuracy']:.4f}")
        
        logging.debug(f"\n{'='*80}")
        logging.debug(f"Validation report saved to {filepath}")
        logging.debug(f"{'='*80}\n")
