"""Generate crisp, anti-aliased RGBA textures (signage, CAD screens, EOC maps,
historical art, and architectural PBR maps) for R159 Purdue Police Department /
Oliver Perkins Terry House (TERY).

Run with Linux Python3 (Pillow):
  python3 audit/massing_purdue_police_department_19f467e/second_pass/generate_tery_textures.py
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(HERE, "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_BOLD = "/mnt/c/Windows/Fonts/segoeuib.ttf"
FONT_REG = "/mnt/c/Windows/Fonts/segoeui.ttf"
FONT_SERIF = "/mnt/c/Windows/Fonts/georgiab.ttf"
FONT_ARIAL_B = "/mnt/c/Windows/Fonts/arialbd.ttf"


def _font(path, size):
    if os.path.isfile(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _text_center(draw, w, y, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(((w - tw) / 2, y - th / 2), text, font=font, fill=fill)


def _save(img, name):
    path = os.path.join(TEX_DIR, f"{name}.png")
    img.convert("RGBA").save(path, "PNG")
    print(f"[TEX] Wrote {path} ({img.size[0]}x{img.size[1]})")


# ---------------------------------------------------------------------------
# 1. Architectural Surface PBR Textures (Seamless Tileable)
# ---------------------------------------------------------------------------
def make_brick_textures():
    """Seamless 1024x1024 Purdue red-brown running-bond brick albedo + bump map."""
    w, h = 1024, 1024
    albedo = Image.new("RGBA", (w, h), (150, 142, 128, 255))  # Warm limestone mortar
    bump = Image.new("RGBA", (w, h), (42, 42, 42, 255))      # Recessed mortar
    da = ImageDraw.Draw(albedo)
    db = ImageDraw.Draw(bump)

    rng = random.Random(1957)
    rows = 16
    cols = 6
    row_h = h / rows
    col_w = w / cols
    mortar_y = 6
    mortar_x = 6

    # Authentic Purdue West Lafayette 1957 warm dark red-brown kiln-varied brick palette
    palette = [
        (128, 52, 36),
        (114, 44, 30),
        (142, 60, 41),
        (102, 40, 28),
        (134, 56, 38),
        (118, 49, 34),
        (92, 36, 26),
        (146, 66, 44),
    ]

    for r in range(rows):
        y0 = int(round(r * row_h)) + mortar_y // 2
        y1 = int(round((r + 1) * row_h)) - mortar_y // 2
        offset = (col_w * 0.5) if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 1):
            x0 = int(round(c * col_w + offset)) + mortar_x // 2
            x1 = int(round((c + 1) * col_w + offset)) - mortar_x // 2
            base = palette[rng.randrange(len(palette))]
            jitter = rng.randint(-8, 8)
            col = (
                max(20, min(240, base[0] + jitter)),
                max(15, min(220, base[1] + jitter // 2)),
                max(12, min(200, base[2] + jitter // 2)),
                255,
            )
            da.rectangle([x0, y0, x1, y1], fill=col)
            bv = rng.randint(190, 232)
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv, 255))
            # Subtle kiln speckling / horizontal firing striations inside each brick
            bx0, bx1 = max(0, x0), min(w - 1, x1)
            by0, by1 = max(0, y0), min(h - 1, y1)
            if bx1 - bx0 < 8 or by1 - by0 < 8:
                continue
            for _ in range(18):
                sx = rng.randint(bx0, bx1 - 4)
                sy = rng.randint(by0, by1 - 3)
                sw = rng.randint(4, 18)
                sh = rng.randint(2, 5)
                d = rng.randint(-14, 10)
                sc = (
                    max(15, min(240, col[0] + d)),
                    max(12, min(220, col[1] + d // 2)),
                    max(10, min(200, col[2] + d // 2)),
                    255,
                )
                da.rectangle([sx, sy, min(x1, sx + sw), min(y1, sy + sh)], fill=sc)
                sb = max(120, min(250, bv + d))
                db.rectangle([sx, sy, min(x1, sx + sw), min(y1, sy + sh)], fill=(sb, sb, sb, 255))

    _save(albedo, "TERY_Tex_Brick_Albedo")
    _save(bump, "TERY_Tex_Brick_Bump")


def make_terrazzo_texture():
    """Seamless warm Mid-Century Purdue speckled terrazzo tile with brass divider strips."""
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (186, 179, 166, 255))
    dr = ImageDraw.Draw(im)
    rng = random.Random(1961)
    chips = [
        (134, 126, 114, 255),
        (214, 208, 196, 255),
        (96, 90, 82, 255),
        (164, 146, 120, 255),
        (74, 72, 68, 255),
        (228, 224, 214, 255),
    ]
    for _ in range(4200):
        cx = rng.randint(0, w - 1)
        cy = rng.randint(0, h - 1)
        rx = rng.randint(2, 7)
        ry = rng.randint(2, 6)
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=chips[rng.randrange(len(chips))])
    # Crisp thin brass/bronze terrazzo divider joints (2x2 grid)
    for pos in (0, w // 2):
        dr.rectangle([pos, 0, pos + 4, h], fill=(154, 134, 88, 255))
        dr.rectangle([0, pos, w, pos + 4], fill=(154, 134, 88, 255))
    _save(im, "TERY_Tex_Terrazzo")


def make_act_ceiling_texture():
    """Seamless 2x4 suspended acoustic ceiling tile grid."""
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (228, 226, 220, 255))
    dr = ImageDraw.Draw(im)
    rng = random.Random(1994)
    # Fine acoustic pinholes
    for _ in range(5500):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        v = rng.randint(188, 216)
        dr.rectangle([x, y, x + 2, y + 2], fill=(v, v - 1, v - 3, 255))
    # Aluminum T-bar grid (4 columns x 2 rows = 2x4 tile proportions)
    grid_col = (176, 178, 180, 255)
    for gx in range(0, w, w // 4):
        dr.rectangle([gx, 0, gx + 8, h], fill=grid_col)
    for gy in range(0, h, h // 2):
        dr.rectangle([0, gy, w, gy + 8], fill=grid_col)
    _save(im, "TERY_Tex_ACT_Ceiling")


def make_carpet_texture():
    """Seamless charcoal commercial modular carpet tile texture."""
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), (58, 62, 70, 255))
    dr = ImageDraw.Draw(im)
    rng = random.Random(173)
    # Subtle woven linear loop texture alternating per 256px modular tile
    for ty in range(2):
        for tx in range(2):
            x0, y0 = tx * 256, ty * 256
            horiz = ((tx + ty) % 2 == 0)
            for k in range(0, 256, 4):
                shade = rng.randint(-6, 6)
                c = (58 + shade, 62 + shade, 70 + shade, 255)
                if horiz:
                    dr.line([(x0, y0 + k), (x0 + 255, y0 + k)], fill=c, width=2)
                else:
                    dr.line([(x0 + k, y0), (x0 + k, y0 + 255)], fill=c, width=2)
            # Subtle tile seam
            dr.rectangle([x0, y0, x0 + 255, y0 + 255], outline=(46, 50, 56, 255), width=2)
    _save(im, "TERY_Tex_Carpet")


def make_restroom_tile_texture():
    """Seamless commercial light-gray porcelain tile grid."""
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), (192, 194, 192, 255))
    dr = ImageDraw.Draw(im)
    rng = random.Random(205)
    n = 4
    step = w // n
    for r in range(n):
        for c in range(n):
            d = rng.randint(-6, 6)
            col = (192 + d, 194 + d, 192 + d, 255)
            dr.rectangle([c * step + 3, r * step + 3, (c + 1) * step - 3, (r + 1) * step - 3], fill=col)
    for k in range(0, w, step):
        dr.rectangle([k, 0, k + 4, h], fill=(138, 140, 142, 255))
        dr.rectangle([0, k, w, k + 4], fill=(138, 140, 142, 255))
    _save(im, "TERY_Tex_Restroom_Tile")


# ---------------------------------------------------------------------------
# 2. Crisp Anti-Aliased Signage, Screens, Maps & Historic Artwork
# ---------------------------------------------------------------------------
def make_all_graphics():
    gold = (207, 185, 145, 255)        # Official Purdue Boilermaker Gold
    bright_gold = (232, 206, 138, 255)
    aged_gold = (162, 132, 74, 255)
    cream = (245, 240, 230, 255)
    white = (252, 252, 254, 255)
    blk = (20, 22, 26, 255)
    navy = (18, 30, 50, 255)
    bronze = (38, 31, 26, 255)
    red = (192, 34, 30, 255)
    grn = (44, 204, 96, 255)
    cyan = (72, 206, 242, 255)

    # 1. East Entrance Pier Bronze/Black Architectural Plaque (clean, authentic)
    im = Image.new("RGBA", (1280, 512), blk)
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1266, 498], outline=gold, width=8)
    dr.rectangle([30, 30, 1250, 482], outline=aged_gold, width=3)
    dr.rectangle([60, 272, 1220, 278], fill=gold)
    _text_center(dr, 1280, 108, "PURDUE UNIVERSITY", _font(FONT_BOLD, 66), bright_gold)
    _text_center(dr, 1280, 198, "POLICE DEPARTMENT", _font(FONT_BOLD, 82), white)
    _text_center(dr, 1280, 342, "OLIVER PERKINS TERRY HOUSE  •  TERY", _font(FONT_BOLD, 44), cream)
    _text_center(dr, 1280, 418, "205 S. MARTIN JISCHKE DRIVE   |   EMERGENCY 911", _font(FONT_REG, 36), gold)
    _save(im, "TERY_Sign_East_Canopy")

    # 2. South Monument Purdue Standard Bronze & Gold Plaque
    im = Image.new("RGBA", (1280, 640), bronze)
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 1262, 622], outline=gold, width=10)
    dr.rectangle([36, 36, 1244, 604], outline=aged_gold, width=4)
    dr.rectangle([100, 326, 1180, 334], fill=gold)
    _text_center(dr, 1280, 126, "PURDUE UNIVERSITY", _font(FONT_SERIF, 68), bright_gold)
    _text_center(dr, 1280, 234, "POLICE DEPARTMENT", _font(FONT_BOLD, 88), cream)
    _text_center(dr, 1280, 416, "OLIVER PERKINS TERRY HOUSE", _font(FONT_BOLD, 54), bright_gold)
    _text_center(dr, 1280, 512, "205 S. MARTIN JISCHKE DR.  •  ESTABLISHED 1957", _font(FONT_REG, 38), cream)
    _save(im, "TERY_Sign_South_Monument")

    # 3. Lobby Front Desk Header Sign
    im = Image.new("RGBA", (1280, 320), navy)
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1268, 308], outline=gold, width=8)
    _text_center(dr, 1280, 108, "PURDUE POLICE  •  RECORDS & FRONT DESK", _font(FONT_BOLD, 54), white)
    _text_center(dr, 1280, 212, "24/7 NON-EMERGENCY: (765) 494-8221   |   EMERGENCY: 911", _font(FONT_REG, 38), bright_gold)
    _save(im, "TERY_Sign_Lobby_Desk")

    # 4. PUPD Shield Crest Plaque
    im = Image.new("RGBA", (768, 960), blk)
    dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, 746, 938], outline=gold, width=12)
    dr.rectangle([42, 42, 726, 918], outline=aged_gold, width=4)
    # Heraldic shield polygon
    shield = [
        (164, 150), (604, 150), (604, 510),
        (540, 640), (384, 756), (228, 640), (164, 510),
    ]
    dr.polygon(shield, fill=navy, outline=bright_gold)
    for i in range(len(shield)):
        dr.line([shield[i], shield[(i + 1) % len(shield)]], fill=bright_gold, width=12)
    # Inner gold seal ring
    dr.ellipse([264, 300, 504, 540], fill=aged_gold, outline=bright_gold, width=8)
    dr.ellipse([288, 324, 480, 516], fill=navy, outline=gold, width=4)
    _text_center(dr, 768, 224, "PURDUE", _font(FONT_SERIF, 62), bright_gold)
    _text_center(dr, 768, 420, "PUPD", _font(FONT_BOLD, 64), cream)
    _text_center(dr, 768, 602, "POLICE", _font(FONT_SERIF, 58), bright_gold)
    _text_center(dr, 768, 836, "WEST LAFAYETTE  •  EST. 1869", _font(FONT_BOLD, 34), cream)
    _save(im, "TERY_Crest_PUPD")

    # 5. Historic 1957 Terry House Framed Architectural Illustration
    im = Image.new("RGBA", (1024, 680), (240, 234, 220, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 1006, 662], outline=bronze, width=10)
    dr.rectangle([38, 38, 986, 642], outline=aged_gold, width=3)
    # Sky & campus lawn
    dr.rectangle([74, 76, 950, 310], fill=(184, 210, 232, 255))
    dr.rectangle([74, 310, 950, 448], fill=(144, 174, 126, 255))
    # 1957 Terry House Mid-Century facade illustration
    dr.rectangle([120, 220, 904, 340], fill=(138, 56, 38, 255))
    dr.rectangle([112, 198, 912, 224], fill=(172, 48, 34, 255))
    dr.rectangle([110, 194, 914, 200], fill=bronze)
    # Silver rooftop cylindrical duct
    dr.rectangle([156, 172, 876, 194], fill=(198, 204, 210, 255), outline=(120, 126, 134, 255), width=2)
    # Ribbon glazing + spandrel panels
    for bx in range(148, 868, 36):
        if 420 <= bx <= 584:
            continue
        dr.rectangle([bx, 228, bx + 28, 294], fill=(54, 74, 92, 255))
        dr.line([(bx, 276), (bx + 28, 276)], fill=(116, 102, 84, 255), width=2)
        dr.rectangle([bx, 298, bx + 28, 336], fill=(164, 124, 88, 255))
    # Projecting East canopy w/ 3-bay X-cross-bracing
    dr.rectangle([404, 178, 608, 210], fill=(182, 50, 36, 255), outline=bronze, width=2)
    dr.rectangle([414, 304, 540, 340], fill=(136, 54, 38, 255))
    dr.rectangle([410, 296, 544, 306], fill=(212, 204, 188, 255))
    for i in range(4):
        px = 418 + i * 38
        dr.rectangle([px, 210, px + 5, 298], fill=blk)
        if i < 3:
            dr.line([(px + 2, 212), (px + 38, 296)], fill=blk, width=3)
            dr.line([(px + 38, 212), (px + 2, 296)], fill=blk, width=3)
    dr.rectangle([552, 224, 598, 340], fill=(28, 32, 38, 255))
    _text_center(dr, 1024, 514, "OLIVER PERKINS TERRY HOUSE (1957)", _font(FONT_SERIF, 44), bronze)
    _text_center(dr, 1024, 578, "PURDUE UNIVERSITY POLICE DEPARTMENT  •  WEST LAFAYETTE, INDIANA", _font(FONT_REG, 26), (92, 68, 42, 255))
    _save(im, "TERY_Art_Terry1957")

    # 6. 911 Public Safety CAD Dispatch Screen
    im = Image.new("RGBA", (1280, 640), (12, 18, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 1280, 56], fill=(20, 38, 66, 255))
    dr.text((24, 12), "PURDUE 911 CAD  •  PUBLIC SAFETY DISPATCH OPS  •  LIVE", font=_font(FONT_BOLD, 28), fill=cyan)
    dr.text((1030, 14), "SYS: NOMINAL", font=_font(FONT_BOLD, 24), fill=grn)
    # Left interactive GIS patrol map
    dr.rectangle([18, 72, 700, 620], fill=(16, 26, 40, 255), outline=(56, 98, 142, 255), width=3)
    for gx in range(60, 680, 56):
        dr.line([(gx, 76), (gx, 616)], fill=(28, 46, 70, 255), width=2)
    for gy in range(116, 600, 52):
        dr.line([(22, gy), (696, gy)], fill=(28, 46, 70, 255), width=2)
    dr.line([(90, 580), (620, 110)], fill=(74, 142, 206, 255), width=7)
    dr.line([(40, 340), (680, 340)], fill=(74, 142, 206, 255), width=6)
    dr.line([(360, 88), (360, 608)], fill=(64, 124, 184, 255), width=5)
    for (mx, my, r, c, lbl) in [
        (360, 340, 16, grn, "TERY HQ"),
        (490, 230, 13, (242, 192, 44, 255), "U-17"),
        (220, 440, 13, red, "ALERT"),
        (520, 450, 12, cyan, "U-24"),
    ]:
        dr.ellipse([mx - r, my - r, mx + r, my + r], fill=c, outline=white, width=2)
        dr.text((mx + 20, my - 10), lbl, font=_font(FONT_BOLD, 18), fill=white)
    dr.text((34, 84), "WEST LAFAYETTE SECTOR MAP  •  TERY 173", font=_font(FONT_BOLD, 20), fill=bright_gold)
    # Right upper active patrol unit queue
    dr.rectangle([720, 72, 1262, 354], fill=(15, 23, 36, 255), outline=(56, 98, 142, 255), width=3)
    dr.text((738, 84), "ACTIVE CAMPUS UNITS  •  PATROL", font=_font(FONT_BOLD, 22), fill=cyan)
    units = [
        ("UNIT 12  |  S. MARTIN JISCHKE DR  |  CLEAR", grn),
        ("UNIT 17  |  STATE ST & GRANT      |  ENROUTE", (242, 192, 44, 255)),
        ("UNIT 24  |  STADIUM MALL          |  ON SCENE", cyan),
        ("UNIT 31  |  HILLENBRAND / RES     |  CLEAR", grn),
        ("PUFD 01  |  STATION 1 STANDBY     |  READY", white),
        ("EMS  04  |  DISCOVERY PARK        |  CLEAR", grn),
    ]
    for idx, (lbl, col) in enumerate(units):
        ry = 122 + idx * 36
        dr.rectangle([738, ry + 4, 752, ry + 22], fill=col)
        dr.text((764, ry), lbl, font=_font(FONT_REG, 20), fill=white)
    # Right lower 4 CCTV monitor feeds
    for i in range(4):
        fx = 720 + (i % 2) * 276
        fy = 372 + (i // 2) * 126
        dr.rectangle([fx, fy, fx + 264, fy + 116], fill=(22, 30, 42, 255), outline=(82, 118, 148, 255), width=2)
        dr.rectangle([fx + 10, fy + 38, fx + 254, fy + 106], fill=(38, 52, 68, 255))
        dr.text((fx + 14, fy + 8), f"CAM 0{i+1}  •  LIVE", font=_font(FONT_BOLD, 18), fill=grn)
    _save(im, "TERY_CAD_Screen")

    # 7. EOC Campus Incident Command Wall Map
    im = Image.new("RGBA", (1536, 768), (238, 234, 224, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1522, 754], outline=navy, width=10)
    dr.rectangle([24, 24, 1512, 108], fill=navy)
    _text_center(dr, 1536, 66, "PURDUE OFFICE OF EMERGENCY PREPAREDNESS  •  CAMPUS EOC", _font(FONT_BOLD, 40), bright_gold)
    # Map canvas
    dr.rectangle([48, 130, 1110, 720], fill=(220, 228, 214, 255), outline=(84, 96, 108, 255), width=4)
    for rx in [210, 430, 670, 910]:
        dr.rectangle([rx, 134, rx + 18, 716], fill=(166, 170, 176, 255))
    for ry in [260, 430, 588]:
        dr.rectangle([52, ry, 1106, ry + 18], fill=(166, 170, 176, 255))
    blocks = [
        (82, 162, 186, 240, (156, 84, 66, 255)),
        (248, 162, 404, 240, (156, 84, 66, 255)),
        (468, 166, 642, 240, (120, 148, 114, 255)),
        (712, 164, 886, 242, (156, 84, 66, 255)),
        (248, 300, 402, 406, (192, 56, 44, 255)),
        (468, 300, 640, 408, (156, 84, 66, 255)),
        (712, 302, 884, 408, (156, 84, 66, 255)),
        (248, 470, 404, 564, (156, 84, 66, 255)),
        (468, 474, 640, 564, (120, 148, 114, 255)),
        (712, 472, 886, 564, (156, 84, 66, 255)),
    ]
    for x0, y0, x1, y1, col in blocks:
        dr.rectangle([x0, y0, x1, y1], fill=col, outline=(88, 52, 42, 255), width=2)
    dr.ellipse([302, 330, 348, 376], fill=red, outline=white, width=4)
    dr.text((264, 384), "TERY HQ (1215)", font=_font(FONT_BOLD, 20), fill=blk)
    dr.text((714, 344), "MEMORIAL MALL", font=_font(FONT_BOLD, 20), fill=white)
    dr.text((478, 508), "DISCOVERY PARK", font=_font(FONT_BOLD, 20), fill=blk)
    # Right legend panel
    dr.rectangle([1136, 130, 1488, 720], fill=(248, 246, 240, 255), outline=navy, width=4)
    dr.text((1162, 152), "INCIDENT ZONES", font=_font(FONT_BOLD, 30), fill=navy)
    zones = [
        ("ZONE 1  •  NORTH RES", red),
        ("ZONE 2  •  CORE ACAD", (212, 152, 32, 255)),
        ("ZONE 3  •  SOUTH AG", grn),
        ("ZONE 4  •  DISCOVERY", (42, 112, 186, 255)),
        ("EOC CMD •  TERY 176", navy),
    ]
    for idx, (lbl, col) in enumerate(zones):
        ly = 226 + idx * 82
        dr.rectangle([1162, ly, 1196, ly + 34], fill=col)
        dr.text((1210, ly + 2), lbl, font=_font(FONT_BOLD, 22), fill=blk)
    _save(im, "TERY_EOC_Map")

    # 8. Patrol Roll-Call Briefing Whiteboard
    im = Image.new("RGBA", (1280, 640), (248, 250, 252, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1268, 628], outline=(118, 124, 132, 255), width=10)
    dr.rectangle([26, 26, 1254, 108], fill=navy)
    _text_center(dr, 1280, 67, "PUPD PATROL ROLL CALL  •  SHIFT BRIEFING", _font(FONT_BOLD, 42), white)
    dr.rectangle([638, 124, 644, 604], fill=(186, 192, 198, 255))
    dr.text((54, 140), "SECTOR ASSIGNMENTS", font=_font(FONT_BOLD, 32), fill=navy)
    for idx, line in enumerate([
        "S1  •  Stadium & Ross-Ade Complex",
        "S2  •  Academic Core & Memorial Mall",
        "S3  •  Residence Halls West",
        "S4  •  Discovery Park & VOSS Plaza",
    ]):
        dr.text((54, 206 + idx * 66), line, font=_font(FONT_REG, 28), fill=(36, 40, 48, 255))
    dr.text((54, 504), "RADIO CH-1  •  PRIMARY DISPATCH", font=_font(FONT_BOLD, 28), fill=red)
    dr.text((678, 140), "DAILY ADVISORIES", font=_font(FONT_BOLD, 32), fill=navy)
    for idx, line in enumerate([
        "•  Jischke Dr. Pedestrian Crosswalks",
        "•  VOSS Solar Plaza Foot Patrol",
        "•  Safe Walk Escort: (765) 494-8221",
        "•  Weather: Clear  64°F  Winds SW 8",
    ]):
        dr.text((678, 206 + idx * 66), line, font=_font(FONT_REG, 28), fill=(36, 40, 48, 255))
    dr.text((678, 504), "SUPERVISOR: SGT. ON DUTY (RM 170)", font=_font(FONT_BOLD, 28), fill=navy)
    _save(im, "TERY_Whiteboard_Briefing")

    # 9. Wall AED Cabinet Plaque
    im = Image.new("RGBA", (512, 512), white)
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 498, 498], outline=red, width=16)
    dr.rectangle([30, 30, 482, 152], fill=red)
    _text_center(dr, 512, 92, "AED", _font(FONT_BOLD, 96), white)
    dr.ellipse([178, 198, 334, 354], fill=red)
    dr.rectangle([240, 224, 272, 328], fill=white)
    dr.rectangle([204, 260, 308, 292], fill=white)
    _text_center(dr, 512, 404, "DEFIBRILLATOR", _font(FONT_BOLD, 44), blk)
    _text_center(dr, 512, 456, "EMERGENCY USE ONLY", _font(FONT_BOLD, 26), red)
    _save(im, "TERY_Sign_AED")

    # 10. Illuminated Green EXIT Sign
    im = Image.new("RGBA", (512, 192), (16, 20, 22, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 502, 182], outline=(192, 196, 200, 255), width=8)
    dr.rectangle([24, 24, 488, 168], fill=(10, 44, 24, 255))
    _text_center(dr, 512, 96, "◄  EXIT  ►", _font(FONT_BOLD, 78), (92, 255, 138, 255))
    _save(im, "TERY_Sign_Exit")

    # 11. 911 Communications Restricted Entry Sign
    im = Image.new("RGBA", (1024, 340), navy)
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1012, 328], outline=gold, width=8)
    dr.rectangle([20, 20, 1004, 114], fill=red)
    _text_center(dr, 1024, 67, "AUTHORIZED PERSONNEL ONLY", _font(FONT_BOLD, 48), white)
    _text_center(dr, 1024, 188, "911 COMMUNICATIONS  •  ROOM 173", _font(FONT_BOLD, 46), cream)
    _text_center(dr, 1024, 266, "KEYCARD & DISPATCH CLEARANCE REQUIRED", _font(FONT_REG, 32), bright_gold)
    _save(im, "TERY_Sign_Dispatch")

    # 12. Purdue Blue Light Emergency Phone Column Graphic
    im = Image.new("RGBA", (320, 960), (18, 48, 116, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 308, 948], outline=white, width=8)
    dr.rectangle([28, 36, 292, 162], fill=(246, 248, 252, 255))
    _text_center(dr, 320, 99, "HELP", _font(FONT_BOLD, 74), red)
    for idx, ch in enumerate("EMERGENCY"):
        _text_center(dr, 320, 224 + idx * 62, ch, _font(FONT_BOLD, 56), white)
    _text_center(dr, 320, 822, "PURDUE", _font(FONT_BOLD, 44), bright_gold)
    _text_center(dr, 320, 882, "POLICE", _font(FONT_BOLD, 44), white)
    _save(im, "TERY_Sign_BlueLight")

    # 13. Mid-Century Charcoal & Purdue Gold Executive Rug
    im = Image.new("RGBA", (768, 768), (48, 51, 58, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 750, 750], outline=(176, 146, 84, 255), width=22)
    dr.rectangle([58, 58, 710, 710], outline=(104, 90, 66, 255), width=10)
    for y in range(84, 684, 28):
        dr.rectangle([84, y, 684, y + 6], fill=(60, 64, 72, 255))
    for x in range(84, 684, 56):
        dr.rectangle([x, 84, x + 6, 684], fill=(74, 70, 64, 255))
    dr.rectangle([200, 200, 568, 568], outline=(188, 158, 92, 255), width=12)
    _save(im, "TERY_Rug_Office")

    # 14. Records Vault & Evidence Intake Sign
    im = Image.new("RGBA", (1024, 340), bronze)
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1012, 328], outline=gold, width=8)
    _text_center(dr, 1024, 114, "RECORDS VAULT & EVIDENCE", _font(FONT_BOLD, 54), cream)
    _text_center(dr, 1024, 224, "CHAIN OF CUSTODY  •  RESTRICTED ACCESS", _font(FONT_REG, 36), bright_gold)
    _save(im, "TERY_Sign_Vault")


def main():
    make_brick_textures()
    make_terrazzo_texture()
    make_act_ceiling_texture()
    make_carpet_texture()
    make_restroom_tile_texture()
    make_all_graphics()
    print(f"[TEX] All textures generated successfully in {TEX_DIR}")


if __name__ == "__main__":
    main()
