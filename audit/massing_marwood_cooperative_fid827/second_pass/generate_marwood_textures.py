#!/usr/bin/env python3
"""Generate crisp bespoke packed RGBA textures for Marwood Cooperative (FID 827)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size, bold=True, serif=False):
    candidates = []
    if serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered_text(draw, text, cx, cy, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fill)


def make_gable_sign():
    """Arched reddish-brown MARWOOD serif sign + curved underline bar on warm cream stucco alpha."""
    W, H = 1200, 420
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    brown = (92, 42, 28, 255)
    shadow = (58, 26, 17, 170)

    # Curved underline ribbon arc
    cx, cy = W / 2.0, 1425.0
    r_outer, r_inner = 1170.0, 1134.0
    pts_top, pts_bot = [], []
    for i in range(61):
        ang = math.radians(-25.0 + 50.0 * (i / 60.0))
        pts_top.append((cx + r_outer * math.sin(ang), cy - r_outer * math.cos(ang)))
        pts_bot.append((cx + r_inner * math.sin(ang), cy - r_inner * math.cos(ang)))
    draw.polygon(pts_top + list(reversed(pts_bot)), fill=brown)

    # Arched serif letters "MARWOOD"
    word = "MARWOOD"
    fnt = load_font(126, bold=True, serif=True)
    r_text = 1255.0
    angles = [-21.5, -14.3, -7.2, 0.0, 7.2, 14.3, 21.5]
    for ch, deg in zip(word, angles):
        tile = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        draw_centered_text(td, ch, 114, 114, fnt, shadow)
        draw_centered_text(td, ch, 110, 110, fnt, brown)
        rot = tile.rotate(-deg, resample=Image.BICUBIC, expand=True)
        rad = math.radians(deg)
        px = cx + r_text * math.sin(rad) - rot.width / 2
        py = cy - r_text * math.cos(rad) - rot.height / 2
        img.alpha_composite(rot, (int(round(px)), int(round(py))))

    img.save(OUT_DIR / "marwood_gable_sign.png")


def make_front_plaque():
    W, H = 640, 480
    img = Image.new("RGBA", (W, H), (28, 24, 21, 255))
    d = ImageDraw.Draw(img)
    gold = (206, 172, 102, 255)
    d.rectangle([14, 14, W - 14, H - 14], outline=gold, width=6)
    d.rectangle([28, 28, W - 28, H - 28], outline=(138, 114, 68, 255), width=2)
    for bx, by in [(42, 42), (W - 42, 42), (42, H - 42), (W - 42, H - 42)]:
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=gold)
    draw_centered_text(d, "MARWOOD", W / 2, 118, load_font(62, True, True), gold)
    draw_centered_text(d, "COOPERATIVE", W / 2, 190, load_font(42, True, True), (235, 222, 195, 255))
    d.line([110, 238, W - 110, 238], fill=gold, width=3)
    draw_centered_text(d, "FOUNDED 1936", W / 2, 286, load_font(34, True, True), gold)
    draw_centered_text(d, "136 LITTLETON STREET", W / 2, 348, load_font(28, False, False), (225, 218, 204, 255))
    draw_centered_text(d, "WEST LAFAYETTE, INDIANA", W / 2, 395, load_font(24, False, False), (195, 188, 172, 255))
    img.save(OUT_DIR / "marwood_front_plaque.png")


def make_us_flag():
    W, H = 1024, 540
    img = Image.new("RGBA", (W, H), (242, 240, 236, 255))
    d = ImageDraw.Draw(img)
    red = (176, 30, 44, 255)
    blue = (24, 46, 98, 255)
    stripe_h = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([0, int(i * stripe_h), W, int((i + 1) * stripe_h) + 1], fill=red)
    cw, ch = int(W * 0.40), int(7 * stripe_h)
    d.rectangle([0, 0, cw, ch], fill=blue)
    for row in range(9):
        cols = 6 if row % 2 == 0 else 5
        y = (row + 0.85) * (ch / 9.8)
        for col in range(cols):
            x = (col + (0.65 if row % 2 == 0 else 1.15)) * (cw / 6.3)
            r = 7.2
            pts = []
            for k in range(10):
                ang = math.radians(-90 + k * 36)
                rr = r if k % 2 == 0 else r * 0.42
                pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
            d.polygon(pts, fill=(246, 246, 244, 255))
    img.save(OUT_DIR / "us_flag_texture.png")


def make_crest_banner():
    W, H = 800, 1000
    img = Image.new("RGBA", (W, H), (242, 236, 224, 255))
    d = ImageDraw.Draw(img)
    dark = (42, 30, 24, 255)
    crimson = (162, 34, 38, 255)
    gold = (198, 156, 72, 255)
    d.rectangle([18, 18, W - 18, H - 18], outline=dark, width=10)
    d.rectangle([36, 36, W - 36, H - 36], outline=gold, width=4)
    # Red heraldic shield in center
    shield = [(240, 240), (560, 240), (560, 500), (400, 625), (240, 500)]
    d.polygon(shield, fill=crimson, outline=gold, width=8)
    draw_centered_text(d, "MW", W / 2, 405, load_font(120, True, True), (248, 244, 236, 255))
    draw_centered_text(d, "PU", W / 2, 540, load_font(44, True, True), gold)
    draw_centered_text(d, "MARWOOD", W / 2, 132, load_font(82, True, True), dark)
    draw_centered_text(d, "COOPERATIVE", W / 2, 706, load_font(62, True, True), dark)
    d.line([130, 765, W - 130, 765], fill=gold, width=5)
    draw_centered_text(d, "ACADEMICS  •  ATHLETICS  •  BROTHERHOOD", W / 2, 822, load_font(26, True, False), crimson)
    draw_centered_text(d, "EST. 1936  •  136 LITTLETON ST.", W / 2, 885, load_font(30, True, True), dark)
    img.save(OUT_DIR / "marwood_crest_banner.png")


def make_composite_board():
    W, H = 1200, 800
    img = Image.new("RGBA", (W, H), (36, 26, 21, 255))
    d = ImageDraw.Draw(img)
    gold = (206, 168, 90, 255)
    cream = (238, 230, 214, 255)
    d.rectangle([16, 16, W - 16, H - 16], outline=gold, width=5)
    draw_centered_text(d, "MARWOOD COOPERATIVE  •  PURDUE UNIVERSITY", W / 2, 68, load_font(36, True, True), gold)
    draw_centered_text(d, "2025 – 2026 HOUSE COMPOSITE  •  EST. 1936", W / 2, 114, load_font(24, False, True), cream)
    # 3 rows x 8 portrait ovals (24 brothers)
    bg_cols = [(72, 84, 102), (82, 76, 68), (64, 78, 86), (90, 80, 72)]
    skin_cols = [(222, 184, 152), (205, 162, 130), (176, 132, 100), (232, 198, 170)]
    suit_cols = [(34, 40, 56), (44, 38, 34), (28, 34, 46), (52, 46, 42)]
    idx = 0
    for r in range(3):
        for c in range(8):
            cx = 115 + c * 138
            cy = 245 + r * 195
            pw, ph = 92, 118
            d.rectangle([cx - pw // 2, cy - ph // 2, cx + pw // 2, cy + ph // 2],
                        fill=bg_cols[idx % 4] + (255,), outline=gold, width=2)
            # Shoulders & head silhouette
            d.pieslice([cx - 38, cy + 8, cx + 38, cy + 78], 180, 360, fill=suit_cols[idx % 4] + (255,))
            d.ellipse([cx - 20, cy - 36, cx + 20, cy + 12], fill=skin_cols[idx % 4] + (255,))
            d.pieslice([cx - 21, cy - 38, cx + 21, cy - 8], 180, 360, fill=(48 + (idx * 17) % 50, 34 + (idx * 13) % 35, 24, 255))
            d.rectangle([cx - 40, cy + 68, cx + 40, cy + 84], fill=(22, 16, 14, 255))
            d.line([cx - 32, cy + 76, cx + 32, cy + 76], fill=gold, width=2)
            idx += 1
    img.save(OUT_DIR / "marwood_composite_board.png")


def make_duty_roster():
    W, H = 900, 700
    img = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    navy = (28, 44, 78, 255)
    d.rectangle([0, 0, W, 92], fill=navy)
    draw_centered_text(d, "MARWOOD WEEKLY HOUSE DUTY ROSTER", W / 2, 46, load_font(34, True, False), (248, 232, 178, 255))
    cols = ["DAY", "DINNER COOK", "DISH CREW", "COMMONS"]
    col_x = [26, 160, 410, 650, 874]
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    cooks = ["Miller / Brooks", "Patel / Chen", "O'Connor / Cole", "Grant / Hayes", "Foster / Reid", "Open Brunch", "House Dinner"]
    dishes = ["Keller / Price", "Davis / Moore", "Bennett / Ross", "Kim / Alvarez", "Turner / Shaw", "Team A", "All House"]
    commons = ["Living Rm", "Dining Hall", "Rec / Pool", "Kitchen Deep", "Front Porch", "Yard / Lawn", "Study Hall"]
    f_hdr = load_font(22, True, False)
    f_row = load_font(21, False, False)
    d.rectangle([26, 110, 874, 158], fill=(220, 226, 236, 255), outline=navy, width=2)
    for i, htxt in enumerate(cols):
        draw_centered_text(d, htxt, (col_x[i] + col_x[i + 1]) / 2, 134, f_hdr, navy)
    for r, day in enumerate(days):
        y0 = 158 + r * 72
        bg = (252, 252, 254, 255) if r % 2 == 0 else (238, 242, 248, 255)
        d.rectangle([26, y0, 874, y0 + 72], fill=bg, outline=(180, 190, 205, 255), width=2)
        vals = [day, cooks[r], dishes[r], commons[r]]
        for i, val in enumerate(vals):
            clr = (158, 34, 34, 255) if i == 0 else (34, 40, 52, 255)
            draw_centered_text(d, val, (col_x[i] + col_x[i + 1]) / 2, y0 + 36, f_hdr if i == 0 else f_row, clr)
    for cx in col_x:
        d.line([cx, 110, cx, 158 + 7 * 72], fill=navy, width=2)
    img.save(OUT_DIR / "marwood_duty_roster.png")


def make_study_whiteboard():
    W, H = 1200, 700
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=(160, 168, 178, 255), width=6)
    blue = (24, 72, 154, 255)
    red = (178, 38, 42, 255)
    green = (26, 116, 62, 255)
    black = (36, 40, 48, 255)
    d.text((54, 42), "ME 300 THERMODYNAMICS  &  MA 266 ODE REVIEW", font=load_font(34, True), fill=blue)
    d.line([54, 92, 920, 92], fill=blue, width=3)
    d.text((64, 128), "1) First Law (Open System):  dE/dt = Q_dot - W_dot + m_dot(h1 - h2)", font=load_font(26, False), fill=black)
    d.text((64, 182), "2) Characteristic Eq:  r^2 + 4r + 13 = 0  =>  r = -2 +/- 3i", font=load_font(26, False), fill=black)
    d.text((64, 236), "3) General Solution:   y(t) = e^(-2t) [ C1 cos(3t) + C2 sin(3t) ]", font=load_font(26, False), fill=green)
    # Sketch damped oscillation curve on right
    d.line([680, 560, 1130, 560], fill=black, width=3)
    d.line([700, 320, 700, 610], fill=black, width=3)
    pts = []
    for k in range(120):
        t = k / 25.0
        px = 700 + k * 3.4
        py = 460 - 115 * math.exp(-0.42 * t) * math.cos(2.7 * t)
        pts.append((px, py))
    d.line(pts, fill=red, width=4)
    # Beam free-body diagram bottom left
    d.rectangle([90, 430, 540, 456], fill=(215, 224, 238, 255), outline=blue, width=3)
    d.polygon([(95, 456), (74, 495), (116, 495)], outline=black, width=3)
    d.ellipse([518, 456, 542, 480], outline=black, width=3)
    d.line([315, 345, 315, 425], fill=red, width=5)
    d.polygon([(315, 430), (303, 408), (327, 408)], fill=red)
    d.text((332, 354), "P = 12 kN", font=load_font(24, True), fill=red)
    d.text((64, 632), "EXAM STUDY SESSION: THURS 7:30 PM — DINING HALL", font=load_font(25, True), fill=red)
    img.save(OUT_DIR / "marwood_study_whiteboard.png")


def make_cad_monitor():
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (20, 24, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 44], fill=(32, 38, 52, 255))
    d.text((20, 10), "Purdue CAD Studio  —  truss_bridge_rev4.step", font=load_font(20, True), fill=(210, 222, 242, 255))
    d.rectangle([16, 58, 240, H - 18], fill=(26, 31, 42, 255), outline=(52, 62, 82, 255), width=2)
    d.rectangle([254, 58, W - 18, H - 18], fill=(16, 20, 28, 255), outline=(52, 62, 82, 255), width=2)
    # Grid in viewport
    for gx in range(280, W - 20, 48):
        d.line([gx, 60, gx, H - 20], fill=(28, 36, 48, 255), width=1)
    for gy in range(80, H - 20, 48):
        d.line([256, gy, W - 20, gy], fill=(28, 36, 48, 255), width=1)
    # Isometric cyan truss wireframe
    nodes = [(340, 440), (490, 440), (640, 440), (790, 440), (940, 440),
             (415, 290), (565, 290), (715, 290), (865, 290)]
    edges = [(0,1),(1,2),(2,3),(3,4),(5,6),(6,7),(7,8),(0,5),(5,1),(1,6),(6,2),(2,7),(7,3),(3,8),(8,4)]
    for a, b in edges:
        d.line([nodes[a], nodes[b]], fill=(72, 206, 245, 255), width=4)
    for nx, ny in nodes:
        d.ellipse([nx - 7, ny - 7, nx + 7, ny + 7], fill=(242, 194, 72, 255))
    # Sidebar properties
    for k, line in enumerate(["Assembly Tree", "  + Main Truss", "  + Deck Plate", "  + Gusset Bolts", "FEA Max Stress:", "  142.8 MPa (OK)", "Factor of Safety:", "  2.45"]):
        clr = (118, 232, 152, 255) if "OK" in line or "2.45" in line else (186, 198, 218, 255)
        d.text((30, 84 + k * 42), line, font=load_font(18, k == 0), fill=clr)
    img.save(OUT_DIR / "marwood_cad_monitor.png")


def make_tv_purdue():
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (206, 184, 136, 255)
    # Court hardwood top view perspective backdrop
    d.rectangle([0, 0, W, H], fill=(176, 136, 86, 255))
    d.rectangle([38, 34, W - 38, H - 122], outline=(248, 248, 248, 255), width=6)
    d.line([W // 2, 34, W // 2, H - 122], fill=(248, 248, 248, 255), width=5)
    d.ellipse([W // 2 - 86, 158, W // 2 + 86, 330], fill=(24, 24, 26, 255), outline=gold, width=6)
    draw_centered_text(d, "P", W / 2, 244, load_font(96, True, False), gold)
    # Scoreboard bar at bottom
    d.rectangle([0, H - 110, W, H], fill=(18, 18, 20, 255))
    d.rectangle([28, H - 94, 410, H - 16], fill=gold)
    draw_centered_text(d, "PURDUE  84", 219, H - 55, load_font(44, True), (18, 18, 20, 255))
    d.rectangle([430, H - 94, 720, H - 16], fill=(142, 24, 30, 255))
    draw_centered_text(d, "IU  68", 575, H - 55, load_font(44, True), (248, 248, 248, 255))
    draw_centered_text(d, "2ND  02:14", 868, H - 55, load_font(34, True), gold)
    img.save(OUT_DIR / "marwood_tv_purdue.png")


def make_tudor_rug():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (112, 30, 32, 255))
    d = ImageDraw.Draw(img)
    cream = (224, 208, 178, 255)
    gold = (186, 146, 74, 255)
    navy = (32, 46, 62, 255)
    forest = (38, 68, 52, 255)
    d.rectangle([24, 24, W - 24, H - 24], outline=cream, width=18)
    d.rectangle([58, 58, W - 58, H - 58], outline=navy, width=32)
    d.rectangle([98, 98, W - 98, H - 98], outline=gold, width=14)
    d.rectangle([136, 136, W - 136, H - 136], outline=cream, width=8)
    # Border diamonds
    for k in range(16):
        t = 76 + k * 58
        for (px, py) in [(t, 74), (t, H - 74), (74, t), (W - 74, t)]:
            d.polygon([(px, py - 12), (px + 12, py), (px, py + 12), (px - 12, py)], fill=gold)
    # Center medallion
    cx, cy = W // 2, H // 2
    d.polygon([(cx, cy - 230), (cx + 190, cy), (cx, cy + 230), (cx - 190, cy)], fill=navy, outline=gold, width=10)
    d.polygon([(cx, cy - 150), (cx + 122, cy), (cx, cy + 150), (cx - 122, cy)], fill=forest, outline=cream, width=7)
    d.polygon([(cx, cy - 75), (cx + 62, cy), (cx, cy + 75), (cx - 62, cy)], fill=gold, outline=cream, width=4)
    img.save(OUT_DIR / "marwood_tudor_rug.png")


def make_purdue_art():
    W, H = 900, 650
    img = Image.new("RGBA", (W, H), (236, 226, 206, 255))
    d = ImageDraw.Draw(img)
    gold = (194, 154, 78, 255)
    dark = (34, 30, 28, 255)
    brick = (148, 66, 46, 255)
    d.rectangle([22, 22, W - 22, H - 22], outline=dark, width=8)
    d.rectangle([38, 38, W - 38, H - 38], outline=gold, width=3)
    # Sunset sky + Purdue Bell Tower silhouette
    d.rectangle([66, 66, W - 66, 470], fill=(224, 186, 132, 255))
    d.ellipse([580, 108, 720, 248], fill=(246, 226, 174, 255))
    d.rectangle([404, 128, 496, 470], fill=brick, outline=dark, width=3)
    d.polygon([(396, 130), (450, 80), (504, 130)], fill=dark)
    d.ellipse([424, 168, 476, 220], fill=(244, 238, 222, 255), outline=gold, width=4)
    d.rectangle([66, 444, W - 66, 470], fill=(64, 88, 56, 255))
    draw_centered_text(d, "PURDUE UNIVERSITY  •  BOILER UP", W / 2, 528, load_font(38, True, True), dark)
    draw_centered_text(d, "WEST LAFAYETTE, INDIANA  •  EST. 1869", W / 2, 578, load_font(24, False, True), (108, 62, 42, 255))
    img.save(OUT_DIR / "marwood_purdue_art.png")


def make_dorm_poster():
    W, H = 800, 1000
    img = Image.new("RGBA", (W, H), (28, 32, 40, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 174, 96, 255)
    cream = (242, 234, 218, 255)
    d.rectangle([24, 24, W - 24, H - 24], outline=gold, width=8)
    draw_centered_text(d, "MARWOOD", W / 2, 150, load_font(96, True, True), gold)
    draw_centered_text(d, "COOPERATIVE", W / 2, 245, load_font(54, True, True), cream)
    d.line([120, 308, W - 120, 308], fill=gold, width=4)
    # Stylized trophy cup
    d.polygon([(300, 380), (500, 380), (465, 560), (335, 560)], fill=gold)
    d.rectangle([380, 560, 420, 650], fill=gold)
    d.rectangle([320, 650, 480, 690], fill=gold)
    draw_centered_text(d, "INTRAMURAL", W / 2, 770, load_font(56, True, False), cream)
    draw_centered_text(d, "CHAMPIONS", W / 2, 840, load_font(56, True, False), gold)
    draw_centered_text(d, "136 LITTLETON ST.  •  EST. 1936", W / 2, 916, load_font(28, False, False), (195, 190, 180, 255))
    img.save(OUT_DIR / "marwood_dorm_poster.png")


if __name__ == "__main__":
    make_gable_sign()
    make_front_plaque()
    make_us_flag()
    make_crest_banner()
    make_composite_board()
    make_duty_roster()
    make_study_whiteboard()
    make_cad_monitor()
    make_tv_purdue()
    make_tudor_rug()
    make_purdue_art()
    make_dorm_poster()
    print(f"Generated {len(list(OUT_DIR.glob('*.png')))} textures in {OUT_DIR}")
