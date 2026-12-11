(() => {
  "use strict";

  const WINS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6],
  ];

  const cells = Array.from(document.querySelectorAll(".cell"));
  const statusEl = document.getElementById("status-banner");
  const scoreXEl = document.getElementById("score-x");
  const scoreDEl = document.getElementById("score-d");
  const scoreOEl = document.getElementById("score-o");
  const restartBtn = document.getElementById("restart-btn");
  const starterBtn = document.getElementById("starter-btn");
  const soundBtn = document.getElementById("sound-btn");
  const diffBtns = document.querySelectorAll(".diff-btn");

  let soundOn = localStorage.getItem("rahul_arcade_sfx") !== "off";
  let audioCtx = null;
  function beep(freq, dur = 0.07, type = "sine") {
    if (!soundOn) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const o = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      o.type = type;
      o.frequency.setValueAtTime(freq, audioCtx.currentTime);
      g.gain.setValueAtTime(0.06, audioCtx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
      o.connect(g);
      g.connect(audioCtx.destination);
      o.start();
      o.stop(audioCtx.currentTime + dur);
    } catch (_) {}
  }

  function syncSound() {
    soundBtn.textContent = `SFX: ${soundOn ? "ON" : "OFF"}`;
    soundBtn.setAttribute("aria-pressed", String(soundOn));
  }
  syncSound();
  soundBtn.addEventListener("click", () => {
    soundOn = !soundOn;
    localStorage.setItem("rahul_arcade_sfx", soundOn ? "on" : "off");
    syncSound();
    beep(soundOn ? 720 : 300, 0.06);
  });

  let board = Array(9).fill("");
  let difficulty = "medium";
  let aiStarts = false;
  let locked = false;
  let over = false;
  let scores = {
    X: parseInt(localStorage.getItem("rahul_arcade_best_tictactoe") || "0", 10),
    D: 0,
    O: 0,
  };
  let aiTimeout = null;

  function updateScores() {
    scoreXEl.textContent = String(scores.X);
    scoreDEl.textContent = String(scores.D);
    scoreOEl.textContent = String(scores.O);
  }
  updateScores();

  function evaluate(b) {
    for (const line of WINS) {
      const [a, c, d] = line;
      if (b[a] && b[a] === b[c] && b[a] === b[d]) {
        return { winner: b[a], line };
      }
    }
    if (b.every((v) => v !== "")) return { winner: "D", line: null };
    return null;
  }

  function minimax(b, depth, isMax) {
    const res = evaluate(b);
    if (res) {
      if (res.winner === "O") return 10 - depth;
      if (res.winner === "X") return depth - 10;
      return 0;
    }
    if (isMax) {
      let best = -Infinity;
      for (let i = 0; i < 9; i++) {
        if (!b[i]) {
          b[i] = "O";
          best = Math.max(best, minimax(b, depth + 1, false));
          b[i] = "";
        }
      }
      return best;
    } else {
      let best = Infinity;
      for (let i = 0; i < 9; i++) {
        if (!b[i]) {
          b[i] = "X";
          best = Math.min(best, minimax(b, depth + 1, true));
          b[i] = "";
        }
      }
      return best;
    }
  }

  function chooseAiMove() {
    const empty = board.map((v, i) => (v === "" ? i : -1)).filter((i) => i !== -1);
    if (!empty.length) return -1;

    if (difficulty === "easy") {
      return empty[Math.floor(Math.random() * empty.length)];
    }

    if (difficulty === "medium" && Math.random() < 0.38) {
      return empty[Math.floor(Math.random() * empty.length)];
    }

    // Optimal Minimax search (Unbeatable / Tactical optimal branch)
    if (empty.length === 9) return 4; // Fast center opening
    let bestScore = -Infinity;
    let bestMoves = [];
    for (const i of empty) {
      board[i] = "O";
      const val = minimax(board, 0, false);
      board[i] = "";
      if (val > bestScore) {
        bestScore = val;
        bestMoves = [i];
      } else if (val === bestScore) {
        bestMoves.push(i);
      }
    }
    return bestMoves[Math.floor(Math.random() * bestMoves.length)];
  }

  function renderBoard(winLine = null) {
    cells.forEach((cell, idx) => {
      const v = board[idx];
      cell.textContent = v;
      cell.classList.toggle("x", v === "X");
      cell.classList.toggle("o", v === "O");
      cell.classList.toggle("winning", Boolean(winLine && winLine.includes(idx)));
      cell.disabled = Boolean(v) || over;
    });
  }

  function finishCheck() {
    const res = evaluate(board);
    if (!res) return false;
    over = true;
    renderBoard(res.line);
    statusEl.classList.remove("win", "loss");
    if (res.winner === "X") {
      scores.X += 1;
      localStorage.setItem("rahul_arcade_best_tictactoe", String(scores.X));
      statusEl.textContent = "VICTORY — YOU OUTSMARTED THE AI CORE!";
      statusEl.classList.add("win");
      beep(920, 0.14, "triangle");
    } else if (res.winner === "O") {
      scores.O += 1;
      statusEl.textContent = "AI CORE WINS — TRY A NEW STRATEGY";
      statusEl.classList.add("loss");
      beep(240, 0.18, "sawtooth");
    } else {
      scores.D += 1;
      statusEl.textContent = "STALEMATE — TACTICAL DRAW";
      beep(460, 0.1, "sine");
    }
    updateScores();
    return true;
  }

  function triggerAiTurn() {
    locked = true;
    statusEl.textContent = "AI CORE COMPUTING OPTIMAL MOVE...";
    aiTimeout = setTimeout(() => {
      const move = chooseAiMove();
      if (move !== -1 && !over) {
        board[move] = "O";
        beep(440, 0.06, "triangle");
        renderBoard();
        if (!finishCheck()) {
          statusEl.textContent = "YOUR TURN — DEPLOY X";
        }
      }
      locked = false;
    }, 260);
  }

  function playerMove(idx) {
    if (locked || over || board[idx]) return;
    board[idx] = "X";
    beep(720, 0.06, "sine");
    renderBoard();
    if (!finishCheck()) {
      triggerAiTurn();
    }
  }

  function startNewRound() {
    clearTimeout(aiTimeout);
    board = Array(9).fill("");
    over = false;
    locked = false;
    statusEl.classList.remove("win", "loss");
    renderBoard();
    const sess = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10) + 1;
    localStorage.setItem("rahul_arcade_sessions", String(sess));
    if (aiStarts) {
      triggerAiTurn();
    } else {
      statusEl.textContent = "YOUR TURN — DEPLOY X";
    }
  }

  cells.forEach((cell) => {
    cell.addEventListener("click", () => {
      playerMove(parseInt(cell.getAttribute("data-idx"), 10));
    });
  });

  diffBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      difficulty = btn.getAttribute("data-diff");
      diffBtns.forEach((b) => b.classList.toggle("active", b === btn));
      beep(620, 0.05);
      startNewRound();
    });
  });

  starterBtn.addEventListener("click", () => {
    aiStarts = !aiStarts;
    starterBtn.textContent = `FIRST MOVE: ${aiStarts ? "AI CORE (O)" : "YOU (X)"}`;
    beep(600, 0.05);
    startNewRound();
  });

  restartBtn.addEventListener("click", startNewRound);

  window.addEventListener("keydown", (e) => {
    if (e.key >= "1" && e.key <= "9") {
      playerMove(parseInt(e.key, 10) - 1);
    } else if (e.key.toLowerCase() === "r") {
      startNewRound();
    }
  });

  startNewRound();
})();
