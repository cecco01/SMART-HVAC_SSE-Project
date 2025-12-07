"""
Test script for the Ingestion System

This script simulates sending records to the ingestion system for testing purposes.
"""

import json
import requests
import time


def send_test_record(uuid, source, value, port=8001, use_packet_format=False):
    """Send a test record to the ingestion system
    
    Args:
        uuid: Session UUID
        source: Record source (sensors, relay, hvac, labels)
        value: Record value
        port: Port number (default 5001)
        use_packet_format: If True, wrap in packet format; if False, send direct format
    """
    url = f"http://127.0.0.1:{port}/send"
    
    record = {
        "uuid": uuid,
        "source": source,
        "value": value
    }
    
    if use_packet_format:
        # Packet format (for service_class compatibility)
        data = {
            "port": 5003,  # Service Class port
            "message": json.dumps(record)
        }
    else:
        # Direct format (simpler, matches example_data_to_ingestion.txt)
        data = record
    
    try:
        response = requests.post(url, json=data)
        format_str = "packet" if use_packet_format else "direct"
        print(f"Sent {source} record for UUID {uuid} ({format_str} format): {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending record: {e}")
        return False


def test_complete_session():
    """Test sending a complete session"""
    uuid = "test-session-001"
    
    # Sensor data
    sensor_value = [
        {"genPower": 500.5, "roomTemp": 22.0, "outTemp": 18.0},
        {"genPower": 510.2, "roomTemp": 22.5, "outTemp": 18.5},
        {"genPower": 0, "roomTemp": 23.0, "outTemp": 19.0},
        {"genPower": 520.8, "roomTemp": 23.5, "outTemp": 19.5},
        {"genPower": 530.1, "roomTemp": 24.0, "outTemp": 20.0},
        {"genPower": 0, "roomTemp": 24.5, "outTemp": 20.5},
        {"genPower": 540.3, "roomTemp": 25.0, "outTemp": 21.0},
        {"genPower": 550.7, "roomTemp": 25.5, "outTemp": 21.5}
    ]
    
    # Relay data
    relay_value = [
        {"power_solar": 250.0, "power_home": 250.0},
        {"power_solar": 255.1, "power_home": 255.1},
        {"power_solar": 0, "power_home": 0},
        {"power_solar": 260.4, "power_home": 260.4},
        {"power_solar": 265.0, "power_home": 265.0},
        {"power_solar": 0, "power_home": 450.0},
        {"power_solar": 270.1, "power_home": 270.1},
        {"power_solar": 275.3, "power_home": 275.3}
    ]
    
    # HVAC data
    hvac_value = {
        "timestamp": "2024-06-15 14:30:00",
        "targetTemp": 24.0
    }
    
    # Label
    label_value = "LowPower"
    
    # Send records
    print("\n=== Testing Complete Session ===")
    send_test_record(uuid, "sensors", sensor_value)
    time.sleep(0.1)
    
    send_test_record(uuid, "relay", relay_value)
    time.sleep(0.1)
    
    send_test_record(uuid, "hvac", hvac_value)
    time.sleep(0.1)
    
    send_test_record(uuid, "labels", label_value)
    time.sleep(0.5)
    
    print("Complete session sent!")


def test_incomplete_session():
    """Test sending an incomplete session (missing hvac)"""
    uuid = "test-session-002"
    
    sensor_value = [
        {"genPower": 400.0, "roomTemp": 20.0, "outTemp": 15.0}
    ] * 8
    
    relay_value = [
        {"power_solar": 200.0, "power_home": 200.0}
    ] * 8
    
    label_value = "HighPower"
    
    print("\n=== Testing Incomplete Session (Missing HVAC) ===")
    send_test_record(uuid, "sensors", sensor_value)
    time.sleep(0.1)
    
    send_test_record(uuid, "relay", relay_value)
    time.sleep(0.1)
    
    send_test_record(uuid, "labels", label_value)
    time.sleep(0.5)
    
    print("Incomplete session sent!")


