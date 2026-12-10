"""Generate 19 crisp 2x-supersampled TrueType RGBA textures for Rank 221: Zeta Beta Tau (900 David Ross Rd, FID 762)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parents[1] / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_BOLD  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG   = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NAVY      = (16, 46, 108, 255)      # ZBT Official Medium Blue / Navy
ROYAL     = (26, 78, 168, 255)      # ZBT Royal Blue
GOLD      = (208, 166, 56, 255)     # ZBT & Purdue Old Gold
CREAM     = (244, 240, 232, 255)
SILVER    = (202, 200, 194, 255)
CHARCOAL  = (30, 32, 36, 255)
SLATE     = (82, 86, 94, 255)
WHITE     = (250, 250, 248, 255)
CRIMSON   = (162, 24, 38, 255)


def fnt(path, size):
    return ImageFont.truetype(path, size)


def draw_centered(dr, y, text, font, fill, W):
    bb = dr.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    dr.text(((W - tw) / 2.0, y), text, font=font, fill=fill)


def save_2x(im: Image.Image, name: str, w: int, h: int):
    im.resize((w, h), Image.LANCZOS).save(OUT_DIR / name)
    print(f"  GENERATED {name:34s} ({w}x{h})")


def main():
    # 1. Brushed-Silver Lawn Monument Sign ("Z B T / ALPHA ALPHA CHAPTER / est. 1916 / 900 David Ross Road" — sv_02!)
    W, H = 1280, 1024
    im = Image.new("RGBA", (W, H), (192, 190, 184, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, H, 6):
        c = 188 + (y % 18) // 3
        dr.line([0, y, W, y], fill=(c, c - 2, c - 6, 255), width=2)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(120, 118, 114, 255), width=8)
    draw_centered(dr, 120, "Z  B  T", fnt(FONT_SERIF, 240), (24, 26, 30, 255), W)
    draw_centered(dr, 450, "ALPHA ALPHA CHAPTER", fnt(FONT_BOLD, 64), (48, 50, 56, 255), W)
    draw_centered(dr, 545, "est. 1916", fnt(FONT_SERIF, 50), (62, 64, 70, 255), W)
    dr.line([240, 648, W - 240, 648], fill=(95, 95, 95, 255), width=4)
    draw_centered(dr, 710, "900 David Ross Road", fnt(FONT_REG, 62), (34, 36, 40, 255), W)
    save_2x(im, "ZBT_Monument_Sign_Tex.png", 640, 512)

    # 2. Transparent-Alpha Raised White Serif "ZBT" Spandrel Letters (sv_02_zoom, sv_04_zoom!)
    W, H = 1280, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    draw_centered(dr, 65, "Z B T", fnt(FONT_SERIF, 280), (248, 248, 245, 255), W)
    save_2x(im, "ZBT_Facade_Letters_Tex.png", 640, 240)

    # 3. Transparent-Alpha Gold & White ZBT Diamond Crest for SW Blind Brick Wall (sv_06_zoom, sv_07_zoom!)
    W, H = 768, 1024
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    outer = [(cx, 48), (W - 64, cy), (cx, H - 48), (64, cy)]
    inner = [(cx, 108), (W - 122, cy), (cx, H - 108), (122, cy)]
    dr.polygon(outer, fill=GOLD, outline=WHITE, width=10)
    dr.polygon(inner, fill=NAVY, outline=GOLD, width=8)
    draw_centered(dr, cy - 115, "ΖΒΤ", fnt(FONT_SERIF, 148), GOLD, W)
    draw_centered(dr, cy + 75, "1898", fnt(FONT_BOLD, 56), CREAM, W)
    save_2x(im, "ZBT_Diamond_Crest_Tex.png", 384, 512)

    # 4. Bright White TPO Roof Graphic w/ Authentic Giant Painted "Z B T" & "A A" (indiana_ortho_6in_zbt.jpg!)
    W, H = 2048, 640
    im = Image.new("RGBA", (W, H), (226, 224, 218, 255))
    dr = ImageDraw.Draw(im)
    for x in range(0, W, 128):
        dr.line([x, 0, x, H], fill=(212, 210, 204, 255), width=3)
    # Giant weathered dark-gray painted "Z B T" on NW half & "A A" on SE half matching 6-in ortho!
    f_big = fnt(FONT_REG, 195)
    dr.text((760, 72), "Z B T", font=f_big, fill=(96, 98, 104, 255))
    dr.text((840, 355), "A A", font=f_big, fill=(96, 98, 104, 255))
    save_2x(im, "ZBT_Roof_Painted_Tex.png", 1024, 320)

    # 5. Crisp 50-Star American Flag (sv_06_zoom flagpole!)
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for si in range(13):
        if si % 2 == 0:
            dr.rectangle([0, int(si * sh), W, int((si + 1) * sh) + 1], fill=CRIMSON)
    cw, ch = int(W * 0.40), int(7 * sh)
    dr.rectangle([0, 0, cw, ch], fill=(22, 42, 92, 255))
    def _star(sx, sy, ro, ri):
        pts = [(sx + (ro if k % 2 == 0 else ri) * math.cos(-math.pi / 2 + k * math.pi / 5),
                sy + (ro if k % 2 == 0 else ri) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
        dr.polygon(pts, fill=WHITE)
    for row in range(9):
        nc = 6 if row % 2 == 0 else 5
        sy = (row + 0.75) * (ch / 9.5)
        for col in range(nc):
            _star((col + (0.65 if nc == 6 else 1.15)) * (cw / 6.3), sy, 15.0, 6.2)
    save_2x(im, "ZBT_US_Flag_Tex.png", 640, 360)

    # 6. Outdoor Basketball Backboard w/ Shooter's Square & "Z B T" Stencil (sv_04_zoom!)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (222, 232, 240, 210))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, W - 18, H - 18], outline=WHITE, width=18)
    dr.rectangle([330, 310, W - 330, H - 48], outline=(235, 92, 24, 255), width=14)
    draw_centered(dr, 95, "Z   B   T", fnt(FONT_SERIF, 132), NAVY, W)
    save_2x(im, "ZBT_Backboard_Tex.png", 512, 320)

    # 7. Foyer Entry Plaque ("ZETA BETA TAU • ALPHA ALPHA • EST. 1916")
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), NAVY)
    dr = ImageDraw.Draw(im)
    dr.rectangle([36, 36, W - 36, H - 36], outline=GOLD, width=12)
    dr.rectangle([62, 62, W - 62, H - 62], outline=CREAM, width=4)
    draw_centered(dr, 120, "Ζ  Β  Τ", fnt(FONT_SERIF, 195), GOLD, W)
    draw_centered(dr, 380, "ZETA BETA TAU", fnt(FONT_SERIF, 96), CREAM, W)
    draw_centered(dr, 520, "ALPHA ALPHA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 42), GOLD, W)
    draw_centered(dr, 635, "POWERHOUSE OF EXCELLENCE  •  CHARTERED 1916", fnt(FONT_REG, 36), CREAM, W)
    draw_centered(dr, 735, "900 DAVID ROSS ROAD  •  WEST LAFAYETTE, IN", fnt(FONT_REG, 32), SILVER, W)
    save_2x(im, "ZBT_Entry_Plaque_Tex.png", 700, 450)

    # 8. Alpha Alpha Chapter Composite Wall
    W, H = 1600, 1100
    im = Image.new("RGBA", (W, H), (22, 30, 48, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=10)
    draw_centered(dr, 65, "ZETA BETA TAU  •  ALPHA ALPHA CHAPTER", fnt(FONT_SERIF, 54), GOLD, W)
    draw_centered(dr, 142, "PURDUE UNIVERSITY  •  2025–2026 COMPOSITE", fnt(FONT_BOLD, 34), CREAM, W)
    for r in range(5):
        for c in range(11):
            x0, y0 = 115 + c * 126, 225 + r * 158
            dr.rectangle([x0, y0, x0 + 96, y0 + 124], fill=(224, 228, 236, 255), outline=GOLD, width=3)
            dr.ellipse([x0 + 26, y0 + 18, x0 + 70, y0 + 62], fill=(64, 72, 92, 255))
            dr.pieslice([x0 + 10, y0 + 64, x0 + 86, y0 + 134], 180, 360, fill=NAVY)
    save_2x(im, "ZBT_Composite_Tex.png", 800, 550)

    # 9. Framed "THE CREDO OF ZETA BETA TAU" Overmantel Heritage Plaque
    W, H = 1400, 1000
    im = Image.new("RGBA", (W, H), CREAM)
    dr = ImageDraw.Draw(im)
    dr.rectangle([40, 40, W - 40, H - 40], outline=NAVY, width=14)
    dr.rectangle([68, 68, W - 68, H - 68], outline=GOLD, width=6)
    draw_centered(dr, 105, "ZETA BETA TAU FRATERNITY", fnt(FONT_SERIF, 62), NAVY, W)
    cx, cy = W // 2, 415
    dr.polygon([(cx, cy - 165), (cx + 150, cy), (cx, cy + 165), (cx - 150, cy)], fill=NAVY, outline=GOLD, width=10)
    draw_centered(dr, cy - 52, "ΖΒΤ", fnt(FONT_SERIF, 82), GOLD, W)
    draw_centered(dr, 635, "INTELLECTUAL AWARENESS • SOCIAL RESPONSIBILITY", fnt(FONT_BOLD, 36), CHARCOAL, W)
    draw_centered(dr, 710, "INTEGRITY  •  BROTHERLY LOVE", fnt(FONT_SERIF, 44), ROYAL, W)
    draw_centered(dr, 815, "ALPHA ALPHA CHAPTER  •  PURDUE UNIVERSITY  •  EST. 1916", fnt(FONT_REG, 32), SLATE, W)
    save_2x(im, "ZBT_Credo_Tex.png", 700, 500)

    # 10. Grand Chapter & Dining Great Hall Ceremonial Banner (generous margins inside gold border!)
    W, H = 1800, 720
    im = Image.new("RGBA", (W, H), NAVY)
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=GOLD, width=14)
    dr.rectangle([68, 68, W - 68, H - 68], outline=CREAM, width=4)
    draw_centered(dr, 145, "ZBT  •  ZETA BETA TAU  •  ZBT", fnt(FONT_SERIF, 78), GOLD, W)
    draw_centered(dr, 325, "ALPHA ALPHA CHAPTER  —  PURDUE UNIVERSITY", fnt(FONT_BOLD, 50), CREAM, W)
    draw_centered(dr, 465, "A BROTHERHOOD OF PERSPECTIVE  •  EST. 1916", fnt(FONT_SERIF, 44), GOLD, W)
    save_2x(im, "ZBT_Chapter_Banner_Tex.png", 900, 360)

    # 11. Academic Study Library Whiteboard ("ALPHA ALPHA ACADEMIC EXCELLENCE CENTER")
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=CHARCOAL, width=8)
    dr.rectangle([40, 40, W - 40, 165], fill=NAVY)
    draw_centered(dr, 70, "ALPHA ALPHA ACADEMIC EXCELLENCE CENTER", fnt(FONT_BOLD, 54), GOLD, W)
    rows = [
        ("QUIET STUDY HOURS:",  "SUN–THU  7:00 PM – 11:00 PM"),
        ("CHAPTER GPA GOAL:",   "3.50+  •  DEAN'S LIST BROTHERS"),
        ("ENGINEERING TUTORS:", "ME 200 • ECE 20001 • MA 261 • CS 180"),
        ("PHILANTHROPY:",       "CHILDREN'S MIRACLE NETWORK • GIFT OF LIFE"),
        ("WEEKLY SCHEDULE:",    "CHAPTER SUN 7 PM  •  STUDY TABLES TUE/THU"),
    ]
    for i, (k, v) in enumerate(rows):
        yy = 215 + i * 124
        dr.text((90, yy), k, font=fnt(FONT_BOLD, 38), fill=ROYAL)
        dr.text((640, yy), v, font=fnt(FONT_REG, 36), fill=CHARCOAL)
        dr.line([80, yy + 74, W - 80, yy + 74], fill=(214, 220, 228, 255), width=3)
    save_2x(im, "ZBT_Study_Board_Tex.png", 800, 450)

    # 12. Great Hall Artwork 1: Purdue Bell Tower Watercolor
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (236, 234, 226, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=NAVY, width=10)
    dr.rectangle([68, 68, W - 68, 725], fill=(162, 198, 228, 255))
    dr.rectangle([68, 560, W - 68, 725], fill=(92, 136, 78, 255))
    dr.rectangle([615, 175, 785, 620], fill=(166, 72, 54, 255), outline=(92, 42, 32, 255), width=4)
    dr.polygon([(600, 175), (700, 105), (800, 175)], fill=(78, 84, 92, 255))
    dr.ellipse([660, 220, 740, 300], fill=CREAM, outline=GOLD, width=6)
    for tx, ty, r, col in [(330, 520, 105, (64, 112, 56, 255)), (490, 535, 88, (206, 152, 46, 255)),
                           (925, 530, 96, (186, 84, 42, 255)), (1085, 520, 105, (56, 102, 52, 255))]:
        dr.ellipse([tx - r, ty - r, tx + r, ty + r], fill=col)
    draw_centered(dr, 760, "PURDUE BELL TOWER  •  WEST LAFAYETTE", fnt(FONT_SERIF, 44), CHARCOAL, W)
    save_2x(im, "ZBT_Dining_BellTower_Tex.png", 700, 450)

    # 13. Great Hall Artwork 2: Iconic Purdue Water Tower & David Ross Road Heritage Print!
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (236, 234, 226, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=GOLD, width=10)
    dr.rectangle([68, 68, W - 68, 725], fill=(138, 182, 224, 255))
    dr.rectangle([68, 575, W - 68, 725], fill=(78, 128, 68, 255))
    # Iconic Purdue white water tower pillars & spherical tank w/ Boilermaker P!
    for lx in (590, 650, 750, 810):
        dr.rectangle([lx - 12, 340, lx + 12, 600], fill=(238, 236, 228, 255), outline=(140, 144, 150, 255), width=3)
    dr.rectangle([668, 340, 732, 600], fill=(224, 220, 210, 255))
    dr.ellipse([520, 125, 880, 365], fill=(246, 246, 242, 255), outline=(148, 152, 158, 255), width=5)
    draw_centered(dr, 190, "P", fnt(FONT_SERIF, 120), GOLD, W)
    draw_centered(dr, 760, "PURDUE WATER TOWER  •  900 DAVID ROSS RD", fnt(FONT_SERIF, 42), NAVY, W)
    save_2x(im, "ZBT_Dining_WaterTower_Tex.png", 700, 450)

    # 14. Corridor Bulletin Board ("ALPHA ALPHA • HOUSE ANNOUNCEMENTS")
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (176, 134, 88, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, W - 30, H - 30], outline=(82, 54, 30, 255), width=18)
    dr.rectangle([85, 80, W - 85, 200], fill=NAVY)
    draw_centered(dr, 110, "ALPHA ALPHA  •  HOUSE ANNOUNCEMENTS", fnt(FONT_BOLD, 54), GOLD, W)
    notes = [
        (90,  245, 580, 515, (250, 248, 232, 255), "INTRAMURAL SPORTS",  "BASKETBALL ON NE COURT\nSIGN UP BY FRIDAY 5 PM"),
        (630, 245, 1310, 515, (240, 246, 252, 255), "DINNER & HOUSE DUTIES", "CHEF DINNER 6:00 PM MON–THU\nHOUSE WORKDAY SAT 10 AM"),
        (90,  555, 760, 825, (250, 244, 224, 255), "GIFT OF LIFE DRIVE", "BOILERMAKER PHILANTHROPY\nMEET ON FRONT DECK 9 AM"),
        (810, 555, 1310, 825, (238, 242, 250, 255), "ALUMNI HOMECOMING",  "TAILGATE AT 900 DAVID ROSS\nALL BROTHERS WELCOME!"),
    ]
    for x0, y0, x1, y1, bg, title, body in notes:
        dr.rectangle([x0, y0, x1, y1], fill=bg, outline=(120, 114, 106, 255), width=4)
        dr.text((x0 + 28, y0 + 24), title, font=fnt(FONT_BOLD, 34), fill=NAVY)
        dr.multiline_text((x0 + 28, y0 + 88), body, font=fnt(FONT_REG, 30), fill=CHARCOAL, spacing=14)
    save_2x(im, "ZBT_Hall_Bulletin_Tex.png", 700, 450)

    # 15. Suite Art 1 ("Ζ Β Τ • ZETA BETA TAU • BOILER UP!" w/ generous margins!)
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (242, 244, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([48, 48, W - 48, H - 48], outline=NAVY, width=16)
    dr.rectangle([82, 82, W - 82, H - 82], outline=GOLD, width=6)
    draw_centered(dr, 200, "Ζ Β Τ", fnt(FONT_SERIF, 220), NAVY, W)
    draw_centered(dr, 540, "ZETA BETA TAU", fnt(FONT_SERIF, 68), CHARCOAL, W)
    draw_centered(dr, 705, "PURDUE UNIVERSITY", fnt(FONT_BOLD, 54), (176, 138, 56, 255), W)
    draw_centered(dr, 830, "900 DAVID ROSS ROAD", fnt(FONT_REG, 46), SLATE, W)
    draw_centered(dr, 975, "BOILER UP!", fnt(FONT_BOLD, 76), ROYAL, W)
    save_2x(im, "ZBT_Suite_Art_1_Tex.png", 512, 640)

    # 16. Suite Art 2 (Unique Vintage Purdue Boilermakers Poster — zero duplicate!)
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (24, 26, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([44, 44, W - 44, H - 44], outline=GOLD, width=14)
    dr.rectangle([76, 76, W - 76, H - 76], outline=ROYAL, width=6)
    draw_centered(dr, 145, "PURDUE", fnt(FONT_SERIF, 138), GOLD, W)
    draw_centered(dr, 315, "BOILERMAKERS", fnt(FONT_BOLD, 72), CREAM, W)
    dr.ellipse([372, 465, 652, 745], fill=(38, 42, 52, 255), outline=GOLD, width=14)
    dr.ellipse([438, 531, 586, 679], fill=NAVY, outline=GOLD, width=8)
    for sp in range(8):
        ang = sp * math.pi / 4.0
        dr.line([512 + 74 * math.cos(ang), 605 + 74 * math.sin(ang),
                 512 + 136 * math.cos(ang), 605 + 136 * math.sin(ang)], fill=GOLD, width=8)
    draw_centered(dr, 578, "P", fnt(FONT_SERIF, 74), GOLD, W)
    draw_centered(dr, 815, "EVER GRATEFUL • EVER TRUE", fnt(FONT_BOLD, 46), GOLD, W)
    draw_centered(dr, 920, "ALPHA ALPHA HOUSE • EST. 1916", fnt(FONT_REG, 38), CREAM, W)
    draw_centered(dr, 1025, "WEST LAFAYETTE, INDIANA", fnt(FONT_BOLD, 42), (140, 178, 236, 255), W)
    save_2x(im, "ZBT_Suite_Art_2_Tex.png", 512, 640)

    # 17. Printed Musical Sheet Music ("HAIL PURDUE!")
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (250, 247, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.line([W // 2, 24, W // 2, H - 24], fill=(190, 184, 170, 255), width=4)
    draw_centered(dr, 32, "HAIL PURDUE!  •  ALPHA ALPHA", fnt(FONT_SERIF, 30), CHARCOAL, W // 2)
    draw_centered(dr, 32, "ALLEGRO MAESTOSO", fnt(FONT_SERIF, 28), CHARCOAL, W + W // 2)
    for page_x in (48, W // 2 + 40):
        pw = W // 2 - 88
        for st in range(4):
            y0 = 105 + st * 124
            for ln in range(5):
                dr.line([page_x, y0 + ln * 14, page_x + pw, y0 + ln * 14], fill=(42, 42, 44, 255), width=2)
            for bx in (0, pw // 3, (2 * pw) // 3, pw):
                dr.line([page_x + bx, y0, page_x + bx, y0 + 56], fill=(42, 42, 44, 255), width=3)
            for ni in range(9):
                nx = page_x + 32 + ni * ((pw - 56) // 9)
                ny = y0 + ((st * 3 + ni * 2) % 5) * 14
                dr.ellipse([nx - 8, ny - 6, nx + 8, ny + 6], fill=(28, 28, 30, 255))
                dr.line([nx + 7, ny, nx + 7, ny - 38], fill=(28, 28, 30, 255), width=3)
    save_2x(im, "ZBT_Sheet_Music_Tex.png", 512, 320)

    # 18. Study Laptop Screen
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (244, 247, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=NAVY)
    dr.text((32, 18), "PURDUE BRIGHTSPACE  •  ENGINEERING NOTES", font=fnt(FONT_BOLD, 28), fill=WHITE)
    dr.rectangle([36, 98, 480, 590], fill=WHITE, outline=(196, 206, 214, 255), width=4)
    dr.rectangle([510, 98, W - 36, 590], fill=WHITE, outline=(196, 206, 214, 255), width=4)
    for k in range(9):
        yy = 135 + k * 48
        dr.rectangle([62, yy, 320 + (k * 37) % 130, yy + 18], fill=(142, 152, 164, 255))
    dr.ellipse([610, 180, 880, 450], fill=ROYAL, outline=CHARCOAL, width=8)
    dr.pieslice([610, 180, 880, 450], 0, 130, fill=GOLD)
    save_2x(im, "ZBT_Laptop_Screen_Tex.png", 512, 320)

    # 19. Rec Room Welcome TV Screen
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (18, 24, 42, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=GOLD, width=8)
    draw_centered(dr, 115, "WELCOME TO ZETA BETA TAU", fnt(FONT_SERIF, 62), CREAM, W)
    draw_centered(dr, 240, "ALPHA ALPHA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 42), (140, 182, 244, 255), W)
    dr.rectangle([140, 355, W - 140, 555], fill=(22, 54, 118, 255), outline=GOLD, width=4)
    draw_centered(dr, 398, "SUNDAY CHAPTER 7:00 PM  •  BOILERMAKER GAME DAY", fnt(FONT_BOLD, 34), CREAM, W)
    draw_centered(dr, 472, "900 DAVID ROSS ROAD  •  ESTABLISHED 1916", fnt(FONT_REG, 34), GOLD, W)
    save_2x(im, "ZBT_TV_Screen_Tex.png", 640, 360)

    # 20. Ceremonial ZBT Chapter Flag (Gold & White ZBT Diamond Crest on Royal-Blue Field, int_12!)
    W, H = 900, 1400
    im = Image.new("RGBA", (W, H), ROYAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=18)
    dr.rectangle([62, 62, W - 62, H - 62], outline=CREAM, width=5)
    cx, cy = W // 2, 540
    dr.polygon([(cx, cy - 300), (cx + 280, cy), (cx, cy + 300), (cx - 280, cy)], fill=NAVY, outline=GOLD, width=18)
    draw_centered(dr, cy - 115, "Z B T", fnt(FONT_SERIF, 132), GOLD, W)
    draw_centered(dr, cy + 55, "1898", fnt(FONT_BOLD, 64), CREAM, W)
    draw_centered(dr, 980, "ALPHA ALPHA", fnt(FONT_SERIF, 78), GOLD, W)
    draw_centered(dr, 1105, "PURDUE  •  EST. 1916", fnt(FONT_BOLD, 48), CREAM, W)
    save_2x(im, "ZBT_Flag_Ceremonial_Tex.png", 450, 700)

    # 21. 2F Commercial Fraternity Kitchen Weekly Dining Menu & Steward Notice Board (int_05!)
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), CREAM)
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=NAVY, width=12)
    dr.rectangle([48, 48, W - 48, 175], fill=NAVY)
    draw_centered(dr, 78, "ALPHA ALPHA  •  WEEKLY DINING MENU", fnt(FONT_BOLD, 54), GOLD, W)
    menu = [
        ("MONDAY:",    "Grilled Chicken Alfredo, Caesar Salad & Garlic Bread"),
        ("TUESDAY:",   "Steak & Chicken Fajita Bar, Spanish Rice & Churros"),
        ("WEDNESDAY:", "Slow-Braised Pot Roast, Mashed Potatoes & Green Beans"),
        ("THURSDAY:",  "Boilermaker Burger Night, Fries & Fresh Fruit Bowl"),
        ("FRIDAY:",    "Chef's Smoked Brisket, Mac & Cheese & Cornbread"),
        ("STEWARD:",   "Sanitize Prep Island & Restock Servery After Dinner"),
    ]
    for i, (day, meal) in enumerate(menu):
        yy = 212 + i * 108
        dr.text((80, yy), day, font=fnt(FONT_BOLD, 34), fill=ROYAL)
        dr.text((350, yy), meal, font=fnt(FONT_REG, 32), fill=CHARCOAL)
        dr.line([75, yy + 64, W - 75, yy + 64], fill=(210, 206, 198, 255), width=3)
    save_2x(im, "ZBT_Kitchen_Menu_Tex.png", 700, 450)


if __name__ == "__main__":
    main()
