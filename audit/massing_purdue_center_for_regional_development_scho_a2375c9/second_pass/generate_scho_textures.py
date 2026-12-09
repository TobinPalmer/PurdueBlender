"""Generate 2x-supersampled RGBA architectural & signage textures for Schowe House / PCRD (Rank 219)."""
from __future__ import annotations

import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _font(size: int, bold: bool = True, serif: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _save_ss(img_2x: Image.Image, name: str, w: int, h: int) -> None:
    out = img_2x.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    out.save(OUT_DIR / name, format="PNG")


def make_monument_sign() -> None:
    """Black & Purdue Old Gold exterior monument sign (1341 Northwestern Ave — Schowe House / PCRD)."""
    W, H = 1024, 512
    im = Image.new("RGBA", (W * 2, H * 2), (24, 24, 26, 255))
    d = ImageDraw.Draw(im)
    gold = (207, 185, 145, 255)
    cream = (242, 238, 228, 255)
    dark_gold = (158, 134, 92, 255)
    # Outer & inner gold border
    d.rectangle([42, 42, W * 2 - 42, H * 2 - 42], outline=gold, width=10)
    d.rectangle([68, 68, W * 2 - 68, H * 2 - 68], outline=dark_gold, width=4)
    # Header bar
    d.rectangle([100, 118, W * 2 - 100, 210], fill=(38, 36, 34, 255))
    f_purdue = _font(56, bold=True, serif=True)
    d.text((W, 164), "PURDUE  UNIVERSITY", font=f_purdue, fill=gold, anchor="mm")
    d.line([160, 232, W * 2 - 160, 232], fill=gold, width=5)
    # Main title
    f_main = _font(132, bold=True, serif=True)
    d.text((W, 385), "SCHOWE HOUSE", font=f_main, fill=cream, anchor="mm")
    # Subtitle
    f_sub = _font(64, bold=True, serif=False)
    d.text((W, 555), "PURDUE CENTER FOR", font=f_sub, fill=gold, anchor="mm")
    d.text((W, 635), "REGIONAL DEVELOPMENT", font=f_sub, fill=gold, anchor="mm")
    d.line([280, 725, W * 2 - 280, 725], fill=dark_gold, width=4)
    f_addr = _font(58, bold=False, serif=False)
    d.text((W, 825), "1341 NORTHWESTERN AVENUE  •  EST. 1929", font=f_addr, fill=cream, anchor="mm")
    _save_ss(im, "scho_monument_sign.png", W, H)


def make_foyer_plaque() -> None:
    """Walnut & brushed brass heritage foyer plaque."""
    W, H = 1024, 640
    im = Image.new("RGBA", (W * 2, H * 2), (48, 30, 18, 255))
    d = ImageDraw.Draw(im)
    brass = (212, 182, 118, 255)
    cream = (246, 238, 220, 255)
    d.rectangle([48, 48, W * 2 - 48, H * 2 - 48], fill=(38, 24, 15, 255), outline=brass, width=14)
    d.rectangle([82, 82, W * 2 - 82, H * 2 - 82], outline=(165, 136, 78, 255), width=5)
    d.text((W, 200), "PURDUE UNIVERSITY", font=_font(64, True, True), fill=brass, anchor="mm")
    d.text((W, 355), "SCHOWE HOUSE", font=_font(128, True, True), fill=cream, anchor="mm")
    d.line([240, 460, W * 2 - 240, 460], fill=brass, width=6)
    d.text((W, 575), "PURDUE CENTER FOR REGIONAL DEVELOPMENT", font=_font(56, True, False), fill=brass, anchor="mm")
    d.text((W, 710), "BUILT 1929 BY J. C. ALLEN  •  DEDICATED 2009", font=_font(48, False, True), fill=cream, anchor="mm")
    d.text((W, 845), "Advancing Economic, Community & Broadband", font=_font(52, False, True), fill=(228, 218, 196, 255), anchor="mm")
    d.text((W, 920), "Vitality Across Indiana & the Midwest", font=_font(52, False, True), fill=(228, 218, 196, 255), anchor="mm")
    d.text((W, 1085), "1341 NORTHWESTERN AVE  •  WEST LAFAYETTE", font=_font(44, True, False), fill=brass, anchor="mm")
    _save_ss(im, "scho_foyer_plaque.png", W, H)


def make_pcrd_map_screen() -> None:
    """Boardroom widescreen display: Indiana Regional Economic & Broadband Data Dashboard."""
    W, H = 1280, 720
    im = Image.new("RGBA", (W * 2, H * 2), (244, 246, 249, 255))
    d = ImageDraw.Draw(im)
    # Top Purdue dark header
    d.rectangle([0, 0, W * 2, 185], fill=(26, 28, 32, 255))
    d.rectangle([0, 175, W * 2, 192], fill=(207, 185, 145, 255))
    d.text((75, 92), "PURDUE CENTER FOR REGIONAL DEVELOPMENT (PCRD)", font=_font(54, True, False), fill=(207, 185, 145, 255), anchor="lm")
    d.text((W * 2 - 75, 92), "INDIANA REGIONAL DASHBOARD", font=_font(46, False, False), fill=(235, 235, 235, 255), anchor="rm")

    # Left panel: Stylized Indiana 92-county choropleth map
    d.rectangle([60, 235, 960, 1375], fill=(255, 255, 255, 255), outline=(205, 212, 222, 255), width=4)
    d.text((510, 285), "INDIANA BROADBAND & ECONOMIC CORRIDORS", font=_font(36, True, False), fill=(35, 42, 54, 255), anchor="mm")
    # Stylized Indiana silhouette polygon
    ind_poly = [
        (300, 360), (720, 360), (740, 1060), (675, 1140), (595, 1190),
        (510, 1255), (415, 1285), (320, 1270), (275, 1210), (295, 1050),
        (285, 760), (305, 520),
    ]
    d.polygon(ind_poly, fill=(224, 233, 244, 255), outline=(65, 84, 112, 255))
    # Regional grid & colored clusters
    rng = random.Random(219)
    palette = [(62, 108, 158, 255), (98, 145, 188, 255), (196, 162, 92, 255), (156, 126, 68, 255), (124, 164, 142, 255)]
    for row in range(11):
        for col in range(6):
            cx0 = 318 + col * 66
            cy0 = 385 + row * 74
            if cy0 > 1130 and col > 3:
                continue
            c = palette[(row * 3 + col + rng.randint(0, 1)) % len(palette)]
            d.rectangle([cx0, cy0, cx0 + 58, cy0 + 66], fill=c, outline=(245, 247, 250, 255), width=3)
    # Highlight Tippecanoe County / West Lafayette
    d.ellipse([438, 632, 486, 680], fill=(207, 56, 48, 255), outline=(255, 255, 255, 255), width=6)
    d.text((510, 1330), "92 Counties  •  Tippecanoe Innovation Hub Highlighted", font=_font(30, False, False), fill=(72, 82, 96, 255), anchor="mm")

    # Right top KPI cards
    kpis = [
        ("92 COUNTIES", "Broadband Mapped", (46, 92, 142, 255)),
        ("$4.8B IMPACT", "Regional Grants", (166, 134, 72, 255)),
        ("14 REGIONS", "READI 2.0 Partners", (58, 124, 96, 255)),
    ]
    for i, (val, lbl, col) in enumerate(kpis):
        x0 = 1010 + i * 505
        d.rectangle([x0, 235, x0 + 475, 455], fill=(255, 255, 255, 255), outline=(205, 212, 222, 255), width=4)
        d.rectangle([x0, 235, x0 + 475, 255], fill=col)
        d.text((x0 + 237, 335), val, font=_font(54, True, False), fill=(28, 34, 44, 255), anchor="mm")
        d.text((x0 + 237, 405), lbl, font=_font(34, False, False), fill=(92, 102, 118, 255), anchor="mm")

    # Right bottom bar + trend chart
    d.rectangle([1010, 495, W * 2 - 60, 1375], fill=(255, 255, 255, 255), outline=(205, 212, 222, 255), width=4)
    d.text((1055, 545), "REGIONAL EMPLOYMENT & DIGITAL ADOPTION INDEX (2018–2026)", font=_font(38, True, False), fill=(35, 42, 54, 255), anchor="lm")
    bars = [("2019", 0.48), ("2020", 0.54), ("2021", 0.63), ("2022", 0.72), ("2023", 0.81), ("2024", 0.88), ("2025", 0.94), ("2026", 0.98)]
    base_y = 1265
    max_h = 610
    for idx, (yr, frac) in enumerate(bars):
        bx0 = 1110 + idx * 172
        bh = int(max_h * frac)
        col = (196, 162, 92, 255) if idx >= 6 else (56, 102, 148, 255)
        d.rectangle([bx0, base_y - bh, bx0 + 106, base_y], fill=col)
        d.text((bx0 + 53, base_y + 36), yr, font=_font(32, True, False), fill=(68, 76, 88, 255), anchor="mm")
    d.line([1070, base_y, W * 2 - 110, base_y], fill=(90, 98, 110, 255), width=5)
    _save_ss(im, "scho_pcrd_map_screen.png", W, H)


def make_whiteboard() -> None:
    """Clean academic research whiteboard for West Wing Data Lab & 2F Collaboration Room."""
    W, H = 1024, 640
    im = Image.new("RGBA", (W * 2, H * 2), (248, 249, 251, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W * 2 - 16, H * 2 - 16], outline=(165, 172, 182, 255), width=10)
    d.text((90, 105), "PCRD RESEARCH AGENDA  —  SCHOWE HOUSE", font=_font(56, True, False), fill=(26, 56, 104, 255), anchor="lm")
    d.line([85, 155, W * 2 - 85, 155], fill=(42, 86, 148, 255), width=6)
    bullets = [
        ("1. Broadband Equity & Digital Inclusion", (34, 38, 46, 255)),
        ("   • Rural fiber mapping across 92 Indiana counties", (74, 82, 96, 255)),
        ("2. Regional Economic & Workforce Resilience", (34, 38, 46, 255)),
        ("   • READI 2.0 corridor impact + cluster analytics", (74, 82, 96, 255)),
        ("3. Community Leadership & Quality of Place", (34, 38, 46, 255)),
        ("   • Municipal workshops & Extension partnerships", (74, 82, 96, 255)),
    ]
    y = 245
    for txt, col in bullets:
        d.text((100, y), txt, font=_font(44, not txt.startswith(" "), False), fill=col, anchor="lm")
        y += 96
    # Simple sketched flow boxes on right side
    boxes = [(1460, 260, "GIS DATA"), (1460, 500, "POLICY LAB"), (1460, 740, "INDIANA IMPACT")]
    for bx, by, lbl in boxes:
        d.rounded_rectangle([bx, by, bx + 460, by + 150], radius=24, outline=(168, 62, 52, 255), width=6)
        d.text((bx + 230, by + 75), lbl, font=_font(44, True, False), fill=(154, 48, 40, 255), anchor="mm")
    d.line([1690, 410, 1690, 500], fill=(38, 102, 74, 255), width=7)
    d.line([1690, 650, 1690, 740], fill=(38, 102, 74, 255), width=7)
    _save_ss(im, "scho_whiteboard.png", W, H)


def make_allen_heritage_art() -> None:
    """Framed sepia architectural heritage print honoring J.C. Allen's 1929 Schowe House."""
    W, H = 768, 640
    im = Image.new("RGBA", (W * 2, H * 2), (236, 226, 206, 255))
    d = ImageDraw.Draw(im)
    # Mat border
    d.rectangle([90, 90, W * 2 - 90, H * 2 - 190], fill=(216, 202, 178, 255), outline=(105, 84, 62, 255), width=8)
    # Sepia sky gradient
    for y in range(110, H * 2 - 390):
        t = (y - 110) / max(1, (H * 2 - 500))
        c = (int(228 - 22 * t), int(214 - 24 * t), int(188 - 26 * t), 255)
        d.line([110, y, W * 2 - 110, y], fill=c)
    # Lawn
    d.rectangle([110, H * 2 - 420, W * 2 - 110, H * 2 - 210], fill=(138, 122, 96, 255))
    # Silhouette of Tudor gabled Schowe House
    d.polygon([(380, 760), (680, 430), (980, 760)], fill=(78, 58, 44, 255))
    d.rectangle([420, 760, 940, 960], fill=(92, 68, 52, 255))
    d.polygon([(840, 780), (1090, 490), (1320, 780)], fill=(68, 50, 38, 255))
    d.rectangle([880, 780, 1280, 960], fill=(82, 60, 46, 255))
    # Tall chimney
    d.rectangle([620, 340, 695, 760], fill=(64, 46, 36, 255))
    # Multi-pane warm windows
    for wx in (500, 760, 1020):
        d.rectangle([wx, 805, wx + 115, 915], fill=(224, 208, 174, 255), outline=(48, 36, 28, 255), width=6)
    # Caption below mat
    d.text((W, H * 2 - 125), "J. C. ALLEN RESIDENCE  (SCHOWE HOUSE)  •  WEST LAFAYETTE, 1929", font=_font(38, True, True), fill=(68, 52, 38, 255), anchor="mm")
    _save_ss(im, "scho_allen_photo.png", W, H)


def make_bell_tower_art() -> None:
    """Framed campus watercolor print of Purdue Bell Tower for Director's Suite & Offices."""
    W, H = 640, 768
    im = Image.new("RGBA", (W * 2, H * 2), (242, 238, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([85, 85, W * 2 - 85, H * 2 - 180], fill=(214, 224, 236, 255), outline=(118, 102, 78, 255), width=7)
    # Sky + golden horizon
    for y in range(100, H * 2 - 420):
        t = (y - 100) / max(1, H * 2 - 520)
        d.line([100, y, W * 2 - 100, y], fill=(int(178 + 52 * t), int(202 + 28 * t), int(228 - 18 * t), 255))
    d.rectangle([100, H * 2 - 440, W * 2 - 100, H * 2 - 195], fill=(92, 118, 76, 255))
    # Brick Purdue Bell Tower silhouette
    d.rectangle([530, 420, 750, H * 2 - 220], fill=(142, 68, 48, 255))
    d.rectangle([500, 360, 780, 435], fill=(218, 206, 184, 255))
    d.polygon([(510, 360), (640, 210), (770, 360)], fill=(76, 86, 94, 255))
    # Arched belfry + clock
    d.rectangle([585, 470, 695, 620], fill=(54, 48, 44, 255))
    d.ellipse([580, 680, 700, 800], fill=(238, 232, 214, 255), outline=(168, 138, 82, 255), width=8)
    d.text((W, H * 2 - 115), "PURDUE BELL TOWER  •  WEST LAFAYETTE", font=_font(38, True, True), fill=(62, 52, 42, 255), anchor="mm")
    _save_ss(im, "scho_bell_tower_art.png", W, H)


def make_history_plaque() -> None:
    """Level 2 Gallery architectural timeline exhibit."""
    W, H = 1024, 640
    im = Image.new("RGBA", (W * 2, H * 2), (242, 236, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([38, 38, W * 2 - 38, H * 2 - 38], outline=(62, 44, 28, 255), width=12)
    d.rectangle([62, 62, W * 2 - 62, 220], fill=(38, 32, 28, 255))
    d.text((W, 141), "SCHOWE HOUSE ARCHITECTURAL HERITAGE", font=_font(58, True, True), fill=(212, 185, 132, 255), anchor="mm")
    entries = [
        ("1929", "Constructed in English Cotswold Tudor Revival style by Purdue photographer J. C. Allen."),
        ("1990", "West slate-roofed residential wing & twin dormers added by Kent & Linda Fuchs."),
        ("2009", "Dedicated as Schowe House for Purdue policy and regional development initiatives."),
        ("TODAY", "Headquarters of the Purdue Center for Regional Development (PCRD)."),
    ]
    y = 335
    for yr, desc in entries:
        d.rounded_rectangle([110, y - 48, 360, y + 48], radius=16, fill=(166, 134, 76, 255))
        d.text((235, y), yr, font=_font(48, True, False), fill=(255, 252, 245, 255), anchor="mm")
        d.text((415, y), desc, font=_font(38, False, False), fill=(44, 38, 34, 255), anchor="lm")
        y += 225
    _save_ss(im, "scho_history_plaque.png", W, H)


def make_oak_planks() -> None:
    """Warm honey-walnut quarter-sawn oak hardwood floor planks."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (142, 102, 64, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(21901)
    plank_h = 64
    for row in range(H // plank_h):
        y0 = row * plank_h
        offset = rng.randint(0, 420)
        x = -offset
        while x < W:
            pw = rng.randint(240, 420)
            base_r = rng.randint(122, 154)
            base_g = int(base_r * rng.uniform(0.66, 0.74))
            base_b = int(base_r * rng.uniform(0.38, 0.46))
            d.rectangle([x, y0, x + pw, y0 + plank_h], fill=(base_r, base_g, base_b, 255))
            # Subtle wood grain streaks
            for _ in range(18):
                gy = y0 + rng.randint(3, plank_h - 4)
                delta = rng.randint(-12, 10)
                d.line([x + 2, gy, x + pw - 2, gy], fill=(max(0, base_r + delta), max(0, base_g + delta), max(0, base_b + delta), 255), width=1)
            d.rectangle([x, y0, x + pw, y0 + plank_h], outline=(62, 42, 26, 255), width=2)
            x += pw
    im.save(OUT_DIR / "scho_oak_planks.png", format="PNG")


def make_ceramic_floor() -> None:
    """Warm limestone-buff ceramic tile floor for Kitchenette & Restrooms."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (192, 186, 174, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(21902)
    step = 128
    for r in range(H // step):
        for c in range(W // step):
            x0, y0 = c * step, r * step
            v = rng.randint(204, 224)
            d.rectangle([x0 + 3, y0 + 3, x0 + step - 3, y0 + step - 3], fill=(v, v - 5, v - 14, 255))
            for _ in range(12):
                px = x0 + rng.randint(8, step - 8)
                py = y0 + rng.randint(8, step - 8)
                d.point((px, py), fill=(v - 18, v - 22, v - 28, 255))
    im.save(OUT_DIR / "scho_ceramic_floor.png", format="PNG")


def make_subway_tile() -> None:
    """Crisp gloss-white running-bond subway tile wall texture."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (186, 190, 194, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(21903)
    tw, th = 128, 64
    for r in range(H // th):
        y0 = r * th
        ox = (tw // 2) if (r % 2 == 1) else 0
        for c in range(-1, W // tw + 1):
            x0 = c * tw + ox
            v = rng.randint(236, 246)
            d.rectangle([x0 + 3, y0 + 3, x0 + tw - 3, y0 + th - 3], fill=(v, v, v - 2, 255))
    im.save(OUT_DIR / "scho_subway_tile.png", format="PNG")


def make_wood_lap(name: str, base_rgb: tuple[int, int, int], seed: int) -> None:
    """Horizontal Tudor bevel lap wood siding (cedar South gable + dark chocolate West wing)."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (*base_rgb, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    board_h = 64
    br, bg, bb = base_rgb
    for r in range(H // board_h):
        y0 = r * board_h
        dv = rng.randint(-8, 8)
        cr, cg, cb = max(12, br + dv), max(10, bg + dv), max(8, bb + dv)
        for dy in range(board_h):
            # Subtle top-to-bottom bevel shade + sharp bottom shadow line
            shade = int(-14 * (dy / board_h)) if dy < board_h - 5 else -32
            d.line([0, y0 + dy, W, y0 + dy], fill=(max(8, cr + shade), max(6, cg + shade), max(5, cb + shade), 255))
        # Grain variation
        for _ in range(24):
            gy = y0 + rng.randint(4, board_h - 8)
            gx0 = rng.randint(0, W - 200)
            gl = rng.randint(80, 260)
            gd = rng.randint(-10, 8)
            d.line([gx0, gy, gx0 + gl, gy], fill=(max(8, cr + gd), max(6, cg + gd), max(5, cb + gd), 255), width=1)
    im.save(OUT_DIR / name, format="PNG")


def make_slate_roof() -> None:
    """Weathered multi-tone dark matte English grey slate roof shingles."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (54, 58, 63, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(21905)
    sw, sh = 96, 64
    palette = [
        (68, 72, 78), (58, 62, 68), (78, 81, 85), (64, 65, 68),
        (52, 56, 62), (74, 70, 66), (62, 66, 70),
    ]
    for r in range(H // sh + 1):
        y0 = r * sh
        ox = (sw // 2) if (r % 2 == 1) else 0
        for c in range(-1, W // sw + 2):
            x0 = c * sw + ox
            cr, cg, cb = rng.choice(palette)
            jit = rng.randint(-6, 6)
            col = (max(24, cr + jit), max(24, cg + jit), max(26, cb + jit), 255)
            d.rectangle([x0 + 2, y0 + 2, x0 + sw - 2, y0 + sh - 3], fill=col)
            # Shadow course line along bottom of slate
            d.line([x0, y0 + sh - 2, x0 + sw, y0 + sh - 2], fill=(28, 30, 34, 255), width=3)
            d.line([x0, y0, x0, y0 + sh], fill=(34, 36, 40, 255), width=2)
    im.save(OUT_DIR / "scho_slate_roof.png", format="PNG")


def make_tudor_brick() -> None:
    """Rich variegated dark reddish-brown English Tudor running-bond brick."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (144, 134, 120, 255))  # warm recessed mortar
    d = ImageDraw.Draw(im)
    rng = random.Random(21906)
    bw, bh = 128, 42
    tones = [
        (114, 58, 42), (98, 48, 36), (126, 66, 48), (82, 42, 34),
        (106, 54, 40), (74, 40, 34), (118, 64, 46),
    ]
    for r in range(H // bh + 1):
        y0 = r * bh
        ox = (bw // 2) if (r % 2 == 1) else 0
        for c in range(-1, W // bw + 2):
            x0 = c * bw + ox
            cr, cg, cb = rng.choice(tones)
            j = rng.randint(-8, 8)
            col = (max(30, cr + j), max(20, cg + j), max(16, cb + j), 255)
            d.rectangle([x0 + 3, y0 + 3, x0 + bw - 3, y0 + bh - 3], fill=col)
            # Subtle clinker variation
            if rng.random() < 0.25:
                d.rectangle([x0 + 14, y0 + 8, x0 + bw - 22, y0 + bh - 10], fill=(max(24, cr - 18), max(16, cg - 14), max(14, cb - 10), 255))
    im.save(OUT_DIR / "scho_tudor_brick.png", format="PNG")


def make_coursed_limestone() -> None:
    """Rough-coursed warm buff Indiana limestone blocks (quoins, entry portal, chimney base)."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (138, 130, 118, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(21907)
    row_h = 85
    for r in range(H // row_h + 1):
        y0 = r * row_h
        x = -rng.randint(0, 120)
        while x < W:
            sw = rng.randint(150, 290)
            base = rng.randint(168, 196)
            col = (base, base - rng.randint(6, 12), base - rng.randint(18, 28), 255)
            d.rectangle([x + 3, y0 + 3, x + sw - 3, y0 + row_h - 3], fill=col)
            for _ in range(18):
                px = x + rng.randint(8, sw - 12)
                py = y0 + rng.randint(8, row_h - 12)
                d.rectangle([px, py, px + rng.randint(6, 20), py + rng.randint(4, 10)], fill=(base - 14, base - 20, base - 30, 255))
            x += sw
    im.save(OUT_DIR / "scho_coursed_limestone.png", format="PNG")


def main() -> None:
    make_monument_sign()
    make_foyer_plaque()
    make_pcrd_map_screen()
    make_whiteboard()
    make_allen_heritage_art()
    make_bell_tower_art()
    make_history_plaque()
    make_oak_planks()
    make_ceramic_floor()
    make_subway_tile()
    make_wood_lap("scho_wood_lap_cedar.png", (94, 54, 36), 21904)
    make_wood_lap("scho_wood_lap_dark.png", (62, 44, 35), 21908)
    make_slate_roof()
    make_tudor_brick()
    make_coursed_limestone()
    files = sorted(p.name for p in OUT_DIR.glob("*.png"))
    print(f"Generated {len(files)} textures in {OUT_DIR}: {files}")


if __name__ == "__main__":
    main()
