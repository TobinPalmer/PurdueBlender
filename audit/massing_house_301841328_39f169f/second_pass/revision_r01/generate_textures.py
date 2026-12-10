"""Generate 2x-supersampled RGBA interior & exterior graphic textures for R220 Theta Chi."""

from __future__ import annotations

import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = False, serif: bool = False, gothic: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if gothic:
        candidates += [
            "/System/Library/Fonts/Supplemental/OldEnglishTextMT.ttf",
            "/System/Library/Fonts/Supplemental/BigCaslon.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Times.ttc",
        ]
    elif serif:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Baskerville.ttc",
            "/System/Library/Fonts/Times.ttc",
        ]
    else:
        candidates += [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_2x(img: Image.Image, name: str, target_size: tuple[int, int]) -> None:
    out = img.convert("RGBA").resize(target_size, Image.Resampling.LANCZOS)
    out.save(OUT_DIR / name, "PNG")
    print(f"Wrote {name} {out.size}")


def draw_centered(draw: ImageDraw.ImageDraw, text: str, cx: float, cy: float, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fill)


def draw_crest(draw: ImageDraw.ImageDraw, cx: float, cy: float, scale: float):
    """Draw a rich stylized Theta Chi Fraternity Coat of Arms (eagle, helm, bend-sinister shield, swords, serpent, motto)."""
    s = scale
    # Mantling foliage behind shield
    mantle_gold = (205, 162, 58, 255)
    mantle_dark = (140, 102, 28, 255)
    ink = (30, 24, 18, 255)
    crimson = (168, 32, 30, 255)
    gold = (224, 184, 72, 255)
    steel = (195, 202, 210, 255)

    for side in (-1, 1):
        pts = [
            (cx + side * 42 * s, cy - 115 * s),
            (cx + side * 125 * s, cy - 125 * s),
            (cx + side * 165 * s, cy - 55 * s),
            (cx + side * 145 * s, cy + 25 * s),
            (cx + side * 160 * s, cy + 95 * s),
            (cx + side * 115 * s, cy + 130 * s),
            (cx + side * 72 * s, cy + 85 * s),
            (cx + side * 78 * s, cy - 45 * s),
        ]
        draw.polygon(pts, fill=mantle_gold, outline=ink)
        pts_in = [(cx + (px - cx) * 0.82, cy + (py - cy) * 0.82) for px, py in pts]
        draw.polygon(pts_in, fill=mantle_dark, outline=ink)

    # Shield polygon (classic heater shield)
    sw, sh_top, sh_mid, sh_bot = 112 * s, -72 * s, 58 * s, 148 * s
    shield = [
        (cx - sw, cy + sh_top),
        (cx + sw, cy + sh_top),
        (cx + sw * 0.96, cy + sh_mid),
        (cx + sw * 0.56, cy + sh_bot * 0.82),
        (cx, cy + sh_bot),
        (cx - sw * 0.56, cy + sh_bot * 0.82),
        (cx - sw * 0.96, cy + sh_mid),
    ]
    draw.polygon(shield, fill=gold, outline=ink)

    # Diagonal crimson bend across shield (matching housing_IMG_0426_2021.jpg)
    band = [
        (cx - sw, cy + sh_top),
        (cx - sw * 0.10, cy + sh_top),
        (cx + sw * 0.97, cy + sh_mid * 0.85),
        (cx + sw * 0.84, cy + sh_mid * 1.38),
        (cx - sw * 0.96, cy + sh_mid * 0.18),
    ]
    draw.polygon(band, fill=crimson, outline=ink)

    # Re-outline shield border thickly
    for i in range(len(shield)):
        p1, p2 = shield[i], shield[(i + 1) % len(shield)]
        draw.line([p1, p2], fill=ink, width=max(2, int(5 * s)))

    # Coiled golden serpent in center of shield
    for r_mul, w_mul in [(36, 10), (24, 8)]:
        bbox = [cx - r_mul * s, cy - 10 * s - r_mul * s, cx + r_mul * s, cy - 10 * s + r_mul * s]
        draw.arc(bbox, 25, 345, fill=gold, width=max(2, int(w_mul * s)))
    draw.ellipse([cx - 9 * s, cy - 52 * s, cx + 9 * s, cy - 36 * s], fill=gold, outline=ink)

    # Twin upright gold swords flanking serpent
    for sx in (-66 * s, 66 * s):
        draw.rectangle([cx + sx - 4 * s, cy - 42 * s, cx + sx + 4 * s, cy + 52 * s], fill=gold, outline=ink)
        draw.rectangle([cx + sx - 16 * s, cy + 28 * s, cx + sx + 16 * s, cy + 36 * s], fill=gold, outline=ink)
        draw.ellipse([cx + sx - 7 * s, cy + 48 * s, cx + sx + 7 * s, cy + 62 * s], fill=gold, outline=ink)

    # Knight's helm above shield
    helm = [
        (cx - 46 * s, cy - 72 * s),
        (cx + 46 * s, cy - 72 * s),
        (cx + 52 * s, cy - 122 * s),
        (cx + 28 * s, cy - 156 * s),
        (cx - 28 * s, cy - 156 * s),
        (cx - 52 * s, cy - 122 * s),
    ]
    draw.polygon(helm, fill=steel, outline=ink)
    # Visor slits
    for vy in (-132, -118, -104):
        draw.line([(cx - 32 * s, cy + vy * s), (cx + 16 * s, cy + vy * s)], fill=ink, width=max(2, int(4 * s)))
    # Red torse/wreath under eagle
    draw.rounded_rectangle([cx - 48 * s, cy - 170 * s, cx + 48 * s, cy - 152 * s], radius=int(8 * s), fill=crimson, outline=ink)

    # Spread-wing golden eagle perched atop helm
    eagle_wings = [
        (cx, cy - 196 * s),
        (cx - 52 * s, cy - 235 * s),
        (cx - 138 * s, cy - 246 * s),
        (cx - 110 * s, cy - 208 * s),
        (cx - 124 * s, cy - 192 * s),
        (cx - 54 * s, cy - 178 * s),
        (cx + 54 * s, cy - 178 * s),
        (cx + 124 * s, cy - 192 * s),
        (cx + 110 * s, cy - 208 * s),
        (cx + 138 * s, cy - 246 * s),
        (cx + 52 * s, cy - 235 * s),
    ]
    draw.polygon(eagle_wings, fill=gold, outline=ink)
    draw.ellipse([cx - 20 * s, cy - 242 * s, cx + 20 * s, cy - 196 * s], fill=gold, outline=ink)
    # Eagle beak
    draw.polygon([(cx - 18 * s, cy - 226 * s), (cx - 36 * s, cy - 220 * s), (cx - 18 * s, cy - 212 * s)], fill=mantle_dark, outline=ink)

    # Bottom motto ribbon scroll
    ribbon = [
        (cx - 172 * s, cy + 140 * s),
        (cx - 102 * s, cy + 160 * s),
        (cx, cy + 174 * s),
        (cx + 102 * s, cy + 160 * s),
        (cx + 172 * s, cy + 140 * s),
        (cx + 158 * s, cy + 190 * s),
        (cx + 96 * s, cy + 210 * s),
        (cx, cy + 224 * s),
        (cx - 96 * s, cy + 210 * s),
        (cx - 158 * s, cy + 190 * s),
    ]
    draw.polygon(ribbon, fill=gold, outline=ink)
    f_motto = load_font(max(11, int(19 * s)), bold=True, serif=True)
    draw_centered(draw, "1856 · THETA CHI · 1920", cx, cy + 190 * s, f_motto, crimson)


def make_atrium_banner():
    W, H = 3200, 1400
    im = Image.new("RGBA", (W, H), (229, 210, 148, 255))
    d = ImageDraw.Draw(im)
    # Subtle warm plaster vertical gradient
    for y in range(H):
        t = y / H
        r = int(233 - 10 * t)
        g = int(214 - 12 * t)
        b = int(152 - 12 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))
    f_big = load_font(420, bold=True, gothic=True)
    f_sub = load_font(190, bold=False, gothic=True)
    ink = (26, 23, 20, 255)
    draw_centered(d, "Theta Chi", W * 0.50, H * 0.39, f_big, ink)
    draw_centered(d, "Alpha Delta", W * 0.50, H * 0.76, f_sub, ink)
    save_2x(im, "TC_Atrium_Banner.png", (1600, 700))


