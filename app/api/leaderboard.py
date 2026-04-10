"""
do not change part a

handles leaderboard (/leaderboard)
"""

from fastapi import APIRouter
from app.db.mysql import get_connection

router = APIRouter()

@router.get("/leaderboard")
def get_leaderboard():

    # before: direct connection without safety
    # after: wrapped in try/finally to always close connection
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT uid, name, elo_rating
            FROM users
            ORDER BY elo_rating DESC
        """)

        users = cursor.fetchall()

    # before: conn.close() only runs if no error
    # after: always closes connection even if error occurs
    finally:
        conn.close()

    # before: no handling for empty result
    # after: returns empty list if no users
    if not users:
        return []

    # convert to clean JSON
    result = []
    for user in users:
        result.append({
            "uid": user[0],
            "name": user[1],
            "rating": user[2]
        })

    return result