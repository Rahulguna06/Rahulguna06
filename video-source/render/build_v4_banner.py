import os
import shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = r"c:\Users\rahul\OneDrive\Pictures\Documents\Github_Profile"
RAW_SRC = r"C:\Users\rahul\.gemini\antigravity\brain\ff5aa6e6-a678-49ae-a9ab-40ea58cb5bc4\developer_universe_v2_banner_bg_1796961557217.jpg"
VIDEO_ASSET_BG = os.path.join(ROOT, "video-source", "assets", "backdrop_core.jpg")
OUT_BANNER = os.path.join(ROOT, "assets", "github-banner.png")
FONTS_DIR = r"C:\Windows\Fonts"

CYAN = (0, 240, 255)
BLUE = (0, 148, 255)
TEAL = (0, 238, 198)
PURPLE = (155, 77, 235)
AMBER = (255, 196, 20)
WHITE = (255, 255, 255)
GREY = (176, 192, 212)

def font(name, size):
    p = os.path.join(FONTS_DIR, name)
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def draw_trophy(draw, cx, cy, s=1.0, col=AMBER):
    cup = [(cx - 9*s, cy - 9*s), (cx + 9*s, cy - 9*s), (cx + 6*s, cy + 2*s), (cx - 6*s, cy + 2*s)]
    draw.polygon(cup, fill=col + (255,))
    draw.arc((cx - 14*s, cy - 8*s, cx - 6*s, cy), 90, 270, fill=col + (255,), width=max(2, int(2*s)))
    draw.arc((cx + 6*s, cy - 8*s, cx + 14*s, cy), 270, 90, fill=col + (255,), width=max(2, int(2*s)))
    draw.rectangle((cx - 2*s, cy + 2*s, cx + 2*s, cy + 7*s), fill=col + (255,))
    draw.rounded_rectangle((cx - 7*s, cy + 7*s, cx + 7*s, cy + 10*s), radius=1, fill=col + (255,))

