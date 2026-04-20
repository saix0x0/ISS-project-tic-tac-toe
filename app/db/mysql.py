import os
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "testuser"),
        password=os.getenv("MYSQL_PASSWORD", "testpass"),
        database=os.getenv("MYSQL_DB", "arena"),
    )

def init_db():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                uid VARCHAR(255) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                elo_rating INT DEFAULT 1000,
                is_online BOOLEAN DEFAULT FALSE
            )
        """)
        conn.commit()
    finally:
        conn.close()
