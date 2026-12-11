(() => {
  "use strict";

  const canvas = document.getElementById("snake-canvas");
  const ctx = canvas.getContext("2d");
  const GRID = 20;
  const CELL = canvas.width / GRID;

  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const levelEl = document.getElementById("level");
  const lengthEl = document.getElementById("length");
  const overlay = document.getElementById("overlay");
  const overlayKicker = document.getElementById("overlay-kicker");
  const overlayTitle = document.getElementById("overlay-title");
  const overlayMsg = document.getElementById("overlay-msg");
  const startBtn = document.getElementById("start-btn");
  const pauseBtn = document.getElementById("pause-btn");
  const restartBtn = document.getElementById("restart-btn");
  const soundBtn = document.getElementById("sound-btn");

  let soundOn = localStorage.getItem("rahul_arcade_sfx") !== "off";
  let audioCtx = null;

  function beep(freq, dur = 0.07, type = "sine") {
    if (!soundOn) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      g.gain.setValueAtTime(0.06, audioCtx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
      osc.connect(g);
      g.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + dur);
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
    beep(soundOn ? 740 : 300, 0.06);
  });

  let snake = [];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let food = { x: 14, y: 10 };
  let bonus = null;
  let score = 0;
  let best = parseInt(localStorage.getItem("rahul_arcade_best_snake") || "0", 10);
  let level = 1;
  let running = false;
  let paused = false;
  let gameOver = false;
  let timerId = null;

  bestEl.textContent = String(best);

  function randomFreeCell() {
    let pos;
    let guard = 0;
    do {
      pos = { x: Math.floor(Math.random() * GRID), y: Math.floor(Math.random() * GRID) };
      guard++;
    } while (
      guard < 400 &&
      (snake.some((s) => s.x === pos.x && s.y === pos.y) ||
        (food && food.x === pos.x && food.y === pos.y) ||
        (bonus && bonus.x === pos.x && bonus.y === pos.y))
    );
    return pos;
  }

  function updateHUD() {
    scoreEl.textContent = String(score);
    bestEl.textContent = String(best);
    levelEl.textContent = String(level);
    lengthEl.textContent = String(snake.length);
  }

  function getSpeedMs() {
    return Math.max(62, 148 - (level - 1) * 9);
  }

  function scheduleLoop() {
    clearTimeout(timerId);
    if (!running || paused || gameOver) return;
    timerId = setTimeout(() => {
      step();
      draw();
      scheduleLoop();
    }, getSpeedMs());
  }

  function resetState() {
    clearTimeout(timerId);
    snake = [
      { x: 8, y: 10 },
      { x: 7, y: 10 },
      { x: 6, y: 10 },
    ];
    dir = { x: 1, y: 0 };
    nextDir = { x: 1, y: 0 };
    score = 0;
    level = 1;
    bonus = null;
    food = randomFreeCell();
    paused = false;
    gameOver = false;
    pauseBtn.textContent = "PAUSE";
    updateHUD();
    draw();
  }

  function startGame() {
    resetState();
    running = true;
    overlay.classList.add("hidden");
    const sess = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10) + 1;
    localStorage.setItem("rahul_arcade_sessions", String(sess));
    beep(660, 0.08);
    scheduleLoop();
  }

  function endGame() {
    gameOver = true;
    running = false;
    clearTimeout(timerId);
    beep(170, 0.22, "sawtooth");
    overlayKicker.textContent = "COLLISION DETECTED";
    overlayTitle.textContent = `SCORE: ${score}`;
    overlayMsg.textContent = score >= best && score > 0
      ? "New personal record locked into local telemetry! Ready for another run?"
      : `Reached Level ${level} with length ${snake.length}. Press Restart or Play Again.`;
    startBtn.textContent = "PLAY AGAIN";
    overlay.classList.remove("hidden");
  }

  function step() {
    dir = nextDir;
    const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

    // Wall or self collision
    if (
      head.x < 0 || head.x >= GRID || head.y < 0 || head.y >= GRID ||
      snake.some((seg) => seg.x === head.x && seg.y === head.y)
    ) {
      endGame();
      return;
    }

    snake.unshift(head);

    let grew = false;
    if (head.x === food.x && head.y === food.y) {
      score += 10;
      grew = true;
      beep(820, 0.06, "triangle");
      food = randomFreeCell();
      if (!bonus && score % 50 === 0) {
        bonus = { ...randomFreeCell(), ttl: 45 };
      }
    } else if (bonus && head.x === bonus.x && head.y === bonus.y) {
      score += 30;
      grew = true;
      beep(1040, 0.1, "sine");
      bonus = null;
    }

    if (!grew) {
      snake.pop();
    }

    if (bonus) {
      bonus.ttl -= 1;
      if (bonus.ttl <= 0) bonus = null;
    }

    level = Math.min(10, 1 + Math.floor(score / 40));
    if (score > best) {
      best = score;
      localStorage.setItem("rahul_arcade_best_snake", String(best));
    }
    updateHUD();
  }

  function draw() {
    ctx.fillStyle = "#040710";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Neon grid
    ctx.strokeStyle = "rgba(0, 255, 156, 0.09)";
    ctx.lineWidth = 1;
    for (let i = 0; i <= GRID; i++) {
      ctx.beginPath();
      ctx.moveTo(i * CELL, 0);
      ctx.lineTo(i * CELL, canvas.height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * CELL);
      ctx.lineTo(canvas.width, i * CELL);
      ctx.stroke();
    }

    // Food orb (Neon Cyan)
    const fx = food.x * CELL + CELL / 2;
    const fy = food.y * CELL + CELL / 2;
    ctx.save();
    ctx.shadowColor = "#00F5FF";
    ctx.shadowBlur = 14;
    ctx.fillStyle = "#00F5FF";
    ctx.beginPath();
    ctx.arc(fx, fy, CELL * 0.34, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Bonus quantum orb (Purple)
    if (bonus) {
      const bx = bonus.x * CELL + CELL / 2;
      const by = bonus.y * CELL + CELL / 2;
      ctx.save();
      ctx.shadowColor = "#9D4EDD";
      ctx.shadowBlur = 16;
      ctx.fillStyle = "#9D4EDD";
      ctx.beginPath();
      ctx.arc(bx, by, CELL * 0.38, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#FFFFFF";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();
    }

    // Snake segments
    snake.forEach((seg, idx) => {
      const pad = idx === 0 ? 1.5 : 2.5;
      const x = seg.x * CELL + pad;
      const y = seg.y * CELL + pad;
      const size = CELL - pad * 2;
      const alpha = Math.max(0.35, 1 - idx * 0.025);
      ctx.save();
      if (idx === 0) {
        ctx.shadowColor = "#00FF9C";
        ctx.shadowBlur = 12;
        ctx.fillStyle = "#FFFFFF";
      } else {
        ctx.fillStyle = idx % 2 === 0 ? `rgba(0, 255, 156, ${alpha})` : `rgba(0, 245, 255, ${alpha})`;
      }
      ctx.beginPath();
      ctx.roundRect(x, y, size, size, 4);
      ctx.fill();
      ctx.restore();
    });
  }

  function setDirection(name) {
    const map = {
      UP: { x: 0, y: -1 },
      DOWN: { x: 0, y: 1 },
      LEFT: { x: -1, y: 0 },
      RIGHT: { x: 1, y: 0 },
    };
    const cand = map[name];
    if (!cand) return;
    // Prevent 180-degree instant reversal
    if (cand.x === -dir.x && cand.y === -dir.y) return;
    nextDir = cand;
    if (!running && !gameOver) startGame();
  }

  window.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(k)) {
      e.preventDefault();
    }
    if (k === "arrowup" || k === "w") setDirection("UP");
    else if (k === "arrowdown" || k === "s") setDirection("DOWN");
    else if (k === "arrowleft" || k === "a") setDirection("LEFT");
    else if (k === "arrowright" || k === "d") setDirection("RIGHT");
    else if (k === " ") togglePause();
    else if (k === "r") startGame();
  });

  function togglePause() {
    if (!running || gameOver) return;
    paused = !paused;
    pauseBtn.textContent = paused ? "RESUME" : "PAUSE";
    if (paused) {
      clearTimeout(timerId);
      overlayKicker.textContent = "SIMULATION PAUSED";
      overlayTitle.textContent = "PAUSED";
      overlayMsg.textContent = "Press Space or click Resume to continue.";
      startBtn.textContent = "RESUME";
      overlay.classList.remove("hidden");
    } else {
      overlay.classList.add("hidden");
      scheduleLoop();
    }
  }

  startBtn.addEventListener("click", () => {
    if (paused && running) togglePause();
    else startGame();
  });
  pauseBtn.addEventListener("click", togglePause);
  restartBtn.addEventListener("click", startGame);

  // D-Pad touch buttons
  document.querySelectorAll(".dpad-btn").forEach((btn) => {
    const handler = (e) => {
      e.preventDefault();
      setDirection(btn.getAttribute("data-dir"));
    };
    btn.addEventListener("click", handler);
    btn.addEventListener("touchstart", handler, { passive: false });
  });

  // Canvas swipe support
  let touchStartX = 0;
  let touchStartY = 0;
  canvas.addEventListener("touchstart", (e) => {
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
  }, { passive: true });
  canvas.addEventListener("touchend", (e) => {
    const dx = e.changedTouches[0].clientX - touchStartX;
    const dy = e.changedTouches[0].clientY - touchStartY;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 24) return;
    if (Math.abs(dx) > Math.abs(dy)) setDirection(dx > 0 ? "RIGHT" : "LEFT");
    else setDirection(dy > 0 ? "DOWN" : "UP");
  }, { passive: true });

  resetState();
})();
