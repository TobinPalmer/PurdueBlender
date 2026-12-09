"""Generate 9 high-resolution TrueType RGBA display & signage textures for Rank 101: McDonald's (605 W. Stadium Ave)."""
import os, math
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "massing_mcdonald_s_ab77b70", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)

def _load_font(size: int, bold: bool = True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def _draw_golden_arches(dr: ImageDraw.ImageDraw, cx: int, cy: int, w: int, h: int, color=(255, 199, 44, 255), stroke: int = 8):
    pts_l, pts_r = [], []
    hw = w * 0.25
    for k in range(25):
        t = k / 24.0
        ang = math.pi * t
        pts_l.append((cx - hw - hw * math.cos(ang), cy + h * 0.5 - h * math.sin(ang)))
        pts_r.append((cx + hw - hw * math.cos(ang), cy + h * 0.5 - h * math.sin(ang)))
    dr.line(pts_l, fill=color, width=stroke, joint="curve")
    dr.line(pts_r, fill=color, width=stroke, joint="curve")

f_xxl = _load_font(64, True)
f_xl  = _load_font(46, True)
f_lg  = _load_font(34, True)
f_md  = _load_font(24, True)
f_sm  = _load_font(18, False)
f_xs  = _load_font(15, True)

# 1. MCD_MenuBoard_Tex (1536 x 384)
im = Image.new("RGBA", (1536, 384), (18, 20, 24, 255))
dr = ImageDraw.Draw(im)
panels = [
    ("EXTRA VALUE MEALS", (218, 41, 28, 255), [
        ("1  Big Mac Meal", "$9.49"), ("2  Quarter Pounder w/ Cheese", "$9.79"),
        ("3  Double QPC Meal", "$11.29"), ("4  McCrispy Chicken Meal", "$9.29"),
        ("5  Spicy McCrispy Meal", "$9.49"), ("6  10 pc. McNuggets Meal", "$9.89"),
        ("7  Filet-O-Fish Meal", "$8.99"), ("8  2 Cheeseburger Meal", "$8.49"),
    ]),
    ("BURGERS & CHICKEN", (255, 188, 13, 255), [
        ("Big Mac", "$5.79"), ("Quarter Pounder", "$5.99"),
        ("McDouble", "$3.29"), ("McChicken", "$2.79"),
        ("Crispy Chicken Sandwich", "$5.49"), ("20 pc. McNuggets", "$8.49"),
        ("Double Cheeseburger", "$3.69"), ("World Famous Fries (M)", "$3.19"),
    ]),
    ("McCAFÉ & BEVERAGES", (92, 54, 34, 255), [
        ("Iced Caramel Macchiato", "$4.29"), ("Mocha Frappé", "$4.19"),
        ("Caramel Frappé", "$4.19"), ("Premium Roast Coffee", "$1.79"),
        ("Iced Coffee (Vanilla)", "$2.69"), ("Strawberry Banana Smoothie", "$3.99"),
        ("Coca-Cola / Sprite (L)", "$1.69"), ("Sweet / Unsweet Iced Tea", "$1.69"),
    ]),
    ("SWEETS & HAPPY MEAL", (32, 112, 74, 255), [
        ("OREO McFlurry", "$4.19"), ("M&M'S McFlurry", "$4.19"),
        ("Hot Fudge Sundae", "$2.89"), ("Vanilla Soft Serve Cone", "$1.89"),
        ("Baked Apple Pie", "$1.79"), ("Chocolate Chip Cookie", "$1.49"),
        ("Hamburger Happy Meal", "$5.49"), ("4 pc. Nuggets Happy Meal", "$5.79"),
    ]),
]
for idx, (title, hdr_col, items) in enumerate(panels):
    x0 = idx * 384 + 8; x1 = (idx + 1) * 384 - 8
    dr.rectangle([x0, 8, x1, 376], fill=(28, 31, 36, 255), outline=(65, 70, 78, 255), width=2)
    dr.rectangle([x0, 8, x1, 66], fill=hdr_col)
    tcol = (20, 20, 20, 255) if hdr_col[0] > 230 and hdr_col[1] > 160 else (255, 255, 255, 255)
    dr.text((x0 + 16, 22), title, fill=tcol, font=f_md)
    for j, (nm, pr) in enumerate(items):
        yy = 82 + j * 35
        if j % 2 == 1:
            dr.rectangle([x0 + 6, yy - 3, x1 - 6, yy + 28], fill=(36, 40, 46, 255))
        dr.text((x0 + 14, yy), nm, fill=(242, 242, 240, 255), font=f_sm)
        dr.text((x1 - 78, yy), pr, fill=(255, 205, 52, 255), font=f_sm)
im.save(os.path.join(OUT_DIR, "MCD_MenuBoard_Tex.png"))

# 2. MCD_DriveThruMenu_Tex (1024 x 512)
im2 = Image.new("RGBA", (1024, 512), (20, 22, 26, 255))
dr2 = ImageDraw.Draw(im2)
dr2.rectangle([0, 0, 1024, 86], fill=(218, 41, 28, 255))
_draw_golden_arches(dr2, 74, 44, 72, 54, stroke=9)
dr2.text((134, 20), "DRIVE-THRU MENU   |   ORDER HERE", fill=(255, 255, 255, 255), font=f_lg)
cols_dt = [
    ("COMBO MEALS", 20, [
        ("1  Big Mac", "$9.49"), ("2  Quarter Pounder", "$9.79"), ("3  Double QPC", "$11.29"),
        ("4  McCrispy", "$9.29"), ("5  Spicy McCrispy", "$9.49"), ("6  10pc McNuggets", "$9.89"),
        ("7  Filet-O-Fish", "$8.99"), ("8  2 Cheeseburgers", "$8.49"),
    ]),
    ("McCAFÉ & SWEETS", 525, [
        ("Iced Caramel Macchiato", "$4.29"), ("Mocha / Caramel Frappé", "$4.19"),
        ("Premium Roast Coffee", "$1.79"), ("Iced Coffee", "$2.69"),
        ("OREO McFlurry", "$4.19"), ("Hot Fudge Sundae", "$2.89"),
        ("World Famous Fries", "$3.19"), ("Happy Meal (4pc/Ham)", "$5.49"),
    ]),
]
for title, x0, rows in cols_dt:
    dr2.rectangle([x0, 102, x0 + 480, 148], fill=(255, 194, 24, 255))
    dr2.text((x0 + 16, 112), title, fill=(22, 20, 18, 255), font=f_md)
    for j, (nm, pr) in enumerate(rows):
        yy = 160 + j * 41
        dr2.rectangle([x0, yy, x0 + 480, yy + 36], fill=(32, 35, 42, 255) if j % 2 == 0 else (26, 28, 34, 255))
        dr2.text((x0 + 14, yy + 6), nm, fill=(245, 245, 245, 255), font=f_md)
        dr2.text((x0 + 392, yy + 6), pr, fill=(255, 204, 48, 255), font=f_md)
im2.save(os.path.join(OUT_DIR, "MCD_DriveThruMenu_Tex.png"))

# 3. MCD_KioskUI_Tex (512 x 896)
im3 = Image.new("RGBA", (512, 896), (250, 249, 246, 255))
dr3 = ImageDraw.Draw(im3)
dr3.rectangle([0, 0, 512, 160], fill=(34, 34, 38, 255))
_draw_golden_arches(dr3, 256, 78, 128, 92, stroke=14)
dr3.rectangle([0, 160, 512, 236], fill=(255, 194, 24, 255))
dr3.text((78, 178), "ORDER & PAY HERE", fill=(24, 22, 20, 255), font=f_lg)
tiles = [
    ("BURGERS", (218, 41, 28, 255)), ("CHICKEN", (232, 130, 24, 255)),
    ("McCAFÉ", (105, 62, 36, 255)), ("FRIES & SIDES", (245, 182, 22, 255)),
    ("SWEETS", (72, 134, 186, 255)), ("HAPPY MEAL", (42, 136, 76, 255)),
]
for idx, (lbl, col) in enumerate(tiles):
    r, c = divmod(idx, 2)
    tx0 = 28 + c * 234; ty0 = 266 + r * 156
    dr3.rounded_rectangle([tx0, ty0, tx0 + 216, ty0 + 136], radius=14, fill=col)
    dr3.ellipse([tx0 + 68, ty0 + 20, tx0 + 148, ty0 + 88], fill=(255, 248, 232, 225))
    dr3.text((tx0 + 22, ty0 + 96), lbl, fill=(255, 255, 255, 255), font=f_md)
dr3.rounded_rectangle([38, 756, 474, 856], radius=18, fill=(38, 128, 66, 255))
dr3.text((100, 784), "TOUCH TO START", fill=(255, 255, 255, 255), font=f_lg)
im3.save(os.path.join(OUT_DIR, "MCD_KioskUI_Tex.png"))

# 4. MCD_PickupScreen_Tex (512 x 320)
im4 = Image.new("RGBA", (512, 320), (242, 244, 246, 255))
dr4 = ImageDraw.Draw(im4)
dr4.rectangle([0, 0, 512, 68], fill=(32, 34, 38, 255))
dr4.text((126, 14), "PICK UP HERE", fill=(255, 204, 42, 255), font=f_lg)
dr4.rectangle([16, 84, 248, 304], fill=(255, 255, 255, 255), outline=(200, 204, 210, 255), width=2)
dr4.rectangle([264, 84, 496, 304], fill=(255, 255, 255, 255), outline=(200, 204, 210, 255), width=2)
dr4.rectangle([16, 84, 248, 128], fill=(110, 114, 120, 255))
dr4.rectangle([264, 84, 496, 128], fill=(38, 134, 72, 255))
dr4.text((54, 94), "PREPARING", fill=(255, 255, 255, 255), font=f_md)
dr4.text((294, 94), "NOW SERVING", fill=(255, 255, 255, 255), font=f_md)
for j, num in enumerate(["114", "115", "116"]):
    dr4.text((88, 144 + j * 50), num, fill=(44, 46, 52, 255), font=f_xl)
for j, num in enumerate(["109", "111", "112"]):
    dr4.text((336, 144 + j * 50), num, fill=(28, 118, 60, 255), font=f_xl)
im4.save(os.path.join(OUT_DIR, "MCD_PickupScreen_Tex.png"))

# 5. MCD_DiningTV_Tex (640 x 360) — Upgraded Purdue Sports & Campus Broadcast Graphic!
im5 = Image.new("RGBA", (640, 360), (16, 22, 34, 255))
dr5 = ImageDraw.Draw(im5)
# Studio broadcast gradient bands
for y in range(268):
    r = int(18 + 26 * (y / 268.0))
    g = int(28 + 38 * (y / 268.0))
    b = int(56 + 44 * (y / 268.0))
    dr5.line([(0, y), (640, y)], fill=(r, g, b, 255))
# Diagonal gold broadcast accent stripe
dr5.polygon([(0, 0), (140, 0), (75, 268), (0, 268)], fill=(207, 158, 56, 255))
dr5.polygon([(140, 0), (156, 0), (91, 268), (75, 268)], fill=(255, 212, 82, 255))
# LIVE broadcast bug top-left
dr5.rounded_rectangle([18, 16, 108, 50], radius=6, fill=(210, 26, 26, 255))
dr5.ellipse([28, 27, 40, 39], fill=(255, 255, 255, 255))
dr5.text((48, 22), "LIVE", fill=(255, 255, 255, 255), font=f_md)
# Left Weather & Campus Card
dr5.rounded_rectangle([18, 68, 250, 248], radius=12, fill=(18, 22, 30, 235), outline=(207, 158, 56, 255), width=3)
dr5.text((34, 80), "WEST LAFAYETTE", fill=(255, 206, 62, 255), font=f_xs)
dr5.text((34, 106), "72°F", fill=(255, 255, 255, 255), font=f_xl)
dr5.text((156, 118), "SUNNY", fill=(255, 212, 88, 255), font=f_sm)
dr5.line([(32, 168), (236, 168)], fill=(70, 82, 100, 255), width=2)
dr5.text((34, 178), "WIND: SW 8 MPH", fill=(215, 224, 236, 255), font=f_xs)
dr5.text((34, 204), "GAME DAY: 7:00 PM", fill=(255, 212, 88, 255), font=f_xs)
# Right Sports Scoreboard & Bell Tower Graphic Card
dr5.rounded_rectangle([268, 22, 620, 248], radius=12, fill=(20, 26, 38, 240), outline=(92, 118, 158, 255), width=2)
dr5.rectangle([268, 22, 620, 62], fill=(30, 42, 66, 255))
dr5.text((284, 30), "BOILERMAKER SPORTS DESK", fill=(255, 208, 66, 255), font=f_md)
# Score boxes
dr5.rounded_rectangle([286, 78, 602, 140], radius=8, fill=(34, 38, 48, 255), outline=(207, 158, 56, 255), width=2)
dr5.text((302, 92), "PURDUE", fill=(255, 208, 66, 255), font=f_lg)
dr5.text((530, 92), "84", fill=(255, 255, 255, 255), font=f_lg)
dr5.rounded_rectangle([286, 152, 602, 214], radius=8, fill=(28, 34, 44, 255), outline=(80, 90, 105, 255), width=2)
dr5.text((302, 166), "INDIANA", fill=(224, 228, 235, 255), font=f_lg)
dr5.text((530, 166), "68", fill=(200, 206, 215, 255), font=f_lg)
dr5.text((302, 222), "FINAL  |  MACKEY ARENA  |  BIG TEN", fill=(165, 185, 210, 255), font=f_xs)
# Lower-third banner & gold ticker
dr5.rectangle([0, 268, 640, 324], fill=(196, 26, 26, 255))
dr5.text((20, 280), "BOILERMAKER CAMPUS NEWS | WEST LAFAYETTE", fill=(255, 255, 255, 255), font=f_md)
dr5.rectangle([0, 324, 640, 360], fill=(255, 198, 34, 255))
dr5.text((24, 331), "605 W. STADIUM AVE  -  OPEN DAILY 7:00 AM - 11:00 PM", fill=(20, 20, 24, 255), font=f_sm)
im5.save(os.path.join(OUT_DIR, "MCD_DiningTV_Tex.png"))

# 6. MCD_RestroomSign_Tex (512 x 256)
im6 = Image.new("RGBA", (512, 256), (26, 66, 128, 255))
dr6 = ImageDraw.Draw(im6)
dr6.rounded_rectangle([12, 12, 500, 244], radius=18, outline=(245, 245, 245, 255), width=8)
dr6.text((96, 48), "RESTROOMS", fill=(255, 255, 255, 255), font=f_xl)
dr6.text((116, 140), "MEN   |   WOMEN", fill=(235, 242, 255, 255), font=f_lg)
im6.save(os.path.join(OUT_DIR, "MCD_RestroomSign_Tex.png"))

# 7. MCD_KVSOrder_Tex (640 x 384) — Dedicated Kitchen Video System (HLZ KVS) Order Monitor!
im7 = Image.new("RGBA", (640, 384), (16, 19, 24, 255))
dr7 = ImageDraw.Draw(im7)
dr7.rectangle([0, 0, 640, 48], fill=(28, 34, 46, 255))
dr7.text((16, 11), "KVS-1  HLZ INITIATOR / ASSEMBLER", fill=(255, 206, 48, 255), font=f_md)
dr7.text((495, 14), "AVG: 0:46", fill=(90, 232, 128, 255), font=f_sm)
orders = [
    ("DT-1  #412", "0:42", (42, 142, 76, 255), ["1  BIG MAC", "   NO PICKLES", "1  M FRIES", "1  L COKE"]),
    ("FC-2  #114", "0:28", (38, 108, 178, 255), ["1  QPC CHEESE", "1  10PC NUGG", "   BBQ + RANCH", "1  SWT TEA"]),
    ("DT-2  #413", "1:05", (214, 116, 24, 255), ["2  McCRISPY", "1  HAPPY MEAL", "   4PC / APPLE", "1  M SPRITE"]),
    ("MOB   #209", "0:19", (128, 62, 168, 255), ["1  DBL QPC", "1  ICED CARAMEL", "2  APPLE PIE", "1  M FRIES"]),
]
for idx, (hdr, tm, hcol, lines) in enumerate(orders):
    r, c = divmod(idx, 2)
    x0 = 12 + c * 314; y0 = 58 + r * 158
    dr7.rectangle([x0, y0, x0 + 302, y0 + 148], fill=(28, 32, 40, 255), outline=(72, 82, 98, 255), width=2)
    dr7.rectangle([x0, y0, x0 + 302, y0 + 34], fill=hcol)
    dr7.text((x0 + 10, y0 + 6), hdr, fill=(255, 255, 255, 255), font=f_sm)
    dr7.text((x0 + 242, y0 + 6), tm, fill=(255, 246, 170, 255), font=f_sm)
    for k, ln in enumerate(lines):
        col_ln = (255, 198, 72, 255) if ln.startswith("   ") else (238, 242, 246, 255)
        dr7.text((x0 + 12, y0 + 42 + k * 25), ln, fill=col_ln, font=f_xs)
im7.save(os.path.join(OUT_DIR, "MCD_KVSOrder_Tex.png"))

# 8. MCD_ClearanceSign_Tex (768 x 160) — Crisp Centered NW Drive-Thru 'CLEARANCE 9'-0"' Gantry Bar!
im8 = Image.new("RGBA", (768, 160), (226, 152, 6, 255))
dr8 = ImageDraw.Draw(im8)
# Black diagonal hazard stripes on both ends
for sx in (-40, 0, 40):
    dr8.polygon([(sx, 160), (sx + 26, 160), (sx + 66, 0), (sx + 40, 0)], fill=(18, 18, 20, 255))
for sx in (660, 700, 740):
    dr8.polygon([(sx, 160), (sx + 26, 160), (sx + 66, 0), (sx + 40, 0)], fill=(18, 18, 20, 255))
dr8.rectangle([96, 10, 672, 150], fill=(226, 152, 6, 255), outline=(18, 18, 20, 255), width=6)
f_clr = _load_font(50, True)
txt_clr = "CLEARANCE  9'-0\""
bb = dr8.textbbox((0, 0), txt_clr, font=f_clr)
tw, th = bb[2] - bb[0], bb[3] - bb[1]
dr8.text((384 - tw // 2, 80 - th // 2 - bb[1]), txt_clr, fill=(16, 16, 18, 255), font=f_clr)
im8.save(os.path.join(OUT_DIR, "MCD_ClearanceSign_Tex.png"))

# 9. MCD_WetFloor_Tex (256 x 384) — Caution Wet Floor A-Frame Graphic!
im9 = Image.new("RGBA", (256, 384), (240, 182, 16, 255))
dr9 = ImageDraw.Draw(im9)
dr9.rectangle([10, 10, 246, 374], outline=(24, 24, 24, 255), width=5)
dr9.rectangle([18, 22, 238, 86], fill=(20, 20, 22, 255))
dr9.text((40, 36), "CAUTION", fill=(255, 204, 28, 255), font=f_lg)
# Red warning triangle + stick-figure slip icon
dr9.polygon([(128, 106), (48, 244), (208, 244)], fill=(212, 34, 24, 255), outline=(20, 20, 20, 255))
dr9.polygon([(128, 128), (68, 232), (188, 232)], fill=(255, 245, 210, 255))
dr9.ellipse([120, 150, 138, 168], fill=(22, 22, 24, 255))
dr9.line([(128, 170), (118, 202), (144, 216)], fill=(22, 22, 24, 255), width=6)
dr9.line([(122, 184), (104, 198)], fill=(22, 22, 24, 255), width=5)
dr9.line([(118, 202), (96, 222)], fill=(22, 22, 24, 255), width=5)
dr9.text((34, 266), "WET FLOOR", fill=(18, 18, 20, 255), font=f_lg)
dr9.text((54, 318), "PISO MOJADO", fill=(45, 40, 36, 255), font=f_md)
im9.save(os.path.join(OUT_DIR, "MCD_WetFloor_Tex.png"))

# 10. MCD_ScheduleBoard_Tex (640 x 448) — Manager's Office Crew Shift Schedule Whiteboard!
im10 = Image.new("RGBA", (640, 448), (246, 247, 249, 255))
dr10 = ImageDraw.Draw(im10)
dr10.rectangle([0, 0, 640, 56], fill=(32, 42, 58, 255))
dr10.text((20, 14), "STORE #1570  —  WEEKLY CREW SCHEDULE", fill=(255, 206, 48, 255), font=f_md)
days = ["CREW", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
col_x = [16, 134, 216, 298, 380, 462, 544, 624]
dr10.rectangle([16, 68, 624, 102], fill=(222, 228, 236, 255))
for i, d in enumerate(days):
    dr10.text((col_x[i] + 8, 76), d, fill=(28, 32, 38, 255), font=f_xs)
crew_rows = [
    ("M. CHEN",  ["7-3", "7-3", "OFF", "7-3", "7-3", "8-4"]),
    ("J. PATEL", ["7-3", "OFF", "7-3", "7-3", "3-11", "3-11"]),
    ("A. SMITH", ["3-11", "3-11", "3-11", "OFF", "7-3", "7-3"]),
    ("K. LOPEZ", ["11-7", "11-7", "11-7", "11-7", "OFF", "11-7"]),
    ("D. KIM",   ["OFF", "3-11", "3-11", "3-11", "3-11", "OFF"]),
    ("R. DAVIS", ["7-3", "7-3", "OFF", "3-11", "11-7", "11-7"]),
]
for r_i, (nm, shifts) in enumerate(crew_rows):
    y0 = 104 + r_i * 44
    dr10.rectangle([16, y0, 624, y0 + 44], fill=(252, 253, 255, 255) if r_i % 2 == 0 else (240, 243, 248, 255), outline=(196, 202, 210, 255))
    dr10.text((24, y0 + 13), nm, fill=(24, 28, 36, 255), font=f_xs)
    for c_i, sh in enumerate(shifts):
        cx0 = col_x[c_i + 1]
        dr10.line([(cx0, 68), (cx0, 368)], fill=(196, 202, 210, 255), width=1)
        col_s = (175, 42, 42, 255) if sh == "OFF" else ((24, 112, 62, 255) if sh.startswith("7") else (30, 82, 152, 255))
        dr10.text((cx0 + 12, y0 + 13), sh, fill=col_s, font=f_xs)
dr10.rounded_rectangle([16, 382, 624, 434], radius=8, fill=(255, 244, 214, 255), outline=(218, 162, 34, 255), width=2)
dr10.text((32, 398), "DAILY TARGETS:   DT AVG < 90 SEC   |   FOOD SAFETY CHECK 2:00 PM", fill=(48, 34, 14, 255), font=f_xs)
im10.save(os.path.join(OUT_DIR, "MCD_ScheduleBoard_Tex.png"))

print("Generated 10 high-res TrueType RGBA textures in", OUT_DIR)
