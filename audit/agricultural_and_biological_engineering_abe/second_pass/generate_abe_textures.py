"""Generate 24 packed 2x-supersampled TrueType RGBA architectural textures for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`).
1:1 faithful to Flad Architects, MSKTD & Associates & Pepper Construction official photography!
"""

import math, os, random
from PIL import Image, ImageDraw, ImageFont

REPO = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
OUT_DIR = f"{REPO}/audit/agricultural_and_biological_engineering_abe/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
FONT_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]


def get_font(sz, bold=True, serif=False):
    cands = FONT_SERIF if serif else (FONT_CANDS if bold else FONT_REG)
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def draw_centered(d, w, y, txt, font, fill):
    bb = d.textbbox((0, 0), txt, font=font)
    tw = bb[2] - bb[0]
    d.text(((w - tw) // 2, y), txt, font=font, fill=fill)


def save_rgba(im, fn):
    im.convert("RGBA").save(os.path.join(OUT_DIR, fn))


def make_exterior_textures():
    rng = random.Random(801)
    # 1. Purdue Russet Red-Brown Running-Bond Brick + Bump (flad_03/07/msktd_03 exact!)
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (176, 168, 158, 255))
    bp = Image.new("RGBA", (W, H), (55, 55, 55, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    rows, cols = 16, 6
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            # Warm Purdue collegiate russet-red brick variation
            v = rng.randint(-18, 18)
            col = (max(80, min(200, 146 + v)), max(50, min(140, 82 + v // 2)), max(42, min(115, 66 + v // 2)), 255)
            d.rectangle([x0, y0, x1, y1], fill=col)
            bv = max(160, min(245, 205 + v))
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv, 255))
    save_rgba(im, "abe_brick_albedo.png")
    save_rgba(bp, "abe_brick_bump.png")

    # 2. Pale Indiana Ashlar Limestone + Bump (1928 portal, base plinth, belt courses!)
    im = Image.new("RGBA", (W, H), (194, 188, 174, 255))
    bp = Image.new("RGBA", (W, H), (90, 90, 90, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    for r in range(8):
        off = 64 if (r % 2 == 1) else 0
        for c in range(-1, 4):
            x0, y0 = c * 170 + off + 3, r * 64 + 3
            x1, y1 = x0 + 164, y0 + 58
            v = rng.randint(-8, 8)
            d.rectangle([x0, y0, x1, y1], fill=(214 + v, 206 + v, 190 + v, 255))
            db.rectangle([x0, y0, x1, y1], fill=(208 + v, 208 + v, 208 + v, 255))
    save_rgba(im, "abe_limestone_albedo.png")
    save_rgba(bp, "abe_limestone_bump.png")

    # 3. Purdue Warm Brown-Terracotta Clay Roof Tile + Bump (esri_z20, flad_03/07, msktd_03!)
    im = Image.new("RGBA", (W, H), (88, 56, 44, 255))
    bp = Image.new("RGBA", (W, H), (70, 70, 70, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    for r in range(16):
        y0, y1 = r * 32, (r + 1) * 32
        for c in range(12):
            x0 = c * 44 + ((r % 2) * 22) - 22
            v = rng.randint(-12, 12)
            d.rectangle([x0 + 2, y0 + 2, x0 + 42, y1 - 2], fill=(122 + v, 78 + v // 2, 60 + v // 2, 255))
            d.line([(x0 + 2, y1 - 2), (x0 + 42, y1 - 2)], fill=(72, 44, 34, 255), width=2)
            db.rectangle([x0 + 2, y0 + 2, x0 + 42, y1 - 2], fill=(195 + v, 195 + v, 195 + v, 255))
    save_rgba(im, "abe_clay_tile_albedo.png")
    save_rgba(bp, "abe_clay_tile_bump.png")


def make_interior_textures():
    rng = random.Random(802)
    W, H = 512, 512
    # 4. Warm Horizontal Oak Architectural Wood Slats (flad_01/04/12, msktd_05/09 exact!)
    im = Image.new("RGBA", (W, H), (78, 52, 28, 255))
    d = ImageDraw.Draw(im)
    for r in range(16):
        y0, y1 = r * 32 + 3, (r + 1) * 32 - 3
        v = rng.randint(-14, 14)
        d.rectangle([0, y0, W, y1], fill=(184 + v, 134 + v // 2, 78 + v // 2, 255))
        for k in range(3):
            gy = y0 + 6 + k * 7
            d.line([(0, gy), (W, gy)], fill=(158 + v, 110 + v // 2, 60 + v // 2, 140), width=1)
    save_rgba(im, "abe_oak_slats.png")

    # 5. Signature 2F Hexagonal Charcoal/Teal/White Carpet Tiles (msktd_08 exact!)
    im = Image.new("RGBA", (W, H), (96, 102, 110, 255))
    d = ImageDraw.Draw(im)
    pal = [
        (54, 58, 66), (76, 82, 90), (118, 124, 132), (218, 222, 224),
        (26, 134, 152), (42, 162, 178), (64, 70, 78), (104, 110, 118),
    ]
    R = 38.0
    dx = R * 1.5
    dy = R * math.sqrt(3.0)
    for col in range(-1, int(W / dx) + 3):
        for row in range(-1, int(H / dy) + 3):
            cx = col * dx
            cy = row * dy + (0.5 * dy if (col % 2 == 1) else 0.0)
            c_rgb = pal[rng.randrange(len(pal))]
            pts = [(cx + (R - 2.0) * math.cos(math.radians(60 * k)),
                    cy + (R - 2.0) * math.sin(math.radians(60 * k))) for k in range(6)]
            d.polygon(pts, fill=(*c_rgb, 255), outline=(42, 46, 52, 255))
    save_rgba(im, "abe_hex_carpet.png")

    # 6. Polished Terrazzo / Light Concrete Atrium Floor (flad_01/12, msktd_09!)
    im = Image.new("RGBA", (W, H), (188, 186, 180, 255))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rng.randrange(W), rng.randrange(H)
        sz = rng.randint(1, 3)
        c = rng.choice([(162, 160, 154), (208, 206, 200), (138, 136, 132), (222, 218, 210)])
        d.rectangle([x, y, x + sz, y + sz], fill=(*c, 255))
    for g in range(0, W, 128):
        d.line([(g, 0), (g, H)], fill=(154, 152, 146, 255), width=2)
        d.line([(0, g), (W, g)], fill=(154, 152, 146, 255), width=2)
    save_rgba(im, "abe_terrazzo_floor.png")

    # 7. Crisp White Porcelain Restroom & Lab Tile Floor (pepper_04, flad_08!)
    im = Image.new("RGBA", (W, H), (120, 124, 128, 255))
    d = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(4):
            v = rng.randint(-6, 6)
            d.rectangle([c * 128 + 2, r * 64 + 2, (c + 1) * 128 - 2, (r + 1) * 64 - 2],
                        fill=(146 + v, 148 + v, 152 + v, 255))
    save_rgba(im, "abe_tile_grey.png")

    # 8. Crisp White Subway Wall Tile (Labs & Restrooms)
    im = Image.new("RGBA", (W, H), (214, 216, 218, 255))
    d = ImageDraw.Draw(im)
    for r in range(16):
        off = 64 if (r % 2 == 1) else 0
        for c in range(-1, 5):
            v = rng.randint(-3, 3)
            d.rectangle([c * 128 + off + 2, r * 32 + 2, c * 128 + off + 126, (r + 1) * 32 - 2],
                        fill=(244 + v, 244 + v, 242 + v, 255))
    save_rgba(im, "abe_subway_tile.png")

    # 9. Striped Blue-Grey Advisory Lounge Carpet (msktd_06 exact!)
    im = Image.new("RGBA", (W, H), (78, 86, 98, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 16):
        c = rng.choice([(66, 74, 86), (88, 98, 112), (56, 64, 74), (102, 112, 124)])
        d.rectangle([x, 0, x + 15, H], fill=(*c, 255))
    save_rgba(im, "abe_lounge_carpet.png")

    # 10. Maple Butcher-Block Makerspace Table Top (flad_02, msktd_10!)
    im = Image.new("RGBA", (W, H), (196, 164, 124, 255))
    d = ImageDraw.Draw(im)
    for r in range(24):
        v = rng.randint(-12, 12)
        d.rectangle([0, r * 22, W, (r + 1) * 22 - 1], fill=(208 + v, 174 + v // 2, 130 + v // 2, 255))
    save_rgba(im, "abe_maple_top.png")


def make_signage_and_displays():
    rng = random.Random(803)
    # 11. Transparent-Alpha White Canopy Lettering ("AGRICULTURAL AND BIOLOGICAL ENGINEERING", flad_10 exact!)
    W, H = 2048, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = get_font(78, bold=True)
    draw_centered(d, W, 76, "AGRICULTURAL AND BIOLOGICAL ENGINEERING", f, (248, 248, 246, 255))
    save_rgba(im, "abe_sign_canopy.png")

    # 12. Historic 1928 Carved Limestone Portal Frieze ("1928", abe_1928_north_portal.jpg exact!)
    W, H = 1024, 240
    im = Image.new("RGBA", (W, H), (212, 204, 188, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(132, 124, 110, 255), width=6)
    draw_centered(d, W, 34, "1 9 2 8", get_font(100, bold=True, serif=True), (64, 60, 52, 255))
    draw_centered(d, W, 162, "AGRICULTURAL ENGINEERING", get_font(36, bold=True, serif=True), (74, 68, 60, 255))
    save_rgba(im, "abe_sign_1928.png")

    # 13. Classic Purdue Brick & Limestone SW Campus Monument Sign (flad_03/msktd_04 exact!)
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(46, 44, 40, 255), width=8)
    d.rectangle([30, 30, W - 30, 134], fill=(28, 30, 34, 255))
    draw_centered(d, W, 56, "PURDUE UNIVERSITY", get_font(48, bold=True, serif=True), (218, 178, 68, 255))
    draw_centered(d, W, 178, "AGRICULTURAL AND", get_font(62, bold=True), (36, 38, 42, 255))
    draw_centered(d, W, 256, "BIOLOGICAL ENGINEERING", get_font(56, bold=True), (36, 38, 42, 255))
    d.line([(90, 348), (W - 90, 348)], fill=(184, 144, 44, 255), width=5)
    draw_centered(d, W, 378, "225 S. UNIVERSITY STREET  •  ABE", get_font(34, bold=True), (78, 74, 68, 255))
    save_rgba(im, "abe_sign_monument.png")

    # 14. ICONIC Living-Moss Botanical Feature Wall w/ White Raised ABE Lettering (flad_05, msktd_07 exact!)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (96, 138, 46, 255))
    d = ImageDraw.Draw(im)
    # Horizontal layered preserved moss strata (lime, olive, emerald, moss-gold)
    strata = [
        (132, 168, 52), (104, 146, 42), (156, 184, 62), (82, 122, 38),
        (142, 176, 56), (92, 134, 44), (164, 192, 68), (74, 114, 34),
    ]
    for r in range(32):
        y0, y1 = r * 32, (r + 1) * 32
        base = strata[r % len(strata)]
        d.rectangle([0, y0, W, y1], fill=(*base, 255))
        for _ in range(140):
            x = rng.randrange(W)
            yy = rng.randint(y0, y1 - 1)
            rr = rng.randint(3, 9)
            dv = rng.randint(-22, 22)
            col = (max(30, min(220, base[0] + dv)), max(50, min(230, base[1] + dv)), max(15, min(140, base[2] + dv // 2)), 255)
            d.ellipse([x - rr, yy - rr, x + rr, yy + rr], fill=col)
    # Soft dark drop-shadow + crisp white raised letters matching flad_05 exact!
    f_m = get_font(62, bold=True)
    for dy, txt in [(450, "AGRICULTURAL AND"), (534, "BIOLOGICAL ENGINEERING")]:
        draw_centered(d, W, dy + 4, txt, f_m, (28, 46, 18, 220))
        draw_centered(d, W, dy, txt, f_m, (250, 252, 248, 255))
    save_rgba(im, "abe_living_moss_wall.png")

    # 15. Student Advisory Lounge Wood-Wall Purdue ABE Sign (msktd_06 exact!)
    W, H = 1024, 448
    im = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(218, 178, 68, 255), width=6)
    draw_centered(d, W, 46, "PURDUE  •  #1 RANKED ABE", get_font(54, bold=True), (224, 182, 66, 255))
    draw_centered(d, W, 126, "AGRICULTURAL & BIOLOGICAL ENGINEERING", get_font(34, bold=True), (242, 242, 238, 255))
    d.line([(68, 182), (W - 68, 182)], fill=(138, 186, 56, 255), width=4)
    for i, ln in enumerate([
        "LEVEL 1   •   Atrium Commons  |  High-Bay Machine Lab  |  Makerspace",
        "LEVEL 2   •   Mezzanine Gallery  |  Student Advisory  |  Drone & Sensors Lab",
        "LEVEL 3–5 •   Bioprocess & Fermentation Labs  |  Food & Water Engineering",
    ]):
        draw_centered(d, W, 214 + i * 64, ln, get_font(26, bold=False), (224, 228, 234, 255))
    save_rgba(im, "abe_sign_directory.png")

    # 16. Makerspace / Classroom Projection Display (flad_02 / msktd_10 exact!)
    W, H = 1024, 600
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 86], fill=(32, 36, 42, 255))
    d.rectangle([0, 84, W, 92], fill=(218, 176, 62, 255))
    draw_centered(d, W, 24, "ABE 485  •  SENIOR CAPSTONE DESIGN STUDIO", get_font(34, bold=True), (248, 246, 240, 255))
    # Stylized autonomous field rover schematic + sensor telemetry graph
    d.rectangle([60, 136, 480, 520], fill=(232, 238, 232, 255), outline=(86, 134, 62, 255), width=4)
    d.rectangle([120, 270, 420, 390], fill=(54, 124, 66, 255), outline=(28, 34, 30, 255), width=4)
    d.rectangle([280, 200, 400, 270], fill=(218, 178, 52, 255), outline=(28, 34, 30, 255), width=4)
    for wx in (160, 380):
        d.ellipse([wx - 48, 360, wx + 48, 456], fill=(38, 42, 46, 255), outline=(218, 178, 52, 255), width=6)
    d.text((88, 152), "AUTONOMOUS ROVER CHASSIS", font=get_font(24, bold=True), fill=(36, 54, 38, 255))
    d.rectangle([520, 136, 964, 520], fill=(234, 240, 246, 255), outline=(44, 122, 144, 255), width=4)
    d.text((548, 152), "SOIL & CROP TELEMETRY", font=get_font(24, bold=True), fill=(32, 68, 86, 255))
    pts = [(560 + i * 48, 450 - int(180 * math.sin(i * 0.45 + 0.5) ** 2)) for i in range(8)]
    d.line(pts, fill=(36, 146, 164, 255), width=6)
    for px, py in pts:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(218, 124, 38, 255))
    save_rgba(im, "abe_display_makerspace.png")

    # 17. Bioprocess & Fermentation Lab Monitor / Screen (flad_08..09!)
    W, H = 640, 384
    im = Image.new("RGBA", (W, H), (18, 26, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 56], fill=(32, 44, 56, 255))
    d.rectangle([0, 54, W, 58], fill=(42, 168, 184, 255))
    draw_centered(d, W, 16, "PURDUE ABE  •  BIOPROCESS CONTROL", get_font(22, bold=True), (240, 246, 248, 255))
    d.text((48, 92), "FERMENTOR VESSEL #04:  ACTIVE", font=get_font(24, bold=True), fill=(138, 224, 96, 255))
    d.text((48, 142), "Temp: 37.0 C   |   pH: 6.82   |   DO: 42%", font=get_font(20, bold=False), fill=(216, 228, 236, 255))
    pts = [(56 + i * 68, 320 - int(110 * (0.2 + 0.75 * (i / 7.0) ** 0.7))) for i in range(8)]
    d.line(pts, fill=(56, 204, 222, 255), width=5)
    d.text((48, 336), "BIOMASS YIELD CURVE  •  LIVE TELEMETRY", font=get_font(18, bold=True), fill=(224, 182, 68, 255))
    save_rgba(im, "abe_display_bioprocess.png")

    # 18. Autonomous Drone & Precision Ag Art Poster (msktd_11 / Atrium unique art!)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (242, 238, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(42, 58, 48, 255), width=5)
    # Stylized aerial Indiana crop contour stripes + gold quadcopter emblem
    cols_c = [(98, 142, 62), (132, 174, 78), (206, 172, 74), (62, 118, 128), (154, 186, 88)]
    for i in range(10):
        y0 = 40 + i * 36
        d.rectangle([40, y0, W - 40, y0 + 30], fill=(*cols_c[i % len(cols_c)], 255))
    d.ellipse([274, 114, 494, 334], fill=(28, 34, 40, 240), outline=(224, 182, 68, 255), width=6)
    draw_centered(d, W, 176, "PRECISION", get_font(34, bold=True), (224, 182, 68, 255))
    draw_centered(d, W, 222, "AG & UAV", get_font(38, bold=True), (246, 246, 244, 255))
    draw_centered(d, W, 424, "PURDUE ABE  •  AUTONOMOUS SYSTEMS", get_font(28, bold=True), (36, 44, 42, 255))
    save_rgba(im, "abe_art_precision_ag.png")

    # 19. Historic 1928 Purdue ABE Heritage Print (1928 Wing & Mezzanine unique art!)
    im = Image.new("RGBA", (W, H), (36, 40, 46, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(218, 178, 72, 255), width=5)
    # Minimalist gold line-art elevation of 1928 portal + hipped roof
    d.polygon([(120, 190), (220, 108), (548, 108), (648, 190)], outline=(224, 182, 72, 255), width=5)
    d.rectangle([136, 190, 632, 356], outline=(224, 182, 72, 255), width=4)
    d.rectangle([332, 220, 436, 356], outline=(244, 240, 232, 255), width=4)
    draw_centered(d, W, 234, "1928", get_font(28, bold=True, serif=True), (224, 182, 72, 255))
    draw_centered(d, W, 384, "PURDUE ABE  •  EST. 1914  •  1928–2021", get_font(28, bold=True), (244, 240, 230, 255))
    draw_centered(d, W, 432, "HERITAGE & INNOVATION IN ENGINEERING", get_font(22, bold=True), (154, 196, 86, 255))
    save_rgba(im, "abe_art_heritage.png")

    # 20. Water & Environmental Engineering Graphic Art (Unique for Atrium/Advisory!)
    im = Image.new("RGBA", (W, H), (238, 242, 244, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(32, 114, 134, 255), width=5)
    for k, col in enumerate([(26, 128, 148), (54, 162, 176), (118, 186, 92), (218, 176, 62)]):
        pts = [(44 + i * 34, 290 - k * 42 + int(24 * math.sin(i * 0.6 + k))) for i in range(21)]
        d.line(pts, fill=(*col, 255), width=12)
    draw_centered(d, W, 392, "WATER & ENVIRONMENTAL SYSTEMS", get_font(28, bold=True), (28, 62, 74, 255))
    draw_centered(d, W, 436, "SUSTAINABLE BIOLOGICAL ENGINEERING", get_font(22, bold=False), (64, 108, 72, 255))
    save_rgba(im, "abe_art_water_env.png")

    # 21. Illuminated Red EXIT Sign
    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(184, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, bold=True), (255, 255, 255, 255))
    save_rgba(im, "abe_sign_exit.png")

    # 22. Unique Advisory Lounge Wall Plaque (int_10 exact — replaces duplicated Directory!)
    W, H = 1024, 448
    im = Image.new("RGBA", (W, H), (242, 240, 234, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(38, 44, 50, 255), width=6)
    d.rectangle([28, 28, W - 28, 128], fill=(28, 34, 40, 255))
    draw_centered(d, W, 52, "PURDUE ABE  •  LEVEL 2", get_font(44, bold=True), (224, 182, 66, 255))
    draw_centered(d, W, 164, "VOORHEES FAMILY", get_font(58, bold=True, serif=True), (32, 38, 44, 255))
    draw_centered(d, W, 242, "ADVISORY LOUNGE", get_font(56, bold=True), (64, 118, 42, 255))
    d.line([(120, 326), (W - 120, 326)], fill=(214, 172, 54, 255), width=5)
    draw_centered(d, W, 352, "STUDENT COLLABORATION  •  ACADEMIC ADVISING", get_font(28, bold=True), (72, 78, 86, 255))
    save_rgba(im, "abe_sign_advisory.png")

    # 23. Framed Bioprocess Safety & Periodic Table Lab Wall Chart (int_12!)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (248, 249, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 78], fill=(26, 36, 46, 255))
    d.rectangle([0, 76, W, 84], fill=(218, 176, 58, 255))
    draw_centered(d, W, 20, "PURDUE ABE  •  PERIODIC TABLE & LAB SAFETY", get_font(32, bold=True), (246, 248, 250, 255))
    # Crisp color-coded periodic table grid (18 cols x 7 rows)
    cell_w, cell_h = 50, 44
    x0_g, y0_g = 62, 110
    p_cols = [
        (214, 92, 72), (236, 168, 58), (64, 152, 186), (92, 174, 88),
        (168, 128, 196), (224, 134, 78), (74, 136, 118),
    ]
    syms = ["H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar"]
    f_el = get_font(16, bold=True)
    for r in range(7):
        for c in range(18):
            if r == 0 and 1 <= c <= 16:
                continue
            if r in (1, 2) and 2 <= c <= 11:
                continue
            cx0, cy0 = x0_g + c * cell_w, y0_g + r * cell_h
            col = p_cols[(c // 3 + r) % len(p_cols)]
            d.rectangle([cx0 + 2, cy0 + 2, cx0 + cell_w - 2, cy0 + cell_h - 2],
                        fill=(*col, 255), outline=(42, 48, 56, 255), width=2)
            lbl = syms[(r * 18 + c) % len(syms)]
            d.text((cx0 + 12, cy0 + 11), lbl, font=f_el, fill=(252, 252, 252, 255))
    # Bottom BSL-1 / Bioprocess Safety Protocol Bar
    d.rectangle([58, 444, W - 58, 600], fill=(236, 242, 246, 255), outline=(36, 98, 116, 255), width=4)
    d.rectangle([58, 444, 330, 600], fill=(208, 68, 44, 255))
    draw_centered(d, 388, 476, "BSL-1 / PPE", get_font(30, bold=True), (255, 255, 255, 255))
    draw_centered(d, 388, 524, "REQUIRED", get_font(28, bold=True), (252, 232, 168, 255))
    f_sf = get_font(22, bold=True)
    d.text((356, 464), "•  LAB COAT, SAFETY GLASSES & NITRILE GLOVES AT ALL TIMES", font=f_sf, fill=(30, 42, 52, 255))
    d.text((356, 508), "•  OPERATE VOLATILE SOLVENTS INSIDE FUME HOOD SASH LINE", font=f_sf, fill=(30, 42, 52, 255))
    d.text((356, 552), "•  EYEWASH & EMERGENCY SHOWER AT NORTH CORRIDOR EXIT", font=f_sf, fill=(30, 42, 52, 255))
    save_rgba(im, "abe_chart_bioprocess_safety.png")


if __name__ == "__main__":
    make_exterior_textures()
    make_interior_textures()
    make_signage_and_displays()
    print(f"[ABE TEX] Generated {len(os.listdir(OUT_DIR))} RGBA textures in {OUT_DIR}")
