# learning_set_splitter.py

import random


class LearningSetSplitter:
    """
    Splits Smart HVAC prepared sessions into Training / Validation / Test
    and builds the learning set structure.
    """

    def generate_learning_sets(self, sessions, config):
        if not sessions:
            return {"uuid": 0, "sessions": []}

        sessions = list(sessions)
        random.shuffle(sessions)

        n = len(sessions)
        n_train = int(config.train_ratio * n)
        n_val = int(config.val_ratio * n)
        # remaining for test
        n_test = n - n_train - n_val

        train_sessions = sessions[:n_train]
        val_sessions = sessions[n_train:n_train + n_val]
        test_sessions = sessions[n_train + n_val:]

        def to_phase_list(raw_sessions, phase_name):
            return [{"phase": phase_name, "session": s} for s in raw_sessions]

        return {
            "uuid": 0,
            "sessions": (
                to_phase_list(train_sessions, "Training")
                + to_phase_list(val_sessions, "Validation")
                + to_phase_list(test_sessions, "Test")
            ),
        }
