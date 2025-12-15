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

import time
from datetime import datetime

# -----------------------------------------------------------------------------
# Flask app & API (condivisi)
# -----------------------------------------------------------------------------

app = Flask(__name__)
api = Api(app)


class SegregationSystemJsonIO:
    """
    Ponte tra la rete e il Segregation System.

    - Espone un endpoint REST /SegregationSystem (tramite la Resource sotto).
    - Tiene una queue di prepared session interne (già convertite nel formato HVAC).
    - Invia i learning set al Development System via HTTP.
    - Invia (opzionale) la configurazione runtime al Messaging System (Service Class).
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

        print(f"[JSON_IO] SONO IN JsonIO E HO CREATO LA CARTELLA DATI: {self._data_dir}")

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
        Chiamato dalla Resource Flask quando arriva una prepared session dal Preparation System.

        - external_prep_session: JSON così come inviato dal Preparation System.
        - Conversione in formato interno HVAC tramite JsonBasedIO.
        - Inserimento nella queue per il controller.
        """
        print("\n[JSON_IO] --- POST /SegregationSystem RICEVUTA ---")
        print("[JSON_IO] SONO IN enqueue_prepared_session_from_external E STO CONVERTENDO LA SESSIONE ESTERNA.")

        # Conversione nel formato interno
        internal = self._json_helper._convert_preparation_to_internal(
            external_prep_session
        )  # type: ignore

        print("[JSON_IO] Sessione convertita nel formato interno HVAC.")
        print(f"[JSON_IO] UUID interno = {internal.get('UUID', 'UNKNOWN')}")

        # (Opzionale) potresti validare qui con lo schema interno prepared_session_schema.json

        self._prepared_session_queue.put(internal)
        print("[JSON_IO] Sessione aggiunta alla coda interna. Il controller potrà ora prelevarla.")

    # -------------------------------------------------------------------------
    # API per il controller
    # -------------------------------------------------------------------------
    def recv_prepared_session(
        self,
        block: bool = True,
        timeout: Optional[float] = None
    ) -> Optional[dict]:
        """
        Restituisce la prossima prepared session convertita.
        Se block=True, si blocca finché non ne arriva una.
        """
        try:
            print("\n[JSON_IO] SONO IN recv_prepared_session E STO ASPETTANDO UNA SESSIONE DALLA CODA...")
            session = self._prepared_session_queue.get(block=block, timeout=timeout)
            print("[JSON_IO] Ho estratto una prepared session dalla coda e la passo al controller.")
            return session
        except queue.Empty:
            print("[JSON_IO] Nessuna prepared session disponibile nella coda (queue.Empty).")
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
            print(f"[JSON_IO] Learning sets salvati localmente in {backup_path}")
        except Exception as e:
            print(f"[JSON_IO] WARNING: impossibile salvare learning_sets.json: {e}")

        # Costruzione endpoint del Development System
        dev_ip = self._config.development_ip
        dev_port = self._config.development_port
        endpoint = f"http://{dev_ip}:{dev_port}/DevelopmentSystem"

        print(f"[JSON_IO] SONO IN send_learning_sets E STO INVIANDO I LEARNING SETS A: {endpoint}")

        try:
            response = requests.post(endpoint, json=learning_sets, timeout=10)
            print(f"[JSON_IO] Risposta dal Development System: status = {response.status_code}")
        except Exception as e:
            print(f"[JSON_IO] ERRORE nell'invio dei learning set al Development System: {e}")

    def send_runtime_configuration_to_messaging(self, cfg_dict: dict, reason: str = "") -> None:
        """
        Invia al Messaging System (Service Class) una configurazione runtime
        del Segregation System, quando balancing o coverage non sono soddisfatti.

        Il Messaging System è raggiunto all'endpoint /MessagingSystem, come
        avviene nel Development System.
        """
        msg_ip = self._config.service_class_ip
        msg_port = self._config.service_class_port
        endpoint = f"http://{msg_ip}:{msg_port}/MessagingSystem"

        payload = {
            "source": "SegregationSystem",
            "action": "segregation_config",
            "reason": reason,
            "config": cfg_dict,
        }

        print(f"[JSON_IO] SONO IN send_runtime_configuration_to_messaging E STO INVIANDO LA CONFIGURAZIONE AL MESSAGING SYSTEM:")
        print(f"[JSON_IO] Endpoint = {endpoint}")
        print(f"[JSON_IO] Reason   = {reason}")

        try:
            response = requests.post(
                endpoint,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            print(f"[JSON_IO] Messaging System response status = {response.status_code}")
        except Exception as e:
            print(f"[JSON_IO] ERRORE nell'invio al Messaging System: {e}")
    
     def send_timestamp(self, timestamp: float, phase: str) -> None:
        """
        Send a timestamp to the Service Class.

        Parameters:
        - timestamp (float): The timestamp to be sent.
        - phase (str): The phase of the production system ('start' or 'end').
        """
        try:
            timestamp = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%dT%H:%M:%S.%f')
            endpoint = f"http://{self._config.service_class_ip}:{self._config.service_class_port}/service/log_timestamp"
            message = {
                'system': 'Segregation System',
                'phase': phase,
                'timestamp': timestamp
            }
            requests.post(endpoint, json=message, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"[JSON_IO] Error sending timestamp: {e}")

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

        print(f"[JSON_IO] SONO IN start_flask_listener E STO AVVIANDO FLASK SU {ip}:{port} → /SegregationSystem")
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
        print("\n[ENDPOINT] RICHIESTA HTTP RICEVUTA SU /SegregationSystem")
        try:
            external_prep_session = request.get_json(force=True)
        except Exception:
            print("[ENDPOINT] ERRORE: JSON non valido nella richiesta.")
            return {"error": "Invalid JSON body"}, 400

        manager = SegregationSystemJsonIO.get_instance()
        manager.enqueue_prepared_session_from_external(external_prep_session)

        print("[ENDPOINT] Ho delegato la prepared session al JsonIO. Rispondo 201 OK al Preparation System.")
        return {"status": "OK"}, 201
