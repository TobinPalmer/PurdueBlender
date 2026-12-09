#!/usr/bin/env python3
"""Generate 12 crisp 2x-supersampled RGBA procedural/TrueType textures for DMNT."""
import math
import pathlib
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = pathlib.Path(
    "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/"
    "audit/massing_purdue_fire_department_520430b/second_pass/textures"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf" if bold else "/mnt/c/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, xy, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((xy[0] - tw / 2 - bbox[0], xy[1] - th / 2 - bbox[1]), text, font=font, fill=fill)


def draw_maltese_cross(draw, cx, cy, r, fill_red=(168, 28, 28, 255), gold=(212, 172, 68, 255), dark=(30, 22, 18, 255)):
    """Draw a crisp heraldic firefighter Maltese Cross emblem."""
    # 4 notched petals
    for ang_deg in (0, 90, 180, 270):
        a = math.radians(ang_deg)
        a_l = math.radians(ang_deg - 28)
        a_r = math.radians(ang_deg + 28)
        pts = [
            (cx, cy),
            (cx + r * 0.96 * math.cos(a_l), cy + r * 0.96 * math.sin(a_l)),
            (cx + r * 0.74 * math.cos(a), cy + r * 0.74 * math.sin(a)),
            (cx + r * 0.96 * math.cos(a_r), cy + r * 0.96 * math.sin(a_r)),
        ]
        draw.polygon(pts, fill=fill_red, outline=gold, width=max(3, int(r * 0.05)))
    # Center shield/circle
    cr = r * 0.34
    draw.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=dark, outline=gold, width=max(3, int(r * 0.05)))
    ir = r * 0.22
    draw.ellipse((cx - ir, cy - ir, cx + ir, cy + ir), fill=gold)
    # Crossed axes/ladder motif inside center
    draw.line((cx - ir * 0.65, cy - ir * 0.65, cx + ir * 0.65, cy + ir * 0.65), fill=dark, width=max(2, int(r * 0.04)))
    draw.line((cx + ir * 0.65, cy - ir * 0.65, cx - ir * 0.65, cy + ir * 0.65), fill=dark, width=max(2, int(r * 0.04)))


def save_2x(img: Image.Image, name: str):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    out.save(OUT_DIR / name)
    print(f"  wrote {name} ({out.size[0]}x{out.size[1]})")


