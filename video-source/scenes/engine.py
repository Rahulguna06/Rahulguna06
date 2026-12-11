import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = r"c:\Users\rahul\OneDrive\Pictures\Documents\Github_Profile"
ASSETS_DIR = os.path.join(ROOT, "assets")
VIDEO_ASSETS_DIR = os.path.join(ROOT, "video-source", "assets")
FONTS_DIR = r"C:\Windows\Fonts"

# V4 CINEMATIC PALETTE (Black, Deep Navy, Electric Cyan, Neon Blue, Neon Teal, Purple, White)
BLACK = (4, 6, 12)
NAVY = (8, 15, 32)
PANEL = (10, 19, 38)
CYAN = (0, 240, 255)
BLUE = (0, 148, 255)
TEAL = (0, 238, 198)
PURPLE = (155, 77, 235)
AMBER = (255, 196, 20)
CRIMSON = (255, 58, 108)
WHITE = (255, 255, 255)
GREY = (176, 192, 212)
MUTED = (118, 136, 162)

_FONT_CACHE = {}

def get_font(name, size):
    key = (name, size)
    if key not in _FONT_CACHE:
        p = os.path.join(FONTS_DIR, name)
        _FONT_CACHE[key] = ImageFont.truetype(p, max(8, int(size))) if os.path.exists(p) else ImageFont.load_default()
    return _FONT_CACHE[key]

def f_display(s): return get_font("bahnschrift.ttf", s)
def f_bold(s):    return get_font("segoeuib.ttf", s)
def f_reg(s):     return get_font("segoeui.ttf", s)
def f_mono(s):    return get_font("CascadiaMono.ttf", s)
def f_mono_b(s):  return get_font("consolab.ttf", s)

def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return 3 * t * t - 2 * t * t * t

def lerp_col(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )

_BG_CACHE = {}

def get_base_canvas(W, H, accent=CYAN, accent2=TEAL, style="grid"):
    """Fast cached dark cyber-engineering canvas (RGB numpy -> PIL)."""
    key = (W, H, accent, accent2, style)
    if key in _BG_CACHE:
        return _BG_CACHE[key].copy()

    # Vectorized smooth background gradient + soft ambient lighting
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yn = yy / max(1, H - 1)
    xn = xx / max(1, W - 1)

    r = BLACK[0] + (NAVY[0] - BLACK[0]) * yn
    g = BLACK[1] + (NAVY[1] - BLACK[1]) * yn
    b = BLACK[2] + (NAVY[2] - BLACK[2]) * yn

    # Dual ambient cinematic rim glows
    d1 = np.exp(-(((xn - 0.86) ** 2) / 0.10 + ((yn - 0.16) ** 2) / 0.18)) * 0.20
    d2 = np.exp(-(((xn - 0.14) ** 2) / 0.12 + ((yn - 0.84) ** 2) / 0.20)) * 0.16
    d3 = np.exp(-(((xn - 0.50) ** 2) / 0.20 + ((yn - 0.50) ** 2) / 0.25)) * 0.08

    r = np.clip(r + accent[0] * d1 + accent2[0] * d2 + PURPLE[0] * d3, 0, 255)
    g = np.clip(g + accent[1] * d1 + accent2[1] * d2 + PURPLE[1] * d3, 0, 255)
    b = np.clip(b + accent[2] * d1 + accent2[2] * d2 + PURPLE[2] * d3, 0, 255)

    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").convert("RGBA")

    # Subtle crisp digital grid + chamfered outer border
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    step = max(28, int(W / 28))
    for x in range(0, W, step):
        od.line([(x, 0), (x, H)], fill=BLUE + (18,), width=1)
    for y in range(0, H, step):
        od.line([(0, y), (W, y)], fill=BLUE + (18,), width=1)

    # Outer chamfered cinematic frame
    m = max(8, int(W * 0.011))
    cut = max(12, int(W * 0.018))
    pts = [
        (m + cut, m), (W - m - cut, m), (W - m, m + cut), (W - m, H - m - cut),
        (W - m - cut, H - m), (m + cut, H - m), (m, H - m - cut), (m, m + cut),
    ]
    od.line(pts + [pts[0]], fill=accent + (100,), width=max(1, int(W / 640)))
    # Top-left & bottom-right glowing accents
    al = int(W * 0.14)
    od.line([(m + cut, m), (m + cut + al, m)], fill=accent2 + (225,), width=max(2, int(W / 420)))
    od.line([(W - m - cut - al, H - m), (W - m - cut, H - m)], fill=PURPLE + (225,), width=max(2, int(W / 420)))

    img = Image.alpha_composite(img, ov)
    _BG_CACHE[key] = img
    return img.copy()

