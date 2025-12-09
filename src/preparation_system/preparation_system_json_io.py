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


class PreparationSystemJsonIO(Resource):
    """
    Handles JSON I/O operations for the Preparation System.
    Receives raw sessions from the Ingestion System via REST endpoint.
    Sends prepared sessions to either Segregation or Production System.
    """
    
    # Singleton instance for PreparationSystemJsonIO
    instance = None

    def __init__(self):
        # Set global configuration (service class IP and port)
        self._set_global_configuration()
        
        # Paths to JSON schemas and a queue for raw sessions
        self.__raw_session_schema_path = "./schemas/raw_session_schema.json"
        self.__prepared_session_schema_path = "./schemas/prepared_session_schema.json"
        self.__raw_session_queue = queue.Queue()

    @staticmethod
    def get_instance():
        # Singleton pattern to ensure only one instance exists
        if PreparationSystemJsonIO.instance is None:
            PreparationSystemJsonIO.instance = PreparationSystemJsonIO()
        return PreparationSystemJsonIO.instance

    def send_prepared_session(self, prepared_session, ip, port, endpoint_name) -> None:
        """
        Send prepared session data to Segregation System or Production System.
        
        Args:
            prepared_session: PreparedSession object to send
            ip: Target system IP address
            port: Target system port
            endpoint_name: Endpoint name (e.g., "SegregationSystem" or "ProductionSystem")
        """
        endpoint = f"http://{ip}:{port}/{endpoint_name}"
        prepared_session_json = prepared_session.to_json()
        
        try:
            response = requests.post(endpoint, json=prepared_session_json, timeout=10)
            if response.status_code == 200:
                print(f"Prepared session sent successfully to {endpoint_name}")
            else:
                print(f"Warning: Received status code {response.status_code} from {endpoint_name}")
        except requests.RequestException as e:
            print(f"Error sending prepared session to {endpoint_name}: {e}")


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
                'system': 'Preparation System',
                'phase': phase,
                'timestamp': timestamp
            }
            requests.post(endpoint, json=message, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"Error sending timestamp: {e}")

    def post(self):
        """
        Receive and process JSON data posted to /PreparationSystem endpoint.
        This is called by the Flask framework when a POST request is received.
        """
        data = request.get_json()
        
        try:
            # Validate the raw session against the schema
            self.validate_json(data, self.__raw_session_schema_path)
            
            # Add the raw session to the queue for processing
            PreparationSystemJsonIO.get_instance().__raw_session_queue.put(data)
            return {'answer': 'ok'}, 200
                
        except jsonschema.ValidationError as e:
            print(f"JSON validation error: {e}")
            return {'answer': 'error_invalid_schema'}, 400
        except Exception as e:
            print(f"Error processing raw session: {e}")
            return {'answer': 'error_processing'}, 500

    def validate_json(self, json_content, json_schema_path):
        """
        Validate JSON content against the provided JSON schema.
        
        Args:
            json_content: JSON data to validate
            json_schema_path: Path to the JSON schema file
        """
        with open(json_schema_path, 'r') as schema:
            json_schema = json.load(schema)
        jsonschema.validate(json_content, json_schema)

    def listener(self, ip, port):
        """
        Start the Flask application to listen for incoming requests.
        
        Args:
            ip: IP address to bind to
            port: Port number to listen on
        """
        # Register the endpoint (ensure it's registered before running)
        api.add_resource(PreparationSystemJsonIO, '/PreparationSystem')
        # Hardcoded to 0.0.0.0 to listen on all network interfaces
        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

    def recv_raw_session(self):
        """
        Retrieve a raw session from the queue (blocking if the queue is empty).
        
        Returns:
            dict: Raw session JSON data
        """
        return PreparationSystemJsonIO.get_instance().__raw_session_queue.get(block=True)
