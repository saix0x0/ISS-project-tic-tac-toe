// lobby.js — Live Lobby UI
// Renders the online-user grid, handles challenge send/receive flow.

import { on, sendChallenge, sendChallengeResponse } from '../integration/socket.js';

// ─── State ────────────────────────────────────────────────────────────────────

let myUid            = null;     // set after login
let pendingChallenger = null;    // uid of whoever challenged us

// ─── Bootstrap via arena:login event ─────────────────────────────────────────

window.addEventListener('arena:login', (e) => {
    myUid = e.detail.uid;
    document.getElementById('lobby-container').hidden = false;
    _wireHandlers();
});

// ─── Socket handlers ──────────────────────────────────────────────────────────

function _wireHandlers() {

    on('online_users', (msg) => {
        _renderGrid(msg.users);
    });

    on('challenge_received', (msg) => {
        pendingChallenger = msg.from;
        _showChallengeModal(msg.from);
    });

    on('challenge_response', (msg) => {
        if (!msg.accepted) {
            _showToast(`${msg.from} declined your challenge.`);
        }
        // accepted path handled by game_start event
    });
}

// ─── Render helpers ───────────────────────────────────────────────────────────

function _renderGrid(users) {
    const grid = document.getElementById('online-user-grid');
    if (!grid) return;

    grid.innerHTML = '';

    const others = users.filter(uid => uid !== myUid);

    if (others.length === 0) {
        grid.innerHTML = '<p class="lobby-empty">No other players online right now.</p>';
        return;
    }

    others.forEach(uid => {
        const card = document.createElement('div');
        card.className = 'user-card';
        card.id        = `user-card-${uid}`;
        card.innerHTML = `
            <div class="user-avatar">${uid.slice(0, 2).toUpperCase()}</div>
            <div class="user-name">${uid}</div>
            <button class="challenge-btn" data-uid="${uid}">⚔️ Challenge</button>
        `;
        grid.appendChild(card);
    });

    // wire challenge buttons
    grid.querySelectorAll('.challenge-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetUid = btn.dataset.uid;
            sendChallenge(targetUid);
            btn.textContent = '⏳ Pending…';
            btn.disabled    = true;
        });
    });
}

function _showChallengeModal(fromUid) {
    const modal = document.getElementById('challenge-modal');
    document.getElementById('challenger-name').textContent = fromUid;
    modal.hidden = false;
}

function _hideModal() {
    document.getElementById('challenge-modal').hidden = true;
    pendingChallenger = null;
}

function _showToast(msg) {
    const toast = document.getElementById('lobby-toast');
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('visible');
    setTimeout(() => toast.classList.remove('visible'), 3500);
}

// ─── Modal button listeners ───────────────────────────────────────────────────

function _initModal() {
    const acceptBtn = document.getElementById('accept-challenge-btn');
    const declineBtn = document.getElementById('decline-challenge-btn');

    if (acceptBtn) {
        acceptBtn.addEventListener('click', () => {
            console.log('[Lobby] Accept clicked for:', pendingChallenger);
            if (!pendingChallenger) return;
            sendChallengeResponse(pendingChallenger, true);
            _hideModal();
        });
    }

    if (declineBtn) {
        declineBtn.addEventListener('click', () => {
            console.log('[Lobby] Decline clicked for:', pendingChallenger);
            if (!pendingChallenger) return;
            sendChallengeResponse(pendingChallenger, false);
            _hideModal();
            _showToast('Challenge declined.');
        });
    }
}

// Ensure it runs once the DOM is ready 
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', _initModal);
} else {
    _initModal();
}

