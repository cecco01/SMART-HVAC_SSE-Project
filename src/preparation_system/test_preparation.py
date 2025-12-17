#!/usr/bin/env python3
"""
Script di test per il Preparation System

Questo script testa il Preparation System inviando sessioni grezze campione
e verificando la pipeline di elaborazione.
"""

import json
import sys
import os

# Aggiunge la directory corrente al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from raw_session import RawSessionData
from prepared_session import PreparedSession


def test_raw_session_parsing():
    """Testa l'analisi della sessione grezza dal JSON."""
    print("\n" + "="*60)
    print("TEST 1: Analisi Sessione Grezza")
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
        print(f"Sessione grezza analizzata con successo")
        print(f"  UUID: {raw_session.uuid}")
        print(f"  Sensori: {len(raw_session.sensors)} record")
        print(f"  Relay: {len(raw_session.relay)} record")
        print(f"  HVAC: {len(raw_session.hvac)} record")
        print(f"  Etichetta: {raw_session.label}")
        return True
    except Exception as e:
        print(f"Analisi della sessione grezza fallita: {e}")
        return False


def test_sample_validation():
    """Testa la validazione del conteggio dei campioni."""
    print("\n" + "="*60)
    print("TEST 2: Validazione Campioni")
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
        
        # Test con minimo 10 campioni
        result = raw_session.check_samples(10)
        print(f"Verifica campioni (minimo=10): {result}")
        
        # Test con minimo 20 campioni (dovrebbe fallire)
        result = raw_session.check_samples(20)
        print(f"Verifica campioni (minimo=20): {result}")
        
        return True
    except Exception as e:
        print(f"Validazione campioni fallita: {e}")
        return False


def test_missing_sample_filling():
    """Testa il riempimento dei campioni mancanti."""
    print("\n" + "="*60)
    print("TEST 3: Riempimento Campioni Mancanti")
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
        
        print("Prima del riempimento:")
        for i, sensor in enumerate(raw_session.sensors):
            print(f"  Record {i}: genPower={sensor.get('genPower')}, roomTemp={sensor.get('roomTemp')}, outTemp={sensor.get('outTemp')}")
        
        raw_session.fill_missing_samples()
        
        print("\nDopo il riempimento:")
        for i, sensor in enumerate(raw_session.sensors):
            print(f"  Record {i}: genPower={sensor.get('genPower')}, roomTemp={sensor.get('roomTemp')}, outTemp={sensor.get('outTemp')}")
        
        print(f"Riempimento dei campioni mancanti completato")
        return True
    except Exception as e:
        print(f"Riempimento dei campioni mancanti fallito: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_outlier_correction():
    """Testa la correzione degli outlier."""
    print("\n" + "="*60)
    print("TEST 4: Correzione Outlier")
    print("="*60)
    
    # Crea dati con un outlier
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
        
        print(f"Prima della correzione:")
        print(f"  Record 10 genPower: {raw_session.sensors[10]['genPower']}")
        
        raw_session.correct_outliers()
        
        print(f"Dopo la correzione:")
        print(f"  Record 10 genPower: {raw_session.sensors[10]['genPower']}")
        
        print(f"Correzione degli outlier completata")
        return True
    except Exception as e:
        print(f"Correzione degli outlier fallita: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_feature_extraction():
    """Testa l'estrazione delle feature."""
    print("\n" + "="*60)
    print("TEST 5: Estrazione Feature")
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
        
        print(f"Feature estratte:")
        print(f"  UUID: {prepared_session.UUID}")
        print(f"  meanGenPower: {prepared_session.meanGenPower:.2f}")
        print(f"  solarShare: {prepared_session.solarShare:.4f}")
        print(f"  dT_target: {prepared_session.dT_target:.2f}")
        print(f"  dT_out: {prepared_session.dT_out:.2f}")
        print(f"  n_target_temp_changes: {prepared_session.n_target_temp_changes}")
        print(f"  timeOfDay: {prepared_session.timeOfDay}")
        print(f"  daySeason: {prepared_session.daySeason}")
        print(f"  label: {prepared_session.label}")
        
        # Verifica la serializzazione JSON
        prepared_json = prepared_session.to_json()
        print(f"\nSerializzazione JSON riuscita")
        print(f"  Chiavi: {list(prepared_json.keys())}")
        
        return True
    except Exception as e:
        print(f"Estrazione delle feature fallita: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Esegui tutti i test."""
    print("\n" + "="*60)
    print("PREPARATION SYSTEM - SUITE DI TEST")
    print("="*60)
    
    tests = [
        ("Analisi Sessione Grezza", test_raw_session_parsing),
        ("Validazione Campioni", test_sample_validation),
        ("Riempimento Campioni Mancanti", test_missing_sample_filling),
        ("Correzione Outlier", test_outlier_correction),
        ("Estrazione Feature", test_feature_extraction),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\nTest '{name}' crashato: {e}")
            results.append((name, False))
    
    # Stampa il riassunto
    print("\n" + "="*60)
    print("RIASSUNTO TEST")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "RIUSCITO" if result else "FALLITO"
        print(f"{status}: {name}")
    
    print(f"\n{passed}/{total} test superati")
    print("="*60)
    
    return passed == total


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
