#!/usr/bin/env python3
"""Generate 7 crisp anti-aliased RGBA textures for Baptist Student Foundation (packed into .blend)."""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path("audit/massing_baptist_student_foundation_c3d8114/second_pass/textures").resolve()
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _load_font(size, bold=True):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _load_serif(size, bold=True):
    for p in [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return _load_font(size, bold=bold)


def make_slat(fname, text, font_sz, base_rgb, phase=0.0):
    im = Image.new("RGBA", (1024, 256), (*base_rgb, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, 256, 2):
        dv = int(12 * math.sin(y * 0.27 + phase) + 7 * math.cos(y * 0.67))
        c = tuple(max(0, min(255, ch + dv)) for ch in base_rgb) + (255,)
        dr.line([(0, y), (1024, y)], fill=c, width=2)
    fnt = _load_serif(font_sz, True)
    # Crisp carved bold dark-charcoal/black lettering with subtle shadow bevel (matches official_sign_entry.jpg!)
    dr.text((514, 131), text, fill=(58, 52, 44, 255), font=fnt, anchor="mm")
    dr.text((512, 128), text, fill=(10, 9, 8, 255), font=fnt, anchor="mm", stroke_width=2, stroke_fill=(10, 9, 8, 255))
    im.save(TEX_DIR / fname)


make_slat("BSF_SignSlat1_Tex.png", "Baptist", 128, (106, 97, 84), 0.0)
make_slat("BSF_SignSlat2_Tex.png", "Student Foundation", 84, (100, 92, 79), 1.1)
make_slat("BSF_SignSlat3_Tex.png", '" Be Found at the Found "', 70, (96, 88, 76), 2.3)

# Blue corner banner
bn = Image.new("RGBA", (512, 640), (24, 82, 134, 255))
db = ImageDraw.Draw(bn)
db.rectangle([14, 14, 498, 626], outline=(232, 194, 72, 255), width=8)
db.text((256, 100), "THE", fill=(242, 245, 248, 255), font=_load_font(54, True), anchor="mm")
db.text((256, 185), "FOUND", fill=(238, 198, 76, 255), font=_load_font(96, True), anchor="mm")
db.line([(68, 255), (444, 255)], fill=(232, 194, 72, 255), width=5)
db.text((256, 325), "Worship. Serve. Grow.", fill=(240, 244, 248, 255), font=_load_font(34, True), anchor="mm")
db.text((256, 420), "BAPTIST STUDENT", fill=(200, 224, 242, 255), font=_load_font(32, True), anchor="mm")
db.text((256, 466), "FOUNDATION", fill=(200, 224, 242, 255), font=_load_font(32, True), anchor="mm")
db.text((256, 550), "SUNDAYS 11:00 AM", fill=(238, 198, 76, 255), font=_load_font(34, True), anchor="mm")
bn.save(TEX_DIR / "BSF_FoundBanner_Tex.png")

# ACE Campus Food Pantry Banner
ace = Image.new("RGBA", (1024, 384), (24, 24, 26, 255))
da = ImageDraw.Draw(ace)
da.rectangle([12, 12, 1012, 372], outline=(206, 184, 136, 255), width=10)
da.rectangle([28, 28, 996, 356], outline=(180, 152, 92, 255), width=3)
da.text((512, 118), "ACE CAMPUS FOOD PANTRY", fill=(218, 192, 128, 255), font=_load_font(56, True), anchor="mm")
da.line([(120, 178), (904, 178)], fill=(206, 184, 136, 255), width=4)
da.text((512, 238), "Serving Purdue Students  •  200 N. Russell St.", fill=(242, 240, 234, 255), font=_load_font(34, False), anchor="mm")
da.text((512, 302), "OPEN TO ALL BOILERMAKERS", fill=(182, 214, 148, 255), font=_load_font(32, True), anchor="mm")
ace.save(TEX_DIR / "BSF_ACE_Sign_Tex.png")

# Entry Lobby Welcome Bulletin Board
bul = Image.new("RGBA", (1024, 640), (168, 126, 82, 255))
du = ImageDraw.Draw(bul)
for y in range(0, 640, 4):
    for x in range(0, 1024, 8):
        if (x * 13 + y * 7) % 19 == 0:
            du.point((x, y), fill=(142, 102, 62, 255))
du.rectangle([36, 28, 988, 128], fill=(22, 68, 108, 255), outline=(235, 200, 90, 255), width=4)
du.text((512, 78), "THE FOUND AT PURDUE  •  WELCOME HOME", fill=(250, 248, 242, 255), font=_load_font(36, True), anchor="mm")
flyers = [
    (54, 158, 340, 590, (248, 246, 238, 255), (26, 78, 122, 255), "SUNDAY WORSHIP", "11:00 AM Sanctuary\nAll Students Welcome\nLunch Follows!"),
    (372, 158, 654, 590, (252, 244, 224, 255), (146, 44, 40, 255), "COFFEEHOUSE", "Lower Level Lounge\nStudy & Free Coffee\nMon-Fri 9AM-9PM"),
    (686, 158, 970, 590, (238, 246, 234, 255), (36, 98, 52, 255), "ACE FOOD PANTRY", "Lower East Wing\nFresh Produce &\nPantry Staples"),
]
for (x0, y0, x1, y1, bgc, hdc, title, body) in flyers:
    du.rectangle([x0, y0, x1, y1], fill=bgc, outline=(190, 185, 175, 255), width=3)
    du.rectangle([x0, y0, x1, y0 + 68], fill=hdc)
    du.ellipse([0.5*(x0+x1)-9, y0+8, 0.5*(x0+x1)+9, y0+26], fill=(210, 42, 38, 255))
    du.text((0.5*(x0+x1), y0 + 44), title, fill=(252, 250, 246, 255), font=_load_font(22, True), anchor="mm")
    for idx, ln in enumerate(body.split("\n")):
        du.text((0.5*(x0+x1), y0 + 135 + idx * 62), ln, fill=(40, 42, 46, 255), font=_load_font(22, False), anchor="mm")
bul.save(TEX_DIR / "BSF_Bulletin_Tex.png")

# B&W Student Community Photo Collage (matches official_int_basement_lounge.jpg!)
col = Image.new("RGBA", (1024, 512), (76, 96, 134, 255))
dc = ImageDraw.Draw(col)
frames = [
    (40, 40, 240, 200), (280, 70, 500, 250), (540, 35, 730, 190), (770, 65, 980, 235),
    (70, 255, 290, 445), (340, 285, 535, 455), (585, 240, 795, 430), (825, 285, 990, 455),
]
for idx, (x0, y0, x1, y1) in enumerate(frames):
    dc.rectangle([x0, y0, x1, y1], fill=(24, 24, 26, 255))
    dc.rectangle([x0+10, y0+10, x1-10, y1-10], fill=(232, 232, 230, 255))
    ix0, iy0, ix1, iy1 = x0 + 18, y0 + 18, x1 - 18, y1 - 18
    dc.rectangle([ix0, iy0, ix1, iy1], fill=(162 + (idx % 3) * 14, 162 + (idx % 3) * 14, 165 + (idx % 3) * 14, 255))
    dc.rectangle([ix0, int(iy0 + 0.58*(iy1-iy0)), ix1, iy1], fill=(78, 78, 82, 255))
    n_ppl = 3 + (idx % 3)
    for k in range(n_ppl):
        cx = int(ix0 + (k + 0.5) * (ix1 - ix0) / n_ppl)
        cy = int(iy0 + 0.42 * (iy1 - iy0) + (k % 2) * 8)
        r = max(8, int((ix1 - ix0) * 0.08))
        dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(42 + k * 16, 42 + k * 16, 44 + k * 16, 255))
        dc.rectangle([cx - r - 3, cy + r, cx + r + 3, iy1], fill=(32 + k * 14, 32 + k * 14, 36 + k * 14, 255))
col.save(TEX_DIR / "BSF_CoffeeGallery_Tex.png")
print("GENERATED 7 BSF RGBA TEXTURES IN:", TEX_DIR)
