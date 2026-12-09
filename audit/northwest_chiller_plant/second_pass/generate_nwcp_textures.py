"""Generate all 12 crisp 2x-supersampled TrueType RGBA textures for Northwest Chiller Plant (NWCP, 1254 3rd Street)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
TEX_DIR = f"{ROOT}/audit/northwest_chiller_plant/second_pass/textures"
os.makedirs(TEX_DIR, exist_ok=True)

FONT_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/mnt/c/Windows/Fonts/arialbd.ttf",
]
FONT_REG_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/mnt/c/Windows/Fonts/arial.ttf",
]
FONT_MONO_CANDS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/mnt/c/Windows/Fonts/consolab.ttf",
]

def _pick(cands):
    for p in cands:
        if os.path.exists(p): return p
    return None

F_BOLD = _pick(FONT_CANDS)
F_REG = _pick(FONT_REG_CANDS)
F_MONO = _pick(FONT_MONO_CANDS) or F_BOLD

def fnt(path, sz):
    return ImageFont.truetype(path, sz) if path else ImageFont.load_default()

def save_2x(img, name):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.LANCZOS)
    out.save(f"{TEX_DIR}/{name}")
    print(f"Saved {name} ({out.size[0]}x{out.size[1]})")

# 1. tex_nwcp_plaque.png — Purdue Utilities Lobby/Entry Bronze-Gold & Black Plaque
def make_plaque():
    W, H = 1600, 760
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((28, 28, W-28, H-28), outline=(207, 185, 145, 255), width=14)
    d.rectangle((56, 56, W-56, H-56), outline=(170, 148, 108, 255), width=5)
    d.text((W//2, 175), "PURDUE UNIVERSITY UTILITIES", fill=(207, 185, 145, 255), font=fnt(F_BOLD, 56), anchor="mm")
    d.text((W//2, 330), "NORTHWEST CHILLER PLANT", fill=(250, 248, 242, 255), font=fnt(F_BOLD, 88), anchor="mm")
    d.line((240, 425, W-240, 425), fill=(207, 185, 145, 255), width=6)
    d.text((W//2, 505), "1254 3RD STREET  •  BUILDING NWCP  •  EST. 2003", fill=(225, 218, 200, 255), font=fnt(F_BOLD, 42), anchor="mm")
    d.text((W//2, 600), "DISTRICT CHILLED WATER OPERATIONS  •  14,000-TON CAPACITY", fill=(185, 180, 168, 255), font=fnt(F_REG, 36), anchor="mm")
    save_2x(im, "tex_nwcp_plaque.png")

# 2. tex_nwcp_scada_wall.png — Giant Wall-Mounted SCADA Plant Overview Display
def make_scada_wall():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (14, 20, 30, 255))
    d = ImageDraw.Draw(im)
    # Header bar
    d.rectangle((0, 0, W, 110), fill=(24, 34, 50, 255))
    d.text((48, 55), "PURDUE UTILITIES SCADA  —  NWCP CHILLED WATER PLANT OVERVIEW", fill=(215, 195, 145, 255), font=fnt(F_BOLD, 42), anchor="lm")
    d.text((W-48, 55), "STATUS: NORMAL  |  LOAD: 11,420 TONS", fill=(85, 235, 145, 255), font=fnt(F_MONO, 36), anchor="rm")
    # 4 Chiller Schematic Cards
    ch_stats = [
        ("CHILLER #1", "3,500 T", "RUN  88%", "41.8°F", (50, 195, 115)),
        ("CHILLER #2", "3,500 T", "RUN  91%", "42.0°F", (50, 195, 115)),
        ("CHILLER #3", "3,500 T", "RUN  84%", "42.1°F", (50, 195, 115)),
        ("CHILLER #4", "3,500 T", "STANDBY",  "54.2°F", (225, 175, 55)),
    ]
    for i, (nm, cap, st, tmp, col) in enumerate(ch_stats):
        x0 = 60 + i * 485
        d.rounded_rectangle((x0, 155, x0+445, 480), radius=18, fill=(24, 34, 48, 255), outline=col, width=6)
        d.text((x0+222, 205), nm, fill=(240, 245, 250, 255), font=fnt(F_BOLD, 40), anchor="mm")
        d.text((x0+222, 265), cap, fill=(165, 185, 210, 255), font=fnt(F_MONO, 30), anchor="mm")
        d.rectangle((x0+60, 305, x0+385, 375), fill=col)
        d.text((x0+222, 340), st, fill=(12, 18, 24, 255), font=fnt(F_BOLD, 34), anchor="mm")
        d.text((x0+222, 430), f"EVAP OUT: {tmp}", fill=(120, 210, 255, 255), font=fnt(F_MONO, 34), anchor="mm")
    # Piping Loop Diagram (Blue CHWS / Cyan CHWR / Green Condenser)
    d.line((100, 565, W-100, 565), fill=(45, 155, 245, 255), width=18)
    d.text((130, 535), "CAMPUS CHILLED WATER SUPPLY HEADER  —  42.0°F  |  22,840 GPM  |  84 PSI", fill=(115, 205, 255, 255), font=fnt(F_MONO, 30), anchor="lm")
    d.line((100, 660, W-100, 660), fill=(70, 220, 215, 255), width=14)
    d.text((130, 630), "CAMPUS CHILLED WATER RETURN HEADER  —  54.1°F  |  ΔT = 12.1°F", fill=(140, 235, 230, 255), font=fnt(F_MONO, 30), anchor="lm")
    d.line((100, 755, W-100, 755), fill=(65, 205, 110, 255), width=16)
    d.text((130, 725), "EAST COOLING TOWER CONDENSER LOOP  —  84.6°F SUP / 94.8°F RET", fill=(120, 235, 155, 255), font=fnt(F_MONO, 30), anchor="lm")
    # Bottom KPI bar
    kpis = [("PLANT EFFICIENCY", "0.59 kW/TON"), ("PRIMARY PUMPS", "5 / 6 ONLINE"), ("COOLING CELLS", "8 / 10 FANS"), ("12.47kV BUS", "6,740 kW")]
    for i, (k, v) in enumerate(kpis):
        x0 = 60 + i * 485
        d.rounded_rectangle((x0, 825, x0+445, 975), radius=14, fill=(22, 32, 46, 255), outline=(70, 95, 130, 255), width=3)
        d.text((x0+222, 868), k, fill=(165, 185, 210, 255), font=fnt(F_BOLD, 28), anchor="mm")
        d.text((x0+222, 928), v, fill=(245, 215, 120, 255), font=fnt(F_MONO, 38), anchor="mm")
    save_2x(im, "tex_nwcp_scada_wall.png")

# 3. tex_nwcp_scada_desk.png — Operator Console Telemetry Screen (Trends & Pump VFDs)
def make_scada_desk():
    W, H = 1280, 760
    im = Image.new("RGBA", (W, H), (16, 24, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 86), fill=(28, 42, 62, 255))
    d.text((32, 43), "NWCP OPERATOR CONSOLE  •  24-HR LOAD & VFD TELEMETRY", fill=(215, 225, 240, 255), font=fnt(F_BOLD, 32), anchor="lm")
    # Trend graph box
    d.rectangle((45, 120, 790, 480), fill=(10, 16, 26, 255), outline=(65, 95, 130, 255), width=3)
    for gy in range(180, 480, 60):
        d.line((45, gy, 790, gy), fill=(28, 42, 58, 255), width=2)
    pts1 = [(60 + k*70, 420 - int(220 * (0.3 + 0.65 * (0.5 + 0.5*__import__('math').sin(k*0.65 - 1.1))))) for k in range(11)]
    pts2 = [(60 + k*70, 440 - int(150 * (0.35 + 0.55 * (0.5 + 0.5*__import__('math').sin(k*0.65 - 0.5))))) for k in range(11)]
    d.line(pts1, fill=(55, 185, 255, 255), width=7)
    d.line(pts2, fill=(75, 225, 135, 255), width=6)
    d.text((70, 146), "TONNAGE (BLUE) & kW DEMAND (GREEN)", fill=(160, 190, 220, 255), font=fnt(F_MONO, 24), anchor="lm")
    # Right side pump VFD bars
    d.rectangle((820, 120, 1235, 710), fill=(22, 32, 46, 255), outline=(65, 95, 130, 255), width=3)
    d.text((1027, 158), "PUMP VFD SPEED", fill=(225, 200, 140, 255), font=fnt(F_BOLD, 30), anchor="mm")
    pumps = [("CHWP-1", 56.2), ("CHWP-2", 55.8), ("CHWP-3", 56.0), ("CWP-1", 58.4), ("CWP-2", 58.1), ("CWP-3", 0.0)]
    for i, (pn, hz) in enumerate(pumps):
        y = 215 + i * 78
        d.text((845, y+18), pn, fill=(225, 235, 245, 255), font=fnt(F_MONO, 26), anchor="lm")
        d.rectangle((975, y+4, 1145, y+34), fill=(12, 18, 28, 255), outline=(70, 90, 115, 255), width=2)
        if hz > 0:
            fw = int(166 * (hz / 60.0))
            d.rectangle((977, y+6, 977+fw, y+32), fill=(60, 210, 130, 255))
        d.text((1220, y+18), f"{hz:4.1f}Hz", fill=(115, 220, 255, 255), font=fnt(F_MONO, 24), anchor="rm")
    # Alarm log bottom-left
    d.rectangle((45, 510, 790, 710), fill=(18, 26, 38, 255), outline=(65, 95, 130, 255), width=3)
    d.text((65, 542), "SYSTEM LOG — 0 ACTIVE ALARMS", fill=(90, 230, 140, 255), font=fnt(F_BOLD, 28), anchor="lm")
    d.text((65, 595), "08:15  CH-3 AUTO-STAGE ON  (CAMPUS LOAD > 8,500 T)", fill=(195, 210, 225, 255), font=fnt(F_MONO, 23), anchor="lm")
    d.text((65, 640), "09:40  EAST TOWER FAN #7 VFD RAMP TO 54.0 Hz", fill=(195, 210, 225, 255), font=fnt(F_MONO, 23), anchor="lm")
    d.text((65, 682), "11:02  AUTO TUBE-CLEANING CYCLE COMPLETE (CH-1)", fill=(195, 210, 225, 255), font=fnt(F_MONO, 23), anchor="lm")
    save_2x(im, "tex_nwcp_scada_desk.png")

# 4. tex_nwcp_chiller_hmi.png — Local Chiller PLC Touchscreen HMI
def make_chiller_hmi():
    W, H = 960, 720
    im = Image.new("RGBA", (W, H), (18, 28, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 96), fill=(25, 90, 165, 255))
    d.text((W//2, 48), "YORK CENTRIFUGAL CHILLER  •  3,500 TON", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 38), anchor="mm")
    rows = [
        ("CHILLED WATER SUPPLY", "41.9 °F", (95, 215, 255)),
        ("CHILLED WATER RETURN", "54.0 °F", (120, 235, 220)),
        ("CONDENSER IN / OUT", "84.5 / 94.7 °F", (105, 235, 140)),
        ("MOTOR LOAD / AMPS", "88.4 %  |  182 A", (245, 210, 95)),
        ("OIL PRESSURE / TEMP", "46 PSI  |  124 °F", (220, 228, 238)),
    ]
    for i, (k, v, c) in enumerate(rows):
        y = 140 + i * 105
        d.rounded_rectangle((40, y, W-40, y+86), radius=12, fill=(28, 40, 56, 255), outline=(65, 95, 130, 255), width=3)
        d.text((70, y+43), k, fill=(205, 218, 235, 255), font=fnt(F_BOLD, 30), anchor="lm")
        d.text((W-70, y+43), v, fill=c, font=fnt(F_MONO, 36), anchor="rm")
    save_2x(im, "tex_nwcp_chiller_hmi.png")

# 5. tex_nwcp_ops_board.png — Control Room Whiteboard (Shift Log & Valve Lineup)
def make_ops_board():
    W, H = 1600, 960
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, W-16, H-16), outline=(170, 178, 188, 255), width=8)
    d.rectangle((32, 32, W-32, 125), fill=(30, 48, 76, 255))
    d.text((W//2, 78), "NWCP OPERATIONS SHIFT BOARD  •  CAMPUS CHILLED WATER", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 42), anchor="mm")
    lines = [
        ("TODAY'S DISPATCH LINEUP:", (20, 70, 145), 185, True),
        ("•  LEAD: CHILLER #1 & #2  (42.0°F SETPOINT, AUTO VFD)", (30, 38, 48), 255, False),
        ("•  LAG:  CHILLER #3  (ONLINE AT 6,800 TONS)", (30, 38, 48), 315, False),
        ("•  STANDBY: CHILLER #4  (PM TUBE BRUSHED 10/18)", (30, 38, 48), 375, False),
        ("MAINTENANCE & SAFETY NOTES:", (175, 45, 35), 480, True),
        ("•  EAST TOWER CELL #4 VFD BELT INSPECTION — FRIDAY 07:00", (30, 38, 48), 550, False),
        ("•  PPE REQUIRED ON CHILLER FLOOR: HARD HAT, GLASSES, EAR PRO", (30, 38, 48), 610, False),
        ("•  WADE UTILITY PLANT TIE-LINE VALVE V-204: OPEN (AUTO)", (30, 38, 48), 670, False),
        ("EMERGENCY UTILITIES DISPATCH:  (765) 494-9999  •  RADIO CH. 4", (25, 115, 65), 815, True),
    ]
    for txt, col, y, bld in lines:
        d.text((85, y), txt, fill=col, font=fnt(F_BOLD if bld else F_REG, 36 if bld else 32), anchor="lm")
    save_2x(im, "tex_nwcp_ops_board.png")

# 6. tex_nwcp_hv_warning.png — ANSI Danger High Voltage 12,470V Arc Flash Sign
def make_hv_warning():
    W, H = 1200, 800
    im = Image.new("RGBA", (W, H), (245, 245, 242, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(22, 22, 24, 255), width=16)
    d.rectangle((48, 48, W-48, 255), fill=(198, 28, 28, 255))
    d.text((W//2, 152), "DANGER", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 128), anchor="mm")
    d.text((W//2, 365), "HIGH VOLTAGE — 12,470 VOLTS", fill=(20, 20, 22, 255), font=fnt(F_BOLD, 66), anchor="mm")
    d.text((W//2, 475), "ARC FLASH & SHOCK HAZARD", fill=(185, 28, 28, 255), font=fnt(F_BOLD, 56), anchor="mm")
    d.text((W//2, 595), "APPROPRIATE PPE & AUTHORIZED PERSONNEL ONLY", fill=(30, 30, 34, 255), font=fnt(F_BOLD, 40), anchor="mm")
    d.text((W//2, 690), "SWITCHGEAR BUS A/B  •  NWCP MEDIUM VOLTAGE", fill=(65, 68, 72, 255), font=fnt(F_REG, 34), anchor="mm")
    save_2x(im, "tex_nwcp_hv_warning.png")

# 7. tex_nwcp_loto.png — Lockout/Tagout Safety Shadow Board (Vestibule/Workshop)
def make_loto():
    W, H = 1200, 840
    im = Image.new("RGBA", (W, H), (242, 198, 35, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(22, 22, 24, 255), width=14)
    d.rectangle((42, 42, W-42, 175), fill=(22, 22, 24, 255))
    d.text((W//2, 108), "LOCKOUT / TAGOUT STATION", fill=(248, 212, 55, 255), font=fnt(F_BOLD, 68), anchor="mm")
    # Stylized padlocks & hasps drawn crisply
    for i in range(6):
        cx = 165 + i * 174
        d.arc((cx-32, 250, cx+32, 330), 180, 360, fill=(55, 60, 68, 255), width=12)
        d.rounded_rectangle((cx-46, 300, cx+46, 395), radius=10, fill=(205, 32, 32, 255), outline=(24, 24, 24, 255), width=5)
        d.text((cx, 348), f"L{i+1}", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 34), anchor="mm")
    for i in range(4):
        x0 = 110 + i * 255
        d.rectangle((x0, 465, x0+205, 720), fill=(250, 250, 248, 255), outline=(24, 24, 24, 255), width=5)
        d.rectangle((x0+12, 478, x0+193, 540), fill=(205, 32, 32, 255))
        d.text((x0+102, 509), "DO NOT", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 30), anchor="mm")
        d.text((x0+102, 595), "OPERATE", fill=(22, 22, 24, 255), font=fnt(F_BOLD, 30), anchor="mm")
        d.text((x0+102, 660), "NWCP OPS", fill=(75, 78, 82, 255), font=fnt(F_REG, 24), anchor="mm")
    save_2x(im, "tex_nwcp_loto.png")

# 8. tex_nwcp_pipe_legend.png — ANSI Chilled & Condenser Pipe Color Code Legend
def make_pipe_legend():
    W, H = 1280, 800
    im = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(35, 42, 52, 255), width=10)
    d.rectangle((36, 36, W-36, 140), fill=(28, 38, 52, 255))
    d.text((W//2, 88), "NWCP PIPING COLOR CODE  •  ANSI/ASME A13.1", fill=(245, 245, 240, 255), font=fnt(F_BOLD, 44), anchor="mm")
    items = [
        ((28, 108, 198), "CHILLED WATER SUPPLY (CHWS)", "42°F  •  85 PSI"),
        ((55, 182, 212), "CHILLED WATER RETURN (CHWR)", "54°F  •  45 PSI"),
        ((38, 148, 78),  "CONDENSER WATER LOOP (CWS/R)", "85°F / 95°F"),
        ((232, 182, 28), "SAFETY CRANE & CATWALK RAILS", "15-TON HOIST"),
        ((198, 42, 38),  "FIRE PROTECTION STANDPIPE", "125 PSI"),
    ]
    for i, (col, title, sub) in enumerate(items):
        y = 190 + i * 114
        d.rounded_rectangle((70, y, 250, y+76), radius=10, fill=col, outline=(25, 28, 32, 255), width=4)
        d.text((290, y+22), title, fill=(24, 28, 34, 255), font=fnt(F_BOLD, 34), anchor="lm")
        d.text((290, y+60), sub, fill=(85, 92, 102, 255), font=fnt(F_MONO, 26), anchor="lm")
    save_2x(im, "tex_nwcp_pipe_legend.png")

# 9. tex_nwcp_crane_banner.png — Overhead 15-Ton Bridge Crane Girder Stencil (generous horizontal margins!)
def make_crane_banner():
    W, H = 2048, 320
    im = Image.new("RGBA", (W, H), (225, 168, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 24), fill=(24, 24, 24, 255))
    d.rectangle((0, H-24, W, H), fill=(24, 24, 24, 255))
    d.text((W//2, H//2), "CAPACITY 15 TONS   •   NORTHWEST CHILLER PLANT   •   PURDUE UTILITIES", fill=(18, 18, 20, 255), font=fnt(F_BOLD, 42), anchor="mm")
    save_2x(im, "tex_nwcp_crane_banner.png")

# 13. tex_nwcp_flammable.png — OSHA Flammable Liquid Safety Cabinet Hazard Placard
def make_flammable():
    W, H = 960, 480
    im = Image.new("RGBA", (W, H), (235, 188, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), fill=(195, 24, 24, 255), outline=(22, 22, 22, 255), width=12)
    d.text((W//2, 165), "FLAMMABLE", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 118), anchor="mm")
    d.text((W//2, 325), "KEEP FIRE AWAY", fill=(252, 218, 48, 255), font=fnt(F_BOLD, 78), anchor="mm")
    save_2x(im, "tex_nwcp_flammable.png")

# 10. tex_nwcp_door_sign.png — Exterior/Interior Industrial Room Sign ("NORTHWEST CHILLER PLANT / AUTHORIZED PERSONNEL")
def make_door_sign():
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(207, 185, 145, 255), width=12)
    d.text((W//2, 130), "PURDUE UNIVERSITY", fill=(207, 185, 145, 255), font=fnt(F_BOLD, 48), anchor="mm")
    d.text((W//2, 250), "NORTHWEST CHILLER PLANT", fill=(250, 250, 248, 255), font=fnt(F_BOLD, 62), anchor="mm")
    d.text((W//2, 355), "1254 3RD STREET  •  BLDG NWCP", fill=(215, 218, 222, 255), font=fnt(F_BOLD, 42), anchor="mm")
    d.rectangle((140, 445, W-140, 545), fill=(195, 148, 25, 255))
    d.text((W//2, 495), "AUTHORIZED UTILITIES STAFF ONLY", fill=(18, 20, 24, 255), font=fnt(F_BOLD, 38), anchor="mm")
    save_2x(im, "tex_nwcp_door_sign.png")

# 11. tex_nwcp_exit.png — Crisp Illuminated EXIT Sign
def make_exit():
    W, H = 640, 320
    im = Image.new("RGBA", (W, H), (235, 238, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, W-16, H-16), fill=(195, 24, 24, 255), outline=(45, 48, 52, 255), width=12)
    d.text((W//2, H//2), "EXIT", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 168), anchor="mm")
    save_2x(im, "tex_nwcp_exit.png")

# 12. tex_nwcp_blueprint.png — Framed Architectural Section Blueprint of NWCP in Control Room
def make_blueprint():
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (20, 56, 112, 255))
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 60): d.line((gx, 0, gx, H), fill=(32, 72, 132, 255), width=2)
    for gy in range(0, H, 60): d.line((0, gy, W, gy), fill=(32, 72, 132, 255), width=2)
    d.rectangle((36, 36, W-36, H-36), outline=(235, 244, 255, 255), width=8)
    # Cross-section silhouette of NWCP's dual curved barrel-vault roof + clerestory!
    # South High Bay curved roof (left-center)
    pts_s = [(140 + k*24, 420 - int(195 * (1.0 - ((k-18)/22.0)**2))) for k in range(25)]
    d.line(pts_s, fill=(240, 248, 255, 255), width=10)
    d.line((140, 680, 140, pts_s[0][1]), fill=(240, 248, 255, 255), width=8)
    d.line((pts_s[-1][0], 680, pts_s[-1][0], pts_s[-1][1]), fill=(240, 248, 255, 255), width=8)
    # North Lower Curved Wing (right)
    pts_n = [(pts_s[-1][0] + k*24, 420 + int(115 * (k/16.0)**1.4)) for k in range(17)]
    d.line(pts_n, fill=(240, 248, 255, 255), width=10)
    d.line((pts_n[-1][0], 680, pts_n[-1][0], pts_n[-1][1]), fill=(240, 248, 255, 255), width=8)
    d.line((90, 680, 1260, 680), fill=(240, 248, 255, 255), width=10)
    # Chiller & Crane symbols inside
    for cx in (260, 440, 600):
        d.ellipse((cx-46, 565, cx+46, 655), outline=(140, 220, 255, 255), width=6)
    d.line((160, 445, 700, 445), fill=(255, 225, 110, 255), width=7)
    d.text((W//2, 110), "NORTHWEST CHILLER PLANT  •  LONGITUDINAL SECTION A-A", fill=(245, 250, 255, 255), font=fnt(F_BOLD, 42), anchor="mm")
    d.text((W//2, 790), "PURDUE UNIVERSITY FACILITIES  •  SCALE 1/8\" = 1'-0\"  •  SHEET A-301", fill=(200, 225, 250, 255), font=fnt(F_MONO, 32), anchor="mm")
    save_2x(im, "tex_nwcp_blueprint.png")

if __name__ == "__main__":
    make_plaque()
    make_scada_wall()
    make_scada_desk()
    make_chiller_hmi()
    make_ops_board()
    make_hv_warning()
    make_loto()
    make_pipe_legend()
    make_crane_banner()
    make_door_sign()
    make_exit()
    make_blueprint()
    make_flammable()
    print("ALL 13 NWCP TEXTURES GENERATED!")
