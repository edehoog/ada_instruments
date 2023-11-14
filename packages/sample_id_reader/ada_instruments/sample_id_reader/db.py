import mysql.connector
from mysql.connector import Error as MySQLError

db_config = {
    'host': 'CHRONOS',
    'user': 'ada',
    'password': 'Berl1nguette',
    'database': 'sample_id',
}


class SampleDB:
    def __init__(self, **config):
        self.db = None
        self.cursor = None
        self._connect_to_db(**config)

    def _connect_to_db(self, **config):
        """
        Connects to the database.
        """
        try:
            self.db = mysql.connector.connect(**config)
            self.cursor = self.db.cursor()
        except MySQLError as e:
            print(f"MySQL connection error: {e}")
            raise

    def execute_query(self, command=None):
        """
        Executes a given command on the database.
        """
        try:
            self.cursor.execute(command)
        except MySQLError as e:
            print(f"MySQL error: {e}")
            raise

    def commit_transaction(self, id: int, path: str):
        """
        Commits the sample data (ID and path) to the database.

        :param id: The sample ID.
        :param path: The file path associated with the given sample ID.
        """
        sql = "INSERT INTO samples (id, path) VALUES (%s, %s)"
        val = (id, path)
        try:
            self.cursor.execute(sql, val)
            self.db.commit()
        except MySQLError as e:
            if e.errno == 1062:
                print(f"Duplicate entry error: Entry with id {id} already exists.")
            else:
                print("MySQL error: {}".format(e))
            self.db.rollback()

    def fetchone_transaction(self, id: int):
        """
        Gets the data associated with a given sample.

        :param id: The sample ID.
        :returns: The file path for the given sample ID.
        """

        sql = f"SELECT * FROM samples WHERE id = {id}"
        try:
            self.cursor.execute(sql)
            result = self.cursor.fetchone()
            if result is not None:
                return result[3]
        except MySQLError as e:
            print("MySQL error: {}".format(e))
            raise

    def close_connection(self):
        """
        Closes the connection with the database.
        """

        if self.db.is_connected():
            self.cursor.close()
            self.db.close()


if __name__ == "__main__":
    db = SampleDB(**db_config)
    result = db.fetchone_transaction(0)
    db.close_connection()
