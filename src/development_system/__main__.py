
import os
import sys

package_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(package_dir)

sys.path.insert(0, src_dir)

from development_system.development_system_orchestrator import DevelopmentSystemOrchestrator

os.chdir(package_dir)
orchestrator = DevelopmentSystemOrchestrator()
orchestrator.start()
