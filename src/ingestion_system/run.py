#!/usr/bin/env python3
"""
Run script for the Ingestion System

This script starts the ingestion system with proper error handling and logging.
"""

import sys
import os

# Add the parent directory to the path to allow imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from ingestion_system.ingestion_system_orchestrator import IngestionSystemController
    
    if __name__ == '__main__':
        print("=" * 60)
        print("Starting Ingestion System")
        print("=" * 60)
        print()
        
        try:
            ingestion_controller = IngestionSystemController()
            ingestion_controller.run()
        except FileNotFoundError as e:
            print(f"Error: Configuration file not found: {e}")
            print("Please ensure the following files exist:")
            print("  - ./config/ingestion_system_config.json")
            print("  - ../global_configuration.json")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nIngestion System stopped by user")
            sys.exit(0)
        except Exception as e:
            print(f"\nError starting Ingestion System: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
            
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("\nPlease install required dependencies:")
    print("  pip install -r requirements.txt")
    sys.exit(1)
