#!/usr/bin/env python3
"""
Script client per testare l'endpoint del Preparation System.

Questo script invia dati di test all'endpoint REST del Preparation System
per verificare la funzionalità end-to-end.
"""

import json
import requests
import sys
import time


def test_endpoint(url, data_file):
    """
    Testa l'endpoint del Preparation System inviando una sessione grezza.
    
    Args:
        url: URL completo dell'endpoint
        data_file: Percorso al file JSON contenente i dati di test
    """
    print("=" * 60)
    print("Testing Preparation System Endpoint")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"Data file: {data_file}")
    print()
    
    try:
        # Carica i dati di test
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        print(f"Dati di test caricati")
        print(f"  UUID: {data.get('uuid')}")
        print(f"  Sensori: {len(data.get('sensor_record', {}).get('data', []))} record")
        print(f"  Relay: {len(data.get('relay_record', {}).get('data', []))} record")
        print(f"  HVAC: {len(data.get('hvac_record', {}).get('data', []))} record")
        print()
        
        # Invia richiesta POST
        print("Invio richiesta...")
        response = requests.post(url, json=data, timeout=10)
        
        print(f"Risposta ricevuta")
        print(f"  Codice di stato: {response.status_code}")
        print(f"  Risposta: {response.json()}")
        
        if response.status_code == 200:
            print("\nTEST RIUSCITO - L'endpoint funziona correttamente")
            return True
        else:
            print(f"\nTEST FALLITO - Codice di stato inaspettato: {response.status_code}")
            return False
            
    except FileNotFoundError:
        print(f"Errore: File dati di test non trovato: {data_file}")
        return False
    except requests.ConnectionError:
        print(f"Errore: Impossibile connettersi a {url}")
        print("  Assicurati che il Preparation System sia in esecuzione")
        return False
    except requests.Timeout:
        print(f"Errore: Timeout della richiesta")
        return False
    except Exception as e:
        print(f"Errore: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Funzione main per eseguire il test dell'endpoint."""
    # Valori predefiniti (possono essere sovrascritti dagli argomenti della riga di comando)
    default_url = "http://127.0.0.1:8002/PreparationSystem"
    default_data_file = "test_raw_session.json"
    
    # Analizza gli argomenti della riga di comando
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = default_url
    
    if len(sys.argv) > 2:
        data_file = sys.argv[2]
    else:
        data_file = default_data_file
    
    # Esegui il test
    success = test_endpoint(url, data_file)
    
    print()
    print("=" * 60)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
