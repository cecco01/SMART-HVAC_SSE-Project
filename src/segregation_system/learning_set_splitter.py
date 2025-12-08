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
        """
        Genera learning sets nel formato Development System.
        
        OUTPUT:
        {
          "training_set": {
            "features": [[f1, f2, ..., f7], ...],
            "labels": [label1, label2, ...]
          },
          "validation_set": {...},
          "test_set": {...}
        }
        
        Ordine features:
        0. meanGenPower
        1. solarShare
        2. deltaT_target
        3. deltaT_out
        4. numTargetTempChanges
        5. timeOfDay (number)
        6. daySeason (number)
        """
        if not sessions:
            return {
                "training_set": {"features": [], "labels": []},
                "validation_set": {"features": [], "labels": []},
                "test_set": {"features": [], "labels": []}
            }

        sessions = list(sessions)
        random.shuffle(sessions)

        n = len(sessions)
        n_train = int(config.train_ratio * n)
        n_val = int(config.val_ratio * n)

        train_sessions = sessions[:n_train]
        val_sessions = sessions[n_train:n_train + n_val]
        test_sessions = sessions[n_train + n_val:]

        def sessions_to_dataset(session_list):
            """
            Converte lista di sessioni in formato Development System.
            """
            features = []
            labels = []
            
            for s in session_list:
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
                features.append(feature_vector)
                labels.append(int(s.get("label", 0)))
            
            return {
                "features": features,
                "labels": labels
            }

        return {
            "training_set": sessions_to_dataset(train_sessions),
            "validation_set": sessions_to_dataset(val_sessions),
            "test_set": sessions_to_dataset(test_sessions)
        }