"""
Module: learning_set_storage_controller.py
Author: Antonio Ciociola

Classes:
    LearningSetStorageController: class which is used to handle the storage of learning samples
"""
import numpy as np
from development_system.learning_set_sample import LearningSetSample


class LearningSetStorageController:
    """
    This class is used to handle the storage of learning samples in memory
    (can be extended to use database like evaluation system)
    """
    def __init__(self):
        """
        Constructor of the class, uses in-memory storage for learning samples
        """
        self._samples = []

    def clear_samples(self):
        """
        This method is used to clear all stored samples
        """
        self._samples = []

    def store_sample(self, sample):
        """
        This method is used to store a learning sample
        :param sample:
            LearningSetSample object to be stored
        """
        self._samples.append(sample)

    def remove_sample(self, uuid):
        """
        This method is used to remove a sample by UUID
        :param uuid:
            UUID of the sample to remove
        """
        self._samples = [s for s in self._samples if s.get_uuid() != uuid]

    def get_stored_samples(self, num_samples=None):
        """
        This method is used to get stored samples
        :param num_samples:
            Number of samples to return (None for all)
        :return:
            List of LearningSetSample objects
        """
        if num_samples is None:
            return self._samples
        return self._samples[:num_samples]

    def get_samples_count(self):
        """
        :return:
            Number of stored samples
        """
        return len(self._samples)

    def get_features_and_labels(self, num_samples=None):
        """
        This method converts stored samples to numpy arrays for training
        :param num_samples:
            Number of samples to return (None for all)
        :return:
            X: numpy array of features (n_samples, 7)
            y: numpy array of labels (n_samples,)
        """
        samples = self.get_stored_samples(num_samples)
        
        if len(samples) == 0:
            return np.array([]).reshape(0, 7), np.array([])
        
        X = np.array([sample.get_feature_array() for sample in samples])
        y = np.array([sample.get_label() for sample in samples])
        
        return X, y

    def split_train_val_test(self, train_ratio=0.6, val_ratio=0.2, test_ratio=0.2):
        """
        Split stored samples into train, validation, and test sets
        :param train_ratio:
            Ratio of samples for training
        :param val_ratio:
            Ratio of samples for validation
        :param test_ratio:
            Ratio of samples for testing
        :return:
            Tuple of (X_train, y_train, X_val, y_val, X_test, y_test)
        """
        total = len(self._samples)
        train_end = int(total * train_ratio)
        val_end = train_end + int(total * val_ratio)
        
        # Shuffle samples
        import random
        shuffled = self._samples.copy()
        random.shuffle(shuffled)
        
        train_samples = shuffled[:train_end]
        val_samples = shuffled[train_end:val_end]
        test_samples = shuffled[val_end:]
        
        # Convert to numpy arrays
        X_train = np.array([s.get_feature_array() for s in train_samples])
        y_train = np.array([s.get_label() for s in train_samples])
        
        X_val = np.array([s.get_feature_array() for s in val_samples]) if val_samples else np.array([]).reshape(0, 7)
        y_val = np.array([s.get_label() for s in val_samples]) if val_samples else np.array([])
        
        X_test = np.array([s.get_feature_array() for s in test_samples]) if test_samples else np.array([]).reshape(0, 7)
        y_test = np.array([s.get_label() for s in test_samples]) if test_samples else np.array([])
        
        return X_train, y_train, X_val, y_val, X_test, y_test
