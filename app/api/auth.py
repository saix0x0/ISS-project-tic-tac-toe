#DO NOT CHANGE PART A

from fastapi import APIRouter, HTTPException
from app.db.mysql import get_connection

router = APIRouter()

@router.post("/login")
def login(uid: str, name: str):
    if not uid or not name:
        raise HTTPException(status_code=400, detail="invalid input")

    # before: direct connection without safety
    # after: wrapped in try/finally to always close connection
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # before: select * (unnecessary data)
        # after: select only uid (cleaner and efficient)
        cursor.execute("SELECT uid FROM users WHERE uid = %s", (uid,))
        user = cursor.fetchone()

        if not user:
            cursor.execute(
                "INSERT INTO users (uid, name) VALUES (%s, %s)",
                (uid, name)
            )

        cursor.execute(
            "UPDATE users SET is_online = TRUE WHERE uid = %s",
            (uid,)
        )

        conn.commit()

    # before: conn.close() only runs if no error
    # after: always closes connection even if error occurs
    finally:
        conn.close()

    return {
        "message": "login successful",
        "uid": uid
    }
#DO NOT CHANGE PART A