def make_coat_of_arms():
    W, H = 2048, 2560
    im = Image.new("RGBA", (W, H), (229, 210, 148, 255))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(232 - 10 * t), int(213 - 12 * t), int(151 - 12 * t), 255))
    draw_crest(d, W * 0.50, H * 0.53, 5.1)
    save_2x(im, "TC_Coat_Of_Arms.png", (1024, 1280))


def make_chapter_charter():
    W, H = 1800, 2400
    im = Image.new("RGBA", (W, H), (168, 30, 28, 255))  # Red mat border as in image1747.jpg
    d = ImageDraw.Draw(im)
    # Parchment sheet
    pad = 120
    d.rectangle([pad, pad, W - pad, H - pad], fill=(241, 233, 212, 255), outline=(110, 82, 42, 255), width=8)
    d.rectangle([pad + 28, pad + 28, W - pad - 28, H - pad - 28], outline=(168, 30, 28, 255), width=4)
    f_title = load_font(122, bold=True, gothic=True)
    f_sub = load_font(56, bold=True, serif=True)
    f_sub2 = load_font(44, bold=True, serif=True)
    f_body = load_font(42, bold=False, serif=True)
    draw_centered(d, "Theta Chi Fraternity", W / 2, 330, f_title, (152, 26, 24, 255))
    draw_crest(d, W / 2, 740, 1.32)
    lines = [
        ("CHARTER OF ALPHA DELTA CHAPTER", f_sub, (152, 26, 24, 255)),
        ("PURDUE UNIVERSITY · WEST LAFAYETTE, INDIANA", f_sub2, (40, 30, 22, 255)),
        ("", f_body, (40, 30, 22, 255)),
        ("Installed the Twenty-Sixth Day of March, Nineteen Hundred Twenty", f_body, (40, 30, 22, 255)),
        ("In testimony of enduring Brotherhood, Truth, Temperance, and Tolerance", f_body, (40, 30, 22, 255)),
        ("and the Assisting Hand extended unto all worthy men.", f_body, (40, 30, 22, 255)),
    ]
    y = 1140
    for i, (ln, f, col) in enumerate(lines):
        draw_centered(d, ln, W / 2, y, f, col)
        y += 88 if i < 2 else 74
    # Decorative calligraphic lines
    for ly in range(1660, 1980, 56):
        d.line([(320, ly), (W - 320, ly)], fill=(120, 105, 85, 160), width=4)
    # Gold wax seal
    d.ellipse([W / 2 - 90, 2020 - 90, W / 2 + 90, 2020 + 90], fill=(214, 170, 58, 255), outline=(140, 96, 24, 255), width=8)
    draw_centered(d, "ΘΧ", W / 2, 2020, load_font(76, bold=True, serif=True), (140, 26, 24, 255))
    save_2x(im, "TC_Chapter_Charter.png", (900, 1200))


