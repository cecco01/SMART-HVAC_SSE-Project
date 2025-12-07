"""
Module: label_storage_controller.py
Author: Francesco Barcherini

Classes:
    LabelsBufferController: class which is used to handle the storage of labels
"""
from database.database_manager import DatabaseManager
from evaluation_system.label import Label
from evaluation_system.configuration_parameters import ConfigurationParameters


class LabelsBufferController:
    """
    This class is used to handle the storage of labels
    """
    def __init__(self, db_name):
        """
        Constructor of the class, it contains a reference to a DatabaseManager instance
        that is used to handle the connection with the db, execute commit queries and
        select queries
        :param
            db_name: name of the db
        """
        self.db = DatabaseManager(db_name)

    def create_labels_table(self):
        """
        This method is used to create the table containing the labels
        """
        table = "labels"
        query = f"DROP TABLE if exists {table};"
        self.db.commit_query(query)
        query = f"CREATE TABLE if not exists {table} (" \
                "uuid VARCHAR(255)," \
                "power_level VARCHAR(15)," \
                "expert BOOLEAN," \
                "PRIMARY KEY (uuid, power_level, expert));"

        self.db.commit_query(query)

    def store_label(self, label):
        """
        This method is used to store an object corresponding to a label in the database
        :param
            label: label to be stored
        """
        uuid = label.get_uuid()
        power_level = label.get_power_level()
        expert = label.get_expert()

        table = "labels"
        query = f"INSERT INTO {table} VALUES (\"{uuid}\", \"{power_level}\", {expert});"
        self.db.commit_query(query)

    def remove_label(self, labels):
        """
        This method is used to remove a list of labels from the database
        :param
            labels: list of labels to be removed
        """
        table = "labels"
        for label in labels:
            uuid = label.get_uuid()
            power_level = label.get_power_level()
            expert = label.get_expert()
            query = f"DELETE FROM {table} WHERE uuid=\"{uuid}\" " \
                    f"AND power_level={power_level} AND expert={expert};"
            self.db.commit_query(query)
    
    def delete_labels(self):
        """
        This method is used to delete all the labels stored in the database
        """
        table = "labels"
        query = f"DELETE FROM {table};"
        self.db.commit_query(query)

    # function used to get, ordered by uuid, a number of labels to generate
    # the evaluation report
    def get_stored_labels(self, num_labels = -1):
        """
        This method is used to apply a select query to get an ordered list of labels
        :param
            num_labels: number of labels to be returned
        :return:
            labels: list of pairs of labels (classifier label, expert label)
        """
        table = "labels"
        query = f"""
            SELECT t1.*, t2.*
            FROM {table} AS t1 
                JOIN {table} AS t2 
                ON t1.uuid = t2.uuid 
            WHERE t1.expert=0 AND t2.expert=1
            ORDER BY t1.uuid 
            LIMIT {2*num_labels};
        """
        rows = self.db.select_query(query)

        labels = []
        for row in rows:
            classifier_label = Label(row[0], row[1], row[2])
            expert_label = Label(row[3], row[4], row[5])
            labels.append((classifier_label, expert_label))
        return labels
    
    def get_num_labels(self):
        """
        This method is used to get the number of classifier labels stored in the database
        :return:
            num_labels: number of labels stored
        """
        table = "labels"
        query = f"""
            SELECT COUNT(t1.uuid)
            FROM {table} AS t1 
                JOIN {table} AS t2 
                ON t1.uuid = t2.uuid 
            WHERE t1.expert=0 AND t2.expert=1;
        """
        row = self.db.select_single_return(query)
        num_labels = row[0]
        return num_labels
    
    def labels_sufficient(self):
        """
        This method is used to check if the number of labels stored is sufficient to
        generate the evaluation report
        :return:
            sufficient: boolean value indicating if the number of labels is sufficient
        """
        num_labels = self.get_num_labels()
        required_labels = ConfigurationParameters.MIN_LABELS
        sufficient = num_labels >= required_labels
        return sufficient

