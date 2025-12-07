"""
Example Client for Production System

This script demonstrates how to interact with the Production System
by sending prepared sessions and observing the classification results.

CLASSIFIER FORMAT:
------------------
The development_system sends classifiers as a dictionary with the following structure:
{
    'model': <trained sklearn classifier>,
    'scaler': <StandardScaler object>,
    'num_layers': <int>,
    'num_neurons': <int>
}

The classifier is serialized with joblib, encoded as base64, and sent in JSON format:
{
    'classifier': '<base64-encoded classifier dict>',
    'action': 'deploy'
}
"""

import requests
import json
import uuid
import time
from datetime import datetime
import os
import logging
from io import BytesIO
import base64

# ML helper imports (installed in venv)
try:
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    import numpy as np
except Exception:
    joblib = None
    RandomForestClassifier = None
    np = None


class ProductionSystemClient:
    """
    Client class to interact with the Production System.
    """

    def __init__(self, prod_sys_url="http://127.0.0.1:8005/production/features"):
        """
        Initialize the client with the Production System URL.
        
        Args:
            prod_sys_url (str): URL of the Production System endpoint
        """
        self.prod_sys_url = prod_sys_url

    def send_prepared_session(self, session_data):
        """
        Send a prepared session to the Production System.
        
        Args:
            session_data (dict): Prepared session data
            
        Returns:
            dict: Response from the Production System
        """
        try:
            response = requests.post(
                self.prod_sys_url,
                json=session_data,
                timeout=10
            )
            return {
                'status_code': response.status_code,
                'response': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'status_code': None,
                'error': str(e)
            }

    def deploy_classifier(self, classifier_file_path=None, classifier_obj=None):
        """
        Deploy a classifier to the Production System by sending it over the network.
        The classifier is sent as base64-encoded data in JSON format (same as development_system).
        
        Args:
            classifier_file_path (str): Path to the classifier file (optional if classifier_obj provided)
            classifier_obj: Classifier object to deploy (optional if classifier_file_path provided)
            
        Returns:
            dict: Response from the Production System
        """
        try:
            if classifier_obj is not None:
                # Serialize the classifier object
                buffer = BytesIO()
                joblib.dump(classifier_obj, buffer)
                model_bytes = buffer.getvalue()
            elif classifier_file_path is not None:
                # Read the classifier file as binary data
                with open(classifier_file_path, 'rb') as f:
                    model_bytes = f.read()
            else:
                return {
                    'status_code': None,
                    'error': 'Must provide either classifier_file_path or classifier_obj'
                }
            
            # Encode as Base64 (same as development_system)
            model_base64 = base64.b64encode(model_bytes).decode("utf-8")
            
            # Send as JSON with base64-encoded classifier (same format as development_system)
            endpoint = "http://127.0.0.1:8005/production/classifier"
            message = {
                'classifier': model_base64,
                'action': 'deploy'
            }
            
            response = requests.post(endpoint, json=message, timeout=30)
            print(f"Classifier sent over network ({len(model_bytes)} bytes)")
            return {
                'status_code': response.status_code,
                'response': response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                'status_code': None,
                'error': str(e)
            }
        except FileNotFoundError:
            return {
                'status_code': None,
                'error': f'File not found: {classifier_file_path}'
            }

    def create_dummy_classifier(self, classifier_file_path='model/classifier.sav'):
        """
        Create and save a small dummy classifier to `classifier_file_path`.
        This is useful for testing when no real classifier is available.
        Also deploys it to the Production System.
        
        The classifier is created in the same format as the development_system:
        A dict with 'model', 'scaler', 'num_layers', and 'num_neurons' keys.
        """
        # Ensure model directory exists
        os.makedirs(os.path.dirname(classifier_file_path), exist_ok=True)

        if joblib is None or RandomForestClassifier is None or np is None:
            return {'status_code': None, 'error': 'ML packages not available in the environment.'}

        # Import StandardScaler for consistency with development_system
        try:
            from sklearn.preprocessing import StandardScaler
        except ImportError:
            return {'status_code': None, 'error': 'sklearn.preprocessing not available'}

        # Create tiny synthetic dataset
        X = np.array([
            [1.0, 0.8, 0.0, -3.0, 0, 0, 1],
            [2.5, 0.6, 2.0, -5.0, 2, 1, 1],
            [5.0, 0.3, 5.0, -10.0, 5, 2, 3]
        ])
        y = np.array([0, 1, 2])

        # Create and fit scaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Create and train classifier
        clf = RandomForestClassifier(n_estimators=10, random_state=42)
        clf.fit(X_scaled, y)

        # Create classifier dict in the same format as development_system
        classifier_dict = {
            'num_layers': 2,  # Dummy value for compatibility
            'num_neurons': 10,  # Dummy value for compatibility
            'model': clf,
            'scaler': scaler
        }

        # Save locally for reference
        joblib.dump(classifier_dict, classifier_file_path)
        print(f"Dummy classifier saved to {classifier_file_path}")

        # Deploy using the same method as development_system
        return self.deploy_classifier(classifier_obj=classifier_dict)


