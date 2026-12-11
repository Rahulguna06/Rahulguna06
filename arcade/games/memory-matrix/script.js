(() => {
  "use strict";

  // 12 original engineering & cyber SVG icons
  const SYMBOLS = [
    { id: "cpu", label: "MCU", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00F5FF" stroke-width="1.8"><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9" y="9" width="6" height="6" fill="#00FF9C" fill-opacity="0.35"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>' },
    { id: "wave", label: "SCOPE", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00FF9C" stroke-width="2"><path d="M2 12h3l2.5-7 4 14 3.5-9 2 2H22"/></svg>' },
    { id: "gate", label: "LOGIC", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#9D4EDD" stroke-width="1.8"><path d="M4 8h4M4 16h4M18 12h4"/><path d="M8 6h5a6 6 0 0 1 0 12H8z" fill="#9D4EDD" fill-opacity="0.25"/></svg>' },
    { id: "ai", label: "NEURAL", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00A3FF" stroke-width="1.7"><circle cx="5" cy="7" r="2"/><circle cx="5" cy="17" r="2"/><circle cx="12" cy="12" r="2.5" fill="#00F5FF"/><circle cx="19" cy="7" r="2"/><circle cx="19" cy="17" r="2"/><path d="M7 8l3.5 3M7 16l3.5-3M14 11l3.5-3M14 13l3.5 3"/></svg>' },
    { id: "wifi", label: "IOT", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00F5FF" stroke-width="2"><path d="M3 9a13 13 0 0 1 18 0M6.5 13a8 8 0 0 1 11 0M10 17a3 3 0 0 1 4 0"/><circle cx="12" cy="20" r="1.4" fill="#00FF9C"/></svg>' },
    { id: "radar", label: "RADAR", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00FF9C" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5" stroke-opacity="0.6"/><path d="M12 12l6-6"/><circle cx="12" cy="12" r="1.6" fill="#00FF9C"/></svg>' },
    { id: "solar", label: "SOLAR", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#FFC400" stroke-width="1.8"><circle cx="12" cy="12" r="4" fill="#FFC400" fill-opacity="0.25"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/></svg>' },
    { id: "bolt", label: "220KV", svg: '<svg viewBox="0 0 24 24" fill="#00F5FF" fill-opacity="0.25" stroke="#00F5FF" stroke-width="1.8"><polygon points="13,2 4,14 11,14 10,22 20,10 13,10"/></svg>' },
    { id: "code", label: "CODE", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00FF9C" stroke-width="2"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14"/></svg>' },
    { id: "shield", label: "CYBER", svg: '<svg viewBox="0 0 24 24" fill="#9D4EDD" fill-opacity="0.25" stroke="#9D4EDD" stroke-width="1.8"><path d="M12 3l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6l8-3z"/></svg>' },
    { id: "sat", label: "ORBIT", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00A3FF" stroke-width="1.8"><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M3 7l4 4-2 2-4-4zM17 13l4 4-2 2-4-4zM14 10l4-4"/></svg>' },
    { id: "gear", label: "ARM", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="#00F5FF" stroke-width="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2.2 2.2M16.8 16.8L19 19M19 5l-2.2 2.2M7.2 16.8L5 19"/></svg>' },
  ];

  const gridEl = document.getElementById("grid");
  const timerEl = document.getElementById("timer");
  const movesEl = document.getElementById("moves");
  const matchesEl = document.getElementById("matches");
  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const modal = document.getElementById("victory-modal");
  const victorySummary = document.getElementById("victory-summary");
  const playAgainBtn = document.getElementById("play-again-btn");
  const restartBtn = document.getElementById("restart-btn");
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
    beep(soundOn ? 740 : 300, 0.06);
  });

  let pairCount = 6;
  let flipped = [];
  let lock = false;
  let moves = 0;
  let matchedPairs = 0;
  let score = 0;
  let seconds = 0;
  let timerId = null;
  let started = false;
  let best = parseInt(localStorage.getItem("rahul_arcade_best_memory") || "0", 10);
  bestEl.textContent = String(best);

  function formatTime(s) {
    const mm = String(Math.floor(s / 60)).padStart(2, "0");
    const ss = String(s % 60).padStart(2, "0");
    return `${mm}:${ss}`;
  }

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function updateHUD() {
    timerEl.textContent = formatTime(seconds);
    movesEl.textContent = String(moves);
    matchesEl.textContent = `${matchedPairs}/${pairCount}`;
    scoreEl.textContent = String(score);
    bestEl.textContent = String(best);
  }

  function startTimer() {
    if (started) return;
    started = true;
    timerId = setInterval(() => {
      seconds += 1;
      timerEl.textContent = formatTime(seconds);
    }, 1000);
  }

  function initGame() {
    clearInterval(timerId);
    started = false;
    flipped = [];
    lock = false;
    moves = 0;
    matchedPairs = 0;
    score = 0;
    seconds = 0;
    modal.classList.add("hidden");
    updateHUD();

    const sess = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10) + 1;
    localStorage.setItem("rahul_arcade_sessions", String(sess));

    gridEl.className = `matrix-grid ${pairCount === 12 ? "cols-6" : "cols-4"}`;
    const chosen = SYMBOLS.slice(0, pairCount);
    const deck = shuffle([...chosen, ...chosen]);

    gridEl.innerHTML = "";
    deck.forEach((sym, i) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "card";
      btn.setAttribute("data-id", sym.id);
      btn.setAttribute("aria-label", `Memory node ${i + 1}`);
      btn.innerHTML = `
        <div class="card-inner">
          <div class="card-face card-back"></div>
          <div class="card-face card-front">
            ${sym.svg}
            <span class="card-label">${sym.label}</span>
          </div>
        </div>
      `;
      btn.addEventListener("click", () => handleFlip(btn));
      gridEl.appendChild(btn);
    });
  }

  function handleFlip(card) {
    if (lock || card.classList.contains("flipped") || card.classList.contains("matched")) return;
    startTimer();
    card.classList.add("flipped");
    flipped.push(card);
    beep(580, 0.05);

    if (flipped.length === 2) {
      moves += 1;
      lock = true;
      const [c1, c2] = flipped;
      const isMatch = c1.getAttribute("data-id") === c2.getAttribute("data-id");

      if (isMatch) {
        c1.classList.add("matched");
        c2.classList.add("matched");
        matchedPairs += 1;
        score += 120;
        flipped = [];
        lock = false;
        beep(880, 0.09, "triangle");
        updateHUD();

        if (matchedPairs === pairCount) {
          clearInterval(timerId);
          const timeBonus = Math.max(0, pairCount * 45 - seconds * 3);
          const accuracyBonus = Math.max(0, (pairCount * 2 - moves) * 20);
          score += timeBonus + accuracyBonus;
          if (score > best) {
            best = score;
            localStorage.setItem("rahul_arcade_best_memory", String(best));
          }
          updateHUD();
          victorySummary.textContent = `Cleared ${pairCount} pairs in ${moves} moves (${formatTime(seconds)}) • Final Score: ${score} pts.`;
          setTimeout(() => modal.classList.remove("hidden"), 350);
        }
      } else {
        score = Math.max(0, score - 15);
        updateHUD();
        setTimeout(() => {
          c1.classList.remove("flipped");
          c2.classList.remove("flipped");
          flipped = [];
          lock = false;
          beep(260, 0.07, "sawtooth");
        }, 680);
      }
    }
  }

  diffBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      pairCount = parseInt(btn.getAttribute("data-pairs"), 10);
      diffBtns.forEach((b) => b.classList.toggle("active", b === btn));
      beep(640, 0.05);
      initGame();
    });
  });

  restartBtn.addEventListener("click", initGame);
  playAgainBtn.addEventListener("click", initGame);
  window.addEventListener("keydown", (e) => {
    if (e.key.toLowerCase() === "r") initGame();
  });

  initGame();
})();
