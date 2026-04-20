// game.js — Pure Presentation Layer (NO client-side game logic)
// Listens to server board_update / game_over events and renders the board.
// When a cell is clicked, emits send_move to the server — zero local validation.

import { on, sendMove } from '../integration/socket.js';

// ─── State ────────────────────────────────────────────────────────────────────

let currentRoom = null;   // room_id from game_start
let myRole = null;   // "X" or "O"
let myUid = null;
let myTurnUid = null;   // uid whose turn it currently is

// ─── DOM ─────────────────────────────────────────────────────────────────────

const gameContainer = document.getElementById('game-container');
const turnEl = document.getElementById('turn-indicator');
const statusEl = document.getElementById('game-status');
const restartBtn = document.getElementById('restart-btn');
const cells = document.querySelectorAll('.cell');

// ─── Bootstrap: grab uid from arena:login event, then wire handlers ───────────

window.addEventListener('arena:login', (e) => {
    myUid = e.detail.uid;
});

// Wire handlers immediately — uid will be set by the time game_start fires
_wireHandlers();

// ─── Socket handlers ──────────────────────────────────────────────────────────

function _wireHandlers() {

    // ── game_start: server confirmed match, switch to game screen ────────────
    on('game_start', (msg) => {
        currentRoom = msg.room_id;
        myRole = msg.role;        // "X" or "O"
        myTurnUid = msg.opponent;    // X always goes first; if I'm X it's my turn first
        if (myRole === 'X') myTurnUid = myUid;

        // reset board display
        cells.forEach(cell => {
            cell.textContent = '';
            cell.classList.remove('winner', 'taken');
        });
        statusEl.textContent = '';
        restartBtn.hidden = true;

        _setTurnDisplay(myTurnUid);

        // transition lobby → game
        document.getElementById('lobby-container').hidden = true;
        gameContainer.hidden = false;
    });

    // ── board_update: apply new board state from server ──────────────────────
    on('board_update', (msg) => {
        _renderBoard(msg.board);
        myTurnUid = msg.turn;
        _setTurnDisplay(myTurnUid);
    });

    // ── game_over: render final state and announce result ────────────────────
    on('game_over', (msg) => {
        _renderBoard(msg.board);

        if (msg.result === 'WON') {
            const iWon = msg.winner === myUid;
            if (iWon) {
                _showResult('win', 'VICTORY', 'You outplayed your opponent');
                _triggerWinParticles();
            } else {
                _showResult('loss', 'DEFEATED', 'Better luck next time');
            }
        } else if (msg.result === 'DRAW') {
            _showResult('draw', 'DRAW', 'An honourable stalemate');
        }

        turnEl.textContent = '';
        restartBtn.hidden = false;
        currentRoom = null;
    });

    // ── opponent disconnected mid-game ────────────────────────────────────────
    on('opponent_disconnected', (msg) => {
        _showResult('win', 'VICTORY', 'Opponent disconnected');
        _triggerWinParticles();
        turnEl.textContent = '';
        restartBtn.hidden = false;
        cells.forEach(cell => cell.classList.remove('winner'));
        currentRoom = null;
    });
}

// ─── Cell click — emit only, no local validation ──────────────────────────────

cells.forEach(cell => {
    cell.addEventListener('click', () => {
        if (!currentRoom) return;   // game not active
        if (myTurnUid !== myUid) return;   // not our turn
        if (cell.textContent !== '') return;   // visually prevent double-click

        const index = parseInt(cell.dataset.index, 10);
        sendMove(currentRoom, index);
    });
});

// ─── "Play Again" → return to lobby ──────────────────────────────────────────

restartBtn.addEventListener('click', () => {
    gameContainer.hidden = true;
    document.getElementById('lobby-container').hidden = false;
    restartBtn.hidden = true;
    statusEl.textContent = '';
    const confettiContainer = document.getElementById('confetti-container');
    confettiContainer.innerHTML = '';
    confettiContainer.hidden = true;
    cells.forEach(cell => {
        cell.textContent = '';
        cell.classList.remove('winner', 'taken');
    });
});

// ─── Rendering helpers ────────────────────────────────────────────────────────

function _renderBoard(board) {
    const MARKERS = { X: '✕', O: '◯' };
    cells.forEach((cell, i) => {
        cell.textContent = board[i] ? MARKERS[board[i]] : '';
        if (board[i]) cell.classList.add('taken');
    });
}

function _setTurnDisplay(turnUid) {
    if (!turnUid) {
        turnEl.textContent = '';
        return;
    }
    turnEl.textContent = turnUid === myUid
        ? `Your turn (${myRole})`
        : `Opponent's turn`;
}

// ─── Result display ───────────────────────────────────────────────────────────

function _showResult(type, title, sub) {
    statusEl.textContent = `${title} — ${sub}`;
    statusEl.className   = `status-${type}`;

    // re-trigger animation on repeated games
    statusEl.style.animation = 'none';
    void statusEl.offsetWidth;
    statusEl.style.animation = '';
}

function _triggerWinParticles() {
    const board = document.getElementById('board');
    const container = document.getElementById('confetti-container');
    
    // Board flash
    board.classList.remove('board-flash');
    void board.offsetWidth;          
    board.classList.add('board-flash');

    // CSS Confetti
    container.innerHTML = '';
    container.hidden = false;
    const colors = ['#e11d48', '#fb7185', '#4ade80', '#fbbf24', '#38bdf8'];
    
    for (let i = 0; i < 40; i++) {
        const piece = document.createElement('div');
        piece.className = 'confetti-piece';
        
        // Randomize
        const left = Math.random() * 100;
        const delay = Math.random() * 2;
        const color = colors[Math.floor(Math.random() * colors.length)];
        const size = 5 + Math.random() * 10;
        
        piece.style.left = `${left}%`;
        piece.style.animationDelay = `${delay}s`;
        piece.style.backgroundColor = color;
        piece.style.width = `${size}px`;
        piece.style.height = `${size}px`;
        piece.style.borderRadius = Math.random() > 0.5 ? '50%' : '2px';
        
        container.appendChild(piece);
    }
}
