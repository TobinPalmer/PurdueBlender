import os, math, random
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_house_301841256_1cc7641"
TEX_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ITAL  = "/usr/share/fonts/truetype/ubuntu/Ubuntu-BI.ttf"
if not os.path.exists(FONT_ITAL):
    FONT_ITAL = FONT_SERIF

def fnt(sz, kind="serif"):
    p = FONT_SANS if kind == "sans" else (FONT_ITAL if kind == "ital" else FONT_SERIF)
    return ImageFont.truetype(p, sz)

def save_ss(im, name):
    w, h = im.size
    im.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA").save(os.path.join(TEX_DIR, name))

def make_brick(name, base_cols, mortar_col, seed):
    rng = random.Random(seed)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), mortar_col)
    dr = ImageDraw.Draw(im)
    rows, cols = 20, 8
    rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            x0, y0 = int(c * cw + off + 3), int(r * rh + 3)
            x1, y1 = int((c + 1) * cw + off - 3), int((r + 1) * rh - 3)
            bc = rng.choice(base_cols)
            j = rng.randint(-9, 9)
            col = tuple(max(0, min(255, v + j)) for v in bc) + (255,)
            dr.rectangle([x0, y0, x1, y1], fill=col)
    save_ss(im, name)

def make_split_stone():
    rng = random.Random(751)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (108, 104, 98, 255))
    dr = ImageDraw.Draw(im)
    rows = 10
    rh = H / rows
    for r in range(rows):
        x = -(r % 2) * 80
        while x < W:
            bw = rng.randint(150, 250)
            v = rng.randint(132, 162)
            col = (v + 4, v, v - 8, 255)
            dr.rectangle([x + 3, int(r * rh) + 3, x + bw - 3, int((r + 1) * rh) - 3], fill=col)
            lo_x, hi_x = max(0, x + 5), min(W - 4, x + bw - 5)
            lo_y, hi_y = int(r * rh) + 5, int((r + 1) * rh) - 5
            if hi_x > lo_x and hi_y > lo_y:
                for _ in range(18):
                    px = rng.randint(lo_x, hi_x)
                    py = rng.randint(lo_y, hi_y)
                    dv = rng.randint(-14, 10)
                    dr.rectangle([px, py, px + 8, py + 4], fill=(v + 4 + dv, v + dv, v - 8 + dv, 255))
            x += bw
    save_ss(im, "du_split_stone.png")

def make_shingles():
    rng = random.Random(1914)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (62, 58, 54, 255))
    dr = ImageDraw.Draw(im)
    rows = 18
    rh = H / rows
    for r in range(rows):
        x = -(r % 3) * 60
        while x < W:
            tw = rng.randint(96, 156)
            v = rng.randint(68, 92)
            col = (v + 4, v, v - 5, 255)
            y0, y1 = int(r * rh), int((r + 1) * rh)
            dr.rectangle([x + 2, y0 + 2, x + tw - 2, y1 - 2], fill=col)
            dr.line([(x, y1 - 2), (x + tw, y1 - 2)], fill=(38, 35, 32, 255), width=3)
            x += tw
    save_ss(im, "du_shingle_roof.png")

def make_plank(name, base_rgb, seed):
    rng = random.Random(seed)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (44, 34, 26, 255))
    dr = ImageDraw.Draw(im)
    rows = 12
    rh = H / rows
    for r in range(rows):
        x = -rng.randint(0, 260)
        while x < W:
            pw = rng.randint(300, 480)
            dv = rng.randint(-12, 12)
            col = tuple(max(0, min(255, c + dv)) for c in base_rgb) + (255,)
            y0, y1 = int(r * rh), int((r + 1) * rh)
            dr.rectangle([x + 2, y0 + 2, x + pw - 2, y1 - 2], fill=col)
            x += pw
    save_ss(im, name)

