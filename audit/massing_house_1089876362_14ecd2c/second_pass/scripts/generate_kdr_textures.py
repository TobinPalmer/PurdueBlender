import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BID = "massing_house_1089876362_14ecd2c"
TEX_DIR = f"audit/{BID}/second_pass/textures"
os.makedirs(TEX_DIR, exist_ok=True)

def load_font(size, bold=True, serif=False):
    cands = []
    if serif:
        cands += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
    cands += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_centered(dr, cx, cy, txt, font, fill):
    bb = dr.textbbox((0, 0), txt, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    dr.text((cx - w / 2 - bb[0], cy - h / 2 - bb[1]), txt, font=font, fill=fill)

# 1. Coursed Indiana Limestone Ashlar (2048x1024 seamless)
def make_limestone():
    rng = random.Random(1886)
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (142, 136, 124, 255))
    dr = ImageDraw.Draw(im)
    y = 0
    row_hs = [86, 68, 96, 74, 88, 64, 92, 78, 84, 70, 94, 76, 54]
    for rh in row_hs:
        if y >= H:
            break
        h = min(rh, H - y)
        x = 0
        off = rng.randint(0, 140)
        x = -off
        while x < W:
            bw = rng.randint(155, 310)
            # Rich weathered Indiana buff-tan limestone variation matching 2023-07 GSV
            base = rng.randint(138, 168)
            r = min(195, base + rng.randint(6, 16))
            g = min(188, base + rng.randint(0, 8))
            b = max(92, base - rng.randint(12, 24))
            dr.rectangle([x + 3, y + 3, x + bw - 3, y + h - 3], fill=(r, g, b, 255))
            # Subtle chiselled ashlar texture flecks inside block
            for _ in range(18):
                fx = rng.randint(max(0, x + 5), min(W - 1, x + bw - 5))
                fy = rng.randint(y + 5, y + h - 5)
                d = rng.randint(-14, 10)
                dr.rectangle([fx, fy, fx + rng.randint(4, 18), fy + rng.randint(2, 6)],
                             fill=(max(80, min(235, r + d)), max(80, min(230, g + d)), max(75, min(220, b + d)), 255))
            x += bw
        y += h
    im = im.filter(ImageFilter.GaussianBlur(radius=0.6))
    im.save(f"{TEX_DIR}/kdr_limestone_ashlar.png")

# 2. Charcoal-Slate Architectural Shingle Roof (1024x1024 seamless)
def make_slate():
    rng = random.Random(1921)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (36, 38, 42, 255))
    dr = ImageDraw.Draw(im)
    rows = 16
    rh = H // rows
    for r_i in range(rows):
        y = r_i * rh
        off = (r_i % 2) * 64
        for c_i in range(-1, 9):
            x = c_i * 128 + off
            v = rng.randint(36, 52)
            col = (v, v + rng.randint(1, 3), v + rng.randint(3, 7), 255)
            dr.rectangle([x + 2, y + 2, x + 126, y + rh - 3], fill=col)
            # Bottom shadow lap edge
            dr.rectangle([x + 2, y + rh - 6, x + 126, y + rh - 2], fill=(28, 30, 34, 255))
    im.save(f"{TEX_DIR}/kdr_slate_roof.png")

# 3. Pale Warm-Cream Tudor Stucco (1024x1024)
def make_stucco():
    rng = random.Random(1905)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (222, 219, 210, 255))
    dr = ImageDraw.Draw(im)
    for _ in range(9000):
        x = rng.randint(0, W - 1); y = rng.randint(0, H - 1)
        d = rng.randint(-12, 10)
        sz = rng.randint(2, 9)
        dr.ellipse([x, y, x + sz, y + sz], fill=(222 + d, 219 + d, 210 + d, 255))
    im = im.filter(ImageFilter.GaussianBlur(radius=1.0))
    im.save(f"{TEX_DIR}/kdr_stucco_cream.png")

# 4. Carved Limestone Front Terrace Plinth "Κ Δ Ρ" (1024x512)
def make_terrace_plinth():
    im = Image.new("RGBA", (1024, 512), (156, 148, 132, 255))
    dr = ImageDraw.Draw(im)
    rng = random.Random(42)
    for _ in range(3500):
        x, y = rng.randint(0, 1023), rng.randint(0, 511)
        d = rng.randint(-12, 10)
        dr.rectangle([x, y, x + rng.randint(3, 12), y + rng.randint(2, 5)],
                     fill=(156 + d, 148 + d, 132 + d, 255))
    dr.rectangle([38, 38, 986, 474], outline=(112, 106, 94, 255), width=8)
    dr.rectangle([48, 48, 976, 464], outline=(176, 168, 152, 255), width=4)
    fnt = load_font(220, bold=True, serif=True)
    draw_centered(dr, 516, 256, "Κ Δ Ρ", fnt, (182, 174, 158, 255))
    draw_centered(dr, 510, 250, "Κ Δ Ρ", fnt, (68, 62, 54, 255))
    im.save(f"{TEX_DIR}/kdr_terrace_kdr_plinth.png")

