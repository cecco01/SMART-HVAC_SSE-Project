# class to model the label records

class LabelRecord:
    def __init__(self, uuid, label_value):
        # Constructor to initialize the LabelRecord with a UUID and label value
        self.__uuid = uuid
        self.__label_value = label_value

    def get_uuid(self):
        # Getter method to retrieve the UUID of the LabelRecord
        return self.__uuid

    def get_label_value(self):
        # Getter method to retrieve the label value of the LabelRecord
        return self.__label_value

    def set_uuid(self, uuid):
        # Setter method to update the UUID of the LabelRecord
        self.__uuid = uuid

    def set_label_value(self, label_value):
        # Setter method to update the label value of the LabelRecord
        self.__label_value = label_value
