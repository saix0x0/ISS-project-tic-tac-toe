class ConnectionManager:
    def __init__(self):
        # store active users
        self.active_connections = {}   # uid → websocket

    async def connect(self, uid, websocket):
        await websocket.accept()
        self.active_connections[uid] = websocket
        print(f"{uid} connected")

    def disconnect(self, uid):
        if uid in self.active_connections:
            del self.active_connections[uid]
            print(f"{uid} disconnected")

    async def send_personal(self, uid, message):
        if uid in self.active_connections:
            await self.active_connections[uid].send_text(message)

    async def broadcast(self, message):
        for ws in self.active_connections.values():
            await ws.send_text(message)