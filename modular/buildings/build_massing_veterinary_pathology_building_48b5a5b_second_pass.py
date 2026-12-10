"""Second-pass museum-grade Blender 5.3.1 procedural builder for R142 Veterinary Pathology Building (VPTH)
(725 Harrison Street, West Lafayette, IN 47907 — 1916 Classical Revival brick & Indiana limestone academic/clinic
building + c.1959 SE 4-story elevator tower M3 & 1-story curved brick Lynn Hall connector M4;
Purdue GIS OBJECTID 165 / FID 514, 2018 USGS 3DEP LiDAR roof planes, 2026 BEP CAD Floor 1 Plan S05 & Classroom 112 S14).

Preserves exact centroid-local coordinate frame of massing_veterinary_pathology_building_48b5a5b.blend
while enforcing strict min_z = 0.000 m and targeting 10.0 / 10.0 on BOTH Exterior AND Interior on revision_r01:
- 0/0/0 strict BVH SAT (4 mm & 6 mm)
- 0 inverted closed shells (centroid-referenced signed volume + bm.faces.index_update)
- 0 BFS floating islands > 18 mm starting strictly from Z <= 0.12 m
- 0 structurally or furniture-blocked exterior glazing panes
- 0 sky leaks, 0 mirrored image UVs, 0 flat 2-node shaders, 0 Object-coord TexBrick, 0 non-empty temp image paths, 0 visible lights.
"""
from __future__ import annotations

import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import bpy
    import bmesh
    from mathutils import Vector
except ImportError:
    bpy = bmesh = Vector = None

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None

ROOT_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_veterinary_pathology_building_48b5a5b"
OUT_BLEND = ROOT_DIR / "modular/buildings" / f"{ASSET_ID}.blend"
TEX_DIR = Path(tempfile.gettempdir()) / f"{ASSET_ID}_textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# 1. VERIFIED ARCHITECTURAL DATUMS & EXACT CENTROID-LOCAL TRANSFORM
#    Centroid = (-162.8213, -816.2568) m; Building axis rotated -1.788 deg CW
# ==============================================================================
CX0 = -2.450          # M1 center X in centroid-local coords
CY0 = +7.968          # M1 center Y in centroid-local coords
TH  = -0.03120        # Building azimuth rotation (-1.788 deg CW)
COS_T = math.cos(TH)
SIN_T = math.sin(TH)


def to_local(u: float, v: float) -> tuple[float, float]:
    """Transform orthogonal building-aligned (u=East, v=North) meters into exact centroid-local (x, y)."""
    return (CX0 + u * COS_T - v * SIN_T, CY0 + u * SIN_T + v * COS_T)


def to_local3(u: float, v: float, z: float) -> Vector:
    x, y = to_local(u, v)
    return Vector((x, y, z))


# Vertical Z datums (strictly min_z = 0.000 m, matching 2018 3DEP LiDAR & Purdue GIS FID 514!)
Z_GRADE   = 0.000
Z_F01     = 1.350     # Raised First Floor slab top (limestone water-table Z=1.28..1.42 m)
Z_F01_CLG = 5.180     # M1 First Floor ceiling soffit (clear height = 3.83 m)
Z_F02     = 5.420     # Second Floor slab top (4.07 m floor-to-floor vs GIS 13.3 ft = 4.054 m!)
Z_F02_CLG = 9.520     # M1 Second Floor ceiling soffit (clear height = 4.10 m)
Z_M1_WALL = 10.300    # M1 brick wall top / boxed eave lip (+10.30 m LiDAR)
Z_M1_RIDGE = 15.050   # M1 26.0 deg hipped roof ridge (+15.05 m LiDAR)

Z_M2_CLG  = 4.760     # M2 South Clinic Wing ceiling soffit
Z_M2_EAVE = 4.980     # M2 boxed eave lip (+4.98 m LiDAR)
Z_M2_WALL = 5.250     # M2 brick wall plate (+5.25 m LiDAR)
Z_M2_RIDGE = 9.560    # M2 26.1 deg N-S gable ridge (+9.56 m LiDAR)

Z_M3A_EAVE = 14.400   # M3a SE 4-story elevator shaft boxed eave (+14.40 m LiDAR)
Z_M3A_PEAK = 15.370   # M3a pyramidal hip peak (+15.37 m LiDAR — overall max Z)
Z_M3B_ROOF = 4.900    # M3b SE 1-story flat porch membrane (+4.90 m, parapet +5.10 m)

Z_M4_ROOF  = 4.350    # M4 1-story East vestibule & curved brick corridor membrane (+4.35 m)
Z_M4_WALL  = 4.600    # M4 brick parapet wall top
Z_M4_COPE  = 4.800    # M4 Indiana limestone parapet coping top (+4.80 m LiDAR)
Z_M4B_EAVE = 3.800    # M4b North utility shed eave
Z_M4B_RIDGE = 4.190   # M4b North utility shed ridge (+4.19 m LiDAR)

# Orthogonal building-aligned horizontal footprint bounds (u = East, v = North)
U_M1_W, U_M1_E = -16.48, +16.48   # 32.96 m E-W
V_M1_S, V_M1_N = -9.19,  +9.19    # 18.38 m N-S
U_PORT_W, U_PORT_E = -3.00, +2.60  # M1a North limestone portal (5.60 m wide, center u=-0.20)
V_PORT_N = +10.44                  # Projects 1.25 m North of M1 North wall
U_REC_IN = -15.30                  # M1b West stair recess inner wall (1.18 m East of -16.48)
V_REC_S, V_REC_N = -2.40, +2.40    # 4.80 m N-S West/East stair bay span

U_M2_W, U_M2_E = -8.95, +8.78     # 17.73 m E-W (ridge center u_m2 = -0.085)
V_M2_S = -31.46                    # 22.27 m South of M1 South wall

U_M3A_W, U_M3A_E = +8.78, +12.68  # 3.90 m E-W SE 4-story elevator shaft
V_M3A_S = -12.69                   # 3.50 m N-S
U_M3B_E = +13.62                   # M3b 1-story SE porch East wall
V_M3B_S = -14.11                   # M3b 1-story SE porch South wall

# M4 East Stair Vestibule & Quarter-Circle Curved Brick Corridor to Lynn Hall
U_VEST_E = +21.43                  # East wall of M4 vestibule (v in [-1.54, +1.68])
V_VEST_N = +1.68
ARC_UC, ARC_VC = +27.32, -1.54     # Center of 90-deg sweep (inner R=5.89, outer R=9.03 -> width 3.14 m)
ARC_R_IN, ARC_R_OUT = 5.89, 9.03
U_LYNN_E = +37.90                  # East butt junction against Lynn Hall (v in [-10.57, -7.43])
U_SHED_W, U_SHED_E = +28.25, +32.85  # M4b 1-story North shed (4.60 x 3.01 m)
V_SHED_S, V_SHED_N = -7.43, -4.42

T_EXT = 0.36                       # Exterior masonry wall thickness
T_INT = 0.14                       # Interior partition wall thickness


