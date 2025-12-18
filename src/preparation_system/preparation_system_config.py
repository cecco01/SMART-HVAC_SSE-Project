import json

from preparation_system_json_io import PreparationSystemJsonIO


class PreparationSystemConfig:
    """Classe di configurazione per il Preparation System."""
    
    def __init__(self, json_path: str):
        # Leggo   i dati di configurazione dal file JSON specificato
        with open(json_path, 'r') as file:
            json_data = json.load(file)

        # POi leggo i dati di configurazione globale da un file JSON globale separato
        with open("../global_configuration.json", 'r') as f:
            global_config_data = json.load(f)

        # Ottiene un'istanza di PreparationSystemJsonIO per la validazione JSON
        preparation_system_json_io = PreparationSystemJsonIO.get_instance()

        # Valida i dati JSON,  rispetto allo schema di configurazione del Preparation System
        preparation_system_json_io.validate_json(json_data, "./schemas/preparation_system_config_schema.json")

        # Estrae i parametri rilevanti dai dati JSON per la configurazione del Preparation System
        self.development_phase = json_data.get('development_phase')

        # Flag per indicare se la comunicazione con Service Class è abilitata
        self.service_flag = json_data.get('service_flag')
        
        # Estrae i parametri di configurazione del Preparation System dalla configurazione globale
        self.preparation_ip = global_config_data['Preparation System']['ip']
        self.preparation_port = global_config_data['Preparation System']['port']

        # Estrae i parametri di configurazione del Segregation System dalla configurazione globale
        self.segregation_ip = global_config_data['Segregation System']['ip']
        self.segregation_port = global_config_data['Segregation System']['port']

        # Estrae i parametri di configurazione del Production System dalla configurazione globale
        self.production_ip = global_config_data['Production System']['ip']
        self.production_port = global_config_data['Production System']['port']
