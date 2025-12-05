"""
Module: development_system_orchestrator.py
Author: Antonio Ciociola

Classes:
    DevelopmentSystemOrchestrator: main class that represents the main logic of
    the development system
"""
import json
import random

from development_system._configuration_parameters import ConfigurationParameters
from development_system.development_json_io import DevelopmentJsonIO
from development_system.training_orchestrator import TrainingOrchestrator
from development_system.validation_orchestrator import ValidationOrchestrator
from development_system.testing_orchestrator import TestingOrchestrator
from development_system.learning_curve_model import LearningCurveModel
from development_system.learning_curve_view import LearningCurveView
from development_system.validation_report_view import ValidationReportView
from development_system.testing_report_model import TestingReportModel
from development_system.testing_report_view import TestingReportView
from development_system.devsys_communication_controller import DevSysCommunicationController


class DevelopmentSystemOrchestrator:
    """
    This class represents the main logic of the development system, it handles
    everything related to the BPMN process DEVELOP CLASSIFIER
    """

    def __init__(self):
        """
        This is the constructor of the development orchestrator, it initializes the
        configuration parameters and the class attributes
        """
        # Initialize configuration parameters
        ConfigurationParameters.initialize_config_params()
        
        # Get references to other classes
        self.dev_sys_io = DevelopmentJsonIO.get_instance()
        self.training_orchestrator = TrainingOrchestrator()
        self.validation_orchestrator = ValidationOrchestrator()
        self.testing_orchestrator = TestingOrchestrator()
        self.learning_curve_model = LearningCurveModel()
        self.learning_curve_view = LearningCurveView()
        self.validation_report_view = ValidationReportView()
        self.testing_report_model = TestingReportModel()
        self.testing_report_view = TestingReportView()
        self.devsys_comm_controller = DevSysCommunicationController()
        
        self._service_flag = ConfigurationParameters.SERVICE_FLAG

    def _loadStopAndGo(self):
        """
        This method loads the stop&go configuration from file
        :return:
            Dictionary with stop&go parameters
        """
        stop_and_go = "Start"
        if not self._service_flag:
            with open("data/stop&go.json", 'r', encoding='utf_8') as stop_and_go_file:
                stop_and_go = json.load(stop_and_go_file)
        return stop_and_go

    def _storeStopAndGo(self, stop_and_go):
        """
        This method stores the stop&go configuration to file
        :param stop_and_go:
            Dictionary with stop&go parameters
        :return:
        """
        with open("data/stop&go.json", 'w', encoding='utf_8') as stop_and_go_file:
            json.dump(stop_and_go, stop_and_go_file, indent=2)

    def _getNumIterations(self):
        if not self._service_flag:
            num_iterations = self.dev_sys_io.get_num_iterations()
        else:    
            num_iterations = random.randint(50, 150)
        return num_iterations
    
    def _getLearningCurveDecision(self):
        if not self._service_flag:
            decision = input("Satisfied with learning curve? (yes/no): ")
            satisfied_with_learning_curve = (decision.lower() == 'yes')
        else:
            satisfied_with_learning_curve = random.choice([True, False]) 
        return satisfied_with_learning_curve

    def _getValidationReportDecision(self):
        if not self._service_flag:
            decision = input("Is validation satisfactory? (yes/no): ")
            classifier_is_valid = (decision.lower() == 'yes')
        else:
            classifier_is_valid = random.choice([True, False])
        return classifier_is_valid
    
    def _getTestDecision(self):
        if not self._service_flag:
            decision = input("Accept classifier? (yes/no): ")
            test_passed = (decision.lower() == 'yes')
        else:
            test_passed = random.choice([True, False])
        return test_passed

    def developClassifier(self):
        """
        This method represents the behavior of the development system, following the
        sequence diagram: developClassifier. It manages the iterative process of training,
        validation, and testing until a valid classifier is developed.
        :return:
        """
        from development_system._grid_search_parameters import GridSearchParameters
        
        print("\n" + "="*70)
        print("DEVELOPMENT SYSTEM STARTED")
        print("="*70)
        
        stop_and_go = self._loadStopAndGo()

        # Step 1.1: Get learning sets from communication controller
        learning_sets = self.devsys_comm_controller.getLearningSets()
        print(f"\n✓ Learning sets received")
        print(f"  Training samples: {learning_sets.get_train_features().shape[0]}")
        print(f"  Validation samples: {learning_sets.get_validation_features().shape[0]}")
        print(f"  Test samples: {learning_sets.get_test_features().shape[0]}")

        # Step 1.2: Retrieve average parameters from validation orchestrator
        average_parameters = self.validation_orchestrator.retrieveAverageParameters()
        print(f"\n✓ Average parameters retrieved: {average_parameters}")

        classifier_is_valid = False
        validation_iteration = 0
        
        while not classifier_is_valid:
            validation_iteration += 1
            print(f"\n{'='*70}")
            print(f"VALIDATION ITERATION {validation_iteration}")
            print(f"{'='*70}")
            
            satisfied_with_learning_curve = False
            training_iteration = 0
            
            # Step 2: Training loop with learning curve analysis
            while not satisfied_with_learning_curve:
                training_iteration += 1
                print(f"\n--- Training Iteration {training_iteration} ---")

                num_iterations = self._getNumIterations()
                
                print(f"Setting max_iter: {num_iterations}")
                
                # Step 2.1: Set parameters for training
                training_params = {
                    'hidden_layer_sizes': average_parameters.get('hidden_layer_sizes', (100, 50)),
                    'max_iter': num_iterations,
                    'learning_rate_init': average_parameters.get('learning_rate_init', 0.001)
                }
                self.training_orchestrator.setParameters(training_params)
                
                # Step 2.2: Train classifier with learning sets
                X_train = learning_sets.get_train_features()
                y_train = learning_sets.get_train_labels()
                self.training_orchestrator.trainClassifier(X_train, y_train)
                
                # Step 2.3: Generate learning curve
                learning_curve = self.learning_curve_model.generateLearningCurve()
                
                # Step 2.4: Show learning curve
                self.learning_curve_view.showLearningCurve(learning_curve)
                
                # ML engineer checks the learning curve
                satisfied_with_learning_curve = self._getLearningCurveDecision()
                
                if not satisfied_with_learning_curve:
                    print("Learning curve not satisfactory, training again...")
            
            # Step 3: Start validation with grid search
            print(f"\n{'='*70}")
            print("VALIDATION PHASE - Grid Search")
            print(f"{'='*70}")
            
            # Create grid search parameters
            grid_params = GridSearchParameters({
                'hidden_layer_sizes': [(50,), (100, 50), (100, 100)],
                'max_iter': [150, 200],
                'learning_rate_init': [0.001, 0.01]
            })
            
            validation_report = self.validation_orchestrator.gridSearch(grid_params, learning_sets)
            
            # Step 3.2: Show validation report
            self.validation_report_view.showValidationReport(validation_report)
            
            # Get best parameters from validation
            best_params = validation_report.get_best_params()
            best_score = validation_report.get_best_score()
            print(f"\n✓ Best validation score: {best_score:.4f}")
            print(f"✓ Best parameters: {best_params}")

            classifier_is_valid = self._getValidationReportDecision()
            
            if not classifier_is_valid:
                print("Validation not satisfactory, restarting training...")
            
        # Step 4: Test classifier with best parameters
        print(f"\n{'='*70}")
        print("TESTING PHASE")
        print(f"{'='*70}")
        
        best_params = validation_report.get_best_params()
        testing_report = self.testing_orchestrator.testClassifier(best_params, learning_sets)
        
        # Step 4.2: Update test report model
        self.testing_report_model.updateReport(
            testing_report.get_accuracy(),
            testing_report.get_precision(),
            testing_report.get_recall(),
            testing_report.get_f1_score(),
            testing_report.get_confusion_matrix()
        )
        
        # Step 4.3: Show test report
        test_report = self.testing_report_model.getReport()
        self.testing_report_view.showTestReport(test_report)
        
        print(f"\n✓ Test Results:")
        print(f"  Accuracy:  {testing_report.get_accuracy():.4f}")
        print(f"  Precision: {testing_report.get_precision():.4f}")
        print(f"  Recall:    {testing_report.get_recall():.4f}")
        print(f"  F1 Score:  {testing_report.get_f1_score():.4f}")
        
        # ML engineer decides to accept or reject classifier
        test_passed = self._getTestDecision()
        
        # Step 5: Classifier decision
        print(f"\n{'='*70}")
        print("CLASSIFIER DECISION")
        print(f"{'='*70}")
        
        if test_passed:
            print("✓ Test passed! Sending classifier to production...")
            # Step 5.1: Send classifier - get the actual trained classifier
            classifier = self.testing_orchestrator.getTestResults()
            self.devsys_comm_controller.sendClassifier(classifier.get_classifier())
            print("✓ Classifier successfully deployed to production!")
        else:
            print("✗ Test failed, classifier not deployed")
        
        print(f"\n{'='*70}")
        print("DEVELOPMENT SYSTEM COMPLETED")
        print(f"{'='*70}\n")


if __name__ == "__main__":
    development_orchestrator = DevelopmentSystemOrchestrator()
    development_orchestrator.developClassifier()
