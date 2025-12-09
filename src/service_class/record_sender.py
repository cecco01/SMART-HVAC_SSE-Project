"""
Author: Francesco Barcherini
"""

import sys
import os
from pathlib import Path

# Add parent directory to Python path to enable imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import random
import requests
import pandas as pd

from service_class.unique_random_generator import UniqueRandomGenerator
from service_class.service_class_parameters import ServiceClassParameters

class RecordSender:
    """
    Class that sends records in random order.
    """

    def __init__(self, basedir: str = "."):
        """
        Initialize the RecordSender class by reading all the data from the CSV files.

        :param basedir: Base directory of Record Sender.
        """

        self.base_dir = basedir

        # Read the data from the CSV files
        self.sensors = RecordSender.csv_reader(f"{basedir}/dataset//sensors.csv")
        self.relay = RecordSender.csv_reader(f"{basedir}/dataset//relay.csv")
        self.hvac = RecordSender.csv_reader(f"{basedir}/dataset//hvac.csv")
        self.labels = RecordSender.csv_reader(f"{basedir}/dataset//labels.csv")

        min_len = min(len(self.sensors), len(self.relay), len(self.hvac), len(self.labels))
        # However, all the dataframes should have the same length

        # UniqueRandomGenerator instance
        self.unique_random_generator = UniqueRandomGenerator(0, min_len - 1)


    @staticmethod
    def csv_reader(csv_path: str):
        """
        Read a CSV file into a pandas DataFrame.

        :param csv_path: The path to the CSV file.
        :return: A pandas DataFrame containing the CSV data.
        """

        return pd.read_csv(csv_path)


    def prepare_bucket(self, session_count: int, include_labels: bool):
        """
        Prepare a bucket containing individual records selected from random sessions.

        :param session_count: Number of sessions to include in the bucket.
        :param include_labels: Whether to include labels in the bucket.
        :return: A list of records to be sent.
        """
        self.unique_random_generator.reset()

        bucket = []
        for _ in range(session_count):
            index = self.unique_random_generator.generate()

            # Create 3 CSVs: sensors.csv, relay.csv, hvac.csv
            # parameter: NUM_SESSIONS = 100

            # sensors.csv:
            # parameters: N_GP = 8, N_TEMP = 8
            # - uuid: unique ideintifier (increasing integer from 1 to NUM_SESSIONS)
            # - genPower1 to genPowerN_GP: real from 0 to 1000, 30% chance of being 0
            # - roomTemp1 to roomTempN_TEMP: real from 15 to 35
            # - outTemp1 to outTempN_TEMP: real from -10 to 40 obtained as outTemp = roomTemp + random int from -10 to 10

            # relay.csv:
            # parameters: N_RELAY = 8
            # - uuid: unique ideintifier (increasing integer from 1 to NUM_SESSIONS)
            # - power_solar1 to power_solarN_RELAY: real from 0 to genPoweri in sensors.csv with same uuid, 50% chance of being 0
            # - power_home1 to power_homeN_RELAY: if power_solari > 0 then power_solari, if power_solari == 0 then 50% chance 0 and 50% chance random real from 0 to 1000

            # hvac.csv:
            # parameters: N_HVAC = 8
            # - uuid: unique ideintifier (increasing integer from 1 to NUM_SESSIONS)
            # - targetTemp: real from 18 to 28
            # - timestamp: increasing timestamp to cover all the 2024 year with NUM_SESSIONS samples

            # labels.csv:
            # - uuid: unique ideintifier (increasing integer from 1 to NUM_SESSIONS)
            # - label: Off, LowPower, HighPower

            # for the row index, generate an object like
            # { "uuid": uuid, "source": "sensors", "value": {list<genPower, roomTemp, outTemp>} }
            # the list is genPower1|roomTemp1|outTemp1, genPower2|roomTemp2|outTemp2, ..., genPowerN|roomTempN|outTempN with n_samples = 8

            n_samples = 8

            sensor = {}
            sensor["uuid"] = str(int(self.sensors.iloc[index]["uuid"]))
            sensor["source"] = "sensors"
            sensor_list = []
            sensor_value = {}
            for i in range(1, n_samples + 1):
                sensor_value["genPower"] = self.sensors.iloc[index][f"genPower{i}"]
                sensor_value["roomTemp"] = self.sensors.iloc[index][f"roomTemp{i}"]
                sensor_value["outTemp"] = self.sensors.iloc[index][f"outTemp{i}"]
                sensor_list.append(sensor_value.copy())
            sensor["value"] = sensor_list
            bucket.append(sensor)

            relay = {}
            relay["uuid"] = str(int(self.relay.iloc[index]["uuid"]))
            relay["source"] = "relay"
            relay_list = []
            relay_value = {}
            for i in range(1, n_samples + 1):
                relay_value["power_solar"] = self.relay.iloc[index][f"power_solar{i}"]
                relay_value["power_home"] = self.relay.iloc[index][f"power_home{i}"]
                relay_list.append(relay_value.copy())
            relay["value"] = relay_list
            bucket.append(relay)

            hvac = {}
            hvac["uuid"] = str(int(self.hvac.iloc[index]["uuid"]))
            hvac["source"] = "hvac"
            hvac_timestamp = self.hvac.iloc[index]["timestamp"]
            hvac_target_temp = self.hvac.iloc[index]["targetTemp"]
            hvac["value"] = {"timestamp": hvac_timestamp, "targetTemp": hvac_target_temp}
            bucket.append(hvac)

            if include_labels:
                label = {}
                label["uuid"] = str(int(self.labels.iloc[index]["uuid"]))
                label["source"] = "labels"
                label_value = self.labels.iloc[index]["label"]
                label["value"] = label_value
                bucket.append(label)

        return bucket

    def send_bucket(self, bucket: list):
        """
        Send records from the bucket to the Ingestion System randomly.

        :param bucket: The list of records to send.
        """
        url = f"http://{ServiceClassParameters.GLOBAL_PARAMETERS['Ingestion System']['ip']}:{ServiceClassParameters.GLOBAL_PARAMETERS['Ingestion System']['port']}/send"

        while bucket:
            record = random.choice(bucket)
            try:

                # Preparing the packet to send
                # print(record)

                response = requests.post(url, json=record, timeout=None)
                if response.status_code == 200:
                    bucket.remove(record)
                else:
                    print(f"Failed to send record: {record}")
            except requests.RequestException as e:
                print(f"Error sending record: {e}")


if __name__ == "__main__":
    # Test the RecordSender class
    rs = RecordSender()
