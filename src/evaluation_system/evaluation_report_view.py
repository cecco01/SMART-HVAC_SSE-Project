"""
Module: evaluation_report_view.py
Author: Francesco Barcherini

Classes:
    EvaluationReportView: Class used to display evaluation report
"""
import json

from evaluation_system.evaluation_report import EvaluationReportModel


class EvaluationReportView:
    """
    Class used to handle the representation of the evaluation report
    """
    def __init__(self, evaluation_report_model: EvaluationReportModel):
        """
        Constructor which initialize the reference to the evaluation report model
        :param
            evaluation_report_model: reference to the evaluation report model
        """
        self.evaluation_report_model = evaluation_report_model

    def show_report(self):
        """
        Method used to display the evaluation report
        """
        total_errors = self.evaluation_report_model.get_total_errors()
        consecutive_errors = self.evaluation_report_model.get_consecutive_errors()
        max_errors = self.evaluation_report_model.get_max_errors()
        max_consecutive_errors = self.evaluation_report_model.get_max_consecutive_errors()
        report_counter = self.evaluation_report_model.get_report_counter()
        labels = self.evaluation_report_model.get_labels()

        # generate an object with structure:
        # {
        #   "table": [
        #       {
        #           "uuid": <uuid>,
        #           "expert_label": <expert_label>,
        #           "classifier_label": <classifier_label>
        #           "result": <correct=True/incorrect=False>
        #       }],
        #   "total_errors": <total_errors>,
        #   "consecutive_errors": <consecutive_errors>,
        #   "max_errors": <max_errors>,
        #   "max_consecutive_errors": <max_consecutive_errors>
        #   "threshold_errors_ok": <True/False>,
        #   "threshold_consecutive_errors_ok": <True/False>
        # }

        eval_report = {
            "table": list(),
            "total_errors": total_errors,
            "consecutive_errors": consecutive_errors,
            "max_errors": max_errors,
            "max_consecutive_errors": max_consecutive_errors,
            "threshold_errors_ok": total_errors <= max_errors,
            "threshold_consecutive_errors_ok": consecutive_errors <= max_consecutive_errors
        }

        for (classifier_label, expert_label) in labels:
            eval_report["table"].append({
                "uuid": classifier_label.get_uuid(),
                "expert_label": expert_label.get_power_level(),
                "classifier_label": classifier_label.get_power_level(),
                "result": classifier_label.get_power_level() == expert_label.get_power_level()
            })

        # save the evaluation report
        with open("data/reports/report" + str(report_counter) + ".json",
                  'w', encoding='utf_8') as report_file:
            json.dump(eval_report, report_file, indent=4)
