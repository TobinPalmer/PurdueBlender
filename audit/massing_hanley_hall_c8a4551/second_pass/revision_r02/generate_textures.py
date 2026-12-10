"""
Generate 9 crisp 2x-supersampled antialiased TrueType RGBA textures for
R152 Bill and Sally Hanley Hall (HNLY, massing_hanley_hall_c8a4551) revision_r02.
Upgrades: publication-grade colorful HDFS research poster (BL of hnly_hdfs_displays.png)
and dedicated 3F Executive Boardroom display (hnly_boardroom_3f.png — zero 2F MFRI duplication).
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = "/System/Library/Fonts/Helvetica.ttc"
FONT_SERIF = "/System/Library/Fonts/Times.ttc"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = "/Library/Fonts/Arial Bold.ttf"


def get_font(path, size, index=1):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()


def save_aa(img_2x, name):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA")
    p = os.path.join(OUT_DIR, name)
    out.save(p, "PNG")
    print(f"Saved {p} ({out.size[0]}x{out.size[1]}, {os.path.getsize(p):,} bytes)")


# 1. Seamless Running-Bond Flashed Red Brick (calibrated to src_01b, src_01c, src_06!)
def gen_brick():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (176, 164, 144, 255))
    dr = ImageDraw.Draw(img)
    n_rows, n_cols = 32, 10
    row_h, col_w = H / n_rows, W / n_cols
    mortar_y, mortar_x = 6, 6
    palette = [
        (134, 58, 42), (142, 64, 46), (126, 54, 39), (118, 50, 36),
        (130, 56, 40), (138, 61, 44), (110, 46, 34), (122, 53, 38),
        (72, 42, 34), (58, 36, 30), (88, 46, 36), (100, 48, 36),
    ]
    weights = [12, 12, 12, 10, 12, 10, 8, 10, 6, 5, 5, 6]
    for r in range(n_rows):
        y0 = int(round(r * row_h)) + mortar_y // 2
        y1 = int(round((r + 1) * row_h)) - mortar_y // 2
        offset = (0.5 * col_w) if (r % 2 == 1) else 0.0
        for c in range(-1, n_cols + 1):
            x0 = int(round(c * col_w + offset)) + mortar_x // 2
            x1 = int(round((c + 1) * col_w + offset)) - mortar_x // 2
            if x1 <= 0 or x0 >= W:
                continue
            c_mod = c % n_cols
            rng_b = random.Random(15201 + r * 97 + c_mod * 13)
            base = rng_b.choices(palette, weights=weights, k=1)[0]
            col = (max(35, min(215, base[0] + rng_b.randint(-9, 9))),
                   max(28, min(175, base[1] + rng_b.randint(-6, 6))),
                   max(24, min(155, base[2] + rng_b.randint(-5, 5))), 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            for _ in range(5):
                sx0 = rng_b.randint(x0 + 4, max(x0 + 5, x1 - 24))
                sy0 = rng_b.randint(y0 + 3, max(y0 + 4, y1 - 10))
                sx1 = min(x1 - 3, sx0 + rng_b.randint(14, 55))
                sy1 = min(y1 - 3, sy0 + rng_b.randint(4, 14))
                dsh = rng_b.randint(-14, 10)
                scol = (max(28, min(220, col[0] + dsh)),
                        max(22, min(180, col[1] + int(dsh * 0.7))),
                        max(20, min(160, col[2] + int(dsh * 0.6))), 255)
                dr.rectangle([sx0, sy0, sx1, sy1], fill=scol)
            dr.line([(x0, y0), (x1, y0)], fill=(max(25, col[0] - 22), max(20, col[1] - 18), max(18, col[2] - 15), 255), width=2)
    save_aa(img, "hnly_brick_running_bond.png")


# 2. Dedication Lobby Plaque (1F East Courtyard Lobby feature wall)
def gen_dedication():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (34, 32, 30, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(206, 184, 136, 255), width=18)
    dr.rectangle([62, 62, W - 62, H - 62], outline=(165, 142, 95, 255), width=5)
    dr.text((W // 2, 165), "PURDUE UNIVERSITY  •  COLLEGE OF HEALTH AND HUMAN SCIENCES", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 46, 1), anchor="mm")
    dr.line([(260, 235), (W - 260, 235)], fill=(206, 184, 136, 255), width=4)
    dr.text((W // 2, 395), "BILL AND SALLY HANLEY HALL", fill=(246, 240, 224, 255), font=get_font(FONT_SERIF, 112, 1), anchor="mm")
    dr.text((W // 2, 540), "DEPARTMENT OF HUMAN DEVELOPMENT & FAMILY SCIENCE", fill=(224, 212, 182, 255), font=get_font(FONT_BOLD, 56, 1), anchor="mm")
    dr.text((W // 2, 660), "Military Family Research Institute  •  Center for Families  •  Center on Aging", fill=(195, 188, 174, 255), font=get_font(FONT_BOLD, 42, 0), anchor="mm")
    dr.text((W // 2, 745), "Ben & Maxine Miller Child Development Laboratory School", fill=(195, 188, 174, 255), font=get_font(FONT_BOLD, 42, 0), anchor="mm")
    dr.line([(540, 825), (W - 540, 825)], fill=(165, 142, 95, 255), width=3)
    dr.text((W // 2, 888), "DEDICATED OCTOBER 2011  •  1202 MITCH DANIELS BLVD", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 42, 0), anchor="mm")
    save_aa(img, "hnly_dedication_lobby.png")


# 3. Quad Signage Atlas (Hanley Hall door header, glowing green EXIT, MFRI 210, MCDLS)
def gen_door_signage():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (40, 42, 46, 255))
    dr = ImageDraw.Draw(img)
    hw, hh = W // 2, H // 2
    dr.rectangle([14, 14, hw - 14, hh - 14], fill=(32, 34, 38, 255), outline=(206, 184, 136, 255), width=10)
    dr.text((hw // 2, 145), "PURDUE UNIVERSITY", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 48, 1), anchor="mm")
    dr.text((hw // 2, 285), "HANLEY HALL", fill=(248, 245, 236, 255), font=get_font(FONT_SERIF, 118, 1), anchor="mm")
    dr.text((hw // 2, 415), "1202 MITCH DANIELS BLVD  •  HNLY", fill=(192, 186, 172, 255), font=get_font(FONT_BOLD, 38, 0), anchor="mm")
    dr.rectangle([hw + 14, 14, W - 14, hh - 14], fill=(235, 238, 234, 255), outline=(140, 145, 148, 255), width=16)
    dr.rectangle([hw + 54, 54, W - 54, hh - 54], fill=(16, 112, 58, 255))
    dr.text((hw + hw // 2, hh // 2), "EXIT", fill=(224, 255, 232, 255), font=get_font(FONT_BOLD, 250, 1), anchor="mm")
    dr.rectangle([14, hh + 14, hw - 14, H - 14], fill=(36, 38, 42, 255), outline=(206, 184, 136, 255), width=10)
    dr.rectangle([14, hh + 14, hw - 14, hh + 135], fill=(206, 184, 136, 255))
    dr.text((hw // 2, hh + 75), "ROOM 210  •  PURDUE HHS", fill=(28, 28, 30, 255), font=get_font(FONT_BOLD, 48, 1), anchor="mm")
    dr.text((hw // 2, hh + 245), "MILITARY FAMILY", fill=(248, 246, 240, 255), font=get_font(FONT_BOLD, 74, 1), anchor="mm")
    dr.text((hw // 2, hh + 340), "RESEARCH INSTITUTE", fill=(248, 246, 240, 255), font=get_font(FONT_BOLD, 66, 1), anchor="mm")
    dr.text((hw // 2, hh + 435), "MFRI  •  CENTER FOR FAMILIES", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 38, 0), anchor="mm")
    dr.rectangle([hw + 14, hh + 14, W - 14, H - 14], fill=(246, 242, 232, 255), outline=(72, 118, 92, 255), width=12)
    dr.rectangle([hw + 14, hh + 14, W - 14, hh + 135], fill=(56, 108, 84, 255))
    dr.text((hw + hw // 2, hh + 75), "FIRST FLOOR  •  LAB SCHOOL", fill=(248, 246, 238, 255), font=get_font(FONT_BOLD, 46, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 235), "MILLER CHILD DEVELOPMENT", fill=(36, 46, 42, 255), font=get_font(FONT_BOLD, 56, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 320), "LABORATORY SCHOOL", fill=(36, 46, 42, 255), font=get_font(FONT_BOLD, 58, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 420), "INFANT • TODDLER • PRESCHOOL  |  OBSERVATION", fill=(84, 96, 90, 255), font=get_font(FONT_BOLD, 34, 0), anchor="mm")
    save_aa(img, "hnly_door_signage.png")


# 4. Elevator Fixtures (Call Station, Hall Lantern & Directory)
def gen_elevator_fixtures():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (210, 212, 214, 255))
    dr = ImageDraw.Draw(img)
    hw = W // 2
    dr.rectangle([40, 30, hw - 40, H - 30], fill=(216, 218, 220, 255), outline=(120, 124, 128, 255), width=12)
    for y_s in range(44, H - 44, 6):
        c_s = 212 + ((y_s * 7) % 10)
        dr.line([(52, y_s), (hw - 52, y_s)], fill=(c_s, c_s + 1, c_s + 2, 255), width=2)
    dr.text((hw // 2, 125), "IN CASE OF FIRE", fill=(175, 42, 34, 255), font=get_font(FONT_BOLD, 44, 1), anchor="mm")
    dr.text((hw // 2, 185), "USE STAIRS • DO NOT USE ELEVATOR", fill=(55, 58, 62, 255), font=get_font(FONT_BOLD, 28, 0), anchor="mm")
    dr.ellipse([hw // 2 - 42, 240, hw // 2 + 42, 324], fill=(162, 165, 168, 255), outline=(80, 82, 85, 255), width=6)
    dr.rectangle([hw // 2 - 7, 260, hw // 2 + 7, 304], fill=(40, 42, 45, 255))
    dr.ellipse([hw // 2 - 86, 410, hw // 2 + 86, 582], fill=(242, 218, 148, 255), outline=(110, 96, 62, 255), width=10)
    dr.polygon([(hw // 2, 444), (hw // 2 - 48, 534), (hw // 2 + 48, 534)], fill=(45, 42, 36, 255))
    dr.ellipse([hw // 2 - 86, 660, hw // 2 + 86, 832], fill=(228, 232, 236, 255), outline=(105, 110, 116, 255), width=10)
    dr.polygon([(hw // 2, 798), (hw // 2 - 48, 708), (hw // 2 + 48, 708)], fill=(45, 48, 52, 255))
    dr.rectangle([hw + 40, 40, W - 40, 450], fill=(32, 34, 38, 255), outline=(182, 186, 190, 255), width=14)
    dr.rectangle([hw + 85, 85, hw + 410, 405], fill=(28, 148, 82, 255), outline=(220, 255, 230, 255), width=6)
    dr.polygon([(hw + 247, 130), (hw + 145, 255), (hw + 205, 255), (hw + 205, 365), (hw + 290, 365), (hw + 290, 255), (hw + 350, 255)], fill=(235, 255, 240, 255))
    dr.rectangle([hw + 440, 115, hw + 620, 375], fill=(45, 48, 52, 255), outline=(190, 175, 130, 255), width=5)
    dr.text((hw + 530, 245), "HNLY", fill=(232, 206, 138, 255), font=get_font(FONT_BOLD, 60, 1), anchor="mm")
    dr.rectangle([hw + 650, 85, W - 85, 405], fill=(182, 46, 38, 255), outline=(255, 224, 220, 255), width=6)
    cx_r = (hw + 650 + W - 85) // 2
    dr.polygon([(cx_r, 365), (cx_r - 95, 240), (cx_r - 40, 240), (cx_r - 40, 130), (cx_r + 40, 130), (cx_r + 40, 240), (cx_r + 95, 240)], fill=(255, 238, 235, 255))
    dr.rectangle([hw + 40, 500, W - 40, H - 30], fill=(38, 40, 44, 255), outline=(206, 184, 136, 255), width=10)
    dr.text((hw + hw // 2, 560), "HANLEY HALL DIRECTORY", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 44, 1), anchor="mm")
    dr.line([(hw + 90, 605), (W - 90, 605)], fill=(180, 160, 112, 255), width=3)
    dr.text((hw + 90, 675), "3F   Center for Families • Aging • Boardroom • Rm 336", fill=(240, 238, 232, 255), font=get_font(FONT_BOLD, 34, 0), anchor="lm")
    dr.text((hw + 90, 775), "2F   HDFS Dept (256) • MFRI (210) • Fowler Skybridge", fill=(240, 238, 232, 255), font=get_font(FONT_BOLD, 34, 0), anchor="lm")
    dr.text((hw + 90, 875), "1F   Miller Child Development Lab School • Lobby", fill=(240, 238, 232, 255), font=get_font(FONT_BOLD, 34, 0), anchor="lm")
    save_aa(img, "hnly_elevator_fixtures.png")


# 5. Quad Interior Displays Atlas (TL: 2F MFRI Data Screen, TR: MCDLS Chart, BL: Rich HDFS Research Poster, BR: Rm 336 Whiteboard)
def gen_displays():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    dr = ImageDraw.Draw(img)
    hw, hh = W // 2, H // 2
    # TL (0..hw, 0..hh): 2F MFRI Presentation Display
    dr.rectangle([16, 16, hw - 16, hh - 16], fill=(22, 32, 44, 255), outline=(18, 20, 24, 255), width=16)
    dr.rectangle([28, 28, hw - 28, 165], fill=(206, 184, 136, 255))
    dr.text((hw // 2, 96), "PURDUE HHS  •  MILITARY FAMILY RESEARCH (RM 210)", fill=(22, 24, 28, 255), font=get_font(FONT_BOLD, 31, 1), anchor="mm")
    dr.text((hw // 2, 225), "Family Resilience & Military Community Outcomes", fill=(238, 242, 246, 255), font=get_font(FONT_BOLD, 34, 1), anchor="mm")
    bars = [260, 355, 425, 495, 560, 620]
    labels = ["2019", "2020", "2021", "2022", "2023", "2024"]
    for i, bh in enumerate(bars):
        bx = 100 + i * 145
        col = (206, 184, 136, 255) if i % 2 == 0 else (92, 164, 198, 255)
        dr.rectangle([bx, hh - 125 - bh, bx + 98, hh - 125], fill=col)
        dr.text((bx + 49, hh - 92), labels[i], fill=(200, 210, 220, 255), font=get_font(FONT_BOLD, 28, 0), anchor="mm")
    dr.line([(70, hh - 125), (hw - 70, hh - 125)], fill=(180, 192, 204, 255), width=4)

    # TR (hw..W, 0..hh): MCDLS Early Childhood Alphabet Learning Chart
    dr.rectangle([hw + 16, 16, W - 16, hh - 16], fill=(252, 248, 236, 255), outline=(64, 138, 112, 255), width=18)
    dr.rectangle([hw + 16, 16, W - 16, 160], fill=(64, 138, 112, 255))
    dr.text((hw + hw // 2, 88), "EXPLORE • PLAY • GROW • MCDLS", fill=(252, 250, 242, 255), font=get_font(FONT_BOLD, 44, 1), anchor="mm")
    colors = [(226, 98, 76), (236, 178, 62), (82, 168, 118), (78, 138, 196), (168, 108, 186)]
    letters = "ABCDEFGHIJKLMNO"
    for idx, ch in enumerate(letters):
        r, c = idx // 5, idx % 5
        cx = hw + 120 + c * 185
        cy = 285 + r * 245
        dr.rounded_rectangle([cx - 68, cy - 75, cx + 68, cy + 75], radius=22, fill=(*colors[idx % 5], 255))
        dr.text((cx, cy), ch, fill=(255, 255, 255, 255), font=get_font(FONT_BOLD, 88, 1), anchor="mm")

    # BL (0..hw, hh..H): PUBLICATION-GRADE PURDUE HDFS RESEARCH POSTER (fixes R01-F06!)
    dr.rectangle([16, hh + 16, hw - 16, H - 16], fill=(248, 247, 242, 255), outline=(36, 48, 62, 255), width=14)
    dr.rectangle([24, hh + 24, hw - 24, hh + 195], fill=(28, 38, 52, 255))
    dr.rectangle([24, hh + 195, hw - 24, hh + 210], fill=(206, 184, 136, 255))
    dr.text((hw // 2, hh + 88), "HUMAN DEVELOPMENT & FAMILY SCIENCE", fill=(248, 245, 234, 255), font=get_font(FONT_BOLD, 42, 1), anchor="mm")
    dr.text((hw // 2, hh + 148), "Purdue College of Health and Human Sciences  •  Hanley Hall", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 30, 0), anchor="mm")
    # 3 KPI Highlight Cards
    kpis = [("2,480+", "Cohort Families", (46, 112, 152)), ("42", "Active Lab Studies", (58, 128, 96)), ("96%", "5-Yr Retention", (184, 134, 48))]
    for ki, (kval, klbl, kcol) in enumerate(kpis):
        kx0 = 56 + ki * 314
        dr.rounded_rectangle([kx0, hh + 242, kx0 + 286, hh + 422], radius=16, fill=(238, 241, 244, 255), outline=kcol + (255,), width=5)
        dr.rectangle([kx0, hh + 242, kx0 + 286, hh + 286], fill=kcol + (255,))
        dr.text((kx0 + 143, hh + 264), klbl.upper(), fill=(255, 255, 255, 255), font=get_font(FONT_BOLD, 22, 1), anchor="mm")
        dr.text((kx0 + 143, hh + 356), kval, fill=(28, 36, 46, 255), font=get_font(FONT_BOLD, 64, 1), anchor="mm")
    # Left Data Panel: Multi-Series Cohort Development Bar Chart
    dr.rounded_rectangle([56, hh + 455, 515, H - 62], radius=14, fill=(255, 255, 255, 255), outline=(188, 194, 200, 255), width=4)
    dr.text((285, hh + 492), "Early Childhood Readiness Index", fill=(32, 44, 58, 255), font=get_font(FONT_BOLD, 26, 1), anchor="mm")
    for gi, (h1, h2, gl) in enumerate([(145, 220, "Pre-K"), (185, 275, "K-1"), (225, 315, "Gr 2"), (255, 350, "Gr 3")]):
        gx = 96 + gi * 98
        by_base = H - 125
        dr.rectangle([gx, by_base - h1, gx + 34, by_base], fill=(158, 174, 192, 255))
        dr.rectangle([gx + 40, by_base - h2, gx + 74, by_base], fill=(46, 112, 152, 255))
        dr.text((gx + 37, by_base + 24), gl, fill=(65, 72, 80, 255), font=get_font(FONT_BOLD, 22, 0), anchor="mm")
    dr.line([(78, H - 125), (492, H - 125)], fill=(80, 88, 96, 255), width=3)
    # Right Data Panel: Longitudinal Resilience Curves + Key Findings
    dr.rounded_rectangle([540, hh + 455, hw - 56, H - 62], radius=14, fill=(255, 255, 255, 255), outline=(188, 194, 200, 255), width=4)
    dr.text((766, hh + 492), "Longitudinal Family Support", fill=(32, 44, 58, 255), font=get_font(FONT_BOLD, 24, 1), anchor="mm")
    for gy in range(hh + 560, H - 130, 68):
        dr.line([(575, gy), (hw - 88, gy)], fill=(224, 228, 232, 255), width=2)
    pts_a = [(585, H - 170), (675, H - 230), (765, H - 305), (855, H - 375), (945, H - 435)]
    pts_b = [(585, H - 150), (675, H - 180), (765, H - 215), (855, H - 255), (945, H - 295)]
    dr.line(pts_a, fill=(58, 128, 96, 255), width=9)
    dr.line(pts_b, fill=(196, 92, 64, 255), width=7)
    for px, py in pts_a:
        dr.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(58, 128, 96, 255))
    for px, py in pts_b:
        dr.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(196, 92, 64, 255))
    dr.text((766, H - 96), "MCDLS Cohort (Green) vs Baseline (Red)", fill=(70, 78, 86, 255), font=get_font(FONT_BOLD, 18, 0), anchor="mm")

    # BR (hw..W, hh..H): 3F Room 336 Grad Research Whiteboard
    dr.rectangle([hw + 16, hh + 16, W - 16, H - 16], fill=(248, 250, 252, 255), outline=(145, 150, 156, 255), width=18)
    dr.text((hw + 75, hh + 115), "HDFS 310 / RESEARCH SEMINAR NOTES", fill=(32, 74, 146, 255), font=get_font(FONT_BOLD, 44, 1), anchor="lm")
    dr.line([(hw + 75, hh + 158), (W - 95, hh + 158)], fill=(32, 74, 146, 255), width=4)
    dr.text((hw + 95, hh + 275), "• Cohort Wave 4 coding complete (N = 284)", fill=(34, 38, 42, 255), font=get_font(FONT_BOLD, 38, 0), anchor="lm")
    dr.text((hw + 95, hh + 385), "• Observation Room B: 10:00 AM Preschool", fill=(28, 118, 68, 255), font=get_font(FONT_BOLD, 38, 0), anchor="lm")
    dr.text((hw + 95, hh + 495), "• MFRI Policy Brief Review  ->  Rm 210", fill=(168, 46, 42, 255), font=get_font(FONT_BOLD, 38, 0), anchor="lm")
    dr.text((hw + 95, hh + 605), "• Fowler Skybridge Seminar: Thu 2:30 PM", fill=(34, 38, 42, 255), font=get_font(FONT_BOLD, 38, 0), anchor="lm")
    save_aa(img, "hnly_hdfs_displays.png")


# 6. Dedicated 3F Executive Boardroom Display (fixes R01-F06 — distinct from 2F MFRI!)
def gen_boardroom_3f():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (24, 30, 38, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, W - 18, H - 18], fill=(22, 28, 36, 255), outline=(206, 184, 136, 255), width=12)
    dr.rectangle([28, 28, W - 28, 175], fill=(42, 68, 58, 255))
    dr.text((W // 2, 82), "CENTER FOR FAMILIES  •  CENTER ON AGING & THE LIFE COURSE", fill=(248, 245, 236, 255), font=get_font(FONT_BOLD, 46, 1), anchor="mm")
    dr.text((W // 2, 138), "PURDUE HHS EXECUTIVE BOARDROOM  •  2026 STRATEGIC RESEARCH INITIATIVES", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 30, 0), anchor="mm")
    # Left Half: 3 Strategic Pillar Cards
    pillars = [
        ("INTERGENERATIONAL HEALTH", "NIH / NSF Lifespan Grants  •  $14.8M Active Portfolio", (206, 184, 136)),
        ("EARLY CHILDHOOD POLICY", "Indiana MCDLS Statewide Lab Network  •  38 Sites", (92, 168, 136)),
        ("FAMILY SYSTEMS & AGING", "Longitudinal Caregiver & Resilience Consortia", (102, 158, 206)),
    ]
    for pi, (ptit, psub, pcol) in enumerate(pillars):
        py0 = 230 + pi * 235
        dr.rounded_rectangle([75, py0, 960, py0 + 195], radius=18, fill=(34, 42, 54, 255), outline=pcol + (255,), width=5)
        dr.rectangle([75, py0, 96, py0 + 195], fill=pcol + (255,))
        dr.text((130, py0 + 68), ptit, fill=pcol + (255,), font=get_font(FONT_BOLD, 38, 1), anchor="lm")
        dr.text((130, py0 + 135), psub, fill=(230, 234, 238, 255), font=get_font(FONT_BOLD, 28, 0), anchor="lm")
    # Right Half: Multi-Line Growth Chart
    dr.rounded_rectangle([1020, 230, W - 75, H - 85], radius=18, fill=(30, 38, 48, 255), outline=(92, 108, 124, 255), width=4)
    dr.text((1500, 290), "Extramural Research Impact (2021–2026)", fill=(242, 245, 248, 255), font=get_font(FONT_BOLD, 34, 1), anchor="mm")
    for gy in range(380, H - 140, 110):
        dr.line([(1080, gy), (W - 125, gy)], fill=(54, 64, 78, 255), width=2)
    pts1 = [(1110, 810), (1265, 745), (1420, 650), (1575, 560), (1730, 475), (1885, 390)]
    pts2 = [(1110, 845), (1265, 810), (1420, 760), (1575, 700), (1730, 640), (1885, 575)]
    dr.line(pts1, fill=(206, 184, 136, 255), width=11)
    dr.line(pts2, fill=(92, 168, 136, 255), width=9)
    for px, py in pts1:
        dr.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(206, 184, 136, 255))
    for px, py in pts2:
        dr.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(92, 168, 136, 255))
    for i, yr in enumerate(["2021", "2022", "2023", "2024", "2025", "2026"]):
        dr.text((1110 + i * 155, H - 115), yr, fill=(195, 204, 214, 255), font=get_font(FONT_BOLD, 28, 0), anchor="mm")
    save_aa(img, "hnly_boardroom_3f.png")


# 7. Crisp Porcelain Restroom Ceramic Tile Grid (walls & floor wainscot!)
def gen_restroom_tile():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (168, 170, 168, 255))
    dr = ImageDraw.Draw(img)
    step = 128
    for r in range(8):
        for c in range(8):
            x0, y0 = c * step + 4, r * step + 4
            x1, y1 = (c + 1) * step - 4, (r + 1) * step - 4
            sh = 236 + ((r * 7 + c * 11) % 9)
            dr.rectangle([x0, y0, x1, y1], fill=(sh, sh - 1, sh - 4, 255))
    save_aa(img, "hnly_restroom_tile.png")


# 8. Crisp 2x2 / 2x4 Architectural ACT Ceiling Tile Grid
def gen_act_ceiling():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (195, 196, 192, 255))
    dr = ImageDraw.Draw(img)
    rng = random.Random(15207)
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 256 + 6, r * 256 + 6
            x1, y1 = (c + 1) * 256 - 6, (r + 1) * 256 - 6
            dr.rectangle([x0, y0, x1, y1], fill=(242, 241, 236, 255))
            for _ in range(140):
                px = rng.randint(x0 + 8, x1 - 8)
                py = rng.randint(y0 + 8, y1 - 8)
                dr.rectangle([px, py, px + 2, py + 2], fill=(214, 213, 206, 255))
    save_aa(img, "hnly_act_ceiling.png")


# 9. Natural White-Oak Wood Plank Texture (coupled warm oak luminance)
def gen_oak_plank():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (146, 112, 76, 255))
    dr = ImageDraw.Draw(img)
    rng = random.Random(15208)
    n_planks = 16
    ph = H // n_planks
    for r in range(n_planks):
        y0, y1 = r * ph + 2, (r + 1) * ph - 2
        j1 = rng.randint(240, 960)
        j2 = j1 + rng.randint(680, 960)
        segs = [(0, j1), (j1, min(W, j2)), (min(W, j2), W)]
        for sx0, sx1 in segs:
            if sx1 - sx0 < 20:
                continue
            lum = rng.randint(-14, 14)
            br = 186 + lum
            bg = 148 + int(lum * 0.85)
            bb = 104 + int(lum * 0.65)
            dr.rectangle([sx0 + 1, y0, sx1 - 1, y1], fill=(br, bg, bb, 255))
            for _ in range(28):
                gy = rng.randint(y0 + 2, y1 - 3)
                d = rng.randint(-18, 12)
                dr.line([(sx0 + 2, gy), (sx1 - 2, gy)], fill=(max(95, br + d), max(72, bg + int(d * 0.85)), max(48, bb + int(d * 0.7)), 255), width=2)
        dr.line([(0, y0 - 1), (W, y0 - 1)], fill=(116, 88, 58, 255), width=3)
    save_aa(img, "hnly_oak_plank.png")


if __name__ == "__main__":
    gen_brick()
    gen_dedication()
    gen_door_signage()
    gen_elevator_fixtures()
    gen_displays()
    gen_boardroom_3f()
    gen_restroom_tile()
    gen_act_ceiling()
    gen_oak_plank()
