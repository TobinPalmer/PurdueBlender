#!/usr/bin/env python3
"""Generate crisp 2x-supersampled RGBA interior graphics for R148 NSERL (revision_r01)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=False, mono=False):
    candidates = []
    if mono:
        candidates = [
            "/System/Library/Fonts/Menlo.ttc",
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Courier New.ttf",
        ]
    elif bold:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_2x(img, name, target_size):
    out = img.resize(target_size, Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    out.save(path, "PNG")
    print(f"Saved {path} ({target_size[0]}x{target_size[1]})")


def make_lobby_usle_plaque():
    """2048x1024 (drawn at 4096x2048) USDA-ARS NSERL & 2003 ASAE USLE Historic Landmark wall display."""
    W, H = 4096, 2048
    img = Image.new("RGBA", (W, H), (22, 34, 50, 255))
    d = ImageDraw.Draw(img)

    # Subtle architectural dark-slate gradient bands & fine gold rule border
    for y in range(H):
        t = y / H
        r = int(20 + 12 * (1 - t))
        g = int(32 + 16 * (1 - t))
        b = int(48 + 20 * (1 - t))
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Outer double brass border inset safely 90px
    d.rectangle([90, 90, W - 90, H - 90], outline=(198, 162, 92, 255), width=10)
    d.rectangle([118, 118, W - 118, H - 118], outline=(140, 118, 72, 220), width=4)

    # Top header banner
    d.rectangle([140, 140, W - 140, 420], fill=(15, 25, 38, 255))
    d.line([(140, 420), (W - 140, 420)], fill=(208, 174, 102, 255), width=6)

    # USDA green/blue emblem box top-left
    d.rectangle([185, 185, 470, 375], fill=(28, 78, 52, 255), outline=(220, 228, 232, 255), width=5)
    d.rectangle([185, 305, 470, 375], fill=(24, 58, 108, 255))
    d.text((215, 205), "USDA", fill=(245, 248, 250, 255), font=load_font(84, bold=True))
    d.text((228, 315), "ARS - NSERL", fill=(228, 238, 244, 255), font=load_font(36, bold=True))

    # Header titles
    d.text((525, 185), "NATIONAL SOIL EROSION RESEARCH LABORATORY", fill=(245, 246, 248, 255), font=load_font(96, bold=True))
    d.text((525, 305), "U.S. DEPARTMENT OF AGRICULTURE  •  AGRICULTURAL RESEARCH SERVICE  •  WEST LAFAYETTE, INDIANA", fill=(204, 178, 116, 255), font=load_font(48, bold=True))

    # Left panel: 2003 ASAE Historic Landmark Plaque (USLE)
    lx0, ly0, lx1, ly1 = 180, 480, 1980, 1880
    d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=24, fill=(38, 30, 22, 255), outline=(204, 168, 96, 255), width=8)
    d.rounded_rectangle([lx0 + 26, ly0 + 26, lx1 - 26, ly1 - 26], radius=16, outline=(160, 132, 76, 220), width=3)

    d.text((lx0 + 80, ly0 + 68), "ASAE HISTORIC LANDMARK OF AGRICULTURAL ENGINEERING", fill=(226, 192, 118, 255), font=load_font(48, bold=True))
    d.text((lx0 + 80, ly0 + 145), "UNIVERSAL SOIL LOSS EQUATION (USLE)", fill=(250, 244, 228, 255), font=load_font(74, bold=True))
    d.line([(lx0 + 80, ly0 + 245), (lx1 - 80, ly0 + 245)], fill=(198, 162, 92, 255), width=4)

    # Big Equation Box
    d.rounded_rectangle([lx0 + 110, ly0 + 295, lx1 - 110, ly0 + 545], radius=18, fill=(24, 20, 15, 255), outline=(218, 182, 108, 255), width=5)
    d.text((lx0 + 235, ly0 + 355), "A  =  R  •  K  •  L  •  S  •  C  •  P", fill=(246, 218, 146, 255), font=load_font(104, bold=True))

    lines = [
        "Developed at Purdue University & USDA-ARS by Walter H. Wischmeier",
        "and Dwight D. Smith (Agriculture Handbooks 282 & 537, 1965–1978).",
        "",
        "•  R : Rainfall-runoff erosivity factor",
        "•  K : Soil erodibility factor",
        "•  L, S : Slope length and steepness topographic factors",
        "•  C, P : Cover-management and support practice factors",
        "",
        "Dedicated 2003 — Honoring 45+ years of conservation science",
        "at 275 South Russell Street, West Lafayette, IN 47907.",
    ]
    yy = ly0 + 605
    f_body = load_font(44, bold=False)
    for ln in lines:
        d.text((lx0 + 85, yy), ln, fill=(235, 228, 212, 255), font=f_body)
        yy += 66

    # Right panel: Research Mission & Hydraulic Simulation Schematic
    rx0, ry0, rx1, ry1 = 2050, 480, W - 180, 1880
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=24, fill=(26, 42, 62, 255), outline=(112, 158, 196, 255), width=6)
    d.text((rx0 + 75, ry0 + 68), "PROCESS-BASED EROSION SCIENCE", fill=(168, 212, 244, 255), font=load_font(56, bold=True))
    d.text((rx0 + 75, ry0 + 148), "WEPP  •  Rainfall Simulators  •  Water Quality", fill=(238, 244, 248, 255), font=load_font(46, bold=False))
    d.line([(rx0 + 75, ry0 + 225), (rx1 - 75, ry0 + 225)], fill=(112, 158, 196, 220), width=4)

    # Stylized hillslope & rainfall graphic
    gx0, gy0, gx1, gy1 = rx0 + 95, ry0 + 280, rx1 - 95, ry0 + 910
    d.rounded_rectangle([gx0, gy0, gx1, gy1], radius=16, fill=(18, 30, 46, 255), outline=(88, 128, 162, 255), width=4)
    # Grid lines
    for i in range(1, 6):
        gy = gy0 + i * (gy1 - gy0) // 6
        d.line([(gx0 + 30, gy), (gx1 - 30, gy)], fill=(38, 56, 78, 255), width=2)
    # Raindrops falling from top bar (Drop Tower nozzles)
    d.rectangle([gx0 + 90, gy0 + 42, gx1 - 90, gy0 + 66], fill=(176, 186, 196, 255))
    for i in range(14):
        rx = gx0 + 130 + i * 105
        for j in range(4):
            ry = gy0 + 95 + j * 85 + (i % 2) * 30
            d.line([(rx, ry), (rx - 8, ry + 36)], fill=(120, 195, 245, 220), width=5)
    # Sloped soil profile polygon
    poly = [
        (gx0 + 60, gy0 + 340),
        (gx0 + 520, gy0 + 395),
        (gx0 + 1060, gy0 + 485),
        (gx1 - 60, gy0 + 545),
        (gx1 - 60, gy1 - 30),
        (gx0 + 60, gy1 - 30),
    ]
    d.polygon(poly, fill=(118, 76, 48, 255), outline=(196, 152, 108, 255))
    # Runoff water film
    runoff = [
        (gx0 + 60, gy0 + 328),
        (gx0 + 520, gy0 + 382),
        (gx0 + 1060, gy0 + 470),
        (gx1 - 60, gy0 + 528),
        (gx1 - 60, gy0 + 548),
        (gx0 + 1060, gy0 + 488),
        (gx0 + 520, gy0 + 398),
        (gx0 + 60, gy0 + 342),
    ]
    d.polygon(runoff, fill=(78, 168, 228, 235))
    d.text((gx0 + 75, gy1 - 95), "12 m Drop Tower & 10 m Tilting Hydraulic Flume Simulation", fill=(238, 232, 216, 255), font=load_font(40, bold=True))

    # Bottom right milestones
    bullets = [
        "1980–81   Dedicated NSERL Facility Constructed at Purdue",
        "1985–95   Water Erosion Prediction Project (WEPP) Launched",
        "2003        ASAE Historic Landmark Award — USLE Legacy",
        "2026        Next-Gen Conservation Hydrology & AI Watershed Models",
    ]
    yy = ry0 + 965
    for b in bullets:
        d.text((rx0 + 80, yy), b, fill=(228, 236, 244, 255), font=load_font(42, bold=False))
        yy += 86

    save_2x(img, "nserl_lobby_usle_plaque.png", (2048, 1024))


def make_wepp_screen():
    """2048x1152 (drawn at 4096x2304) WEPP Seminar Room 85-inch presentation display."""
    W, H = 4096, 2304
    img = Image.new("RGBA", (W, H), (242, 245, 249, 255))
    d = ImageDraw.Draw(img)

    # Safe margin 160px all around so bezel never clips
    M = 160
    # Top USDA navy bar inside safe margin
    d.rectangle([M, M, W - M, M + 250], fill=(18, 42, 74, 255))
    d.rectangle([M, M + 250, W - M, M + 266], fill=(42, 118, 72, 255))
    d.text((M + 70, M + 48), "WEPP  •  WATERSHED EROSION & RUNOFF MODELING", fill=(250, 252, 255, 255), font=load_font(86, bold=True))
    d.text((M + 70, M + 162), "USDA-ARS National Soil Erosion Research Laboratory  |  Purdue University Campus", fill=(185, 212, 238, 255), font=load_font(48, bold=False))

    # Left Chart Card: Hillslope Rill Detachment & Sediment Yield
    cx0, cy0, cx1, cy1 = M + 40, M + 320, 2260, H - M - 40
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(255, 255, 255, 255), outline=(196, 206, 218, 255), width=5)
    d.text((cx0 + 60, cy0 + 48), "Simulated Rill Erosion vs. Rainfall Intensity (10 m Tilting Flume)", fill=(22, 42, 68, 255), font=load_font(54, bold=True))

    # Plot axes
    px0, py0, px1, py1 = cx0 + 160, cy0 + 160, cx1 - 80, cy1 - 170
    d.rectangle([px0, py0, px1, py1], fill=(248, 250, 252, 255), outline=(140, 152, 166, 255), width=4)
    for i in range(1, 5):
        gy = py0 + i * (py1 - py0) // 5
        d.line([(px0, gy), (px1, gy)], fill=(218, 224, 232, 255), width=3)
    for i in range(1, 6):
        gx = px0 + i * (px1 - px0) // 6
        d.line([(gx, py0), (gx, py1)], fill=(218, 224, 232, 255), width=3)

    # Two smooth scientific curves: Conventional Tillage (red) vs No-Till Residue (green)
    pts_conv = []
    pts_notill = []
    for k in range(36):
        t = k / 35.0
        x = px0 + int(t * (px1 - px0))
        y1 = py1 - int((0.08 + 0.78 * (t ** 1.45) * (0.94 + 0.06 * math.sin(t * 14))) * (py1 - py0))
        y2 = py1 - int((0.04 + 0.24 * (t ** 1.20) * (0.95 + 0.05 * math.cos(t * 12))) * (py1 - py0))
        pts_conv.append((x, y1))
        pts_notill.append((x, y2))
    d.line(pts_conv, fill=(196, 56, 44, 255), width=12)
    d.line(pts_notill, fill=(38, 134, 78, 255), width=12)
    for k in range(0, 36, 5):
        x, y = pts_conv[k]
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(196, 56, 44, 255))
        x, y = pts_notill[k]
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(38, 134, 78, 255))

    # Legend
    d.rounded_rectangle([px0 + 60, py0 + 48, px0 + 820, py0 + 215], radius=12, fill=(255, 255, 255, 240), outline=(185, 195, 206, 255), width=3)
    d.line([(px0 + 95, py0 + 98), (px0 + 185, py0 + 98)], fill=(196, 56, 44, 255), width=10)
    d.text((px0 + 210, py0 + 74), "Bare Silt Loam (S = 6%)", fill=(32, 38, 46, 255), font=load_font(42, bold=True))
    d.line([(px0 + 95, py0 + 162), (px0 + 185, py0 + 162)], fill=(38, 134, 78, 255), width=10)
    d.text((px0 + 210, py0 + 138), "No-Till Residue Cover (-74%)", fill=(32, 38, 46, 255), font=load_font(42, bold=True))

    d.text((px0 + 460, py1 + 48), "Elapsed Rainfall Duration (min)  [I = 64 mm/hr]", fill=(44, 54, 66, 255), font=load_font(44, bold=True))

    # Right Card: Watershed Map & WEPP Metrics
    rx0, ry0, rx1, ry1 = 2320, M + 320, W - M - 40, H - M - 40
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=24, fill=(255, 255, 255, 255), outline=(196, 206, 218, 255), width=5)
    d.text((rx0 + 60, ry0 + 48), "Sub-Watershed Sediment Budget", fill=(22, 42, 68, 255), font=load_font(54, bold=True))

    # Stylized topographic watershed contour map
    mx0, my0, mx1, my1 = rx0 + 60, ry0 + 145, rx1 - 60, ry0 + 900
    d.rounded_rectangle([mx0, my0, mx1, my1], radius=16, fill=(232, 240, 232, 255), outline=(156, 174, 162, 255), width=4)
    # Contours
    for rad, col in [(330, (198, 218, 188, 255)), (250, (216, 224, 186, 255)), (175, (232, 214, 174, 255)), (105, (226, 186, 152, 255))]:
        cx_m = (mx0 + mx1) // 2 + 60
        cy_m = (my0 + my1) // 2 - 40
        d.ellipse([cx_m - rad * 1.45, cy_m - rad * 0.9, cx_m + rad * 1.45, cy_m + rad * 0.9], fill=col, outline=(128, 140, 118, 255), width=3)
    # Blue stream channel network
    d.line([(mx0 + 140, my1 - 80), (mx0 + 480, my0 + 420), (mx0 + 820, my0 + 280), (mx1 - 120, my0 + 140)], fill=(38, 118, 204, 255), width=14)
    d.line([(mx0 + 480, my0 + 420), (mx0 + 340, my0 + 160)], fill=(54, 138, 218, 255), width=8)
    d.line([(mx0 + 820, my0 + 280), (mx1 - 180, my0 + 520)], fill=(54, 138, 218, 255), width=8)
    d.text((mx0 + 42, my1 - 74), "St. Joseph River Benchmark Watershed (CEAP)", fill=(28, 48, 38, 255), font=load_font(40, bold=True))

    # Metric boxes
    metrics = [
        ("Mean Annual Soil Loss", "3.42 t/ha/yr", (38, 134, 78, 255)),
        ("Peak Runoff Rate", "18.6 mm/hr", (28, 92, 168, 255)),
        ("Critical Shear Stress τc", "2.85 Pa", (184, 110, 32, 255)),
        ("Model Validation R²", "0.94 (n = 148)", (22, 42, 68, 255)),
    ]
    yy = ry0 + 950
    for lbl, val, col in metrics:
        d.rounded_rectangle([rx0 + 60, yy, rx1 - 60, yy + 135], radius=14, fill=(244, 247, 251, 255), outline=(204, 214, 224, 255), width=3)
        d.rectangle([rx0 + 60, yy, rx0 + 84, yy + 135], fill=col)
        d.text((rx0 + 115, yy + 40), lbl, fill=(46, 56, 68, 255), font=load_font(44, bold=False))
        d.text((rx1 - 480, yy + 36), val, fill=col, font=load_font(52, bold=True))
        yy += 155

    save_2x(img, "nserl_wepp_screen.png", (2048, 1152))


def make_posters_atlas():
    """2048x2048 (drawn at 4096x4096) 4 strictly isolated quadrants (zero color bleed!)."""
    W, H = 4096, 4096
    img = Image.new("RGBA", (W, H), (240, 240, 240, 255))
    d = ImageDraw.Draw(img)

    # Helper: each quadrant gets generous 96px margin around its 2048x2048 cell
    # Q1: Top-Left (0..2048, 0..2048) -> Blender UV u=[0.02..0.48], v=[0.52..0.98]
    # Note PIL y=0 is TOP = Blender v=1.0!
    d.rectangle([0, 0, 2048, 2048], fill=(246, 248, 251, 255))
    d.rectangle([100, 100, 1948, 1948], fill=(255, 255, 255, 255), outline=(28, 58, 96, 255), width=12)
    d.rectangle([100, 100, 1948, 360], fill=(20, 48, 84, 255))
    d.text((160, 152), "RAINFALL SIMULATOR & HYDRAULIC FLUME", fill=(252, 252, 252, 255), font=load_font(74, bold=True))
    d.text((160, 258), "USDA-ARS NSERL  •  12 m Drop Tower & 10 m Tilting Flume Facility", fill=(184, 214, 240, 255), font=load_font(44, bold=False))
    # Diagram box inside Q1
    d.rounded_rectangle([180, 430, 1868, 1340], radius=20, fill=(238, 244, 250, 255), outline=(146, 172, 198, 255), width=5)
    # Tower shaft diagram on left
    d.rectangle([280, 500, 620, 1260], fill=(216, 224, 232, 255), outline=(62, 74, 88, 255), width=6)
    d.rectangle([310, 540, 590, 580], fill=(44, 108, 168, 255))
    for i in range(6):
        rx = 340 + i * 44
        for j in range(9):
            ry = 610 + j * 66
            d.ellipse([rx - 6, ry - 10, rx + 6, ry + 10], fill=(54, 146, 218, 255))
    d.text((295, 1272), "12 m Drop Tower", fill=(28, 42, 62, 255), font=load_font(42, bold=True))
    # Tilting flume schematic on right
    d.polygon([(740, 860), (1760, 1080), (1760, 1180), (740, 960)], fill=(128, 86, 54, 255), outline=(44, 52, 62, 255))
    d.line([(740, 845), (1760, 1065)], fill=(54, 146, 218, 255), width=14)
    # A-frame supports
    d.line([(860, 985), (810, 1245)], fill=(44, 48, 54, 255), width=12)
    d.line([(860, 985), (920, 1245)], fill=(44, 48, 54, 255), width=12)
    d.line([(1560, 1138), (1510, 1245)], fill=(44, 48, 54, 255), width=12)
    d.line([(1560, 1138), (1620, 1245)], fill=(44, 48, 54, 255), width=12)
    d.text((920, 620), "Oscillating VeeJet 80100 Nozzles", fill=(28, 58, 96, 255), font=load_font(48, bold=True))
    d.text((920, 690), "Terminal Velocity Drop Energy = 27.4 J/m²/mm", fill=(64, 78, 94, 255), font=load_font(42, bold=False))
    d.text((870, 1272), "10 m Variable-Slope Soil Erosion Flume (0–12%)", fill=(28, 42, 62, 255), font=load_font(40, bold=True))
    # Lower summary text Q1
    notes_q1 = [
        "•  Controlled rainfall intensities from 12 to 150 mm/hr",
        "•  Real-time laser micro-topography & sediment sampling",
        "•  Supports WEPP, RUSLE2, and SWAT conservation validation",
        "•  Recirculating 12,000 L deionized water supply plant",
    ]
    yy = 1420
    for n in notes_q1:
        d.text((180, yy), n, fill=(32, 42, 54, 255), font=load_font(48, bold=False))
        yy += 108

    # Q2: Top-Right (2048..4096, 0..2048) -> Blender UV u=[0.52..0.98], v=[0.52..0.98]
    d.rectangle([2048, 0, 4096, 2048], fill=(246, 248, 246, 255))
    d.rectangle([2148, 100, 3996, 1948], fill=(255, 255, 255, 255), outline=(34, 96, 58, 255), width=12)
    d.rectangle([2148, 100, 3996, 360], fill=(26, 82, 48, 255))
    d.text((2208, 152), "CONSERVATION TILLAGE & WATER QUALITY", fill=(252, 252, 252, 255), font=load_font(72, bold=True))
    d.text((2208, 258), "Midwest Agricultural Watersheds  •  Nutrient & Sediment Reduction", fill=(192, 232, 206, 255), font=load_font(44, bold=False))
    # Bar chart inside Q2
    bx0, by0, bx1, by1 = 2260, 450, 3880, 1340
    d.rectangle([bx0, by0, bx1, by1], fill=(248, 251, 248, 255), outline=(160, 178, 166, 255), width=4)
    bars = [
        ("Moldboard\nPlow", 0.88, (186, 62, 48, 255)),
        ("Chisel\nDisk", 0.56, (212, 134, 42, 255)),
        ("Strip\nTill", 0.31, (56, 132, 188, 255)),
        ("No-Till +\nCover Crop", 0.14, (38, 138, 78, 255)),
    ]
    bw = 240
    for idx, (lbl, frac, col) in enumerate(bars):
        x0 = bx0 + 130 + idx * 365
        h = int(frac * (by1 - by0 - 180))
        d.rectangle([x0, by1 - 120 - h, x0 + bw, by1 - 120], fill=col, outline=(36, 42, 46, 255), width=4)
        d.text((x0 + 48, by1 - 185 - h), f"{int(frac*100)}%", fill=col, font=load_font(54, bold=True))
        d.text((x0 + 16, by1 - 102), lbl.replace("\n", " "), fill=(32, 42, 46, 255), font=load_font(36, bold=True))
    d.text((2280, 1410), "Key Water-Quality Findings (NSERL Chemistry Lab):", fill=(26, 82, 48, 255), font=load_font(54, bold=True))
    notes_q2 = [
        "•  84% reduction in particulate phosphorus export under no-till",
        "•  Buffer strips trap >70% coarse silt & aggregate-bound N",
        "•  Tile-drainage blind inlets cut sediment loading by 78%",
        "•  Long-term UHPLC & ICP-MS watershed monitoring since 1981",
    ]
    yy = 1500
    for n in notes_q2:
        d.text((2260, yy), n, fill=(36, 46, 42, 255), font=load_font(46, bold=False))
        yy += 96

    # Q3: Bottom-Left (0..2048, 2048..4096) -> Blender UV u=[0.02..0.48], v=[0.02..0.48]
    # Two STRICTLY ISOLATED high-contrast safety signs (top half: FLAMMABLE, bottom half: SAFETY SHOWER)
    # Top sub-cell PIL y=2148..2960 -> Blender v = 1 - y/4096 = 0.277..0.475
    d.rectangle([0, 2048, 2048, 3072], fill=(238, 198, 28, 255))
    d.rectangle([100, 2148, 1948, 2972], fill=(242, 202, 26, 255), outline=(22, 22, 22, 255), width=22)
    d.rectangle([140, 2188, 1908, 2498], fill=(198, 34, 28, 255))
    d.text((430, 2248), "FLAMMABLE", fill=(255, 252, 240, 255), font=load_font(174, bold=True))
    d.text((310, 2565), "KEEP FIRE AWAY", fill=(18, 18, 18, 255), font=load_font(148, bold=True))
    d.text((435, 2765), "USDA-ARS LAB SAFETY  •  NFPA 30", fill=(24, 24, 24, 255), font=load_font(66, bold=True))

    # Bottom sub-cell PIL y=3172..3996 -> Blender v = 0.024..0.225
    d.rectangle([0, 3072, 2048, 4096], fill=(248, 250, 248, 255))
    d.rectangle([100, 3172, 1948, 3996], fill=(255, 255, 255, 255), outline=(20, 122, 58, 255), width=22)
    d.rectangle([140, 3212, 1908, 3530], fill=(20, 122, 58, 255))
    d.text((285, 3285), "SAFETY SHOWER", fill=(255, 255, 255, 255), font=load_font(154, bold=True))
    d.text((240, 3585), "& EYEWASH STATION", fill=(18, 92, 46, 255), font=load_font(128, bold=True))
    d.text((420, 3785), "KEEP AREA CLEAR AT ALL TIMES", fill=(28, 36, 32, 255), font=load_font(68, bold=True))

    # Q4: Bottom-Right (2048..4096, 2048..4096) -> Blender UV u=[0.52..0.98], v=[0.02..0.48]
    # NSERL Facility Directory Board
    d.rectangle([2048, 2048, 4096, 4096], fill=(24, 34, 48, 255))
    d.rectangle([2148, 2148, 3996, 3996], fill=(26, 38, 54, 255), outline=(196, 166, 102, 255), width=14)
    d.rectangle([2148, 2148, 3996, 2440], fill=(16, 26, 40, 255))
    d.text((2230, 2205), "NSERL BUILDING DIRECTORY", fill=(244, 246, 248, 255), font=load_font(96, bold=True))
    d.text((2230, 2328), "275 SOUTH RUSSELL STREET  •  FACILITY #1196", fill=(208, 178, 112, 255), font=load_font(52, bold=True))

    rooms = [
        ("101", "East Entrance Lobby & USLE Landmark"),
        ("104", "NSERL Research Library & Archives"),
        ("108", "WEPP Seminar & Conference Room"),
        ("110–117", "USDA-ARS Scientist Offices"),
        ("120", "Staff Break Room & Kitchenette"),
        ("124–125", "ADA Restrooms (Men / Women)"),
        ("130", "Water-Quality Chemistry Laboratory"),
        ("136", "Soil Physics & UHPLC Instrumentation"),
        ("142", "Soil Core Archive & Sample Drying"),
        ("150", "High-Bay Hydraulic Flume & Drop Tower"),
    ]
    yy = 2510
    for code, title in rooms:
        d.text((2235, yy), code, fill=(214, 184, 118, 255), font=load_font(54, bold=True))
        d.text((2540, yy), title, fill=(238, 242, 246, 255), font=load_font(54, bold=False))
        d.line([(2235, yy + 84), (3900, yy + 84)], fill=(54, 72, 94, 255), width=3)
        yy += 134

    save_2x(img, "nserl_posters_atlas.png", (2048, 2048))


def make_whiteboard_notes():
    """2048x1024 (drawn at 4096x2048) crisp porcelain whiteboard with erosion equations."""
    W, H = 4096, 2048
    img = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)

    # Subtle marker-board gloss grid & safe margins
    d.rectangle([120, 120, W - 120, H - 120], outline=(218, 224, 230, 255), width=4)
    d.text((210, 190), "WEPP Rill Detachment & Transport Capacity", fill=(24, 58, 122, 255), font=load_font(84, bold=True))
    d.line([(210, 300), (1980, 300)], fill=(24, 58, 122, 255), width=6)

    d.text((230, 370), "Dr = Kr ( τf - τc ) ( 1 - G / Tc )", fill=(18, 28, 42, 255), font=load_font(96, bold=True))
    d.text((230, 520), "USLE Baseline:   A = R · K · L · S · C · P", fill=(168, 36, 36, 255), font=load_font(78, bold=True))

    d.text((230, 690), "Flume Run #42 (6% Slope, Miami Silt Loam):", fill=(28, 110, 56, 255), font=load_font(66, bold=True))
    d.text((270, 795), "• Rainfall I = 64.0 mm/hr   (VeeJet 80100 @ 41 kPa)", fill=(34, 42, 52, 255), font=load_font(56, bold=False))
    d.text((270, 895), "• Drop Tower Fall Height = 11.2 m   (v_t = 8.9 m/s)", fill=(34, 42, 52, 255), font=load_font(56, bold=False))
    d.text((270, 995), "• Steady-State Runoff Q = 0.48 L/s   (Re = 1,420)", fill=(34, 42, 52, 255), font=load_font(56, bold=False))
    d.text((270, 1095), "• Critical Shear Stress τc = 2.85 Pa", fill=(34, 42, 52, 255), font=load_font(56, bold=False))

    # Right side hand-drawn style rill cross-section sketch
    d.text((2360, 210), "Rill Channel Cross-Section", fill=(28, 110, 56, 255), font=load_font(72, bold=True))
    pts = [(2340, 760), (2660, 760), (2820, 1120), (3240, 1140), (3410, 760), (3760, 760)]
    d.line(pts, fill=(44, 54, 66, 255), width=14)
    # Water surface inside rill
    d.line([(2745, 950), (3325, 950)], fill=(28, 106, 188, 255), width=10)
    d.text((2910, 845), "Flow Depth h", fill=(28, 106, 188, 255), font=load_font(58, bold=True))
    d.text((2850, 1190), "τf = γ · R_h · S", fill=(168, 36, 36, 255), font=load_font(72, bold=True))

    # Bottom action box
    d.rounded_rectangle([230, 1340, 3820, 1840], radius=24, fill=(238, 243, 248, 255), outline=(140, 162, 188, 255), width=6)
    d.text((310, 1410), "SEMESTER FIELD & FLUME SCHEDULE:", fill=(24, 58, 122, 255), font=load_font(64, bold=True))
    d.text((310, 1525), "Mon–Tue:  Drop Tower Nozzle Calibration & Laser Disdrometer Check", fill=(36, 44, 54, 255), font=load_font(56, bold=False))
    d.text((310, 1625), "Wed–Thu:  Tilting Flume Runs #43–46 (Cover Crop Residue Matrix)", fill=(36, 44, 54, 255), font=load_font(56, bold=False))
    d.text((310, 1725), "Fri 10:00:  WEPP Parameter Review — Room 108 Seminar Room", fill=(36, 44, 54, 255), font=load_font(56, bold=False))

    save_2x(img, "nserl_whiteboard_notes.png", (2048, 1024))


if __name__ == "__main__":
    make_lobby_usle_plaque()
    make_wepp_screen()
    make_posters_atlas()
    make_whiteboard_notes()
    print("All NSERL RGBA textures generated successfully.")
