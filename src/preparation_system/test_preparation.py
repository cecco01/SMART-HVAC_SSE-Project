#!/usr/bin/env python3
"""
Test script for the Preparation System

This script tests the Preparation System by sending sample raw sessions
and verifying the processing pipeline.
"""

import json
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from raw_session import RawSessionData
from prepared_session import PreparedSession


def test_raw_session_parsing():
    """Test parsing raw session from JSON."""
    print("\n" + "="*60)
    print("TEST 1: Raw Session Parsing")
    print("="*60)
    
    sample_data = {
        "content": "raw_session",
        "uuid": "test-uuid-001",
        "sensor_record": {
            "uuid": "sensor-001",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "genPower": 150.0, "roomTemp": 22.0, "outTemp": 28.0},
                {"timestamp": "2025-06-15T10:01:00", "genPower": 155.0, "roomTemp": 22.5, "outTemp": 28.5},
                {"timestamp": "2025-06-15T10:02:00", "genPower": 160.0, "roomTemp": 23.0, "outTemp": 29.0},
            ]
        },
        "relay_record": {
            "uuid": "relay-001",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "power_solar": 200.0, "power_home": 180.0},
                {"timestamp": "2025-06-15T10:01:00", "power_solar": 210.0, "power_home": 185.0},
                {"timestamp": "2025-06-15T10:02:00", "power_solar": 220.0, "power_home": 190.0},
            ]
        },
        "hvac_record": {
            "uuid": "hvac-001",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "powerConsumption": 45.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0},
                {"timestamp": "2025-06-15T10:01:00", "powerConsumption": 46.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0},
                {"timestamp": "2025-06-15T10:02:00", "powerConsumption": 47.0, "status": "ON", "mode": "COOL", "targetTemp": 23.0},
            ]
        },
        "label": {
            "uuid": "label-001",
            "value": "MEDIUM"
        }
    }
    
    try:
        raw_session = RawSessionData.from_json(sample_data)
        print(f"Successfully parsed raw session")
        print(f"  UUID: {raw_session.uuid}")
        print(f"  Sensors: {len(raw_session.sensors)} records")
        print(f"  Relay: {len(raw_session.relay)} records")
        print(f"  HVAC: {len(raw_session.hvac)} records")
        print(f"  Label: {raw_session.label}")
        return True
    except Exception as e:
        print(f"Failed to parse raw session: {e}")
        return False


def test_sample_validation():
    """Test sample count validation."""
    print("\n" + "="*60)
    print("TEST 2: Sample Validation")
    print("="*60)
    
    sample_data = {
        "uuid": "test-uuid-002",
        "sensor_record": {"uuid": "s", "data": [{"timestamp": "2025-06-15T10:00:00", "genPower": 150.0, "roomTemp": 22.0, "outTemp": 28.0}] * 15},
        "relay_record": {"uuid": "r", "data": [{"timestamp": "2025-06-15T10:00:00", "power_solar": 200.0, "power_home": 180.0}] * 15},
        "hvac_record": {"uuid": "h", "data": [{"timestamp": "2025-06-15T10:00:00", "powerConsumption": 45.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0}] * 15},
        "label": {"uuid": "l", "value": "HIGH"}
    }
    
    try:
        raw_session = RawSessionData.from_json(sample_data)
        
        # Test with minimum 10 samples
        result = raw_session.check_samples(10)
        print(f"Sample check (minimum=10): {result}")
        
        # Test with minimum 20 samples (should fail)
        result = raw_session.check_samples(20)
        print(f"Sample check (minimum=20): {result}")
        
        return True
    except Exception as e:
        print(f"Sample validation failed: {e}")
        return False


