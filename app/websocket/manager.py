from fastapi import WebSocket
from typing import Dict

class ConnectionManager:
    def __init__(self):
        # uid -> websocket
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, uid: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[uid] = websocket
        print(f"[WS] {uid} connected")

    def disconnect(self, uid: str):
        if uid in self.active_connections:
            del self.active_connections[uid]
            print(f"[WS] {uid} disconnected")

    async def send_personal(self, uid: str, message: dict):
        ws = self.active_connections.get(uid)
        if ws:
            await ws.send_json(message)

    async def broadcast(self, message: dict):
        for ws in self.active_connections.values():
            await ws.send_json(message)

    def get_online_users(self):
        return list(self.active_connections.keys())

manager = ConnectionManager()