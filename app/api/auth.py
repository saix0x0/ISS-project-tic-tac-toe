from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field

from app.db.mysql import get_connection
from app.core import session, face_cache
from app.utils.facial_recognition_module import find_closest_match

router = APIRouter()

class LoginRequest(BaseModel):
    image: str = Field(min_length=100)

def _strip_data_uri(s: str) -> str:
    if s.startswith("data:"):
        comma = s.find(",")
        if comma != -1:
            return s[comma + 1:]
    return s

@router.post("/login")
def login(req: LoginRequest):
    image_b64 = _strip_data_uri(req.image)

    db_images = face_cache.get_all()
    if not db_images:
        raise HTTPException(status_code=503, detail="face DB empty")

    matched_uid = find_closest_match(image_b64, db_images)
    if matched_uid is None:
        raise HTTPException(status_code=401, detail="face not recognized")

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT uid, name FROM users WHERE uid = %s", (matched_uid,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=500, detail="user missing")

        uid, name = row

        cur.execute("UPDATE users SET is_online = TRUE WHERE uid = %s", (uid,))
        conn.commit()
    finally:
        conn.close()

    token = session.create_session(uid)
    return {"uid": uid, "name": name, "token": token}
