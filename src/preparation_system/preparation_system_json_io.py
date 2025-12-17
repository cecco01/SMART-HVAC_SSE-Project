import json
import queue
import requests
from flask import request, Flask
import jsonschema
from flask_restful import Resource, Api
import time
from datetime import datetime

app = Flask(__name__)
api = Api(app)


class PreparationSystemJsonIO(Resource):
    """
    Gestisce le operazioni di I/O JSON per il Preparation System.
    Riceve sessioni grezze dal Ingestion System via endpoint REST.
    Invia sessioni preparate al Segregation System o Production System.
    """
    
    # Istanza singleton per PreparationSystemJsonIO
    instance = None

    def __init__(self):
        # Imposta la configurazione globale (IP e porta della Service Class)
        self._set_global_configuration()
        
        # Percorsi agli schemi JSON e coda per le sessioni grezze
        self.__raw_session_schema_path = "./schemas/raw_session_schema.json"
        self.__prepared_session_schema_path = "./schemas/prepared_session_schema.json"
        self.__raw_session_queue = queue.Queue()

    @staticmethod
    def get_instance():
        # Pattern singleton per assicurare che esista una sola istanza
        if PreparationSystemJsonIO.instance is None:
            PreparationSystemJsonIO.instance = PreparationSystemJsonIO()
        return PreparationSystemJsonIO.instance

    def send_prepared_session(self, prepared_session, ip, port, endpoint_name) -> None:
        """
        Invia i dati della sessione preparata al Segregation System o Production System.
        
        Args:
            prepared_session: Oggetto PreparedSession da inviare
            ip: Indirizzo IP del sistema target
            port: Porta del sistema target
            endpoint_name: Nome dell'endpoint (es. "SegregationSystem" o "ProductionSystem")
        """
        endpoint = f"http://{ip}:{port}/{endpoint_name}"
        prepared_session_json = prepared_session.to_json()
        
        try:
            response = requests.post(endpoint, json=prepared_session_json, timeout=10)
            if response.status_code == 200:
                print(f"Sessione preparata inviata con successo a {endpoint_name}")
            else:
                print(f"Avvertenza: Codice di stato {response.status_code} ricevuto da {endpoint_name}")
        except requests.RequestException as e:
            print(f"Errore nell'invio della sessione preparata a {endpoint_name}: {e}")


    def _set_global_configuration(self):
        """
        Questo metodo privato è utilizzato per impostare i parametri relativi a
        IP e porte della Service Class dalla configurazione globale.
        """
        try:
            with open("../global_configuration.json", 'r', encoding='utf_8') as configuration:
                json_content = json.load(configuration)
        except FileNotFoundError:
            # Prova a caricare la configurazione locale se quella globale non è trovata
            with open("../global_configuration_local.json", 'r', encoding='utf_8') as configuration:
                json_content = json.load(configuration)
        
        # Estrae i parametri di configurazione della Service Class
        self._service_class_ip = json_content["Service Class"]["ip"]
        self._service_class_port = json_content["Service Class"]["port"]


    def send_timestamp(self, timestamp, phase):
        """
        Invia un timestamp alla Service Class.

        Parametri:
        - timestamp (float): Il timestamp da inviare.
        - phase (str): La fase del sistema di produzione ('start' o 'end').
        """

        try:
            # Converte il timestamp in formato stringa ISO
            timestamp = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%dT%H:%M:%S.%f')
            
            endpoint = f"http://{self._service_class_ip}:{self._service_class_port}/service/log_timestamp"
            message = {
                'system': 'Preparation System',
                'phase': phase,
                'timestamp': timestamp
            }
            requests.post(endpoint, json=message, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"Errore nell'invio del timestamp: {e}")

    def post(self):
        """
        Riceve ed elabora i dati JSON inviati all'endpoint /PreparationSystem.
        Viene chiamato dal framework Flask quando viene ricevuta una richiesta POST.
        """
        data = request.get_json()
        
        try:
            # Valida la sessione grezza rispetto allo schema
            self.validate_json(data, self.__raw_session_schema_path)
            
            # Aggiunge la sessione grezza alla coda per l'elaborazione
            PreparationSystemJsonIO.get_instance().__raw_session_queue.put(data)
            return {'answer': 'ok'}, 200
                
        except jsonschema.ValidationError as e:
            print(f"Errore di validazione JSON: {e}")
            return {'answer': 'error_invalid_schema'}, 400
        except Exception as e:
            print(f"Errore nell'elaborazione della sessione grezza: {e}")
            return {'answer': 'error_processing'}, 500

    def validate_json(self, json_content, json_schema_path):
        """
        Valida il contenuto JSON rispetto allo schema JSON fornito.
        
        Args:
            json_content: Dati JSON da validare
            json_schema_path: Percorso al file schema JSON
        """
        with open(json_schema_path, 'r') as schema:
            json_schema = json.load(schema)
        jsonschema.validate(json_content, json_schema)

    def listener(self, ip, port):
        """
        Avvia l'applicazione Flask per ascoltare le richieste in arrivo.
        
        Args:
            ip: Indirizzo IP da associare
            port: Numero di porta su cui ascoltare
        """
        # Registra l'endpoint (assicurati che sia registrato prima di eseguire)
        api.add_resource(PreparationSystemJsonIO, '/PreparationSystem')
        # Impostato a 0.0.0.0 per ascoltare su tutte le interfacce di rete
        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

    def recv_raw_session(self):
        """
        Recupera una sessione grezza dalla coda (bloccante se la coda è vuota).
        
        Returns:
            dict: Dati JSON della sessione grezza
        """
        return PreparationSystemJsonIO.get_instance().__raw_session_queue.get(block=True)
