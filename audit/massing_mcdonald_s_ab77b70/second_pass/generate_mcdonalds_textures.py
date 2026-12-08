"""Generate 6 high-resolution TrueType RGBA display & signage textures for Rank 101: McDonald's (605 W. Stadium Ave)."""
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

f_xl = _load_font(46, True)
f_lg = _load_font(34, True)
f_md = _load_font(24, True)
f_sm = _load_font(18, False)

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

# 5. MCD_DiningTV_Tex (640 x 360)
im5 = Image.new("RGBA", (640, 360), (22, 34, 58, 255))
dr5 = ImageDraw.Draw(im5)
dr5.rectangle([0, 0, 640, 270], fill=(32, 56, 98, 255))
dr5.ellipse([240, 42, 400, 202], fill=(208, 178, 124, 255))
dr5.rectangle([210, 184, 430, 270], fill=(24, 28, 38, 255))
dr5.rectangle([0, 270, 640, 326], fill=(196, 26, 26, 255))
dr5.text((20, 282), "BOILERMAKER CAMPUS NEWS | WEST LAFAYETTE", fill=(255, 255, 255, 255), font=f_md)
dr5.rectangle([0, 326, 640, 360], fill=(255, 198, 34, 255))
dr5.text((24, 332), "605 W. STADIUM AVE  -  OPEN DAILY 7:00 AM - 11:00 PM", fill=(20, 20, 24, 255), font=f_sm)
im5.save(os.path.join(OUT_DIR, "MCD_DiningTV_Tex.png"))

# 6. MCD_RestroomSign_Tex (512 x 256)
im6 = Image.new("RGBA", (512, 256), (26, 66, 128, 255))
dr6 = ImageDraw.Draw(im6)
dr6.rounded_rectangle([12, 12, 500, 244], radius=18, outline=(245, 245, 245, 255), width=8)
dr6.text((96, 48), "RESTROOMS", fill=(255, 255, 255, 255), font=f_xl)
dr6.text((116, 140), "MEN   |   WOMEN", fill=(235, 242, 255, 255), font=f_lg)
im6.save(os.path.join(OUT_DIR, "MCD_RestroomSign_Tex.png"))

print("Generated 6 high-res TrueType RGBA textures in", OUT_DIR)
