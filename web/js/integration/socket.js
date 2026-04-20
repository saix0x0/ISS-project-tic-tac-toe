// socket.js — WebSocket Integration Layer
// Connects to the server using /?token=xxx query param, routes all messages.

const WS_BASE = `ws://${location.host}/ws`;

let socket        = null;
let authToken     = null;
let reconnectTimer = null;

// ─── Registered handler callbacks (set by UI modules) ─────────────────────────
const _handlers = {};

/**
 * Register a callback for a specific message type.
 *   import { on } from './socket.js';
 *   on('board_update', (msg) => { ... });
 */
export function on(type, fn) {
    _handlers[type] = fn;
}

// ─── Public API ───────────────────────────────────────────────────────────────

/** Call this right after a successful /login — token must be a valid session string. */
export function connect(token) {
    authToken = token;
    _openSocket();
}

export function disconnect() {
    clearTimeout(reconnectTimer);
    if (socket) {
        socket.onclose = null;   // prevent auto-reconnect
        socket.close();
        socket = null;
    }
}

// ─── Message senders ──────────────────────────────────────────────────────────

export function sendChallenge(targetUid) {
    _send({ type: 'challenge', to: targetUid });
}

export function sendChallengeResponse(challengerUid, accepted) {
    _send({ type: 'challenge_response', to: challengerUid, accepted });
}

export function sendMove(roomId, index) {
    _send({ type: 'send_move', room_id: roomId, index });
}

// ─── Internal helpers ─────────────────────────────────────────────────────────

function _openSocket() {
    const url = `${WS_BASE}?token=${encodeURIComponent(authToken)}`;
    socket    = new WebSocket(url);

    socket.onopen = () => {
        console.log('[WS] Connected');
        clearTimeout(reconnectTimer);
    };

    socket.onmessage = (event) => {
        try {
            const msg = JSON.parse(event.data);
            _route(msg);
        } catch (e) {
            console.error('[WS] Bad JSON:', event.data);
        }
    };

    socket.onclose = () => {
        console.warn('[WS] Disconnected. Retrying in 3 s…');
        reconnectTimer = setTimeout(_openSocket, 3000);
    };

    socket.onerror = (err) => {
        console.error('[WS] Error:', err);
    };
}

function _route(msg) {
    const handler = _handlers[msg.type];
    if (handler) {
        handler(msg);
    } else {
        console.warn('[WS] Unhandled message type:', msg.type, msg);
    }
}

function _send(obj) {
    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify(obj));
    } else {
        console.warn('[WS] Cannot send — socket not open:', obj);
    }
}
