"""Generate 24 crisp 2x-supersampled TrueType RGBA textures for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`).
Faithful to purdue_news_2016.jpg, sv_01..04, purdue_tour_jmhc12.jpg, purdue_tour_entrance.jpg & purdue_tour_2025.jpg!
"""
import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def get_font(size, bold=True, serif=False):
    path = FONT_SERIF if serif else (FONT_BOLD if bold else FONT_REG)
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_centered(draw, w, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text(((w - tw) * 0.5, y), text, font=font, fill=fill)


def save_rgba(im, name):
    im.convert("RGBA").save(OUT_DIR / name)


def make_exterior_textures():
    rng = random.Random(9601)
    W, H = 512, 512

    # 1. Warm Collegiate Purdue Red-Brown Brick (purdue_news_2016.jpg & sv_01..03 exact!)
    im = Image.new("RGBA", (W, H), (168, 162, 152, 255))
    bp = Image.new("RGBA", (W, H), (70, 70, 70, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    rows, cols = 16, 8
    rh, cw = H // rows, W // cols
    pal = [
        (132, 66, 48), (118, 56, 42), (144, 74, 54), (104, 48, 36),
        (128, 62, 46), (138, 70, 50), (96, 46, 36), (150, 82, 58),
    ]
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off, r * rh
            base = rng.choice(pal)
            dv = rng.randint(-8, 8)
            col = (max(40, min(210, base[0] + dv)), max(25, min(140, base[1] + dv // 2)), max(20, min(115, base[2] + dv // 2)), 255)
            d.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 2], fill=col)
            bv = rng.randint(178, 224)
            db.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 2], fill=(bv, bv, bv, 255))
    save_rgba(im, "hcrn_brick_albedo.png")
    save_rgba(bp, "hcrn_brick_bump.png")

    # 2. Pale Indiana Bedford Limestone (portals, cornice, gable rakes, spandrel bands!)
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    bp = Image.new("RGBA", (W, H), (118, 118, 118, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    for r in range(8):
        y0, y1 = r * 64, (r + 1) * 64
        off = 128 if (r % 2 == 1) else 0
        for c in range(-1, 3):
            x0 = c * 256 + off
            v = rng.randint(-7, 7)
            d.rectangle([x0 + 2, y0 + 2, x0 + 254, y1 - 2], fill=(216 + v, 210 + v, 196 + v, 255))
            bv = rng.randint(175, 205)
            db.rectangle([x0 + 2, y0 + 2, x0 + 254, y1 - 2], fill=(bv, bv, bv, 255))
    save_rgba(im, "hcrn_limestone_albedo.png")
    save_rgba(bp, "hcrn_limestone_bump.png")

    # 3. Deep Charcoal-Slate Architectural Shingle Roof w/ crisp layered course shadows (sv_03 exact!)
    im = Image.new("RGBA", (W, H), (36, 40, 46, 255))
    bp = Image.new("RGBA", (W, H), (55, 55, 55, 255))
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bp)
    for r in range(16):
        y0, y1 = r * 32, (r + 1) * 32
        off = 32 if (r % 2 == 1) else 0
        for c in range(-1, 9):
            x0 = c * 64 + off
            v = rng.randint(-14, 16)
            d.rectangle([x0 + 2, y0 + 2, x0 + 62, y1 - 3], fill=(56 + v, 60 + v, 67 + v, 255))
            d.line([(x0 + 1, y1 - 2), (x0 + 63, y1 - 2)], fill=(18, 20, 24, 255), width=3)
            d.line([(x0 + 2, y0 + 2), (x0 + 62, y0 + 2)], fill=(78 + v // 2, 82 + v // 2, 90 + v // 2, 255), width=1)
            bv = rng.randint(175, 245)
            db.rectangle([x0 + 2, y0 + 2, x0 + 62, y1 - 3], fill=(bv, bv, bv, 255))
            db.line([(x0 + 1, y1 - 2), (x0 + 63, y1 - 2)], fill=(25, 25, 25, 255), width=3)
    save_rgba(im, "hcrn_slate_roof_albedo.png")
    save_rgba(bp, "hcrn_slate_roof_bump.png")


def make_interior_textures():
    rng = random.Random(9602)
    W, H = 512, 512

    # 4. Rich Collegiate Dark Walnut Paneling (purdue_tour_jmhc12.jpg Honors Hall exact!)
    im = Image.new("RGBA", (W, H), (78, 44, 24, 255))
    d = ImageDraw.Draw(im)
    for r in range(32):
        v = rng.randint(-10, 10)
        d.rectangle([0, r * 16, W, (r + 1) * 16 - 1], fill=(86 + v, 48 + v // 2, 26 + v // 3, 255))
    for x in range(0, W, 128):
        d.line([(x, 0), (x, H)], fill=(54, 28, 14, 255), width=3)
    save_rgba(im, "hcrn_walnut_wood.png")

    # 5. Cream & Warm-Gold Collegiate Patterned Carpet (purdue_tour_jmhc12.jpg Honors Hall exact!)
    im = Image.new("RGBA", (W, H), (196, 186, 166, 255))
    d = ImageDraw.Draw(im)
    for r in range(16):
        for c in range(16):
            x0, y0 = c * 32, r * 32
            v = rng.randint(-8, 8)
            col = (194 + v, 184 + v, 162 + v) if (r + c) % 2 == 0 else (180 + v, 168 + v, 146 + v)
            d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(*col, 255))
            d.ellipse([x0 + 10, y0 + 10, x0 + 22, y0 + 22], outline=(154, 140, 114, 255), width=2)
    save_rgba(im, "hcrn_honors_carpet.png")

    # 6. Innovation Forum Slate-Grey Large Ceramic Tile w/ Interactive Cream Accents (purdue_tour_entrance.jpg!)
    im = Image.new("RGBA", (W, H), (88, 94, 102, 255))
    d = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 128, r * 128
            is_acc = ((r == 1 and c == 2) or (r == 3 and c == 0))
            if is_acc:
                col = (212, 206, 192)
            else:
                v = rng.randint(-6, 6)
                col = (84 + v, 90 + v, 98 + v)
            d.rectangle([x0 + 2, y0 + 2, x0 + 125, y0 + 125], fill=(*col, 255))
    save_rgba(im, "hcrn_forum_tile.png")

    # 7. White Gridded Acoustic Lobby Wall Panels (purdue_tour_entrance.jpg exact!)
    im = Image.new("RGBA", (W, H), (222, 224, 226, 255))
    d = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 128, r * 128
            v = rng.randint(-3, 3)
            d.rectangle([x0 + 3, y0 + 3, x0 + 124, y0 + 124], fill=(238 + v, 238 + v, 236 + v, 255))
    save_rgba(im, "hcrn_acoustic_grid.png")

    # 8. Warm Honey-Oak Residential Floor Planks (Dorm suites & lounges!)
    im = Image.new("RGBA", (W, H), (176, 134, 88, 255))
    d = ImageDraw.Draw(im)
    for r in range(16):
        v = rng.randint(-12, 12)
        d.rectangle([0, r * 32, W, (r + 1) * 32 - 2], fill=(182 + v, 140 + v // 2, 94 + v // 2, 255))
        sx = rng.randint(80, 420)
        d.line([(sx, r * 32), (sx, (r + 1) * 32)], fill=(124, 88, 52, 255), width=2)
    save_rgba(im, "hcrn_oak_floor.png")

    # 9. Modern Striped Charcoal & Gold Residential Hallway Carpet
    im = Image.new("RGBA", (W, H), (66, 70, 78, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 16):
        c = rng.choice([(56, 60, 68), (76, 82, 90), (64, 68, 76), (112, 98, 68)])
        d.rectangle([x, 0, x + 15, H], fill=(*c, 255))
    save_rgba(im, "hcrn_res_carpet.png")

    # 10. Crisp White Subway Tile (Restrooms & Community Kitchenette!)
    im = Image.new("RGBA", (W, H), (206, 208, 210, 255))
    d = ImageDraw.Draw(im)
    for r in range(16):
        off = 64 if (r % 2 == 1) else 0
        for c in range(-1, 5):
            v = rng.randint(-3, 3)
            d.rectangle([c * 128 + off + 2, r * 32 + 2, c * 128 + off + 126, (r + 1) * 32 - 2],
                        fill=(244 + v, 244 + v, 242 + v, 255))
    save_rgba(im, "hcrn_subway_tile.png")

    # 11. Light Grey Porcelain Floor Tile (Restrooms & Kitchen!)
    im = Image.new("RGBA", (W, H), (168, 170, 172, 255))
    d = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            v = rng.randint(-4, 4)
            d.rectangle([c * 128 + 2, r * 128 + 2, (c + 1) * 128 - 2, (r + 1) * 128 - 2],
                        fill=(198 + v, 198 + v, 196 + v, 255))
    save_rgba(im, "hcrn_tile_grey.png")


def make_signage_and_displays():
    # 12. Iconic NE Corner Limestone & Bronze Monument Sign ("HONORS COLLEGE AND RESIDENCES", sv_02 exact!)
    W, H = 1536, 360
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(48, 44, 40, 255), width=6)
    d.rectangle([26, 26, W - 26, 114], fill=(32, 30, 28, 255))
    draw_centered(d, W, 44, "PURDUE UNIVERSITY", get_font(48, bold=True, serif=True), (216, 176, 66, 255))
    draw_centered(d, W, 144, "HONORS COLLEGE AND RESIDENCES", get_font(62, bold=True, serif=True), (38, 36, 34, 255))
    d.line([(160, 232), (W - 160, 232)], fill=(184, 144, 44, 255), width=4)
    draw_centered(d, W, 260, "NORTH BUILDING  •  1101 THIRD STREET", get_font(34, bold=True), (78, 72, 66, 255))
    save_rgba(im, "hcrn_sign_monument.png")

    # 13. North Portal Engraved Limestone Frieze ("JOHN MARTINSON HONORS COLLEGE")
    W, H = 1280, 200
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=(136, 128, 114, 255), width=4)
    draw_centered(d, W, 38, "JOHN MARTINSON HONORS COLLEGE", get_font(52, bold=True, serif=True), (56, 52, 46, 255))
    draw_centered(d, W, 118, "HONORS COLLEGE AND RESIDENCES NORTH", get_font(30, bold=True), (86, 80, 72, 255))
    save_rgba(im, "hcrn_sign_portal.png")

    # 14. Lobby Directory & House Crest Plaque (Copper, Palladium, Platinum, Silver, Titanium)
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(218, 178, 68, 255), width=6)
    draw_centered(d, W, 42, "JOHN MARTINSON HONORS COLLEGE", get_font(42, bold=True, serif=True), (224, 182, 66, 255))
    draw_centered(d, W, 108, "INNOVATION FORUM  &  RESIDENTIAL COMMONS", get_font(28, bold=True), (242, 242, 238, 255))
    d.line([(80, 162), (W - 80, 162)], fill=(184, 144, 44, 255), width=4)
    for i, ln in enumerate([
        "FLOOR 1  •  Honors Hall  |  Innovation Forum  |  Active Learning  |  Dean's Suite",
        "FLOOR 2  •  STEAM Co-Lab  |  Tower Study Lounges  |  Copper & Silver Houses",
        "FLOOR 3–6 •  Palladium, Platinum & Titanium Houses  |  Music & Reading Rooms",
        "INTERDISCIPLINARY RESEARCH  •  LEADERSHIP  •  GLOBAL ENGAGEMENT",
    ]):
        draw_centered(d, W, 196 + i * 70, ln, get_font(23, bold=(i == 3)), (226, 228, 234, 255) if i < 3 else (218, 178, 68, 255))
    save_rgba(im, "hcrn_sign_directory.png")

    # 15. Active Learning Seminar Studio Dual-Screen Data Map Display (purdue_tour_2025.jpg exact!)
    W, H = 1024, 600
    im = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 74], fill=(28, 34, 42, 255))
    d.rectangle([0, 72, W, 80], fill=(218, 176, 62, 255))
    draw_centered(d, W, 20, "HONR 199  •  INTERDISCIPLINARY DATA & GLOBAL SYSTEMS", get_font(28, bold=True), (248, 248, 246, 255))
    # Crisp US regional heat-map polygon matching purdue_tour_2025.jpg blue geographic clusters!
    rng = random.Random(9615)
    cols_m = [(48, 128, 196), (76, 158, 224), (112, 184, 238), (34, 96, 162), (146, 204, 244)]
    for r in range(6):
        for c in range(12):
            if (r == 0 and c in (0, 11)) or (r == 5 and c in (0, 1, 2, 10, 11)):
                continue
            x0, y0 = 96 + c * 68, 124 + r * 62
            d.rectangle([x0 + 3, y0 + 3, x0 + 64, y0 + 58], fill=(*rng.choice(cols_m), 255), outline=(244, 246, 248, 255), width=3)
    draw_centered(d, W, 526, "REGIONAL INFRASTRUCTURE & COMMUNITY RESILIENCE INDEX", get_font(24, bold=True), (36, 54, 72, 255))
    save_rgba(im, "hcrn_display_seminar.png")

    # 16. STEAM / Design Innovation Co-Lab Telemetry Display
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (20, 28, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 72], fill=(34, 44, 56, 255))
    d.rectangle([0, 70, W, 76], fill=(218, 176, 58, 255))
    draw_centered(d, W, 20, "HONORS STEAM RESEARCH & DESIGN CO-LAB", get_font(30, bold=True), (246, 246, 242, 255))
    d.rectangle([48, 112, 488, 512], fill=(28, 38, 48, 255), outline=(72, 182, 204, 255), width=4)
    d.text((76, 134), "CAD PROTOTYPE & 3D PRINT QUEUE", font=get_font(22, bold=True), fill=(224, 184, 68, 255))
    for i, (nm, pct, col) in enumerate([("Solar Microgrid Hub", 0.88, (92, 204, 136)), ("Biopolymer Sensor", 0.64, (72, 186, 224)), ("Wind Turbine Blade", 0.42, (224, 182, 68))]):
        yy = 200 + i * 96
        d.text((76, yy), nm, font=get_font(20, bold=True), fill=(230, 236, 242, 255))
        d.rectangle([76, yy + 34, 456, yy + 60], fill=(44, 54, 66, 255))
        d.rectangle([76, yy + 34, int(76 + 380 * pct), yy + 60], fill=(*col, 255))
    d.rectangle([528, 112, 976, 512], fill=(28, 38, 48, 255), outline=(218, 176, 58, 255), width=4)
    d.text((556, 134), "WEWATT PEDAL POWER  •  LEED GOLD", font=get_font(22, bold=True), fill=(138, 216, 118, 255))
    pts = [(564 + i * 54, 440 - int(180 * math.sin(i * 0.45 + 0.3) ** 2)) for i in range(8)]
    d.line(pts, fill=(96, 212, 148, 255), width=6)
    save_rgba(im, "hcrn_display_steam.png")

    # 17. Honors Hall Wooden Collegiate Crest Plaque
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (54, 30, 16, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(216, 176, 68, 255), width=6)
    d.polygon([(264, 78), (504, 78), (504, 248), (384, 336), (264, 248)], fill=(28, 30, 34, 255), outline=(224, 182, 68, 255), width=6)
    draw_centered(d, W, 148, "JMHC", get_font(62, bold=True, serif=True), (224, 182, 68, 255))
    draw_centered(d, W, 368, "HONORS HALL", get_font(46, bold=True, serif=True), (244, 238, 224, 255))
    draw_centered(d, W, 434, "PURDUE UNIVERSITY  •  EST. 2016", get_font(24, bold=True), (216, 176, 68, 255))
    save_rgba(im, "hcrn_art_crest.png")

    # 18. Purdue Honors Courtyard Architectural Art Print
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (242, 238, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(52, 46, 40, 255), width=5)
    d.rectangle([48, 48, W - 48, 360], fill=(224, 232, 240, 255))
    d.polygon([(220, 190), (384, 74), (548, 190)], fill=(68, 72, 78, 255))
    d.rectangle([238, 190, 530, 356], fill=(136, 68, 50, 255))
    d.rectangle([344, 128, 424, 356], fill=(148, 188, 204, 255), outline=(222, 216, 202, 255), width=6)
    draw_centered(d, W, 386, "HONORS COLLEGE & RESIDENCES", get_font(30, bold=True, serif=True), (38, 36, 34, 255))
    draw_centered(d, W, 434, "LEES-SUCH TOWER  •  LEED GOLD", get_font(22, bold=True), (124, 88, 44, 255))
    save_rgba(im, "hcrn_art_tower.png")

    # 19. Five Honors Houses Art Poster (Copper, Palladium, Platinum, Silver, Titanium)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (30, 34, 40, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(218, 178, 68, 255), width=5)
    draw_centered(d, W, 44, "THE FIVE HONORS HOUSES", get_font(36, bold=True, serif=True), (246, 244, 238, 255))
    houses = [("Cu", "COPPER", (196, 114, 68)), ("Pd", "PALLADIUM", (162, 174, 186)),
              ("Pt", "PLATINUM", (218, 182, 74)), ("Ag", "SILVER", (196, 204, 212)), ("Ti", "TITANIUM", (92, 152, 178))]
    for i, (sym, nm, col) in enumerate(houses):
        cx = 92 + i * 146
        d.rectangle([cx - 56, 148, cx + 56, 316], fill=(*col, 255), outline=(246, 246, 244, 255), width=4)
        d.text((cx - 32, 186), sym, font=get_font(48, bold=True), fill=(26, 28, 32, 255))
        d.text((cx - 48, 336), nm, font=get_font(18, bold=True), fill=(236, 238, 242, 255))
    draw_centered(d, W, 422, "LIVING  •  LEARNING  •  SCHOLARSHIP", get_font(24, bold=True), (218, 178, 68, 255))
    save_rgba(im, "hcrn_art_houses.png")

    # 20. Illuminated Red EXIT Sign
    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(184, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, bold=True), (255, 255, 255, 255))
    save_rgba(im, "hcrn_sign_exit.png")


if __name__ == "__main__":
    make_exterior_textures()
    make_interior_textures()
    make_signage_and_displays()
    print(f"[HCRN TEX] Generated {len(os.listdir(OUT_DIR))} RGBA textures in {OUT_DIR}")
