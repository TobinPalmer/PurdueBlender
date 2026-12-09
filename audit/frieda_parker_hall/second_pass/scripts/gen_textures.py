"""Generate crisp anti-aliased RGBA signage, menu, tile, and art textures for Frieda Parker Hall.
Loaded and packed into modular/buildings/frieda_parker_hall.blend by build_frieda_parker_hall_second_pass.py.
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

OUT = "audit/frieda_parker_hall/second_pass/textures"
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def fnt(path, sz):
    return ImageFont.truetype(path, sz)

def center_text(draw, text, y, font, fill, w):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text(((w - tw) / 2, y), text, font=font, fill=fill)

# 1. Purdue Monument Sign (1024x512)
im = Image.new("RGBA", (1024, 512), (24, 24, 26, 255))
d = ImageDraw.Draw(im)
d.rectangle([20, 20, 1004, 492], outline=(198, 166, 98, 255), width=8)
d.rectangle([34, 34, 990, 478], outline=(145, 118, 66, 255), width=3)
d.rectangle([80, 132, 944, 138], fill=(198, 166, 98, 255))
center_text(d, "PURDUE UNIVERSITY", 64, fnt(FONT_SERIF, 46), (208, 178, 110, 255), 1024)
center_text(d, "FRIEDA PARKER", 184, fnt(FONT_SERIF, 82), (242, 238, 228, 255), 1024)
center_text(d, "HALL", 290, fnt(FONT_SERIF, 82), (242, 238, 228, 255), 1024)
center_text(d, "401 N. RUSSELL STREET  •  RESIDENCE HALL", 408, fnt(FONT_BOLD, 28), (198, 166, 98, 255), 1024)
im.save(os.path.join(OUT, "tex_monument_sign.png"))

# 2. Chick-fil-A Sign (1024x320 — high contrast for direct sunlight)
im = Image.new("RGBA", (1024, 320), (228, 224, 218, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 28], fill=(178, 12, 28, 255))
d.rectangle([0, 292, 1024, 320], fill=(178, 12, 28, 255))
d.ellipse([54, 62, 246, 254], fill=(178, 12, 28, 255))
d.text((100, 96), "C", font=fnt(FONT_SERIF, 114), fill=(255, 255, 255, 255))
d.text((276, 86), "Chick-fil-A", font=fnt(FONT_SERIF, 118), fill=(178, 12, 28, 255))
d.text((286, 222), "PURDUE UNIVERSITY  •  FRIEDA PARKER HALL", font=fnt(FONT_BOLD, 27), fill=(42, 38, 36, 255))
im.save(os.path.join(OUT, "tex_cfa_sign.png"))

# 3. Chick-fil-A Menu Board (1024x512)
im = Image.new("RGBA", (1024, 512), (28, 26, 26, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 86], fill=(208, 24, 44, 255))
d.text((36, 18), "CHICK-FIL-A  ENTREES & MEALS", font=fnt(FONT_BOLD, 42), fill=(255, 255, 255, 255))
cols = [
    ("CLASSICS", [
        ("Chick-fil-A Chicken Sandwich", "$5.49"),
        ("Spicy Chicken Sandwich", "$5.79"),
        ("Chick-fil-A Deluxe", "$6.29"),
        ("Chick-fil-A Nuggets (8 ct)", "$5.69"),
        ("Chick-fil-A Nuggets (12 ct)", "$7.89"),
        ("Grilled Chicken Club", "$8.49"),
    ]),
    ("SIDES & TREATS", [
        ("Waffle Potato Fries (Med)", "$2.79"),
        ("Mac & Cheese (Med)", "$4.29"),
        ("Fresh Fruit Cup", "$3.99"),
        ("Cookies & Cream Shake", "$4.79"),
        ("Fresh-Squeezed Lemonade", "$2.89"),
        ("Icedream Cone / Cup", "$2.29"),
    ])
]
for ci, (hdr, items) in enumerate(cols):
    x0 = 36 + ci * 500
    d.text((x0, 106), hdr, font=fnt(FONT_BOLD, 30), fill=(248, 198, 72, 255))
    d.line([(x0, 144), (x0 + 456, 144)], fill=(120, 110, 105, 255), width=2)
    for ii, (nm, pr) in enumerate(items):
        yy = 160 + ii * 52
        d.text((x0, yy), nm, font=fnt(FONT_REG, 24), fill=(242, 240, 236, 255))
        d.text((x0 + 370, yy), pr, font=fnt(FONT_BOLD, 24), fill=(248, 212, 110, 255))
im.save(os.path.join(OUT, "tex_cfa_menu.png"))

# 4. Jersey Mike's Sign (1024x320 — high contrast for direct sunlight)
im = Image.new("RGBA", (1024, 320), (226, 230, 236, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 36], fill=(12, 34, 78, 255))
d.rectangle([0, 284, 1024, 320], fill=(176, 18, 28, 255))
center_text(d, "Jersey Mike's", 54, fnt(FONT_SERIF, 104), (12, 34, 78, 255), 1024)
d.rectangle([300, 184, 724, 254], fill=(176, 18, 28, 255))
center_text(d, "SUBS  •  SINCE 1956", 198, fnt(FONT_BOLD, 35), (255, 255, 255, 255), 1024)
im.save(os.path.join(OUT, "tex_jm_sign.png"))

# 5. Jersey Mike's Menu Board (1024x512)
im = Image.new("RGBA", (1024, 512), (22, 34, 56, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 86], fill=(196, 30, 40, 255))
d.text((36, 18), "JERSEY MIKE'S  •  A SUB ABOVE", font=fnt(FONT_BOLD, 42), fill=(255, 255, 255, 255))
jm_cols = [
    ("COLD SUBS (MIKE'S WAY)", [
        ("#13 Original Italian", "$9.45"),
        ("#7 Turkey & Provolone", "$8.95"),
        ("#8 Club Sub", "$9.65"),
        ("#3 Ham & Provolone", "$8.75"),
        ("#14 The Veggie", "$8.45"),
        ("#6 Roast Beef & Prov.", "$9.95"),
    ]),
    ("HOT GRILLED SUBS", [
        ("#17 Famous Philly", "$9.95"),
        ("#43 Chipotle Cheesesteak", "$10.25"),
        ("#16 Chicken Philly", "$9.75"),
        ("#56 Big Kahuna", "$10.65"),
        ("Chips & Fountain Drink", "$3.45"),
        ("Fresh Baked Cookie", "$2.25"),
    ])
]
for ci, (hdr, items) in enumerate(jm_cols):
    x0 = 36 + ci * 500
    d.text((x0, 106), hdr, font=fnt(FONT_BOLD, 28), fill=(246, 212, 118, 255))
    d.line([(x0, 144), (x0 + 456, 144)], fill=(120, 140, 175, 255), width=2)
    for ii, (nm, pr) in enumerate(items):
        yy = 160 + ii * 52
        d.text((x0, yy), nm, font=fnt(FONT_REG, 24), fill=(244, 246, 250, 255))
        d.text((x0 + 365, yy), pr, font=fnt(FONT_BOLD, 24), fill=(250, 215, 110, 255))
im.save(os.path.join(OUT, "tex_jm_menu.png"))

# 6. Blue-and-White Patterned Ceramic Tile Backsplash (G7 back wall! 1024x1024)
im = Image.new("RGBA", (1024, 1024), (236, 240, 244, 255))
d = ImageDraw.Draw(im)
cell = 128
for gx in range(8):
    for gy in range(8):
        cx, cy = gx * cell + cell // 2, gy * cell + cell // 2
        x0, y0 = gx * cell, gy * cell
        # tile border
        d.rectangle([x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2], fill=(238, 242, 246, 255), outline=(190, 200, 210, 255), width=2)
        # outer geometric star / octagon in coastal steel blue
        pts = []
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            r = 52 if k % 2 == 0 else 44
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=(58, 106, 148, 255))
        # inner cream diamond + navy rosette
        d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=(236, 240, 244, 255))
        for k in range(8):
            a = math.radians(k * 45)
            px, py = cx + 20 * math.cos(a), cy + 20 * math.sin(a)
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(38, 76, 116, 255))
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(92, 144, 182, 255))
        # corner quarter-arcs
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            kx, ky = cx + dx * 64, cy + dy * 64
            d.ellipse([kx - 16, ky - 16, kx + 16, ky + 16], fill=(38, 76, 116, 255))
im.save(os.path.join(OUT, "tex_lobby_tile.png"))

# 7. Front Desk Reception Plaque (1024x320)
im = Image.new("RGBA", (1024, 320), (34, 34, 38, 255))
d = ImageDraw.Draw(im)
d.rectangle([16, 16, 1008, 304], outline=(206, 174, 104, 255), width=5)
center_text(d, "PURDUE UNIVERSITY RESIDENCES", 48, fnt(FONT_BOLD, 34), (206, 174, 104, 255), 1024)
center_text(d, "FRIEDA PARKER HALL", 118, fnt(FONT_SERIF, 74), (248, 245, 238, 255), 1024)
center_text(d, "FRONT DESK  •  MAIL & PACKAGES  •  RESIDENT SERVICES", 228, fnt(FONT_BOLD, 24), (186, 194, 200, 255), 1024)
im.save(os.path.join(OUT, "tex_lobby_desk_sign.png"))

# 8. Sky-Lounge Mounted TV Screen (Purdue Arch & Bell Tower Twilight Graphic, 1024x576, matching G9!)
im = Image.new("RGBA", (1024, 576), (26, 62, 118, 255))
d = ImageDraw.Draw(im)
# warm sunset sky gradient
for y in range(380):
    t = y / 380.0
    r = int(28 + t * 182)
    g = int(68 + t * 102)
    b = int(138 - t * 38)
    d.line([(0, y), (1024, y)], fill=(r, g, b, 255))
# brick plaza foreground
d.rectangle([0, 380, 1024, 576], fill=(122, 82, 66, 255))
d.polygon([(140, 576), (360, 380), (664, 380), (884, 576)], fill=(182, 170, 152, 255))
# trees silhouette
for tx in [80, 180, 290, 740, 840, 940]:
    d.ellipse([tx - 75, 260, tx + 75, 400], fill=(32, 68, 42, 255))
# Purdue Gateway Arch brick piers + dark bronze arch
for px in [310, 650]:
    d.rectangle([px, 210, px + 64, 415], fill=(148, 66, 48, 255), outline=(218, 202, 176, 255), width=4)
    d.rectangle([px - 10, 198, px + 74, 216], fill=(222, 210, 188, 255))
d.arc([340, 130, 684, 330], 180, 360, fill=(44, 42, 46, 255), width=22)
d.arc([340, 142, 684, 342], 180, 360, fill=(214, 178, 96, 255), width=6)
center_text(d, "PURDUE UNIVERSITY", 162, fnt(FONT_SERIF, 24), (242, 216, 144, 255), 1024)
# distant Bell Tower silhouette
d.rectangle([496, 220, 528, 380], fill=(156, 74, 52, 255))
d.rectangle([490, 208, 534, 226], fill=(224, 212, 188, 255))
d.polygon([(496, 208), (512, 176), (528, 208)], fill=(68, 72, 78, 255))
center_text(d, "BOILER UP  •  FRIEDA PARKER HALL", 516, fnt(FONT_BOLD, 28), (246, 242, 234, 255), 1024)
im.save(os.path.join(OUT, "tex_tv_purdue_arch.png"))

# 9. Floor Directory Sign (512x640)
im = Image.new("RGBA", (512, 640), (32, 36, 42, 255))
d = ImageDraw.Draw(im)
d.rectangle([16, 16, 496, 624], outline=(204, 172, 102, 255), width=4)
d.rectangle([16, 16, 496, 118], fill=(204, 172, 102, 255))
center_text(d, "FRIEDA PARKER HALL", 34, fnt(FONT_BOLD, 34), (24, 24, 26, 255), 512)
center_text(d, "BUILDING DIRECTORY", 78, fnt(FONT_BOLD, 22), (46, 42, 34, 255), 512)
rows = [
    ("6F", "Sky Lounge & Suites 601-648"),
    ("5F", "Sky Lounge & Suites 501-548"),
    ("4F", "Sky Lounge & Suites 401-448"),
    ("3F", "Sky Lounge & Suites 301-348"),
    ("2F", "Sky Bridge & Suites 201-248"),
    ("1F", "Lobby, Front Desk & Commons"),
    ("1F", "Chick-fil-A  •  Jersey Mike's"),
]
for i, (fl, desc) in enumerate(rows):
    yy = 148 + i * 64
    d.rectangle([38, yy, 108, yy + 44], fill=(204, 172, 102, 255))
    d.text((52, yy + 8), fl, font=fnt(FONT_BOLD, 26), fill=(24, 24, 26, 255))
    d.text((126, yy + 10), desc, font=fnt(FONT_REG, 22), fill=(240, 240, 236, 255))
im.save(os.path.join(OUT, "tex_floor_directory.png"))

print("Generated 9 crisp RGBA textures in", OUT)
