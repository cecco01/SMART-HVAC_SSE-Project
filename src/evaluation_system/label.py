"""
Module: label.py
Author: Francesco Barcherini

Classes:
    Label: model class to represent a label
"""


class Label:
    """
    Model class to represent a label object
    """
    def __init__(self, uuid, power_level, expert):
        """
        Constructor of a label object
        :param
            uuid: identifier of the label
        :param
            power_label: classification of the label (as Off, LowPower or HighPower)
        :param
            expert: classifier labels (False) or expert labels (True)
        """
        self._uuid = uuid
        self._power_level = power_level
        self._expert = expert

    def get_uuid(self) -> str:
        """
        :return:
            _uuid: identifier of the label
        """
        return self._uuid

    def get_power_level(self) -> int:
        """
        :return:
            _power_level: classification of the label (as Off, LowPower or HighPower)
        """
        return self._power_level

    def get_expert(self) -> bool:
        """
        :return:
            _expert: classifier labels (False) or expert labels (True)
        """
        return self._expert

    def set_uuid(self, new_uuid: str):
        """
        :param
            new_uuid: uuid to be set
        """
        self._uuid = new_uuid

    def set_power_level(self, new_power_level: int):
        """
        :param
            new_power_level: classification of the label to be set
        """
        self._power_level = new_power_level

    def set_expert(self, new_expert: bool):
        """
        :param
            new_expert: label type to be set (expert or classifier)
        """
        self._expert = new_expert

    def to_dict(self) -> dict:
        """
        :return:
            dictionary representation of the label
        """
        return {
            'uuid': self._uuid,
            'power_level': self._power_level,
            'expert': self._expert
        }
