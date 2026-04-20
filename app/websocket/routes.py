import uuid
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.manager import manager
from app.core.session import get_uid
from app.core.elo import calculate_elo
from app.db.mysql import get_connection

router = APIRouter()

# ── Win-condition lookup ──────────────────────────────────────────────────────

WIN_CONDITIONS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],   # rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],   # cols
    [0, 4, 8], [2, 4, 6],               # diagonals
]


def _check_board(board):
    """
    Returns:
        ("WON", winning_uid_marker)   – someone won
        ("DRAW", None)                – all cells filled, no winner
        ("IN_PROGRESS", None)         – game ongoing
    """
    for a, b, c in WIN_CONDITIONS:
        if board[a] and board[a] == board[b] == board[c]:
            return "WON", board[a]   # returns "X" or "O"
    if all(cell is not None for cell in board):
        return "DRAW", None
    return "IN_PROGRESS", None


# ── ELO update helper ─────────────────────────────────────────────────────────

async def _update_elo(winner_uid: str, loser_uid: str, result: str = "win"):
    """
    Reads current ratings from MySQL, applies K=32 ELO formula, writes back.
    `result` is "win" (winner/loser) or "draw".
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT uid, elo_rating FROM users WHERE uid IN (%s, %s)",
            (winner_uid, loser_uid)
        )
        rows = {row[0]: row[1] for row in cur.fetchall()}

        r_winner = rows.get(winner_uid, 1000)
        r_loser  = rows.get(loser_uid,  1000)

        s = 0.5 if result == "draw" else 1.0   # S for the winner
        new_winner, new_loser = calculate_elo(r_winner, r_loser, s)

        cur.execute(
            "UPDATE users SET elo_rating = %s WHERE uid = %s",
            (new_winner, winner_uid)
        )
        cur.execute(
            "UPDATE users SET elo_rating = %s WHERE uid = %s",
            (new_loser, loser_uid)
        )
        conn.commit()
        print(f"[ELO] {winner_uid}: {r_winner}→{new_winner}  "
              f"{loser_uid}: {r_loser}→{new_loser}  ({result})")
    except Exception as e:
        print(f"[ELO] update failed: {e}")
    finally:
        conn.close()


# ── WebSocket endpoint ────────────────────────────────────────────────────────

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    token = websocket.query_params.get("token")
    uid   = get_uid(token)

    if not uid:
        await websocket.close(code=4001)
        return

    await manager.connect(uid, websocket)

    # Notify all users of updated online list
    asyncio.create_task(manager.broadcast({
        "type": "online_users",
        "users": manager.get_online_users()
    }))

    try:
        while True:
            data     = await websocket.receive_json()
            msg_type = data.get("type")

            # ── Challenge another user ────────────────────────────────────────
            if msg_type == "challenge":
                target_uid = data.get("to")
                if target_uid and target_uid in manager.active_connections:
                    await manager.send_personal(target_uid, {
                        "type": "challenge_received",
                        "from": uid
                    })
                else:
                    await manager.send_personal(uid, {
                        "type": "error",
                        "message": "Target user is not online."
                    })

            # ── Respond to a challenge ────────────────────────────────────────
            elif msg_type == "challenge_response":
                challenger_uid = data.get("to")   # the one who sent the challenge
                accepted       = data.get("accepted", False)

                # notify the challenger of the decision
                await manager.send_personal(challenger_uid, {
                    "type": "challenge_response",
                    "from": uid,
                    "accepted": accepted
                })

                if accepted:
                    room_id = str(uuid.uuid4())
                    # challenger = X (goes first), responder = O
                    manager.create_room(room_id, challenger_uid, uid)

                    await manager.send_personal(challenger_uid, {
                        "type": "game_start",
                        "room_id": room_id,
                        "opponent": uid,
                        "role": "X"
                    })
                    await manager.send_personal(uid, {
                        "type": "game_start",
                        "room_id": room_id,
                        "opponent": challenger_uid,
                        "role": "O"
                    })

            # ── Server-authoritative move handler ────────────────────────────
            elif msg_type == "send_move":
                room_id = data.get("room_id")
                index   = data.get("index")

                # ── validation ────────────────────────────────────────────────
                room = manager.get_room(room_id)

                if room is None:
                    await manager.send_personal(uid, {
                        "type": "error", "message": "Room not found."
                    })
                    continue

                if room["status"] != "IN_PROGRESS":
                    await manager.send_personal(uid, {
                        "type": "error", "message": "Game is already over."
                    })
                    continue

                if room["turn"] != uid:
                    await manager.send_personal(uid, {
                        "type": "error", "message": "Not your turn."
                    })
                    continue

                if not isinstance(index, int) or not (0 <= index <= 8):
                    await manager.send_personal(uid, {
                        "type": "error", "message": "Invalid cell index."
                    })
                    continue

                if room["board"][index] is not None:
                    await manager.send_personal(uid, {
                        "type": "error", "message": "Cell already occupied."
                    })
                    continue

                # ── apply move ────────────────────────────────────────────────
                marker = room["players"][uid]   # "X" or "O"
                room["board"][index] = marker

                # determine next turn
                all_uids  = list(room["players"].keys())
                next_turn = next(p for p in all_uids if p != uid)

                # ── check win / draw ──────────────────────────────────────────
                game_status, winning_marker = _check_board(room["board"])

                if game_status == "IN_PROGRESS":
                    room["turn"] = next_turn
                    # broadcast updated board to both players
                    await manager.broadcast_to_room(room_id, {
                        "type": "board_update",
                        "board": room["board"],
                        "turn": next_turn
                    })

                elif game_status == "WON":
                    room["status"] = "WON"
                    winner_uid = next(
                        p for p, m in room["players"].items()
                        if m == winning_marker
                    )
                    loser_uid = next(
                        p for p in room["players"] if p != winner_uid
                    )

                    await manager.broadcast_to_room(room_id, {
                        "type": "game_over",
                        "board": room["board"],
                        "result": "WON",
                        "winner": winner_uid
                    })

                    asyncio.create_task(_update_elo(winner_uid, loser_uid, "win"))
                    manager._close_room(room_id)

                elif game_status == "DRAW":
                    room["status"] = "DRAW"
                    uids = list(room["players"].keys())

                    await manager.broadcast_to_room(room_id, {
                        "type": "game_over",
                        "board": room["board"],
                        "result": "DRAW"
                    })

                    asyncio.create_task(_update_elo(uids[0], uids[1], "draw"))
                    manager._close_room(room_id)

            # ── Fallback ──────────────────────────────────────────────────────
            else:
                await manager.send_personal(uid, {
                    "type": "echo",
                    "data": data
                })

    except WebSocketDisconnect:
        await manager.disconnect(uid, elo_updater=_update_elo)

        # Broadcast updated online users list
        asyncio.create_task(manager.broadcast({
            "type": "online_users",
            "users": manager.get_online_users()
        }))