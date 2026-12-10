#!/usr/bin/env python3
"""Generate crisp high-resolution RGBA textures for R132 Purdue Drug Discovery Facility (revision_r02).
Fixes R01-F05:
- drug_conference_screen.png: full title fits cleanly inside safe margins (zero right-edge clipping)
- drug_posters_atlas.png: cleanly padded Quadrant 2 FLAMMABLE placard (zero SAFETY SHOWER atlas bleed)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/Supplemental/Verdana Bold.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_lobby_sign():
    """Brushed dark-bronze & Purdue old-gold lobby feature plaque."""
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (34, 32, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=(196, 164, 96, 255), width=6)
    dr.rectangle([30, 30, W - 30, H - 30], outline=(110, 96, 68, 255), width=2)
    cx, cy, r = 165, 256, 72
    pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    dr.polygon(pts, outline=(206, 178, 108, 255), fill=(46, 42, 36, 255))
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]
        dr.line([a, b], fill=(206, 178, 108, 255), width=5)
        dr.ellipse([a[0] - 8, a[1] - 8, a[0] + 8, a[1] + 8], fill=(230, 206, 145, 255))
    r2 = 42
    pts2 = [(cx + r2 * math.cos(math.radians(60 * i + 30)), cy + r2 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    for i in range(0, 6, 2):
        dr.line([pts2[i], pts2[(i + 1) % 6]], fill=(180, 152, 88, 255), width=4)
    f_sm = get_font(34, bold=True)
    f_lg = get_font(64, bold=True)
    f_sub = get_font(28, bold=False)
    dr.text((285, 118), "PURDUE UNIVERSITY", fill=(208, 180, 110, 255), font=f_sm)
    dr.line([(285, 168), (940, 168)], fill=(196, 164, 96, 255), width=3)
    dr.text((285, 192), "INSTITUTE FOR", fill=(242, 238, 228, 255), font=f_lg)
    dr.text((285, 266), "DRUG DISCOVERY", fill=(242, 238, 228, 255), font=f_lg)
    dr.text((285, 360), "720 CLINIC DRIVE  |  DISCOVERY PARK", fill=(178, 170, 154, 255), font=f_sub)
    im.save(OUT / "drug_lobby_sign.png")


def make_conference_screen():
    """Crisp molecular pharmacology & drug discovery presentation slide — full title strictly within safe margins!"""
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (18, 28, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 86], fill=(26, 40, 62, 255))
    dr.rectangle([0, 82, W, 88], fill=(206, 178, 108, 255))
    f_h = get_font(26, bold=True)
    f_m = get_font(22, bold=True)
    f_s = get_font(18, bold=False)
    title = "PURDUE DRUG DISCOVERY  —  LIGAND DOCKING & HTS ANALYSIS"
    tb = dr.textbbox((0, 0), title, font=f_h)
    tw = tb[2] - tb[0]
    dr.text(((W - tw) // 2, 28), title, fill=(242, 244, 248, 255), font=f_h)

    dr.rounded_rectangle([32, 112, 504, 536], radius=14, fill=(24, 38, 58, 255), outline=(64, 94, 134, 255), width=2)
    dr.text((54, 128), "Lead Candidate Scaffold (IC50 = 4.2 nM)", fill=(168, 214, 246, 255), font=f_m)

    def draw_hex(cx, cy, rad, col=(90, 210, 225, 255)):
        pts = [(cx + rad * math.cos(math.radians(60 * i)), cy + rad * math.sin(math.radians(60 * i))) for i in range(6)]
        for i in range(6):
            dr.line([pts[i], pts[(i + 1) % 6]], fill=col, width=4)
        for p in pts:
            dr.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=(240, 248, 255, 255))
        return pts

    p1 = draw_hex(165, 315, 58, (98, 216, 232, 255))
    p2 = draw_hex(280, 315, 58, (224, 186, 98, 255))
    p3 = draw_hex(378, 242, 48, (124, 224, 152, 255))
    dr.line([p1[0], p2[3]], fill=(240, 248, 255, 255), width=5)
    dr.line([p2[5], p3[2]], fill=(240, 248, 255, 255), width=5)
    dr.text((130, 424), "C22 H25 N3 O4  |  MW 395.45", fill=(210, 224, 240, 255), font=f_s)
    dr.text((130, 458), "Binding Affinity: -11.4 kcal/mol", fill=(138, 224, 168, 255), font=f_s)

    dr.rounded_rectangle([528, 112, 992, 536], radius=14, fill=(24, 38, 58, 255), outline=(64, 94, 134, 255), width=2)
    dr.text((552, 128), "Dose-Response Curve (Cell Viability)", fill=(236, 206, 126, 255), font=f_m)
    ax0, ay0, ax1, ay1 = 576, 435, 954, 195
    dr.line([(ax0, ay0), (ax1, ay0)], fill=(150, 172, 198, 255), width=3)
    dr.line([(ax0, ay0), (ax0, ay1)], fill=(150, 172, 198, 255), width=3)
    for gy in range(1, 5):
        yy = ay0 - gy * (ay0 - ay1) / 4
        dr.line([(ax0, yy), (ax1, yy)], fill=(44, 62, 88, 255), width=1)
    for col, shift in [((98, 216, 232, 255), 0.45), ((236, 188, 92, 255), 0.62)]:
        pts = []
        for s in range(41):
            t = s / 40.0
            y_val = 1.0 / (1.0 + math.exp(12.0 * (t - shift)))
            pts.append((ax0 + t * (ax1 - ax0), ay0 - y_val * (ay0 - ay1 - 15) - 10))
        dr.line(pts, fill=col, width=4)
        for idx in range(0, 41, 5):
            px, py = pts[idx]
            dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col)
    dr.text((596, 456), "log [Compound Concentration, uM]", fill=(184, 198, 218, 255), font=f_s)
    dr.text((596, 488), "Purdue Chemical Genomics Facility", fill=(208, 180, 110, 255), font=f_s)
    im.save(OUT / "drug_conference_screen.png")


def make_lab_posters_atlas():
    """2x2 atlas with cleanly isolated, generously padded sub-regions (ZERO UV bleed!)."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (242, 240, 234, 255))
    dr = ImageDraw.Draw(im)
    f_t = get_font(28, bold=True)
    f_b = get_font(20, bold=True)
    f_s = get_font(16, bold=False)

    # Quadrant 0 (Top-Left: u=0..0.5, v=0.5..1.0 -> y=0..512): Medicinal Chemistry Poster
    dr.rectangle([14, 14, 498, 498], fill=(246, 245, 240, 255), outline=(42, 56, 74, 255), width=6)
    dr.rectangle([14, 14, 498, 96], fill=(32, 48, 72, 255))
    dr.text((34, 30), "MEDICINAL CHEMISTRY", fill=(238, 206, 126, 255), font=f_t)
    dr.text((34, 66), "Targeted Kinase Inhibitors  |  Purdue IDD", fill=(224, 232, 242, 255), font=f_s)
    for ci, col in enumerate([(72, 138, 178, 255), (186, 136, 56, 255), (68, 148, 108, 255)]):
        x0 = 32 + ci * 150
        dr.rectangle([x0, 118, x0 + 136, 260], fill=(230, 234, 238, 255), outline=col, width=3)
        for bi in range(4):
            bh = 28 + ((ci * 3 + bi * 5) % 6) * 14
            dr.rectangle([x0 + 16 + bi * 28, 246 - bh, x0 + 36 + bi * 28, 246], fill=col)
        for li in range(7):
            dr.rectangle([x0, 282 + li * 26, x0 + 132 - (li % 3) * 18, 294 + li * 26], fill=(165, 172, 182, 255))

    # Quadrant 1 (Top-Right: u=0.5..1.0, v=0.5..1.0 -> x=512..1024, y=0..512): Structural Biology Poster
    dr.rectangle([526, 14, 1010, 498], fill=(246, 245, 240, 255), outline=(44, 72, 66, 255), width=6)
    dr.rectangle([526, 14, 1010, 96], fill=(34, 78, 72, 255))
    dr.text((546, 30), "STRUCTURAL BIOLOGY", fill=(236, 224, 168, 255), font=f_t)
    dr.text((546, 66), "Cryo-EM & Receptor Folding  |  Discovery Park", fill=(220, 240, 236, 255), font=f_s)
    for cx, cy, rad, col in [
        (680, 250, 92, (48, 138, 132, 255)),
        (760, 275, 76, (198, 142, 62, 255)),
        (850, 235, 68, (64, 108, 164, 255)),
    ]:
        dr.arc([cx - rad, cy - rad, cx + rad, cy + rad], 20, 310, fill=col, width=14)
        dr.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(228, 92, 68, 255))
    for li in range(4):
        dr.rectangle([552, 378 + li * 26, 980 - (li % 2) * 55, 390 + li * 26], fill=(156, 166, 174, 255))

    # Quadrant 2A (Top half of Bottom-Left: y=526..750 -> Blender UV v=0.268..0.486): Isolated FLAMMABLE Placard!
    dr.rectangle([16, 526, 496, 748], fill=(248, 246, 242, 255), outline=(186, 38, 32, 255), width=8)
    dr.rectangle([24, 534, 488, 636], fill=(186, 38, 32, 255))
    f_fl = get_font(54, bold=True)
    tb = dr.textbbox((0, 0), "FLAMMABLE", font=f_fl)
    dr.text(((512 - (tb[2] - tb[0])) // 2, 554), "FLAMMABLE", fill=(255, 255, 255, 255), font=f_fl)
    f_kf = get_font(36, bold=True)
    tb2 = dr.textbbox((0, 0), "KEEP FIRE AWAY", font=f_kf)
    dr.text(((512 - (tb2[2] - tb2[0])) // 2, 668), "KEEP FIRE AWAY", fill=(186, 38, 32, 255), font=f_kf)

    # Quadrant 2B (Bottom half of Bottom-Left: y=776..1010 -> Blender UV v=0.014..0.242): Isolated SAFETY SHOWER Sign!
    dr.rectangle([16, 776, 496, 1008], fill=(248, 246, 242, 255), outline=(24, 118, 64, 255), width=8)
    dr.rectangle([24, 784, 488, 902], fill=(24, 118, 64, 255))
    dr.text((74, 804), "SAFETY SHOWER", fill=(255, 255, 255, 255), font=get_font(38, bold=True))
    dr.text((146, 854), "& EYEWASH", fill=(230, 248, 236, 255), font=get_font(30, bold=True))
    dr.rectangle([24, 916, 488, 998], fill=(228, 178, 36, 255))
    dr.text((88, 926), "CAUTION: WET LAB", fill=(26, 26, 26, 255), font=get_font(30, bold=True))
    dr.text((92, 964), "PPE & EYE PROTECTION REQUIRED", fill=(36, 36, 36, 255), font=get_font(18, bold=True))

    # Quadrant 3 (Bottom-Right: u=0.5..1.0, v=0..0.5 -> x=512..1024, y=512..1024): Building Directory
    dr.rectangle([526, 526, 1010, 1010], fill=(38, 42, 48, 255), outline=(196, 164, 96, 255), width=6)
    dr.rectangle([526, 526, 1010, 616], fill=(24, 28, 34, 255))
    dr.text((560, 552), "BUILDING DIRECTORY", fill=(214, 184, 112, 255), font=get_font(34, bold=True))
    rows = [
        ("FLOOR 1", "Commons  |  Main Conference  |  Wet Labs"),
        ("FLOOR 2", "Synthesis Labs  |  Cell Culture  |  PI Suites"),
        ("FLOOR 3", "Medicinal Chem  |  HTS Core  |  Terrace"),
        ("SOUTH", "Restrooms  |  Elevator  |  Clinic Dr Exit"),
    ]
    for ri, (k, v) in enumerate(rows):
        yy = 648 + ri * 82
        dr.text((556, yy), k, fill=(214, 184, 112, 255), font=f_b)
        dr.text((556, yy + 28), v, fill=(232, 234, 238, 255), font=f_s)
        dr.line([(556, yy + 62), (980, yy + 62)], fill=(72, 78, 88, 255), width=2)
    im.save(OUT / "drug_posters_atlas.png")


def make_frosted_stripes():
    """Horizontal frosted privacy stripe texture matching P11 & P14 F1 Movable Glass Wall."""
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (210, 224, 224, 80))
    dr = ImageDraw.Draw(im)
    for i in range(9):
        y0 = int(H * (0.18 + i * 0.072))
        y1 = y0 + int(H * 0.044)
        dr.rectangle([0, y0, W, y1], fill=(238, 240, 236, 225))
    im.save(OUT / "drug_frosted_stripes.png")


if __name__ == "__main__":
    make_lobby_sign()
    make_conference_screen()
    make_lab_posters_atlas()
    make_frosted_stripes()
    for f in sorted(OUT.iterdir()):
        print("GENERATED:", f.name, f.stat().st_size, "bytes")
