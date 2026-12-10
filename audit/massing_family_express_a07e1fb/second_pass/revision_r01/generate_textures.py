"""
Generate 11 crisp 2x-supersampled antialiased TrueType RGBA PNG textures
for R228 Family Express #33 (1812 Northwestern Ave, West Lafayette, IN).
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/System/Library/Fonts/Helvetica.ttc",
         "/Library/Fonts/Arial Bold.ttf"]
        if bold else
        ["/System/Library/Fonts/Supplemental/Arial.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_ss(img, name, target_w, target_h):
    out = img.resize((target_w, target_h), Image.Resampling.LANCZOS).convert("RGBA")
    out.save(os.path.join(OUT, name))
    print(f"Saved {name} ({target_w}x{target_h})")


def gen_brick():
    rng = random.Random(22801)
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (126, 118, 110, 255))
    dr = ImageDraw.Draw(img)
    rows, cols = 24, 6
    rh, cw = H // rows, W // cols
    m = 3
    # Authentic dark-russet/warm red-brown commercial brick palette matching S09 under AgX!
    palette = [
        (106, 40, 30), (96, 36, 28), (118, 48, 36), (86, 34, 28),
        (102, 42, 32), (78, 32, 26), (122, 52, 40), (62, 28, 24),
    ]
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + off + m
            y0 = r * rh + m
            x1 = (c + 1) * cw + off - m
            y1 = (r + 1) * rh - m
            base = rng.choice(palette)
            col = tuple(max(20, min(230, base[k] + rng.randint(-9, 9))) for k in range(3)) + (255,)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            # Subtle surface kiln grain speckles
            if x1 <= 2 or x0 >= W - 2:
                continue
            for _ in range(18):
                px = rng.randint(max(0, x0), min(W - 1, x1))
                py = rng.randint(max(0, y0), min(H - 1, y1))
                d = rng.randint(-14, 12)
                sc = tuple(max(15, min(235, col[k] + d)) for k in range(3)) + (255,)
                dr.rectangle([px, py, px + 3, py + 2], fill=sc)
    img.save(os.path.join(OUT, "fexp_brick_russet.png"))
    print("Saved fexp_brick_russet.png")


def gen_shingles():
    rng = random.Random(22802)
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (42, 37, 34, 255))
    dr = ImageDraw.Draw(img)
    rows = 16
    rh = H // rows
    for r in range(rows):
        y0 = r * rh
        y1 = (r + 1) * rh
        x = -(r * 73) % 160
        while x < W:
            tw = rng.randint(96, 175)
            base = rng.choice([(60, 52, 46), (52, 45, 40), (70, 60, 52), (46, 41, 37), (78, 68, 58)])
            col = tuple(max(22, min(125, base[k] + rng.randint(-6, 6))) for k in range(3)) + (255,)
            dr.rectangle([x, y0 + 3, x + tw - 3, y1 - 3], fill=col)
            # Crisp bottom tab shadow line
            dr.rectangle([x, y1 - 6, x + tw, y1], fill=(24, 21, 19, 255))
            dr.rectangle([x + tw - 3, y0, x + tw, y1], fill=(30, 26, 24, 255))
            for _ in range(24):
                gx = rng.randint(max(0, x), min(W - 1, x + tw))
                gy = rng.randint(y0 + 3, y1 - 6)
                d = rng.randint(-10, 10)
                dr.point((gx, gy), fill=tuple(max(18, min(135, col[k] + d)) for k in range(3)) + (255,))
            x += tw
    img.save(os.path.join(OUT, "fexp_shingle_brown.png"))
    print("Saved fexp_shingle_brown.png")


def gen_logo_emblem():
    # Iconic Family Express magenta-pink burst + cyan-blue/white stacked wordmark (S09 1:1!)
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (0, 148, 198, 255))
    dr = ImageDraw.Draw(img)
    # Brushed-silver outer plate background with cyan ribbon
    dr.rectangle([0, 0, W, H], fill=(198, 204, 210, 255))
    # Tapered cyan speed stripes on right half matching S09 canopy end-cap!
    dr.polygon([(520, 180), (1960, 320), (1960, 740), (520, 820)], fill=(0, 148, 196, 255))
    for k in range(5):
        ys = 340 + k * 74
        dr.polygon([(1280, ys), (1960, ys + 36), (1960, ys + 52), (1280, ys + 18)], fill=(196, 204, 210, 255))
    # Iconic magenta-pink oval burst on left!
    dr.ellipse([160, 150, 780, 860], fill=(214, 18, 104, 255))
    # Dark shadow behind text + crisp white/cyan stacked "FAMILY / EXPRESS"
    f_top = get_font(235, bold=True)
    f_bot = get_font(245, bold=True)
    dr.text((438, 198), "FAMILY", font=f_top, fill=(10, 56, 86, 255))
    dr.text((425, 185), "FAMILY", font=f_top, fill=(250, 252, 255, 255))
    dr.text((388, 458), "EXPRESS", font=f_bot, fill=(10, 56, 86, 255))
    dr.text((375, 445), "EXPRESS", font=f_bot, fill=(250, 252, 255, 255))
    # Sleek cyan underline swoosh under EXPRESS
    dr.polygon([(395, 738), (1380, 718), (1350, 772), (420, 780)], fill=(86, 216, 246, 255))
    save_ss(img, "fexp_logo_emblem.png", 1024, 512)


def gen_canopy_fascia():
    # Satin brushed-silver aluminum fascia with 5 crisp horizontal cyan speed stripes (S09 1:1!)
    W, H = 2048, 512
    img = Image.new("RGBA", (W, H), (196, 202, 208, 255))
    dr = ImageDraw.Draw(img)
    # Subtle top & bottom metallic shading gradient
    for y in range(H):
        t = y / (H - 1)
        v = int(208 - 22 * abs(t - 0.35))
        dr.line([(0, y), (W, y)], fill=(v, v + 3, v + 7, 255))
    # 5 crisp horizontal cyan speed-stripes across upper-middle fascia (matches S09 side fascia!)
    for k in range(5):
        y0 = 138 + k * 42
        dr.rectangle([0, y0, W, y0 + 20], fill=(0, 152, 202, 255))
    # Subtle aluminum vertical panel seams every 256 px
    for sx in range(256, W, 256):
        dr.line([(sx, 0), (sx, H)], fill=(154, 160, 168, 255), width=2)
    save_ss(img, "fexp_canopy_fascia.png", 1024, 256)


def gen_purdue_flag():
    # Black & Old Gold "PURDUE BOILERMAKERS" column flag matching S09!
    W, H = 1600, 1200
    img = Image.new("RGBA", (W, H), (18, 18, 20, 255))
    dr = ImageDraw.Draw(img)
    gold = (206, 184, 136, 255)
    gold_b = (224, 198, 132, 255)
    # Double gold border frame
    dr.rectangle([42, 42, W - 42, H - 42], outline=gold, width=20)
    dr.rectangle([78, 78, W - 78, H - 78], outline=(90, 82, 64, 255), width=6)
    # Bold stylized Motion-P emblem in upper-center
    dr.polygon([(520, 220), (1050, 220), (1010, 560), (680, 560), (650, 740), (470, 740)], fill=gold_b)
    dr.polygon([(685, 315), (905, 315), (885, 465), (665, 465)], fill=(18, 18, 20, 255))
    f1 = get_font(150, bold=True)
    f2 = get_font(124, bold=True)
    dr.text((800, 845), "PURDUE", font=f1, fill=(255, 255, 255, 255), anchor="mm")
    dr.text((800, 1020), "BOILERMAKERS", font=f2, fill=gold_b, anchor="mm")
    save_ss(img, "fexp_purdue_flag.png", 800, 600)


def gen_ext_posters():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (240, 244, 248, 255))
    dr = ImageDraw.Draw(img)
    # TL: "MILK $2.99" cyan wall poster (exact S09 match!)
    dr.rectangle([0, 0, 1024, 1024], fill=(0, 148, 198, 255))
    dr.rectangle([28, 28, 996, 996], outline=(245, 250, 255, 255), width=14)
    dr.text((512, 230), "MILK", font=get_font(210, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((512, 415), "FRESH INDIANA GALLON", font=get_font(62, True), fill=(250, 224, 96, 255), anchor="mm")
    dr.rounded_rectangle([140, 520, 884, 880], radius=36, fill=(14, 58, 92, 255))
    dr.text((512, 700), "$2.99", font=get_font(235, True), fill=(255, 255, 255, 255), anchor="mm")

    # TR: "CRAVIN'S SQUARE DONUTS" wall poster
    dr.rectangle([1024, 0, 2048, 1024], fill=(196, 24, 98, 255))
    dr.rectangle([1052, 28, 2020, 996], outline=(250, 220, 110, 255), width=14)
    dr.text((1536, 205), "CRAVIN'S", font=get_font(155, True), fill=(250, 222, 104, 255), anchor="mm")
    dr.text((1536, 385), "SQUARE", font=get_font(165, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((1536, 565), "DONUTS", font=get_font(165, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.rounded_rectangle([1180, 710, 1892, 890], radius=30, fill=(0, 148, 198, 255))
    dr.text((1536, 800), "BAKED FRESH DAILY!", font=get_font(66, True), fill=(255, 255, 255, 255), anchor="mm")

    # BL: Store Hours & Address Sign
    dr.rectangle([0, 1024, 1024, 2048], fill=(16, 42, 68, 255))
    dr.rectangle([32, 1056, 992, 2016], outline=(0, 168, 218, 255), width=14)
    dr.text((512, 1220), "FAMILY EXPRESS #33", font=get_font(82, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((512, 1345), "1812 NORTHWESTERN AVE", font=get_font(56, True), fill=(116, 214, 246, 255), anchor="mm")
    dr.text((512, 1540), "OPEN DAILY", font=get_font(78, True), fill=(250, 210, 76, 255), anchor="mm")
    dr.text((512, 1675), "5:00 AM - 11:00 PM", font=get_font(76, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((512, 1860), "CRAVIN'S MARKET • JAVA WAVE • PET WASH", font=get_font(40, True), fill=(210, 224, 236, 255), anchor="mm")

    # BR: Fuel Dispenser LCD & Octane Panel
    dr.rectangle([1024, 1024, 2048, 2048], fill=(24, 28, 34, 255))
    dr.rectangle([1064, 1064, 2008, 1420], fill=(12, 34, 48, 255), outline=(0, 168, 218, 255), width=10)
    dr.text((1536, 1145), "THIS SALE   $38.42", font=get_font(68, True), fill=(120, 248, 170, 255), anchor="mm")
    dr.text((1536, 1295), "GALLONS     11.646", font=get_font(68, True), fill=(120, 248, 170, 255), anchor="mm")
    # 3 backlit yellow octane grade buttons (87, 89, 93) matching S09!
    for k, (oct_s, nm, pr) in enumerate([("87", "UNLEADED", "3.299"), ("89", "MIDGRADE", "3.599"), ("93", "PREMIUM", "3.899")]):
        bx0 = 1074 + k * 314
        dr.rounded_rectangle([bx0, 1500, bx0 + 286, 1960], radius=24, fill=(238, 192, 34, 255), outline=(255, 255, 255, 255), width=8)
        dr.text((bx0 + 143, 1580), nm, font=get_font(40, True), fill=(18, 22, 28, 255), anchor="mm")
        dr.text((bx0 + 143, 1720), oct_s, font=get_font(128, True), fill=(18, 22, 28, 255), anchor="mm")
        dr.rounded_rectangle([bx0 + 28, 1835, bx0 + 258, 1930], radius=12, fill=(18, 22, 28, 255))
        dr.text((bx0 + 143, 1882), f"${pr}", font=get_font(54, True), fill=(255, 234, 120, 255), anchor="mm")
    save_ss(img, "fexp_ext_posters.png", 1024, 1024)


def gen_interior_valances():
    # 4 horizontal full-width brand valances for Cravin's, Java Wave, Cold Drinks & Checkout
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (16, 48, 76, 255))
    dr = ImageDraw.Draw(img)
    strips = [
        ((182, 22, 92, 255), (250, 214, 92, 255), "CRAVIN'S MARKET   •   FRESH SQUARE DONUTS   •   HOT PIZZA"),
        ((58, 36, 26, 255), (242, 198, 112, 255), "JAVA WAVE GOURMET COFFEE   •   SQUEEZE FREEZE   •   FOUNTAIN"),
        ((0, 112, 168, 255), (235, 248, 255, 255), "COLD DRINKS   •   BEER CAVE   •   FRESH DAIRY   •   ENERGY"),
        ((18, 52, 82, 255), (104, 218, 248, 255), "CHECKOUT   •   F.E. PERKS REWARDS   •   LOTTERY   •   RESTROOMS"),
    ]
    sh = H // 4
    f_val = get_font(56, bold=True)
    for i, (bgc, fg, txt) in enumerate(strips):
        y0, y1 = i * sh, (i + 1) * sh
        dr.rectangle([0, y0, W, y1], fill=bgc)
        dr.rectangle([0, y1 - 18, W, y1], fill=(240, 196, 42, 255))
        dr.text((W // 2, (y0 + y1 - 14) // 2), txt, font=f_val, fill=fg, anchor="mm")
    save_ss(img, "fexp_interior_valances.png", 1024, 512)


def gen_menu_kiosk():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (22, 28, 36, 255))
    dr = ImageDraw.Draw(img)
    # TL: Cravin's Digital Menu Board
    dr.rectangle([0, 0, 1024, 1024], fill=(24, 30, 38, 255))
    dr.rectangle([0, 0, 1024, 165], fill=(0, 142, 192, 255))
    dr.text((512, 85), "CRAVIN'S KITCHEN MENU", font=get_font(68, True), fill=(255, 255, 255, 255), anchor="mm")
    items = [
        ("SQUARE DONUTS (FRESH)", "$1.49"), ("HALF DOZEN SQUARE DONUTS", "$6.99"),
        ("HOT PIZZA SLICE", "$2.99"), ("WHOLE 14\" CRAVIN'S PIZZA", "$11.99"),
        ("BREAKFAST CROISSANT", "$3.99"), ("BONELESS WINGS (6 PC)", "$5.49"),
        ("JAVA WAVE COFFEE (20 OZ)", "$2.19"), ("SQUEEZE FREEZE (32 OZ)", "$1.89"),
    ]
    for idx, (nm, pr) in enumerate(items):
        yy = 235 + idx * 92
        dr.text((64, yy), nm, font=get_font(44, True), fill=(238, 242, 246, 255), anchor="lm")
        dr.text((960, yy), pr, font=get_font(48, True), fill=(250, 212, 74, 255), anchor="rm")
        dr.line([(56, yy + 44), (968, yy + 44)], fill=(54, 64, 78, 255), width=3)

    # TR: Touch-Screen Ordering Kiosk UI
    dr.rectangle([1024, 0, 2048, 1024], fill=(242, 246, 250, 255))
    dr.rectangle([1024, 0, 2048, 190], fill=(196, 22, 98, 255))
    dr.text((1536, 95), "CRAVIN'S TO ORDER", font=get_font(76, True), fill=(255, 255, 255, 255), anchor="mm")
    cards = [
        (1070, 240, 1510, 580, (0, 148, 198, 255), "HOT PIZZA"),
        (1560, 240, 2000, 580, (226, 156, 24, 255), "DONUTS"),
        (1070, 620, 1510, 960, (42, 138, 86, 255), "FRESH SUBS"),
        (1560, 620, 2000, 960, (82, 54, 40, 255), "JAVA WAVE"),
    ]
    for x0, y0, x1, y1, cc, lbl in cards:
        dr.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=cc)
        dr.text(((x0 + x1) // 2, (y0 + y1) // 2), lbl, font=get_font(56, True), fill=(255, 255, 255, 255), anchor="mm")

    # BL: Restrooms Plaque & Green Commercial EXIT Sign (split top/bottom)
    dr.rectangle([0, 1024, 1024, 1536], fill=(18, 52, 82, 255))
    dr.rectangle([24, 1048, 1000, 1512], outline=(232, 238, 244, 255), width=10)
    dr.text((512, 1215), "RESTROOMS", font=get_font(112, True), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((512, 1380), "MEN  •  WOMEN  •  ADA", font=get_font(56, True), fill=(116, 214, 246, 255), anchor="mm")
    dr.rectangle([0, 1536, 1024, 2048], fill=(12, 20, 16, 255))
    dr.rectangle([24, 1560, 1000, 2024], fill=(18, 146, 68, 255))
    dr.text((512, 1792), "EXIT", font=get_font(260, True), fill=(235, 255, 240, 255), anchor="mm")

    # BR: Security Monitor 4-Cam Grid
    dr.rectangle([1024, 1024, 2048, 2048], fill=(14, 18, 22, 255))
    cams = [("CAM 01 - FORECOURT", 1044, 1044), ("CAM 02 - CHECKOUT", 1546, 1044),
            ("CAM 03 - CRAVIN'S", 1044, 1546), ("CAM 04 - COOLERS", 1546, 1546)]
    for lbl, cx0, cy0 in cams:
        dr.rectangle([cx0, cy0, cx0 + 480, cy0 + 480], fill=(38, 48, 56, 255), outline=(92, 112, 128, 255), width=6)
        dr.text((cx0 + 24, cy0 + 36), lbl, font=get_font(34, True), fill=(110, 245, 145, 255))
        dr.text((cx0 + 390, cy0 + 440), "REC ●", font=get_font(32, True), fill=(240, 68, 68, 255))
    save_ss(img, "fexp_menu_kiosk.png", 1024, 1024)


def gen_store_tile():
    rng = random.Random(22809)
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (144, 138, 130, 255))
    dr = ImageDraw.Draw(img)
    cells = 4
    cs = W // cells
    for r in range(cells):
        for c in range(cells):
            x0, y0 = c * cs, r * cs
            dv = rng.randint(-6, 6)
            col = (192 + dv, 185 + dv, 174 + dv, 255)
            dr.rectangle([x0 + 5, y0 + 5, x0 + cs - 5, y0 + cs - 5], fill=col)
            for _ in range(180):
                px = rng.randint(x0 + 6, x0 + cs - 7)
                py = rng.randint(y0 + 6, y0 + cs - 7)
                sc = rng.choice([(164, 158, 148, 255), (208, 202, 192, 255), (146, 142, 134, 255)])
                dr.rectangle([px, py, px + 3, py + 2], fill=sc)
    img.save(os.path.join(OUT, "fexp_store_tile.png"))
    print("Saved fexp_store_tile.png")


def gen_act_and_subway():
    # Crisp 2x4 acoustic ceiling tile grid
    W, H = 1024, 1024
    act = Image.new("RGBA", (W, H), (238, 236, 230, 255))
    dr = ImageDraw.Draw(act)
    for x in range(0, W, 256):
        dr.rectangle([x, 0, x + 7, H], fill=(196, 194, 188, 255))
    for y in range(0, H, 128):
        dr.rectangle([0, y, W, y + 6], fill=(196, 194, 188, 255))
    act.save(os.path.join(OUT, "fexp_act_ceiling.png"))
    print("Saved fexp_act_ceiling.png")

    # Glossy white 3x6 commercial restroom subway tile
    sub = Image.new("RGBA", (W, H), (206, 208, 210, 255))
    ds = ImageDraw.Draw(sub)
    rows, cols = 16, 8
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 3, r * rh + 3
            x1, y1 = (c + 1) * cw + off - 3, (r + 1) * rh - 3
            ds.rectangle([x0, y0, x1, y1], fill=(244, 246, 248, 255))
    sub.save(os.path.join(OUT, "fexp_subway_tile.png"))
    print("Saved fexp_subway_tile.png")


if __name__ == "__main__":
    gen_brick()
    gen_shingles()
    gen_logo_emblem()
    gen_canopy_fascia()
    gen_purdue_flag()
    gen_ext_posters()
    gen_interior_valances()
    gen_menu_kiosk()
    gen_store_tile()
    gen_act_and_subway()
    print("ALL 11 R228 FAMILY EXPRESS TEXTURES GENERATED SUCCESSFULLY!")
