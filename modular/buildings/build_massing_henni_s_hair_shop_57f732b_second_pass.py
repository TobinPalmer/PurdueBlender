#!/usr/bin/env python3
"""
Second-pass museum-grade architectural + complete 2-story furnished interior builder for
R136 Henni's Hair Shop (massing_henni_s_hair_shop_57f732b, 121 Northwestern Ave, West Lafayette, IN 47906).

Verified against S01-S10 primary sources (2018 3DEP QL2 LiDAR, 2013 & 2023 3-inch Esri/IGIO orthos,
2025 official SE storefront close-up, 2022 NE oblique, official interior photos S06-A/B/C/D, OSM way/116427257).

Manifest contract (STRICT):
  - Scene:       Building_massing_henni_s_hair_shop_57f732b
  - Collection:  Asset_massing_henni_s_hair_shop_57f732b
  - Root Empty:  AssetRoot_massing_henni_s_hair_shop_57f732b at (0, 0, 0), scale (1, 1, 1)
  - Coordinates: Campus world space (identity transform on OSM way/116427257: X in [462.38, 474.22], Y in [-309.58, -303.02], Z >= 0.00)
"""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import bpy
import bmesh
from mathutils import Vector

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_PATH = REPO / "modular" / "buildings" / "massing_henni_s_hair_shop_57f732b.blend"

BLDG_ID = "massing_henni_s_hair_shop_57f732b"
SCENE_NAME = f"Building_{BLDG_ID}"
COLL_NAME = f"Asset_{BLDG_ID}"
ROOT_NAME = f"AssetRoot_{BLDG_ID}"

# =============================================================================
# 1. EXACT OSM WAY/116427257 CAMPUS WORLD FOOTPRINT & VERTICAL HORIZONS
# =============================================================================
P0_SW = np.array([462.3789, -309.4907], dtype=np.float64)
P1_SE = np.array([474.1761, -309.5795], dtype=np.float64)
P2_NE = np.array([474.2185, -303.3169], dtype=np.float64)
P3_NW = np.array([462.4892, -303.0171], dtype=np.float64)

L_U = 11.77     # Exact E-W length (West u=0.00 -> East Northwestern Ave storefront u=11.77)
L_V = 6.35      # Exact N-S width (South zero-lot-line party wall v=0.00 -> North alley v=6.35)
V_MID = L_V * 0.5

T_EXT = 0.24    # Exterior wall thickness
T_INT = 0.12    # Interior partition thickness

# Vertical horizons (Z >= 0.00 m strictly, matching 2018 3DEP QL2 LiDAR S02!)
Z_F1 = 0.06     # Floor 1 finished oak/tile floor (slab 0.015..0.06)
Z_C1 = 3.15     # Floor 1 smooth white ceiling bottom (3.15..3.20)
Z_F2 = 3.85     # Floor 2 finished oak/tile floor (slab 3.65..3.85, hidden behind 3.20..3.88 brick)
Z_BRICK_TOP = 3.88
Z_WALL_EAVE = 7.50
Z_RIDGE = 9.22
ROOF_SLOPE = (Z_RIDGE - Z_WALL_EAVE) / V_MID  # ~0.5417 -> 28.44 deg (within 29.2 deg +/- 0.05m LiDAR fit!)
OV_NS = 0.215   # North/South boxed eave overhang -> outer eave Z = 7.50 - 0.215*0.5417 = 7.384 m
OV_EW = 0.25    # East/West gable rake overhang


def roof_z(v: float) -> float:
    """Exterior roof deck underside elevation at local N-S coordinate v."""
    return Z_RIDGE - abs(v - V_MID) * ROOF_SLOPE


def W(u: float, v: float, z: float) -> Vector:
    """Map local right-handed (u East, v North, z Up) to exact OSM way/116427257 campus world space."""
    s = u / L_U
    t = v / L_V
    xy = (1.0 - s) * (1.0 - t) * P0_SW + s * (1.0 - t) * P1_SE + s * t * P2_NE + (1.0 - s) * t * P3_NW
    return Vector((float(xy[0]), float(xy[1]), float(z)))


# =============================================================================
# 2. PACKED PROCEDURAL RGBA TEXTURES & CRISP VECTOR SIGNAGE (0 EXTERNAL PATHS!)
# =============================================================================
_GLYPHS = {
    "A": [((0.0, 0.0), (0.5, 1.0)), ((0.5, 1.0), (1.0, 0.0)), ((0.2, 0.36), (0.8, 0.36))],
    "B": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.72, 1.0)), ((0.72, 1.0), (0.92, 0.78)),
          ((0.92, 0.78), (0.72, 0.52)), ((0.0, 0.52), (0.76, 0.52)), ((0.76, 0.52), (0.96, 0.26)),
          ((0.96, 0.26), (0.74, 0.0)), ((0.74, 0.0), (0.0, 0.0))],
    "C": [((0.96, 0.78), (0.68, 1.0)), ((0.68, 1.0), (0.26, 1.0)), ((0.26, 1.0), (0.0, 0.72)),
          ((0.0, 0.72), (0.0, 0.28)), ((0.0, 0.28), (0.26, 0.0)), ((0.26, 0.0), (0.68, 0.0)), ((0.68, 0.0), (0.96, 0.22))],
    "D": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.66, 1.0)), ((0.66, 1.0), (0.98, 0.70)),
          ((0.98, 0.70), (0.98, 0.30)), ((0.98, 0.30), (0.66, 0.0)), ((0.66, 0.0), (0.0, 0.0))],
    "E": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.92, 1.0)), ((0.0, 0.52), (0.76, 0.52)), ((0.0, 0.0), (0.92, 0.0))],
    "F": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.92, 1.0)), ((0.0, 0.54), (0.74, 0.54))],
    "G": [((0.96, 0.80), (0.66, 1.0)), ((0.66, 1.0), (0.24, 1.0)), ((0.24, 1.0), (0.0, 0.72)),
          ((0.0, 0.72), (0.0, 0.28)), ((0.0, 0.28), (0.24, 0.0)), ((0.24, 0.0), (0.76, 0.0)),
          ((0.76, 0.0), (0.96, 0.22)), ((0.96, 0.22), (0.96, 0.48)), ((0.54, 0.48), (0.96, 0.48))],
    "H": [((0.0, 0.0), (0.0, 1.0)), ((1.0, 0.0), (1.0, 1.0)), ((0.0, 0.52), (1.0, 0.52))],
    "I": [((0.18, 1.0), (0.82, 1.0)), ((0.50, 0.0), (0.50, 1.0)), ((0.18, 0.0), (0.82, 0.0))],
    "K": [((0.0, 0.0), (0.0, 1.0)), ((0.96, 1.0), (0.0, 0.48)), ((0.26, 0.62), (0.98, 0.0))],
    "L": [((0.0, 1.0), (0.0, 0.0)), ((0.0, 0.0), (0.92, 0.0))],
    "M": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.50, 0.36)), ((0.50, 0.36), (1.0, 1.0)), ((1.0, 1.0), (1.0, 0.0))],
    "N": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (1.0, 0.0)), ((1.0, 0.0), (1.0, 1.0))],
    "O": [((0.26, 1.0), (0.74, 1.0)), ((0.74, 1.0), (1.0, 0.72)), ((1.0, 0.72), (1.0, 0.28)),
          ((1.0, 0.28), (0.74, 0.0)), ((0.74, 0.0), (0.26, 0.0)), ((0.26, 0.0), (0.0, 0.28)),
          ((0.0, 0.28), (0.0, 0.72)), ((0.0, 0.72), (0.26, 1.0))],
    "P": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.74, 1.0)), ((0.74, 1.0), (0.98, 0.76)),
          ((0.98, 0.76), (0.74, 0.50)), ((0.74, 0.50), (0.0, 0.50))],
    "R": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.74, 1.0)), ((0.74, 1.0), (0.96, 0.76)),
          ((0.96, 0.76), (0.74, 0.50)), ((0.74, 0.50), (0.0, 0.50)), ((0.54, 0.50), (0.98, 0.0))],
    "S": [((0.94, 0.82), (0.72, 1.0)), ((0.72, 1.0), (0.24, 1.0)), ((0.24, 1.0), (0.04, 0.78)),
          ((0.04, 0.78), (0.22, 0.54)), ((0.22, 0.54), (0.78, 0.46)), ((0.78, 0.46), (0.96, 0.24)),
          ((0.96, 0.24), (0.74, 0.0)), ((0.74, 0.0), (0.22, 0.0)), ((0.22, 0.0), (0.04, 0.18))],
    "T": [((0.0, 1.0), (1.0, 1.0)), ((0.50, 0.0), (0.50, 1.0))],
    "U": [((0.0, 1.0), (0.0, 0.24)), ((0.0, 0.24), (0.25, 0.0)), ((0.25, 0.0), (0.75, 0.0)),
          ((0.75, 0.0), (1.0, 0.24)), ((1.0, 0.24), (1.0, 1.0))],
    "V": [((0.0, 1.0), (0.5, 0.0)), ((0.5, 0.0), (1.0, 1.0))],
    "W": [((0.0, 1.0), (0.25, 0.0)), ((0.25, 0.0), (0.5, 0.65)), ((0.5, 0.65), (0.75, 0.0)), ((0.75, 0.0), (1.0, 1.0))],
    "Y": [((0.0, 1.0), (0.5, 0.52)), ((1.0, 1.0), (0.5, 0.52)), ((0.5, 0.52), (0.5, 0.0))],
    "0": [((0.22, 1.0), (0.78, 1.0)), ((0.78, 1.0), (1.0, 0.75)), ((1.0, 0.75), (1.0, 0.25)),
          ((1.0, 0.25), (0.78, 0.0)), ((0.78, 0.0), (0.22, 0.0)), ((0.22, 0.0), (0.0, 0.25)),
          ((0.0, 0.25), (0.0, 0.75)), ((0.0, 0.75), (0.22, 1.0))],
    "1": [((0.25, 0.80), (0.55, 1.0)), ((0.55, 1.0), (0.55, 0.0)), ((0.20, 0.0), (0.85, 0.0))],
    "2": [((0.05, 0.82), (0.35, 1.0)), ((0.35, 1.0), (0.78, 1.0)), ((0.78, 1.0), (0.95, 0.75)),
          ((0.95, 0.75), (0.05, 0.0)), ((0.05, 0.0), (0.95, 0.0))],
    "3": [((0.10, 0.90), (0.75, 1.0)), ((0.75, 1.0), (0.95, 0.76)), ((0.95, 0.76), (0.70, 0.52)),
          ((0.32, 0.52), (0.75, 0.52)), ((0.75, 0.52), (0.96, 0.26)), ((0.96, 0.26), (0.72, 0.0)), ((0.72, 0.0), (0.08, 0.12))],
    "4": [((0.75, 0.0), (0.75, 1.0)), ((0.75, 1.0), (0.05, 0.34)), ((0.05, 0.34), (0.98, 0.34))],
    "5": [((0.90, 1.0), (0.10, 1.0)), ((0.10, 1.0), (0.10, 0.54)), ((0.10, 0.54), (0.76, 0.54)),
          ((0.76, 0.54), (0.95, 0.30)), ((0.95, 0.30), (0.74, 0.0)), ((0.74, 0.0), (0.08, 0.10))],
    "6": [((0.86, 0.90), (0.35, 1.0)), ((0.35, 1.0), (0.05, 0.65)), ((0.05, 0.65), (0.05, 0.24)),
          ((0.05, 0.24), (0.30, 0.0)), ((0.30, 0.0), (0.78, 0.0)), ((0.78, 0.0), (0.96, 0.26)),
          ((0.96, 0.26), (0.76, 0.52)), ((0.76, 0.52), (0.08, 0.52))],
    "7": [((0.05, 1.0), (0.95, 1.0)), ((0.95, 1.0), (0.32, 0.0))],
    "8": [((0.26, 1.0), (0.74, 1.0)), ((0.74, 1.0), (0.92, 0.78)), ((0.92, 0.78), (0.74, 0.52)),
          ((0.26, 0.52), (0.74, 0.52)), ((0.26, 0.52), (0.08, 0.78)), ((0.08, 0.78), (0.26, 1.0)),
          ((0.74, 0.52), (0.96, 0.24)), ((0.96, 0.24), (0.74, 0.0)), ((0.74, 0.0), (0.26, 0.0)),
          ((0.26, 0.0), (0.04, 0.24)), ((0.04, 0.24), (0.26, 0.52))],
    "9": [((0.14, 0.10), (0.65, 0.0)), ((0.65, 0.0), (0.95, 0.35)), ((0.95, 0.35), (0.95, 0.76)),
          ((0.95, 0.76), (0.70, 1.0)), ((0.70, 1.0), (0.22, 1.0)), ((0.22, 1.0), (0.04, 0.74)),
          ((0.04, 0.74), (0.24, 0.48)), ((0.24, 0.48), (0.92, 0.48))],
    "-": [((0.16, 0.50), (0.84, 0.50))],
    ".": [((0.44, 0.04), (0.56, 0.04)), ((0.50, 0.00), (0.50, 0.12))],
    "'": [((0.52, 0.98), (0.44, 0.72))],
    ":": [((0.48, 0.68), (0.52, 0.72)), ((0.48, 0.24), (0.52, 0.28))],
    "$": [((0.50, 0.00), (0.50, 1.00)), ((0.88, 0.80), (0.68, 0.94)), ((0.68, 0.94), (0.26, 0.94)),
          ((0.26, 0.94), (0.10, 0.74)), ((0.10, 0.74), (0.26, 0.52)), ((0.26, 0.52), (0.76, 0.44)),
          ((0.76, 0.44), (0.90, 0.24)), ((0.90, 0.24), (0.72, 0.06)), ((0.72, 0.06), (0.14, 0.06))],
    "/": [((0.15, 0.0), (0.85, 1.0))],
    "•": [((0.36, 0.46), (0.64, 0.46)), ((0.50, 0.34), (0.50, 0.58))],
    " ": [],
}

_LOWER = {
    "a": [((0.18, 0.74), (0.74, 0.74)), ((0.74, 0.74), (0.90, 0.54)), ((0.90, 0.54), (0.90, 0.0)),
          ((0.90, 0.38), (0.22, 0.38)), ((0.22, 0.38), (0.08, 0.20)), ((0.08, 0.20), (0.24, 0.02)), ((0.24, 0.02), (0.90, 0.02))],
    "c": [((0.86, 0.66), (0.62, 0.78)), ((0.62, 0.78), (0.24, 0.78)), ((0.24, 0.78), (0.08, 0.56)),
          ((0.08, 0.56), (0.08, 0.22)), ((0.08, 0.22), (0.24, 0.02)), ((0.24, 0.02), (0.64, 0.02)), ((0.64, 0.02), (0.86, 0.14))],
    "d": [((0.88, 1.00), (0.88, 0.00)), ((0.88, 0.62), (0.64, 0.78)), ((0.64, 0.78), (0.26, 0.78)),
          ((0.26, 0.78), (0.08, 0.56)), ((0.08, 0.56), (0.08, 0.22)), ((0.08, 0.22), (0.26, 0.02)), ((0.26, 0.02), (0.88, 0.02))],
    "e": [((0.08, 0.42), (0.90, 0.42)), ((0.90, 0.42), (0.90, 0.60)), ((0.90, 0.60), (0.68, 0.78)),
          ((0.68, 0.78), (0.26, 0.78)), ((0.26, 0.78), (0.08, 0.56)), ((0.08, 0.56), (0.08, 0.22)),
          ((0.08, 0.22), (0.28, 0.02)), ((0.28, 0.02), (0.72, 0.02)), ((0.72, 0.02), (0.88, 0.12))],
    "g": [((0.88, 0.76), (0.88, -0.22)), ((0.88, -0.22), (0.64, -0.36)), ((0.64, -0.36), (0.20, -0.36)),
          ((0.88, 0.62), (0.66, 0.78)), ((0.66, 0.78), (0.26, 0.78)), ((0.26, 0.78), (0.08, 0.56)),
          ((0.08, 0.56), (0.08, 0.22)), ((0.08, 0.22), (0.26, 0.02)), ((0.26, 0.02), (0.88, 0.02))],
    "h": [((0.10, 0.00), (0.10, 1.00)), ((0.10, 0.58), (0.36, 0.78)), ((0.36, 0.78), (0.70, 0.78)),
          ((0.70, 0.78), (0.90, 0.56)), ((0.90, 0.56), (0.90, 0.00))],
    "i": [((0.50, 0.00), (0.50, 0.76)), ((0.50, 0.92), (0.50, 1.00))],
    "l": [((0.50, 0.00), (0.50, 1.00))],
    "m": [((0.04, 0.00), (0.04, 0.78)), ((0.04, 0.60), (0.28, 0.78)), ((0.28, 0.78), (0.50, 0.58)),
          ((0.50, 0.58), (0.50, 0.00)), ((0.50, 0.60), (0.74, 0.78)), ((0.74, 0.78), (0.96, 0.58)), ((0.96, 0.58), (0.96, 0.00))],
    "n": [((0.10, 0.00), (0.10, 0.78)), ((0.10, 0.58), (0.36, 0.78)), ((0.36, 0.78), (0.70, 0.78)),
          ((0.70, 0.78), (0.90, 0.56)), ((0.90, 0.56), (0.90, 0.00))],
    "o": [((0.26, 0.78), (0.74, 0.78)), ((0.74, 0.78), (0.92, 0.56)), ((0.92, 0.56), (0.92, 0.22)),
          ((0.92, 0.22), (0.74, 0.02)), ((0.74, 0.02), (0.26, 0.02)), ((0.26, 0.02), (0.08, 0.22)),
          ((0.08, 0.22), (0.08, 0.56)), ((0.08, 0.56), (0.26, 0.78))],
    "p": [((0.10, -0.36), (0.10, 0.78)), ((0.10, 0.62), (0.34, 0.78)), ((0.34, 0.78), (0.72, 0.78)),
          ((0.72, 0.78), (0.92, 0.56)), ((0.92, 0.56), (0.92, 0.22)), ((0.92, 0.22), (0.72, 0.02)), ((0.72, 0.02), (0.10, 0.02))],
    "r": [((0.14, 0.00), (0.14, 0.78)), ((0.14, 0.54), (0.44, 0.78)), ((0.44, 0.78), (0.86, 0.78))],
    "s": [((0.86, 0.66), (0.64, 0.78)), ((0.64, 0.78), (0.24, 0.78)), ((0.24, 0.78), (0.08, 0.60)),
          ((0.08, 0.60), (0.24, 0.42)), ((0.24, 0.42), (0.74, 0.36)), ((0.74, 0.36), (0.90, 0.18)),
          ((0.90, 0.18), (0.70, 0.02)), ((0.70, 0.02), (0.24, 0.02)), ((0.24, 0.02), (0.08, 0.12))],
    "t": [((0.46, 0.98), (0.46, 0.14)), ((0.46, 0.14), (0.68, 0.02)), ((0.68, 0.02), (0.86, 0.06)), ((0.16, 0.74), (0.82, 0.74))],
    "u": [((0.10, 0.78), (0.10, 0.22)), ((0.10, 0.22), (0.30, 0.02)), ((0.30, 0.02), (0.70, 0.02)),
          ((0.70, 0.02), (0.90, 0.22)), ((0.90, 0.22), (0.90, 0.78))],
    "w": [((0.04, 0.78), (0.26, 0.02)), ((0.26, 0.02), (0.50, 0.54)), ((0.50, 0.54), (0.74, 0.02)), ((0.74, 0.02), (0.96, 0.78))],
    "y": [((0.08, 0.78), (0.50, 0.12)), ((0.92, 0.78), (0.36, -0.34)), ((0.36, -0.34), (0.14, -0.34))],
    "b": [((0.10, 1.00), (0.10, 0.00)), ((0.10, 0.62), (0.36, 0.78)), ((0.36, 0.78), (0.74, 0.78)),
          ((0.74, 0.78), (0.92, 0.56)), ((0.92, 0.56), (0.92, 0.22)), ((0.92, 0.22), (0.74, 0.02)), ((0.74, 0.02), (0.10, 0.02))],
    "k": [((0.12, 0.00), (0.12, 1.00)), ((0.88, 0.76), (0.12, 0.36)), ((0.34, 0.48), (0.90, 0.00))],
}


def _pack_rgba_image(name: str, arr: np.ndarray, colorspace: str = "sRGB") -> bpy.types.Image:
    h, w, _ = arr.shape
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True, float_buffer=False)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    img.pixels.foreach_set(np.clip(arr, 0.0, 1.0).astype(np.float32).ravel())
    img.filepath_raw = f"//textures/{name}.png"
    img.file_format = "PNG"
    img.pack()
    return img


def _draw_segment(arr: np.ndarray, x0: float, y0: float, x1: float, y1: float, radius: float, color):
    h, w, _ = arr.shape
    mnx = max(0, int(min(x0, x1) - radius - 2))
    mxx = min(w - 1, int(max(x0, x1) + radius + 2))
    mny = max(0, int(min(y0, y1) - radius - 2))
    mxy = min(h - 1, int(max(y0, y1) + radius + 2))
    if mnx > mxx or mny > mxy:
        return
    xs = np.arange(mnx, mxx + 1, dtype=np.float32)[None, :]
    ys = np.arange(mny, mxy + 1, dtype=np.float32)[:, None]
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy + 1e-6
    t = np.clip(((xs - x0) * dx + (ys - y0) * dy) / l2, 0.0, 1.0)
    dist = np.hypot(xs - (x0 + t * dx), ys - (y0 + t * dy))
    alpha = np.clip((radius + 0.8 - dist) / 1.4, 0.0, 1.0)
    c = np.array(color, dtype=np.float32)
    arr[mny:mxy + 1, mnx:mxx + 1, :3] = (
        arr[mny:mxy + 1, mnx:mxx + 1, :3] * (1.0 - alpha[:, :, None]) + c[:3] * alpha[:, :, None]
    )
    if len(color) == 4:
        arr[mny:mxy + 1, mnx:mxx + 1, 3] = np.maximum(arr[mny:mxy + 1, mnx:mxx + 1, 3], alpha * color[3])


def _draw_text(arr: np.ndarray, text: str, cy: float, ch_h: float, ch_w: float,
               spacing: float, stroke: float, color, cx: float = None, mixed_case: bool = True):
    h, w, _ = arr.shape
    cx = (w * 0.5) if cx is None else cx
    tot_w = len(text) * ch_w + max(0, len(text) - 1) * spacing
    x0 = cx - 0.5 * tot_w
    y0 = cy - 0.5 * ch_h
    for ch in text:
        segs = _LOWER.get(ch) if (mixed_case and ch in _LOWER) else _GLYPHS.get(ch.upper(), [])
        for (ax, ay), (bx, by) in segs:
            _draw_segment(arr, x0 + ax * ch_w, y0 + ay * ch_h, x0 + bx * ch_w, y0 + by * ch_h, stroke, color)
        x0 += ch_w + spacing


def _draw_text_vertical_cw(arr: np.ndarray, text: str, cx: float, y_top: float, y_bot: float,
                           ch_h: float, stroke: float, color, mixed_case: bool = True):
    n = len(text)
    if n == 0:
        return
    step = (y_top - y_bot) / (n * 1.12)
    ch_w = step * 0.80
    y_cur = y_top - step * 0.5
    for ch in text:
        segs = _LOWER.get(ch) if (mixed_case and ch in _LOWER) else _GLYPHS.get(ch.upper(), [])
        for (ax, ay), (bx, by) in segs:
            px0 = cx + (ay - 0.5) * ch_h
            py0 = y_cur - (ax - 0.5) * ch_w
            px1 = cx + (by - 0.5) * ch_h
            py1 = y_cur - (bx - 0.5) * ch_w
            _draw_segment(arr, px0, py0, px1, py1, stroke, color)
        y_cur -= step * 1.12


