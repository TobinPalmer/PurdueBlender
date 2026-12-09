"""
Generate 16 crisp packed RGBA procedural & TrueType signage/architectural textures for
Rank 175: David and Bonnie Brunner Farm Animal Hospital (BRFM, 415 S. Grant St.).
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "audit/david_and_bonnie_brunner_farm_animal_hospital/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf" if bold else "/mnt/c/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, w, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text(((w - (bb[2] - bb[0])) / 2.0, y), text, font=font, fill=fill)


def make_plaque_ext():
    w, h = 1280, 512
    img = Image.new("RGBA", (w, h), (36, 28, 22, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(1751)
    for _ in range(3500):
        c = rng.randint(26, 48)
        d.point((rng.randrange(w), rng.randrange(h)), fill=(c + 5, c, max(0, c - 6), 255))
    gold = (214, 180, 108, 255)
    dim = (168, 138, 82, 255)
    d.rectangle([20, 20, w - 20, h - 20], outline=gold, width=8)
    d.rectangle([38, 38, w - 38, h - 38], outline=dim, width=3)
    for rx, ry in [(56, 56), (w - 56, 56), (56, h - 56), (w - 56, h - 56)]:
        d.ellipse([rx - 9, ry - 9, rx + 9, ry + 9], fill=gold)
    draw_centered(d, w, 62, "PURDUE UNIVERSITY  •  COLLEGE OF VETERINARY MEDICINE", get_font(34, True), gold)
    d.line([180, 114, w - 180, 114], fill=dim, width=3)
    draw_centered(d, w, 140, "DAVID AND BONNIE BRUNNER", get_font(56, True), (244, 222, 162, 255))
    draw_centered(d, w, 214, "FARM ANIMAL HOSPITAL", get_font(66, True), (248, 232, 182, 255))
    draw_centered(d, w, 312, "BUILDING BRFM (1748)   •   415 S. GRANT STREET", get_font(34, True), gold)
    draw_centered(d, w, 384, "ENTRANCE D — CLIENT RECEPTION & LIVESTOCK ADMISSIONS   •   EST. 2022", get_font(23, False), (206, 186, 140, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Plaque_Ext_Tex.png"))


def make_transom_sign(fname, line1, line2, bg=(34, 32, 30, 255), accent=(206, 172, 96, 255)):
    w, h = 1024, 224
    img = Image.new("RGBA", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=accent, width=5)
    draw_centered(d, w, 38, line1, get_font(74, True), (248, 248, 246, 255))
    draw_centered(d, w, 138, line2, get_font(34, True), accent)
    img.save(os.path.join(OUT_DIR, fname))


def make_lobby_limestone_title():
    """Cream textured split-face stacked Indiana limestone feature wall w/ bold 'FARM ANIMAL HOSPITAL'."""
    w, h = 1536, 768
    img = Image.new("RGBA", (w, h), (226, 220, 208, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(1752)
    row_h = 48
    for r in range(h // row_h):
        y0 = r * row_h
        x = -(r % 3) * 76
        while x < w:
            bw = rng.randint(150, 290)
            v = rng.randint(-10, 10)
            col = (224 + v, 218 + v, 206 + v, 255)
            d.rectangle([x + 2, y0 + 2, x + bw - 2, y0 + row_h - 2], fill=col)
            # Subtle split-face chisel striations
            for sy in range(y0 + 6, y0 + row_h - 4, 8):
                dv = rng.randint(-6, 6)
                d.line([x + 4, sy, x + bw - 4, sy], fill=(218 + v + dv, 212 + v + dv, 200 + v + dv, 255), width=2)
            d.line([x, y0, x + bw, y0], fill=(192, 186, 174, 255), width=2)
            d.line([x, y0, x, y0 + row_h], fill=(196, 190, 178, 255), width=2)
            x += bw
    # Subtle drop-shadow + bold charcoal raised lettering centered cleanly above reception desk!
    f_main = get_font(86, True)
    bb = d.textbbox((0, 0), "FARM ANIMAL HOSPITAL", font=f_main)
    tx = (w - (bb[2] - bb[0])) / 2.0
    ty = 250
    d.text((tx + 5, ty + 6), "FARM ANIMAL HOSPITAL", font=f_main, fill=(140, 134, 124, 255))
    d.text((tx, ty), "FARM ANIMAL HOSPITAL", font=f_main, fill=(36, 38, 42, 255))
    f_sub = get_font(30, True)
    draw_centered(d, w, 376, "DAVID AND BONNIE BRUNNER PURDUE VETERINARY HOSPITAL", f_sub, (98, 92, 82, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Lobby_Title_Tex.png"))


def make_limestone_wall_tex():
    w, h = 1024, 1024
    img = Image.new("RGBA", (w, h), (224, 218, 206, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(1753)
    row_h = 64
    for r in range(h // row_h):
        y0 = r * row_h
        x = -(r % 3) * 84
        while x < w:
            bw = rng.randint(160, 300)
            v = rng.randint(-10, 10)
            d.rectangle([x + 2, y0 + 2, x + bw - 2, y0 + row_h - 2], fill=(222 + v, 216 + v, 204 + v, 255))
            d.line([x, y0, x + bw, y0], fill=(190, 184, 172, 255), width=2)
            d.line([x, y0, x, y0 + row_h], fill=(194, 188, 176, 255), width=2)
            x += bw
    img.save(os.path.join(OUT_DIR, "BRFM_Limestone_Wall_Tex.png"))


def make_barnwood_tex():
    """Authentic horizontal rustic reclaimed barnwood planks for BRFM Reception Desk."""
    w, h = 1024, 512
    img = Image.new("RGBA", (w, h), (132, 92, 54, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(1754)
    n_planks = 6
    ph = h // n_planks
    palette = [(154, 112, 68), (126, 86, 48), (144, 106, 66), (110, 76, 44), (162, 122, 78), (134, 96, 58)]
    for pi in range(n_planks):
        y0 = pi * ph
        x = 0
        while x < w:
            pw = rng.randint(260, 520)
            r0, g0, b0 = rng.choice(palette)
            dv = rng.randint(-10, 10)
            r0, g0, b0 = max(40, min(220, r0 + dv)), max(30, min(200, g0 + dv)), max(20, min(180, b0 + dv))
            d.rectangle([x, y0 + 2, x + pw - 2, y0 + ph - 2], fill=(r0, g0, b0, 255))
            # Wood grain streaks
            for gy in range(y0 + 5, y0 + ph - 4, 3):
                gv = rng.randint(-14, 14)
                d.line([x + 2, gy, x + pw - 4, gy], fill=(max(20, r0 + gv), max(15, g0 + gv), max(10, b0 + gv), 255), width=1)
            # Dark horizontal & butt plank joints
            d.line([x, y0, x + pw, y0], fill=(48, 32, 18, 255), width=3)
            d.line([x, y0, x, y0 + ph], fill=(54, 36, 20, 255), width=3)
            x += pw
    img.save(os.path.join(OUT_DIR, "BRFM_Barnwood_Tex.png"))


def make_tile_roof_tex():
    """Terracotta Spanish clay-tile roof texture matching BRFM North & East hip roofs."""
    w, h = 1024, 1024
    img = Image.new("RGBA", (w, h), (138, 62, 42, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(1755)
    cols, rows = 24, 16
    cw, rh = w // cols, h // rows
    for r in range(rows):
        y0 = r * rh
        for c in range(cols):
            x0 = c * cw
            v = rng.randint(-14, 14)
            base = (min(220, max(80, 142 + v)), min(140, max(36, 62 + v // 2)), min(110, max(24, 42 + v // 3)), 255)
            d.rectangle([x0, y0, x0 + cw, y0 + rh], fill=base)
            # Raised barrel ridge highlight on left & shadow trough on right
            d.rectangle([x0 + 4, y0, x0 + 13, y0 + rh - 4], fill=(min(240, base[0] + 20), min(160, base[1] + 12), min(130, base[2] + 8), 255))
            d.rectangle([x0 + cw - 7, y0, x0 + cw, y0 + rh], fill=(max(40, base[0] - 32), max(18, base[1] - 18), max(12, base[2] - 12), 255))
        # Course overlap shadow line
        d.rectangle([0, y0 + rh - 6, w, y0 + rh], fill=(74, 30, 18, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Tile_Roof_Tex.png"))


def make_room_plaque(fname, title1, title2, room_num):
    w, h = 640, 384
    img = Image.new("RGBA", (w, h), (64, 68, 74, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 16], fill=(198, 162, 82, 255))
    d.rectangle([0, h - 18, w, h], fill=(42, 46, 50, 255))
    d.rectangle([16, 26, w - 16, h - 26], outline=(110, 115, 122, 255), width=3)
    d.text((48, 64), title1, font=get_font(48, True), fill=(246, 246, 244, 255))
    d.text((48, 132), title2, font=get_font(48, True), fill=(246, 246, 244, 255))
    d.line([48, 224, w - 48, 224], fill=(180, 148, 76, 255), width=4)
    d.text((48, 252), room_num, font=get_font(62, True), fill=(238, 210, 136, 255))
    img.save(os.path.join(OUT_DIR, fname))


def make_directory():
    w, h = 1280, 800
    img = Image.new("RGBA", (w, h), (28, 34, 42, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 178, 104, 255)
    white = (242, 244, 246, 255)
    muted = (176, 186, 198, 255)
    d.rectangle([18, 18, w - 18, h - 18], outline=gold, width=6)
    d.rectangle([24, 24, w - 24, 152], fill=(42, 54, 68, 255))
    draw_centered(d, w, 40, "DAVID AND BONNIE BRUNNER FARM ANIMAL HOSPITAL", get_font(36, True), gold)
    draw_centered(d, w, 92, "BUILDING BRFM (1748)   •   415 S. GRANT STREET   •   FACILITY DIRECTORY", get_font(24, False), white)
    rows = [
        ("1H01 / 190", "Client Reception, Admissions & Waiting Lounge", "North Wing (Entrance D)"),
        ("107 / 109", "Client Consultation Room & Clinician Offices", "North Wing"),
        ("1H11 / 128", "Drive-Through Livestock Unloading & Chute Alley", "West Wing"),
        ("130A / 130B", "Biosecurity Separation & Isolation Cattle Stalls", "Northwest Zone"),
        ("187 / 1210-20", "Small Farm Animal Treatment & Sheep/Goat/Swine Pens", "North-Central Zone"),
        ("142", "Central Cattle Treatment Arena & Hydraulic Tilt-Table", "Center High-Bay"),
        ("120 / 124", "Anesthesia, Large-Animal Surgery & Recovery Complex", "East-Central High-Bay"),
        ("141-149", "Calf & Medium Ruminant Hospital Holding Stalls", "South-Central Zone"),
        ("158-168 / 1H07", "Cattle Hospital Stalls & Barn Alley (Overhead Hoist)", "South Wing"),
    ]
    y = 186
    f_code = get_font(26, True)
    f_name = get_font(25, False)
    f_loc = get_font(22, False)
    for i, (code, name, loc) in enumerate(rows):
        if i % 2 == 0:
            d.rectangle([42, y - 6, w - 42, y + 52], fill=(36, 44, 54, 255))
        d.text((60, y + 8), code, font=f_code, fill=gold)
        d.text((280, y + 8), name, font=f_name, fill=white)
        bb = d.textbbox((0, 0), loc, font=f_loc)
        d.text((w - 60 - (bb[2] - bb[0]), y + 10), loc, font=f_loc, fill=muted)
        y += 64
    img.save(os.path.join(OUT_DIR, "BRFM_Directory_Tex.png"))


def make_biosecurity_sign():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (246, 246, 242, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, w - 16, h - 16], outline=(24, 26, 30, 255), width=8)
    d.rectangle([24, 24, w - 24, 154], fill=(224, 164, 24, 255))
    draw_centered(d, w, 46, "CAUTION  •  LIVESTOCK BIOSECURITY", get_font(46, True), (20, 20, 22, 255))
    draw_centered(d, w, 108, "PURDUE VETERINARY HOSPITAL — FARM ANIMAL ISOLATION & CLINICAL PROTOCOLS", get_font(20, True), (32, 30, 26, 255))
    items = [
        "1. STEP THROUGH DISINFECTANT FOOTBATH BEFORE ENTERING WARDS",
        "2. DEDICATED COVERALLS, BOOTS & GLOVES REQUIRED IN ROOMS 130A–130B",
        "3. WASH & SANITIZE HANDS BETWEEN CATTLE, RUMINANT & SWINE PATIENTS",
        "4. KEEP DRIVE-THROUGH UNLOADING LANE (1H11) CLEAR AT ALL TIMES",
        "5. REPORT ALL EXOTIC OR REPORTABLE DISEASES TO ATTENDING DVM",
    ]
    y = 200
    f = get_font(25, True)
    for line in items:
        d.text((54, y), line, font=f, fill=(30, 34, 40, 255))
        y += 66
    d.rectangle([24, h - 90, w - 24, h - 24], fill=(28, 38, 52, 255))
    draw_centered(d, w, h - 70, "24/7 LARGE-ANIMAL EMERGENCY LINE: (765) 494-8548", get_font(26, True), (236, 204, 118, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Biosecurity_Sign_Tex.png"))


def make_radiology_tv():
    """Large wall-mounted surgical radiology & telemetry display for Surgery Suite 120."""
    w, h = 1280, 720
    img = Image.new("RGBA", (w, h), (10, 14, 20, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=(48, 66, 86, 255), width=4)
    d.rectangle([16, 16, w - 16, 78], fill=(20, 32, 46, 255))
    d.text((34, 32), "PVM LARGE-ANIMAL PACS  •  SURGERY SUITE 120", font=get_font(28, True), fill=(188, 224, 250, 255))
    d.text((880, 34), "PATIENT: BOVINE #4821  |  580 KG", font=get_font(24, True), fill=(116, 232, 164, 255))
    # Left panel: Bovine metacarpal/limb orthopedic digital radiograph
    d.rectangle([28, 96, 620, 690], fill=(16, 20, 26, 255), outline=(64, 82, 100, 255), width=3)
    cx = 324
    # Stylized crisp bone silhouette (radius/carpus/cannon bone + surgical plate/screws)
    d.polygon([(cx - 42, 130), (cx + 42, 130), (cx + 54, 290), (cx - 54, 290)], fill=(190, 204, 216, 255))
    d.ellipse([cx - 64, 280, cx + 64, 370], fill=(214, 226, 236, 255))
    d.polygon([(cx - 38, 360), (cx + 38, 360), (cx + 30, 620), (cx - 30, 620)], fill=(198, 210, 222, 255))
    # Orthopedic titanium fixation plate + 6 bright screws
    d.rectangle([cx + 32, 340, cx + 52, 560], fill=(246, 250, 255, 255))
    for sy in range(362, 550, 34):
        d.line([cx - 28, sy, cx + 52, sy], fill=(242, 248, 255, 255), width=6)
    d.text((46, 110), "DP / LATERAL ORTHOPEDIC FIXATION", font=get_font(22, True), fill=(154, 208, 240, 255))
    # Right panel: Multi-channel live anesthesia & ECG traces
    d.rectangle([646, 96, 1252, 690], fill=(12, 18, 24, 255), outline=(64, 82, 100, 255), width=3)
    channels = [
        ("ECG II", "62", "BPM", (72, 240, 118, 255), 180),
        ("SpO2", "98", "%", (84, 204, 250, 255), 320),
        ("ETCO2", "38", "mmHg", (246, 214, 72, 255), 460),
        ("IBP", "118/76", "mmHg", (246, 104, 96, 255), 600),
    ]
    for label, val, unit, col, yc in channels:
        d.text((670, yc - 56), label, font=get_font(24, True), fill=col)
        d.text((1040, yc - 52), val, font=get_font(52, True), fill=col)
        d.text((1175, yc - 18), unit, font=get_font(20, False), fill=(180, 190, 200, 255))
        pts = []
        for x in range(670, 1015, 4):
            t = (x - 670) / 34.0
            frac = t - math.floor(t)
            if label == "ECG II":
                dy = -38 if 0.44 < frac < 0.50 else (16 if 0.50 <= frac < 0.55 else -6 * math.sin(frac * math.pi * 2))
            elif label == "ETCO2":
                dy = -22 if 0.20 < frac < 0.72 else 14
            else:
                dy = -18 * math.sin(frac * math.pi * 2) - 6 * math.sin(frac * math.pi * 4)
            pts.append((x, yc + dy))
        d.line(pts, fill=col, width=4)
    img.save(os.path.join(OUT_DIR, "BRFM_Radiology_TV_Tex.png"))


def make_ecg_monitor():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (12, 16, 22, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, w - 12, h - 12], outline=(56, 76, 96, 255), width=4)
    d.rectangle([18, 18, w - 18, 86], fill=(22, 36, 52, 255))
    d.text((36, 36), "BRFM LARGE-ANIMAL ANESTHESIA MONITOR", font=get_font(28, True), fill=(214, 232, 248, 255))
    d.text((770, 38), "ISO 1.8%  O2 6L", font=get_font(24, True), fill=(116, 240, 164, 255))
    waves = [("HR", "58", (72, 240, 118, 255), 180), ("SpO2", "99%", (86, 204, 250, 255), 340), ("ETCO2", "40", (246, 212, 68, 255), 500)]
    for lbl, val, col, yc in waves:
        d.text((38, yc - 54), lbl, font=get_font(28, True), fill=col)
        d.text((760, yc - 44), val, font=get_font(66, True), fill=col)
        pts = [(x, yc - 24 * math.sin((x - 160) / 22.0) * (1.5 if ((x - 160) % 130) < 18 else 0.35)) for x in range(160, 720, 4)]
        d.line(pts, fill=col, width=4)
    img.save(os.path.join(OUT_DIR, "BRFM_ECG_Monitor_Tex.png"))


def make_reception_screen():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (22, 30, 40, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 74], fill=(42, 68, 96, 255))
    d.text((28, 22), "PURDUE VET HOSPITAL  •  FARM ANIMAL ADMISSIONS & STALL CENSUS", font=get_font(24, True), fill=(246, 246, 246, 255))
    cards = [("STALLS OCCUPIED", "11 / 14", (72, 186, 232, 255)), ("SURGERY 120", "IN PROGRESS", (102, 226, 134, 255)), ("ISOLATION 130", "1 ACTIVE", (242, 192, 68, 255))]
    for i, (t, v, col) in enumerate(cards):
        x0 = 28 + i * 326
        d.rectangle([x0, 98, x0 + 306, 238], fill=(32, 42, 56, 255), outline=col, width=3)
        d.text((x0 + 20, 114), t, font=get_font(20, True), fill=(196, 208, 222, 255))
        d.text((x0 + 20, 156), v, font=get_font(40, True), fill=col)
    rows = [
        "08:00  •  Bovine #4821 (Holstein) — Stall 162 -> Surgery Suite 120 (Orthopedic)",
        "09:30  •  Caprine #3109 (Boer Goat) — Pen 1212 -> Treatment Room 187 (Exam)",
        "11:00  •  Bovine #4834 (Angus Bull) — Drive-Through 1H11 -> Tilt-Table 142",
        "13:15  •  Porcine #2104 (Yorkshire) — Pen 1216 -> Radiology & Ultrasound",
        "14:45  •  Bovine #4840 (Jersey Cow) — Isolation Stall 130A (Biosecurity)",
    ]
    y = 278
    for r in rows:
        d.rectangle([28, y, w - 28, y + 54], fill=(30, 38, 50, 255))
        d.text((48, y + 14), r, font=get_font(22, False), fill=(228, 234, 240, 255))
        y += 66
    img.save(os.path.join(OUT_DIR, "BRFM_Reception_Screen_Tex.png"))


def make_whiteboard():
    w, h = 1280, 720
    img = Image.new("RGBA", (w, h), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, w - 16, h - 16], outline=(168, 176, 184, 255), width=6)
    d.rectangle([22, 22, w - 22, 112], fill=(38, 58, 82, 255))
    draw_centered(d, w, 44, "BRUNNER FARM ANIMAL HOSPITAL  •  DAILY CLINICAL ROUNDS", get_font(34, True), (246, 232, 186, 255))
    cols = [(38, "STALL"), (136, "SPECIES / ID"), (490, "PROCEDURE / ZONE"), (990, "ATTENDING DVM")]
    for x, t in cols:
        d.text((x, 134), t, font=get_font(24, True), fill=(36, 56, 80, 255))
    d.line([36, 174, w - 36, 174], fill=(56, 76, 98, 255), width=4)
    entries = [
        ("162", "Bovine — Holstein #4821", "Orthopedic Plate Fixation (Surg 120)", "Dr. R. Baird"),
        ("166", "Bovine — Angus #4834", "Hoof Trim & Tilt-Table (Arena 142)", "Dr. M. Hilton"),
        ("130A", "Bovine — Jersey #4840", "Isolation Culture & IV (130A)", "Dr. K. Smith"),
        ("1212", "Caprine — Boer #3109", "Small Ruminant Exam (Room 187)", "Dr. A. Jones"),
        ("1216", "Porcine — York #2104", "Herd Health Workup (Room 187)", "Dr. L. Patel"),
        ("145", "Ovine — Suffolk #1908", "Post-Op Monitoring (Stall 145)", "Dr. R. Baird"),
    ]
    y = 200
    for st, sp, pr, dr in entries:
        d.text((38, y), st, font=get_font(23, True), fill=(168, 42, 34, 255))
        d.text((136, y), sp, font=get_font(22, False), fill=(26, 32, 38, 255))
        d.text((490, y), pr, font=get_font(22, False), fill=(32, 58, 92, 255))
        d.text((990, y), dr, font=get_font(22, True), fill=(36, 108, 62, 255))
        d.line([36, y + 54, w - 36, y + 54], fill=(214, 220, 226, 255), width=2)
        y += 80
    img.save(os.path.join(OUT_DIR, "BRFM_Whiteboard_Tex.png"))


def make_poster():
    w, h = 768, 1024
    img = Image.new("RGBA", (w, h), (242, 238, 230, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, w - 20, h - 20], outline=(48, 62, 80, 255), width=8)
    d.rectangle([28, 28, w - 28, 186], fill=(34, 52, 74, 255))
    draw_centered(d, w, 52, "PURDUE VETERINARY MEDICINE", get_font(34, True), (222, 188, 104, 255))
    draw_centered(d, w, 112, "BOVINE & LARGE-ANIMAL CARE", get_font(28, True), (246, 246, 244, 255))
    # Clean geometric architectural illustration of Brunner Complex + livestock emblem
    d.rectangle([68, 236, w - 68, 640], fill=(218, 226, 234, 255), outline=(56, 74, 94, 255), width=4)
    # Stylized terracotta hip roof & brick elevation silhouette
    d.polygon([(130, 440), (384, 320), (638, 440)], fill=(154, 66, 44, 255), outline=(64, 30, 20, 255))
    d.rectangle([148, 440, 620, 588], fill=(142, 62, 42, 255))
    d.rectangle([148, 440, 620, 468], fill=(224, 214, 194, 255))
    d.rectangle([148, 514, 620, 528], fill=(224, 214, 194, 255))
    for wx in range(180, 580, 58):
        d.rectangle([wx, 474, wx + 28, 558], fill=(42, 54, 66, 255))
    d.rectangle([68, 588, w - 68, 640], fill=(74, 112, 68, 255))
    draw_centered(d, w, 686, "ADVANCING LIVESTOCK HEALTH", get_font(34, True), (36, 52, 72, 255))
    draw_centered(d, w, 748, "Bovine • Small Ruminant • Swine • Camelid", get_font(26, False), (76, 82, 90, 255))
    draw_centered(d, w, 820, "David & Bonnie Brunner Hospital Complex", get_font(26, True), (142, 62, 42, 255))
    draw_centered(d, w, 874, "415 S. Grant St. • West Lafayette, Indiana", get_font(22, False), (78, 84, 92, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_VetMed_Poster_Tex.png"))


def make_exit_sign():
    w, h = 512, 192
    img = Image.new("RGBA", (w, h), (186, 18, 20, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, w - 10, h - 10], outline=(252, 252, 252, 255), width=6)
    draw_centered(d, w, 38, "<  EXIT  >", get_font(86, True), (255, 255, 255, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Exit_Sign_Tex.png"))


def make_safety_hoist_sign():
    w, h = 640, 384
    img = Image.new("RGBA", (w, h), (236, 178, 24, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, w - 14, h - 14], outline=(20, 20, 22, 255), width=10)
    d.rectangle([24, 24, w - 24, 120], fill=(20, 20, 22, 255))
    draw_centered(d, w, 40, "CAUTION", get_font(58, True), (236, 178, 24, 255))
    draw_centered(d, w, 152, "HYDRAULIC SQUEEZE CHUTE", get_font(34, True), (20, 20, 22, 255))
    draw_centered(d, w, 206, "& OVERHEAD HOIST ZONE", get_font(34, True), (20, 20, 22, 255))
    draw_centered(d, w, 282, "KEEP CLEAR WHEN IN OPERATION", get_font(26, True), (156, 24, 20, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Safety_Hoist_Tex.png"))


def make_office_rug():
    w, h = 1024, 1024
    img = Image.new("RGBA", (w, h), (58, 72, 88, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, w - 28, h - 28], outline=(204, 174, 108, 255), width=18)
    d.rectangle([62, 62, w - 62, h - 62], outline=(232, 228, 218, 255), width=6)
    for r in range(8):
        for c in range(8):
            cx = 136 + c * 107
            cy = 136 + r * 107
            d.polygon([(cx, cy - 22), (cx + 22, cy), (cx, cy + 22), (cx - 22, cy)], outline=(124, 140, 158, 255))
            if (r + c) % 2 == 0:
                d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=(204, 174, 108, 255))
    img.save(os.path.join(OUT_DIR, "BRFM_Office_Rug_Tex.png"))


if __name__ == "__main__":
    make_plaque_ext()
    make_transom_sign("BRFM_EntranceD_Tex.png", "ENTRANCE D", "CLIENT RECEPTION & ADMISSIONS")
    make_transom_sign("BRFM_ExitBay_Tex.png", "EXIT", "DRIVE-THROUGH LIVESTOCK UNLOADING")
    make_lobby_limestone_title()
    make_limestone_wall_tex()
    make_barnwood_tex()
    make_tile_roof_tex()
    make_room_plaque("BRFM_Room187_Plaque_Tex.png", "FARM ANIMAL", "TREATMENT", "187")
    make_room_plaque("BRFM_Suite_Plaque_Tex.png", "CLINICAL", "ANIMAL CARE", "BRFM")
    make_directory()
    make_biosecurity_sign()
    make_radiology_tv()
    make_ecg_monitor()
    make_reception_screen()
    make_whiteboard()
    make_poster()
    make_exit_sign()
    make_safety_hoist_sign()
    make_office_rug()
    print("Generated 19 crisp BRFM RGBA textures in", OUT_DIR)
