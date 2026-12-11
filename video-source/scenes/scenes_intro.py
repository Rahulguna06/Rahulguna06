import math
import os
from PIL import Image, ImageDraw
from .engine import (
    BLACK, NAVY, CYAN, BLUE, TEAL, PURPLE, AMBER, WHITE, GREY, MUTED,
    f_display, f_bold, f_reg, f_mono, f_mono_b,
    ease_out_cubic, lerp_col, get_base_canvas, draw_chamfer, draw_pill,
    draw_trophy, draw_scanbeam, draw_particles, draw_text_glow, draw_scene_header,
)

# ==============================================================================
# SCENE 01 — SYSTEM BOOT (intro-animation.gif)
# ==============================================================================
def render_scene_01_boot(W, H, t):
    img = get_base_canvas(W, H, CYAN, TEAL)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    s = W / 960.0

    draw_particles(d, W, H, t, count=22, seed=11, color=CYAN)

    # Left terminal boot console
    box_l = (int(34 * s), int(34 * s), int(580 * s), H - int(34 * s))
    draw_chamfer(d, box_l, cut=int(14 * s), fill=(5, 10, 22, 230), outline=CYAN, o_alpha=185, width=max(1, int(2 * s)))
    # Terminal header bar
    d.text((int(54 * s), int(48 * s)), "SCENE 01 // SYSTEM BOOT SEQUENCE", font=f_mono_b(int(13 * s)), fill=TEAL + (250,))
    d.line([(int(54 * s), int(72 * s)), (int(560 * s), int(72 * s))], fill=CYAN + (90,), width=1)

    lines = [
        (0.04, "> INITIALIZING DEVELOPER PROFILE...", CYAN),
        (0.22, "> ACCESSING DEVELOPER DATABASE...", GREY),
        (0.42, "> VERIFYING ENGINEERING MODULES [OK]", TEAL),
        (0.58, "> IDENTITY VERIFIED: RAHUL G", WHITE),
        (0.74, "> SYSTEM STATUS: ONLINE", TEAL),
    ]
    y_cursor = int(92 * s)
    for start_t, text, col in lines:
        if t >= start_t:
            frac = min(1.0, (t - start_t) / 0.14)
            n = max(1, int(len(text) * frac))
            shown = text[:n]
            if frac < 1.0 or (text.endswith("ONLINE") and int(t * 10) % 2 == 0):
                shown += "_"
            is_hi = "RAHUL G" in text or "ONLINE" in text
            fnt = f_mono_b(int((17 if is_hi else 14.5) * s))
            d.text((int(54 * s), y_cursor), shown, font=fnt, fill=col + (255,))
        y_cursor += int(34 * s)

    # Animated loading progress bar at bottom of terminal
    bar_x1, bar_x2 = int(54 * s), int(554 * s)
    bar_y = H - int(76 * s)
    bar_h = int(16 * s)
    prog = ease_out_cubic(min(1.0, t / 0.85))
    d.rounded_rectangle((bar_x1, bar_y, bar_x2, bar_y + bar_h), radius=4, fill=(14, 24, 46, 240), outline=BLUE + (140,), width=1)
    fill_w = max(int(8 * s), int((bar_x2 - bar_x1 - 4) * prog))
    d.rounded_rectangle((bar_x1 + 2, bar_y + 2, bar_x1 + 2 + fill_w, bar_y + bar_h - 2), radius=3, fill=TEAL + (240,))
    d.text((bar_x1, bar_y - int(20 * s)), f"CORE BOOT PROGRESS :: {int(prog * 100):03d}%", font=f_mono(int(12 * s)), fill=CYAN + (235,))

    # Right side: Scanning JARVIS Radar + Glowing Circuit Pulses
    rcx, rcy = int(760 * s), H // 2
    rad = int(min(130 * s, H * 0.36))
    for mult, alp in [(1.0, 150), (0.72, 110), (0.44, 90)]:
        r = int(rad * mult)
        d.ellipse((rcx - r, rcy - r, rcx + r, rcy + r), outline=CYAN + (alp,), width=max(1, int(1.8 * s)))
    # Crosshairs
    d.line([(rcx - rad - int(14 * s), rcy), (rcx + rad + int(14 * s), rcy)], fill=BLUE + (85,), width=1)
    d.line([(rcx, rcy - rad - int(14 * s)), (rcx, rcy + rad + int(14 * s))], fill=BLUE + (85,), width=1)

    # Rotating radar sweep wedge + trailing glow arcs
    ang_deg = (t * 360.0) % 360.0
    for trail in range(0, 48, 4):
        a_trail = math.radians(ang_deg - trail)
        al = int(170 * (1.0 - trail / 48.0))
        ex = rcx + int(rad * math.cos(a_trail))
        ey = rcy + int(rad * math.sin(a_trail))
        d.line([(rcx, rcy), (ex, ey)], fill=TEAL + (al,), width=max(1, int(2 * s)))
    # Rotating dashed outer orbital arcs
    d.arc((rcx - rad - int(10 * s), rcy - rad - int(10 * s), rcx + rad + int(10 * s), rcy + rad + int(10 * s)),
          start=int(ang_deg), end=int(ang_deg + 75), fill=PURPLE + (220,), width=max(2, int(3 * s)))
    d.arc((rcx - rad - int(10 * s), rcy - rad - int(10 * s), rcx + rad + int(10 * s), rcy + rad + int(10 * s)),
          start=int(ang_deg + 180), end=int(ang_deg + 255), fill=CYAN + (220,), width=max(2, int(3 * s)))

    # Radar blips
    for bx_o, by_o, col in [(-0.45, -0.35, TEAL), (0.5, -0.25, CYAN), (0.25, 0.55, PURPLE)]:
        bx, by = rcx + int(rad * bx_o), rcy + int(rad * by_o)
        pulse = 0.5 + 0.5 * math.sin(t * 6 * math.pi + bx_o * 5)
        br = max(2, int((3 + 2.5 * pulse) * s))
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=col + (240,))

    # Traveling circuit pulse connecting terminal -> radar
    cy_bus = rcy
    d.line([(box_l[2], cy_bus), (rcx - rad, cy_bus)], fill=BLUE + (110,), width=max(1, int(2 * s)))
    px_sig = int(box_l[2] + ((rcx - rad) - box_l[2]) * ((t * 2.0) % 1.0))
    d.ellipse((px_sig - int(5 * s), cy_bus - int(5 * s), px_sig + int(5 * s), cy_bus + int(5 * s)), fill=TEAL + (255,))

    lbl = "RADAR // LOCKED" if t > 0.58 else "RADAR // SCANNING"
    lw = d.textbbox((0, 0), lbl, font=f_mono_b(int(12 * s)))[2]
    d.text((rcx - lw // 2, rcy + rad + int(16 * s)), lbl, font=f_mono_b(int(12 * s)), fill=(TEAL if t > 0.58 else CYAN) + (240,))

    img = Image.alpha_composite(img, ov)
    img = draw_scanbeam(img, t * 1.0, CYAN, alpha=34)
    return img.convert("RGB")

# ==============================================================================
# SCENE 02 — DEVELOPER IDENTITY REVEAL (identity-reveal.gif)
# ==============================================================================
def render_scene_02_identity(W, H, t):
    img = get_base_canvas(W, H, CYAN, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    s = W / 960.0

    draw_particles(d, W, H, t, count=30, seed=22, color=CYAN)

    # Background holographic rotating orbital rings centered behind right/center
    cx, cy = int(W * 0.76), H // 2
    for r_base, spd, col, w_arc in [(125, 1.0, CYAN, 3), (95, -1.4, TEAL, 2), (66, 1.8, PURPLE, 2)]:
        r = int(min(r_base * s, H * 0.42 * (r_base / 125.0)))
        a0 = int((t * 360 * spd) % 360)
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 115, fill=col + (185,), width=max(1, int(w_arc * s)))
        d.arc((cx - r, cy - r, cx + r, cy + r), a0 + 180, a0 + 270, fill=col + (125,), width=max(1, int(w_arc * s)))
    # Pulsing neural core dot
    pr = int((14 + 5 * math.sin(t * 4 * math.pi)) * s)
    d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=CYAN + (65,), outline=TEAL + (230,), width=max(1, int(2 * s)))

    # Animated left reveal typography
    x0 = int(52 * s)
    slide = int((1.0 - ease_out_cubic(min(1.0, t / 0.28))) * 34 * s)

    draw_pill(d, x0, int(36 * s), "SCENE 02 // THE DEVELOPER EXPERIENCE", f_mono_b(int(12 * s)), border=TEAL, fg=TEAL, pad_x=int(12 * s), pad_y=int(5 * s))

    # Role subtitle
    role = "AI-ASSISTED DEVELOPER  |  SOFTWARE • AI • EMBEDDED • IoT"
    d.text((x0, int(172 * s)), role, font=f_mono_b(int(15 * s)), fill=CYAN + (250,))

    # Animated energy divider expanding smoothly
    bar_w = int(490 * s * ease_out_cubic(min(1.0, t / 0.40)))
    bar_y = int(154 * s)
    for i in range(0, max(1, bar_w), max(2, int(4 * s))):
        f0 = i / max(1, bar_w)
        col = lerp_col(CYAN, PURPLE, f0)
        d.line([(x0 + i, bar_y), (x0 + i + int(4 * s), bar_y)], fill=col + (240,), width=max(2, int(3 * s)))

    # Achievement badge reveal
    ach_alpha = int(255 * ease_out_cubic(min(1.0, max(0.0, (t - 0.18) / 0.25))))
    if ach_alpha > 10:
        bx1, by1, bx2, by2 = int(x0), int(210 * s), int(x0 + 380 * s), int(256 * s)
        draw_chamfer(d, (bx1, by1, bx2, by2), cut=int(8 * s), fill=(8, 28, 38, int(ach_alpha * 0.9)), outline=TEAL, o_alpha=ach_alpha, width=max(1, int(2 * s)))
        draw_trophy(d, bx1 + int(24 * s), (by1 + by2) // 2, s=0.95 * s, col=AMBER, alpha=ach_alpha)
        d.text((bx1 + int(44 * s), by1 + int(11 * s)), "5× NATIONAL HACKATHON FINALIST", font=f_bold(int(18 * s)), fill=WHITE + (ach_alpha,))

    # Cinematic headline with animated shine pulse
    hl_y = H - int(66 * s)
    d.text((x0, hl_y), "ENGINEERING INTELLIGENCE. ", font=f_mono_b(int(16 * s)), fill=WHITE + (245,))
    hw = d.textbbox((0, 0), "ENGINEERING INTELLIGENCE. ", font=f_mono_b(int(16 * s)))[2]
    glow_shift = 0.65 + 0.35 * math.sin(t * 4 * math.pi)
    d.text((x0 + hw, hl_y), "BUILDING THE FUTURE.", font=f_mono_b(int(16 * s)), fill=lerp_col(CYAN, TEAL, glow_shift) + (255,))

    img = Image.alpha_composite(img, ov)
    img = draw_text_glow(img, (x0 - slide, int(74 * s)), "RAHUL G", f_display(int(72 * s)), fill=WHITE, glow_col=CYAN, blur=max(3, int(7 * s)))
    img = draw_scanbeam(img, (t + 0.3) % 1.0, TEAL, alpha=26)
    return img.convert("RGB")

# ==============================================================================
# SCENE 03 — ABOUT ME (about-animation.gif)
# ==============================================================================
def render_scene_03_about(W, H, t):
    img = get_base_canvas(W, H, BLUE, CYAN)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    s = W / 960.0

    draw_particles(d, W, H, t, count=18, seed=33, color=BLUE)
    draw_scene_header(d, W, H, "SCENE 03 // DIGITAL IDENTITY", "LIVE ARCHITECTURE FEED", "ABOUT RAHUL G — ENGINEERING PROFILE", CYAN, TEAL)

    # Left animated terminal panel
    p1 = (int(34 * s), int(112 * s), int(560 * s), H - int(28 * s))
    draw_chamfer(d, p1, cut=int(12 * s), fill=(6, 12, 26, 232), outline=CYAN, o_alpha=175, width=max(1, int(2 * s)))
    d.text((int(52 * s), int(126 * s)), "PROFILE.JSON  //  ACTIVE CAPABILITIES", font=f_mono_b(int(12 * s)), fill=TEAL + (245,))

    code_lines = [
        ("identity  :", '"Rahul G — AI-Assisted Developer"', WHITE),
        ("focus     :", '["Java", "Full-Stack", "AI Apps", "Software Eng"]', CYAN),
        ("hardware  :", '["Embedded Systems", "IoT", "PCB & Circuits"]', TEAL),
        ("workflow  :", '"Ideas -> Prototypes -> Working Systems"', WHITE),
        ("record    :", '"5× National Hackathon Finalist"', AMBER),
        ("status    :", '"Building Real-World Intelligent Solutions"', TEAL),
    ]
    cy = int(154 * s)
    active_row = int(t * len(code_lines) * 1.5) % len(code_lines)
    for idx, (k, v, col) in enumerate(code_lines):
        if idx == active_row:
            d.rounded_rectangle((int(46 * s), cy - int(3 * s), int(546 * s), cy + int(22 * s)), radius=4, fill=CYAN + (28,))
        d.text((int(54 * s), cy), k, font=f_mono_b(int(13 * s)), fill=PURPLE + (245,))
        d.text((int(148 * s), cy), v, font=f_mono(int(13 * s)), fill=col + (245,))
        cy += int(28 * s)

    # Right animated AI neural network + orbiting tech nodes
    p2 = (int(582 * s), int(112 * s), W - int(34 * s), H - int(28 * s))
    draw_chamfer(d, p2, cut=int(12 * s), fill=(6, 12, 26, 232), outline=PURPLE, o_alpha=175, width=max(1, int(2 * s)))
    d.text((int(600 * s), int(126 * s)), "AI + HARDWARE NEURAL GRAPH", font=f_mono_b(int(12 * s)), fill=PURPLE + (255,))

    # 3-layer animated neural network inside right box
    rx1, ry1, rx2, ry2 = p2
    layers = [
        [(0.18, 0.36, "SW"), (0.18, 0.62, "AI"), (0.18, 0.84, "IOT")],
        [(0.50, 0.30, "C++"), (0.50, 0.56, "JAVA"), (0.50, 0.82, "MCU")],
        [(0.82, 0.44, "SYS"), (0.82, 0.72, "PCB")],
    ]
    pts_layers = []
    for lyr in layers:
        pts_layers.append([(int(rx1 + (rx2 - rx1) * fx), int(ry1 + (ry2 - ry1) * fy), lbl) for fx, fy, lbl in lyr])

    # Connections + moving glowing packets
    for li in range(len(pts_layers) - 1):
        for i, (x1, y1, _) in enumerate(pts_layers[li]):
            for j, (x2, y2, _) in enumerate(pts_layers[li + 1]):
                d.line([(x1, y1), (x2, y2)], fill=BLUE + (85,), width=1)
                phase = (t * 2.0 + (i * 0.23 + j * 0.37 + li * 0.4)) % 1.0
                px = int(x1 + (x2 - x1) * phase)
                py = int(y1 + (y2 - y1) * phase)
                d.ellipse((px - int(3 * s), py - int(3 * s), px + int(3 * s), py + int(3 * s)), fill=TEAL + (235,))

    for li, lyr in enumerate(pts_layers):
        col = [CYAN, TEAL, PURPLE][li]
        for nx, ny, lbl in lyr:
            nr = int(16 * s)
            d.ellipse((nx - nr, ny - nr, nx + nr, ny + nr), fill=(10, 20, 40, 250), outline=col + (240,), width=max(1, int(2 * s)))
            lb = d.textbbox((0, 0), lbl, font=f_mono_b(int(10 * s)))
            d.text((nx - (lb[2] - lb[0]) // 2, ny - (lb[3] - lb[1]) // 2 - 1), lbl, font=f_mono_b(int(10 * s)), fill=WHITE + (255,))

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 04 — ACHIEVEMENT REVEAL (achievement-animation.gif)
# ==============================================================================
def render_scene_04_achievement(W, H, t):
    img = get_base_canvas(W, H, TEAL, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    s = W / 960.0

    draw_particles(d, W, H, t, count=36, seed=44, color=AMBER)

    # Center holographic stage
    cx = W // 2
    stage = (int(90 * s), int(26 * s), W - int(90 * s), H - int(26 * s))
    draw_chamfer(d, stage, cut=int(18 * s), fill=(7, 13, 27, 232), outline=TEAL, o_alpha=200, width=max(2, int(2 * s)))

    # Symmetrical pulsing light arcs on left & right of stage
    for side in (-1, 1):
        ax = cx + side * int(400 * s)
        for r_b, col in [(90, CYAN), (64, TEAL), (40, PURPLE)]:
            r = int(r_b * s)
            rot = int((t * 180 * side) % 360)
            d.arc((ax - r, H // 2 - r, ax + r, H // 2 + r), rot, rot + 140, fill=col + (180,), width=max(1, int(2.5 * s)))

    k = "SCENE 04 // ACHIEVEMENT COMMAND REVEAL"
    kw = d.textbbox((0, 0), k, font=f_mono_b(int(12 * s)))[2]
    d.text((cx - kw // 2, int(42 * s)), k, font=f_mono_b(int(12 * s)), fill=CYAN + (245,))

    # Animated Trophy Reveal with radiant pulse ring
    ty = int(102 * s)
    ring_r = int((28 + 12 * (t % 0.5) * 2) * s)
    ring_a = int(190 * (1.0 - (t % 0.5) * 2))
    d.ellipse((cx - ring_r, ty - ring_r, cx + ring_r, ty + ring_r), outline=AMBER + (ring_a,), width=max(1, int(2 * s)))
    t_scale = (1.6 + 0.12 * math.sin(t * 4 * math.pi)) * s
    draw_trophy(d, cx, ty, s=t_scale, col=AMBER)

    # Verified animated counter 1 -> 5 (locks at verified 5×)
    count_val = min(5, 1 + int(t * 9.0))
    hero = f"{count_val}× NATIONAL HACKATHON FINALIST"
    hf = f_display(int(36 * s))
    hw = d.textbbox((0, 0), hero, font=hf)[2]

    # Two verified distinction cards below
    c1 = (int(124 * s), int(214 * s), cx - int(12 * s), H - int(50 * s))
    c2 = (cx + int(12 * s), int(214 * s), W - int(124 * s), H - int(50 * s))
    draw_chamfer(d, c1, cut=int(10 * s), fill=(9, 20, 38, 240), outline=TEAL, o_alpha=195, width=max(1, int(2 * s)))
    draw_chamfer(d, c2, cut=int(10 * s), fill=(9, 20, 38, 240), outline=CYAN, o_alpha=195, width=max(1, int(2 * s)))

    d.text((c1[0] + int(16 * s), c1[1] + int(12 * s)), "VERIFIED DISTINCTION", font=f_mono_b(int(11 * s)), fill=TEAL + (255,))
    d.text((c1[0] + int(16 * s), c1[1] + int(32 * s)), "5× National Finalist", font=f_bold(int(18 * s)), fill=WHITE + (255,))
    d.text((c1[0] + int(16 * s), c1[1] + int(58 * s)), "End-to-End Software, AI & Hardware Prototypes", font=f_reg(int(12 * s)), fill=GREY + (240,))

    d.text((c2[0] + int(16 * s), c2[1] + int(12 * s)), "VERIFIED REPOSITORY", font=f_mono_b(int(11 * s)), fill=CYAN + (255,))
    d.text((c2[0] + int(16 * s), c2[1] + int(32 * s)), "ROSATOM REPEAT.VISION", font=f_bold(int(18 * s)), fill=WHITE + (255,))
    d.text((c2[0] + int(16 * s), c2[1] + int(58 * s)), "Team TESSERACT • 220 kV ZDOP Digital Twin", font=f_reg(int(12 * s)), fill=GREY + (240,))

    img = Image.alpha_composite(img, ov)
    img = draw_text_glow(img, (cx - hw // 2, int(146 * s)), hero, hf, fill=WHITE, glow_col=TEAL, blur=max(3, int(6 * s)))
    return img.convert("RGB")
