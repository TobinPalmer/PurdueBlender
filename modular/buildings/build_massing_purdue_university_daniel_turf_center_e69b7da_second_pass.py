#!/usr/bin/env python3
"""
Second-pass museum-grade builder for R222 Purdue University Daniel Turf Center
(William H. Daniel Turfgrass Research & Diagnostic Center, DANL, Building #1352,
Purdue GIS FID 208, 1340 Cherry Lane, West Lafayette, IN 47907-2019).

Preserves exact campus world-space identity placement (FID 208 footprint,
X in [-1408.48, -1363.88], Y in [1609.49, 1627.13], Z >= 0.000 m),
scene name 'Building_massing_purdue_university_daniel_turf_center_e69b7da',
sole collection 'Asset_massing_purdue_university_daniel_turf_center_e69b7da',
and single identity root empty
'AssetRoot_massing_purdue_university_daniel_turf_center_e69b7da' at (0, 0, 0).

Architecture calibrated to S01-S06 primary sources (daniel_center_exterior_2011_janddturf.jpg,
gis_fid208_aerial_overlay.png, esri_world_imagery_daniel_center.jpg,
synthesis_feasibility_image_2.png background, Purdue GIS FID 208, Purdue HLA & MRTF):
  - Single-story (NUM_LEVELS=1, zero basement) 43.55 m x 15.30 m pre-engineered
    agricultural steel research center + centered 4.23 m x 2.39 m South gabled
    entrance canopy/porch + 1.05 m x 3.92 m East sheltered exit/utility alcove.
  - Photogrammetry-calibrated 3.85 m wall eave / 6.40 m 4:12 standing-ribbed
    off-white/cream metal gable roof w/ deep 0.55 m N/S eave overhangs (producing
    the authentic upper wall shadow from S01!), 0.40 m gable rake overhangs,
    continuous ridge cap, eave gutters, downspouts & gable attic vent louvers.
  - Warm putty-beige vertical standing-ribbed steel siding (#C2BFA8) over a
    concrete stem-wall foundation skirt, dark-bronze vertical double-hung windows,
    centered South glazed steel entry + sidelite + porch welcome plaque + rooted
    sculpted evergreen foundation hedges, West 3.8m x 3.0m sectional overhead
    mower-shop door + personnel shop door, and East exit alcove + twin HVAC condensers.
  - Complete walkable furnished single-story interior (zero basement):
      1. Central Reception Entry Lobby & Turfgrass Display Gallery
      2. East 70-Seat Turfgrass Extension Classroom & Seminar Hall
      3. MRTF Board / Research Conference Room
      4. 3 Facility Manager / Faculty / Graduate Offices
      5. Men's & Women's Commercial ADA Restrooms
      6. Turfgrass Diagnostic & Soil Pathology Laboratory
      7. West High-Bay Open-to-Truss Turfgrass Equipment & Mower Maintenance Shop
"""

import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

ASSET_ID = "massing_purdue_university_daniel_turf_center_e69b7da"
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# ---------------------------------------------------------------------------
# EXACT FID 208 WORLD-SPACE CONSTANTS (Campus World Coordinates, Z >= 0.000 m)
# ---------------------------------------------------------------------------
# Main structural footprint (43.55 m E-W x 15.30 m N-S)
BX0, BX1 = -1408.480, -1364.930
BY0, BY1 = 1611.830, 1627.130
Y_RIDGE = 0.5 * (BY0 + BY1)  # 1619.480 m

# Centered South Gabled Entrance Canopy/Porch (exact FID 208 South bump!)
PX0, PX1 = -1388.534, -1384.304  # 4.230 m wide
PY0, PY1 = 1609.489, BY0         # 2.341 m deep
P_XC = 0.5 * (PX0 + PX1)         # -1386.419 m

# East Utility/Exit Alcove Bump (exact FID 208 East bump!)
EX0, EX1 = BX1, -1363.876        # 1.054 m deep
EY0, EY1 = 1617.510, 1621.434    # 3.924 m wide

# Vertical dimensions (photogrammetry-calibrated from S01 at 27.0 px/m + GIS Extrution=14ft)
F1_TOP = 0.100       # Interior finished floor slab top
ACT_Z = 3.150        # Acoustic ceiling height in finished East/Central/Lab rooms
Z_EAVE = 3.850       # Main steel wall eave height
Z_RIDGE = 6.400      # 4:12 gable roof ridge height (rise = 2.55 m over 7.65 m half-span)
ROOF_THICK = 0.180   # Insulated standing-ribbed steel roof deck thickness
WALL_T = 0.240       # Insulated steel-stud & ribbed-panel exterior wall thickness
WALL_INT = 0.140     # Interior partition thickness
OVERHANG_NS = 0.550  # Deep N/S eave overhang (casts authentic S01 upper wall shadow!)
OVERHANG_EW = 0.360  # Gable rake overhang on West & East ends

# Interior zone X dividers
X_SHOP_WALL = -1397.500   # Separates West High-Bay Mower Shop from Lab/Restrooms
X_CORR_W = -1389.000      # West edge of Central Lobby & North Offices
X_LOBBY_E = -1383.500     # East edge of Central Lobby
X_CLASS_WALL = -1377.500  # Separates Offices/Conference from East 70-Seat Classroom
# Central E-W corridor Y bounds (between South rooms and North rooms)
Y_CORR_S = 1617.650
Y_CORR_N = 1619.450


def z_roof_at(y):
    """Outer roof plane Z along the symmetric 4:12 E-W gable roof."""
    half = 0.5 * (BY1 - BY0)
    dy = abs(y - Y_RIDGE)
    return Z_RIDGE - (Z_RIDGE - Z_EAVE) * (dy / half)


# ---------------------------------------------------------------------------
# PACKED PORTABLE RGBA PROCEDURAL TEXTURES (ZERO EXTERNAL PATHS!)
# ---------------------------------------------------------------------------
TEXTURES = {}
MATS = {}


def make_packed_image(name, rgba_float):
    """Create a 100% portable packed RGBA datablock with //textures/<name>.png."""
    h, w, _ = rgba_float.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True, float_buffer=False)
    flat = np.clip(rgba_float[::-1, :, :], 0.0, 1.0).astype(np.float32).ravel()
    img.pixels.foreach_set(flat)
    img.file_format = "PNG"
    img.pack()
    img.filepath = f"//textures/{name}.png"
    img.filepath_raw = f"//textures/{name}.png"
    if img.packed_files:
        img.packed_files[0].filepath = f"//textures/{name}.png"
    TEXTURES[name] = img
    return img


