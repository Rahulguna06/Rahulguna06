(() => {
  "use strict";

  const canvas = document.getElementById("space-canvas");
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;

  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const waveEl = document.getElementById("wave");
  const livesEl = document.getElementById("lives");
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
  function beep(freq, dur = 0.06, type = "square") {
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
      g.gain.setValueAtTime(0.045, audioCtx.currentTime);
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
    beep(soundOn ? 780 : 280, 0.06, "sine");
  });

  const stars = Array.from({ length: 65 }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    r: 0.7 + Math.random() * 1.4,
    speed: 0.4 + Math.random() * 1.2,
  }));

  const keys = { left: false, right: false, fire: false };
  let player = { x: W / 2, y: H - 44, w: 38, h: 28, speed: 5.5, cooldown: 0, rapidTimer: 0, invuln: 0 };
  let bullets = [];
  let enemyBullets = [];
  let enemies = [];
  let particles = [];
  let powerups = [];
  let enemyDir = 1;
  let score = 0;
  let best = parseInt(localStorage.getItem("rahul_arcade_best_space") || "0", 10);
  let wave = 1;
  let lives = 3;
  let running = false;
  let paused = false;
  let over = false;
  let rafId = null;

  bestEl.textContent = String(best);

  function spawnWave(w) {
    enemies = [];
    const rows = Math.min(4, 2 + Math.floor((w + 1) / 2));
    const cols = Math.min(8, 5 + Math.floor(w / 2));
    const spacingX = 56;
    const startX = (W - (cols - 1) * spacingX) / 2;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const isHeavy = r === 0 && w >= 2;
        enemies.push({
          x: startX + c * spacingX,
          y: 54 + r * 42,
          w: 30,
          h: 22,
          hp: isHeavy ? 2 : 1,
          type: isHeavy ? "heavy" : "scout",
        });
      }
    }
    enemyDir = 1;
  }

  function explode(x, y, color, count = 14) {
    for (let i = 0; i < count; i++) {
      const ang = Math.random() * Math.PI * 2;
      const spd = 1 + Math.random() * 3.5;
      particles.push({
        x, y,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd,
        life: 22 + Math.random() * 16,
        color,
      });
    }
  }

  function updateHUD() {
    scoreEl.textContent = String(score);
    bestEl.textContent = String(best);
    waveEl.textContent = String(wave);
    livesEl.textContent = String(lives);
  }

  function resetGame() {
    player = { x: W / 2, y: H - 44, w: 38, h: 28, speed: 5.5, cooldown: 0, rapidTimer: 0, invuln: 0 };
    bullets = [];
    enemyBullets = [];
    particles = [];
    powerups = [];
    score = 0;
    wave = 1;
    lives = 3;
    paused = false;
    over = false;
    pauseBtn.textContent = "PAUSE";
    spawnWave(wave);
    updateHUD();
  }

  function startGame() {
    cancelAnimationFrame(rafId);
    resetGame();
    running = true;
    overlay.classList.add("hidden");
    const sess = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10) + 1;
    localStorage.setItem("rahul_arcade_sessions", String(sess));
    beep(720, 0.08, "triangle");
    loop();
  }

  function endGame() {
    over = true;
    running = false;
    beep(150, 0.25, "sawtooth");
    overlayKicker.textContent = "SHIELDS DEPLETED";
    overlayTitle.textContent = `FINAL SCORE: ${score}`;
    overlayMsg.textContent = `Survived to Wave ${wave}. Best Score: ${best}. Ready to relaunch?`;
    startBtn.textContent = "PLAY AGAIN";
    overlay.classList.remove("hidden");
  }

  function update() {
    // Starfield
    stars.forEach((s) => {
      s.y += s.speed;
      if (s.y > H) { s.y = 0; s.x = Math.random() * W; }
    });

    // Player movement
    if (keys.left) player.x = Math.max(26, player.x - player.speed);
    if (keys.right) player.x = Math.min(W - 26, player.x + player.speed);
    if (player.cooldown > 0) player.cooldown--;
    if (player.rapidTimer > 0) player.rapidTimer--;
    if (player.invuln > 0) player.invuln--;

    if (keys.fire && player.cooldown === 0) {
      const rapid = player.rapidTimer > 0;
      if (rapid) {
        bullets.push({ x: player.x - 10, y: player.y - 16, vy: -8.5 });
        bullets.push({ x: player.x + 10, y: player.y - 16, vy: -8.5 });
        player.cooldown = 10;
      } else {
        bullets.push({ x: player.x, y: player.y - 18, vy: -8 });
        player.cooldown = 14;
      }
      beep(880, 0.04, "square");
    }

    // Move bullets
    bullets = bullets.filter((b) => { b.y += b.vy; return b.y > -12; });
    enemyBullets = enemyBullets.filter((b) => { b.y += b.vy; return b.y < H + 12; });

    // Move enemy formation
    const stepX = (1.1 + wave * 0.22) * enemyDir;
    let hitEdge = false;
    enemies.forEach((e) => {
      e.x += stepX;
      if (e.x < 24 || e.x > W - 24) hitEdge = true;
    });
    if (hitEdge) {
      enemyDir *= -1;
      enemies.forEach((e) => { e.y += 16; });
    }

    // Enemy firing
    if (enemies.length && Math.random() < Math.min(0.055, 0.016 + wave * 0.005)) {
      const shooter = enemies[Math.floor(Math.random() * enemies.length)];
      enemyBullets.push({ x: shooter.x, y: shooter.y + 12, vy: 3.6 + wave * 0.25 });
    }

    // Bullet vs Enemy collisions
    for (let bi = bullets.length - 1; bi >= 0; bi--) {
      const b = bullets[bi];
      for (let ei = enemies.length - 1; ei >= 0; ei--) {
        const e = enemies[ei];
        if (Math.abs(b.x - e.x) < e.w * 0.55 && Math.abs(b.y - e.y) < e.h * 0.65) {
          bullets.splice(bi, 1);
          e.hp -= 1;
          if (e.hp <= 0) {
            enemies.splice(ei, 1);
            score += e.type === "heavy" ? 30 : 15;
            explode(e.x, e.y, e.type === "heavy" ? "#00F5FF" : "#9D4EDD", 14);
            beep(520, 0.07, "triangle");
            if (Math.random() < 0.12) {
              powerups.push({ x: e.x, y: e.y, vy: 2.2 });
            }
          } else {
            explode(e.x, e.y, "#FFFFFF", 5);
            beep(660, 0.04, "sine");
          }
          if (score > best) {
            best = score;
            localStorage.setItem("rahul_arcade_best_space", String(best));
          }
          updateHUD();
          break;
        }
      }
    }

    // Powerups
    for (let i = powerups.length - 1; i >= 0; i--) {
      const p = powerups[i];
      p.y += p.vy;
      if (Math.abs(p.x - player.x) < 24 && Math.abs(p.y - player.y) < 22) {
        powerups.splice(i, 1);
        player.rapidTimer = 360;
        if (lives < 5) lives += 1;
        score += 25;
        explode(player.x, player.y, "#00FF9C", 12);
        beep(1020, 0.1, "sine");
        updateHUD();
      } else if (p.y > H + 14) {
        powerups.splice(i, 1);
      }
    }

    // Enemy bullets & breach vs Player
    for (let i = enemyBullets.length - 1; i >= 0; i--) {
      const eb = enemyBullets[i];
      if (player.invuln === 0 && Math.abs(eb.x - player.x) < 18 && Math.abs(eb.y - player.y) < 16) {
        enemyBullets.splice(i, 1);
        lives -= 1;
        player.invuln = 70;
        explode(player.x, player.y, "#FF3E6C", 18);
        beep(200, 0.14, "sawtooth");
        updateHUD();
        if (lives <= 0) { endGame(); return; }
      }
    }

    if (enemies.some((e) => e.y >= player.y - 20)) {
      lives = 0;
      updateHUD();
      endGame();
      return;
    }

    // Next wave
    if (enemies.length === 0) {
      wave += 1;
      score += 50;
      if (score > best) {
        best = score;
        localStorage.setItem("rahul_arcade_best_space", String(best));
      }
      spawnWave(wave);
      updateHUD();
      beep(940, 0.12, "triangle");
    }

    // Particles
    particles = particles.filter((p) => {
      p.x += p.vx;
      p.y += p.vy;
      p.life -= 1;
      return p.life > 0;
    });
  }

  function draw() {
    ctx.fillStyle = "#040710";
    ctx.fillRect(0, 0, W, H);

    // Stars
    stars.forEach((s) => {
      ctx.fillStyle = `rgba(180, 235, 255, ${0.35 + s.r * 0.25})`;
      ctx.fillRect(s.x, s.y, s.r, s.r);
    });

    // Player vector interceptor
    if (player.invuln % 6 < 4) {
      ctx.save();
      ctx.translate(player.x, player.y);
      ctx.shadowColor = player.rapidTimer > 0 ? "#00FF9C" : "#00F5FF";
      ctx.shadowBlur = 14;
      ctx.fillStyle = player.rapidTimer > 0 ? "#00FF9C" : "#00F5FF";
      ctx.beginPath();
      ctx.moveTo(0, -16);
      ctx.lineTo(-18, 13);
      ctx.lineTo(0, 6);
      ctx.lineTo(18, 13);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#FFFFFF";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();
    }

    // Bullets
    ctx.fillStyle = "#00FF9C";
    bullets.forEach((b) => ctx.fillRect(b.x - 2, b.y - 8, 4, 14));
    ctx.fillStyle = "#FF3E6C";
    enemyBullets.forEach((b) => ctx.fillRect(b.x - 2, b.y - 5, 4, 11));

    // Powerups
    powerups.forEach((p) => {
      ctx.save();
      ctx.shadowColor = "#00FF9C";
      ctx.shadowBlur = 12;
      ctx.fillStyle = "#00FF9C";
      ctx.beginPath();
      ctx.arc(p.x, p.y, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    });

    // Enemies
    enemies.forEach((e) => {
      ctx.save();
      ctx.translate(e.x, e.y);
      const col = e.type === "heavy" ? "#00A3FF" : "#9D4EDD";
      ctx.shadowColor = col;
      ctx.shadowBlur = 10;
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.moveTo(0, -10);
      ctx.lineTo(15, 0);
      ctx.lineTo(9, 10);
      ctx.lineTo(-9, 10);
      ctx.lineTo(-15, 0);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#00F5FF";
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.restore();
    });

    // Particles
    particles.forEach((p) => {
      ctx.fillStyle = p.color;
      ctx.globalAlpha = Math.max(0, p.life / 38);
      ctx.fillRect(p.x - 2, p.y - 2, 4, 4);
    });
    ctx.globalAlpha = 1;
  }

  function loop() {
    if (!running || paused || over) return;
    update();
    draw();
    rafId = requestAnimationFrame(loop);
  }

  function togglePause() {
    if (!running || over) return;
    paused = !paused;
    pauseBtn.textContent = paused ? "RESUME" : "PAUSE";
    if (paused) {
      cancelAnimationFrame(rafId);
      overlayKicker.textContent = "COMBAT PAUSED";
      overlayTitle.textContent = "PAUSED";
      overlayMsg.textContent = "Press P or click Resume to re-engage.";
      startBtn.textContent = "RESUME";
      overlay.classList.remove("hidden");
    } else {
      overlay.classList.add("hidden");
      loop();
    }
  }

  window.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    if (["arrowleft", "arrowright", "arrowup", " "].includes(k)) e.preventDefault();
    if (k === "arrowleft" || k === "a") keys.left = true;
    if (k === "arrowright" || k === "d") keys.right = true;
    if (k === " " || k === "arrowup" || k === "w") keys.fire = true;
    if (k === "p") togglePause();
    if (k === "r") startGame();
  });

  window.addEventListener("keyup", (e) => {
    const k = e.key.toLowerCase();
    if (k === "arrowleft" || k === "a") keys.left = false;
    if (k === "arrowright" || k === "d") keys.right = false;
    if (k === " " || k === "arrowup" || k === "w") keys.fire = false;
  });

  function bindHold(id, key) {
    const el = document.getElementById(id);
    const down = (e) => { e.preventDefault(); keys[key] = true; };
    const up = (e) => { e.preventDefault(); keys[key] = false; };
    el.addEventListener("mousedown", down);
    el.addEventListener("mouseup", up);
    el.addEventListener("mouseleave", up);
    el.addEventListener("touchstart", down, { passive: false });
    el.addEventListener("touchend", up, { passive: false });
  }
  bindHold("btn-left", "left");
  bindHold("btn-right", "right");
  bindHold("btn-fire", "fire");

  startBtn.addEventListener("click", () => {
    if (paused && running) togglePause();
    else startGame();
  });
  pauseBtn.addEventListener("click", togglePause);
  restartBtn.addEventListener("click", startGame);

  resetGame();
  draw();
})();
