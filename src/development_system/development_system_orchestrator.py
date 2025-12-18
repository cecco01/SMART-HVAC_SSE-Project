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
from time import sleep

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

    def _getNumIterations(self):
        if not self._service_flag:
            input("Enter number of iterations for training...")
            num_iterations = self.dev_sys_io.get_num_iterations()
        else:    
            num_iterations = random.randint(50, 150)
        logging.info(f"Number of iterations selected: {num_iterations}")
        return num_iterations
    
    def _getLearningCurveDecision(self):
        if not self._service_flag:
            input("Satisfied with learning curve?...")
            satisfied_with_learning_curve = self.dev_sys_io.decision_learning_curve()
        else:
            satisfied_with_learning_curve = random.choice([True, False])
        logging.info(f"Learning curve satisfaction: {satisfied_with_learning_curve}")
        return satisfied_with_learning_curve

    def _getValidationReportDecision(self):
        if not self._service_flag:
            input("Choose one of the top 5 models (1-5) or reject all (action: reject)")
            action, selected_model = self.dev_sys_io.decision_validation()
        else:
            # In automated mode, randomly accept a model or reject
            import random
            if random.choice([True, False]):
                action = "accept"
                selected_model = random.randint(1, 5)
            else:
                action = "reject"
                selected_model = None
        
        logging.info(f"Validation decision - Action: {action}, Selected Model: {selected_model}")
        return action, selected_model
    
    def _getTestDecision(self):
        if not self._service_flag:
            input("Accept classifier?")
            test_passed = self.dev_sys_io.decision_test()
        else:
            # TODO
            # test_passed = random.choice([True, False])
            test_passed = random.choice([True])
        logging.info(f"Test passed: {test_passed}")
        return test_passed
    
    def _calculate_average_parameters(self, grid):
        # Get average parameters from grid search configuration
        avg_layers = (grid.get('min_layers', 1) + grid.get('max_layers', 2)) // 2
        avg_neurons = (grid.get('min_neurons', 50) + grid.get('max_neurons', 100)) // 2
        
        average_parameters = {
            'hidden_layer_sizes': tuple([avg_neurons] * avg_layers)
        }
        return average_parameters

    def developClassifier(self):
        """
        This method represents the behavior of the development system, following the
        sequence diagram: developClassifier. It manages the iterative process of training,
        validation, and testing until a valid classifier is developed.
        :return:
        """
        from development_system._grid_search_parameters import GridSearchParameters
        
        logging.info("DEVELOPMENT SYSTEM STARTED\n")
        
        # Start the Flask listener as a daemon thread
        listener = Thread(target=self.dev_sys_io.listener,
                        args=(ConfigurationParameters.DEVELOPMENT_IP,
                              ConfigurationParameters.DEVELOPMENT_PORT),
                        daemon=True)
        listener.start()

        sleep(1)

        i = 0
        while 1:

            i+=1

            # Get parameters set from ML engineer
            parameters = self.dev_sys_io.getParameters()
            logging.debug(f"Parameters received from ML engineer: {parameters}")


            # Get overfitting tolerance from parameters
            overfitting_tolerance = parameters.get('overfitting_tolerance')


            grid = parameters.get('grid_search')
            TrainingOrchestrator.learning_rate = parameters.get('learning_rate')

            # Get average parameters from grid search configuration

            average_parameters = self._calculate_average_parameters(grid)
            logging.debug(f"Average parameters selected for training: {average_parameters}")

            # Step 1.1: Get learning sets from communication controller
            logging.info(f"Waiting for learning sets...")
            
            learning_sets = self.dev_sys_io.getLearningSets()

            # After receiving learning sets, sendtimestamp
            self.dev_sys_io.send_timestamp(f"start {i}")
            
            logging.debug(f"Learning sets received")
            logging.debug(f"  Training samples: {learning_sets.get_train_features().shape[0]}")
            logging.debug(f"  Validation samples: {learning_sets.get_validation_features().shape[0]}")
            logging.debug(f"  Test samples: {learning_sets.get_test_features().shape[0]}")
            
            X_train = learning_sets.get_train_features()
            y_train = learning_sets.get_train_labels()

            self.training_orchestrator.setTrainData(X_train, y_train)
            
            classifier_is_valid = False
            validation_iteration = 0
            best_params = None  # Will store selected model's parameters
            selected_classifier = None  # Will store the selected trained classifier
            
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
                    logging.info(f"--- Training Iteration {training_iteration} ---\n")

                    num_iterations = self._getNumIterations()
                    
                    # Step 2.1: Set parameters for training
                    from development_system._training_parameters import TrainingParameters
                    
                    # Extract num_layers and num_neurons from average_parameters
                    hidden_layer_sizes = average_parameters['hidden_layer_sizes']
                    num_layers = len(hidden_layer_sizes)
                    num_neurons = hidden_layer_sizes[0]
                    
                    training_params = TrainingParameters(
                        num_iterations=num_iterations,
                        num_layers=num_layers,
                        num_neurons=num_neurons
                    )
                    
                    self.training_orchestrator.setParameters(training_params)
                    
                    # Step 2.2: Train classifier with learning sets

                    self.training_orchestrator.trainClassifier()
                    
                    # Step 2.3: Generate learning curve
                    learning_curve = self.learning_curve_model.generateLearningCurve(self.training_orchestrator)
                    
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
                grid_params = GridSearchParameters(
                    min_layers=grid['min_layers'],
                    step_layers=grid['step_layers'],
                    max_layers=grid['max_layers'],
                    min_neurons=grid['min_neurons'],
                    step_neurons=grid['step_neurons'],
                    max_neurons=grid['max_neurons']
                )
                
                validation_report = self.validation_orchestrator.gridSearch(grid_params, num_iterations, learning_sets, overfitting_tolerance)
                
                # Step 3.2: Show validation report
                self.validation_report_view.showValidationReport(validation_report)
                
                # ML engineer chooses a model or rejects all
                action, selected_model = self._getValidationReportDecision()
                
                if action == "accept":
                    # Get the selected classifier (1-indexed from user, 0-indexed in list)
                    selected_classifier = validation_report.best_classifiers[selected_model - 1]
                    
                    logging.info(f"Selected Model {selected_model}:")
                    logging.info(f"  Architecture: {selected_classifier.num_layers} layers x {selected_classifier.num_neurons} neurons")
                    logging.info(f"  Validation error: {selected_classifier.validation_error:.6f}")
                    logging.info(f"  Training error: {selected_classifier.training_error:.6f}")
                    
                    classifier_is_valid = True
                else:
                    logging.info("All models rejected, restarting training...")
                    classifier_is_valid = False
                
            # Step 4: Test classifier with selected pre-trained classifier
            logging.info(f"\n{'='*70}")
            logging.info("TESTING PHASE")
            logging.info(f"{'='*70}\n")
            
            # Use the selected model's pre-trained classifier
            testing_report = self.testing_orchestrator.testClassifier(selected_classifier, learning_sets)
            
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
            
            # ML engineer decides to accept or reject classifier
            test_passed = self._getTestDecision()
            
            # Step 5: Classifier decision
            logging.info(f"\n{'='*70}")
            logging.info("CLASSIFIER DECISION")
            logging.info(f"{'='*70}\n")
            
            if test_passed:
                logging.info(f"✓ Test passed! Sending classifier to production...")
                # Step 5.1: Send classifier - get the classifier object
                classifier_obj = self.testing_orchestrator.getTestResults().get_classifier()
                self.dev_sys_io.sendClassifier(classifier_obj.model)
                logging.info(f"✓ Classifier successfully deployed to production!")
            else:
                self.dev_sys_io.send_restart_configuration()
                logging.warning("✗ Test failed, classifier not deployed")

            self.dev_sys_io.send_timestamp(f"end {i}")
            
            logging.info(f"\n{'='*70}")
            logging.info("DEVELOPMENT SYSTEM COMPLETED")
            logging.info(f"{'='*70}\n")

    def start(self):
        """
        Start the development system orchestrator.
        """
        self.developClassifier()

if __name__ == "__main__":
    development_orchestrator = DevelopmentSystemOrchestrator()
    development_orchestrator.developClassifier()