def make_tiles():
    # White subway tile
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (186, 186, 184, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            dr.rectangle([int(c*cw + off + 3), int(r*rh + 3), int((c+1)*cw + off - 3), int((r+1)*rh - 3)], fill=(242, 242, 238, 255))
    save_ss(im, "du_subway_tile.png")
    # Terracotta kitchen quarry tile
    im = Image.new("RGBA", (W, H), (108, 96, 90, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            j = ((r * 7 + c * 13) % 9) - 4
            dr.rectangle([c*128 + 4, r*128 + 4, (c+1)*128 - 4, (r+1)*128 - 4], fill=(166 + j, 92 + j, 70 + j, 255))
    save_ss(im, "du_quarry_tile.png")
    # Geometric bathroom ceramic floor tile
    im = Image.new("RGBA", (W, H), (222, 224, 226, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            x0, y0 = c * 128, r * 128
            dr.rectangle([x0 + 3, y0 + 3, x0 + 125, y0 + 125], fill=(240, 241, 242, 255), outline=(194, 198, 202, 255), width=2)
            dr.polygon([(x0+64, y0+18), (x0+110, y0+64), (x0+64, y0+110), (x0+18, y0+64)], fill=(224, 228, 234, 255), outline=(182, 188, 196, 255))
    save_ss(im, "du_bath_floor.png")
    # Marble foyer tile (warm white Carrara w/ subtle veining)
    rng = random.Random(1914)
    im = Image.new("RGBA", (W, H), (210, 208, 204, 255))
    dr = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 256, r * 256
            v = rng.randint(238, 246)
            dr.rectangle([x0 + 3, y0 + 3, x0 + 253, y0 + 253], fill=(v, v, v - 3, 255))
            dr.line([(x0 + 15, y0 + rng.randint(40, 200)), (x0 + 240, y0 + rng.randint(40, 200))], fill=(216, 214, 210, 255), width=3)
    save_ss(im, "du_marble_floor.png")

def make_signage():
    # 1. Engraved Monument Sign Slab ("ΔΥ / Delta Upsilon / Established 1914" — high contrast limestone!)
    im = Image.new("RGBA", (1280, 1024), (190, 185, 174, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1260, 1004], outline=(112, 108, 98, 255), width=12)
    dr.text((640, 265), "Δ Υ", fill=(20, 20, 24, 255), font=fnt(280), anchor="mm")
    dr.text((640, 560), "Delta Upsilon", fill=(18, 18, 22, 255), font=fnt(136, "ital"), anchor="mm")
    dr.text((640, 815), "Established  1914", fill=(26, 24, 24, 255), font=fnt(82, "ital"), anchor="mm")
    save_ss(im, "du_monument_sign.png")

    # 2. Iconic Royal-Blue Lawn Bleachers Top Backrest ("DELTA U") & Crest Plank (gsv_01_zoom!)
    im = Image.new("RGBA", (1400, 320), (24, 92, 214, 255))
    dr = ImageDraw.Draw(im)
    dr.text((700, 160), "DELTA U", fill=(246, 248, 252, 255), font=fnt(210, "sans"), anchor="mm")
    save_ss(im, "du_bleacher_text.png")

    im = Image.new("RGBA", (1400, 360), (24, 92, 214, 255))
    dr = ImageDraw.Draw(im)
    # Stylized Gold Delta + White Upsilon interlocking monogram matching gsv_01_zoom!
    dr.polygon([(700, 48), (585, 296), (815, 296)], outline=(238, 194, 52, 255), width=26)
    dr.text((700, 185), "Υ", fill=(246, 248, 252, 255), font=fnt(250), anchor="mm")
    save_ss(im, "du_bleacher_crest.png")

    # 3. White "1300" Entry Address Plaque (gsv_01_zoom!)
    im = Image.new("RGBA", (480, 240), (242, 244, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 468, 228], outline=(24, 56, 124, 255), width=12)
    dr.text((240, 120), "1300", fill=(20, 44, 98, 255), font=fnt(132, "sans"), anchor="mm")
    save_ss(im, "du_1300_plaque.png")

    # 4. Crisp American Flag (for front lawn silver flagpole gsv_01_wide!)
    im = Image.new("RGBA", (1140, 600), (244, 244, 242, 255))
    dr = ImageDraw.Draw(im)
    sh = 600 / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle([0, int(i*sh), 1140, int((i+1)*sh)], fill=(178, 30, 44, 255))
    dr.rectangle([0, 0, 456, int(7*sh)], fill=(26, 48, 108, 255))
    for r in range(5):
        for c in range(6):
            cx, cy = 38 + c * 74, 30 + r * 64
            dr.ellipse([cx-10, cy-10, cx+10, cy+10], fill=(246, 246, 244, 255))
    save_ss(im, "du_us_flag.png")

    # 5. Delta Upsilon Ceremonial Fraternity Flag (Old Gold & Sapphire Blue!)
    im = Image.new("RGBA", (1200, 720), (22, 64, 152, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 360, 720], fill=(224, 180, 44, 255))
    dr.rectangle([840, 0, 1200, 720], fill=(224, 180, 44, 255))
    dr.text((600, 340), "Δ Υ", fill=(238, 198, 62, 255), font=fnt(240), anchor="mm")
    dr.text((600, 560), "EST. 1834 • PURDUE 1914", fill=(244, 246, 250, 255), font=fnt(36, "sans"), anchor="mm")
    save_ss(im, "du_frat_flag.png")

    # 6. Heraldic Delta Upsilon Coat of Arms ("DIKAIA UPOTHEKE — JUSTICE, OUR FOUNDATION")
    im = Image.new("RGBA", (1024, 1280), (18, 42, 96, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, 994, 1250], outline=(224, 182, 56, 255), width=16)
    dr.rectangle([58, 58, 966, 1222], outline=(244, 244, 240, 255), width=6)
    dr.text((512, 155), "DELTA UPSILON", fill=(232, 192, 64, 255), font=fnt(94), anchor="mm")
    dr.text((512, 248), "PURDUE CHAPTER  •  ESTABLISHED 1914", fill=(238, 240, 244, 255), font=fnt(36, "sans"), anchor="mm")
    # Heraldic shield w/ scales of justice & ΔΥ monogram
    dr.polygon([(260, 340), (764, 340), (764, 680), (512, 880), (260, 680)], fill=(224, 182, 56, 255), outline=(246, 246, 242, 255), width=10)
    dr.polygon([(310, 385), (714, 385), (714, 650), (512, 818), (310, 650)], fill=(18, 42, 96, 255))
    dr.text((512, 575), "Δ Υ", fill=(232, 192, 64, 255), font=fnt(200), anchor="mm")
    dr.text((512, 1005), "DIKAIA UPOTHEKE", fill=(232, 192, 64, 255), font=fnt(64), anchor="mm")
    dr.text((512, 1110), "JUSTICE, OUR FOUNDATION • 1300 W. STADIUM", fill=(234, 236, 240, 255), font=fnt(34, "sans"), anchor="mm")
    save_ss(im, "du_coat_of_arms.png")

    # 7. Purdue Chapter Composite Wall
    im = Image.new("RGBA", (1600, 1040), (20, 32, 60, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, 1578, 1018], outline=(224, 182, 56, 255), width=12)
    dr.text((800, 92), "DELTA UPSILON • PURDUE CHAPTER", fill=(232, 192, 64, 255), font=fnt(66), anchor="mm")
    dr.text((800, 158), "1300 W. STADIUM AVE • WEST LAFAYETTE • 2025–2026", fill=(236, 238, 242, 255), font=fnt(32, "sans"), anchor="mm")
    for r in range(4):
        for c in range(10):
            x0, y0 = 90 + c * 144, 215 + r * 190
            dr.rectangle([x0, y0, x0 + 114, y0 + 148], fill=(38, 52, 82, 255), outline=(224, 182, 56, 255), width=3)
            dr.ellipse([x0 + 36, y0 + 22, x0 + 78, y0 + 68], fill=(220, 188, 164, 255))
            dr.polygon([(x0+18, y0+146), (x0+36, y0+80), (x0+78, y0+80), (x0+96, y0+146)], fill=(20, 26, 40, 255))
            dr.rectangle([x0+14, y0+154, x0+100, y0+168], fill=(224, 182, 56, 255))
    save_ss(im, "du_composite_wall.png")

    # 8. Purdue Bell Tower & Stadium Print
    im = Image.new("RGBA", (1024, 800), (242, 238, 230, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, 982, 650], fill=(160, 196, 228, 255))
    dr.rectangle([42, 470, 982, 650], fill=(88, 130, 68, 255))
    dr.rectangle([466, 150, 558, 560], fill=(156, 74, 52, 255))
    dr.polygon([(452, 150), (572, 150), (512, 82)], fill=(198, 186, 160, 255))
    dr.ellipse([488, 210, 536, 258], fill=(242, 238, 230, 255), outline=(44, 42, 40, 255), width=4)
    dr.text((512, 725), "PURDUE UNIVERSITY • WEST LAFAYETTE", fill=(34, 34, 38, 255), font=fnt(40, "sans"), anchor="mm")
    save_ss(im, "du_purdue_art.png")

    # 9. Academic Study Whiteboard
    im = Image.new("RGBA", (1280, 720), (246, 248, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1268, 708], outline=(168, 174, 182, 255), width=12)
    dr.text((90, 95), "DELTA UPSILON ACADEMIC STUDY CENTER", fill=(20, 58, 132, 255), font=fnt(44, "sans"))
    dr.line([(85, 165), (1190, 165)], fill=(214, 174, 52, 255), width=5)
    dr.text((100, 225), "• Quiet Study Hours: Sun–Thu  7:00 PM – 11:00 PM", fill=(32, 36, 44, 255), font=fnt(36, "sans"))
    dr.text((100, 315), "• ECE 20001 / ME 270 Exam Review: Tue 8:00 PM", fill=(24, 68, 148, 255), font=fnt(36, "sans"))
    dr.text((100, 405), "• Chapter Scholarship Goal: 3.45+ GPA", fill=(166, 120, 24, 255), font=fnt(36, "sans"))
    dr.text((100, 495), "• Formal Chapter Meeting: Mon 7:00 PM (3F Room)", fill=(32, 36, 44, 255), font=fnt(36, "sans"))
    save_ss(im, "du_whiteboard.png")

    # 10. Open Printed Piano Sheet Music ("HAIL PURDUE! / DELTA UPSILON HYMN")
    im = Image.new("RGBA", (800, 520), (246, 242, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.line([(400, 12), (400, 508)], fill=(176, 170, 158, 255), width=5)
    dr.text((200, 48), "DELTA UPSILON HYMN", fill=(32, 32, 36, 255), font=fnt(24), anchor="mm")
    dr.text((600, 48), "HAIL PURDUE!", fill=(32, 32, 36, 255), font=fnt(26), anchor="mm")
    rng_m = random.Random(1914)
    for page_x in (36, 434):
        for sy in (98, 198, 298, 398):
            for l in range(5):
                dr.line([(page_x, sy + l*10), (page_x + 330, sy + l*10)], fill=(52, 52, 56, 255), width=2)
            for bx in (0, 110, 220, 330):
                dr.line([(page_x + bx, sy), (page_x + bx, sy + 40)], fill=(42, 42, 46, 255), width=2)
            for ni in range(11):
                nx, ny = page_x + 22 + ni * 28, sy + rng_m.randint(0, 36)
                dr.ellipse([nx-6, ny-4, nx+6, ny+4], fill=(24, 24, 28, 255))
                dr.line([(nx+5, ny), (nx+5, ny-26)], fill=(24, 24, 28, 255), width=2)
    save_ss(im, "du_sheet_music.png")

    # 11. Purdue Brightspace Laptop Screen UI
    im = Image.new("RGBA", (800, 500), (242, 245, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 800, 64], fill=(22, 44, 92, 255))
    dr.text((26, 32), "PURDUE BRIGHTSPACE  |  ECE 20001 & ME 270", fill=(232, 192, 64, 255), font=fnt(24, "sans"), anchor="lm")
    dr.rectangle([0, 64, 185, 500], fill=(226, 232, 242, 255))
    for i, lbl in enumerate(["Syllabus", "Lectures", "Homework", "Exam Prep", "Grades"]):
        ry = 94 + i * 54
        dr.rectangle([16, ry, 168, ry + 38], fill=(24, 72, 164, 255) if i == 3 else (246, 248, 252, 255))
        dr.text((28, ry + 19), lbl, fill=(250, 250, 250, 255) if i == 3 else (40, 48, 62, 255), font=fnt(20, "sans"), anchor="lm")
    dr.rectangle([210, 88, 774, 474], fill=(255, 255, 255, 255), outline=(196, 204, 218, 255), width=3)
    dr.text((236, 122), "Circuit Analysis & Thermodynamics Review", fill=(22, 56, 124, 255), font=fnt(24, "sans"), anchor="lm")
    for ly in (168, 206, 244, 282):
        dr.rectangle([236, ly, 690 if ly != 282 else 540, ly + 14], fill=(120, 134, 156, 255))
    dr.rectangle([236, 324, 744, 450], fill=(236, 242, 250, 255), outline=(64, 112, 188, 255), width=2)
    dr.line([(260, 428), (360, 355), (470, 396), (590, 342), (720, 372)], fill=(24, 88, 192, 255), width=6)
    save_ss(im, "du_laptop_ui.png")

    # 12. Mackey Arena Game-Day TV Screen (for Rec Lounge!)
    im = Image.new("RGBA", (1280, 720), (16, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([40, 40, 1240, 560], fill=(176, 136, 86, 255))
    dr.rectangle([100, 90, 1180, 510], outline=(24, 24, 28, 255), width=8)
    dr.ellipse([540, 200, 740, 400], fill=(28, 28, 32, 255), outline=(224, 182, 56, 255), width=8)
    dr.text((640, 300), "P", fill=(232, 192, 64, 255), font=fnt(130), anchor="mm")
    dr.rectangle([90, 580, 1190, 690], fill=(22, 24, 30, 255), outline=(224, 182, 56, 255), width=5)
    dr.text((290, 635), "PURDUE 84", fill=(236, 198, 66, 255), font=fnt(48, "sans"), anchor="mm")
    dr.text((665, 635), "FINAL • MACKEY", fill=(240, 242, 246, 255), font=fnt(30, "sans"), anchor="mm")
    dr.text((1020, 635), "IU 66", fill=(214, 72, 72, 255), font=fnt(48, "sans"), anchor="mm")
    save_ss(im, "du_tv_mackey.png")

if __name__ == "__main__":
    make_brick("du_brick_red.png", [(148, 72, 52), (138, 64, 46), (162, 82, 58), (124, 58, 44)], (178, 170, 158, 255), 101)
    make_brick("du_brick_buff.png", [(196, 174, 148), (186, 164, 138), (206, 186, 160), (178, 156, 132)], (168, 156, 142, 255), 202)
    make_split_stone()
    make_shingles()
    make_plank("du_oak_plank.png", (166, 128, 86), 303)
    make_plank("du_walnut_plank.png", (102, 72, 48), 404)
    make_tiles()
    make_signage()
    files = sorted(os.listdir(TEX_DIR))
    print(f"Generated {len(files)} Delta Upsilon RGBA textures in {TEX_DIR}: {files}")
