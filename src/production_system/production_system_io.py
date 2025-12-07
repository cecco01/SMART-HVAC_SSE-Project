"""
Module: production_system_io.py

This module contains the ProductionSystemIO class,
which manages I/O functions for the Production System.

Classes:
- ProductionSystemIO: Class for handling I/O functions of the Production System.
"""

import json
import queue
import jsonschema
import requests
import sys
import os
import base64
from flask import Flask, request
from flask_restful import Resource, Api

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class PreparedSession:
    def __init__(self, UUID, meanGenPower, solarShare, dT_target, dT_out, 
                 n_target_temp_changes, timeOfDay, daySeason, label=None):
        self.UUID = UUID
        self.meanGenPower = meanGenPower
        self.solarShare = solarShare
        self.dT_target = dT_target
        self.dT_out = dT_out
        self.n_target_temp_changes = n_target_temp_changes
        self.timeOfDay = timeOfDay
        self.daySeason = daySeason
        self.label = label

class Label:
    def __init__(self, uuid, power_level, expert):
        self._uuid = uuid
        self._power_level = power_level
        self._expert = expert
    
    def get_uuid(self):
        return self._uuid
    
    def get_power_level(self):
        return self._power_level
    
    def get_expert(self):
        return self._expert

# Variables to manage the Flask server
app = Flask(__name__)
api = Api(app)


