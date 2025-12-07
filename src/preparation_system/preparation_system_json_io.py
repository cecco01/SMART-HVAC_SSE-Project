import json
import queue
import requests
from flask import request, Flask
import jsonschema
from flask_restful import Resource, Api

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
