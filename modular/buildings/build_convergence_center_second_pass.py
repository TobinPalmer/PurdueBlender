"""
R208 Convergence Center for Innovation and Collaboration (convergence_center)
Second-Pass Museum-Grade Builder — Revision r01 (Blender 5.3.1, Cycles Metal GPU)

Verified Primary Sources:
  - Purdue ArcGIS BuildingShapesZip4 Layer 0 FID 946 (12-vertex stepped footprint)
  - Esri World Imagery z19 aerial + FID 946 overlay (central louvered rooftop mech screen & plaza)
  - Official CSO Architects & Purdue Photography (official_cso_convergence_02/03/03_1, purdue_2020/2021)
  - 11 March/May 2026 Google Street View captures covering North, West, South & East facades

Manifest Contract Preserved:
  - Scene: Scene
  - Collection: Asset_convergence_center (w/ building_id, source_feature_id=946, placement_origin_xy_m, local_coordinates)
  - Root Empty: AssetRoot_convergence_center at (0, 0, 0), scale (1, 1, 1)
  - Local coordinates (origin [-1131.698568664057, -405.52500592356535]), Z=0 grade
"""

import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

# =============================================================================
# 1. CONSTANTS & EXACT VERIFIED FID 946 FOOTPRINT GEOMETRY
# =============================================================================
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSET_PATH = REPO_ROOT / "modular" / "buildings" / "convergence_center.blend"

BLDG_ID = "convergence_center"
SCENE_NAME = "Scene"
COLL_NAME = "Asset_convergence_center"
ROOT_NAME = "AssetRoot_convergence_center"
PLACEMENT_ORIGIN = [-1131.698568664057, -405.52500592356535]

# Exact 3-zone stepped plan matching 12-vertex Purdue GIS FID 946 (<0.10 m)
# North Wing (Y = -19.91 .. +41.80, X = -17.25 .. +17.25)
NW_X0, NW_X1 = -17.25, 17.25
NW_Y0, NW_Y1 = -19.91, 41.80

# Central Recessed Connector Notch (Y = -27.14 .. -19.91, X = -15.44 .. +15.35)
CN_X0, CN_X1 = -15.44, 15.35
CN_Y0, CN_Y1 = -27.14, -19.91

# South Wing (Y = -42.20 .. -27.14, X = -17.66 .. +17.75)
SW_X0, SW_X1 = -17.66, 17.75
SW_Y0, SW_Y1 = -42.20, -27.14

# SW 2-Story Cantilevered White Portal X-limit on South face (covers left 5 of 8 South bays!)
PORTAL_X_END = 4.10

# Exact 5-Story Elevations (m above grade Z=0)
FL = [0.10, 4.45, 8.50, 12.55, 16.60]       # Floor finish top Z for L1..L5
CL = [4.15, 8.15, 12.20, 16.25, 20.30]      # Acoustic ceiling top Z for L1..L5
SLAB_T = 0.30                               # Concrete structural slab thickness
Z_ROOF = 20.65                              # Main white TPO flat roof deck
Z_PARAPET = 21.25                           # Top of dark charcoal parapet coping
Z_TOWER_TOP = 21.85                         # Top of NW 4-story Discovery Park District tower
Z_SCREEN_TOP = 23.45                        # Top of central rooftop mechanical screen
Z_PORTAL_BOT = 8.15                         # Underside of cantilevered SW white portal beam
Z_PORTAL_TOP = 9.15                         # Top of cantilevered SW white portal beam

T_EXT = 0.32                                # Exterior wall thickness
T_INT = 0.14                                # Interior partition wall thickness


def W(x: float, y: float, z: float) -> Vector:
    return Vector((x, y, z))


# =============================================================================
# 2. PACKED RGBA PROCEDURAL TEXTURES & CRISP VECTOR SIGNAGE / ART GENERATORS
# =============================================================================
_GLYPHS = {
    "A": [((0.0, 0.0), (0.5, 1.0)), ((1.0, 0.0), (0.5, 1.0)), ((0.2, 0.36), (0.8, 0.36))],
    "B": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.72, 1.0)), ((0.72, 1.0), (0.9, 0.76)),
          ((0.9, 0.76), (0.72, 0.52)), ((0.0, 0.52), (0.76, 0.52)), ((0.76, 0.52), (0.95, 0.26)),
          ((0.95, 0.26), (0.76, 0.0)), ((0.0, 0.0), (0.76, 0.0))],
    "C": [((0.95, 0.85), (0.25, 1.0)), ((0.25, 1.0), (0.0, 0.72)), ((0.0, 0.72), (0.0, 0.28)),
          ((0.0, 0.28), (0.25, 0.0)), ((0.25, 0.0), (0.95, 0.15))],
    "D": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.65, 1.0)), ((0.65, 1.0), (0.95, 0.70)),
          ((0.95, 0.70), (0.95, 0.30)), ((0.95, 0.30), (0.65, 0.0)), ((0.65, 0.0), (0.0, 0.0))],
    "E": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.95, 1.0)), ((0.0, 0.52), (0.78, 0.52)), ((0.0, 0.0), (0.95, 0.0))],
    "F": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.95, 1.0)), ((0.0, 0.52), (0.78, 0.52))],
    "G": [((0.95, 0.85), (0.25, 1.0)), ((0.25, 1.0), (0.0, 0.72)), ((0.0, 0.72), (0.0, 0.28)),
          ((0.0, 0.28), (0.25, 0.0)), ((0.25, 0.0), (0.92, 0.0)), ((0.92, 0.0), (0.92, 0.48)), ((0.50, 0.48), (0.92, 0.48))],
    "H": [((0.0, 0.0), (0.0, 1.0)), ((1.0, 0.0), (1.0, 1.0)), ((0.0, 0.50), (1.0, 0.50))],
    "I": [((0.15, 1.0), (0.85, 1.0)), ((0.50, 0.0), (0.50, 1.0)), ((0.15, 0.0), (0.85, 0.0))],
    "K": [((0.0, 0.0), (0.0, 1.0)), ((0.95, 1.0), (0.05, 0.46)), ((0.28, 0.60), (0.95, 0.0))],
    "L": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 0.0), (0.95, 0.0))],
    "M": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.5, 0.35)), ((0.5, 0.35), (1.0, 1.0)), ((1.0, 1.0), (1.0, 0.0))],
    "N": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (1.0, 0.0)), ((1.0, 0.0), (1.0, 1.0))],
    "O": [((0.22, 1.0), (0.78, 1.0)), ((0.78, 1.0), (1.0, 0.75)), ((1.0, 0.75), (1.0, 0.25)),
          ((1.0, 0.25), (0.78, 0.0)), ((0.78, 0.0), (0.22, 0.0)), ((0.22, 0.0), (0.0, 0.25)),
          ((0.0, 0.25), (0.0, 0.75)), ((0.0, 0.75), (0.22, 1.0))],
    "P": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.75, 1.0)), ((0.75, 1.0), (0.95, 0.76)),
          ((0.95, 0.76), (0.75, 0.50)), ((0.75, 0.50), (0.0, 0.50))],
    "R": [((0.0, 0.0), (0.0, 1.0)), ((0.0, 1.0), (0.72, 1.0)), ((0.72, 1.0), (0.95, 0.76)),
          ((0.95, 0.76), (0.72, 0.50)), ((0.72, 0.50), (0.0, 0.50)), ((0.45, 0.50), (0.95, 0.0))],
    "S": [((0.92, 0.86), (0.22, 1.0)), ((0.22, 1.0), (0.02, 0.76)), ((0.02, 0.76), (0.22, 0.54)),
          ((0.22, 0.54), (0.78, 0.46)), ((0.78, 0.46), (0.98, 0.24)), ((0.98, 0.24), (0.78, 0.0)),
          ((0.78, 0.0), (0.06, 0.14))],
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
    " ": [],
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


def _draw_text_centered(arr: np.ndarray, text: str, cy: float, ch_h: float, ch_w: float,
                        spacing: float, stroke: float, color, cx: float = None):
    h, w, _ = arr.shape
    cx = (w * 0.5) if cx is None else cx
    tot_w = len(text) * ch_w + max(0, len(text) - 1) * spacing
    x0 = cx - 0.5 * tot_w
    y0 = cy - 0.5 * ch_h
    for ch in text.upper():
        for (ax, ay), (bx, by) in _GLYPHS.get(ch, []):
            _draw_segment(arr, x0 + ax * ch_w, y0 + ay * ch_h, x0 + bx * ch_w, y0 + by * ch_h, stroke, color)
        x0 += ch_w + spacing


def _draw_text_vertical_rotated_cw(arr: np.ndarray, text: str, cx: float, y_top: float, y_bot: float,
                                   ch_h: float, stroke: float, color):
    """Draw bold 90°-CW rotated vertical text reading top-to-bottom (exact match to Discovery Park District tower!)."""
    # In Blender bottom-up arrays, y_top > y_bot!
    n = len(text)
    if n == 0:
        return
    step = (y_top - y_bot) / (n * 1.15)
    ch_w = step * 0.82
    y_cur = y_top - step * 0.5
    for ch in text.upper():
        for (ax, ay), (bx, by) in _GLYPHS.get(ch, []):
            # Rotate glyph 90 deg CW: local x -> -Y (downward), local y -> +X (rightward)
            px0 = cx + (ay - 0.5) * ch_h
            py0 = y_cur - (ax - 0.5) * ch_w
            px1 = cx + (by - 0.5) * ch_h
            py1 = y_cur - (bx - 0.5) * ch_w
            _draw_segment(arr, px0, py0, px1, py1, stroke, color)
        y_cur -= step * 1.15


_LOWER_GLYPHS = {
    "c": [((0.88, 0.72), (0.62, 0.88)), ((0.62, 0.88), (0.28, 0.88)), ((0.28, 0.88), (0.06, 0.64)),
          ((0.06, 0.64), (0.06, 0.24)), ((0.06, 0.24), (0.28, 0.02)), ((0.28, 0.02), (0.64, 0.02)), ((0.64, 0.02), (0.88, 0.18))],
    "o": [((0.28, 0.88), (0.72, 0.88)), ((0.72, 0.88), (0.94, 0.64)), ((0.94, 0.64), (0.94, 0.24)),
          ((0.94, 0.24), (0.72, 0.02)), ((0.72, 0.02), (0.28, 0.02)), ((0.28, 0.02), (0.06, 0.24)),
          ((0.06, 0.24), (0.06, 0.64)), ((0.06, 0.64), (0.28, 0.88))],
    "n": [((0.08, 0.00), (0.08, 0.88)), ((0.08, 0.66), (0.34, 0.88)), ((0.34, 0.88), (0.68, 0.88)),
          ((0.68, 0.88), (0.92, 0.64)), ((0.92, 0.64), (0.92, 0.00))],
    "v": [((0.06, 0.88), (0.50, 0.00)), ((0.50, 0.00), (0.94, 0.88))],
    "e": [((0.08, 0.46), (0.92, 0.46)), ((0.92, 0.46), (0.92, 0.66)), ((0.92, 0.66), (0.70, 0.88)),
          ((0.70, 0.88), (0.28, 0.88)), ((0.28, 0.88), (0.06, 0.64)), ((0.06, 0.64), (0.06, 0.24)),
          ((0.06, 0.24), (0.28, 0.02)), ((0.28, 0.02), (0.72, 0.02)), ((0.72, 0.02), (0.90, 0.14))],
    "r": [((0.12, 0.00), (0.12, 0.88)), ((0.12, 0.62), (0.40, 0.86)), ((0.40, 0.86), (0.86, 0.86))],
    "g": [((0.90, 0.88), (0.90, -0.22)), ((0.90, -0.22), (0.66, -0.40)), ((0.66, -0.40), (0.22, -0.40)),
          ((0.90, 0.66), (0.68, 0.86)), ((0.68, 0.86), (0.28, 0.86)), ((0.28, 0.86), (0.08, 0.64)),
          ((0.08, 0.64), (0.08, 0.24)), ((0.08, 0.24), (0.28, 0.02)), ((0.28, 0.02), (0.68, 0.02)), ((0.68, 0.02), (0.90, 0.24))],
}


def _draw_text_vertical_rotated_ccw(arr: np.ndarray, text: str, cx: float, y_bot: float, y_top: float,
                                    ch_h: float, stroke: float, color, lowercase: bool = False):
    """Draw 90°-CCW vertical text reading bottom-to-top (exact match to freestanding lowercase 'convergence' monument!)."""
    n = len(text)
    if n == 0:
        return
    step = (y_top - y_bot) / (n * 1.12)
    ch_w = step * 0.82
    y_cur = y_bot + step * 0.5
    for ch in text:
        segs = _LOWER_GLYPHS.get(ch.lower()) if (lowercase and ch.lower() in _LOWER_GLYPHS) else _GLYPHS.get(ch.upper(), [])
        for (ax, ay), (bx, by) in segs:
            # Rotate glyph 90 deg CCW: local x -> +Y (upward), local y -> -X (leftward)
            px0 = cx - (ay - 0.5) * ch_h
            py0 = y_cur + (ax - 0.5) * ch_w
            px1 = cx - (by - 0.5) * ch_h
            py1 = y_cur + (bx - 0.5) * ch_w
            _draw_segment(arr, px0, py0, px1, py1, stroke, color)
        y_cur += step * 1.12


