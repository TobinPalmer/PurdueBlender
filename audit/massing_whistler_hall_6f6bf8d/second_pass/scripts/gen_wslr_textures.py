"""Generate 20 crisp 2x-supersampled TrueType RGBA textures for Rank 78: Roy L. Whistler Hall (WSLR, 170 S. University St.)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parents[1] / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_BOLD  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG   = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

GOLD     = (206, 178, 108, 255)
GOLD_DK  = (164, 134, 68, 255)
BRONZE   = (36, 30, 26, 255)
CHARCOAL = (30, 34, 40, 255)
SLATE    = (64, 72, 82, 255)
CREAM    = (244, 240, 230, 255)
WHITE    = (250, 250, 248, 255)
CRIMSON  = (146, 36, 36, 255)
AG_GREEN = (36, 98, 56, 255)
TEAL     = (24, 96, 118, 255)
NAVY     = (24, 42, 74, 255)


def fnt(path, sz):
    return ImageFont.truetype(path, sz)


def center_txt(dr, y, text, font, fill, W):
    bb = dr.textbbox((0, 0), text, font=font)
    dr.text(((W - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)


def save_2x(im, name, fw, fh):
    im.resize((fw, fh), Image.LANCZOS).save(OUT_DIR / name)
    print(f"  GENERATED {name:34s} ({fw}x{fh})")


def main():
    # 1. WSLR_Campus_Sign_Tex.png (Official Purdue Bronze & Gold Campus Monolith Sign on S. University St.!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), BRONZE); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=10)
    dr.rectangle([48, 48, W - 48, 175], fill=(24, 20, 18, 255))
    center_txt(dr, 74, "PURDUE UNIVERSITY  •  COLLEGE OF AGRICULTURE", fnt(FONT_BOLD, 44), GOLD, W)
    center_txt(dr, 245, "ROY L. WHISTLER HALL", fnt(FONT_SERIF, 86), CREAM, W)
    center_txt(dr, 375, "OF AGRICULTURAL RESEARCH", fnt(FONT_SERIF, 62), GOLD, W)
    dr.line([180, 505, W - 180, 505], fill=GOLD_DK, width=5)
    center_txt(dr, 555, "BIOCHEMISTRY  •  CARBOHYDRATE RESEARCH  •  ELECTRON MICROSCOPY", fnt(FONT_BOLD, 32), CREAM, W)
    center_txt(dr, 675, "170 S. UNIVERSITY STREET   •   WSLR", fnt(FONT_BOLD, 46), GOLD, W)
    save_2x(im, "WSLR_Campus_Sign_Tex.png", 800, 450)

    # 2. WSLR_Lobby_Sign_Tex.png (Architectural Lobby Feature Wall Plaque)
    W, H = 1600, 640
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=GOLD, width=10)
    center_txt(dr, 95, "ROY L. WHISTLER HALL", fnt(FONT_SERIF, 92), GOLD, W)
    center_txt(dr, 245, "OF AGRICULTURAL RESEARCH  •  EST. 1983", fnt(FONT_BOLD, 44), CREAM, W)
    dr.line([160, 350, W - 160, 350], fill=GOLD_DK, width=4)
    center_txt(dr, 405, "PURDUE UNIVERSITY COLLEGE OF AGRICULTURE", fnt(FONT_SERIF, 40), WHITE, W)
    center_txt(dr, 490, "DISCOVERY  •  INNOVATION  •  GLOBAL FOOD SECURITY", fnt(FONT_REG, 32), GOLD, W)
    save_2x(im, "WSLR_Lobby_Sign_Tex.png", 800, 320)

    # 3. WSLR_Roy_Whistler_Tribute_Tex.png (Prof. Roy L. Whistler 1912-2008 Heritage Tribute Portrait Plaque)
    W, H = 1200, 1400
    im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=BRONZE, width=14)
    dr.rectangle([64, 64, W - 64, H - 64], outline=GOLD_DK, width=5)
    center_txt(dr, 105, "PROF. ROY L. WHISTLER", fnt(FONT_SERIF, 58), BRONZE, W)
    center_txt(dr, 190, "1912 – 2008  •  CARBOHYDRATE CHEMISTRY PIONEER", fnt(FONT_BOLD, 30), CRIMSON, W)
    # Stylized vintage oval portrait frame + hexagonal glucose ring motif
    dr.ellipse([340, 275, 860, 795], fill=(224, 218, 206, 255), outline=GOLD_DK, width=10)
    dr.ellipse([485, 365, 715, 595], fill=(92, 84, 76, 255))
    dr.pieslice([395, 590, 805, 880], 180, 360, fill=(48, 52, 62, 255))
    center_txt(dr, 855, "FOUNDER, WHISTLER CENTER FOR", fnt(FONT_BOLD, 38), CHARCOAL, W)
    center_txt(dr, 915, "CARBOHYDRATE RESEARCH AT PURDUE", fnt(FONT_BOLD, 38), CHARCOAL, W)
    center_txt(dr, 1020, "DEDICATED IN HONOR OF 60 YEARS OF", fnt(FONT_REG, 32), SLATE, W)
    center_txt(dr, 1075, "TRANSFORMATIVE BIOCHEMICAL DISCOVERY", fnt(FONT_REG, 32), SLATE, W)
    center_txt(dr, 1180, "HILLENBRAND DISTINGUISHED PROFESSOR EMERITUS", fnt(FONT_SERIF, 28), GOLD_DK, W)
    save_2x(im, "WSLR_Roy_Whistler_Tribute_Tex.png", 600, 700)

    # 4. WSLR_Directory_Tex.png (Level 1 Building Directory)
    W, H = 1200, 1400
    im = Image.new("RGBA", (W, H), (28, 32, 38, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=10)
    dr.rectangle([48, 48, W - 48, 185], fill=BRONZE)
    center_txt(dr, 82, "WHISTLER HALL  •  DIRECTORY", fnt(FONT_BOLD, 52), GOLD, W)
    entries = [
        ("LEVEL 1", "MAIN LOBBY & HERITAGE ATRIUM"),
        ("WSLR 116", "SEMINAR & LECTURE AUDITORIUM"),
        ("WSLR 120", "ELECTRON MICROSCOPY CENTER"),
        ("WSLR 128", "BUILDING OPERATIONS & KEY OFFICE"),
        ("SOUTH WING", "RESEARCH GREENHOUSE COMPLEX"),
        ("LEVEL 2", "WHISTLER CARBOHYDRATE CENTER"),
        ("WSLR 204", "BIOCHEMISTRY WET LABORATORIES"),
        ("WSLR 218", "FOOD SCIENCE & HPLC ANALYTICAL"),
        ("WSLR 240", "FACULTY OFFICES & COLLOQUIUM"),
    ]
    for i, (rm, desc) in enumerate(entries):
        y = 225 + i * 120
        dr.text((82, y), rm, font=fnt(FONT_BOLD, 34), fill=GOLD)
        dr.text((385, y), desc, font=fnt(FONT_REG, 32), fill=CREAM)
        dr.line([78, y + 66, W - 78, y + 66], fill=(64, 68, 76, 255), width=2)
    save_2x(im, "WSLR_Directory_Tex.png", 600, 700)

    # 5. WSLR_116_Screen_Main_Tex.png (WSLR 116 Main Seminar Projection Screen!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (246, 248, 252, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 155], fill=CHARCOAL)
    dr.rectangle([0, 155, W, 172], fill=GOLD)
    center_txt(dr, 32, "PURDUE COLLEGE OF AGRICULTURE  •  WSLR 116", fnt(FONT_BOLD, 44), GOLD, W)
    center_txt(dr, 92, "DATA-DRIVEN AGRICULTURE & CARBOHYDRATE BIOCHEMISTRY SEMINAR", fnt(FONT_REG, 30), WHITE, W)
    # Bar chart + molecular insight slide
    dr.rectangle([70, 225, 860, 815], fill=WHITE, outline=(200, 208, 218, 255), width=4)
    dr.text((105, 255), "STARCH POLYSACCHARIDE YIELD BY HYBRID", font=fnt(FONT_BOLD, 28), fill=CHARCOAL)
    cols = [AG_GREEN, TEAL, GOLD_DK, CRIMSON, NAVY]
    vals = [260, 330, 290, 375, 315]
    for k, (v, c) in enumerate(zip(vals, cols)):
        x0 = 135 + k * 135
        dr.rectangle([x0, 760 - v, x0 + 82, 760], fill=c)
    dr.rectangle([910, 225, 1530, 815], fill=(238, 244, 240, 255), outline=AG_GREEN, width=4)
    dr.text((945, 265), "KEY FINDINGS (2026):", font=fnt(FONT_BOLD, 32), fill=AG_GREEN)
    bullets = ["• Amylopectin branching +18.4%", "• Cryo-EM granule resolution 2.1 nm",
               "• Greenhouse drought trial: +22% yield", "• Next Seminar: Thu 3:30 PM WSLR 116"]
    for i, b in enumerate(bullets):
        dr.text((945, 345 + i * 95), b, font=fnt(FONT_REG, 28), fill=CHARCOAL)
    save_2x(im, "WSLR_116_Screen_Main_Tex.png", 800, 450)

    # 6. WSLR_116_Screen_Mol_Tex.png (WSLR 116 Secondary Carbohydrate Molecular Structure Screen!)
    W, H = 1280, 900
    im = Image.new("RGBA", (W, H), (22, 28, 38, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=6)
    center_txt(dr, 58, "ALPHA-D-GLUCOSE POLYSACCHARIDE CHAIN", fnt(FONT_BOLD, 40), GOLD, W)
    # Draw 3 linked hexagonal pyranose rings!
    for ri, cx in enumerate((310, 640, 970)):
        cy, rad = 460, 125
        pts = [(cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))) for a in range(0, 360, 60)]
        dr.polygon(pts, outline=(110, 210, 235, 255), width=8)
        for px, py in pts:
            dr.ellipse([px - 18, py - 18, px + 18, py + 18], fill=GOLD)
        if ri < 2:
            dr.line([(cx + rad, cy), (cx + 330 - rad, cy)], fill=CRIMSON, width=10)
            dr.ellipse([cx + 145, cy - 22, cx + 185, cy + 22], fill=CRIMSON)
    center_txt(dr, 735, "WHISTLER CENTER FOR CARBOHYDRATE RESEARCH  •  PURDUE", fnt(FONT_REG, 32), CREAM, W)
    save_2x(im, "WSLR_116_Screen_Mol_Tex.png", 640, 450)

    # 7 & 8. Purdue Electron Microscopy Center TEM/SEM Micrograph Monitors (2 unique high-contrast scientific screens!)
    for idx, (fname, title, sub, ring_col) in enumerate([
        ("WSLR_EM_Micrograph_1_Tex.png", "TEM-2100F  •  STARCH GRANULE ULTRASTRUCTURE (50,000x)", "ACCEL: 200 kV  •  SCALE BAR: 200 nm  •  WSLR S042", (180, 220, 240, 255)),
        ("WSLR_EM_Micrograph_2_Tex.png", "FE-SEM QUANTA  •  SOYBEAN LEAF STOMATA (12,500x)",     "VACUUM: 1.2e-4 Pa  •  WD: 9.8 mm  •  PURDUE EMC", (220, 210, 175, 255)),
    ]):
        W, H = 1280, 800
        im = Image.new("RGBA", (W, H), (14, 18, 24, 255)); dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, W, 76], fill=(28, 36, 48, 255))
        dr.text((28, 20), title, font=fnt(FONT_BOLD, 28), fill=GOLD)
        # High-contrast micrograph specimen area
        dr.rectangle([36, 98, 860, 710], fill=(24, 26, 30, 255), outline=(90, 100, 115, 255), width=3)
        for k in range(18):
            cx = 160 + (k * 137 + idx * 91) % 580
            cy = 185 + (k * 97 + idx * 53) % 430
            rr = 36 + (k * 23) % 55
            dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=ring_col, width=4)
            dr.ellipse([cx - rr//2, cy - rr//2, cx + rr//2, cy + rr//2], fill=(64, 70, 78, 255))
        dr.rectangle([620, 660, 820, 676], fill=WHITE)
        dr.rectangle([890, 98, W - 36, 710], fill=(20, 28, 38, 255), outline=TEAL, width=3)
        dr.text((918, 128), "DETECTOR TELEMETRY", font=fnt(FONT_BOLD, 26), fill=(110, 210, 235, 255))
        for j in range(6):
            yy = 190 + j * 76
            dr.rectangle([920, yy, 920 + 140 + (j * 47 + idx * 30) % 160, yy + 32], fill=TEAL if j % 2 == 0 else GOLD_DK)
        dr.text((36, 735), sub, font=fnt(FONT_REG, 26), fill=CREAM)
        save_2x(im, fname, 640, 400)

    # 9. WSLR_EM_Safety_Tex.png (Electron Microscopy Facility Suite Sign)
    W, H = 1400, 700
    im = Image.new("RGBA", (W, H), (242, 244, 246, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=NAVY, width=10)
    dr.rectangle([40, 40, W - 40, 165], fill=NAVY)
    center_txt(dr, 72, "PURDUE ELECTRON MICROSCOPY CENTER", fnt(FONT_BOLD, 50), GOLD, W)
    center_txt(dr, 225, "WHISTLER HALL IMAGING SUITE  •  TEM / CRYO-EM / FE-SEM", fnt(FONT_BOLD, 34), CHARCOAL, W)
    dr.rectangle([120, 325, W - 120, 565], fill=(252, 238, 180, 255), outline=CHARCOAL, width=6)
    center_txt(dr, 365, "CAUTION: HIGH VOLTAGE & MAGNETIC FIELD", fnt(FONT_BOLD, 42), CRIMSON, W)
    center_txt(dr, 455, "AUTHORIZED RESEARCH PERSONNEL ONLY  •  EYE PROTECTION REQUIRED", fnt(FONT_BOLD, 30), CHARCOAL, W)
    save_2x(im, "WSLR_EM_Safety_Tex.png", 700, 350)

    # 10. WSLR_Biosafety_Tex.png (Wet Biochemistry Lab Biosafety Level 2 Wall Chart)
    W, H = 1200, 900
    im = Image.new("RGBA", (W, H), (248, 248, 246, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=CRIMSON, width=12)
    dr.rectangle([42, 42, W - 42, 180], fill=CRIMSON)
    center_txt(dr, 78, "BIOSAFETY LEVEL 2  •  BIOCHEMISTRY LAB", fnt(FONT_BOLD, 46), WHITE, W)
    rules = ["1. LAB COATS, GLOVES & SAFETY GOGGLES MANDATORY",
             "2. CONDUCT VOLATILE SOLVENTS INSIDE FUME HOODS",
             "3. KNOW EMERGENCY SHOWER & EYEWASH LOCATION",
             "4. LABEL ALL CARBOHYDRATE & REAGENT CONTAINERS",
             "5. PURDUE REM EMERGENCY: CALL 911 / 494-6371"]
    for i, r in enumerate(rules):
        y = 235 + i * 118
        dr.text((78, y), r, font=fnt(FONT_BOLD, 31), fill=CHARCOAL)
        dr.line([74, y + 62, W - 74, y + 62], fill=(212, 212, 210, 255), width=3)
    save_2x(im, "WSLR_Biosafety_Tex.png", 600, 450)

    # 11. WSLR_Periodic_Table_Tex.png (Crisp Periodic Table of Elements for Biochemistry Lab!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), WHITE); dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, W - 22, H - 22], outline=NAVY, width=10)
    center_txt(dr, 44, "PERIODIC TABLE OF THE ELEMENTS  •  WHISTLER BIOCHEMISTRY", fnt(FONT_BOLD, 38), NAVY, W)
    cw, ch = 78, 86
    pal = [CRIMSON, GOLD_DK, TEAL, AG_GREEN, NAVY, SLATE]
    for r in range(7):
        for c in range(18):
            if r == 0 and 1 <= c <= 16: continue
            if r in (1, 2) and 2 <= c <= 11: continue
            x0, y0 = 96 + c * cw, 130 + r * ch
            col = pal[(c // 3) % len(pal)]
            dr.rectangle([x0, y0, x0 + cw - 6, y0 + ch - 6], fill=col, outline=WHITE, width=2)
    for r in range(2):
        for c in range(14):
            x0, y0 = 252 + c * cw, 745 + r * 62
            dr.rectangle([x0, y0, x0 + cw - 6, y0 + 54], fill=TEAL if r == 0 else AG_GREEN)
    save_2x(im, "WSLR_Periodic_Table_Tex.png", 800, 450)

    # 12. WSLR_HPLC_Screen_Tex.png (Analytical Chemistry HPLC / Mass Spec Chromatogram Screen!)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (16, 22, 32, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 62], fill=NAVY)
    dr.text((24, 16), "AGILENT HPLC-MS  •  OLIGOSACCHARIDE CHROMATOGRAM", font=fnt(FONT_BOLD, 24), fill=GOLD)
    dr.line([(70, 540), (960, 540)], fill=WHITE, width=3)
    dr.line([(70, 110), (70, 540)], fill=WHITE, width=3)
    pts = []
    for x in range(75, 955, 6):
        t = (x - 75) / 880.0
        y = 532 - 360 * math.exp(-((t - 0.24) / 0.03) ** 2) - 290 * math.exp(-((t - 0.52) / 0.04) ** 2) - 210 * math.exp(-((t - 0.76) / 0.035) ** 2)
        pts.append((x, int(y)))
    dr.line(pts, fill=(80, 235, 160, 255), width=5)
    save_2x(im, "WSLR_HPLC_Screen_Tex.png", 512, 320)

    # 13. WSLR_Colloquium_Board_Tex.png (Level 2 Faculty & Graduate Research Colloquium Whiteboard)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (248, 250, 252, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([26, 26, W - 26, H - 26], outline=SLATE, width=8)
    dr.rectangle([40, 40, W - 40, 160], fill=AG_GREEN)
    center_txt(dr, 72, "WHISTLER HALL  •  GRADUATE RESEARCH COLLOQUIUM", fnt(FONT_BOLD, 48), WHITE, W)
    items = [
        ("MON 10:00 AM", "Carbohydrate Polymers Group Meeting — WSLR 240"),
        ("TUE  2:00 PM", "Purdue Electron Microscopy Cryo-EM Workshop"),
        ("WED  1:30 PM", "Greenhouse Hybrid Maize Phenotyping Review"),
        ("THU  3:30 PM", "College of Agriculture Seminar — WSLR 116"),
        ("FRI 11:00 AM", "Food Science HPLC-MS Data & Grant Review"),
    ]
    for i, (tm, txt) in enumerate(items):
        yy = 215 + i * 124
        dr.text((88, yy), tm, font=fnt(FONT_BOLD, 36), fill=AG_GREEN)
        dr.text((445, yy), txt, font=fnt(FONT_REG, 34), fill=CHARCOAL)
        dr.line([82, yy + 70, W - 82, yy + 70], fill=(214, 222, 218, 255), width=3)
    save_2x(im, "WSLR_Colloquium_Board_Tex.png", 800, 450)

    # 14 & 15. Unique Research Posters (Carbohydrate Center + Agronomy/Plant Science!)
    for fname, hdr, bg_c, acc, sub1, sub2 in [
        ("WSLR_Carbohydrate_Poster_Tex.png", "WHISTLER CENTER FOR CARBOHYDRATE RESEARCH", NAVY, GOLD,
         "DIETARY FIBER & RESISTANT STARCH BIOCHEMISTRY", "PURDUE FOOD SCIENCE  •  WSLR 204"),
        ("WSLR_Agronomy_Poster_Tex.png",     "PURDUE PLANT PHENOTYPING & GREENHOUSE LAB",  AG_GREEN, CREAM,
         "CLIMATE-RESILIENT MAIZE & SOYBEAN GENETICS",   "SOUTH GREENHOUSE COMPLEX  •  WSLR"),
    ]:
        W, H = 1200, 900
        im = Image.new("RGBA", (W, H), CREAM); dr = ImageDraw.Draw(im)
        dr.rectangle([28, 28, W - 28, H - 28], outline=bg_c, width=12)
        dr.rectangle([48, 48, W - 48, 170], fill=bg_c)
        center_txt(dr, 86, hdr, fnt(FONT_BOLD, 34), acc, W)
        dr.rectangle([80, 210, 560, 680], fill=WHITE, outline=SLATE, width=4)
        for k in range(5):
            dr.rectangle([120 + k * 82, 620 - (140 + k * 55), 182 + k * 82, 620], fill=bg_c if k % 2 == 0 else GOLD_DK)
        dr.rectangle([610, 210, 1120, 680], fill=WHITE, outline=SLATE, width=4)
        dr.ellipse([735, 290, 995, 550], fill=bg_c, outline=GOLD, width=8)
        dr.pieslice([735, 290, 995, 550], 0, 145, fill=GOLD)
        center_txt(dr, 720, sub1, fnt(FONT_BOLD, 32), CHARCOAL, W)
        center_txt(dr, 785, sub2, fnt(FONT_REG, 28), SLATE, W)
        save_2x(im, fname, 600, 450)

    # 16. WSLR_Greenhouse_Log_Tex.png (South Glass Research Greenhouse Environmental Control & Trial Board!)
    W, H = 1200, 900
    im = Image.new("RGBA", (W, H), (242, 248, 244, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=AG_GREEN, width=12)
    dr.rectangle([42, 42, W - 42, 165], fill=AG_GREEN)
    center_txt(dr, 78, "WSLR RESEARCH GREENHOUSE  •  CLIMATE LOG", fnt(FONT_BOLD, 40), WHITE, W)
    rows = [("BAY 1 (MAIZE):",     "24.5°C DAY / 19.0°C NIGHT  •  62% RH"),
            ("BAY 2 (SOYBEAN):",   "23.0°C DAY / 18.5°C NIGHT  •  65% RH"),
            ("BAY 3 (WHEAT):",     "20.0°C DAY / 15.0°C NIGHT  •  58% RH"),
            ("LED PHOTOPERIOD:",   "16h FULL-SPECTRUM  •  650 µmol/m²s"),
            ("IRRIGATION:",        "AUTOMATED DRIP FERTIGATION ACTIVE")]
    for i, (k, v) in enumerate(rows):
        yy = 215 + i * 124
        dr.text((76, yy), k, font=fnt(FONT_BOLD, 32), fill=AG_GREEN)
        dr.text((440, yy), v, font=fnt(FONT_REG, 30), fill=CHARCOAL)
        dr.line([72, yy + 68, W - 72, yy + 68], fill=(196, 218, 204, 255), width=3)
    save_2x(im, "WSLR_Greenhouse_Log_Tex.png", 600, 450)

    # 17. WSLR_Hall_Directory_L2_Tex.png (Level 2 Research Wing Corridor Directory)
    W, H = 1400, 700
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=GOLD, width=8)
    center_txt(dr, 64, "LEVEL 2  •  WHISTLER RESEARCH LABORATORIES", fnt(FONT_BOLD, 44), GOLD, W)
    dr.line([90, 150, W - 90, 150], fill=GOLD_DK, width=4)
    lines = ["WEST WING (204–216):  WHISTLER CENTER FOR CARBOHYDRATE RESEARCH",
             "EAST WING (218–234):  FOOD SCIENCE & ANALYTICAL HPLC LABORATORIES",
             "SOUTH WING (236–250): FACULTY RESEARCH OFFICES & COLLOQUIUM SUITE"]
    for i, ln in enumerate(lines):
        dr.text((92, 210 + i * 135), ln, font=fnt(FONT_BOLD, 30), fill=CREAM)
    save_2x(im, "WSLR_Hall_Directory_L2_Tex.png", 700, 350)

    # 18. WSLR_Office_Monitor_Tex.png (Faculty Office Dual-Monitor Research Dashboard)
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (242, 246, 250, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=CHARCOAL)
    dr.text((28, 18), "PURDUE AG RESEARCH  •  NSF / USDA GRANT MANUSCRIPT", font=fnt(FONT_BOLD, 24), fill=GOLD)
    dr.rectangle([34, 96, 480, 592], fill=WHITE, outline=(196, 204, 212, 255), width=4)
    dr.rectangle([510, 96, W - 34, 592], fill=WHITE, outline=(196, 204, 212, 255), width=4)
    for k in range(9):
        dr.rectangle([62, 134 + k * 48, 340 + (k * 31) % 110, 152 + k * 48], fill=(138, 148, 160, 255))
    for k in range(5):
        dr.rectangle([555 + k * 78, 540 - (140 + (k * 67) % 240), 605 + k * 78, 540], fill=AG_GREEN if k % 2 == 0 else TEAL)
    save_2x(im, "WSLR_Office_Monitor_Tex.png", 512, 320)

    # 19. WSLR_Exit_Sign_Tex.png (Glowing Red Corridor EXIT Sign)
    W, H = 640, 320
    im = Image.new("RGBA", (W, H), (240, 240, 238, 255)); dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=CHARCOAL, width=10)
    center_txt(dr, 72, "EXIT", fnt(FONT_BOLD, 148), (212, 24, 24, 255), W)
    save_2x(im, "WSLR_Exit_Sign_Tex.png", 320, 160)

    # 20. WSLR_Purdue_Ag_Banner_Tex.png (Purdue College of Agriculture Atrium Heritage Banner)
    W, H = 900, 1400
    im = Image.new("RGBA", (W, H), CHARCOAL); dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=16)
    dr.rectangle([58, 58, W - 58, H - 58], outline=CREAM, width=4)
    center_txt(dr, 165, "PURDUE", fnt(FONT_SERIF, 128), GOLD, W)
    center_txt(dr, 340, "COLLEGE OF", fnt(FONT_BOLD, 64), CREAM, W)
    center_txt(dr, 435, "AGRICULTURE", fnt(FONT_SERIF, 82), GOLD, W)
    dr.line([140, 610, W - 140, 610], fill=GOLD, width=8)
    center_txt(dr, 705, "WHISTLER HALL", fnt(FONT_SERIF, 74), WHITE, W)
    center_txt(dr, 825, "AGRICULTURAL", fnt(FONT_BOLD, 56), CREAM, W)
    center_txt(dr, 910, "RESEARCH", fnt(FONT_BOLD, 56), CREAM, W)
    center_txt(dr, 1095, "WEST LAFAYETTE, IN", fnt(FONT_REG, 44), GOLD, W)
    save_2x(im, "WSLR_Purdue_Ag_Banner_Tex.png", 450, 700)

    print("[DONE] Generated all 20 crisp 2x-supersampled TrueType WSLR RGBA textures.")


if __name__ == "__main__":
    main()
