import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="3445",  # tu contraseña
        database="colo_api"
    )
    return connection
