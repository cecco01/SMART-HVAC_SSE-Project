"""
Module: devsys_communication_controller.py
Author: Antonio Ciociola

Classes:
    DevSysCommunicationController: class that handles communication with other systems
"""
import json
import requests


class DevSysCommunicationController:
    """
    This class handles communication between the development system and other systems
    """
    def __init__(self):
        """
        Constructor of the communication controller
        """
        self._set_global_configuration()

    def _set_global_configuration(self):
        """
        This private method is used to set the parameters related to
        ips and ports of the other systems
        """
        with open("../global_configuration.json", 'r', encoding='utf_8') as configuration:
            json_content = json.load(configuration)
        
        self._production_sys_ip = json_content["Production System"]["ip"]
        self._production_sys_port = json_content["Production System"]["port"]
        self._msg_sys_ip = json_content["Messaging System"]["ip"]
        self._msg_sys_port = json_content["Messaging System"]["port"]

    def sendClassifier(self, classifier):
        """
        Send the trained classifier to the production system
        :param classifier:
            The classifier to be sent
        """
        endpoint = (f"http://{self._production_sys_ip}:"
                   f"{self._production_sys_port}/production/classifier")
        
        message = {
            'classifier': classifier,
            'action': 'deploy'
        }
        
        try:
            response = requests.post(endpoint, json=message)
            print(f"Classifier sent to production system: {response.status_code}")
        except Exception as e:
            print(f"Error sending classifier: {e}")
