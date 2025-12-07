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
from sklearn.metrics import log_loss
import pickle
import logging
import utility.colored_logging

from sklearn.exceptions import ConvergenceWarning
import warnings

# Suppress only the ConvergenceWarning
warnings.filterwarnings("ignore", category=ConvergenceWarning)


class TrainingOrchestrator:
    """
    This class handles the training process of the HVAC classifier using neural networks
    """
    learning_rate = 0.001  # Default learning rate
    iterations = 100  # Default number of iterations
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
    
    def setTrainData(self, X_train, y_train):
        """
        Set the training data
        :param X_train: Training features (n_samples, n_features)
        :param y_train: Training labels (n_samples,)
        """
        self.X_train = X_train
        self.y_train = y_train

    def trainClassifier(self):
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
        
        """
        logging.debug(f"Training HVAC classifier with parameters: {self._parameters}")

        # Extract parameters with defaults
        hidden_layers = self._parameters.get('hidden_layer_sizes')
        
        # Scale features
        X_train_scaled = self._scaler.fit_transform(self.X_train)
        
        # Create and train MLPClassifier
        self._model = MLPClassifier(
            hidden_layer_sizes=hidden_layers,
            max_iter=TrainingOrchestrator.iterations,
            learning_rate_init=TrainingOrchestrator.learning_rate,
            random_state=42,
            early_stopping=False,
            validation_fraction=0.1
        )
        
        self._model.fit(X_train_scaled, self.y_train)
        
        # Store classifier info - simplified structure
        hidden_layer_sizes = self._parameters.get('hidden_layer_sizes')
        num_layers = len(hidden_layer_sizes)
        num_neurons = hidden_layer_sizes[0] if hidden_layer_sizes else 0
        
        self._classifier = {
            'num_layers': num_layers,
            'num_neurons': num_neurons,
            'model': self._model,
            'scaler': self._scaler
        }
        
        # Calculate cross-entropy loss on training data
        y_pred_proba = self._model.predict_proba(X_train_scaled)
        cross_entropy = log_loss(self.y_train, y_pred_proba)
        
        train_score = self._model.score(X_train_scaled, self.y_train)
        logging.debug(f"Classifier trained successfully. Training accuracy: {train_score:.4f}, Cross-Entropy Loss: {cross_entropy:.4f}")
        
        return cross_entropy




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