# 5. NW Turret Princeton Orange "Κ Ρ / Δ" Alpha-Mapped Direct-on-Limestone Letters (1024x1024 transparent BG!)
def make_nw_turret_letters():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    fnt = load_font(380, bold=True, serif=True)
    orange = (218, 78, 22, 255)
    shad = (68, 24, 8, 210)
    # Classic KDR triangular layout matching gsv_01/gsv_08 directly over coursed limestone (NO flat sticker box!)
    for ch, cx, cy in [("Κ", 300, 330), ("Ρ", 724, 330), ("Δ", 512, 675)]:
        draw_centered(dr, cx + 10, cy + 12, ch, fnt, shad)
        draw_centered(dr, cx, cy, ch, fnt, orange)
    im.save(f"{TEX_DIR}/kdr_nw_turret_letters.png")

# 6. SW Turret Carved Circular Limestone KDR Crest Medallion (1024x1024)
def make_sw_crest_medallion():
    im = Image.new("RGBA", (1024, 1024), (154, 146, 130, 255))
    dr = ImageDraw.Draw(im)
    dr.ellipse([90, 90, 934, 934], fill=(134, 126, 112, 255), outline=(82, 76, 66, 255), width=22)
    dr.ellipse([150, 150, 874, 874], fill=(164, 156, 140, 255), outline=(102, 96, 86, 255), width=12)
    # Heraldic shield polygon
    sh = [(310, 260), (714, 260), (714, 560), (512, 780), (310, 560)]
    dr.polygon(sh, fill=(154, 146, 132, 255), outline=(88, 82, 72, 255))
    dr.line([(512, 260), (512, 775)], fill=(96, 90, 78, 255), width=12)
    dr.line([(310, 480), (714, 480)], fill=(96, 90, 78, 255), width=12)
    f_sm = load_font(120, bold=True, serif=True)
    draw_centered(dr, 512, 470, "ΚΔΡ", f_sm, (82, 76, 66, 255))
    f_mo = load_font(56, bold=True, serif=True)
    draw_centered(dr, 512, 835, "1921", f_mo, (98, 92, 82, 255))
    im.save(f"{TEX_DIR}/kdr_sw_crest_medallion.png")

# 7. Left & Right Middlebury Blue Porch Bench Backrests (1024x384)
def make_bench_textures():
    blue = (32, 54, 88, 255)
    for fn, mode in [("kdr_bench_left_kdr.png", "kdr"), ("kdr_bench_right_crest.png", "crest")]:
        im = Image.new("RGBA", (1024, 384), blue)
        dr = ImageDraw.Draw(im)
        # Horizontal plank seams
        for py in (96, 192, 288):
            dr.rectangle([0, py - 4, 1024, py + 4], fill=(24, 42, 72, 255))
        if mode == "kdr":
            fnt = load_font(230, bold=True, serif=True)
            draw_centered(dr, 516, 196, "Κ Δ Ρ", fnt, (24, 38, 66, 255))
            draw_centered(dr, 512, 192, "Κ Δ Ρ", fnt, (232, 112, 42, 255))
        else:
            # Painted KDR Crest shield on blue wood planks
            sh = [(412, 54), (612, 54), (612, 232), (512, 336), (412, 232)]
            dr.polygon(sh, fill=(230, 112, 40, 255), outline=(235, 228, 210, 255))
            sh2 = [(432, 74), (592, 74), (592, 224), (512, 310), (432, 224)]
            dr.polygon(sh2, fill=(32, 58, 98, 255), outline=(228, 184, 76, 255))
            f_c = load_font(76, bold=True, serif=True)
            draw_centered(dr, 512, 168, "ΚΔΡ", f_c, (244, 206, 98, 255))
            f_s = load_font(34, bold=True)
            draw_centered(dr, 512, 245, "THETA", f_s, (238, 234, 224, 255))
        im.save(f"{TEX_DIR}/{fn}")

