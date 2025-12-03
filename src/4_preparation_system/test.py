from flask import Flask, request, jsonify
from flask_restful import Resource, Api
import requests
import os
import sys

# per importare i moduli locali anche lanciando "python test.py"
CURRENT_DIR = os.path.dirname(__file__)
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from ingestion_system_orchestrator import IngestionSystemOrchestrator

app = Flask(__name__)
api = Api(app)

orchestrator = IngestionSystemOrchestrator()


class Preparation(Resource):
    def post(self):
        # JSON grezzo ricevuto dal sistema precedente (Segregation)
        input_json = request.get_json(force=True)

        # esegue tutto il flusso: check, correzione, feature extraction
        prepared_session = orchestrator.run(input_json)

        # aggiunge la prepared session al messaggio
        input_json["prepared_session"] = prepared_session.to_json()

        # inoltra il messaggio al sistema successivo (Ingestion System)
        # stessa URL che avevi nel file originale
        try:
            requests.post("http://localhost:8085/", json=input_json)
        except Exception as e:
            # in produzione si loggherebbe l'errore; per ora lo stampiamo
            print(f"[PreparationSystem] Error forwarding to Ingestion System: {e}")

        # risposta HTTP
        return jsonify(input_json), 201


api.add_resource(Preparation, "/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8084, debug=True)
