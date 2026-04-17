import secrets
import time
from threading import Lock

SESSION_TTL_SECONDS = 86400

_sessions = {}
_lock = Lock()

def create_session(uid: str) -> str:
    token = secrets.token_urlsafe(32)
    with _lock:
        _sessions[token] = {"uid": uid, "created_at": time.time()}
    return token

def get_uid(token):
    if not token:
        return None
    with _lock:
        s = _sessions.get(token)
        if not s:
            return None
        if time.time() - s["created_at"] > SESSION_TTL_SECONDS:
            del _sessions[token]
            return None
        return s["uid"]

def destroy_session(token):
    if not token:
        return None
    with _lock:
        s = _sessions.pop(token, None)
        return s["uid"] if s else None
