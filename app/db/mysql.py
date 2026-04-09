#DO NOT MODIFY PART-A
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="arena"
    )
#DO NOT MODIFY PART-A