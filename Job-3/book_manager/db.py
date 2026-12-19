import mysql.connector
from flask import current_app, g
from mysql.connector.constants import ClientFlag


def connect(**options):
    config = current_app.config
    return mysql.connector.connect(
        host=config["MYSQL_HOST"],
        port=config["MYSQL_PORT"],
        user=config["MYSQL_USER"],
        password=config["MYSQL_PASSWORD"],
        charset="utf8mb4",
        connection_timeout=5,
        autocommit=True,
        # Count matched rows so saving an unchanged book succeeds.
        client_flags=[ClientFlag.FOUND_ROWS],
        **options,
    )


def get_db():
    if "mysql" not in g:
        g.mysql = connect(database="job3_books")
    return g.mysql


def close_db(error=None):
    connection = g.pop("mysql", None)
    if connection is not None:
        connection.close()
