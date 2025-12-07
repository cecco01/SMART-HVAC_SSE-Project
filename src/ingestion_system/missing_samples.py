class MissingSamples:
    def __init__(self):
        # Constructor to initialize the MissingSamples object with zero missing samples
        self.__number_of_missing_samples = 0

    def get_number_of_missing_samples(self):
        # Getter method to retrieve the number of missing samples
        return self.__number_of_missing_samples

    def set_number_of_missing_samples(self, number_of_missing_samples):
        # Setter method to update the number of missing samples
        self.__number_of_missing_samples = number_of_missing_samples

