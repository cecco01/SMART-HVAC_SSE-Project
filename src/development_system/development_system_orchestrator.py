"""
Module: development_system_orchestrator.py
Author: Antonio Ciociola

Classes:
    DevelopmentSystemOrchestrator: main class that represents the main logic of
    the development system
"""
import json

from development_system.configuration_parameters import ConfigurationParameters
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

    def developClassifier(self):
        """
        This method represents the behavior of the development system, following the
        sequence diagram: developClassifier. It manages the iterative process of training,
        validation, and testing until a valid classifier is developed.
        :return:
        """
        print("Development System started")
        
        stop_and_go = None
        # If the service flag is false, the stop and go interaction pattern is used
        if not self._service_flag:
            with open("data/stop&go.json", 'r', encoding='utf_8') as stop_and_go_file:
                stop_and_go = json.load(stop_and_go_file)

        # Step 1: Retrieve average parameters from validation orchestrator
        average_parameters = self.validation_orchestrator.retrieveAverageParameters()
        print(f"Average parameters retrieved: {average_parameters}")

        classifier_is_valid = False
        
        while not classifier_is_valid:
            satisfied_with_learning_curve = False
            
            # Step 2: Training loop with learning curve analysis
            while not satisfied_with_learning_curve:
                if stop_and_go is None:
                    # Simulate ML engineer selecting number of iterations
                    num_iterations = self.dev_sys_io.get_num_iterations()
                else:
                    num_iterations = stop_and_go.get("num_iterations", 100)
                
                print(f"Setting number of iterations: {num_iterations}")
                
                # Step 2.1: Set parameters for training
                self.training_orchestrator.setParameters({'num_iterations': num_iterations})
                
                # Step 2.2: Train classifier
                self.training_orchestrator.trainClassifier()
                
                # Step 2.3: Generate learning curve
                learning_curve = self.learning_curve_model.generateLearningCurve()
                
                # Step 2.4: Show learning curve
                self.learning_curve_view.showLearningCurve(learning_curve)
                
                # ML engineer checks the learning curve
                if stop_and_go is None:
                    decision = input("Satisfied with learning curve? (yes/no): ")
                    satisfied_with_learning_curve = (decision.lower() == 'yes')
                else:
                    satisfied_with_learning_curve = stop_and_go.get("satisfied_learning_curve", True)
            
            # Step 3: Start validation with grid search
            print("Starting validation with grid search...")
            validation_report = self.validation_orchestrator.gridSearch(self.training_orchestrator)
            
            # Step 3.2: Show validation report
            self.validation_report_view.showValidationReport(validation_report)
            
            # ML engineer checks validation report
            if stop_and_go is None:
                decision = input("Is validation satisfactory? (yes/no): ")
                classifier_is_valid = (decision.lower() == 'yes')
            else:
                classifier_is_valid = stop_and_go.get("validation_passed", True)
        
        # Step 4: Test classifier
        print("Testing classifier on test set...")
        classifier = self.training_orchestrator.getClassifier()
        self.testing_orchestrator.testClassifier(classifier)
        
        # Step 4.2: Update test report
        test_results = self.testing_orchestrator.getTestResults()
        self.testing_report_model.updateReport(
            test_results['accuracy'],
            test_results['precision'],
            test_results['recall'],
            test_results['f1_score'],
            test_results['confusion_matrix']
        )
        
        # Step 4.3: Show test report
        test_report = self.testing_report_model.getReport()
        self.testing_report_view.showTestReport(test_report)
        
        # ML engineer decides to accept or reject classifier
        if stop_and_go is None:
            decision = input("Accept classifier? (yes/no): ")
            test_passed = (decision.lower() == 'yes')
        else:
            test_passed = stop_and_go.get("test_passed", True)
        
        # Step 5: Classifier decision
        if test_passed:
            print("Test passed, sending classifier to production...")
            # Step 5.1: Send classifier
            self.devsys_comm_controller.sendClassifier(classifier)
        else:
            print("Test failed, classifier not deployed")


if __name__ == "__main__":
    development_orchestrator = DevelopmentSystemOrchestrator()
    development_orchestrator.developClassifier()
