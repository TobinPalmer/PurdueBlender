import os, math, random
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "life_science_plant_and_soils_laboratory"
TEX_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def fnt(sz, kind="sans"):
    return ImageFont.truetype(FONT_SERIF if kind == "serif" else FONT_SANS, sz)

def save_ss(im, name):
    w, h = im.size
    im.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA").save(os.path.join(TEX_DIR, name))

def make_materials_textures():
    # 1. Classic 1950 Purdue Red-Brown Running-Bond Brick (calibrated 1:1 to sv_01 & sv_02!)
    rng = random.Random(1950)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (144, 138, 130, 255))
    dr = ImageDraw.Draw(im)
    cols = [(114, 52, 42), (102, 46, 38), (126, 58, 46), (92, 42, 36), (118, 56, 44), (84, 38, 32)]
    rows, nc = 24, 8
    rh, cw = H / rows, W / nc
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, nc + 1):
            x0, y0 = int(c * cw + off + 3), int(r * rh + 3)
            x1, y1 = int((c + 1) * cw + off - 3), int((r + 1) * rh - 3)
            bc = rng.choice(cols); j = rng.randint(-7, 7)
            dr.rectangle([x0, y0, x1, y1], fill=tuple(max(0, min(255, v + j)) for v in bc) + (255,))
    save_ss(im, "lsps_brick.png")

    # 2. Pale Weathered Indiana Limestone Ashlar (window surrounds, sills, lintels & coping!)
    im = Image.new("RGBA", (W, H), (168, 162, 150, 255))
    dr = ImageDraw.Draw(im)
    rows = 8; rh = H / rows
    for r in range(rows):
        x = -(r % 2) * 140
        while x < W:
            bw = rng.randint(240, 380); v = rng.randint(198, 214)
            dr.rectangle([x + 3, int(r * rh) + 3, x + bw - 3, int((r + 1) * rh) - 3], fill=(v + 2, v, v - 10, 255))
            x += bw
    save_ss(im, "lsps_limestone.png")

    # 3. Bright White Flat TPO Roof Membrane w/ Subtle Seam Lines (exact gis_footprint_overlay.jpg!)
    im = Image.new("RGBA", (W, H), (222, 224, 226, 255))
    dr = ImageDraw.Draw(im)
    for x in range(0, W, 128):
        dr.line([(x, 0), (x, H)], fill=(196, 200, 204, 255), width=3)
    for _ in range(900):
        px, py = rng.randint(0, W - 12), rng.randint(0, H - 12)
        v = rng.randint(210, 232)
        dr.rectangle([px, py, px + rng.randint(4, 12), py + rng.randint(4, 12)], fill=(v, v + 1, v + 2, 255))
    save_ss(im, "lsps_tpo_roof.png")

    # 4. Horizontal Galvanized Mechanical Louver (West 2F South Bay #4 exact sv_02!)
    im = Image.new("RGBA", (512, 1024), (174, 178, 180, 255))
    dr = ImageDraw.Draw(im)
    for y in range(20, 1004, 26):
        dr.rectangle([16, y, 496, y + 14], fill=(208, 212, 214, 255))
        dr.rectangle([16, y + 14, 496, y + 24], fill=(104, 108, 112, 255))
    dr.rectangle([8, 8, 504, 1016], outline=(146, 150, 154, 255), width=14)
    save_ss(im, "lsps_louver.png")

    # 5. Mid-Century Institutional Terrazzo Corridor & Lobby Floor
    im = Image.new("RGBA", (W, H), (214, 212, 206, 255))
    dr = ImageDraw.Draw(im)
    for _ in range(1100):
        px, py = rng.randint(0, W - 8), rng.randint(0, H - 8); sz = rng.randint(3, 9)
        col = rng.choice([(148, 146, 140, 255), (108, 108, 104, 255), (186, 178, 156, 255), (236, 236, 232, 255)])
        dr.ellipse([px, py, px + sz, py + sz], fill=col)
    for k in range(0, W, 256):
        dr.line([(k, 0), (k, H)], fill=(154, 154, 152, 255), width=4)
        dr.line([(0, k), (W, k)], fill=(154, 154, 152, 255), width=4)
    save_ss(im, "lsps_terrazzo.png")

    # 6. Laboratory Seamless Vinyl / Epoxy Floor (clean institutional speckled gray-sand)
    im = Image.new("RGBA", (W, H), (186, 190, 192, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            j = rng.randint(-5, 5)
            dr.rectangle([c*128+2, r*128+2, (c+1)*128-2, (r+1)*128-2], fill=(192+j, 196+j, 198+j, 255))
    for _ in range(800):
        px, py = rng.randint(0, W - 6), rng.randint(0, H - 6)
        v = rng.randint(154, 224)
        dr.rectangle([px, py, px + 4, py + 4], fill=(v, v + 2, v + 4, 255))
    save_ss(im, "lsps_lab_floor.png")

    # 7. White Subway Tile (Restrooms) + Restroom Ceramic Floor Tile
    im = Image.new("RGBA", (W, H), (176, 178, 180, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8; rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            dr.rectangle([int(c*cw+off+3), int(r*rh+3), int((c+1)*cw+off-3), int((r+1)*rh-3)], fill=(242, 242, 240, 255))
    save_ss(im, "lsps_subway_tile.png")

    im = Image.new("RGBA", (W, H), (156, 160, 164, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            j = ((r * 5 + c * 9) % 7) - 3
            dr.rectangle([c*128+4, r*128+4, (c+1)*128-4, (r+1)*128-4], fill=(214+j, 214+j, 212+j, 255))
    save_ss(im, "lsps_bath_floor.png")

    # 8. Basement Sealed Concrete Floor
    im = Image.new("RGBA", (W, H), (142, 144, 146, 255))
    dr = ImageDraw.Draw(im)
    for k in range(0, W, 256):
        dr.line([(k, 0), (k, H)], fill=(116, 118, 120, 255), width=4)
        dr.line([(0, k), (W, k)], fill=(116, 118, 120, 255), width=4)
    save_ss(im, "lsps_concrete_flr.png")

    # 9. Warm Oak Office / Seminar Floor
    im = Image.new("RGBA", (W, H), (58, 42, 28, 255))
    dr = ImageDraw.Draw(im)
    for r in range(12):
        x = -rng.randint(0, 200); y0, y1 = int(r * H / 12), int((r + 1) * H / 12)
        while x < W:
            pw = rng.randint(260, 420); dv = rng.randint(-10, 10)
            dr.rectangle([x + 2, y0 + 2, x + pw - 2, y1 - 2], fill=(154 + dv, 112 + dv, 70 + dv, 255))
            x += pw
    save_ss(im, "lsps_oak_floor.png")

def make_signage_and_displays():
    # 10. Official Brushed Bronze-Pewter Purdue Entrance Plaque ("LIFE SCIENCE PLANT AND SOILS LABORATORY", exact sv_02!)
    im = Image.new("RGBA", (1024, 680), (54, 52, 48, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 1006, 662], fill=(44, 42, 40, 255), outline=(212, 178, 72, 255), width=14)
    dr.text((512, 138), "PURDUE UNIVERSITY", fill=(234, 198, 78, 255), font=fnt(44, "serif"), anchor="mm")
    dr.line([(150, 205), (874, 205)], fill=(212, 178, 72, 255), width=6)
    dr.text((512, 310), "LIFE SCIENCE PLANT", fill=(246, 244, 238, 255), font=fnt(64, "sans"), anchor="mm")
    dr.text((512, 405), "AND SOILS LABORATORY", fill=(246, 244, 238, 255), font=fnt(60, "sans"), anchor="mm")
    dr.text((512, 535), "LSPS  •  150 S. RUSSELL ST.  •  EST. 1950", fill=(214, 186, 98, 255), font=fnt(34, "sans"), anchor="mm")
    save_ss(im, "lsps_entry_plaque.png")

    # 11. Official Dark-Slate "PLANT & PEST DIAGNOSTIC LABORATORY" Wall Sign (exact sv_02!)
    im = Image.new("RGBA", (1100, 620), (30, 34, 38, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1084, 604], outline=(206, 172, 64, 255), width=12)
    dr.text((550, 145), "PLANT & PEST", fill=(244, 244, 240, 255), font=fnt(86, "sans"), anchor="mm")
    dr.text((550, 255), "DIAGNOSTIC LABORATORY", fill=(232, 194, 72, 255), font=fnt(62, "sans"), anchor="mm")
    dr.line([(130, 345), (970, 345)], fill=(206, 172, 64, 255), width=6)
    dr.text((550, 435), "PURDUE EXTENSION  •  ROOM 101", fill=(238, 238, 234, 255), font=fnt(46, "sans"), anchor="mm")
    dr.text((550, 520), "SAMPLE DROP-OFF WEST ENTRANCE", fill=(186, 194, 202, 255), font=fnt(34, "sans"), anchor="mm")
    save_ss(im, "lsps_ppdl_sign.png")

    # 12. Interior Lobby Directory Board ("LSPS BUILDING DIRECTORY")
    im = Image.new("RGBA", (1200, 900), (24, 26, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1180, 880], outline=(206, 170, 58, 255), width=12)
    dr.text((600, 105), "LIFE SCIENCE PLANT & SOILS LAB (LSPS)", fill=(232, 194, 68, 255), font=fnt(46, "sans"), anchor="mm")
    dr.line([(90, 172), (1110, 172)], fill=(206, 170, 58, 255), width=5)
    rows_d = [
        ("LEVEL 1  |  RM 101", "Plant & Pest Diagnostic Laboratory (PPDL)"),
        ("LEVEL 1  |  RM 110", "Agronomy Sample Drying Suite (15 Dryers)"),
        ("LEVEL 1  |  RM 120", "Soil Grinding, Sieving & Dust-Arrester Lab"),
        ("LEVEL 1  |  RM 130", "Soil Chemistry & ICP-OES Spectroscopy Lab"),
        ("LEVEL 1  |  SOUTH",  "Life Science Ranges Greenhouse Link"),
        ("LEVEL 2  |  RM 201", "Plant Genetics & Conviron Growth Chambers"),
        ("LEVEL 2  |  RM 220", "Agronomy Seminar Room & Lilly Skybridge"),
        ("BASEMENT |  RM B10", "Walk-In Climate-Controlled Seed Vault"),
    ]
    for i, (k, v) in enumerate(rows_d):
        y = 240 + i * 76
        dr.text((86, y), k, fill=(232, 194, 72, 255), font=fnt(24, "sans"))
        dr.text((370, y), v, fill=(240, 240, 236, 255), font=fnt(24, "sans"))
    save_ss(im, "lsps_directory.png")

    # 13. Room 101 PPDL Diagnostic Reference Wall Chart (Plant Pathology & Entomology)
    im = Image.new("RGBA", (1400, 820), (246, 247, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1384, 804], outline=(42, 92, 54, 255), width=12)
    dr.rectangle([16, 16, 1384, 132], fill=(32, 74, 44, 255))
    dr.text((700, 74), "PURDUE PLANT & PEST DIAGNOSTIC LABORATORY • ROOM 101", fill=(244, 242, 232, 255), font=fnt(38, "sans"), anchor="mm")
    cards = [
        ("CORN & SOYBEAN PATHOLOGY", (46, 122, 62), "Gray Leaf Spot • Tar Spot • SDS Assay"),
        ("TURF & ORNAMENTAL", (62, 136, 78), "Fungal Isolation • Microscopy Key"),
        ("ENTOMOLOGY & NEMATODES", (148, 96, 36), "Morphological ID • Cyst Extraction"),
        ("SOIL & PLANT TISSUE", (112, 72, 42), "pH • N-P-K • Micronutrient Panel"),
    ]
    for i, (ttl, col, sub) in enumerate(cards):
        cx = 365 if i % 2 == 0 else 1035; cy = 310 if i < 2 else 600
        dr.rectangle([cx - 295, cy - 115, cx + 295, cy + 115], fill=(236, 240, 234, 255), outline=col + (255,), width=6)
        dr.rectangle([cx - 295, cy - 115, cx + 295, cy - 45], fill=col + (255,))
        dr.text((cx, cy - 80), ttl, fill=(250, 250, 246, 255), font=fnt(28, "sans"), anchor="mm")
        dr.text((cx, cy + 35), sub, fill=(36, 40, 38, 255), font=fnt(26, "sans"), anchor="mm")
    save_ss(im, "lsps_ppdl_chart.png")

    # 14. 2F Agronomy Genomics & Soil Seminar Projection Screen
    im = Image.new("RGBA", (1600, 900), (18, 28, 42, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 1600, 128], fill=(28, 26, 22, 255))
    dr.text((800, 64), "PURDUE AGRONOMY  •  SOIL CARBON & CROP GENOMICS SEMINAR", fill=(234, 194, 66, 255), font=fnt(40, "sans"), anchor="mm")
    # Bar chart & spectral plot graphic
    dr.rectangle([90, 210, 760, 790], fill=(26, 38, 56, 255), outline=(92, 118, 152, 255), width=4)
    dr.text((425, 255), "ROOT BIOMASS vs. SOIL NITROGEN", fill=(226, 234, 242, 255), font=fnt(28, "sans"), anchor="mm")
    bars = [210, 275, 330, 315, 365, 395]
    for i, bh in enumerate(bars):
        bx = 160 + i * 95
        dr.rectangle([bx, 740 - bh, bx + 56, 740], fill=(74, 184, 108, 255) if i % 2 == 0 else (218, 178, 56, 255))
    dr.rectangle([830, 210, 1510, 790], fill=(26, 38, 56, 255), outline=(92, 118, 152, 255), width=4)
    dr.text((1170, 255), "MIDWEST SOIL HORIZON PROFILE", fill=(226, 234, 242, 255), font=fnt(28, "sans"), anchor="mm")
    horizons = [("O / A  Topsoil (0-25 cm)", (76, 52, 36)), ("E  Eluviated (25-45 cm)", (132, 104, 78)),
                ("Bt  Clay Subsoil (45-95 cm)", (148, 86, 52)), ("C  Glacial Till (>95 cm)", (158, 146, 126))]
    for i, (hlbl, hcol) in enumerate(horizons):
        y0 = 310 + i * 110
        dr.rectangle([880, y0, 1460, y0 + 96], fill=hcol + (255,))
        dr.text((1170, y0 + 48), hlbl, fill=(248, 246, 240, 255), font=fnt(28, "sans"), anchor="mm")
    save_ss(im, "lsps_seminar_screen.png")

    # 15. Diagnostic Computer / Microscope Imaging Monitor UI
    im = Image.new("RGBA", (900, 560), (16, 22, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 900, 64], fill=(28, 30, 34, 255))
    dr.text((24, 32), "PPDL MICROSCOPY & ICP-OES LAB WORKSTATION", fill=(232, 194, 70, 255), font=fnt(24, "sans"), anchor="lm")
    # Microscope cell view on left + data table on right
    dr.ellipse([54, 110, 410, 466], fill=(32, 86, 48, 255), outline=(142, 214, 154, 255), width=6)
    for ox, oy in [(155, 210), (235, 255), (295, 195), (195, 345), (285, 340)]:
        dr.ellipse([ox-32, oy-24, ox+32, oy+24], fill=(82, 174, 96, 255), outline=(186, 242, 190, 255), width=3)
    for k in range(5):
        dr.rectangle([455, 118 + k * 74, 855, 174 + k * 74], fill=(28, 38, 52, 255), outline=(88, 112, 138, 255), width=3)
    save_ss(im, "lsps_lab_monitor.png")

    # 16. Basement Walk-In Seed Vault Digital Climate Control Panel ("4.0 C | 35% RH | GERMPLASM VAULT")
    im = Image.new("RGBA", (800, 520), (26, 30, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 782, 502], outline=(112, 120, 128, 255), width=10)
    dr.text((400, 82), "AGRONOMY GERMPLASM SEED VAULT", fill=(232, 194, 70, 255), font=fnt(34, "sans"), anchor="mm")
    dr.rectangle([66, 146, 376, 336], fill=(12, 22, 18, 255), outline=(72, 186, 118, 255), width=5)
    dr.text((221, 215), "4.0 °C", fill=(94, 244, 146, 255), font=fnt(74, "sans"), anchor="mm")
    dr.text((221, 294), "VAULT TEMP", fill=(176, 214, 188, 255), font=fnt(24, "sans"), anchor="mm")
    dr.rectangle([424, 146, 734, 336], fill=(12, 20, 28, 255), outline=(78, 168, 226, 255), width=5)
    dr.text((579, 215), "35% RH", fill=(102, 208, 252, 255), font=fnt(66, "sans"), anchor="mm")
    dr.text((579, 294), "DEHUMIDIFIED", fill=(178, 208, 228, 255), font=fnt(24, "sans"), anchor="mm")
    dr.text((400, 424), "STATUS: NOMINAL  •  1,163 SQ FT COLD STORAGE", fill=(214, 222, 226, 255), font=fnt(26, "sans"), anchor="mm")
    save_ss(im, "lsps_vault_panel.png")

    # 17. Lab Safety / Chemical Hygiene / GHS Poster
    im = Image.new("RGBA", (900, 1100), (248, 248, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 884, 1084], outline=(186, 44, 36, 255), width=14)
    dr.rectangle([16, 16, 884, 164], fill=(186, 44, 36, 255))
    dr.text((450, 90), "LABORATORY SAFETY", fill=(252, 250, 246, 255), font=fnt(56, "sans"), anchor="mm")
    for idx, line in enumerate([
        "• EYE PROTECTION & LAB COAT REQUIRED",
        "• FUME HOOD SASH AT 18\" WORKING HEIGHT",
        "• EMERGENCY EYEWASH & SHOWER AT EXIT",
        "• SOIL & PLANT SAMPLES LABELED BY LOT",
        "• PURDUE REM SAFETY HOTLINE: 49-46371",
    ]):
        dr.text((68, 245 + idx * 145), line, fill=(32, 34, 38, 255), font=fnt(30, "sans"))
    save_ss(im, "lsps_safety_poster.png")

    # 18. Glowing Red EXIT Sign
    im = Image.new("RGBA", (720, 320), (240, 242, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 706, 306], fill=(246, 246, 246, 255), outline=(176, 180, 184, 255), width=12)
    dr.text((360, 162), "E X I T", fill=(216, 24, 24, 255), font=fnt(154, "sans"), anchor="mm")
    save_ss(im, "lsps_exit_sign.png")

    # 19. Purdue Agronomy Historic Corn/Soil Campus Art Print (Office & Seminar Wall)
    im = Image.new("RGBA", (1100, 760), (244, 240, 230, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1080, 740], outline=(176, 142, 52, 255), width=8)
    for y in range(50, 440):
        t = (y - 50) / 390.0
        dr.line([(50, y), (1050, y)], fill=(int(96 + 112*t), int(154 + 68*t), int(212 - 22*t), 255))
    dr.rectangle([50, 440, 1050, 620], fill=(74, 118, 52, 255))
    # Stylized Indiana research plots & greenhouse roof silhouette
    for k in range(6):
        dr.polygon([(80 + k*160, 620), (140 + k*160, 440), (195 + k*160, 440), (165 + k*160, 620)], fill=(54 + (k%2)*24, 102 + (k%2)*20, 42, 255))
    dr.rectangle([260, 330, 840, 440], fill=(138, 60, 46, 255))
    dr.rectangle([248, 320, 852, 336], fill=(216, 208, 190, 255))
    for wx in range(290, 810, 64):
        dr.rectangle([wx, 355, wx + 42, 412], fill=(196, 214, 228, 255))
    dr.text((550, 682), "PURDUE COLLEGE OF AGRICULTURE  •  AGRONOMY & BOTANY", fill=(36, 32, 26, 255), font=fnt(30, "serif"), anchor="mm")
    save_ss(im, "lsps_ag_art.png")

    # 20. Seminar Room Clean Academic Whiteboard
    im = Image.new("RGBA", (1400, 720), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1386, 706], outline=(156, 160, 164, 255), width=12)
    dr.text((74, 82), "LSPS RESEARCH SCHEDULE  •  WEEKLY LAB MEETINGS", fill=(28, 32, 38, 255), font=fnt(38, "sans"))
    dr.line([(70, 144), (1330, 144)], fill=(46, 112, 64, 255), width=6)
    for i, ln in enumerate([
        "• Mon 9:00 AM — Plant & Pest Diagnostic Lab Case Triage (Rm 101)",
        "• Tue 1:30 PM — Soil Carbon & Nitrogen Mineralization Assay",
        "• Wed 10:00 AM — Growth Chamber Photoperiod Calibration (Rm 201)",
        "• Thu 3:00 PM — Germplasm Cold-Vault Inventory Audit (Rm B10)",
    ]):
        dr.text((80, 205 + i * 112), ln, fill=(38, 42, 48, 255), font=fnt(32, "sans"))
    save_ss(im, "lsps_whiteboard.png")

    # 21. Forced-Air Sample Drying Protocol Poster (Room 110 Sample Drying Suite)
    im = Image.new("RGBA", (1200, 760), (246, 247, 243, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1184, 744], outline=(34, 78, 48, 255), width=12)
    dr.rectangle([16, 16, 1184, 140], fill=(32, 72, 44, 255))
    dr.text((600, 78), "FORCED-AIR SAMPLE DRYING PROTOCOL  •  RM 110", fill=(238, 202, 78, 255), font=fnt(36, "sans"), anchor="mm")
    for idx, (tag, desc) in enumerate([
        ("1. FORAGE & TISSUE",   "Dry at 60 °C for 48–72 hrs until constant mass"),
        ("2. GRAIN & SOIL",      "Dry at 70 °C in barcoded stainless mesh trays"),
        ("3. AIRFLOW CLEARANCE", "Keep upper & lower intake louvers unobstructed"),
        ("4. LOGGING & SAFETY",  "Record oven ID (#1–#15), lot code & tare weight"),
    ]):
        yy = 210 + idx * 124
        dr.rectangle([62, yy - 24, 1138, yy + 74], fill=(235, 240, 234, 255), outline=(146, 166, 150, 255), width=3)
        dr.text((88, yy + 25), tag, fill=(32, 76, 44, 255), font=fnt(26, "sans"), anchor="lm")
        dr.text((430, yy + 25), desc, fill=(36, 40, 38, 255), font=fnt(25, "sans"), anchor="lm")
    save_ss(im, "lsps_drying_protocol.png")

if __name__ == "__main__":
    make_materials_textures()
    make_signage_and_displays()
    print(f"Generated 21 LSPS RGBA textures in {TEX_DIR}")
