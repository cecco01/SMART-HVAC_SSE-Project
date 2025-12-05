"""
Module: test_development_orchestrator_interactive.py
Author: Antonio Ciociola

Interactive test for DevelopmentSystemOrchestrator
Runs a single complete workflow with user interaction enabled
"""
import sys
import os
import threading
import time
import requests



# Change to development_system directory to ensure relative paths work
test_dir = os.path.dirname(os.path.abspath(__file__))
dev_sys_dir = os.path.dirname(test_dir)
os.chdir(dev_sys_dir)
print(f"Changed working directory to: {os.getcwd()}")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import logging
import utility.colored_logging

from development_system.development_system_orchestrator import DevelopmentSystemOrchestrator
from development_system._configuration_parameters import ConfigurationParameters
from development_system._learning_sets import LearningSets


def send_learning_sets_to_server():
    """Send learning sets via POST to the development system"""
    # Wait for server to start
    time.sleep(3)
    
    print("\n" + "="*70)
    print("SENDING LEARNING SETS TO DEVELOPMENT SYSTEM")
    print("="*70 + "\n")
    
    # Create LearningSets object which generates synthetic data
    learning_sets_obj = LearningSets()
    learning_sets_obj._generate_synthetic_data()
    
    # Convert to JSON-serializable format
    learning_sets = {
        'training_set': {
            'features': learning_sets_obj.get_train_features().tolist(),
            'labels': learning_sets_obj.get_train_labels().tolist()
        },
        'validation_set': {
            'features': learning_sets_obj.get_validation_features().tolist(),
            'labels': learning_sets_obj.get_validation_labels().tolist()
        },
        'test_set': {
            'features': learning_sets_obj.get_test_features().tolist(),
            'labels': learning_sets_obj.get_test_labels().tolist()
        }
    }
    
    try:
        response = requests.post(
            'http://127.0.0.1:8004/DevelopmentSystem',
            json=learning_sets,
            timeout=5
        )
    except Exception as e:
        print(f"✗ Error sending learning sets: {e}")


def test_interactive_development():
    """
    Run a complete interactive development workflow
    This allows the user to make real decisions at each step
    """
    print(f"\n{'='*70}")
    print("INTERACTIVE DEVELOPMENT SYSTEM TEST")
    print(f"{'='*70}\n")
    
    try:
        # Create orchestrator first (this loads config from file)
        logging.debug("Initializing Development System Orchestrator...")
        orchestrator = DevelopmentSystemOrchestrator()
        logging.debug("Orchestrator initialized successfully")
        
        # NOW override the SERVICE_FLAG to False for interactive mode
        orchestrator._service_flag = False
        ConfigurationParameters.SERVICE_FLAG = False
        
        # Start thread to send learning sets via POST
        sender_thread = threading.Thread(target=send_learning_sets_to_server, daemon=True)
        sender_thread.start()

        # Call developClassifier - it will start Flask listener and wait for data
        orchestrator.developClassifier()
        
        logging.debug("✓ DEVELOPMENT WORKFLOW COMPLETED")
        
        return True
        
    except KeyboardInterrupt:
        logging.warning(f"\n{'='*70}")
        logging.warning("✗ Test interrupted by user")
        logging.warning(f"{'='*70}\n")
        return False
        
    except Exception as e:
        logging.warning(f"\n{'='*70}")
        logging.warning(f"✗ Error during development workflow: {e}")
        logging.warning(f"{'='*70}\n")
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    Main entry point for interactive testing
    """
    print(f"\n{'='*70}")
    print("DEVELOPMENT SYSTEM - INTERACTIVE TEST")
    print(f"{'='*70}\n")
    input("Press Enter to start the interactive test...")
    
    success = test_interactive_development()
    
    if success:
        logging.info("✓ Interactive test completed successfully!")
        return 0
    else:
        logging.warning("✗ Interactive test failed or was interrupted")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
