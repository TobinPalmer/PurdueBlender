"""
Generate 10 high-resolution bespoke RGBA TrueType textures for
Rank 171: Gemini Cooperative (172 Littleton St, West Lafayette, IN).
All text margins are generously padded so zero characters clip.
"""
from __future__ import annotations
import os
import math
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "massing_gemini_cooperative_fid825", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size: int, serif: bool = False, bold: bool = True):
    candidates = []
    if serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
    else:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, text: str, cx: float, cy: float, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=font, fill=fill)


def save_tex(img: Image.Image, name: str):
    path = os.path.join(OUT_DIR, name)
    img.convert("RGBA").save(path)
    print(f"Saved {path} ({img.size[0]}x{img.size[1]})")


# 1. Weathered Indiana Limestone Monument Sign (official_home_exterior.jpg!)
def make_monument_sign():
    W, H = 2048, 768
    img = Image.new("RGBA", (W, H), (176, 165, 142, 255))
    dr = ImageDraw.Draw(img)
    # Subtle natural limestone veining & warm weathering bands
    for y in range(0, H, 4):
        delta = int(6 * math.sin(y * 0.035) + 4 * math.cos(y * 0.11))
        col = (max(0, min(255, 174 + delta)), max(0, min(255, 163 + delta)), max(0, min(255, 140 + delta)), 255)
        dr.line([(0, y), (W, y)], fill=col, width=4)
    # Subtle chiseled inner border
    dr.rectangle([28, 28, W - 28, H - 28], outline=(130, 120, 100, 255), width=6)
    f_big = load_font(225, serif=True, bold=True)
    f_sub = load_font(118, serif=True, bold=False)
    f_yr = load_font(86, serif=True, bold=False)
    ink = (28, 26, 22, 255)
    shd = (120, 112, 96, 255)
    # Engraved drop shadow + crisp dark charcoal text
    for dx, dy, c in [(4, 4, shd), (0, 0, ink)]:
        draw_centered(dr, "GEMINI", W * 0.50 + dx, H * 0.40 + dy, f_big, c)
        draw_centered(dr, "EST.", W * 0.12 + dx, H * 0.39 + dy, f_yr, c)
        draw_centered(dr, "1972", W * 0.88 + dx, H * 0.39 + dy, f_yr, c)
        draw_centered(dr, "172 LITTLETON", W * 0.50 + dx, H * 0.74 + dy, f_sub, c)
    save_tex(img, "GEMINI_Monument_Sign.png")


