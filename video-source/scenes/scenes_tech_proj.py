import math
from PIL import Image, ImageDraw
from .engine import (
    BLACK, NAVY, CYAN, BLUE, TEAL, PURPLE, AMBER, CRIMSON, WHITE, GREY, MUTED,
    f_display, f_bold, f_reg, f_mono, f_mono_b,
    lerp_col, get_base_canvas, draw_chamfer, draw_pill,
    draw_scanbeam, draw_particles, draw_scene_header,
)

# ==============================================================================
# SCENE 05 — TECHNOLOGY UNIVERSE (technology-animation.gif)
# ==============================================================================
def render_scene_05_technology(W, H, t):
    img = get_base_canvas(W, H, CYAN, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    s = W / 960.0

    draw_particles(d, W, H, t, count=26, seed=55, color=CYAN)
    draw_scene_header(d, W, H, "SCENE 05 // TECHNOLOGY UNIVERSE", "USED VS LEARNING SEPARATED", "ACTIVE ENGINEERING STACK & NEURAL CONSTELLATION", CYAN, PURPLE)

    # 4 Connected Tech Cluster Cards with glowing animated data pulses between them
    clusters = [
        ("LANGUAGES & WEB", ["Java", "C / C++", "Python", "JavaScript", "React", "Node.js", "MySQL"], CYAN, 34, 114, 466, 232),
        ("EMBEDDED & PCB", ["ESP32 / S3", "Arduino", "ARM", "KiCad", "PCB & Sensors"], TEAL, 494, 114, 926, 232),
        ("AI & DEV WORKFLOW", ["Machine Learning", "Computer Vision", "AI-Assisted Dev", "Git / GitHub", "Antigravity"], BLUE, 34, 248, 466, 356),
        ("CURRENTLY LEARNING", ["Spring Boot", "STM32", "FreeRTOS", "Edge AI Optimization"], PURPLE, 494, 248, 926, 356),
    ]

    # Glowing circuit bus linking center hub
    hx, hy = W // 2, int(238 * s)
    d.line([(int(466 * s), int(172 * s)), (int(494 * s), int(172 * s))], fill=CYAN + (180,), width=max(2, int(2 * s)))
    d.line([(int(466 * s), int(302 * s)), (int(494 * s), int(302 * s))], fill=PURPLE + (180,), width=max(2, int(2 * s)))
    d.line([(int(250 * s), int(232 * s)), (int(250 * s), int(248 * s))], fill=BLUE + (180,), width=max(2, int(2 * s)))
    d.line([(int(710 * s), int(232 * s)), (int(710 * s), int(248 * s))], fill=TEAL + (180,), width=max(2, int(2 * s)))

    # Scale cluster coords cleanly to any aspect ratio (works for both 960x380 GIF and 1920x1080 video!)
    sx = W / 960.0
    sy = H / 380.0
    for c_idx, (title, items, col, x1, y1, x2, y2) in enumerate(clusters):
        bx1, by1, bx2, by2 = int(x1 * sx), int(y1 * sy), int(x2 * sx), int(y2 * sy)
        pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi + c_idx * 1.4)
        o_a = int(155 + 85 * pulse)
        draw_chamfer(d, (bx1, by1, bx2, by2), cut=int(10 * s), fill=(7, 14, 28, 232), outline=col, o_alpha=o_a, width=max(1, int(2 * s)))
        d.text((bx1 + int(16 * s), by1 + int(10 * s)), title, font=f_mono_b(int(12 * s)), fill=col + (255,))
        px = bx1 + int(16 * s)
        py = by1 + int(34 * s)
        for i_idx, item in enumerate(items):
            hi = ((int(t * 10) + c_idx * 3) % len(items)) == i_idx
            fg = WHITE if hi else GREY
            bd = col if hi else BLUE
            bg = (14, 34, 58, 245) if hi else (8, 17, 34, 225)
            f_p = f_mono_b(int(11.5 * s))
            tw = d.textbbox((0, 0), item, font=f_p)[2] + int(20 * s)
            if px + tw > bx2 - int(12 * s):
                px = bx1 + int(16 * s)
                py += int(28 * s)
            px = draw_pill(d, px, py, item, f_p, border=bd, fg=fg, bg=bg, pad_x=int(9 * s), pad_y=int(4 * s)) + int(8 * s)

    # Central pulsing router node
    pr = int((12 + 4 * math.sin(t * 4 * math.pi)) * s)
    d.ellipse((hx - pr, hy - pr, hx + pr, hy + pr), fill=(6, 16, 32, 250), outline=CYAN + (255,), width=max(2, int(2 * s)))
    d.ellipse((hx - int(4 * s), hy - int(4 * s), hx + int(4 * s), hy + int(4 * s)), fill=TEAL + (255,))

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 06A — PROJECT 01: ROSATOM 220kV ZDOP (rosatom-animation.gif)
# ==============================================================================
def render_scene_06_rosatom(W, H, t):
    img = get_base_canvas(W, H, CYAN, TEAL)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_scene_header(d, W, H, "PROJECT 01 // POWER PROTECTION", "ILLUSTRATED ANIMATION • VERIFIED REPO", "ROSATOM — 220 kV ZDOP Smart Grid Digital Twin", CYAN, TEAL)

    # Left: Animated 3-Source Grid & 80 km Corridor with Fault Flash
    box_l = (int(34 * sx), int(108 * sy), int(585 * sx), int(374 * sy))
    draw_chamfer(d, box_l, cut=int(12 * s), fill=(6, 13, 28, 232), outline=CYAN, o_alpha=165)
    d.text((int(50 * sx), int(120 * sy)), "THREE-SOURCE GRID & 80 KM CORRIDOR (ANSI 67N/50N/51N)", font=f_mono_b(int(11.5 * s)), fill=CYAN + (245,))

    sources = [
        ("NUCLEAR", "825 MVA", CYAN, 50),
        ("THERMAL", "250 MVA", AMBER, 226),
        ("RENEWABLE", "250 MVA IBR", TEAL, 402),
    ]
    for name, cap, col, x0 in sources:
        draw_chamfer(d, (int(x0 * sx), int(146 * sy), int((x0 + 162) * sx), int(206 * sy)), cut=int(6 * s), fill=(8, 18, 36, 240), outline=col, o_alpha=195)
        d.text((int((x0 + 12) * sx), int(154 * sy)), name, font=f_mono_b(int(12 * s)), fill=col + (255,))
        d.text((int((x0 + 12) * sx), int(174 * sy)), cap, font=f_bold(int(15 * s)), fill=WHITE + (255,))

    # Live Fault Window (triggers mid-loop t in [0.40, 0.78])
    fault_active = 0.40 <= t <= 0.78
    flash = fault_active and (int(t * 20) % 2 == 0)

    # 4-section transmission corridor bar with animated energy flow dots
    segs = [
        (50, 114, PURPLE, "4km"),
        (120, 290, BLUE, "36km Adj 1"),
        (296, 488, CRIMSON if flash else CYAN, "36km PROTECTED"),
        (494, 566, BLUE, "4km"),
    ]
    cy_bar = int(244 * sy)
    for x1, x2, col, lbl in segs:
        draw_chamfer(d, (int(x1 * sx), cy_bar - int(18 * sy), int(x2 * sx), cy_bar + int(18 * sy)), cut=int(4 * s), fill=col + (65,), outline=col, o_alpha=240)
        d.text((int((x1 + 8) * sx), cy_bar - int(8 * sy)), lbl, font=f_mono_b(int(11 * s)), fill=WHITE + (255,))

    # Traveling current flow packets along corridor
    for k in range(5):
        px = int((50 + ((t * 480 + k * 105) % 516)) * sx)
        d.ellipse((px - int(4 * s), cy_bar - int(4 * s), px + int(4 * s), cy_bar + int(4 * s)), fill=(CRIMSON if fault_active else TEAL) + (255,))

    # 4-Stage Protection Trip Cascade
    stages = [("STG 1", "500A | 0ms", CRIMSON, 0.44), ("STG 2", "300A | 50ms", AMBER, 0.54),
              ("STG 3", "100A | 300ms", CYAN, 0.64), ("STG 4", "38A | 600ms", TEAL, 0.74)]
    sx_pos = 50
    for name, spec, col, trig_t in stages:
        tripped = fault_active and t >= trig_t
        fill_c = col + (95,) if tripped else (7, 15, 30, 240)
        draw_chamfer(d, (int(sx_pos * sx), int(288 * sy), int((sx_pos + 122) * sx), int(352 * sy)), cut=int(5 * s), fill=fill_c, outline=col, o_alpha=255 if tripped else 155)
        d.text((int((sx_pos + 10) * sx), int(298 * sy)), name + (" [TRIP]" if tripped else ""), font=f_mono_b(int(10.5 * s)), fill=WHITE if tripped else col + (255,))
        d.text((int((sx_pos + 10) * sx), int(320 * sy)), spec, font=f_mono(int(11 * s)), fill=WHITE + (240,))
        sx_pos += 130

    # Right: Live Scrolling 3I0 / 3V0 Waveform + Verified Benchmark
    box_r = (int(606 * sx), int(108 * sy), int(926 * sx), int(374 * sy))
    draw_chamfer(d, box_r, cut=int(12 * s), fill=(6, 13, 28, 232), outline=TEAL, o_alpha=165)
    d.text((int(622 * sx), int(120 * sy)), "LIVE 3I0 / 3V0 OSCILLOSCOPE", font=f_mono_b(int(11.5 * s)), fill=TEAL + (245,))

    wf_x1, wf_y1, wf_x2, wf_y2 = int(622 * sx), int(146 * sy), int(910 * sx), int(266 * sy)
    draw_chamfer(d, (wf_x1, wf_y1, wf_x2, wf_y2), cut=int(6 * s), fill=(4, 8, 18, 245), outline=BLUE, o_alpha=120)
    mid_y = (wf_y1 + wf_y2) // 2
    d.line([(wf_x1 + 8, mid_y), (wf_x2 - 8, mid_y)], fill=BLUE + (70,), width=1)
    pi, pv = [], []
    amp_mult = 1.9 if fault_active else 0.75
    for px in range(wf_x1 + 8, wf_x2 - 8, max(2, int(2 * s))):
        u = (px - wf_x1) / max(1, (wf_x2 - wf_x1))
        phase = u * 22.0 - t * 14.0
        yi = mid_y - int(22 * sy * amp_mult * math.sin(phase))
        yv = mid_y - int(18 * sy * (1.2 if fault_active else 0.7) * math.cos(phase + 0.6))
        pi.append((px, max(wf_y1 + 6, min(wf_y2 - 6, yi))))
        pv.append((px, max(wf_y1 + 6, min(wf_y2 - 6, yv))))
    d.line(pv, fill=PURPLE + (230,), width=max(1, int(2 * s)))
    d.line(pi, fill=(CRIMSON if fault_active else CYAN) + (255,), width=max(2, int(2.5 * s)))

    status_s = "INTERNAL FAULT -> RELAY TRIP" if fault_active else "NOMINAL GRID // 220 kV"
    d.text((wf_x1 + int(8 * s), wf_y1 + int(6 * s)), status_s, font=f_mono_b(int(10 * s)), fill=(CRIMSON if fault_active else TEAL) + (250,))

    # Verified 2-Source Benchmark Box
    d.text((int(622 * sx), int(282 * sy)), "VERIFIED 2-SOURCE (405 CASES)", font=f_mono_b(int(10.5 * s)), fill=CYAN + (240,))
    mx = 622
    for val, lbl, col in [("286/286", "Depend.", TEAL), ("119/119", "Security", CYAN), ("59.84ms", "Clear", PURPLE)]:
        draw_chamfer(d, (int(mx * sx), int(304 * sy), int((mx + 91) * sx), int(358 * sy)), cut=int(4 * s), fill=(8, 17, 34, 240), outline=col, o_alpha=180)
        d.text((int((mx + 8) * sx), int(312 * sy)), val, font=f_mono_b(int(13 * s)), fill=col + (255,))
        d.text((int((mx + 8) * sx), int(334 * sy)), lbl, font=f_reg(int(11 * s)), fill=GREY + (240,))
        mx += 98

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 06B — PROJECT 02: SEAGUARD EDGE AI (seaguard-animation.gif)
# ==============================================================================
def render_scene_06_seaguard(W, H, t):
    img = get_base_canvas(W, H, TEAL, CYAN)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_scene_header(d, W, H, "PROJECT 02 // EDGE AI & SOLAR IOT", "ILLUSTRATED ANIMATION • REPO PENDING", "SeaGuard — Smart Seafood Freshness Detection", TEAL, CYAN)

    # 4 Animated Pipeline Stages with Traveling Energy Packet
    nodes = [
        ("01 SOLAR", "PV Power", "Autonomous", AMBER, 38),
        ("02 SENSORS", "Gas + Env", "Chemiresistive", CYAN, 266),
        ("03 EDGE AI", "ESP32-S3", "TFLite Micro", TEAL, 494),
        ("04 CLASSIFY", "Freshness", "Real-Time HUD", PURPLE, 722),
    ]
    active_stage = int(t * 4) % 4
    for idx, (k, head, sub, col, x0) in enumerate(nodes):
        hi = idx == active_stage
        draw_chamfer(d, (int(x0 * sx), int(116 * sy), int((x0 + 200) * sx), int(222 * sy)), cut=int(10 * s),
                     fill=(12, 28, 48, 240) if hi else (7, 15, 30, 230), outline=col, o_alpha=255 if hi else 155, width=max(1, int((2.5 if hi else 1.6) * s)))
        d.text((int((x0 + 16) * sx), int(128 * sy)), k, font=f_mono_b(int(11.5 * s)), fill=col + (255,))
        d.text((int((x0 + 16) * sx), int(150 * sy)), head, font=f_bold(int(19 * s)), fill=WHITE + (255,))
        d.text((int((x0 + 16) * sx), int(184 * sy)), sub, font=f_reg(int(13 * s)), fill=GREY + (240,))
        if idx < 3:
            ax1, ax2 = int((x0 + 200) * sx), int((x0 + 228) * sx)
            ay = int(169 * sy)
            d.line([(ax1, ay), (ax2, ay)], fill=TEAL + (180,), width=max(2, int(2.5 * s)))
            dot_x = int(ax1 + (ax2 - ax1) * ((t * 3.0 + idx * 0.3) % 1.0))
            d.ellipse((dot_x - int(4 * s), ay - int(4 * s), dot_x + int(4 * s), ay + int(4 * s)), fill=CYAN + (255,))

    # Bottom Left: Animated Chemiresistive Gas Sensor Curve
    draw_chamfer(d, (int(38 * sx), int(242 * sy), int(576 * sx), int(372 * sy)), cut=int(10 * s), fill=(6, 13, 27, 235), outline=CYAN, o_alpha=160)
    d.text((int(56 * sx), int(254 * sy)), "CHEMIRESISTIVE VOC / AMINE SIGNAL SWEEP", font=f_mono_b(int(11.5 * s)), fill=CYAN + (245,))
    pts = []
    for px in range(int(56 * sx), int(556 * sx), max(2, int(3 * s))):
        u = (px - 56 * sx) / max(1, 500 * sx)
        val = 0.55 + 0.30 * math.sin(u * 9.0 - t * 6.0) * math.exp(-0.5 * (u - 0.5) ** 2)
        py = int(350 * sy - val * 62 * sy)
        pts.append((px, py))
    d.line(pts, fill=TEAL + (255,), width=max(2, int(2.5 * s)))
    d.text((int(56 * sx), int(350 * sy)), "ESP32-S3 ADC -> TFLite Micro Feature Vector -> Classification", font=f_mono(int(10.5 * s)), fill=MUTED + (235,))

    # Bottom Right: Live Freshness State Bars
    draw_chamfer(d, (int(596 * sx), int(242 * sy), int(922 * sx), int(372 * sy)), cut=int(10 * s), fill=(6, 13, 27, 235), outline=TEAL, o_alpha=160)
    d.text((int(614 * sx), int(254 * sy)), "EDGE AI FRESHNESS TELEMETRY", font=f_mono_b(int(11.5 * s)), fill=TEAL + (245,))
    wob = 0.08 * math.sin(t * 2 * math.pi)
    bars = [("FRESH", 0.85 + wob, TEAL), ("MODERATE", 0.42 - wob * 0.5, AMBER), ("SPOILED", 0.14 + wob * 0.3, CRIMSON)]
    by = int(282 * sy)
    for lbl, frac, col in bars:
        d.text((int(614 * sx), by), lbl, font=f_mono_b(int(11.5 * s)), fill=WHITE + (245,))
        bx1, bx2 = int(718 * sx), int(902 * sx)
        d.rounded_rectangle((bx1, by + int(2 * sy), bx2, by + int(15 * sy)), radius=4, fill=(16, 28, 52, 255))
        d.rounded_rectangle((bx1, by + int(2 * sy), bx1 + int((bx2 - bx1) * max(0.08, min(0.96, frac))), by + int(15 * sy)), radius=4, fill=col + (240,))
        by += int(27 * sy)

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 06C — PROJECT 03: SMART DRIP MONITORING (embedded-animation.gif)
# ==============================================================================
def render_scene_06_embedded(W, H, t):
    img = get_base_canvas(W, H, PURPLE, CYAN)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_scene_header(d, W, H, "PROJECT 03 // EMBEDDED ARM SYSTEM", "ILLUSTRATED ANIMATION • REPO PENDING", "ARM-Based Smart Drip Monitoring System", PURPLE, CYAN)

    # Left: Animated ARM MCU Core + Flowing Interrupt Signals
    draw_chamfer(d, (int(36 * sx), int(112 * sy), int(554 * sx), int(372 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=PURPLE, o_alpha=175)
    d.text((int(54 * sx), int(124 * sy)), "ARM CONTROLLER & SENSOR AUTOMATION LOOP", font=f_mono_b(int(11.5 * s)), fill=PURPLE + (255,))

    cx, cy = int(295 * sx), int(252 * sy)
    cw, ch = int(68 * sx), int(56 * sy)
    pulse = 0.5 + 0.5 * math.sin(t * 4 * math.pi)
    draw_chamfer(d, (cx - cw, cy - ch, cx + cw, cy + ch), cut=int(10 * s), fill=(10, 20, 42, 245), outline=CYAN, o_alpha=int(175 + 80 * pulse), width=max(2, int(2 * s)))
    d.text((cx - int(44 * sx), cy - int(22 * sy)), "ARM MCU", font=f_display(int(21 * s)), fill=WHITE + (255,))
    d.text((cx - int(42 * sx), cy + int(8 * sy)), "IRQ COUNTER", font=f_mono(int(11 * s)), fill=TEAL + (245,))

    # Peripherals + animated pulse packets
    periphs = [
        ("OPTICAL", "Drop Sensor", CYAN, 56, 168, "L"),
        ("LEVEL", "Fluid Guard", TEAL, 56, 272, "L"),
        ("ALERT", "Status Alarm", AMBER, 404, 168, "R"),
        ("CONTROL", "Flow Cutoff", PURPLE, 404, 272, "R"),
    ]
    for k, sub, col, px, py, side in periphs:
        draw_chamfer(d, (int(px * sx), int(py * sy), int((px + 132) * sx), int((py + 66) * sy)), cut=int(6 * s), fill=(8, 16, 34, 240), outline=col, o_alpha=190)
        d.text((int((px + 12) * sx), int((py + 10) * sy)), k, font=f_mono_b(int(11.5 * s)), fill=col + (255,))
        d.text((int((px + 12) * sx), int((py + 32) * sy)), sub, font=f_bold(int(14 * s)), fill=WHITE + (255,))
        ly = int((py + 33) * sy)
        if side == "L":
            x1, x2 = int((px + 132) * sx), cx - cw
            d.line([(x1, ly), (x2, ly)], fill=col + (165,), width=max(1, int(2 * s)))
            dx = int(x1 + (x2 - x1) * ((t * 2.5) % 1.0))
        else:
            x1, x2 = cx + cw, int(px * sx)
            d.line([(x1, ly), (x2, ly)], fill=col + (165,), width=max(1, int(2 * s)))
            dx = int(x1 + (x2 - x1) * ((t * 2.5 + 0.5) % 1.0))
        d.ellipse((dx - int(4 * s), ly - int(4 * s), dx + int(4 * s), ly + int(4 * s)), fill=WHITE + (255,))

    # Right: Live Scrolling Optical Drop Interrupt Pulse Train
    draw_chamfer(d, (int(576 * sx), int(112 * sy), int(924 * sx), int(372 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=CYAN, o_alpha=175)
    d.text((int(594 * sx), int(124 * sy)), "LIVE DROP INTERRUPT WAVEFORM", font=f_mono_b(int(11.5 * s)), fill=CYAN + (245,))
    wx1, wy1, wx2, wy2 = int(594 * sx), int(154 * sy), int(906 * sx), int(260 * sy)
    draw_chamfer(d, (wx1, wy1, wx2, wy2), cut=int(6 * s), fill=(4, 8, 18, 245), outline=PURPLE, o_alpha=135)
    pts = []
    shift = int(t * 160 * sx)
    for px in range(wx1 + 8, wx2 - 8, max(1, int(2 * s))):
        phase = ((px - wx1 + shift) % int(52 * sx)) / max(1, 52 * sx)
        py = int(wy1 + 22 * sy) if 0.25 <= phase <= 0.38 else int(wy2 - 22 * sy)
        pts.append((px, py))
    d.line(pts, fill=TEAL + (255,), width=max(2, int(2.5 * s)))

    d.text((int(594 * sx), int(278 * sy)), "AUTOMATED MONITORING METRICS", font=f_mono_b(int(11 * s)), fill=PURPLE + (250,))
    d.text((int(594 * sx), int(302 * sy)), "• Interrupt-Driven Optical Drop Detection", font=f_reg(int(13 * s)), fill=WHITE + (240,))
    d.text((int(594 * sx), int(326 * sy)), "• Threshold Deviation & Depletion Alerts", font=f_reg(int(13 * s)), fill=GREY + (240,))
    d.text((int(594 * sx), int(350 * sy)), "• ARM Bare-Metal / Embedded C Firmware", font=f_reg(int(13 * s)), fill=TEAL + (240,))

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 06D — PROJECT 04: INTELLIGENT IOT GLOVE & GESTUREHOME (iot-animation.gif)
# ==============================================================================
def render_scene_06_iot(W, H, t):
    img = get_base_canvas(W, H, CYAN, TEAL)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_scene_header(d, W, H, "PROJECT 04 // AI VISION & IOT GLOVE", "ILLUSTRATED ANIMATION • VERIFIED GESTURE_HOME", "Intelligent IoT Glove & GestureHome Automation", CYAN, TEAL)

    # Left: Animated 21-Landmark Hand / Smart Glove Skeleton
    draw_chamfer(d, (int(36 * sx), int(110 * sy), int(336 * sx), int(374 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=CYAN, o_alpha=180)
    d.text((int(52 * sx), int(122 * sy)), "21-LANDMARK HAND & GLOVE", font=f_mono_b(int(11 * s)), fill=CYAN + (250,))

    # Subtle animated finger wave motion
    wave = math.sin(t * 2 * math.pi)
    base_x, base_y = 186, 336
    fingers = [
        [(186, 336), (144, 312), (114, 282), (96, 254), (82, 230 + int(8 * wave))],
        [(186, 336), (154, 272), (144, 226), (138, 192), (135, 166 - int(8 * wave))],
        [(186, 336), (182, 266), (181, 218), (180, 182), (180, 156 + int(6 * wave))],
        [(186, 336), (210, 272), (218, 226), (222, 194), (226, 170 - int(6 * wave))],
        [(186, 336), (234, 284), (250, 248), (262, 220), (272, 198 + int(8 * wave))],
    ]
    scaled = [[(int(x * sx), int(y * sy)) for x, y in ch] for ch in fingers]
    d.line([scaled[1][1], scaled[2][1], scaled[3][1], scaled[4][1]], fill=BLUE + (185,), width=max(1, int(2 * s)))
    for ch in scaled:
        d.line(ch, fill=CYAN + (240,), width=max(2, int(2.5 * s)))
        for i, (px, py) in enumerate(ch):
            r = int((4.5 if i == 4 else 3) * s)
            d.ellipse((px - r, py - r, px + r, py + r), fill=(TEAL if i == 4 else WHITE) + (255,))

    gest_names = ["OPEN_PALM -> FAN ON", "VICTORY -> LIGHT 80%", "THUMBS_UP -> AC 22°C", "POINTING -> TV CH+"]
    active_g = int(t * 4) % 4
    d.text((int(56 * sx), int(348 * sy)), gest_names[active_g], font=f_mono_b(int(11 * s)), fill=TEAL + (255,))

    # Center: Animated ML Classifier + Wireless RF Waves
    draw_chamfer(d, (int(356 * sx), int(110 * sy), int(626 * sx), int(374 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=PURPLE, o_alpha=180)
    d.text((int(374 * sx), int(122 * sy)), "ML & ANTI-ACCIDENT GATE", font=f_mono_b(int(11 * s)), fill=PURPLE + (255,))

    steps = [
        ("01 TRACKING", "MediaPipe / Flex Sensors", CYAN),
        ("02 ML ENGINE", "9 Gestures • DT / KNN", TEAL),
        ("03 HOLD GATE", "600ms Hold • 1500ms Cool", AMBER),
        ("04 IOT LINK", "Wireless Appliance Cmd", PURPLE),
    ]
    sy_p = 152
    for idx, (k, v, col) in enumerate(steps):
        hi = idx == active_g
        draw_chamfer(d, (int(374 * sx), int(sy_p * sy), int(608 * sx), int((sy_p + 46) * sy)), cut=int(5 * s),
                     fill=(12, 28, 48, 245) if hi else (8, 16, 32, 235), outline=col, o_alpha=255 if hi else 150)
        d.text((int(386 * sx), int((sy_p + 6) * sy)), k, font=f_mono_b(int(10.5 * s)), fill=col + (255,))
        d.text((int(386 * sx), int((sy_p + 23) * sy)), v, font=f_reg(int(12.5 * s)), fill=WHITE + (245,))
        sy_p += 54

    # Right: Smart Appliances Toggling Live
    draw_chamfer(d, (int(646 * sx), int(110 * sy), int(924 * sx), int(374 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=TEAL, o_alpha=180)
    d.text((int(664 * sx), int(122 * sy)), "SMART HOME APPLIANCES", font=f_mono_b(int(11 * s)), fill=TEAL + (250,))

    apps = [
        ("CEILING FAN", "RPM Active", CYAN),
        ("SMART LIGHT", "80% Cyan", AMBER),
        ("AIR COND.", "22°C Cool", TEAL),
        ("SMART TV", "CH 04 Live", PURPLE),
    ]
    ay = 152
    for idx, (nm, st, col) in enumerate(apps):
        hi = idx == active_g
        draw_chamfer(d, (int(664 * sx), int(ay * sy), int(906 * sx), int((ay + 46) * sy)), cut=int(5 * s),
                     fill=(12, 32, 48, 245) if hi else (8, 16, 32, 235), outline=col, o_alpha=255 if hi else 150)
        d.text((int(678 * sx), int((ay + 14) * sy)), nm, font=f_mono_b(int(12 * s)), fill=WHITE + (255,))
        d.text((int(812 * sx), int((ay + 14) * sy)), st, font=f_mono_b(int(11.5 * s)), fill=(TEAL if hi else col) + (255,))
        ay += 54

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 06E — PROJECT 05: SMART WASTE MANAGEMENT (waste-animation.gif)
# ==============================================================================
def render_scene_06_waste(W, H, t):
    img = get_base_canvas(W, H, TEAL, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_scene_header(d, W, H, "PROJECT 05 // SMART IOT MONITORING", "ILLUSTRATED ANIMATION • REPO PENDING", "Smart Waste Management System (ESP32)", TEAL, PURPLE)

    # 3 Animated Sensor / Compute / Telemetry Panels
    # Panel 1: DHT11 + TCS34725 Live Sensor Readings
    draw_chamfer(d, (int(36 * sx), int(112 * sy), int(326 * sx), int(372 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=CYAN, o_alpha=180)
    d.text((int(54 * sx), int(126 * sy)), "01 // MULTI-SENSOR ARRAY", font=f_mono_b(int(11.5 * s)), fill=CYAN + (250,))
    d.text((int(54 * sx), int(156 * sy)), "DHT11 THERMAL & HUMIDITY", font=f_bold(int(14 * s)), fill=WHITE + (255,))
    # Animated sensor bars
    temp_f = 0.58 + 0.12 * math.sin(t * 2 * math.pi)
    hum_f = 0.66 + 0.10 * math.cos(t * 2 * math.pi)
    for idx, (lbl, val, col) in enumerate([("TEMP", temp_f, AMBER), ("HUMID", hum_f, CYAN)]):
        yy = int((184 + idx * 30) * sy)
        d.text((int(54 * sx), yy), lbl, font=f_mono_b(int(11 * s)), fill=GREY + (240,))
        d.rounded_rectangle((int(118 * sx), yy + int(2 * sy), int(306 * sx), yy + int(14 * sy)), radius=4, fill=(16, 28, 52, 255))
        d.rounded_rectangle((int(118 * sx), yy + int(2 * sy), int((118 + 188 * val) * sx), yy + int(14 * sy)), radius=4, fill=col + (240,))

    d.text((int(54 * sx), int(258 * sy)), "TCS34725 RGB OPTICAL SCAN", font=f_bold(int(14 * s)), fill=WHITE + (255,))
    # Animated RGB channel spectrum bars
    rgb_cols = [("R", CRIMSON, 0.5 + 0.35 * math.sin(t * 2 * math.pi)),
                ("G", TEAL, 0.5 + 0.35 * math.sin(t * 2 * math.pi + 2.1)),
                ("B", BLUE, 0.5 + 0.35 * math.sin(t * 2 * math.pi + 4.2))]
    for idx, (ch, col, val) in enumerate(rgb_cols):
        yy = int((286 + idx * 24) * sy)
        d.text((int(54 * sx), yy), ch, font=f_mono_b(int(11 * s)), fill=col + (255,))
        d.rounded_rectangle((int(82 * sx), yy + int(2 * sy), int(306 * sx), yy + int(13 * sy)), radius=3, fill=(16, 28, 52, 255))
        d.rounded_rectangle((int(82 * sx), yy + int(2 * sy), int((82 + 224 * val) * sx), yy + int(13 * sy)), radius=3, fill=col + (240,))

    # Panel 2: ESP32 Processing Core with Wi-Fi Ripples
    draw_chamfer(d, (int(350 * sx), int(112 * sy), int(612 * sx), int(372 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=TEAL, o_alpha=180)
    d.text((int(368 * sx), int(126 * sy)), "02 // ESP32 CONTROLLER", font=f_mono_b(int(11.5 * s)), fill=TEAL + (250,))
    ecx, ecy = int(481 * sx), int(238 * sy)
    for k in range(3):
        rr = int((34 + ((t * 60 + k * 20) % 60)) * s)
        aa = int(190 * (1.0 - ((t * 60 + k * 20) % 60) / 60.0))
        d.ellipse((ecx - rr, ecy - rr, ecx + rr, ecy + rr), outline=TEAL + (aa,), width=max(1, int(2 * s)))
    draw_chamfer(d, (ecx - int(54 * sx), ecy - int(36 * sy), ecx + int(54 * sx), ecy + int(36 * sy)), cut=int(8 * s), fill=(10, 22, 42, 250), outline=CYAN, o_alpha=245)
    d.text((ecx - int(34 * sx), ecy - int(16 * sy)), "ESP32", font=f_display(int(24 * s)), fill=WHITE + (255,))
    d.text((ecx - int(40 * sx), ecy + int(12 * sy)), "I2C + WI-FI", font=f_mono(int(11 * s)), fill=TEAL + (245,))
    d.text((int(386 * sx), int(336 * sy)), "REAL-TIME SENSOR FUSION", font=f_mono_b(int(11 * s)), fill=GREY + (235,))

    # Panel 3: Smart Waste Monitoring Status
    draw_chamfer(d, (int(636 * sx), int(112 * sy), int(924 * sx), int(372 * sy)), cut=int(12 * s), fill=(6, 13, 28, 235), outline=PURPLE, o_alpha=180)
    d.text((int(654 * sx), int(126 * sy)), "03 // IOT TELEMETRY", font=f_mono_b(int(11.5 * s)), fill=PURPLE + (255,))
    bullets = [
        ("CONDITION", "Thermal / Humidity Guard", CYAN),
        ("OPTICAL", "RGB Spectral Signatures", TEAL),
        ("ALERTS", "Automated Collection Sync", PURPLE),
    ]
    by = 166
    for idx, (k, v, col) in enumerate(bullets):
        hi = idx == (int(t * 3) % 3)
        draw_chamfer(d, (int(654 * sx), int(by * sy), int(904 * sx), int((by + 54) * sy)), cut=int(6 * s),
                     fill=(12, 26, 46, 245) if hi else (8, 16, 32, 235), outline=col, o_alpha=250 if hi else 155)
        d.text((int(668 * sx), int((by + 8) * sy)), k, font=f_mono_b(int(11 * s)), fill=col + (255,))
        d.text((int(668 * sx), int((by + 28) * sy)), v, font=f_reg(int(13 * s)), fill=WHITE + (240,))
        by += 66

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")
