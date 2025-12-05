"""
Module: test_orchestrator.py
Author: Antonio Ciociola

Test file for development system orchestrator
"""
import sys
import os

# Add parent directory to path for imports (go up to src/)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from development_system.training_orchestrator import TrainingOrchestrator
from development_system.validation_orchestrator import ValidationOrchestrator
from development_system.testing_orchestrator import TestingOrchestrator
from development_system.learning_curve_model import LearningCurveModel
from development_system.learning_curve_view import LearningCurveView
from development_system.validation_report_model import ValidationReportModel
from development_system.testing_report_model import TestingReportModel


def test_training_orchestrator():
    """Test the training orchestrator"""
    print("\n=== Testing TrainingOrchestrator ===")
    
    training_orch = TrainingOrchestrator()
    
    # Test setParameters
    params = {'num_iterations': 100, 'learning_rate': 0.01}
    training_orch.setParameters(params)
    print(f"✓ Parameters set: {params}")
    
    # Test trainClassifier
    training_orch.trainClassifier()
    print("✓ Classifier trained")
    
    # Test getClassifier
    classifier = training_orch.getClassifier()
    print(f"✓ Classifier retrieved: {classifier}")
    
    return True


def test_learning_curve():
    """Test learning curve generation and display"""
    print("\n=== Testing Learning Curve ===")
    
    lc_model = LearningCurveModel()
    lc_view = LearningCurveView()
    
    # Generate learning curve
    learning_curve = lc_model.generateLearningCurve()
    print(f"✓ Learning curve generated")
    print(f"  Train sizes: {learning_curve.get_train_sizes()}")
    print(f"  Train scores sample: {learning_curve.get_train_scores()[:3]}")
    print(f"  Val scores sample: {learning_curve.get_val_scores()[:3]}")
    
    # Show learning curve
    lc_view.showLearningCurve(learning_curve)
    print("✓ Learning curve displayed and saved")
    
    return True


def test_validation_orchestrator():
    """Test validation orchestrator"""
    print("\n=== Testing ValidationOrchestrator ===")
    
    from development_system._learning_sets import LearningSets
    from development_system._grid_search_parameters import GridSearchParameters
    
    val_orch = ValidationOrchestrator()
    
    # Test retrieveAverageParameters
    avg_params = val_orch.retrieveAverageParameters()
    print(f"✓ Average parameters retrieved: {avg_params}")
    
    # Test gridSearch with proper arguments
    learning_sets = LearningSets()
    grid_params = GridSearchParameters({
        'hidden_layer_sizes': [(50,), (100, 50)],
        'max_iter': [100],
        'learning_rate_init': [0.001]
    })
    
    validation_report = val_orch.gridSearch(grid_params, learning_sets)
    print(f"✓ Grid search completed")
    print(f"  Configurations tested: {len(validation_report.get_configurations())}")
    print(f"  Scores: {validation_report.get_scores()}")
    
    return True


def test_testing_orchestrator():
    """Test testing orchestrator"""
    print("\n=== Testing TestingOrchestrator ===")
    
    from development_system._learning_sets import LearningSets
    
    test_orch = TestingOrchestrator()
    test_report_model = TestingReportModel()
    
    # Create learning sets
    learning_sets = LearningSets()
    
    # Create classifier params (best from validation)
    classifier_params = {
        'hidden_layer_sizes': (100, 50),
        'max_iter': 200,
        'learning_rate_init': 0.001
    }
    
    # Test classifier
    testing_report = test_orch.testClassifier(classifier_params, learning_sets)
    print("✓ Classifier tested")
    
    # Get test results from the report
    print(f"✓ Test results retrieved:")
    print(f"  Accuracy: {testing_report.get_accuracy():.4f}")
    print(f"  Precision: {testing_report.get_precision():.4f}")
    print(f"  Recall: {testing_report.get_recall():.4f}")
    print(f"  F1 Score: {testing_report.get_f1_score():.4f}")
    
    # Update report model
    test_report_model.updateReport(
        testing_report.get_accuracy(),
        testing_report.get_precision(),
        testing_report.get_recall(),
        testing_report.get_f1_score(),
        testing_report.get_confusion_matrix()
    )
    print("✓ Test report model updated")
    
    return True


def test_model_classes():
    """Test model classes"""
    print("\n=== Testing Model Classes ===")
    
    # Test LearningCurve
    from development_system._learning_curve import LearningCurve
    lc = LearningCurve([0.5, 0.6, 0.7], [0.45, 0.55, 0.65], [10, 20, 30])
    print(f"✓ LearningCurve created: {lc.to_dict()}")
    
    # Test ValidationReport
    from development_system._validation_report import ValidationReport
    vr = ValidationReport(
        best_params={'lr': 0.1},
        best_score=0.90,
        all_scores=[0.85, 0.90],
        param_combinations=[{'lr': 0.01}, {'lr': 0.1}]
    )
    print(f"✓ ValidationReport created")
    print(f"  Best score: {vr.get_best_score()}")
    
    # Test TestingReport
    from development_system._testing_report import TestingReport
    tr = TestingReport(0.92, 0.89, 0.91, 0.90, confusion_matrix=[[80, 10], [5, 85]])
    print(f"✓ TestingReport created")
    print(f"  Accuracy: {tr.get_accuracy()}")
    
    # Test Classifier
    from development_system._classifier import Classifier
    clf = Classifier('RandomForest', {'n_estimators': 100}, True)
    print(f"✓ Classifier created: {clf.to_dict()}")
    
    # Test LearningSets
    from development_system._learning_sets import LearningSets
    ls = LearningSets()  # Use default synthetic data
    print(f"✓ LearningSets created with synthetic data")
    print(f"  Training samples: {ls.get_train_features().shape[0]}")
    
    # Test TrainingParameters
    from development_system._training_parameters import TrainingParameters
    tp = TrainingParameters(num_iterations=150, learning_rate=0.05)
    print(f"✓ TrainingParameters created: {tp.to_dict()}")
    
    # Test GridSearchParameters
    from development_system._grid_search_parameters import GridSearchParameters
    gsp = GridSearchParameters({'lr': [0.01, 0.1], 'depth': [3, 5]})
    combinations = gsp.get_parameter_combinations()
    print(f"✓ GridSearchParameters created")
    print(f"  Combinations: {combinations}")
    
    return True


def run_all_tests():
    """Run all tests"""
    print("="*60)
    print("DEVELOPMENT SYSTEM TEST SUITE")
    print("="*60)
    
    tests = [
        ("Model Classes", test_model_classes),
        ("Training Orchestrator", test_training_orchestrator),
        ("Learning Curve", test_learning_curve),
        ("Validation Orchestrator", test_validation_orchestrator),
        ("Testing Orchestrator", test_testing_orchestrator),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success, None))
        except Exception as e:
            results.append((test_name, False, str(e)))
            print(f"✗ {test_name} failed: {e}")
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    for test_name, success, error in results:
        status = "✓ PASSED" if success else f"✗ FAILED"
        print(f"{status}: {test_name}")
        if error:
            print(f"  Error: {error}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("="*60)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
