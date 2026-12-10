"""Generate 18 crisp 2x-supersampled TrueType RGBA textures for Rank 90: Beta Sigma Psi (525 University St.)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parents[1] / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_BOLD  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG   = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

CARDINAL = (168, 28, 32, 255)
CRIMSON  = (132, 22, 26, 255)
GOLD     = (216, 178, 86, 255)
GOLD_DK  = (166, 128, 52, 255)
CHARCOAL = (28, 32, 38, 255)
NAVY     = (22, 42, 82, 255)
CREAM    = (244, 239, 226, 255)
WHITE    = (250, 250, 248, 255)
SLATE    = (68, 76, 86, 255)


def fnt(path, sz):
    return ImageFont.truetype(path, sz)


def center_txt(dr, y, text, font, fill, W):
    bb = dr.textbbox((0, 0), text, font=font)
    dr.text(((W - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)


def save_2x(im, name, fw, fh):
    im.resize((fw, fh), Image.LANCZOS).save(OUT_DIR / name)
    print(f"  GENERATED {name:32s} ({fw}x{fh})")


def main():
    # 1. BSP_Gable_Plaque_Tex.png (White-scrolled charcoal gable shield w/ diagonal B Σ Ψ — exact sv_01 match!)
    W, H = 800, 1000
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    dr.rectangle([48, 48, W - 48, H - 48], fill=(32, 36, 44, 255), outline=(195, 198, 202, 255), width=16)
    dr.text((130, 120), "Β", font=fnt(FONT_SERIF, 210), fill=WHITE)
    dr.text((315, 385), "Σ", font=fnt(FONT_SERIF, 210), fill=WHITE)
    dr.text((495, 650), "Ψ", font=fnt(FONT_SERIF, 210), fill=WHITE)
    save_2x(im, "BSP_Gable_Plaque_Tex.png", 400, 500)

    # 2. BSP_Portico_Crest_Tex.png (Illuminated Gold & Cardinal Beta Sigma Psi Coat-of-Arms Crest — sv_01!)
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (28, 24, 22, 255)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([55, 55, W - 55, H - 55], radius=90, fill=CARDINAL, outline=GOLD, width=24)
    dr.rounded_rectangle([120, 120, W - 120, H - 120], radius=65, fill=NAVY, outline=GOLD, width=10)
    # Luther Rose emblem + golden pearl ring bulbs!
    cx, cy = W // 2, H // 2
    dr.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=WHITE, outline=GOLD, width=14)
    dr.ellipse([cx - 140, cy - 140, cx + 140, cy + 140], fill=CARDINAL, outline=GOLD, width=8)
    dr.rectangle([cx - 24, cy - 105, cx + 24, cy + 105], fill=CHARCOAL)
    dr.rectangle([cx - 80, cy - 28, cx + 80, cy + 20], fill=CHARCOAL)
    for k in range(20):
        ang = 2 * math.pi * k / 20.0
        bx, by = int(cx + 355 * math.cos(ang)), int(cy + 395 * math.sin(ang))
        dr.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=(255, 242, 180, 255), outline=GOLD_DK, width=3)
    save_2x(im, "BSP_Portico_Crest_Tex.png", 450, 500)

    # 3. BSP_House_Number_Tex.png (Vertical 525 plaque beside front door!)
    W, H = 300, 900
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, W - 18, H - 18], outline=CHARCOAL, width=10)
    for i, ch in enumerate("525"):
        center_txt(dr, 55 + i * 265, ch, fnt(FONT_SERIF, 210), CHARCOAL, W)
    save_2x(im, "BSP_House_Number_Tex.png", 150, 450)

    # 4. BSP_Red_Bench_Tex.png (Iconic Oversized Bright-Red Wooden Front-Lawn Bench: ΒΣΨ / Beta Sig!)
    W, H = 1600, 720
    im = Image.new("RGBA", (W, H), (196, 30, 34, 255)); dr = ImageDraw.Draw(im)
    for y in (180, 360, 540):
        dr.line([0, y, W, y], fill=(138, 18, 22, 255), width=12)
    center_txt(dr, 58, "Β Σ Ψ", fnt(FONT_SERIF, 215), WHITE, W)
    center_txt(dr, 385, "Beta Sig", fnt(FONT_SERIF, 205), WHITE, W)
    save_2x(im, "BSP_Red_Bench_Tex.png", 800, 360)

    # 5. BSP_US_Flag_Tex.png (50-star, 13-stripe American Flag — blue canton cleanly on LEFT hoist!)
    W, H = 1520, 800
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle([0, int(i * sh), W, int((i + 1) * sh)], fill=(178, 34, 52, 255))
    cw, ch = int(W * 0.40), int(7 * sh)
    dr.rectangle([0, 0, cw, ch], fill=(24, 46, 102, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        for c in range(cols):
            sx = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
            sy = int((r + 0.5) * (ch / 9.0))
            dr.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=WHITE)
    save_2x(im, "BSP_US_Flag_Tex.png", 760, 400)

    # 6. BSP_Frat_Flag_Tex.png (East face: Luther Rose on LEFT hoist, ΒΣΨ forward on RIGHT!)
    W, H = 1400, 840
    im = Image.new("RGBA", (W, H), CARDINAL); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 90], fill=GOLD); dr.rectangle([0, H - 90, W, H], fill=GOLD)
    dr.ellipse([180, 175, 670, 665], fill=WHITE, outline=GOLD, width=16)
    dr.ellipse([270, 265, 580, 575], fill=CARDINAL, outline=GOLD, width=10)
    dr.rectangle([404, 305, 446, 535], fill=CHARCOAL)
    dr.rectangle([340, 388, 510, 432], fill=CHARCOAL)
    dr.text((740, 260), "ΒΣΨ", font=fnt(FONT_SERIF, 210), fill=GOLD)
    dr.text((765, 520), "BETA CHAPTER", font=fnt(FONT_BOLD, 56), fill=WHITE)
    save_2x(im, "BSP_Frat_Flag_Tex.png", 700, 420)

    # 6b. BSP_Frat_Flag_Back_Tex.png (West face: Luther Rose on RIGHT hoist against pole, ΒΣΨ reads 100% forward left-to-right!)
    im = Image.new("RGBA", (W, H), CARDINAL); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 90], fill=GOLD); dr.rectangle([0, H - 90, W, H], fill=GOLD)
    dr.ellipse([730, 175, 1220, 665], fill=WHITE, outline=GOLD, width=16)
    dr.ellipse([820, 265, 1130, 575], fill=CARDINAL, outline=GOLD, width=10)
    dr.rectangle([954, 305, 996, 535], fill=CHARCOAL)
    dr.rectangle([890, 388, 1060, 432], fill=CHARCOAL)
    dr.text((135, 260), "ΒΣΨ", font=fnt(FONT_SERIF, 210), fill=GOLD)
    dr.text((155, 520), "BETA CHAPTER", font=fnt(FONT_BOLD, 56), fill=WHITE)
    save_2x(im, "BSP_Frat_Flag_Back_Tex.png", 700, 420)

    # 7. BSP_Foyer_Plaque_Tex.png (Foyer Bronze & Gold Heritage Plaque)
    W, H = 1600, 880
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([36, 36, W - 36, H - 36], outline=GOLD, width=12)
    center_txt(dr, 105, "BETA SIGMA PSI", fnt(FONT_SERIF, 118), GOLD, W)
    center_txt(dr, 275, "BETA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 52), CREAM, W)
    dr.line([180, 395, W - 180, 395], fill=GOLD_DK, width=6)
    center_txt(dr, 455, "NATIONAL LUTHERAN FRATERNITY", fnt(FONT_SERIF, 50), WHITE, W)
    center_txt(dr, 565, "FOUNDED AT PURDUE  •  1925", fnt(FONT_BOLD, 46), GOLD, W)
    center_txt(dr, 685, "525 UNIVERSITY STREET  •  WEST LAFAYETTE, INDIANA", fnt(FONT_REG, 36), CREAM, W)
    save_2x(im, "BSP_Foyer_Plaque_Tex.png", 800, 440)

    # 8. BSP_Composite_Wall_Tex.png (Authentic Framed Beta Chapter Composite Photo Wall!)
    W, H = 1600, 1000
    im = Image.new("RGBA", (W, H), (34, 30, 28, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=10)
    center_txt(dr, 65, "BETA SIGMA PSI  •  BETA CHAPTER  •  2025–2026", fnt(FONT_SERIF, 48), GOLD, W)
    for r in range(4):
        for c in range(9):
            x0 = 110 + c * 155; y0 = 175 + r * 195
            dr.rectangle([x0, y0, x0 + 115, y0 + 150], fill=(225, 220, 210, 255), outline=GOLD_DK, width=4)
            dr.ellipse([x0 + 34, y0 + 24, x0 + 82, y0 + 76], fill=(72, 66, 62, 255))
            dr.pieslice([x0 + 18, y0 + 74, x0 + 98, y0 + 165], 180, 360, fill=(36, 42, 58, 255))
    save_2x(im, "BSP_Composite_Wall_Tex.png", 800, 500)

    # 9. BSP_Purdue_BellTower_Tex.png (Painterly Purdue Bell Tower Sunset Print — Great Room!)
    W, H = 1200, 1400
    im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
    for y in range(52, 1080):
        t = (y - 52) / 1028.0
        col = (int(36 + 206 * (t ** 1.15)), int(54 + 124 * t), int(124 + 14 * (1 - t) - 44 * (t ** 2)), 255)
        dr.line([52, y, W - 52, y], fill=col)
    # Soft sunset clouds & golden sun glow behind tower
    dr.ellipse([430, 620, 770, 960], fill=(255, 224, 142, 255))
    for cx, cy, rx, ry in [(250, 340, 150, 34), (920, 290, 170, 38), (840, 480, 130, 28)]:
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(246, 198, 156, 255))
    # Lush Purdue Memorial Mall lawn & converging brick walkway
    dr.rectangle([52, 1020, W - 52, 1348], fill=(42, 76, 38, 255))
    dr.polygon([(475, 1348), (565, 1045), (635, 1045), (725, 1348)], fill=(182, 174, 158, 255))
    # Flanking autumn oaks framing the Bell Tower
    for tx, ty, rad, col in [
        (185, 920, 155, (148, 72, 28, 255)), (300, 965, 120, (186, 118, 34, 255)),
        (1015, 910, 160, (132, 62, 26, 255)), (895, 965, 118, (176, 108, 32, 255)),
    ]:
        dr.rectangle([tx - 16, ty + 40, tx + 16, 1085], fill=(64, 44, 30, 255))
        dr.ellipse([tx - rad, ty - rad, tx + rad, ty + rad], fill=col)
    # Iconic Purdue Bell Tower: stepped limestone plinth, red-brick shaft, arches, carillon belfry & slate spire!
    dr.rectangle([455, 965, 745, 1055], fill=(214, 204, 184, 255), outline=CHARCOAL, width=5)
    dr.rectangle([485, 315, 715, 965], fill=(138, 46, 32, 255), outline=CHARCOAL, width=6)
    for by in (475, 650, 825):
        dr.rectangle([478, by, 722, by + 18], fill=(216, 206, 186, 255))
    # Carillon belfry limestone crown, arches & dark tapered pyramidal spire
    dr.rectangle([474, 228, 726, 318], fill=(224, 214, 192, 255), outline=CHARCOAL, width=5)
    for ax in (512, 578, 644):
        dr.rounded_rectangle([ax, 245, ax + 44, 310], radius=18, fill=(44, 36, 34, 255))
    dr.polygon([(470, 228), (730, 228), (600, 92)], fill=(46, 52, 60, 255), outline=CHARCOAL)
    dr.line([(600, 92), (600, 62)], fill=GOLD, width=8)
    # Illuminated golden clock face & tall arched brick windows
    dr.ellipse([555, 350, 645, 440], fill=(252, 238, 188, 255), outline=GOLD_DK, width=7)
    dr.line([(600, 395), (600, 365)], fill=CHARCOAL, width=6)
    dr.line([(600, 395), (624, 405)], fill=CHARCOAL, width=5)
    for wx in (530, 634):
        for wy in (515, 690, 855):
            dr.rounded_rectangle([wx, wy, wx + 36, wy + 84], radius=14, fill=(248, 222, 146, 255), outline=CHARCOAL, width=3)
    dr.rectangle([40, 40, W - 40, H - 40], outline=GOLD_DK, width=16)
    save_2x(im, "BSP_Purdue_BellTower_Tex.png", 600, 700)

    # 10. BSP_Wabash_Art_Tex.png (Painterly Golden-Hour Wabash River Autumn Scene — Foyer & Rec Lounge!)
    W, H = 1400, 960
    im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
    for y in range(44, 525):
        t = (y - 44) / 481.0
        dr.line([44, y, W - 44, y], fill=(int(72 + 172 * t), int(120 + 96 * t), int(196 - 68 * t), 255))
    dr.ellipse([940, 140, 1110, 310], fill=(255, 234, 152, 255))
    for cx, cy, rx, ry in [(340, 185, 170, 36), (690, 240, 145, 30)]:
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(248, 222, 188, 255))
    # Distant misty blue-violet ridges + sunlit rolling riverbanks
    dr.polygon([(44, 525), (340, 420), (740, 468), (1120, 412), (1356, 480), (1356, 560), (44, 560)], fill=(116, 126, 154, 255))
    dr.polygon([(44, 540), (460, 470), (920, 515), (1356, 465), (1356, 916), (44, 916)], fill=(64, 98, 48, 255))
    # Winding Wabash River with golden sunset reflections
    dr.polygon([(140, 916), (520, 525), (760, 525), (1080, 916)], fill=(54, 108, 156, 255))
    for ry in range(555, 900, 28):
        f = (ry - 525) / 391.0
        xc = int(635 + 40 * math.sin(f * 3.0))
        rw = int(65 + 140 * f)
        dr.line([xc - rw, ry, xc + rw, ry], fill=(248, 212, 134, 255), width=6)
    # Stone arched campus bridge across midground river
    dr.rectangle([470, 545, 815, 588], fill=(166, 156, 142, 255), outline=CHARCOAL, width=4)
    for ax in (515, 622, 728):
        dr.pieslice([ax - 34, 558, ax + 34, 622], 180, 360, fill=(54, 108, 156, 255))
    # Rich autumn maple & oak foliage along both banks
    for tx, ty, rad, col in [
        (165, 560, 125, (164, 64, 28, 255)), (305, 610, 105, (206, 136, 36, 255)),
        (115, 700, 115, (52, 92, 42, 255)), (1220, 555, 135, (152, 54, 28, 255)),
        (1075, 615, 105, (198, 128, 34, 255)), (1265, 710, 120, (48, 86, 40, 255)),
    ]:
        dr.ellipse([tx - rad, ty - rad, tx + rad, ty + rad], fill=col)
    dr.rectangle([36, 36, W - 36, H - 36], outline=GOLD_DK, width=16)
    save_2x(im, "BSP_Wabash_Art_Tex.png", 700, 480)

    # 11. BSP_Lutheran_Motto_Tex.png (Library Fraternity Motto Plaque!)
    W, H = 1600, 820
    im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
    dr.rectangle([34, 34, W - 34, H - 34], outline=CARDINAL, width=16)
    dr.rectangle([62, 62, W - 62, H - 62], outline=GOLD_DK, width=6)
    center_txt(dr, 120, "PER ASPERA AD ASTRA", fnt(FONT_SERIF, 82), CARDINAL, W)
    center_txt(dr, 260, "THROUGH DIFFICULTIES TO THE STARS", fnt(FONT_BOLD, 42), CHARCOAL, W)
    dr.line([220, 365, W - 220, 365], fill=GOLD_DK, width=5)
    center_txt(dr, 435, "SPIRITUAL   •   SCHOLASTIC   •   SOCIAL", fnt(FONT_SERIF, 54), NAVY, W)
    center_txt(dr, 585, "BETA SIGMA PSI  •  BETA CHAPTER STUDY LIBRARY", fnt(FONT_BOLD, 38), SLATE, W)
    save_2x(im, "BSP_Lutheran_Motto_Tex.png", 800, 410)

    # 12. BSP_Study_Board_Tex.png (Clean Academic Study Whiteboard — generous margins!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 140], fill=NAVY)
    center_txt(dr, 38, "BETA CHAPTER  •  ACADEMIC & STUDY SCHEDULE", fnt(FONT_BOLD, 46), GOLD, W)
    rows = [
        ("MON  7:00 PM", "Chapter Study Tables  —  MA 261 / PHYS 172 / ME 200"),
        ("TUE  8:00 PM", "Peer Engineering & CS Tutoring  —  Library"),
        ("WED  6:30 PM", "House Dinner & Lutheran Devotion  —  Dining Hall"),
        ("THU  7:30 PM", "Exam Prep & Quiet Study Hours  —  Floors 2 & 3"),
        ("SUN  5:00 PM", "Executive & Formal Chapter Meeting  —  Chapter Room"),
    ]
    for i, (t, desc) in enumerate(rows):
        y = 205 + i * 128
        dr.text((90, y), t, font=fnt(FONT_BOLD, 38), fill=CARDINAL)
        dr.text((430, y), desc, font=fnt(FONT_REG, 36), fill=CHARCOAL)
        dr.line([80, y + 72, W - 80, y + 72], fill=(212, 218, 224, 255), width=3)
    save_2x(im, "BSP_Study_Board_Tex.png", 800, 450)

    # 13. BSP_Chapter_Banner_Tex.png (L3 Chapter Room Cardinal & Gold Crest Banner!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), CRIMSON); dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=GOLD, width=16)
    center_txt(dr, 125, "Β Σ Ψ", fnt(FONT_SERIF, 165), GOLD, W)
    center_txt(dr, 365, "BETA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_SERIF, 62), WHITE, W)
    dr.line([240, 485, W - 240, 485], fill=GOLD, width=6)
    center_txt(dr, 545, "BUILDING CHRISTIAN GENTLEMEN SINCE 1925", fnt(FONT_BOLD, 46), CREAM, W)
    center_txt(dr, 680, "525 UNIVERSITY STREET  •  WEST LAFAYETTE", fnt(FONT_REG, 38), GOLD, W)
    save_2x(im, "BSP_Chapter_Banner_Tex.png", 800, 450)

    # 14. BSP_Kitchen_Menu_Tex.png (Dining Hall Weekly Meal Board — generous safe margins!)
    W, H = 1360, 900
    im = Image.new("RGBA", (W, H), (30, 36, 42, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([36, 36, W - 36, H - 36], outline=GOLD, width=10)
    center_txt(dr, 72, "BETA SIG DINING  •  WEEKLY MENU", fnt(FONT_BOLD, 46), GOLD, W)
    meals = [
        ("MON", "Grilled Chicken Alfredo  •  Caesar Salad"),
        ("TUE", "Beef & Chicken Fajitas  •  Spanish Rice"),
        ("WED", "Formal Dinner: Roast Pork  •  Mashed Potatoes"),
        ("THU", "BBQ Pulled Pork Sandwiches  •  Mac & Cheese"),
        ("FRI", "Homemade Lasagna  •  Garlic Bread"),
    ]
    for i, (d, m) in enumerate(meals):
        y = 190 + i * 128
        dr.text((120, y), d, font=fnt(FONT_BOLD, 38), fill=GOLD)
        dr.text((275, y), m, font=fnt(FONT_REG, 33), fill=CREAM)
        dr.line([110, y + 70, W - 110, y + 70], fill=(64, 72, 82, 255), width=2)
    save_2x(im, "BSP_Kitchen_Menu_Tex.png", 680, 450)

    # 15. BSP_Purdue_Pennant_Tex.png (Bedroom Black & Old-Gold Purdue Pennant!)
    W, H = 1400, 620
    im = Image.new("RGBA", (W, H), (22, 22, 24, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=GOLD, width=16)
    center_txt(dr, 120, "PURDUE", fnt(FONT_SERIF, 185), GOLD, W)
    center_txt(dr, 385, "BOILERMAKERS", fnt(FONT_BOLD, 92), WHITE, W)
    save_2x(im, "BSP_Purdue_Pennant_Tex.png", 700, 310)

    # 16. BSP_Monitor_Code_Tex.png (Brother Study Desk Engineering CAD/Python Screen!)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (20, 26, 36, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=(32, 42, 58, 255))
    dr.text((34, 18), "PURDUE ENGINEERING  •  MATLAB / SOLIDWORKS", font=fnt(FONT_BOLD, 28), fill=GOLD)
    dr.rectangle([40, 100, 520, 595], fill=(14, 18, 26, 255), outline=(64, 82, 108, 255), width=3)
    for i in range(12):
        w_line = 160 + ((i * 83) % 260)
        dr.rectangle([68, 128 + i * 38, 68 + w_line, 146 + i * 38], fill=(110, 210, 165, 255) if i % 3 == 0 else (140, 180, 235, 255))
    dr.rectangle([555, 100, 984, 595], fill=(16, 22, 32, 255), outline=GOLD_DK, width=3)
    pts = [(580 + k * 46, 510 - int(180 * math.sin(k * 0.65) ** 2 + k * 14)) for k in range(9)]
    dr.line(pts, fill=(255, 198, 72, 255), width=8)
    save_2x(im, "BSP_Monitor_Code_Tex.png", 512, 320)

    # 17. BSP_Exit_Sign_Tex.png (Glowing Red Hallway EXIT Sign!)
    W, H = 640, 320
    im = Image.new("RGBA", (W, H), (242, 240, 236, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, W - 18, H - 18], outline=CHARCOAL, width=12)
    center_txt(dr, 72, "EXIT", fnt(FONT_BOLD, 165), (212, 24, 24, 255), W)
    save_2x(im, "BSP_Exit_Sign_Tex.png", 320, 160)

    # 18. BSP_Trophy_Plaque_Tex.png (Foyer IFC Scholarship & Intramural Champions Plaque!)
    W, H = 1200, 720
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=10)
    center_txt(dr, 85, "PURDUE IFC HONORS", fnt(FONT_SERIF, 74), GOLD, W)
    center_txt(dr, 225, "TOP 5 FRATERNITY GPA  •  18 CONSECUTIVE SEMESTERS", fnt(FONT_BOLD, 34), WHITE, W)
    dr.line([140, 330, W - 140, 330], fill=GOLD_DK, width=5)
    center_txt(dr, 395, "INTRAMURAL VOLLEYBALL & BASKETBALL CHAMPIONS", fnt(FONT_BOLD, 34), CREAM, W)
    center_txt(dr, 515, "BETA SIGMA PSI  •  BETA CHAPTER", fnt(FONT_SERIF, 42), GOLD, W)
    save_2x(im, "BSP_Trophy_Plaque_Tex.png", 600, 360)

    print("[DONE] Generated all 18 crisp 2x-supersampled TrueType Beta Sigma Psi RGBA textures.")


if __name__ == "__main__":
    main()
