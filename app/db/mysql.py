#DO NOT MODIFY PART-A
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="testuser",
        password="testpass",
        database="arena"
    )
#DO NOT MODIFY PART-A