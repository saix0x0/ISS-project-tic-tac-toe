from fastapi import APIRouter, HTTPException
from app.db.mysql import get_connection

router = APIRouter()

@router.post("/login")
def login(uid: str, name: str):
    if not uid or not name:
        raise HTTPException(status_code=400, detail="Invalid input")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE uid = %s", (uid,))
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
    conn.close()

    return {"message": "login successful", "uid": uid}