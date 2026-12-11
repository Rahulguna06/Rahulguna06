(() => {
  "use strict";

  const GAME_ROUTES = [
    "./games/snake/index.html",
    "./games/tic-tac-toe/index.html",
    "./games/memory-matrix/index.html",
    "./games/space-defender/index.html",
    "./games/code-quiz/index.html",
  ];

  // Lightweight Web Audio UI feedback
  let soundEnabled = localStorage.getItem("rahul_arcade_sfx") !== "off";
  let audioCtx = null;

  function playBeep(freq = 540, duration = 0.06, type = "sine") {
    if (!soundEnabled) return;
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) return;
      if (!audioCtx) audioCtx = new AudioContextClass();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      gain.gain.setValueAtTime(0.06, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + duration);
    } catch (_) {
      // Ignore autoplay restrictions
    }
  }

  // Sound toggle UI
  const soundBtn = document.getElementById("sound-toggle");
  function syncSoundButton() {
    if (!soundBtn) return;
    soundBtn.setAttribute("aria-pressed", String(soundEnabled));
    soundBtn.innerHTML = `<span class="btn-indicator"></span> SFX: ${soundEnabled ? "ON" : "OFF"}`;
  }
  syncSoundButton();
  soundBtn?.addEventListener("click", () => {
    soundEnabled = !soundEnabled;
    localStorage.setItem("rahul_arcade_sfx", soundEnabled ? "on" : "off");
    syncSoundButton();
    playBeep(soundEnabled ? 760 : 320, 0.07);
  });

  // Sync local telemetry scores
  function loadTelemetry() {
    const snakeBest = parseInt(localStorage.getItem("rahul_arcade_best_snake") || "0", 10);
    const tttWins = parseInt(localStorage.getItem("rahul_arcade_best_tictactoe") || "0", 10);
    const memBest = parseInt(localStorage.getItem("rahul_arcade_best_memory") || "0", 10);
    const spaceBest = parseInt(localStorage.getItem("rahul_arcade_best_space") || "0", 10);
    const quizBest = parseInt(localStorage.getItem("rahul_arcade_best_quiz") || "0", 10);
    const sessions = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10);

    const setTxt = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = String(val);
    };
    setTxt("stat-sessions", sessions);
    setTxt("stat-snake", snakeBest);
    setTxt("stat-space", spaceBest);

    const pillMap = {
      snake: `BEST: ${snakeBest}`,
      tictactoe: `WINS: ${tttWins}`,
      memory: `BEST: ${memBest}`,
      space: `BEST: ${spaceBest}`,
      quiz: `BEST: ${quizBest}`,
    };
    document.querySelectorAll(".best-pill").forEach((el) => {
      const key = el.getAttribute("data-best");
      if (key && pillMap[key]) el.textContent = pillMap[key];
    });
  }
  loadTelemetry();

  // Reset stored high scores
  document.getElementById("reset-scores")?.addEventListener("click", () => {
    [
      "rahul_arcade_best_snake",
      "rahul_arcade_best_tictactoe",
      "rahul_arcade_best_memory",
      "rahul_arcade_best_space",
      "rahul_arcade_best_quiz",
      "rahul_arcade_sessions",
    ].forEach((k) => localStorage.removeItem(k));
    loadTelemetry();
    playBeep(280, 0.08, "triangle");
  });

  // Category filter tabs
  const filterBtns = document.querySelectorAll(".filter-btn");
  const cards = document.querySelectorAll(".game-card");
  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const filter = btn.getAttribute("data-filter");
      filterBtns.forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", String(b === btn));
      });
      cards.forEach((card) => {
        const cat = card.getAttribute("data-category");
        card.classList.toggle("hidden", filter !== "all" && cat !== filter);
      });
      playBeep(620, 0.05);
    });
  });

  // Quick Launch Random
  document.getElementById("random-launch")?.addEventListener("click", () => {
    playBeep(880, 0.07);
    const chosen = GAME_ROUTES[Math.floor(Math.random() * GAME_ROUTES.length)];
    window.location.href = chosen;
  });

  // Keyboard shortcuts 1-5 for instant game launch
  window.addEventListener("keydown", (e) => {
    if (e.target && ["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return;
    const idx = parseInt(e.key, 10) - 1;
    if (idx >= 0 && idx < GAME_ROUTES.length) {
      playBeep(700 + idx * 50, 0.06);
      window.location.href = GAME_ROUTES[idx];
    }
  });

  // Animated cyber-constellation background canvas
  const canvas = document.getElementById("bg-canvas");
  if (canvas) {
    const ctx = canvas.getContext("2d");
    let width = 0;
    let height = 0;
    const nodes = [];
    const NODE_COUNT = 46;

    function resize() {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener("resize", resize);

    for (let i = 0; i < NODE_COUNT; i++) {
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.45,
        vy: (Math.random() - 0.5) * 0.45,
        color: i % 3 === 0 ? "#00F5FF" : i % 3 === 1 ? "#00FF9C" : "#9D4EDD",
      });
    }

    function drawFrame() {
      ctx.fillStyle = "#05070D";
      ctx.fillRect(0, 0, width, height);

      // Faint grid lines
      ctx.strokeStyle = "rgba(0, 163, 255, 0.05)";
      ctx.lineWidth = 1;
      const step = 64;
      for (let x = 0; x < width; x += step) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, height);
        ctx.stroke();
      }
      for (let y = 0; y < height; y += step) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }

      // Neural network nodes + connections
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        a.x += a.vx;
        a.y += a.vy;
        if (a.x < 0 || a.x > width) a.vx *= -1;
        if (a.y < 0 || a.y > height) a.vy *= -1;

        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 145) {
            ctx.strokeStyle = `rgba(0, 245, 255, ${(1 - dist / 145) * 0.16})`;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }

        ctx.fillStyle = a.color;
        ctx.beginPath();
        ctx.arc(a.x, a.y, 2, 0, Math.PI * 2);
        ctx.fill();
      }

      requestAnimationFrame(drawFrame);
    }
    requestAnimationFrame(drawFrame);
  }
})();