# Crisp 5x7 bitmap font for high-resolution 2x-supersampled signage & displays
FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10011","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "0": ["01110","10011","10101","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["01110","10000","11110","10001","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    "&": ["01100","10010","10100","01000","10101","10010","01101"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    ":": ["00000","01100","01100","00000","01100","01100","00000"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "%": ["11001","11010","00100","00100","01011","10011","00000"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


def draw_text(img, text, cx, cy, scale, color):
    """Draw centered uppercase crisp text into an (H,W,4) float RGBA buffer."""
    H, W, _ = img.shape
    text = text.upper()
    cw = 6 * scale
    tw = len(text) * cw - scale
    x0 = int(cx - tw * 0.5)
    y0 = int(cy - 3.5 * scale)
    for i, ch in enumerate(text):
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gx = x0 + i * cw
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    px0, px1 = max(0, gx + c * scale), min(W, gx + (c + 1) * scale)
                    py0, py1 = max(0, y0 + r * scale), min(H, y0 + (r + 1) * scale)
                    if px1 > px0 and py1 > py0:
                        img[py0:py1, px0:px1, :3] = color[:3]
                        img[py0:py1, px0:px1, 3] = 1.0


def generate_all_textures():
    """Generate all packed RGBA architectural & graphic textures for DANL."""
    rng = np.random.default_rng(208)

    # 1. Vertical Standing-Ribbed Putty-Beige Steel Siding (matches S01 #C2BFA8!)
    W, H = 1024, 1024
    col = np.zeros((H, W, 4), dtype=np.float32)
    bmp = np.zeros((H, W, 4), dtype=np.float32)
    base = np.array([0.44, 0.43, 0.35], dtype=np.float32)  # rich warm putty-beige siding (#B2B09E under sunlight!)
    col[:, :, :3] = base
    col[:, :, 3] = 1.0
    bmp[:, :, :3] = 0.50
    bmp[:, :, 3] = 1.0
    # 8 standing ribs per tile (tile = 2.4 m -> 0.30 m exact rib pitch matching agricultural steel!)
    n_ribs = 8
    pitch = W // n_ribs
    for r_i in range(n_ribs):
        x0 = r_i * pitch
        # Slight panel-to-panel tonal shift + subtle vertical brushed metal grain
        tone = rng.uniform(-0.015, 0.015)
        col[:, x0:x0 + pitch, :3] += tone
        # Raised trapezoidal rib profile (bright crest + crisp shadow flanks + minor mid-stiffener beads!)
        col[:, x0:x0 + 5, :3] *= 0.72
        col[:, x0 + 5:x0 + 13, :3] *= 1.06
        col[:, x0 + 13:x0 + 19, :3] *= 0.80
        bmp[:, x0 + 4:x0 + 14, :3] = 0.92
        bmp[:, x0:x0 + 4, :3] = 0.20
        bmp[:, x0 + 14:x0 + 19, :3] = 0.25
        # Subtle twin intermediate pencil ribs between major ribs
        for mx in (x0 + pitch // 3, x0 + (2 * pitch) // 3):
            col[:, mx:mx + 3, :3] *= 0.93
            bmp[:, mx:mx + 3, :3] = 0.65
    # Subtle micro-weathering noise
    n_v = rng.normal(0.0, 0.008, (H, W, 1)).astype(np.float32)
    col[:, :, :3] = np.clip(col[:, :, :3] + n_v, 0.0, 1.0)
    make_packed_image("danl_metal_siding_albedo", col)
    make_packed_image("danl_metal_siding_bump", bmp)

    # 2. Bright Cream/Off-White Standing-Ribbed Metal Roof (matches S01/S03!)
    rcol = np.zeros((H, W, 4), dtype=np.float32)
    rbmp = np.zeros((H, W, 4), dtype=np.float32)
    rbase = np.array([0.66, 0.63, 0.55], dtype=np.float32)  # bright warm off-white metal roof w/ crisp ribs!
    rcol[:, :, :3] = rbase
    rcol[:, :, 3] = 1.0
    rbmp[:, :, :3] = 0.48
    rbmp[:, :, 3] = 1.0
    for r_i in range(n_ribs):
        x0 = r_i * pitch
        rcol[:, x0:x0 + pitch, :3] += rng.uniform(-0.012, 0.012)
        rcol[:, x0:x0 + 5, :3] *= 0.78
        rcol[:, x0 + 5:x0 + 13, :3] *= 1.04
        rcol[:, x0 + 13:x0 + 18, :3] *= 0.84
        rbmp[:, x0 + 4:x0 + 14, :3] = 0.95
        rbmp[:, x0:x0 + 4, :3] = 0.18
        rbmp[:, x0 + 14:x0 + 18, :3] = 0.22
    rcol[:, :, :3] = np.clip(rcol[:, :, :3] + rng.normal(0.0, 0.006, (H, W, 1)), 0.0, 1.0)
    make_packed_image("danl_metal_roof_albedo", rcol)
    make_packed_image("danl_metal_roof_bump", rbmp)

    # 3. White Ribbed Interior Shop Liner Panel (West High-Bay Mower Shop!)
    scol = np.zeros((H, W, 4), dtype=np.float32)
    scol[:, :, :3] = np.array([0.82, 0.82, 0.80], dtype=np.float32)
    scol[:, :, 3] = 1.0
    for r_i in range(n_ribs):
        x0 = r_i * pitch
        scol[:, x0:x0 + 4, :3] *= 0.86
        scol[:, x0 + 12:x0 + 16, :3] *= 0.90
    make_packed_image("danl_shop_liner_albedo", scol)

    # 4. Warm Quarter-Sawn Oak Plank Flooring (Lobby, Corridor, Offices)
    def make_wood_tex(name, rgb, var, planks=10, seed=41):
        rr = np.random.default_rng(seed)
        wc = np.zeros((512, 512, 4), dtype=np.float32)
        wb = np.full((512, 512, 4), 0.5, dtype=np.float32)
        wc[:, :, 3] = 1.0; wb[:, :, 3] = 1.0
        ph = 512 // planks
        for p in range(planks):
            y0, y1 = p * ph, (p + 1) * ph if p < planks - 1 else 512
            tone = 1.0 + rr.uniform(-var, var)
            col_p = np.array(rgb, dtype=np.float32) * tone
            # Fine longitudinal wood fibers (no wavy bands!)
            yy = np.linspace(0, 1, y1 - y0)[:, None]
            xx = np.linspace(0, 1, 512)[None, :]
            grain = 0.03 * np.sin(yy * 90.0 + rr.uniform(0, 6.28)) + 0.02 * rr.normal(0, 1, (y1 - y0, 512))
            for ch in range(3):
                wc[y0:y1, :, ch] = np.clip(col_p[ch] + grain, 0.02, 0.98)
            wb[y0:y1, :, :3] = np.clip(0.55 + grain * 1.5, 0.1, 0.9)[:, :, None]
            # Crisp plank seam & staggered butt joint
            wc[y0:y0 + 2, :, :3] *= 0.55
            wb[y0:y0 + 2, :, :3] = 0.15
            bx = int((p * 173 + 91) % 440) + 36
            wc[y0:y1, bx:bx + 2, :3] *= 0.58
            wb[y0:y1, bx:bx + 2, :3] = 0.18
        make_packed_image(f"{name}_albedo", wc)
        make_packed_image(f"{name}_bump", wb)

    make_wood_tex("danl_oak_floor", (0.48, 0.34, 0.20), 0.11, planks=12, seed=101)
    make_wood_tex("danl_walnut", (0.24, 0.14, 0.08), 0.07, planks=8, seed=102)

    # 5. Commercial Carpet Tile Texture (Classroom & Conference Room — warm charcoal-slate weave!)
    cc = np.zeros((512, 512, 4), dtype=np.float32)
    cb = np.full((512, 512, 4), 0.5, dtype=np.float32)
    cc[:, :, 3] = 1.0; cb[:, :, 3] = 1.0
    for ty in range(2):
        for tx in range(2):
            y0, y1 = ty * 256, (ty + 1) * 256
            x0, x1 = tx * 256, (tx + 1) * 256
            alt = 1.03 if (tx + ty) % 2 == 0 else 0.96
            base_c = np.array([0.16, 0.18, 0.17], dtype=np.float32) * alt
            weave = rng.normal(0.0, 0.015, (256, 256, 1)).astype(np.float32)
            cc[y0:y1, x0:x1, :3] = np.clip(base_c + weave, 0.03, 0.5)
            cb[y0:y1, x0:x1, :3] = np.clip(0.5 + weave * 8.0, 0.2, 0.8)
            cc[y0:y0 + 2, x0:x1, :3] *= 0.72
            cc[y0:y1, x0:x0 + 2, :3] *= 0.72
    make_packed_image("danl_carpet_albedo", cc)
    make_packed_image("danl_carpet_bump", cb)

    # 6. Glossy 3x6 White Subway Tile (ADA Restrooms)
    st = np.full((512, 512, 4), 0.90, dtype=np.float32); st[:, :, 3] = 1.0
    sb = np.full((512, 512, 4), 0.78, dtype=np.float32); sb[:, :, 3] = 1.0
    rows_t, cols_t = 16, 8
    rh, cw_t = 512 // rows_t, 512 // cols_t
    for r in range(rows_t):
        y0 = r * rh
        st[y0:y0 + 3, :, :3] = 0.62
        sb[y0:y0 + 3, :, :3] = 0.18
        off = (cw_t // 2) if (r % 2 == 1) else 0
        for c in range(cols_t):
            x0 = (c * cw_t + off) % 512
            st[y0:y0 + rh, x0:min(512, x0 + 3), :3] = 0.62
            sb[y0:y0 + rh, x0:min(512, x0 + 3), :3] = 0.18
    make_packed_image("danl_subway_albedo", st)
    make_packed_image("danl_subway_bump", sb)

    # 7. 2x4 Acoustic Ceiling Tile Grid (ACT)
    ac = np.full((512, 512, 4), 0.88, dtype=np.float32); ac[:, :, 3] = 1.0
    ac[:, :, :3] += rng.normal(0.0, 0.012, (512, 512, 1))
    ac[0:6, :, :3] = 0.72; ac[256:262, :, :3] = 0.72
    ac[:, 0:6, :3] = 0.72
    make_packed_image("danl_act_ceiling", ac)

    # 8. Graphic Signage & Turfgrass Research Displays (All right-reading UV 0..1!)
    # 8a. Exterior South Porch Welcome & Address Plaque (dark bronze w/ Purdue Gold border & crisp text!)
    ep = np.zeros((320, 960, 4), dtype=np.float32); ep[:, :, :3] = (0.09, 0.09, 0.08); ep[:, :, 3] = 1.0
    ep[10:18, 10:950, :3] = (0.78, 0.62, 0.28); ep[302:310, 10:950, :3] = (0.78, 0.62, 0.28)
    ep[10:310, 10:18, :3] = (0.78, 0.62, 0.28); ep[10:310, 942:950, :3] = (0.78, 0.62, 0.28)
    draw_text(ep, "WILLIAM H. DANIEL", 480, 88, 6, (0.86, 0.72, 0.36))
    draw_text(ep, "TURFGRASS RESEARCH & DIAGNOSTIC CENTER", 480, 175, 4, (0.94, 0.93, 0.88))
    draw_text(ep, "1340 CHERRY LANE  -  PURDUE UNIVERSITY", 480, 248, 3, (0.76, 0.68, 0.44))
    make_packed_image("danl_ext_sign", ep)

    # 8b. Classroom Projection Screen (Purdue Turfgrass Field Day & IPM Curriculum)
    cs = np.zeros((512, 1024, 4), dtype=np.float32); cs[:, :, :3] = (0.06, 0.11, 0.08); cs[:, :, 3] = 1.0
    cs[0:64, :, :3] = (0.12, 0.12, 0.10)
    cs[60:66, :, :3] = (0.82, 0.65, 0.28)
    draw_text(cs, "PURDUE TURFGRASS RESEARCH & DIAGNOSTICS", 512, 32, 4, (0.88, 0.72, 0.34))
    # Draw crisp USGA Putting Green Root-Zone cross-section diagram on left + turf trial bar chart on right!
    cs[110:155, 80:460, :3] = (0.14, 0.44, 0.16)   # Bentgrass turf canopy
    cs[155:270, 80:460, :3] = (0.74, 0.66, 0.46)   # 12" USGA sand/peat rootzone mix
    cs[270:335, 80:460, :3] = (0.45, 0.44, 0.42)   # 4" pea gravel drainage blanket
    cs[335:410, 80:460, :3] = (0.28, 0.22, 0.17)   # Compacted subgrade + drain tile
    draw_text(cs, "USGA PUTTING GREEN PROFILE", 270, 445, 3, (0.90, 0.92, 0.88))
    # Bar chart of fungicide / cultivar trials on right half
    bars = [(0.78, (0.24, 0.68, 0.32)), (0.64, (0.34, 0.74, 0.40)), (0.88, (0.82, 0.66, 0.26)),
            (0.52, (0.26, 0.56, 0.72)), (0.72, (0.24, 0.68, 0.32))]
    for bi, (bh, bc) in enumerate(bars):
        bx0 = 560 + bi * 76
        by0 = int(395 - bh * 250)
        cs[by0:395, bx0:bx0 + 48, :3] = bc
    cs[395:399, 540:950, :3] = (0.85, 0.85, 0.82)
    draw_text(cs, "CULTIVAR QUALITY INDEX 1-9", 745, 445, 3, (0.90, 0.92, 0.88))
    make_packed_image("danl_class_screen", cs)

    # 8c. Conference Room Display (MRTF 22-Acre Field Trial Map & Metrics)
    cf = np.zeros((512, 1024, 4), dtype=np.float32); cf[:, :, :3] = (0.08, 0.11, 0.14); cf[:, :, 3] = 1.0
    cf[0:62, :, :3] = (0.14, 0.13, 0.11)
    draw_text(cf, "MIDWEST REGIONAL TURF FOUNDATION - MRTF", 512, 31, 4, (0.86, 0.70, 0.32))
    # Aerial plot grid schematic (22 acres of bentgrass, zoysia, fescue & bluegrass blocks!)
    plot_cols = [(0.16, 0.48, 0.18), (0.22, 0.56, 0.20), (0.14, 0.40, 0.22), (0.32, 0.54, 0.22)]
    for py in range(4):
        for px in range(6):
            y0, x0 = 100 + py * 76, 80 + px * 144
            cf[y0:y0 + 62, x0:x0 + 128, :3] = plot_cols[(px + py) % 4]
    draw_text(cf, "22 ACRES  -  85 ACTIVE TURFGRASS TRIALS  -  EST. 1999", 512, 452, 3, (0.90, 0.92, 0.90))
    make_packed_image("danl_conf_screen", cf)

    # 8d. Diagnostic Lab Pathology & Soil Analysis Screen
    dl = np.zeros((512, 1024, 4), dtype=np.float32); dl[:, :, :3] = (0.07, 0.09, 0.13); dl[:, :, 3] = 1.0
    draw_text(dl, "PURDUE TURFGRASS DIAGNOSTIC LABORATORY", 512, 40, 4, (0.45, 0.88, 0.52))
    # Microscope circular reticle view on left + spectral soil-moisture curves on right
    yy, xx = np.ogrid[:512, :1024]
    r2 = (xx - 260) ** 2 + (yy - 270) ** 2
    mask_in = r2 < 145 ** 2
    mask_ring = (r2 >= 145 ** 2) & (r2 < 156 ** 2)
    dl[mask_in, :3] = (0.12, 0.30, 0.18)
    dl[mask_ring, :3] = (0.76, 0.80, 0.84)
    # Crosshair & fungal spore dots inside microscope view
    dl[269:272, 120:400, :3] = (0.70, 0.92, 0.72)
    dl[130:410, 259:262, :3] = (0.70, 0.92, 0.72)
    for sx, sy in [(220, 230), (295, 250), (245, 315), (310, 295), (205, 290)]:
        dm = ((xx - sx) ** 2 + (yy - sy) ** 2) < 12 ** 2
        dl[dm, :3] = (0.85, 0.74, 0.32)
    # Soil moisture / reflectance waveform on right
    for x in range(480, 950):
        t = (x - 480) / 470.0
        y1 = int(280 - 95 * math.exp(-((t - 0.35) / 0.16) ** 2) - 55 * math.exp(-((t - 0.72) / 0.14) ** 2))
        y2 = int(340 - 45 * math.sin(t * 7.5))
        dl[max(90, y1 - 3):min(440, y1 + 3), x, :3] = (0.30, 0.82, 0.95)
        dl[max(90, y2 - 2):min(440, y2 + 2), x, :3] = (0.92, 0.68, 0.25)
    draw_text(dl, "DOLLAR SPOT / PYTHIUM SCREENING - SOIL PH 6.8", 512, 468, 3, (0.88, 0.90, 0.92))
    make_packed_image("danl_diag_screen", dl)

    # 8e. Dry-Erase Whiteboard (Turf Field Schedule — crisp dark marker strokes!)
    wb_img = np.full((512, 1024, 4), 0.94, dtype=np.float32); wb_img[:, :, 3] = 1.0
    wb_img[0:10, :, :3] = (0.20, 0.22, 0.24); wb_img[502:512, :, :3] = (0.20, 0.22, 0.24)
    draw_text(wb_img, "PURDUE TURF FIELD DAY SCHEDULE", 512, 72, 5, (0.04, 0.14, 0.36))
    draw_text(wb_img, "08:30  BENTGRASS PUTTING GREEN TRIALS", 512, 175, 4, (0.06, 0.08, 0.10))
    draw_text(wb_img, "10:15  DISEASE DIAGNOSTICS & IPM LAB", 512, 250, 4, (0.04, 0.24, 0.08))
    draw_text(wb_img, "13:00  MOWER CALIBRATION & AERATION", 512, 325, 4, (0.38, 0.06, 0.06))
    for x in range(100, 920):
        y = int(418 + 26 * math.sin(x * 0.015))
        wb_img[y - 4:y + 5, x, :3] = (0.06, 0.30, 0.10)
    make_packed_image("danl_whiteboard", wb_img)

    # 8f. Framed 22-Acre Research Map Poster (scale=3 -> 612px inside 768px = 78px crisp archival margin each side!)
    mp = np.full((512, 768, 4), 0.92, dtype=np.float32); mp[:, :, 3] = 1.0
    mp[16:496, 16:752, :3] = (0.95, 0.93, 0.87)
    mp[22:26, 22:746, :3] = (0.14, 0.24, 0.14); mp[486:490, 22:746, :3] = (0.14, 0.24, 0.14)
    mp[22:490, 22:26, :3] = (0.14, 0.24, 0.14); mp[22:490, 742:746, :3] = (0.14, 0.24, 0.14)
    grid_cols = [(0.11, 0.32, 0.10), (0.16, 0.40, 0.13), (0.09, 0.26, 0.12), (0.22, 0.38, 0.14)]
    for gy in range(3):
        for gx in range(6):
            y0_g = 86 + gy * 68
            x0_g = 62 + gx * 108
            mp[y0_g:y0_g + 56, x0_g:x0_g + 94, :3] = grid_cols[(gx + gy) % 4]
    mp[298:354, 240:528, :3] = (0.44, 0.42, 0.34)  # Daniel Center building footprint
    mp[354:412, 286:482, :3] = (0.34, 0.35, 0.36)  # South parking lot apron
    draw_text(mp, "WILLIAM H. DANIEL TURFGRASS CENTER", 384, 52, 3, (0.08, 0.08, 0.07))
    draw_text(mp, "22-ACRE RESEARCH PLOTS - 1340 CHERRY LN", 384, 456, 2, (0.10, 0.16, 0.09))
    make_packed_image("danl_plot_map", mp)

    # 8h. USGA Putting Green Root-Zone Textured Cutaway Strata (for Lobby Display Vitrine!)
    us = np.zeros((512, 512, 4), dtype=np.float32); us[:, :, 3] = 1.0
    # Top 70px: lush vertical bentgrass blades; 70..260: speckled USGA sand/peat; 260..370: pebble pea gravel; 370..512: dark clay subgrade
    us[0:72, :, :3] = (0.06, 0.26, 0.07)
    for x in range(0, 512, 3):
        us[0:72, x:x + 1, :3] = (0.09, 0.34, 0.09) if (x % 6 == 0) else (0.03, 0.18, 0.04)
    sand_n = rng.normal(0.0, 0.045, (190, 512, 1)).astype(np.float32)
    us[72:262, :, :3] = np.clip(np.array([0.52, 0.41, 0.22], dtype=np.float32) + sand_n, 0.15, 0.85)
    # Dark peat flecks inside sand mix
    for _ in range(900):
        px_f, py_f = int(rng.integers(0, 510)), int(rng.integers(74, 258))
        us[py_f:py_f + 3, px_f:px_f + 3, :3] = (0.16, 0.11, 0.06)
    # Pea gravel blanket (discrete round grey/tan pebbles!)
    us[262:372, :, :3] = (0.24, 0.23, 0.22)
    yy_g, xx_g = np.ogrid[:512, :512]
    for _ in range(380):
        gx_p, gy_p = int(rng.integers(6, 506)), int(rng.integers(268, 366))
        gr = int(rng.integers(5, 11))
        tone_p = float(rng.uniform(0.32, 0.58))
        pmask = ((xx_g - gx_p) ** 2 + (yy_g - gy_p) ** 2) < gr ** 2
        us[pmask, :3] = (tone_p, tone_p * 0.97, tone_p * 0.92)
    sub_n = rng.normal(0.0, 0.03, (140, 512, 1)).astype(np.float32)
    us[372:512, :, :3] = np.clip(np.array([0.14, 0.10, 0.06], dtype=np.float32) + sub_n, 0.04, 0.30)
    # Subtle crisp strata callout labels
    draw_text(us, "CREEPING BENTGRASS", 256, 36, 2, (0.94, 0.98, 0.92))
    draw_text(us, "USGA SAND-PEAT 30CM", 256, 166, 2, (0.10, 0.08, 0.05))
    draw_text(us, "PEA GRAVEL 10CM", 256, 318, 2, (0.95, 0.95, 0.92))
    draw_text(us, "COMPACTED SUBGRADE", 256, 442, 2, (0.86, 0.82, 0.72))
    make_packed_image("danl_usga_strata", us)

    # 8i. Archival Botanical Turfgrass Wall Art Print (for Lobby, Offices & Classroom walls!)
    ta = np.full((512, 768, 4), 0.94, dtype=np.float32); ta[:, :, 3] = 1.0
    ta[18:494, 18:750, :3] = (0.96, 0.95, 0.91)
    ta[24:28, 24:744, :3] = (0.18, 0.28, 0.16); ta[484:488, 24:744, :3] = (0.18, 0.28, 0.16)
    ta[24:488, 24:28, :3] = (0.18, 0.28, 0.16); ta[24:488, 740:744, :3] = (0.18, 0.28, 0.16)
    draw_text(ta, "INDIANA TURFGRASS CULTIVARS", 384, 58, 3, (0.10, 0.18, 0.10))
    # 4 crisp botanical grass-blade & root specimen panels across the print!
    sp_labels = ["BENTGRASS", "BLUEGRASS", "TALL FESCUE", "ZOYSIA"]
    sp_cols = [(0.08, 0.34, 0.10), (0.06, 0.26, 0.14), (0.12, 0.36, 0.12), (0.18, 0.38, 0.11)]
    for si in range(4):
        sx0 = 56 + si * 168
        ta[98:390, sx0:sx0 + 148, :3] = (0.92, 0.91, 0.86)
        # Drawn botanical root system (warm umber) + upright tufted grass blades (rich green!)
        cx_s = sx0 + 74
        ta[270:282, sx0 + 14:sx0 + 134, :3] = (0.34, 0.24, 0.14)
        for bi in range(-5, 6):
            for t_i in range(145):
                bx = int(cx_s + bi * 8 + 0.08 * bi * t_i)
                by = 270 - t_i
                if sx0 + 6 <= bx < sx0 + 142 and 108 <= by < 270:
                    ta[by, bx - 1:bx + 2, :3] = sp_cols[si]
            for r_i in range(95):
                rx = int(cx_s + bi * 6 + 0.05 * bi * r_i * math.sin(r_i * 0.08))
                ry = 282 + r_i
                if sx0 + 8 <= rx < sx0 + 140 and 282 <= ry < 382:
                    ta[ry, rx:rx + 2, :3] = (0.38, 0.28, 0.18)
        draw_text(ta, sp_labels[si], cx_s, 418, 2, (0.12, 0.14, 0.12))
    draw_text(ta, "PURDUE AGRONOMY & HLA ARCHIVE", 384, 460, 2, (0.32, 0.28, 0.16))
    make_packed_image("danl_turf_art", ta)

    # 8j. Soil-Drying Oven Digital Control Panel (65.0 C readout!)
    ov = np.zeros((128, 512, 4), dtype=np.float32); ov[:, :, :3] = (0.06, 0.07, 0.08); ov[:, :, 3] = 1.0
    ov[18:110, 28:230, :3] = (0.02, 0.06, 0.03)
    draw_text(ov, "65.0 C", 129, 64, 5, (0.18, 0.95, 0.36))
    draw_text(ov, "DRYING OVEN", 365, 44, 3, (0.86, 0.88, 0.90))
    draw_text(ov, "TIMER 24H", 365, 90, 2, (0.85, 0.65, 0.22))
    make_packed_image("danl_oven_panel", ov)

    # 8g. Tactile ADA Men's & Women's Restroom Plaques
    for tag, label in [("danl_ada_men", "MEN"), ("danl_ada_women", "WOMEN")]:
        ap = np.zeros((256, 256, 4), dtype=np.float32); ap[:, :, :3] = (0.10, 0.14, 0.22); ap[:, :, 3] = 1.0
        ap[8:14, 8:248, :3] = (0.85, 0.85, 0.84); ap[242:248, 8:248, :3] = (0.85, 0.85, 0.84)
        ap[8:248, 8:14, :3] = (0.85, 0.85, 0.84); ap[8:248, 242:248, :3] = (0.85, 0.85, 0.84)
        # Clean icon head + torso
        yy2, xx2 = np.ogrid[:256, :256]
        ap[((xx2 - 128) ** 2 + (yy2 - 72) ** 2) < 18 ** 2, :3] = (0.94, 0.94, 0.94)
        if label == "MEN":
            ap[98:162, 110:146, :3] = (0.94, 0.94, 0.94)
        else:
            for ry in range(98, 162):
                hw = int(14 + (ry - 98) * 0.35)
                ap[ry, 128 - hw:128 + hw, :3] = (0.94, 0.94, 0.94)
        draw_text(ap, label, 128, 206, 4, (0.95, 0.95, 0.94))
        make_packed_image(tag, ap)


def make_pbr_mat(name, rgb, rough=0.55, metal=0.0, noise_scale=12.0, col_var=0.04,
                 bump_str=0.05, coat=0.0, emission_srgb=None, emission_str=0.0):
    """Multi-node procedural PBR material (always >= 5 nodes, 0 flat 2-node shaders!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.5
    c_lo = tuple(max(0.0, c * (1.0 - col_var)) for c in rgb) + (1.0,)
    c_hi = tuple(min(1.0, c * (1.0 + col_var)) for c in rgb) + (1.0,)
    mix.inputs["A"].default_value = c_lo
    mix.inputs["B"].default_value = c_hi
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    if emission_srgb and emission_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission_srgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m


def make_tex_mat(name, img_albedo, img_bump=None, rough=0.55, metal=0.0,
                 uv_scale=(1.0, 1.0), bump_str=0.14, coat=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img_albedo
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission > 0.0:
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    if img_bump is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img_bump
        tb.image.colorspace_settings.name = "Non-Color"
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.010
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m


def make_arch_glass(name, tint=(0.86, 0.93, 0.95), rough=0.02):
    """Crisp architectural glass (light-path transparent to shadow rays -> clean daylight indoors!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (*tint, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = 1.50
    bsdf.inputs["Transmission Weight"].default_value = 0.92
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    MATS[name] = m
    return m


def build_materials():
    generate_all_textures()
    # Exterior Metal Cladding, Roof, Trim & Concrete
    make_tex_mat("metal_siding", TEXTURES["danl_metal_siding_albedo"], TEXTURES["danl_metal_siding_bump"],
                 rough=0.46, metal=0.22, uv_scale=(0.42, 0.42), bump_str=0.22)
    make_tex_mat("metal_roof", TEXTURES["danl_metal_roof_albedo"], TEXTURES["danl_metal_roof_bump"],
                 rough=0.38, metal=0.28, uv_scale=(0.42, 0.42), bump_str=0.24)
    make_tex_mat("shop_liner", TEXTURES["danl_shop_liner_albedo"], TEXTURES["danl_metal_siding_bump"],
                 rough=0.42, metal=0.18, uv_scale=(0.42, 0.42), bump_str=0.14)
    make_pbr_mat("trim_taupe", (0.40, 0.39, 0.32), rough=0.42, metal=0.28, noise_scale=16.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("trim_cream", (0.68, 0.66, 0.58), rough=0.40, metal=0.24, noise_scale=16.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("dark_bronze", (0.048, 0.043, 0.038), rough=0.34, metal=0.72, noise_scale=14.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("concrete_base", (0.48, 0.47, 0.44), rough=0.84, noise_scale=12.0, col_var=0.06, bump_str=0.14)
    make_pbr_mat("concrete_shop", (0.14, 0.15, 0.15), rough=0.40, noise_scale=10.0, col_var=0.06, bump_str=0.05, coat=0.18)
    make_pbr_mat("overhead_white", (0.78, 0.78, 0.76), rough=0.44, metal=0.20, noise_scale=14.0, col_var=0.03, bump_str=0.04)
    make_pbr_mat("rtu_grey", (0.54, 0.55, 0.53), rough=0.50, metal=0.30, noise_scale=14.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("rtu_louver", (0.14, 0.15, 0.16), rough=0.48, metal=0.55, noise_scale=16.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("mulch", (0.08, 0.05, 0.03), rough=0.94, noise_scale=40.0, col_var=0.14, bump_str=0.28)
    make_pbr_mat("shrub_dark", (0.022, 0.065, 0.018), rough=0.86, noise_scale=40.0, col_var=0.18, bump_str=0.26)
    make_pbr_mat("shrub_green", (0.042, 0.115, 0.032), rough=0.84, noise_scale=36.0, col_var=0.18, bump_str=0.24)
    make_pbr_mat("shrub_olive", (0.072, 0.150, 0.045), rough=0.82, noise_scale=32.0, col_var=0.18, bump_str=0.22)
    make_arch_glass("glass_clear", (0.88, 0.94, 0.96), rough=0.02)
    make_pbr_mat("mirror", (0.94, 0.96, 0.97), rough=0.02, metal=0.98, col_var=0.01, bump_str=0.0)

    # Interior Finishes
    make_tex_mat("oak_floor", TEXTURES["danl_oak_floor_albedo"], TEXTURES["danl_oak_floor_bump"],
                 rough=0.34, uv_scale=(0.55, 0.55), bump_str=0.10, coat=0.16)
    make_tex_mat("walnut", TEXTURES["danl_walnut_albedo"], TEXTURES["danl_walnut_bump"],
                 rough=0.30, uv_scale=(0.55, 0.55), bump_str=0.05, coat=0.24)
    make_tex_mat("carpet_tile", TEXTURES["danl_carpet_albedo"], TEXTURES["danl_carpet_bump"],
                 rough=0.92, uv_scale=(0.65, 0.65), bump_str=0.16)
    make_tex_mat("subway_tile", TEXTURES["danl_subway_albedo"], TEXTURES["danl_subway_bump"],
                 rough=0.20, uv_scale=(1.1, 1.1), bump_str=0.12, coat=0.35)
    make_tex_mat("act_ceiling", TEXTURES["danl_act_ceiling"], None, rough=0.84, uv_scale=(0.42, 0.42))
    make_pbr_mat("drywall_ivory", (0.82, 0.80, 0.74), rough=0.76, noise_scale=12.0, col_var=0.025, bump_str=0.04)
    make_pbr_mat("drywall_accent", (0.055, 0.135, 0.085), rough=0.72, noise_scale=12.0, col_var=0.03, bump_str=0.04)
    make_pbr_mat("baseboard_oak", (0.44, 0.31, 0.18), rough=0.38, noise_scale=16.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("baseboard_white", (0.91, 0.90, 0.87), rough=0.40, noise_scale=16.0, col_var=0.02, bump_str=0.02)
    make_pbr_mat("cove_slate", (0.24, 0.26, 0.28), rough=0.45, noise_scale=16.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("epoxy_lab_floor", (0.18, 0.21, 0.22), rough=0.26, noise_scale=14.0, col_var=0.04, bump_str=0.04, coat=0.30)
    make_pbr_mat("epoxy_top", (0.025, 0.028, 0.032), rough=0.24, noise_scale=16.0, col_var=0.03, bump_str=0.02, coat=0.28)
    make_pbr_mat("restroom_tile", (0.22, 0.24, 0.25), rough=0.32, noise_scale=16.0, col_var=0.04, bump_str=0.05)
    make_pbr_mat("truss_white", (0.86, 0.86, 0.84), rough=0.46, metal=0.40, noise_scale=14.0, col_var=0.03, bump_str=0.03)

    # Furniture, Lab, Restroom & Turf Machinery Materials
    make_pbr_mat("limestone", (0.80, 0.77, 0.71), rough=0.68, noise_scale=9.0, col_var=0.04, bump_str=0.08)
    make_pbr_mat("stainless", (0.78, 0.80, 0.82), rough=0.22, metal=0.94, noise_scale=20.0, col_var=0.03, bump_str=0.02)
    make_pbr_mat("chrome", (0.88, 0.90, 0.92), rough=0.10, metal=0.98, noise_scale=24.0, col_var=0.02, bump_str=0.01)
    make_pbr_mat("silver_alum", (0.76, 0.78, 0.80), rough=0.26, metal=0.88, noise_scale=18.0, col_var=0.03, bump_str=0.02)
    make_pbr_mat("brushed_brass", (0.76, 0.59, 0.26), rough=0.26, metal=0.90, noise_scale=20.0, col_var=0.04, bump_str=0.02)
    make_pbr_mat("black_steel", (0.030, 0.032, 0.036), rough=0.36, metal=0.80, noise_scale=16.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("rack_black", (0.035, 0.038, 0.042), rough=0.42, metal=0.58, noise_scale=16.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("rubber_tire", (0.020, 0.022, 0.024), rough=0.88, noise_scale=30.0, col_var=0.05, bump_str=0.18)
    make_pbr_mat("leather_charcoal", (0.032, 0.035, 0.040), rough=0.40, noise_scale=28.0, col_var=0.05, bump_str=0.06, coat=0.14)
    make_pbr_mat("fabric_gold", (0.42, 0.28, 0.08), rough=0.86, noise_scale=36.0, col_var=0.07, bump_str=0.12)
    make_pbr_mat("fabric_slate", (0.055, 0.095, 0.145), rough=0.86, noise_scale=36.0, col_var=0.07, bump_str=0.12)
    make_pbr_mat("fabric_forest", (0.038, 0.115, 0.055), rough=0.86, noise_scale=36.0, col_var=0.07, bump_str=0.12)
    make_pbr_mat("porcelain", (0.94, 0.94, 0.93), rough=0.12, noise_scale=18.0, col_var=0.015, bump_str=0.01, coat=0.55)
    make_pbr_mat("stall_slate", (0.10, 0.13, 0.16), rough=0.42, noise_scale=14.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("turf_green", (0.04, 0.21, 0.05), rough=0.88, noise_scale=44.0, col_var=0.16, bump_str=0.24)
    make_pbr_mat("soil_sand", (0.44, 0.33, 0.17), rough=0.90, noise_scale=38.0, col_var=0.12, bump_str=0.22)
    make_pbr_mat("soil_dark", (0.09, 0.06, 0.035), rough=0.92, noise_scale=38.0, col_var=0.12, bump_str=0.24)
    make_pbr_mat("mower_green", (0.018, 0.14, 0.028), rough=0.30, metal=0.45, noise_scale=16.0, col_var=0.04, bump_str=0.02, coat=0.40)
    make_pbr_mat("mower_red", (0.36, 0.018, 0.018), rough=0.30, metal=0.45, noise_scale=16.0, col_var=0.04, bump_str=0.02, coat=0.40)
    make_pbr_mat("safety_yellow", (0.68, 0.44, 0.02), rough=0.38, metal=0.20, noise_scale=14.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("machine_blue", (0.05, 0.16, 0.30), rough=0.40, metal=0.48, noise_scale=16.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("tool_red", (0.38, 0.020, 0.018), rough=0.32, metal=0.48, noise_scale=16.0, col_var=0.04, bump_str=0.02, coat=0.30)
    make_pbr_mat("tote_grey", (0.38, 0.42, 0.46), rough=0.45, noise_scale=16.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("sack_kraft", (0.64, 0.52, 0.35), rough=0.86, noise_scale=28.0, col_var=0.08, bump_str=0.14)
    make_pbr_mat("sack_white", (0.84, 0.84, 0.80), rough=0.82, noise_scale=24.0, col_var=0.06, bump_str=0.12)
    make_pbr_mat("book_navy", (0.06, 0.10, 0.22), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_green", (0.06, 0.18, 0.08), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_gold", (0.50, 0.34, 0.09), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_burgundy", (0.24, 0.04, 0.05), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_charcoal", (0.08, 0.09, 0.10), rough=0.74, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_cream", (0.76, 0.71, 0.60), rough=0.76, noise_scale=20.0, col_var=0.05, bump_str=0.05)
    make_pbr_mat("reagent_amber", (0.64, 0.32, 0.04), rough=0.14, noise_scale=20.0, col_var=0.04, bump_str=0.0, coat=0.6)
    make_pbr_mat("reagent_teal", (0.04, 0.42, 0.38), rough=0.14, noise_scale=20.0, col_var=0.04, bump_str=0.0, coat=0.6)
    make_pbr_mat("rug_charcoal", (0.12, 0.14, 0.15), rough=0.92, noise_scale=38.0, col_var=0.08, bump_str=0.16)
    make_pbr_mat("entry_mat", (0.15, 0.16, 0.17), rough=0.94, noise_scale=44.0, col_var=0.08, bump_str=0.20)
    make_pbr_mat("lamp_warm", (0.98, 0.94, 0.84), rough=0.20, emission_srgb=(1.0, 0.94, 0.82), emission_str=3.4)
    make_pbr_mat("lamp_lab", (0.94, 0.97, 1.00), rough=0.20, emission_srgb=(0.94, 0.97, 1.00), emission_str=3.4)
    make_pbr_mat("pc_monitor", (0.14, 0.28, 0.44), rough=0.18, noise_scale=10.0, col_var=0.06, bump_str=0.0,
                 emission_srgb=(0.18, 0.36, 0.56), emission_str=0.95)

    # Graphic Textured Materials
    make_tex_mat("ext_sign", TEXTURES["danl_ext_sign"], None, rough=0.30, metal=0.40, uv_scale=(1.0, 1.0))
    make_tex_mat("class_screen", TEXTURES["danl_class_screen"], None, rough=0.18, uv_scale=(1.0, 1.0), emission=1.15)
    make_tex_mat("conf_screen", TEXTURES["danl_conf_screen"], None, rough=0.18, uv_scale=(1.0, 1.0), emission=1.15)
    make_tex_mat("diag_screen", TEXTURES["danl_diag_screen"], None, rough=0.18, uv_scale=(1.0, 1.0), emission=1.15)
    make_tex_mat("whiteboard", TEXTURES["danl_whiteboard"], None, rough=0.20, uv_scale=(1.0, 1.0), coat=0.35)
    make_tex_mat("plot_map", TEXTURES["danl_plot_map"], None, rough=0.45, uv_scale=(1.0, 1.0))
    make_tex_mat("usga_strata", TEXTURES["danl_usga_strata"], None, rough=0.78, uv_scale=(1.0, 1.0))
    make_tex_mat("turf_art", TEXTURES["danl_turf_art"], None, rough=0.45, uv_scale=(1.0, 1.0))
    make_tex_mat("oven_panel", TEXTURES["danl_oven_panel"], None, rough=0.22, uv_scale=(1.0, 1.0), emission=1.10)
    make_tex_mat("ada_men", TEXTURES["danl_ada_men"], None, rough=0.35, uv_scale=(1.0, 1.0))
    make_tex_mat("ada_women", TEXTURES["danl_ada_women"], None, rough=0.35, uv_scale=(1.0, 1.0))


# ---------------------------------------------------------------------------
# MANIFOLD MESH BUILDER (0 SAT, 0 FLOATING, 0 SMOOTH>65, RIGHT-READING UVS)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name, coll, root):
        self.name = name
        self.coll = coll
        self.root = root
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_map = {}

    def _mi(self, mat_key):
        if mat_key not in self.mat_map:
            self.mat_map[mat_key] = len(self.mat_list)
            self.mat_list.append(MATS[mat_key])
        return self.mat_map[mat_key]

    def _apply_world_box_uv(self, face, uv_scale=1.0):
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in face.loops:
            co = lp.vert.co
            if az >= ax and az >= ay:
                u = co.x if n.z >= 0 else -co.x
                lp[self.uv_layer].uv = (u * uv_scale, co.y * uv_scale)
            elif ax >= ay:
                u = co.y if n.x >= 0 else -co.y
                lp[self.uv_layer].uv = (u * uv_scale, co.z * uv_scale)
            else:
                u = -co.x if n.y >= 0 else co.x
                lp[self.uv_layer].uv = (u * uv_scale, co.z * uv_scale)

    def box(self, x0, x1, y0, y1, z0, z1, mat_key, uv_scale=1.0, face_mats=None):
        if x1 - x0 <= 1e-6 or y1 - y0 <= 1e-6 or z1 - z0 <= 1e-6:
            return
        v = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        defs = [
            ((0, 3, 2, 1), "-Z"),
            ((4, 5, 6, 7), "+Z"),
            ((0, 1, 5, 4), "-Y"),
            ((2, 3, 7, 6), "+Y"),
            ((3, 0, 4, 7), "-X"),
            ((1, 2, 6, 5), "+X"),
        ]
        for idxs, tag in defs:
            mk = face_mats.get(tag, mat_key) if face_mats else mat_key
            f = self.bm.faces.new([v[i] for i in idxs])
            f.material_index = self._mi(mk)
            f.normal_update()
            self._apply_world_box_uv(f, uv_scale)

    def box_uv01(self, x0, x1, y0, y1, z0, z1, front_face, front_mat, body_mat):
        """Box where one specified face ('+Y','-Y','+X','-X','+Z') gets exact right-reading [0..1] UV!"""
        v = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        defs = [
            ((0, 3, 2, 1), "-Z", [(0, 0), (0, 1), (1, 1), (1, 0)]),
            ((4, 5, 6, 7), "+Z", [(0, 0), (1, 0), (1, 1), (0, 1)]),
            ((0, 1, 5, 4), "-Y", [(0, 0), (1, 0), (1, 1), (0, 1)]),
            ((2, 3, 7, 6), "+Y", [(0, 0), (1, 0), (1, 1), (0, 1)]),
            ((3, 0, 4, 7), "-X", [(0, 0), (1, 0), (1, 1), (0, 1)]),
            ((1, 2, 6, 5), "+X", [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ]
        for idxs, tag, uvs in defs:
            is_front = (tag == front_face)
            f = self.bm.faces.new([v[i] for i in idxs])
            f.material_index = self._mi(front_mat if is_front else body_mat)
            f.normal_update()
            if is_front:
                for lp, uv in zip(f.loops, uvs):
                    lp[self.uv_layer].uv = uv
            else:
                self._apply_world_box_uv(f)

    def cyl(self, cx, cy, z0, z1, radius, mat_key, segs=14, radius_top=None, smooth=False):
        if z1 - z0 <= 1e-6 or radius <= 1e-6:
            return
        rt = radius if radius_top is None else radius_top
        vb = [self.bm.verts.new((cx + radius * math.cos(2 * math.pi * i / segs),
                                 cy + radius * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new((cx + rt * math.cos(2 * math.pi * i / segs),
                                 cy + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi; fb.smooth = False; fb.normal_update(); self._apply_world_box_uv(fb)
        ft = self.bm.faces.new(vt)
        ft.material_index = mi; ft.smooth = False; ft.normal_update(); self._apply_world_box_uv(ft)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = mi; f.smooth = smooth; f.normal_update(); self._apply_world_box_uv(f)

    def cyl_ab(self, p0, p1, radius, mat_key, segs=10, smooth=False):
        a, b = Vector(p0), Vector(p1)
        d = b - a
        L = d.length
        if L <= 1e-6 or radius <= 1e-6:
            return
        z_ax = d / L
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        vb, vt = [], []
        for i in range(segs):
            ang = 2 * math.pi * i / segs
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * radius
            vb.append(self.bm.verts.new(a + off))
            vt.append(self.bm.verts.new(b + off))
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi; fb.smooth = False; fb.normal_update(); self._apply_world_box_uv(fb)
        ft = self.bm.faces.new(vt)
        ft.material_index = mi; ft.smooth = False; ft.normal_update(); self._apply_world_box_uv(ft)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = mi; f.smooth = smooth; f.normal_update(); self._apply_world_box_uv(f)

    def quad_prism_x(self, x0, x1, pts_yz, mat_key, face_mats=None):
        """Extrude a 2D polygon in (Y,Z) along X from x0 to x1 (guaranteed outward normals!)."""
        area = 0.0
        n = len(pts_yz)
        for i in range(n):
            y0, z0 = pts_yz[i]
            y1, z1 = pts_yz[(i + 1) % n]
            area += y0 * z1 - y1 * z0
        if area < 0:
            pts_yz = list(reversed(pts_yz))
        v0 = [self.bm.verts.new((x0, y, z)) for y, z in pts_yz]
        v1 = [self.bm.verts.new((x1, y, z)) for y, z in pts_yz]
        m_neg = face_mats.get("-X", mat_key) if face_mats else mat_key
        m_pos = face_mats.get("+X", mat_key) if face_mats else mat_key
        f0 = self.bm.faces.new(list(reversed(v0)))
        f0.material_index = self._mi(m_neg); f0.normal_update(); self._apply_world_box_uv(f0)
        f1 = self.bm.faces.new(v1)
        f1.material_index = self._mi(m_pos); f1.normal_update(); self._apply_world_box_uv(f1)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
            f.material_index = self._mi(mat_key); f.normal_update(); self._apply_world_box_uv(f)

    def quad_prism_y(self, y0, y1, pts_xz, mat_key, face_mats=None):
        """Extrude a 2D polygon in (X,Z) along Y from y0 to y1 (guaranteed outward normals!)."""
        area = 0.0
        n = len(pts_xz)
        for i in range(n):
            x0, z0 = pts_xz[i]
            x1, z1 = pts_xz[(i + 1) % n]
            area += x0 * z1 - x1 * z0
        if area < 0:
            pts_xz = list(reversed(pts_xz))
        v0 = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        v1 = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]
        m_neg = face_mats.get("-Y", mat_key) if face_mats else mat_key
        m_pos = face_mats.get("+Y", mat_key) if face_mats else mat_key
        f0 = self.bm.faces.new(v0)
        f0.material_index = self._mi(m_neg); f0.normal_update(); self._apply_world_box_uv(f0)
        f1 = self.bm.faces.new(list(reversed(v1)))
        f1.material_index = self._mi(m_pos); f1.normal_update(); self._apply_world_box_uv(f1)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([v0[j], v0[i], v1[i], v1[j]])
            f.material_index = self._mi(mat_key); f.normal_update(); self._apply_world_box_uv(f)

    def roof_slab_from_quad(self, p0, p1, p2, p3, thick, mat_top, mat_bot, mat_edge,
                            ridge_axis="X", uv_origin=(0, 0, 0)):
        """Build a closed manifold sloped roof slab extruded down along -Z by `thick`.
        UVs map ridge_axis -> U and slope-run -> V so standing-seam metal ribs run perpendicular to eaves!"""
        pts = [Vector(p) for p in (p0, p1, p2, p3)]
        n_up = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n_up.z < 0:
            pts = list(reversed(pts))
        vt = [self.bm.verts.new(p) for p in pts]
        vb = [self.bm.verts.new(p - Vector((0, 0, thick))) for p in pts]
        orig = Vector(uv_origin)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mi(mat_top); ft.normal_update()
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mi(mat_bot); fb.normal_update()
        for f_s in (ft, fb):
            uv_pts = []
            for lp in f_s.loops:
                d = lp.vert.co - orig
                if ridge_axis == "X":
                    u = d.x
                    v = math.hypot(d.y, d.z)
                else:
                    u = d.y
                    v = math.hypot(d.x, d.z)
                uv_pts.append((u, v))
            # Enforce strictly positive 2D UV winding -> 0 mirrored metal_roof UVs!
            sa = sum(uv_pts[i][0] * uv_pts[(i + 1) % len(uv_pts)][1] - uv_pts[(i + 1) % len(uv_pts)][0] * uv_pts[i][1]
                     for i in range(len(uv_pts)))
            s_u = -1.0 if sa < 0 else 1.0
            for lp, (u, v) in zip(f_s.loops, uv_pts):
                lp[self.uv_layer].uv = (s_u * u, v)
        for i in range(4):
            j = (i + 1) % 4
            fe = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fe.material_index = self._mi(mat_edge); fe.normal_update(); self._apply_world_box_uv(fe)

    def bevel_pillow(self, x0, x1, y0, y1, z0, z1, mat_key, bevel=0.04, segs=3):
        """Smooth CONVEX-beveled upholstered cushion (explicit profile=0.5 for Blender 5.3 -> 0 concave ziggurats!)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        if dx <= 1e-4 or dy <= 1e-4 or dz <= 1e-4:
            return
        bv = min(bevel, dx * 0.30, dy * 0.30, dz * 0.30)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x *= dx
            v.co.y *= dy
            v.co.z *= dz
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bv, segments=max(3, segs), profile=0.5,
                        affect="EDGES", clamp_overlap=True)
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        for v in tmp.verts:
            v.co.x += cx
            v.co.y += cy
            v.co.z += cz
        mi = self._mi(mat_key)
        vmap = {tv.index: self.bm.verts.new(tv.co) for tv in tmp.verts}
        for tf in tmp.faces:
            nf = self.bm.faces.new([vmap[tv.index] for tv in tf.verts])
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            self._apply_world_box_uv(nf)
        tmp.free()

    def bevel_pillow_rot(self, cx, cy, z0, lx0, lx1, ly0, ly1, lz0, lz1, yaw_rad, mat_key, bevel=0.025, segs=3):
        """Rotated CONVEX-beveled upholstered cushion (explicit profile=0.5, segments>=3 -> butter-smooth curves!)."""
        dx, dy, dz = lx1 - lx0, ly1 - ly0, lz1 - lz0
        if dx <= 1e-4 or dy <= 1e-4 or dz <= 1e-4:
            return
        bv = min(bevel, dx * 0.30, dy * 0.30, dz * 0.30)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x *= dx
            v.co.y *= dy
            v.co.z *= dz
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bv, segments=max(3, segs), profile=0.5,
                        affect="EDGES", clamp_overlap=True)
        mx, my, mz = 0.5 * (lx0 + lx1), 0.5 * (ly0 + ly1), 0.5 * (lz0 + lz1)
        ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
        for v in tmp.verts:
            lx, ly, lz = mx + v.co.x, my + v.co.y, mz + v.co.z
            v.co.x = cx + lx * ca - ly * sa
            v.co.y = cy + lx * sa + ly * ca
            v.co.z = z0 + lz
        mi = self._mi(mat_key)
        vmap = {tv.index: self.bm.verts.new(tv.co) for tv in tmp.verts}
        for tf in tmp.faces:
            nf = self.bm.faces.new([vmap[tv.index] for tv in tf.verts])
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            self._apply_world_box_uv(nf)
        tmp.free()

    def torus(self, center, axis, R_maj, R_min, mat_key, n_maj=24, n_min=10, scale_uv=(1.0, 1.0)):
        """Closed watertight smooth torus (for spoked steering wheel, oval toilet seat, coiled shop air hose!)."""
        c = Vector(center)
        z_ax = Vector(axis).normalized()
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        mi = self._mi(mat_key)
        rings = []
        for i in range(n_maj):
            th = 2.0 * math.pi * i / n_maj
            rad_dir = (x_ax * (math.cos(th) * scale_uv[0]) + y_ax * (math.sin(th) * scale_uv[1]))
            rad_u = rad_dir.normalized()
            ring = []
            for j in range(n_min):
                ph = 2.0 * math.pi * j / n_min
                p = c + rad_dir * R_maj + (rad_u * math.cos(ph) + z_ax * math.sin(ph)) * R_min
                ring.append(self.bm.verts.new(p))
            rings.append(ring)
        for i in range(n_maj):
            i2 = (i + 1) % n_maj
            for j in range(n_min):
                j2 = (j + 1) % n_min
                f = self.bm.faces.new([rings[i][j], rings[i2][j], rings[i2][j2], rings[i][j2]])
                f.material_index = mi; f.smooth = True; f.normal_update(); self._apply_world_box_uv(f)

    def lathe_z(self, cx, cy, profile_rz, mat_key, segs=28, scale_xy=(1.0, 1.0), smooth=True):
        """Watertight smooth surface of revolution around Z (for contoured porcelain toilets, smooth lab stool pads & glass flasks!)."""
        mi = self._mi(mat_key)
        rings = []
        for r, z in profile_rz:
            ring = []
            for i in range(segs):
                th = 2.0 * math.pi * i / segs
                ring.append(self.bm.verts.new((cx + r * scale_xy[0] * math.cos(th),
                                               cy + r * scale_xy[1] * math.sin(th), z)))
            rings.append(ring)
        fb = self.bm.faces.new(list(reversed(rings[0])))
        fb.material_index = mi; fb.smooth = False; fb.normal_update(); self._apply_world_box_uv(fb)
        ft = self.bm.faces.new(rings[-1])
        ft.material_index = mi; ft.smooth = False; ft.normal_update(); self._apply_world_box_uv(ft)
        for ri in range(len(rings) - 1):
            for i in range(segs):
                i2 = (i + 1) % segs
                f = self.bm.faces.new([rings[ri][i], rings[ri][i2], rings[ri + 1][i2], rings[ri + 1][i]])
                f.material_index = mi; f.smooth = smooth; f.normal_update(); self._apply_world_box_uv(f)

    def wall_x_openings(self, x0, x1, y0, y1, z0, z1, openings, mat_ext, mat_int=None, ext_side="-Y"):
        fm = None
        if mat_int and mat_int != mat_ext:
            int_side = "+Y" if ext_side == "-Y" else "-Y"
            fm = {ext_side: mat_ext, int_side: mat_int}
        ops = sorted([op for op in openings if op[1] > x0 + 1e-4 and op[0] < x1 - 1e-4], key=lambda o: o[0])
        cur = x0
        for ox0, ox1, oz0, oz1 in ops:
            ox0 = max(x0, ox0); ox1 = min(x1, ox1)
            if ox0 > cur + 1e-4:
                self.box(cur, ox0, y0, y1, z0, z1, mat_ext, face_mats=fm)
            if oz0 > z0 + 1e-4:
                self.box(ox0, ox1, y0, y1, z0, oz0, mat_ext, face_mats=fm)
            if oz1 < z1 - 1e-4:
                self.box(ox0, ox1, y0, y1, oz1, z1, mat_ext, face_mats=fm)
            cur = max(cur, ox1)
        if cur < x1 - 1e-4:
            self.box(cur, x1, y0, y1, z0, z1, mat_ext, face_mats=fm)

    def wall_y_openings(self, x0, x1, y0, y1, z0, z1, openings, mat_ext, mat_int=None, ext_side="-X"):
        fm = None
        if mat_int and mat_int != mat_ext:
            int_side = "+X" if ext_side == "-X" else "-X"
            fm = {ext_side: mat_ext, int_side: mat_int}
        ops = sorted([op for op in openings if op[1] > y0 + 1e-4 and op[0] < y1 - 1e-4], key=lambda o: o[0])
        cur = y0
        for oy0, oy1, oz0, oz1 in ops:
            oy0 = max(y0, oy0); oy1 = min(y1, oy1)
            if oy0 > cur + 1e-4:
                self.box(x0, x1, cur, oy0, z0, z1, mat_ext, face_mats=fm)
            if oz0 > z0 + 1e-4:
                self.box(x0, x1, oy0, oy1, z0, oz0, mat_ext, face_mats=fm)
            if oz1 < z1 - 1e-4:
                self.box(x0, x1, oy0, oy1, oz1, z1, mat_ext, face_mats=fm)
            cur = max(cur, oy1)
        if cur < y1 - 1e-4:
            self.box(x0, x1, cur, y1, z0, z1, mat_ext, face_mats=fm)

    def add_organic_hedge(self, x0, x1, y0, y1, z_base, height=0.46, seed=11):
        """Row of 5 lush, high-res (subdiv=3) multi-lobed organic evergreen boxwood shrubs rooted in mulch (0 SAT, 0 smooth>65, 0 floating!)."""
        rng = np.random.default_rng(seed)
        mi_cols = [self._mi("shrub_dark"), self._mi("shrub_green"), self._mi("shrub_olive")]
        length = x1 - x0
        yc = 0.5 * (y0 + y1)
        n_bushes = max(4, int(round(length / 0.58)))
        pitch = length / n_bushes
        for bi in range(n_bushes):
            bx = x0 + (bi + 0.5) * pitch
            # Grounded woody stem anchored into mulch
            self.cyl(bx, yc, z_base - 0.02, z_base + height * 0.35, 0.030, "mulch", 10)
            # Single high-res subdiv=3 (1,280 faces) multi-lobed organic boxwood shrub crown (zero self-overlap -> 0 SAT!)
            rx = min(0.255, 0.44 * pitch)  # guaranteed >= 30mm clean separation between adjacent shrubs!
            ry = min(0.245, 0.44 * (y1 - y0))
            rz = height * 0.54
            tmp = bmesh.new()
            bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
            ph1, ph2, ph3 = float(rng.uniform(0, 6.28)), float(rng.uniform(0, 6.28)), float(rng.uniform(0, 6.28))
            for v in tmp.verts:
                nx, ny, nz = v.co.x, v.co.y, v.co.z
                # Rich multi-lobe botanical foliage clusters (gentle C-inf harmonics -> <28 deg dihedral angles -> butter-smooth!)
                lobe = (1.0
                        + 0.11 * math.sin(nx * 4.2 + ph1) * math.cos(ny * 4.2 + ph2)
                        + 0.07 * math.cos(nz * 5.2 + ph3) * math.sin((nx + ny) * 3.6 + ph1)
                        + 0.04 * math.sin(nx * 7.5 + ny * 6.5 + ph2))
                v.co.x = bx + nx * rx * lobe
                v.co.y = yc + ny * ry * lobe
                pz = z_base + height * 0.48 + nz * rz * lobe
                v.co.z = max(z_base - 0.012, pz)
            vmap = {tv.index: self.bm.verts.new(tv.co) for tv in tmp.verts}
            for tf in tmp.faces:
                nf = self.bm.faces.new([vmap[tv.index] for tv in tf.verts])
                c = sum((v.co for v in nf.verts), Vector()) / len(nf.verts)
                hf = (c.z - z_base) / max(0.05, height)
                vn = math.sin(c.x * 16.0 + c.y * 14.0 + bi)
                if hf < 0.34 or vn < -0.45:
                    nf.material_index = mi_cols[0]
                elif hf > 0.68 and vn > 0.10:
                    nf.material_index = mi_cols[2]
                else:
                    nf.material_index = mi_cols[1]
                nf.smooth = True
                nf.normal_update()
                self._apply_world_box_uv(nf)
            tmp.free()

    def finalize(self):
        # Per-component outward-normal guarantee (NEVER run global recalc_face_normals across overlapping shells!)
        self.bm.verts.ensure_lookup_table()
        self.bm.edges.ensure_lookup_table()
        self.bm.faces.ensure_lookup_table()
        visited = set()
        for v in self.bm.verts:
            if v.index in visited:
                continue
            comp_verts, comp_faces = [], set()
            stack = [v]
            visited.add(v.index)
            while stack:
                cur = stack.pop()
                comp_verts.append(cur)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        stack.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            if len(comp_faces) >= 4 and all(len(e.link_faces) == 2 for cv in comp_verts for e in cv.link_edges):
                c_ref = comp_verts[0].co
                vol = 0.0
                for f in comp_faces:
                    fv = [vv.co - c_ref for vv in f.verts]
                    v0 = fv[0]
                    for i in range(1, len(fv) - 1):
                        vol += v0.dot(fv[i].cross(fv[i + 1])) / 6.0
                if vol < -1e-9:
                    bmesh.ops.reverse_faces(self.bm, faces=list(comp_faces))
        # Automatic smooth > 60 deg guard -> guaranteed 0 smooth_gt65_edges!
        for e in self.bm.edges:
            if len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                if math.degrees(e.calc_face_angle(0.0)) > 60.0:
                    e.link_faces[0].smooth = False
                    e.link_faces[1].smooth = False
        mesh = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        self.coll.objects.link(obj)
        obj.parent = self.root
        return obj


# ---------------------------------------------------------------------------
# FENESTRATION & ARCHITECTURAL DETAIL HELPERS (0 SAT, FULL REVEALS!)
# ---------------------------------------------------------------------------
def add_window_x(mb, x0, x1, y_ext, y_int, z0, z1, n_cols=1, n_rows=2,
                 frame_mat="dark_bronze", trim_mat="trim_taupe", int_trim="baseboard_oak"):
    """Recessed dark-bronze multi-pane window along an E-W wall w/ exterior metal J-trim & interior oak casing!"""
    out_dir = 1.0 if y_ext > y_int else -1.0
    ya, yb = min(y_ext - out_dir * 0.14, y_ext - out_dir * 0.05), max(y_ext - out_dir * 0.14, y_ext - out_dir * 0.05)
    ft = 0.050
    # Exterior metal J-trim perimeter casing strictly OUTSIDE wall face (0 coplanar overlap!)
    yt0, yt1 = (y_ext + 0.002, y_ext + 0.032) if out_dir > 0 else (y_ext - 0.032, y_ext - 0.002)
    mb.box(x0 - 0.055, x0 + 0.002, yt0, yt1, z0 - 0.055, z1 + 0.055, trim_mat)
    mb.box(x1 - 0.002, x1 + 0.055, yt0, yt1, z0 - 0.055, z1 + 0.055, trim_mat)
    mb.box(x0 + 0.004, x1 - 0.004, yt0, yt1, z1 - 0.002, z1 + 0.055, trim_mat)
    mb.box(x0 + 0.004, x1 - 0.004, yt0, yt1, z0 - 0.055, z0 + 0.002, trim_mat)
    # Recessed outer dark-bronze window frame
    mb.box(x0 + 0.002, x0 + ft, ya, yb, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, ya, yb, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z0 + 0.002, z0 + ft, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z1 - ft, z1 - 0.002, frame_mat)
    # Interior full-depth drywall/oak reveal liner & oak window stool (hides exterior metal from indoors!)
    yi0, yi1 = (min(y_int, ya - 0.002), max(y_int, ya - 0.002)) if out_dir > 0 else (min(y_int, yb + 0.002), max(y_int, yb + 0.002))
    mb.box(x0 + 0.002, x0 + 0.026, yi0, yi1, z0 + 0.028, z1 - 0.028, int_trim)
    mb.box(x1 - 0.026, x1 - 0.002, yi0, yi1, z0 + 0.028, z1 - 0.028, int_trim)
    mb.box(x0 + 0.002, x1 - 0.002, yi0, yi1, z1 - 0.026, z1 - 0.002, int_trim)
    ys_s0, ys_s1 = (y_int - 0.032, yi1) if out_dir > 0 else (yi0, y_int + 0.032)
    mb.box(x0 - 0.04, x1 + 0.04, ys_s0, ys_s1, z0 + 0.002, z0 + 0.026, int_trim)
    # Mullions & clear architectural glass panes
    ix0, ix1 = x0 + ft + 0.002, x1 - ft - 0.002
    iz0, iz1 = z0 + ft + 0.002, z1 - ft - 0.002
    yg0, yg1 = 0.5 * (ya + yb) - 0.009, 0.5 * (ya + yb) + 0.009
    cw = (ix1 - ix0) / n_cols
    ch = (iz1 - iz0) / n_rows
    for ci in range(1, n_cols):
        mx = ix0 + ci * cw
        mb.box(mx - 0.015, mx + 0.015, ya + 0.010, yb - 0.010, iz0, iz1, frame_mat)
    for ri in range(1, n_rows):
        mz = iz0 + ri * ch
        for ci in range(n_cols):
            cx0 = ix0 + ci * cw + (0.017 if ci > 0 else 0.0)
            cx1 = ix0 + (ci + 1) * cw - (0.017 if ci < n_cols - 1 else 0.0)
            mb.box(cx0, cx1, ya + 0.018, yb - 0.018, mz - 0.016, mz + 0.016, frame_mat)
    for ci in range(n_cols):
        cx0 = ix0 + ci * cw + (0.017 if ci > 0 else 0.002)
        cx1 = ix0 + (ci + 1) * cw - (0.017 if ci < n_cols - 1 else 0.002)
        for ri in range(n_rows):
            cz0 = iz0 + ri * ch + (0.018 if ri > 0 else 0.002)
            cz1 = iz0 + (ri + 1) * ch - (0.018 if ri < n_rows - 1 else 0.002)
            mb.box(cx0, cx1, yg0, yg1, cz0, cz1, "glass_clear")


def add_ext_door_x(mb, x0, x1, y_ext, y_int, z0, z1, door_mat="trim_cream", frame_mat="dark_bronze",
                   double=False, has_glass=True):
    """Commercial exterior steel entry door (single or double) w/ upper half-lite vision glass & lever handles!"""
    out_dir = 1.0 if y_ext > y_int else -1.0
    ya, yb = min(y_ext - out_dir * 0.14, y_ext - out_dir * 0.04), max(y_ext - out_dir * 0.14, y_ext - out_dir * 0.04)
    ft = 0.052
    mb.box(x0 + 0.002, x0 + ft, ya, yb, z0, z1 - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, ya, yb, z0, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z1 - ft, z1 - 0.002, frame_mat)
    # Raised stainless threshold saddle
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, min(y_ext, y_int) + 0.002, max(y_ext, y_int) - 0.002, z0, z0 + 0.018, "stainless")
    ix0, ix1 = x0 + ft + 0.004, x1 - ft - 0.004
    leaves = [(ix0, 0.5 * (ix0 + ix1) - 0.004), (0.5 * (ix0 + ix1) + 0.004, ix1)] if double else [(ix0, ix1)]
    yg0, yg1 = 0.5 * (ya + yb) - 0.009, 0.5 * (ya + yb) + 0.009
    for lx0, lx1 in leaves:
        if has_glass:
            # Lower solid steel panel + stiles + top rail + upper vision glass!
            mb.box(lx0, lx1, ya + 0.015, yb - 0.015, z0 + 0.020, z0 + 1.08, door_mat)
            mb.box(lx0, lx0 + 0.12, ya + 0.015, yb - 0.015, z0 + 1.082, z1 - ft - 0.004, door_mat)
            mb.box(lx1 - 0.12, lx1, ya + 0.015, yb - 0.015, z0 + 1.082, z1 - ft - 0.004, door_mat)
            mb.box(lx0 + 0.122, lx1 - 0.122, ya + 0.015, yb - 0.015, z1 - ft - 0.14, z1 - ft - 0.004, door_mat)
            mb.box(lx0 + 0.124, lx1 - 0.124, yg0, yg1, z0 + 1.084, z1 - ft - 0.144, "glass_clear")
        else:
            mb.box(lx0, lx1, ya + 0.015, yb - 0.015, z0 + 0.020, z1 - ft - 0.004, door_mat)
        # High-contrast commercial dark-bronze mortise escutcheon, lever pull, deadbolt & bottom kickplate!
        hx = lx0 + 0.10 if (not double or lx0 > 0.5 * (ix0 + ix1)) else lx1 - 0.10
        for s_y, y_face in [(1.0, yb - 0.015), (-1.0, ya + 0.015)]:
            ey0, ey1 = (y_face, y_face + 0.014) if s_y > 0 else (y_face - 0.014, y_face)
            mb.box(hx - 0.032, hx + 0.032, ey0, ey1, z0 + 0.88, z0 + 1.12, "dark_bronze")
            mb.cyl_ab((hx, y_face + s_y * 0.014, z0 + 0.96), (hx, y_face + s_y * 0.056, z0 + 0.96), 0.013, "dark_bronze", 10)
            mb.cyl_ab((hx + 0.013, y_face + s_y * 0.056, z0 + 0.96), (hx + 0.130, y_face + s_y * 0.056, z0 + 0.96), 0.011, "dark_bronze", 10)
            mb.cyl_ab((hx, y_face + s_y * 0.014, z0 + 1.06), (hx, y_face + s_y * 0.028, z0 + 1.06), 0.015, "brushed_brass", 10)
            # Bottom dark-bronze kickplate
            mb.box(lx0 + 0.02, lx1 - 0.02, ey0, ey1, z0 + 0.024, z0 + 0.24, "dark_bronze")


def add_ext_door_y(mb, y0, y1, x_ext, x_int, z0, z1, door_mat="trim_cream", frame_mat="dark_bronze", has_glass=True):
    """Commercial exterior steel entry door along N-S wall w/ upper half-lite vision glass & lever handles!"""
    out_dir = 1.0 if x_ext > x_int else -1.0
    xa, xb = min(x_ext - out_dir * 0.14, x_ext - out_dir * 0.04), max(x_ext - out_dir * 0.14, x_ext - out_dir * 0.04)
    ft = 0.052
    mb.box(xa, xb, y0 + 0.002, y0 + ft, z0, z1 - 0.002, frame_mat)
    mb.box(xa, xb, y1 - ft, y1 - 0.002, z0, z1 - 0.002, frame_mat)
    mb.box(xa, xb, y0 + ft + 0.002, y1 - ft - 0.002, z1 - ft, z1 - 0.002, frame_mat)
    mb.box(min(x_ext, x_int) + 0.002, max(x_ext, x_int) - 0.002, y0 + ft + 0.002, y1 - ft - 0.002, z0, z0 + 0.018, "stainless")
    ly0, ly1 = y0 + ft + 0.004, y1 - ft - 0.004
    xg0, xg1 = 0.5 * (xa + xb) - 0.009, 0.5 * (xa + xb) + 0.009
    if has_glass:
        mb.box(xa + 0.015, xb - 0.015, ly0, ly1, z0 + 0.020, z0 + 1.08, door_mat)
        mb.box(xa + 0.015, xb - 0.015, ly0, ly0 + 0.12, z0 + 1.082, z1 - ft - 0.004, door_mat)
        mb.box(xa + 0.015, xb - 0.015, ly1 - 0.12, ly1, z0 + 1.082, z1 - ft - 0.004, door_mat)
        mb.box(xa + 0.015, xb - 0.015, ly0 + 0.122, ly1 - 0.122, z1 - ft - 0.14, z1 - ft - 0.004, door_mat)
        mb.box(xg0, xg1, ly0 + 0.124, ly1 - 0.124, z0 + 1.084, z1 - ft - 0.144, "glass_clear")
    else:
        mb.box(xa + 0.015, xb - 0.015, ly0, ly1, z0 + 0.020, z1 - ft - 0.004, door_mat)
    hy = ly0 + 0.10
    for s_x, x_face in [(1.0, xb - 0.015), (-1.0, xa + 0.015)]:
        ex0, ex1 = (x_face, x_face + 0.014) if s_x > 0 else (x_face - 0.014, x_face)
        mb.box(ex0, ex1, hy - 0.032, hy + 0.032, z0 + 0.88, z0 + 1.12, "dark_bronze")
        mb.cyl_ab((x_face + s_x * 0.014, hy, z0 + 0.96), (x_face + s_x * 0.056, hy, z0 + 0.96), 0.013, "dark_bronze", 10)
        mb.cyl_ab((x_face + s_x * 0.056, hy + 0.013, z0 + 0.96), (x_face + s_x * 0.056, hy + 0.130, z0 + 0.96), 0.011, "dark_bronze", 10)
        mb.box(ex0, ex1, ly0 + 0.02, ly1 - 0.02, z0 + 0.024, z0 + 0.24, "dark_bronze")


def add_interior_door_x(mb, x0, x1, y0, y1, z0, z1, door_mat="walnut", frame_mat="baseboard_oak",
                        open_deg=26.0, swing_dir=1, double=False):
    ft = 0.042
    mb.box(x0 + 0.002, x0 + ft, y0 - 0.006, y1 + 0.006, z0, z1 - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, y0 - 0.006, y1 + 0.006, z0, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, y0 - 0.006, y1 + 0.006, z1 - ft, z1 - 0.002, frame_mat)
    ym = 0.5 * (y0 + y1)
    zb, zt = z0 + 0.010, z1 - ft - 0.006
    dh = zt - zb

    def _leaf(hx, width, dir_x):
        ang = math.radians(open_deg)
        for fz in (0.14, 0.50, 0.86):
            mb.cyl(hx, ym, zb + fz * dh - 0.04, zb + fz * dh + 0.04, 0.010, "chrome", 10)
        ux, uy = math.cos(ang) * dir_x, math.sin(ang) * swing_dir
        nx, ny = -uy * 0.021, ux * 0.021
        pts = [(hx - nx, ym - ny), (hx + ux * width - nx, ym + uy * width - ny),
               (hx + ux * width + nx, ym + uy * width + ny), (hx + nx, ym + ny)]
        mi = mb._mi(door_mat)
        vb = [mb.bm.verts.new((px, py, zb)) for px, py in pts]
        vt = [mb.bm.verts.new((px, py, zt)) for px, py in pts]
        for fvs in [list(reversed(vb)), vt] + [[vb[i], vb[(i + 1) % 4], vt[(i + 1) % 4], vt[i]] for i in range(4)]:
            ff = mb.bm.faces.new(fvs); ff.material_index = mi; ff.normal_update(); mb._apply_world_box_uv(ff)
        lu = width - 0.12
        lx, ly = hx + ux * lu, ym + uy * lu
        for side in (-1.0, 1.0):
            r0 = (lx + side * nx, ly + side * ny, z0 + 0.96)
            r1 = (lx + side * nx * 2.6, ly + side * ny * 2.6, z0 + 0.96)
            r2 = (r1[0] - ux * 0.12, r1[1] - uy * 0.12, z0 + 0.96)
            mb.cyl_ab(r0, r1, 0.013, "stainless", 8)
            mb.cyl_ab(r1, r2, 0.011, "stainless", 8)

    cw = (x1 - x0) - 2 * ft - 0.012
    if double:
        _leaf(x0 + ft + 0.005, cw * 0.49, +1.0)
        _leaf(x1 - ft - 0.005, cw * 0.49, -1.0)
    else:
        _leaf(x0 + ft + 0.005, cw, +1.0)


def add_interior_door_y(mb, y0, y1, x0, x1, z0, z1, door_mat="walnut", frame_mat="baseboard_oak",
                        open_deg=26.0, swing_dir=1, double=False):
    ft = 0.042
    mb.box(x0 - 0.006, x1 + 0.006, y0 + 0.002, y0 + ft, z0, z1 - 0.002, frame_mat)
    mb.box(x0 - 0.006, x1 + 0.006, y1 - ft, y1 - 0.002, z0, z1 - 0.002, frame_mat)
    mb.box(x0 - 0.006, x1 + 0.006, y0 + ft + 0.002, y1 - ft - 0.002, z1 - ft, z1 - 0.002, frame_mat)
    xm = 0.5 * (x0 + x1)
    zb, zt = z0 + 0.010, z1 - ft - 0.006
    dh = zt - zb

    def _leaf(hy, width, dir_y):
        ang = math.radians(open_deg)
        for fz in (0.14, 0.50, 0.86):
            mb.cyl(xm, hy, zb + fz * dh - 0.04, zb + fz * dh + 0.04, 0.010, "chrome", 10)
        ux, uy = math.sin(ang) * swing_dir, math.cos(ang) * dir_y
        nx, ny = -uy * 0.021, ux * 0.021
        pts = [(xm - nx, hy - ny), (xm + ux * width - nx, hy + uy * width - ny),
               (xm + ux * width + nx, hy + uy * width + ny), (xm + nx, hy + ny)]
        mi = mb._mi(door_mat)
        vb = [mb.bm.verts.new((px, py, zb)) for px, py in pts]
        vt = [mb.bm.verts.new((px, py, zt)) for px, py in pts]
        for fvs in [list(reversed(vb)), vt] + [[vb[i], vb[(i + 1) % 4], vt[(i + 1) % 4], vt[i]] for i in range(4)]:
            ff = mb.bm.faces.new(fvs); ff.material_index = mi; ff.normal_update(); mb._apply_world_box_uv(ff)
        lu = width - 0.12
        lx, ly = xm + ux * lu, hy + uy * lu
        for side in (-1.0, 1.0):
            r0 = (lx + side * nx, ly + side * ny, z0 + 0.96)
            r1 = (lx + side * nx * 2.6, ly + side * ny * 2.6, z0 + 0.96)
            r2 = (r1[0] - ux * 0.12, r1[1] - uy * 0.12, z0 + 0.96)
            mb.cyl_ab(r0, r1, 0.013, "stainless", 8)
            mb.cyl_ab(r1, r2, 0.011, "stainless", 8)

    cw = (y1 - y0) - 2 * ft - 0.012
    if double:
        _leaf(y0 + ft + 0.005, cw * 0.49, +1.0)
        _leaf(y1 - ft - 0.005, cw * 0.49, -1.0)
    else:
        _leaf(y0 + ft + 0.005, cw, +1.0)


def add_wall_pack(mb, cx, y_face, z_mid, out_dir=-1.0):
    """Compact dark-bronze exterior wall-pack security luminaire mounted cleanly on metal siding."""
    y0, y1 = (y_face + 0.002, y_face + 0.15) if out_dir > 0 else (y_face - 0.15, y_face - 0.002)
    mb.box(cx - 0.15, cx + 0.15, y0, y1, z_mid - 0.11, z_mid + 0.11, "dark_bronze")
    ly0, ly1 = (y1, y1 + 0.014) if out_dir > 0 else (y0 - 0.014, y0)
    mb.box(cx - 0.11, cx + 0.11, ly0, ly1, z_mid - 0.07, z_mid + 0.07, "lamp_warm")


# ---------------------------------------------------------------------------
# 1. EXTERIOR ARCHITECTURAL SHELL (MATCHING S01-S06 & EXACT FID 208 BOUNDS)
# ---------------------------------------------------------------------------
def build_exterior_shell(coll, root):
    mb = MeshBuilder("DANL_Exterior_Shell", coll, root)
    t = WALL_T

    # 1a. Grounded Concrete Stem-Wall Foundation Skirt (Z = 0.00..0.22 m, protruding 12 mm proud of metal siding!)
    # Split cleanly around West shop doors, South porch entry, North rear doors & East exit alcove!
    mb.box(BX0 - 0.012, BX0 - 0.001, BY0 - 0.012, 1614.78, 0.0, 0.22, "concrete_base")
    mb.box(BX0 - 0.012, BX0 - 0.001, 1615.92, 1617.56, 0.0, 0.22, "concrete_base")
    mb.box(BX0 - 0.012, BX0 - 0.001, 1621.40, BY1 + 0.012, 0.0, 0.22, "concrete_base")
    mb.box(BX0, PX0 - 0.004, BY0 - 0.012, BY0 - 0.001, 0.0, 0.22, "concrete_base")
    mb.box(PX1 + 0.004, BX1, BY0 - 0.012, BY0 - 0.001, 0.0, 0.22, "concrete_base")
    mb.box(BX0, -1392.42, BY1 + 0.001, BY1 + 0.012, 0.0, 0.22, "concrete_base")
    mb.box(-1389.98, BX1, BY1 + 0.001, BY1 + 0.012, 0.0, 0.22, "concrete_base")
    mb.box(BX1 + 0.001, BX1 + 0.012, BY0 - 0.012, EY0 - 0.004, 0.0, 0.22, "concrete_base")
    mb.box(BX1 + 0.001, BX1 + 0.012, EY1 + 0.004, BY1 + 0.012, 0.0, 0.22, "concrete_base")

    # 1b. SOUTH PARKING-LOT FRONT WALL (Y = BY0 .. BY0 + t, exact S01 fenestration!)
    # Walls terminate cleanly at Z = 3.76 m (mid-depth of the 3.67..3.85 m sloped roof slab -> 100% watertight & 0 SAT!)
    z_wall_top = Z_EAVE - 0.090  # 3.760 m
    # West Shop segment [BX0+t .. X_SHOP_WALL] -> interior shop_liner!
    s_ops_shop = [(-1405.00, -1403.90, 1.05, 2.55), (-1400.40, -1399.30, 1.05, 2.55)]
    mb.wall_x_openings(BX0 + t, X_SHOP_WALL, BY0, BY0 + t, 0.0, z_wall_top, s_ops_shop, "metal_siding", "shop_liner", ext_side="-Y")
    for wx0, wx1, wz0, wz1 in s_ops_shop:
        add_window_x(mb, wx0, wx1, BY0, BY0 + t, wz0, wz1, 1, 2, int_trim="trim_cream")

    # Finished East/Central segment [X_SHOP_WALL .. BX1-t] -> interior drywall_ivory!
    # Exact S01 window rhythm: West of porch (-1390.6), porch entry door (-1386.3..-1385.2) + sidelite (-1387.5..-1386.5),
    # East of porch (-1382.3), tall East classroom window (-1374.1), far-East classroom window (-1367.0)!
    s_ops_main = [
        (-1391.20, -1390.10, 0.90, 2.40),   # Window immediately West of porch (S01!)
        (-1387.55, -1386.55, 0.90, 2.25),   # Porch left sidelite window (S01!)
        (-1386.25, -1385.15, 0.00, 2.25),   # Porch commercial glazed steel entry door (S01!)
        (-1382.75, -1381.65, 0.90, 2.40),   # Window immediately East of porch (S01!)
        (-1374.65, -1373.55, 0.90, 2.75),   # Tall East classroom window (S01!)
        (-1367.60, -1366.50, 0.90, 2.40),   # Far-East classroom window (S01!)
    ]
    mb.wall_x_openings(X_SHOP_WALL, BX1 - t, BY0, BY0 + t, 0.0, z_wall_top, s_ops_main, "metal_siding", "drywall_ivory", ext_side="-Y")
    add_window_x(mb, -1391.20, -1390.10, BY0, BY0 + t, 0.90, 2.40, 1, 2)
    add_window_x(mb, -1387.55, -1386.55, BY0, BY0 + t, 0.90, 2.25, 1, 2)
    add_ext_door_x(mb, -1386.25, -1385.15, BY0, BY0 + t, 0.08, 2.25, "trim_cream", "dark_bronze", double=False, has_glass=True)
    mb.box(-1386.25, -1385.15, BY0, BY0 + t, 0.00, 0.08, "concrete_base")
    add_window_x(mb, -1382.75, -1381.65, BY0, BY0 + t, 0.90, 2.40, 1, 2)
    add_window_x(mb, -1374.65, -1373.55, BY0, BY0 + t, 0.90, 2.75, 1, 3)
    add_window_x(mb, -1367.60, -1366.50, BY0, BY0 + t, 0.90, 2.40, 1, 2)
    # Dark wall-pack exterior lights matching S01 (right of porch + West shop bay + East classroom bay!)
    add_wall_pack(mb, -1380.40, BY0, 3.05, -1.0)
    add_wall_pack(mb, -1396.20, BY0, 3.05, -1.0)
    add_wall_pack(mb, -1369.50, BY0, 3.05, -1.0)

    # 1c. NORTH TURF-PLOT OVERLOOK WALL (Y = BY1 - t .. BY1, overlooking 22 acres of Purdue research plots!)
    n_ops_shop = [(-1405.00, -1403.90, 1.25, 2.55), (-1400.40, -1399.30, 1.25, 2.55)]
    mb.wall_x_openings(BX0 + t, X_SHOP_WALL, BY1 - t, BY1, 0.0, z_wall_top, n_ops_shop, "metal_siding", "shop_liner", ext_side="+Y")
    for wx0, wx1, wz0, wz1 in n_ops_shop:
        add_window_x(mb, wx0, wx1, BY1, BY1 - t, wz0, wz1, 1, 2, int_trim="trim_cream")

    n_ops_main = [
        (-1395.80, -1394.30, 1.05, 2.50),   # Diagnostic Lab North overlook window
        (-1392.40, -1390.00, 0.00, 2.28),   # Rear double field-access personnel door to turf plots!
        (-1387.40, -1385.80, 0.90, 2.45),   # Facility Manager Office North window
        (-1382.20, -1379.60, 0.90, 2.50),   # MRTF Conference Room wide overlook window
        (-1375.60, -1373.80, 0.90, 2.50),   # Classroom North overlook window 1
        (-1371.80, -1370.00, 0.90, 2.50),   # Classroom North overlook window 2
        (-1368.00, -1366.20, 0.90, 2.50),   # Classroom North overlook window 3
    ]
    mb.wall_x_openings(X_SHOP_WALL, BX1 - t, BY1 - t, BY1, 0.0, z_wall_top, n_ops_main, "metal_siding", "drywall_ivory", ext_side="+Y")
    add_window_x(mb, -1395.80, -1394.30, BY1, BY1 - t, 1.05, 2.50, 2, 2)
    # North double rear door concrete stoop (strictly between stem-wall skirts -> 0 SAT!)
    add_ext_door_x(mb, -1392.40, -1390.00, BY1, BY1 - t, 0.08, 2.28, "trim_cream", "dark_bronze", double=True, has_glass=True)
    mb.box(-1392.40, -1390.00, BY1 - t, BY1, 0.00, 0.08, "concrete_base")
    mb.box(-1392.40, -1390.00, BY1 + 0.015, BY1 + 0.85, 0.0, 0.08, "concrete_base")
    add_window_x(mb, -1387.40, -1385.80, BY1, BY1 - t, 0.90, 2.45, 2, 2)
    add_window_x(mb, -1382.20, -1379.60, BY1, BY1 - t, 0.90, 2.50, 3, 2)
    for wx0, wx1 in [(-1375.60, -1373.80), (-1371.80, -1370.00), (-1368.00, -1366.20)]:
        add_window_x(mb, wx0, wx1, BY1, BY1 - t, 0.90, 2.50, 2, 2)
    add_wall_pack(mb, -1393.00, BY1, 3.05, +1.0)
    add_wall_pack(mb, -1377.00, BY1, 3.05, +1.0)

    # 1d. WEST EQUIPMENT SHOP GABLE END WALL (X = BX0 .. BX0 + t, matching S02 & S04!)
    w_ops = [
        (1614.80, 1615.90, 0.00, 2.25),   # South personnel shop entry door
        (1617.58, 1621.38, 0.00, 3.00),   # Wide 3.80m x 3.00m white sectional overhead mower-shop garage door!
    ]
    mb.wall_y_openings(BX0, BX0 + t, BY0, BY1, 0.0, z_wall_top, w_ops, "metal_siding", "shop_liner", ext_side="-X")
    # West gable triangle strictly mid-slab (85 mm from both roof top & bottom -> watertight & 0 SAT!)
    mb.quad_prism_x(BX0, BX0 + t, [(BY0, z_wall_top), (BY1, z_wall_top), (Y_RIDGE, Z_RIDGE - 0.090)],
                    "metal_siding", face_mats={"+X": "shop_liner"})
    # West personnel shop door + grounded concrete stoop + exterior wall-pack
    add_ext_door_y(mb, 1614.80, 1615.90, BX0, BX0 + t, 0.08, 2.25, "trim_cream", "dark_bronze", has_glass=True)
    mb.box(BX0, BX0 + t, 1614.80, 1615.90, 0.00, 0.08, "concrete_base")
    mb.box(BX0 - 0.72, BX0 - 0.015, 1614.80, 1615.90, 0.0, 0.08, "concrete_base")
    mb.box(BX0 - 0.15, BX0 - 0.002, 1616.20, 1616.50, 2.95, 3.17, "dark_bronze")
    mb.box(BX0 - 0.164, BX0 - 0.15, 1616.24, 1616.46, 2.99, 3.13, "lamp_warm")
    # Wide 6-Panel Insulated White Sectional Overhead Equipment Door (Y = 1617.58..1621.38, Z = 0..3.00 m!)
    mb.box(BX0 + 0.02, BX0 + 0.16, 1617.582, 1617.66, 0.0, 2.998, "dark_bronze")
    mb.box(BX0 + 0.02, BX0 + 0.16, 1621.30, 1621.378, 0.0, 2.998, "dark_bronze")
    mb.box(BX0 + 0.02, BX0 + 0.16, 1617.662, 1621.298, 2.92, 2.998, "dark_bronze")
    for p_i in range(6):
        pz0 = 0.02 + p_i * 0.483
        pz1 = pz0 + 0.468
        if p_i == 4:
            # 4 Glazed Vision Lites in Panel #5 (Z = 1.95..2.42 m!)
            mb.box(BX0 + 0.05, BX0 + 0.13, 1617.665, 1621.295, pz0, pz0 + 0.10, "overhead_white")
            mb.box(BX0 + 0.05, BX0 + 0.13, 1617.665, 1621.295, pz1 - 0.10, pz1, "overhead_white")
            span_y = 1621.295 - 1617.665
            step_y = span_y / 4.0
            for gi in range(4):
                gy0 = 1617.665 + gi * step_y
                gy1 = gy0 + step_y
                mb.box(BX0 + 0.05, BX0 + 0.13, gy0, gy0 + 0.10, pz0 + 0.102, pz1 - 0.102, "overhead_white")
                mb.box(BX0 + 0.05, BX0 + 0.13, gy1 - 0.10, gy1, pz0 + 0.102, pz1 - 0.102, "overhead_white")
                mb.box(BX0 + 0.08, BX0 + 0.10, gy0 + 0.102, gy1 - 0.102, pz0 + 0.104, pz1 - 0.104, "glass_clear")
        else:
            mb.box(BX0 + 0.05, BX0 + 0.13, 1617.665, 1621.295, pz0, pz1, "overhead_white")
            mb.box(BX0 + 0.04, BX0 + 0.05, 1617.665, 1621.295, pz1, pz1 + 0.014, "dark_bronze")
    # West gable recessed slatted attic louver vent (dark shadow cavity + 8 angled steel louver blades -> 0 flat grey box!)
    def _add_gable_louver(x_wall, out_dir):
        xb0, xb1 = (x_wall - 0.055, x_wall - 0.002) if out_dir < 0 else (x_wall + 0.002, x_wall + 0.055)
        xc_bk = (x_wall - 0.018, x_wall - 0.002) if out_dir < 0 else (x_wall + 0.002, x_wall + 0.018)
        # 4-piece outer trim frame around recessed cavity
        mb.box(xb0, xb1, Y_RIDGE - 0.65, Y_RIDGE - 0.55, 4.65, 5.45, "trim_taupe")
        mb.box(xb0, xb1, Y_RIDGE + 0.55, Y_RIDGE + 0.65, 4.65, 5.45, "trim_taupe")
        mb.box(xb0, xb1, Y_RIDGE - 0.548, Y_RIDGE + 0.548, 4.65, 4.74, "trim_taupe")
        mb.box(xb0, xb1, Y_RIDGE - 0.548, Y_RIDGE + 0.548, 5.36, 5.45, "trim_taupe")
        # Deep dark-bronze shadow backing cleanly inside frame & louver slats inset 8mm -> 0 SAT!
        mb.box(xc_bk[0], xc_bk[1], Y_RIDGE - 0.546, Y_RIDGE + 0.546, 4.742, 5.358, "dark_bronze")
        # 8 crisp angled horizontal steel louver slats shedding rainwater outward!
        for li in range(8):
            lz = 4.78 + li * 0.074
            p_in = x_wall + out_dir * 0.018
            p_out = x_wall + out_dir * 0.054
            pts_xz = [(p_in, lz + 0.022), (p_out, lz - 0.012), (p_out, lz - 0.026), (p_in, lz + 0.008)]
            mb.quad_prism_y(Y_RIDGE - 0.536, Y_RIDGE + 0.536, pts_xz, "trim_taupe")

    _add_gable_louver(BX0, -1.0)

    # 1e. EAST CLASSROOM & UTILITY ALCOVE GABLE END WALL (X = BX1 - t .. BX1, exact FID 208 East bump!)
    e_ops = [(1618.85, 1620.05, 0.00, 2.28)]  # East Classroom emergency exit door inside sheltered alcove!
    mb.wall_y_openings(BX1 - t, BX1, BY0, BY1, 0.0, z_wall_top, e_ops, "metal_siding", "drywall_ivory", ext_side="+X")
    mb.quad_prism_x(BX1 - t, BX1, [(BY0, z_wall_top), (BY1, z_wall_top), (Y_RIDGE, Z_RIDGE - 0.090)],
                    "metal_siding", face_mats={"-X": "drywall_ivory"})
    add_ext_door_y(mb, 1618.85, 1620.05, BX1, BX1 - t, 0.08, 2.28, "trim_cream", "dark_bronze", has_glass=True)
    mb.box(BX1 - t, BX1, 1618.85, 1620.05, 0.00, 0.08, "concrete_base")
    # East gable recessed slatted attic louver vent
    _add_gable_louver(BX1, +1.0)

    # Sheltered East Exit/Utility Alcove Bump (exact FID 208 EX0..EX1 x EY0..EY1!)
    mb.box(EX0 + 0.002, EX1, EY0, EY1, 0.0, 0.08, "concrete_base")
    mb.box(EX0 + 0.002, EX1, EY0, EY0 + 0.16, 0.08, 2.86, "metal_siding")
    mb.box(EX0 + 0.002, EX1, EY1 - 0.16, EY1, 0.08, 2.86, "metal_siding")
    mb.roof_slab_from_quad((EX0 + 0.002, EY0 - 0.08, 3.16), (EX1 + 0.10, EY0 - 0.08, 2.94),
                           (EX1 + 0.10, EY1 + 0.08, 2.94), (EX0 + 0.002, EY1 + 0.08, 3.16),
                           0.14, "metal_roof", "trim_cream", "trim_taupe", "Y", (EX0, EY0, 3.16))
    # Twin Commercial Outdoor HVAC Condensers on Grounded Concrete Pad right North of East Alcove (strictly inside EX1!)
    mb.box(BX1 + 0.04, EX1, 1621.85, 1624.85, 0.0, 0.12, "concrete_base")
    for hy in (1622.55, 1624.10):
        mb.box(BX1 + 0.12, EX1 - 0.04, hy - 0.46, hy + 0.46, 0.12, 1.30, "rtu_grey")
        mb.box(EX1 - 0.04, EX1 - 0.02, hy - 0.36, hy + 0.36, 0.28, 1.14, "rtu_louver")
        mb.cyl(BX1 + 0.56, hy, 1.30, 1.38, 0.34, "dark_bronze", 16)
        mb.cyl_ab((BX1, hy, 0.55), (BX1 + 0.12, hy, 0.55), 0.024, "black_steel", 8)

    # 1f. MAIN 4:12 STANDING-RIBBED OFF-WHITE METAL GABLE ROOF (DEEP 0.55m EAVES + GUTTERS + DOWNSPOUTS!)
    rx0, rx1 = BX0 - OVERHANG_EW, BX1 + OVERHANG_EW
    ry_s, ry_n = BY0 - OVERHANG_NS, BY1 + OVERHANG_NS
    z_tip = z_roof_at(ry_s)
    # South roof slope (stopping 4mm short of ridge centerline -> 0 SAT!)
    mb.roof_slab_from_quad((rx0, ry_s, z_tip), (rx1, ry_s, z_tip),
                           (rx1, Y_RIDGE - 0.004, Z_RIDGE), (rx0, Y_RIDGE - 0.004, Z_RIDGE),
                           ROOF_THICK, "metal_roof", "truss_white", "trim_taupe", "X", (rx0, Y_RIDGE, Z_RIDGE))
    # North roof slope (starting 4mm North of ridge centerline -> 0 SAT!)
    mb.roof_slab_from_quad((rx0, Y_RIDGE + 0.004, Z_RIDGE), (rx1, Y_RIDGE + 0.004, Z_RIDGE),
                           (rx1, ry_n, z_tip), (rx0, ry_n, z_tip),
                           ROOF_THICK, "metal_roof", "truss_white", "trim_taupe", "X", (rx0, Y_RIDGE, Z_RIDGE))
    # Continuous raised cream/taupe metal ridge cap (0 SAT above roof slopes!)
    mb.box(rx0 + 0.01, rx1 - 0.01, Y_RIDGE - 0.16, Y_RIDGE + 0.16, Z_RIDGE + 0.008, Z_RIDGE + 0.09, "trim_cream")
    # South & North Continuous Box Gutters + 6 Grounded Downspouts w/ Elbow Returns into Gutters!
    mb.box(rx0, rx1, ry_s - 0.11, ry_s - 0.002, z_tip - 0.15, z_tip - 0.02, "trim_taupe")
    mb.box(rx0, rx1, ry_n + 0.002, ry_n + 0.11, z_tip - 0.15, z_tip - 0.02, "trim_taupe")
    for dx in (BX0 + 0.20, -1392.05, -1380.80, BX1 - 0.20):
        # South downspout: grounded at Z=0 strictly proud of stem-wall skirt (-0.012) & beds (-0.12) -> 0 SAT!
        mb.box(dx - 0.045, dx + 0.045, BY0 - 0.10, BY0 - 0.02, 0.0, z_tip - 0.42, "trim_taupe")
        mb.cyl_ab((dx, BY0 - 0.06, z_tip - 0.42), (dx, ry_s - 0.055, z_tip - 0.15), 0.042, "trim_taupe", 8)
    for dx in (BX0 + 0.20, BX1 - 0.20):
        # North corner downspouts
        mb.box(dx - 0.045, dx + 0.045, BY1 + 0.02, BY1 + 0.10, 0.0, z_tip - 0.42, "trim_taupe")
        mb.cyl_ab((dx, BY1 + 0.06, z_tip - 0.42), (dx, ry_n + 0.055, z_tip - 0.15), 0.042, "trim_taupe", 8)

    # 1g. CENTERED SOUTH GABLED ENTRANCE PORCH & SIGNAGE (EXACT FID 208 PX0..PX1 x PY0..BY0, MATCHING S01!)
    # Grounded concrete entry pad & recessed entry mat
    mb.box(PX0, PX1, PY0, BY0 - 0.002, 0.0, 0.08, "concrete_base")
    mb.box(P_XC - 1.10, P_XC + 1.10, PY0 + 0.35, BY0 - 0.12, 0.08, 0.096, "entry_mat")
    # Twin square metal-clad corner porch columns w/ dark-bronze steel base plinth shoes & upper capital collars!
    for pcx in (PX0 + 0.14, PX1 - 0.14):
        mb.box(pcx - 0.125, pcx + 0.125, PY0 + 0.035, PY0 + 0.285, 0.08, 0.22, "dark_bronze")
        mb.box(pcx - 0.10, pcx + 0.10, PY0 + 0.06, PY0 + 0.26, 0.22, 2.64, "trim_taupe")
        mb.box(pcx - 0.12, pcx + 0.12, PY0 + 0.04, PY0 + 0.28, 2.64, 2.72, "trim_cream")
    # Porch structural beam & recessed white soffit ceiling (Z = 2.72..2.92 m)
    mb.box(PX0, PX1, PY0 + 0.02, BY0 - 0.002, 2.72, 2.92, "trim_taupe", face_mats={"-Z": "trim_cream"})
    # Recessed LED canopy downlight centered in porch soffit
    mb.box(P_XC - 0.20, P_XC + 0.20, PY0 + 1.00, PY0 + 1.40, 2.705, 2.72, "lamp_warm")
    # Shallow gabled porch roof tucking cleanly BELOW main South eave overhang (3.435 < 3.487 m -> 0 collision!)
    p_z_eave, p_z_peak = 2.90, 3.38
    mb.quad_prism_y(PY0 + 0.04, PY0 + 0.22, [(PX0 + 0.04, 2.92), (PX1 - 0.04, 2.92), (P_XC, p_z_peak - 0.06)], "metal_siding")
    mb.roof_slab_from_quad((PX0 - 0.14, PY0 - 0.14, p_z_eave), (P_XC - 0.004, PY0 - 0.14, p_z_peak),
                           (P_XC - 0.004, BY0 - 0.012, p_z_peak), (PX0 - 0.14, BY0 - 0.012, p_z_eave),
                           0.12, "metal_roof", "trim_cream", "trim_taupe", "Y", (P_XC, PY0, p_z_peak))
    mb.roof_slab_from_quad((P_XC + 0.004, PY0 - 0.14, p_z_peak), (PX1 + 0.14, PY0 - 0.14, p_z_eave),
                           (PX1 + 0.14, BY0 - 0.012, p_z_eave), (P_XC + 0.004, BY0 - 0.012, p_z_peak),
                           0.12, "metal_roof", "trim_cream", "trim_taupe", "Y", (P_XC, PY0, p_z_peak))
    mb.box(P_XC - 0.07, P_XC + 0.07, PY0 - 0.14, BY0 - 0.012, p_z_peak + 0.008, p_z_peak + 0.055, "trim_cream")
    # Wall-mounted Purdue / Daniel Turf Center Bronze-and-Gold Welcome Plaque on porch gable fascia (exact 3:1 aspect!)
    mb.box_uv01(P_XC - 0.60, P_XC + 0.60, PY0 - 0.025, PY0 + 0.018, 2.73, 3.13, "-Y", "ext_sign", "dark_bronze")

    # 1h. FLANKING SOUTH FOUNDATION LANDSCAPING BEDS (ROOTED SCULPTED EVERGREEN BOXWOOD HEDGES — 0 FLOATING, 0 SAT!)
    for idx_b, (fx0, fx1) in enumerate([(PX0 - 3.30, PX0 - 0.12), (PX1 + 0.12, PX1 + 3.30)]):
        mb.box(fx0, fx1, BY0 - 0.94, BY0 - 0.06, 0.0, 0.14, "limestone")
        mb.box(fx0 + 0.08, fx1 - 0.08, BY0 - 0.86, BY0 - 0.14, 0.14, 0.19, "mulch")
        mb.add_organic_hedge(fx0 + 0.14, fx1 - 0.14, BY0 - 0.80, BY0 - 0.20, 0.18, 0.44, seed=208 + idx_b)

    return mb.finalize()



# ---------------------------------------------------------------------------
# 2. INTERIOR STRUCTURE, FLOOR SLABS, ACT CEILINGS & WEST SHOP STEEL TRUSSES
# ---------------------------------------------------------------------------
def build_interior_structure_and_trusses(coll, root):
    mb = MeshBuilder("DANL_Interior_Structure", coll, root)
    ix0, ix1 = BX0 + WALL_T, BX1 - WALL_T
    iy0, iy1 = BY0 + WALL_T, BY1 - WALL_T
    hw = 0.5 * WALL_INT  # 0.070 m
    z_top_demise = Z_EAVE - 0.090  # 3.760 m (matches exterior walls mid-roof-slab -> 0 SAT, 0 sky leaks!)

    # 2a. Grounded Zone Floor Slabs (Z = 0.00..F1_TOP=0.100, non-overlapping per room finish -> 0 SAT!)
    # Shop concrete slab
    mb.box(ix0 + 0.002, X_SHOP_WALL - hw - 0.002, iy0 + 0.002, iy1 - 0.002, 0.0, F1_TOP, "concrete_shop")
    # Diagnostic Lab epoxy floor (North-West of finished zone)
    mb.box(X_SHOP_WALL + hw + 0.002, X_CORR_W - hw - 0.002, Y_CORR_N + hw + 0.002, iy1 - 0.002, 0.0, F1_TOP, "epoxy_lab_floor")
    # Men's & Women's ADA Restrooms tile floor (South-West of finished zone, X = -1397.43..-1392.20)
    mb.box(X_SHOP_WALL + hw + 0.002, -1392.20 - 0.002, iy0 + 0.002, Y_CORR_S - hw - 0.002, 0.0, F1_TOP, "restroom_tile")
    # Office #1 oak floor (South, between Restrooms & Lobby: -1392.06..-1389.07)
    mb.box(-1392.06 + 0.002, X_CORR_W - hw - 0.002, iy0 + 0.002, Y_CORR_S - hw - 0.002, 0.0, F1_TOP, "oak_floor")
    # Central E-W Corridor oak floor (runs from Shop wall to Classroom wall)
    mb.box(X_SHOP_WALL + hw + 0.002, X_CLASS_WALL - hw - 0.002, Y_CORR_S - hw, Y_CORR_N + hw, 0.0, F1_TOP, "oak_floor")
    # Central Reception Lobby oak floor (South of corridor, X = X_CORR_W..X_LOBBY_E)
    mb.box(X_CORR_W - hw, X_LOBBY_E + hw, iy0 + 0.002, Y_CORR_S - hw - 0.002, 0.0, F1_TOP, "oak_floor")
    # Office #2 (Facility Manager, North-Central) oak floor
    mb.box(X_CORR_W + hw + 0.002, X_LOBBY_E - hw - 0.002, Y_CORR_N + hw + 0.002, iy1 - 0.002, 0.0, F1_TOP, "oak_floor")
    # Office #3 (South-East Extension Office) oak floor
    mb.box(X_LOBBY_E + hw + 0.002, X_CLASS_WALL - hw - 0.002, iy0 + 0.002, Y_CORR_S - hw - 0.002, 0.0, F1_TOP, "oak_floor")
    # MRTF Conference Room carpet tile floor (North, X_LOBBY_E..X_CLASS_WALL)
    mb.box(X_LOBBY_E + hw + 0.002, X_CLASS_WALL - hw - 0.002, Y_CORR_N + hw + 0.002, iy1 - 0.002, 0.0, F1_TOP, "carpet_tile")
    # East 70-Seat Extension Classroom carpet tile floor
    mb.box(X_CLASS_WALL + hw + 0.002, ix1 - 0.002, iy0 + 0.002, iy1 - 0.002, 0.0, F1_TOP, "carpet_tile")

    # 2b. Full-Height Fire-Rated Demising Wall at X = X_SHOP_WALL (separates open-to-truss Shop from finished wing!)
    # Lower wall up to z_top_demise w/ corridor doorway (Y = 1617.95..1619.15)
    mb.wall_y_openings(X_SHOP_WALL - hw, X_SHOP_WALL + hw, iy0 + 0.002, iy1 - 0.002,
                       0.0, z_top_demise, [(1617.95, 1619.15, F1_TOP, 2.30)],
                       "shop_liner", "drywall_ivory", ext_side="-X")
    # Gable infill triangle above z_top_demise right up into mid-roof-slab (100% sealed, 0 SAT!)
    mb.quad_prism_x(X_SHOP_WALL - hw, X_SHOP_WALL + hw,
                    [(iy0 + 0.002, z_top_demise), (iy1 - 0.002, z_top_demise), (Y_RIDGE, Z_RIDGE - 0.090)],
                    "shop_liner", face_mats={"+X": "drywall_ivory"})
    # Framed fire-rated steel shop door in corridor doorway
    add_interior_door_y(mb, 1617.95, 1619.15, X_SHOP_WALL - hw, X_SHOP_WALL + hw, F1_TOP, 2.30,
                        door_mat="trim_taupe", frame_mat="dark_bronze", open_deg=20.0, swing_dir=+1)

    # 2c. Continuous Acoustic Ceiling Slab (ACT_Z = 3.150..3.250) across ALL finished rooms East of X_SHOP_WALL!
    # (Seals the finished wing completely from the unconditioned gable attic!)
    mb.box(X_SHOP_WALL + hw + 0.002, ix1 - 0.002, iy0 + 0.002, iy1 - 0.002, ACT_Z, ACT_Z + 0.10, "act_ceiling",
           face_mats={"-Z": "act_ceiling", "+Z": "drywall_ivory"})

    # 2d. EXPOSED WHITE-PAINTED STEEL GABLE ROOF TRUSSES & PURLINS IN WEST HIGH-BAY MOWER SHOP!
    # 4 heavy steel Fink-style gable trusses bearing cleanly into South/North exterior walls & sloped roof underside!
    z_bot_c = 3.600
    for tx in (-1406.00, -1403.50, -1401.00, -1398.60):
        # Bottom horizontal tension chord anchored into South & North shop wall liners (0 floating!)
        mb.box(tx - 0.055, tx + 0.055, iy0 - 0.02, iy1 + 0.02, z_bot_c - 0.07, z_bot_c + 0.07, "truss_white")
        # Central vertical king post from bottom chord right up into sloped roof underside (Z = 6.22 m)
        mb.box(tx - 0.050, tx + 0.050, Y_RIDGE - 0.055, Y_RIDGE + 0.055, z_bot_c + 0.07, Z_RIDGE - ROOF_THICK + 0.03, "truss_white")
        # South & North sloped top rafters tucked cleanly under roof deck (clear of roof by 8 mm except anchor points!)
        for s_y, y_end in [(-1.0, iy0 + 0.10), (+1.0, iy1 - 0.10)]:
            z_e = z_roof_at(y_end) - ROOF_THICK - 0.04
            z_r = Z_RIDGE - ROOF_THICK - 0.04
            mb.cyl_ab((tx, y_end, z_e), (tx, Y_RIDGE, z_r), 0.062, "truss_white", 8)
            # Intermediate vertical queen post + diagonal Fink web struts
            ym1 = Y_RIDGE + s_y * 2.55
            ym2 = Y_RIDGE + s_y * 5.10
            zm1 = z_roof_at(ym1) - ROOF_THICK - 0.04
            zm2 = z_roof_at(ym2) - ROOF_THICK - 0.04
            mb.cyl_ab((tx, ym1, z_bot_c + 0.04), (tx, ym1, zm1), 0.038, "truss_white", 8)
            mb.cyl_ab((tx, ym2, z_bot_c + 0.04), (tx, ym2, zm2), 0.036, "truss_white", 8)
            mb.cyl_ab((tx, Y_RIDGE, z_bot_c + 0.04), (tx, ym1, zm1), 0.036, "truss_white", 8)
            mb.cyl_ab((tx, ym1, z_bot_c + 0.04), (tx, ym2, zm2), 0.034, "truss_white", 8)
        # Wall-bearing steel knee-brace columns along South & North interior shop walls (Z = F1_TOP..z_bot_c)
        mb.box(tx - 0.065, tx + 0.065, iy0 + 0.002, iy0 + 0.14, F1_TOP, z_bot_c - 0.07, "truss_white")
        mb.box(tx - 0.065, tx + 0.065, iy1 - 0.14, iy1 - 0.002, F1_TOP, z_bot_c - 0.07, "truss_white")

    # Longitudinal galvanized steel roof purlins spanning West gable wall -> Shop demising wall!
    for py_off in (-5.0, -2.5, +2.5, +5.0):
        py = Y_RIDGE + py_off
        pz = z_roof_at(py) - ROOF_THICK - 0.015
        mb.box(ix0 - 0.01, X_SHOP_WALL - hw + 0.01, py - 0.045, py + 0.045, pz - 0.07, pz + 0.03, "truss_white")

    return mb.finalize()


# ---------------------------------------------------------------------------
# FURNITURE, BASEBOARD, RESTROOM & LAB HELPERS (0 SAT, 0 FLOATING, 0 SMOOTH>65)
# ---------------------------------------------------------------------------
def add_baseboard_x(mb, x0, x1, y_wall, side_dir, z_base=F1_TOP, h=0.105, thick=0.016,
                    mat_key="baseboard_oak", breaks=()):
    """Baseboard along E-W wall inset 22mm from ends & cleanly broken around doorways/openings!"""
    a, b = x0 + 0.022, x1 - 0.022
    if b <= a + 0.03:
        return
    segs = [(a, b)]
    for bx0, bx1 in breaks:
        nxt = []
        for s0, s1 in segs:
            if bx1 <= s0 or bx0 >= s1:
                nxt.append((s0, s1))
            else:
                if bx0 - 0.025 > s0 + 0.03:
                    nxt.append((s0, bx0 - 0.025))
                if bx1 + 0.025 < s1 - 0.03:
                    nxt.append((bx1 + 0.025, s1))
        segs = nxt
    y0, y1 = (y_wall + 0.002, y_wall + 0.002 + thick) if side_dir > 0 else (y_wall - 0.002 - thick, y_wall - 0.002)
    for s0, s1 in segs:
        mb.box(s0, s1, y0, y1, z_base, z_base + h, mat_key)


def add_baseboard_y(mb, y0, y1, x_wall, side_dir, z_base=F1_TOP, h=0.105, thick=0.016,
                    mat_key="baseboard_oak", breaks=()):
    """Baseboard along N-S wall inset 22mm from ends & cleanly broken around doorways/openings!"""
    a, b = y0 + 0.022, y1 - 0.022
    if b <= a + 0.03:
        return
    segs = [(a, b)]
    for by0, by1 in breaks:
        nxt = []
        for s0, s1 in segs:
            if by1 <= s0 or by0 >= s1:
                nxt.append((s0, s1))
            else:
                if by0 - 0.025 > s0 + 0.03:
                    nxt.append((s0, by0 - 0.025))
                if by1 + 0.025 < s1 - 0.03:
                    nxt.append((by1 + 0.025, s1))
        segs = nxt
    x0, x1 = (x_wall + 0.002, x_wall + 0.002 + thick) if side_dir > 0 else (x_wall - 0.002 - thick, x_wall - 0.002)
    for s0, s1 in segs:
        mb.box(x0, x1, s0, s1, z_base, z_base + h, mat_key)


def add_office_chair(mb, cx, cy, z0=F1_TOP, yaw_deg=0.0, seat_mat="leather_charcoal"):
    """Ergonomic 5-star caster office/conference chair w/ T-bar armrests & chrome cylinder stopping cleanly at bracket!"""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def _p(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)

    # 5-star caster hub + non-overlapping spokes + twin-wheel casters grounded at z0 (0 SAT!)
    mb.cyl(cx, cy, z0 + 0.055, z0 + 0.105, 0.036, "black_steel", 12)
    for i in range(5):
        a2 = ang + i * (2.0 * math.pi / 5.0)
        sx, sy = cx + 0.032 * math.cos(a2), cy + 0.032 * math.sin(a2)
        ex, ey = cx + 0.27 * math.cos(a2), cy + 0.27 * math.sin(a2)
        mb.cyl_ab((sx, sy, z0 + 0.082), (ex, ey, z0 + 0.055), 0.015, "black_steel", 8)
        mb.cyl(ex, ey, z0, z0 + 0.055, 0.024, "black_steel", 10)
    # Central pneumatic chrome gas cylinder stopping cleanly at under-seat bracket bottom (z0+0.425 -> 0 SAT!)
    mb.cyl(cx, cy, z0 + 0.105, z0 + 0.425, 0.026, "chrome", 12)
    # Under-seat mechanism bracket
    mb.box(cx - 0.08, cx + 0.08, cy - 0.08, cy + 0.08, z0 + 0.425, z0 + 0.455, "black_steel")

    # Oriented softly-beveled seat & backrest cushions (built in local frame then rotated!)
    def _rot_box(lx0, lx1, ly0, ly1, lz0, lz1, mk):
        pts = [
            _p(lx0, ly0, lz0), _p(lx1, ly0, lz0), _p(lx1, ly1, lz0), _p(lx0, ly1, lz0),
            _p(lx0, ly0, lz1), _p(lx1, ly0, lz1), _p(lx1, ly1, lz1), _p(lx0, ly1, lz1),
        ]
        vs = [mb.bm.verts.new(p) for p in pts]
        mi = mb._mi(mk)
        for idxs in [(0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)]:
            f = mb.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi; f.normal_update(); mb._apply_world_box_uv(f)

    mb.bevel_pillow_rot(cx, cy, z0, -0.23, 0.23, -0.22, 0.22, 0.455, 0.525, ang, seat_mat, bevel=0.022, segs=3)
    # Spine bar cleanly behind backrest (-0.285 -> 0 SAT w/ backrest back face!) + contoured convex-beveled backrest
    mb.cyl_ab(_p(0.0, -0.14, 0.450), _p(0.0, -0.285, 0.560), 0.018, "black_steel", 10)
    mb.cyl_ab(_p(0.0, -0.285, 0.560), _p(0.0, -0.285, 0.860), 0.018, "black_steel", 10)
    mb.cyl_ab(_p(0.0, -0.285, 0.780), _p(0.0, -0.240, 0.780), 0.018, "black_steel", 10)
    mb.bevel_pillow_rot(cx, cy, z0, -0.22, 0.22, -0.265, -0.195, 0.580, 0.990, ang, seat_mat, bevel=0.022, segs=3)
    # Twin T-bar armrests (anchored at z0+0.440 cleanly below seat bottom z0+0.455 -> 0 SAT!)
    for sx in (-0.23, 0.23):
        mb.cyl_ab(_p(sx * 0.65, 0.0, 0.440), _p(sx, 0.0, 0.440), 0.014, "black_steel", 8)
        mb.cyl_ab(_p(sx, 0.0, 0.440), _p(sx, 0.0, 0.665), 0.014, "black_steel", 8)
        _rot_box(sx - 0.028, sx + 0.028, -0.14, 0.14, 0.665, 0.692, "black_steel")


def add_seminar_chair(mb, cx, cy, z0=F1_TOP, facing="+Y", seat_mat="fabric_slate"):
    """Stackable 4-leg commercial extension-classroom seminar chair (zero overlap, crisp posture!)."""
    ang_map = {"+Y": 0.0, "-Y": math.pi, "+X": -math.pi * 0.5, "-X": math.pi * 0.5}
    ang = ang_map.get(facing, 0.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def _p(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)

    def _rbox(lx0, lx1, ly0, ly1, lz0, lz1, mk):
        vs = [mb.bm.verts.new(p) for p in [
            _p(lx0, ly0, lz0), _p(lx1, ly0, lz0), _p(lx1, ly1, lz0), _p(lx0, ly1, lz0),
            _p(lx0, ly0, lz1), _p(lx1, ly0, lz1), _p(lx1, ly1, lz1), _p(lx0, ly1, lz1),
        ]]
        mi = mb._mi(mk)
        for idxs in [(0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)]:
            f = mb.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi; f.normal_update(); mb._apply_world_box_uv(f)

    for sx in (-0.20, 0.20):
        for sy in (-0.20, 0.20):
            mb.cyl_ab(_p(sx, sy, 0.0), _p(sx * 0.94, sy * 0.94, 0.445), 0.013, "black_steel", 8)
        mb.cyl_ab(_p(sx * 0.94, -0.215, 0.480), _p(sx * 0.94, -0.22, 0.800), 0.012, "black_steel", 8)
    mb.bevel_pillow_rot(cx, cy, z0, -0.22, 0.22, -0.21, 0.21, 0.445, 0.502, ang, seat_mat, bevel=0.018, segs=3)
    mb.bevel_pillow_rot(cx, cy, z0, -0.21, 0.21, -0.245, -0.185, 0.61, 0.87, ang, seat_mat, bevel=0.018, segs=3)


def add_office_desk(mb, cx, cy, z0=F1_TOP, w=1.60, d=0.78, facing="-Y", monitor_mat="diag_screen"):
    """Walnut faculty/staff desk w/ drawer pedestal, chrome pulls, flat-panel monitor, keyboard & brass task lamp!"""
    ang_map = {"+Y": 0.0, "-Y": math.pi, "+X": -math.pi * 0.5, "-X": math.pi * 0.5}
    ang = ang_map.get(facing, 0.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def _p(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)

    def _rbox(lx0, lx1, ly0, ly1, lz0, lz1, mk):
        vs = [mb.bm.verts.new(p) for p in [
            _p(lx0, ly0, lz0), _p(lx1, ly0, lz0), _p(lx1, ly1, lz0), _p(lx0, ly1, lz0),
            _p(lx0, ly0, lz1), _p(lx1, ly0, lz1), _p(lx1, ly1, lz1), _p(lx0, ly1, lz1),
        ]]
        mi = mb._mi(mk)
        for idxs in [(0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)]:
            f = mb.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi; f.normal_update(); mb._apply_world_box_uv(f)

    hw, hd = 0.5 * w, 0.5 * d
    # Top slab, modesty panel (strictly between left leg & right pedestal!), left steel legs & right 3-drawer walnut pedestal
    _rbox(-hw, hw, -hd, hd, 0.72, 0.76, "walnut")
    _rbox(-hw + 0.105, hw - 0.465, hd - 0.06, hd - 0.03, 0.24, 0.72, "walnut")
    _rbox(-hw + 0.04, -hw + 0.10, -hd + 0.05, hd - 0.05, 0.0, 0.72, "black_steel")
    _rbox(hw - 0.46, hw - 0.03, -hd + 0.04, hd - 0.05, 0.0, 0.72, "walnut")
    # 3 recessed drawer fronts w/ chrome pulls
    for di in range(3):
        dz0 = 0.06 + di * 0.21
        _rbox(hw - 0.44, hw - 0.05, -hd + 0.025, -hd + 0.04, dz0, dz0 + 0.185, "walnut")
        _rbox(hw - 0.30, hw - 0.18, -hd + 0.012, -hd + 0.025, dz0 + 0.085, dz0 + 0.102, "chrome")
    # Widescreen monitor on stand + keyboard + mouse (pc_monitor material -> 0 mirrored graphic UVs!)
    _rbox(-0.12, 0.12, 0.08, 0.24, 0.76, 0.78, "black_steel")
    _rbox(-0.03, 0.03, 0.15, 0.20, 0.78, 0.96, "black_steel")
    _rbox(-0.30, 0.30, 0.10, 0.15, 0.92, 1.26, "black_steel")
    _rbox(-0.28, 0.28, 0.088, 0.10, 0.94, 1.24, "pc_monitor")
    _rbox(-0.22, 0.16, -0.18, -0.04, 0.76, 0.778, "black_steel")
    _rbox(0.22, 0.29, -0.15, -0.06, 0.76, 0.785, "black_steel")
    # Brushed brass banker's task lamp on left desk corner
    bp = _p(-hw + 0.18, 0.16, 0.76)
    mb.cyl(bp[0], bp[1], bp[2], bp[2] + 0.025, 0.075, "brushed_brass", 12)
    mb.cyl(bp[0], bp[1], bp[2] + 0.025, bp[2] + 0.36, 0.012, "brushed_brass", 8)
    mb.cyl(bp[0], bp[1], bp[2] + 0.34, bp[2] + 0.44, 0.11, "fabric_forest", 14, radius_top=0.06)


def add_bookcase(mb, x0, x1, y0, y1, z0=F1_TOP, h=1.88, open_dir="+Y"):
    """Walnut research bookcase packed with diverse varied-height Purdue turfgrass science journals & horizontal stacks!"""
    mb.box(x0, x1, y0, y1, z0, z0 + 0.06, "walnut")
    mb.box(x0, x1, y0, y1, z0 + h - 0.04, z0 + h, "walnut")
    book_cols = ["book_navy", "book_burgundy", "book_green", "book_gold", "book_charcoal", "book_cream", "fabric_slate"]
    rng_b = np.random.default_rng(int(abs(x0 * 100 + y0 * 10)) % 9999 + 17)
    if open_dir in ("+Y", "-Y"):
        mb.box(x0, x0 + 0.035, y0, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x1 - 0.035, x1, y0, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        by_bk = (y0, y0 + 0.025) if open_dir == "+Y" else (y1 - 0.025, y1)
        mb.box(x0 + 0.035, x1 - 0.035, by_bk[0], by_bk[1], z0 + 0.06, z0 + h - 0.04, "walnut")
        for si in range(4):
            sz = z0 + 0.40 + si * 0.36
            mb.box(x0 + 0.036, x1 - 0.036, y0 + 0.028, y1 - 0.028, sz, sz + 0.026, "walnut")
            bx = x0 + 0.06
            while bx + 0.07 < x1 - 0.06:
                if rng_b.random() < 0.12:
                    bx += float(rng_b.uniform(0.06, 0.14))  # natural organic shelf gap!
                    continue
                bw = float(rng_b.uniform(0.024, 0.056))
                bh = float(rng_b.uniform(0.18, 0.29))
                bd = float(rng_b.uniform(0.16, 0.23))
                by0_b = y0 + 0.04 if open_dir == "+Y" else y1 - 0.04 - bd
                by1_b = by0_b + bd
                mk = book_cols[int(rng_b.integers(0, len(book_cols)))]
                mb.box(bx, min(x1 - 0.05, bx + bw), by0_b, by1_b, sz + 0.026, sz + 0.026 + bh, mk)
                bx += bw + 0.005
    else:
        mb.box(x0, x1, y0, y0 + 0.035, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x0, x1, y1 - 0.035, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        bx_bk = (x0, x0 + 0.025) if open_dir == "+X" else (x1 - 0.025, x1)
        mb.box(bx_bk[0], bx_bk[1], y0 + 0.035, y1 - 0.035, z0 + 0.06, z0 + h - 0.04, "walnut")
        for si in range(4):
            sz = z0 + 0.40 + si * 0.36
            mb.box(x0 + 0.028, x1 - 0.028, y0 + 0.036, y1 - 0.036, sz, sz + 0.026, "walnut")
            by = y0 + 0.06
            while by + 0.07 < y1 - 0.06:
                if rng_b.random() < 0.14 and by + 0.28 < y1 - 0.06:
                    # Occasional horizontal stack of 3 reference folios!
                    for hi in range(3):
                        mk = book_cols[int(rng_b.integers(0, len(book_cols)))]
                        mb.box(x0 + 0.05, x1 - 0.05, by, by + 0.22,
                               sz + 0.026 + hi * 0.038, sz + 0.026 + (hi + 1) * 0.036, mk)
                    by += 0.26
                    continue
                bw = float(rng_b.uniform(0.024, 0.054))
                bh = float(rng_b.uniform(0.18, 0.29))
                bd = float(rng_b.uniform(0.16, 0.23))
                bx0_b = x0 + 0.04 if open_dir == "+X" else x1 - 0.04 - bd
                bx1_b = bx0_b + bd
                mk = book_cols[int(rng_b.integers(0, len(book_cols)))]
                mb.box(bx0_b, bx1_b, by, min(y1 - 0.05, by + bw), sz + 0.026, sz + 0.026 + bh, mk)
                by += bw + 0.005


def add_wall_art(mb, cx, cy, z_mid, w, h, face_dir, art_mat="turf_art"):
    """Walnut-framed archival botanical/research wall art print (0 SAT, right-reading UV!)."""
    if face_dir in ("-Y", "+Y"):
        y0, y1 = (cy - 0.032, cy - 0.002) if face_dir == "-Y" else (cy + 0.002, cy + 0.032)
        p0, p1 = (y0 - 0.010, y0) if face_dir == "-Y" else (y1, y1 + 0.010)
        mb.box(cx - 0.5 * w - 0.04, cx + 0.5 * w + 0.04, y0, y1, z_mid - 0.5 * h - 0.04, z_mid + 0.5 * h + 0.04, "walnut")
        mb.box_uv01(cx - 0.5 * w, cx + 0.5 * w, p0, p1, z_mid - 0.5 * h, z_mid + 0.5 * h, face_dir, art_mat, "walnut")
    else:
        x0, x1 = (cx - 0.032, cx - 0.002) if face_dir == "-X" else (cx + 0.002, cx + 0.032)
        p0, p1 = (x0 - 0.010, x0) if face_dir == "-X" else (x1, x1 + 0.010)
        mb.box(x0, x1, cy - 0.5 * w - 0.04, cy + 0.5 * w + 0.04, z_mid - 0.5 * h - 0.04, z_mid + 0.5 * h + 0.04, "walnut")
        mb.box_uv01(p0, p1, cy - 0.5 * w, cy + 0.5 * w, z_mid - 0.5 * h, z_mid + 0.5 * h, face_dir, art_mat, "walnut")


def add_switch_plate(mb, cx, cy, face_dir, z_mid=1.22):
    """Crisp ivory commercial light-switch plate with rocker toggle next to interior doorway."""
    if face_dir in ("-Y", "+Y"):
        y0, y1 = (cy - 0.010, cy - 0.002) if face_dir == "-Y" else (cy + 0.002, cy + 0.010)
        r0, r1 = (y0 - 0.008, y0) if face_dir == "-Y" else (y1, y1 + 0.008)
        mb.box(cx - 0.038, cx + 0.038, y0, y1, z_mid - 0.058, z_mid + 0.058, "baseboard_white")
        mb.box(cx - 0.014, cx + 0.014, r0, r1, z_mid - 0.026, z_mid + 0.026, "baseboard_white")
    else:
        x0, x1 = (cx - 0.010, cx - 0.002) if face_dir == "-X" else (cx + 0.002, cx + 0.010)
        r0, r1 = (x0 - 0.008, x0) if face_dir == "-X" else (x1, x1 + 0.008)
        mb.box(x0, x1, cy - 0.038, cy + 0.038, z_mid - 0.058, z_mid + 0.058, "baseboard_white")
        mb.box(r0, r1, cy - 0.014, cy + 0.014, z_mid - 0.026, z_mid + 0.026, "baseboard_white")


def add_ada_restroom_fixtures(mb, rx0, rx1, ry0, ry1, z0=F1_TOP, mirror_x_side="W"):
    """Complete museum-grade commercial ADA restroom: glossy subway wet-wall w/ continuous limestone bullnose cap,
    contoured porcelain sink + chrome P-trap & angle stops, mirror, separated beveled soap/paper-towel dispensers,
    open-top stainless waste receptacle, braced stall w/ headrail, sculpted 24-seg porcelain toilet + Sloan flushometer & ADA grab bars!"""
    # Glossy white subway-tile wainscoting on South, East & West walls + continuous limestone bullnose cap at Z=z0+1.32..1.37!
    mb.box(rx0 + 0.014, rx1 - 0.014, ry0 + 0.002, ry0 + 0.014, z0, z0 + 1.32, "subway_tile")
    mb.box(rx0 + 0.002, rx0 + 0.014, ry0 + 0.016, ry1 - 0.020, z0, z0 + 1.32, "subway_tile")
    mb.box(rx1 - 0.014, rx1 - 0.002, ry0 + 0.016, ry1 - 0.020, z0, z0 + 1.32, "subway_tile")
    # Continuous bullnose wainscot cap trim (22mm proud -> crisp architectural shadow line, 0 SAT!)
    mb.box(rx0 + 0.024, rx1 - 0.024, ry0 + 0.002, ry0 + 0.024, z0 + 1.32, z0 + 1.37, "limestone")
    mb.box(rx0 + 0.002, rx0 + 0.024, ry0 + 0.002, ry1 - 0.020, z0 + 1.32, z0 + 1.37, "limestone")
    mb.box(rx1 - 0.024, rx1 - 0.002, ry0 + 0.002, ry1 - 0.020, z0 + 1.32, z0 + 1.37, "limestone")

    # Accessible Vanity Sink Assembly mounted on West or East wall (Y = ry1 - 1.65 .. ry1 - 0.65)
    vy0, vy1 = ry1 - 1.65, ry1 - 0.65
    vyc = 0.5 * (vy0 + vy1)
    if mirror_x_side == "W":
        vx0, vx1 = rx0 + 0.016, rx0 + 0.58
        wall_x, s_dir = rx0 + 0.016, +1.0
    else:
        vx0, vx1 = rx1 - 0.58, rx1 - 0.016
        wall_x, s_dir = rx1 - 0.016, -1.0
    # Carved hollow limestone vanity counter (4 rim pieces framing smooth contoured oval porcelain undermount sink!)
    bs_x0, bs_x1 = vx0 + 0.13, vx1 - 0.10
    bs_y0, bs_y1 = vyc - 0.23, vyc + 0.23
    mb.box(vx0, vx1, vy0, bs_y0, z0 + 0.78, z0 + 0.84, "limestone")
    mb.box(vx0, vx1, bs_y1, vy1, z0 + 0.78, z0 + 0.84, "limestone")
    mb.box(vx0, bs_x0, bs_y0, bs_y1, z0 + 0.78, z0 + 0.84, "limestone")
    mb.box(bs_x1, vx1, bs_y0, bs_y1, z0 + 0.78, z0 + 0.84, "limestone")
    # Smooth 24-segment oval contoured porcelain undermount sink bowl + chrome drain ring + rim lip!
    sx_c = 0.5 * (bs_x0 + bs_x1)
    rx_b = 0.5 * (bs_x1 - bs_x0)
    ry_b = 0.5 * (bs_y1 - bs_y0)
    mb.lathe_z(sx_c, vyc, [(0.55, z0 + 0.64), (0.85, z0 + 0.67), (0.98, z0 + 0.73), (1.02, z0 + 0.78)],
               "porcelain", segs=24, scale_xy=(rx_b, ry_b), smooth=True)
    # Recessed porcelain inner basin floor + chrome drain strainer (10mm above outer bottom -> 0 SAT!)
    mb.cyl(sx_c, vyc, z0 + 0.650, z0 + 0.664, 0.034, "chrome", 16)
    # Wall-anchored stainless support brackets under ADA knee-clearance vanity (strictly outside sink basin!)
    for by in (vy0 + 0.06, vy1 - 0.06):
        mb.box(vx0, vx1 - 0.04, by - 0.02, by + 0.02, z0 + 0.73, z0 + 0.78, "stainless")
    # Chrome P-trap drain tailpiece + wall waste arm starting cleanly from escutcheon front!
    mb.cyl(sx_c, vyc, z0 + 0.44, z0 + 0.64, 0.022, "chrome", 14)
    mb.cyl_ab((sx_c, vyc, z0 + 0.49), (wall_x + s_dir * 0.016, vyc, z0 + 0.49), 0.020, "chrome", 12)
    mb.cyl_ab((wall_x, vyc, z0 + 0.49), (wall_x + s_dir * 0.018, vyc, z0 + 0.49), 0.040, "chrome", 14)
    for dy_s in (-0.11, 0.11):
        mb.cyl_ab((wall_x, vyc + dy_s, z0 + 0.52), (wall_x + s_dir * 0.10, vyc + dy_s, z0 + 0.52), 0.012, "chrome", 10)
        mb.cyl_ab((wall_x + s_dir * 0.10, vyc + dy_s, z0 + 0.52), (wall_x + s_dir * 0.10, vyc + dy_s, z0 + 0.80), 0.008, "stainless", 8)
    # Arched Chrome Gooseneck Faucet + Escutcheon Plate + Dual Hot/Cold Handles!
    fx = wall_x + s_dir * 0.065
    mb.box(fx - 0.028, fx + 0.028, vyc - 0.09, vyc + 0.09, z0 + 0.84, z0 + 0.855, "chrome")
    mb.cyl(fx, vyc, z0 + 0.855, z0 + 1.01, 0.013, "chrome", 14)
    mb.cyl_ab((fx, vyc, z0 + 1.01), (fx + s_dir * 0.08, vyc, z0 + 1.05), 0.011, "chrome", 12)
    mb.cyl_ab((fx + s_dir * 0.08, vyc, z0 + 1.05), (fx + s_dir * 0.14, vyc, z0 + 0.98), 0.011, "chrome", 12)
    for dy_h in (-0.065, 0.065):
        mb.cyl(fx, vyc + dy_h, z0 + 0.855, z0 + 0.895, 0.011, "chrome", 10)
        mb.cyl_ab((fx, vyc + dy_h, z0 + 0.885), (fx + s_dir * 0.048, vyc + dy_h, z0 + 0.885), 0.007, "chrome", 8)
    # Framed Vanity Mirror above sink (Z = 1.04..1.98)
    mx0, mx1 = (wall_x, wall_x + 0.024) if s_dir > 0 else (wall_x - 0.024, wall_x)
    mb.box(mx0, mx1, vy0 + 0.06, vy1 - 0.06, z0 + 1.04, z0 + 1.98, "stainless")
    mm0, mm1 = (mx1, mx1 + 0.008) if s_dir > 0 else (mx0 - 0.008, mx0)
    mb.box(mm0, mm1, vy0 + 0.10, vy1 - 0.10, z0 + 1.08, z0 + 1.94, "mirror")

    # SEPARATED & DETAILED Commercial Dispensers (18cm clean wall gap -> ZERO corner collision!)
    # 1) Beveled Stainless Soap Dispenser w/ translucent sight gauge & bottom black nozzle (Y = vy0-0.32..vy0-0.16)
    sx0, sx1 = (wall_x, wall_x + 0.09) if s_dir > 0 else (wall_x - 0.09, wall_x)
    mb.bevel_pillow(sx0, sx1, vy0 - 0.32, vy0 - 0.16, z0 + 1.04, z0 + 1.26, "stainless", bevel=0.015, segs=3)
    nz0, nz1 = (wall_x + 0.03, wall_x + 0.07) if s_dir > 0 else (wall_x - 0.07, wall_x - 0.03)
    mb.box(nz0, nz1, vy0 - 0.255, vy0 - 0.225, z0 + 0.99, z0 + 1.04, "black_steel")
    # 2) Beveled Stainless Paper-Towel Dispenser w/ dark bottom slot & peeking white paper towel (Y = vy0-0.86..vy0-0.52)
    px0, px1 = (wall_x, wall_x + 0.115) if s_dir > 0 else (wall_x - 0.115, wall_x)
    mb.bevel_pillow(px0, px1, vy0 - 0.86, vy0 - 0.52, z0 + 1.16, z0 + 1.56, "stainless", bevel=0.016, segs=3)
    sl0, sl1 = (wall_x + 0.035, wall_x + 0.085) if s_dir > 0 else (wall_x - 0.085, wall_x - 0.035)
    mb.box(sl0, sl1, vy0 - 0.80, vy0 - 0.58, z0 + 1.148, z0 + 1.16, "black_steel")
    mb.box(sl0 + 0.015, sl1 - 0.015, vy0 - 0.78, vy0 - 0.60, z0 + 1.07, z0 + 1.148, "baseboard_white")

    # Grounded HOLLOW open-top stainless commercial waste receptacle directly below paper-towel dispenser!
    bx0, bx1 = (wall_x + 0.02, wall_x + 0.34) if s_dir > 0 else (wall_x - 0.34, wall_x - 0.02)
    by0_w, by1_w, wt_b = vy0 - 0.86, vy0 - 0.52, 0.022
    mb.box(bx0, bx1, by0_w, by1_w, z0, z0 + 0.03, "black_steel")
    mb.box(bx0, bx0 + wt_b, by0_w, by1_w, z0 + 0.03, z0 + 0.56, "stainless")
    mb.box(bx1 - wt_b, bx1, by0_w, by1_w, z0 + 0.03, z0 + 0.56, "stainless")
    mb.box(bx0 + wt_b, bx1 - wt_b, by0_w, by0_w + wt_b, z0 + 0.03, z0 + 0.56, "stainless")
    mb.box(bx0 + wt_b, bx1 - wt_b, by1_w - wt_b, by1_w, z0 + 0.03, z0 + 0.56, "stainless")

    # Private ADA Toilet Compartment at South end (Y = ry0 + 0.02 .. ry0 + 1.95)
    py_stall = ry0 + 1.92
    mb.box(rx0 + 0.015, rx1 - 0.015, py_stall - 0.028, py_stall + 0.028, z0 + 2.02, z0 + 2.08, "silver_alum")
    mb.box(rx0 + 0.015, rx0 + 0.28, py_stall - 0.022, py_stall + 0.022, z0, z0 + 2.02, "stall_slate")
    mb.box(rx1 - 0.28, rx1 - 0.015, py_stall - 0.022, py_stall + 0.022, z0, z0 + 2.02, "stall_slate")
    mb.box(rx0 + 0.29, rx0 + 1.24, py_stall - 0.016, py_stall + 0.016, z0 + 0.28, z0 + 1.88, "stall_slate")
    mb.box(rx0 + 1.15, rx0 + 1.22, py_stall - 0.036, py_stall + 0.036, z0 + 1.00, z0 + 1.08, "chrome")

    # SCULPTED 24-SEGMENT COMMERCIAL ELONGATED PORCELAIN TOILET + SMOOTH TORUS SEAT + SLOAN FLUSHOMETER!
    tcx = 0.5 * (rx0 + rx1) - 0.22 * s_dir
    # Smooth tapered oval porcelain pedestal & sculpted elongated bowl (zero blocky cubes!)
    mb.lathe_z(tcx, ry0 + 0.42, [
        (0.145, z0), (0.135, z0 + 0.06), (0.105, z0 + 0.16),
        (0.125, z0 + 0.25), (0.175, z0 + 0.34), (0.190, z0 + 0.415), (0.175, z0 + 0.430)
    ], "porcelain", segs=24, scale_xy=(0.95, 1.32), smooth=True)
    # Raised rounded rear china spud deck joining bowl cleanly toward South wall (15mm below bowl rim -> 0 SAT!)
    mb.bevel_pillow(tcx - 0.13, tcx + 0.13, ry0 + 0.08, ry0 + 0.28, z0 + 0.34, z0 + 0.415, "porcelain", bevel=0.025, segs=3)
    # Smooth 24-segment elongated oval torus toilet seat ring!
    mb.torus((tcx, ry0 + 0.435, z0 + 0.445), (0, 0, 1), 0.155, 0.022, "baseboard_white", n_maj=24, n_min=10, scale_uv=(0.95, 1.28))
    # Chrome Sloan Royal flushometer valve + wall escutcheon + vacuum breaker + side handle (0 SAT at wall!)
    mb.cyl(tcx, ry0 + 0.15, z0 + 0.415, z0 + 0.805, 0.018, "chrome", 14)
    mb.cyl(tcx, ry0 + 0.15, z0 + 0.72, z0 + 0.815, 0.032, "chrome", 14)
    mb.cyl_ab((tcx, ry0 + 0.030, z0 + 0.76), (tcx, ry0 + 0.16, z0 + 0.76), 0.020, "chrome", 12)
    mb.cyl_ab((tcx, ry0 + 0.015, z0 + 0.76), (tcx, ry0 + 0.032, z0 + 0.76), 0.038, "chrome", 14)
    mb.cyl_ab((tcx + 0.028, ry0 + 0.15, z0 + 0.76), (tcx + 0.13, ry0 + 0.15, z0 + 0.76), 0.010, "chrome", 10)
    # 38 mm Stand-Off Stainless ADA Rear & Side Grab Bars w/ wall flanges (standoffs start from flange front -> 0 SAT!)
    for gx in (tcx - 0.46, tcx + 0.46):
        mb.cyl_ab((gx, ry0 + 0.014, z0 + 0.88), (gx, ry0 + 0.030, z0 + 0.88), 0.036, "stainless", 12)
        mb.cyl_ab((gx, ry0 + 0.028, z0 + 0.88), (gx, ry0 + 0.08, z0 + 0.88), 0.016, "stainless", 10)
    mb.cyl_ab((tcx - 0.46, ry0 + 0.08, z0 + 0.88), (tcx + 0.46, ry0 + 0.08, z0 + 0.88), 0.019, "stainless", 12)
    side_x = rx0 + 0.014 if s_dir > 0 else rx1 - 0.014
    for gy in (ry0 + 0.30, ry0 + 1.32):
        mb.cyl_ab((side_x, gy, z0 + 0.88), (side_x + s_dir * 0.018, gy, z0 + 0.88), 0.036, "stainless", 12)
        mb.cyl_ab((side_x + s_dir * 0.016, gy, z0 + 0.88), (side_x + s_dir * 0.068, gy, z0 + 0.88), 0.016, "stainless", 10)
    mb.cyl_ab((side_x + s_dir * 0.068, ry0 + 0.30, z0 + 0.88), (side_x + s_dir * 0.068, ry0 + 1.32, z0 + 0.88), 0.019, "stainless", 12)
    # Beveled Dual-Roll Stainless TP Dispenser
    tp0, tp1 = (side_x, side_x + 0.11) if s_dir > 0 else (side_x - 0.11, side_x)
    mb.bevel_pillow(tp0, tp1, ry0 + 0.56, ry0 + 0.86, z0 + 0.56, z0 + 0.74, "stainless", bevel=0.014, segs=3)


# ---------------------------------------------------------------------------
# 3. LOBBY, OFFICES, CONFERENCE ROOM, 70-SEAT CLASSROOM & ADA RESTROOMS
# ---------------------------------------------------------------------------
def build_lobby_offices_classroom_restrooms(coll, root):
    mb = MeshBuilder("DANL_Finished_Interior", coll, root)
    ix0, ix1 = BX0 + WALL_T, BX1 - WALL_T
    iy0, iy1 = BY0 + WALL_T, BY1 - WALL_T
    hw = 0.5 * WALL_INT  # 0.070 m

    # 3a. INTERIOR DRYWALL PARTITIONS (ALL Z = F1_TOP .. ACT_Z = 3.150, CLEAN FRAMED OPENINGS!)
    # South Corridor Wall (Y = Y_CORR_S = 1617.650, split cleanly around open Lobby X_CORR_W..X_LOBBY_E!)
    # West segment [X_SHOP_WALL+hw .. X_CORR_W-hw]: Men's door (-1396.65..-1395.65), Women's door (-1394.00..-1393.00), Office #1 door (-1391.10..-1390.10)
    mb.wall_x_openings(X_SHOP_WALL + hw + 0.002, X_CORR_W - hw - 0.002, Y_CORR_S - hw, Y_CORR_S + hw,
                       F1_TOP, ACT_Z, [(-1396.65, -1395.65, F1_TOP, 2.22), (-1394.00, -1393.00, F1_TOP, 2.22),
                                       (-1391.10, -1390.10, F1_TOP, 2.22)], "drywall_ivory")
    # Restroom doors kept nearly closed (10 deg inward -> private from corridor vista!)
    add_interior_door_x(mb, -1396.65, -1395.65, Y_CORR_S - hw, Y_CORR_S + hw, F1_TOP, 2.22, open_deg=8.0, swing_dir=-1)
    add_interior_door_x(mb, -1394.00, -1393.00, Y_CORR_S - hw, Y_CORR_S + hw, F1_TOP, 2.22, open_deg=8.0, swing_dir=-1)
    add_interior_door_x(mb, -1391.10, -1390.10, Y_CORR_S - hw, Y_CORR_S + hw, F1_TOP, 2.22, open_deg=24.0, swing_dir=-1)
    # Tactile Blue ADA Men's & Women's Restroom Plaques on North corridor face (+Y)
    mb.box_uv01(-1395.48, -1395.22, Y_CORR_S + hw + 0.002, Y_CORR_S + hw + 0.018, 1.44, 1.70, "+Y", "ada_men", "dark_bronze")
    mb.box_uv01(-1392.85, -1392.59, Y_CORR_S + hw + 0.002, Y_CORR_S + hw + 0.018, 1.44, 1.70, "+Y", "ada_women", "dark_bronze")

    # East segment of South Corridor Wall [X_LOBBY_E+hw .. X_CLASS_WALL-hw]: Office #3 door (-1381.00..-1380.00)
    mb.wall_x_openings(X_LOBBY_E + hw + 0.002, X_CLASS_WALL - hw - 0.002, Y_CORR_S - hw, Y_CORR_S + hw,
                       F1_TOP, ACT_Z, [(-1381.00, -1380.00, F1_TOP, 2.22)], "drywall_ivory")
    add_interior_door_x(mb, -1381.00, -1380.00, Y_CORR_S - hw, Y_CORR_S + hw, F1_TOP, 2.22, open_deg=28.0, swing_dir=-1)

    # North Corridor Wall (Y = Y_CORR_N = 1619.450, continuous from Shop wall to Classroom wall!)
    # Doors: Diagnostic Lab (-1393.60..-1392.40), Office #2 (-1386.80..-1385.80), Conference Room Double Door (-1381.40..-1379.60)
    # Lobby section X_CORR_W..X_LOBBY_E has deep Purdue turf forest green drywall_accent facing South (-Y)!
    mb.wall_x_openings(X_SHOP_WALL + hw + 0.002, X_CORR_W - hw - 0.002, Y_CORR_N - hw, Y_CORR_N + hw,
                       F1_TOP, ACT_Z, [(-1393.60, -1392.40, F1_TOP, 2.25)], "drywall_ivory")
    mb.wall_x_openings(X_CORR_W - hw, X_LOBBY_E + hw, Y_CORR_N - hw, Y_CORR_N + hw,
                       F1_TOP, ACT_Z, [(-1386.80, -1385.80, F1_TOP, 2.22)], "drywall_accent", "drywall_ivory", ext_side="-Y")
    mb.wall_x_openings(X_LOBBY_E + hw + 0.002, X_CLASS_WALL - hw - 0.002, Y_CORR_N - hw, Y_CORR_N + hw,
                       F1_TOP, ACT_Z, [(-1381.40, -1379.60, F1_TOP, 2.25)], "drywall_ivory")
    add_interior_door_x(mb, -1393.60, -1392.40, Y_CORR_N - hw, Y_CORR_N + hw, F1_TOP, 2.25, open_deg=26.0, swing_dir=+1)
    add_interior_door_x(mb, -1386.80, -1385.80, Y_CORR_N - hw, Y_CORR_N + hw, F1_TOP, 2.22, open_deg=24.0, swing_dir=+1)
    add_interior_door_x(mb, -1381.40, -1379.60, Y_CORR_N - hw, Y_CORR_N + hw, F1_TOP, 2.25, open_deg=24.0, swing_dir=+1, double=True)

    # N-S Interior Room Partitions (strictly between exterior walls and corridor walls -> 0 SAT!)
    # Restroom divider (Men's / Women's at X = -1394.815)
    mb.box(-1394.885, -1394.745, iy0 + 0.002, Y_CORR_S - hw - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Women's Restroom / Office #1 divider (X = -1392.130)
    mb.box(-1392.200, -1392.060, iy0 + 0.002, Y_CORR_S - hw - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Office #1 / Lobby divider (X = X_CORR_W = -1389.000, South of corridor)
    mb.box(X_CORR_W - hw, X_CORR_W + hw, iy0 + 0.002, Y_CORR_S - hw - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Diagnostic Lab / Office #2 divider (X = X_CORR_W = -1389.000, North of corridor)
    mb.box(X_CORR_W - hw, X_CORR_W + hw, Y_CORR_N + hw + 0.002, iy1 - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Lobby / Office #3 divider (X = X_LOBBY_E = -1383.500, South of corridor)
    mb.box(X_LOBBY_E - hw, X_LOBBY_E + hw, iy0 + 0.002, Y_CORR_S - hw - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Office #2 / MRTF Conference Room divider (X = X_LOBBY_E = -1383.500, North of corridor)
    mb.box(X_LOBBY_E - hw, X_LOBBY_E + hw, Y_CORR_N + hw + 0.002, iy1 - 0.002, F1_TOP, ACT_Z, "drywall_ivory")
    # Main Classroom Demising Wall (X = X_CLASS_WALL = -1377.500, full N-S span w/ grand double corridor doors!)
    mb.wall_y_openings(X_CLASS_WALL - hw, X_CLASS_WALL + hw, iy0 + 0.002, iy1 - 0.002,
                       F1_TOP, ACT_Z, [(1617.75, 1619.35, F1_TOP, 2.28)], "drywall_ivory")
    # Tight Classroom West Double Doors (nearly closed 3 deg meeting seam w/ center walnut astragal -> ZERO wide gap!)
    add_interior_door_y(mb, 1617.75, 1619.35, X_CLASS_WALL - hw, X_CLASS_WALL + hw, F1_TOP, 2.28,
                        open_deg=3.0, swing_dir=+1, double=True)
    mb.box(X_CLASS_WALL - 0.026, X_CLASS_WALL + 0.026, 1618.525, 1618.575, F1_TOP + 0.020, 2.22, "walnut")

    # 3b. CRISP BASEBOARDS IN EVERY FINISHED ROOM (broken cleanly around every doorway & inset 22mm!)
    # Lobby & Corridor baseboards
    add_baseboard_x(mb, X_CORR_W + hw, X_LOBBY_E - hw, iy0, +1, breaks=[(-1386.30, -1385.10)])
    add_baseboard_y(mb, iy0, Y_CORR_S - hw, X_CORR_W + hw, +1)
    add_baseboard_y(mb, iy0, Y_CORR_S - hw, X_LOBBY_E - hw, -1)
    add_baseboard_x(mb, X_SHOP_WALL + hw, X_CLASS_WALL - hw, Y_CORR_N - hw, -1,
                    breaks=[(-1393.65, -1392.35), (-1386.85, -1385.75), (-1381.45, -1379.55)])
    add_baseboard_x(mb, X_SHOP_WALL + hw, X_CORR_W - hw, Y_CORR_S + hw, +1,
                    breaks=[(-1396.70, -1395.60), (-1394.05, -1392.95), (-1391.15, -1390.05)])
    add_baseboard_x(mb, X_LOBBY_E + hw, X_CLASS_WALL - hw, Y_CORR_S + hw, +1, breaks=[(-1381.05, -1379.95)])
    # Classroom baseboards (cove_slate matching commercial carpet tile!)
    add_baseboard_x(mb, X_CLASS_WALL + hw, ix1, iy0, +1, mat_key="cove_slate")
    add_baseboard_x(mb, X_CLASS_WALL + hw, ix1, iy1, -1, mat_key="cove_slate")
    add_baseboard_y(mb, iy0, iy1, X_CLASS_WALL + hw, +1, mat_key="cove_slate", breaks=[(1617.70, 1619.40)])
    add_baseboard_y(mb, iy0, iy1, ix1, -1, mat_key="cove_slate", breaks=[(1618.80, 1620.10)])
    # Conference Room baseboards
    add_baseboard_x(mb, X_LOBBY_E + hw, X_CLASS_WALL - hw, Y_CORR_N + hw, +1, mat_key="cove_slate", breaks=[(-1381.45, -1379.55)])
    add_baseboard_x(mb, X_LOBBY_E + hw, X_CLASS_WALL - hw, iy1, -1, mat_key="cove_slate")
    add_baseboard_y(mb, Y_CORR_N + hw, iy1, X_LOBBY_E + hw, +1, mat_key="cove_slate")
    add_baseboard_y(mb, Y_CORR_N + hw, iy1, X_CLASS_WALL - hw, -1, mat_key="cove_slate")
    # Office #1, #2, #3 oak baseboards
    add_baseboard_x(mb, -1392.06, X_CORR_W - hw, iy0, +1)
    add_baseboard_x(mb, -1392.06, X_CORR_W - hw, Y_CORR_S - hw, -1, breaks=[(-1391.15, -1390.05)])
    add_baseboard_x(mb, X_CORR_W + hw, X_LOBBY_E - hw, Y_CORR_N + hw, +1, breaks=[(-1386.85, -1385.75)])
    add_baseboard_x(mb, X_CORR_W + hw, X_LOBBY_E - hw, iy1, -1)
    add_baseboard_x(mb, X_LOBBY_E + hw, X_CLASS_WALL - hw, iy0, +1)
    add_baseboard_x(mb, X_LOBBY_E + hw, X_CLASS_WALL - hw, Y_CORR_S - hw, -1, breaks=[(-1381.05, -1379.95)])

    # 3c. CENTRAL RECEPTION LOBBY & TURFGRASS DISPLAY GALLERY (X = -1388.93..-1383.57, Y = 1612.07..1619.38)
    # Recessed walk-off entry mat directly inside South front door
    mb.box(-1386.40, -1385.00, iy0 + 0.08, iy0 + 1.15, F1_TOP, F1_TOP + 0.012, "entry_mat")
    # Walnut & Limestone Reception Desk (facing South toward visitors!)
    mb.box(-1388.25, -1385.95, 1615.65, 1616.45, F1_TOP, F1_TOP + 0.75, "walnut")
    mb.box(-1388.30, -1385.90, 1615.48, 1615.646, F1_TOP, F1_TOP + 1.06, "walnut")
    mb.box(-1388.32, -1385.88, 1615.46, 1615.86, F1_TOP + 1.06, F1_TOP + 1.11, "limestone")
    # Receptionist workstation + ergonomic 5-star chair behind desk
    mb.box(-1387.55, -1386.95, 1615.96, 1616.02, F1_TOP + 0.78, F1_TOP + 1.14, "black_steel")
    mb.box(-1387.52, -1386.98, 1616.02, 1616.032, F1_TOP + 0.80, F1_TOP + 1.12, "pc_monitor")
    mb.box(-1387.30, -1387.20, 1615.96, 1616.06, F1_TOP + 0.75, F1_TOP + 0.78, "black_steel")
    add_office_chair(mb, -1387.15, 1616.92, F1_TOP, yaw_deg=180.0, seat_mat="leather_charcoal")

    # Signature Museum Exhibit: ENRICHED USGA PUTTING GREEN ROOT-ZONE PROFILE VITRINE (East side of Lobby!)
    vx0, vx1, vy0, vy1 = -1384.85, -1383.85, 1614.60, 1616.10
    mb.box(vx0, vx1, vy0, vy1, F1_TOP, F1_TOP + 0.86, "walnut")
    mb.box(vx0 - 0.02, vx1 + 0.02, vy0 - 0.02, vy1 + 0.02, F1_TOP + 0.86, F1_TOP + 0.90, "limestone")
    # Textured 4-Strata USGA Putting Green Cross-Section Block w/ crisp strata labels & embedded corrugated drain pipe!
    mb.box_uv01(vx0 + 0.14, vx1 - 0.14, vy0 + 0.18, vy1 - 0.54, F1_TOP + 0.90, F1_TOP + 1.48, "-X", "usga_strata", "usga_strata")
    mb.box_uv01(vx0 + 0.14, vx1 - 0.14, vy0 + 0.17, vy0 + 0.18, F1_TOP + 0.90, F1_TOP + 1.48, "-Y", "usga_strata", "soil_dark")
    # Embedded perforated drainage tile pipe in gravel layer
    mb.cyl_ab((vx0 + 0.12, vy0 + 0.44, F1_TOP + 1.12), (vx1 - 0.12, vy0 + 0.44, F1_TOP + 1.12), 0.042, "black_steel", 16)
    # Lush sculpted bentgrass micro-tufts across the top putting-green canopy!
    for ti in range(6):
        for tj in range(4):
            mb.cyl(vx0 + 0.21 + ti * 0.115, vy0 + 0.26 + tj * 0.18, F1_TOP + 1.48, F1_TOP + 1.525, 0.045, "turf_green", 10, radius_top=0.022)
    # 3 Clear Glass Cylindrical Turfgrass Seed & Research Core Specimen Jars w/ Brushed Brass Lids!
    for ci, (cx_c, fill_m) in enumerate([(vx0 + 0.22, "soil_sand"), (vx0 + 0.50, "soil_dark"), (vx0 + 0.78, "turf_green")]):
        mb.cyl(cx_c, vy1 - 0.26, F1_TOP + 0.90, F1_TOP + 1.24, 0.062, "glass_clear", 20)
        mb.cyl(cx_c, vy1 - 0.26, F1_TOP + 0.91, F1_TOP + 1.14, 0.052, fill_m, 18)
        mb.cyl(cx_c, vy1 - 0.26, F1_TOP + 1.24, F1_TOP + 1.275, 0.066, "brushed_brass", 20)
    # Brushed-brass vitrine corner stanchions + clear glass hood + exhibit brass caption plaque!
    for cx_s in (vx0 + 0.02, vx1 - 0.02):
        for cy_s in (vy0 + 0.02, vy1 - 0.02):
            mb.box(cx_s - 0.015, cx_s + 0.015, cy_s - 0.015, cy_s + 0.015, F1_TOP + 0.90, F1_TOP + 1.66, "brushed_brass")
    mb.box(vx0 + 0.036, vx1 - 0.036, vy0 + 0.014, vy0 + 0.026, F1_TOP + 0.90, F1_TOP + 1.66, "glass_clear")
    mb.box(vx0 + 0.036, vx1 - 0.036, vy1 - 0.026, vy1 - 0.014, F1_TOP + 0.90, F1_TOP + 1.66, "glass_clear")
    mb.box(vx0 + 0.014, vx0 + 0.026, vy0 + 0.036, vy1 - 0.036, F1_TOP + 0.90, F1_TOP + 1.66, "glass_clear")
    mb.box(vx1 - 0.026, vx1 - 0.014, vy0 + 0.036, vy1 - 0.036, F1_TOP + 0.90, F1_TOP + 1.66, "glass_clear")
    mb.box(vx0, vx1, vy0, vy1, F1_TOP + 1.66, F1_TOP + 1.69, "brushed_brass")
    mb.box(vx0 - 0.032, vx0 - 0.002, vy0 + 0.45, vy1 - 0.45, F1_TOP + 0.68, F1_TOP + 0.80, "brushed_brass")

    # Waiting Lounge Group on West side of Lobby: Plush 4-Tapered-Leg Convex Club Armchairs + Coffee Table + Botanical Art!
    mb.box(-1388.78, -1386.80, 1612.75, 1614.85, F1_TOP, F1_TOP + 0.014, "rug_charcoal")
    for ly_c in (1613.25, 1614.32):
        # 4 sleek tapered walnut legs + recessed walnut plinth frame (ZERO solid wooden box!)
        for lx_leg in (-1388.58, -1387.98):
            for ly_leg in (ly_c - 0.30, ly_c + 0.30):
                mb.cyl(lx_leg, ly_leg, F1_TOP + 0.014, F1_TOP + 0.16, 0.017, "walnut", 14, radius_top=0.026)
        mb.box(-1388.62, -1387.94, ly_c - 0.33, ly_c + 0.33, F1_TOP + 0.16, F1_TOP + 0.22, "walnut")
        # Plush convex-beveled (profile=0.5, segments=4!) forest-green seat cushion, backrest & curved club arms!
        mb.bevel_pillow(-1388.62, -1387.90, ly_c - 0.34, ly_c + 0.34, F1_TOP + 0.22, F1_TOP + 0.46, "fabric_forest", 0.055, segs=4)
        mb.bevel_pillow(-1388.66, -1388.42, ly_c - 0.35, ly_c + 0.35, F1_TOP + 0.46, F1_TOP + 0.90, "fabric_forest", 0.055, segs=4)
        mb.bevel_pillow(-1388.40, -1387.94, ly_c - 0.37, ly_c - 0.23, F1_TOP + 0.46, F1_TOP + 0.64, "fabric_forest", 0.042, segs=4)
        mb.bevel_pillow(-1388.40, -1387.94, ly_c + 0.23, ly_c + 0.37, F1_TOP + 0.46, F1_TOP + 0.64, "fabric_forest", 0.042, segs=4)
    # Walnut coffee table + Purdue Turfgrass Field Guides + Ceramic Mug!
    mb.box(-1387.62, -1387.02, 1613.30, 1614.25, F1_TOP + 0.38, F1_TOP + 0.42, "walnut")
    for lx_t in (-1387.56, -1387.08):
        for ly_t in (1613.36, 1614.19):
            mb.cyl(lx_t, ly_t, F1_TOP + 0.014, F1_TOP + 0.38, 0.020, "brushed_brass", 12)
    mb.box(-1387.48, -1387.18, 1613.52, 1613.92, F1_TOP + 0.42, F1_TOP + 0.445, "book_green")
    mb.box(-1387.45, -1387.21, 1613.55, 1613.89, F1_TOP + 0.445, F1_TOP + 0.468, "book_gold")
    mb.cyl(-1387.28, 1614.08, F1_TOP + 0.42, F1_TOP + 0.515, 0.042, "porcelain", 16)
    # Framed Botanical Turfgrass Wall Art on bare West Lobby wall above the club armchairs (+X face)!
    add_wall_art(mb, X_CORR_W + hw, 1613.78, 1.72, 1.32, 0.88, "+X", "turf_art")
    # Wall switch plate beside front entry door
    add_switch_plate(mb, -1384.88, iy0, "+Y")

    # Framed 22-Acre Purdue Research Plot Map mounted on North forest-green accent wall facing South (-Y)!
    mb.box(-1385.52, -1384.08, Y_CORR_N - hw - 0.038, Y_CORR_N - hw - 0.002, 1.38, 2.34, "walnut")
    mb.box_uv01(-1385.46, -1384.14, Y_CORR_N - hw - 0.050, Y_CORR_N - hw - 0.038, 1.44, 2.28, "-Y", "plot_map", "walnut")

    # 3d. MEN'S & WOMEN'S COMMERCIAL ADA RESTROOMS (X = -1397.43..-1392.20, Y = 1612.07..1617.58)
    add_ada_restroom_fixtures(mb, X_SHOP_WALL + hw, -1394.885, iy0, Y_CORR_S - hw, F1_TOP, mirror_x_side="W")
    add_ada_restroom_fixtures(mb, -1394.745, -1392.200, iy0, Y_CORR_S - hw, F1_TOP, mirror_x_side="E")

    # 3e. 3 FACULTY / FACILITY MANAGER / EXTENSION OFFICES
    # Office #1 (Research Coordinator, South-West: -1392.06..-1389.07, Y = 1612.07..1617.58)
    add_office_desk(mb, -1390.55, 1614.20, F1_TOP, w=1.55, d=0.76, facing="+Y", monitor_mat="conf_screen")
    add_office_chair(mb, -1390.55, 1613.50, F1_TOP, yaw_deg=0.0, seat_mat="leather_charcoal")
    add_seminar_chair(mb, -1390.95, 1615.10, F1_TOP, facing="-Y", seat_mat="fabric_gold")
    add_seminar_chair(mb, -1390.15, 1615.10, F1_TOP, facing="-Y", seat_mat="fabric_gold")
    add_bookcase(mb, -1392.03, -1391.68, 1612.80, 1614.70, F1_TOP, 1.88, open_dir="+X")
    add_wall_art(mb, X_CORR_W - hw, 1614.50, 1.68, 1.14, 0.76, "-X", "turf_art")
    add_switch_plate(mb, -1389.90, Y_CORR_S - hw, "-Y")

    # Office #2 (Facility Manager, North-Central: X_CORR_W+hw..X_LOBBY_E-hw, Y = Y_CORR_N+hw..iy1)
    add_office_desk(mb, -1386.25, 1624.20, F1_TOP, w=1.70, d=0.80, facing="-Y", monitor_mat="class_screen")
    add_office_chair(mb, -1386.25, 1624.95, F1_TOP, yaw_deg=180.0, seat_mat="leather_charcoal")
    add_seminar_chair(mb, -1386.75, 1623.25, F1_TOP, facing="+Y", seat_mat="fabric_forest")
    add_seminar_chair(mb, -1385.75, 1623.25, F1_TOP, facing="+Y", seat_mat="fabric_forest")
    add_bookcase(mb, -1388.90, -1388.55, 1621.20, 1623.60, F1_TOP, 1.92, open_dir="+X")
    add_wall_art(mb, X_LOBBY_E - hw, 1623.80, 1.68, 1.26, 0.84, "-X", "turf_art")
    add_wall_art(mb, X_LOBBY_E - hw, 1621.50, 1.68, 1.14, 0.76, "-X", "plot_map")
    add_switch_plate(mb, -1385.55, Y_CORR_N + hw, "+Y")
    # Small round oak collaboration table + 2 guest chairs on East side of Facility Manager office
    mb.cyl(-1384.60, 1621.60, F1_TOP + 0.72, F1_TOP + 0.76, 0.56, "walnut", 20)
    mb.cyl(-1384.60, 1621.60, F1_TOP + 0.03, F1_TOP + 0.72, 0.045, "black_steel", 12)
    mb.cyl(-1384.60, 1621.60, F1_TOP, F1_TOP + 0.03, 0.28, "black_steel", 16)
    add_seminar_chair(mb, -1385.30, 1621.60, F1_TOP, facing="+X", seat_mat="fabric_slate")
    add_seminar_chair(mb, -1384.60, 1620.85, F1_TOP, facing="+Y", seat_mat="fabric_slate")

    # Office #3 (Extension Specialists, South-East: X_LOBBY_E+hw..X_CLASS_WALL-hw, Y = iy0..Y_CORR_S-hw)
    add_office_desk(mb, -1381.90, 1614.10, F1_TOP, w=1.55, d=0.76, facing="+Y", monitor_mat="diag_screen")
    add_office_chair(mb, -1381.90, 1613.38, F1_TOP, yaw_deg=0.0, seat_mat="leather_charcoal")
    add_office_desk(mb, -1379.10, 1614.10, F1_TOP, w=1.55, d=0.76, facing="+Y", monitor_mat="conf_screen")
    add_office_chair(mb, -1379.10, 1613.38, F1_TOP, yaw_deg=0.0, seat_mat="leather_charcoal")
    add_bookcase(mb, -1383.40, -1383.05, 1614.70, 1616.80, F1_TOP, 1.88, open_dir="+X")
    # Mounted Dry-Erase Whiteboard on East wall of Office #3 (facing -X)
    mb.box(X_CLASS_WALL - hw - 0.035, X_CLASS_WALL - hw - 0.002, 1614.20, 1616.20, 1.25, 2.25, "silver_alum")
    mb.box_uv01(X_CLASS_WALL - hw - 0.047, X_CLASS_WALL - hw - 0.035, 1614.26, 1616.14, 1.31, 2.19, "-X", "whiteboard", "silver_alum")

    # 3f. MRTF BOARD & RESEARCH CONFERENCE ROOM (X = X_LOBBY_E+hw..X_CLASS_WALL-hw, Y = Y_CORR_N+hw..iy1)
    # Grand Walnut Boardroom Table (3.4 m x 1.36 m) w/ brushed brass pedestal legs & center AV grommet!
    tx0, tx1, ty0, ty1 = -1382.10, -1378.70, 1622.65, 1624.01
    mb.box(tx0, tx1, ty0, ty1, F1_TOP + 0.72, F1_TOP + 0.77, "walnut")
    mb.box(-1380.85, -1379.95, 1623.22, 1623.44, F1_TOP + 0.77, F1_TOP + 0.785, "brushed_brass")
    for px_t in (-1381.45, -1379.35):
        mb.box(px_t - 0.18, px_t + 0.18, 1623.02, 1623.64, F1_TOP, F1_TOP + 0.04, "brushed_brass")
        mb.cyl(px_t, 1623.33, F1_TOP + 0.04, F1_TOP + 0.72, 0.085, "walnut", 14)
    # 10 Ergonomic 5-Star Conference Chairs around the boardroom table
    for cx_ch in (-1381.60, -1380.80, -1380.00, -1379.20):
        add_office_chair(mb, cx_ch, 1622.12, F1_TOP, yaw_deg=0.0, seat_mat="leather_charcoal")
        add_office_chair(mb, cx_ch, 1624.54, F1_TOP, yaw_deg=180.0, seat_mat="leather_charcoal")
    add_office_chair(mb, -1382.58, 1623.33, F1_TOP, yaw_deg=-90.0, seat_mat="leather_charcoal")
    add_office_chair(mb, -1378.22, 1623.33, F1_TOP, yaw_deg=90.0, seat_mat="leather_charcoal")
    # Wall-Mounted 75" MRTF Conference Display (West wall, facing +X, exact 2:1 aspect!) + Walnut Credenza underneath
    mb.box(X_LOBBY_E + hw + 0.002, X_LOBBY_E + hw + 0.055, 1622.25, 1624.41, 1.32, 2.40, "black_steel")
    mb.box_uv01(X_LOBBY_E + hw + 0.055, X_LOBBY_E + hw + 0.067, 1622.33, 1624.33, 1.38, 2.34, "+X", "conf_screen", "black_steel")
    mb.box(X_LOBBY_E + hw + 0.02, X_LOBBY_E + hw + 0.50, 1622.00, 1624.66, F1_TOP, F1_TOP + 0.82, "walnut")
    mb.box(X_LOBBY_E + hw + 0.01, X_LOBBY_E + hw + 0.52, 1621.98, 1624.68, F1_TOP + 0.82, F1_TOP + 0.86, "limestone")
    # Stainless coffee carafe & tray on conference credenza
    mb.cyl(X_LOBBY_E + hw + 0.26, 1622.60, F1_TOP + 0.86, F1_TOP + 1.24, 0.11, "stainless", 14)
    # Dry-Erase Whiteboard on East wall of Conference Room (facing -X, exact 2:1 aspect!)
    mb.box(X_CLASS_WALL - hw - 0.035, X_CLASS_WALL - hw - 0.002, 1622.30, 1624.36, 1.28, 2.31, "silver_alum")
    mb.box_uv01(X_CLASS_WALL - hw - 0.047, X_CLASS_WALL - hw - 0.035, 1622.36, 1624.30, 1.34, 2.25, "-X", "whiteboard", "silver_alum")

    # 3g. EAST 70-SEAT TURFGRASS EXTENSION CLASSROOM & SEMINAR HALL (X = -1377.43..-1365.17, Y = 1612.07..1626.89)
    # Centered South Teaching Wall (between the 2 South windows -1374.65..-1373.55 and -1367.60..-1366.50!):
    # Large 3.0m x 1.5m Projection Screen (facing +Y, exact 2:1 aspect!)
    mb.box(-1372.20, -1369.00, iy0 + 0.002, iy0 + 0.060, 1.22, 2.78, "black_steel")
    mb.box_uv01(-1372.10, -1369.10, iy0 + 0.060, iy0 + 0.072, 1.28, 2.72, "+Y", "class_screen", "black_steel")
    # Flanking Dry-Erase Whiteboard on West-South teaching wall (facing +Y)
    mb.box(-1377.15, -1375.05, iy0 + 0.002, iy0 + 0.036, 1.22, 2.26, "silver_alum")
    mb.box_uv01(-1377.09, -1375.11, iy0 + 0.036, iy0 + 0.048, 1.28, 2.20, "+Y", "whiteboard", "silver_alum")
    # Walnut Instructor Lectern w/ laptop & brass gooseneck mic facing North toward seated attendees!
    mb.box(-1372.90, -1372.15, 1613.55, 1614.20, F1_TOP, F1_TOP + 1.12, "walnut")
    mb.box(-1372.95, -1372.10, 1613.50, 1614.25, F1_TOP + 1.12, F1_TOP + 1.16, "walnut")
    mb.box(-1372.72, -1372.34, 1613.72, 1614.00, F1_TOP + 1.16, F1_TOP + 1.18, "black_steel")
    mb.cyl_ab((-1372.25, 1613.95, F1_TOP + 1.16), (-1372.38, 1613.78, F1_TOP + 1.38), 0.008, "chrome", 8)
    # East Classroom AV & Refreshment Credenza along East wall South of emergency exit door (Y = 1613.0..1617.0)
    mb.box(ix1 - 0.56, ix1 - 0.02, 1613.00, 1616.80, F1_TOP, F1_TOP + 0.84, "walnut")
    mb.box(ix1 - 0.58, ix1 - 0.01, 1612.98, 1616.82, F1_TOP + 0.84, F1_TOP + 0.88, "limestone")
    # Framed Purdue Turfgrass Botanical Prints & Plot Maps breaking up bare West & East Classroom walls!
    add_wall_art(mb, X_CLASS_WALL + hw, 1615.00, 1.78, 1.38, 0.92, "+X", "turf_art")
    add_wall_art(mb, X_CLASS_WALL + hw, 1622.60, 1.78, 1.38, 0.92, "+X", "plot_map")
    add_wall_art(mb, ix1, 1623.20, 1.78, 1.38, 0.92, "-X", "turf_art")
    add_switch_plate(mb, X_CLASS_WALL + hw, 1617.50, "+X")
    # 12 Commercial Seminar Tables (4 rows x 3 columns) + 48 Ergonomic Seminar Chairs (wide 2.5m E-W cross-aisle!)
    col_xs = [(-1376.10, -1373.70), (-1372.55, -1370.15), (-1369.00, -1366.60)]
    row_ys = [1615.70, 1620.60, 1622.45, 1624.30]
    for ry in row_ys:
        for tx_a, tx_b in col_xs:
            # Table top + steel T-legs + modesty panel
            mb.box(tx_a, tx_b, ry - 0.34, ry + 0.34, F1_TOP + 0.72, F1_TOP + 0.755, "walnut")
            mb.box(tx_a + 0.08, tx_b - 0.08, ry - 0.30, ry - 0.27, F1_TOP + 0.36, F1_TOP + 0.72, "black_steel")
            for lx_tb in (tx_a + 0.14, tx_b - 0.14):
                mb.box(lx_tb - 0.025, lx_tb + 0.025, ry - 0.26, ry + 0.26, F1_TOP, F1_TOP + 0.035, "black_steel")
                mb.cyl(lx_tb, ry, F1_TOP + 0.035, F1_TOP + 0.72, 0.024, "black_steel", 10)
            # 4 seminar chairs tucked cleanly on North side of each table facing South (-Y) toward screen!
            for ci in range(4):
                ch_x = tx_a + 0.32 + ci * 0.585
                add_seminar_chair(mb, ch_x, ry + 0.58, F1_TOP, facing="-Y",
                                  seat_mat="fabric_slate" if (ci % 2 == 0) else "fabric_forest")

    return mb.finalize()



# ---------------------------------------------------------------------------
# 4. DIAGNOSTIC & SOIL PATHOLOGY LAB + WEST HIGH-BAY MOWER MAINTENANCE SHOP
# ---------------------------------------------------------------------------
def add_lab_stool(mb, cx, cy, z0=F1_TOP):
    """5-star rolling chrome & charcoal lab stool w/ spoke-supported footrest ring (0 SAT, 0 floating!)."""
    mb.cyl(cx, cy, z0 + 0.045, z0 + 0.095, 0.032, "chrome", 12)
    for i in range(5):
        a2 = i * (2.0 * math.pi / 5.0)
        sx, sy = cx + 0.028 * math.cos(a2), cy + 0.028 * math.sin(a2)
        ex, ey = cx + 0.22 * math.cos(a2), cy + 0.22 * math.sin(a2)
        mb.cyl_ab((sx, sy, z0 + 0.07), (ex, ey, z0 + 0.045), 0.013, "chrome", 8)
        mb.cyl(ex, ey, z0, z0 + 0.045, 0.020, "black_steel", 10)
        # Radial footrest ring support spoke cleanly anchored into central chrome column & underside of footrest ring!
        mb.cyl_ab((cx + 0.020 * math.cos(a2), cy + 0.020 * math.sin(a2), z0 + 0.205),
                  (cx + 0.165 * math.cos(a2), cy + 0.165 * math.sin(a2), z0 + 0.205), 0.007, "chrome", 8)
    mb.cyl(cx, cy, z0 + 0.095, z0 + 0.56, 0.022, "chrome", 12)
    # Continuous closed chrome footrest ring (single connected watertight torus hoop -> 0 SAT, 0 floating!)
    n_r, n_t, R_maj, R_min = 16, 8, 0.165, 0.009
    mi_c = mb._mi("chrome")
    t_rings = []
    for i in range(n_r):
        th = 2.0 * math.pi * i / n_r
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(n_t):
            ph = 2.0 * math.pi * j / n_t
            rr = R_maj + R_min * math.cos(ph)
            zz = z0 + 0.220 + R_min * math.sin(ph)
            ring.append(mb.bm.verts.new((cx + rr * ct, cy + rr * st, zz)))
        t_rings.append(ring)
    for i in range(n_r):
        i2 = (i + 1) % n_r
        for j in range(n_t):
            j2 = (j + 1) % n_t
            f = mb.bm.faces.new([t_rings[i][j], t_rings[i2][j], t_rings[i2][j2], t_rings[i][j2]])
            f.material_index = mi_c; f.smooth = True; f.normal_update(); mb._apply_world_box_uv(f)
    # Smooth 28-segment convex-contoured round leather lab stool cushion (ZERO faceted polygon edges!)
    mb.lathe_z(cx, cy, [
        (0.155, z0 + 0.560), (0.180, z0 + 0.574), (0.184, z0 + 0.598),
        (0.178, z0 + 0.620), (0.156, z0 + 0.632), (0.090, z0 + 0.636)
    ], "leather_charcoal", segs=28, smooth=True)


def add_stereo_microscope(mb, cx, cy, z_top):
    """Detailed binocular turfgrass pathology stereo microscope w/ focus knobs, turret objectives, eyecups & LED ring!"""
    mb.bevel_pillow(cx - 0.13, cx + 0.13, cy - 0.15, cy + 0.15, z_top, z_top + 0.036, "baseboard_white", bevel=0.010, segs=3)
    # Illuminated specimen stage w/ glass slide, chrome stage clips & turfgrass sample
    mb.box(cx - 0.08, cx + 0.08, cy - 0.08, cy + 0.06, z_top + 0.036, z_top + 0.048, "black_steel")
    mb.box(cx - 0.04, cx + 0.04, cy - 0.02, cy + 0.02, z_top + 0.048, z_top + 0.056, "turf_green")
    for sx_cl in (-0.06, 0.06):
        mb.box(cx + sx_cl - 0.008, cx + sx_cl + 0.008, cy - 0.06, cy + 0.02, z_top + 0.048, z_top + 0.056, "chrome")
    # Vertical focus pillar + dual knurled black focus knobs + contoured optical head + turret objectives + eyecups!
    mb.cyl(cx, cy + 0.10, z_top + 0.036, z_top + 0.35, 0.016, "chrome", 16)
    mb.cyl_ab((cx - 0.075, cy + 0.08, z_top + 0.22), (cx + 0.075, cy + 0.08, z_top + 0.22), 0.022, "black_steel", 16)
    mb.bevel_pillow(cx - 0.048, cx + 0.048, cy - 0.045, cy + 0.132, z_top + 0.195, z_top + 0.275, "baseboard_white", bevel=0.014, segs=3)
    mb.cyl(cx, cy - 0.01, z_top + 0.135, z_top + 0.195, 0.028, "black_steel", 18, radius_top=0.034)
    mb.cyl(cx, cy - 0.01, z_top + 0.122, z_top + 0.135, 0.032, "lamp_lab", 18)  # LED ring light
    for sx in (-0.034, 0.034):
        mb.cyl_ab((cx + sx, cy - 0.01, z_top + 0.270), (cx + sx * 1.12, cy - 0.10, z_top + 0.385), 0.013, "black_steel", 14)
        mb.cyl_ab((cx + sx * 1.12, cy - 0.10, z_top + 0.385), (cx + sx * 1.18, cy - 0.122, z_top + 0.412), 0.021, "rubber_tire", 14)


def add_riding_turf_mower(mb, cx, cy, z0=F1_TOP, body_mat="mower_green", rim_mat="safety_yellow",
                          style="fairway_reel"):
    """Museum-grade sculpted commercial riding turf mower facing West (-X) toward the shop overhead garage door!
    Features smooth 28-seg turf tires, beveled engine hood/fenders, toroidal spoked steering wheel,
    tubular arched ROPS w/ amber beacon, contoured seat & articulated cutting decks!"""
    # 4 Grounded Smooth 28-Segment Pneumatic Turf Tires + Dished Colored Rims + Lug Hubs!
    wheels = [
        (cx + 0.58, cy - 0.56, 0.30, 0.20), (cx + 0.58, cy + 0.56, 0.30, 0.20),
        (cx - 0.62, cy - 0.48, 0.21, 0.15), (cx - 0.62, cy + 0.48, 0.21, 0.15),
    ]
    for wx, wy, wr, ww in wheels:
        # Smooth 28-seg main rubber tread + tapered outer sidewall + clearly stepped dished rim & lug hub (>=10mm -> 0 SAT!)
        mb.cyl_ab((wx, wy - 0.44 * ww, z0 + wr), (wx, wy + 0.44 * ww, z0 + wr), wr, "rubber_tire", 28, smooth=True)
        mb.cyl_ab((wx, wy - 0.50 * ww, z0 + wr), (wx, wy + 0.50 * ww, z0 + wr), wr * 0.90, "rubber_tire", 28, smooth=True)
        mb.cyl_ab((wx, wy - 0.50 * ww - 0.012, z0 + wr), (wx, wy + 0.50 * ww + 0.012, z0 + wr), wr * 0.54, rim_mat, 24, smooth=True)
        mb.cyl_ab((wx, wy - 0.50 * ww - 0.026, z0 + wr), (wx, wy + 0.50 * ww + 0.026, z0 + wr), max(0.056, wr * 0.24), "black_steel", 16, smooth=True)
    # Heavy steel axles connecting wheels cleanly to chassis frame
    mb.cyl_ab((cx + 0.58, cy - 0.56, z0 + 0.30), (cx + 0.58, cy + 0.56, z0 + 0.30), 0.045, "black_steel", 16, smooth=True)
    mb.cyl_ab((cx - 0.62, cy - 0.48, z0 + 0.21), (cx - 0.62, cy + 0.48, z0 + 0.21), 0.036, "black_steel", 16, smooth=True)
    # Contoured heavy steel chassis frame & operator floorboard (beveled, strictly inside chassis -> 0 SAT!)
    mb.bevel_pillow(cx - 0.86, cx + 0.94, cy - 0.40, cy + 0.40, z0 + 0.28, z0 + 0.44, "black_steel", bevel=0.025, segs=3)
    mb.bevel_pillow(cx - 0.38, cx + 0.22, cy - 0.37, cy + 0.37, z0 + 0.44, z0 + 0.50, "black_steel", bevel=0.015, segs=3)
    # Sculpted Curved Engine Hood + Contoured Rear Wheel Fenders + Slatted Radiator Grille + Exhaust Stack!
    mb.bevel_pillow(cx + 0.24, cx + 0.98, cy - 0.36, cy + 0.36, z0 + 0.44, z0 + 1.00, body_mat, bevel=0.075, segs=4)
    for sy_f in (-0.42, 0.42):
        mb.bevel_pillow(cx + 0.28, cx + 0.86, cy + sy_f - 0.07, cy + sy_f + 0.07, z0 + 0.64, z0 + 0.72, body_mat, bevel=0.022, segs=3)
    # Slatted rear radiator intake grille (dark cavity + 5 horizontal vents!)
    mb.box(cx + 0.97, cx + 0.995, cy - 0.28, cy + 0.28, z0 + 0.54, z0 + 0.90, "black_steel")
    for gi in range(5):
        gz = z0 + 0.58 + gi * 0.068
        mb.box(cx + 0.995, cx + 1.010, cy - 0.25, cy + 0.25, gz, gz + 0.024, "rtu_louver")
    # Chrome exhaust stack w/ curved rain tip
    mb.cyl(cx + 0.84, cy - 0.26, z0 + 0.98, z0 + 1.24, 0.028, "chrome", 16, smooth=True)
    mb.cyl_ab((cx + 0.84, cy - 0.26, z0 + 1.24), (cx + 0.92, cy - 0.26, z0 + 1.30), 0.026, "chrome", 14, smooth=True)
    # Contoured convex-beveled suspension operator seat + armrests!
    mb.box(cx - 0.05, cx + 0.21, cy - 0.22, cy + 0.22, z0 + 0.50, z0 + 0.72, "black_steel")
    mb.bevel_pillow(cx - 0.14, cx + 0.26, cy - 0.26, cy + 0.26, z0 + 0.72, z0 + 0.86, "leather_charcoal", bevel=0.045, segs=3)
    mb.bevel_pillow(cx + 0.14, cx + 0.29, cy - 0.25, cy + 0.25, z0 + 0.86, z0 + 1.26, "leather_charcoal", bevel=0.045, segs=3)
    for sy_a in (-0.29, 0.29):
        mb.bevel_pillow(cx - 0.08, cx + 0.16, cy + sy_a - 0.036, cy + sy_a + 0.036, z0 + 0.96, z0 + 1.02, "black_steel", bevel=0.015, segs=3)
        mb.cyl_ab((cx + 0.06, cy + sy_a, z0 + 0.96), (cx + 0.06, cy + sy_a * 0.72, z0 + 0.68), 0.015, "black_steel", 10)
    # Tubular Arched 2-Post Steel ROPS Roll Bar + Amber Rotating Safety Beacon (ZERO flat boxy bars!)
    for sy in (-0.36, 0.36):
        mb.cyl_ab((cx + 0.36, cy + sy, z0 + 0.42), (cx + 0.36, cy + sy, z0 + 1.84), 0.032, "black_steel", 16, smooth=True)
        mb.cyl_ab((cx + 0.36, cy + sy, z0 + 1.84), (cx + 0.36, cy + sy * 0.72, z0 + 1.96), 0.032, "black_steel", 14, smooth=True)
    mb.cyl_ab((cx + 0.36, cy - 0.25, z0 + 1.96), (cx + 0.36, cy + 0.25, z0 + 1.96), 0.032, "black_steel", 16, smooth=True)
    # Amber safety beacon mounted atop ROPS arch
    mb.cyl(cx + 0.36, cy, z0 + 1.99, z0 + 2.04, 0.046, "black_steel", 16)
    mb.cyl(cx + 0.36, cy, z0 + 2.04, z0 + 2.13, 0.042, "safety_yellow", 16, radius_top=0.034, smooth=True)

    if style == "fairway_reel":
        # Sculpted Front Steering Console + Toroidal Spoked Steering Wheel + Twin Headlights + 3-Gang Reel Units!
        mb.bevel_pillow(cx - 0.68, cx - 0.40, cy - 0.19, cy + 0.19, z0 + 0.44, z0 + 0.92, body_mat, bevel=0.048, segs=3)
        for sy_hl in (-0.11, 0.11):
            mb.cyl_ab((cx - 0.68, cy + sy_hl, z0 + 0.78), (cx - 0.70, cy + sy_hl, z0 + 0.78), 0.036, "lamp_warm", 14)
        # Tilted steering shaft + REAL TOROIDAL 24-SEGMENT SPOKED STEERING WHEEL (ZERO pancake disc!)
        sw_base = Vector((cx - 0.48, cy, z0 + 0.88))
        sw_top = Vector((cx - 0.25, cy, z0 + 1.18))
        sw_ax = (sw_top - sw_base).normalized()
        mb.cyl_ab(sw_base, sw_top - sw_ax * 0.026, 0.024, "black_steel", 14, smooth=True)
        mb.cyl_ab(sw_top - sw_ax * 0.026, sw_top + sw_ax * 0.026, 0.044, "black_steel", 16, smooth=True)
        mb.torus(sw_top, sw_ax, 0.175, 0.019, "rubber_tire", n_maj=24, n_min=10)
        ref_w = Vector((0, 0, 1)) if abs(sw_ax.z) < 0.9 else Vector((1, 0, 0))
        u_w = ref_w.cross(sw_ax).normalized()
        v_w = sw_ax.cross(u_w).normalized()
        for si in range(3):
            a_sp = si * 2.0 * math.pi / 3.0
            rim_pt = sw_top + (u_w * math.cos(a_sp) + v_w * math.sin(a_sp)) * 0.160
            mb.cyl_ab(sw_top, rim_pt, 0.012, "black_steel", 10)
        # Articulated Front Triple-Gang Precision Reel Cutting Decks + Anti-Scalp Rollers!
        for ry in (-0.56, 0.0, 0.56):
            rx_off = -1.16 if ry == 0.0 else -0.96
            mb.cyl_ab((cx + rx_off + 0.26, cy + ry * 0.48, z0 + 0.36), (cx + rx_off, cy + ry, z0 + 0.23), 0.024, "black_steel", 10)
            mb.bevel_pillow(cx + rx_off - 0.21, cx + rx_off + 0.21, cy + ry - 0.27, cy + ry + 0.27, z0 + 0.14, z0 + 0.29, body_mat, bevel=0.032, segs=3)
            mb.cyl_ab((cx + rx_off, cy + ry - 0.25, z0 + 0.10), (cx + rx_off, cy + ry + 0.25, z0 + 0.10), 0.09, "stainless", 20, smooth=True)
            mb.cyl_ab((cx + rx_off - 0.18, cy + ry - 0.22, z0 + 0.045), (cx + rx_off - 0.18, cy + ry + 0.22, z0 + 0.045), 0.042, "rubber_tire", 14, smooth=True)
    else:
        # Articulated Zero-Turn Mid-Mount Heavy Rotary Cutting Deck + Belt Pulley Covers + Anti-Scalp Rollers + Twin Lap-Bar Levers!
        mb.bevel_pillow(cx - 0.62, cx + 0.30, cy - 0.78, cy + 0.78, z0 + 0.12, z0 + 0.28, body_mat, bevel=0.032, segs=3)
        for py_c in (-0.42, 0.0, 0.42):
            mb.cyl(cx - 0.16, cy + py_c, z0 + 0.260, z0 + 0.33, 0.13, "black_steel", 18, smooth=True)
        for py_r in (-0.64, 0.64):
            mb.cyl_ab((cx - 0.66, cy + py_r - 0.05, z0 + 0.08), (cx - 0.66, cy + py_r + 0.05, z0 + 0.08), 0.075, "rubber_tire", 16, smooth=True)
        mb.bevel_pillow(cx - 0.38, cx + 0.08, cy + 0.78, cy + 1.00, z0 + 0.11, z0 + 0.25, "black_steel", bevel=0.025, segs=3)
        for sy in (-0.30, 0.30):
            mb.cyl_ab((cx - 0.18, cy + sy, z0 + 0.48), (cx - 0.28, cy + sy, z0 + 1.02), 0.016, "black_steel", 12, smooth=True)
            mb.cyl_ab((cx - 0.28, cy + sy, z0 + 1.02), (cx - 0.28, cy + sy * 0.32, z0 + 1.02), 0.020, "rubber_tire", 12, smooth=True)


def add_rolling_tool_chest(mb, cx, cy, z0=F1_TOP, facing="-Y"):
    """5-drawer rolling red mechanics tool chest w/ casters & chrome drawer pulls!"""
    w, d = 1.10, 0.52
    x0, x1 = cx - 0.5 * w, cx + 0.5 * w
    y0, y1 = cy - 0.5 * d, cy + 0.5 * d
    if facing in ("+X", "-X"):
        x0, x1 = cx - 0.5 * d, cx + 0.5 * d
        y0, y1 = cy - 0.5 * w, cy + 0.5 * w
    # 4 heavy casters grounded at z0
    for kx in (x0 + 0.08, x1 - 0.08):
        for ky in (y0 + 0.08, y1 - 0.08):
            mb.cyl(kx, ky, z0, z0 + 0.09, 0.045, "black_steel", 10)
    mb.box(x0, x1, y0, y1, z0 + 0.09, z0 + 0.96, "tool_red")
    mb.box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z0 + 0.96, z0 + 0.985, "rubber_tire")
    for di in range(5):
        dz0 = z0 + 0.13 + di * 0.16
        if facing == "-Y":
            mb.box(x0 + 0.06, x1 - 0.06, y0 - 0.014, y0, dz0, dz0 + 0.13, "tool_red")
            mb.box(x0 + 0.14, x1 - 0.14, y0 - 0.026, y0 - 0.014, dz0 + 0.085, dz0 + 0.105, "chrome")
        elif facing == "-X":
            mb.box(x0 - 0.014, x0, y0 + 0.06, y1 - 0.06, dz0, dz0 + 0.13, "tool_red")
            mb.box(x0 - 0.026, x0 - 0.014, y0 + 0.14, y1 - 0.14, dz0 + 0.085, dz0 + 0.105, "chrome")
        elif facing == "+X":
            mb.box(x1, x1 + 0.014, y0 + 0.06, y1 - 0.06, dz0, dz0 + 0.13, "tool_red")
            mb.box(x1 + 0.014, x1 + 0.026, y0 + 0.14, y1 - 0.14, dz0 + 0.085, dz0 + 0.105, "chrome")


def add_shop_pallet_rack(mb, x0, x1, y0, y1, z0=F1_TOP, h=2.60):
    """4-tier heavy industrial steel storage rack stocked with 50-lb grass-seed/fertilizer sacks & parts totes!"""
    for px in (x0 + 0.035, x1 - 0.035):
        for py in (y0 + 0.035, y1 - 0.035):
            mb.box(px - 0.035, px + 0.035, py - 0.035, py + 0.035, z0, z0 + h, "rack_black")
    for ti, tz in enumerate((z0 + 0.12, z0 + 0.90, z0 + 1.68, z0 + 2.42)):
        # Shelf deck inset 10mm inside corner posts -> 0 SAT!
        mb.box(x0 + 0.010, x1 - 0.010, y0 + 0.010, y1 - 0.010, tz, tz + 0.055, "safety_yellow" if ti > 0 else "rack_black")
        if ti < 3:
            # Stock shelves cleanly with stacked seed/fertilizer sacks & grey parts totes
            n_bays = 3
            dy_b = (y1 - y0 - 0.16) / n_bays
            for bi in range(n_bays):
                by0 = y0 + 0.08 + bi * dy_b
                by1 = by0 + dy_b - 0.10
                if (ti + bi) % 2 == 0:
                    # 2 stacked 50-lb kraft/white turf seed & fertilizer sacks
                    mb.bevel_pillow(x0 + 0.08, x1 - 0.08, by0, by1, tz + 0.055, tz + 0.24,
                                    "sack_kraft" if bi % 2 == 0 else "sack_white", 0.045)
                    mb.bevel_pillow(x0 + 0.10, x1 - 0.10, by0 + 0.03, by1 - 0.03, tz + 0.24, tz + 0.41,
                                    "sack_white" if bi % 2 == 0 else "sack_kraft", 0.045)
                else:
                    # Heavy commercial grey parts tote w/ dark lid
                    mb.box(x0 + 0.10, x1 - 0.10, by0 + 0.04, by1 - 0.04, tz + 0.055, tz + 0.36, "tote_grey")
                    mb.box(x0 + 0.08, x1 - 0.08, by0 + 0.02, by1 - 0.02, tz + 0.36, tz + 0.40, "rack_black")


def build_diagnostic_lab_and_mower_shop(coll, root):
    mb = MeshBuilder("DANL_Lab_And_Mower_Shop", coll, root)
    ix0, ix1 = BX0 + WALL_T, BX1 - WALL_T
    iy0, iy1 = BY0 + WALL_T, BY1 - WALL_T
    hw = 0.5 * WALL_INT  # 0.070 m

    # -----------------------------------------------------------------------
    # 4a. TURFGRASS DIAGNOSTIC & SOIL PATHOLOGY LAB (X = -1397.43..-1389.07, Y = 1619.52..1626.89)
    # -----------------------------------------------------------------------
    lx0, lx1 = X_SHOP_WALL + hw, X_CORR_W - hw
    ly0, ly1 = Y_CORR_N + hw, iy1
    add_baseboard_x(mb, lx0, lx1, ly0, +1, mat_key="cove_slate", breaks=[(-1393.65, -1392.35)])
    add_baseboard_x(mb, lx0, lx1, ly1, -1, mat_key="cove_slate", breaks=[(-1392.45, -1389.95)])
    add_baseboard_y(mb, ly0, ly1, lx0, +1, mat_key="cove_slate")
    add_baseboard_y(mb, ly0, ly1, lx1, -1, mat_key="cove_slate")

    # West Perimeter Lab Bench (X = lx0+0.02..lx0+0.84, Y = 1620.20..1626.30, Z = F1_TOP..0.94)
    # Carve a TRUE hollow stainless soil-washing sink at Y = 1622.65..1623.55!
    bx0, bx1 = lx0 + 0.02, lx0 + 0.84
    mb.box(bx0, bx1, 1620.20, 1622.60, F1_TOP, F1_TOP + 0.80, "walnut")
    mb.box(bx0, bx1, 1622.60, 1623.60, F1_TOP, F1_TOP + 0.54, "walnut")  # lower cabinet clear below sink basin!
    mb.box(bx0, bx1, 1623.60, 1626.30, F1_TOP, F1_TOP + 0.80, "walnut")
    # Articulated cabinet door fronts & stainless bar pulls aligned cleanly with hollow soil-washing sink apron!
    door_spans = [
        (1620.26, 1621.00, False), (1621.04, 1621.78, False), (1621.82, 1622.56, False),
        (1622.64, 1623.56, True),
        (1623.64, 1624.48, False), (1624.52, 1625.36, False), (1625.40, 1626.24, False),
    ]
    for cy0, cy1, is_sink in door_spans:
        mb.box(bx1, bx1 + 0.018, cy0, cy1, F1_TOP + 0.08, F1_TOP + 0.50 if is_sink else F1_TOP + 0.74, "walnut")
        mb.box(bx1 + 0.018, bx1 + 0.036, cy0 + 0.06, cy0 + 0.08, F1_TOP + 0.30 if is_sink else F1_TOP + 0.42,
               F1_TOP + 0.44 if is_sink else F1_TOP + 0.56, "stainless")
    # Chemical-resistant black epoxy counter framing open hollow stainless soil-washing sink!
    mb.box(bx0, bx1 + 0.02, 1620.18, 1622.65, F1_TOP + 0.80, F1_TOP + 0.84, "epoxy_top")
    mb.box(bx0, bx1 + 0.02, 1623.55, 1626.32, F1_TOP + 0.80, F1_TOP + 0.84, "epoxy_top")
    mb.box(bx0, bx0 + 0.14, 1622.65, 1623.55, F1_TOP + 0.80, F1_TOP + 0.84, "epoxy_top")
    mb.box(bx1 - 0.10, bx1 + 0.02, 1622.65, 1623.55, F1_TOP + 0.80, F1_TOP + 0.84, "epoxy_top")
    # Hollow stainless soil-washing sink basin + chrome gooseneck faucet & dual handles!
    sx0, sx1, sy0, sy1 = bx0 + 0.14, bx1 - 0.10, 1622.65, 1623.55
    mb.box(sx0, sx1, sy0, sy1, F1_TOP + 0.55, F1_TOP + 0.575, "stainless")
    mb.box(sx0, sx0 + 0.025, sy0, sy1, F1_TOP + 0.575, F1_TOP + 0.80, "stainless")
    mb.box(sx1 - 0.025, sx1, sy0, sy1, F1_TOP + 0.575, F1_TOP + 0.80, "stainless")
    mb.box(sx0 + 0.025, sx1 - 0.025, sy0, sy0 + 0.025, F1_TOP + 0.575, F1_TOP + 0.80, "stainless")
    mb.box(sx0 + 0.025, sx1 - 0.025, sy1 - 0.025, sy1, F1_TOP + 0.575, F1_TOP + 0.80, "stainless")
    mb.cyl(bx0 + 0.08, 1623.10, F1_TOP + 0.84, F1_TOP + 1.14, 0.015, "chrome", 10)
    mb.cyl_ab((bx0 + 0.08, 1623.10, F1_TOP + 1.14), (bx0 + 0.28, 1623.10, F1_TOP + 1.08), 0.012, "chrome", 10)
    # Epoxy backsplash along West wall
    mb.box(bx0, bx0 + 0.03, 1620.18, 1626.32, F1_TOP + 0.84, F1_TOP + 0.98, "epoxy_top")

    # Instrumented Glazed Laboratory Chemical Fume Hood w/ Sash Handle, Magnehelic Gauge, Valves & Interior Flasks!
    fh_z0 = F1_TOP + 0.84
    fh_x0 = bx0 + 0.034
    mb.box(fh_x0, bx1, 1620.25, 1620.36, fh_z0, fh_z0 + 1.38, "baseboard_white")
    mb.box(fh_x0, bx1, 1621.74, 1621.85, fh_z0, fh_z0 + 1.38, "baseboard_white")
    mb.box(fh_x0, fh_x0 + 0.14, 1620.36, 1621.74, fh_z0, fh_z0 + 1.38, "rtu_grey")
    mb.box(fh_x0, bx1, 1620.25, 1621.85, fh_z0 + 1.38, fh_z0 + 1.66, "baseboard_white")
    mb.box(bx1 - 0.05, bx1 - 0.03, 1620.35, 1621.75, fh_z0 + 0.56, fh_z0 + 1.36, "glass_clear")
    mb.box(bx1 - 0.06, bx1 - 0.02, 1620.35, 1621.75, fh_z0 + 0.52, fh_z0 + 0.56, "stainless")
    # Stainless front sash pull bar (bolted cleanly at bx1-0.03 into sash rail -> 0 BFS floating!)
    mb.cyl_ab((bx1 - 0.03, 1620.65, fh_z0 + 0.54), (bx1 + 0.045, 1620.65, fh_z0 + 0.54), 0.009, "chrome", 8)
    mb.cyl_ab((bx1 - 0.03, 1621.45, fh_z0 + 0.54), (bx1 + 0.045, 1621.45, fh_z0 + 0.54), 0.009, "chrome", 8)
    mb.cyl_ab((bx1 + 0.045, 1620.65, fh_z0 + 0.54), (bx1 + 0.045, 1621.45, fh_z0 + 0.54), 0.011, "chrome", 10)
    # Magnehelic airflow pressure gauge + rocker switches + color-coded deck utility valves on right post!
    mb.cyl_ab((bx1, 1621.795, fh_z0 + 1.15), (bx1 + 0.026, 1621.795, fh_z0 + 1.15), 0.042, "black_steel", 16)
    mb.cyl_ab((bx1 + 0.026, 1621.795, fh_z0 + 1.15), (bx1 + 0.032, 1621.795, fh_z0 + 1.15), 0.032, "baseboard_white", 16)
    for vi, (vz, vmat) in enumerate([(0.30, "mower_green"), (0.46, "machine_blue"), (0.62, "mower_red")]):
        mb.cyl_ab((bx1, 1621.795, fh_z0 + vz), (bx1 + 0.040, 1621.795, fh_z0 + vz), 0.016, vmat, 12)
    # 3 Interior Erlenmeyer Flasks & Beakers w/ Amber/Teal Soil-Extract Reagents inside Fume Hood!
    for fx_fl, fy_fl, r_m in [(fh_x0 + 0.34, 1620.68, "reagent_amber"), (fh_x0 + 0.42, 1621.05, "reagent_teal"), (fh_x0 + 0.36, 1621.42, "reagent_amber")]:
        mb.lathe_z(fx_fl, fy_fl, [(0.068, fh_z0), (0.066, fh_z0 + 0.03), (0.024, fh_z0 + 0.14), (0.024, fh_z0 + 0.19)],
                   "glass_clear", segs=18, smooth=True)
        mb.lathe_z(fx_fl, fy_fl, [(0.058, fh_z0 + 0.008), (0.054, fh_z0 + 0.035), (0.040, fh_z0 + 0.075)],
                   r_m, segs=16, smooth=True)
    # Cylindrical exhaust stack ascending cleanly into ACT_Z = 3.150 ceiling (0 floating!)
    mb.cyl(bx0 + 0.36, 1621.05, fh_z0 + 1.66, ACT_Z + 0.02, 0.14, "stainless", 18, smooth=True)

    # Detailed Commercial Soil-Drying Oven / Incubator w/ Beveled Bezel, Latch Handle, Digital 65.0 C Panel & Dials!
    mb.bevel_pillow(bx0 + 0.06, bx1 - 0.04, 1624.50, 1625.42, fh_z0, fh_z0 + 0.84, "rtu_grey", bevel=0.018, segs=3)
    # Top recessed digital 65.0 C control panel + 3 chrome rotary dials!
    mb.box_uv01(bx1 - 0.042, bx1 - 0.024, 1624.58, 1625.14, fh_z0 + 0.68, fh_z0 + 0.80, "+X", "oven_panel", "black_steel")
    for di_o in range(3):
        mb.cyl_ab((bx1 - 0.04, 1625.21 + di_o * 0.065, fh_z0 + 0.74), (bx1 - 0.012, 1625.21 + di_o * 0.065, fh_z0 + 0.74), 0.018, "black_steel", 14)
    # Brushed stainless oven door frame, recessed dark viewing window w/ interior perforated shelves & vertical latch handle!
    mb.box(bx1 - 0.04, bx1 - 0.012, 1624.58, 1625.34, fh_z0 + 0.08, fh_z0 + 0.64, "stainless")
    mb.box(bx1 - 0.012, bx1 + 0.002, 1624.72, 1625.20, fh_z0 + 0.18, fh_z0 + 0.54, "glass_clear")
    mb.cyl_ab((bx1 - 0.012, 1625.27, fh_z0 + 0.20), (bx1 + 0.030, 1625.27, fh_z0 + 0.20), 0.010, "chrome", 8)
    mb.cyl_ab((bx1 - 0.012, 1625.27, fh_z0 + 0.52), (bx1 + 0.030, 1625.27, fh_z0 + 0.52), 0.010, "chrome", 8)
    mb.cyl_ab((bx1 + 0.030, 1625.27, fh_z0 + 0.19), (bx1 + 0.030, 1625.27, fh_z0 + 0.53), 0.012, "chrome", 10)

    # Central Diagnostic Island Workbench (X = -1395.15..-1391.75, Y = 1622.25..1623.55, Z = F1_TOP..0.94)
    mb.box(-1395.05, -1391.85, 1622.35, 1623.45, F1_TOP, F1_TOP + 0.80, "walnut")
    mb.box(-1395.15, -1391.75, 1622.25, 1623.55, F1_TOP + 0.80, F1_TOP + 0.84, "epoxy_top")
    z_isl = F1_TOP + 0.84
    # 2 Detailed Binocular Stereo Microscopes + Rack of 6 Turfgrass Soil-Core Samples!
    add_stereo_microscope(mb, -1394.45, 1622.90, z_isl)
    add_stereo_microscope(mb, -1392.45, 1622.90, z_isl)
    # Sample tray holding 6 USGA bentgrass / soil-core plugs
    mb.box(-1393.85, -1393.05, 1622.65, 1623.15, z_isl, z_isl + 0.025, "stainless")
    for ci in range(3):
        for ri in range(2):
            px_s = -1393.70 + ci * 0.25
            py_s = 1622.78 + ri * 0.24
            mb.cyl(px_s, py_s, z_isl + 0.025, z_isl + 0.16, 0.042, "soil_sand" if (ci + ri) % 2 == 0 else "soil_dark", 12)
            mb.cyl(px_s, py_s, z_isl + 0.16, z_isl + 0.195, 0.044, "turf_green", 12)
    # 4 Rolling 5-Star Lab Stools tucked around the Diagnostic Island
    for sx_st in (-1394.35, -1392.55):
        add_lab_stool(mb, sx_st, 1621.80, F1_TOP)
        add_lab_stool(mb, sx_st, 1624.00, F1_TOP)

    # East Wall of Diagnostic Lab: Purdue Turfgrass Diagnostic Lab High-Res Screen (facing -X, exact 2:1 aspect!)
    mb.box(lx1 - 0.055, lx1 - 0.002, 1621.75, 1624.05, 1.28, 2.43, "black_steel")
    mb.box_uv01(lx1 - 0.067, lx1 - 0.055, 1621.83, 1623.97, 1.34, 2.37, "-X", "diag_screen", "black_steel")
    # Stainless 5-tier Specimen Storage Rack on North-East Lab wall (X = lx1-0.55..lx1-0.02, Y = 1624.60..1626.60)
    for rx_p in (lx1 - 0.53, lx1 - 0.04):
        for ry_p in (1624.62, 1626.58):
            mb.box(rx_p - 0.02, rx_p + 0.02, ry_p - 0.02, ry_p + 0.02, F1_TOP, F1_TOP + 2.05, "stainless")
    for tz in (F1_TOP + 0.12, F1_TOP + 0.58, F1_TOP + 1.04, F1_TOP + 1.50, F1_TOP + 1.96):
        mb.box(lx1 - 0.54, lx1 - 0.03, 1624.61, 1626.59, tz, tz + 0.03, "stainless")
        if tz < F1_TOP + 1.60:
            mb.box(lx1 - 0.48, lx1 - 0.08, 1624.75, 1625.50, tz + 0.03, tz + 0.28, "tote_grey")
            mb.cyl(lx1 - 0.28, 1625.90, tz + 0.03, tz + 0.25, 0.08, "soil_sand", 12)
            mb.cyl(lx1 - 0.28, 1626.25, tz + 0.03, tz + 0.25, 0.08, "soil_dark", 12)

    # -----------------------------------------------------------------------
    # 4b. WEST HIGH-BAY MOWER & EQUIPMENT MAINTENANCE SHOP (X = -1408.24..-1397.57, Y = 1612.07..1626.89)
    # -----------------------------------------------------------------------
    sx_w, sx_e = ix0, X_SHOP_WALL - hw
    # 2 Flagship Riding Commercial Turf Mowers parked cleanly inside the main bay facing West overhead door!
    add_riding_turf_mower(mb, -1403.55, 1620.15, F1_TOP, body_mat="mower_green", rim_mat="safety_yellow", style="fairway_reel")
    add_riding_turf_mower(mb, -1403.55, 1616.55, F1_TOP, body_mat="mower_red", rim_mat="baseboard_white", style="zero_turn")

    # Walk-Behind Precision Greens Reel Mower (X = -1399.8, Y = 1615.0)
    wx, wy = -1399.80, 1615.00
    mb.cyl_ab((wx - 0.22, wy - 0.34, F1_TOP + 0.11), (wx - 0.22, wy + 0.34, F1_TOP + 0.11), 0.11, "stainless", 14)
    mb.cyl_ab((wx + 0.22, wy - 0.34, F1_TOP + 0.10), (wx + 0.22, wy + 0.34, F1_TOP + 0.10), 0.10, "rubber_tire", 14)
    mb.box(wx - 0.30, wx + 0.26, wy - 0.36, wy + 0.36, F1_TOP + 0.16, F1_TOP + 0.42, "mower_green")
    mb.box(wx - 0.66, wx - 0.34, wy - 0.33, wy + 0.33, F1_TOP + 0.14, F1_TOP + 0.40, "black_steel")
    for sy_h in (-0.28, 0.28):
        mb.cyl_ab((wx + 0.22, wy + sy_h, F1_TOP + 0.36), (wx + 0.92, wy + sy_h, F1_TOP + 0.98), 0.016, "black_steel", 8)
    mb.cyl_ab((wx + 0.92, wy - 0.28, F1_TOP + 0.98), (wx + 0.92, wy + 0.28, F1_TOP + 0.98), 0.018, "rubber_tire", 8)

    # Commercial Rotary Turf Fertilizer/Seed Spreader (X = -1399.8, Y = 1613.5, cleanly anchored onto axle!)
    fx, fy = -1399.80, 1613.50
    for sy_w in (-0.28, 0.28):
        mb.cyl_ab((fx, fy + sy_w - 0.05, F1_TOP + 0.16), (fx, fy + sy_w + 0.05, F1_TOP + 0.16), 0.16, "rubber_tire", 14)
    mb.cyl_ab((fx, fy - 0.28, F1_TOP + 0.16), (fx, fy + 0.28, F1_TOP + 0.16), 0.020, "stainless", 8)
    mb.cyl(fx, fy, F1_TOP + 0.16, F1_TOP + 0.72, 0.10, "safety_yellow", 12, radius_top=0.28)
    mb.cyl(fx, fy, F1_TOP + 0.66, F1_TOP + 0.70, 0.25, "soil_sand", 12)
    for sy_h in (-0.20, 0.20):
        mb.cyl_ab((fx, fy + sy_h, F1_TOP + 0.16), (fx + 0.68, fy + sy_h, F1_TOP + 0.92), 0.014, "stainless", 8)
    mb.cyl_ab((fx + 0.68, fy - 0.20, F1_TOP + 0.92), (fx + 0.68, fy + 0.20, F1_TOP + 0.92), 0.016, "black_steel", 8)

    # Heavy Oak Mechanic's Workbench along North Shop Wall (X = -1403.30..-1401.20, strictly between truss columns!)
    mb.box(-1403.30, -1401.20, iy1 - 0.84, iy1 - 0.04, F1_TOP + 0.84, F1_TOP + 0.90, "oak_floor")
    mb.box(-1403.24, -1401.26, iy1 - 0.78, iy1 - 0.10, F1_TOP + 0.22, F1_TOP + 0.26, "black_steel")
    for lx_w in (-1403.24, -1402.25, -1401.26):
        for ly_w in (iy1 - 0.78, iy1 - 0.10):
            mb.box(lx_w - 0.03, lx_w + 0.03, ly_w - 0.03, ly_w + 0.03, F1_TOP, F1_TOP + 0.84, "black_steel")
    # Bolted Cast-Iron Mechanic's Vise + Red Benchtop Toolbox + Oil Cans + REAL RECOGNIZABLE PEGBOARD TOOLS!
    mb.box(-1401.70, -1401.35, iy1 - 0.82, iy1 - 0.56, F1_TOP + 0.90, F1_TOP + 1.08, "machine_blue")
    mb.cyl_ab((-1401.52, iy1 - 0.88, F1_TOP + 1.00), (-1401.52, iy1 - 0.78, F1_TOP + 1.00), 0.016, "chrome", 10)
    mb.cyl_ab((-1401.68, iy1 - 0.88, F1_TOP + 1.00), (-1401.36, iy1 - 0.88, F1_TOP + 1.00), 0.009, "chrome", 8)
    # Red metal mechanic's toolbox + twin oil cans on left end of workbench!
    mb.bevel_pillow(-1403.16, -1402.66, iy1 - 0.68, iy1 - 0.40, F1_TOP + 0.90, F1_TOP + 1.14, "tool_red", bevel=0.016, segs=3)
    mb.cyl_ab((-1403.00, iy1 - 0.54, F1_TOP + 1.14), (-1402.82, iy1 - 0.54, F1_TOP + 1.14), 0.012, "chrome", 8)
    mb.cyl(-1402.45, iy1 - 0.52, F1_TOP + 0.90, F1_TOP + 1.08, 0.048, "safety_yellow", 14)
    mb.cyl(-1402.32, iy1 - 0.46, F1_TOP + 0.90, F1_TOP + 1.06, 0.042, "machine_blue", 14)
    # Dark shop pegboard backing w/ recognizable hanging tool silhouettes (wrenches, mallet, turf cup-cutter, shears, screwdrivers, coiled air hose!)
    py_pb = iy1 - 0.04
    mb.box(-1403.25, -1401.25, py_pb, iy1 - 0.015, F1_TOP + 1.08, F1_TOP + 1.92, "rack_black")
    # 1) 3 Graduated Chrome Combination Wrenches (non-overlapping shank & torus ring ends -> 0 SAT!)
    for wi, (wx_w, wh_w) in enumerate([(-1403.08, 0.42), (-1402.93, 0.34), (-1402.79, 0.26)]):
        wz_top = F1_TOP + 1.76
        mb.box(wx_w - 0.014, wx_w + 0.014, py_pb - 0.014, py_pb - 0.002, wz_top - wh_w + 0.018, wz_top - 0.018, "chrome")
        mb.torus((wx_w, py_pb - 0.010, wz_top + 0.016), (0, 1, 0), 0.026, 0.008, "chrome", n_maj=14, n_min=6)
        mb.torus((wx_w, py_pb - 0.010, wz_top - wh_w - 0.012), (0, 1, 0), 0.022, 0.007, "chrome", n_maj=14, n_min=6)
    # 2) Heavy Mallet / Claw Hammer (centered oak handle + proud horizontal steel cross head!)
    mb.cyl(-1402.56, py_pb - 0.022, F1_TOP + 1.32, F1_TOP + 1.72, 0.013, "oak_floor", 10)
    mb.box(-1402.66, -1402.46, py_pb - 0.044, py_pb, F1_TOP + 1.70, F1_TOP + 1.78, "black_steel")
    # 3) Iconic Purdue Turfgrass Golf-Green Cup-Cutter / T-Handle Soil Core Probe!
    mb.cyl(-1402.28, py_pb - 0.020, F1_TOP + 1.24, F1_TOP + 1.80, 0.014, "stainless", 12)
    mb.cyl_ab((-1402.42, py_pb - 0.020, F1_TOP + 1.80), (-1402.14, py_pb - 0.020, F1_TOP + 1.80), 0.016, "mower_green", 12)
    mb.cyl(-1402.28, py_pb - 0.020, F1_TOP + 1.16, F1_TOP + 1.34, 0.048, "stainless", 16)
    # 4) Crossed Turf Edging / Pruning Shears (crossed steel blades + green grips!)
    mb.cyl_ab((-1402.04, py_pb - 0.018, F1_TOP + 1.30), (-1401.86, py_pb - 0.018, F1_TOP + 1.74), 0.013, "mower_green", 8)
    mb.cyl_ab((-1401.86, py_pb - 0.018, F1_TOP + 1.30), (-1402.04, py_pb - 0.018, F1_TOP + 1.74), 0.013, "stainless", 8)
    # 5) 2 Screwdrivers (red & yellow handles + chrome shafts!)
    for sdx, sdm in [(-1401.70, "tool_red"), (-1401.60, "safety_yellow")]:
        mb.cyl(sdx, py_pb - 0.016, F1_TOP + 1.62, F1_TOP + 1.78, 0.018, sdm, 12)
        mb.cyl(sdx, py_pb - 0.016, F1_TOP + 1.36, F1_TOP + 1.62, 0.006, "chrome", 8)
    # 6) Coiled Safety-Yellow Shop Air Hose hanging cleanly on peg hook!
    mb.cyl_ab((-1401.40, py_pb, F1_TOP + 1.68), (-1401.40, py_pb - 0.06, F1_TOP + 1.68), 0.012, "black_steel", 8)
    for hi_c in range(3):
        mb.torus((-1401.40, py_pb - 0.020 - hi_c * 0.024, F1_TOP + 1.54), (0, 1, 0), 0.135, 0.012, "safety_yellow", n_maj=22, n_min=8)

    # 2x 5-Drawer Rolling Red Mechanics Tool Chests (North-West wall & East shop wall!)
    add_rolling_tool_chest(mb, -1406.10, iy1 - 0.34, F1_TOP, facing="-Y")
    add_rolling_tool_chest(mb, sx_e - 0.34, 1622.65, F1_TOP, facing="-X")

    # 2x 4-Tier Industrial Pallet/Seed Racks along East Shop Demising Wall (North & South of shop door!)
    add_shop_pallet_rack(mb, sx_e - 0.92, sx_e - 0.04, 1623.60, 1626.60, F1_TOP, 2.55)
    add_shop_pallet_rack(mb, sx_e - 0.92, sx_e - 0.04, 1612.35, 1615.35, F1_TOP, 2.55)

    # Safety-Yellow Flammable / Turf Pesticide Storage Cabinet (North-West shop corner!)
    mb.box(sx_w + 0.06, sx_w + 1.18, iy1 - 0.62, iy1 - 0.04, F1_TOP, F1_TOP + 1.78, "safety_yellow")
    mb.box(sx_w + 0.10, sx_w + 0.60, iy1 - 0.64, iy1 - 0.62, F1_TOP + 0.08, F1_TOP + 1.70, "safety_yellow")
    mb.box(sx_w + 0.64, sx_w + 1.14, iy1 - 0.64, iy1 - 0.62, F1_TOP + 0.08, F1_TOP + 1.70, "safety_yellow")
    mb.box(sx_w + 0.55, sx_w + 0.59, iy1 - 0.67, iy1 - 0.64, F1_TOP + 0.88, F1_TOP + 1.06, "black_steel")
    mb.box(sx_w + 0.65, sx_w + 0.69, iy1 - 0.67, iy1 - 0.64, F1_TOP + 0.88, F1_TOP + 1.06, "black_steel")

    # Vertical Industrial Shop Air Compressor (South-West shop corner!)
    acx, acy = sx_w + 0.65, iy0 + 0.65
    for i in range(3):
        a = i * 2.0 * math.pi / 3.0
        mb.box(acx + 0.22 * math.cos(a) - 0.03, acx + 0.22 * math.cos(a) + 0.03,
               acy + 0.22 * math.sin(a) - 0.03, acy + 0.22 * math.sin(a) + 0.03, F1_TOP, F1_TOP + 0.14, "black_steel")
    mb.cyl(acx, acy, F1_TOP + 0.14, F1_TOP + 1.36, 0.26, "machine_blue", 16)
    mb.box(acx - 0.24, acx + 0.24, acy - 0.18, acy + 0.18, F1_TOP + 1.36, F1_TOP + 1.40, "black_steel")
    mb.cyl(acx - 0.10, acy, F1_TOP + 1.40, F1_TOP + 1.66, 0.10, "black_steel", 12)
    mb.cyl(acx + 0.12, acy, F1_TOP + 1.40, F1_TOP + 1.62, 0.09, "rtu_grey", 12)

    return mb.finalize()


# ---------------------------------------------------------------------------
# 5. RECESSED LED TROFFERS, SHOP HIGH-BAYS & RAY-INVISIBLE AREA LIGHTS
# ---------------------------------------------------------------------------
def build_interior_lights_and_fixtures(coll, root):
    mb = MeshBuilder("DANL_Lighting_Fixtures", coll, root)
    lights_meta = []  # (name, x, y, z, sx, sy, energy, color)

    def add_troffer(name, cx, cy, energy=110.0, sx=1.16, sy=0.56, lamp_mat="lamp_warm", col=(1.0, 0.96, 0.88)):
        mb.box(cx - 0.5 * sx - 0.03, cx + 0.5 * sx + 0.03, cy - 0.5 * sy - 0.03, cy + 0.5 * sy + 0.03,
               ACT_Z - 0.035, ACT_Z, "baseboard_white")
        mb.box(cx - 0.5 * sx, cx + 0.5 * sx, cy - 0.5 * sy, cy + 0.5 * sy,
               ACT_Z - 0.042, ACT_Z - 0.035, lamp_mat)
        lights_meta.append((name, cx, cy, ACT_Z - 0.06, sx, sy, energy, col))

    # Lobby & Central E-W Corridor
    add_troffer("Light_Lobby_S", -1386.25, 1614.50, energy=130.0)
    add_troffer("Light_Lobby_N", -1386.25, 1617.00, energy=130.0)
    add_troffer("Light_Corr_W", -1394.50, 1618.55, energy=95.0)
    add_troffer("Light_Corr_MidW", -1390.50, 1618.55, energy=95.0)
    add_troffer("Light_Corr_E", -1380.50, 1618.55, energy=95.0)

    # Men's & Women's ADA Restrooms
    add_troffer("Light_RR_Men", -1396.15, 1615.00, energy=85.0, sx=0.56, sy=1.16, lamp_mat="lamp_lab", col=(0.97, 0.98, 1.0))
    add_troffer("Light_RR_Women", -1393.45, 1615.00, energy=85.0, sx=0.56, sy=1.16, lamp_mat="lamp_lab", col=(0.97, 0.98, 1.0))

    # 3 Faculty / Staff Offices
    add_troffer("Light_Off1", -1390.55, 1614.80, energy=105.0)
    add_troffer("Light_Off2_W", -1387.00, 1623.20, energy=115.0)
    add_troffer("Light_Off2_E", -1384.80, 1623.20, energy=115.0)
    add_troffer("Light_Off3_W", -1381.80, 1614.80, energy=110.0)
    add_troffer("Light_Off3_E", -1379.20, 1614.80, energy=110.0)

    # MRTF Conference Room
    add_troffer("Light_Conf_W", -1381.60, 1623.30, energy=130.0)
    add_troffer("Light_Conf_E", -1379.20, 1623.30, energy=130.0)

    # Diagnostic & Soil Pathology Lab (bright crisp daylight-white 5000K lab troffers!)
    for ix_l, lx in enumerate((-1395.40, -1391.60)):
        for iy_l, ly in enumerate((1621.40, 1624.80)):
            add_troffer(f"Light_Lab_{ix_l}_{iy_l}", lx, ly, energy=140.0, lamp_mat="lamp_lab", col=(0.95, 0.98, 1.0))

    # East 70-Seat Extension Classroom (3 x 3 bright recessed troffer grid!)
    for ix_c, lx in enumerate((-1375.00, -1371.30, -1367.60)):
        for iy_c, ly in enumerate((1615.20, 1619.50, 1623.80)):
            add_troffer(f"Light_Class_{ix_c}_{iy_c}", lx, ly, energy=145.0)

    # West High-Bay Mower Shop: 6 Suspended Linear LED High-Bays hung cleanly into sloped roof underside (0 floating!)
    z_hb = 3.850
    for ix_s, lx in enumerate((-1405.80, -1402.80, -1399.80)):
        for iy_s, ly in enumerate((1615.80, 1623.16)):
            z_roof_in = z_roof_at(ly) - ROOF_THICK + 0.02
            mb.box(lx - 0.72, lx + 0.72, ly - 0.16, ly + 0.16, z_hb, z_hb + 0.065, "baseboard_white")
            mb.box(lx - 0.68, lx + 0.68, ly - 0.13, ly + 0.13, z_hb - 0.014, z_hb, "lamp_lab")
            for rx_off in (-0.52, 0.52):
                mb.cyl(lx + rx_off, ly, z_hb + 0.065, z_roof_in, 0.012, "stainless", 8)
            lights_meta.append((f"Light_Shop_{ix_s}_{iy_s}", lx, ly, z_hb - 0.04, 1.36, 0.26, 280.0, (0.96, 0.98, 1.0)))

    obj_fix = mb.finalize()

    # Create ray-invisible native Cycles AREA lights (visible_camera=visible_glossy=visible_transmission=False!)
    for lname, lx, ly, lz, sx, sy, energy, col in lights_meta:
        ldata = bpy.data.lights.new(name=f"{lname}_Data", type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.color = col
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        lobj.location = (lx, ly, lz)
        lobj.rotation_euler = (0.0, 0.0, 0.0)  # points straight down -Z
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    return obj_fix


# ---------------------------------------------------------------------------
# MAIN BUILD ENTRY POINT
# ---------------------------------------------------------------------------
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)

    build_materials()
    build_exterior_shell(coll, root)
    build_interior_structure_and_trusses(coll, root)
    build_lobby_offices_classroom_restrooms(coll, root)
    build_diagnostic_lab_and_mower_shop(coll, root)
    build_interior_lights_and_fixtures(coll, root)

    # Assert 100% portable packed RGBA textures (//textures/<name>.png on BOTH img & packed_files!)
    for img in bpy.data.images:
        assert img.packed_file is not None, f"Unpacked image: {img.name}"
        assert img.filepath.startswith("//textures/"), f"Non-portable filepath: {img.filepath}"
        for pf in img.packed_files:
            pf.filepath = img.filepath

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=ASSET_PATH, compress=True)

    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]
    total_polys = sum(len(o.data.polygons) for o in meshes)
    print(f"[DANL_R01] Saved {ASSET_PATH}")
    print(f"[DANL_R01] Scene={scene.name} Coll={coll.name} Root={root.name}")
    print(f"[DANL_R01] Meshes={len(meshes)} Lights={len(lights)} Polys={total_polys} "
          f"Mats={len(bpy.data.materials)} Images={len(bpy.data.images)}")


if __name__ == "__main__":
    build_all()
