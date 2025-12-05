"""
Module: configuration_parameters.py
Author: Francesco Barcherini

Classes:
    ConfigurationParameters: static class to hold configuration parameters
"""
import json
import jsonschema


class ConfigurationParameters:
    """
    This class is used to represent the configuration parameters of the Evaluation System.
    """
    MAX_CONSECUTIVE_ERRORS = None
    MAX_ERRORS = None
    MIN_LABELS = None
    SERVICE_FLAG = None
    EVALUATION_IP = None
    EVALUATION_PORT = None
    MESSAGING_IP = None
    MESSAGING_PORT = None
    SERVICE_IP = None
    SERVICE_PORT = None

    @staticmethod
    def get_json(json_path, json_schema_path):
        """
        This method is used to get a json file and validate it with a schema
        :param
            json_path: path of the json file
        :param
            json_schema_path: path of the schema file
        :return:
            json_data: data contained in the json file
        """
        with open(json_path, 'r', encoding='utf-8') as json_file:
            json_data = json.load(json_file)

        with open(json_schema_path, 'r', encoding='utf-8') as schema_file:
            schema_data = json.load(schema_file)

        jsonschema.validate(instance=json_data, schema=schema_data)

        return json_data

    @staticmethod
    def initialize_config_params():
        """
        This method is used to initialize the configuration parameters. It's a static method
        and all the attributes initialized are static.
        """
        # Retrieve configuration parameters from json files
        json_params = ConfigurationParameters.get_json(
            "./configuration/eval_config_params.json",
            "./schemas/eval_config_schema.json"
        )
        json_global_params = ConfigurationParameters.get_json(
            "../global_configuration_local.json",
            "../global_configuration_schema.json"
        )

        ConfigurationParameters.MAX_ERRORS = json_params['MAX_ERRORS']
        ConfigurationParameters.MAX_CONSECUTIVE_ERRORS = json_params['MAX_CONSECUTIVE_ERRORS']
        ConfigurationParameters.MIN_LABELS = json_params['MIN_LABELS']
        ConfigurationParameters.SERVICE_FLAG = json_params['SERVICE_FLAG']
        ConfigurationParameters.EVALUATION_IP = json_global_params['Evaluation System']['ip']
        ConfigurationParameters.EVALUATION_PORT = json_global_params['Evaluation System']['port']
        ConfigurationParameters.MESSAGING_IP = json_global_params['Messaging System']['ip']
        ConfigurationParameters.MESSAGING_PORT = json_global_params['Messaging System']['port']
        ConfigurationParameters.SERVICE_IP = json_global_params['Service Class']['ip']
        ConfigurationParameters.SERVICE_PORT = json_global_params['Service Class']['port']
