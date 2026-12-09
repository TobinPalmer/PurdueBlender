"""Generate 19 museum-grade TrueType RGBA textures for Rank 179: Kozuch Football Performance Complex (KFPC)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

ASSET_ID = "massing_purdue_football_performance_complex_f106c29"
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/mnt/c/Windows/Fonts/arialbd.ttf", "/mnt/c/Windows/Fonts/segoeuib.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "/mnt/c/Windows/Fonts/arial.ttf", "/mnt/c/Windows/Fonts/segoeui.ttf"]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x0 + (x1 - x0 - tw) / 2 - bb[0], y0 + (y1 - y0 - th) / 2 - bb[1]), text, font=font, fill=fill)


def draw_motion_p(draw, cx, cy, scale, fill=(14, 15, 18, 255), border=(206, 184, 136, 255), bw=8, hole_fill=None):
    """Draw iconic forward-slanted Purdue Motion P silhouette w/ smooth rounded outer bowl & crisp slanted counter cutout."""
    def pt(x, y):
        return (cx + x * scale, cy + y * scale)
    # Smooth 20-segment rounded outer bowl matching populous_06_mobile_hero.jpg!
    bowl_arc = []
    for k in range(21):
        ang = math.radians(82.0 - k * (168.0 / 20.0))  # bottom-right (+82 deg) -> top-right (-86 deg)
        # Slanted ellipse centered at (0.34, -0.28), rx=0.50, ry=0.44 with forward italic shear (-0.18 * dy)
        dy = 0.43 * math.sin(ang)
        dx = 0.49 * math.cos(ang) - 0.16 * dy
        bowl_arc.append(pt(0.32 + dx, -0.29 + dy))
    outer = [
        pt(-0.80, 0.72), pt(-0.02, 0.72), pt(0.06, 0.44), pt(-0.18, 0.44),
        pt(-0.08, 0.14), pt(0.28, 0.14),
    ] + bowl_arc + [
        pt(-0.46, -0.72), pt(-0.56, -0.44), pt(-0.34, -0.44), pt(-0.62, 0.44), pt(-0.86, 0.44),
    ]
    # Crisp forward-slanted inner counter cutout hole (exact parallelogram w/ rounded right end!)
    hole = [
        pt(-0.02, -0.14), pt(0.28, -0.14), pt(0.38, -0.20), pt(0.42, -0.30),
        pt(0.38, -0.40), pt(0.28, -0.44), pt(0.08, -0.44),
    ]
    hole_outer = [
        pt(-0.06, -0.10), pt(0.30, -0.10), pt(0.42, -0.18), pt(0.47, -0.30),
        pt(0.42, -0.42), pt(0.30, -0.48), pt(0.04, -0.48),
    ]
    draw.polygon(outer, fill=border, outline=border)
    for i in range(len(outer)):
        draw.line([outer[i], outer[(i + 1) % len(outer)]], fill=border, width=bw)
    inner = [((px - cx) * 0.93 + cx, (py - cy) * 0.93 + cy) for px, py in outer]
    draw.polygon(inner, fill=fill)
    if hole_fill is not None:
        draw.polygon(hole_outer, fill=border)
        draw.polygon(hole, fill=hole_fill)
    else:
        draw.polygon(hole, fill=border)


def save_tex(name, img):
    p = os.path.join(OUT_DIR, name)
    img.convert("RGBA").save(p)
    print(f"  TEX {name:34s} {img.size[0]}x{img.size[1]}")


def main():
    GOLD = (206, 184, 136, 255)
    GOLD_BRIGHT = (224, 198, 136, 255)
    CHAMP = (186, 174, 146, 255)
    CHAR = (20, 22, 26, 255)
    BLACK = (12, 13, 16, 255)
    WHITE = (244, 244, 240, 255)
    SILVER = (195, 200, 206, 255)

    # 1. Giant Recessed Black Motion P on Transparent Alpha RGBA w/ AUTHENTIC SLANTED CHAMPAGNE-GOLD COUNTER CUTOUT!
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_motion_p(d, 512, 512, 415, fill=(16, 18, 22, 255), border=(92, 85, 70, 255), bw=14, hole_fill=(0, 0, 0, 0))
    save_tex("KFPC_MotionP_Ext_Tex.png", im)

    # 2. Exterior Address '1228' on Transparent Alpha RGBA
    im = Image.new("RGBA", (768, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, (20, 20, 748, 236), "1228", get_font(162, True), BLACK)
    save_tex("KFPC_1228_Sign_Tex.png", im)

    # 3. Exterior Entrance Beam 'KOZUCH FOOTBALL PERFORMANCE COMPLEX' on Transparent Alpha RGBA (generous margins!)
    im = Image.new("RGBA", (2048, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, (80, 20, 1968, 236), "KOZUCH FOOTBALL PERFORMANCE COMPLEX", get_font(72, True), BLACK)
    save_tex("KFPC_Entrance_Name_Tex.png", im)

    # 4. Blake Lobby Dark Wall Header 'PURDUE FOOTBALL / BLAKE LOBBY' (populous_03_welcome_lobby.jpg!)
    im = Image.new("RGBA", (1536, 640), (26, 28, 32, 255))
    d = ImageDraw.Draw(im)
    for gx in range(192, 1536, 192):
        d.line([(gx, 0), (gx, 640)], fill=(42, 44, 50, 255), width=2)
    for gy in range(160, 640, 160):
        d.line([(0, gy), (1536, gy)], fill=(42, 44, 50, 255), width=2)
    # Metallic silver-edged dimensional 'PURDUE'
    f_big = get_font(205, True)
    draw_centered(d, (44, 54, 1496, 304), "PURDUE", f_big, SILVER)
    draw_centered(d, (40, 50, 1492, 300), "PURDUE", f_big, (38, 42, 48, 255))
    draw_centered(d, (42, 52, 1494, 302), "PURDUE", f_big, WHITE)
    draw_centered(d, (40, 315, 1496, 440), "FOOTBALL", get_font(104, True), GOLD_BRIGHT)
    d.rectangle([500, 460, 1036, 466], fill=GOLD)
    draw_centered(d, (40, 485, 1496, 585), "BLAKE LOBBY", get_font(62, True), WHITE)
    save_tex("KFPC_Blake_Header_Tex.png", im)

    # 5. Blake Lobby Vertical Firefly LED Schedule Monolith (populous_03_welcome_lobby.jpg!)
    im = Image.new("RGBA", (768, 1536), (235, 236, 238, 255))
    d = ImageDraw.Draw(im)
    # Top stadium night turf hero band
    d.rectangle([0, 0, 768, 340], fill=(18, 24, 30, 255))
    d.polygon([(0, 220), (768, 160), (768, 340), (0, 340)], fill=(28, 86, 38, 255))
    for lx in range(60, 768, 90):
        d.line([(lx, 210), (lx - 40, 340)], fill=(235, 240, 230, 255), width=4)
    # Dark charcoal header band with bold BOILERMAKER SCHEDULE
    d.rectangle([0, 340, 768, 690], fill=(22, 24, 28, 255))
    draw_centered(d, (20, 360, 748, 535), "PURDUE", get_font(148, True), GOLD_BRIGHT)
    draw_centered(d, (20, 540, 748, 665), "SEASON SCHEDULE", get_font(68, True), WHITE)
    # 3x4 opponent schedule grid matching the real LED monolith!
    opps = [
        ("NW", "09.02"), ("IND ST", "09.09"), ("ND", "09.16"),
        ("ILL", "09.23"), ("IOWA", "10.07"), ("OSU", "10.14"),
        ("NEB", "10.28"), ("MICH", "11.04"), ("MINN", "11.11"),
        ("WIS", "11.18"), ("MSU", "11.25"), ("IU", "11.30"),
    ]
    for idx, (opp, dt) in enumerate(opps):
        r, c = divmod(idx, 3)
        bx0, by0 = 36 + c * 238, 730 + r * 190
        d.rounded_rectangle([bx0, by0, bx0 + 216, by0 + 162], radius=12, fill=(248, 248, 246, 255), outline=(180, 172, 152, 255), width=3)
        draw_centered(d, (bx0, by0 + 14, bx0 + 216, by0 + 102), opp, get_font(56, True), CHAR)
        draw_centered(d, (bx0, by0 + 104, bx0 + 216, by0 + 150), dt, get_font(34, True), (140, 114, 62, 255))
    save_tex("KFPC_Schedule_LED_Tex.png", im)

    # 6. Angled Black Museum Monolith: 'CRADLE OF QUARTERBACKS' (populous_03_welcome_lobby.jpg!)
    im = Image.new("RGBA", (1536, 1024), (16, 18, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 1508, 996], outline=GOLD, width=5)
    draw_centered(d, (60, 60, 1476, 175), "CRADLE OF QUARTERBACKS", get_font(86, True), WHITE)
    d.rectangle([160, 185, 1376, 193], fill=GOLD)
    draw_centered(d, (60, 210, 1476, 270), "SUPER BOWL CHAMPIONS  •  ALL-AMERICANS  •  NFL LEGENDS", get_font(34, True), GOLD_BRIGHT)
    qbs = [
        ("#15", "DREW BREES", "Super Bowl XLIV MVP • 80,358 NFL Yds"),
        ("#16", "LEN DAWSON", "Hall of Fame • Super Bowl IV MVP"),
        ("#12", "BOB GRIESE", "Hall of Fame • 2x Super Bowl Champ"),
        ("#11", "JIM EVERETT", "1985 Heisman Finalist • 34,837 NFL Yds"),
        ("#15", "MIKE PHIPPS", "1969 Heisman Runner-Up • Consensus AA"),
        ("#18", "KYLE ORTON", "Big Ten Passing Leader • 10-Yr NFL Vet"),
    ]
    for idx, (num, nm, sub) in enumerate(qbs):
        r, c = divmod(idx, 3)
        bx0, by0 = 64 + c * 476, 310 + r * 320
        d.rounded_rectangle([bx0, by0, bx0 + 448, by0 + 286], radius=14, fill=(28, 31, 38, 255), outline=(115, 102, 74, 255), width=3)
        draw_centered(d, (bx0 + 16, by0 + 18, bx0 + 432, by0 + 128), num, get_font(84, True), GOLD_BRIGHT)
        draw_centered(d, (bx0 + 16, by0 + 135, bx0 + 432, by0 + 205), nm, get_font(44, True), WHITE)
        draw_centered(d, (bx0 + 16, by0 + 215, bx0 + 432, by0 + 268), sub, get_font(22, False), SILVER)
    save_tex("KFPC_Cradle_QBs_Tex.png", im)

    # 7. Angled Black Museum Monolith: 'HISTORY & TRADITION'
    im = Image.new("RGBA", (1024, 1024), (16, 18, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 996, 996], outline=GOLD, width=5)
    draw_motion_p(d, 512, 220, 145, fill=BLACK, border=GOLD_BRIGHT, bw=6)
    draw_centered(d, (40, 355, 984, 455), "HISTORY & TRADITION", get_font(68, True), WHITE)
    d.rectangle([140, 470, 884, 476], fill=GOLD)
    lines = [
        "12 BIG TEN CONFERENCE CHAMPIONSHIPS",
        "ROSE BOWL CHAMPIONS  •  1967 & 2001",
        "ROSS-ADE STADIUM  •  EST. 1924",
        "44 CONSENSUS ALL-AMERICANS",
        "KOZUCH FOOTBALL PERFORMANCE COMPLEX",
    ]
    for i, ln in enumerate(lines):
        draw_centered(d, (40, 520 + i * 86, 984, 590 + i * 86), ln, get_font(34, True), GOLD_BRIGHT if i % 2 == 0 else WHITE)
    save_tex("KFPC_History_Tradition_Tex.png", im)

    # 8 & 9. Hydrotherapy Backlit Gold Accent Walls ('PURDUE' right-aligned & 'FOOTBALL' left-aligned clear of outer TVs!)
    for fname, word, box in [
        ("KFPC_Hydro_Purdue_Tex.png", "PURDUE", (560, 60, 1480, 452)),
        ("KFPC_Hydro_Football_Tex.png", "FOOTBALL", (56, 60, 990, 452)),
    ]:
        im = Image.new("RGBA", (1536, 512), (192, 168, 108, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1536, 48], fill=(238, 220, 165, 255))
        d.rectangle([0, 464, 1536, 512], fill=(238, 220, 165, 255))
        draw_centered(d, box, word, get_font(148, True), (82, 66, 34, 255))
        save_tex(fname, im)

    # 10. Hydrotherapy 3D Faceted Charcoal Geometric Tile Wall w/ Gold-Rimmed Motion P (populous_05_training_2.jpg!)
    im = Image.new("RGBA", (1024, 1536), (26, 28, 32, 255))
    d = ImageDraw.Draw(im)
    step = 64
    for r in range(0, 1536, step):
        for c in range(0, 1024, step):
            sh1 = 30 + ((r * 7 + c * 3) % 24)
            sh2 = 18 + ((r * 5 + c * 11) % 18)
            d.polygon([(c, r), (c + step, r), (c + step // 2, r + step // 2)], fill=(sh1, sh1 + 2, sh1 + 4, 255))
            d.polygon([(c, r + step), (c + step, r + step), (c + step // 2, r + step // 2)], fill=(sh2, sh2 + 1, sh2 + 3, 255))
            d.polygon([(c, r), (c, r + step), (c + step // 2, r + step // 2)], fill=(sh1 - 6, sh1 - 5, sh1 - 3, 255))
            d.polygon([(c + step, r), (c + step, r + step), (c + step // 2, r + step // 2)], fill=(sh2 + 8, sh2 + 9, sh2 + 11, 255))
    draw_motion_p(d, 512, 768, 380, fill=(14, 15, 18, 255), border=GOLD_BRIGHT, bw=16)
    save_tex("KFPC_Hydro_MotionP_Tex.png", im)

    # 11. Dauch Strength & Conditioning Weight Room Hero Wall Banner (clean spacing from flanking Motion P logos!)
    im = Image.new("RGBA", (2048, 512), (18, 20, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 2048, 26], fill=GOLD_BRIGHT)
    d.rectangle([0, 486, 2048, 512], fill=GOLD_BRIGHT)
    draw_motion_p(d, 195, 256, 155, fill=BLACK, border=GOLD_BRIGHT, bw=8)
    draw_motion_p(d, 1853, 256, 155, fill=BLACK, border=GOLD_BRIGHT, bw=8)
    draw_centered(d, (410, 60, 1638, 255), "BOILER UP  •  HAMMER DOWN", get_font(72, True), WHITE)
    draw_centered(d, (410, 285, 1638, 425), "DAUCH FOOTBALL STRENGTH & CONDITIONING", get_font(44, True), GOLD_BRIGHT)
    save_tex("KFPC_WeightRoom_Banner_Tex.png", im)

    # 12. Indoor FieldTurf Acceleration Lane w/ Yard Lines, Numbers & Center Motion P
    im = Image.new("RGBA", (2048, 512), (34, 96, 46, 255))
    d = ImageDraw.Draw(im)
    # Alternating mowed turf stripes
    for i in range(16):
        if i % 2 == 0:
            d.rectangle([i * 128, 0, (i + 1) * 128, 512], fill=(40, 108, 52, 255))
    d.rectangle([0, 0, 2048, 18], fill=WHITE)
    d.rectangle([0, 494, 2048, 512], fill=WHITE)
    for i, lbl in enumerate(["10", "20", "30", "40", "50", "40", "30", "20", "10"]):
        lx = 128 + i * 224
        d.line([(lx, 18), (lx, 494)], fill=WHITE, width=6)
        draw_centered(d, (lx - 45, 36, lx + 45, 96), lbl, get_font(44, True), WHITE)
        draw_centered(d, (lx - 45, 416, lx + 45, 476), lbl, get_font(44, True), WHITE)
    for hx in range(40, 2048, 45):
        d.line([(hx, 150), (hx, 168)], fill=WHITE, width=4)
        d.line([(hx, 344), (hx, 362)], fill=WHITE, width=4)
    draw_motion_p(d, 1024, 256, 150, fill=BLACK, border=GOLD_BRIGHT, bw=8)
    save_tex("KFPC_Turf_Lane_Tex.png", im)

    # 13. Locker Room Illuminated Header Graphic
    im = Image.new("RGBA", (1536, 384), (18, 20, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1520, 368], outline=GOLD_BRIGHT, width=6)
    draw_motion_p(d, 200, 192, 130, fill=BLACK, border=GOLD_BRIGHT, bw=6)
    draw_centered(d, (350, 40, 1480, 225), "PURDUE FOOTBALL", get_font(104, True), WHITE)
    draw_centered(d, (350, 230, 1480, 335), "BOILERMAKER LOCKER ROOM  •  EST. 1887", get_font(44, True), GOLD_BRIGHT)
    save_tex("KFPC_Locker_Header_Tex.png", im)

    # 14. Team Auditorium Triple-Panel Game-Film Breakdown Cinema Screen
    im = Image.new("RGBA", (1920, 640), (14, 18, 24, 255))
    d = ImageDraw.Draw(im)
    # Left panel: Tactical Offense vs Defense X's & O's diagram on dark field
    d.rectangle([20, 20, 620, 620], fill=(22, 68, 34, 255), outline=GOLD, width=4)
    for gy in range(80, 600, 85):
        d.line([(24, gy), (616, gy)], fill=(180, 210, 185, 255), width=2)
    draw_centered(d, (32, 26, 608, 74), "RED ZONE PLAYBOOK  •  3RD & 4", get_font(24, True), GOLD_BRIGHT)
    for ox, oy in [(220, 360), (260, 360), (300, 360), (340, 360), (380, 360), (300, 435), (110, 375), (500, 375)]:
        d.ellipse([ox - 14, oy - 14, ox + 14, oy + 14], outline=GOLD_BRIGHT, width=4)
    d.line([(110, 360), (110, 180), (240, 120)], fill=(255, 215, 60, 255), width=5)
    d.line([(500, 360), (500, 210), (370, 130)], fill=(255, 215, 60, 255), width=5)
    for dx, dy in [(240, 290), (300, 290), (360, 290), (200, 220), (400, 220), (120, 240), (490, 240)]:
        d.line([(dx - 11, dy - 11), (dx + 11, dy + 11)], fill=(240, 80, 70, 255), width=4)
        d.line([(dx + 11, dy - 11), (dx - 11, dy + 11)], fill=(240, 80, 70, 255), width=4)
    # Center panel: Big Ten Game Film All-22 Feed
    d.rectangle([650, 20, 1270, 620], fill=(20, 36, 26, 255), outline=GOLD_BRIGHT, width=5)
    d.rectangle([650, 20, 1270, 84], fill=(16, 18, 22, 255))
    draw_centered(d, (662, 24, 1258, 80), "ALL-22 GAME FILM  •  Q4 02:14  •  PUR 28-21", get_font(22, True), WHITE)
    draw_motion_p(d, 960, 355, 165, fill=BLACK, border=GOLD_BRIGHT, bw=6)
    # Right panel: Analytics & Telemetry
    d.rectangle([1300, 20, 1900, 620], fill=(20, 24, 32, 255), outline=GOLD, width=4)
    draw_centered(d, (1310, 34, 1890, 96), "PERFORMANCE TELEMETRY", get_font(34, True), GOLD_BRIGHT)
    stats = [("EXPLOSIVE PLAYS", "94%"), ("SPRINT PEAK", "21.8 MPH"), ("RED ZONE EFF", "88%"), ("3RD DOWN CONV", "64%"), ("TURNOVER MARGIN", "+12")]
    for i, (k, v) in enumerate(stats):
        yy = 130 + i * 90
        d.text((1340, yy), k, font=get_font(28, True), fill=WHITE)
        d.text((1700, yy), v, font=get_font(34, True), fill=GOLD_BRIGHT)
        d.rectangle([1340, yy + 46, 1850, yy + 62], fill=(42, 48, 60, 255))
        d.rectangle([1340, yy + 46, 1340 + 360 + (i % 3) * 45, yy + 62], fill=GOLD)
    save_tex("KFPC_Auditorium_Screen_Tex.png", im)

    # 15. Position Meeting Room Tactical Dry-Erase Whiteboard
    im = Image.new("RGBA", (1536, 768), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 1522, 754], outline=(160, 166, 174, 255), width=6)
    d.rectangle([14, 14, 1522, 92], fill=(24, 28, 34, 255))
    draw_centered(d, (20, 18, 1516, 88), "OFFENSIVE POSITION BRIEFING  •  PRO SPREAD CONCEPTS", get_font(40, True), GOLD_BRIGHT)
    # Left column: Passing Tree
    d.text((54, 120), "PLAY 1: MESH RAIL (VS COVER 2)", font=get_font(32, True), fill=(20, 42, 92, 255))
    d.line([(60, 440), (720, 440)], fill=(120, 128, 138, 255), width=3)
    for ox in (260, 320, 380, 440, 500):
        d.ellipse([ox - 16, 456, ox + 16, 488], outline=(24, 28, 34, 255), width=4)
    d.line([(120, 460), (120, 260), (340, 190)], fill=(20, 82, 185, 255), width=6)
    d.line([(650, 460), (650, 290), (420, 290)], fill=(195, 36, 36, 255), width=6)
    d.line([(200, 480), (440, 350), (640, 220)], fill=(26, 132, 62, 255), width=6)
    # Right column: Cleanly spaced keys (0 text overlap!)
    d.line([(768, 110), (768, 730)], fill=(185, 190, 196, 255), width=3)
    d.text((810, 120), "PROTECTION & READ PROGRESSION", font=get_font(32, True), fill=(158, 32, 32, 255))
    bullets = [
        "1. Alert weak-side safety rotation pre-snap",
        "2. Slide OL protection left; RB scans A-gap",
        "3. Primary read: Z-receiver crossing mesh",
        "4. High-low flat defender w/ wheel route",
        "5. Checkdown: Y-tight end over middle",
        "6. Tempo: 18-sec huddle break on whistle",
    ]
    for i, b in enumerate(bullets):
        d.text((820, 195 + i * 80), b, font=get_font(30, False), fill=(26, 30, 36, 255))
    save_tex("KFPC_Playbook_Whiteboard_Tex.png", im)

    # 16. Football Operations War Room Magnetic Depth Chart & Recruiting Board
    im = Image.new("RGBA", (1536, 768), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1520, 752], outline=GOLD_BRIGHT, width=5)
    d.rectangle([16, 16, 1520, 108], fill=(14, 15, 18, 255))
    draw_centered(d, (48, 22, 1488, 102), "PURDUE FOOTBALL OPERATIONS  •  DEPTH CHART & RECRUITING BOARD", get_font(32, True), GOLD_BRIGHT)
    cols = ["OFFENSE", "DEFENSE", "SPECIAL TEAMS", "2027 CLASS"]
    pos_rows = [
        ["QB: #15 / #12", "DE: #91 / #44", "K: #39 / #41", "5-STAR QB (IN)"],
        ["RB: #45 / #22", "DT: #98 / #90", "P: #30 / #47", "4-STAR OT (OH)"],
        ["WR: #0 / #8 / #9", "LB: #4 / #14 / #21", "LS: #51 / #56", "4-STAR EDGE (IL)"],
        ["TE: #86 / #82", "CB: #1 / #6 / #10", "KR: #8 / #22", "4-STAR WR (FL)"],
        ["OL: #54-#78", "S: #2 / #11 / #31", "PR: #0 / #9", "4-STAR CB (TX)"],
    ]
    for ci, ch in enumerate(cols):
        cx0 = 40 + ci * 368
        d.rectangle([cx0, 134, cx0 + 344, 190], fill=GOLD)
        draw_centered(d, (cx0, 134, cx0 + 344, 190), ch, get_font(30, True), BLACK)
        for ri, row in enumerate(pos_rows):
            ry0 = 208 + ri * 100
            d.rounded_rectangle([cx0, ry0, cx0 + 344, ry0 + 82], radius=8, fill=(36, 40, 48, 255), outline=(110, 98, 72, 255), width=2)
            draw_centered(d, (cx0 + 10, ry0 + 8, cx0 + 334, ry0 + 74), row[ci], get_font(26, True), WHITE)
    save_tex("KFPC_DepthChart_Board_Tex.png", im)

    # 17. Blake Lobby Black-and-Gold Geometric Grid Rug (populous_03_welcome_lobby.jpg!)
    im = Image.new("RGBA", (1024, 1024), (24, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1008, 1008], outline=GOLD, width=8)
    for gx in range(80, 1024, 144):
        d.line([(gx, 16), (gx, 1008)], fill=(176, 158, 118, 255), width=5)
    for gy in range(80, 1024, 144):
        d.line([(16, gy), (1008, gy)], fill=(176, 158, 118, 255), width=5)
    for gx in range(152, 1024, 288):
        d.line([(gx, 16), (gx, 1008)], fill=(86, 80, 66, 255), width=2)
    save_tex("KFPC_Lobby_Rug_Tex.png", im)

    # 18. Glowing Red Institutional '< EXIT >' Sign
    im = Image.new("RGBA", (512, 192), (18, 18, 20, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, 500, 180], radius=10, fill=(195, 22, 22, 255), outline=(235, 235, 235, 255), width=6)
    draw_centered(d, (16, 16, 496, 176), "<  EXIT  >", get_font(86, True), WHITE)
    save_tex("KFPC_Exit_Sign_Tex.png", im)

    # 19. Suite Architectural Room Plaque
    im = Image.new("RGBA", (512, 320), (30, 32, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 512, 36], fill=GOLD_BRIGHT)
    d.rectangle([0, 284, 512, 320], fill=GOLD)
    draw_centered(d, (20, 56, 492, 166), "PURDUE FOOTBALL", get_font(44, True), WHITE)
    draw_centered(d, (20, 176, 492, 256), "KOZUCH COMPLEX • KFPC", get_font(30, True), GOLD_BRIGHT)
    save_tex("KFPC_Suite_Plaque_Tex.png", im)


if __name__ == "__main__":
    main()
