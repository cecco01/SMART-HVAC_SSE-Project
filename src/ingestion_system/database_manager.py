import sqlite3


class DatabaseManager:
    def __init__(self, db_path):
        # Initialize the DatabaseManager with a database path
        self.__db_path = db_path
        self.__connection = None
        self.__cursor = None
        self._initialize_database()

    def _initialize_database(self):
        # Create the database and the session table if they don't exist
        self.__connection = sqlite3.connect(self.__db_path, check_same_thread=False)
        self.__cursor = self.__connection.cursor()
        
        # Create the session table with separate columns for each record type
        create_table_query = """
        CREATE TABLE IF NOT EXISTS session (
            uuid TEXT PRIMARY KEY NOT NULL,
            sensors TEXT,
            relay TEXT,
            hvac TEXT,
            labels TEXT
        );
        """
        self.__cursor.execute(create_table_query)
        self.__connection.commit()

    def select_query(self, query, params=None):
        # Execute a SELECT query and return the results
        if params:
            self.__cursor.execute(query, params)
        else:
            self.__cursor.execute(query)
        return self.__cursor.fetchall()

    def commit_query(self, query, params=None):
        # Execute a query that modifies the database (INSERT, UPDATE, DELETE)
        if params:
            self.__cursor.execute(query, params)
        else:
            self.__cursor.execute(query)
        self.__connection.commit()

    def close(self):
        # Close the database connection
        if self.__connection:
            self.__connection.close()
