"""
Module: training_orchestrator.py
Author: Antonio Ciociola

Classes:
    TrainingOrchestrator: class that handles training of the classifier
    
This module implements training for SMART HVAC classification:
- Input features: 7 features (mean_gen_power, solar_share, delta_T_target, 
  delta_T_out, num_temp_changes, time_of_day, day_season)
- Output: 3 classes (Off, LowPower, HighPower)
- Model: MLPClassifier (Neural Network)
"""
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import logging
import utility.colored_logging

class TrainingOrchestrator:
    """
    This class handles the training process of the HVAC classifier using neural networks
    """
    def __init__(self):
        """
        Constructor of the training orchestrator
        """
        self._parameters = {}
        self._classifier = None
        self._scaler = StandardScaler()
        self._model = None
        
    def setParameters(self, parameters):
        """
        Set the parameters for training
        :param parameters:
            Dictionary of parameters for training
            Expected keys: hidden_layer_sizes, max_iter, learning_rate_init, etc.
        """
        self._parameters = parameters

    def trainClassifier(self, X_train=None, y_train=None):
        """
        Train the HVAC classifier with the current parameters
        
        Input features (7):
        - mean_gen_power: Mean generated power from solar
        - solar_share: Ratio of solar power to home power
        - delta_T_target: Target temp - room temp
        - delta_T_out: Outside temp - room temp  
        - num_temp_changes: Number of temperature changes
        - time_of_day: 0=morning, 1=afternoon, 2=evening, 3=night
        - day_season: 0=spring, 1=summer, 2=autumn, 3=winter
        
        Output classes (3):
        - 0: Off
        - 1: LowPower
        - 2: HighPower
        
        :param X_train: Training features (n_samples, 7), if None generates synthetic data
        :param y_train: Training labels (n_samples,), if None generates synthetic data
        """
        print(f"Training HVAC classifier with parameters: {self._parameters}")
        
        # Generate synthetic training data if not provided
        if X_train is None or y_train is None:

            X_train, y_train = self._generate_synthetic_data(n_samples=1000)
        
        # Extract parameters with defaults
        hidden_layers = self._parameters.get('hidden_layer_sizes', (100, 50))
        max_iter = self._parameters.get('max_iter', 200)
        learning_rate = self._parameters.get('learning_rate_init', 0.001)
        
        # Scale features
        X_train_scaled = self._scaler.fit_transform(X_train)
        
        # Create and train MLPClassifier
        self._model = MLPClassifier(
            hidden_layer_sizes=hidden_layers,
            max_iter=max_iter,
            learning_rate_init=learning_rate,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.1
        )
        
        self._model.fit(X_train_scaled, y_train)
        
        # Store classifier info
        self._classifier = {
            'type': 'MLPClassifier',
            'parameters': self._parameters,
            'trained': True,
            'model': self._model,
            'scaler': self._scaler,
            'n_features': 7,
            'n_classes': 3,
            'class_names': ['Off', 'LowPower', 'HighPower']
        }
        
        train_score = self._model.score(X_train_scaled, y_train)
        print(f"Classifier trained successfully. Training accuracy: {train_score:.4f}")

    def _generate_synthetic_data(self, n_samples=1000):
        """
        Generate synthetic HVAC data for training
        
        :param n_samples: Number of samples to generate
        :return: X_train, y_train
        """

        logging.warning("Generating synthetic training data")
        np.random.seed(42)
        
        X = np.zeros((n_samples, 7))
        y = np.zeros(n_samples, dtype=int)
        
        for i in range(n_samples):
            # Feature generation with realistic patterns
            mean_gen_power = np.random.uniform(0, 5000)  # Watts
            power_solar = np.random.uniform(0, 3000)
            power_home = np.random.uniform(1000, 4000)
            solar_share = power_solar / (power_home + 1e-6)
            
            room_temp = np.random.uniform(18, 26)
            target_temp = np.random.uniform(20, 24)
            out_temp = np.random.uniform(5, 35)
            
            delta_T_target = target_temp - room_temp
            delta_T_out = out_temp - room_temp
            num_temp_changes = np.random.randint(0, 10)
            time_of_day = np.random.randint(0, 4)
            day_season = np.random.randint(0, 4)
            
            X[i] = [mean_gen_power, solar_share, delta_T_target, delta_T_out,
                   num_temp_changes, time_of_day, day_season]
            
            # Simple logic for class labels
            if delta_T_target < -1:  # Room warmer than target
                y[i] = 0  # Off
            elif delta_T_target > 2:  # Room much colder than target
                y[i] = 2  # HighPower
            else:
                y[i] = 1  # LowPower
        
        return X, y

    def predict(self, X):
        """
        Make predictions with the trained classifier
        
        :param X: Features array (n_samples, 7)
        :return: Predicted class labels
        """
        if self._model is None:
            raise ValueError("Classifier not trained yet")
        
        X_scaled = self._scaler.transform(X)
        return self._model.predict(X_scaled)

    def getClassifier(self):
        """
        :return:
            The trained classifier dictionary
        """
        return self._classifier
    
    def save_model(self, filepath):
        """
        Save the trained model to disk
        
        :param filepath: Path to save the model
        """
        if self._classifier is None:
            raise ValueError("No trained classifier to save")
        
        with open(filepath, 'wb') as f:
            pickle.dump(self._classifier, f)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """
        Load a trained model from disk
        
        :param filepath: Path to load the model from
        """
        with open(filepath, 'rb') as f:
            self._classifier = pickle.load(f)
        
        self._model = self._classifier['model']
        self._scaler = self._classifier['scaler']
        self._parameters = self._classifier['parameters']
        print(f"Model loaded from {filepath}")
