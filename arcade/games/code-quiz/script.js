(() => {
  "use strict";

  const BANK = [
    // JAVA (5)
    { topic: "Java", q: "Why are Java String objects immutable by design?", options: ["To enable string pool caching, thread safety, and reliable hashCodes", "Because Java cannot allocate heap arrays dynamically", "To force developers to use char arrays for every loop", "Because JVM does not support garbage collection on strings"], ans: 0, exp: "Immutability allows safe sharing in the String Pool, guarantees thread safety, and lets hashCode() be cached safely." },
    { topic: "Java", q: "What is the average time complexity of get() and put() in a Java HashMap?", options: ["O(n)", "O(log n)", "O(1)", "O(n log n)"], ans: 2, exp: "With a well-distributed hash function, HashMap computes the bucket index directly in O(1) average time." },
    { topic: "Java", q: "Which Java keyword prevents a class from being subclassed?", options: ["static", "sealed-off", "final", "const"], ans: 2, exp: "Declaring a class as final prevents inheritance; String and Integer in java.lang are final classes." },
    { topic: "Java", q: "What does the JVM execute after javac compiles a .java source file?", options: ["Native x86 assembly directly", "Platform-independent Java bytecode (.class)", "JavaScript AST tokens", "LLVM IR bitcode"], ans: 1, exp: "javac compiles Java source into .class bytecode executed or JIT-compiled by the Java Virtual Machine." },
    { topic: "Java", q: "In Java, which collection guarantees unique elements with no duplicates?", options: ["ArrayList", "LinkedList", "HashSet", "Vector"], ans: 2, exp: "HashSet implements the Set interface backed by a HashMap, rejecting duplicate entries." },

    // C (5)
    { topic: "C", q: "In embedded C, why is the 'volatile' qualifier placed on a hardware status register pointer?", options: ["To store the variable inside flash ROM", "To prevent the compiler from optimizing away reads/writes that hardware or ISRs can modify", "To double the integer bit width", "To allocate the register on the heap"], ans: 1, exp: "volatile forces the compiler to read/write the actual memory address every time instead of caching it in a CPU register." },
    { topic: "C", q: "What is the difference between sizeof(\"ABC\") and strlen(\"ABC\") in C?", options: ["Both return 3", "sizeof returns 4 (includes '\\0'), while strlen returns 3", "sizeof returns 3, while strlen returns 4", "Both return 8 on 64-bit systems"], ans: 1, exp: "A C string literal \"ABC\" stores 4 bytes ('A','B','C','\\0'); strlen counts characters before the null terminator." },
    { topic: "C", q: "Which bitwise expression sets bit 3 (0-indexed) of register REG without changing other bits?", options: ["REG &= ~(1 << 3)", "REG |= (1 << 3)", "REG ^= (3 << 1)", "REG = (1 << 3)"], ans: 1, exp: "Bitwise OR with (1 << 3) forces bit 3 to 1 while preserving all remaining bits." },
    { topic: "C", q: "Memory dynamically allocated via malloc() resides in which region?", options: ["Call stack", "Heap", "Read-only .rodata segment", "CPU instruction cache only"], ans: 1, exp: "malloc() allocates runtime-sized blocks on the heap until released with free()." },
    { topic: "C", q: "What does dereferencing an uninitialized pointer in C cause?", options: ["Guaranteed zero value", "Compile-time type coercion", "Undefined behavior (often a segmentation fault)", "Automatic memory allocation"], ans: 2, exp: "Uninitialized pointers hold indeterminate addresses; dereferencing them leads to undefined behavior." },

    // PYTHON (5)
    { topic: "Python", q: "Why should mutable objects like [] be avoided as default function arguments in Python?", options: ["Python raises a SyntaxError", "The default list is created once at function definition and shared across calls", "Lists cannot be passed to functions", "It doubles recursion depth limits"], ans: 1, exp: "Default argument expressions evaluate once at def-time; mutating a default list persists across future invocations." },
    { topic: "Python", q: "Which Python data structure is immutable and hashable (when its elements are immutable)?", options: ["list", "dict", "set", "tuple"], ans: 3, exp: "Tuples cannot be modified after creation and can serve as dictionary keys when containing hashable elements." },
    { topic: "Python", q: "What is the primary advantage of a generator expression (x*x for x in range(10**6)) over a list comprehension?", options: ["Faster random indexing by position", "Lazy evaluation with O(1) memory footprint", "Automatic multi-core GPU execution", "It sorts results automatically"], ans: 1, exp: "Generators yield one item at a time instead of materializing all one million items in RAM." },
    { topic: "Python", q: "What does the slice 'cyber'[::-1] evaluate to?", options: ["'cyber'", "'rebyc'", "'cybe'", "IndexError"], ans: 1, exp: "A step of -1 traverses the sequence backwards, reversing the string to 'rebyc'." },
    { topic: "Python", q: "Average lookup time for checking 'key in my_dict' in Python is:", options: ["O(n)", "O(log n)", "O(1)", "O(n^2)"], ans: 2, exp: "Python dictionaries are implemented as hash tables with O(1) average-case membership lookup." },

    // JAVASCRIPT (5)
    { topic: "JavaScript", q: "What is the key difference between == and === in JavaScript?", options: ["=== compares both value and type without coercion", "== is faster because it checks memory pointers", "=== only works on numbers", "There is no difference in ES6"], ans: 0, exp: "Strict equality (===) requires matching types and values, avoiding surprising implicit type conversions." },
    { topic: "JavaScript", q: "Which queue runs first after the current call stack clears in the JavaScript Event Loop?", options: ["setTimeout macrotask queue", "Promise microtask queue", "requestAnimationFrame queue", "Disk I/O queue"], ans: 1, exp: "Microtasks (such as Promise .then callbacks) drain completely before the next macrotask like setTimeout." },
    { topic: "JavaScript", q: "If you declare 'const cfg = { port: 8080 };', can you execute 'cfg.port = 3000;'?", options: ["No, it throws a TypeError", "Yes — const prevents reassigning cfg, not mutating its properties", "Only inside async functions", "Only in non-strict mode"], ans: 1, exp: "const locks the variable binding, not the internal mutability of objects or arrays." },
    { topic: "JavaScript", q: "Which array method returns a brand-new transformed array of the same length?", options: ["forEach()", "map()", "push()", "splice()"], ans: 1, exp: "Array.prototype.map() applies a callback to every element and returns a new array without mutating the original." },
    { topic: "JavaScript", q: "A function that remembers variables from its outer lexical scope even after the outer function returns is called a:", options: ["Prototype", "Closure", "Mixin", "Generator"], ans: 1, exp: "Closures preserve access to their lexical environment, enabling private state and callbacks." },

    // ELECTRONICS & EMBEDDED (5)
    { topic: "Electronics", q: "Which two signal lines form the standard I2C communication bus used by sensors like the TCS34725?", options: ["TX and RX", "MOSI and MISO", "SDA (Data) and SCL (Clock)", "D+ and D-"], ans: 2, exp: "I2C is a synchronous two-wire serial bus using open-drain SDA (Serial Data) and SCL (Serial Clock) with pull-up resistors." },
    { topic: "Electronics", q: "According to the Nyquist-Shannon sampling theorem, to capture a 5 kHz signal without aliasing, sampling frequency must exceed:", options: ["2.5 kHz", "5 kHz", "10 kHz", "20 kHz"], ans: 2, exp: "Sampling rate fs must be strictly greater than twice the highest signal frequency component (fs > 2 * fmax = 10 kHz)." },
    { topic: "Electronics", q: "A 12-bit ADC (like on ESP32/STM32) resolves an analog voltage into how many discrete digital levels?", options: ["256", "1024", "4096", "65536"], ans: 2, exp: "An N-bit ADC provides 2^N quantization levels; 2^12 = 4096 discrete steps (0 to 4095)." },
    { topic: "Electronics", q: "In a voltage divider with two equal 10 kΩ resistors connected across 3.3 V, the midpoint voltage is:", options: ["3.30 V", "1.65 V", "0.825 V", "0.33 V"], ans: 1, exp: "Vout = Vin * R2 / (R1 + R2) = 3.3 * 10k / 20k = 1.65 V." },
    { topic: "Electronics", q: "Increasing the PWM duty cycle from 25% to 75% on a DC motor driver will:", options: ["Reduce average voltage delivered", "Increase average voltage and speed delivered", "Reverse the motor polarity", "Halve the PWM carrier frequency"], ans: 1, exp: "Average output voltage scales linearly with PWM duty cycle: Vavg = DutyCycle * Vsupply." },
  ];

  const trackBtns = document.querySelectorAll(".track-btn");
  const qProgressEl = document.getElementById("q-progress");
  const scoreEl = document.getElementById("score");
  const streakEl = document.getElementById("streak");
  const bestEl = document.getElementById("best");
  const progressFill = document.getElementById("progress-fill");
  const quizCard = document.getElementById("quiz-card");
  const resultCard = document.getElementById("result-card");
  const topicPill = document.getElementById("topic-pill");
  const qIndexEl = document.getElementById("q-index");
  const questionText = document.getElementById("question-text");
  const optionsEl = document.getElementById("options");
  const feedbackEl = document.getElementById("feedback");
  const nextBtn = document.getElementById("next-btn");
  const restartBtn = document.getElementById("restart-btn");
  const playAgainBtn = document.getElementById("play-again-btn");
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

  let selectedTrack = "ALL";
  let questions = [];
  let current = 0;
  let score = 0;
  let streak = 0;
  let maxStreak = 0;
  let correctCount = 0;
  let answered = false;
  let best = parseInt(localStorage.getItem("rahul_arcade_best_quiz") || "0", 10);
  bestEl.textContent = String(best);

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function startSession() {
    const pool = selectedTrack === "ALL" ? BANK : BANK.filter((q) => q.topic === selectedTrack);
    questions = shuffle(pool).slice(0, selectedTrack === "ALL" ? 10 : pool.length);
    current = 0;
    score = 0;
    streak = 0;
    maxStreak = 0;
    correctCount = 0;
    answered = false;
    quizCard.classList.remove("hidden");
    resultCard.classList.add("hidden");
    const sess = parseInt(localStorage.getItem("rahul_arcade_sessions") || "0", 10) + 1;
    localStorage.setItem("rahul_arcade_sessions", String(sess));
    renderQuestion();
  }

  function updateHUD() {
    qProgressEl.textContent = `${Math.min(current + 1, questions.length)}/${questions.length}`;
    scoreEl.textContent = String(score);
    streakEl.textContent = String(streak);
    bestEl.textContent = String(best);
    const pct = ((current + (answered ? 1 : 0)) / questions.length) * 100;
    progressFill.style.width = `${Math.max(5, pct)}%`;
  }

  function renderQuestion() {
    answered = false;
    const item = questions[current];
    topicPill.textContent = item.topic.toUpperCase();
    qIndexEl.textContent = `SIGNAL #${String(current + 1).padStart(2, "0")}`;
    questionText.textContent = item.q;
    feedbackEl.className = "feedback hidden";
    feedbackEl.textContent = "";
    nextBtn.classList.add("hidden");
    nextBtn.textContent = current === questions.length - 1 ? "VIEW RESULTS →" : "NEXT CHALLENGE →";

    optionsEl.innerHTML = "";
    item.options.forEach((opt, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "option-btn";
      btn.innerHTML = `<span class="option-key">${idx + 1}</span><span>${opt}</span>`;
      btn.addEventListener("click", () => submitAnswer(idx));
      optionsEl.appendChild(btn);
    });
    updateHUD();
  }

  function submitAnswer(choiceIdx) {
    if (answered) return;
    answered = true;
    const item = questions[current];
    const btns = Array.from(optionsEl.querySelectorAll(".option-btn"));
    btns.forEach((b, i) => {
      b.disabled = true;
      if (i === item.ans) b.classList.add("correct");
      else if (i === choiceIdx) b.classList.add("wrong");
    });

    if (choiceIdx === item.ans) {
      streak += 1;
      maxStreak = Math.max(maxStreak, streak);
      correctCount += 1;
      const pts = 100 + (streak - 1) * 20;
      score += pts;
      feedbackEl.className = "feedback ok";
      feedbackEl.innerHTML = `<strong>CORRECT (+${pts} pts)</strong> — ${item.exp}`;
      beep(860, 0.08, "triangle");
    } else {
      streak = 0;
      feedbackEl.className = "feedback bad";
      feedbackEl.innerHTML = `<strong>INCORRECT</strong> — ${item.exp}`;
      beep(240, 0.12, "sawtooth");
    }

    if (score > best) {
      best = score;
      localStorage.setItem("rahul_arcade_best_quiz", String(best));
    }
    nextBtn.classList.remove("hidden");
    updateHUD();
  }

  function advance() {
    if (!answered) return;
    if (current + 1 < questions.length) {
      current += 1;
      renderQuestion();
    } else {
      showResults();
    }
  }

  function showResults() {
    quizCard.classList.add("hidden");
    resultCard.classList.remove("hidden");
    const acc = Math.round((correctCount / questions.length) * 100);
    let rank = "ENGINEERING CADET";
    if (acc >= 90) rank = "PRINCIPAL ARCHITECT";
    else if (acc >= 70) rank = "SYSTEMS ENGINEER";
    else if (acc >= 50) rank = "PROTOTYPE BUILDER";

    document.getElementById("result-rank").textContent = rank;
    document.getElementById("result-summary").textContent =
      `You solved ${correctCount} of ${questions.length} technical challenges in the ${selectedTrack === "ALL" ? "Mixed" : selectedTrack} track.`;
    document.getElementById("res-acc").textContent = `${acc}%`;
    document.getElementById("res-score").textContent = String(score);
    document.getElementById("res-streak").textContent = String(maxStreak);
    beep(960, 0.14, "sine");
  }

  trackBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedTrack = btn.getAttribute("data-track");
      trackBtns.forEach((b) => b.classList.toggle("active", b === btn));
      beep(620, 0.05);
      startSession();
    });
  });

  nextBtn.addEventListener("click", advance);
  restartBtn.addEventListener("click", startSession);
  playAgainBtn.addEventListener("click", startSession);

  window.addEventListener("keydown", (e) => {
    if (!quizCard.classList.contains("hidden")) {
      if (["1", "2", "3", "4"].includes(e.key) && !answered) {
        submitAnswer(parseInt(e.key, 10) - 1);
      } else if (e.key === "Enter" && answered) {
        advance();
      }
    }
    if (e.key.toLowerCase() === "r") startSession();
  });

  startSession();
})();
