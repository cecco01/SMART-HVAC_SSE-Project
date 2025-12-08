# segregation_system_json_io.py
# segregation_system_json_io.py

import os
import json
import queue
from typing import Optional

import requests
from flask import Flask, request
from flask_restful import Api, Resource

from segregation_system_configuration import SegregationSystemConfiguration
from json_based_io import JsonBasedIO

# -----------------------------------------------------------------------------
# Flask app & API (condivisi)
# -----------------------------------------------------------------------------

app = Flask(__name__)
api = Api(app)


# -----------------------------------------------------------------------------
# Manager principale: gestisce la coda e la comunicazione con gli altri sistemi
# -----------------------------------------------------------------------------

class SegregationSystemJsonIO:
    """
    Questo oggetto è il "ponte" tra la rete e il tuo Segregation System.

    - Espone un endpoint REST /SegregationSystem (tramite la Resource sotto).
    - Tiene una queue di prepared session interne (già convertite nel formato HVAC).
    - Invia i learning set al Development System via HTTP.
    """

    _instance: Optional["SegregationSystemJsonIO"] = None

    def __init__(self,
                 config: SegregationSystemConfiguration,
                 json_helper: Optional[JsonBasedIO] = None) -> None:
        # Config globale (IP/porte)
        self._config = config

        # Helper per conversioni/validazioni interne
        self._json_helper = json_helper if json_helper is not None else JsonBasedIO()

        # Coda per le prepared session convertite (pronte per il controller)
        self._prepared_session_queue: "queue.Queue[dict]" = queue.Queue()

        # Cartella dati locale (per eventuali backup JSON)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self._data_dir = os.path.join(base_dir, "data")
        os.makedirs(self._data_dir, exist_ok=True)

    # -------------------------------------------------------------------------
    # Singleton
    # -------------------------------------------------------------------------
    @classmethod
    def get_instance(cls,
                     config: Optional[SegregationSystemConfiguration] = None,
                     json_helper: Optional[JsonBasedIO] = None) -> "SegregationSystemJsonIO":
        """
        Restituisce l'unica istanza globale. Al primo giro richiede la config.
        """
        if cls._instance is None:
            if config is None:
                raise ValueError(
                    "SegregationSystemJsonIO.get_instance() deve ricevere una "
                    "SegregationSystemConfiguration la prima volta."
                )
            cls._instance = SegregationSystemJsonIO(config, json_helper)
        return cls._instance

    # -------------------------------------------------------------------------
    # Metodi usati dalla Resource Flask
    # -------------------------------------------------------------------------
    def enqueue_prepared_session_from_external(self, external_prep_session: dict) -> None:
        """
        Chiamato dalla Resource Flask quando arriva una prepared session da Preparation.

        - external_prep_session: JSON così come inviato dal Preparation System.
        - Conversione in formato interno HVAC tramite JsonBasedIO.
        - Inserimento nella queue per il controller.
        """
        # Se in json_based_io.py hai un metodo pubblico per la conversione, usa quello:
        #   internal = self._json_helper.convert_prepared_session(external_prep_session)
        # Altrimenti puoi usare direttamente il metodo "privato" che hai già:
        internal = self._json_helper._convert_preparation_to_internal(external_prep_session)  # type: ignore

        # (Opzionale) potresti validare qui con lo schema interno prepared_session_schema.json
        # usando i metodi che hai già in JsonBasedIO.

        self._prepared_session_queue.put(internal)
        print("[Segregation] Received and enqueued one prepared session.")

    # -------------------------------------------------------------------------
    # API per il controller
    # -------------------------------------------------------------------------
    def recv_prepared_session(self, block: bool = True, timeout: Optional[float] = None) -> Optional[dict]:
        """
        Restituisce la prossima prepared session convertita.
        Se block=True, si blocca finché non ne arriva una.
        """
        try:
            session = self._prepared_session_queue.get(block=block, timeout=timeout)
            return session
        except queue.Empty:
            return None

    def send_learning_sets(self, learning_sets: dict) -> None:
        """
        Invia i learning set al Development System via HTTP.
        Inoltre salva una copia locale in data/learning_sets.json per debug.
        """
        # Salvataggio locale (backup, utile per debug)
        backup_path = os.path.join(self._data_dir, "learning_sets.json")
        try:
            with open(backup_path, "w", encoding="utf-8") as f:
                json.dump(learning_sets, f, indent=2)
            print(f"[Segregation] Learning sets salvati in {backup_path}")
        except Exception as e:
            print(f"[Segregation] WARNING: impossibile salvare learning_sets.json: {e}")

        # Costruzione endpoint del Development System
        dev_ip = self._config.development_ip
        dev_port = self._config.development_port
        endpoint = f"http://{dev_ip}:{dev_port}/DevelopmentSystem"

        try:
            response = requests.post(endpoint, json=learning_sets, timeout=10)
            print(f"[Segregation] Learning sets inviati a {endpoint}, status = {response.status_code}")
        except Exception as e:
            print(f"[Segregation] ERRORE nell'invio dei learning set al Development System: {e}")

    # -------------------------------------------------------------------------
    # Listener Flask
    # -------------------------------------------------------------------------
    def start_flask_listener(self) -> None:
        """
        Avvia il server Flask sul path /SegregationSystem.
        Usa IP e porta definiti in SegregationSystemConfiguration.
        """
        # Registriamo la Resource una volta sola
        api.add_resource(SegregationSystemEndpoint, "/SegregationSystem")

        ip = self._config.segregation_ip
        port = self._config.segregation_port

        print(f"[Segregation] Flask listener starting on {ip}:{port} at /SegregationSystem")
        # threaded=True come negli altri sistemi
        app.run(host=ip, port=port, debug=False, threaded=True)


# -----------------------------------------------------------------------------
# Resource Flask: riceve la POST da Preparation e delega al manager
# -----------------------------------------------------------------------------

class SegregationSystemEndpoint(Resource):
    """
    Endpoint REST:
        POST /SegregationSystem

    Body: prepared session generata dal Preparation System (formato esterno).
    """

    def post(self):
        try:
            external_prep_session = request.get_json(force=True)
        except Exception:
            return {"error": "Invalid JSON body"}, 400

        manager = SegregationSystemJsonIO.get_instance()
        manager.enqueue_prepared_session_from_external(external_prep_session)

        return {"status": "OK"}, 201