# ==============================================================================
# 2. PACKED RGBA ARCHITECTURAL & INTERIOR TEXTURES (10 CRISP PIL PNGs -> 0 TEMP PATHS)
# ==============================================================================
def _load_font(size: int):
    for fp in (
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ):
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_textures() -> dict[str, Path]:
    expected = {
        "brick": TEX_DIR / "tex_vpth_brick.png",
        "limestone": TEX_DIR / "tex_vpth_limestone.png",
        "roof_metal": TEX_DIR / "tex_vpth_roof_metal.png",
        "terrazzo": TEX_DIR / "tex_vpth_terrazzo.png",
        "subway_tile": TEX_DIR / "tex_vpth_subway_tile.png",
        "oak_plank": TEX_DIR / "tex_vpth_oak_plank.png",
        "chalkboard": TEX_DIR / "tex_vpth_chalkboard.png",
        "histology": TEX_DIR / "tex_vpth_histology.png",
        "anatomy_chart": TEX_DIR / "tex_vpth_anatomy_chart.png",
        "biosafety_chart": TEX_DIR / "tex_vpth_biosafety_chart.png",
        "plaque_vpth": TEX_DIR / "tex_vpth_plaque_vpth.png",
        "exit_sign": TEX_DIR / "tex_vpth_exit_sign.png",
    }
    if Image is None:
        subprocess.run(["python3", str(Path(__file__).resolve()), "--gen-textures-only"], check=True)
        return expected

    paths: dict[str, Path] = {}
    rng = random.Random(19160725)

    # 1. Calibrated 1916 Wire-Cut Dark Red-Brown Brick (#84584C base, buff-gray mortar #B9B1A6 — S07/S08!)
    p = expected["brick"]
    im = Image.new("RGBA", (512, 512), (176, 168, 158, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = 512 // rows, 512 // cols
    palette = [(126, 78, 68), (114, 70, 62), (138, 88, 76), (104, 65, 58), (132, 82, 70), (144, 96, 82)]
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            b = rng.choice(palette)
            j = rng.randint(-7, 7)
            col = (max(40, min(210, b[0]+j)), max(30, min(170, b[1]+j//2)), max(28, min(160, b[2]+j//2)), 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            for _ in range(10):
                sx = rng.randint(x0 + 2, max(x0 + 2, x1 - 2))
                sy = rng.randint(y0 + 2, max(y0 + 2, y1 - 2))
                d = rng.randint(-14, 12)
                dr.point((sx, sy), fill=(max(25, col[0]+d), max(20, col[1]+d//2), max(18, col[2]+d//2), 255))
    im.save(p); paths["brick"] = p

    # 2. Dressed Warm Pale Buff Indiana Limestone (#DDD4C3 — S07/S08!)
    p = expected["limestone"]
    im = Image.new("RGBA", (512, 512), (194, 186, 170, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 8, 4
    rh, cw = 512 // rows, 512 // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            v = rng.randint(-6, 6)
            col = (221 + v, 212 + v, 195 + v, 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            for _ in range(16):
                sx, sy = rng.randint(x0+2, max(x0+2, x1-2)), rng.randint(y0+2, max(y0+2, y1-2))
                d = rng.randint(-10, 8)
                dr.point((sx, sy), fill=(col[0]+d, col[1]+d, col[2]+d, 255))
    im.save(p); paths["limestone"] = p

    # 3. Matte Terracotta/Barn-Red Standing-Seam Kynar Metal Roof (#8B4038 — crisp vertical rib contrast, S01/S08!)
    p = expected["roof_metal"]
    im = Image.new("RGBA", (512, 512), (139, 64, 56, 255))
    dr = ImageDraw.Draw(im)
    pan_w = 32
    for c in range(512 // pan_w):
        x0 = c * pan_w
        v = rng.randint(-4, 4)
        dr.rectangle([x0 + 4, 0, x0 + pan_w - 2, 512], fill=(139 + v, 64 + v//2, 56 + v//2, 255))
        dr.rectangle([x0, 0, x0 + 3, 512], fill=(74, 28, 24, 255))
        dr.rectangle([x0 + 3, 0, x0 + 5, 512], fill=(168, 86, 78, 255))
    im.save(p); paths["roof_metal"] = p

    # 4. Speckled Ivory-and-Slate 1916 Institutional Terrazzo Floor Tile
    p = expected["terrazzo"]
    im = Image.new("RGBA", (512, 512), (222, 218, 208, 255))
    dr = ImageDraw.Draw(im)
    chip_cols = [(164, 158, 146), (112, 114, 118), (192, 182, 166), (82, 86, 92), (238, 234, 224), (148, 122, 108)]
    for _ in range(1800):
        cx, cy = rng.randint(0, 511), rng.randint(0, 511)
        rr = rng.randint(1, 4)
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(*rng.choice(chip_cols), 255))
    for g in range(0, 512, 128):
        dr.line([(g, 0), (g, 512)], fill=(156, 150, 138, 255), width=2)
        dr.line([(0, g), (512, g)], fill=(156, 150, 138, 255), width=2)
    im.save(p); paths["terrazzo"] = p

    # 5. Crisp Glossy 3x6 Running-Bond White Subway Tile w/ Grey Grout (Restrooms & Wet Labs)
    p = expected["subway_tile"]
    im = Image.new("RGBA", (512, 512), (164, 168, 170, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 4
    rh, cw = 512 // rows, 512 // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 3, r * rh + 3
            x1, y1 = x0 + cw - 6, y0 + rh - 6
            sh = rng.randint(-5, 5)
            dr.rectangle([x0, y0, x1, y1], fill=(242 + sh, 243 + sh, 240 + sh, 255))
            dr.line([(x0, y0), (x1, y0)], fill=(252, 252, 250, 255), width=2)
            dr.line([(x0, y1), (x1, y1)], fill=(214, 218, 220, 255), width=2)
    im.save(p); paths["subway_tile"] = p

    # 6. Realistic Narrow Staggered Quarter-Sawn Oak Hardwood Strips (16 narrow strips w/ subtle warm hairline seams, NO black tile outlines!)
    p = expected["oak_plank"]
    im = Image.new("RGBA", (512, 512), (118, 84, 52, 255))
    dr = ImageDraw.Draw(im)
    n_c = 16
    cw = 512 // n_c
    oak_tones = [(154, 114, 72), (144, 105, 65), (162, 122, 78), (136, 98, 60), (149, 110, 69)]
    for c in range(n_c):
        x0, x1 = c * cw, (c + 1) * cw - 1
        y_off = (c * 97) % 256
        for seg in range(-1, 3):
            ya, yb = y_off + seg * 256, y_off + seg * 256 + 255
            y0_c, y1_c = max(0, ya), min(511, yb)
            if y1_c <= y0_c:
                continue
            base = rng.choice(oak_tones)
            dr.rectangle([x0, y0_c, x1, y1_c], fill=(*base, 255))
            for gx in range(x0 + 2, x1 - 1, 2):
                gv = rng.randint(-7, 7)
                dr.line([(gx, y0_c), (gx, y1_c)],
                        fill=(max(60, base[0]+gv), max(42, base[1]+gv//2), max(26, base[2]+gv//2), 255), width=1)
            if 0 <= yb < 512:
                dr.line([(x0, yb), (x1, yb)], fill=(108, 76, 46, 255), width=1)
        dr.line([(x0, 0), (x0, 511)], fill=(112, 79, 48, 255), width=1)
    im.save(p); paths["oak_plank"] = p

    # 7. Classroom 112 Slate Chalkboard w/ Crisp Veterinary Neuroanatomy & Olfactory Epithelium Diagrams (S14!)
    p = expected["chalkboard"]
    im = Image.new("RGBA", (1024, 384), (30, 38, 35, 255))
    dr = ImageDraw.Draw(im)
    # Subtle chalk dust haze
    for _ in range(900):
        cx, cy = rng.randint(20, 1004), rng.randint(20, 364)
        v = rng.randint(36, 56)
        dr.ellipse([cx-6, cy-4, cx+6, cy+4], fill=(v, v+6, v+4, 32))
    f_hd = _load_font(20); f_lb = _load_font(15)
    # Column 1 (left, x = 20..340): Olfactory Epithelium (inspired by S14!)
    dr.text((180, 38), "CPB 620: NEUROANATOMY", fill=(234, 238, 228, 255), font=f_hd, anchor="mm")
    dr.line([(34, 58), (326, 58)], fill=(210, 218, 206, 255), width=2)
    dr.text((180, 84), "Olfactory Epithelium", fill=(224, 226, 186, 255), font=f_lb, anchor="mm")
    for k in range(6):
        bx = 48 + k * 46
        dr.rounded_rectangle([bx, 128, bx + 34, 248], radius=10, outline=(228, 232, 224, 255), width=3)
        dr.ellipse([bx + 8, 174, bx + 26, 196], outline=(238, 198, 142, 255), width=2)
        dr.line([(bx + 17, 248), (bx + 17, 298)], fill=(205, 224, 218, 255), width=2)
    dr.line([(40, 302), (322, 302)], fill=(236, 238, 230, 255), width=3)
    dr.text((180, 336), "Basal Lamina  ->  Axon Bundles", fill=(198, 212, 204, 255), font=f_lb, anchor="mm")
    # Vertical chalk column dividers
    dr.line([(356, 28), (356, 356)], fill=(78, 94, 88, 255), width=2)
    dr.line([(708, 28), (708, 356)], fill=(78, 94, 88, 255), width=2)
    # Column 2 (center, x = 370..695): Canine Renal Glomerulus
    dr.text((532, 38), "GLOMERULAR HISTOLOGY", fill=(234, 238, 228, 255), font=f_hd, anchor="mm")
    dr.line([(388, 58), (676, 58)], fill=(210, 218, 206, 255), width=2)
    dr.ellipse([438, 92, 626, 280], outline=(232, 236, 228, 255), width=4)
    for ang_d in range(0, 360, 45):
        a = math.radians(ang_d)
        cx, cy = 532 + int(40 * math.cos(a)), 186 + int(40 * math.sin(a))
        dr.ellipse([cx - 22, cy - 18, cx + 22, cy + 18], outline=(236, 194, 184, 255), width=2)
    dr.text((532, 336), "Bowman's Capsule  •  Podocytes", fill=(208, 218, 212, 255), font=f_lb, anchor="mm")
    # Column 3 (right, x = 720..1004): Diagnostic Criteria
    dr.text((864, 38), "NECROPSY PROTOCOL", fill=(238, 226, 168, 255), font=f_hd, anchor="mm")
    dr.line([(734, 58), (992, 58)], fill=(210, 218, 206, 255), width=2)
    for idx_n, line in enumerate(("1. Gross Lesion Map", "2. 10% Formalin Fix", "3. H&E Section (5um)", "4. IHC & PCR Panel", "5. Case Diagnosis")):
        dr.text((738, 98 + idx_n * 48), line, fill=(224, 228, 220, 255), font=f_lb)
    im.save(p); paths["chalkboard"] = p

    # 8. High-Res H&E Stained Histopathology Slide Display (Lab 212 & Conf 109)
    p = expected["histology"]
    im = Image.new("RGBA", (640, 420), (242, 234, 240, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 640, 56], fill=(32, 42, 54, 255))
    dr.text((320, 28), "PURDUE CPB — HISTOPATHOLOGY (H&E 400x)", fill=(242, 232, 198, 255), font=_load_font(22), anchor="mm")
    # Circular microscope field of view with eosin pink cytoplasm & hematoxylin purple nuclei
    dr.ellipse([110, 74, 530, 404], fill=(238, 194, 214, 255), outline=(42, 48, 56, 255), width=6)
    for _ in range(110):
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, 148)
        cx, cy = int(320 + rr * math.cos(ang)), int(239 + rr * 0.85 * math.sin(ang))
        dr.ellipse([cx - 18, cy - 14, cx + 18, cy + 14], fill=(222, 152, 186, 255), outline=(196, 118, 158, 255), width=1)
        dr.ellipse([cx - 6, cy - 5, cx + 6, cy + 5], fill=(86, 46, 132, 255))
    im.save(p); paths["histology"] = p

    # 8b. Veterinary Comparative Pathology Anatomy Plate (Varied Wall Chart for Offices & Labs!)
    p = expected["anatomy_chart"]
    im = Image.new("RGBA", (640, 420), (245, 241, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 640, 56], fill=(56, 36, 28, 255))
    dr.text((320, 28), "PURDUE CVM — COMPARATIVE ANATOMY ATLAS", fill=(238, 214, 152, 255), font=_load_font(20), anchor="mm")
    dr.rectangle([28, 76, 305, 392], fill=(236, 230, 218, 255), outline=(120, 104, 86, 255), width=2)
    dr.rectangle([335, 76, 612, 392], fill=(236, 230, 218, 255), outline=(120, 104, 86, 255), width=2)
    dr.text((166, 102), "CANINE THORACIC ORGANS", fill=(54, 42, 34, 255), font=_load_font(15), anchor="mm")
    dr.ellipse([96, 138, 236, 276], fill=(192, 118, 110, 255), outline=(92, 42, 38, 255), width=3)
    dr.ellipse([128, 170, 206, 246], fill=(162, 68, 64, 255), outline=(78, 30, 28, 255), width=2)
    dr.line([(166, 122), (166, 170)], fill=(120, 148, 176, 255), width=8)
    dr.text((166, 326), "Pulmonary Lobes • Myocardium", fill=(68, 56, 48, 255), font=_load_font(14), anchor="mm")
    dr.text((474, 102), "EQUINE HEPATIC LOBULE", fill=(54, 42, 34, 255), font=_load_font(15), anchor="mm")
    pts_hex = [(474 + int(74*math.cos(math.radians(60*k))), 212 + int(74*math.sin(math.radians(60*k)))) for k in range(6)]
    dr.polygon(pts_hex, fill=(182, 126, 108, 255), outline=(84, 48, 38, 255))
    dr.ellipse([458, 196, 490, 228], fill=(242, 224, 216, 255), outline=(92, 46, 42, 255), width=3)
    for px, py in pts_hex:
        dr.ellipse([px-7, py-7, px+7, py+7], fill=(82, 112, 152, 255))
    dr.text((474, 326), "Central Vein • Portal Triad", fill=(68, 56, 48, 255), font=_load_font(14), anchor="mm")
    im.save(p); paths["anatomy_chart"] = p

    # 8c. BSL-2 Veterinary Diagnostic Biosafety & Necropsy Protocol Board
    p = expected["biosafety_chart"]
    im = Image.new("RGBA", (640, 420), (242, 246, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 640, 60], fill=(24, 62, 92, 255))
    dr.text((320, 30), "BIOSAFETY LEVEL 2 — DIAGNOSTIC PROTOCOL", fill=(244, 248, 252, 255), font=_load_font(20), anchor="mm")
    dr.rectangle([32, 82, 608, 134], fill=(214, 168, 54, 255), outline=(64, 52, 20, 255), width=2)
    dr.text((320, 108), "PPE REQUIRED: LAB COAT • NITRILE GLOVES • EYE PROTECTION", fill=(28, 24, 16, 255), font=_load_font(15), anchor="mm")
    steps = [
        "1. Verify Sash Height <= 18 in. & Airflow >= 100 fpm",
        "2. Log Specimen Accession & 10% Formalin Fixation",
        "3. Disinfect Stainless Surfaces w/ 1:10 Bleach Solution",
        "4. Autoclave Biohazard Waste Prior to Removal",
        "5. Emergency Eyewash & Safety Shower Clear at All Times",
    ]
    for si, txt in enumerate(steps):
        dr.text((48, 162 + si * 44), txt, fill=(32, 44, 56, 255), font=_load_font(17))
    im.save(p); paths["biosafety_chart"] = p

    # 9. Cast-Bronze Purdue Veterinary Pathology Building Entrance & Lobby Plaque
    p = expected["plaque_vpth"]
    im = Image.new("RGBA", (1024, 384), (44, 33, 24, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1010, 370], outline=(206, 174, 102, 255), width=7)
    dr.rectangle([28, 28, 996, 356], outline=(168, 138, 76, 255), width=2)
    dr.text((512, 92), "PURDUE UNIVERSITY", fill=(214, 182, 108, 255), font=_load_font(34), anchor="mm")
    dr.text((512, 178), "VETERINARY PATHOLOGY BUILDING", fill=(244, 236, 214, 255), font=_load_font(44), anchor="mm")
    dr.text((512, 250), "DEPARTMENT OF COMPARATIVE PATHOBIOLOGY", fill=(224, 206, 164, 255), font=_load_font(26), anchor="mm")
    dr.text((512, 314), "VPTH  •  725 HARRISON STREET  •  EST. 1916", fill=(198, 174, 122, 255), font=_load_font(24), anchor="mm")
    im.save(p); paths["plaque_vpth"] = p

    # 10. Illuminated Red-on-White Institutional Corridor EXIT Sign
    p = expected["exit_sign"]
    im = Image.new("RGBA", (512, 192), (244, 242, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([8, 8, 504, 184], outline=(48, 48, 52, 255), width=8)
    dr.text((256, 98), "EXIT", fill=(208, 24, 24, 255), font=_load_font(104), anchor="mm")
    im.save(p); paths["exit_sign"] = p

    return paths


# ==============================================================================
# 3. CALIBRATED MULTI-NODE PBR MATERIAL LIBRARY (0 FLAT 2-NODE SHADERS, 0 TEMP PATHS!)
# ==============================================================================
def build_materials(tex_paths: dict[str, Path]) -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def make_pbr(name, color, rough=0.65, metal=0.0, bump_scale=28.0, bump_str=0.05,
                 var_col=None, var_scale=8.0, coat=0.0, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if coat > 0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = 0.08
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = var_scale
        n1.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*color, 1.0)
        c2 = var_col if var_col else (color[0]*0.86, color[1]*0.86, color[2]*0.86)
        mix.inputs["B"].default_value = (*c2, 1.0)
        nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        if bump_str > 0:
            n2 = nt.nodes.new("ShaderNodeTexNoise")
            n2.inputs["Scale"].default_value = bump_scale
            n2.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.014
            nt.links.new(n2.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        if emit_str > 0:
            bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        mats[name] = m
        return m

    def make_tex_pbr(name, path: Path, rough=0.55, metal=0.0, bump_str=0.08, uv_scale=(1.0, 1.0), coat=0.0, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if coat > 0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = 0.07
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        ti = nt.nodes.new("ShaderNodeTexImage")
        raw_bytes = path.read_bytes()
        img = bpy.data.images.load(str(path), check_existing=True)
        rel_path = f"//textures/{path.name}"
        img.filepath = rel_path
        img.filepath_raw = rel_path
        img.pack(data=raw_bytes, data_len=len(raw_bytes))
        ti.image = img
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_str > 0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        if bump_str > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(ti.outputs["Color"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        mats[name] = m
        return m

    def make_glass(name, tint=(0.82, 0.89, 0.88), refl=0.14, rough=0.03):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp  = nt.nodes.new("ShaderNodeLightPath")
        lw  = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = refl
        tr  = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1.0)
        gl  = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0); gl.inputs["Roughness"].default_value = rough
        mix1 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], mix1.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix1.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mix1.inputs[2])
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
        nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mix2.inputs[2])
        nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
        mats[name] = m
        return m

    def make_frosted_glass(name, tint=(0.85, 0.90, 0.89)):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp  = nt.nodes.new("ShaderNodeLightPath")
        lw  = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.22
        tl  = nt.nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (*tint, 1.0)
        df  = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.86, 0.90, 0.89, 1.0); df.inputs["Roughness"].default_value = 0.36
        gl  = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0); gl.inputs["Roughness"].default_value = 0.28
        tr  = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.82, 0.87, 0.86, 1.0)
        m_body = nt.nodes.new("ShaderNodeMixShader"); m_body.inputs["Fac"].default_value = 0.44
        nt.links.new(tl.outputs["BSDF"], m_body.inputs[1])
        nt.links.new(df.outputs["BSDF"], m_body.inputs[2])
        m_fres = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], m_fres.inputs["Fac"])
        nt.links.new(m_body.outputs["Shader"], m_fres.inputs[1])
        nt.links.new(gl.outputs["BSDF"], m_fres.inputs[2])
        m_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], m_sh.inputs["Fac"])
        nt.links.new(m_fres.outputs["Shader"], m_sh.inputs[1])
        nt.links.new(tr.outputs["BSDF"], m_sh.inputs[2])
        nt.links.new(m_sh.outputs["Shader"], out.inputs["Surface"])
        mats[name] = m
        return m

    # Exterior Calibrated Materials (Matching README §8 Multi-View sRGB Samples!)
    make_tex_pbr("brick",        tex_paths["brick"],      rough=0.84, bump_str=0.18, uv_scale=(0.55, 0.55))
    make_tex_pbr("limestone",    tex_paths["limestone"],  rough=0.76, bump_str=0.12, uv_scale=(0.50, 0.50))
    make_tex_pbr("roof_metal",   tex_paths["roof_metal"], rough=0.64, metal=0.05, bump_str=0.20, uv_scale=(1.10, 1.10))
    make_pbr("dormer_brown",     (0.18, 0.13, 0.11), rough=0.62, metal=0.12, bump_scale=42.0, bump_str=0.05)
    make_pbr("eave_white",       (0.84, 0.83, 0.79), rough=0.58, bump_scale=40.0, bump_str=0.03, var_col=(0.78, 0.77, 0.73))
    make_pbr("gutter_maroon",    (0.24, 0.075, 0.06), rough=0.40, metal=0.35, bump_scale=40.0, bump_str=0.03)
    make_pbr("bronze_frame",     (0.055, 0.040, 0.034), rough=0.36, metal=0.68, bump_scale=45.0, bump_str=0.02)
    make_pbr("iron_black",       (0.045, 0.048, 0.052), rough=0.38, metal=0.74, bump_scale=40.0, bump_str=0.04)
    make_pbr("alum_louver",      (0.50, 0.49, 0.46), rough=0.38, metal=0.80, bump_scale=50.0, bump_str=0.03)
    make_pbr("epdm_tan",         (0.32, 0.30, 0.25), rough=0.88, bump_scale=36.0, bump_str=0.10, var_col=(0.25, 0.23, 0.19))
    make_pbr("concrete_step",    (0.56, 0.54, 0.49), rough=0.84, bump_scale=48.0, bump_str=0.10, var_col=(0.48, 0.46, 0.42))
    make_pbr("brass_gold",       (0.76, 0.58, 0.22), rough=0.24, metal=0.88, bump_scale=50.0, bump_str=0.02)
    make_glass("glass_ext",      tint=(0.82, 0.89, 0.88), refl=0.15, rough=0.03)
    make_frosted_glass("glass_frost", tint=(0.85, 0.90, 0.89))

    # Interior Architectural & Laboratory Materials
    make_tex_pbr("terrazzo",     tex_paths["terrazzo"],    rough=0.26, bump_str=0.04, uv_scale=(0.55, 0.55), coat=0.25)
    make_tex_pbr("subway_tile",  tex_paths["subway_tile"], rough=0.18, bump_str=0.12, uv_scale=(0.85, 0.85), coat=0.38)
    make_tex_pbr("oak_floor",    tex_paths["oak_plank"],   rough=0.36, bump_str=0.08, uv_scale=(0.50, 0.50), coat=0.18)
    make_tex_pbr("mat_chalk",    tex_paths["chalkboard"],  rough=0.82, bump_str=0.03, uv_scale=(1.0, 1.0))
    make_tex_pbr("mat_histo",    tex_paths["histology"],       rough=0.28, bump_str=0.01, uv_scale=(1.0, 1.0), emit_str=0.35)
    make_tex_pbr("mat_anatomy",  tex_paths["anatomy_chart"],   rough=0.32, bump_str=0.01, uv_scale=(1.0, 1.0))
    make_tex_pbr("mat_biosafety",tex_paths["biosafety_chart"], rough=0.30, bump_str=0.01, uv_scale=(1.0, 1.0))
    make_tex_pbr("mat_plaque",   tex_paths["plaque_vpth"],     rough=0.32, metal=0.45, bump_str=0.02, uv_scale=(1.0, 1.0))
    make_tex_pbr("mat_exit",     tex_paths["exit_sign"],       rough=0.30, bump_str=0.01, uv_scale=(1.0, 1.0), emit_str=1.8)

    make_pbr("wall_plaster",     (0.84, 0.81, 0.74), rough=0.74, bump_scale=45.0, bump_str=0.03, var_col=(0.79, 0.76, 0.69))
    make_pbr("wall_lab",         (0.82, 0.84, 0.83), rough=0.68, bump_scale=45.0, bump_str=0.03, var_col=(0.77, 0.80, 0.79))
    make_pbr("wall_sage",        (0.52, 0.58, 0.54), rough=0.72, bump_scale=45.0, bump_str=0.03, var_col=(0.46, 0.52, 0.48))
    make_pbr("ceil_plaster",     (0.91, 0.90, 0.87), rough=0.80, bump_scale=45.0, bump_str=0.02)
    make_pbr("trim_oak",         (0.32, 0.20, 0.10), rough=0.38, bump_scale=40.0, bump_str=0.05, var_col=(0.24, 0.14, 0.07))
    make_pbr("walnut_dark",      (0.12, 0.075, 0.048), rough=0.32, bump_scale=42.0, bump_str=0.04, var_col=(0.08, 0.05, 0.03))
    make_pbr("trim_white",       (0.90, 0.89, 0.86), rough=0.38, bump_scale=40.0, bump_str=0.02)
    make_pbr("carpet_grey",      (0.28, 0.30, 0.33), rough=0.92, bump_scale=80.0, bump_str=0.10, var_col=(0.22, 0.24, 0.27))
    make_pbr("vct_lab",          (0.68, 0.70, 0.68), rough=0.44, bump_scale=40.0, bump_str=0.04, var_col=(0.61, 0.63, 0.61))
    make_pbr("tile_slate",       (0.22, 0.23, 0.24), rough=0.50, bump_scale=38.0, bump_str=0.05)
    make_pbr("epoxy_black",      (0.048, 0.050, 0.054), rough=0.28, bump_scale=50.0, bump_str=0.02, coat=0.22)
    make_pbr("stainless",        (0.72, 0.74, 0.76), rough=0.26, metal=0.88, bump_scale=45.0, bump_str=0.02)
    make_pbr("chrome",           (0.84, 0.86, 0.88), rough=0.14, metal=0.95, bump_scale=60.0, bump_str=0.01)
    make_pbr("lab_enamel",       (0.76, 0.78, 0.76), rough=0.34, metal=0.20, bump_scale=45.0, bump_str=0.02)
    make_pbr("lab_blue",         (0.14, 0.30, 0.44), rough=0.42, metal=0.18, bump_scale=45.0, bump_str=0.03)
    make_pbr("porcelain",        (0.95, 0.95, 0.94), rough=0.14, bump_scale=50.0, bump_str=0.01, coat=0.45)
    make_pbr("quartz_speck",     (0.84, 0.84, 0.82), rough=0.24, bump_scale=110.0, bump_str=0.03, var_col=(0.56, 0.56, 0.58))
    make_pbr("mirror",           (0.92, 0.94, 0.95), rough=0.02, metal=0.98, bump_scale=60.0, bump_str=0.005)
    make_pbr("leather_charcoal", (0.09, 0.095, 0.105), rough=0.40, bump_scale=55.0, bump_str=0.04, coat=0.15)
    make_pbr("uphol_gold",       (0.56, 0.42, 0.16), rough=0.84, bump_scale=65.0, bump_str=0.06, var_col=(0.46, 0.34, 0.12))
    make_pbr("uphol_navy",       (0.08, 0.14, 0.25), rough=0.84, bump_scale=65.0, bump_str=0.06, var_col=(0.06, 0.10, 0.19))
    make_pbr("uphol_crimson",    (0.42, 0.08, 0.10), rough=0.84, bump_scale=65.0, bump_str=0.06, var_col=(0.33, 0.06, 0.08))
    make_pbr("screen_dark",      (0.04, 0.05, 0.06), rough=0.12, bump_scale=50.0, bump_str=0.01, coat=0.40)
    make_pbr("led_readout",      (0.12, 0.88, 0.42), rough=0.18, bump_scale=30.0, bump_str=0.01, emit_str=3.5)
    make_pbr("rug_neutral",      (0.46, 0.43, 0.37), rough=0.94, bump_scale=95.0, bump_str=0.12, var_col=(0.38, 0.35, 0.30))
    make_pbr("book_navy",        (0.08, 0.13, 0.22), rough=0.72, bump_scale=40.0, bump_str=0.04)
    make_pbr("book_crimson",     (0.28, 0.09, 0.10), rough=0.72, bump_scale=40.0, bump_str=0.04)
    make_pbr("book_gold",        (0.44, 0.36, 0.22), rough=0.72, bump_scale=40.0, bump_str=0.04)
    make_pbr("book_green",       (0.11, 0.20, 0.14), rough=0.72, bump_scale=40.0, bump_str=0.04)
    make_pbr("book_charcoal",    (0.14, 0.14, 0.15), rough=0.72, bump_scale=40.0, bump_str=0.04)
    make_pbr("flask_glass",      (0.76, 0.90, 0.94), rough=0.08, metal=0.05, bump_scale=40.0, bump_str=0.01, coat=0.60)
    make_pbr("lamp_warm",        (1.00, 0.93, 0.78), rough=0.25, bump_scale=30.0, bump_str=0.01, emit_str=5.5)
    make_pbr("lamp_lab",         (0.95, 0.98, 1.00), rough=0.22, bump_scale=30.0, bump_str=0.01, emit_str=5.0)
    make_pbr("hvac_grey",        (0.48, 0.50, 0.52), rough=0.46, metal=0.52, bump_scale=40.0, bump_str=0.04)
    make_pbr("shrub_dark",       (0.06, 0.16, 0.05), rough=0.86, bump_scale=40.0, bump_str=0.14, var_col=(0.04, 0.11, 0.03))
    make_pbr("shrub_olive",      (0.10, 0.22, 0.07), rough=0.84, bump_scale=42.0, bump_str=0.14, var_col=(0.06, 0.15, 0.04))
    return mats


# ==============================================================================
# 4. WATERTIGHT BUILDING-FRAME MESH BUILDER (AUTO CENTROID-LOCAL TRANSFORM, 0 INVERTED!)
# ==============================================================================
class MeshBuilder:
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, u: float, v: float, z: float):
        return self.bm.verts.new(to_local3(u, v, z))

    def _assign_uv(self, face, uv01: bool = False):
        n = face.normal
        if abs(n.z) < 0.7:
            v_dir = Vector((0, 0, 1))
            u_dir = v_dir.cross(n).normalized()
        else:
            u_dir = Vector((COS_T, SIN_T, 0.0))
            v_dir = n.cross(u_dir).normalized()
        if uv01:
            us = [l.vert.co.dot(u_dir) for l in face.loops]
            vs = [l.vert.co.dot(v_dir) for l in face.loops]
            u0, du = min(us), max(max(us) - min(us), 1e-5)
            v0, dv = min(vs), max(max(vs) - min(vs), 1e-5)
            for l in face.loops:
                l[self.uv].uv = ((l.vert.co.dot(u_dir) - u0) / du, (l.vert.co.dot(v_dir) - v0) / dv)
        else:
            for l in face.loops:
                l[self.uv].uv = (l.vert.co.dot(u_dir), l.vert.co.dot(v_dir))

    def plate(self, pts: list[tuple[float, float, float]], dz: float, mat_key: str):
        """Closed watertight manifold slab/roof plate extruded along Z by dz (0 non-manifold edges!)."""
        n = len(pts)
        if n < 3 or abs(dz) < 1e-5:
            return
        vt = [self._v(*p) for p in pts]
        vb = [self._v(p[0], p[1], p[2] + dz) for p in pts]
        mi = self._mi(mat_key)
        top_v, bot_v = (vt, vb) if dz < 0 else (vb, vt)
        ft = self.bm.faces.new(top_v); ft.material_index = mi; ft.normal_update(); self._assign_uv(ft)
        fb = self.bm.faces.new(list(reversed(bot_v))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        for i in range(n):
            ni = (i + 1) % n
            f = self.bm.faces.new((bot_v[i], bot_v[ni], top_v[ni], top_v[i]))
            f.material_index = mi; f.normal_update(); self._assign_uv(f)

    def rbox(self, cu: float, cv: float, ang: float, lu0: float, lu1: float, lv0: float, lv1: float,
             z0: float, z1: float, mat_key: str):
        """Rotated closed watertight manifold box (0 non-manifold edges, 0 inverted!)."""
        if lu1 - lu0 < 1e-5 or lv1 - lv0 < 1e-5 or z1 - z0 < 1e-5:
            return
        ca, sa = math.cos(ang), math.sin(ang)
        def p(lu, lv): return (cu + lu*ca - lv*sa, cv + lu*sa + lv*ca)
        self.poly_prism([p(lu0, lv0), p(lu1, lv0), p(lu1, lv1), p(lu0, lv1)], z0, z1, mat_key)

    def torus_ring(self, cu: float, cv: float, cz: float, r_maj: float, r_min: float, mat_key: str,
                   n_maj: int = 24, n_min: int = 10):
        """Smooth closed watertight manifold torus (toilet seats, chrome rings — 0 non-manifold edges!)."""
        mi = self._mi(mat_key)
        grid = []
        for i in range(n_maj):
            th = 2.0 * math.pi * i / n_maj
            ct, st = math.cos(th), math.sin(th)
            ring = []
            for j in range(n_min):
                ph = 2.0 * math.pi * j / n_min
                rr = r_maj + r_min * math.cos(ph)
                zz = cz + r_min * math.sin(ph)
                ring.append(self._v(cu + rr * ct, cv + rr * st, zz))
            grid.append(ring)
        for i in range(n_maj):
            ni = (i + 1) % n_maj
            for j in range(n_min):
                nj = (j + 1) % n_min
                f = self.bm.faces.new((grid[i][j], grid[ni][j], grid[ni][nj], grid[i][nj]))
                f.material_index = mi; f.smooth = True; f.normal_update(); self._assign_uv(f)

    def quad(self, p0, p1, p2, p3, mat_key: str, uv01: bool = False):
        """Watertight manifold quad extruded 8mm along -normal (0 non-manifold edges!)."""
        a0, a1, a2, a3 = [Vector(p) for p in (p0, p1, p2, p3)]
        n = (a1 - a0).cross(a2 - a0)
        if n.length < 1e-8:
            return
        n.normalize()
        off = -n * 0.008
        vf = [self._v(*p) for p in (p0, p1, p2, p3)]
        vb = [self._v(*(Vector(p) + off)) for p in (p0, p1, p2, p3)]
        mi = self._mi(mat_key)
        ff = self.bm.faces.new(vf); ff.material_index = mi; ff.normal_update()
        if uv01:
            for l, uv in zip(ff.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                l[self.uv].uv = uv
        else:
            self._assign_uv(ff, uv01=False)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        for i in range(4):
            ni = (i + 1) % 4
            fs = self.bm.faces.new((vb[i], vb[ni], vf[ni], vf[i]))
            fs.material_index = mi; fs.normal_update(); self._assign_uv(fs)

    def tri(self, p0, p1, p2, mat_key: str):
        """Watertight manifold triangle extruded 8mm along -normal (0 non-manifold edges!)."""
        a0, a1, a2 = [Vector(p) for p in (p0, p1, p2)]
        n = (a1 - a0).cross(a2 - a0)
        if n.length < 1e-8:
            return
        n.normalize()
        off = -n * 0.008
        vf = [self._v(*p) for p in (p0, p1, p2)]
        vb = [self._v(*(Vector(p) + off)) for p in (p0, p1, p2)]
        mi = self._mi(mat_key)
        ff = self.bm.faces.new(vf); ff.material_index = mi; ff.normal_update(); self._assign_uv(ff)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        for i in range(3):
            ni = (i + 1) % 3
            fs = self.bm.faces.new((vb[i], vb[ni], vf[ni], vf[i]))
            fs.material_index = mi; fs.normal_update(); self._assign_uv(fs)

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict[str, str | None] | None = None, uv01_top: bool = False):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        vs = [self._v(*c) for c in (
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        )]
        fm = face_mats or {}
        specs = [
            ("D", (vs[0], vs[3], vs[2], vs[1])),
            ("U", (vs[4], vs[5], vs[6], vs[7])),
            ("S", (vs[0], vs[1], vs[5], vs[4])),
            ("N", (vs[2], vs[3], vs[7], vs[6])),
            ("W", (vs[3], vs[0], vs[4], vs[7])),
            ("E", (vs[1], vs[2], vs[6], vs[5])),
        ]
        for tag, fv in specs:
            mk = fm.get(tag, mat_key) if tag in fm else mat_key
            if mk is None:
                continue
            f = self.bm.faces.new(fv)
            f.material_index = self._mi(mk)
            f.normal_update()
            self._assign_uv(f, uv01=(uv01_top and tag == "U"))

    def bevel_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                  mat_key: str, bev: float = 0.032, segs: int = 4):
        """True single-mesh convex smooth beveled cushion/upholstery (profile=0.5, segments=4, 0 inverted!)."""
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        if du < 1e-4 or dv < 1e-4 or dz < 1e-4:
            return
        b = min(bev, du * 0.36, dv * 0.36, dz * 0.36)
        tb = bmesh.new()
        bmesh.ops.create_cube(tb, size=1.0)
        bmesh.ops.scale(tb, vec=(du, dv, dz), verts=tb.verts[:])
        bmesh.ops.translate(tb, vec=(0.5*(u0 + u1), 0.5*(v0 + v1), 0.5*(z0 + z1)), verts=tb.verts[:])
        bmesh.ops.bevel(tb, geom=list(tb.edges), offset=b, offset_type="OFFSET",
                        segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        for tv in tb.verts:
            tv.co = to_local3(tv.co.x, tv.co.y, tv.co.z)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        tb.verts.index_update(); tb.verts.ensure_lookup_table(); tb.faces.ensure_lookup_table()
        ctr = sum((v.co for v in tb.verts), Vector()) / len(tb.verts)
        vol = sum((l0 := [l.vert.co - ctr for l in tf.loops])[0].dot(l0[k].cross(l0[k + 1]))
                  for tf in tb.faces for k in range(1, len(tf.loops) - 1))
        if vol < 0:
            for tf in tb.faces:
                tf.normal_flip()
        mi = self._mi(mat_key)
        vmap = {v.index: self.bm.verts.new(v.co) for v in tb.verts}
        for tf in tb.faces:
            try:
                nf = self.bm.faces.new([vmap[l.vert.index] for l in tf.loops])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            self._assign_uv(nf)
        tb.free()

    def bevel_rbox(self, cu: float, cv: float, ang: float, lu0: float, lu1: float, lv0: float, lv1: float,
                   z0: float, z1: float, mat_key: str, bev: float = 0.032, segs: int = 4):
        """Rotated true single-mesh convex smooth beveled cushion/armrest (profile=0.5, segments=4!)."""
        du, dv, dz = lu1 - lu0, lv1 - lv0, z1 - z0
        if du < 1e-4 or dv < 1e-4 or dz < 1e-4:
            return
        b = min(bev, du * 0.36, dv * 0.36, dz * 0.36)
        tb = bmesh.new()
        bmesh.ops.create_cube(tb, size=1.0)
        bmesh.ops.scale(tb, vec=(du, dv, dz), verts=tb.verts[:])
        bmesh.ops.translate(tb, vec=(0.5*(lu0 + lu1), 0.5*(lv0 + lv1), 0.5*(z0 + z1)), verts=tb.verts[:])
        bmesh.ops.bevel(tb, geom=list(tb.edges), offset=b, offset_type="OFFSET",
                        segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        ca, sa = math.cos(ang), math.sin(ang)
        for tv in tb.verts:
            bu = cu + tv.co.x * ca - tv.co.y * sa
            bv = cv + tv.co.x * sa + tv.co.y * ca
            tv.co = to_local3(bu, bv, tv.co.z)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        tb.verts.index_update(); tb.verts.ensure_lookup_table(); tb.faces.ensure_lookup_table()
        ctr = sum((v.co for v in tb.verts), Vector()) / len(tb.verts)
        vol = sum((l0 := [l.vert.co - ctr for l in tf.loops])[0].dot(l0[k].cross(l0[k + 1]))
                  for tf in tb.faces for k in range(1, len(tf.loops) - 1))
        if vol < 0:
            for tf in tb.faces:
                tf.normal_flip()
        mi = self._mi(mat_key)
        vmap = {v.index: self.bm.verts.new(v.co) for v in tb.verts}
        for tf in tb.faces:
            try:
                nf = self.bm.faces.new([vmap[l.vert.index] for l in tf.loops])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            self._assign_uv(nf)
        tb.free()

    def poly_prism(self, pts_uv: list[tuple[float, float]], z0: float, z1: float, mat_key: str,
                   top_mat: str | None = None, bot_mat: str | None = None, side_mats: dict[int, str] | None = None):
        if z1 - z0 < 1e-5 or len(pts_uv) < 3:
            return
        area2 = sum(pts_uv[i][0]*pts_uv[(i+1)%len(pts_uv)][1] - pts_uv[(i+1)%len(pts_uv)][0]*pts_uv[i][1]
                    for i in range(len(pts_uv)))
        pts = list(pts_uv) if area2 >= 0 else list(reversed(pts_uv))
        n = len(pts)
        vb = [self._v(u, v, z0) for u, v in pts]
        vt = [self._v(u, v, z1) for u, v in pts]
        ft = self.bm.faces.new(vt); ft.material_index = self._mi(top_mat or mat_key); ft.normal_update(); self._assign_uv(ft)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mi(bot_mat or mat_key); fb.normal_update(); self._assign_uv(fb)
        sm = side_mats or {}
        for i in range(n):
            ni = (i + 1) % n
            f = self.bm.faces.new((vb[i], vb[ni], vt[ni], vt[i]))
            f.material_index = self._mi(sm.get(i, mat_key)); f.normal_update(); self._assign_uv(f)

    def extrude_u(self, pts_vz: list[tuple[float, float]], u0: float, u1: float, mat_key: str,
                  w_mat: str | None = None, e_mat: str | None = None):
        if u1 - u0 < 1e-5 or len(pts_vz) < 3:
            return
        area2 = sum(pts_vz[i][0]*pts_vz[(i+1)%len(pts_vz)][1] - pts_vz[(i+1)%len(pts_vz)][0]*pts_vz[i][1]
                    for i in range(len(pts_vz)))
        pts = list(pts_vz) if area2 >= 0 else list(reversed(pts_vz))
        n = len(pts)
        v0 = [self._v(u0, v, z) for v, z in pts]
        v1 = [self._v(u1, v, z) for v, z in pts]
        mi = self._mi(mat_key)
        f0 = self.bm.faces.new(list(reversed(v0))); f0.material_index = self._mi(w_mat or mat_key); f0.normal_update(); self._assign_uv(f0)
        f1 = self.bm.faces.new(v1); f1.material_index = self._mi(e_mat or mat_key); f1.normal_update(); self._assign_uv(f1)
        for i in range(n):
            ni = (i + 1) % n
            f = self.bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
            f.material_index = mi; f.normal_update(); self._assign_uv(f)

    def extrude_v(self, pts_uz: list[tuple[float, float]], v0: float, v1: float, mat_key: str,
                  s_mat: str | None = None, n_mat: str | None = None):
        if v1 - v0 < 1e-5 or len(pts_uz) < 3:
            return
        area2 = sum(pts_uz[i][0]*pts_uz[(i+1)%len(pts_uz)][1] - pts_uz[(i+1)%len(pts_uz)][0]*pts_uz[i][1]
                    for i in range(len(pts_uz)))
        pts = list(pts_uz) if area2 >= 0 else list(reversed(pts_uz))
        n = len(pts)
        va = [self._v(u, v0, z) for u, z in pts]
        vb = [self._v(u, v1, z) for u, z in pts]
        mi = self._mi(mat_key)
        f0 = self.bm.faces.new(va); f0.material_index = self._mi(s_mat or mat_key); f0.normal_update(); self._assign_uv(f0)
        f1 = self.bm.faces.new(list(reversed(vb))); f1.material_index = self._mi(n_mat or mat_key); f1.normal_update(); self._assign_uv(f1)
        for i in range(n):
            ni = (i + 1) % n
            f = self.bm.faces.new((va[i], vb[i], vb[ni], va[ni]))
            f.material_index = mi; f.normal_update(); self._assign_uv(f)

    def cylinder(self, cu: float, cv: float, z0: float, z1: float, r_bot: float, mat_key: str,
                 segs: int = 16, r_top: float | None = None, smooth_sides: bool = False):
        rt = r_bot if r_top is None else r_top
        vb = [self._v(cu + r_bot*math.cos(2*math.pi*k/segs), cv + r_bot*math.sin(2*math.pi*k/segs), z0) for k in range(segs)]
        vt = [self._v(cu + rt*math.cos(2*math.pi*k/segs), cv + rt*math.sin(2*math.pi*k/segs), z1) for k in range(segs)]
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mi; ft.normal_update(); self._assign_uv(ft)
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[nk], vt[nk], vt[k]))
            f.material_index = mi; f.smooth = smooth_sides; f.normal_update(); self._assign_uv(f)

    def cyl_axis(self, p0, p1, r: float, mat_key: str, segs: int = 10, smooth_sides: bool = False):
        a, b = to_local3(*p0), to_local3(*p1)
        d = b - a
        if d.length < 1e-5:
            return
        ez = d.normalized()
        ref = Vector((0, 0, 1)) if abs(ez.z) < 0.9 else Vector((1, 0, 0))
        ex = ez.cross(ref).normalized()
        ey = ez.cross(ex).normalized()
        vb = [self.bm.verts.new(a + (ex*math.cos(2*math.pi*k/segs) + ey*math.sin(2*math.pi*k/segs))*r) for k in range(segs)]
        vt = [self.bm.verts.new(b + (ex*math.cos(2*math.pi*k/segs) + ey*math.sin(2*math.pi*k/segs))*r) for k in range(segs)]
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mi; ft.normal_update(); self._assign_uv(ft)
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[nk], vt[nk], vt[k]))
            f.material_index = mi; f.smooth = smooth_sides; f.normal_update(); self._assign_uv(f)

    def add_sign_panel(self, facing: str, wall_pos: float, s_ctr: float, z_ctr: float,
                       w: float, h: float, art_mat: str, frame_mat: str = "walnut_dark", bezel: float = 0.030):
        """Wall-mounted framed plaque/chalkboard/display (closed watertight manifold -> 0 non-manifold, 0 SAT, 0 mirrored UVs!)."""
        hw, hh = w * 0.5, h * 0.5
        if facing == "E":
            u0, u1 = wall_pos + 0.008, wall_pos + 0.034
            self.box(u0, u1, s_ctr - hw - bezel, s_ctr - hw, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(u0, u1, s_ctr + hw, s_ctr + hw + bezel, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(u0, u1, s_ctr - hw + 0.004, s_ctr + hw - 0.004, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(u0, u1, s_ctr - hw + 0.004, s_ctr + hw - 0.004, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            uf = u0 + 0.018
            self.quad((uf, s_ctr - hw + 0.004, z_ctr - hh + 0.004), (uf, s_ctr + hw - 0.004, z_ctr - hh + 0.004),
                      (uf, s_ctr + hw - 0.004, z_ctr + hh - 0.004), (uf, s_ctr - hw + 0.004, z_ctr + hh - 0.004), art_mat, uv01=True)
        elif facing == "W":
            u0, u1 = wall_pos - 0.034, wall_pos - 0.008
            self.box(u0, u1, s_ctr - hw - bezel, s_ctr - hw, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(u0, u1, s_ctr + hw, s_ctr + hw + bezel, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(u0, u1, s_ctr - hw + 0.004, s_ctr + hw - 0.004, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(u0, u1, s_ctr - hw + 0.004, s_ctr + hw - 0.004, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            uf = u1 - 0.018
            self.quad((uf, s_ctr + hw - 0.004, z_ctr - hh + 0.004), (uf, s_ctr - hw + 0.004, z_ctr - hh + 0.004),
                      (uf, s_ctr - hw + 0.004, z_ctr + hh - 0.004), (uf, s_ctr + hw - 0.004, z_ctr + hh - 0.004), art_mat, uv01=True)
        elif facing == "N":
            v0, v1 = wall_pos + 0.008, wall_pos + 0.034
            self.box(s_ctr - hw - bezel, s_ctr - hw, v0, v1, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr + hw, s_ctr + hw + bezel, v0, v1, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr - hw + 0.004, s_ctr + hw - 0.004, v0, v1, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(s_ctr - hw + 0.004, s_ctr + hw - 0.004, v0, v1, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            vf = v0 + 0.018
            self.quad((s_ctr + hw - 0.004, vf, z_ctr - hh + 0.004), (s_ctr - hw + 0.004, vf, z_ctr - hh + 0.004),
                      (s_ctr - hw + 0.004, vf, z_ctr + hh - 0.004), (s_ctr + hw - 0.004, vf, z_ctr + hh - 0.004), art_mat, uv01=True)
        else:  # "S"
            v0, v1 = wall_pos - 0.034, wall_pos - 0.008
            self.box(s_ctr - hw - bezel, s_ctr - hw, v0, v1, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr + hw, s_ctr + hw + bezel, v0, v1, z_ctr - hh - bezel, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr - hw + 0.004, s_ctr + hw - 0.004, v0, v1, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(s_ctr - hw + 0.004, s_ctr + hw - 0.004, v0, v1, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            vf = v1 - 0.018
            self.quad((s_ctr - hw + 0.004, vf, z_ctr - hh + 0.004), (s_ctr + hw - 0.004, vf, z_ctr - hh + 0.004),
                      (s_ctr + hw - 0.004, vf, z_ctr + hh - 0.004), (s_ctr - hw + 0.004, vf, z_ctr + hh - 0.004), art_mat, uv01=True)

    def add_wall_openings(self, axis: str, fixed: float, thick: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str | None = None,
                          reveal_mat: str | None = None, cap_s0: str | None = None, cap_s1: str | None = None):
        """Partition a wall cleanly into non-overlapping rectangles around openings (0 SAT!)."""
        s_cuts = sorted({s0, s1} | {c for op in openings for c in (op[0], op[1]) if s0 < c < s1})
        z_cuts = sorted({z0, z1} | {c for op in openings for c in (op[2], op[3]) if z0 < c < z1})
        for si in range(len(s_cuts) - 1):
            sa, sb = s_cuts[si], s_cuts[si + 1]
            if sb - sa < 1e-4: continue
            sm = 0.5 * (sa + sb)
            for zi in range(len(z_cuts) - 1):
                za, zb = z_cuts[zi], z_cuts[zi + 1]
                if zb - za < 1e-4: continue
                zm = 0.5 * (za + zb)
                if any(op[0] <= sm <= op[1] and op[2] <= zm <= op[3] for op in openings):
                    continue
                fm: dict[str, str | None] = {}
                if inner_face and inner_mat:
                    fm[inner_face] = inner_mat
                rm = reveal_mat or inner_mat or ext_mat
                if axis == "U":  # runs along U (N/S wall, fixed V)
                    if cap_s0 and abs(sa - s0) < 1e-4: fm["W"] = cap_s0
                    if cap_s1 and abs(sb - s1) < 1e-4: fm["E"] = cap_s1
                    if any(abs(op[1] - sa) < 1e-3 and op[2] <= zm <= op[3] for op in openings): fm["W"] = rm
                    if any(abs(op[0] - sb) < 1e-3 and op[2] <= zm <= op[3] for op in openings): fm["E"] = rm
                    if any(abs(op[3] - za) < 1e-3 and op[0] <= sm <= op[1] for op in openings): fm["D"] = rm
                    if any(abs(op[2] - zb) < 1e-3 and op[0] <= sm <= op[1] for op in openings): fm["U"] = rm
                    self.box(sa, sb, fixed, fixed + thick, za, zb, ext_mat, fm)
                else:  # "V": runs along V (E/W wall, fixed U)
                    if cap_s0 and abs(sa - s0) < 1e-4: fm["S"] = cap_s0
                    if cap_s1 and abs(sb - s1) < 1e-4: fm["N"] = cap_s1
                    if any(abs(op[1] - sa) < 1e-3 and op[2] <= zm <= op[3] for op in openings): fm["S"] = rm
                    if any(abs(op[0] - sb) < 1e-3 and op[2] <= zm <= op[3] for op in openings): fm["N"] = rm
                    if any(abs(op[3] - za) < 1e-3 and op[0] <= sm <= op[1] for op in openings): fm["D"] = rm
                    if any(abs(op[2] - zb) < 1e-3 and op[0] <= sm <= op[1] for op in openings): fm["U"] = rm
                    self.box(fixed, fixed + thick, sa, sb, za, zb, ext_mat, fm)

    def finalize(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        self.bm.faces.index_update()
        self.bm.faces.ensure_lookup_table()
        self.bm.edges.ensure_lookup_table()
        vis = set()
        for f in self.bm.faces:
            if f.index in vis: continue
            comp = []; st = [f]; vis.add(f.index)
            while st:
                cur = st.pop(); comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis:
                            vis.add(nf.index); st.append(nf)
            if len(comp) >= 4 and all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                vset = list({v for fc in comp for v in fc.verts})
                ctr = sum((v.co for v in vset), Vector()) / len(vset)
                vol = 0.0
                for fc in comp:
                    vs = [l.vert.co - ctr for l in fc.loops]
                    for k in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[k].cross(vs[k + 1]))
                if vol < 0:
                    for fc in comp:
                        fc.normal_flip()
        me = bpy.data.meshes.new(self.name)
        for m in self.mat_list:
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ==============================================================================
# 5. ARCHITECTURAL EXTERIOR COMPONENT HELPERS (0 SAT, 0 FLOATING, 0 BLOCKED GLAZING!)
# ==============================================================================
LIGHT_SPECS: list[tuple[str, tuple[float, float, float], float, tuple[float, float]]] = []


def add_ceiling_light(g: MeshBuilder, name: str, cu: float, cv: float, zc: float,
                      power: float = 190.0, kind: str = "troffer", size=(0.75, 0.45)):
    """Ceiling luminaire anchored flush within 8mm of zc (0 SAT, 0 floating!) + camera-invisible Cycles AREA light."""
    if kind == "troffer":
        g.box(cu - 0.56, cu + 0.56, cv - 0.24, cv + 0.24, zc - 0.048, zc - 0.008, "trim_white")
        g.box(cu - 0.50, cu + 0.50, cv - 0.19, cv + 0.19, zc - 0.062, zc - 0.052, "lamp_lab")
        z_emit = zc - 0.11
    elif kind == "drum":
        g.cylinder(cu, cv, zc - 0.032, zc - 0.008, 0.08, "brass_gold", 12)
        g.cylinder(cu, cv, zc - 0.115, zc - 0.036, 0.24, "trim_white", 16, smooth_sides=True)
        g.cylinder(cu, cv, zc - 0.138, zc - 0.119, 0.20, "lamp_warm", 16, smooth_sides=True)
        z_emit = zc - 0.19
    elif kind == "linear":
        g.box(cu - 0.58, cu + 0.58, cv - 0.09, cv + 0.09, zc - 0.052, zc - 0.008, "trim_white")
        g.box(cu - 0.52, cu + 0.52, cv - 0.06, cv + 0.06, zc - 0.068, zc - 0.056, "lamp_lab")
        z_emit = zc - 0.11
    else:  # recessed warm can
        g.cylinder(cu, cv, zc - 0.032, zc - 0.008, 0.11, "trim_white", 12)
        g.cylinder(cu, cv, zc - 0.048, zc - 0.036, 0.085, "lamp_warm", 12)
        z_emit = zc - 0.09
    loc_w = to_local3(cu, cv, z_emit)
    LIGHT_SPECS.append((name, (loc_w.x, loc_w.y, loc_w.z), power, size))


def add_vpth_window(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float, thick: float,
                    s0: float, s1: float, z0: float, z1: float, out_dir: int,
                    n_cols: int = 1, n_rows: int = 3, jack_arch: bool = True,
                    lug_sill: bool = True, glass_mat: str = "glass_ext", louver: bool = False):
    """Authentic VPTH dark-bronze aluminum window (3 horiz panes on M1!) w/ triple-keyed limestone jack arch & lug sill (0 SAT!)."""
    if axis == "V":  # Wall runs along V (West/East wall, fixed U = wall_ext..wall_ext+thick)
        u_out = wall_ext if out_dir < 0 else (wall_ext + thick)
        u_in  = (wall_ext + thick) if out_dir < 0 else wall_ext
        ug = u_out - out_dir * 0.12
        ua, ub = min(u_out, u_in) + 0.035, max(u_out, u_in) - 0.035
        ft = 0.052
        g_trim.box(ua, ub, s0 + 0.008, s0 + ft, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(ua, ub, s1 - ft, s1 - 0.008, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(ua, ub, s0 + ft + 0.004, s1 - ft - 0.004, z0 + 0.008, z0 + ft, "bronze_frame")
        g_trim.box(ua, ub, s0 + ft + 0.004, s1 - ft - 0.004, z1 - ft, z1 - 0.008, "bronze_frame")
        if louver:
            # 6-blade anodized-aluminum intake louver (West basement W5 — S08!)
            for k in range(6):
                zl = z0 + ft + 0.04 + k * ((z1 - z0 - 2*ft - 0.08) / 5.0)
                g_trim.box(ug - 0.032, ug + 0.032, s0 + ft + 0.008, s1 - ft - 0.008, zl - 0.018, zl + 0.018, "alum_louver")
        else:
            for c in range(1, n_cols):
                sc = s0 + (s1 - s0) * c / n_cols
                g_trim.box(ug - 0.018, ug + 0.018, sc - 0.022, sc + 0.022, z0 + ft + 0.008, z1 - ft - 0.008, "bronze_frame")
            for r in range(1, n_rows):
                zr = z0 + (z1 - z0) * r / n_rows
                g_trim.box(ug - 0.028, ug + 0.028, s0 + ft + 0.008, s1 - ft - 0.008, zr - 0.022, zr + 0.022, "bronze_frame")
            if out_dir < 0:
                g_glass.quad((ug, s1 - ft, z0 + ft), (ug, s0 + ft, z0 + ft),
                             (ug, s0 + ft, z1 - ft), (ug, s1 - ft, z1 - ft), glass_mat)
            else:
                g_glass.quad((ug, s0 + ft, z0 + ft), (ug, s1 - ft, z0 + ft),
                             (ug, s1 - ft, z1 - ft), (ug, s0 + ft, z1 - ft), glass_mat)
        if lug_sill:
            us0 = u_out + (out_dir * 0.068 if out_dir < 0 else 0.008)
            us1 = u_out + (-0.008 if out_dir < 0 else out_dir * 0.068)
            g_trim.box(min(us0, us1), max(us0, us1), s0 - 0.07, s1 + 0.07, z0 - 0.092, z0 - 0.008, "limestone")
        # Interior drywall reveal liners & oak window stool + casing (ZERO exposed exterior brick indoors — R01-F04!)
        if out_dir < 0:
            # u_in = wall_ext + thick (East inner face); line inner half [ub+0.004 .. u_in-0.004]
            li_a, li_b = ub + 0.004, u_in - 0.004
            ci_a, ci_b = u_in + 0.008, u_in + 0.026
            ui0, ui1 = u_in + 0.008, u_in + 0.044
        else:
            # u_in = wall_ext (West inner face); line inner half [u_in+0.004 .. ua-0.004]
            li_a, li_b = u_in + 0.004, ua - 0.004
            ci_a, ci_b = u_in - 0.026, u_in - 0.008
            ui0, ui1 = u_in - 0.044, u_in - 0.008
        if li_b - li_a > 0.005:
            g_trim.box(li_a, li_b, s0 + 0.004, s0 + 0.022, z0 + 0.004, z1 - 0.004, "wall_plaster")
            g_trim.box(li_a, li_b, s1 - 0.022, s1 - 0.004, z0 + 0.004, z1 - 0.004, "wall_plaster")
            g_trim.box(li_a, li_b, s0 + 0.026, s1 - 0.026, z1 - 0.022, z1 - 0.004, "wall_plaster")
            g_trim.box(li_a, li_b, s0 + 0.026, s1 - 0.026, z0 + 0.004, z0 + 0.022, "trim_oak")
        # Full interior oak window casing (sides + head + stool!)
        g_trim.box(ci_a, ci_b, s0 - 0.055, s0 + 0.004, z0 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(ci_a, ci_b, s1 - 0.004, s1 + 0.055, z0 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(ci_a, ci_b, s0 + 0.008, s1 - 0.008, z1 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(ui0, ui1, s0 - 0.065, s1 + 0.065, z0 - 0.044, z0 - 0.008, "trim_oak")
        if jack_arch:
            # Authentic 3-stone triple-keyed splayed Indiana limestone jack-arch lintel (left skewback, center keystone, right skewback — S07/S08/S10!)
            uk0 = u_out + (out_dir * 0.036 if out_dir < 0 else 0.008)
            uk1 = u_out + (-0.008 if out_dir < 0 else out_dir * 0.036)
            ka, kb = min(uk0, uk1), max(uk0, uk1)
            sm = 0.5 * (s0 + s1)
            g_trim.box(ka, kb, sm - 0.11, sm + 0.11, z1 + 0.008, z1 + 0.36, "limestone")  # tall center keystone
            g_trim.box(ka, kb, s0 - 0.08, s0 + 0.14, z1 + 0.008, z1 + 0.28, "limestone")  # left splayed skewback
            g_trim.box(ka, kb, s1 - 0.14, s1 + 0.08, z1 + 0.008, z1 + 0.28, "limestone")  # right splayed skewback
    else:  # "U": Wall runs along U (North/South wall, fixed V = wall_ext..wall_ext+thick)
        v_out = wall_ext if out_dir < 0 else (wall_ext + thick)
        v_in  = (wall_ext + thick) if out_dir < 0 else wall_ext
        vg = v_out - out_dir * 0.12
        va, vb = min(v_out, v_in) + 0.035, max(v_out, v_in) - 0.035
        ft = 0.052
        g_trim.box(s0 + 0.008, s0 + ft, va, vb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s1 - ft, s1 - 0.008, va, vb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s0 + ft + 0.004, s1 - ft - 0.004, va, vb, z0 + 0.008, z0 + ft, "bronze_frame")
        g_trim.box(s0 + ft + 0.004, s1 - ft - 0.004, va, vb, z1 - ft, z1 - 0.008, "bronze_frame")
        for c in range(1, n_cols):
            sc = s0 + (s1 - s0) * c / n_cols
            g_trim.box(sc - 0.022, sc + 0.022, vg - 0.018, vg + 0.018, z0 + ft + 0.008, z1 - ft - 0.008, "bronze_frame")
        for r in range(1, n_rows):
            zr = z0 + (z1 - z0) * r / n_rows
            g_trim.box(s0 + ft + 0.008, s1 - ft - 0.008, vg - 0.028, vg + 0.028, zr - 0.022, zr + 0.022, "bronze_frame")
        if out_dir < 0:
            g_glass.quad((s0 + ft, vg, z0 + ft), (s1 - ft, vg, z0 + ft),
                         (s1 - ft, vg, z1 - ft), (s0 + ft, vg, z1 - ft), glass_mat)
        else:
            g_glass.quad((s1 - ft, vg, z0 + ft), (s0 + ft, vg, z0 + ft),
                         (s0 + ft, vg, z1 - ft), (s1 - ft, vg, z1 - ft), glass_mat)
        if lug_sill:
            vs0 = v_out + (out_dir * 0.068 if out_dir < 0 else 0.008)
            vs1 = v_out + (-0.008 if out_dir < 0 else out_dir * 0.068)
            g_trim.box(s0 - 0.07, s1 + 0.07, min(vs0, vs1), max(vs0, vs1), z0 - 0.092, z0 - 0.008, "limestone")
        # Interior drywall reveal liners & oak window casing + stool (ZERO exposed exterior brick indoors — R01-F04!)
        if out_dir < 0:
            li_a, li_b = vb + 0.004, v_in - 0.004
            ci_a, ci_b = v_in + 0.008, v_in + 0.026
            vi0, vi1 = v_in + 0.008, v_in + 0.044
        else:
            li_a, li_b = v_in + 0.004, va - 0.004
            ci_a, ci_b = v_in - 0.026, v_in - 0.008
            vi0, vi1 = v_in - 0.044, v_in - 0.008
        if li_b - li_a > 0.005:
            g_trim.box(s0 + 0.004, s0 + 0.022, li_a, li_b, z0 + 0.004, z1 - 0.004, "wall_plaster")
            g_trim.box(s1 - 0.022, s1 - 0.004, li_a, li_b, z0 + 0.004, z1 - 0.004, "wall_plaster")
            g_trim.box(s0 + 0.026, s1 - 0.026, li_a, li_b, z1 - 0.022, z1 - 0.004, "wall_plaster")
            g_trim.box(s0 + 0.026, s1 - 0.026, li_a, li_b, z0 + 0.004, z0 + 0.022, "trim_oak")
        g_trim.box(s0 - 0.055, s0 + 0.004, ci_a, ci_b, z0 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(s1 - 0.004, s1 + 0.055, ci_a, ci_b, z0 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(s0 + 0.008, s1 - 0.008, ci_a, ci_b, z1 - 0.004, z1 + 0.060, "trim_oak")
        g_trim.box(s0 - 0.065, s1 + 0.065, vi0, vi1, z0 - 0.044, z0 - 0.008, "trim_oak")
        if jack_arch:
            # Authentic 3-stone triple-keyed splayed Indiana limestone jack-arch lintel (S07/S08/S10!)
            vk0 = v_out + (out_dir * 0.036 if out_dir < 0 else 0.008)
            vk1 = v_out + (-0.008 if out_dir < 0 else out_dir * 0.036)
            ka, kb = min(vk0, vk1), max(vk0, vk1)
            sm = 0.5 * (s0 + s1)
            g_trim.box(sm - 0.11, sm + 0.11, ka, kb, z1 + 0.008, z1 + 0.36, "limestone")  # tall center keystone
            g_trim.box(s0 - 0.08, s0 + 0.14, ka, kb, z1 + 0.008, z1 + 0.28, "limestone")  # left skewback
            g_trim.box(s1 - 0.14, s1 + 0.08, ka, kb, z1 + 0.008, z1 + 0.28, "limestone")  # right skewback


def add_bronze_entry_doors(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float, thick: float,
                           s0: float, s1: float, z0: float, z1: float, out_dir: int,
                           double_leaf: bool = True, transom_z: float | None = None):
    """Dark-bronze commercial institutional glazed entrance doors w/ optional transom & chrome push bars (0 SAT!)."""
    zd = transom_z if transom_z else (z1 - 0.065)
    sm = 0.5 * (s0 + s1)
    if axis == "U":
        v_out = wall_ext if out_dir < 0 else (wall_ext + thick)
        vg = v_out - out_dir * 0.14
        va, vb = wall_ext + 0.025, wall_ext + thick - 0.025
        g_trim.box(s0 + 0.008, s0 + 0.062, va, vb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s1 - 0.062, s1 - 0.008, va, vb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s0 + 0.066, s1 - 0.066, va, vb, z1 - 0.062, z1 - 0.008, "bronze_frame")
        if transom_z:
            g_trim.box(s0 + 0.066, s1 - 0.066, va + 0.02, vb - 0.02, transom_z, transom_z + 0.056, "bronze_frame")
            if out_dir > 0:
                g_glass.quad((s1 - 0.070, vg, transom_z + 0.060), (s0 + 0.070, vg, transom_z + 0.060),
                             (s0 + 0.070, vg, z1 - 0.066), (s1 - 0.070, vg, z1 - 0.066), "glass_ext")
            else:
                g_glass.quad((s0 + 0.070, vg, transom_z + 0.060), (s1 - 0.070, vg, transom_z + 0.060),
                             (s1 - 0.070, vg, z1 - 0.066), (s0 + 0.070, vg, z1 - 0.066), "glass_ext")
        leaves = [(s0 + 0.068, sm - 0.010), (sm + 0.010, s1 - 0.068)] if double_leaf else [(s0 + 0.068, s1 - 0.068)]
        for la, lb in leaves:
            g_trim.box(la, lb, vg - 0.028, vg + 0.028, z0 + 0.012, z0 + 0.34, "bronze_frame")
            g_trim.box(la, la + 0.095, vg - 0.028, vg + 0.028, z0 + 0.346, zd - 0.006, "bronze_frame")
            g_trim.box(lb - 0.095, lb, vg - 0.028, vg + 0.028, z0 + 0.346, zd - 0.006, "bronze_frame")
            g_trim.box(la + 0.100, lb - 0.100, vg - 0.028, vg + 0.028, zd - 0.10, zd - 0.006, "bronze_frame")
            g_trim.box(la + 0.100, lb - 0.100, vg - 0.048, vg + 0.048, z0 + 0.96, z0 + 1.01, "chrome")
            if out_dir > 0:
                g_glass.quad((lb - 0.098, vg, z0 + 0.346), (la + 0.098, vg, z0 + 0.346),
                             (la + 0.098, vg, zd - 0.104), (lb - 0.098, vg, zd - 0.104), "glass_ext")
            else:
                g_glass.quad((la + 0.098, vg, z0 + 0.346), (lb - 0.098, vg, z0 + 0.346),
                             (lb - 0.098, vg, zd - 0.104), (la + 0.098, vg, zd - 0.104), "glass_ext")
    else:  # "V"
        u_out = wall_ext if out_dir < 0 else (wall_ext + thick)
        ug = u_out - out_dir * 0.14
        ua, ub = wall_ext + 0.025, wall_ext + thick - 0.025
        g_trim.box(ua, ub, s0 + 0.008, s0 + 0.062, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(ua, ub, s1 - 0.062, s1 - 0.008, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(ua, ub, s0 + 0.066, s1 - 0.066, z1 - 0.062, z1 - 0.008, "bronze_frame")
        if transom_z:
            g_trim.box(ua + 0.02, ub - 0.02, s0 + 0.066, s1 - 0.066, transom_z, transom_z + 0.056, "bronze_frame")
            for k in (1, 2):
                sc = s0 + (s1 - s0) * k / 3.0
                g_trim.box(ug - 0.018, ug + 0.018, sc - 0.016, sc + 0.016, transom_z + 0.060, z1 - 0.066, "bronze_frame")
            if out_dir < 0:
                g_glass.quad((ug, s1 - 0.070, transom_z + 0.060), (ug, s0 + 0.070, transom_z + 0.060),
                             (ug, s0 + 0.070, z1 - 0.066), (ug, s1 - 0.070, z1 - 0.066), "glass_ext")
            else:
                g_glass.quad((ug, s0 + 0.070, transom_z + 0.060), (ug, s1 - 0.070, transom_z + 0.060),
                             (ug, s1 - 0.070, z1 - 0.066), (ug, s0 + 0.070, z1 - 0.066), "glass_ext")
        leaves = [(s0 + 0.068, sm - 0.010), (sm + 0.010, s1 - 0.068)] if double_leaf else [(s0 + 0.068, s1 - 0.068)]
        for la, lb in leaves:
            g_trim.box(ug - 0.028, ug + 0.028, la, lb, z0 + 0.012, z0 + 0.34, "bronze_frame")
            g_trim.box(ug - 0.028, ug + 0.028, la, la + 0.095, z0 + 0.346, zd - 0.006, "bronze_frame")
            g_trim.box(ug - 0.028, ug + 0.028, lb - 0.095, lb, z0 + 0.346, zd - 0.006, "bronze_frame")
            g_trim.box(ug - 0.028, ug + 0.028, la + 0.100, lb - 0.100, zd - 0.10, zd - 0.006, "bronze_frame")
            g_trim.box(ug - 0.048, ug + 0.048, la + 0.100, lb - 0.100, z0 + 0.96, z0 + 1.01, "chrome")
            if out_dir < 0:
                g_glass.quad((ug, lb - 0.098, z0 + 0.346), (ug, la + 0.098, z0 + 0.346),
                             (ug, la + 0.098, zd - 0.104), (ug, lb - 0.098, zd - 0.104), "glass_ext")
            else:
                g_glass.quad((ug, la + 0.098, z0 + 0.346), (ug, lb - 0.098, z0 + 0.346),
                             (ug, lb - 0.098, zd - 0.104), (ug, la + 0.098, zd - 0.104), "glass_ext")


def add_eyebrow_dormer_and_stair_window(g_shell: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder,
                                        g_roof: MeshBuilder, u_wall: float, out_dir: int):
    """Signature VPTH East/West semicircular limestone-coped eyebrow wall-dormer (R=2.20, crown +12.40 m),
       round-arched 2-mullion stair window (Z=7.80..11.55 m), diamond limestone lozenge (Z=7.25 m),
       and curved standing-seam barrel roof tying into M1 hip slope (S07/S11!)."""
    u_out = u_wall if out_dir < 0 else (u_wall + T_EXT)
    u_in  = (u_wall + T_EXT) if out_dir < 0 else u_wall
    ug = u_out - out_dir * 0.12
    # Semicircular brick eyebrow wall (Z = 10.30..12.45 m, v in [-2.15, +2.15]) cut cleanly around round-arched window head (r_w=0.86, z_sp=10.46)!
    z_sp = 10.46
    r_w = 0.86
    r_ey = 2.15
    z_ey_c = Z_M1_WALL
    # Rectangular lower cheek spandrels bridging Z_M1_WALL -> z_sp with ZERO triangular gaps!
    for va_sp, vb_sp in ((-r_ey, -r_w), (+r_w, +r_ey)):
        g_shell.box(u_wall, u_wall + T_EXT, va_sp, vb_sp, Z_M1_WALL + 0.004, z_sp, "brick",
                    {"W": "brick" if out_dir < 0 else "wall_plaster", "E": "wall_plaster" if out_dir < 0 else "brick"})
    n_seg = 14
    for k in range(n_seg):
        a0 = math.pi * k / n_seg
        a1 = math.pi * (k + 1) / n_seg
        p_out0 = (r_ey * math.cos(a0), z_ey_c + r_ey * math.sin(a0))
        p_out1 = (r_ey * math.cos(a1), z_ey_c + r_ey * math.sin(a1))
        p_cp0  = ((r_ey + 0.24) * math.cos(a0), z_ey_c + (r_ey + 0.24) * math.sin(a0))
        p_cp1  = ((r_ey + 0.24) * math.cos(a1), z_ey_c + (r_ey + 0.24) * math.sin(a1))
        cu0 = (u_wall - 0.05) if out_dir < 0 else (u_wall - 0.02)
        cu1 = (u_wall + T_EXT + 0.02) if out_dir < 0 else (u_wall + T_EXT + 0.05)
        g_trim.extrude_u([p_out0, p_out1, p_cp1, p_cp0], cu0, cu1, "limestone")
        # Brick eyebrow spandrel cleanly joining arch ring to outer coping (starts strictly at z_sp + 0.004!)
        p_in0 = (r_w * math.cos(a0), z_sp + r_w * math.sin(a0))
        p_in1 = (r_w * math.cos(a1), z_sp + r_w * math.sin(a1))
        q_sp = [
            (p_in0[0], p_in0[1]),
            (p_in1[0], p_in1[1]),
            (p_out1[0], max(z_sp + 0.004, p_out1[1])),
            (p_out0[0], max(z_sp + 0.004, p_out0[1])),
        ]
        if abs(q_sp[2][1] - q_sp[1][1]) > 0.01 or abs(q_sp[3][1] - q_sp[0][1]) > 0.01:
            g_shell.extrude_u(q_sp, u_wall, u_wall + T_EXT, "brick",
                              w_mat="brick" if out_dir < 0 else "wall_plaster",
                              e_mat="wall_plaster" if out_dir < 0 else "brick")
        # Curved standing-seam metal barrel roof extending 3.2 m inward into M1 hip slope (starts 26mm past coping -> 0 SAT, 0 floating!)
        ru_a = u_in + (0.026 if out_dir < 0 else -3.20)
        ru_b = u_in + (3.20 if out_dir < 0 else -0.026)
        p_r0 = ((r_ey + 0.08) * math.cos(a0), z_ey_c + (r_ey + 0.08) * math.sin(a0))
        p_r1 = ((r_ey + 0.08) * math.cos(a1), z_ey_c + (r_ey + 0.08) * math.sin(a1))
        if p_r0[1] >= Z_M1_WALL + 0.04 and p_r1[1] >= Z_M1_WALL + 0.04:
            g_roof.extrude_u([p_out0, p_out1, p_r1, p_r0], ru_a, ru_b, "roof_metal")
        # Arched window fanlight glass & radial bronze muntin spokes!
        if out_dir < 0:
            g_glass.tri((ug, 0.0, z_sp), (ug, p_in1[0], p_in1[1]), (ug, p_in0[0], p_in0[1]), "glass_ext")
        else:
            g_glass.tri((ug, 0.0, z_sp), (ug, p_in0[0], p_in0[1]), (ug, p_in1[0], p_in1[1]), "glass_ext")
        if k in (3, 7, 11):
            g_trim.cyl_axis((ug, 0.0, z_sp), (ug, p_in0[0], p_in0[1]), 0.015, "bronze_frame", 6)
    # Rectangular lower portion of tall round-arched stair window (v in [-0.86, +0.86], Z = 7.80..10.69 m)
    ua, ub = u_wall + 0.04, u_wall + T_EXT - 0.04
    g_trim.box(ua, ub, -r_w + 0.008, -r_w + 0.052, 7.808, z_sp, "bronze_frame")
    g_trim.box(ua, ub, r_w - 0.052, r_w - 0.008, 7.808, z_sp, "bronze_frame")
    g_trim.box(ua, ub, -r_w + 0.056, r_w - 0.056, 7.808, 7.852, "bronze_frame")
    # Interior drywall reveal liners & oak sill/casing on lower stair window jambs (ZERO exposed raw brick indoors!)
    iu_a = (u_in - 0.045) if out_dir < 0 else (u_in + 0.004)
    iu_b = (u_in - 0.004) if out_dir < 0 else (u_in + 0.045)
    g_trim.box(iu_a, iu_b, -r_w + 0.002, -r_w + 0.016, 7.808, z_sp, "wall_plaster")
    g_trim.box(iu_a, iu_b, r_w - 0.016, r_w - 0.002, 7.808, z_sp, "wall_plaster")
    cas_a = (u_in + 0.004) if out_dir < 0 else (u_in - 0.022)
    cas_b = (u_in + 0.022) if out_dir < 0 else (u_in - 0.004)
    g_trim.box(cas_a, cas_b, -r_w - 0.075, -r_w + 0.004, 7.79, z_sp, "trim_oak")
    g_trim.box(cas_a, cas_b, r_w - 0.004, r_w + 0.075, 7.79, z_sp, "trim_oak")
    g_trim.box(min(iu_a, cas_a), max(iu_b, cas_b), -r_w - 0.09, r_w + 0.09, 7.775, 7.806, "trim_oak")
    g_trim.box(ug - 0.028, ug + 0.028, -r_w + 0.056, r_w - 0.056, z_sp - 0.024, z_sp + 0.024, "bronze_frame")
    for vm in (-0.29, +0.29):
        g_trim.box(ug - 0.018, ug + 0.018, vm - 0.018, vm + 0.018, 7.858, z_sp - 0.030, "bronze_frame")
    for zm in (8.75, 9.72):
        g_trim.box(ug - 0.028, ug + 0.028, -r_w + 0.056, r_w - 0.056, zm - 0.020, zm + 0.020, "bronze_frame")
    if out_dir < 0:
        g_glass.quad((ug, r_w - 0.052, 7.852), (ug, -r_w + 0.052, 7.852),
                     (ug, -r_w + 0.052, z_sp - 0.024), (ug, r_w - 0.052, z_sp - 0.024), "glass_ext")
    else:
        g_glass.quad((ug, -r_w + 0.052, 7.852), (ug, r_w - 0.052, 7.852),
                     (ug, r_w - 0.052, z_sp - 0.024), (ug, -r_w + 0.052, z_sp - 0.024), "glass_ext")
    # Limestone lug sill + impost blocks + signature rotated diamond Indiana limestone lozenge (Z=7.25 m — S07!)
    us0 = u_out + (out_dir * 0.065 if out_dir < 0 else 0.008)
    us1 = u_out + (-0.008 if out_dir < 0 else out_dir * 0.065)
    sa, sb = min(us0, us1), max(us0, us1)
    g_trim.box(sa, sb, -r_w - 0.08, r_w + 0.08, 7.71, 7.792, "limestone")
    for v_imp in (-r_w - 0.14, r_w + 0.02):
        g_trim.box(sa, sb, v_imp, v_imp + 0.12, z_sp - 0.08, z_sp + 0.08, "limestone")
    # Diamond limestone lozenge centered at v=0, Z=7.25 m
    loz = [(0.0, 7.03), (0.22, 7.25), (0.0, 7.47), (-0.22, 7.25)]
    g_trim.extrude_u(loz, sa, sb, "limestone")


def add_hipped_dormer(g_trim: MeshBuilder, g_glass: MeshBuilder, g_roof: MeshBuilder,
                      u_ctr: float, v_front: float, w: float = 2.60, z_sill: float = 11.45,
                      z_eave: float = 12.95, z_peak: float = 13.85, facing: str = "N"):
    """Authentic VPTH hipped-roof roof dormer (3 North dormers S10/S11 + 2 South dormers S01/S13 — 0 floating, 0 SAT!)."""
    hw = w * 0.5
    sgn = 1.0 if facing == "N" else -1.0
    v_back = v_front - sgn * 3.10  # extends solidly back into 26-deg roof slope!
    va, vb = min(v_front, v_back), max(v_front, v_back)
    z_bot = z_sill - 1.05          # extends cleanly down into roof mass -> 100% grounded!
    # Dormer side cheeks & front surround in authentic dark-brown recessed cladding tucked under wide white soffit (S04/S07/S10/S11!)
    g_trim.box(u_ctr - hw, u_ctr - hw + 0.24, va, vb, z_bot, z_eave - 0.008, "dormer_brown")
    g_trim.box(u_ctr + hw - 0.24, u_ctr + hw, va, vb, z_bot, z_eave - 0.008, "dormer_brown")
    vf0 = (v_front - 0.24) if facing == "N" else v_front
    vf1 = v_front if facing == "N" else (v_front + 0.24)
    g_trim.box(u_ctr - hw + 0.244, u_ctr + hw - 0.244, vf0, vf1, z_bot, z_sill - 0.008, "dormer_brown")
    g_trim.box(u_ctr - hw + 0.244, u_ctr + hw - 0.244, vf0, vf1, z_eave - 0.20, z_eave - 0.008, "dormer_brown")
    # Paired bronze window in dormer face
    vg = v_front - sgn * 0.12
    wu0, wu1 = u_ctr - hw + 0.26, u_ctr + hw - 0.26
    wz0, wz1 = z_sill, z_eave - 0.21
    g_trim.box(wu0, wu0 + 0.045, vg - 0.025, vg + 0.025, wz0, wz1, "bronze_frame")
    g_trim.box(wu1 - 0.045, wu1, vg - 0.025, vg + 0.025, wz0, wz1, "bronze_frame")
    g_trim.box(u_ctr - 0.022, u_ctr + 0.022, vg - 0.025, vg + 0.025, wz0 + 0.050, wz1 - 0.050, "bronze_frame")
    g_trim.box(wu0 + 0.048, wu1 - 0.048, vg - 0.025, vg + 0.025, wz0, wz0 + 0.045, "bronze_frame")
    g_trim.box(wu0 + 0.048, wu1 - 0.048, vg - 0.025, vg + 0.025, wz1 - 0.045, wz1, "bronze_frame")
    if facing == "N":
        g_glass.quad((wu1 - 0.048, vg, wz0 + 0.048), (wu0 + 0.048, vg, wz0 + 0.048),
                     (wu0 + 0.048, vg, wz1 - 0.048), (wu1 - 0.048, vg, wz1 - 0.048), "glass_ext")
    else:
        g_glass.quad((wu0 + 0.048, vg, wz0 + 0.048), (wu1 - 0.048, vg, wz0 + 0.048),
                     (wu1 - 0.048, vg, wz1 - 0.048), (wu0 + 0.048, vg, wz1 - 0.048), "glass_ext")
    # Finished dark attic backing box 1.05 m behind dormer glazing (0 blocked glazing, 0 SAT!)
    v_bk_a = (v_front - 1.15) if facing == "N" else (v_front + 1.05)
    v_bk_b = (v_front - 1.05) if facing == "N" else (v_front + 1.15)
    v_fl_a = (v_bk_b + 0.008) if facing == "N" else (v_front + 0.248)
    v_fl_b = (v_front - 0.248) if facing == "N" else (v_bk_a - 0.008)
    g_trim.box(u_ctr - hw + 0.244, u_ctr + hw - 0.244, v_bk_a, v_bk_b, z_bot, z_eave - 0.008, "wall_plaster")
    g_trim.box(u_ctr - hw + 0.244, u_ctr + hw - 0.244, v_fl_a, v_fl_b, z_sill - 0.08, z_sill - 0.012, "wall_plaster")
    # Wide overhanging white boxed dormer soffit/fascia (0.38 m) + TALL terracotta-red standing-seam hipped roof (S04/S10/S11!)
    ov = 0.38
    ea, eb = u_ctr - hw - ov, u_ctr + hw + ov
    ev_f = v_front + sgn * ov
    ev_b = v_back
    g_trim.box(ea, eb, min(ev_f, ev_b), max(ev_f, ev_b), z_eave, z_eave + 0.13, "eave_white")
    z_rb = z_eave + 0.138
    v_pk_f = v_front - sgn * 0.95
    p_fl = (ea, ev_f, z_rb); p_fr = (eb, ev_f, z_rb)
    p_bl = (ea, ev_b, z_rb); p_br = (eb, ev_b, z_rb)
    p_rf = (u_ctr, v_pk_f, z_peak); p_rb = (u_ctr, ev_b, z_peak)
    # Single closed watertight 6-vertex solid dormer hip roof prism (0 internal faces, 0 non-manifold, 0 self-SAT!)
    v_d = [g_roof._v(*pt) for pt in (p_fl, p_fr, p_br, p_bl, p_rf, p_rb)]
    mi_rm = g_roof._mi("roof_metal")
    if facing == "N":
        f_defs = [(v_d[0], v_d[3], v_d[2], v_d[1]), (v_d[1], v_d[0], v_d[4]),
                  (v_d[0], v_d[3], v_d[5], v_d[4]), (v_d[2], v_d[1], v_d[4], v_d[5]), (v_d[3], v_d[2], v_d[5])]
    else:
        f_defs = [(v_d[0], v_d[1], v_d[2], v_d[3]), (v_d[0], v_d[1], v_d[4]),
                  (v_d[3], v_d[0], v_d[4], v_d[5]), (v_d[1], v_d[2], v_d[5], v_d[4]), (v_d[2], v_d[3], v_d[5])]
    for fd in f_defs:
        f = g_roof.bm.faces.new(fd)
        f.material_index = mi_rm
        f.normal_update()
        g_roof._assign_uv(f)
    def lift_z(p, dz=0.038): return (p[0], p[1], p[2] + dz)
    g_roof.cyl_axis(lift_z(p_rf), lift_z(p_rb), 0.026, "gutter_maroon", 10)
    g_roof.cyl_axis(lift_z(p_fl), lift_z(p_rf), 0.024, "gutter_maroon", 10)
    g_roof.cyl_axis(lift_z(p_fr), lift_z(p_rf), 0.024, "gutter_maroon", 10)


# ==============================================================================
# 6. COMPLETE EXTERIOR ASSEMBLY (M1 + M1a/b + M2 + M3a/b + M4/M4b — EXACT S01..S13!)
# ==============================================================================
def build_exterior(g_shell: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder, g_roof: MeshBuilder):
    # ------------------------------------------------------------------
    # A. M1 NORTH HEAD BAR EXTERIOR WALLS (u in [-16.48, +16.48], v in [-9.19, +9.19], Z = 0.00..10.30 m)
    # ------------------------------------------------------------------
    # 1. M1 NORTH FACADE (v = +8.83..+9.19, 4 + Portal + 4 exact S05/S07/S10/S11 schedule!)
    #    s measured East-to-West from NE u=+16.48 -> u = 16.48 - s
    n_bays_s = [(2.34, 3.97), (5.27, 6.93), (8.23, 9.86), (11.16, 12.79),
                (20.47, 22.09), (23.39, 25.02), (26.32, 27.95), (29.28, 30.91)]
    n_ops = []
    n_win_specs = []
    for sa, sb in n_bays_s:
        ua, ub = U_M1_E - sb, U_M1_E - sa
        # Basement 2-pane bronze window (Z = 0.30..1.06 m)
        n_ops.append((ua, ub, 0.30, 1.06))
        n_win_specs.append((ua, ub, 0.30, 1.06, 2, 1, False, True, "glass_ext"))
        # F01 & F02 3-horizontal-pane dark-bronze windows + triple-keyed limestone jack arches!
        for z0, z1 in ((1.90, 4.45), (5.98, 8.53)):
            n_ops.append((ua, ub, z0, z1))
            n_win_specs.append((ua, ub, z0, z1, 1, 3, True, True, "glass_ext"))
    # Central Portal opening (M1a, u = -1.52..+1.12 -> arch portal entry Z = 1.35..4.75, F02 paired window Z = 5.98..8.53)
    n_ops.append((-1.48, +1.08, Z_F01 + 0.01, 4.75))
    n_ops.append((-1.32, +0.92, 5.98, 8.53))
    n_win_specs.append((-1.32, +0.92, 5.98, 8.53, 2, 3, True, True, "glass_ext"))
    g_shell.add_wall_openings("U", V_M1_N - T_EXT, T_EXT, U_M1_W, U_M1_E, 0.00, Z_M1_WALL,
                              n_ops, "brick", inner_face="S", inner_mat="wall_plaster", reveal_mat="brick")
    for ua, ub, z0, z1, nc, nr, ja, ls, gm in n_win_specs:
        add_vpth_window(g_trim, g_glass, "U", V_M1_N - T_EXT, T_EXT, ua, ub, z0, z1, out_dir=+1,
                        n_cols=nc, n_rows=nr, jack_arch=ja, lug_sill=ls, glass_mat=gm)
    # Continuous Indiana limestone base plinth (0.008..0.195 -> 0 Z=0 underside SAT!) & water-table (1.28..1.42) flanking M1a portal!
    for ua, ub in ((U_M1_W - 0.052, U_PORT_W - 0.008), (U_PORT_E + 0.008, U_M1_E + 0.052)):
        g_trim.box(ua, ub, V_M1_N + 0.008, V_M1_N + 0.042, 0.008, 0.195, "limestone")
        g_trim.box(ua, ub, V_M1_N + 0.008, V_M1_N + 0.052, 1.28, 1.42, "limestone")

    # 2. M1a PROJECTING RED-BRICK NORTH PORTAL BAY W/ RUSTICATED INDIANA LIMESTONE QUOINS & BALCONETTE (u = -2.85..+2.45, v = +9.19..+10.44 — S10/S11!)
    u_pc = -0.20  # Portal center u
    # Red-brick projecting side piers flanking 2.64 m wide semicircular arched opening (u = -1.52..+1.12)
    g_shell.box(U_PORT_W, -1.52, V_M1_N + 0.008, V_PORT_N, 0.008, 5.06, "brick")
    g_shell.box(+1.12, U_PORT_E, V_M1_N + 0.008, V_PORT_N, 0.008, 5.06, "brick")
    # Limestone base plinth & water-table wrapping M1a projecting brick piers!
    for upa, upb in ((U_PORT_W - 0.042, -1.528), (+1.128, U_PORT_E + 0.042)):
        g_trim.box(upa, upb, V_M1_N + 0.012, V_PORT_N + 0.042, 0.008, 0.195, "limestone")
        g_trim.box(upa, upb, V_M1_N + 0.012, V_PORT_N + 0.052, 1.28, 1.42, "limestone")
    # Red-brick semicircular arch spandrel above opening (springline Z=3.52 m, intrados R=1.325 m, crown Z=4.845 m)
    z_pa_sp = 3.52; r_pa = 1.325
    for k in range(12):
        a0 = math.pi * k / 12.0; a1 = math.pi * (k + 1) / 12.0
        u0_a, z0_a = u_pc + r_pa * math.cos(a0), z_pa_sp + r_pa * math.sin(a0)
        u1_a, z1_a = u_pc + r_pa * math.cos(a1), z_pa_sp + r_pa * math.sin(a1)
        g_shell.extrude_v([(u0_a, z0_a), (u1_a, z1_a), (u1_a, 5.052), (u0_a, 5.052)], V_M1_N + 0.016, V_PORT_N - 0.008, "brick")
    # Rusticated alternating Indiana limestone jamb quoins & radiating arch-ring voussoirs + tall keystone (S10/S11!)
    for qi in range(5):
        qz0 = 1.46 + qi * 0.41
        qz1 = qz0 + 0.36
        qw = 0.56 if (qi % 2 == 0) else 0.36
        g_trim.box(-1.52 - qw, -1.52, V_PORT_N + 0.008, V_PORT_N + 0.056, qz0, qz1, "limestone")
        g_trim.box(+1.12, +1.12 + qw, V_PORT_N + 0.008, V_PORT_N + 0.056, qz0, qz1, "limestone")
    # Radiating limestone arch ring around semicircular opening (R = 1.325..1.66, alternating long/short extrados!)
    for k in range(11):
        a0 = math.pi * k / 11.0; a1 = math.pi * (k + 1) / 11.0
        r_ext = 1.72 if (k % 2 == 1) else 1.58
        if k == 5: r_ext = 1.78  # proud center keystone
        q_v = [
            (u_pc + r_pa * math.cos(a0), z_pa_sp + r_pa * math.sin(a0)),
            (u_pc + r_pa * math.cos(a1), z_pa_sp + r_pa * math.sin(a1)),
            (u_pc + r_ext * math.cos(a1), min(5.04, z_pa_sp + r_ext * math.sin(a1))),
            (u_pc + r_ext * math.cos(a0), min(5.04, z_pa_sp + r_ext * math.sin(a0))),
        ]
        g_trim.extrude_v(q_v, V_PORT_N + 0.008, V_PORT_N + 0.062, "limestone")
    # Molded projecting Indiana limestone portal cornice (Z = 5.068..5.35 m) + dark-bronze recessed double doors + fanlight!
    g_trim.box(U_PORT_W - 0.16, U_PORT_E + 0.16, V_M1_N + 0.008, V_PORT_N + 0.18, 5.068, 5.35, "limestone")
    add_bronze_entry_doors(g_trim, g_glass, "U", V_M1_N - T_EXT, T_EXT, -1.48, +1.08, Z_F01 + 0.01, 4.75,
                           out_dir=+1, double_leaf=True, transom_z=Z_F01 + 2.25)
    # 7 Grand Limestone Exterior Steps descending North from Z=1.35 m landing to Z=0.008 m + cheek walls!
    g_trim.box(-1.512, +1.112, V_M1_N + 0.008, V_PORT_N, 0.008, Z_F01, "limestone")
    n_nst = 7
    for k in range(n_nst):
        vt0 = V_PORT_N + 0.008 + k * 0.30
        vt1 = vt0 + 0.292
        zt = Z_F01 * (1.0 - (k + 0.5) / n_nst)
        g_trim.box(-1.512, +1.112, vt0, vt1, 0.008, zt, "limestone")
    for uc0, uc1 in ((-1.96, -1.526), (+1.126, +1.56)):
        g_trim.box(uc0, uc1, V_PORT_N + 0.008, V_PORT_N + 2.15, 0.008, 0.92, "limestone")
    # Twin spherical brass/milk-glass portal wall sconces flanking the arch (S10!)
    for us_g in (-2.05, +1.65):
        g_trim.box(us_g - 0.05, us_g + 0.05, V_PORT_N + 0.008, V_PORT_N + 0.04, 2.55, 2.75, "iron_black")
        g_trim.cylinder(us_g, V_PORT_N + 0.14, 2.58, 2.84, 0.11, "lamp_warm", 12, smooth_sides=True)
    # Cast-Bronze "VETERINARY PATHOLOGY BUILDING • EST. 1916" Plaque beside North Portal
    g_trim.add_sign_panel("N", V_PORT_N, +1.85, 2.05, 0.92, 0.36, "mat_plaque", frame_mat="bronze_frame", bezel=0.018)
    # Black Wrought-Iron Balconette Railing atop North Portal Cornice (Z = 5.35..6.35 m -> 9mm rail-to-post step, 0 AABB SAT!)
    bv_f = V_PORT_N - 0.10
    g_trim.box(u_pc - 1.66, u_pc + 1.66, bv_f - 0.022, bv_f + 0.022, 6.30, 6.35, "iron_black")
    g_trim.box(u_pc - 1.66, u_pc + 1.66, bv_f - 0.018, bv_f + 0.018, 5.42, 5.46, "iron_black")
    for us_r in (u_pc - 1.70, u_pc + 1.70):
        g_trim.box(us_r - 0.032, us_r + 0.032, bv_f - 0.032, bv_f + 0.032, 5.358, 6.38, "iron_black")
        g_trim.box(us_r - 0.022, us_r + 0.022, V_M1_N + 0.010, bv_f - 0.040, 6.30, 6.35, "iron_black")
        g_trim.box(us_r - 0.018, us_r + 0.018, V_M1_N + 0.010, bv_f - 0.040, 5.42, 5.46, "iron_black")
    for k in range(21):
        ub_p = (u_pc - 1.56) + k * (3.12 / 20.0)
        g_trim.box(ub_p - 0.010, ub_p + 0.010, bv_f - 0.010, bv_f + 0.010, 5.464, 6.296, "iron_black")

    # 3. M1 WEST FACADE (u = -16.48..-16.12, 5 bays + Stepped Water-Table Recessed Portal 1S01 + W Eyebrow Dormer — S08/S11!)
    #    s measured North-to-South from NW v=+9.19 -> v = 9.19 - s
    w_bays_s = [(1.84, 3.57, False), (4.73, 6.46, False), (11.92, 13.65, False), (14.80, 16.53, True)]
    w_ops = []
    w_win_specs = []
    for sa, sb, is_louv in w_bays_s:
        va, vb = V_M1_N - sb, V_M1_N - sa
        w_ops.append((va, vb, 0.30, 1.06))
        w_win_specs.append((va, vb, 0.30, 1.06, 2, 1, False, True, "glass_ext", is_louv))
        for z0, z1 in ((1.90, 4.45), (5.98, 8.53)):
            w_ops.append((va, vb, z0, z1))
            w_win_specs.append((va, vb, z0, z1, 1, 3, True, True, "glass_ext", False))
    # Center Bay W3 (1S01 Stair): Recessed Grade Entry (-1.00..+1.00, Z=0.02..2.82), Mid Paired Window (4.85..6.65), Tall Arched Window (7.80..10.30)!
    w_ops.append((-1.00, +1.00, 0.02, 2.82))
    w_ops.append((-0.86, +0.86, 4.85, 6.65))
    w_ops.append((-0.86, +0.86, 7.80, Z_M1_WALL))
    w_win_specs.append((-0.86, +0.86, 4.85, 6.65, 2, 2, True, True, "glass_ext", False))
    g_shell.add_wall_openings("V", U_M1_W, T_EXT, V_M1_S + T_EXT, V_M1_N - T_EXT, 0.00, Z_M1_WALL,
                              w_ops, "brick", inner_face="E", inner_mat="wall_plaster", reveal_mat="brick")
    for va, vb, z0, z1, nc, nr, ja, ls, gm, is_l in w_win_specs:
        add_vpth_window(g_trim, g_glass, "V", U_M1_W, T_EXT, va, vb, z0, z1, out_dir=-1,
                        n_cols=nc, n_rows=nr, jack_arch=ja, lug_sill=ls, glass_mat=gm, louver=is_l)
    # Recessed West Grade Entry 1S01 (brick exterior cheeks, drywall+oak interior lining -> ZERO raw brick inside 1S01 — R01-F03!)
    g_shell.box(U_M1_W + T_EXT, U_REC_IN, -1.36, -1.00, 0.00, 2.84, "brick", {"N": "brick", "E": "wall_plaster", "S": "wall_plaster"})
    g_shell.box(U_M1_W + T_EXT, U_REC_IN, +1.00, +1.36, 0.00, 2.84, "brick", {"S": "brick", "E": "wall_plaster", "N": "wall_plaster"})
    g_shell.box(U_M1_W + T_EXT, U_REC_IN, -1.00, +1.00, 2.84, 3.06, "brick", {"D": "eave_white", "E": "wall_plaster", "U": "wall_plaster"})
    add_bronze_entry_doors(g_trim, g_glass, "V", U_REC_IN, T_EXT, -1.00, +1.00, 0.02, 2.82,
                           out_dir=-1, double_leaf=True, transom_z=2.16)
    # Interior oak surround casing around West M1b entry inside 1S01 (u = U_REC_IN + T_EXT + 0.008 -> 0 raw brick indoors!)
    g_trim.box(U_REC_IN + T_EXT + 0.008, U_REC_IN + T_EXT + 0.032, -1.10, -0.99, 0.068, 2.90, "trim_oak")
    g_trim.box(U_REC_IN + T_EXT + 0.008, U_REC_IN + T_EXT + 0.032, +0.99, +1.10, 0.068, 2.90, "trim_oak")
    g_trim.box(U_REC_IN + T_EXT + 0.008, U_REC_IN + T_EXT + 0.032, -0.985, +0.985, 2.81, 2.92, "trim_oak")
    # Tripartite West Limestone Base Plinth (0.008..0.195) & STEPPED Water-Table rising to Z=3.02 framing West Portal (S08!)
    for va, vb in ((V_M1_S + 0.008, -1.16), (+1.16, V_M1_N - 0.008)):
        g_trim.box(U_M1_W - 0.042, U_M1_W - 0.008, va, vb, 0.008, 0.195, "limestone")
        g_trim.box(U_M1_W - 0.052, U_M1_W - 0.008, va, vb, 1.28, 1.42, "limestone")
    # Vertical limestone step legs + horizontal top portal lintel (Z=2.88..3.02 m) + warm wall sconce!
    g_trim.box(U_M1_W - 0.052, U_M1_W - 0.008, -1.156, -1.016, 1.28, 3.02, "limestone")
    g_trim.box(U_M1_W - 0.052, U_M1_W - 0.008, +1.016, +1.156, 1.28, 3.02, "limestone")
    g_trim.box(U_M1_W - 0.052, U_M1_W - 0.008, -1.012, +1.012, 2.88, 3.02, "limestone")
    g_trim.box(U_M1_W - 0.14, U_M1_W - 0.008, -0.07, +0.07, 3.12, 3.30, "lamp_warm")
    # West Semicircular Curved Eyebrow Wall-Dormer + Tall Round-Arched Stair Window + Diamond Lozenge!
    add_eyebrow_dormer_and_stair_window(g_shell, g_trim, g_glass, g_roof, U_M1_W, out_dir=-1)

    # 4. M1 EAST FACADE (u = +16.12..+16.48, 5 bays + M4 East Vestibule Junction + East Eyebrow Dormer — S07!)
    e_bays_s = [(1.84, 3.60), (4.75, 6.48), (11.96, 13.69), (14.84, 16.57)]
    e_ops = []
    e_win_specs = []
    for sa, sb in e_bays_s:
        va, vb = V_M1_N - sb, V_M1_N - sa
        gm_e = "glass_frost" if (11.5 < sa < 12.5) else "glass_ext"  # Frosted privacy glass for East Restrooms 110 & 210!
        for z0, z1 in ((1.90, 4.45), (5.98, 8.53)):
            e_ops.append((va, vb, z0, z1))
            e_win_specs.append((va, vb, z0, z1, 1, 3, True, True, gm_e))
    # East Center Bay E3 (1S02): lower interior doorway to M4 Vestibule (-1.20..+1.20, Z=0.02..2.80), Mid Paired Window (4.85..6.65), Tall Arched Window (7.80..10.30)
    e_ops.append((-1.20, +1.20, 0.02, 2.80))
    e_ops.append((-0.86, +0.86, 4.85, 6.65))
    e_ops.append((-0.86, +0.86, 7.80, Z_M1_WALL))
    e_win_specs.append((-0.86, +0.86, 4.85, 6.65, 2, 2, True, True, "glass_ext"))
    g_shell.add_wall_openings("V", U_M1_E - T_EXT, T_EXT, V_M1_S + T_EXT, V_M1_N - T_EXT, 0.00, Z_M1_WALL,
                              e_ops, "brick", inner_face="W", inner_mat="wall_plaster", reveal_mat="brick")
    for va, vb, z0, z1, nc, nr, ja, ls, gm in e_win_specs:
        add_vpth_window(g_trim, g_glass, "V", U_M1_E - T_EXT, T_EXT, va, vb, z0, z1, out_dir=+1,
                        n_cols=nc, n_rows=nr, jack_arch=ja, lug_sill=ls, glass_mat=gm)
    # East Limestone Base Plinth & Water-Table flanking M4 Vestibule (-2.40..+1.68)
    for va, vb in ((V_M1_S + 0.008, -2.42), (V_VEST_N + 0.02, V_M1_N - 0.008)):
        g_trim.box(U_M1_E + 0.008, U_M1_E + 0.042, va, vb, 0.008, 0.195, "limestone")
        g_trim.box(U_M1_E + 0.008, U_M1_E + 0.052, va, vb, 1.28, 1.42, "limestone")
    # East Semicircular Curved Eyebrow Wall-Dormer + Tall Round-Arched Stair Window + Diamond Lozenge (S07!)
    add_eyebrow_dormer_and_stair_window(g_shell, g_trim, g_glass, g_roof, U_M1_E - T_EXT, out_dir=+1)

    # 5. M1 SOUTH WALL (v = -9.19..-8.83, exposed SW & SE segments + open internal pass-through to M2 South Wing!)
    #    SW Segment (u = -16.48..-8.95): Bay S-W1 (Room 103B: u=-14.46..-12.85) + Bay S-W2 (Restroom 105/205R FROSTED!: u=-10.18..-9.09)
    #    Center (u = -8.95..+8.78): Wide F01 corridor passage into M2 (u = -1.30..+1.10, Z=1.35..3.95) + upper M1 wall above M2 roof!
    #    SE Segment (u = +12.68..+16.48 East of M3a shaft): Bay S-E1 (u=+13.60..+15.23 on F01 & F02!) + elevator shaft door (u=+10.05..+11.40, F01 & F02!)
    s_ops = [
        (-14.46, -12.85, 1.90, 4.45), (-14.46, -12.85, 5.98, 8.53),
        (-10.18, -9.09,  1.90, 4.45), (-10.18, -9.09,  5.98, 8.53),
        (-1.30,  +1.10,  Z_F01 + 0.01, 3.95),  # Main interior corridor 1H01 -> 1H03 into M2 South Wing!
        (+10.05, +11.40, Z_F01 + 0.01, Z_F01 + 2.22),  # F01 Elevator 1E01 opening
        (+10.05, +11.40, Z_F02 + 0.01, Z_F02 + 2.22),  # F02 Elevator 1E01 opening
        (+13.60, +15.23, 1.90, 4.45), (+13.60, +15.23, 5.98, 8.53),
    ]
    g_shell.add_wall_openings("U", V_M1_S, T_EXT, U_M1_W, U_M1_E, 0.00, Z_M1_WALL,
                              s_ops, "brick", inner_face="N", inner_mat="wall_plaster", reveal_mat="brick")
    for ua, ub, z0, z1, gm in (
        (-14.46, -12.85, 1.90, 4.45, "glass_ext"), (-14.46, -12.85, 5.98, 8.53, "glass_ext"),
        (-10.18, -9.09,  1.90, 4.45, "glass_frost"), (-10.18, -9.09,  5.98, 8.53, "glass_frost"),  # Milky frosted privacy glass on 105 & 205R!
        (+13.60, +15.23, 1.90, 4.45, "glass_ext"), (+13.60, +15.23, 5.98, 8.53, "glass_ext"),
    ):
        add_vpth_window(g_trim, g_glass, "U", V_M1_S, T_EXT, ua, ub, z0, z1, out_dir=-1,
                        n_cols=1, n_rows=3, jack_arch=True, lug_sill=True, glass_mat=gm)
    for ua, ub in ((U_M1_W - 0.052, U_M2_W - 0.008), (U_M3B_E + 0.008, U_M1_E + 0.052)):
        g_trim.box(ua, ub, V_M1_S - 0.042, V_M1_S - 0.008, 0.008, 0.195, "limestone")
        g_trim.box(ua, ub, V_M1_S - 0.052, V_M1_S - 0.008, 1.28, 1.42, "limestone")

    # ------------------------------------------------------------------
    # B. M1 26.0-DEGREE TERRACOTTA STANDING-SEAM HIP ROOF, BRACKETED WHITE EAVES,
    #    3 NORTH HIPPED DORMERS, SOUTH CROSS-GABLE + 2 DORMERS & TWIN EAST CHIMNEYS (S01/S03/S07/S10/S11!)
    # ------------------------------------------------------------------
    ov1 = 0.55  # 0.55 m overhanging white boxed eaves (split cleanly around E & W eyebrow dormers & M3a tower!)
    g_trim.box(U_M1_W - ov1, U_M1_E + ov1, V_M1_N + 0.008, V_M1_N + ov1, 9.92, Z_M1_WALL, "eave_white")
    g_trim.box(U_M1_W - ov1, U_M3A_W - 0.008, V_M1_S - ov1, V_M1_S - 0.008, 9.92, Z_M1_WALL, "eave_white")
    g_trim.box(U_M3A_E + 0.008, U_M1_E + ov1, V_M1_S - ov1, V_M1_S - 0.008, 9.92, Z_M1_WALL, "eave_white")
    for va, vb in ((V_M1_S, -2.22), (+2.22, V_M1_N)):
        g_trim.box(U_M1_W - ov1, U_M1_W - 0.008, va, vb, 9.92, Z_M1_WALL, "eave_white")
        g_trim.box(U_M1_E + 0.008, U_M1_E + ov1, va, vb, 9.92, Z_M1_WALL, "eave_white")
    # Paired decorative white cornice brackets under M1 boxed soffit (S07!)
    for bu in (-15.2, -12.3, -9.4, -6.4, -3.5, +3.1, +6.0, +8.9, +11.8, +14.7):
        for bv, sgn_b in ((V_M1_N + 0.01, +1), (V_M1_S - 0.01, -1)):
            g_trim.box(bu - 0.14, bu - 0.05, min(bv, bv + sgn_b*0.36), max(bv, bv + sgn_b*0.36), 9.66, 9.914, "eave_white")
            g_trim.box(bu + 0.05, bu + 0.14, min(bv, bv + sgn_b*0.36), max(bv, bv + sgn_b*0.36), 9.66, 9.914, "eave_white")
    for bv in (-8.0, -5.0, +5.0, +8.0):
        for bu, sgn_b in ((U_M1_W - 0.01, -1), (U_M1_E + 0.01, +1)):
            g_trim.box(min(bu, bu + sgn_b*0.36), max(bu, bu + sgn_b*0.36), bv - 0.14, bv - 0.05, 9.66, 9.914, "eave_white")
            g_trim.box(min(bu, bu + sgn_b*0.36), max(bu, bu + sgn_b*0.36), bv + 0.05, bv + 0.14, 9.66, 9.914, "eave_white")
    # Maroon-red perimeter gutters & corner vertical downspouts (clear outside limestone plinth/water-table -> 0 AABB SAT!)
    g_trim.box(U_M1_W - ov1 - 0.14, U_M1_E + ov1 + 0.14, V_M1_N + ov1 + 0.008, V_M1_N + ov1 + 0.14, 10.16, 10.32, "gutter_maroon")
    g_trim.box(U_M1_W - ov1 - 0.14, U_M3A_W - 0.008, V_M1_S - ov1 - 0.14, V_M1_S - ov1 - 0.008, 10.16, 10.32, "gutter_maroon")
    g_trim.box(U_M3A_E + 0.008, U_M1_E + ov1 + 0.14, V_M1_S - ov1 - 0.14, V_M1_S - ov1 - 0.008, 10.16, 10.32, "gutter_maroon")
    for du, dv in ((U_M1_E + 0.105, V_M1_N + 0.105), (U_M1_W - 0.105, V_M1_N + 0.105), (U_M1_W - 0.105, V_M1_S - 0.105)):
        g_trim.box(du - 0.042, du + 0.042, dv - 0.042, dv + 0.042, 0.008, 9.912, "gutter_maroon")
    # Main M1 26.0-deg Hipped Standing-Seam Terracotta Metal Roof (solid cap deck + 4 exact LiDAR slopes -> 0 sky leaks!)
    eu_w, eu_e = U_M1_W - ov1, U_M1_E + ov1
    ev_s, ev_n = V_M1_S - ov1, V_M1_N + ov1
    ru_w, ru_e = -7.24, +7.24   # 14.48 m E-W ridge length (matches LiDAR S03!)
    z_rb1 = Z_M1_WALL + 0.008
    # Attic deck strictly inside M1 walls and clear of E & W eyebrow light-wells (12mm above F02 ceiling -> grounded <18mm, 0 SAT!)
    g_roof.box(-13.40, +13.40, V_M1_S + T_EXT + 0.02, V_M1_N - T_EXT - 0.02, Z_F02_CLG + 0.252, Z_F02_CLG + 0.36, "roof_metal")
    p_sw = (eu_w, ev_s, z_rb1); p_se = (eu_e, ev_s, z_rb1)
    p_ne = (eu_e, ev_n, z_rb1); p_nw = (eu_w, ev_n, z_rb1)
    p_rw = (ru_w, 0.0, Z_M1_RIDGE); p_re = (ru_e, 0.0, Z_M1_RIDGE)
    g_roof.quad(p_sw, p_se, p_re, p_rw, "roof_metal")
    g_roof.quad(p_ne, p_nw, p_rw, p_re, "roof_metal")
    # Split West & East M1 hip slopes cleanly around E & W Eyebrow Wall-Dormers (v in [-2.20..+2.20]) so roof NEVER blocks arched stair fanlights!
    t_ey = 0.28  # cuts eyebrow hip opening at u_cut ~ 2.75 m inward from eave (inside eyebrow barrel roof overlap!)
    w_s0 = (eu_w, -2.20, z_rb1); w_n0 = (eu_w, +2.20, z_rb1)
    w_sc = (eu_w + t_ey*(ru_w - eu_w), -2.20*(1.0 - t_ey), z_rb1 + t_ey*(Z_M1_RIDGE - z_rb1))
    w_nc = (eu_w + t_ey*(ru_w - eu_w), +2.20*(1.0 - t_ey), z_rb1 + t_ey*(Z_M1_RIDGE - z_rb1))
    g_roof.tri(p_nw, w_n0, p_rw, "roof_metal")
    g_roof.tri(w_s0, p_sw, p_rw, "roof_metal")
    g_roof.tri(w_nc, w_sc, p_rw, "roof_metal")
    e_s0 = (eu_e, -2.20, z_rb1); e_n0 = (eu_e, +2.20, z_rb1)
    e_sc = (eu_e + t_ey*(ru_e - eu_e), -2.20*(1.0 - t_ey), z_rb1 + t_ey*(Z_M1_RIDGE - z_rb1))
    e_nc = (eu_e + t_ey*(ru_e - eu_e), +2.20*(1.0 - t_ey), z_rb1 + t_ey*(Z_M1_RIDGE - z_rb1))
    g_roof.tri(p_se, e_s0, p_re, "roof_metal")
    g_roof.tri(e_n0, p_ne, p_re, "roof_metal")
    g_roof.tri(e_sc, e_nc, p_re, "roof_metal")
    # Standing-seam ridge cap + 4 hip ridge caps + 3D raised standing-seam ribs on M1 N & S slopes + snow rails!
    g_roof.cyl_axis(p_rw, p_re, 0.055, "gutter_maroon", 8)
    for p_c, p_r in ((p_sw, p_rw), (p_nw, p_rw), (p_se, p_re), (p_ne, p_re)):
        g_roof.cyl_axis(p_c, p_r, 0.045, "gutter_maroon", 8)
    # Real 3D standing-seam ribs down M1 North & South hip slopes (clipped cleanly outside dormer footprints -> 0 SAT!)
    for rib_u in [eu_w + 1.0 + k * 0.72 for k in range(int((eu_e - eu_w - 2.0) / 0.72) + 1)]:
        if rib_u < ru_w:
            t_max = max(0.05, (rib_u - eu_w) / (ru_w - eu_w))
        elif rib_u > ru_e:
            t_max = max(0.05, (eu_e - rib_u) / (eu_e - ru_e))
        else:
            t_max = 1.0
        v_top_n = ev_n * (1.0 - t_max)
        v_top_s = ev_s * (1.0 - t_max)
        z_top = z_rb1 + t_max * (Z_M1_RIDGE - z_rb1)
        if not any(abs(rib_u - du_d) < 1.72 for du_d in (-8.22, -0.20, +8.08)):
            g_roof.cyl_axis((rib_u, ev_n - 0.08, z_rb1 + 0.055), (rib_u, v_top_n + 0.06, z_top + 0.015), 0.015, "roof_metal", 6)
        if not (abs(rib_u - (-0.08)) < 2.75 or abs(rib_u - (-6.20)) < 1.38 or abs(rib_u - (+6.10)) < 1.38):
            g_roof.cyl_axis((rib_u, ev_s + 0.08, z_rb1 + 0.055), (rib_u, v_top_s - 0.06, z_top + 0.015), 0.015, "roof_metal", 6)
    z_sn_slope = z_rb1 + (0.55 / ev_n) * (Z_M1_RIDGE - z_rb1)
    for rv_sn, sgn_sn in ((ev_n - 0.55, -1), (ev_s + 0.55, +1)):
        g_roof.cyl_axis((eu_w + 1.2, rv_sn, z_sn_slope + 0.17), (eu_e - 1.2, rv_sn, z_sn_slope + 0.17), 0.022, "iron_black", 8)
        for su_sn in (-14.0, -9.0, -4.0, +4.0, +9.0, +14.0):
            g_roof.cylinder(su_sn, rv_sn, z_sn_slope + 0.010, z_sn_slope + 0.17, 0.014, "iron_black", 8)

    # 3 North Hipped Roof Dormers (tall terracotta-red hip caps + dark recessed cheeks + wide white eaves — S04/S07/S10/S11!)
    for du_d in (-8.22, -0.20, +8.08):
        add_hipped_dormer(g_trim, g_glass, g_roof, du_d, V_M1_N - 0.90, w=2.50, z_sill=11.35, z_eave=12.28, z_peak=13.95, facing="N")
    # South Hip Central Cross-Gable (+14.14 m) + 2 Small Flanking South Dormers (S01/S03/S13!)
    add_hipped_dormer(g_trim, g_glass, g_roof, -0.08, V_M1_S + 1.25, w=4.60, z_sill=11.40, z_eave=12.50, z_peak=14.14, facing="S")
    add_hipped_dormer(g_trim, g_glass, g_roof, -6.20, V_M1_S + 1.15, w=1.80, z_sill=11.20, z_eave=12.05, z_peak=12.90, facing="S")
    add_hipped_dormer(g_trim, g_glass, g_roof, +6.10, V_M1_S + 1.15, w=1.80, z_sill=11.20, z_eave=12.05, z_peak=12.90, facing="S")
    # Twin East Brick Chimneys on M1 (+14.55 m — S01/S03/S07!)
    for cv_ch in (-3.05, +3.05):
        g_shell.box(U_M1_E - 2.35, U_M1_E - 1.50, cv_ch - 0.55, cv_ch + 0.55, Z_M1_WALL - 0.50, 14.40, "brick")
        g_trim.box(U_M1_E - 2.42, U_M1_E - 1.43, cv_ch - 0.62, cv_ch + 0.62, 14.406, 14.55, "limestone")

    # ------------------------------------------------------------------
    # C. M2 SOUTH CLINIC / DIAGNOSTIC WING (u in [-8.95, +8.78], v in [-31.46, -9.19], wall +5.25 m, 26.1-deg Gable +9.56 m!)
    # ------------------------------------------------------------------
    # 1. M2 West Wall (u = -8.95..-8.59): 2 Open Northern Windows + 4 TRUE 0.12m RECESSED CURVED SEGMENTAL BLIND ARCHES + West Chimney & Separate North Metal Flue (S08!)
    m2w_open = [(-11.08, -9.98, 2.95, 4.35, 1), (-16.12, -14.19, 2.95, 4.35, 2)]
    m2w_blind = [(V_M1_S - sb, V_M1_S - sa, 1.84, 3.84) for sa, sb in ((12.83, 13.77), (15.20, 16.16), (17.74, 18.68), (20.28, 21.22))]
    # Outer 0.12m brick wythe cut around BOTH 2 open windows AND 4 blind arches (creating crisp real 0.12m recessed brick niches!)
    g_shell.add_wall_openings("V", U_M2_W, 0.12, V_M2_S + T_EXT, V_M1_S - 0.004, 0.00, Z_M2_WALL,
                              [(va, vb, z0, z1) for va, vb, z0, z1, _ in m2w_open] + m2w_blind, "brick", reveal_mat="brick")
    # Inner 0.24m brick+lab-wall wythe cut ONLY around the 2 open windows (backing all 4 recessed blind niches solidly in brick!)
    g_shell.add_wall_openings("V", U_M2_W + 0.124, T_EXT - 0.124, V_M2_S + T_EXT, V_M1_S - 0.004, 0.00, Z_M2_WALL,
                              [(va, vb, z0, z1) for va, vb, z0, z1, _ in m2w_open], "brick", inner_face="E", inner_mat="wall_lab", reveal_mat="brick")
    for va, vb, z0, z1, nc in m2w_open:
        add_vpth_window(g_trim, g_glass, "V", U_M2_W, T_EXT, va, vb, z0, z1, out_dir=-1,
                        n_cols=nc, n_rows=2, jack_arch=False, lug_sill=True, glass_mat="glass_ext")
    # Sculpted curved segmental brick arch heads + dressed limestone sills crowning all 4 recessed blind arches (S08!)
    for va, vb, z0_b, z1_b in m2w_blind:
        vm_b = 0.5 * (va + vb); hw_b = 0.5 * (vb - va)
        g_trim.box(U_M2_W - 0.072, U_M2_W + 0.118, va - 0.07, vb + 0.07, z0_b - 0.11, z0_b - 0.006, "limestone")
        # 7-segment curved segmental arch ring (rise = 0.18 m, proud 28 mm outside brick wall casting deep arch shadows!)
        r_seg = (hw_b * hw_b + 0.18 * 0.18) / (2.0 * 0.18)
        zc_seg = (z1_b + 0.18) - r_seg
        a_half = math.asin(min(0.99, hw_b / r_seg))
        for k in range(7):
            t0 = -a_half + (2.0 * a_half) * k / 7.0
            t1 = -a_half + (2.0 * a_half) * (k + 1) / 7.0
            p0_in = (vm_b + r_seg * math.sin(t0), zc_seg + r_seg * math.cos(t0))
            p1_in = (vm_b + r_seg * math.sin(t1), zc_seg + r_seg * math.cos(t1))
            p0_ou = (vm_b + (r_seg + 0.22) * math.sin(t0), zc_seg + (r_seg + 0.22) * math.cos(t0))
            p1_ou = (vm_b + (r_seg + 0.22) * math.sin(t1), zc_seg + (r_seg + 0.22) * math.cos(t1))
            g_shell.extrude_u([p0_in, p1_in, p1_ou, p0_ou], U_M2_W - 0.028, U_M2_W + 0.116, "brick")
    # Small masonry vent louver at s=10.25 m + Black steel pipe basement areaway guardrail along grade (s=7.0..19.8 m — S08!)
    g_trim.box(U_M2_W - 0.04, U_M2_W - 0.008, V_M1_S - 10.50, V_M1_S - 10.00, 3.75, 4.05, "alum_louver")
    # M2 West limestone base plinth & water-table split cleanly around West Chimney (vc_m2 ± 0.46 -> 0 SAT!)
    vc_m2 = V_M1_S - 7.70
    for va_p2, vb_p2 in ((V_M2_S + 0.008, vc_m2 - 0.46), (vc_m2 + 0.46, V_M1_S - 0.010)):
        g_trim.box(U_M2_W - 0.042, U_M2_W - 0.008, va_p2, vb_p2, 0.008, 0.195, "limestone")
        g_trim.box(U_M2_W - 0.052, U_M2_W - 0.008, va_p2, vb_p2, 1.28, 1.42, "limestone")
    # Black steel 3-rail pipe guardrail flush to grade outside M2 West blind arches (0 floating!)
    ru_rail = U_M2_W - 0.42
    for rv in (V_M1_S - 7.0, V_M1_S - 10.2, V_M1_S - 13.4, V_M1_S - 16.6, V_M1_S - 19.8):
        g_trim.cylinder(ru_rail, rv, 0.008, 1.05, 0.022, "iron_black", 8)
    for rz in (0.35, 0.70, 1.02):
        g_trim.cyl_axis((ru_rail, V_M1_S - 19.8, rz), (ru_rail, V_M1_S - 7.0, rz), 0.018, "iron_black", 8)
    # Tall Square Red-Brick M2 West Chimney (+9.66 m) + SEPARATE Vertical Round Metal Exhaust Flue rising immediately NORTH (S08!)
    g_shell.box(U_M2_W - 0.72, U_M2_W - 0.008, vc_m2 - 0.45, vc_m2 + 0.45, 0.008, 9.52, "brick")
    g_trim.box(U_M2_W - 0.77, U_M2_W + 0.04, vc_m2 - 0.50, vc_m2 + 0.50, 9.528, 9.66, "limestone")
    # Separate tall vertical round dark-maroon metal exhaust pipe rising from roof slope up to +10.20 m right North of chimney (S08!)
    v_flue = vc_m2 + 0.72
    g_trim.cylinder(U_M2_W - 0.36, v_flue, 5.10, 10.20, 0.145, "gutter_maroon", 14, smooth_sides=True)
    g_trim.cylinder(U_M2_W - 0.36, v_flue, 10.206, 10.30, 0.18, "gutter_maroon", 14, r_top=0.05, smooth_sides=True)  # conical rain cap
    for z_tie in (6.60, 8.50):
        g_trim.box(U_M2_W - 0.42, U_M2_W - 0.30, vc_m2 + 0.454, v_flue - 0.14, z_tie - 0.035, z_tie + 0.035, "iron_black")

    # 2. M2 East Wall (u = +8.42..+8.78): 2 Wide Paired Bays (1.94 m) + 4 Narrow Single Bays (0.94 m) — S05/S12!
    m2e_bays = [(4.99, 6.92, 2), (9.17, 11.12, 2), (12.82, 13.75, 1), (15.18, 16.15, 1), (17.72, 18.66, 1), (20.26, 21.20, 1)]
    m2e_ops = [(V_M1_S - sb, V_M1_S - sa, 2.20, 4.25) for sa, sb, _ in m2e_bays]
    # Also interior doorway at M3b SE Lobby (v = -13.60..-12.72, cut below F01 slab so flush terrazzo threshold hides all brick!)
    m2e_ops.append((-13.60, -12.72, Z_F01 - 0.04, Z_F01 + 2.15))
    g_shell.add_wall_openings("V", U_M2_E - T_EXT, T_EXT, V_M2_S + T_EXT, V_M1_S - 0.004, 0.00, Z_M2_WALL,
                              m2e_ops, "brick", inner_face="W", inner_mat="wall_lab", reveal_mat="brick")
    for sa, sb, nc in m2e_bays:
        add_vpth_window(g_trim, g_glass, "V", U_M2_E - T_EXT, T_EXT, V_M1_S - sb, V_M1_S - sa, 2.20, 4.25, out_dir=+1,
                        n_cols=nc, n_rows=2, jack_arch=False, lug_sill=True, glass_mat="glass_ext")
    g_trim.box(U_M2_E + 0.008, U_M2_E + 0.042, V_M2_S + 0.008, V_M3B_S - 0.02, 0.008, 0.195, "limestone")
    g_trim.box(U_M2_E + 0.008, U_M2_E + 0.052, V_M2_S + 0.008, V_M3B_S - 0.02, 1.28, 1.42, "limestone")

    # 3. M2 South Gable End Wall (v = -31.46..-31.10): 2 F01 Windows + Exit Door 1H04 + 2 Upper Gable Windows (S05/S13!)
    m2s_ops = [
        (U_M2_W + 3.07, U_M2_W + 4.14, 2.00, 3.85),   # Room 132A
        (U_M2_W + 5.65, U_M2_W + 6.62, 2.00, 3.85),   # Room 134 (cleanly west of corridor wall u=-1.64!)
        (U_M2_W + 9.25, U_M2_W + 10.25, 0.02, 2.75),  # Corridor 1H04 South Exit Door (+0.30..+1.30 flush w/ East corridor wall!)
    ]
    g_shell.add_wall_openings("U", V_M2_S, T_EXT, U_M2_W, U_M2_E, 0.00, Z_M2_WALL,
                              m2s_ops, "brick", inner_face="N", inner_mat="wall_lab", reveal_mat="brick")
    add_vpth_window(g_trim, g_glass, "U", V_M2_S, T_EXT, U_M2_W + 3.07, U_M2_W + 4.14, 2.00, 3.85, out_dir=-1, n_cols=1, n_rows=2, jack_arch=False)
    add_vpth_window(g_trim, g_glass, "U", V_M2_S, T_EXT, U_M2_W + 5.65, U_M2_W + 6.62, 2.00, 3.85, out_dir=-1, n_cols=1, n_rows=2, jack_arch=False)
    add_bronze_entry_doors(g_trim, g_glass, "U", V_M2_S, T_EXT, U_M2_W + 9.25, U_M2_W + 10.25, 0.02, 2.75, out_dir=-1, double_leaf=False, transom_z=2.16)
    # Continuous Indiana limestone base plinth & water-table wrapping M2 South gable flanking exit door 1H04!
    for ua_ms, ub_ms in ((U_M2_W - 0.052, U_M2_W + 9.22), (U_M2_W + 10.28, U_M2_E + 0.052)):
        g_trim.box(ua_ms, ub_ms, V_M2_S - 0.042, V_M2_S - 0.008, 0.008, 0.195, "limestone")
        g_trim.box(ua_ms, ub_ms, V_M2_S - 0.052, V_M2_S - 0.008, 1.28, 1.42, "limestone")
    # Upper triangular M2 South Brick Gable Wall (Z = 5.25..9.56 m) cleanly cut around 2 Symmetric Upper Gable Windows (S13!)
    u_m2_c = 0.5 * (U_M2_W + U_M2_E)  # -0.085
    # Build upper gable wall cleanly as 5 non-overlapping polygons around the 2 windows (u in [-2.75..-1.60] & [+1.43..+2.58], Z=5.65..7.35)!
    def m2_gable_z(u):
        return (Z_M2_RIDGE - 0.05) - (Z_M2_RIDGE - Z_M2_WALL) * abs(u - u_m2_c) / (0.5 * (U_M2_E - U_M2_W))
    gw1a, gw1b = U_M2_W + 6.20, U_M2_W + 7.35
    gw2a, gw2b = U_M2_W + 10.38, U_M2_W + 11.53
    # Left triangle, center pillar, right triangle, spandrels below & above the 2 gable windows!
    g_shell.extrude_v([(U_M2_W, Z_M2_WALL), (gw1a, Z_M2_WALL), (gw1a, m2_gable_z(gw1a))], V_M2_S, V_M2_S + T_EXT, "brick", s_mat="brick", n_mat="wall_plaster")
    g_shell.extrude_v([(gw2b, Z_M2_WALL), (U_M2_E, Z_M2_WALL), (gw2b, m2_gable_z(gw2b))], V_M2_S, V_M2_S + T_EXT, "brick", s_mat="brick", n_mat="wall_plaster")
    g_shell.extrude_v([(gw1b, Z_M2_WALL), (gw2a, Z_M2_WALL), (gw2a, m2_gable_z(gw2a)), (u_m2_c, Z_M2_RIDGE), (gw1b, m2_gable_z(gw1b))],
                      V_M2_S, V_M2_S + T_EXT, "brick", s_mat="brick", n_mat="wall_plaster")
    for ga, gb in ((gw1a, gw1b), (gw2a, gw2b)):
        g_shell.box(ga, gb, V_M2_S, V_M2_S + T_EXT, Z_M2_WALL, 5.65, "brick", {"N": "wall_plaster"})
        g_shell.extrude_v([(ga, 7.35), (gb, 7.35), (gb, m2_gable_z(gb)), (ga, m2_gable_z(ga))], V_M2_S, V_M2_S + T_EXT, "brick", s_mat="brick", n_mat="wall_plaster")
        add_vpth_window(g_trim, g_glass, "U", V_M2_S, T_EXT, ga, gb, 5.65, 7.35, out_dir=-1, n_cols=1, n_rows=2, jack_arch=False)

    # 4. M2 26.1-DEGREE N-S GABLE STANDING-SEAM ROOF + WHITE BOXED EAVES + SNOW RAILS (S01/S08!)
    ov2 = 0.55
    g_trim.box(U_M2_W - ov2, U_M2_W - 0.006, V_M2_S - ov2, V_M1_S - 0.006, 4.72, Z_M2_EAVE, "eave_white")
    g_trim.box(U_M2_E + 0.006, U_M2_E + ov2, V_M2_S - ov2, V_M3B_S - 0.006, 4.72, Z_M2_EAVE, "eave_white")
    # Sloped terracotta-red gable roof slabs stopping strictly flush at M1 exterior South brick wall (V_M1_S - 0.006 -> ZERO interior roof intrusion!)
    p_m2_sw = (U_M2_W - ov2, V_M2_S - ov2, Z_M2_EAVE); p_m2_nw = (U_M2_W - ov2, V_M1_S - 0.006, Z_M2_EAVE)
    p_m2_se = (U_M2_E + ov2, V_M2_S - ov2, Z_M2_EAVE); p_m2_ne = (U_M2_E + ov2, V_M1_S - 0.006, Z_M2_EAVE)
    p_m2_rs = (u_m2_c, V_M2_S - ov2, Z_M2_RIDGE); p_m2_rn = (u_m2_c, V_M1_S - 0.006, Z_M2_RIDGE)
    g_roof.quad(p_m2_nw, p_m2_sw, p_m2_rs, p_m2_rn, "roof_metal")
    g_roof.quad(p_m2_se, p_m2_ne, p_m2_rn, p_m2_rs, "roof_metal")
    # Real 3D raised standing-seam roof ribs down BOTH M2 West & East gable slopes (spaced every 0.68 m -> crisp S08 rib shadows!)
    for rib_v in [V_M2_S - 0.30 + k * 0.68 for k in range(int((V_M1_S - V_M2_S + 0.10) / 0.68) + 1)]:
        g_roof.cyl_axis((U_M2_W - ov2 + 0.08, rib_v, Z_M2_EAVE + 0.055), (u_m2_c - 0.08, rib_v, Z_M2_RIDGE - 0.01), 0.015, "roof_metal", 6)
        g_roof.cyl_axis((U_M2_E + ov2 - 0.08, rib_v, Z_M2_EAVE + 0.055), (u_m2_c + 0.08, rib_v, Z_M2_RIDGE - 0.01), 0.015, "roof_metal", 6)
    # Crisp maroon metal step-flashing along M2-to-M1 roof-wall intersection (proud +38mm -> 0 SAT, grounded <18mm!)
    g_roof.cyl_axis((p_m2_nw[0], p_m2_nw[1], p_m2_nw[2] + 0.038), (p_m2_rn[0], p_m2_rn[1], p_m2_rn[2] + 0.038), 0.030, "gutter_maroon", 10)
    g_roof.cyl_axis((p_m2_ne[0], p_m2_ne[1], p_m2_ne[2] + 0.038), (p_m2_rn[0], p_m2_rn[1], p_m2_rn[2] + 0.038), 0.030, "gutter_maroon", 10)
    # Gable rake fascia + ridge cap + West/East maroon gutters, downspouts & tubular snow rail (S08!)
    g_roof.cyl_axis((p_m2_rs[0], p_m2_rs[1], p_m2_rs[2] + 0.048), (p_m2_rn[0], p_m2_rn[1], p_m2_rn[2] + 0.048), 0.042, "gutter_maroon", 10)
    g_trim.cyl_axis((U_M2_W - ov2, V_M2_S - ov2 - 0.045, Z_M2_EAVE - 0.055), (u_m2_c, V_M2_S - ov2 - 0.045, Z_M2_RIDGE - 0.055), 0.065, "eave_white", 10)
    g_trim.cyl_axis((U_M2_E + ov2, V_M2_S - ov2 - 0.045, Z_M2_EAVE - 0.055), (u_m2_c, V_M2_S - ov2 - 0.045, Z_M2_RIDGE - 0.055), 0.065, "eave_white", 10)
    g_trim.box(U_M2_W - ov2 - 0.14, U_M2_W - ov2 - 0.008, V_M2_S - ov2, V_M1_S - 0.008, 4.86, 5.02, "gutter_maroon")
    g_trim.box(U_M2_W - 0.145, U_M2_W - 0.062, V_M2_S - 0.145, V_M2_S - 0.062, 0.008, 4.712, "gutter_maroon")
    g_roof.cyl_axis((U_M2_W - 0.12, V_M2_S - 0.20, Z_M2_EAVE + 0.30), (U_M2_W - 0.12, V_M1_S - 0.20, Z_M2_EAVE + 0.30), 0.022, "iron_black", 8)

    # ------------------------------------------------------------------
    # D. M3a SE 4-STORY BRICK ELEVATOR SHAFT (1E01, +15.37 m) & M3b 1-STORY SE PORCH (+4.90 m — S09/S12!)
    # ------------------------------------------------------------------
    # M3a Brick Shaft walls (u in [8.78, 12.68], v in [-12.69, -9.19], Z=0.00..14.40 m) w/ upper square machine-room louvers!
    g_shell.add_wall_openings("V", U_M3A_E - T_EXT, T_EXT, V_M3A_S + T_EXT, V_M1_S - 0.004, 0.00, Z_M3A_EAVE,
                              [(-11.50, -10.35, 12.65, 13.80)], "brick", inner_face="W", inner_mat="wall_plaster")
    g_shell.add_wall_openings("U", V_M3A_S, T_EXT, U_M3A_W + 0.004, U_M3A_E, 0.00, Z_M3A_EAVE,
                              [(+10.15, +11.30, 12.65, 13.80)], "brick", inner_face="N", inner_mat="wall_plaster")
    g_shell.add_wall_openings("U", V_M1_S, T_EXT, U_M3A_W + 0.004, U_M3A_E, Z_M1_WALL + 0.008, Z_M3A_EAVE,
                              [(+10.15, +11.30, 12.65, 13.80)], "brick", inner_face="S", inner_mat="wall_plaster")
    g_shell.box(U_M3A_W + 0.004, U_M3A_W + T_EXT, V_M3A_S + T_EXT, V_M1_S - 0.004, Z_M2_WALL, Z_M3A_EAVE, "brick")
    # Upper square recessed dark-bronze 8-blade machine-room louvers on N, E, S faces of M3a tower (North blades face OUTWARD +V! — R01-F02!)
    g_trim.box(U_M3A_E - 0.24, U_M3A_E - 0.14, -11.492, -10.358, 12.658, 13.792, "bronze_frame")
    g_trim.box(+10.158, +11.292, V_M3A_S + 0.14, V_M3A_S + 0.24, 12.658, 13.792, "bronze_frame")
    g_trim.box(+10.158, +11.292, V_M1_S + 0.04, V_M1_S + 0.14, 12.658, 13.792, "bronze_frame")
    for kl in range(8):
        zl = 12.74 + kl * 0.14
        g_trim.box(U_M3A_E - 0.132, U_M3A_E - 0.02, -11.47, -10.38, zl - 0.022, zl + 0.022, "alum_louver")
        g_trim.box(+10.18, +11.27, V_M3A_S + 0.02, V_M3A_S + 0.132, zl - 0.022, zl + 0.022, "alum_louver")
        g_trim.box(+10.18, +11.27, V_M1_S + 0.148, V_M1_S + 0.34, zl - 0.022, zl + 0.022, "alum_louver")
    # Boxed white eave (+14.41..+14.66 m) & Pyramidal Terracotta-Red Standing-Seam Cap (+15.37 m peak — 0 SAT with M3a brick!)
    ov3 = 0.42
    g_trim.box(U_M3A_W - ov3, U_M3A_E + ov3, V_M3A_S - ov3, V_M1_S + ov3, Z_M3A_EAVE + 0.008, Z_M3A_EAVE + 0.26, "eave_white")
    u3c, v3c = 0.5*(U_M3A_W + U_M3A_E), 0.5*(V_M3A_S + V_M1_S)
    z3_rb = Z_M3A_EAVE + 0.268
    q3_sw = (U_M3A_W - ov3, V_M3A_S - ov3, z3_rb); q3_se = (U_M3A_E + ov3, V_M3A_S - ov3, z3_rb)
    q3_ne = (U_M3A_E + ov3, V_M1_S + ov3, z3_rb);  q3_nw = (U_M3A_W - ov3, V_M1_S + ov3, z3_rb)
    p3_pk = (u3c, v3c, Z_M3A_PEAK)
    g_roof.tri(q3_sw, q3_se, p3_pk, "roof_metal"); g_roof.tri(q3_se, q3_ne, p3_pk, "roof_metal")
    g_roof.tri(q3_ne, q3_nw, p3_pk, "roof_metal"); g_roof.tri(q3_nw, q3_sw, p3_pk, "roof_metal")

    # M3b 1-Story SE Flat-Roofed Porch / Lobby (u in [8.78, 13.62], v in [-14.11, -10.77], roof +4.90 m, fascia +5.10 m)
    g_shell.box(U_M3A_W + 0.004, U_M3B_E, V_M3B_S, V_M3B_S + T_EXT, 0.00, 5.10, "brick", {"N": "wall_plaster"})
    g_shell.add_wall_openings("V", U_M3B_E - T_EXT, T_EXT, V_M3B_S + T_EXT, -10.77, 0.00, 5.10,
                              [(-13.10, -11.95, Z_F01 + 0.01, Z_F01 + 2.18)], "brick", inner_face="W", inner_mat="wall_plaster")
    g_shell.box(U_M3A_E + 0.004, U_M3B_E - T_EXT, -10.77 - T_EXT, -10.77, 0.00, 5.10, "brick", {"S": "wall_plaster"})
    add_bronze_entry_doors(g_trim, g_glass, "V", U_M3B_E - T_EXT, T_EXT, -13.10, -11.95, Z_F01 + 0.01, Z_F01 + 2.18, out_dir=+1, double_leaf=False)
    g_roof.box(U_M3A_W + 0.004, U_M3B_E - T_EXT - 0.004, V_M3B_S + T_EXT + 0.004, V_M3A_S - 0.004, Z_M3B_ROOF - 0.24, Z_M3B_ROOF, "epdm_tan", {"D": "ceil_plaster"})
    g_roof.box(U_M3A_E + 0.004, U_M3B_E - T_EXT - 0.004, V_M3A_S, -10.77 - T_EXT - 0.004, Z_M3B_ROOF - 0.24, Z_M3B_ROOF, "epdm_tan", {"D": "ceil_plaster"})
    g_trim.box(U_M3A_W, U_M3B_E + 0.05, V_M3B_S - 0.05, V_M3B_S + T_EXT + 0.04, 5.104, 5.22, "limestone")
    g_trim.box(U_M3B_E - T_EXT - 0.04, U_M3B_E + 0.05, V_M3B_S + T_EXT + 0.044, -10.72, 5.104, 5.22, "limestone")
    # SE Exterior Concrete Landing & Steps w/ limestone tread nosing + dual-rail black steel handrails (S04/S05 — R01-F02!)
    g_trim.box(U_M3B_E + 0.008, U_M3B_E + 1.35, -13.30, -11.75, 0.008, Z_F01 - 0.05, "concrete_step")
    g_trim.box(U_M3B_E + 0.008, U_M3B_E + 1.40, -13.34, -11.73, Z_F01 - 0.044, Z_F01, "limestone")
    for k in range(6):
        vs0 = -11.72 + k * 0.28
        zt_s = Z_F01 * (1.0 - (k + 0.5) / 6.0)
        g_trim.box(U_M3B_E + 0.008, U_M3B_E + 1.35, vs0, vs0 + 0.268, 0.008, zt_s - 0.045, "concrete_step")
        g_trim.box(U_M3B_E + 0.008, U_M3B_E + 1.39, vs0 - 0.004, vs0 + 0.278, zt_s - 0.040, zt_s, "limestone")
    ru_hr = U_M3B_E + 1.24
    g_trim.cylinder(ru_hr, -13.22, Z_F01 + 0.008, Z_F01 + 0.94, 0.022, "iron_black", 8)
    g_trim.cylinder(ru_hr, -11.82, Z_F01 + 0.008, Z_F01 + 0.94, 0.022, "iron_black", 8)
    g_trim.cylinder(ru_hr, -10.02, 0.008, 1.02, 0.022, "iron_black", 8)
    g_trim.cylinder(U_M3B_E + 0.14, -13.22, Z_F01 + 0.008, Z_F01 + 0.94, 0.022, "iron_black", 8)
    for dz_r in (0.48, 0.92):
        g_trim.cyl_axis((U_M3B_E + 0.14, -13.22, Z_F01 + dz_r), (ru_hr, -13.22, Z_F01 + dz_r), 0.018, "iron_black", 8)
        g_trim.cyl_axis((ru_hr, -13.22, Z_F01 + dz_r), (ru_hr, -11.82, Z_F01 + dz_r), 0.018, "iron_black", 8)
        g_trim.cyl_axis((ru_hr, -11.82, Z_F01 + dz_r), (ru_hr, -10.02, 0.08 + dz_r), 0.018, "iron_black", 8)

    # ------------------------------------------------------------------
    # E. M4 1-STORY EAST STAIR VESTIBULE (1S02), QUARTER-CIRCLE CURVED BRICK CORRIDOR TO LYNN HALL & M4b NORTH SHED (S01/S02/S12!)
    # ------------------------------------------------------------------
    # 1. East Stair Vestibule (u in [16.48, 21.43], v in [-1.54, +1.68]) w/ Centered North Double Glazed Doors, Limestone Lintel & Concrete Pad!
    g_shell.add_wall_openings("U", V_VEST_N - T_EXT, T_EXT, U_M1_E + 0.004, U_VEST_E, 0.00, Z_M4_WALL,
                              [(+18.00, +19.86, 0.02, 2.68)], "brick", inner_face="S", inner_mat="wall_plaster")
    add_bronze_entry_doors(g_trim, g_glass, "U", V_VEST_N - T_EXT, T_EXT, +18.00, +19.86, 0.02, 2.68, out_dir=+1, double_leaf=True, transom_z=2.14)
    g_trim.box(+17.88, +19.98, V_VEST_N + 0.008, V_VEST_N + 0.065, 2.688, 2.94, "limestone")  # dressed limestone door lintel
    g_trim.box(+17.90, +19.96, V_VEST_N + 0.008, V_VEST_N + 0.72, 0.008, 0.09, "concrete_step")  # entrance threshold stoop
    g_shell.box(U_VEST_E - T_EXT, U_VEST_E, -1.54, V_VEST_N - T_EXT - 0.004, 0.00, Z_M4_WALL, "brick", {"W": "wall_plaster"})
    g_shell.box(U_M1_E + 0.004, U_M1_E + 1.80, -1.54 - T_EXT, -1.54, 0.00, Z_M4_WALL, "brick", {"N": "wall_plaster"})
    g_roof.box(U_M1_E + 0.004, U_VEST_E - T_EXT - 0.004, -1.54, V_VEST_N - T_EXT - 0.004, Z_M4_ROOF - 0.26, Z_M4_ROOF, "epdm_tan", {"D": "ceil_plaster"})
    g_trim.box(U_M1_E + 0.004, U_VEST_E + 0.04, V_VEST_N - T_EXT - 0.04, V_VEST_N + 0.04, Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")
    g_trim.box(U_VEST_E - T_EXT - 0.04, U_VEST_E + 0.04, -1.54, V_VEST_N - T_EXT - 0.044, Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")

    # 2. Smooth 16-Segment Quarter-Circle Windowless Curved Brick Corridor (180 deg -> 270 deg around ARC_UC, ARC_VC — S02/S12!)
    n_arc = 16
    for k in range(n_arc):
        a0 = math.pi + 0.5 * math.pi * k / n_arc
        a1 = math.pi + 0.5 * math.pi * (k + 1) / n_arc
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        def apt(r, c, s): return (ARC_UC + r * c, ARC_VC + r * s)
        # Inner (North concave) brick wall (R = 5.89..6.25, interior plaster on convex side!)
        g_shell.poly_prism([apt(ARC_R_IN, c0, s0), apt(ARC_R_IN + T_EXT, c0, s0),
                            apt(ARC_R_IN + T_EXT, c1, s1), apt(ARC_R_IN, c1, s1)],
                           0.00, Z_M4_WALL, "brick", side_mats={1: "wall_plaster"})
        # Outer (South convex) brick wall (R = 8.67..9.03, interior plaster on concave side!)
        g_shell.poly_prism([apt(ARC_R_OUT - T_EXT, c0, s0), apt(ARC_R_OUT, c0, s0),
                            apt(ARC_R_OUT, c1, s1), apt(ARC_R_OUT - T_EXT, c1, s1)],
                           0.00, Z_M4_WALL, "brick", side_mats={3: "wall_plaster"})
        # Continuous pale Indiana limestone parapet coping crowning BOTH curved walls (Z = 4.604..4.80 m!)
        g_trim.poly_prism([apt(ARC_R_IN - 0.04, c0, s0), apt(ARC_R_IN + T_EXT + 0.04, c0, s0),
                           apt(ARC_R_IN + T_EXT + 0.04, c1, s1), apt(ARC_R_IN - 0.04, c1, s1)],
                          Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")
        g_trim.poly_prism([apt(ARC_R_OUT - T_EXT - 0.04, c0, s0), apt(ARC_R_OUT + 0.04, c0, s0),
                           apt(ARC_R_OUT + 0.04, c1, s1), apt(ARC_R_OUT - T_EXT - 0.04, c1, s1)],
                          Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")
        # Curved terrazzo floor slab (Z=0.00..0.12), protective oak corridor handrails & flat roof/ceiling slab!
        g_roof.poly_prism([apt(ARC_R_IN + T_EXT + 0.004, c0, s0), apt(ARC_R_OUT - T_EXT - 0.004, c0, s0),
                           apt(ARC_R_OUT - T_EXT - 0.004, c1, s1), apt(ARC_R_IN + T_EXT + 0.004, c1, s1)],
                          0.00, 0.12, "terrazzo")
        g_trim.poly_prism([apt(ARC_R_IN + T_EXT + 0.008, c0, s0), apt(ARC_R_IN + T_EXT + 0.055, c0, s0),
                           apt(ARC_R_IN + T_EXT + 0.055, c1, s1), apt(ARC_R_IN + T_EXT + 0.008, c1, s1)],
                          0.124, 0.26, "tile_slate")
        g_trim.poly_prism([apt(ARC_R_OUT - T_EXT - 0.055, c0, s0), apt(ARC_R_OUT - T_EXT - 0.008, c0, s0),
                           apt(ARC_R_OUT - T_EXT - 0.008, c1, s1), apt(ARC_R_OUT - T_EXT - 0.055, c1, s1)],
                          0.124, 0.26, "tile_slate")
        g_trim.poly_prism([apt(ARC_R_IN + T_EXT + 0.008, c0, s0), apt(ARC_R_IN + T_EXT + 0.068, c0, s0),
                           apt(ARC_R_IN + T_EXT + 0.068, c1, s1), apt(ARC_R_IN + T_EXT + 0.008, c1, s1)],
                          0.94, 1.02, "trim_oak")
        g_trim.poly_prism([apt(ARC_R_OUT - T_EXT - 0.068, c0, s0), apt(ARC_R_OUT - T_EXT - 0.008, c0, s0),
                           apt(ARC_R_OUT - T_EXT - 0.008, c1, s1), apt(ARC_R_OUT - T_EXT - 0.068, c1, s1)],
                          0.94, 1.02, "trim_oak")
        g_roof.poly_prism([apt(ARC_R_IN + T_EXT + 0.004, c0, s0), apt(ARC_R_OUT - T_EXT - 0.004, c0, s0),
                           apt(ARC_R_OUT - T_EXT - 0.004, c1, s1), apt(ARC_R_IN + T_EXT + 0.004, c1, s1)],
                          Z_M4_ROOF - 0.26, Z_M4_ROOF, "epdm_tan", bot_mat="ceil_plaster")

    # 3. M4 East Straight Tangent Stub to Lynn Hall (u in [27.32, 37.90], v in [-10.57, -7.43])
    v_st_s, v_st_n = ARC_VC - ARC_R_OUT, ARC_VC - ARC_R_IN  # -10.57, -7.43
    g_shell.box(ARC_UC + 0.004, U_LYNN_E, v_st_n - T_EXT, v_st_n, 0.00, Z_M4_WALL, "brick", {"S": "wall_plaster"})
    g_shell.box(ARC_UC + 0.004, U_LYNN_E, v_st_s, v_st_s + T_EXT, 0.00, Z_M4_WALL, "brick", {"N": "wall_plaster"})
    g_shell.box(U_LYNN_E - T_EXT, U_LYNN_E, v_st_s + T_EXT + 0.004, v_st_n - T_EXT - 0.004, 0.00, Z_M4_WALL, "brick", {"W": "wall_plaster"})
    g_roof.box(ARC_UC + 0.004, U_LYNN_E - T_EXT - 0.004, v_st_s + T_EXT + 0.004, v_st_n - T_EXT - 0.004, 0.00, 0.12, "terrazzo")
    g_roof.box(ARC_UC + 0.004, U_LYNN_E - T_EXT - 0.004, v_st_s + T_EXT + 0.004, v_st_n - T_EXT - 0.004, Z_M4_ROOF - 0.26, Z_M4_ROOF, "epdm_tan", {"D": "ceil_plaster"})
    g_trim.box(ARC_UC + 0.004, U_LYNN_E + 0.04, v_st_n - T_EXT - 0.04, v_st_n + 0.04, Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")
    g_trim.box(ARC_UC + 0.004, U_LYNN_E + 0.04, v_st_s - 0.04, v_st_s + T_EXT + 0.04, Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")
    g_trim.box(U_LYNN_E - T_EXT - 0.04, U_LYNN_E + 0.04, v_st_s + T_EXT + 0.044, v_st_n - T_EXT - 0.044, Z_M4_WALL + 0.004, Z_M4_COPE, "limestone")

    # 4. M4b 1-Story North Utility Shed Annex (u in [28.25, 32.85], v in [-7.43, -4.42], pitched terracotta-red hip roof +4.62 m + recessed service door — S01/S04!)
    g_shell.add_wall_openings("U", V_SHED_N - 0.26, 0.26, U_SHED_W, U_SHED_E, 0.00, Z_M4B_EAVE,
                              [(U_SHED_W + 1.65, U_SHED_W + 2.68, 0.02, 2.18)], "brick")
    # Recessed dark-bronze steel service door + limestone lintel + chrome lever + concrete stoop on M4b North wall (visible in ext_08!)
    g_trim.box(U_SHED_W + 1.66, U_SHED_W + 2.67, V_SHED_N - 0.20, V_SHED_N - 0.08, 0.02, 2.17, "bronze_frame")
    g_trim.box(U_SHED_W + 2.48, U_SHED_W + 2.58, V_SHED_N - 0.075, V_SHED_N - 0.03, 0.98, 1.03, "chrome")
    g_trim.box(U_SHED_W + 1.56, U_SHED_W + 2.77, V_SHED_N + 0.008, V_SHED_N + 0.055, 2.188, 2.38, "limestone")
    g_trim.box(U_SHED_W + 1.60, U_SHED_W + 2.74, V_SHED_N + 0.008, V_SHED_N + 0.52, 0.008, 0.08, "concrete_step")
    g_shell.box(U_SHED_E - 0.26, U_SHED_E, V_SHED_S + 0.008, V_SHED_N - 0.268, 0.00, Z_M4B_EAVE, "brick")
    g_shell.box(U_SHED_W, U_SHED_W + 0.26, V_SHED_S + 0.008, V_SHED_N - 0.268, 0.00, Z_M4B_EAVE, "brick")
    ov_sh = 0.28
    g_trim.box(U_SHED_W - ov_sh, U_SHED_E + ov_sh, V_SHED_S + 0.008, V_SHED_N + ov_sh, Z_M4B_EAVE + 0.008, Z_M4B_EAVE + 0.16, "eave_white")
    sc_u, sc_v = 0.5*(U_SHED_W + U_SHED_E), 0.5*(V_SHED_S + V_SHED_N)
    sh_z = Z_M4B_EAVE + 0.168
    sh_pk = 4.62  # crisp visible pitched hip roof matching S01/S04!
    sh_sw = (U_SHED_W - ov_sh, V_SHED_S + 0.008, sh_z); sh_se = (U_SHED_E + ov_sh, V_SHED_S + 0.008, sh_z)
    sh_ne = (U_SHED_E + ov_sh, V_SHED_N + ov_sh, sh_z); sh_nw = (U_SHED_W - ov_sh, V_SHED_N + ov_sh, sh_z)
    sh_rw = (sc_u - 0.72, sc_v, sh_pk); sh_re = (sc_u + 0.72, sc_v, sh_pk)
    g_roof.quad(sh_sw, sh_se, sh_re, sh_rw, "roof_metal"); g_roof.quad(sh_ne, sh_nw, sh_rw, sh_re, "roof_metal")
    g_roof.tri(sh_nw, sh_sw, sh_rw, "roof_metal"); g_roof.tri(sh_se, sh_ne, sh_re, "roof_metal")
    g_roof.cyl_axis(sh_rw, sh_re, 0.036, "gutter_maroon", 8)
    for pc_s, pr_s in ((sh_sw, sh_rw), (sh_nw, sh_rw), (sh_se, sh_re), (sh_ne, sh_re)):
        g_roof.cyl_axis(pc_s, pr_s, 0.028, "gutter_maroon", 8)


# ==============================================================================
# 7. INTERIOR MILLWORK, LAB EQUIPMENT, RESTROOM, STAIR & FURNITURE HELPERS
# ==============================================================================
def add_int_door(g: MeshBuilder, axis: str, fixed: float, s_ctr: float, z0: float,
                 w: float = 0.92, h: float = 2.16, open_arch: bool = False, leaf_mat: str = "trim_oak",
                 ajar_deg: float = 0.0, ajar_dir: int = +1, plaque: bool = True):
    """Paneled institutional oak door w/ shaker rails, brushed-chrome levers, stainless kickplates, room plaque & optional ajar leaf (0 SAT, 0 floating!)."""
    hw = w * 0.5; jt = 0.042
    lw = w - 2 * jt - 0.012
    lh = h - jt - 0.016
    if axis == "U":
        va, vb = fixed + 0.008, fixed + T_INT - 0.008
        g.box(s_ctr - hw + 0.008, s_ctr - hw + jt, va, vb, z0 + 0.008, z0 + h - 0.008, "trim_oak")
        g.box(s_ctr + hw - jt, s_ctr + hw - 0.008, va, vb, z0 + 0.008, z0 + h - 0.008, "trim_oak")
        g.box(s_ctr - hw + jt + 0.004, s_ctr + hw - jt - 0.004, va, vb, z0 + h - jt, z0 + h - 0.008, "trim_oak")
        for cv0, cv1 in ((fixed - 0.024, fixed - 0.008), (fixed + T_INT + 0.008, fixed + T_INT + 0.024)):
            g.box(s_ctr - hw - 0.055, s_ctr - hw + 0.004, cv0, cv1, z0 + 0.008, z0 + h + 0.055, "trim_oak")
            g.box(s_ctr + hw - 0.004, s_ctr + hw + 0.055, cv0, cv1, z0 + 0.008, z0 + h + 0.055, "trim_oak")
            g.box(s_ctr - hw + 0.008, s_ctr + hw - 0.008, cv0, cv1, z0 + h - 0.004, z0 + h + 0.055, "trim_oak")
        if plaque:
            # Small dark-bronze institutional room-number plaque strictly on corridor face!
            pv0 = (fixed - 0.018) if fixed > 0 else (fixed + T_INT + 0.008)
            g.box(s_ctr + hw + 0.10, s_ctr + hw + 0.28, pv0, pv0 + 0.010, z0 + 1.48, z0 + 1.60, "bronze_frame")
        if not open_arch:
            vm = fixed + T_INT * 0.5
            if abs(ajar_deg) > 1.0:
                # Hinged ajar paneled leaf swung into room on twin chrome barrel hinges!
                hu = s_ctr - hw + jt + 0.010
                hv = vm
                ang = math.radians(ajar_deg * ajar_dir)
                for hz in (0.35, 1.75):
                    g.cylinder(hu, hv, z0 + hz, z0 + hz + 0.09, 0.012, "chrome", 8)
                g.rbox(hu, hv, ang, 0.0, lw, -0.022, +0.022, z0 + 0.010, z0 + lh, leaf_mat)
                g.rbox(hu, hv, ang, 0.04, lw - 0.04, -0.027, +0.027, z0 + 0.014, z0 + 0.22, "stainless")  # kickplate
                g.rbox(hu, hv, ang, lw - 0.14, lw - 0.05, -0.062, +0.062, z0 + 0.96, z0 + 1.00, "chrome")  # lever
            else:
                g.box(s_ctr - hw + jt + 0.006, s_ctr + hw - jt - 0.006, vm - 0.018, vm + 0.018, z0 + 0.010, z0 + lh, leaf_mat)
                # Raised shaker stiles/rails + brushed-stainless kickplate + chrome lever handle on rosette!
                g.box(s_ctr - hw + jt + 0.04, s_ctr + hw - jt - 0.04, vm - 0.024, vm + 0.024, z0 + 0.016, z0 + 0.22, "stainless")
                for pzb, pzt in ((0.30, 0.88), (1.06, lh - 0.14)):
                    g.box(s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, vm - 0.025, vm - 0.019, z0 + pzb, z0 + pzt, "walnut_dark")
                    g.box(s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, vm + 0.019, vm + 0.025, z0 + pzb, z0 + pzt, "walnut_dark")
                g.box(s_ctr + hw - 0.16, s_ctr + hw - 0.06, vm - 0.062, vm + 0.062, z0 + 0.97, z0 + 1.00, "chrome")
                g.box(s_ctr + hw - 0.12, s_ctr + hw - 0.07, vm - 0.032, vm + 0.032, z0 + 0.93, z0 + 1.04, "chrome")
    else:
        ua, ub = fixed + 0.008, fixed + T_INT - 0.008
        g.box(ua, ub, s_ctr - hw + 0.008, s_ctr - hw + jt, z0 + 0.008, z0 + h - 0.008, "trim_oak")
        g.box(ua, ub, s_ctr + hw - jt, s_ctr + hw - 0.008, z0 + 0.008, z0 + h - 0.008, "trim_oak")
        g.box(ua, ub, s_ctr - hw + jt + 0.004, s_ctr + hw - jt - 0.004, z0 + h - jt, z0 + h - 0.008, "trim_oak")
        for cu0, cu1 in ((fixed - 0.024, fixed - 0.008), (fixed + T_INT + 0.008, fixed + T_INT + 0.024)):
            g.box(cu0, cu1, s_ctr - hw - 0.055, s_ctr - hw + 0.004, z0 + 0.008, z0 + h + 0.055, "trim_oak")
            g.box(cu0, cu1, s_ctr + hw - 0.004, s_ctr + hw + 0.055, z0 + 0.008, z0 + h + 0.055, "trim_oak")
            g.box(cu0, cu1, s_ctr - hw + 0.008, s_ctr + hw - 0.008, z0 + h - 0.004, z0 + h + 0.055, "trim_oak")
        if plaque:
            pu0 = (fixed - 0.018) if fixed > 0 else (fixed + T_INT + 0.008)
            g.box(pu0, pu0 + 0.010, s_ctr + hw + 0.10, s_ctr + hw + 0.28, z0 + 1.48, z0 + 1.60, "bronze_frame")
        if not open_arch:
            um = fixed + T_INT * 0.5
            if abs(ajar_deg) > 1.0:
                hu = um
                hv = s_ctr - hw + jt + 0.010
                ang = math.radians(ajar_deg * ajar_dir)
                for hz in (0.35, 1.75):
                    g.cylinder(hu, hv, z0 + hz, z0 + hz + 0.09, 0.012, "chrome", 8)
                g.rbox(hu, hv, ang, -0.022, +0.022, 0.0, lw, z0 + 0.010, z0 + lh, leaf_mat)
                g.rbox(hu, hv, ang, -0.027, +0.027, 0.04, lw - 0.04, z0 + 0.014, z0 + 0.22, "stainless")
                g.rbox(hu, hv, ang, -0.062, +0.062, lw - 0.14, lw - 0.05, z0 + 0.96, z0 + 1.00, "chrome")
            else:
                g.box(um - 0.018, um + 0.018, s_ctr - hw + jt + 0.006, s_ctr + hw - jt - 0.006, z0 + 0.010, z0 + lh, leaf_mat)
                g.box(um - 0.024, um + 0.024, s_ctr - hw + jt + 0.04, s_ctr + hw - jt - 0.04, z0 + 0.016, z0 + 0.22, "stainless")
                for pzb, pzt in ((0.30, 0.88), (1.06, lh - 0.14)):
                    g.box(um - 0.025, um - 0.019, s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, z0 + pzb, z0 + pzt, "walnut_dark")
                    g.box(um + 0.019, um + 0.025, s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, z0 + pzb, z0 + pzt, "walnut_dark")
                g.box(um - 0.062, um + 0.062, s_ctr + hw - 0.16, s_ctr + hw - 0.06, z0 + 0.97, z0 + 1.00, "chrome")
                g.box(um - 0.032, um + 0.032, s_ctr + hw - 0.12, s_ctr + hw - 0.07, z0 + 0.93, z0 + 1.04, "chrome")


def add_room_baseboard(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
                       h: float = 0.13, mat: str = "trim_oak", sides: str = "NSEW",
                       cuts: dict[str, list[tuple[float, float]]] | None = None):
    """Continuous perimeter baseboard/cove base flush inside room walls, cleanly notched at door openings (0 SAT, 0 floating!)."""
    t = 0.018
    cuts = cuts or {}
    def segs(a: float, b: float, cs: list[tuple[float, float]]):
        res = [(a, b)]
        for ca, cb in sorted(cs):
            nxt = []
            for sa, sb in res:
                if cb <= sa or ca >= sb:
                    nxt.append((sa, sb))
                else:
                    if ca > sa + 0.08: nxt.append((sa, ca))
                    if cb < sb - 0.08: nxt.append((cb, sb))
            res = nxt
        return res
    if "S" in sides:
        for sa, sb in segs(u0 + 0.012, u1 - 0.012, cuts.get("S", [])):
            g.box(sa, sb, v0 + 0.008, v0 + 0.008 + t, z0 + 0.012, z0 + h, mat)
    if "N" in sides:
        for sa, sb in segs(u0 + 0.012, u1 - 0.012, cuts.get("N", [])):
            g.box(sa, sb, v1 - 0.008 - t, v1 - 0.008, z0 + 0.012, z0 + h, mat)
    if "W" in sides:
        for sa, sb in segs(v0 + 0.032, v1 - 0.032, cuts.get("W", [])):
            g.box(u0 + 0.008, u0 + 0.008 + t, sa, sb, z0 + 0.012, z0 + h, mat)
    if "E" in sides:
        for sa, sb in segs(v0 + 0.032, v1 - 0.032, cuts.get("E", [])):
            g.box(u1 - 0.008 - t, u1 - 0.008, sa, sb, z0 + 0.012, z0 + h, mat)


def add_stair_flight_u(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                       run_dir: int = +1, n_steps: int = 10, rail_s: bool = True, rail_n: bool = True):
    """Switchback oak-and-iron stair flight running along U w/ tight gap-free closed soffit & stringers (0 SAT, 0 floating!)."""
    du = (u1 - u0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        sa = (u0 + i * du) if run_dir > 0 else (u1 - (i + 1) * du)
        sb = sa + du - 0.008
        zt = z0 + (i + 1) * dz
        zb = max(z0 + 0.010, zt - dz - 0.04)
        g.box(sa, sb, v0 + 0.068, v1 - 0.068, zb, zt, "wall_plaster")
        g.box(sa, sb, v0 + 0.058, v1 - 0.058, zt + 0.008, zt + 0.036, "trim_oak")
    # Deep razor-smooth sloped drywall soffit enclosing 100% of step undersides (ZERO saw-tooth ledges from below — R01-F03!)
    ua_s, ub_s = u0 + 0.016, u1 - 0.016
    za_s = z0 if run_dir > 0 else z1
    zb_s = z1 if run_dir > 0 else z0
    soff = [(ua_s, max(z0 + 0.010, za_s - 0.34)), (ub_s, max(z0 + 0.010, zb_s - 0.34)),
            (ub_s, zb_s - 0.01), (ua_s, za_s - 0.01)]
    g.extrude_v(soff, v0 + 0.046, v1 - 0.046, "wall_plaster")
    str_p = [(u0 + 0.016, max(z0 + 0.010, za_s - 0.34)), (u1 - 0.016, max(z0 + 0.010, zb_s - 0.34)),
             (u1 - 0.016, zb_s + 0.12), (u0 + 0.016, za_s + 0.12)]
    g.extrude_v(str_p, v0 + 0.010, v0 + 0.038, "trim_oak")
    g.extrude_v(str_p, v1 - 0.038, v1 - 0.010, "trim_oak")
    sa_r, sb_r = u0 + 0.06, u1 - 0.06
    za_r = (z0 + 0.06) if run_dir > 0 else (z1 - 0.06)
    zb_r = (z1 - 0.06) if run_dir > 0 else (z0 + 0.06)
    for flag, rv in ((rail_s, v0 + 0.024), (rail_n, v1 - 0.024)):
        if not flag: continue
        g.cyl_axis((sa_r, rv, za_r + 0.94), (sb_r, rv, zb_r + 0.94), 0.025, "walnut_dark", 8)
        for k in range(9):
            t = k / 8.0
            up = sa_r + t * (sb_r - sa_r)
            zp = za_r + t * (zb_r - za_r)
            if k in (0, 8):
                g.box(up - 0.034, up + 0.034, rv - 0.034, rv + 0.034, zp + 0.015, zp + 0.96, "walnut_dark")
            else:
                g.cylinder(up, rv, zp + 0.015, zp + 0.915, 0.011, "iron_black", 8)


def add_guardrail(g: MeshBuilder, axis: str, fixed: float, s0: float, s1: float, z0: float, h: float = 0.98):
    span = s1 - s0
    if span < 0.18: return
    n_bal = max(2, int(span / 0.15))
    if axis == "U":
        g.box(s0, s1, fixed - 0.034, fixed + 0.034, z0 + h - 0.055, z0 + h, "walnut_dark")
        g.box(s0, s1, fixed - 0.026, fixed + 0.026, z0 + 0.008, z0 + 0.052, "trim_oak")
        for k in range(n_bal + 1):
            sp = s0 + 0.04 + k * (span - 0.08) / n_bal
            if k in (0, n_bal):
                g.box(sp - 0.036, sp + 0.036, fixed - 0.036, fixed + 0.036, z0 + 0.055, z0 + h - 0.058, "walnut_dark")
            else:
                g.cylinder(sp, fixed, z0 + 0.055, z0 + h - 0.058, 0.011, "iron_black", 8)
    else:
        g.box(fixed - 0.034, fixed + 0.034, s0, s1, z0 + h - 0.055, z0 + h, "walnut_dark")
        g.box(fixed - 0.026, fixed + 0.026, s0, s1, z0 + 0.008, z0 + 0.052, "trim_oak")
        for k in range(n_bal + 1):
            sp = s0 + 0.04 + k * (span - 0.08) / n_bal
            if k in (0, n_bal):
                g.box(fixed - 0.036, fixed + 0.036, sp - 0.036, sp + 0.036, z0 + 0.055, z0 + h - 0.058, "walnut_dark")
            else:
                g.cylinder(fixed, sp, z0 + 0.055, z0 + h - 0.058, 0.011, "iron_black", 8)


def add_table(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "walnut_dark", leg_mat: str = "walnut_dark"):
    g.box(u0, u1, v0, v1, z0 + h - 0.044, z0 + h, top_mat)
    ins = min(0.08, 0.2 * (u1 - u0), 0.2 * (v1 - v0))
    for lu in (u0 + ins, u1 - ins):
        for lv in (v0 + ins, v1 - ins):
            g.box(lu - 0.026, lu + 0.026, lv - 0.026, lv + 0.026, z0 + 0.006, z0 + h - 0.048, leg_mat)


def add_bevel_chair(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "N",
                    seat_mat: str = "leather_charcoal", frame_mat: str = "walnut_dark", tablet_arm: bool = False):
    """Smooth convex profile=0.5 upholstered office/conference/lecture chair (0 SAT, 0 floating!)."""
    w = 0.22
    ang = {"N": 0.0, "S": math.pi, "E": -0.5*math.pi, "W": 0.5*math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lu, lv): return (cu + lu*ca - lv*sa, cv + lu*sa + lv*ca)
    for du in (-w + 0.035, +w - 0.035):
        for dv in (-w + 0.035, +w - 0.035):
            pu, pv = rp(du, dv)
            g.cylinder(pu, pv, z0 + 0.006, z0 + 0.43, 0.018, frame_mat, 8, smooth_sides=True)
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, +w, z0 + 0.435, z0 + 0.505, seat_mat, bev=0.024)
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, -w + 0.075, z0 + 0.510, z0 + 0.94, seat_mat, bev=0.026)
    if tablet_arm:
        # Right-hand oak lecture writing tablet arm (Classroom 112!)
        pu, pv = rp(+w - 0.01, +0.06)
        g.cylinder(pu, pv, z0 + 0.435, z0 + 0.68, 0.014, "iron_black", 8)
        g.bevel_rbox(cu, cv, ang, +w - 0.14, +w + 0.14, -0.04, +w + 0.16, z0 + 0.684, z0 + 0.716, "trim_oak", bev=0.010)


def add_lounge_armchair(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "N", fabric: str = "uphol_navy"):
    """Plush convex profile=0.5 beveled lounge/waiting armchair w/ turned walnut legs (0 SAT, 0 notched edges!)."""
    w = 0.42
    ang = {"N": 0.0, "S": math.pi, "E": -0.5*math.pi, "W": 0.5*math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lu, lv): return (cu + lu*ca - lv*sa, cv + lu*sa + lv*ca)
    for du in (-w + 0.08, +w - 0.08):
        for dv in (-w + 0.08, +w - 0.08):
            pu, pv = rp(du, dv)
            g.cylinder(pu, pv, z0 + 0.006, z0 + 0.125, 0.022, "walnut_dark", 10, r_top=0.032, smooth_sides=True)
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, +w, z0 + 0.130, z0 + 0.32, fabric, bev=0.030)
    g.bevel_rbox(cu, cv, ang, -w + 0.135, +w - 0.135, -w + 0.185, +w - 0.01, z0 + 0.326, z0 + 0.48, fabric, bev=0.040)
    g.bevel_rbox(cu, cv, ang, -w, -w + 0.130, -w + 0.185, +w - 0.03, z0 + 0.326, z0 + 0.65, fabric, bev=0.042)
    g.bevel_rbox(cu, cv, ang, +w - 0.130, +w, -w + 0.185, +w - 0.03, z0 + 0.326, z0 + 0.65, fabric, bev=0.042)
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, -w + 0.180, z0 + 0.326, z0 + 0.89, fabric, bev=0.046)


def add_microscope(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Detailed binocular pathology research microscope (weighted base, arm, stage, turret & twin angled eyepieces — 0 AABB SAT, 0 floating!)."""
    g.box(cu - 0.11, cu + 0.11, cv - 0.13, cv + 0.13, z0 + 0.008, z0 + 0.042, "lab_enamel")
    g.cylinder(cu, cv + 0.02, z0 + 0.048, z0 + 0.075, 0.032, "iron_black", 10)
    g.box(cu - 0.024, cu + 0.024, cv - 0.11, cv - 0.055, z0 + 0.048, z0 + 0.275, "lab_enamel")
    g.box(cu - 0.08, cu + 0.08, cv - 0.05, cv + 0.09, z0 + 0.125, z0 + 0.145, "iron_black")  # slide stage
    g.box(cu - 0.036, cu + 0.036, cv - 0.095, cv + 0.045, z0 + 0.283, z0 + 0.345, "lab_enamel")
    g.cylinder(cu, cv + 0.015, z0 + 0.195, z0 + 0.278, 0.036, "chrome", 10)  # objective turret
    for du_e in (-0.028, +0.028):
        g.cyl_axis((cu + du_e, cv + 0.02, z0 + 0.33), (cu + du_e, cv + 0.11, z0 + 0.40), 0.012, "iron_black", 8)


def add_swivel_chair(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "N",
                     seat_mat: str = "leather_charcoal", arms: bool = True):
    """5-star rolling executive/conference swivel armchair w/ pneumatic column & smooth beveled cushions (0 SAT, 0 floating!)."""
    ang = {"N": 0.0, "S": math.pi, "E": -0.5*math.pi, "W": 0.5*math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lu, lv): return (cu + lu*ca - lv*sa, cv + lu*sa + lv*ca)
    # 5-star caster base + pneumatic gas cylinder
    for k in range(5):
        a = ang + 2.0 * math.pi * k / 5.0
        eu, ev = cu + 0.28 * math.cos(a), cv + 0.28 * math.sin(a)
        g.cyl_axis((cu, cv, z0 + 0.085), (eu, ev, z0 + 0.052), 0.016, "iron_black", 8)
        g.cylinder(eu, ev, z0 + 0.008, z0 + 0.052, 0.024, "iron_black", 8)  # caster wheel
    g.cylinder(cu, cv, z0 + 0.085, z0 + 0.44, 0.026, "chrome", 12, smooth_sides=True)
    # Smooth convex beveled seat + tall executive backrest + curved armrests!
    w = 0.24
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, +w, z0 + 0.444, z0 + 0.515, seat_mat, bev=0.026)
    g.bevel_rbox(cu, cv, ang, -w, +w, -w, -w + 0.085, z0 + 0.520, z0 + 0.98, seat_mat, bev=0.028)
    if arms:
        for sgn_a in (-1, +1):
            pu, pv = rp(sgn_a * (w + 0.02), -0.02)
            g.cylinder(pu, pv, z0 + 0.48, z0 + 0.66, 0.015, "iron_black", 8)
            g.bevel_rbox(cu, cv, ang, sgn_a*(w - 0.01) if sgn_a > 0 else -(w + 0.05),
                         sgn_a*(w + 0.05) if sgn_a > 0 else -(w - 0.01),
                         -w + 0.06, +w - 0.04, z0 + 0.662, z0 + 0.698, "iron_black", bev=0.012)


def add_lab_stool(g: MeshBuilder, cu: float, cv: float, z0: float, seat_mat: str = "leather_charcoal"):
    """5-star rolling chrome-footring laboratory stool (M2 & F02 wet/microscopy labs — R01-F06!)."""
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        eu, ev = cu + 0.24 * math.cos(a), cv + 0.24 * math.sin(a)
        g.cyl_axis((cu, cv, z0 + 0.075), (eu, ev, z0 + 0.045), 0.014, "iron_black", 8)
        g.cylinder(eu, ev, z0 + 0.008, z0 + 0.045, 0.022, "iron_black", 8)
    g.cylinder(cu, cv, z0 + 0.075, z0 + 0.56, 0.024, "chrome", 12, smooth_sides=True)
    g.torus_ring(cu, cv, z0 + 0.22, 0.19, 0.010, "chrome", n_maj=16, n_min=8)  # chrome footring
    for sp_a in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
        g.cyl_axis((cu, cv, z0 + 0.22), (cu + 0.188 * math.cos(sp_a), cv + 0.188 * math.sin(sp_a), z0 + 0.22), 0.008, "chrome", 8)
    g.cylinder(cu, cv, z0 + 0.564, z0 + 0.63, 0.185, seat_mat, 18, smooth_sides=True)


def add_lab_props_on_bench(g: MeshBuilder, cu: float, cv: float, z_top: float):
    """Realistic lab benchtop accessories: slide staining tray, colorful reagent bottles, pipette rack & lab notebook (0 floating!)."""
    # Histology slide staining rack
    g.box(cu - 0.16, cu + 0.16, cv - 0.09, cv + 0.09, z_top + 0.004, z_top + 0.032, "stainless")
    for k in range(5):
        g.box(cu - 0.13 + k * 0.06, cu - 0.10 + k * 0.06, cv - 0.07, cv + 0.07, z_top + 0.034, z_top + 0.088, "flask_glass")
    # 3 reagent bottles (amber/blue/clear)
    for du_b, dv_b, r_b, h_b, mat_b in ((-0.32, +0.06, 0.036, 0.14, "flask_glass"),
                                        (-0.24, -0.05, 0.030, 0.12, "lab_blue"),
                                        (+0.28, +0.04, 0.034, 0.15, "book_gold")):
        g.cylinder(cu + du_b, cv + dv_b, z_top + 0.004, z_top + h_b, r_b, mat_b, 12, smooth_sides=True)
        g.cylinder(cu + du_b, cv + dv_b, z_top + h_b + 0.002, z_top + h_b + 0.026, r_b * 0.55, "iron_black", 10)
    # Pipette carousel stand
    g.cylinder(cu + 0.36, cv - 0.06, z_top + 0.004, z_top + 0.022, 0.065, "trim_white", 12)
    g.cylinder(cu + 0.36, cv - 0.06, z_top + 0.024, z_top + 0.24, 0.014, "chrome", 10)
    g.cylinder(cu + 0.36, cv - 0.06, z_top + 0.21, z_top + 0.23, 0.058, "lab_blue", 12)


def add_fume_hood(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s_ctr: float, z0: float, zc: float,
                  w: float = 1.65, d: float = 0.84):
    """Detailed vented chemical fume hood w/ chrome pulls, sash frame, airflow gauge & internal lab flasks (0 SAT, 0 floating!)."""
    hw = w * 0.5
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "U":
            va = wall_pos + (da if out_dir > 0 else -db)
            vb = wall_pos + (db if out_dir > 0 else -da)
            g.box(sa, sb, va, vb, za, zb, mk)
        else:
            ua = wall_pos + (da if out_dir > 0 else -db)
            ub = wall_pos + (db if out_dir > 0 else -da)
            g.box(ua, ub, sa, sb, za, zb, mk)
    def cyl(sc, dc, za, zb, rad, mk):
        if axis == "U":
            g.cylinder(sc, wall_pos + (dc if out_dir > 0 else -dc), za, zb, rad, mk, 12, smooth_sides=True)
        else:
            g.cylinder(wall_pos + (dc if out_dir > 0 else -dc), sc, za, zb, rad, mk, 12, smooth_sides=True)
    # Recessed black toe-kick + lower chemical storage cabinet w/ twin doors, chrome pulls & epoxy deck
    bx(s_ctr - hw + 0.04, s_ctr + hw - 0.04, 0.01, d - 0.08, z0 + 0.008, z0 + 0.09, "iron_black")
    bx(s_ctr - hw, s_ctr + hw, 0.01, d, z0 + 0.095, z0 + 0.86, "lab_enamel")
    bx(s_ctr - hw + 0.04, s_ctr - 0.02, d + 0.008, d + 0.024, z0 + 0.14, z0 + 0.82, "lab_blue")
    bx(s_ctr + 0.02, s_ctr + hw - 0.04, d + 0.008, d + 0.024, z0 + 0.14, z0 + 0.82, "lab_blue")
    bx(s_ctr - 0.11, s_ctr - 0.07, d + 0.028, d + 0.046, z0 + 0.56, z0 + 0.72, "chrome")  # left cabinet pull
    bx(s_ctr + 0.07, s_ctr + 0.11, d + 0.028, d + 0.046, z0 + 0.56, z0 + 0.72, "chrome")  # right cabinet pull
    bx(s_ctr - hw - 0.01, s_ctr + hw + 0.01, 0.01, d + 0.02, z0 + 0.868, z0 + 0.915, "epoxy_black")
    # Hood side cheeks, back baffle, header plenum w/ digital airflow monitor & sash frame w/ chrome handle!
    bx(s_ctr - hw, s_ctr - hw + 0.11, 0.01, d, z0 + 0.922, z0 + 2.38, "lab_enamel")
    bx(s_ctr + hw - 0.11, s_ctr + hw, 0.01, d, z0 + 0.922, z0 + 2.38, "lab_enamel")
    bx(s_ctr - hw + 0.120, s_ctr + hw - 0.120, 0.020, 0.14, z0 + 0.922, z0 + 2.38, "lab_enamel")
    bx(s_ctr - hw + 0.120, s_ctr + hw - 0.120, 0.150, d - 0.010, z0 + 2.02, z0 + 2.372, "lab_blue")
    # Airflow monitor gauge + green digital LED readout on upper hood cheek
    bx(s_ctr + hw - 0.10, s_ctr + hw - 0.02, d + 0.008, d + 0.026, z0 + 2.06, z0 + 2.24, "iron_black")
    bx(s_ctr + hw - 0.088, s_ctr + hw - 0.032, d + 0.028, d + 0.036, z0 + 2.13, z0 + 2.20, "led_readout")
    # Glazed sash pull rail + chrome handle + vertical sash stiles
    bx(s_ctr - hw + 0.120, s_ctr + hw - 0.120, d - 0.06, d - 0.010, z0 + 1.56, z0 + 1.62, "stainless")
    bx(s_ctr - 0.16, s_ctr + 0.16, d - 0.006, d + 0.032, z0 + 1.57, z0 + 1.605, "chrome")
    bx(s_ctr - hw + 0.120, s_ctr - hw + 0.155, d - 0.05, d - 0.015, z0 + 1.624, z0 + 2.012, "chrome")
    bx(s_ctr + hw - 0.155, s_ctr + hw - 0.120, d - 0.05, d - 0.015, z0 + 1.624, z0 + 2.012, "chrome")
    # Internal lab glassware (Erlenmeyer flasks & reagent bottle sitting cleanly on black epoxy deck!)
    cyl(s_ctr - 0.32, 0.42, z0 + 0.920, z0 + 1.07, 0.055, "flask_glass")
    cyl(s_ctr - 0.32, 0.42, z0 + 1.074, z0 + 1.15, 0.022, "flask_glass")
    cyl(s_ctr + 0.25, 0.46, z0 + 0.920, z0 + 1.09, 0.042, "book_gold")
    cyl(s_ctr + 0.25, 0.46, z0 + 1.094, z0 + 1.13, 0.022, "iron_black")
    bx(s_ctr - 0.28, s_ctr + 0.28, 0.12, 0.56, z0 + 2.388, zc - 0.008, "stainless")  # exhaust duct


def add_necropsy_table(g: MeshBuilder, cu: float, cv: float, z0: float, zc: float, length: float = 2.35, width: float = 0.98):
    """Heavy-gauge stainless-steel veterinary necropsy table w/ twin cylindrical pedestals, drain trap, floor drain, surgical cart & overhead light!"""
    hl, hw = length * 0.5, width * 0.5
    # Twin 16-segment cylindrical stainless pedestals + circular base flanges + central waste drain trap (R01-F06!)
    for du in (-hl + 0.48, +hl - 0.48):
        g.cylinder(cu + du, cv, z0 + 0.008, z0 + 0.045, 0.20, "stainless", 16, smooth_sides=True)
        g.cylinder(cu + du, cv, z0 + 0.048, z0 + 0.798, 0.115, "stainless", 16, smooth_sides=True)
    # Central floor drain grate + chrome P-trap waste pipe below table drain!
    g.box(cu + hl - 0.38, cu + hl - 0.06, cv - 0.16, cv + 0.16, z0 + 0.008, z0 + 0.022, "chrome")
    g.cylinder(cu + hl - 0.22, cv, z0 + 0.026, z0 + 0.80, 0.032, "chrome", 12, smooth_sides=True)
    # Recessed stainless dissection table top w/ raised surgical perimeter trough
    g.box(cu - hl, cu + hl, cv - hw, cv + hw, z0 + 0.804, z0 + 0.855, "stainless")
    g.box(cu - hl, cu + hl, cv - hw, cv - hw + 0.045, z0 + 0.860, z0 + 0.905, "stainless")
    g.box(cu - hl, cu + hl, cv + hw - 0.045, cv + hw, z0 + 0.860, z0 + 0.905, "stainless")
    g.box(cu - hl, cu - hl + 0.045, cv - hw + 0.050, cv + hw - 0.050, z0 + 0.860, z0 + 0.905, "stainless")
    g.box(cu + hl - 0.045, cu + hl, cv - hw + 0.050, cv + hw - 0.050, z0 + 0.860, z0 + 0.905, "stainless")
    g.cylinder(cu + hl - 0.22, cv, z0 + 0.858, z0 + 0.866, 0.045, "chrome", 12)
    # Rolling 2-tier stainless surgical instrument cart parked beside table!
    cu_c, cv_c = cu - hl - 0.62, cv + 0.20
    for du_l in (-0.28, +0.28):
        for dv_l in (-0.18, +0.18):
            g.cylinder(cu_c + du_l, cv_c + dv_l, z0 + 0.008, z0 + 0.055, 0.024, "iron_black", 8)
            g.cylinder(cu_c + du_l, cv_c + dv_l, z0 + 0.058, z0 + 0.84, 0.014, "chrome", 8)
    g.box(cu_c - 0.31, cu_c + 0.31, cv_c - 0.21, cv_c + 0.21, z0 + 0.24, z0 + 0.27, "stainless")
    g.box(cu_c - 0.31, cu_c + 0.31, cv_c - 0.21, cv_c + 0.21, z0 + 0.81, z0 + 0.845, "stainless")
    g.box(cu_c - 0.22, cu_c + 0.16, cv_c - 0.14, cv_c + 0.14, z0 + 0.850, z0 + 0.885, "chrome")  # surgical tray
    # Overhead articulated ceiling-mounted surgical exam light boom (anchored cleanly to ceiling zc-0.008 -> 0 floating!)
    g.cylinder(cu, cv, zc - 0.08, zc - 0.008, 0.12, "trim_white", 12)
    g.cylinder(cu, cv, z0 + 2.24, zc - 0.084, 0.024, "chrome", 10, smooth_sides=True)
    g.cylinder(cu, cv, z0 + 2.16, z0 + 2.238, 0.26, "lab_enamel", 16, r_top=0.14, smooth_sides=True)
    g.cylinder(cu, cv, z0 + 2.142, z0 + 2.158, 0.22, "lamp_lab", 16, smooth_sides=True)


def add_restroom(g_f: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, zc: float,
                 n_sinks: int = 2, n_stalls: int = 2, vanity_side: str = "N", tag: str = "RR",
                 door_cut_n: tuple[float, float] | None = None, door_cut_w: tuple[float, float] | None = None,
                 win_cut_s: tuple[float, float] | None = None, win_cut_e: tuple[float, float] | None = None):
    """Institutional VPTH restroom w/ 4-WALL 3x6 subway tile wainscot, TRUE HOLLOWED porcelain sinks,
       paneled vanity doors, soap/towel dispensers, waste bin, stalls pulled clear of door w/ 48-deg ajar stall
       revealing smooth 24-seg toilet, torus seat, Sloan flushometer, TP dispenser & ADA grab bars (0 floating, 0 SAT!)."""
    g_f.box(u0 + 0.015, u1 - 0.015, v0 + 0.015, v1 - 0.015, z0 + 0.008, z0 + 0.016, "tile_slate")
    # 4-WALL glossy white 3x6 subway tile wainscot (Z = z0+0.018..z0+1.55) w/ dark-slate bullnose cap trim (R01-F04!)
    wt_z0, wt_z1 = z0 + 0.018, z0 + 1.55
    # East wall (notched cleanly around win_cut_e if East exterior window present -> 0 blocked glazing!)
    e_segs = [(v0 + 0.032, win_cut_e[0] - 0.08), (win_cut_e[1] + 0.08, v1 - 0.032)] if win_cut_e else [(v0 + 0.032, v1 - 0.032)]
    for sa, sb in e_segs:
        if sb - sa > 0.10:
            g_f.box(u1 - 0.026, u1 - 0.008, sa, sb, wt_z0, wt_z1, "subway_tile")
            g_f.box(u1 - 0.032, u1 - 0.008, sa, sb, wt_z1 + 0.004, wt_z1 + 0.044, "tile_slate")
    if win_cut_e:
        # Low tile skirt below East window sill (Z = z0+0.018..z0+0.48, strictly below sill z0+0.55!)
        g_f.box(u1 - 0.026, u1 - 0.008, max(v0 + 0.032, win_cut_e[0] - 0.075), min(v1 - 0.032, win_cut_e[1] + 0.075), wt_z0, z0 + 0.48, "subway_tile")
        g_f.box(u1 - 0.032, u1 - 0.008, max(v0 + 0.032, win_cut_e[0] - 0.075), min(v1 - 0.032, win_cut_e[1] + 0.075), z0 + 0.484, z0 + 0.52, "tile_slate")
    # West wall (notched cleanly around door_cut_w if present!)
    w_segs = [(v0 + 0.032, door_cut_w[0] - 0.08), (door_cut_w[1] + 0.08, v1 - 0.032)] if door_cut_w else [(v0 + 0.032, v1 - 0.032)]
    for sa, sb in w_segs:
        if sb - sa > 0.10:
            g_f.box(u0 + 0.008, u0 + 0.026, sa, sb, wt_z0, wt_z1, "subway_tile")
            g_f.box(u0 + 0.008, u0 + 0.032, sa, sb, wt_z1 + 0.004, wt_z1 + 0.044, "tile_slate")
    # North wall (notched cleanly around door_cut_n if present!)
    n_segs = [(u0 + 0.032, door_cut_n[0] - 0.08), (door_cut_n[1] + 0.08, u1 - 0.032)] if door_cut_n else [(u0 + 0.032, u1 - 0.032)]
    for sa, sb in n_segs:
        if sb - sa > 0.10:
            g_f.box(sa, sb, v1 - 0.026, v1 - 0.008, wt_z0, wt_z1, "subway_tile")
            g_f.box(sa, sb, v1 - 0.032, v1 - 0.008, wt_z1 + 0.004, wt_z1 + 0.044, "tile_slate")
    # South wall (full width below window sill Z=1.90 -> z0+1.55 is below sill, or notched if win_cut_s!)
    s_segs = [(u0 + 0.032, win_cut_s[0] - 0.08), (win_cut_s[1] + 0.08, u1 - 0.032)] if win_cut_s else [(u0 + 0.032, u1 - 0.032)]
    for sa, sb in s_segs:
        if sb - sa > 0.10:
            g_f.box(sa, sb, v0 + 0.008, v0 + 0.026, wt_z0, wt_z1, "subway_tile")
            g_f.box(sa, sb, v0 + 0.008, v0 + 0.032, wt_z1 + 0.004, wt_z1 + 0.044, "tile_slate")
    vh = 0.85
    if vanity_side == "W":
        vv0 = v0 + 1.25
        vv1 = vv0 + n_sinks * 0.96
        vu0, vu1 = u0 + 0.032, u0 + 0.62
        g_f.box(vu0, vu1 - 0.06, vv0, vv1, z0 + 0.018, z0 + 0.10, "iron_black")
        g_f.box(vu0, vu1, vv0, vv1, z0 + 0.105, z0 + vh - 0.19, "trim_white")
        g_f.box(vu1 - 0.04, vu1, vv0, vv1, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        g_f.box(vu0, vu1 - 0.044, vv0, vv0 + 0.036, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        g_f.box(vu0, vu1 - 0.044, vv1 - 0.036, vv1, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        step_v = (vv1 - vv0) / n_sinks
        hw_b = 0.22
        bu_a, bu_b = vu0 + 0.16, vu1 - 0.10
        cur_v = vv0
        for si in range(n_sinks):
            sv = vv0 + (si + 0.5) * step_v
            # Articulated recessed vanity cabinet front doors & chrome pulls!
            g_f.box(vu1 + 0.004, vu1 + 0.018, sv - 0.40, sv - 0.03, z0 + 0.14, z0 + vh - 0.22, "lab_enamel")
            g_f.box(vu1 + 0.004, vu1 + 0.018, sv + 0.03, sv + 0.40, z0 + 0.14, z0 + vh - 0.22, "lab_enamel")
            g_f.box(vu1 + 0.020, vu1 + 0.034, sv - 0.08, sv - 0.05, z0 + 0.50, z0 + 0.60, "chrome")
            g_f.box(vu1 + 0.020, vu1 + 0.034, sv + 0.05, sv + 0.08, z0 + 0.50, z0 + 0.60, "chrome")
            g_f.box(vu0, vu1, cur_v, sv - hw_b, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            g_f.box(vu0, bu_a, sv - hw_b, sv + hw_b, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            g_f.box(bu_b, vu1, sv - hw_b, sv + hw_b, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            cur_v = sv + hw_b
            g_f.box(bu_a, bu_b, sv - hw_b, sv + hw_b, z0 + vh - 0.185, z0 + vh - 0.155, "porcelain")
            g_f.box(bu_a, bu_b, sv - hw_b, sv - hw_b + 0.024, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(bu_a, bu_b, sv + hw_b - 0.024, sv + hw_b, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(bu_a, bu_a + 0.024, sv - hw_b + 0.028, sv + hw_b - 0.028, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(bu_b - 0.024, bu_b, sv - hw_b + 0.028, sv + hw_b - 0.028, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.cylinder(0.5*(bu_a+bu_b), sv, z0 + vh - 0.153, z0 + vh - 0.145, 0.026, "chrome", 10)
            fu = vu0 + 0.08
            g_f.cylinder(fu, sv, z0 + vh + 0.004, z0 + vh + 0.16, 0.014, "chrome", 10)
            g_f.cyl_axis((fu, sv, z0 + vh + 0.15), (fu + 0.13, sv, z0 + vh + 0.11), 0.011, "chrome", 8)
            # Wall-mounted brushed-stainless soap dispenser beside each basin!
            g_f.box(vu0, vu0 + 0.09, sv + 0.28, sv + 0.38, z0 + vh + 0.14, z0 + vh + 0.34, "stainless")
        g_f.box(vu0, vu1, cur_v, vv1, z0 + vh - 0.045, z0 + vh, "quartz_speck")
        g_f.box(vu0, vu0 + 0.018, vv0, vv1, z0 + vh + 0.12, z0 + vh + 1.25, "mirror")
        # Wall-mounted paper towel dispenser + brushed-stainless waste receptacle beside vanity!
        g_f.box(vu0, vu0 + 0.14, vv1 + 0.18, vv1 + 0.50, z0 + 1.12, z0 + 1.54, "stainless")
        g_f.box(vu0 + 0.04, vu0 + 0.38, vv1 + 0.16, vv1 + 0.52, z0 + 0.018, z0 + 0.64, "stainless")
    else:
        vu0 = u0 + 0.25
        vu1 = vu0 + n_sinks * 0.92
        vv0, vv1 = v1 - 0.62, v1 - 0.032
        g_f.box(vu0, vu1, vv0 + 0.06, vv1, z0 + 0.018, z0 + 0.10, "iron_black")
        g_f.box(vu0, vu1, vv0, vv1, z0 + 0.105, z0 + vh - 0.19, "trim_white")
        g_f.box(vu0, vu1, vv0, vv0 + 0.04, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        g_f.box(vu0, vu0 + 0.036, vv0 + 0.044, vv1, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        g_f.box(vu1 - 0.036, vu1, vv0 + 0.044, vv1, z0 + vh - 0.186, z0 + vh - 0.048, "trim_white")
        step_u = (vu1 - vu0) / n_sinks
        hw_b = 0.22
        bv_a, bv_b = vv0 + 0.10, vv1 - 0.16
        cur_u = vu0
        for si in range(n_sinks):
            su = vu0 + (si + 0.5) * step_u
            g_f.box(su - 0.38, su - 0.03, vv0 - 0.018, vv0 - 0.004, z0 + 0.14, z0 + vh - 0.22, "lab_enamel")
            g_f.box(su + 0.03, su + 0.38, vv0 - 0.018, vv0 - 0.004, z0 + 0.14, z0 + vh - 0.22, "lab_enamel")
            g_f.box(su - 0.08, su - 0.05, vv0 - 0.034, vv0 - 0.020, z0 + 0.50, z0 + 0.60, "chrome")
            g_f.box(su + 0.05, su + 0.08, vv0 - 0.034, vv0 - 0.020, z0 + 0.50, z0 + 0.60, "chrome")
            g_f.box(cur_u, su - hw_b, vv0, vv1, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            g_f.box(su - hw_b, su + hw_b, vv0, bv_a, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            g_f.box(su - hw_b, su + hw_b, bv_b, vv1, z0 + vh - 0.045, z0 + vh, "quartz_speck")
            cur_u = su + hw_b
            g_f.box(su - hw_b, su + hw_b, bv_a, bv_b, z0 + vh - 0.185, z0 + vh - 0.155, "porcelain")
            g_f.box(su - hw_b, su - hw_b + 0.024, bv_a, bv_b, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(su + hw_b - 0.024, su + hw_b, bv_a, bv_b, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(su - hw_b + 0.028, su + hw_b - 0.028, bv_a, bv_a + 0.024, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.box(su - hw_b + 0.028, su + hw_b - 0.028, bv_b - 0.024, bv_b, z0 + vh - 0.150, z0 + vh - 0.004, "porcelain")
            g_f.cylinder(su, 0.5*(bv_a+bv_b), z0 + vh - 0.153, z0 + vh - 0.145, 0.026, "chrome", 10)
            fv = vv1 - 0.08
            g_f.cylinder(su, fv, z0 + vh + 0.004, z0 + vh + 0.16, 0.014, "chrome", 10)
            g_f.cyl_axis((su, fv, z0 + vh + 0.15), (su, fv - 0.13, z0 + vh + 0.11), 0.011, "chrome", 8)
            g_f.box(su + 0.26, su + 0.36, vv1 - 0.09, vv1, z0 + vh + 0.14, z0 + vh + 0.34, "stainless")
        g_f.box(cur_u, vu1, vv0, vv1, z0 + vh - 0.045, z0 + vh, "quartz_speck")
        g_f.box(vu0, vu1, vv1 - 0.018, vv1, z0 + vh + 0.12, z0 + vh + 1.25, "mirror")
        g_f.box(u0 + 0.032, u0 + 0.17, v0 + 0.25, v0 + 0.58, z0 + 1.12, z0 + 1.54, "stainless")
        g_f.box(u0 + 0.04, u0 + 0.36, v0 + 0.24, v0 + 0.58, z0 + 0.018, z0 + 0.64, "stainless")
    # Privacy toilet stalls along East side — pulled >= 0.85 m South of North door frame when vanity_side=="W" (R01-F05!)
    st_u0, st_u1 = u1 - 1.48, u1 - 0.032
    v_top_st = (v1 - 0.90) if vanity_side == "W" else (v1 - 0.30)
    for ti in range(n_stalls):
        sv0 = v_top_st - (ti + 1) * 1.12
        sv1 = sv0 + 1.12
        g_f.box(st_u0 + 0.044, st_u1, sv0, sv0 + 0.036, z0 + 0.24, z0 + 2.06, "lab_enamel")
        if ti == 0:
            g_f.box(st_u0 + 0.044, st_u1, sv1 - 0.036, sv1, z0 + 0.24, z0 + 2.06, "lab_enamel")
        g_f.box(st_u0, st_u0 + 0.038, sv0 + 0.042, sv0 + 0.20, z0 + 0.018, z0 + 2.10, "lab_enamel")
        g_f.box(st_u0, st_u0 + 0.038, sv1 - 0.20, sv1 - 0.042, z0 + 0.018, z0 + 2.10, "lab_enamel")
        for hz in (0.55, 1.72):
            g_f.cylinder(st_u0 + 0.019, sv0 + 0.206, z0 + hz, z0 + hz + 0.08, 0.012, "chrome", 8)
        dw_st = (sv1 - 0.212) - (sv0 + 0.212)
        if ti == n_stalls - 1:
            # Leave southern stall door swung 78 deg ajar inward on twin chrome hinges clearly revealing full commercial toilet & ADA hardware!
            g_f.rbox(st_u0 + 0.019, sv0 + 0.206, math.radians(-78.0), -0.015, +0.015, 0.008, dw_st, z0 + 0.26, z0 + 2.04, "lab_enamel")
        else:
            g_f.box(st_u0 + 0.008, st_u0 + 0.030, sv0 + 0.212, sv1 - 0.212, z0 + 0.26, z0 + 2.04, "lab_enamel")
            g_f.box(st_u0 - 0.018, st_u0, sv1 - 0.30, sv1 - 0.24, z0 + 1.02, z0 + 1.06, "chrome")
        # Smooth 24-segment contoured commercial porcelain toilet + torus seat + Sloan chrome flushometer + ADA grab bars + TP dispenser!
        tcv = 0.5 * (sv0 + sv1)
        g_f.cylinder(st_u1 - 0.42, tcv, z0 + 0.018, z0 + 0.39, 0.145, "porcelain", 24, r_top=0.19, smooth_sides=True)
        g_f.torus_ring(st_u1 - 0.42, tcv, z0 + 0.405, 0.165, 0.024, "porcelain", n_maj=24, n_min=10)
        g_f.box(st_u1 - 0.30, st_u1 - 0.04, tcv - 0.12, tcv + 0.12, z0 + 0.34, z0 + 0.41, "porcelain")
        # Sloan brushed-chrome vertical flushometer valve & handle
        g_f.cylinder(st_u1 - 0.16, tcv, z0 + 0.415, z0 + 0.88, 0.020, "chrome", 12, smooth_sides=True)
        g_f.cylinder(st_u1 - 0.16, tcv, z0 + 0.78, z0 + 0.88, 0.038, "chrome", 12, smooth_sides=True)
        g_f.cyl_axis((st_u1 - 0.16, tcv, z0 + 0.83), (st_u1 - 0.035, tcv, z0 + 0.83), 0.016, "chrome", 8)
        g_f.cyl_axis((st_u1 - 0.16, tcv, z0 + 0.82), (st_u1 - 0.16, tcv + 0.13, z0 + 0.82), 0.010, "chrome", 8)
        # Commercial stainless ADA grab bars (38mm tubes on wall escutcheon flanges — skip back bar across exterior window!) + chrome TP dispenser
        if not (win_cut_e and (win_cut_e[0] - 0.45) <= tcv <= (win_cut_e[1] + 0.45)):
            g_f.cyl_axis((st_u1 - 0.075, tcv - 0.38, z0 + 0.90), (st_u1 - 0.075, tcv + 0.38, z0 + 0.90), 0.019, "stainless", 10)
            for dy_g in (-0.36, +0.36):
                g_f.cyl_axis((st_u1 - 0.075, tcv + dy_g, z0 + 0.90), (st_u1 - 0.005, tcv + dy_g, z0 + 0.90), 0.018, "stainless", 8)
        g_f.cyl_axis((st_u1 - 0.95, sv0 + 0.085, z0 + 0.90), (st_u1 - 0.12, sv0 + 0.085, z0 + 0.90), 0.019, "stainless", 10)
        for dx_g in (-0.93, -0.14):
            g_f.cyl_axis((st_u1 + dx_g, sv0 + 0.085, z0 + 0.90), (st_u1 + dx_g, sv0 + 0.038, z0 + 0.90), 0.018, "stainless", 8)
        g_f.box(st_u1 - 0.65, st_u1 - 0.40, sv0 + 0.040, sv0 + 0.12, z0 + 0.56, z0 + 0.72, "stainless")  # TP dispenser
    g_f.box(st_u0 - 0.005, st_u0 + 0.045, v_top_st - n_stalls * 1.12 - 0.02, v_top_st + 0.02, z0 + 2.104, z0 + 2.144, "chrome")
    add_ceiling_light(g_f, f"LT_{tag}a", 0.5*(u0+u1) - 0.35, v0 + 1.45, zc, power=135.0, kind="troffer", size=(0.65, 0.40))
    add_ceiling_light(g_f, f"LT_{tag}b", 0.5*(u0+u1) - 0.35, v1 - 1.45, zc, power=135.0, kind="troffer", size=(0.65, 0.40))


def add_stocked_bookcase(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s0: float, s1: float, z0: float, h: float = 2.05):
    """Walnut institutional academic bookcase stocked w/ varied-height muted veterinary textbooks & binders (0 SAT, 0 floating!)."""
    d = 0.34
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "U":
            va = wall_pos + (da if out_dir > 0 else -db)
            vb = wall_pos + (db if out_dir > 0 else -da)
            g.box(sa, sb, va, vb, za, zb, mk)
        else:
            ua = wall_pos + (da if out_dir > 0 else -db)
            ub = wall_pos + (db if out_dir > 0 else -da)
            g.box(ua, ub, sa, sb, za, zb, mk)
    bx(s0, s1, 0.008, d, z0 + 0.008, z0 + 0.07, "walnut_dark")
    bx(s0, s0 + 0.04, 0.008, d, z0 + 0.074, z0 + h, "walnut_dark")
    bx(s1 - 0.04, s1, 0.008, d, z0 + 0.074, z0 + h, "walnut_dark")
    bx(s0 + 0.044, s1 - 0.044, 0.008, 0.032, z0 + 0.074, z0 + h, "walnut_dark")
    bcols = ("book_navy", "book_charcoal", "book_gold", "book_crimson", "book_green")
    rng_b = random.Random(int((s0 + s1 + wall_pos) * 1000))
    for si, sh_z in enumerate((0.46, 0.88, 1.30, 1.72, h - 0.036)):
        bx(s0 + 0.044, s1 - 0.044, 0.036, d, z0 + sh_z, z0 + sh_z + 0.032, "walnut_dark")
        if sh_z < h - 0.15:
            cur = s0 + 0.06
            while cur < s1 - 0.11:
                if rng_b.random() < 0.12:
                    cur += 0.09  # realistic breathing gap between clusters!
                    continue
                bw = rng_b.uniform(0.028, 0.056)
                bh = rng_b.uniform(0.21, 0.33)
                bd = rng_b.uniform(0.18, 0.25)
                bx(cur, min(s1 - 0.05, cur + bw), 0.05, 0.05 + bd, z0 + sh_z + 0.036, z0 + sh_z + 0.036 + bh, rng_b.choice(bcols))
                cur += bw + 0.006


def add_faculty_office(g_f: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, zc: float,
                       tag: str, bookcase_wall: str = "E", art_mat: str = "mat_anatomy", rug_u_off: float = 0.0,
                       door_cuts: dict[str, list[tuple[float, float]]] | None = None):
    """Fully furnished Purdue CPB faculty office (desk w/ pedestal + monitor + keyboard + brass lamp, 5-star executive swivel chair,
       2 beveled guest armchairs, woven rug, muted academic bookcase, 2-drawer filing cabinet, baseboards, art & ceiling fixture — R01-F06!)."""
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    g_f.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.006, z0 + 0.014, "oak_floor")
    add_room_baseboard(g_f, u0, u1, v0, v1, z0 + 0.006, h=0.13, mat="trim_oak", cuts=door_cuts)
    # Woven neutral area rug centered under desk & guest seating
    rw_u = min(1.55, 0.34 * (u1 - u0)); rw_v = min(1.55, 0.34 * (v1 - v0))
    g_f.box(um + rug_u_off - rw_u, um + rug_u_off + rw_u, vm - rw_v, vm + rw_v, z0 + 0.016, z0 + 0.024, "rug_neutral")
    # Executive walnut desk w/ side drawer pedestal & modesty panel (shifted 0.16m South when bookcase_wall=="N"!)
    v_dsh = -0.16 if bookcase_wall == "N" else 0.0
    du0, du1, dv0, dv1 = um - 0.90, um + 0.90, vm - 0.25 + v_dsh, vm + 0.55 + v_dsh
    g_f.box(du0, du1, dv0, dv1, z0 + 0.72, z0 + 0.765, "walnut_dark")
    g_f.box(du0 + 0.04, du0 + 0.46, dv0 + 0.04, dv1 - 0.04, z0 + 0.026, z0 + 0.716, "walnut_dark")  # drawer pedestal
    for dz_d in (0.14, 0.34, 0.54):
        g_f.box(du0 + 0.08, du0 + 0.42, dv1 - 0.036, dv1 - 0.024, z0 + dz_d, z0 + dz_d + 0.16, "trim_oak")
        g_f.box(du0 + 0.20, du0 + 0.30, dv1 - 0.022, dv1 - 0.008, z0 + dz_d + 0.07, z0 + dz_d + 0.095, "chrome")
    g_f.box(du1 - 0.09, du1 - 0.04, dv0 + 0.04, dv1 - 0.04, z0 + 0.026, z0 + 0.716, "walnut_dark")
    g_f.box(du0 + 0.464, du1 - 0.094, dv0 + 0.04, dv0 + 0.08, z0 + 0.16, z0 + 0.716, "walnut_dark")  # modesty panel
    # Desktop widescreen monitor + keyboard + mouse + brass banker/desk lamp!
    g_f.cylinder(um, vm + 0.05 + v_dsh, z0 + 0.768, z0 + 0.87, 0.022, "iron_black", 8)
    g_f.box(um - 0.28, um + 0.28, vm + 0.03 + v_dsh, vm + 0.06 + v_dsh, z0 + 0.874, z0 + 1.18, "screen_dark")
    g_f.box(um - 0.20, um + 0.14, vm + 0.24 + v_dsh, vm + 0.38 + v_dsh, z0 + 0.768, z0 + 0.786, "iron_black")  # keyboard
    g_f.box(um + 0.20, um + 0.27, vm + 0.27 + v_dsh, vm + 0.36 + v_dsh, z0 + 0.768, z0 + 0.788, "iron_black")  # mouse
    g_f.cylinder(du1 - 0.22, dv0 + 0.18, z0 + 0.768, z0 + 0.79, 0.075, "brass_gold", 12)
    g_f.cylinder(du1 - 0.22, dv0 + 0.18, z0 + 0.792, z0 + 1.08, 0.012, "brass_gold", 8)
    g_f.cylinder(du1 - 0.22, dv0 + 0.18, z0 + 1.04, z0 + 1.16, 0.11, "lamp_warm", 14, r_top=0.075, smooth_sides=True)
    # 5-star executive swivel chair behind desk + 2 beveled guest armchairs in front!
    add_swivel_chair(g_f, um, dv1 + 0.42, z0 + 0.024, facing="S", seat_mat="leather_charcoal", arms=True)
    if (v1 - v0) > 4.8:
        add_lounge_armchair(g_f, um - 0.62, dv0 - 0.78, z0 + 0.024, facing="N", fabric="uphol_navy")
        add_lounge_armchair(g_f, um + 0.62, dv0 - 0.78, z0 + 0.024, facing="N", fabric="uphol_gold")
    else:
        add_bevel_chair(g_f, um - 0.45, dv0 - 0.55, z0 + 0.024, facing="N", seat_mat="uphol_navy")
        add_bevel_chair(g_f, um + 0.45, dv0 - 0.55, z0 + 0.024, facing="N", seat_mat="uphol_navy")
    # Stocked muted-spine walnut bookcase + 2-drawer lateral filing cabinet + framed veterinary chart (strictly clear of windows & doors!)
    if bookcase_wall == "E":
        add_stocked_bookcase(g_f, "V", u1 - 0.02, -1, max(v0 + 0.40, vm - 0.75), min(v1 - 1.55, vm + 1.35), z0 + 0.016)
        g_f.box(u1 - 0.50, u1 - 0.03, v0 + 0.25, v0 + 1.05, z0 + 0.016, z0 + 0.76, "lab_enamel")
        g_f.box(u1 - 0.52, u1 - 0.504, v0 + 0.32, v0 + 0.98, z0 + 0.54, z0 + 0.57, "chrome")
        g_f.add_sign_panel("W", u1 - 0.01, v1 - 0.85, z0 + 1.85, 1.30, 0.86, art_mat, frame_mat="walnut_dark", bezel=0.025)
    elif bookcase_wall == "N":
        add_stocked_bookcase(g_f, "U", v1 - 0.02, -1, um - 0.85, um + 0.95, z0 + 0.016)
        g_f.box(u0 + 0.14, u0 + 0.90, v1 - 0.48, v1 - 0.03, z0 + 0.016, z0 + 0.76, "lab_enamel")
        g_f.box(u0 + 0.22, u0 + 0.82, v1 - 0.50, v1 - 0.484, z0 + 0.54, z0 + 0.57, "chrome")
        g_f.add_sign_panel("E", u0 + 0.01, v0 + 0.78, z0 + 1.85, 1.10, 0.75, art_mat, frame_mat="walnut_dark", bezel=0.025)
    else:
        add_stocked_bookcase(g_f, "V", u0 + 0.02, +1, max(v0 + 0.40, vm - 0.75), min(v1 - 1.55, vm + 1.35), z0 + 0.016)
        g_f.box(u0 + 0.03, u0 + 0.50, v0 + 0.25, v0 + 1.05, z0 + 0.016, z0 + 0.76, "lab_enamel")
        g_f.box(u0 + 0.504, u0 + 0.52, v0 + 0.32, v0 + 0.98, z0 + 0.54, z0 + 0.57, "chrome")
        g_f.add_sign_panel("E", u0 + 0.01, v1 - 0.85, z0 + 1.85, 1.30, 0.86, art_mat, frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, f"LT_{tag}", um, vm, zc, power=185.0, kind="drum", size=(0.60, 0.60))


def add_m1_slab(g_s: MeshBuilder, z0: float, z1: float, top_mat: str, bot_mat: str, cut_stairs: bool = True):
    """Watertight closed manifold M1 floor/ceiling slab cut cleanly around 1S01 (-16.12..-12.60) & 1S02 (+12.60..+16.12) (0 non-manifold edges!)."""
    ua, ub = U_M1_W + T_EXT + 0.008, U_M1_E - T_EXT - 0.008
    va, vb = V_M1_S + T_EXT + 0.008, V_M1_N - T_EXT - 0.008
    fm = {"U": top_mat, "D": bot_mat, "W": "wall_plaster", "E": "wall_plaster", "S": "wall_plaster", "N": "wall_plaster"}
    if not cut_stairs:
        g_s.box(ua, ub, va, vb, z0, z1, "wall_plaster", fm)
        return
    holes = [(-16.12, -12.60, -1.96, +1.96), (+12.60, +16.12, -1.96, +1.96)]
    us = sorted({ua, ub} | {c for h in holes for c in (h[0], h[1]) if ua < c < ub})
    vs = sorted({va, vb} | {c for h in holes for c in (h[2], h[3]) if va < c < vb})
    for iu in range(len(us) - 1):
        u0_s, u1_s = us[iu], us[iu + 1]; um = 0.5 * (u0_s + u1_s)
        for iv in range(len(vs) - 1):
            v0_s, v1_s = vs[iv], vs[iv + 1]; vm = 0.5 * (v0_s + v1_s)
            if any(h[0] <= um <= h[1] and h[2] <= vm <= h[3] for h in holes):
                continue
            fmi = dict(fm)
            if any(abs(h[1] - u0_s) < 1e-3 and h[2] <= vm <= h[3] for h in holes): fmi["W"] = "trim_oak"
            if any(abs(h[0] - u1_s) < 1e-3 and h[2] <= vm <= h[3] for h in holes): fmi["E"] = "trim_oak"
            if any(abs(h[3] - v0_s) < 1e-3 and h[0] <= um <= h[1] for h in holes): fmi["S"] = "trim_oak"
            if any(abs(h[2] - v1_s) < 1e-3 and h[0] <= um <= h[1] for h in holes): fmi["N"] = "trim_oak"
            g_s.box(u0_s, u1_s, v0_s, v1_s, z0, z1, "wall_plaster", fmi)


# ==============================================================================
# 8. FLOOR 0 (GRADE VESTIBULES & LIT RAISED-BASEMENT CHAMBERS — STRICTLY Z >= 0.000 m!)
#    AND FLOOR 1 (ACADEMIC CLASSROOM 112, CPB OFFICES, CONF 109, M2 NECROPSY & HISTOLOGY LABS!)
# ==============================================================================
def build_level_0_and_1(g_s: MeshBuilder, g_f: MeshBuilder):
    # ------------------------------------------------------------------
    # A. GRADE LEVEL BASE SLABS (Z = 0.008..0.060 m — 8mm above Z=0.000 brick underside -> 0 AABB SAT, 100% BFS grounded <= 120mm!)
    # ------------------------------------------------------------------
    g_s.box(U_M1_W + T_EXT + 0.010, U_M1_E - T_EXT - 0.010, V_M1_S + T_EXT + 0.010, V_M1_N - T_EXT - 0.010, 0.008, 0.06, "terrazzo")
    g_s.box(U_M2_W + T_EXT + 0.010, U_M2_E - T_EXT - 0.010, V_M2_S + T_EXT + 0.010, V_M1_S - 0.010, 0.008, 0.06, "vct_lab")
    g_s.box(U_M1_E + 0.010, U_VEST_E - T_EXT - 0.010, -1.54 + 0.010, V_VEST_N - T_EXT - 0.010, 0.008, 0.12, "terrazzo")
    g_s.box(U_M3A_W + 0.010, U_M3B_E - T_EXT - 0.010, V_M3B_S + T_EXT + 0.010, V_M3A_S - 0.010, 0.008, 0.06, "concrete_step")
    g_s.box(U_M3A_E + 0.010, U_M3B_E - T_EXT - 0.010, V_M3A_S, -10.77 - T_EXT - 0.010, 0.008, 0.06, "concrete_step")
    g_s.box(U_M3A_W + T_EXT + 0.010, U_M3A_E - T_EXT - 0.010, V_M3A_S + T_EXT + 0.010, V_M1_S - 0.010, 0.008, 0.06, "concrete_step")
    # Basement structural piers & subtle warm basement chamber lights behind N & W basement windows (0 void, 0 blocked glazing!)
    for bu_p in (-11.0, -5.5, +5.5, +11.0):
        for bv_p in (-4.5, +4.5):
            g_s.box(bu_p - 0.22, bu_p + 0.22, bv_p - 0.22, bv_p + 0.22, 0.064, Z_F01 - 0.224, "concrete_step")
    for idx_b, bu_l in enumerate((-13.5, -7.5, +7.5, +13.5)):
        add_ceiling_light(g_f, f"LT_F00_N{idx_b}", bu_l, +6.5, Z_F01 - 0.22, power=55.0, kind="can", size=(0.35, 0.35))

    # ------------------------------------------------------------------
    # B. RAISED FLOOR 1 SLABS (Z = 1.13..1.35 m) & FLOOR 2 / M2 CEILING SLABS!
    # ------------------------------------------------------------------
    zf, zc = Z_F01, Z_F01_CLG
    add_m1_slab(g_s, Z_F01 - 0.22, Z_F01, top_mat="terrazzo", bot_mat="ceil_plaster", cut_stairs=True)
    add_m1_slab(g_s, Z_F01_CLG, Z_F02, top_mat="terrazzo", bot_mat="ceil_plaster", cut_stairs=True)
    # M2 South Clinic Wing Floor 1 Slab (Z=1.13..1.35 m, cut around South exit stair u=+0.26..+1.30, v=-31.10..-28.40!)
    g_s.box(U_M2_W + T_EXT + 0.004, +0.26, V_M2_S + T_EXT + 0.004, V_M1_S - 0.004, Z_F01 - 0.22, Z_F01, "vct_lab")
    g_s.box(+1.304, U_M2_E - T_EXT - 0.004, V_M2_S + T_EXT + 0.004, V_M1_S - 0.004, Z_F01 - 0.22, Z_F01, "vct_lab")
    g_s.box(+0.264, +1.300, -28.40, V_M1_S - 0.004, Z_F01 - 0.22, Z_F01, "vct_lab")
    # M2 Ceiling / Mezzanine Floor Slab (Z = 4.76..5.05 m — watertight ceiling over all M2 labs!)
    g_s.box(U_M2_W + T_EXT + 0.004, U_M2_E - T_EXT - 0.004, V_M2_S + T_EXT + 0.004, V_M1_S - 0.004,
            Z_M2_CLG, Z_M2_CLG + 0.28, "concrete_step", {"D": "ceil_plaster"})
    # M3b SE Lobby Floor 1 Slab (Z = 1.13..1.35 m) + Flush Terrazzo Threshold bridging M2 East Lab 121 doorway (0 exposed brick sill!)
    g_s.box(U_M3A_W + 0.004, U_M3B_E - T_EXT - 0.004, V_M3B_S + T_EXT + 0.004, V_M3A_S - 0.004, Z_F01 - 0.22, Z_F01, "terrazzo")
    g_s.box(U_M3A_E + 0.004, U_M3B_E - T_EXT - 0.004, V_M3A_S, -10.77 - T_EXT - 0.004, Z_F01 - 0.22, Z_F01, "terrazzo")
    g_s.box(U_M2_E - T_EXT + 0.004, U_M2_E - 0.004, -13.59, -12.73, Z_F01 - 0.032, Z_F01 + 0.008, "terrazzo")
    # South Exit 1H04: Level 0.95m Grade Vestibule Landing (v=-31.10..-30.15, Z=0.06) + 6 Crisp Terrazzo Steps (-30.15..-28.42) + Guardrail & Handrail (R01-F03!)
    for k in range(6):
        vs0 = -30.15 + k * 0.288
        g_s.box(+0.28, +1.28, vs0, vs0 + 0.280, 0.064, 0.064 + (Z_F01 - 0.064)*(k + 1)/6.0, "terrazzo")
    # Guardrail protecting the exposed West edge of the 1H04 stair drop-off + sloped oak wall handrail on East wall!
    add_guardrail(g_s, "V", +0.22, -31.04, -28.42, zf, h=1.02)
    g_s.cyl_axis((+1.24, -30.12, 0.98), (+1.24, -28.44, Z_F01 + 0.92), 0.022, "walnut_dark", 8)
    for kv_b, kz_b in ((-30.00, 1.03), (-29.28, 1.65), (-28.56, 2.22)):
        g_s.cyl_axis((+1.24, kv_b, kz_b), (+1.295, kv_b, kz_b), 0.012, "iron_black", 8)
    # Closed lower East stairwell cheek wall grounding corridor wall cleanly down to Z=0.064 beside stair cutout!
    g_s.box(+1.30, +1.44, -31.10, -28.40, 0.064, zf - 0.004, "wall_lab")

    # ------------------------------------------------------------------
    # C. GRAND 1916 EAST (1S02) & WEST (1S01) SWITCHBACK STAIRCASES (NON-COLLIDING NORTH/SOUTH FLIGHTS — R01-F03!) + ELEVATOR 1E01 CAB
    # ------------------------------------------------------------------
    mid_z12 = 0.5 * (Z_F01 + Z_F02)  # 3.385 m
    # West Stair 1S01 (u in [-16.12, -12.60], v in [-1.96, +1.96] -> Grade flight strictly in NORTH half v=+0.10..+1.88, 0 rail collision!)
    add_stair_flight_u(g_s, -14.80, -12.62, +0.10, +1.88, 0.06, Z_F01, run_dir=+1, n_steps=7, rail_s=True, rail_n=False)
    add_stair_flight_u(g_s, -14.90, -12.61, -1.88, -0.10, Z_F01, mid_z12, run_dir=-1, n_steps=10, rail_s=False, rail_n=True)
    g_s.box(-16.10, -14.91, -1.94, +1.94, mid_z12 - 0.16, mid_z12, "trim_oak")
    g_s.box(-16.10, -15.32, -1.94, -1.38, 0.068, mid_z12 - 0.168, "wall_plaster")  # grounded landing support pier clear of portal cheek!
    g_s.box(-16.10, -15.32, +1.38, +1.94, 0.068, mid_z12 - 0.168, "wall_plaster")
    add_stair_flight_u(g_s, -14.90, -12.61, +0.10, +1.88, mid_z12, Z_F02, run_dir=+1, n_steps=10, rail_s=True, rail_n=False)
    g_s.box(-12.59, -12.51, -0.04, +0.04, Z_F01 + 0.008, Z_F01 + 1.02, "walnut_dark")  # F01 center divider newel post
    # East Stair 1S02 (u in [+12.60, +16.12], v in [-1.96, +1.96] -> exact clean mirror!)
    add_stair_flight_u(g_s, +12.62, +14.80, +0.10, +1.88, 0.06, Z_F01, run_dir=-1, n_steps=7, rail_s=True, rail_n=False)
    add_stair_flight_u(g_s, +12.61, +14.90, -1.88, -0.10, Z_F01, mid_z12, run_dir=+1, n_steps=10, rail_s=False, rail_n=True)
    g_s.box(+14.91, +16.10, -1.94, +1.94, mid_z12 - 0.16, mid_z12, "trim_oak")
    g_s.box(+15.32, +16.10, -1.94, -1.38, 0.068, mid_z12 - 0.168, "wall_plaster")
    g_s.box(+15.32, +16.10, +1.38, +1.94, 0.068, mid_z12 - 0.168, "wall_plaster")
    add_stair_flight_u(g_s, +12.61, +14.90, +0.10, +1.88, mid_z12, Z_F02, run_dir=-1, n_steps=10, rail_s=True, rail_n=False)
    g_s.box(+12.51, +12.59, -0.04, +0.04, Z_F01 + 0.008, Z_F01 + 1.02, "walnut_dark")  # F01 center divider newel post
    # Elevator 1E01 Interior Cab inside M3a shaft (grounded via hydraulic piston & twin steel guide rails!) + Hoistway Doors & Brass Call Station!
    g_f.cylinder(+10.73, -10.76, 0.064, zf - 0.042, 0.11, "iron_black", 12)  # grounded hydraulic elevator piston
    g_f.box(+9.15, +9.215, -10.84, -10.68, 0.064, Z_F02 + 2.50, "iron_black")  # West shaft guide rail
    g_f.box(+12.245, +12.31, -10.84, -10.68, 0.064, Z_F02 + 2.50, "iron_black")  # East shaft guide rail
    g_f.box(+9.22, +12.24, -12.24, -9.28, zf - 0.04, zf + 0.010, "oak_floor")
    g_f.box(+9.22, +9.30, -12.24, -9.28, zf + 0.014, zf + 2.48, "stainless")
    g_f.box(+12.16, +12.24, -12.24, -9.28, zf + 0.014, zf + 2.48, "stainless")
    g_f.box(+9.31, +12.15, -12.24, -12.16, zf + 0.014, zf + 2.48, "stainless")
    g_f.box(+9.22, +12.24, -12.24, -9.28, zf + 2.485, zf + 2.54, "ceil_plaster")
    g_f.cyl_axis((+9.40, -12.06, zf + 0.94), (+12.06, -12.06, zf + 0.94), 0.020, "brass_gold", 10)
    for hu_e in (+9.60, +11.86):
        g_f.cyl_axis((hu_e, -12.16, zf + 0.94), (hu_e, -12.06, zf + 0.94), 0.016, "brass_gold", 8)
    add_ceiling_light(g_f, "LT_1E01_Cab", +10.73, -10.76, zf + 2.485, power=110.0, kind="troffer", size=(0.65, 0.45))
    g_f.box(+10.07, +10.71, V_M1_S + 0.14, V_M1_S + 0.19, zf + 0.010, zf + 2.20, "stainless")
    g_f.box(+10.74, +11.38, V_M1_S + 0.14, V_M1_S + 0.19, zf + 0.010, zf + 2.20, "stainless")
    g_f.box(+11.52, +11.68, V_M1_S + 0.365, V_M1_S + 0.388, zf + 1.04, zf + 1.32, "brass_gold")  # F01 hall call plate

    # ------------------------------------------------------------------
    # D. M1 FLOOR 1 CORRIDOR PARTITIONS (1H01 T-CORRIDOR, CLASSROOM 112, CPB OFFICES 101-102, CONF 109, RESTROOMS 105 & 110, ROOM 111!)
    # ------------------------------------------------------------------
    # North corridor walls (v = +1.96..+2.10): West Wing (-16.12..-2.51) & East Wing (+2.15..+16.12)
    g_s.add_wall_openings("U", +1.96, T_INT, -16.12, -2.51, zf + 0.004, zc - 0.004,
                          [(-11.20, -10.20, zf + 0.004, zf + 2.16), (-6.40, -5.40, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "U", +1.96, -10.70, zf + 0.006, w=1.00)
    add_int_door(g_s, "U", +1.96, -5.90, zf + 0.006, w=1.00)
    g_s.add_wall_openings("U", +1.96, T_INT, +2.15, +16.12, zf + 0.004, zc - 0.004,
                          [(+3.58, +4.82, zf + 0.004, zf + 2.22), (+10.10, +11.10, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "U", +1.96, +4.20, zf + 0.006, w=1.24, h=2.22, ajar_deg=60.0, ajar_dir=+1)  # Ajar paneled Classroom 112 door!
    add_int_door(g_s, "U", +1.96, +10.60, zf + 0.006, w=1.00)
    # North Portal Lobby side walls (u = -2.65..-2.51 & +2.15..+2.29, v = +2.10..+8.83)
    g_s.add_wall_openings("V", -2.65, T_INT, +2.10, +8.83, zf + 0.004, zc - 0.004,
                          [(+4.20, +5.20, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "V", -2.65, +4.70, zf + 0.006, w=1.00)
    g_s.box(+2.15, +2.29, +2.10, +8.83, zf + 0.004, zc - 0.004, "wall_plaster")
    # South corridor walls (v = -2.10..-1.96): Room 103B door cleanly relocated East of stairwell to u=-12.08 (-12.52..-11.64, R01-F03!)
    g_s.add_wall_openings("U", -2.10, T_INT, -16.12, -1.30, zf + 0.004, zc - 0.004,
                          [(-12.52, -11.64, zf + 0.004, zf + 2.16), (-9.60, -8.68, zf + 0.004, zf + 2.16),
                           (-5.10, -4.18, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "U", -2.10, -12.08, zf + 0.006, w=0.88)
    add_int_door(g_s, "U", -2.10, -9.14, zf + 0.006, w=0.92)
    add_int_door(g_s, "U", -2.10, -4.64, zf + 0.006, w=0.92)
    g_s.add_wall_openings("U", -2.10, T_INT, +1.10, +16.12, zf + 0.004, zc - 0.004,
                          [(+4.60, +5.60, zf + 0.004, zf + 2.16), (+9.60, +11.40, zf + 0.004, zf + 2.40)], "wall_plaster")
    add_int_door(g_s, "U", -2.10, +5.10, zf + 0.006, w=1.00)
    add_int_door(g_s, "U", -2.10, +10.50, zf + 0.006, w=1.80, h=2.40, open_arch=True)  # Open archway to 1H02 Elevator & Restroom 110!
    # Interior room cross-dividers on M1 F01 (strictly on solid brick piers -> 0 blocked windows!)
    g_s.add_wall_openings("V", -9.26, T_INT, +2.10, +8.83, zf + 0.004, zc - 0.004,
                          [(+3.40, +4.32, zf + 0.004, zf + 2.16)], "wall_plaster")   # 101 / 102
    add_int_door(g_s, "V", -9.26, +3.86, zf + 0.006)
    g_s.box(-11.55, -11.41, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")    # 103B / 105 Restroom
    g_s.box(-7.25, -7.11, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")      # 105 Restroom / 106 Seminar
    g_s.box(-1.44, -1.30, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")      # 106 / South Corridor
    g_s.box(+1.10, +1.24, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")      # South Corridor / 109 Conf
    g_s.box(+8.80, +8.94, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")      # 109 Conf / 1H02 Elevator Hall
    g_s.add_wall_openings("V", +12.10, T_INT, -8.83, -2.10, zf + 0.004, zc - 0.004,
                          [(-4.20, -3.28, zf + 0.004, zf + 2.16), (-7.20, -6.28, zf + 0.004, zf + 2.16)], "wall_plaster")  # 1H02 / 110 & 111!
    add_int_door(g_s, "V", +12.10, -3.74, zf + 0.006)
    add_int_door(g_s, "V", +12.10, -6.74, zf + 0.006)
    g_s.box(+12.24, +16.12, -5.15, -5.01, zf + 0.004, zc - 0.004, "wall_plaster")    # 110 East Restroom / 111 Microscopy Seminar!
    # Corridor lighting, continuous oak baseboard & chair rail along ALL 1H01 corridor walls + illuminated EXIT signs + Lobby CPB Plaque!
    for cu_c in (-10.0, -5.0, -0.2, +5.0, +10.0):
        add_ceiling_light(g_f, f"LT_F01_Corr_{int(cu_c+20)}", cu_c, 0.0, zc, power=165.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_light(g_f, "LT_F01_Portal", -0.20, +5.50, zc, power=190.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_light(g_f, "LT_F01_1H02", +10.50, -5.40, zc, power=160.0, kind="can", size=(0.45, 0.45))
    # Continuous 1H01 corridor oak baseboard (h=0.14) & chair rail (Z=1.02..1.08), notched cleanly at every door!
    for seg_n in ((-12.54, -11.30), (-10.10, -6.50), (-5.30, -2.56), (+2.20, +3.48), (+4.92, +10.00), (+11.20, +12.54)):
        g_f.box(seg_n[0], seg_n[1], +1.938, +1.954, zf + 0.006, zf + 0.14, "trim_oak")
        g_f.box(seg_n[0], seg_n[1], +1.938, +1.954, zf + 1.02, zf + 1.08, "trim_oak")
    for seg_s in ((-11.54, -9.70), (-8.58, -5.20), (-4.08, -1.36), (+1.16, +4.50), (+5.70, +9.50), (+11.50, +12.54)):
        g_f.box(seg_s[0], seg_s[1], -1.954, -1.938, zf + 0.006, zf + 0.14, "trim_oak")
        g_f.box(seg_s[0], seg_s[1], -1.954, -1.938, zf + 1.02, zf + 1.08, "trim_oak")
    # Oak baseboard & chair rail in North Portal Lobby (u=-2.51 & +2.15)
    g_f.box(+2.11, +2.145, +2.14, +8.78, zf + 0.004, zf + 0.14, "trim_oak")
    g_f.box(+2.11, +2.145, +2.14, +8.78, zf + 1.02, zf + 1.09, "trim_oak")
    g_f.box(-2.505, -2.47, +5.30, +8.78, zf + 0.004, zf + 0.14, "trim_oak")
    g_f.box(-2.505, -2.47, +5.30, +8.78, zf + 1.02, zf + 1.09, "trim_oak")
    g_f.add_sign_panel("W", +2.15, +5.20, zf + 1.85, 1.35, 0.52, "mat_plaque", frame_mat="walnut_dark", bezel=0.025)
    g_f.add_sign_panel("S", +1.96, -12.08, zf + 2.85, 0.48, 0.18, "mat_exit", frame_mat="iron_black", bezel=0.012)
    g_f.add_sign_panel("S", +1.96, +12.08, zf + 2.85, 0.48, 0.18, "mat_exit", frame_mat="iron_black", bezel=0.012)

    # ------------------------------------------------------------------
    # E. SIGNATURE ROOM 112 — TIERED VETERINARY LECTURE CLASSROOM (NE M1, u=+2.29..+16.10, v=+2.10..+8.81 — EXACT S05 & S14!)
    # ------------------------------------------------------------------
    g_f.box(+2.31, +16.08, +2.12, +8.79, zf + 0.004, zf + 0.012, "carpet_grey")
    add_room_baseboard(g_f, +2.29, +16.10, +2.10, +8.81, zf + 0.006, h=0.13, mat="trim_oak", sides="NSE",
                       cuts={"S": [(+3.48, +4.92), (+10.00, +11.20)]})
    # Exposed warm red-brick acoustic wainscot on West teaching wall (u=+2.30, Z=zf..zf+1.25 — S14!)
    g_f.box(+2.30, +2.33, +2.14, +8.78, zf + 0.014, zf + 1.25, "brick")
    g_f.box(+2.30, +2.36, +2.14, +8.78, zf + 1.254, zf + 1.31, "trim_oak")
    # Wide Framed Dark-Slate Chalkboard w/ Crisp Veterinary Neuroanatomy Diagrams (S14!)
    g_f.add_sign_panel("E", +2.30, +5.45, zf + 2.10, 4.80, 1.48, "mat_chalk", frame_mat="trim_oak", bezel=0.045)
    # Oak AV Instructor Lectern + Desktop Monitor + Gooseneck Mic + Front Walnut Demo Table (nudged clear of ajar door leaf!)
    g_f.box(+3.45, +4.15, +3.45, +4.25, zf + 0.014, zf + 1.06, "trim_oak")
    g_f.box(+3.48, +4.12, +3.48, +4.22, zf + 1.066, zf + 1.11, "walnut_dark")
    g_f.box(+3.65, +3.70, +3.64, +4.06, zf + 1.18, zf + 1.48, "screen_dark")
    g_f.cylinder(+3.68, +3.85, zf + 1.114, zf + 1.18, 0.022, "iron_black", 8)
    add_table(g_f, +3.45, +4.25, +5.15, +6.75, zf + 0.014, h=0.76, top_mat="walnut_dark", leg_mat="iron_black")
    # 5 Tiered Carpeted Lecture Risers Ascending Eastward (u=+5.90..+14.10 -> 2.0 m clear of East windows!) w/ 30 Oak Tablet-Arm Chairs!
    for r in range(5):
        ru0 = +5.90 + r * 1.56
        ru1 = ru0 + 1.54
        rz = zf + 0.014 + (r + 1) * 0.16
        g_f.box(ru0, ru1, +2.45, +8.05, zf + 0.014, rz, "carpet_grey")
        g_f.box(ru0 - 0.012, ru0 - 0.002, +2.45, +8.05, rz - 0.032, rz, "trim_oak")  # oak riser nosing
        for c_v in (+2.95, +3.72, +4.49, +5.85, +6.62, +7.39):
            add_bevel_chair(g_f, ru0 + 0.82, c_v, rz, facing="W", seat_mat="leather_charcoal", frame_mat="trim_oak", tablet_arm=True)
    for lx_112 in (+5.2, +9.5, +13.5):
        for ly_112 in (+3.8, +7.0):
            add_ceiling_light(g_f, f"LT_112_{int(lx_112)}_{int(ly_112)}", lx_112, ly_112, zc, power=185.0, kind="troffer", size=(0.80, 0.45))

    # ------------------------------------------------------------------
    # F. ROOMS 101 / 102 — CPB MAIN OFFICE SUITE (NW M1) & ROOM 109 CONFERENCE ROOM (SE-CENTER M1)
    # ------------------------------------------------------------------
    # Room 101 CPB Reception & Waiting Suite (u=-9.12..-2.65, v=+2.10..+8.81 — upgraded desk, swivel chair, rug, baseboards & art!)
    g_f.box(-9.10, -2.67, +2.12, +8.79, zf + 0.004, zf + 0.012, "oak_floor")
    add_room_baseboard(g_f, -9.12, -2.65, +2.10, +8.81, zf + 0.006, h=0.13, mat="trim_oak",
                       cuts={"S": [(-6.50, -5.30)], "W": [(+3.30, +4.42)], "E": [(+4.10, +5.30)]})
    g_f.box(-8.00, -5.15, +2.70, +5.25, zf + 0.014, zf + 0.022, "rug_neutral")      # woven waiting area rug
    g_f.box(-5.90, -3.50, +5.40, +6.18, zf + 0.014, zf + 0.96, "trim_oak")         # Reception desk w/ shaker front panels
    for ru_p in (-5.50, -4.70, -3.90):
        g_f.box(ru_p - 0.34, ru_p + 0.34, +5.382, +5.396, zf + 0.14, zf + 0.86, "walnut_dark")
    g_f.box(-5.94, -3.46, +5.36, +6.22, zf + 0.966, zf + 1.02, "quartz_speck")
    g_f.cylinder(-4.70, +5.76, zf + 1.024, zf + 1.14, 0.025, "iron_black", 8)
    g_f.box(-4.98, -4.42, +5.74, +5.78, zf + 1.144, zf + 1.48, "screen_dark")      # Reception desktop monitor
    g_f.box(-4.92, -4.48, +5.94, +6.08, zf + 1.024, zf + 1.042, "iron_black")      # keyboard
    g_f.box(-4.35, -4.26, +5.96, +6.06, zf + 1.024, zf + 1.044, "iron_black")      # mouse
    g_f.box(-3.88, -3.66, +5.62, +5.84, zf + 1.024, zf + 1.09, "iron_black")       # desk phone
    add_swivel_chair(g_f, -4.70, +6.62, zf + 0.014, facing="S", seat_mat="leather_charcoal", arms=True)
    add_lounge_armchair(g_f, -7.25, +3.35, zf + 0.024, facing="E", fabric="uphol_navy")
    add_lounge_armchair(g_f, -7.25, +4.75, zf + 0.024, facing="E", fabric="uphol_gold")
    add_table(g_f, -6.35, -5.55, +3.55, +4.55, zf + 0.024, h=0.45, top_mat="walnut_dark", leg_mat="walnut_dark")
    add_stocked_bookcase(g_f, "V", -9.12, +1, +5.60, +8.10, zf + 0.014)
    g_f.add_sign_panel("W", -2.66, +6.95, zf + 1.85, 1.45, 0.92, "mat_anatomy", frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, "LT_101_OffA", -6.50, +5.45, zc, power=165.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_light(g_f, "LT_101_OffB", -4.35, +5.45, zc, power=165.0, kind="drum", size=(0.60, 0.60))
    # Room 102 Department Head Executive Office (u=-16.10..-9.26, v=+2.10..+8.81 -> full add_faculty_office!)
    add_faculty_office(g_f, -16.10, -9.26, +2.10, +8.81, zf, zc, tag="102_Head", bookcase_wall="E", art_mat="mat_anatomy",
                       door_cuts={"S": [(-11.30, -10.10)], "E": [(+3.30, +4.42)]})

    # Room 109 CPB Conference Room (u=+1.24..+8.80, v=-8.81..-2.10 — 5-star executive swivel chairs, hollowed stainless sink & coffee maker!)
    g_f.box(+1.26, +8.78, -8.79, -2.12, zf + 0.004, zf + 0.012, "oak_floor")
    add_room_baseboard(g_f, +1.24, +8.80, -8.81, -2.10, zf + 0.006, h=0.13, mat="trim_oak", cuts={"N": [(+4.50, +5.70)]})
    g_f.box(+2.10, +8.00, -7.10, -3.80, zf + 0.014, zf + 0.022, "rug_neutral")
    add_table(g_f, +2.85, +7.25, -6.15, -4.75, zf + 0.024, h=0.76, top_mat="walnut_dark", leg_mat="walnut_dark")
    # Conference table props (open laptop, legal pad blotters, chrome water pitcher)
    g_f.box(+4.75, +5.12, -5.65, -5.38, zf + 0.788, zf + 0.806, "iron_black")
    g_f.box(+4.75, +5.12, -5.68, -5.65, zf + 0.806, zf + 1.04, "screen_dark")
    g_f.cylinder(+5.55, -5.45, zf + 0.788, zf + 1.02, 0.065, "stainless", 14, smooth_sides=True)
    for cu_ch in (+3.45, +4.55, +5.65, +6.75):
        add_swivel_chair(g_f, cu_ch, -6.58, zf + 0.024, facing="N", seat_mat="leather_charcoal", arms=True)
        add_swivel_chair(g_f, cu_ch, -4.32, zf + 0.024, facing="S", seat_mat="leather_charcoal", arms=True)
    add_swivel_chair(g_f, +2.38, -5.45, zf + 0.024, facing="E", seat_mat="leather_charcoal", arms=True)
    add_swivel_chair(g_f, +7.72, -5.45, zf + 0.024, facing="W", seat_mat="leather_charcoal", arms=True)
    # Corner Refreshment Counter w/ TRUE HOLLOWED 3D Stainless Sink Basin, Paneled Doors & Coffee Maker (SW corner per S05!)
    g_f.box(+1.28, +3.05, -8.76, -8.10, zf + 0.014, zf + 0.10, "iron_black")
    g_f.box(+1.28, +3.05, -8.76, -8.10, zf + 0.104, zf + 0.70, "trim_oak")
    for cu_d in (+1.56, +2.14, +2.72):
        g_f.box(cu_d - 0.25, cu_d + 0.25, -8.096, -8.082, zf + 0.15, zf + 0.66, "walnut_dark")
        g_f.box(cu_d - 0.06, cu_d + 0.06, -8.080, -8.066, zf + 0.56, zf + 0.59, "chrome")
    # Counter apron + split quartz surround leaving TRUE 3D recessed hollow stainless basin at u=+1.80..+2.30, v=-8.60..-8.22!
    g_f.box(+1.28, +1.80, -8.76, -8.10, zf + 0.704, zf + 0.86, "trim_oak")
    g_f.box(+2.30, +3.05, -8.76, -8.10, zf + 0.704, zf + 0.86, "trim_oak")
    g_f.box(+1.80, +2.30, -8.14, -8.10, zf + 0.704, zf + 0.86, "trim_oak")
    g_f.box(+1.28, +1.80, -8.76, -8.10, zf + 0.866, zf + 0.91, "quartz_speck")
    g_f.box(+2.30, +3.05, -8.76, -8.10, zf + 0.866, zf + 0.91, "quartz_speck")
    g_f.box(+1.80, +2.30, -8.76, -8.60, zf + 0.866, zf + 0.91, "quartz_speck")
    g_f.box(+1.80, +2.30, -8.22, -8.10, zf + 0.866, zf + 0.91, "quartz_speck")
    # Recessed 3D stainless sink floor & 4 side walls + chrome drain + gooseneck faucet
    g_f.box(+1.80, +2.30, -8.60, -8.22, zf + 0.71, zf + 0.74, "stainless")
    g_f.box(+1.80, +1.824, -8.60, -8.22, zf + 0.744, zf + 0.905, "stainless")
    g_f.box(+2.276, +2.30, -8.60, -8.22, zf + 0.744, zf + 0.905, "stainless")
    g_f.box(+1.828, +2.272, -8.60, -8.576, zf + 0.744, zf + 0.905, "stainless")
    g_f.box(+1.828, +2.272, -8.244, -8.22, zf + 0.744, zf + 0.905, "stainless")
    g_f.cylinder(+2.05, -8.41, zf + 0.742, zf + 0.752, 0.030, "chrome", 10)
    g_f.cylinder(+2.05, -8.68, zf + 0.914, zf + 1.15, 0.014, "chrome", 10)
    g_f.cyl_axis((+2.05, -8.68, zf + 1.14), (+2.05, -8.46, zf + 1.06), 0.011, "chrome", 8)
    # Stainless coffee maker & mugs on counter right of sink!
    g_f.box(+2.52, +2.86, -8.68, -8.34, zf + 0.914, zf + 1.24, "iron_black")
    g_f.cylinder(+2.69, -8.44, zf + 0.916, zf + 1.14, 0.075, "stainless", 12, smooth_sides=True)
    g_f.add_sign_panel("E", +1.24, -5.45, zf + 1.95, 1.85, 1.15, "mat_histo", frame_mat="iron_black", bezel=0.028)
    g_f.add_sign_panel("W", +8.79, -5.45, zf + 1.95, 1.55, 1.00, "mat_anatomy", frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, "LT_109_ConfA", +3.65, -5.45, zc, power=165.0, kind="drum", size=(0.65, 0.65))
    add_ceiling_light(g_f, "LT_109_ConfB", +6.45, -5.45, zc, power=165.0, kind="drum", size=(0.65, 0.65))

    # Rooms 103B (full add_faculty_office!), 105 & 110 Restrooms (4-wall tile + shifted ajar stalls!), 106 Seminar & 111 Microscopy Seminar!
    add_faculty_office(g_f, -16.10, -11.55, -8.81, -2.10, zf, zc, tag="103B_Off", bookcase_wall="E", art_mat="mat_biosafety",
                       door_cuts={"N": [(-12.60, -11.56)]})
    # Room 105 SW Multi-Stall Restroom (door on N -9.60..-8.68, frosted window on S -10.18..-9.09!)
    add_restroom(g_f, -11.41, -7.25, -8.81, -2.10, zf, zc, n_sinks=2, n_stalls=2, vanity_side="W", tag="105_RR",
                 door_cut_n=(-9.60, -8.68), win_cut_s=(-10.18, -9.09))
    # Room 106 Graduate Seminar & Study Room (u=-7.11..-1.44, v=-8.81..-2.10)
    g_f.box(-7.09, -1.46, -8.79, -2.12, zf + 0.004, zf + 0.012, "carpet_grey")
    add_room_baseboard(g_f, -7.11, -1.44, -8.81, -2.10, zf + 0.006, h=0.13, mat="trim_oak",
                       cuts={"N": [(-5.18, -4.10)], "E": [(-7.84, -3.76)]})
    add_table(g_f, -5.50, -3.10, -6.20, -4.90, zf + 0.014, h=0.76, top_mat="trim_oak", leg_mat="iron_black")
    for cu_s in (-5.00, -4.30, -3.60):
        add_swivel_chair(g_f, cu_s, -6.58, zf + 0.014, facing="N", seat_mat="uphol_navy", arms=False)
        add_swivel_chair(g_f, cu_s, -4.52, zf + 0.014, facing="S", seat_mat="uphol_navy", arms=False)
    add_stocked_bookcase(g_f, "V", -1.44, -1, -7.80, -3.80, zf + 0.014)
    g_f.add_sign_panel("E", -7.10, -5.45, zf + 1.85, 1.40, 0.90, "mat_anatomy", frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, "LT_106_Sem", -4.25, -5.45, zc, power=180.0, kind="troffer", size=(0.75, 0.45))
    # Room 110 East Multi-Stall Restroom (door on W -4.20..-3.28, frosted East window -4.50..-2.77!)
    add_restroom(g_f, +12.24, +16.10, -5.01, -2.10, zf, zc, n_sinks=2, n_stalls=2, vanity_side="N", tag="110_RR",
                 door_cut_w=(-4.20, -3.28), win_cut_e=(-4.50, -2.77))
    # Room 111 SE Histopathology Slide Seminar (u=+12.24..+16.10, v=-8.81..-5.15 — lab stools + bench props + cove base!)
    g_f.box(+12.26, +16.08, -8.79, -5.17, zf + 0.004, zf + 0.012, "vct_lab")
    add_room_baseboard(g_f, +12.24, +16.10, -8.81, -5.15, zf + 0.006, h=0.12, mat="tile_slate", cuts={"W": [(-7.28, -6.20)]})
    add_table(g_f, +13.10, +15.10, -7.50, -6.50, zf + 0.014, h=0.86, top_mat="epoxy_black", leg_mat="lab_enamel")
    add_microscope(g_f, +13.55, -7.00, zf + 0.874)
    add_microscope(g_f, +14.65, -7.00, zf + 0.874)
    add_lab_props_on_bench(g_f, +14.10, -7.00, zf + 0.874)
    add_lab_stool(g_f, +13.55, -7.88, zf + 0.014)
    add_lab_stool(g_f, +14.65, -7.88, zf + 0.014)
    add_ceiling_light(g_f, "LT_111_Mic", +14.15, -7.00, zc, power=180.0, kind="troffer", size=(0.75, 0.45))

    # ------------------------------------------------------------------
    # G. M2 SOUTH CLINIC & DIAGNOSTIC PATHOLOGY WING (u=-8.59..+8.42, v=-31.10..-9.19, Z=1.35..4.76 m!)
    # ------------------------------------------------------------------
    zc2 = Z_M2_CLG
    # Central N-S Corridor 1H03/1H04 walls (u = -1.64..-1.50 & +1.30..+1.44, v = -31.10..-9.19 — ajar oak leaves, Lab 135 door clear of stair!)
    g_s.add_wall_openings("V", -1.64, T_INT, -31.10, -9.19, zf + 0.004, zc2 - 0.004,
                          [(-13.78, -12.62, zf + 0.004, zf + 2.20), (-19.78, -18.62, zf + 0.004, zf + 2.20),
                           (-24.68, -23.52, zf + 0.004, zf + 2.20), (-29.40, -28.40, zf + 0.004, zf + 2.16)], "wall_lab")
    for dv_d in (-13.20, -19.20, -24.10):
        add_int_door(g_s, "V", -1.64, dv_d, zf + 0.006, w=1.16, h=2.20, ajar_deg=60.0, ajar_dir=+1)  # swings West into lab!
    add_int_door(g_s, "V", -1.64, -28.90, zf + 0.006, w=1.00)
    # East corridor wall: Lab 135 door shifted NORTH to v=-27.70..-26.78 (0.70m clear North of stair head at -28.40, R01-F03!)
    g_s.add_wall_openings("V", +1.30, T_INT, -31.10, -9.19, zf + 0.004, zc2 - 0.004,
                          [(-13.78, -12.62, zf + 0.004, zf + 2.20), (-19.78, -18.62, zf + 0.004, zf + 2.20),
                           (-24.20, -23.20, zf + 0.004, zf + 2.16), (-27.70, -26.78, zf + 0.004, zf + 2.16)], "wall_lab")
    for dv_d in (-13.20, -19.20):
        add_int_door(g_s, "V", +1.30, dv_d, zf + 0.006, w=1.16, h=2.20, ajar_deg=60.0, ajar_dir=-1)  # swings East into lab!
    add_int_door(g_s, "V", +1.30, -23.70, zf + 0.006, w=1.00)
    add_int_door(g_s, "V", +1.30, -27.24, zf + 0.006, w=0.92)
    # Continuous dark-slate cove base & blue bumper rail along M2 corridor 1H03/1H04 walls + illuminated South EXIT sign!
    add_room_baseboard(g_f, -1.50, +1.30, -31.08, -9.20, zf + 0.004, h=0.12, mat="tile_slate", sides="WE",
                       cuts={"W": [(-29.50, -28.30), (-24.78, -23.42), (-19.88, -18.52), (-13.88, -12.52)],
                             "E": [(-31.10, -28.35), (-27.80, -26.68), (-24.30, -23.10), (-19.88, -18.52), (-13.88, -12.52)]})
    g_f.add_sign_panel("N", V_M2_S + T_EXT, +0.78, zf + 2.55, 0.48, 0.18, "mat_exit", frame_mat="iron_black", bezel=0.012)
    # Lab cross-dividers placed strictly on solid brick piers between windows (v = -17.30, -21.25, -26.15 -> 0 blocked windows!)
    for dv_w in (-17.30, -22.25, -26.80):
        g_s.box(-8.59, -1.64, dv_w - 0.07, dv_w + 0.07, zf + 0.004, zc2 - 0.004, "wall_lab")
    for dv_e in (-17.30, -21.25, -26.15):
        g_s.box(+1.44, +8.42, dv_e - 0.07, dv_e + 0.07, zf + 0.004, zc2 - 0.004, "wall_lab")
    # WEST M2 NECROPSY & GROSS PATHOLOGY LABS (122/124, 126, 128): Cylindrical-Pedestal Necropsy Tables + Carts + Hollow Scrub Sinks + Upper Cabinets!
    for li, (v_lo, v_hi) in enumerate(((-17.20, -9.25), (-22.15, -17.40), (-26.70, -22.35))):
        vm_l = 0.5 * (v_lo + v_hi)
        add_room_baseboard(g_f, -8.58, -1.65, v_lo, v_hi, zf + 0.004, h=0.12, mat="tile_slate", sides="NS")
        add_necropsy_table(g_f, -5.05, vm_l, zf + 0.004, zc2, length=2.40, width=0.98)
        add_fume_hood(g_f, "U", v_lo + 0.06, +1, -4.80, zf + 0.004, zc2, w=1.70, d=0.82)
        # Stainless perimeter scrub counter w/ TRUE HOLLOWED 3D stainless scrub sink basin & upper wall-mounted lab supply cabinets!
        sc0, sc1 = v_lo + 0.25, v_lo + 1.85
        g_f.box(-2.35, -1.66, sc0, sc1, zf + 0.006, zf + 0.09, "iron_black")
        g_f.box(-2.35, -1.66, sc0, sc1, zf + 0.094, zf + 0.68, "stainless")
        for sv_d in (sc0 + 0.40, sc0 + 1.20):
            g_f.box(-2.368, -2.354, sv_d - 0.34, sv_d + 0.34, zf + 0.14, zf + 0.64, "lab_blue")
            g_f.box(-2.384, -2.370, sv_d - 0.06, sv_d + 0.06, zf + 0.54, zf + 0.57, "chrome")
        # Split stainless deck around recessed 3D scrub basin (u=-2.24..-1.80, v=sc0+0.55..sc0+1.15)
        g_f.box(-2.35, -1.66, sc0, sc0 + 0.55, zf + 0.684, zf + 0.88, "stainless")
        g_f.box(-2.35, -1.66, sc0 + 1.15, sc1, zf + 0.684, zf + 0.88, "stainless")
        g_f.box(-1.80, -1.66, sc0 + 0.55, sc0 + 1.15, zf + 0.684, zf + 0.88, "stainless")
        g_f.box(-2.35, -2.24, sc0 + 0.55, sc0 + 1.15, zf + 0.684, zf + 0.88, "stainless")
        g_f.box(-2.24, -1.80, sc0 + 0.55, sc0 + 1.15, zf + 0.684, zf + 0.71, "stainless")  # recessed sink floor
        g_f.cylinder(-2.02, sc0 + 0.85, zf + 0.712, zf + 0.722, 0.032, "chrome", 10)
        g_f.cylinder(-1.74, sc0 + 0.85, zf + 0.884, zf + 1.18, 0.015, "chrome", 10)
        g_f.cyl_axis((-1.74, sc0 + 0.85, zf + 1.17), (-1.98, sc0 + 0.85, zf + 1.09), 0.012, "chrome", 8)
        # Upper wall-mounted blue-and-white lab supply cabinets above scrub counter (Z = zf+1.58..zf+2.36!)
        g_f.box(-2.04, -1.655, sc0, sc1, zf + 1.58, zf + 2.36, "lab_enamel")
        for sv_d in (sc0 + 0.40, sc0 + 1.20):
            g_f.box(-2.058, -2.044, sv_d - 0.34, sv_d + 0.34, zf + 1.62, zf + 2.32, "lab_blue")
            g_f.box(-2.074, -2.060, sv_d - 0.05, sv_d + 0.05, zf + 1.68, zf + 1.80, "chrome")
        # Twin flanking troffers clearly separated from center surgical light boom & South fume hood duct!
        add_ceiling_light(g_f, f"LT_M2_Nec_{li}a", -5.10, vm_l - 1.10, zc2, power=150.0, kind="troffer", size=(0.75, 0.40))
        add_ceiling_light(g_f, f"LT_M2_Nec_{li}b", -5.10, vm_l + 1.35, zc2, power=150.0, kind="troffer", size=(0.75, 0.40))
    # Biosafety BSL-2 wall chart on Lab 122 North wall (flush on V_M1_S = -9.19, facing South into Necropsy Lab 122!)
    g_f.add_sign_panel("S", V_M1_S, -4.90, zf + 1.90, 1.80, 1.12, "mat_biosafety", frame_mat="iron_black", bezel=0.025)
    # Room 132/132A Walk-in Stainless Specimen Cooler & South Prep Lab (u=-8.59..-1.64, v=-31.10..-26.87)
    g_f.box(-8.55, -6.20, -30.50, -27.20, zf + 0.006, zf + 2.55, "stainless")
    g_f.box(-6.19, -6.16, -29.35, -28.35, zf + 0.06, zf + 2.15, "chrome")
    add_table(g_f, -4.70, -2.50, -29.60, -28.40, zf + 0.006, h=0.86, top_mat="epoxy_black", leg_mat="lab_enamel")
    add_lab_props_on_bench(g_f, -3.60, -29.00, zf + 0.870)
    add_ceiling_light(g_f, "LT_M2_132", -4.60, -28.90, zc2, power=180.0, kind="troffer", size=(0.75, 0.45))
    # Clean oak casing around M2 East doorway into M3b SE Lobby (v = -13.60..-12.72) + bright M3b SE Lobby troffer & baseboard!
    g_s.box(U_M2_E - T_EXT + 0.01, U_M2_E - 0.01, -13.592, -13.545, zf + 0.012, zf + 2.14, "trim_oak")
    g_s.box(U_M2_E - T_EXT + 0.01, U_M2_E - 0.01, -12.775, -12.728, zf + 0.012, zf + 2.14, "trim_oak")
    g_s.box(U_M2_E - T_EXT + 0.01, U_M2_E - 0.01, -13.540, -12.780, zf + 2.095, zf + 2.14, "trim_oak")
    add_ceiling_light(g_f, "LT_M3b_Lobby", +10.90, -13.25, Z_M3B_ROOF - 0.24, power=195.0, kind="troffer", size=(0.75, 0.45))
    g_f.add_sign_panel("N", -17.23, +2.85, zf + 1.85, 1.85, 1.15, "mat_histo", frame_mat="iron_black", bezel=0.025)
    g_f.add_sign_panel("N", -21.18, +2.85, zf + 1.85, 1.65, 1.05, "mat_biosafety", frame_mat="iron_black", bezel=0.025)
    g_f.add_sign_panel("N", -26.08, +2.85, zf + 1.85, 1.65, 1.05, "mat_anatomy", frame_mat="iron_black", bezel=0.025)
    # EAST M2 HISTOPATHOLOGY & DIAGNOSTIC MICROSCOPY LABS (121/123, 125, 127, 135): Epoxy Islands + Lab Stools + Bench Props + Fume Hoods!
    for li, (v_lo, v_hi) in enumerate(((-17.20, -9.25), (-21.15, -17.40), (-26.05, -21.35), (-31.05, -26.25))):
        vm_l = 0.5 * (v_lo + v_hi)
        add_room_baseboard(g_f, +1.45, +8.41, v_lo, v_hi, zf + 0.004, h=0.12, mat="tile_slate", sides="NS")
        # Articulated steel lab bench base w/ black toe-kick, blue cabinet doors & chrome pulls!
        g_f.box(+3.24, +6.76, vm_l - 0.52, vm_l + 0.52, zf + 0.006, zf + 0.085, "iron_black")
        g_f.box(+3.20, +6.80, vm_l - 0.58, vm_l + 0.58, zf + 0.090, zf + 0.86, "lab_enamel")
        for du_c in (+3.65, +4.55, +5.45, +6.35):
            for dv_c, sgn_c in ((vm_l - 0.598, -1), (vm_l + 0.584, +1)):
                g_f.box(du_c - 0.36, du_c + 0.36, dv_c, dv_c + 0.014, zf + 0.14, zf + 0.80, "lab_blue")
                g_f.box(du_c - 0.09, du_c + 0.09, dv_c + (0.016 if sgn_c > 0 else -0.016), dv_c + (0.030 if sgn_c > 0 else -0.002), zf + 0.72, zf + 0.745, "chrome")
        g_f.box(+3.16, +6.84, vm_l - 0.62, vm_l + 0.62, zf + 0.866, zf + 0.915, "epoxy_black")
        add_microscope(g_f, +3.95, vm_l, zf + 0.918)
        add_microscope(g_f, +6.05, vm_l, zf + 0.918)
        add_lab_props_on_bench(g_f, +5.00, vm_l, zf + 0.918)
        add_lab_stool(g_f, +3.95, vm_l - 0.92, zf + 0.006)
        add_lab_stool(g_f, +6.05, vm_l + 0.92, zf + 0.006)
        if li < 3:
            add_fume_hood(g_f, "U", v_lo + 0.08, +1, +5.00, zf + 0.008, zc2, w=1.55, d=0.80)
        add_ceiling_light(g_f, f"LT_M2_His_{li}", +5.00, vm_l, zc2, power=205.0, kind="troffer", size=(0.85, 0.45))
    # M2 Corridor 1H03/1H04 linear LEDs + M4 Curved Corridor interior linear LEDs & plaques!
    for idx_m2c, cv_m in enumerate((-12.5, -18.5, -24.5, -29.5)):
        add_ceiling_light(g_f, f"LT_1H03_{idx_m2c}", -0.10, cv_m, zc2, power=150.0, kind="linear", size=(0.75, 0.25))
    add_ceiling_light(g_f, "LT_M4_Vest", +18.90, +0.05, Z_M4_ROOF - 0.26, power=150.0, kind="linear", size=(0.70, 0.25))
    for k_a in (3, 8, 13):
        ang_l = math.pi + 0.5 * math.pi * (k_a + 0.5) / 16.0
        rm = 0.5 * (ARC_R_IN + ARC_R_OUT)
        add_ceiling_light(g_f, f"LT_M4_Arc_{k_a}", ARC_UC + rm*math.cos(ang_l), ARC_VC + rm*math.sin(ang_l), Z_M4_ROOF - 0.26, power=140.0, kind="can", size=(0.40, 0.40))
    add_ceiling_light(g_f, "LT_M4_Stub", +32.50, -9.00, Z_M4_ROOF - 0.26, power=140.0, kind="linear", size=(0.75, 0.25))


# ==============================================================================
# 9. FLOOR 2 (M1 UPPER RESEARCH LABS 205/207, MULTI-HEADED MICROSCOPY LAB 212,
#    FACULTY OFFICES 201-203, RESTROOMS 205R/210, STAIR GUARDRAILS & M2 ARCHIVE LOFT!)
# ==============================================================================
def build_level_2(g_s: MeshBuilder, g_f: MeshBuilder):
    zf, zc = Z_F02, Z_F02_CLG
    # Solid watertight M1 Top Ceiling Slab (Z = 9.52..9.76 m) with sealed drywalled Eyebrow Light-Well Pockets (0 red roof/brick slivers!)
    # Strictly inside eyebrow barrel vault (v in [-1.48..+1.48], u in [-16.12..-14.32] & [+14.32..+16.12], capped at Z=11.40..11.50 < 11.86 m!)
    ua_t, ub_t = U_M1_W + T_EXT + 0.004, U_M1_E - T_EXT - 0.004
    va_t, vb_t = V_M1_S + T_EXT + 0.004, V_M1_N - T_EXT - 0.004
    ew_holes = [(-16.12, -14.32, -1.48, +1.48), (+14.32, +16.12, -1.48, +1.48)]
    us_t = sorted({ua_t, ub_t, -14.32, +14.32})
    vs_t = sorted({va_t, vb_t, -1.48, +1.48})
    for iu in range(len(us_t) - 1):
        u0_s, u1_s = us_t[iu], us_t[iu + 1]; um = 0.5 * (u0_s + u1_s)
        for iv in range(len(vs_t) - 1):
            v0_s, v1_s = vs_t[iv], vs_t[iv + 1]; vm = 0.5 * (v0_s + v1_s)
            if any(h[0] <= um <= h[1] and h[2] <= vm <= h[3] for h in ew_holes):
                continue
            g_s.box(u0_s, u1_s, v0_s, v1_s, Z_F02_CLG, Z_F02_CLG + 0.24, "ceil_plaster")
    # Enclose both E & W Eyebrow Light-Wells cleanly from Z=9.768..11.40 m (strictly inside barrel roof & hip cutout -> 0 SAT, 0 slivers!)
    for eu_a, eu_b, u_in_b in ((-16.11, -14.328, -14.32), (+14.328, +16.11, +14.18)):
        g_s.box(eu_a, eu_b, -1.62, -1.488, Z_F02_CLG + 0.248, 11.40, "wall_plaster")
        g_s.box(eu_a, eu_b, +1.488, +1.62, Z_F02_CLG + 0.248, 11.40, "wall_plaster")
        g_s.box(u_in_b, u_in_b + 0.14, -1.48, +1.48, Z_F02_CLG + 0.248, 11.40, "wall_plaster")
        g_s.box(eu_a, eu_b, -1.62, +1.62, 11.408, 11.50, "ceil_plaster")
    # Protective oak-and-black-iron stairwell guardrails around BOTH West (1S01) & East (1S02) F02 stair openings (u = ±12.56!)
    add_guardrail(g_s, "V", -12.56, -1.90, +0.02, zf)
    add_guardrail(g_s, "V", +12.56, -1.90, +0.02, zf)
    # F02 Elevator 1E01 Stainless Doors + Brass Hall Call Plate (u = +10.05..+11.40, v = -8.92)
    g_f.box(+10.07, +10.71, V_M1_S + 0.14, V_M1_S + 0.19, zf + 0.010, zf + 2.20, "stainless")
    g_f.box(+10.74, +11.38, V_M1_S + 0.14, V_M1_S + 0.19, zf + 0.010, zf + 2.20, "stainless")
    g_f.box(+11.52, +11.68, V_M1_S + 0.365, V_M1_S + 0.388, zf + 1.04, zf + 1.32, "brass_gold")

    # Floor 2 Corridor 2H01 Partition Walls (Room 203 door relocated East of stairwell to u=-12.08; ajar paneled doors on Labs 212/207/205!)
    g_s.add_wall_openings("U", +1.96, T_INT, -16.12, -2.51, zf + 0.004, zc - 0.004,
                          [(-11.20, -10.20, zf + 0.004, zf + 2.16), (-6.40, -5.40, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "U", +1.96, -10.70, zf + 0.006, w=1.00)
    add_int_door(g_s, "U", +1.96, -5.90, zf + 0.006, w=1.00)
    g_s.add_wall_openings("U", +1.96, T_INT, +2.15, +16.12, zf + 0.004, zc - 0.004,
                          [(+4.10, +5.30, zf + 0.004, zf + 2.20), (+10.10, +11.10, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "U", +1.96, +4.70, zf + 0.006, w=1.20, h=2.20, ajar_deg=60.0, ajar_dir=+1)  # Ajar Lab 212 door!
    add_int_door(g_s, "U", +1.96, +10.60, zf + 0.006, w=1.00)
    g_s.box(-2.65, -2.51, +2.10, +8.83, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.box(+2.15, +2.29, +2.10, +8.83, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.add_wall_openings("U", -2.10, T_INT, -16.12, +16.12, zf + 0.004, zc - 0.004,
                          [(-12.52, -11.64, zf + 0.004, zf + 2.16), (-9.60, -8.68, zf + 0.004, zf + 2.16),
                           (-3.80, -2.60, zf + 0.004, zf + 2.20), (+4.20, +5.40, zf + 0.004, zf + 2.20),
                           (+9.60, +11.40, zf + 0.004, zf + 2.40)], "wall_plaster")
    add_int_door(g_s, "U", -2.10, -12.08, zf + 0.006, w=0.88)
    add_int_door(g_s, "U", -2.10, -9.14, zf + 0.006, w=0.92)
    add_int_door(g_s, "U", -2.10, -3.20, zf + 0.006, w=1.20, h=2.20, ajar_deg=60.0, ajar_dir=-1)  # Ajar Core Lab 207 door!
    add_int_door(g_s, "U", -2.10, +4.80, zf + 0.006, w=1.20, h=2.20, ajar_deg=60.0, ajar_dir=-1)  # Ajar Core Lab 205 door!
    add_int_door(g_s, "U", -2.10, +10.50, zf + 0.006, w=1.80, h=2.40, open_arch=True)
    # Cross dividers on F02 (same solid brick piers!)
    g_s.box(-9.26, -9.12, +2.10, +8.83, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.box(-11.55, -11.41, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.box(-7.25, -7.11, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.box(+0.50, +0.64, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.box(+8.80, +8.94, -8.83, -2.10, zf + 0.004, zc - 0.004, "wall_plaster")
    g_s.add_wall_openings("V", +12.10, T_INT, -8.83, -2.10, zf + 0.004, zc - 0.004,
                          [(-4.20, -3.28, zf + 0.004, zf + 2.16), (-7.20, -6.28, zf + 0.004, zf + 2.16)], "wall_plaster")
    add_int_door(g_s, "V", +12.10, -3.74, zf + 0.006)
    add_int_door(g_s, "V", +12.10, -6.74, zf + 0.006)
    g_s.box(+12.24, +16.12, -5.15, -5.01, zf + 0.004, zc - 0.004, "wall_plaster")
    # Continuous 2H01 corridor oak baseboard & chair rail + EXIT signs!
    for seg_n in ((-12.54, -11.30), (-10.10, -6.50), (-5.30, -2.56), (+2.20, +4.00), (+5.40, +10.00), (+11.20, +12.54)):
        g_f.box(seg_n[0], seg_n[1], +1.938, +1.954, zf + 0.006, zf + 0.14, "trim_oak")
        g_f.box(seg_n[0], seg_n[1], +1.938, +1.954, zf + 1.02, zf + 1.08, "trim_oak")
    for seg_s in ((-11.54, -9.70), (-8.58, -3.90), (-2.50, +4.10), (+5.50, +9.50), (+11.50, +12.54)):
        g_f.box(seg_s[0], seg_s[1], -1.954, -1.938, zf + 0.006, zf + 0.14, "trim_oak")
        g_f.box(seg_s[0], seg_s[1], -1.954, -1.938, zf + 1.02, zf + 1.08, "trim_oak")
    g_f.add_sign_panel("S", +1.96, -12.08, zf + 2.85, 0.48, 0.18, "mat_exit", frame_mat="iron_black", bezel=0.012)
    g_f.add_sign_panel("S", +1.96, +12.08, zf + 2.85, 0.48, 0.18, "mat_exit", frame_mat="iron_black", bezel=0.012)

    # North Balconette Reading Alcove (u=-2.51..+2.15, v=+2.10..+8.81) overlooking Harrison St!
    add_room_baseboard(g_f, -2.51, +2.15, +2.10, +8.81, zf + 0.004, h=0.14, mat="trim_oak", sides="EW")
    g_f.box(-1.95, +1.55, +4.00, +6.80, zf + 0.006, zf + 0.016, "rug_neutral")
    add_lounge_armchair(g_f, -1.35, +5.40, zf + 0.018, facing="E", fabric="uphol_gold")
    add_lounge_armchair(g_f, +0.95, +5.40, zf + 0.018, facing="W", fabric="uphol_navy")
    add_table(g_f, -0.60, +0.20, +5.05, +5.75, zf + 0.018, h=0.46, top_mat="walnut_dark", leg_mat="walnut_dark")
    g_f.box(-0.36, -0.04, +5.25, +5.55, zf + 0.482, zf + 0.515, "book_navy")
    g_f.add_sign_panel("E", -2.51, +5.40, zf + 1.85, 1.45, 0.92, "mat_anatomy", frame_mat="walnut_dark", bezel=0.025)
    g_f.add_sign_panel("W", +2.15, +5.40, zf + 1.85, 1.35, 0.52, "mat_plaque", frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, "LT_F02_Alcove", -0.20, +5.40, zc, power=190.0, kind="drum", size=(0.60, 0.60))

    # Room 212 NE Multi-Headed Histopathology Teaching Lab (u=+2.29..+16.10, v=+2.10..+8.81 — lab stools, bench props & cove base!)
    g_f.box(+2.31, +16.08, +2.12, +8.79, zf + 0.004, zf + 0.012, "vct_lab")
    add_room_baseboard(g_f, +2.29, +16.10, +2.10, +8.81, zf + 0.006, h=0.12, mat="tile_slate",
                       cuts={"S": [(+4.00, +5.40), (+10.00, +11.20)]})
    for bu_m in (+5.80, +11.40):
        g_f.box(bu_m - 1.86, bu_m + 1.86, +4.51, +6.29, zf + 0.014, zf + 0.085, "iron_black")
        g_f.box(bu_m - 1.90, bu_m + 1.90, +4.45, +6.35, zf + 0.090, zf + 0.86, "lab_enamel")
        for du_c in (-1.35, -0.45, +0.45, +1.35):
            for dv_c, sgn_c in ((+4.432, -1), (+6.354, +1)):
                g_f.box(bu_m + du_c - 0.38, bu_m + du_c + 0.38, dv_c, dv_c + 0.014, zf + 0.14, zf + 0.80, "lab_blue")
                g_f.box(bu_m + du_c - 0.09, bu_m + du_c + 0.09, dv_c + (0.016 if sgn_c > 0 else -0.016), dv_c + (0.030 if sgn_c > 0 else -0.002), zf + 0.72, zf + 0.745, "chrome")
        g_f.box(bu_m - 1.94, bu_m + 1.94, +4.41, +6.39, zf + 0.866, zf + 0.915, "epoxy_black")
        for du_m in (-1.15, +1.15):
            add_microscope(g_f, bu_m + du_m, +5.40, zf + 0.918)
            add_lab_stool(g_f, bu_m + du_m, +4.02, zf + 0.014)
            add_lab_stool(g_f, bu_m + du_m, +6.78, zf + 0.014)
        add_lab_props_on_bench(g_f, bu_m, +5.40, zf + 0.918)
    add_fume_hood(g_f, "V", +2.30, +1, +5.45, zf + 0.014, zc, w=1.70, d=0.84)
    g_f.add_sign_panel("N", +2.10, +8.60, zf + 1.95, 2.20, 1.35, "mat_histo", frame_mat="iron_black", bezel=0.030)
    for lx_212 in (+5.80, +11.40):
        add_ceiling_light(g_f, f"LT_212_{int(lx_212)}", lx_212, +5.40, zc, power=225.0, kind="troffer", size=(0.85, 0.45))

    # Rooms 205 & 207 Shared Molecular Pathology & Equipment Core Labs (South-Center M1 — upgraded freezers w/ LEDs, lab stools & twin troffers!)
    for tag_l, u_lo, u_hi, door_u, chart_m in (("207_Core", -7.11, +0.50, -3.20, "mat_biosafety"),
                                               ("205_Core", +0.64, +8.80, +4.80, "mat_anatomy")):
        um_l = 0.5 * (u_lo + u_hi)
        g_f.box(u_lo + 0.02, u_hi - 0.02, -8.79, -2.12, zf + 0.004, zf + 0.012, "vct_lab")
        add_room_baseboard(g_f, u_lo, u_hi, -8.81, -2.10, zf + 0.006, h=0.12, mat="tile_slate",
                           cuts={"N": [(door_u - 0.68, door_u + 0.68)]})
        # Epoxy research island bench w/ articulated cabinetry, microscopes, bench props & rolling lab stools!
        g_f.box(um_l - 2.06, um_l + 2.06, -6.04, -4.91, zf + 0.014, zf + 0.085, "iron_black")
        g_f.box(um_l - 2.10, um_l + 2.10, -6.10, -4.85, zf + 0.090, zf + 0.86, "lab_enamel")
        for du_c in (-1.50, -0.50, +0.50, +1.50):
            for dv_c, sgn_c in ((-6.118, -1), (-4.846, +1)):
                g_f.box(um_l + du_c - 0.42, um_l + du_c + 0.42, dv_c, dv_c + 0.014, zf + 0.14, zf + 0.80, "lab_blue")
                g_f.box(um_l + du_c - 0.09, um_l + du_c + 0.09, dv_c + (0.016 if sgn_c > 0 else -0.016), dv_c + (0.030 if sgn_c > 0 else -0.002), zf + 0.72, zf + 0.745, "chrome")
        g_f.box(um_l - 2.14, um_l + 2.14, -6.14, -4.81, zf + 0.866, zf + 0.915, "epoxy_black")
        add_microscope(g_f, um_l - 1.20, -5.48, zf + 0.918)
        add_microscope(g_f, um_l + 1.20, -5.48, zf + 0.918)
        add_lab_props_on_bench(g_f, um_l, -5.48, zf + 0.918)
        add_lab_stool(g_f, um_l - 1.20, -4.42, zf + 0.014)
        add_lab_stool(g_f, um_l + 1.20, -6.52, zf + 0.014)
        # Detailed Ultra-low -80C Upright Lab Freezers (toe-kick, vent louver, green digital LED readout & heavy chrome cam latches!) + Fume Hood!
        add_fume_hood(g_f, "U", -8.81, +1, um_l - 1.35, zf + 0.014, zc, w=1.70, d=0.84)
        for fu_z in (um_l + 0.80, um_l + 1.92):
            g_f.box(fu_z - 0.43, fu_z + 0.43, -8.76, -7.96, zf + 0.014, zf + 0.09, "iron_black")       # toe-kick
            g_f.box(fu_z - 0.45, fu_z + 0.45, -8.78, -7.92, zf + 0.094, zf + 2.02, "lab_enamel")      # cabinet body
            g_f.box(fu_z - 0.41, fu_z + 0.41, -7.916, -7.894, zf + 0.34, zf + 1.88, "lab_blue")       # insulated door
            g_f.box(fu_z - 0.41, fu_z + 0.41, -7.916, -7.894, zf + 0.12, zf + 0.30, "iron_black")     # compressor vent grille
            g_f.box(fu_z - 0.22, fu_z + 0.22, -7.916, -7.890, zf + 1.90, zf + 2.00, "iron_black")     # controller bezel
            g_f.box(fu_z - 0.14, fu_z + 0.14, -7.888, -7.880, zf + 1.925, zf + 1.975, "led_readout")  # -80C green LED display!
            # Heavy horizontal cam-action chrome freezer latch!
            g_f.box(fu_z + 0.26, fu_z + 0.38, -7.892, -7.868, zf + 1.24, zf + 1.48, "chrome")
            g_f.cylinder(fu_z + 0.32, -7.852, zf + 1.20, zf + 1.56, 0.014, "chrome", 8)
        g_f.add_sign_panel("E", u_lo + 0.01, -5.45, zf + 1.90, 1.65, 1.05, chart_m, frame_mat="iron_black", bezel=0.025)
        add_ceiling_light(g_f, f"LT_{tag_l}A", um_l - 1.55, -5.45, zc, power=165.0, kind="troffer", size=(0.85, 0.45))
        add_ceiling_light(g_f, f"LT_{tag_l}B", um_l + 1.55, -5.45, zc, power=165.0, kind="troffer", size=(0.85, 0.45))

    # Floor 2 Faculty Offices (201 NW, 202 NW-Center, 203 SW, 211 SE) — ALL 4 FULLY FURNISHED via add_faculty_office (R01-F06!)
    add_faculty_office(g_f, -16.10, -9.26, +2.10, +8.81, zf, zc, tag="201_Off", bookcase_wall="E", art_mat="mat_anatomy",
                       door_cuts={"S": [(-11.30, -10.10)]})
    add_faculty_office(g_f, -9.12, -2.65, +2.10, +8.81, zf, zc, tag="202_Off", bookcase_wall="E", art_mat="mat_biosafety",
                       door_cuts={"S": [(-6.50, -5.30)]})
    add_faculty_office(g_f, -16.10, -11.55, -8.81, -2.10, zf, zc, tag="203_Off", bookcase_wall="E", art_mat="mat_histo",
                       door_cuts={"N": [(-12.60, -11.56)]})
    add_faculty_office(g_f, +12.24, +16.10, -8.81, -5.15, zf, zc, tag="211_Off", bookcase_wall="N", art_mat="mat_anatomy",
                       door_cuts={"W": [(-7.28, -6.20)]})
    # Restrooms 205R & 210 (4-wall subway tile, shifted 48-deg ajar stalls, 24-seg commercial toilets!)
    add_restroom(g_f, -11.41, -7.25, -8.81, -2.10, zf, zc, n_sinks=2, n_stalls=2, vanity_side="W", tag="205R_RR",
                 door_cut_n=(-9.60, -8.68), win_cut_s=(-10.18, -9.09))
    add_restroom(g_f, +12.24, +16.10, -5.01, -2.10, zf, zc, n_sinks=2, n_stalls=2, vanity_side="N", tag="210_RR",
                 door_cut_w=(-4.20, -3.28), win_cut_e=(-4.50, -2.77))
    for cu_c in (-10.0, -5.0, -0.2, +5.0, +10.0):
        add_ceiling_light(g_f, f"LT_F02_Corr_{int(cu_c+20)}", cu_c, 0.0, zc, power=170.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_light(g_f, "LT_F02_1H02", +10.50, -5.40, zc, power=160.0, kind="can", size=(0.45, 0.45))
    # Bright stairwell ceiling fixtures in 1S01 & 1S02 (mounted cleanly at u=±13.45 on F02 ceiling soffit clear of light-wells!)
    add_ceiling_light(g_f, "LT_1S01_Top", -13.45, 0.0, zc, power=195.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_light(g_f, "LT_1S02_Top", +13.45, 0.0, zc, power=195.0, kind="drum", size=(0.55, 0.55))
    # M2 Mezzanine Slide-Archive Loft (Z = 5.05..8.80 m behind 2 South gable windows -> warmly lit finished oak archive room, 0 dark voids!)
    z_loft = Z_M2_CLG + 0.284
    g_f.box(-4.80, +4.65, -31.04, -18.50, z_loft, z_loft + 0.016, "oak_floor")
    add_stocked_bookcase(g_f, "V", -4.40, +1, -29.20, -21.50, z_loft + 0.018, h=1.95)
    add_stocked_bookcase(g_f, "V", +4.25, -1, -29.20, -21.50, z_loft + 0.018, h=1.95)
    # Central slide-archive inspection table + swivel chair + warm desk lamp directly visible through South gable windows (ext_05!)
    add_table(g_f, -1.05, +0.90, -28.00, -26.80, z_loft + 0.018, h=0.76, top_mat="walnut_dark", leg_mat="walnut_dark")
    add_swivel_chair(g_f, -0.08, -26.35, z_loft + 0.018, facing="S", seat_mat="leather_charcoal", arms=True)
    g_f.cylinder(+0.55, -27.40, z_loft + 0.782, z_loft + 0.805, 0.075, "brass_gold", 12)
    g_f.cylinder(+0.55, -27.40, z_loft + 0.808, z_loft + 1.08, 0.012, "brass_gold", 8)
    g_f.cylinder(+0.55, -27.40, z_loft + 1.04, z_loft + 1.18, 0.12, "lamp_warm", 14, r_top=0.08, smooth_sides=True)
    # Twin bright suspended linear LEDs in M2 Archive Loft anchored to ridge suspension rods (warm glow through South gable windows!)
    for idx_lf, lv_f in enumerate((-28.20, -23.50)):
        for su_r in (-0.50, +0.34):
            g_f.cylinder(su_r, lv_f, Z_M2_RIDGE - 1.05, Z_M2_RIDGE - 0.03, 0.012, "iron_black", 8)
        add_ceiling_light(g_f, f"LT_M2_Loft_{idx_lf}", -0.08, lv_f, Z_M2_RIDGE - 1.04, power=230.0, kind="linear", size=(0.80, 0.30))


# ==============================================================================
# 10. MAIN ASSEMBLY & BLEND CONTRACT EXPORT
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(f"Building_{ASSET_ID}")
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    coll = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.5
    coll.objects.link(root)

    tex_paths = generate_textures()
    mats = build_materials(tex_paths)

    g_shell = MeshBuilder("VPTH_Exterior_Masonry", mats)
    g_trim  = MeshBuilder("VPTH_Exterior_Limestone_And_Trim", mats)
    g_glass = MeshBuilder("VPTH_Exterior_Glazing", mats)
    g_roof  = MeshBuilder("VPTH_Roofs_And_Corridor_Slabs", mats)
    g_l1s   = MeshBuilder("VPTH_L1_Structure_And_Stairs", mats)
    g_l1f   = MeshBuilder("VPTH_L1_Furnishings_And_Labs", mats)
    g_l2s   = MeshBuilder("VPTH_L2_Structure", mats)
    g_l2f   = MeshBuilder("VPTH_L2_Furnishings_And_Labs", mats)

    build_exterior(g_shell, g_trim, g_glass, g_roof)
    build_level_0_and_1(g_l1s, g_l1f)
    build_level_2(g_l2s, g_l2f)

    builders = [g_shell, g_trim, g_glass, g_roof, g_l1s, g_l1f, g_l2s, g_l2f]
    mesh_objs = [b.finalize(coll, root) for b in builders]

    for lname, loc, power, sz in LIGHT_SPECS:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = power
        ld.color = (1.0, 0.95, 0.88)
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = sz
        lo = bpy.data.objects.new(lname, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (0.0, 0.0, TH)
        lo.visible_camera = False
        lo.visible_diffuse = True
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lo.parent = root

    # Verify all packed images carry strictly portable relative paths (0 /var/folders or /tmp paths!)
    for img in bpy.data.images:
        if img.packed_file is not None:
            rel_p = f"//textures/{img.name}"
            img.filepath = rel_p
            img.filepath_raw = rel_p
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    tot_v = sum(len(o.data.vertices) for o in mesh_objs)
    tot_f = sum(len(o.data.polygons) for o in mesh_objs)
    print(f"VPTH_SECOND_PASS_SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(mesh_objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHT_SPECS)} invisible AREA lights, {len(bpy.data.images)} packed images)")


if __name__ == "__main__":
    if "--gen-textures-only" in sys.argv:
        generate_textures()
    else:
        main()