def test_missing_sample_filling():
    """Test missing sample filling."""
    print("\n" + "="*60)
    print("TEST 3: Missing Sample Filling")
    print("="*60)
    
    sample_data = {
        "uuid": "test-uuid-003",
        "sensor_record": {
            "uuid": "s",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "genPower": 150.0, "roomTemp": 22.0, "outTemp": 28.0},
                {"timestamp": "2025-06-15T10:01:00", "genPower": None, "roomTemp": 22.5, "outTemp": None},
                {"timestamp": "2025-06-15T10:02:00", "genPower": 160.0, "roomTemp": None, "outTemp": 29.0},
            ]
        },
        "relay_record": {"uuid": "r", "data": [{"timestamp": "2025-06-15T10:00:00", "power_solar": 200.0, "power_home": 180.0}] * 3},
        "hvac_record": {"uuid": "h", "data": [{"timestamp": "2025-06-15T10:00:00", "powerConsumption": 45.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0}] * 3},
        "label": {"uuid": "l", "value": "MEDIUM"}
    }
    
    try:
        raw_session = RawSessionData.from_json(sample_data)
        
        print("Before filling:")
        for i, sensor in enumerate(raw_session.sensors):
            print(f"  Record {i}: genPower={sensor.get('genPower')}, roomTemp={sensor.get('roomTemp')}, outTemp={sensor.get('outTemp')}")
        
        raw_session.fill_missing_samples()
        
        print("\nAfter filling:")
        for i, sensor in enumerate(raw_session.sensors):
            print(f"  Record {i}: genPower={sensor.get('genPower')}, roomTemp={sensor.get('roomTemp')}, outTemp={sensor.get('outTemp')}")
        
        print(f"Missing sample filling completed")
        return True
    except Exception as e:
        print(f"Missing sample filling failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_outlier_correction():
    """Test outlier correction."""
    print("\n" + "="*60)
    print("TEST 4: Outlier Correction")
    print("="*60)
    
    # Create data with an outlier
    sensor_data = [{"timestamp": f"2025-06-15T10:{i:02d}:00", "genPower": 150.0, "roomTemp": 22.0, "outTemp": 28.0} for i in range(20)]
    sensor_data[10]["genPower"] = 1000.0  # Outlier
    
    sample_data = {
        "uuid": "test-uuid-004",
        "sensor_record": {"uuid": "s", "data": sensor_data},
        "relay_record": {"uuid": "r", "data": [{"timestamp": "2025-06-15T10:00:00", "power_solar": 200.0, "power_home": 180.0}] * 20},
        "hvac_record": {"uuid": "h", "data": [{"timestamp": "2025-06-15T10:00:00", "powerConsumption": 45.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0}] * 20},
        "label": {"uuid": "l", "value": "HIGH"}
    }
    
    try:
        raw_session = RawSessionData.from_json(sample_data)
        
        print(f"Before correction:")
        print(f"  Record 10 genPower: {raw_session.sensors[10]['genPower']}")
        
        raw_session.correct_outliers()
        
        print(f"After correction:")
        print(f"  Record 10 genPower: {raw_session.sensors[10]['genPower']}")
        
        print(f"Outlier correction completed")
        return True
    except Exception as e:
        print(f"Outlier correction failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_feature_extraction():
    """Test feature extraction."""
    print("\n" + "="*60)
    print("TEST 5: Feature Extraction")
    print("="*60)
    
    sample_data = {
        "uuid": "test-uuid-005",
        "sensor_record": {
            "uuid": "s",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "genPower": 150.0, "roomTemp": 22.0, "outTemp": 28.0},
                {"timestamp": "2025-06-15T10:01:00", "genPower": 155.0, "roomTemp": 22.5, "outTemp": 28.5},
                {"timestamp": "2025-06-15T10:02:00", "genPower": 160.0, "roomTemp": 23.0, "outTemp": 29.0},
            ]
        },
        "relay_record": {
            "uuid": "r",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "power_solar": 200.0, "power_home": 180.0},
                {"timestamp": "2025-06-15T10:01:00", "power_solar": 210.0, "power_home": 185.0},
                {"timestamp": "2025-06-15T10:02:00", "power_solar": 220.0, "power_home": 190.0},
            ]
        },
        "hvac_record": {
            "uuid": "h",
            "data": [
                {"timestamp": "2025-06-15T10:00:00", "powerConsumption": 45.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0},
                {"timestamp": "2025-06-15T10:01:00", "powerConsumption": 46.0, "status": "ON", "mode": "COOL", "targetTemp": 24.0},
                {"timestamp": "2025-06-15T10:02:00", "powerConsumption": 47.0, "status": "ON", "mode": "COOL", "targetTemp": 23.0},
            ]
        },
        "label": {"uuid": "l", "value": "MEDIUM"}
    }
    
    try:
        raw_session = RawSessionData.from_json(sample_data)
        prepared_session = raw_session.extract_features()
        
        print(f"Features extracted:")
        print(f"  UUID: {prepared_session.UUID}")
        print(f"  meanGenPower: {prepared_session.meanGenPower:.2f}")
        print(f"  solarShare: {prepared_session.solarShare:.4f}")
        print(f"  dT_target: {prepared_session.dT_target:.2f}")
        print(f"  dT_out: {prepared_session.dT_out:.2f}")
        print(f"  n_target_temp_changes: {prepared_session.n_target_temp_changes}")
        print(f"  timeOfDay: {prepared_session.timeOfDay}")
        print(f"  daySeason: {prepared_session.daySeason}")
        print(f"  label: {prepared_session.label}")
        
        # Verify JSON serialization
        prepared_json = prepared_session.to_json()
        print(f"\nJSON serialization successful")
        print(f"  Keys: {list(prepared_json.keys())}")
        
        return True
    except Exception as e:
        print(f"Feature extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all test cases."""
    print("\n" + "="*60)
    print("PREPARATION SYSTEM - TEST SUITE")
    print("="*60)
    
    tests = [
        ("Raw Session Parsing", test_raw_session_parsing),
        ("Sample Validation", test_sample_validation),
        ("Missing Sample Filling", test_missing_sample_filling),
        ("Outlier Correction", test_outlier_correction),
        ("Feature Extraction", test_feature_extraction),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\nTest '{name}' crashed: {e}")
            results.append((name, False))
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status}: {name}")
    
    print(f"\n{passed}/{total} tests passed")
    print("="*60)
    
    return passed == total


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
