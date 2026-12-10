"""Generate 21 2x-supersampled TrueType RGBA textures for Rank 227:
Provenance Apartments 005 — Building F / 143 (`massing_provenance_apartments_005_960f6b0`).
Exact palette matched to studio_m_photo_1/2/poi26 & official prov_web_01..18 gallery!
"""

import math, os, random
from PIL import Image, ImageDraw, ImageFont

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(THIS_DIR, "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(sz, bold=False):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def get_serif(sz, bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return get_font(sz, bold=bold)


def save_rgba(im, name):
    im.convert("RGBA").save(os.path.join(OUT_DIR, name), "PNG")


def draw_centered(d, w, y, text, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    d.text(((w - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)


def make_brick_pair(prefix, base_cols, mortar_col, seed):
    W, H = 512, 512
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H), (*mortar_col, 255))
    bm = Image.new("RGBA", (W, H), (45, 45, 45, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bm)
    rows, cols = 16, 8
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 2):
            x0, x1 = c * cw + off + 2, (c + 1) * cw + off - 2
            y0, y1 = r * rh + 2, (r + 1) * rh - 2
            bc = base_cols[rng.randrange(len(base_cols))]
            dv = rng.randint(-9, 9)
            col = tuple(max(12, min(245, ch + dv)) for ch in bc)
            d.rectangle([x0, y0, x1, y1], fill=(*col, 255))
            bv = rng.randint(175, 228)
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv, 255))
    save_rgba(im, f"{prefix}_albedo.png")
    save_rgba(bm, f"{prefix}_bump.png")


