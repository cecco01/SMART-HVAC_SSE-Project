# class to model the records arriving from the HVAC system

class HvacRecord:
    def __init__(self, uuid, hvac_data):
        # Constructor to initialize the HvacRecord with a UUID and HVAC data
        # hvac_data is a dict with timestamp and targetTemp
        self.__uuid = uuid
        self.__hvac_data = hvac_data

    def get_uuid(self):
        # Getter method to retrieve the UUID of the HvacRecord
        return self.__uuid

    def get_hvac_data(self):
        # Getter method to retrieve the HVAC data of the HvacRecord
        return self.__hvac_data

    def set_uuid(self, uuid):
        # Setter method to update the UUID of the HvacRecord
        self.__uuid = uuid

    def set_hvac_data(self, hvac_data):
        # Setter method to update the HVAC data of the HvacRecord
        self.__hvac_data = hvac_data