# 1. Exterior Station Plaque (matches sv_05_closeup_east_plaque.jpg!)
def make_plaque():
    W, H = 1024, 896
    img = Image.new("RGBA", (W, H), (222, 206, 170, 255))
    d = ImageDraw.Draw(img)
    # Subtle buff limestone grain
    for y in range(0, H, 6):
        shade = 216 + ((y * 13) % 14)
        d.line((0, y, W, y), fill=(shade, shade - 14, shade - 46, 255), width=3)
    # Outer dark bronze & gold beveled borders
    d.rectangle((14, 14, W - 14, H - 14), outline=(42, 32, 24, 255), width=22)
    d.rectangle((42, 42, W - 42, H - 42), outline=(175, 138, 56, 255), width=8)
    # Top banner "PURDUE"
    draw_centered(d, (W // 2, 130), "PURDUE", get_font(104), (36, 26, 18, 255))
    # Subtle rule
    d.line((110, 205, W - 110, 205), fill=(140, 108, 42, 255), width=5)
    # Center Maltese Cross crest
    draw_maltese_cross(d, W // 2, 455, 210)
    # Left flanking Purdue crest circle (navy/gold)
    d.ellipse((110, 365, 270, 525), fill=(26, 42, 74, 255), outline=(198, 160, 62, 255), width=10)
    draw_centered(d, (190, 425), "PUFD", get_font(44), (235, 208, 120, 255))
    draw_centered(d, (190, 474), "EST. 1963", get_font(26), (235, 230, 215, 255))
    # Right flanking Indiana / EMS Star of Life circle
    d.ellipse((W - 270, 365, W - 110, 525), fill=(145, 32, 32, 255), outline=(198, 160, 62, 255), width=10)
    draw_centered(d, (W - 190, 425), "FIRE", get_font(42), (242, 228, 175, 255))
    draw_centered(d, (W - 190, 474), "& EMS", get_font(34), (242, 228, 175, 255))
    # Bottom banner "FIRE DEPARTMENT"
    d.line((110, 695, W - 110, 695), fill=(140, 108, 42, 255), width=5)
    draw_centered(d, (W // 2, 760), "FIRE DEPARTMENT", get_font(76), (36, 26, 18, 255))
    draw_centered(d, (W // 2, 824), "CLAYTON W. DEMENT STATION", get_font(34), (112, 32, 28, 255))
    save_2x(img, "DMNT_Plaque_Tex.png")


# 2. United States Flag (50 stars, 13 stripes)
def make_us_flag():
    W, H = 1520, 800
    img = Image.new("RGBA", (W, H), (242, 240, 236, 255))
    d = ImageDraw.Draw(img)
    stripe_h = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            d.rectangle((0, int(i * stripe_h), W, int((i + 1) * stripe_h)), fill=(172, 26, 36, 255))
    cw, ch = int(W * 0.40), int(stripe_h * 7)
    d.rectangle((0, 0, cw, ch), fill=(22, 42, 88, 255))
    # 9 rows of stars (6, 5, 6, 5, 6, 5, 6, 5, 6 = 50)
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        y = int((r + 0.8) * (ch / 9.6))
        for c in range(cols):
            x = int((c + (0.65 if r % 2 == 0 else 1.15)) * (cw / 6.3))
            sr = 12
            pts = []
            for k in range(10):
                ang = math.radians(-90 + k * 36)
                rad = sr if k % 2 == 0 else sr * 0.42
                pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
            d.polygon(pts, fill=(246, 246, 244, 255))
    save_2x(img, "DMNT_USFlag_Tex.png")


# 3. Engine 11 (Unit 256) Cab Door / Side Graphic
def make_engine11():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (168, 22, 26, 255))
    d = ImageDraw.Draw(img)
    # Classic gold/black reflective hockey-stick belt stripe
    d.rectangle((0, 340, W, 396), fill=(228, 192, 74, 255))
    d.rectangle((0, 330, W, 340), fill=(20, 20, 22, 255))
    d.rectangle((0, 396, W, 408), fill=(20, 20, 22, 255))
    draw_maltese_cross(d, 210, 185, 130, fill_red=(190, 28, 30, 255), gold=(236, 198, 78, 255))
    draw_centered(d, (640, 120), "PURDUE FIRE DEPT.", get_font(62), (242, 208, 92, 255))
    draw_centered(d, (640, 215), "ENGINE 11", get_font(96), (250, 246, 232, 255))
    draw_centered(d, (640, 295), "UNIT 256  •  WEST LAFAYETTE", get_font(34), (240, 212, 118, 255))
    save_2x(img, "DMNT_Engine11_Door_Tex.png")


# 4. Truck 11 Aerial Ladder Side Graphic (white-over-red matching 2013 PUFD photo!)
def make_truck11():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 230, W, H), fill=(168, 22, 26, 255))
    d.rectangle((0, 215, W, 245), fill=(226, 188, 68, 255))
    draw_maltese_cross(d, 190, 375, 108, fill_red=(192, 30, 32, 255), gold=(238, 202, 82, 255))
    draw_centered(d, (512, 115), "PURDUE FIRE", get_font(104), (168, 24, 28, 255))
    draw_centered(d, (635, 345), "TRUCK 11", get_font(96), (246, 216, 100, 255))
    draw_centered(d, (635, 435), "100-FT AERIAL LADDER", get_font(40), (246, 244, 238, 255))
    save_2x(img, "DMNT_Truck11_Door_Tex.png")


# 5. Medic 11 Ambulance Side Graphic
def make_medic11():
    W, H = 1280, 512
    img = Image.new("RGBA", (W, H), (246, 246, 244, 255))
    d = ImageDraw.Draw(img)
    # Bold crimson & Purdue gold EMS band
    d.rectangle((0, 260, W, 345), fill=(172, 24, 28, 255))
    d.rectangle((0, 242, W, 260), fill=(214, 174, 64, 255))
    d.rectangle((0, 345, W, 366), fill=(214, 174, 64, 255))
    # Blue Star of Life on left
    cx, cy = 200, 140
    for ang in (0, 60, 120):
        a = math.radians(ang)
        dx, dy = 82 * math.cos(a), 82 * math.sin(a)
        d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(24, 82, 168, 255), width=36)
    d.line((cx, cy - 68, cx, cy + 68), fill=(246, 246, 244, 255), width=8)
    draw_centered(d, (740, 130), "PURDUE FIRE EMS", get_font(86), (168, 24, 28, 255))
    draw_centered(d, (640, 302), "MEDIC 11  •  ALS PARAMEDIC", get_font(62), (250, 248, 242, 255))
    draw_centered(d, (640, 435), "EMERGENCY  911  •  PURDUE UNIVERSITY", get_font(42), (32, 34, 38, 255))
    save_2x(img, "DMNT_Medic11_Side_Tex.png")


# 6. Midship Pump Control Panel
def make_pump_panel():
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (178, 184, 190, 255))
    d = ImageDraw.Draw(img)
    # Brushed stainless texture lines
    for y in range(0, H, 4):
        c = 172 + ((y * 7) % 16)
        d.line((0, y, W, y), fill=(c, c + 4, c + 8, 255), width=2)
    d.rectangle((16, 16, W - 16, H - 16), outline=(54, 58, 64, 255), width=12)
    d.rectangle((36, 36, W - 36, 108), fill=(32, 36, 42, 255))
    draw_centered(d, (W // 2, 72), "WATEROUS 1500 GPM PUMP PANEL", get_font(44), (242, 206, 86, 255))
    # Row of 6 round pressure gauges
    colors = [(205, 38, 38), (225, 178, 32), (34, 132, 212), (36, 162, 78), (218, 108, 28), (156, 54, 182)]
    labels = ["DISC 1", "DISC 2", "CROSS 1", "CROSS 2", "DECK", "TANK"]
    for i in range(6):
        gx = 112 + i * 160
        gy = 210
        d.ellipse((gx - 56, gy - 56, gx + 56, gy + 56), fill=(246, 246, 242, 255), outline=(44, 48, 54, 255), width=8)
        d.line((gx, gy, gx + 34, gy - 26), fill=(190, 28, 28, 255), width=6)
        d.ellipse((gx - 8, gy - 8, gx + 8, gy + 8), fill=(28, 30, 34, 255))
        # Color-coded label plate & pull lever
        d.rectangle((gx - 58, 290, gx + 58, 336), fill=colors[i] + (255,), outline=(28, 30, 34, 255), width=3)
        draw_centered(d, (gx, 313), labels[i], get_font(24), (255, 255, 255, 255))
        d.rectangle((gx - 18, 360, gx + 18, 435), fill=(48, 52, 58, 255), outline=(220, 224, 228, 255), width=4)
        d.ellipse((gx - 28, 346, gx + 28, 386), fill=colors[i] + (255,), outline=(28, 30, 34, 255), width=4)
    # Bottom LED tank level bar + master intake valves
    d.rectangle((60, 470, 520, 585), fill=(24, 28, 34, 255), outline=(92, 96, 104, 255), width=4)
    draw_centered(d, (290, 502), "WATER TANK LEVEL: 750 GAL (100%)", get_font(24), (110, 232, 130, 255))
    for k in range(8):
        d.rectangle((86 + k * 52, 528, 126 + k * 52, 566), fill=(46, 214, 96, 255))
    # Two brass intake caps on right
    for ix in (690, 865):
        d.ellipse((ix - 64, 466, ix + 64, 594), fill=(198, 162, 68, 255), outline=(72, 58, 24, 255), width=8)
        d.ellipse((ix - 26, 504, ix + 26, 556), fill=(122, 98, 38, 255))
    save_2x(img, "DMNT_PumpPanel_Tex.png")


# 7. Watch Office CAD / Tippecanoe 911 Dispatch Monitor
def make_cad_dispatch():
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (14, 20, 30, 255))
    d = ImageDraw.Draw(img)
    # Top header bar
    d.rectangle((0, 0, W, 72), fill=(142, 24, 28, 255))
    draw_centered(d, (395, 36), "PUFD STATION 1  •  TIPPECANOE CAD 911", get_font(30), (255, 248, 232, 255))
    draw_centered(d, (1035, 36), "STATUS: ALL UNITS READY", get_font(26), (142, 246, 156, 255))
    # Left panel: Unit Status Grid
    d.rectangle((24, 96, 580, 440), fill=(22, 30, 44, 255), outline=(64, 86, 118, 255), width=3)
    draw_centered(d, (302, 128), "APPARATUS & CREW STATUS", get_font(28), (228, 194, 84, 255))
    rows = [
        ("ENGINE 11 (256)", "IN QUARTERS", (48, 204, 96)),
        ("TRUCK 11 (AERIAL)", "IN QUARTERS", (48, 204, 96)),
        ("MEDIC 11 (ALS)", "IN QUARTERS", (48, 204, 96)),
        ("RESCUE 11 (HAZMAT)", "STANDBY", (232, 184, 52)),
        ("CHIEF 10 (CMD)", "ON STATION", (78, 178, 242)),
    ]
    for i, (unit, st, col) in enumerate(rows):
        y = 170 + i * 52
        d.rectangle((42, y, 560, y + 42), fill=(30, 40, 58, 255))
        d.text((56, y + 8), unit, font=get_font(24), fill=(238, 242, 248, 255))
        d.rectangle((370, y + 5, 548, y + 37), fill=col + (255,))
        draw_centered(d, (459, y + 21), st, get_font(20), (12, 16, 22, 255))
    # Bottom-left: Campus Fire Alarm Telemetry
    d.rectangle((24, 464, 580, 740), fill=(22, 30, 44, 255), outline=(64, 86, 118, 255), width=3)
    draw_centered(d, (302, 496), "PURDUE FIRE ALARM PANEL TELEMETRY", get_font(24), (228, 194, 84, 255))
    logs = [
        "08:00  SHIFT A ROLL CALL COMPLETE — 9 FF/EMT",
        "08:15  SCBA FLOW & AIR PACK CHECK: 100% PASS",
        "09:42  FACP HEARTBEAT: 184 CAMPUS BLDGS NORMAL",
        "10:18  HYDRANT FLOW MAP SYNCED (W. THIRD ST)",
        "11:05  WEATHER: CLEAR 64°F  WIND SW 6 MPH",
    ]
    for i, line in enumerate(logs):
        d.text((42, 534 + i * 38), line, font=get_font(20, bold=False), fill=(182, 214, 238, 255))
    # Right panel: Stylized Purdue Campus GIS Map
    d.rectangle((604, 96, 1256, 740), fill=(18, 28, 38, 255), outline=(64, 86, 118, 255), width=3)
    draw_centered(d, (930, 128), "WEST LAFAYETTE CAMPUS RESPONSE MAP", get_font(26), (228, 194, 84, 255))
    # Street grid
    for gx in range(650, 1230, 80):
        d.line((gx, 160, gx, 718), fill=(42, 58, 76, 255), width=3)
    for gy in range(180, 710, 75):
        d.line((628, gy, 1232, gy), fill=(42, 58, 76, 255), width=3)
    # Highlighted W. Third St & Martin Jischke Dr
    d.line((628, 480, 1232, 480), fill=(224, 184, 62, 255), width=8)
    d.line((980, 160, 980, 718), fill=(110, 162, 218, 255), width=7)
    # Station 1 marker (red pulsing target)
    sx, sy = 830, 445
    d.ellipse((sx - 46, sy - 46, sx + 46, sy + 46), outline=(228, 56, 56, 255), width=4)
    d.ellipse((sx - 18, sy - 18, sx + 18, sy + 18), fill=(224, 42, 42, 255), outline=(255, 255, 255, 255), width=4)
    d.text((sx + 26, sy - 38), "DMNT STATION 1", font=get_font(24), fill=(255, 236, 148, 255))
    # Campus hydrant dots
    for hx, hy in [(720, 320), (880, 260), (1050, 330), (1140, 450), (760, 560), (960, 610), (1110, 590)]:
        d.ellipse((hx - 8, hy - 8, hx + 8, hy + 8), fill=(246, 216, 48, 255), outline=(24, 24, 24, 255), width=2)
    save_2x(img, "DMNT_CAD_Dispatch_Tex.png")


# 8. Watch Office Wall Map (Purdue Campus Hydrant & Response Zones)
def make_campus_map():
    W, H = 1280, 896
    img = Image.new("RGBA", (W, H), (236, 232, 220, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((20, 20, W - 20, H - 20), outline=(48, 42, 34, 255), width=10)
    # Header with generous horizontal padding (0 clipping!)
    d.rectangle((36, 36, W - 36, 128), fill=(36, 32, 28, 255))
    draw_centered(d, (W // 2, 82), "PURDUE UNIVERSITY — FIRE RESPONSE & HYDRANT MAP", get_font(32), (232, 198, 92, 255))
    # Colored response zones
    d.rectangle((64, 156, 620, 510), fill=(238, 218, 208, 255), outline=(176, 62, 54, 255), width=4)
    d.rectangle((636, 156, 1216, 510), fill=(214, 228, 238, 255), outline=(54, 102, 156, 255), width=4)
    d.rectangle((64, 526, 620, 840), fill=(218, 236, 218, 255), outline=(54, 132, 74, 255), width=4)
    d.rectangle((636, 526, 1216, 840), fill=(238, 232, 204, 255), outline=(168, 138, 48, 255), width=4)
    # Street grid & building footprints
    for x in range(120, 1200, 110):
        d.line((x, 156, x, 840), fill=(156, 152, 144, 255), width=4)
    for y in range(210, 830, 95):
        d.line((64, y, 1216, y), fill=(156, 152, 144, 255), width=4)
    # Main arteries
    d.line((64, 485, 1216, 485), fill=(186, 42, 42, 255), width=10)
    d.text((84, 448), "W. THIRD STREET  •  COREC / DMNT CORRIDOR", font=get_font(24), fill=(142, 22, 22, 255))
    # Zone titles
    d.text((88, 174), "ZONE 1: RESIDENCE HALLS & REC", font=get_font(28), fill=(138, 34, 28, 255))
    d.text((660, 174), "ZONE 2: ENGINEERING MALL", font=get_font(28), fill=(32, 68, 114, 255))
    d.text((88, 546), "ZONE 3: AG & DISCOVERY PARK", font=get_font(28), fill=(34, 96, 48, 255))
    d.text((660, 546), "ZONE 4: MEMORIAL MALL & PMU", font=get_font(28), fill=(128, 98, 24, 255))
    # Station 1 star
    d.ellipse((392, 412, 444, 464), fill=(196, 26, 26, 255), outline=(255, 255, 255, 255), width=5)
    d.text((456, 422), "DMNT FIRE STATION", font=get_font(28), fill=(168, 20, 20, 255))
    save_2x(img, "DMNT_CampusMap_Tex.png")


# 9. Front Lobby Heritage Plaque
def make_heritage_plaque():
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (36, 26, 20, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((22, 22, W - 22, H - 22), outline=(206, 168, 72, 255), width=14)
    d.rectangle((46, 46, W - 46, H - 46), outline=(156, 122, 48, 255), width=4)
    draw_centered(d, (W // 2, 110), "PURDUE UNIVERSITY FIRE DEPARTMENT", get_font(36), (236, 202, 98, 255))
    draw_centered(d, (W // 2, 166), "CLAYTON W. DEMENT FIRE STATION  •  DEDICATED 1964", get_font(24), (238, 232, 214, 255))
    draw_maltese_cross(d, W // 2, 395, 160)
    draw_centered(d, (W // 2, 616), "24/7 FIRE SUPPRESSION • ALS EMS • HAZMAT • RESCUE", get_font(24), (236, 202, 98, 255))
    draw_centered(d, (W // 2, 672), "PROTECTING BOILERMAKERS SINCE 1963", get_font(30), (246, 242, 230, 255))
    save_2x(img, "DMNT_Heritage_Plaque_Tex.png")


# 10. Dayroom Shift & Station Alert Status Board
def make_shift_board():
    W, H = 1280, 640
    img = Image.new("RGBA", (W, H), (20, 24, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 108), fill=(156, 26, 28, 255))
    draw_centered(d, (W // 2, 54), "PUFD STATION 1  •  SHIFT A ON DUTY", get_font(54), (255, 246, 220, 255))
    cards = [
        ("ENGINE 11", "DRIVER: J. MILLER\nLT: R. CHEN\nFF: K. PATEL", (42, 178, 86)),
        ("TRUCK 11", "DRIVER: M. BROOKS\nCAPT: S. DAVIS\nFF: D. LOPEZ", (42, 178, 86)),
        ("MEDIC 11", "PMD: A. NGUYEN\nEMT: T. WALKER\nALS READY", (48, 152, 224)),
    ]
    for i, (title, body, col) in enumerate(cards):
        x0 = 40 + i * 412
        d.rectangle((x0, 144, x0 + 376, 560), fill=(30, 38, 52, 255), outline=col + (255,), width=6)
        d.rectangle((x0, 144, x0 + 376, 220), fill=col + (255,))
        draw_centered(d, (x0 + 188, 182), title, get_font(44), (16, 20, 26, 255))
        for j, line in enumerate(body.split("\n")):
            d.text((x0 + 28, 260 + j * 74), line, font=get_font(34), fill=(238, 242, 246, 255))
    draw_centered(d, (W // 2, 602), "NEXT SHIFT CHANGE 08:00  •  TRAINING 13:30  •  CPR CLASS 15:00", get_font(28), (226, 194, 88, 255))
    save_2x(img, "DMNT_ShiftBoard_Tex.png")


# 11. Training Classroom Whiteboard (CPR / Stop the Bleed / ICS)
def make_training_board():
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((14, 14, W - 14, H - 14), outline=(146, 154, 164, 255), width=10)
    d.rectangle((30, 30, W - 30, 120), fill=(158, 28, 30, 255))
    draw_centered(d, (W // 2, 75), "PURDUE FIRE  —  CPR / AED & FIRE-GROUND ICS", get_font(36), (255, 250, 240, 255))
    # Left column: CPR / Stop the Bleed checklist (generous inner padding!)
    d.rectangle((56, 152, 620, 710), fill=(252, 252, 254, 255), outline=(44, 98, 168, 255), width=5)
    draw_centered(d, (338, 194), "HANDS-ONLY CPR & AED", get_font(30), (26, 74, 146, 255))
    steps = [
        "1. Scene Safe & Call 911",
        "2. Check Responsiveness",
        "3. Push Hard & Fast (100-120/m)",
        "4. Apply AED Pads — Follow Voice",
        "5. Stop the Bleed: Direct Pressure",
        "   & CAT Tourniquet 2-3\" Above",
    ]
    for i, s in enumerate(steps):
        d.text((80, 244 + i * 70), s, font=get_font(26, bold=False), fill=(28, 34, 42, 255))
    # Right column: Incident Command Diagram (strictly centered inside frame!)
    d.rectangle((660, 152, 1224, 710), fill=(252, 252, 254, 255), outline=(168, 38, 36, 255), width=5)
    draw_centered(d, (942, 194), "ICS COMMAND STRUCTURE", get_font(30), (156, 28, 28, 255))
    # Org boxes
    d.rectangle((830, 246, 1054, 316), fill=(172, 32, 32, 255))
    draw_centered(d, (942, 281), "INCIDENT CMD", get_font(26), (255, 255, 255, 255))
    d.line((942, 316, 942, 386), fill=(48, 52, 60, 255), width=5)
    d.line((760, 386, 1124, 386), fill=(48, 52, 60, 255), width=5)
    for bx, label, col in [(760, "OPERATIONS", (38, 112, 178)), (942, "SAFETY / RIT", (212, 142, 28)), (1124, "EMS / TRIAGE", (42, 154, 78))]:
        d.line((bx, 386, bx, 426), fill=(48, 52, 60, 255), width=5)
        d.rectangle((bx - 78, 426, bx + 78, 502), fill=col + (255,))
        draw_centered(d, (bx, 464), label, get_font(19), (255, 255, 255, 255))
    # Hydrant & attack line sketch (generous margins!)
    d.rectangle((696, 548, 1188, 676), fill=(238, 242, 246, 255), outline=(112, 122, 134, 255), width=3)
    draw_centered(d, (942, 586), "ENGINE 11: 5\" LDH SUPPLY -> 1.75\" ATTACK", get_font(19), (32, 36, 44, 255))
    draw_centered(d, (942, 636), "TRUCK 11: VENTILATION • LADDERS • SEARCH", get_font(19), (156, 28, 28, 255))
    save_2x(img, "DMNT_TrainingBoard_Tex.png")


# 12. Dayroom TV Screen (Weather Radar & Purdue Boilermaker News)
def make_tv_screen():
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (16, 26, 42, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 86), fill=(26, 44, 76, 255))
    draw_centered(d, (420, 43), "WEST LAFAYETTE DOPPLER RADAR", get_font(34), (242, 212, 92, 255))
    draw_centered(d, (1080, 43), "64°F  CLEAR", get_font(38), (246, 248, 250, 255))
    # Radar map backdrop
    for r in (120, 220, 320, 420):
        d.ellipse((460 - r, 410 - r, 460 + r, 410 + r), outline=(42, 72, 108, 255), width=3)
    # Green/yellow weather band off to west
    d.ellipse((120, 240, 380, 520), fill=(36, 152, 76, 180))
    d.ellipse((170, 300, 310, 440), fill=(214, 192, 42, 200))
    d.ellipse((446, 396, 474, 424), fill=(224, 46, 46, 255), outline=(255, 255, 255, 255), width=4)
    d.text((488, 392), "PURDUE / WL", font=get_font(30), fill=(255, 255, 255, 255))
    # Right side 3-day forecast cards
    days = [("TODAY", "64° / 46°", "MOSTLY SUNNY"), ("TOMORROW", "68° / 49°", "LIGHT BREEZE"), ("WEEKEND", "71° / 52°", "BOILER UP!")]
    for i, (day, temp, desc) in enumerate(days):
        y = 128 + i * 172
        d.rectangle((860, y, 1236, y + 146), fill=(28, 42, 66, 255), outline=(74, 108, 154, 255), width=4)
        d.text((888, y + 16), day, font=get_font(28), fill=(232, 198, 86, 255))
        d.text((888, y + 54), temp, font=get_font(42), fill=(250, 252, 255, 255))
        d.text((888, y + 106), desc, font=get_font(24), fill=(168, 208, 236, 255))
    # Bottom news ticker (generous left/right padding!)
    d.rectangle((0, H - 64, W, H), fill=(164, 26, 30, 255))
    draw_centered(d, (W // 2, H - 32), "PURDUE UNIVERSITY CAMPUS ALERT: ALL CLEAR  •  FIRE SAFETY WEEK", get_font(24), (255, 250, 236, 255))
    save_2x(img, "DMNT_TVScreen_Tex.png")


if __name__ == "__main__":
    print(f"Generating 12 DMNT textures in {OUT_DIR} ...")
    make_plaque()
    make_us_flag()
    make_engine11()
    make_truck11()
    make_medic11()
    make_pump_panel()
    make_cad_dispatch()
    make_campus_map()
    make_heritage_plaque()
    make_shift_board()
    make_training_board()
    make_tv_screen()
    print("Done! All 12 textures generated.")
