"""
Second-Pass Museum-Grade Exterior & Interior Rebuild for:
  R190: John T. McCutcheon Residence Hall (MCUT, 400 McCutcheon Drive, opened 1963)
  Architect: Walter Scholer & Associates (1963); 2014-2016 multi-phase tower renovations.
  Stable Asset ID: mccutcheon_hall

Manifest Contract (modular/manifest.json):
  - File: modular/buildings/mccutcheon_hall.blend
  - Scene: Building_mccutcheon_hall
  - Collection: Asset_mccutcheon_hall
  - Root Empty: AssetRoot_mccutcheon_hall at (0.0, 0.0, 0.0), scale (1.0, 1.0, 1.0)
  - local_coordinates = True, placement_origin_xy_m = [-1215.0, -260.0]

Calibrated 1:1 to 26+ primary sources in audit/mccutcheon_hall/second_pass/sources/:
  - Purdue GIS BuildingShapesZip4 FID 57 (27 vertices, local X [-37.80, +31.56], Y [-43.86, +42.57], +0.3264 deg CCW)
  - Purdue GIS floor elevations (G=0.0, F01=8.7, ..., F07=60.9, R=69.5 ft -> 2.652 m/floor, 21.18 m roof)
  - USGS 3DEP 2017-2018 LiDAR (p50=20.88 m tower roofs; p95=25.93 m, p99=26.02 m, max=26.16 m twin penthouses)
  - Esri World Imagery z19 aerial overlay (confirms 2 open-air inner courtyards, 3-part tower penthouses, central roof penthouse)
  - 24 rectilinear Google Street View captures (March/May 2026 leaf-off + East/North views) + Purdue Housing official photos & room SVG/closet dims.
"""

import math
import os
from pathlib import Path
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix

# =============================================================================
# 1. EXACT GEODETIC, ARCHITECTURAL & VERTICAL CONSTANTS
# =============================================================================
BLDG_ID = "mccutcheon_hall"
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSET_PATH = REPO_ROOT / "modular" / "buildings" / f"{BLDG_ID}.blend"
SCENE_NAME = f"Building_{BLDG_ID}"
COLL_NAME = f"Asset_{BLDG_ID}"
ROOT_NAME = f"AssetRoot_{BLDG_ID}"

# Principal axis transform matching Purdue GIS FID 57 within <= 0.12 m
CX = -5.939
CY = -0.651
THETA = math.radians(0.3264)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    """Transform orthogonal building coordinates (u=East, v=North, z=Up) to local asset XYZ."""
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


# Tower plan envelopes in (u, v)
U_T0, U_T1 = -31.52, 31.52          # 63.04 m E-W span (GIS: 63.04-63.09 m)
V_NT0, V_NT1 = 30.75, 43.04         # North Tower N-S (12.29 m deep)
V_ST0, V_ST1 = -43.04, -30.75       # South Tower N-S (12.29 m deep)

# 16 structural bays across each tower (pitch = 3.90 m, symmetric about u = 0)
BAY_PITCH = 3.90
U_BAYS = [-29.25 + i * BAY_PITCH for i in range(16)]
RIBBON_W = 1.36                     # Continuous vertical window+spandrel ribbon width
T_EXT = 0.34                        # Exterior wall total thickness (0.20 masonry + 0.14 interior lining)
T_LINING = 0.10                     # Interior drywall lining thickness on exterior walls (prevents brick showing indoors)
T_INT = 0.14                        # Interior partition wall thickness

# Vertical stack (meters, Z=0.00 grade)
N_FLOORS = 8
FH = 2.652                          # Exact Purdue GIS 8.70 ft/floor
SLAB_T = 0.18
Z_T_BASE_FL = 0.15                  # Tower Floor 1 finished floor
Z_LIME_TOP = 2.68                   # Top of Indiana limestone 1F exterior cladding
Z_TOWER_ROOF = 21.32                # Flat EPDM roof deck top (clears Floor 8 ceiling 21.186 cleanly!)
Z_TOWER_PAR = 21.56                 # Brick parapet top
Z_TOWER_COPE = 21.74                # Indiana limestone coping top
Z_PENT_TOP = 25.95                  # 3-part rooftop penthouse top (LiDAR p95=25.93 m, p99=26.02 m)

# Central Commons & Connectors horizontal bounds (Purdue GIS FID 57)
U_COM_W = -24.45                    # West solar screen face (GIS v20-v21)
U_COM_WALL_W = -23.82               # Recessed brick/storefront wall plane behind solar screen
U_COM_E = 13.35                     # Main commons east spine (GIS v02-v03, v12-v13)
V_COM_S, V_COM_N = -19.42, 19.42    # 38.84 m N-S length (8 solar screen panels!)

# NW & SW Main Entrance Pavilions (West facing) & Open-Air Courtyards & East Bridges
U_ENT_W, U_ENT_E = -19.07, -9.80    # 9.27 m E-W glass-through entrance pavilions
U_CTY_W, U_CTY_E = -9.80, 8.80      # 18.60 m E-W open-air inner courtyards!
U_BRG_W, U_BRG_E = 8.80, 13.35      # 4.55 m E-W enclosed east corridor bridges

# East stepped brick service wings (GIS FID 57 v04..v11)
U_ENE_E = 29.82; V_ENE_S, V_ENE_N = 9.20, 19.38
U_EMN_E = 33.15; V_EMN_S, V_EMN_N = 3.22, 9.20
U_ERE_E = 34.42; V_ERE_S, V_ERE_N = -6.11, 3.22
U_ESE_E = 37.38; V_ESE_S, V_ESE_N = -19.40, -6.11

# Central Commons vertical elevations
Z_COM_FL = 0.75                     # Commons main floor (5 exterior steps @ 0.15 m from grade!)
Z_ENT_CL = 3.70                     # NW/SW Entrance Pavilion ceiling
Z_ENT_RF = 3.86                     # NW/SW Entrance roof deck
Z_ENT_FASCIA = 4.22                 # NW/SW Entrance white/limestone roof fascia top
Z_COM_CL = 5.15                     # Grand Commons ceiling
Z_COM_RF = 5.38                     # Main Commons roof membrane
Z_COM_FASCIA = 5.82                 # Projecting West Solar Screen cornice fascia top
Z_COM_PENT_TOP = 8.22               # Central Commons raised ribbed-metal penthouse top
Z_EAST_PAR = 5.48                   # East NE & Mid-East wings parapet top
Z_ESE_PAR = 4.78                    # East SE loading wing parapet top


def z_fl(f: int) -> float:
    return Z_T_BASE_FL + f * FH


def z_cl(f: int) -> float:
    return z_fl(f) + (FH - SLAB_T)


# =============================================================================
# 2. PACKED PROCEDURAL RGBA TEXTURES (100% SELF-CONTAINED, ZERO EXTERNAL PATHS)
# =============================================================================
def pack_numpy_rgba(name: str, rgba: np.ndarray, is_data: bool = False) -> bpy.types.Image:
    """Create a Blender Image directly from a float32 HxWx4 array and pack it as RGBA PNG."""
    h, w, _ = rgba.shape
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if is_data else "sRGB"
    img.pixels.foreach_set(np.clip(rgba, 0.0, 1.0).astype(np.float32).ravel())
    img.filepath_raw = f"//textures/{name}.png"
    img.file_format = "PNG"
    img.pack()
    return img


def _tile_noise(h: int, w: int, seed: int, octaves=((8, 0.55), (24, 0.30), (64, 0.15))) -> np.ndarray:
    """Fast periodic tileable value noise using numpy FFT/cosine harmonics."""
    rng = np.random.default_rng(seed)
    yy = np.linspace(0.0, 2.0 * np.pi, h, endpoint=False)[:, None]
    xx = np.linspace(0.0, 2.0 * np.pi, w, endpoint=False)[None, :]
    out = np.zeros((h, w), dtype=np.float32)
    for freq, amp in octaves:
        acc = np.zeros((h, w), dtype=np.float32)
        for _ in range(4):
            kx = int(rng.integers(1, max(2, freq)))
            ky = int(rng.integers(1, max(2, freq)))
            ph = float(rng.uniform(0.0, 2.0 * np.pi))
            acc += np.sin(kx * xx + ky * yy + ph)
        out += amp * (acc / 4.0)
    # Add fine per-pixel grain
    out += 0.12 * rng.standard_normal((h, w)).astype(np.float32)
    mn, mx = out.min(), out.max()
    return (out - mn) / max(1e-6, mx - mn)


