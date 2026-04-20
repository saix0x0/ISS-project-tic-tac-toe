from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.manager import manager
from app.core.session import get_uid

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):


    token = websocket.query_params.get("token")
    uid = get_uid(token)

    if not uid:
        await websocket.close()
        return

    await manager.connect(uid, websocket)

    import asyncio
    asyncio.create_task(manager.broadcast({
        "type": "online_users",
        "users": manager.get_online_users()
    }))

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            # 🔥 send challenge
            if msg_type == "challenge":
                target_uid = data.get("to")

                await manager.send_personal(target_uid, {
                    "type": "challenge_received",
                    "from": uid
                })

            # 🔥 challenge response
            elif msg_type == "challenge_response":
                target_uid = data.get("to")
                accepted = data.get("accepted")

                # send response back
                await manager.send_personal(target_uid, {
                    "type": "challenge_response",
                    "from": uid,
                    "accepted": accepted
                })

                # 🔥 create room
                if accepted:
                    import uuid
                    room_id = str(uuid.uuid4())

                await manager.send_personal(uid, {
                    "type": "game_start",
                    "room_id": room_id,
                    "opponent": target_uid,
                    "role": "player1"
                })

                await manager.send_personal(target_uid, {
                    "type": "game_start",
                    "room_id": room_id,
                    "opponent": uid,
                    "role": "player2"
                })

            # fallback
            else:
                await manager.send_personal(uid, {
                    "type": "echo",
                    "data": data
                })

    except WebSocketDisconnect:
        manager.disconnect(uid)

    # 🔥 notify all users someone disconnected
    import asyncio
    asyncio.create_task(manager.broadcast({
        "type": "player_disconnected",
        "uid": uid
    }))

    # update online users
    asyncio.create_task(manager.broadcast({
        "type": "online_users",
        "users": manager.get_online_users()
    }))