"""
Module: classifier_controller.py

This module contains the implementation of the ClassifierController class.

Classes:
- ClassifierController: Controller class to manage the classifier.
"""

import joblib
import sys
import os

# Add parent directory to path to import from other systems
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from preparation_system.prepared_session import PreparedSession
except ImportError:
    # If the import fails, create a local PreparedSession class
    from dataclasses import dataclass
    from typing import Optional
    
    @dataclass
    class PreparedSession:
        UUID: str
        meanGenPower: float
        solarShare: float
        dT_target: float
        dT_out: float
        n_target_temp_changes: int
        timeOfDay: str
        daySeason: str
        label: Optional[str] = None

try:
    from evaluation_system.label import Label
except ImportError:
    # If the import fails, create a local Label class
    class Label:
        def __init__(self, uuid, anomalous, label_type):
            self._uuid = uuid
            self._anomalous = anomalous
            self._label_type = label_type
        
        def get_uuid(self):
            return self._uuid
        
        def get_anomalous(self):
            return self._anomalous
        
        def get_label_type(self):
            return self._label_type


class ClassifierController:
    """
    Controller class to manage the classifier.

    Attributes:
    - _classifier: The classifier object used for classification.
    """

    def __init__(self):
        """Initialize the ClassifierController with no classifier loaded."""
        self._classifier = None

    def classify(self, prepared_session: PreparedSession):
        """
        Classify the provided PreparedSession using the loaded classifier.

        Parameters:
        - prepared_session (PreparedSession): The PreparedSession to be classified.

        Returns:
        - Label: A Label object containing the predicted label for the provided session.
        """
        if self._classifier is None:
            self._classifier = joblib.load("model/classifier.sav")

        # Extract features from PreparedSession
        features = [[
            prepared_session.meanGenPower,
            prepared_session.solarShare,
            prepared_session.dT_target,
            prepared_session.dT_out,
            prepared_session.n_target_temp_changes,
            self._encode_time_of_day(prepared_session.timeOfDay),
            self._encode_season(prepared_session.daySeason)
        ]]

        # Predict label (0, 1, or 2 for Off, LowPower, HighPower)
        label_value = self._classifier.predict(features)
        
        # Create Label object with classifier type (label_type=0 for classifier)
        label = Label(
            uuid=prepared_session.UUID,
            anomalous=int(label_value[0]),
            label_type=0
        )
        return label

    @staticmethod
    def _encode_time_of_day(time_str: str) -> int:
        """
        Encode time of day string to integer.
        
        Parameters:
        - time_str (str): Time in format "HH:MM"
        
        Returns:
        - int: Encoded value (0: morning, 1: afternoon, 2: evening, 3: night)
        """
        hour = int(time_str.split(':')[0])
        if 6 <= hour < 12:
            return 0  # morning
        elif 12 <= hour < 18:
            return 1  # afternoon
        elif 18 <= hour < 22:
            return 2  # evening
        else:
            return 3  # night

    @staticmethod
    def _encode_season(season: str) -> int:
        """
        Encode season string to integer.
        
        Parameters:
        - season (str): Season name
        
        Returns:
        - int: Encoded value (0: spring, 1: summer, 2: autumn, 3: winter)
        """
        season_map = {
            'spring': 0,
            'summer': 1,
            'autumn': 2,
            'winter': 3
        }
        return season_map.get(season.lower(), 0)

    @staticmethod
    def deploy(classifier_binary):
        """
        Deploy the provided classifier.
        This function saves the classifier to the file 'classifier.sav' in the 'model' directory.

        Parameters:
        - classifier_binary: The binary classifier data to be saved.
        """
        os.makedirs("model", exist_ok=True)
        with open("model/classifier.sav", "wb") as f:
            f.write(classifier_binary)
