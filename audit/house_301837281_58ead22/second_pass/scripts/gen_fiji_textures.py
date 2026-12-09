"""Generate 8 crisp anti-aliased RGBA textures for Phi Gamma Delta (640 N. Russell St., FID 787).
Packed into modular/buildings/massing_house_301837281_58ead22.blend during build.
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

OUT = "audit/massing_house_301837281_58ead22/second_pass/textures"
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def fnt(p, sz):
    return ImageFont.truetype(p, sz)

def center_text(d, text, y, font, fill, w):
    bb = d.textbbox((0, 0), text, font=font)
    d.text(((w - (bb[2] - bb[0])) / 2.0, y), text, font=font, fill=fill)

# 1. High-Relief Carved Indiana Limestone Phi Gamma Delta Crest Shield (512x640)
im = Image.new("RGBA", (512, 640), (192, 180, 158, 255))
d = ImageDraw.Draw(im)
# Deep carved architectural stone molding frame w/ bevel shadow
d.rectangle([10, 10, 502, 630], outline=(76, 68, 56, 255), width=12)
d.rectangle([26, 26, 486, 614], outline=(112, 102, 86, 255), width=5)
d.rectangle([34, 34, 478, 606], outline=(228, 220, 202, 255), width=3)
# Drop-shadow behind carved shield
shield = [(92, 122), (420, 122), (420, 344), (352, 452), (256, 518), (160, 452), (92, 344)]
shield_sh = [(x + 6, y + 8) for x, y in shield]
d.polygon(shield_sh, fill=(96, 86, 72, 255))
d.polygon(shield, fill=(166, 153, 132, 255), outline=(64, 56, 46, 255))
d.line(shield + [shield[0]], fill=(58, 50, 40, 255), width=9)
# Inner recessed shield panel
shield_in = [(112, 140), (400, 140), (400, 336), (338, 434), (256, 492), (174, 434), (112, 336)]
d.polygon(shield_in, fill=(144, 132, 112, 255), outline=(88, 78, 64, 255))
# Bold carved chevron + shadow
chev = [(126, 266), (256, 190), (386, 266), (386, 308), (256, 232), (126, 308)]
d.polygon([(x + 4, y + 5) for x, y in chev], fill=(64, 56, 46, 255))
d.polygon(chev, fill=(214, 204, 184, 255), outline=(72, 64, 52, 255))
# Crisp carved 5-point star at top crest
cx, cy = 256, 74
star = []
for k in range(10):
    a = math.radians(k * 36 - 90)
    r = 34 if k % 2 == 0 else 14
    star.append((cx + r * math.cos(a), cy + r * math.sin(a)))
d.polygon([(x + 4, y + 4) for x, y in star], fill=(78, 70, 58, 255))
d.polygon(star, fill=(238, 232, 216, 255), outline=(68, 60, 48, 255))
# Deeply incised Greek letters Φ Γ Δ & chapter inscription
center_text(d, "Φ Γ Δ", 322, fnt(FONT_SERIF, 82), (46, 40, 32, 255), 512)
center_text(d, "Φ Γ Δ", 320, fnt(FONT_SERIF, 82), (56, 48, 38, 255), 512)
center_text(d, "LAMBDA IOTA • 1902", 542, fnt(FONT_BOLD, 30), (54, 46, 38, 255), 512)
im.save(os.path.join(OUT, "tex_fiji_crest_stone.png"))

# 2. Royal Purple & Silver Ceremonial Chapter Banner (1024x512)
im = Image.new("RGBA", (1024, 512), (66, 24, 98, 255))
d = ImageDraw.Draw(im)
d.rectangle([20, 20, 1004, 492], outline=(228, 224, 232, 255), width=8)
d.rectangle([38, 38, 986, 474], outline=(198, 172, 104, 255), width=3)
# White 5-point FIJI star
cx, cy = 512, 106
star = [(cx + (38 if k % 2 == 0 else 15) * math.cos(math.radians(k * 36 - 90)),
         cy + (38 if k % 2 == 0 else 15) * math.sin(math.radians(k * 36 - 90))) for k in range(10)]
d.polygon(star, fill=(246, 244, 248, 255))
center_text(d, "PHI GAMMA DELTA", 168, fnt(FONT_SERIF, 72), (248, 246, 250, 255), 1024)
d.rectangle([180, 268, 844, 274], fill=(208, 182, 114, 255))
center_text(d, "LAMBDA IOTA CHAPTER  •  PURDUE UNIVERSITY", 298, fnt(FONT_BOLD, 30), (222, 202, 142, 255), 1024)
center_text(d, "ESTABLISHED 1902  •  640 N. RUSSELL STREET", 364, fnt(FONT_BOLD, 26), (230, 226, 238, 255), 1024)
im.save(os.path.join(OUT, "tex_fiji_chapter_banner.png"))

# 3. Framed Brother Composite Photo Grid (1024x640)
im = Image.new("RGBA", (1024, 640), (34, 28, 36, 255))
d = ImageDraw.Draw(im)
d.rectangle([18, 18, 1006, 622], outline=(204, 176, 108, 255), width=5)
center_text(d, "PHI GAMMA DELTA  •  LAMBDA IOTA  •  PURDUE 2025–2026", 34, fnt(FONT_SERIF, 28), (232, 212, 152, 255), 1024)
cols, rows = 10, 5
for r in range(rows):
    for c in range(cols):
        x0 = 62 + c * 92
        y0 = 96 + r * 98
        d.rectangle([x0, y0, x0 + 68, y0 + 82], fill=(224, 220, 214, 255), outline=(146, 134, 112, 255), width=2)
        # stylized portrait head & jacket
        tone = (188 - (r * 7 + c * 5) % 45, 152 - (r * 5 + c * 4) % 35, 128 - (r * 4 + c * 3) % 30, 255)
        suit = (42, 34, 58, 255) if (r + c) % 2 == 0 else (30, 40, 56, 255)
        d.rectangle([x0 + 8, y0 + 50, x0 + 60, y0 + 80], fill=suit)
        d.ellipse([x0 + 21, y0 + 16, x0 + 47, y0 + 48], fill=tone)
        d.polygon([(x0 + 30, y0 + 50), (x0 + 38, y0 + 50), (x0 + 34, y0 + 66)], fill=(96, 36, 138, 255))
im.save(os.path.join(OUT, "tex_fiji_composite.png"))

# 4. Dark Bronze & Gold Entry Plaque (1024x420)
im = Image.new("RGBA", (1024, 420), (32, 28, 24, 255))
d = ImageDraw.Draw(im)
d.rectangle([16, 16, 1008, 404], outline=(206, 174, 102, 255), width=8)
d.rectangle([32, 32, 992, 388], outline=(156, 128, 70, 255), width=3)
center_text(d, "PHI GAMMA DELTA", 62, fnt(FONT_SERIF, 74), (228, 198, 122, 255), 1024)
d.rectangle([140, 168, 884, 174], fill=(206, 174, 102, 255))
center_text(d, "LAMBDA IOTA CHAPTER  •  EST. 1902", 204, fnt(FONT_BOLD, 34), (242, 236, 224, 255), 1024)
center_text(d, "640 N. RUSSELL STREET  •  LYLES ADDITION 2026", 282, fnt(FONT_BOLD, 28), (196, 170, 112, 255), 1024)
im.save(os.path.join(OUT, "tex_fiji_monument.png"))

# 5. Framed Purdue Bell Tower Campus Artwork (1024x640)
im = Image.new("RGBA", (1024, 640), (168, 194, 218, 255))
d = ImageDraw.Draw(im)
for yy in range(380):
    t = yy / 380.0
    col = (int(120 + 115 * t), int(158 + 68 * t), int(206 - 26 * t), 255)
    d.line([(0, yy), (1024, yy)], fill=col)
d.rectangle([0, 380, 1024, 640], fill=(82, 116, 70, 255))
d.polygon([(380, 640), (468, 410), (556, 410), (644, 640)], fill=(192, 180, 164, 255))
# Bell Tower shaft & spire
d.rectangle([470, 148, 554, 420], fill=(156, 66, 48, 255))
d.rectangle([464, 136, 560, 154], fill=(216, 206, 188, 255))
d.rectangle([476, 98, 548, 136], fill=(42, 46, 52, 255))
d.ellipse([488, 164, 536, 212], fill=(238, 234, 222, 255), outline=(60, 50, 42, 255), width=3)
d.polygon([(476, 98), (512, 34), (548, 98)], fill=(54, 66, 74, 255))
# Trees flanking walkway
for tx, r in [(140, 86), (260, 74), (360, 56), (664, 58), (770, 78), (890, 90)]:
    d.ellipse([tx - r, 330 - r, tx + r, 330 + r], fill=(48, 86, 42, 255))
im.save(os.path.join(OUT, "tex_fiji_purdue_art.png"))

# 6. Live Sports TV Broadcast Screen (1024x576)
im = Image.new("RGBA", (1024, 576), (18, 22, 32, 255))
d = ImageDraw.Draw(im)
# Mackey Arena hardwood court perspective
d.rectangle([0, 0, 1024, 210], fill=(24, 26, 36, 255))
d.polygon([(40, 576), (220, 220), (804, 220), (984, 576)], fill=(196, 150, 92, 255))
d.polygon([(350, 576), (410, 290), (614, 290), (674, 576)], fill=(28, 26, 24, 255), outline=(212, 174, 88, 255))
d.ellipse([438, 290, 586, 386], outline=(212, 174, 88, 255), width=6)
# Scoreboard banner
d.rectangle([60, 474, 964, 548], fill=(16, 16, 20, 235), outline=(206, 172, 92, 255), width=3)
d.rectangle([72, 484, 340, 538], fill=(206, 172, 92, 255))
d.text((92, 494), "PURDUE   78", font=fnt(FONT_BOLD, 32), fill=(18, 18, 20, 255))
d.rectangle([360, 484, 628, 538], fill=(148, 24, 32, 255))
d.text((380, 494), "INDIANA  61", font=fnt(FONT_BOLD, 32), fill=(250, 250, 250, 255))
d.text((662, 496), "2ND  •  04:12  •  BIG", font=fnt(FONT_BOLD, 26), fill=(238, 234, 222, 255))
im.save(os.path.join(OUT, "tex_fiji_tv_game.png"))

# 7. Woven Oriental Medallion Rug (1024x1024)
im = Image.new("RGBA", (1024, 1024), (78, 30, 52, 255))
d = ImageDraw.Draw(im)
d.rectangle([28, 28, 996, 996], outline=(198, 170, 114, 255), width=18)
d.rectangle([64, 64, 960, 960], fill=(54, 26, 62, 255), outline=(222, 206, 172, 255), width=10)
d.rectangle([104, 104, 920, 920], fill=(96, 36, 48, 255), outline=(198, 170, 114, 255), width=6)
# Corner ornaments
for x, y in [(140, 140), (884, 140), (884, 884), (140, 884)]:
    d.ellipse([x - 52, y - 52, x + 52, y + 52], fill=(42, 48, 72, 255), outline=(214, 188, 128, 255), width=4)
# Center diamond medallion
med = [(512, 220), (770, 512), (512, 804), (254, 512)]
d.polygon(med, fill=(44, 32, 68, 255), outline=(218, 194, 134, 255))
d.line(med + [med[0]], fill=(218, 194, 134, 255), width=8)
inner = [(512, 340), (650, 512), (512, 684), (374, 512)]
d.polygon(inner, fill=(198, 172, 118, 255), outline=(56, 28, 66, 255))
d.ellipse([462, 462, 562, 562], fill=(82, 30, 52, 255), outline=(232, 220, 192, 255), width=5)
im.save(os.path.join(OUT, "tex_fiji_rug.png"))

# 8. Crowder Study Room Schedule Whiteboard (1024x512)
im = Image.new("RGBA", (1024, 512), (242, 244, 246, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 72], fill=(64, 26, 94, 255))
d.text((34, 16), "CROWDER STUDY ROOM  •  ACADEMIC SCHEDULE", font=fnt(FONT_BOLD, 34), fill=(246, 244, 248, 255))
lines = [
    ("MON 19:00", "Chapter Executive Meeting & Academic Review"),
    ("TUE 18:30", "ME 200 / ECE 20001 Study Group (Table A)"),
    ("WED 20:00", "CS 240 / MA 261 Exam Prep Session"),
    ("THU 19:00", "Alumni Mentorship & Resume Workshop"),
    ("SAT 10:00", "Lyles Addition Dedication & Open House"),
]
for i, (tm, txt) in enumerate(lines):
    yy = 104 + i * 74
    d.line([(34, yy + 56), (990, yy + 56)], fill=(208, 212, 218, 255), width=2)
    d.text((40, yy + 8), tm, font=fnt(FONT_BOLD, 28), fill=(78, 34, 114, 255))
    d.text((240, yy + 8), txt, font=fnt(FONT_REG, 28), fill=(38, 42, 48, 255))
im.save(os.path.join(OUT, "tex_fiji_whiteboard.png"))

print("Generated 8 FIJI RGBA textures in", OUT)