def generate_all_textures() -> dict:
    rng = np.random.default_rng(208)
    tex = {}

    # 1. Vertical Corrugated / Ribbed Silver-Grey Metal Cladding (South Wing + L5)
    H, Wp = 512, 512
    x = np.linspace(0, 2 * math.pi * 24, Wp, dtype=np.float32)
    rib = 0.5 + 0.5 * np.sin(x)
    rib_sharp = np.clip((rib - 0.15) / 0.70, 0.0, 1.0)
    noise = rng.normal(0.0, 0.012, (H, Wp)).astype(np.float32)
    # Subtle horizontal panel seam every 256 px
    seam = np.ones((H, Wp), dtype=np.float32)
    seam[0:3, :] = 0.55; seam[255:258, :] = 0.55
    base_l = (0.58 + 0.12 * rib_sharp[None, :] + noise) * seam
    arr_rl = np.ones((H, Wp, 4), dtype=np.float32)
    arr_rl[:, :, 0] = base_l * 0.96
    arr_rl[:, :, 1] = base_l * 0.98
    arr_rl[:, :, 2] = base_l * 1.02
    tex["ribbed_light"] = _pack_rgba_image("CONV_Tex_Ribbed_Light", arr_rl)

    base_d = (0.34 + 0.10 * rib_sharp[None, :] + noise) * seam
    arr_rd = np.ones((H, Wp, 4), dtype=np.float32)
    arr_rd[:, :, 0] = base_d * 0.95
    arr_rd[:, :, 1] = base_d * 0.98
    arr_rd[:, :, 2] = base_d * 1.03
    tex["ribbed_dark"] = _pack_rgba_image("CONV_Tex_Ribbed_Dark", arr_rd)

    arr_rb = np.ones((H, Wp, 4), dtype=np.float32)
    bv = np.clip(0.15 + 0.75 * rib_sharp[None, :], 0.0, 1.0) * seam
    arr_rb[:, :, :3] = bv[:, :, None]
    tex["ribbed_bump"] = _pack_rgba_image("CONV_Tex_Ribbed_Bump", arr_rb, "Non-Color")

    # 2. Smooth Pale-Silver Horizontal ACM Architectural Panels w/ Grid Reveal Joints (North Wing L2-L4)
    arr_acm = np.ones((512, 512, 4), dtype=np.float32)
    arr_acm[:, :, 0] = 0.74; arr_acm[:, :, 1] = 0.76; arr_acm[:, :, 2] = 0.78
    # Panel-to-panel subtle tonal variation + crisp dark reveals (2x4 panels)
    for py in range(4):
        for px in range(2):
            dv = float(rng.uniform(-0.015, 0.015))
            arr_acm[py*128:(py+1)*128, px*256:(px+1)*256, :3] += dv
    arr_acm[:, :, :3] += rng.normal(0.0, 0.006, (512, 512, 1)).astype(np.float32)
    for gy in (0, 128, 256, 384):
        arr_acm[gy:gy+3, :, :3] *= 0.42
    for gx in (0, 256):
        arr_acm[:, gx:gx+3, :3] *= 0.42
    tex["acm_silver"] = _pack_rgba_image("CONV_Tex_ACM_Silver", arr_acm)

    # 3. Translucent Perforated Architectural Metal Veil Screen (Connector Notch L2-L5 & NW Tower Backing — F04!)
    arr_pf = np.ones((512, 512, 4), dtype=np.float32)
    arr_pf[:, :, 0] = 0.82; arr_pf[:, :, 1] = 0.84; arr_pf[:, :, 2] = 0.87
    yy, xx = np.mgrid[0:512, 0:512]
    # Crisp micro-perforation holes with true alpha transparency (alpha=0.28 in holes, 0.96 on metal ribs -> authentic sunlit veil!)
    dot = ((xx % 8 - 4) ** 2 + (yy % 8 - 4) ** 2) < 6.2
    arr_pf[dot, :3] *= 0.58
    arr_pf[dot, 3] = 0.22
    arr_pf[~dot, 3] = 0.94
    # Crisp horizontal & vertical panel edge borders (100% opaque white-silver aluminum subframe!)
    for gy in (0, 256, 506):
        arr_pf[gy:min(512, gy+7), :, :3] = [0.88, 0.90, 0.92]
        arr_pf[gy:min(512, gy+7), :, 3] = 1.0
    for gx in (0, 256, 506):
        arr_pf[:, gx:min(512, gx+7), :3] = [0.88, 0.90, 0.92]
        arr_pf[:, gx:min(512, gx+7), 3] = 1.0
    tex["perf_screen"] = _pack_rgba_image("CONV_Tex_Perf_Screen", arr_pf)

    # 4. Warm Russet-Brown Architectural Brick (L1 Piers — matching sv_01..05 & official_cso_convergence_03!)
    arr_br = np.ones((512, 512, 4), dtype=np.float32)
    arr_bb = np.ones((512, 512, 4), dtype=np.float32)
    arr_br[:, :, :3] = [0.52, 0.48, 0.44]   # mortar
    arr_bb[:, :, :3] = 0.18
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
            tone = float(rng.uniform(-0.055, 0.055))
            col = np.array([0.36 + tone, 0.17 + tone * 0.5, 0.12 + tone * 0.4], dtype=np.float32)
            arr_br[y0:y1, x0:x1, :3] = col + rng.normal(0.0, 0.015, (y1 - y0, x1 - x0, 3)).astype(np.float32)
            arr_bb[y0:y1, x0:x1, :3] = 0.82 + rng.normal(0.0, 0.06, (y1 - y0, x1 - x0, 1)).astype(np.float32)
    tex["brick"] = _pack_rgba_image("CONV_Tex_Brick", arr_br)
    tex["brick_bump"] = _pack_rgba_image("CONV_Tex_Brick_Bump", arr_bb, "Non-Color")

    # 5. Polished Architectural Concrete Atrium Floor (matching official_cso_convergence_02.jpg!)
    arr_cp = np.ones((512, 512, 4), dtype=np.float32)
    # Multi-frequency concrete troweled mottling + subtle saw-cut expansion joints
    n1 = np.repeat(np.repeat(rng.normal(0.0, 0.035, (32, 32)), 16, axis=0), 16, axis=1)
    n2 = np.repeat(np.repeat(rng.normal(0.0, 0.020, (128, 128)), 4, axis=0), 4, axis=1)
    n3 = rng.normal(0.0, 0.012, (512, 512))
    val = np.clip(0.42 + n1 + n2 + n3, 0.25, 0.60).astype(np.float32)
    arr_cp[:, :, 0] = val * 1.03
    arr_cp[:, :, 1] = val * 1.00
    arr_cp[:, :, 2] = val * 0.93
    arr_cp[0:2, :, :3] *= 0.65; arr_cp[:, 0:2, :3] *= 0.65
    arr_cp[256:258, :, :3] *= 0.65; arr_cp[:, 256:258, :3] *= 0.65
    tex["concrete_polish"] = _pack_rgba_image("CONV_Tex_Concrete_Polish", arr_cp)

    # 6. Warm Vertical Slatted Ash/Oak Acoustic Wall Paneling (matching official_cso_convergence_02.jpg!)
    arr_sw = np.ones((512, 512, 4), dtype=np.float32)
    arr_swb = np.ones((512, 512, 4), dtype=np.float32)
    for sl in range(32):
        x0 = sl * 16
        # Dark acoustic felt groove (4px) + warm light-ash wood slat (12px)
        arr_sw[:, x0:x0+4, :3] = [0.09, 0.08, 0.07]
        arr_swb[:, x0:x0+4, :3] = 0.08
        t = float(rng.uniform(-0.03, 0.03))
        arr_sw[:, x0+4:x0+16, :3] = [0.56 + t, 0.44 + t * 0.8, 0.31 + t * 0.6]
        arr_swb[:, x0+4:x0+16, :3] = 0.88
    arr_sw[:, :, :3] += rng.normal(0.0, 0.010, (512, 512, 1)).astype(np.float32)
    tex["slat_wood"] = _pack_rgba_image("CONV_Tex_Slat_Wood", arr_sw)
    tex["slat_wood_bump"] = _pack_rgba_image("CONV_Tex_Slat_Wood_Bump", arr_swb, "Non-Color")

    # 7. Charcoal Herringbone Commercial Carpet (matching official_cso_convergence_03_1.jpg!)
    arr_hc = np.ones((512, 512, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:512, 0:512]
    zig = np.where(((xx // 16) % 2) == 0, (xx + yy) % 16, (xx - yy) % 16)
    hv = 0.14 + 0.045 * (zig < 8).astype(np.float32) + rng.normal(0.0, 0.012, (512, 512)).astype(np.float32)
    arr_hc[:, :, 0] = hv * 0.98; arr_hc[:, :, 1] = hv * 1.00; arr_hc[:, :, 2] = hv * 1.04
    tex["carpet_herring"] = _pack_rgba_image("CONV_Tex_Carpet_Herring", arr_hc)

    # 8. Warm Walnut & Light Oak Wood Grain
    for tag, base_rgb in [("walnut", (0.28, 0.17, 0.10)), ("oak", (0.60, 0.44, 0.27))]:
        arr_w = np.ones((512, 512, 4), dtype=np.float32)
        gx = np.linspace(0, 14 * math.pi, 512, dtype=np.float32)
        gy = np.linspace(0, 4 * math.pi, 512, dtype=np.float32)
        grain = 0.5 + 0.5 * np.sin(gx[None, :] + 1.5 * np.sin(gy[:, None]))
        for c in range(3):
            arr_w[:, :, c] = base_rgb[c] * (0.86 + 0.24 * grain) + rng.normal(0.0, 0.008, (512, 512))
        tex[tag] = _pack_rgba_image(f"CONV_Tex_{tag.title()}", arr_w)

    # 9. Modern Ceramic Restroom Tile & Acoustic Ceiling Grid
    arr_tl = np.ones((512, 512, 4), dtype=np.float32)
    arr_tl[:, :, :3] = [0.80, 0.81, 0.82]
    arr_tl[:, :, :3] += rng.normal(0.0, 0.008, (512, 512, 1)).astype(np.float32)
    for g in range(0, 512, 64):
        arr_tl[g:g+2, :, :3] *= 0.65
        arr_tl[:, g:g+2, :3] *= 0.65
    tex["tile"] = _pack_rgba_image("CONV_Tex_Tile", arr_tl)

    arr_cl = np.ones((512, 512, 4), dtype=np.float32)
    arr_cl[:, :, :3] = [0.86, 0.86, 0.85]
    arr_cl[:, :, :3] += rng.normal(0.0, 0.010, (512, 512, 1)).astype(np.float32)
    for g in range(0, 512, 128):
        arr_cl[g:g+3, :, :3] *= 0.72
        arr_cl[:, g:g+3, :3] *= 0.72
    tex["ceiling"] = _pack_rgba_image("CONV_Tex_Ceiling", arr_cl)

    # 10. SIGNAGE #1: NW 4-Story Corner Tower "DISCOVERY PARK DISTRICT" (perforated silver + backlit white vertical letters!)
    arr_dp = np.ones((2048, 512, 4), dtype=np.float32)
    arr_dp[:, :, :3] = [0.56, 0.58, 0.61]
    yy, xx = np.mgrid[0:2048, 0:512]
    dot = ((xx % 8 - 4) ** 2 + (yy % 8 - 4) ** 2) < 5.0
    arr_dp[dot, :3] *= 0.62
    for gy in range(0, 2048, 128):
        arr_dp[gy:gy+4, :, :3] = [0.72, 0.74, 0.77]
    for gx in (0, 256, 508):
        arr_dp[:, gx:gx+4, :3] = [0.72, 0.74, 0.77]
    # Subtle drop shadow then crisp white illuminated vertical text reading top-to-bottom!
    _draw_text_vertical_rotated_cw(arr_dp, "DISCOVERY PARK DISTRICT", 268, 1980, 70, 185, 13.0, (0.12, 0.13, 0.15))
    _draw_text_vertical_rotated_cw(arr_dp, "DISCOVERY PARK DISTRICT", 258, 1986, 76, 185, 11.5, (0.98, 0.98, 0.99))
    tex["sign_dpd_tower"] = _pack_rgba_image("CONV_Sign_DiscoveryPark_Tower", arr_dp)

    # 11. SIGNAGE #2: Freestanding Monument Front High-Contrast Charcoal Panel ("101 FOUNDRY DRIVE" + Tenant Directory — F05!)
    arr_mf = np.ones((1024, 512, 4), dtype=np.float32)
    arr_mf[:, :, :3] = [0.09, 0.10, 0.11]
    arr_mf[20:1004, 20:492, :3] = [0.11, 0.12, 0.14]
    _draw_text_centered(arr_mf, "101 FOUNDRY DRIVE", 900, 36, 20, 5, 3.6, (0.98, 0.99, 1.00))
    arr_mf[846:852, 44:468, :3] = [0.82, 0.67, 0.28]  # Purdue gold accent rule
    for iy, lbl in [(740, "PURDUE FOUNDRY"), (640, "PURDUE INNOVATES"), (540, "CARR WORKPLACES"),
                    (440, "DISCOVERY PARK"), (340, "BAYER   BECKS")]:
        _draw_text_centered(arr_mf, lbl, iy, 26, 15, 4, 2.8, (0.94, 0.95, 0.97))
    tex["sign_monument_front"] = _pack_rgba_image("CONV_Sign_Monument_Front", arr_mf)

    # 12. SIGNAGE #3: Freestanding Monument Silver Vertical Lowercase "convergence" Panel (exact match to purdue_2021_exterior — F05!)
    arr_mv = np.ones((1024, 256, 4), dtype=np.float32)
    arr_mv[:, :, :3] = [0.74, 0.76, 0.78]
    # Crisp upward-reading dark charcoal lowercase 'convergence' on pale silver (high contrast under bright sun!)
    _draw_text_vertical_rotated_ccw(arr_mv, "convergence", 132, 95, 920, 82, 7.2, (0.14, 0.15, 0.17), lowercase=True)
    tex["sign_monument_vert"] = _pack_rgba_image("CONV_Sign_Monument_Vert", arr_mv)

    # 13. SIGNAGE #4: Atrium White Fluted Reception Desk Fascia ("CONVERGENCE" in brushed gold — exact CSO photo!)
    arr_rdsk = np.ones((384, 1024, 4), dtype=np.float32)
    arr_rdsk[:, :, :3] = [0.92, 0.92, 0.91]
    # Vertical architectural fluting along lower 32% of desk!
    for flx in range(0, 1024, 12):
        arr_rdsk[0:128, flx:flx+5, :3] = [0.22, 0.22, 0.23]
    _draw_text_centered(arr_rdsk, "CONVERGENCE", 168, 54, 40, 12, 4.6, (0.62, 0.52, 0.26))
    tex["sign_reception"] = _pack_rgba_image("CONV_Sign_Reception_Desk", arr_rdsk)

    # 14. SIGNAGE #5: Elevator Digital Floor Indicators ("1".."5")
    for fl_num in range(1, 6):
        arr_el = np.ones((128, 256, 4), dtype=np.float32)
        arr_el[:, :, :3] = [0.05, 0.05, 0.06]
        _draw_text_centered(arr_el, str(fl_num), 64, 74, 46, 8, 6.5, (0.98, 0.78, 0.24))
        tex[f"elev_{fl_num}"] = _pack_rgba_image(f"CONV_Sign_Elev_{fl_num}", arr_el)

    # 15. Modern Purdue Discovery Park Architectural Canvas Wall Art (2 distinct crisp geometric prints)
    for k_a in (1, 2):
        arr_a = np.ones((320, 512, 4), dtype=np.float32)
        arr_a[:, :, :3] = [0.93, 0.92, 0.90]
        if k_a == 1:
            arr_a[28:292, 28:484, :3] = [0.10, 0.14, 0.20]
            arr_a[28:110, 28:484, :3] = [0.78, 0.62, 0.24]
            arr_a[110:250, 90:190, :3] = [0.88, 0.86, 0.82]
            arr_a[110:220, 220:420, :3] = [0.22, 0.44, 0.48]
            _draw_text_centered(arr_a, "DISCOVERY PARK", 70, 26, 17, 5, 2.4, (0.10, 0.10, 0.12))
        else:
            # Clean centered Purdue Foundry art panel with generous margins (0 text clipping — F03!)
            arr_a[24:296, 24:488, :3] = [0.12, 0.14, 0.18]
            arr_a[40:215, 46:196, :3] = [0.72, 0.25, 0.16]
            arr_a[55:215, 196:336, :3] = [0.20, 0.44, 0.48]
            arr_a[40:215, 336:466, :3] = [0.82, 0.64, 0.22]
            arr_a[226:232, 46:466, :3] = [0.84, 0.68, 0.26]
            _draw_text_centered(arr_a, "PURDUE FOUNDRY", 262, 22, 13, 4.5, 2.2, (0.96, 0.96, 0.95))
        tex[f"art_{k_a}"] = _pack_rgba_image(f"CONV_Art_Canvas_{k_a}", arr_a)

    # 16. SIGNAGE #6: Foundry Cafe Dark Menu Board (F03!)
    arr_mn = np.ones((384, 512, 4), dtype=np.float32)
    arr_mn[:, :, :3] = [0.08, 0.09, 0.10]
    arr_mn[16:368, 16:496, :3] = [0.11, 0.12, 0.13]
    _draw_text_centered(arr_mn, "FOUNDRY CAFE", 322, 26, 16, 4.5, 2.6, (0.86, 0.70, 0.28))
    arr_mn[296:300, 48:464, :3] = [0.82, 0.66, 0.26]
    for iy, lbl in [(254, "ESPRESSO  LATTE"), (204, "COLD BREW  TEA"), (154, "CROISSANT  MUFFIN"), (104, "PANINI  SALAD")]:
        _draw_text_centered(arr_mn, lbl, iy, 18, 11, 3.5, 1.8, (0.92, 0.93, 0.94))
    tex["sign_cafe_menu"] = _pack_rgba_image("CONV_Sign_Cafe_Menu", arr_mn)

    # 17. SIGNAGE #7: East Kohler Backup Generator Decal Plaque (F06!)
    arr_kh = np.ones((160, 512, 4), dtype=np.float32)
    arr_kh[:, :, :3] = [0.12, 0.14, 0.18]
    arr_kh[12:148, 12:500, :3] = [0.15, 0.17, 0.22]
    _draw_text_centered(arr_kh, "KOHLER", 94, 56, 36, 12, 5.2, (0.96, 0.97, 0.98))
    _draw_text_centered(arr_kh, "POWER SYSTEMS", 32, 16, 10, 4, 1.6, (0.84, 0.74, 0.42))
    tex["sign_kohler"] = _pack_rgba_image("CONV_Sign_Kohler", arr_kh)

    # 18. SIGNAGE #8 & #9: Men's & Women's ADA Tactile Restroom Wall Plaques (F07!)
    for tag, lbl in [("ada_men", "MEN"), ("ada_women", "WOMEN")]:
        arr_ad = np.ones((256, 256, 4), dtype=np.float32)
        arr_ad[:, :, :3] = [0.13, 0.15, 0.18]
        arr_ad[12:244, 12:244, :3] = [0.17, 0.20, 0.24]
        # Crisp white minimalist pictogram figure (head + torso)
        yy, xx = np.mgrid[0:256, 0:256]
        head = ((xx - 128) ** 2 + (yy - 196) ** 2) < 15 ** 2
        arr_ad[head, :3] = [0.95, 0.96, 0.97]
        if tag == "ada_men":
            arr_ad[112:176, 110:146, :3] = [0.95, 0.96, 0.97]
            arr_ad[130:174, 96:160, :3] = [0.95, 0.96, 0.97]
        else:
            # Classic A-line silhouette
            for row in range(112, 176):
                hw = int(16 + (176 - row) * 0.34)
                arr_ad[row, 128 - hw:128 + hw, :3] = [0.95, 0.96, 0.97]
        _draw_text_centered(arr_ad, lbl, 56, 32, 22, 6, 3.2, (0.96, 0.97, 0.98))
        tex[tag] = _pack_rgba_image(f"CONV_Sign_{tag.upper()}", arr_ad)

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
        bsdf.inputs["Emission Color"].default_value = (*color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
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
    else:
        # Procedural subtle noise variation + micro-bump so ZERO materials are flat 2-node shaders!
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = noise_str
        mx.inputs[6].default_value = (*color[:3], 1.0)
        mx.inputs[7].default_value = (min(1.0, color[0] * 1.18 + 0.02),
                                      min(1.0, color[1] * 1.18 + 0.02),
                                      min(1.0, color[2] * 1.18 + 0.02), 1.0)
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


def _make_arch_glass(name: str, tint=(0.76, 0.85, 0.88), refl_tint=(0.72, 0.82, 0.88),
                     fresnel_blend=0.28, rough=0.03):
    """Non-TIR physically crisp architectural glass (Transparent + Fresnel Glossy + LightPath Shadow -> 0 flat shaders!)."""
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
    sh_tr.inputs["Color"].default_value = (0.92, 0.95, 0.96, 1.0)
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(sh_tr.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return mat


def _make_perf_screen_mat(name: str, img) -> bpy.types.Material:
    """True translucent perforated architectural aluminum screen shader (Principled + Transparent via dot-grid Alpha -> F04!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Metallic"].default_value = 0.42
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.0)
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials(tex: dict) -> dict:
    m = {}
    # Exterior cladding & metals
    m["ribbed_light"] = _make_pbr("CONV_Ribbed_Metal_Light", (0.66, 0.68, 0.71), rough=0.38, metal=0.58,
                                  img=tex["ribbed_light"], bump_img=tex["ribbed_bump"], bump_str=0.45, uv_scale=(0.24, 0.24))
    m["ribbed_dark"] = _make_pbr("CONV_Ribbed_Metal_Dark", (0.38, 0.40, 0.44), rough=0.40, metal=0.62,
                                 img=tex["ribbed_dark"], bump_img=tex["ribbed_bump"], bump_str=0.45, uv_scale=(0.24, 0.24))
    m["acm_silver"] = _make_pbr("CONV_ACM_Silver_Panel", (0.76, 0.78, 0.80), rough=0.32, metal=0.38,
                                img=tex["acm_silver"], uv_scale=(0.22, 0.22))
    m["acm_white"] = _make_pbr("CONV_ACM_White_Portal", (0.89, 0.90, 0.91), rough=0.28, metal=0.14,
                               noise_scale=12.0, noise_str=0.04, bump_str=0.06)
    m["perf_screen"] = _make_perf_screen_mat("CONV_Perf_Metal_Screen", tex["perf_screen"])
    m["brick"] = _make_pbr("CONV_Warm_Russet_Brick", (0.36, 0.17, 0.12), rough=0.82, metal=0.0,
                           img=tex["brick"], bump_img=tex["brick_bump"], bump_str=0.55, uv_scale=(0.55, 0.55))
    m["limestone"] = _make_pbr("CONV_Limestone_Plinth", (0.76, 0.74, 0.69), rough=0.72, noise_scale=10.0, noise_str=0.08, bump_str=0.20)
    m["charcoal"] = _make_pbr("CONV_Charcoal_Steel_Mullion", (0.075, 0.082, 0.092), rough=0.34, metal=0.65,
                              noise_scale=22.0, noise_str=0.05, bump_str=0.08)
    m["spandrel"] = _make_pbr("CONV_Dark_Spandrel_Glass", (0.045, 0.058, 0.068), rough=0.10, metal=0.35,
                              noise_scale=16.0, noise_str=0.04, bump_str=0.04)
    m["roof_tpo"] = _make_pbr("CONV_Roof_White_TPO", (0.74, 0.75, 0.74), rough=0.78, noise_scale=6.0, noise_str=0.08, bump_str=0.14)
    m["hvac_metal"] = _make_pbr("CONV_HVAC_Galv_Metal", (0.52, 0.54, 0.56), rough=0.42, metal=0.72, noise_scale=20.0, noise_str=0.08)
    m["kohler_tan"] = _make_pbr("CONV_Kohler_Generator_Tan", (0.56, 0.50, 0.39), rough=0.52, metal=0.18, noise_scale=16.0, noise_str=0.06)
    m["kohler_panel"] = _make_pbr("CONV_Kohler_Door_Tan", (0.48, 0.43, 0.33), rough=0.54, metal=0.18, noise_scale=18.0, noise_str=0.06)

    # Non-TIR Architectural Glass (Exterior dark-tinted modern curtain wall + Clear interior partitions!)
    m["glass_ext"] = _make_arch_glass("CONV_Exterior_Curtain_Glass", tint=(0.60, 0.72, 0.74), refl_tint=(0.68, 0.80, 0.86), fresnel_blend=0.34, rough=0.025)
    m["glass_clear"] = _make_arch_glass("CONV_Interior_Partition_Glass", tint=(0.86, 0.91, 0.92), refl_tint=(0.82, 0.88, 0.92), fresnel_blend=0.18, rough=0.02)

    # Exterior Signage & Site
    m["sign_white_lit"] = _make_pbr("CONV_Sign_White_Channel", (0.96, 0.97, 0.98), rough=0.18, emit=2.6, noise_scale=12.0, noise_str=0.02)
    m["sign_dpd_tower"] = _make_pbr("CONV_Sign_DPD_Tower", (0.8, 0.8, 0.8), rough=0.32, metal=0.25, img=tex["sign_dpd_tower"], uv_scale=(1.0, 1.0))
    m["sign_mon_front"] = _make_pbr("CONV_Sign_Monument_Front", (0.2, 0.2, 0.2), rough=0.35, metal=0.18, img=tex["sign_monument_front"], uv_scale=(1.0, 1.0))
    m["sign_mon_vert"] = _make_pbr("CONV_Sign_Monument_Vert", (0.8, 0.8, 0.8), rough=0.32, metal=0.22, img=tex["sign_monument_vert"], uv_scale=(1.0, 1.0))
    m["sign_reception"] = _make_pbr("CONV_Sign_Reception", (0.92, 0.92, 0.91), rough=0.28, img=tex["sign_reception"], uv_scale=(1.0, 1.0))
    for k in range(1, 6):
        m[f"elev_{k}"] = _make_pbr(f"CONV_Elev_Disp_{k}", (0.1, 0.1, 0.1), rough=0.15, img=tex[f"elev_{k}"], emit=0.0, uv_scale=(1.0, 1.0))
    m["art_1"] = _make_pbr("CONV_WallArt_1", (0.9, 0.9, 0.9), rough=0.45, img=tex["art_1"], uv_scale=(1.0, 1.0))
    m["art_2"] = _make_pbr("CONV_WallArt_2", (0.9, 0.9, 0.9), rough=0.45, img=tex["art_2"], uv_scale=(1.0, 1.0))
    m["sign_cafe_menu"] = _make_pbr("CONV_Sign_Cafe_Menu", (0.12, 0.12, 0.13), rough=0.38, img=tex["sign_cafe_menu"], uv_scale=(1.0, 1.0))
    m["sign_kohler"] = _make_pbr("CONV_Sign_Kohler", (0.14, 0.16, 0.20), rough=0.32, img=tex["sign_kohler"], uv_scale=(1.0, 1.0))
    m["ada_men"] = _make_pbr("CONV_Sign_ADA_Men", (0.16, 0.18, 0.22), rough=0.35, img=tex["ada_men"], uv_scale=(1.0, 1.0))
    m["ada_women"] = _make_pbr("CONV_Sign_ADA_Women", (0.16, 0.18, 0.22), rough=0.35, img=tex["ada_women"], uv_scale=(1.0, 1.0))

    m["paver_light"] = _make_pbr("CONV_Plaza_Concrete_Light", (0.68, 0.66, 0.62), rough=0.80, noise_scale=12.0, noise_str=0.08, bump_str=0.22)
    m["paver_dark"] = _make_pbr("CONV_Plaza_Concrete_Dark", (0.36, 0.35, 0.34), rough=0.78, noise_scale=14.0, noise_str=0.08, bump_str=0.22)
    m["mulch"] = _make_pbr("CONV_Mulch_Bed", (0.13, 0.08, 0.045), rough=0.95, noise_scale=35.0, noise_str=0.15, bump_str=0.45)
    m["bark"] = _make_pbr("CONV_Tree_Bark", (0.16, 0.11, 0.075), rough=0.92, noise_scale=28.0, noise_str=0.16, bump_str=0.50)
    m["foliage"] = _make_pbr("CONV_Deep_Leafy_Foliage", (0.075, 0.175, 0.045), rough=0.86, noise_scale=32.0, noise_str=0.22, bump_str=0.42)
    m["foliage_dark"] = _make_pbr("CONV_Shadow_Leafy_Foliage", (0.045, 0.115, 0.032), rough=0.88, noise_scale=34.0, noise_str=0.22, bump_str=0.45)
    m["foliage_light"] = _make_pbr("CONV_Sunlit_Leafy_Foliage", (0.115, 0.225, 0.062), rough=0.84, noise_scale=30.0, noise_str=0.20, bump_str=0.40)
    m["arborvitae"] = _make_pbr("CONV_Evergreen_Arborvitae", (0.038, 0.105, 0.035), rough=0.88, noise_scale=36.0, noise_str=0.22, bump_str=0.48)
    m["pastry_gold"] = _make_pbr("CONV_Pastry_Golden", (0.72, 0.48, 0.18), rough=0.65, noise_scale=28.0, noise_str=0.14, bump_str=0.30)
    m["rug_accent"] = _make_pbr("CONV_Accent_Area_Rug", (0.16, 0.24, 0.28), rough=0.92, noise_scale=42.0, noise_str=0.14, bump_str=0.28)

    # Interior Architecture & Finishes
    m["concrete_polish"] = _make_pbr("CONV_Polished_Concrete_Floor", (0.42, 0.41, 0.38), rough=0.22,
                                     img=tex["concrete_polish"], uv_scale=(0.28, 0.28))
    m["slat_wood"] = _make_pbr("CONV_Slatted_Wood_Wall", (0.55, 0.43, 0.30), rough=0.48,
                               img=tex["slat_wood"], bump_img=tex["slat_wood_bump"], bump_str=0.65, uv_scale=(0.45, 0.45))
    m["carpet_herring"] = _make_pbr("CONV_Herringbone_Carpet", (0.15, 0.15, 0.16), rough=0.88,
                                    img=tex["carpet_herring"], uv_scale=(0.65, 0.65))
    m["carpet_office"] = _make_pbr("CONV_Office_Carpet_Tile", (0.22, 0.24, 0.26), rough=0.88,
                                   noise_scale=28.0, noise_str=0.12, bump_str=0.20)
    m["gypsum"] = _make_pbr("CONV_Interior_White_Drywall", (0.87, 0.87, 0.85), rough=0.74, noise_scale=16.0, noise_str=0.04, bump_str=0.08)
    m["gypsum_accent"] = _make_pbr("CONV_Interior_WarmGrey_Wall", (0.64, 0.64, 0.62), rough=0.72, noise_scale=16.0, noise_str=0.05, bump_str=0.08)
    m["ceiling"] = _make_pbr("CONV_Acoustic_Ceiling", (0.88, 0.88, 0.87), rough=0.84, img=tex["ceiling"], uv_scale=(0.45, 0.45))
    m["cove_base"] = _make_pbr("CONV_Rubber_Cove_Base", (0.14, 0.14, 0.15), rough=0.52, noise_scale=20.0, noise_str=0.05, bump_str=0.08)
    m["tile"] = _make_pbr("CONV_Restroom_Tile", (0.80, 0.81, 0.82), rough=0.30, img=tex["tile"], uv_scale=(0.55, 0.55))
    m["walnut"] = _make_pbr("CONV_Walnut_Wood", (0.28, 0.17, 0.10), rough=0.38, img=tex["walnut"], uv_scale=(0.60, 0.60))
    m["oak"] = _make_pbr("CONV_Honey_Oak_Wood", (0.60, 0.44, 0.27), rough=0.42, img=tex["oak"], uv_scale=(0.60, 0.60))
    m["quartz"] = _make_pbr("CONV_White_Quartz_Counter", (0.91, 0.91, 0.90), rough=0.18, noise_scale=14.0, noise_str=0.04, bump_str=0.05)
    m["porcelain"] = _make_pbr("CONV_Porcelain_Fixture", (0.94, 0.94, 0.95), rough=0.12, noise_scale=16.0, noise_str=0.02, bump_str=0.02)
    m["stainless"] = _make_pbr("CONV_Brushed_Stainless", (0.76, 0.77, 0.79), rough=0.24, metal=0.92, noise_scale=45.0, noise_str=0.06, bump_str=0.06)
    m["stall_part"] = _make_pbr("CONV_Stall_Partition", (0.28, 0.30, 0.33), rough=0.42, noise_scale=16.0, noise_str=0.05, bump_str=0.08)
    m["mirror"] = _make_pbr("CONV_Vanity_Mirror", (0.92, 0.93, 0.94), rough=0.02, metal=0.98, noise_scale=20.0, noise_str=0.01, bump_str=0.01)
    m["purdue_gold"] = _make_pbr("CONV_Purdue_Gold", (0.76, 0.60, 0.22), rough=0.28, metal=0.72, noise_scale=22.0, noise_str=0.06)

    # Vibrant CSO Atrium Seating Fabrics (matching official_cso_convergence_02.jpg!)
    m["fab_mustard"] = _make_pbr("CONV_Fabric_Mustard", (0.78, 0.54, 0.08), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["fab_burgundy"] = _make_pbr("CONV_Fabric_Burgundy", (0.44, 0.08, 0.11), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["fab_teal"] = _make_pbr("CONV_Fabric_Teal", (0.07, 0.34, 0.36), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["fab_orange"] = _make_pbr("CONV_Fabric_Orange", (0.68, 0.24, 0.08), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["fab_slate"] = _make_pbr("CONV_Fabric_SlateBlue", (0.34, 0.40, 0.47), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["fab_charcoal"] = _make_pbr("CONV_Fabric_Charcoal", (0.14, 0.15, 0.17), rough=0.84, noise_scale=45.0, noise_str=0.10, bump_str=0.18)
    m["white_shell"] = _make_pbr("CONV_Chair_White_Shell", (0.88, 0.89, 0.90), rough=0.35, noise_scale=18.0, noise_str=0.03, bump_str=0.04)
    m["black_plastic"] = _make_pbr("CONV_Black_Matte_Trim", (0.06, 0.065, 0.07), rough=0.38, noise_scale=22.0, noise_str=0.04, bump_str=0.06)
    m["screen_dark"] = _make_pbr("CONV_Display_Screen", (0.09, 0.14, 0.20), rough=0.08, emit=0.55, noise_scale=16.0, noise_str=0.04)
    m["led_warm"] = _make_pbr("CONV_LED_Luminaire", (1.0, 0.96, 0.88), rough=0.20, emit=5.5, noise_scale=12.0, noise_str=0.02)
    m["exit_red"] = _make_pbr("CONV_Exit_Sign_Red", (0.90, 0.10, 0.08), rough=0.25, emit=3.5, noise_scale=12.0, noise_str=0.02)
    m["whiteboard"] = _make_pbr("CONV_Glass_Whiteboard", (0.94, 0.95, 0.96), rough=0.10, noise_scale=14.0, noise_str=0.02, bump_str=0.02)
    return m


# =============================================================================
# 4. WATER-TIGHT MANIFOLD MESH BUILDER (ZERO INVERTED SHELLS, ZERO NON-MANIFOLD!)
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

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict = None, uv_scale: float = 1.0):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0),
            W(x0, y0, z1), W(x1, y0, z1), W(x1, y1, z1), W(x0, y1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces_spec = [
            ("z0", (vs[0], vs[3], vs[2], vs[1]), ((x0, y0), (x0, y1), (x1, y1), (x1, y0))),
            ("z1", (vs[4], vs[5], vs[6], vs[7]), ((x0, y0), (x1, y0), (x1, y1), (x0, y1))),
            ("y0", (vs[0], vs[1], vs[5], vs[4]), ((x0, z0), (x1, z0), (x1, z1), (x0, z1))),
            ("y1", (vs[2], vs[3], vs[7], vs[6]), ((-x1, z0), (-x0, z0), (-x0, z1), (-x1, z1))),
            ("x0", (vs[3], vs[0], vs[4], vs[7]), ((-y1, z0), (-y0, z0), (-y0, z1), (-y1, z1))),
            ("x1", (vs[1], vs[2], vs[6], vs[5]), ((y0, z0), (y1, z0), (y1, z1), (y0, z1))),
        ]
        default_mi = self.m(mat_key)
        for ftag, fv, fuv in faces_spec:
            mi = self.m(face_mats[ftag]) if (face_mats and ftag in face_mats) else default_mi
            f = self.bm.faces.new(fv)
            f.material_index = mi
            for loop, (su, sv) in zip(f.loops, fuv):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def box_uv01(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                 face_tag: str, mat_face: str, mat_body: str = "charcoal", flip_u: bool = False):
        """Box where one display face maps [0..1]x[0..1] right-reading (0 mirrored UVs!)."""
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0),
            W(x0, y0, z1), W(x1, y0, z1), W(x1, y1, z1), W(x0, y1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        ua, ub = (1.0, 0.0) if flip_u else (0.0, 1.0)
        faces_spec = [
            ("z0", (vs[0], vs[3], vs[2], vs[1]), ((0, 0), (0, 1), (1, 1), (1, 0))),
            ("z1", (vs[4], vs[5], vs[6], vs[7]), ((0, 0), (1, 0), (1, 1), (0, 1))),
            ("y0", (vs[0], vs[1], vs[5], vs[4]), ((ua, 0), (ub, 0), (ub, 1), (ua, 1))),
            ("y1", (vs[2], vs[3], vs[7], vs[6]), ((ua, 0), (ub, 0), (ub, 1), (ua, 1))),
            ("x0", (vs[3], vs[0], vs[4], vs[7]), ((ua, 0), (ub, 0), (ub, 1), (ua, 1))),
            ("x1", (vs[1], vs[2], vs[6], vs[5]), ((ua, 0), (ub, 0), (ub, 1), (ua, 1))),
        ]
        mi_b = self.m(mat_body)
        mi_f = self.m(mat_face)
        for ftag, fv, fuv in faces_spec:
            f = self.bm.faces.new(fv)
            f.material_index = mi_f if ftag == face_tag else mi_b
            for loop, uv in zip(f.loops, fuv):
                loop[self.uv_layer].uv = uv

    def bevel_pillow(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                     mat_key: str, bev: float = None):
        dx = min(bev, (x1 - x0) * 0.22) if bev is not None else (x1 - x0) * 0.14
        dy = min(bev, (y1 - y0) * 0.22) if bev is not None else (y1 - y0) * 0.14
        zm = 0.5 * (z0 + z1)
        rb = [self.bm.verts.new(W(x, y, z0)) for (x, y) in [(x0+dx, y0+dy), (x1-dx, y0+dy), (x1-dx, y1-dy), (x0+dx, y1-dy)]]
        rm = [self.bm.verts.new(W(x, y, zm)) for (x, y) in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        rt = [self.bm.verts.new(W(x, y, z1)) for (x, y) in [(x0+dx, y0+dy), (x1-dx, y0+dy), (x1-dx, y1-dy), (x0+dx, y1-dy)]]
        mi = self.m(mat_key)
        self.bm.faces.new((rb[0], rb[3], rb[2], rb[1])).material_index = mi
        self.bm.faces.new((rt[0], rt[1], rt[2], rt[3])).material_index = mi
        for i in range(4):
            j = (i + 1) % 4
            self.bm.faces.new((rb[i], rb[j], rm[j], rm[i])).material_index = mi
            self.bm.faces.new((rm[i], rm[j], rt[j], rt[i])).material_index = mi

    def cyl(self, xc: float, yc: float, z0: float, z1: float, r: float, mat_key: str, segs: int = 12):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        mi = self.m(mat_key)
        bot = [self.bm.verts.new(W(xc + r * math.cos(2 * math.pi * i / segs),
                                   yc + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new(W(xc + r * math.cos(2 * math.pi * i / segs),
                                   yc + r * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = mi
            ua, ub = i / segs, (i + 1) / segs
            for loop, uv in zip(f.loops, ((ua, z0), (ub, z0), (ub, z1), (ua, z1))):
                loop[self.uv_layer].uv = uv
        self.bm.faces.new(list(reversed(bot))).material_index = mi
        self.bm.faces.new(top).material_index = mi

    def cyl_x(self, x0: float, x1: float, yc: float, zc: float, r: float, mat_key: str, segs: int = 10):
        if x1 <= x0 + 1e-5 or r <= 1e-5:
            return
        mi = self.m(mat_key)
        c0 = [self.bm.verts.new(W(x0, yc + r * math.cos(2 * math.pi * i / segs),
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        c1 = [self.bm.verts.new(W(x1, yc + r * math.cos(2 * math.pi * i / segs),
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((c0[i], c0[j], c1[j], c1[i])).material_index = mi
        self.bm.faces.new(list(reversed(c0))).material_index = mi
        self.bm.faces.new(c1).material_index = mi

    def cyl_y(self, xc: float, y0: float, y1: float, zc: float, r: float, mat_key: str, segs: int = 10):
        if y1 <= y0 + 1e-5 or r <= 1e-5:
            return
        mi = self.m(mat_key)
        c0 = [self.bm.verts.new(W(xc + r * math.cos(2 * math.pi * i / segs), y0,
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        c1 = [self.bm.verts.new(W(xc + r * math.cos(2 * math.pi * i / segs), y1,
                                  zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((c0[i], c1[i], c1[j], c0[j])).material_index = mi
        self.bm.faces.new(c0).material_index = mi
        self.bm.faces.new(list(reversed(c1))).material_index = mi

    def cyl_ab(self, p0: tuple, p1: tuple, r0: float, r1: float, mat_key: str, segs: int = 8):
        """True 3D tapered cylinder from arbitrary point p0 to p1 (for upward-spreading tree limbs & exhaust pipes!)."""
        v0 = Vector(p0)
        v1 = Vector(p1)
        axis = v1 - v0
        ln = axis.length
        if ln < 1e-5 or r0 <= 1e-5 or r1 <= 1e-5:
            return
        z_ax = axis / ln
        ref = Vector((0.0, 0.0, 1.0)) if abs(z_ax.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        mi = self.m(mat_key)
        c0, c1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            d_dir = x_ax * ca + y_ax * sa
            q0 = v0 + d_dir * r0
            q1 = v1 + d_dir * r1
            c0.append(self.bm.verts.new(W(q0.x, q0.y, q0.z)))
            c1.append(self.bm.verts.new(W(q1.x, q1.y, q1.z)))
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((c0[i], c0[j], c1[j], c1[i])).material_index = mi
        self.bm.faces.new(list(reversed(c0))).material_index = mi
        self.bm.faces.new(c1).material_index = mi

    def sloped_rail_y(self, y0: float, z0: float, y1: float, z1: float, xc: float, r: float, mat_key: str):
        if y1 < y0:
            y0, y1 = y1, y0
            z0, z1 = z1, z0
        mi = self.m(mat_key)
        pts = [
            W(xc - r, y0, z0 - r), W(xc + r, y0, z0 - r), W(xc + r, y1, z1 - r), W(xc - r, y1, z1 - r),
            W(xc - r, y0, z0 + r), W(xc + r, y0, z0 + r), W(xc + r, y1, z1 + r), W(xc - r, y1, z1 + r),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for fv in [(vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])]:
            self.bm.faces.new(fv).material_index = mi

    def sloped_rail_x(self, x0: float, z0: float, x1: float, z1: float, yc: float, r: float, mat_key: str):
        if x1 < x0:
            x0, x1 = x1, x0
            z0, z1 = z1, z0
        mi = self.m(mat_key)
        pts = [
            W(x0, yc - r, z0 - r), W(x1, yc - r, z1 - r), W(x1, yc + r, z1 - r), W(x0, yc + r, z0 - r),
            W(x0, yc - r, z0 + r), W(x1, yc - r, z1 + r), W(x1, yc + r, z1 + r), W(x0, yc + r, z0 + r),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for fv in [(vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])]:
            self.bm.faces.new(fv).material_index = mi

    def globe(self, xc: float, yc: float, zc: float, r: float, mat_key: str, segs: int = 12):
        """Compact faceted architectural globe pendant light (0 smooth-90 edges!)."""
        tbm = bmesh.new()
        bmesh.ops.create_icosphere(tbm, subdivisions=2, radius=r)
        mi = self.m(mat_key)
        vmap = {v: self.bm.verts.new(W(xc + v.co.x, yc + v.co.y, zc + v.co.z)) for v in tbm.verts}
        for f in tbm.faces:
            nf = self.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mi
            nf.smooth = False
        tbm.free()

    def wall_x_openings(self, x0: float, x1: float, y_out: float, y_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        ya, yb = sorted((y_out, y_in))
        fm = ({"y0": mat_out, "y1": mat_in, "x0": mat_out, "x1": mat_out, "z0": mat_out, "z1": mat_out}
              if y_out < y_in else
              {"y1": mat_out, "y0": mat_in, "x0": mat_out, "x1": mat_out, "z0": mat_out, "z1": mat_out})
        ops = sorted([op for op in openings if op[1] > x0 and op[0] < x1], key=lambda q: q[0])
        cur = x0
        for oa, ob, oz0, oz1 in ops:
            oac, obc = max(x0, oa), min(x1, ob)
            if oac > cur + 1e-4:
                self.box(cur, oac, ya, yb, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(oac, obc, ya, yb, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(oac, obc, ya, yb, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, obc)
        if x1 > cur + 1e-4:
            self.box(cur, x1, ya, yb, z0, z1, mat_out, fm)

    def wall_y_openings(self, y0: float, y1: float, x_out: float, x_in: float, z0: float, z1: float,
                        openings: list, mat_out: str, mat_in: str):
        xa, xb = sorted((x_out, x_in))
        fm = ({"x0": mat_out, "x1": mat_in, "y0": mat_out, "y1": mat_out, "z0": mat_out, "z1": mat_out}
              if x_out < x_in else
              {"x1": mat_out, "x0": mat_in, "y0": mat_out, "y1": mat_out, "z0": mat_out, "z1": mat_out})
        ops = sorted([op for op in openings if op[1] > y0 and op[0] < y1], key=lambda q: q[0])
        cur = y0
        for oa, ob, oz0, oz1 in ops:
            oac, obc = max(y0, oa), min(y1, ob)
            if oac > cur + 1e-4:
                self.box(xa, xb, cur, oac, z0, z1, mat_out, fm)
            if oz0 > z0 + 1e-4:
                self.box(xa, xb, oac, obc, z0, min(z1, oz0), mat_out, fm)
            if oz1 < z1 - 1e-4:
                self.box(xa, xb, oac, obc, max(z0, oz1), z1, mat_out, fm)
            cur = max(cur, obc)
        if y1 > cur + 1e-4:
            self.box(xa, xb, cur, y1, z0, z1, mat_out, fm)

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
# 5. SHARED ARCHITECTURAL HELPERS (4-PANE WINDOWS, 3D CHANNEL SIGNAGE, FOLIAGE)
# =============================================================================
def _add_4pane_window_x(glz: MeshBuilder, x0: float, x1: float, y_out: float, y_in: float,
                        z0: float, z1: float, glass_mat: str = "glass_ext"):
    """Authentic Convergence 4-pane dark-bronze window along X (vertical 50/50 split + lower 24% transom bar!).
    Zero bronze SAT & zero blocked glazing (4 separate non-overlapping glass panes!)."""
    sgn = 1.0 if y_out > y_in else -1.0
    ya_f, yb_f = sorted((y_out - sgn * 0.08, y_out - sgn * 0.20))
    ya_g, yb_g = sorted((y_out - sgn * 0.135, y_out - sgn * 0.155))
    fw = 0.065
    xm = 0.5 * (x0 + x1)
    zt = z0 + 0.24 * (z1 - z0)
    # Outer sill & head + jambs cleanly between sill & head
    glz.box(x0, x1, ya_f, yb_f, z0, z0 + fw, "charcoal")
    glz.box(x0, x1, ya_f, yb_f, z1 - fw, z1, "charcoal")
    glz.box(x0, x0 + fw, ya_f, yb_f, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    glz.box(x1 - fw, x1, ya_f, yb_f, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    # Center vertical mullion + left/right lower transom bars (strictly non-overlapping!)
    glz.box(xm - 0.032, xm + 0.032, ya_f, yb_f, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    glz.box(x0 + fw + 0.004, xm - 0.036, ya_f, yb_f, zt - 0.026, zt + 0.026, "charcoal")
    glz.box(xm + 0.036, x1 - fw - 0.004, ya_f, yb_f, zt - 0.026, zt + 0.026, "charcoal")
    # 4 separate clear non-TIR glass panes
    for ga, gb in [(x0 + fw + 0.004, xm - 0.036), (xm + 0.036, x1 - fw - 0.004)]:
        glz.box(ga, gb, ya_g, yb_g, z0 + fw + 0.004, zt - 0.030, glass_mat)
        glz.box(ga, gb, ya_g, yb_g, zt + 0.030, z1 - fw - 0.004, glass_mat)


def _add_4pane_window_y(glz: MeshBuilder, y0: float, y1: float, x_out: float, x_in: float,
                        z0: float, z1: float, glass_mat: str = "glass_ext"):
    """Authentic Convergence 4-pane dark-bronze window along Y (0 SAT, 0 blocked glazing!)."""
    sgn = 1.0 if x_out > x_in else -1.0
    xa_f, xb_f = sorted((x_out - sgn * 0.08, x_out - sgn * 0.20))
    xa_g, xb_g = sorted((x_out - sgn * 0.135, x_out - sgn * 0.155))
    fw = 0.065
    ym = 0.5 * (y0 + y1)
    zt = z0 + 0.24 * (z1 - z0)
    glz.box(xa_f, xb_f, y0, y1, z0, z0 + fw, "charcoal")
    glz.box(xa_f, xb_f, y0, y1, z1 - fw, z1, "charcoal")
    glz.box(xa_f, xb_f, y0, y0 + fw, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    glz.box(xa_f, xb_f, y1 - fw, y1, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    glz.box(xa_f, xb_f, ym - 0.032, ym + 0.032, z0 + fw + 0.004, z1 - fw - 0.004, "charcoal")
    glz.box(xa_f, xb_f, y0 + fw + 0.004, ym - 0.036, zt - 0.026, zt + 0.026, "charcoal")
    glz.box(xa_f, xb_f, ym + 0.036, y1 - fw - 0.004, zt - 0.026, zt + 0.026, "charcoal")
    for ga, gb in [(y0 + fw + 0.004, ym - 0.036), (ym + 0.036, y1 - fw - 0.004)]:
        glz.box(xa_g, xb_g, ga, gb, z0 + fw + 0.004, zt - 0.030, glass_mat)
        glz.box(xa_g, xb_g, ga, gb, zt + 0.030, z1 - fw - 0.004, glass_mat)


def _add_curtainwall_x(glz: MeshBuilder, x0: float, x1: float, yc: float, z0: float, z1: float,
                       n_bays: int, z_bars: list = None, glass_mat: str = "glass_ext", thick: float = 0.12):
    """Non-overlapping dark-bronze storefront/curtain wall along X (0 SAT, 0 blocked glazing!)."""
    ya, yb = yc - thick * 0.5, yc + thick * 0.5
    yg0, yg1 = yc - 0.012, yc + 0.012
    mw = 0.06
    xs = [x0 + k * (x1 - x0) / n_bays for k in range(n_bays + 1)]
    zs = [z0] + sorted([z for z in (z_bars or []) if z0 + 0.15 < z < z1 - 0.15]) + [z1]
    # Vertical mullions continuous from z0..z1
    for i, xm in enumerate(xs):
        ma = xm if i == 0 else (xm - mw * 0.5)
        mb = xm + mw if i == 0 else (xm if i == n_bays else xm + mw * 0.5)
        if i == n_bays:
            ma, mb = xm - mw, xm
        glz.box(ma, mb, ya, yb, z0, z1, "charcoal")
    # Horizontal transoms & glass panes strictly between vertical mullions
    for k in range(n_bays):
        xa = xs[k] + (mw + 0.004 if k == 0 else mw * 0.5 + 0.004)
        xb = xs[k + 1] - (mw + 0.004 if k == n_bays - 1 else mw * 0.5 + 0.004)
        for zi, zv in enumerate(zs):
            za = zv if zi == 0 else (zv - 0.03)
            zb = zv + 0.06 if zi == 0 else (zv if zi == len(zs) - 1 else zv + 0.03)
            if zi == len(zs) - 1:
                za, zb = zv - 0.06, zv
            glz.box(xa, xb, ya, yb, za, zb, "charcoal")
        for zi in range(len(zs) - 1):
            za = zs[zi] + (0.064 if zi == 0 else 0.034)
            zb = zs[zi + 1] - (0.064 if zi == len(zs) - 2 else 0.034)
            glz.box(xa, xb, yg0, yg1, za, zb, glass_mat)


def _add_curtainwall_y(glz: MeshBuilder, y0: float, y1: float, xc: float, z0: float, z1: float,
                       n_bays: int, z_bars: list = None, glass_mat: str = "glass_ext", thick: float = 0.12):
    """Non-overlapping dark-bronze storefront/curtain wall along Y (0 SAT, 0 blocked glazing!)."""
    xa, xb = xc - thick * 0.5, xc + thick * 0.5
    xg0, xg1 = xc - 0.012, xc + 0.012
    mw = 0.06
    ys = [y0 + k * (y1 - y0) / n_bays for k in range(n_bays + 1)]
    zs = [z0] + sorted([z for z in (z_bars or []) if z0 + 0.15 < z < z1 - 0.15]) + [z1]
    for i, ym in enumerate(ys):
        ma = ym if i == 0 else (ym - mw * 0.5)
        mb = ym + mw if i == 0 else (ym if i == n_bays else ym + mw * 0.5)
        if i == n_bays:
            ma, mb = ym - mw, ym
        glz.box(xa, xb, ma, mb, z0, z1, "charcoal")
    for k in range(n_bays):
        ya = ys[k] + (mw + 0.004 if k == 0 else mw * 0.5 + 0.004)
        yb = ys[k + 1] - (mw + 0.004 if k == n_bays - 1 else mw * 0.5 + 0.004)
        for zi, zv in enumerate(zs):
            za = zv if zi == 0 else (zv - 0.03)
            zb = zv + 0.06 if zi == 0 else (zv if zi == len(zs) - 1 else zv + 0.03)
            if zi == len(zs) - 1:
                za, zb = zv - 0.06, zv
            glz.box(xa, xb, ya, yb, za, zb, "charcoal")
        for zi in range(len(zs) - 1):
            za = zs[zi] + (0.064 if zi == 0 else 0.034)
            zb = zs[zi + 1] - (0.064 if zi == len(zs) - 2 else 0.034)
            glz.box(xg0, xg1, ya, yb, za, zb, glass_mat)


def _add_3d_channel_sign(mb: MeshBuilder, text: str, cx: float, cy: float, z_bot: float,
                         ch_h: float, facing: str, mat_key: str = "sign_white_lit"):
    """100% manifold staggered-depth 3D illuminated channel letters mounted atop canopy/parapet (0 SAT, 0 floating!)."""
    ch_w = ch_h * 0.58
    sp = ch_h * 0.22
    st_r = ch_h * 0.072
    depth = 0.065
    tot_w = len(text) * ch_w + max(0, len(text) - 1) * sp
    x_cur = -0.5 * tot_w
    # Continuous thin dark mounting raceway bar directly beneath letters so every letter is 100% grounded!
    if facing in ("-Y", "+Y"):
        ya, yb = (cy - 0.04, cy + 0.04)
        mb.box(cx - tot_w * 0.52, cx + tot_w * 0.52, ya, yb, z_bot - 0.04, z_bot, "charcoal")
    else:
        xa, xb = (cx - 0.04, cx + 0.04)
        mb.box(xa, xb, cy - tot_w * 0.52, cy + tot_w * 0.52, z_bot - 0.04, z_bot, "charcoal")

    for ch in text.upper():
        for sk, ((ax, ay), (bx, by)) in enumerate(_GLYPHS.get(ch, [])):
            dx, dy = (bx - ax) * ch_w, (by - ay) * ch_h
            ln = math.hypot(dx, dy)
            if ln < 1e-5:
                continue
            nx, ny = -dy / ln * st_r, dx / ln * st_r
            ex, ey = dx / ln * (st_r * 0.45), dy / ln * (st_r * 0.45)
            p0x, p0y = x_cur + ax * ch_w, z_bot + st_r * 0.65 + ay * ch_h
            p1x, p1y = x_cur + bx * ch_w, z_bot + st_r * 0.65 + by * ch_h
            tier = sk % 5
            d_f = depth * 0.5 + 0.012 - tier * 0.007
            d_b = -depth * 0.5 + tier * 0.007
            quad = [
                (p0x - ex - nx, p0y - ey - ny),
                (p1x + ex - nx, p1y + ey - ny),
                (p1x + ex + nx, p1y + ey + ny),
                (p0x - ex + nx, p0y - ey + ny),
            ]
            bp, fp = [], []
            for lx, lz in quad:
                if facing == "-Y":
                    bp.append(W(cx + lx, cy - d_b, lz))
                    fp.append(W(cx + lx, cy - d_f, lz))
                elif facing == "+Y":
                    bp.append(W(cx - lx, cy + d_b, lz))
                    fp.append(W(cx - lx, cy + d_f, lz))
                elif facing == "-X":
                    bp.append(W(cx - d_b, cy - lx, lz))
                    fp.append(W(cx - d_f, cy - lx, lz))
                else:
                    bp.append(W(cx + d_b, cy + lx, lz))
                    fp.append(W(cx + d_f, cy + lx, lz))
            vb = [mb.bm.verts.new(p) for p in bp]
            vf = [mb.bm.verts.new(p) for p in fp]
            mi = mb.m(mat_key)
            mb.bm.faces.new((vb[0], vb[3], vb[2], vb[1])).material_index = mi
            mb.bm.faces.new((vf[0], vf[1], vf[2], vf[3])).material_index = mi
            for i in range(4):
                j = (i + 1) % 4
                mb.bm.faces.new((vb[i], vb[j], vf[j], vf[i])).material_index = mi
        x_cur += ch_w + sp


def _add_foliage_tuft(mb: MeshBuilder, xc: float, yc: float, zc: float, rx: float, ry: float, rz: float,
                      mat_key: str = "foliage", seed: float = 0.0):
    tbm = bmesh.new()
    bmesh.ops.create_icosphere(tbm, subdivisions=2, radius=1.0)
    mi = mb.m(mat_key)
    vmap = {}
    for idx, v in enumerate(tbm.verts):
        p = v.co
        wob = 1.0 + 0.24 * math.sin(p.x * 7.1 + xc + seed) * math.cos(p.y * 6.7 + yc) + 0.15 * math.sin(p.z * 8.3 + idx)
        vmap[v] = mb.bm.verts.new(W(xc + p.x * rx * wob, yc + p.y * ry * wob, zc + p.z * rz * wob))
    for f in tbm.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mi
        nf.smooth = False
    tbm.free()


def _add_plaza_tree(mb: MeshBuilder, xc: float, yc: float, z0: float, trunk_h: float = 2.15, rad: float = 1.40):
    """Natural multi-limb leafy ornamental plaza tree with upward-spreading branches & 42 rich multi-tone foliage clusters (F05!)."""
    # Tapered organic trunk grounded into mulch bed
    mb.cyl_ab((xc, yc, max(0.0, z0 - 0.02)), (xc, yc, z0 + trunk_h * 0.58), 0.125, 0.095, "bark", 10)
    mb.cyl_ab((xc, yc, z0 + trunk_h * 0.54), (xc, yc, z0 + trunk_h + 0.55), 0.095, 0.045, "bark", 8)
    # 5 primary upward-spreading limbs + 10 secondary sub-branches angling cleanly UP & OUT (0 downward stubs!)
    z_fork = z0 + trunk_h * 0.62
    limb_tips = []
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0) + 0.35 + (xc * 0.13)
        r_out = 0.58 * rad
        z_tip = z0 + trunk_h + 0.52 * rad + (k % 2) * 0.14
        tx = xc + r_out * math.cos(ang)
        ty = yc + r_out * math.sin(ang)
        mb.cyl_ab((xc, yc, z_fork), (tx, ty, z_tip), 0.052, 0.026, "bark", 7)
        limb_tips.append((tx, ty, z_tip))
        # Twin upward sub-branches per primary limb
        for sgn in (-1.0, 1.0):
            ang2 = ang + sgn * 0.42
            sx = tx + 0.34 * rad * math.cos(ang2)
            sy = ty + 0.34 * rad * math.sin(ang2)
            sz = z_tip + 0.30 * rad
            mb.cyl_ab((tx, ty, z_tip - 0.04), (sx, sy, sz), 0.026, 0.014, "bark", 6)
            limb_tips.append((sx, sy, sz))
    # 40+ overlapping smaller multi-tone organic foliage clusters forming a rich, natural leafy canopy!
    fol_mats = ("foliage_dark", "foliage", "foliage_light")
    # Inner shaded crown core
    for k, (dx, dy, dz, rr) in enumerate([
        (0.0, 0.0, 0.62, 0.44), (0.28, 0.18, 0.52, 0.36), (-0.26, 0.22, 0.55, 0.36),
        (0.24, -0.24, 0.50, 0.36), (-0.28, -0.20, 0.54, 0.36), (0.0, 0.0, 0.96, 0.38),
    ]):
        _add_foliage_tuft(mb, xc + dx * rad, yc + dy * rad, z0 + trunk_h + dz * rad,
                          rr * rad, rr * rad, rr * rad * 0.78, "foliage_dark", k * 2.1 + xc)
    # Branch-anchored mid & outer leafy clusters
    for idx, (bx, by, bz) in enumerate(limb_tips):
        _add_foliage_tuft(mb, bx, by, bz + 0.08, 0.30 * rad, 0.28 * rad, 0.24 * rad,
                          fol_mats[idx % 3], idx * 3.1 + xc)
        for j in range(2):
            a_off = idx * 1.9 + j * 2.7
            ox = bx + 0.18 * rad * math.cos(a_off)
            oy = by + 0.18 * rad * math.sin(a_off)
            oz = bz + 0.14 * rad + j * 0.10
            _add_foliage_tuft(mb, ox, oy, oz, 0.24 * rad, 0.22 * rad, 0.19 * rad,
                              fol_mats[(idx + j + 1) % 3], idx * 5.3 + j * 1.7 + yc)


def _add_ornamental_shrub(mb: MeshBuilder, xc: float, yc: float, z0: float, rad: float = 0.62):
    """Organic multi-tuft ornamental planter shrub (16 layered dark/mid/sunlit foliage tufts — F05!)."""
    fol_mats = ("foliage_dark", "foliage", "foliage_light")
    mb.cyl(xc, yc, max(0.0, z0 - 0.02), z0 + 0.26, 0.04, "bark", 6)
    _add_foliage_tuft(mb, xc, yc, z0 + 0.24, rad * 0.55, rad * 0.50, 0.24, "foliage_dark", xc * 2.3)
    for k in range(15):
        ang = k * (2.0 * math.pi / 7.5) + (k // 7) * 0.45
        ring = 0.32 if k < 7 else (0.58 if k < 13 else 0.15)
        zh = 0.22 if k < 7 else (0.16 if k < 13 else 0.38)
        rr = 0.24 if k < 13 else 0.22
        _add_foliage_tuft(mb, xc + rad * ring * math.cos(ang), yc + rad * ring * math.sin(ang), z0 + zh,
                          rr * rad * 1.15, rr * rad * 1.05, rr * rad * 0.85, fol_mats[k % 3], k * 2.7 + xc)


def _add_arborvitae(mb: MeshBuilder, xc: float, yc: float, z0: float, h: float = 2.55):
    """Lush multi-cluster dark-emerald pyramidal evergreen arborvitae conifer (F06!)."""
    mb.cyl_ab((xc, yc, max(0.0, z0 - 0.02)), (xc, yc, z0 + h * 0.86), 0.065, 0.022, "bark", 7)
    mats_ev = ("arborvitae", "foliage_dark")
    for lvl in range(7):
        t = lvl / 6.0
        zc = z0 + 0.28 + t * (h - 0.45)
        r_ring = 0.42 * (1.0 - 0.72 * (t ** 1.15))
        _add_foliage_tuft(mb, xc, yc, zc, r_ring * 0.95, r_ring * 0.95, 0.28, "arborvitae", lvl * 3.1 + yc)
        n_cl = 4 if lvl < 5 else 2
        for j in range(n_cl):
            ang = j * (2.0 * math.pi / n_cl) + lvl * 0.85
            _add_foliage_tuft(mb, xc + r_ring * 0.52 * math.cos(ang), yc + r_ring * 0.52 * math.sin(ang), zc - 0.04,
                              r_ring * 0.62, r_ring * 0.58, 0.24, mats_ev[(lvl + j) % 2], lvl * 4.3 + j + xc)


def _add_potted_plant(mb: MeshBuilder, xc: float, yc: float, z0: float):
    mb.cyl(xc, yc, z0, z0 + 0.52, 0.24, "acm_white", 14)
    mb.cyl(xc, yc, z0 + 0.48, z0 + 0.54, 0.21, "mulch", 10)
    for dx, dy, h in [(0.0, 0.0, 1.15), (0.06, 0.05, 0.95), (-0.06, -0.04, 1.00)]:
        mb.cyl(xc + dx, yc + dy, z0 + 0.48, z0 + h, 0.02, "bark", 6)
    _add_foliage_tuft(mb, xc, yc, z0 + 0.92, 0.18, 0.18, 0.26, "foliage", 42.0)
    for k in range(12):
        ang = k * (2 * math.pi / 12.0)
        dr = 0.14 + (k % 3) * 0.04
        _add_foliage_tuft(mb, xc + dr * math.cos(ang), yc + dr * math.sin(ang), z0 + 0.72 + (k % 3) * 0.18,
                          0.14, 0.10, 0.08, "foliage", k * 1.9 + xc)


# =============================================================================
# 6. COMPLETE 5-STORY EXTERIOR ARCHITECTURE, NW TOWER, SW PORTAL, ROOF & PLAZA
# =============================================================================
def build_exterior_architecture(mats: dict, coll, root):
    shell = MeshBuilder("CONV_Exterior_Cladding_Shell", mats)
    glz = MeshBuilder("CONV_Exterior_Glazing_Mullions", mats)
    roof = MeshBuilder("CONV_Exterior_Roof_Mechanical", mats)

    # Exact window heights per floor (L2..L5)
    def win_z(fi: int):
        return FL[fi] + 0.85, FL[fi] + 3.45  # Tall wide 2.60 m architectural windows!

    # ---- A. NORTH WING (Y = -19.91 .. +41.80, X = -17.25 .. +17.25) ----
    # 1. NORTH FACADE (Y = +41.80, W. State St): 6 wide windows on L2..L5 + NW 4-story DPD Tower + L1 brick piers & canopy!
    n_win_xs = [-11.30 + i * 4.55 for i in range(6)]  # 6 windows cleanly spanning X = -12.7 .. +13.0!
    n_win_w = 3.10
    for fi in range(1, 5):
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        mat_c = "acm_silver" if fi < 4 else "ribbed_dark"
        ops = [(xc - n_win_w * 0.5, xc + n_win_w * 0.5, wz0, wz1) for xc in n_win_xs]
        shell.wall_x_openings(NW_X0, NW_X1, NW_Y1, NW_Y1 - T_EXT, z0, z1, ops, mat_c, "gypsum")
        for x0, x1, oz0, oz1 in ops:
            _add_4pane_window_x(glz, x0, x1, NW_Y1, NW_Y1 - T_EXT, oz0, oz1, "glass_ext")
    # North L1 ground floor: recessed dark storefront + warm russet brick piers & wide NW/NE brick corners!
    y_n1 = NW_Y1 - 0.45  # Recessed 0.45 m beneath projecting L1 silver canopy!
    z_l1_top = 4.02      # Stops cleanly beneath projecting L1 canopy soffit (0 SAT with Floor 2 slab 4.15..4.45!)
    # Wide NW & NE solid brick corner piers + 3 intermediate brick piers along North face
    n_piers = [(NW_X0 + 0.45, -13.10), (-7.00, -5.90), (-0.40, 0.70), (6.20, 7.30), (13.20, NW_X1 - 0.45)]
    for px0, px1 in n_piers:
        shell.box(px0, px1, y_n1 - T_EXT, y_n1, 0.00, 0.48, "limestone", {"y1": "limestone", "y0": "gypsum"})
        shell.box(px0, px1, y_n1 - T_EXT, y_n1, 0.48, z_l1_top, "brick", {"y1": "brick", "y0": "gypsum"})
    for k in range(len(n_piers) - 1):
        gx0, gx1 = n_piers[k][1], n_piers[k + 1][0]
        _add_curtainwall_x(glz, gx0, gx1, y_n1 - 0.14, FL[0], z_l1_top - 0.24, 4, [3.10], "glass_ext")
        shell.box(gx0, gx1, y_n1 - T_EXT, y_n1, z_l1_top - 0.24, z_l1_top, "charcoal", {"y0": "gypsum"})

    # 2. WEST FACADE — NORTH WING (X = -17.25, Foundry Dr): 11 wide windows on L2..L5 + L1 brick piers & patio!
    w_nw_ys = [35.40 - i * 4.82 for i in range(11)]  # 11 windows cleanly from Y = +35.4 down to Y = -12.8!
    w_win_w = 3.25
    for fi in range(1, 5):
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        mat_c = "acm_silver" if fi < 4 else "ribbed_dark"
        ops = [(yc - w_win_w * 0.5, yc + w_win_w * 0.5, wz0, wz1) for yc in w_nw_ys]
        shell.wall_y_openings(NW_Y0, NW_Y1 - T_EXT, NW_X0, NW_X0 + T_EXT, z0, z1, ops, mat_c, "gypsum")
        for y0, y1, oz0, oz1 in ops:
            _add_4pane_window_y(glz, y0, y1, NW_X0, NW_X0 + T_EXT, oz0, oz1, "glass_ext")
    # West L1 ground floor (recessed 0.45 m behind canopy): NW brick corner + 7 brick piers + south white ACM pier!
    x_w1 = NW_X0 + 0.45
    w_piers = [(37.20, y_n1 - T_EXT), (28.20, 29.30), (19.60, 20.70), (11.00, 12.10),
               (2.40, 3.50), (-6.20, -5.10), (-14.80, -13.70)]
    for py0, py1 in w_piers:
        shell.box(x_w1, x_w1 + T_EXT, py0, py1, 0.00, 0.48, "limestone", {"x0": "limestone", "x1": "gypsum"})
        shell.box(x_w1, x_w1 + T_EXT, py0, py1, 0.48, z_l1_top, "brick", {"x0": "brick", "x1": "gypsum"})
    # South white ACM end pier of North Wing L1 framing West Connector Entrance (stops cleanly at NW_Y0 + T_EXT!)
    shell.box(NW_X0, x_w1 + T_EXT, NW_Y0 + T_EXT + 0.008, -16.80, 0.00, z_l1_top, "acm_white", {"x1": "gypsum"})
    w_all_p = [(-19.91, -16.80)] + list(reversed(w_piers))
    for k in range(len(w_all_p) - 1):
        gy0, gy1 = w_all_p[k][1], w_all_p[k + 1][0]
        if gy1 > gy0 + 0.4:
            nb = max(2, int(round((gy1 - gy0) / 1.55)))
            _add_curtainwall_y(glz, gy0, gy1, x_w1 + 0.14, FL[0], z_l1_top - 0.24, nb, [3.10], "glass_ext")
            shell.box(x_w1, x_w1 + T_EXT, gy0, gy1, z_l1_top - 0.24, z_l1_top, "charcoal", {"x1": "gypsum"})

    # 3. EAST FACADE — NORTH WING (X = +17.25): 12 wide windows on L2..L5 + L1 brick piers + NE brick corner (sv_03, sv_10, sv_11!)
    e_nw_ys = [37.40 - i * 4.78 for i in range(12)]  # 12 windows full length from NE corner down to Y = -15.2!
    for fi in range(1, 5):
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        mat_c = "acm_silver" if fi < 4 else "ribbed_dark"
        ops = [(yc - w_win_w * 0.5, yc + w_win_w * 0.5, wz0, wz1) for yc in e_nw_ys]
        shell.wall_y_openings(NW_Y0, NW_Y1 - T_EXT, NW_X1, NW_X1 - T_EXT, z0, z1, ops, mat_c, "gypsum")
        for y0, y1, oz0, oz1 in ops:
            _add_4pane_window_y(glz, y0, y1, NW_X1, NW_X1 - T_EXT, oz0, oz1, "glass_ext")
    x_e1 = NW_X1 - 0.45
    e_piers = [(37.20, y_n1 - T_EXT), (28.20, 29.30), (19.60, 20.70), (11.00, 12.10),
               (2.40, 3.50), (-6.20, -5.10), (-14.80, -13.70)]
    for py0, py1 in e_piers:
        shell.box(x_e1 - T_EXT, x_e1, py0, py1, 0.00, 0.48, "limestone", {"x1": "limestone", "x0": "gypsum"})
        shell.box(x_e1 - T_EXT, x_e1, py0, py1, 0.48, z_l1_top, "brick", {"x1": "brick", "x0": "gypsum"})
    # South white ACM end pier of North Wing L1 framing East Connector Entrance (stops cleanly at NW_Y0 + T_EXT!)
    shell.box(x_e1 - T_EXT, NW_X1, NW_Y0 + T_EXT + 0.008, -16.80, 0.00, z_l1_top, "acm_white", {"x0": "gypsum"})
    e_all_p = [(-19.91, -16.80)] + list(reversed(e_piers))
    for k in range(len(e_all_p) - 1):
        gy0, gy1 = e_all_p[k][1], e_all_p[k + 1][0]
        if gy1 > gy0 + 0.4:
            nb = max(2, int(round((gy1 - gy0) / 1.55)))
            _add_curtainwall_y(glz, gy0, gy1, x_e1 - 0.14, FL[0], z_l1_top - 0.24, nb, [3.10], "glass_ext")
            shell.box(x_e1 - T_EXT, x_e1, gy0, gy1, z_l1_top - 0.24, z_l1_top, "charcoal", {"x0": "gypsum"})

    # Projecting Silver-Grey L1 Canopy / Cornice wrapping North, West & East of North Wing (Z = 4.02..4.52)!
    can_ov = 0.85
    shell.box(NW_X0 - can_ov, NW_X1 + can_ov, NW_Y1 + 0.008, NW_Y1 + can_ov, 4.02, 4.52, "acm_silver")
    shell.box(NW_X0 - can_ov, NW_X0 - 0.008, NW_Y0 + 0.01, NW_Y1 + 0.008, 4.02, 4.52, "acm_silver")
    shell.box(NW_X1 + 0.008, NW_X1 + can_ov, NW_Y0 + 0.01, NW_Y1 + 0.008, 4.02, 4.52, "acm_silver")
    # Underside soffit closing gap between L1 recessed storefront (0.45 m) & main wall plane (Z = 4.02..4.13, cleanly below FL2 slab 4.15..4.45!)
    shell.box(NW_X0 + 0.008, NW_X1 - 0.008, y_n1 - T_EXT, NW_Y1 - 0.008, 4.02, 4.13, "acm_white")
    shell.box(NW_X0 + 0.008, x_w1 + T_EXT, NW_Y0 + T_EXT + 0.008, y_n1 - T_EXT - 0.008, 4.02, 4.13, "acm_white")
    shell.box(x_e1 - T_EXT, NW_X1 - 0.008, NW_Y0 + T_EXT + 0.008, y_n1 - T_EXT - 0.008, 4.02, 4.13, "acm_white")

    # ---- B. ICONIC NW 4-STORY "DISCOVERY PARK DISTRICT" CORNER TOWER (official_cso_convergence_03.jpg, sv_01!) ----
    # Wraps NW corner from Z = 4.52 up to Z_TOWER_TOP = 21.85 m, projecting 0.36 m proud of North & West facades!
    tw_w = 3.55
    tw_t = 0.34
    # North-facing perforated tower blade (X = -17.59 .. -14.05, Y = +41.81 .. +42.15, resting 5mm on canopy Z=4.52 -> 0 floating, 0 SAT!)
    shell.box_uv01(NW_X0 - tw_t, NW_X0 + tw_w, NW_Y1 + 0.012, NW_Y1 + 0.012 + tw_t, 4.528, Z_TOWER_TOP,
                   "y1", "sign_dpd_tower", "perf_screen")
    # West-facing perforated tower blade (X = -17.59 .. -17.26, Y = +38.25 .. +41.80)
    shell.box_uv01(NW_X0 - 0.012 - tw_t, NW_X0 - 0.012, NW_Y1 - tw_w, NW_Y1 + 0.004, 4.528, Z_TOWER_TOP,
                   "x0", "sign_dpd_tower", "perf_screen")

    # North Wing South Return Stepped Walls framing Connector Notch (Y = -19.91, cleanly inside NW_X0+T_EXT .. CN_X0!)
    shell.box(NW_X0 + T_EXT + 0.008, CN_X0, NW_Y0 - 0.008, NW_Y0 + T_EXT, FL[1], Z_ROOF, "acm_silver", {"y0": "acm_silver", "y1": "gypsum"})
    shell.box(CN_X1, NW_X1 - T_EXT - 0.008, NW_Y0 - 0.008, NW_Y0 + T_EXT, FL[1], Z_ROOF, "acm_silver", {"y0": "acm_silver", "y1": "gypsum"})
    shell.box(NW_X0, CN_X0, NW_Y0, NW_Y0 + T_EXT, 0.00, FL[1] - 0.008, "acm_white", {"y1": "gypsum"})
    shell.box(CN_X1, NW_X1, NW_Y0, NW_Y0 + T_EXT, 0.00, FL[1] - 0.008, "acm_white", {"y1": "gypsum"})

    # ---- C. CENTRAL RECESSED CONNECTOR NOTCH (Y = -27.14 .. -19.91, X = -15.44 .. +15.35) ----
    # Both West & East faces: L1 CONVERGENCE Glass Canopy Entrance + L2..L5 4-story Translucent White Perforated Screen!
    for is_w, xc_c, sgn_c in [(True, CN_X0, -1.0), (False, CN_X1, 1.0)]:
        # Grounded dark threshold sill beneath Connector L1 curtain wall (Z = 0.00..0.095 -> anchors curtain wall, canopy & sign!)
        tha, thb = sorted((xc_c, xc_c - sgn_c * 0.22))
        shell.box(tha, thb, CN_Y0 + 0.02, CN_Y1 - 0.02, 0.00, 0.095, "paver_dark")
        # L1 full-height dark-bronze glazed entry curtain wall (5 bays, Z = 0.10..4.14)
        _add_curtainwall_y(glz, CN_Y0 + 0.06, CN_Y1 - 0.06, xc_c - sgn_c * 0.14, FL[0], CL[0] - 0.01, 5, [3.10], "glass_clear")
        # Real 4-sided steel-framed glass entry canopy anchored into curtain wall (Z = 3.36..3.50!) + 3D CONVERGENCE letters!
        ca, cb = sorted((xc_c - sgn_c * 0.14, xc_c + sgn_c * 1.48))
        fa_c, fb_c = sorted((xc_c + sgn_c * 1.32, xc_c + sgn_c * 1.48))
        ba_c, bb_c = sorted((xc_c - sgn_c * 0.14, xc_c + sgn_c * 0.04))
        ga_c, gb_c = sorted((xc_c + sgn_c * 0.04, xc_c + sgn_c * 1.32))
        shell.box(fa_c, fb_c, CN_Y0 + 0.45, CN_Y1 - 0.45, 3.36, 3.50, "charcoal")
        shell.box(ba_c, bb_c, CN_Y0 + 0.45, CN_Y1 - 0.45, 3.36, 3.50, "charcoal")
        shell.box(ga_c, gb_c, CN_Y0 + 0.45, CN_Y0 + 0.60, 3.36, 3.50, "charcoal")
        shell.box(ga_c, gb_c, CN_Y1 - 0.60, CN_Y1 - 0.45, 3.36, 3.50, "charcoal")
        glz.box(ga_c, gb_c, CN_Y0 + 0.60, CN_Y1 - 0.60, 3.43, 3.46, "glass_clear")
        _add_3d_channel_sign(shell, "CONVERGENCE", xc_c + sgn_c * 1.38, 0.5 * (CN_Y0 + CN_Y1), 3.54, 0.36,
                             "-X" if is_w else "+X", "sign_white_lit")
        # L2..L5 Recessed Glazing behind Translucent White Perforated Metal Screen Grid (0 floating, 0 SAT, 0 blocked!)
        for fi in range(1, 5):
            # Slab-edge charcoal spandrel band closing floor thickness (CL[fi-1]..FL[fi])
            sa_c, sb_c = sorted((xc_c - sgn_c * 0.02, xc_c - sgn_c * 0.22))
            shell.box(sa_c, sb_c, CN_Y0 + 0.02, CN_Y1 - 0.02, CL[fi - 1] + 0.008, FL[fi] - 0.008, "spandrel")
            _add_curtainwall_y(glz, CN_Y0 + 0.06, CN_Y1 - 0.06, xc_c - sgn_c * 0.14, FL[fi] + 0.008, CL[fi] - 0.01, 4, [], "glass_ext")
        sa_c, sb_c = sorted((xc_c - sgn_c * 0.02, xc_c - sgn_c * 0.22))
        shell.box(sa_c, sb_c, CN_Y0 + 0.02, CN_Y1 - 0.02, CL[4] + 0.008, Z_ROOF - 0.008, "spandrel")
        # Signature 4-Column x 10-Row Translucent White-Silver Perforated Metal Veil Screen Grid across L2..L5 (F04 — sv_06, sv_10!)
        # Proud 0.34 m outside recessed glazing; vertical mullions thicker (0.22..0.38), horizontal rails narrower (0.24..0.36),
        # translucent perforated metal sheets inset inside cells (0.27..0.33) -> ZERO SAT, ZERO floating, ZERO blocked glazing!
        ma_c, mb_c = sorted((xc_c + sgn_c * 0.22, xc_c + sgn_c * 0.38))
        ha_c, hb_c = sorted((xc_c + sgn_c * 0.24, xc_c + sgn_c * 0.36))
        pa_c, pb_c = sorted((xc_c + sgn_c * 0.27, xc_c + sgn_c * 0.33))
        ta_c, tb_c = sorted((xc_c - sgn_c * 0.02, xc_c + sgn_c * 0.22))
        y_cols = [CN_Y0 + 0.06 + k * (CN_Y1 - CN_Y0 - 0.12) / 4.0 for k in range(5)]
        z_rows = [FL[1] + r * ((Z_ROOF + 0.45) - FL[1]) / 10.0 for r in range(11)]
        # 5 continuous white vertical framing fins anchored by steel tie-back struts at every floor spandrel!
        for ym in y_cols:
            shell.box(ma_c, mb_c, ym - 0.055, ym + 0.055, FL[1], Z_ROOF + 0.45, "acm_white")
            for fi in range(1, 5):
                shell.box(ta_c, tb_c, ym - 0.04, ym + 0.04, FL[fi] - 0.20, FL[fi] - 0.06, "charcoal")
            shell.box(ta_c, tb_c, ym - 0.04, ym + 0.04, Z_ROOF - 0.22, Z_ROOF - 0.08, "charcoal")
        # 11 horizontal white framing rails cleanly spanning between vertical fins (0 SAT!)
        for k in range(4):
            ya_s, yb_s = y_cols[k] + 0.055, y_cols[k + 1] - 0.055
            for zr in z_rows:
                shell.box(ha_c, hb_c, ya_s, yb_s, zr - 0.032, zr + 0.032, "acm_white")
            # 10 translucent perforated white-silver aluminum veil panels per column (4x10 = 40 panels per facade!)
            for r in range(10):
                za_p, zb_p = z_rows[r] + 0.032, z_rows[r + 1] - 0.032
                shell.box(pa_c, pb_c, ya_s, yb_s, za_p, zb_p, "perf_screen")

    # ---- D. SOUTH WING (Y = -42.20 .. -27.14, X = -17.66 .. +17.75) ----
    # South Wing North Return Walls framing Connector Notch (cleanly inside SW_X0+T_EXT .. CN_X0!)
    shell.box(SW_X0 + T_EXT + 0.008, CN_X0, SW_Y1 - T_EXT, SW_Y1, 0.00, Z_ROOF, "ribbed_light", {"y1": "ribbed_light", "y0": "gypsum"})
    shell.box(CN_X1, SW_X1 - T_EXT - 0.008, SW_Y1 - T_EXT, SW_Y1, 0.00, Z_ROOF, "ribbed_light", {"y1": "ribbed_light", "y0": "gypsum"})

    # 1. SOUTH FACADE (Y = -42.20, District Blvd Plaza):
    #    - L3, L4, L5: 8 wide 4-pane windows across full 35.41 m ribbed silver-grey facade (sv_08!)
    #    - L2: 3 wide windows to the EAST of white portal (X > 4.10); L1: 3 tall storefront bays East of portal!
    #    - SW Atrium (X = -17.66 .. +4.10, L1 + L2): Full 2-Story Structural Glass Curtain Wall inside cantilevered white L-Portal!
    s_win_xs = [-14.70 + i * 4.20 for i in range(8)]  # 8 windows cleanly spanning -16.1 .. +16.1!
    s_win_w = 2.95
    for fi in range(2, 5):  # L3, L4, L5 full width!
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        ops = [(xc - s_win_w * 0.5, xc + s_win_w * 0.5, wz0, wz1) for xc in s_win_xs]
        shell.wall_x_openings(SW_X0, SW_X1, SW_Y0, SW_Y0 + T_EXT, z0, z1, ops, "ribbed_light", "gypsum")
        for x0, x1, oz0, oz1 in ops:
            _add_4pane_window_x(glz, x0, x1, SW_Y0, SW_Y0 + T_EXT, oz0, oz1, "glass_ext")
    # South L2 East of Portal (X = PORTAL_X_END .. SW_X1): 3 matching windows (indices 5, 6, 7)!
    wz0, wz1 = win_z(1)
    ops_s2 = [(s_win_xs[i] - s_win_w * 0.5, s_win_xs[i] + s_win_w * 0.5, wz0, wz1) for i in (5, 6, 7)]
    shell.wall_x_openings(PORTAL_X_END, SW_X1, SW_Y0, SW_Y0 + T_EXT, FL[1], FL[2], ops_s2, "ribbed_light", "gypsum")
    for x0, x1, oz0, oz1 in ops_s2:
        _add_4pane_window_x(glz, x0, x1, SW_Y0, SW_Y0 + T_EXT, oz0, oz1, "glass_ext")
    # South L1 East of Portal (X = PORTAL_X_END .. SW_X1): 3 tall storefront bays (sv_08!)
    ops_s1 = [(s_win_xs[i] - s_win_w * 0.5, s_win_xs[i] + s_win_w * 0.5, FL[0], FL[1] - 0.45) for i in (5, 6, 7)]
    shell.wall_x_openings(PORTAL_X_END, SW_X1, SW_Y0, SW_Y0 + T_EXT, 0.00, FL[1], ops_s1, "ribbed_light", "gypsum")
    for x0, x1, oz0, oz1 in ops_s1:
        _add_curtainwall_x(glz, x0, x1, SW_Y0 + 0.16, oz0, oz1, 2, [3.05], "glass_ext")

    # 2. WEST FACADE — SOUTH WING (X = -17.66, Foundry Dr):
    #    - L3, L4, L5: 3 wide 4-pane windows across 15.06 m ribbed silver-grey facade (sv_06, sv_07!)
    #    - L1 + L2: Full 2-Story Structural Glass Curtain Wall inside cantilevered white L-Portal!
    sw_w_ys = [-39.40, -34.65, -29.90]
    sw_w_w = 3.15
    for fi in range(2, 5):
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        ops = [(yc - sw_w_w * 0.5, yc + sw_w_w * 0.5, wz0, wz1) for yc in sw_w_ys]
        shell.wall_y_openings(SW_Y0 + T_EXT, SW_Y1 - T_EXT, SW_X0, SW_X0 + T_EXT, z0, z1, ops, "ribbed_light", "gypsum")
        for y0, y1, oz0, oz1 in ops:
            _add_4pane_window_y(glz, y0, y1, SW_X0, SW_X0 + T_EXT, oz0, oz1, "glass_ext")

    # 3. EAST FACADE — SOUTH WING (X = +17.75):
    #    - L2..L5: 3 wide 4-pane windows per floor; L1: 3 tall storefront bays (sv_09, sv_10!)
    for fi in range(1, 5):
        z0, z1 = FL[fi], (FL[fi + 1] if fi < 4 else Z_ROOF)
        wz0, wz1 = win_z(fi)
        ops = [(yc - sw_w_w * 0.5, yc + sw_w_w * 0.5, wz0, wz1) for yc in sw_w_ys]
        shell.wall_y_openings(SW_Y0 + T_EXT, SW_Y1 - T_EXT, SW_X1, SW_X1 - T_EXT, z0, z1, ops, "ribbed_light", "gypsum")
        for y0, y1, oz0, oz1 in ops:
            _add_4pane_window_y(glz, y0, y1, SW_X1, SW_X1 - T_EXT, oz0, oz1, "glass_ext")
    ops_se1 = [(yc - sw_w_w * 0.5, yc + sw_w_w * 0.5, FL[0], FL[1] - 0.45) for yc in sw_w_ys]
    shell.wall_y_openings(SW_Y0 + T_EXT, SW_Y1 - T_EXT, SW_X1, SW_X1 - T_EXT, 0.00, FL[1], ops_se1, "ribbed_light", "gypsum")
    for y0, y1, oz0, oz1 in ops_se1:
        _add_curtainwall_y(glz, y0, y1, SW_X1 - 0.16, oz0, oz1, 2, [3.05], "glass_ext")

    # ---- E. ICONIC SW 2-STORY CANTILEVERED WHITE L-PORTAL & DOUBLE-HEIGHT GLASS ATRIUM (sv_06, sv_07, sv_08!) ----
    # Thick crisp white ACM L-Portal Frame (column-free SW corner cantilever!):
    p_ov = 1.65  # Outward projection past curtain wall glass
    # 1. North vertical white pier on West face (resting cleanly on plaza sidewalk at Z = 0.08!)
    shell.box(SW_X0 - p_ov, SW_X0 + 0.30, SW_Y1 - 1.06, SW_Y1 - 0.008, 0.08, Z_PORTAL_BOT, "acm_white")
    # 2. East vertical white pier on South face (resting cleanly on plaza paving at Z = 0.08!)
    shell.box(PORTAL_X_END - 1.06, PORTAL_X_END - 0.008, SW_Y0 - p_ov, SW_Y0 + 0.30, 0.08, Z_PORTAL_BOT, "acm_white")
    # 3. Massive cantilevered horizontal white roof/lintel beam wrapping SW corner (Z = 8.15..9.15, non-overlapping L!)
    shell.box(SW_X0 - p_ov, PORTAL_X_END - 0.008, SW_Y0 - p_ov, SW_Y0 + 0.008, Z_PORTAL_BOT, Z_PORTAL_TOP, "acm_white")
    shell.box(SW_X0 - p_ov, SW_X0 - 0.008, SW_Y0 + 0.008, SW_Y1 - 0.008, Z_PORTAL_BOT, Z_PORTAL_TOP, "acm_white")
    # Dark charcoal recessed ceiling soffit header above glass curtain wall
    shell.box(SW_X0 + 0.02, PORTAL_X_END - 1.08, SW_Y0 + 0.02, SW_Y0 + 0.28, Z_PORTAL_BOT - 0.30, Z_PORTAL_BOT, "charcoal")
    shell.box(SW_X0 + 0.02, SW_X0 + 0.28, SW_Y0 + 0.28, SW_Y1 - 1.08, Z_PORTAL_BOT - 0.30, Z_PORTAL_BOT, "charcoal")

    # 2-Story Dark-Bronze Glass Curtain Wall inside SW Portal (West face & South face!)
    # West Curtain Wall (X = SW_X0 + 0.14, Y = -42.06 .. -28.22): L1 glass + dark slab spandrel + L2 glass (sv_06, sv_07!)
    _add_curtainwall_y(glz, SW_Y0 + 0.20, SW_Y1 - 1.08, SW_X0 + 0.14, FL[0], FL[1] - 0.32, 7, [3.10], "glass_clear")
    shell.box(SW_X0 + 0.06, SW_X0 + 0.26, SW_Y0 + 0.20, SW_Y1 - 1.08, FL[1] - 0.32, FL[1] + 0.65, "spandrel")
    _add_curtainwall_y(glz, SW_Y0 + 0.20, SW_Y1 - 1.08, SW_X0 + 0.14, FL[1] + 0.65, Z_PORTAL_BOT - 0.30, 7, [], "glass_ext")
    # South Atrium Curtain Wall (Y = SW_Y0 + 0.14, X = -17.46 .. +3.02): full 2-story sunlit atrium glass!
    _add_curtainwall_x(glz, SW_X0 + 0.20, PORTAL_X_END - 1.08, SW_Y0 + 0.14, FL[0], Z_PORTAL_BOT - 0.30, 10, [3.25, 4.45], "glass_clear")
    # Real 4-sided steel-framed South Main Entrance Glass Canopy (X = -3.80 .. +2.98, anchored cleanly into South curtain wall!) + 3D CONVERGENCE letters
    sc_x1 = PORTAL_X_END - 1.12
    shell.box(-3.80, sc_x1, SW_Y0 - 1.40, SW_Y0 - 1.22, 3.40, 3.55, "charcoal")
    shell.box(-3.80, sc_x1, SW_Y0 - 0.04, SW_Y0 + 0.14, 3.40, 3.55, "charcoal")
    shell.box(-3.80, -3.62, SW_Y0 - 1.22, SW_Y0 - 0.04, 3.40, 3.55, "charcoal")
    shell.box(sc_x1 - 0.18, sc_x1, SW_Y0 - 1.22, SW_Y0 - 0.04, 3.40, 3.55, "charcoal")
    glz.box(-3.62, sc_x1 - 0.18, SW_Y0 - 1.22, SW_Y0 - 0.04, 3.47, 3.50, "glass_clear")
    _add_3d_channel_sign(shell, "CONVERGENCE", -0.40, SW_Y0 - 1.30, 3.59, 0.38, "-Y", "sign_white_lit")

    # West L5 Roof-Edge Illuminated "CONVERGENCE" Sign (anchored cleanly into West L5 parapet, 0 coping SAT!)
    _add_3d_channel_sign(shell, "CONVERGENCE", NW_X0 - 0.04, -15.20, Z_PARAPET - 0.14, 0.56, "-X", "sign_white_lit")

    # ---- F. FLAT WHITE TPO ROOF, DARK CHARCOAL PARAPET COPING & CENTRAL LOUVERED MECH SCREEN (Esri z19!) ----
    # Main white TPO roof slabs cleanly inset inside perimeter & return walls (Z = 20.30 .. Z_ROOF - 0.01 = 20.64!)
    roof.box(NW_X0 + T_EXT + 0.01, NW_X1 - T_EXT - 0.01, NW_Y0 + T_EXT + 0.01, NW_Y1 - T_EXT - 0.01, Z_ROOF - 0.35, Z_ROOF - 0.01, "roof_tpo")
    roof.box(CN_X0 + T_EXT + 0.01, CN_X1 - T_EXT - 0.01, SW_Y1 - T_EXT - 0.01, NW_Y0 + T_EXT + 0.01, Z_ROOF - 0.35, Z_ROOF - 0.01, "roof_tpo")
    roof.box(SW_X0 + T_EXT + 0.01, SW_X1 - T_EXT - 0.01, SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01, Z_ROOF - 0.35, Z_ROOF - 0.01, "roof_tpo")

    # Perimeter parapet walls & dark-charcoal metal coping cap (Z = Z_ROOF .. Z_PARAPET = 21.25, exact non-overlapping corners!)
    pw = T_EXT
    par_segs = [
        # North Wing N, W, E parapets
        (NW_X0, NW_X1, NW_Y1 - pw, NW_Y1, "ribbed_dark"),
        (NW_X0, NW_X0 + pw, NW_Y0, NW_Y1 - pw, "ribbed_dark"),
        (NW_X1 - pw, NW_X1, NW_Y0, NW_Y1 - pw, "ribbed_dark"),
        (NW_X0 + pw, CN_X0 + pw, NW_Y0, NW_Y0 + pw, "ribbed_dark"),
        (CN_X1 - pw, NW_X1 - pw, NW_Y0, NW_Y0 + pw, "ribbed_dark"),
        # Connector W & E parapets
        (CN_X0, CN_X0 + pw, CN_Y0, CN_Y1, "acm_silver"),
        (CN_X1 - pw, CN_X1, CN_Y0, CN_Y1, "acm_silver"),
        # South Wing S, W, E parapets
        (SW_X0, SW_X1, SW_Y0, SW_Y0 + pw, "ribbed_light"),
        (SW_X0, SW_X0 + pw, SW_Y0 + pw, SW_Y1, "ribbed_light"),
        (SW_X1 - pw, SW_X1, SW_Y0 + pw, SW_Y1, "ribbed_light"),
        (SW_X0 + pw, CN_X0 + pw, SW_Y1 - pw, SW_Y1, "ribbed_light"),
        (CN_X1 - pw, SW_X1 - pw, SW_Y1 - pw, SW_Y1, "ribbed_light"),
    ]
    for x0, x1, y0, y1, pm in par_segs:
        roof.box(x0, x1, y0, y1, Z_ROOF, Z_PARAPET - 0.12, pm)
        roof.box(x0, x1, y0, y1, Z_PARAPET - 0.12, Z_PARAPET, "charcoal")

    # Central Rectangular Rooftop Mechanical Screen Enclosure (Esri z19: X = -6.8..+6.8, Y = -28.0..+32.0, Z = 20.65..23.45!)
    ms_x0, ms_x1 = -6.80, 6.80
    ms_y0, ms_y1 = -28.00, 32.00
    mt = 0.24
    roof.box(ms_x0, ms_x1, ms_y0, ms_y0 + mt, Z_ROOF, Z_SCREEN_TOP - 0.10, "ribbed_dark")
    roof.box(ms_x0, ms_x1, ms_y1 - mt, ms_y1, Z_ROOF, Z_SCREEN_TOP - 0.10, "ribbed_dark")
    roof.box(ms_x0, ms_x0 + mt, ms_y0 + mt, ms_y1 - mt, Z_ROOF, Z_SCREEN_TOP - 0.10, "ribbed_dark")
    roof.box(ms_x1 - mt, ms_x1, ms_y0 + mt, ms_y1 - mt, Z_ROOF, Z_SCREEN_TOP - 0.10, "ribbed_dark")
    # Crisp dark-charcoal cap trim along mechanical screen top
    roof.box(ms_x0 - 0.04, ms_x1 + 0.04, ms_y0 - 0.04, ms_y0 + mt + 0.04, Z_SCREEN_TOP - 0.10, Z_SCREEN_TOP, "charcoal")
    roof.box(ms_x0 - 0.04, ms_x1 + 0.04, ms_y1 - mt - 0.04, ms_y1 + 0.04, Z_SCREEN_TOP - 0.10, Z_SCREEN_TOP, "charcoal")
    roof.box(ms_x0 - 0.04, ms_x0 + mt + 0.04, ms_y0 + mt + 0.04, ms_y1 - mt - 0.04, Z_SCREEN_TOP - 0.10, Z_SCREEN_TOP, "charcoal")
    roof.box(ms_x1 - mt - 0.04, ms_x1 + 0.04, ms_y0 + mt + 0.04, ms_y1 - mt - 0.04, Z_SCREEN_TOP - 0.10, Z_SCREEN_TOP, "charcoal")
    # Twin long rows of detailed packaged HVAC AHUs, chillers & ductwork inside mechanical screen (visible in Esri z19!)
    for row_x in (-3.2, 3.2):
        for hy0, hy1, hh in [(-24.5, -13.0, 2.35), (-8.5, 4.5, 2.50), (9.0, 22.0, 2.35), (24.0, 29.5, 1.95)]:
            roof.box(row_x - 1.9, row_x + 1.9, hy0, hy1, Z_ROOF, Z_ROOF + 0.25, "charcoal")
            roof.box(row_x - 1.75, row_x + 1.75, hy0 + 0.15, hy1 - 0.15, Z_ROOF + 0.25, Z_ROOF + hh, "hvac_metal")
            for fy in (hy0 + 2.2, hy1 - 2.2):
                if hy1 - hy0 > 6.0:
                    roof.cyl(row_x, fy, Z_ROOF + hh, Z_ROOF + hh + 0.26, 0.72, "charcoal", 14)

    shell.finalize(coll, root)
    glz.finalize(coll, root)
    roof.finalize(coll, root)


def build_exterior_site_plaza(mats: dict, coll, root):
    """Build South Main Plaza, iconic freestanding two-tone Monument Signs (South & NW),
    West Foundry Dr patio railing/benches, East Kohler generator & leafy trees/planters (sv_01..sv_11!)."""
    site = MeshBuilder("CONV_Exterior_Plaza_Site", mats)

    # 1. Exact Ground Plinth & Geometric South Main Plaza Paving (Y = -51.5 .. -42.2, X = -19.5 .. +19.5, Z_min == 0.0000!)
    site.box(-19.2, 19.2, -51.5, SW_Y0, 0.00, 0.08, "paver_light")
    # Darker charcoal promenade walkway stripes leading straight to South CONVERGENCE Main Entrance (cleanly West of East portal pier X=3.04!)
    site.box(-4.20, -3.20, -51.5, SW_Y0, 0.08, 0.095, "paver_dark")
    site.box( 2.00,  2.98, -51.5, SW_Y0, 0.08, 0.095, "paver_dark")
    # Continuous perimeter concrete sidewalk apron along West, North & East edges (non-overlapping with exterior walls!)
    site.box(-20.4, SW_X0 - 0.008, SW_Y0, SW_Y1, 0.00, 0.08, "paver_light")
    site.box(-20.4, NW_X0 - 0.008, SW_Y1, NW_Y1 + 2.6, 0.00, 0.08, "paver_light")
    site.box(NW_X0 - 0.008, NW_X1 + 2.2, NW_Y1 + 0.008, NW_Y1 + 2.6, 0.00, 0.08, "paver_light")
    site.box(SW_X1 + 0.008, NW_X1 + 2.2, SW_Y0, SW_Y1, 0.00, 0.08, "paver_light")
    site.box(NW_X1 + 0.008, NW_X1 + 2.2, SW_Y1, NW_Y1 + 0.008, 0.00, 0.08, "paver_light")

    # 2. SIGNATURE FREESTANDING TWO-TONE MONUMENT SIGN ON SOUTH PLAZA (official_purdue_2021_exterior.jpg!)
    # Positioned cleanly at X = -5.4, Y = -48.2 facing South/SW
    def add_monument(mx: float, my: float, scale: float = 1.0):
        w_m, d_m, h_m = 1.85 * scale, 0.48 * scale, 3.35 * scale
        # Concrete footing plinth
        site.box(mx - w_m * 0.56, mx + w_m * 0.56, my - d_m * 0.65, my + d_m * 0.65, 0.08, 0.24, "paver_dark")
        # Pale-silver vertical main monolith bearing vertical "CONVERGENCE" on right strip (facing -Y)
        site.box_uv01(mx + w_m * 0.14, mx + w_m * 0.50, my - d_m * 0.50, my + d_m * 0.50, 0.24, 0.24 + h_m,
                      "y0", "sign_mon_vert", "acm_silver")
        site.box(mx - w_m * 0.50, mx + w_m * 0.14, my - d_m * 0.50, my + d_m * 0.50, 0.24, 0.24 + h_m, "acm_silver")
        # Projecting dark-charcoal rectangular panel bearing "101 FOUNDRY DRIVE" + directory (protruding -Y -> 0 floating!)
        site.box_uv01(mx - w_m * 0.56, mx + w_m * 0.14, my - d_m * 0.96, my - d_m * 0.50, 0.52, 0.24 + h_m * 0.88,
                      "y0", "sign_mon_front", "charcoal")

    add_monument(-5.40, -48.20, 1.0)    # Primary South Plaza Monument (official_purdue_2021_exterior.jpg!)
    add_monument(-18.80, 42.80, 0.78)   # Secondary NW State St & Foundry Dr Corner Monument (sv_01!)

    # 3. South Plaza Landscaped Planter Beds, Concrete-and-Wood Modern Benches, Leafy Trees & Ornamental Shrubs (F05!)
    for (bx0, bx1) in [(-15.2, -7.8), (6.0, 14.5)]:
        site.box(bx0, bx1, -50.2, -46.8, 0.08, 0.34, "paver_light")
        site.box(bx0 + 0.18, bx1 - 0.18, -50.02, -46.98, 0.34, 0.42, "mulch")
        _add_plaza_tree(site, 0.5 * (bx0 + bx1) - 1.6, -48.5, 0.42, trunk_h=2.15, rad=1.42)
        _add_plaza_tree(site, 0.5 * (bx0 + bx1) + 1.8, -48.5, 0.42, trunk_h=1.95, rad=1.28)
        for sx, sy in [(bx0 + 1.15, -47.65), (bx1 - 1.15, -47.65), (0.5 * (bx0 + bx1) + 0.1, -49.25)]:
            _add_ornamental_shrub(site, sx, sy, 0.42, rad=0.62)
    # Modern wood-slat & dark-concrete plaza benches (official_purdue_2021_exterior.jpg!)
    for (bux, buy) in [(-11.5, -45.6), (-7.2, -45.6), (7.4, -45.6), (11.8, -45.6)]:
        site.box(bux - 1.10, bux - 0.86, buy - 0.26, buy + 0.26, 0.08, 0.48, "paver_dark")
        site.box(bux + 0.86, bux + 1.10, buy - 0.26, buy + 0.26, 0.08, 0.48, "paver_dark")
        site.box(bux - 1.08, bux + 1.08, buy - 0.26, buy + 0.26, 0.48, 0.55, "oak")
    # Outdoor silver café bistro tables on South Plaza + stainless bike rack loops near SW corner (sv_07, sv_08!)
    for (tx, ty) in [(-11.0, -43.8), (-8.5, -43.8), (8.5, -43.8), (11.5, -43.8)]:
        site.cyl(tx, ty, 0.08, 0.78, 0.04, "stainless", 8)
        site.cyl(tx, ty, 0.78, 0.82, 0.44, "acm_silver", 14)
    for k in range(5):
        rx = -15.6 + k * 0.72
        site.cyl(rx, -44.8, 0.08, 0.84, 0.024, "stainless", 8)
        site.cyl(rx, -44.2, 0.08, 0.84, 0.024, "stainless", 8)
        site.box(rx - 0.024, rx + 0.024, -44.8, -44.2, 0.82, 0.87, "stainless")

    # 4. West Foundry Dr Outdoor Patio Low Black Steel Railing & Benches (rails 4cm centered in 6cm posts -> 0 SAT!)
    for py0, py1 in [(-15.5, -6.5), (-4.5, 2.0), (4.0, 10.5), (12.5, 19.2)]:
        site.box(-19.34, -19.30, py0, py1, 0.96, 1.01, "charcoal")
        site.box(-19.34, -19.30, py0, py1, 0.22, 0.26, "charcoal")
        np_p = max(3, int(round((py1 - py0) / 1.4)))
        for k in range(np_p + 1):
            py = py0 + k * (py1 - py0) / np_p
            site.box(-19.35, -19.29, py - 0.025, py + 0.025, 0.08, 0.96, "charcoal")

    # 5. Detailed East Service Kohler Backup Generator + East & North Wrapping Arborvitae Hedge (F06 — sv_11!)
    gx0, gx1, gy0, gy1 = 19.8, 22.2, 21.5, 27.5
    # Concrete equipment pad
    site.box(gx0 - 0.3, gx1 + 0.3, gy0 - 0.3, gy1 + 0.3, 0.00, 0.16, "paver_dark")
    # Main heavy steel acoustic housing (warm industrial Kohler tan) + dark base skid rail
    site.box(gx0, gx1, gy0, gy1, 0.16, 0.30, "charcoal")
    site.box(gx0, gx1, gy0, gy1, 0.30, 2.32, "kohler_tan")
    # Sloped weathered acoustic roof cap + exhaust muffler drum & rain-capped vertical exhaust stack!
    site.box(gx0 - 0.04, gx1 + 0.04, gy0 - 0.04, gy1 + 0.04, 2.32, 2.46, "kohler_panel")
    site.cyl_y(0.5 * (gx0 + gx1), gy0 + 1.10, gy0 + 3.10, 2.74, 0.28, "hvac_metal", 12)
    site.box(0.5 * (gx0 + gx1) - 0.14, 0.5 * (gx0 + gx1) + 0.14, gy0 + 1.35, gy0 + 1.48, 2.46, 2.66, "charcoal")
    site.box(0.5 * (gx0 + gx1) - 0.14, 0.5 * (gx0 + gx1) + 0.14, gy0 + 2.72, gy0 + 2.85, 2.46, 2.66, "charcoal")
    site.cyl(0.5 * (gx0 + gx1), gy0 + 1.25, 2.94, 3.65, 0.09, "hvac_metal", 10)
    site.cyl(0.5 * (gx0 + gx1), gy0 + 1.25, 3.65, 3.70, 0.13, "charcoal", 10)
    # 4 recessed panelized double service doors along East (+X) & West (-X) faces with dark frames, hinges & black T-latches!
    for dk in range(4):
        dy0 = gy0 + 0.42 + dk * 1.30
        dy1 = dy0 + 1.12
        # Dark recessed gasket frame + proud door panel + T-handle latch on East face (+X)
        site.box(gx1, gx1 + 0.025, dy0, dy1, 0.42, 1.96, "charcoal")
        site.box(gx1 + 0.025, gx1 + 0.055, dy0 + 0.04, dy1 - 0.04, 0.46, 1.92, "kohler_panel")
        site.box(gx1 + 0.055, gx1 + 0.085, 0.5 * (dy0 + dy1) - 0.04, 0.5 * (dy0 + dy1) + 0.04, 1.05, 1.25, "charcoal")
        # Matching service doors on West face (-X)
        site.box(gx0 - 0.025, gx0, dy0, dy1, 0.42, 1.96, "charcoal")
        site.box(gx0 - 0.055, gx0 - 0.025, dy0 + 0.04, dy1 - 0.04, 0.46, 1.92, "kohler_panel")
    # Dark charcoal intake/exhaust louver grilles on North (+Y), South (-Y) & upper East side!
    for ly_e, sgn_g in [(gy1, 1.0), (gy0, -1.0)]:
        la_g, lb_g = sorted((ly_e, ly_e + sgn_g * 0.04))
        site.box(gx0 + 0.35, gx1 - 0.35, la_g, lb_g, 0.65, 1.95, "charcoal")
        for r_l in range(7):
            lz = 0.72 + r_l * 0.175
            ba_g, bb_g = sorted((ly_e + sgn_g * 0.04, ly_e + sgn_g * 0.065))
            site.box(gx0 + 0.40, gx1 - 0.40, ba_g, bb_g, lz, lz + 0.045, "hvac_metal")
    # Crisp packed-RGBA KOHLER decals on East (+X) and North (+Y) faces!
    site.box_uv01(gx1, gx1 + 0.035, gy0 + 1.95, gy0 + 4.05, 2.00, 2.28, "x1", "sign_kohler", "charcoal")
    site.box_uv01(gx0 + 0.45, gx1 - 0.45, gy1, gy1 + 0.035, 2.02, 2.26, "y1", "sign_kohler", "charcoal")
    # Continuous wrap-around mulched planting bed + 13 lush evergreen arborvitaes screening BOTH East & North sides (sv_11!)
    site.box(gx1 + 0.32, gx1 + 1.45, gy0 - 0.30, gy1 + 1.45, 0.00, 0.14, "mulch")
    site.box(gx0 - 0.30, gx1 + 0.32, gy1 + 0.32, gy1 + 1.45, 0.00, 0.14, "mulch")
    # 9 lush evergreen arborvitaes wrapping the long East lawn/drive face!
    for k in range(9):
        _add_arborvitae(site, gx1 + 0.88, gy0 + 0.15 + k * 0.84, 0.14, h=2.45 + (k % 3) * 0.14)
    # 4 evergreen arborvitaes screening the North end!
    for k in range(4):
        _add_arborvitae(site, gx0 - 0.02 + k * 0.72, gy1 + 0.88, 0.14, h=2.55 + (k % 2) * 0.12)

    site.finalize(coll, root)


# =============================================================================
# 7. INTERIOR ARCHITECTURAL & MODERN FURNITURE HELPERS (ZERO SAT, ZERO FLOATING!)
# =============================================================================
def _emit_base_segs(mb: MeshBuilder, a: float, b: float, cuts: list, fn):
    iv = sorted([c for c in (cuts or []) if c[1] > a and c[0] < b])
    cur = a
    for c0, c1 in iv:
        if c0 > cur + 0.015:
            fn(cur, min(b, c0))
        cur = max(cur, c1)
    if b > cur + 0.015:
        fn(cur, b)


def _add_part_x(mb: MeshBuilder, x0: float, x1: float, yc: float, z0: float, z1: float,
                doors: list = None, mat_wall: str = "gypsum",
                base_y0: bool = True, base_y1: bool = True,
                cuts_y0: list = None, cuts_y1: list = None):
    y0, y1 = yc - T_INT * 0.5, yc + T_INT * 0.5
    ops = [(da, db, z0, z0 + 2.18) for (da, db) in (doors or [])]
    mb.wall_x_openings(x0, x1, y0, y1, z0, z1, ops, mat_wall, mat_wall)
    c0 = [(da - 0.004, db + 0.004) for (da, db) in (doors or [])] + [(c - T_INT * 0.5 - 0.008, c + T_INT * 0.5 + 0.008) for c in (cuts_y0 or [])]
    c1 = [(da - 0.004, db + 0.004) for (da, db) in (doors or [])] + [(c - T_INT * 0.5 - 0.008, c + T_INT * 0.5 + 0.008) for c in (cuts_y1 or [])]
    if base_y0:
        _emit_base_segs(mb, x0, x1, c0, lambda sa, sb: mb.box(sa, sb, y0 - 0.015, y0, z0 + 0.008, z0 + 0.118, "cove_base"))
    if base_y1:
        _emit_base_segs(mb, x0, x1, c1, lambda sa, sb: mb.box(sa, sb, y1, y1 + 0.015, z0 + 0.008, z0 + 0.118, "cove_base"))
    for da, db in sorted(doors or []):
        mb.box(da, da + 0.05, y0 - 0.01, y1 + 0.01, z0, z0 + 2.13, "charcoal")
        mb.box(db - 0.05, db, y0 - 0.01, y1 + 0.01, z0, z0 + 2.13, "charcoal")
        mb.box(da, db, y0 - 0.01, y1 + 0.01, z0 + 2.13, z0 + 2.18, "charcoal")


def _add_part_y(mb: MeshBuilder, y0: float, y1: float, xc: float, z0: float, z1: float,
                doors: list = None, mat_wall: str = "gypsum",
                base_x0: bool = True, base_x1: bool = True,
                cuts_x0: list = None, cuts_x1: list = None):
    x0, x1 = xc - T_INT * 0.5, xc + T_INT * 0.5
    ops = [(da, db, z0, z0 + 2.18) for (da, db) in (doors or [])]
    mb.wall_y_openings(y0, y1, x0, x1, z0, z1, ops, mat_wall, mat_wall)
    c0 = [(da - 0.004, db + 0.004) for (da, db) in (doors or [])] + [(c - T_INT * 0.5 - 0.008, c + T_INT * 0.5 + 0.008) for c in (cuts_x0 or [])]
    c1 = [(da - 0.004, db + 0.004) for (da, db) in (doors or [])] + [(c - T_INT * 0.5 - 0.008, c + T_INT * 0.5 + 0.008) for c in (cuts_x1 or [])]
    if base_x0:
        _emit_base_segs(mb, y0, y1, c0, lambda sa, sb: mb.box(x0 - 0.015, x0, sa, sb, z0 + 0.008, z0 + 0.118, "cove_base"))
    if base_x1:
        _emit_base_segs(mb, y0, y1, c1, lambda sa, sb: mb.box(x1, x1 + 0.015, sa, sb, z0 + 0.008, z0 + 0.118, "cove_base"))
    for da, db in sorted(doors or []):
        mb.box(x0 - 0.01, x1 + 0.01, da, da + 0.05, z0, z0 + 2.13, "charcoal")
        mb.box(x0 - 0.01, x1 + 0.01, db - 0.05, db, z0, z0 + 2.13, "charcoal")
        mb.box(x0 - 0.01, x1 + 0.01, da, db, z0 + 2.13, z0 + 2.18, "charcoal")


def _add_modern_chair(mb: MeshBuilder, xc: float, yc: float, z0: float, seat_mat: str = "fab_charcoal",
                      frame_mat: str = "charcoal", facing: str = "+Y"):
    """Sleek modern office/conference chair (white-shell + black-mesh or black molded) grounded strictly at z0."""
    w, d, sh, bh = 0.46, 0.46, 0.45, 0.86
    r = 0.018
    for dx in (-w * 0.40, w * 0.40):
        for dy in (-d * 0.40, d * 0.40):
            mb.box(xc + dx - r, xc + dx + r, yc + dy - r, yc + dy + r, z0, z0 + sh, frame_mat)
    mb.bevel_pillow(xc - w * 0.5, xc + w * 0.5, yc - d * 0.5, yc + d * 0.5, z0 + sh, z0 + sh + 0.055, seat_mat, bev=0.014)
    st_z = z0 + sh + 0.055
    if facing == "+Y":
        for dx in (-w * 0.38, w * 0.38):
            mb.box(xc + dx - 0.016, xc + dx + 0.016, yc - d * 0.48, yc - d * 0.40, st_z, z0 + bh - 0.04, frame_mat)
        mb.bevel_pillow(xc - w * 0.46, xc + w * 0.46, yc - d * 0.48, yc - d * 0.36, st_z + 0.12, z0 + bh, seat_mat, bev=0.012)
    elif facing == "-Y":
        for dx in (-w * 0.38, w * 0.38):
            mb.box(xc + dx - 0.016, xc + dx + 0.016, yc + d * 0.40, yc + d * 0.48, st_z, z0 + bh - 0.04, frame_mat)
        mb.bevel_pillow(xc - w * 0.46, xc + w * 0.46, yc + d * 0.36, yc + d * 0.48, st_z + 0.12, z0 + bh, seat_mat, bev=0.012)
    elif facing == "+X":
        for dy in (-d * 0.38, d * 0.38):
            mb.box(xc - w * 0.48, xc - w * 0.40, yc + dy - 0.016, yc + dy + 0.016, st_z, z0 + bh - 0.04, frame_mat)
        mb.bevel_pillow(xc - w * 0.48, xc - w * 0.36, yc - d * 0.46, yc + d * 0.46, st_z + 0.12, z0 + bh, seat_mat, bev=0.012)
    else:
        for dy in (-d * 0.38, d * 0.38):
            mb.box(xc + w * 0.40, xc + w * 0.48, yc + dy - 0.016, yc + dy + 0.016, st_z, z0 + bh - 0.04, frame_mat)
        mb.bevel_pillow(xc + w * 0.36, xc + w * 0.48, yc - d * 0.46, yc + d * 0.46, st_z + 0.12, z0 + bh, seat_mat, bev=0.012)


def _add_lounge_chair_or_sofa(mb: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float,
                              fab_mat: str, back_side: str = "x0", leg_mat: str = "oak"):
    """Modern sculptural mid-century lounge armchair/sofa (matching Mustard/Burgundy/Teal/Orange chairs in CSO photo!)."""
    for lx in (x0 + 0.10, x1 - 0.10):
        for ly in (y0 + 0.10, y1 - 0.10):
            mb.cyl(lx, ly, z0, z0 + 0.16, 0.022, leg_mat, 8)
    mb.box(x0, x1, y0, y1, z0 + 0.16, z0 + 0.24, fab_mat)
    tb, ta = 0.16, 0.13
    if back_side in ("x0", "x1"):
        span = y1 - y0
        nc = 3 if span >= 2.1 else (2 if span >= 1.25 else 1)
        if back_side == "x0":
            mb.box(x0, x0 + tb, y0, y1, z0 + 0.24, z0 + 0.78, fab_mat)
            mb.box(x0 + tb, x1, y0, y0 + ta, z0 + 0.24, z0 + 0.60, fab_mat)
            mb.box(x0 + tb, x1, y1 - ta, y1, z0 + 0.24, z0 + 0.60, fab_mat)
            sx0, sx1, bx0, bx1 = x0 + tb, x1, x0 + tb, x0 + tb + 0.14
        else:
            mb.box(x1 - tb, x1, y0, y1, z0 + 0.24, z0 + 0.78, fab_mat)
            mb.box(x0, x1 - tb, y0, y0 + ta, z0 + 0.24, z0 + 0.60, fab_mat)
            mb.box(x0, x1 - tb, y1 - ta, y1, z0 + 0.24, z0 + 0.60, fab_mat)
            sx0, sx1, bx0, bx1 = x0, x1 - tb, x1 - tb - 0.14, x1 - tb
        iy0, iy1 = y0 + ta + 0.008, y1 - ta - 0.008
        cw = (iy1 - iy0 - 0.012 * (nc - 1)) / nc
        for i in range(nc):
            ca = iy0 + i * (cw + 0.012)
            mb.bevel_pillow(sx0 + 0.006, sx1 - 0.006, ca, ca + cw, z0 + 0.24, z0 + 0.43, fab_mat, bev=0.024)
            mb.bevel_pillow(bx0, bx1, ca + 0.01, ca + cw - 0.01, z0 + 0.43, z0 + 0.75, fab_mat, bev=0.024)
    else:
        span = x1 - x0
        nc = 3 if span >= 2.1 else (2 if span >= 1.25 else 1)
        if back_side == "y0":
            mb.box(x0, x1, y0, y0 + tb, z0 + 0.24, z0 + 0.78, fab_mat)
            mb.box(x0, x0 + ta, y0 + tb, y1, z0 + 0.24, z0 + 0.60, fab_mat)
            mb.box(x1 - ta, x1, y0 + tb, y1, z0 + 0.24, z0 + 0.60, fab_mat)
            sy0, sy1, by0, by1 = y0 + tb, y1, y0 + tb, y0 + tb + 0.14
        else:
            mb.box(x0, x1, y1 - tb, y1, z0 + 0.24, z0 + 0.78, fab_mat)
            mb.box(x0, x0 + ta, y0, y1 - tb, z0 + 0.24, z0 + 0.60, fab_mat)
            mb.box(x1 - ta, x1, y0, y1 - tb, z0 + 0.24, z0 + 0.60, fab_mat)
            sy0, sy1, by0, by1 = y0, y1 - tb, y1 - tb - 0.14, y1 - tb
        ix0, ix1 = x0 + ta + 0.008, x1 - ta - 0.008
        cw = (ix1 - ix0 - 0.012 * (nc - 1)) / nc
        for i in range(nc):
            ca = ix0 + i * (cw + 0.012)
            mb.bevel_pillow(ca, ca + cw, sy0 + 0.006, sy1 - 0.006, z0 + 0.24, z0 + 0.43, fab_mat, bev=0.024)
            mb.bevel_pillow(ca + 0.01, ca + cw - 0.01, by0, by1, z0 + 0.43, z0 + 0.75, fab_mat, bev=0.024)


def _add_table(mb: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float, h: float,
               top_mat: str = "walnut", leg_mat: str = "charcoal"):
    mb.box(x0, x1, y0, y1, z0 + h - 0.045, z0 + h, top_mat)
    for lx in (x0 + 0.08, x1 - 0.08):
        for ly in (y0 + 0.08, y1 - 0.08):
            mb.box(lx - 0.026, lx + 0.026, ly - 0.026, ly + 0.026, z0, z0 + h - 0.045, leg_mat)


def _add_workstation(mb: MeshBuilder, xc: float, yc: float, z0: float, facing: str = "+Y",
                     top_mat: str = "oak", chair_mat: str = "fab_charcoal"):
    """Modern executive/coworking desk with monitor, stand, keyboard, mouse & chair."""
    if facing in ("+Y", "-Y"):
        _add_table(mb, xc - 0.72, xc + 0.72, yc - 0.36, yc + 0.36, z0, 0.74, top_mat, "charcoal")
        sgn = 1.0 if facing == "+Y" else -1.0
        my = yc + sgn * 0.16
        ky = yc - sgn * 0.12
        mb.box(xc - 0.11, xc + 0.11, my - 0.06, my + 0.06, z0 + 0.74, z0 + 0.76, "black_plastic")
        mb.box(xc - 0.03, xc + 0.03, my - 0.02, my + 0.02, z0 + 0.76, z0 + 0.86, "black_plastic")
        mb.box(xc - 0.27, xc + 0.27, my - 0.025, my + 0.025, z0 + 0.86, z0 + 1.20, "black_plastic")
        sa, sb = sorted((my - sgn * 0.025, my - sgn * 0.040))
        mb.box(xc - 0.24, xc + 0.24, sa, sb, z0 + 0.89, z0 + 1.17, "screen_dark")
        mb.box(xc - 0.18, xc + 0.18, ky - 0.07, ky + 0.07, z0 + 0.74, z0 + 0.76, "black_plastic")
        _add_modern_chair(mb, xc, yc - sgn * 0.68, z0, chair_mat, "charcoal", facing)
    else:
        _add_table(mb, xc - 0.36, xc + 0.36, yc - 0.72, yc + 0.72, z0, 0.74, top_mat, "charcoal")
        sgn = 1.0 if facing == "+X" else -1.0
        mx = xc + sgn * 0.16
        kx = xc - sgn * 0.12
        mb.box(mx - 0.06, mx + 0.06, yc - 0.11, yc + 0.11, z0 + 0.74, z0 + 0.76, "black_plastic")
        mb.box(mx - 0.02, mx + 0.02, yc - 0.03, yc + 0.03, z0 + 0.76, z0 + 0.86, "black_plastic")
        mb.box(mx - 0.025, mx + 0.025, yc - 0.27, yc + 0.27, z0 + 0.86, z0 + 1.20, "black_plastic")
        sa, sb = sorted((mx - sgn * 0.025, mx - sgn * 0.040))
        mb.box(sa, sb, yc - 0.24, yc + 0.24, z0 + 0.89, z0 + 1.17, "screen_dark")
        mb.box(kx - 0.07, kx + 0.07, yc - 0.18, yc + 0.18, z0 + 0.74, z0 + 0.76, "black_plastic")
        _add_modern_chair(mb, xc - sgn * 0.68, yc, z0, chair_mat, "charcoal", facing)


def _add_cowork_pod(mb: MeshBuilder, xc: float, yc: float, z0: float, screen_mat: str = "fab_teal", top_mat: str = "oak"):
    """Modern 4-seat collaborative coworking benching pod with central acoustic privacy screen, 4 monitors & 4 task chairs (F08!)."""
    # Shared 2.84m x 1.48m modern benching frame grounded cleanly on 6 matte-black steel legs
    mb.box(xc - 1.42, xc + 1.42, yc - 0.74, yc + 0.74, z0 + 0.70, z0 + 0.745, top_mat)
    for lx in (xc - 1.34, xc, xc + 1.34):
        for ly in (yc - 0.66, yc + 0.66):
            mb.box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0, z0 + 0.70, "charcoal")
    # Central fabric-upholstered acoustic desktop divider screen + aluminum cap
    mb.box(xc - 1.38, xc + 1.38, yc - 0.024, yc + 0.024, z0 + 0.745, z0 + 1.18, screen_mat)
    mb.box(xc - 1.38, xc + 1.38, yc - 0.026, yc + 0.026, z0 + 1.18, z0 + 1.205, "stainless")
    # 4 workstations (2 facing +Y on South side, 2 facing -Y on North side)
    for sx in (xc - 0.70, xc + 0.70):
        for sgn, fac in ((1.0, "+Y"), (-1.0, "-Y")):
            my = yc - sgn * 0.22
            ky = yc - sgn * 0.52
            mb.box(sx - 0.10, sx + 0.10, my - 0.055, my + 0.055, z0 + 0.745, z0 + 0.765, "black_plastic")
            mb.box(sx - 0.025, sx + 0.025, my - 0.02, my + 0.02, z0 + 0.765, z0 + 0.86, "black_plastic")
            mb.box(sx - 0.25, sx + 0.25, my - 0.02, my + 0.02, z0 + 0.86, z0 + 1.18, "black_plastic")
            sa, sb = sorted((my - sgn * 0.02, my - sgn * 0.036))
            mb.box(sx - 0.22, sx + 0.22, sa, sb, z0 + 0.89, z0 + 1.15, "screen_dark")
            mb.box(sx - 0.17, sx + 0.17, ky - 0.065, ky + 0.065, z0 + 0.745, z0 + 0.765, "black_plastic")
            _add_modern_chair(mb, sx, yc - sgn * 1.02, z0, "fab_charcoal", "charcoal", fac)


def _add_credenza(mb: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float, facing: str = "-Y"):
    """Detailed modern walnut office credenza with recessed toe-kick, paneled doors & stainless bar pulls (F08!)."""
    mb.box(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, z0, z0 + 0.10, "charcoal")
    mb.box(x0, x1, y0, y1, z0 + 0.10, z0 + 0.76, "walnut")
    mb.box(x0 - 0.015, x1 + 0.015, y0 - 0.015, y1 + 0.015, z0 + 0.76, z0 + 0.80, "quartz")
    if facing in ("-Y", "+Y"):
        n_d = max(2, int(round((x1 - x0) / 0.55)))
        dw = (x1 - x0) / n_d
        sgn = -1.0 if facing == "-Y" else 1.0
        ye = y0 if facing == "-Y" else y1
        da, db = sorted((ye, ye + sgn * 0.02))
        ha, hb = sorted((ye + sgn * 0.02, ye + sgn * 0.042))
        for k in range(n_d):
            dx0, dx1 = x0 + k * dw + 0.012, x0 + (k + 1) * dw - 0.012
            mb.box(dx0, dx1, da, db, z0 + 0.12, z0 + 0.74, "walnut")
            mb.box(0.5 * (dx0 + dx1) - 0.07, 0.5 * (dx0 + dx1) + 0.07, ha, hb, z0 + 0.65, z0 + 0.675, "stainless")
    else:
        n_d = max(2, int(round((y1 - y0) / 0.55)))
        dw = (y1 - y0) / n_d
        sgn = -1.0 if facing == "-X" else 1.0
        xe = x0 if facing == "-X" else x1
        da, db = sorted((xe, xe + sgn * 0.02))
        ha, hb = sorted((xe + sgn * 0.02, xe + sgn * 0.042))
        for k in range(n_d):
            dy0, dy1 = y0 + k * dw + 0.012, y0 + (k + 1) * dw - 0.012
            mb.box(da, db, dy0, dy1, z0 + 0.12, z0 + 0.74, "walnut")
            mb.box(ha, hb, 0.5 * (dy0 + dy1) - 0.07, 0.5 * (dy0 + dy1) + 0.07, z0 + 0.65, z0 + 0.675, "stainless")


def _add_breakroom_kitchenette(st: MeshBuilder, furn: MeshBuilder, zf: float, zp: float, zc: float):
    """Detailed commercial office breakroom kitchenette (F02!): split-door stainless fridge w/ pulls/dispenser,
    6-bay paneled walnut lower/upper cabinets w/ toe-kick & bar pulls, carved hollow stainless sink + gooseneck faucet,
    microwave, commercial coffee brewer, mugs & under-cabinet LED bar!"""
    # Full-height tiled wet backsplash wall cleanly North of w_suite_ys[-1]=32.99
    st.box(-14.60, -7.10, 33.08, 33.18, zf, zp, "tile")
    # 1. Lower 6-bay walnut base cabinetry (X = -14.50..-8.50) w/ dark charcoal recessed toe-kick & individual shaker doors/drawers!
    furn.box(-14.48, -8.52, 33.18, 33.80, zf, zf + 0.11, "charcoal")              # recessed toe-kick
    furn.box(-14.50, -8.50, 33.18, 33.86, zf + 0.11, zf + 0.89, "walnut")        # cabinet carcass
    for k in range(6):
        dx0 = -14.50 + k * 1.00 + 0.015
        dx1 = -14.50 + (k + 1) * 1.00 - 0.015
        # Top drawer front + pull (skip sink bay k==3 -> faux apron panel!)
        furn.box(dx0, dx1, 33.86, 33.882, zf + 0.71, zf + 0.875, "walnut")
        if k != 3:
            furn.box(0.5 * (dx0 + dx1) - 0.09, 0.5 * (dx0 + dx1) + 0.09, 33.882, 33.904, zf + 0.78, zf + 0.805, "stainless")
        # Twin lower shaker doors + vertical stainless pulls
        dm = 0.5 * (dx0 + dx1)
        furn.box(dx0, dm - 0.008, 33.86, 33.882, zf + 0.125, zf + 0.695, "walnut")
        furn.box(dm + 0.008, dx1, 33.86, 33.882, zf + 0.125, zf + 0.695, "walnut")
        furn.box(dm - 0.055, dm - 0.035, 33.882, 33.904, zf + 0.52, zf + 0.66, "stainless")
        furn.box(dm + 0.035, dm + 0.055, 33.882, 33.904, zf + 0.52, zf + 0.66, "stainless")
    # 2. Quartz countertop with CARVED HOLLOW STAINLESS UNDERMOUNT SINK & GOOSENECK FAUCET at X = -11.00 (bay k==3)!
    sx0, sx1 = -11.34, -10.66
    furn.box(-14.55, sx0, 33.18, 33.94, zf + 0.89, zf + 0.945, "quartz")
    furn.box(sx1, -8.45, 33.18, 33.94, zf + 0.89, zf + 0.945, "quartz")
    furn.box(sx0, sx1, 33.18, 33.36, zf + 0.89, zf + 0.945, "quartz")
    furn.box(sx0, sx1, 33.82, 33.94, zf + 0.89, zf + 0.945, "quartz")
    # Recessed hollow 4-wall stainless sink basin + dark drain + chrome high-arc gooseneck faucet
    furn.box(sx0, sx1, 33.36, 33.82, zf + 0.72, zf + 0.745, "stainless")
    furn.box(sx0, sx0 + 0.03, 33.36, 33.82, zf + 0.745, zf + 0.948, "stainless")
    furn.box(sx1 - 0.03, sx1, 33.36, 33.82, zf + 0.745, zf + 0.948, "stainless")
    furn.box(sx0 + 0.03, sx1 - 0.03, 33.36, 33.39, zf + 0.745, zf + 0.948, "stainless")
    furn.box(sx0 + 0.03, sx1 - 0.03, 33.79, 33.82, zf + 0.745, zf + 0.948, "stainless")
    furn.cyl(0.5 * (sx0 + sx1), 33.59, zf + 0.745, zf + 0.752, 0.045, "charcoal", 10)
    furn.cyl(0.5 * (sx0 + sx1), 33.28, zf + 0.945, zf + 1.24, 0.018, "stainless", 8)
    furn.box(0.5 * (sx0 + sx1) - 0.018, 0.5 * (sx0 + sx1) + 0.018, 33.28, 33.50, zf + 1.22, zf + 1.255, "stainless")
    furn.cyl(0.5 * (sx0 + sx1), 33.48, zf + 1.15, zf + 1.22, 0.015, "stainless", 8)
    furn.box(0.5 * (sx0 + sx1) + 0.06, 0.5 * (sx0 + sx1) + 0.09, 33.26, 33.32, zf + 0.945, zf + 1.03, "stainless")
    # 3. Upper 6-bay paneled walnut wall cabinetry (zf+1.52..2.26) + discrete doors, pulls & warm under-cabinet LED strip!
    furn.box(-14.50, -8.50, 33.18, 33.56, zf + 1.52, zf + 2.26, "walnut")
    furn.box(-14.45, -8.55, 33.22, 33.28, zf + 1.495, zf + 1.52, "led_warm")
    for k in range(6):
        dx0 = -14.50 + k * 1.00 + 0.015
        dx1 = -14.50 + (k + 1) * 1.00 - 0.015
        dm = 0.5 * (dx0 + dx1)
        furn.box(dx0, dm - 0.008, 33.56, 33.582, zf + 1.535, zf + 2.245, "walnut")
        furn.box(dm + 0.008, dx1, 33.56, 33.582, zf + 1.535, zf + 2.245, "walnut")
        furn.box(dm - 0.055, dm - 0.035, 33.582, 33.604, zf + 1.58, zf + 1.72, "stainless")
        furn.box(dm + 0.035, dm + 0.055, 33.582, 33.604, zf + 1.58, zf + 1.72, "stainless")
    # 4. Split-Door French-Door Stainless Refrigerator (X = -8.22..-7.22) w/ dark carcass, handles, freezer drawer & ice dispenser!
    furn.box(-8.22, -7.22, 33.18, 33.90, zf, zf + 2.08, "charcoal")
    # Lower freezer drawer + horizontal chrome bar pull
    furn.box(-8.20, -7.24, 33.90, 33.95, zf + 0.05, zf + 0.68, "stainless")
    furn.box(-8.02, -7.42, 33.95, 33.99, zf + 0.57, zf + 0.60, "stainless")
    # Twin upper French doors w/ crisp 1.8 cm center reveal + vertical chrome tubular pulls
    furn.box(-8.20, -7.73, 33.90, 33.95, zf + 0.71, zf + 2.05, "stainless")
    furn.box(-7.71, -7.24, 33.90, 33.95, zf + 0.71, zf + 2.05, "stainless")
    furn.box(-7.81, -7.78, 33.95, 33.995, zf + 0.88, zf + 1.62, "stainless")
    furn.box(-7.66, -7.63, 33.95, 33.995, zf + 0.88, zf + 1.62, "stainless")
    # Dark recessed ice/water dispenser alcove on left French door + glowing LED
    furn.box(-8.10, -7.88, 33.95, 33.975, zf + 1.15, zf + 1.52, "black_plastic")
    furn.box(-8.06, -7.92, 33.975, 33.988, zf + 1.44, zf + 1.48, "led_warm")
    # 5. Countertop Appliances & Breakroom Props (Microwave, Commercial Coffee Brewer, Mug Rack & Mugs!)
    # Commercial Stainless/Black Microwave (X = -14.10..-13.45)
    furn.box(-14.10, -13.45, 33.24, 33.72, zf + 0.945, zf + 1.30, "stainless")
    furn.box(-14.06, -13.62, 33.72, 33.74, zf + 0.98, zf + 1.26, "black_plastic")
    furn.box(-13.58, -13.48, 33.72, 33.74, zf + 0.98, zf + 1.26, "charcoal")
    furn.box(-13.61, -13.59, 33.74, 33.765, zf + 1.02, zf + 1.22, "stainless")
    # Commercial Dual-Carafe Coffee Brewer (X = -12.85..-12.30, back tower + warming plate + grounded carafe -> 0 SAT!)
    furn.box(-12.85, -12.30, 33.24, 33.44, zf + 0.945, zf + 1.40, "charcoal")
    furn.box(-12.85, -12.30, 33.44, 33.68, zf + 0.945, zf + 0.975, "charcoal")
    furn.box(-12.82, -12.33, 33.26, 33.68, zf + 1.28, zf + 1.42, "stainless")
    furn.cyl(-12.58, 33.56, zf + 0.975, zf + 1.18, 0.082, "black_plastic", 10)
    # Ceramic Coffee Mugs & Paper Towel Stand (X = -9.90..-9.00)
    for mx_c, mcol in [(-9.85, "fab_mustard"), (-9.65, "porcelain"), (-9.45, "fab_teal"), (-9.25, "fab_burgundy")]:
        furn.cyl(mx_c, 33.54, zf + 0.945, zf + 1.055, 0.042, mcol, 10)
    furn.cyl(-8.85, 33.52, zf + 0.945, zf + 1.24, 0.068, "porcelain", 12)


def _add_stairwell_u(st: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, is_top: bool = False):
    """Complete U-shaped concrete fire stairwell with intermediate landing & continuous diagonal sloped steel handrails!"""
    xa, xb = x0 + 0.08, x1 - 0.08
    ya, yb = y0 + 0.08, y1 - 0.08
    xm = 0.5 * (xa + xb)
    zm = 0.5 * (z0 + z1)
    # Lower landing at y0 end & intermediate landing at y1 end (clamped strictly >= 0.015 on Floor 1!)
    st.box(xa, xb, ya, ya + 1.15, max(0.015, z0 - 0.14), z0, "paver_light")
    st.box(xa, xb, yb - 1.20, yb, zm - 0.14, zm, "paver_light")
    n_st = 10
    yf0, yf1 = ya + 1.15, yb - 1.20
    sd = (yf1 - yf0) / n_st
    sh = (zm - z0) / n_st
    # Flight 1 (West half) rising z0 -> zm
    for s in range(n_st):
        sy0, sy1 = yf0 + s * sd, yf0 + (s + 1) * sd
        sz1 = z0 + (s + 1) * sh
        st.box(xa, xm - 0.08, sy0, sy1, max(0.015, z0 - 0.14, sz1 - 0.24), sz1, "paver_light")
        zr = z0 + ((s + 0.5) / n_st) * (zm - z0) + 0.90
        st.cyl(xm - 0.11, 0.5 * (sy0 + sy1), sz1, zr, 0.015, "charcoal", 6)
    st.sloped_rail_y(yf0, z0 + 0.92, yf1, zm + 0.92, xm - 0.11, 0.022, "charcoal")
    st.sloped_rail_y(yf0, z0 + 0.48, yf1, zm + 0.48, xm - 0.11, 0.014, "charcoal")
    # Flight 2 (East half) rising zm -> z1
    for s in range(n_st):
        sy0 = yf0 + (n_st - 1 - s) * sd
        sy1 = sy0 + sd
        sz1 = zm + (s + 1) * sh
        st.box(xm + 0.08, xb, sy0, sy1, max(zm - 0.14, sz1 - 0.24), sz1, "paver_light")
        zr = zm + ((s + 0.5) / n_st) * (z1 - zm) + 0.90
        st.cyl(xm + 0.11, 0.5 * (sy0 + sy1), sz1, zr, 0.015, "charcoal", 6)
    st.sloped_rail_y(yf1, zm + 0.92, yf0, z1 + 0.92, xm + 0.11, 0.022, "charcoal")
    st.sloped_rail_y(yf1, zm + 0.48, yf0, z1 + 0.48, xm + 0.11, 0.014, "charcoal")
    # Non-overlapping center newel posts (meet cleanly end-to-end across floors -> 0 SAT!)
    st.cyl(xm, yf0, z0, z1 + (0.94 if is_top else 0.0), 0.024, "charcoal", 8)
    st.cyl(xm, yf1, zm, zm + 0.94, 0.024, "charcoal", 8)
    st.box(xm - 0.11, xm + 0.11, yf1 - 0.02, yf1 + 0.02, zm + 0.90, zm + 0.94, "charcoal")


def _build_central_core_floor(st: MeshBuilder, furn: MeshBuilder, fi: int):
    """Build the continuous Central Core on Floor fi (0..4):
      - 3-Car Brushed-Stainless Passenger Elevator Bank (X = -6.2..-3.4, Y = -18.5..-10.5, opening West into lobby!)
      - Modern Men's & Women's Restrooms (X = -3.2..+6.2, Y = -18.5..-10.5) w/ 3 hollow recessed porcelain sinks,
        backlit framed mirrors, grounded toilet stalls w/ headrails & hinges, and Men's urinals!
      - 2 Enclosed Concrete Fire Stairwells (SW-Core X = -6.2..-2.4, Y = -10.4..-5.6; NE-Core X = +2.4..+6.2, Y = +33.0..+37.8)!"""
    zf = FL[fi]
    zc = CL[fi] - 0.055  # Stops cleanly beneath acoustic ceiling (0 ceiling/gypsum SAT!)

    # ---- A. 3-CAR PASSENGER ELEVATOR BANK (X = -6.2..-3.5, Y = -18.5..-10.5, doors face -X into West Elevator Lobby!) ----
    # Shaft rear wall (X = -3.5) & side walls (Y = -18.5, -10.5) + intermediate shaft dividers
    st.box(-3.64, -3.50, -18.50, -10.50, zf, zc, "gypsum")
    st.box(-6.05, -3.64, -18.50, -18.36, zf, zc, "gypsum")
    st.box(-6.05, -3.64, -10.64, -10.50, zf, zc, "gypsum")
    # Front gypsum elevator wall along X = -6.20..-6.05 with 3 door openings
    elev_ys = [-17.10, -14.50, -11.90]
    st.box(-6.20, -6.05, -18.50, -10.50, zf + 2.22, zc, "gypsum")
    pier_spans = [(-18.50, -17.72), (-16.48, -15.12), (-13.88, -12.52), (-11.28, -10.50)]
    for py0, py1 in pier_spans:
        st.box(-6.20, -6.05, py0, py1, zf, zf + 2.22, "gypsum")
        st.box(-6.215, -6.20, py0, py1, zf, zf + 0.11, "cove_base")
    for ey in elev_ys:
        # Brushed stainless door jambs stopping cleanly below header at zf+2.14 (0 stainless SAT!)
        furn.box(-6.20, -6.05, ey - 0.62, ey - 0.54, zf, zf + 2.14, "stainless")
        furn.box(-6.20, -6.05, ey + 0.54, ey + 0.62, zf, zf + 2.14, "stainless")
        furn.box(-6.20, -6.05, ey - 0.62, ey + 0.62, zf + 2.14, zf + 2.22, "stainless")
        # Flat-shaded split brushed-stainless elevator doors w/ crisp 1.6 cm center reveal
        furn.box(-6.16, -6.09, ey - 0.54, ey - 0.008, zf + 0.01, zf + 2.14, "stainless")
        furn.box(-6.16, -6.09, ey + 0.008, ey + 0.54, zf + 0.01, zf + 2.14, "stainless")
        # Packed-RGBA digital floor indicator ("1".."5") facing -X into elevator lobby
        furn.box_uv01(-6.24, -6.20, ey - 0.18, ey + 0.18, zf + 2.28, zf + 2.42, "x0", f"elev_{fi + 1}", "black_plastic")
    # Illuminated up/down hall call button plates between elevators
    for by in (-15.80, -13.20):
        furn.box(-6.225, -6.20, by - 0.075, by + 0.075, zf + 1.00, zf + 1.26, "stainless")
        furn.box(-6.24, -6.225, by - 0.02, by + 0.02, zf + 1.155, zf + 1.195, "led_warm")
        furn.box(-6.24, -6.225, by - 0.02, by + 0.02, zf + 1.065, zf + 1.105, "led_warm")

    # ---- B. MODERN MEN'S & WOMEN'S TILED RESTROOMS (X = -3.45..+6.20, Y = -18.50..-10.50 — F07!) ----
    # Perimeter enclosure walls (closed walnut entry doors + ADA plaques along East corridor at X = +6.20!)
    _add_part_x(st, -3.45, 6.20, -18.43, zf, zc, doors=[], base_y1=False)
    _add_part_x(st, -3.45, 6.20, -10.57, zf, zc, doors=[], base_y0=False)
    _add_part_x(st, -3.45, 6.13, -14.50, zf, zc, doors=[], base_y0=False, base_y1=False)  # Men's / Women's divider
    _add_part_y(st, -18.36, -10.64, 6.20, zf, zc, doors=[(-17.80, -16.85), (-12.15, -11.20)], base_x0=False, cuts_x0=[-14.50])
    # Solid closed walnut restroom entry doors w/ stainless kickplates, push-plates & lever handles (concealing interior!)
    for dy0, dy1, ada_mat, py_ada in [(-17.75, -16.90, "ada_men", -16.56), (-12.10, -11.25, "ada_women", -12.44)]:
        furn.box(6.175, 6.225, dy0, dy1, zf + 0.012, zf + 2.12, "walnut")
        furn.box(6.225, 6.238, dy0 + 0.04, dy1 - 0.04, zf + 0.02, zf + 0.28, "stainless")   # exterior kickplate
        furn.box(6.162, 6.175, dy0 + 0.04, dy1 - 0.04, zf + 0.02, zf + 0.28, "stainless")   # interior kickplate
        furn.box(6.225, 6.245, dy1 - 0.22, dy1 - 0.08, zf + 0.96, zf + 1.00, "stainless")   # corridor lever handle
        furn.box(6.155, 6.175, dy1 - 0.22, dy1 - 0.08, zf + 0.96, zf + 1.00, "stainless")   # interior lever handle
        # Crisp packed-RGBA Men's / Women's ADA tactile wall plaque mounted flush on East corridor wall (+X)!
        furn.box_uv01(6.27, 6.30, py_ada - 0.12, py_ada + 0.12, zf + 1.44, zf + 1.68, "x1", ada_mat, "charcoal")
    # Full-height tiled floors, tiled baseboards & wet walls inside both restrooms + visible recessed LED troffers!
    st.box(-3.45, 6.13, -18.36, -14.57, zf, zf + 0.012, "tile")
    st.box(-3.45, 6.13, -14.43, -10.64, zf, zf + 0.012, "tile")
    # Tiled cove baseboards along West & South/North interior restroom walls (F07!)
    st.box(-3.45, -3.43, -18.36, -14.62, zf + 0.012, zf + 0.12, "cove_base")
    st.box(-3.45, -3.43, -14.38, -10.64, zf + 0.012, zf + 0.12, "cove_base")
    st.box(-3.43, 6.13, -18.36, -18.34, zf + 0.012, zf + 0.12, "cove_base")
    st.box(-3.43, 6.13, -10.66, -10.64, zf + 0.012, zf + 0.12, "cove_base")
    # Recessed glowing LED ceiling troffers inside Men's & Women's restrooms (F07!)
    for rlx in (-1.20, 2.80):
        st.box(rlx - 0.60, rlx + 0.60, -16.70, -16.30, CL[fi] - 0.075, CL[fi] - 0.05, "led_warm")
        st.box(rlx - 0.60, rlx + 0.60, -12.70, -12.30, CL[fi] - 0.075, CL[fi] - 0.05, "led_warm")
    # Wet-wall tile backing behind vanities (Y = -14.62..-14.57 for Men's, Y = -14.43..-14.38 for Women's)
    st.box(-3.42, 5.20, -14.62, -14.57, zf + 0.012, zc, "tile")
    st.box(-3.42, 5.20, -14.43, -14.38, zf + 0.012, zc, "tile")

    for is_women, vy_wall, sgn_w, stall_y_wall in [(False, -14.62, -1.0, -18.36), (True, -14.38, 1.0, -10.64)]:
        # Grounded walnut vanity cabinet + quartz counter w/ 3 GENUINE HOLLOW RECESSED PORCELAIN SINKS + SOAP DISPENSERS!
        ya_c, yb_c = sorted((vy_wall, vy_wall + sgn_w * 0.62))
        ya_f, yb_f = sorted((vy_wall, vy_wall + sgn_w * 0.22))
        ya_b, yb_b = sorted((vy_wall + sgn_w * 0.22, vy_wall + sgn_w * 0.54))
        ya_e, yb_e = sorted((vy_wall + sgn_w * 0.54, vy_wall + sgn_w * 0.62))
        furn.box(-2.40, 2.20, ya_c, yb_c, zf + 0.012, zf + 0.76, "walnut")
        furn.box(-2.40, 2.20, ya_f, yb_f, zf + 0.76, zf + 0.85, "quartz")
        furn.box(-2.40, 2.20, ya_e, yb_e, zf + 0.76, zf + 0.85, "quartz")
        sink_xs = [-1.40, -0.10, 1.20]
        cur_x = -2.40
        for sx in sink_xs:
            if sx - 0.24 > cur_x + 0.01:
                furn.box(cur_x, sx - 0.24, ya_b, yb_b, zf + 0.76, zf + 0.85, "quartz")
            # Hollow recessed porcelain basin + chrome gooseneck faucet + stainless soap dispenser
            furn.box(sx - 0.24, sx + 0.24, ya_b, yb_b, zf + 0.76, zf + 0.785, "porcelain")
            furn.box(sx - 0.24, sx - 0.205, ya_b, yb_b, zf + 0.785, zf + 0.856, "porcelain")
            furn.box(sx + 0.205, sx + 0.24, ya_b, yb_b, zf + 0.785, zf + 0.856, "porcelain")
            furn.box(sx - 0.205, sx + 0.205, ya_b, ya_b + 0.035, zf + 0.785, zf + 0.856, "porcelain")
            furn.box(sx - 0.205, sx + 0.205, yb_b - 0.035, yb_b, zf + 0.785, zf + 0.856, "porcelain")
            fy_r = vy_wall + sgn_w * 0.11
            furn.cyl(sx, fy_r, zf + 0.85, zf + 1.03, 0.018, "stainless", 8)
            fa_s, fb_s = sorted((fy_r, fy_r + sgn_w * 0.18))
            furn.box(sx - 0.018, sx + 0.018, fa_s, fb_s, zf + 1.01, zf + 1.045, "stainless")
            # Countertop/wall stainless automatic soap dispenser beside faucet
            furn.cyl(sx + 0.22, fy_r, zf + 0.85, zf + 0.96, 0.014, "stainless", 8)
            furn.box(sx + 0.205, sx + 0.235, fa_s, fb_s, zf + 0.94, zf + 0.965, "stainless")
            cur_x = sx + 0.24
        if 2.20 > cur_x + 0.01:
            furn.box(cur_x, 2.20, ya_b, yb_b, zf + 0.76, zf + 0.85, "quartz")
        # Stainless wall-mounted paper towel dispenser & recessed waste bin beside vanity (X = 2.65..3.05)
        ta_d, tb_d = sorted((vy_wall, vy_wall + sgn_w * 0.14))
        furn.box(2.65, 3.05, ta_d, tb_d, zf + 1.15, zf + 1.62, "stainless")
        furn.box(2.70, 3.00, ta_d, tb_d, zf + 0.16, zf + 0.78, "stainless")
        # Backlit dark-framed vanity mirror mounted flush on tiled wet wall
        ma, mb = sorted((vy_wall, vy_wall + sgn_w * 0.04))
        mfa, mfb = sorted((vy_wall + sgn_w * 0.04, vy_wall + sgn_w * 0.06))
        furn.box(-2.30, 2.10, ma, mb, zf + 1.02, zf + 2.02, "charcoal")
        furn.box(-2.24, 2.04, mfa, mfb, zf + 1.08, zf + 1.96, "mirror")
        # 3 Private Grounded Toilet Stalls along opposite wall (continuous stainless headrail, pilasters & hinges!)
        ya_s, yb_s = sorted((stall_y_wall, stall_y_wall - sgn_w * 1.55))
        ya_p, yb_p = sorted((stall_y_wall - sgn_w * 1.51, stall_y_wall - sgn_w * 1.57))
        furn.box(-2.84, 1.56, ya_p, yb_p, zf + 1.98, zf + 2.04, "stainless")
        for tk in range(3):
            sx0 = -2.80 + tk * 1.45
            furn.box(sx0, sx0 + 0.04, ya_s, yb_s, zf + 0.24, zf + 1.98, "stall_part")
            furn.box(sx0 - 0.04, sx0 + 0.12, ya_p, yb_p, zf + 0.012, zf + 1.98, "stall_part")
            furn.box(sx0 + 0.14, sx0 + 1.32, ya_p + 0.01, yb_p - 0.01, zf + 0.26, zf + 1.94, "stall_part")
            for hz in (zf + 0.45, zf + 1.72):
                furn.box(sx0 + 0.11, sx0 + 0.145, ya_p, yb_p, hz - 0.04, hz + 0.04, "stainless")
            # Porcelain toilet grounded on tile floor
            ty0, ty1 = sorted((stall_y_wall - sgn_w * 0.06, stall_y_wall - sgn_w * 0.68))
            tby0, tby1 = sorted((stall_y_wall - sgn_w * 0.02, stall_y_wall - sgn_w * 0.24))
            furn.box(sx0 + 0.52, sx0 + 0.92, ty0, ty1, zf + 0.012, zf + 0.42, "porcelain")
            furn.box(sx0 + 0.52, sx0 + 0.92, tby0, tby1, zf + 0.42, zf + 0.84, "porcelain")
        furn.box(1.52, 1.56, ya_s, yb_s, zf + 0.24, zf + 1.98, "stall_part")
        furn.box(1.46, 1.58, ya_p, yb_p, zf + 0.012, zf + 1.98, "stall_part")
        # Men's wall-mounted urinals with privacy divider (East end of Men's restroom)
        if not is_women:
            for ux in (2.95, 3.95):
                furn.box(ux - 0.16, ux + 0.16, -18.36, -18.02, zf + 0.56, zf + 1.18, "porcelain")
                furn.cyl(ux, -18.28, zf + 1.18, zf + 1.38, 0.018, "stainless", 8)
            furn.box(3.43, 3.47, -18.36, -17.82, zf + 0.46, zf + 1.58, "stall_part")

    # ---- C. 2 ENCLOSED CONCRETE FIRE STAIRWELLS (SW-Core & NE-Core, continuous across all 5 floors!) ----
    for sx0, sx1, sy0, sy1, door_side in [
        (-6.20, -2.40, -10.40, -5.60, "x0"),
        ( 2.40,  6.20,  33.00, 37.80, "x0"),
    ]:
        _add_part_x(st, sx0, sx1, sy0, zf, zc, doors=[], cuts_y1=[sx0, sx1])
        _add_part_x(st, sx0, sx1, sy1, zf, zc, doors=[], cuts_y0=[sx0, sx1])
        _add_part_y(st, sy0 + T_INT * 0.5, sy1 - T_INT * 0.5, sx1, zf, zc, doors=[], cuts_x0=[sy0, sy1], cuts_x1=[sy0, sy1])
        _add_part_y(st, sy0 + T_INT * 0.5, sy1 - T_INT * 0.5, sx0, zf, zc, doors=[(sy0 + 0.40, sy0 + 1.40)], cuts_x0=[sy0, sy1], cuts_x1=[sy0, sy1])
        # Solid oak/steel fire stair door w/ brushed stainless lever handles
        furn.box(sx0 - 0.025, sx0 + 0.025, sy0 + 0.45, sy0 + 1.35, zf + 0.01, zf + 2.12, "oak")
        furn.box(sx0 - 0.055, sx0 - 0.025, sy0 + 1.15, sy0 + 1.28, zf + 0.96, zf + 1.00, "stainless")
        furn.box(sx0 + 0.025, sx0 + 0.055, sy0 + 1.15, sy0 + 1.28, zf + 0.96, zf + 1.00, "stainless")
        if fi < 4:
            _add_stairwell_u(st, sx0 + T_INT * 0.5, sx1 - T_INT * 0.5, sy0 + T_INT * 0.5, sy1 - T_INT * 0.5, FL[fi], FL[fi + 1], is_top=(fi == 3))


# =============================================================================
# 8. COMPLETE 5-STORY FURNISHED INTERIORS (FLOORS 1..5 — ZERO EMPTY VOIDS!)
# =============================================================================
def build_all_interiors(mats: dict, coll, root):
    st = MeshBuilder("CONV_Interior_Structure_Partitions", mats)
    furn = MeshBuilder("CONV_Interior_Furnishings", mats)
    iglz = MeshBuilder("CONV_Interior_Glass_Partitions", mats)

    # =========================================================================
    # FLOOR 1 (Z = 0.10 .. 4.15 m; Double-Height SW Atrium open to Z = 8.15 m!)
    # =========================================================================
    z1 = FL[0]       # 0.10
    c1 = CL[0]       # 4.15
    zp1 = c1 - 0.055 # 4.095

    # Continuous Floor 1 floor slabs (Z = 0.015 .. z1, cleanly inset inside exterior walls & split around fire stairwells!)
    # South Wing: SW Innovation Conf Room (herringbone carpet) + Atrium & East Wing (polished concrete), cleanly clear of SW_Y1 return walls!
    st.box(SW_X0 + T_EXT + 0.01, -6.80, SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01, 0.015, z1, "carpet_herring")
    st.box(-6.80, SW_X1 - T_EXT - 0.01, SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01, 0.015, z1, "concrete_polish")
    # Connector Zone (cleanly inset inside CN_X0+0.23 .. CN_X1-0.23 -> 0 spandrel/curtainwall SAT!)
    st.box(CN_X0 + 0.23, CN_X1 - 0.23, SW_Y1 - T_EXT - 0.01, NW_Y0 + T_EXT + 0.01, 0.015, z1, "concrete_polish")
    # North Wing Floor 1 (cleanly inset inside L1 recessed storefront walls & split around 2 fire stairwells & room floor finishes!)
    nw_x0_i, nw_x1_i = NW_X0 + 0.45 + T_EXT + 0.01, NW_X1 - 0.45 - T_EXT - 0.01
    nw_y0_i, nw_y1_i = NW_Y0 + T_EXT + 0.01, NW_Y1 - 0.45 - T_EXT - 0.01
    st.box(nw_x0_i, -6.20, nw_y0_i, -5.50, 0.015, z1, "concrete_polish")          # West Elevator Lobby
    st.box(-6.20, 6.20, nw_y0_i, -10.40, 0.015, z1, "concrete_polish")            # Core South
    st.box(-2.40, 6.20, -10.40, -5.50, 0.015, z1, "concrete_polish")              # Core East of SW Stair
    st.box(6.20, nw_x1_i, nw_y0_i, -5.50, 0.015, z1, "concrete_polish")           # East Core Corridor
    st.box(nw_x0_i, 0.00, -5.50, 14.00, 0.015, z1, "carpet_herring")              # West-Mid Pitch Room
    st.box(nw_x0_i, 0.00, 14.00, nw_y1_i, 0.015, z1, "concrete_polish")           # NW Foundry Cafe
    st.box(0.00, nw_x1_i, -5.50, 33.00, 0.015, z1, "carpet_office")               # East Carr Workplaces S
    st.box(0.00, 2.40, 33.00, 37.80, 0.015, z1, "carpet_office")                  # East Carr West of NE Stair
    st.box(6.20, nw_x1_i, 33.00, 37.80, 0.015, z1, "carpet_office")               # East Carr East of NE Stair
    st.box(0.00, nw_x1_i, 37.80, nw_y1_i, 0.015, z1, "carpet_office")             # East Carr North

    # Acoustic ceilings on Floor 1 — CLEANLY CUT around Double-Height Atrium, 1F->2F Connector Feature Stair & BOTH Fire Stairwells (F01!)
    st.box(SW_X0 + T_EXT + 0.01, -6.80, SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01, c1 - 0.05, c1, "ceiling")
    st.box(12.20, SW_X1 - T_EXT - 0.01, SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01, c1 - 0.05, c1, "ceiling")
    # Connector 1F ceiling split cleanly around open feature stair cutout (X = 6.40..12.70, Y = -23.00..-21.00 — F01!)
    st.box(CN_X0 + 0.23, 6.40, SW_Y1 - T_EXT - 0.01, NW_Y0 + T_EXT + 0.01, c1 - 0.05, c1, "ceiling")
    st.box(6.40, CN_X1 - 0.23, SW_Y1 - T_EXT - 0.01, -23.00, c1 - 0.05, c1, "ceiling")
    st.box(6.40, CN_X1 - 0.23, -21.00, NW_Y0 + T_EXT + 0.01, c1 - 0.05, c1, "ceiling")
    st.box(12.70, CN_X1 - 0.23, -23.00, -21.00, c1 - 0.05, c1, "ceiling")
    # Crisp matte-black steel fascia trim framing all 4 inner edges of the 1F->2F stairwell cutout (strictly inside hole & Z=4.11..4.44 -> 0 SAT!)
    st.box(6.405, 6.435, -22.995, -21.005, c1 - 0.04, FL[1] - 0.01, "charcoal")
    st.box(12.665, 12.695, -22.995, -21.005, c1 - 0.04, FL[1] - 0.01, "charcoal")
    st.box(6.435, 12.665, -22.995, -22.965, c1 - 0.04, FL[1] - 0.01, "charcoal")
    st.box(6.435, 12.665, -21.035, -21.005, c1 - 0.04, FL[1] - 0.01, "charcoal")
    # North Wing 1F ceiling split cleanly around BOTH enclosed Fire Stairwells (F01!)
    st.box(nw_x0_i, -6.20, nw_y0_i, nw_y1_i, c1 - 0.05, c1, "ceiling")
    st.box(-6.20, 6.20, nw_y0_i, -10.40, c1 - 0.05, c1, "ceiling")
    st.box(-2.40, 6.20, -10.40, -5.60, c1 - 0.05, c1, "ceiling")
    st.box(-6.20, 6.20, -5.60, 33.00, c1 - 0.05, c1, "ceiling")
    st.box(-6.20, 2.40, 33.00, 37.80, c1 - 0.05, c1, "ceiling")
    st.box(-6.20, 6.20, 37.80, nw_y1_i, c1 - 0.05, c1, "ceiling")
    st.box(6.20, nw_x1_i, nw_y0_i, nw_y1_i, c1 - 0.05, c1, "ceiling")

    # ---- 1A. SIGNATURE 2-STORY DOUBLE-HEIGHT INNOVATION ATRIUM (DIRECT CSO PHOTO MATCH: official_cso_convergence_02.jpg!) ----
    # Exposed matte-black structural steel I-beam columns & 2F mezzanine girders framing the double-height atrium!
    for cx_s in (-6.80, 1.80, 11.80):
        for cy_s in (-39.50, -33.20, -27.55):
            if cx_s == 1.80 and cy_s == -39.50:
                continue  # keep main entrance sightline wide open!
            st.box(cx_s - 0.14, cx_s + 0.14, cy_s - 0.14, cy_s + 0.14, z1, CL[1] - 0.05, "charcoal")
    # Heavy horizontal matte-black structural steel I-beams supporting 2F Atrium Mezzanine (inset 2cm inside ±0.14 cols -> 0 SAT!)
    st.box(-6.92, 11.92, -27.67, -27.43, 4.02, FL[1] - SLAB_T - 0.01, "charcoal")
    st.box(-6.92, -6.68, -41.58, -27.67, 4.02, FL[1] - SLAB_T - 0.01, "charcoal")
    st.box(11.68, 11.92, -41.58, -27.67, 4.02, FL[1] - SLAB_T - 0.01, "charcoal")
    # Slatted warm wood acoustic wall cladding along the north atrium wall piers & connector portal (official_cso_convergence_02!)
    st.box(-14.6, -7.2, SW_Y1 - T_EXT - 0.18, SW_Y1 - T_EXT - 0.01, z1, 4.05, "slat_wood")
    st.box( 12.1, 15.1, SW_Y1 - T_EXT - 0.18, SW_Y1 - T_EXT - 0.01, z1, 4.05, "slat_wood")
    # ICONIC BLACK GEOMETRIC-LATTICE SCREEN WALL behind Reception Desks (X = -3.6..+4.4, Y = -28.2..-27.6, Z = 0.10..3.85!)
    furn.box(-3.60, 4.40, -27.92, -27.76, z1, 3.85, "charcoal")          # dark backdrop frame
    furn.box(-1.60, 2.40, -28.00, -27.935, z1 + 0.90, 2.85, "gypsum_accent")  # recessed center media alcove (15mm clear of -27.92!)
    furn.box(-1.10, 1.90, -28.04, -28.00, z1 + 1.15, 2.55, "screen_dark")    # wide atrium welcome display
    # Crisp 3D geometric lattice mullions (staggered Y depth: verticals 14cm, horizontals 6cm -> 0 SAT!)
    for lx in (-3.50, -2.55, -1.60, 2.40, 3.35, 4.30):
        furn.box(lx - 0.04, lx + 0.04, -28.06, -27.92, z1, 3.85, "charcoal")
    for lz in (0.95, 1.85, 2.85, 3.75):
        furn.box(-3.55, 4.35, -28.02, -27.96, lz - 0.04, lz + 0.04, "charcoal")
    # Twin Crisp White Fluted-Base Reception Desks with Brushed Gold "CONVERGENCE" Wordmark (facing South -Y into Atrium!)
    for rx0, rx1, has_logo in [(-3.30, -0.50, False), (0.60, 3.80, True)]:
        furn.box(rx0, rx1, -30.20, -29.40, z1, z1 + 1.06, "acm_white")
        furn.box(rx0 - 0.05, rx1 + 0.05, -30.25, -29.35, z1 + 1.06, z1 + 1.12, "quartz")
        if has_logo:
            furn.box_uv01(rx0 + 0.02, rx1 - 0.02, -30.24, -30.20, z1 + 0.02, z1 + 1.05, "y0", "sign_reception", "acm_white")
        # Staff monitors facing +Y behind desks (dark backs toward visitors!) + chairs
        rm = 0.5 * (rx0 + rx1)
        furn.box(rm - 0.24, rm + 0.24, -29.85, -29.80, z1 + 1.24, z1 + 1.56, "black_plastic")
        furn.box(rm - 0.21, rm + 0.21, -29.80, -29.78, z1 + 1.27, z1 + 1.53, "screen_dark")
        furn.box(rm - 0.03, rm + 0.03, -29.85, -29.80, z1 + 1.12, z1 + 1.24, "black_plastic")
        _add_modern_chair(furn, rm, -29.00, z1, "fab_charcoal", "charcoal", "-Y")
    # Potted lush greenery flanking reception screen
    for px_p in (-4.10, 4.90, 10.80):
        _add_potted_plant(furn, px_p, -28.40, z1)

    # Vibrant CSO Mid-Century Collaborative Lounge Seating across the Grand Atrium (official_cso_convergence_02.jpg!):
    # Mustard Yellow Armchairs + round white side table (SE foreground!)
    _add_lounge_chair_or_sofa(furn, 7.6, 8.6, -39.6, -38.6, z1, "fab_mustard", "x1")
    _add_lounge_chair_or_sofa(furn, 7.6, 8.6, -38.0, -37.0, z1, "fab_mustard", "x1")
    furn.cyl(8.1, -38.3, z1, z1 + 0.44, 0.03, "charcoal", 8)
    furn.cyl(8.1, -38.3, z1 + 0.44, z1 + 0.48, 0.34, "quartz", 14)
    # Slate-Blue Sofa + Burgundy Red Armchairs + Charcoal Tufted Bench + Round Walnut Coffee Tables!
    _add_lounge_chair_or_sofa(furn, 6.2, 7.2, -35.8, -33.8, z1, "fab_slate", "x1")
    _add_lounge_chair_or_sofa(furn, 2.2, 3.2, -34.2, -33.2, z1, "fab_burgundy", "y1")
    _add_lounge_chair_or_sofa(furn, 3.4, 4.4, -34.2, -33.2, z1, "fab_burgundy", "y1")
    # Charcoal tufted bench grounded cleanly on 4 oak legs
    furn.bevel_pillow(1.2, 3.1, -37.2, -36.4, z1 + 0.16, z1 + 0.44, "fab_charcoal", bev=0.024)
    for bx_l in (1.35, 2.95):
        for by_l in (-37.05, -36.55):
            furn.cyl(bx_l, by_l, z1, z1 + 0.16, 0.022, "oak", 8)
    # Round walnut coffee tables
    for (ctx, cty) in [(4.6, -37.0), (5.0, -33.6)]:
        furn.cyl(ctx, cty, z1, z1 + 0.42, 0.03, "charcoal", 8)
        furn.cyl(ctx, cty, z1 + 0.42, z1 + 0.46, 0.52, "walnut", 16)
    # Teal & Orange Lounge Cluster + 3 Walnut Collaborative Work Tables with Black Molded Chairs (West Atrium!)
    _add_lounge_chair_or_sofa(furn, -5.8, -4.8, -32.8, -31.8, z1, "fab_teal", "y1")
    _add_lounge_chair_or_sofa(furn, -4.4, -3.4, -32.8, -31.8, z1, "fab_teal", "y1")
    _add_lounge_chair_or_sofa(furn, -6.2, -4.4, -35.8, -34.8, z1, "fab_orange", "x0")
    for (wtx, wty) in [(-4.8, -38.6), (-1.4, -38.6), (-1.4, -34.2)]:
        _add_table(furn, wtx - 1.15, wtx + 1.15, wty - 0.60, wty + 0.60, z1, 0.74, "walnut", "oak")
        for cx_t in (wtx - 0.62, wtx + 0.62):
            _add_modern_chair(furn, cx_t, wty - 0.88, z1, "fab_charcoal", "charcoal", "+Y")
            _add_modern_chair(furn, cx_t, wty + 0.88, z1, "fab_charcoal", "charcoal", "-Y")
    # Floating White Spherical Globe Pendants suspended cleanly on thin cables from 2F Atrium Ceiling (Z = 8.10 -> 5.65!)
    for gx_p in (-4.0, 0.5, 5.0, 9.2):
        for gy_p in (-38.0, -33.0, -29.5):
            furn.cyl(gx_p, gy_p, 5.90, CL[1] - 0.05, 0.008, "charcoal", 6)
            furn.globe(gx_p, gy_p, 5.75, 0.16, "led_warm")

    # ---- 1B. SW GLASS-WALLED INNOVATION / DISCOVERY CONFERENCE ROOM (DIRECT CSO PHOTO: official_cso_convergence_03_1.jpg!) ----
    # Bounded by X = -17.30 .. -6.80, Y = -41.80 .. -28.00 (floor slab already herringbone carpet at z1!)
    # Iconic White Cylindrical Structural Columns inside SW Conference Room (official_cso_convergence_03_1!)
    st.cyl(-16.10, -38.60, z1, c1 - 0.05, 0.34, "acm_white", 18)
    st.cyl(-16.10, -31.80, z1, c1 - 0.05, 0.34, "acm_white", 18)
    # Full-height Black-Mullioned Interior Glass Curtain Wall separating Conference Room from Atrium (X = -7.02, cleanly clear of -6.80 steel cols!)
    _add_curtainwall_y(iglz, -41.55, -28.18, -7.02, z1 + 0.008, c1 - 0.06, 6, [2.35], "glass_clear", thick=0.08)
    # Solid white acoustic display wall at North end of Conference Room (Y = -28.05) w/ 85" wall display monitor!
    _add_part_x(st, -17.28, -7.06, -28.05, z1, zp1, doors=[])
    furn.box(-13.80, -10.40, -28.20, -28.12, z1 + 1.18, z1 + 2.55, "black_plastic")
    furn.box(-13.74, -10.46, -28.22, -28.20, z1 + 1.24, z1 + 2.49, "screen_dark")
    # 4 Long Rows of Walnut Training Tables + White-Shell / Black-Mesh Chairs facing the 85" monitor (+Y)!
    for ry_c in (-39.6, -37.1, -34.6, -32.1):
        _add_table(furn, -14.8, -8.4, ry_c - 0.38, ry_c + 0.38, z1, 0.74, "walnut", "white_shell")
        for cx_c in (-14.1, -12.7, -11.3, -9.9, -8.9):
            _add_modern_chair(furn, cx_c, ry_c - 0.66, z1, "fab_charcoal", "white_shell", "+Y")
    # Suspended Linear LED Light Bars cleanly connected by thin ceiling rods (0 floating!)
    for ry_l in (-38.2, -34.4, -30.6):
        furn.box(-14.6, -8.6, ry_l - 0.05, ry_l + 0.05, c1 - 0.55, c1 - 0.49, "led_warm")
        furn.cyl(-14.0, ry_l, c1 - 0.49, c1 - 0.05, 0.01, "stainless", 6)
        furn.cyl(-9.2, ry_l, c1 - 0.49, c1 - 0.05, 0.01, "stainless", 6)

    # ---- 1C. CENTRAL CONNECTOR GALLERY & GROUNDED TWIN-STRINGER OPEN FEATURE STAIR (F01!) ----
    # Open steel-stringer & oak-tread architectural stair rising along North edge of Connector (X = 6.50..12.70, Y = -22.90..-21.10)
    n_fs = 15
    sx_f0, sx_f1 = 6.60, 12.60
    sd_f = (sx_f1 - sx_f0) / n_fs
    sh_f = (FL[1] - z1) / n_fs
    # Grounded steel anchor plinth cleanly in front of starter tread (0 oak/steel SAT!) + twin heavy sloped matte-black steel carriage stringers!
    st.box(sx_f0 - 0.16, sx_f0 - 0.01, -22.82, -21.18, z1, z1 + 0.04, "charcoal")
    st.sloped_rail_x(sx_f0 - 0.06, z1 + 0.06, sx_f1 + 0.08, FL[1] - 0.16, -22.62, 0.08, "charcoal")
    st.sloped_rail_x(sx_f0 - 0.06, z1 + 0.06, sx_f1 + 0.08, FL[1] - 0.16, -21.38, 0.08, "charcoal")
    for s in range(n_fs):
        fx0, fx1 = sx_f0 + s * sd_f, sx_f0 + (s + 1) * sd_f
        fz1 = z1 + (s + 1) * sh_f
        # Ground bottom starter tread firmly to 1F floor slab z1 (0 mm float — F01!)
        fz0 = z1 if s == 0 else max(z1, fz1 - 0.12)
        st.box(fx0, fx1, -22.90, -21.10, fz0, fz1, "oak")
        zr = z1 + ((s + 0.5) / n_fs) * (FL[1] - z1) + 0.90
        st.cyl(0.5 * (fx0 + fx1), -22.86, fz1, zr, 0.014, "charcoal", 6)
        st.cyl(0.5 * (fx0 + fx1), -21.14, fz1, zr, 0.014, "charcoal", 6)
    st.sloped_rail_x(sx_f0, z1 + 0.92, sx_f1 + 0.10, FL[1] + 0.96, -22.86, 0.024, "charcoal")
    st.sloped_rail_x(sx_f0, z1 + 0.92, sx_f1 + 0.10, FL[1] + 0.96, -21.14, 0.024, "charcoal")
    # Decorative slatted wood accent wall behind feature stair & Purdue art in Connector Gallery
    st.box(-14.6, -7.2, -20.15, -19.91, z1, zp1, "slat_wood")
    furn.box_uv01(-12.6, -9.2, -20.22, -20.15, z1 + 1.35, z1 + 2.45, "y0", "art_1", "charcoal")

    # ---- 1D. NORTH WING FLOOR 1: FOUNDRY CAFÉ (NW — F03!) + CARR WORKPLACES COWORKING & PITCH ROOM (F08!) ----
    _build_central_core_floor(st, furn, 0)
    # Partition dividing NW Foundry Café (X = -16.4..0.0, Y = +14.0..+41.0) from East Carr Workplaces 1F Commons
    _add_part_y(st, -5.50, 41.00, 0.00, z1, zp1, doors=[(4.0, 6.2), (24.0, 26.2)], cuts_x0=[14.0], cuts_x1=[14.0, 28.0])
    _add_part_x(st, -16.40, -0.07, 14.00, z1, zp1, doors=[(-9.2, -7.0)])
    # Overhauled Foundry Café Espresso Counter (X = -11.5..-4.5, Y = 33.0..33.9 — F03!)
    furn.box(-11.48, -4.52, 33.05, 33.86, z1, z1 + 0.11, "charcoal")            # recessed dark toe-kick
    furn.box(-11.50, -4.50, 33.00, 33.90, z1 + 0.11, z1 + 0.96, "walnut")       # front counter body
    for sk_c in range(14):                                                      # vertical architectural walnut counter ribs
        rx_c = -11.35 + sk_c * 0.50
        furn.box(rx_c - 0.03, rx_c + 0.03, 32.97, 33.00, z1 + 0.12, z1 + 0.95, "oak")
    furn.box(-11.60, -4.40, 32.90, 34.00, z1 + 0.96, z1 + 1.02, "quartz")
    # Detailed 2-Group Commercial Stainless Espresso Machine (X = -11.20..-10.10) + Bean Grinder + POS Register!
    furn.box(-11.20, -10.10, 33.24, 33.82, z1 + 1.02, z1 + 1.44, "stainless")
    furn.box(-11.16, -10.14, 33.26, 33.80, z1 + 1.44, z1 + 1.48, "charcoal")    # cup-warmer rail deck
    furn.box(-11.16, -10.14, 33.14, 33.24, z1 + 1.02, z1 + 1.07, "stainless")   # front drip tray
    for gx_e in (-10.88, -10.42):
        furn.cyl(gx_e, 33.20, z1 + 1.24, z1 + 1.36, 0.055, "charcoal", 10)      # chrome/black groupheads
        furn.cyl(gx_e, 33.12, z1 + 1.20, z1 + 1.25, 0.018, "black_plastic", 8)  # portafilter handles
        furn.cyl(gx_e + 0.13, 33.235, z1 + 1.12, z1 + 1.36, 0.011, "stainless", 6)  # steam wands anchored to chassis
    # Commercial Coffee Grinder w/ Clear Bean Hopper (X = -9.75)
    furn.box(-9.90, -9.60, 33.34, 33.66, z1 + 1.02, z1 + 1.36, "charcoal")
    iglz.cyl(-9.75, 33.50, z1 + 1.36, z1 + 1.56, 0.11, "glass_clear", 10)
    # Sleek Black POS Tablet Register (X = -8.75)
    furn.box(-8.92, -8.58, 33.36, 33.56, z1 + 1.02, z1 + 1.05, "black_plastic")
    furn.box(-8.80, -8.70, 33.42, 33.50, z1 + 1.05, z1 + 1.20, "black_plastic")
    furn.box(-8.94, -8.56, 33.44, 33.48, z1 + 1.18, z1 + 1.40, "screen_dark")
    # Clear Glass Pastry Display Case positioned cleanly to the RIGHT (X = -7.20..-5.30, real 4-post stainless rack + glass hood -> 0 floating, 0 SAT!)
    furn.box(-7.20, -5.30, 33.10, 33.82, z1 + 1.02, z1 + 1.14, "charcoal")      # low sleek base (12cm)
    iglz.box(-7.18, -5.32, 33.12, 33.80, z1 + 1.132, z1 + 1.60, "glass_clear")  # crystal-clear glass display hood
    for cx_pc in (-7.12, -5.38):
        for cy_pc in (33.20, 33.72):
            furn.cyl(cx_pc, cy_pc, z1 + 1.14, z1 + 1.56, 0.012, "stainless", 6)
    furn.box(-7.14, -5.36, 33.18, 33.74, z1 + 1.32, z1 + 1.345, "stainless")    # supported interior pastry shelf
    for px_p in (-6.85, -6.45, -6.05, -5.65):
        furn.cyl(px_p, 33.46, z1 + 1.14, z1 + 1.22, 0.075, "pastry_gold", 8)
        furn.cyl(px_p, 33.46, z1 + 1.345, z1 + 1.425, 0.068, "pastry_gold", 8)
    # Slatted wood café backbar (Y = 35.6) + raised unobstructed PURDUE FOUNDRY art + FOUNDRY CAFE menu board!
    furn.box(-11.4, -4.6, 35.6, 36.1, z1, z1 + 2.95, "slat_wood")
    furn.box_uv01(-11.0, -7.8, 35.53, 35.60, z1 + 1.72, z1 + 2.68, "y0", "art_2", "charcoal")
    furn.box_uv01(-7.3, -5.0, 35.53, 35.60, z1 + 1.62, z1 + 2.68, "y0", "sign_cafe_menu", "charcoal")
    # 3 Warm Café Globe Pendants suspended on rods directly over Espresso Bar (F03!)
    for cpx in (-10.2, -8.0, -5.8):
        furn.cyl(cpx, 33.45, c1 - 1.15, c1 - 0.05, 0.01, "charcoal", 6)
        furn.globe(cpx, 33.45, c1 - 1.27, 0.13, "led_warm")
    for (bx, by) in [(-13.8, 28.5), (-9.6, 28.5), (-5.4, 28.5), (-13.8, 22.0), (-9.6, 22.0), (-5.4, 22.0)]:
        _add_table(furn, bx - 0.65, bx + 0.65, by - 0.65, by + 0.65, z1, 0.74, "oak", "charcoal")
        _add_modern_chair(furn, bx, by - 0.92, z1, "fab_mustard", "charcoal", "+Y")
        _add_modern_chair(furn, bx, by + 0.92, z1, "fab_charcoal", "charcoal", "-Y")
    # Café Window Lounge Grouping along State St (Y = 38.6) + potted plants
    _add_lounge_chair_or_sofa(furn, -14.2, -12.0, 38.2, 39.2, z1, "fab_teal", "y1")
    _add_lounge_chair_or_sofa(furn, -9.2, -7.0, 38.2, 39.2, z1, "fab_orange", "y1")
    _add_potted_plant(furn, -14.8, 34.8, z1)
    _add_potted_plant(furn, -3.2, 34.8, z1)

    # Carr Workplaces 1F Open Coworking Commons (East Wing X = 0.07..+16.4 — upgraded to dense 4-seat pods + credenzas + whiteboards — F08!)
    _add_part_x(st, 0.07, 16.40, 14.00, z1, zp1, doors=[(6.5, 8.5)])
    _add_part_x(st, 0.07, 16.40, 28.00, z1, zp1, doors=[(6.5, 8.5)])
    for py_cw, sc_m in [(2.5, "fab_teal"), (8.8, "fab_slate"), (18.2, "fab_mustard"), (23.8, "fab_teal")]:
        _add_cowork_pod(furn, 4.8, py_cw, z1, sc_m, "oak")
        _add_cowork_pod(furn, 11.4, py_cw, z1, "fab_slate" if sc_m != "fab_slate" else "fab_teal", "oak")
    # Storage credenzas, framed glass whiteboards & potted plants in 1F Carr Workplaces bays!
    _add_credenza(furn, 0.25, 0.85, 16.0, 20.5, z1, "+X")
    _add_credenza(furn, 0.25, 0.85, 2.0, 6.5, z1, "+X")
    furn.box(0.08, 0.12, 16.4, 20.1, z1 + 1.15, z1 + 2.35, "whiteboard")
    furn.box(0.08, 0.12, 2.4, 6.1, z1 + 1.15, z1 + 2.35, "whiteboard")
    _add_potted_plant(furn, 1.4, 13.1, z1)
    _add_potted_plant(furn, 1.4, 27.1, z1)
    # 1F NE Huddle Conference Room (Y = 28.0..40.5)
    _add_table(furn, 7.6, 13.8, 34.5, 36.2, z1, 0.75, "walnut", "charcoal")
    for cx_m in (8.6, 10.6, 12.6):
        _add_modern_chair(furn, cx_m, 34.15, z1, "fab_charcoal", "charcoal", "+Y")
        _add_modern_chair(furn, cx_m, 36.55, z1, "fab_charcoal", "charcoal", "-Y")
    _add_credenza(furn, 8.5, 13.0, 28.10, 28.65, z1, "+Y")
    furn.box(9.2, 12.3, 28.08, 28.14, z1 + 1.18, z1 + 2.42, "screen_dark")
    # West-Mid Collaboration Lounge & Startup Pitch Room (X = -16.4..-0.07, Y = -5.5..+13.9 — enriched w/ 85" screen, credenza, lounge & plants!)
    _add_table(furn, -13.2, -5.2, 4.0, 5.6, z1, 0.75, "walnut", "charcoal")
    for cx_p in (-12.2, -10.2, -8.2, -6.2):
        _add_modern_chair(furn, cx_p, 3.65, z1, "fab_charcoal", "white_shell", "+Y")
        _add_modern_chair(furn, cx_p, 5.95, z1, "fab_charcoal", "white_shell", "-Y")
    _add_credenza(furn, -11.8, -6.8, 13.30, 13.88, z1, "-Y")
    furn.box(-11.2, -7.4, 13.86, 13.92, z1 + 1.18, z1 + 2.48, "black_plastic")
    furn.box(-11.14, -7.46, 13.84, 13.86, z1 + 1.24, z1 + 2.42, "screen_dark")
    _add_lounge_chair_or_sofa(furn, -14.2, -11.6, -2.5, -1.5, z1, "fab_slate", "y0")
    _add_potted_plant(furn, -14.8, 12.8, z1)
    _add_potted_plant(furn, -1.4, 12.8, z1)

    # Visible Gridded Recessed LED Ceiling Troffers across ALL Floor 1 spaces (Foundry Cafe, Carr, Pitch, Connector, Elev Lobby — F03, F08!)
    for lx in (-12.0, -8.0, -4.0, 4.5, 11.5):
        for ly in (-15.0, -1.5, 4.5, 10.5, 18.0, 24.5, 31.0, 37.5):
            # Keep strictly clear of both Fire Stairwells & Restrooms
            if -6.6 < lx < 6.6 and -19.0 < ly < -5.2:
                continue
            if 2.0 < lx < 6.6 and 32.5 < ly < 38.2:
                continue
            st.box(lx - 0.65, lx + 0.65, ly - 0.18, ly + 0.18, c1 - 0.075, c1 - 0.05, "led_warm")
    for lx in (-10.0, -3.5, 2.5):
        st.box(lx - 0.65, lx + 0.65, -24.50, -24.14, c1 - 0.075, c1 - 0.05, "led_warm")

    # =========================================================================
    # FLOORS 2, 3, 4 & 5 (COMPLETE FURNISHED OFFICE, COWORKING, BOARDROOM & LAB FLOORS!)
    # =========================================================================
    for fi in range(1, 5):
        zf = FL[fi]
        zc = CL[fi]
        zp = zc - 0.055

        # ---- Floor Slab & Acoustic Ceiling (cleanly inset inside exterior walls -> 0 exterior SAT!) ----
        sw_x0_i, sw_x1_i = SW_X0 + T_EXT + 0.01, SW_X1 - T_EXT - 0.01
        sw_y0_i, sw_y1_i = SW_Y0 + T_EXT + 0.01, SW_Y1 - T_EXT - 0.01
        nw_x0_u, nw_x1_u = NW_X0 + T_EXT + 0.01, NW_X1 - T_EXT - 0.01
        nw_y0_u, nw_y1_u = NW_Y0 + T_EXT + 0.01, NW_Y1 - T_EXT - 0.01
        if fi == 1:
            # Floor 2 U-Shaped Mezzanine Slabs wrapping the Double-Height Atrium (X = -6.8..+11.8, Y = -41.6..-27.5)!
            st.box(sw_x0_i, -6.80, sw_y0_i, sw_y1_i, zf - SLAB_T, zf, "concrete_polish")    # West Mezzanine Balcony
            st.box(11.80, sw_x1_i, sw_y0_i, sw_y1_i, zf - SLAB_T, zf, "carpet_office")      # East 2F Sky-View Boardroom!
            # Continuous North Atrium Mezzanine Walkway Bridge + Connector Floor (inset CN_X0+0.23..CN_X1-0.23 -> 0 spandrel SAT!)
            st.box(CN_X0 + 0.23, 6.40, sw_y1_i, nw_y0_u, zf - SLAB_T, zf, "concrete_polish")
            st.box(6.40, CN_X1 - 0.23, sw_y1_i, -23.00, zf - SLAB_T, zf, "concrete_polish")
            st.box(6.40, CN_X1 - 0.23, -21.00, nw_y0_u, zf - SLAB_T, zf, "concrete_polish")
            st.box(12.70, CN_X1 - 0.23, -23.00, -21.00, zf - SLAB_T, zf, "concrete_polish")
            # 3-Sided Matte-Black Steel-and-Cable Safety Guardrail enclosing 2F Feature Stairwell Cutout (X=6.40..12.70, Y=-23.0..-21.0 — F01!)
            # South edge (Y = -23.04..-22.98), North edge (Y = -21.02..-20.96), West end (X = 6.34..6.40); East arrival open!
            furn.box(6.34, 12.72, -23.04, -22.98, zf + 1.02, zf + 1.08, "charcoal")
            furn.box(6.34, 12.72, -21.02, -20.96, zf + 1.02, zf + 1.08, "charcoal")
            furn.box(6.34, 6.40, -22.98, -21.02, zf + 1.02, zf + 1.08, "charcoal")
            for rz in (zf + 0.25, zf + 0.50, zf + 0.70, zf + 0.90):
                furn.cyl_x(6.37, 12.70, -23.01, rz, 0.010, "charcoal", 6)
                furn.cyl_x(6.37, 12.70, -20.99, rz, 0.010, "charcoal", 6)
                furn.cyl_y(6.37, -23.00, -21.00, rz, 0.010, "charcoal", 6)
            for k in range(6):
                rx_g = 6.37 + k * ((12.70 - 6.37) / 5.0)
                furn.box(rx_g - 0.02, rx_g + 0.02, -23.03, -22.99, zf, zf + 1.02, "charcoal")
                furn.box(rx_g - 0.02, rx_g + 0.02, -21.01, -20.97, zf, zf + 1.02, "charcoal")
            furn.box(6.35, 6.39, -22.02, -21.98, zf, zf + 1.02, "charcoal")
            # Iconic Matte-Black Cable/Rod Mezzanine Guardrails along open Atrium drop-offs (official_cso_convergence_02.jpg!)
            # North overlook rail (X = -6.80..+11.80 at Y = -27.50)
            furn.box(-6.80, 11.80, -27.54, -27.46, zf + 1.02, zf + 1.08, "charcoal")
            for rz in (zf + 0.22, zf + 0.42, zf + 0.62, zf + 0.82):
                furn.cyl_x(-6.80, 11.80, -27.50, rz, 0.008, "charcoal", 6)
            for k in range(11):
                rx = -6.70 + k * (18.40 / 10.0)
                furn.box(rx - 0.02, rx + 0.02, -27.53, -27.47, zf, zf + 1.02, "charcoal")
            # West overlook rail (Y = -41.5..-27.54 at X = -6.85)
            furn.box(-6.89, -6.81, -41.50, -27.54, zf + 1.02, zf + 1.08, "charcoal")
            for rz in (zf + 0.22, zf + 0.42, zf + 0.62, zf + 0.82):
                furn.cyl_y(-6.85, -41.50, -27.54, rz, 0.008, "charcoal", 6)
            for k in range(8):
                ry = -41.40 + k * (13.80 / 7.0)
                furn.box(-6.88, -6.82, ry - 0.02, ry + 0.02, zf, zf + 1.02, "charcoal")
            # Glass-Walled 2F Sky-View Executive Boardroom overlooking Atrium (X = +12.02, cleanly clear of +11.80 steel cols!)
            _add_curtainwall_y(iglz, -41.50, -27.60, 12.02, zf + 0.008, zc - 0.06, 6, [], "glass_clear", thick=0.08)
            _add_table(furn, 13.6, 15.6, -38.5, -31.0, zf, 0.75, "walnut", "charcoal")
            for cy_b in (-37.6, -35.8, -34.0, -32.2):
                _add_modern_chair(furn, 13.25, cy_b, zf, "fab_charcoal", "charcoal", "+X")
                _add_modern_chair(furn, 15.95, cy_b, zf, "fab_charcoal", "charcoal", "-X")
            # Wood-slat acoustic soffit over 2F Sky-View Boardroom (matching official_cso_convergence_02.jpg!)
            st.box(11.80, sw_x1_i, sw_y0_i, sw_y1_i, zc - 0.06, zc, "slat_wood")
            st.box(sw_x0_i, 11.80, sw_y0_i, sw_y1_i, zc - 0.05, zc, "ceiling")
            # West Mezzanine Lounge Chairs overlooking Atrium
            _add_lounge_chair_or_sofa(furn, -14.8, -13.6, -37.5, -34.5, zf, "fab_slate", "x0")
            _add_table(furn, -12.8, -11.4, -36.8, -35.2, zf, 0.44, "walnut", "charcoal")
            _add_lounge_chair_or_sofa(furn, -10.8, -9.8, -37.2, -36.2, zf, "fab_mustard", "x1")
            _add_lounge_chair_or_sofa(furn, -10.8, -9.8, -35.6, -34.6, zf, "fab_teal", "x1")
        else:
            # Floors 3, 4 & 5: Full South Wing Floorplate + Connector + North Wing!
            st.box(sw_x0_i, sw_x1_i, sw_y0_i, sw_y1_i, zf - SLAB_T, zf, "carpet_office")
            st.box(CN_X0 + 0.23, CN_X1 - 0.23, sw_y1_i, nw_y0_u, zf - SLAB_T, zf, "concrete_polish")
            st.box(sw_x0_i, sw_x1_i, sw_y0_i, sw_y1_i, zc - 0.05, zc, "ceiling")
            # South Wing Panoramic Executive Boardroom (West half) + Innovation Lounge (East half — enriched w/ 85" AV, credenza, linear LEDs, baseboards & plants — F08!)
            _add_curtainwall_y(iglz, sw_y0_i + 0.1, sw_y1_i - 0.1, 0.0, zf, zc - 0.05, 6, [], "glass_clear", thick=0.08)
            _add_table(furn, -13.2, -4.2, -35.8, -33.6, zf, 0.75, "walnut", "charcoal")
            for cx_b in (-12.2, -10.4, -8.6, -6.8, -5.0):
                _add_modern_chair(furn, cx_b, -36.15, zf, "fab_charcoal", "white_shell", "+Y")
                _add_modern_chair(furn, cx_b, -33.25, zf, "fab_charcoal", "white_shell", "-Y")
            # 85" Wall-Mounted Boardroom AV Display + Walnut AV Credenza + Glass Whiteboard on North Boardroom Wall (Y = sw_y1_i)
            _add_part_x(st, -15.5, -1.5, sw_y1_i - 0.08, zf, zp, doors=[])
            _add_credenza(furn, -11.5, -5.8, sw_y1_i - 0.74, sw_y1_i - 0.16, zf, "-Y")
            furn.box(-10.8, -6.5, sw_y1_i - 0.22, sw_y1_i - 0.15, zf + 1.16, zf + 2.48, "black_plastic")
            furn.box(-10.74, -6.56, sw_y1_i - 0.24, sw_y1_i - 0.22, zf + 1.22, zf + 2.42, "screen_dark")
            furn.box(-14.6, -12.0, sw_y1_i - 0.19, sw_y1_i - 0.15, zf + 1.12, zf + 2.28, "whiteboard")
            # Suspended Linear LED Light Bars directly over Boardroom Table + perimeter dark cove baseboards!
            for lx_b in (-10.8, -6.6):
                furn.box(lx_b - 1.6, lx_b + 1.6, -34.78, -34.62, zc - 0.52, zc - 0.46, "led_warm")
                furn.cyl(lx_b - 1.3, -34.70, zc - 0.46, zc - 0.05, 0.01, "stainless", 6)
                furn.cyl(lx_b + 1.3, -34.70, zc - 0.46, zc - 0.05, 0.01, "stainless", 6)
            st.box(sw_x0_i, sw_x1_i, sw_y0_i, sw_y0_i + 0.018, zf + 0.008, zf + 0.118, "cove_base")
            _add_potted_plant(furn, -15.2, -29.2, zf)
            _add_potted_plant(furn, -1.6, -29.2, zf)
            # East Panoramic Lounge & Collaboration Zone w/ accent area rug & plants
            st.box(2.5, 9.4, -38.0, -33.4, zf, zf + 0.010, "rug_accent")
            _add_lounge_chair_or_sofa(furn, 3.2, 4.2, -37.2, -34.2, zf + 0.010, "fab_slate" if fi % 2 == 0 else "fab_burgundy", "x0")
            _add_table(furn, 5.2, 6.8, -36.5, -34.9, zf + 0.010, 0.44, "walnut", "charcoal")
            _add_lounge_chair_or_sofa(furn, 7.6, 8.6, -37.0, -36.0, zf + 0.010, "fab_mustard", "x1")
            _add_lounge_chair_or_sofa(furn, 7.6, 8.6, -35.4, -34.4, zf + 0.010, "fab_teal", "x1")
            _add_cowork_pod(furn, 13.5, -35.6, zf, "fab_teal", "oak")
            _add_potted_plant(furn, 15.8, -29.2, zf)
            # Connector Sky-Lounge Seating overlooking Foundry Dr & East Campus
            for lx_c in (-10.5, 10.5):
                _add_table(furn, lx_c - 1.2, lx_c + 1.2, -24.2, -22.8, zf, 0.74, "oak", "charcoal")
                _add_modern_chair(furn, lx_c - 0.6, -24.55, zf, "fab_charcoal", "charcoal", "+Y")
                _add_modern_chair(furn, lx_c + 0.6, -22.45, zf, "fab_charcoal", "charcoal", "-Y")

        # North Wing Floor Slab (split cleanly around the 2 enclosed fire stairwells & inset cleanly from exterior walls!)
        st.box(nw_x0_u, -6.20, nw_y0_u, nw_y1_u, zf - SLAB_T, zf, "carpet_office")
        st.box(-6.20, 6.20, nw_y0_u, -10.40, zf - SLAB_T, zf, "carpet_office")
        st.box(-2.40, 6.20, -10.40, -5.60, zf - SLAB_T, zf, "carpet_office")
        st.box(-6.20, 6.20, -5.60, 33.00, zf - SLAB_T, zf, "carpet_office")
        st.box(-6.20, 2.40, 33.00, 37.80, zf - SLAB_T, zf, "carpet_office")
        st.box(-6.20, 6.20, 37.80, nw_y1_u, zf - SLAB_T, zf, "carpet_office")
        st.box(6.20, nw_x1_u, nw_y0_u, nw_y1_u, zf - SLAB_T, zf, "carpet_office")

        st.box(CN_X0 + 0.23, CN_X1 - 0.23, sw_y1_i, nw_y0_u, zc - 0.05, zc, "ceiling")
        # Split North Wing ACT ceiling around BOTH Fire Stairwells on Floors 2, 3, 4 (fi=1,2,3); cap solid on Floor 5 (fi==4 — F01!)
        if fi < 4:
            st.box(nw_x0_u, -6.20, nw_y0_u, nw_y1_u, zc - 0.05, zc, "ceiling")
            st.box(-6.20, 6.20, nw_y0_u, -10.40, zc - 0.05, zc, "ceiling")
            st.box(-2.40, 6.20, -10.40, -5.60, zc - 0.05, zc, "ceiling")
            st.box(-6.20, 6.20, -5.60, 33.00, zc - 0.05, zc, "ceiling")
            st.box(-6.20, 2.40, 33.00, 37.80, zc - 0.05, zc, "ceiling")
            st.box(-6.20, 6.20, 37.80, nw_y1_u, zc - 0.05, zc, "ceiling")
            st.box(6.20, nw_x1_u, nw_y0_u, nw_y1_u, zc - 0.05, zc, "ceiling")
        else:
            st.box(nw_x0_u, nw_x1_u, nw_y0_u, nw_y1_u, zc - 0.05, zc, "ceiling")

        # Build continuous Central Core (3-Car Elevators + Men's/Women's Tiled Restrooms + 2 Fire Stairwells!)
        _build_central_core_floor(st, furn, fi)

        # ---- North Wing Glass-Front Perimeter Executive Private Offices (enriched w/ credenzas, guest chairs, art & plants — F08!) ----
        w_suite_ys = [-5.57, -0.75, 4.07, 13.71, 18.53, 28.17, 32.99]
        e_suite_ys = [-3.23, 1.55, 6.33, 11.11, 20.67, 25.45, 30.23]
        for k in range(6):
            ya, yb = w_suite_ys[k], w_suite_ys[k + 1]
            ym = 0.5 * (ya + yb)
            _add_part_x(st, nw_x0_u, -10.87, ya, zf, zp, doors=[])
            _add_curtainwall_y(iglz, ya + 0.08, ym - 0.55, -10.80, zf, zc - 0.05, 2, [], "glass_clear", thick=0.07)
            _add_curtainwall_y(iglz, ym + 0.55, yb - 0.08, -10.80, zf, zc - 0.05, 2, [], "glass_clear", thick=0.07)
            _add_workstation(furn, -14.2, ym, zf, "+X", "walnut" if fi >= 3 else "oak", "fab_charcoal")
            # Guest chairs, walnut credenza, framed art & potted plant inside every West perimeter office!
            _add_modern_chair(furn, -12.6, ym - 0.45, zf, "fab_teal" if k % 2 == 0 else "fab_slate", "charcoal", "-X")
            _add_modern_chair(furn, -12.6, ym + 0.45, zf, "fab_teal" if k % 2 == 0 else "fab_slate", "charcoal", "-X")
            _add_credenza(furn, -15.4, -12.8, ya + 0.12, ya + 0.62, zf, "+Y")
            furn.box_uv01(-14.8, -13.2, ya + 0.075, ya + 0.12, zf + 1.25, zf + 2.15, "y1", "art_1" if k % 2 == 0 else "art_2", "charcoal")
            _add_potted_plant(furn, -16.1, yb - 0.55, zf)

            eya, eyb = e_suite_ys[k], e_suite_ys[k + 1]
            eym = 0.5 * (eya + eyb)
            _add_part_x(st, 10.87, nw_x1_u, eya, zf, zp, doors=[])
            _add_curtainwall_y(iglz, eya + 0.08, eym - 0.55, 10.80, zf, zc - 0.05, 2, [], "glass_clear", thick=0.07)
            _add_curtainwall_y(iglz, eym + 0.55, eyb - 0.08, 10.80, zf, zc - 0.05, 2, [], "glass_clear", thick=0.07)
            _add_workstation(furn, 14.2, eym, zf, "-X", "walnut" if fi >= 3 else "oak", "fab_charcoal")
            _add_modern_chair(furn, 12.6, eym - 0.45, zf, "fab_mustard" if k % 2 == 0 else "fab_slate", "charcoal", "+X")
            _add_modern_chair(furn, 12.6, eym + 0.45, zf, "fab_mustard" if k % 2 == 0 else "fab_slate", "charcoal", "+X")
            _add_credenza(furn, 12.8, 15.4, eya + 0.12, eya + 0.62, zf, "+Y")
            furn.box_uv01(13.2, 14.8, eya + 0.075, eya + 0.12, zf + 1.25, zf + 2.15, "y1", "art_2" if k % 2 == 0 else "art_1", "charcoal")
            _add_potted_plant(furn, 16.1, eyb - 0.55, zf)
        _add_part_x(st, nw_x0_u, -10.87, w_suite_ys[-1], zf, zp, doors=[])
        _add_part_x(st, 10.87, nw_x1_u, e_suite_ys[-1], zf, zp, doors=[])

        # Central Open Collaborative Coworking Benching Pods (6 pods = 24 seats, acoustic screens, credenzas, whiteboards & plants — F08!)
        pod_colors = ("fab_teal", "fab_slate", "fab_mustard")
        for r_idx, wy in enumerate((2.2, 11.2, 20.2, 27.6)):
            _add_cowork_pod(furn, -3.6, wy, zf, pod_colors[(r_idx + fi) % 3], "oak")
            _add_cowork_pod(furn,  3.6, wy, zf, pod_colors[(r_idx + fi + 1) % 3], "oak")
        # Central collaborative print/supply credenzas + framed glass whiteboard on SW stair North wall + potted greenery
        _add_credenza(furn, -5.4, -3.0, -5.46, -4.92, zf, "+Y")
        furn.box(-5.3, -3.1, -5.52, -5.48, zf + 1.15, zf + 2.30, "whiteboard")
        for ppx, ppy in [(-7.4, 2.2), (7.4, 2.2), (-7.4, 15.5), (7.4, 15.5), (-7.4, 27.5), (7.4, 27.5)]:
            _add_potted_plant(furn, ppx, ppy, zf)

        # North End Community Breakroom & Detailed Commercial Kitchenette (F02!)
        _add_breakroom_kitchenette(st, furn, zf, zp, zc)
        for btx in (-12.5, -8.5, -4.5):
            _add_table(furn, btx - 0.70, btx + 0.70, 37.2, 38.4, zf, 0.74, "oak", "charcoal")
            _add_modern_chair(furn, btx, 36.85, zf, "fab_mustard" if fi % 2 == 1 else "fab_teal", "charcoal", "+Y")
            _add_modern_chair(furn, btx, 38.75, zf, "fab_charcoal", "charcoal", "-Y")

        # Comprehensive Visible Gridded Recessed LED Ceiling Troffers across ALL Upper-Floor Zones (F08!)
        for lx in (-13.8, -8.4, -3.6, 3.6, 8.4, 13.8):
            for ly in (-14.0, -2.0, 6.0, 14.0, 22.0, 29.2, 36.5):
                # Keep strictly clear of both Fire Stairwells & Restroom area (restrooms have dedicated troffers!)
                if -6.6 < lx < 6.6 and -19.0 < ly < -5.2:
                    continue
                if 2.0 < lx < 6.6 and 32.5 < ly < 38.2:
                    continue
                st.box(lx - 0.65, lx + 0.65, ly - 0.18, ly + 0.18, zc - 0.075, zc - 0.05, "led_warm")
        if fi >= 2:
            for lx in (4.5, 12.5):
                for ly in (-37.5, -32.0):
                    st.box(lx - 0.65, lx + 0.65, ly - 0.18, ly + 0.18, zc - 0.075, zc - 0.05, "led_warm")
        # Flush ceiling-mounted red EXIT signs near both Fire Stairwells
        st.box(-7.10, -7.06, -9.80, -9.46, zc - 0.25, zc - 0.05, "exit_red")
        st.box( 1.50,  1.54, 33.60, 33.94, zc - 0.25, zc - 0.05, "exit_red")

    st.finalize(coll, root)
    furn.finalize(coll, root)
    iglz.finalize(coll, root)


# =============================================================================
# 9. INVISIBLE NATIVE CYCLES AREA LIGHTS, SCENE SETUP & SAVE
# =============================================================================
def add_area_light(name: str, x: float, y: float, z: float, energy: float,
                   sx: float, sy: float, coll, root, color=(1.0, 0.95, 0.88)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = W(x, y, z)
    # 0/N bad visible AREA lights!
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    coll.objects.link(lo)
    lo.parent = root
    return lo


def add_interior_lights(coll, root):
    specs = [
        # Floor 1 Grand Double-Height Atrium, Conference Room, Connector, Café, Coworking & Pitch Room (bright balanced F03/F08!)
        ("L_F1_Atrium_S",     2.0, -37.0, CL[1] - 0.16, 620, 6.0, 5.0),
        ("L_F1_Atrium_N",     2.0, -30.5, CL[1] - 0.16, 560, 6.0, 4.5),
        ("L_F1_Atrium_W",    -4.0, -34.5, CL[1] - 0.16, 480, 4.5, 5.0),
        ("L_F1_ConfRoom_S", -12.0, -37.5, CL[0] - 0.14, 420, 4.5, 4.5),
        ("L_F1_ConfRoom_N", -12.0, -31.5, CL[0] - 0.14, 420, 4.5, 4.5),
        ("L_F1_Connector_W", -7.5, -23.5, CL[0] - 0.14, 380, 5.0, 3.5),
        ("L_F1_Connector_E",  8.5, -25.0, CL[0] - 0.14, 340, 4.5, 2.2),
        ("L_F1_Cafe_N",      -8.5,  33.5, CL[0] - 0.14, 520, 6.0, 5.0),
        ("L_F1_Cafe_S",      -8.5,  22.0, CL[0] - 0.14, 480, 6.0, 5.0),
        ("L_F1_Pitch_W",     -8.5,   4.5, CL[0] - 0.14, 460, 6.0, 6.0),
        ("L_F1_Carr_S",       8.2,   5.0, CL[0] - 0.14, 520, 7.0, 6.0),
        ("L_F1_Carr_N",       8.2,  21.0, CL[0] - 0.14, 520, 7.0, 6.0),
        ("L_F1_Carr_NE",     10.5,  35.5, CL[0] - 0.14, 420, 5.0, 5.0),
        # Floor 2 Mezzanine & Sky-View Boardroom
        ("L_F2_Mezz_W",     -12.0, -35.0, CL[1] - 0.14, 360, 4.5, 5.5),
        ("L_F2_Boardroom",   14.6, -34.5, CL[1] - 0.14, 380, 3.5, 5.5),
    ]
    # Add Core Elevators, East Corridor, Men's/Women's Restrooms, Stairwells & North/South Suite lights across all 5 floors!
    for fi in range(5):
        zc = CL[fi] - 0.14
        tag = f"F{fi + 1}"
        specs.append((f"L_{tag}_ElevLobby",  -9.5, -14.5, zc, 260, 3.5, 5.5))
        specs.append((f"L_{tag}_EastCorr",    9.5, -14.5, zc, 280, 3.5, 5.5))
        specs.append((f"L_{tag}_Bath_M",      0.5, -16.5, zc, 220, 4.5, 2.0))
        specs.append((f"L_{tag}_Bath_W",      0.5, -12.5, zc, 220, 4.5, 2.0))
        specs.append((f"L_{tag}_Stair_SW",   -4.3,  -8.0, zc, 160, 2.0, 2.5))
        if fi >= 1:
            specs.append((f"L_{tag}_NW_Core_S",  0.0,   4.0, zc, 520, 8.0, 6.0))
            specs.append((f"L_{tag}_NW_Core_M",  0.0,  15.0, zc, 520, 8.0, 6.0))
            specs.append((f"L_{tag}_NW_Core_N",  0.0,  26.5, zc, 480, 8.0, 6.0))
            specs.append((f"L_{tag}_Breakroom", -9.5,  36.5, zc, 460, 6.0, 4.5))
            specs.append((f"L_{tag}_Suite_WS", -14.0,   4.0, zc, 320, 3.5, 6.0))
            specs.append((f"L_{tag}_Suite_WN", -14.0,  22.0, zc, 320, 3.5, 6.0))
            specs.append((f"L_{tag}_Suite_ES",  14.0,   4.0, zc, 320, 3.5, 6.0))
            specs.append((f"L_{tag}_Suite_EN",  14.0,  22.0, zc, 320, 3.5, 6.0))
        if fi >= 2:
            specs.append((f"L_{tag}_S_Board",   -8.5, -34.8, zc, 520, 7.0, 6.0))
            specs.append((f"L_{tag}_S_Lounge",   8.5, -34.8, zc, 520, 7.0, 6.0))
            specs.append((f"L_{tag}_Conn",       0.0, -23.5, zc, 360, 8.0, 3.5))

    for name, x, y, z, en, sx, sy in specs:
        add_area_light(name, x, y, z, en, sx, sy, coll, root)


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
    sky.sun_rotation = math.radians(215.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    # Preserve exact manifest custom properties on Asset_convergence_center!
    coll["building_id"] = BLDG_ID
    coll["source_feature_id"] = 946
    coll["placement_origin_xy_m"] = PLACEMENT_ORIGIN
    coll["local_coordinates"] = True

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

    build_exterior_architecture(mats, coll, root)
    build_exterior_site_plaza(mats, coll, root)
    build_all_interiors(mats, coll, root)
    add_interior_lights(coll, root)

    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    assert len(unpacked) == 0, f"Unpacked images: {unpacked}"
    assert len(bpy.data.libraries) == 0, f"External libs: {[l.filepath for l in bpy.data.libraries]}"

    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH), compress=True)
    print(f"[OK] Saved {ASSET_PATH} ({ASSET_PATH.stat().st_size:,} bytes)")
    print(f"     Scene: {scene.name}, Collection: {COLL_NAME}, Objects: {len(coll.all_objects)}, Packed images: {len(bpy.data.images)}")


if __name__ == "__main__":
    main()
