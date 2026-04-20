from threading import Lock
from app.db.mongo import get_all_images
from app.utils.facial_recognition_module import build_encodings_cache

_cache = {}
_lock = Lock()
_loaded = False

def load():
    global _loaded
    with _lock:
        data = get_all_images()  # {uid: image}
        encodings = build_encodings_cache(data)  # {uid: encoding}

        _cache.clear()
        _cache.update(encodings)

        _loaded = True
        print(f"[face_cache] loaded {len(_cache)} encodings")

def get_all():
    with _lock:
        if not _loaded:
            load()
        return dict(_cache)

def refresh():
    load()