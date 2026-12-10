"""Generate 18 crisp 2x-supersampled TrueType RGBA textures for Rank 229: West Lafayette Intermediate School (1:1 Schmidt Associates / KJG Architecture)."""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = pathlib.Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_west_lafayette_intermediate_school_d72f0fa/second_pass/textures")
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_IT = "/usr/share/fonts/truetype/ubuntu/Ubuntu-BI.ttf"

RED = (184, 28, 36, 255)
RED_DARK = (138, 18, 24, 255)
CHARCOAL = (36, 39, 44, 255)
SLATE = (72, 78, 86, 255)
WHITE = (246, 245, 242, 255)
CREAM = (238, 232, 218, 255)
GOLD = (218, 174, 58, 255)
BLUE = (32, 92, 148, 255)
NAVY = (22, 42, 86, 255)
GREEN = (44, 128, 66, 255)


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
    # 1. Main Entry Canopy Crimson Lettering ('WEST LAFAYETTE INTERMEDIATE SCHOOL', transparent alpha!)
    W, H = 1600, 320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    center_text(dr, 34, "WEST LAFAYETTE", fnt(FONT_BOLD, 102), RED, W)
    center_text(dr, 162, "INTERMEDIATE SCHOOL", fnt(FONT_BOLD, 88), RED, W)
    save_2x(im, "tex_wlis_entry_letters.png")

    # 2. Brick/Limestone Street Monument Sign ('WEST LAFAYETTE INTERMEDIATE SCHOOL • 1838 N. SALISBURY ST.')
    W, H = 1600, 480
    im = Image.new("RGBA", (W, H), (234, 228, 214, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, W - 18, H - 18), outline=RED, width=14)
    dr.rectangle((40, 40, W - 40, 155), fill=RED)
    center_text(dr, 62, "WEST LAFAYETTE", fnt(FONT_BOLD, 68), WHITE, W)
    center_text(dr, 186, "INTERMEDIATE SCHOOL", fnt(FONT_BOLD, 74), CHARCOAL, W)
    dr.line((180, 292, W - 180, 292), fill=RED, width=6)
    center_text(dr, 318, "1838 N. SALISBURY STREET  •  HOME OF THE RED DEVILS", fnt(FONT_BOLD, 38), SLATE, W)
    center_text(dr, 382, "WEST LAFAYETTE COMMUNITY SCHOOL CORPORATION", fnt(FONT_REG, 32), SLATE, W)
    save_2x(im, "tex_wlis_monument_sign.png")

    # 3. 50-Star American Flag (for flagpole & Cafeteria wall!)
    W, H = 960, 520
    im = Image.new("RGBA", (W, H), WHITE)
    dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle((0, int(i * sh), W, int((i + 1) * sh)), fill=(178, 34, 52, 255))
    cw, ch = int(W * 0.40), int(sh * 7)
    dr.rectangle((0, 0, cw, ch), fill=(26, 44, 96, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        y = int((r + 0.8) * (ch / 9.6))
        for c in range(cols):
            x = int((c + (0.65 if r % 2 == 0 else 1.15)) * (cw / 6.3))
            dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=WHITE)
    save_2x(im, "tex_wlis_us_flag.png")


def gen_commons_and_gym_textures():
    # 4. Iconic Media Center J.K. Rowling Glowing Open-Book Wall Mural (1:1 schmidt_interior_media_center.jpg!)
    W, H = 2048, 560
    im = Image.new("RGBA", (W, H), (36, 22, 14, 255))
    dr = ImageDraw.Draw(im)
    # Warm radial golden glow behind open book
    cx, cy = W // 2, 340
    for rad in range(720, 40, -16):
        t = 1.0 - (rad / 720.0)
        col = (int(44 + 190 * (t ** 1.4)), int(28 + 145 * (t ** 1.6)), int(16 + 70 * (t ** 2.0)), 255)
        dr.ellipse((cx - rad * 1.35, cy - rad * 0.55, cx + rad * 1.35, cy + rad * 0.55), fill=col)
    # Giant open golden-lit book pages spanning across bottom half
    dr.polygon([(140, 495), (960, 470), (1024, 515), (1088, 470), (1908, 495), (1940, 535), (108, 535)], fill=(78, 44, 20, 255))
    # Left & right curved glowing page stacks
    dr.polygon([(170, 488), (440, 340), (880, 325), (1024, 465), (950, 490), (185, 505)], fill=(242, 224, 174, 255), outline=(146, 102, 44, 255))
    dr.polygon([(1878, 488), (1608, 340), (1168, 325), (1024, 465), (1098, 490), (1863, 505)], fill=(246, 232, 186, 255), outline=(146, 102, 44, 255))
    # Subtle golden page lines & sparkles
    for k in range(1, 14):
        y_l = 345 + k * 10
        dr.line((260 + k * 14, y_l + 60, 960, y_l), fill=(196, 162, 104, 180), width=2)
        dr.line((1088, y_l, 1788 - k * 14, y_l + 60), fill=(196, 162, 104, 180), width=2)
    for sx, sy, sr in ((620, 215, 6), (780, 185, 8), (920, 155, 10), (1040, 175, 9), (1180, 160, 7), (1360, 210, 8), (1490, 240, 6), (510, 260, 5)):
        dr.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 246, 205, 240))
    # Crisp J.K. Rowling quote along top edge (generous margins, zero clipping!)
    fq = fnt(FONT_SERIF, 44)
    center_text(dr, 54, '"I do believe something very magical can happen when you read a book."', fq, WHITE, W)
    dr.text((W - 460, 122), "— J.K. Rowling", font=fnt(FONT_SERIF_IT, 38), fill=(252, 238, 198, 255))
    save_2x(im, "tex_wlis_media_mural.png")

    # 5. Gymnasium Wall Lettering ('ROBERT "LEFTY" TROYER COURT', transparent alpha!)
    W, H = 1400, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    center_text(dr, 44, 'ROBERT "LEFTY" TROYER', fnt(FONT_BOLD, 88), RED_DARK, W)
    center_text(dr, 178, "COURT", fnt(FONT_BOLD, 92), RED_DARK, W)
    save_2x(im, "tex_wlis_gym_troyer.png")

    # 6. Gymnasium Center Court 'WL' Red Devils Medallion
    W, H = 768, 768
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((24, 24, W - 24, H - 24), fill=(224, 188, 132, 255), outline=RED, width=22)
    dr.ellipse((64, 64, W - 64, H - 64), fill=WHITE, outline=CHARCOAL, width=10)
    center_text(dr, 210, "WL", fnt(FONT_SERIF, 250), RED, W)
    center_text(dr, 505, "RED DEVILS", fnt(FONT_BOLD, 56), CHARCOAL, W)
    save_2x(im, "tex_wlis_gym_logo.png")

    # 7. Gymnasium Electronic LED Scoreboard
    W, H = 1024, 480
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=RED, width=10)
    center_text(dr, 32, "WEST LAFAYETTE RED DEVILS", fnt(FONT_BOLD, 48), WHITE, W)
    dr.rectangle((64, 125, 344, 345), fill=(12, 14, 16, 255), outline=SLATE, width=4)
    dr.rectangle((680, 125, 960, 345), fill=(12, 14, 16, 255), outline=SLATE, width=4)
    dr.rectangle((400, 125, 624, 265), fill=(12, 14, 16, 255), outline=SLATE, width=4)
    dr.text((120, 140), "HOME", font=fnt(FONT_BOLD, 44), fill=RED)
    dr.text((128, 200), "42", font=fnt(FONT_BOLD, 118), fill=(255, 86, 62, 255))
    dr.text((735, 140), "GUEST", font=fnt(FONT_BOLD, 44), fill=WHITE)
    dr.text((748, 200), "36", font=fnt(FONT_BOLD, 118), fill=(255, 198, 56, 255))
    dr.text((425, 152), "04:18", font=fnt(FONT_BOLD, 74), fill=(255, 220, 72, 255))
    center_text(dr, 375, "PERIOD 4  •  POSSESSION HOME", fnt(FONT_BOLD, 34), GOLD, W)
    save_2x(im, "tex_wlis_scoreboard.png")

    # 8. Cafeteria Signature Checkered Crimson / White / Gray VCT Tile Pattern (1:1 schmidt_interior_cafeteria.jpg!)
    S = 1024
    im = Image.new("RGBA", (S, S), (226, 226, 224, 255))
    dr = ImageDraw.Draw(im)
    cell = S // 8
    pat = [
        [2, 0, 1, 0, 2, 0, 1, 0],
        [0, 1, 2, 1, 0, 1, 0, 2],
        [1, 2, 0, 0, 1, 2, 1, 0],
        [0, 0, 1, 2, 0, 0, 2, 1],
        [2, 1, 0, 0, 2, 1, 0, 0],
        [0, 2, 1, 1, 0, 2, 1, 2],
        [1, 0, 2, 0, 1, 0, 0, 1],
        [0, 1, 0, 2, 0, 1, 2, 0],
    ]
    cols = [(232, 232, 230, 255), (176, 178, 182, 255), (192, 34, 38, 255)]
    for r in range(8):
        for c in range(8):
            dr.rectangle((c * cell, r * cell, (c + 1) * cell, (r + 1) * cell), fill=cols[pat[r][c]], outline=(156, 158, 162, 255), width=2)
    save_2x(im, "tex_wlis_cafe_vct.png")

    # 9. STEM / Science Lab Geometric Charcoal / Gray / Cream VCT Tile (1:1 schmidt_interior_science_classroom.jpg!)
    im = Image.new("RGBA", (S, S), (214, 212, 208, 255))
    dr = ImageDraw.Draw(im)
    scols = [(222, 220, 215, 255), (168, 170, 172, 255), (84, 86, 92, 255)]
    for r in range(8):
        for c in range(8):
            idx = (r * 3 + c * 5 + (r // 2)) % 3
            dr.rectangle((c * cell, r * cell, (c + 1) * cell, (r + 1) * cell), fill=scols[idx], outline=(144, 144, 146, 255), width=2)
    save_2x(im, "tex_wlis_stem_vct.png")

    # 10. Orchestra Charcoal-and-Red Striped Carpet (1:1 schmidt_interior_orchestra_room.jpg!)
    im = Image.new("RGBA", (S, S), (58, 60, 66, 255))
    dr = ImageDraw.Draw(im)
    for x in range(0, S, 64):
        dr.rectangle((x, 0, x + 28, S), fill=(76, 78, 84, 255))
    for x in (110, 420, 790):
        dr.rectangle((x, 0, x + 16, S), fill=(186, 32, 38, 255))
    for y in range(0, S, 128):
        dr.line((0, y, S, y), fill=(44, 46, 52, 255), width=4)
    save_2x(im, "tex_wlis_orch_carpet.png")


def gen_classroom_and_office_textures():
    # 11. Homeroom Classroom Interactive Whiteboard + Student Schedule & Welcome Banner (schmidt_interior_classroom.jpg!)
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((10, 10, W - 10, H - 10), outline=(170, 176, 184, 255), width=12)
    dr.rectangle((26, 26, W - 26, 118), fill=RED)
    center_text(dr, 44, "GRADE 5 LEARNING STUDIO  •  TODAY'S AGENDA", fnt(FONT_BOLD, 44), WHITE, W)
    lines = [
        ("8:15 AM", "Morning Meeting & Reading Workshop"),
        ("9:30 AM", "Fractions, Decimals & Problem Solving"),
        ("11:00 AM", "STEM Discovery Lab — Renewable Energy"),
        ("12:15 PM", "Lunch in Cafeteria & Outdoor Recess"),
        ("1:30 PM", "Media Center Research & Orchestra / Strings"),
    ]
    for i, (tm, tx) in enumerate(lines):
        y = 158 + i * 84
        dr.text((64, y), tm, font=fnt(FONT_BOLD, 36), fill=RED_DARK)
        dr.text((285, y), tx, font=fnt(FONT_REG, 36), fill=CHARCOAL)
    save_2x(im, "tex_wlis_class_board.png")

    # 12. Classroom Colorful World Map Poster (schmidt_interior_classroom.jpg!)
    W, H = 960, 640
    im = Image.new("RGBA", (W, H), (146, 198, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=CHARCOAL, width=12)
    # Stylized continents
    dr.polygon([(95, 145), (275, 120), (310, 265), (225, 325), (150, 275)], fill=(122, 184, 96, 255))
    dr.polygon([(245, 355), (340, 365), (310, 540), (245, 490)], fill=(224, 178, 86, 255))
    dr.polygon([(450, 130), (610, 120), (630, 245), (465, 250)], fill=(214, 122, 92, 255))
    dr.polygon([(470, 270), (615, 285), (580, 480), (495, 445)], fill=(232, 202, 96, 255))
    dr.polygon([(630, 120), (855, 145), (840, 330), (645, 300)], fill=(142, 192, 118, 255))
    dr.polygon([(740, 410), (860, 425), (845, 520), (735, 500)], fill=(226, 148, 92, 255))
    center_text(dr, 548, "WORLD GEOGRAPHY  •  GRADE 5 SOCIAL STUDIES", fnt(FONT_BOLD, 30), NAVY, W)
    save_2x(im, "tex_wlis_world_map.png")

    # 13. STEM Lab Periodic Table & Scientific Method Board
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((12, 12, W - 12, H - 12), outline=BLUE, width=12)
    dr.rectangle((26, 26, W - 26, 112), fill=BLUE)
    center_text(dr, 44, "STEM DISCOVERY LAB  •  PERIODIC TABLE & INQUIRY", fnt(FONT_BOLD, 42), WHITE, W)
    pcols = [(232, 112, 102, 255), (242, 184, 82, 255), (108, 178, 224, 255), (112, 196, 132, 255)]
    for r in range(6):
        for c in range(14):
            if r == 0 and 1 <= c <= 12:
                continue
            if r == 1 and 2 <= c <= 9:
                continue
            x0, y0 = 72 + c * 82, 152 + r * 72
            dr.rectangle((x0, y0, x0 + 74, y0 + 64), fill=pcols[(c + r) % 4], outline=CHARCOAL, width=2)
    save_2x(im, "tex_wlis_stem_board.png")

    # 14. Orchestra Colorful Paper-Violin Wall Banner (1:1 schmidt_interior_orchestra_room.jpg!)
    W, H = 1536, 256
    im = Image.new("RGBA", (W, H), (238, 236, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.line((20, 76, W - 20, 76), fill=SLATE, width=6)
    vcols = [(222, 62, 68, 255), (242, 154, 48, 255), (238, 206, 56, 255), (76, 176, 98, 255), (68, 138, 218, 255), (146, 92, 196, 255)]
    for i in range(18):
        cx = 56 + i * 84
        col = vcols[i % len(vcols)]
        dr.rectangle((cx - 5, 42, cx + 5, 110), fill=col)
        dr.ellipse((cx - 22, 102, cx + 22, 154), fill=col)
        dr.ellipse((cx - 28, 144, cx + 28, 212), fill=col)
    save_2x(im, "tex_wlis_violin_banner.png")

    # 15. Main Office Welcome & Red Devils Heritage Plaque
    W, H = 1280, 480
    im = Image.new("RGBA", (W, H), CHARCOAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, W - 18, H - 18), outline=RED, width=12)
    center_text(dr, 68, "WELCOME TO", fnt(FONT_BOLD, 44), GOLD, W)
    center_text(dr, 144, "WEST LAFAYETTE INTERMEDIATE SCHOOL", fnt(FONT_BOLD, 54), WHITE, W)
    dr.line((200, 238, W - 200, 238), fill=RED, width=6)
    center_text(dr, 272, "MAIN OFFICE  •  VISITOR CHECK-IN", fnt(FONT_BOLD, 44), WHITE, W)
    center_text(dr, 356, "GRADES 4–6  •  WEST LAFAYETTE RED DEVILS", fnt(FONT_REG, 36), (210, 214, 220, 255), W)
    save_2x(im, "tex_wlis_office_plaque.png")

    # 16. Cafeteria Serving Menu & Daily Lunch Board
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (28, 32, 38, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((12, 12, W - 12, H - 12), outline=RED, width=8)
    dr.rectangle((22, 22, W - 22, 110), fill=RED)
    center_text(dr, 40, "RED DEVIL CAFE  •  DAILY LUNCH MENU", fnt(FONT_BOLD, 42), WHITE, W)
    items = [
        "ENTREE:  Roasted Chicken, Whole-Grain Pasta or Cheese Pizza",
        "SALAD BAR:  Fresh Indiana Greens, Carrots & Seasonal Fruit",
        "SIDES:  Steamed Broccoli, Sweet Corn & Whole-Grain Roll",
        "BEVERAGES:  Low-Fat White or Chocolate Milk & Cold Water",
    ]
    for i, ln in enumerate(items):
        dr.text((48, 152 + i * 78), ln, font=fnt(FONT_REG, 28), fill=WHITE)
    save_2x(im, "tex_wlis_cafe_menu.png")

    # 17. Student Chromebook Active Learning Screen
    W, H = 512, 320
    im = Image.new("RGBA", (W, H), (242, 246, 252, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 56), fill=BLUE)
    dr.text((22, 14), "WLCSC Student Portal — Grade 5", font=fnt(FONT_BOLD, 24), fill=WHITE)
    dr.rectangle((26, 78, 240, 288), fill=(224, 234, 248, 255), outline=BLUE, width=3)
    dr.rectangle((262, 78, 486, 176), fill=(252, 232, 230, 255), outline=RED, width=3)
    dr.rectangle((262, 194, 486, 288), fill=(226, 244, 230, 255), outline=GREEN, width=3)
    save_2x(im, "tex_wlis_chromebook.png")

    # 18. Illuminated Red EXIT Sign
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (240, 242, 245, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=CHARCOAL, width=10)
    center_text(dr, 44, "EXIT", fnt(FONT_BOLD, 136), RED, W)
    save_2x(im, "tex_wlis_exit_sign.png")


def main():
    gen_exterior_and_flags()
    gen_commons_and_gym_textures()
    gen_classroom_and_office_textures()


if __name__ == "__main__":
    main()