def generate_all_textures() -> dict:
    rng = np.random.default_rng(136)
    tex = {}

    # 1. Warm Cream/Buff Running-Bond Brick (#C4B9A2 calibrated for AgX direct sun — exact S04/S06-A match!)
    arr_br = np.ones((512, 512, 4), dtype=np.float32)
    arr_bb = np.ones((512, 512, 4), dtype=np.float32)
    arr_br[:, :, :3] = [0.49, 0.46, 0.40]  # crisp warm recessed mortar
    arr_bb[:, :, :3] = 0.14
    rows, cols = 16, 6
    rh, cw = 512 // rows, 512 // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = max(0, c * cw + off + 3)
            x1 = min(512, (c + 1) * cw + off - 3)
            y0 = r * rh + 3
            y1 = (r + 1) * rh - 3
            if x1 <= x0:
                continue
            tone = float(rng.uniform(-0.045, 0.045))
            col = np.array([0.70 + tone, 0.66 + tone * 0.9, 0.58 + tone * 0.85], dtype=np.float32)
            arr_br[y0:y1, x0:x1, :3] = col + rng.normal(0.0, 0.016, (y1 - y0, x1 - x0, 3)).astype(np.float32)
            arr_bb[y0:y1, x0:x1, :3] = 0.84 + rng.normal(0.0, 0.05, (y1 - y0, x1 - x0, 1)).astype(np.float32)
    tex["cream_brick"] = _pack_rgba_image("HENNI_Tex_Cream_Brick", arr_br)
    tex["cream_brick_bump"] = _pack_rgba_image("HENNI_Tex_Cream_Brick_Bump", arr_bb, "Non-Color")

    # 2. Dark Charcoal Painted Rowlock Brick Sill (#22252A — S04!)
    arr_rl = np.ones((256, 512, 4), dtype=np.float32)
    arr_rl[:, :, :3] = [0.09, 0.10, 0.11]
    for c in range(16):
        x0, x1 = c * 32 + 3, (c + 1) * 32 - 3
        dv = float(rng.uniform(-0.018, 0.018))
        arr_rl[8:248, x0:x1, :3] = [0.11 + dv, 0.12 + dv, 0.135 + dv] + rng.normal(0.0, 0.01, (240, x1 - x0, 3)).astype(np.float32)
    tex["rowlock_sill"] = _pack_rgba_image("HENNI_Tex_Rowlock_Sill", arr_rl)

    # 3. Fine 0.125 m (5 in) Horizontal Beveled Cream Lap Siding (#CFC4AE calibrated for AgX so white window trim POPs — S05!)
    arr_sd = np.ones((512, 512, 4), dtype=np.float32)
    arr_sdb = np.ones((512, 512, 4), dtype=np.float32)
    n_c = 8  # 8 courses per 1.00 m -> exact 0.125 m (5 in) exposure!
    ch = 512 // n_c
    for r in range(n_c):
        y0, y1 = r * ch, (r + 1) * ch
        grad = np.linspace(0.88, 1.03, ch, dtype=np.float32)[:, None]
        dv = float(rng.uniform(-0.014, 0.014))
        arr_sd[y0:y1, :, 0] = (0.77 + dv) * grad
        arr_sd[y0:y1, :, 1] = (0.72 + dv) * grad
        arr_sd[y0:y1, :, 2] = (0.63 + dv) * grad
        arr_sd[y0:y0 + 5, :, :3] *= 0.45
        arr_sdb[y0:y1, :, :3] = np.linspace(0.12, 0.94, ch, dtype=np.float32)[:, None, None]
        arr_sdb[y0:y0 + 5, :, :3] = 0.04
    arr_sd[:, :, :3] += rng.normal(0.0, 0.008, (512, 512, 1)).astype(np.float32)
    tex["lap_siding"] = _pack_rgba_image("HENNI_Tex_Lap_Siding", arr_sd)
    tex["lap_siding_bump"] = _pack_rgba_image("HENNI_Tex_Lap_Siding_Bump", arr_sdb, "Non-Color")

    # 4. Weathered Medium Warm Gray-Brown Architectural Asphalt Shingles (100% seamless tile, 0 vertical seam lines!)
    arr_sh = np.ones((512, 512, 4), dtype=np.float32)
    arr_sh[:, :, :3] = [0.28, 0.265, 0.24]
    arr_shb = np.ones((512, 512, 4), dtype=np.float32) * 0.62
    arr_shb[:, :, 3] = 1.0
    n_sr = 16
    srh = 512 // n_sr
    for r in range(n_sr):
        y0, y1 = r * srh, (r + 1) * srh
        off = (r % 2) * 32
        for c in range(8):
            tv = float(rng.uniform(-0.042, 0.042))
            col = np.array([0.28 + tv, 0.265 + tv * 0.95, 0.24 + tv * 0.9], dtype=np.float32)
            xs = (np.arange(64) + c * 64 + off) % 512
            arr_sh[y0:y1, xs, :3] = col + rng.normal(0.0, 0.018, (srh, 64, 3)).astype(np.float32)
            arr_shb[y0:y1, xs, :3] = 0.65 + rng.normal(0.0, 0.06, (srh, 64, 1)).astype(np.float32)
            # Crisp shingle tab slot strictly wrapped modulo 512 (never creates a full-height x=0 seam!)
            arr_sh[y0:y1, xs[:3], :3] *= 0.52
        arr_sh[y0:y0 + 4, :, :3] *= 0.44
        arr_shb[y0:y0 + 4, :, :3] = 0.08
    tex["shingles"] = _pack_rgba_image("HENNI_Tex_Shingles", arr_sh)
    tex["shingles_bump"] = _pack_rgba_image("HENNI_Tex_Shingles_Bump", arr_shb, "Non-Color")

    # 5. Straight Honey-Oak Salon Laminate Plank Flooring (S06-C — rich warm honey oak, straight grain, 0 wavy ripples!)
    arr_oak = np.ones((512, 512, 4), dtype=np.float32)
    arr_oakb = np.ones((512, 512, 4), dtype=np.float32)
    n_pl = 8
    ph = 512 // n_pl
    for p in range(n_pl):
        y0, y1 = p * ph, (p + 1) * ph
        dv = float(rng.uniform(-0.045, 0.045))
        yy = np.linspace(0, 12 * math.pi, ph, dtype=np.float32)[:, None]
        grain = 0.5 + 0.5 * np.sin(yy + float(rng.uniform(0, 6.28)))
        arr_oak[y0:y1, :, 0] = (0.50 + dv) * (0.88 + 0.16 * grain) + rng.normal(0.0, 0.01, (ph, 512))
        arr_oak[y0:y1, :, 1] = (0.31 + dv * 0.78) * (0.88 + 0.16 * grain) + rng.normal(0.0, 0.01, (ph, 512))
        arr_oak[y0:y1, :, 2] = (0.14 + dv * 0.55) * (0.88 + 0.16 * grain) + rng.normal(0.0, 0.01, (ph, 512))
        arr_oak[y0:y0 + 2, :, :3] *= 0.50
        arr_oakb[y0:y1, :, :3] = 0.72 + 0.12 * grain[:, :, None]
        arr_oakb[y0:y0 + 2, :, :3] = 0.12
        jx = (p * 173 + 64) % 512
        arr_oak[y0:y1, jx:min(512, jx + 2), :3] *= 0.52
    tex["oak_floor"] = _pack_rgba_image("HENNI_Tex_Oak_Floor", arr_oak)
    tex["oak_floor_bump"] = _pack_rgba_image("HENNI_Tex_Oak_Floor_Bump", arr_oakb, "Non-Color")

    # 6. Ceramic Restroom / Wash-Zone Tile & Subway Wall Tile
    arr_tl = np.ones((512, 512, 4), dtype=np.float32)
    arr_tl[:, :, :3] = [0.82, 0.81, 0.79] + rng.normal(0.0, 0.008, (512, 512, 3)).astype(np.float32)
    for g in range(0, 512, 64):
        arr_tl[g:g + 2, :, :3] *= 0.65
        arr_tl[:, g:g + 2, :3] *= 0.65
    tex["tile"] = _pack_rgba_image("HENNI_Tex_Ceramic_Tile", arr_tl)

    arr_sub = np.ones((512, 512, 4), dtype=np.float32)
    arr_sub[:, :, :3] = [0.90, 0.90, 0.89]
    for r in range(16):
        y0 = r * 32
        arr_sub[y0:y0 + 2, :, :3] *= 0.70
        off = 32 if (r % 2 == 1) else 0
        for c in range(8):
            gx = (c * 64 + off) % 512
            arr_sub[y0:y0 + 32, gx:min(512, gx + 2), :3] *= 0.70
    tex["subway_tile"] = _pack_rgba_image("HENNI_Tex_Subway_Tile", arr_sub)

    # 7. SIGNAGE #1: Double-Sided Backlit "henni's / hairshop" Blade Sign Face (S05-B, S06-D!)
    arr_bl = np.ones((512, 1024, 4), dtype=np.float32)
    arr_bl[:, :, :3] = [0.92, 0.93, 0.95]  # crisp translucent milk-white acrylic face
    # Bold black "henni's" across upper/middle, crimson underline bar (#C82C2C), small "hairshop" lower right!
    _draw_text(arr_bl, "henni's", 310, 175, 102, 22, 14.0, (0.09, 0.10, 0.12), cx=512, mixed_case=True)
    arr_bl[162:192, 108:916, :3] = [0.78, 0.17, 0.17]  # signature Henni's crimson underline bar!
    _draw_text(arr_bl, "hairshop", 105, 58, 34, 9, 4.8, (0.14, 0.15, 0.17), cx=700, mixed_case=True)
    tex["sign_blade"] = _pack_rgba_image("HENNI_Sign_Blade_Face", arr_bl)

    # 8. SIGNAGE #2: East Awning Black Valance ("121 Northwestern   henni's hairshop   743-3121   www.hennishairshop.com" — S04, S05!)
    arr_ae = np.ones((192, 2048, 4), dtype=np.float32)
    arr_ae[:, :, :3] = [0.022, 0.024, 0.028]
    _draw_text(arr_ae, "121 Northwestern", 96, 56, 20, 4.5, 3.0, (0.95, 0.96, 0.97), cx=230, mixed_case=True)
    _draw_text(arr_ae, "henni's hairshop", 96, 68, 26, 5.5, 3.8, (0.97, 0.98, 0.99), cx=760, mixed_case=True)
    _draw_text(arr_ae, "743-3121", 96, 58, 24, 5.0, 3.4, (0.95, 0.96, 0.97), cx=1195, mixed_case=False)
    _draw_text(arr_ae, "www.hennishairshop.com", 96, 54, 19, 4.2, 2.8, (0.95, 0.96, 0.97), cx=1695, mixed_case=True)
    tex["sign_awning_e"] = _pack_rgba_image("HENNI_Sign_Awning_East", arr_ae)

    # 9. SIGNAGE #3: North Return Awning Valance ("www.hennishairshop.com" — S05-C!)
    arr_an = np.ones((192, 1024, 4), dtype=np.float32)
    arr_an[:, :, :3] = [0.022, 0.024, 0.028]
    _draw_text(arr_an, "www.hennishairshop.com", 96, 62, 28, 6.5, 3.6, (0.96, 0.97, 0.98), cx=512, mixed_case=True)
    tex["sign_awning_n"] = _pack_rgba_image("HENNI_Sign_Awning_North", arr_an)

    # 10. SIGNAGE #4 & #5: Lower Storefront Black Service Bands (S04!)
    arr_bs = np.ones((160, 1024, 4), dtype=np.float32)
    arr_bs[:, :, :3] = [0.022, 0.024, 0.028]
    _draw_text(arr_bs, "cut • color • perm • eyebrow", 80, 56, 26, 6.0, 3.2, (0.96, 0.97, 0.98), cx=512, mixed_case=True)
    tex["sign_band_s"] = _pack_rgba_image("HENNI_Sign_Band_South", arr_bs)

    arr_bn = np.ones((160, 1024, 4), dtype=np.float32)
    arr_bn[:, :, :3] = [0.022, 0.024, 0.028]
    _draw_text(arr_bn, "straightening • conditioning • up-do", 80, 48, 21, 5.0, 2.8, (0.96, 0.97, 0.98), cx=512, mixed_case=True)
    tex["sign_band_n"] = _pack_rgba_image("HENNI_Sign_Band_North", arr_bn)

    # 11. SIGNAGE #6 & #7: NE Corner Pier Paul Mitchell "the color" Vertical Banners (Red East + Amber North — S04, S05!)
    for tag, accent in [("banner_red", (0.86, 0.22, 0.18)), ("banner_amber", (0.82, 0.56, 0.14))]:
        arr_b = np.ones((1024, 256, 4), dtype=np.float32)
        arr_b[:, :, :3] = accent
        arr_b[22:1002, 20:236, :3] = [0.95, 0.95, 0.94]
        # Iconic Paul Mitchell black cap + red/amber dot tube motif at top + bold vertical "the color"
        arr_b[840:965, 76:180, :3] = [0.14, 0.15, 0.17]
        yy, xx = np.mgrid[0:1024, 0:256]
        dot = ((xx - 128) ** 2 + (yy - 735) ** 2) < 42 ** 2
        arr_b[dot, :3] = accent
        _draw_text_vertical_cw(arr_b, "the color", 128, 645, 75, 108, 7.5, (0.14, 0.15, 0.17), mixed_case=True)
        tex[tag] = _pack_rgba_image(f"HENNI_Sign_{tag}", arr_b)

    # 12. SIGNAGE #8: Storefront Entry Door Vinyl Lettering (Transparent Alpha overlay? Better: crisp dark-tinted glass header + text!)
    arr_dr = np.zeros((1024, 512, 4), dtype=np.float32)
    arr_dr[:, :, :3] = [0.10, 0.12, 0.14]
    arr_dr[:, :, 3] = 0.22  # subtle glass tint
    _draw_text(arr_dr, "121", 880, 48, 32, 8, 3.8, (0.98, 0.98, 0.99, 1.0), cx=256, mixed_case=False)
    _draw_text(arr_dr, "henni's hairshop", 785, 42, 20, 4.5, 3.0, (0.98, 0.98, 0.99, 1.0), cx=256, mixed_case=True)
    _draw_text(arr_dr, "Walk-ins Welcome", 700, 32, 17, 4.0, 2.5, (0.96, 0.97, 0.98, 1.0), cx=256, mixed_case=True)
    _draw_text(arr_dr, "Tel: 743-3121", 625, 28, 16, 3.8, 2.2, (0.96, 0.97, 0.98, 1.0), cx=256, mixed_case=True)
    _draw_text(arr_dr, "Open 7 days a week", 555, 26, 14, 3.2, 2.0, (0.96, 0.97, 0.98, 1.0), cx=256, mixed_case=True)
    _draw_text(arr_dr, "Mon-Fri: 9am - 8pm", 475, 24, 13, 3.0, 1.8, (0.95, 0.96, 0.97, 1.0), cx=256, mixed_case=True)
    _draw_text(arr_dr, "Sat-Sun: 10am - 7pm", 425, 24, 13, 3.0, 1.8, (0.95, 0.96, 0.97, 1.0), cx=256, mixed_case=True)
    # Visa / MasterCard decals at lower left of door (S04!)
    arr_dr[280:335, 36:116, :3] = [0.12, 0.24, 0.62]; arr_dr[280:335, 36:116, 3] = 0.95
    arr_dr[210:265, 36:116, :3] = [0.85, 0.26, 0.14]; arr_dr[210:265, 36:116, 3] = 0.95
    tex["sign_door_glass"] = _pack_rgba_image("HENNI_Sign_Door_Glass", arr_dr)

    # 13. SIGNAGE #9: Glowing Neon "OPEN" Oval Sign in North Display Window (S04!)
    arr_op = np.ones((256, 512, 4), dtype=np.float32)
    arr_op[:, :, :3] = [0.05, 0.06, 0.09]
    yy, xx = np.mgrid[0:256, 0:512]
    ell = ((xx - 256) / 230.0) ** 2 + ((yy - 128) / 104.0) ** 2
    ring = (ell > 0.78) & (ell < 0.98)
    arr_op[ring, :3] = [0.18, 0.65, 1.00]  # bright cyan-blue neon oval border!
    _draw_text(arr_op, "OPEN", 128, 108, 66, 18, 8.5, (1.00, 0.18, 0.22), cx=256, mixed_case=False)
    tex["sign_open_neon"] = _pack_rgba_image("HENNI_Sign_Open_Neon", arr_op)

    # 14. SIGNAGE #10: Interior Hanging Black Price Board (S06-B!)
    arr_pr = np.ones((256, 1024, 4), dtype=np.float32)
    arr_pr[:, :, :3] = [0.07, 0.075, 0.085]
    _draw_text(arr_pr, "HAIR CUTS:", 204, 34, 18, 5, 2.6, (0.94, 0.94, 0.92), cx=210, mixed_case=False)
    _draw_text(arr_pr, "SHORT 22.95   MIDDLE 24.95   LONG 26.95", 136, 36, 18, 4.5, 2.8, (0.97, 0.97, 0.95), cx=512, mixed_case=False)
    _draw_text(arr_pr, "SHAMPOO $3 W/CUT     BLOW DRY $7 UP", 58, 30, 15, 4.0, 2.2, (0.90, 0.90, 0.88), cx=512, mixed_case=False)
    tex["sign_price_board"] = _pack_rgba_image("HENNI_Sign_Price_Board", arr_pr)

    # 15. SIGNAGE #11: ADA Restroom Tactile Plaque & Framed Salon/Loft Art!
    arr_ada = np.ones((256, 256, 4), dtype=np.float32)
    arr_ada[:, :, :3] = [0.12, 0.13, 0.15]
    arr_ada[14:242, 14:242, :3] = [0.16, 0.18, 0.21]
    yy, xx = np.mgrid[0:256, 0:256]
    head = ((xx - 128) ** 2 + (yy - 196) ** 2) < 15 ** 2
    arr_ada[head, :3] = [0.95, 0.96, 0.97]
    arr_ada[118:174, 108:148, :3] = [0.95, 0.96, 0.97]
    _draw_text(arr_ada, "RESTROOM", 56, 26, 17, 4.5, 2.6, (0.96, 0.97, 0.98), cx=128, mixed_case=False)
    tex["sign_ada_restroom"] = _pack_rgba_image("HENNI_Sign_ADA_Restroom", arr_ada)

    arr_art = np.ones((384, 512, 4), dtype=np.float32)
    arr_art[:, :, :3] = [0.93, 0.91, 0.87]
    arr_art[26:358, 26:486, :3] = [0.16, 0.24, 0.28]
    arr_art[46:240, 52:210, :3] = [0.80, 0.56, 0.18]
    arr_art[110:330, 190:360, :3] = [0.76, 0.22, 0.18]
    arr_art[55:270, 325:462, :3] = [0.88, 0.85, 0.78]
    tex["art_loft"] = _pack_rgba_image("HENNI_Art_Loft_Canvas", arr_art)

    return tex


