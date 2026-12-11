# RAHUL G — THE DEVELOPER EXPERIENCE (V4 Setup & Publishing Guide)

Complete guide for publishing your V4 cinematic video-style GitHub profile, hosting both `1920 × 1080` MP4 films, enabling GitHub Pages for the 5-game Developer Arcade, and regenerating or customizing motion-graphics scenes.

---

## 1. Repository Structure

```text
Github_Profile/
├── README.md                              # V4 10-Scene Cinematic Video-Style Profile README
├── assets/
│   ├── github-banner.png                  # 1600x500 custom V4 hero banner
│   ├── intro-animation.gif                # Scene 01 — System Boot (900x320)
│   ├── identity-reveal.gif                # Scene 02 — Identity Reveal (900x320)
│   ├── about-animation.gif                # Scene 03 — Digital Identity (900x350)
│   ├── achievement-animation.gif          # Scene 04 — 5x Hackathon Finalist Reveal (900x340)
│   ├── technology-animation.gif           # Scene 05 — Technology Universe (900x356)
│   ├── rosatom-animation.gif              # Scene 06 — Project 01 ROSATOM (900x375)
│   ├── seaguard-animation.gif             # Scene 06 — Project 02 SeaGuard (900x375)
│   ├── embedded-animation.gif             # Scene 06 — Project 03 Smart Drip (900x375)
│   ├── iot-animation.gif                  # Scene 06 — Project 04 IoT Glove & GestureHome (900x375)
│   ├── waste-animation.gif                # Scene 06 — Project 05 Smart Waste (900x375)
│   ├── arcade-animation.gif               # Scene 07 — Developer Arcade Showcase (900x375)
│   ├── github-stats-animation.gif         # Scene 08 — GitHub Telemetry Header (900x244)
│   ├── developer-journey.gif              # Scene 09 — Developer Journey (900x356)
│   ├── contact-animation.gif              # Scene 10 — Contact Reveal (900x338)
│   ├── rahul-developer-intro.mp4          # Full 1920x1080 @ 30fps (68s) Master Video + Original Audio
│   ├── rahul-developer-preview.mp4        # Short 1920x1080 @ 30fps (15s) Teaser Video + Original Audio
│   ├── divider.svg                        # Cinematic scene separator
│   └── footer-banner.svg                  # Closing HUD banner
├── arcade/
│   ├── index.html                         # Developer Arcade hub
│   ├── style.css
│   ├── script.js
│   └── games/
│       ├── snake/                         # Cyber Snake
│       ├── tic-tac-toe/                   # Tic-Tac-Toe AI
│       ├── memory-matrix/                 # Memory Matrix
│       ├── space-defender/                # Space Defender
│       └── code-quiz/                     # Code Quiz Arena
├── video-source/
│   ├── scenes/                            # Modular Python motion-graphics scene renderers
│   ├── assets/                            # Original procedural soundtrack WAVs & backdrop
│   └── render/                            # Reproducible banner, audio, GIF & MP4 render scripts
└── documentation/
    └── SETUP.md                           # This guide
```

---

## 2. How to Publish the Profile to GitHub (`Rahulguna06/Rahulguna06`)

Run from `c:\Users\rahul\OneDrive\Pictures\Documents\Github_Profile`:

```powershell
git init
git branch -M main
git remote add origin https://github.com/Rahulguna06/Rahulguna06.git
git pull origin main --allow-unrelated-histories
git add README.md assets/ arcade/ video-source/ documentation/
git commit -m "feat: launch V4 cinematic video-style GitHub profile, 14 GIFs, 1080p MP4s, and Developer Arcade"
git push -u origin main
```

> **Note on WAV source files:** If you want to keep your Git history even leaner, you can exclude `video-source/assets/*.wav` via `.gitignore` (since `video-source/render/audio_synth.py` regenerates them deterministically in ~1 second) while committing the compact H.264 MP4s (`assets/rahul-developer-intro.mp4` and `assets/rahul-developer-preview.mp4`).

---

## 3. How to Enable GitHub Pages for the Developer Arcade & Direct Video Streaming

1. Open [https://github.com/Rahulguna06/Rahulguna06/settings/pages](https://github.com/Rahulguna06/Rahulguna06/settings/pages).
2. Under **Source**, choose **Deploy from a branch** → branch **`main`** → folder **`/ (root)`** → **Save**.
3. Wait 1–2 minutes for deployment. Your live URLs become:
   - **Developer Arcade Hub:** `https://rahulguna06.github.io/Rahulguna06/arcade/`
   - **Master Video Stream:** `https://rahulguna06.github.io/Rahulguna06/assets/rahul-developer-intro.mp4`
   - **15s Preview Stream:** `https://rahulguna06.github.io/Rahulguna06/assets/rahul-developer-preview.mp4`

### Updating Links in `README.md` After Enabling GitHub Pages

Before GitHub Pages is active, `README.md` uses verified relative repo paths (`./arcade/...` and `./assets/*.mp4`) so there are zero broken 404s. Once GitHub Pages is live, update:

| Target | Pre-Deployment Path | Live GitHub Pages URL |
| :--- | :--- | :--- |
| **Arcade Hub** | `./arcade/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/` |
| **Cyber Snake** | `./arcade/games/snake/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/games/snake/` |
| **Tic-Tac-Toe AI** | `./arcade/games/tic-tac-toe/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/games/tic-tac-toe/` |
| **Memory Matrix** | `./arcade/games/memory-matrix/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/games/memory-matrix/` |
| **Space Defender** | `./arcade/games/space-defender/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/games/space-defender/` |
| **Code Quiz Arena** | `./arcade/games/code-quiz/index.html` | `https://rahulguna06.github.io/Rahulguna06/arcade/games/code-quiz/` |
| **Full 68s Video** | `./assets/rahul-developer-intro.mp4` | `https://rahulguna06.github.io/Rahulguna06/assets/rahul-developer-intro.mp4` |
| **15s Preview Video** | `./assets/rahul-developer-preview.mp4` | `https://rahulguna06.github.io/Rahulguna06/assets/rahul-developer-preview.mp4` |

Alternatively, you can attach both `.mp4` files to a **GitHub Release** (`v1.0-cinema`) on `Rahulguna06/Rahulguna06` and link directly to the release download URLs.

---

## 4. Re-Rendering GIFs or 1080p MP4 Videos Locally

With Python + `pillow`, `numpy`, and `imageio-ffmpeg` installed:

```powershell
python video-source/render/build_v4_banner.py
python video-source/render/audio_synth.py
python video-source/render/render_gifs.py
python video-source/render/render_videos.py
```

---

## 5. Replacing Illustrative Project Animations with Real Captures

Whenever you record real project demos or screenshots:
1. Replace `assets/rosatom-animation.gif`, `assets/seaguard-animation.gif`, `assets/embedded-animation.gif`, `assets/iot-animation.gif`, or `assets/waste-animation.gif` with optimized `900×375` GIFs (`< 800 KB` recommended for fast GitHub load speed).
2. Update the caption under that project from *Original Illustrative Animation* to *Live Project Recording*.
3. Replace any `Link Pending` repository badges once those repositories are made public.
