# class to model the raw session, composed by the uuid, the three records and the label

class RawSession:
    def __init__(self, uuid=None, sensor_record=None, relay_record=None,
                 hvac_record=None, label=None):
        # Constructor to initialize the RawSession
        self.__uuid = uuid
        self.__sensor_record = sensor_record
        self.__relay_record = relay_record
        self.__hvac_record = hvac_record
        self.__label = label

    def get_uuid(self):
        # Getter method to retrieve the UUID of the RawSession
        return self.__uuid

    def get_sensor_record(self):
        # Getter method to retrieve the sensor record of the RawSession
        return self.__sensor_record

    def get_relay_record(self):
        # Getter method to retrieve the relay record of the RawSession
        return self.__relay_record

    def get_hvac_record(self):
        # Getter method to retrieve the HVAC record of the RawSession
        return self.__hvac_record

    def get_label(self):
        # Getter method to retrieve the label of the RawSession
        return self.__label

    def set_uuid(self, uuid):
        # Setter method to update the UUID of the RawSession
        self.__uuid = uuid

    def set_sensor_record(self, sensor_record):
        # Setter method to update the sensor record of the RawSession
        self.__sensor_record = sensor_record

    def set_relay_record(self, relay_record):
        # Setter method to update the relay record of the RawSession
        self.__relay_record = relay_record

    def set_hvac_record(self, hvac_record):
        # Setter method to update the HVAC record of the RawSession
        self.__hvac_record = hvac_record

    def set_label(self, label):
        # Setter method to update the label of the RawSession
        self.__label = label

    def to_list(self):
        return [self.get_sensor_record(), self.get_relay_record(),
                self.get_hvac_record(), self.get_label()
                ]
    
    def to_json(self):
        # Convert RawSession data to a JSON format
        json_data = {
            "content": "raw_session",
            "uuid": str(self.get_uuid()),
            "sensor_record": {
                "uuid": str(self.get_sensor_record().get_uuid()),
                "data": self.get_sensor_record().get_sensor_data()
            },
            "relay_record": {
                "uuid": str(self.get_relay_record().get_uuid()),
                "data": self.get_relay_record().get_relay_data()
            },
            "hvac_record": {
                "uuid": str(self.get_hvac_record().get_uuid()),
                "data": self.get_hvac_record().get_hvac_data()
            },
            "label": {
                "uuid": "" if self.get_label() is None else str(self.get_label().get_uuid()),
                "value": "" if self.get_label() is None else self.get_label().get_label_value()
            }
        }

        return json_data
