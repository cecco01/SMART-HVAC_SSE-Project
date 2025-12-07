import json
from typing import TypeVar

from sensor_record import SensorRecord
from relay_record import RelayRecord
from hvac_record import HvacRecord
from label_record import LabelRecord
from raw_session import RawSession
from database_manager import DatabaseManager

T = TypeVar('T')

"""
DB SCHEMA 
TABLE session
uuid (PRIMARY KEY), sensors, relay, hvac, labels
Each row represents one complete session with all record types in separate columns
"""


class RecordStorage:
    def __init__(self, db_path="ingestion_system.db"):
        # Initialize the RecordStorage with a DatabaseManager for managing records in the database
        self.__db = DatabaseManager(db_path)

    def save_record(self, record_uuid, record_type, record_vars):
        if record_type not in ['sensors', 'relay', 'hvac', 'labels']:
            raise ValueError(f"Invalid record type: {record_type}")
        
        # Convert to JSON string if it's a dict or list
        if isinstance(record_vars, (dict, list)):
            record_vars = json.dumps(record_vars)
        elif record_vars is None:
            record_vars = "MISSING"
        # If it's already a string (like labels), keep it as is

        # Store a record in the db - update the appropriate column for this UUID
        uuid_str = str(record_uuid)
        
        # First, ensure the row exists
        check_query = "SELECT uuid FROM session WHERE uuid = ?;"
        existing = self.__db.select_query(check_query, (uuid_str,))
        
        if not existing:
            # Create new row with this UUID
            insert_query = "INSERT INTO session (uuid) VALUES (?);"
            self.__db.commit_query(insert_query, (uuid_str,))
        
        # Update the appropriate column
        update_query = f"UPDATE session SET {record_type} = ? WHERE uuid = ?;"
        self.__db.commit_query(update_query, (record_vars, uuid_str))

        # Count how many record types are now present for this UUID
        count_query = """
        SELECT
            (CASE WHEN sensors IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN relay IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN hvac IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN labels IS NOT NULL THEN 1 ELSE 0 END) as record_count
        FROM session
        WHERE uuid = ?;
        """
        result = self.__db.select_query(count_query, (uuid_str,))
        record_count = result[0][0] if result else 0
        return record_count

    def remove_records(self, uuid=None):
        # Remove the session with the uuid specified from the db
        # If uuid is not specified remove everything from the db
        if uuid is None:
            query = "DELETE FROM session;"
            self.__db.commit_query(query)
        else:
            query = "DELETE FROM session WHERE uuid = ?;"
            self.__db.commit_query(query, (str(uuid),))

    def get_raw_session(self, uuid):
        # Get the session row with all record types for the specified UUID
        query = "SELECT uuid, sensors, relay, hvac, labels FROM session WHERE uuid = ?;"
        result = self.__db.select_query(query, (str(uuid),))
        
        if not result:
            return None
        
        uuid_val, sensors_data, relay_data, hvac_data, labels_data = result[0]
        
        raw_session = RawSession()
        raw_session.set_uuid(uuid_val)
        
        # Parse and set sensor record
        if sensors_data:
            sensor_json = json.loads(sensors_data)
            sensor = SensorRecord(uuid_val, sensor_json)
            raw_session.set_sensor_record(sensor)
        
        # Parse and set relay record
        if relay_data:
            relay_json = json.loads(relay_data)
            relay = RelayRecord(uuid_val, relay_json)
            raw_session.set_relay_record(relay)
        
        # Parse and set hvac record
        if hvac_data:
            hvac_json = json.loads(hvac_data)
            hvac = HvacRecord(uuid_val, hvac_json)
            raw_session.set_hvac_record(hvac)
        
        # Set label (stored as string)
        if labels_data:
            label = LabelRecord(uuid_val, labels_data)
            raw_session.set_label(label)

        return raw_session