class ProductionSystemIO:
    """
    Class to manage I/O functions for the Production System.

    This class handles receiving messages from other systems, sending labels to the Evaluation System
    and Client, and managing the Flask server for Production System I/O.

    Attributes:
    - _instance (ProductionSystemIO): Singleton instance of the ProductionSystemIO class.
    """

    _instance = None

    @staticmethod
    def get_instance():
        """
        Get the singleton instance of the ProductionSystemIO class.

        Returns:
        ProductionSystemIO: The singleton instance of the ProductionSystemIO class.
        """
        if ProductionSystemIO._instance is None:
            ProductionSystemIO._instance = ProductionSystemIO()
        return ProductionSystemIO._instance

    def __init__(self):
        """
        Constructor function for the ProductionSystemIO class.

        This function initializes the queue, file paths, and global configurations.
        """
        self._queue = queue.Queue()
        self._prepared_session_schema_path = "schemas/prepared_session_schema.json"
        self._config_schema_path = "schemas/config_schema.json"
        self._config_path = "configuration/config_params.json"
        self._set_global_configuration()

    def listener(self):
        """
        Start the Flask server for receiving messages.

        This function starts the Flask server to listen for incoming messages.
        """
        app.run(host=self._prod_sys_ip, port=self._prod_sys_port, debug=False, threaded=True)

    @staticmethod
    def _receive_prepared_session(prepared_session_json):
        """
        Convert a JSON representation of a Prepared Session to a PreparedSession object.

        Parameters:
        - prepared_session_json (dict): JSON representation of a Prepared Session.

        Returns:
        PreparedSession: A PreparedSession object.
        """
        return PreparedSession(
            UUID=prepared_session_json['UUID'],
            meanGenPower=prepared_session_json['meanGenPower'],
            solarShare=prepared_session_json['solarShare'],
            dT_target=prepared_session_json['dT_target'],
            dT_out=prepared_session_json['dT_out'],
            n_target_temp_changes=prepared_session_json['n_target_temp_changes'],
            timeOfDay=prepared_session_json['timeOfDay'],
            daySeason=prepared_session_json['daySeason']
            )

    def receive(self):
        """
        Receive messages and distinguish between deploy and classification signals.

        Returns:
        tuple: A tuple containing the signal type ("deploy" or "classify") and the corresponding data.
        """
        message = self.get_instance()._queue.get(block=True)
        
        if isinstance(message, tuple):
            msg_type, data = message
            if msg_type == "deploy":
                return "deploy", data
            elif msg_type == "classify":
                return "classify", self._receive_prepared_session(data)
        
        return None, None

    def send_label_to_eval_sys(self, label: Label):
        """
        Send a label to the Evaluation System.

        Parameters:
        - label (Label): The Label object to be sent.
        """
        try:
            endpoint = f"http://{self._ev_sys_ip}:{self._ev_sys_port}/EvaluationSystem"
            message = {
                'uuid': label.get_uuid(),
                'power_level': label.get_power_level(),
                'expert': label.get_expert(),
                'sender': 'classifier'
            }
            response = requests.post(endpoint, json=message, timeout=10)
            print(f"Label sent to Evaluation System: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Error sending label to Evaluation System: {e}")

    def send_label_to_client(self, label: Label):
        """
        Send a label to the Client.

        Parameters:
        - label (Label): The Label object to be sent.
        """
        try:
            endpoint = f"http://{self._service_class_ip}:{self._service_class_port}/service/client"
            message = {
                'uuid': label.get_uuid(),
                'power_level': label.get_power_level(),
                'expert': label.get_expert(),
                'sender': 'classifier'
            }
            response = requests.post(endpoint, json=message, timeout=10)
            print(f"Label sent to Client: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Error sending label to Client: {e}")

    def send_timestamp(self, timestamp, phase):
        """
        Send a timestamp to the Service Class.

        Parameters:
        - timestamp (float): The timestamp to be sent.
        - phase (str): The phase of the production system ('start' or 'end').
        """
        try:
            endpoint = f"http://{self._service_class_ip}:{self._service_class_port}/service/log_timestamp"
            message = {
                'system': 'Production System',
                'phase': phase,
                'timestamp': timestamp
            }
            requests.post(endpoint, json=message, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"Error sending timestamp: {e}")

    def send_start_prod_configuration(self):
        """
        Send the 'start production' signal to the Messaging System.
        """
        try:
            endpoint = f"http://{self._msg_sys_ip}:{self._msg_sys_port}/service/messaging_system"
            start_config = {'action': 'start production'}
            response = requests.post(endpoint, json=start_config, timeout=10)
            print(f"Start production signal sent: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Error sending start production signal: {e}")

    def get_initial_configuration(self):
        """
        Get the initial configuration from the config file.

        Returns:
        dict: Configuration parameters retrieved from the production system.
        """
        with open(self._config_path, 'r', encoding='utf-8') as configuration:
            json_content = json.load(configuration)
        self._validate_json(json_content, self._config_schema_path)
        return json_content

    def _set_global_configuration(self):
        """
        Set global configuration parameters from the 'global_configuration.json' file.
        """
        # Try local configuration first, then fall back to global
        global_path = "../global_configuration_local.json"
        if not os.path.exists(global_path):
            global_path = "../global_configuration.json"
        
        with open(global_path, 'r', encoding='utf-8') as configuration:
            json_content = json.load(configuration)
        self._validate_json(json_content, "../global_configuration_schema.json")
        
        self._service_class_ip = json_content["Service Class"]["ip"]
        self._service_class_port = json_content["Service Class"]["port"]
        self._msg_sys_ip = json_content["Messaging System"]["ip"]
        self._msg_sys_port = json_content["Messaging System"]["port"]
        self._prod_sys_ip = json_content["Production System"]["ip"]
        self._prod_sys_port = json_content["Production System"]["port"]
        self._ev_sys_ip = json_content["Evaluation System"]["ip"]
        self._ev_sys_port = json_content["Evaluation System"]["port"]

    @staticmethod
    def _validate_json(json_content, json_schema_path):
        """
        Validate a JSON file against its schema.

        Parameters:
        - json_content (dict): The JSON content to be validated.
        - json_schema_path (str): The path to the JSON schema file.
        
        Raises:
        - jsonschema.exceptions.ValidationError: If validation fails.
        """
        with open(json_schema_path, 'r', encoding='utf-8') as schema:
            json_schema = json.load(schema)
        jsonschema.validate(json_content, json_schema)

    @app.route('/production/features', methods=['POST'])
    def post_prepared_session():
        """
        Post function to handle prepared session messages.

        This function handles prepared sessions received by the Flask server.
        """
        try:
            io_instance = ProductionSystemIO.get_instance()
            
            # Expect JSON message with prepared session
            message = request.get_json()
            
            if message.get('content') == "prepared_session":
                io_instance._validate_json(message, io_instance._prepared_session_schema_path)
                io_instance._queue.put(('classify', message))
                return {'answer': 'ok'}, 201

            return {'answer': 'wrong_content'}, 403

        except (ValueError, jsonschema.exceptions.ValidationError) as e:
            print(f"Error processing request: {e}")
            return {'answer': 'error_invalid_json'}, 403

    @app.route('/production/classifier', methods=['POST'])
    def post_classifier_deployment():
        """
        Post function to handle classifier deployment.

        Expects JSON with:
        {
            "classifier": "<base64-encoded classifier>",
            "action": "deploy"
        }
        """
        try:
            io_instance = ProductionSystemIO.get_instance()
            
            message = request.get_json()
            
            if message.get('action') == 'deploy' and 'classifier' in message:
                # Decode base64 classifier
                classifier_base64 = message['classifier']
                classifier_data = base64.b64decode(classifier_base64)
                
                io_instance._queue.put(('deploy', classifier_data))
                print(f"Classifier received and queued for deployment ({len(classifier_data)} bytes)")
                return {'answer': 'ok', 'status': 'classifier_received'}, 201

            return {'answer': 'wrong_content', 'error': 'Expected action=deploy with classifier'}, 403

        except Exception as e:
            print(f"Error processing classifier deployment: {e}")
            return {'answer': 'error', 'error': str(e)}, 500
