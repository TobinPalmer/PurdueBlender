"""Generate 14 crisp 2x-supersampled TrueType RGBA textures for Alpha Sigma Phi (951 David Ross Rd, FID 763)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path(__file__).resolve().parents[1] / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, sz):
    try:
        return ImageFont.truetype(path, sz)
    except Exception:
        return ImageFont.load_default()


def save_2x(img, name, out_w, out_h):
    img.resize((out_w, out_h), Image.LANCZOS).save(TEX_DIR / name, format="PNG")
    print(f"  GENERATED {name:34s} ({out_w}x{out_h})")


def draw_centered(dr, y, text, font, fill, w):
    bb = dr.textbbox((0, 0), text, font=font)
    dr.text(((w - (bb[2] - bb[0])) * 0.5, y), text, font=font, fill=fill)


def main():
    CARDINAL = (158, 27, 50, 255)
    DARK_RED = (114, 18, 36, 255)
    STONE = (112, 116, 122, 255)
    GOLD = (212, 178, 98, 255)
    CREAM = (246, 242, 234, 255)
    CHARCOAL = (32, 34, 38, 255)

    # 1. Carved Indiana Limestone Lawn Monument Sign ("Α Σ Φ / ALPHA SIGMA PHI / 951", sv_02!)
    W, H = 1280, 960
    im = Image.new("RGBA", (W, H), (196, 186, 168, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=(118, 108, 94, 255), width=14)
    dr.rectangle([72, 72, W - 72, H - 72], outline=CARDINAL, width=6)
    draw_centered(dr, 125, "Α  Σ  Φ", fnt(FONT_SERIF, 188), (54, 48, 44, 255), W)
    draw_centered(dr, 385, "ALPHA SIGMA PHI", fnt(FONT_SERIF, 82), DARK_RED, W)
    dr.line([180, 515, W - 180, 515], fill=(118, 108, 94, 255), width=5)
    draw_centered(dr, 560, "ALPHA PI CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 42), (66, 62, 58, 255), W)
    draw_centered(dr, 685, "9 5 1   DAVID ROSS ROAD", fnt(FONT_SERIF, 62), (48, 44, 40, 255), W)
    save_2x(im, "ASP_Monument_Sign_Tex.png", 640, 480)

    # 2. Iconic Cardinal-Red "AlphaSig" Front Patio Display (sv_02, sv_03, sv_04!)
    W, H = 1536, 640
    im = Image.new("RGBA", (W, H), CARDINAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle([32, 32, W - 32, H - 32], outline=(248, 246, 242, 255), width=12)
    draw_centered(dr, 110, "AlphaSig", fnt(FONT_SERIF, 236), (252, 250, 246, 255), W)
    draw_centered(dr, 445, "PURDUE UNIVERSITY  •  EST. 1939", fnt(FONT_BOLD, 56), (242, 224, 180, 255), W)
    save_2x(im, "ASP_AlphaSig_Bench_Tex.png", 768, 320)

    # 3. Entry Foyer Crest Plaque
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), CHARCOAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=14)
    dr.rectangle([72, 72, W - 72, H - 72], outline=CARDINAL, width=6)
    draw_centered(dr, 115, "Α Σ Φ", fnt(FONT_SERIF, 168), GOLD, W)
    draw_centered(dr, 340, "ALPHA SIGMA PHI", fnt(FONT_SERIF, 92), CREAM, W)
    draw_centered(dr, 490, "ALPHA PI CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 46), (222, 174, 182, 255), W)
    dr.line([200, 585, W - 200, 585], fill=GOLD, width=4)
    draw_centered(dr, 635, "TO BETTER THE MAN  •  CHARTERED 1939", fnt(FONT_SERIF, 44), GOLD, W)
    draw_centered(dr, 725, "951 DAVID ROSS ROAD  •  BUILT 1966", fnt(FONT_REG, 36), (196, 198, 202, 255), W)
    save_2x(im, "ASP_Entry_Crest_Tex.png", 700, 450)

    # 4. Alpha Pi Chapter Composite Photo Wall
    W, H = 1600, 1100
    im = Image.new("RGBA", (W, H), (30, 28, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=10)
    draw_centered(dr, 78, "ALPHA SIGMA PHI  •  ALPHA PI CHAPTER", fnt(FONT_SERIF, 56), CREAM, W)
    draw_centered(dr, 158, "PURDUE UNIVERSITY  •  2025–2026 COMPOSITE", fnt(FONT_BOLD, 36), (218, 128, 142, 255), W)
    for r in range(5):
        for c in range(10):
            px, py = 135 + c * 140, 250 + r * 155
            dr.ellipse([px - 42, py - 52, px + 42, py + 52], fill=(214, 196, 180, 255), outline=GOLD, width=3)
            dr.ellipse([px - 18, py - 30, px + 18, py + 8], fill=(154, 116, 98, 255))
            dr.chord([px - 32, py + 8, px + 32, py + 56], 180, 360, fill=CARDINAL if (r + c) % 2 == 0 else (64, 68, 76, 255))
    save_2x(im, "ASP_Composite_Tex.png", 800, 550)

    # 5. Formal Parlor Fireplace Overmantel Phoenix Coat of Arms
    W, H = 1400, 1000
    im = Image.new("RGBA", (W, H), CREAM)
    dr = ImageDraw.Draw(im)
    dr.rectangle([44, 44, W - 44, H - 44], outline=GOLD, width=14)
    dr.rectangle([72, 72, W - 72, H - 72], outline=CARDINAL, width=6)
    draw_centered(dr, 115, "ALPHA SIGMA PHI FRATERNITY", fnt(FONT_SERIF, 66), CHARCOAL, W)
    cx, cy = W // 2, 465
    dr.polygon([(cx - 165, cy - 170), (cx + 165, cy - 170), (cx + 152, cy + 45), (cx, cy + 200), (cx - 152, cy + 45)],
               fill=CARDINAL, outline=GOLD, width=12)
    dr.polygon([(cx - 118, cy - 130), (cx + 118, cy - 130), (cx + 108, cy + 28), (cx, cy + 148), (cx - 108, cy + 28)],
               fill=CHARCOAL)
    draw_centered(dr, cy - 75, "Α Σ Φ", fnt(FONT_SERIF, 116), GOLD, W)
    draw_centered(dr, 735, "CAUSA LATET VIS EST NOTISSIMA", fnt(FONT_SERIF, 44), DARK_RED, W)
    draw_centered(dr, 815, "ALPHA PI CHAPTER  •  PURDUE UNIVERSITY  •  EST. 1939", fnt(FONT_BOLD, 34), STONE, W)
    save_2x(im, "ASP_Phoenix_Crest_Tex.png", 700, 500)

    # 6. L3 Executive Chapter & Ritual Room Banner (generous inset margins inside double border!)
    W, H = 1800, 720
    im = Image.new("RGBA", (W, H), DARK_RED)
    dr = ImageDraw.Draw(im)
    dr.rectangle([40, 40, W - 40, H - 40], outline=GOLD, width=12)
    dr.rectangle([68, 68, W - 68, H - 68], outline=(188, 192, 198, 255), width=6)
    draw_centered(dr, 145, "ΑΣΦ  •  ALPHA SIGMA PHI  •  ΑΣΦ", fnt(FONT_SERIF, 76), CREAM, W)
    draw_centered(dr, 325, "ALPHA PI CHAPTER  —  PURDUE UNIVERSITY", fnt(FONT_BOLD, 52), (226, 228, 232, 255), W)
    draw_centered(dr, 455, "TO BETTER THE MAN  •  FOUNDED 1845", fnt(FONT_SERIF, 44), GOLD, W)
    save_2x(im, "ASP_Ritual_Banner_Tex.png", 900, 360)

    # 7. Academic Study Library Board (clean column spacing & generous right margin!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, 170], fill=CARDINAL)
    draw_centered(dr, 68, "ALPHA PI ACADEMIC EXCELLENCE CENTER", fnt(FONT_BOLD, 54), (255, 255, 255, 255), W)
    dr.rectangle([38, 188, W - 38, H - 38], outline=CHARCOAL, width=8)
    lines = [
        ("QUIET STUDY HOURS:", "SUN–THU  7:00 PM – 11:00 PM"),
        ("CHAPTER GPA GOAL:",  "3.50+  •  DEAN'S LIST BROTHERS"),
        ("ENGINEERING HELP:",  "ME 200 • ECE 20001 • MA 261 • CS 180"),
        ("PHILANTHROPY:",      "RAINN  •  SHATTERPROOF  •  BIG BROTHERS"),
        ("WEEKLY SCHEDULE:",   "CHAPTER SUN 7PM  •  STUDY TABLES TUE/THU"),
    ]
    for i, (k, v) in enumerate(lines):
        yy = 248 + i * 116
        dr.text((82, yy), k, font=fnt(FONT_BOLD, 34), fill=DARK_RED)
        dr.text((570, yy), v, font=fnt(FONT_REG, 32), fill=(48, 50, 54, 255))
        if i < len(lines) - 1:
            dr.line([80, yy + 72, W - 80, yy + 72], fill=(212, 214, 218, 255), width=3)
    save_2x(im, "ASP_Study_Board_Tex.png", 800, 450)

    # 8. Unique Dining Hall Art #1: Purdue Bell Tower Watercolor
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), CREAM)
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=12)
    dr.rectangle([86, 86, W - 86, 610], fill=(182, 208, 228, 255))
    dr.rectangle([86, 560, W - 86, 700], fill=(108, 144, 92, 255))
    cx = W // 2
    dr.rectangle([cx - 58, 160, cx + 58, 620], fill=(158, 86, 62, 255), outline=(104, 54, 38, 255), width=4)
    dr.rectangle([cx - 68, 145, cx + 68, 175], fill=(216, 204, 182, 255))
    dr.rectangle([cx - 32, 205, cx + 32, 315], fill=(238, 232, 218, 255))
    dr.ellipse([cx - 28, 345, cx + 28, 401], fill=(246, 242, 232, 255), outline=(44, 42, 40, 255), width=5)
    for tx, ty, tr, col in [(270, 480, 110, (72, 120, 68, 255)), (440, 505, 90, (210, 152, 62, 255)),
                            (960, 505, 95, (186, 68, 56, 255)), (1130, 480, 115, (64, 112, 62, 255))]:
        dr.rectangle([tx - 12, ty + 60, tx + 12, 640], fill=(102, 74, 52, 255))
        dr.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=col)
    draw_centered(dr, 735, "PURDUE BELL TOWER  •  WEST LAFAYETTE", fnt(FONT_SERIF, 46), CHARCOAL, W)
    save_2x(im, "ASP_Dining_BellTower_Tex.png", 700, 450)

    # 9. Unique Dining Hall Art #2: Ross-Ade & Boilermaker Heritage Print
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (34, 36, 40, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=12)
    dr.rectangle([90, 90, W - 90, 560], fill=(42, 92, 54, 255), outline=GOLD, width=4)
    for x in range(180, W - 120, 110):
        dr.line([x, 94, x, 556], fill=(240, 240, 236, 255), width=4)
    draw_centered(dr, 250, "PURDUE", fnt(FONT_SERIF, 136), GOLD, W)
    draw_centered(dr, 615, "ROSS–ADE STADIUM  •  DAVID ROSS ROAD", fnt(FONT_SERIF, 50), CREAM, W)
    draw_centered(dr, 710, "ALPHA PI CHAPTER BROTHERHOOD  •  EST. 1939", fnt(FONT_BOLD, 36), (210, 178, 108, 255), W)
    save_2x(im, "ASP_Dining_RossAde_Tex.png", 700, 450)

    # 10. L2 Corridor Bulletin Board (1979 Tomahawk Hallway Homage!)
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (176, 132, 86, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([32, 32, W - 32, H - 32], outline=(92, 58, 32, 255), width=18)
    dr.rectangle([80, 80, W - 80, 200], fill=CARDINAL)
    draw_centered(dr, 108, "ALPHA PI  •  HOUSE ANNOUNCEMENTS", fnt(FONT_BOLD, 54), (255, 255, 255, 255), W)
    notes = [
        (90, 245, 580, 515, CREAM, "INTRAMURAL SPORTS", "SWIMMING • FLAG FOOTBALL\nSIGN UP BY FRIDAY 5 PM"),
        (630, 245, 1310, 515, (242, 246, 250, 255), "DINNER & HOUSE DUTIES", "CHEF DINNER 6:00 PM MON–THU\nHOUSE WORKDAY SAT 10 AM"),
        (90, 555, 760, 825, (250, 244, 224, 255), "PHILANTHROPY WEEK", "BOILERMAKER SERVICE DAY\nMEET AT FRONT PATIO 9 AM"),
        (810, 555, 1310, 825, (244, 236, 238, 255), "ALUMNI HOMECOMING", "TAILGATE ON DAVID ROSS RD\nALL BROTHERS WELCOME!"),
    ]
    for x0, y0, x1, y1, bg, title, body in notes:
        dr.rectangle([x0, y0, x1, y1], fill=bg, outline=(120, 114, 106, 255), width=4)
        dr.text((x0 + 28, y0 + 24), title, font=fnt(FONT_BOLD, 34), fill=DARK_RED)
        dr.multiline_text((x0 + 28, y0 + 88), body, font=fnt(FONT_REG, 30), fill=CHARCOAL, spacing=14)
    save_2x(im, "ASP_Hall_Bulletin_Tex.png", 700, 450)

    # 11. Bedroom Suite Poster ("BOILER UP • Α Σ Φ")
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (242, 242, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([48, 48, W - 48, H - 48], outline=CARDINAL, width=16)
    dr.rectangle([82, 82, W - 82, H - 82], outline=CHARCOAL, width=6)
    draw_centered(dr, 200, "Α Σ Φ", fnt(FONT_SERIF, 220), CARDINAL, W)
    draw_centered(dr, 540, "ALPHA SIGMA PHI", fnt(FONT_SERIF, 66), CHARCOAL, W)
    draw_centered(dr, 710, "PURDUE UNIVERSITY", fnt(FONT_BOLD, 54), (176, 138, 56, 255), W)
    draw_centered(dr, 835, "951 DAVID ROSS ROAD", fnt(FONT_REG, 46), STONE, W)
    draw_centered(dr, 975, "BOILER UP!", fnt(FONT_BOLD, 76), CARDINAL, W)
    save_2x(im, "ASP_Suite_Art_Tex.png", 512, 640)

    # 12. Printed Musical Sheet Music for Upright Piano ("HAIL PURDUE!")
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (250, 247, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.line([W // 2, 24, W // 2, H - 24], fill=(190, 184, 170, 255), width=4)
    draw_centered(dr, 32, "HAIL PURDUE!  •  ALPHA PI", fnt(FONT_SERIF, 32), CHARCOAL, W // 2)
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
    save_2x(im, "ASP_Sheet_Music_Tex.png", 512, 320)

    # 13. Study Laptop Screen
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (244, 247, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=CARDINAL)
    dr.text((32, 18), "PURDUE BRIGHTSPACE  •  ENGINEERING NOTES", font=fnt(FONT_BOLD, 28), fill=(255, 255, 255, 255))
    dr.rectangle([36, 98, 480, 590], fill=(255, 255, 255, 255), outline=(196, 206, 214, 255), width=4)
    dr.rectangle([510, 98, W - 36, 590], fill=(255, 255, 255, 255), outline=(196, 206, 214, 255), width=4)
    for k in range(9):
        yy = 135 + k * 48
        dr.rectangle([62, yy, 320 + (k * 37) % 130, yy + 18], fill=(142, 152, 164, 255))
    dr.ellipse([610, 180, 880, 450], fill=CARDINAL, outline=CHARCOAL, width=8)
    dr.pieslice([610, 180, 880, 450], 0, 130, fill=GOLD)
    save_2x(im, "ASP_Laptop_Screen_Tex.png", 512, 320)

    # 14. Rec Room Welcome TV Screen
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (28, 22, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=GOLD, width=8)
    draw_centered(dr, 115, "WELCOME TO ALPHA SIGMA PHI", fnt(FONT_SERIF, 62), CREAM, W)
    draw_centered(dr, 240, "ALPHA PI CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 44), (228, 120, 138, 255), W)
    dr.rectangle([140, 355, W - 140, 555], fill=(82, 20, 32, 255), outline=GOLD, width=4)
    draw_centered(dr, 398, "SUNDAY CHAPTER 7:00 PM  •  BOILERMAKER GAME DAY", fnt(FONT_BOLD, 34), CREAM, W)
    draw_centered(dr, 472, "951 DAVID ROSS ROAD  •  TO BETTER THE MAN", fnt(FONT_REG, 34), GOLD, W)
    save_2x(im, "ASP_TV_Screen_Tex.png", 640, 360)

    # 15. Crisp 50-Star American Flag Texture for Exterior Flagpole (ext_01, ext_08!)
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for si in range(13):
        if si % 2 == 0:
            dr.rectangle([0, int(si * sh), W, int((si + 1) * sh) + 1], fill=(162, 24, 38, 255))
    cw, ch = int(W * 0.40), int(7 * sh)
    dr.rectangle([0, 0, cw, ch], fill=(22, 42, 92, 255))
    # 50 crisp white 5-pointed stars in 9 staggered rows (6-5-6-5-6-5-6-5-6)
    import math
    def _draw_star(cx, cy, r_out, r_in):
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5.0
            rr = r_out if k % 2 == 0 else r_in
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        dr.polygon(pts, fill=(252, 252, 250, 255))
    for row in range(9):
        n_cols = 6 if row % 2 == 0 else 5
        cy = (row + 0.75) * (ch / 9.5)
        for col in range(n_cols):
            cx = (col + (0.65 if n_cols == 6 else 1.15)) * (cw / 6.3)
            _draw_star(cx, cy, 15.0, 6.2)
    save_2x(im, "ASP_US_Flag_Tex.png", 640, 360)

    # 16. Unique Second Suite Artwork ("EVER GRATEFUL, EVER TRUE" Purdue Vintage Poster for int_10!)
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (26, 26, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=14)
    dr.rectangle([74, 74, W - 74, H - 74], outline=CARDINAL, width=6)
    draw_centered(dr, 145, "PURDUE", fnt(FONT_SERIF, 138), GOLD, W)
    draw_centered(dr, 315, "BOILERMAKERS", fnt(FONT_BOLD, 74), CREAM, W)
    # Stylized vintage Boilermaker gold locomotive wheel & rail crest
    dr.ellipse([372, 465, 652, 745], fill=(42, 38, 34, 255), outline=GOLD, width=14)
    dr.ellipse([438, 531, 586, 679], fill=CARDINAL, outline=GOLD, width=8)
    for sp in range(8):
        ang = sp * math.pi / 4.0
        dr.line([512 + 74 * math.cos(ang), 605 + 74 * math.sin(ang),
                 512 + 136 * math.cos(ang), 605 + 136 * math.sin(ang)], fill=GOLD, width=8)
    draw_centered(dr, 578, "P", fnt(FONT_SERIF, 74), GOLD, W)
    draw_centered(dr, 815, "EVER GRATEFUL • EVER TRUE", fnt(FONT_BOLD, 46), GOLD, W)
    draw_centered(dr, 920, "ALPHA PI HOUSE  •  EST. 1939", fnt(FONT_REG, 40), CREAM, W)
    draw_centered(dr, 1025, "WEST LAFAYETTE, INDIANA", fnt(FONT_BOLD, 42), (218, 120, 132, 255), W)
    save_2x(im, "ASP_Suite_Purdue_Tex.png", 512, 640)


if __name__ == "__main__":
    main()
