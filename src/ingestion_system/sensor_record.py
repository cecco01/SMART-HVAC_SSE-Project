# class to model the records arriving from the sensors

class SensorRecord:
    def __init__(self, uuid, sensor_data):
        # Constructor to initialize the SensorRecord with a UUID and sensor data
        # sensor_data is a list of dicts with genPower, roomTemp, outTemp
        self.__uuid = uuid
        self.__sensor_data = sensor_data

    def get_uuid(self):
        # Getter method to retrieve the UUID of the SensorRecord
        return self.__uuid

    def get_sensor_data(self):
        # Getter method to retrieve the sensor data of the SensorRecord
        return self.__sensor_data

    def set_uuid(self, uuid):
        # Setter method to update the UUID of the SensorRecord
        self.__uuid = uuid

    def set_sensor_data(self, sensor_data):
        # Setter method to update the sensor data of the SensorRecord
        self.__sensor_data = sensor_data
