# ------------------------------------------------------------
# test.py
# ------------------------------------------------------------
# Questo è il microservizio Flask del PREPARATION SYSTEM.
#
# Flusso:
#   - Riceve via POST un raw JSON
#   - Passa il JSON all'IngestionSystemOrchestrator
#   - Ottiene una PreparedSession
#   - Inserisce la prepared session nel messaggio
#   - Invia il messaggio al sistema successivo (Ingestion System)
# ------------------------------------------------------------

from flask import Flask, request, jsonify
from flask_restful import Resource, Api
import requests
import sys
import os

# Assicuriamo che Python trovi i moduli locali
CURRENT_DIR = os.path.dirname(__file__)
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from ingestion_system_orchestrator import IngestionSystemOrchestrator

app = Flask(__name__)
api = Api(app)

# Istanziamo l'orchestrator
orchestrator = IngestionSystemOrchestrator()


class Preparation(Resource):
    def post(self):
        # JSON grezzo ricevuto dal sistema precedente
        raw_record = request.get_json(force=True)

        # Passiamo il raw JSON all'orchestrator → otteniamo PreparedSession
        prepared = orchestrator.run(raw_record)

        # Inseriamo la prepared session nel messaggio
        raw_record["prepared_session"] = prepared.to_json()

        # Invia il messaggio al sistema successivo
        try:
            requests.post("http://IP_INGESTION_SYSTEM:8085/", json=raw_record) #!!!SOSTITUIRE http://IP_INGESTION_SYSTEM:8085/ con l’IP reale del pc del che sta eseguendo 5_ingestion_system
        except Exception as e:
            print("[Preparation System] Errore inoltro →", e)

        # Risposta HTTP al chiamante
        return jsonify(raw_record), 201


api.add_resource(Preparation, "/")


if __name__ == "__main__":
    # host="0.0.0.0" è fondamentale per testare su 5 PC
    app.run(host="0.0.0.0", port=8084, debug=True)
