"""
Renders all 14 optimized animated GIFs for the V4 Cinematic Video-Style GitHub Profile README.
Uses FFmpeg two-pass palettegen/paletteuse for sharp typography and lightweight GitHub load times.
"""
import os
import sys
import subprocess
import imageio_ffmpeg

ROOT = r"c:\Users\rahul\OneDrive\Pictures\Documents\Github_Profile"
sys.path.insert(0, os.path.join(ROOT, "video-source"))

from scenes.scenes_intro import (
    render_scene_01_boot,
    render_scene_02_identity,
    render_scene_03_about,
    render_scene_04_achievement,
)
from scenes.scenes_tech_proj import (
    render_scene_05_technology,
    render_scene_06_rosatom,
    render_scene_06_seaguard,
    render_scene_06_embedded,
    render_scene_06_iot,
    render_scene_06_waste,
)
from scenes.scenes_outro import (
    render_scene_07_arcade,
    render_scene_08_github_stats,
    render_scene_09_journey,
    render_scene_10_contact,
)

ASSETS_DIR = os.path.join(ROOT, "assets")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

GIF_JOBS = [
    ("intro-animation.gif",        render_scene_01_boot,         900, 320, 14, 42),
    ("identity-reveal.gif",        render_scene_02_identity,     900, 320, 14, 40),
    ("about-animation.gif",        render_scene_03_about,        900, 350, 12, 36),
    ("achievement-animation.gif",  render_scene_04_achievement,  900, 340, 14, 42),
    ("technology-animation.gif",   render_scene_05_technology,   900, 356, 12, 36),
    ("rosatom-animation.gif",      render_scene_06_rosatom,      900, 375, 14, 42),
    ("seaguard-animation.gif",     render_scene_06_seaguard,     900, 375, 12, 36),
    ("embedded-animation.gif",     render_scene_06_embedded,     900, 375, 12, 36),
    ("iot-animation.gif",          render_scene_06_iot,          900, 375, 12, 36),
    ("waste-animation.gif",        render_scene_06_waste,        900, 375, 12, 36),
    ("arcade-animation.gif",       render_scene_07_arcade,       900, 375, 14, 42),
    ("github-stats-animation.gif", render_scene_08_github_stats, 900, 244, 12, 30),
    ("developer-journey.gif",      render_scene_09_journey,      900, 356, 14, 38),
    ("contact-animation.gif",      render_scene_10_contact,      900, 338, 12, 36),
]

def render_gif(filename, render_fn, W, H, fps, n_frames):
    out_path = os.path.join(ASSETS_DIR, filename)
    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-lavfi", "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
        "-loop", "0",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for i in range(n_frames):
        t = i / float(n_frames)
        frame = render_fn(W, H, t)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed on {filename}: {err.decode('utf-8', errors='replace')[:400]}")
    kb = os.path.getsize(out_path) / 1024.0
    print(f"[GIF OK] {filename:28s} | {W}x{H} @ {fps}fps ({n_frames}f) | {kb:6.1f} KB")

def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    total_kb = 0.0
    for job in GIF_JOBS:
        render_gif(*job)
        total_kb += os.path.getsize(os.path.join(ASSETS_DIR, job[0])) / 1024.0
    print(f"\nALL {len(GIF_JOBS)} ANIMATED GIFS RENDERED SUCCESSFULLY! Total size: {total_kb/1024:.2f} MB")

if __name__ == "__main__":
    main()
