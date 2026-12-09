"""Generate crisp 2x-supersampled TrueType RGBA textures for Hillenbrand Hall (R185)."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
TEX_DIR = os.path.join(BASE, "audit/massing_hillenbrand_hall_a71e418/second_pass/textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_BOLD_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REG_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
FONT_SERIF_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]


def _pick(cands):
    for p in cands:
        if os.path.exists(p):
            return p
    return None


F_BOLD = _pick(FONT_BOLD_CANDS)
F_REG = _pick(FONT_REG_CANDS)
F_SERIF = _pick(FONT_SERIF_CANDS) or F_BOLD


def fnt(path, sz):
    return ImageFont.truetype(path, sz) if path else ImageFont.load_default()


def save_2x(img_2x, name):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.LANCZOS)
    p = os.path.join(TEX_DIR, name)
    out.save(p, "PNG")
    print(f"Wrote {name} ({out.size[0]}x{out.size[1]})")


def draw_centered(d, text, cx, y, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    d.text((cx - tw // 2, y), text, font=font, fill=fill)


def make_dining_sign():
    W, H = 2048, 512
    im = Image.new("RGBA", (W, H), (34, 24, 18, 255))
    d = ImageDraw.Draw(im)
    # Warm walnut border + Purdue Old Gold trim
    d.rectangle([20, 20, W - 20, H - 20], outline=(207, 185, 145, 255), width=10)
    d.rectangle([42, 42, W - 42, H - 42], outline=(98, 138, 118, 255), width=4)
    draw_centered(d, "HILLENBRAND DINING COURT", W // 2, 110, fnt(F_SERIF, 108), (244, 236, 218, 255))
    d.line([360, 255, W - 360, 255], fill=(207, 185, 145, 255), width=6)
    draw_centered(d, "PURDUE DINING & CULINARY  •  PEANUT & TREE-NUT FREE FACILITY", W // 2, 295, fnt(F_BOLD, 44), (207, 185, 145, 255))
    draw_centered(d, "SAFEBYTES ALLERGEN-FREE  •  COMFORT KITCHEN  •  GRILL & WOK  •  FRESH MARKET", W // 2, 372, fnt(F_REG, 34), (195, 214, 202, 255))
    save_2x(im, "hill_dining_sign_main.png")


def make_menu_board(fname, accent, title, subtitle, items):
    W, H = 1600, 800
    im = Image.new("RGBA", (W, H), (24, 28, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 175], fill=accent + (255,))
    d.rectangle([18, 18, W - 18, H - 18], outline=(215, 200, 170, 255), width=6)
    draw_centered(d, title, W // 2, 32, fnt(F_BOLD, 74), (255, 255, 255, 255))
    draw_centered(d, subtitle, W // 2, 118, fnt(F_REG, 34), (242, 238, 224, 255))
    y = 220
    for name, desc in items:
        d.text((88, y), name, font=fnt(F_BOLD, 46), fill=(224, 202, 152, 255))
        d.text((88, y + 54), desc, font=fnt(F_REG, 32), fill=(228, 232, 236, 255))
        d.line([88, y + 102, W - 88, y + 102], fill=(64, 72, 80, 255), width=2)
        y += 126
    save_2x(im, fname)


def make_datamine_mural():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (20, 22, 26, 255))
    d = ImageDraw.Draw(im)
    # Subtle grid & data-network visual on right half
    for gx in range(80, W - 80, 120):
        d.line([gx, 60, gx, H - 60], fill=(34, 38, 46, 255), width=2)
    for gy in range(80, H - 80, 120):
        d.line([60, gy, W - 60, gy], fill=(34, 38, 46, 255), width=2)
    # Gold & verdigris data network nodes
    nodes = [(1340, 240), (1560, 190), (1790, 290), (1440, 480), (1680, 440), (1860, 560), (1380, 740), (1640, 720), (1830, 810)]
    edges = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 4), (4, 5), (3, 6), (4, 7), (5, 8), (6, 7), (7, 8)]
    for a, b in edges:
        d.line([nodes[a], nodes[b]], fill=(102, 156, 134, 255), width=6)
    for i, (nx, ny) in enumerate(nodes):
        r = 26 if i in (1, 4, 7) else 18
        col = (207, 185, 145, 255) if i % 2 == 0 else (112, 178, 152, 255)
        d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=col, outline=(255, 255, 255, 255), width=4)
    # Gold vertical accent bar
    d.rectangle([90, 140, 114, 880], fill=(207, 185, 145, 255))
    d.text((160, 160), "PURDUE UNIVERSITY", font=fnt(F_BOLD, 44), fill=(207, 185, 145, 255))
    d.text((160, 235), "THE DATA MINE", font=fnt(F_BOLD, 124), fill=(250, 250, 252, 255))
    d.text((160, 390), "HILLENBRAND HALL LEARNING COMMUNITY", font=fnt(F_BOLD, 46), fill=(122, 188, 162, 255))
    d.line([160, 470, 1160, 470], fill=(207, 185, 145, 255), width=5)
    bullets = [
        "•  Corporate Partners & Undergraduate Data Research",
        "•  Data Science, AI & Visualization Collaborative Hub",
        "•  Open to All Purdue Majors — Learn, Build, Discover",
    ]
    y = 530
    for b in bullets:
        d.text((160, y), b, font=fnt(F_REG, 40), fill=(224, 228, 234, 255))
        y += 88
    d.rectangle([32, 32, W - 32, H - 32], outline=(207, 185, 145, 255), width=8)
    save_2x(im, "hill_datamine_mural.png")


def make_directory():
    W, H = 1200, 1600
    im = Image.new("RGBA", (W, H), (28, 30, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(207, 185, 145, 255), width=8)
    d.rectangle([50, 50, W - 50, 260], fill=(18, 20, 24, 255))
    draw_centered(d, "HILLENBRAND HALL", W // 2, 76, fnt(F_SERIF, 78), (207, 185, 145, 255))
    draw_centered(d, "1301 THIRD STREET  •  BUILDING DIRECTORY", W // 2, 184, fnt(F_BOLD, 34), (226, 230, 234, 255))
    rows = [
        ("1F — SOUTH ROTUNDA", "24-Hour Main Desk, Mailroom & Package Lockers"),
        ("1F — DIAGONAL GALLERY", "The Data Mine Hub, Computer & Print Station"),
        ("1F — NE PAVILIONS", "Hillenbrand Dining Court (Nut-Free & SafeBytes)"),
        ("1F — WEST WING", "Fireplace Community Living Room & Rec Lounge"),
        ("1F — SOUTH WING", "Music Room w/ Piano, Central Laundry & Restrooms"),
        ("2F–8F — NW TOWER", "North & West Residential Suites (201–848)"),
        ("2F–8F — SE TOWER", "South & East Residential Suites (251–898)"),
        ("EVERY FLOOR", "Community Kitchenette, Study Nooks & Elevators"),
    ]
    y = 310
    for hdr, sub in rows:
        d.text((88, y), hdr, font=fnt(F_BOLD, 40), fill=(207, 185, 145, 255))
        d.text((88, y + 50), sub, font=fnt(F_REG, 32), fill=(232, 235, 238, 255))
        d.line([88, y + 106, W - 88, y + 106], fill=(64, 70, 78, 255), width=2)
        y += 146
    save_2x(im, "hill_lobby_directory.png")


def make_phoenix_board():
    W, H = 1600, 1000
    im = Image.new("RGBA", (W, H), (44, 32, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(207, 185, 145, 255), width=10)
    d.rectangle([58, 58, W - 58, 240], fill=(26, 22, 20, 255))
    draw_centered(d, "HILLENBRAND HALL  •  EST. 1993", W // 2, 86, fnt(F_SERIF, 68), (207, 185, 145, 255))
    draw_centered(d, "PHOENIX CLUB  &  HALL HERITAGE", W // 2, 174, fnt(F_BOLD, 38), (144, 198, 176, 255))
    lines = [
        "Named in honor of father and son Purdue Trustees",
        "John Hillenbrand (Board of Trustees 1913–1947)",
        "and William Hillenbrand.",
        "",
        "•  8-Story Twin Suite Towers & Verdigris Octagon Dining Court",
        "•  Home of The Data Mine Learning Community",
        "•  Phoenix Club — Student Residence Hall Council & Events",
    ]
    y = 300
    for ln in lines:
        draw_centered(d, ln, W // 2, y, fnt(F_REG, 42), (242, 238, 228, 255))
        y += 84
    save_2x(im, "hill_phoenix_club_board.png")


def make_monitor_datamine():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (18, 22, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 62], fill=(28, 34, 46, 255))
    d.text((30, 16), "The Data Mine — JupyterLab  |  purdue_analytics.ipynb", font=fnt(F_BOLD, 28), fill=(207, 185, 145, 255))
    # Code panel left
    d.rectangle([30, 86, 610, 685], fill=(24, 29, 38, 255), outline=(58, 68, 86, 255), width=3)
    code = [
        "import pandas as pd",
        "import numpy as np",
        "df = pd.read_csv('campus_flow.csv')",
        "summary = df.groupby('hall').mean()",
        "plot_forecast(summary, ci=0.95)",
        "# R^2 = 0.984  |  n = 14,820",
    ]
    y = 114
    for ln in code:
        col = (128, 206, 176, 255) if ln.startswith("#") else (220, 228, 240, 255)
        d.text((52, y), ln, font=fnt(F_REG, 26), fill=col)
        y += 58
    # Chart panel right
    d.rectangle([640, 86, 1248, 685], fill=(24, 29, 38, 255), outline=(58, 68, 86, 255), width=3)
    d.text((674, 110), "Campus Model Accuracy & Throughput", font=fnt(F_BOLD, 28), fill=(235, 238, 244, 255))
    bars = [210, 310, 265, 390, 440, 480]
    for i, bh in enumerate(bars):
        bx = 684 + i * 88
        col = (207, 185, 145, 255) if i % 2 == 0 else (98, 172, 146, 255)
        d.rectangle([bx, 630 - bh, bx + 56, 630], fill=col)
    d.line([664, 630, 1220, 630], fill=(160, 170, 185, 255), width=3)
    save_2x(im, "hill_monitor_datamine.png")


def make_monitor_desk():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (22, 26, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 76], fill=(38, 32, 24, 255))
    d.text((32, 20), "HILLENBRAND 24-HOUR MAIN DESK  •  PURDUE HOUSING", font=fnt(F_BOLD, 30), fill=(207, 185, 145, 255))
    cards = [
        ("RESIDENTS CHECKED IN", "812 / 816  (99.5%)", (98, 176, 146)),
        ("PACKAGE LOCKERS READY", "24 ACTIVE PICKUPS", (207, 185, 145)),
        ("DINING COURT STATUS", "OPEN  •  SAFEBYTES ON", (120, 184, 224)),
        ("MUSIC ROOM & KEYS", "AVAILABLE — DESK LOAN", (218, 152, 108)),
    ]
    for idx, (k, v, col) in enumerate(cards):
        cx = 40 + (idx % 2) * 610
        cy = 114 + (idx // 2) * 280
        d.rectangle([cx, cy, cx + 580, cy + 245], fill=(32, 38, 46, 255), outline=col + (255,), width=5)
        d.text((cx + 32, cy + 44), k, font=fnt(F_BOLD, 30), fill=(215, 220, 226, 255))
        d.text((cx + 32, cy + 120), v, font=fnt(F_BOLD, 44), fill=col + (255,))
    save_2x(im, "hill_monitor_desk.png")


def make_campus_art():
    W, H = 1200, 1600
    im = Image.new("RGBA", (W, H), (240, 234, 220, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([42, 42, W - 42, H - 42], outline=(46, 40, 36, 255), width=12)
    d.rectangle([72, 72, W - 72, H - 72], outline=(180, 154, 104, 255), width=4)
    # Stylized architectural poster: verdigris octagonal roof & brick silhouette
    d.rectangle([120, 130, W - 120, 1180], fill=(216, 226, 228, 255))
    # Sun disc
    d.ellipse([760, 200, 960, 400], fill=(218, 188, 132, 255))
    # Twin brick towers silhouette
    d.rectangle([180, 320, 440, 1180], fill=(142, 68, 52, 255))
    d.rectangle([760, 360, 1020, 1180], fill=(128, 60, 46, 255))
    # Iconic verdigris octagonal pyramid + cupola foreground
    d.polygon([(330, 820), (600, 560), (870, 820)], fill=(86, 134, 114, 255))
    d.rectangle([530, 495, 670, 565], fill=(56, 70, 66, 255))
    d.polygon([(520, 495), (600, 435), (680, 495)], fill=(96, 148, 126, 255))
    d.rectangle([360, 820, 840, 1180], fill=(156, 76, 56, 255))
    d.rectangle([490, 910, 710, 1120], fill=(42, 52, 58, 255), outline=(218, 198, 162, 255), width=8)
    draw_centered(d, "HILLENBRAND HALL", W // 2, 1245, fnt(F_SERIF, 74), (36, 32, 28, 255))
    draw_centered(d, "PURDUE UNIVERSITY  •  WEST LAFAYETTE", W // 2, 1365, fnt(F_BOLD, 34), (118, 92, 56, 255))
    save_2x(im, "hill_art_purdue_campus.png")


def make_suite_plaque():
    W, H = 800, 400
    im = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(207, 185, 145, 255), width=10)
    draw_centered(d, "SUITE 210 A–B", W // 2, 92, fnt(F_BOLD, 92), (244, 240, 232, 255))
    draw_centered(d, "THE DATA MINE  •  HILLENBRAND HALL", W // 2, 245, fnt(F_BOLD, 34), (207, 185, 145, 255))
    save_2x(im, "hill_suite_door_plaques.png")


def make_canopy_sign_alpha():
    """Smooth brushed-silver sans-serif 'HILLENBRAND HALL' on 100% transparent alpha (matches purdue_hill_01)."""
    W, H = 3072, 384
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font = fnt(F_BOLD, 168)
    text = "H I L L E N B R A N D   H A L L"
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (W - tw) // 2
    ty = (H - th) // 2 - bb[1]
    # Crisp dark drop-shadow offset for realistic dimensional standoff depth on brick fascia
    d.text((tx + 6, ty + 8), text, font=font, fill=(18, 14, 12, 210))
    # Brushed silver lettering
    d.text((tx, ty), text, font=font, fill=(224, 228, 232, 255))
    save_2x(im, "hill_canopy_sign_alpha.png")


def make_sheet_music():
    """Realistic printed grand-staff sheet music for the Music Room music stand."""
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (248, 244, 232, 255))
    d = ImageDraw.Draw(im)
    d.line([W // 2, 24, W // 2, H - 24], fill=(180, 172, 158, 255), width=4)
    for page_x in (36, W // 2 + 28):
        pw = W // 2 - 64
        draw_centered(d, "CLAIR DE LUNE — C. DEBUSSY", page_x + pw // 2, 42, fnt(F_SERIF, 24), (28, 24, 20, 255))
        for st in range(4):
            y0 = 115 + st * 155
            for ln in range(5):
                d.line([page_x, y0 + ln * 14, page_x + pw, y0 + ln * 14], fill=(42, 38, 34, 255), width=2)
            # Bar lines & musical notes
            for bx in (0, pw // 3, 2 * pw // 3, pw):
                d.line([page_x + bx, y0, page_x + bx, y0 + 56], fill=(32, 28, 24, 255), width=3)
            for ni in range(11):
                nx = page_x + 28 + ni * ((pw - 52) // 10)
                ny = y0 + ((ni * 19 + st * 13) % 52)
                d.ellipse([nx - 8, ny - 6, nx + 8, ny + 6], fill=(22, 20, 18, 255))
                d.line([nx + 7, ny, nx + 7, ny - 36], fill=(22, 20, 18, 255), width=3)
                if ni % 2 == 0 and ni < 10:
                    nx2 = page_x + 28 + (ni + 1) * ((pw - 52) // 10)
                    ny2 = y0 + (((ni + 1) * 19 + st * 13) % 52)
                    d.line([nx + 7, ny - 36, nx2 + 7, ny2 - 36], fill=(22, 20, 18, 255), width=6)
    save_2x(im, "hill_sheet_music.png")


def make_laundry_sign():
    """Crisp wall plaque for Hillenbrand Central Laundry."""
    W, H = 1600, 640
    im = Image.new("RGBA", (W, H), (26, 36, 46, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(207, 185, 145, 255), width=10)
    d.rectangle([42, 42, W - 42, 230], fill=(18, 24, 32, 255))
    draw_centered(d, "HILLENBRAND CENTRAL LAUNDRY", W // 2, 74, fnt(F_BOLD, 74), (244, 240, 232, 255))
    draw_centered(d, "BOILEREXPRESS CARD  •  SPEED QUEEN APP  •  HE DETERGENT ONLY", W // 2, 168, fnt(F_BOLD, 30), (207, 185, 145, 255))
    rows = [
        "1. Load Washer Loosely — Use High-Efficiency (HE) Detergent Only",
        "2. Clean Lint Screen Before & After Every Dryer Cycle",
        "3. Track Live Machine Status via Purdue Residence Hall Laundry App",
    ]
    y = 285
    for r in rows:
        d.text((92, y), r, font=fnt(F_REG, 36), fill=(228, 234, 240, 255))
        y += 96
    save_2x(im, "hill_laundry_sign.png")


def make_music_poster():
    """Framed Purdue Bands & Orchestras poster for Hillenbrand Music Room."""
    W, H = 1200, 1600
    im = Image.new("RGBA", (W, H), (24, 22, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([36, 36, W - 36, H - 36], outline=(207, 185, 145, 255), width=10)
    d.rectangle([72, 72, W - 72, 1140], fill=(38, 34, 42, 255))
    # Stylized golden clef rings & staff lines
    for i in range(5):
        y = 340 + i * 70
        d.line([120, y, W - 120, y], fill=(140, 126, 98, 255), width=6)
    d.ellipse([360, 240, 840, 720], outline=(207, 185, 145, 255), width=18)
    d.ellipse([440, 320, 760, 640], outline=(112, 178, 152, 255), width=12)
    draw_centered(d, "PURDUE MUSIC", W // 2, 820, fnt(F_SERIF, 86), (244, 236, 218, 255))
    draw_centered(d, "HILLENBRAND PRACTICE STUDIO", W // 2, 950, fnt(F_BOLD, 42), (207, 185, 145, 255))
    draw_centered(d, "KEY CHECKOUT AT 24-HOUR MAIN DESK", W // 2, 1250, fnt(F_BOLD, 38), (224, 228, 232, 255))
    draw_centered(d, "BABY GRAND PIANO  •  ACOUSTIC PRACTICE", W // 2, 1340, fnt(F_REG, 34), (178, 198, 188, 255))
    save_2x(im, "hill_music_poster.png")


def make_whiteboard_datamine():
    """Realistic student whiteboard w/ Data Mine analytics sketches & equations."""
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(140, 148, 156, 255), width=14)
    d.text((70, 58), "THE DATA MINE — SPRINT 4 PIPELINE", font=fnt(F_BOLD, 44), fill=(26, 56, 98, 255))
    d.line([70, 118, 920, 118], fill=(26, 56, 98, 255), width=5)
    # Flow boxes
    boxes = [("INGEST\nSQL/CSV", 80, 190), ("CLEAN &\nFEATURES", 390, 190), ("XGBOOST\nTRAIN", 700, 190), ("DEPLOY\nDASHBOARD", 1010, 190)]
    for lbl, bx, by in boxes:
        d.rectangle([bx, by, bx + 240, by + 160], outline=(38, 112, 94, 255), width=7)
        d.text((bx + 24, by + 34), lbl, font=fnt(F_BOLD, 34), fill=(34, 42, 52, 255))
    for ax in (320, 630, 940):
        d.line([ax, 270, ax + 68, 270], fill=(168, 52, 42, 255), width=7)
    # Equations & scatter plot
    d.text((80, 430), "L(θ) = Σ (y_i - f(x_i; θ))² + λ||θ||₂²", font=fnt(F_BOLD, 42), fill=(32, 36, 44, 255))
    d.text((80, 520), "• Val RMSE = 0.042  |  Recall@10 = 0.94", font=fnt(F_REG, 36), fill=(36, 86, 68, 255))
    d.text((80, 600), "• Corporate Partner Demo: Friday 2:00 PM", font=fnt(F_REG, 36), fill=(158, 54, 44, 255))
    # Mini plot on bottom right
    d.line([960, 780, 1480, 780], fill=(42, 46, 52, 255), width=5)
    d.line([960, 440, 960, 780], fill=(42, 46, 52, 255), width=5)
    pts = [(990, 740), (1060, 680), (1140, 640), (1230, 560), (1320, 510), (1440, 470)]
    d.line(pts, fill=(32, 96, 158, 255), width=8)
    for px, py in pts:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(168, 52, 42, 255))
    save_2x(im, "hill_whiteboard_datamine.png")


def make_oak_planks_tex():
    """Seamless warm honey-oak hardwood plank flooring texture w/ subtle plank seams & grain."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (168, 124, 78, 255))
    d = ImageDraw.Draw(im)
    rows = 8
    rh = H // rows
    shades = [(174, 130, 82), (162, 118, 72), (182, 138, 88), (154, 110, 66), (170, 126, 78)]
    for r in range(rows):
        y0, y1 = r * rh, (r + 1) * rh
        off = (r * 317) % W
        for seg in range(3):
            x0 = (off + seg * (W // 2)) % W
            c = shades[(r * 3 + seg) % len(shades)]
            d.rectangle([0, y0, W, y1], fill=c + (255,))
            # Subtle longitudinal wood grain lines
            for g in range(6):
                gy = y0 + 14 + g * (rh // 6)
                gc = (max(0, c[0] - 18), max(0, c[1] - 16), max(0, c[2] - 12), 255)
                d.line([0, gy, W, gy], fill=gc, width=2)
            # End joint
            d.line([x0, y0, x0, y1], fill=(92, 66, 40, 255), width=3)
        d.line([0, y0, W, y0], fill=(86, 60, 36, 255), width=4)
    save_2x(im, "hill_oak_planks.png")


def make_ceramic_floor_tex():
    """Clean 12-inch square ceramic floor tile grid for Laundry, ADA Restroom & Suite Bathroom."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (142, 146, 150, 255))
    d = ImageDraw.Draw(im)
    n = 4
    s = W // n
    tones = [(186, 190, 192), (178, 182, 185), (192, 195, 196), (182, 186, 188)]
    for r in range(n):
        for c in range(n):
            t = tones[(r * 3 + c) % len(tones)]
            d.rectangle([c * s + 6, r * s + 6, (c + 1) * s - 6, (r + 1) * s - 6], fill=t + (255,))
    save_2x(im, "hill_ceramic_floor.png")


def make_terrazzo_floor_tex():
    """Architectural terrazzo floor tile grid w/ brass divider strips & subtle aggregate flecks."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (188, 180, 166, 255))
    d = ImageDraw.Draw(im)
    # 2x2 architectural terrazzo slab grid w/ thin brass divider strips
    d.rectangle([0, 0, W, H], outline=(168, 148, 108, 255), width=10)
    d.line([W // 2, 0, W // 2, H], fill=(168, 148, 108, 255), width=8)
    d.line([0, H // 2, W, H // 2], fill=(168, 148, 108, 255), width=8)
    # Subtle stone aggregate flecks
    fleck_cols = [(152, 144, 130, 255), (214, 206, 192, 255), (128, 122, 114, 255), (174, 156, 124, 255)]
    for i in range(260):
        fx = (i * 197 + 41) % (W - 24) + 12
        fy = (i * 313 + 73) % (H - 24) + 12
        fr = 4 + (i % 6)
        d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=fleck_cols[i % len(fleck_cols)])
    save_2x(im, "hill_terrazzo_floor.png")


def main():
    make_dining_sign()
    make_menu_board(
        "hill_menu_safebytes.png", (38, 108, 94),
        "SAFEBYTES", "TOP 9 ALLERGEN-FREE  •  STAFF-SERVED STATION",
        [
            ("HERB ROASTED CHICKEN BOWL", "Steamed Jasmine Rice, Charred Broccoli, Olive Oil Drizzle"),
            ("GLUTEN-FREE PENNE MARINARA", "House Tomato Basil Sauce, Roasted Zucchini & Spinach"),
            ("BAKED SWEET POTATO & QUINOA", "Black Beans, Roasted Corn, Lime Cilantro Glaze"),
            ("SAFEBYTES DAILY DESSERT", "Allergen-Free SunButter Cookie & Fresh Berry Cup"),
        ],
    )
    make_menu_board(
        "hill_menu_comfort.png", (138, 62, 42),
        "COMFORT KITCHEN & MAC BAR", "SIGNATURE HOMESTYLE FAVORITES & ALL-DAY BRUNCH",
        [
            ("HILLENBRAND 4-CHEESE MAC", "Cavatappi Pasta, Aged Cheddar Sauce, Toasted Breadcrumb"),
            ("CRISPY BUFFALO CHICKEN MAC", "Hand-Breaded Tenders, Buffalo Glaze, Scallions"),
            ("BELGIAN WAFFLE & BRUNCH BAR", "Scrambled Eggs, Crispy Hashbrowns, Warm Maple Syrup"),
            ("ROAST TURKEY & MASHED POTATO", "Herb Gravy, Buttered Green Beans, Warm Dinner Roll"),
        ],
    )
    make_menu_board(
        "hill_menu_grill.png", (52, 58, 68),
        "BOILERMAKER GRILL & WOK", "MADE-TO-ORDER BURGERS, NOODLES & STIR-FRY",
        [
            ("DOUBLE SMASH CHEESEBURGER", "Seared Beef Patties, American Cheese, Brioche Bun"),
            ("TERIYAKI CHICKEN NOODLE BOWL", "Udon Noodles, Snap Peas, Carrots, Sesame Ginger Glaze"),
            ("CRISPY BLACK BEAN BURGER", "Avocado Spread, Lettuce, Tomato, Seasoned Fries"),
            ("VEGETABLE SHRIMP PHO BOWL", "Rice Noodles, Fresh Herbs, Bean Sprouts, Savory Broth"),
        ],
    )
    make_menu_board(
        "hill_menu_salad.png", (62, 104, 62),
        "FRESH MARKET & BAKERY", "SALAD BAR, DAILY SOUPS, FRUIT & SOFT SERVE",
        [
            ("BUILD-YOUR-OWN GARDEN SALAD", "Spring Mix, Baby Spinach, Cherry Tomatoes, Roasted Chickpeas"),
            ("TOMATO BASIL & CHICKEN NOODLE", "Simmered Daily Soups w/ Warm Oyster Crackers"),
            ("SEASONAL FRUIT & YOGURT BAR", "Melon, Grapes, Berries, Vanilla Yogurt & Granola"),
            ("PURDUE BAKERY & SOFT SERVE", "Freshly Baked Cookies, Brownies, Chocolate/Vanilla Swirl"),
        ],
    )
    make_datamine_mural()
    make_directory()
    make_phoenix_board()
    make_monitor_datamine()
    make_monitor_desk()
    make_campus_art()
    make_suite_plaque()
    make_canopy_sign_alpha()
    make_sheet_music()
    make_laundry_sign()
    make_music_poster()
    make_whiteboard_datamine()
    make_oak_planks_tex()
    make_ceramic_floor_tex()
    make_terrazzo_floor_tex()


if __name__ == "__main__":
    main()
