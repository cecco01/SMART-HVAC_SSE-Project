"""
Module: development_system_orchestrator.py
Author: Antonio Ciociola

Classes:
    DevelopmentSystemOrchestrator: main class that represents the main logic of
    the development system
"""
import json
import random
import logging
import utility.colored_logging
from threading import Thread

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

# ANSI color codes
COLORS = {
    'DEBUG': '\033[36m',     # Cyan
    'INFO': '\033[32m',      # Green
    'WARNING': '\033[33m',   # Yellow
    'ERROR': '\033[31m',     # Red
    'CRITICAL': '\033[35m',  # Magenta
}
RESET = '\033[0m'


class ColorFormatter(logging.Formatter):
    def format(self, record):
        color = COLORS.get(record.levelname, RESET)
        message = super().format(record)
        return f"{color}{message}{RESET}"


handler = logging.StreamHandler()
handler.setFormatter(ColorFormatter("[%(levelname)s] %(message)s"))

logging.basicConfig(level=logging.DEBUG, handlers=[handler])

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
            input("Enter number of iterations for training")
            num_iterations = self.dev_sys_io.get_num_iterations()
        else:    
            num_iterations = random.randint(50, 150)
        logging.info(f"Number of iterations selected: {num_iterations}")
        return num_iterations
    
    def _getLearningCurveDecision(self):
        if not self._service_flag:
            input("Satisfied with learning curve?")
            satisfied_with_learning_curve = self.dev_sys_io.decision_learning_curve()
        else:
            satisfied_with_learning_curve = random.choice([True, False])
        logging.info(f"Learning curve satisfaction: {satisfied_with_learning_curve}")
        return satisfied_with_learning_curve

    def _getValidationReportDecision(self):
        if not self._service_flag:
            input("Is validation satisfactory?")
            classifier_is_valid = self.dev_sys_io.decision_validation()
        else:
            classifier_is_valid = random.choice([True, False])
        logging.info(f"Validation satisfaction: {classifier_is_valid}")
        return classifier_is_valid
    
    def _getTestDecision(self):
        if not self._service_flag:
            input("Accept classifier?")
            test_passed = self.dev_sys_io.decision_test()
        else:
            test_passed = random.choice([True, False])
        logging.info(f"Test passed: {test_passed}")
        return test_passed

    def developClassifier(self):
        """
        This method represents the behavior of the development system, following the
        sequence diagram: developClassifier. It manages the iterative process of training,
        validation, and testing until a valid classifier is developed.
        :return:
        """
        from development_system._grid_search_parameters import GridSearchParameters
        
        logging.info("DEVELOPMENT SYSTEM STARTED")
        logging.warning(f"{ConfigurationParameters.DEVELOPMENT_IP} {ConfigurationParameters.DEVELOPMENT_PORT}")
        # Start the Flask listener as a daemon thread
        listener = Thread(target=self.dev_sys_io.listener,
                        args=(ConfigurationParameters.DEVELOPMENT_IP,
                              ConfigurationParameters.DEVELOPMENT_PORT),
                        daemon=True)
        listener.start()
        logging.info(f"Flask listener started on {ConfigurationParameters.DEVELOPMENT_IP}:{ConfigurationParameters.DEVELOPMENT_PORT}")
        
        stop_and_go = self._loadStopAndGo()

        # Step 1.1: Get learning sets from communication controller
        logging.info(f"Waiting for learning sets...")
        learning_sets = self.dev_sys_io.getLearningSets()
        logging.info(f"Learning sets received")
        logging.debug(f"  Training samples: {learning_sets.get_train_features().shape[0]}")
        logging.debug(f"  Validation samples: {learning_sets.get_validation_features().shape[0]}")
        logging.debug(f"  Test samples: {learning_sets.get_test_features().shape[0]}")

        # Step 1.2: Retrieve average parameters from validation orchestrator
        average_parameters = self.validation_orchestrator.retrieveAverageParameters()
        logging.info(f"Average parameters retrieved: {average_parameters}")

        classifier_is_valid = False
        validation_iteration = 0
        
        while not classifier_is_valid:
            validation_iteration += 1
            logging.info(f"\n{'='*70}")
            logging.info(f"VALIDATION ITERATION {validation_iteration}")
            logging.info(f"{'='*70}\n")
            
            satisfied_with_learning_curve = False
            training_iteration = 0
            
            # Step 2: Training loop with learning curve analysis
            while not satisfied_with_learning_curve:
                training_iteration += 1
                logging.info(f"--- Training Iteration {training_iteration} ---")

                num_iterations = self._getNumIterations()
                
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
                    logging.info("Learning curve not satisfactory, training again...")
            
            # Step 3: Start validation with grid search
            logging.info(f"\n{'='*70}")
            logging.info("VALIDATION PHASE - Grid Search")
            logging.info(f"{'='*70}\n")
            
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
            logging.info(f"Best validation score: {best_score:.4f}")
            logging.info(f"Best parameters: {best_params}")

            classifier_is_valid = self._getValidationReportDecision()
            
            if not classifier_is_valid:
                logging.info("Validation not satisfactory, restarting training...")
            
        # Step 4: Test classifier with best parameters
        logging.info(f"\n{'='*70}")
        logging.info("TESTING PHASE")
        logging.info(f"{'='*70}\n")
        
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
        
        logging.info(f"✓ Test Results:")
        logging.info(f"  Accuracy:  {testing_report.get_accuracy():.4f}")
        logging.info(f"  Precision: {testing_report.get_precision():.4f}")
        logging.info(f"  Recall:    {testing_report.get_recall():.4f}")
        logging.info(f"  F1 Score:  {testing_report.get_f1_score():.4f}")
        
        # ML engineer decides to accept or reject classifier
        test_passed = self._getTestDecision()
        
        # Step 5: Classifier decision
        logging.info(f"\n{'='*70}")
        logging.info("CLASSIFIER DECISION")
        logging.info(f"{'='*70}\n")
        
        if test_passed:
            logging.info("✓ Test passed! Sending classifier to production...")
            # Step 5.1: Send classifier - get the actual trained classifier
            classifier = self.testing_orchestrator.getTestResults()
            self.dev_sys_io.sendClassifier(classifier.get_classifier())
            logging.info("✓ Classifier successfully deployed to production!")
        else:
            logging.info("✗ Test failed, classifier not deployed")
        
        logging.info(f"\n{'='*70}")
        logging.info("DEVELOPMENT SYSTEM COMPLETED")
        logging.info(f"{'='*70}\n")


if __name__ == "__main__":
    development_orchestrator = DevelopmentSystemOrchestrator()
    development_orchestrator.developClassifier()
