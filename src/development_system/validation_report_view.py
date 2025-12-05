"""
Module: validation_report_view.py
Author: Antonio Ciociola

Classes:
    ValidationReportView: class used to display validation reports
"""
import json


class ValidationReportView:
    """
    Class used to handle the representation of the validation report
    """
    def __init__(self):
        """
        Constructor which initializes the report counter
        """
        self.report_counter = 0

    def showValidationReport(self, validation_report):
        """
        Method used to display the validation report, which is stored as a json file
        :param validation_report:
            ValidationReport object to be displayed
        """
        import os
        
        self.report_counter += 1
        
        validation_report_dict = validation_report.to_dict()
        
        # Create a formatted report
        validation_report_json = {
            "report_id": self.report_counter,
            "results": []
        }
        
        for i, (config, score) in enumerate(zip(
            validation_report_dict["param_combinations"],
            validation_report_dict["all_scores"]
        )):
            validation_report_json["results"].append({
                "configuration_id": i + 1,
                "configuration": config,
                "score": score
            })
        
        # Determine the correct path to data/reports
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, "data", "reports")
        os.makedirs(data_dir, exist_ok=True)
        filepath = os.path.join(data_dir, f"validation_report_{self.report_counter}.json")
        
        # Save the validation report
        with open(filepath, 'w', encoding='utf_8') as report_file:
            json.dump(validation_report_json, report_file, indent=2)
        
        print(f"Validation report saved to {filepath}")
