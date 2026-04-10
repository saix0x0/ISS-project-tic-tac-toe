/**
 * TicTacToe.js — Core Game Engine
 *
 * Pure logic — no DOM, no network. Just state.
 * The UI and network layers call into this and read back via getState().
 *
 * Board layout (index reference):
 *   0 | 1 | 2
 *   ---------
 *   3 | 4 | 5
 *   ---------
 *   6 | 7 | 8
 */

const WIN_CONDITIONS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8], // rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8], // columns
    [0, 4, 8], [2, 4, 6],             // diagonals
];

export class TicTacToeEngine {

    constructor() {
        this.reset();
    }

    reset() {
        this.board       = new Array(9).fill(null);
        this.currentTurn = 'X';
        this.status      = 'WAITING'; // 'WAITING' | 'IN_PROGRESS' | 'WON' | 'DRAW'
        this.winner      = null;
        this.winningLine = null;      // the 3 indices that made a winning line
    }

    // Call this once both players are ready to play.
    start() {
        if (this.status !== 'WAITING') return false;
        this.status = 'IN_PROGRESS';
        return true;
    }

    /**
     * Attempts to place a marker for the given player at the given index.
     * Returns { success: true } or { success: false, reason: '...' }.
     */
    makeMove(index, player) {
        if (this.status !== 'IN_PROGRESS')  return { success: false, reason: 'Game not in progress' };
        if (player !== this.currentTurn)    return { success: false, reason: 'Not your turn' };
        if (index < 0 || index > 8)         return { success: false, reason: 'Invalid cell index' };
        if (this.board[index] !== null)     return { success: false, reason: 'Cell already occupied' };

        this.board[index] = player;
        this.checkWinCondition();

        // Only swap turns if the game is still going
        if (this.status === 'IN_PROGRESS') {
            this.currentTurn = this.currentTurn === 'X' ? 'O' : 'X';
        }

        return { success: true };
    }

    checkWinCondition() {
        for (const [a, b, c] of WIN_CONDITIONS) {
            if (this.board[a] && this.board[a] === this.board[b] && this.board[a] === this.board[c]) {
                this.winner      = this.board[a];
                this.winningLine = [a, b, c];
                this.status      = 'WON';
                return;
            }
        }

        // All cells filled, no winner → draw
        if (this.board.every(cell => cell !== null)) {
            this.status = 'DRAW';
        }
    }

    // Returns a snapshot of the current state.
    // The spread copies prevent callers from accidentally mutating internal state.
    getState() {
        return {
            board:       [...this.board],
            currentTurn: this.currentTurn,
            status:      this.status,
            winner:      this.winner,
            winningLine: this.winningLine ? [...this.winningLine] : null,
        };
    }
}
