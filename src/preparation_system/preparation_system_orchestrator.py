"""
Preparation System Orchestrator

This module orchestrates the preparation of raw sessions received from the Ingestion System.
It processes raw data through:
1. Receiving raw sessions via REST endpoint
2. Filling missing samples
3. Correcting outliers
4. Extracting features
5. Sending prepared sessions to either Segregation System (development phase) 
   or Production System (production phase)
"""

import time
from threading import Thread

from preparation_system_config import PreparationSystemConfig
from preparation_system_json_io import PreparationSystemJsonIO
from raw_session import RawSessionData


class PreparationSystemOrchestrator:
    """
    Controller for the Preparation System.
    Manages the flow of data from ingestion to either segregation or production.
    """
    
    def __init__(self):
        """Initialize the Preparation System Controller with configuration and I/O handler."""
        # Initialize configuration
        self.__config = PreparationSystemConfig("./config/preparation_system_config.json")
        
        # Get the singleton instance of the JSON I/O handler
        self.__json_io = PreparationSystemJsonIO.get_instance()

    def get_config(self):
        """Getter method for the Preparation System configuration."""
        return self.__config

    def set_config(self, config):
        """Setter method for the Preparation System configuration."""
        self.__config = config

    def run(self) -> None:
        """
        Main run method to start the Preparation System Controller.
        Starts the Flask server and processes incoming raw sessions.
        """
        print("=" * 60)
        print("PREPARATION SYSTEM STARTED")
        print("=" * 60)
        print(f"IP: {self.__config.preparation_ip}")
        print(f"Port: {self.__config.preparation_port}")
        print(f"Development Phase: {self.__config.development_phase}")
        print("=" * 60)

        # Start Flask server thread to listen for incoming raw sessions
        listener = Thread(
            target=self.__json_io.listener,
            args=(self.__config.preparation_ip, self.__config.preparation_port)
        )
        listener.daemon = True
        listener.start()

        # Main processing loop
        while True:
            # Wait for a raw session from the queue
            raw_session_json = self.__json_io.recv_raw_session()
            uuid = raw_session_json.get('uuid', 'UNKNOWN')
            
            if self.__config.service_flag:
                print("Send 'Start' to Service Class")
                self.__json_io.send_timestamp(time.time(), "start")

            
            print(f"\n{'='*60}")
            print(f"RAW SESSION RECEIVED - UUID: {uuid}")
            print(f"{'='*60}")

            try:
                # Parse the raw session
                raw_session = RawSessionData.from_json(raw_session_json)
                print(f"Raw session parsed")


                print(f"  Sensors: {len(raw_session.sensors)}, "
                      f"Relay: {len(raw_session.relay)}, "
                      f"HVAC: {len(raw_session.hvac)}")

                # Step 3: Fill missing samples
                raw_session.fill_missing_samples()
                print(f"Missing samples filled")

                # Step 4: Correct outliers
                raw_session.correct_outliers()
                print(f"Outliers corrected")

                # Step 5: Extract features
                prepared_session = raw_session.extract_features()
                print(f"Features extracted")
                print(f"  - meanGenPower: {prepared_session.meanGenPower:.2f}")
                print(f"  - solarShare: {prepared_session.solarShare:.2f}")
                print(f"  - dT_target: {prepared_session.dT_target:.2f}")
                print(f"  - dT_out: {prepared_session.dT_out:.2f}")
                print(f"  - n_target_temp_changes: {prepared_session.n_target_temp_changes}")
                print(f"  - timeOfDay: {prepared_session.timeOfDay}")
                print(f"  - daySeason: {prepared_session.daySeason}")
                print(f"  - label: {prepared_session.label}")

                # Step 6: Send to appropriate system based on development_phase flag
                if self.__config.development_phase:
                    # Development phase: send to Segregation System
                    print(f"\n→ Sending to SEGREGATION SYSTEM (Development Phase)")
                    self.__json_io.send_prepared_session(
                        prepared_session,
                        self.__config.segregation_ip,
                        self.__config.segregation_port,
                        "SegregationSystem"
                    )
                else:
                    # Production phase: send to Production System
                    print(f"\n→ Sending to PRODUCTION SYSTEM (Production Phase)")
                    self.__json_io.send_prepared_session(
                        prepared_session,
                        self.__config.production_ip,
                        self.__config.production_port,
                        "ProductionSystem"
                    )

                print(f"PREPARED SESSION SENT SUCCESSFULLY")
                print(f"{'='*60}\n")

            except Exception as e:
                print(f"ERROR PROCESSING SESSION: {e}")
                print(f"{'='*60}\n")
                import traceback
                traceback.print_exc()
            finally:
                if self.__config.service_flag:
                    print("Send 'End' to Service Class")
                    self.__json_io.send_timestamp(time.time(), "end")


if __name__ == '__main__':
    controller = PreparationSystemOrchestrator()
    controller.run()