# 8. Interior Heraldic Crest Plaque (1024x1024)
def make_interior_crest():
    im = Image.new("RGBA", (1024, 1024), (28, 50, 88, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, 996, 996], outline=(218, 174, 72, 255), width=16)
    dr.rectangle([52, 52, 972, 972], outline=(228, 108, 38, 255), width=6)
    f_top = load_font(62, bold=True, serif=True)
    f_sub = load_font(30, bold=True)
    f_mid = load_font(104, bold=True, serif=True)
    draw_centered(dr, 512, 138, "KAPPA DELTA RHO", f_top, (244, 236, 214, 255))
    draw_centered(dr, 512, 206, "THETA CHAPTER • PURDUE UNIVERSITY", f_sub, (232, 128, 54, 255))
    # Central heraldic shield
    sh = [(290, 270), (734, 270), (734, 595), (512, 775), (290, 595)]
    dr.polygon(sh, fill=(224, 106, 36, 255), outline=(232, 192, 86, 255))
    sh2 = [(322, 302), (702, 302), (702, 578), (512, 732), (322, 578)]
    dr.polygon(sh2, fill=(22, 42, 76, 255), outline=(232, 192, 86, 255))
    draw_centered(dr, 512, 460, "Κ Δ Ρ", f_mid, (242, 206, 104, 255))
    draw_centered(dr, 512, 560, "EST. 1905 • THETA 1921", load_font(24, bold=True), (235, 228, 214, 255))
    draw_centered(dr, 512, 875, "HONOR SUPER OMNIA", load_font(54, bold=True, serif=True), (242, 206, 104, 255))
    im.save(f"{TEX_DIR}/kdr_crest_shield_wall.png")

