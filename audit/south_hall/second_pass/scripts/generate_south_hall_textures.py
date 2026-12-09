"""Generate 16 museum-grade TrueType RGBA textures for Rank 191: Purdue South Hall (`south_hall`)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.abspath("audit/south_hall/second_pass/textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True, italic=False):
    if italic:
        cands = ["/mnt/c/Windows/Fonts/georgiaz.ttf",
                 "/mnt/c/Windows/Fonts/arialbi.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/mnt/c/Windows/Fonts/arialbd.ttf"]
    elif bold:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                 "/mnt/c/Windows/Fonts/arialbd.ttf"]
    else:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                 "/mnt/c/Windows/Fonts/arial.ttf"]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x0 + (x1 - x0 - tw) / 2 - bb[0], y0 + (y1 - y0 - th) / 2 - bb[1]), text, font=font, fill=fill)


def draw_motion_p(draw, cx, cy, scale, fill=(16, 18, 22, 255), border=(206, 184, 136, 255), bw=6):
    def pt(x, y):
        return (cx + x * scale, cy + y * scale)
    bowl_arc = []
    for k in range(21):
        ang = math.radians(82.0 - k * (168.0 / 20.0))
        dy = 0.43 * math.sin(ang)
        dx = 0.49 * math.cos(ang) - 0.16 * dy
        bowl_arc.append(pt(0.32 + dx, -0.29 + dy))
    outer = [pt(-0.80, 0.72), pt(-0.02, 0.72), pt(0.06, 0.44), pt(-0.18, 0.44),
             pt(-0.08, 0.14), pt(0.28, 0.14)] + bowl_arc + [
             pt(-0.46, -0.72), pt(-0.56, -0.44), pt(-0.34, -0.44), pt(-0.62, 0.44), pt(-0.86, 0.44)]
    hole = [pt(-0.02, -0.14), pt(0.28, -0.14), pt(0.38, -0.20), pt(0.42, -0.30),
            pt(0.38, -0.40), pt(0.28, -0.44), pt(0.08, -0.44)]
    draw.polygon(outer, fill=border, outline=border)
    for i in range(len(outer)):
        draw.line([outer[i], outer[(i + 1) % len(outer)]], fill=border, width=bw)
    inner = [((px - cx) * 0.92 + cx, (py - cy) * 0.92 + cy) for px, py in outer]
    draw.polygon(inner, fill=fill)
    draw.polygon(hole, fill=border)


def save_tex(name, img):
    p = os.path.join(OUT_DIR, name)
    img.convert("RGBA").save(p)
    print(f"  TEX {name:32s} {img.size[0]}x{img.size[1]}")


def main():
    GOLD = (206, 184, 136, 255)
    GOLD_HI = (226, 200, 140, 255)
    CHAR = (20, 22, 26, 255)
    BLACK = (12, 13, 16, 255)
    WHITE = (246, 246, 242, 255)
    SAGE = (118, 174, 148, 255)
    FOREST = (28, 86, 56, 255)

    # 1. Exterior Main Canopy Sign (Transparent RGBA decal over bronze canopy fascia!)
    im = Image.new("RGBA", (1536, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, (60, 18, 1476, 152), "SOUTH HALL", get_font(106, True), (235, 228, 212, 255))
    draw_centered(d, (60, 158, 1476, 232), "201 NORTH MACARTHUR DRIVE  •  PURDUE UNIVERSITY", get_font(38, True), GOLD_HI)
    save_tex("SH_Ext_Main_Sign.png", im)

    # 2. Exterior Data Mine Wing Entrance Sign (Transparent RGBA decal!)
    im = Image.new("RGBA", (1536, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, (60, 22, 1476, 148), "THE DATA MINE", get_font(96, True), GOLD_HI)
    draw_centered(d, (60, 156, 1476, 230), "SOUTH HALL LEARNING COMMUNITY HUB", get_font(40, True), WHITE)
    save_tex("SH_Ext_DataMine_Sign.png", im)

    # 3. 3D Faceted Sage-Green Geometric Tile for 24-Hr Front Desk (exact match to purdue_southhall_mainfloor_2026.jpg!)
    im = Image.new("RGBA", (1024, 512), SAGE)
    d = ImageDraw.Draw(im)
    r_hex = 56
    dx = int(r_hex * 1.5)
    dy = int(r_hex * math.sqrt(3))
    for col in range(-1, 1024 // dx + 3):
        for row in range(-1, 512 // dy + 3):
            cx = col * dx
            cy = row * dy + (dy // 2 if col % 2 else 0)
            pts = [(cx + r_hex * math.cos(math.radians(60 * k)),
                    cy + r_hex * math.sin(math.radians(60 * k))) for k in range(6)]
            # 3D sculpted shaded facets inside each hexagon!
            d.polygon([pts[0], pts[1], pts[2], (cx, cy)], fill=(138, 194, 168, 255))
            d.polygon([pts[2], pts[3], pts[4], (cx, cy)], fill=(104, 160, 134, 255))
            d.polygon([pts[4], pts[5], pts[0], (cx, cy)], fill=(122, 178, 152, 255))
            d.line(pts + [pts[0]], fill=(86, 136, 114, 255), width=3)
    save_tex("SH_FrontDesk_SageTile.png", im)

    # 4. Lobby 24-Hr Front Desk Wall Digital Welcome Display (mounted on coffered oak wall!)
    im = Image.new("RGBA", (1280, 720), (18, 22, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 1260, 700], outline=GOLD_HI, width=5)
    draw_motion_p(d, 170, 180, 95, fill=BLACK, border=GOLD_HI, bw=5)
    draw_centered(d, (280, 70, 1220, 195), "WELCOME TO SOUTH HALL", get_font(62, True), WHITE)
    draw_centered(d, (280, 195, 1220, 265), "PURDUE UNIVERSITY RESIDENCES  •  EST. 2026", get_font(32, True), GOLD_HI)
    d.rectangle([60, 295, 1220, 302], fill=GOLD)
    rows = [
        ("24/7 SMART PARCEL LOCKERS", "MAIN LOBBY EAST ALCOVE"),
        ("THE DATA MINE LABS 101-109", "WEST & CENTRAL PODIUM WING"),
        ("SUSHI BOSS RETAIL DINING", "OPEN DAILY 11:00 AM - 10:00 PM"),
        ("HILLENBRAND DINING LINK", "NORTH CORRIDOR CONNECTOR"),
    ]
    for i, (a, b) in enumerate(rows):
        yy = 340 + i * 82
        d.rounded_rectangle([70, yy, 1210, yy + 64], radius=10, fill=(32, 38, 46, 255), outline=(92, 128, 110, 255), width=2)
        d.text((100, yy + 16), a, font=get_font(28, True), fill=GOLD_HI)
        d.text((660, yy + 18), b, font=get_font(25, False), fill=WHITE)
    save_tex("SH_Lobby_TV_Welcome.png", im)

    # 5. Sushi Boss Deep Forest-Green Glossy Subway Tile Logo Wall (exact match to purdue_southhall_mainfloor_2026.jpg!)
    im = Image.new("RGBA", (1024, 1024), FOREST)
    d = ImageDraw.Draw(im)
    for gy in range(0, 1024, 64):
        d.line([(0, gy), (1024, gy)], fill=(18, 56, 36, 255), width=3)
        off = 64 if (gy // 64) % 2 else 0
        for gx in range(off, 1024, 128):
            d.line([(gx, gy), (gx, gy + 64)], fill=(18, 56, 36, 255), width=3)
    draw_centered(d, (60, 220, 964, 470), "Sushi Boss", get_font(138, True, italic=True), WHITE)
    d.rectangle([200, 495, 824, 505], fill=(165, 220, 185, 255))
    draw_centered(d, (60, 535, 964, 640), "ROLL YOUR OWN  •  POKE BOWLS  •  BOBA", get_font(38, True), (220, 245, 228, 255))
    save_tex("SH_SushiBoss_Sign.png", im)

    # 6. Sushi Boss Overhead Menu Board
    im = Image.new("RGBA", (1536, 512), (20, 44, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1520, 496], outline=(145, 204, 168, 255), width=5)
    cols = [
        ("SIGNATURE ROLLS", ["BOILERMAKER CRUNCH  $9.95", "SPICY TUNA TEMPURA  $10.45", "SALMON AVOCADO  $9.75", "VEGGIE GARDEN ROLL  $8.50"]),
        ("BUILD YOUR OWN", ["1. PICK WRAP: NORI / SOY / BOWL", "2. PROTEIN: SALMON / TUNA / TOFU", "3. FRESH TOPPINGS & CRUNCH", "4. HOUSE SAUCES & SPICY MAYO"]),
        ("DRINKS & SIDES", ["BROWN SUGAR BOBA TEA  $5.50", "MATCHA GREEN LATTE  $5.25", "MISO SOUP & EDAMAME  $4.25", "SEAWEED SALAD CUP  $4.50"]),
    ]
    for ci, (hdr, items) in enumerate(cols):
        x0 = 42 + ci * 492
        d.rectangle([x0, 40, x0 + 468, 108], fill=(38, 108, 68, 255))
        draw_centered(d, (x0, 40, x0 + 468, 108), hdr, get_font(34, True), WHITE)
        for ri, it in enumerate(items):
            d.text((x0 + 14, 138 + ri * 82), it, font=get_font(25, False), fill=(236, 244, 238, 255))
    save_tex("SH_SushiBoss_Menu.png", im)

    # 7. The Data Mine Learning Community Hub Wall Banner
    im = Image.new("RGBA", (1536, 512), (16, 18, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 1518, 494], outline=GOLD_HI, width=6)
    draw_motion_p(d, 195, 256, 145, fill=BLACK, border=GOLD_HI, bw=7)
    draw_centered(d, (370, 62, 1470, 225), "THE DATA MINE", get_font(104, True), GOLD_HI)
    draw_centered(d, (370, 238, 1470, 340), "CORPORATE PARTNERS LEARNING LAB", get_font(46, True), WHITE)
    draw_centered(d, (370, 355, 1470, 445), "PURDUE UNIVERSITY  •  SOUTH HALL", get_font(34, True), (175, 185, 195, 255))
    save_tex("SH_DataMine_Banner.png", im)

    # 8. Data Mine Corporate Partner Dry-Erase Whiteboard
    im = Image.new("RGBA", (1536, 768), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 1522, 754], outline=(160, 166, 174, 255), width=6)
    d.rectangle([14, 14, 1522, 92], fill=(22, 26, 32, 255))
    draw_centered(d, (30, 18, 1506, 88), "THE DATA MINE  •  TDM 201 CORPORATE PARTNER SPRINT", get_font(38, True), GOLD_HI)
    d.text((54, 120), "MODEL PIPELINE & TELEMETRY", font=get_font(30, True), fill=(20, 56, 118, 255))
    # Clean scatter / trend chart
    d.line([(80, 640), (700, 640)], fill=CHAR, width=4)
    d.line([(80, 190), (80, 640)], fill=CHAR, width=4)
    pts = [(130, 580), (210, 520), (290, 465), (370, 395), (460, 330), (560, 275), (650, 225)]
    d.line(pts, fill=(28, 128, 72, 255), width=6)
    for px, py in pts:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(195, 42, 42, 255))
    d.line([(768, 110), (768, 728)], fill=(185, 190, 196, 255), width=3)
    d.text((810, 120), "WEEK 10 DELIVERABLES", font=get_font(30, True), fill=(158, 36, 36, 255))
    bullets = [
        "1. Ingest Parquet dataset -> Spark SQL",
        "2. Feature engineering & cross-validation",
        "3. Train XGBoost & PyTorch baseline",
        "4. Build interactive Streamlit dashboard",
        "5. Mentor review Fri 2:30 PM (Lab 104)",
    ]
    for i, b in enumerate(bullets):
        d.text((818, 195 + i * 94), b, font=get_font(28, False), fill=CHAR)
    save_tex("SH_DataMine_Whiteboard.png", im)

    # 9. Data Science Lab Display Screen (Dark-mode Python/Dashboard UI)
    im = Image.new("RGBA", (1280, 720), (16, 22, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1264, 704], outline=(82, 138, 185, 255), width=4)
    d.rectangle([16, 16, 1264, 78], fill=(24, 34, 48, 255))
    draw_centered(d, (24, 20, 1256, 74), "PURDUE DATA MINE  •  JUPYTERLAB ANALYTICS CLUSTER", get_font(30, True), GOLD_HI)
    d.rectangle([38, 102, 620, 678], fill=(22, 28, 38, 255), outline=(65, 80, 102, 255), width=2)
    code_lines = [
        "import pandas as pd, torch",
        "df = pd.read_parquet('campus_iot.pq')",
        "X_tr, X_te = split_time(df, 0.8)",
        "model = TransformerNet(d=128)",
        "loss = train_epochs(model, X_tr)",
        "# Val R2 = 0.964 | RMSE = 0.041",
    ]
    for i, ln in enumerate(code_lines):
        d.text((58, 130 + i * 82), ln, font=get_font(26, False), fill=(140, 224, 178, 255) if i == 5 else WHITE)
    d.rectangle([648, 102, 1242, 678], fill=(22, 28, 38, 255), outline=(65, 80, 102, 255), width=2)
    for bi, h in enumerate([160, 240, 310, 280, 390, 440]):
        bx = 688 + bi * 86
        d.rectangle([bx, 620 - h, bx + 54, 620], fill=GOLD_HI if bi % 2 == 0 else (76, 168, 214, 255))
    save_tex("SH_DataMine_Screen.png", im)

    # 10. Automated 24/7 Smart Parcel Locker Touchscreen UI
    im = Image.new("RGBA", (768, 512), (20, 24, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 754, 498], outline=GOLD_HI, width=5)
    draw_centered(d, (30, 36, 738, 130), "PURDUE SMART LOCKERS", get_font(44, True), GOLD_HI)
    draw_centered(d, (30, 135, 738, 200), "SOUTH HALL & HILLENBRAND 24/7 PICKUP", get_font(26, True), WHITE)
    d.rounded_rectangle([130, 240, 638, 355], radius=16, fill=(38, 126, 82, 255), outline=WHITE, width=3)
    draw_centered(d, (130, 240, 638, 355), "SCAN PURDUE ID OR PIN", get_font(34, True), WHITE)
    draw_centered(d, (30, 390, 738, 465), "OPEN 24 HOURS  •  ASSISTANCE AT FRONT DESK", get_font(24, False), (190, 198, 208, 255))
    save_tex("SH_Parcel_Locker_Screen.png", im)

    # 11. Central First-Floor Student Laundry Sign (generous padding!)
    im = Image.new("RGBA", (1280, 384), (22, 26, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 1262, 366], outline=GOLD_HI, width=6)
    draw_centered(d, (60, 42, 1220, 170), "SOUTH HALL CENTRAL LAUNDRY", get_font(58, True), WHITE)
    draw_centered(d, (60, 186, 1220, 265), "BOILEREXPRESS  •  MOBILE APP  •  HIGH-EFFICIENCY", get_font(32, True), GOLD_HI)
    draw_centered(d, (60, 275, 1220, 340), "PLEASE USE HE DETERGENT ONLY  •  CLEAR LINT TRAPS", get_font(24, False), (200, 206, 214, 255))
    save_tex("SH_Laundry_Sign.png", im)

    # 12. Game & Esports Lounge Screen
    im = Image.new("RGBA", (1280, 720), (14, 18, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 1262, 702], outline=GOLD_HI, width=5)
    d.rectangle([18, 18, 1262, 110], fill=(24, 28, 38, 255))
    draw_centered(d, (30, 24, 1250, 104), "SOUTH HALL ESPORTS & GAME LOUNGE  •  BOILER UP!", get_font(36, True), GOLD_HI)
    draw_motion_p(d, 640, 380, 175, fill=BLACK, border=GOLD_HI, bw=8)
    d.rectangle([80, 560, 1200, 650], fill=(28, 36, 52, 255), outline=GOLD, width=3)
    draw_centered(d, (90, 568, 1190, 642), "PURDUE 84   •   FINAL   •   MACKEY ARENA LIVE", get_font(40, True), WHITE)
    save_tex("SH_Esports_Screen.png", im)

    # 13. North Dining Link Wayfinding Sign (crisp graphical gold arrow polygon — zero ASCII '->'!)
    im = Image.new("RGBA", (1280, 320), (22, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 1266, 306], outline=GOLD_HI, width=5)
    draw_centered(d, (40, 36, 1080, 162), "HILLENBRAND DINING COURT", get_font(56, True), WHITE)
    # Graphical right-pointing gold arrow at x=1090..1215, y=99
    d.polygon([(1085, 86), (1162, 86), (1162, 62), (1216, 99), (1162, 136), (1162, 112), (1085, 112)], fill=GOLD_HI)
    draw_centered(d, (40, 172, 1240, 272), "SOUTH HALL NORTH DINING LINK  •  800 SEATS", get_font(36, True), GOLD_HI)
    save_tex("SH_Hillenbrand_Link_Sign.png", im)

    # 14. Framed Purdue Residential Heritage Wall Art
    im = Image.new("RGBA", (1024, 1024), (20, 22, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 996, 996], outline=GOLD_HI, width=6)
    draw_motion_p(d, 512, 290, 175, fill=BLACK, border=GOLD_HI, bw=7)
    draw_centered(d, (60, 485, 964, 595), "PURDUE UNIVERSITY", get_font(66, True), WHITE)
    d.rectangle([160, 615, 864, 622], fill=GOLD)
    draw_centered(d, (60, 650, 964, 745), "SOUTH HALL  •  THE DATA MINE", get_font(44, True), GOLD_HI)
    draw_centered(d, (60, 765, 964, 845), "WEST LAFAYETTE, INDIANA  •  EST. 1869", get_font(32, False), (205, 210, 218, 255))
    save_tex("SH_Heritage_Art.png", im)

    # 15. Glowing Institutional 'EXIT' Sign
    im = Image.new("RGBA", (512, 192), (18, 18, 20, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, 500, 180], radius=10, fill=(195, 22, 22, 255), outline=(238, 238, 238, 255), width=6)
    draw_centered(d, (16, 16, 496, 176), "EXIT", get_font(96, True), WHITE)
    save_tex("SH_Exit_Sign.png", im)

    # 16. Suite & Room Architectural Plaque
    im = Image.new("RGBA", (512, 320), (28, 32, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 512, 34], fill=GOLD_HI)
    d.rectangle([0, 286, 512, 320], fill=GOLD)
    draw_centered(d, (24, 58, 488, 166), "SOUTH HALL", get_font(54, True), WHITE)
    draw_centered(d, (24, 178, 488, 256), "PURDUE RESIDENCES", get_font(32, True), GOLD_HI)
    save_tex("SH_Room_Plaque.png", im)

    # 17. Deep Forest-Green Glossy Subway Tile Wall (Sushi Boss full back wall)
    im = Image.new("RGBA", (1024, 1024), FOREST)
    d = ImageDraw.Draw(im)
    for gy in range(0, 1024, 64):
        d.line([(0, gy), (1024, gy)], fill=(14, 46, 30, 255), width=3)
        off = 64 if (gy // 64) % 2 else 0
        for gx in range(off, 1024, 128):
            d.line([(gx, gy), (gx, gy + 64)], fill=(14, 46, 30, 255), width=3)
            d.rectangle([gx + 4, gy + 4, gx + 124, gy + 12], fill=(40, 108, 72, 255))  # subtle glaze highlight
    save_tex("SH_SushiBoss_TileWall.png", im)

    # 18. Upper Floor Corner Social Lounge Smart TV (unique campus media display, distinct from L1 lobby!)
    im = Image.new("RGBA", (1280, 720), (14, 20, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 118], fill=(18, 22, 28, 255))
    d.rectangle([0, 114, 1280, 122], fill=GOLD_HI)
    draw_motion_p(d, 90, 59, 44, fill=BLACK, border=GOLD_HI, bw=4)
    d.text((155, 34), "BOILERMAKER CAMPUS LIFE  •  FLOOR 2 SOCIAL LOUNGE", font=get_font(34, True), fill=WHITE)
    # Stylized Ross-Ade / West Lafayette sunset graphic + event cards
    d.rounded_rectangle([54, 160, 760, 660], radius=16, fill=(26, 44, 68, 255), outline=GOLD, width=3)
    draw_centered(d, (74, 185, 740, 260), "SATURDAY AT ROSS-ADE STADIUM", get_font(36, True), GOLD_HI)
    draw_centered(d, (74, 275, 740, 390), "BOILER UP!  HAMMER DOWN!", get_font(44, True), WHITE)
    d.rounded_rectangle([140, 430, 670, 610], radius=12, fill=(18, 24, 34, 255), outline=(110, 165, 138, 255), width=3)
    draw_centered(d, (150, 448, 660, 525), "PURDUE  31   —   17  VISITOR", get_font(38, True), GOLD_HI)
    draw_centered(d, (150, 535, 660, 595), "BIG TEN NETWORK  •  LIVE 4K HD", get_font(26, False), WHITE)
    # Right sidebar events
    d.rounded_rectangle([798, 160, 1226, 660], radius=16, fill=(24, 30, 40, 255), outline=(110, 165, 138, 255), width=3)
    draw_centered(d, (815, 180, 1210, 245), "THIS WEEK IN SOUTH HALL", get_font(28, True), GOLD_HI)
    evts = [("MON 7 PM", "DATA MINE HACK NIGHT"), ("WED 6 PM", "SUSHI BOSS STUDY BREAK"),
            ("THU 8 PM", "ESPORTS TOURNAMENT"), ("FRI 4 PM", "MUSIC LOUNGE OPEN MIC")]
    for i, (t, title) in enumerate(evts):
        yy = 272 + i * 92
        d.rounded_rectangle([824, yy, 1200, yy + 74], radius=8, fill=(36, 44, 56, 255))
        d.text((842, yy + 10), t, font=get_font(21, True), fill=GOLD_HI)
        d.text((842, yy + 38), title, font=get_font(22, True), fill=WHITE)
    save_tex("SH_Lounge_Screen.png", im)

    # 19. Crisp Printed Sheet Music (for Music Practice Room upright piano & stand!)
    im = Image.new("RGBA", (768, 512), (246, 243, 234, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, 756, 500], outline=(60, 56, 50, 255), width=3)
    d.line([(384, 14), (384, 498)], fill=(140, 134, 124, 255), width=3)  # center book fold
    draw_centered(d, (24, 28, 370, 74), "HAIL PURDUE! (PIANO)", get_font(26, True), (24, 24, 26, 255))
    draw_centered(d, (398, 28, 744, 74), "OP. 24  •  ALLEGRO", get_font(24, True), (24, 24, 26, 255))
    for page_x in (34, 408):
        for st in range(4):
            y0 = 96 + st * 96
            for ln in range(5):
                d.line([(page_x, y0 + ln * 11), (page_x + 324, y0 + ln * 11)], fill=(36, 36, 40, 255), width=2)
            # Crisp eighth/quarter notes across staff
            for ni in range(9):
                nx = page_x + 28 + ni * 32
                ny = y0 + ((ni * 17 + st * 11) % 36) + 4
                d.ellipse([nx - 6, ny - 5, nx + 6, ny + 5], fill=(22, 22, 26, 255))
                d.line([(nx + 5, ny), (nx + 5, ny - 28)], fill=(22, 22, 26, 255), width=2)
    save_tex("SH_SheetMusic.png", im)

    # 20. Dedicated Sushi Boss Touchscreen POS Register UI (replaces parcel screen on Sushi Boss POS!)
    im = Image.new("RGBA", (768, 512), (20, 26, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 768, 72], fill=(16, 62, 40, 255))
    d.text((28, 18), "SUSHI BOSS  •  ORDER CHECKOUT", fill=(235, 210, 145, 255), font=get_font(26, bold=True))
    d.rectangle([28, 94, 460, 480], fill=(30, 36, 34, 255), outline=(90, 120, 100, 255), width=2)
    items = [
        ("1x  Purdue Boilermaker Roll", "$11.95"),
        ("1x  Spicy Salmon Poke Bowl", "$13.50"),
        ("1x  Matcha Brown Sugar Boba", "$5.75"),
        ("1x  Edamame Side Cup", "$3.95"),
    ]
    for idx, (nm, pr) in enumerate(items):
        yy = 122 + idx * 58
        d.text((48, yy), nm, fill=(240, 242, 238, 255), font=get_font(22, bold=False))
        d.text((370, yy), pr, fill=(215, 190, 125, 255), font=get_font(22, bold=True))
        d.line([(44, yy + 38), (442, yy + 38)], fill=(55, 65, 60, 255), width=1)
    d.text((48, 375), "BOILEREXPRESS / DINING DOLLARS", fill=(165, 210, 180, 255), font=get_font(18, bold=True))
    d.text((48, 418), "TOTAL DUE:", fill=(255, 255, 255, 255), font=get_font(28, bold=True))
    d.text((325, 418), "$35.15", fill=(235, 200, 110, 255), font=get_font(30, bold=True))
    # Right keypad / tap-to-pay panel
    d.rectangle([488, 94, 740, 290], fill=(22, 82, 54, 255), outline=(210, 180, 110, 255), width=3)
    d.text((536, 138), "TAP ID CARD", fill=(255, 255, 255, 255), font=get_font(24, bold=True))
    d.text((528, 184), "BoilerExpress", fill=(235, 210, 145, 255), font=get_font(22, bold=False))
    d.text((545, 224), "Apple Pay", fill=(200, 225, 210, 255), font=get_font(20, bold=False))
    d.rectangle([488, 315, 740, 390], fill=(207, 185, 145, 255))
    d.text((514, 338), "COMPLETE ORDER", fill=(18, 22, 20, 255), font=get_font(22, bold=True))
    d.rectangle([488, 410, 740, 480], fill=(42, 48, 46, 255), outline=(110, 120, 115, 255), width=2)
    d.text((540, 432), "PRINT RECEIPT", fill=(220, 225, 222, 255), font=get_font(20, bold=False))
    save_tex("SH_SushiBoss_POS.png", im)


if __name__ == "__main__":
    main()
