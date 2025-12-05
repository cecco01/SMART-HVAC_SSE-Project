"""
Module: development_json_io.py
Author: Antonio Ciociola

Classes:
    DevelopmentJsonIO: class to manage communication with other modules
"""
import queue
import json
import jsonschema
import requests

from flask_restful import Resource, Api
from flask import Flask, request
from development_system.learning_set_sample import LearningSetSample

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

    def recv_learning_sample(self):
        """
        This method is used to get a learning sample previously saved in the queue
        :return:
            LearningSetSample: learning sample object previously saved in the queue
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
        In a real implementation, this would come from user input or configuration
        :return:
            int: number of iterations
        """
        # Simulated number of iterations
        import random
        return random.randint(50, 200)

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
        self._msg_sys_ip = json_content["Messaging System"]["ip"]
        self._msg_sys_port = json_content["Messaging System"]["port"]

    def _put_learning_sample_into_queue(self, learning_sample):
        """
        This private method is used to insert a learning sample into the queue
        :param learning_sample:
            LearningSetSample object to be inserted
        """
        self._learning_sample_queue.put(learning_sample)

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
        Receives learning samples with features and labels
        :return:
            The message to be sent as reply
        """
        json_content = request.get_json()
        # validation of the content received
        self._validate_json(json_content, self._learning_set_schema_path)
        
        # Create a LearningSetSample object from the received data
        learning_sample = LearningSetSample(
            json_content['uuid'],
            json_content['features'],
            json_content['label']
        )
        
        # add the learning sample received in the queue
        DevelopmentJsonIO.get_instance()._put_learning_sample_into_queue(learning_sample)
        return 'OK', 201


api.add_resource(DevelopmentJsonIO, '/DevelopmentSystem')