# 9. Framed Brother Composite Wall (1536x1024)
def make_composite():
    im = Image.new("RGBA", (1536, 1024), (24, 34, 52, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, 1508, 996], outline=(214, 174, 82, 255), width=12)
    draw_centered(dr, 768, 98, "KAPPA DELTA RHO • THETA CHAPTER", load_font(56, bold=True, serif=True), (244, 236, 218, 255))
    draw_centered(dr, 768, 154, "PURDUE UNIVERSITY • 1134 NORTHWESTERN AVE • 2025–2026", load_font(30, bold=True), (228, 126, 56, 255))
    rng = random.Random(2026)
    cols, rows = 9, 4
    mx, my = 110, 215
    cw, ch = (1536 - 2 * mx) // cols, (940 - my) // rows
    for r in range(rows):
        for c in range(cols):
            x = mx + c * cw + 14
            y = my + r * ch + 10
            pw, ph = cw - 28, ch - 34
            # Portrait backdrop + jacket + head silhouette
            dr.rectangle([x, y, x + pw, y + ph], fill=(44, 58, 82, 255), outline=(196, 162, 86, 255), width=3)
            # Suit shoulders
            dr.pieslice([x + 10, y + ph - 58, x + pw - 10, y + ph + 38], 180, 360, fill=(24, 28, 36, 255))
            # White shirt + tie
            dr.polygon([(x + pw // 2 - 12, y + ph - 48), (x + pw // 2 + 12, y + ph - 48), (x + pw // 2, y + ph - 12)], fill=(230, 232, 236, 255))
            # Head oval
            skin = (rng.randint(175, 220), rng.randint(135, 175), rng.randint(105, 145), 255)
            dr.ellipse([x + pw // 2 - 20, y + 18, x + pw // 2 + 20, y + 66], fill=skin)
            # Nameplate bar
            dr.rectangle([x + 8, y + ph + 6, x + pw - 8, y + ph + 16], fill=(214, 178, 92, 255))
    im.save(f"{TEX_DIR}/kdr_composite_wall.png")

# 10. Dining Hall Horizontal Banner (1536x768)
def make_banner():
    im = Image.new("RGBA", (1536, 768), (28, 52, 92, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([32, 32, 1504, 736], outline=(232, 114, 42, 255), width=18)
    dr.rectangle([62, 62, 1474, 706], outline=(232, 194, 90, 255), width=8)
    draw_centered(dr, 768, 225, "Κ Δ Ρ", load_font(190, bold=True, serif=True), (236, 120, 44, 255))
    draw_centered(dr, 768, 420, "KAPPA DELTA RHO", load_font(96, bold=True, serif=True), (246, 240, 226, 255))
    draw_centered(dr, 768, 535, "HONOR SUPER OMNIA", load_font(62, bold=True, serif=True), (236, 198, 94, 255))
    draw_centered(dr, 768, 625, "THETA CHAPTER • PURDUE UNIVERSITY • EST. 1921", load_font(38, bold=True), (218, 224, 236, 255))
    im.save(f"{TEX_DIR}/kdr_banner_dining.png")

# 11. Framed Purdue Heritage Art Print (1024x768)
def make_purdue_art():
    im = Image.new("RGBA", (1024, 768), (242, 236, 222, 255))
    dr = ImageDraw.Draw(im)
    # Matting & golden sunset sky over Purdue Bell Tower silhouette
    dr.rectangle([64, 56, 960, 620], fill=(214, 168, 94, 255))
    dr.rectangle([64, 56, 960, 360], fill=(78, 108, 152, 255))
    dr.rectangle([64, 240, 960, 420], fill=(162, 134, 118, 255))
    dr.rectangle([64, 480, 960, 620], fill=(46, 76, 48, 255))
    # Iconic Purdue Bell Tower brick spire
    dr.rectangle([470, 180, 554, 560], fill=(138, 62, 48, 255))
    dr.rectangle([456, 165, 568, 190], fill=(196, 186, 164, 255))
    dr.rectangle([488, 196, 536, 256], fill=(38, 42, 52, 255))
    dr.polygon([(470, 165), (512, 92), (554, 165)], fill=(116, 48, 38, 255))
    dr.rectangle([64, 56, 960, 620], outline=(42, 36, 30, 255), width=8)
    draw_centered(dr, 512, 675, "PURDUE UNIVERSITY • WEST LAFAYETTE", load_font(42, bold=True, serif=True), (38, 34, 30, 255))
    draw_centered(dr, 512, 722, "BELL TOWER & CAMPUS HERITAGE", load_font(26, bold=True), (118, 86, 42, 255))
    im.save(f"{TEX_DIR}/kdr_purdue_art.png")

# 12 & 13. White Subway Wall Tile & Ceramic Mosaic Floor Tile (1024x1024)
def make_tiles():
    # Subway tile
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (156, 160, 166, 255))
    dr = ImageDraw.Draw(im)
    rows = 16
    rh = H // rows
    tw = 128
    for r in range(rows):
        off = (r % 2) * (tw // 2)
        for c in range(-1, W // tw + 2):
            x = c * tw + off
            y = r * rh
            dr.rectangle([x + 3, y + 3, x + tw - 3, y + rh - 3], fill=(240, 242, 244, 255))
    im.save(f"{TEX_DIR}/kdr_subway_tile.png")

    # Ceramic mosaic checkerboard/grid bathroom floor tile
    im2 = Image.new("RGBA", (W, H), (138, 142, 148, 255))
    dr2 = ImageDraw.Draw(im2)
    sz = 64
    for r in range(H // sz):
        for c in range(W // sz):
            x, y = c * sz, r * sz
            dark = ((r + c) % 4 == 0)
            col = (74, 82, 92, 255) if dark else (228, 226, 220, 255)
            dr2.rectangle([x + 3, y + 3, x + sz - 3, y + sz - 3], fill=col)
    im2.save(f"{TEX_DIR}/kdr_floor_tile.png")

    # Commercial Kitchen Terracotta Quarry Tile Floor Grid (1024x1024)
    rng_q = random.Random(303)
    im3 = Image.new("RGBA", (W, H), (72, 64, 60, 255))
    dr3 = ImageDraw.Draw(im3)
    qs = 128
    for r in range(H // qs):
        for c in range(W // qs):
            x, y = c * qs, r * qs
            d = rng_q.randint(-10, 10)
            dr3.rectangle([x + 4, y + 4, x + qs - 4, y + qs - 4], fill=(138 + d, 72 + d // 2, 56 + d // 2, 255))
    im3.save(f"{TEX_DIR}/kdr_quarry_tile.png")

# 14. Flag Texture: US Flag & KDR Middlebury Blue/Orange Chapter Flag (1024x512)
def make_flags():
    # US Flag
    im = Image.new("RGBA", (1024, 512), (242, 242, 244, 255))
    dr = ImageDraw.Draw(im)
    sh = 512 / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle([0, int(i * sh), 1024, int((i + 1) * sh)], fill=(178, 34, 52, 255))
    dr.rectangle([0, 0, 410, int(7 * sh)], fill=(28, 52, 102, 255))
    for r in range(5):
        for c in range(6):
            cx = 36 + c * 66; cy = 28 + r * 52
            dr.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(244, 244, 246, 255))
    im.save(f"{TEX_DIR}/kdr_us_flag.png")

    # KDR Chapter Flag
    im2 = Image.new("RGBA", (1024, 512), (28, 56, 108, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle([0, 0, 1024, 72], fill=(232, 108, 34, 255))
    dr2.rectangle([0, 440, 1024, 512], fill=(232, 108, 34, 255))
    draw_centered(dr2, 512, 256, "Κ Δ Ρ", load_font(230, bold=True, serif=True), (248, 244, 234, 255))
    im2.save(f"{TEX_DIR}/kdr_chapter_flag.png")

if __name__ == "__main__":
    make_limestone()
    make_slate()
    make_stucco()
    make_terrace_plinth()
    make_nw_turret_letters()
    make_sw_crest_medallion()
    make_bench_textures()
    make_interior_crest()
    make_composite()
    make_banner()
    make_purdue_art()
    make_tiles()
    make_flags()
    fns = sorted(os.listdir(TEX_DIR))
    print(f"Generated {len(fns)} RGBA textures in {TEX_DIR}: {fns}")
