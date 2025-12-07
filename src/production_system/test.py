"""
Test module for Production System

This module provides unit tests and integration tests for the Production System components.
"""

import unittest
import json
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from classifier_controller import ClassifierController
from configuration_parameters import ConfigurationParameters
from production_system_io import ProductionSystemIO


class TestClassifierController(unittest.TestCase):
    """Test cases for ClassifierController"""

    def setUp(self):
        """Set up test fixtures"""
        self.controller = ClassifierController()

    def test_encode_time_of_day(self):
        """Test time of day encoding"""
        self.assertEqual(ClassifierController._encode_time_of_day("08:30"), 0)  # morning
        self.assertEqual(ClassifierController._encode_time_of_day("14:00"), 1)  # afternoon
        self.assertEqual(ClassifierController._encode_time_of_day("19:30"), 2)  # evening
        self.assertEqual(ClassifierController._encode_time_of_day("23:00"), 3)  # night

    def test_encode_season(self):
        """Test season encoding"""
        self.assertEqual(ClassifierController._encode_season("spring"), 0)
        self.assertEqual(ClassifierController._encode_season("summer"), 1)
        self.assertEqual(ClassifierController._encode_season("autumn"), 2)
        self.assertEqual(ClassifierController._encode_season("winter"), 3)

    @patch('os.makedirs')
    @patch('builtins.open', new_callable=unittest.mock.mock_open)
    def test_deploy_classifier(self, mock_open, mock_makedirs):
        """Test classifier deployment"""
        test_data = b'classifier_binary_data'
        ClassifierController.deploy(test_data)
        mock_makedirs.assert_called_once_with("model", exist_ok=True)
        mock_open.assert_called_once_with("model/classifier.sav", "wb")


class TestProductionSystemIO(unittest.TestCase):
    """Test cases for ProductionSystemIO"""

    def test_singleton_instance(self):
        """Test that ProductionSystemIO is a singleton"""
        instance1 = ProductionSystemIO.get_instance()
        instance2 = ProductionSystemIO.get_instance()
        self.assertIs(instance1, instance2)

    def test_receive_prepared_session(self):
        """Test conversion of JSON to PreparedSession object"""
        test_json = {
            'UUID': '550e8400-e29b-41d4-a716-446655440000',
            'meanGenPower': 2.5,
            'solarShare': 0.65,
            'dT_target': 2.0,
            'dT_out': -5.0,
            'n_target_temp_changes': 3,
            'timeOfDay': '14:30',
            'daySeason': 'summer',
            'label': None
        }
        
        prepared_session = ProductionSystemIO._receive_prepared_session(test_json)
        
        self.assertEqual(prepared_session.UUID, test_json['UUID'])
        self.assertEqual(prepared_session.meanGenPower, test_json['meanGenPower'])
        self.assertEqual(prepared_session.solarShare, test_json['solarShare'])
        self.assertEqual(prepared_session.timeOfDay, test_json['timeOfDay'])
        self.assertEqual(prepared_session.daySeason, test_json['daySeason'])


class TestConfigurationParameters(unittest.TestCase):
    """Test cases for ConfigurationParameters"""

    @patch('production_system_io.ProductionSystemIO.get_instance')
    def test_get_config_param(self, mock_get_instance):
        """Test loading configuration parameters"""
        mock_io = Mock()
        mock_io.get_initial_configuration.return_value = {
            'service_flag': True,
            'label_to_both_systems': 10,
            'label_only_to_client': 20
        }
        mock_get_instance.return_value = mock_io
        
        ConfigurationParameters.get_config_param()
        
        self.assertTrue(ConfigurationParameters.service_flag)
        self.assertEqual(ConfigurationParameters.label_to_both_systems, 10)
        self.assertEqual(ConfigurationParameters.label_only_to_client, 20)


def run_integration_test():
    """
    Integration test that simulates the full production workflow.
    This requires the system to be properly configured and running.
    """
    import requests
    import uuid
    
    print("\n=== Production System Integration Test ===\n")
    
    # Test configuration
    prod_sys_url = "http://192.168.140.143:8005/ProductionSystem"
    
    # Test 1: Send a prepared session
    print("Test 1: Sending prepared session...")
    test_session = {
        "content": "prepared_session",
        "UUID": str(uuid.uuid4()),
        "meanGenPower": 2.5,
        "solarShare": 0.65,
        "dT_target": 2.0,
        "dT_out": -5.0,
        "n_target_temp_changes": 3,
        "timeOfDay": "14:30",
        "daySeason": "summer",
        "label": None
    }
    
    try:
        response = requests.post(prod_sys_url, json=test_session, timeout=10)
        print(f"Response: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\nIntegration test completed.")


if __name__ == '__main__':
    # Run unit tests
    print("Running Production System Unit Tests...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Optionally run integration test
    # Uncomment the line below to run integration tests
    # run_integration_test()