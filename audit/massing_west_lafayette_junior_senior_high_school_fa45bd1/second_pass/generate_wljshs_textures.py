"""Generate crisp, anti-aliased RGBA textures & architectural graphics for
Rank 183: West Lafayette Junior-Senior High School (WLJSHS, 1105 N Grant St).
All outputs saved under audit/massing_west_lafayette_junior_senior_high_school_fa45bd1/second_pass/textures/.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf" if bold else "/mnt/c/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_rgba(img, name):
    img.convert("RGBA").save(os.path.join(OUT_DIR, name))


def make_brick_pair(name_albedo, name_bump, base_cols, mortar_col, seed=42):
    rng = random.Random(seed)
    W, H = 1024, 1024
    alb = Image.new("RGBA", (W, H), (*mortar_col, 255))
    bmp = Image.new("RGBA", (W, H), (88, 88, 88, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    rows, cols = 16, 8
    rh, cw = H // rows, W // cols
    m = 5
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + off + m
            y0 = r * rh + m
            x1 = (c + 1) * cw + off - m
            y1 = (r + 1) * rh - m
            bc = rng.choice(base_cols)
            dv = rng.randint(-10, 10)
            col = tuple(max(0, min(255, ch + dv)) for ch in bc)
            da.rectangle([x0, y0, x1, y1], fill=(*col, 255))
            bv = rng.randint(190, 232)
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv, 255))
            # Subtle brick face grain speckles
            xa, xb = max(0, x0), min(W - 1, x1)
            ya, yb = max(0, y0), min(H - 1, y1)
            if xb > xa and yb > ya:
                for _ in range(18):
                    sx = rng.randint(xa, xb)
                    sy = rng.randint(ya, yb)
                    dd = rng.randint(-14, 10)
                    sc = tuple(max(0, min(255, ch + dd)) for ch in col)
                    da.rectangle([sx, sy, sx + 4, sy + 2], fill=(*sc, 255))
    save_rgba(alb, name_albedo)
    save_rgba(bmp, name_bump)


def make_limestone():
    rng = random.Random(103)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (208, 198, 178, 255))
    d = ImageDraw.Draw(im)
    # Subtle large architectural precast limestone panel joints (2x4 panels)
    for r in range(4):
        for c in range(2):
            x0, y0 = c * 512 + 4, r * 256 + 4
            x1, y1 = (c + 1) * 512 - 4, (r + 1) * 256 - 4
            dv = rng.randint(-6, 6)
            col = (212 + dv, 202 + dv, 183 + dv, 255)
            d.rectangle([x0, y0, x1, y1], fill=col, outline=(172, 162, 144, 255), width=3)
    for _ in range(2400):
        x, y = rng.randint(0, W - 2), rng.randint(0, H - 2)
        dv = rng.randint(-10, 8)
        d.rectangle([x, y, x + 2, y + 2], fill=(208 + dv, 198 + dv, 179 + dv, 255))
    save_rgba(im, "wl_limestone_albedo.png")


def make_terrazzo():
    rng = random.Random(205)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (222, 220, 214, 255))
    d = ImageDraw.Draw(im)
    chips = [(165, 162, 155), (120, 118, 114), (242, 240, 234), (175, 156, 134), (140, 48, 48)]
    for _ in range(4200):
        x, y = rng.randint(0, W - 6), rng.randint(0, H - 6)
        s = rng.randint(2, 7)
        c = rng.choice(chips)
        d.polygon([(x, y), (x + s, y + 1), (x + s - 1, y + s), (x + 1, y + s - 1)], fill=(*c, 255))
    for k in range(0, W, 256):
        d.line([(k, 0), (k, H)], fill=(182, 178, 170, 255), width=3)
        d.line([(0, k), (W, k)], fill=(182, 178, 170, 255), width=3)
    save_rgba(im, "wl_terrazzo_albedo.png")


def make_carpet():
    rng = random.Random(307)
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (54, 58, 66, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        dv = rng.randint(-6, 6)
        d.line([(0, y), (W, y)], fill=(54 + dv, 58 + dv, 66 + dv, 255), width=2)
    for x in range(0, W, 256):
        d.line([(x, 0), (x, H)], fill=(38, 42, 48, 255), width=3)
    for y in range(0, H, 256):
        d.line([(0, y), (W, y)], fill=(38, 42, 48, 255), width=3)
    save_rgba(im, "wl_carpet_charcoal.png")


def make_restroom_tile():
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (228, 230, 232, 255))
    d = ImageDraw.Draw(im)
    step = 64
    for y in range(0, H, step):
        for x in range(0, W, step):
            dv = ((x + y) // step) % 2 * 4
            d.rectangle([x + 2, y + 2, x + step - 2, y + step - 2], fill=(230 - dv, 232 - dv, 234 - dv, 255))
            d.rectangle([x, y, x + step, y + step], outline=(175, 178, 182, 255), width=2)
    save_rgba(im, "wl_tile_restroom.png")


def make_gym_court():
    """High-res Varsity Red Devils maple basketball court w/ crimson keys & WL center emblem."""
    W, H = 1024, 1600
    rng = random.Random(409)
    im = Image.new("RGBA", (W, H), (206, 164, 108, 255))
    d = ImageDraw.Draw(im)
    # Fine maple floorboards running N-S
    pw = 16
    for x in range(0, W, pw):
        for y in range(0, H, 160):
            dv = rng.randint(-12, 12)
            col = (206 + dv, 162 + dv, 104 + dv, 255)
            d.rectangle([x, y, x + pw - 1, y + 158], fill=col, outline=(172, 132, 82, 255), width=1)
    # Crimson outer court apron
    d.rectangle([0, 0, W - 1, H - 1], outline=(156, 22, 28, 255), width=48)
    # Court playing boundary (white over black border)
    bx0, by0, bx1, by1 = 84, 96, W - 84, H - 96
    d.rectangle([bx0, by0, bx1, by1], outline=(245, 245, 245, 255), width=8)
    # Center court line & crimson center circle
    cy, cx = H // 2, W // 2
    d.line([(bx0, cy), (bx1, cy)], fill=(245, 245, 245, 255), width=8)
    d.ellipse([cx - 125, cy - 125, cx + 125, cy + 125], fill=(158, 22, 28, 255), outline=(245, 245, 245, 255), width=8)
    # Bold WL emblem at center court
    f_wl = get_font(118, bold=True)
    d.text((cx - 88, cy - 68), "WL", font=f_wl, fill=(248, 248, 248, 255))
    # Painted crimson keys + 3-point arcs at both ends
    kw, kh = 240, 320
    for end_y, sgn in [(by0, 1), (by1, -1)]:
        ky0 = min(end_y, end_y + sgn * kh)
        ky1 = max(end_y, end_y + sgn * kh)
        d.rectangle([cx - kw // 2, ky0, cx + kw // 2, ky1], fill=(158, 22, 28, 255), outline=(245, 245, 245, 255), width=7)
        ft_y = end_y + sgn * kh
        d.ellipse([cx - kw // 2, ft_y - kw // 2, cx + kw // 2, ft_y + kw // 2], outline=(245, 245, 245, 255), width=6)
        # 3-point arc
        arc_r = 350
        hoop_y = end_y + sgn * 85
        d.ellipse([cx - arc_r, hoop_y - arc_r, cx + arc_r, hoop_y + arc_r], outline=(245, 245, 245, 255), width=6)
    save_rgba(im, "wl_gym_court.png")


def make_pool_lanes():
    """Submerged 8-lane competition pool ceramic bottom w/ dark navy T-lines."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (54, 166, 202, 255))
    d = ImageDraw.Draw(im)
    # Subtle underwater ceramic tile grid
    for k in range(0, W, 32):
        d.line([(k, 0), (k, H)], fill=(44, 152, 188, 255), width=1)
        d.line([(0, k), (W, k)], fill=(44, 152, 188, 255), width=1)
    # 8 racing lane dark-navy center stripes w/ T-ends
    for i in range(8):
        lx = int((i + 0.5) * (W / 8.0))
        d.rectangle([lx - 7, 72, lx + 7, H - 72], fill=(18, 42, 74, 255))
        d.rectangle([lx - 32, 64, lx + 32, 80], fill=(18, 42, 74, 255))
        d.rectangle([lx - 32, H - 80, lx + 32, H - 64], fill=(18, 42, 74, 255))
    save_rgba(im, "wl_pool_water_lanes.png")


