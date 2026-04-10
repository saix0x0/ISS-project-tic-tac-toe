import { TicTacToeEngine } from '../engine/TicTactoe.js';

const engine = new TicTacToeEngine();

// DOM references
const gameContainer = document.getElementById('game-container');
const turnEl = document.getElementById('turn-indicator');
const statusEl = document.getElementById('game-status');
const restartBtn = document.getElementById('restart-btn');
const cells = document.querySelectorAll('.cell');

// Reads from the engine and syncs the entire UI to match.

function render() {
    const state = engine.getState();

    cells.forEach((cell, i) => {
        cell.textContent = state.board[i] ?? '';
        cell.classList.remove('winner');
    });

    turnEl.textContent = state.status === 'IN_PROGRESS'
        ? `Player ${state.currentTurn}'s turn`
        : '';

    if (state.status === 'WON') {
        statusEl.textContent = `Player ${state.winner} wins! 🎉`;
        state.winningLine.forEach(i => cells[i].classList.add('winner'));
    } else if (state.status === 'DRAW') {
        statusEl.textContent = "It's a draw! 🤝";
    } else {
        statusEl.textContent = '';
    }
}

function onCellClick(e) {
    const index = parseInt(e.target.dataset.index);

    // currentTurn tracks whose move it is 
    // When multiplayer arrives, this call stays the same; the WebSocket layer
    // will just feed in remote moves using the same makeMove() interface.
    const result = engine.makeMove(index, engine.getState().currentTurn);

    if (result.success) render();
}

cells.forEach(cell => cell.addEventListener('click', onCellClick));

restartBtn.addEventListener('click', () => {
    engine.reset();
    engine.start();
    render();
});


gameContainer.hidden = false; //testing 

engine.start();
render();
