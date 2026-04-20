from fastapi import WebSocket
from typing import Dict, Optional, Any
import asyncio


class ConnectionManager:
    def __init__(self):
        # uid -> websocket
        self.active_connections: Dict[str, WebSocket] = {}

        # room_id -> { "players": {uid: "X"|"O"}, "board": [None]*9, "turn": uid }
        self.rooms: Dict[str, Dict[str, Any]] = {}

        # uid -> room_id (reverse lookup)
        self.uid_to_room: Dict[str, str] = {}

    # ─── Connection lifecycle ────────────────────────────────────────────────

    async def connect(self, uid: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[uid] = websocket
        print(f"[WS] {uid} connected")

    async def disconnect(self, uid: str, elo_updater=None):
        """
        Removes a user from active connections.  If they were in an active game
        room, awards the win to their opponent, triggers the ELO update, and
        notifies the surviving player.
        """
        if uid in self.active_connections:
            del self.active_connections[uid]
            print(f"[WS] {uid} disconnected")

        # ── mid-game disconnect handling ──────────────────────────────────────
        room_id = self.uid_to_room.get(uid)
        if room_id and room_id in self.rooms:
            room = self.rooms[room_id]

            # find the surviving opponent
            opponent_uid = next(
                (p for p in room["players"] if p != uid), None
            )

            if opponent_uid:
                # notify survivor
                await self.send_personal(opponent_uid, {
                    "type": "opponent_disconnected",
                    "message": "Your opponent disconnected. You win!"
                })

                # trigger ELO update via provided callback
                if elo_updater:
                    await elo_updater(
                        winner_uid=opponent_uid,
                        loser_uid=uid,
                        result="disconnect"
                    )

            # clean up room
            self._close_room(room_id)

        # clean up reverse-lookup
        self.uid_to_room.pop(uid, None)

    # ─── Room management ─────────────────────────────────────────────────────

    def create_room(self, room_id: str, uid1: str, uid2: str):
        """
        Creates a new isolated game room.  uid1 is X (goes first), uid2 is O.
        """
        self.rooms[room_id] = {
            "players": {uid1: "X", uid2: "O"},
            "board": [None] * 9,
            "turn": uid1,          # uid of the player whose turn it is
            "status": "IN_PROGRESS",
        }
        self.uid_to_room[uid1] = room_id
        self.uid_to_room[uid2] = room_id
        print(f"[WS] Room {room_id} created: {uid1}(X) vs {uid2}(O)")

    def get_room(self, room_id: str) -> Optional[Dict[str, Any]]:
        return self.rooms.get(room_id)

    def get_room_for_uid(self, uid: str) -> Optional[str]:
        return self.uid_to_room.get(uid)

    def _close_room(self, room_id: str):
        room = self.rooms.pop(room_id, None)
        if room:
            for uid in room["players"]:
                self.uid_to_room.pop(uid, None)
        print(f"[WS] Room {room_id} closed")

    # ─── Messaging helpers ───────────────────────────────────────────────────

    async def send_personal(self, uid: str, message: dict):
        ws = self.active_connections.get(uid)
        if ws:
            await ws.send_json(message)

    async def broadcast_to_room(self, room_id: str, message: dict):
        room = self.rooms.get(room_id)
        if room:
            for uid in room["players"]:
                await self.send_personal(uid, message)

    async def broadcast(self, message: dict):
        for ws in self.active_connections.values():
            await ws.send_json(message)

    def get_online_users(self):
        return list(self.active_connections.keys())


manager = ConnectionManager()