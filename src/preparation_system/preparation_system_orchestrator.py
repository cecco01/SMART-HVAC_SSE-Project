"""
Orchestrator del Preparation System

Questo modulo orchestra la preparazione delle sessioni grezze ricevute dal Ingestion System.
Elabora i dati grezzi attraverso:
1. Ricezione di sessioni grezze via endpoint REST
2. Riempimento dei campioni mancanti
3. Correzione degli outlier
4. Estrazione delle feature
5. Invio delle sessioni preparate al Segregation System (fase di sviluppo)
   o al Production System (fase di produzione)
"""

import time
from threading import Thread

from preparation_system_config import PreparationSystemConfig
from preparation_system_json_io import PreparationSystemJsonIO
from raw_session import RawSessionData


class PreparationSystemOrchestrator:
    """
    Controller per il Preparation System.
    Gestisce il flusso dei dati dall'ingestion verso segregation o production.
    """
    
    def __init__(self):
        """Inizializza il Controller del Preparation System con configurazione e gestore I/O."""
        # Inizializza la configurazione
        self.__config = PreparationSystemConfig("./config/preparation_system_config.json")
        
        # Ottiene l'istanza singleton del gestore I/O JSON
        self.__json_io = PreparationSystemJsonIO.get_instance()

    def get_config(self):
        """Metodo getter per la configurazione del Preparation System."""
        return self.__config

    def set_config(self, config):
        """Metodo setter per la configurazione del Preparation System."""
        self.__config = config

    def run(self) -> None:
        """
        Metodo run principale per avviare il Controller del Preparation System.
        Avvia il server Flask ed elabora le sessioni grezze in arrivo.
        """
        print("=" * 60)
        print("PREPARATION SYSTEM STARTED")
        print("=" * 60)
        print(f"IP: {self.__config.preparation_ip}")
        print(f"Port: {self.__config.preparation_port}")
        print(f"Development Phase: {self.__config.development_phase}")
        print("=" * 60)

        # Avvia il thread del server Flask per ascoltare le sessioni grezze in arrivo
        listener = Thread(
            target=self.__json_io.listener,
            args=(self.__config.preparation_ip, self.__config.preparation_port)
        )
        listener.daemon = True
        listener.start()

        # Loop di elaborazione principale
        while True:
            # Attende una sessione grezza dalla coda
            raw_session_json = self.__json_io.recv_raw_session()
            uuid = raw_session_json.get('uuid', 'UNKNOWN')
            
            if self.__config.service_flag:
                print("Invia 'Start' alla Service Class")
                self.__json_io.send_timestamp(time.time(), "start")

            
            print(f"\n{'='*60}")
            print(f"SESSIONE GREZZA RICEVUTA - UUID: {uuid}")
            print(f"{'='*60}")

            try:
                # Analizza la sessione grezza
                raw_session = RawSessionData.from_json(raw_session_json)
                print(f"Sessione grezza analizzata")


                print(f"  Sensors: {len(raw_session.sensors)}, "
                      f"Relay: {len(raw_session.relay)}, "
                      f"HVAC: {len(raw_session.hvac)}")

                # Step 3: Fill missing samples
                raw_session.fill_missing_samples()
                print(f"Campioni mancanti riempiti")

                # Step 4: Correct outliers
                raw_session.correct_outliers()
                print(f"Outlier corretti")

                # Step 5: Extract features
                prepared_session = raw_session.extract_features()
                print(f"Feature estratte")
                print(f"  - meanGenPower: {prepared_session.meanGenPower:.2f}")
                print(f"  - solarShare: {prepared_session.solarShare:.2f}")
                print(f"  - dT_target: {prepared_session.dT_target:.2f}")
                print(f"  - dT_out: {prepared_session.dT_out:.2f}")
                print(f"  - n_target_temp_changes: {prepared_session.n_target_temp_changes}")
                print(f"  - timeOfDay: {prepared_session.timeOfDay}")
                print(f"  - daySeason: {prepared_session.daySeason}")
                print(f"  - label: {prepared_session.label}")

                # Step 6: Send to appropriate system based on development_phase flag
                if self.__config.development_phase:
                    # Development phase: send to Segregation System
                    print(f"\n→ Invio al SISTEMA DI SEGREGATION (Fase di Sviluppo)")
                    self.__json_io.send_prepared_session(
                        prepared_session,
                        self.__config.segregation_ip,
                        self.__config.segregation_port,
                        "SegregationSystem"
                    )
                else:
                    # Production phase: send to Production System
                    print(f"\n→ Invio al SISTEMA DI PRODUCTION (Fase di Produzione)")
                    self.__json_io.send_prepared_session(
                        prepared_session,
                        self.__config.production_ip,
                        self.__config.production_port,
                        "ProductionSystem"
                    )

                print(f"SESSIONE PREPARATA INVIATA CON SUCCESSO")
                print(f"{'='*60}\n")

            except Exception as e:
                print(f"ERRORE NELL'ELABORAZIONE DELLA SESSIONE: {e}")
                print(f"{'='*60}\n")
                import traceback
                traceback.print_exc()
            finally:
                if self.__config.service_flag:
                    print("Invia 'End' alla Service Class")
                    self.__json_io.send_timestamp(time.time(), "end")


if __name__ == '__main__':
    controller = PreparationSystemOrchestrator()
    controller.run()
