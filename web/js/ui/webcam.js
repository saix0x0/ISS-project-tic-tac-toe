const video = document.getElementById('webcam');
const canvas = document.getElementById('snapshot');
const ctx = canvas.getContext('2d');

function setStatus(msg, type = 'info') {
    const el = document.getElementById('status-msg');
    if (el) {
        el.textContent = msg;
        el.className = type;
    }
}

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
    } catch (err) {
        setStatus('Camera access denied: ' + err.message, 'error');
    }
}

function captureFrame() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    return canvas.toDataURL('image/jpeg');
}



async function loginUser(uid, name) {
    const res = await fetch(`/login?uid=${encodeURIComponent(uid)}&name=${encodeURIComponent(name)}`, {
        method: 'POST'
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || 'Login failed');
    }
    return res.json(); // { message, uid }
}

document.getElementById('capture-btn').addEventListener('click', async () => {
    setStatus('Scanning…', 'info');

    const imageBase64 = captureFrame();

    // api calls
    const uid = 'test_uid_001';
    const name = 'Test User';

    try {
        const result = await loginUser(uid, name);
        setStatus(`Welcome, ${name}! Login successful.`, 'success');
        console.log('[Auth] Login result:', result);
    }
    catch (err) {
        setStatus('Login failed: ' + err.message, 'error');
        console.error('[Auth] Login error:', err);
    }
});

// ─── Auto-start camera on page load ──────────────────────────────────────────
startCamera();