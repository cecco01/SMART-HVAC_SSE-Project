"""
Module: test_simple.py
Author: Antonio Ciociola

Simple test to verify basic imports and functionality
"""
import sys
import os

# Add parent directory to path (go up to src/)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

print("Testing imports...")

try:
    from development_system._learning_curve import LearningCurve
    print("✓ LearningCurve imported")
except ImportError as e:
    print(f"✗ Failed to import LearningCurve: {e}")

try:
    from development_system._validation_report import ValidationReport
    print("✓ ValidationReport imported")
except ImportError as e:
    print(f"✗ Failed to import ValidationReport: {e}")

try:
    from development_system._testing_report import TestingReport
    print("✓ TestingReport imported")
except ImportError as e:
    print(f"✗ Failed to import TestingReport: {e}")

try:
    from development_system._classifier import Classifier
    print("✓ Classifier imported")
except ImportError as e:
    print(f"✗ Failed to import Classifier: {e}")

try:
    from development_system._learning_sets import LearningSets
    print("✓ LearningSets imported")
except ImportError as e:
    print(f"✗ Failed to import LearningSets: {e}")

try:
    from development_system._training_parameters import TrainingParameters
    print("✓ TrainingParameters imported")
except ImportError as e:
    print(f"✗ Failed to import TrainingParameters: {e}")

try:
    from development_system._grid_search_parameters import GridSearchParameters
    print("✓ GridSearchParameters imported")
except ImportError as e:
    print(f"✗ Failed to import GridSearchParameters: {e}")

try:
    from development_system.learning_curve_model import LearningCurveModel
    print("✓ LearningCurveModel imported")
except ImportError as e:
    print(f"✗ Failed to import LearningCurveModel: {e}")

try:
    from development_system.validation_report_model import ValidationReportModel
    print("✓ ValidationReportModel imported")
except ImportError as e:
    print(f"✗ Failed to import ValidationReportModel: {e}")

try:
    from development_system.testing_report_model import TestingReportModel
    print("✓ TestingReportModel imported")
except ImportError as e:
    print(f"✗ Failed to import TestingReportModel: {e}")

try:
    from development_system.training_orchestrator import TrainingOrchestrator
    print("✓ TrainingOrchestrator imported")
except ImportError as e:
    print(f"✗ Failed to import TrainingOrchestrator: {e}")

try:
    from development_system.validation_orchestrator import ValidationOrchestrator
    print("✓ ValidationOrchestrator imported")
except ImportError as e:
    print(f"✗ Failed to import ValidationOrchestrator: {e}")

try:
    from development_system.testing_orchestrator import TestingOrchestrator
    print("✓ TestingOrchestrator imported")
except ImportError as e:
    print(f"✗ Failed to import TestingOrchestrator: {e}")

print("\n" + "="*50)
print("Testing basic functionality...")
print("="*50)

# Test creating objects
try:
    lc = LearningCurve([0.5, 0.6], [0.4, 0.5], [10, 20])
    print(f"✓ Created LearningCurve: {lc.to_dict()}")
except Exception as e:
    print(f"✗ Failed to create LearningCurve: {e}")

try:
    clf = Classifier('RandomForest', {'n_estimators': 100})
    print(f"✓ Created Classifier: {clf.to_dict()}")
except Exception as e:
    print(f"✗ Failed to create Classifier: {e}")

try:
    tp = TrainingParameters(num_iterations=100)
    print(f"✓ Created TrainingParameters: {tp.to_dict()}")
except Exception as e:
    print(f"✗ Failed to create TrainingParameters: {e}")

try:
    gsp = GridSearchParameters({'lr': [0.01, 0.1]})
    combos = gsp.get_parameter_combinations()
    print(f"✓ Created GridSearchParameters with {len(combos)} combinations")
except Exception as e:
    print(f"✗ Failed to create GridSearchParameters: {e}")

print("\nAll basic tests completed!")
