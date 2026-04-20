// webcam.js — Face-login UI
// POSTs a base64 image snapshot to /login, stores the returned JWT token.

import { connect as wsConnect } from '../integration/socket.js';

const video  = document.getElementById('webcam');
const canvas = document.getElementById('snapshot');
const ctx    = canvas.getContext('2d');

// ─── State ────────────────────────────────────────────────────────────────────

let authToken = null;   // populated after successful login
let authUid   = null;

export function getToken() { return authToken; }
export function getUid()   { return authUid; }

// ─── Helpers ──────────────────────────────────────────────────────────────────

function setStatus(msg, type = 'info') {
    const el = document.getElementById('status-msg');
    if (el) {
        el.textContent = msg;
        el.className   = type;
    }
}

// ─── Camera ───────────────────────────────────────────────────────────────────

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
    } catch (err) {
        setStatus('Camera access denied: ' + err.message, 'error');
    }
}

function captureFrame() {
    canvas.width  = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    return canvas.toDataURL('image/jpeg');   // data:image/jpeg;base64,…
}

// ─── API call ─────────────────────────────────────────────────────────────────

async function loginWithImage(imageBase64) {
    const res = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: imageBase64 })
    });

    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || 'Login failed');
    }
    return res.json();   // { uid, name, token }
}

// ─── Capture button ───────────────────────────────────────────────────────────

document.getElementById('capture-btn').addEventListener('click', async () => {
    setStatus('Scanning…', 'info');

    try {
        const imageBase64 = captureFrame();
        const result      = await loginWithImage(imageBase64);

        authToken = result.token;
        authUid   = result.uid;

        setStatus(`Welcome, ${result.name}! Connecting…`, 'success');
        console.log('[Auth] Login result:', result);

        // connect WebSocket immediately after login
        wsConnect(authToken);

        // dispatch custom event so index.html module can coordinate UI + lobby init
        window.dispatchEvent(new CustomEvent('arena:login', {
            detail: { uid: authUid, name: result.name }
        }));

        // hide auth screen
        document.getElementById('auth-container').hidden = true;

    } catch (err) {
        setStatus('Login failed: ' + err.message, 'error');
        console.error('[Auth] Login error:', err);
    }
});

// ─── Auto-start camera on page load ───────────────────────────────────────────
startCamera();