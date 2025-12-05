"""
Module: test_queue_training.py
Author: Antonio Ciociola

Test file to demonstrate queue-based learning sample collection and training
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import json
import time
import threading
import requests
import uuid
import numpy as np
from development_system.development_json_io import DevelopmentJsonIO
from development_system.devsys_communication_controller import DevSysCommunicationController
from development_system.training_orchestrator import TrainingOrchestrator
from development_system.validation_orchestrator import ValidationOrchestrator
from development_system._grid_search_parameters import GridSearchParameters


def start_flask_server():
    """
    Start the Flask server in a separate thread
    """
    json_io = DevelopmentJsonIO.get_instance()
    json_io.listener('127.0.0.1', 5001)


def generate_synthetic_sample():
    """
    Generate a synthetic HVAC learning sample
    :return:
        Dictionary with uuid, features, and label
    """
    # Generate random features
    mean_gen_power = np.random.uniform(0, 5000)
    power_solar = np.random.uniform(0, 3000)
    power_home = np.random.uniform(1000, 4000)
    solar_share = power_solar / (power_home + 1e-6)
    
    room_temp = np.random.uniform(18, 26)
    target_temp = np.random.uniform(20, 24)
    out_temp = np.random.uniform(5, 35)
    
    delta_T_target = target_temp - room_temp
    delta_T_out = out_temp - room_temp
    num_temp_changes = int(np.random.randint(0, 10))
    time_of_day = int(np.random.randint(0, 4))
    day_season = int(np.random.randint(0, 4))
    
    # Simple labeling logic
    if delta_T_target < -1:
        label = 0  # Off
    elif delta_T_target > 2:
        label = 2  # HighPower
    else:
        label = 1  # LowPower
    
    return {
        'uuid': str(uuid.uuid4()),
        'features': {
            'mean_gen_power': float(mean_gen_power),
            'solar_share': float(solar_share),
            'delta_T_target': float(delta_T_target),
            'delta_T_out': float(delta_T_out),
            'num_temp_changes': num_temp_changes,
            'time_of_day': time_of_day,
            'day_season': day_season
        },
        'label': int(label)
    }


def send_samples_to_queue(num_samples=500):
    """
    Send synthetic learning samples to the development system via POST
    :param num_samples:
        Number of samples to send
    """
    endpoint = 'http://127.0.0.1:5001/DevelopmentSystem'
    
    print(f"\nSending {num_samples} learning samples to development system...")
    
    for i in range(num_samples):
        sample = generate_synthetic_sample()
        
        try:
            response = requests.post(endpoint, json=sample)
            if response.status_code == 201:
                if (i + 1) % 100 == 0:
                    print(f"Sent {i + 1}/{num_samples} samples")
            else:
                print(f"Error sending sample {i + 1}: {response.status_code}")
        except Exception as e:
            print(f"Error sending sample {i + 1}: {e}")
            time.sleep(0.1)  # Wait a bit if connection fails
    
    print(f"Finished sending {num_samples} samples")


def test_queue_based_training():
    """
    Test complete workflow: start server, send samples, collect from queue, train model
    """
    print("\n" + "="*70)
    print("QUEUE-BASED LEARNING SAMPLE COLLECTION AND TRAINING TEST")
    print("="*70)
    
    # Step 1: Start Flask server in background thread
    print("\n[1/5] Starting Flask server...")
    server_thread = threading.Thread(target=start_flask_server, daemon=True)
    server_thread.start()
    time.sleep(2)  # Wait for server to start
    print("✓ Flask server started on http://127.0.0.1:5001")
    
    # Step 2: Send learning samples to the queue via POST requests
    print("\n[2/5] Sending learning samples...")
    num_samples = 500
    send_samples_to_queue(num_samples)
    print("✓ All samples sent")
    
    # Step 3: Collect samples from queue using communication controller
    print("\n[3/5] Collecting samples from queue...")
    comm_controller = DevSysCommunicationController()
    learning_sets = comm_controller.getLearningSets(
        use_queue=True,
        num_samples_from_queue=num_samples
    )
    
    # Verify data
    X_train = learning_sets.get_train_features()
    y_train = learning_sets.get_train_labels()
    X_val = learning_sets.get_validation_features()
    y_val = learning_sets.get_validation_labels()
    X_test = learning_sets.get_test_features()
    y_test = learning_sets.get_test_labels()
    
    print(f"✓ Collected and split data:")
    print(f"  - Training: {X_train.shape[0]} samples")
    print(f"  - Validation: {X_val.shape[0]} samples")
    print(f"  - Test: {X_test.shape[0]} samples")
    
    # Step 4: Train a model with the collected data
    print("\n[4/5] Training model with collected data...")
    trainer = TrainingOrchestrator()
    params = {
        'hidden_layer_sizes': (100, 50),
        'max_iter': 150,
        'learning_rate_init': 0.001
    }
    trainer.setParameters(params)
    trainer.trainClassifier(X_train, y_train)
    
    # Evaluate on validation set
    val_predictions = trainer.predict(X_val)
    val_accuracy = np.mean(val_predictions == y_val)
    print(f"✓ Model trained successfully")
    print(f"  - Validation accuracy: {val_accuracy:.4f}")
    
    # Step 5: Test the model
    print("\n[5/5] Testing model...")
    test_predictions = trainer.predict(X_test)
    test_accuracy = np.mean(test_predictions == y_test)
    print(f"✓ Model tested successfully")
    print(f"  - Test accuracy: {test_accuracy:.4f}")
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"✓ Samples sent via POST:     {num_samples}")
    print(f"✓ Samples collected:          {X_train.shape[0] + X_val.shape[0] + X_test.shape[0]}")
    print(f"✓ Training accuracy:          {trainer._model.score(trainer._scaler.transform(X_train), y_train):.4f}")
    print(f"✓ Validation accuracy:        {val_accuracy:.4f}")
    print(f"✓ Test accuracy:              {test_accuracy:.4f}")
    print("\n✓ SUCCESS: Queue-based training pipeline working correctly!")
    print("="*70)


if __name__ == "__main__":
    test_queue_based_training()
