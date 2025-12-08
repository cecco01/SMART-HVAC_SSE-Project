
import os
import sys
# Change to development_system directory to ensure relative paths work
current_dir = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, current_dir)

from service_class.service_class_orchestrator import ServiceClassOrchestrator

os.chdir(current_dir)
orchestrator = ServiceClassOrchestrator()
orchestrator.start()
