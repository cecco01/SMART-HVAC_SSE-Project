import json
import time
from threading import Thread

from ingestion_system_config import IngestionSystemConfig
from ingestion_system_json_io import IngestionSystemJsonIO
from missing_samples import MissingSamples
from record_storage import RecordStorage


class IngestionSystemOrchestrator:
    def __init__(self):
        # Initialize the IngestionSystemController with configuration and record storage
        self.__ingestion_system_config = IngestionSystemConfig("./config/ingestion_system_config.json")
        self.__record_storage = RecordStorage()
        # Initial database cleanup
        self.__record_storage.remove_records()
        # Parameters to manage the logic in the arrival of records relating to a session
        self.__last_uuid = None
        self.__record_arrived = 0
        # Get the instance of the IngestionSystemJsonIO
        self.__ingestion_system_json_io = IngestionSystemJsonIO.get_instance()

    def get_ingestion_system_config(self):
        # Getter method for the Ingestion System configuration
        return self.__ingestion_system_config

    def get_record_storage(self):
        # Getter method for the record storage
        return self.__record_storage

    def set_ingestion_system_config(self, ingestion_system_config):
        # Setter method for the Ingestion System configuration
        self.__ingestion_system_config = ingestion_system_config

    def set_record_storage(self, record_storage):
        # Setter method for the record storage
        self.__record_storage = record_storage

    def run(self) -> None:
        # Run method to start the Ingestion System Controller
        print("INGESTION SYSTEM STARTED")
        print("ip:", self.__ingestion_system_config.ingestion_ip,
              "port:", self.__ingestion_system_config.ingestion_port)

        # Start of the Flask Server thread
        listener = Thread(target=self.__ingestion_system_json_io.listener, args=(
            self.__ingestion_system_config.ingestion_ip,
            self.__ingestion_system_config.ingestion_port))
        listener.daemon = True
        listener.start()

        raw_sessions = 0
        while True:
            
            # Waiting for receiving a record
            json_record = self.__ingestion_system_json_io.recv_record()
            # print(f"RECORD RECEIVED: {json_record['source']} - UUID: {json_record['uuid']}")

            if self.__ingestion_system_config.service_flag:
                # print("Send 'Start' to Service Class")
                self.__ingestion_system_json_io.send_timestamp(time.time(), "start")

            uuid = str(json_record['uuid'])

            # STORE RECORD based on source
            source = json_record['source']
            value = json_record['value']
            
            received_records = self.__record_storage.save_record(uuid, source, value)
            
            # print("RECORD STORED")

            # IF INSUFFICIENT RECORDS
            if received_records < self.__ingestion_system_config.minimum_records:
                if self.__ingestion_system_config.service_flag:
                    # print("Send 'End' to Service Class")
                    self.__ingestion_system_json_io.send_timestamp(time.time(), "end insufficient")
                continue

            # CREATE RAW SESSION
            raw_session = self.__record_storage.get_raw_session(uuid)
            raw_sessions += 1
            print(f"{raw_sessions}: RAW SESSION CREATED")

            # REMOVE RECORDS
            self.__record_storage.remove_records(raw_session.get_uuid())

            # CHECK MISSING RECORDS
            missing = 0
            for record in raw_session.to_list():
                if not record or record == 'MISSING':
                    missing += 1
            if missing > self.__ingestion_system_config.missing_samples_threshold:
                print("RAW SESSION HAS TOO MANY MISSING RECORDS - SKIPPING")
                if self.__ingestion_system_config.service_flag:
                    # print("Send 'End' to Service Class")
                    self.__ingestion_system_json_io.send_timestamp(time.time(), "end missing")

                continue

            # print("RAW SESSION READY")
            # IF EVALUATION PHASE
            if self.__ingestion_system_config.evaluation_phase:
                self.__ingestion_system_json_io.send_raw_session(
                    raw_session,
                    self.__ingestion_system_config.evaluation_ip,
                    self.__ingestion_system_config.evaluation_port,
                    "/EvaluationSystem")
                print("RAW SESSION SENT TO EVALUATION SYSTEM")

            # print("RAW SESSION READY")
            # SEND RAW SESSION
            self.__ingestion_system_json_io.send_raw_session(
                raw_session,
                self.__ingestion_system_config.preparation_ip,
                self.__ingestion_system_config.preparation_port,
                "/PreparationSystem")
            print("RAW SESSION SENT TO PREPARATION SYSTEM")

            if self.__ingestion_system_config.service_flag:
                # print("Send 'End' to Service Class")
                self.__ingestion_system_json_io.send_timestamp(time.time(), "end")


if __name__ == '__main__':
    ingestion_controller = IngestionSystemOrchestrator()
    ingestion_controller.run()
