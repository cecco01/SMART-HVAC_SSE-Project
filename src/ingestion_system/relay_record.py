# class to model the records arriving from the relay system

class RelayRecord:
    def __init__(self, uuid, relay_data):
        # Constructor to initialize the RelayRecord with a UUID and relay data
        # relay_data is a list of dicts with power_solar, power_home
        self.__uuid = uuid
        self.__relay_data = relay_data

    def get_uuid(self):
        # Getter method to retrieve the UUID of the RelayRecord
        return self.__uuid

    def get_relay_data(self):
        # Getter method to retrieve the relay data of the RelayRecord
        return self.__relay_data

    def set_uuid(self, uuid):
        # Setter method to update the UUID of the RelayRecord
        self.__uuid = uuid

    def set_relay_data(self, relay_data):
        # Setter method to update the relay data of the RelayRecord
        self.__relay_data = relay_data
