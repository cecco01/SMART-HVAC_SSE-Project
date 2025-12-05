"""
Module: devsys_communication_controller.py
Author: Antonio Ciociola

Classes:
    DevSysCommunicationController: class that handles communication with other systems
"""
import json
import requests
from development_system.learning_set_storage_controller import LearningSetStorageController
from development_system.development_json_io import DevelopmentJsonIO
from development_system._learning_sets import LearningSets


class DevSysCommunicationController:
    """
    This class handles communication between the development system and other systems
    """
    def __init__(self):
        """
        Constructor of the communication controller
        """
        self._set_global_configuration()
        self._storage_controller = LearningSetStorageController()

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

    def collectLearningSamples(self, num_samples):
        """
        Collect learning samples from the queue and store them
        :param num_samples:
            Number of samples to collect from the queue
        :return:
            Number of samples actually collected
        """
        json_io = DevelopmentJsonIO.get_instance()
        collected = 0
        
        print(f"Collecting {num_samples} learning samples from queue...")
        
        for i in range(num_samples):
            try:
                # Get sample from queue (non-blocking after timeout)
                sample = json_io.recv_learning_sample()
                self._storage_controller.store_sample(sample)
                collected += 1
                
                if (i + 1) % 100 == 0:
                    print(f"Collected {i + 1}/{num_samples} samples...")
            except Exception as e:
                print(f"Error collecting sample: {e}")
                break
        
        print(f"Collected {collected} samples total")
        return collected

    def getLearningSets(self, use_queue=False, num_samples_from_queue=None):
        """
        Get learning sets either from the queue or generate synthetic data
        :param use_queue:
            If True, collect samples from queue; if False, use synthetic data
        :param num_samples_from_queue:
            Number of samples to collect from queue if use_queue is True
        :return:
            LearningSets object with train/validation/test data
        """
        if use_queue and num_samples_from_queue:
            # Collect samples from queue
            self.collectLearningSamples(num_samples_from_queue)
            
            # Check if we have enough samples
            total_samples = self._storage_controller.get_samples_count()
            print(f"Total samples in storage: {total_samples}")
            
            if total_samples < 100:
                print("Warning: Not enough samples collected, using synthetic data")
                return LearningSets()
            
            # Split into train/val/test
            X_train, y_train, X_val, y_val, X_test, y_test = \
                self._storage_controller.split_train_val_test()
            
            # Create LearningSets object
            training_set = {'features': X_train, 'labels': y_train}
            validation_set = {'features': X_val, 'labels': y_val}
            test_set = {'features': X_test, 'labels': y_test}
            
            return LearningSets(training_set, validation_set, test_set)
        else:
            # Use synthetic data generation
            print("Using synthetic learning sets")
            return LearningSets()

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
