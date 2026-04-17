from threading import Lock
from app.db.mongo import get_all_images

_cache = {}
_lock = Lock()
_loaded = False

def load():
    global _loaded
    with _lock:
        data = get_all_images()
        _cache.clear()
        _cache.update(data)
        _loaded = True
        print(f"[face_cache] loaded {len(_cache)} images")

def get_all():
    with _lock:
        if not _loaded:
            load()
        return dict(_cache)

def refresh():
    load()
