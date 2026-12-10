"""Generate 12 crisp RGBA art, mural, signage, sheet-music, and room-plaque textures for R212 Gamma Phi Beta."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art_textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_wisteria_mural():
    """Signature Delta Iota Dining Room Wisteria Mural (Fall 1979 The Crescent p. 3)."""
    W, H = 1600, 800
    img = Image.new("RGBA", (W, H), (242, 237, 226, 255))
    d = ImageDraw.Draw(img)
    # Soft painterly gradient silk-linen ground (warm cream sky -> pale sage garden wash)
    for y in range(H):
        t = y / H
        r = int(246 - 24 * t)
        g = int(241 - 16 * t)
        b = int(231 - 22 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))
    rng = random.Random(1979)
    # Soft sunlit mist clouds in upper background
    mist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mist)
    for _ in range(45):
        cx, cy = rng.randint(0, W), rng.randint(80, 620)
        rx, ry = rng.randint(80, 220), rng.randint(35, 95)
        dm.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(252, 248, 240, 38))
    # Subtle botanical garden silhouettes along lower edge
    for _ in range(95):
        cx = rng.randint(0, W)
        cy = rng.randint(670, H)
        rx = rng.randint(24, 62)
        ry = rng.randint(16, 42)
        dm.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(142, 162, 132, 72))
    mist = mist.filter(ImageFilter.GaussianBlur(radius=14))
    img = Image.alpha_composite(img, mist)

    # Gnarled architectural wisteria boughs & canopy leaves on dedicated alpha layer
    bot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(bot)
    boughs = [
        [(0, 92), (260, 70), (560, 114), (880, 66), (1220, 108), (1600, 80)],
        [(120, 44), (410, 88), (740, 52), (1080, 94), (1440, 54), (1600, 122)],
    ]
    for pts in boughs:
        for i in range(len(pts) - 1):
            db.line([pts[i], pts[i + 1]], fill=(96, 72, 56, 235), width=13)
            db.line([(pts[i][0], pts[i][1] + 5), (pts[i + 1][0], pts[i + 1][1] + 5)], fill=(70, 52, 40, 185), width=5)
    for _ in range(280):
        cx = rng.randint(30, W - 30)
        cy = rng.randint(35, 205)
        col = rng.choice([(92, 126, 86, 175), (110, 144, 100, 165), (76, 108, 74, 180), (132, 160, 116, 155)])
        rx, ry = rng.randint(14, 30), rng.randint(6, 12)
        db.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    # Cascading wisteria flower racemes (lavender, lilac, dusty violet, soft blush-cream tips)
    cluster_xs = [95, 195, 290, 395, 490, 600, 710, 820, 925, 1030, 1140, 1255, 1365, 1485]
    for idx, x0 in enumerate(cluster_xs):
        y_top = 82 + (idx % 3) * 24
        length = rng.randint(250, 470)
        steps = length // 14
        for s in range(steps):
            frac = s / max(1, steps - 1)
            yy = y_top + s * 14
            spread = int(40 * (1.0 - 0.72 * frac))
            n_petals = max(2, int(6 * (1.0 - 0.55 * frac)))
            for _ in range(n_petals):
                px = x0 + rng.randint(-spread, spread)
                py = yy + rng.randint(-6, 6)
                rr = rng.randint(8, 16)
                if frac < 0.35:
                    col = rng.choice([(122, 92, 162, 220), (138, 108, 178, 215), (108, 82, 148, 215)])
                elif frac < 0.72:
                    col = rng.choice([(158, 130, 194, 210), (178, 148, 208, 205), (202, 164, 204, 200)])
                else:
                    col = rng.choice([(224, 194, 220, 195), (238, 214, 226, 190), (246, 232, 236, 185)])
                db.ellipse([px - rr, py - int(rr * 1.15), px + rr, py + int(rr * 1.15)], fill=col)
    bot = bot.filter(ImageFilter.SMOOTH)
    img = Image.alpha_composite(img, bot)
    df = ImageDraw.Draw(img)
    df.rectangle([18, 18, W - 18, H - 18], outline=(176, 152, 114, 255), width=4)
    img.save(os.path.join(OUT_DIR, "wisteria_dining_mural.png"))


def make_gpb_crest():
    """Gamma Phi Beta Delta Iota Crescent & Pink Carnation Crest."""
    W, H = 768, 1024
    img = Image.new("RGBA", (W, H), (52, 34, 24, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # Rich chocolate-espresso silk mat with double gold border
    d.rectangle([28, 28, W - 28, H - 28], outline=(204, 168, 94, 255), width=6)
    d.rectangle([46, 46, W - 46, H - 46], outline=(232, 204, 154, 190), width=2)
    # Warm blush-cream inner cartouche
    d.rounded_rectangle([88, 96, W - 88, H - 180], radius=36, fill=(244, 234, 224, 255), outline=(186, 146, 78, 255), width=5)
    # Golden Crescent Moon emblem at center
    cx, cy = W // 2, 390
    d.ellipse([cx - 155, cy - 155, cx + 155, cy + 155], fill=(198, 156, 74, 255), outline=(128, 92, 34, 255), width=4)
    d.ellipse([cx - 95, cy - 165, cx + 185, cy + 115], fill=(244, 234, 224, 255))
    # Stylized Pink Carnation tucked into crescent
    fcx, fcy = cx + 42, cy - 18
    for a in range(0, 360, 24):
        rad = math.radians(a)
        px = fcx + int(34 * math.cos(rad))
        py = fcy + int(34 * math.sin(rad))
        d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=(232, 142, 164, 235), outline=(196, 98, 124, 200), width=2)
    for a in range(0, 360, 36):
        rad = math.radians(a)
        px = fcx + int(16 * math.cos(rad))
        py = fcy + int(16 * math.sin(rad))
        d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(246, 178, 196, 245))
    d.ellipse([fcx - 10, fcy - 10, fcx + 10, fcy + 10], fill=(214, 114, 140, 255))
    # Greek letters & chapter banner
    f_big = get_font(86, bold=True)
    f_med = get_font(42, bold=True)
    f_sm = get_font(30, bold=False)
    d.text((W // 2, 625), "Γ Φ Β", font=f_big, fill=(76, 46, 30, 255), anchor="mm")
    d.text((W // 2, 710), "DELTA IOTA CHAPTER", font=f_med, fill=(138, 86, 56, 255), anchor="mm")
    d.text((W // 2, 768), "PURDUE UNIVERSITY • EST. 1979", font=f_sm, fill=(104, 72, 54, 255), anchor="mm")
    d.text((W // 2, 912), "FOUNDED UPON A ROCK", font=f_sm, fill=(224, 194, 138, 255), anchor="mm")
    img.save(os.path.join(OUT_DIR, "gpb_crescent_crest.png"))


def make_composite():
    """Formal framed Delta Iota chapter composite board."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (44, 30, 22, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([22, 22, W - 22, H - 22], outline=(204, 170, 102, 255), width=4)
    d.rectangle([38, 38, W - 38, H - 38], fill=(242, 236, 226, 255), outline=(146, 112, 64, 255), width=3)
    f_title = get_font(42, bold=True)
    f_sub = get_font(24, bold=False)
    d.text((W // 2, 86), "GAMMA PHI BETA • DELTA IOTA", font=f_title, fill=(68, 42, 28, 255), anchor="mm")
    d.text((W // 2, 126), "PURDUE UNIVERSITY  •  2025 – 2026", font=f_sub, fill=(132, 92, 64, 255), anchor="mm")
    rng = random.Random(2026)
    rows, cols = 5, 10
    for r in range(rows):
        for c in range(cols):
            cx = 105 + c * 90
            cy = 200 + r * 102
            d.ellipse([cx - 28, cy - 36, cx + 28, cy + 36], fill=(74, 58, 52, 255), outline=(182, 148, 86, 255), width=2)
            # Stylized portrait silhouette
            skin = rng.choice([(226, 190, 164, 255), (208, 168, 140, 255), (176, 132, 104, 255), (236, 204, 182, 255)])
            hair = rng.choice([(64, 42, 28, 255), (146, 110, 68, 255), (36, 26, 22, 255), (112, 64, 38, 255)])
            top = rng.choice([(52, 34, 26, 255), (218, 152, 168, 255), (72, 96, 122, 255), (234, 224, 212, 255)])
            d.ellipse([cx - 17, cy - 26, cx + 17, cy + 8], fill=hair)
            d.ellipse([cx - 12, cy - 20, cx + 12, cy + 5], fill=skin)
            d.pieslice([cx - 22, cy + 5, cx + 22, cy + 44], 180, 360, fill=top)
            d.line([(cx - 18, cy + 44), (cx + 18, cy + 44)], fill=(120, 96, 78, 200), width=2)
    img.save(os.path.join(OUT_DIR, "gpb_composite_2026.png"))


def make_bell_tower_oil():
    """Painterly golden-hour Purdue Bell Tower oil painting."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (225, 198, 162, 255))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        t = y / H
        r = int(112 + 132 * t) if t < 0.65 else int(82 + 40 * (1 - t))
        g = int(146 + 72 * t) if t < 0.65 else int(96 + 34 * (1 - t))
        b = int(196 - 42 * t) if t < 0.65 else int(66 + 22 * (1 - t))
        d.line([(0, y), (W, y)], fill=(min(255, r), min(255, g), min(255, b), 255))
    # Sunlit clouds
    rng = random.Random(42)
    for _ in range(36):
        cx, cy = rng.randint(40, W - 40), rng.randint(60, 340)
        rx, ry = rng.randint(45, 130), rng.randint(18, 42)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(252, 236, 206, 85))
    # Purdue Bell Tower red-brick silhouette & 4-legged spire
    tx = W // 2
    d.polygon([(tx - 70, 560), (tx - 48, 220), (tx + 48, 220), (tx + 70, 560)], fill=(142, 62, 44, 255))
    d.polygon([(tx - 48, 220), (tx - 58, 175), (tx + 58, 175), (tx + 48, 220)], fill=(214, 194, 158, 255))
    d.polygon([(tx - 54, 175), (tx, 78), (tx + 54, 175)], fill=(86, 94, 92, 255))
    d.line([(tx, 46), (tx, 84)], fill=(218, 184, 96, 255), width=5)
    # Clock dial & open arches
    d.ellipse([tx - 24, 240, tx + 24, 288], fill=(246, 238, 214, 255), outline=(92, 48, 32, 255), width=4)
    d.line([(tx, 264), (tx, 248)], fill=(42, 32, 24, 255), width=3)
    d.line([(tx, 264), (tx + 13, 264)], fill=(42, 32, 24, 255), width=3)
    d.rectangle([tx - 24, 420, tx + 24, 560], fill=(238, 204, 156, 255))
    # Campus lawn, golden autumn trees & brick mall
    d.polygon([(0, 540), (W, 540), (W, H), (0, H)], fill=(84, 108, 62, 255))
    d.polygon([(tx - 160, H), (tx - 40, 545), (tx + 40, 545), (tx + 160, H)], fill=(176, 134, 108, 255))
    for bx in [110, 210, 315, 720, 835, 920]:
        for _ in range(28):
            ox, oy = rng.randint(-65, 65), rng.randint(-85, 35)
            rr = rng.randint(18, 42)
            col = rng.choice([(192, 118, 46, 210), (218, 162, 62, 200), (138, 72, 38, 215), (92, 116, 56, 205)])
            d.ellipse([bx + ox - rr, 495 + oy - rr, bx + ox + rr, 495 + oy + rr], fill=col)
    img = img.filter(ImageFilter.SMOOTH)
    img.save(os.path.join(OUT_DIR, "purdue_bell_tower_oil.png"))


def make_marimekko_1():
    """Bold 1970s Marimekko-inspired peach/blush/chocolate Scandinavian botanical textile art."""
    W, H = 768, 768
    img = Image.new("RGBA", (W, H), (246, 238, 228, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # Stylized bold Unikko-inspired modernist blooms in peach, blush pink & espresso
    blooms = [
        (190, 200, 128, (234, 142, 122, 255), (76, 46, 32, 255)),
        (560, 230, 142, (236, 162, 176, 255), (92, 54, 38, 255)),
        (360, 520, 152, (224, 118, 96, 255), (64, 38, 26, 255)),
        (640, 610, 112, (240, 178, 146, 255), (84, 52, 36, 255)),
        (115, 600, 108, (226, 148, 168, 255), (76, 46, 32, 255)),
    ]
    # Bold olive/taupe stems
    for cx, cy, rad, _, _ in blooms:
        d.line([(cx, cy), (cx + 18, H)], fill=(122, 134, 104, 220), width=16)
        d.ellipse([cx - 62, cy + rad - 18, cx + 10, cy + rad + 26], fill=(122, 134, 104, 225))
    for cx, cy, rad, petal_col, center_col in blooms:
        for k in range(5):
            ang = math.radians(k * 72 - 18)
            px = cx + int(rad * 0.56 * math.cos(ang))
            py = cy + int(rad * 0.56 * math.sin(ang))
            pr = int(rad * 0.54)
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=petal_col)
        d.ellipse([cx - int(rad * 0.25), cy - int(rad * 0.25), cx + int(rad * 0.25), cy + int(rad * 0.25)], fill=center_col)
        d.ellipse([cx - int(rad * 0.11), cy - int(rad * 0.11), cx + int(rad * 0.11), cy + int(rad * 0.11)], fill=(246, 224, 198, 255))
    img.save(os.path.join(OUT_DIR, "marimekko_botanical_1.png"))


def make_marimekko_2():
    """Bold Marimekko-inspired slate-blue, peach & cream geometric Scandinavian panel."""
    W, H = 768, 768
    img = Image.new("RGBA", (W, H), (244, 239, 232, 255))
    d = ImageDraw.Draw(img, "RGBA")
    palette = [(76, 104, 132, 255), (228, 146, 126, 255), (108, 136, 160, 255), (240, 186, 162, 255), (78, 52, 38, 255)]
    cell = 192
    for r in range(4):
        for c in range(4):
            x0, y0 = c * cell, r * cell
            col = palette[(r * 3 + c) % len(palette)]
            mode = (r + c) % 4
            if mode == 0:
                d.pieslice([x0, y0, x0 + 2 * cell, y0 + 2 * cell], 180, 270, fill=col)
            elif mode == 1:
                d.pieslice([x0 - cell, y0, x0 + cell, y0 + 2 * cell], 270, 360, fill=col)
            elif mode == 2:
                d.ellipse([x0 + 20, y0 + 20, x0 + cell - 20, y0 + cell - 20], fill=col)
                d.ellipse([x0 + 58, y0 + 58, x0 + cell - 58, y0 + cell - 58], fill=(244, 239, 232, 255))
            else:
                d.pieslice([x0, y0 - cell, x0 + 2 * cell, y0 + cell], 90, 180, fill=col)
    img.save(os.path.join(OUT_DIR, "marimekko_botanical_2.png"))


def make_pink_carnation():
    """Museum-plate botanical print of Gamma Phi Beta Pink Carnations."""
    W, H = 768, 1024
    img = Image.new("RGBA", (W, H), (246, 241, 231, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([42, 42, W - 42, H - 42], outline=(168, 148, 122, 255), width=3)
    # Stems & blue-green carnation leaves
    stems = [(384, 300, 384, 830), (260, 440, 384, 790), (508, 420, 384, 810)]
    for x0, y0, x1, y1 in stems:
        d.line([(x0, y0), (x1, y1)], fill=(86, 118, 94, 255), width=9)
    for lx, ly, dx in [(384, 620, -110), (384, 680, 120), (330, 560, -90), (440, 575, 95)]:
        d.polygon([(lx, ly), (lx + dx, ly - 58), (lx + int(dx * 0.45), ly + 18)], fill=(96, 130, 104, 230))
    # Ruffled pink carnation heads
    for fx, fy, sc in [(384, 275, 1.0), (260, 420, 0.82), (508, 405, 0.86)]:
        for layer, (rad, col) in enumerate([(72, (218, 114, 140, 235)), (52, (236, 148, 170, 240)), (32, (248, 184, 200, 245))]):
            r0 = int(rad * sc)
            for a in range(0, 360, 20):
                ar = math.radians(a + layer * 9)
                px = fx + int(r0 * 0.65 * math.cos(ar))
                py = fy + int(r0 * 0.58 * math.sin(ar))
                pr = int(26 * sc * (1 - 0.18 * layer))
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col, outline=(182, 86, 112, 130), width=1)
        d.polygon([(fx - int(22 * sc), fy + int(42 * sc)), (fx + int(22 * sc), fy + int(42 * sc)), (fx, fy + int(95 * sc))], fill=(88, 120, 96, 255))
    f_cap = get_font(28, bold=False)
    d.text((W // 2, 910), "DIANTHUS CARYOPHYLLUS  •  PINK CARNATION", font=f_cap, fill=(96, 74, 64, 255), anchor="mm")
    img.save(os.path.join(OUT_DIR, "pink_carnation_botanical.png"))


def make_midcentury_abstract():
    """Late-1970s Modernist architectural abstract in espresso, peach, slate blue & gold."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (240, 232, 218, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([70, 70, 440, 698], fill=(82, 54, 38, 255))
    d.pieslice([210, 120, 810, 720], 180, 360, fill=(226, 142, 118, 240))
    d.rectangle([480, 290, 954, 698], fill=(74, 102, 128, 235))
    d.ellipse([360, 220, 680, 540], fill=(214, 174, 96, 225))
    d.ellipse([430, 260, 730, 560], fill=(240, 232, 218, 255))
    d.line([(70, 420), (954, 420)], fill=(54, 36, 26, 220), width=8)
    d.line([(480, 70), (480, 698)], fill=(240, 232, 218, 220), width=8)
    img.save(os.path.join(OUT_DIR, "midcentury_abstract.png"))


def make_indiana_landscape():
    """Rolling wooded hillside landscape of 'The Acres' in West Lafayette."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (174, 202, 224, 255))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(420):
        t = y / 420
        d.line([(0, y), (W, y)], fill=(int(134 + 92 * t), int(172 + 54 * t), int(214 + 16 * t), 255))
    # Rolling hills
    d.polygon([(0, 420), (260, 350), (620, 390), (W, 330), (W, H), (0, H)], fill=(104, 134, 92, 255))
    d.polygon([(0, 490), (340, 430), (740, 470), (W, 420), (W, H), (0, H)], fill=(78, 108, 66, 255))
    d.polygon([(0, 590), (480, 540), (W, 575), (W, H), (0, H)], fill=(62, 88, 52, 255))
    rng = random.Random(810)
    for _ in range(90):
        cx, cy = rng.randint(20, W - 20), rng.randint(360, 620)
        rr = rng.randint(22, 56)
        col = rng.choice([(68, 98, 56, 215), (92, 124, 68, 205), (178, 132, 68, 195), (54, 82, 46, 220)])
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
    img = img.filter(ImageFilter.SMOOTH)
    img.save(os.path.join(OUT_DIR, "indiana_acres_landscape.png"))


def make_exterior_plaque():
    """Cast architectural bronze plaque for 810 David Ross Rd entry."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (54, 38, 26, 255))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=16, fill=(58, 42, 28, 255), outline=(212, 178, 106, 255), width=10)
    d.rounded_rectangle([38, 38, W - 38, H - 38], radius=10, outline=(188, 152, 86, 220), width=3)
    # Corner bronze rosettes
    for rx, ry in [(64, 64), (W - 64, 64), (64, H - 64), (W - 64, H - 64)]:
        d.ellipse([rx - 12, ry - 12, rx + 12, ry + 12], fill=(212, 178, 106, 255), outline=(92, 68, 36, 255), width=2)
    f1 = get_font(76, bold=True)
    f2 = get_font(42, bold=True)
    f3 = get_font(36, bold=False)
    d.text((W // 2, 150), "GAMMA PHI BETA", font=f1, fill=(238, 212, 148, 255), anchor="mm")
    d.line([(160, 214), (W - 160, 214)], fill=(204, 168, 98, 230), width=4)
    d.text((W // 2, 272), "DELTA IOTA CHAPTER", font=f2, fill=(224, 196, 134, 255), anchor="mm")
    d.text((W // 2, 344), "810 DAVID ROSS ROAD  •  EST. 1979", font=f3, fill=(214, 186, 126, 255), anchor="mm")
    d.text((W // 2, 412), "PURDUE UNIVERSITY", font=f3, fill=(198, 170, 112, 255), anchor="mm")
    img.save(os.path.join(OUT_DIR, "exterior_plaque_810.png"))


def make_piano_sheet_music():
    """Crisp double-page piano score for curved baby grand piano."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (246, 240, 226, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # Center binding crease
    d.rectangle([W // 2 - 6, 0, W // 2 + 6, H], fill=(214, 204, 186, 255))
    d.line([(W // 2, 0), (W // 2, H)], fill=(154, 142, 124, 255), width=2)
    f_t = get_font(30, bold=True)
    d.text((W // 4, 62), "FIDELITY  •  GAMMA PHI BETA", font=f_t, fill=(44, 38, 32, 255), anchor="mm")
    d.text((3 * W // 4, 62), "ANDANTE ESPRESSIVO", font=f_t, fill=(44, 38, 32, 255), anchor="mm")
    rng = random.Random(88)
    for page in (0, 1):
        x0 = 48 if page == 0 else W // 2 + 44
        x1 = W // 2 - 44 if page == 0 else W - 48
        for sys in range(4):
            y_base = 128 + sys * 150
            for staff_off in (0, 56):
                for ln in range(5):
                    yy = y_base + staff_off + ln * 10
                    d.line([(x0, yy), (x1, yy)], fill=(52, 46, 42, 220), width=1)
                # Barlines & beamed notes
                for bx in range(x0 + 95, x1, 105):
                    d.line([(bx, y_base + staff_off), (bx, y_base + staff_off + 40)], fill=(52, 46, 42, 220), width=2)
                for nx in range(x0 + 28, x1 - 18, 28):
                    ny = y_base + staff_off + rng.choice([0, 5, 10, 15, 20, 25, 30, 35, 40])
                    d.ellipse([nx - 6, ny - 4, nx + 6, ny + 4], fill=(32, 28, 24, 255))
                    d.line([(nx + 5, ny), (nx + 5, ny - 26)], fill=(32, 28, 24, 255), width=2)
    img.save(os.path.join(OUT_DIR, "piano_sheet_music.png"))


def make_room_plaques_atlas():
    """4x5 atlas of 20 crisp brushed-bronze room plaques: 201-210 & 301-310."""
    W, H = 1024, 1024
    cols, rows = 4, 5
    cw, ch = W // cols, H // rows
    img = Image.new("RGBA", (W, H), (56, 38, 26, 255))
    d = ImageDraw.Draw(img, "RGBA")
    f_num = get_font(78, bold=True)
    f_sub = get_font(22, bold=False)
    nums = [f"2{i:02d}" for i in range(1, 11)] + [f"3{i:02d}" for i in range(1, 11)]
    for idx, num in enumerate(nums):
        r = idx // cols
        c = idx % cols
        x0, y0 = c * cw, r * ch
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], fill=(64, 44, 30, 255), outline=(214, 180, 108, 255), width=6)
        d.rectangle([x0 + 20, y0 + 20, x1 - 20, y1 - 20], outline=(192, 158, 92, 190), width=2)
        d.text(((x0 + x1) // 2, y0 + int(ch * 0.44)), num, font=f_num, fill=(242, 222, 166, 255), anchor="mm")
        d.text(((x0 + x1) // 2, y0 + int(ch * 0.78)), "Γ Φ Β  SUITE", font=f_sub, fill=(214, 186, 126, 255), anchor="mm")
    img.save(os.path.join(OUT_DIR, "room_plaques_atlas.png"))


if __name__ == "__main__":
    make_wisteria_mural()
    make_gpb_crest()
    make_composite()
    make_bell_tower_oil()
    make_marimekko_1()
    make_marimekko_2()
    make_pink_carnation()
    make_midcentury_abstract()
    make_indiana_landscape()
    make_exterior_plaque()
    make_piano_sheet_music()
    make_room_plaques_atlas()
    print("Generated 12 RGBA textures in", OUT_DIR)
