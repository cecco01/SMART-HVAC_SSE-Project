"""
Module: configuration_parameters.py
Author: Antonio Ciociola

Classes:
    ConfigurationParameters: static class to hold configuration parameters
"""
from development_system.development_json_io import DevelopmentJsonIO


class ConfigurationParameters:
    """
    This class is used to represent the configuration parameters of the Development System.
    """
    SERVICE_FLAG = None
    DEVELOPMENT_IP = None
    DEVELOPMENT_PORT = None
    PRODUCTION_IP = None
    PRODUCTION_PORT = None
    MESSAGING_IP = None
    MESSAGING_PORT = None

    @staticmethod
    def initialize_config_params():
        """
        This method is used to initialize the configuration parameters. It's a static method
        and all the attributes initialized are static.
        """
        dev_sys_io = DevelopmentJsonIO.get_instance()
        json_params, json_global_params = dev_sys_io.recv_config_params()

        ConfigurationParameters.SERVICE_FLAG = json_params['SERVICE_FLAG']
        ConfigurationParameters.DEVELOPMENT_IP = json_global_params['Development System']['ip']
        ConfigurationParameters.DEVELOPMENT_PORT = json_global_params['Development System']['port']
        print(ConfigurationParameters.DEVELOPMENT_IP)
        print(ConfigurationParameters.DEVELOPMENT_PORT)
        ConfigurationParameters.PRODUCTION_IP = json_global_params['Production System']['ip']
        ConfigurationParameters.PRODUCTION_PORT = json_global_params['Production System']['port']
        ConfigurationParameters.MESSAGING_IP = json_global_params['Messaging System']['ip']
        ConfigurationParameters.MESSAGING_PORT = json_global_params['Messaging System']['port']

