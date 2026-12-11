import math
from PIL import Image, ImageDraw
from .engine import (
    BLACK, NAVY, CYAN, BLUE, TEAL, PURPLE, AMBER, CRIMSON, WHITE, GREY, MUTED,
    f_display, f_bold, f_reg, f_mono, f_mono_b,
    ease_out_cubic, lerp_col, get_base_canvas, draw_chamfer, draw_pill,
    draw_scanbeam, draw_particles, draw_text_glow, draw_scene_header,
)

# ==============================================================================
# SCENE 07 — DEVELOPER ARCADE (arcade-animation.gif)
# ==============================================================================
def render_scene_07_arcade(W, H, t):
    img = get_base_canvas(W, H, PURPLE, TEAL)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 400.0
    s = sx

    draw_particles(d, W, H, t, count=24, seed=77, color=PURPLE)
    draw_scene_header(d, W, H, "SCENE 07 // INTERACTIVE ARCADE", "5 PLAYABLE BROWSER GAMES", "WELCOME TO RAHUL'S DEVELOPER ARCADE", PURPLE, TEAL)

    # 5 Live Animated Mini-Game Preview Tiles!
    games = [
        ("01 SNAKE", "Cyber Snake", TEAL, 34),
        ("02 AI TTT", "Tic-Tac-Toe", CYAN, 216),
        ("03 MATRIX", "Memory Grid", PURPLE, 398),
        ("04 SPACE", "Defender", BLUE, 580),
        ("05 QUIZ", "Code Arena", AMBER, 762),
    ]
    active_g = int(t * 5) % 5
    for idx, (tag, name, col, x0) in enumerate(games):
        hi = idx == active_g
        bx1, by1, bx2, by2 = int(x0 * sx), int(116 * sy), int((x0 + 166) * sx), int(356 * sy)
        draw_chamfer(d, (bx1, by1, bx2, by2), cut=int(10 * s),
                     fill=(11, 22, 42, 240) if hi else (6, 13, 27, 232), outline=col, o_alpha=255 if hi else 160, width=max(1, int((2.5 if hi else 1.6) * s)))
        d.text((bx1 + int(12 * s), by1 + int(10 * s)), tag, font=f_mono_b(int(10.5 * s)), fill=col + (255,))

        # Mini animated canvas area inside each card
        mx1, my1, mx2, my2 = bx1 + int(12 * s), by1 + int(34 * s), bx2 - int(12 * s), by1 + int(156 * s)
        d.rounded_rectangle((mx1, my1, mx2, my2), radius=6, fill=(4, 7, 15, 250), outline=col + (95,), width=1)
        mw, mh = mx2 - mx1, my2 - my1

        if idx == 0:  # Animated Cyber Snake crawling horizontally
            step_x = int((t * 14) % 9)
            for seg in range(5):
                gx = (step_x - seg) % 9
                rx = mx1 + int(10 * s) + gx * int(mw / 10)
                ry = my1 + mh // 2 - int(6 * s)
                d.rounded_rectangle((rx, ry, rx + int(11 * s), ry + int(11 * s)), radius=2, fill=(WHITE if seg == 0 else TEAL) + (245,))
            fx = mx1 + int(mw * 0.78)
            fy = my1 + mh // 2
            d.ellipse((fx - int(5 * s), fy - int(5 * s), fx + int(5 * s), fy + int(5 * s)), fill=PURPLE + (255,))
        elif idx == 1:  # Animated Tic-Tac-Toe X / O
            for k in (1, 2):
                d.line([(mx1 + mw * k // 3, my1 + 10), (mx1 + mw * k // 3, my2 - 10)], fill=BLUE + (110,), width=1)
                d.line([(mx1 + 10, my1 + mh * k // 3), (mx2 - 10, my1 + mh * k // 3)], fill=BLUE + (110,), width=1)
            # Draw glowing diagonal X win
            for k in range(min(3, 1 + int(t * 4))):
                cx_c = mx1 + mw * (2 * k + 1) // 6
                cy_c = my1 + mh * (2 * k + 1) // 6
                rr = int(9 * s)
                d.line([(cx_c - rr, cy_c - rr), (cx_c + rr, cy_c + rr)], fill=CYAN + (255,), width=max(2, int(2 * s)))
                d.line([(cx_c + rr, cy_c - rr), (cx_c - rr, cy_c + rr)], fill=CYAN + (255,), width=max(2, int(2 * s)))
        elif idx == 2:  # Animated Memory Matrix flipping tiles
            flip_i = int(t * 8) % 6
            for gi in range(6):
                r_i, c_i = gi // 3, gi % 3
                tx1 = mx1 + int(12 * s) + c_i * int((mw - 24 * s) / 3)
                ty1 = my1 + int(16 * s) + r_i * int((mh - 32 * s) / 2)
                tw, th = int(32 * s), int(36 * s)
                lit = (gi == flip_i or gi == (flip_i + 3) % 6)
                d.rounded_rectangle((tx1, ty1, tx1 + tw, ty1 + th), radius=4,
                                    fill=(14, 42, 46, 255) if lit else (12, 22, 44, 255),
                                    outline=(TEAL if lit else PURPLE) + (235,), width=2 if lit else 1)
        elif idx == 3:  # Animated Space Defender firing plasma laser
            ship_x = mx1 + mw // 2 + int(math.sin(t * 2 * math.pi) * mw * 0.28)
            ship_y = my2 - int(18 * s)
            d.polygon([(ship_x, ship_y - int(10 * s)), (ship_x - int(10 * s), ship_y + int(7 * s)), (ship_x + int(10 * s), ship_y + int(7 * s))], fill=CYAN + (255,))
            # Laser bolt rising
            ly = ship_y - int(14 * s) - int(((t * 3.0) % 1.0) * (mh - 36 * s))
            d.line([(ship_x, ly), (ship_x, ly - int(12 * s))], fill=TEAL + (255,), width=max(2, int(3 * s)))
            # Enemy drones
            for ek in (-1, 0, 1):
                ex = mx1 + mw // 2 + ek * int(34 * s)
                ey = my1 + int(24 * s)
                d.polygon([(ex, ey - int(7 * s)), (ex + int(9 * s), ey), (ex, ey + int(7 * s)), (ex - int(9 * s), ey)], fill=PURPLE + (240,))
        else:  # Animated Code Quiz choice pulse
            d.text((mx1 + int(10 * s), my1 + int(14 * s)), "> JAVA / C / PY", font=f_mono_b(int(10 * s)), fill=TEAL + (245,))
            q_sel = int(t * 4) % 3
            for qi in range(3):
                qy = my1 + int((38 + qi * 24) * s)
                is_q = qi == q_sel
                d.rounded_rectangle((mx1 + int(10 * s), qy, mx2 - int(10 * s), qy + int(16 * s)), radius=3,
                                    fill=(14, 46, 38, 250) if is_q else (12, 22, 42, 240),
                                    outline=(TEAL if is_q else BLUE) + (220,), width=1)

        d.text((bx1 + int(12 * s), by1 + int(170 * s)), name, font=f_bold(int(15 * s)), fill=WHITE + (255,))
        btn_lbl = "PLAYABLE ▶" if hi else "HTML5 / JS"
        draw_pill(d, bx1 + int(12 * s), by1 + int(198 * s), btn_lbl, f_mono_b(int(10 * s)), border=col, fg=(WHITE if hi else col), bg=(col + (65,) if hi else (8, 16, 32, 230)), pad_x=int(8 * s), pad_y=int(4 * s))

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 08 — GITHUB PERFORMANCE HUD HEADER (github-stats-animation.gif)
# ==============================================================================
def render_scene_08_github_stats(W, H, t):
    img = get_base_canvas(W, H, CYAN, BLUE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 260.0
    s = sx

    draw_particles(d, W, H, t, count=18, seed=88, color=CYAN)
    draw_scene_header(d, W, H, "SCENE 08 // TELEMETRY DASHBOARD", "LIVE GITHUB SYNC • @RAHULGUNA06", "GITHUB PERFORMANCE & ACTIVITY STREAM", CYAN, TEAL)

    # Zero fabricated numbers — dynamic scanning signal bars + live stream labels!
    panels = [
        ("CONTRIBUTION STREAM", "DYNAMIC LIVE CARDS", CYAN, 34, 314),
        ("LANGUAGE TELEMETRY", "REAL REPOSITORY DATA", TEAL, 336, 624),
        ("STREAK & CALENDAR", "AUTO-SYNCED METRICS", PURPLE, 646, 926),
    ]
    for idx, (k, sub, col, x1, x2) in enumerate(panels):
        bx1, by1, bx2, by2 = int(x1 * sx), int(112 * sy), int(x2 * sx), int(236 * sy)
        draw_chamfer(d, (bx1, by1, bx2, by2), cut=int(10 * s), fill=(6, 13, 28, 235), outline=col, o_alpha=185)
        d.text((bx1 + int(14 * s), by1 + int(12 * sy)), k, font=f_mono_b(int(11 * s)), fill=col + (255,))
        d.text((bx1 + int(14 * s), by1 + int(32 * sy)), sub, font=f_reg(int(11.5 * s)), fill=GREY + (235,))
        # Animated equalizer / telemetry signal visualizer (pure visual rhythm, zero fake numbers)
        bar_base = by2 - int(14 * sy)
        for bi in range(14):
            bx = bx1 + int(14 * s) + bi * int((bx2 - bx1 - 28 * s) / 14)
            h_f = 0.25 + 0.70 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 2 + bi * 0.65 + idx * 1.7))
            bh = int(h_f * 46 * sy)
            d.rounded_rectangle((bx, bar_base - bh, bx + max(4, int(10 * s)), bar_base), radius=2, fill=col + (215,))

    img = Image.alpha_composite(img, ov)
    img = draw_scanbeam(img, t, CYAN, alpha=28)
    return img.convert("RGB")

# ==============================================================================
# SCENE 09 — DEVELOPER JOURNEY (developer-journey.gif)
# ==============================================================================
def render_scene_09_journey(W, H, t):
    img = get_base_canvas(W, H, TEAL, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 380.0
    s = sx

    draw_particles(d, W, H, t, count=22, seed=99, color=TEAL)
    draw_scene_header(d, W, H, "SCENE 09 // DEVELOPER JOURNEY", "CONTINUOUS EVOLUTION", "ACTIVE ENGINEERING DOMAINS & MILESTONE PATHS", TEAL, PURPLE)

    tracks = [
        ("SOFTWARE ENGINEERING", "Java • C/C++ • Python • Architecture", CYAN),
        ("AI DEVELOPMENT", "MediaPipe CV • ML • Edge AI • AI-Assisted", TEAL),
        ("FULL-STACK DEVELOPMENT", "React • TypeScript • Node.js • Spring Boot", BLUE),
        ("EMBEDDED SYSTEMS", "ESP32/S3 • ARM • STM32 • Arduino • FreeRTOS", PURPLE),
        ("IOT & ELECTRONICS", "Sensor Fusion • KiCad PCB • Hardware Debug", CYAN),
        ("NATIONAL HACKATHONS", "5× National Hackathon Finalist", AMBER),
    ]

    # 6 clean horizontal glowing signal tracks (ZERO invented percentages!)
    y0 = 114
    for idx, (title, sub, col) in enumerate(tracks):
        yy = int((y0 + idx * 41) * sy)
        draw_chamfer(d, (int(34 * sx), yy, int(926 * sx), yy + int(34 * sy)), cut=int(6 * s), fill=(7, 14, 28, 228), outline=col, o_alpha=145)
        d.text((int(50 * sx), yy + int(9 * sy)), title, font=f_mono_b(int(12 * s)), fill=col + (255,))
        d.text((int(264 * sx), yy + int(9 * sy)), sub, font=f_reg(int(12.5 * s)), fill=WHITE + (235,))

        # Animated glowing progression highway beam on right (pure motion visual, no fake %)
        lx1, lx2 = int(630 * sx), int(906 * sx)
        ly = yy + int(17 * sy)
        d.line([(lx1, ly), (lx2, ly)], fill=col + (75,), width=max(2, int(3 * s)))
        # Traveling neon energy comet
        comet_u = (t * 1.5 + idx * 0.17) % 1.0
        cx_p = int(lx1 + (lx2 - lx1) * comet_u)
        tail_x = max(lx1, cx_p - int(55 * sx))
        d.line([(tail_x, ly), (cx_p, ly)], fill=col + (235,), width=max(2, int(4 * s)))
        d.ellipse((cx_p - int(4 * s), ly - int(4 * s), cx_p + int(4 * s), ly + int(4 * s)), fill=WHITE + (255,))

    img = Image.alpha_composite(img, ov)
    return img.convert("RGB")

# ==============================================================================
# SCENE 10 — CONTACT REVEAL & CLOSING (contact-animation.gif)
# ==============================================================================
def render_scene_10_contact(W, H, t):
    img = get_base_canvas(W, H, CYAN, PURPLE)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sx, sy = W / 960.0, H / 360.0
    s = sx

    draw_particles(d, W, H, t, count=30, seed=108, color=CYAN)

    cx = W // 2
    box = (int(48 * sx), int(26 * sy), W - int(48 * sx), H - int(26 * sy))
    draw_chamfer(d, box, cut=int(18 * s), fill=(6, 12, 26, 232), outline=CYAN, o_alpha=185, width=max(2, int(2 * s)))

    # Symmetrical pulsing closing rings
    for side in (-1, 1):
        ox = cx + side * int(350 * sx)
        oy = H // 2
        r = int((46 + 10 * math.sin(t * 2 * math.pi + side)) * s)
        d.arc((ox - r, oy - r, ox + r, oy + r), int(t * 360 * side), int(t * 360 * side + 190), fill=(CYAN if side < 0 else PURPLE) + (195,), width=max(2, int(2.5 * s)))

    k = "SCENE 10 // TRANSMISSION OPEN"
    kw = d.textbbox((0, 0), k, font=f_mono_b(int(12 * s)))[2]
    d.text((cx - kw // 2, int(46 * sy)), k, font=f_mono_b(int(12 * s)), fill=TEAL + (245,))

    headline = "LET'S BUILD SOMETHING EXTRAORDINARY."
    hf = f_display(int(36 * s))
    hw = d.textbbox((0, 0), headline, font=hf)[2]

    sub = "CONNECT WITH RAHUL G  //  OPEN TO COLLABORATIONS, INTERNSHIPS & HACKATHONS"
    sf = f_mono(int(12.5 * s))
    sw = d.textbbox((0, 0), sub, font=sf)[2]
    d.text((cx - sw // 2, int(146 * sy)), sub, font=sf, fill=GREY + (240,))

    # 3 Animated Channel Portal Cards
    channels = [
        ("GITHUB", "github.com/Rahulguna06", CYAN),
        ("LINKEDIN", "in/rahul-g-012a36310", TEAL),
        ("EMAIL", "rahullatha2006@gmail.com", PURPLE),
    ]
    active_c = int(t * 3) % 3
    cw = int(238 * sx)
    gap = int(18 * sx)
    start_x = cx - (cw * 3 + gap * 2) // 2
    for idx, (lbl, val, col) in enumerate(channels):
        hi = idx == active_c
        x1 = start_x + idx * (cw + gap)
        y1, y2 = int(186 * sy), int(256 * sy)
        draw_chamfer(d, (x1, y1, x1 + cw, y2), cut=int(8 * s),
                     fill=(12, 26, 48, 245) if hi else (8, 16, 32, 235), outline=col, o_alpha=255 if hi else 160, width=max(1, int((2.2 if hi else 1.5) * s)))
        d.text((x1 + int(14 * s), y1 + int(12 * sy)), lbl, font=f_mono_b(int(11 * s)), fill=col + (255,))
        d.text((x1 + int(14 * s), y1 + int(34 * sy)), val, font=f_mono(int(11.5 * s)), fill=WHITE + (250,))

    # System standby footer pulse
    foot = "RAHUL G // THE DEVELOPER EXPERIENCE  •  SYSTEM STANDBY [READY]"
    ff = f_mono_b(int(11.5 * s))
    fw = d.textbbox((0, 0), foot, font=ff)[2]
    pulse_a = int(140 + 115 * (0.5 + 0.5 * math.sin(t * 4 * math.pi)))
    d.text((cx - fw // 2, H - int(58 * sy)), foot, font=ff, fill=CYAN + (pulse_a,))

    img = Image.alpha_composite(img, ov)
    img = draw_text_glow(img, (cx - hw // 2, int(86 * sy)), headline, hf, fill=WHITE, glow_col=CYAN, blur=max(3, int(6 * s)))
    return img.convert("RGB")
