"""
Module: testing_report_view.py
Author: Antonio Ciociola

Classes:
    TestingReportView: class used to display testing reports
"""
import json


class TestingReportView:
    """
    Class used to handle the representation of the testing report
    """
    def __init__(self):
        """
        Constructor which initializes the report counter
        """
        self.report_counter = 0

    def showTestReport(self, testing_report):
        """
        Method used to display the testing report, which is stored as a json file
        :param testing_report:
            TestingReport object to be displayed
        """
        import os
        
        self.report_counter += 1
        
        testing_report_dict = testing_report.to_dict()
        
        testing_report_json = {
            "report_id": self.report_counter,
            "accuracy": testing_report_dict["accuracy"],
            "precision": testing_report_dict["precision"],
            "recall": testing_report_dict["recall"],
            "f1_score": testing_report_dict["f1_score"],
            "confusion_matrix": testing_report_dict["confusion_matrix"]
        }
        
        # Determine the correct path to data/reports
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(current_dir, "data", "reports")
        os.makedirs(data_dir, exist_ok=True)
        filepath = os.path.join(data_dir, f"testing_report_{self.report_counter}.json")
        
        # Save the testing report
        with open(filepath, 'w', encoding='utf_8') as report_file:
            json.dump(testing_report_json, report_file, indent=2)
        
        print(f"Testing report saved to {filepath}")
