"""
Module: test_ml_training.py
Author: Antonio Ciociola

Test file for actual machine learning training and validation with sklearn neural network
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import numpy as np
from development_system._learning_sets import LearningSets
from development_system._grid_search_parameters import GridSearchParameters
from development_system.training_orchestrator import TrainingOrchestrator
from development_system.validation_orchestrator import ValidationOrchestrator
from development_system.testing_orchestrator import TestingOrchestrator


def test_data_generation():
    """
    Test 1: Verify synthetic HVAC data generation
    """
    print("\n" + "="*60)
    print("TEST 1: Data Generation")
    print("="*60)
    
    learning_sets = LearningSets()
    
    # Check training set
    X_train = learning_sets.get_train_features()
    y_train = learning_sets.get_train_labels()
    assert X_train.shape == (600, 7), f"Expected (600, 7) training features, got {X_train.shape}"
    assert y_train.shape == (600,), f"Expected (600,) training labels, got {y_train.shape}"
    
    # Check validation set
    X_val = learning_sets.get_validation_features()
    y_val = learning_sets.get_validation_labels()
    assert X_val.shape == (200, 7), f"Expected (200, 7) validation features, got {X_val.shape}"
    assert y_val.shape == (200,), f"Expected (200,) validation labels, got {y_val.shape}"
    
    # Check test set
    X_test = learning_sets.get_test_features()
    y_test = learning_sets.get_test_labels()
    assert X_test.shape == (200, 7), f"Expected (200, 7) test features, got {X_test.shape}"
    assert y_test.shape == (200,), f"Expected (200,) test labels, got {y_test.shape}"
    
    # Check class distribution
    unique_classes = np.unique(y_train)
    assert len(unique_classes) == 3, f"Expected 3 classes, got {len(unique_classes)}"
    assert set(unique_classes) == {0, 1, 2}, f"Expected classes {0, 1, 2}, got {unique_classes}"
    
    print("✓ Training set: 600 samples, 7 features")
    print("✓ Validation set: 200 samples, 7 features")
    print("✓ Test set: 200 samples, 7 features")
    print("✓ All 3 classes present (Off, LowPower, HighPower)")
    print(f"✓ Class distribution in training: {np.bincount(y_train)}")
    print("✓ PASSED: Data Generation")


def test_single_training():
    """
    Test 2: Train a single neural network classifier
    """
    print("\n" + "="*60)
    print("TEST 2: Single Training")
    print("="*60)
    
    learning_sets = LearningSets()
    X_train = learning_sets.get_train_features()
    y_train = learning_sets.get_train_labels()
    
    # Train classifier
    trainer = TrainingOrchestrator()
    params = {
        'hidden_layer_sizes': (100, 50),
        'max_iter': 200,
        'learning_rate_init': 0.001
    }
    trainer.setParameters(params)
    trainer.trainClassifier(X_train, y_train)
    
    # Check classifier
    classifier = trainer.getClassifier()
    assert classifier is not None, "Classifier should not be None"
    assert classifier['type'] == 'MLPClassifier', "Classifier should be MLPClassifier"
    assert classifier['trained'] == True, "Classifier should be marked as trained"
    assert classifier['n_features'] == 7, "Should have 7 features"
    assert classifier['n_classes'] == 3, "Should have 3 classes"
    
    # Test predictions
    predictions = trainer.predict(X_train[:10])
    assert predictions.shape == (10,), f"Expected 10 predictions, got {predictions.shape}"
    assert all(p in [0, 1, 2] for p in predictions), "Predictions should be in {0, 1, 2}"
    
    print(f"✓ Trained MLPClassifier with hidden layers: {params['hidden_layer_sizes']}")
    print(f"✓ Model successfully makes predictions")
    print(f"✓ Sample predictions: {predictions}")
    print("✓ PASSED: Single Training")


def test_grid_search_validation():
    """
    Test 3: Perform grid search with multiple parameter combinations
    """
    print("\n" + "="*60)
    print("TEST 3: Grid Search Validation")
    print("="*60)
    
    learning_sets = LearningSets()
    
    # Define grid search parameters for neural network
    param_grid = {
        'hidden_layer_sizes': [(50,), (100, 50)],
        'max_iter': [100, 200],
        'learning_rate_init': [0.001, 0.01]
    }
    grid_params = GridSearchParameters(param_grid)
    
    # Check number of combinations
    combinations = grid_params.get_parameter_combinations()
    expected_combinations = 2 * 2 * 2  # 8 combinations
    assert len(combinations) == expected_combinations, \
        f"Expected {expected_combinations} combinations, got {len(combinations)}"
    
    print(f"✓ Testing {len(combinations)} parameter combinations")
    
    # Perform grid search
    validator = ValidationOrchestrator()
    validation_report = validator.gridSearch(grid_params, learning_sets)
    
    # Check validation report
    assert validation_report is not None, "Validation report should not be None"
    best_params = validation_report.get_best_params()
    best_score = validation_report.get_best_score()
    
    assert best_params is not None, "Best parameters should not be None"
    assert best_score > 0, f"Best score should be positive, got {best_score}"
    assert best_score <= 1.0, f"Best score should be <= 1.0, got {best_score}"
    
    print(f"✓ Best validation score: {best_score:.4f}")
    print(f"✓ Best parameters: {best_params}")
    print("✓ PASSED: Grid Search Validation")


def test_full_pipeline():
    """
    Test 4: Complete training pipeline with validation and testing
    """
    print("\n" + "="*60)
    print("TEST 4: Full Pipeline (Train + Validate + Test)")
    print("="*60)
    
    # Generate data
    learning_sets = LearningSets()
    
    # Simple grid search (2 configs for speed)
    param_grid = {
        'hidden_layer_sizes': [(50,), (100, 50)],
        'max_iter': [150],
        'learning_rate_init': [0.001]
    }
    grid_params = GridSearchParameters(param_grid)
    
    # Validation
    print("\nPhase 1: Validation with Grid Search")
    validator = ValidationOrchestrator()
    validation_report = validator.gridSearch(grid_params, learning_sets)
    best_params = validation_report.get_best_params()
    print(f"Best validation params: {best_params}")
    print(f"Best validation score: {validation_report.get_best_score():.4f}")
    
    # Testing
    print("\nPhase 2: Testing with Best Parameters")
    tester = TestingOrchestrator()
    testing_report = tester.testClassifier(best_params, learning_sets)
    
    # Check results
    accuracy = testing_report.get_accuracy()
    precision = testing_report.get_precision()
    recall = testing_report.get_recall()
    f1 = testing_report.get_f1_score()
    
    assert 0 <= accuracy <= 1, f"Accuracy should be in [0,1], got {accuracy}"
    assert 0 <= precision <= 1, f"Precision should be in [0,1], got {precision}"
    assert 0 <= recall <= 1, f"Recall should be in [0,1], got {recall}"
    assert 0 <= f1 <= 1, f"F1 should be in [0,1], got {f1}"
    
    print(f"\n✓ Test Accuracy:  {accuracy:.4f}")
    print(f"✓ Test Precision: {precision:.4f}")
    print(f"✓ Test Recall:    {recall:.4f}")
    print(f"✓ Test F1 Score:  {f1:.4f}")
    print("✓ PASSED: Full Pipeline")


def test_feature_engineering():
    """
    Test 5: Verify feature engineering matches HVAC specification
    """
    print("\n" + "="*60)
    print("TEST 5: Feature Engineering Verification")
    print("="*60)
    
    learning_sets = LearningSets()
    X_sample = learning_sets.get_train_features()[0]
    
    # Check all 7 features are present
    assert len(X_sample) == 7, f"Expected 7 features, got {len(X_sample)}"
    
    # Feature descriptions
    feature_names = [
        "mean_gen_power (W)",
        "solar_share (ratio)",
        "delta_T_target (°C)",
        "delta_T_out (°C)",
        "num_temp_changes",
        "time_of_day (0-3)",
        "day_season (0-3)"
    ]
    
    print("✓ All 7 HVAC features present:")
    for i, name in enumerate(feature_names):
        print(f"  {i}: {name} = {X_sample[i]:.2f}")
    
    # Verify time_of_day and day_season are categorical
    X_all = learning_sets.get_train_features()
    time_of_day_vals = np.unique(X_all[:, 5])
    day_season_vals = np.unique(X_all[:, 6])
    
    assert all(v in [0, 1, 2, 3] for v in time_of_day_vals), \
        "time_of_day should be in {0,1,2,3}"
    assert all(v in [0, 1, 2, 3] for v in day_season_vals), \
        "day_season should be in {0,1,2,3}"
    
    print("✓ Categorical features correctly encoded")
    print("✓ PASSED: Feature Engineering")


def test_model_performance():
    """
    Test 6: Verify model achieves reasonable performance
    """
    print("\n" + "="*60)
    print("TEST 6: Model Performance Verification")
    print("="*60)
    
    learning_sets = LearningSets()
    
    # Train with good parameters
    trainer = TrainingOrchestrator()
    params = {
        'hidden_layer_sizes': (100, 50),
        'max_iter': 300,
        'learning_rate_init': 0.001
    }
    trainer.setParameters(params)
    trainer.trainClassifier(
        learning_sets.get_train_features(),
        learning_sets.get_train_labels()
    )
    
    # Test on all sets
    X_train = learning_sets.get_train_features()
    y_train = learning_sets.get_train_labels()
    X_test = learning_sets.get_test_features()
    y_test = learning_sets.get_test_labels()
    
    train_pred = trainer.predict(X_train)
    test_pred = trainer.predict(X_test)
    
    train_acc = np.mean(train_pred == y_train)
    test_acc = np.mean(test_pred == y_test)
    
    print(f"✓ Training accuracy: {train_acc:.4f}")
    print(f"✓ Test accuracy: {test_acc:.4f}")
    
    # Model should perform better than random (33.3% for 3 classes)
    assert train_acc > 0.4, f"Training accuracy too low: {train_acc:.4f}"
    assert test_acc > 0.35, f"Test accuracy too low: {test_acc:.4f}"
    
    print("✓ Model performs better than random baseline")
    print("✓ PASSED: Model Performance")


def run_all_tests():
    """
    Run all ML training tests
    """
    print("\n" + "="*70)
    print("MACHINE LEARNING TRAINING TEST SUITE FOR SMART HVAC")
    print("="*70)
    
    tests = [
        ("Data Generation", test_data_generation),
        ("Single Training", test_single_training),
        ("Grid Search Validation", test_grid_search_validation),
        ("Full Pipeline", test_full_pipeline),
        ("Feature Engineering", test_feature_engineering),
        ("Model Performance", test_model_performance)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"\n✗ FAILED: {name}")
            print(f"  Error: {str(e)}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*70)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    if failed > 0:
        print(f"WARNING: {failed} tests failed")
    else:
        print("SUCCESS: All tests passed! ✓")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
