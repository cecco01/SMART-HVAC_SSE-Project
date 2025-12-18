"""
Module: configuration_parameters.py

This module contains the ConfigurationParameters class, which is responsible for managing
and retrieving configuration parameters from the production system.

Classes:
- ConfigurationParameters: Class for Configuration Parameters.
"""

import sys
import os

# Add current directory to path for local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class ConfigurationParameters:
    """
    Class to manage Configuration Parameters.

    This class is responsible for managing and retrieving configuration parameters
    from the production system.

    """

    evaluation_phase = None
    service_flag = None

    @staticmethod
    def get_config_param():
        """
        Get Configuration Parameters from the configuration file.

        Returns:
        dict: Configuration parameters retrieved from the file 'config_params.json'.
        """
        # Import here to avoid circular dependency
        from production_system_io import ProductionSystemIO
        
        prod_sys_io = ProductionSystemIO.get_instance()
        config = prod_sys_io.get_initial_configuration()

        ConfigurationParameters.evaluation_phase = config['evaluation_phase']
        ConfigurationParameters.service_flag = config['service_flag']
