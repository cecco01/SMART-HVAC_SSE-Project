"""
Module: learning_set_sample.py
Author: Antonio Ciociola

Classes:
    LearningSetSample: model class to represent a single learning sample
"""


class LearningSetSample:
    """
    Model class to represent a single learning sample for HVAC training
    """
    def __init__(self, uuid, features, label):
        """
        Constructor of a learning set sample object
        :param uuid:
            Unique identifier of the sample
        :param features:
            Dictionary containing the 7 HVAC features:
            - mean_gen_power: Mean generated power (W)
            - solar_share: Ratio of solar to home power
            - delta_T_target: Target temp - room temp (°C)
            - delta_T_out: Outside temp - room temp (°C)
            - num_temp_changes: Number of temperature changes
            - time_of_day: 0=morning, 1=afternoon, 2=evening, 3=night
            - day_season: 0=spring, 1=summer, 2=autumn, 3=winter
        :param label:
            Classification label (0=Off, 1=LowPower, 2=HighPower)
        """
        self._uuid = uuid
        self._features = features
        self._label = label

    def get_uuid(self):
        """
        :return:
            uuid: identifier of the sample
        """
        return self._uuid

    def get_features(self):
        """
        :return:
            features: dictionary of HVAC features
        """
        return self._features
    
    def get_feature_array(self):
        """
        :return:
            Array of feature values in the correct order for ML model
        """
        return [
            self._features['mean_gen_power'],
            self._features['solar_share'],
            self._features['delta_T_target'],
            self._features['delta_T_out'],
            self._features['num_temp_changes'],
            self._features['time_of_day'],
            self._features['day_season']
        ]

    def get_label(self):
        """
        :return:
            label: classification (0=Off, 1=LowPower, 2=HighPower)
        """
        return self._label

    def set_uuid(self, new_uuid):
        """
        Set a new uuid
        :param new_uuid:
            New uuid to set
        """
        self._uuid = new_uuid

    def set_features(self, new_features):
        """
        Set new features
        :param new_features:
            New features dictionary to set
        """
        self._features = new_features

    def set_label(self, new_label):
        """
        Set a new label
        :param new_label:
            New label to set
        """
        self._label = new_label

    def to_dict(self):
        """
        :return:
            A dictionary representing the learning sample
        """
        return {
            'uuid': self._uuid,
            'features': self._features,
            'label': self._label
        }
