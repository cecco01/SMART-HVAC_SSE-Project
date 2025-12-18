"""
Author: Francesco Barcherini
"""

import sys
import os
from pathlib import Path

from datetime import datetime

# Add parent directory to Python path to enable imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
import json
import queue
import threading
import jsonschema
from flask import Flask, request, jsonify

from service_class.service_class_parameters import ServiceClassParameters
from service_class.csv_logger import CsvLogger

import logging
import utility.colored_logging


class ServiceReceiver:
    """
    Service Class module responsible for the reception of timestamps, configuration messages and labels.

    """

    def __init__(self, host: str = '0.0.0.0', port: int = None, basedir: str = ".", csv_logger: CsvLogger = None):
        """
        Initialize the Flask communication server.

        :param host: The host address for the Flask server.
        :param port: The port number for the Flask server.
        :param basedir: The base directory for the Flask server.
        :param csv_logger: The CsvLogger instance to be used for logging.
        """

        if port is None:
            port = ServiceClassParameters.GLOBAL_PARAMETERS["Service Class"]["port"]

        self.app = Flask(__name__)
        self.host = host
        self.port = port

        self.csv_logger = csv_logger

        # Queue to store received configuration messages
        self.configuration_queue = queue.Queue()

        # Queue to store received labels
        self.label_queue = queue.Queue()

        # Path of the JSON schema for the timestamp
        self.timestamp_schema_path = f"{basedir}/schemas/timestamp_schema.json"

        # Path of the JSON schema for the configuration
        self.configuration_schema_path = f"{basedir}/schemas/configuration_schema.json"

        # Path of the JSON schema for the label
        self.label_schema_path = f"{basedir}/schemas/label_schema.json"

        # Path of the timestamp log
        self.timestamp_log_path = f"{basedir}/log/timestamp_log.csv"

        with open(self.timestamp_log_path,"w") as log_file:
            log_file.write("timestamp,system,phase\n")

        # Developed Classifiers counter, used only when the phase is "development"
        self.developed_classifiers = 1

        # Sessions tracker and labels counter are used only when the phase is "production"
        self.sessions_tracker = 1
        self.labels_counter = 0

        # Define a route to receive timestamps
        @self.app.route('/service/log_timestamp', methods=['POST'])
        def receive_timestamp():

            """
            json received is
            {
                "timestamp": "string",
                "system": "string",
                "phase": "string"
            }
            """

            json_timestamp = request.get_json()

            # Validate the timestamp
            if self._validate_json(json_timestamp, self.timestamp_schema_path):
                # JSON timestamp is valid

                logging.debug(f"Received timestamp: {json_timestamp}")

                # Write the timestamp to the log
                with open(self.timestamp_log_path, "a", encoding="utf-8") as log_file:
                    log_file.write(f"{json_timestamp['timestamp']},{json_timestamp['system']},{json_timestamp['phase']}\n")

                return jsonify({"status": "received"}), 200
            # JSON timestamp is invalid
            return jsonify({"status": "error", "message": "Invalid JSON timestamp"}), 400

        # Define a route to receive configuration messages
        @self.app.route('/MessagingSystem', methods=['POST'])
        def receive_configuration():
            json_configuration = request.get_json()

            # Validate the configuration
            if self._validate_json(json_configuration, self.configuration_schema_path):
                # JSON configuration is valid

                logging.debug(f"Received configuration: {json_configuration}")
                with open(self.timestamp_log_path, "a", encoding="utf-8") as log_file:
                    log_file.write(f"{time.time()},Service Class,{json_configuration['action']}\n")

                if ServiceClassParameters.LOCAL_PARAMETERS["phase"] == "development":
                    if json_configuration["action"] == "production":
                        if self.csv_logger is not None:
                            self.csv_logger.log(f"{self.developed_classifiers},{time.time()},{json_configuration['action']}")
                            self.developed_classifiers += 1

                else:
                    # Add the configuration to the queue
                    self.configuration_queue.put(json_configuration)

                return jsonify({"status": "received"}), 200

            return jsonify({"status": "error", "message": "Invalid JSON configuration"}), 400

        # Define a route to receive labels from the Production System
        @self.app.route('/ClientSide', methods=['POST'])
        def receive_label():

            json_label = request.get_json()

            # Validate the label
            if self._validate_json(json_label, self.label_schema_path):
                # JSON label is valid

                logging.debug(f"Received label: {json_label}")

                if ServiceClassParameters.LOCAL_PARAMETERS["phase"] == "production":

                    self.labels_counter += 1

                    # if self.labels_counter == self.sessions_tracker:
                    #     logging.debug (f"Production phase {self.sessions_tracker} completed. Received {self.sessions_tracker} labels.")

                    #     self.labels_counter = 0

                    #     if self.csv_logger is not None:
                    #         # Update the CSV file
                    #         self.csv_logger.log(f"{self.sessions_tracker},{time.time()},labels_received")
                    #         self.sessions_tracker += 1

                else:
                    # Add the label to the queue
                    self.label_queue.put(json_label)

                return jsonify({"status": "received"}), 200
            # JSON label is invalid
            return jsonify({"status": "error", "message": "Invalid JSON label"}), 400

    def start_server(self):
        """
        Start the Flask server in a separate thread.
        """

        # Writing the start time in the log
        # with open(self.timestamp_log_path, "a", encoding="utf-8") as log_file:
        #     log_file.write(f"{time.time()},Service Class,start\n")

        # Disable Flask/Werkzeug debug messages
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.WARNING)
        self.app.logger.setLevel(logging.WARNING)

        thread = threading.Thread(target=self.app.run, kwargs={'host': self.host, 'port': self.port, 'use_reloader': False}, daemon=True)
        thread.start()

    def send_start(self,i):
        timestamp = time.time()
        # Convert timestamp into ISO string format
        timestamp = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%dT%H:%M:%S.%f')

        with open(self.timestamp_log_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"{timestamp},Service Class,start {i}\n")



    def get_label(self) -> dict:
        """
        Get last label from the queue.

        :return: The last label received.
        """

        return self.label_queue.get(block=True)

    def get_configuration(self) -> dict:
        """
        Get last configuration from the queue.

        :return: The last configuration received.
        """

        return self.configuration_queue.get(block=True)

    def _validate_json(self, json_data: dict, schema_path: str) -> bool:
        """
        Validate a JSON object against a JSON schema.

        :param json_data: The JSON object to validate.
        :param schema_path: The path of the JSON schema to use for validation.
        :return: True if the JSON object is valid, False otherwise.
        """

        with open(schema_path, "r", encoding="utf-8") as schema_file:
            schema = json.load(schema_file)

        try:
            jsonschema.validate(json_data, schema)
            return True
        except jsonschema.ValidationError as e:
            print(f"Invalid JSON data: {e}")
            return False
