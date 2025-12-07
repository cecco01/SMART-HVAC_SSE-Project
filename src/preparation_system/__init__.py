"""
Preparation System

This module implements the Preparation System for the Smart HVAC project.
It receives raw sessions from the Ingestion System, processes them through
multiple stages (filling missing samples, correcting outliers, extracting features),
and sends prepared sessions to either the Segregation System or Production System.

Components:
- PreparationSystemController: Main orchestrator
- PreparationSystemJsonIO: REST API and I/O handling
- PreparationSystemConfig: Configuration management
- RawSessionData: Raw session data model and processing
- PreparedSession: Prepared session data model

The system routes data based on the 'development_phase' configuration flag:
- True: Sends to Segregation System (for model development)
- False: Sends to Production System (for classification)
"""

from .preparation_system_orchestrator import PreparationSystemController
from .preparation_system_config import PreparationSystemConfig
from .preparation_system_json_io import PreparationSystemJsonIO
from .raw_session import RawSessionData
from .prepared_session import PreparedSession

__all__ = [
    'PreparationSystemController',
    'PreparationSystemConfig',
    'PreparationSystemJsonIO',
    'RawSessionData',
    'PreparedSession',
]