# 2. Dark-Wood Lawn Sign by ADA Ramp ("GEMINI / 172 LITTLETON")
def make_lawn_sign():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (56, 42, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([22, 22, W - 22, H - 22], outline=(196, 176, 134, 255), width=7)
    dr.rectangle([38, 38, W - 38, H - 38], outline=(140, 124, 92, 255), width=3)
    f_big = load_font(154, serif=True, bold=True)
    f_sub = load_font(76, serif=True, bold=False)
    draw_centered(dr, "GEMINI", W * 0.5, H * 0.39, f_big, (238, 226, 198, 255))
    dr.line([(180, H * 0.61), (W - 180, H * 0.61)], fill=(196, 170, 110, 255), width=4)
    draw_centered(dr, "172 LITTLETON", W * 0.5, H * 0.76, f_sub, (224, 210, 178, 255))
    save_tex(img, "GEMINI_Lawn_Sign.png")


# 3. Official Gemini Cooperative Heritage Crest & Pillars Plaque (gallery_2 & gallery_4!)
def make_crest_banner():
    W, H = 1024, 1400
    img = Image.new("RGBA", (W, H), (22, 54, 42, 255))
    dr = ImageDraw.Draw(img)
    # Border trim
    dr.rectangle([28, 28, W - 28, H - 28], outline=(204, 168, 86, 255), width=8)
    dr.rectangle([48, 48, W - 48, H - 48], outline=(158, 128, 64, 255), width=3)
    # Crest emblem (red ribbon ring + black shield + gold twin chevron)
    cx, cy = W // 2, 290
    dr.ellipse([cx - 175, cy - 175, cx + 175, cy + 175], fill=(148, 32, 34, 255), outline=(214, 176, 86, 255), width=8)
    dr.ellipse([cx - 140, cy - 140, cx + 140, cy + 140], fill=(24, 26, 28, 255), outline=(214, 176, 86, 255), width=5)
    # Gold architectural twin-pillar chevron inside shield
    dr.polygon([(cx, cy - 92), (cx + 88, cy + 52), (cx + 50, cy + 52), (cx, cy - 30), (cx - 50, cy + 52), (cx - 88, cy + 52)],
               fill=(218, 178, 76, 255))
    dr.rectangle([cx - 22, cy + 8, cx - 6, cy + 78], fill=(218, 178, 76, 255))
    dr.rectangle([cx + 6, cy + 8, cx + 22, cy + 78], fill=(218, 178, 76, 255))
    f_yr = load_font(30, serif=True, bold=True)
    draw_centered(dr, "EST. 1972", cx, cy + 106, f_yr, (236, 206, 128, 255))

    f_title = load_font(124, serif=True, bold=True)
    f_sub = load_font(52, serif=True, bold=False)
    f_pcc = load_font(27, serif=False, bold=True)
    f_pil = load_font(48, serif=True, bold=True)
    f_desc = load_font(32, serif=False, bold=False)

    draw_centered(dr, "GEMINI", cx, 565, f_title, (246, 242, 232, 255))
    draw_centered(dr, "COOPERATIVE", cx, 668, f_sub, (218, 182, 98, 255))
    draw_centered(dr, "PURDUE UNIVERSITY  •  172 LITTLETON STREET", cx, 742, f_pcc, (206, 214, 204, 255))
    dr.line([(120, 795), (W - 120, 795)], fill=(204, 168, 86, 255), width=5)

    pillars = [
        ("BROTHERHOOD", "Self-governed cooperative living since 1972"),
        ("SCHOLASTICS", "Dedicated study tables & academic excellence"),
        ("ATHLETICS", "Purdue intramural & cooperative championships"),
    ]
    for i, (hdr, sub) in enumerate(pillars):
        y0 = 855 + i * 162
        dr.rounded_rectangle([105, y0, W - 105, y0 + 132], radius=16, fill=(16, 40, 31, 255), outline=(196, 162, 82, 255), width=4)
        draw_centered(dr, hdr, cx, y0 + 44, f_pil, (226, 190, 98, 255))
        draw_centered(dr, sub, cx, y0 + 96, f_desc, (232, 232, 224, 255))
    save_tex(img, "GEMINI_Crest_Banner.png")


# 4. Framed Composite Portrait Board (Dining Hall / Foyer — refined architectural style!)
def make_composite_wall():
    W, H = 1600, 1100
    img = Image.new("RGBA", (W, H), (242, 236, 224, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(28, 60, 44, 255), width=16)
    dr.rectangle([54, 54, W - 54, H - 54], outline=(186, 150, 74, 255), width=5)

    f_hdr = load_font(62, serif=True, bold=True)
    f_sub = load_font(34, serif=True, bold=False)
    f_nm = load_font(18, serif=False, bold=True)
    draw_centered(dr, "GEMINI COOPERATIVE", W // 2, 120, f_hdr, (24, 54, 40, 255))
    draw_centered(dr, "PURDUE UNIVERSITY  •  CLASS COMPOSITE  •  172 LITTLETON", W // 2, 178, f_sub, (118, 92, 46, 255))
    dr.line([(160, 216), (W - 160, 216)], fill=(186, 150, 74, 255), width=4)

    # 4 rows x 8 columns of clean classical portrait frames (subtle silhouette busts, zero cartoon faces!)
    cols, rows = 8, 4
    margin_x, top_y = 110, 250
    cell_w = (W - 2 * margin_x) / cols
    cell_h = (H - top_y - 95) / rows
    roles = ["PRESIDENT", "VICE PRES.", "TREASURER", "SECRETARY", "HOUSE MGR.", "STEWARD", "RISK MGR.", "SCHOLASTIC"]
    for r in range(rows):
        for c in range(cols):
            cx = margin_x + (c + 0.5) * cell_w
            cy = top_y + (r + 0.42) * cell_h
            pw, ph = 52, 66
            bg_c = (44, 56, 50, 255) if (r + c) % 2 == 0 else (52, 62, 56, 255)
            dr.rectangle([cx - pw, cy - ph, cx + pw, cy + ph], fill=bg_c, outline=(176, 144, 78, 255), width=3)
            # Subtle formal coat-and-tie silhouette
            dr.ellipse([cx - 20, cy - 42, cx + 20, cy + 4], fill=(198, 186, 168, 255))
            dr.chord([cx - 42, cy + 6, cx + 42, cy + 88], start=180, end=360, fill=(32, 34, 38, 255))
            dr.polygon([(cx - 10, cy + 8), (cx + 10, cy + 8), (cx, cy + 36)], fill=(235, 232, 224, 255))
            lbl = roles[c] if r == 0 else f"BROTHER #{r * cols + c + 1:02d}"
            draw_centered(dr, lbl, cx, cy + ph + 18, f_nm, (46, 42, 36, 255))
    save_tex(img, "GEMINI_Composite_Wall.png")


# 5. Co-op Weekly Kitchen & Chore Roster Board
def make_chore_roster():
    W, H = 1600, 1024
    img = Image.new("RGBA", (W, H), (246, 245, 240, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W, 148], fill=(24, 62, 46, 255))
    f_h = load_font(38, serif=True, bold=True)
    f_sh = load_font(28, serif=False, bold=True)
    f_col = load_font(32, serif=False, bold=True)
    f_cell = load_font(28, serif=False, bold=False)
    draw_centered(dr, "GEMINI COOPERATIVE  —  WEEKLY KITCHEN & DUTY ROSTER", W // 2, 58, f_h, (246, 242, 230, 255))
    draw_centered(dr, "DINNER SERVED 5:45 PM  •  ALL DISHES SANITIZED BY 7:30 PM", W // 2, 114, f_sh, (218, 186, 104, 255))

    headers = ["DAY", "HEAD COOK", "SOUS / PREP", "DISH CREW", "HOUSE DUTY"]
    col_xs = [60, 270, 580, 910, 1240, 1540]
    y_hdr = 180
    dr.rectangle([60, y_hdr, 1540, y_hdr + 70], fill=(198, 168, 92, 255))
    for i, htxt in enumerate(headers):
        draw_centered(dr, htxt, 0.5 * (col_xs[i] + col_xs[i + 1]), y_hdr + 35, f_col, (26, 30, 26, 255))

    rows = [
        ("MON", "M. Carter",   "T. Nguyen",  "J. Miller / B. Ross",   "Dining Hall"),
        ("TUE", "D. Alvarez",  "C. Brooks",  "A. Patel / N. Hayes",   "Foyer & Stairs"),
        ("WED", "L. Bennett",  "K. Stewart", "R. Cooper / S. Park",   "2F Bathroom"),
        ("THU", "E. Sullivan", "G. Price",   "H. Reed / P. Foster",   "Living & Sunroom"),
        ("FRI", "J. Wallace",  "W. Adams",   "D. Grant / C. Myers",   "3F Hall & Study"),
        ("SAT", "Open Brunch", "Steward",    "Self-Clean Rotation",   "Lawn & Porch"),
        ("SUN", "House Dinner","Exec Crew",  "All-House Cleanup",     "Chapter Setup"),
    ]
    row_h = 98
    for r_idx, row in enumerate(rows):
        y0 = y_hdr + 72 + r_idx * row_h
        bg = (234, 238, 232, 255) if r_idx % 2 == 0 else (246, 246, 242, 255)
        dr.rectangle([60, y0, 1540, y0 + row_h - 4], fill=bg, outline=(185, 190, 182, 255), width=2)
        for c_idx, val in enumerate(row):
            draw_centered(dr, val, 0.5 * (col_xs[c_idx] + col_xs[c_idx + 1]), y0 + row_h * 0.48,
                          f_col if c_idx == 0 else f_cell, (28, 42, 34, 255))
    save_tex(img, "GEMINI_Chore_Roster.png")


# 6. Academic Study Whiteboard (1F Study Room / 2F Study Alcove)
def make_study_whiteboard():
    W, H = 1600, 1024
    img = Image.new("RGBA", (W, H), (245, 247, 248, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([20, 20, W - 20, H - 20], outline=(180, 188, 194, 255), width=6)
    f_h = load_font(40, serif=False, bold=True)
    f_m = load_font(34, serif=False, bold=True)
    f_s = load_font(28, serif=False, bold=False)

    draw_centered(dr, "GEMINI SCHOLASTICS  —  SPRING EXAM STUDY BOARD", W // 2, 78, f_h, (22, 62, 46, 255))
    dr.line([(70, 130), (W - 70, 130)], fill=(184, 150, 72, 255), width=5)

    # Left column: Engineering mechanics diagram
    dr.text((80, 165), "ME 270 — Beam Bending & Shear", font=f_m, fill=(32, 74, 132, 255))
    dr.line([(120, 310), (680, 310)], fill=(38, 44, 52, 255), width=8)
    dr.polygon([(120, 314), (96, 360), (144, 360)], outline=(38, 44, 52, 255), width=4)
    dr.ellipse([660, 316, 700, 356], outline=(38, 44, 52, 255), width=4)
    dr.line([(400, 215), (400, 300)], fill=(178, 42, 42, 255), width=6)
    dr.polygon([(400, 304), (386, 276), (414, 276)], fill=(178, 42, 42, 255))
    dr.text((420, 225), "P = 12 kN", font=f_s, fill=(178, 42, 42, 255))
    dr.text((100, 400), "M_max = P*L / 4 = 18.0 kN-m", font=f_s, fill=(40, 44, 48, 255))
    dr.text((100, 452), "sigma = M*c / I  <=  sigma_allow", font=f_s, fill=(40, 44, 48, 255))

    # Right column: ECE / CS & Quiet Hours
    dr.line([(810, 160), (810, 940)], fill=(205, 210, 214, 255), width=3)
    dr.text((860, 165), "MA 265 / ECE 20001 Review", font=f_m, fill=(138, 52, 34, 255))
    dr.text((860, 230), "• Eigenvalues: det(A - lambda*I) = 0", font=f_s, fill=(40, 44, 48, 255))
    dr.text((860, 282), "• KCL / KVL Nodal Analysis Ch. 4", font=f_s, fill=(40, 44, 48, 255))
    dr.text((860, 334), "• Laplace: L{f'(t)} = sF(s) - f(0)", font=f_s, fill=(40, 44, 48, 255))

    dr.rounded_rectangle([855, 440, 1510, 910], radius=18, fill=(232, 240, 234, 255), outline=(42, 92, 68, 255), width=4)
    dr.text((895, 475), "QUIET STUDY HOURS", font=f_m, fill=(22, 62, 46, 255))
    dr.text((895, 545), "Sun–Thu:  7:00 PM – 11:30 PM", font=f_s, fill=(36, 40, 38, 255))
    dr.text((895, 605), "Study Tables: 1F Library & 2F Alcove", font=f_s, fill=(36, 40, 38, 255))
    dr.text((895, 665), "House GPA Goal:  3.45+ (PCC #1)", font=f_s, fill=(140, 102, 28, 255))
    dr.text((895, 735), "Chapter Meeting: Sunday 6:30 PM", font=f_s, fill=(36, 40, 38, 255))
    dr.text((895, 795), "PDOG Goal: $15,000 Scholarship Fund", font=f_s, fill=(22, 62, 46, 255))

    # Bottom left: Thermo cycle chart
    dr.rounded_rectangle([80, 540, 740, 910], radius=16, fill=(238, 242, 248, 255), outline=(58, 92, 138, 255), width=3)
    dr.text((115, 570), "ME 200 — Ideal Rankine Cycle", font=f_m, fill=(32, 74, 132, 255))
    dr.line([(160, 860), (680, 860)], fill=(50, 56, 64, 255), width=4)
    dr.line([(160, 640), (160, 860)], fill=(50, 56, 64, 255), width=4)
    dr.polygon([(220, 820), (260, 710), (540, 665), (560, 820)], outline=(32, 108, 76, 255), width=6)
    dr.text((575, 830), "s (kJ/kg-K)", font=f_s, fill=(60, 64, 68, 255))
    dr.text((110, 635), "T", font=f_s, fill=(60, 64, 68, 255))
    save_tex(img, "GEMINI_Study_Whiteboard.png")


# 7. Student Workstation Monitor Graphic
def make_monitor_cad():
    W, H = 1280, 800
    img = Image.new("RGBA", (W, H), (22, 26, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W, 56], fill=(32, 38, 48, 255))
    f_t = load_font(26, serif=False, bold=True)
    f_c = load_font(22, serif=False, bold=False)
    dr.text((28, 14), "PURDUE ENGINEERING  —  SOLIDWORKS / MATLAB WORKSPACE", font=f_t, fill=(214, 184, 102, 255))
    dr.rectangle([24, 78, 340, H - 24], fill=(28, 34, 42, 255), outline=(56, 66, 78, 255), width=2)
    lines = ["main_truss.py", "fea_solver.m", "beam_stress.csv", "lab_report.tex", "cad_assembly.sld", "mesh_nodes: 4820", "safety_fac: 2.84"]
    for i, ln in enumerate(lines):
        dr.text((44, 104 + i * 48), ln, font=f_c, fill=(182, 212, 198, 255) if i < 5 else (218, 188, 106, 255))
    dr.rectangle([364, 78, W - 24, H - 24], fill=(18, 24, 30, 255), outline=(56, 66, 78, 255), width=2)
    # Grid + wireframe truss
    for gx in range(400, W - 40, 60):
        dr.line([(gx, 96), (gx, H - 40)], fill=(30, 40, 50, 255), width=1)
    for gy in range(110, H - 40, 60):
        dr.line([(380, gy), (W - 40, gy)], fill=(30, 40, 50, 255), width=1)
    pts = [(440, 560), (620, 320), (820, 560), (1000, 320), (1180, 560)]
    for i in range(len(pts) - 1):
        dr.line([pts[i], pts[i + 1]], fill=(68, 196, 152, 255), width=6)
    dr.line([pts[0], pts[2], pts[4]], fill=(216, 178, 86, 255), width=6)
    dr.line([pts[1], pts[3]], fill=(216, 178, 86, 255), width=6)
    for px, py in pts:
        dr.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(242, 244, 246, 255))
    save_tex(img, "GEMINI_Monitor_CAD.png")


# 8. Game Lounge / Sunroom TV Broadcast Screen
def make_tv_game():
    W, H = 1600, 900
    img = Image.new("RGBA", (W, H), (26, 32, 42, 255))
    dr = ImageDraw.Draw(img)
    # Stylized hardwood basketball court
    dr.polygon([(140, 690), (1460, 690), (1320, 210), (280, 210)], fill=(196, 152, 96, 255), outline=(245, 242, 232, 255), width=8)
    dr.ellipse([690, 355, 910, 515], fill=(24, 24, 24, 255), outline=(212, 176, 86, 255), width=8)
    f_p = load_font(96, serif=True, bold=True)
    draw_centered(dr, "P", 800, 434, f_p, (216, 180, 88, 255))
    # Scoreboard lower bar
    dr.rectangle([0, 725, W, H], fill=(18, 20, 24, 255))
    dr.rectangle([0, 725, W, 735], fill=(212, 176, 86, 255))
    f_sc = load_font(64, serif=False, bold=True)
    f_sm = load_font(36, serif=False, bold=True)
    draw_centered(dr, "PURDUE  78", 380, 815, f_sc, (224, 188, 96, 255))
    draw_centered(dr, "2ND  •  04:12", 800, 815, f_sm, (240, 240, 238, 255))
    draw_centered(dr, "INDIANA  62", 1220, 815, f_sc, (228, 86, 82, 255))
    dr.rounded_rectangle([54, 42, 560, 114], radius=12, fill=(18, 20, 24, 230), outline=(212, 176, 86, 255), width=4)
    draw_centered(dr, "MACKEY ARENA  •  LIVE", 307, 78, f_sm, (240, 236, 224, 255))
    save_tex(img, "GEMINI_TV_Game.png")


# 9. Craftsman Arts & Crafts Area Rug
def make_rug_craftsman():
    W, H = 1400, 1000
    img = Image.new("RGBA", (W, H), (34, 62, 48, 255))
    dr = ImageDraw.Draw(img)
    # Multi-layered geometric Craftsman border (cream, terracotta, gold, deep green)
    borders = [
        (24, (132, 54, 42, 255), 26),
        (68, (224, 212, 186, 255), 14),
        (98, (186, 152, 82, 255), 18),
        (134, (24, 46, 36, 255), 10),
    ]
    for inset, col, w in borders:
        dr.rectangle([inset, inset, W - inset, H - inset], outline=col, width=w)
    dr.rectangle([156, 156, W - 156, H - 156], fill=(228, 218, 196, 255))
    # Subtle woven warp lines
    for y in range(160, H - 160, 10):
        dr.line([(160, y), (W - 160, y)], fill=(218, 208, 186, 255), width=2)
    # Center Arts & Crafts diamond medallion
    cx, cy = W // 2, H // 2
    dr.polygon([(cx, cy - 230), (cx + 320, cy), (cx, cy + 230), (cx - 320, cy)],
               fill=(34, 62, 48, 255), outline=(186, 152, 82, 255), width=12)
    dr.polygon([(cx, cy - 140), (cx + 195, cy), (cx, cy + 140), (cx - 195, cy)],
               fill=(136, 56, 44, 255), outline=(228, 218, 196, 255), width=8)
    dr.polygon([(cx, cy - 68), (cx + 95, cy), (cx, cy + 68), (cx - 95, cy)],
               fill=(196, 162, 88, 255))
    # Corner squares
    for sx in (210, W - 290):
        for sy in (200, H - 280):
            dr.rectangle([sx, sy, sx + 80, sy + 80], fill=(34, 62, 48, 255), outline=(186, 152, 82, 255), width=6)
    save_tex(img, "GEMINI_Rug_Craftsman.png")


# 10. Crisp Authentic U.S. Flag for Front Flagpole
def make_us_flag():
    W, H = 1200, 650
    img = Image.new("RGBA", (W, H), (242, 240, 236, 255))
    dr = ImageDraw.Draw(img)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle([0, int(i * sh), W, int((i + 1) * sh)], fill=(168, 30, 42, 255))
    cw, ch = int(W * 0.40), int(7 * sh)
    dr.rectangle([0, 0, cw, ch], fill=(24, 42, 86, 255))
    # 9 rows of crisp stars (6-5 alternating = 50 stars)
    for r in range(9):
        n_st = 6 if r % 2 == 0 else 5
        y = (r + 1) * (ch / 10.0)
        for c in range(n_st):
            x = (c + (0.7 if r % 2 == 0 else 1.2)) * (cw / 6.4)
            rad = 9
            dr.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(244, 244, 242, 255))
    save_tex(img, "GEMINI_US_Flag.png")


if __name__ == "__main__":
    make_monument_sign()
    make_lawn_sign()
    make_crest_banner()
    make_composite_wall()
    make_chore_roster()
    make_study_whiteboard()
    make_monitor_cad()
    make_tv_game()
    make_rug_craftsman()
    make_us_flag()
    print("ALL 10 GEMINI TEXTURES GENERATED.")