def make_chapter_composite():
    W, H = 2800, 1800
    im = Image.new("RGBA", (W, H), (34, 26, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([50, 50, W - 50, H - 50], fill=(244, 239, 226, 255), outline=(168, 134, 62, 255), width=10)
    d.rectangle([80, 80, W - 80, H - 80], outline=(156, 30, 28, 255), width=5)
    draw_centered(d, "THETA CHI FRATERNITY", W / 2, 180, load_font(96, bold=True, serif=True), (150, 26, 24, 255))
    draw_centered(d, "ALPHA DELTA CHAPTER  ·  PURDUE UNIVERSITY", W / 2, 275, load_font(52, bold=True, serif=True), (45, 38, 32, 255))
    # Portrait grid (5 rows x 10 cols of neat suit-and-tie brother portraits)
    cols, rows = 10, 5
    gx0, gy0 = 180, 360
    cw, ch = (W - 360) / cols, (H - 540) / rows
    tones = [(228, 196, 170), (212, 174, 146), (195, 152, 122), (235, 208, 184), (168, 122, 92)]
    suits = [(28, 34, 48), (40, 42, 48), (22, 26, 36), (52, 44, 38), (30, 38, 56)]
    for r in range(rows):
        for c in range(cols):
            if r == 0 and c in (4, 5):
                continue  # leave space for crest medallion
            idx = r * cols + c
            px = gx0 + c * cw + cw * 0.5
            py = gy0 + r * ch + ch * 0.45
            ow, oh = cw * 0.34, ch * 0.36
            # Oval portrait background
            d.ellipse([px - ow, py - oh, px + ow, py + oh], fill=(74, 86, 102, 255), outline=(145, 118, 68, 255), width=4)
            # Suit shoulders
            sc = suits[idx % len(suits)]
            d.pieslice([px - ow * 0.88, py + oh * 0.15, px + ow * 0.88, py + oh * 1.45], 195, 345, fill=sc + (255,))
            # Shirt & crimson tie
            d.polygon([(px - ow * 0.22, py + oh * 0.25), (px + ow * 0.22, py + oh * 0.25), (px, py + oh * 0.82)], fill=(242, 242, 245, 255))
            d.polygon([(px - ow * 0.06, py + oh * 0.30), (px + ow * 0.06, py + oh * 0.30), (px, py + oh * 0.78)], fill=(165, 28, 28, 255))
            # Head & hair
            tc = tones[idx % len(tones)]
            d.ellipse([px - ow * 0.34, py - oh * 0.52, px + ow * 0.34, py + oh * 0.24], fill=tc + (255,))
            d.pieslice([px - ow * 0.36, py - oh * 0.58, px + ow * 0.36, py - oh * 0.05], 185, 355, fill=(58 + (idx * 17) % 55, 42 + (idx * 11) % 35, 30, 255))
            # Name caption bar
            d.rectangle([px - ow * 0.9, py + oh + 10, px + ow * 0.9, py + oh + 24], fill=(90, 82, 72, 255))
    draw_crest(d, W / 2, gy0 + ch * 0.52, 0.72)
    # Bottom brass nameplate
    d.rectangle([W * 0.35, H - 145, W * 0.65, H - 95], fill=(192, 154, 68, 255), outline=(112, 82, 32, 255), width=4)
    draw_centered(d, "ALPHA DELTA  ·  800 DAVID ROSS RD", W / 2, H - 120, load_font(34, bold=True, serif=True), (38, 26, 14, 255))
    save_2x(im, "TC_Chapter_Composite.png", (1400, 900))


def make_historical_photo():
    W, H = 2400, 1600
    im = Image.new("RGBA", (W, H), (235, 226, 206, 255))
    d = ImageDraw.Draw(im)
    # Matting & archival sepia architectural engraving of 800 David Ross Rd
    d.rectangle([100, 100, W - 100, H - 100], fill=(224, 212, 188, 255), outline=(88, 70, 50, 255), width=8)
    # Sky gradient
    for y in range(140, 950):
        t = (y - 140) / 810
        v = int(218 - 22 * t)
        d.line([(140, y), (W - 140, y)], fill=(v, int(v * 0.94), int(v * 0.82), 255))
    # Lawn
    d.rectangle([140, 950, W - 140, H - 180], fill=(138, 124, 98, 255))
    # Stylized sepia house architectural print (stepped hip roofs, pedimented tower, arches, windows, East chimney)
    brick = (112, 74, 54, 255)
    trim = (218, 204, 178, 255)
    roof = (60, 50, 42, 255)
    win = (58, 62, 66, 255)
    # West 3-story wing + CMU base
    d.rectangle([280, 600, 1050, 1070], fill=brick, outline=roof, width=4)
    d.rectangle([280, 955, 1050, 1070], fill=trim, outline=roof, width=3)
    d.rectangle([280, 710, 1050, 730], fill=trim)
    d.rectangle([280, 600, 1050, 625], fill=trim)
    for wx in (365, 535, 705):
        for wy, wh in [(635, 65), (755, 82), (860, 82)]:
            d.rectangle([wx, wy, wx + 66, wy + wh], fill=win, outline=trim, width=5)
            d.line([(wx + 33, wy), (wx + 33, wy + wh)], fill=trim, width=3)
            d.line([(wx, wy + wh // 2), (wx + 66, wy + wh // 2)], fill=trim, width=3)
    d.polygon([(230, 600), (460, 420), (1180, 420), (1320, 600)], fill=roof)
    # Projecting front wing
    d.rectangle([980, 660, 1980, 1070], fill=brick, outline=roof, width=4)
    d.rectangle([980, 1015, 1980, 1070], fill=trim, outline=roof, width=3)
    d.rectangle([980, 660, 1980, 695], fill=trim)
    d.polygon([(940, 660), (1200, 490), (1860, 490), (2060, 660)], fill=roof)
    # East chimney
    d.rectangle([1880, 340, 2000, 660], fill=brick, outline=roof, width=4)
    d.rectangle([1860, 310, 2020, 370], fill=trim, outline=roof, width=4)
    # Limestone tower & pediment + arched 2F window + OX + 1F window
    d.rectangle([1180, 650, 1380, 1070], fill=trim, outline=roof, width=4)
    d.polygon([(1155, 650), (1280, 550), (1405, 650)], fill=trim, outline=roof)
    d.rounded_rectangle([1218, 690, 1342, 815], radius=36, fill=win, outline=roof, width=4)
    draw_centered(d, "ΘΧ", 1280, 855, load_font(54, bold=True, serif=True), (98, 84, 66, 255))
    d.rectangle([1218, 895, 1342, 1010], fill=win, outline=roof, width=4)
    # 2F front windows
    for wx, ww in [(1020, 125), (1450, 175), (1685, 195)]:
        d.rectangle([wx, 705, wx + ww, 795], fill=win, outline=trim, width=6)
        d.line([(wx + ww // 2, 705), (wx + ww // 2, 795)], fill=trim, width=4)
        d.line([(wx, 750), (wx + ww, 750)], fill=trim, width=4)
    # Arches
    for ax in (1455, 1690):
        d.rounded_rectangle([ax, 855, ax + 175, 1070], radius=55, fill=(46, 38, 32, 255), outline=trim, width=10)
    # Belt course
    d.rectangle([970, 800, 1990, 835], fill=trim, outline=roof, width=2)
    # Flagpole
    d.line([(2085, 290), (2085, 1070)], fill=(195, 185, 165, 255), width=10)
    draw_centered(d, "ALPHA DELTA CHAPTER HOUSE · EST. 1966 · RENOVATED 1999", W / 2, H - 140, load_font(44, bold=True, serif=True), (72, 56, 42, 255))
    save_2x(im, "TC_Historical_Photo.png", (1200, 800))


def make_clock_dial():
    W, H = 1600, 2000
    im = Image.new("RGBA", (W, H), (196, 164, 86, 255))
    d = ImageDraw.Draw(im)
    # Moon-phase arch top
    d.pieslice([200, 100, W - 200, 960], 180, 360, fill=(24, 42, 86, 255), outline=(120, 88, 32, 255), width=12)
    d.ellipse([W / 2 - 145, 240, W / 2 + 145, 530], fill=(238, 206, 118, 255), outline=(140, 102, 38, 255), width=6)
    # Decorative stars in moon arch
    for sx, sy in [(450, 320), (540, 240), (1060, 240), (1150, 320), (400, 430), (1200, 430)]:
        d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(245, 224, 140, 255))
    # Main silvered chapter ring
    cx, cy = W / 2, 1220
    d.ellipse([cx - 600, cy - 600, cx + 600, cy + 600], fill=(228, 224, 212, 255), outline=(112, 84, 34, 255), width=14)
    d.ellipse([cx - 410, cy - 410, cx + 410, cy + 410], fill=(198, 166, 86, 255), outline=(112, 84, 34, 255), width=10)
    numerals = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    f_num = load_font(86, bold=True, serif=True)
    for i, num in enumerate(numerals):
        ang = math.radians(i * 30 - 90)
        nx = cx + 500 * math.cos(ang)
        ny = cy + 500 * math.sin(ang)
        draw_centered(d, num, nx, ny, f_num, (26, 22, 18, 255))
    # Ornate black clock hands (10:10)
    d.line([(cx, cy), (cx - 260, cy - 165)], fill=(22, 20, 18, 255), width=28)
    d.line([(cx, cy), (cx + 350, cy - 230)], fill=(22, 20, 18, 255), width=20)
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=(120, 86, 30, 255), outline=(22, 20, 18, 255), width=6)
    save_2x(im, "TC_Clock_Dial.png", (800, 1000))


def make_address_plaque():
    W, H = 2400, 840
    im = Image.new("RGBA", (W, H), (52, 38, 26, 255))
    d = ImageDraw.Draw(im)
    bronze = (212, 174, 96, 255)
    d.rounded_rectangle([32, 32, W - 32, H - 32], radius=36, fill=(44, 32, 22, 255), outline=bronze, width=22)
    d.rounded_rectangle([72, 72, W - 72, H - 72], radius=20, outline=bronze, width=6)
    # Corner rosettes
    for rx, ry in [(125, 125), (W - 125, 125), (125, H - 125), (W - 125, H - 125)]:
        d.ellipse([rx - 22, ry - 22, rx + 22, ry + 22], fill=bronze)
    draw_centered(d, "THETA CHI FRATERNITY", W / 2, 250, load_font(132, bold=True, serif=True), bronze)
    draw_centered(d, "ALPHA DELTA CHAPTER  ·  EST. 1920", W / 2, 435, load_font(78, bold=False, serif=True), (232, 204, 134, 255))
    draw_centered(d, "800 DAVID ROSS ROAD", W / 2, 625, load_font(106, bold=True, serif=True), bronze)
    save_2x(im, "TC_Address_Plaque.png", (1200, 420))


def make_gameroom_tv():
    W, H = 2560, 1440
    im = Image.new("RGBA", (W, H), (14, 18, 26, 255))
    d = ImageDraw.Draw(im)
    # Stadium turf field perspective
    d.rectangle([0, 420, W, H], fill=(38, 98, 42, 255))
    for i in range(1, 10):
        x = int(W * i / 10)
        d.line([(x, 420), (x, H)], fill=(235, 240, 232, 180), width=6)
    # Stadium stands & night sky
    d.rectangle([0, 0, W, 420], fill=(18, 22, 34, 255))
    d.rectangle([0, 250, W, 420], fill=(64, 58, 52, 255))
    # Gold center emblem
    d.rounded_rectangle([W * 0.28, 520, W * 0.72, 1020], radius=40, fill=(22, 20, 18, 230), outline=(206, 184, 136, 255), width=16)
    draw_centered(d, "PURDUE", W / 2, 690, load_font(190, bold=True, serif=True), (206, 184, 136, 255))
    draw_centered(d, "BOILERMAKERS", W / 2, 865, load_font(86, bold=True), (242, 242, 242, 255))
    # Broadcast scorebug at bottom
    d.rectangle([160, 1180, W - 160, 1340], fill=(18, 18, 22, 245), outline=(206, 184, 136, 255), width=8)
    d.rectangle([160, 1180, 960, 1340], fill=(206, 184, 136, 255))
    draw_centered(d, "PURDUE   35", 560, 1260, load_font(82, bold=True), (18, 18, 22, 255))
    draw_centered(d, "ROSS-ADE STADIUM · Q4  2:14", 1680, 1260, load_font(64, bold=True), (240, 240, 240, 255))
    save_2x(im, "TC_GameRoom_TV.png", (1280, 720))


def make_house_board():
    W, H = 2400, 1600
    im = Image.new("RGBA", (W, H), (156, 122, 82, 255))  # Cork board
    d = ImageDraw.Draw(im)
    # Header strip
    d.rectangle([0, 0, W, 240], fill=(148, 28, 26, 255))
    draw_centered(d, "ALPHA DELTA HOUSE BULLETIN  ·  THETA CHI", W / 2, 120, load_font(82, bold=True, serif=True), (245, 232, 194, 255))
    # 4 pinned flyers
    cards = [
        (140, 320, 1120, 880, "CHAPTER MEETING", "Mondays 6:30 PM · Formal Room", "Formal Attire Required", (248, 244, 232)),
        (1260, 320, 2260, 880, "STUDY HOURS", "Sun–Thu 7:00–10:00 PM", "2F Chapter Library & Commons", (240, 246, 242)),
        (140, 960, 1120, 1480, "DINING SCHEDULE", "Lunch 11:30 AM · Dinner 5:30 PM", "Formal Dinner Wednesdays", (250, 242, 236)),
        (1260, 960, 2260, 1480, "USO PHILANTHROPY", "Annual G.I. Theta Chi Week", "Sign up at Executive Desk", (246, 244, 230)),
    ]
    for x0, y0, x1, y1, t, l1, l2, bg in cards:
        d.rectangle([x0 + 12, y0 + 14, x1 + 12, y1 + 14], fill=(95, 72, 48, 180))
        d.rectangle([x0, y0, x1, y1], fill=bg + (255,), outline=(82, 68, 54, 255), width=5)
        d.ellipse([(x0 + x1) / 2 - 18, y0 + 20, (x0 + x1) / 2 + 18, y0 + 56], fill=(180, 32, 28, 255))
        draw_centered(d, t, (x0 + x1) / 2, y0 + 140, load_font(62, bold=True, serif=True), (146, 28, 26, 255))
        draw_centered(d, l1, (x0 + x1) / 2, y0 + 270, load_font(48, bold=True), (36, 32, 28, 255))
        draw_centered(d, l2, (x0 + x1) / 2, y0 + 365, load_font(42, bold=False), (72, 66, 60, 255))
    save_2x(im, "TC_House_Board.png", (1200, 800))


def make_exit_sign():
    W, H = 1200, 640
    im = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], fill=(248, 248, 246, 255), outline=(180, 182, 186, 255), width=18)
    draw_centered(d, "EXIT", W / 2, H / 2, load_font(360, bold=True), (218, 22, 22, 255))
    save_2x(im, "TC_Exit_Sign.png", (600, 320))


if __name__ == "__main__":
    make_atrium_banner()
    make_coat_of_arms()
    make_chapter_charter()
    make_chapter_composite()
    make_historical_photo()
    make_clock_dial()
    make_address_plaque()
    make_gameroom_tv()
    make_house_board()
    make_exit_sign()
    print("All 10 Theta Chi RGBA textures generated.")
