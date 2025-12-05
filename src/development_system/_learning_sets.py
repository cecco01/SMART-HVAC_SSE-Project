"""
Module: learning_sets.py
Author: Antonio Ciociola

Classes:
    LearningSets: model class to represent learning sets (training, validation, test)
"""
import numpy as np


class LearningSets:
    """
    Model class to represent learning sets for HVAC classification
    Includes 7 features and 3 classes (Off, LowPower, HighPower)
    """
    def __init__(self, training_set=None, validation_set=None, test_set=None):
        """
        Constructor of a learning sets object
        :param training_set:
            Training dataset as dict with 'features' and 'labels'
        :param validation_set:
            Validation dataset as dict with 'features' and 'labels'
        :param test_set:
            Test dataset as dict with 'features' and 'labels'
        """
        # If no data provided, generate synthetic HVAC data
        if training_set is None:
            self._generate_synthetic_data()
        else:
            self._training_set = training_set
            self._validation_set = validation_set
            self._test_set = test_set

    def _generate_synthetic_data(self):
        """
        Generate synthetic HVAC data with 7 features and 3 classes
        """
        np.random.seed(42)
        
        # Generate training data (60%)
        n_train = 600
        X_train, y_train = self._generate_samples(n_train, seed=42)
        self._training_set = {'features': X_train, 'labels': y_train}
        
        # Generate validation data (20%)
        n_val = 200
        X_val, y_val = self._generate_samples(n_val, seed=43)
        self._validation_set = {'features': X_val, 'labels': y_val}
        
        # Generate test data (20%)
        n_test = 200
        X_test, y_test = self._generate_samples(n_test, seed=44)
        self._test_set = {'features': X_test, 'labels': y_test}

    def _generate_samples(self, n_samples, seed=42):
        """
        Generate n_samples of HVAC data
        
        Features:
        0. mean_gen_power: Mean generated power (W)
        1. solar_share: Ratio of solar to home power
        2. delta_T_target: target_temp - room_temp
        3. delta_T_out: out_temp - room_temp
        4. num_temp_changes: Number of temperature adjustments
        5. time_of_day: 0=morning, 1=afternoon, 2=evening, 3=night
        6. day_season: 0=spring, 1=summer, 2=autumn, 3=winter
        
        Classes: 0=Off, 1=LowPower, 2=HighPower
        """
        np.random.seed(seed)
        
        X = np.zeros((n_samples, 7))
        y = np.zeros(n_samples, dtype=int)
        
        for i in range(n_samples):
            # Generate base features
            mean_gen_power = np.random.uniform(0, 5000)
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
            
            # Label generation logic
            if delta_T_target < -1:  # Room warmer than target
                y[i] = 0  # Off
            elif delta_T_target > 2:  # Room much colder than target
                y[i] = 2  # HighPower
            else:
                y[i] = 1  # LowPower
                
            # Add some randomness for more realistic data
            if np.random.random() < 0.1:
                y[i] = np.random.randint(0, 3)
        
        return X, y

    def get_training_set(self):
        """
        :return:
            Training dataset dict
        """
        return self._training_set

    def get_validation_set(self):
        """
        :return:
            Validation dataset dict
        """
        return self._validation_set

    def get_test_set(self):
        """
        :return:
            Test dataset dict
        """
        return self._test_set
    
    def get_train_features(self):
        """
        :return: Training features as numpy array
        """
        return self._training_set['features']
    
    def get_train_labels(self):
        """
        :return: Training labels as numpy array
        """
        return self._training_set['labels']
    
    def get_validation_features(self):
        """
        :return: Validation features as numpy array
        """
        return self._validation_set['features']
    
    def get_validation_labels(self):
        """
        :return: Validation labels as numpy array
        """
        return self._validation_set['labels']
    
    def get_test_features(self):
        """
        :return: Test features as numpy array
        """
        return self._test_set['features']
    
    def get_test_labels(self):
        """
        :return: Test labels as numpy array
        """
        return self._test_set['labels']

    def to_dict(self):
        """
        :return:
            Dictionary representation of the learning sets
        """
        return {
            'training_set': self._training_set,
            'validation_set': self._validation_set,
            'test_set': self._test_set
        }
