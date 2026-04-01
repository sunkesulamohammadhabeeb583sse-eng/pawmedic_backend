from flask import current_app
from flask_mysqldb import MySQL

mysql = MySQL()


def get_db():
    """Get MySQL database cursor."""
    return mysql.connection.cursor()


def commit_db():
    """Commit the current transaction."""
    mysql.connection.commit()