def test_multiple_sessions():
    """Test sending multiple sessions"""
    print("\n=== Testing Multiple Sessions ===")
    
    for i in range(1, 4):
        uuid = f"multi-session-{i:03d}"
        
        sensor_value = [
            {"genPower": 100.0 * i, "roomTemp": 20.0 + i, "outTemp": 15.0 + i}
        ] * 8
        
        relay_value = [
            {"power_solar": 50.0 * i, "power_home": 50.0 * i}
        ] * 8
        
        hvac_value = {
            "timestamp": f"2024-06-15 14:{30+i}:00",
            "targetTemp": 22.0 + i
        }
        
        label_value = ["Off", "LowPower", "HighPower"][i % 3]
        
        send_test_record(uuid, "sensors", sensor_value)
        time.sleep(0.1)
        send_test_record(uuid, "relay", relay_value)
        time.sleep(0.1)
        send_test_record(uuid, "hvac", hvac_value)
        time.sleep(0.1)
        send_test_record(uuid, "labels", label_value)
        time.sleep(0.3)
        
        print(f"Session {i} sent!")


def test_direct_format():
    """Test sending data in direct format (matching example_data_to_ingestion.txt)"""
    uuid = "direct-format-001"
    
    print("\n=== Testing Direct Format (like example_data_to_ingestion.txt) ===")
    
    sensor_value = [
        {"genPower": 400.89, "roomTemp": 34.16, "outTemp": 43.16},
        {"genPower": 61.63, "roomTemp": 27.54, "outTemp": 32.54},
        {"genPower": 466.55, "roomTemp": 15.69, "outTemp": 22.69},
        {"genPower": 0.0, "roomTemp": 31.1, "outTemp": 34.1},
        {"genPower": 365.44, "roomTemp": 33.31, "outTemp": 40.31},
        {"genPower": 882.36, "roomTemp": 23.13, "outTemp": 30.13},
        {"genPower": 0.0, "roomTemp": 24.38, "outTemp": 22.38},
        {"genPower": 609.1, "roomTemp": 18.13, "outTemp": 28.13}
    ]
    
    relay_value = [
        {"power_solar": 0.0, "power_home": 0.0},
        {"power_solar": 0.0, "power_home": 251.28},
        {"power_solar": 458.5, "power_home": 458.5},
        {"power_solar": 0.0, "power_home": 0.0},
        {"power_solar": 0.0, "power_home": 0.0},
        {"power_solar": 0.0, "power_home": 0.0},
        {"power_solar": 300.15, "power_home": 300.15},
        {"power_solar": 640.15, "power_home": 640.15}
    ]
    
    hvac_value = {"timestamp": "2024-11-02 14:24:00", "targetTemp": 20.64}
    label_value = "Off"
    
    # Send using direct format (no packet wrapper)
    send_test_record(uuid, "sensors", sensor_value, use_packet_format=False)
    time.sleep(0.1)
    send_test_record(uuid, "relay", relay_value, use_packet_format=False)
    time.sleep(0.1)
    send_test_record(uuid, "hvac", hvac_value, use_packet_format=False)
    time.sleep(0.1)
    send_test_record(uuid, "labels", label_value, use_packet_format=False)
    time.sleep(0.5)
    
    print("Direct format session sent!")


if __name__ == "__main__":
    print("Starting Ingestion System Tests...")
    print("Make sure the Ingestion System is running on port 5001")
    print("-" * 50)
    
    try:
        # Test 1: Complete session (packet format for compatibility)
        test_complete_session()
        time.sleep(1)
        
        # Test 2: Incomplete session
        test_incomplete_session()
        time.sleep(1)
        
        # Test 3: Multiple sessions
        test_multiple_sessions()
        time.sleep(1)
        
        # Test 4: Direct format (like example_data_to_ingestion.txt)
        test_direct_format()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
    except Exception as e:
        print(f"\nError during testing: {e}")
