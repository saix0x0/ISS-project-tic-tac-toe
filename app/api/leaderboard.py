from fastapi import APIRouter
from app.db.mysql import get_connection

router = APIRouter()

@router.get("/leaderboard")
def get_leaderboard():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT uid, name, elo_rating
        FROM users
        ORDER BY elo_rating DESC
    """)

    users = cursor.fetchall()

    conn.close()

    # convert to clean JSON
    result = []
    for user in users:
        result.append({
            "uid": user[0],
            "name": user[1],
            "rating": user[2]
        })

    return result