"""
Renders BOTH 1920x1080 @ 30 FPS Cinematic MP4 Portfolio Videos with original synthesized soundtrack:
  1. assets/rahul-developer-intro.mp4    (~68 seconds, full 10-scene cinematic story)
  2. assets/rahul-developer-preview.mp4  (15 seconds, high-energy teaser cut)
"""
import os
import sys
import subprocess
import numpy as np
from PIL import Image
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
AUDIO_DIR = os.path.join(ROOT, "video-source", "assets")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H, FPS = 1920, 1080, 30
TRANS_FRAMES = 15  # 0.5-second smooth cinematic cross-dissolve between scenes!

def render_sequence(segments, audio_wav, out_mp4):
    """
    segments: list of (render_fn, duration_seconds)
    Streams true 1920x1080 @ 30 FPS RGB frames directly into FFmpeg libx264 + AAC audio.
    """
    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", audio_wav,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    # Build frame timeline with smooth cross-dissolve transitions
    total_written = 0
    num_segs = len(segments)
    for idx, (fn, dur) in enumerate(segments):
        n_f = int(round(dur * FPS))
        has_next = idx + 1 < num_segs
        next_fn = segments[idx + 1][0] if has_next else None

        for f in range(n_f):
            t_local = f / float(max(1, n_f - 1))
            im1 = fn(W, H, t_local)

            # Fade in from black at very beginning of video
            if idx == 0 and f < 15:
                alpha = f / 15.0
                arr = (np.asarray(im1, dtype=np.float32) * alpha).astype(np.uint8)
                proc.stdin.write(arr.tobytes())
            # Cross-dissolve into next scene on final TRANS_FRAMES
            elif has_next and f >= n_f - TRANS_FRAMES:
                blend = (f - (n_f - TRANS_FRAMES)) / float(TRANS_FRAMES)
                im2 = next_fn(W, H, (f - (n_f - TRANS_FRAMES)) / float(FPS * segments[idx + 1][1]))
                out_im = Image.blend(im1, im2, blend)
                proc.stdin.write(out_im.tobytes())
            # Fade out to black at very end of video
            elif not has_next and f >= n_f - 20:
                alpha = max(0.0, (n_f - 1 - f) / 20.0)
                arr = (np.asarray(im1, dtype=np.float32) * alpha).astype(np.uint8)
                proc.stdin.write(arr.tobytes())
            else:
                proc.stdin.write(im1.tobytes())
            total_written += 1

    proc.stdin.close()
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg video encode failed: {err.decode('utf-8', errors='replace')[-600:]}")
    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[MP4 OK] {out_mp4} | {W}x{H} @ {FPS}fps | {total_written} frames ({total_written/FPS:.1f}s) | {mb:.2f} MB")

def main():
    # 1. FULL MASTER INTRO VIDEO (~68 seconds, 1920x1080 @ 30 FPS)
    master_segments = [
        (render_scene_01_boot,         5.5),
        (render_scene_02_identity,     5.5),
        (render_scene_03_about,        5.5),
        (render_scene_04_achievement,  5.5),
        (render_scene_05_technology,   5.5),
        (render_scene_06_rosatom,      6.0),
        (render_scene_06_seaguard,     5.0),
        (render_scene_06_embedded,     4.5),
        (render_scene_06_iot,          5.5),
        (render_scene_06_waste,        4.5),
        (render_scene_07_arcade,       5.5),
        (render_scene_08_github_stats, 4.5),
        (render_scene_10_contact,      5.0),
    ]  # Sum = 68.0 seconds!
    render_sequence(
        master_segments,
        os.path.join(AUDIO_DIR, "soundtrack_master.wav"),
        os.path.join(ASSETS_DIR, "rahul-developer-intro.mp4"),
    )

    # 2. SHORT 15-SECOND PREVIEW VIDEO (15.0 seconds, 1920x1080 @ 30 FPS)
    preview_segments = [
        (render_scene_01_boot,        2.5),
        (render_scene_02_identity,    3.0),
        (render_scene_04_achievement, 2.5),
        (render_scene_06_rosatom,     2.5),
        (render_scene_07_arcade,      2.5),
        (render_scene_10_contact,     2.0),
    ]  # Sum = 15.0 seconds!
    render_sequence(
        preview_segments,
        os.path.join(AUDIO_DIR, "soundtrack_preview.wav"),
        os.path.join(ASSETS_DIR, "rahul-developer-preview.mp4"),
    )

if __name__ == "__main__":
    main()