def draw_chamfer(draw, box, cut=10, fill=(9, 17, 34, 220), outline=CYAN, o_alpha=170, width=2):
    x1, y1, x2, y2 = [int(v) for v in box]
    cut = min(cut, (x2 - x1) // 4, (y2 - y1) // 4)
    pts = [
        (x1 + cut, y1), (x2 - cut, y1), (x2, y1 + cut), (x2, y2 - cut),
        (x2 - cut, y2), (x1 + cut, y2), (x1, y2 - cut), (x1, y1 + cut),
    ]
    if fill is not None:
        draw.polygon(pts, fill=fill)
    if outline is not None:
        draw.line(pts + [pts[0]], fill=outline + (o_alpha,), width=width)

def draw_pill(draw, x, y, text, font_obj, border=CYAN, fg=CYAN, bg=(6, 15, 30, 230), pad_x=12, pad_y=5):
    bb = draw.textbbox((0, 0), text, font=font_obj)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    rect = (int(x), int(y), int(x + tw + pad_x * 2), int(y + th + pad_y * 2))
    draw.rounded_rectangle(rect, radius=6, fill=bg, outline=border + (205,), width=1)
    draw.text((int(x + pad_x), int(y + pad_y - 1)), text, font=font_obj, fill=fg + (255,))
    return rect[2]

def draw_trophy(draw, cx, cy, s=1.0, col=AMBER, alpha=255):
    cup = [(cx - 9*s, cy - 9*s), (cx + 9*s, cy - 9*s), (cx + 6*s, cy + 2*s), (cx - 6*s, cy + 2*s)]
    draw.polygon(cup, fill=col + (alpha,))
    draw.arc((cx - 14*s, cy - 8*s, cx - 6*s, cy), 90, 270, fill=col + (alpha,), width=max(2, int(2*s)))
    draw.arc((cx + 6*s, cy - 8*s, cx + 14*s, cy), 270, 90, fill=col + (alpha,), width=max(2, int(2*s)))
    draw.rectangle((cx - 2*s, cy + 2*s, cx + 2*s, cy + 7*s), fill=col + (alpha,))
    draw.rounded_rectangle((cx - 7*s, cy + 7*s, cx + 7*s, cy + 10*s), radius=2, fill=col + (alpha,))

def draw_scanbeam(img, t, color=CYAN, alpha=45):
    """Fast cropped-band horizontal cinematic HUD scan line."""
    W, H = img.size
    y = int((t % 1.0) * H)
    band = max(14, int(H * 0.06))
    y0 = max(0, y - band)
    y1 = min(H, y + 4)
    if y1 <= y0:
        return img
    strip = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    for yy in range(y0, min(H, y + 2)):
        a = int(alpha * max(0.0, 1.0 - abs(yy - y) / band))
        d.line([(0, yy - y0), (W, yy - y0)], fill=color + (a,), width=1)
    d.line([(0, y - y0), (W, y - y0)], fill=color + (min(220, alpha * 3),), width=max(1, int(H / 320)))
    img.alpha_composite(strip, dest=(0, y0))
    return img

def draw_particles(draw, W, H, t, count=24, seed=42, color=CYAN):
    """Deterministic floating luminous digital particles."""
    for i in range(count):
        # Deterministic pseudo-random per particle
        px_base = ((i * 197 + seed * 53) % 1000) / 1000.0
        py_base = ((i * 313 + seed * 97) % 1000) / 1000.0
        spd = 0.15 + ((i * 71) % 100) / 220.0
        x = int((px_base + 0.04 * math.sin(t * 2 * math.pi + i)) * W) % W
        y = int(((py_base - t * spd) % 1.0) * H)
        r = max(1, int((W / 640.0) * (1.2 + (i % 3) * 0.6)))
        col = color if i % 3 != 2 else (TEAL if i % 2 == 0 else PURPLE)
        a = int(90 + 130 * (0.5 + 0.5 * math.sin(t * 4 * math.pi + i * 1.3)))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))

def draw_text_glow(img, xy, text, font_obj, fill=WHITE, glow_col=CYAN, blur=6):
    """Fast localized-ROI text glow (20x faster at 1920x1080)."""
    x, y = int(xy[0]), int(xy[1])
    d_tmp = ImageDraw.Draw(img)
    bb = d_tmp.textbbox((0, 0), text, font=font_obj)
    pad = int(blur * 3) + 8
    tw = (bb[2] - bb[0]) + pad * 2
    th = (bb[3] - bb[1]) + pad * 2
    patch = Image.new("RGBA", (max(4, tw), max(4, th)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patch)
    ox, oy = pad - bb[0], pad - bb[1]
    pd.text((ox, oy), text, font=font_obj, fill=glow_col + (165,))
    patch = patch.filter(ImageFilter.GaussianBlur(blur))
    ImageDraw.Draw(patch).text((ox, oy), text, font=font_obj, fill=fill + (255,))
    img.alpha_composite(patch, dest=(x + bb[0] - pad, y + bb[1] - pad))
    return img

def draw_scene_header(draw, W, H, scene_tag, right_tag, title, accent=CYAN, rcol=TEAL):
    s = W / 960.0
    px = int(34 * s)
    py = int(22 * s)
    draw_pill(draw, px, py, scene_tag, f_mono_b(int(12 * s)), border=accent, fg=accent, pad_x=int(10 * s), pad_y=int(4 * s))
    rf = f_mono_b(int(11 * s))
    rw = draw.textbbox((0, 0), right_tag, font=rf)[2] + int(20 * s)
    draw_pill(draw, W - px - rw, py, right_tag, rf, border=rcol, fg=rcol, pad_x=int(10 * s), pad_y=int(4 * s))
    draw.text((px, int(56 * s)), title, font=f_display(int(30 * s)), fill=WHITE + (255,))
    # Gradient separator line
    ly = int(95 * s)
    steps = 40
    x1, x2 = px, W - px
    for i in range(steps):
        f0 = i / steps
        f1 = (i + 1) / steps
        col = lerp_col(accent, PURPLE, f0)
        a = int(210 * (1 - 0.55 * f0))
        draw.line([(int(x1 + (x2 - x1) * f0), ly), (int(x1 + (x2 - x1) * f1), ly)], fill=col + (a,), width=max(1, int(2 * s)))