def make_us_flag():
    W, H = 1024, 540
    im = Image.new("RGBA", (W, H), (242, 242, 242, 255))
    d = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([0, int(i * sh), W, int((i + 1) * sh)], fill=(176, 26, 38, 255))
    cw, ch = int(W * 0.40), int(7 * sh)
    d.rectangle([0, 0, cw, ch], fill=(24, 46, 94, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        y = int((r + 0.5) * (ch / 9.0))
        for c in range(cols):
            x = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(248, 248, 248, 255))
    save_rgba(im, "wl_sign_us_flag.png")


def draw_centered(d, W, y, text, font, fill):
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text(((W - tw) // 2, y), text, font=font, fill=fill)


def make_act_ceiling():
    """Crisp 2x4 commercial acoustic ceiling tile grid w/ fine perforated pinholes."""
    rng = random.Random(311)
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (228, 228, 224, 255))
    d = ImageDraw.Draw(im)
    # 2x4 grid lines (metallic T-bar shadow)
    for x in (0, 256):
        d.rectangle([x, 0, x + 5, H], fill=(168, 170, 172, 255))
    for y in (0, 128, 256, 384):
        d.rectangle([0, y, W, y + 5], fill=(168, 170, 172, 255))
    for _ in range(1800):
        x, y = rng.randint(6, W - 2), rng.randint(6, H - 2)
        d.point((x, y), fill=(202, 202, 198, 255))
    save_rgba(im, "wl_act_ceil.png")


def make_signage():
    # 1. Grant Street Historic Buff-Brick Facade Title Lettering (TRUE TRANSPARENT ALPHA -> zero backing slab!)
    W, H = 768, 768
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lines = [("WEST", 75), ("LAFAYETTE", 195), ("JUNIOR / SENIOR", 315), ("HIGH", 435), ("SCHOOL", 555)]
    f1 = get_font(76, True)
    for txt, yy in lines:
        draw_centered(d, W, yy + 6, txt, f1, (54, 46, 36, 175))
        draw_centered(d, W, yy, txt, f1, (250, 249, 244, 255))
    save_rgba(im, "wl_sign_grant_facade.png")

    # 2. MAIN ENTRANCE Portico Plaque (high-contrast crisp crimson-on-cream matching sv_02!)
    W, H = 768, 220
    im = Image.new("RGBA", (W, H), (236, 232, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], outline=(128, 18, 24, 255), width=12)
    draw_centered(d, W, 36, "MAIN", get_font(62, True), (128, 18, 24, 255))
    draw_centered(d, W, 114, "ENTRANCE", get_font(62, True), (128, 18, 24, 255))
    save_rgba(im, "wl_sign_main_entrance.png")

    # 3. JAMES R. GUY ACADEMIC WING Limestone Tower Lettering (TRUE TRANSPARENT ALPHA -> zero slab!)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (tx, ty, txt, sz) in [(48, 76, "JAMES R. GUY", 64), (48, 170, "ACADEMIC", 96), (48, 288, "WING", 96)]:
        f = get_font(sz, True)
        d.text((tx + 5, ty + 5), txt, font=f, fill=(70, 66, 58, 175))
        d.text((tx, ty), txt, font=f, fill=(252, 252, 250, 255))
    save_rgba(im, "wl_sign_james_guy.png")

    # 4. Grant Street Red Devils Digital Monument Marquee
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 130], fill=(164, 22, 28, 255))
    draw_centered(d, W, 28, "WEST LAFAYETTE JR./SR. HIGH SCHOOL", get_font(44, True), (252, 252, 252, 255))
    draw_centered(d, W, 185, "HOME OF THE RED DEVILS", get_font(56, True), (255, 212, 88, 255))
    draw_centered(d, W, 280, "1105 N. GRANT ST.  •  WLCSC", get_font(42, True), (235, 238, 244, 255))
    draw_centered(d, W, 365, "EXCELLENCE IN ACADEMICS, ARTS & ATHLETICS", get_font(32, False), (200, 206, 216, 255))
    save_rgba(im, "wl_sign_marquee.png")

    # 5. Red Devil PRIDE Graphic Mural (Learning Stair & Library Columns)
    W, H = 768, 768
    im = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(168, 24, 30, 255), width=10)
    draw_centered(d, W, 140, "WL", get_font(196, True), (168, 24, 30, 255))
    draw_centered(d, W, 385, "RED DEVIL", get_font(92, True), (28, 30, 34, 255))
    draw_centered(d, W, 505, "PRIDE", get_font(124, True), (168, 24, 30, 255))
    save_rgba(im, "wl_sign_red_devil_pride.png")

    # 6. WL SWIMMING & DIVING Natatorium End Wall Graphic (51d7dd4ba5)
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (240, 242, 244, 255))
    d = ImageDraw.Draw(im)
    draw_centered(d, W, 100, "WL", get_font(310, True), (166, 24, 30, 255))
    d.rectangle([140, 480, W - 140, 496], fill=(166, 24, 30, 255))
    draw_centered(d, W, 535, "SWIMMING & DIVING", get_font(74, True), (36, 38, 44, 255))
    save_rgba(im, "wl_sign_wl_swimming.png")

    # 7. KELLY FAMILY PERFORMING ARTS CENTER Lobby Header (generous padding -> P & R cleanly clear red border!)
    W, H = 1200, 340
    im = Image.new("RGBA", (W, H), (30, 32, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(176, 32, 40, 255), width=7)
    draw_centered(d, W, 68, "KELLY FAMILY", get_font(56, True), (244, 244, 246, 255))
    draw_centered(d, W, 166, "PERFORMING ARTS CENTER", get_font(58, True), (244, 244, 246, 255))
    save_rgba(im, "wl_sign_pac_lobby.png")

    # 8. Dining Commons Servery Header (a676652c3b — crisp wide spacing!)
    W, H = 1440, 256
    im = Image.new("RGBA", (W, H), (192, 148, 96, 255))
    d = ImageDraw.Draw(im)
    d.text((64, 76), "RDP SKILLET", font=get_font(60, True), fill=(36, 34, 32, 255))
    d.text((590, 76), "EXPRESS", font=get_font(62, True), fill=(168, 22, 28, 255))
    d.text((1040, 72), "Pizzeria", font=get_font(68, True), fill=(168, 22, 28, 255))
    save_rgba(im, "wl_sign_cafeteria_servery.png")

    # 9. Varsity Gym LED Scoreboard
    W, H = 1024, 384
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 12, H - 12], outline=(176, 28, 34, 255), width=8)
    d.text((64, 42), "RED DEVILS", font=get_font(54, True), fill=(250, 250, 250, 255))
    d.text((680, 42), "GUEST", font=get_font(54, True), fill=(250, 250, 250, 255))
    d.text((120, 145), "68", font=get_font(140, True), fill=(255, 64, 52, 255))
    d.text((385, 130), "04:12", font=get_font(104, True), fill=(255, 212, 54, 255))
    d.text((455, 265), "QTR 4", font=get_font(44, True), fill=(240, 240, 240, 255))
    d.text((710, 145), "54", font=get_font(140, True), fill=(255, 64, 52, 255))
    save_rgba(im, "wl_sign_gym_scoreboard.png")

    # 10. STEM Classroom Whiteboard + Illuminated EXIT sign
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 72], fill=(164, 24, 30, 255))
    d.text((36, 16), "AP PHYSICS & CALCULUS  •  JAMES R. GUY ACADEMIC WING", font=get_font(32, True), fill=(255, 255, 255, 255))
    d.text((48, 118), "F = ma     |     E = 1/2 mv^2 + mgh", font=get_font(42, True), fill=(28, 48, 92, 255))
    d.text((48, 200), "Integral(a..b) f(x) dx = F(b) - F(a)", font=get_font(42, True), fill=(28, 48, 92, 255))
    d.text((48, 290), "LAB 4: Harmonic Oscillator & Momentum Conservation", font=get_font(34, False), fill=(42, 46, 52, 255))
    d.text((48, 370), "STEM Robotics Club meets 3:15 PM in Learning Commons", font=get_font(32, True), fill=(164, 24, 30, 255))
    save_rgba(im, "wl_sign_classroom_board.png")

    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (24, 28, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(185, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, True), (255, 255, 255, 255))
    save_rgba(im, "wl_sign_exit.png")

    # 11. PAC Lobby Theatrical Playbill Poster Triptych (int_10)
    W, H = 960, 480
    im = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(im)
    posters = [
        (30,  (156, 24, 32),  "SPRING MUSICAL", "THE MUSIC MAN",  "APRIL 18-20"),
        (340, (24, 48, 92),   "SYMPHONIC BAND", "WINTER CONCERT", "DEC 14  7PM"),
        (650, (118, 78, 20),  "DRAMA CLUB",     "OUR TOWN",       "NOV 8-10"),
    ]
    for px, col, top_t, mid_t, bot_t in posters:
        d.rectangle([px, 28, px + 280, 452], fill=(*col, 255), outline=(235, 215, 165, 255), width=5)
        d.rectangle([px + 18, 48, px + 262, 432], outline=(245, 245, 245, 180), width=2)
        d.text((px + 34, 86), top_t, font=get_font(26, True), fill=(250, 224, 140, 255))
        d.text((px + 28, 195), mid_t, font=get_font(28, True), fill=(252, 252, 252, 255))
        d.text((px + 54, 340), bot_t, font=get_font(24, True), fill=(235, 238, 244, 255))
    save_rgba(im, "wl_sign_playbill.png")

    # 12. Varsity Gym IHSAA Red Devils Championship Banner (int_12)
    W, H = 512, 768
    im = Image.new("RGBA", (W, H), (156, 20, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(242, 242, 242, 255), width=10)
    d.rectangle([32, 32, W - 32, H - 32], outline=(228, 190, 82, 255), width=4)
    draw_centered(d, W, 72, "WL", get_font(154, True), (250, 250, 250, 255))
    draw_centered(d, W, 275, "RED DEVILS", get_font(56, True), (242, 204, 96, 255))
    d.rectangle([68, 368, W - 68, 378], fill=(245, 245, 245, 255))
    draw_centered(d, W, 415, "IHSAA STATE", get_font(52, True), (252, 252, 252, 255))
    draw_centered(d, W, 495, "CHAMPIONS", get_font(56, True), (252, 252, 252, 255))
    draw_centered(d, W, 600, "2018 • 2020 • 2022", get_font(38, True), (242, 204, 96, 255))
    save_rgba(im, "wl_sign_banner_champ.png")

    # 13. Active STEM Physics/CAD Computer Monitor Screen (int_03, int_04)
    W, H = 640, 400
    im = Image.new("RGBA", (W, H), (18, 26, 40, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 46], fill=(156, 24, 30, 255))
    d.text((18, 12), "WLJSHS STEM LAB  •  PHYSICS DATA ACQUISITION", font=get_font(20, True), fill=(252, 252, 252, 255))
    for gx in range(40, 420, 48):
        d.line([(gx, 72), (gx, 360)], fill=(38, 56, 82, 255), width=1)
    for gy in range(72, 365, 48):
        d.line([(40, gy), (420, gy)], fill=(38, 56, 82, 255), width=1)
    pts = [(40 + i * 8, int(215 - 105 * math.sin(i * 0.28) * math.exp(-i * 0.02))) for i in range(48)]
    d.line(pts, fill=(80, 215, 255, 255), width=4)
    d.rectangle([442, 72, 616, 360], fill=(26, 36, 54, 255), outline=(72, 108, 152, 255), width=2)
    d.text((456, 94), "f0 = 2.42 Hz", font=get_font(22, True), fill=(250, 215, 92, 255))
    d.text((456, 142), "A  = 0.84 m", font=get_font(22, True), fill=(120, 235, 165, 255))
    d.text((456, 190), "Q  = 14.6", font=get_font(22, True), fill=(235, 240, 248, 255))
    save_rgba(im, "wl_sign_stem_screen.png")

    # 14. Learning Stair KJG Bold Diagonal Black/White Architectural Mural + Red Devil Pride (int_01!)
    # Diagonal stripes sit strictly on left (x<350) & right (x>1250) margins -> 100% unobstructed center lettering!
    W, H = 1600, 512
    im = Image.new("RGBA", (W, H), (242, 242, 238, 255))
    d = ImageDraw.Draw(im)
    # Left bold architectural chevrons (strictly x <= 350)
    d.polygon([(0, 0), (210, 0), (90, 512), (0, 512)], fill=(26, 30, 38, 255))
    d.polygon([(255, 0), (350, 0), (210, 512), (125, 512)], fill=(26, 30, 38, 255))
    d.polygon([(368, 0), (392, 0), (252, 512), (228, 512)], fill=(168, 24, 30, 255))
    # Right bold architectural chevrons (strictly x >= 1210)
    d.polygon([(1208, 0), (1232, 0), (1372, 512), (1348, 512)], fill=(168, 24, 30, 255))
    d.polygon([(1250, 0), (1345, 0), (1475, 512), (1390, 512)], fill=(26, 30, 38, 255))
    d.polygon([(1390, 0), (1600, 0), (1600, 512), (1510, 512)], fill=(26, 30, 38, 255))
    # Crisp unobstructed crimson WL & RED DEVIL PRIDE centerpiece
    draw_centered(d, W, 62, "WL", get_font(168, True), (168, 24, 30, 255))
    draw_centered(d, W, 256, "RED DEVIL PRIDE", get_font(74, True), (28, 30, 36, 255))
    d.rectangle([560, 362, 1040, 376], fill=(168, 24, 30, 255))
    draw_centered(d, W, 396, "JAMES R. GUY ACADEMIC WING", get_font(36, True), (86, 88, 94, 255))
    save_rgba(im, "wl_sign_learning_mural.png")


if __name__ == "__main__":
    make_brick_pair(
        "wl_brick_red_albedo.png", "wl_brick_red_bump.png",
        [(134, 62, 48), (118, 52, 40), (148, 70, 54), (104, 46, 38)],
        (178, 172, 162), seed=11,
    )
    make_brick_pair(
        "wl_brick_buff_albedo.png", "wl_brick_buff_bump.png",
        [(192, 168, 134), (182, 158, 124), (202, 178, 144), (174, 150, 118)],
        (206, 198, 184), seed=29,
    )
    make_limestone()
    make_terrazzo()
    make_carpet()
    make_restroom_tile()
    make_act_ceiling()
    make_gym_court()
    make_pool_lanes()
    make_us_flag()
    make_signage()
    files = sorted(os.listdir(OUT_DIR))
    print(f"[WLJSHS TEX] Generated {len(files)} RGBA textures in {OUT_DIR}")
