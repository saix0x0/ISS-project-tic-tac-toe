from fastapi import WebSocket, APIRouter
from app.websocket.manager import ConnectionManager

router = APIRouter()
manager = ConnectionManager()


@router.websocket("/ws/{uid}")
async def websocket_endpoint(websocket: WebSocket, uid: str):
    await manager.connect(uid, websocket)

    try:
        while True:
            data = await websocket.receive_text()
            print(f"Received from {uid}: {data}")

    except:
        manager.disconnect(uid)