def generate_all_textures() -> dict:
    """Generate and pack crisp seamless architectural RGBA textures directly into the .blend."""
    tex = {}
    rng = np.random.default_rng(1963)

    # 1. Purdue Warm Russet-Red Running-Bond Brick (Albedo + Bump, 512x512)
    S = 512
    n_rows, n_cols = 16, 8
    rh, cw = S // n_rows, S // n_cols
    mortar_h, mortar_w = 3, 3
    brick_alb = np.zeros((S, S, 4), dtype=np.float32)
    brick_bmp = np.zeros((S, S, 4), dtype=np.float32)
    grain = _tile_noise(S, S, 101)
    # Base mortar
    brick_alb[:, :, 0] = 0.45 + 0.05 * grain
    brick_alb[:, :, 1] = 0.42 + 0.04 * grain
    brick_alb[:, :, 2] = 0.38 + 0.04 * grain
    brick_alb[:, :, 3] = 1.0
    brick_bmp[:, :, :3] = 0.18
    brick_bmp[:, :, 3] = 1.0

    for r in range(n_rows):
        y0 = r * rh + mortar_h // 2
        y1 = (r + 1) * rh - (mortar_h - mortar_h // 2)
        shift = (cw // 2) if (r % 2 == 1) else 0
        for c in range(n_cols + 1):
            x0 = (c * cw - shift) + mortar_w // 2
            x1 = ((c + 1) * cw - shift) - (mortar_w - mortar_w // 2)
            # Authentic rich Purdue russet-terracotta brick calibrated to 2026 GSV
            tone = float(rng.uniform(-0.055, 0.055))
            red_shift = float(rng.uniform(-0.025, 0.035))
            br = np.clip(0.36 + tone + red_shift, 0.22, 0.48)
            bg = np.clip(0.13 + tone * 0.55, 0.07, 0.21)
            bb = np.clip(0.08 + tone * 0.40, 0.04, 0.14)
            xs = np.arange(x0, x1) % S
            ys = np.arange(y0, y1)
            sub_g = grain[np.ix_(ys, xs)]
            brick_alb[np.ix_(ys, xs, [0])] = np.clip(br + 0.06 * (sub_g - 0.5), 0.0, 1.0)[..., None]
            brick_alb[np.ix_(ys, xs, [1])] = np.clip(bg + 0.04 * (sub_g - 0.5), 0.0, 1.0)[..., None]
            brick_alb[np.ix_(ys, xs, [2])] = np.clip(bb + 0.03 * (sub_g - 0.5), 0.0, 1.0)[..., None]
            brick_bmp[np.ix_(ys, xs, [0, 1, 2])] = np.clip(0.75 + 0.18 * (sub_g - 0.5), 0.0, 1.0)[..., None]

    tex["brick_albedo"] = pack_numpy_rgba("MCUT_Brick_Albedo", brick_alb, is_data=False)
    tex["brick_bump"] = pack_numpy_rgba("MCUT_Brick_Bump", brick_bmp, is_data=True)

    # 2. Indiana Cut Buff Limestone Ashlar (512x512)
    lime_alb = np.zeros((S, S, 4), dtype=np.float32)
    lime_bmp = np.zeros((S, S, 4), dtype=np.float32)
    g2 = _tile_noise(S, S, 202, octaves=((4, 0.5), (12, 0.35), (40, 0.15)))
    # Base cut limestone
    lime_alb[:, :, 0] = 0.67 + 0.04 * (g2 - 0.5)
    lime_alb[:, :, 1] = 0.63 + 0.04 * (g2 - 0.5)
    lime_alb[:, :, 2] = 0.55 + 0.04 * (g2 - 0.5)
    lime_alb[:, :, 3] = 1.0
    lime_bmp[:, :, :3] = (0.72 + 0.12 * (g2 - 0.5))[..., None]
    lime_bmp[:, :, 3] = 1.0
    # Crisp ashlar coursing (4 rows x 2 blocks)
    for r in range(4):
        jy = r * (S // 4)
        lime_alb[jy:jy + 3, :, :3] *= 0.78
        lime_bmp[jy:jy + 3, :, :3] = 0.22
        offset = (S // 4) if (r % 2 == 1) else 0
        for c in range(2):
            jx = (c * (S // 2) + offset) % S
            # Subtle per-block tone variation
            t = float(rng.uniform(-0.025, 0.025))
            bx = np.arange(jx + 3, jx + S // 2) % S
            by = np.arange(jy + 3, min(S, jy + S // 4))
            lime_alb[np.ix_(by, bx, [0, 1, 2])] = np.clip(lime_alb[np.ix_(by, bx, [0, 1, 2])] + t, 0.0, 1.0)
            lime_alb[jy:jy + S // 4, jx:min(S, jx + 3), :3] *= 0.78
            lime_bmp[jy:jy + S // 4, jx:min(S, jx + 3), :3] = 0.22
    tex["limestone_albedo"] = pack_numpy_rgba("MCUT_Limestone_Albedo", lime_alb, is_data=False)
    tex["limestone_bump"] = pack_numpy_rgba("MCUT_Limestone_Bump", lime_bmp, is_data=True)

    # 3. Architectural Precast Concrete Solar Screen (256x256)
    S2 = 256
    g3 = _tile_noise(S2, S2, 303)
    pc = np.zeros((S2, S2, 4), dtype=np.float32)
    pc[:, :, 0] = 0.56 + 0.06 * (g3 - 0.5)
    pc[:, :, 1] = 0.52 + 0.06 * (g3 - 0.5)
    pc[:, :, 2] = 0.45 + 0.05 * (g3 - 0.5)
    pc[:, :, 3] = 1.0
    tex["precast_albedo"] = pack_numpy_rgba("MCUT_Precast_Screen", pc, is_data=False)

    # 4. Vertical Ribbed Silver-Gray Penthouse Metal Siding (256x256)
    xx = np.linspace(0.0, 20.0 * 2.0 * np.pi, S2, endpoint=False)[None, :]
    rib = 0.5 + 0.5 * np.clip(np.sin(xx) * 2.4, -1.0, 1.0)
    g4 = _tile_noise(S2, S2, 404)
    rm_alb = np.zeros((S2, S2, 4), dtype=np.float32)
    rm_bmp = np.zeros((S2, S2, 4), dtype=np.float32)
    val = 0.56 + 0.11 * (rib - 0.5) + 0.03 * (g4 - 0.5)
    rm_alb[:, :, 0] = val
    rm_alb[:, :, 1] = val + 0.01
    rm_alb[:, :, 2] = val + 0.025
    rm_alb[:, :, 3] = 1.0
    rm_bmp[:, :, :3] = np.clip(0.10 + 0.85 * rib, 0.0, 1.0)[..., None]
    rm_bmp[:, :, 3] = 1.0
    tex["ribbed_metal_albedo"] = pack_numpy_rgba("MCUT_Ribbed_Metal_Albedo", rm_alb, is_data=False)
    tex["ribbed_metal_bump"] = pack_numpy_rgba("MCUT_Ribbed_Metal_Bump", rm_bmp, is_data=True)

    # 5. Mid-Century Slate-Blue Porcelain Enamel Spandrel (256x256)
    g5 = _tile_noise(S2, S2, 505)
    sp = np.zeros((S2, S2, 4), dtype=np.float32)
    sp[:, :, 0] = 0.17 + 0.03 * (g5 - 0.5)
    sp[:, :, 1] = 0.28 + 0.03 * (g5 - 0.5)
    sp[:, :, 2] = 0.41 + 0.04 * (g5 - 0.5)
    sp[:, :, 3] = 1.0
    tex["spandrel_blue"] = pack_numpy_rgba("MCUT_Spandrel_Blue", sp, is_data=False)

    # 6. Weathered Light-Gray EPDM / Ballast Roof Membrane (256x256)
    g6 = _tile_noise(S2, S2, 606, octaves=((6, 0.5), (20, 0.3), (50, 0.2)))
    rf = np.zeros((S2, S2, 4), dtype=np.float32)
    rv = 0.54 + 0.10 * (g6 - 0.5)
    rf[:, :, 0] = rv
    rf[:, :, 1] = rv
    rf[:, :, 2] = rv + 0.01
    rf[:, :, 3] = 1.0
    tex["roof_epdm"] = pack_numpy_rgba("MCUT_Roof_EPDM", rf, is_data=False)

    # 7. Warm Cream & Gold-Flecked Mid-Century Terrazzo (256x256)
    g7 = _tile_noise(S2, S2, 707)
    tz = np.zeros((S2, S2, 4), dtype=np.float32)
    tz[:, :, 0] = 0.78 + 0.04 * (g7 - 0.5)
    tz[:, :, 1] = 0.75 + 0.04 * (g7 - 0.5)
    tz[:, :, 2] = 0.69 + 0.04 * (g7 - 0.5)
    tz[:, :, 3] = 1.0
    # Aggregate flecks + brass divider strips
    for _ in range(900):
        fy = int(rng.integers(0, S2))
        fx = int(rng.integers(0, S2))
        col = rng.choice([0, 1, 2])
        c_rgb = [(0.55, 0.45, 0.25), (0.35, 0.34, 0.32), (0.88, 0.85, 0.78)][col]
        tz[fy:min(S2, fy + 2), fx:min(S2, fx + 2), :3] = c_rgb
    tz[::128, :, :3] = (0.68, 0.56, 0.30)
    tz[:, ::128, :3] = (0.68, 0.56, 0.30)
    tex["terrazzo"] = pack_numpy_rgba("MCUT_Terrazzo_Floor", tz, is_data=False)

    # 8. Speckled Institutional VCT Tile (256x256, 4x4 tile grid)
    g8 = _tile_noise(S2, S2, 808)
    vct = np.zeros((S2, S2, 4), dtype=np.float32)
    vct[:, :, 0] = 0.66 + 0.06 * (g8 - 0.5)
    vct[:, :, 1] = 0.65 + 0.06 * (g8 - 0.5)
    vct[:, :, 2] = 0.63 + 0.06 * (g8 - 0.5)
    vct[:, :, 3] = 1.0
    vct[::64, :, :3] *= 0.85
    vct[:, ::64, :3] *= 0.85
    tex["vct_tile"] = pack_numpy_rgba("MCUT_VCT_Tile", vct, is_data=False)

    # 9. Straight-Grain Honey-Oak Wood (built-in dorm closets/dressers/beds/desks, 256x256)
    yy = np.linspace(0.0, 2.0 * np.pi, S2, endpoint=False)[:, None]
    xx = np.linspace(0.0, 2.0 * np.pi, S2, endpoint=False)[None, :]
    g9 = _tile_noise(S2, S2, 909, octaves=((4, 0.5), (16, 0.35), (48, 0.15)))
    # Crisp straight fine wood fibers (no wavy zebra sine stripes!)
    fibers = 0.5 + 0.30 * np.sin(36.0 * xx + 0.18 * np.sin(yy) + 0.45 * g9) + 0.20 * np.sin(72.0 * xx + 0.6 * g9)
    oak = np.zeros((S2, S2, 4), dtype=np.float32)
    oak[:, :, 0] = 0.56 + 0.09 * (fibers - 0.5)
    oak[:, :, 1] = 0.39 + 0.07 * (fibers - 0.5)
    oak[:, :, 2] = 0.21 + 0.05 * (fibers - 0.5)
    oak[:, :, 3] = 1.0
    tex["honey_oak"] = pack_numpy_rgba("MCUT_Honey_Oak", oak, is_data=False)

    # 10. Straight-Grain Mid-Century Walnut Wood (256x256)
    wal = np.zeros((S2, S2, 4), dtype=np.float32)
    wal[:, :, 0] = 0.25 + 0.07 * (fibers - 0.5)
    wal[:, :, 1] = 0.16 + 0.05 * (fibers - 0.5)
    wal[:, :, 2] = 0.10 + 0.03 * (fibers - 0.5)
    wal[:, :, 3] = 1.0
    tex["walnut"] = pack_numpy_rgba("MCUT_Walnut_Wood", wal, is_data=False)

    # 11. Commercial Charcoal-Taupe Carpet Tile (256x256)
    g11 = _tile_noise(S2, S2, 1111, octaves=((16, 0.4), (48, 0.4), (96, 0.2)))
    carp = np.zeros((S2, S2, 4), dtype=np.float32)
    carp[:, :, 0] = 0.26 + 0.07 * (g11 - 0.5)
    carp[:, :, 1] = 0.26 + 0.07 * (g11 - 0.5)
    carp[:, :, 2] = 0.28 + 0.07 * (g11 - 0.5)
    carp[:, :, 3] = 1.0
    carp[::128, :, :3] *= 0.90
    carp[:, ::128, :3] *= 0.90
    tex["carpet_tile"] = pack_numpy_rgba("MCUT_Carpet_Tile", carp, is_data=False)

    # 12. Renovated Community Restroom Ceramic Tile (256x256)
    g12 = _tile_noise(S2, S2, 1212)
    ct = np.zeros((S2, S2, 4), dtype=np.float32)
    ct[:, :, 0] = 0.80 + 0.03 * (g12 - 0.5)
    ct[:, :, 1] = 0.81 + 0.03 * (g12 - 0.5)
    ct[:, :, 2] = 0.80 + 0.03 * (g12 - 0.5)
    ct[:, :, 3] = 1.0
    ct[::32, :, :3] = 0.58
    ct[:, ::64, :3] = 0.58
    tex["ceramic_tile"] = pack_numpy_rgba("MCUT_Ceramic_Tile", ct, is_data=False)

    # 13. Concrete Paver / Entry Walk (256x256)
    g13 = _tile_noise(S2, S2, 1313)
    pv = np.zeros((S2, S2, 4), dtype=np.float32)
    pv[:, :, 0] = 0.68 + 0.06 * (g13 - 0.5)
    pv[:, :, 1] = 0.67 + 0.06 * (g13 - 0.5)
    pv[:, :, 2] = 0.64 + 0.06 * (g13 - 0.5)
    pv[:, :, 3] = 1.0
    pv[::128, :, :3] *= 0.80
    pv[:, ::128, :3] *= 0.80
    tex["concrete_paver"] = pack_numpy_rgba("MCUT_Concrete_Paver", pv, is_data=False)

    # 14. Painted Eggshell Interior Gypsum / CMU Wall (256x256)
    g14 = _tile_noise(S2, S2, 1414)
    gyp = np.zeros((S2, S2, 4), dtype=np.float32)
    gyp[:, :, 0] = 0.86 + 0.03 * (g14 - 0.5)
    gyp[:, :, 1] = 0.84 + 0.03 * (g14 - 0.5)
    gyp[:, :, 2] = 0.79 + 0.03 * (g14 - 0.5)
    gyp[:, :, 3] = 1.0
    tex["gypsum_wall"] = pack_numpy_rgba("MCUT_Gypsum_Wall", gyp, is_data=False)

    # 15. Acoustic Ceiling Tile Grid (256x256)
    g15 = _tile_noise(S2, S2, 1515)
    act = np.zeros((S2, S2, 4), dtype=np.float32)
    act[:, :, 0] = 0.87 + 0.04 * (g15 - 0.5)
    act[:, :, 1] = 0.87 + 0.04 * (g15 - 0.5)
    act[:, :, 2] = 0.85 + 0.04 * (g15 - 0.5)
    act[:, :, 3] = 1.0
    act[::64, :, :3] = 0.72
    act[:, ::128, :3] = 0.72
    tex["acoustic_ceiling"] = pack_numpy_rgba("MCUT_Acoustic_Ceiling", act, is_data=False)

    # 16. Woven Purdue Old Gold & Warm Taupe Mid-Century Area Rug (seamless weave, no tiling black cross!)
    g16 = _tile_noise(S2, S2, 1616, octaves=((12, 0.4), (40, 0.4), (80, 0.2)))
    weave = 0.5 + 0.25 * np.sin(32.0 * xx) * np.sin(32.0 * yy)
    rug = np.zeros((S2, S2, 4), dtype=np.float32)
    rug[:, :, 0] = 0.48 + 0.07 * (g16 - 0.5) + 0.03 * (weave - 0.5)
    rug[:, :, 1] = 0.38 + 0.06 * (g16 - 0.5) + 0.02 * (weave - 0.5)
    rug[:, :, 2] = 0.21 + 0.04 * (g16 - 0.5)
    rug[:, :, 3] = 1.0
    tex["purdue_rug"] = pack_numpy_rgba("MCUT_Purdue_Gold_Rug", rug, is_data=False)

    return tex


# =============================================================================
# 3. PBR MATERIAL LIBRARY (ZERO FLAT SHADERS!)
# =============================================================================
def _tex_mat(name: str, img_alb, img_bmp=None, scale: float = 1.0,
             roughness: float = 0.75, metallic: float = 0.0, spec: float = 0.35,
             bump_str: float = 0.15, coat: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img_alb
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])

    if img_bmp is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img_bmp
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.018
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    elif bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.010
        nt.links.new(ti.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_mat(name: str, rgb, roughness=0.55, metallic=0.0, spec=0.45,
             noise_scale=18.0, var=0.08, bump_str=0.04, coat=0.0,
             emission=None, emission_str=0.0, alpha=1.0, ior=1.45) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Alpha" in bsdf.inputs and alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None and emission_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str

    if noise_scale > 0.0 and (var > 0.0 or bump_str > 0.0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        if var > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            c_lo = tuple(max(0.0, c * (1.0 - var)) for c in rgb)
            c_hi = tuple(min(1.0, c * (1.0 + var)) for c in rgb)
            mix.inputs[6].default_value = (*c_lo, 1.0)
            mix.inputs[7].default_value = (*c_hi, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        if bump_str > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.008
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _glass_mat(name: str, tint=(0.68, 0.78, 0.84), roughness=0.05, alpha=0.28) -> bpy.types.Material:
    """Physically clear architectural glass that shows interior rooms cleanly in Cycles."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = 1.50
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials(tex: dict) -> dict:
    M = {}
    # Exterior masonry & cladding
    M["brick"] = _tex_mat("MCUT_Purdue_Red_Brick", tex["brick_albedo"], tex["brick_bump"], scale=0.95, roughness=0.90, spec=0.12, bump_str=0.26)
    M["limestone"] = _tex_mat("MCUT_Indiana_Limestone", tex["limestone_albedo"], tex["limestone_bump"], scale=0.45, roughness=0.82, spec=0.16, bump_str=0.18)
    M["precast"] = _tex_mat("MCUT_Precast_Solar_Screen", tex["precast_albedo"], None, scale=0.80, roughness=0.86, spec=0.14, bump_str=0.14)
    M["ribbed_metal"] = _tex_mat("MCUT_Penthouse_Ribbed_Metal", tex["ribbed_metal_albedo"], tex["ribbed_metal_bump"], scale=0.65, roughness=0.38, metallic=0.62, spec=0.48, bump_str=0.36)
    M["spandrel"] = _tex_mat("MCUT_Spandrel_SlateBlue", tex["spandrel_blue"], None, scale=0.8, roughness=0.30, metallic=0.20, spec=0.55, coat=0.25, bump_str=0.03)
    M["roof"] = _tex_mat("MCUT_Roof_EPDM", tex["roof_epdm"], None, scale=0.25, roughness=0.88, spec=0.15, bump_str=0.10)
    M["paver"] = _tex_mat("MCUT_Concrete_Paver", tex["concrete_paver"], None, scale=0.50, roughness=0.84, spec=0.16, bump_str=0.10)

    # Metals & architectural trim
    M["alum"] = _pbr_mat("MCUT_Anodized_Aluminum", (0.68, 0.70, 0.72), roughness=0.30, metallic=0.82, noise_scale=24.0, var=0.05, bump_str=0.02)
    M["sign_metal"] = _pbr_mat("MCUT_Sign_Brushed_Metal", (0.36, 0.37, 0.39), roughness=0.28, metallic=0.88, noise_scale=30.0, var=0.04, bump_str=0.02)
    M["alum_white"] = _pbr_mat("MCUT_White_Door_Frame", (0.86, 0.86, 0.85), roughness=0.32, metallic=0.25, noise_scale=20.0, var=0.03, bump_str=0.02)
    M["bronze"] = _pbr_mat("MCUT_Dark_Bronze_Storefront", (0.11, 0.11, 0.12), roughness=0.35, metallic=0.72, noise_scale=24.0, var=0.06, bump_str=0.02)
    M["steel_frame"] = _pbr_mat("MCUT_Rooftop_Steel_Frame", (0.18, 0.22, 0.27), roughness=0.44, metallic=0.78, noise_scale=18.0, var=0.07, bump_str=0.03)
    M["hvac_metal"] = _pbr_mat("MCUT_HVAC_Galv_Metal", (0.58, 0.60, 0.62), roughness=0.42, metallic=0.68, noise_scale=16.0, var=0.08, bump_str=0.04)
    M["stainless"] = _pbr_mat("MCUT_Brushed_Stainless", (0.76, 0.77, 0.79), roughness=0.24, metallic=0.92, noise_scale=40.0, var=0.04, bump_str=0.02)
    M["purdue_gold"] = _pbr_mat("MCUT_Purdue_Old_Gold", (0.72, 0.56, 0.24), roughness=0.32, metallic=0.78, noise_scale=28.0, var=0.05, bump_str=0.02)
    M["louver_tan"] = _pbr_mat("MCUT_East_Louver_Panel", (0.68, 0.65, 0.59), roughness=0.58, metallic=0.25, noise_scale=22.0, var=0.06, bump_str=0.05)

    # Glass
    M["glass_ext"] = _glass_mat("MCUT_Exterior_Glass", tint=(0.64, 0.75, 0.82), roughness=0.05, alpha=0.30)
    M["glass_clear"] = _glass_mat("MCUT_Clear_Storefront_Glass", tint=(0.82, 0.89, 0.92), roughness=0.03, alpha=0.20)
    M["mirror"] = _pbr_mat("MCUT_Vanity_Mirror", (0.86, 0.89, 0.90), roughness=0.03, metallic=0.98, noise_scale=30.0, var=0.01, bump_str=0.0)

    # Interior architectural finishes
    M["gypsum"] = _tex_mat("MCUT_Interior_Gypsum", tex["gypsum_wall"], None, scale=0.60, roughness=0.82, spec=0.15, bump_str=0.04)
    M["gypsum_accent"] = _pbr_mat("MCUT_Interior_Accent_WarmGray", (0.48, 0.47, 0.44), roughness=0.78, noise_scale=18.0, var=0.05, bump_str=0.04)
    M["gold_stripe"] = _pbr_mat("MCUT_Corridor_Gold_Stripe", (0.64, 0.50, 0.22), roughness=0.52, noise_scale=20.0, var=0.04, bump_str=0.02)
    M["cove_base"] = _pbr_mat("MCUT_Rubber_Cove_Base", (0.14, 0.14, 0.15), roughness=0.55, noise_scale=25.0, var=0.05, bump_str=0.02)
    M["terrazzo"] = _tex_mat("MCUT_Lobby_Terrazzo", tex["terrazzo"], None, scale=0.55, roughness=0.24, spec=0.55, coat=0.30, bump_str=0.03)
    M["vct"] = _tex_mat("MCUT_Corridor_VCT", tex["vct_tile"], None, scale=0.60, roughness=0.34, spec=0.45, coat=0.15, bump_str=0.03)
    M["carpet"] = _tex_mat("MCUT_Lounge_Carpet", tex["carpet_tile"], None, scale=0.65, roughness=0.92, spec=0.10, bump_str=0.08)
    M["rug"] = _tex_mat("MCUT_Purdue_Area_Rug", tex["purdue_rug"], None, scale=0.35, roughness=0.90, spec=0.10, bump_str=0.06)
    M["ceiling"] = _tex_mat("MCUT_Acoustic_Ceiling", tex["acoustic_ceiling"], None, scale=0.55, roughness=0.88, spec=0.12, bump_str=0.05)
    M["tile"] = _tex_mat("MCUT_Restroom_Ceramic_Tile", tex["ceramic_tile"], None, scale=0.70, roughness=0.28, spec=0.52, coat=0.20, bump_str=0.06)
    M["quartz"] = _pbr_mat("MCUT_Quartz_Counter", (0.86, 0.85, 0.82), roughness=0.18, spec=0.60, coat=0.25, noise_scale=35.0, var=0.04, bump_str=0.01)
    M["porcelain"] = _pbr_mat("MCUT_Sanitary_Porcelain", (0.93, 0.93, 0.92), roughness=0.12, spec=0.65, coat=0.40, noise_scale=28.0, var=0.02, bump_str=0.0)
    M["stall_part"] = _pbr_mat("MCUT_Restroom_Partition", (0.42, 0.44, 0.47), roughness=0.42, noise_scale=22.0, var=0.05, bump_str=0.03)

    # Woods & Furniture
    M["oak"] = _tex_mat("MCUT_Honey_Oak_Wood", tex["honey_oak"], None, scale=0.80, roughness=0.42, spec=0.42, coat=0.12, bump_str=0.06)
    M["walnut"] = _tex_mat("MCUT_Walnut_Wood", tex["walnut"], None, scale=0.80, roughness=0.38, spec=0.45, coat=0.18, bump_str=0.06)
    M["sofa_charcoal"] = _pbr_mat("MCUT_Sofa_Charcoal", (0.18, 0.19, 0.21), roughness=0.88, noise_scale=42.0, var=0.08, bump_str=0.06)
    M["sofa_gold"] = _pbr_mat("MCUT_Chair_OchreGold", (0.58, 0.43, 0.16), roughness=0.86, noise_scale=42.0, var=0.08, bump_str=0.06)
    M["bed_navy"] = _pbr_mat("MCUT_Bedding_Navy", (0.14, 0.22, 0.36), roughness=0.88, noise_scale=36.0, var=0.07, bump_str=0.05)
    M["bed_gold"] = _pbr_mat("MCUT_Bedding_GoldSlate", (0.54, 0.42, 0.20), roughness=0.88, noise_scale=36.0, var=0.07, bump_str=0.05)
    M["linen"] = _pbr_mat("MCUT_Pillow_Linen", (0.90, 0.89, 0.86), roughness=0.86, noise_scale=36.0, var=0.04, bump_str=0.04)
    M["felt_green"] = _pbr_mat("MCUT_Pool_Felt_Green", (0.07, 0.34, 0.16), roughness=0.92, noise_scale=48.0, var=0.06, bump_str=0.05)
    M["pingpong_blue"] = _pbr_mat("MCUT_PingPong_Blue", (0.08, 0.24, 0.46), roughness=0.48, noise_scale=24.0, var=0.04, bump_str=0.02)
    M["piano_black"] = _pbr_mat("MCUT_Piano_Ebony", (0.04, 0.04, 0.045), roughness=0.08, spec=0.70, coat=0.75, noise_scale=30.0, var=0.02, bump_str=0.0)
    M["screen_dark"] = _pbr_mat("MCUT_Monitor_Screen", (0.06, 0.09, 0.14), roughness=0.14, spec=0.65, emission=(0.14, 0.22, 0.34), emission_str=0.6, noise_scale=20.0, var=0.05, bump_str=0.0)
    M["appliance_white"] = _pbr_mat("MCUT_Laundry_Enamel", (0.86, 0.87, 0.88), roughness=0.22, metallic=0.15, coat=0.35, noise_scale=22.0, var=0.03, bump_str=0.01)
    M["black_plastic"] = _pbr_mat("MCUT_Black_Matte_Trim", (0.08, 0.08, 0.09), roughness=0.45, noise_scale=28.0, var=0.05, bump_str=0.02)
    M["whiteboard"] = _pbr_mat("MCUT_Whiteboard", (0.94, 0.95, 0.96), roughness=0.12, spec=0.65, coat=0.35, noise_scale=24.0, var=0.02, bump_str=0.0)
    M["cork"] = _pbr_mat("MCUT_Bulletin_Cork", (0.52, 0.38, 0.24), roughness=0.92, noise_scale=55.0, var=0.12, bump_str=0.08)

    # Emissive lighting & foliage
    M["led_warm"] = _pbr_mat("MCUT_LED_Fixture_Warm", (1.0, 0.95, 0.86), roughness=0.25, emission=(1.0, 0.94, 0.82), emission_str=5.5, noise_scale=12.0, var=0.02, bump_str=0.0)
    M["exit_red"] = _pbr_mat("MCUT_Exit_Sign_Red", (0.88, 0.08, 0.06), roughness=0.30, emission=(0.95, 0.10, 0.06), emission_str=3.5, noise_scale=12.0, var=0.02, bump_str=0.0)
    M["foliage"] = _pbr_mat("MCUT_Courtyard_Foliage", (0.14, 0.28, 0.11), roughness=0.82, noise_scale=14.0, var=0.18, bump_str=0.12)
    M["bark"] = _pbr_mat("MCUT_Tree_Bark", (0.22, 0.16, 0.11), roughness=0.92, noise_scale=18.0, var=0.14, bump_str=0.15)
    M["mulch"] = _pbr_mat("MCUT_Planter_Mulch", (0.16, 0.11, 0.07), roughness=0.95, noise_scale=26.0, var=0.16, bump_str=0.14)
    return M


# =============================================================================
# 4. FAST, ZERO-INVERTED-NORMAL BMESH GEOMETRY ENGINE
# =============================================================================
class MeshBuilder:
    """Builds clean, watertight, UV-mapped, multi-material bmesh geometry in (u, v, z) space."""
    def __init__(self, name: str, mats_dict: dict):
        self.name = name
        self.mats_dict = mats_dict
        self.mat_list = []
        self.mat_idx = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def m(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict = None, uv_scale: float = 1.0):
        """Create an axis-aligned box in (u, v, z) with guaranteed outward normals & box UVs.
        face_mats optional keys: 'u0', 'u1', 'v0', 'v1', 'z0', 'z1'."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        # Outward CCW vertex ordering for all 6 faces
        faces_spec = [
            ("z0", (vs[0], vs[3], vs[2], vs[1]), ((u0, v0), (u0, v1), (u1, v1), (u1, v0))),
            ("z1", (vs[4], vs[5], vs[6], vs[7]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1))),
            ("v0", (vs[0], vs[1], vs[5], vs[4]), ((u0, z0), (u1, z0), (u1, z1), (u0, z1))),
            ("v1", (vs[2], vs[3], vs[7], vs[6]), ((u1, z0), (u0, z0), (u0, z1), (u1, z1))),
            ("u0", (vs[3], vs[0], vs[4], vs[7]), ((v1, z0), (v0, z0), (v0, z1), (v1, z1))),
            ("u1", (vs[1], vs[2], vs[6], vs[5]), ((v0, z0), (v1, z0), (v1, z1), (v0, z1))),
        ]
        default_mi = self.m(mat_key)
        for ftag, fv, fuv in faces_spec:
            mi = self.m(face_mats[ftag]) if (face_mats and ftag in face_mats) else default_mi
            f = self.bm.faces.new(fv)
            f.material_index = mi
            for loop, (su, sv) in zip(f.loops, fuv):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def cyl(self, uc: float, vc: float, z0: float, z1: float, r: float, mat_key: str, segs: int = 12):
        """Vertical cylinder in (u, v, z) with outward normals."""
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        mi = self.m(mat_key)
        bot = [self.bm.verts.new(W(uc + r * math.cos(2 * math.pi * i / segs),
                                   vc + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new(W(uc + r * math.cos(2 * math.pi * i / segs),
                                   vc + r * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = mi
            u_a, u_b = i / segs, (i + 1) / segs
            for loop, uv in zip(f.loops, ((u_a, z0), (u_b, z0), (u_b, z1), (u_a, z1))):
                loop[self.uv_layer].uv = uv
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

    def cyl_v(self, uc: float, v0: float, v1: float, zc: float, r: float, mat_key: str, segs: int = 16):
        """Horizontal cylinder along V axis (for front-load washer/dryer drums & nozzles)."""
        if v1 <= v0 + 1e-5 or r <= 1e-5:
            return
        mi = self.m(mat_key)
        c0 = [self.bm.verts.new(W(uc + r * math.cos(2 * math.pi * i / segs), v0,
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        c1 = [self.bm.verts.new(W(uc + r * math.cos(2 * math.pi * i / segs), v1,
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((c0[i], c1[i], c1[j], c0[j]))
            f.material_index = mi
        f0 = self.bm.faces.new(c0); f0.material_index = mi
        f1 = self.bm.faces.new(list(reversed(c1))); f1.material_index = mi

    def sloped_rail_u(self, u0: float, z0: float, u1: float, z1: float, vc: float, r: float, mat_key: str):
        """Sloped rectangular/tubular handrail bar running diagonally from (u0, vc, z0) to (u1, vc, z1)."""
        mi = self.m(mat_key)
        pts = [
            W(u0, vc - r, z0 - r), W(u1, vc - r, z1 - r), W(u1, vc + r, z1 - r), W(u0, vc + r, z0 - r),
            W(u0, vc - r, z0 + r), W(u1, vc - r, z1 + r), W(u1, vc + r, z1 + r), W(u0, vc + r, z0 + r),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for fv in [(vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])]:
            f = self.bm.faces.new(fv)
            f.material_index = mi

    def wall_u_openings(self, u0: float, u1: float, v_out: float, v_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        """Build a wall running along U between [u0, u1], spanning V between min/max(v_out, v_in),
        with rectangular openings [(oa, ob, oz0, oz1), ...]. Exterior face gets mat_out, interior face gets mat_in."""
        va, vb = (v_out, v_in) if v_out < v_in else (v_in, v_out)
        if v_out < v_in:
            fm = {"v0": mat_out, "v1": mat_in, "u0": mat_out, "u1": mat_out, "z0": mat_out, "z1": mat_out}
        else:
            fm = {"v1": mat_out, "v0": mat_in, "u0": mat_out, "u1": mat_out, "z0": mat_out, "z1": mat_out}

        ops = sorted([op for op in openings if op[1] > u0 and op[0] < u1], key=lambda x: x[0])
        cur = u0
        for oa, ob, oz0, oz1 in ops:
            oa_c = max(u0, oa)
            ob_c = min(u1, ob)
            if oa_c > cur + 1e-4:
                self.box(cur, oa_c, va, vb, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(oa_c, ob_c, va, vb, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(oa_c, ob_c, va, vb, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, ob_c)
        if u1 > cur + 1e-4:
            self.box(cur, u1, va, vb, z0, z1, mat_out, fm)

    def wall_v_openings(self, v0: float, v1: float, u_out: float, u_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        """Build a wall running along V between [v0, v1], spanning U between min/max(u_out, u_in),
        with rectangular openings [(oa, ob, oz0, oz1), ...]."""
        ua, ub = (u_out, u_in) if u_out < u_in else (u_in, u_out)
        if u_out < u_in:
            fm = {"u0": mat_out, "u1": mat_in, "v0": mat_out, "v1": mat_out, "z0": mat_out, "z1": mat_out}
        else:
            fm = {"u1": mat_out, "u0": mat_in, "v0": mat_out, "v1": mat_out, "z0": mat_out, "z1": mat_out}

        ops = sorted([op for op in openings if op[1] > v0 and op[0] < v1], key=lambda x: x[0])
        cur = v0
        for oa, ob, oz0, oz1 in ops:
            oa_c = max(v0, oa)
            ob_c = min(v1, ob)
            if oa_c > cur + 1e-4:
                self.box(ua, ub, cur, oa_c, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(ua, ub, oa_c, ob_c, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(ua, ub, oa_c, ob_c, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, ob_c)
        if v1 > cur + 1e-4:
            self.box(ua, ub, cur, v1, z0, z1, mat_out, fm)

    def finalize(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# =============================================================================
# 5. EXTERIOR TWIN 8-STORY TOWERS (SHELL, FENESTRATION & 3-PART PENTHOUSES)
# =============================================================================
def _build_ribbon_u(fen: MeshBuilder, uc: float, v_out: float, v_in: float,
                    floors_list: list, include_ground: bool):
    """Build one continuous vertical window-and-blue-spandrel ribbon along a U-running tower wall."""
    sgn = 1.0 if v_out > v_in else -1.0
    v_frame_out = v_out - sgn * 0.08
    v_frame_in = v_out - sgn * 0.20
    v_glass_out = v_out - sgn * 0.15
    v_glass_in = v_out - sgn * 0.17
    v_sp_out = v_out - sgn * 0.09
    v_sp_in = v_out - sgn * 0.18
    v_back_in = v_in

    va_f, vb_f = sorted((v_frame_out, v_frame_in))
    va_g, vb_g = sorted((v_glass_out, v_glass_in))
    va_s, vb_s = sorted((v_sp_out, v_sp_in))
    va_bk, vb_bk = sorted((v_sp_in, v_back_in))

    u_l = uc - RIBBON_W * 0.5
    u_r = uc + RIBBON_W * 0.5
    mw = 0.055  # anodized aluminum mullion width

    z_bot_all = 0.35 if include_ground else z_fl(1) - 0.10
    z_top_all = Z_TOWER_ROOF - 0.02

    # Continuous vertical outer ribbon jamb mullions
    fen.box(u_l, u_l + mw, va_f, vb_f, z_bot_all, z_top_all, "alum")
    fen.box(u_r - mw, u_r, va_f, vb_f, z_bot_all, z_top_all, "alum")

    for f in floors_list:
        fl = z_fl(f)
        if f == 0:
            # Ground-floor limestone-zone 2-lite window
            zw0, zw1 = 0.38, 2.38
            fen.box(u_l + mw, u_r - mw, va_f, vb_f, zw0, zw0 + 0.05, "alum")
            fen.box(u_l + mw, u_r - mw, va_f, vb_f, zw1 - 0.05, zw1, "alum")
            zm = 0.5 * (zw0 + zw1)
            fen.box(u_l + mw, u_r - mw, va_f, vb_f, zm - 0.025, zm + 0.025, "alum")
            fen.box(u_l + mw, u_r - mw, va_g, vb_g, zw0 + 0.05, zw1 - 0.05, "glass_ext")
            # Interior windowsill flush to drywall
            va_sl, vb_sl = sorted((v_frame_in, v_in))
            fen.box(u_l, u_r, va_sl, vb_sl, zw0 - 0.04, zw0 + 0.01, "limestone")
            # Spandrel above ground window up to Floor 2 sill
            sp0, sp1 = zw1, z_fl(1) + 0.84
            fen.box(u_l + mw, u_r - mw, va_s, vb_s, sp0, sp1, "spandrel")
            fen.box(u_l + mw, u_r - mw, va_bk, vb_bk, sp0, sp1, "gypsum")
        else:
            # Floors 2..8: signature 3-lite horizontal awning/hopper window + slate-blue spandrel
            zw0 = fl + 0.84
            zw1 = fl + 2.38
            # Spandrel below Floor 2 if ground wasn't included
            if f == 1 and not include_ground:
                fen.box(u_l + mw, u_r - mw, va_s, vb_s, z_bot_all, zw0, "spandrel")
                fen.box(u_l + mw, u_r - mw, va_bk, vb_bk, z_bot_all, zw0, "gypsum")
            # Window frame top/bottom + 2 horizontal muntins (3 equal horizontal lites!)
            fen.box(u_l + mw, u_r - mw, va_f, vb_f, zw0, zw0 + 0.045, "alum")
            fen.box(u_l + mw, u_r - mw, va_f, vb_f, zw1 - 0.045, zw1, "alum")
            h_lite = (zw1 - zw0 - 0.09) / 3.0
            for k in (1, 2):
                zm = zw0 + 0.045 + k * h_lite
                fen.box(u_l + mw, u_r - mw, va_f, vb_f, zm - 0.022, zm + 0.022, "alum")
            # Clear exterior glass (single clean pane behind muntins)
            fen.box(u_l + mw, u_r - mw, va_g, vb_g, zw0 + 0.045, zw1 - 0.045, "glass_ext")
            # Interior stone sill cleanly sealing opening
            va_sl, vb_sl = sorted((v_frame_in, v_in))
            fen.box(u_l, u_r, va_sl, vb_sl, zw0 - 0.04, zw0 + 0.01, "limestone")
            # Slate-blue porcelain spandrel above this window up to next floor sill (or roof!)
            sp0 = zw1
            sp1 = (z_fl(f + 1) + 0.84) if f < N_FLOORS - 1 else z_top_all
            fen.box(u_l + mw, u_r - mw, va_s, vb_s, sp0, sp1, "spandrel")
            fen.box(u_l + mw, u_r - mw, va_bk, vb_bk, sp0, sp1, "gypsum")


def _build_ribbon_v(fen: MeshBuilder, vc: float, u_out: float, u_in: float):
    """Build the single centered vertical window-and-blue-spandrel ribbon on a tower E/W end wall."""
    sgn = 1.0 if u_out > u_in else -1.0
    ua_f, ub_f = sorted((u_out - sgn * 0.08, u_out - sgn * 0.20))
    ua_g, ub_g = sorted((u_out - sgn * 0.15, u_out - sgn * 0.17))
    ua_s, ub_s = sorted((u_out - sgn * 0.09, u_out - sgn * 0.18))
    ua_bk, ub_bk = sorted((u_out - sgn * 0.18, u_in))
    ua_sl, ub_sl = sorted((u_out - sgn * 0.20, u_in))

    v_l = vc - RIBBON_W * 0.5
    v_r = vc + RIBBON_W * 0.5
    mw = 0.055
    z_bot_all = 0.35
    z_top_all = Z_TOWER_ROOF - 0.02

    fen.box(ua_f, ub_f, v_l, v_l + mw, z_bot_all, z_top_all, "alum")
    fen.box(ua_f, ub_f, v_r - mw, v_r, z_bot_all, z_top_all, "alum")

    for f in range(N_FLOORS):
        fl = z_fl(f)
        zw0 = 0.38 if f == 0 else fl + 0.84
        zw1 = 2.38 if f == 0 else fl + 2.38
        fen.box(ua_f, ub_f, v_l + mw, v_r - mw, zw0, zw0 + 0.045, "alum")
        fen.box(ua_f, ub_f, v_l + mw, v_r - mw, zw1 - 0.045, zw1, "alum")
        n_divs = 2 if f == 0 else 3
        h_lite = (zw1 - zw0 - 0.09) / n_divs
        for k in range(1, n_divs):
            zm = zw0 + 0.045 + k * h_lite
            fen.box(ua_f, ub_f, v_l + mw, v_r - mw, zm - 0.022, zm + 0.022, "alum")
        fen.box(ua_g, ub_g, v_l + mw, v_r - mw, zw0 + 0.045, zw1 - 0.045, "glass_ext")
        fen.box(ua_sl, ub_sl, v_l, v_r, zw0 - 0.04, zw0 + 0.01, "limestone")
        sp0 = zw1
        sp1 = (z_fl(f + 1) + 0.84) if f < N_FLOORS - 1 else z_top_all
        fen.box(ua_s, ub_s, v_l + mw, v_r - mw, sp0, sp1, "spandrel")
        fen.box(ua_bk, ub_bk, v_l + mw, v_r - mw, sp0, sp1, "gypsum")


def build_exterior_towers(mats: dict, coll, root):
    shell = MeshBuilder("MCUT_Exterior_Towers_Shell", mats)
    fen = MeshBuilder("MCUT_Exterior_Towers_Fenestration", mats)
    pent = MeshBuilder("MCUT_Exterior_Towers_Penthouses", mats)

    for tname, v0, v1, is_north in [("N", V_NT0, V_NT1, True), ("S", V_ST0, V_ST1, False)]:
        v_mid = 0.5 * (v0 + v1)
        v_outer = v1 if is_north else v0
        v_outer_in = (v1 - T_EXT) if is_north else (v0 + T_EXT)
        v_inner = v0 if is_north else v1
        v_inner_in = (v0 + T_EXT) if is_north else (v1 - T_EXT)

        # ---- 1. OUTER LONG WALL (16 continuous vertical ribbons, Floors 1-8) ----
        ops_outer_base = [(ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5, 0.35, Z_LIME_TOP) for ub in U_BAYS]
        ops_outer_brick = [(ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5, Z_LIME_TOP, Z_TOWER_ROOF - 0.02) for ub in U_BAYS]
        shell.wall_u_openings(U_T0, U_T1, v_outer, v_outer_in, 0.00, Z_LIME_TOP, ops_outer_base, "limestone", "gypsum")
        shell.wall_u_openings(U_T0, U_T1, v_outer, v_outer_in, Z_LIME_TOP, Z_TOWER_ROOF, ops_outer_brick, "brick", "gypsum")
        # Crisp limestone water-table drip band at top of 1F limestone
        sgn_o = 1.0 if is_north else -1.0
        va_d, vb_d = sorted((v_outer, v_outer + sgn_o * 0.04))
        shell.box(U_T0 - 0.03, U_T1 + 0.03, va_d, vb_d, Z_LIME_TOP - 0.08, Z_LIME_TOP + 0.03, "limestone")
        for ub in U_BAYS:
            _build_ribbon_u(fen, ub, v_outer, v_outer_in, list(range(N_FLOORS)), include_ground=True)

        # ---- 2. INNER COURTYARD-FACING WALL (12 ribbons: 2 + [stair] + 4 + [core] + 4 + [stair] + 2) ----
        full_bays = [0, 1, 14, 15]
        upper_bays = [3, 4, 5, 6, 9, 10, 11, 12]
        ops_inner_base = []
        for idx in full_bays:
            ub = U_BAYS[idx]
            ops_inner_base.append((ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5, 0.35, Z_LIME_TOP))
        # Bay 2 ground-floor exterior stair exit door (verified in sv_19, sv_25!)
        u_st_door = U_BAYS[2]
        ops_inner_base.append((u_st_door - 0.60, u_st_door + 0.60, 0.15, 2.35))
        # NW/SW Entrance Pavilion open connection (u = -18.70..-10.15)
        ops_inner_base.append((U_ENT_W + 0.35, U_ENT_E - 0.35, 0.15, 2.55))
        # NE/SE Corridor Bridge open connection (u = +9.15..+13.00)
        ops_inner_base.append((U_BRG_W + 0.35, U_BRG_E - 0.35, 0.15, 2.55))
        # Courtyard-facing ground windows (bays 6, 9, 10, 11)
        for idx in [6, 9, 10, 11]:
            ub = U_BAYS[idx]
            ops_inner_base.append((ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5, 0.40, 2.38))

        ops_inner_brick = []
        for idx in full_bays + upper_bays:
            ub = U_BAYS[idx]
            ops_inner_brick.append((ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5, Z_LIME_TOP, Z_TOWER_ROOF - 0.02))

        shell.wall_u_openings(U_T0, U_T1, v_inner, v_inner_in, 0.00, Z_LIME_TOP, ops_inner_base, "limestone", "gypsum")
        shell.wall_u_openings(U_T0, U_T1, v_inner, v_inner_in, Z_LIME_TOP, Z_TOWER_ROOF, ops_inner_brick, "brick", "gypsum")
        sgn_i = -1.0 if is_north else 1.0
        va_di, vb_di = sorted((v_inner, v_inner + sgn_i * 0.04))
        shell.box(U_T0 - 0.03, U_T1 + 0.03, va_di, vb_di, Z_LIME_TOP - 0.08, Z_LIME_TOP + 0.03, "limestone")

        # Build ribbons on inner face
        for idx in full_bays:
            _build_ribbon_u(fen, U_BAYS[idx], v_inner, v_inner_in, list(range(N_FLOORS)), include_ground=True)
        for idx in upper_bays:
            _build_ribbon_u(fen, U_BAYS[idx], v_inner, v_inner_in, list(range(1, N_FLOORS)), include_ground=False)
        # Courtyard ground windows at bays 6, 9, 10, 11
        va_f, vb_f = sorted((v_inner - sgn_i * 0.08, v_inner - sgn_i * 0.20))
        va_g, vb_g = sorted((v_inner - sgn_i * 0.15, v_inner - sgn_i * 0.17))
        for idx in [6, 9, 10, 11]:
            ub = U_BAYS[idx]
            u_l, u_r = ub - RIBBON_W * 0.5, ub + RIBBON_W * 0.5
            fen.box(u_l, u_l + 0.055, va_f, vb_f, 0.40, 2.38, "alum")
            fen.box(u_r - 0.055, u_r, va_f, vb_f, 0.40, 2.38, "alum")
            fen.box(u_l + 0.055, u_r - 0.055, va_f, vb_f, 0.40, 0.45, "alum")
            fen.box(u_l + 0.055, u_r - 0.055, va_f, vb_f, 2.33, 2.38, "alum")
            fen.box(u_l + 0.055, u_r - 0.055, va_f, vb_f, 1.37, 1.41, "alum")
            fen.box(u_l + 0.055, u_r - 0.055, va_g, vb_g, 0.45, 2.33, "glass_ext")

        # Bay 2 limestone-framed stair exit door + concrete stoop (sv_19, sv_25)
        va_dr, vb_dr = sorted((v_inner - sgn_i * 0.06, v_inner - sgn_i * 0.16))
        fen.box(u_st_door - 0.60, u_st_door - 0.52, va_dr, vb_dr, 0.15, 2.35, "alum")
        fen.box(u_st_door + 0.52, u_st_door + 0.60, va_dr, vb_dr, 0.15, 2.35, "alum")
        fen.box(u_st_door - 0.52, u_st_door + 0.52, va_dr, vb_dr, 2.27, 2.35, "alum")
        fen.box(u_st_door - 0.52, u_st_door + 0.52, va_dr, vb_dr, 0.17, 2.27, "alum_white")
        # Concrete stoop outside stair door
        va_st, vb_st = sorted((v_inner, v_inner + sgn_i * 1.40))
        shell.box(u_st_door - 0.90, u_st_door + 0.90, va_st, vb_st, 0.00, 0.15, "paver")

        # ---- 3. NARROW WEST & EAST END WALLS (EXACTLY 1 CENTERED VERTICAL RIBBON!) ----
        v_end_0, v_end_1 = v0 + T_EXT, v1 - T_EXT
        ops_end_base = [(v_mid - RIBBON_W * 0.5, v_mid + RIBBON_W * 0.5, 0.35, Z_LIME_TOP)]
        ops_end_brick = [(v_mid - RIBBON_W * 0.5, v_mid + RIBBON_W * 0.5, Z_LIME_TOP, Z_TOWER_ROOF - 0.02)]
        # West end wall
        shell.wall_v_openings(v_end_0, v_end_1, U_T0, U_T0 + T_EXT, 0.00, Z_LIME_TOP, ops_end_base, "limestone", "gypsum")
        shell.wall_v_openings(v_end_0, v_end_1, U_T0, U_T0 + T_EXT, Z_LIME_TOP, Z_TOWER_ROOF, ops_end_brick, "brick", "gypsum")
        shell.box(U_T0 - 0.04, U_T0, v0, v1, Z_LIME_TOP - 0.08, Z_LIME_TOP + 0.03, "limestone")
        _build_ribbon_v(fen, v_mid, U_T0, U_T0 + T_EXT)
        # East end wall
        shell.wall_v_openings(v_end_0, v_end_1, U_T1, U_T1 - T_EXT, 0.00, Z_LIME_TOP, ops_end_base, "limestone", "gypsum")
        shell.wall_v_openings(v_end_0, v_end_1, U_T1, U_T1 - T_EXT, Z_LIME_TOP, Z_TOWER_ROOF, ops_end_brick, "brick", "gypsum")
        shell.box(U_T1, U_T1 + 0.04, v0, v1, Z_LIME_TOP - 0.08, Z_LIME_TOP + 0.03, "limestone")
        _build_ribbon_v(fen, v_mid, U_T1, U_T1 - T_EXT)

        # ---- 4. TOWER ROOF DECK, BRICK PARAPET & LIMESTONE COPING ----
        pent.box(U_T0 + 0.34, U_T1 - 0.34, v0 + 0.34, v1 - 0.34, Z_TOWER_ROOF - 0.16, Z_TOWER_ROOF, "roof")
        # Perimeter brick parapet (0.26 m above roof) + proud Indiana limestone coping (Z=21.44..21.62)
        pw = 0.34
        for (pu0, pu1, pv0, pv1) in [
            (U_T0, U_T1, v0, v0 + pw),
            (U_T0, U_T1, v1 - pw, v1),
            (U_T0, U_T0 + pw, v0 + pw, v1 - pw),
            (U_T1 - pw, U_T1, v0 + pw, v1 - pw),
        ]:
            shell.box(pu0, pu1, pv0, pv1, Z_TOWER_ROOF, Z_TOWER_PAR, "brick")
        ov = 0.04
        for (cu0, cu1, cv0, cv1) in [
            (U_T0 - ov, U_T1 + ov, v0 - ov, v0 + pw + ov),
            (U_T0 - ov, U_T1 + ov, v1 - pw - ov, v1 + ov),
            (U_T0 - ov, U_T0 + pw + ov, v0 + pw + ov, v1 - pw - ov),
            (U_T1 - pw - ov, U_T1 + ov, v0 + pw + ov, v1 - pw - ov),
        ]:
            shell.box(cu0, cu1, cv0, cv1, Z_TOWER_PAR, Z_TOWER_COPE, "limestone")

        # ---- 5. SIGNATURE 3-PART ROOFTOP MECHANICAL PENTHOUSE (sv_06, sv_12, sv_21, Esri z19!) ----
        pv_s, pv_n = v_mid - 2.75, v_mid + 2.75
        z_p0, z_p1 = Z_TOWER_ROOF, Z_PENT_TOP
        # (a) West enclosed ribbed-metal penthouse (u = -21.50..-9.50)
        uw0, uw1 = -21.50, -9.50
        pt = 0.24
        pent.box(uw0, uw1, pv_s, pv_s + pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(uw0, uw1, pv_n - pt, pv_n, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(uw0, uw0 + pt, pv_s + pt, pv_n - pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(uw1 - pt, uw1, pv_s + pt, pv_n - pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(uw0 - 0.06, uw1 + 0.06, pv_s - 0.06, pv_n + 0.06, z_p1 - 0.14, z_p1, "alum")
        # Interior mechanical AHUs & traction motors inside West penthouse
        pent.box(uw0 + 1.0, uw0 + 5.2, v_mid - 1.6, v_mid + 1.6, z_p0, z_p0 + 2.4, "hvac_metal")
        pent.box(uw0 + 6.4, uw1 - 1.0, v_mid - 1.5, v_mid + 1.5, z_p0, z_p0 + 2.2, "hvac_metal")
        pent.box(uw0 + 1.2, uw1 - 1.2, v_mid - 0.5, v_mid + 0.5, z_p0 + 2.4, z_p0 + 3.1, "alum")

        # (b) Center 4-bay open structural-steel pergola frame (u = -9.50..+2.50, verified in sv_21!)
        uf0, uf1 = -9.50, 2.50
        n_bays_f = 4
        col_sz = 0.18
        for k in range(n_bays_f + 1):
            uk = uf0 + k * (uf1 - uf0) / n_bays_f
            # North & south steel columns
            pent.box(uk - col_sz * 0.5, uk + col_sz * 0.5, pv_s, pv_s + col_sz, z_p0, z_p1 - 0.12, "steel_frame")
            pent.box(uk - col_sz * 0.5, uk + col_sz * 0.5, pv_n - col_sz, pv_n, z_p0, z_p1 - 0.12, "steel_frame")
            # Top cross I-beam
            pent.box(uk - 0.08, uk + 0.08, pv_s, pv_n, z_p1 - 0.34, z_p1 - 0.14, "steel_frame")
        # Top longitudinal header beams & mid-height tie rails
        for zr0, zr1 in [(z_p1 - 0.34, z_p1 - 0.14), (z_p1 - 1.55, z_p1 - 1.43), (z_p1 - 2.65, z_p1 - 2.53)]:
            pent.box(uf0, uf1, pv_s, pv_s + 0.14, zr0, zr1, "steel_frame")
            pent.box(uf0, uf1, pv_n - 0.14, pv_n, zr0, zr1, "steel_frame")
        # Packaged rooftop HVAC RTUs & ductwork seated cleanly on roof curbs inside open steel frame
        for (ru0, ru1, rv0, rv1, rh) in [
            (-8.8, -5.6, v_mid - 1.8, v_mid + 1.6, 2.55),
            (-4.6, -1.2, v_mid - 1.7, v_mid + 1.7, 2.15),
            (-0.4,  2.0, v_mid - 1.4, v_mid + 1.4, 2.40),
        ]:
            pent.box(ru0, ru1, rv0, rv1, z_p0, z_p0 + 0.22, "steel_frame")  # curb
            pent.box(ru0 + 0.06, ru1 - 0.06, rv0 + 0.06, rv1 - 0.06, z_p0 + 0.22, z_p0 + rh, "hvac_metal")
            pent.cyl(0.5 * (ru0 + ru1), 0.5 * (rv0 + rv1), z_p0 + rh, z_p0 + rh + 0.25, 0.55, "bronze", 16)

        # (c) East shorter enclosed ribbed-metal elevator/mechanical house (u = +2.50..+6.50)
        ue0, ue1 = 2.50, 6.50
        pent.box(ue0, ue1, pv_s, pv_s + pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(ue0, ue1, pv_n - pt, pv_n, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(ue0, ue0 + pt, pv_s + pt, pv_n - pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(ue1 - pt, ue1, pv_s + pt, pv_n - pt, z_p0, z_p1 - 0.14, "ribbed_metal")
        pent.box(ue0 - 0.06, ue1 + 0.06, pv_s - 0.06, pv_n + 0.06, z_p1 - 0.14, z_p1, "alum")
        # Elevator traction machine inside East penthouse
        pent.box(ue0 + 0.6, ue1 - 0.6, v_mid - 1.5, v_mid + 1.5, z_p0, z_p0 + 2.1, "hvac_metal")

        # Small exhaust hood vents on West & East open roof decks (visible in Esri z19 aerial)
        for ux in [-26.8, 18.5, 24.5]:
            pent.box(ux - 0.70, ux + 0.70, v_mid - 0.70, v_mid + 0.70, z_p0, z_p0 + 0.30, "steel_frame")
            pent.box(ux - 0.58, ux + 0.58, v_mid - 0.58, v_mid + 0.58, z_p0 + 0.30, z_p0 + 0.85, "hvac_metal")
            pent.box(ux - 0.78, ux + 0.78, v_mid - 0.78, v_mid + 0.78, z_p0 + 0.85, z_p0 + 1.00, "alum")

    shell.finalize(coll, root)
    fen.finalize(coll, root)
    pent.finalize(coll, root)


# =============================================================================
# 6. EXTERIOR CENTRAL COMMONS, WEST SOLAR SCREEN, ENTRANCES, EAST WINGS & COURTYARDS
# =============================================================================
def _add_breeze_block(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float):
    """Build one authentic 1963 McCutcheon pierced precast concrete breeze-block
    matching sv_18_W_screen_zoom.jpg (outer frame + asymmetric nested-L / 'h' interior bars)."""
    t = 0.085  # outer web thickness
    ti = 0.070 # inner bar thickness
    dv = v1 - v0
    dz = z1 - z0
    # Outer square frame (4 sides)
    mb.box(u0, u1, v0, v1, z0, z0 + t, "precast")
    mb.box(u0, u1, v0, v1, z1 - t, z1, "precast")
    mb.box(u0, u1, v0, v0 + t, z0 + t, z1 - t, "precast")
    mb.box(u0, u1, v1 - t, v1, z0 + t, z1 - t, "precast")
    # Asymmetric mid-century 'h' / nested-L inner sculptural bars (sv_18_W_screen_zoom.jpg)
    vm = v0 + 0.44 * dv
    zm = z0 + 0.50 * dz
    # Full vertical inner spine from bottom to top
    mb.box(u0 + 0.02, u1 - 0.02, vm - ti * 0.5, vm + ti * 0.5, z0 + t, z1 - t, "precast")
    # Mid horizontal bar extending to the right (north) side
    mb.box(u0 + 0.02, u1 - 0.02, vm + ti * 0.5, v1 - t, zm - ti * 0.5, zm + ti * 0.5, "precast")
    # Lower short vertical stub in right quadrant
    vr = v0 + 0.74 * dv
    mb.box(u0 + 0.02, u1 - 0.02, vr - ti * 0.45, vr + ti * 0.45, z0 + t, zm - ti * 0.5, "precast")
    # Upper short horizontal lug in left quadrant
    zu = z0 + 0.70 * dz
    mb.box(u0 + 0.02, u1 - 0.02, v0 + t, vm - ti * 0.5, zu - ti * 0.45, zu + ti * 0.45, "precast")


def _add_3d_text_sign(text: str, pos_u: float, pos_v: float, pos_z: float,
                      size: float, facing: str, mat, coll, root, name: str):
    """Create crisp 3D extruded architectural lettering converted to mesh with outward normals."""
    curve = bpy.data.curves.new(name=f"{name}_Curve", type="FONT")
    curve.body = text
    curve.size = size
    curve.extrude = 0.028
    curve.bevel_depth = 0.004
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.space_character = 1.08
    tmp_obj = bpy.data.objects.new(f"{name}_Tmp", curve)
    coll.objects.link(tmp_obj)
    bpy.context.view_layer.update()

    # Convert font curve to clean static mesh
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = tmp_obj.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(eval_obj)
    me.name = name
    me.materials.clear()
    me.materials.append(mat)
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.curves.remove(curve, do_unlink=True)

    # Orient and transform vertices into local building frame
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.parent = root
    # Default font lies in XY plane facing +Z
    if facing == "-U":
        # Facing West (-U): local X -> -V, local Y -> +Z, local Z -> -U
        rot = Matrix.Rotation(math.pi * 0.5, 4, "X") @ Matrix.Rotation(-math.pi * 0.5, 4, "Y")
        # Wait: let's transform vertices explicitly so text is guaranteed right-reading from West!
        # Viewing from West (-U looking +U): right is -V (South), up is +Z, outward normal is -U!
        for v in me.vertices:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            u_pt = pos_u - lz
            v_pt = pos_v - lx
            z_pt = pos_z + ly
            v.co = W(u_pt, v_pt, z_pt)
    elif facing == "+V":
        # Facing North (+V looking -V): right is -U, up is +Z, outward is +V
        for v in me.vertices:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            v.co = W(pos_u - lx, pos_v + lz, pos_z + ly)
    elif facing == "-V":
        # Facing South (-V looking +V): right is +U, up is +Z, outward is -V
        for v in me.vertices:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            v.co = W(pos_u + lx, pos_v - lz, pos_z + ly)
    elif facing == "+U":
        # Facing East (+U looking -U): right is +V (North), up is +Z, outward is +U
        for v in me.vertices:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            v.co = W(pos_u + lz, pos_v + lx, pos_z + ly)
    me.update()
    # Fix normals cleanly via bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return obj


def _add_courtyard_tree(mb: MeshBuilder, uc: float, vc: float, z_base: float, height: float = 4.2, crown_r: float = 1.6):
    """Build a crisp native procedural ornamental courtyard tree (0 external libraries!)."""
    # Trunk & branches
    trunk_h = height * 0.48
    mb.cyl(uc, vc, z_base, z_base + trunk_h, 0.14, "bark", 10)
    # Multi-tiered organic foliage canopy clusters
    clusters = [
        (0.0, 0.0, trunk_h + crown_r * 0.72, crown_r * 0.92),
        (0.55 * crown_r, 0.25 * crown_r, trunk_h + crown_r * 0.42, crown_r * 0.68),
        (-0.52 * crown_r, 0.35 * crown_r, trunk_h + crown_r * 0.45, crown_r * 0.65),
        (0.15 * crown_r, -0.55 * crown_r, trunk_h + crown_r * 0.38, crown_r * 0.68),
        (-0.35 * crown_r, -0.40 * crown_r, trunk_h + crown_r * 0.55, crown_r * 0.60),
    ]
    mi_f = mb.m("foliage")
    for du, dv, dz, rad in clusters:
        bmesh.ops.create_icosphere(
            mb.bm, subdivisions=2, radius=rad,
            matrix=Matrix.Translation(W(uc + du, vc + dv, z_base + dz)) @ Matrix.Diagonal((1.0, 1.0, 0.78, 1.0))
        )
    for f in mb.bm.faces:
        if f.material_index == 0 and mi_f != 0:
            pass
    # Assign foliage material to newly created icosphere faces cleanly via helper
    # Instead, let's build icosphere in a temp bmesh so material index is exact!


def _add_foliage_cluster(mb: MeshBuilder, uc: float, vc: float, zc: float, rx: float, ry: float, rz: float):
    """Add a smooth-shaded organic foliage cluster with subtle natural leaf-crown irregularity."""
    tbm = bmesh.new()
    bmesh.ops.create_icosphere(tbm, subdivisions=2, radius=1.0)
    mi = mb.m("foliage")
    vmap = {}
    for v in tbm.verts:
        p = v.co
        wob = 1.0 + 0.14 * math.sin(p.x * 4.7 + uc * 1.3) * math.cos(p.y * 4.3 + vc * 1.1) + 0.08 * math.sin(p.z * 5.2)
        nv = mb.bm.verts.new(W(uc + p.x * rx * wob, vc + p.y * ry * wob, zc + p.z * rz * wob))
        vmap[v] = nv
    for f in tbm.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mi
        nf.smooth = True
    tbm.free()


def _add_boxwood_hedge(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float):
    """Build a realistic multi-clustered trimmed evergreen boxwood hedge (replaces single icosphere!)."""
    nu = max(2, int((u1 - u0) / 0.55))
    nv = max(3, int((v1 - v0) / 0.55))
    du = (u1 - u0) / nu
    dv = (v1 - v0) / nv
    hz = 0.5 * (z1 - z0)
    for iu in range(nu):
        for iv in range(nv):
            cu = u0 + (iu + 0.5) * du
            cv = v0 + (iv + 0.5) * dv
            jz = 0.05 * math.sin(iu * 2.1 + iv * 1.7)
            _add_foliage_cluster(mb, cu, cv, z0 + hz + jz, du * 0.68, dv * 0.68, hz * 1.05)


def _add_lush_tree(mb: MeshBuilder, uc: float, vc: float, z_base: float, trunk_h: float = 1.65, rad: float = 1.35):
    """Build an ornamental multi-branch courtyard tree with rich smooth-shaded layered leaf clusters."""
    mb.cyl(uc, vc, z_base, z_base + trunk_h, 0.11, "bark", 10)
    offsets = [
        ( 0.00,  0.00, 0.78, 0.72),
        ( 0.52,  0.32, 0.42, 0.56),
        (-0.50,  0.36, 0.46, 0.54),
        ( 0.44, -0.42, 0.36, 0.55),
        (-0.46, -0.38, 0.40, 0.54),
        ( 0.05,  0.60, 0.56, 0.48),
        (-0.08, -0.58, 0.52, 0.48),
        ( 0.66, -0.05, 0.58, 0.44),
        (-0.64,  0.06, 0.60, 0.44),
        ( 0.22,  0.18, 1.02, 0.46),
        (-0.22, -0.15, 0.98, 0.45),
    ]
    for du, dv, dz, rr in offsets:
        _add_foliage_cluster(mb, uc + du * rad, vc + dv * rad, z_base + trunk_h + dz * rad,
                             rr * rad, rr * rad, rr * rad * 0.82)


def _add_potted_plant(mb: MeshBuilder, uc: float, vc: float, z0: float):
    """Architectural indoor ceramic planter with dark soil, woody stems & layered smooth foliage clusters."""
    mb.cyl(uc, vc, z0, z0 + 0.54, 0.27, "quartz", 16)
    mb.cyl(uc, vc, z0 + 0.50, z0 + 0.55, 0.24, "mulch", 12)
    mb.cyl(uc, vc, z0 + 0.54, z0 + 1.05, 0.035, "bark", 8)
    for ang, dr, dz, rr in [
        (0.0, 0.0, 1.25, 0.24), (0.5, 0.18, 1.02, 0.22), (1.8, 0.20, 1.10, 0.21),
        (3.1, 0.19, 0.96, 0.22), (4.4, 0.18, 1.08, 0.20), (5.5, 0.16, 0.92, 0.21),
        (1.1, 0.12, 1.38, 0.18), (3.8, 0.12, 1.32, 0.18),
    ]:
        _add_foliage_cluster(mb, uc + dr * math.cos(ang), vc + dr * math.sin(ang), z0 + dz, rr, rr, rr * 0.78)


def build_exterior_commons(mats: dict, coll, root):
    com = MeshBuilder("MCUT_Exterior_Commons_Shell", mats)
    glz = MeshBuilder("MCUT_Exterior_Commons_Glazing", mats)
    cty = MeshBuilder("MCUT_Exterior_Signage_And_Courtyards", mats)

    # =========================================================================
    # A. WEST SIGNATURE 8-PANEL SOLAR SCREEN PAVILION (u = -24.45, v = -19.42..+19.42)
    # =========================================================================
    # Continuous precast plinth curb beneath solar screen (Z = 0.00..0.35)
    com.box(U_COM_W, U_COM_WALL_W + 0.34, V_COM_S, V_COM_N, 0.00, 0.35, "precast")

    # 8 discrete precast panels (each 4 wide x 8 tall breeze blocks!) separated by 7 recessed brick piers
    n_panels = 8
    panel_w = 3.56
    pier_w = 1.32
    end_margin = (V_COM_N - V_COM_S - n_panels * panel_w - (n_panels - 1) * pier_w) * 0.5  # ~0.56 m
    z_scr0, z_scr1 = 0.35, 5.31  # 4.96 m = 8 rows x 0.62 m
    bw = panel_w / 4.0           # 0.89 m
    bh = (z_scr1 - z_scr0) / 8.0 # 0.62 m

    # Recessed back wall plane at U_COM_WALL_W (-23.82 .. -23.48):
    # Brick piers between panels & at both ends; full-height dark storefront glass directly behind every panel!
    panel_spans = []
    v_cur = V_COM_S
    # South end solid brick pier behind margin
    com.box(U_COM_WALL_W, U_COM_WALL_W + T_EXT, v_cur, v_cur + end_margin, 0.35, Z_COM_RF, "brick",
            {"u0": "brick", "u1": "gypsum"})
    # South limestone corner column at front of screen
    com.box(U_COM_W, U_COM_WALL_W, V_COM_S, V_COM_S + 0.48, 0.35, Z_COM_RF, "limestone")
    v_cur += end_margin

    for p in range(n_panels):
        vp0 = v_cur
        vp1 = vp0 + panel_w
        panel_spans.append((vp0, vp1))
        # Build 4 x 8 pierced precast breeze-blocks at U_COM_W .. U_COM_W + 0.24
        for col_i in range(4):
            bv0 = vp0 + col_i * bw
            bv1 = bv0 + bw
            for row_i in range(8):
                bz0 = z_scr0 + row_i * bh
                bz1 = bz0 + bh
                _add_breeze_block(com, U_COM_W, U_COM_W + 0.24, bv0, bv1, bz0, bz1)

        # Full-height dark bronze storefront window wall behind each solar screen panel!
        u_sf0, u_sf1 = U_COM_WALL_W + 0.08, U_COM_WALL_W + 0.24
        # Low interior curb under glazing up to commons floor (Z=0.35..0.82)
        com.box(U_COM_WALL_W, U_COM_WALL_W + T_EXT, vp0, vp1, 0.35, Z_COM_FL + 0.08, "brick",
                {"u0": "brick", "u1": "gypsum"})
        glz.box(u_sf0, u_sf1, vp0, vp0 + 0.06, Z_COM_FL + 0.08, Z_COM_CL, "bronze")
        glz.box(u_sf0, u_sf1, vp1 - 0.06, vp1, Z_COM_FL + 0.08, Z_COM_CL, "bronze")
        # Intermediate vertical mullions & transoms
        for k in (1, 2):
            vm = vp0 + k * (panel_w / 3.0)
            glz.box(u_sf0, u_sf1, vm - 0.03, vm + 0.03, Z_COM_FL + 0.08, Z_COM_CL, "bronze")
        for zt in (Z_COM_FL + 0.08, 2.85, Z_COM_CL - 0.06):
            glz.box(u_sf0, u_sf1, vp0, vp1, zt, zt + 0.06, "bronze")
        glz.box(u_sf0 + 0.06, u_sf0 + 0.08, vp0 + 0.06, vp1 - 0.06, Z_COM_FL + 0.14, Z_COM_CL - 0.06, "glass_clear")

        v_cur = vp1
        if p < n_panels - 1:
            # Recessed red-brick pier between solar screen panels (clearly visible in sv_18!)
            com.box(U_COM_WALL_W, U_COM_WALL_W + T_EXT, v_cur, v_cur + pier_w, 0.35, Z_COM_RF, "brick",
                    {"u0": "brick", "u1": "gypsum"})
            v_cur += pier_w

    # North end solid brick pier & limestone corner column
    com.box(U_COM_WALL_W, U_COM_WALL_W + T_EXT, v_cur, V_COM_N, 0.35, Z_COM_RF, "brick",
            {"u0": "brick", "u1": "gypsum"})
    com.box(U_COM_W, U_COM_WALL_W, V_COM_N - 0.48, V_COM_N, 0.35, Z_COM_RF, "limestone")

    # Projecting white/limestone roof cornice fascia & soffit over the entire West Solar Screen pavilion (sv_01, sv_18)
    com.box(U_COM_W - 0.36, U_COM_WALL_W + 0.34, V_COM_S - 0.12, V_COM_N + 0.12, Z_COM_RF - 0.06, Z_COM_FASCIA, "limestone")
    # Dark fascia reveal trim along soffit edge
    com.box(U_COM_W - 0.32, U_COM_W + 0.24, V_COM_S, V_COM_N, Z_COM_RF - 0.12, Z_COM_RF - 0.06, "bronze")

    # North & South return walls of West Solar Screen Pavilion (u = -24.45 .. -19.07):
    # Warm Indiana limestone ashlar piers with recessed clerestory glass near roof (sv_19, sv_20!)
    for v_ret, sgn_r in [(V_COM_N, 1.0), (V_COM_S, -1.0)]:
        va_r, vb_r = sorted((v_ret, v_ret - sgn_r * T_EXT))
        com.box(U_COM_W, U_ENT_W, va_r, vb_r, 0.00, 4.45, "limestone",
                {"v1" if sgn_r > 0 else "v0": "limestone", "v0" if sgn_r > 0 else "v1": "gypsum"})
        com.box(U_COM_W, U_ENT_W, va_r, vb_r, 5.20, Z_COM_FASCIA, "limestone")
        # Clerestory glass band Z=4.45..5.20
        va_g, vb_g = sorted((v_ret - sgn_r * 0.14, v_ret - sgn_r * 0.16))
        glz.box(U_COM_W + 0.48, U_ENT_W - 0.15, va_g, vb_g, 4.45, 5.20, "glass_clear")
        com.box(U_COM_W, U_COM_W + 0.48, va_r, vb_r, 4.45, 5.20, "limestone")

    # =========================================================================
    # B. SYMMETRICAL NW & SW MAIN ENTRANCE PAVILIONS (sv_19, sv_20!)
    # =========================================================================
    for ename, v_a, v_b in [("NW", V_COM_N, V_NT0), ("SW", V_ST1, V_COM_S)]:
        v_c = 0.5 * (v_a + v_b)
        # Flanking Indiana limestone ashlar piers (2.40 m wide each side)
        pier_l1 = v_a + 2.40
        pier_r0 = v_b - 2.40
        com.box(U_ENT_W, U_ENT_W + 0.45, v_a, pier_l1, 0.00, Z_ENT_RF, "limestone",
                {"u0": "limestone", "u1": "gypsum"})
        com.box(U_ENT_W, U_ENT_W + 0.45, pier_r0, v_b, 0.00, Z_ENT_RF, "limestone",
                {"u0": "limestone", "u1": "gypsum"})
        # Roof slab + continuous projecting light limestone/white fascia beam (Z=3.86..4.22)
        com.box(U_ENT_W - 0.40, U_ENT_E + 0.10, v_a - 0.05, v_b + 0.05, Z_ENT_CL, Z_ENT_RF, "roof")
        com.box(U_ENT_W - 0.45, U_ENT_E + 0.15, v_a - 0.08, v_b + 0.08, Z_ENT_RF, Z_ENT_FASCIA, "limestone")
        # Clean underside white soffit over exterior entry landing
        com.box(U_ENT_W - 0.40, U_ENT_W + 0.10, v_a, v_b, Z_ENT_CL, Z_ENT_RF, "gypsum")

        # 3-Bay West Entrance Storefront (v = pier_l1 .. pier_r0, width = 6.53 m, Z = 0.75..3.70)
        u_sf = U_ENT_W + 0.18
        # Solid limestone plinth under storefront glazing from grade to floor (Z=0.00..0.75)
        com.box(U_ENT_W, U_ENT_W + 0.45, pier_l1, pier_r0, 0.00, Z_COM_FL, "limestone")
        # Outer dark-bronze storefront header, sill & vertical bay dividers
        v_d0, v_d1 = v_c - 1.05, v_c + 1.05  # Central 2.10 m white aluminum double-door bay
        glz.box(u_sf, u_sf + 0.12, pier_l1, pier_r0, Z_ENT_CL - 0.08, Z_ENT_CL, "bronze")
        for vm in (pier_l1, v_d0, v_d1, pier_r0):
            glz.box(u_sf, u_sf + 0.12, vm - 0.04, vm + 0.04, Z_COM_FL, Z_ENT_CL, "bronze")
        # Left & right full-height dark-framed clear glass side bays (seeing right through to courtyard!)
        for (sv0, sv1) in [(pier_l1 + 0.04, v_d0 - 0.04), (v_d1 + 0.04, pier_r0 - 0.04)]:
            glz.box(u_sf, u_sf + 0.10, sv0, sv1, Z_COM_FL, Z_COM_FL + 0.08, "bronze")
            glz.box(u_sf, u_sf + 0.10, sv0, sv1, Z_COM_FL + 0.62, Z_COM_FL + 0.68, "bronze")
            glz.box(u_sf, u_sf + 0.10, sv0, sv1, Z_COM_FL + 2.22, Z_COM_FL + 2.28, "bronze")
            glz.box(u_sf + 0.05, u_sf + 0.07, sv0, sv1, Z_COM_FL + 0.08, Z_ENT_CL - 0.08, "glass_clear")

        # Central signature WHITE anodized aluminum double entry doors + glass transom (sv_19, sv_20!)
        glz.box(u_sf - 0.02, u_sf + 0.10, v_d0 + 0.04, v_d1 - 0.04, Z_COM_FL + 2.18, Z_COM_FL + 2.26, "alum_white")
        # Transom glass above doors
        glz.box(u_sf + 0.04, u_sf + 0.06, v_d0 + 0.04, v_d1 - 0.04, Z_COM_FL + 2.26, Z_ENT_CL - 0.08, "glass_clear")
        # Twin white door leaves (left & right) with full glass lites & mid push bars
        for (dl0, dl1) in [(v_d0 + 0.06, v_c - 0.015), (v_c + 0.015, v_d1 - 0.06)]:
            glz.box(u_sf, u_sf + 0.06, dl0, dl0 + 0.11, Z_COM_FL + 0.01, Z_COM_FL + 2.18, "alum_white")
            glz.box(u_sf, u_sf + 0.06, dl1 - 0.11, dl1, Z_COM_FL + 0.01, Z_COM_FL + 2.18, "alum_white")
            glz.box(u_sf, u_sf + 0.06, dl0 + 0.11, dl1 - 0.11, Z_COM_FL + 0.01, Z_COM_FL + 0.26, "alum_white")
            glz.box(u_sf, u_sf + 0.06, dl0 + 0.11, dl1 - 0.11, Z_COM_FL + 0.96, Z_COM_FL + 1.06, "alum_white")
            glz.box(u_sf, u_sf + 0.06, dl0 + 0.11, dl1 - 0.11, Z_COM_FL + 2.06, Z_COM_FL + 2.18, "alum_white")
            glz.box(u_sf + 0.025, u_sf + 0.04, dl0 + 0.11, dl1 - 0.11, Z_COM_FL + 0.26, Z_COM_FL + 2.06, "glass_clear")
            # Brushed aluminum push/pull bar
            glz.box(u_sf - 0.05, u_sf, dl0 + 0.14, dl1 - 0.14, Z_COM_FL + 0.99, Z_COM_FL + 1.03, "alum")

        # East Courtyard-Facing Full-Height Clear Glass Wall (u = U_ENT_E = -9.80) — see-through to courtyard!
        com.box(U_ENT_E - 0.24, U_ENT_E, v_a, v_b, 0.00, Z_COM_FL, "limestone")
        glz.box(U_ENT_E - 0.14, U_ENT_E - 0.02, v_a, v_b, Z_ENT_CL - 0.08, Z_ENT_CL, "bronze")
        glz.box(U_ENT_E - 0.14, U_ENT_E - 0.02, v_a, v_b, Z_COM_FL, Z_COM_FL + 0.08, "bronze")
        n_cglz = 5
        for k in range(n_cglz + 1):
            vk = v_a + k * (v_b - v_a) / n_cglz
            glz.box(U_ENT_E - 0.14, U_ENT_E - 0.02, vk - 0.035, vk + 0.035, Z_COM_FL, Z_ENT_CL, "bronze")
        glz.box(U_ENT_E - 0.09, U_ENT_E - 0.07, v_a + 0.04, v_b - 0.04, Z_COM_FL + 0.08, Z_ENT_CL - 0.08, "glass_clear")

        # 5 Exterior Concrete Entry Steps (Z = 0.00..0.75) + Entry Landing + Tubular Aluminum Handrails (sv_19, sv_20!)
        step_v0, step_v1 = pier_l1 - 0.20, pier_r0 + 0.20
        # Top concrete entry landing flush at Z_COM_FL = 0.75
        com.box(U_ENT_W - 1.25, U_ENT_W + 0.05, step_v0, step_v1, 0.00, Z_COM_FL, "paver")
        # 5 steps descending westward (each 0.34 m tread, 0.15 m rise)
        for s in range(5):
            st_u0 = U_ENT_W - 1.25 - (s + 1) * 0.34
            st_u1 = U_ENT_W - 1.25 - s * 0.34
            st_z1 = Z_COM_FL - (s + 1) * 0.15
            if st_z1 > 0.01:
                com.box(st_u0, st_u1, step_v0, step_v1, 0.00, st_z1, "paver")
        # Tight concrete entry approach apron (3 m wide, cleanly flush at Z=0.00..0.04)
        com.box(U_ENT_W - 5.20, U_ENT_W - 1.20, v_a - 0.40, v_b + 0.40, 0.00, 0.04, "paver")
        # Cheek planter curbs + dense trimmed boxwood foundation hedges flanking steps (sv_19, sv_20)
        for sh_v0, sh_v1 in [(v_a + 0.12, pier_l1 - 0.28), (pier_r0 + 0.28, v_b - 0.12)]:
            com.box(U_ENT_W - 1.65, U_ENT_W, sh_v0, sh_v1, 0.00, 0.18, "mulch")
            _add_boxwood_hedge(cty, U_ENT_W - 1.55, U_ENT_W - 0.10, sh_v0 + 0.08, sh_v1 - 0.08, 0.18, 0.88)
        # True sloped tubular silver-aluminum stair handrails (4 lines: outer left/right + double center rails)
        for vr in (step_v0 + 0.18, v_c - 0.95, v_c + 0.95, step_v1 - 0.18):
            com.cyl(U_ENT_W - 1.15, vr, Z_COM_FL, Z_COM_FL + 0.92, 0.022, "alum", 8)
            com.cyl(U_ENT_W - 2.75, vr, 0.04, 0.96, 0.022, "alum", 8)
            # True diagonal sloped top rail & mid-rail connecting bottom post to top post!
            com.sloped_rail_u(U_ENT_W - 2.75, 0.95, U_ENT_W - 1.15, Z_COM_FL + 0.91, vr, 0.022, "alum")
            com.sloped_rail_u(U_ENT_W - 2.75, 0.52, U_ENT_W - 1.15, Z_COM_FL + 0.48, vr, 0.015, "alum")
            com.box(U_ENT_W - 1.17, U_ENT_W - 0.05, vr - 0.022, vr + 0.022, Z_COM_FL + 0.89, Z_COM_FL + 0.93, "alum")

        # Line interior tower wall band (Z = 2.52..3.70) inside NW/SW Entrance Pavilion with painted drywall
        # so ZERO exterior red brick or blue spandrel is ever visible indoors!
        v_tow_face = V_NT0 if ename == "NW" else V_ST1
        sgn_tf = -1.0 if ename == "NW" else 1.0
        va_tl, vb_tl = sorted((v_tow_face, v_tow_face + sgn_tf * 0.08))
        com.box(U_ENT_W + 0.35, U_ENT_E - 0.05, va_tl, vb_tl, 2.52, Z_ENT_CL, "gypsum")

    # =========================================================================
    # C. CENTRAL COMMONS NORTH & SOUTH COURTYARD WALLS + NE/SE ENCLOSED BRIDGES
    # =========================================================================
    for cname, v_wall, sgn_c, v_tow in [("N", V_COM_N, 1.0, V_NT0), ("S", V_COM_S, -1.0, V_ST1)]:
        # Main commons courtyard-facing wall (u = U_ENT_W .. U_COM_E):
        # Wide open interior portals into NW/SW Entrance Pavilion (U_ENT_W..U_ENT_E) & NE/SE Corridor Bridge (U_BRG_W..U_BRG_E)
        # plus 4 tall courtyard gallery windows across the open-air courtyard (U_CTY_W..U_CTY_E)!
        c_ops = [
            (U_ENT_W + 0.45, U_ENT_E - 0.15, Z_COM_FL, Z_ENT_CL),
            (U_BRG_W + 0.34, U_BRG_E - 0.34, Z_COM_FL, Z_ENT_CL),
        ]
        c_win_ops = []
        for k in range(4):
            wu = U_CTY_W + 2.30 + k * 4.55
            op = (wu - 1.45, wu + 1.45, Z_COM_FL + 0.45, 4.45)
            c_ops.append(op)
            c_win_ops.append(op)
        va_in = v_wall - sgn_c * T_EXT
        # Limestone base stops below Z_COM_FL at portals so terrazzo slab is 100% seamless with zero dark strip!
        c_base_ops = [
            (U_ENT_W + 0.45, U_ENT_E - 0.15, 0.70, 0.85),
            (U_BRG_W + 0.34, U_BRG_E - 0.34, 0.70, 0.85),
        ]
        com.wall_u_openings(U_ENT_W, U_COM_E, v_wall, va_in, 0.00, 0.85, c_base_ops, "limestone", "gypsum")
        com.wall_u_openings(U_ENT_W, U_COM_E, v_wall, va_in, 0.85, Z_COM_RF, c_ops, "brick", "gypsum")
        # Parapet & limestone coping along courtyard wall
        va_p, vb_p = sorted((v_wall, va_in))
        com.box(U_ENT_W, U_COM_E, va_p, vb_p, Z_COM_RF, Z_COM_FASCIA - 0.12, "brick")
        com.box(U_ENT_W - 0.03, U_COM_E + 0.03, va_p - 0.03, vb_p + 0.03, Z_COM_FASCIA - 0.12, Z_COM_FASCIA, "limestone")
        # Courtyard window frames & clear glass (ONLY on the 4 courtyard windows, leaving portals open!)
        va_f, vb_f = sorted((v_wall - sgn_c * 0.08, v_wall - sgn_c * 0.20))
        va_g, vb_g = sorted((v_wall - sgn_c * 0.14, v_wall - sgn_c * 0.16))
        for wu0, wu1, wz0, wz1 in c_win_ops:
            glz.box(wu0, wu0 + 0.06, va_f, vb_f, wz0, wz1, "bronze")
            glz.box(wu1 - 0.06, wu1, va_f, vb_f, wz0, wz1, "bronze")
            glz.box(wu0, wu1, va_f, vb_f, wz0, wz0 + 0.06, "bronze")
            glz.box(wu0, wu1, va_f, vb_f, wz1 - 0.06, wz1, "bronze")
            wm = 0.5 * (wu0 + wu1)
            glz.box(wm - 0.03, wm + 0.03, va_f, vb_f, wz0, wz1, "bronze")
            glz.box(wu0 + 0.06, wu1 - 0.06, va_g, vb_g, wz0 + 0.06, wz1 - 0.06, "glass_clear")

        # NE / SE Enclosed Corridor Bridge (u = +8.80 .. +13.35, connecting Commons to Tower!)
        vb0, vb1 = sorted((v_wall, v_tow))
        # Roof & limestone fascia (matches NW/SW entrance link height Z=4.22)
        com.box(U_BRG_W - 0.10, U_BRG_E + 0.10, vb0, vb1, Z_ENT_CL, Z_ENT_RF, "roof")
        com.box(U_BRG_W - 0.14, U_BRG_E + 0.14, vb0, vb1, Z_ENT_RF, Z_ENT_FASCIA, "limestone")
        # West bridge wall facing courtyard: limestone base + glazed corridor windows!
        com.box(U_BRG_W, U_BRG_W + T_EXT, vb0, vb1, 0.00, 1.10, "limestone", {"u0": "limestone", "u1": "gypsum"})
        b_ops = [(vb0 + 1.40, vb0 + 4.90, 1.10, 3.35), (vb0 + 6.40, vb1 - 1.40, 1.10, 3.35)]
        com.wall_v_openings(vb0, vb1, U_BRG_W, U_BRG_W + T_EXT, 1.10, Z_ENT_RF, b_ops, "brick", "gypsum")
        for ov0, ov1, oz0, oz1 in b_ops:
            glz.box(U_BRG_W + 0.08, U_BRG_W + 0.20, ov0, ov0 + 0.06, oz0, oz1, "bronze")
            glz.box(U_BRG_W + 0.08, U_BRG_W + 0.20, ov1 - 0.06, ov1, oz0, oz1, "bronze")
            glz.box(U_BRG_W + 0.08, U_BRG_W + 0.20, ov0, ov1, oz0, oz0 + 0.06, "bronze")
            glz.box(U_BRG_W + 0.08, U_BRG_W + 0.20, ov0, ov1, oz1 - 0.06, oz1, "bronze")
            glz.box(U_BRG_W + 0.13, U_BRG_W + 0.15, ov0 + 0.06, ov1 - 0.06, oz0 + 0.06, oz1 - 0.06, "glass_clear")
        # East bridge wall facing East parking lot: limestone base + brick + 2 windows
        com.box(U_BRG_E - T_EXT, U_BRG_E, vb0, vb1, 0.00, 1.10, "limestone", {"u1": "limestone", "u0": "gypsum"})
        com.wall_v_openings(vb0, vb1, U_BRG_E, U_BRG_E - T_EXT, 1.10, Z_ENT_RF, b_ops, "brick", "gypsum")
        for ov0, ov1, oz0, oz1 in b_ops:
            glz.box(U_BRG_E - 0.20, U_BRG_E - 0.08, ov0, ov0 + 0.06, oz0, oz1, "alum")
            glz.box(U_BRG_E - 0.20, U_BRG_E - 0.08, ov1 - 0.06, ov1, oz0, oz1, "alum")
            glz.box(U_BRG_E - 0.20, U_BRG_E - 0.08, ov0, ov1, oz0, oz0 + 0.06, "alum")
            glz.box(U_BRG_E - 0.20, U_BRG_E - 0.08, ov0, ov1, oz1 - 0.06, oz1, "alum")
            glz.box(U_BRG_E - 0.15, U_BRG_E - 0.13, ov0 + 0.06, ov1 - 0.06, oz0 + 0.06, oz1 - 0.06, "glass_ext")

        # ---- OPEN-AIR INNER COURTYARDS (u = -9.80..+8.80, v = vb0..vb1) ----
        # Clean paved courtyard deck (Z = 0.00..0.15)
        cty.box(U_CTY_W, U_CTY_E, vb0, vb1, 0.00, 0.15, "paver")
        # Raised red-brick landscaped planter island centered in each courtyard (visible in Esri z19!)
        pm_u0, pm_u1 = -4.20, 3.20
        pm_v0, pm_v1 = 0.5 * (vb0 + vb1) - 1.85, 0.5 * (vb0 + vb1) + 1.85
        cty.box(pm_u0, pm_u1, pm_v0, pm_v1, 0.15, 0.62, "brick")
        cty.box(pm_u0 - 0.04, pm_u1 + 0.04, pm_v0 - 0.04, pm_v1 + 0.04, 0.62, 0.69, "limestone")
        cty.box(pm_u0 + 0.22, pm_u1 - 0.22, pm_v0 + 0.22, pm_v1 - 0.22, 0.52, 0.64, "mulch")
        # Two lush smooth-shaded ornamental courtyard trees + boxwood shrubs inside raised planter
        for tu in (-2.0, 1.2):
            _add_lush_tree(cty, tu, 0.5 * (vb0 + vb1), 0.62, trunk_h=1.65, rad=1.28)
        _add_boxwood_hedge(cty, pm_u0 + 0.35, pm_u1 - 0.35, pm_v0 + 0.40, pm_v1 - 0.40, 0.62, 1.02)
        # Wooden-slat courtyard benches flanking planter
        for bu in (-6.8, 5.8):
            bc_v = 0.5 * (vb0 + vb1)
            cty.box(bu - 0.85, bu + 0.85, bc_v - 0.28, bc_v + 0.28, 0.54, 0.60, "walnut")
            cty.box(bu - 0.75, bu - 0.65, bc_v - 0.24, bc_v + 0.24, 0.15, 0.54, "bronze")
            cty.box(bu + 0.65, bu + 0.75, bc_v - 0.24, bc_v + 0.24, 0.15, 0.54, "bronze")

    # =========================================================================
    # D. CENTRAL COMMONS MAIN ROOF & RAISED RIBBED-METAL PENTHOUSE (sv_18, sv_23, Esri z19!)
    # =========================================================================
    com.box(U_COM_WALL_W + 0.20, U_COM_E, V_COM_S + 0.20, V_COM_N - 0.20, Z_COM_CL, Z_COM_RF, "roof")
    # Raised Central Commons Mechanical Penthouse (u = -4.00..+12.80, v = -8.00..+10.00, Z = 5.38..8.22)
    pu0, pu1 = -4.00, 12.80
    pv0, pv1 = -8.00, 10.00
    pt = 0.26
    com.box(pu0, pu1, pv0, pv0 + pt, Z_COM_RF, Z_COM_PENT_TOP - 0.14, "ribbed_metal")
    com.box(pu0, pu1, pv1 - pt, pv1, Z_COM_RF, Z_COM_PENT_TOP - 0.14, "ribbed_metal")
    com.box(pu0, pu0 + pt, pv0 + pt, pv1 - pt, Z_COM_RF, Z_COM_PENT_TOP - 0.14, "ribbed_metal")
    com.box(pu1 - pt, pu1, pv0 + pt, pv1 - pt, Z_COM_RF, Z_COM_PENT_TOP - 0.14, "ribbed_metal")
    com.box(pu0 + pt, pu1 - pt, pv0 + pt, pv1 - pt, Z_COM_PENT_TOP - 0.24, Z_COM_PENT_TOP - 0.12, "roof")
    com.box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv1 + 0.06, Z_COM_PENT_TOP - 0.14, Z_COM_PENT_TOP, "alum")
    # Interior central HVAC chillers/AHUs inside Central Commons rooftop penthouse
    com.box(pu0 + 2.0, pu0 + 7.5, -4.5, 4.5, Z_COM_RF, Z_COM_RF + 2.0, "hvac_metal")
    com.box(pu0 + 9.0, pu1 - 2.0, -4.0, 4.0, Z_COM_RF, Z_COM_RF + 1.8, "hvac_metal")

    # =========================================================================
    # E. STEPPED EAST BRICK SERVICE & COMMONS WINGS (GIS FID 57, sv_11, sv_23, sv_24!)
    # =========================================================================
    # 1. NE Block (Central Laundry Wing: u = 13.35..29.82, v = 9.20..19.38, parapet Z = 5.48)
    com.box(U_COM_E, U_ENE_E, V_ENE_S, V_ENE_N, Z_COM_CL, Z_EAST_PAR - 0.28, "roof")
    # North wall with 3 tall recessed vertical louver/panel bays (exact match to sv_24_E_NT_inner_zoom.jpg!)
    ne_louver_ops = [(16.5, 18.8, 1.05, 4.35), (20.8, 23.1, 1.05, 4.35), (25.1, 27.4, 1.05, 4.35)]
    com.wall_u_openings(U_COM_E, U_ENE_E, V_ENE_N, V_ENE_N - T_EXT, 0.00, 0.85, [], "limestone", "gypsum")
    com.wall_u_openings(U_COM_E, U_ENE_E, V_ENE_N, V_ENE_N - T_EXT, 0.85, Z_EAST_PAR - 0.14, ne_louver_ops, "brick", "gypsum")
    com.box(U_COM_E, U_ENE_E + 0.04, V_ENE_N - T_EXT - 0.02, V_ENE_N + 0.04, Z_EAST_PAR - 0.14, Z_EAST_PAR, "limestone")
    for lu0, lu1, lz0, lz1 in ne_louver_ops:
        com.box(lu0, lu1, V_ENE_N - 0.16, V_ENE_N - 0.08, lz0, lz1, "louver_tan")
        com.box(lu0, lu1, V_ENE_N - T_EXT, V_ENE_N - 0.16, lz0, lz1, "gypsum")
    # East wall of NE Block
    com.wall_v_openings(V_ENE_S, V_ENE_N, U_ENE_E, U_ENE_E - T_EXT, 0.00, 0.85, [], "limestone", "gypsum")
    com.wall_v_openings(V_ENE_S, V_ENE_N, U_ENE_E, U_ENE_E - T_EXT, 0.85, Z_EAST_PAR - 0.14, [], "brick", "gypsum")
    com.box(U_ENE_E - T_EXT, U_ENE_E + 0.04, V_ENE_S, V_ENE_N + 0.04, Z_EAST_PAR - 0.14, Z_EAST_PAR, "limestone")

    # 2. East Mid-North Block (u = 13.35..33.15, v = 3.22..9.20, parapet Z = 5.48)
    com.box(U_COM_E, U_EMN_E, V_EMN_S, V_EMN_N, Z_COM_CL, Z_EAST_PAR - 0.28, "roof")
    com.wall_u_openings(U_ENE_E - T_EXT, U_EMN_E, V_EMN_N, V_EMN_N - T_EXT, 0.00, 0.85, [], "limestone", "gypsum")
    com.wall_u_openings(U_ENE_E - T_EXT, U_EMN_E, V_EMN_N, V_EMN_N - T_EXT, 0.85, Z_EAST_PAR - 0.14, [], "brick", "gypsum")
    com.box(U_ENE_E - T_EXT, U_EMN_E + 0.04, V_EMN_N - T_EXT, V_EMN_N + 0.04, Z_EAST_PAR - 0.14, Z_EAST_PAR, "limestone")
    emn_ops = [(4.4, 5.5, 1.95, 3.65), (6.8, 7.9, 1.95, 3.65)]
    com.wall_v_openings(V_EMN_S, V_EMN_N, U_EMN_E, U_EMN_E - T_EXT, 0.00, 0.85, [], "limestone", "gypsum")
    com.wall_v_openings(V_EMN_S, V_EMN_N, U_EMN_E, U_EMN_E - T_EXT, 0.85, Z_EAST_PAR - 0.14, emn_ops, "brick", "gypsum")
    com.box(U_EMN_E - T_EXT, U_EMN_E + 0.04, V_EMN_S, V_EMN_N + 0.04, Z_EAST_PAR - 0.14, Z_EAST_PAR, "limestone")
    for ov0, ov1, oz0, oz1 in emn_ops:
        glz.box(U_EMN_E - 0.18, U_EMN_E - 0.08, ov0, ov1, oz0, oz0 + 0.06, "alum")
        glz.box(U_EMN_E - 0.18, U_EMN_E - 0.08, ov0, ov1, oz1 - 0.06, oz1, "alum")
        glz.box(U_EMN_E - 0.18, U_EMN_E - 0.08, ov0, ov0 + 0.06, oz0, oz1, "alum")
        glz.box(U_EMN_E - 0.18, U_EMN_E - 0.08, ov1 - 0.06, ov1, oz0, oz1, "alum")
        glz.box(U_EMN_E - 0.14, U_EMN_E - 0.12, ov0 + 0.06, ov1 - 0.06, oz0 + 0.06, oz1 - 0.06, "glass_ext")

    # 3. East Rear Entry Block (u = 13.35..34.42, v = -6.11..3.22, parapet Z = 5.48) + Covered Canopy (sv_23!)
    com.box(U_COM_E, U_ERE_E, V_ERE_S, V_ERE_N, Z_COM_CL, Z_EAST_PAR - 0.28, "roof")
    com.wall_u_openings(U_EMN_E - T_EXT, U_ERE_E, V_ERE_N, V_ERE_N - T_EXT, 0.00, Z_EAST_PAR - 0.14, [], "brick", "gypsum")
    ere_ops = [(-2.6, 0.6, Z_COM_FL, 3.15)]  # Recessed double glazed rear entry doors
    com.wall_v_openings(V_ERE_S, V_ERE_N, U_ERE_E, U_ERE_E - T_EXT, 0.00, 0.75, [], "limestone", "gypsum")
    com.wall_v_openings(V_ERE_S, V_ERE_N, U_ERE_E, U_ERE_E - T_EXT, 0.75, Z_EAST_PAR - 0.14, ere_ops, "brick", "gypsum")
    com.box(U_ERE_E - T_EXT, U_ERE_E + 0.04, V_ERE_S, V_ERE_N + 0.04, Z_EAST_PAR - 0.14, Z_EAST_PAR, "limestone")
    # Recessed double rear entry storefront doors
    glz.box(U_ERE_E - 0.18, U_ERE_E - 0.06, -2.6, 0.6, 3.08, 3.15, "bronze")
    for vm in (-2.6, -1.9, -1.0, -0.1, 0.6):
        glz.box(U_ERE_E - 0.18, U_ERE_E - 0.06, vm - 0.035, vm + 0.035, Z_COM_FL, 3.15, "bronze")
    glz.box(U_ERE_E - 0.14, U_ERE_E - 0.12, -2.56, 0.56, Z_COM_FL + 0.05, 3.08, "glass_clear")
    # Projecting East Rear Entry Flat Canopy + 2 Steel Columns + Exterior Concrete Steps (sv_23!)
    com.box(U_ERE_E - 0.05, U_ERE_E + 3.20, -4.40, 2.40, 3.30, 3.62, "limestone")
    com.box(U_ERE_E, U_ERE_E + 3.15, -4.35, 2.35, 3.24, 3.30, "bronze")
    for vc_p in (-4.10, 2.10):
        com.box(U_ERE_E + 2.85, U_ERE_E + 3.05, vc_p - 0.10, vc_p + 0.10, 0.00, 3.30, "bronze")
    # Concrete terrace pad & 5 rear steps
    com.box(U_ERE_E, U_ERE_E + 3.40, -5.80, 3.20, 0.00, Z_COM_FL, "paver")
    for s in range(5):
        com.box(U_ERE_E + 3.40 + s * 0.34, U_ERE_E + 3.40 + (s + 1) * 0.34, -3.20, 1.20, 0.00, Z_COM_FL - (s + 1) * 0.15, "paver")
    # Low red-brick courtyard perimeter screen wall & bike racks on East side (sv_11, sv_23!)
    com.box(U_ERE_E + 4.80, U_ERE_E + 5.14, -5.60, 13.50, 0.00, 1.38, "brick")
    com.box(U_ERE_E + 4.76, U_ERE_E + 5.18, -5.64, 13.54, 1.38, 1.48, "limestone")
    # Bike rack loops along NE apron
    for bi in range(8):
        bu = 20.5 + bi * 1.15
        com.box(bu - 0.03, bu + 0.03, 20.2, 21.1, 0.00, 0.72, "steel_frame")

    # 4. SE Loading & Mechanical Wing (u = 13.35..37.38, v = -19.40..-6.11, parapet Z = 4.78, sv_23!)
    com.box(U_COM_E, U_ESE_E, V_ESE_S, V_ESE_N, Z_ESE_PAR - 0.50, Z_ESE_PAR - 0.24, "roof")
    # North step wall
    com.wall_u_openings(U_ERE_E - T_EXT, U_ESE_E, V_ESE_N, V_ESE_N - T_EXT, 0.00, Z_ESE_PAR - 0.14, [], "brick", "gypsum")
    com.box(U_ERE_E - T_EXT, U_ESE_E + 0.04, V_ESE_N - T_EXT, V_ESE_N + 0.04, Z_ESE_PAR - 0.14, Z_ESE_PAR, "limestone")
    # South wall
    com.wall_u_openings(U_COM_E, U_ESE_E, V_ESE_S, V_ESE_S + T_EXT, 0.00, 0.85, [], "limestone", "gypsum")
    com.wall_u_openings(U_COM_E, U_ESE_E, V_ESE_S, V_ESE_S + T_EXT, 0.85, Z_ESE_PAR - 0.14, [], "brick", "gypsum")
    com.box(U_COM_E, U_ESE_E + 0.04, V_ESE_S - 0.04, V_ESE_S + T_EXT, Z_ESE_PAR - 0.14, Z_ESE_PAR, "limestone")
    # East wall with recessed sectional overhead service garage door + paired small utility windows (sv_23!)
    ese_ops = [(-17.4, -16.2, 1.90, 3.20), (-15.0, -13.8, 1.90, 3.20), (-11.8, -8.4, 0.00, 3.25)]
    com.wall_v_openings(V_ESE_S, V_ESE_N, U_ESE_E, U_ESE_E - T_EXT, 0.00, 0.85, [(-11.8, -8.4, 0.00, 0.85)], "limestone", "gypsum")
    com.wall_v_openings(V_ESE_S, V_ESE_N, U_ESE_E, U_ESE_E - T_EXT, 0.85, Z_ESE_PAR - 0.14, ese_ops, "brick", "gypsum")
    com.box(U_ESE_E - T_EXT, U_ESE_E + 0.04, V_ESE_S - 0.04, V_ESE_N + 0.04, Z_ESE_PAR - 0.14, Z_ESE_PAR, "limestone")
    # Overhead sectional garage door with horizontal ribs
    for k in range(6):
        z0 = k * 0.54
        com.box(U_ESE_E - 0.24, U_ESE_E - 0.12, -11.78, -8.42, z0 + 0.01, z0 + 0.52, "hvac_metal")
    # Paired SE utility windows
    for ov0, ov1 in [(-17.4, -16.2), (-15.0, -13.8)]:
        glz.box(U_ESE_E - 0.18, U_ESE_E - 0.08, ov0, ov1, 1.90, 1.96, "alum")
        glz.box(U_ESE_E - 0.18, U_ESE_E - 0.08, ov0, ov1, 3.14, 3.20, "alum")
        glz.box(U_ESE_E - 0.18, U_ESE_E - 0.08, ov0, ov0 + 0.06, 1.90, 3.20, "alum")
        glz.box(U_ESE_E - 0.18, U_ESE_E - 0.08, ov1 - 0.06, ov1, 1.90, 3.20, "alum")
        glz.box(U_ESE_E - 0.14, U_ESE_E - 0.12, ov0 + 0.06, ov1 - 0.06, 1.96, 3.14, "glass_ext")

    com.finalize(coll, root)
    glz.finalize(coll, root)
    cty.finalize(coll, root)

    # =========================================================================
    # F. 3D BRUSHED-ALUMINUM "MCCUTCHEON HALL" SIGNAGE ON BOTH WEST TOWER ENDS!
    #    (Verified on inner brick half above limestone band in Purdue hero, sv_01, sv_03, sv_25, sv_26!)
    # =========================================================================
    _add_3d_text_sign("MCCUTCHEON HALL", U_T0 - 0.02, V_NT0 + 3.10, 3.65, 0.34, "-U", mats["sign_metal"], coll, root, "MCUT_Sign_NorthTower_West")
    _add_3d_text_sign("MCCUTCHEON HALL", U_T0 - 0.02, V_ST1 - 3.10, 3.65, 0.34, "-U", mats["sign_metal"], coll, root, "MCUT_Sign_SouthTower_West")


# =============================================================================
# 7. COMPLETE CENTRAL COMMONS INTERIOR (ARCHITECTURE + FURNISHINGS)
# =============================================================================
def _add_chair_4leg(mb: MeshBuilder, uc: float, vc: float, z0: float, seat_mat: str, facing: str = "+U"):
    """Realistic 4-leg dining/study chair grounded strictly at z0."""
    w, d, sh, bh = 0.44, 0.44, 0.45, 0.84
    r = 0.022
    for du in (-w * 0.44, w * 0.44):
        for dv in (-d * 0.44, d * 0.44):
            mb.box(uc + du - r, uc + du + r, vc + dv - r, vc + dv + r, z0, z0 + sh, "walnut")
    mb.box(uc - w * 0.5, uc + w * 0.5, vc - d * 0.5, vc + d * 0.5, z0 + sh, z0 + sh + 0.05, seat_mat)
    if facing == "+U":
        mb.box(uc - w * 0.5, uc - w * 0.40, vc - d * 0.5, vc + d * 0.5, z0 + sh + 0.05, z0 + bh, seat_mat)
    elif facing == "-U":
        mb.box(uc + w * 0.40, uc + w * 0.5, vc - d * 0.5, vc + d * 0.5, z0 + sh + 0.05, z0 + bh, seat_mat)
    elif facing == "+V":
        mb.box(uc - w * 0.5, uc + w * 0.5, vc - d * 0.5, vc - d * 0.40, z0 + sh + 0.05, z0 + bh, seat_mat)
    else:
        mb.box(uc - w * 0.5, uc + w * 0.5, vc + d * 0.40, vc + d * 0.5, z0 + sh + 0.05, z0 + bh, seat_mat)


def _add_sofa(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
              mat_key: str, back_side: str = "u0"):
    """Mid-century modernist upholstered sofa with walnut legs, cushions, armrests & backrest."""
    # Short walnut legs (z0 .. z0 + 0.14)
    for lu in (u0 + 0.10, u1 - 0.10):
        for lv in (v0 + 0.10, v1 - 0.10):
            mb.box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0, z0 + 0.14, "walnut")
    # Base plinth & seat cushion (z0+0.14 .. z0+0.44)
    mb.box(u0, u1, v0, v1, z0 + 0.14, z0 + 0.24, "walnut")
    mb.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.24, z0 + 0.44, mat_key)
    # Backrest & side armrests (z0+0.44 .. z0+0.82)
    if back_side == "u0":
        mb.box(u0, u0 + 0.20, v0, v1, z0 + 0.24, z0 + 0.82, mat_key)
        mb.box(u0, u1, v0, v0 + 0.16, z0 + 0.24, z0 + 0.64, mat_key)
        mb.box(u0, u1, v1 - 0.16, v1, z0 + 0.24, z0 + 0.64, mat_key)
    elif back_side == "u1":
        mb.box(u1 - 0.20, u1, v0, v1, z0 + 0.24, z0 + 0.82, mat_key)
        mb.box(u0, u1, v0, v0 + 0.16, z0 + 0.24, z0 + 0.64, mat_key)
        mb.box(u0, u1, v1 - 0.16, v1, z0 + 0.24, z0 + 0.64, mat_key)
    elif back_side == "v0":
        mb.box(u0, u1, v0, v0 + 0.20, z0 + 0.24, z0 + 0.82, mat_key)
        mb.box(u0, u0 + 0.16, v0, v1, z0 + 0.24, z0 + 0.64, mat_key)
        mb.box(u1 - 0.16, u1, v0, v1, z0 + 0.24, z0 + 0.64, mat_key)
    else:
        mb.box(u0, u1, v1 - 0.20, v1, z0 + 0.24, z0 + 0.82, mat_key)
        mb.box(u0, u0 + 0.16, v0, v1, z0 + 0.24, z0 + 0.64, mat_key)
        mb.box(u1 - 0.16, u1, v0, v1, z0 + 0.24, z0 + 0.64, mat_key)


def _add_table(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, h: float,
               top_mat: str = "walnut", leg_mat: str = "bronze"):
    mb.box(u0, u1, v0, v1, z0 + h - 0.05, z0 + h, top_mat)
    for lu in (u0 + 0.08, u1 - 0.08):
        for lv in (v0 + 0.08, v1 - 0.08):
            mb.box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0, z0 + h - 0.05, leg_mat)


def _add_partition_u(mb: MeshBuilder, u0: float, u1: float, vc: float, z0: float, z1: float,
                     doors: list = None, mat_wall: str = "gypsum"):
    """Interior partition along U with continuous rubber cove base (zero gaps!) and door frames."""
    v0, v1 = vc - T_INT * 0.5, vc + T_INT * 0.5
    ops = [(da, db, z0, z0 + 2.18) for (da, db) in (doors or [])]
    mb.wall_u_openings(u0, u1, v0, v1, z0, z1, ops, mat_wall, mat_wall)
    # Continuous baseboard along both sides outside door openings
    cur = u0
    for da, db in sorted(doors or []):
        if da > cur + 0.01:
            mb.box(cur, da, v0 - 0.015, v0, z0, z0 + 0.11, "cove_base")
            mb.box(cur, da, v1, v1 + 0.015, z0, z0 + 0.11, "cove_base")
        # Door frame jambs & header
        mb.box(da, da + 0.05, v0 - 0.01, v1 + 0.01, z0, z0 + 2.18, "bronze")
        mb.box(db - 0.05, db, v0 - 0.01, v1 + 0.01, z0, z0 + 2.18, "bronze")
        mb.box(da, db, v0 - 0.01, v1 + 0.01, z0 + 2.13, z0 + 2.18, "bronze")
        cur = db
    if u1 > cur + 0.01:
        mb.box(cur, u1, v0 - 0.015, v0, z0, z0 + 0.11, "cove_base")
        mb.box(cur, u1, v1, v1 + 0.015, z0, z0 + 0.11, "cove_base")


def _add_partition_v(mb: MeshBuilder, v0: float, v1: float, uc: float, z0: float, z1: float,
                     doors: list = None, mat_wall: str = "gypsum"):
    """Interior partition along V with continuous rubber cove base and door frames."""
    u0, u1 = uc - T_INT * 0.5, uc + T_INT * 0.5
    ops = [(da, db, z0, z0 + 2.18) for (da, db) in (doors or [])]
    mb.wall_v_openings(v0, v1, u0, u1, z0, z1, ops, mat_wall, mat_wall)
    cur = v0
    for da, db in sorted(doors or []):
        if da > cur + 0.01:
            mb.box(u0 - 0.015, u0, cur, da, z0, z0 + 0.11, "cove_base")
            mb.box(u1, u1 + 0.015, cur, da, z0, z0 + 0.11, "cove_base")
        mb.box(u0 - 0.01, u1 + 0.01, da, da + 0.05, z0, z0 + 2.18, "bronze")
        mb.box(u0 - 0.01, u1 + 0.01, db - 0.05, db, z0, z0 + 2.18, "bronze")
        mb.box(u0 - 0.01, u1 + 0.01, da, db, z0 + 2.13, z0 + 2.18, "bronze")
        cur = db
    if v1 > cur + 0.01:
        mb.box(u0 - 0.015, u0, cur, v1, z0, z0 + 0.11, "cove_base")
        mb.box(u1, u1 + 0.015, cur, v1, z0, z0 + 0.11, "cove_base")


def build_commons_interior(mats: dict, coll, root):
    arch = MeshBuilder("MCUT_Commons_Interior_Architecture", mats)
    furn = MeshBuilder("MCUT_Commons_Interior_Furnishings", mats)
    zf = Z_COM_FL      # 0.75 m
    zc = Z_COM_CL      # 5.15 m

    # ---- 1. CONTINUOUS FLOOR SLABS (ZERO THRESHOLD GAPS ANYWHERE!) ----
    # Main Commons Lounge & Core slab (u = -23.70..+13.35, v = -19.20..+19.20)
    # West Gallery Lounge floor: Terrazzo circulation + Carpet lounge zones
    arch.box(U_COM_WALL_W + 0.12, U_COM_E, V_COM_S + 0.22, V_COM_N - 0.22, 0.00, zf, "terrazzo")
    # Recessed lounge carpet pads (flush at zf..zf+0.012, clear of door sweeps)
    arch.box(-22.4, -7.2, -17.8, -6.4, zf, zf + 0.012, "carpet")   # South Rec Room carpet
    arch.box(-22.4, -7.2,  -5.6,  5.6, zf, zf + 0.012, "carpet")   # Center Social Lounge carpet
    arch.box(-22.4, -7.2,   6.4, 17.8, zf, zf + 0.012, "carpet")   # North Piano & Study Lounge carpet
    arch.box(-4.8,   5.2,   7.2, 18.4, zf, zf + 0.012, "carpet")   # Purdue IT Computer Lab carpet
    arch.box(-4.8,   5.2, -18.4, -7.2, zf, zf + 0.012, "carpet")   # Group Study & REC Office carpet

    # NW & SW Entrance Pavilion continuous terrazzo slabs + smooth transition steps into Towers (Z=0.75 -> 0.15)
    for is_n, v_a, v_b in [(True, V_COM_N - 0.50, V_NT0 + 0.35), (False, V_ST1 - 0.35, V_COM_S + 0.50)]:
        # Main vestibule slab extending continuously across portal threshold (zero dark seam!)
        v_step_start = (V_NT0 - 1.50) if is_n else (V_ST1 + 1.50)
        if is_n:
            arch.box(U_ENT_W + 0.05, U_ENT_E - 0.02, v_a, v_step_start, 0.70, zf + 0.002, "terrazzo")
            arch.box(U_ENT_W + 0.05, U_ENT_E - 0.02, V_COM_N, v_step_start, 0.00, 0.70, "terrazzo")
            # 4 interior terrazzo steps descending into North Tower Floor 1 (Z=0.75 -> 0.15)
            for s in range(4):
                arch.box(U_ENT_W + 0.35, U_ENT_E - 0.35, v_step_start + s * 0.36, v_step_start + (s + 1) * 0.36,
                         0.00, zf - (s + 1) * 0.15, "terrazzo")
            # Continuous threshold slab across tower wall opening into tower corridor
            arch.box(U_ENT_W + 0.35, U_ENT_E - 0.35, V_NT0 - 0.10, V_NT0 + 0.60, 0.00, Z_T_BASE_FL, "terrazzo")
        else:
            arch.box(U_ENT_W + 0.05, U_ENT_E - 0.02, v_step_start, v_b, 0.70, zf + 0.002, "terrazzo")
            arch.box(U_ENT_W + 0.05, U_ENT_E - 0.02, v_step_start, V_COM_S, 0.00, 0.70, "terrazzo")
            for s in range(4):
                arch.box(U_ENT_W + 0.35, U_ENT_E - 0.35, v_step_start - (s + 1) * 0.36, v_step_start - s * 0.36,
                         0.00, zf - (s + 1) * 0.15, "terrazzo")
            arch.box(U_ENT_W + 0.35, U_ENT_E - 0.35, V_ST1 - 0.60, V_ST1 + 0.10, 0.00, Z_T_BASE_FL, "terrazzo")
        # Acoustic ceiling in entrance pavilion + recessed LED troffers
        arch.box(U_ENT_W + 0.35, U_ENT_E - 0.10, v_a, v_b, Z_ENT_CL - 0.06, Z_ENT_CL, "ceiling")
        for lu in (-16.5, -12.5):
            for lv in (v_a + 3.0, v_b - 3.0):
                arch.box(lu - 0.55, lu + 0.55, lv - 0.28, lv + 0.28, Z_ENT_CL - 0.08, Z_ENT_CL - 0.055, "led_warm")

    # NE & SE Corridor Bridge continuous terrazzo slabs + transition steps
    for is_n, v_a, v_b in [(True, V_COM_N - 0.25, V_NT0 + 0.35), (False, V_ST1 - 0.35, V_COM_S + 0.25)]:
        v_s = (V_NT0 - 1.50) if is_n else (V_ST1 + 1.50)
        if is_n:
            arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, v_a, v_s, 0.00, zf, "terrazzo")
            for s in range(4):
                arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, v_s + s * 0.36, v_s + (s + 1) * 0.36, 0.00, zf - (s + 1) * 0.15, "terrazzo")
            arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, V_NT0 - 0.10, V_NT0 + 0.60, 0.00, Z_T_BASE_FL, "terrazzo")
        else:
            arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, v_s, v_b, 0.00, zf, "terrazzo")
            for s in range(4):
                arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, v_s - (s + 1) * 0.36, v_s - s * 0.36, 0.00, zf - (s + 1) * 0.15, "terrazzo")
            arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, V_ST1 - 0.60, V_ST1 + 0.10, 0.00, Z_T_BASE_FL, "terrazzo")
        arch.box(U_BRG_W + 0.28, U_BRG_E - 0.28, v_a, v_b, Z_ENT_CL - 0.06, Z_ENT_CL, "ceiling")
        for lv in (v_a + 3.0, v_b - 3.0):
            arch.box(10.6, 11.6, lv - 0.25, lv + 0.25, Z_ENT_CL - 0.08, Z_ENT_CL - 0.055, "led_warm")

    # East Service Wings continuous floors (Laundry VCT, Rear Entry Terrazzo, Restroom Tile, SE Loading Concrete)
    arch.box(U_COM_E - 0.10, U_ENE_E - 0.25, V_ENE_S, V_ENE_N - 0.25, 0.00, zf, "vct")
    arch.box(U_COM_E - 0.10, U_EMN_E - 0.25, V_EMN_S, V_EMN_N, 0.00, zf, "tile")
    arch.box(U_COM_E - 0.10, U_ERE_E - 0.10, V_ERE_S, V_ERE_N, 0.00, zf, "terrazzo")
    arch.box(U_COM_E - 0.10, U_ESE_E - 0.25, V_ESE_S + 0.25, V_ESE_N, 0.00, zf, "paver")

    # Acoustic ceilings + recessed LED troffers throughout Main Commons & East Wings
    arch.box(U_COM_WALL_W + 0.28, U_COM_E, V_COM_S + 0.28, V_COM_N - 0.28, zc - 0.08, zc, "ceiling")
    arch.box(U_COM_E, U_ENE_E - 0.28, V_ENE_S, V_ENE_N - 0.28, zc - 0.08, zc, "ceiling")
    arch.box(U_COM_E, U_EMN_E - 0.28, V_EMN_S, V_EMN_N, zc - 0.08, zc, "ceiling")
    arch.box(U_COM_E, U_ERE_E - 0.28, V_ERE_S, V_ERE_N, zc - 0.08, zc, "ceiling")
    arch.box(U_COM_E, U_ESE_E - 0.28, V_ESE_S + 0.28, V_ESE_N, 4.15, 4.23, "ceiling")

    # Structural square columns inside Grand Lounge & Commons (clean regular grid!)
    for cu in (-15.0, -6.2, 6.2):
        for cv in (-12.0, -6.0, 0.0, 6.0, 12.0):
            arch.box(cu - 0.24, cu + 0.24, cv - 0.24, cv + 0.24, zf, zc, "gypsum_accent")
            arch.box(cu - 0.26, cu + 0.26, cv - 0.26, cv + 0.26, zf, zf + 0.11, "cove_base")

    # Architectural recessed LED troffers across main commons ceiling
    for lu in (-20.0, -11.5, -1.5, 9.5, 21.0):
        for lv in (-14.5, -8.5, -2.5, 2.5, 8.5, 14.5):
            if lu > 13.5 and lv < -6.0:
                continue
            if lu > 29.0 and lv > 9.0:
                continue
            arch.box(lu - 0.60, lu + 0.60, lv - 0.28, lv + 0.28, zc - 0.10, zc - 0.075, "led_warm")

    # ---- 2. INTERIOR PARTITIONS (CLEAN T-JUNCTIONS, ZERO GAPS, CONTINUOUS COVE BASE!) ----
    # Open wide portal between NW Entrance Pavilion and Grand Commons (v = V_COM_N)
    # Wait: exterior wall already sits along V_COM_N from U_ENT_W..U_COM_E — let's make sure NW & SW lobbies connect cleanly!
    # Cut/bridge interior portals: actually in section C above, wall_u_openings ran from U_ENT_W to U_COM_E along V_COM_N & V_COM_S;
    # Wait — let's check! Between U_ENT_W (-19.07) and U_ENT_E (-9.80), the NW & SW Entrance Pavilions join the Main Commons!
    # We MUST have open portals through V_COM_N & V_COM_S at U_ENT_W..U_ENT_E and U_BRG_W..U_BRG_E!
    # Let's check: in build_exterior_commons() above, c_ops only opened U_CTY_W..U_CTY_E, NOT U_ENT_W..U_ENT_E or U_BRG_W..U_BRG_E!
    # GREAT CATCH! We will add those exact portal openings in build_exterior_commons() right after appending!

    # Interior room partitions separating Central Core rooms (u = -5.5..+6.0) from West Grand Lounge and East Spine Corridor (u = +6.0..+13.35)
    # West face of core rooms (u = -5.50) with wide open doors into Computer Lab, Kitchenette, Group Study
    _add_partition_v(arch, -19.10, 19.10, -5.50, zf, zc, doors=[(-13.8, -12.0), (-1.2, 1.2), (11.8, 13.6)])
    # East face of core rooms (u = +5.80) opening onto East N-S Spine Corridor (u = +5.80..+13.0)
    _add_partition_v(arch, -19.10, 19.10, 5.80, zf, zc, doors=[(-14.0, -12.4), (-1.0, 1.0), (12.0, 13.6)])
    # Cross walls dividing Core into: North = Purdue IT Computer Lab (v = +6.6..+19.1),
    # Center = Student Kitchenette & Café (v = -6.6..+6.6), South = Group Study & Hall Offices (v = -19.1..-6.6)
    _add_partition_u(arch, -5.50, 5.80, 6.60, zf, zc, doors=[])
    _add_partition_u(arch, -5.50, 5.80, -6.60, zf, zc, doors=[])
    # Divide South Core into Group Study (v = -13.2..-6.6) and Hall Staff / Mailroom Office (v = -19.1..-13.2)
    _add_partition_u(arch, -5.50, 5.80, -13.20, zf, zc, doors=[(1.0, 2.0)])

    # East Service Wings partitions along u = +13.35 (separating Spine Corridor from Laundry, Restrooms, Rear Vestibule, Loading)
    _add_partition_v(arch, -19.10, 19.10, 13.35, zf, zc, doors=[(-14.5, -12.8), (-2.2, 0.2), (5.0, 6.2), (13.2, 15.0)])
    _add_partition_u(arch, 13.35, U_ENE_E - 0.30, 9.20, zf, zc, doors=[])
    _add_partition_u(arch, 13.35, U_EMN_E - 0.30, 3.22, zf, zc, doors=[])
    _add_partition_u(arch, 13.35, U_ERE_E - 0.30, -6.11, zf, 4.15, doors=[(18.0, 19.8)])
    # Restroom divider (Men's / Women's in Mid-North East block v = 3.22..9.20)
    _add_partition_v(arch, 3.22, 9.20, 23.20, zf, zc, doors=[])

    # ---- 3. NW MAIN LOBBY FRONT DESK & SW WELCOME LOUNGE FURNISHINGS ----
    # NW Front Desk / Reception Counter (positioned cleanly on south-east side of NW Lobby, u=-14.2..-10.6, v=+21.2..+24.6)
    furn.box(-14.2, -10.6, 21.2, 22.0, zf, zf + 1.08, "walnut")
    furn.box(-14.3, -10.5, 21.1, 22.1, zf + 1.08, zf + 1.14, "quartz")
    furn.box(-11.4, -10.6, 22.0, 24.6, zf, zf + 1.08, "walnut")
    furn.box(-11.5, -10.5, 22.0, 24.7, zf + 1.08, zf + 1.14, "quartz")
    # Slatted honey-oak accent backdrop behind front desk (flush against east wall/counter return)
    furn.box(-14.1, -10.7, 20.1, 20.28, zf, zf + 2.85, "oak")
    # Backlit dark plaque + Purdue gold trim mounted flush on oak backdrop
    furn.box(-13.6, -11.2, 20.28, 20.34, zf + 1.75, zf + 2.35, "bronze")
    furn.box(-13.55, -11.25, 20.34, 20.37, zf + 1.80, zf + 2.30, "purdue_gold")
    # Dual front desk reception monitors (black bezel + glowing screen) + desk chairs
    for mu in (-13.2, -12.0):
        furn.box(mu - 0.26, mu + 0.26, 21.54, 21.61, zf + 1.24, zf + 1.58, "black_plastic")
        furn.box(mu - 0.23, mu + 0.23, 21.53, 21.55, zf + 1.27, zf + 1.55, "screen_dark")
        furn.box(mu - 0.04, mu + 0.04, 21.55, 21.61, zf + 1.14, zf + 1.24, "black_plastic")
        _add_chair_4leg(furn, mu, 20.85, zf, "sofa_charcoal", "+V")
    # Crisp 3D extruded "MCCUTCHEON HALL" dark-bronze lettering mounted flush on the gold plaque!
    _add_3d_text_sign("MCCUTCHEON HALL", -12.40, 20.38, zf + 2.08, 0.19, "+V", mats["bronze"], coll, root, "MCUT_Sign_FrontDesk_Title")
    _add_3d_text_sign("FRONT DESK  •  EST. 1963", -12.40, 20.38, zf + 1.88, 0.09, "+V", mats["bronze"], coll, root, "MCUT_Sign_FrontDesk_Sub")
    # Package/mail cubby unit against NW pier
    furn.box(-18.55, -17.95, 20.0, 21.6, zf, zf + 2.05, "oak")
    # SW Welcome Lounge seating cluster (u = -14.8..-10.8, v = -27.5..-22.0)
    furn.box(-14.8, -11.2, -26.8, -23.0, zf, zf + 0.015, "rug")
    _add_sofa(furn, -14.5, -13.6, -26.2, -23.6, zf, "sofa_charcoal", "u0")
    _add_table(furn, -13.2, -12.4, -25.6, -24.2, zf, 0.44, "walnut")
    _add_sofa(furn, -12.1, -11.3, -26.1, -25.2, zf, "sofa_gold", "u1")
    _add_sofa(furn, -12.1, -11.3, -24.6, -23.7, zf, "sofa_gold", "u1")

    # ---- 4. GRAND WEST SOLAR-SCREEN LOUNGE (3 RICH ZONES!) ----
    # Zone 1 (NORTH, v = +6.4..+17.8): Piano & Quiet Study Lounge
    # Detailed Ebony Baby Grand Piano (official Purdue amenity!) at u = -11.5..-9.4, v = +14.8..+16.6
    furn.box(-11.4, -9.5, 15.0, 16.4, zf + 0.68, zf + 0.96, "piano_black")  # piano rim body
    furn.box(-11.4, -10.8, 15.0, 16.4, zf + 0.66, zf + 0.78, "linen")       # white keyboard keys
    for ki in range(10):
        kv = 15.10 + ki * 0.125
        furn.box(-11.20, -10.82, kv, kv + 0.05, zf + 0.78, zf + 0.81, "piano_black")  # black sharp keys
    furn.box(-10.82, -10.74, 15.15, 16.25, zf + 0.96, zf + 1.22, "piano_black")       # music rack
    furn.box(-10.84, -10.82, 15.40, 16.00, zf + 1.00, zf + 1.20, "linen")             # sheet music
    furn.box(-10.72, -9.55, 15.05, 16.35, zf + 0.96, zf + 1.01, "piano_black")        # closed lid
    # 3 legs + central pedal lyre with 3 brass pedals
    for (lu, lv) in [(-11.25, 15.15), (-11.25, 16.25), (-9.70, 15.70)]:
        furn.box(lu - 0.05, lu + 0.05, lv - 0.05, lv + 0.05, zf, zf + 0.68, "piano_black")
    furn.box(-10.75, -10.65, 15.52, 15.88, zf + 0.06, zf + 0.68, "piano_black")
    for pv_p in (15.58, 15.70, 15.82):
        furn.box(-10.90, -10.65, pv_p - 0.02, pv_p + 0.02, zf + 0.06, zf + 0.10, "purdue_gold")
    # Piano bench grounded at zf
    _add_table(furn, -12.2, -11.75, 15.3, 16.1, zf, 0.48, "piano_black", "piano_black")
    # 4 Collaborative Study Tables with 4-leg chairs & table lamps
    for (tu, tv) in [(-20.0, 15.0), (-20.0, 10.2), (-12.0, 10.2), (-8.6, 12.6)]:
        _add_table(furn, tu - 1.20, tu + 1.20, tv - 0.65, tv + 0.65, zf, 0.75, "oak")
        # Brass-gold study lamp on table
        furn.cyl(tu, tv, zf + 0.75, zf + 1.15, 0.025, "purdue_gold", 8)
        furn.cyl(tu, tv, zf + 1.10, zf + 1.28, 0.14, "led_warm", 12)
        for cu in (tu - 0.65, tu + 0.65):
            _add_chair_4leg(furn, cu, tv - 0.92, zf, "sofa_charcoal", "+V")
            _add_chair_4leg(furn, cu, tv + 0.92, zf, "sofa_charcoal", "-V")
    # Built-in bookshelves flush along East partition wall (u = -5.65..-6.05)
    for bv in (8.0, 16.0):
        furn.box(-6.05, -5.58, bv - 1.20, bv + 1.20, zf, zf + 2.10, "oak")

    # Zone 2 (CENTER, v = -5.6..+5.6): Grand Mid-Century Social & Media Lounge
    # Two symmetrical lounge groupings on Purdue Old Gold area rugs
    for vc_l in (-2.8, 2.8):
        furn.box(-21.2, -15.6, vc_l - 2.1, vc_l + 2.1, zf + 0.012, zf + 0.024, "rug")
        _add_sofa(furn, -20.8, -19.9, vc_l - 1.5, vc_l + 1.5, zf + 0.024, "sofa_charcoal", "u0")
        _add_sofa(furn, -19.5, -16.6, vc_l - 1.9, vc_l - 1.05, zf + 0.024, "sofa_gold", "v0")
        _add_table(furn, -19.1, -17.3, vc_l - 0.45, vc_l + 0.55, zf + 0.024, 0.42, "walnut")
        _add_sofa(furn, -16.8, -16.0, vc_l + 0.6, vc_l + 1.5, zf + 0.024, "sofa_charcoal", "u1")
    # Media console & 75" flat-screen TV flush-mounted on central divider pier (u = -5.60)
    furn.box(-6.20, -5.58, -5.0, -2.0, zf, zf + 0.62, "walnut")
    furn.box(-5.68, -5.58, -4.45, -2.55, zf + 1.15, zf + 2.25, "black_plastic")
    furn.box(-5.70, -5.67, -4.40, -2.60, zf + 1.20, zf + 2.20, "screen_dark")
    # Second media lounge cluster facing TV
    furn.box(-13.2, -8.2, -4.8, 4.8, zf + 0.012, zf + 0.024, "rug")
    _add_sofa(furn, -12.6, -11.7, -4.2, -1.0, zf + 0.024, "sofa_charcoal", "u0")
    _add_sofa(furn, -12.6, -11.7,  1.0,  4.2, zf + 0.024, "sofa_charcoal", "u0")
    _add_table(furn, -10.8, -9.6, -3.4, -1.8, zf + 0.024, 0.44, "walnut")
    _add_table(furn, -10.8, -9.6,  1.8,  3.4, zf + 0.024, 0.44, "walnut")
    # Potted indoor architectural ficus plants in ceramic planters near solar screen
    for pv_p in (-5.8, 0.0, 5.8):
        _add_potted_plant(furn, -22.5, pv_p, zf)

    # Zone 3 (SOUTH, v = -17.8..-6.4): Official Recreation & Game Room (Billiards, Ping-Pong, Foosball!)
    # 2 Full-size Billiards / Pool Tables (2.60 m x 1.45 m)
    for (pu, pv) in [(-19.5, -10.2), (-19.5, -14.8)]:
        furn.box(pu - 1.32, pu + 1.32, pv - 0.74, pv + 0.74, zf + 0.68, zf + 0.82, "walnut")
        furn.box(pu - 1.18, pu + 1.18, pv - 0.60, pv + 0.60, zf + 0.80, zf + 0.83, "felt_green")
        for lu in (pu - 1.05, pu + 1.05):
            for lv in (pv - 0.52, pv + 0.52):
                furn.box(lu - 0.08, lu + 0.08, lv - 0.08, lv + 0.08, zf, zf + 0.68, "walnut")
        # Suspended billiard pendant light bar with ceiling rods (ZERO floating fixtures!)
        furn.box(pu - 0.70, pu + 0.70, pv - 0.14, pv + 0.14, zf + 2.15, zf + 2.30, "purdue_gold")
        furn.box(pu - 0.65, pu + 0.65, pv - 0.10, pv + 0.10, zf + 2.13, zf + 2.15, "led_warm")
        furn.cyl(pu - 0.50, pv, zf + 2.30, zc, 0.018, "bronze", 8)
        furn.cyl(pu + 0.50, pv, zf + 2.30, zc, 0.018, "bronze", 8)
    # 2 Official Ping-Pong / Table Tennis Tables (2.74 m x 1.52 m)
    for (pu, pv) in [(-11.4, -10.2), (-11.4, -14.8)]:
        furn.box(pu - 1.37, pu + 1.37, pv - 0.76, pv + 0.76, zf + 0.72, zf + 0.76, "pingpong_blue")
        furn.box(pu - 0.015, pu + 0.015, pv - 0.80, pv + 0.80, zf + 0.76, zf + 0.91, "alum_white")  # net
        for lu in (pu - 1.00, pu + 1.00):
            for lv in (pv - 0.55, pv + 0.55):
                furn.box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, zf, zf + 0.72, "black_plastic")
    # Foosball table at u = -8.0, v = -8.2
    furn.box(-8.75, -7.25, -8.60, -7.80, zf + 0.68, zf + 0.88, "walnut")
    furn.box(-8.62, -7.38, -8.50, -7.90, zf + 0.84, zf + 0.89, "felt_green")
    for lu in (-8.60, -7.40):
        for lv in (-8.52, -7.88):
            furn.box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, zf, zf + 0.68, "black_plastic")
    # High-top pub tables & stools along south wall
    for pu in (-16.0, -11.0):
        furn.cyl(pu, -17.6, zf, zf + 1.02, 0.05, "bronze", 10)
        furn.cyl(pu, -17.6, zf + 1.02, zf + 1.06, 0.42, "walnut", 16)
        for du in (-0.65, 0.65):
            furn.cyl(pu + du, -17.6, zf, zf + 0.72, 0.03, "bronze", 8)
            furn.cyl(pu + du, -17.6, zf + 0.72, zf + 0.76, 0.19, "sofa_charcoal", 12)

    # ---- 5. PURDUE IT COMPUTER LAB (u = -5.4..+5.7, v = +6.7..+19.0) ----
    for row_v in (9.2, 13.0, 16.4):
        _add_table(furn, -4.0, 3.6, row_v - 0.42, row_v + 0.42, zf, 0.74, "oak")
        for wu in (-3.2, -1.4, 0.4, 2.2):
            # Monitor with crisp black bezel + glowing screen facing chair (-V), stand, keyboard, mouse & chair
            furn.box(wu - 0.27, wu + 0.27, row_v + 0.14, row_v + 0.19, zf + 0.84, zf + 1.18, "black_plastic")
            furn.box(wu - 0.24, wu + 0.24, row_v + 0.125, row_v + 0.142, zf + 0.87, zf + 1.15, "screen_dark")
            furn.box(wu - 0.04, wu + 0.04, row_v + 0.14, row_v + 0.19, zf + 0.74, zf + 0.84, "black_plastic")
            furn.box(wu - 0.12, wu + 0.12, row_v + 0.06, row_v + 0.22, zf + 0.74, zf + 0.76, "black_plastic")
            furn.box(wu - 0.18, wu + 0.18, row_v - 0.22, row_v - 0.06, zf + 0.74, zf + 0.76, "black_plastic")
            furn.box(wu + 0.24, wu + 0.30, row_v - 0.18, row_v - 0.08, zf + 0.74, zf + 0.765, "black_plastic")
            _add_chair_4leg(furn, wu, row_v - 0.72, zf, "sofa_charcoal", "+V")
    # Purdue PaperCut networked printer/copier station, wall whiteboard & framed campus art on West wall
    furn.box(4.2, 5.2, 9.0, 10.6, zf, zf + 1.05, "appliance_white")
    furn.box(4.2, 4.35, 9.2, 10.4, zf + 0.85, zf + 1.02, "black_plastic")
    furn.box(-4.2, 1.2, 6.67, 6.72, zf + 1.05, zf + 2.25, "whiteboard")
    for av in (9.2, 15.8):
        furn.box(-5.43, -5.39, av - 0.75, av + 0.75, zf + 1.35, zf + 2.25, "walnut")
        furn.box(-5.39, -5.37, av - 0.67, av + 0.67, zf + 1.43, zf + 2.17, "purdue_gold")

    # ---- 6. STUDENT KITCHENETTE & CAFÉ (u = -5.4..+5.7, v = -6.5..+6.5) ----
    # North perimeter kitchen cabinets, quartz counter, ceramic tile backsplash, stainless sink/faucet, 2 ranges, microwave & fridge
    furn.box(-4.8, 3.2, 5.75, 6.50, zf, zf + 0.90, "walnut")
    furn.box(-4.8, 3.2, 5.72, 6.50, zf + 0.90, zf + 0.95, "quartz")
    furn.box(-4.8, 3.2, 6.46, 6.51, zf + 0.95, zf + 1.50, "tile")  # backsplash tile
    furn.box(-4.8, 3.0, 6.10, 6.50, zf + 1.50, zf + 2.28, "walnut")  # upper cabinets flush to north wall
    # Brushed stainless cabinet handles along base & upper cabinets
    for hu in (-4.2, -3.5, -1.6, -0.9, 1.6, 2.3):
        furn.box(hu - 0.02, hu + 0.02, 5.71, 5.75, zf + 0.70, zf + 0.84, "stainless")
        furn.box(hu - 0.02, hu + 0.02, 6.06, 6.10, zf + 1.56, zf + 1.70, "stainless")
    # Stainless steel sink basin & gooseneck faucet at u = -1.0
    furn.box(-1.45, -0.55, 5.88, 6.38, zf + 0.94, zf + 0.97, "stainless")
    furn.cyl(-1.00, 6.40, zf + 0.95, zf + 1.24, 0.018, "stainless", 8)
    furn.box(-1.02, -0.98, 6.20, 6.40, zf + 1.22, zf + 1.26, "stainless")
    # Countertop microwave at u = -4.1
    furn.box(-4.45, -3.75, 5.95, 6.42, zf + 0.95, zf + 1.28, "stainless")
    furn.box(-4.38, -3.95, 5.93, 5.96, zf + 1.00, zf + 1.22, "black_plastic")
    # 2 stainless steel electric ranges with oven handles & range hoods + stainless double-door refrigerator
    for ru in (-2.6, 0.6):
        furn.box(ru - 0.42, ru + 0.42, 5.72, 6.48, zf, zf + 0.94, "stainless")
        furn.box(ru - 0.34, ru + 0.34, 5.68, 5.72, zf + 0.25, zf + 0.65, "black_plastic")  # oven glass
        furn.box(ru - 0.32, ru + 0.32, 5.65, 5.70, zf + 0.72, zf + 0.75, "stainless")      # oven handle
        for bu_o in (-0.20, 0.20):
            for bv_o in (5.92, 6.26):
                furn.cyl(ru + bu_o, bv_o, zf + 0.94, zf + 0.96, 0.10, "black_plastic", 10)
        furn.box(ru - 0.42, ru + 0.42, 5.96, 6.50, zf + 1.50, zf + 1.82, "stainless")      # range hood
    furn.box(3.4, 4.4, 5.65, 6.48, zf, zf + 2.08, "stainless")                             # fridge
    furn.box(3.88, 3.92, 5.62, 5.65, zf + 0.95, zf + 1.85, "bronze")                       # fridge seam
    furn.box(3.75, 3.79, 5.60, 5.65, zf + 1.15, zf + 1.65, "alum")                         # left handle
    furn.box(4.01, 4.05, 5.60, 5.65, zf + 1.15, zf + 1.65, "alum")                         # right handle
    # Center kitchen island with 4 barstools
    furn.box(-2.8, 2.4, 2.6, 3.6, zf, zf + 0.92, "walnut")
    furn.box(-2.9, 2.5, 2.5, 3.7, zf + 0.92, zf + 0.97, "quartz")
    for su in (-2.0, -0.7, 0.6, 1.9):
        furn.cyl(su, 2.15, zf, zf + 0.66, 0.03, "bronze", 8)
        furn.cyl(su, 2.15, zf + 0.66, zf + 0.70, 0.18, "sofa_gold", 12)
    # 3 Café dining tables with 4 chairs each
    for tu in (-3.2, 0.2, 3.4):
        _add_table(furn, tu - 0.60, tu + 0.60, -3.6, -2.4, zf, 0.74, "oak")
        _add_chair_4leg(furn, tu, -3.92, zf, "sofa_charcoal", "+V")
        _add_chair_4leg(furn, tu, -2.08, zf, "sofa_charcoal", "-V")

    # ---- 7. GROUP STUDY ROOM & REC STAFF OFFICE (u = -5.4..+5.7, v = -19.0..-6.7) ----
    _add_table(furn, -2.6, 2.8, -10.8, -9.2, zf, 0.75, "walnut")
    for cu in (-1.8, 0.1, 2.0):
        _add_chair_4leg(furn, cu, -11.15, zf, "sofa_charcoal", "+V")
        _add_chair_4leg(furn, cu, -8.85, zf, "sofa_charcoal", "-V")
    furn.box(-3.0, 2.5, -6.72, -6.67, zf + 1.05, zf + 2.25, "whiteboard")
    # REC Staff Office desk & bookshelf
    _add_table(furn, -2.2, 0.2, -16.8, -15.8, zf, 0.75, "oak")
    _add_chair_4leg(furn, -1.0, -17.2, zf, "sofa_charcoal", "+V")
    furn.box(3.2, 5.2, -19.0, -18.55, zf, zf + 2.10, "oak")

    # ---- 8. CENTRAL LAUNDRY ROOM (NE Wing: u = 13.5..29.4, v = 9.4..19.0) ----
    # 8 commercial front-load washers along north wall & 8 stacked double-drum dryers along south wall
    for i in range(8):
        wu = 15.2 + i * 1.45
        # Commercial front-load washer (north wall, facing -V into room!)
        furn.box(wu - 0.36, wu + 0.36, 18.00, 18.85, zf, zf + 1.02, "appliance_white")
        furn.box(wu - 0.36, wu + 0.36, 17.98, 18.02, zf + 0.84, zf + 1.00, "bronze")       # control fascia
        furn.box(wu - 0.28, wu - 0.10, 17.97, 18.00, zf + 0.88, zf + 0.96, "stainless")    # soap dispenser drawer
        furn.cyl_v(wu, 17.95, 18.01, zf + 0.48, 0.24, "stainless", 18)                     # front stainless drum bezel
        furn.cyl_v(wu, 17.94, 17.97, zf + 0.48, 0.18, "black_plastic", 18)                 # recessed dark glass door
        # Stacked commercial double-drum dryer (south wall, facing +V into room!)
        furn.box(wu - 0.38, wu + 0.38, 9.35, 10.25, zf, zf + 1.98, "appliance_white")
        furn.box(wu - 0.38, wu + 0.38, 10.23, 10.27, zf + 0.94, zf + 1.08, "bronze")       # center control panel
        for dz_drum in (zf + 0.52, zf + 1.48):
            furn.cyl_v(wu, 10.24, 10.30, dz_drum, 0.25, "stainless", 18)                   # stainless dryer ring
            furn.cyl_v(wu, 10.28, 10.31, dz_drum, 0.19, "black_plastic", 18)               # dark dryer drum glass
    # 2 central stainless folding tables + rolling laundry baskets + vending machines
    for fu in (17.5, 23.0):
        _add_table(furn, fu - 1.6, fu + 1.6, 13.6, 14.8, zf, 0.88, "quartz", "stainless")
    furn.box(27.6, 28.6, 15.6, 17.0, zf, zf + 1.90, "bronze")   # snack vending
    furn.box(27.58, 27.62, 15.75, 16.85, zf + 0.70, zf + 1.72, "screen_dark")
    furn.box(27.6, 28.6, 13.8, 15.2, zf, zf + 1.90, "spandrel") # drink vending
    furn.box(27.58, 27.62, 13.95, 15.05, zf + 0.70, zf + 1.72, "led_warm")

    # ---- 9. COMMONS PUBLIC RESTROOMS (u = 13.5..32.7, v = 3.3..9.1) ----
    for rx0, rx1 in [(14.2, 22.8), (23.6, 32.2)]:
        # Long quartz vanity + 3 porcelain basins + flush wall mirror
        furn.box(rx0 + 0.4, rx0 + 4.2, 8.35, 9.05, zf + 0.78, zf + 0.86, "quartz")
        furn.box(rx0 + 0.4, rx0 + 4.2, 8.98, 9.05, zf + 1.05, zf + 2.05, "mirror")
        # 3 toilet stalls along south wall
        for k in range(3):
            su = rx0 + 0.8 + k * 1.45
            furn.box(su, su + 0.04, 3.35, 5.05, zf + 0.25, zf + 1.98, "stall_part")
            furn.box(su + 0.55, su + 0.95, 3.40, 4.02, zf, zf + 0.42, "porcelain")
            furn.box(su + 0.55, su + 0.95, 3.35, 3.55, zf + 0.42, zf + 0.82, "porcelain")
            # Flush-mounted ADA stainless grab bar with wall flanges on first stall
            if k == 0:
                furn.box(su + 0.04, su + 0.12, 3.55, 4.45, zf + 0.86, zf + 0.90, "stainless")

    # ---- 10. SE LOADING DOCK & MECHANICAL BAY (u = 13.5..37.0, v = -19.0..-6.2) ----
    furn.box(16.0, 21.0, -17.5, -13.5, zf, zf + 2.20, "hvac_metal")  # main chiller
    furn.box(22.5, 27.5, -17.5, -13.5, zf, zf + 2.00, "hvac_metal")  # secondary AHU
    furn.box(15.0, 20.0, -7.2, -6.3, zf, zf + 2.15, "steel_frame")   # electrical switchgear
    furn.box(29.0, 34.0, -18.2, -16.8, zf, zf + 1.85, "steel_frame") # custodial shelving

    arch.finalize(coll, root)
    furn.finalize(coll, root)


# =============================================================================
# 8. COMPLETE 8-STORY TWIN RESIDENTIAL TOWER INTERIORS (ALL 8 FLOORS × BOTH TOWERS!)
# =============================================================================
def _furnish_double_dorm_room(furn: MeshBuilder, u0: float, u1: float,
                              v_cor: float, v_ext: float, z0: float, z_ceil: float,
                              room_seed: int):
    """Furnish one authentic Purdue McCutcheon Hall double dorm room (11'-6" x 16'-2")
    strictly matching purdue_mccutcheon_rmlayout_1.svg and purdue_mcut-closet-dimensions.jpg:
      - Twin built-in honey-oak wardrobe/dresser/vanity-mirror units flanking the entry door
        (98" H x 45" D = 2.46 m H x 1.14 m D, upper cabinet, recessed mirror alcove, 3 drawers, toe kick)
      - Two wooden twin beds (left & right walls) with navy or gold bedding + white pillows
      - Two student study desks with upper book hutches, desk lamps & 4-leg chairs
      - Under-window fan-coil HVAC unit centered cleanly below exterior 3-lite window!
    All coordinates maintain >= 0.02 m clearance from walls with zero clipping."""
    sgn = 1.0 if v_ext > v_cor else -1.0  # direction from corridor into room toward exterior window
    u_mid = 0.5 * (u0 + u1)
    # Interior clear faces (accounting for 0.07 m half-partition on sides & corridor)
    ua, ub = u0 + 0.09, u1 - 0.09
    vc0 = v_cor + sgn * 0.09
    ve0 = v_ext - sgn * 0.05

    def v_from_cor(d: float) -> float:
        return vc0 + sgn * d

    def v_from_ext(d: float) -> float:
        return ve0 - sgn * d

    def vr(d0: float, d1: float):
        return sorted((v_from_cor(d0), v_from_cor(d1)))

    # 1. Twin Built-in Honey-Oak Wardrobe / Dresser / Mirror Units flanking entry door (purdue_mcut-closet-dimensions.jpg!)
    # Depth = 1.14 m (45"), Height = min(2.44, z_ceil - z0 - 0.02), Width = 0.96 m on each side of 1.65 m entry aisle
    ch = min(2.44, z_ceil - z0 - 0.02)
    va_c, vb_c = vr(0.02, 1.16)
    va_m, vb_m = vr(1.13, 1.16)
    va_dr, vb_dr = vr(1.15, 1.18)
    for (cu0, cu1) in [(ua, ua + 0.96), (ub - 0.96, ub)]:
        # Black recessed toe kick (0.00..0.10)
        furn.box(cu0 + 0.02, cu1 - 0.02, va_c, vb_c, z0, z0 + 0.10, "cove_base")
        # Main built-in honey-oak wardrobe/dresser cabinet body
        furn.box(cu0, cu1, va_c, vb_c, z0 + 0.10, z0 + ch, "oak")
        # Recessed vanity mirror panel facing into room (20" W x 30" H = 0.51 m x 0.76 m)
        cm = 0.5 * (cu0 + cu1)
        furn.box(cm - 0.26, cm + 0.26, va_m, vb_m, z0 + 1.10, z0 + 1.86, "mirror")
        # 3 built-in dresser drawer fronts with honey-oak trim pulls below vanity shelf
        for dk in range(3):
            dz = z0 + 0.16 + dk * 0.26
            furn.box(cm - 0.25, cm + 0.25, va_dr, vb_dr, dz, dz + 0.22, "oak")
            furn.box(cm - 0.12, cm + 0.12, va_dr, vb_dr, dz + 0.17, dz + 0.20, "walnut")

    # 2. Two Wooden Twin Beds (2.00 m long x 0.98 m wide, placed along left & right walls beyond closets!)
    va_b, vb_b = vr(1.30, 3.30)
    va_pil, vb_pil = vr(1.36, 1.78)
    bed_mat_l = "bed_navy" if (room_seed % 2 == 0) else "bed_gold"
    bed_mat_r = "bed_gold" if (room_seed % 2 == 0) else "bed_navy"
    for (bu0, bu1, bmat) in [(ua + 0.02, ua + 1.00, bed_mat_l), (ub - 1.00, ub - 0.02, bed_mat_r)]:
        # 4 oak posts & bed frame
        furn.box(bu0, bu1, va_b, vb_b, z0 + 0.28, z0 + 0.38, "oak")
        for pu in (bu0 + 0.04, bu1 - 0.04):
            for pv in (va_b + 0.04, vb_b - 0.04):
                furn.box(pu - 0.03, pu + 0.03, pv - 0.03, pv + 0.03, z0, z0 + 0.88, "oak")
        # Mattress + folded comforter + white pillow (clear of headboard!)
        furn.box(bu0 + 0.04, bu1 - 0.04, va_b + 0.05, vb_b - 0.05, z0 + 0.38, z0 + 0.56, bmat)
        furn.box(bu0 + 0.12, bu1 - 0.12, va_pil, vb_pil, z0 + 0.56, z0 + 0.67, "linen")

    # 3. Two Student Study Desks + Upper Hutches + Lamps + 4-Leg Chairs (near exterior window wall!)
    va_d, vb_d = vr(3.46, 4.56)
    va_h, vb_h = vr(3.48, 3.74)
    # Left desk against left wall, chair facing left wall (-U); Right desk against right wall, chair facing right wall (+U)
    for (du0, du1, chu, cfacing) in [
        (ua + 0.02, ua + 0.68, ua + 1.00, "-U"),
        (ub - 0.68, ub - 0.02, ub - 1.00, "+U"),
    ]:
        # Desk body & top (z0..z0+0.75)
        furn.box(du0, du1, va_d, vb_d, z0 + 0.70, z0 + 0.75, "oak")
        furn.box(du0 + 0.02, du1 - 0.02, va_d + 0.02, va_d + 0.40, z0, z0 + 0.70, "oak")  # drawer pedestal
        furn.box(du0 + 0.02, du1 - 0.02, vb_d - 0.06, vb_d - 0.02, z0, z0 + 0.70, "oak")  # end panel
        # Desk hutch & study lamp
        furn.box(du0 + 0.02, du1 - 0.02, va_h, vb_h, z0 + 0.75, z0 + 1.38, "oak")
        furn.cyl(0.5 * (du0 + du1), 0.5 * (va_d + vb_d), z0 + 0.75, z0 + 1.08, 0.015, "bronze", 6)
        furn.cyl(0.5 * (du0 + du1), 0.5 * (va_d + vb_d), z0 + 1.05, z0 + 1.15, 0.09, "led_warm", 8)
        # 4-leg wooden study chair (clearly separated from desk edge!)
        _add_chair_4leg(furn, chu, 0.5 * (va_d + vb_d), z0, "oak", cfacing)

    # 4. Under-Window Fan-Coil HVAC Unit (authentic Purdue AC retrofit, centered under window!)
    va_ac, vb_ac = sorted((v_from_ext(0.02), v_from_ext(0.28)))
    furn.box(u_mid - 0.65, u_mid + 0.65, va_ac, vb_ac, z0, z0 + 0.62, "appliance_white")
    furn.box(u_mid - 0.55, u_mid + 0.55, va_ac + 0.03, vb_ac - 0.03, z0 + 0.62, z0 + 0.64, "bronze")


def _build_community_restroom_and_elevators(st: MeshBuilder, furn: MeshBuilder,
                                            v_cor: float, v_ext: float, z0: float, z_ceil: float, is_north: bool):
    """Build the Central Core (Bays 7 & 8, u = -3.90 .. +3.90) on every floor of both towers:
      - West half (u = -3.90 .. -0.30): Dual Passenger Elevator Bank + recessed elevator lobby!
      - East half (u = -0.30 .. +3.90): Renovated Community Restroom & Compartmentalized Shower Suite + Mop Sink Room!"""
    sgn = 1.0 if v_ext > v_cor else -1.0  # -1 for North Tower inner core, +1 for South Tower inner core
    va_all, vb_all = sorted((v_cor + sgn * 0.08, v_ext - sgn * 0.08))
    vc0 = v_cor + sgn * 0.08
    ve0 = v_ext - sgn * 0.08

    def vr(d0: float, d1: float):
        return sorted((vc0 + sgn * d0, vc0 + sgn * d1))

    # Tiled floor finish across restroom & elevator lobby (flush z0..z0+0.012)
    st.box(-3.82, 3.82, va_all, vb_all, z0, z0 + 0.012, "tile")

    # ---- A. DUAL ELEVATOR BANK (u = -3.82 .. -0.35) ----
    # Recessed elevator alcove (depth 1.60 m from corridor), then 2 enclosed elevator shafts (depth 1.60..4.40 m)
    va_sh, vb_sh = vr(1.65, 4.45)
    va_dr, vb_dr = vr(1.55, 1.72)
    # Partition dividing elevator lobby from restroom
    _add_partition_v(st, va_all, vb_all, -0.35, z0, z_ceil)
    # Elevator shaft side & back walls
    st.box(-3.85, -3.70, va_sh, vb_sh, z0, z_ceil, "gypsum")
    st.box(-2.15, -2.00, va_sh, vb_sh, z0, z_ceil, "gypsum")
    st.box(-3.85, -0.35, vb_sh - 0.14 if sgn > 0 else va_sh, vb_sh if sgn > 0 else va_sh + 0.14, z0, z_ceil, "gypsum")
    # Front gypsum elevator shaft enclosure piers + header sealing 100% around both stainless door frames!
    st.box(-3.85, -0.35, va_dr, vb_dr, z0 + 2.18, z_ceil, "gypsum")
    for pu0, pu1 in [(-3.85, -3.57), (-2.33, -1.82), (-0.58, -0.35)]:
        st.box(pu0, pu1, va_dr, vb_dr, z0, z0 + 2.18, "gypsum")
        st.box(pu0, pu1, va_dr - 0.015 if sgn > 0 else vb_dr, va_dr if sgn > 0 else vb_dr + 0.015, z0, z0 + 0.11, "cove_base")
    for ec in (-2.95, -1.20):
        # Brushed stainless door frame + split doors
        furn.box(ec - 0.62, ec - 0.54, va_dr, vb_dr, z0, z0 + 2.18, "stainless")
        furn.box(ec + 0.54, ec + 0.62, va_dr, vb_dr, z0, z0 + 2.18, "stainless")
        furn.box(ec - 0.62, ec + 0.62, va_dr, vb_dr, z0 + 2.10, z0 + 2.18, "stainless")
        furn.box(ec - 0.54, ec - 0.01, va_dr + 0.04, vb_dr - 0.04, z0 + 0.01, z0 + 2.10, "stainless")
        furn.box(ec + 0.01, ec + 0.54, va_dr + 0.04, vb_dr - 0.04, z0 + 0.01, z0 + 2.10, "stainless")
        # Digital floor indicator panel flush above elevator header
        furn.box(ec - 0.16, ec + 0.16, va_dr - 0.01, vb_dr + 0.01, z0 + 2.22, z0 + 2.34, "black_plastic")
        furn.box(ec - 0.12, ec + 0.12, va_dr - 0.015, vb_dr + 0.015, z0 + 2.25, z0 + 2.31, "led_warm")
    # Hall call button plate centered between the two elevators
    furn.box(-2.14, -2.01, va_dr - 0.015, vb_dr + 0.015, z0 + 1.00, z0 + 1.25, "stainless")

    # ---- B. RENOVATED COMMUNITY RESTROOM & SHOWER SUITE (u = -0.28 .. +3.82) ----
    # Tiled wainscot along perimeter walls & full-height tile along back shower wall
    st.box(-0.28, -0.22, va_all, vb_all, z0, z0 + 1.95, "tile")
    st.box(3.76, 3.82, va_all, vb_all, z0, z0 + 1.95, "tile")
    va_bw, vb_bw = vr(4.60, 4.68)
    st.box(-0.22, 3.76, va_bw, vb_bw, z0, z_ceil, "tile")
    # Long Quartz Vanity Counter along West wall of restroom (u = -0.22 .. +0.42, d = 0.70 .. 3.90)
    va_van, vb_van = vr(0.70, 3.90)
    furn.box(-0.22, 0.42, va_van, vb_van, z0 + 0.76, z0 + 0.85, "quartz")
    furn.box(-0.22, 0.36, va_van, vb_van, z0 + 0.62, z0 + 0.76, "walnut")  # apron
    # Full-width backlit mirror + stainless paper towel dispenser flush on West wall
    furn.box(-0.22, -0.18, va_van + 0.10, vb_van - 0.10, z0 + 1.02, z0 + 2.02, "mirror")
    va_pt, vb_pt = vr(0.25, 0.58)
    furn.box(-0.22, -0.09, va_pt, vb_pt, z0 + 1.18, z0 + 1.62, "stainless")
    # 3 recessed porcelain oval sinks + chrome faucets + soap dispensers
    for sk in range(3):
        sv_c = va_van + 0.55 + sk * 1.05
        furn.cyl(0.14, sv_c, z0 + 0.85, z0 + 0.87, 0.20, "porcelain", 10)
        furn.cyl(-0.08, sv_c, z0 + 0.85, z0 + 1.00, 0.02, "stainless", 6)
        furn.cyl(-0.08, sv_c + 0.24, z0 + 0.85, z0 + 0.96, 0.025, "stainless", 6)

    # 3 Private Toilet Stalls along East wall (u = 2.35 .. 3.76, d = 0.50 .. 4.30) with full pilasters, headrail & hinges!
    va_hr, vb_hr = vr(0.50, 4.25)
    furn.box(2.33, 2.41, va_hr, vb_hr, z0 + 1.98, z0 + 2.04, "stainless")  # continuous anti-grip headrail
    for tk in range(3):
        td0 = 0.55 + tk * 1.22
        td1 = td0 + 1.18
        va_t, vb_t = vr(td0, td1)
        vc_t = 0.5 * (va_t + vb_t)
        # Partition wall & grounded front pilaster posts (ZERO floating stall doors!)
        furn.box(2.35, 3.76, va_t, va_t + 0.04, z0 + 0.24, z0 + 1.98, "stall_part")
        furn.box(2.34, 2.40, va_t - 0.04, va_t + 0.12, z0 + 0.012, z0 + 1.98, "stall_part")
        furn.box(2.34, 2.40, vb_t - 0.12, vb_t + 0.04, z0 + 0.012, z0 + 1.98, "stall_part")
        # Stall door connected cleanly to pilaster via twin stainless hinges
        furn.box(2.35, 2.39, va_t + 0.14, vb_t - 0.14, z0 + 0.26, z0 + 1.94, "stall_part")
        for hz in (z0 + 0.45, z0 + 1.72):
            furn.box(2.34, 2.40, va_t + 0.11, va_t + 0.16, hz - 0.04, hz + 0.04, "stainless")
        # Porcelain toilet grounded cleanly on tile floor
        furn.box(3.15, 3.72, vc_t - 0.20, vc_t + 0.20, z0 + 0.012, z0 + 0.42, "porcelain")
        furn.box(3.52, 3.74, vc_t - 0.22, vc_t + 0.22, z0 + 0.42, z0 + 0.84, "porcelain")
    # 2 Compartmentalized Private Shower Cubicles along exterior back wall (u = 0.65 .. 2.25, d = 3.25 .. 4.65)
    va_shw, vb_shw = vr(3.30, 4.65)
    va_sfront, vb_sfront = vr(3.30, 3.36)
    va_sback, vb_sback = vr(4.52, 4.62)
    for su0 in (0.68, 1.48):
        furn.box(su0, su0 + 0.04, va_shw, vb_shw, z0 + 0.012, z0 + 2.08, "stall_part")
        furn.box(su0 + 0.04, su0 + 0.78, va_shw, vb_shw, z0 + 0.012, z0 + 0.08, "quartz")  # shower pan
        # Stainless shower curtain rod, drain, mixing valve & showerhead mounted flush on tiled back wall!
        furn.box(su0 + 0.04, su0 + 0.78, va_sfront, vb_sfront, z0 + 1.96, z0 + 2.00, "stainless")
        furn.cyl(su0 + 0.41, 0.5 * (va_shw + vb_shw), z0 + 0.08, z0 + 0.088, 0.06, "stainless", 10)
        furn.cyl_v(su0 + 0.41, va_sback, vb_sback, z0 + 1.15, 0.07, "stainless", 12)  # mixing valve
        furn.cyl_v(su0 + 0.41, va_sback - 0.06, vb_sback, z0 + 1.92, 0.055, "stainless", 12)  # showerhead
    furn.box(2.26, 2.30, va_shw, vb_shw, z0 + 0.012, z0 + 2.08, "stall_part")  # right shower divider wall


def _build_stairwell_flight(st: MeshBuilder, u0: float, u1: float, v_cor: float, v_ext: float,
                            z0: float, z1: float):
    """Build one complete U-shaped multi-flight concrete fire stairwell with intermediate landing
    and steel pipe handrails connecting z0 to z1 inside a 3.76 m x 4.75 m stairwell bay!"""
    sgn = 1.0 if v_ext > v_cor else -1.0
    ua, ub = u0 + 0.12, u1 - 0.12
    um = 0.5 * (ua + ub)
    va_c = v_cor + sgn * 0.14
    ve_c = v_ext - sgn * 0.14
    # Intermediate landing at mid-height z_mid = 0.5*(z0+z1) along exterior end (depth 1.25 m)
    z_mid = 0.5 * (z0 + z1)
    va_l, vb_l = sorted((ve_c, ve_c - sgn * 1.25))
    st.box(ua, ub, va_l, vb_l, z_mid - 0.14, z_mid, "paver")
    # Lower landing flush at z0 along corridor end (depth 1.15 m)
    va_b, vb_b = sorted((va_c, va_c + sgn * 1.15))
    st.box(ua, ub, va_b, vb_b, z0 - 0.14, z0, "paver")

    # Flight 1 (West half ua..um-0.06): 8 concrete steps rising z0 -> z_mid toward exterior landing
    n_st = 8
    run_len = abs((ve_c - sgn * 1.25) - (va_c + sgn * 1.15))
    step_d = run_len / n_st
    step_h = (z_mid - z0) / n_st
    for s in range(n_st):
        d0 = 1.15 + s * step_d
        d1 = d0 + step_d
        sa, sb = sorted((va_c + sgn * d0, va_c + sgn * d1))
        sz1 = z0 + (s + 1) * step_h
        st.box(ua, um - 0.08, sa, sb, max(z0 - 0.14, sz1 - 0.24), sz1, "paver")
    # Flight 2 (East half um+0.06..ub): 8 concrete steps rising z_mid -> z1 back toward corridor
    for s in range(n_st):
        d0 = 1.15 + (n_st - 1 - s) * step_d
        d1 = d0 + step_d
        sa, sb = sorted((va_c + sgn * d0, va_c + sgn * d1))
        sz1 = z_mid + (s + 1) * step_h
        st.box(um + 0.08, ub, sa, sb, max(z_mid - 0.14, sz1 - 0.24), sz1, "paver")
    # Central steel guardrail posts & rails between flights
    st.cyl(um, va_c + sgn * 1.15, z0, z1 + 0.92, 0.025, "steel_frame", 8)
    st.cyl(um, ve_c - sgn * 1.25, z_mid, z_mid + 0.92, 0.025, "steel_frame", 8)


def build_tower_interiors(mats: dict, coll, root):
    for tname, v0, v1, is_north in [("NorthTower", V_NT0, V_NT1, True), ("SouthTower", V_ST0, V_ST1, False)]:
        st = MeshBuilder(f"MCUT_{tname}_Interior_Structure", mats)
        furn = MeshBuilder(f"MCUT_{tname}_Interior_Rooms_Furnishings", mats)

        v_mid = 0.5 * (v0 + v1)
        v_cor_s, v_cor_n = v_mid - 1.00, v_mid + 1.00  # 2.00 m wide central corridor!
        v_out_in = (v1 - T_EXT) if is_north else (v0 + T_EXT)
        v_in_in = (v0 + T_EXT) if is_north else (v1 - T_EXT)
        v_cor_out = v_cor_n if is_north else v_cor_s
        v_cor_in = v_cor_s if is_north else v_cor_n

        # Structural bay boundaries along U (16 bays of 3.90 m spanning -31.20..+31.20)
        bay_edges = [-31.20 + i * BAY_PITCH for i in range(17)]

        for f in range(N_FLOORS):
            fl = z_fl(f)
            cl = z_cl(f)

            # 1. Continuous Floor Slab (skipping stairwell cutouts at bays 2 & 13 on floors f >= 1)
            # Outer half + corridor continuous slab
            va_oc, vb_oc = sorted((v_cor_in, v_out_in))
            st.box(U_T0 + T_EXT, U_T1 - T_EXT, va_oc, vb_oc, fl - SLAB_T, fl, "vct")
            # Inner half slab split around stairwells (bays 2 and 13) for f >= 1
            va_ih, vb_ih = sorted((v_in_in, v_cor_in))
            if f == 0:
                st.box(U_T0 + T_EXT, U_T1 - T_EXT, va_ih, vb_ih, fl - SLAB_T, fl, "vct")
            else:
                for seg_a, seg_b in [
                    (U_T0 + T_EXT, bay_edges[2]),
                    (bay_edges[3], bay_edges[13]),
                    (bay_edges[14], U_T1 - T_EXT),
                ]:
                    st.box(seg_a, seg_b, va_ih, vb_ih, fl - SLAB_T, fl, "vct")

            # 2. Acoustic Corridor Ceiling + Recessed LED Troffers + Purdue Gold Corridor Accent Stripe!
            st.box(U_T0 + T_EXT, U_T1 - T_EXT, v_cor_s, v_cor_n, cl - 0.05, cl, "ceiling")
            for bi in range(0, 16, 2):
                lu = U_BAYS[bi]
                st.box(lu - 0.55, lu + 0.55, v_mid - 0.22, v_mid + 0.22, cl - 0.07, cl - 0.045, "led_warm")
            # Flush ceiling-mounted corridor EXIT signs near stairwells (bays 2 & 13, ZERO floating!)
            for su in (U_BAYS[2], U_BAYS[13]):
                st.box(su - 0.02, su + 0.02, v_mid - 0.16, v_mid + 0.16, cl - 0.26, cl - 0.05, "exit_red")
                st.box(su - 0.03, su + 0.03, v_mid - 0.18, v_mid + 0.18, cl - 0.08, cl - 0.05, "bronze")

            # 3. Outer Side (16 Double Dorm Rooms per floor on ALL 8 FLOORS!)
            outer_doors = [(U_BAYS[i] - 0.46, U_BAYS[i] + 0.46) for i in range(16)]
            _add_partition_u(st, U_T0 + T_EXT, U_T1 - T_EXT, v_cor_out, fl, cl, doors=outer_doors)
            # Purdue Old Gold corridor accent stripe along outer corridor wall (flush on corridor side)
            sgn_co = -1.0 if is_north else 1.0
            va_gs, vb_gs = sorted((v_cor_out + sgn_co * (T_INT * 0.5), v_cor_out + sgn_co * (T_INT * 0.5 + 0.008)))
            cur_u = U_T0 + T_EXT
            for da, db in outer_doors:
                st.box(cur_u, da, va_gs, vb_gs, fl + 1.02, fl + 1.16, "gold_stripe")
                # Solid oak dorm room entry door (closed cleanly inside frame) + brushed brass room plaque
                st.box(da + 0.05, db - 0.05, v_cor_out - 0.025, v_cor_out + 0.025, fl + 0.01, fl + 2.12, "oak")
                st.box(da + 0.12, da + 0.24, va_gs, vb_gs, fl + 1.48, fl + 1.58, "purdue_gold")
                cur_u = db
            st.box(cur_u, U_T1 - T_EXT, va_gs, vb_gs, fl + 1.02, fl + 1.16, "gold_stripe")

            # Cross partitions between all 16 outer rooms + furnish every single room!
            va_or, vb_or = sorted((v_cor_out, v_out_in))
            for i in range(1, 16):
                _add_partition_v(st, va_or, vb_or, bay_edges[i], fl, cl)
            for i in range(16):
                _furnish_double_dorm_room(furn, bay_edges[i], bay_edges[i + 1], v_cor_out, v_out_in,
                                          fl, cl, room_seed=(f * 31 + i + (0 if is_north else 7)))

            # 4. Inner Side (Bays 0-15: Rooms + 2 Stairwells + Central Core Elevator/Restroom + F1 Lobby!)
            inner_doors = []
            for i in range(16):
                if f == 0 and i in (3, 4, 5, 12):
                    # Floor 1: wide open portal into NW/SW Entrance Pavilion (bays 3-5) & NE/SE Corridor Bridge (bay 12)!
                    continue
                if i == 7:
                    # Open elevator lobby portal (bay 7, u = -3.65..-0.55)
                    inner_doors.append((bay_edges[7] + 0.25, -0.55))
                elif i == 8:
                    # Community restroom entry door (bay 8)
                    inner_doors.append((0.40, 1.45))
                else:
                    inner_doors.append((U_BAYS[i] - 0.46, U_BAYS[i] + 0.46))

            if f == 0:
                # Split inner corridor wall around Floor 1 open lobby portal (bays 3-5) & bridge portal (bay 12)
                for seg_a, seg_b in [
                    (U_T0 + T_EXT, bay_edges[3]),
                    (bay_edges[6], bay_edges[12]),
                    (bay_edges[13], U_T1 - T_EXT),
                ]:
                    seg_doors = [d for d in inner_doors if d[0] >= seg_a and d[1] <= seg_b]
                    _add_partition_u(st, seg_a, seg_b, v_cor_in, fl, cl, doors=seg_doors)
            else:
                _add_partition_u(st, U_T0 + T_EXT, U_T1 - T_EXT, v_cor_in, fl, cl, doors=inner_doors)

            # Closed oak entry doors for inner dorm rooms & steel fire doors for stairwells
            for da, db in inner_doors:
                if db - da < 1.15:  # standard room/stair/restroom door (leave elevator lobby wide open!)
                    st.box(da + 0.05, db - 0.05, v_cor_in - 0.025, v_cor_in + 0.025, fl + 0.01, fl + 2.12, "oak")

            # Cross partitions on inner half
            va_ir, vb_ir = sorted((v_cor_in, v_in_in))
            for i in range(1, 16):
                if i == 8:
                    continue  # central core spans bays 7 & 8 (internal elevator/restroom divider built inside)
                if f == 0 and i in (4, 5):
                    continue  # open Floor 1 Tower Lobby across bays 3-5
                _add_partition_v(st, va_ir, vb_ir, bay_edges[i], fl, cl)

            # Furnish inner dorm rooms, stairwells, central restroom/elevators, and Floor 1 Tower Lobby!
            for i in range(16):
                if i in (2, 13):
                    # Concrete Fire Stairwell (connects fl -> fl+FH on floors 0..6; top landing on floor 7)
                    if f < N_FLOORS - 1:
                        _build_stairwell_flight(st, bay_edges[i], bay_edges[i + 1], v_cor_in, v_in_in, fl, z_fl(f + 1))
                elif i == 7:
                    _build_community_restroom_and_elevators(st, furn, v_cor_in, v_in_in, fl, cl, is_north)
                elif i == 8:
                    pass  # handled with bay 7 in central core
                elif f == 0 and i in (3, 4, 5):
                    if i == 4:
                        # Floor 1 Tower Welcome Study Lounge right beside NW/SW Entrance Lobby!
                        vc_l = 0.5 * (v_cor_in + v_in_in)
                        furn.box(bay_edges[3] + 0.8, bay_edges[4] - 0.4, vc_l - 1.2, vc_l + 1.2, fl, fl + 0.012, "rug")
                        _add_table(furn, bay_edges[3] + 1.2, bay_edges[4] - 0.8, vc_l - 0.5, vc_l + 0.5, fl, 0.74, "oak")
                        _add_chair_4leg(furn, bay_edges[3] + 1.6, vc_l - 0.85, fl, "sofa_charcoal", "+V")
                        _add_chair_4leg(furn, bay_edges[3] + 1.6, vc_l + 0.85, fl, "sofa_charcoal", "-V")
                elif f == 0 and i == 12:
                    pass  # Open passage into NE/SE Corridor Bridge
                else:
                    _furnish_double_dorm_room(furn, bay_edges[i], bay_edges[i + 1], v_cor_in, v_in_in,
                                              fl, cl, room_seed=(f * 29 + i + 13))

        st.finalize(coll, root)
        furn.finalize(coll, root)


# =============================================================================
# 9. LIGHTING, CYCLES SETUP & SCENE ASSEMBLY
# =============================================================================
def add_area_light(name: str, u: float, v: float, z: float, energy: float,
                   size_x: float, size_y: float, coll, root, color=(1.0, 0.94, 0.85)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = W(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    coll.objects.link(lo)
    lo.parent = root
    return lo


def add_interior_lights(coll, root):
    # Warm realistic interior lighting in Commons, Lobbies, Lounges, Rec Room, Lab, Kitchen, Laundry, Towers
    specs = [
        ("L_NW_Lobby",        -14.5,  24.5, Z_ENT_CL - 0.14, 180, 3.0, 3.0),
        ("L_SW_Lobby",        -14.5, -24.5, Z_ENT_CL - 0.14, 180, 3.0, 3.0),
        ("L_Lounge_Piano",    -15.5,  12.5, Z_COM_CL - 0.16, 320, 4.5, 4.5),
        ("L_Lounge_Center_W", -18.5,   0.0, Z_COM_CL - 0.16, 340, 4.5, 5.0),
        ("L_Lounge_Center_E", -10.5,   0.0, Z_COM_CL - 0.16, 300, 4.5, 5.0),
        ("L_Rec_Pool",        -19.0, -12.5, Z_COM_CL - 0.16, 320, 4.5, 4.5),
        ("L_Rec_PingPong",    -11.0, -12.5, Z_COM_CL - 0.16, 300, 4.5, 4.5),
        ("L_Computer_Lab",      0.2,  12.8, Z_COM_CL - 0.16, 280, 4.5, 4.5),
        ("L_Kitchenette",       0.2,   0.0, Z_COM_CL - 0.16, 280, 4.5, 4.5),
        ("L_Group_Study",       0.2, -10.0, Z_COM_CL - 0.16, 200, 3.5, 3.0),
        ("L_Laundry_W",        18.0,  14.2, Z_COM_CL - 0.16, 260, 4.0, 3.5),
        ("L_Laundry_E",        25.0,  14.2, Z_COM_CL - 0.16, 260, 4.0, 3.5),
        ("L_East_Spine_N",      9.5,  10.0, Z_COM_CL - 0.16, 180, 3.0, 4.0),
        ("L_East_Spine_S",      9.5, -10.0, Z_COM_CL - 0.16, 180, 3.0, 4.0),
        ("L_NE_Bridge",        11.0,  25.0, Z_ENT_CL - 0.14, 120, 2.0, 4.0),
        ("L_SE_Bridge",        11.0, -25.0, Z_ENT_CL - 0.14, 120, 2.0, 4.0),
    ]
    # Add representative corridor, dorm room, elevator lobby & restroom lights on Floors 1, 3, 5, 7 of both towers
    for ttag, v0, v1, is_n in [("NT", V_NT0, V_NT1, True), ("ST", V_ST0, V_ST1, False)]:
        vm = 0.5 * (v0 + v1)
        vo = (vm + 3.4) if is_n else (vm - 3.4)
        vi = (vm - 3.4) if is_n else (vm + 3.4)
        for f in (0, 2, 4, 6):
            zc_f = z_cl(f) - 0.12
            specs.append((f"L_{ttag}_F{f+1}_CorW", -18.0, vm, zc_f, 110, 4.0, 1.4))
            specs.append((f"L_{ttag}_F{f+1}_CorC",   0.0, vm, zc_f, 110, 4.0, 1.4))
            specs.append((f"L_{ttag}_F{f+1}_CorE",  18.0, vm, zc_f, 110, 4.0, 1.4))
            specs.append((f"L_{ttag}_F{f+1}_Dorm1", U_BAYS[4], vo, zc_f, 95, 1.6, 1.6))
            specs.append((f"L_{ttag}_F{f+1}_Dorm2", U_BAYS[10], vo, zc_f, 95, 1.6, 1.6))
            specs.append((f"L_{ttag}_F{f+1}_Bath",   1.8, vi, zc_f, 120, 2.2, 2.2))
            specs.append((f"L_{ttag}_F{f+1}_Elev",  -2.0, vi, zc_f, 90, 2.0, 1.4))
            specs.append((f"L_{ttag}_F{f+1}_Stair", U_BAYS[2], vi, zc_f, 80, 1.8, 1.8))

    for name, u, v, z, en, sx, sy in specs:
        add_area_light(name, u, v, z, en, sx, sy, coll, root)


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.use_denoising = True
    scene.cycles.samples = 48
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    # Neutral crisp Purdue daylight Nishita / Single-Scattering sky
    world = bpy.data.worlds.new(f"World_{BLDG_ID}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.10
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)
    return scene, coll, root


def main():
    scene, coll, root = setup_scene()
    tex = generate_all_textures()
    mats = build_materials(tex)

    build_exterior_towers(mats, coll, root)
    build_exterior_commons(mats, coll, root)
    build_commons_interior(mats, coll, root)
    build_tower_interiors(mats, coll, root)
    add_interior_lights(coll, root)

    # Verify zero unpacked images & zero external library links
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    assert len(unpacked) == 0, f"Unpacked images found: {unpacked}"
    assert len(bpy.data.libraries) == 0, f"External libraries found: {[l.filepath for l in bpy.data.libraries]}"

    # Save exact manifest asset path (compress=True for crisp compact .blend!)
    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH), compress=True)
    print(f"[OK] Saved {ASSET_PATH} ({ASSET_PATH.stat().st_size:,} bytes)")
    print(f"     Collection: {COLL_NAME}, Objects: {len(coll.all_objects)}, Packed images: {len(bpy.data.images)}")


if __name__ == "__main__":
    main()
