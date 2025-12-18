"""
Module: evaluation_json_io.py
Author: Francesco Barcherini

Classes:
    EvaluationJsonIO: class to manage communication with other modules
"""
import queue
import time
from datetime import datetime
import json
import jsonschema
import requests

from flask_restful import Resource, Api
from flask import Flask, request
from evaluation_system.label import Label

app = Flask(__name__)
api = Api(app)


class EvaluationJsonIO(Resource):
    """
    This class is responsible for managing everything that concerns the communication with the
    other systems. It's a Flask server which expose a resource to receive labels. (It's
    implemented as a singleton class)
    """

    _instance = None

    def __init__(self):
        """
        Constructor method used to initialize the class attributes, create a Queue object
        to store labels received from other systems
        """
        self._set_global_configuration()
        self._label_queue = queue.Queue()

        self._classifier_decision_path = "data/classifier_decision.json"
        self._classifier_decision_schema_path = "schemas/decision_schema.json"
        self._restart_config_path = "../development_system/configuration/restart_configuration.json"
        self._label_schema_path = "schemas/label_schema.json"

    def recv_label(self) -> Label:
        """
        This method is used to get a label previously saved in the queue
        :return:
            Label: label object previously saved in the queue
        """
        return self._label_queue.get(block=True)

    def send_timestamp(self, timestamp: time.time, phase: str): # For testing purposes
        """
        This method is used to send a timestamp to the service class
        :param timestamp:
            Actual timestamp
        :param phase:
            Type of message to be sent ("start", "end")
        """
        endpoint = ("http://" + self._service_class_ip + ":"
        + str(self._service_class_port)
        + "/service/log_timestamp")
        message = {'system': 'Evaluation System', 'phase' : phase, 'timestamp': datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')}
        requests.post(endpoint, json=message, timeout=None)

    @staticmethod
    def _log_error(error: str):
        """
        This private method is used to log an error into the log file
        :param
            error: error message to be logged
        """
        log_file = open("data/log/log.error", "a", encoding='utf_8')
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        log_file.write(timestamp + " - " + error + "\n")
        log_file.close()

    def send_restart_configuration(self):
        """
        This method is used to send the restart configuration to the service class
        """
        print("Sending restart configuration to Messaging System")
        endpoint = "http://" + self._msg_sys_ip + ':' + \
                   str(self._msg_sys_port) + "/service/messaging_system"
        restart_config = {"action": "restart"}
        try:
            requests.post(endpoint, json=restart_config, timeout=None)
        except requests.exceptions.RequestException as exc:
            print("Error sending restart configuration to Messaging System:", exc)
            self._log_error(str(exc))

    def get_evaluation_decision(self) -> str:
        """
        This method is used to obtain the decision of the human about the goodness
        of the classifier
        :return:
            str: decision about the goodness of the classifier
        """
        with open(self._classifier_decision_path, 'r', encoding='utf_8') as decision:
            json_content = json.load(decision)
        self._validate_json(json_content, self._classifier_decision_schema_path)
        return json_content['decision']

    @staticmethod
    def _validate_json(json_content, json_schema_path):
        """
        Utility function to validate a json
        :param
            json_content: content to be validated
        :param
            json_schema_path: path to the json schema
        """
        with open(json_schema_path, 'r', encoding='utf_8') as schema:
            json_schema = json.load(schema)
        try:
            jsonschema.validate(json_content, json_schema)
        except jsonschema.exceptions.ValidationError as e:
            print("JSON Validation Error:", e)
            EvaluationJsonIO._log_error(str(e))

    def _set_global_configuration(self):
        """
        This private method is used to set the parameters related to
        ips and ports of the other systems
        """
        with open("../global_configuration.json", 'r', encoding='utf_8') as configuration:
            json_content = json.load(configuration)
        self._validate_json(json_content, "../global_configuration_schema.json")
        self._service_class_ip = json_content["Service Class"]["ip"]
        self._service_class_port = json_content["Service Class"]["port"]
        self._msg_sys_ip = json_content["Messaging System"]["ip"]
        self._msg_sys_port = json_content["Messaging System"]["port"]

    def _put_label_into_queue(self, label):
        """
        This private method is used to insert a label into the queue
        :param
            label: Label object to be inserted
        """
        self._label_queue.put(label)

    @staticmethod
    def listener(ip_address: str, port: int):
        """
        This method is called in the orchestrator to start the Flask server
        :param
            ip: of the Flask server
        :param
            port: of the Flask server
        """
        app.run(host=ip_address, port=port, debug=False, threaded=True)

    def post(self):
        """
        This method is used to handle post requests to the Flask server
        :return:
            The message to be sent as reply
        """
        json_content = request.get_json()
        # validation of the content received
        self._validate_json(json_content, self._label_schema_path)
        label = Label(json_content['uuid'], json_content['power_level'], json_content['expert'])
        # add the label received in the queue
        self._get_instance()._put_label_into_queue(label)
        return 'OK', 201
    
    @staticmethod
    def _get_instance():
        """
        This static method is used to get the singleton instance of the class
        :return:
            EvaluationJsonIO: instance of the class
        """
        if EvaluationJsonIO._instance is None:
            EvaluationJsonIO._instance = EvaluationJsonIO()
        return EvaluationJsonIO._instance


api.add_resource(EvaluationJsonIO, '/EvaluationSystem')
