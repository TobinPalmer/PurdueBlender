"""Procedural & Archival RGBA Texture Generator for Rank 108: Pi Kappa Alpha — Beta Phi Chapter (629 N. University St.)."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
SRC_DIR = ROOT / "audit/massing_house_301841252_e4f8f05/second_pass/sources"
TEX_DIR = ROOT / "audit/massing_house_301841252_e4f8f05/second_pass/textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _font(size, bold=True):
    paths = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _sans(size, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()


def gen_brick():
    """Warm 1960s Georgian running-bond red-brown brick albedo + bump (matching pike_chapter_house_2023.jpg)."""
    rng = random.Random(1922)
    w, h = 1024, 1024
    alb = Image.new("RGBA", (w, h), (192, 188, 180, 255))
    bmp = Image.new("RGBA", (w, h), (75, 75, 75, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    rows, cols = 24, 10
    rh, cw = h / rows, w / cols
    m = 3
    palette = [
        (134, 67, 52), (122, 60, 48), (146, 75, 58),
        (114, 56, 46), (139, 71, 55), (104, 52, 43),
    ]
    for r in range(rows):
        off = (cw * 0.5) if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 1):
            x0, y0 = int(c * cw + off + m), int(r * rh + m)
            x1, y1 = int((c + 1) * cw + off - m), int((r + 1) * rh - m)
            base = rng.choice(palette)
            dv = rng.randint(-9, 9)
            col = (max(40, min(220, base[0] + dv)), max(30, min(200, base[1] + dv)), max(25, min(190, base[2] + dv)), 255)
            da.rectangle([x0, y0, x1, y1], fill=col)
            bv = rng.randint(185, 230)
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv, 255))
            # Subtle kiln speckling
            xa, xb = max(0, x0), min(w - 1, x1)
            ya, yb = max(0, y0), min(h - 1, y1)
            if xb > xa and yb > ya:
                for _ in range(10):
                    sx = rng.randint(xa, xb)
                    sy = rng.randint(ya, yb)
                    s = rng.randint(-16, 12)
                    da.point((sx, sy), fill=(max(30, col[0] + s), max(20, col[1] + s), max(20, col[2] + s), 255))
    alb.save(TEX_DIR / "pike_brick_albedo.png")
    bmp.filter(ImageFilter.GaussianBlur(0.8)).save(TEX_DIR / "pike_brick_bump.png")


def gen_metal_roof():
    """Light silver-gray standing-seam metal roof texture (matching pike_chapter_house_2023.jpg & esri_z19_aerial.jpg)."""
    rng = random.Random(1965)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (176, 180, 184, 255))
    dr = ImageDraw.Draw(im)
    panels = 16
    pw = w // panels
    for i in range(panels):
        x0 = i * pw
        v = rng.randint(-6, 6)
        dr.rectangle([x0, 0, x0 + pw, h], fill=(176 + v, 180 + v, 184 + v, 255))
        # Subtle longitudinal brushing
        for k in range(4):
            sx = x0 + 6 + k * (pw // 4)
            dr.line([(sx, 0), (sx, h)], fill=(170 + v, 174 + v, 178 + v, 255), width=1)
        # Raised standing seam (highlight + dark crisp shadow)
        dr.rectangle([x0, 0, x0 + 3, h], fill=(122, 127, 133, 255))
        dr.rectangle([x0 + 3, 0, x0 + 6, h], fill=(214, 218, 222, 255))
        dr.rectangle([x0 + 6, 0, x0 + 8, h], fill=(142, 146, 152, 255))
    im.save(TEX_DIR / "pike_metal_roof.png")


def gen_white_siding():
    """Crisp horizontal white lap siding for the portico pediment tympanum."""
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), (242, 241, 236, 255))
    dr = ImageDraw.Draw(im)
    strips = 24
    sh = h / strips
    for i in range(strips):
        y = int(i * sh)
        dr.rectangle([0, y, w, y + 3], fill=(195, 194, 188, 255))
        dr.rectangle([0, y + 3, w, y + 5], fill=(224, 223, 218, 255))
    im.save(TEX_DIR / "pike_siding_white.png")


def gen_frieze_sign():
    """White classical portico frieze reading PI KAPPA ALPHA in crisp unstretched charcoal-black serif capitals."""
    w, h = 2400, 144
    im = Image.new("RGBA", (w, h), (244, 243, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, w, 10], fill=(215, 214, 208, 255))
    dr.rectangle([0, h - 10, w, h], fill=(212, 211, 205, 255))
    txt = "PI  KAPPA  ALPHA"
    f = _font(88, bold=True)
    bb = dr.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text(((w - tw) // 2, (h - th) // 2 - 8), txt, fill=(36, 37, 40, 255), font=f)
    im.save(TEX_DIR / "pike_frieze_sign.png")


def gen_crest_shield():
    """Pi Kappa Alpha Shield & Diamond Coat-of-Arms (Garnet, Old Gold, White & Black)."""
    w, h = 512, 640
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Heraldic shield body
    pts = [(64, 56), (448, 56), (448, 360), (256, 584), (64, 360)]
    dr.polygon(pts, fill=(122, 28, 38, 255), outline=(206, 166, 62, 255))
    # Thick gold border
    for k in range(10):
        p2 = [(64 + k, 56 + k), (448 - k, 56 + k), (448 - k, 358 - k // 2), (256, 584 - k * 1.4), (64 + k, 358 - k // 2)]
        dr.line(p2 + [p2[0]], fill=(206, 166, 62, 255), width=2)
    # White diagonal bend
    dr.polygon([(82, 130), (140, 72), (430, 352), (372, 412)], fill=(244, 240, 232, 255))
    # Central black & gold diamond
    dm = [(256, 130), (358, 290), (256, 450), (154, 290)]
    dr.polygon(dm, fill=(26, 26, 30, 255), outline=(214, 175, 68, 255))
    dm2 = [(256, 152), (338, 290), (256, 428), (174, 290)]
    dr.polygon(dm2, fill=(122, 28, 38, 255), outline=(214, 175, 68, 255))
    # Gold letters ΦΦΚΑ across center
    f = _font(54, bold=True)
    txt = "ΦΦΚΑ"
    bb = dr.textbbox((0, 0), txt, font=f)
    dr.text(((w - (bb[2] - bb[0])) // 2, 260), txt, fill=(235, 198, 92, 255), font=f)
    im.save(TEX_DIR / "pike_crest_shield.png")


def gen_patio_pka():
    """Front concrete terrace plaza bordered in red brick w/ unstretched inlaid red-brick Greek letters Π Κ Α."""
    w, h = 1800, 384
    im = Image.new("RGBA", (w, h), (206, 202, 194, 255))
    dr = ImageDraw.Draw(im)
    for x in range(180, w, 180):
        dr.line([(x, 0), (x, h)], fill=(182, 178, 170, 255), width=3)
    for y in range(128, h, 128):
        dr.line([(0, y), (w, y)], fill=(182, 178, 170, 255), width=3)
    bcol = (138, 66, 52, 255)
    bw = 36
    dr.rectangle([0, 0, w, bw], fill=bcol)
    dr.rectangle([0, h - bw, w, h], fill=bcol)
    dr.rectangle([0, 0, bw, h], fill=bcol)
    dr.rectangle([w - bw, 0, w, h], fill=bcol)
    dr.rectangle([bw + 20, bw + 20, w - bw - 20, h - bw - 20], outline=bcol, width=12)
    f = _font(154, bold=True)
    txt = "Π     Κ     Α"
    bb = dr.textbbox((0, 0), txt, font=f)
    dr.text(((w - (bb[2] - bb[0])) // 2, (h - (bb[3] - bb[1])) // 2 - 18), txt, fill=(134, 62, 48, 255), font=f)
    im.save(TEX_DIR / "pike_patio_pka.png")


def gen_floors_and_rugs():
    """Black-and-cream honed marble foyer tile, dark oak planks, and Garnet & Old Gold rugs."""
    # 1. Honed marble foyer tile
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), (228, 224, 214, 255))
    dr = ImageDraw.Draw(im)
    n = 4
    s = w // n
    for r in range(n):
        for c in range(n):
            col = (232, 228, 218, 255) if (r + c) % 2 == 0 else (54, 56, 60, 255)
            dr.rectangle([c * s + 2, r * s + 2, (c + 1) * s - 2, (r + 1) * s - 2], fill=col)
    im.save(TEX_DIR / "pike_foyer_tile.png")

    # 2. Dark oak plank floor
    rng = random.Random(629)
    im = Image.new("RGBA", (1024, 1024), (118, 78, 48, 255))
    dr = ImageDraw.Draw(im)
    planks = 16
    pw = 1024 // planks
    for i in range(planks):
        x0 = i * pw
        v = rng.randint(-12, 12)
        col = (118 + v, 78 + int(v * 0.7), 48 + int(v * 0.5), 255)
        dr.rectangle([x0, 0, x0 + pw - 2, 1024], fill=col)
        dr.line([(x0 + pw - 1, 0), (x0 + pw - 1, 1024)], fill=(72, 46, 26, 255), width=2)
        jy = rng.randint(150, 880)
        dr.line([(x0, jy), (x0 + pw, jy)], fill=(78, 50, 30, 255), width=2)
        for g in range(6):
            gx = x0 + 6 + g * (pw // 6)
            dr.line([(gx, 0), (gx, 1024)], fill=(col[0] - 8, col[1] - 6, col[2] - 4, 255), width=1)
    im.save(TEX_DIR / "pike_oak_floor.png")

    # 3. Garnet & Old Gold Persian medallion rug (Great Room & Lounge)
    w, h = 1024, 768
    im = Image.new("RGBA", (w, h), (116, 28, 36, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, w - 28, h - 28], outline=(204, 168, 76, 255), width=18)
    dr.rectangle([62, 62, w - 62, h - 62], outline=(235, 224, 200, 255), width=10)
    dr.rectangle([86, 86, w - 86, h - 86], outline=(204, 168, 76, 255), width=6)
    cx, cy = w // 2, h // 2
    dr.polygon([(cx, cy - 175), (cx + 240, cy), (cx, cy + 175), (cx - 240, cy)], fill=(232, 220, 196, 255), outline=(204, 168, 76, 255))
    dr.polygon([(cx, cy - 115), (cx + 155, cy), (cx, cy + 115), (cx - 155, cy)], fill=(116, 28, 36, 255), outline=(204, 168, 76, 255))
    dr.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(204, 168, 76, 255))
    im.save(TEX_DIR / "pike_rug_garnet.png")

    # 4. Suite area rug (Warm cream w/ Garnet & Gold border)
    w, h = 512, 512
    im = Image.new("RGBA", (w, h), (222, 214, 198, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, w - 18, h - 18], outline=(118, 30, 38, 255), width=22)
    dr.rectangle([50, 50, w - 50, h - 50], outline=(198, 160, 68, 255), width=8)
    im.save(TEX_DIR / "pike_rug_suite.png")


def gen_art_and_screens():
    """Charter plaque, chapter composite, Purdue/Pike art, Smart TV, whiteboard, laptop, EXIT sign."""
    # 1. 1922 Beta Phi Charter Plaque
    w, h = 768, 1024
    im = Image.new("RGBA", (w, h), (104, 24, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, w - 28, h - 28], outline=(212, 174, 72, 255), width=10)
    dr.rectangle([48, 48, w - 48, h - 48], outline=(212, 174, 72, 255), width=4)
    # Diamond & shield top motif
    dr.polygon([(384, 96), (452, 170), (384, 244), (316, 170)], fill=(212, 174, 72, 255))
    dr.polygon([(384, 114), (434, 170), (384, 226), (334, 170)], fill=(104, 24, 32, 255))
    lines = [
        ("PI KAPPA ALPHA", 62, True, 290),
        ("BETA PHI CHAPTER", 44, True, 385),
        ("PURDUE UNIVERSITY", 34, False, 455),
        ("CHARTERED APRIL 12, 1922", 34, True, 560),
        ("629 N. UNIVERSITY STREET", 30, False, 635),
        ("WEST LAFAYETTE, INDIANA", 30, False, 685),
        ("SMYTHE AWARD EXCELLENCE", 28, True, 785),
        ("SCHOLARS • LEADERS • ATHLETES • GENTLEMEN", 22, False, 865),
    ]
    for txt, sz, bd, y in lines:
        f = _font(sz, bold=bd)
        bb = dr.textbbox((0, 0), txt, font=f)
        dr.text(((w - (bb[2] - bb[0])) // 2, y), txt, fill=(238, 206, 104, 255), font=f)
    dr.line([(120, 520), (w - 120, 520)], fill=(212, 174, 72, 255), width=3)
    dr.line([(120, 745), (w - 120, 745)], fill=(212, 174, 72, 255), width=3)
    im.save(TEX_DIR / "pike_charter_1922.png")

    # 2. Framed Brother Composite (generous mat border so 0 text ever clips!)
    w, h = 1024, 768
    im = Image.new("RGBA", (w, h), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, w - 42, h - 42], outline=(116, 28, 36, 255), width=8)
    f1, f2 = _font(36, True), _font(24, False)
    t1, t2 = "PI KAPPA ALPHA — BETA PHI CHAPTER", "PURDUE UNIVERSITY • 2025–2026"
    b1, b2 = dr.textbbox((0, 0), t1, font=f1), dr.textbbox((0, 0), t2, font=f2)
    dr.text(((w - (b1[2] - b1[0])) // 2, 74), t1, fill=(104, 24, 32, 255), font=f1)
    dr.text(((w - (b2[2] - b2[0])) // 2, 122), t2, fill=(75, 65, 55, 255), font=f2)
    rng = random.Random(42)
    for r in range(5):
        for c in range(10):
            px, py = 112 + c * 82, 184 + r * 98
            dr.rectangle([px, py, px + 62, py + 78], fill=(210, 206, 198, 255), outline=(140, 128, 112, 255), width=2)
            skin = (rng.randint(185, 225), rng.randint(145, 185), rng.randint(120, 155), 255)
            dr.ellipse([px + 18, py + 12, px + 44, py + 40], fill=skin)
            dr.polygon([(px + 10, py + 76), (px + 18, py + 44), (px + 44, py + 44), (px + 52, py + 76)], fill=(38, 42, 54, 255))
            dr.line([(px + 31, py + 46), (px + 31, py + 66)], fill=(122, 28, 38, 255), width=3)
    im.save(TEX_DIR / "pike_composite.png")

    # 3. Warm Vintage Sepia/Gold Archival Print of Purdue Chapter Heritage (above Great Room Fireplace!)
    src_photo = SRC_DIR / "pike_chapter_house_2023.jpg"
    if src_photo.exists():
        ph = Image.open(src_photo).convert("RGB")
        pw, ph_h = ph.size
        # Warm golden-hour portico close-up crop w/ museum cream mat & gold hairline
        crop = ph.crop((int(pw * 0.22), int(ph_h * 0.10), int(pw * 0.78), int(ph_h * 0.70))).resize((940, 580), Image.LANCZOS)
        # Subtle warm archival oil-tint pass
        px = crop.load()
        for y in range(580):
            for x in range(940):
                r, g, b = px[x, y]
                px[x, y] = (min(255, int(r * 1.05 + 8)), min(255, int(g * 1.00 + 4)), max(0, int(b * 0.90)))
        mat = Image.new("RGBA", (1024, 680), (242, 236, 224, 255))
        mat.paste(crop.convert("RGBA"), (42, 38))
        md = ImageDraw.Draw(mat)
        md.rectangle([38, 34, 986, 622], outline=(184, 148, 62, 255), width=3)
        f_cap = _font(22, True)
        cap = "PI KAPPA ALPHA • BETA PHI CHAPTER • PURDUE UNIVERSITY"
        bb = md.textbbox((0, 0), cap, font=f_cap)
        md.text(((1024 - (bb[2] - bb[0])) // 2, 634), cap, fill=(96, 28, 34, 255), font=f_cap)
        mat.save(TEX_DIR / "pike_art_campus.png")

    # 4. Archival Framed Print of Official 2023 Chapter House Photo
    src_photo = SRC_DIR / "pike_chapter_house_2023.jpg"
    if src_photo.exists():
        ph = Image.open(src_photo).convert("RGBA")
        # Crop neatly to building + lawn (no road clutter at bottom)
        pw, ph_h = ph.size
        ph = ph.crop((int(pw * 0.05), int(ph_h * 0.08), int(pw * 0.96), int(ph_h * 0.78))).resize((960, 600), Image.LANCZOS)
        mat = Image.new("RGBA", (1040, 680), (242, 238, 228, 255))
        mat.paste(ph, (40, 40))
        mat.save(TEX_DIR / "pike_art_house.png")

    # 5. 65" Smart TV Screen (2F Brotherhood Rec Lounge)
    w, h = 1024, 576
    im = Image.new("RGBA", (w, h), (22, 24, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, w, 92], fill=(116, 28, 36, 255))
    dr.text((38, 24), "PI KAPPA ALPHA • BETA PHI CHAPTER", fill=(238, 206, 104, 255), font=_sans(36, True))
    dr.rectangle([38, 124, 620, 536], fill=(34, 42, 52, 255), outline=(204, 168, 76, 255), width=3)
    dr.text((64, 152), "PURDUE GAME DAY LIVE", fill=(238, 206, 104, 255), font=_sans(34, True))
    dr.rectangle([64, 214, 594, 480], fill=(46, 108, 54, 255))
    for lx in range(114, 570, 55):
        dr.line([(lx, 214), (lx, 480)], fill=(225, 232, 225, 255), width=2)
    dr.text((195, 326), "PURDUE 31  —  IU 14", fill=(255, 255, 255, 255), font=_sans(30, True))
    dr.rectangle([648, 124, 986, 536], fill=(32, 34, 42, 255), outline=(116, 28, 36, 255), width=3)
    dr.text((672, 152), "CHAPTER WEEK", fill=(238, 206, 104, 255), font=_sans(26, True))
    for i, ev in enumerate(["MON  Chapter Mtg 7PM", "TUE  Study Tables 6PM", "THU  Intramural BB 8PM", "FRI  Philanthropy Prep", "SAT  Ross-Ade Tailgate"]):
        dr.text((672, 212 + i * 56), ev, fill=(228, 228, 232, 255), font=_sans(22, False))
    im.save(TEX_DIR / "pike_tv_screen.png")

    # 6. Engineering Whiteboard (3F Academic Study Commons)
    w, h = 1024, 512
    im = Image.new("RGBA", (w, h), (244, 246, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, w - 10, h - 10], outline=(185, 190, 196, 255), width=6)
    dr.text((48, 36), "ME 200 THERMODYNAMICS — BETA PHI STUDY SESSION", fill=(116, 28, 36, 255), font=_sans(28, True))
    dr.line([(48, 82), (960, 82)], fill=(45, 76, 138, 255), width=3)
    for i, eq in enumerate(["dU/dt = Q_dot - W_dot + sum(m_in h_in) - sum(m_out h_out)",
                            "PV = nRT   |   eta_Carnot = 1 - T_C / T_H",
                            "A = pi r^2   |   F_net = m * a   |   Sigma M_O = 0"]):
        dr.text((54, 118 + i * 74), eq, fill=(28, 52, 112, 255), font=_sans(26, False))
    # Neat P-V diagram sketch
    dr.line([(680, 440), (940, 440)], fill=(30, 30, 35, 255), width=4)
    dr.line([(680, 440), (680, 290)], fill=(30, 30, 35, 255), width=4)
    dr.arc([700, 300, 920, 460], 190, 340, fill=(148, 36, 44, 255), width=4)
    im.save(TEX_DIR / "pike_whiteboard.png")

    # 7. Laptop Screen
    w, h = 512, 320
    im = Image.new("RGBA", (w, h), (28, 34, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, w, 34], fill=(116, 28, 36, 255))
    dr.text((16, 8), "Purdue Engineering — Brightspace / CAD", fill=(242, 224, 148, 255), font=_sans(16, True))
    dr.rectangle([20, 52, 240, 292], fill=(238, 240, 244, 255))
    for i in range(7):
        dr.rectangle([34, 72 + i * 28, 215 - (i % 3) * 35, 86 + i * 28], fill=(120, 128, 140, 255))
    dr.rectangle([260, 52, 492, 292], fill=(38, 48, 62, 255), outline=(92, 148, 205, 255), width=2)
    dr.ellipse([325, 110, 425, 210], outline=(212, 174, 72, 255), width=4)
    im.save(TEX_DIR / "pike_laptop_screen.png")

    # 8. Illuminated Green EXIT Sign
    w, h = 512, 224
    im = Image.new("RGBA", (w, h), (22, 128, 68, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, w - 12, h - 12], outline=(235, 255, 242, 255), width=8)
    f = _sans(122, True)
    bb = dr.textbbox((0, 0), "EXIT", font=f)
    dr.text(((w - (bb[2] - bb[0])) // 2, (h - (bb[3] - bb[1])) // 2 - 14), "EXIT", fill=(245, 255, 248, 255), font=f)
    im.save(TEX_DIR / "pike_exit_sign.png")


def main():
    gen_brick()
    gen_metal_roof()
    gen_white_siding()
    gen_frieze_sign()
    gen_crest_shield()
    gen_patio_pka()
    gen_floors_and_rugs()
    gen_art_and_screens()
    print(f"Generated {len(list(TEX_DIR.glob('*.png')))} RGBA textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
