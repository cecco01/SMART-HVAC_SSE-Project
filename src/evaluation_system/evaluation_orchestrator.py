"""
Module: evaluation_orchestrator.py
Author: Francesco Barcherini

Classes:
    EvaluationOrchestrator: main class that represents the main logic of
    the evaluation system
"""
import json
import random
import time
from threading import Thread

from evaluation_system.configuration_parameters import ConfigurationParameters
from evaluation_system.evaluation_json_io import EvaluationJsonIO
from evaluation_system.evaluation_report_model import EvaluationReportModel
from evaluation_system.evaluation_report_view import EvaluationReportView
from evaluation_system.label_storage_controller import LabelsBufferController


class EvaluationOrchestrator:
    """
    This class represents the main logic of the evaluation system, it simulates
    everything related to the BPMN process EVALUATE CLASSIFIER PERFORMANCE
    """

    def __init__(self):
        """
        This is the constructor of the evaluation orchestrator, it initializes the
        configuration parameters, the class attributes and creates the table of the db
        """
        # Initialize configuration parameter
        self._eval_config = ConfigurationParameters()
        self._eval_config.load_parameters()
        # get reference to other classes
        self._eval_sys_io = EvaluationJsonIO._get_instance()
        self._label_storage_controller = LabelsBufferController("label.db")
        self._service_flag = self._eval_config.SERVICE_FLAG
        self._num_labels_classifier = 0
        self._num_labels_expert = 0
        self._eval_report_view = None
        self._eval_report_model = EvaluationReportModel()

    def evaluate_classifier(self):
        """
        This method represents the behavior of the evaluation system, waits for labels from
        other system and when we have a sufficient number of labels, it generates the
        evaluation report. Subsequently, the human evaluates the report and, depending
        on the decision, it sends the restart to the service class
        :return:
        """
        # starting the flask server as a thread
        listener = Thread(target=self._eval_sys_io.listener,
                          args=(self._eval_config.EVALUATION_IP,
                                self._eval_config.EVALUATION_PORT),
                          daemon=True)
        listener.start()
        print("Evaluation system started")
        print(f"Service flag: {self._service_flag}")

        stop_and_go = None
        # if the service flag is false, retrieve the stop and go status from file
        if not self._service_flag:
            with open("data/stop&go.json", 'r', encoding='utf_8') as stop_and_go_file:
                stop_and_go = json.load(stop_and_go_file)

        while True:
            if self._service_flag or stop_and_go["step"] == "before_evaluation":
                self._num_labels_classifier = 0
                self._num_labels_expert = 0
                while True:
                    # wait until we have a sufficient number of labels
                    label = self._eval_sys_io.recv_label()
                    if self._service_flag:
                        self._eval_sys_io.send_timestamp(time.time(), "start recv_label")
                    # store the received label in a db
                    self._label_storage_controller.store_label(label)
                    print("label stored: " + str(label.to_dict()))
                    # increments the received label counter (depending on the label_type)
                    self._inc_num_labels(label)
                    # if the number of label if sufficient let's generate the evaluation report
                    if self._label_storage_controller.labels_sufficient():
                        print("sufficient labels")
                        break
                    else:
                        print(f"{self._label_storage_controller._get_num_labels()} labels stored, waiting for more...")
                    if self._service_flag:
                        self._eval_sys_io.send_timestamp(time.time(), "end no_sufficient_labels")

                # get all the labels previously stored
                labels = self._label_storage_controller.get_stored_labels()

                # generate the evaluation report
                self._eval_report_model.create_report(labels)

                # remove stored labels
                self._label_storage_controller.delete_labels()
                print("labels removed")

                # show the evaluation report to the human
                self._eval_report_view = EvaluationReportView(self._eval_report_model)
                self._eval_report_view.show_report()

                if not self._service_flag:
                    return

            if self._service_flag:
                good = bool(random.random() <= 0.2)
                if good:  # 20%
                    # classifier is good (both thresholds are satisfied)
                    print("Good classifier")
                    self._eval_sys_io.send_timestamp(time.time(), "end good")
                else:  # 80%
                    # classifier is not good (one of the two threshold is not satisfied)
                    print("Bad classifier")
                    self._eval_sys_io.send_timestamp(time.time(), "end bad")
                    self._eval_sys_io.send_restart_configuration()
                    print("restart configuration sent")
            elif stop_and_go["step"] == "classifier_evaluated":
                # human task: evaluate classifier
                decision = self._eval_sys_io.get_evaluation_decision()
                if decision == "bad":
                    # the human decided the classifier is bad
                    print("Bad classifier")
                    # let the system wait for new labels when it restarts
                    stop_and_go["step"] = "before_evaluation"
                    with open("data/stop&go.json", 'w', encoding='utf_8') as stop_and_go_file:
                        json.dump({"step": "before_evaluation"}, stop_and_go_file)
                    self._eval_sys_io.send_restart_configuration()
                    print("restart configuration sent")
                elif decision == "good":
                    # the human decided the classifier is good
                    print("Good classifier")
                    # let the system wait for new labels when it restarts
                    stop_and_go["step"] = "before_evaluation"
                    with open("data/stop&go.json", 'w', encoding='utf_8') as stop_and_go_file:
                        json.dump({"step": "before_evaluation"}, stop_and_go_file)

    # function to increase the label counter (depending on the label_type)
    def _inc_num_labels(self, label):
        if label.get_expert() is False:
            self._num_labels_classifier = self._num_labels_classifier + 1
        else:
            self._num_labels_expert = self._num_labels_expert + 1


if __name__ == "__main__":
    evaluation_orchestrator = EvaluationOrchestrator()
    evaluation_orchestrator.evaluate_classifier()
