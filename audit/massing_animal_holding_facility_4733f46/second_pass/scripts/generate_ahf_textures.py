import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "audit/massing_animal_holding_facility_4733f46/second_pass/textures"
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
    tw = bb[2] - bb[0]
    draw.text(((w - tw) / 2.0, y), text, font=font, fill=fill)


def draw_right(draw, x_right, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((x_right - tw, y), text, font=font, fill=fill)


def make_plaque_ext():
    w, h = 1280, 512
    img = Image.new("RGBA", (w, h), (38, 30, 24, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(101)
    for _ in range(4000):
        x, y = rng.randrange(w), rng.randrange(h)
        c = rng.randint(28, 52)
        d.point((x, y), fill=(c + 6, c, max(0, c - 6), 255))
    gold = (212, 178, 108, 255)
    gold_dim = (170, 140, 82, 255)
    d.rectangle([20, 20, w - 20, h - 20], outline=gold, width=8)
    d.rectangle([38, 38, w - 38, h - 38], outline=gold_dim, width=3)
    for rx, ry in [(58, 58), (w - 58, 58), (58, h - 58), (w - 58, h - 58)]:
        d.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], fill=gold)
    draw_centered(d, w, 72, "PURDUE UNIVERSITY", get_font(44, True), gold)
    d.line([240, 134, w - 240, 134], fill=gold_dim, width=3)
    draw_centered(d, w, 165, "ANIMAL HOLDING FACILITY", get_font(68, True), (242, 218, 156, 255))
    draw_centered(d, w, 260, "BUILDING AHF  •  410 S. UNIVERSITY ST.", get_font(38, True), gold)
    draw_centered(d, w, 336, "OFFICE OF RESEARCH (EVPR)  &  COLLEGE OF VETERINARY MEDICINE (VCS)", get_font(26, False), (205, 185, 138, 255))
    draw_centered(d, w, 396, "WEST LAFAYETTE, INDIANA   •   ESTABLISHED 1990–2001", get_font(22, False), gold_dim)
    img.save(os.path.join(OUT_DIR, "AHF_Plaque_Ext_Tex.png"))


def make_directory():
    w, h = 1280, 800
    img = Image.new("RGBA", (w, h), (30, 34, 40, 255))
    d = ImageDraw.Draw(img)
    gold = (214, 180, 104, 255)
    white = (238, 240, 244, 255)
    muted = (172, 180, 190, 255)
    d.rectangle([18, 18, w - 18, h - 18], outline=gold, width=6)
    d.rectangle([18, 18, w - 18, 148], fill=(20, 24, 30, 255))
    d.line([18, 148, w - 18, 148], fill=gold, width=4)
    draw_centered(d, w, 36, "ANIMAL HOLDING FACILITY  •  BUILDING DIRECTORY", get_font(40, True), gold)
    draw_centered(d, w, 94, "410 S. UNIVERSITY ST.   |   EVPR LABORATORY ANIMAL PROGRAM & VCS", get_font(23, False), white)
    rows = [
        ("AHF 1010", "CANINE KENNEL SUITE A (NORTH-WEST)", "NORTH WING"),
        ("AHF 1020", "CANINE KENNEL SUITE B (NORTH-EAST)", "NORTH WING"),
        ("AHF 1030", "VETERINARY CLINICAL EXAM & PROCEDURE SUITE", "EAST WING"),
        ("AHF 1040", "BIOSECURITY LOCKER ROOMS 1, 2 & 3 (SHELTER)", "WEST CORRIDOR"),
        ("AHF 1050", "LARGE-ANIMAL & SMALL-RUMINANT HOLDING", "SOUTH WING"),
        ("AHF 1060", "HIGH-BAY CAGE WASH & AUTOCLAVE SUITE", "SOUTH-WEST"),
        ("AHF 1070", "RECEIVING DOCK & FEED / BEDDING WAREHOUSE", "WEST COURTYARD"),
        ("AHF 1080", "CENTRAL HVAC & BIBO HEPA AIR-HANDLING PLANT", "SOUTH-WEST"),
        ("AHF 1090", "BUILDING DEPUTY & VETERINARY STAFF OFFICES", "WEST ENTRY"),
    ]
    f_code = get_font(27, True)
    f_name = get_font(25, False)
    f_wing = get_font(21, True)
    y = 182
    for i, (code, name, wing) in enumerate(rows):
        if i % 2 == 0:
            d.rectangle([38, y - 8, w - 38, y + 48], fill=(38, 43, 52, 255))
        d.text((64, y + 4), code, font=f_code, fill=gold)
        d.text((236, y + 6), name, font=f_name, fill=white)
        draw_right(d, w - 64, y + 8, wing, f_wing, muted)
        y += 64
    img.save(os.path.join(OUT_DIR, "AHF_Directory_Tex.png"))


def make_shelter_sign():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (242, 245, 248, 255))
    d = ImageDraw.Draw(img)
    navy = (22, 54, 96, 255)
    gold = (206, 168, 78, 255)
    d.rectangle([16, 16, w - 16, h - 16], outline=navy, width=10)
    d.rectangle([16, 16, w - 16, 170], fill=navy)
    draw_centered(d, w, 38, "SEVERE WEATHER SHELTER-IN-PLACE", get_font(44, True), (255, 255, 255, 255))
    draw_centered(d, w, 104, "PURDUE OFFICE OF EMERGENCY PREPAREDNESS", get_font(26, True), gold)
    draw_centered(d, w, 212, "DESIGNATED SAFE AREA", get_font(34, True), navy)
    draw_centered(d, w, 278, "AHF LOCKER ROOMS 2 & 3", get_font(62, True), (18, 24, 32, 255))
    d.line([140, 370, w - 140, 370], fill=gold, width=5)
    draw_centered(d, w, 398, "410 S. UNIVERSITY ST.  •  INTERIOR MASONRY CORE", get_font(28, True), (48, 56, 68, 255))
    draw_centered(d, w, 456, "Stay away from glass & exterior doors during Tornado Warnings.", get_font(25, False), (58, 64, 72, 255))
    draw_centered(d, w, 502, "Primary EAA (Fire): Gravel Lot between Lynn Hall & AHF.", get_font(25, False), (58, 64, 72, 255))
    draw_centered(d, w, 560, "EMERGENCY: DIAL 911  |  PUPD NON-EMERGENCY: 765-494-8221", get_font(24, True), (172, 32, 32, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Shelter_Sign_Tex.png"))


def make_biosecurity_sign():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (244, 244, 240, 255))
    d = ImageDraw.Draw(img)
    amber = (224, 164, 22, 255)
    black = (24, 24, 26, 255)
    d.rectangle([14, 14, w - 14, h - 14], outline=black, width=10)
    d.rectangle([24, 24, w - 24, 186], fill=amber)
    d.line([24, 186, w - 24, 186], fill=black, width=8)
    draw_centered(d, w, 46, "CAUTION  •  BIOSECURITY ZONE", get_font(54, True), black)
    draw_centered(d, w, 124, "ANIMAL HOLDING FACILITY (AHF) — RESTRICTED ACCESS", get_font(26, True), black)
    draw_centered(d, w, 226, "AUTHORIZED EVPR / LAP & VCS PERSONNEL ONLY", get_font(34, True), black)
    items = [
        "•  Purdue ID Keycard & Visitor Log Required at West Entry",
        "•  Don Dedicated Scrubs, Shoe Covers & Gloves in Locker Rooms",
        "•  Maintain Corridor Pressure — Keep Suite Doors Closed",
        "•  Wash Hands Before Entering & Exiting Animal Holding Suites",
    ]
    f_it = get_font(27, False)
    y = 305
    for it in items:
        d.text((78, y), it, font=f_it, fill=(36, 38, 42, 255))
        y += 66
    d.rectangle([24, h - 68, w - 24, h - 24], fill=black)
    draw_centered(d, w, h - 58, "PURDUE UNIVERSITY LABORATORY ANIMAL PROGRAM (LAP)", get_font(22, True), amber)
    img.save(os.path.join(OUT_DIR, "AHF_Biosecurity_Sign_Tex.png"))


def make_ecg_monitor():
    w, h = 1024, 768
    img = Image.new("RGBA", (w, h), (12, 18, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 58], fill=(22, 34, 52, 255))
    d.text((24, 16), "VETERINARY VITAL SIGNS  •  AHF-VCS EXAM 1", font=get_font(21, True), fill=(210, 224, 240, 255))
    draw_right(d, w - 24, 17, "CANINE  |  SINUS NORMAL", get_font(19, True), (86, 232, 132, 255))
    for gx in range(32, w - 260, 48):
        d.line([gx, 72, gx, h - 24], fill=(20, 32, 46, 255), width=1)
    for gy in range(72, h - 24, 48):
        d.line([32, gy, w - 260, gy], fill=(20, 32, 46, 255), width=1)
    pts_ecg = []
    for x in range(36, w - 268, 3):
        t = ((x - 36) % 140) / 140.0
        dy = 0.0
        if 0.14 < t < 0.22:
            dy = -14.0 * math.sin((t - 0.14) / 0.08 * math.pi)
        elif 0.30 < t < 0.34:
            dy = 18.0
        elif 0.34 <= t < 0.38:
            dy = -96.0
        elif 0.38 <= t < 0.42:
            dy = 26.0
        elif 0.54 < t < 0.68:
            dy = -24.0 * math.sin((t - 0.54) / 0.14 * math.pi)
        pts_ecg.append((x, 210 + dy))
    d.line(pts_ecg, fill=(64, 244, 118, 255), width=4)
    pts_spo2 = []
    for x in range(36, w - 268, 4):
        t = ((x - 36) % 140) / 140.0
        dy = -44.0 * math.exp(-((t - 0.28) / 0.14) ** 2) - 18.0 * math.exp(-((t - 0.55) / 0.16) ** 2)
        pts_spo2.append((x, 425 + dy))
    d.line(pts_spo2, fill=(58, 214, 248, 255), width=4)
    pts_co2 = []
    for x in range(36, w - 268, 4):
        t = ((x - 36) % 190) / 190.0
        dy = -56.0 if 0.18 < t < 0.62 else 0.0
        pts_co2.append((x, 625 + dy))
    d.line(pts_co2, fill=(246, 214, 72, 255), width=4)
    d.line([w - 248, 64, w - 248, h - 16], fill=(42, 62, 86, 255), width=3)
    metrics = [
        ("HR  bpm", "84", (64, 244, 118, 255), 92),
        ("SpO2  %", "99", (58, 214, 248, 255), 255),
        ("NIBP mmHg", "122/78", (242, 128, 128, 255), 418),
        ("ETCO2 / T", "36 | 38.6°C", (246, 214, 72, 255), 580),
    ]
    for lbl, val, col, yy in metrics:
        d.text((w - 230, yy), lbl, font=get_font(22, True), fill=(176, 190, 208, 255))
        d.text((w - 230, yy + 32), val, font=get_font(52 if len(val) < 5 else 28, True), fill=col)
    img.save(os.path.join(OUT_DIR, "AHF_ECG_Monitor_Tex.png"))


def make_xray_lightbox():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (222, 234, 244, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 34], fill=(48, 56, 66, 255))
    d.text((24, 6), "VCS RADIOGRAPH VIEWER  •  LATERAL & VD THORAX", font=get_font(18, True), fill=(215, 224, 235, 255))
    for px0 in (36, 532):
        pw, ph = 456, 540
        d.rectangle([px0, 56, px0 + pw, 56 + ph], fill=(18, 24, 30, 255), outline=(90, 102, 116, 255), width=3)
        cx, cy = px0 + pw // 2, 56 + ph // 2
        d.ellipse([cx - 155, cy - 120, cx + 155, cy + 125], fill=(42, 52, 62, 255))
        if px0 < 300:
            d.line([cx - 165, cy - 88, cx + 165, cy - 68], fill=(192, 206, 216, 255), width=16)
            for ri in range(9):
                rx = cx - 125 + ri * 30
                d.arc([rx - 22, cy - 84, rx + 26, cy + 105], 280, 95, fill=(148, 164, 178, 255), width=6)
            d.ellipse([cx - 58, cy - 8, cx + 44, cy + 92], fill=(122, 136, 148, 255))
        else:
            d.line([cx, cy - 175, cx, cy + 175], fill=(198, 210, 220, 255), width=16)
            for ri in range(8):
                ry = cy - 135 + ri * 34
                d.arc([cx - 135, ry - 18, cx + 135, ry + 34], 185, 355, fill=(148, 164, 178, 255), width=6)
            d.ellipse([cx - 54, cy - 45, cx + 48, cy + 75], fill=(116, 130, 144, 255))
        d.text((px0 + 18, 72), "L  •  CANINE THORAX" if px0 < 300 else "VD •  CANINE THORAX", font=get_font(18, True), fill=(190, 210, 225, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Xray_LightBox_Tex.png"))


def make_whiteboard():
    w, h = 1536, 800
    img = Image.new("RGBA", (w, h), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    navy = (28, 52, 88, 255)
    d.rectangle([0, 0, w, 92], fill=(228, 235, 242, 255))
    d.line([0, 92, w, 92], fill=navy, width=4)
    d.text((40, 24), "AHF DAILY HUSBANDRY, CLINICAL & SANITIZATION SCHEDULE", font=get_font(36, True), fill=navy)
    cols = [40, 410, 810, 1210, w - 40]
    headers = ["SUITE / ZONE", "08:00 AM ROUNDS", "01:00 PM CLINICAL", "ENV / STATUS"]
    for i, hdr in enumerate(headers):
        d.text((cols[i] + 6, 114), hdr, font=get_font(23, True), fill=(154, 42, 42, 255))
    d.line([40, 152, w - 40, 152], fill=(120, 132, 146, 255), width=3)
    rows = [
        ("Kennel Suite A (1010)", "Feed, Washdown & Run Check", "Exercise Paddock Rotation", "21.2°C | 46% RH  OK"),
        ("Kennel Suite B (1020)", "Feed, Washdown & Weight Log", "VCS Physical Exam Cohort 2", "21.0°C | 45% RH  OK"),
        ("Vet Exam Suite (1030)", "Anesthesia Machine QC Test", "13:30 Dental & Radiograph", "POS +0.04 inWC  OK"),
        ("Large-Animal (1050)", "Forage, Bedding & Pen Flush", "Hoof & Vital Signs Check", "20.4°C | 48% RH  OK"),
        ("Cage-Wash / Autoclave", "Tunnel Wash 82°C Rinse Cycle", "Spore Strip Verification Pass", "AUTOCLAVE READY"),
        ("Receiving / Feed (1070)", "09:00 Lab Diet Pallet Delivery", "Lot Inventory & QC Sign-off", "DOCK CLEAR"),
    ]
    f_b = get_font(22, True)
    f_r = get_font(21, False)
    y = 180
    for idx, (suite, am, pm, st) in enumerate(rows):
        if idx % 2 == 1:
            d.rectangle([40, y - 14, w - 40, y + 52], fill=(236, 240, 245, 255))
        d.text((cols[0] + 6, y), suite, font=f_b, fill=(30, 42, 58, 255))
        d.text((cols[1] + 6, y), am, font=f_r, fill=(44, 54, 68, 255))
        d.text((cols[2] + 6, y), pm, font=f_r, fill=(32, 74, 118, 255))
        d.text((cols[3] + 6, y), st, font=f_b, fill=(28, 118, 62, 255))
        y += 88
        d.line([40, y - 20, w - 40, y - 20], fill=(210, 216, 224, 255), width=2)
    d.text((44, h - 56), "BUILDING DEPUTY: AHF 1090   •   ON-CALL LAP VETERINARIAN: EXT. 4-9163", font=get_font(23, True), fill=(72, 80, 92, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Whiteboard_Tex.png"))


def make_poster_vetmed():
    w, h = 1024, 1280
    img = Image.new("RGBA", (w, h), (26, 28, 32, 255))
    d = ImageDraw.Draw(img)
    gold = (206, 172, 96, 255)
    cream = (240, 236, 224, 255)
    d.rectangle([28, 28, w - 28, h - 28], outline=gold, width=8)
    d.rectangle([48, 48, w - 48, h - 48], outline=(112, 94, 56, 255), width=3)
    draw_centered(d, w, 108, "PURDUE UNIVERSITY", get_font(48, True), gold)
    draw_centered(d, w, 178, "COLLEGE OF VETERINARY MEDICINE", get_font(34, True), cream)
    cx, cy = w // 2, 560
    d.polygon([(cx, cy - 230), (cx + 210, cy - 135), (cx + 175, cy + 125), (cx, cy + 235), (cx - 175, cy + 125), (cx - 210, cy - 135)],
              fill=(40, 44, 52, 255), outline=gold, width=8)
    d.polygon([(cx, cy - 155), (cx + 135, cy - 60), (cx - 135, cy - 60)], fill=gold)
    for px in range(cx - 105, cx + 106, 42):
        d.rectangle([px - 10, cy - 52, px + 10, cy + 88], fill=cream)
    d.rectangle([cx - 132, cy + 88, cx + 132, cy + 114], fill=gold)
    draw_centered(d, w, 862, "VETERINARY CLINICAL SCIENCES", get_font(40, True), cream)
    draw_centered(d, w, 926, "& LABORATORY ANIMAL PROGRAM", get_font(36, True), gold)
    d.line([180, 1005, w - 180, 1005], fill=gold, width=4)
    draw_centered(d, w, 1042, "ADVANCING ANIMAL HEALTH &", get_font(30, False), (205, 208, 214, 255))
    draw_centered(d, w, 1088, "BIOMEDICAL DISCOVERY SINCE 1959", get_font(30, False), (205, 208, 214, 255))
    draw_centered(d, w, 1172, "LYNN HALL  •  ANIMAL HOLDING FACILITY (AHF)", get_font(24, True), gold)
    img.save(os.path.join(OUT_DIR, "AHF_Poster_VetMed_Tex.png"))


def make_exit_sign():
    w, h = 768, 320
    img = Image.new("RGBA", (w, h), (248, 248, 248, 255))
    d = ImageDraw.Draw(img)
    red = (212, 26, 26, 255)
    d.rectangle([14, 14, w - 14, h - 14], outline=(40, 40, 44, 255), width=12)
    draw_centered(d, w, 58, "EXIT", get_font(180, True), red)
    d.polygon([(66, 160), (124, 112), (124, 208)], fill=red)
    d.polygon([(w - 66, 160), (w - 124, 112), (w - 124, 208)], fill=red)
    img.save(os.path.join(OUT_DIR, "AHF_Exit_Sign_Tex.png"))


def make_office_rug():
    w, h = 1024, 1024
    img = Image.new("RGBA", (w, h), (54, 60, 68, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(42)
    for y in range(0, h, 4):
        c = 52 + (y // 4 % 2) * 5 + rng.randint(-2, 2)
        d.line([0, y, w, y], fill=(c, c + 5, c + 12, 255), width=2)
    gold = (196, 164, 96, 255)
    cream = (214, 210, 198, 255)
    d.rectangle([32, 32, w - 32, h - 32], outline=gold, width=18)
    d.rectangle([68, 68, w - 68, h - 68], outline=cream, width=5)
    # Strictly symmetric 7x7 diamond grid centered at (512, 512)
    step = 112
    for ix in range(-3, 4):
        for iy in range(-3, 4):
            gx = 512 + ix * step
            gy = 512 + iy * step
            d.polygon([(gx, gy - 28), (gx + 28, gy), (gx, gy + 28), (gx - 28, gy)], outline=(96, 106, 120, 255), width=3)
            if (ix + iy) % 2 == 0:
                d.polygon([(gx, gy - 11), (gx + 11, gy), (gx, gy + 11), (gx - 11, gy)], fill=gold)
    img.save(os.path.join(OUT_DIR, "AHF_Rug_Office_Tex.png"))


def make_suite_plaque():
    w, h = 640, 384
    img = Image.new("RGBA", (w, h), (30, 35, 42, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 178, 104, 255)
    white = (238, 240, 244, 255)
    d.rectangle([14, 14, w - 14, h - 14], outline=gold, width=6)
    d.rectangle([14, 14, w - 14, 112], fill=(20, 24, 30, 255))
    d.line([14, 112, w - 14, 112], fill=gold, width=4)
    draw_centered(d, w, 34, "PURDUE AHF  •  HOLDING SUITE", get_font(32, True), gold)
    draw_centered(d, w, 152, "BIOSECURITY ACCESS", get_font(42, True), white)
    draw_centered(d, w, 224, "EVPR LAP  &  VCS CLINICAL", get_font(28, True), gold)
    draw_centered(d, w, 294, "KEEP DOOR CLOSED • VERIFY ΔP", get_font(22, False), (186, 194, 206, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Suite_Plaque_Tex.png"))


def make_hepa_gauge():
    w, h = 1024, 512
    img = Image.new("RGBA", (w, h), (22, 28, 36, 255))
    d = ImageDraw.Draw(img)
    amber = (232, 176, 48, 255)
    green = (72, 232, 126, 255)
    cyan = (88, 206, 244, 255)
    d.rectangle([12, 12, w - 12, h - 12], outline=(96, 112, 128, 255), width=6)
    d.rectangle([18, 18, w - 18, 94], fill=(34, 44, 58, 255))
    draw_centered(d, w, 34, "AHF BIBO HEPA CONTAINMENT & HVAC TELEMETRY", get_font(30, True), amber)
    panels = [
        ("SUPPLY AHU-1", "18,400 CFM", "21.1°C  46% RH", green, 44),
        ("BIBO HEPA ΔP", "0.62 inWC", "99.97% CERTIFIED", cyan, 366),
        ("EXHAUST FAN-2", "19,200 CFM", "NEG -0.05 inWC", green, 688),
    ]
    for title, val, sub, col, x0 in panels:
        d.rectangle([x0, 126, x0 + 292, 412], fill=(14, 18, 24, 255), outline=(72, 86, 104, 255), width=3)
        d.text((x0 + 20, 148), title, font=get_font(24, True), fill=(196, 206, 218, 255))
        d.text((x0 + 20, 224), val, font=get_font(40, True), fill=col)
        d.text((x0 + 20, 332), sub, font=get_font(22, True), fill=(214, 222, 232, 255))
    draw_centered(d, w, 442, "100% SINGLE-PASS OUTDOOR AIR  •  PURDUE FACILITIES OPERATIONS", get_font(22, True), (176, 188, 202, 255))
    img.save(os.path.join(OUT_DIR, "AHF_HEPA_Gauge_Tex.png"))


def make_autoclave_panel():
    w, h = 768, 768
    img = Image.new("RGBA", (w, h), (20, 26, 34, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, w - 16, h - 16], outline=(110, 124, 138, 255), width=8)
    d.rectangle([28, 28, w - 28, 128], fill=(32, 54, 82, 255))
    draw_centered(d, w, 46, "STERIS PASS-THROUGH AUTOCLAVE", get_font(34, True), (240, 244, 248, 255))
    draw_centered(d, w, 88, "AHF 1060 CAGE-WASH SANITIZATION", get_font(22, True), (214, 180, 96, 255))
    d.rectangle([48, 160, w - 48, 430], fill=(12, 18, 24, 255), outline=(64, 168, 120, 255), width=4)
    draw_centered(d, w, 184, "CHAMBER STATUS: STERILE READY", get_font(32, True), (72, 236, 134, 255))
    d.text((84, 256), "TEMP:   121.4 °C", font=get_font(34, True), fill=(92, 212, 248, 255))
    d.text((84, 314), "PRESS:  15.2 PSI", font=get_font(34, True), fill=(244, 212, 82, 255))
    d.text((84, 372), "RINSE:  82.2 °C  (NSF PASS)", font=get_font(28, True), fill=(198, 214, 228, 255))
    btns = [("START", (38, 146, 78, 255), 64), ("PURGE", (42, 98, 158, 255), 286), ("STOP", (176, 42, 42, 255), 508)]
    for lbl, col, bx in btns:
        d.rectangle([bx, 488, bx + 196, 610], fill=col, outline=(228, 232, 238, 255), width=4)
        bb = d.textbbox((0, 0), lbl, font=get_font(32, True))
        d.text((bx + (196 - (bb[2] - bb[0])) / 2, 530), lbl, font=get_font(32, True), fill=(255, 255, 255, 255))
    draw_centered(d, w, 668, "BIOLOGICAL SPORE VERIFICATION: PASSED", get_font(24, True), (190, 206, 220, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Autoclave_Panel_Tex.png"))


def make_office_screen():
    w, h = 1024, 640
    img = Image.new("RGBA", (w, h), (22, 28, 38, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 58], fill=(32, 46, 68, 255))
    d.text((24, 14), "PURDUE LAP CENSUS & ENV BAS  •  AHF 1090", font=get_font(24, True), fill=(216, 184, 108, 255))
    draw_right(d, w - 24, 18, "ALL ZONES NOMINAL", get_font(20, True), (82, 236, 132, 255))
    cards = [
        ("KENNEL A", "36 / 36", "21.2°C  46%", (72, 226, 134, 255), 28),
        ("KENNEL B", "36 / 36", "21.0°C  45%", (72, 226, 134, 255), 272),
        ("VET EXAM", "ACTIVE", "+0.04 inWC", (86, 208, 248, 255), 516),
        ("LARGE ANM", "12 PENS", "20.4°C  48%", (244, 198, 72, 255), 760),
    ]
    for title, big, sub, col, x0 in cards:
        d.rectangle([x0, 84, x0 + 224, 268], fill=(30, 38, 52, 255), outline=(66, 82, 106, 255), width=2)
        d.text((x0 + 16, 100), title, font=get_font(22, True), fill=(186, 198, 214, 255))
        d.text((x0 + 16, 146), big, font=get_font(38, True), fill=col)
        d.text((x0 + 16, 216), sub, font=get_font(20, False), fill=(212, 220, 230, 255))
    d.rectangle([28, 296, w - 28, h - 28], fill=(16, 22, 30, 255), outline=(58, 74, 96, 255), width=2)
    d.text((48, 314), "ROOM AIR CHANGES / HR (ACH) — 24H COMPLIANCE TREND", font=get_font(20, True), fill=(192, 204, 218, 255))
    for i in range(12):
        bx = 64 + i * 76
        bh = 120 + (i * 19) % 75
        d.rectangle([bx, h - 54 - bh, bx + 44, h - 54], fill=(64, 168, 214, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Office_Screen_Tex.png"))


def make_scale_lcd():
    w, h = 640, 384
    img = Image.new("RGBA", (w, h), (26, 30, 36, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, w - 14, h - 14], outline=(130, 140, 150, 255), width=8)
    d.rectangle([38, 38, w - 38, 232], fill=(16, 42, 28, 255), outline=(66, 110, 82, 255), width=4)
    draw_centered(d, w, 62, "245.5 KG", get_font(96, True), (94, 248, 138, 255))
    draw_centered(d, w, 184, "GROSS  •  STABLE  •  ZERO/TARE OK", get_font(22, True), (156, 232, 178, 255))
    for lbl, x0, col in [("ZERO", 56, (54, 108, 162, 255)), ("TARE", 240, (44, 136, 84, 255)), ("PRINT", 424, (176, 126, 34, 255))]:
        d.rectangle([x0, 264, x0 + 160, 338], fill=col, outline=(224, 228, 234, 255), width=3)
        bb = d.textbbox((0, 0), lbl, font=get_font(28, True))
        d.text((x0 + (160 - (bb[2] - bb[0])) / 2, 284), lbl, font=get_font(28, True), fill=(255, 255, 255, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Scale_LCD_Tex.png"))


def make_steam_gauge():
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (44, 48, 54, 255))
    d = ImageDraw.Draw(img)
    cx, cy, r = 256, 256, 224
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(244, 244, 240, 255), outline=(146, 154, 162, 255), width=16)
    d.ellipse([cx - r + 22, cy - r + 22, cx + r - 22, cy + r - 22], outline=(62, 68, 76, 255), width=3)
    for ti in range(13):
        ang = math.radians(135 + ti * 22.5)
        r0 = r - 48 if ti % 2 == 0 else r - 38
        r1 = r - 24
        d.line([cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)],
               fill=(28, 32, 38, 255), width=6 if ti % 2 == 0 else 3)
    draw_centered(d, w, 132, "STEAM PSI", get_font(34, True), (32, 36, 44, 255))
    draw_centered(d, w, 332, "15.2 PSI", get_font(40, True), (186, 36, 36, 255))
    n_ang = math.radians(248)
    d.line([cx, cy, cx + 148 * math.cos(n_ang), cy + 148 * math.sin(n_ang)], fill=(196, 28, 28, 255), width=10)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(40, 44, 50, 255))
    img.save(os.path.join(OUT_DIR, "AHF_Steam_Gauge_Tex.png"))


def make_biohazard_decal():
    """High-contrast OSHA red/white/black BIOHAZARD decal for AHF infectious waste bin."""
    w, h = 512, 512
    red_bg = (178, 22, 22, 255)
    white = (248, 248, 246, 255)
    black = (18, 18, 20, 255)
    amber = (232, 168, 20, 255)
    img = Image.new("RGBA", (w, h), red_bg)
    d = ImageDraw.Draw(img)
    # Crisp white border frame & top header band
    d.rectangle([16, 16, w - 16, h - 16], fill=white, outline=black, width=8)
    d.rectangle([28, 28, w - 28, 114], fill=black)
    draw_centered(d, w, 46, "BIOHAZARD", get_font(54, True), amber)

    # Geometric international biohazard trefoil emblem centered at (256, 248)
    cx, cy = 256, 252
    r_out = 58
    r_in = 42
    d_off = 44
    # 3 outer black rings at -90 deg, 30 deg, 150 deg
    angles = [-90.0, 30.0, 150.0]
    for ang in angles:
        rad = math.radians(ang)
        ox = cx + d_off * math.cos(rad)
        oy = cy + d_off * math.sin(rad)
        d.ellipse([ox - r_out, oy - r_out, ox + r_out, oy + r_out], fill=red_bg, outline=black, width=4)
    # Inner offset cutouts creating classic biohazard crescents
    for ang in angles:
        rad = math.radians(ang)
        ix = cx + (d_off + 15) * math.cos(rad)
        iy = cy + (d_off + 15) * math.sin(rad)
        d.ellipse([ix - r_in, iy - r_in, ix + r_in, iy + r_in], fill=white)
    # Central connecting ring & core cutout + 3 radial notches
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=black, width=9)
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=white)
    for ang in (-30.0, 90.0, 210.0):
        rad = math.radians(ang)
        d.line([cx, cy, cx + 28 * math.cos(rad), cy + 28 * math.sin(rad)], fill=white, width=7)

    # Bottom bold safety footer bar
    d.rectangle([28, 378, w - 28, h - 28], fill=red_bg, outline=black, width=4)
    draw_centered(d, w, 392, "INFECTIOUS WASTE", get_font(34, True), white)
    draw_centered(d, w, 438, "AUTOCLAVE BEFORE DISPOSAL", get_font(22, True), amber)
    img.save(os.path.join(OUT_DIR, "AHF_Biohazard_Decal_Tex.png"))


if __name__ == "__main__":
    make_plaque_ext()
    make_directory()
    make_shelter_sign()
    make_biosecurity_sign()
    make_ecg_monitor()
    make_xray_lightbox()
    make_whiteboard()
    make_poster_vetmed()
    make_exit_sign()
    make_office_rug()
    make_suite_plaque()
    make_hepa_gauge()
    make_autoclave_panel()
    make_office_screen()
    make_scale_lcd()
    make_steam_gauge()
    make_biohazard_decal()
    print("Generated 17 crisp AHF RGBA textures in", OUT_DIR)
