#!/usr/bin/env python3
"""
Run script for the Preparation System

This script starts the preparation system with proper error handling and logging.
The Preparation System receives raw sessions from the Ingestion System,
processes them (filling missing samples, correcting outliers, extracting features),
and sends prepared sessions to either Segregation System or Production System.
"""

import sys
import os

# Add the parent directory to the path to allow imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from preparation_system.preparation_system_orchestrator import PreparationSystemController
    
    if __name__ == '__main__':
        print("=" * 60)
        print("Starting Preparation System")
        print("=" * 60)
        print()
        
        try:
            preparation_controller = PreparationSystemController()
            preparation_controller.run()
        except FileNotFoundError as e:
            print(f"Error: Configuration file not found: {e}")
            print("Please ensure the following files exist:")
            print("  - ./config/preparation_system_config.json")
            print("  - ../global_configuration.json")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nPreparation System stopped by user")
            sys.exit(0)
        except Exception as e:
            print(f"\nError starting Preparation System: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
            
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("\nPlease install required dependencies:")
    print("  pip install flask flask-restful jsonschema requests")
    sys.exit(1)
