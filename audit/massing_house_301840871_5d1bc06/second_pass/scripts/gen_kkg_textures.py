"""Generate 16 crisp 2x-supersampled TrueType RGBA textures for Rank 92: Kappa Kappa Gamma."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
TEX_DIR = ROOT / "audit" / "massing_house_301840871_5d1bc06" / "second_pass" / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF   = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FONT_SANS_B  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SANS    = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, sz):
    try:
        return ImageFont.truetype(path, sz)
    except Exception:
        return ImageFont.load_default()


def save_ss(im: Image.Image, name: str, scale: int = 2):
    w, h = im.size
    out = im.resize((w // scale, h // scale), Image.Resampling.LANCZOS) if scale > 1 else im
    out.save(TEX_DIR / name)


def draw_golden_key(dr: ImageDraw.Draw, cx: int, cy: int, s: float, col=(34, 30, 26, 255), accent=None):
    """Draw iconic horizontal Kappa Golden Key centered at (cx, cy) with half-width ~s."""
    # Bow (left oval ring)
    bx = cx - int(0.68 * s)
    rx, ry = int(0.24 * s), int(0.20 * s)
    dr.ellipse((bx - rx, cy - ry, bx + rx, cy + ry), outline=col, width=max(4, int(0.065 * s)))
    # Shaft
    sh_x0, sh_x1 = bx + rx - 4, cx + int(0.76 * s)
    sh_h = max(4, int(0.055 * s))
    dr.rectangle((sh_x0, cy - sh_h, sh_x1, cy + sh_h), fill=col)
    # Collar rings near bow
    for dx in (int(0.08 * s), int(0.16 * s)):
        dr.rectangle((sh_x0 + dx, cy - int(0.10 * s), sh_x0 + dx + int(0.04 * s), cy + int(0.10 * s)), fill=col)
    # Bit (right teeth pointing down)
    bit_x0, bit_x1 = cx + int(0.36 * s), cx + int(0.70 * s)
    bit_y1 = cy + int(0.24 * s)
    dr.rectangle((bit_x0, cy, bit_x1, bit_y1), fill=col)
    # Cut notch in bit
    nw = int(0.09 * s)
    ncx = (bit_x0 + bit_x1) // 2
    if accent:
        dr.rectangle((ncx - nw // 2, cy + int(0.08 * s), ncx + nw // 2, bit_y1 + 2), fill=accent)


def make_monument_sign():
    """Carved Indiana limestone courtyard lawn sign: Golden Key + Kappa Kappa Gamma + GAMMA DELTA CHAPTER."""
    W, H = 3200, 920
    im = Image.new("RGBA", (W, H), (218, 206, 180, 255))
    dr = ImageDraw.Draw(im)
    # Subtle warm limestone tonal grain
    for y in range(0, H, 4):
        dv = int(4 * math.sin(y * 0.03) + 3 * math.cos(y * 0.11))
        dr.line([(0, y), (W, y)], fill=(216 + dv, 204 + dv, 178 + dv, 255), width=4)
    # Subtle beveled stone face border
    dr.rectangle((18, 18, W - 18, H - 18), outline=(176, 162, 136, 255), width=10)
    # Top golden key emblem in dark patinated bronze
    draw_golden_key(dr, W // 2, 150, 220, col=(38, 35, 30, 255), accent=(216, 204, 178, 255))
    # Main serif title: Kappa Kappa Gamma (bold calligraphic slant via PIL affine!)
    f_main = fnt(FONT_SERIF_B, 225)
    txt = "Kappa Kappa Gamma"
    bb = dr.textbbox((0, 0), txt, font=f_main)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    # Render onto transparent layer and apply graceful 10° italic shear!
    tl = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(tl)
    tx, ty = (W - tw) // 2 - bb[0], 60
    tdr.text((tx + 5, ty + 5), txt, font=f_main, fill=(238, 228, 206, 255))
    tdr.text((tx, ty), txt, font=f_main, fill=(30, 28, 26, 255))
    tl = tl.transform(tl.size, Image.Transform.AFFINE, (1, 0.16, -32, 0, 1, 0), resample=Image.Resampling.BICUBIC)
    im.alpha_composite(tl, (0, 240))
    # Sub-line: ——— GAMMA DELTA CHAPTER ———
    f_sub = fnt(FONT_SERIF_B, 92)
    sub = "GAMMA DELTA CHAPTER"
    sb = dr.textbbox((0, 0), sub, font=f_sub)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    sx, sy = (W - sw) // 2, 680
    dr.text((sx, sy), sub, font=f_sub, fill=(38, 35, 32, 255))
    # Flanking incised stone rules
    ry = sy + sh // 2 + 8
    dr.line([(160, ry), (sx - 44, ry)], fill=(48, 44, 38, 255), width=10)
    dr.line([(sx + sw + 44, ry), (W - 160, ry)], fill=(48, 44, 38, 255), width=10)
    save_ss(im, "kkg_monument_sign.png")


def make_portal_letters():
    """Crisp dark navy/bronze ΚΚΓ Greek letters carved into cream limestone portal spandrel."""
    W, H = 1280, 480
    im = Image.new("RGBA", (W, H), (222, 212, 186, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=(188, 176, 150, 255), width=8)
    f_gk = fnt(FONT_SERIF_B, 280)
    txt = "\u039a\u039a\u0393"
    bb = dr.textbbox((0, 0), txt, font=f_gk)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx, ty = (W - tw) // 2 - bb[0], (H - th) // 2 - bb[1]
    dr.text((tx + 5, ty + 5), txt, font=f_gk, fill=(242, 234, 214, 255))
    dr.text((tx, ty), txt, font=f_gk, fill=(38, 56, 86, 255))
    save_ss(im, "kkg_portal_letters.png")


def make_charter_plaque():
    """Brass-trimmed Gamma Delta 1919 Foyer Charter Plaque."""
    W, H = 1200, 1500
    im = Image.new("RGBA", (W, H), (58, 36, 22, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((36, 36, W - 36, H - 36), outline=(212, 178, 92, 255), width=16)
    dr.rectangle((70, 70, W - 70, H - 70), fill=(26, 44, 74, 255), outline=(212, 178, 92, 255), width=6)
    draw_golden_key(dr, W // 2, 260, 220, col=(226, 192, 102, 255), accent=(26, 44, 74, 255))
    lines = [
        ("KAPPA KAPPA GAMMA", 78, FONT_SERIF_B, (236, 206, 120, 255), 420),
        ("GAMMA DELTA CHAPTER", 56, FONT_SERIF_B, (242, 240, 234, 255), 545),
        ("PURDUE UNIVERSITY", 52, FONT_SERIF, (192, 214, 240, 255), 650),
        ("CHARTERED JANUARY 24, 1919", 44, FONT_SERIF_I, (232, 202, 118, 255), 810),
        ("325 WALDRON STREET", 44, FONT_SERIF, (226, 228, 234, 255), 920),
        ("WEST LAFAYETTE, INDIANA", 40, FONT_SERIF, (206, 216, 230, 255), 995),
        ("TRUTH • LOYALTY • FRIENDSHIP", 40, FONT_SERIF_B, (232, 202, 118, 255), 1180),
    ]
    for txt, sz, fp, col, y in lines:
        f = fnt(fp, sz)
        bb = dr.textbbox((0, 0), txt, font=f)
        dr.text(((W - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=col)
    dr.line([(200, 750), (W - 200, 750)], fill=(212, 178, 92, 255), width=6)
    dr.line([(200, 1110), (W - 200, 1110)], fill=(212, 178, 92, 255), width=6)
    save_ss(im, "kkg_charter_plaque.png")


def make_composite_wall():
    """Framed Gamma Delta Chapter Composite Photo Gallery."""
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((28, 28, W - 28, H - 28), outline=(32, 52, 86, 255), width=18)
    dr.rectangle((56, 56, W - 56, H - 56), outline=(198, 166, 86, 255), width=6)
    f_h = fnt(FONT_SERIF_B, 52)
    t = "KAPPA KAPPA GAMMA  •  GAMMA DELTA  •  PURDUE"
    bb = dr.textbbox((0, 0), t, font=f_h)
    dr.text(((W - (bb[2] - bb[0])) // 2, 98), t, font=f_h, fill=(28, 46, 78, 255))
    # Portrait grid (4 rows x 9 cols)
    tones = [(62, 84, 118), (82, 102, 134), (50, 70, 102), (96, 114, 142)]
    for r in range(4):
        for c in range(9):
            x0 = 120 + c * 176
            y0 = 225 + r * 224
            bg = tones[(r * 3 + c) % len(tones)]
            dr.rectangle((x0, y0, x0 + 132, y0 + 174), fill=bg + (255,), outline=(188, 158, 86, 255), width=4)
            # Silhouette portrait head & shoulders
            dr.ellipse((x0 + 42, y0 + 28, x0 + 90, y0 + 82), fill=(224, 194, 172, 255))
            dr.pieslice((x0 + 18, y0 + 88, x0 + 114, y0 + 182), 180, 360, fill=(32, 46, 74, 255))
            dr.rectangle((x0 + 20, y0 + 184, x0 + 112, y0 + 194), fill=(92, 88, 82, 255))
    save_ss(im, "kkg_composite_wall.png")


def make_artworks():
    """Generate 4 unique framed paintings so no room ever repeats artwork."""
    # 1. Parlor fireplace painting: Purdue Bell Tower & Golden Autumn Courtyard
    W, H = 1800, 1200
    im = Image.new("RGBA", (W, H), (146, 182, 214, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, 720, 6):
        t = y / 720.0
        dr.rectangle((0, y, W, y + 6), fill=(int(116 + 100 * t), int(158 + 70 * t), int(204 + 28 * t), 255))
    dr.rectangle((0, 720, W, H), fill=(88, 124, 72, 255))
    dr.polygon([(760, 1200), (880, 730), (940, 730), (1080, 1200)], fill=(198, 188, 166, 255))
    # Brick Bell Tower silhouette
    dr.rectangle((840, 250, 960, 750), fill=(158, 72, 54, 255), outline=(112, 48, 36, 255), width=4)
    dr.polygon([(830, 250), (900, 110), (970, 250)], fill=(196, 166, 86, 255))
    dr.ellipse((868, 310, 932, 374), fill=(242, 236, 214, 255), outline=(44, 38, 32, 255), width=5)
    # Autumn trees
    for cx, cy, rad, col in [
        (360, 560, 170, (194, 118, 42)), (540, 620, 140, (214, 156, 48)),
        (1340, 580, 180, (176, 88, 42)), (1520, 650, 145, (108, 134, 62)),
    ]:
        dr.rectangle((cx - 18, cy + 40, cx + 18, 860), fill=(76, 54, 38, 255))
        dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col + (255,))
    save_ss(im, "kkg_art_parlor_campus.png")

    # 2. Dining room French Fleur-de-lis & Blue Iris triptych
    W, H = 1600, 1100
    im = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((40, 40, W - 40, H - 40), outline=(56, 84, 128, 255), width=14)
    for cx in (380, 800, 1220):
        dr.rectangle((cx - 160, 120, cx + 160, 980), fill=(234, 238, 244, 255), outline=(188, 158, 92, 255), width=6)
        dr.line([(cx, 880), (cx, 380)], fill=(64, 108, 72, 255), width=14)
        dr.polygon([(cx, 780), (cx - 88, 600), (cx - 24, 660)], fill=(78, 122, 82, 255))
        dr.polygon([(cx, 740), (cx + 90, 560), (cx + 22, 640)], fill=(78, 122, 82, 255))
        for dx, dy, rx, ry, c in [
            (0, -40, 56, 98, (54, 86, 138)), (-58, 20, 52, 74, (86, 124, 178)),
            (58, 20, 52, 74, (86, 124, 178)), (0, 26, 36, 54, (224, 194, 106)),
        ]:
            dr.ellipse((cx + dx - rx, 360 + dy - ry, cx + dx + rx, 360 + dy + ry), fill=c + (255,))
    save_ss(im, "kkg_art_dining_fleur.png")

    # 3. Walnut Study/Library Coat of Arms & Heritage Crest
    W, H = 1200, 1500
    im = Image.new("RGBA", (W, H), (238, 232, 218, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((48, 48, W - 48, H - 48), outline=(32, 52, 88, 255), width=18)
    dr.polygon([(300, 280), (900, 280), (880, 820), (600, 1120), (320, 820)], fill=(38, 62, 104, 255), outline=(198, 166, 86, 255), width=18)
    dr.polygon([(340, 320), (860, 320), (600, 680)], fill=(122, 162, 208, 255))
    draw_golden_key(dr, 600, 760, 230, col=(234, 200, 108, 255), accent=(38, 62, 104, 255))
    f = fnt(FONT_SERIF_B, 72)
    t = "GAMMA DELTA • 1919"
    bb = dr.textbbox((0, 0), t, font=f)
    dr.text(((W - (bb[2] - bb[0])) // 2, 1240), t, font=f, fill=(32, 52, 88, 255))
    save_ss(im, "kkg_art_library_crest.png")

    # 4. Suite Powder-Blue Botanical Print & 5. Suite Architectural Sketch
    W, H = 1400, 1000
    im = Image.new("RGBA", (W, H), (244, 242, 236, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((40, 40, W - 40, H - 40), outline=(112, 146, 188, 255), width=12)
    for cx, cy in [(420, 500), (700, 440), (980, 520)]:
        dr.line([(cx, 840), (cx, cy)], fill=(86, 122, 92, 255), width=10)
        for a in range(0, 360, 45):
            ang = math.radians(a)
            px, py = cx + int(68 * math.cos(ang)), cy + int(68 * math.sin(ang))
            dr.ellipse((px - 34, py - 34, px + 34, py + 34), fill=(112, 152, 202, 255))
        dr.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=(236, 206, 118, 255))
    save_ss(im, "kkg_art_suite_floral.png")

    im2 = Image.new("RGBA", (W, H), (242, 236, 224, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((44, 44, W - 44, H - 44), outline=(52, 68, 96, 255), width=10)
    dr2.rectangle((260, 380, 1140, 760), fill=(224, 216, 196, 255), outline=(48, 56, 72, 255), width=8)
    dr2.polygon([(220, 380), (310, 210), (1090, 210), (1180, 380)], fill=(78, 98, 108, 255), outline=(42, 50, 62, 255), width=8)
    for bx in range(340, 1100, 140):
        dr2.rectangle((bx, 440, bx + 68, 540), fill=(76, 104, 144, 255), outline=(42, 50, 62, 255), width=4)
        dr2.rectangle((bx, 600, bx + 68, 710), fill=(76, 104, 144, 255), outline=(42, 50, 62, 255), width=4)
    f2 = fnt(FONT_SERIF_I, 58)
    t2 = "325 Waldron Street  •  West Lafayette"
    bb = dr2.textbbox((0, 0), t2, font=f2)
    dr2.text(((W - (bb[2] - bb[0])) // 2, 825), t2, font=f2, fill=(44, 58, 84, 255))
    save_ss(im2, "kkg_art_suite_purdue.png")


def make_screens_and_signs():
    """Smart TV chapter calendar, laptop screen, Roman clock, green EXIT sign."""
    # Smart TV (2F Recruitment & Study Lounge)
    W, H = 1920, 1080
    im = Image.new("RGBA", (W, H), (22, 38, 66, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 210), fill=(40, 68, 114, 255))
    dr.rectangle((0, 206, W, 222), fill=(224, 190, 98, 255))
    f_tv = fnt(FONT_SERIF_B, 52)
    t_tv = "KAPPA KAPPA GAMMA  •  GAMMA DELTA CHAPTER"
    bb = dr.textbbox((0, 0), t_tv, font=f_tv)
    dr.text(((W - (bb[2] - bb[0])) // 2, 72), t_tv, font=f_tv, fill=(248, 246, 240, 255))
    cards = [
        ("CHAPTER STUDY HOURS", "Library & 2F Lounge • 6:00 – 9:00 PM", 90, 280),
        ("FORMAL CHAPTER DINNER", "Main Dining Hall • Monday 5:30 PM", 980, 280),
        ("PHILANTHROPY EVENT", "Reading Is Fundamental Book Drive", 90, 630),
        ("PURDUE HOMECOMING", "325 Waldron St. Open House & Lawn Reception", 980, 630),
    ]
    for title, desc, x, y in cards:
        dr.rounded_rectangle((x, y, x + 840, y + 290), radius=24, fill=(36, 58, 96, 255), outline=(146, 182, 224, 255), width=5)
        dr.text((x + 44, y + 54), title, font=fnt(FONT_SANS_B, 46), fill=(236, 206, 120, 255))
        dr.text((x + 44, y + 148), desc, font=fnt(FONT_SANS, 36), fill=(234, 240, 248, 255))
    save_ss(im, "kkg_tv_recruitment.png")

    # Laptop screen
    W, H = 1200, 760
    im = Image.new("RGBA", (W, H), (242, 245, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 94), fill=(36, 62, 102, 255))
    dr.text((38, 24), "Purdue Brightspace  •  Course Notes & Study Planner", font=fnt(FONT_SANS_B, 34), fill=(246, 248, 252, 255))
    dr.rectangle((40, 130, 340, 710), fill=(224, 232, 244, 255))
    dr.rectangle((374, 130, 1160, 420), fill=(255, 255, 255, 255), outline=(196, 206, 222, 255), width=3)
    dr.rectangle((374, 450, 1160, 710), fill=(255, 255, 255, 255), outline=(196, 206, 222, 255), width=3)
    for i, yy in enumerate(range(168, 390, 44)):
        dr.rectangle((410, yy, 1080 - (i % 3) * 120, yy + 20), fill=(86, 112, 150, 255) if i == 0 else (188, 198, 214, 255))
    for i, yy in enumerate(range(488, 680, 44)):
        dr.rectangle((410, yy, 1040 - (i % 2) * 160, yy + 20), fill=(198, 168, 90, 255) if i == 0 else (196, 204, 216, 255))
    save_ss(im, "kkg_laptop_screen.png")

    # Classic Wall Clock
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (246, 242, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.ellipse((24, 24, W - 24, H - 24), fill=(250, 246, 236, 255), outline=(44, 40, 34, 255), width=22)
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        x0, y0 = 512 + int(390 * math.cos(ang)), 512 + int(390 * math.sin(ang))
        x1, y1 = 512 + int(445 * math.cos(ang)), 512 + int(445 * math.sin(ang))
        dr.line([(x0, y0), (x1, y1)], fill=(36, 34, 30, 255), width=16 if i % 3 == 0 else 10)
    dr.line([(512, 512), (512 - 170, 512 - 120)], fill=(28, 28, 28, 255), width=22)
    dr.line([(512, 512), (512 + 250, 512 - 190)], fill=(28, 28, 28, 255), width=14)
    dr.ellipse((486, 486, 538, 538), fill=(192, 158, 72, 255))
    save_ss(im, "kkg_clock_face.png")

    # Green illuminated EXIT sign
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (242, 246, 242, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((22, 22, W - 22, H - 22), fill=(20, 128, 66, 255), outline=(242, 246, 242, 255), width=16)
    f = fnt(FONT_SANS_B, 280)
    bb = dr.textbbox((0, 0), "EXIT", font=f)
    dr.text(((W - (bb[2] - bb[0])) // 2, (H - (bb[3] - bb[1])) // 2 - 28), "EXIT", font=f, fill=(246, 255, 246, 255))
    save_ss(im, "kkg_exit_sign.png")


def make_rugs_and_slate():
    """Parlor Savonnerie rug, suite trellis rug, and historic green-slate foyer floor."""
    # 1. Parlor Rug (powder blue, navy, ivory, antique gold)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (228, 222, 206, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((24, 24, W - 24, H - 24), outline=(44, 68, 106, 255), width=42)
    dr.rectangle((86, 86, W - 86, H - 86), outline=(188, 158, 92, 255), width=14)
    dr.rectangle((124, 124, W - 124, H - 124), fill=(104, 136, 174, 255), outline=(232, 226, 212, 255), width=12)
    # Center medallion
    dr.polygon([(512, 230), (770, 512), (512, 794), (254, 512)], fill=(234, 228, 212, 255), outline=(188, 158, 92, 255), width=10)
    dr.ellipse((392, 392, 632, 632), fill=(48, 72, 110, 255), outline=(212, 182, 106, 255), width=10)
    dr.ellipse((460, 460, 564, 564), fill=(236, 230, 214, 255))
    save_ss(im, "kkg_rug_parlor.png", scale=1)

    # 2. Suite Powder-Blue Trellis Rug
    im2 = Image.new("RGBA", (1024, 1024), (236, 234, 226, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((24, 24, 1000, 1000), outline=(92, 126, 168, 255), width=30)
    for k in range(-1024, 2048, 128):
        dr2.line([(k, 60), (k + 964, 964)], fill=(138, 168, 202, 255), width=10)
        dr2.line([(k, 964), (k + 964, 60)], fill=(138, 168, 202, 255), width=10)
    save_ss(im2, "kkg_rug_suite.png", scale=1)

    # 3. Historic 1935/1959 Rich Vermont Forest-Green Slate & Warm Cream Marble Foyer Tile
    im3 = Image.new("RGBA", (1024, 1024), (24, 46, 36, 255))
    dr3 = ImageDraw.Draw(im3)
    step = 128
    for r in range(8):
        for c in range(8):
            x0, y0 = c * step, r * step
            is_dark = (r + c) % 2 == 0
            col = (34 + (r * 7 + c * 5) % 10, 66 + (r * 5 + c * 3) % 10, 52 + (r * 3) % 8, 255) if is_dark else (210, 200, 178, 255)
            dr3.rectangle((x0 + 4, y0 + 4, x0 + step - 4, y0 + step - 4), fill=col)
    save_ss(im3, "kkg_green_slate_tile.png", scale=1)


def main():
    make_monument_sign()
    make_portal_letters()
    make_charter_plaque()
    make_composite_wall()
    make_artworks()
    make_screens_and_signs()
    make_rugs_and_slate()
    files = sorted(p.name for p in TEX_DIR.glob("*.png"))
    print(f"Generated {len(files)} KKG textures: {files}")


if __name__ == "__main__":
    main()
