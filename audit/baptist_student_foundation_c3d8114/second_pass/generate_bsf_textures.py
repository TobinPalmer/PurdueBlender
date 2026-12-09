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

# SW Brick Return Wall Architectural Bronze 3-Line Lettering (transparent RGBA, matches sv_04 & sv_05!)
wl = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
dw = ImageDraw.Draw(wl)
f_wl = _load_font(84, True)
for y_pos, txt in [(112, "BAPTIST"), (256, "STUDENT"), (400, "FOUNDATION")]:
    dw.text((516, y_pos + 4), txt, fill=(14, 12, 10, 140), font=f_wl, anchor="mm")
    dw.text((512, y_pos), txt, fill=(42, 34, 28, 255), font=f_wl, anchor="mm")
wl.save(TEX_DIR / "BSF_WallLetters_Tex.png")

# 3 Varied Authentic B&W Student Community Archival Photographs (mounted in individual black frames on slate-blue CMU!)
def make_bw_photo(fname, scene_kind):
    im = Image.new("RGBA", (512, 384), (236, 235, 232, 255))
    dr = ImageDraw.Draw(im)
    # White photo mat margin (18px)
    ix0, iy0, ix1, iy1 = 22, 22, 490, 362
    for y in range(iy0, iy1):
        t = (y - iy0) / max(1, (iy1 - iy0))
        if scene_kind == 0:
            # Outdoor campus lawn / bell tower gathering
            g = int(208 - 65 * t) if t < 0.56 else int(112 - 38 * (t - 0.56))
        elif scene_kind == 1:
            # Warm sanctuary / choir & guitar fellowship
            g = int(175 - 55 * t) if t < 0.62 else int(95 - 32 * (t - 0.62))
        else:
            # Coffeehouse table conversation / game night
            g = int(188 - 48 * t) if t < 0.50 else int(108 - 40 * (t - 0.50))
        dr.line([(ix0, y), (ix1, y)], fill=(g, g, g, 255))
    if scene_kind == 0:
        # Purdue Bell Tower silhouette + trees + varied students on lawn
        dr.rectangle([226, 62, 286, 235], fill=(64, 64, 66, 255))
        dr.polygon([(220, 62), (256, 32), (292, 62)], fill=(48, 48, 50, 255))
        for cx, r in [(95, 42), (145, 34), (370, 44), (425, 36)]:
            dr.ellipse([cx - r, 118 - r, cx + r, 118 + r], fill=(78, 78, 80, 255))
        for k, (px, py, sc, tone) in enumerate([(118, 225, 1.0, 42), (168, 232, 0.92, 68), (222, 228, 1.05, 36), (276, 234, 0.95, 58), (330, 226, 1.02, 44), (384, 232, 0.96, 74)]):
            hr = int(16 * sc)
            dr.ellipse([px - hr, py - hr, px + hr, py + hr], fill=(tone, tone, tone, 255))
            dr.polygon([(px - int(22*sc), 362), (px - int(16*sc), py + hr), (px + int(16*sc), py + hr), (px + int(22*sc), 362)], fill=(tone + 12, tone + 12, tone + 12, 255))
    elif scene_kind == 1:
        # Sloped MCM ceiling beams + glowing cross + music fellowship
        for k in range(4):
            dr.line([(ix0, 40 + k * 28), (ix1, 90 + k * 18)], fill=(215, 215, 215, 255), width=6)
        dr.rectangle([244, 96, 266, 220], fill=(42, 42, 44, 255))
        dr.rectangle([206, 126, 304, 144], fill=(42, 42, 44, 255))
        for px, py, tone in [(142, 232, 52), (206, 224, 38), (296, 228, 64), (362, 236, 46)]:
            dr.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(tone, tone, tone, 255))
            dr.rounded_rectangle([px - 26, py + 18, px + 26, 362], radius=12, fill=(tone + 18, tone + 18, tone + 18, 255))
    else:
        # Coffeehouse diner booth group with mugs & hanging pendant
        dr.line([(256, 22), (256, 84)], fill=(50, 50, 52, 255), width=4)
        dr.ellipse([236, 82, 276, 122], fill=(244, 244, 242, 255))
        dr.rectangle([140, 276, 372, 302], fill=(38, 38, 40, 255))
        for px, py, tone in [(120, 206, 44), (195, 214, 68), (318, 210, 52), (392, 204, 36)]:
            dr.ellipse([px - 20, py - 20, px + 20, py + 20], fill=(tone, tone, tone, 255))
            dr.rounded_rectangle([px - 30, py + 20, px + 30, 362], radius=14, fill=(tone + 14, tone + 14, tone + 14, 255))
        dr.rectangle([216, 248, 238, 276], fill=(228, 228, 228, 255))
        dr.rectangle([274, 252, 294, 276], fill=(210, 210, 210, 255))
    im.save(TEX_DIR / fname)


make_bw_photo("BSF_Photo1_Tex.png", 0)
make_bw_photo("BSF_Photo2_Tex.png", 1)
make_bw_photo("BSF_Photo3_Tex.png", 2)
print("GENERATED 10 BSF RGBA TEXTURES IN:", TEX_DIR)
