#!/usr/bin/env python3
"""
Second-pass high-detail builder for R146 Herrick Laboratories / Herrick Acoustics
(massing_herrick_laboratories_2138103, Purdue Building #1077, FID 246,
140 S. Martin Jischke Drive, West Lafayette, IN 47907-2031).

Preserves exact campus world-space identity placement (FID 246 footprint,
X in [-651.76, -573.48], Y in [-536.24, -452.49], Z >= 0.000 m), scene name
'Building_massing_herrick_laboratories_2138103', collection
'Asset_massing_herrick_laboratories_2138103', and single root empty
'AssetRoot_massing_herrick_laboratories_2138103' at (0, 0, 0).

Architecture calibrated to S01-S14 primary sources & 2018 Indiana QL2 LiDAR:
  - Mass A1: 1919 Historic Horse Barn E-W true 2-slope gambrel headhouse
    (ridge Y=-493.08, H=10.48 m), central North jerkinhead hay-hood w/
    4-light segmental-arched window, 4 shed dormers (2N+2S), central
    louvered bell-cast cupola & finial spire, bracketed E/W gable hoods,
    and 1958 6-pier cast-stone "HERRICK LABORATORIES" portico w/ planters.
  - Mass A2: 1919 Barn N-S cruciform gambrel stem (ridge X=-613.85, H=10.59 m)
    with 2 East attic vent dormers.
  - Mass D_W & D_E: 1957 West (Thermal/HVAC) & East (Acoustics/Vibration)
    courtyard wings (H=5.36 m, parapet coping 5.50 m), continuous recessed
    cast-stone W-1957 2x2 ribbon windows (East Bay 1 brick-infilled per S05B),
    twin open-air 3-bay cast-stone courtyard colonnades w/ planters & doors,
    stepped-down brick hyphens (3.88 m), West parapet duct + 5 roof fans +
    2 SW condensers, East 7.26 m louvered penthouse + 2 RTUs + East red-shingle
    gabled vestibule.
  - Mass B1 & B2: 1919 SW & SE 1-story 4.7-deg outward-sloping EPDM wings w/
    cut-through 2x3-pane gabled glass skylights & SW segmental-arched openings.
  - Mass C: 1974 2-story windowless South Reverberation Block (H=6.995 m) w/
    West acoustic loading door & rooftop mechanical curbs.
  - Complete walkable furnished 2-story interior (0 basement per 2026 BEP):
    1F Barn Reception Lobby & Heritage Gallery + grounded walnut-steel feature
    staircase, Faculty Offices, Seminar Conference Room, Men's & Women's ADA
    Restrooms, West Wing Psychrometric/Calorimeter Thermal Labs w/ exposed steel
    bar joists, East Wing Hemi-Anechoic 3D Fiberglass-Wedge Chamber + Control
    Room + Vibration/Modal Lab, SW Skylit Machine Shop, SE Skylit Chiller Lab,
    South High-Bay Concrete Reverberation Chamber w/ acoustic vault door,
    6 suspended diffusers & dodecahedron source, and 2F Vaulted Gambrel Hay-Loft
    Collaboration Lounge & 11 Graduate Student Offices.
"""

import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

ASSET_ID = "massing_herrick_laboratories_2138103"
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# ---------------------------------------------------------------------------
# EXACT ORTHOGONAL ZONE CONSTANTS (Campus World Coordinates, Z >= 0.000 m)
# ---------------------------------------------------------------------------
# Mass D_W: 1957 West Wing (Thermal / HVAC Labs)
DW_X0, DW_X1 = -651.75, -633.30
DW_Y0, DW_Y1 = -489.56, -452.95
DW_H_ROOF = 5.28
DW_H_PARA = 5.36
DW_H_COPE = 5.50

# Mass D_E: 1957 East Wing (Acoustics / Vibration Labs)
DE_X0, DE_X1 = -595.82, -577.20
DE_Y0, DE_Y1 = -489.55, -452.90
DE_H_ROOF = 5.28
DE_H_PARA = 5.36
DE_H_COPE = 5.50

# Hyphen Connectors (stepped-down 1957/58 brick links)
HW_X0, HW_X1 = -633.30, -629.75
HW_Y0, HW_Y1 = -489.56, -486.30
HW_H_PARA = 3.88

HE_X0, HE_X1 = -599.13, -595.82
HE_Y0, HE_Y1 = -489.55, -486.18
HE_H_PARA = 3.87

# Mass A1: 1919 Historic Barn E-W Gambrel Headhouse
A1_X0, A1_X1 = -629.75, -599.13
A1_Y0, A1_Y1 = -500.05, -484.85
A1_RIDGE_Y = -493.08
A1_EAVE_N = -486.15
A1_EAVE_S = -500.05
A1_KNUCKLE_N = -489.65
A1_KNUCKLE_S = -496.55
A1_Z_EAVE = 5.35
A1_Z_KNUCKLE = 8.95
A1_Z_RIDGE = 10.48

# Mass A2: 1919 Historic Barn N-S Gambrel Stem (matched ridge/knuckle/eave Z for exact 45-deg watertight valley miter!)
A2_X0, A2_X1 = -621.45, -606.25
A2_Y0, A2_Y1 = -524.91, -500.05
A2_RIDGE_X = -613.85
A2_KNUCKLE_W = -617.70
A2_KNUCKLE_E = -610.00
A2_Z_EAVE = 5.35
A2_Z_KNUCKLE = 8.95
A2_Z_RIDGE = 10.48

# Mass B1 (SW) & B2 (SE): 1919 1-Story Outward-Sloping Skylit Wings
B1_X0, B1_X1 = -632.98, -621.45
B1_Y0, B1_Y1 = -520.12, -498.15
B1_Z_E, B1_Z_W = 4.32, 3.50

B2_X0, B2_X1 = -606.25, -596.20
B2_Y0, B2_Y1 = -520.25, -498.39
B2_Z_W, B2_Z_E = 4.33, 3.51

# Mass C: 1974 2-Story Windowless South Reverberation Block
C_X0, C_X1 = -629.85, -611.20
C_Y0, C_Y1 = -536.23, -524.91
C_H_ROOF = 6.94
C_H_PARA = 7.04
C_H_COPE = 7.16

# Vertical Interior Datum
F1_SLAB_TOP = 0.08
F1_CEIL_BOT = 3.50
F2_SLAB_TOP = 3.85
WALL_EXT_W = 0.34   # 1957 wings & hyphens
WALL_EXT_B = 0.36   # 1919 barn & B1/B2
WALL_EXT_C = 0.42   # 1974 concrete reverberation block
WALL_INT = 0.14

# Exact Gambrel Roof Profile Functions
def z_gambrel_a1(y):
    """Return exterior top Z of Mass A1 E-W gambrel roof at campus Y."""
    if y >= A1_KNUCKLE_N:
        t = (y - A1_EAVE_N) / (A1_KNUCKLE_N - A1_EAVE_N)
        return A1_Z_EAVE + t * (A1_Z_KNUCKLE - A1_Z_EAVE)
    elif y >= A1_RIDGE_Y:
        t = (y - A1_KNUCKLE_N) / (A1_RIDGE_Y - A1_KNUCKLE_N)
        return A1_Z_KNUCKLE + t * (A1_Z_RIDGE - A1_Z_KNUCKLE)
    elif y >= A1_KNUCKLE_S:
        t = (A1_RIDGE_Y - y) / (A1_RIDGE_Y - A1_KNUCKLE_S)
        return A1_Z_RIDGE + t * (A1_Z_KNUCKLE - A1_Z_RIDGE)
    else:
        t = (A1_KNUCKLE_S - y) / (A1_KNUCKLE_S - A1_EAVE_S)
        return A1_Z_KNUCKLE + t * (A1_Z_EAVE - A1_Z_KNUCKLE)

def z_gambrel_a2(x):
    """Return exterior top Z of Mass A2 N-S gambrel roof at campus X."""
    if x <= A2_KNUCKLE_W:
        t = (x - A2_X0) / (A2_KNUCKLE_W - A2_X0)
        return A2_Z_EAVE + t * (A2_Z_KNUCKLE - A2_Z_EAVE)
    elif x <= A2_RIDGE_X:
        t = (x - A2_KNUCKLE_W) / (A2_RIDGE_X - A2_KNUCKLE_W)
        return A2_Z_KNUCKLE + t * (A2_Z_RIDGE - A2_Z_KNUCKLE)
    elif x <= A2_KNUCKLE_E:
        t = (x - A2_RIDGE_X) / (A2_KNUCKLE_E - A2_RIDGE_X)
        return A2_Z_RIDGE + t * (A2_Z_KNUCKLE - A2_Z_RIDGE)
    else:
        t = (x - A2_KNUCKLE_E) / (A2_X1 - A2_KNUCKLE_E)
        return A2_Z_KNUCKLE + t * (A2_Z_EAVE - A2_Z_KNUCKLE)

def z_b1_roof(x):
    """Outward-sloping West roof of Mass B1."""
    t = (B1_X1 - x) / (B1_X1 - B1_X0)
    return B1_Z_E + t * (B1_Z_W - B1_Z_E)

def z_b2_roof(x):
    """Outward-sloping East roof of Mass B2."""
    t = (x - B2_X0) / (B2_X1 - B2_X0)
    return B2_Z_W + t * (B2_Z_E - B2_Z_W)


# ---------------------------------------------------------------------------
# PACKED RGBA TEXTURE GENERATORS (Portable //textures/... paths, 0 host paths)
# ---------------------------------------------------------------------------
TEXTURES = {}

def pack_rgba_image(name, arr_rgba, is_non_color=False):
    """Create a Blender Image from float32/uint8 (H, W, 4) array, encode lossless PNG, pack with portable //textures/ path."""
    import tempfile
    h, w, _ = arr_rgba.shape
    if arr_rgba.dtype == np.uint8:
        arr = arr_rgba.astype(np.float32) / 255.0
    else:
        arr = np.clip(arr_rgba.astype(np.float32), 0.0, 1.0)
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(arr.ravel())
    img.update()
    img.file_format = "PNG"
    with tempfile.TemporaryDirectory() as td:
        tmp_png = os.path.join(td, f"{name}.png")
        img.filepath_raw = tmp_png
        img.save()
        img.pack()
    img.colorspace_settings.name = "Non-Color" if is_non_color else "sRGB"
    img.filepath_raw = f"//textures/{name}.png"
    if img.packed_files:
        img.packed_files[0].filepath = f"//textures/{name}.png"
    TEXTURES[name] = img
    return img

def _hash2(ix, iy, seed=0):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0x7FFFFFFF
    n = (n ^ (n >> 13)) * 1274126177
    n = (n ^ (n >> 16)) & 0x7FFFFFFF
    return (n % 10000) / 10000.0