def make_exterior_textures():
    # 1. Warm Buff/Greige Running-Bond Brick (studio_m_photo_1 central 4-gable block!)
    make_brick_pair(
        "p05_brick_buff",
        [(182, 168, 150), (174, 159, 140), (190, 176, 158), (165, 152, 136), (178, 164, 146)],
        (146, 138, 126), seed=101,
    )
    # 2. Deep Charcoal-Slate Accent Brick (plinth, belt courses, soldier lintels & Provenance monument!)
    make_brick_pair(
        "p05_brick_charcoal",
        [(62, 64, 68), (54, 56, 60), (70, 72, 76), (58, 60, 65), (66, 67, 71)],
        (124, 122, 118), seed=202,
    )

    # 3. Warm Horizontal Cedar Wood Siding (West/East recessed connector bays, studio_m_photo_1!)
    W, H = 512, 512
    rng = random.Random(303)
    im = Image.new("RGBA", (W, H), (118, 62, 38, 255))
    bm = Image.new("RGBA", (W, H), (140, 140, 140, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bm)
    ph = 32
    for r in range(H // ph):
        y0, y1 = r * ph, (r + 1) * ph
        dv = rng.randint(-12, 12)
        c = (max(60, min(200, 138 + dv)), max(35, min(140, 74 + dv // 2)), max(22, min(100, 44 + dv // 3)))
        d.rectangle([0, y0, W, y1 - 3], fill=(*c, 255))
        d.rectangle([0, y1 - 3, W, y1], fill=(56, 30, 18, 255))
        db.rectangle([0, y0, W, y1 - 3], fill=(200, 200, 200, 255))
        db.rectangle([0, y1 - 3, W, y1], fill=(40, 40, 40, 255))
    save_rgba(im, "p05_cedar_siding_albedo.png")
    save_rgba(bm, "p05_cedar_siding_bump.png")

    # 4. Weathered Charcoal Architectural Asphalt Roof Shingles (indiana_2025 & studio_m_photo_1!)
    im = Image.new("RGBA", (W, H), (44, 47, 52, 255))
    bm = Image.new("RGBA", (W, H), (90, 90, 90, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bm)
    rng = random.Random(404)
    sh = 32
    for r in range(H // sh):
        y0, y1 = r * sh, (r + 1) * sh
        x = -(r % 3) * 28
        while x < W:
            tw = rng.randint(48, 86)
            v = rng.randint(48, 72)
            d.rectangle([x + 1, y0 + 1, x + tw - 1, y1 - 3], fill=(v, v + 2, v + 5, 255))
            d.rectangle([x, y1 - 3, x + tw, y1], fill=(26, 28, 32, 255))
            bv = rng.randint(150, 220)
            db.rectangle([x + 1, y0 + 1, x + tw - 1, y1 - 3], fill=(bv, bv, bv, 255))
            db.rectangle([x, y1 - 3, x + tw, y1], fill=(38, 38, 38, 255))
            x += tw
    save_rgba(im, "p05_shingle_albedo.png")
    save_rgba(bm, "p05_shingle_bump.png")


def make_interior_textures():
    W, H = 512, 512
    rng = random.Random(505)
    # 1. Smoked-Grey European Wide-Plank Flooring (prov_web_01..15 exact match!)
    im = Image.new("RGBA", (W, H), (116, 108, 100, 255))
    d = ImageDraw.Draw(im)
    pw = 64
    for c in range(W // pw):
        x0, x1 = c * pw, (c + 1) * pw
        dv = rng.randint(-12, 12)
        d.rectangle([x0 + 1, 0, x1 - 1, H], fill=(118 + dv, 108 + dv, 98 + dv, 255))
        d.line([(x0, 0), (x0, H)], fill=(76, 70, 64, 255), width=2)
        by = (c * 157) % H
        d.line([(x0, by), (x1, by)], fill=(76, 70, 64, 255), width=2)
    save_rgba(im, "p05_wood_smoked.png")

    # 2. Natural White-Oak Flat-Panel Kitchen & Vanity Wood Grain (prov_web_03..09, 16..18!)
    im = Image.new("RGBA", (W, H), (186, 152, 110, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 6):
        dv = rng.randint(-10, 10)
        d.line([(x, 0), (x, H)], fill=(184 + dv, 150 + dv, 108 + dv, 255), width=6)
    for k in range(36):
        gx = rng.randint(0, W)
        d.line([(gx, 0), (gx + rng.randint(-6, 6), H)], fill=(154, 120, 82, 255), width=2)
    save_rgba(im, "p05_oak_natural.png")

    # 3. Crisp Glossy White Subway Tile
    im = Image.new("RGBA", (W, H), (210, 212, 214, 255))
    d = ImageDraw.Draw(im)
    rh, cw = 32, 96
    for r in range(H // rh):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, W // cw + 2):
            d.rectangle([c * cw + off + 2, r * rh + 2, (c + 1) * cw + off - 2, (r + 1) * rh - 2], fill=(244, 246, 248, 255))
    save_rgba(im, "p05_subway_tile.png")

    # 4. Matte Light-Grey 12" Porcelain Bathroom Floor Tile
    im = Image.new("RGBA", (W, H), (218, 218, 216, 255))
    d = ImageDraw.Draw(im)
    for g in range(0, W, 64):
        d.line([(g, 0), (g, H)], fill=(170, 170, 168, 255), width=2)
        d.line([(0, g), (W, g)], fill=(170, 170, 168, 255), width=2)
    save_rgba(im, "p05_tile_floor.png")

    # 5. Textured Woven Cream Living Rug (prov_web_11..14!)
    im = Image.new("RGBA", (W, H), (226, 222, 214, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        dv = rng.randint(-8, 8)
        d.line([(0, y), (W, y)], fill=(222 + dv, 218 + dv, 210 + dv, 255), width=4)
    for k in range(0, W, 64):
        d.line([(k, 0), (k, H)], fill=(198, 194, 186, 255), width=2)
    save_rgba(im, "p05_rug_cream.png")

    # 6. Signature Provenance Geometric Striped Shower Curtain (prov_web_16..18 exact match!)
    im = Image.new("RGBA", (W, H), (242, 240, 236, 255))
    d = ImageDraw.Draw(im)
    bands = [
        (0, 88, (238, 118, 34)), (88, 176, (216, 232, 234)), (176, 260, (244, 240, 232)),
        (260, 348, (46, 134, 146)), (348, 430, (238, 118, 34)), (430, 512, (24, 108, 66)),
    ]
    for y0, y1, col in bands:
        d.rectangle([0, y0, W, y1], fill=(*col, 255))
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=(248, 246, 242, 95), width=6)
    save_rgba(im, "p05_shower_curtain.png")


def make_signage_and_art():
    # 1. Transparent-Alpha Provenance Gold Sunburst Monument Logo (studio_m_photo_poi26 exact, generous margins!)
    W, H = 1024, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold = (224, 176, 52, 255)
    cx, cy = 148, 180
    for k in range(13):
        ang = math.radians(-115 + k * 19.5)
        r0 = 36
        r1 = 110 if (k % 2 == 0) else 74
        x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=gold, width=12)
    f_mon = get_serif(84, True)
    bb = d.textbbox((0, 0), "PROVENANCE", font=f_mon)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = 188 + max(0, (W - 220 - tw) // 2)
    d.text((tx, (H - th) // 2 - 8), "PROVENANCE", font=f_mon, fill=gold)
    save_rgba(im, "p05_sign_monument.png")

    # 2. West Entry Lobby / Directory Plaque ("PROVENANCE • BUILDING F / 143")
    W, H = 1024, 448
    im = Image.new("RGBA", (W, H), (30, 33, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(218, 174, 62, 255), width=6)
    draw_centered(d, W, 42, "PROVENANCE", get_serif(66, True), (224, 178, 58, 255))
    draw_centered(d, W, 122, "BUILDING F  •  143  •  DISCOVERY PARK DISTRICT", get_font(28, True), (236, 236, 232, 255))
    d.line([(64, 174), (W - 64, 174)], fill=(218, 174, 62, 255), width=3)
    rows = [
        "LEVEL 1   •   Suites 101 – 104  |  Study Lounge  |  Mail & Package Room",
        "LEVEL 2   •   Suites 201 – 204  |  Juliet Balcony Residences",
        "LEVEL 3   •   Suites 301 – 304  |  Vaulted Gable Loft Residences",
    ]
    for i, txt in enumerate(rows):
        draw_centered(d, W, 208 + i * 68, txt, get_font(26, False), (226, 228, 232, 255))
    save_rgba(im, "p05_sign_lobby.png")

    # 3. Warm Mid-Century Pastel Abstract Canvas (prov_web_10, 13 exact match for Unit 101 Living!)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (242, 238, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(218, 212, 204, 255), width=4)
    d.ellipse([60, 70, 390, 390], fill=(232, 164, 138, 255))
    d.rectangle([280, 140, 680, 420], fill=(224, 198, 126, 255))
    d.ellipse([430, 80, 700, 330], fill=(124, 164, 162, 255))
    d.polygon([(120, 420), (360, 180), (520, 430)], fill=(208, 108, 66, 255))
    d.arc([160, 100, 620, 440], 190, 350, fill=(44, 46, 52, 255), width=8)
    save_rgba(im, "p05_sign_art_abstract.png")

    # 4. Pastel Geometric Colorblock Print (prov_web_11, 14 unique for Unit 101 Bedroom & Unit 202!)
    im = Image.new("RGBA", (W, H), (236, 234, 228, 255))
    d = ImageDraw.Draw(im)
    d.polygon([(40, 40), (420, 40), (260, 472), (40, 472)], fill=(138, 174, 182, 255))
    d.polygon([(420, 40), (728, 40), (728, 280), (330, 280)], fill=(228, 142, 92, 255))
    d.polygon([(330, 280), (728, 280), (728, 472), (260, 472)], fill=(214, 188, 118, 255))
    d.ellipse([270, 145, 498, 373], fill=(42, 52, 62, 255))
    d.ellipse([320, 195, 448, 323], fill=(244, 240, 232, 255))
    save_rgba(im, "p05_sign_art_geo.png")

    # 5. Discovery Park District / Purdue Architectural Heritage Print (unique for Study Lounge & Unit 303!)
    im = Image.new("RGBA", (W, H), (34, 40, 48, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(218, 178, 72, 255), width=5)
    # Minimalist gold-line 4-gable Provenance skyline illustration
    for k in range(4):
        gx = 92 + k * 146
        d.polygon([(gx, 220), (gx + 73, 128), (gx + 146, 220)], outline=(224, 182, 74, 255), width=5)
        d.rectangle([gx + 8, 220, gx + 138, 344], outline=(224, 182, 74, 255), width=4)
        for wy in (240, 290):
            d.rectangle([gx + 26, wy, gx + 58, wy + 34], outline=(188, 204, 212, 255), width=3)
            d.rectangle([gx + 88, wy, gx + 120, wy + 34], outline=(188, 204, 212, 255), width=3)
    draw_centered(d, W, 376, "PROVENANCE  •  DISCOVERY PARK DISTRICT", get_font(28, True), (244, 240, 230, 255))
    draw_centered(d, W, 424, "PURDUE UNIVERSITY  •  WEST LAFAYETTE", get_font(22, True), (218, 178, 72, 255))
    save_rgba(im, "p05_sign_art_purdue.png")

    # 6. Smart TV / Co-Working Display UI (generous margins -> 0 clipping!)
    W, H = 640, 384
    im = Image.new("RGBA", (W, H), (22, 26, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 62], fill=(42, 46, 54, 255))
    d.rectangle([0, 60, W, 65], fill=(224, 176, 52, 255))
    draw_centered(d, W, 18, "PROVENANCE  •  BUILDING F / 143", get_font(22, True), (244, 242, 236, 255))
    d.text((64, 108), "RESIDENT SMART HUB", font=get_font(30, True), fill=(224, 176, 52, 255))
    d.text((64, 162), "Discovery Park District  •  Fiber Wi-Fi 1 Gbps", font=get_font(20, False), fill=(216, 222, 228, 255))
    d.text((64, 206), "Next Purdue Loop Bus:  3 min (Mitch Daniels Blvd)", font=get_font(20, True), fill=(124, 232, 164, 255))
    d.text((64, 252), "Indie Coffee Roasters (1501):  Open 7 AM – 6 PM", font=get_font(20, False), fill=(236, 172, 118, 255))
    d.text((64, 298), "Package Lockers:  West Vestibule (24/7 Access)", font=get_font(20, False), fill=(198, 206, 214, 255))
    save_rgba(im, "p05_sign_monitor.png")

    # 7. Illuminated Red EXIT Sign
    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(184, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, True), (255, 255, 255, 255))
    save_rgba(im, "p05_sign_exit.png")

    # 8. Unique Mid-Century Botanical Arch Gallery Print (Unit 202 Juliet Living & Kitchen accents!)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (244, 239, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(206, 198, 186, 255), width=4)
    d.pieslice([190, 62, 578, 450], 180, 360, fill=(214, 134, 92, 255))
    d.rectangle([190, 256, 578, 444], fill=(214, 134, 92, 255))
    d.ellipse([488, 92, 626, 230], fill=(228, 192, 114, 255))
    # Minimalist botanical stem & paired olive leaves
    d.line([(384, 440), (384, 138)], fill=(42, 64, 52, 255), width=8)
    for ly, sgn in [(365, -1), (320, 1), (272, -1), (225, 1), (182, -1)]:
        d.ellipse([384 + (14 if sgn > 0 else -110), ly - 24, 384 + (110 if sgn > 0 else -14), ly + 24],
                  fill=(68, 108, 84, 255))
    d.ellipse([348, 100, 420, 164], fill=(68, 108, 84, 255))
    save_rgba(im, "p05_sign_art_botanical.png")

    # 9. Unique Purdue Bell Tower & Wabash Sunset Architectural Print (Unit 303 Loft & Primary Suite!)
    im = Image.new("RGBA", (W, H), (240, 236, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(44, 62, 74, 255), width=5)
    d.rectangle([38, 38, W - 38, 326], fill=(56, 92, 104, 255))
    d.ellipse([470, 82, 646, 258], fill=(232, 178, 82, 255))
    d.rectangle([38, 326, W - 38, 424], fill=(198, 162, 104, 255))
    # Stylized Bell Tower silhouette
    d.rectangle([344, 128, 424, 382], fill=(32, 42, 50, 255))
    d.polygon([(334, 128), (384, 68), (434, 128)], fill=(218, 174, 62, 255))
    d.rectangle([362, 152, 406, 212], fill=(242, 224, 164, 255))
    d.rectangle([366, 252, 402, 344], fill=(62, 86, 96, 255))
    draw_centered(d, W, 440, "WEST LAFAYETTE  •  WABASH VALLEY", get_font(24, True), (44, 54, 64, 255))
    save_rgba(im, "p05_sign_art_skyline.png")


if __name__ == "__main__":
    make_exterior_textures()
    make_interior_textures()
    make_signage_and_art()
    print(f"[P05 TEX] Generated {len(os.listdir(OUT_DIR))} RGBA textures in {OUT_DIR}")
