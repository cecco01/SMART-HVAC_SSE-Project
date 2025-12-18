"""
Author: Francesco Barcherini
"""

import sys
import os
from pathlib import Path

# Add parent directory to Python path to enable imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import time

from service_class.service_class_parameters import ServiceClassParameters
from service_class.service_receiver import ServiceReceiver
from service_class.record_sender import RecordSender
from service_class.csv_logger import CsvLogger

import logging
import utility.colored_logging

class ServiceClassOrchestrator:
    """
    Service Class Orchestrator module responsible for managing the Service Class.
    """


    def __init__(self, basedir: str = "."):
        """
        Initialize the Service Class Orchestrator.

        :param basedir: The base directory for the Service Class Orchestrator.
        """

        self.basedir = basedir

        # Load the parameters of the Service Class
        ServiceClassParameters.load_parameters(self.basedir)

        self.csv_logger = CsvLogger(self.basedir, ServiceClassParameters.LOCAL_PARAMETERS["phase"])

        self.service_receiver = ServiceReceiver(host=ServiceClassParameters.GLOBAL_PARAMETERS["Service Class"]["ip"],
                                                port=ServiceClassParameters.GLOBAL_PARAMETERS["Service Class"]["port"], basedir=self.basedir, csv_logger=self.csv_logger)

        self.record_sender = RecordSender(basedir=self.basedir)



    def start(self):
        """
        Start the Service Class Orchestrator.
        """

        logging.info("Service Class started.")

        # Start the Service Receiver server
        self.service_receiver.start_server()


        if ServiceClassParameters.LOCAL_PARAMETERS["phase"] == "all_phases":
            logging.info("All phases will be tested.")
            logging.info("For each phase, the following sessions will be sent:")
            logging.info(" Development: " + str(ServiceClassParameters.LOCAL_PARAMETERS["development_sessions"]))
            logging.info(" Production: " + str(ServiceClassParameters.LOCAL_PARAMETERS["production_sessions"]))
            logging.info(" Evaluation: " + str(ServiceClassParameters.LOCAL_PARAMETERS["evaluation_sessions"]))

            # Writing headers to the CSV file
            self.csv_logger.write_header("phase,timestamp,status")

            # Dictionary to store the phases and a boolean value to indicate if the labels should be sent
            phases_and_labels = {
                "development": True,
                "production": False,
                "evaluation": True
            }

            for phase, include_labels in phases_and_labels.items():

                if ServiceClassParameters.LOCAL_PARAMETERS[f"{phase}_sessions"] == 0:
                    logging.info(f"Skipping {phase} phase.")
                    continue

                logging.info("Starting " + phase + " phase.")

                # Preparing the bucket for the phase
                bucket = self.record_sender.prepare_bucket(ServiceClassParameters.LOCAL_PARAMETERS[f"{phase}_sessions"], include_labels)

                # Updating CSV file with the phase
                self.csv_logger.log(f"{phase},{time.time()},start")

                # Sending the bucket
                self.record_sender.send_bucket(bucket)

                # Updating CSV file
                self.csv_logger.log(f"{phase},{time.time()},records_sent")

                if phase == "development":
                    logging.info("Waiting for the production configuration message.")

                    # Waiting for the production configuration message
                    configuration = self.service_receiver.get_configuration()

                    # Updating CSV file
                    self.csv_logger.log(f"{phase},{time.time()},{configuration['configuration']}")

                    if configuration["configuration"] != "production":
                        # Restart the development phase
                        logging.info("Production configuration not received. Received " + configuration["configuration"] + " configuration.")
                        return

                else:
                    logging.info(f"Waiting for {ServiceClassParameters.LOCAL_PARAMETERS[f'{phase}_sessions']} labels.")

                    # Waiting for the labels
                    for _ in range(ServiceClassParameters.LOCAL_PARAMETERS[f"{phase}_sessions"]):
                        _ = self.service_receiver.get_label()

                    # Updating CSV file
                    self.csv_logger.log(f"{phase},{time.time()},labels_received")

                logging.info(f"{phase.capitalize()} phase completed.")

            logging.info("All phases completed.")

        elif ServiceClassParameters.LOCAL_PARAMETERS["phase"] == "development":
            logging.info("Development phase will be tested, by developing " + str(ServiceClassParameters.LOCAL_PARAMETERS["classifiers_to_develop"]) + " classifiers.")

            # Writing headers to the CSV file
            self.csv_logger.write_header("developed_classifier,timestamp,status")

            for i in range(1, ServiceClassParameters.LOCAL_PARAMETERS["classifiers_to_develop"] + 1):
                logging.info(f"Developing classifier {i}.")

                # Preparing the bucket for the development
                bucket = self.record_sender.prepare_bucket(ServiceClassParameters.LOCAL_PARAMETERS["development_sessions"], include_labels=True)

                # Updating CSV file with the classifier
                self.csv_logger.log(f"{i},{time.time()},start")
                self.service_receiver.send_start(i)

                # Sending the bucket
                self.record_sender.send_bucket(bucket)

                # Updating CSV file
                self.csv_logger.log(f"{i},{time.time()},records_sent")

        elif ServiceClassParameters.LOCAL_PARAMETERS["phase"] == "production":
            logging.info("Production phase will be tested, by considering " + str(ServiceClassParameters.LOCAL_PARAMETERS["production_sessions"]) + " sessions.")

            # Writing headers to the CSV file
            self.csv_logger.write_header("sessions,timestamp,status")

            for i in range(ServiceClassParameters.LOCAL_PARAMETERS["production_session_start"], ServiceClassParameters.LOCAL_PARAMETERS["production_session_end"] + 1, ServiceClassParameters.LOCAL_PARAMETERS["production_session_inc"]):

                logging.info(f"Starting production phase {i}.")

                # Preparing the bucket for the production
                bucket = self.record_sender.prepare_bucket(i, include_labels=False)

                # Updating CSV file with the session
                # self.csv_logger.log(f"{i},{time.time()},start")
                self.service_receiver.send_start(i)


                # Sending the bucket
                self.record_sender.send_bucket(bucket)

                while self.service_receiver.labels_counter < i:
                    print(self.service_receiver.labels_counter)
                    time.sleep(1)
                self.service_receiver.labels_counter = 0

                # Updating CSV file
                # self.csv_logger.log(f"{i},{time.time()},records_sent")

            logging.info("All production phases completed.")

        else:
            logging.info("Invalid value for the phase parameter.")
            logging.info("Please, choose between 'all_phases', 'development' or 'production'.")
            return

        while True:
            time.sleep(1)

        logging.info("Service Class stopped.")


if __name__ == "__main__":

    service_class_orchestrator = ServiceClassOrchestrator()

    # Start the Service Class Orchestrator
    service_class_orchestrator.start()

    # Wait user input to stop the program
    input("Press Enter to stop the program...")
