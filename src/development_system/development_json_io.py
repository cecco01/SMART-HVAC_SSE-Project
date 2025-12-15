"""
Module: development_json_io.py
Author: Antonio Ciociola

Classes:
    DevelopmentJsonIO: class to manage communication with other modules
"""
import base64
from io import BytesIO
import queue
import json
import joblib
import jsonschema
import requests
import time
from datetime import datetime

import logging
import utility.colored_logging


from flask_restful import Resource, Api
from flask import Flask, request
from development_system._learning_sets import LearningSets

app = Flask(__name__)
api = Api(app)


class DevelopmentJsonIO(Resource):
    """
    This class is responsible for managing everything that concerns the communication with the
    other systems. It's a Flask server which expose a resource to receive learning samples.
    (It's implemented as a singleton class)
    """
    instance = None

    def __init__(self):
        """
        Constructor method used to initialize the class attributes, create a Queue object
        to store learning samples received from other systems
        """
        self._set_global_configuration()
        self._learning_sample_queue = queue.Queue()

        self._config_path = "configuration/dev_config_params.json"
        self._config_schema_path = "schemas/dev_config_schema.json"
        self._global_config_path = "../global_configuration.json"
        self._global_config_schema = "../global_configuration_schema.json"
        self._classifier_decision_path = "data/classifier_decision.json"
        self._learning_set_schema_path = "schemas/learning_set_schema.json"
        self._learning_sets_schema_path = "schemas/learning_sets_schema.json"
        self._num_iterations_path = "data/num_iterations.json"
        self._num_iterations_schema_path = "schemas/num_iterations_schema.json"
        self._learning_curve_decision_path = "data/learning_curve_decision.json"
        self._validation_decision_path = "data/validation_decision.json"
        self._validation_decision_schema_path = "schemas/validation_decision_schema.json"
        self._test_decision_path = "data/test_decision.json"
        self._decision_schema_path = "schemas/decision_schema.json"
        self._parameters_path = "data/parameters.json"
        self._parameters_schema_path = "schemas/parameters_schema.json"

    @staticmethod
    def get_instance():
        """
        This method is responsible for getting the singleton instance of the DevelopmentJsonIO class
        :return:
            DevelopmentJsonIO.instance
        """
        if DevelopmentJsonIO.instance is None:
            DevelopmentJsonIO.instance = DevelopmentJsonIO()

        return DevelopmentJsonIO.instance

    def _recv_learning_sets(self):
        """
        This method is used to get a complete learning sets object from the queue
        :return:
            LearningSets: complete learning sets object with train/val/test data
        """
        return self._learning_sample_queue.get(block=True)

    def recv_config_params(self):
        """
        This method is used to simulate the reception of the configuration parameters.
        It reads from the configuration file the values
        :return:
            A tuple composed of: the parameters to initialize the parameters of the
            development system, the parameters used to initialize ips and
            ports of the other system
        """
        with open(self._config_path, 'r', encoding='utf_8') as config_params:
            json_content = json.load(config_params)
        self._validate_json(json_content, self._config_schema_path)
        with open(self._global_config_path, 'r', encoding='utf_8') as global_config_params:
            global_json_content = json.load(global_config_params)
        self._validate_json(global_json_content, self._global_config_schema)
        return json_content, global_json_content

    def get_num_iterations(self):
        """
        This method is used to get the number of iterations for training
        from JSON file
        :return:
            int: number of iterations
        """
        with open(self._num_iterations_path, 'r', encoding='utf_8') as num_iter_file:
            json_content = json.load(num_iter_file)
        self._validate_json(json_content, self._num_iterations_schema_path)
        return json_content['num_iterations']
    
    def getParameters(self):
        """
        This method is used to get the parameters for grid search
        from JSON file
        :return:
            dict: parameters including grid_search configuration
        """
        with open(self._parameters_path, 'r', encoding='utf_8') as params_file:
            json_content = json.load(params_file)
        self._validate_json(json_content, self._parameters_schema_path)
        return json_content

    def decision_learning_curve(self):
        """
        This method is used to obtain the decision of the ML engineer about
        satisfaction with the learning curve from JSON file
        :return:
            bool: True if satisfied with learning curve, False otherwise
        """
        with open(self._learning_curve_decision_path, 'r', encoding='utf_8') as decision_file:
            json_content = json.load(decision_file)
        self._validate_json(json_content, self._decision_schema_path)
        return json_content['decision'] == 'yes'

    def decision_validation(self):
        """
        This method is used to obtain the decision of the ML engineer about
        validation results from JSON file.
        The decision can be to accept one of the top 5 models or reject all.
        :return:
            Tuple (action, selected_model) where:
            - action: 'accept' or 'reject'
            - selected_model: 1-5 if action is 'accept', None if 'reject'
        """
        with open(self._validation_decision_path, 'r', encoding='utf_8') as decision_file:
            json_content = json.load(decision_file)
        self._validate_json(json_content, self._validation_decision_schema_path)
        
        action = json_content['action']
        selected_model = json_content.get('selected_model', None)
        
        return action, selected_model

    def decision_test(self):
        """
        This method is used to obtain the decision of the ML engineer about
        accepting the final classifier from JSON file
        :return:
            bool: True if classifier is accepted, False otherwise
        """
        with open(self._test_decision_path, 'r', encoding='utf_8') as decision_file:
            json_content = json.load(decision_file)
        self._validate_json(json_content, self._decision_schema_path)
        return json_content['decision'] == 'yes'

    def _validate_json(self, json_content, json_schema_path):
        """
        Utility function to validate a json
        :param json_content:
            content to be validated
        :param json_schema_path:
            path to the json schema
        """
        with open(json_schema_path, 'r', encoding='utf_8') as schema:
            json_schema = json.load(schema)
        jsonschema.validate(json_content, json_schema)

    def getLearningSets(self):
        """
        Get learning sets from the queue or generate synthetic data if queue is empty
        :return:
            LearningSets object with train/validation/test data
        """
        # Try to get complete learning sets from queue
        learning_sets = self._recv_learning_sets()
        
        return learning_sets

    def sendClassifier(self, classifier):
        """
        Send the trained classifier to the production system
        :param classifier:
            The classifier to be sent
        """
        endpoint = (f"http://{self._production_sys_ip}:"
                   f"{self._production_sys_port}/production/classifier")
        
        buffer = BytesIO()
        joblib.dump(classifier, buffer)

        # Encode as Base64
        model_bytes = buffer.getvalue()
        model_base64 = base64.b64encode(model_bytes).decode("utf-8")



        message = {
            'classifier': model_base64,
            'action': 'deploy'
        }

        try:
            response = requests.post(endpoint, json=message)
            print(f"Classifier sent to production system: {response.status_code}")
        except Exception as e:
            print(f"Error sending classifier: {e}")
    
    def send_timestamp(self, phase): # For testing purposes
        """
        This method is used to send a timestamp to the service class
        :param timestamp:
            Actual timestamp
        :param phase:
            Type of message to be sent ("start", "end")
        """
        timestamp = time.time()
        # Convert timestamp into ISO string format
        timestamp = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%dT%H:%M:%S.%f')
            
        endpoint = ("http://" + self._service_class_ip + ":"
        + str(self._service_class_port)
        + "/service/log_timestamp")
        message = {'system': 'Development System', 'phase' : phase, 'timestamp': str(timestamp)}
        try:
            requests.post(endpoint, json=message, timeout=1)
        except Exception as e:
            ...

    def send_restart_configuration(self):
        """
        This method is used to send the restart configuration to the service class
        """
        print("Sending restart configuration to Messaging System")
        endpoint = "http://" + self._msg_sys_ip + ':' + \
                   str(self._msg_sys_port) + "/MessagingSystem"
        restart_config = {"action": "restart"}
        result = requests.post(endpoint, json=restart_config, headers={"Content-Type": "application/json"}, timeout=None)


    def _set_global_configuration(self):
        """
        This private method is used to set the parameters related to
        ips and ports of the other systems
        """
        with open("../global_configuration.json", 'r', encoding='utf_8') as configuration:
            json_content = json.load(configuration)
        self._validate_json(json_content, "../global_configuration_schema.json")
        self._production_sys_ip = json_content["Production System"]["ip"]
        self._production_sys_port = json_content["Production System"]["port"]
        self._service_class_ip = json_content["Service Class"]["ip"]
        self._service_class_port = json_content["Service Class"]["port"]
        self._msg_sys_ip = json_content["Messaging System"]["ip"]
        self._msg_sys_port = json_content["Messaging System"]["port"]

    def _put_learning_sets_into_queue(self, learning_sets):
        """
        This private method is used to insert complete learning sets into the queue
        :param learning_sets:
            LearningSets object to be inserted
        """
        self._learning_sample_queue.put(learning_sets)

    def listener(self, ip_address, port):
        """
        Start the Flask server to listen for incoming learning samples
        :param ip_address:
            IP address to bind the server to
        :param port:
            Port number to listen on
        """
        app.run(host=ip_address, port=port, debug=False)

    def post(self):
        """
        This method is used to handle post requests to the Flask server
        Receives complete learning sets with training/validation/test data
        :return:
            The message to be sent as reply
        """
        json_content = request.get_json()
        # validation of the content received
        self._validate_json(json_content, self._learning_sets_schema_path)
        
        # Create numpy arrays from the received data
        import numpy as np
        training_set = {
            'features': np.array(json_content['training_set']['features']),
            'labels': np.array(json_content['training_set']['labels'])
        }
        validation_set = {
            'features': np.array(json_content['validation_set']['features']),
            'labels': np.array(json_content['validation_set']['labels'])
        }
        test_set = {
            'features': np.array(json_content['test_set']['features']),
            'labels': np.array(json_content['test_set']['labels'])
        }
        
        # Create LearningSets object
        learning_sets = LearningSets(training_set, validation_set, test_set)
        
        # add the learning sets to the queue
        DevelopmentJsonIO.get_instance()._put_learning_sets_into_queue(learning_sets)
        return 'OK', 201


api.add_resource(DevelopmentJsonIO, '/DevelopmentSystem')