def create_sample_session(session_type="off"):
    """
    Create a sample prepared session for testing.
    
    Args:
        session_type (str): Type of session - "off", "low_power", or "high_power"
        
    Returns:
        dict: Sample prepared session data
    """
    base_session = {
        "content": "prepared_session",
        "UUID": str(uuid.uuid4()),
        "timeOfDay": 11*60+30,  # 11:30 AM
        "daySeason": 2,  # e.g., 0: winter, 1: spring, 2: summer, 3: fall
        "label": None
    }

    if session_type == "off":
        # HVAC is off - low power, no temp changes
        base_session.update({
            "meanGenPower": 1.0,
            "solarShare": 0.8,
            "dT_target": 0.0,
            "dT_out": -3.0,
            "n_target_temp_changes": 0
        })
    elif session_type == "low_power":
        # HVAC is on low power - moderate usage
        base_session.update({
            "meanGenPower": 2.5,
            "solarShare": 0.6,
            "dT_target": 2.0,
            "dT_out": -5.0,
            "n_target_temp_changes": 2
        })
    elif session_type == "high_power":
        # HVAC is on high power - high usage
        base_session.update({
            "meanGenPower": 5.0,
            "solarShare": 0.3,
            "dT_target": 5.0,
            "dT_out": -10.0,
            "n_target_temp_changes": 5
        })

    return base_session


def example_1_single_session():
    """
    Example 1: Send a single prepared session to the Production System.
    """
    print("\n" + "="*60)
    print("Example 1: Sending a Single Prepared Session")
    print("="*60)

    client = ProductionSystemClient()
    
    # Create a sample session
    session = create_sample_session("low_power")
    
    print("\nSending prepared session:")
    print(json.dumps(session, indent=2))
    
    # Send the session
    result = client.send_prepared_session(session)
    
    print("\nResponse:")
    print(f"Status Code: {result['status_code']}")
    print(f"Response: {result.get('response', result.get('error'))}")


def example_2_multiple_sessions():
    """
    Example 2: Send multiple prepared sessions in sequence.
    """
    print("\n" + "="*60)
    print("Example 2: Sending Multiple Prepared Sessions")
    print("="*60)

    client = ProductionSystemClient()
    
    # Create different types of sessions
    session_types = ["off", "low_power", "high_power", "low_power", "off"]
    
    for i, session_type in enumerate(session_types, 1):
        print(f"\n--- Session {i} ({session_type}) ---")
        
        session = create_sample_session(session_type)
        print(f"UUID: {session['UUID']}")
        print(f"Mean Power: {session['meanGenPower']}")
        print(f"Solar Share: {session['solarShare']}")
        print(f"dT Target: {session['dT_target']}")
        print(f"dT Out: {session['dT_out']}")
        print(f"Number of Target Temp Changes: {session['n_target_temp_changes']}")
        
        
        result = client.send_prepared_session(session)
        print(f"Response: {result['status_code']} - {result.get('response', result.get('error'))}")
        
        # Small delay between requests
        time.sleep(1)


def example_3_continuous_monitoring():
    """
    Example 3: Continuously send sessions to simulate real-time monitoring.
    """
    print("\n" + "="*60)
    print("Example 3: Continuous Monitoring (10 sessions)")
    print("="*60)

    client = ProductionSystemClient()
    
    import random
    
    session_types = ["off", "low_power", "high_power"]
    
    for i in range(10):
        # Randomly select a session type
        session_type = random.choice(session_types)
        
        session = create_sample_session(session_type)
        
        print(f"\nSession {i+1}: Type={session_type}, UUID={session['UUID'][:8]}...")
        
        result = client.send_prepared_session(session)
        
        if result['status_code'] == 201:
            print(f"✓ Successfully classified")
        else:
            print(f"✗ Error: {result.get('error', 'Unknown error')}")
        
        # Delay between sessions
        time.sleep(2)


def example_4_deploy_classifier():
    """
    Example 4: Deploy a classifier to the Production System.
    """
    print("\n" + "="*60)
    print("Example 4: Deploying a Classifier")
    print("="*60)

    client = ProductionSystemClient()
    
    classifier_path = "model/classifier.sav"
    
    print(f"\nDeploying classifier from: {classifier_path}")
    
    result = client.deploy_classifier(classifier_path)
    
    print("\nResponse:")
    print(f"Status Code: {result['status_code']}")
    print(f"Response: {result.get('response', result.get('error'))}")


def main():
    """
    Main function to run all examples.
    """
    print("\n" + "="*60)
    print("Production System Client Examples")
    print("="*60)
    print("\nThese examples demonstrate how to interact with the Production System.")
    print("\nMake sure the Production System is running before executing these examples!")
    print("\nNote: The classifier deployment uses the same format as development_system:")
    print("      - Classifier is serialized with joblib")
    print("      - Encoded as base64")
    print("      - Sent in JSON format with 'action': 'deploy'")
    
    # Menu
    print("\nAvailable Examples:")
    print("1. Send a single prepared session")
    print("2. Send multiple prepared sessions")
    print("3. Continuous monitoring (10 sessions)")
    print("4. Deploy a classifier from file")
    print("5. Run all examples (sessions only)")
    print("6. Create and deploy a dummy classifier (for testing)")
    print("0. Exit")
    
    choice = input("\nEnter your choice (0-5): ")
    
    if choice == "1":
        example_1_single_session()
    elif choice == "2":
        example_2_multiple_sessions()
    elif choice == "3":
        example_3_continuous_monitoring()
    elif choice == "4":
        example_4_deploy_classifier()
    elif choice == "6":
        print("\nCreating and deploying dummy classifier...")
        client = ProductionSystemClient()
        res = client.create_dummy_classifier()
        print("\nDeployment Result:")
        print(f"Status Code: {res.get('status_code')}")
        print(f"Response: {res.get('response', res.get('error'))}")
    elif choice == "5":
        example_1_single_session()
        example_2_multiple_sessions()
        example_3_continuous_monitoring()
    elif choice == "0":
        print("\nExiting...")
        return
    else:
        print("\nInvalid choice!")
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
