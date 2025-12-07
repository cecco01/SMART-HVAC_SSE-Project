"""
Module: classifier_controller.py

This module contains the implementation of the ClassifierController class.

Classes:
- ClassifierController: Controller class to manage the classifier.
"""

import joblib
import sys
import os
import io

# Add parent directory to path to import from other systems
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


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

class Label:
    def __init__(self, uuid, power_level, expert):
        self._uuid = uuid
        self._power_level = power_level
        self._expert = expert
    
    def get_uuid(self):
        return self._uuid
    
    def get_power_level(self):
        return self._power_level
    
    def get_expert(self):
        return self._expert


class ClassifierController:
    """
    Controller class to manage the classifier.

    Attributes:
    - _classifier: The classifier object used for classification (loaded in memory).
    """

    # Class-level attribute to store the deployed classifier in memory
    _deployed_classifier = None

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
        # Load classifier from memory (deployed via network) or fall back to file
        if ClassifierController._deployed_classifier is not None:
            self._classifier = ClassifierController._deployed_classifier
        elif self._classifier is None:
            # Fallback: load from file if no classifier was deployed via network
            self._classifier = joblib.load("model/classifier.sav")

        # Extract features from PreparedSession
        features = [[
            prepared_session.meanGenPower,
            prepared_session.solarShare,
            prepared_session.dT_target,
            prepared_session.dT_out,
            prepared_session.n_target_temp_changes,
            prepared_session.timeOfDay,
            prepared_session.daySeason
        ]]

        # Handle both dict format (from development_system) and direct classifier
        if isinstance(self._classifier, dict):
            # Development system format: {'model': classifier, 'scaler': scaler, ...}
            model = self._classifier['model']
            scaler = self._classifier['scaler']
            
            # Scale features using the scaler from development system
            import numpy as np
            features_scaled = scaler.transform(np.array(features))
            
            # Predict label (0, 1, or 2 for Off, LowPower, HighPower)
            label_value = model.predict(features_scaled)
        else:
            # Direct classifier (for backward compatibility or testing)
            label_value = self._classifier.predict(features)
        
        # Create Label object with classifier type (expert=0 for classifier)
        label = Label(
            uuid=prepared_session.UUID,
            power_level=int(label_value[0]),
            expert=0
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
        Deploy the provided classifier directly in memory (received over network).
        The classifier is loaded from binary data without saving to disk.

        Parameters:
        - classifier_binary: The binary classifier data received over the network.
        """
        # Load classifier directly from binary data into memory
        classifier_buffer = io.BytesIO(classifier_binary)
        loaded_data = joblib.load(classifier_buffer)
        
        # The development_system sends a dictionary with the structure:
        # {
        #     'num_layers': int,
        #     'num_neurons': int,
        #     'model': <trained classifier>,
        #     'scaler': <StandardScaler>
        # }
        # We need to extract the 'model' and 'scaler' from this dictionary
        if isinstance(loaded_data, dict):
            if 'model' in loaded_data and 'scaler' in loaded_data:
                # Store the entire dict so we have access to both model and scaler
                classifier = loaded_data
                print(f"Classifier loaded into memory from network ({len(classifier_binary)} bytes)")
                print(f"Model type: {type(loaded_data['model'])}")
                print(f"Scaler type: {type(loaded_data['scaler'])}")
            else:
                raise ValueError("Received dict does not contain 'model' and 'scaler' keys")
        else:
            # If it's not a dict, assume it's the classifier directly
            classifier = loaded_data
            print(f"Classifier loaded into memory from network ({len(classifier_binary)} bytes)")
            print(f"Classifier type: {type(classifier)}")
        
        # Store the classifier in memory at class level
        ClassifierController._deployed_classifier = classifier
        
        # Optional: Save to disk as backup
        os.makedirs("model", exist_ok=True)
        with open("model/classifier.sav", "wb") as f:
            f.write(classifier_binary)