def build():
    os.makedirs(os.path.dirname(VIDEO_ASSET_BG), exist_ok=True)
    if os.path.exists(RAW_SRC):
        shutil.copy2(RAW_SRC, VIDEO_ASSET_BG)

    W, H = 1600, 500
    bg = Image.open(VIDEO_ASSET_BG).convert("RGBA")
    bw, bh = bg.size
    th = int(bh * (W / bw) * 0.78)
    resized = bg.resize((W, th), Image.Resampling.LANCZOS)
    top = max(0, (th - H) // 2)
    canvas = resized.crop((0, top, W, top + H))
    canvas = ImageEnhance.Contrast(canvas.convert("RGB")).enhance(1.10)
    canvas = ImageEnhance.Sharpness(canvas).enhance(1.12).convert("RGBA")

    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for x in range(1060):
        a = int(30 * (x / 160)) if x < 160 else (82 if x < 820 else int(82 * (1 - (x - 820) / 240.0)))
        vd.line([(x, 0), (x, H)], fill=(4, 6, 12, max(0, a)))
    canvas = Image.alpha_composite(canvas, vig)

    # Outer cinematic chamfer frame
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    cut = 22
    pts = [(12 + cut, 12), (W - 12 - cut, 12), (W - 12, 12 + cut), (W - 12, H - 12 - cut),
           (W - 12 - cut, H - 12), (12 + cut, H - 12), (12, H - 12 - cut), (12, 12 + cut)]
    fd.line(pts + [pts[0]], fill=CYAN + (95,), width=2)
    fd.line([(12 + cut, 12), (12 + cut + 86, 12)], fill=TEAL + (235,), width=3)
    fd.line([(W - 12 - cut - 86, H - 12), (W - 12 - cut, H - 12)], fill=PURPLE + (235,), width=3)
    canvas = Image.alpha_composite(canvas, frame)

    x0 = 205
    kl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kl)
    fk = font("consolab.ttf", 15)
    kt = "RAHUL G  —  THE DEVELOPER EXPERIENCE"
    kb = kd.textbbox((0, 0), kt, font=fk)
    kd.rounded_rectangle((x0, 56, x0 + (kb[2] - kb[0]) + 46, 56 + (kb[3] - kb[1]) + 16), radius=6, fill=(6, 16, 32, 228), outline=TEAL + (195,), width=1)
    kd.ellipse((x0 + 13, 65, x0 + 23, 75), fill=TEAL + (255,))
    kd.text((x0 + 32, 63), kt, font=fk, fill=TEAL + (250,))
    canvas = Image.alpha_composite(canvas, kl)

    fh = font("bahnschrift.ttf", 94)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((x0, 108), "RAHUL G", font=fh, fill=CYAN + (175,))
    gl = gl.filter(ImageFilter.GaussianBlur(11))
    canvas = Image.alpha_composite(canvas, gl)

    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    d.text((x0, 108), "RAHUL G", font=fh, fill=WHITE + (255,))

    # Gradient bar
    bar_y, bar_w = 216, 610
    for i in range(bar_w):
        t = i / bar_w
        c = lerp(BLUE, CYAN, t / 0.35) if t < 0.35 else (lerp(CYAN, TEAL, (t - 0.35) / 0.35) if t < 0.70 else lerp(TEAL, PURPLE, (t - 0.70) / 0.30))
        d.line([(x0 + i, bar_y), (x0 + i, bar_y + 3)], fill=c + (int(250 * (1 - 0.55 * (t ** 1.7))),))

    # Role line (ZERO college/degree/department mentions)
    fs = font("bahnschrift.ttf", 27)
    s1, s2, s3 = "AI-ASSISTED DEVELOPER", "  |  ", "SOFTWARE • EMBEDDED • IoT"
    d.text((x0, 238), s1, font=fs, fill=WHITE + (250,))
    w1 = d.textbbox((0, 0), s1, font=fs)[2]
    d.text((x0 + w1, 238), s2, font=fs, fill=CYAN + (235,))
    w2 = d.textbbox((0, 0), s2, font=fs)[2]
    d.text((x0 + w1 + w2, 238), s3, font=fs, fill=TEAL + (255,))

    # Verified 5× Achievement Pill
    fa = font("segoeuib.ttf", 23)
    at = "5× NATIONAL HACKATHON FINALIST"
    ab = d.textbbox((0, 0), at, font=fa)
    bx1, by1, bx2, by2 = x0, 290, x0 + (ab[2] - ab[0]) + 68, 290 + (ab[3] - ab[1]) + 26
    bglow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(bglow).rounded_rectangle((bx1, by1, bx2, by2), radius=8, outline=TEAL + (175,), width=4)
    canvas = Image.alpha_composite(canvas, bglow.filter(ImageFilter.GaussianBlur(8)))

    d.rounded_rectangle((bx1, by1, bx2, by2), radius=8, fill=(8, 28, 38, 235), outline=TEAL + (245,), width=2)
    draw_trophy(d, bx1 + 28, (by1 + by2) // 2 + 1, s=1.05, col=AMBER)
    d.text((bx1 + 50, by1 + 7), at, font=fa, fill=WHITE + (255,))

    fhl = font("consolab.ttf", 20)
    h1, h2 = "ENGINEERING INTELLIGENCE. ", "BUILDING THE FUTURE."
    d.text((x0, 374), h1, font=fhl, fill=WHITE + (245,))
    hw1 = d.textbbox((0, 0), h1, font=fhl)[2]
    d.text((x0 + hw1, 374), h2, font=fhl, fill=TEAL + (255,))

    d.text((x0, 418), "GITHUB.COM/RAHULGUNA06   //   CINEMATIC DEVELOPER PORTFOLIO & ARCADE", font=font("CascadiaMono.ttf", 13), fill=GREY + (215,))

    canvas = Image.alpha_composite(canvas, txt)
    canvas.convert("RGB").save(OUT_BANNER, "PNG", optimize=True)
    im = Image.open(OUT_BANNER)
    print(f"[V4 BANNER] {OUT_BANNER} ({im.size[0]}x{im.size[1]})")

if __name__ == "__main__":
    build()
