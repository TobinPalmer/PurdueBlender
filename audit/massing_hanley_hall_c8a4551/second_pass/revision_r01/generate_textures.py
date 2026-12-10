"""
Generate 8 crisp 2x-supersampled antialiased TrueType RGBA textures for
R152 Bill and Sally Hanley Hall (HNLY, massing_hanley_hall_c8a4551) revision_r01.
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
    rng = random.Random(15201)
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (176, 164, 144, 255))  # Warm buff mortar #B0A490
    dr = ImageDraw.Draw(img)
    n_rows = 32   # 32 courses = 2.166 m vertical tile (67.7 mm/course!)
    n_cols = 10   # 10 stretchers = 2.166 m horizontal tile (216.6 mm/stretcher!)
    row_h = H / n_rows
    col_w = W / n_cols
    mortar_y = 6
    mortar_x = 6
    # Authentic Hanley Hall brick palette: rich warm Purdue terracotta-red, dark manganese flashed & deep russet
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
            # Periodic hash for wrapped seam bricks so left/right edges match 100% seamlessly!
            c_mod = c % n_cols
            rng_b = random.Random(15201 + r * 97 + c_mod * 13)
            base = rng_b.choices(palette, weights=weights, k=1)[0]
            dr_c = rng_b.randint(-9, 9)
            dg_c = rng_b.randint(-6, 6)
            db_c = rng_b.randint(-5, 5)
            col = (max(35, min(215, base[0] + dr_c)),
                   max(28, min(175, base[1] + dg_c)),
                   max(24, min(155, base[2] + db_c)), 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            # Subtle kiln surface variation streaks inside each brick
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
            # Crisp thin shadow under mortar edge
            dr.line([(x0, y0), (x1, y0)], fill=(max(25, col[0] - 22), max(20, col[1] - 18), max(18, col[2] - 15), 255), width=2)
    save_aa(img, "hnly_brick_running_bond.png")


# 2. Dedication Lobby Plaque (1F East Courtyard Lobby feature wall)
def gen_dedication():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (34, 32, 30, 255))
    dr = ImageDraw.Draw(img)
    # Brushed Old Gold border frame
    dr.rectangle([28, 28, W - 28, H - 28], outline=(206, 184, 136, 255), width=18)
    dr.rectangle([62, 62, W - 62, H - 62], outline=(165, 142, 95, 255), width=5)
    f_sm = get_font(FONT_BOLD, 46, 1)
    f_lg = get_font(FONT_SERIF, 112, 1)
    f_md = get_font(FONT_BOLD, 56, 1)
    f_sub = get_font(FONT_BOLD, 42, 0)
    dr.text((W // 2, 165), "PURDUE UNIVERSITY  •  COLLEGE OF HEALTH AND HUMAN SCIENCES", fill=(206, 184, 136, 255), font=f_sm, anchor="mm")
    dr.line([(260, 235), (W - 260, 235)], fill=(206, 184, 136, 255), width=4)
    dr.text((W // 2, 395), "BILL AND SALLY HANLEY HALL", fill=(246, 240, 224, 255), font=f_lg, anchor="mm")
    dr.text((W // 2, 540), "DEPARTMENT OF HUMAN DEVELOPMENT & FAMILY SCIENCE", fill=(224, 212, 182, 255), font=f_md, anchor="mm")
    dr.text((W // 2, 660), "Military Family Research Institute  •  Center for Families  •  Center on Aging", fill=(195, 188, 174, 255), font=f_sub, anchor="mm")
    dr.text((W // 2, 745), "Ben & Maxine Miller Child Development Laboratory School", fill=(195, 188, 174, 255), font=f_sub, anchor="mm")
    dr.line([(540, 825), (W - 540, 825)], fill=(165, 142, 95, 255), width=3)
    dr.text((W // 2, 888), "DEDICATED OCTOBER 2011  •  1202 MITCH DANIELS BLVD", fill=(206, 184, 136, 255), font=f_sub, anchor="mm")
    save_aa(img, "hnly_dedication_lobby.png")


# 3. Quad Signage Atlas (Hanley Hall door header, glowing green EXIT, MFRI 210, MCDLS)
def gen_door_signage():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (40, 42, 46, 255))
    dr = ImageDraw.Draw(img)
    hw, hh = W // 2, H // 2
    # TL (0..hw, 0..hh): "Hanley Hall" Purdue Entrance Header Plaque
    dr.rectangle([14, 14, hw - 14, hh - 14], fill=(32, 34, 38, 255), outline=(206, 184, 136, 255), width=10)
    dr.text((hw // 2, 145), "PURDUE UNIVERSITY", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 48, 1), anchor="mm")
    dr.text((hw // 2, 285), "HANLEY HALL", fill=(248, 245, 236, 255), font=get_font(FONT_SERIF, 118, 1), anchor="mm")
    dr.text((hw // 2, 415), "1202 MITCH DANIELS BLVD  •  HNLY", fill=(192, 186, 172, 255), font=get_font(FONT_BOLD, 38, 0), anchor="mm")
    # TR (hw..W, 0..hh): Glowing Green Commercial EXIT Sign (matches SP-SRC-07!)
    dr.rectangle([hw + 14, 14, W - 14, hh - 14], fill=(235, 238, 234, 255), outline=(140, 145, 148, 255), width=16)
    dr.rectangle([hw + 54, 54, W - 54, hh - 54], fill=(16, 112, 58, 255))
    dr.text((hw + hw // 2, hh // 2), "EXIT", fill=(224, 255, 232, 255), font=get_font(FONT_BOLD, 250, 1), anchor="mm")
    # BL (0..hw, hh..H): MFRI Suite 210 Plaque
    dr.rectangle([14, hh + 14, hw - 14, H - 14], fill=(36, 38, 42, 255), outline=(206, 184, 136, 255), width=10)
    dr.rectangle([14, hh + 14, hw - 14, hh + 135], fill=(206, 184, 136, 255))
    dr.text((hw // 2, hh + 75), "ROOM 210  •  PURDUE HHS", fill=(28, 28, 30, 255), font=get_font(FONT_BOLD, 48, 1), anchor="mm")
    dr.text((hw // 2, hh + 245), "MILITARY FAMILY", fill=(248, 246, 240, 255), font=get_font(FONT_BOLD, 74, 1), anchor="mm")
    dr.text((hw // 2, hh + 340), "RESEARCH INSTITUTE", fill=(248, 246, 240, 255), font=get_font(FONT_BOLD, 66, 1), anchor="mm")
    dr.text((hw // 2, hh + 435), "MFRI  •  CENTER FOR FAMILIES", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 38, 0), anchor="mm")
    # BR (hw..W, hh..H): MCDLS Welcome Plaque
    dr.rectangle([hw + 14, hh + 14, W - 14, H - 14], fill=(246, 242, 232, 255), outline=(72, 118, 92, 255), width=12)
    dr.rectangle([hw + 14, hh + 14, W - 14, hh + 135], fill=(56, 108, 84, 255))
    dr.text((hw + hw // 2, hh + 75), "FIRST FLOOR  •  LAB SCHOOL", fill=(248, 246, 238, 255), font=get_font(FONT_BOLD, 46, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 235), "MILLER CHILD DEVELOPMENT", fill=(36, 46, 42, 255), font=get_font(FONT_BOLD, 56, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 320), "LABORATORY SCHOOL", fill=(36, 46, 42, 255), font=get_font(FONT_BOLD, 58, 1), anchor="mm")
    dr.text((hw + hw // 2, hh + 420), "INFANT • TODDLER • PRESCHOOL  |  OBSERVATION", fill=(84, 96, 90, 255), font=get_font(FONT_BOLD, 34, 0), anchor="mm")
    save_aa(img, "hnly_door_signage.png")


# 4. Elevator Fixtures (Left: Brushed-Stainless Call Station; Right: Overhead Arrow Hall Lantern + Directory)
def gen_elevator_fixtures():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (210, 212, 214, 255))
    dr = ImageDraw.Draw(img)
    hw = W // 2
    # Left half: Brushed-Stainless Hall Call Station
    dr.rectangle([40, 30, hw - 40, H - 30], fill=(216, 218, 220, 255), outline=(120, 124, 128, 255), width=12)
    for y_s in range(44, H - 44, 6):
        c_s = 212 + ((y_s * 7) % 10)
        dr.line([(52, y_s), (hw - 52, y_s)], fill=(c_s, c_s + 1, c_s + 2, 255), width=2)
    dr.text((hw // 2, 125), "IN CASE OF FIRE", fill=(175, 42, 34, 255), font=get_font(FONT_BOLD, 44, 1), anchor="mm")
    dr.text((hw // 2, 185), "USE STAIRS • DO NOT USE ELEVATOR", fill=(55, 58, 62, 255), font=get_font(FONT_BOLD, 28, 0), anchor="mm")
    # Fire recall key cylinder
    dr.ellipse([hw // 2 - 36, 255, hw // 2 + 36, 327], fill=(155, 158, 162, 255), outline=(72, 74, 78, 255), width=6)
    dr.rectangle([hw // 2 - 5, 273, hw // 2 + 5, 310], fill=(35, 35, 38, 255))
    # Illuminated UP button (gold glow ring)
    dr.ellipse([hw // 2 - 96, 395, hw // 2 + 96, 587], fill=(242, 224, 166, 255), outline=(165, 132, 56, 255), width=10)
    dr.polygon([(hw // 2, 435), (hw // 2 - 52, 535), (hw // 2 + 52, 535)], fill=(38, 36, 32, 255))
    # DOWN button
    dr.ellipse([hw // 2 - 96, 650, hw // 2 + 96, 842], fill=(232, 234, 236, 255), outline=(110, 114, 118, 255), width=10)
    dr.polygon([(hw // 2, 802), (hw // 2 - 52, 702), (hw // 2 + 52, 702)], fill=(38, 36, 32, 255))
    # Right half top: Overhead Hall Lantern (Green UP + Floor "2" + Red DOWN)
    dr.rectangle([hw + 30, 40, W - 30, 460], fill=(36, 38, 42, 255), outline=(180, 174, 162, 255), width=14)
    dr.rectangle([hw + 75, 90, hw + 345, 410], fill=(42, 168, 92, 255), outline=(170, 235, 190, 255), width=8)
    dr.polygon([(hw + 210, 135), (hw + 120, 265), (hw + 170, 265), (hw + 170, 365), (hw + 250, 365), (hw + 250, 265), (hw + 300, 265)], fill=(238, 255, 242, 255))
    dr.rectangle([hw + 385, 90, hw + 639, 410], fill=(22, 24, 28, 255), outline=(120, 116, 108, 255), width=6)
    dr.text((hw + 512, 250), "HNLY", fill=(232, 198, 118, 255), font=get_font(FONT_BOLD, 84, 1), anchor="mm")
    dr.rectangle([hw + 679, 90, W - 75, 410], fill=(178, 52, 46, 255), outline=(238, 165, 155, 255), width=8)
    dr.polygon([(hw + 814, 365), (hw + 724, 235), (hw + 774, 235), (hw + 774, 135), (hw + 854, 135), (hw + 854, 235), (hw + 904, 235)], fill=(255, 236, 232, 255))
    # Right half bottom: Building Floor Directory
    dr.rectangle([hw + 30, 500, W - 30, H - 30], fill=(34, 36, 40, 255), outline=(206, 184, 136, 255), width=12)
    dr.text((hw + hw // 2, 565), "HANLEY HALL DIRECTORY", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 48, 1), anchor="mm")
    dr.line([(hw + 80, 610), (W - 80, 610)], fill=(165, 145, 100, 255), width=4)
    f_dir = get_font(FONT_BOLD, 36, 0)
    dr.text((hw + 95, 670), "3F   Center for Families • Aging • Boardroom • Rm 336", fill=(242, 240, 234, 255), font=f_dir, anchor="lm")
    dr.text((hw + 95, 765), "2F   HDFS Dept (256) • MFRI (210) • Fowler Skybridge", fill=(242, 240, 234, 255), font=f_dir, anchor="lm")
    dr.text((hw + 95, 860), "1F   Miller Child Development Lab School • Lobby", fill=(242, 240, 234, 255), font=f_dir, anchor="lm")
    save_aa(img, "hnly_elevator_fixtures.png")


# 5. Quad Interior Displays / Preschool Charts / Research Posters / Whiteboard
def gen_displays():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (242, 242, 238, 255))
    dr = ImageDraw.Draw(img)
    hw, hh = W // 2, H // 2
    # TL: 85" MFRI / Purdue HHS Presentation Screen
    dr.rectangle([16, 16, hw - 16, hh - 16], fill=(24, 30, 38, 255))
    dr.rectangle([16, 16, hw - 16, 165], fill=(206, 184, 136, 255))
    dr.text((hw // 2, 90), "PURDUE HHS  •  MILITARY FAMILY RESEARCH", fill=(24, 24, 28, 255), font=get_font(FONT_BOLD, 34, 1), anchor="mm")
    dr.text((hw // 2, 240), "Family Resilience & Early Childhood Outcomes", fill=(244, 246, 250, 255), font=get_font(FONT_BOLD, 36, 1), anchor="mm")
    # Crisp bar chart + trend graph
    bars = [260, 340, 420, 480, 540, 610]
    for i, bh in enumerate(bars):
        bx = 90 + i * 135
        dr.rectangle([bx, 910 - bh, bx + 88, 910], fill=(206, 184, 136, 255) if i % 2 == 0 else (92, 162, 198, 255))
    dr.line([(70, 910), (950, 910)], fill=(190, 198, 208, 255), width=5)
    # TR: Bright MCDLS Early Childhood Alphabet & Shapes Wall Chart
    dr.rectangle([hw + 16, 16, W - 16, hh - 16], fill=(252, 248, 236, 255), outline=(74, 146, 112, 255), width=14)
    dr.rectangle([hw + 16, 16, W - 16, 155], fill=(64, 138, 108, 255))
    dr.text((hw + hw // 2, 86), "EXPLORE • PLAY • GROW  •  MCDLS", fill=(255, 252, 240, 255), font=get_font(FONT_BOLD, 46, 1), anchor="mm")
    colors = [(224, 92, 74), (235, 168, 52), (76, 158, 112), (72, 134, 198), (156, 104, 184)]
    letters = "ABCDEFGHIJKLMNO"
    for idx, ch in enumerate(letters):
        r, c = idx // 5, idx % 5
        cx = hw + 135 + c * 185
        cy = 285 + r * 235
        dr.rounded_rectangle([cx - 72, cy - 72, cx + 72, cy + 72], radius=22, fill=(*colors[idx % 5], 255))
        dr.text((cx, cy), ch, fill=(255, 255, 255, 255), font=get_font(FONT_BOLD, 92, 1), anchor="mm")
    # BL: HDFS Research Poster (for 2F Skybridge Gallery & Grad Commons)
    dr.rectangle([16, hh + 16, hw - 16, H - 16], fill=(248, 246, 240, 255), outline=(42, 46, 52, 255), width=10)
    dr.rectangle([16, hh + 16, hw - 16, hh + 185], fill=(38, 42, 48, 255))
    dr.text((hw // 2, hh + 80), "HUMAN DEVELOPMENT & FAMILY SCIENCE", fill=(206, 184, 136, 255), font=get_font(FONT_BOLD, 40, 1), anchor="mm")
    dr.text((hw // 2, hh + 140), "Longitudinal Developmental Ecology Study — Purdue University", fill=(235, 235, 235, 255), font=get_font(FONT_BOLD, 28, 0), anchor="mm")
    for c_i in range(3):
        bx0 = 52 + c_i * 318
        dr.rectangle([bx0, hh + 225, bx0 + 286, hh + 560], fill=(234, 232, 224, 255), outline=(175, 170, 158, 255), width=4)
        dr.rectangle([bx0 + 18, hh + 245, bx0 + 268, hh + 290], fill=(74, 114, 146, 255))
        for ln in range(6):
            dr.rectangle([bx0 + 20, hh + 318 + ln * 36, bx0 + 258 - (ln % 3) * 35, hh + 334 + ln * 36], fill=(125, 128, 132, 255))
    dr.rectangle([52, hh + 595, hw - 52, H - 55], fill=(228, 236, 242, 255), outline=(92, 124, 150, 255), width=5)
    pts = [(110, H - 120), (260, H - 185), (420, H - 245), (580, H - 290), (740, H - 355), (900, H - 395)]
    dr.line(pts, fill=(182, 74, 52, 255), width=12)
    # BR: Crisp Dry-Erase Whiteboard w/ Lesson & Seminar Notes
    dr.rectangle([hw + 16, hh + 16, W - 16, H - 16], fill=(246, 248, 249, 255), outline=(180, 184, 188, 255), width=12)
    dr.text((hw + 70, hh + 95), "HDFS 310 / RESEARCH SEMINAR NOTES", fill=(32, 78, 142, 255), font=get_font(FONT_BOLD, 42, 1), anchor="lm")
    dr.line([(hw + 70, hh + 145), (W - 90, hh + 145)], fill=(32, 78, 142, 255), width=5)
    notes = [
        ("• Cohort Wave 4 coding complete (N = 284)", (44, 48, 54, 255)),
        ("• Observation Booth B: 10:00 AM Preschool", (42, 122, 68, 255)),
        ("• MFRI Policy Brief Review -> Rm 210", (174, 52, 44, 255)),
        ("• Fowler Skybridge Seminar: Thu 2:30 PM", (44, 48, 54, 255)),
    ]
    for i_n, (txt, col) in enumerate(notes):
        dr.text((hw + 80, hh + 235 + i_n * 115), txt, fill=col, font=get_font(FONT_BOLD, 38, 0), anchor="lm")
    save_aa(img, "hnly_hdfs_displays.png")


# 6. Gridded Ceramic Restroom Tile (seamless 300x300 mm grid)
def gen_restroom_tile():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (178, 176, 170, 255))
    dr = ImageDraw.Draw(img)
    n = 8
    step = W // n
    rng = random.Random(15206)
    for r in range(n):
        for c in range(n):
            v = rng.randint(232, 242)
            dr.rectangle([c * step + 4, r * step + 4, (c + 1) * step - 4, (r + 1) * step - 4],
                         fill=(v, v - 1, v - 5, 255))
    save_aa(img, "hnly_restroom_tile.png")


# 7. Crisp 2x2 / 2x4 Architectural ACT Ceiling Tile Grid (SP-SRC-01b!)
def gen_act_ceiling():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (195, 196, 192, 255))  # Crisp T-bar grid
    dr = ImageDraw.Draw(img)
    rng = random.Random(15207)
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 256 + 6, r * 256 + 6
            x1, y1 = (c + 1) * 256 - 6, (r + 1) * 256 - 6
            dr.rectangle([x0, y0, x1, y1], fill=(242, 241, 236, 255))
            # Fine acoustic pin-perforation speckle
            for _ in range(140):
                px = rng.randint(x0 + 8, x1 - 8)
                py = rng.randint(y0 + 8, y1 - 8)
                dr.rectangle([px, py, px + 2, py + 2], fill=(214, 213, 206, 255))
    save_aa(img, "hnly_act_ceiling.png")


# 8. Natural White-Oak Wood Plank Texture (0 TEX_WAVE, crisp narrow architectural strips!)
def gen_oak_plank():
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (146, 112, 76, 255))
    dr = ImageDraw.Draw(img)
    rng = random.Random(15208)
    n_planks = 16
    ph = H // n_planks
    for r in range(n_planks):
        y0, y1 = r * ph + 2, (r + 1) * ph - 2
        # 2 staggered end-joints per row
        j1 = rng.randint(240, 960)
        j2 = j1 + rng.randint(680, 960)
        segs = [(0, j1), (j1, min(W, j2)), (min(W, j2), W)]
        for sx0, sx1 in segs:
            if sx1 - sx0 < 20:
                continue
            # Coupled warm natural white-oak luminance shift (ZERO green/pink mismatch!)
            lum = rng.randint(-14, 14)
            br = 186 + lum
            bg = 148 + int(lum * 0.85)
            bb = 104 + int(lum * 0.65)
            dr.rectangle([sx0 + 1, y0, sx1 - 1, y1], fill=(br, bg, bb, 255))
            # Fine linear oak grain fibers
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
    gen_restroom_tile()
    gen_act_ceiling()
    gen_oak_plank()
