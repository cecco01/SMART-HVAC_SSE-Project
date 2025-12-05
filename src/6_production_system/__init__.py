"""
Production System Module

This module implements the Production System for the Smart HVAC application.
It receives prepared sessions from the Preparation System, classifies them using
a deployed machine learning model, and sends labels to the Evaluation System and/or Client.

Main Components:
- ProductionSystemOrchestrator: Main orchestrator managing the production workflow
- ProductionSystemIO: Handles all I/O operations including REST API endpoints
- ClassifierController: Manages the ML classifier and performs classification
- ConfigurationParameters: Manages system configuration

Usage:
    python production_system_orchestrator.py

The system expects:
- A deployed classifier model in the 'model/' directory
- Configuration files in the 'configuration/' directory
- Schema files in the 'schemas/' directory
"""

__version__ = "1.0.0"
__author__ = "SSE Project Team"

from production_system_orchestrator import ProductionSystemOrchestrator
from production_system_io import ProductionSystemIO
from classifier_controller import ClassifierController
from configuration_parameters import ConfigurationParameters

__all__ = [
    'ProductionSystemOrchestrator',
    'ProductionSystemIO',
    'ClassifierController',
    'ConfigurationParameters'
]
