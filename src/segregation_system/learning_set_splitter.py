# learning_set_splitter.py (CORRETTO)

import random


class LearningSetSplitter:
    """
    Splits Smart HVAC prepared sessions into Training / Validation / Test
    and builds the learning set structure.
    
    CORRETTO per compatibilità con Development System:
    - Output formato: {training_set, validation_set, test_set}
    - Ogni set contiene: {features: [[...]], labels: [...]}
    - Features sono array di 7 numeri
    """

    def generate_learning_sets(self, sessions, config):
        print("\n[LS_SPLITTER] --- INIZIO GENERAZIONE LEARNING SETS ---")

        """
        Genera learning sets nel formato Development System.
        """

        if not sessions:
            print("[LS_SPLITTER] Nessuna sessione ricevuta. Ritorno set vuoti.")
            return {
                "training_set": {"features": [], "labels": []},
                "validation_set": {"features": [], "labels": []},
                "test_set": {"features": [], "labels": []}
            }

        print(f"[LS_SPLITTER] Numero totale sessioni in input: {len(sessions)}")

        sessions = list(sessions)
        random.shuffle(sessions)
        print("[LS_SPLITTER] Sessioni mescolate (random.shuffle).")

        n = len(sessions)
        n_train = int(config.train_ratio * n)
        n_val = int(config.val_ratio * n)
        print(f"[LS_SPLITTER] split: train={n_train}, val={n_val}, test={n - n_train - n_val}")

        train_sessions = sessions[:n_train]
        val_sessions = sessions[n_train:n_train + n_val]
        test_sessions = sessions[n_train + n_val:]

        print(f"[LS_SPLITTER] Training set size   = {len(train_sessions)}")
        print(f"[LS_SPLITTER] Validation set size = {len(val_sessions)}")
        print(f"[LS_SPLITTER] Test set size       = {len(test_sessions)}")

        def sessions_to_dataset(session_list):
            """
            Converte lista di sessioni in formato Development System.
            """
            print(f"[LS_SPLITTER] Converto {len(session_list)} sessioni in dataset (features + labels)...")

            features = []
            labels = []
            
            for idx, s in enumerate(session_list):
                print(f"[LS_SPLITTER]   - Elaboro sessione #{idx} (UUID={s.get('UUID')})")

                # Estrai le 7 feature nell'ordine corretto
                feature_vector = [
                    s.get("meanGenPower", 0.0),
                    s.get("solarShare", 0.0),
                    s.get("deltaT_target", 0.0),
                    s.get("deltaT_out", 0.0),
                    float(s.get("numTargetTempChanges", 0)),
                    float(s.get("timeOfDay", 0)),
                    float(s.get("daySeason", 0))
                ]

                print(f"[LS_SPLITTER]     Features estratte: {feature_vector}")

                features.append(feature_vector)
                labels.append(int(s.get("label", 0)))

            print("[LS_SPLITTER] Conversione completata.")
            print(f"[LS_SPLITTER] -> Totale features: {len(features)}, labels: {len(labels)}")

            return {
                "features": features,
                "labels": labels
            }

        result = {
            "training_set": sessions_to_dataset(train_sessions),
            "validation_set": sessions_to_dataset(val_sessions),
            "test_set": sessions_to_dataset(test_sessions)
        }

        print("[LS_SPLITTER] ✔ Learning sets creati con successo.")
        print("[LS_SPLITTER] --- FINE GENERAZIONE LEARNING SETS ---\n")

        return result
