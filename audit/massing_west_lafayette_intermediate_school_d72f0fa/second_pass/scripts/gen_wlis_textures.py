"""Generate 21 crisp 2x-supersampled TrueType RGBA textures for Rank 229: West Lafayette Intermediate School r02 (1:1 Schmidt Associates / KJG Architecture)."""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = pathlib.Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_west_lafayette_intermediate_school_d72f0fa/second_pass/textures")
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_IT = "/usr/share/fonts/truetype/ubuntu/Ubuntu-BI.ttf"

RED = (184, 24, 34, 255)
RED_DARK = (146, 18, 26, 255)
CHARCOAL = (36, 39, 44, 255)
SLATE = (72, 78, 86, 255)
WHITE = (246, 245, 242, 255)
CREAM = (238, 232, 218, 255)
GOLD = (218, 174, 58, 255)
BLUE = (32, 92, 148, 255)
NAVY = (22, 42, 86, 255)
GREEN = (48, 134, 68, 255)


def fnt(path, sz):
    return ImageFont.truetype(path, sz)


def save_2x(im, fn):
    out = im.resize((im.width // 2, im.height // 2), Image.Resampling.LANCZOS)
    out.save(TEX_DIR / fn)
    print(f"  TEX {fn}: {out.size}")


def center_text(dr, y, text, font, fill, W):
    bb = dr.textbbox((0, 0), text, font=font)
    dr.text(((W - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)


def gen_exterior_and_flags():
    # 1. Main Entry Portal Crimson Lettering (transparent alpha — mounted on red open-web steel portal truss!)
    W, H = 1600, 320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    center_text(dr, 28, "WEST LAFAYETTE", fnt(FONT_BOLD, 108), RED, W)
    center_text(dr, 166, "INTERMEDIATE SCHOOL", fnt(FONT_BOLD, 88), RED, W)
    save_2x(im, "tex_wlis_entry_letters.png")

    # 2. US Flag (50-star canton strictly on LEFT hoist x=0..0.40*W!)
    W, H = 960, 520
    im = Image.new("RGBA", (W, H), WHITE)
    dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle((0, int(i * sh), W, int((i + 1) * sh) + 1), fill=(178, 30, 44, 255))
    cw, ch = int(W * 0.40), int(sh * 7)
    dr.rectangle((0, 0, cw, ch), fill=NAVY)
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        for c in range(cols):
            sx = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
            sy = int((r + 0.6) * (ch / 9.2))
            dr.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=WHITE)
    save_2x(im, "tex_wlis_us_flag.png")

    # 3. Main Office Plaque
    W, H = 1280, 480
    im = Image.new("RGBA", (W, H), CHARCOAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle((16, 16, W - 16, H - 16), outline=RED, width=10)
    center_text(dr, 54, "WELCOME TO", fnt(FONT_BOLD, 42), GOLD, W)
    center_text(dr, 128, "WEST LAFAYETTE INTERMEDIATE SCHOOL", fnt(FONT_BOLD, 50), WHITE, W)
    dr.line((180, 224, W - 180, 224), fill=RED, width=5)
    center_text(dr, 256, "MAIN OFFICE  •  VISITOR CHECK-IN", fnt(FONT_BOLD, 44), CREAM, W)
    center_text(dr, 344, "GRADES 4–6  •  HOME OF THE RED DEVILS", fnt(FONT_REG, 34), (200, 202, 206, 255), W)
    save_2x(im, "tex_wlis_office_plaque.png")


def gen_commons_and_gym_textures():
    # 4. Iconic Media Center Glowing J.K. Rowling Open-Book Mural (1:1 Schmidt Associates photo!)
    W, H = 2048, 560
    im = Image.new("RGBA", (W, H), (36, 22, 12, 255))
    dr = ImageDraw.Draw(im)
    cx, cy = W // 2, 415
    for rad in range(740, 20, -14):
        t = 1.0 - rad / 740.0
        col = (int(40 + 196 * (t ** 1.4)), int(24 + 150 * (t ** 1.6)), int(14 + 74 * (t ** 2.0)), 255)
        dr.ellipse((cx - rad * 1.38, cy - rad * 0.56, cx + rad * 1.38, cy + rad * 0.56), fill=col)
    dr.polygon([(140, 495), (960, 470), (1024, 515), (1088, 470), (1908, 495), (1940, 535), (108, 535)], fill=(78, 44, 20, 255))
    dr.polygon([(170, 488), (440, 340), (880, 325), (1024, 465), (950, 490), (185, 505)], fill=(242, 224, 174, 255), outline=(146, 102, 44, 255))
    dr.polygon([(1878, 488), (1608, 340), (1168, 325), (1024, 465), (1098, 490), (1863, 505)], fill=(246, 232, 186, 255), outline=(146, 102, 44, 255))
    for k in range(1, 14):
        y_l = 345 + k * 10
        dr.line((260 + k * 14, y_l + 60, 960, y_l), fill=(196, 162, 104, 180), width=2)
        dr.line((1088, y_l, 1788 - k * 14, y_l + 60), fill=(196, 162, 104, 180), width=2)
    for sx, sy, sr in ((620, 215, 6), (780, 185, 8), (920, 155, 10), (1040, 175, 9), (1180, 160, 7), (1360, 210, 8), (1490, 240, 6), (510, 260, 5)):
        dr.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 246, 205, 240))
    center_text(dr, 54, '"I do believe something very magical can happen when you read a book."', fnt(FONT_SERIF, 44), WHITE, W)
    dr.text((W - 460, 122), "— J.K. Rowling", font=fnt(FONT_SERIF_IT, 38), fill=(252, 238, 198, 255))
    save_2x(im, "tex_wlis_media_mural.png")

    # 5. Gymnasium Wall Lettering ('ROBERT "LEFTY" TROYER COURT', transparent alpha!)
    W, H = 1400, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    center_text(dr, 44, 'ROBERT "LEFTY" TROYER', fnt(FONT_BOLD, 88), RED_DARK, W)
    center_text(dr, 178, "COURT", fnt(FONT_BOLD, 92), RED_DARK, W)
    save_2x(im, "tex_wlis_gym_troyer.png")

    # 6. Full Varnished Maple Basketball Court Texture (1:1 schmidt_interior_gymnasium.jpg!)
    W, H = 2048, 2048
    im = Image.new("RGBA", (W, H), (206, 160, 98, 255))
    dr = ImageDraw.Draw(im)
    # Variegated maple hardwood plank strips running vertically (along court length v!)
    plank_w = 16
    tones = [(216, 172, 110, 255), (196, 148, 86, 255), (224, 184, 124, 255), (184, 136, 76, 255), (210, 164, 102, 255)]
    for i, x in enumerate(range(0, W, plank_w)):
        y = -((i * 137) % 240)
        seg = 0
        while y < H:
            plen = 180 + ((i * 53 + seg * 97) % 220)
            col = tones[(i * 7 + seg * 3) % len(tones)]
            dr.rectangle((x, y, x + plank_w - 1, y + plen - 1), fill=col, outline=(156, 114, 62, 160))
            y += plen
            seg += 1
    # Crimson outer perimeter apron (sidelines & baselines!)
    bx0, bx1, by0, by1 = 170, W - 170, 150, H - 150
    dr.rectangle((bx0 - 95, by0 - 95, bx1 + 95, by0), fill=RED)
    dr.rectangle((bx0 - 95, by1, bx1 + 95, by1 + 95), fill=RED)
    dr.rectangle((bx0 - 95, by0, bx0, by1), fill=RED)
    dr.rectangle((bx1, by0, bx1 + 95, by1), fill=RED)
    # Crisp black & white court boundary lines, half-court line, keys, free-throw circles & 3-pt arcs!
    dr.rectangle((bx0, by0, bx1, by1), outline=CHARCOAL, width=10)
    dr.line((bx0, H // 2, bx1, H // 2), fill=CHARCOAL, width=10)
    # Center court circle & WL Red Devils medallion!
    cx, cy = W // 2, H // 2
    dr.ellipse((cx - 195, cy - 195, cx + 195, cy + 195), fill=(236, 206, 154, 255), outline=RED, width=16)
    dr.ellipse((cx - 165, cy - 165, cx + 165, cy + 165), fill=WHITE, outline=CHARCOAL, width=8)
    center_text(dr, cy - 102, "WL", fnt(FONT_SERIF, 138), RED, W)
    center_text(dr, cy + 56, "RED DEVILS", fnt(FONT_BOLD, 32), CHARCOAL, W)
    # North & South painted keys, free-throw circles & 3-point arcs!
    kw, kh = 210, 440
    for is_top in (True, False):
        ky0 = by0 if is_top else by1 - kh
        ky1 = by0 + kh if is_top else by1
        dr.rectangle((cx - kw, ky0, cx + kw, ky1), outline=CHARCOAL, width=9)
        fcy = ky1 if is_top else ky0
        dr.ellipse((cx - kw, fcy - kw, cx + kw, fcy + kw), outline=CHARCOAL, width=8)
        # 3-point arc
        r3 = 520
        ay = by0 + 115 if is_top else by1 - 115
        dr.arc((cx - r3, ay - r3, cx + r3, ay + r3), start=15 if is_top else 195, end=165 if is_top else 345, fill=CHARCOAL, width=9)
    # Volleyball/cross-court white practice lines
    dr.line((bx0 + 40, cy - 320, bx1 - 40, cy - 320), fill=WHITE, width=6)
    dr.line((bx0 + 40, cy + 320, bx1 - 40, cy + 320), fill=WHITE, width=6)
    save_2x(im, "tex_wlis_gym_court.png")

    # 7. Gymnasium LED Scoreboard
    W, H = 1024, 480
    im = Image.new("RGBA", (W, H), (20, 22, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=RED, width=10)
    center_text(dr, 34, "WEST LAFAYETTE RED DEVILS", fnt(FONT_BOLD, 48), WHITE, W)
    dr.rectangle((48, 120, 340, 360), fill=(12, 12, 14, 255), outline=(90, 94, 100, 255), width=4)
    dr.rectangle((684, 120, 976, 360), fill=(12, 12, 14, 255), outline=(90, 94, 100, 255), width=4)
    dr.rectangle((380, 140, 644, 270), fill=(12, 12, 14, 255), outline=(90, 94, 100, 255), width=4)
    dr.text((126, 134), "HOME", font=fnt(FONT_BOLD, 40), fill=RED)
    dr.text((112, 194), "42", font=fnt(FONT_BOLD, 136), fill=(255, 76, 62, 255))
    dr.text((748, 134), "GUEST", font=fnt(FONT_BOLD, 40), fill=WHITE)
    dr.text((744, 194), "36", font=fnt(FONT_BOLD, 136), fill=(255, 206, 64, 255))
    center_text(dr, 166, "04:18", fnt(FONT_BOLD, 76), (255, 218, 80, 255), W)
    center_text(dr, 396, "PERIOD 4  •  POSSESSION HOME", fnt(FONT_BOLD, 34), GOLD, W)
    save_2x(im, "tex_wlis_scoreboard.png")


def gen_floor_and_room_textures():
    # 8. Cafeteria Checkered Border VCT (white / gray / crimson — strictly for side corridor/serving border!)
    W = 1024
    im = Image.new("RGBA", (W, W), WHITE)
    dr = ImageDraw.Draw(im)
    sq = W // 8
    pat = [
        [0, 1, 2, 0, 1, 0, 2, 1],
        [1, 0, 1, 2, 0, 1, 0, 2],
        [2, 1, 0, 1, 2, 0, 1, 0],
        [0, 2, 1, 0, 1, 2, 0, 1],
        [1, 0, 2, 1, 0, 1, 2, 0],
        [0, 1, 0, 2, 1, 0, 1, 2],
        [2, 0, 1, 0, 2, 1, 0, 1],
        [1, 2, 0, 1, 0, 2, 1, 0],
    ]
    cols = [(232, 232, 230, 255), (176, 180, 184, 255), RED]
    for r in range(8):
        for c in range(8):
            dr.rectangle((c * sq, r * sq, (c + 1) * sq, (r + 1) * sq), fill=cols[pat[r][c]], outline=(160, 162, 165, 255))
    save_2x(im, "tex_wlis_cafe_vct.png")

    # 9. Clean Gray/White Main Cafeteria Dining VCT (1:1 schmidt_interior_cafeteria.jpg!)
    W = 1024
    im = Image.new("RGBA", (W, W), (226, 227, 225, 255))
    dr = ImageDraw.Draw(im)
    sq = W // 8
    for r in range(8):
        for c in range(8):
            col = (232, 233, 230, 255) if (r + c) % 2 == 0 else (214, 216, 218, 255)
            dr.rectangle((c * sq, r * sq, (c + 1) * sq, (r + 1) * sq), fill=col, outline=(192, 194, 196, 255))
    save_2x(im, "tex_wlis_cafe_vct_main.png")

    # 10. STEM / Science Lab Geometric VCT Tile
    W = 1024
    im = Image.new("RGBA", (W, W), (222, 224, 226, 255))
    dr = ImageDraw.Draw(im)
    sq = W // 8
    c_stem = [(232, 234, 236, 255), (168, 173, 178, 255), (96, 102, 108, 255)]
    for r in range(8):
        for c in range(8):
            idx = (r * 3 + c * 2) % 3
            dr.rectangle((c * sq, r * sq, (c + 1) * sq, (r + 1) * sq), fill=c_stem[idx], outline=(142, 146, 150, 255))
    save_2x(im, "tex_wlis_stem_vct.png")

    # 11. Orchestra Charcoal-and-Red-Striped Carpet
    W = 1024
    im = Image.new("RGBA", (W, W), (48, 51, 56, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, W, 32):
        tone = 44 + ((y // 32) % 3) * 14
        dr.rectangle((0, y, W, y + 28), fill=(tone, tone + 2, tone + 5, 255))
    for y in (160, 480, 800):
        dr.rectangle((0, y, W, y + 26), fill=RED)
    save_2x(im, "tex_wlis_orch_carpet.png")

    # 12. Media Center Warm Striated Beige/Gray Carpet (1:1 schmidt_interior_media_center.jpg!)
    W = 1024
    im = Image.new("RGBA", (W, W), (162, 156, 146, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, W, 16):
        t = ((y * 37) % 100) / 100.0
        v = int(134 + t * 52)
        dr.rectangle((0, y, W, y + 15), fill=(v + 4, v, v - 8, 255))
    save_2x(im, "tex_wlis_media_carpet.png")

    # 13. Grade 5 Classroom Whiteboard Agenda
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, W - 18, H - 18), outline=(180, 186, 192, 255), width=8)
    dr.rectangle((36, 36, W - 36, 118), fill=RED)
    center_text(dr, 50, "GRADE 5 LEARNING STUDIO  •  TODAY'S AGENDA", fnt(FONT_BOLD, 44), WHITE, W)
    rows = [
        ("8:15 AM", "Morning Meeting & Reading Workshop"),
        ("9:30 AM", "Fractions, Decimals & Problem Solving"),
        ("11:00 AM", "STEM Discovery Lab — Renewable Energy"),
        ("12:15 PM", "Lunch in Cafeteria & Outdoor Recess"),
        ("1:30 PM", "Media Center Research & Orchestra / Strings"),
    ]
    for idx, (tm, desc) in enumerate(rows):
        yy = 158 + idx * 86
        dr.text((76, yy), tm, font=fnt(FONT_BOLD, 34), fill=RED_DARK)
        dr.text((310, yy), desc, font=fnt(FONT_REG, 34), fill=CHARCOAL)
        dr.line((76, yy + 58, W - 76, yy + 58), fill=(214, 218, 222, 255), width=2)
    save_2x(im, "tex_wlis_class_board.png")

    # 14. Realistic World Geography Map w/ Recognizable Continents & Grid!
    W, H = 960, 640
    im = Image.new("RGBA", (W, H), (146, 196, 228, 255))
    dr = ImageDraw.Draw(im)
    for gx in range(80, W, 80):
        dr.line((gx, 32, gx, H - 72), fill=(126, 178, 212, 255), width=2)
    for gy in range(80, H - 70, 80):
        dr.line((24, gy, W - 24, gy), fill=(126, 178, 212, 255), width=2)
    # North America
    dr.polygon([(80, 115), (165, 92), (265, 110), (310, 165), (275, 225), (235, 240), (225, 285), (185, 275), (150, 225), (110, 175)], fill=(116, 174, 96, 255), outline=CHARCOAL)
    # Greenland
    dr.polygon([(315, 72), (382, 65), (398, 118), (345, 138)], fill=(218, 226, 214, 255), outline=CHARCOAL)
    # South America
    dr.polygon([(235, 298), (305, 310), (345, 368), (310, 465), (270, 520), (250, 480), (242, 385), (220, 340)], fill=(218, 176, 86, 255), outline=CHARCOAL)
    # Europe
    dr.polygon([(448, 108), (528, 95), (576, 135), (562, 186), (496, 198), (446, 176)], fill=(208, 126, 98, 255), outline=CHARCOAL)
    # Africa
    dr.polygon([(442, 215), (534, 210), (594, 268), (576, 365), (532, 468), (488, 458), (464, 345), (424, 278)], fill=(224, 188, 112, 255), outline=CHARCOAL)
    # Asia
    dr.polygon([(576, 105), (710, 92), (838, 125), (866, 196), (804, 268), (748, 305), (692, 280), (642, 296), (590, 242), (566, 172)], fill=(138, 186, 118, 255), outline=CHARCOAL)
    # Australia + UK/Japan/Madagascar + crisp continent labels!
    dr.polygon([(748, 378), (848, 372), (878, 438), (826, 486), (754, 462)], fill=(214, 138, 86, 255), outline=CHARCOAL)
    dr.ellipse((426, 128, 444, 158), fill=(208, 126, 98, 255), outline=CHARCOAL)
    dr.ellipse((868, 180, 888, 224), fill=(138, 186, 118, 255), outline=CHARCOAL)
    dr.ellipse((596, 368, 616, 416), fill=(224, 188, 112, 255), outline=CHARCOAL)
    fl = fnt(FONT_BOLD, 16)
    for lx, ly, txt in ((140, 164, "N. AMERICA"), (246, 366, "S. AMERICA"), (478, 142, "EUROPE"), (478, 290, "AFRICA"), (684, 178, "ASIA"), (770, 418, "AUSTRALIA")):
        dr.text((lx, ly), txt, font=fl, fill=(32, 36, 42, 255))
    dr.rectangle((14, 14, W - 14, H - 14), outline=NAVY, width=10)
    dr.rectangle((24, H - 68, W - 24, H - 24), fill=(238, 242, 246, 255))
    center_text(dr, H - 62, "WORLD GEOGRAPHY  •  GRADE 5 SOCIAL STUDIES", fnt(FONT_BOLD, 30), NAVY, W)
    save_2x(im, "tex_wlis_world_map.png")

    # 15. STEM Periodic Table Whiteboard w/ Crisp TrueType Element Symbols!
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (242, 245, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((16, 16, W - 16, H - 16), outline=BLUE, width=8)
    dr.rectangle((36, 36, W - 36, 114), fill=BLUE)
    center_text(dr, 56, "STEM DISCOVERY LAB  •  PERIODIC TABLE OF ELEMENTS", fnt(FONT_BOLD, 33), WHITE, W)
    pt_rows = [
        {0: ("H", 1), 17: ("He", 2)},
        {0: ("Li", 3), 1: ("Be", 4), 12: ("B", 5), 13: ("C", 6), 14: ("N", 7), 15: ("O", 8), 16: ("F", 9), 17: ("Ne", 10)},
        {0: ("Na", 11), 1: ("Mg", 12), 12: ("Al", 13), 13: ("Si", 14), 14: ("P", 15), 15: ("S", 16), 16: ("Cl", 17), 17: ("Ar", 18)},
        {0: ("K", 19), 1: ("Ca", 20), 2: ("Sc", 21), 3: ("Ti", 22), 4: ("V", 23), 5: ("Cr", 24), 6: ("Mn", 25), 7: ("Fe", 26), 8: ("Co", 27), 9: ("Ni", 28), 10: ("Cu", 29), 11: ("Zn", 30), 12: ("Ga", 31), 13: ("Ge", 32), 14: ("As", 33), 15: ("Se", 34), 16: ("Br", 35), 17: ("Kr", 36)},
        {0: ("Rb", 37), 1: ("Sr", 38), 2: ("Y", 39), 3: ("Zr", 40), 4: ("Nb", 41), 5: ("Mo", 42), 6: ("Tc", 43), 7: ("Ru", 44), 8: ("Rh", 45), 9: ("Pd", 46), 10: ("Ag", 47), 11: ("Cd", 48), 12: ("In", 49), 13: ("Sn", 50), 14: ("Sb", 51), 15: ("Te", 52), 16: ("I", 53), 17: ("Xe", 54)},
        {0: ("Cs", 55), 1: ("Ba", 56), 2: ("La", 57), 3: ("Hf", 72), 4: ("Ta", 73), 5: ("W", 74), 6: ("Re", 75), 7: ("Os", 76), 8: ("Ir", 77), 9: ("Pt", 78), 10: ("Au", 79), 11: ("Hg", 80), 12: ("Tl", 81), 13: ("Pb", 82), 14: ("Bi", 83), 15: ("Po", 84), 16: ("At", 85), 17: ("Rn", 86)},
    ]
    pal = [(228, 122, 108, 255), (242, 188, 104, 255), (124, 184, 228, 255), (138, 204, 146, 255), (198, 152, 224, 255)]
    fsym = fnt(FONT_BOLD, 24)
    fnum = fnt(FONT_REG, 13)
    for r, row in enumerate(pt_rows):
        for c, (sym, num) in row.items():
            x0, y0 = 64 + c * 64, 144 + r * 74
            col = pal[0] if c <= 1 else (pal[2] if c <= 11 else (pal[3] if c <= 15 else (pal[1] if c == 16 else pal[4])))
            dr.rectangle((x0, y0, x0 + 58, y0 + 66), fill=col, outline=CHARCOAL, width=2)
            dr.text((x0 + 5, y0 + 4), str(num), font=fnum, fill=CHARCOAL)
            bb = dr.textbbox((0, 0), sym, font=fsym)
            dr.text((x0 + (58 - (bb[2] - bb[0])) // 2, y0 + 26), sym, font=fsym, fill=CHARCOAL)
    save_2x(im, "tex_wlis_stem_board.png")

    # 16. Orchestra Colorful Violin Wall Banner
    W, H = 1536, 256
    im = Image.new("RGBA", (W, H), (236, 232, 222, 255))
    dr = ImageDraw.Draw(im)
    vcols = [RED, (232, 134, 34, 255), GOLD, GREEN, BLUE, (124, 72, 168, 255)]
    for i in range(16):
        cx = 48 + i * 96
        col = vcols[i % len(vcols)]
        dr.ellipse((cx - 26, 128, cx + 26, 212), fill=col)
        dr.ellipse((cx - 19, 86, cx + 19, 148), fill=col)
        dr.rectangle((cx - 5, 24, cx + 5, 96), fill=col)
    dr.line((0, 12, W, 12), fill=SLATE, width=4)
    dr.line((0, H - 12, W, H - 12), fill=SLATE, width=4)
    save_2x(im, "tex_wlis_violin_banner.png")

    # 17. Cafeteria Menu Board
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (34, 36, 40, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=RED, width=8)
    dr.rectangle((28, 28, W - 28, 108), fill=RED)
    center_text(dr, 44, "RED DEVIL CAFÉ  •  DAILY LUNCH MENU", fnt(FONT_BOLD, 40), WHITE, W)
    for i, ln in enumerate(["ENTREE:  Roasted Chicken Pasta or Cheese Pizza", "SALAD BAR:  Fresh Greens, Carrots & Seasonal Fruit", "SIDES:  Steamed Broccoli & Whole-Grain Roll", "BEVERAGES:  1% White Milk, Skim Milk & Cold Water"]):
        dr.text((54, 146 + i * 78), ln, font=fnt(FONT_REG, 34), fill=CREAM)
    save_2x(im, "tex_wlis_cafe_menu.png")

    # 18. Student Chromebook Screen
    W, H = 512, 320
    im = Image.new("RGBA", (W, H), (242, 246, 252, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 56), fill=BLUE)
    dr.text((20, 14), "WLIS Student Portal — Grade 5", font=fnt(FONT_BOLD, 24), fill=WHITE)
    dr.rectangle((24, 76, 244, 286), fill=WHITE, outline=(200, 210, 224, 255), width=3)
    dr.rectangle((264, 76, 488, 176), fill=(254, 242, 218, 255), outline=GOLD, width=3)
    dr.rectangle((264, 192, 488, 286), fill=(224, 244, 230, 255), outline=GREEN, width=3)
    save_2x(im, "tex_wlis_chromebook.png")

    # 19. Glowing Red EXIT Sign
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (245, 245, 245, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=CHARCOAL, width=10)
    center_text(dr, 54, "EXIT", fnt(FONT_BOLD, 132), RED, W)
    save_2x(im, "tex_wlis_exit_sign.png")

    # 20. Analog School Wall Clock (for Cafeteria & Classrooms!)
    W = 512
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((16, 16, W - 16, W - 16), fill=WHITE, outline=CHARCOAL, width=18)
    cx, cy = W // 2, W // 2
    for h in range(12):
        a = math.radians(h * 30.0 - 90.0)
        dr.line((cx + math.cos(a) * 185, cy + math.sin(a) * 185, cx + math.cos(a) * 212, cy + math.sin(a) * 212), fill=CHARCOAL, width=10)
    dr.line((cx, cy, cx + 105, cy - 60), fill=CHARCOAL, width=14)
    dr.line((cx, cy, cx - 25, cy - 165), fill=CHARCOAL, width=9)
    dr.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=RED)
    save_2x(im, "tex_wlis_wall_clock.png")

    # 21. Media Center Bold Red & Gray Striped Accent Rug (1:1 schmidt_interior_media_center.jpg!)
    W = 512
    im = Image.new("RGBA", (W, W), (156, 158, 162, 255))
    dr = ImageDraw.Draw(im)
    for i in range(16):
        y0 = i * 32
        col = RED if i % 2 == 0 else (164, 166, 170, 255)
        dr.rectangle((0, y0, W, y0 + 24), fill=col)
    save_2x(im, "tex_wlis_media_rug.png")


def main():
    print("Generating 21 crisp WLIS r02 textures...")
    gen_exterior_and_flags()
    gen_commons_and_gym_textures()
    gen_floor_and_room_textures()
    print("Done! 21/21 textures saved to", TEX_DIR)


if __name__ == "__main__":
    main()
