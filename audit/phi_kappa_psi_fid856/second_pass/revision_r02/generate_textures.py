#!/usr/bin/env python3
"""Generate 2x-supersampled antialiased RGBA textures for R218 Phi Kappa Psi / Indiana Delta (revision_r02)."""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=False, serif=False):
    candidates = []
    if serif:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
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


def save_2x(img, path, rotate_deg=0):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    if rotate_deg:
        out = out.rotate(rotate_deg, expand=False)
    out.save(path, "PNG")
    print(f"SAVED {path} ({out.size[0]}x{out.size[1]} RGBA)")


def make_foyer_crest_mosaic():
    """High-res PHI KAPPA PSI Coat-of-Arms inlaid porcelain foyer floor mosaic matching photo_6.jpg."""
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (222, 214, 198, 255))
    d = ImageDraw.Draw(img)

    border = 240
    d.rectangle([0, 0, W, H], fill=(76, 74, 70, 255))
    tiles = 8
    tw = W / tiles
    for i in range(tiles):
        for j in range(tiles):
            if i == 0 or i == tiles - 1 or j == 0 or j == tiles - 1:
                x0, y0 = int(i * tw), int(j * tw)
                x1, y1 = int((i + 1) * tw), int((j + 1) * tw)
                v = ((i * 37 + j * 19) % 13) - 6
                col = (78 + v, 75 + v, 71 + v, 255)
                d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=col)

    d.rectangle([border, border, W - border, H - border], fill=(230, 222, 206, 255))
    for k in range(1, 4):
        gx = border + int((W - 2 * border) * k / 4)
        gy = border + int((H - 2 * border) * k / 4)
        d.line([(gx, border), (gx, H - border)], fill=(208, 200, 185, 255), width=4)
        d.line([(border, gy), (W - border, gy)], fill=(208, 200, 185, 255), width=4)
    d.rectangle([border + 22, border + 22, W - border - 22, H - border - 22], outline=(98, 86, 68, 255), width=8)

    cx, cy = W // 2, H // 2 + 40
    mantle_col = (152, 140, 114, 255)
    mantle_hi = (178, 166, 138, 255)
    mantle_dark = (88, 78, 60, 255)
    for side in (-1, 1):
        for k in range(11):
            ang = math.radians(-62 + k * 14.5)
            bx = cx + side * (250 + 45 * math.cos(ang))
            by = cy + int(310 * math.sin(ang)) - 20
            tip_x = bx + side * (165 - abs(k - 5) * 14) * math.cos(ang * 0.45)
            tip_y = by + (95 * math.sin(ang) - 25)
            mid_x = (bx + tip_x) * 0.5
            mid_y = (by + tip_y) * 0.5
            d.polygon([
                (bx, by - 18), (mid_x, mid_y - 34), (tip_x, tip_y),
                (mid_x, mid_y + 26), (bx, by + 18)
            ], fill=mantle_col if k % 2 == 0 else mantle_hi, outline=mantle_dark, width=5)
            d.line([(bx, by), (tip_x, tip_y)], fill=mantle_dark, width=3)

    torse_y = cy - 415
    d.rounded_rectangle([cx - 140, torse_y - 22, cx + 140, torse_y + 22], radius=16, fill=(138, 34, 42, 255), outline=mantle_dark, width=6)
    for i in range(-2, 3):
        d.ellipse([cx + i * 52 - 22, torse_y - 20, cx + i * 52 + 22, torse_y + 20],
                  fill=(32, 92, 56, 255) if i % 2 == 0 else (188, 160, 96, 255), outline=mantle_dark, width=4)
    lamp_y = torse_y - 95
    d.polygon([
        (cx - 125, lamp_y - 10), (cx - 45, lamp_y - 28), (cx + 75, lamp_y - 28),
        (cx + 145, lamp_y - 52), (cx + 115, lamp_y + 24), (cx - 75, lamp_y + 38), (cx - 135, lamp_y + 12)
    ], fill=(186, 156, 86, 255), outline=mantle_dark, width=6)
    d.rectangle([cx - 50, lamp_y + 34, cx + 50, lamp_y + 62], fill=(166, 138, 72, 255), outline=mantle_dark, width=5)
    d.polygon([(cx + 135, lamp_y - 52), (cx + 158, lamp_y - 120), (cx + 180, lamp_y - 60), (cx + 155, lamp_y - 44)],
              fill=(214, 146, 48, 255), outline=mantle_dark, width=4)

    sw, sh = 310, 380
    shield_pts = [
        (cx - sw, cy - sh + 50),
        (cx - int(sw * 0.48), cy - sh + 18),
        (cx, cy - sh - 18),
        (cx + int(sw * 0.48), cy - sh + 18),
        (cx + sw, cy - sh + 50),
        (cx + sw, cy + 40),
        (cx + int(sw * 0.72), cy + int(sh * 0.65)),
        (cx, cy + sh),
        (cx - int(sw * 0.72), cy + int(sh * 0.65)),
        (cx - sw, cy + 40),
    ]
    d.polygon(shield_pts, fill=(184, 156, 94, 255), outline=(68, 58, 44, 255), width=10)

    def scale_pts(pts, s):
        return [(int(cx + (x - cx) * s), int(cy + (y - cy) * s)) for x, y in pts]

    inner = scale_pts(shield_pts, 0.87)
    d.polygon(inner, fill=(138, 34, 42, 255), outline=(68, 58, 44, 255), width=6)

    chief_y = cy - 165
    d.polygon([
        inner[0], inner[1], inner[2], inner[3], inner[4],
        (cx + int(sw * 0.87), chief_y), (cx - int(sw * 0.87), chief_y)
    ], fill=(32, 92, 56, 255), outline=(68, 58, 44, 255), width=6)

    def draw_star(sx, sy, r_out, r_in, fill):
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = r_out if k % 2 == 0 else r_in
            pts.append((sx + r * math.cos(ang), sy + r * math.sin(ang)))
        d.polygon(pts, fill=fill, outline=(68, 58, 44, 255), width=4)

    draw_star(cx - 115, cy - 235, 42, 18, (214, 182, 98, 255))
    draw_star(cx + 115, cy - 235, 42, 18, (214, 182, 98, 255))

    d.polygon([
        (cx - 230, cy - 150), (cx - 135, cy - 150),
        (cx + 215, cy + 165), (cx + 135, cy + 235),
        (cx - 250, cy - 80),
    ], fill=(208, 178, 106, 255), outline=(68, 58, 44, 255), width=6)

    bx, by = cx - 95, cy + 105
    d.polygon([(bx - 65, by - 35), (bx, by - 20), (bx, by + 48), (bx - 65, by + 35)],
              fill=(242, 236, 222, 255), outline=(68, 58, 44, 255), width=5)
    d.polygon([(bx + 65, by - 35), (bx, by - 20), (bx, by + 48), (bx + 65, by + 35)],
              fill=(235, 228, 212, 255), outline=(68, 58, 44, 255), width=5)
    ex, ey = cx + 105, cy - 45
    d.ellipse([ex - 58, ey - 30, ex + 58, ey + 30], fill=(242, 236, 222, 255), outline=(68, 58, 44, 255), width=5)
    d.ellipse([ex - 20, ey - 20, ex + 20, ey + 20], fill=(56, 78, 92, 255), outline=(68, 58, 44, 255), width=4)
    d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(28, 28, 30, 255))

    ry = cy + 485
    d.polygon([
        (cx - 535, ry - 90), (cx - 355, ry - 26), (cx - 210, ry - 8),
        (cx + 210, ry - 8), (cx + 355, ry - 26), (cx + 535, ry - 90),
        (cx + 505, ry + 32), (cx + 340, ry + 94), (cx + 200, ry + 122),
        (cx - 200, ry + 122), (cx - 340, ry + 94), (cx - 505, ry + 32),
    ], fill=(216, 206, 186, 255), outline=(76, 66, 52, 255), width=8)
    f_rib = load_font(62, bold=True, serif=True)
    txt = "PHI  KAPPA  PSI"
    tb = d.textbbox((0, 0), txt, font=f_rib)
    d.text((cx - (tb[2] - tb[0]) // 2, ry + 20), txt, fill=(64, 52, 40, 255), font=f_rib)

    save_2x(img, os.path.join(OUT_DIR, "pkp_foyer_crest_mosaic.png"), rotate_deg=180)


def make_composites_art_atlas():
    """2x2 atlas: TL=Classical Landscape Painting (photo_5), TR=Indiana Delta Composite, BL=1901 Charter Plaque, BR=Purdue Archival Print."""
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (235, 228, 215, 255))
    d = ImageDraw.Draw(img)
    hw, hh = W // 2, H // 2

    # --- TL: Classical Landscape Oil Painting ---
    for y in range(0, 560):
        t = y / 560.0
        r = int(146 + 86 * t)
        g = int(166 + 64 * t)
        b = int(178 + 26 * t)
        d.line([(0, y), (hw, y)], fill=(r, g, b, 255))
    for k, (base_y, amp, col) in enumerate([
        (430, 52, (148, 156, 148, 255)),
        (485, 42, (112, 126, 108, 255)),
        (540, 28, (82, 98, 72, 255)),
    ]):
        pts = [(0, hh)]
        for x in range(0, hw + 16, 16):
            yy = base_y + int(amp * math.sin(x * 0.008 + k * 1.9) + (amp * 0.4) * math.cos(x * 0.021 + k))
            pts.append((x, yy))
        pts.append((hw, hh))
        d.polygon(pts, fill=col)
    d.polygon([(460, 540), (540, 540), (680, 740), (420, hh), (140, hh), (380, 720)], fill=(154, 170, 168, 255))
    d.polygon([(485, 540), (518, 540), (610, 740), (360, hh), (235, hh), (420, 720)], fill=(192, 198, 188, 255))
    rng = random.Random(42)
    for tx, ty, sc in [(140, 410, 1.0), (260, 465, 0.72), (890, 395, 1.08), (765, 465, 0.75)]:
        d.rectangle([tx - int(12 * sc), ty + 30, tx + int(12 * sc), int(710 + 40 * sc)], fill=(54, 38, 26, 255))
        for _ in range(42):
            ox = int(rng.gauss(0, 76 * sc))
            oy = int(rng.gauss(0, 62 * sc))
            rad = int(rng.uniform(22, 54) * sc)
            shade = rng.choice([(44, 62, 36), (58, 78, 44), (76, 94, 52), (34, 48, 28), (94, 102, 58)])
            d.ellipse([tx + ox - rad, ty + oy - rad, tx + ox + rad, ty + oy + rad], fill=(*shade, 255))

    # --- TR: Indiana Delta House Composite ---
    d.rectangle([hw, 0, W, hh], fill=(24, 52, 36, 255))
    d.rectangle([hw + 36, 36, W - 36, hh - 36], outline=(198, 166, 94, 255), width=8)
    f_h1 = load_font(56, bold=True, serif=True)
    f_h2 = load_font(34, bold=False, serif=True)
    for txt, yy, fnt, col in [
        ("PHI KAPPA PSI", 64, f_h1, (224, 196, 124, 255)),
        ("INDIANA DELTA CHAPTER • PURDUE UNIVERSITY", 136, f_h2, (238, 232, 214, 255)),
    ]:
        tb = d.textbbox((0, 0), txt, font=fnt)
        d.text((hw + (hw - (tb[2] - tb[0])) // 2, yy), txt, fill=col, font=fnt)
    for row in range(5):
        for col_i in range(8):
            px = hw + 110 + col_i * 114
            py = 250 + row * 142
            d.ellipse([px - 36, py - 46, px + 36, py + 46], fill=(224, 216, 202, 255), outline=(198, 166, 94, 255), width=3)
            d.ellipse([px - 16, py - 30, px + 16, py + 4], fill=(184, 148, 122, 255))
            d.chord([px - 30, py + 2, px + 30, py + 58], 180, 360, fill=(38, 42, 52, 255))

    # --- BL: 1901 Indiana Delta Charter Plaque ---
    d.rectangle([0, hh, hw, H], fill=(242, 234, 214, 255))
    d.rectangle([48, hh + 48, hw - 48, H - 48], outline=(138, 34, 42, 255), width=10)
    d.rectangle([68, hh + 68, hw - 68, H - 68], outline=(32, 86, 54, 255), width=4)
    f_ch1 = load_font(62, bold=True, serif=True)
    f_ch2 = load_font(42, bold=True, serif=True)
    f_ch3 = load_font(32, bold=False, serif=True)
    for txt, yy, fnt, col in [
        ("THE PHI KAPPA PSI FRATERNITY", hh + 120, f_ch2, (138, 34, 42, 255)),
        ("INDIANA DELTA", hh + 210, f_ch1, (32, 56, 40, 255)),
        ("CHARTERED JUNE 5, 1901", hh + 305, f_ch2, (74, 58, 42, 255)),
        ("Purdue University • West Lafayette, Indiana", hh + 390, f_ch3, (64, 58, 50, 255)),
        ("1307 Tower Drive Chapter House • Dedicated 2010", hh + 460, f_ch3, (64, 58, 50, 255)),
        ("United in the Great Joy of Serving Others", hh + 560, f_ch3, (138, 34, 42, 255)),
    ]:
        tb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((hw - (tb[2] - tb[0])) // 2, yy), txt, fill=col, font=fnt)
    d.ellipse([hw // 2 - 90, H - 300, hw // 2 + 90, H - 120], fill=(196, 160, 74, 255), outline=(124, 92, 34, 255), width=8)
    f_s = load_font(46, bold=True, serif=True)
    tb = d.textbbox((0, 0), "1901", font=f_s)
    d.text((hw // 2 - (tb[2] - tb[0]) // 2, H - 236), "1901", fill=(74, 48, 22, 255), font=f_s)

    # --- BR: Purdue Architectural Sepia Engraving ---
    d.rectangle([hw, hh, W, H], fill=(232, 224, 208, 255))
    d.rectangle([hw + 70, hh + 70, W - 70, H - 70], fill=(214, 202, 182, 255), outline=(74, 64, 52, 255), width=6)
    bx0, by0 = hw + 170, hh + 310
    d.polygon([(bx0, by0), (hw + hw // 2, hh + 170), (W - 170, by0)], fill=(142, 130, 114, 255), outline=(58, 50, 42, 255), width=6)
    d.rectangle([bx0 + 30, by0, W - 200, H - 220], fill=(168, 152, 132, 255), outline=(58, 50, 42, 255), width=6)
    for k in range(4):
        cxp = bx0 + 80 + k * 155
        d.rectangle([cxp, by0 + 18, cxp + 52, H - 220], fill=(224, 216, 200, 255), outline=(58, 50, 42, 255), width=5)
    f_cap = load_font(36, bold=True, serif=True)
    txt = "INDIANA DELTA • 1307 TOWER DR"
    tb = d.textbbox((0, 0), txt, font=f_cap)
    d.text((hw + (hw - (tb[2] - tb[0])) // 2, H - 155), txt, fill=(64, 54, 44, 255), font=f_cap)

    save_2x(img, os.path.join(OUT_DIR, "pkp_composites_art.png"))


def make_chapter_banner():
    """Cardinal Red & Hunter Green Phi Kappa Psi Chapter Banner."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (132, 28, 36, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (W, 0), (W, H), (0, H)], fill=(132, 28, 36, 255))
    d.polygon([(W // 2 + 120, 0), (W, 0), (W, H), (W // 2 - 120, H)], fill=(26, 76, 46, 255))
    d.rectangle([42, 42, W - 42, H - 42], outline=(212, 178, 96, 255), width=14)
    d.rectangle([68, 68, W - 68, H - 68], outline=(242, 232, 206, 255), width=4)

    f_big = load_font(150, bold=True, serif=True)
    f_sub = load_font(76, bold=True, serif=True)
    f_sm = load_font(52, bold=False, serif=True)
    for txt, yy, fnt, col in [
        ("PHI KAPPA PSI", 210, f_big, (246, 238, 218, 255)),
        ("INDIANA DELTA CHAPTER", 440, f_sub, (224, 192, 108, 255)),
        ("PURDUE UNIVERSITY • EST. 1901 • 1307 TOWER DRIVE", 610, f_sm, (240, 234, 220, 255)),
    ]:
        tb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((W - (tb[2] - tb[0])) // 2, yy), txt, fill=col, font=fnt)

    save_2x(img, os.path.join(OUT_DIR, "pkp_chapter_banner.png"))


def make_lounge_oriental_rug():
    """Rich traditional Georgian Oriental woven area rug in deep burgundy/crimson, hunter green, navy & antique gold."""
    W, H = 2048, 1408
    img = Image.new("RGBA", (W, H), (92, 22, 26, 255))
    d = ImageDraw.Draw(img)

    # Outer woven wool fringe border + deep navy/hunter guard stripes
    d.rectangle([0, 0, W, H], fill=(64, 18, 22, 255))
    d.rectangle([28, 28, W - 28, H - 28], fill=(24, 54, 38, 255), outline=(176, 142, 76, 255), width=10)
    d.rectangle([120, 120, W - 120, H - 120], fill=(198, 178, 134, 255), outline=(54, 22, 24, 255), width=8)
    d.rectangle([156, 156, W - 156, H - 156], fill=(104, 24, 28, 255), outline=(182, 148, 82, 255), width=10)

    # Ornamental floral/geometric medallions around main hunter-green border band
    for x in range(110, W - 100, 96):
        for y in (74, H - 74):
            d.polygon([(x, y - 28), (x + 28, y), (x, y + 28), (x - 28, y)], fill=(186, 152, 84, 255), outline=(92, 22, 26, 255), width=3)
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(132, 32, 36, 255))
    for y in range(170, H - 150, 96):
        for x in (74, W - 74):
            d.polygon([(x, y - 28), (x + 28, y), (x, y + 28), (x - 28, y)], fill=(186, 152, 84, 255), outline=(92, 22, 26, 255), width=3)
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(132, 32, 36, 255))

    # Corner spandrel ornaments inside crimson field
    for sx, sy in [(176, 176), (W - 176, 176), (176, H - 176), (W - 176, H - 176)]:
        dx = 1 if sx < W // 2 else -1
        dy = 1 if sy < H // 2 else -1
        d.polygon([(sx, sy), (sx + dx * 220, sy), (sx + dx * 130, sy + dy * 110), (sx, sy + dy * 200)],
                  fill=(24, 54, 38, 255), outline=(188, 156, 88, 255), width=6)
        d.ellipse([sx + dx * 48 - 22, sy + dy * 48 - 22, sx + dx * 48 + 22, sy + dy * 48 + 22],
                  fill=(188, 156, 88, 255))

    # Subtle repeating woven botanical trellis inside deep burgundy field
    for gx in range(260, W - 240, 140):
        for gy in range(250, H - 230, 130):
            d.polygon([(gx, gy - 26), (gx + 22, gy), (gx, gy + 26), (gx - 22, gy)],
                      fill=(84, 18, 22, 255), outline=(138, 96, 52, 255), width=3)
            d.ellipse([gx - 7, gy - 7, gx + 7, gy + 7], fill=(176, 142, 76, 255))

    # Central Grand Scalloped Oriental Medallion (deep hunter-green + cream + gold filigree)
    cx, cy = W // 2, H // 2
    for rx, ry, col, outc, w in [
        (420, 290, (24, 54, 38, 255), (192, 160, 92, 255), 10),
        (330, 220, (196, 176, 132, 255), (92, 22, 26, 255), 8),
        (235, 152, (98, 22, 28, 255), (192, 160, 92, 255), 7),
        (115, 76, (28, 62, 42, 255), (212, 182, 108, 255), 6),
    ]:
        pts = []
        for k in range(32):
            a = 2.0 * math.pi * k / 32
            scallop = 1.0 + 0.06 * math.cos(8 * a)
            pts.append((cx + rx * scallop * math.cos(a), cy + ry * scallop * math.sin(a)))
        d.polygon(pts, fill=col, outline=outc, width=w)
    # Medallion pendants left & right
    for side in (-1, 1):
        px = cx + side * 520
        d.polygon([(px - side * 90, cy), (px, cy - 64), (px + side * 90, cy), (px, cy + 64)],
                  fill=(24, 54, 38, 255), outline=(192, 160, 92, 255), width=6)
        d.ellipse([px - 22, cy - 22, px + 22, cy + 22], fill=(188, 156, 88, 255))

    # Subtle woven textile grain overlay
    rng = random.Random(77)
    for y in range(0, H, 6):
        alpha = 18 if (y // 6) % 2 == 0 else 8
        d.line([(0, y), (W, y)], fill=(20, 14, 12, alpha), width=2)
    for x in range(0, W, 8):
        v = rng.randint(6, 16)
        d.line([(x, 0), (x, H)], fill=(245, 232, 200, v), width=1)

    save_2x(img, os.path.join(OUT_DIR, "pkp_lounge_rug.png"))


if __name__ == "__main__":
    make_foyer_crest_mosaic()
    make_composites_art_atlas()
    make_chapter_banner()
    make_lounge_oriental_rug()
