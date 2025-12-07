#!/usr/bin/env python3
"""
Client script to test the Preparation System endpoint.

This script sends test data to the Preparation System's REST endpoint
to verify end-to-end functionality.
"""

import json
import requests
import sys
import time


def test_endpoint(url, data_file):
    """
    Test the Preparation System endpoint by sending a raw session.
    
    Args:
        url: Full URL of the endpoint
        data_file: Path to JSON file containing test data
    """
    print("=" * 60)
    print("Testing Preparation System Endpoint")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"Data file: {data_file}")
    print()
    
    try:
        # Load test data
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        print(f"Loaded test data")
        print(f"  UUID: {data.get('uuid')}")
        print(f"  Sensors: {len(data.get('sensor_record', {}).get('data', []))} records")
        print(f"  Relay: {len(data.get('relay_record', {}).get('data', []))} records")
        print(f"  HVAC: {len(data.get('hvac_record', {}).get('data', []))} records")
        print()
        
        # Send POST request
        print("Sending request...")
        response = requests.post(url, json=data, timeout=10)
        
        print(f"Response received")
        print(f"  Status code: {response.status_code}")
        print(f"  Response: {response.json()}")
        
        if response.status_code == 200:
            print("\nTEST PASSED - Endpoint working correctly")
            return True
        else:
            print(f"\nTEST FAILED - Unexpected status code: {response.status_code}")
            return False
            
    except FileNotFoundError:
        print(f"Error: Test data file not found: {data_file}")
        return False
    except requests.ConnectionError:
        print(f"Error: Could not connect to {url}")
        print("  Make sure the Preparation System is running")
        return False
    except requests.Timeout:
        print(f"Error: Request timed out")
        return False
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function to run the endpoint test."""
    # Default values (can be overridden by command line arguments)
    default_url = "http://127.0.0.1:8002/PreparationSystem"
    default_data_file = "test_raw_session.json"
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = default_url
    
    if len(sys.argv) > 2:
        data_file = sys.argv[2]
    else:
        data_file = default_data_file
    
    # Run test
    success = test_endpoint(url, data_file)
    
    print()
    print("=" * 60)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
