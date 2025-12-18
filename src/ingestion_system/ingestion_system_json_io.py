import json
import queue

import requests
from flask import request, Flask
import jsonschema
from flask_restful import Resource, Api
import time
from datetime import datetime

app = Flask(__name__)
api = Api(app)


class IngestionSystemJsonIO(Resource):
    # Singleton instance for IngestionSystemJsonIO
    instance = None

    def __init__(self):
        # Set global configuration (service class IP and port)
        self._set_global_configuration()
        
        # Paths to JSON schemas and a queue for records
        self.__record_schema_path = "./schemas/record_schema.json"
        self.__raw_session_schema_path = "./schemas/raw_session_schema.json"
        self.__record_queue = queue.Queue()

    @staticmethod
    def get_instance():
        # Singleton pattern to ensure only one instance exists
        if IngestionSystemJsonIO.instance is None:
            IngestionSystemJsonIO.instance = IngestionSystemJsonIO()
        return IngestionSystemJsonIO.instance

    def _set_global_configuration(self):
        """
        This private method is used to set the parameters related to
        IPs and ports of the Service Class from the global configuration.
        """
        try:
            with open("../global_configuration.json", 'r', encoding='utf_8') as configuration:
                json_content = json.load(configuration)
        except FileNotFoundError:
            # Try loading the local configuration if the global one is not found
            with open("../global_configuration_local.json", 'r', encoding='utf_8') as configuration:
                json_content = json.load(configuration)
        
        # Extract Service Class configuration parameters
        self._service_class_ip = json_content["Service Class"]["ip"]
        self._service_class_port = json_content["Service Class"]["port"]

    def send_raw_session(self, raw_session, ip, port, endpoint) -> None:
        # Send raw session data to Preparation System
        url = "http://" + ip + ":" + str(port) + endpoint

        label = None if raw_session.get_label() is None else raw_session.get_label().get_label_value()

        if label == "Off":
            label_int = 0
        elif label == "LowPower":
            label_int = 1
        elif label == "HighPower":
            label_int = 2
        else:
            label_int = -1  # Unknown label

        if endpoint == "/EvaluationSystem":
            raw_session_json = {
                "uuid": raw_session.get_uuid(),
                "power_level": label_int,
                "expert" : True
            }
        else:
            raw_session_json = raw_session.to_json()
        #print(endpoint, raw_session_json)
        try:
            requests.post(url, json=raw_session_json, timeout=10)
        except requests.RequestException as e:
            #print(f"Error sending raw session: {e}")
            print("")

    def send_timestamp(self, timestamp, phase):
        """
        Send a timestamp to the Service Class.

        Parameters:
        - timestamp (float): The timestamp to be sent.
        - phase (str): The phase of the production system ('start' or 'end').
        """
        try:
            # Convert timestamp into ISO string format
            timestamp = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%dT%H:%M:%S.%f')
            endpoint = f"http://{self._service_class_ip}:{self._service_class_port}/service/log_timestamp"
            message = {
                'system': 'Ingestion System',
                'phase': phase,
                'timestamp': timestamp
            }
            requests.post(endpoint, json=message, timeout=10)
        except requests.exceptions.RequestException as e:
            #print(f"Error sending timestamp: {e}")
            print("")

    def post(self):
        # Receive and process JSON data posted to /send endpoint
        data = request.get_json()
        
        try:
            # Handle both formats:
            # 1. Direct format: {'uuid': '1', 'source': 'sensors', 'value': [...]}
            # 2. Packet format: {'port': 5003, 'message': '{"uuid": "1", ...}'}
            
            if "message" in data:
                # Packet format - extract the message
                message = json.loads(data["message"])
            else:
                # Direct format - use data as is
                message = data
            
            # Validate that the message has required fields
            if "uuid" in message and "source" in message and "value" in message:
                # Add the record to the queue
                IngestionSystemJsonIO.get_instance().__record_queue.put(message)
                return {'answer': 'ok'}, 200
            else:
                return {'answer': 'error_missing_fields'}, 400
                
        except (KeyError, json.JSONDecodeError) as e:
            print(f"Error processing record: {e}")
            return {'answer': 'error_invalid_json'}, 400

    def validate_json(self, json_content, json_schema_path):
        # Validate JSON content against the provided JSON schema
        with open(json_schema_path, 'r') as schema:
            json_schema = json.load(schema)
        jsonschema.validate(json_content, json_schema)

    def listener(self, ip, port):
        # Start the Flask application to listen for incoming requests
        # Register the endpoint (ensure it's registered before running)
        api.add_resource(IngestionSystemJsonIO, '/send')
        # Hardcoded to 0.0.0.0 to listen on all network interfaces
        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

    def recv_record(self):
        # Retrieve a record from the queue (blocking if the queue is empty)
        return IngestionSystemJsonIO.get_instance().__record_queue.get(block=True)