def generate_brick_textures(prefix, base_rgb, mortar_rgb, dark_var=0.22, warm_var=0.14, seed=11):
    """Running-bond brick albedo + bump (512x512, seamless modulo tile)."""
    W, H = 512, 512
    cols, rows = 8, 16
    cw, rh = W // cols, H // rows
    yy, xx = np.mgrid[0:H, 0:W]
    row = (yy // rh) % rows
    ry = yy % rh
    shift = (row % 2) * (cw // 2)
    sx = (xx + shift) % W
    col = (sx // cw) % cols
    rx = sx % cw

    mortar = (ry < 2) | (rx < 2) | (ry >= rh - 1)
    rng = np.random.default_rng(seed)
    cell_var = rng.uniform(-1.0, 1.0, size=(rows, cols))
    cell_warm = rng.uniform(-1.0, 1.0, size=(rows, cols))
    fine = rng.normal(0.0, 0.025, size=(H, W))

    v = cell_var[row, col]
    w_var = cell_warm[row, col]
    r = base_rgb[0] * (1.0 + v * dark_var + w_var * warm_var) + fine
    g = base_rgb[1] * (1.0 + v * dark_var - w_var * warm_var * 0.4) + fine * 0.7
    b = base_rgb[2] * (1.0 + v * dark_var * 0.8) + fine * 0.5

    # Subtle edge darkening near mortar
    edge = np.minimum(np.minimum(ry, rh - 1 - ry), np.minimum(rx, cw - 1 - rx))
    bevel = np.clip((edge - 1.5) / 3.0, 0.0, 1.0)

    alb = np.ones((H, W, 4), dtype=np.float32)
    alb[..., 0] = np.where(mortar, mortar_rgb[0] + fine * 0.4, r * (0.90 + 0.10 * bevel))
    alb[..., 1] = np.where(mortar, mortar_rgb[1] + fine * 0.4, g * (0.90 + 0.10 * bevel))
    alb[..., 2] = np.where(mortar, mortar_rgb[2] + fine * 0.4, b * (0.90 + 0.10 * bevel))

    bump = np.ones((H, W, 4), dtype=np.float32)
    hval = np.where(mortar, 0.18 + fine * 0.5, 0.65 + 0.25 * bevel + v * 0.06 + fine * 1.4)
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.clip(hval, 0.0, 1.0)

    pack_rgba_image(f"{prefix}_albedo", alb, is_non_color=False)
    pack_rgba_image(f"{prefix}_bump", bump, is_non_color=True)

def generate_shingle_textures():
    """Seamless russet-brown architectural asphalt shingles (strictly modulo width, 0 seam lines)."""
    W, H = 512, 512
    courses = 16
    ch = H // courses
    tabs = 8
    tw = W // tabs
    yy, xx = np.mgrid[0:H, 0:W]
    cidx = yy // ch
    cy = yy % ch
    shift = ((cidx * 3) % tabs) * (tw // 2)
    sx = (xx + shift) % W
    tidx = sx // tw
    tx = sx % tw

    rng = np.random.default_rng(77)
    tab_tone = rng.uniform(-0.14, 0.14, size=(courses, tabs))
    granule = rng.normal(0.0, 0.032, size=(H, W))

    # Shadow line at bottom of each course + narrow tab cutouts
    course_shadow = cy < 3
    tab_gap = (tx < 2) & (cy < int(ch * 0.68))
    grad = (cy / float(ch)) * 0.16 - 0.08
    tone = tab_tone[cidx, tidx]

    # Russet-brown heritage barn shingle sRGB ~(0.34, 0.17, 0.12)
    base = np.array([0.34, 0.17, 0.12], dtype=np.float32)
    alb = np.ones((H, W, 4), dtype=np.float32)
    for k in range(3):
        c = base[k] * (1.0 + tone + grad) + granule
        c = np.where(course_shadow, c * 0.42, c)
        c = np.where(tab_gap, c * 0.35, c)
        alb[..., k] = np.clip(c, 0.03, 0.95)

    bump = np.ones((H, W, 4), dtype=np.float32)
    hv = 0.55 + (cy / float(ch)) * 0.28 + granule * 1.6
    hv = np.where(course_shadow, 0.12, hv)
    hv = np.where(tab_gap, 0.10, hv)
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.clip(hv, 0.0, 1.0)

    pack_rgba_image("herl_shingle_albedo", alb, is_non_color=False)
    pack_rgba_image("herl_shingle_bump", bump, is_non_color=True)

def generate_wood_plank_textures(name, base_srgb, grain_dark=0.16, planks=8, seed=31):
    """Straight-grain architectural oak/walnut plank albedo + bump (0 TEX_WAVE artifacts!)."""
    W, H = 512, 512
    pw = W // planks
    yy, xx = np.mgrid[0:H, 0:W]
    pidx = (xx // pw) % planks
    px = xx % pw

    rng = np.random.default_rng(seed)
    p_tone = rng.uniform(-0.11, 0.11, size=planks)
    # Fine longitudinal grain streaks
    streak = np.zeros((H, W), dtype=np.float32)
    for f, amp in [(3, 0.35), (7, 0.28), (15, 0.20), (31, 0.12)]:
        ph = rng.uniform(0, 6.28, size=planks)[pidx]
        streak += amp * np.sin((px / float(pw)) * f * 2.0 * np.pi + ph + 0.18 * np.sin(yy * 0.025 + ph))
    fine = rng.normal(0.0, 0.015, size=(H, W))
    seam = (px < 2) | ((yy % 256 < 2) & ((pidx % 2) == 0)) | (((yy + 128) % 256 < 2) & ((pidx % 2) == 1))

    alb = np.ones((H, W, 4), dtype=np.float32)
    for k in range(3):
        c = base_srgb[k] * (1.0 + p_tone[pidx] + streak * grain_dark) + fine
        c = np.where(seam, c * 0.45, c)
        alb[..., k] = np.clip(c, 0.02, 0.95)

    bump = np.ones((H, W, 4), dtype=np.float32)
    hv = 0.62 + streak * 0.12 + fine * 1.2
    hv = np.where(seam, 0.15, hv)
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.clip(hv, 0.0, 1.0)

    pack_rgba_image(f"{name}_albedo", alb, is_non_color=False)
    pack_rgba_image(f"{name}_bump", bump, is_non_color=True)

def generate_cmu_and_concrete_textures():
    """Painted white CMU concrete block (pbuildings:575) + board-formed concrete (pbuildings:576) + subway tile + terrazzo."""
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(91)

    # 1. White painted CMU block (1957 lab walls)
    cw, rh = 128, 64
    row = yy // rh
    ry = yy % rh
    sx = (xx + (row % 2) * (cw // 2)) % W
    rx = sx % cw
    joint = (ry < 3) | (rx < 3)
    grit = rng.normal(0.0, 0.018, size=(H, W))
    alb = np.ones((H, W, 4), dtype=np.float32)
    v = np.where(joint, 0.72 + grit * 0.5, 0.87 + grit)
    alb[..., 0] = np.clip(v, 0.5, 0.96)
    alb[..., 1] = np.clip(v * 0.995, 0.5, 0.96)
    alb[..., 2] = np.clip(v * 0.975, 0.5, 0.95)
    bump = np.ones((H, W, 4), dtype=np.float32)
    hv = np.where(joint, 0.18, 0.68 + grit * 3.0)
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.clip(hv, 0.0, 1.0)
    pack_rgba_image("herl_cmu_albedo", alb, False)
    pack_rgba_image("herl_cmu_bump", bump, True)

    # 2. Board-formed acoustic concrete (1974 Reverberation Chamber)
    bh = 32
    brow = yy // bh
    by = yy % bh
    btone = rng.uniform(-0.045, 0.045, size=H // bh)[brow]
    cnoise = rng.normal(0.0, 0.024, size=(H, W))
    seam = by < 2
    # Form-tie dimples every 128 px
    tie = (((xx % 128) - 64) ** 2 + ((yy % 128) - 64) ** 2) < 16
    alb = np.ones((H, W, 4), dtype=np.float32)
    cv = 0.57 + btone + cnoise
    cv = np.where(seam, cv * 0.78, cv)
    cv = np.where(tie, cv * 0.62, cv)
    alb[..., 0] = np.clip(cv * 1.01, 0.1, 0.9)
    alb[..., 1] = np.clip(cv * 1.00, 0.1, 0.9)
    alb[..., 2] = np.clip(cv * 0.96, 0.1, 0.9)
    bump = np.ones((H, W, 4), dtype=np.float32)
    bhv = np.where(tie, 0.12, np.where(seam, 0.28, 0.62 + btone + cnoise * 2.0))
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.clip(bhv, 0.0, 1.0)
    pack_rgba_image("herl_concrete_albedo", alb, False)
    pack_rgba_image("herl_concrete_bump", bump, True)

    # 3. White ceramic subway tile (ADA restrooms)
    tw, th = 64, 32
    trow = yy // th
    try_ = yy % th
    tsx = (xx + (trow % 2) * (tw // 2)) % W
    trx = tsx % tw
    grout = (try_ < 2) | (trx < 2)
    tvar = rng.uniform(-0.015, 0.015, size=(H // th, W // tw))[trow, tsx // tw]
    alb = np.ones((H, W, 4), dtype=np.float32)
    tv = np.where(grout, 0.68, 0.91 + tvar)
    alb[..., 0] = tv
    alb[..., 1] = tv * 0.995
    alb[..., 2] = tv * 0.985
    bump = np.ones((H, W, 4), dtype=np.float32)
    bump[..., 0] = bump[..., 1] = bump[..., 2] = np.where(grout, 0.15, 0.80)
    pack_rgba_image("herl_subway_albedo", alb, False)
    pack_rgba_image("herl_subway_bump", bump, True)

    # 4. Terrazzo & Lab Epoxy Specks
    alb = np.ones((H, W, 4), dtype=np.float32)
    base = np.full((H, W, 3), [0.76, 0.74, 0.70], dtype=np.float32)
    for _ in range(1800):
        cx, cy = int(rng.integers(0, W)), int(rng.integers(0, H))
        rad = int(rng.integers(2, 6))
        col = rng.choice([[0.32, 0.31, 0.30], [0.58, 0.54, 0.48], [0.88, 0.86, 0.82], [0.22, 0.22, 0.24]])
        y0, y1 = max(0, cy - rad), min(H, cy + rad + 1)
        x0, x1 = max(0, cx - rad), min(W, cx + rad + 1)
        base[y0:y1, x0:x1] = col
    # Brass divider strip grid
    div = (xx < 3) | (yy < 3)
    base[div] = [0.68, 0.55, 0.30]
    alb[..., :3] = base
    pack_rgba_image("herl_terrazzo_albedo", alb, False)

# ---------------------------------------------------------------------------
# CRISP BITMAP FONT & GRAPHICS RENDERER FOR SIGNAGE, SCREENS & GALLERY ART
# ---------------------------------------------------------------------------
FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10111","10001","10001","01110"],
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
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ":": ["00000","01100","01100","00000","01100","01100","00000"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "&": ["01100","10010","10100","01000","10101","10010","01101"],
}

def draw_text_topdown(img_td, text, cx, cy, scale, color):
    """Draw centered uppercase bitmap text into top-down RGBA array (y=0 at top)."""
    H, W, _ = img_td.shape
    text = text.upper()
    total_w = len(text) * 6 * scale - scale
    x0 = int(cx - total_w // 2)
    y0 = int(cy - (7 * scale) // 2)
    for idx, ch in enumerate(text):
        g = FONT_5X7.get(ch, FONT_5X7[" "])
        gx = x0 + idx * 6 * scale
        for r in range(7):
            for c in range(5):
                if g[r][c] == "1":
                    px0 = max(0, gx + c * scale)
                    px1 = min(W, gx + (c + 1) * scale)
                    py0 = max(0, y0 + r * scale)
                    py1 = min(H, y0 + (r + 1) * scale)
                    if px1 > px0 and py1 > py0:
                        img_td[py0:py1, px0:px1, :3] = color

def pack_topdown_graphic(name, img_td):
    """Flip top-down graphic to Blender bottom-up UV space (u=0..1 left-to-right, v=0..1 bottom-to-top)."""
    return pack_rgba_image(name, img_td[::-1, :, :].copy(), is_non_color=False)

def generate_signage_and_displays():
    # 1. Lobby Brushed-Bronze Crest Plaque ("RAY W. HERRICK LABORATORIES / PURDUE UNIVERSITY / EST. 1958")
    W, H = 1024, 384
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.09, 0.08, 0.075]
    img[14:H-14, 14:W-14, :3] = [0.68, 0.53, 0.25]
    img[22:H-22, 22:W-22, :3] = [0.10, 0.095, 0.09]
    draw_text_topdown(img, "RAY W. HERRICK LABORATORIES", W//2, 118, 5, [0.85, 0.70, 0.36])
    draw_text_topdown(img, "PURDUE MECHANICAL ENGINEERING", W//2, 206, 3, [0.88, 0.85, 0.78])
    draw_text_topdown(img, "ACOUSTICS - VIBRATION - HVAC - EST. 1958", W//2, 286, 3, [0.76, 0.63, 0.34])
    pack_topdown_graphic("herl_lobby_crest", img)

    # 2. 1919 Historic Horse Barn Heritage Canvas (architectural elevation illustration)
    W, H = 768, 512
    img = np.ones((H, W, 4), dtype=np.float32)
    # Warm archival sepia sky & ground gradient
    yy = np.linspace(0.0, 1.0, H)[:, None]
    img[..., 0] = 0.88 - 0.14 * yy
    img[..., 1] = 0.83 - 0.16 * yy
    img[..., 2] = 0.72 - 0.18 * yy
    # Historic gambrel silhouette
    img[320:435, 160:608, :3] = [0.42, 0.24, 0.18]
    # Gambrel roof trapezoid
    for r in range(180, 320):
        t = (r - 180) / 140.0
        half = int(95 + 140 * (t ** 0.72))
        img[r, W//2-half:W//2+half, :3] = [0.28, 0.15, 0.12]
    # Cupola
    img[125:185, W//2-28:W//2+28, :3] = [0.20, 0.16, 0.14]
    img[95:125, W//2-34:W//2+34, :3] = [0.30, 0.16, 0.13]
    # Portico & grass
    img[435:H, :, :3] = [0.42, 0.44, 0.34]
    img[365:435, W//2-110:W//2+110, :3] = [0.78, 0.74, 0.65]
    img[375:435, W//2-98:W//2+98, :3] = [0.30, 0.22, 0.19]
    draw_text_topdown(img, "PURDUE HORSE BARN 1919 - HERRICK LAB 1958", W//2, 474, 2, [0.95, 0.92, 0.84])
    pack_topdown_graphic("herl_heritage_art", img)

    # 3. Acoustic Spectrum DAQ Display (Control Room & Conference Screen)
    W, H = 768, 448
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.05, 0.08, 0.12]
    # Grid lines
    img[64:384:40, 48:720, :3] = [0.12, 0.19, 0.26]
    img[64:384, 48:720:64, :3] = [0.12, 0.19, 0.26]
    # FFT spectrum curve (bright cyan + amber harmonic peaks)
    xs = np.arange(48, 720)
    t = (xs - 48) / 672.0
    spec = (0.25 + 0.45 * np.exp(-((t - 0.22) / 0.04) ** 2)
            + 0.35 * np.exp(-((t - 0.48) / 0.03) ** 2)
            + 0.28 * np.exp(-((t - 0.74) / 0.05) ** 2)
            + 0.06 * np.sin(t * 42.0))
    for i, x in enumerate(xs):
        y_top = int(376 - spec[i] * 280)
        img[max(64, y_top):376, x, :3] = [0.10, 0.45, 0.62]
        img[max(64, y_top-3):min(378, y_top+3), x, :3] = [0.22, 0.88, 0.98]
        y_ref = int(376 - (0.18 + 0.22 * np.exp(-((t[i]-0.48)/0.07)**2)) * 260)
        img[max(64, y_ref-2):min(378, y_ref+2), x, :3] = [0.95, 0.72, 0.18]
    draw_text_topdown(img, "HERRICK ACOUSTICS - REAL-TIME FFT SPL DB", W//2, 30, 2, [0.90, 0.95, 1.0])
    draw_text_topdown(img, "20 HZ      200 HZ     1 KHZ     5 KHZ    20 KHZ", W//2, 414, 2, [0.68, 0.78, 0.88])
    pack_topdown_graphic("herl_spectrum_screen", img)

    # 4. HVAC / Psychrometric Telemetry Display (West Wing Labs)
    W, H = 768, 448
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.06, 0.09, 0.08]
    img[64:384:40, 48:720, :3] = [0.13, 0.21, 0.18]
    img[64:384, 48:720:64, :3] = [0.13, 0.21, 0.18]
    for i, x in enumerate(xs):
        y1 = int(280 - 95 * np.sin(t[i] * 5.0) - 40 * t[i])
        y2 = int(210 + 70 * np.cos(t[i] * 4.2))
        img[max(64, y1-3):min(378, y1+3), x, :3] = [0.95, 0.35, 0.22]
        img[max(64, y2-3):min(378, y2+3), x, :3] = [0.25, 0.78, 0.96]
    draw_text_topdown(img, "PSYCHROMETRIC CHAMBER - COP 4.18 / 21.4 C", W//2, 30, 2, [0.92, 0.96, 0.92])
    draw_text_topdown(img, "SUPPLY TEMP   CHILLED LOOP   RH 48.2 PCT", W//2, 414, 2, [0.72, 0.86, 0.78])
    pack_topdown_graphic("herl_hvac_screen", img)

    # 5. Engineering Whiteboard (Conference Room & 2F Loft Lounge)
    W, H = 768, 448
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.93, 0.94, 0.95]
    draw_text_topdown(img, "SABINE REVERBERATION: T60 = 0.161 V / A", W//2, 68, 2, [0.10, 0.22, 0.56])
    draw_text_topdown(img, "ANECHOIC CUTOFF F0 = 80 HZ  WEDGE L = 0.9M", W//2, 138, 2, [0.14, 0.42, 0.18])
    # Sketch sine wave & block diagram
    for i, x in enumerate(xs):
        y = int(280 + 48 * np.sin(t[i] * 14.0) * np.exp(-t[i] * 1.6))
        img[y-2:y+2, x, :3] = [0.75, 0.16, 0.14]
    draw_text_topdown(img, "HERL THERMAL + ACOUSTIC TEST SCHEDULE", W//2, 392, 2, [0.18, 0.18, 0.22])
    pack_topdown_graphic("herl_whiteboard", img)

    # 6. ADA Restroom Plaques (MEN & WOMEN) + Reverberation Chamber Safety Sign
    for tag, label in [("herl_ada_men", "MEN"), ("herl_ada_women", "WOMEN")]:
        W, H = 384, 384
        img = np.ones((H, W, 4), dtype=np.float32)
        img[..., :3] = [0.09, 0.16, 0.26]
        img[12:H-12, 12:W-12, :3] = [0.85, 0.87, 0.90]
        img[20:H-20, 20:W-20, :3] = [0.09, 0.16, 0.26]
        # Crisp white pictogram head & torso
        yy, xx = np.mgrid[0:H, 0:W]
        head = ((xx - W//2)**2 + (yy - 108)**2) < 26**2
        img[head, :3] = [0.95, 0.96, 0.98]
        if label == "MEN":
            img[144:228, W//2-28:W//2+28, :3] = [0.95, 0.96, 0.98]
        else:
            for r in range(144, 228):
                hw = int(16 + (r - 144) * 0.36)
                img[r, W//2-hw:W//2+hw, :3] = [0.95, 0.96, 0.98]
        draw_text_topdown(img, label, W//2, 296, 6, [0.96, 0.97, 0.99])
        pack_topdown_graphic(tag, img)

    # 7. Reverberation Chamber Warning Plaque
    W, H = 512, 256
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.86, 0.68, 0.12]
    img[12:H-12, 12:W-12, :3] = [0.10, 0.10, 0.11]
    img[22:102, 22:W-22, :3] = [0.88, 0.70, 0.12]
    draw_text_topdown(img, "CAUTION", W//2, 62, 6, [0.08, 0.08, 0.09])
    draw_text_topdown(img, "REVERBERATION CHAMBER", W//2, 152, 3, [0.95, 0.95, 0.96])
    draw_text_topdown(img, "HIGH SPL - HEARING PROTECTION", W//2, 206, 2, [0.92, 0.76, 0.20])
    pack_topdown_graphic("herl_reverb_sign", img)

    # 8. SE Exterior Mechanical Utility Plaque (S06)
    W, H = 512, 256
    img = np.ones((H, W, 4), dtype=np.float32)
    img[..., :3] = [0.90, 0.90, 0.89]
    img[10:H-10, 10:W-10, :3] = [0.22, 0.24, 0.26]
    img[18:H-18, 18:W-18, :3] = [0.92, 0.92, 0.91]
    draw_text_topdown(img, "PURDUE UNIVERSITY", W//2, 72, 3, [0.12, 0.13, 0.15])
    draw_text_topdown(img, "HERL BLDG 1077", W//2, 134, 4, [0.12, 0.13, 0.15])
    draw_text_topdown(img, "ACOUSTIC LAB SERVICE", W//2, 198, 2, [0.22, 0.24, 0.26])
    pack_topdown_graphic("herl_ext_plaque", img)


# ---------------------------------------------------------------------------
# LINEAR-RGB PBR MATERIAL LIBRARY (0 TEX_WAVE, 0 flat 2-node, 0 Object TexBrick)
# ---------------------------------------------------------------------------
MATS = {}

def _srgb_to_lin(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)

def make_tex_mat(name, alb_img, bump_img=None, rough=0.78, metal=0.0, uv_scale=(1.0, 1.0),
                 bump_str=0.22, tint=(1.0, 1.0, 1.0), emission=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = alb_img
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])

    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(tex.outputs["Color"], mix.inputs["A"])
        col_out = mix.outputs["Result"]
    else:
        col_out = tex.outputs["Color"]

    nt.links.new(col_out, bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(col_out, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission

    if bump_img is not None:
        btex = nt.nodes.new("ShaderNodeTexImage")
        btex.image = bump_img
        nt.links.new(mp.outputs["Vector"], btex.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(btex.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # Slight roughness micro-variation using noise (guarantees rich PBR response)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = max(0.04, rough - 0.07)
    mr.inputs["To Max"].default_value = min(0.98, rough + 0.07)
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    MATS[name] = m
    return m

def make_pbr_mat(name, srgb_col, rough=0.55, metal=0.0, noise_scale=12.0, col_var=0.045,
                 bump_str=0.06, coat=0.0, emission_srgb=None, emission_str=0.0):
    """Non-flat multi-node procedural PBR material using true linear RGB."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    lin = _srgb_to_lin(srgb_col)
    m.diffuse_color = (*lin, 1.0)
    c_lo = tuple(max(0.002, v * (1.0 - col_var)) for v in lin)
    c_hi = tuple(min(0.98, v * (1.0 + col_var)) for v in lin)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*c_lo, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*c_hi, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.2
    mr.inputs["From Max"].default_value = 0.8
    mr.inputs["To Min"].default_value = max(0.03, rough - 0.06)
    mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.006
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    if emission_srgb is not None and emission_str > 0.0:
        elin = _srgb_to_lin(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (*elin, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str

    MATS[name] = m
    return m

def make_arch_glass(name, tint_srgb=(0.86, 0.93, 0.95), rough=0.03, frosted=False):
    """Non-TIR architectural glass (Transparent + Fresnel Glossy mix so interiors glow cleanly)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.24 if not frosted else 0.42

    lin = _srgb_to_lin(tint_srgb)
    trans.inputs["Color"].default_value = (*lin, 1.0)
    gloss.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = rough if not frosted else 0.28

    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    MATS[name] = m
    return m

def build_materials():
    # Generate all packed RGBA textures first (rich calibrated brick tones matching S04/S05)
    generate_brick_textures("herl_brick_1957", (0.50, 0.20, 0.13), (0.72, 0.70, 0.65), 0.18, 0.12, seed=17)
    generate_brick_textures("herl_brick_1919", (0.39, 0.16, 0.11), (0.64, 0.61, 0.56), 0.26, 0.15, seed=29)
    generate_shingle_textures()
    generate_wood_plank_textures("herl_oak_floor", (0.54, 0.39, 0.24), 0.14, planks=8, seed=41)
    generate_wood_plank_textures("herl_walnut", (0.28, 0.17, 0.10), 0.18, planks=6, seed=53)
    generate_wood_plank_textures("herl_barn_timber", (0.42, 0.28, 0.16), 0.19, planks=6, seed=67)
    generate_cmu_and_concrete_textures()
    generate_signage_and_displays()

    # Exterior Masonry, Stone & Roofing
    make_tex_mat("brick_1957", TEXTURES["herl_brick_1957_albedo"], TEXTURES["herl_brick_1957_bump"],
                 rough=0.82, uv_scale=(0.55, 0.55), bump_str=0.28)
    make_tex_mat("brick_1919", TEXTURES["herl_brick_1919_albedo"], TEXTURES["herl_brick_1919_bump"],
                 rough=0.84, uv_scale=(0.55, 0.55), bump_str=0.32)
    make_tex_mat("shingle_barn", TEXTURES["herl_shingle_albedo"], TEXTURES["herl_shingle_bump"],
                 rough=0.86, uv_scale=(0.65, 0.65), bump_str=0.30)
    make_pbr_mat("limestone", (0.79, 0.76, 0.70), rough=0.72, noise_scale=8.0, col_var=0.05, bump_str=0.10)
    make_pbr_mat("limestone_coping", (0.83, 0.80, 0.74), rough=0.68, noise_scale=9.0, col_var=0.04, bump_str=0.08)
    make_pbr_mat("concrete_walk", (0.68, 0.67, 0.64), rough=0.84, noise_scale=10.0, col_var=0.05, bump_str=0.14)
    make_pbr_mat("epdm_roof", (0.16, 0.17, 0.18), rough=0.88, noise_scale=6.0, col_var=0.06, bump_str=0.12)
    make_pbr_mat("ballast_roof", (0.46, 0.45, 0.42), rough=0.92, noise_scale=35.0, col_var=0.10, bump_str=0.26)
    make_pbr_mat("dark_bronze", (0.14, 0.12, 0.11), rough=0.38, metal=0.65, noise_scale=14.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("silver_alum", (0.76, 0.78, 0.80), rough=0.26, metal=0.88, noise_scale=18.0, col_var=0.03, bump_str=0.02)
    make_pbr_mat("brushed_letter", (0.86, 0.87, 0.89), rough=0.22, metal=0.92, noise_scale=22.0, col_var=0.03, bump_str=0.02)
    make_pbr_mat("rtu_offwhite", (0.78, 0.78, 0.75), rough=0.52, metal=0.20, noise_scale=12.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("rtu_louver", (0.28, 0.29, 0.30), rough=0.48, metal=0.55, noise_scale=16.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("duct_brown", (0.34, 0.25, 0.19), rough=0.55, metal=0.35, noise_scale=14.0, col_var=0.05, bump_str=0.04)
    make_pbr_mat("cream_wood", (0.86, 0.83, 0.76), rough=0.52, noise_scale=14.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("mulch", (0.19, 0.13, 0.09), rough=0.94, noise_scale=40.0, col_var=0.12, bump_str=0.28)
    make_pbr_mat("shrub_green", (0.15, 0.30, 0.12), rough=0.78, noise_scale=28.0, col_var=0.16, bump_str=0.20)
    make_pbr_mat("copper_finial", (0.36, 0.25, 0.17), rough=0.32, metal=0.85, noise_scale=16.0, col_var=0.06, bump_str=0.03)

    # Glazing
    make_arch_glass("glass_clear", (0.88, 0.94, 0.96), rough=0.02, frosted=False)
    make_arch_glass("glass_control", (0.85, 0.93, 0.96), rough=0.02, frosted=False)
    make_arch_glass("glass_frosted", (0.86, 0.90, 0.92), rough=0.25, frosted=True)
    make_pbr_mat("mirror", (0.94, 0.96, 0.97), rough=0.02, metal=0.98, col_var=0.01, bump_str=0.0)

    # Interior Floors, Walls, Ceilings & Woods
    make_tex_mat("terrazzo", TEXTURES["herl_terrazzo_albedo"], None, rough=0.24, uv_scale=(0.50, 0.50), coat=0.25)
    make_tex_mat("oak_floor", TEXTURES["herl_oak_floor_albedo"], TEXTURES["herl_oak_floor_bump"],
                 rough=0.34, uv_scale=(0.55, 0.55), bump_str=0.12, coat=0.18)
    make_tex_mat("walnut", TEXTURES["herl_walnut_albedo"], TEXTURES["herl_walnut_bump"],
                 rough=0.30, uv_scale=(0.80, 0.80), bump_str=0.10, coat=0.22)
    make_tex_mat("barn_timber", TEXTURES["herl_barn_timber_albedo"], TEXTURES["herl_barn_timber_bump"],
                 rough=0.58, uv_scale=(0.45, 0.45), bump_str=0.16)
    make_tex_mat("cmu_white", TEXTURES["herl_cmu_albedo"], TEXTURES["herl_cmu_bump"],
                 rough=0.76, uv_scale=(0.55, 0.55), bump_str=0.20)
    make_tex_mat("concrete_reverb", TEXTURES["herl_concrete_albedo"], TEXTURES["herl_concrete_bump"],
                 rough=0.80, uv_scale=(0.35, 0.35), bump_str=0.24)
    make_tex_mat("subway_tile", TEXTURES["herl_subway_albedo"], TEXTURES["herl_subway_bump"],
                 rough=0.22, uv_scale=(1.1, 1.1), bump_str=0.12, coat=0.35)

    make_pbr_mat("drywall_warm", (0.87, 0.85, 0.80), rough=0.76, noise_scale=12.0, col_var=0.025, bump_str=0.04)
    make_pbr_mat("drywall_accent", (0.23, 0.27, 0.31), rough=0.72, noise_scale=12.0, col_var=0.03, bump_str=0.04)
    make_pbr_mat("baseboard_white", (0.91, 0.90, 0.87), rough=0.40, noise_scale=16.0, col_var=0.02, bump_str=0.02)
    make_pbr_mat("ceiling_white", (0.91, 0.91, 0.89), rough=0.82, noise_scale=10.0, col_var=0.02, bump_str=0.03)
    make_pbr_mat("epoxy_lab_floor", (0.56, 0.59, 0.61), rough=0.30, noise_scale=14.0, col_var=0.04, bump_str=0.04, coat=0.28)
    make_pbr_mat("shop_concrete", (0.44, 0.45, 0.44), rough=0.78, noise_scale=10.0, col_var=0.06, bump_str=0.12)
    make_pbr_mat("restroom_tile", (0.64, 0.66, 0.67), rough=0.34, noise_scale=16.0, col_var=0.04, bump_str=0.05)
    make_pbr_mat("steel_joist", (0.24, 0.26, 0.28), rough=0.44, metal=0.72, noise_scale=14.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("metal_deck", (0.76, 0.77, 0.78), rough=0.52, metal=0.45, noise_scale=18.0, col_var=0.03, bump_str=0.05)

    # Equipment, Acoustics & Furniture
    make_pbr_mat("acoustic_wedge", (0.20, 0.21, 0.23), rough=0.94, noise_scale=42.0, col_var=0.08, bump_str=0.22)
    make_pbr_mat("stainless", (0.78, 0.80, 0.82), rough=0.22, metal=0.94, noise_scale=20.0, col_var=0.03, bump_str=0.02)
    make_pbr_mat("chrome", (0.88, 0.90, 0.92), rough=0.10, metal=0.98, noise_scale=24.0, col_var=0.02, bump_str=0.01)
    make_pbr_mat("brushed_brass", (0.76, 0.59, 0.26), rough=0.26, metal=0.90, noise_scale=20.0, col_var=0.04, bump_str=0.02)
    make_pbr_mat("black_steel", (0.12, 0.13, 0.14), rough=0.38, metal=0.78, noise_scale=16.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("leather_charcoal", (0.12, 0.125, 0.135), rough=0.42, noise_scale=28.0, col_var=0.05, bump_str=0.06, coat=0.12)
    make_pbr_mat("fabric_gold", (0.64, 0.50, 0.24), rough=0.86, noise_scale=36.0, col_var=0.07, bump_str=0.12)
    make_pbr_mat("fabric_slate", (0.22, 0.28, 0.35), rough=0.86, noise_scale=36.0, col_var=0.07, bump_str=0.12)
    make_pbr_mat("porcelain", (0.94, 0.94, 0.93), rough=0.12, noise_scale=18.0, col_var=0.015, bump_str=0.01, coat=0.55)
    make_pbr_mat("stall_slate", (0.36, 0.40, 0.44), rough=0.42, noise_scale=14.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("pipe_red", (0.66, 0.15, 0.13), rough=0.38, metal=0.25, noise_scale=16.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("pipe_blue", (0.14, 0.38, 0.66), rough=0.38, metal=0.25, noise_scale=16.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("safety_yellow", (0.86, 0.66, 0.10), rough=0.42, metal=0.15, noise_scale=14.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("machine_blue", (0.18, 0.34, 0.46), rough=0.44, metal=0.45, noise_scale=16.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("tool_red", (0.68, 0.13, 0.12), rough=0.34, metal=0.45, noise_scale=16.0, col_var=0.04, bump_str=0.02)
    make_pbr_mat("diffuser_panel", (0.80, 0.77, 0.71), rough=0.52, noise_scale=14.0, col_var=0.04, bump_str=0.04)
    make_pbr_mat("dodec_orange", (0.76, 0.36, 0.14), rough=0.42, metal=0.25, noise_scale=18.0, col_var=0.04, bump_str=0.03)
    make_pbr_mat("rack_black", (0.11, 0.12, 0.13), rough=0.44, metal=0.55, noise_scale=16.0, col_var=0.03, bump_str=0.03)
    make_pbr_mat("led_green", (0.18, 0.90, 0.35), rough=0.20, emission_srgb=(0.18, 0.95, 0.35), emission_str=2.2)
    make_pbr_mat("lamp_warm", (0.98, 0.92, 0.80), rough=0.20, emission_srgb=(1.0, 0.92, 0.78), emission_str=3.5)
    make_pbr_mat("lamp_lab", (0.94, 0.97, 1.00), rough=0.20, emission_srgb=(0.94, 0.97, 1.00), emission_str=3.2)
    make_pbr_mat("book_navy", (0.14, 0.21, 0.36), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_burgundy", (0.44, 0.14, 0.16), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("book_gold", (0.64, 0.48, 0.18), rough=0.72, noise_scale=20.0, col_var=0.06, bump_str=0.05)
    make_pbr_mat("rug_charcoal", (0.20, 0.22, 0.25), rough=0.92, noise_scale=38.0, col_var=0.08, bump_str=0.16)
    make_pbr_mat("entry_mat", (0.16, 0.17, 0.18), rough=0.94, noise_scale=44.0, col_var=0.08, bump_str=0.20)

    # Graphic Textured Materials
    make_tex_mat("lobby_crest", TEXTURES["herl_lobby_crest"], None, rough=0.26, metal=0.45, uv_scale=(1.0, 1.0))
    make_tex_mat("heritage_art", TEXTURES["herl_heritage_art"], None, rough=0.55, uv_scale=(1.0, 1.0))
    make_tex_mat("spectrum_screen", TEXTURES["herl_spectrum_screen"], None, rough=0.15, uv_scale=(1.0, 1.0), emission=1.1)
    make_tex_mat("hvac_screen", TEXTURES["herl_hvac_screen"], None, rough=0.15, uv_scale=(1.0, 1.0), emission=1.1)
    make_tex_mat("whiteboard", TEXTURES["herl_whiteboard"], None, rough=0.20, uv_scale=(1.0, 1.0), coat=0.35)
    make_tex_mat("ada_men", TEXTURES["herl_ada_men"], None, rough=0.35, uv_scale=(1.0, 1.0))
    make_tex_mat("ada_women", TEXTURES["herl_ada_women"], None, rough=0.35, uv_scale=(1.0, 1.0))
    make_tex_mat("reverb_sign", TEXTURES["herl_reverb_sign"], None, rough=0.38, uv_scale=(1.0, 1.0))
    make_tex_mat("ext_plaque", TEXTURES["herl_ext_plaque"], None, rough=0.42, uv_scale=(1.0, 1.0))


# ---------------------------------------------------------------------------
# MANIFOLD MESH BUILDER WITH WORLD-BOX UVS, SEAMLESS ROOF UVS & SMOOTH BEVELS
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
                lp[self.uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
            elif ax >= ay:
                lp[self.uv_layer].uv = (co.y * uv_scale, co.z * uv_scale)
            else:
                lp[self.uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)

    def box(self, x0, x1, y0, y1, z0, z1, mat_key, uv_scale=1.0, face_mats=None):
        """Add an axis-aligned outward-normal closed manifold box.
        face_mats: optional dict mapping '-Z','+Z','-Y','+Y','-X','+X' -> mat_key."""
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
        """Box where one specified face ('+Y','-Y','+X','-X','+Z') gets exact right-reading [0..1] UV!
        Convention: looking AT the front face from outside: left->right is u=0..1, bottom->top is v=0..1."""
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
        # Each tuple: (vert_indices, tag, uv01_order_for_right_reading_from_outside)
        defs = [
            ((0, 3, 2, 1), "-Z", [(0,0),(0,1),(1,1),(1,0)]),
            ((4, 5, 6, 7), "+Z", [(0,0),(1,0),(1,1),(0,1)]),
            # -Y faces South: viewer stands South looking North (+Y): left=-X(0), right=+X(1)
            ((0, 1, 5, 4), "-Y", [(0,0),(1,0),(1,1),(0,1)]),
            # +Y faces North: viewer stands North looking South (-Y): left=+X(2), right=-X(3)
            ((2, 3, 7, 6), "+Y", [(0,0),(1,0),(1,1),(0,1)]),
            # -X faces West: viewer stands West looking East (+X): left=+Y(3), right=-Y(0)
            ((3, 0, 4, 7), "-X", [(0,0),(1,0),(1,1),(0,1)]),
            # +X faces East: viewer stands East looking West (-X): left=-Y(1), right=+Y(2)
            ((1, 2, 6, 5), "+X", [(0,0),(1,0),(1,1),(0,1)]),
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
                self._apply_world_box_uv(f, 1.0)

    def quad_prism_y(self, y0, y1, pts_xz, mat_key, top_mat=None, uv_slope_origin=None):
        """Extrude a CCW polygon in the (X, Z) plane along Y from y0 to y1 (closed manifold prism).
        pts_xz: list of (x, z) in CCW order when viewed from -Y looking +Y."""
        n = len(pts_xz)
        # Ensure CCW in (x, z)
        area2 = sum(pts_xz[i][0] * pts_xz[(i+1)%n][1] - pts_xz[(i+1)%n][0] * pts_xz[i][1] for i in range(n))
        if area2 < 0:
            pts_xz = list(reversed(pts_xz))
        vf = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]  # -Y cap
        vb = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]  # +Y cap
        # -Y cap (normal -Y -> CCW in (X,Z))
        f_front = self.bm.faces.new(vf)
        f_front.material_index = self._mi(mat_key)
        f_front.normal_update()
        self._apply_world_box_uv(f_front)
        # +Y cap (normal +Y -> reversed)
        f_back = self.bm.faces.new(list(reversed(vb)))
        f_back.material_index = self._mi(mat_key)
        f_back.normal_update()
        self._apply_world_box_uv(f_back)
        # Side quads
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vf[j], vf[i], vb[i], vb[j]])
            f.normal_update()
            mk = top_mat if (top_mat and f.normal.z > 0.25) else mat_key
            f.material_index = self._mi(mk)
            if uv_slope_origin is not None and f.normal.z > 0.25:
                ox, oy, oz = uv_slope_origin
                for lp in f.loops:
                    co = lp.vert.co
                    # Continuous seamless world-slope UVs (u along ridge Y, v along slope distance)
                    s_dist = math.hypot(co.x - ox, co.z - oz)
                    lp[self.uv_layer].uv = ((co.y - oy), s_dist)
            else:
                self._apply_world_box_uv(f)

    def quad_prism_x(self, x0, x1, pts_yz, mat_key, top_mat=None, uv_slope_origin=None):
        """Extrude a polygon in the (Y, Z) plane along X from x0 to x1 (closed manifold prism)."""
        n = len(pts_yz)
        # CCW in (Y, Z) viewed from +X looking -X has normal +X; viewed from -X looking +X is reversed
        area2 = sum(pts_yz[i][0] * pts_yz[(i+1)%n][1] - pts_yz[(i+1)%n][0] * pts_yz[i][1] for i in range(n))
        if area2 < 0:
            pts_yz = list(reversed(pts_yz))
        vl = [self.bm.verts.new((x0, y, z)) for y, z in pts_yz]  # -X cap
        vr = [self.bm.verts.new((x1, y, z)) for y, z in pts_yz]  # +X cap
        # +X cap: normal +X -> CCW in (Y,Z)
        f_r = self.bm.faces.new(vr)
        f_r.material_index = self._mi(mat_key)
        f_r.normal_update()
        self._apply_world_box_uv(f_r)
        # -X cap: normal -X -> reversed
        f_l = self.bm.faces.new(list(reversed(vl)))
        f_l.material_index = self._mi(mat_key)
        f_l.normal_update()
        self._apply_world_box_uv(f_l)
        # Side quads (outward normals)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vl[i], vl[j], vr[j], vr[i]])
            f.normal_update()
            mk = top_mat if (top_mat and f.normal.z > 0.25) else mat_key
            f.material_index = self._mi(mk)
            if uv_slope_origin is not None and f.normal.z > 0.25:
                ox, oy, oz = uv_slope_origin
                for lp in f.loops:
                    co = lp.vert.co
                    s_dist = math.hypot(co.y - oy, co.z - oz)
                    lp[self.uv_layer].uv = ((co.x - ox), s_dist)
            else:
                self._apply_world_box_uv(f)

    def roof_slab_from_tri(self, p0, p1, p2, thickness, top_mat, bot_mat, edge_mat, uv_axis="X", uv_origin=(0,0,0)):
        """Build a thick closed manifold planar triangular roof panel from 3 top corners."""
        pts = [Vector(p) for p in (p0, p1, p2)]
        n_check = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n_check.z < 0:
            pts = list(reversed(pts))
        vt = [self.bm.verts.new(p) for p in pts]
        vb = [self.bm.verts.new((p.x, p.y, p.z - thickness)) for p in pts]
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mi(top_mat)
        ft.normal_update()
        ox, oy, oz = uv_origin
        for lp in ft.loops:
            co = lp.vert.co
            if uv_axis == "X":
                lp[self.uv_layer].uv = (co.x - ox, math.hypot(co.y - oy, co.z - oz))
            else:
                lp[self.uv_layer].uv = (co.y - oy, math.hypot(co.x - ox, co.z - oz))
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mi(bot_mat)
        fb.normal_update()
        self._apply_world_box_uv(fb)
        for i in range(3):
            j = (i + 1) % 3
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = self._mi(edge_mat)
            f.normal_update()
            self._apply_world_box_uv(f)

    def roof_slab_from_quad(self, p0, p1, p2, p3, thickness, top_mat, bot_mat, edge_mat, uv_axis="X", uv_origin=(0,0,0)):
        """Build a thick closed manifold roof panel from 4 coplanar top corners (p0,p1,p2,p3 CCW from above).
        Offsets straight down in -Z by thickness so vertical miter edges align cleanly."""
        pts = [Vector(p) for p in (p0, p1, p2, p3)]
        n_check = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n_check.z < 0:
            pts = list(reversed(pts))
        vt = [self.bm.verts.new(p) for p in pts]
        vb = [self.bm.verts.new((p.x, p.y, p.z - thickness)) for p in pts]
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mi(top_mat)
        ft.normal_update()
        ox, oy, oz = uv_origin
        for lp in ft.loops:
            co = lp.vert.co
            if uv_axis == "X":
                lp[self.uv_layer].uv = (co.x - ox, math.hypot(co.y - oy, co.z - oz))
            else:
                lp[self.uv_layer].uv = (co.y - oy, math.hypot(co.x - ox, co.z - oz))

        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mi(bot_mat)
        fb.normal_update()
        self._apply_world_box_uv(fb)

        for i in range(4):
            j = (i + 1) % 4
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = self._mi(edge_mat)
            f.normal_update()
            self._apply_world_box_uv(f)

    def bevel_pillow(self, x0, x1, y0, y1, z0, z1, mat_key, bevel_r=0.055, segs=3):
        """True single-mesh smooth-beveled cushion / upholstery / contoured element (0 smooth >65-deg edges!)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        if dx <= 1e-4 or dy <= 1e-4 or dz <= 1e-4:
            return
        r = min(bevel_r, dx * 0.38, dy * 0.38, dz * 0.38)
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x = cx + v.co.x * dx
            v.co.y = cy + v.co.y * dy
            v.co.z = cz + v.co.z * dz
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=r, segments=segs,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
        mi = self._mi(mat_key)
        vmap = {}
        for tv in tmp.verts:
            vmap[tv.index] = self.bm.verts.new(tv.co)
        for tf in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[tv.index] for tv in tf.verts])
                nf.material_index = mi
                nf.smooth = True
                nf.normal_update()
                self._apply_world_box_uv(nf)
            except ValueError:
                pass
        tmp.free()

    def cyl(self, cx, cy, z0, z1, radius, mat_key, segs=16, smooth=True, radius_top=None):
        """Vertical closed manifold cylinder / frustum (flat caps, smooth sides if desired)."""
        rt = radius if radius_top is None else radius_top
        if z1 - z0 <= 1e-5 or (radius <= 1e-5 and rt <= 1e-5):
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new((cx + radius * ca, cy + radius * sa, z0)))
            vt.append(self.bm.verts.new((cx + rt * ca, cy + rt * sa, z1)))
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi
        fb.smooth = False
        fb.normal_update()
        self._apply_world_box_uv(fb)
        ft = self.bm.faces.new(vt)
        ft.material_index = mi
        ft.smooth = False
        ft.normal_update()
        self._apply_world_box_uv(ft)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = mi
            f.smooth = smooth
            f.normal_update()
            self._apply_world_box_uv(f)

    def cyl_ab(self, p0, p1, radius, mat_key, segs=12, smooth=True):
        """Closed manifold cylinder between arbitrary 3D points p0 and p1."""
        a = Vector(p0)
        b = Vector(p1)
        d = b - a
        L = d.length
        if L <= 1e-5 or radius <= 1e-5:
            return
        z_ax = d / L
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.92 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        va, vb = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * radius
            va.append(self.bm.verts.new(a + off))
            vb.append(self.bm.verts.new(b + off))
        mi = self._mi(mat_key)
        f0 = self.bm.faces.new(list(reversed(va)))
        f0.material_index = mi
        f0.smooth = False
        f0.normal_update()
        self._apply_world_box_uv(f0)
        f1 = self.bm.faces.new(vb)
        f1.material_index = mi
        f1.smooth = False
        f1.normal_update()
        self._apply_world_box_uv(f1)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([va[i], va[j], vb[j], vb[i]])
            f.material_index = mi
            f.smooth = smooth
            f.normal_update()
            self._apply_world_box_uv(f)

    def pyramid_frustum(self, cx, cy, z0, z1, wx0, wy0, wx1, wy1, mat_key, cap_top=True):
        """4-sided frustum or pyramid (used for concave bell-cast cupola & acoustic wedges)."""
        hx0, hy0 = wx0 * 0.5, wy0 * 0.5
        hx1, hy1 = wx1 * 0.5, wy1 * 0.5
        mi = self._mi(mat_key)
        vb = [
            self.bm.verts.new((cx - hx0, cy - hy0, z0)),
            self.bm.verts.new((cx + hx0, cy - hy0, z0)),
            self.bm.verts.new((cx + hx0, cy + hy0, z0)),
            self.bm.verts.new((cx - hx0, cy + hy0, z0)),
        ]
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi
        fb.normal_update()
        self._apply_world_box_uv(fb)
        if wx1 < 1e-4 or wy1 < 1e-4:
            apex = self.bm.verts.new((cx, cy, z1))
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([vb[i], vb[j], apex])
                f.material_index = mi
                f.normal_update()
                self._apply_world_box_uv(f)
        else:
            vt = [
                self.bm.verts.new((cx - hx1, cy - hy1, z1)),
                self.bm.verts.new((cx + hx1, cy - hy1, z1)),
                self.bm.verts.new((cx + hx1, cy + hy1, z1)),
                self.bm.verts.new((cx - hx1, cy + hy1, z1)),
            ]
            if cap_top:
                ft = self.bm.faces.new(vt)
                ft.material_index = mi
                ft.normal_update()
                self._apply_world_box_uv(ft)
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                f.material_index = mi
                f.normal_update()
                self._apply_world_box_uv(f)

    def wall_x_openings(self, x0, x1, y0, y1, z0, z1, openings, mat_ext, mat_int=None, ext_side="+Y"):
        """Build an E-W wall spanning [x0,x1] x [y0,y1] x [z0,z1] cleanly cut around openings=[(ox0,ox1,oz0,oz1),...].
        Guarantees 0 overlapping geometry and distinct exterior/interior face materials."""
        fm = None
        if mat_int and mat_int != mat_ext:
            int_side = "-Y" if ext_side == "+Y" else "+Y"
            fm = {ext_side: mat_ext, int_side: mat_int}
        ops = sorted([op for op in openings if op[1] > x0 + 1e-4 and op[0] < x1 - 1e-4], key=lambda o: o[0])
        cur = x0
        for ox0, ox1, oz0, oz1 in ops:
            ox0 = max(x0, ox0)
            ox1 = min(x1, ox1)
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
        """Build a N-S wall spanning [x0,x1] x [y0,y1] x [z0,z1] cleanly cut around openings=[(oy0,oy1,oz0,oz1),...]."""
        fm = None
        if mat_int and mat_int != mat_ext:
            int_side = "+X" if ext_side == "-X" else "-X"
            fm = {ext_side: mat_ext, int_side: mat_int}
        ops = sorted([op for op in openings if op[1] > y0 + 1e-4 and op[0] < y1 - 1e-4], key=lambda o: o[0])
        cur = y0
        for oy0, oy1, oz0, oz1 in ops:
            oy0 = max(y0, oy0)
            oy1 = min(y1, oy1)
            if oy0 > cur + 1e-4:
                self.box(x0, x1, cur, oy0, z0, z1, mat_ext, face_mats=fm)
            if oz0 > z0 + 1e-4:
                self.box(x0, x1, oy0, oy1, z0, oz0, mat_ext, face_mats=fm)
            if oz1 < z1 - 1e-4:
                self.box(x0, x1, oy0, oy1, oz1, z1, mat_ext, face_mats=fm)
            cur = max(cur, oy1)
        if cur < y1 - 1e-4:
            self.box(x0, x1, cur, y1, z0, z1, mat_ext, face_mats=fm)

    def add_3d_letters_north(self, text, cx, y_front, z_base, height, depth, mat_key):
        """Build crisp 100% manifold 3D dimensional capital letters facing North (+Y) standing on z_base."""
        text = text.upper()
        # Each 5x7 pixel becomes a clean manifold box; merge horizontal runs per row for low poly + 0 coplanar overlap!
        px = height / 7.0
        # Total width in pixels: 5 per char + 1.4 spacing
        step = 6.4 * px
        total_w = len(text) * step - 1.4 * px
        # Facing North (+Y), viewer looks South (-Y): viewer's LEFT is +X, viewer's RIGHT is -X!
        x_start = cx + total_w * 0.5
        for idx, ch in enumerate(text):
            g = FONT_5X7.get(ch, FONT_5X7[" "])
            char_left_x = x_start - idx * step
            for r in range(7):
                zb = z_base + (6 - r) * px
                zt = zb + px
                c = 0
                while c < 5:
                    if g[r][c] == "1":
                        c0 = c
                        while c < 5 and g[r][c] == "1":
                            c += 1
                        x1 = char_left_x - c0 * px
                        x0 = char_left_x - c * px
                        self.box(x0, x1, y_front - depth, y_front, zb, zt, mat_key)
                    else:
                        c += 1

    def finalize(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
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
# ARCHITECTURAL FENESTRATION & DETAIL HELPERS (0 SAT OVERLAP, FULL REVEALS)
# ---------------------------------------------------------------------------
def add_ribbon_window_x(mb, x0, x1, y_ext, y_int, z_sill=1.50, z_head=3.26, n_cols=2, n_rows=2,
                        frame_mat="silver_alum", sill_mat="limestone", reveal_mat="cmu_white",
                        infilled_brick=False):
    """1957 W-1957 recessed ribbon window bay along an E-W wall (ext at y_ext, int at y_int)."""
    y_lo, y_hi = min(y_ext, y_int), max(y_ext, y_int)
    out_dir = 1.0 if y_ext > y_int else -1.0
    # Projecting cast-stone sill & head lintel strictly OUTSIDE brick face (0 coplanar overlap!)
    if out_dir > 0:
        ya, yb = y_ext + 0.001, y_ext + 0.075
    else:
        ya, yb = y_ext - 0.075, y_ext - 0.001
    mb.box(x0 - 0.02, x1 + 0.02, ya, yb, z_sill - 0.14, z_sill, sill_mat)
    mb.box(x0 - 0.02, x1 + 0.02, ya, yb, z_head, z_head + 0.16, sill_mat)

    if infilled_brick:
        # Recessed red-orange brick infill (matching East Wing Bay 1 in S05B)
        y_rec_ext = y_ext - out_dir * 0.10
        ya2, yb2 = min(y_int, y_rec_ext), max(y_int, y_rec_ext)
        mb.box(x0 + 0.002, x1 - 0.002, ya2, yb2, z_sill + 0.002, z_head - 0.002, "brick_1957",
               face_mats={("-Y" if out_dir > 0 else "+Y"): reveal_mat})
        return

    # Full-depth recessed aluminum surround frame (inset 2mm from masonry opening, inset 12cm from ext face)
    ft = 0.055
    yf0 = y_lo + (0.01 if out_dir < 0 else 0.01)
    yf1 = y_hi - (0.01 if out_dir > 0 else 0.01)
    # Recessed outer perimeter sash
    y_sash0 = y_ext - out_dir * 0.16
    y_sash1 = y_ext - out_dir * 0.08
    ys0, ys1 = min(y_sash0, y_sash1), max(y_sash0, y_sash1)
    # Interior full-depth jamb/head/sill casing (covers full brick reveal cleanly!)
    if out_dir > 0:
        yi0, yi1 = y_int - 0.012, ys0 - 0.002
    else:
        yi0, yi1 = ys1 + 0.002, y_int + 0.012
    # Outer jambs, head, sill
    mb.box(x0 + 0.002, x0 + ft, ys0, ys1, z_sill + 0.002, z_head - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, ys0, ys1, z_sill + 0.002, z_head - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ys0, ys1, z_sill + 0.002, z_sill + ft, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ys0, ys1, z_head - ft, z_head - 0.002, frame_mat)
    # Interior full-depth jamb/sill/head liners
    mb.box(x0 + 0.002, x0 + 0.032, yi0, yi1, z_sill + 0.002, z_head - 0.002, reveal_mat)
    mb.box(x1 - 0.032, x1 - 0.002, yi0, yi1, z_sill + 0.002, z_head - 0.002, reveal_mat)
    mb.box(x0 + 0.034, x1 - 0.034, yi0, yi1, z_sill + 0.002, z_sill + 0.035, sill_mat)
    mb.box(x0 + 0.034, x1 - 0.034, yi0, yi1, z_head - 0.032, z_head - 0.002, reveal_mat)

    # Subdivided mullions & per-cell non-overlapping glass panes
    ix0, ix1 = x0 + ft + 0.002, x1 - ft - 0.002
    iz0, iz1 = z_sill + ft + 0.002, z_head - ft - 0.002
    mw = 0.036
    cw = (ix1 - ix0 - mw * (n_cols - 1)) / n_cols
    rh = (iz1 - iz0 - mw * (n_rows - 1)) / n_rows
    yg0, yg1 = 0.5 * (ys0 + ys1) - 0.010, 0.5 * (ys0 + ys1) + 0.010
    for c in range(1, n_cols):
        mx0 = ix0 + c * cw + (c - 1) * mw
        mb.box(mx0, mx0 + mw, ys0 + 0.004, ys1 - 0.004, iz0, iz1, frame_mat)
    for r in range(n_rows):
        rz0 = iz0 + r * (rh + mw)
        rz1 = rz0 + rh
        for c in range(n_cols):
            cx0 = ix0 + c * (cw + mw)
            cx1 = cx0 + cw
            mb.box(cx0 + 0.002, cx1 - 0.002, yg0, yg1, rz0 + 0.002, rz1 - 0.002, "glass_clear")
            if r < n_rows - 1:
                mb.box(cx0 + 0.001, cx1 - 0.001, ys0 + 0.006, ys1 - 0.006, rz1, rz1 + mw, frame_mat)

def add_ribbon_window_y(mb, y0, y1, x_ext, x_int, z_sill=1.50, z_head=3.26, n_cols=2, n_rows=2,
                        frame_mat="silver_alum", sill_mat="limestone", reveal_mat="cmu_white",
                        infilled_brick=False):
    """1957 W-1957 recessed ribbon window bay along a N-S wall (ext at x_ext, int at x_int)."""
    x_lo, x_hi = min(x_ext, x_int), max(x_ext, x_int)
    out_dir = 1.0 if x_ext > x_int else -1.0
    if out_dir > 0:
        xa, xb = x_ext + 0.001, x_ext + 0.075
    else:
        xa, xb = x_ext - 0.075, x_ext - 0.001
    mb.box(xa, xb, y0 - 0.02, y1 + 0.02, z_sill - 0.14, z_sill, sill_mat)
    mb.box(xa, xb, y0 - 0.02, y1 + 0.02, z_head, z_head + 0.16, sill_mat)

    if infilled_brick:
        x_rec = x_ext - out_dir * 0.10
        xa2, xb2 = min(x_int, x_rec), max(x_int, x_rec)
        mb.box(xa2, xb2, y0 + 0.002, y1 - 0.002, z_sill + 0.002, z_head - 0.002, "brick_1957",
               face_mats={("-X" if out_dir > 0 else "+X"): reveal_mat})
        return

    ft = 0.055
    xs_a = x_ext - out_dir * 0.16
    xs_b = x_ext - out_dir * 0.08
    xs0, xs1 = min(xs_a, xs_b), max(xs_a, xs_b)
    if out_dir > 0:
        xi0, xi1 = x_int - 0.012, xs0 - 0.002
    else:
        xi0, xi1 = xs1 + 0.002, x_int + 0.012
    mb.box(xs0, xs1, y0 + 0.002, y0 + ft, z_sill + 0.002, z_head - 0.002, frame_mat)
    mb.box(xs0, xs1, y1 - ft, y1 - 0.002, z_sill + 0.002, z_head - 0.002, frame_mat)
    mb.box(xs0, xs1, y0 + ft + 0.002, y1 - ft - 0.002, z_sill + 0.002, z_sill + ft, frame_mat)
    mb.box(xs0, xs1, y0 + ft + 0.002, y1 - ft - 0.002, z_head - ft, z_head - 0.002, frame_mat)
    mb.box(xi0, xi1, y0 + 0.002, y0 + 0.032, z_sill + 0.002, z_head - 0.002, reveal_mat)
    mb.box(xi0, xi1, y1 - 0.032, y1 - 0.002, z_sill + 0.002, z_head - 0.002, reveal_mat)
    mb.box(xi0, xi1, y0 + 0.034, y1 - 0.034, z_sill + 0.002, z_sill + 0.035, sill_mat)
    mb.box(xi0, xi1, y0 + 0.034, y1 - 0.034, z_head - 0.032, z_head - 0.002, reveal_mat)

    iy0, iy1 = y0 + ft + 0.002, y1 - ft - 0.002
    iz0, iz1 = z_sill + ft + 0.002, z_head - ft - 0.002
    mw = 0.036
    cw = (iy1 - iy0 - mw * (n_cols - 1)) / n_cols
    rh = (iz1 - iz0 - mw * (n_rows - 1)) / n_rows
    xg0, xg1 = 0.5 * (xs0 + xs1) - 0.010, 0.5 * (xs0 + xs1) + 0.010
    for c in range(1, n_cols):
        my0 = iy0 + c * cw + (c - 1) * mw
        mb.box(xs0 + 0.004, xs1 - 0.004, my0, my0 + mw, iz0, iz1, frame_mat)
    for r in range(n_rows):
        rz0 = iz0 + r * (rh + mw)
        rz1 = rz0 + rh
        for c in range(n_cols):
            cy0 = iy0 + c * (cw + mw)
            cy1 = cy0 + cw
            mb.box(xg0, xg1, cy0 + 0.002, cy1 - 0.002, rz0 + 0.002, rz1 - 0.002, "glass_clear")
            if r < n_rows - 1:
                mb.box(xs0 + 0.006, xs1 - 0.006, cy0 + 0.001, cy1 - 0.001, rz1, rz1 + mw, frame_mat)

def add_barn_window_x(mb, x0, x1, y_ext, y_int, z0, z1, n_cols=2, n_rows=2,
                      frame_mat="dark_bronze", sill_mat="limestone", full_surround=False):
    """Historic barn window on E-W wall with limestone sill/head (or full limestone surround) & dark bronze sash."""
    y_lo, y_hi = min(y_ext, y_int), max(y_ext, y_int)
    out_dir = 1.0 if y_ext > y_int else -1.0
    if out_dir > 0:
        ya, yb = y_ext + 0.001, y_ext + 0.075
    else:
        ya, yb = y_ext - 0.075, y_ext - 0.001
    # Limestone sill & lintel strictly outside brick face
    mb.box(x0 - 0.08, x1 + 0.08, ya, yb, z0 - 0.12, z0, sill_mat)
    mb.box(x0 - 0.08, x1 + 0.08, ya, yb, z1, z1 + 0.12, sill_mat)
    if full_surround:
        mb.box(x0 - 0.11, x0 - 0.002, ya, yb, z0 + 0.002, z1 - 0.002, sill_mat)
        mb.box(x1 + 0.002, x1 + 0.11, ya, yb, z0 + 0.002, z1 - 0.002, sill_mat)
    ft = 0.055
    ys_a = y_ext - out_dir * 0.15
    ys_b = y_ext - out_dir * 0.07
    ys0, ys1 = min(ys_a, ys_b), max(ys_a, ys_b)
    if out_dir > 0:
        yi0, yi1 = y_int - 0.012, ys0 - 0.002
    else:
        yi0, yi1 = ys1 + 0.002, y_int + 0.012
    mb.box(x0 + 0.002, x0 + ft, ys0, ys1, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, ys0, ys1, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ys0, ys1, z0 + 0.002, z0 + ft, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ys0, ys1, z1 - ft, z1 - 0.002, frame_mat)
    # Interior full-depth wood/trim reveal
    mb.box(x0 + 0.002, x0 + 0.030, yi0, yi1, z0 + 0.002, z1 - 0.002, "baseboard_white")
    mb.box(x1 - 0.030, x1 - 0.002, yi0, yi1, z0 + 0.002, z1 - 0.002, "baseboard_white")
    mb.box(x0 + 0.032, x1 - 0.032, yi0, yi1, z0 + 0.002, z0 + 0.035, "baseboard_white")
    mb.box(x0 + 0.032, x1 - 0.032, yi0, yi1, z1 - 0.030, z1 - 0.002, "baseboard_white")

    ix0, ix1 = x0 + ft + 0.002, x1 - ft - 0.002
    iz0, iz1 = z0 + ft + 0.002, z1 - ft - 0.002
    mw = 0.034
    cw = (ix1 - ix0 - mw * (n_cols - 1)) / n_cols
    rh = (iz1 - iz0 - mw * (n_rows - 1)) / n_rows
    yg0, yg1 = 0.5 * (ys0 + ys1) - 0.010, 0.5 * (ys0 + ys1) + 0.010
    for c in range(1, n_cols):
        mx0 = ix0 + c * cw + (c - 1) * mw
        mb.box(mx0, mx0 + mw, ys0 + 0.004, ys1 - 0.004, iz0, iz1, frame_mat)
    for r in range(n_rows):
        rz0 = iz0 + r * (rh + mw)
        rz1 = rz0 + rh
        for c in range(n_cols):
            cx0 = ix0 + c * (cw + mw)
            cx1 = cx0 + cw
            mb.box(cx0 + 0.002, cx1 - 0.002, yg0, yg1, rz0 + 0.002, rz1 - 0.002, "glass_clear")
            if r < n_rows - 1:
                mb.box(cx0 + 0.001, cx1 - 0.001, ys0 + 0.006, ys1 - 0.006, rz1, rz1 + mw, frame_mat)

def add_barn_window_y(mb, y0, y1, x_ext, x_int, z0, z1, n_cols=2, n_rows=2,
                      frame_mat="dark_bronze", sill_mat="limestone", arch_hood=False):
    """Historic barn window on N-S wall with limestone sill, optional brick soldier arch hood & dark-bronze sash."""
    x_lo, x_hi = min(x_ext, x_int), max(x_ext, x_int)
    out_dir = 1.0 if x_ext > x_int else -1.0
    if out_dir > 0:
        xa, xb = x_ext + 0.001, x_ext + 0.075
    else:
        xa, xb = x_ext - 0.075, x_ext - 0.001
    mb.box(xa, xb, y0 - 0.07, y1 + 0.07, z0 - 0.12, z0, sill_mat)
    if arch_hood:
        # Raised segmental brick soldier lintel hood
        mb.box(xa, xb, y0 - 0.06, y1 + 0.06, z1, z1 + 0.18, "brick_1919")
        # Keystone protruding slightly proud of brick hood
        kx0, kx1 = (xb + 0.001, xb + 0.025) if out_dir > 0 else (xa - 0.025, xa - 0.001)
        mb.box(kx0, kx1, 0.5 * (y0 + y1) - 0.10, 0.5 * (y0 + y1) + 0.10, z1 + 0.01, z1 + 0.22, sill_mat)
    else:
        mb.box(xa, xb, y0 - 0.07, y1 + 0.07, z1, z1 + 0.12, sill_mat)
    ft = 0.055
    xs_a = x_ext - out_dir * 0.15
    xs_b = x_ext - out_dir * 0.07
    xs0, xs1 = min(xs_a, xs_b), max(xs_a, xs_b)
    if out_dir > 0:
        xi0, xi1 = x_int - 0.012, xs0 - 0.002
    else:
        xi0, xi1 = xs1 + 0.002, x_int + 0.012
    mb.box(xs0, xs1, y0 + 0.002, y0 + ft, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(xs0, xs1, y1 - ft, y1 - 0.002, z0 + 0.002, z1 - 0.002, frame_mat)
    mb.box(xs0, xs1, y0 + ft + 0.002, y1 - ft - 0.002, z0 + 0.002, z0 + ft, frame_mat)
    mb.box(xs0, xs1, y0 + ft + 0.002, y1 - ft - 0.002, z1 - ft, z1 - 0.002, frame_mat)
    mb.box(xi0, xi1, y0 + 0.002, y0 + 0.030, z0 + 0.002, z1 - 0.002, "baseboard_white")
    mb.box(xi0, xi1, y1 - 0.030, y1 - 0.002, z0 + 0.002, z1 - 0.002, "baseboard_white")
    mb.box(xi0, xi1, y0 + 0.032, y1 - 0.032, z0 + 0.002, z0 + 0.035, "baseboard_white")
    mb.box(xi0, xi1, y0 + 0.032, y1 - 0.032, z1 - 0.030, z1 - 0.002, "baseboard_white")

    iy0, iy1 = y0 + ft + 0.002, y1 - ft - 0.002
    iz0, iz1 = z0 + ft + 0.002, z1 - ft - 0.002
    mw = 0.034
    cw = (iy1 - iy0 - mw * (n_cols - 1)) / n_cols
    rh = (iz1 - iz0 - mw * (n_rows - 1)) / n_rows
    xg0, xg1 = 0.5 * (xs0 + xs1) - 0.010, 0.5 * (xs0 + xs1) + 0.010
    for c in range(1, n_cols):
        my0 = iy0 + c * cw + (c - 1) * mw
        mb.box(xs0 + 0.004, xs1 - 0.004, my0, my0 + mw, iz0, iz1, frame_mat)
    for r in range(n_rows):
        rz0 = iz0 + r * (rh + mw)
        rz1 = rz0 + rh
        for c in range(n_cols):
            cy0 = iy0 + c * (cw + mw)
            cy1 = cy0 + cw
            mb.box(xg0, xg1, cy0 + 0.002, cy1 - 0.002, rz0 + 0.002, rz1 - 0.002, "glass_clear")
            if r < n_rows - 1:
                mb.box(xs0 + 0.006, xs1 - 0.006, cy0 + 0.001, cy1 - 0.001, rz1, rz1 + mw, frame_mat)

def add_glazed_storefront_x(mb, x0, x1, y_ext, y_int, z0, z1, frame_mat="silver_alum", double_door=True):
    """Clear-anodized aluminum storefront entry door + transom along an E-W wall."""
    out_dir = 1.0 if y_ext > y_int else -1.0
    ya, yb = min(y_ext - out_dir * 0.16, y_ext - out_dir * 0.06), max(y_ext - out_dir * 0.16, y_ext - out_dir * 0.06)
    ft = 0.065
    z_trans = z0 + 2.22
    # Perimeter frame
    mb.box(x0 + 0.002, x0 + ft, ya, yb, z0, z1 - 0.002, frame_mat)
    mb.box(x1 - ft, x1 - 0.002, ya, yb, z0, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z1 - ft, z1 - 0.002, frame_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z_trans, z_trans + ft, frame_mat)
    # Threshold plate grounded at z0
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, min(y_ext, y_int), max(y_ext, y_int), z0, z0 + 0.025, "stainless")
    # Transom glass
    yg0, yg1 = 0.5 * (ya + yb) - 0.010, 0.5 * (ya + yb) + 0.010
    mb.box(x0 + ft + 0.004, x1 - ft - 0.004, yg0, yg1, z_trans + ft + 0.002, z1 - ft - 0.002, "glass_clear")

    ix0, ix1 = x0 + ft + 0.004, x1 - ft - 0.004
    if double_door:
        xm = 0.5 * (ix0 + ix1)
        for lx0, lx1 in [(ix0, xm - 0.004), (xm + 0.004, ix1)]:
            # Door stiles, bottom kickrail, top rail, glass lite, push bar
            mb.box(lx0, lx0 + 0.08, ya + 0.01, yb - 0.01, z0 + 0.028, z_trans - 0.004, frame_mat)
            mb.box(lx1 - 0.08, lx1, ya + 0.01, yb - 0.01, z0 + 0.028, z_trans - 0.004, frame_mat)
            mb.box(lx0 + 0.082, lx1 - 0.082, ya + 0.01, yb - 0.01, z0 + 0.028, z0 + 0.28, frame_mat)
            mb.box(lx0 + 0.082, lx1 - 0.082, ya + 0.01, yb - 0.01, z_trans - 0.11, z_trans - 0.004, frame_mat)
            mb.box(lx0 + 0.084, lx1 - 0.084, yg0, yg1, z0 + 0.284, z_trans - 0.114, "glass_clear")
            # Horizontal push bar with solid standoff brackets into door stiles
            pb_y0 = yb + 0.02 if out_dir > 0 else ya - 0.05
            pb_y1 = pb_y0 + 0.03
            mb.box(lx0 + 0.04, lx1 - 0.04, pb_y0, pb_y1, z0 + 1.00, z0 + 1.045, "stainless")
            for sx in (lx0 + 0.055, lx1 - 0.055):
                sy0, sy1 = (yb - 0.01, pb_y0) if out_dir > 0 else (pb_y1, ya + 0.01)
                mb.box(sx - 0.015, sx + 0.015, sy0, sy1, z0 + 1.005, z0 + 1.040, "stainless")
    else:
        # S05A North Portico pattern: 2-pane left sidelite (+X side from North!) + single right glass door (-X side)
        x_div = ix0 + (ix1 - ix0) * 0.42
        mb.box(x_div - 0.025, x_div + 0.025, ya, yb, z0 + 0.028, z_trans - 0.002, frame_mat)
        # Right door (-X side: ix0 .. x_div - 0.028)
        lx0, lx1 = ix0, x_div - 0.028
        mb.box(lx0, lx0 + 0.08, ya + 0.01, yb - 0.01, z0 + 0.028, z_trans - 0.004, frame_mat)
        mb.box(lx1 - 0.08, lx1, ya + 0.01, yb - 0.01, z0 + 0.028, z_trans - 0.004, frame_mat)
        mb.box(lx0 + 0.082, lx1 - 0.082, ya + 0.01, yb - 0.01, z0 + 0.028, z0 + 0.28, frame_mat)
        mb.box(lx0 + 0.082, lx1 - 0.082, ya + 0.01, yb - 0.01, z_trans - 0.11, z_trans - 0.004, frame_mat)
        mb.box(lx0 + 0.084, lx1 - 0.084, yg0, yg1, z0 + 0.284, z_trans - 0.114, "glass_clear")
        pb_y0 = yb + 0.02 if out_dir > 0 else ya - 0.05
        pb_y1 = pb_y0 + 0.03
        mb.box(lx0 + 0.04, lx1 - 0.04, pb_y0, pb_y1, z0 + 1.00, z0 + 1.045, "stainless")
        for sx in (lx0 + 0.055, lx1 - 0.055):
            sy0, sy1 = (yb - 0.01, pb_y0) if out_dir > 0 else (pb_y1, ya + 0.01)
            mb.box(sx - 0.015, sx + 0.015, sy0, sy1, z0 + 1.005, z0 + 1.040, "stainless")
        # Left 2-pane sidelite (x_div + 0.028 .. ix1)
        sx0, sx1 = x_div + 0.028, ix1
        sxm = 0.5 * (sx0 + sx1)
        mb.box(sxm - 0.018, sxm + 0.018, ya + 0.01, yb - 0.01, z0 + 0.028, z_trans - 0.004, frame_mat)
        mb.box(sx0 + 0.002, sxm - 0.020, yg0, yg1, z0 + 0.030, z_trans - 0.004, "glass_clear")
        mb.box(sxm + 0.020, sx1 - 0.002, yg0, yg1, z0 + 0.030, z_trans - 0.004, "glass_clear")

def add_glazed_storefront_y(mb, y0, y1, x_ext, x_int, z0, z1, frame_mat="silver_alum"):
    """Clear-anodized aluminum glazed double storefront entrance + transom along a N-S wall (courtyard colonnades)."""
    out_dir = 1.0 if x_ext > x_int else -1.0
    xa, xb = min(x_ext - out_dir * 0.16, x_ext - out_dir * 0.06), max(x_ext - out_dir * 0.16, x_ext - out_dir * 0.06)
    ft = 0.065
    z_trans = z0 + 2.22
    mb.box(xa, xb, y0 + 0.002, y0 + ft, z0, z1 - 0.002, frame_mat)
    mb.box(xa, xb, y1 - ft, y1 - 0.002, z0, z1 - 0.002, frame_mat)
    mb.box(xa, xb, y0 + ft + 0.002, y1 - ft - 0.002, z1 - ft, z1 - 0.002, frame_mat)
    mb.box(xa, xb, y0 + ft + 0.002, y1 - ft - 0.002, z_trans, z_trans + ft, frame_mat)
    mb.box(min(x_ext, x_int), max(x_ext, x_int), y0 + ft + 0.002, y1 - ft - 0.002, z0, z0 + 0.025, "stainless")
    xg0, xg1 = 0.5 * (xa + xb) - 0.010, 0.5 * (xa + xb) + 0.010
    mb.box(xg0, xg1, y0 + ft + 0.004, y1 - ft - 0.004, z_trans + ft + 0.002, z1 - ft - 0.002, "glass_clear")
    iy0, iy1 = y0 + ft + 0.004, y1 - ft - 0.004
    ym = 0.5 * (iy0 + iy1)
    for ly0, ly1 in [(iy0, ym - 0.004), (ym + 0.004, iy1)]:
        mb.box(xa + 0.01, xb - 0.01, ly0, ly0 + 0.08, z0 + 0.028, z_trans - 0.004, frame_mat)
        mb.box(xa + 0.01, xb - 0.01, ly1 - 0.08, ly1, z0 + 0.028, z_trans - 0.004, frame_mat)
        mb.box(xa + 0.01, xb - 0.01, ly0 + 0.082, ly1 - 0.082, z0 + 0.028, z0 + 0.28, frame_mat)
        mb.box(xa + 0.01, xb - 0.01, ly0 + 0.082, ly1 - 0.082, z_trans - 0.11, z_trans - 0.004, frame_mat)
        mb.box(xg0, xg1, ly0 + 0.084, ly1 - 0.084, z0 + 0.284, z_trans - 0.114, "glass_clear")
        pb_x0 = xb + 0.02 if out_dir > 0 else xa - 0.05
        pb_x1 = pb_x0 + 0.03
        mb.box(pb_x0, pb_x1, ly0 + 0.04, ly1 - 0.04, z0 + 1.00, z0 + 1.045, "stainless")
        for sy in (ly0 + 0.055, ly1 - 0.055):
            sx0, sx1 = (xb - 0.01, pb_x0) if out_dir > 0 else (pb_x1, xa + 0.01)
            mb.box(sx0, sx1, sy - 0.015, sy + 0.015, z0 + 1.005, z0 + 1.040, "stainless")

def add_cased_portal_y(mb, y0, y1, x0, x1, z0, z1, mat="baseboard_white"):
    """Full-depth interior portal jamb/head casing & raised stainless saddle threshold (0 overlap w/ wall sill!)."""
    t = 0.038
    mb.box(x0 + 0.002, x1 - 0.002, y0 + 0.002, y0 + t, z0 + 0.002, z1 - 0.002, mat)
    mb.box(x0 + 0.002, x1 - 0.002, y1 - t, y1 - 0.002, z0 + 0.002, z1 - 0.002, mat)
    mb.box(x0 + 0.002, x1 - 0.002, y0 + t + 0.002, y1 - t - 0.002, z1 - t, z1 - 0.002, mat)
    mb.box(x0 + 0.002, x1 - 0.002, y0 + t + 0.002, y1 - t - 0.002, z0 + 0.001, z0 + 0.014, "stainless")

def add_service_door_x(mb, x0, x1, y_ext, y_int, z0, z1, door_mat="dark_bronze"):
    out_dir = 1.0 if y_ext > y_int else -1.0
    ya, yb = min(y_ext - out_dir * 0.14, y_ext - out_dir * 0.04), max(y_ext - out_dir * 0.14, y_ext - out_dir * 0.04)
    ft = 0.055
    mb.box(x0 + 0.002, x0 + ft, ya, yb, z0, z1 - 0.002, door_mat)
    mb.box(x1 - ft, x1 - 0.002, ya, yb, z0, z1 - 0.002, door_mat)
    mb.box(x0 + ft + 0.002, x1 - ft - 0.002, ya, yb, z1 - ft, z1 - 0.002, door_mat)
    mb.box(x0 + ft + 0.004, x1 - ft - 0.004, ya + 0.015, yb - 0.015, z0 + 0.01, z1 - ft - 0.004, door_mat)
    # Lever handle with rose/stem connected cleanly to door leaf
    hy = yb + 0.025 if out_dir > 0 else ya - 0.045
    mb.box(x0 + 0.14, x0 + 0.28, hy, hy + 0.025, z0 + 0.96, z0 + 1.00, "stainless")
    sy0, sy1 = (yb - 0.015, hy) if out_dir > 0 else (hy + 0.025, ya + 0.015)
    mb.box(x0 + 0.145, x0 + 0.185, sy0, sy1, z0 + 0.962, z0 + 0.998, "stainless")

def add_service_door_y(mb, y0, y1, x_ext, x_int, z0, z1, door_mat="dark_bronze"):
    out_dir = 1.0 if x_ext > x_int else -1.0
    xa, xb = min(x_ext - out_dir * 0.14, x_ext - out_dir * 0.04), max(x_ext - out_dir * 0.14, x_ext - out_dir * 0.04)
    ft = 0.055
    mb.box(xa, xb, y0 + 0.002, y0 + ft, z0, z1 - 0.002, door_mat)
    mb.box(xa, xb, y1 - ft, y1 - 0.002, z0, z1 - 0.002, door_mat)
    mb.box(xa, xb, y0 + ft + 0.002, y1 - ft - 0.002, z1 - ft, z1 - 0.002, door_mat)
    mb.box(xa + 0.015, xb - 0.015, y0 + ft + 0.004, y1 - ft - 0.004, z0 + 0.01, z1 - ft - 0.004, door_mat)
    hx = xb + 0.025 if out_dir > 0 else xa - 0.045
    mb.box(hx, hx + 0.025, y0 + 0.14, y0 + 0.28, z0 + 0.96, z0 + 1.00, "stainless")
    sx0, sx1 = (xb - 0.015, hx) if out_dir > 0 else (hx + 0.025, xa + 0.015)
    mb.box(sx0, sx1, y0 + 0.145, y0 + 0.185, z0 + 0.962, z0 + 0.998, "stainless")


# ---------------------------------------------------------------------------
# EXTERIOR ARCHITECTURE BUILDERS (ALL 8 VOLUMES MATCHING S01-S14)
# ---------------------------------------------------------------------------
def build_1957_wings_and_hyphens(coll, root):
    mb = MeshBuilder("HERL_1957_Wings_Exterior", coll, root)
    t = WALL_EXT_W

    # =======================================================================
    # 1. MASS D_W (1957 WEST WING: THERMAL / HVAC LABS)
    # =======================================================================
    # West wall (10 recessed W-1957 ribbon bays along V01->V02, matching S07)
    w_bays = []
    w_step = (DW_Y1 - DW_Y0 - 2.40) / 10.0
    for i in range(10):
        by0 = DW_Y0 + 1.20 + i * w_step + 0.17
        by1 = DW_Y0 + 1.20 + (i + 1) * w_step - 0.17
        w_bays.append((by0, by1, 1.50, 3.26))
    mb.wall_y_openings(DW_X0, DW_X0 + t, DW_Y0, DW_Y1, 0.0, DW_H_PARA, w_bays, "brick_1957", "cmu_white", ext_side="-X")
    for by0, by1, zs, zh in w_bays:
        add_ribbon_window_y(mb, by0, by1, DW_X0, DW_X0 + t, zs, zh, 2, 2)

    # North wall (4 recessed W-1957 ribbon bays along V02->V03)
    n_bays_w = []
    n_step = (DW_X1 - DW_X0 - 2.00) / 4.0
    for i in range(4):
        bx0 = DW_X0 + 1.00 + i * n_step + 0.18
        bx1 = DW_X0 + 1.00 + (i + 1) * n_step - 0.18
        n_bays_w.append((bx0, bx1, 1.50, 3.26))
    mb.wall_x_openings(DW_X0 + t, DW_X1 - t, DW_Y1 - t, DW_Y1, 0.0, DW_H_PARA, n_bays_w, "brick_1957", "cmu_white", ext_side="+Y")
    for bx0, bx1, zs, zh in n_bays_w:
        add_ribbon_window_x(mb, bx0, bx1, DW_Y1, DW_Y1 - t, zs, zh, 2, 2)

    # East courtyard wall (V07->V08): colonnade doorway + 1 narrow + 7 full glazed ribbon bays (S05C) + hyphen opening
    e_ops_w = []
    # Interior hyphen connector doorway at Y in [-489.0, -486.8]
    e_ops_w.append((-489.00, -486.80, F1_SLAB_TOP, 2.55))
    # 7 full glazed bays + 1 narrow north bay (Y in [-485.8, -458.6])
    ec_step = (-458.80 - (-485.40)) / 7.5
    for i in range(7):
        by0 = -485.40 + i * ec_step + 0.17
        by1 = -485.40 + (i + 1) * ec_step - 0.17
        e_ops_w.append((by0, by1, 1.50, 3.26))
    # Narrow glazed bay adjacent to colonnade
    e_ops_w.append((-460.55, -458.95, 1.50, 3.26))
    # Colonnade sheltered glazed double-door entrance into West Wing lobby (Y in [-457.2, -454.8])
    e_ops_w.append((-457.10, -454.90, 0.0, 3.00))
    mb.wall_y_openings(DW_X1 - t, DW_X1, DW_Y0, DW_Y1, 0.0, DW_H_PARA, e_ops_w, "brick_1957", "cmu_white", ext_side="+X")
    for by0, by1, zs, zh in e_ops_w[1:-2]:
        add_ribbon_window_y(mb, by0, by1, DW_X1, DW_X1 - t, zs, zh, 2, 2)
    add_ribbon_window_y(mb, -460.55, -458.95, DW_X1, DW_X1 - t, 1.50, 3.26, 1, 2)
    # Colonnade East clear-anodized glazed double storefront into West Wing (S05C) + cased hyphen portal!
    add_glazed_storefront_y(mb, -457.10, -454.90, DW_X1, DW_X1 - t, 0.0, 3.00, "silver_alum")
    add_cased_portal_y(mb, -489.00, -486.80, DW_X1 - t, DW_X1, F1_SLAB_TOP, 2.55)

    # South wall of West Wing (with truck loading sectional door bay V63..V65)
    s_ops_w = [(-644.60, -641.00, 0.0, 3.20), (-650.20, -646.60, 1.50, 3.26)]
    mb.wall_x_openings(DW_X0 + t, DW_X1 - t, DW_Y0, DW_Y0 + t, 0.0, DW_H_PARA, s_ops_w, "brick_1957", "cmu_white", ext_side="-Y")
    add_ribbon_window_x(mb, -650.20, -646.60, DW_Y0, DW_Y0 + t, 1.50, 3.26, 2, 2)
    # Recessed sectional overhead truck door + projecting brick loading surround + interior steel jamb trim!
    mb.box(-645.28, -644.62, -490.35, DW_Y0 - 0.002, 0.0, 4.10, "brick_1957")
    mb.box(-640.98, -640.28, -490.35, DW_Y0 - 0.002, 0.0, 4.10, "brick_1957")
    mb.box(-644.62, -640.98, -490.35, DW_Y0 - 0.002, 3.22, 4.10, "brick_1957")
    mb.box(-645.34, -640.22, -490.40, DW_Y0 + 0.02, 4.10, 4.24, "limestone_coping")
    # Interior white steel loading-door jamb/head liner (hides brick edge indoors!)
    mb.box(-644.595, -644.55, DW_Y0 + 0.145, DW_Y0 + t - 0.002, 0.08, 3.195, "rtu_offwhite")
    mb.box(-641.05, -641.005, DW_Y0 + 0.145, DW_Y0 + t - 0.002, 0.08, 3.195, "rtu_offwhite")
    mb.box(-644.548, -641.052, DW_Y0 + 0.145, DW_Y0 + t - 0.002, 3.15, 3.195, "rtu_offwhite")
    for panel in range(6):
        pz0 = 0.04 + panel * 0.52
        mb.box(-644.58, -641.02, DW_Y0 + 0.06, DW_Y0 + 0.14, pz0, pz0 + 0.49, "rtu_offwhite")
        mb.box(-644.58, -641.02, DW_Y0 + 0.05, DW_Y0 + 0.06, pz0 + 0.49, pz0 + 0.515, "dark_bronze")

    # Cast-stone water-table plinth around West Wing (protruding 25mm outside brick, stopped cleanly clear of colonnade & HVAC duct!)
    mb.box(DW_X0 - 0.028, DW_X0 - 0.002, DW_Y0 - 0.028, DW_Y1 + 0.028, 0.0, 0.36, "limestone")
    mb.box(DW_X0, DW_X1, DW_Y1 + 0.002, DW_Y1 + 0.028, 0.0, 0.36, "limestone")
    mb.box(DW_X1 + 0.002, DW_X1 + 0.028, -486.28, -458.68, 0.0, 0.36, "limestone")

    # West Wing ballasted flat roof deck (Z=4.96..5.28 inside walls) + metal ceiling deck + cream coping (5.36..5.50)
    mb.box(DW_X0 + t, DW_X1 - t, DW_Y0 + t, DW_Y1 - t, 4.96, DW_H_ROOF, "ballast_roof",
           face_mats={"-Z": "metal_deck"})
    # Parapet coping overhanging 35mm outside/inside over brick parapet
    mb.box(DW_X0 - 0.035, DW_X1 + 0.035, DW_Y1 - t - 0.035, DW_Y1 + 0.035, DW_H_PARA, DW_H_COPE, "limestone_coping")
    mb.box(DW_X0 - 0.035, DW_X1 + 0.035, DW_Y0 - 0.035, DW_Y0 + t + 0.035, DW_H_PARA, DW_H_COPE, "limestone_coping")
    mb.box(DW_X0 - 0.035, DW_X0 + t + 0.035, DW_Y0 + t + 0.037, DW_Y1 - t - 0.037, DW_H_PARA, DW_H_COPE, "limestone_coping")
    mb.box(DW_X1 - t - 0.035, DW_X1 + 0.035, DW_Y0 + t + 0.037, DW_Y1 - t - 0.037, DW_H_PARA, DW_H_COPE, "limestone_coping")

    # NE Courtyard Open-Air 3-Bay Cast-Stone Colonnade (V03..V07, S05C)
    col_x0, col_x1 = DW_X1 + 0.002, -630.10
    col_y0, col_y1 = -458.03, -452.49
    # Canopy slab (Z = 3.56..3.84) + dark bronze top flashing
    mb.box(col_x0, col_x1, col_y0, col_y1, 3.56, 3.84, "limestone_coping")
    mb.box(col_x0, col_x1 + 0.02, col_y0 - 0.02, col_y1 + 0.02, 3.84, 3.90, "dark_bronze")
    # Walkway concrete pad grounded Z=0..0.06
    mb.box(col_x0, col_x1, col_y0, col_y1, 0.0, 0.06, "concrete_walk")
    # 4 square cast-stone piers along East outer edge (3 open bays!)
    pier_ys = [-457.85, -456.10, -454.35, -452.67]
    for py in pier_ys:
        mb.box(col_x1 - 0.34, col_x1 - 0.02, py - 0.16, py + 0.16, 0.06, 3.56, "limestone")
    # Raised cast-stone planter box behind piers (0 pier overlap!) + mulch + trimmed boxwood shrubs
    mb.box(col_x1 - 0.96, col_x1 - 0.36, -457.68, -452.84, 0.06, 0.78, "limestone")
    mb.box(col_x1 - 1.00, col_x1 - 0.35, -457.72, -452.80, 0.78, 0.85, "limestone_coping")
    mb.box(col_x1 - 0.90, col_x1 - 0.42, -457.58, -452.94, 0.85, 0.90, "mulch")
    for sy in [-456.95, -455.22, -453.50]:
        mb.bevel_pillow(col_x1 - 0.86, col_x1 - 0.46, sy - 0.62, sy + 0.62, 0.89, 1.32, "shrub_green", 0.14, 3)

    # Brown vertical parapet HVAC duct on West Wing courtyard face near (-633.3, -458.3) (S05C)
    mb.box(DW_X1 + 0.012, DW_X1 + 0.42, -458.65, -458.08, 0.0, 5.42, "duct_brown")
    mb.box(DW_X1 - 0.45, DW_X1 + 0.42, -458.65, -458.08, 5.42, 5.82, "duct_brown")
    # 5 spun-aluminum mushroom roof exhaust fans on West Wing (S01 LiDAR)
    for fx, fy in [(-647.5, -459.0), (-642.0, -464.0), (-646.8, -472.5), (-639.5, -476.0), (-644.5, -483.5)]:
        mb.box(fx - 0.45, fx + 0.45, fy - 0.45, fy + 0.45, DW_H_ROOF, DW_H_ROOF + 0.42, "rtu_offwhite")
        mb.cyl(fx, fy, DW_H_ROOF + 0.42, DW_H_ROOF + 0.64, 0.34, "silver_alum", 16)
        mb.cyl(fx, fy, DW_H_ROOF + 0.64, DW_H_ROOF + 0.84, 0.56, "silver_alum", 16, radius_top=0.22)
    # 2 SW ground HVAC condensers (X in [-651.2, -646.2], Y in [-491.2, -489.6], S01/S07)
    for cx in [-650.1, -647.4]:
        mb.box(cx - 1.05, cx + 1.05, -491.15, DW_Y0 - 0.06, 0.0, 0.12, "concrete_walk")
        mb.box(cx - 0.95, cx + 0.95, -491.05, DW_Y0 - 0.16, 0.12, 1.65, "rtu_offwhite")
        mb.box(cx - 0.82, cx + 0.82, -491.07, -491.05, 0.28, 1.48, "rtu_louver")
        mb.cyl(cx, -490.35, 1.65, 1.78, 0.52, "dark_bronze", 16)

    # =======================================================================
    # 2. MASS D_E (1957 EAST WING: ACOUSTICS / VIBRATION LABS)
    # =======================================================================
    # West courtyard wall (V17->V18): hyphen opening + 7 glazed bays + Bay 1 brick-infilled (S05B!) + colonnade door
    w_ops_e = [(-489.00, -486.80, F1_SLAB_TOP, 2.55)]
    ec_step_e = (-458.60 - (-485.40)) / 8.0
    for i in range(8):
        by0 = -485.40 + i * ec_step_e + 0.17
        by1 = -485.40 + (i + 1) * ec_step_e - 0.17
        w_ops_e.append((by0, by1, 1.50, 3.26))
    w_ops_e.append((-457.10, -454.90, 0.0, 3.00))
    mb.wall_y_openings(DE_X0, DE_X0 + t, DE_Y0, DE_Y1, 0.0, DE_H_PARA, w_ops_e, "brick_1957", "cmu_white", ext_side="-X")
    for idx, (by0, by1, zs, zh) in enumerate(w_ops_e[1:-1]):
        # Northernmost Bay 1 (idx == 7) is authentically brick-infilled per S05B!
        add_ribbon_window_y(mb, by0, by1, DE_X0, DE_X0 + t, zs, zh, 2, 2, infilled_brick=(idx == 7))
    add_glazed_storefront_y(mb, -457.10, -454.90, DE_X0, DE_X0 + t, 0.0, 3.00, "silver_alum")
    add_cased_portal_y(mb, -489.00, -486.80, DE_X0, DE_X0 + t, F1_SLAB_TOP, 2.55)

    # North wall of East Wing (4 recessed W-1957 ribbon bays along V22->V23)
    n_bays_e = []
    n_step_e = (DE_X1 - DE_X0 - 2.00) / 4.0
    for i in range(4):
        bx0 = DE_X0 + 1.00 + i * n_step_e + 0.18
        bx1 = DE_X0 + 1.00 + (i + 1) * n_step_e - 0.18
        n_bays_e.append((bx0, bx1, 1.50, 3.26))
    mb.wall_x_openings(DE_X0 + t, DE_X1 - t, DE_Y1 - t, DE_Y1, 0.0, DE_H_PARA, n_bays_e, "brick_1957", "cmu_white", ext_side="+Y")
    for bx0, bx1, zs, zh in n_bays_e:
        add_ribbon_window_x(mb, bx0, bx1, DE_Y1, DE_Y1 - t, zs, zh, 2, 2)

    # East wall of East Wing (V23->V28): 6 ribbon bays + East gabled vestibule doorway (Y in [-480.6, -478.7]) + south bay
    e_ops_e = [(-487.80, -484.20, 1.50, 3.26), (-480.65, -478.65, F1_SLAB_TOP, 2.40)]
    for i in range(6):
        by0 = -476.40 + i * 3.70 + 0.18
        by1 = -476.40 + (i + 1) * 3.70 - 0.18
        e_ops_e.append((by0, by1, 1.50, 3.26))
    mb.wall_y_openings(DE_X1 - t, DE_X1, DE_Y0, DE_Y1, 0.0, DE_H_PARA, e_ops_e, "brick_1957", "cmu_white", ext_side="+X")
    add_ribbon_window_y(mb, -487.80, -484.20, DE_X1, DE_X1 - t, 1.50, 3.26, 2, 2)
    add_cased_portal_y(mb, -480.65, -478.65, DE_X1 - t, DE_X1, F1_SLAB_TOP, 2.40)
    for by0, by1, zs, zh in e_ops_e[2:]:
        add_ribbon_window_y(mb, by0, by1, DE_X1, DE_X1 - t, zs, zh, 2, 2)

    # South wall of East Wing (V28->V29): 2 ribbon windows + service door
    s_ops_e = [(-592.60, -589.20, 1.50, 3.26), (-586.80, -583.40, 1.50, 3.26), (-581.40, -580.20, 0.0, 2.25)]
    mb.wall_x_openings(DE_X0 + t, DE_X1 - t, DE_Y0, DE_Y0 + t, 0.0, DE_H_PARA, s_ops_e, "brick_1957", "cmu_white", ext_side="-Y")
    add_ribbon_window_x(mb, -592.60, -589.20, DE_Y0, DE_Y0 + t, 1.50, 3.26, 2, 2)
    add_ribbon_window_x(mb, -586.80, -583.40, DE_Y0, DE_Y0 + t, 1.50, 3.26, 2, 2)
    add_service_door_x(mb, -581.40, -580.20, DE_Y0, DE_Y0 + t, 0.0, 2.25, "dark_bronze")

    # Cast-stone water-table plinth around East Wing (cleanly clear of NW colonnade!)
    mb.box(DE_X1 + 0.002, DE_X1 + 0.028, DE_Y0 - 0.028, -481.76, 0.0, 0.36, "limestone")
    mb.box(DE_X1 + 0.002, DE_X1 + 0.028, -477.56, DE_Y1 + 0.028, 0.0, 0.36, "limestone")
    mb.box(DE_X0, DE_X1, DE_Y1 + 0.002, DE_Y1 + 0.028, 0.0, 0.36, "limestone")
    mb.box(DE_X0 - 0.028, DE_X0 - 0.002, -486.16, -458.08, 0.0, 0.36, "limestone")

    # East Wing ballasted flat roof deck + metal ceiling deck + coping
    mb.box(DE_X0 + t, DE_X1 - t, DE_Y0 + t, DE_Y1 - t, 4.96, DE_H_ROOF, "ballast_roof",
           face_mats={"-Z": "metal_deck"})
    mb.box(DE_X0 - 0.035, DE_X1 + 0.035, DE_Y1 - t - 0.035, DE_Y1 + 0.035, DE_H_PARA, DE_H_COPE, "limestone_coping")
    mb.box(DE_X0 - 0.035, DE_X1 + 0.035, DE_Y0 - 0.035, DE_Y0 + t + 0.035, DE_H_PARA, DE_H_COPE, "limestone_coping")
    mb.box(DE_X0 - 0.035, DE_X0 + t + 0.035, DE_Y0 + t + 0.037, DE_Y1 - t - 0.037, DE_H_PARA, DE_H_COPE, "limestone_coping")
    mb.box(DE_X1 - t - 0.035, DE_X1 + 0.035, DE_Y0 + t + 0.037, DE_Y1 - t - 0.037, DE_H_PARA, DE_H_COPE, "limestone_coping")

    # NW Courtyard Open-Air 3-Bay Cast-Stone Colonnade (V18..V22, S05B)
    ecol_x0, ecol_x1 = -598.60, DE_X0 - 0.002
    ecol_y0, ecol_y1 = -458.06, -452.58
    mb.box(ecol_x0, ecol_x1, ecol_y0, ecol_y1, 3.56, 3.84, "limestone_coping")
    mb.box(ecol_x0 - 0.02, ecol_x1, ecol_y0 - 0.02, ecol_y1 + 0.02, 3.84, 3.90, "dark_bronze")
    mb.box(ecol_x0, ecol_x1, ecol_y0, ecol_y1, 0.0, 0.06, "concrete_walk")
    for py in [-457.88, -456.14, -454.40, -452.76]:
        mb.box(ecol_x0 + 0.02, ecol_x0 + 0.34, py - 0.16, py + 0.16, 0.06, 3.56, "limestone")
    mb.box(ecol_x0 + 0.36, ecol_x0 + 0.96, -457.70, -452.92, 0.06, 0.78, "limestone")
    mb.box(ecol_x0 + 0.35, ecol_x0 + 1.00, -457.74, -452.88, 0.78, 0.85, "limestone_coping")
    mb.box(ecol_x0 + 0.42, ecol_x0 + 0.90, -457.60, -453.02, 0.85, 0.90, "mulch")
    for sy in [-456.98, -455.26, -453.54]:
        mb.bevel_pillow(ecol_x0 + 0.46, ecol_x0 + 0.86, sy - 0.60, sy + 0.60, 0.89, 1.32, "shrub_green", 0.14, 3)

    # East Wing 3 Rooftop Mechanical Units (S01 LiDAR + S05B prominent 7.26m louvered penthouse!)
    # 1) Courtyard-visible off-white louvered penthouse (X in [-593.55,-591.49], Y in [-469.21,-462.73], H=7.26m)
    mb.box(-593.60, -591.44, -469.26, -462.68, DE_H_ROOF, DE_H_ROOF + 0.24, "dark_bronze")
    mb.box(-593.55, -591.49, -469.21, -462.73, DE_H_ROOF + 0.24, 7.20, "rtu_offwhite")
    mb.box(-593.60, -591.44, -469.26, -462.68, 7.20, 7.26, "silver_alum")
    # Recessed louver banks on West & East penthouse faces
    for ly0 in [-468.6, -466.5, -464.4]:
        mb.box(-593.58, -593.55, ly0, ly0 + 1.65, 5.80, 6.90, "rtu_louver")
        mb.box(-591.49, -591.46, ly0, ly0 + 1.65, 5.80, 6.90, "rtu_louver")
    # 2) NE RTU (H=7.14m) & SE RTU (H=7.11m)
    for rx0, rx1, ry0, ry1, rz in [(-585.8, -581.4, -462.8, -458.6, 7.14),
                                    (-585.4, -581.0, -482.2, -478.0, 7.11)]:
        mb.box(rx0 - 0.06, rx1 + 0.06, ry0 - 0.06, ry1 + 0.06, DE_H_ROOF, DE_H_ROOF + 0.22, "dark_bronze")
        mb.box(rx0, rx1, ry0, ry1, DE_H_ROOF + 0.22, rz - 0.06, "rtu_offwhite")
        mb.box(rx0 - 0.05, rx1 + 0.05, ry0 - 0.05, ry1 + 0.05, rz - 0.06, rz, "silver_alum")
        mb.box(rx0 - 0.02, rx0, ry0 + 0.5, ry1 - 0.5, 5.80, 6.75, "rtu_louver")

    # East 1-Story Red-Shingle Gabled Vestibule (V24..V27: X in [-577.20,-573.48], Y in [-481.74,-477.58])
    vx0, vx1 = DE_X1 + 0.002, -573.48
    vy0, vy1 = -481.74, -477.58
    vt = 0.28
    # South wall w/ service door, North solid wall, East wall w/ small window
    mb.wall_x_openings(vx0, vx1, vy0, vy0 + vt, 0.0, 3.35, [(-575.90, -574.75, 0.0, 2.25)], "brick_1957", "drywall_warm", ext_side="-Y")
    add_service_door_x(mb, -575.90, -574.75, vy0, vy0 + vt, 0.0, 2.25, "dark_bronze")
    mb.box(vx0, vx1, vy1 - vt, vy1, 0.0, 3.35, "brick_1957", face_mats={"-Y": "drywall_warm"})
    mb.wall_y_openings(vx1 - vt, vx1, vy0 + vt, vy1 - vt, 0.0, 3.35, [(-480.40, -478.90, 1.25, 2.45)], "brick_1957", "drywall_warm", ext_side="+X")
    add_barn_window_y(mb, -480.40, -478.90, vx1, vx1 - vt, 1.25, 2.45, 2, 2)
    # Interior floor slab & ceiling of East Vestibule
    mb.box(vx0, vx1 - vt, vy0 + vt, vy1 - vt, 0.0, F1_SLAB_TOP, "epoxy_lab_floor")
    mb.box(vx0, vx1 - vt, vy0 + vt, vy1 - vt, 3.10, 3.25, "ceiling_white")
    # East gable triangle + pitched red-brown shingle roof (E-W ridge at Y=-479.66, H=4.25m, cleanly separated at ridge!)
    v_ym = 0.5 * (vy0 + vy1)
    mb.quad_prism_x(vx1 - vt, vx1, [(vy0, 3.35), (vy1, 3.35), (v_ym, 4.22)], "brick_1957")
    mb.roof_slab_from_quad((vx0 + 0.01, vy1 + 0.22, 3.28), (vx1 + 0.25, vy1 + 0.22, 3.28),
                           (vx1 + 0.25, v_ym + 0.02, 4.24), (vx0 + 0.01, v_ym + 0.02, 4.24),
                           0.16, "shingle_barn", "dark_bronze", "dark_bronze", "X", (vx0, v_ym, 4.25))
    mb.roof_slab_from_quad((vx0 + 0.01, v_ym - 0.02, 4.24), (vx1 + 0.25, v_ym - 0.02, 4.24),
                           (vx1 + 0.25, vy0 - 0.22, 3.28), (vx0 + 0.01, vy0 - 0.22, 3.28),
                           0.16, "shingle_barn", "dark_bronze", "dark_bronze", "X", (vx0, v_ym, 4.25))
    mb.box(vx0 + 0.01, vx1 + 0.25, v_ym - 0.07, v_ym + 0.07, 4.245, 4.30, "dark_bronze")

    # =======================================================================
    # 3. WEST & EAST STEPPED-DOWN BRICK HYPHEN CONNECTORS (H = 3.88 m / 3.87 m)
    # =======================================================================
    for hx0, hx1, hy0, hy1, hp in [(HW_X0 + 0.002, HW_X1 - 0.002, HW_Y0, HW_Y1, HW_H_PARA),
                                   (HE_X0 + 0.002, HE_X1 - 0.002, HE_Y0, HE_Y1, HE_H_PARA)]:
        # Blank brick North face (matches S04/S05), South face w/ service door
        mb.box(hx0, hx1, hy1 - t, hy1, 0.0, hp, "brick_1957", face_mats={"-Y": "drywall_warm"})
        dm = 0.5 * (hx0 + hx1)
        mb.wall_x_openings(hx0, hx1, hy0, hy0 + t, 0.0, hp, [(dm - 0.55, dm + 0.55, 0.0, 2.25)], "brick_1957", "drywall_warm", ext_side="-Y")
        add_service_door_x(mb, dm - 0.55, dm + 0.55, hy0, hy0 + t, 0.0, 2.25, "dark_bronze")
        # Flat roof deck + interior ceiling + cream coping
        mb.box(hx0, hx1, hy0 + t, hy1 - t, 3.50, hp - 0.12, "epdm_roof", face_mats={"-Z": "ceiling_white"})
        mb.box(hx0, hx1, hy1 - t - 0.03, hy1 + 0.03, hp, hp + 0.12, "limestone_coping")
        mb.box(hx0, hx1, hy0 - 0.03, hy0 + t + 0.03, hp, hp + 0.12, "limestone_coping")
        # Interior corridor slab
        mb.box(hx0, hx1, hy0 + t, hy1 - t, 0.0, F1_SLAB_TOP, "terrazzo")

    return mb.finalize()


def build_historic_barn_exterior(coll, root):
    """Mass A1 (E-W Gambrel Headhouse), Mass A2 (N-S Gambrel Stem), North Jerkinhead Hay-Hood,
    4 Shed Dormers, 2 East Attic Dormers, Bell-Cast Cupola & 1958 6-Pier 'HERRICK LABORATORIES' Portico."""
    mb = MeshBuilder("HERL_1919_Barn_Exterior", coll, root)
    tb = WALL_EXT_B

    # =======================================================================
    # 1. MASS A1 PERIMETER WALLS (X in [-629.75,-599.13], Y in [-500.05,-484.85])
    # =======================================================================
    # North Brick Wall (Y = -484.85): Portico storefront + 4 planter-bay windows + 2 paired flank windows
    n_ops = [
        (-627.00, -623.90, 0.85, 2.65),   # West flank paired window (V10..V11)
        (-619.25, -618.15, 0.85, 2.65),   # West planter bay left window
        (-617.75, -616.65, 0.85, 2.65),   # West planter bay right window
        (-615.90, -613.25, 0.00, 3.05),   # Central clear-anodized portico storefront
        (-612.45, -611.35, 0.85, 2.65),   # East planter bay left window
        (-610.95, -609.85, 0.85, 2.65),   # East planter bay right window
        (-605.20, -602.10, 0.85, 2.65),   # East flank paired window (V14..V15)
    ]
    mb.wall_x_openings(A1_X0, A1_X1, A1_Y1 - tb, A1_Y1, 0.0, 5.20, n_ops, "brick_1919", "drywall_warm", ext_side="+Y")
    # Populate North F1 openings
    add_barn_window_x(mb, -627.00, -623.90, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 3, 2, full_surround=True)
    add_barn_window_x(mb, -619.25, -618.15, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 1, 2, full_surround=True)
    add_barn_window_x(mb, -617.75, -616.65, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 1, 2, full_surround=True)
    add_glazed_storefront_x(mb, -615.90, -613.25, A1_Y1, A1_Y1 - tb, 0.00, 3.05, "silver_alum", double_door=False)
    add_barn_window_x(mb, -612.45, -611.35, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 1, 2, full_surround=True)
    add_barn_window_x(mb, -610.95, -609.85, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 1, 2, full_surround=True)
    add_barn_window_x(mb, -605.20, -602.10, A1_Y1, A1_Y1 - tb, 0.85, 2.65, 3, 2, full_surround=True)

    # Dark-bronze vertical downspouts flanking portico (S05A)
    for dx in [-621.55, -607.55, -629.55, -599.33]:
        mb.box(dx - 0.04, dx + 0.04, A1_Y1 + 0.01, A1_Y1 + 0.09, 0.0, 5.20, "dark_bronze")

    # 1958 Low-slope dark-bronze North Apron Cover over Y in [-486.15, -484.85] flanking the central hay-hood!
    hay_x0, hay_x1 = -617.12, -610.49
    for ax0, ax1 in [(A1_X0 - 0.10, hay_x0 - 0.004), (hay_x1 + 0.004, A1_X1 + 0.10)]:
        mb.roof_slab_from_quad((ax0, A1_Y1 + 0.08, 5.20), (ax1, A1_Y1 + 0.08, 5.20),
                               (ax1, A1_EAVE_N, 5.38), (ax0, A1_EAVE_N, 5.38),
                               0.18, "dark_bronze", "dark_bronze", "dark_bronze", "X", (ax0, A1_EAVE_N, 5.38))

    # =======================================================================
    # 2. 1958 NORTH 6-PIER CAST-STONE PORTICO ("HERRICK LABORATORIES", S05A)
    # =======================================================================
    px0, px1 = -621.29, -607.86
    py0, py1 = A1_Y1 + 0.002, -482.56
    # Flat cast-stone canopy slab (Z = 3.08..3.36) + dark bronze top flashing
    mb.box(px0, px1, py0, py1, 3.08, 3.36, "limestone_coping")
    mb.box(px0 - 0.02, px1 + 0.02, py0, py1 + 0.02, 3.36, 3.41, "dark_bronze")
    # 6 square cast-stone piers in exact 1-1 --- 1-1 --- 1-1 rhythm (S05A)
    for pcx in [-621.05, -619.95, -616.05, -613.10, -609.20, -608.10]:
        mb.box(pcx - 0.16, pcx + 0.16, py1 - 0.34, py1 - 0.02, 0.0, 3.08, "limestone")
    # Raised cast-stone planter boxes in the 2 wide bays + mulch + manicured evergreen hedges
    for bx0, bx1 in [(-619.77, -616.23), (-612.92, -609.38)]:
        mb.box(bx0, bx1, py1 - 0.86, py1 - 0.04, 0.0, 0.72, "limestone")
        mb.box(bx0 - 0.03, bx1 + 0.03, py1 - 0.90, py1, 0.72, 0.78, "limestone_coping")
        mb.box(bx0 + 0.08, bx1 - 0.08, py1 - 0.78, py1 - 0.12, 0.78, 0.83, "mulch")
        for sx in [bx0 + 0.85, bx1 - 0.85]:
            mb.bevel_pillow(sx - 0.72, sx + 0.72, py1 - 0.72, py1 - 0.18, 0.82, 1.24, "shrub_green", 0.14, 3)
    # Center cast-stone entry walkway & recessed mat (cleanly between center piers -616.05 & -613.10!)
    mb.box(-615.88, -613.27, py0, py1, 0.0, 0.05, "concrete_walk")
    mb.box(-615.40, -613.75, py0 + 0.15, py0 + 1.25, 0.05, 0.068, "entry_mat")
    # Standing 3D Brushed-Aluminum Roof-Edge Letters "HERRICK LABORATORIES" (Z = 3.41..3.74)
    mb.add_3d_letters_north("HERRICK LABORATORIES", 0.5 * (px0 + px1), py1 - 0.04, 3.41, 0.33, 0.05, "brushed_letter")

    # =======================================================================
    # 3. CENTRAL NORTH JERKINHEAD HAY-HOOD CROSS-GABLE (S04, S05A)
    # =======================================================================
    # Flush brick face rising from Z=5.20 to 8.65 with 4-light segmental-arched window opening (X in [-615.25,-612.35], Z in [5.55,6.95])
    hw_x0, hw_x1 = -615.25, -612.35
    hw_z0, hw_z1 = 5.55, 6.95
    mb.wall_x_openings(hay_x0, hay_x1, A1_Y1 - tb, A1_Y1, 5.20, 8.65, [(hw_x0, hw_x1, hw_z0, hw_z1)], "brick_1919", "drywall_warm", ext_side="+Y")
    # Clipped jerkinhead upper brick gable + clean mitered dark-bronze clipped hip roof (matching S05A!)
    hay_xm = 0.5 * (hay_x0 + hay_x1)
    mb.quad_prism_y(A1_Y1 - tb, A1_Y1, [(hay_x0, 8.65), (hay_x1, 8.65), (hay_x1 - 1.30, 9.48), (hay_x0 + 1.30, 9.48)], "brick_1919")
    # Side cheeks connecting hay-hood back into North gambrel slope (Y = -489.65 .. -484.85)
    for sx0, sx1 in [(hay_x0, hay_x0 + tb), (hay_x1 - tb, hay_x1)]:
        mb.quad_prism_x(sx0, sx1, [(A1_Y1 - tb, 5.20), (-489.65, 8.95), (-489.65, 9.40), (A1_Y1 - tb, 8.65)], "brick_1919")
    # 4-light segmental-arched hay-hood window (2 wider center panes, 2 narrower outer panes, radial brick arch hood!)
    add_barn_window_x(mb, hw_x0, hw_x1, A1_Y1, A1_Y1 - tb, hw_z0, hw_z1, 4, 2, "dark_bronze", "limestone")
    # Radial segmental brick soldier arch lintel over hay-hood window
    for i in range(9):
        t0, t1 = i / 9.0, (i + 1) / 9.0
        xa = hw_x0 - 0.08 + t0 * (hw_x1 - hw_x0 + 0.16)
        xb = hw_x0 - 0.08 + t1 * (hw_x1 - hw_x0 + 0.16)
        arch_z = hw_z1 + 0.14 + 0.18 * math.sin(math.pi * 0.5 * (t0 + t1))
        mb.box(xa + 0.003, xb - 0.003, A1_Y1 + 0.002, A1_Y1 + 0.07, hw_z1 + 0.125, arch_z, "brick_1919")
    # Clean unified jerkinhead roof: 2 sloped side quads clipped to meet the front hip cleanly!
    y_hip_top = A1_Y1 - 0.95
    mb.roof_slab_from_quad((hay_x0 - 0.35, A1_Y1 + 0.25, 8.50), (hay_x0 + 1.30, A1_Y1 + 0.25, 9.52),
                           (hay_xm, y_hip_top, 9.95), (hay_x0 - 0.35, -490.40, 8.50),
                           0.16, "shingle_barn", "dark_bronze", "dark_bronze", "Y", (hay_xm, A1_Y1, 9.95))
    # Rear ridge extension of West & East hay-hood slopes from y_hip_top back into A1 upper slope
    mb.roof_slab_from_tri((hay_xm, y_hip_top, 9.95), (hay_xm, -490.40, 9.95), (hay_x0 - 0.35, -490.40, 8.50),
                          0.16, "shingle_barn", "dark_bronze", "dark_bronze", "Y", (hay_xm, A1_Y1, 9.95))
    mb.roof_slab_from_quad((hay_x1 - 1.30, A1_Y1 + 0.25, 9.52), (hay_x1 + 0.35, A1_Y1 + 0.25, 8.50),
                           (hay_x1 + 0.35, -490.40, 8.50), (hay_xm, y_hip_top, 9.95),
                           0.16, "shingle_barn", "dark_bronze", "dark_bronze", "Y", (hay_xm, A1_Y1, 9.95))
    mb.roof_slab_from_tri((hay_xm, y_hip_top, 9.95), (hay_x1 + 0.35, -490.40, 8.50), (hay_xm, -490.40, 9.95),
                          0.16, "shingle_barn", "dark_bronze", "dark_bronze", "Y", (hay_xm, A1_Y1, 9.95))
    # Crisp triangular clipped jerkinhead front hip facet closing the exact triangle between left/right slopes!
    mb.roof_slab_from_tri((hay_x0 + 1.30, A1_Y1 + 0.25, 9.52), (hay_x1 - 1.30, A1_Y1 + 0.25, 9.52),
                          (hay_xm, y_hip_top, 9.95),
                          0.16, "shingle_barn", "dark_bronze", "dark_bronze", "X", (hay_xm, A1_Y1, 9.95))

    # =======================================================================
    # 4. MASS A1 WEST & EAST GAMBREL GABLE END WALLS + OVERHANGING HOODS
    # =======================================================================
    # West wall (X = -629.75): split cleanly at Z=4.55 so F1 hyphen door & F2 windows never overlap in Y!
    w_a1_f1 = [(-489.00, -486.80, F1_SLAB_TOP, 2.55)]
    w_a1_f2 = [
        (-498.10, -496.80, 4.55, 6.15),
        (-493.75, -492.40, 4.55, 6.15),
        (-489.35, -488.05, 4.55, 6.15),
    ]
    mb.wall_y_openings(A1_X0, A1_X0 + tb, A1_Y0 + tb, A1_Y1 - tb, 0.0, 4.55, w_a1_f1, "brick_1919", "drywall_warm", ext_side="-X")
    add_cased_portal_y(mb, -489.00, -486.80, A1_X0, A1_X0 + tb, F1_SLAB_TOP, 2.55)
    mb.wall_y_openings(A1_X0, A1_X0 + tb, A1_Y0 + tb, -486.30, 4.55, 6.15, w_a1_f2, "brick_1919", "drywall_warm", ext_side="-X")
    for wy0, wy1, wz0, wz1 in w_a1_f2:
        add_barn_window_y(mb, wy0, wy1, A1_X0, A1_X0 + tb, wz0, wz1, 2, 2, arch_hood=True)
    # Upper gambrel brick pentagon above Z=6.15
    mb.quad_prism_x(A1_X0, A1_X0 + tb, [
        (-499.30, 6.15), (-486.90, 6.15), (A1_KNUCKLE_N, A1_Z_KNUCKLE - 0.10),
        (A1_RIDGE_Y, A1_Z_RIDGE - 0.10), (A1_KNUCKLE_S, A1_Z_KNUCKLE - 0.10)
    ], "brick_1919")
    # Historic pale-cream double hay-loft panel near West peak (S07)
    mb.box(A1_X0 - 0.04, A1_X0 - 0.002, A1_RIDGE_Y - 0.85, A1_RIDGE_Y + 0.85, 7.65, 9.55, "cream_wood")
    mb.box(A1_X0 - 0.06, A1_X0 - 0.04, A1_RIDGE_Y - 0.03, A1_RIDGE_Y + 0.03, 7.65, 9.55, "dark_bronze")
    # West historic pilaster bump (V58..V60: X in [-630.50,-629.75], Y in [-494.31,-489.80])
    mb.box(-630.50, A1_X0 - 0.002, -494.31, -489.80, 0.0, 4.15, "brick_1919")
    mb.box(-630.56, A1_X0 - 0.002, -494.36, -489.75, 4.15, 4.30, "limestone_coping")

    # East wall (X = -599.13): split cleanly at Z=4.55 so F1 hyphen door & F2 windows never overlap in Y!
    e_a1_f1 = [(-489.00, -486.80, F1_SLAB_TOP, 2.55)]
    e_a1_f2 = [
        (-498.10, -496.80, 4.55, 6.15),
        (-493.75, -492.40, 4.55, 6.15),
        (-489.35, -488.05, 4.55, 6.15),
    ]
    mb.wall_y_openings(A1_X1 - tb, A1_X1, A1_Y0 + tb, A1_Y1 - tb, 0.0, 4.55, e_a1_f1, "brick_1919", "drywall_warm", ext_side="+X")
    add_cased_portal_y(mb, -489.00, -486.80, A1_X1 - tb, A1_X1, F1_SLAB_TOP, 2.55)
    mb.wall_y_openings(A1_X1 - tb, A1_X1, A1_Y0 + tb, -486.30, 4.55, 6.15, e_a1_f2, "brick_1919", "drywall_warm", ext_side="+X")
    for ey0, ey1, ez0, ez1 in e_a1_f2:
        add_barn_window_y(mb, ey0, ey1, A1_X1, A1_X1 - tb, ez0, ez1, 2, 2, arch_hood=True)
    mb.quad_prism_x(A1_X1 - tb, A1_X1, [
        (-499.30, 6.15), (-486.90, 6.15), (A1_KNUCKLE_N, A1_Z_KNUCKLE - 0.10),
        (A1_RIDGE_Y, A1_Z_RIDGE - 0.10), (A1_KNUCKLE_S, A1_Z_KNUCKLE - 0.10)
    ], "brick_1919")
    mb.box(A1_X1 + 0.002, A1_X1 + 0.04, A1_RIDGE_Y - 0.85, A1_RIDGE_Y + 0.85, 7.65, 9.55, "cream_wood")
    # East historic pilaster bump (V31..V33: X in [-599.13,-598.39], Y in [-494.74,-489.95])
    mb.box(A1_X1 + 0.002, -598.39, -494.74, -489.95, 0.0, 4.15, "brick_1919")
    mb.box(A1_X1 + 0.002, -598.33, -494.79, -489.90, 4.15, 4.30, "limestone_coping")

    # Mass A1 South Walls flanking Mass A2 stem (solid behind West Office & East Conference Room; clean drywall interior end returns!)
    mb.box(A1_X0, A2_X0, A1_Y0, A1_Y0 + tb, 0.0, A1_Z_EAVE - 0.23, "brick_1919", face_mats={"+Y": "drywall_warm", "+X": "drywall_warm"})
    mb.box(A2_X1, A1_X1, A1_Y0, A1_Y0 + tb, 0.0, A1_Z_EAVE - 0.23, "brick_1919", face_mats={"+Y": "drywall_warm", "-X": "drywall_warm"})

    # =======================================================================
    # 5. MASS A2 PERIMETER WALLS (N-S GAMBREL STEM: X in [-621.45,-606.25], Y in [-524.91,-500.05])
    # =======================================================================
    # West wall of A2 (cased interior passageways into SW Skylit Machine Shop Mass B1)
    a2_w_ops = [(-516.80, -514.60, F1_SLAB_TOP, 2.50), (-506.60, -504.40, F1_SLAB_TOP, 2.50)]
    mb.wall_y_openings(A2_X0, A2_X0 + tb, A2_Y0, A1_Y0, 0.0, A2_Z_EAVE, a2_w_ops, "brick_1919", "drywall_warm", ext_side="-X")
    for oy0, oy1, oz0, oz1 in a2_w_ops:
        add_cased_portal_y(mb, oy0, oy1, A2_X0, A2_X0 + tb, oz0, oz1)
    # East wall of A2 (cased interior passageways into SE Skylit Chiller Lab Mass B2)
    a2_e_ops = [(-516.80, -514.60, F1_SLAB_TOP, 2.50), (-506.60, -504.40, F1_SLAB_TOP, 2.50)]
    mb.wall_y_openings(A2_X1 - tb, A2_X1, A2_Y0, A1_Y0, 0.0, A2_Z_EAVE, a2_e_ops, "brick_1919", "drywall_warm", ext_side="+X")
    for oy0, oy1, oz0, oz1 in a2_e_ops:
        add_cased_portal_y(mb, oy0, oy1, A2_X1 - tb, A2_X1, oz0, oz1)
    # South Gable Wall of A2 (Y = -524.91): connects to Mass C Reverberation Chamber vault door!
    mb.wall_x_openings(A2_X0 + tb, A2_X1 - tb, A2_Y0, A2_Y0 + tb, 0.0, A2_Z_EAVE,
                       [(-616.00, -613.80, F1_SLAB_TOP, 2.65)], "brick_1919", "drywall_warm", ext_side="-Y")
    # Upper South Gambrel Gable of A2 (Z = 5.35..10.50, rises above Mass C's 7.04m roof!)
    mb.quad_prism_y(A2_Y0, A2_Y0 + tb, [
        (A2_X0, A2_Z_EAVE), (A2_X1, A2_Z_EAVE), (A2_KNUCKLE_E, A2_Z_KNUCKLE - 0.10),
        (A2_RIDGE_X, A2_Z_RIDGE - 0.10), (A2_KNUCKLE_W, A2_Z_KNUCKLE - 0.10)
    ], "brick_1919")

    # =======================================================================
    # 6. TRUE 2-SLOPE E-W GAMBREL ROOF (MASS A1) + 4 SHED DORMERS
    # =======================================================================
    # Exact overhang X range: [-630.30, -598.58]
    rx0, rx1 = A1_X0 - 0.55, A1_X1 + 0.55
    rt = 0.22
    uv_o_n = (rx0, A1_RIDGE_Y, A1_Z_RIDGE)
    # North Upper Slope (uninterrupted except at hay-hood center peak)
    mb.roof_slab_from_quad((rx0, A1_KNUCKLE_N, A1_Z_KNUCKLE), (rx1, A1_KNUCKLE_N, A1_Z_KNUCKLE),
                           (rx1, A1_RIDGE_Y, A1_Z_RIDGE), (rx0, A1_RIDGE_Y, A1_Z_RIDGE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    # North Lower Steep Slope — split cleanly around 2 North Shed Dormers & Central Hay-Hood!
    nd1 = (-624.34, -618.53)
    nd2 = (-609.09, -603.24)
    n_solid_x = [(rx0, nd1[0]), (nd1[1], hay_x0), (hay_x1, nd2[0]), (nd2[1], rx1)]
    for sx0, sx1 in n_solid_x:
        mb.roof_slab_from_quad((sx0, A1_EAVE_N, A1_Z_EAVE), (sx1, A1_EAVE_N, A1_Z_EAVE),
                               (sx1, A1_KNUCKLE_N, A1_Z_KNUCKLE), (sx0, A1_KNUCKLE_N, A1_Z_KNUCKLE),
                               rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    # Lower roof apron BELOW the two North shed dormers (from eave Y=-486.15 up to dormer front Y=-487.90)
    for dx0, dx1 in [nd1, nd2]:
        z_df = z_gambrel_a1(-487.90)
        mb.roof_slab_from_quad((dx0, A1_EAVE_N, A1_Z_EAVE), (dx1, A1_EAVE_N, A1_Z_EAVE),
                               (dx1, -487.90, z_df), (dx0, -487.90, z_df),
                               rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)

    # South Slopes of Mass A1 + Cruciform Mass A2 N-S Gambrel Roof — EXACT 45-DEG WATERTIGHT VALLEY MITER (0 gaps, 0 sky leaks!)
    sd1 = (-624.30, -618.01)
    sd2 = (-609.31, -603.31)
    a2_ry0 = A2_Y0 - 0.44
    uv_o_a2 = (A2_RIDGE_X, a2_ry0, A2_Z_RIDGE)

    # A1 South Upper West & East trapezoids mitered cleanly along exact valley crease (A2_RIDGE_X, A1_RIDGE_Y) -> (A2_KNUCKLE_W/E, A1_KNUCKLE_S)!
    mb.roof_slab_from_quad((rx0, A1_RIDGE_Y, A1_Z_RIDGE), (A2_RIDGE_X, A1_RIDGE_Y, A1_Z_RIDGE),
                           (A2_KNUCKLE_W, A1_KNUCKLE_S, A1_Z_KNUCKLE), (rx0, A1_KNUCKLE_S, A1_Z_KNUCKLE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    mb.roof_slab_from_quad((A2_RIDGE_X, A1_RIDGE_Y, A1_Z_RIDGE), (rx1, A1_RIDGE_Y, A1_Z_RIDGE),
                           (rx1, A1_KNUCKLE_S, A1_Z_KNUCKLE), (A2_KNUCKLE_E, A1_KNUCKLE_S, A1_Z_KNUCKLE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)

    # A1 South Lower Steep Slope outside South Dormers + exact valley-mitered inner wedges meeting A2!
    mb.roof_slab_from_quad((rx0, A1_KNUCKLE_S, A1_Z_KNUCKLE), (sd1[0], A1_KNUCKLE_S, A1_Z_KNUCKLE),
                           (sd1[0], A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14), (rx0, A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    mb.roof_slab_from_quad((sd2[1], A1_KNUCKLE_S, A1_Z_KNUCKLE), (rx1, A1_KNUCKLE_S, A1_Z_KNUCKLE),
                           (rx1, A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14), (sd2[1], A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    # Valley-mitered A1 South Lower triangles closing the exact triangle between each South Dormer & A2 valley!
    mb.roof_slab_from_tri((A2_X0 - 0.10, A1_KNUCKLE_S, A1_Z_KNUCKLE), (A2_KNUCKLE_W, A1_KNUCKLE_S, A1_Z_KNUCKLE),
                          (A2_X0 - 0.10, A1_EAVE_S, A1_Z_EAVE),
                          rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    mb.roof_slab_from_tri((A2_KNUCKLE_E, A1_KNUCKLE_S, A1_Z_KNUCKLE), (A2_X1 + 0.10, A1_KNUCKLE_S, A1_Z_KNUCKLE),
                          (A2_X1 + 0.10, A1_EAVE_S, A1_Z_EAVE),
                          rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)
    # Lower apron below South dormers
    for dx0, dx1 in [(sd1[0], A2_X0 - 0.10), (A2_X1 + 0.10, sd2[1])]:
        z_df = z_gambrel_a1(-498.30)
        mb.roof_slab_from_quad((dx0, -498.30, z_df), (dx1, -498.30, z_df),
                               (dx1, A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14), (dx0, A1_EAVE_S - 0.16, A1_Z_EAVE - 0.14),
                               rt, "shingle_barn", "barn_timber", "dark_bronze", "X", uv_o_n)

    # A2 West Upper & East Upper trapezoids mitered edge-to-edge along the exact valley crease!
    mb.roof_slab_from_quad((A2_KNUCKLE_W, A1_KNUCKLE_S, A2_Z_KNUCKLE), (A2_RIDGE_X, A1_RIDGE_Y, A2_Z_RIDGE),
                           (A2_RIDGE_X, a2_ry0, A2_Z_RIDGE), (A2_KNUCKLE_W, a2_ry0, A2_Z_KNUCKLE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "Y", uv_o_a2)
    mb.roof_slab_from_quad((A2_RIDGE_X, A1_RIDGE_Y, A2_Z_RIDGE), (A2_KNUCKLE_E, A1_KNUCKLE_S, A2_Z_KNUCKLE),
                           (A2_KNUCKLE_E, a2_ry0, A2_Z_KNUCKLE), (A2_RIDGE_X, a2_ry0, A2_Z_RIDGE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "Y", uv_o_a2)
    # A2 West Lower & East Lower trapezoids mitered edge-to-edge along exact lower valley crease!
    mb.roof_slab_from_quad((A2_X0 - 0.10, A1_EAVE_S, A2_Z_EAVE), (A2_KNUCKLE_W, A1_KNUCKLE_S, A2_Z_KNUCKLE),
                           (A2_KNUCKLE_W, a2_ry0, A2_Z_KNUCKLE), (A2_X0 - 0.10, a2_ry0, A2_Z_EAVE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "Y", uv_o_a2)
    mb.roof_slab_from_quad((A2_KNUCKLE_E, A1_KNUCKLE_S, A2_Z_KNUCKLE), (A2_X1 + 0.10, A1_EAVE_S, A2_Z_EAVE),
                           (A2_X1 + 0.10, a2_ry0, A2_Z_EAVE), (A2_KNUCKLE_E, a2_ry0, A2_Z_KNUCKLE),
                           rt, "shingle_barn", "barn_timber", "dark_bronze", "Y", uv_o_a2)

    # Ridge caps along A1 & A2 (cleanly inset 15mm at gable ends & raised above roof plane for 0 SAT!)
    mb.box(rx0 + 0.015, rx1 - 0.015, A1_RIDGE_Y - 0.16, A1_RIDGE_Y + 0.16, A1_Z_RIDGE + 0.008, A1_Z_RIDGE + 0.11, "dark_bronze")
    mb.box(A2_RIDGE_X - 0.16, A2_RIDGE_X + 0.16, a2_ry0 + 0.015, A1_RIDGE_Y - 0.17, A2_Z_RIDGE + 0.008, A2_Z_RIDGE + 0.11, "dark_bronze")

    # 4 Shed Dormers (2 North + 2 South on Mass A1, dark-bronze cheeks + 4-unit horizontal ribbon windows + shingle shed roofs!)
    def add_shed_dormer(dx0, dx1, north=True):
        if north:
            yf, yb = -487.90, A1_KNUCKLE_N - 0.10
            z_base = z_gambrel_a1(yf)
            z_front_top = 8.92
            z_back_top = 9.34
            # Front wall with 4-unit ribbon window opening (Z=7.75..8.58)
            mb.wall_x_openings(dx0 + 0.02, dx1 - 0.02, yf - 0.22, yf, z_base, z_front_top,
                               [(dx0 + 0.32, dx1 - 0.32, 7.68, 8.58)], "dark_bronze", "drywall_warm", ext_side="+Y")
            add_barn_window_x(mb, dx0 + 0.32, dx1 - 0.32, yf, yf - 0.22, 7.68, 8.58, 4, 1, "dark_bronze", "dark_bronze")
            # Left & Right cheek walls
            for cx0, cx1 in [(dx0 + 0.02, dx0 + 0.24), (dx1 - 0.24, dx1 - 0.02)]:
                mb.quad_prism_x(cx0, cx1, [(yb, A1_Z_KNUCKLE - 0.15), (yf - 0.22, z_base), (yf - 0.22, z_front_top), (yb, z_back_top)], "dark_bronze")
            # Shed shingle roof cap overhanging 0.22 m front, 0.08 m past cheek back (0 same-facing cheek-roof back!)
            mb.roof_slab_from_quad((dx0 - 0.14, yf + 0.24, z_front_top + 0.02), (dx1 + 0.14, yf + 0.24, z_front_top + 0.02),
                                   (dx1 + 0.14, yb - 0.08, z_back_top + 0.08), (dx0 - 0.14, yb - 0.08, z_back_top + 0.08),
                                   0.16, "shingle_barn", "dark_bronze", "dark_bronze", "X", (dx0, yb, z_back_top))
        else:
            yf, yb = -498.30, A1_KNUCKLE_S + 0.10
            z_base = z_gambrel_a1(yf)
            z_front_top = 8.85
            z_back_top = 9.25
            mb.wall_x_openings(dx0 + 0.02, dx1 - 0.02, yf, yf + 0.22, z_base, z_front_top,
                               [(dx0 + 0.32, dx1 - 0.32, 7.68, 8.55)], "dark_bronze", "drywall_warm", ext_side="-Y")
            add_barn_window_x(mb, dx0 + 0.32, dx1 - 0.32, yf, yf + 0.22, 7.68, 8.55, 4, 1, "dark_bronze", "dark_bronze")
            for cx0, cx1 in [(dx0 + 0.02, dx0 + 0.24), (dx1 - 0.24, dx1 - 0.02)]:
                mb.quad_prism_x(cx0, cx1, [(yf + 0.22, z_base), (yb, A1_Z_KNUCKLE - 0.15), (yb, z_back_top), (yf + 0.22, z_front_top)], "dark_bronze")
            mb.roof_slab_from_quad((dx0 - 0.04, yb + 0.08, z_back_top + 0.08), (dx1 + 0.04, yb + 0.08, z_back_top + 0.08),
                                   (dx1 + 0.04, yf - 0.24, z_front_top + 0.02), (dx0 - 0.04, yf - 0.24, z_front_top + 0.02),
                                   0.16, "shingle_barn", "dark_bronze", "dark_bronze", "X", (dx0, yb, z_back_top))

    add_shed_dormer(nd1[0], nd1[1], north=True)
    add_shed_dormer(nd2[0], nd2[1], north=True)
    # South dormers positioned cleanly outside Mass A2 stem
    add_shed_dormer(sd1[0], A2_X0 - 0.10, north=False)
    add_shed_dormer(A2_X1 + 0.10, sd2[1], north=False)

    # 2 Small Triangular Gabled Attic Vent Dormers on Mass A2 East Slope (S01/S02)
    for ay in [-502.5, -510.5]:
        mb.box(A2_KNUCKLE_E - 0.55, A2_KNUCKLE_E + 0.55, ay - 0.72, ay + 0.72, 8.40, 9.15, "dark_bronze")
        mb.box(A2_KNUCKLE_E + 0.55, A2_KNUCKLE_E + 0.62, ay - 0.55, ay + 0.55, 8.52, 9.04, "rtu_louver")
        mb.roof_slab_from_quad((A2_KNUCKLE_E - 0.65, ay + 0.85, 9.05), (A2_KNUCKLE_E + 0.70, ay + 0.85, 9.05),
                               (A2_KNUCKLE_E + 0.70, ay, 9.65), (A2_KNUCKLE_E - 0.65, ay, 9.65),
                               0.12, "shingle_barn", "dark_bronze", "dark_bronze", "X", (A2_KNUCKLE_E, ay, 9.65))
        mb.roof_slab_from_quad((A2_KNUCKLE_E - 0.65, ay, 9.65), (A2_KNUCKLE_E + 0.70, ay, 9.65),
                               (A2_KNUCKLE_E + 0.70, ay - 0.85, 9.05), (A2_KNUCKLE_E - 0.65, ay - 0.85, 9.05),
                               0.12, "shingle_barn", "dark_bronze", "dark_bronze", "X", (A2_KNUCKLE_E, ay, 9.65))

    # =======================================================================
    # 7. CENTRAL BELL-CAST LOUVERED CUPOLA & LIGHTNING SPIRE (S03, S05A)
    # =======================================================================
    cx, cy = A2_RIDGE_X, A1_RIDGE_Y - 0.06
    # Stepped flashed curb seated firmly on ridge (Z = 10.10..10.62)
    mb.box(cx - 1.40, cx + 1.40, cy - 1.35, cy + 1.35, 10.10, 10.62, "dark_bronze")
    # Louvered shaft core (2.68 x 2.58 m, Z = 10.62..11.65)
    mb.box(cx - 1.34, cx + 1.34, cy - 1.29, cy + 1.29, 10.62, 11.65, "dark_bronze")
    # Recessed louver banks on all 4 cupola faces
    for lz in [10.80, 10.96, 11.12, 11.28, 11.44]:
        mb.box(cx - 1.02, cx + 1.02, cy + 1.292, cy + 1.34, lz, lz + 0.08, "rtu_louver")
        mb.box(cx - 1.02, cx + 1.02, cy - 1.34, cy - 1.292, lz, lz + 0.08, "rtu_louver")
        mb.box(cx - 1.39, cx - 1.342, cy - 0.96, cy + 0.96, lz, lz + 0.08, "rtu_louver")
        mb.box(cx + 1.342, cx + 1.39, cy - 0.96, cy + 0.96, lz, lz + 0.08, "rtu_louver")
    # Overhanging cupola soffit cornice (3.34 x 3.24 m, Z = 11.65..11.86)
    mb.box(cx - 1.67, cx + 1.67, cy - 1.62, cy + 1.62, 11.65, 11.86, "dark_bronze")
    # Concave bell-cast 4-sided red-brown shingle spire cap (5 stacked frusta -> apex 13.15 m!)
    bell_rings = [
        (11.86, 3.30, 3.20),
        (12.06, 2.55, 2.48),
        (12.30, 1.85, 1.80),
        (12.58, 1.20, 1.16),
        (12.88, 0.56, 0.54),
        (13.15, 0.00, 0.00),
    ]
    for i in range(len(bell_rings) - 1):
        z0, w0, d0 = bell_rings[i]
        z1, w1, d1 = bell_rings[i + 1]
        mb.pyramid_frustum(cx, cy, z0, z1, w0, d0, w1, d1, "shingle_barn", cap_top=(i < len(bell_rings) - 2))
    # Copper/bronze finial ball + lightning rod spire to Z = 14.55 m
    mb.cyl(cx, cy, 13.10, 13.38, 0.14, "copper_finial", 16, radius_top=0.14)
    mb.cyl(cx, cy, 13.38, 14.55, 0.028, "copper_finial", 12, radius_top=0.010)

    return mb.finalize()


def build_skylit_wings_and_reverb_block(coll, root):
    """Mass B1 (SW 1919 Skylit Wing), Mass B2 (SE 1919 Skylit Wing) & Mass C (1974 Windowless Reverberation Block)."""
    mb = MeshBuilder("HERL_South_Labs_Exterior", coll, root)
    tb = WALL_EXT_B
    tc = WALL_EXT_C

    # =======================================================================
    # 1. MASS B1: 1919 SW 1-STORY SKYLIT WING (MACHINE SHOP, 4.7-deg EPDM ROOF)
    # =======================================================================
    # West wall (X = -632.98, V55->V56): 5 segmental-arched 1919 openings (4 paired windows + 1 south door, S07)
    b1_w_ops = [
        (-518.60, -517.30, 0.00, 2.35),   # South arched service door
        (-515.40, -513.50, 1.05, 2.65),
        (-511.20, -509.30, 1.05, 2.65),
        (-507.00, -505.10, 1.05, 2.65),
        (-502.80, -500.90, 1.05, 2.65),
    ]
    mb.wall_y_openings(B1_X0, B1_X0 + tb, B1_Y0, B1_Y1, 0.0, B1_Z_W + 0.24, b1_w_ops, "brick_1919", "cmu_white", ext_side="-X")
    add_service_door_y(mb, -518.60, -517.30, B1_X0, B1_X0 + tb, 0.00, 2.35, "dark_bronze")
    for by0, by1, bz0, bz1 in b1_w_ops[1:]:
        add_barn_window_y(mb, by0, by1, B1_X0, B1_X0 + tb, bz0, bz1, 2, 2, arch_hood=True)
    # North sloped parapet wall (starts cleanly at B1_X0+tb to avoid West wall corner overlap!)
    mb.quad_prism_y(B1_Y1 - tb, B1_Y1, [(B1_X0 + tb, 0.0), (A1_X0, 0.0), (A1_X0, z_b1_roof(A1_X0) + 0.24), (B1_X0 + tb, B1_Z_W + 0.24)], "brick_1919")
    # South sloped parapet wall (starts cleanly at B1_X0+tb!)
    mb.wall_x_openings(B1_X0 + tb, B1_X1, B1_Y0, B1_Y0 + tb, 0.0, B1_Z_W, [(-627.00, -624.80, F1_SLAB_TOP, 2.40)], "brick_1919", "cmu_white", ext_side="-Y")
    mb.quad_prism_y(B1_Y0, B1_Y0 + tb, [(B1_X0 + tb, B1_Z_W), (B1_X1, B1_Z_W), (B1_X1, B1_Z_E + 0.24), (B1_X0 + tb, B1_Z_W + 0.24)], "brick_1919")
    # West coping along B1 parapet (stops cleanly at B1_X0+tb clear of sloped North/South parapets!)
    mb.box(B1_X0 - 0.03, B1_X0 + tb, B1_Y0 - 0.03, B1_Y1 + 0.03, B1_Z_W + 0.24, B1_Z_W + 0.36, "limestone_coping")

    # B1 Outward-Sloping EPDM Shed Roof — CUT CLEANLY OPEN AROUND SW GABLED SKYLIGHT (clamped south of A1_Y0 for X>=A1_X0!)
    sk1_x0, sk1_x1 = -627.80, -624.50
    sk1_y0, sk1_y1 = -509.50, -505.70
    b1_roof_strips = [
        (B1_X0 + tb, B1_X1, B1_Y0 + tb, sk1_y0),
        (B1_X0 + tb, A1_X0, sk1_y1, B1_Y1 - tb),
        (A1_X0, B1_X1, sk1_y1, A1_Y0),
        (B1_X0 + tb, sk1_x0, sk1_y0, sk1_y1),
        (sk1_x1, B1_X1, sk1_y0, sk1_y1),
    ]
    for rx0, rx1, ry0, ry1 in b1_roof_strips:
        mb.roof_slab_from_quad((rx0, ry0, z_b1_roof(rx0)), (rx1, ry0, z_b1_roof(rx1)),
                               (rx1, ry1, z_b1_roof(rx1)), (rx0, ry1, z_b1_roof(rx0)),
                               0.20, "epdm_roof", "metal_deck", "dark_bronze", "Y", (rx0, ry0, B1_Z_E))

    # Cut-Through SW Gabled Glass Skylight (2x3 panes, ridge Z = 5.14 m, curb inset 3mm from opening!)
    def add_gabled_skylight(sx0, sx1, sy0, sy1, z_curb_base, z_curb_top, z_ridge):
        cw = 0.08
        # Raised dark-bronze insulated skylight curb (4 walls)
        mb.box(sx0 + 0.003, sx0 + cw, sy0 + 0.003, sy1 - 0.003, z_curb_base, z_curb_top, "dark_bronze")
        mb.box(sx1 - cw, sx1 - 0.003, sy0 + 0.003, sy1 - 0.003, z_curb_base, z_curb_top, "dark_bronze")
        mb.box(sx0 + cw + 0.002, sx1 - cw - 0.002, sy0 + 0.003, sy0 + cw, z_curb_base, z_curb_top, "dark_bronze")
        mb.box(sx0 + cw + 0.002, sx1 - cw - 0.002, sy1 - cw, sy1 - 0.003, z_curb_base, z_curb_top, "dark_bronze")
        xm = 0.5 * (sx0 + sx1)
        # End gable glass triangles + dark-bronze frame
        mb.quad_prism_y(sy0 + 0.02, sy0 + 0.06, [(sx0 + 0.04, z_curb_top), (sx1 - 0.04, z_curb_top), (xm, z_ridge)], "glass_clear")
        mb.quad_prism_y(sy1 - 0.06, sy1 - 0.02, [(sx0 + 0.04, z_curb_top), (sx1 - 0.04, z_curb_top), (xm, z_ridge)], "glass_clear")
        # 2x3 pitched clear-glass skylight roof panes + ridge & rafter mullions
        mb.box(xm - 0.035, xm + 0.035, sy0, sy1, z_ridge - 0.03, z_ridge + 0.04, "dark_bronze")
        n_bays = 3
        dy = (sy1 - sy0 - 0.08) / n_bays
        for i in range(n_bays):
            py0 = sy0 + 0.04 + i * dy + 0.025
            py1 = sy0 + 0.04 + (i + 1) * dy - 0.025
            mb.roof_slab_from_quad((sx0 + 0.03, py0, z_curb_top + 0.02), (xm - 0.038, py0, z_ridge - 0.01),
                                   (xm - 0.038, py1, z_ridge - 0.01), (sx0 + 0.03, py1, z_curb_top + 0.02),
                                   0.025, "glass_clear", "glass_clear", "dark_bronze", "Y", (xm, py0, z_ridge))
            mb.roof_slab_from_quad((xm + 0.038, py0, z_ridge - 0.01), (sx1 - 0.03, py0, z_curb_top + 0.02),
                                   (sx1 - 0.03, py1, z_curb_top + 0.02), (xm + 0.038, py1, z_ridge - 0.01),
                                   0.025, "glass_clear", "glass_clear", "dark_bronze", "Y", (xm, py0, z_ridge))
            if i < n_bays - 1:
                my = sy0 + 0.04 + (i + 1) * dy
                mb.roof_slab_from_quad((sx0 + 0.02, my - 0.022, z_curb_top + 0.03), (xm - 0.038, my - 0.022, z_ridge),
                                       (xm - 0.038, my + 0.022, z_ridge), (sx0 + 0.02, my + 0.022, z_curb_top + 0.03),
                                       0.045, "dark_bronze", "dark_bronze", "dark_bronze", "Y", (xm, my, z_ridge))
                mb.roof_slab_from_quad((xm + 0.038, my - 0.022, z_ridge), (sx1 - 0.02, my - 0.022, z_curb_top + 0.03),
                                       (sx1 - 0.02, my + 0.022, z_curb_top + 0.03), (xm + 0.038, my + 0.022, z_ridge),
                                       0.045, "dark_bronze", "dark_bronze", "dark_bronze", "Y", (xm, my, z_ridge))

    add_gabled_skylight(sk1_x0, sk1_x1, sk1_y0, sk1_y1, z_b1_roof(sk1_x0) - 0.20, 4.38, 5.14)

    # SW/SE Transition Link (V53..V54: X in [-629.15,-621.45], Y in [-524.91,-520.12], H=3.85m)
    mb.box(-629.15, -629.15 + tb, C_Y1, B1_Y0 - 0.002, 0.0, 3.85, "brick_1919", face_mats={"+X": "cmu_white"})
    mb.box(-629.15 + tb, B1_X1, C_Y1, B1_Y0 - 0.002, 3.55, 3.78, "epdm_roof", face_mats={"-Z": "metal_deck"})
    mb.box(-629.18, -629.15 + tb + 0.03, C_Y1, B1_Y0, 3.85, 3.96, "limestone_coping")
    mb.box(-629.15 + tb, B1_X1, C_Y1, B1_Y0, 0.0, F1_SLAB_TOP, "shop_concrete")

    # =======================================================================
    # 2. MASS B2: 1919 SE 1-STORY SKYLIT WING (CHILLER / CALIBRATION LAB)
    # =======================================================================
    # East wall (X = -596.20) w/ 2 small windows + 2 exterior mechanical alcoves (V37..V38 & V41..V42)
    b2_e_ops = [(-518.20, -516.30, 1.05, 2.65), (-503.40, -501.50, 1.05, 2.65)]
    mb.wall_y_openings(B2_X1 - tb, B2_X1, B2_Y0, B2_Y1, 0.0, B2_Z_E + 0.24, b2_e_ops, "brick_1919", "cmu_white", ext_side="+X")
    for by0, by1, bz0, bz1 in b2_e_ops:
        add_barn_window_y(mb, by0, by1, B2_X1, B2_X1 - tb, bz0, bz1, 2, 2, arch_hood=True)
    # 2 East mechanical brick alcoves matching FID 246 V37..V38 and V41..V42
    mb.box(B2_X1 + 0.002, -593.81, -506.48, -505.05, 0.0, 3.25, "brick_1919")
    mb.box(B2_X1 + 0.002, -593.76, -506.53, -505.00, 3.25, 3.38, "limestone_coping")
    mb.box(B2_X1 + 0.002, -594.59, -513.61, -509.71, 0.0, 3.25, "brick_1919")
    mb.box(B2_X1 + 0.002, -594.54, -513.66, -509.66, 3.25, 3.38, "limestone_coping")
    # North sloped parapet wall (ends cleanly at B2_X1-tb to avoid East wall corner overlap!)
    mb.quad_prism_y(B2_Y1 - tb, B2_Y1, [(A1_X1, 0.0), (B2_X1 - tb, 0.0), (B2_X1 - tb, B2_Z_E + 0.24), (A1_X1, z_b2_roof(A1_X1) + 0.24)], "brick_1919")
    # South wall (V44..V45, S06): dark-bronze 2-pane window + white rectangular plaque + dark-bronze service door!
    b2_s_ops = [(-604.40, -602.40, 1.05, 2.55), (-598.80, -597.65, 0.00, 2.25)]
    mb.wall_x_openings(B2_X0, B2_X1 - tb, B2_Y0, B2_Y0 + tb, 0.0, B2_Z_E, b2_s_ops, "brick_1919", "cmu_white", ext_side="-Y")
    mb.quad_prism_y(B2_Y0, B2_Y0 + tb, [(B2_X0, B2_Z_E), (B2_X1 - tb, B2_Z_E), (B2_X1 - tb, B2_Z_E + 0.24), (B2_X0, B2_Z_W + 0.24)], "brick_1919")
    add_barn_window_x(mb, -604.40, -602.40, B2_Y0, B2_Y0 + tb, 1.05, 2.55, 2, 1, "dark_bronze", "limestone")
    add_service_door_x(mb, -598.80, -597.65, B2_Y0, B2_Y0 + tb, 0.00, 2.25, "dark_bronze")
    # White rectangular exterior utility plaque (S06) right between window & service door
    mb.box_uv01(-601.55, -600.15, B2_Y0 - 0.035, B2_Y0 - 0.003, 1.55, 2.25, "-Y", "ext_plaque", "dark_bronze")
    mb.box(B2_X1 - tb, B2_X1 + 0.03, B2_Y0 - 0.03, B2_Y1 + 0.03, B2_Z_E + 0.24, B2_Z_E + 0.36, "limestone_coping")

    # B2 Outward-Sloping EPDM Shed Roof — CUT CLEANLY OPEN AROUND SE GABLED SKYLIGHT (clamped south of A1_Y0 for X<=A1_X1!)
    sk2_x0, sk2_x1 = -603.40, -600.20
    sk2_y0, sk2_y1 = -509.60, -505.80
    b2_roof_strips = [
        (B2_X0, B2_X1 - tb, B2_Y0 + tb, sk2_y0),
        (B2_X0, A1_X1, sk2_y1, A1_Y0),
        (A1_X1, B2_X1 - tb, sk2_y1, B2_Y1 - tb),
        (B2_X0, sk2_x0, sk2_y0, sk2_y1),
        (sk2_x1, B2_X1 - tb, sk2_y0, sk2_y1),
    ]
    for rx0, rx1, ry0, ry1 in b2_roof_strips:
        mb.roof_slab_from_quad((rx0, ry0, z_b2_roof(rx0)), (rx1, ry0, z_b2_roof(rx1)),
                               (rx1, ry1, z_b2_roof(rx1)), (rx0, ry1, z_b2_roof(rx0)),
                               0.20, "epdm_roof", "metal_deck", "dark_bronze", "Y", (rx0, ry0, B2_Z_W))
    add_gabled_skylight(sk2_x0, sk2_x1, sk2_y0, sk2_y1, z_b2_roof(sk2_x1) - 0.20, 4.42, 5.22)

    # =======================================================================
    # 3. MASS C: 1974 2-STORY WINDOWLESS SOUTH REVERBERATION BLOCK (H=7.04m)
    # =======================================================================
    # ZERO windows! Solid acoustic brick-clad concrete block (V48..V53)
    # South wall (completely windowless!)
    mb.box(C_X0, C_X1, C_Y0, C_Y0 + tc, 0.0, C_H_PARA, "brick_1957", face_mats={"+Y": "concrete_reverb"})
    # East wall (completely windowless!)
    mb.box(C_X1 - tc, C_X1, C_Y0 + tc, C_Y1, 0.0, C_H_PARA, "brick_1957", face_mats={"-X": "concrete_reverb"})
    # West wall: high-bay acoustic loading door (Y in [-532.8, -529.2], Z in [0.0, 3.60])
    mb.wall_y_openings(C_X0, C_X0 + tc, C_Y0 + tc, C_Y1, 0.0, C_H_PARA,
                       [(-532.80, -529.20, 0.0, 3.60)], "brick_1957", "concrete_reverb", ext_side="-X")
    # Heavy-duty insulated acoustic double steel loading door on West face
    mb.box(C_X0 + 0.08, C_X0 + 0.24, -532.78, -531.02, 0.02, 3.56, "dark_bronze")
    mb.box(C_X0 + 0.08, C_X0 + 0.24, -530.98, -529.22, 0.02, 3.56, "dark_bronze")
    mb.box(C_X0 + 0.03, C_X0 + 0.08, -531.18, -531.08, 1.15, 1.65, "stainless")
    mb.box(C_X0 + 0.03, C_X0 + 0.08, -530.92, -530.82, 1.15, 1.65, "stainless")
    # North wall of Mass C (outside A2, plus upper portion above A2 doorway)
    mb.box(C_X0 + tc, A2_X0, C_Y1 - tc, C_Y1, 0.0, C_H_PARA, "brick_1957", face_mats={"-Y": "concrete_reverb"})
    mb.box(A2_X0, C_X1 - tc, C_Y1 - tc, C_Y1, 0.0, C_H_PARA, "concrete_reverb",
           face_mats={"+Y": "drywall_warm"}) if False else None
    # Cut North wall of Mass C cleanly at the Reverberation Vault Door opening (X in [-616.0,-613.8], Z in [0.08,2.65])!
    mb.wall_x_openings(A2_X0, C_X1 - tc, C_Y1 - tc, C_Y1, 0.0, C_H_PARA,
                       [(-616.00, -613.80, F1_SLAB_TOP, 2.65)], "brick_1957", "concrete_reverb", ext_side="+Y")
    # Ballasted flat roof + concrete acoustic ceiling deck (Z = 6.60..6.94) + light cast-stone coping
    mb.box(C_X0 + tc, C_X1 - tc, C_Y0 + tc, C_Y1 - tc, 6.60, C_H_ROOF, "ballast_roof",
           face_mats={"-Z": "concrete_reverb"})
    mb.box(C_X0 - 0.035, C_X1 + 0.035, C_Y0 - 0.035, C_Y0 + tc + 0.035, C_H_PARA, C_H_COPE, "limestone_coping")
    mb.box(C_X0 - 0.035, C_X1 + 0.035, C_Y1 - tc - 0.035, C_Y1 - 0.002, C_H_PARA, C_H_COPE, "limestone_coping")
    mb.box(C_X0 - 0.035, C_X0 + tc + 0.035, C_Y0 + tc + 0.037, C_Y1 - tc - 0.037, C_H_PARA, C_H_COPE, "limestone_coping")
    mb.box(C_X1 - tc - 0.035, C_X1 + 0.035, C_Y0 + tc + 0.037, C_Y1 - tc - 0.037, C_H_PARA, C_H_COPE, "limestone_coping")
    # 2 West rooftop mechanical curbs (H = 7.87 m) + cylindrical acoustic exhaust silencer (S01 LiDAR)
    for my0, my1 in [(-533.8, -531.6), (-529.8, -527.6)]:
        mb.box(-628.6, -626.2, my0, my1, C_H_ROOF, 7.87, "rtu_offwhite")
        mb.box(-628.64, -626.16, my0 - 0.04, my1 + 0.04, 7.87, 7.93, "silver_alum")
    mb.cyl(-624.4, -530.5, C_H_ROOF, 7.75, 0.36, "silver_alum", 16)

    return mb.finalize()


# ---------------------------------------------------------------------------
# INTERIOR FURNITURE, FIXTURE & LAB EQUIPMENT HELPERS (ALL GROUNDED, 0 CLIP)
# ---------------------------------------------------------------------------
def add_baseboard_x(mb, x0, x1, y_wall, normal_dir, z_floor=F1_SLAB_TOP, h=0.11, thick=0.016):
    """Continuous satin-white baseboard along an E-W wall (inset 20mm at room corners for 0 corner SAT!)."""
    if x1 - x0 <= 0.06:
        return
    if normal_dir > 0:
        mb.box(x0 + 0.022, x1 - 0.022, y_wall + 0.001, y_wall + thick, z_floor, z_floor + h, "baseboard_white")
    else:
        mb.box(x0 + 0.022, x1 - 0.022, y_wall - thick, y_wall - 0.001, z_floor, z_floor + h, "baseboard_white")

def add_baseboard_y(mb, y0, y1, x_wall, normal_dir, z_floor=F1_SLAB_TOP, h=0.11, thick=0.016):
    if y1 - y0 <= 0.06:
        return
    if normal_dir > 0:
        mb.box(x_wall + 0.001, x_wall + thick, y0 + 0.022, y1 - 0.022, z_floor, z_floor + h, "baseboard_white")
    else:
        mb.box(x_wall - thick, x_wall - 0.001, y0 + 0.022, y1 - 0.022, z_floor, z_floor + h, "baseboard_white")

def add_office_desk(mb, cx, cy, z0, facing="+Y", screen_mat="spectrum_screen"):
    """Walnut research desk + dual monitors + ergonomic beveled chair (grounded at z0)."""
    # Desk footprint: 1.50m wide x 0.76m deep, height 0.74m
    if facing in ("+Y", "-Y"):
        dx, dy = 0.75, 0.38
        mb.box(cx - dx, cx + dx, cy - dy, cy + dy, z0 + 0.70, z0 + 0.74, "walnut")
        # Side leg panels & modest back panel
        mb.box(cx - dx + 0.03, cx - dx + 0.08, cy - dy + 0.04, cy + dy - 0.04, z0, z0 + 0.70, "black_steel")
        mb.box(cx + dx - 0.42, cx + dx - 0.03, cy - dy + 0.04, cy + dy - 0.04, z0, z0 + 0.70, "walnut")
        # Monitor stand & screen facing toward the chair
        my = cy - 0.22 if facing == "+Y" else cy + 0.22
        mb.box(cx - 0.14, cx + 0.14, my - 0.08, my + 0.08, z0 + 0.74, z0 + 0.76, "black_steel")
        mb.box(cx - 0.03, cx + 0.03, my - 0.03, my + 0.03, z0 + 0.76, z0 + 0.88, "black_steel")
        ff = "+Y" if facing == "+Y" else "-Y"
        mb.box_uv01(cx - 0.34, cx + 0.34, my - 0.025, my + 0.025, z0 + 0.88, z0 + 1.24, ff, screen_mat, "rack_black")
        # Ergonomic smooth-beveled chair
        chy = cy + 0.62 if facing == "+Y" else cy - 0.62
        add_office_chair(mb, cx, chy, z0, facing=("-Y" if facing == "+Y" else "+Y"))
    else:
        dx, dy = 0.38, 0.75
        mb.box(cx - dx, cx + dx, cy - dy, cy + dy, z0 + 0.70, z0 + 0.74, "walnut")
        mb.box(cx - dx + 0.04, cx + dx - 0.04, cy - dy + 0.03, cy - dy + 0.08, z0, z0 + 0.70, "black_steel")
        mb.box(cx - dx + 0.04, cx + dx - 0.04, cy + dy - 0.42, cy + dy - 0.03, z0, z0 + 0.70, "walnut")
        mx = cx - 0.22 if facing == "+X" else cx + 0.22
        mb.box(mx - 0.08, mx + 0.08, cy - 0.14, cy + 0.14, z0 + 0.74, z0 + 0.76, "black_steel")
        mb.box(mx - 0.03, mx + 0.03, cy - 0.03, cy + 0.03, z0 + 0.76, z0 + 0.88, "black_steel")
        ff = "+X" if facing == "+X" else "-X"
        mb.box_uv01(mx - 0.025, mx + 0.025, cy - 0.34, cy + 0.34, z0 + 0.88, z0 + 1.24, ff, screen_mat, "rack_black")
        chx = cx + 0.62 if facing == "+X" else cx - 0.62
        add_office_chair(mb, chx, cy, z0, facing=("-X" if facing == "+X" else "+X"))

def add_office_chair(mb, cx, cy, z0, facing="+Y", mat="fabric_slate"):
    """Grounded 5-star base ergonomic chair with smooth-beveled seat & backrest."""
    mb.cyl(cx, cy, z0, z0 + 0.06, 0.26, "black_steel", 12)
    mb.cyl(cx, cy, z0 + 0.06, z0 + 0.44, 0.032, "chrome", 12)
    mb.bevel_pillow(cx - 0.24, cx + 0.24, cy - 0.23, cy + 0.23, z0 + 0.43, z0 + 0.51, mat, 0.035, 3)
    if facing == "+Y":
        mb.bevel_pillow(cx - 0.22, cx + 0.22, cy - 0.25, cy - 0.17, z0 + 0.50, z0 + 0.94, mat, 0.035, 3)
    elif facing == "-Y":
        mb.bevel_pillow(cx - 0.22, cx + 0.22, cy + 0.17, cy + 0.25, z0 + 0.50, z0 + 0.94, mat, 0.035, 3)
    elif facing == "+X":
        mb.bevel_pillow(cx - 0.25, cx - 0.17, cy - 0.22, cy + 0.22, z0 + 0.50, z0 + 0.94, mat, 0.035, 3)
    else:
        mb.bevel_pillow(cx + 0.17, cx + 0.25, cy - 0.22, cy + 0.22, z0 + 0.50, z0 + 0.94, mat, 0.035, 3)

def add_lounge_chair(mb, cx, cy, z0, facing="+Y", mat="leather_charcoal", width=0.86):
    """Plush smooth-beveled lounge armchair or sofa (0 faceted diamonds)."""
    hw, hd = width * 0.5, 0.42
    hx, hy = (hw, hd) if facing in ("+Y", "-Y") else (hd, hw)
    # 4 tapered walnut legs grounded directly under the 4 sofa/chair corners!
    for lx in (cx - hx + 0.08, cx + hx - 0.08):
        for ly in (cy - hy + 0.08, cy + hy - 0.08):
            mb.cyl(lx, ly, z0, z0 + 0.16, 0.028, "walnut", 10)
    # Upholstered base + seat cushion (arms sit cleanly on base at z0+0.342, strictly in front of backrest!)
    if facing in ("+Y", "-Y"):
        mb.bevel_pillow(cx - hw, cx + hw, cy - hd, cy + hd, z0 + 0.15, z0 + 0.34, mat, 0.045, 3)
        if facing == "+Y":
            by0, by1 = cy - hd, cy - hd + 0.19
            ay0, ay1 = cy - hd + 0.21, cy + hd
            sy0, sy1 = cy - hd + 0.21, cy + hd - 0.02
        else:
            by0, by1 = cy + hd - 0.19, cy + hd
            ay0, ay1 = cy - hd, cy + hd - 0.21
            sy0, sy1 = cy - hd + 0.02, cy + hd - 0.21
        mb.bevel_pillow(cx - hw + 0.16, cx + hw - 0.16, sy0, sy1, z0 + 0.342, z0 + 0.49, mat, 0.045, 3)
        mb.bevel_pillow(cx - hw, cx + hw, by0, by1, z0 + 0.342, z0 + 0.84, mat, 0.045, 3)
        mb.bevel_pillow(cx - hw, cx - hw + 0.14, ay0, ay1, z0 + 0.342, z0 + 0.64, mat, 0.035, 3)
        mb.bevel_pillow(cx + hw - 0.14, cx + hw, ay0, ay1, z0 + 0.342, z0 + 0.64, mat, 0.035, 3)
    else:
        mb.bevel_pillow(cx - hd, cx + hd, cy - hw, cy + hw, z0 + 0.15, z0 + 0.34, mat, 0.045, 3)
        if facing == "+X":
            bx0, bx1 = cx - hd, cx - hd + 0.19
            ax0, ax1 = cx - hd + 0.21, cx + hd
            sx0, sx1 = cx - hd + 0.21, cx + hd - 0.02
        else:
            bx0, bx1 = cx + hd - 0.19, cx + hd
            ax0, ax1 = cx - hd, cx + hd - 0.21
            sx0, sx1 = cx - hd + 0.02, cx + hd - 0.21
        mb.bevel_pillow(sx0, sx1, cy - hw + 0.16, cy + hw - 0.16, z0 + 0.342, z0 + 0.49, mat, 0.045, 3)
        mb.bevel_pillow(bx0, bx1, cy - hw, cy + hw, z0 + 0.342, z0 + 0.84, mat, 0.045, 3)
        mb.bevel_pillow(ax0, ax1, cy - hw, cy - hw + 0.14, z0 + 0.342, z0 + 0.64, mat, 0.035, 3)
        mb.bevel_pillow(ax0, ax1, cy + hw - 0.14, cy + hw, z0 + 0.342, z0 + 0.64, mat, 0.035, 3)

def add_bookcase(mb, x0, x1, y0, y1, z0, h=1.82):
    """Walnut bookcase grounded at z0 stocked with engineering textbooks."""
    mb.box(x0, x1, y0, y1, z0, z0 + 0.06, "walnut")
    mb.box(x0, x1, y0, y1, z0 + h - 0.04, z0 + h, "walnut")
    dx, dy = x1 - x0, y1 - y0
    if dx >= dy:
        mb.box(x0, x0 + 0.035, y0, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x1 - 0.035, x1, y0, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x0 + 0.036, x1 - 0.036, y0, y0 + 0.02, z0 + 0.06, z0 + h - 0.04, "walnut")
        b_mats = ["book_navy", "book_burgundy", "book_gold"]
        s_step = (h - 0.16) / 4.4
        for s in range(4):
            sz = z0 + 0.06 + s_step * (s + 0.80)
            mb.box(x0 + 0.036, x1 - 0.036, y0 + 0.022, y1 - 0.01, sz, sz + 0.028, "walnut")
            bx = x0 + 0.08
            bi = s
            max_bh = min(0.21, s_step - 0.09)
            while bx < x1 - 0.16:
                bw = 0.042 + (bi % 3) * 0.012
                bh = max_bh * (0.82 + 0.14 * (bi % 2))
                mb.box(bx, bx + bw, y0 + 0.04, y1 - 0.04, sz + 0.029, sz + 0.029 + bh, b_mats[bi % 3])
                bx += bw + 0.008
                bi += 1
    else:
        mb.box(x0, x1, y0, y0 + 0.035, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x0, x1, y1 - 0.035, y1, z0 + 0.06, z0 + h - 0.04, "walnut")
        mb.box(x0, x0 + 0.02, y0 + 0.036, y1 - 0.036, z0 + 0.06, z0 + h - 0.04, "walnut")
        b_mats = ["book_navy", "book_burgundy", "book_gold"]
        s_step = (h - 0.16) / 4.4
        for s in range(4):
            sz = z0 + 0.06 + s_step * (s + 0.80)
            mb.box(x0 + 0.022, x1 - 0.01, y0 + 0.036, y1 - 0.036, sz, sz + 0.028, "walnut")
            by = y0 + 0.08
            bi = s
            max_bh = min(0.21, s_step - 0.09)
            while by < y1 - 0.16:
                bw = 0.042 + (bi % 3) * 0.012
                bh = max_bh * (0.82 + 0.14 * (bi % 2))
                mb.box(x0 + 0.04, x1 - 0.04, by, by + bw, sz + 0.029, sz + 0.029 + bh, b_mats[bi % 3])
                by += bw + 0.008
                bi += 1

def add_daq_rack(mb, x0, x1, y0, y1, z0, h=1.88, front_face="-Y"):
    """19-inch black instrument DAQ rack with brushed faceplates & green status LEDs."""
    mb.box(x0, x1, y0, y1, z0, z0 + h, "rack_black")
    for u in range(6):
        uz0 = z0 + 0.20 + u * 0.26
        if front_face == "-Y":
            mb.box(x0 + 0.05, x1 - 0.05, y0 - 0.018, y0 - 0.002, uz0, uz0 + 0.18, "dark_bronze")
            mb.box(x0 + 0.08, x0 + 0.13, y0 - 0.024, y0 - 0.018, uz0 + 0.07, uz0 + 0.11, "led_green")
        elif front_face == "+Y":
            mb.box(x0 + 0.05, x1 - 0.05, y1 + 0.002, y1 + 0.018, uz0, uz0 + 0.18, "dark_bronze")
            mb.box(x0 + 0.08, x0 + 0.13, y1 + 0.018, y1 + 0.024, uz0 + 0.07, uz0 + 0.11, "led_green")
        elif front_face == "+X":
            mb.box(x1 + 0.002, x1 + 0.018, y0 + 0.05, y1 - 0.05, uz0, uz0 + 0.18, "dark_bronze")
            mb.box(x1 + 0.018, x1 + 0.024, y0 + 0.08, y0 + 0.13, uz0 + 0.07, uz0 + 0.11, "led_green")
        else:
            mb.box(x0 - 0.018, x0 - 0.002, y0 + 0.05, y1 - 0.05, uz0, uz0 + 0.18, "dark_bronze")
            mb.box(x0 - 0.024, x0 - 0.018, y0 + 0.08, y0 + 0.13, uz0 + 0.07, uz0 + 0.11, "led_green")

def add_ada_restroom_fixtures(mb, x_wall_east, x_wall_west, y_north, y_south, z0):
    """Furnish an ADA restroom with carved hollow porcelain sink, chrome gooseneck faucet, mirror,
    barrel-hinged privacy stall, contoured smooth-beveled porcelain toilet, & cylindrical 38mm stand-off ADA grab bars!"""
    # Vanity counter along North wall (y_north - 0.56 .. y_north - 0.02)
    vx0, vx1 = x_wall_west + 0.35, x_wall_west + 1.55
    vy0, vy1 = y_north - 0.58, y_north - 0.02
    # Wall-hung ADA limestone counter with carved hollow porcelain basin (4 separate rim slabs around hollow well!)
    sx0, sx1 = vx0 + 0.35, vx0 + 0.85
    sy0, sy1 = vy0 + 0.10, vy1 - 0.12
    mb.box(vx0, sx0, vy0, vy1, z0 + 0.78, z0 + 0.86, "limestone")
    mb.box(sx1, vx1, vy0, vy1, z0 + 0.78, z0 + 0.86, "limestone")
    mb.box(sx0, sx1, vy0, sy0, z0 + 0.78, z0 + 0.86, "limestone")
    mb.box(sx0, sx1, sy1, vy1, z0 + 0.78, z0 + 0.86, "limestone")
    # Recessed hollow porcelain sink well + drain + stainless ADA apron legs
    mb.box(sx0, sx1, sy0, sy1, z0 + 0.64, z0 + 0.68, "porcelain")
    mb.box(sx0, sx0 + 0.03, sy0, sy1, z0 + 0.68, z0 + 0.85, "porcelain")
    mb.box(sx1 - 0.03, sx1, sy0, sy1, z0 + 0.68, z0 + 0.85, "porcelain")
    mb.box(sx0 + 0.032, sx1 - 0.032, sy0, sy0 + 0.03, z0 + 0.68, z0 + 0.85, "porcelain")
    mb.box(sx0 + 0.032, sx1 - 0.032, sy1 - 0.03, sy1, z0 + 0.68, z0 + 0.85, "porcelain")
    # Support brackets grounded to floor + drain pipe
    mb.cyl(vx0 + 0.08, vy0 + 0.08, z0, z0 + 0.78, 0.025, "stainless", 10)
    mb.cyl(vx1 - 0.08, vy0 + 0.08, z0, z0 + 0.78, 0.025, "stainless", 10)
    mb.cyl(0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1), z0, z0 + 0.64, 0.028, "chrome", 10)
    # Chrome gooseneck faucet
    fx, fy = 0.5 * (sx0 + sx1), sy1 + 0.05
    mb.cyl(fx, fy, z0 + 0.86, z0 + 1.06, 0.015, "chrome", 10)
    mb.cyl_ab((fx, fy, z0 + 1.06), (fx, fy - 0.12, z0 + 1.08), 0.013, "chrome", 10)
    mb.cyl_ab((fx, fy - 0.12, z0 + 1.08), (fx, fy - 0.14, z0 + 1.00), 0.012, "chrome", 10)
    # Wall-mounted mirror above vanity
    mb.box(vx0 + 0.05, vx1 - 0.05, y_north - 0.035, y_north - 0.012, z0 + 1.12, z0 + 2.02, "stainless")
    mb.box(vx0 + 0.08, vx1 - 0.08, y_north - 0.042, y_north - 0.035, z0 + 1.15, z0 + 1.99, "mirror")

    # ADA Toilet Stall at East/South corner (wide 1.65 m ADA stall!)
    # Stall partition & barrel-hinged door
    px_div = x_wall_east - 1.72
    mb.box(px_div, px_div + 0.035, y_south + 0.04, y_south + 1.65, z0 + 0.25, z0 + 2.05, "stall_slate")
    mb.cyl(px_div + 0.018, y_south + 1.60, z0, z0 + 2.09, 0.022, "stainless", 10)
    # Front pilaster & barrel-hinged stall door swung 50-deg ajar inward so toilet + ADA grab bars read clearly!
    mb.box(x_wall_east - 0.28, x_wall_east - 0.02, y_south + 1.62, y_south + 1.67, z0, z0 + 2.08, "stall_slate")
    hx, hy = px_div + 0.05, y_south + 1.64
    dw = 0.88
    ang = math.radians(-50.0)
    dx_d, dy_d = dw * math.cos(ang), dw * math.sin(ang)
    nx_d, ny_d = -0.02 * math.sin(ang), 0.02 * math.cos(ang)
    # 50-deg open stall door slab (vertical prism from z0+0.25 to z0+2.02)
    p0 = (hx, hy)
    p1 = (hx + dx_d, hy + dy_d)
    p2 = (hx + dx_d + nx_d, hy + dy_d + ny_d)
    p3 = (hx + nx_d, hy + ny_d)
    mi_st = mb._mi("stall_slate")
    vb_d = [mb.bm.verts.new((px, py, z0 + 0.25)) for px, py in (p0, p1, p2, p3)]
    vt_d = [mb.bm.verts.new((px, py, z0 + 2.02)) for px, py in (p0, p1, p2, p3)]
    for fverts in [list(reversed(vb_d)), vt_d] + [[vb_d[i], vb_d[(i+1)%4], vt_d[(i+1)%4], vt_d[i]] for i in range(4)]:
        ff = mb.bm.faces.new(fverts)
        ff.material_index = mi_st
        ff.normal_update()
        mb._apply_world_box_uv(ff)
    for hz in (z0 + 0.55, z0 + 1.65):
        mb.cyl(px_div + 0.045, y_south + 1.64, hz - 0.05, hz + 0.05, 0.016, "chrome", 10)

    # Contoured smooth-beveled porcelain toilet against South wall
    tx, ty = x_wall_east - 0.52, y_south + 0.42
    mb.cyl(tx, ty + 0.04, z0, z0 + 0.36, 0.14, "porcelain", 16, radius_top=0.17)
    mb.bevel_pillow(tx - 0.20, tx + 0.20, ty - 0.16, ty + 0.28, z0 + 0.34, z0 + 0.46, "porcelain", 0.045, 3)
    mb.bevel_pillow(tx - 0.22, tx + 0.22, y_south + 0.03, y_south + 0.27, z0 + 0.42, z0 + 0.86, "porcelain", 0.035, 3)
    # Cylindrical 38mm stand-off stainless ADA grab bars on circular wall flanges at Z = z0 + 0.94 (1.02m world, cleanly above tank!)
    gz = z0 + 0.94
    # Rear grab bar along South wall (0.92 m long, stand-off 60mm from South wall, stem butts cleanly against flange!)
    mb.cyl_ab((tx - 0.42, y_south + 0.075, gz), (tx + 0.38, y_south + 0.075, gz), 0.019, "stainless", 12)
    for gx in (tx - 0.40, tx + 0.36):
        mb.cyl_ab((gx, y_south + 0.016, gz), (gx, y_south + 0.075, gz), 0.015, "stainless", 10)
        mb.cyl_ab((gx, y_south + 0.002, gz), (gx, y_south + 0.016, gz), 0.038, "stainless", 12)
    # Side grab bar along East wall (1.06 m long, stand-off 60mm from East wall)
    mb.cyl_ab((x_wall_east - 0.075, y_south + 0.18, gz), (x_wall_east - 0.075, y_south + 1.24, gz), 0.019, "stainless", 12)
    for gy in (y_south + 0.20, y_south + 1.22):
        mb.cyl_ab((x_wall_east - 0.075, gy, gz), (x_wall_east - 0.016, gy, gz), 0.015, "stainless", 10)
        mb.cyl_ab((x_wall_east - 0.016, gy, gz), (x_wall_east - 0.002, gy, gz), 0.038, "stainless", 12)


# ---------------------------------------------------------------------------
# COMPLETE WALKABLE 2-STORY INTERIOR (FLOOR 1 + FLOOR 2 HAY-LOFT)
# ---------------------------------------------------------------------------
def build_interior_structure_and_stairs(coll, root):
    """Floor 1 slabs, cut Floor 2 slab/ceiling, grounded Walnut-Steel feature staircase,
    guarded Floor 2 stairwell overlook, exposed 1957 steel bar joists, and 2F barn gambrel trusses."""
    mb = MeshBuilder("HERL_Interior_Structure", coll, root)
    tw, tb, tc = WALL_EXT_W, WALL_EXT_B, WALL_EXT_C
    z1 = F1_SLAB_TOP

    # =======================================================================
    # 1. FLOOR 1 SLABS (Z = 0.00..0.08 m, strictly inset inside exterior walls!)
    # =======================================================================
    # Mass A1: West offices (oak), Center lobby (terrazzo), East seminar room (oak)
    mb.box(A1_X0 + tb, -621.20, A1_Y0 + tb, A1_Y1 - tb, 0.0, z1, "oak_floor")
    mb.box(-621.20, -607.50, A1_Y0 + tb, A1_Y1 - tb, 0.0, z1, "terrazzo")
    mb.box(-607.50, A1_X1 - tb, A1_Y0 + tb, A1_Y1 - tb, 0.0, z1, "oak_floor")
    # Mass A2: Central corridor (terrazzo) + East ADA restrooms (restroom_tile)
    mb.box(A2_X0 + tb, -612.20, A2_Y0 + tb, A1_Y0 + tb, 0.0, z1, "terrazzo")
    mb.box(-612.20, A2_X1 - tb, -507.60, A1_Y0 + tb, 0.0, z1, "restroom_tile")
    mb.box(-612.20, A2_X1 - tb, A2_Y0 + tb, -507.60, 0.0, z1, "terrazzo")
    # Mass D_W & Mass D_E (epoxy lab floors)
    mb.box(DW_X0 + tw, DW_X1 - tw, DW_Y0 + tw, DW_Y1 - tw, 0.0, z1, "epoxy_lab_floor")
    mb.box(DE_X0 + tw, DE_X1 - tw, DE_Y0 + tw, DE_Y1 - tw, 0.0, z1, "epoxy_lab_floor")
    # Mass B1 (SW shop concrete) & Mass B2 (SE epoxy floor) — strictly non-overlapping with A1!
    mb.box(B1_X0 + tb, B1_X1, B1_Y0 + tb, A1_Y0, 0.0, z1, "shop_concrete")
    mb.box(B1_X0 + tb, A1_X0, A1_Y0, B1_Y1 - tb, 0.0, z1, "shop_concrete")
    mb.box(B2_X0, B2_X1 - tb, B2_Y0 + tb, A1_Y0, 0.0, z1, "epoxy_lab_floor")
    mb.box(A1_X1, B2_X1 - tb, A1_Y0, B2_Y1 - tb, 0.0, z1, "epoxy_lab_floor")
    # Mass C (Reverberation Chamber raw concrete slab)
    mb.box(C_X0 + tc, C_X1 - tc, C_Y0 + tc, C_Y1 - tc, 0.0, z1, "concrete_reverb")

    # =======================================================================
    # 2. FLOOR 2 SLAB / FLOOR 1 CEILING INSIDE BARN (Z = 3.50..3.85 m)
    #    CLEANLY CUT AROUND FEATURE STAIRWELL (X in [-619.20,-617.60], Y in [-496.60,-490.80])!
    # =======================================================================
    st_x0, st_x1 = -619.20, -617.60
    st_y0, st_y1 = -496.60, -490.80
    fm_f2 = {"-Z": "ceiling_white", "+Z": "oak_floor"}
    # Mass A1 Floor 2 slab in 4 clean non-overlapping rectangles around stairwell cut!
    mb.box(A1_X0 + tb, st_x0, A1_Y0 + tb, A1_Y1 - tb, F1_CEIL_BOT, F2_SLAB_TOP, "oak_floor", face_mats=fm_f2)
    mb.box(st_x1, A1_X1 - tb, A1_Y0 + tb, A1_Y1 - tb, F1_CEIL_BOT, F2_SLAB_TOP, "oak_floor", face_mats=fm_f2)
    mb.box(st_x0, st_x1, A1_Y0 + tb, st_y0, F1_CEIL_BOT, F2_SLAB_TOP, "oak_floor", face_mats=fm_f2)
    mb.box(st_x0, st_x1, st_y1, A1_Y1 - tb, F1_CEIL_BOT, F2_SLAB_TOP, "oak_floor", face_mats=fm_f2)
    # Mass A2 Floor 2 slab (continues seamlessly into South hay-loft offices!)
    mb.box(A2_X0 + tb, A2_X1 - tb, A2_Y0 + tb, A1_Y0 + tb, F1_CEIL_BOT, F2_SLAB_TOP, "oak_floor", face_mats=fm_f2)

    # =======================================================================
    # 3. GROUNDED WALNUT-AND-STEEL FEATURE STAIRCASE (Z = 0.08 -> 3.85 m)
    #    Climbs North from Y=-496.30 (starter grounded at Z=0.08) to Y=-490.90 (F2 landing Z=3.85)!
    # =======================================================================
    n_steps = 20
    rise = (F2_SLAB_TOP - z1) / n_steps   # 0.1885 m
    run = 0.270
    sx_l, sx_r = st_x0 + 0.06, st_x1 - 0.06
    y_start = -496.30
    # Twin sloped black-steel box stringers grounded cleanly behind Step 0 & terminating cleanly under Step 19!
    for sx in (sx_l + 0.14, sx_r - 0.14):
        mb.quad_prism_x(sx - 0.055, sx + 0.055, [
            (y_start + run + 0.04, z1), (y_start + run + 0.48, z1),
            (st_y1, F2_SLAB_TOP - 0.24), (st_y1, F2_SLAB_TOP - 0.056),
            (st_y1 - 0.28, F2_SLAB_TOP - 0.056), (y_start + run + 0.04, z1 + 2 * rise - 0.055)
        ], "black_steel")
    # 20 solid walnut treads (Step 0 extends cleanly down to Z=0.08 m as solid grounded starter!)
    for i in range(n_steps):
        ty0 = y_start + i * run
        ty1 = ty0 + run + 0.025
        tz_top = z1 + (i + 1) * rise
        tz_bot = z1 if i == 0 else (tz_top - 0.055)
        mb.box(sx_l, sx_r, ty0, ty1, tz_bot, tz_top, "walnut")
        # Upright riser plate on steps 1..19 (closed architectural look, zero gaps)
        if i > 0:
            mb.box(sx_l + 0.04, sx_r - 0.04, ty0, ty0 + 0.024, tz_top - rise, tz_bot, "black_steel")
    # Sloped stair handrails & balustrade posts terminating cleanly into Floor 2 guardrail newels!
    for hx in (sx_l + 0.04, sx_r - 0.04):
        # Bottom & Top newel posts
        mb.box(hx - 0.032, hx + 0.032, y_start + 0.04, y_start + 0.104, z1 + rise, z1 + rise + 0.96, "black_steel")
        mb.box(hx - 0.032, hx + 0.032, st_y1 + 0.02, st_y1 + 0.084, F2_SLAB_TOP, F2_SLAB_TOP + 1.07, "black_steel")
        # Sloped walnut top rail connecting cleanly between newel posts (0 protrusion!)
        mb.cyl_ab((hx, y_start + 0.072, z1 + rise + 0.94), (hx, st_y1 + 0.052, F2_SLAB_TOP + 1.04), 0.026, "walnut", 12)
        mb.cyl_ab((hx, y_start + 0.072, z1 + rise + 0.50), (hx, st_y1 + 0.052, F2_SLAB_TOP + 0.56), 0.012, "stainless", 10)
        for bi in range(2, n_steps, 2):
            by = y_start + bi * run + 0.12
            bz = z1 + (bi + 1) * rise
            mb.cyl(hx, by, bz, bz + 0.92, 0.012, "black_steel", 8)

    # Floor 2 Guardrails enclosing ALL 3 non-entry edges of stairwell cut (H = 1.07 m above F2_SLAB_TOP)
    gz0, gz1 = F2_SLAB_TOP, F2_SLAB_TOP + 1.07
    # West guardrail (along X = st_x0 - 0.04) & East guardrail (along X = st_x1 + 0.04)
    for gx in (st_x0 - 0.045, st_x1 + 0.045):
        mb.box(gx - 0.03, gx + 0.03, st_y0 - 0.045, st_y1 + 0.05, gz1 - 0.055, gz1, "walnut")
        mb.box(gx - 0.022, gx + 0.022, st_y0 - 0.045, st_y1 + 0.05, gz0, gz0 + 0.08, "black_steel")
        for py in np.linspace(st_y0 - 0.03, st_y1 + 0.03, 9):
            mb.box(gx - 0.022, gx + 0.022, py - 0.022, py + 0.022, gz0 + 0.08, gz1 - 0.055, "black_steel")
        # Horizontal stainless cables
        for cz in (gz0 + 0.30, gz0 + 0.55, gz0 + 0.80):
            mb.cyl_ab((gx, st_y0 - 0.03, cz), (gx, st_y1 + 0.03, cz), 0.008, "stainless", 8)
    # South guardrail (along Y = st_y0 - 0.045) closing the back end of the stairwell cut
    gy_s = st_y0 - 0.045
    mb.box(st_x0 - 0.015, st_x1 + 0.015, gy_s - 0.03, gy_s + 0.03, gz1 - 0.055, gz1, "walnut")
    mb.box(st_x0 - 0.015, st_x1 + 0.015, gy_s - 0.022, gy_s + 0.022, gz0, gz0 + 0.08, "black_steel")
    for px in np.linspace(st_x0 + 0.25, st_x1 - 0.25, 3):
        mb.box(px - 0.02, px + 0.02, gy_s - 0.02, gy_s + 0.02, gz0 + 0.08, gz1 - 0.055, "black_steel")
    for cz in (gz0 + 0.30, gz0 + 0.55, gz0 + 0.80):
        mb.cyl_ab((st_x0 - 0.015, gy_s, cz), (st_x1 + 0.015, gy_s, cz), 0.008, "stainless", 8)

    # =======================================================================
    # 4. EXPOSED OPEN-WEB STEEL ROOF BAR JOISTS IN 1957 WINGS (pbuildings:575!)
    # =======================================================================
    def add_bar_joists(x0, x1, y0, y1):
        ys = np.linspace(y0 + 1.6, y1 - 1.6, 12)
        for jy in ys:
            # Top chord anchored cleanly against metal ceiling deck (Z = 4.90..4.958) + bottom chord (Z = 4.54..4.60)
            mb.box(x0, x1, jy - 0.045, jy + 0.045, 4.90, 4.958, "steel_joist")
            mb.box(x0, x1, jy - 0.040, jy + 0.040, 4.54, 4.60, "steel_joist")
            # Diagonal steel web struts
            n_seg = 12
            dx = (x1 - x0) / n_seg
            for s in range(n_seg):
                xa = x0 + s * dx
                xb = xa + dx
                za, zb = (4.58, 4.91) if (s % 2 == 0) else (4.91, 4.58)
                mb.cyl_ab((xa, jy, za), (xb, jy, zb), 0.016, "steel_joist", 6)

    add_bar_joists(DW_X0 + tw, DW_X1 - tw, DW_Y0 + tw, DW_Y1 - tw)
    add_bar_joists(DE_X0 + tw, DE_X1 - tw, DE_Y0 + tw, DE_Y1 - tw)

    # =======================================================================
    # 5. EXPOSED HEAVY-TIMBER GAMBREL ROOF TRUSSES IN FLOOR 2 HAY-LOFT
    #    Strictly tucked >= 0.34 m INSIDE roof underside so 0 timber pokes through roof!
    # =======================================================================
    for tx in [-626.0, -622.2, -617.6, -610.2, -606.2, -602.4]:
        # Knee posts strictly inside eave slope (Y=-486.65 & -499.55 -> z_gambrel ~ 5.85m, posts stop at 5.15m!)
        mb.box(tx - 0.10, tx + 0.10, -486.78, -486.56, F2_SLAB_TOP, 5.15, "barn_timber")
        mb.box(tx - 0.10, tx + 0.10, -499.64, -499.42, F2_SLAB_TOP, 5.15, "barn_timber")
        # Horizontal collar tie at Z = 8.45..8.68 spanning between knuckles
        mb.box(tx - 0.09, tx + 0.09, A1_KNUCKLE_S + 0.28, A1_KNUCKLE_N - 0.28, 8.45, 8.68, "barn_timber")
        # King post from collar tie up to ridge
        mb.box(tx - 0.09, tx + 0.09, A1_RIDGE_Y - 0.09, A1_RIDGE_Y + 0.09, 8.68, A1_Z_RIDGE - 0.28, "barn_timber")
        # Diagonal knee braces strictly tucked >= 0.42 m inside roof plane!
        mb.cyl_ab((tx, -486.67, 5.10), (tx, A1_KNUCKLE_N - 0.28, 8.56), 0.080, "barn_timber", 8)
        mb.cyl_ab((tx, -499.53, 5.10), (tx, A1_KNUCKLE_S + 0.28, 8.56), 0.080, "barn_timber", 8)
    for ty in [-521.0, -516.5, -512.0, -507.5, -503.0]:
        mb.box(A2_KNUCKLE_W + 0.28, A2_KNUCKLE_E - 0.28, ty - 0.09, ty + 0.09, 8.45, 8.68, "barn_timber")
        mb.box(A2_RIDGE_X - 0.09, A2_RIDGE_X + 0.09, ty - 0.09, ty + 0.09, 8.68, A2_Z_RIDGE - 0.28, "barn_timber")

    return mb.finalize()


def build_floor1_barn_and_restrooms(coll, root):
    """Floor 1 Central Barn Reception Lobby, Heritage Gallery, Faculty Offices, Seminar Conference Room,
    Central Instrument Corridor & Men's/Women's ADA Restrooms."""
    mb = MeshBuilder("HERL_Floor1_Barn_Interiors", coll, root)
    z0 = F1_SLAB_TOP
    zc = F1_CEIL_BOT
    tb = WALL_EXT_B
    wi = WALL_INT

    # =======================================================================
    # 1. FLOOR 1 INTERIOR PARTITIONS & CONTINUOUS BASEBOARDS
    # =======================================================================
    # West Lobby Partition separating Lobby from West Faculty Offices (X = -621.20) w/ doorway to West Hyphen hall!
    mb.wall_y_openings(-621.27, -621.13, A1_Y0 + tb, A1_Y1 - tb, z0, zc,
                       [(-488.80, -487.00, z0, 2.38), (-496.20, -495.10, z0, 2.25)], "drywall_warm", "drywall_warm")
    # Divider between NW Faculty Office & SW Faculty Office (Y = -492.40, stopped cleanly shy of West Lobby partition!)
    mb.wall_x_openings(A1_X0 + tb, -621.28, -492.47, -492.33, z0, zc,
                       [(-623.00, -621.95, z0, 2.25)], "drywall_warm", "drywall_warm")
    # East Lobby Partition separating Lobby from East Conference Room & East Hyphen hall (X = -607.50)
    mb.wall_y_openings(-607.57, -607.43, A1_Y0 + tb, A1_Y1 - tb, z0, zc,
                       [(-488.80, -487.00, z0, 2.38), (-494.60, -493.20, z0, 2.25)], "drywall_warm", "drywall_warm")
    # Reception Accent Backdrop Wall behind desk (X in [-616.80, -611.60], Y = -492.40)
    mb.box(-616.80, -611.60, -492.54, -492.34, z0, zc, "drywall_accent")
    add_baseboard_x(mb, -616.80, -611.60, -492.34, +1, z0)
    add_baseboard_x(mb, -616.80, -611.60, -492.54, -1, z0)

    # Continuous baseboards along Lobby, Offices & Conference Room walls
    add_baseboard_x(mb, A1_X0 + tb, -621.27, A1_Y1 - tb, -1, z0)
    add_baseboard_x(mb, -621.13, -615.95, A1_Y1 - tb, -1, z0)
    add_baseboard_x(mb, -613.20, -607.57, A1_Y1 - tb, -1, z0)
    add_baseboard_x(mb, -607.43, A1_X1 - tb, A1_Y1 - tb, -1, z0)
    add_baseboard_x(mb, -607.43, A1_X1 - tb, A1_Y0 + tb, +1, z0)
    add_baseboard_y(mb, -494.60, -488.80, -607.43, +1, z0)
    add_baseboard_y(mb, A1_Y0 + tb, -494.60, -607.43, +1, z0)
    add_baseboard_y(mb, -495.10, -488.80, -621.13, +1, z0)
    add_baseboard_y(mb, -495.10, -492.48, -621.27, -1, z0)
    add_baseboard_y(mb, -492.32, -488.80, -621.27, -1, z0)

    # =======================================================================
    # 2. MAIN PORTICO RECEPTION LOBBY & HERITAGE GALLERY
    # =======================================================================
    # Brushed-bronze "RAY W. HERRICK LABORATORIES" crest on accent wall facing North (+Y)!
    mb.box_uv01(-615.70, -612.70, -492.338, -492.28, z0 + 1.55, z0 + 2.68, "+Y", "lobby_crest", "brushed_brass")
    # Framed 1919 Horse Barn Heritage Art canvases on West & East lobby walls
    mb.box_uv01(-621.125, -621.07, -493.20, -491.30, z0 + 1.25, z0 + 2.48, "+X", "heritage_art", "walnut")
    mb.box_uv01(-607.63, -607.575, -492.40, -490.50, z0 + 1.25, z0 + 2.48, "-X", "heritage_art", "walnut")
    # Walnut-and-limestone Reception Desk (X in [-616.10, -612.30], Y in [-490.20, -489.30])
    mb.box(-616.10, -612.30, -490.20, -489.35, z0, z0 + 0.76, "walnut")
    mb.box(-616.15, -612.25, -489.62, -489.26, z0 + 0.76, z0 + 1.12, "walnut")
    mb.box(-616.20, -612.20, -489.68, -489.20, z0 + 1.12, z0 + 1.18, "limestone")
    # Reception monitors & chair
    mb.box_uv01(-614.80, -614.10, -489.86, -489.80, z0 + 0.88, z0 + 1.22, "-Y", "spectrum_screen", "rack_black")
    mb.box(-614.48, -614.42, -489.85, -489.81, z0 + 0.76, z0 + 0.88, "black_steel")
    add_office_chair(mb, -614.20, -490.85, z0, facing="+Y")

    # Visitor Lounge Seating Area (East side of Lobby: X in [-611.4, -608.2], Y in [-491.5, -486.4])
    mb.box(-611.30, -608.20, -491.20, -486.90, z0, z0 + 0.015, "rug_charcoal")
    add_lounge_chair(mb, -608.95, -489.05, z0 + 0.015, facing="-X", mat="leather_charcoal", width=1.85)
    add_lounge_chair(mb, -610.65, -487.55, z0 + 0.015, facing="-Y", mat="fabric_gold", width=0.86)
    add_lounge_chair(mb, -610.65, -490.55, z0 + 0.015, facing="+Y", mat="fabric_gold", width=0.86)
    # Walnut coffee table
    mb.box(-610.55, -609.65, -489.55, -488.55, z0 + 0.40, z0 + 0.45, "walnut")
    for lx in (-610.48, -609.72):
        for ly in (-489.48, -488.62):
            mb.box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0 + 0.015, z0 + 0.40, "black_steel")

    # Hollow Glass-Topped Acoustic Heritage Display Vitrine (4 real glass walls + glass top, 0 solid-glass overlap!)
    mb.box(-620.30, -618.50, -488.70, -487.80, z0, z0 + 0.92, "walnut")
    mb.box(-620.26, -618.54, -488.66, -488.64, z0 + 0.92, z0 + 1.56, "glass_clear")
    mb.box(-620.26, -618.54, -487.86, -487.84, z0 + 0.92, z0 + 1.56, "glass_clear")
    mb.box(-620.26, -620.24, -488.64, -487.86, z0 + 0.92, z0 + 1.56, "glass_clear")
    mb.box(-618.56, -618.54, -488.64, -487.86, z0 + 0.92, z0 + 1.56, "glass_clear")
    mb.box(-620.30, -618.50, -488.70, -487.80, z0 + 1.56, z0 + 1.60, "black_steel")
    # Miniature orange dodecahedron & brass condenser mic standing cleanly inside vitrine
    mb.cyl(-619.75, -488.25, z0 + 0.92, z0 + 1.15, 0.03, "black_steel", 10)
    mb.bevel_pillow(-619.90, -619.60, -488.40, -488.10, z0 + 1.15, z0 + 1.45, "dodec_orange", 0.07, 3)
    mb.cyl(-619.05, -488.25, z0 + 0.92, z0 + 1.38, 0.025, "brushed_brass", 12)

    # =======================================================================
    # 3. WEST FACULTY OFFICES & EAST ACOUSTIC SEMINAR CONFERENCE ROOM
    # =======================================================================
    # West Faculty Offices (2 offices: North & South of Y=-492.40, w/ area rugs, guest chairs, art & full baseboards!)
    mb.box(-627.50, -623.60, -490.80, -487.40, z0, z0 + 0.015, "rug_charcoal")
    add_office_desk(mb, -625.50, -489.20, z0 + 0.015, facing="-Y", screen_mat="hvac_screen")
    add_lounge_chair(mb, -625.50, -487.65, z0 + 0.015, facing="-Y", mat="fabric_gold", width=0.84)
    add_bookcase(mb, -629.25, -628.85, -491.50, -489.40, z0)
    mb.box_uv01(-626.80, -624.20, -492.328, -492.28, z0 + 1.15, z0 + 2.35, "+Y", "heritage_art", "walnut")
    add_baseboard_x(mb, A1_X0 + tb, -623.02, -492.33, +1, z0)
    add_baseboard_x(mb, A1_X0 + tb, -623.02, -492.47, -1, z0)
    add_baseboard_y(mb, -492.32, -489.02, A1_X0 + tb, +1, z0)
    add_baseboard_y(mb, A1_Y0 + tb, -492.48, A1_X0 + tb, +1, z0)
    add_office_desk(mb, -625.50, -495.60, z0, facing="+Y", screen_mat="spectrum_screen")
    add_bookcase(mb, -629.25, -628.85, -498.20, -496.00, z0)

    # East Acoustic Seminar Conference Room (X in [-607.4, -599.5], Y in [-499.6, -489.5])
    # Long walnut conference table (4.4 x 1.5 m) + 8 beveled chairs
    mb.box(-605.70, -601.30, -495.55, -494.05, z0 + 0.72, z0 + 0.77, "walnut")
    for lx in (-605.20, -603.50, -601.80):
        mb.box(lx - 0.06, lx + 0.06, -495.20, -494.40, z0, z0 + 0.72, "black_steel")
    for cx in (-605.10, -604.00, -602.90, -601.80):
        add_office_chair(mb, cx, -493.55, z0, facing="-Y")
        add_office_chair(mb, cx, -496.05, z0, facing="+Y")
    # Wall-mounted FFT Spectrum Display & Engineering Whiteboard in Conference Room
    mb.box_uv01(-604.90, -602.10, A1_Y0 + tb + 0.01, A1_Y0 + tb + 0.07, z0 + 1.15, z0 + 2.55, "+Y", "spectrum_screen", "rack_black")
    mb.box_uv01(A1_X1 - tb - 0.06, A1_X1 - tb - 0.01, -496.20, -493.40, z0 + 1.05, z0 + 2.35, "-X", "whiteboard", "silver_alum")

    # =======================================================================
    # 4. MEN'S & WOMEN'S ADA RESTROOMS (Mass A2 East Flank: X in [-612.2,-606.6], Y in [-507.5,-500.2])
    # =======================================================================
    # West corridor wall of Restrooms (X = -612.20) with wide 1.25 m clear ADA doorways!
    mb.wall_y_openings(-612.27, -612.13, -507.60, A1_Y0 + tb, z0, zc,
                       [(-502.30, -501.00, z0, 2.25), (-506.00, -504.70, z0, 2.25)], "drywall_warm", "subway_tile", ext_side="-X")
    # Divider wall between Men's (North: Y in [-503.8,-500.0]) and Women's (South: Y in [-507.6,-503.9])
    mb.box(-612.13, A2_X1 - tb, -503.92, -503.78, z0, zc, "subway_tile")
    # South closing wall of Women's Restroom (Y = -507.60, butts cleanly against West corridor wall -612.13!)
    mb.box(-612.13, A2_X1 - tb, -507.67, -507.53, z0, zc, "subway_tile", face_mats={"-Y": "drywall_warm"})
    # North subway-tile liner inside Men's Restroom
    mb.box(-612.13, A2_X1 - tb, A1_Y0 + tb - 0.02, A1_Y0 + tb, z0, zc, "subway_tile")
    # Tactile ADA Restroom Plaques outside doorways facing West (-X into Barn Central Corridor)
    mb.box_uv01(-612.30, -612.272, -502.82, -502.42, z0 + 1.32, z0 + 1.72, "-X", "ada_men", "dark_bronze")
    mb.box_uv01(-612.30, -612.272, -506.52, -506.12, z0 + 1.32, z0 + 1.72, "-X", "ada_women", "dark_bronze")
    # Populate full ADA restroom fixtures in both rooms!
    add_ada_restroom_fixtures(mb, A2_X1 - tb, -612.13, A1_Y0 + tb - 0.02, -503.78, z0)
    add_ada_restroom_fixtures(mb, A2_X1 - tb, -612.13, -503.92, -507.53, z0)

    # =======================================================================
    # 5. CENTRAL BARN CORRIDOR INSTRUMENT STAGING (Mass A2: Y in [-524.5,-507.8])
    # =======================================================================
    # Equipment staging racks & acoustic test carts lining East side of corridor
    for ry in (-510.5, -514.2, -520.5):
        add_daq_rack(mb, -608.60, -607.60, ry - 0.45, ry + 0.45, z0, 1.88, front_face="-X")
    # Reverberation Chamber Safety Warning Plaque outside Vault Door (facing North +Y!)
    mb.box_uv01(-613.45, -612.15, A2_Y0 + tb + 0.005, A2_Y0 + tb + 0.04, z0 + 1.48, z0 + 2.08, "+Y", "reverb_sign", "dark_bronze")

    return mb.finalize()


def build_floor1_labs_and_chambers(coll, root):
    """West Wing Thermal/HVAC Psychrometric Labs, East Wing Hemi-Anechoic 3D Wedge Chamber + Control Room +
    Vibration Lab, SW Skylit Machine Shop, SE Skylit Chiller Lab & South High-Bay Concrete Reverberation Chamber."""
    mb = MeshBuilder("HERL_Floor1_Research_Labs", coll, root)
    z0 = F1_SLAB_TOP
    tw, tb, tc = WALL_EXT_W, WALL_EXT_B, WALL_EXT_C

    # =======================================================================
    # 1. WEST WING (Mass D_W): THERMAL / HVAC PSYCHROMETRIC & CALORIMETER LABS
    # =======================================================================
    # Twin Insulated Stainless Psychrometric Test Chambers (centered cleanly clear of ALL perimeter windows!)
    for cy0, cy1 in [(-467.80, -463.40), (-461.80, -457.40)]:
        cx0, cx1 = -647.20, -641.00
        ch = 3.25
        # Chamber insulated stainless walls (East face has large observation window + insulated door)
        mb.box(cx0, cx0 + 0.22, cy0, cy1, z0, z0 + ch, "stainless")
        mb.box(cx0 + 0.22, cx1 - 0.22, cy0, cy0 + 0.22, z0, z0 + ch, "stainless")
        mb.box(cx0 + 0.22, cx1 - 0.22, cy1 - 0.22, cy1, z0, z0 + ch, "stainless")
        mb.wall_y_openings(cx1 - 0.22, cx1, cy0, cy1, z0, z0 + ch,
                           [(cy0 + 0.55, cy0 + 1.55, z0, z0 + 2.15), (cy0 + 2.05, cy1 - 0.55, z0 + 1.05, z0 + 2.25)],
                           "stainless", "stainless", ext_side="+X")
        # Chamber roof cap
        mb.box(cx0, cx1, cy0, cy1, z0 + ch, z0 + ch + 0.16, "stainless")
        # Glazed observation port (with recessed frame) & handle connected cleanly to chamber door
        mb.box(cx1 - 0.17, cx1 - 0.05, cy0 + 2.055, cy1 - 0.555, z0 + 1.055, z0 + 1.11, "black_steel")
        mb.box(cx1 - 0.17, cx1 - 0.05, cy0 + 2.055, cy1 - 0.555, z0 + 2.19, z0 + 2.245, "black_steel")
        mb.box(cx1 - 0.13, cx1 - 0.09, cy0 + 2.06, cy1 - 0.56, z0 + 1.11, z0 + 2.19, "glass_control")
        mb.box(cx1 - 0.16, cx1 - 0.04, cy0 + 0.57, cy0 + 1.53, z0 + 0.02, z0 + 2.13, "silver_alum")
        mb.box(cx1 - 0.04, cx1 + 0.07, cy0 + 1.32, cy0 + 1.40, z0 + 1.02, z0 + 1.38, "black_steel")
        # Interior HVAC heat-exchanger test coil inside chamber (visible through window!)
        mb.box(cx0 + 1.20, cx0 + 2.80, cy0 + 1.20, cy1 - 1.20, z0, z0 + 1.45, "machine_blue")
        mb.cyl(cx0 + 2.00, 0.5 * (cy0 + cy1), z0 + 1.45, z0 + 2.40, 0.42, "silver_alum", 16)
        # Red (supply) & Blue (chilled return) insulated manifold pipes rising to overhead bar joists!
        mb.cyl(cx0 - 0.35, cy0 + 0.70, z0, 4.54, 0.075, "pipe_red", 12)
        mb.cyl(cx0 - 0.35, cy0 + 1.10, z0, 4.54, 0.075, "pipe_blue", 12)
        mb.cyl_ab((cx0 - 0.35, cy0 + 0.70, z0 + 2.20), (cx0, cy0 + 0.70, z0 + 2.20), 0.065, "pipe_red", 10)
        mb.cyl_ab((cx0 - 0.35, cy0 + 1.10, z0 + 2.20), (cx0, cy0 + 1.10, z0 + 2.20), 0.065, "pipe_blue", 10)

    # Overhead chilled-water pipe headers running N-S under West Wing joists (Z = 4.44 m) with steel ceiling hangers!
    mb.cyl_ab((-647.55, -482.0, 4.44), (-647.55, -456.0, 4.44), 0.075, "pipe_red", 12)
    mb.cyl_ab((-647.20, -482.0, 4.44), (-647.20, -456.0, 4.44), 0.075, "pipe_blue", 12)
    for hy in (-480.0, -472.0, -464.0, -458.0):
        mb.cyl(-647.55, hy, 4.44, 4.96, 0.015, "black_steel", 8)
        mb.cyl(-647.20, hy, 4.44, 4.96, 0.015, "black_steel", 8)

    # Compressor Calorimeter Workbenches & Telemetry DAQ Stations (Y in [-477.5, -469.5])
    for bx in (-646.2, -641.2, -636.8):
        mb.box(bx - 1.35, bx + 1.35, -474.60, -473.50, z0 + 0.84, z0 + 0.90, "stainless")
        for lx in (bx - 1.28, bx + 1.28):
            for ly in (-474.52, -473.58):
                mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z0, z0 + 0.84, "black_steel")
        # Compressor rig + glowing HVAC telemetry display on bench
        mb.cyl(bx - 0.55, -474.05, z0 + 0.90, z0 + 1.38, 0.22, "machine_blue", 14)
        mb.box_uv01(bx + 0.20, bx + 0.95, -474.20, -474.14, z0 + 0.98, z0 + 1.44, "+Y", "hvac_screen", "rack_black")
        mb.box(bx + 0.54, bx + 0.60, -474.19, -474.15, z0 + 0.90, z0 + 0.98, "black_steel")
    for rx in (-639.2, -638.0):
        add_daq_rack(mb, rx - 0.42, rx + 0.42, -469.80, -469.00, z0, 1.92, front_face="-Y")

    # SW Receiving & High-Bay Rig Area (Y in [-488.5, -478.5]): Safety-Yellow A-Frame Gantry & Pallet Racks
    gx0, gx1 = -645.20, -640.40
    gy_c = -483.20
    mb.box(gx0, gx1, gy_c - 0.14, gy_c + 0.14, z0 + 3.55, z0 + 3.85, "safety_yellow")
    for gx in (gx0 + 0.14, gx1 - 0.14):
        mb.box(gx - 0.10, gx + 0.10, gy_c - 0.95, gy_c + 0.95, z0, z0 + 0.14, "safety_yellow")
        mb.cyl_ab((gx, gy_c - 0.80, z0 + 0.14), (gx, gy_c - 0.10, z0 + 3.55), 0.068, "safety_yellow", 10)
        mb.cyl_ab((gx, gy_c + 0.80, z0 + 0.14), (gx, gy_c + 0.10, z0 + 3.55), 0.068, "safety_yellow", 10)
    # Industrial pallet shelving cleanly centered in SW Receiving Bay (0 blocked West or East ribbon windows!)
    for py0 in (-486.0, -482.2):
        mb.box(-638.918, -637.882, py0 + 0.082, py0 + 2.718, z0 + 0.90, z0 + 0.96, "safety_yellow")
        mb.box(-638.918, -637.882, py0 + 0.082, py0 + 2.718, z0 + 1.90, z0 + 1.96, "safety_yellow")
        for lx in (-638.96, -637.84):
            for ly in (py0 + 0.04, py0 + 2.76):
                mb.box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, z0, z0 + 2.60, "machine_blue")
        mb.box(-638.85, -637.95, py0 + 0.30, py0 + 1.20, z0 + 0.96, z0 + 1.62, "barn_timber")
        mb.box(-638.85, -637.95, py0 + 1.50, py0 + 2.40, z0 + 1.96, z0 + 2.52, "barn_timber")

    # =======================================================================
    # 2. EAST WING (Mass D_E): ICONIC HEMI-ANECHOIC 3D WEDGE CHAMBER & CONTROL ROOM
    # =======================================================================
    # Positioned cleanly inset from East & North ribbon windows, aligned behind brick-infilled Bay 1!
    ac_x0, ac_x1 = -594.60, -585.20
    ac_y0, ac_y1 = -468.20, -458.40
    ac_h = 3.95
    ac_t = 0.28
    # Acoustic chamber structural steel/CMU enclosure
    mb.box(ac_x0, ac_x0 + ac_t, ac_y0, ac_y1, z0, z0 + ac_h, "cmu_white", face_mats={"+X": "rack_black"})
    mb.box(ac_x0 + ac_t, ac_x1 - ac_t, ac_y1 - ac_t, ac_y1, z0, z0 + ac_h, "cmu_white", face_mats={"-Y": "rack_black"})
    # East wall with heavy acoustic steel access door
    mb.wall_y_openings(ac_x1 - ac_t, ac_x1, ac_y0, ac_y1, z0, z0 + ac_h,
                       [(-466.40, -465.00, z0, z0 + 2.25)], "cmu_white", "rack_black", ext_side="+X")
    # South wall facing Control Room with WIDE observation window (X in [-592.40, -587.40], Z in [1.05, 2.55])!
    mb.wall_x_openings(ac_x0 + ac_t, ac_x1 - ac_t, ac_y0, ac_y0 + ac_t, z0, z0 + ac_h,
                       [(-592.40, -587.40, z0 + 1.05, z0 + 2.55)], "cmu_white", "rack_black", ext_side="-Y")
    # Double-glazed observation window frame & glass
    mb.box(-592.39, -587.41, ac_y0 + 0.04, ac_y0 + 0.24, z0 + 1.052, z0 + 1.12, "black_steel")
    mb.box(-592.39, -587.41, ac_y0 + 0.04, ac_y0 + 0.24, z0 + 2.48, z0 + 2.548, "black_steel")
    mb.box(-592.39, -592.32, ac_y0 + 0.04, ac_y0 + 0.24, z0 + 1.12, z0 + 2.48, "black_steel")
    mb.box(-587.48, -587.41, ac_y0 + 0.04, ac_y0 + 0.24, z0 + 1.12, z0 + 2.48, "black_steel")
    mb.box(-592.31, -587.49, ac_y0 + 0.12, ac_y0 + 0.16, z0 + 1.125, z0 + 2.475, "glass_control")
    # Chamber acoustic roof slab
    mb.box(ac_x0, ac_x1, ac_y0, ac_y1, z0 + ac_h, z0 + ac_h + 0.24, "cmu_white", face_mats={"-Z": "rack_black"})

    # TRUE 3D CHARCOAL FIBERGLASS ACOUSTIC WEDGE ARRAYS lining North, West, East walls & Ceiling!
    def add_wedge_pyramid(base_center, normal_vec, w_u, w_v, depth):
        bc = Vector(base_center)
        nv = Vector(normal_vec).normalized()
        up = Vector((0, 0, 1)) if abs(nv.z) < 0.9 else Vector((1, 0, 0))
        u = up.cross(nv).normalized() * (w_u * 0.5)
        v = nv.cross(u).normalized() * (w_v * 0.5)
        pts = [bc - u - v, bc + u - v, bc + u + v, bc - u + v]
        apex = bc + nv * depth
        mi = mb._mi("acoustic_wedge")
        vb = [mb.bm.verts.new(p) for p in pts]
        va = mb.bm.verts.new(apex)
        # Base face (opposite normal)
        fb = mb.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi
        fb.normal_update()
        mb._apply_world_box_uv(fb)
        for i in range(4):
            j = (i + 1) % 4
            f = mb.bm.faces.new([vb[i], vb[j], va])
            f.material_index = mi
            f.normal_update()
            mb._apply_world_box_uv(f)

    # North wall wedges (facing South -Y, 14x6 grid!)
    for ix in range(14):
        wx = ac_x0 + ac_t + 0.38 + ix * 0.60
        for iz in range(6):
            wz = z0 + 0.34 + iz * 0.58
            add_wedge_pyramid((wx, ac_y1 - ac_t - 0.004, wz), (0, -1, 0), 0.56, 0.54, 0.44)
    # West wall wedges (facing East +X, 14x6 grid!)
    for iy in range(14):
        wy = ac_y0 + ac_t + 0.44 + iy * 0.62
        for iz in range(6):
            wz = z0 + 0.34 + iz * 0.58
            add_wedge_pyramid((ac_x0 + ac_t + 0.004, wy, wz), (1, 0, 0), 0.58, 0.54, 0.44)
    # East wall wedges (north of access door, facing West -X)
    for iy in range(10):
        wy = -464.50 + iy * 0.60
        for iz in range(6):
            wz = z0 + 0.34 + iz * 0.58
            add_wedge_pyramid((ac_x1 - ac_t - 0.004, wy, wz), (-1, 0, 0), 0.56, 0.54, 0.44)
    # Ceiling wedges (facing Down -Z, 12x12 grid!)
    for ix in range(12):
        wx = ac_x0 + ac_t + 0.72 + ix * 0.68
        for iy in range(12):
            wy = ac_y0 + ac_t + 0.72 + iy * 0.68
            add_wedge_pyramid((wx, wy, z0 + ac_h - 0.004), (0, 0, -1), 0.64, 0.64, 0.46)

    # Center of Hemi-Anechoic Chamber: Precision Steel Turntable, Microphone Arc & Reference Speaker!
    tcx, tcy = 0.5 * (ac_x0 + ac_x1), 0.5 * (ac_y0 + ac_y1)
    mb.cyl(tcx, tcy, z0, z0 + 0.14, 1.45, "stainless", 28)
    mb.cyl(tcx, tcy, z0 + 0.14, z0 + 0.16, 1.38, "dark_bronze", 28)
    # Acoustic test rig on turntable (calibrated jet-nozzle / machine-acoustics source enclosure)
    mb.box(tcx - 0.42, tcx + 0.42, tcy - 0.32, tcy + 0.32, z0 + 0.16, z0 + 0.92, "machine_blue")
    mb.cyl(tcx, tcy, z0 + 0.92, z0 + 1.18, 0.24, "stainless", 16)
    # 5 Tripod Measurement Microphones arranged in a hemisphere arc around the turntable
    for ang_deg in (-60, -30, 0, 30, 60):
        ang = math.radians(ang_deg - 90)
        mx = tcx + 2.55 * math.cos(ang)
        my = tcy + 2.55 * math.sin(ang)
        mb.cyl(mx, my, z0, z0 + 0.08, 0.16, "black_steel", 10)
        mb.cyl(mx, my, z0 + 0.08, z0 + 1.55, 0.016, "chrome", 8)
        mb.cyl_ab((mx, my, z0 + 1.55), (mx - 0.35 * math.cos(ang), my - 0.35 * math.sin(ang), z0 + 1.42), 0.012, "brushed_brass", 8)

    # ACOUSTIC CONTROL ROOM (South of Wedge Chamber: Y in [-473.20, -468.25], looking North through window!)
    # Dual-tier walnut & steel Acoustic Control Console (X in [-592.60, -587.20], Y in [-470.50, -469.55])
    mb.box(-592.60, -587.20, -470.50, -469.55, z0 + 0.72, z0 + 0.77, "walnut")
    for lx in (-592.40, -590.00, -587.40):
        mb.box(lx - 0.05, lx + 0.05, -470.40, -469.65, z0, z0 + 0.72, "black_steel")
    # 3 glowing real-time FFT Spectrum Monitors facing South (-Y toward engineers, stand stops cleanly at monitor bottom!)
    for mx in (-591.40, -589.90, -588.40):
        mb.box(mx - 0.03, mx + 0.03, -469.78, -469.74, z0 + 0.77, z0 + 0.90, "black_steel")
        mb.box_uv01(mx - 0.42, mx + 0.42, -469.80, -469.74, z0 + 0.90, z0 + 1.38, "-Y", "spectrum_screen", "rack_black")
    add_office_chair(mb, -591.10, -471.25, z0, facing="+Y")
    add_office_chair(mb, -588.70, -471.25, z0, facing="+Y")
    add_daq_rack(mb, -594.40, -593.40, -470.60, -469.40, z0, 1.92, front_face="+X")
    add_daq_rack(mb, -586.60, -585.60, -470.60, -469.40, z0, 1.92, front_face="-X")

    # VIBRATION & MODAL ANALYSIS LAB (South Half of East Wing: Y in [-488.5, -474.5])
    for vy in (-478.0, -483.8):
        # Heavy steel/granite seismic isolation optical tables (3.4 x 1.5 m)
        mb.box(-589.50, -586.10, vy - 0.75, vy + 0.75, z0 + 0.80, z0 + 0.94, "dark_bronze")
        for lx in (-589.20, -586.40):
            for ly in (vy - 0.62, vy + 0.62):
                mb.cyl(lx, ly, z0, z0 + 0.80, 0.085, "black_steel", 12)
        # Electrodynamic shaker & laser vibrometer head on table
        mb.cyl(-588.40, vy, z0 + 0.94, z0 + 1.44, 0.24, "machine_blue", 16)
        mb.box(-587.20, -586.65, vy - 0.16, vy + 0.16, z0 + 0.94, z0 + 1.24, "stainless")
    add_office_desk(mb, -581.50, -482.50, z0, facing="-X", screen_mat="spectrum_screen")
    add_office_desk(mb, -581.50, -476.50, z0, facing="-X", screen_mat="spectrum_screen")

    # =======================================================================
    # 3. SW SKYLIT MACHINE SHOP (Mass B1) & SE SKYLIT CHILLER LAB (Mass B2)
    # =======================================================================
    # SW Machine Shop directly under cut skylight (X in [-629.5,-622.5], Y in [-515.0,-502.5])
    # Vertical Knee Milling Machine (machine_blue + stainless table)
    mx, my = -627.60, -507.60
    mb.box(mx - 0.55, mx + 0.55, my - 0.65, my + 0.65, z0, z0 + 0.18, "machine_blue")
    mb.box(mx - 0.34, mx + 0.34, my - 0.55, my + 0.05, z0 + 0.18, z0 + 1.98, "machine_blue")
    mb.box(mx - 0.75, mx + 0.75, my + 0.06, my + 0.48, z0 + 0.96, z0 + 1.08, "stainless")
    mb.box(mx - 0.24, mx + 0.24, my - 0.20, my + 0.45, z0 + 1.80, z0 + 2.15, "machine_blue")
    mb.cyl(mx, my + 0.26, z0 + 1.38, z0 + 1.80, 0.075, "chrome", 12)
    # Metal Engine Lathe (X = -624.40, Y = -507.60)
    mb.box(-625.20, -623.60, -509.40, -505.80, z0, z0 + 0.88, "machine_blue")
    mb.box(-625.00, -623.80, -509.20, -508.20, z0 + 0.88, z0 + 1.42, "machine_blue")
    mb.box(-624.85, -623.95, -508.20, -506.00, z0 + 0.88, z0 + 1.02, "stainless")
    mb.cyl(-624.40, -507.80, z0 + 1.01, z0 + 1.24, 0.14, "chrome", 14)
    # 2 Red Rolling Tool Chests + Heavy Oak-Top Steel Workbenches
    for ty in (-513.0, -503.2):
        mb.box(-629.20, -628.20, ty - 0.85, ty + 0.85, z0, z0 + 1.08, "tool_red")
        mb.box(-629.22, -628.18, ty - 0.86, ty + 0.86, z0 + 1.08, z0 + 1.13, "oak_floor")
    mb.box(-626.80, -623.40, -514.20, -513.10, z0 + 0.86, z0 + 0.93, "oak_floor")
    for lx in (-626.70, -623.50):
        for ly in (-514.12, -513.18):
            mb.box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, z0, z0 + 0.86, "black_steel")

    # SE Chiller Plant & Calibration Lab directly under SE cut skylight (Mass B2)
    for cy in (-506.8, -510.2):
        # Twin industrial blue glycol chillers w/ insulated pressure vessels & red/blue headers
        mb.box(-603.40, -599.80, cy - 0.72, cy + 0.72, z0, z0 + 0.22, "dark_bronze")
        mb.cyl_ab((-603.20, cy, z0 + 0.88), (-600.00, cy, z0 + 0.88), 0.44, "machine_blue", 18)
        mb.cyl(-602.40, cy, z0 + 0.22, z0 + 0.55, 0.14, "black_steel", 10)
        mb.cyl(-600.80, cy, z0 + 0.22, z0 + 0.55, 0.14, "black_steel", 10)
        mb.cyl(-600.40, cy + 0.52, z0 + 0.88, z0 + 2.85, 0.075, "pipe_blue", 12)
        mb.cyl(-602.80, cy + 0.52, z0 + 0.88, z0 + 2.85, 0.075, "pipe_red", 12)
        # Overhead horizontal header runs connecting cleanly into West barn masonry wall (0 mid-air pipe ends!)
        mb.cyl_ab((B2_X0 + 0.01, cy + 0.52, z0 + 2.85), (-600.35, cy + 0.52, z0 + 2.85), 0.072, "pipe_blue", 12)
        mb.cyl_ab((B2_X0 + 0.01, cy + 0.22, z0 + 2.62), (-602.75, cy + 0.22, z0 + 2.62), 0.072, "pipe_red", 12)
        mb.cyl_ab((-602.80, cy + 0.52, z0 + 2.85), (-602.80, cy + 0.22, z0 + 2.62), 0.068, "pipe_red", 10)
    # Transducer calibration bench
    mb.box(-603.80, -600.60, -516.80, -515.70, z0 + 0.84, z0 + 0.90, "stainless")
    for lx in (-603.70, -600.70):
        for ly in (-516.72, -515.78):
            mb.box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, z0, z0 + 0.84, "black_steel")
    mb.box(-602.23, -602.17, -516.29, -516.25, z0 + 0.90, z0 + 0.96, "black_steel")
    mb.box_uv01(-602.60, -601.80, -516.30, -516.24, z0 + 0.96, z0 + 1.40, "+Y", "hvac_screen", "rack_black")

    # =======================================================================
    # 4. SOUTH HIGH-BAY CONCRETE REVERBERATION CHAMBER (Mass C, pbuildings:576!)
    # =======================================================================
    # Thick internal concrete partition dividing West Equipment Airlock (X in [-629.4,-625.2]) from Chamber
    mb.wall_y_openings(-625.35, -625.00, C_Y0 + tc, C_Y1 - tc, z0, 6.60,
                       [(-532.40, -529.60, z0, z0 + 3.20)], "concrete_reverb", "concrete_reverb")
    # Heavy steel sliding acoustic door on airlock partition
    mb.box(-625.00, -624.82, -532.38, -529.62, z0 + 0.02, z0 + 3.18, "stainless")
    # Massive Heavy-Gauge Stainless Reverberation Vault Door at North Entry (X in [-616.0,-613.8], pbuildings:576!)
    # Hinged slightly ajar (cracked open 25 deg into corridor? Keep neatly framed & latched cleanly in jamb for 0 SAT!)
    mb.box(-615.98, -613.82, C_Y1 - tc + 0.06, C_Y1 - 0.06, z0 + 0.02, z0 + 2.55, "stainless")
    # Heavy vertical cam-lock steel bar & lever latch on both faces of vault door
    for vy in (C_Y1 - 0.03, C_Y1 - tc + 0.03):
        mb.cyl(-614.12, vy, z0 + 0.35, z0 + 2.25, 0.024, "chrome", 10)
        mb.box(-614.28, -613.96, vy - 0.035, vy + 0.035, z0 + 1.15, z0 + 1.24, "black_steel")

    # 6 Angled Suspended Acoustic Diffuser Panels hanging on steel rigging cables anchored to Z=6.60 ceiling!
    diffusers = [
        (-622.2, -532.8, 4.35, 0.32, 0.18),
        (-618.2, -533.0, 4.65, -0.28, 0.22),
        (-614.4, -532.6, 4.20, 0.25, -0.25),
        (-622.0, -528.4, 4.70, -0.30, -0.18),
        (-618.0, -528.2, 4.15, 0.35, 0.15),
        (-614.2, -528.5, 4.55, -0.22, 0.28),
    ]
    for dx, dy, dz, rx, ry in diffusers:
        hw, hd = 1.15, 0.85
        # 4 tilted corners of diffuser panel
        c0 = (dx - hw, dy - hd, dz - rx * hw - ry * hd)
        c1 = (dx + hw, dy - hd, dz + rx * hw - ry * hd)
        c2 = (dx + hw, dy + hd, dz + rx * hw + ry * hd)
        c3 = (dx - hw, dy + hd, dz - rx * hw + ry * hd)
        mb.roof_slab_from_quad(c0, c1, c2, c3, 0.045, "diffuser_panel", "diffuser_panel", "dark_bronze", "X", (dx, dy, dz))
        # 4 vertical stainless rigging cables anchored cleanly from panel corners straight up to concrete ceiling Z=6.60!
        for cx, cy, cz in (c0, c1, c2, c3):
            mb.cyl(cx, cy, cz, 6.60, 0.008, "stainless", 6)

    # Dodecahedron Omnidirectional Sound Source on Black Tripod Stand (center of Reverberation Chamber!)
    sx, sy = -619.60, -530.80
    for ang in (0, 120, 240):
        a = math.radians(ang)
        mb.cyl_ab((sx + 0.45 * math.cos(a), sy + 0.45 * math.sin(a), z0), (sx, sy, z0 + 0.82), 0.018, "black_steel", 8)
    mb.cyl(sx, sy, z0 + 0.78, z0 + 1.55, 0.022, "chrome", 10)
    mb.bevel_pillow(sx - 0.22, sx + 0.22, sy - 0.22, sy + 0.22, z0 + 1.52, z0 + 1.96, "dodec_orange", 0.09, 3)
    # Rotating Microphone Boom Arm Stand at (-615.60, -530.20)
    bx, by = -615.60, -530.20
    mb.cyl(bx, by, z0, z0 + 0.14, 0.26, "black_steel", 14)
    mb.cyl(bx, by, z0 + 0.14, z0 + 1.65, 0.024, "chrome", 10)
    mb.cyl_ab((bx - 0.65, by - 0.35, z0 + 1.52), (bx + 1.35, by + 0.72, z0 + 1.92), 0.014, "stainless", 8)

    return mb.finalize()


def build_floor2_hayloft(coll, root):
    """Floor 2 — 1971-72 Historic Gambrel Hay-Loft Collaboration Lounge & 11 Graduate Student Offices."""
    mb = MeshBuilder("HERL_Floor2_HayLoft", coll, root)
    z0 = F2_SLAB_TOP
    tb = WALL_EXT_B
    wi = WALL_INT

    # =======================================================================
    # 1. NORTH HAY-HOOD COLLABORATION LOUNGE (X in [-617.2,-610.6], Y in [-496.5,-485.3])
    #    Sunlit directly through the 4-light segmental-arched north hay-hood window!
    # =======================================================================
    mb.box(-616.00, -611.60, -490.20, -486.00, z0, z0 + 0.015, "rug_charcoal")
    add_lounge_chair(mb, -613.80, -489.55, z0 + 0.015, facing="+Y", mat="leather_charcoal", width=2.10)
    add_lounge_chair(mb, -615.55, -487.80, z0 + 0.015, facing="+X", mat="fabric_gold", width=0.86)
    add_lounge_chair(mb, -612.05, -487.80, z0 + 0.015, facing="-X", mat="fabric_gold", width=0.86)
    # Walnut coffee table
    mb.box(-614.50, -613.10, -488.35, -487.35, z0 + 0.40, z0 + 0.45, "walnut")
    for lx in (-614.42, -613.18):
        for ly in (-488.28, -487.42):
            mb.box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0 + 0.015, z0 + 0.40, "black_steel")
    # Collaboration table & chairs behind stairwell overlook
    mb.box(-615.60, -612.20, -495.50, -494.30, z0 + 0.72, z0 + 0.77, "walnut")
    for lx in (-615.30, -612.50):
        mb.box(lx - 0.05, lx + 0.05, -495.25, -494.55, z0, z0 + 0.72, "black_steel")
    for cx in (-614.90, -613.90, -612.90):
        add_office_chair(mb, cx, -493.80, z0, facing="-Y")
        add_office_chair(mb, cx, -496.00, z0, facing="+Y")

    # =======================================================================
    # 2. 11 GRADUATE STUDENT LOFT OFFICES (4 West A1 + 4 East A1 + 3 South A2)
    #    Low-wall architectural partitions (H = 2.65 m) under the vaulted gambrel rafters + continuous baseboards!
    # =======================================================================
    hp = 2.65
    # West Wing of Hay-Loft (X in [-629.3, -619.6]): 2 North + 2 South offices flanking center aisle Y in [-494.2,-491.8]
    # Corridor walls with wide doorways
    mb.wall_x_openings(A1_X0 + tb, -619.60, -491.85, -491.71, z0, z0 + hp,
                       [(-627.00, -625.95, z0, z0 + 2.15), (-622.20, -621.15, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    mb.wall_x_openings(A1_X0 + tb, -619.60, -494.35, -494.21, z0, z0 + hp,
                       [(-627.00, -625.95, z0, z0 + 2.15), (-622.20, -621.15, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    # Cross dividers at X = -624.50 and East closing ends at X = -619.60 — SLOPED TO STAY >= 0.35m BELOW GAMBREL ROOF!
    for dx in (-624.50, -619.60):
        # North divider: stays cleanly below lower North gambrel slope (Y=-491.71 -> -486.65)
        mb.quad_prism_x(dx - 0.07, dx + 0.07, [
            (-491.71, z0), (-486.65, z0),
            (-486.65, 5.10), (-488.05, z0 + hp), (-491.71, z0 + hp)
        ], "drywall_warm")
        # South divider: stays cleanly below lower South gambrel slope (Y=-499.55 -> -494.35)
        mb.quad_prism_x(dx - 0.07, dx + 0.07, [
            (-499.55, z0), (-494.35, z0),
            (-494.35, z0 + hp), (-498.15, z0 + hp), (-499.55, 5.10)
        ], "drywall_warm")
    add_baseboard_x(mb, A1_X0 + tb, -619.60, -491.85, -1, z0)
    add_baseboard_x(mb, A1_X0 + tb, -619.60, -494.21, +1, z0)

    # 4 West Graduate Student Offices (desks, monitors, chairs, bookcases)
    for ox in (-626.80, -622.00):
        add_office_desk(mb, ox, -488.80, z0, facing="-Y", screen_mat="hvac_screen")
        add_bookcase(mb, ox - 1.40, ox - 0.50, -491.68, -491.32, z0, 1.55)
        add_office_desk(mb, ox, -497.20, z0, facing="+Y", screen_mat="spectrum_screen")
        add_bookcase(mb, ox - 1.40, ox - 0.50, -494.74, -494.38, z0, 1.55)

    # East Wing of Hay-Loft (X in [-609.9, -599.5], cleanly East of timber truss at X=-610.2!): 2 North + 2 South offices
    mb.wall_x_openings(-609.90, A1_X1 - tb, -491.85, -491.71, z0, z0 + hp,
                       [(-608.00, -606.95, z0, z0 + 2.15), (-603.20, -602.15, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    mb.wall_x_openings(-609.90, A1_X1 - tb, -494.35, -494.21, z0, z0 + hp,
                       [(-608.00, -606.95, z0, z0 + 2.15), (-603.20, -602.15, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    for dx in (-609.90, -605.00):
        mb.quad_prism_x(dx - 0.07, dx + 0.07, [
            (-491.71, z0), (-486.65, z0),
            (-486.65, 5.10), (-488.05, z0 + hp), (-491.71, z0 + hp)
        ], "drywall_warm")
        mb.quad_prism_x(dx - 0.07, dx + 0.07, [
            (-499.55, z0), (-494.35, z0),
            (-494.35, z0 + hp), (-498.15, z0 + hp), (-499.55, 5.10)
        ], "drywall_warm")
    add_baseboard_x(mb, -609.90, A1_X1 - tb, -491.85, -1, z0)
    add_baseboard_x(mb, -609.90, A1_X1 - tb, -494.21, +1, z0)
    # Whiteboard on lounge East wall (X = -609.97 facing West into collaboration lounge!)
    mb.box_uv01(-610.03, -609.972, -490.80, -488.20, z0 + 0.95, z0 + 2.25, "-X", "whiteboard", "silver_alum")

    for ox in (-607.60, -602.30):
        add_office_desk(mb, ox, -488.80, z0, facing="-Y", screen_mat="spectrum_screen")
        add_bookcase(mb, ox + 0.50, ox + 1.40, -491.68, -491.32, z0, 1.55)
        add_office_desk(mb, ox, -497.20, z0, facing="+Y", screen_mat="hvac_screen")
        add_bookcase(mb, ox + 0.50, ox + 1.40, -494.74, -494.38, z0, 1.55)

    # South Stem Hay-Loft Offices (Mass A2: 3 Graduate Student Offices along Y in [-522.0, -501.0])
    # Central aisle X in [-615.0, -612.7] flanked by 3 offices (2 West + 1 large East studio)
    mb.wall_y_openings(-615.14, -615.00, -521.50, -501.00, z0, z0 + hp,
                       [(-506.00, -504.95, z0, z0 + 2.15), (-516.00, -514.95, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    # Sloped divider inside Mass A2 West offices (stays strictly >= 0.35m below A2 West gambrel roof!)
    mb.quad_prism_y(-511.07, -510.93, [
        (A2_X0 + 0.55, z0), (-615.14, z0),
        (-615.14, z0 + hp), (-619.50, z0 + hp), (A2_X0 + 0.55, 5.10)
    ], "drywall_warm")
    mb.wall_y_openings(-612.70, -612.56, -521.50, -501.00, z0, z0 + hp,
                       [(-511.50, -510.30, z0, z0 + 2.15)], "drywall_warm", "drywall_warm")
    add_baseboard_y(mb, -521.50, -501.00, -615.00, +1, z0)
    add_baseboard_y(mb, -521.50, -501.00, -612.70, -1, z0)
    # Furnish the 3 South stem grad offices
    add_office_desk(mb, -618.10, -505.50, z0, facing="+X", screen_mat="spectrum_screen")
    add_office_desk(mb, -618.10, -515.50, z0, facing="+X", screen_mat="hvac_screen")
    add_office_desk(mb, -609.60, -511.00, z0, facing="-X", screen_mat="spectrum_screen")
    add_bookcase(mb, -607.20, -606.85, -514.00, -511.80, z0, 1.55)

    return mb.finalize()


def build_interior_lights_and_fixtures(coll, root):
    """Physical recessed/suspended ceiling luminaires + ray-invisible native Cycles AREA lights."""
    mb = MeshBuilder("HERL_Interior_Luminaires", coll, root)

    def add_area(name, loc, sx, sy, energy, rgb=(1.0, 0.96, 0.90), rot=(0.0, 0.0, 0.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = rgb
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        # Strictly camera & glossy ray invisible so zero floating white glowing cards ever appear!
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lo.parent = root
        return lo

    def add_ceiling_panel(cx, cy, z_ceil, sx, sy, mat="lamp_warm"):
        mb.box(cx - sx * 0.5, cx + sx * 0.5, cy - sy * 0.5, cy + sy * 0.5, z_ceil - 0.035, z_ceil - 0.002, "silver_alum")
        mb.box(cx - sx * 0.45, cx + sx * 0.45, cy - sy * 0.45, cy + sy * 0.45, z_ceil - 0.042, z_ceil - 0.035, mat)

    def add_suspended_linear(cx, cy, z_top, z_fix, length_x, mat="lamp_lab"):
        """Suspended LED shop/lab fixture hung on 2 steel rods directly from z_top (0 floating!)."""
        mb.box(cx - length_x * 0.5, cx + length_x * 0.5, cy - 0.09, cy + 0.09, z_fix, z_fix + 0.055, "silver_alum")
        mb.box(cx - length_x * 0.48, cx + length_x * 0.48, cy - 0.075, cy + 0.075, z_fix - 0.012, z_fix, mat)
        for rx in (cx - length_x * 0.36, cx + length_x * 0.36):
            mb.cyl(rx, cy, z_fix + 0.055, z_top, 0.008, "stainless", 6)

    # Floor 1 Barn Lobby, Offices, Conference & Restrooms
    for lx, ly in [(-614.2, -487.8), (-614.2, -491.0), (-609.6, -489.0), (-619.2, -489.0),
                   (-625.5, -489.0), (-625.5, -496.0), (-603.5, -494.8), (-616.5, -504.0),
                   (-616.5, -514.0), (-616.5, -521.5)]:
        add_ceiling_panel(lx, ly, F1_CEIL_BOT, 1.15, 0.55, "lamp_warm")
    add_area("L_1F_Lobby_N", (-614.2, -488.2, 3.36), 3.6, 2.4, 340, (1.0, 0.95, 0.88))
    add_area("L_1F_Lobby_E", (-609.8, -489.5, 3.36), 2.4, 2.4, 240, (1.0, 0.95, 0.88))
    add_area("L_1F_Stairwell", (-618.4, -493.5, 8.20), 1.4, 3.8, 320, (1.0, 0.95, 0.88))
    add_area("L_1F_WestOff_N", (-625.5, -489.0, 3.36), 2.6, 2.2, 220, (1.0, 0.95, 0.88))
    add_area("L_1F_WestOff_S", (-625.5, -496.0, 3.36), 2.6, 2.2, 220, (1.0, 0.95, 0.88))
    add_area("L_1F_Conference", (-603.5, -494.8, 3.36), 3.8, 2.2, 300, (1.0, 0.95, 0.90))
    add_area("L_1F_Restroom_M", (-609.5, -501.8, 3.36), 2.0, 1.6, 180, (1.0, 0.97, 0.94))
    add_area("L_1F_Restroom_W", (-609.5, -505.8, 3.36), 2.0, 1.6, 180, (1.0, 0.97, 0.94))
    add_area("L_1F_Corridor_S", (-616.5, -514.0, 3.36), 2.4, 6.0, 320, (1.0, 0.96, 0.90))

    # West Wing Thermal/HVAC Labs (suspended linear fixtures from metal deck Z=4.96)
    for ly in (-456.2, -462.5, -469.5, -475.5, -482.5, -487.0):
        add_suspended_linear(-644.0, ly, 4.96, 4.25, 3.2, "lamp_lab")
        add_suspended_linear(-637.2, ly, 4.96, 4.25, 3.2, "lamp_lab")
    add_area("L_1F_WestLab_N", (-640.0, -462.5, 4.15), 6.0, 8.0, 680, (0.96, 0.98, 1.0))
    add_area("L_1F_WestLab_Mid", (-642.0, -474.0, 4.15), 7.0, 5.0, 560, (0.96, 0.98, 1.0))
    add_area("L_1F_WestLab_S", (-642.5, -483.5, 4.15), 6.0, 5.0, 480, (0.96, 0.98, 1.0))

    # East Wing Acoustics & Vibration Labs + Hemi-Anechoic Chamber interior & Control Room
    for ly in (-471.0, -477.5, -483.5):
        add_suspended_linear(-588.0, ly, 4.96, 4.25, 3.2, "lamp_lab")
        add_suspended_linear(-581.2, ly, 4.96, 4.25, 3.2, "lamp_lab")
    add_area("L_1F_Anechoic", (-589.9, -463.3, 3.45), 3.2, 3.2, 420, (0.98, 0.97, 0.95))
    add_area("L_1F_ControlRm", (-589.9, -470.8, 4.15), 4.0, 2.2, 300, (0.96, 0.97, 1.0))
    add_area("L_1F_VibLab", (-586.5, -481.0, 4.15), 7.0, 7.0, 640, (0.96, 0.98, 1.0))

    # SW Machine Shop & SE Chiller Lab (under cut skylights)
    add_area("L_1F_SW_Shop", (-626.2, -508.5, 3.45), 4.5, 6.5, 440, (0.98, 0.98, 1.0))
    add_area("L_1F_SE_Chiller", (-601.5, -509.0, 3.45), 4.0, 6.5, 420, (0.98, 0.98, 1.0))

    # South High-Bay Concrete Reverberation Chamber (Z = 6.45 m)
    add_suspended_linear(-618.0, -530.5, 6.60, 6.15, 4.2, "lamp_lab")
    add_area("L_1F_Reverb_Main", (-618.2, -530.5, 6.05), 7.5, 6.0, 950, (0.97, 0.98, 1.0))

    # Floor 2 Hay-Loft Lounge & 11 Grad Offices (hanging linear fixtures anchored directly to roof ridge deck, clear of trusses!)
    for lx in (-624.8, -613.8, -603.8):
        add_suspended_linear(lx, -493.0, A1_Z_RIDGE - 0.22, 7.20, 2.2, "lamp_warm")
    add_area("L_2F_HayLounge", (-613.8, -489.0, 7.60), 4.2, 4.2, 460, (1.0, 0.95, 0.88))
    add_area("L_2F_WestOff", (-624.5, -493.0, 7.10), 6.0, 6.0, 520, (1.0, 0.95, 0.88))
    add_area("L_2F_EastOff", (-604.5, -493.0, 7.10), 6.0, 6.0, 520, (1.0, 0.95, 0.88))
    add_area("L_2F_SouthOff", (-613.8, -511.0, 7.10), 5.0, 10.0, 540, (1.0, 0.95, 0.88))

    return mb.finalize()


# ---------------------------------------------------------------------------
# CLEAN SCENE ASSEMBLY & EXPORT (PRESERVING EXACT WORLD-SPACE MANIFEST CONTRACT)
# ---------------------------------------------------------------------------
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    # Clean collection & single identity root empty
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)

    # Configure Cycles + AgX color management
    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Build packed RGBA textures & linear PBR materials
    build_materials()

    # Build all architectural & interior meshes parented cleanly to AssetRoot
    build_1957_wings_and_hyphens(coll, root)
    build_historic_barn_exterior(coll, root)
    build_skylit_wings_and_reverb_block(coll, root)
    build_interior_structure_and_stairs(coll, root)
    build_floor1_barn_and_restrooms(coll, root)
    build_floor1_labs_and_chambers(coll, root)
    build_floor2_hayloft(coll, root)
    build_interior_lights_and_fixtures(coll, root)

    # Guarantee 0 unparented objects, 0 stray cameras/curves/fonts, 100% packed portable RGBA paths
    for img in bpy.data.images:
        if img.name != "Render Result":
            assert img.packed_file is not None, f"Image {img.name} is not packed!"
            if img.packed_files:
                img.packed_files[0].filepath = f"//textures/{img.name}.png"

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # Save cleanly (without .blend1 backup)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=ASSET_PATH, compress=True)

    # Quick build summary
    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]
    total_polys = sum(len(o.data.polygons) for o in meshes)
    xs, ys, zs = [], [], []
    for o in meshes:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"R146_HERL_BUILD_OK: meshes={len(meshes)} lights={len(lights)} polys={total_polys} "
          f"mats={len(bpy.data.materials)} imgs={len(bpy.data.images)}")
    print(f"BOUNDS: X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] Z=[{min(zs):.4f}, {max(zs):.4f}]")


if __name__ == "__main__":
    build_all()