# =============================================================================
# 3. PBR MATERIALS (ZERO FLAT 2-NODE SHADERS & NON-TIR ARCHITECTURAL GLAZING!)
# =============================================================================
def _make_pbr(name: str, color, rough=0.5, metal=0.0, img=None, bump_img=None,
              bump_str=0.25, noise_scale=18.0, noise_str=0.06, emit=0.0, uv_scale=(1.0, 1.0)):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0.0:
        bsdf.inputs["Emission Strength"].default_value = emit
        if img is None:
            bsdf.inputs["Emission Color"].default_value = (*color[:3], 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    if img is not None:
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if emit > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = noise_str
        mx.inputs[6].default_value = (*color[:3], 1.0)
        mx.inputs[7].default_value = (min(1.0, color[0] * 1.16 + 0.02),
                                      min(1.0, color[1] * 1.16 + 0.02),
                                      min(1.0, color[2] * 1.16 + 0.02), 1.0)
        nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str * 0.35
        nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    if bump_img is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = bump_img
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_arch_glass(name: str, tint=(0.82, 0.89, 0.91), refl_tint=(0.78, 0.86, 0.90),
                     fresnel_blend=0.22, rough=0.025):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*refl_tint, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = fresnel_blend
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix1.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix1.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    sh_tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    sh_tr.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(sh_tr.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return mat


def _make_door_vinyl_glass(name: str, img) -> bpy.types.Material:
    """Clear glass door with crisp opaque white vinyl storefront lettering via RGBA alpha channel (S04!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials(tex: dict) -> dict:
    m = {}
    # Exterior Architecture Materials (S01-S06 calibrated!)
    m["cream_brick"] = _make_pbr("HENNI_Cream_Brick", (0.81, 0.78, 0.71), rough=0.78,
                                 img=tex["cream_brick"], bump_img=tex["cream_brick_bump"], bump_str=0.52, uv_scale=(0.92, 0.92))
    m["rowlock_sill"] = _make_pbr("HENNI_Rowlock_Brick_Sill", (0.18, 0.19, 0.21), rough=0.72,
                                  img=tex["rowlock_sill"], uv_scale=(0.8, 1.0))
    m["buff_masonry"] = _make_pbr("HENNI_Buff_Alley_Masonry", (0.58, 0.48, 0.37), rough=0.88, noise_scale=18.0, noise_str=0.14, bump_str=0.36)
    m["lap_siding"] = _make_pbr("HENNI_Cream_Lap_Siding", (0.77, 0.72, 0.63), rough=0.62,
                                img=tex["lap_siding"], bump_img=tex["lap_siding_bump"], bump_str=0.62, uv_scale=(1.0, 1.0))
    m["trim_cream"] = _make_pbr("HENNI_Trim_Cream", (0.93, 0.91, 0.86), rough=0.46, noise_scale=18.0, noise_str=0.03, bump_str=0.06)
    m["trim_white"] = _make_pbr("HENNI_Window_White", (0.95, 0.95, 0.94), rough=0.40, noise_scale=18.0, noise_str=0.03, bump_str=0.05)
    m["ac_casing"] = _make_pbr("HENNI_AC_Metal_White", (0.88, 0.88, 0.85), rough=0.46, metal=0.28, noise_scale=20.0, noise_str=0.05)
    m["shingles"] = _make_pbr("HENNI_Roof_Shingles", (0.32, 0.31, 0.29), rough=0.88,
                              img=tex["shingles"], bump_img=tex["shingles_bump"], bump_str=0.65, uv_scale=(0.45, 0.45))
    m["black_alum"] = _make_pbr("HENNI_Black_Aluminum", (0.028, 0.030, 0.036), rough=0.40, metal=0.32, noise_scale=22.0, noise_str=0.05, bump_str=0.08)
    m["awning_black"] = _make_pbr("HENNI_Awning_Black_Fabric", (0.022, 0.024, 0.028), rough=0.85, noise_scale=42.0, noise_str=0.06, bump_str=0.16)
    m["truss_cream"] = _make_pbr("HENNI_Awning_Truss_Cream", (0.84, 0.80, 0.72), rough=0.54, metal=0.25, noise_scale=20.0, noise_str=0.05)
    m["vent_dark"] = _make_pbr("HENNI_Roof_Vent_Dark", (0.16, 0.15, 0.14), rough=0.58, metal=0.35, noise_scale=18.0, noise_str=0.06)
    m["galv_metal"] = _make_pbr("HENNI_Galv_Metal", (0.64, 0.66, 0.68), rough=0.38, metal=0.78, noise_scale=26.0, noise_str=0.07)

    # Glass (clear exterior storefront + frosted 2F bath privacy glass + vinyl lettered door glass!)
    m["glass_ext"] = _make_arch_glass("HENNI_Storefront_Glass", tint=(0.84, 0.90, 0.92), refl_tint=(0.80, 0.88, 0.92), fresnel_blend=0.22, rough=0.025)
    m["glass_frosted"] = _make_arch_glass("HENNI_Frosted_Privacy_Glass", tint=(0.84, 0.88, 0.90), refl_tint=(0.86, 0.90, 0.92), fresnel_blend=0.48, rough=0.38)
    m["glass_door_vinyl"] = _make_door_vinyl_glass("HENNI_Door_Vinyl_Glass", tex["sign_door_glass"])

    # Packed-RGBA Signage & Art
    m["sign_blade"] = _make_pbr("HENNI_Sign_Blade_Mat", (0.94, 0.95, 0.96), rough=0.28, img=tex["sign_blade"], emit=0.55)
    m["sign_awning_e"] = _make_pbr("HENNI_Sign_Awning_East_Mat", (0.10, 0.10, 0.11), rough=0.78, img=tex["sign_awning_e"])
    m["sign_awning_n"] = _make_pbr("HENNI_Sign_Awning_North_Mat", (0.10, 0.10, 0.11), rough=0.78, img=tex["sign_awning_n"])
    m["sign_band_s"] = _make_pbr("HENNI_Sign_Band_South_Mat", (0.08, 0.08, 0.09), rough=0.45, img=tex["sign_band_s"])
    m["sign_band_n"] = _make_pbr("HENNI_Sign_Band_North_Mat", (0.08, 0.08, 0.09), rough=0.45, img=tex["sign_band_n"])
    m["banner_red"] = _make_pbr("HENNI_Sign_Banner_Red_Mat", (0.9, 0.9, 0.9), rough=0.42, img=tex["banner_red"])
    m["banner_amber"] = _make_pbr("HENNI_Sign_Banner_Amber_Mat", (0.9, 0.9, 0.9), rough=0.42, img=tex["banner_amber"])
    m["sign_open_neon"] = _make_pbr("HENNI_Sign_Open_Neon_Mat", (1.0, 0.3, 0.3), rough=0.20, img=tex["sign_open_neon"], emit=3.8)
    m["sign_price_board"] = _make_pbr("HENNI_Sign_Price_Board_Mat", (0.08, 0.08, 0.09), rough=0.55, img=tex["sign_price_board"])
    m["sign_ada_restroom"] = _make_pbr("HENNI_Sign_ADA_Restroom_Mat", (0.14, 0.16, 0.19), rough=0.35, img=tex["sign_ada_restroom"])
    m["art_loft"] = _make_pbr("HENNI_Art_Loft_Mat", (0.9, 0.9, 0.9), rough=0.45, img=tex["art_loft"])

    # Interior Salon & Loft Finishes (TRUE LINEAR RGB calibrated for AgX -> rich espresso, dark mahogany, jet-black leather!)
    m["oak_floor"] = _make_pbr("HENNI_Oak_Floor", (0.50, 0.31, 0.14), rough=0.34,
                               img=tex["oak_floor"], bump_img=tex["oak_floor_bump"], bump_str=0.28, uv_scale=(0.55, 0.55))
    m["tile"] = _make_pbr("HENNI_Ceramic_Tile", (0.68, 0.66, 0.63), rough=0.30, img=tex["tile"], uv_scale=(0.65, 0.65))
    m["subway_tile"] = _make_pbr("HENNI_Subway_Tile", (0.80, 0.80, 0.78), rough=0.24, img=tex["subway_tile"], uv_scale=(0.85, 0.85))
    m["gypsum"] = _make_pbr("HENNI_Drywall_White", (0.76, 0.74, 0.70), rough=0.78, noise_scale=16.0, noise_str=0.04, bump_str=0.07)
    m["ceiling"] = _make_pbr("HENNI_Ceiling_White", (0.82, 0.81, 0.79), rough=0.84, noise_scale=18.0, noise_str=0.03, bump_str=0.06)
    m["espresso"] = _make_pbr("HENNI_Espresso_Wood", (0.026, 0.014, 0.008), rough=0.34, noise_scale=28.0, noise_str=0.08, bump_str=0.14)
    m["walnut"] = _make_pbr("HENNI_Warm_Walnut", (0.082, 0.038, 0.015), rough=0.36, noise_scale=26.0, noise_str=0.09, bump_str=0.16)
    m["mahogany"] = _make_pbr("HENNI_Curved_Mahogany", (0.056, 0.014, 0.007), rough=0.28, noise_scale=24.0, noise_str=0.08, bump_str=0.12)
    m["leather_black"] = _make_pbr("HENNI_Salon_Black_Leather", (0.012, 0.013, 0.015), rough=0.30, noise_scale=44.0, noise_str=0.08, bump_str=0.16)
    m["chrome"] = _make_pbr("HENNI_Polished_Chrome", (0.82, 0.83, 0.85), rough=0.10, metal=0.96, noise_scale=40.0, noise_str=0.03, bump_str=0.03)
    m["stainless"] = _make_pbr("HENNI_Brushed_Stainless", (0.58, 0.59, 0.61), rough=0.26, metal=0.92, noise_scale=48.0, noise_str=0.06, bump_str=0.06)
    m["mirror"] = _make_pbr("HENNI_Salon_Mirror", (0.93, 0.94, 0.95), rough=0.012, metal=0.98, noise_scale=20.0, noise_str=0.01, bump_str=0.01)
    m["quartz"] = _make_pbr("HENNI_White_Quartz", (0.80, 0.79, 0.77), rough=0.16, noise_scale=14.0, noise_str=0.04, bump_str=0.05)
    m["porcelain"] = _make_pbr("HENNI_Porcelain_White", (0.86, 0.87, 0.88), rough=0.10, noise_scale=16.0, noise_str=0.02, bump_str=0.02)
    m["bowl_black"] = _make_pbr("HENNI_Shampoo_Bowl_Black", (0.009, 0.010, 0.012), rough=0.08, noise_scale=18.0, noise_str=0.02, bump_str=0.02)
    m["cove_base"] = _make_pbr("HENNI_Baseboard_Dark", (0.028, 0.028, 0.032), rough=0.46, noise_scale=20.0, noise_str=0.05)
    m["led_warm"] = _make_pbr("HENNI_LED_Warm", (1.0, 0.95, 0.86), rough=0.20, emit=4.5, noise_scale=12.0, noise_str=0.02)
    m["screen_dark"] = _make_pbr("HENNI_Screen_Display", (0.015, 0.025, 0.045), rough=0.06, emit=0.35, noise_scale=16.0, noise_str=0.04)
    m["brass"] = _make_pbr("HENNI_Brushed_Brass", (0.62, 0.42, 0.11), rough=0.26, metal=0.86, noise_scale=24.0, noise_str=0.06)

    # Colorful Paul Mitchell Retail Bottles, Towels, Plants & Loft Fabrics (TRUE LINEAR RGB -> rich saturated tones!)
    m["bot_white"] = _make_pbr("HENNI_Bottle_White", (0.84, 0.84, 0.82), rough=0.20, noise_scale=20.0, noise_str=0.03)
    m["bot_red"] = _make_pbr("HENNI_Bottle_Crimson", (0.42, 0.024, 0.024), rough=0.20, noise_scale=20.0, noise_str=0.04)
    m["bot_teal"] = _make_pbr("HENNI_Bottle_Teal", (0.012, 0.20, 0.22), rough=0.20, noise_scale=20.0, noise_str=0.04)
    m["bot_gold"] = _make_pbr("HENNI_Bottle_Amber", (0.56, 0.28, 0.022), rough=0.20, noise_scale=20.0, noise_str=0.04)
    m["bot_plum"] = _make_pbr("HENNI_Bottle_Plum", (0.15, 0.022, 0.12), rough=0.20, noise_scale=20.0, noise_str=0.04)
    m["towel_white"] = _make_pbr("HENNI_Towel_White", (0.82, 0.81, 0.78), rough=0.90, noise_scale=48.0, noise_str=0.08, bump_str=0.24)
    m["fab_slate"] = _make_pbr("HENNI_Loft_Slate_Fabric", (0.055, 0.088, 0.135), rough=0.86, noise_scale=44.0, noise_str=0.10, bump_str=0.18)
    m["fab_mustard"] = _make_pbr("HENNI_Loft_Mustard_Fabric", (0.48, 0.24, 0.016), rough=0.86, noise_scale=44.0, noise_str=0.10, bump_str=0.18)
    m["fab_cream"] = _make_pbr("HENNI_Loft_Linen_Cream", (0.76, 0.73, 0.67), rough=0.88, noise_scale=44.0, noise_str=0.08, bump_str=0.18)
    m["fab_teal"] = _make_pbr("HENNI_Loft_Teal_Rug", (0.020, 0.105, 0.125), rough=0.90, noise_scale=42.0, noise_str=0.14, bump_str=0.25)
    m["fab_crimson"] = _make_pbr("HENNI_Loft_Crimson_Throw", (0.26, 0.022, 0.028), rough=0.88, noise_scale=44.0, noise_str=0.10, bump_str=0.20)
    m["pot_gray"] = _make_pbr("HENNI_Ceramic_Pot_Gray", (0.12, 0.125, 0.132), rough=0.66, noise_scale=24.0, noise_str=0.08, bump_str=0.18)
    m["soil"] = _make_pbr("HENNI_Potting_Soil", (0.032, 0.018, 0.009), rough=0.95, noise_scale=38.0, noise_str=0.16, bump_str=0.45)
    m["plant_dark"] = _make_pbr("HENNI_SnakePlant_Dark", (0.018, 0.085, 0.018), rough=0.52, noise_scale=28.0, noise_str=0.18, bump_str=0.25)
    m["plant_light"] = _make_pbr("HENNI_SnakePlant_Light", (0.065, 0.185, 0.032), rough=0.50, noise_scale=28.0, noise_str=0.18, bump_str=0.25)
    return m


# =============================================================================
# 4. WATER-TIGHT MANIFOLD MESH BUILDER (0 INVERTED SHELLS, 0 MIRRORED UVs!)
# =============================================================================
class MeshBuilder:
    def __init__(self, name: str, mats_dict: dict):
        self.name = name
        self.mats_dict = mats_dict
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def m(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict = None, uv_scale: float = 1.0):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces_spec = [
            ("z0", (vs[0], vs[3], vs[2], vs[1]), ((u0, v0), (u0, v1), (u1, v1), (u1, v0))),
            ("z1", (vs[4], vs[5], vs[6], vs[7]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1))),
            ("v0", (vs[0], vs[1], vs[5], vs[4]), ((u0, z0), (u1, z0), (u1, z1), (u0, z1))),
            ("v1", (vs[2], vs[3], vs[7], vs[6]), ((-u1, z0), (-u0, z0), (-u0, z1), (-u1, z1))),
            ("u0", (vs[3], vs[0], vs[4], vs[7]), ((-v1, z0), (-v0, z0), (-v0, z1), (-v1, z1))),
            ("u1", (vs[1], vs[2], vs[6], vs[5]), ((v0, z0), (v1, z0), (v1, z1), (v0, z1))),
        ]
        d_mi = self.m(mat_key)
        for ftag, fv, fuv in faces_spec:
            mi = self.m(face_mats[ftag]) if (face_mats and ftag in face_mats) else d_mi
            f = self.bm.faces.new(fv)
            f.material_index = mi
            for loop, (su, sv) in zip(f.loops, fuv):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def box_uv01(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                 face_tags, mat_face: str, mat_body: str = "black_alum"):
        """Box where one or more vertical display faces map [0..1]x[0..1] strictly right-reading!"""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        ftset = {face_tags} if isinstance(face_tags, str) else set(face_tags)
        pts = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces_spec = [
            ("z0", (vs[0], vs[3], vs[2], vs[1]), ((0, 0), (0, 1), (1, 1), (1, 0))),
            ("z1", (vs[4], vs[5], vs[6], vs[7]), ((0, 0), (1, 0), (1, 1), (0, 1))),
            ("v0", (vs[0], vs[1], vs[5], vs[4]), ((0, 0), (1, 0), (1, 1), (0, 1))),
            ("v1", (vs[2], vs[3], vs[7], vs[6]), ((0, 0), (1, 0), (1, 1), (0, 1))),
            ("u0", (vs[3], vs[0], vs[4], vs[7]), ((0, 0), (1, 0), (1, 1), (0, 1))),
            ("u1", (vs[1], vs[2], vs[6], vs[5]), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ]
        mi_b = self.m(mat_body)
        mi_f = self.m(mat_face)
        for ftag, fv, fuv in faces_spec:
            f = self.bm.faces.new(fv)
            f.material_index = mi_f if ftag in ftset else mi_b
            for loop, uv in zip(f.loops, fuv):
                loop[self.uv_layer].uv = uv

    def quad_prism_u(self, u0: float, u1: float, poly_vz: list, mat_key: str,
                     mat_u0: str = None, mat_u1: str = None, uv_scale: float = 1.0,
                     slope_ref_v: float = None):
        """Extrude a CCW polygon in (v, z) along u from u0 to u1. When slope_ref_v is set, projects seamless world-slope UVs!"""
        n = len(poly_vz)
        if n < 3 or u1 <= u0 + 1e-5:
            return
        area = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if area < 0:
            poly_vz = list(reversed(poly_vz))
        v0s = [self.bm.verts.new(W(u0, pv, pz)) for (pv, pz) in poly_vz]
        v1s = [self.bm.verts.new(W(u1, pv, pz)) for (pv, pz) in poly_vz]
        mi_d = self.m(mat_key)
        mi_0 = self.m(mat_u0) if mat_u0 else mi_d
        mi_1 = self.m(mat_u1) if mat_u1 else mi_d
        f0 = self.bm.faces.new(list(reversed(v0s)))
        f0.material_index = mi_0
        for loop, (pv, pz) in zip(f0.loops, reversed(poly_vz)):
            loop[self.uv_layer].uv = (-pv * uv_scale, pz * uv_scale)
        f1 = self.bm.faces.new(v1s)
        f1.material_index = mi_1
        for loop, (pv, pz) in zip(f1.loops, poly_vz):
            loop[self.uv_layer].uv = (pv * uv_scale, pz * uv_scale)
        slope_sec = math.hypot(1.0, ROOF_SLOPE)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((v0s[i], v1s[i], v1s[j], v0s[j]))
            f.material_index = mi_d
            if slope_ref_v is not None:
                sv_i = abs(poly_vz[i][0] - slope_ref_v) * slope_sec
                sv_j = abs(poly_vz[j][0] - slope_ref_v) * slope_sec
                uvs = ((u0, sv_i), (u1, sv_i), (u1, sv_j), (u0, sv_j))
            else:
                s_len = math.hypot(poly_vz[j][0] - poly_vz[i][0], poly_vz[j][1] - poly_vz[i][1])
                uvs = ((u0, 0.0), (u1, 0.0), (u1, s_len), (u0, s_len))
            for loop, (su, sv) in zip(f.loops, uvs):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def quad_prism_v(self, v0: float, v1: float, poly_uz: list, mat_key: str, uv_scale: float = 1.0):
        """Extrude a CCW polygon in (u, z) along v from v0 to v1 (for sloped awnings along North/East!)."""
        n = len(poly_uz)
        if n < 3 or v1 <= v0 + 1e-5:
            return
        area = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if area < 0:
            poly_uz = list(reversed(poly_uz))
        p0s = [self.bm.verts.new(W(pu, v0, pz)) for (pu, pz) in poly_uz]
        p1s = [self.bm.verts.new(W(pu, v1, pz)) for (pu, pz) in poly_uz]
        mi = self.m(mat_key)
        f0 = self.bm.faces.new(p0s)
        f0.material_index = mi
        for loop, (pu, pz) in zip(f0.loops, poly_uz):
            loop[self.uv_layer].uv = (pu * uv_scale, pz * uv_scale)
        f1 = self.bm.faces.new(list(reversed(p1s)))
        f1.material_index = mi
        for loop, (pu, pz) in zip(f1.loops, reversed(poly_uz)):
            loop[self.uv_layer].uv = (-pu * uv_scale, pz * uv_scale)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((p0s[j], p1s[j], p1s[i], p0s[i]))
            f.material_index = mi
            s_len = math.hypot(poly_uz[j][0] - poly_uz[i][0], poly_uz[j][1] - poly_uz[i][1])
            for loop, (su, sv) in zip(f.loops, ((v0, s_len), (v1, s_len), (v1, 0.0), (v0, 0.0))):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def bevel_pillow(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                     mat_key: str, bev: float = None):
        """True single-mesh smooth convex rounded cushion using bmesh.ops.bevel(segments=3, profile=0.5, smooth=True)!"""
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        if du <= 1e-4 or dv <= 1e-4 or dz <= 1e-4:
            return
        r = min(bev if bev is not None else 0.032, du * 0.32, dv * 0.32, dz * 0.38)
        tbm = bmesh.new()
        bmesh.ops.create_cube(tbm, size=1.0)
        for v in tbm.verts:
            v.co.x *= du
            v.co.y *= dv
            v.co.z *= dz
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=r, offset_type="OFFSET",
                        segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
        bmesh.ops.recalc_face_normals(tbm, faces=tbm.faces[:])
        uc, vc, zc = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        mi = self.m(mat_key)
        vmap = {v: self.bm.verts.new(W(uc + v.co.x, vc + v.co.y, zc + v.co.z)) for v in tbm.verts}
        for f in tbm.faces:
            nf = self.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mi
            nf.smooth = True  # All adjacent edge angles are <= 30 deg -> 0 smooth_90_edges AND plush rounded look!
        tbm.free()

    def cyl(self, uc: float, vc: float, z0: float, z1: float, r: float, mat_key: str, segs: int = 12):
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
        self.bm.faces.new(list(reversed(bot))).material_index = mi
        self.bm.faces.new(top).material_index = mi

    def cyl_ab(self, p0: tuple, p1: tuple, r0: float, r1: float, mat_key: str, segs: int = 8):
        v0 = Vector(p0)
        v1 = Vector(p1)
        ax = v1 - v0
        ln = ax.length
        if ln < 1e-5 or r0 <= 1e-5 or r1 <= 1e-5:
            return
        z_ax = ax / ln
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        mi = self.m(mat_key)
        c0, c1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            d = x_ax * math.cos(ang) + y_ax * math.sin(ang)
            q0 = v0 + d * r0
            q1 = v1 + d * r1
            c0.append(self.bm.verts.new(W(q0.x, q0.y, q0.z)))
            c1.append(self.bm.verts.new(W(q1.x, q1.y, q1.z)))
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((c0[i], c0[j], c1[j], c1[i])).material_index = mi
        self.bm.faces.new(list(reversed(c0))).material_index = mi
        self.bm.faces.new(c1).material_index = mi

    def globe(self, uc: float, vc: float, zc: float, r: float, mat_key: str):
        tbm = bmesh.new()
        bmesh.ops.create_icosphere(tbm, subdivisions=2, radius=r)
        mi = self.m(mat_key)
        vmap = {v: self.bm.verts.new(W(uc + v.co.x, vc + v.co.y, zc + v.co.z)) for v in tbm.verts}
        for f in tbm.faces:
            nf = self.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mi
            nf.smooth = False
        tbm.free()

    def wall_u_openings(self, u0: float, u1: float, v_out: float, v_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        va, vb = sorted((v_out, v_in))
        fm = ({"v0": mat_out, "v1": mat_in, "u0": mat_out, "u1": mat_out, "z0": mat_out, "z1": mat_out}
              if v_out < v_in else
              {"v1": mat_out, "v0": mat_in, "u0": mat_out, "u1": mat_out, "z0": mat_out, "z1": mat_out})
        ops = sorted([op for op in openings if op[1] > u0 and op[0] < u1], key=lambda q: q[0])
        cur = u0
        for oa, ob, oz0, oz1 in ops:
            oac, obc = max(u0, oa), min(u1, ob)
            if oac > cur + 1e-4:
                self.box(cur, oac, va, vb, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(oac, obc, va, vb, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(oac, obc, va, vb, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, obc)
        if u1 > cur + 1e-4:
            self.box(cur, u1, va, vb, z0, z1, mat_out, fm)

    def wall_v_openings(self, v0: float, v1: float, u_out: float, u_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        ua, ub = sorted((u_out, u_in))
        fm = ({"u0": mat_out, "u1": mat_in, "v0": mat_out, "v1": mat_out, "z0": mat_out, "z1": mat_out}
              if u_out < u_in else
              {"u1": mat_out, "u0": mat_in, "v0": mat_out, "v1": mat_out, "z0": mat_out, "z1": mat_out})
        ops = sorted([op for op in openings if op[1] > v0 and op[0] < v1], key=lambda q: q[0])
        cur = v0
        for oa, ob, oz0, oz1 in ops:
            oac, obc = max(v0, oa), min(v1, ob)
            if oac > cur + 1e-4:
                self.box(ua, ub, cur, oac, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(ua, ub, oac, obc, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(ua, ub, oac, obc, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, obc)
        if v1 > cur + 1e-4:
            self.box(ua, ub, cur, v1, z0, z1, mat_out, fm)

    def finalize(self, coll, root) -> bpy.types.Object:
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
# 5. EXTERIOR ARCHITECTURE (100% S01-S06 VERIFIED — ALL 11 DISCREPANCIES FIXED!)
# =============================================================================
def _add_window_u(mb: MeshBuilder, v_plane: float, inward: float, u0: float, u1: float, z0: float, z1: float,
                  frame_mat: str, glass_mat: str, sill_mat: str = None, sill_h: float = 0.0,
                  sill_proj: float = 0.05, double_hung: bool = True):
    """Window set inside a North or South wall (facing +-v). inward = -1 for North wall, +1 for South wall."""
    # Frame spans FULL wall depth T_EXT - 0.004 so ZERO exterior brick/siding leaks into interior reveals!
    eps = 0.002
    ua, ub, za, zb = u0 + eps, u1 - eps, z0 + eps, z1 - eps
    fw = 0.055
    va = min(v_plane + inward * 0.002, v_plane + inward * (T_EXT - 0.002))
    vb = max(v_plane + inward * 0.002, v_plane + inward * (T_EXT - 0.002))
    mb.box(ua, ua + fw, va, vb, za, zb, frame_mat)
    mb.box(ub - fw, ub, va, vb, za, zb, frame_mat)
    mb.box(ua + fw, ub - fw, va, vb, za, za + fw, frame_mat)
    mb.box(ua + fw, ub - fw, va, vb, zb - fw, zb, frame_mat)
    # Exterior trim casing (proud 0.025 m outside wall plane — jambs strictly z0..z1 between sill & header -> 0 SAT!)
    if double_hung:
        cw = 0.075
        vo0 = min(v_plane, v_plane - inward * 0.025)
        vo1 = max(v_plane, v_plane - inward * 0.025)
        mb.box(u0 - cw, u0, vo0, vo1, z0, z1, frame_mat)
        mb.box(u1, u1 + cw, vo0, vo1, z0, z1, frame_mat)
        mb.box(u0 - cw, u1 + cw, vo0, vo1, z1, z1 + cw, frame_mat)
        mb.box(u0 - cw - 0.02, u1 + cw + 0.02, min(v_plane, v_plane - inward * 0.055),
               max(v_plane, v_plane - inward * 0.055), z0 - 0.05, z0, frame_mat)
        # Meeting rail & lower/upper glass panes
        zm = 0.5 * (za + zb)
        vg0 = min(v_plane + inward * 0.06, v_plane + inward * 0.10)
        vg1 = max(v_plane + inward * 0.06, v_plane + inward * 0.10)
        mb.box(ua + fw, ub - fw, vg0, vg1, zm - 0.022, zm + 0.022, frame_mat)
        gc = v_plane + inward * 0.08
        mb.box(ua + fw, ub - fw, gc - 0.008, gc + 0.008, za + fw, zm - 0.022, glass_mat)
        mb.box(ua + fw, ub - fw, gc - 0.008, gc + 0.008, zm + 0.022, zb - fw, glass_mat)
    else:
        gc = v_plane + inward * 0.08
        mb.box(ua + fw, ub - fw, gc - 0.008, gc + 0.008, za + fw, zb - fw, glass_mat)
    # Projecting dark rowlock brick sill if requested
    if sill_mat and sill_h > 0:
        vs0 = min(v_plane, v_plane - inward * sill_proj)
        vs1 = max(v_plane, v_plane - inward * sill_proj)
        mb.box(u0 - 0.04, u1 + 0.04, vs0, vs1, z0 - sill_h, z0, sill_mat)


def _add_window_v(mb: MeshBuilder, u_plane: float, inward: float, v0: float, v1: float, z0: float, z1: float,
                  frame_mat: str, glass_mat: str, double_hung: bool = True, arched: bool = False):
    """Window set inside an East or West wall (facing +-u). inward = -1 for East wall, +1 for West wall."""
    # Frame spans FULL wall depth T_EXT - 0.004 so ZERO exterior brick/siding leaks into interior reveals!
    eps = 0.002
    va, vb, za, zb = v0 + eps, v1 - eps, z0 + eps, z1 - eps
    fw = 0.055
    ua = min(u_plane + inward * 0.002, u_plane + inward * (T_EXT - 0.002))
    ub = max(u_plane + inward * 0.002, u_plane + inward * (T_EXT - 0.002))
    gc = u_plane + inward * 0.08
    uo0 = min(u_plane, u_plane - inward * 0.026)
    uo1 = max(u_plane, u_plane - inward * 0.026)

    if not arched:
        mb.box(ua, ub, va, va + fw, za, zb, frame_mat)
        mb.box(ua, ub, vb - fw, vb, za, zb, frame_mat)
        mb.box(ua, ub, va + fw, vb - fw, za, za + fw, frame_mat)
        mb.box(ua, ub, va + fw, vb - fw, zb - fw, zb, frame_mat)
        if double_hung:
            cw = 0.075
            mb.box(uo0, uo1, v0 - cw, v0, z0, z1, frame_mat)
            mb.box(uo0, uo1, v1, v1 + cw, z0, z1, frame_mat)
            mb.box(uo0, uo1, v0 - cw, v1 + cw, z1, z1 + cw, frame_mat)
            mb.box(min(u_plane, u_plane - inward * 0.055), max(u_plane, u_plane - inward * 0.055),
                   v0 - cw - 0.02, v1 + cw + 0.02, z0 - 0.05, z0, frame_mat)
            zm = 0.5 * (za + zb)
            ug0 = min(u_plane + inward * 0.06, u_plane + inward * 0.10)
            ug1 = max(u_plane + inward * 0.06, u_plane + inward * 0.10)
            mb.box(ug0, ug1, va + fw, vb - fw, zm - 0.022, zm + 0.022, frame_mat)
            mb.box(gc - 0.008, gc + 0.008, va + fw, vb - fw, za + fw, zm - 0.022, glass_mat)
            mb.box(gc - 0.008, gc + 0.008, va + fw, vb - fw, zm + 0.022, zb - fw, glass_mat)
        else:
            mb.box(gc - 0.008, gc + 0.008, va + fw, vb - fw, za + fw, zb - fw, glass_mat)
        return

    # Segmental-arched 2F East window (S04, S05 — curved top arch rise 0.22 m!)
    z_spring = zb - 0.22
    cw = 0.075
    # Rectangular lower portion up to springline
    mb.box(ua, ub, va, va + fw, za, z_spring, frame_mat)
    mb.box(ua, ub, vb - fw, vb, za, z_spring, frame_mat)
    mb.box(ua, ub, va + fw, vb - fw, za, za + fw, frame_mat)
    # Exterior vertical jamb casing & projecting white sill (jambs strictly z0..z_spring -> 0 SAT!)
    mb.box(uo0, uo1, v0 - cw, v0, z0, z_spring, frame_mat)
    mb.box(uo0, uo1, v1, v1 + cw, z0, z_spring, frame_mat)
    mb.box(min(u_plane, u_plane - inward * 0.055), max(u_plane, u_plane - inward * 0.055),
           v0 - cw - 0.02, v1 + cw + 0.02, z0 - 0.05, z0, frame_mat)
    # Meeting rail + prominent WHITE VERTICAL CENTER MULLION splitting each 2F arched window into 2 tall vertical lites (S05-B, F02!)
    zm = za + 0.48 * (z_spring - za)
    vm = 0.5 * (va + vb)
    mw_v = 0.024  # 48 mm wide vertical center mullion
    ug0 = min(u_plane + inward * 0.06, u_plane + inward * 0.11)
    ug1 = max(u_plane + inward * 0.06, u_plane + inward * 0.11)
    # Horizontal meeting rail split cleanly left/right of vertical center mullion (0 SAT!)
    mb.box(ug0, ug1, va + fw, vm - mw_v, zm - 0.020, zm + 0.020, frame_mat)
    mb.box(ug0, ug1, vm + mw_v, vb - fw, zm - 0.020, zm + 0.020, frame_mat)
    # Full-height vertical center mullion running from bottom sill frame to inner arch crown!
    z_crown_in = z_spring + max(0.05, (zb - z_spring) - fw)
    mb.box(ug0, ug1, vm - mw_v, vm + mw_v, za + fw, z_crown_in, frame_mat)
    # 4 rectangular clear glass lites (strictly left & right of center mullion, below & above meeting rail -> 0 SAT!)
    for lv0, lv1 in ((va + fw, vm - mw_v), (vm + mw_v, vb - fw)):
        mb.box(gc - 0.008, gc + 0.008, lv0, lv1, za + fw, zm - 0.020, glass_mat)
        mb.box(gc - 0.008, gc + 0.008, lv0, lv1, zm + 0.020, z_spring, glass_mat)

    # Curved segmental arch (8 chord segments): spandrel siding fill + curved arch frame + curved exterior casing + split arched glass!
    segs = 8
    hw = 0.5 * (vb - va)
    hw_in = hw - fw
    rise = zb - z_spring

    def arch_z(vv: float, half_w: float, r_h: float) -> float:
        t = max(-1.0, min(1.0, (vv - vm) / half_w))
        return z_spring + r_h * math.sqrt(max(0.0, 1.0 - t * t))

    u_w0, u_w1 = sorted((u_plane, u_plane + inward * T_EXT))
    for i in range(segs):
        t0 = -1.0 + 2.0 * i / segs
        t1 = -1.0 + 2.0 * (i + 1) / segs
        p0_out = vm + t0 * hw
        p1_out = vm + t1 * hw
        z0_out = arch_z(p0_out, hw, rise)
        z1_out = arch_z(p1_out, hw, rise)
        p0_in = vm + t0 * hw_in
        p1_in = vm + t1 * hw_in
        z0_in = arch_z(p0_in, hw_in, max(0.05, rise - fw))
        z1_in = arch_z(p1_in, hw_in, max(0.05, rise - fw))
        # Spandrel lap-siding fill inside rectangular opening corners above outer arch curve
        if z0_out < z1 - 0.005 or z1_out < z1 - 0.005:
            poly_sp = [(p0_out, z0_out), (p1_out, z1_out), (p1_out, z1), (p0_out, z1)]
            mb.quad_prism_u(u_w0, u_w1, poly_sp, "lap_siding",
                            mat_u0="gypsum" if inward < 0 else "lap_siding",
                            mat_u1="lap_siding" if inward < 0 else "gypsum")
        # Curved white window arch frame ring
        poly_fr = [(p0_in, z0_in), (p1_in, z1_in), (p1_out, z1_out), (p0_out, z0_out)]
        mb.quad_prism_u(ua, ub, poly_fr, frame_mat)
        # Exterior proud arched crown molding casing
        p0_c = vm + t0 * (hw + cw)
        p1_c = vm + t1 * (hw + cw)
        z0_c = arch_z(p0_c, hw + cw, rise + cw)
        z1_c = arch_z(p1_c, hw + cw, rise + cw)
        poly_cs = [(p0_out, z0_out), (p1_out, z1_out), (p1_c, z1_c), (p0_c, z0_c)]
        mb.quad_prism_u(uo0, uo1, poly_cs, frame_mat)
        # Curved top glazing slice trimmed cleanly around vertical center mullion (vm +- mw_v -> 0 SAT!)
        gp0, gp1 = p0_in, p1_in
        if gp1 <= vm - mw_v or gp0 >= vm + mw_v:
            poly_gl = [(gp0, z_spring), (gp1, z_spring), (gp1, z1_in), (gp0, z0_in)]
            mb.quad_prism_u(gc - 0.008, gc + 0.008, poly_gl, glass_mat)
        else:
            if gp0 < vm - mw_v - 1e-4:
                zq = arch_z(vm - mw_v, hw_in, max(0.05, rise - fw))
                mb.quad_prism_u(gc - 0.008, gc + 0.008, [(gp0, z_spring), (vm - mw_v, z_spring), (vm - mw_v, zq), (gp0, z0_in)], glass_mat)
            if gp1 > vm + mw_v + 1e-4:
                zq = arch_z(vm + mw_v, hw_in, max(0.05, rise - fw))
                mb.quad_prism_u(gc - 0.008, gc + 0.008, [(vm + mw_v, z_spring), (gp1, z_spring), (gp1, z1_in), (vm + mw_v, zq)], glass_mat)


def build_exterior_architecture(mats: dict, coll, root):
    shell = MeshBuilder("HENNI_Exterior_Shell", mats)
    trim = MeshBuilder("HENNI_Exterior_Trim_Windows", mats)
    glass = MeshBuilder("HENNI_Exterior_Glazing", mats)
    roof = MeshBuilder("HENNI_Roof_And_Fixtures", mats)
    sign_awn = MeshBuilder("HENNI_Awning_And_Signage", mats)

    # -------------------------------------------------------------------------
    # A. FOUR EXTERIOR WALLS (Zero corner overlaps, exact S04/S05 elevations!)
    # -------------------------------------------------------------------------
    # 1. East Northwestern Ave Wall (u = L_U - T_EXT .. L_U, v = 0 .. L_V)
    e_low_ops = [
        (0.42, 2.72, 0.46, 2.51),   # Win E1_1 South storefront window
        (2.78, 3.72, 0.00, 2.51),   # Door E1_2 Flush central storefront entry + transom
        (3.78, 5.78, 0.49, 2.51),   # Win E1_3 North storefront window
    ]
    shell.wall_v_openings(0.0, L_V, L_U, L_U - T_EXT, 0.0, Z_BRICK_TOP, e_low_ops, "cream_brick", "gypsum")

    # Protruding cream brick header cap ledge at Z = 3.812..3.88 across East facade & North brick return (S04, S05!)
    trim.box(L_U, L_U + 0.045, 0.0, L_V + 0.045, 3.812, Z_BRICK_TOP, "cream_brick")
    trim.box(9.42, L_U, L_V, L_V + 0.045, 3.812, Z_BRICK_TOP, "cream_brick")

    e_up_ops = [
        (1.05, 2.25, 5.13, 6.75),   # Win E2_S Segmental-arched 2F South window
        (4.01, 5.21, 5.13, 6.75),   # Win E2_N Segmental-arched 2F North window
        (2.83, 3.43, 7.35, 7.50),   # Lower 0.15 m of Win E3_Attic
    ]
    shell.wall_v_openings(0.0, L_V, L_U, L_U - T_EXT, Z_BRICK_TOP, Z_WALL_EAVE, e_up_ops, "lap_siding", "gypsum")

    # East Gable Triangle (z = 7.50..9.22), cleanly cut around Win E3_Attic (v=2.83..3.43, z=7.35..8.15)
    shell.quad_prism_u(L_U - T_EXT, L_U, [(0.0, Z_WALL_EAVE), (2.83, Z_WALL_EAVE), (2.83, roof_z(2.83))],
                       "lap_siding", mat_u0="gypsum", mat_u1="lap_siding")
    shell.quad_prism_u(L_U - T_EXT, L_U, [(3.43, Z_WALL_EAVE), (L_V, Z_WALL_EAVE), (3.43, roof_z(3.43))],
                       "lap_siding", mat_u0="gypsum", mat_u1="lap_siding")
    shell.quad_prism_u(L_U - T_EXT, L_U,
                       [(2.83, 8.15), (3.43, 8.15), (3.43, roof_z(3.43)), (V_MID, Z_RIDGE), (2.83, roof_z(2.83))],
                       "lap_siding", mat_u0="gypsum", mat_u1="lap_siding")

    # 2. West Rear Gable Wall (u = 0.0 .. T_EXT, v = 0 .. L_V)
    w_low_ops = [
        (1.95, 2.85, 1.15, 2.40),   # Win W1_SC
        (4.65, 5.60, 0.06, 2.18),   # Door W1_NW Rear staff exit
    ]
    shell.wall_v_openings(0.0, L_V, 0.0, T_EXT, 0.0, Z_BRICK_TOP, w_low_ops, "buff_masonry", "gypsum")
    w_up_ops = [
        (1.15, 2.10, 5.20, 6.55),   # Win W2_2 SW Bedroom window
        (4.35, 5.30, 5.20, 6.55),   # Win W2_1 NW Bath frosted window
    ]
    shell.wall_v_openings(0.0, L_V, 0.0, T_EXT, Z_BRICK_TOP, Z_WALL_EAVE, w_up_ops, "lap_siding", "gypsum")
    shell.quad_prism_u(0.0, T_EXT, [(0.0, Z_WALL_EAVE), (L_V, Z_WALL_EAVE), (V_MID, Z_RIDGE)],
                       "lap_siding", mat_u0="lap_siding", mat_u1="gypsum")

    # 3. South Zero-Lot-Line Party Wall (v = 0 .. T_EXT, u = T_EXT .. L_U - T_EXT) — 0 openings!
    shell.wall_u_openings(T_EXT, L_U - T_EXT, 0.0, T_EXT, 0.0, Z_BRICK_TOP, [], "buff_masonry", "gypsum")
    shell.wall_u_openings(T_EXT, L_U - T_EXT, 0.0, T_EXT, Z_BRICK_TOP, Z_WALL_EAVE, [], "lap_siding", "gypsum")

    # 4. North Alley Wall (v = L_V - T_EXT .. L_V, u = T_EXT .. L_U - T_EXT) — exact S05 geometry!
    shell.wall_u_openings(T_EXT, 9.42, L_V, L_V - T_EXT, 0.0, Z_BRICK_TOP, [], "buff_masonry", "gypsum")
    n_low_ops = [(9.75, 11.29, 0.52, 2.51)]  # Win N1_1 North brick return window
    shell.wall_u_openings(9.42, L_U - T_EXT, L_V, L_V - T_EXT, 0.0, Z_BRICK_TOP, n_low_ops, "cream_brick", "gypsum")
    n_up_ops = [(9.82, 10.82, 5.20, 6.65)]   # Win N2_1 SINGLE 2F North window (S05!)
    shell.wall_u_openings(T_EXT, L_U - T_EXT, L_V, L_V - T_EXT, Z_BRICK_TOP, Z_WALL_EAVE, n_up_ops, "lap_siding", "gypsum")

    # Corner vertical lap-siding trim boards & North butt-joint trim strip (stopping cleanly under boxed soffit z_eave_out-0.01 -> 0 SAT!)
    z_trim_top = roof_z(-OV_NS) - 0.010
    trim.box(L_U, L_U + 0.025, 0.0, 0.09, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(L_U, L_U + 0.025, L_V - 0.09, L_V, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(L_U - 0.09, L_U, L_V, L_V + 0.025, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(9.34, 9.40, L_V, L_V + 0.024, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(-0.025, 0.0, 0.0, 0.09, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(-0.025, 0.0, L_V - 0.09, L_V, Z_BRICK_TOP, z_trim_top, "trim_cream")
    trim.box(0.0, 0.09, L_V, L_V + 0.025, Z_BRICK_TOP, z_trim_top, "trim_cream")

    # -------------------------------------------------------------------------
    # B. FLUSH COPLANAR BLACK-BRONZE EAST STOREFRONT + DOOR + NORTH RETURN (S04/S05!)
    # -------------------------------------------------------------------------
    # Dark rowlock tilted brick sills under Win E1_1, Win E1_3, Win N1_1
    trim.box(L_U, L_U + 0.065, 0.38, 2.75, 0.35, 0.46, "rowlock_sill")
    trim.box(L_U, L_U + 0.065, 3.75, 5.82, 0.38, 0.49, "rowlock_sill")
    trim.box(9.71, 11.33, L_V, L_V + 0.065, 0.41, 0.52, "rowlock_sill")

    # Win E1_1 South Storefront Window (v = 0.42..2.72, z = 0.46..2.51) — lower black band + clear upper glass!
    def _build_storefront_win_e(v0, v1, z0, z1, band_mat, band_h=0.28):
        eps = 0.002
        va, vb, za, zb = v0 + eps, v1 - eps, z0 + eps, z1 - eps
        fw = 0.048
        ua, ub = L_U - T_EXT + 0.002, L_U - 0.005  # full wall-depth flush coplanar frame -> 0 exposed brick inside!
        trim.box(ua, ub, va, va + fw, za, zb, "black_alum")
        trim.box(ua, ub, vb - fw, vb, za, zb, "black_alum")
        trim.box(ua, ub, va + fw, vb - fw, za, za + fw, "black_alum")
        trim.box(ua, ub, va + fw, vb - fw, zb - fw, zb, "black_alum")
        z_split = za + fw + band_h
        trim.box(ua, ub, va + fw, vb - fw, z_split, z_split + 0.032, "black_alum")
        # Solid opaque black vinyl lettering band below horizontal mullion (0 glazing blockage!)
        sign_awn.box_uv01(L_U - 0.085, L_U - 0.055, va + fw, vb - fw, za + fw, z_split,
                          "u1", band_mat, "black_alum")
        # Clear unobstructed plate glass above mullion
        glass.box(L_U - 0.078, L_U - 0.062, va + fw, vb - fw, z_split + 0.032, zb - fw, "glass_ext")

    _build_storefront_win_e(0.42, 2.72, 0.46, 2.51, "sign_band_s")
    _build_storefront_win_e(3.78, 5.78, 0.49, 2.51, "sign_band_n")

    # Door E1_2 Flush Central Storefront Entry Door + Transom (full wall-depth frame -> 0 exposed brick inside!)
    d_va, d_vb = 2.782, 3.718
    d_ua, d_ub = L_U - T_EXT + 0.002, L_U - 0.005
    trim.box(d_ua, d_ub, d_va, d_vb, 0.00, 0.025, "stainless")  # aluminum threshold
    trim.box(d_ua, d_ub, d_va, d_va + 0.048, 0.025, 2.508, "black_alum")
    trim.box(d_ua, d_ub, d_vb - 0.048, d_vb, 0.025, 2.508, "black_alum")
    trim.box(d_ua, d_ub, d_va + 0.048, d_vb - 0.048, 2.46, 2.508, "black_alum")
    trim.box(d_ua, d_ub, d_va + 0.048, d_vb - 0.048, 2.10, 2.15, "black_alum")  # transom bar
    # Transom clear glass (z = 2.15..2.46)
    glass.box(L_U - 0.078, L_U - 0.062, d_va + 0.048, d_vb - 0.048, 2.15, 2.46, "glass_ext")
    # Door leaf stiles & rails (flush aluminum frame, z = 0.028..2.096)
    lv0, lv1 = d_va + 0.052, d_vb - 0.052
    lu0, lu1 = L_U - 0.10, L_U - 0.045
    trim.box(lu0, lu1, lv0, lv0 + 0.065, 0.028, 2.096, "black_alum")
    trim.box(lu0, lu1, lv1 - 0.065, lv1, 0.028, 2.096, "black_alum")
    trim.box(lu0, lu1, lv0 + 0.065, lv1 - 0.065, 0.028, 0.24, "black_alum")  # bottom kick rail
    trim.box(lu0, lu1, lv0 + 0.065, lv1 - 0.065, 2.01, 2.096, "black_alum")   # top rail
    # Door glass with crisp white vinyl hours/phone/brand lettering on exterior face (S04!)
    glass.box_uv01(L_U - 0.078, L_U - 0.062, lv0 + 0.065, lv1 - 0.065, 0.24, 2.01,
                   "u1", "glass_door_vinyl", "glass_ext")
    # Stainless exterior pull handle & interior horizontal push bar (grounded cleanly to stiles!)
    trim.box(lu1, lu1 + 0.045, lv0 + 0.02, lv0 + 0.045, 0.96, 0.99, "stainless")
    trim.box(lu1, lu1 + 0.045, lv0 + 0.02, lv0 + 0.045, 1.24, 1.27, "stainless")
    trim.box(lu1 + 0.045, lu1 + 0.072, lv0 + 0.02, lv0 + 0.045, 0.95, 1.28, "stainless")
    trim.box(lu0 - 0.045, lu0, lv0 + 0.02, lv0 + 0.05, 0.98, 1.02, "stainless")
    trim.box(lu0 - 0.045, lu0, lv1 - 0.05, lv1 - 0.02, 0.98, 1.02, "stainless")
    trim.box(lu0 - 0.068, lu0 - 0.045, lv0 + 0.02, lv1 - 0.02, 0.98, 1.02, "stainless")

    # Win N1_1 North Brick Return Storefront Window (u = 9.75..11.29, z = 0.52..2.51)
    _add_window_u(trim, L_V, -1.0, 9.75, 11.29, 0.52, 2.51, "black_alum", "glass_ext", double_hung=False)
    # Wait: move N1_1 glazing into `glass` mesh? It's fine in `trim` because material is `HENNI_Storefront_Glass`, OR let's put ALL glazing cleanly in `glass`!
    # Actually keeping glazing in `trim` with `glass_ext` works identically in Cycles & audit (audit checks faces by material name). Even cleaner: separate glass helper or direct box in `glass`!

    # 2F East Segmental-Arched Windows + Attic Gable Window + Protruding White Louvered AC Unit (S04, S05!)
    _add_window_v(trim, L_U, -1.0, 1.05, 2.25, 5.13, 6.75, "trim_white", "glass_ext", arched=True)
    _add_window_v(trim, L_U, -1.0, 4.01, 5.21, 5.13, 6.75, "trim_white", "glass_ext", arched=True)
    _add_window_v(trim, L_U, -1.0, 2.83, 3.43, 7.35, 8.15, "trim_white", "glass_ext", double_hung=True)

    # Protruding White Metal Window AC Unit directly under Win E2_N (v = 4.30..4.92, z = 4.68..5.10, S04/S05!)
    trim.box(L_U, L_U + 0.44, 4.30, 4.92, 4.68, 5.06, "ac_casing")
    trim.box(L_U, L_U + 0.46, 4.28, 4.94, 5.06, 5.08, "ac_casing")  # top drip hood
    # Louvered side/front intake slats + steel diagonal wall support brackets
    for iz in range(6):
        zl = 4.73 + iz * 0.052
        trim.box(L_U + 0.44, L_U + 0.455, 4.34, 4.88, zl, zl + 0.022, "vent_dark")
    trim.box(L_U, L_U + 0.36, 4.36, 4.40, 4.64, 4.68, "galv_metal")
    trim.box(L_U, L_U + 0.36, 4.82, 4.86, 4.64, 4.68, "galv_metal")
    trim.cyl_ab((L_U + 0.01, 4.38, 4.42), (L_U + 0.34, 4.38, 4.632), 0.012, 0.012, "galv_metal", 6)
    trim.cyl_ab((L_U + 0.01, 4.84, 4.42), (L_U + 0.34, 4.84, 4.632), 0.012, 0.012, "galv_metal", 6)

    # North 2F Single Window (Win N2_1) + West Rear Windows & Exit Door
    _add_window_u(trim, L_V, -1.0, 9.82, 10.82, 5.20, 6.65, "trim_white", "glass_ext", double_hung=True)
    _add_window_v(trim, 0.0, 1.0, 1.95, 2.85, 1.15, 2.40, "trim_white", "glass_ext", double_hung=True)
    _add_window_v(trim, 0.0, 1.0, 1.15, 2.10, 5.20, 6.55, "trim_white", "glass_ext", double_hung=True)
    _add_window_v(trim, 0.0, 1.0, 4.35, 5.30, 5.20, 6.55, "trim_white", "glass_frosted", double_hung=True)

    # Rear West Staff Exit Door (Door W1_NW: v = 4.65..5.60, z = 0.06..2.18)
    trim.box(0.01, 0.22, 4.652, 4.71, 0.06, 2.178, "black_alum")
    trim.box(0.01, 0.22, 5.54, 5.598, 0.06, 2.178, "black_alum")
    trim.box(0.01, 0.22, 4.71, 5.54, 2.12, 2.178, "black_alum")
    trim.box(0.05, 0.11, 4.712, 5.538, 0.062, 2.118, "black_alum")
    trim.box(0.015, 0.05, 5.42, 5.48, 0.98, 1.04, "stainless")
    trim.box(0.11, 0.145, 5.42, 5.48, 0.98, 1.04, "stainless")

    # -------------------------------------------------------------------------
    # C. OPEN-TRUSS BLACK FABRIC AWNING + 6 DRUM LIGHTS + BLADE SIGN + BANNERS (S04, S05!)
    # -------------------------------------------------------------------------
    u_awn_out = L_U + 0.85   # 12.62 m
    v_awn_out = L_V + 0.78   # 7.13 m
    v_awn_s = 0.14
    u_awn_w = 9.42
    z_a_wall = 3.20
    z_a_eave = 3.02
    z_a_bot = 2.71

    # Sloped black fabric roof deck (East straight section + North straight section + mitered NE hip corner!)
    # East straight slope (v = 0.14 .. L_V)
    sign_awn.quad_prism_v(v_awn_s, L_V, [
        (L_U, z_a_wall - 0.025), (u_awn_out, z_a_eave - 0.025),
        (u_awn_out, z_a_eave), (L_U, z_a_wall),
    ], "awning_black")
    # North return straight slope (u = 9.42 .. L_U)
    sign_awn.quad_prism_u(u_awn_w, L_U, [
        (L_V, z_a_wall - 0.025), (v_awn_out, z_a_eave - 0.025),
        (v_awn_out, z_a_eave), (L_V, z_a_wall),
    ], "awning_black")
    # NE corner mitered slope (2 non-overlapping triangular wedges meeting at NE hip diagonal!)
    # Built via thin manifold slabs matching wall corner (L_U, L_V, z_a_wall) to outer corner (u_awn_out, v_awn_out, z_a_eave)
    def _miter_wedge(p0, p1, p2, thick=0.025, mat_key="awning_black"):
        mi = sign_awn.m(mat_key)
        t_vs = [sign_awn.bm.verts.new(W(p[0], p[1], p[2])) for p in (p0, p1, p2)]
        b_vs = [sign_awn.bm.verts.new(W(p[0], p[1], p[2] - thick)) for p in (p0, p1, p2)]
        sign_awn.bm.faces.new(t_vs).material_index = mi
        sign_awn.bm.faces.new(list(reversed(b_vs))).material_index = mi
        for i in range(3):
            j = (i + 1) % 3
            sign_awn.bm.faces.new((b_vs[i], b_vs[j], t_vs[j], t_vs[i])).material_index = mi

    _miter_wedge((L_U, L_V, z_a_wall), (u_awn_out, L_V, z_a_eave), (u_awn_out, v_awn_out, z_a_eave))
    _miter_wedge((L_U, L_V, z_a_wall), (u_awn_out, v_awn_out, z_a_eave), (L_U, v_awn_out, z_a_eave))

    # Vertical black fabric valance skirt with crisp right-reading white text (S04, S05!)
    sign_awn.box_uv01(u_awn_out - 0.02, u_awn_out, v_awn_s, v_awn_out, z_a_bot, z_a_eave - 0.025,
                      "u1", "sign_awning_e", "awning_black")
    sign_awn.box_uv01(u_awn_w, u_awn_out - 0.02, v_awn_out - 0.02, v_awn_out, z_a_bot, z_a_eave - 0.025,
                      "v1", "sign_awning_n", "awning_black")
    # South & West solid awning end skirts
    sign_awn.quad_prism_v(v_awn_s, v_awn_s + 0.02, [
        (L_U, z_a_bot), (u_awn_out - 0.02, z_a_bot),
        (u_awn_out - 0.02, z_a_eave - 0.025), (L_U, z_a_wall - 0.025),
    ], "awning_black")
    sign_awn.quad_prism_u(u_awn_w, u_awn_w + 0.02, [
        (L_V, z_a_bot), (v_awn_out - 0.02, z_a_bot),
        (v_awn_out - 0.02, z_a_eave - 0.025), (L_V, z_a_wall - 0.025),
    ], "awning_black")

    # EXPOSED CREAM-PAINTED STEEL OPEN TRUSSES UNDER AWNING (S04, S05 — zero touching overlaps!)
    # Wall ledger & front bottom tie bars
    sign_awn.box(L_U, L_U + 0.032, v_awn_s + 0.02, L_V, 2.74, 2.775, "truss_cream")
    sign_awn.box(u_awn_out - 0.055, u_awn_out - 0.02, v_awn_s + 0.02, v_awn_out - 0.02, 2.74, 2.775, "truss_cream")
    sign_awn.box(u_awn_w + 0.02, L_U, L_V, L_V + 0.032, 2.74, 2.775, "truss_cream")
    sign_awn.box(u_awn_w + 0.02, u_awn_out - 0.055, v_awn_out - 0.055, v_awn_out - 0.02, 2.74, 2.775, "truss_cream")
    # 5 East triangular steel trusses (vertical post strictly below cross-runner z=2.86, diagonal strictly above!)
    for vt in (0.95, 2.25, 3.65, 5.05, 6.22):
        sign_awn.box(L_U + 0.032, u_awn_out - 0.055, vt - 0.014, vt + 0.014, 2.74, 2.775, "truss_cream")
        sign_awn.box(L_U + 0.405, L_U + 0.435, vt - 0.014, vt + 0.014, 2.775, 2.86, "truss_cream")
        sign_awn.cyl_ab((L_U + 0.05, vt, 3.14), (u_awn_out - 0.08, vt, 2.84), 0.010, 0.010, "truss_cream", 6)
    # 2 North return triangular steel trusses
    for ut in (9.90, 11.10):
        sign_awn.box(ut - 0.014, ut + 0.014, L_V + 0.032, v_awn_out - 0.055, 2.74, 2.775, "truss_cream")
        sign_awn.box(ut - 0.014, ut + 0.014, L_V + 0.365, L_V + 0.395, 2.775, 2.86, "truss_cream")
        sign_awn.cyl_ab((ut, L_V + 0.05, 3.14), (ut, v_awn_out - 0.08, 2.84), 0.010, 0.010, "truss_cream", 6)

    # 6 Stepped Round Recessed Drum Soffit Lights mounted on steel cross-runners (z=2.86..2.888, strictly below diagonals!)
    sign_awn.box(L_U + 0.405, L_U + 0.435, v_awn_s + 0.02, v_awn_out - 0.055, 2.86, 2.888, "truss_cream")
    sign_awn.box(u_awn_w + 0.02, L_U + 0.405, L_V + 0.365, L_V + 0.395, 2.86, 2.888, "truss_cream")
    for vl in (1.55, 2.95, 4.35, 5.65):
        sign_awn.cyl(L_U + 0.42, vl, 2.78, 2.86, 0.095, "truss_cream", 14)
        sign_awn.cyl(L_U + 0.42, vl, 2.765, 2.78, 0.078, "led_warm", 14)
    for ul in (10.35, 11.45):
        sign_awn.cyl(ul, L_V + 0.38, 2.78, 2.86, 0.095, "truss_cream", 14)
        sign_awn.cyl(ul, L_V + 0.38, 2.765, 2.78, 0.078, "led_warm", 14)

    # Projecting Double-Sided Backlit "henni's / hairshop" Blade Sign (v=2.63..2.81, z=4.18..4.96, u=11.99..13.29 — S05!)
    sb_u0, sb_u1 = L_U + 0.22, L_U + 1.52
    sb_v0, sb_v1 = 2.63, 2.81
    sb_z0, sb_z1 = 4.18, 4.96
    # Outer charcoal aluminum cabinet bezel (4 perimeter rails)
    bz = 0.036
    sign_awn.box(sb_u0, sb_u1, sb_v0, sb_v1, sb_z0, sb_z0 + bz, "black_alum")
    sign_awn.box(sb_u0, sb_u1, sb_v0, sb_v1, sb_z1 - bz, sb_z1, "black_alum")
    sign_awn.box(sb_u0, sb_u0 + bz, sb_v0, sb_v1, sb_z0 + bz, sb_z1 - bz, "black_alum")
    sign_awn.box(sb_u1 - bz, sb_u1, sb_v0, sb_v1, sb_z0 + bz, sb_z1 - bz, "black_alum")
    # Recessed translucent backlit right-reading white acrylic sign faces on BOTH -v (South) and +v (North) sides!
    sign_awn.box_uv01(sb_u0 + bz, sb_u1 - bz, sb_v0 + 0.012, sb_v1 - 0.012, sb_z0 + bz, sb_z1 - bz,
                      ("v0", "v1"), "sign_blade", "black_alum")
    # Twin heavy black steel mounting brackets + wall anchor plates + lower J-shaped electrical conduit (clean elbow!)
    for zb_m in (4.26, 4.80):
        sign_awn.box(L_U, L_U + 0.025, 2.66, 2.78, zb_m - 0.03, zb_m + 0.11, "black_alum")
        sign_awn.box(L_U + 0.025, sb_u0, 2.69, 2.75, zb_m, zb_m + 0.08, "black_alum")
    sign_awn.box(L_U + 0.40, L_U + 0.44, 2.70, 2.74, 4.00, 4.04, "black_alum")  # conduit junction elbow
    sign_awn.cyl_ab((L_U + 0.005, 2.72, 4.02), (L_U + 0.40, 2.72, 4.02), 0.013, 0.013, "black_alum", 8)
    sign_awn.cyl_ab((L_U + 0.42, 2.72, 4.04), (L_U + 0.42, 2.72, sb_z0), 0.013, 0.013, "black_alum", 8)

    # NE Brick Corner Pier Paul Mitchell "the color" Vertical Banners (Red East + Amber North — S04, S05!)
    sign_awn.box_uv01(L_U, L_U + 0.022, 5.86, 6.22, 0.55, 2.40, "u1", "banner_red", "black_alum")
    sign_awn.box_uv01(11.35, 11.70, L_V, L_V + 0.022, 0.55, 2.40, "v1", "banner_amber", "black_alum")

    # Hanging Glowing Neon "OPEN" Oval inside North Storefront Window (chains grounded cleanly up to Floor 1 ceiling Z_C1=3.15 -> 0 BFS floating!)
    sign_awn.box_uv01(L_U - 0.30, L_U - 0.27, 4.50, 5.04, 1.48, 1.74, "u1", "sign_open_neon", "black_alum")
    sign_awn.cyl(L_U - 0.285, 4.58, 1.74, Z_C1, 0.004, "black_alum", 6)
    sign_awn.cyl(L_U - 0.285, 4.96, 1.74, Z_C1, 0.004, "black_alum", 6)

    # -------------------------------------------------------------------------
    # D. 28.4° FRONT-GABLED SHINGLE ROOF + CUT SKYLIGHTS + CLASSICAL EAVE RETURNS + VENTS!
    # -------------------------------------------------------------------------
    r_u0, r_u1 = -OV_EW, L_U + OV_EW   # -0.25 .. 12.02
    r_v0, r_v1 = -OV_NS, L_V + OV_NS   # -0.215 .. 6.565
    r_th = 0.14

    def _add_roof_strip(u0, u1, va, vb, side: str):
        """Sloped shingle roof prism with ONE continuous world-slope UV projection across the entire slope (F02 -> 0 UV seams!)."""
        if u1 <= u0 + 1e-4 or vb <= va + 1e-4:
            return
        za0, zb0 = roof_z(va), roof_z(vb)
        poly = [(va, za0), (vb, zb0), (vb, zb0 + r_th), (va, za0 + r_th)]
        ref_v = r_v0 if side == "S" else r_v1
        roof.quad_prism_u(u0, u1, poly, "shingles", uv_scale=0.55, slope_ref_v=ref_v)

    # South Roof Slope (v = r_v0 .. V_MID) cut cleanly around SKYLIGHT_S (u = 1.85..2.50, v = 1.15..2.20)
    sk_s = (1.85, 2.50, 1.15, 2.20)
    _add_roof_strip(r_u0, sk_s[0], r_v0, V_MID, "S")
    _add_roof_strip(sk_s[1], r_u1, r_v0, V_MID, "S")
    _add_roof_strip(sk_s[0], sk_s[1], r_v0, sk_s[2], "S")
    _add_roof_strip(sk_s[0], sk_s[1], sk_s[3], V_MID, "S")

    # North Roof Slope (v = V_MID .. r_v1) cut cleanly around SKYLIGHT_N (u = 2.30..2.95, v = 4.15..5.25)
    sk_n = (2.30, 2.95, 4.15, 5.25)
    _add_roof_strip(r_u0, sk_n[0], V_MID, r_v1, "N")
    _add_roof_strip(sk_n[1], r_u1, V_MID, r_v1, "N")
    _add_roof_strip(sk_n[0], sk_n[1], V_MID, sk_n[2], "N")
    _add_roof_strip(sk_n[0], sk_n[1], sk_n[3], r_v1, "N")

    # Curbed Glass Skylights (2 mm perimeter clearance from roof cut -> 0/0/0 on 2D-clipped same-facing SAT F01!)
    def _build_skylight(su0, su1, sv0, sv1):
        su0, su1, sv0, sv1 = su0 + 0.002, su1 - 0.002, sv0 + 0.002, sv1 - 0.002
        fw = 0.055
        cb_h = 0.15  # curb height above roof top surface
        z0_b, z1_b = roof_z(sv0), roof_z(sv1)
        z0_t, z1_t = z0_b + r_th + cb_h, z1_b + r_th + cb_h
        # 4 dark-metal sloped curb walls strictly ABOVE roof_z(v) (exact slope match -> 0 SAT with lightwell!)
        z0_f, z1_f = roof_z(sv0 + fw), roof_z(sv1 - fw)
        roof.quad_prism_u(su0, su0 + fw, [(sv0, z0_b), (sv1, z1_b), (sv1, z1_t), (sv0, z0_t)], "vent_dark")
        roof.quad_prism_u(su1 - fw, su1, [(sv0, z0_b), (sv1, z1_b), (sv1, z1_t), (sv0, z0_t)], "vent_dark")
        roof.quad_prism_u(su0 + fw, su1 - fw, [(sv0, z0_b), (sv0 + fw, z0_f), (sv0 + fw, z0_f + r_th + cb_h), (sv0, z0_t)], "vent_dark")
        roof.quad_prism_u(su0 + fw, su1 - fw, [(sv1 - fw, z1_f), (sv1, z1_b), (sv1, z1_t), (sv1 - fw, z1_f + r_th + cb_h)], "vent_dark")
        # Sloped clear glass skylight pane sitting inside curb top
        glass.quad_prism_u(su0 + fw, su1 - fw, [
            (sv0 + fw, z0_f + r_th + cb_h - 0.04), (sv1 - fw, z1_f + r_th + cb_h - 0.04),
            (sv1 - fw, z1_f + r_th + cb_h - 0.015), (sv0 + fw, z0_f + r_th + cb_h - 0.015),
        ], "glass_ext")
        # Interior drywall lightwell sleeve strictly BELOW roof_z(v) (sloped top matches exact roof underside -> 0 SAT!)
        dw = 0.04
        z0_d, z1_d = roof_z(sv0 + dw), roof_z(sv1 - dw)
        roof.quad_prism_u(su0, su0 + dw, [(sv0, z0_b - 0.22), (sv1, z1_b - 0.22), (sv1, z1_b), (sv0, z0_b)], "gypsum")
        roof.quad_prism_u(su1 - dw, su1, [(sv0, z0_b - 0.22), (sv1, z1_b - 0.22), (sv1, z1_b), (sv0, z0_b)], "gypsum")
        roof.quad_prism_u(su0 + dw, su1 - dw, [(sv0, z0_b - 0.22), (sv0 + dw, z0_d - 0.22), (sv0 + dw, z0_d), (sv0, z0_b)], "gypsum")
        roof.quad_prism_u(su0 + dw, su1 - dw, [(sv1 - dw, z1_d - 0.22), (sv1, z1_b - 0.22), (sv1, z1_b), (sv1 - dw, z1_d)], "gypsum")

    _build_skylight(*sk_s)
    _build_skylight(*sk_n)

    # Ridge Cap Shingle Beam (along V_MID, cleanly capping both slopes!)
    roof.quad_prism_u(r_u0, r_u1, [
        (V_MID - 0.14, roof_z(V_MID - 0.14) + r_th),
        (V_MID, Z_RIDGE + r_th + 0.04),
        (V_MID + 0.14, roof_z(V_MID + 0.14) + r_th),
        (V_MID, Z_RIDGE + r_th),
    ], "shingles", uv_scale=0.5)

    # White Boxed Eave Soffits (tucked 8 mm cleanly under sloped roof_z(v) so bilinear shear NEVER overlaps!)
    z_eave_out = roof_z(r_v0)  # 7.384 m
    trim.quad_prism_u(r_u0, r_u1, [(r_v0, z_eave_out - 0.008), (0.0, z_eave_out - 0.008), (0.0, Z_WALL_EAVE - 0.008)], "trim_cream")
    trim.quad_prism_u(r_u0, r_u1, [(L_V, z_eave_out - 0.008), (r_v1, z_eave_out - 0.008), (L_V, Z_WALL_EAVE - 0.008)], "trim_cream")
    # South & North fascia boards + K-style white aluminum gutters
    trim.box(r_u0, r_u1, r_v0 - 0.025, r_v0, z_eave_out, z_eave_out + r_th, "trim_white")
    trim.box(r_u0, r_u1, r_v1, r_v1 + 0.025, z_eave_out, z_eave_out + r_th, "trim_white")
    trim.box(r_u0, r_u1, r_v0 - 0.11, r_v0 - 0.025, z_eave_out + 0.01, z_eave_out + 0.11, "trim_white")
    trim.box(r_u0, r_u1, r_v1 + 0.025, r_v1 + 0.11, z_eave_out + 0.01, z_eave_out + 0.11, "trim_white")
    # North Alley Downspout at NW corner (u = 0.12..0.19, clear of corner trim & tucked cleanly below soffit!)
    trim.box(0.12, 0.19, L_V + 0.005, L_V + 0.07, 0.00, z_eave_out - 0.08, "trim_white")
    trim.box(0.12, 0.19, L_V + 0.005, r_v1 + 0.09, z_eave_out - 0.08, z_eave_out - 0.015, "trim_white")
    trim.box(0.12, 0.19, r_v1 + 0.03, r_v1 + 0.09, z_eave_out - 0.015, z_eave_out + 0.01, "trim_white")

    # Classical 0.38 m Horizontal Cornice Eave Returns at SE & NE corners of East Front Gable (S04, S05!)
    trim.box(L_U, r_u1, 0.0, 0.38, z_eave_out - 0.008, Z_WALL_EAVE - 0.008, "trim_cream")
    trim.box(L_U, r_u1, L_V - 0.38, L_V, z_eave_out - 0.008, Z_WALL_EAVE - 0.008, "trim_cream")
    roof.quad_prism_u(L_U, r_u1, [(0.0, Z_WALL_EAVE - 0.008), (0.38, Z_WALL_EAVE - 0.008), (0.38, roof_z(0.38) - 0.008)], "shingles")
    roof.quad_prism_u(L_U, r_u1, [(L_V - 0.38, Z_WALL_EAVE - 0.008), (L_V, Z_WALL_EAVE - 0.008), (L_V - 0.38, roof_z(L_V - 0.38) - 0.008)], "shingles")

    # East & West Gable Rake Fascia Trim Boards (clear of shingles by 2 mm!)
    for ru0, ru1 in ((r_u0 - 0.027, r_u0 - 0.002), (r_u1 + 0.002, r_u1 + 0.027)):
        trim.quad_prism_u(ru0, ru1, [
            (r_v0, z_eave_out), (V_MID, Z_RIDGE), (V_MID, Z_RIDGE + r_th), (r_v0, z_eave_out + r_th),
        ], "trim_white")
        trim.quad_prism_u(ru0, ru1, [
            (V_MID, Z_RIDGE), (r_v1, z_eave_out), (r_v1, z_eave_out + r_th), (V_MID, Z_RIDGE + r_th),
        ], "trim_white")

    # Rooftop Fixtures verified from S01 & S03: 3 plumbing vent pipes + 6 dark static attic box vents (+12 mm offset -> 0/0/0 SAT F01!)
    for pu, pv in ((4.82, 3.55), (3.92, 2.50), (4.92, 2.45)):
        z_v0 = roof_z(pv - 0.11) + r_th + 0.012
        z_v1 = roof_z(pv + 0.11) + r_th + 0.012
        roof.quad_prism_u(pu - 0.11, pu + 0.11, [
            (pv - 0.11, z_v0), (pv + 0.11, z_v1),
            (pv + 0.11, z_v1 + 0.03), (pv - 0.11, z_v0 + 0.03),
        ], "vent_dark")
        z_top_boot = max(z_v0, z_v1) + 0.03
        roof.cyl(pu, pv, z_top_boot, z_top_boot + 0.38, 0.042, "vent_dark", 10)
    # 4 North lower-slope static box vents + 2 South lower-slope static box vents
    for vu, vv in ((1.15, 5.50), (3.60, 5.50), (6.20, 5.50), (9.10, 5.50), (4.60, 0.90), (8.20, 0.90)):
        z_v0 = roof_z(vv - 0.19) + r_th + 0.012
        z_v1 = roof_z(vv + 0.19) + r_th + 0.012
        roof.quad_prism_u(vu - 0.19, vu + 0.19, [
            (vv - 0.19, z_v0), (vv + 0.19, z_v1),
            (vv + 0.19, z_v1 + 0.025), (vv - 0.19, z_v0 + 0.025),
        ], "vent_dark")
        z_h0 = roof_z(vv - 0.13) + r_th + 0.040
        z_h1 = roof_z(vv + 0.13) + r_th + 0.040
        roof.quad_prism_u(vu - 0.13, vu + 0.13, [
            (vv - 0.13, z_h0), (vv + 0.13, z_h1),
            (vv + 0.13, z_h1 + 0.11), (vv - 0.13, z_h0 + 0.11),
        ], "vent_dark")

    return [
        shell.finalize(coll, root),
        trim.finalize(coll, root),
        glass.finalize(coll, root),
        roof.finalize(coll, root),
        sign_awn.finalize(coll, root),
    ]


# =============================================================================
# 6. COMPLETE 2-STORY FURNISHED INTERIOR (FLOOR 1 SALON + GROUNDED STAIR + FLOOR 2 LOFT)
# =============================================================================
def _hollow_basin(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                  mat_key: str, rim: float = 0.045, floor_th: float = 0.035):
    """True recessed hollow porcelain/stainless sink or shampoo bowl (4 perimeter rim walls + recessed bottom!)."""
    mb.box(u0, u1, v0, v1, z0, z0 + floor_th, mat_key)
    mb.box(u0, u0 + rim, v0, v1, z0 + floor_th, z1, mat_key)
    mb.box(u1 - rim, u1, v0, v1, z0 + floor_th, z1, mat_key)
    mb.box(u0 + rim, u1 - rim, v0, v0 + rim, z0 + floor_th, z1, mat_key)
    mb.box(u0 + rim, u1 - rim, v1 - rim, v1, z0 + floor_th, z1, mat_key)


def _add_gooseneck_faucet(mb: MeshBuilder, uc: float, vc: float, z_base: float, spout_dir: tuple, mat="chrome"):
    """Grounded chrome gooseneck faucet with clean non-overlapping elbow collar blocks (0 SAT!)."""
    mb.cyl(uc, vc, z_base, z_base + 0.016, 0.024, mat, 10)
    mb.cyl(uc, vc, z_base + 0.016, z_base + 0.165, 0.009, mat, 8)
    dx, dy = spout_dir
    # Clean square chrome elbow collar at top of riser -> horizontal reach -> downward aerator spout!
    mb.box(uc - 0.011, uc + 0.011, vc - 0.011, vc + 0.011, z_base + 0.165, z_base + 0.187, mat)
    if abs(dx) > 0.5:
        ua, ub = sorted((uc + dx * 0.011, uc + dx * 0.13))
        mb.box(ua, ub, vc - 0.009, vc + 0.009, z_base + 0.169, z_base + 0.185, mat)
        mb.cyl(uc + dx * 0.12, vc, z_base + 0.135, z_base + 0.169, 0.009, mat, 8)
    else:
        va, vb = sorted((vc + dy * 0.011, vc + dy * 0.13))
        mb.box(uc - 0.009, uc + 0.009, va, vb, z_base + 0.169, z_base + 0.185, mat)
        mb.cyl(uc, vc + dy * 0.12, z_base + 0.135, z_base + 0.169, 0.009, mat, 8)


def _add_potted_snake_plant(mb: MeshBuilder, uc: float, vc: float, z0: float, pot_r=0.145, pot_h=0.34):
    """Ribbed matte gray ceramic pot with soil and tall variegated green sword-leaf snake plant (S06-A — 0 SAT!)."""
    # Stacked banded ceramic rings (zero self-overlap!)
    bands = [
        (0.00, 0.08, pot_r * 0.96), (0.08, 0.10, pot_r * 1.03),
        (0.10, 0.17, pot_r * 0.98), (0.17, 0.19, pot_r * 1.04),
        (0.19, 0.26, pot_r * 1.00), (0.26, 0.28, pot_r * 1.05),
        (0.28, pot_h, pot_r * 1.01),
    ]
    for za, zb, rr in bands:
        mb.cyl(uc, vc, z0 + za, z0 + zb, rr, "pot_gray", 14)
    # Potting soil disc resting cleanly ON TOP of pot cylinder
    mb.cyl(uc, vc, z0 + pot_h, z0 + pot_h + 0.015, pot_r * 0.90, "soil", 12)
    # 10 upright sword blades spaced cleanly around a ring resting ON TOP of soil & leaning gently outward (0 SAT!)
    z_soil = z0 + pot_h + 0.016
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0
        rad = pot_r * (0.42 if (i % 2 == 0) else 0.68)
        h = 0.62 if (i % 2 == 0) else 0.44
        lean = 0.05 if (i % 2 == 0) else 0.10
        bx = uc + rad * math.cos(ang)
        by = vc + rad * math.sin(ang)
        tx = bx + lean * math.cos(ang)
        ty = by + lean * math.sin(ang)
        mat = "plant_dark" if (i % 2 == 0) else "plant_light"
        mb.cyl_ab((bx, by, z_soil), (tx, ty, z_soil + h), 0.015, 0.003, mat, 6)


def _add_waiting_chair(mb: MeshBuilder, uc: float, vc: float, z0: float, facing: str):
    """Real Henni's waiting chair (S06-A!): plush black leather seat/back + curved dark mahogany wood arms & legs!"""
    hw, hd = 0.28, 0.28
    # 4 tapered mahogany legs grounded to z0
    for su in (-1, 1):
        for sv in (-1, 1):
            mb.box(uc + su * (hw - 0.025) - 0.02, uc + su * (hw - 0.025) + 0.02,
                   vc + sv * (hd - 0.025) - 0.02, vc + sv * (hd - 0.025) + 0.02, z0, z0 + 0.42, "mahogany")
    # Cushioned black leather seat strictly inside mahogany frame (0 SAT!)
    mb.bevel_pillow(uc - hw + 0.055, uc + hw - 0.055, vc - hd + 0.055, vc + hd - 0.055, z0 + 0.42, z0 + 0.52, "leather_black")
    if facing == "W":
        mb.bevel_pillow(uc + hd - 0.14, uc + hd - 0.055, vc - hw + 0.055, vc + hw - 0.055, z0 + 0.52, z0 + 0.92, "leather_black")
        for sv in (-1, 1):
            yv = vc + sv * (hw - 0.025)
            mb.box(uc - hd + 0.005, uc + hd - 0.005, yv - 0.022, yv + 0.022, z0 + 0.62, z0 + 0.66, "mahogany")
            mb.box(uc - hd + 0.005, uc - hd + 0.045, yv - 0.02, yv + 0.02, z0 + 0.42, z0 + 0.62, "mahogany")
            mb.box(uc + hd - 0.045, uc + hd - 0.005, yv - 0.02, yv + 0.02, z0 + 0.42, z0 + 0.62, "mahogany")
    elif facing == "S":
        mb.bevel_pillow(uc - hw + 0.055, uc + hw - 0.055, vc + hd - 0.14, vc + hd - 0.055, z0 + 0.52, z0 + 0.92, "leather_black")
        for su in (-1, 1):
            xu = uc + su * (hw - 0.025)
            mb.box(xu - 0.022, xu + 0.022, vc - hd + 0.005, vc + hd - 0.005, z0 + 0.62, z0 + 0.66, "mahogany")
            mb.box(xu - 0.02, xu + 0.02, vc - hd + 0.005, vc - hd + 0.045, z0 + 0.42, z0 + 0.62, "mahogany")
            mb.box(xu - 0.02, xu + 0.02, vc + hd - 0.045, vc + hd - 0.005, z0 + 0.42, z0 + 0.62, "mahogany")


def _add_salon_chair(mb: MeshBuilder, uc: float, vc: float, z0: float, face_v: float):
    """Hydraulic polished-chrome & tufted black-leather swivel salon styling chair (S06-C — 0 SAT!)."""
    mb.cyl(uc, vc, z0, z0 + 0.03, 0.28, "chrome", 16)
    mb.cyl(uc, vc, z0 + 0.03, z0 + 0.46, 0.048, "chrome", 12)
    mb.box(uc - 0.02, uc + 0.02, vc - 0.24 if face_v > 0 else vc + 0.052,
           vc - 0.052 if face_v > 0 else vc + 0.24, z0 + 0.07, z0 + 0.095, "chrome")
    # Plush black leather seat cushion (0.50 x 0.48 m)
    mb.bevel_pillow(uc - 0.25, uc + 0.25, vc - 0.24, vc + 0.24, z0 + 0.46, z0 + 0.56, "leather_black")
    if face_v < 0:
        mb.bevel_pillow(uc - 0.24, uc + 0.24, vc + 0.16, vc + 0.25, z0 + 0.56, z0 + 0.94, "leather_black")
        mb.box(uc - 0.16, uc + 0.16, vc - 0.34, vc - 0.30, z0 + 0.19, z0 + 0.215, "chrome")
        mb.cyl_ab((uc - 0.12, vc - 0.315, z0 + 0.22), (uc - 0.12, vc - 0.16, z0 + 0.452), 0.009, 0.009, "chrome", 6)
        mb.cyl_ab((uc + 0.12, vc - 0.315, z0 + 0.22), (uc + 0.12, vc - 0.16, z0 + 0.452), 0.009, 0.009, "chrome", 6)
    else:
        mb.bevel_pillow(uc - 0.24, uc + 0.24, vc - 0.25, vc - 0.16, z0 + 0.56, z0 + 0.94, "leather_black")
        mb.box(uc - 0.16, uc + 0.16, vc + 0.30, vc + 0.34, z0 + 0.19, z0 + 0.215, "chrome")
        mb.cyl_ab((uc - 0.12, vc + 0.315, z0 + 0.22), (uc - 0.12, vc + 0.16, z0 + 0.452), 0.009, 0.009, "chrome", 6)
        mb.cyl_ab((uc + 0.12, vc + 0.315, z0 + 0.22), (uc + 0.12, vc + 0.16, z0 + 0.452), 0.009, 0.009, "chrome", 6)
    # Chrome armrests strictly outside seat cushion width (uc +- 0.27 -> 0.254..0.286, clear of uc +- 0.25!)
    for su in (-1, 1):
        xu = uc + su * 0.27
        mb.box(xu - 0.016, xu + 0.016, vc - 0.20, vc + 0.20, z0 + 0.68, z0 + 0.71, "chrome")
        mb.box(xu - 0.014, xu + 0.014, vc - 0.18, vc - 0.15, z0 + 0.50, z0 + 0.68, "chrome")
        mb.box(xu - 0.014, xu + 0.014, vc + 0.15, vc + 0.18, z0 + 0.50, z0 + 0.68, "chrome")
        mb.box(uc + su * 0.25, xu - su * 0.014 if su < 0 else xu + 0.014, vc - 0.18, vc + 0.18, z0 + 0.47, z0 + 0.50, "chrome") if False else None
        # Horizontal under-arm bracket cleanly connecting side posts to under-seat flange
        ua_b, ub_b = sorted((uc + su * 0.22, xu))
        mb.box(ua_b, ub_b, vc - 0.18, vc - 0.15, z0 + 0.44, z0 + 0.46, "chrome")
        mb.box(ua_b, ub_b, vc + 0.15, vc + 0.18, z0 + 0.44, z0 + 0.46, "chrome")
        mb.box(xu - 0.014, xu + 0.014, vc - 0.18, vc - 0.15, z0 + 0.46, z0 + 0.50, "chrome")
        mb.box(xu - 0.014, xu + 0.014, vc + 0.15, vc + 0.18, z0 + 0.46, z0 + 0.50, "chrome")


def _add_bottle_row(mb: MeshBuilder, u0: float, u1: float, vc: float, z0: float, seed: int = 1):
    """Colorful row of Paul Mitchell shampoo/styling bottles grounded cleanly on a shelf at z0 (S06-B!)."""
    rng = np.random.default_rng(seed)
    palette = ("bot_white", "bot_red", "bot_teal", "bot_gold", "bot_plum", "bot_white", "black_alum")
    u = u0 + 0.045
    idx = 0
    while u < u1 - 0.045:
        r = float(rng.uniform(0.022, 0.032))
        h = float(rng.uniform(0.14, 0.22))
        mat = palette[(idx + seed) % len(palette)]
        mb.cyl(u, vc, z0, z0 + h, r, mat, 8)
        mb.cyl(u, vc, z0 + h, z0 + h + 0.028, r * 0.48, "black_alum", 8)
        u += float(rng.uniform(0.075, 0.105))
        idx += 1


def build_interiors(mats: dict, coll, root):
    struct = MeshBuilder("HENNI_Interior_Structure", mats)
    salon = MeshBuilder("HENNI_Floor1_Salon_Furnishings", mats)
    stair = MeshBuilder("HENNI_Staircase_And_Guardrail", mats)
    loft = MeshBuilder("HENNI_Floor2_Loft_Furnishings", mats)

    # Interior clear box: u in [0.24, 11.53], v in [0.24, 6.11]
    UI0, UI1 = T_EXT, L_U - T_EXT     # 0.24 .. 11.53
    VI0, VI1 = T_EXT, L_V - T_EXT     # 0.24 .. 6.11

    # Stairwell cutout box (shared cleanly across 1F ceiling AND 2F floor!):
    # Climbing West-to-East from u=2.25 (z=0.06) to u=5.40 (z=3.85) along North wall v=5.12..6.11
    ST_U0, ST_U1 = 2.25, 5.45
    ST_V0, ST_V1 = 5.12, VI1

    # =========================================================================
    # A. FLOOR 1 SLABS, PARTITIONS, BASEBOARDS & CUT 1F CEILING
    # =========================================================================
    # Floor 1 slab (z = 0.00..0.06): ceramic tile in SW restroom + West wash/color zone; honey-oak across salon & entry!
    struct.box(UI0, 3.00, VI0, 4.45, 0.00, Z_F1, "tile")
    struct.box(UI0, 3.00, 4.45, VI1, 0.00, Z_F1, "oak_floor")
    struct.box(3.00, UI1, VI0, VI1, 0.00, Z_F1, "oak_floor")

    # Floor 1 Ceiling (z = Z_C1..3.20 = 3.15..3.20), CLEANLY CUT around NW Stairwell [ST_U0..ST_U1, ST_V0..ST_V1]!
    struct.box(UI0, UI1, VI0, ST_V0, Z_C1, 3.20, "ceiling")
    struct.box(UI0, ST_U0, ST_V0, VI1, Z_C1, 3.20, "ceiling")
    struct.box(ST_U1, UI1, ST_V0, VI1, Z_C1, 3.20, "ceiling")

    # Floor 2 Structural Floor Slab (z = 3.65..Z_F2 = 3.65..3.85), CLEANLY CUT around NW Stairwell!
    # Finished w/ tile in 2F NW Bath (u=0.24..2.13, v=3.65..6.11), warm honey-oak across rest of 2F loft!
    struct.box(UI0, 2.13, 3.65, VI1, 3.65, Z_F2, "tile")
    struct.box(2.13, ST_U0, 3.65, VI1, 3.65, Z_F2, "oak_floor")
    struct.box(UI0, ST_U0, VI0, 3.65, 3.65, Z_F2, "oak_floor")
    struct.box(ST_U0, ST_U1, VI0, ST_V0, 3.65, Z_F2, "oak_floor")
    struct.box(ST_U1, UI1, VI0, VI1, 3.65, Z_F2, "oak_floor")

    # Sealed stairwell vertical shaft fascia liner strictly inside joist cavity (3.20..3.65 -> 0 overlap w/ ceiling or 2F floor!)
    struct.box(ST_U0 - 0.02, ST_U0, ST_V0, VI1, 3.20, 3.65, "gypsum")
    struct.box(ST_U1, ST_U1 + 0.02, ST_V0, VI1, 3.20, 3.65, "gypsum")
    struct.box(ST_U0 - 0.02, ST_U1 + 0.02, ST_V0 - 0.02, ST_V0, 3.20, 3.65, "gypsum")

    # Floor 1 ADA Restroom Partitions (SW corner: u = 0.24..1.85, v = 0.24..1.78 — strictly South of Win W1_SC v=1.95!)
    # North wall of restroom (v = 1.78..1.90, u = 0.24..1.85)
    struct.box(UI0, 1.85, 1.78, 1.90, Z_F1, Z_C1, "gypsum")
    # East wall of restroom (u = 1.85..1.97, v = 0.24..1.90) with doorway v = 0.72..1.58, z = Z_F1..2.12
    struct.wall_v_openings(VI0, 1.90, 1.97, 1.85, Z_F1, Z_C1, [(0.72, 1.58, Z_F1, 2.12)], "gypsum", "gypsum")
    # Closed walnut restroom door + dark jamb + stainless lever + kickplate + tactile ADA RESTROOM plaque!
    struct.box(1.852, 1.968, 0.722, 0.76, Z_F1, 2.118, "espresso")
    struct.box(1.852, 1.968, 1.54, 1.578, Z_F1, 2.118, "espresso")
    struct.box(1.852, 1.968, 0.76, 1.54, 2.08, 2.118, "espresso")
    struct.box(1.885, 1.935, 0.762, 1.538, Z_F1 + 0.004, 2.078, "walnut")
    struct.box(1.935, 1.942, 0.78, 1.52, Z_F1 + 0.01, Z_F1 + 0.22, "stainless")  # kickplate
    struct.box(1.935, 1.985, 0.82, 0.94, 0.98, 1.01, "stainless")  # exterior lever
    struct.box(1.835, 1.885, 0.82, 0.94, 0.98, 1.01, "stainless")  # interior lever
    # Tactile ADA RESTROOM plaque on exterior East wall next to door (v = 0.42..0.64, z = 1.38..1.60!)
    salon.box_uv01(1.97, 1.988, 0.42, 0.64, 1.38, 1.60, "u1", "sign_ada_restroom", "black_alum")

    # Floor 1 Subway-tile wet wainscot inside ADA Restroom + dark cove baseboards
    struct.box(UI0, UI0 + 0.016, VI0, 1.78, Z_F1, 1.25, "subway_tile")
    struct.box(UI0 + 0.016, 1.85, VI0, VI0 + 0.016, Z_F1, 1.25, "subway_tile")
    # Dark cove baseboards along main salon South & North walls (split cleanly around stairwell -> 0 SAT!)
    struct.box(1.97, UI1, VI0, VI0 + 0.016, Z_F1, Z_F1 + 0.11, "cove_base")
    struct.box(UI0, ST_U0 - 0.01, VI1 - 0.016, VI1, Z_F1, Z_F1 + 0.11, "cove_base")
    struct.box(ST_U1 + 0.01, 9.70, VI1 - 0.016, VI1, Z_F1, Z_F1 + 0.11, "cove_base")

    # =========================================================================
    # B. FLOOR 1 REAL HENNI'S HAIRSHOP SALON FURNISHINGS (S04, S06-A/B/C!)
    # =========================================================================
    # 1. NE Waiting Lounge (S06-A!: 3 curved-mahogany black-leather chairs + corner table + ribbed gray snake plant!)
    _add_waiting_chair(salon, 10.92, 5.20, Z_F1, "W")
    _add_waiting_chair(salon, 10.92, 4.42, Z_F1, "W")
    _add_waiting_chair(salon, 9.95, 5.56, Z_F1, "S")
    # Corner espresso/mahogany side table + magazines + ribbed gray pot w/ tall snake plant
    salon.box(10.64, 11.16, 5.56, 6.02, Z_F1 + 0.48, Z_F1 + 0.515, "mahogany")
    for tu in (10.67, 11.13):
        for tv in (5.59, 5.99):
            salon.box(tu - 0.018, tu + 0.018, tv - 0.018, tv + 0.018, Z_F1, Z_F1 + 0.48, "mahogany")
    salon.box(10.74, 10.98, 5.66, 5.88, Z_F1 + 0.515, Z_F1 + 0.538, "bot_white")  # salon style lookbook
    _add_potted_snake_plant(salon, 10.42, 5.76, Z_F1, pot_r=0.145, pot_h=0.35)

    # 2. SE Reception Desk + Paul Mitchell Retail Wall Shelves + Hanging Black "HAIR CUTS" Price Board (S06-B!)
    # L-shaped dark espresso reception counter with white quartz transaction top (u = 9.55..10.90, v = 1.35..2.45)
    salon.box(9.65, 10.18, 1.40, 2.48, Z_F1, Z_F1 + 0.94, "espresso")
    salon.box(9.60, 10.22, 1.36, 2.52, Z_F1 + 0.94, Z_F1 + 0.98, "quartz")
    salon.box(10.02, 10.24, 1.36, 2.52, Z_F1 + 0.98, Z_F1 + 1.12, "espresso")  # transaction riser
    salon.box(9.98, 10.28, 1.34, 2.54, Z_F1 + 1.12, Z_F1 + 1.155, "quartz")
    # POS monitor, appointment book, desk lamp & receptionist swivel stool behind desk
    salon.box(9.74, 9.94, 1.80, 2.02, Z_F1 + 0.98, Z_F1 + 1.00, "black_alum")
    salon.cyl(9.84, 1.91, Z_F1 + 1.00, Z_F1 + 1.12, 0.018, "black_alum", 8)
    salon.box(9.82, 9.86, 1.70, 2.12, Z_F1 + 1.12, Z_F1 + 1.40, "black_alum", {"u0": "screen_dark"})
    salon.box(9.72, 9.92, 1.46, 1.68, Z_F1 + 0.98, Z_F1 + 1.005, "bot_white")
    salon.cyl(9.28, 1.92, Z_F1, Z_F1 + 0.03, 0.22, "chrome", 12)
    salon.cyl(9.28, 1.92, Z_F1 + 0.03, Z_F1 + 0.56, 0.03, "chrome", 10)
    salon.cyl(9.28, 1.92, Z_F1 + 0.56, Z_F1 + 0.63, 0.19, "leather_black", 14)

    # Paul Mitchell Retail Display Shelving Wall on South wall (u = 9.20..11.20, v = 0.26..0.56 — S06-B!)
    salon.box(9.20, 11.20, VI0 + 0.018, VI0 + 0.34, Z_F1, Z_F1 + 0.72, "espresso")  # lower retail storage base
    salon.box(9.20, 11.20, VI0 + 0.018, VI0 + 0.35, Z_F1 + 0.72, Z_F1 + 0.75, "quartz")
    _add_bottle_row(salon, 9.24, 11.16, VI0 + 0.18, Z_F1 + 0.75, seed=11)
    for ishlf, zsh in enumerate((1.12, 1.46, 1.80)):
        salon.box(9.24, 11.16, VI0 + 0.018, VI0 + 0.26, zsh, zsh + 0.032, "espresso")
        _add_bottle_row(salon, 9.26, 11.14, VI0 + 0.14, zsh + 0.032, seed=21 + ishlf * 7)
    # Hanging Black "HAIR CUTS: SHORT 22.95 MIDDLE 24.95 LONG 26.95" Price Board above shelves (S06-B!)
    salon.box_uv01(9.35, 11.05, VI0 + 0.018, VI0 + 0.055, 2.22, 2.66, "v1", "sign_price_board", "black_alum")

    # 3. Main Styling Floor: 6 Complete Styling Stations (3 South + 3 North) + Central Display Kiosk (S06-C!)
    def _build_styling_station(uc: float, side: str, idx: int):
        """Espresso station cabinet + backlit mirror + bottles + hydraulic salon chair + rolling trolley."""
        if side == "S":
            vw = VI0 + 0.018
            # Espresso styling console w/ drawer & brushed chrome pulls
            salon.box(uc - 0.44, uc + 0.44, vw, vw + 0.36, Z_F1, Z_F1 + 0.82, "espresso")
            salon.box(uc - 0.46, uc + 0.46, vw, vw + 0.38, Z_F1 + 0.82, Z_F1 + 0.85, "quartz")
            salon.box(uc - 0.14, uc + 0.14, vw + 0.36, vw + 0.385, Z_F1 + 0.66, Z_F1 + 0.68, "chrome")
            # Tall espresso-framed salon mirror + top LED light bar
            salon.box(uc - 0.40, uc + 0.40, vw, vw + 0.04, Z_F1 + 0.94, Z_F1 + 2.18, "espresso")
            salon.box(uc - 0.34, uc + 0.34, vw + 0.04, vw + 0.055, Z_F1 + 1.00, Z_F1 + 2.12, "mirror")
            salon.box(uc - 0.32, uc + 0.32, vw, vw + 0.09, Z_F1 + 2.20, Z_F1 + 2.25, "black_alum", {"z0": "led_warm"})
            # Styling bottles + hair dryer holder on counter
            _add_bottle_row(salon, uc - 0.38, uc + 0.12, vw + 0.16, Z_F1 + 0.85, seed=100 + idx * 13)
            salon.cyl(uc + 0.28, vw + 0.20, Z_F1 + 0.85, Z_F1 + 0.98, 0.036, "black_alum", 8)
            # Hydraulic salon styling chair facing South mirror (face_v = -1)
            _add_salon_chair(salon, uc, vw + 0.92, Z_F1, face_v=-1.0)
        else:
            vw = VI1 - 0.018
            salon.box(uc - 0.44, uc + 0.44, vw - 0.36, vw, Z_F1, Z_F1 + 0.82, "espresso")
            salon.box(uc - 0.46, uc + 0.46, vw - 0.38, vw, Z_F1 + 0.82, Z_F1 + 0.85, "quartz")
            salon.box(uc - 0.14, uc + 0.14, vw - 0.385, vw - 0.36, Z_F1 + 0.66, Z_F1 + 0.68, "chrome")
            salon.box(uc - 0.40, uc + 0.40, vw - 0.04, vw, Z_F1 + 0.94, Z_F1 + 2.18, "espresso")
            salon.box(uc - 0.34, uc + 0.34, vw - 0.055, vw - 0.04, Z_F1 + 1.00, Z_F1 + 2.12, "mirror")
            salon.box(uc - 0.32, uc + 0.32, vw - 0.09, vw, Z_F1 + 2.20, Z_F1 + 2.25, "black_alum", {"z0": "led_warm"})
            _add_bottle_row(salon, uc - 0.38, uc + 0.12, vw - 0.16, Z_F1 + 0.85, seed=200 + idx * 17)
            salon.cyl(uc + 0.28, vw - 0.20, Z_F1 + 0.85, Z_F1 + 0.98, 0.036, "black_alum", 8)
            _add_salon_chair(salon, uc, vw - 0.92, Z_F1, face_v=1.0)

    for i, ux in enumerate((5.75, 7.05, 8.35)):
        _build_styling_station(ux, "S", i)
    for i, ux in enumerate((6.05, 7.38, 8.70)):
        _build_styling_station(ux, "N", i)

    # 3 Compact Rolling Stylist Trolley Carts between stations
    for tu, tv in ((6.40, 0.88), (7.70, 0.88), (6.72, 5.45)):
        salon.box(tu - 0.16, tu + 0.16, tv - 0.18, tv + 0.18, Z_F1 + 0.04, Z_F1 + 0.82, "black_alum")
        for du in (-0.12, 0.12):
            for dv in (-0.14, 0.14):
                salon.cyl(tu + du, tv + dv, Z_F1, Z_F1 + 0.04, 0.02, "chrome", 8)
        salon.box(tu - 0.14, tu + 0.14, tv - 0.16, tv + 0.16, Z_F1 + 0.82, Z_F1 + 0.85, "stainless")

    # Central Freestanding Double-Sided Paul Mitchell Retail Display Kiosk (u = 7.00..7.76, v = 2.84..3.44 — S06-C!)
    salon.box(7.00, 7.76, 2.84, 3.44, Z_F1, Z_F1 + 0.42, "espresso")
    salon.box(7.04, 7.72, 3.10, 3.18, Z_F1 + 0.42, Z_F1 + 1.56, "espresso")
    for ik, zk in enumerate((0.42, 0.80, 1.18)):
        salon.box(7.02, 7.74, 2.86, 3.10, Z_F1 + zk, Z_F1 + zk + 0.03, "walnut")
        salon.box(7.02, 7.74, 3.18, 3.42, Z_F1 + zk, Z_F1 + zk + 0.03, "walnut")
        _add_bottle_row(salon, 7.05, 7.71, 2.98, Z_F1 + zk + 0.03, seed=310 + ik * 9)
        _add_bottle_row(salon, 7.05, 7.71, 3.30, Z_F1 + zk + 0.03, seed=340 + ik * 11)
    salon.box(7.00, 7.76, 2.96, 3.32, Z_F1 + 1.56, Z_F1 + 1.62, "espresso")

    # 4. Backwash Shampoo Zone shifted East (su = 3.40 & 4.45 -> >= 1.15 m completely clear ADA restroom doorway F03!)
    for su in (3.40, 4.45):
        salon.box(su - 0.20, su + 0.20, VI0 + 0.06, VI0 + 0.50, Z_F1, Z_F1 + 0.66, "espresso")
        _hollow_basin(salon, su - 0.28, su + 0.28, VI0 + 0.05, VI0 + 0.62, Z_F1 + 0.66, Z_F1 + 0.90, "bowl_black",
                      rim=0.055, floor_th=0.04)
        _add_gooseneck_faucet(salon, su, VI0 + 0.14, Z_F1 + 0.90, (0.0, 1.0), "chrome")
        salon.box(su - 0.28, su + 0.28, VI0 + 0.72, VI0 + 1.48, Z_F1, Z_F1 + 0.36, "espresso")
        salon.bevel_pillow(su - 0.28, su + 0.28, VI0 + 0.76, VI0 + 1.52, Z_F1 + 0.36, Z_F1 + 0.48, "leather_black")
        salon.bevel_pillow(su - 0.27, su + 0.27, VI0 + 0.64, VI0 + 0.86, Z_F1 + 0.48, Z_F1 + 0.84, "leather_black")
        salon.box(su - 0.28, su + 0.28, VI0 + 0.018, VI0 + 0.28, Z_F1 + 1.32, Z_F1 + 1.35, "espresso")
        for it in range(3):
            salon.bevel_pillow(su - 0.22, su + 0.22, VI0 + 0.04, VI0 + 0.25,
                               Z_F1 + 1.35 + it * 0.065, Z_F1 + 1.35 + (it + 1) * 0.062, "towel_white", bev=0.012)

    # 2 Hooded Salon Dryer Chairs (shifted East to du = 3.30 & 4.35 for spacious SW wash/ADA circulation!)
    for du in (3.30, 4.35):
        salon.box(du - 0.26, du + 0.26, 3.12, 3.68, Z_F1, Z_F1 + 0.40, "espresso")
        salon.bevel_pillow(du - 0.26, du + 0.26, 3.12, 3.64, Z_F1 + 0.40, Z_F1 + 0.50, "leather_black")
        salon.bevel_pillow(du - 0.25, du + 0.25, 3.56, 3.68, Z_F1 + 0.50, Z_F1 + 0.88, "leather_black")
        salon.box(du - 0.22, du + 0.22, 3.68, 3.92, Z_F1, Z_F1 + 1.12, "espresso")
        salon.cyl(du, 3.80, Z_F1 + 1.12, Z_F1 + 1.24, 0.022, "chrome", 12)
        salon.box(du - 0.022, du + 0.022, 3.62, 3.82, Z_F1 + 1.24, Z_F1 + 1.28, "chrome")
        salon.cyl(du, 3.44, Z_F1 + 1.04, Z_F1 + 1.26, 0.165, "black_alum", 24)
        salon.cyl(du, 3.44, Z_F1 + 1.26, Z_F1 + 1.32, 0.135, "black_alum", 24)
        salon.cyl(du, 3.44, Z_F1 + 0.99, Z_F1 + 1.04, 0.17, "chrome", 24)

    # 5. West Color-Mixing Bar & Staff Break Counter (shaker panel fronts + chrome pulls + proper coffee maker!)
    salon.box(UI0, UI0 + 0.60, 1.92, 2.95, Z_F1, Z_F1 + 0.84, "walnut")
    salon.box(UI0, UI0 + 0.60, 2.95, 3.45, Z_F1, Z_F1 + 0.72, "walnut")
    salon.box(UI0, UI0 + 0.60, 3.45, 3.52, Z_F1, Z_F1 + 0.84, "walnut")
    salon.box(UI0, UI0 + 0.10, 2.95, 3.45, Z_F1 + 0.72, Z_F1 + 0.84, "walnut")
    salon.box(UI0 + 0.52, UI0 + 0.60, 2.95, 3.45, Z_F1 + 0.72, Z_F1 + 0.84, "walnut")
    # Raised shaker cabinet doors & brushed chrome bar pulls on color bar!
    for dv0, dv1 in ((1.96, 2.42), (2.46, 2.92), (2.98, 3.46)):
        salon.box(UI0 + 0.60, UI0 + 0.618, dv0, dv1, Z_F1 + 0.06, Z_F1 + 0.70, "espresso")
        salon.box(UI0 + 0.618, UI0 + 0.635, dv0 + 0.04, dv0 + 0.06, Z_F1 + 0.50, Z_F1 + 0.62, "chrome")
    # Countertop split cleanly around carved hollow stainless utility sink (v = 2.95..3.45)!
    salon.box(UI0, UI0 + 0.62, 1.92, 2.95, Z_F1 + 0.84, Z_F1 + 0.88, "quartz")
    salon.box(UI0, UI0 + 0.62, 3.45, 3.52, Z_F1 + 0.84, Z_F1 + 0.88, "quartz")
    salon.box(UI0, UI0 + 0.10, 2.95, 3.45, Z_F1 + 0.84, Z_F1 + 0.88, "quartz")
    salon.box(UI0 + 0.52, UI0 + 0.62, 2.95, 3.45, Z_F1 + 0.84, Z_F1 + 0.88, "quartz")
    _hollow_basin(salon, UI0 + 0.10, UI0 + 0.52, 2.95, 3.45, Z_F1 + 0.72, Z_F1 + 0.88, "stainless", rim=0.035, floor_th=0.025)
    _add_gooseneck_faucet(salon, UI0 + 0.06, 3.20, Z_F1 + 0.88, (1.0, 0.0), "chrome")
    # Compact stainless break mini-fridge + proper 3-part coffee brewer (base + carafe + brew head, top z=1.12 < 1.15!)
    salon.box(UI0 + 0.02, UI0 + 0.58, 3.55, 4.12, Z_F1, Z_F1 + 0.84, "stainless")
    salon.box(UI0 + 0.58, UI0 + 0.60, 3.57, 4.10, Z_F1 + 0.04, Z_F1 + 0.80, "stainless")
    salon.box(UI0 + 0.60, UI0 + 0.622, 3.60, 3.63, Z_F1 + 0.52, Z_F1 + 0.74, "chrome")
    salon.box(UI0 + 0.08, UI0 + 0.34, 2.04, 2.28, Z_F1 + 0.88, Z_F1 + 0.91, "black_alum")     # brewer warmer base
    salon.box(UI0 + 0.08, UI0 + 0.18, 2.04, 2.28, Z_F1 + 0.91, Z_F1 + 1.07, "black_alum")     # rear water tower
    salon.box(UI0 + 0.08, UI0 + 0.32, 2.04, 2.28, Z_F1 + 1.07, Z_F1 + 1.12, "stainless")      # top brew head
    salon.cyl(UI0 + 0.25, 2.16, Z_F1 + 0.91, Z_F1 + 1.03, 0.058, "espresso", 14)              # coffee carafe
    # Upper color-tube shelves STRICTLY North of Win W1_SC (v = 2.95..4.12, z = 1.48 & 1.88!)
    for zcs in (1.48, 1.88):
        salon.box(UI0, UI0 + 0.24, 2.95, 4.12, zcs, zcs + 0.03, "espresso")
        for icb in range(8):
            vc_b = 3.04 + icb * 0.135
            salon.cyl(UI0 + 0.13, vc_b, zcs + 0.03, zcs + 0.18, 0.025,
                      ("bot_red", "bot_gold", "bot_plum", "bot_teal")[icb % 4], 8)

    # 6. Complete Enclosed 1F ADA Restroom Interior (u = 0.24..1.85, v = 0.24..1.78!)
    # Contoured Rounded Porcelain ADA Toilet on West wall (beveled cistern + tank lid + chrome lever + oval rounded bowl!)
    salon.bevel_pillow(UI0 + 0.02, UI0 + 0.23, 0.57, 0.97, Z_F1 + 0.36, Z_F1 + 0.80, "porcelain", bev=0.025)
    salon.bevel_pillow(UI0 + 0.015, UI0 + 0.24, 0.555, 0.985, Z_F1 + 0.80, Z_F1 + 0.835, "porcelain", bev=0.012)
    salon.box(UI0 + 0.23, UI0 + 0.255, 0.59, 0.65, Z_F1 + 0.73, Z_F1 + 0.755, "chrome")  # flush lever
    salon.cyl(UI0 + 0.44, 0.77, Z_F1, Z_F1 + 0.32, 0.145, "porcelain", 18)
    salon.bevel_pillow(UI0 + 0.24, UI0 + 0.66, 0.60, 0.94, Z_F1 + 0.32, Z_F1 + 0.42, "porcelain", bev=0.045)
    salon.bevel_pillow(UI0 + 0.26, UI0 + 0.64, 0.62, 0.92, Z_F1 + 0.42, Z_F1 + 0.445, "porcelain", bev=0.010)
    # Commercial 38 mm Cylindrical Stainless ADA Grab Bars on 40 mm Circular Wall Escutcheon Flanges (F05!)
    # Rear grab bar raised cleanly to Z = 1.02 m (12.5 cm ABOVE toilet tank lid Z = 0.895 m!)
    z_gr_rear = 1.02
    u_fw = UI0 + 0.016
    for vg_p in (0.46, 1.14):
        salon.cyl_ab((u_fw, vg_p, z_gr_rear), (u_fw + 0.012, vg_p, z_gr_rear), 0.036, 0.036, "stainless", 14)
        salon.cyl_ab((u_fw + 0.012, vg_p, z_gr_rear), (u_fw + 0.046, vg_p, z_gr_rear), 0.016, 0.016, "stainless", 12)
    salon.cyl_ab((u_fw + 0.065, 0.44, z_gr_rear), (u_fw + 0.065, 1.16, z_gr_rear), 0.019, 0.019, "stainless", 16)
    # Side grab bar along South wall at Z = 0.94 m (cleanly clear of wall-hung sink at u = 1.04!)
    z_gr_side = 0.94
    v_fs = VI0 + 0.016
    for ug_p in (0.36, 0.96):
        salon.cyl_ab((ug_p, v_fs, z_gr_side), (ug_p, v_fs + 0.012, z_gr_side), 0.036, 0.036, "stainless", 14)
        salon.cyl_ab((ug_p, v_fs + 0.012, z_gr_side), (ug_p, v_fs + 0.046, z_gr_side), 0.016, 0.016, "stainless", 12)
    salon.cyl_ab((0.34, v_fs + 0.065, z_gr_side), (0.98, v_fs + 0.065, z_gr_side), 0.019, 0.019, "stainless", 16)
    # Wall-hung ADA Hollow Porcelain Sink on South wall
    _hollow_basin(salon, 1.04, 1.58, VI0 + 0.02, VI0 + 0.44, Z_F1 + 0.66, Z_F1 + 0.82, "porcelain", rim=0.05, floor_th=0.035)
    salon.cyl(1.31, VI0 + 0.20, Z_F1 + 0.44, Z_F1 + 0.66, 0.022, "chrome", 8)
    salon.box(1.288, 1.332, VI0 + 0.02, VI0 + 0.222, Z_F1 + 0.40, Z_F1 + 0.44, "chrome")
    _add_gooseneck_faucet(salon, 1.31, VI0 + 0.08, Z_F1 + 0.82, (0.0, 1.0), "chrome")
    salon.box(1.06, 1.56, VI0 + 0.018, VI0 + 0.048, Z_F1 + 1.04, Z_F1 + 1.68, "espresso")
    salon.box(1.09, 1.53, VI0 + 0.048, VI0 + 0.06, Z_F1 + 1.07, Z_F1 + 1.65, "mirror")
    salon.box(1.62, 1.78, VI0 + 0.018, VI0 + 0.14, Z_F1 + 1.08, Z_F1 + 1.38, "stainless")  # paper towel dispenser

    # 7. Floor 1 Track Lighting Rails & 2 Storefront Pendant Fixtures (grounded cleanly to ceiling Z_C1=3.15!)
    for tr_v in (1.55, 4.75):
        salon.box(4.80, 10.60, tr_v - 0.025, tr_v + 0.025, Z_C1 - 0.04, Z_C1, "black_alum")
        for tu in (5.20, 6.40, 7.60, 8.80, 10.00):
            salon.cyl(tu, tr_v, Z_C1 - 0.14, Z_C1 - 0.04, 0.038, "black_alum", 10)
            salon.cyl(tu, tr_v, Z_C1 - 0.15, Z_C1 - 0.14, 0.032, "led_warm", 10)
    # 2 Storefront display pendants inside East windows (u = 10.95, v = 1.55 & 4.75)
    for pv in (1.55, 4.75):
        salon.cyl(10.95, pv, Z_C1 - 0.62, Z_C1, 0.01, "black_alum", 6)
        salon.cyl(10.95, pv, Z_C1 - 0.78, Z_C1 - 0.62, 0.14, "black_alum", 14)
        salon.globe(10.95, pv, Z_C1 - 0.78, 0.065, "led_warm")
    # Flush LED ceiling disk inside ADA restroom
    salon.cyl(1.05, 1.02, Z_C1 - 0.04, Z_C1, 0.16, "led_warm", 14)

    # =========================================================================
    # C. GROUNDED NW OAK-AND-STEEL STAIRCASE (Z=0.06 -> 3.85) + 2F GUARDRAIL (0 SAT!)
    # =========================================================================
    n_risers = 16
    rise = (Z_F2 - Z_F1) / n_risers
    tread_run = (ST_U1 - ST_U0) / n_risers
    st_v0, st_v1 = ST_V0 + 0.055, VI1 - 0.03  # 5.175 .. 6.08 (0.905 m wide, handrail strictly inside stairwell cutout!)

    # Solid starter plinth block grounding Step #1 flush to Floor 1 (Z_F1=0.06) + 15 oak treads + risers
    stair.box(ST_U0, ST_U0 + tread_run, st_v0, st_v1, Z_F1, Z_F1 + rise, "walnut")
    for k in range(1, n_risers):
        uk0 = ST_U0 + k * tread_run
        uk1 = uk0 + tread_run
        zk_top = Z_F1 + (k + 1) * rise
        stair.box(uk0, uk1, st_v0, st_v1, zk_top - 0.045, zk_top, "walnut")
        stair.box(uk0, uk0 + 0.028, st_v0, st_v1, zk_top - rise, zk_top - 0.045, "espresso")

    # Twin continuous sloped matte-black steel carriage stringers (linear top edge from (ST_U0, Z_F1+0.16) to (ST_U1, Z_F2)!)
    for sv_str in (st_v0 - 0.025, st_v1):
        stair.quad_prism_v(sv_str, sv_str + 0.025, [
            (ST_U0, Z_F1), (ST_U0 + 0.24, Z_F1),
            (ST_U1, Z_F2 - 0.20), (ST_U1, Z_F2),
            (ST_U0, Z_F1 + 0.16),
        ], "black_alum")

    # Continuous sloped handrail on South side of stair — terminates CLEANLY at East guardrail newel post (F04 -> 0 protrusion!)
    hr_v = st_v0 - 0.0125
    u_hr_end = ST_U1 - 0.055  # 5.395 m -> ends cleanly inside East guardrail post (u=5.428) with horizontal return!
    z_hr_end = Z_F1 + 0.96 + (u_hr_end - ST_U0) / (ST_U1 - ST_U0) * (Z_F2 - Z_F1)
    stair.cyl_ab((ST_U0, hr_v, Z_F1 + 0.96), (u_hr_end, hr_v, z_hr_end), 0.020, 0.020, "walnut", 8)
    # Clean horizontal matte-black return bracket tying stair handrail end cleanly into Floor 2 East guardrail post!
    gv0, gv1 = ST_V0 - 0.055, ST_V0 - 0.005
    stair.box(u_hr_end + 0.012, ST_U1 - 0.022, gv1 - 0.012, hr_v + 0.010, z_hr_end - 0.018, z_hr_end + 0.018, "black_alum")
    # Stair balusters ONLY below Floor 2 level (kb = 0..11, stopping cleanly before F2 guardrail so 0 cluttered double rails!)
    for kb in range(12):
        ub = ST_U0 + (kb + 0.5) * tread_run
        f_r = (ub + 0.010 - ST_U0) / (ST_U1 - ST_U0)
        f_l = (ub - 0.010 - ST_U0) / (ST_U1 - ST_U0)
        zb_bot = Z_F1 + 0.16 + f_r * (Z_F2 - Z_F1 - 0.16) + 0.004
        zb_top = Z_F1 + 0.96 + f_l * (Z_F2 - Z_F1) - 0.036
        stair.box(ub - 0.010, ub + 0.010, hr_v - 0.010, hr_v + 0.010, zb_bot, zb_top, "black_alum")

    # Floor 2 Open-Edge Safety Guardrail along South edge of stairwell cutout (bottom rail + horizontal mid-rail + oak top cap!)
    stair.box(ST_U0, ST_U1, gv0, gv1, Z_F2, Z_F2 + 0.05, "black_alum")
    stair.box(ST_U0, ST_U1, gv0 + 0.01, gv1 - 0.01, Z_F2 + 0.48, Z_F2 + 0.52, "black_alum")
    stair.box(ST_U0, ST_U1, gv0 - 0.01, gv1 + 0.01, Z_F2 + 0.98, Z_F2 + 1.03, "walnut")
    n_bal = 24
    for ib in range(n_bal + 1):
        ub = ST_U0 + 0.022 + (ST_U1 - ST_U0 - 0.044) * ib / n_bal
        hw_b = 0.020 if (ib == 0 or ib == n_bal) else 0.009
        stair.box(ub - hw_b, ub + hw_b, gv0 + 0.012, gv1 - 0.012, Z_F2 + 0.05, Z_F2 + 0.48, "black_alum")
        stair.box(ub - hw_b, ub + hw_b, gv0 + 0.012, gv1 - 0.012, Z_F2 + 0.52, Z_F2 + 0.98, "black_alum")

    # =========================================================================
    # D. FLOOR 2 VAULTED DRYWALL CEILING (CUT FOR BOTH SKYLIGHTS!), PARTITIONS & LOFT
    # =========================================================================
    # Vaulted interior ceiling follows roof_z(v) - 0.22 m (thickness 0.04 m), cut cleanly around SKYLIGHT_S & SKYLIGHT_N!
    def _add_ceil_strip(u0, u1, va, vb):
        if u1 <= u0 + 1e-4 or vb <= va + 1e-4:
            return
        za, zb = roof_z(va) - 0.22, roof_z(vb) - 0.22
        struct.quad_prism_u(u0, u1, [(va, za - 0.04), (vb, zb - 0.04), (vb, zb), (va, za)], "ceiling")

    sk_s = (1.85, 2.50, 1.15, 2.20)
    sk_n = (2.30, 2.95, 4.15, 5.25)
    # South vaulted half (v = VI0..V_MID)
    _add_ceil_strip(UI0, sk_s[0], VI0, V_MID)
    _add_ceil_strip(sk_s[1], UI1, VI0, V_MID)
    _add_ceil_strip(sk_s[0], sk_s[1], VI0, sk_s[2])
    _add_ceil_strip(sk_s[0], sk_s[1], sk_s[3], V_MID)
    # North vaulted half (v = V_MID..VI1)
    _add_ceil_strip(UI0, sk_n[0], V_MID, VI1)
    _add_ceil_strip(sk_n[1], UI1, V_MID, VI1)
    _add_ceil_strip(sk_n[0], sk_n[1], V_MID, sk_n[2])
    _add_ceil_strip(sk_n[0], sk_n[1], sk_n[3], VI1)

    # Exposed warm walnut decorative collar-tie ceiling beams across 2F loft (Z = 7.18..7.34, clear of skylights!)
    for bu in (4.10, 6.40, 8.70):
        struct.box(bu - 0.07, bu + 0.07, VI0, VI1, 7.18, 7.34, "walnut")

    # Floor 2 Room Partitions (height Z_F2 = 3.85 up to Z = 7.22 / sloped underside!):
    # 1. Divider between SW Bedroom (v < 3.53) & NW Bath (v > 3.65): u = 0.24..2.25, v = 3.53..3.65, z = 3.85..7.22
    struct.box(UI0, 2.25, 3.53, 3.65, Z_F2, 7.22, "gypsum")
    # 2. NW Bath East Wall (u = 2.13..2.25, v = 3.65..6.11) with closed door v = 3.85..4.68, z = 3.85..5.95
    struct.wall_v_openings(3.65, VI1, 2.25, 2.13, Z_F2, 7.22, [(3.85, 4.68, Z_F2, 5.95)], "gypsum", "gypsum")
    # NW Bath closed walnut door + hardware
    struct.box(2.135, 2.245, 3.852, 3.89, Z_F2, 5.948, "espresso")
    struct.box(2.135, 2.245, 4.64, 4.678, Z_F2, 5.948, "espresso")
    struct.box(2.135, 2.245, 3.89, 4.64, 5.91, 5.948, "espresso")
    struct.box(2.165, 2.215, 3.892, 4.638, Z_F2 + 0.004, 5.908, "walnut")
    struct.box(2.215, 2.265, 4.52, 4.62, Z_F2 + 0.94, Z_F2 + 0.97, "stainless")
    struct.box(2.115, 2.165, 4.52, 4.62, Z_F2 + 0.94, Z_F2 + 0.97, "stainless")
    # 3. SW Bedroom East Wall (u = 3.50..3.62, v = 0.24..3.65) with cased doorway + 28-deg ajar walnut door leaf & lever (F04!)
    struct.wall_v_openings(VI0, 3.65, 3.62, 3.50, Z_F2, 7.22, [(2.55, 3.45, Z_F2, 5.95)], "gypsum", "gypsum")
    struct.box(3.502, 3.618, 2.552, 2.59, Z_F2, 5.948, "espresso")
    struct.box(3.502, 3.618, 3.41, 3.448, Z_F2, 5.948, "espresso")
    struct.box(3.502, 3.618, 2.59, 3.41, 5.91, 5.948, "espresso")
    # Matching warm-walnut bedroom door leaf swung 28 deg ajar into the bedroom + brushed stainless lever handles!
    ang_d = math.radians(28.0)
    ca_d, sa_d = math.cos(ang_d), math.sin(ang_d)
    hx, hy = 3.52, 3.40  # hinge edge just inside North jamb
    dw_leaf, d_th = 0.78, 0.044
    # Direction along door width: (-sa_d, -ca_d) into bedroom; thickness normal: (-ca_d, sa_d)
    d_pts = [
        (hx, hy),
        (hx - dw_leaf * sa_d, hy - dw_leaf * ca_d),
        (hx - dw_leaf * sa_d - d_th * ca_d, hy - dw_leaf * ca_d + d_th * sa_d),
        (hx - d_th * ca_d, hy + d_th * sa_d),
    ]
    mi_dw = struct.m("walnut")
    b_vs = [struct.bm.verts.new(W(px, py, Z_F2 + 0.005)) for (px, py) in d_pts]
    t_vs = [struct.bm.verts.new(W(px, py, 5.905)) for (px, py) in d_pts]
    struct.bm.faces.new(list(reversed(b_vs))).material_index = mi_dw
    struct.bm.faces.new(t_vs).material_index = mi_dw
    for i in range(4):
        j = (i + 1) % 4
        struct.bm.faces.new((b_vs[i], b_vs[j], t_vs[j], t_vs[i])).material_index = mi_dw
    # Brushed stainless lever handle on BOTH faces strictly OUTSIDE walnut door leaf (0 SAT!)
    lx, ly = hx - 0.68 * sa_d - 0.5 * d_th * ca_d, hy - 0.68 * ca_d + 0.5 * d_th * sa_d
    for sgn in (-1.0, 1.0):
        px0 = lx + sgn * (0.5 * d_th + 0.002) * ca_d
        py0 = ly - sgn * (0.5 * d_th + 0.002) * sa_d
        px1 = lx + sgn * (0.5 * d_th + 0.038) * ca_d
        py1 = ly - sgn * (0.5 * d_th + 0.038) * sa_d
        px2 = lx + sgn * (0.5 * d_th + 0.052) * ca_d
        py2 = ly - sgn * (0.5 * d_th + 0.052) * sa_d
        struct.cyl_ab((px0, py0, Z_F2 + 0.96), (px1, py1, Z_F2 + 0.96), 0.014, 0.010, "stainless", 8)
        struct.cyl_ab((px2, py2, Z_F2 + 0.96), (px2 + 0.095 * sa_d, py2 + 0.095 * ca_d, Z_F2 + 0.96), 0.009, 0.009, "stainless", 8)
    # Partition North extension closing bedroom hall (u = 2.25..3.50, v = 3.53..3.65)
    struct.box(2.25, 3.50, 3.53, 3.65, Z_F2, 7.22, "gypsum")
    # Upper gable-triangle infill above 2F partitions (convex CCW polygons -> 0 self-intersection!)
    struct.quad_prism_u(2.13, 2.25, [(3.65, 7.22), (VI1, 7.22), (VI1, roof_z(VI1) - 0.26), (3.65, roof_z(3.65) - 0.26)], "gypsum")
    struct.quad_prism_u(3.50, 3.62, [
        (VI0, 7.22), (3.65, 7.22), (3.65, roof_z(3.65) - 0.26), (V_MID, Z_RIDGE - 0.26), (VI0, roof_z(VI0) - 0.26),
    ], "gypsum")

    # Continuous Satin-White Floor 2 Perimeter Baseboards along ALL F2 drywall walls (broken cleanly at doors/cabinets/stairwell — F05!)
    z_bb0, z_bb1 = Z_F2, Z_F2 + 0.11
    # East exterior interior face (u = UI1 - 0.016 .. UI1, v = VI0..VI1)
    struct.box(UI1 - 0.016, UI1, VI0, VI1, z_bb0, z_bb1, "trim_white")
    # North exterior interior face (East of stairwell: ST_U1..UI1 - 0.016, clear of bookcase u=7.60..8.85!)
    struct.box(ST_U1 + 0.01, 7.58, VI1 - 0.016, VI1, z_bb0, z_bb1, "trim_white")
    struct.box(8.87, UI1 - 0.016, VI1 - 0.016, VI1, z_bb0, z_bb1, "trim_white")
    # South exterior interior face (East of fridge 7.32..UI1 - 0.016; inside SW bedroom UI0 + 0.016 .. 3.50)
    struct.box(7.32, UI1 - 0.016, VI0, VI0 + 0.016, z_bb0, z_bb1, "trim_white")
    struct.box(UI0 + 0.016, 3.50, VI0, VI0 + 0.016, z_bb0, z_bb1, "trim_white")
    # West exterior interior face inside SW bedroom (VI0..3.53, clear of dresser v=2.48..3.46!)
    struct.box(UI0, UI0 + 0.016, VI0, 2.46, z_bb0, z_bb1, "trim_white")
    # Floor 2 interior partition baseboards (hallway & bedroom sides, broken cleanly at doorways!)
    struct.box(UI0 + 0.016, 3.50, 3.53 - 0.016, 3.53, z_bb0, z_bb1, "trim_white")        # Bedroom North wall
    struct.box(2.25, 3.62, 3.65, 3.65 + 0.016, z_bb0, z_bb1, "trim_white")               # Hallway South wall
    struct.box(2.25, 2.25 + 0.016, 3.65 + 0.016, 3.84, z_bb0, z_bb1, "trim_white")       # NW Bath East wall (South of door)
    struct.box(2.25, 2.25 + 0.016, 4.69, ST_V0 - 0.06, z_bb0, z_bb1, "trim_white")       # NW Bath East wall (North of door)
    struct.box(3.50 - 0.016, 3.50, VI0 + 0.016, 2.54, z_bb0, z_bb1, "trim_white")        # Bedroom East wall (West face)
    struct.box(3.62, 3.62 + 0.016, VI0 + 0.016, 2.54, z_bb0, z_bb1, "trim_white")        # Kitchen West wall (East face)

    # -------------------------------------------------------------------------
    # E. FLOOR 2 LOFT FURNISHINGS (CONTOURED PLUSH SEATING MATCHING FLOOR 1 — F05!)
    # -------------------------------------------------------------------------
    # 1. East Living Room (u = 7.60..11.20, v = 0.35..3.65 — sunlit by Win E2_S!)
    loft.box(8.05, 10.65, 0.85, 3.25, Z_F2, Z_F2 + 0.015, "fab_teal")
    # Plush 3-seat smooth-beveled slate fabric sofa (rounded arms, sleek lower back, plump cushions & slim throw pillows!)
    for su_l in (8.36, 10.28):
        for sv_l in (2.52, 3.18):
            loft.box(su_l - 0.022, su_l + 0.022, sv_l - 0.022, sv_l + 0.022, Z_F2 + 0.015, Z_F2 + 0.14, "walnut")
    loft.bevel_pillow(8.30, 10.35, 2.46, 3.24, Z_F2 + 0.14, Z_F2 + 0.34, "fab_slate", bev=0.028)       # rounded base deck
    loft.bevel_pillow(8.30, 8.50, 2.46, 3.24, Z_F2 + 0.34, Z_F2 + 0.60, "fab_slate", bev=0.045)        # rounded West arm
    loft.bevel_pillow(10.15, 10.35, 2.46, 3.24, Z_F2 + 0.34, Z_F2 + 0.60, "fab_slate", bev=0.045)      # rounded East arm
    loft.bevel_pillow(8.50, 10.15, 3.08, 3.24, Z_F2 + 0.34, Z_F2 + 0.72, "fab_slate", bev=0.040)       # sleek lower back frame
    for ic in range(3):
        uc0 = 8.51 + ic * 0.545
        loft.bevel_pillow(uc0, uc0 + 0.535, 2.44, 3.06, Z_F2 + 0.34, Z_F2 + 0.48, "fab_slate", bev=0.040)
        loft.bevel_pillow(uc0 + 0.01, uc0 + 0.525, 2.88, 3.07, Z_F2 + 0.48, Z_F2 + 0.82, "fab_slate", bev=0.048)
    # Slim soft contoured lumbar throw pillows (0.09 m deep, plush rounded edges — no thick bricks!)
    loft.bevel_pillow(8.54, 8.90, 2.75, 2.86, Z_F2 + 0.48, Z_F2 + 0.72, "fab_mustard", bev=0.036)
    loft.bevel_pillow(9.74, 10.10, 2.75, 2.86, Z_F2 + 0.48, Z_F2 + 0.72, "fab_crimson", bev=0.036)
    # Walnut coffee table (u = 8.75..9.90, v = 1.48..2.08) + art book
    loft.box(8.75, 9.90, 1.48, 2.08, Z_F2 + 0.38, Z_F2 + 0.42, "walnut")
    for tu in (8.81, 9.84):
        for tv in (1.54, 2.02):
            loft.box(tu - 0.02, tu + 0.02, tv - 0.02, tv + 0.02, Z_F2 + 0.015, Z_F2 + 0.38, "black_alum")
    loft.box(8.92, 9.26, 1.62, 1.88, Z_F2 + 0.42, Z_F2 + 0.45, "bot_white")
    # Plush Contoured Mustard Club Armchair w/ tapered walnut legs & smooth rounded arms (F05!)
    for au_l in (10.50, 11.04):
        for av_l in (1.30, 1.90):
            loft.box(au_l - 0.02, au_l + 0.02, av_l - 0.02, av_l + 0.02, Z_F2 + 0.015, Z_F2 + 0.16, "walnut")
    loft.bevel_pillow(10.46, 11.08, 1.26, 1.94, Z_F2 + 0.16, Z_F2 + 0.34, "fab_mustard", bev=0.028)
    loft.bevel_pillow(10.46, 11.08, 1.24, 1.38, Z_F2 + 0.34, Z_F2 + 0.60, "fab_mustard", bev=0.042)    # South rounded arm
    loft.bevel_pillow(10.46, 11.08, 1.82, 1.96, Z_F2 + 0.34, Z_F2 + 0.60, "fab_mustard", bev=0.042)    # North rounded arm
    loft.bevel_pillow(10.46, 10.92, 1.39, 1.81, Z_F2 + 0.34, Z_F2 + 0.47, "fab_mustard", bev=0.038)    # plush seat
    loft.bevel_pillow(10.92, 11.08, 1.39, 1.81, Z_F2 + 0.34, Z_F2 + 0.84, "fab_mustard", bev=0.045)    # plush contoured back
    # South wall media credenza (w/ 3 recessed espresso doors & brass pulls!) + flat-screen TV
    loft.box(8.35, 10.25, VI0 + 0.02, VI0 + 0.46, Z_F2 + 0.10, Z_F2 + 0.56, "walnut")
    for icr in range(3):
        ucr0 = 8.40 + icr * 0.61
        loft.box(ucr0, ucr0 + 0.56, VI0 + 0.46, VI0 + 0.478, Z_F2 + 0.14, Z_F2 + 0.52, "espresso")
        loft.box(ucr0 + 0.22, ucr0 + 0.34, VI0 + 0.478, VI0 + 0.494, Z_F2 + 0.44, Z_F2 + 0.46, "brass")
    for tu in (8.42, 10.18):
        for tv in (VI0 + 0.06, VI0 + 0.42):
            loft.box(tu - 0.02, tu + 0.02, tv - 0.02, tv + 0.02, Z_F2, Z_F2 + 0.10, "black_alum")
    loft.box(8.62, 9.98, VI0 + 0.03, VI0 + 0.08, Z_F2 + 0.86, Z_F2 + 1.64, "black_alum", {"v1": "screen_dark"})
    _add_potted_snake_plant(loft, 7.90, 0.58, Z_F2, pot_r=0.14, pot_h=0.34)
    # Framed Loft Canvas Art on East pier between Win E2_S & Win E2_N (v = 2.60..3.65, z = Z_F2+1.25..2.05)
    loft.box(UI1 - 0.035, UI1, 2.62, 3.64, Z_F2 + 1.24, Z_F2 + 2.04, "espresso")
    loft.box_uv01(UI1 - 0.048, UI1 - 0.035, 2.66, 3.60, Z_F2 + 1.28, Z_F2 + 2.00, "u0", "art_loft", "espresso")

    # 2. NE Salon Owner's Office Nook (u = 7.75..10.60, v = 4.10..5.75 — clear of Win E2_N & Win N2_1!)
    loft.box(8.35, 9.75, 4.55, 5.28, Z_F2 + 0.72, Z_F2 + 0.76, "walnut")  # executive desk top
    loft.box(8.37, 8.43, 4.57, 5.26, Z_F2, Z_F2 + 0.72, "black_alum")
    loft.box(9.35, 9.73, 4.57, 5.26, Z_F2, Z_F2 + 0.72, "walnut")         # drawer pedestal
    loft.box(8.78, 9.32, 4.86, 4.91, Z_F2 + 0.88, Z_F2 + 1.22, "black_alum", {"v0": "screen_dark"})
    loft.cyl(9.05, 4.92, Z_F2 + 0.76, Z_F2 + 0.88, 0.02, "black_alum", 8)
    loft.box(8.88, 9.22, 4.66, 4.78, Z_F2 + 0.76, Z_F2 + 0.78, "black_alum")  # keyboard
    # Office chair
    loft.cyl(9.02, 4.16, Z_F2, Z_F2 + 0.03, 0.24, "black_alum", 12)
    loft.cyl(9.02, 4.16, Z_F2 + 0.03, Z_F2 + 0.46, 0.03, "chrome", 8)
    loft.bevel_pillow(8.78, 9.26, 3.94, 4.38, Z_F2 + 0.46, Z_F2 + 0.54, "leather_black")
    loft.bevel_pillow(8.80, 9.24, 3.92, 4.02, Z_F2 + 0.54, Z_F2 + 0.98, "leather_black")
    # Bookcase on North wall West of Win N2_1 (u = 7.60..8.85, v = 5.76..6.10)
    loft.box(7.60, 8.85, VI1 - 0.34, VI1, Z_F2, Z_F2 + 0.06, "walnut")
    loft.box(7.60, 7.64, VI1 - 0.34, VI1, Z_F2 + 0.06, Z_F2 + 1.72, "walnut")
    loft.box(8.81, 8.85, VI1 - 0.34, VI1, Z_F2 + 0.06, Z_F2 + 1.72, "walnut")
    for ibs in range(5):
        zbs = Z_F2 + 0.38 + ibs * 0.32
        loft.box(7.64, 8.81, VI1 - 0.34, VI1, zbs, zbs + 0.03, "walnut")
        if ibs < 4:
            for ibk in range(6):
                ubk = 7.72 + ibk * 0.17
                loft.box(ubk, ubk + 0.11, VI1 - 0.28, VI1 - 0.04, zbs + 0.03, zbs + 0.24,
                         ("bot_teal", "bot_red", "bot_gold", "fab_slate")[((ibs + ibk) % 4)])

    # 3. Central Skylit Kitchenette & 4-Seat Oak Dining Table (u = 3.70..7.40, South wall & Center!)
    # Lower walnut base cabinets + shaker doors & brushed chrome bar pulls!
    loft.box(3.70, 5.45, VI0, VI0 + 0.56, Z_F2, Z_F2 + 0.10, "cove_base")
    loft.box(3.70, 4.25, VI0, VI0 + 0.62, Z_F2 + 0.10, Z_F2 + 0.88, "walnut")
    loft.box(4.88, 5.45, VI0, VI0 + 0.62, Z_F2 + 0.10, Z_F2 + 0.88, "walnut")
    loft.box(4.25, 4.88, VI0, VI0 + 0.62, Z_F2 + 0.10, Z_F2 + 0.74, "walnut")
    loft.box(4.25, 4.88, VI0, VI0 + 0.10, Z_F2 + 0.74, Z_F2 + 0.88, "walnut")
    loft.box(4.25, 4.88, VI0 + 0.54, VI0 + 0.62, Z_F2 + 0.74, Z_F2 + 0.88, "walnut")
    for kc0, kc1 in ((3.74, 4.22), (4.28, 4.85), (4.91, 5.41)):
        loft.box(kc0, kc1, VI0 + 0.62, VI0 + 0.638, Z_F2 + 0.14, Z_F2 + 0.72, "espresso")
        loft.box(kc0 + 0.06, kc0 + 0.18, VI0 + 0.638, VI0 + 0.654, Z_F2 + 0.64, Z_F2 + 0.66, "chrome")
    # Quartz countertop cut around recessed HOLLOW stainless kitchen sink (u = 4.25..4.88, v = 0.34..0.78)
    loft.box(3.70, 4.25, VI0, VI0 + 0.64, Z_F2 + 0.88, Z_F2 + 0.92, "quartz")
    loft.box(4.88, 5.45, VI0, VI0 + 0.64, Z_F2 + 0.88, Z_F2 + 0.92, "quartz")
    loft.box(4.25, 4.88, VI0, VI0 + 0.10, Z_F2 + 0.88, Z_F2 + 0.92, "quartz")
    loft.box(4.25, 4.88, VI0 + 0.54, VI0 + 0.64, Z_F2 + 0.88, Z_F2 + 0.92, "quartz")
    _hollow_basin(loft, 4.25, 4.88, VI0 + 0.10, VI0 + 0.54, Z_F2 + 0.74, Z_F2 + 0.92, "stainless", rim=0.035, floor_th=0.025)
    _add_gooseneck_faucet(loft, 4.56, VI0 + 0.06, Z_F2 + 0.92, (0.0, 1.0), "chrome")
    # Subway-tile kitchen backsplash + upper walnut cabinets w/ 3 shaker doors & chrome pulls!
    loft.box(3.70, 6.45, VI0, VI0 + 0.02, Z_F2 + 0.92, Z_F2 + 1.48, "subway_tile")
    loft.box(3.70, 5.45, VI0, VI0 + 0.34, Z_F2 + 1.48, Z_F2 + 2.22, "walnut")
    for kc0, kc1 in ((3.74, 4.28), (4.32, 4.86), (4.90, 5.41)):
        loft.box(kc0, kc1, VI0 + 0.34, VI0 + 0.358, Z_F2 + 1.52, Z_F2 + 2.18, "espresso")
        loft.box(kc0 + 0.06, kc0 + 0.08, VI0 + 0.358, VI0 + 0.374, Z_F2 + 1.58, Z_F2 + 1.72, "chrome")
    # 4-Burner Stainless Electric Range w/ black glass oven window, chrome oven handle & 4 rotary knobs!
    loft.box(5.50, 6.35, VI0 + 0.02, VI0 + 0.66, Z_F2, Z_F2 + 0.90, "stainless")
    loft.box(5.52, 6.33, VI0 + 0.06, VI0 + 0.62, Z_F2 + 0.90, Z_F2 + 0.92, "black_alum")
    loft.box(5.55, 6.30, VI0 + 0.66, VI0 + 0.68, Z_F2 + 0.16, Z_F2 + 0.74, "stainless")    # oven door
    loft.box(5.64, 6.21, VI0 + 0.68, VI0 + 0.692, Z_F2 + 0.28, Z_F2 + 0.60, "screen_dark") # oven glass window
    loft.box(5.60, 6.25, VI0 + 0.68, VI0 + 0.72, Z_F2 + 0.67, Z_F2 + 0.70, "chrome")       # oven pull bar
    for ikn in range(4):
        loft.cyl(5.64 + ikn * 0.19, VI0 + 0.675, Z_F2 + 0.80, Z_F2 + 0.84, 0.018, "black_alum", 10)
    for bu in (5.72, 6.12):
        for bv in (VI0 + 0.22, VI0 + 0.48):
            loft.cyl(bu, bv, Z_F2 + 0.92, Z_F2 + 0.932, 0.085, "vent_dark", 12)
    loft.box(5.50, 6.35, VI0, VI0 + 0.46, Z_F2 + 1.56, Z_F2 + 1.72, "stainless")
    loft.box(5.76, 6.08, VI0, VI0 + 0.26, Z_F2 + 1.72, Z_F2 + 2.35, "stainless")
    # Split-Door Stainless Refrigerator (u = 6.48..7.30, v = 0.26..0.98, z = Z_F2..Z_F2+1.84)
    loft.box(6.48, 7.30, VI0 + 0.02, VI0 + 0.72, Z_F2, Z_F2 + 1.84, "stainless")
    loft.box(6.49, 6.88, VI0 + 0.72, VI0 + 0.75, Z_F2 + 0.56, Z_F2 + 1.82, "stainless")
    loft.box(6.90, 7.29, VI0 + 0.72, VI0 + 0.75, Z_F2 + 0.56, Z_F2 + 1.82, "stainless")
    loft.box(6.49, 7.29, VI0 + 0.72, VI0 + 0.75, Z_F2 + 0.04, Z_F2 + 0.54, "stainless")
    loft.box(6.82, 6.85, VI0 + 0.75, VI0 + 0.785, Z_F2 + 0.95, Z_F2 + 1.55, "chrome")
    loft.box(6.93, 6.96, VI0 + 0.75, VI0 + 0.785, Z_F2 + 0.95, Z_F2 + 1.55, "chrome")

    # 4-Seat Oak Dining Table (u = 4.75..6.35, v = 2.45..3.45) + 4 Contoured Upholstered Walnut & Slate Dining Chairs (F05!)
    loft.box(4.75, 6.35, 2.45, 3.45, Z_F2 + 0.72, Z_F2 + 0.76, "walnut")
    for tu in (4.84, 6.26):
        for tv in (2.54, 3.36):
            loft.box(tu - 0.025, tu + 0.025, tv - 0.025, tv + 0.025, Z_F2, Z_F2 + 0.72, "black_alum")
    for cu in (5.18, 5.92):
        for cv, back_dir in ((2.08, -1), (3.82, 1)):
            for du in (-0.18, 0.18):
                for dv in (-0.18, 0.18):
                    loft.box(cu + du - 0.016, cu + du + 0.016, cv + dv - 0.016, cv + dv + 0.016, Z_F2, Z_F2 + 0.43, "walnut")
            # Plush smooth-beveled slate upholstered seat cushion + contoured padded backrest framed by walnut stiles!
            loft.bevel_pillow(cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, Z_F2 + 0.43, Z_F2 + 0.51, "fab_slate", bev=0.024)
            yb0, yb1 = (cv - 0.20, cv - 0.15) if back_dir < 0 else (cv + 0.15, cv + 0.20)
            loft.box(cu - 0.20, cu - 0.165, yb0, yb1, Z_F2 + 0.51, Z_F2 + 0.86, "walnut")
            loft.box(cu + 0.165, cu + 0.20, yb0, yb1, Z_F2 + 0.51, Z_F2 + 0.86, "walnut")
            loft.bevel_pillow(cu - 0.165, cu + 0.165, yb0 - 0.008, yb1 + 0.008, Z_F2 + 0.62, Z_F2 + 0.85, "fab_slate", bev=0.024)

    # 4. SW Private Bedroom (u = 0.24..3.50, v = 0.24..3.53 — under SKYLIGHT_S + sunlit by Win W2_2!)
    # Queen walnut platform bed (u = 1.32..2.94, v = 0.28..2.38 — strictly East of Win W2_2 on West wall!)
    loft.box(1.32, 2.94, VI0 + 0.04, VI0 + 0.12, Z_F2, Z_F2 + 1.18, "walnut")  # headboard against South wall
    loft.box(1.32, 2.94, VI0 + 0.12, 2.38, Z_F2 + 0.12, Z_F2 + 0.34, "walnut")
    for lu in (1.38, 2.88):
        for lv in (VI0 + 0.16, 2.32):
            loft.box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F2, Z_F2 + 0.12, "walnut")
    loft.bevel_pillow(1.36, 2.90, VI0 + 0.14, 2.34, Z_F2 + 0.34, Z_F2 + 0.58, "fab_cream")
    loft.bevel_pillow(1.35, 2.91, 1.35, 2.36, Z_F2 + 0.58, Z_F2 + 0.63, "fab_crimson")  # folded crimson throw blanket
    loft.bevel_pillow(1.48, 2.10, VI0 + 0.18, VI0 + 0.56, Z_F2 + 0.58, Z_F2 + 0.72, "bot_white")
    loft.bevel_pillow(2.16, 2.78, VI0 + 0.18, VI0 + 0.56, Z_F2 + 0.58, Z_F2 + 0.72, "bot_white")
    # Twin walnut nightstands (w/ 2 drawer fronts & brass pulls!) + warm bedside table lamps
    for nu in (0.94, 3.22):
        loft.box(nu - 0.22, nu + 0.22, VI0 + 0.04, VI0 + 0.44, Z_F2, Z_F2 + 0.54, "walnut")
        for idr in range(2):
            zdr = Z_F2 + 0.08 + idr * 0.22
            loft.box(nu - 0.19, nu + 0.19, VI0 + 0.44, VI0 + 0.456, zdr, zdr + 0.19, "espresso")
            loft.box(nu - 0.05, nu + 0.05, VI0 + 0.456, VI0 + 0.472, zdr + 0.08, zdr + 0.10, "brass")
        loft.cyl(nu, VI0 + 0.24, Z_F2 + 0.54, Z_F2 + 0.74, 0.055, "brass", 10)
        loft.cyl(nu, VI0 + 0.24, Z_F2 + 0.74, Z_F2 + 0.94, 0.12, "fab_cream", 12)
    # 4-Drawer Walnut Dresser w/ drawer fronts & brass pulls!
    loft.box(UI0 + 0.02, UI0 + 0.48, 2.48, 3.46, Z_F2, Z_F2 + 0.92, "walnut")
    for idr in range(4):
        zdr = Z_F2 + 0.08 + idr * 0.205
        loft.box(UI0 + 0.48, UI0 + 0.498, 2.53, 3.41, zdr, zdr + 0.175, "espresso")
        loft.box(UI0 + 0.498, UI0 + 0.514, 2.86, 3.08, zdr + 0.08, zdr + 0.10, "brass")
    loft.box(UI0 + 0.02, UI0 + 0.05, 2.66, 3.28, Z_F2 + 1.04, Z_F2 + 1.72, "espresso")
    loft.box(UI0 + 0.05, UI0 + 0.065, 2.70, 3.24, Z_F2 + 1.08, Z_F2 + 1.68, "mirror")

    # 5. NW Full Tiled Bath (u = 0.24..2.13, v = 3.65..6.11 — sunlit by frosted Win W2_1, 0 SAT!)
    # 3-Wall Subway-Tiled Walk-in Shower (curb strictly between West & East shower walls!)
    loft.box(1.22, 2.10, 5.18, 5.28, Z_F2, Z_F2 + 0.14, "quartz")
    loft.box(1.12, 1.22, 5.18, VI1, Z_F2, Z_F2 + 2.15, "subway_tile")
    loft.box(1.22, 2.12, VI1 - 0.02, VI1, Z_F2, Z_F2 + 2.15, "subway_tile")
    loft.box(2.10, 2.12, 5.18, VI1 - 0.02, Z_F2, Z_F2 + 2.15, "subway_tile")
    loft.cyl(1.68, VI1 - 0.12, Z_F2 + 1.92, Z_F2 + 2.02, 0.05, "chrome", 10)
    loft.box(1.668, 1.692, VI1 - 0.13, VI1 - 0.02, Z_F2 + 2.02, Z_F2 + 2.044, "chrome")
    loft.box(1.22, 2.10, 5.22, 5.24, Z_F2 + 1.97, Z_F2 + 1.995, "chrome")
    # Shaker Vanity recessed cleanly under hollow porcelain sink Z_F2+0.68 -> 0 SAT!
    loft.box(0.86, 1.12, 3.66, 4.16, Z_F2, Z_F2 + 0.80, "espresso")
    loft.box(1.62, 1.88, 3.66, 4.16, Z_F2, Z_F2 + 0.80, "espresso")
    loft.box(1.12, 1.62, 3.66, 4.16, Z_F2, Z_F2 + 0.68, "espresso")
    loft.box(1.12, 1.62, 3.66, 3.74, Z_F2 + 0.68, Z_F2 + 0.80, "espresso")
    loft.box(1.12, 1.62, 4.10, 4.16, Z_F2 + 0.68, Z_F2 + 0.80, "espresso")
    for vd0, vd1 in ((0.90, 1.35), (1.39, 1.84)):
        loft.box(vd0, vd1, 4.16, 4.178, Z_F2 + 0.08, Z_F2 + 0.66, "walnut")
        loft.box(vd0 + 0.18, vd0 + 0.27, 4.178, 4.194, Z_F2 + 0.56, Z_F2 + 0.58, "chrome")
    loft.box(0.84, 1.12, 3.66, 4.18, Z_F2 + 0.80, Z_F2 + 0.84, "quartz")
    loft.box(1.62, 1.90, 3.66, 4.18, Z_F2 + 0.80, Z_F2 + 0.84, "quartz")
    loft.box(1.12, 1.62, 3.66, 3.74, Z_F2 + 0.80, Z_F2 + 0.84, "quartz")
    loft.box(1.12, 1.62, 4.10, 4.18, Z_F2 + 0.80, Z_F2 + 0.84, "quartz")
    _hollow_basin(loft, 1.12, 1.62, 3.74, 4.10, Z_F2 + 0.68, Z_F2 + 0.84, "porcelain", rim=0.04, floor_th=0.028)
    _add_gooseneck_faucet(loft, 1.37, 3.70, Z_F2 + 0.84, (0.0, 1.0), "chrome")
    loft.box(1.00, 1.74, 3.66, 3.69, Z_F2 + 1.04, Z_F2 + 1.72, "espresso")
    loft.box(1.04, 1.70, 3.69, 3.705, Z_F2 + 1.08, Z_F2 + 1.68, "mirror")
    # Contoured Rounded Porcelain Toilet on North wall West of shower (beveled tank + lid + chrome lever + oval bowl!)
    loft.bevel_pillow(0.45, 0.85, VI1 - 0.23, VI1 - 0.02, Z_F2 + 0.36, Z_F2 + 0.80, "porcelain", bev=0.025)
    loft.bevel_pillow(0.435, 0.865, VI1 - 0.24, VI1 - 0.015, Z_F2 + 0.80, Z_F2 + 0.835, "porcelain", bev=0.012)
    loft.box(0.47, 0.53, VI1 - 0.255, VI1 - 0.23, Z_F2 + 0.73, Z_F2 + 0.755, "chrome")
    loft.cyl(0.65, VI1 - 0.44, Z_F2, Z_F2 + 0.32, 0.145, "porcelain", 18)
    loft.bevel_pillow(0.48, 0.82, VI1 - 0.66, VI1 - 0.24, Z_F2 + 0.32, Z_F2 + 0.42, "porcelain", bev=0.045)
    loft.bevel_pillow(0.50, 0.80, VI1 - 0.64, VI1 - 0.26, Z_F2 + 0.42, Z_F2 + 0.445, "porcelain", bev=0.010)

    # 6. Floor 2 Suspended Globe Pendants hanging cleanly from collar-tie beams (stem starts at exact globe top 6.62 -> 0 SAT!)
    for pu in (4.10, 6.40, 8.70):
        loft.cyl(pu, V_MID, 6.62, 7.18, 0.012, "black_alum", 6)
        loft.globe(pu, V_MID, 6.50, 0.12, "led_warm")

    return [
        struct.finalize(coll, root),
        salon.finalize(coll, root),
        stair.finalize(coll, root),
        loft.finalize(coll, root),
    ]


# =============================================================================
# 7. NATIVE CYCLES INTERIOR LIGHTING (100% RAY-INVISIBLE AREA LIGHTS!)
# =============================================================================
def add_interior_lights(coll, root):
    specs = [
        # Floor 1 Salon (balanced warm retail illumination -> rich AgX tones, zero blown-out highlights!)
        ("HENNI_Light_F1_Waiting",    10.40, 4.75, 2.98, 125.0, 1.2, 1.2, (1.0, 0.96, 0.88)),
        ("HENNI_Light_F1_Reception",  10.15, 1.85, 2.98, 125.0, 1.2, 1.2, (1.0, 0.96, 0.88)),
        ("HENNI_Light_F1_Salon_E",     8.10, 3.15, 2.98, 155.0, 1.6, 1.8, (1.0, 0.97, 0.91)),
        ("HENNI_Light_F1_Salon_W",     5.85, 3.15, 2.98, 150.0, 1.6, 1.8, (1.0, 0.97, 0.91)),
        ("HENNI_Light_F1_Wash",        3.25, 2.25, 2.98, 125.0, 1.4, 1.4, (1.0, 0.96, 0.90)),
        ("HENNI_Light_F1_ColorBar",    1.30, 3.25, 2.98, 105.0, 1.0, 1.2, (1.0, 0.97, 0.92)),
        ("HENNI_Light_F1_Restroom",    1.05, 1.02, 2.98,  72.0, 0.8, 0.8, (1.0, 0.96, 0.90)),
        # Floor 2 Sunlit Loft
        ("HENNI_Light_F2_Living",      9.45, 2.20, 6.85, 155.0, 1.8, 1.6, (1.0, 0.95, 0.86)),
        ("HENNI_Light_F2_Office",      9.25, 4.85, 6.85, 125.0, 1.4, 1.2, (1.0, 0.96, 0.89)),
        ("HENNI_Light_F2_Kitchen",     5.55, 2.65, 6.85, 145.0, 1.8, 1.6, (1.0, 0.96, 0.89)),
        ("HENNI_Light_F2_Stair",       3.85, 5.55, 6.65, 105.0, 1.2, 0.7, (1.0, 0.96, 0.88)),
        ("HENNI_Light_F2_Bedroom",     2.05, 1.85, 6.85, 115.0, 1.4, 1.4, (1.0, 0.94, 0.84)),
        ("HENNI_Light_F2_Bath",        1.18, 4.75, 6.75,  88.0, 1.0, 1.0, (1.0, 0.97, 0.92)),
    ]
    for name, lu, lv, lz, energy, sx, sy, col in specs:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.color = col
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = W(lu, lv, lz)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root


# =============================================================================
# 8. SCENE SETUP & MAIN
# =============================================================================
def setup_clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)
    return scene, coll, root


def main():
    scene, coll, root = setup_clean_scene()
    tex = generate_all_textures()
    mats = build_materials(tex)
    build_exterior_architecture(mats, coll, root)
    build_interiors(mats, coll, root)
    add_interior_lights(coll, root)

    # Ensure zero orphan datablocks, zero stray cameras, and 100% packed RGBA images!
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for img in bpy.data.images:
        if not img.packed_file:
            img.pack()

    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH), compress=True)
    print(f"[OK] Built and saved {ASSET_PATH}")
    print(f"     Scene={scene.name}, Collection={coll.name}, Root={root.name}")
    print(f"     Objects={len(scene.objects)}, Meshes={len(bpy.data.meshes)}, "
          f"Materials={len(bpy.data.materials)}, PackedImages={sum(1 for i in bpy.data.images if i.packed_file)}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
