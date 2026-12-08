"""Second-pass architectural builder for Rank 71:
Asian American and Asian Resource and Cultural Center (AAARCC)
915 Fifth Street, West Lafayette, IN 47906 (SE corner of Fifth St & Waldron St).

Preserves exact manifest export contract:
  - Asset:      modular/buildings/asian_american_resource_and_cultural_center.blend
  - Scene:      Building_asian_american_resource_and_cultural_center
  - Collection: Asset_asian_american_resource_and_cultural_center
  - Root Empty: AssetRoot_asian_american_resource_and_cultural_center at (0, 0, 0)
  - Coords:     local_coordinates=True centered at placement_origin_xy_m =
                [-335.25090182338033, 192.38045006796483] matching GIS FID 926.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except Exception:
    HAS_PIL = False

# ---------------------------------------------------------------------------
# 1. EXACT GIS FID 926 FOOTPRINT & LOCAL BUILDING FRAME
# ---------------------------------------------------------------------------
BUILDING_ID = "asian_american_resource_and_cultural_center"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

OUT_BLEND = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
GIS_PATH = os.path.join("audit", BUILDING_ID, "sources", "aaarcc_gis_feature_926.json")

LON_SCALE = 84810.60416539927
LAT_SCALE = 111040.0
ORIGIN_LON, ORIGIN_LAT = -86.9137, 40.4274

with open(GIS_PATH, "r", encoding="utf-8") as _f:
    _gis = json.load(_f)
_ring_ll = (_gis[0] if isinstance(_gis, list) else _gis)["geometry"]["rings"][0]
_ring_xy = [((p[0] - ORIGIN_LON) * LON_SCALE, (p[1] - ORIGIN_LAT) * LAT_SCALE) for p in _ring_ll]
_minx, _maxx = min(p[0] for p in _ring_xy), max(p[0] for p in _ring_xy)
_miny, _maxy = min(p[1] for p in _ring_xy), max(p[1] for p in _ring_xy)
ORIGIN_XY = ((_minx + _maxx) * 0.5, (_miny + _maxy) * 0.5)
GIS_LOCAL_RING = [(x - ORIGIN_XY[0], y - ORIGIN_XY[1]) for x, y in _ring_xy[:-1]]

# Building-aligned (u=East, v=North) frame rotated -0.1075 deg to match exact GIS North edge
_dx = GIS_LOCAL_RING[6][0] - GIS_LOCAL_RING[1][0]
_dy = GIS_LOCAL_RING[6][1] - GIS_LOCAL_RING[1][1]
THETA = math.atan2(_dy, _dx)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def to_local(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


# Exact GIS-derived architectural coordinates (meters)
U_SUN_W = -5.9878
U_MAIN_W = -3.1288
U_MAIN_E = 5.9840

V_MAIN_N = 4.3906
V_NBAY_N = 4.8523
U_NBAY_W, U_NBAY_E = -1.3202, 1.9449

V_SUN_N = 3.3943
V_SUN_S = -2.3828

V_MAIN_S = -3.4925
V_SBAY_S = -3.8880
U_SBAY_W, U_SBAY_E = -2.0314, 0.2611

U_SE_W = 1.1261
U_SE_STEP = 5.6333
V_SE_S = -4.8442
V_SE_STEP = -4.2461

# Vertical datums (calibrated from official Purdue front/corner photos & 6-in aerial)
T_EXT = 0.24
Z_PLINTH = 0.52
Z_F1 = 0.66
Z_C1 = 3.24
Z_F2 = 3.46
Z_C2 = 5.82

Z_EAVE_MAIN = 5.84
Z_EAVE_DORM = 6.12
V_RIDGE = 0.45
Z_RIDGE = 9.05

U_DORM_W = -1.78
U_DORM_E = 4.02

Z_SUN_ROOF = 3.44
U_SE_RIDGE = 3.48
Z_SE_RIDGE = 8.28
Z_SE_EAVE = 5.84


# ---------------------------------------------------------------------------
# 2. PROCEDURAL PBR MATERIALS + SELF-CONTAINED PACKED RGBA GRAPHICS
# ---------------------------------------------------------------------------
MATS: dict[str, bpy.types.Material] = {}


def _new_mat(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.ShaderNodeBsdfPrincipled]:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (320, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf


def _triplanar_hv(nt: bpy.types.NodeTree, scale_h: float = 1.0, scale_v: float = 1.0):
    """Normal-switched triplanar (H, V, 0) coordinates so Brick/Wave never stretch on X vs Y faces."""
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])

    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], ax.inputs[0])
    nt.links.new(sep_n.outputs["Y"], ay.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(ax.outputs["Value"], gt.inputs[0])
    nt.links.new(ay.outputs["Value"], gt.inputs[1])

    # Horizontal coordinate H = Y on X-facing walls else X
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(sep_p.outputs["X"], mix_h.inputs["A"])
    nt.links.new(sep_p.outputs["Y"], mix_h.inputs["B"])

    # Vertical coordinate V = Z (or Y on roof slopes if needed)
    mul_h = nt.nodes.new("ShaderNodeMath"); mul_h.operation = "MULTIPLY"; mul_h.inputs[1].default_value = scale_h
    mul_v = nt.nodes.new("ShaderNodeMath"); mul_v.operation = "MULTIPLY"; mul_v.inputs[1].default_value = scale_v
    nt.links.new(mix_h.outputs["Result"], mul_h.inputs[0])
    nt.links.new(sep_p.outputs["Z"], mul_v.inputs[0])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mul_h.outputs["Value"], comb.inputs["X"])
    nt.links.new(mul_v.outputs["Value"], comb.inputs["Y"])
    return comb.outputs["Vector"], tc.outputs["Object"]


def _make_simple_pbr(name: str, c0: tuple[float, float, float], c1: tuple[float, float, float] | None = None,
                     rough: float = 0.72, metal: float = 0.0, noise_scale: float = 14.0,
                     bump_strength: float = 0.05, ior: float = 1.45, spec: float = 0.5):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if c1 is None:
        bsdf.inputs["Base Color"].default_value = (*c0, 1.0)
        return m
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c0, 1.0)
    mix.inputs["B"].default_value = (*c1, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if bump_strength > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_straight_wood(name: str, c0: tuple[float, float, float], c1: tuple[float, float, float],
                        rough: float = 0.44, plank_grid: bool = False, grain_axis: str = "X"):
    """Natural straight anisotropic wood grain (ZERO wavy zebra ripples or corduroy stripes!)."""
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    if grain_axis == "X":
        mp.inputs["Scale"].default_value = (1.6, 18.0, 16.0)
    elif grain_axis == "Y":
        mp.inputs["Scale"].default_value = (18.0, 1.6, 16.0)
    else:
        mp.inputs["Scale"].default_value = (16.0, 16.0, 1.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.62
    ns.inputs["Distortion"].default_value = 0.12
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c0, 1.0)
    mix.inputs["B"].default_value = (*c1, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])

    if plank_grid:
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = 1.65
        br.inputs["Row Height"].default_value = 0.11
        br.inputs["Mortar Size"].default_value = 0.004
        br.inputs["Mortar Smooth"].default_value = 0.15
        br.inputs["Color1"].default_value = (*c0, 1.0)
        br.inputs["Color2"].default_value = (*c1, 1.0)
        br.inputs["Mortar"].default_value = (c0[0] * 0.42, c0[1] * 0.42, c0[2] * 0.42, 1.0)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs["Factor"].default_value = 0.58
        nt.links.new(mix.outputs["Result"], m2.inputs["A"])
        nt.links.new(br.outputs["Color"], m2.inputs["B"])
        nt.links.new(m2.outputs["Result"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.004
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.04; bp.inputs["Distance"].default_value = 0.003
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _pack_rgba_buf(name: str, w: int, h: int, buf: bytearray, rough: float = 0.44, emission: float = 0.0):
    """Pack pure-Python RGBA bytearray (top-to-bottom) directly into self-contained Blender image datablock."""
    img_name = f"{name}_Tex"
    # Flip top-to-bottom for Blender UV origin (bottom-left)
    flipped = bytearray(w * h * 4)
    row_bytes = w * 4
    for y in range(h):
        src = (h - 1 - y) * row_bytes
        dst = y * row_bytes
        flipped[dst:dst + row_bytes] = buf[src:src + row_bytes]
    bimg = bpy.data.images.new(img_name, width=w, height=h, alpha=True)
    bimg.pixels.foreach_set([c / 255.0 for c in flipped])
    bimg.pack()
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bimg
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


# Minimal crisp 5x7 uppercase/digit bitmap font for 100% pure-Python Blender-portable signage!
_FONT57 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "'": ["00100", "00100", "00000", "00000", "00000", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class Canvas:
    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int]):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        x0, x1 = max(0, min(self.w, int(x0))), max(0, min(self.w, int(x1)))
        y0, y1 = max(0, min(self.h, int(y0))), max(0, min(self.h, int(y1)))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for y in range(y0, y1):
            p = (y * self.w + x0) * 4
            self.buf[p:p + len(row)] = row

    def frame(self, x0: int, y0: int, x1: int, y1: int, t: int, col: tuple[int, int, int, int]):
        self.rect(x0, y0, x1, y0 + t, col)
        self.rect(x0, y1 - t, x1, y1, col)
        self.rect(x0, y0, x0 + t, y1, col)
        self.rect(x1 - t, y0, x1, y1, col)

    def circle(self, cx: int, cy: int, r: int, col: tuple[int, int, int, int], ring_w: int = 0):
        r2 = r * r
        ri2 = (r - ring_w) ** 2 if ring_w > 0 else -1
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dy2 = (y - cy) * (y - cy)
            for x in range(max(0, cx - r), min(self.w, cx + r + 1)):
                d2 = (x - cx) * (x - cx) + dy2
                if ri2 < d2 <= r2:
                    p = (y * self.w + x) * 4
                    self.buf[p:p + 4] = bytes(col)

    def text_center(self, cx: int, cy: int, txt: str, scale: int, col: tuple[int, int, int, int]):
        s = txt.upper()
        cw = 6 * scale
        tw = len(s) * cw - scale
        x0 = cx - tw // 2
        y0 = cy - (7 * scale) // 2
        for ci, ch in enumerate(s):
            glyph = _FONT57.get(ch, _FONT57[" "])
            gx = x0 + ci * cw
            for r_i, r_str in enumerate(glyph):
                for c_i, bit in enumerate(r_str):
                    if bit == "1":
                        self.rect(gx + c_i * scale, y0 + r_i * scale, gx + (c_i + 1) * scale, y0 + (r_i + 1) * scale, col)


def _create_packed_graphics():
    # 1. Official Purdue AAARCC Dark Green/Black Gold-Rimmed Plaque (ext_front2.jpg & corner yard sign!)
    c = Canvas(512, 256, (22, 28, 24, 255))
    c.frame(10, 10, 502, 246, 6, (198, 168, 92, 255))
    c.frame(20, 20, 492, 236, 2, (148, 124, 68, 255))
    c.text_center(256, 64, "PURDUE", 8, (226, 198, 124, 255))
    c.rect(72, 104, 440, 108, (198, 168, 92, 255))
    c.text_center(256, 144, "ASIAN AMERICAN AND ASIAN", 3, (238, 234, 218, 255))
    c.text_center(256, 188, "RESOURCE AND CULTURAL CENTER", 2, (238, 234, 218, 255))
    _pack_rgba_buf("AACC_Sign_Purdue", c.w, c.h, c.buf, rough=0.32)

    # 2. 2-Panel Outdoor Glass Bulletin Board (cork flyers left + colorful AAARCC HOURS chalkboard right!)
    c = Canvas(512, 320, (235, 232, 224, 255))
    c.rect(14, 14, 246, 306, (176, 140, 98, 255))
    c.rect(34, 34, 124, 156, (246, 244, 238, 255))
    c.rect(38, 40, 120, 64, (40, 92, 152, 255))
    for ly in range(74, 146, 12):
        c.rect(44, ly, 114, ly + 4, (110, 110, 110, 255))
    c.rect(142, 46, 230, 174, (252, 242, 202, 255))
    c.rect(148, 54, 224, 86, (186, 52, 42, 255))
    c.rect(54, 184, 204, 286, (240, 248, 240, 255))
    c.rect(266, 14, 498, 306, (30, 40, 42, 255))
    c.text_center(382, 58, "AAARCC", 5, (104, 212, 238, 255))
    c.text_center(382, 114, "HOURS", 5, (124, 228, 124, 255))
    c.text_center(382, 172, "MON-FRI 9AM-5PM", 2, (246, 244, 238, 255))
    c.text_center(382, 218, "915 FIFTH ST", 2, (248, 214, 108, 255))
    c.text_center(382, 264, "WELCOME ALL!", 2, (242, 168, 128, 255))
    _pack_rgba_buf("AACC_Bulletin_Board", c.w, c.h, c.buf, rough=0.22)

    # 3. Black-and-White Asian Botanical & Geometric Accent Wallpaper (int_dining_veggies3.jpg!)
    c = Canvas(512, 512, (240, 238, 232, 255))
    cell = 64
    for gy in range(8):
        for gx in range(8):
            x0, y0 = gx * cell, gy * cell
            cx, cy = x0 + cell // 2, y0 + cell // 2
            mode = (gx + gy * 3) % 4
            if mode == 0:
                c.rect(x0, y0, x0 + cell, y0 + cell, (26, 26, 28, 255))
                c.circle(cx, cy, 26, (236, 234, 228, 255), ring_w=3)
                c.circle(cx, cy, 12, (236, 234, 228, 255))
            elif mode == 1:
                c.frame(x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2, 2, (26, 26, 28, 255))
                c.circle(cx, cy, 24, (26, 26, 28, 255), ring_w=3)
                for ang in range(0, 360, 45):
                    px = cx + int(18 * math.cos(math.radians(ang)))
                    py = cy + int(18 * math.sin(math.radians(ang)))
                    c.circle(px, py, 5, (26, 26, 28, 255))
            elif mode == 2:
                for r in (28, 20, 12):
                    c.circle(cx, cy + 10, r, (26, 26, 28, 255), ring_w=2)
            else:
                c.frame(x0 + 4, y0 + 4, x0 + cell - 4, y0 + cell - 4, 2, (26, 26, 28, 255))
                for ang in range(0, 360, 60):
                    px = cx + int(15 * math.cos(math.radians(ang)))
                    py = cy + int(15 * math.sin(math.radians(ang)))
                    c.circle(px, py, 10, (26, 26, 28, 255), ring_w=2)
                c.circle(cx, cy, 7, (26, 26, 28, 255))
    _pack_rgba_buf("AACC_Wallpaper_Botanical", c.w, c.h, c.buf, rough=0.84)

    # 4. Vibrant Asian American Mural Print A (int_nook.jpg!)
    c = Canvas(384, 256, (24, 34, 48, 255))
    cols = [(232, 68, 54, 255), (246, 178, 42, 255), (42, 166, 188, 255), (236, 118, 56, 255), (84, 178, 92, 255), (178, 66, 142, 255)]
    for i in range(16):
        c.circle((i * 47 + 30) % 340 + 20, (i * 53 + 25) % 175 + 20, 28 + (i * 11) % 34, cols[i % len(cols)])
    c.rect(0, 198, 384, 256, (22, 34, 56, 255))
    c.text_center(192, 227, "FIND HOPE HERE - AAARCC", 2, (252, 238, 192, 255))
    _pack_rgba_buf("AACC_Mural_A", c.w, c.h, c.buf, rough=0.38)

    # 5. Vibrant Asian American Mural Print B
    c = Canvas(384, 256, (158, 208, 236, 255))
    c.rect(0, 130, 384, 256, (238, 172, 48, 255))
    c.rect(0, 178, 384, 256, (214, 58, 52, 255))
    c.rect(0, 216, 384, 256, (36, 78, 134, 255))
    for cx, cy, col in [(86, 128, (252, 224, 82, 255)), (192, 108, (64, 192, 164, 255)), (298, 132, (242, 114, 158, 255))]:
        c.circle(cx, cy, 38, col)
    _pack_rgba_buf("AACC_Mural_B", c.w, c.h, c.buf, rough=0.38)

    # 6. Conference Room Graphic Posters (int_conference_room.jpg!)
    c = Canvas(256, 350, (86, 182, 132, 255))
    c.frame(10, 10, 246, 340, 8, (244, 214, 72, 255))
    c.circle(128, 136, 72, (234, 96, 52, 255))
    c.circle(128, 130, 46, (248, 204, 152, 255))
    c.rect(24, 258, 232, 316, (28, 50, 60, 255))
    c.text_center(128, 287, "GENIUS", 4, (246, 224, 108, 255))
    _pack_rgba_buf("AACC_Conf_Poster_A", c.w, c.h, c.buf, rough=0.40)

    c = Canvas(256, 350, (218, 62, 44, 255))
    c.frame(10, 10, 246, 340, 8, (248, 226, 146, 255))
    c.circle(128, 136, 74, (246, 196, 62, 255))
    c.circle(128, 136, 40, (38, 66, 116, 255))
    c.rect(24, 258, 232, 316, (24, 30, 42, 255))
    c.text_center(128, 287, "WE STAND", 3, (250, 242, 224, 255))
    _pack_rgba_buf("AACC_Conf_Poster_B", c.w, c.h, c.buf, rough=0.40)

    # 7. IT Computer Lab Monitor Dark-UI Screen
    c = Canvas(320, 200, (20, 26, 36, 255))
    c.rect(0, 0, 320, 26, (14, 18, 26, 255))
    c.rect(8, 5, 110, 21, (207, 185, 145, 255))
    c.text_center(63, 13, "PURDUE ITAP", 1, (18, 20, 24, 255))
    c.rect(14, 36, 196, 182, (32, 42, 56, 255))
    for y in range(48, 170, 16):
        c.rect(24, y, 100 + (y * 29) % 80, y + 7, (108, 178, 224, 255))
    c.rect(210, 36, 306, 104, (40, 52, 70, 255))
    c.rect(210, 114, 306, 182, (36, 56, 50, 255))
    _pack_rgba_buf("AACC_IT_Screen", c.w, c.h, c.buf, rough=0.18, emission=1.15)

    # 8. Crisp Vertical '9 1 5' House Numbers Plaque beside front door (ext_front2.jpg!)
    c = Canvas(96, 288, (238, 236, 228, 255))
    c.text_center(48, 54, "9", 8, (24, 26, 28, 255))
    c.text_center(48, 144, "1", 8, (24, 26, 28, 255))
    c.text_center(48, 234, "5", 8, (24, 26, 28, 255))
    _pack_rgba_buf("AACC_HouseNum_915", c.w, c.h, c.buf, rough=0.40)

    # 9. Crisp Blue & White ADA Accessible Restroom Plaque w/ Wheelchair Icon & Braille (int_dining_veggies1.jpg!)
    c = Canvas(256, 320, (24, 92, 168, 255))
    c.frame(12, 12, 244, 308, 6, (242, 244, 248, 255))
    # White international wheelchair accessibility pictogram
    wht = (244, 246, 250, 255)
    c.circle(118, 66, 16, wht)                      # Head
    c.rect(112, 86, 128, 152, wht)                  # Torso
    c.rect(112, 112, 166, 126, wht)                 # Arm
    c.rect(112, 140, 174, 156, wht)                 # Thigh / Seat
    c.rect(158, 140, 174, 204, wht)                 # Lower leg
    c.rect(158, 192, 188, 206, wht)                 # Footrest
    c.circle(116, 174, 44, wht, ring_w=12)          # Rear wheel
    c.text_center(128, 250, "RESTROOM", 3, wht)
    for bx in range(72, 190, 14):
        c.circle(bx, 282, 3, (196, 218, 244, 255))
    _pack_rgba_buf("AACC_ADA_Sign", c.w, c.h, c.buf, rough=0.34)


def build_materials():
    # Exterior 1927 Colonial White Clapboard Siding (pure Z-axis horizontal lap bands — ZERO vertical seam lines!)
    m, nt, bsdf = _new_mat("AACC_Siding_White")
    bsdf.inputs["Roughness"].default_value = 0.62
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mul_z = nt.nodes.new("ShaderNodeMath"); mul_z.operation = "MULTIPLY"; mul_z.inputs[1].default_value = 1.0 / 0.145
    nt.links.new(sep.outputs["Z"], mul_z.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mul_z.outputs["Value"], fr.inputs[0])

    # Subtle beveled lap-shadow color ramp across each 14.5 cm horizontal clapboard course
    cr_col = nt.nodes.new("ShaderNodeValToRGB")
    elts = cr_col.color_ramp.elements
    elts[0].position = 0.00; elts[0].color = (0.37, 0.36, 0.34, 1.0)
    elts[1].position = 0.09; elts[1].color = (0.66, 0.65, 0.62, 1.0)
    e2 = cr_col.color_ramp.elements.new(0.16); e2.color = (0.72, 0.71, 0.68, 1.0)
    e3 = cr_col.color_ramp.elements.new(1.00); e3.color = (0.68, 0.67, 0.64, 1.0)
    nt.links.new(fr.outputs["Value"], cr_col.inputs["Fac"])

    # Fine painted horizontal wood-grain variation
    mp_n = nt.nodes.new("ShaderNodeMapping")
    mp_n.inputs["Scale"].default_value = (1.5, 1.5, 24.0)
    nt.links.new(tc.outputs["Object"], mp_n.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(mp_n.outputs["Vector"], ns.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"; mix_c.inputs["Factor"].default_value = 0.08
    nt.links.new(cr_col.outputs["Color"], mix_c.inputs["A"])
    mix_c.inputs["B"].default_value = (0.62, 0.61, 0.58, 1.0)
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    # Horizontal lap-edge bump profile (crisp bottom shadow lip, gently sloped lap face)
    cr_bmp = nt.nodes.new("ShaderNodeValToRGB")
    be = cr_bmp.color_ramp.elements
    be[0].position = 0.00; be[0].color = (0.0, 0.0, 0.0, 1.0)
    be[1].position = 0.09; be[1].color = (0.85, 0.85, 0.85, 1.0)
    be2 = cr_bmp.color_ramp.elements.new(1.00); be2.color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(fr.outputs["Value"], cr_bmp.inputs["Fac"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(cr_bmp.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Matte Dark Charcoal Architectural Asphalt Shingles (eave-parallel horizontal courses + fine granular texture!)
    m, nt, bsdf = _new_mat("AACC_Roof_Shingle")
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["IOR"].default_value = 1.12
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sepn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sepn.inputs["Vector"])
    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"
    nt.links.new(sepn.outputs["X"], ax.inputs[0]); nt.links.new(sepn.outputs["Y"], ay.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(ax.outputs["Value"], gt.inputs[0]); nt.links.new(ay.outputs["Value"], gt.inputs[1])
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(sep.outputs["X"], mix_h.inputs["A"]); nt.links.new(sep.outputs["Y"], mix_h.inputs["B"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_h.outputs["Result"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.28
    br.inputs["Row Height"].default_value = 0.115
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Mortar Smooth"].default_value = 0.25
    br.inputs["Color1"].default_value = (0.026, 0.028, 0.032, 1.0)
    br.inputs["Color2"].default_value = (0.017, 0.019, 0.022, 1.0)
    br.inputs["Mortar"].default_value = (0.010, 0.011, 0.013, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    # Fine asphalt mineral granule noise blended over shingle tabs for photorealism
    ns_gr = nt.nodes.new("ShaderNodeTexNoise")
    ns_gr.inputs["Scale"].default_value = 65.0
    ns_gr.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_gr.inputs["Vector"])
    mix_sh = nt.nodes.new("ShaderNodeMix"); mix_sh.data_type = "RGBA"; mix_sh.inputs["Factor"].default_value = 0.18
    nt.links.new(br.outputs["Color"], mix_sh.inputs["A"])
    mix_sh.inputs["B"].default_value = (0.022, 0.024, 0.028, 1.0)
    nt.links.new(mix_sh.outputs["Result"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.42
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Red Running-Bond Chimney & Fireplace Brick (triplanar HV!)
    m, nt, bsdf = _new_mat("AACC_Brick_Chimney")
    bsdf.inputs["Roughness"].default_value = 0.86
    hv, _ = _triplanar_hv(nt, 1.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.215
    br.inputs["Row Height"].default_value = 0.070
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Color1"].default_value = (0.28, 0.088, 0.056, 1.0)
    br.inputs["Color2"].default_value = (0.19, 0.058, 0.036, 1.0)
    br.inputs["Mortar"].default_value = (0.50, 0.48, 0.44, 1.0)
    nt.links.new(hv, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.42; bp.inputs["Distance"].default_value = 0.010
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Exterior Trim, Sunroom Brown Membrane, Foundation, Concrete, Metal, Glass
    _make_simple_pbr("AACC_Trim_White", (0.76, 0.75, 0.72), (0.72, 0.71, 0.68), rough=0.40, noise_scale=22.0, bump_strength=0.02)
    _make_simple_pbr("AACC_Roof_Sunroom", (0.088, 0.048, 0.036), (0.064, 0.035, 0.026), rough=0.92, ior=1.12, spec=0.03, noise_scale=10.0, bump_strength=0.08)
    _make_simple_pbr("AACC_Foundation_Stone", (0.39, 0.38, 0.35), (0.31, 0.30, 0.28), rough=0.90, noise_scale=18.0, bump_strength=0.14)
    _make_simple_pbr("AACC_Concrete", (0.46, 0.45, 0.42), (0.39, 0.38, 0.35), rough=0.92, noise_scale=16.0, bump_strength=0.12)
    _make_simple_pbr("AACC_Metal_Dark", (0.045, 0.048, 0.052), (0.030, 0.032, 0.036), rough=0.36, metal=0.72, noise_scale=30.0, bump_strength=0.02)
    _make_simple_pbr("AACC_Metal_Galv", (0.48, 0.50, 0.52), (0.38, 0.40, 0.42), rough=0.35, metal=0.82, noise_scale=24.0, bump_strength=0.03)
    _make_simple_pbr("AACC_Chrome", (0.76, 0.78, 0.80), rough=0.14, metal=0.95)
    _make_simple_pbr("AACC_Brass", (0.68, 0.50, 0.20), rough=0.28, metal=0.88)

    # Clear Single-Sheet Architectural Glazing + Lantern Lens
    for gname, alpha_v in (("AACC_Glass", 0.22), ("AACC_Lantern_Lens", 0.16)):
        m, nt, bsdf = _new_mat(gname)
        bsdf.inputs["Base Color"].default_value = (0.88, 0.94, 0.97, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["IOR"].default_value = 1.48
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = 0.88
        bsdf.inputs["Alpha"].default_value = alpha_v

    # Mirror
    _make_simple_pbr("AACC_Mirror", (0.86, 0.88, 0.90), rough=0.02, metal=0.98)

    # Interior Plaster, Ceiling, Flooring, Tile
    _make_simple_pbr("AACC_Wall_Cream", (0.68, 0.64, 0.56), (0.64, 0.60, 0.52), rough=0.88, noise_scale=12.0, bump_strength=0.025)
    _make_simple_pbr("AACC_Wall_KitchenTaupe", (0.33, 0.26, 0.15), (0.29, 0.23, 0.13), rough=0.84, noise_scale=14.0, bump_strength=0.03)
    _make_simple_pbr("AACC_Wall_NookBeige", (0.58, 0.53, 0.41), (0.54, 0.49, 0.38), rough=0.86, noise_scale=12.0, bump_strength=0.025)
    _make_simple_pbr("AACC_Ceiling_White", (0.80, 0.79, 0.76), (0.77, 0.76, 0.73), rough=0.92, noise_scale=10.0, bump_strength=0.02)
    _make_simple_pbr("AACC_Enamel_White", (0.78, 0.77, 0.74), rough=0.34)
    _make_simple_pbr("AACC_Porcelain", (0.86, 0.86, 0.85), rough=0.14)

    # Kitchen & Bath Ceramic Tile Grid
    for tname, c1, c2, sz in (
        ("AACC_Tile_Kitchen", (0.68, 0.66, 0.61), (0.63, 0.61, 0.56), 0.32),
        ("AACC_Tile_Bath", (0.78, 0.79, 0.80), (0.72, 0.74, 0.75), 0.22),
    ):
        m, nt, bsdf = _new_mat(tname)
        bsdf.inputs["Roughness"].default_value = 0.26
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.0
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = sz
        br.inputs["Row Height"].default_value = sz
        br.inputs["Mortar Size"].default_value = 0.008
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (0.42, 0.42, 0.40, 1.0)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.004
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Natural Straight Wood Shaders (1927 Honey Oak Floor, Mahogany, Butcher Block, Walnut, Oak Furniture)
    _make_straight_wood("AACC_Floor_Oak", (0.34, 0.17, 0.065), (0.24, 0.115, 0.042), rough=0.38, plank_grid=True, grain_axis="X")
    _make_straight_wood("AACC_Wood_HoneyOak", (0.38, 0.20, 0.085), (0.28, 0.14, 0.055), rough=0.40, grain_axis="X")
    _make_straight_wood("AACC_Wood_Mahogany", (0.20, 0.055, 0.032), (0.12, 0.032, 0.018), rough=0.32, grain_axis="X")
    _make_straight_wood("AACC_Wood_ButcherBlock", (0.32, 0.18, 0.08), (0.22, 0.12, 0.05), rough=0.46, grain_axis="X")
    _make_straight_wood("AACC_Wood_DarkWalnut", (0.13, 0.075, 0.042), (0.08, 0.045, 0.025), rough=0.42, grain_axis="X")

    # Upholstery, Rugs, Cultural Accents, Appliances, Plants
    _make_simple_pbr("AACC_Leather_White", (0.76, 0.74, 0.70), (0.70, 0.68, 0.64), rough=0.42, noise_scale=30.0, bump_strength=0.02)
    _make_simple_pbr("AACC_Fabric_Grey", (0.50, 0.50, 0.47), (0.38, 0.38, 0.36), rough=0.88, noise_scale=65.0, bump_strength=0.09)
    _make_simple_pbr("AACC_Rug_SageGrey", (0.24, 0.25, 0.22), (0.16, 0.17, 0.15), rough=0.95, noise_scale=85.0, bump_strength=0.14)
    _make_simple_pbr("AACC_Mesh_Black", (0.035, 0.038, 0.042), (0.022, 0.024, 0.028), rough=0.78, noise_scale=95.0, bump_strength=0.06)
    _make_simple_pbr("AACC_Cloth_Black", (0.025, 0.025, 0.028), (0.018, 0.018, 0.020), rough=0.90, noise_scale=40.0, bump_strength=0.04)
    _make_simple_pbr("AACC_Mat_Dark", (0.030, 0.030, 0.032), (0.018, 0.018, 0.020), rough=0.95, noise_scale=70.0, bump_strength=0.12)
    _make_simple_pbr("AACC_Drum_Black", (0.028, 0.026, 0.026), rough=0.24)
    _make_simple_pbr("AACC_Drum_Red", (0.52, 0.035, 0.028), rough=0.35)
    _make_simple_pbr("AACC_Drum_Head", (0.64, 0.52, 0.34), (0.54, 0.42, 0.26), rough=0.68, noise_scale=28.0, bump_strength=0.05)
    _make_simple_pbr("AACC_Firebox_Black", (0.018, 0.018, 0.020), rough=0.95)
    _make_simple_pbr("AACC_TV_Screen", (0.015, 0.017, 0.020), rough=0.08, spec=0.6)
    _make_simple_pbr("AACC_Stainless", (0.56, 0.58, 0.60), rough=0.26, metal=0.88)
    _make_simple_pbr("AACC_Fridge_Charcoal", (0.085, 0.090, 0.098), rough=0.30, metal=0.65)
    _make_simple_pbr("AACC_ADA_Blue", (0.035, 0.14, 0.44), rough=0.38)
    _make_simple_pbr("AACC_Cart_Purple", (0.34, 0.22, 0.48), rough=0.45)
    _make_simple_pbr("AACC_Wicker", (0.44, 0.30, 0.14), (0.32, 0.20, 0.09), rough=0.85, noise_scale=55.0, bump_strength=0.14)
    _make_simple_pbr("AACC_Foliage_Green", (0.065, 0.22, 0.045), (0.12, 0.32, 0.070), rough=0.62, noise_scale=22.0, bump_strength=0.08)
    _make_simple_pbr("AACC_Soil_Dark", (0.06, 0.04, 0.025), rough=0.95)
    _make_simple_pbr("AACC_Red_Knob", (0.58, 0.04, 0.03), rough=0.30)

    # Colorful Prayer Flags & Book Spines
    for nm, col in (
        ("AACC_Flag_Red", (0.64, 0.08, 0.07)),
        ("AACC_Flag_Yellow", (0.78, 0.62, 0.08)),
        ("AACC_Flag_Blue", (0.09, 0.36, 0.58)),
        ("AACC_Flag_Green", (0.14, 0.52, 0.18)),
        ("AACC_Flag_Orange", (0.76, 0.28, 0.06)),
        ("AACC_Book_0", (0.52, 0.08, 0.08)),
        ("AACC_Book_1", (0.08, 0.20, 0.46)),
        ("AACC_Book_2", (0.10, 0.34, 0.16)),
        ("AACC_Book_3", (0.62, 0.46, 0.10)),
        ("AACC_Book_4", (0.38, 0.14, 0.44)),
        ("AACC_Book_5", (0.68, 0.24, 0.10)),
    ):
        _make_simple_pbr(nm, col, rough=0.72)

    # Emissive Luminaires
    for nm, col, stren in (
        ("AACC_Light_Warm", (1.0, 0.90, 0.72), 6.5),
        ("AACC_Light_Cool", (0.94, 0.97, 1.0), 6.0),
    ):
        m, nt, bsdf = _new_mat(nm)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = stren
        bsdf.inputs["Roughness"].default_value = 0.2

    _create_packed_graphics()


# ---------------------------------------------------------------------------
# 3. UV-ALIGNED BMESH BUILDER
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_names: list[str] = []
        self.mat_map: dict[str, int] = {}

    def midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_names)
            self.mat_names.append(mat_name)
        return self.mat_map[mat_name]

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat_name: str, face_mats: dict[int, str] | None = None):
        if u1 <= u0 or v1 <= v0 or z1 <= z0:
            return
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0)),
            self.bm.verts.new(to_local(u1, v0, z0)),
            self.bm.verts.new(to_local(u1, v1, z0)),
            self.bm.verts.new(to_local(u0, v1, z0)),
            self.bm.verts.new(to_local(u0, v0, z1)),
            self.bm.verts.new(to_local(u1, v0, z1)),
            self.bm.verts.new(to_local(u1, v1, z1)),
            self.bm.verts.new(to_local(u0, v1, z1)),
        ]
        # 0:-Z, 1:+Z, 2:-V(South), 3:+V(North), 4:-U(West), 5:+U(East)
        defs = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
            (1, 2, 6, 5),
        ]
        for fi, idx in enumerate(defs):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = self.midx(face_mats[fi]) if (face_mats and fi in face_mats) else mi

    def add_quad(self, pts_uvz: list[tuple[float, float, float]], mat_name: str,
                 uvs: list[tuple[float, float]] | None = None):
        mi = self.midx(mat_name)
        vs = [self.bm.verts.new(to_local(u, v, z)) for u, v, z in pts_uvz]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uvs:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_name: str,
                  raw_xy: bool = False, smooth_sides: bool = False):
        mi = self.midx(mat_name)
        conv = (lambda x, y, z: Vector((x, y, z))) if raw_xy else to_local
        bot = [self.bm.verts.new(conv(u, v, z0)) for u, v in poly_uv]
        top = [self.bm.verts.new(conv(u, v, z1)) for u, v in poly_uv]
        n = len(poly_uv)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = smooth_sides
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi

    def add_rounded_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                        mat_name: str, bevel_w: float = 0.032, segs: int = 3):
        """Smooth beveled rectangular cushion/armrest (ZERO boxy stepped caps or sharp creases!)."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0)),
            self.bm.verts.new(to_local(u1, v0, z0)),
            self.bm.verts.new(to_local(u1, v1, z0)),
            self.bm.verts.new(to_local(u0, v1, z0)),
            self.bm.verts.new(to_local(u0, v0, z1)),
            self.bm.verts.new(to_local(u1, v0, z1)),
            self.bm.verts.new(to_local(u1, v1, z1)),
            self.bm.verts.new(to_local(u0, v1, z1)),
        ]
        defs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
        faces = []
        edges = set()
        for idx in defs:
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi
            f.smooth = True
            faces.append(f)
            for e in f.edges:
                edges.add(e)
        bw = min(bevel_w, 0.35 * min(u1 - u0, v1 - v0, z1 - z0))
        ret = bmesh.ops.bevel(self.bm, geom=list(edges), offset=bw, segments=segs, profile=0.5,
                              affect="EDGES", clamp_overlap=True)
        for f in ret.get("faces", []):
            f.material_index = mi
            f.smooth = True

    def add_cyl(self, uc: float, vc: float, z0: float, z1: float, r0: float, r1: float,
                segs: int, mat_name: str, smooth: bool = True):
        mi = self.midx(mat_name)
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(to_local(uc + r0 * ca, vc + r0 * sa, z0)))
            top.append(self.bm.verts.new(to_local(uc + r1 * ca, vc + r1 * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = smooth
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi

    def add_ellipsoid(self, uc: float, vc: float, zc: float, ru: float, rv: float, rz: float,
                      mat_name: str, u_segs: int = 16, v_rings: int = 10):
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=u_segs, v_segments=v_rings, radius=1.0)
        vset = set(ret["verts"])
        for v in ret["verts"]:
            v.co = to_local(uc + v.co.x * ru, vc + v.co.y * rv, zc + v.co.z * rz)
        for v in ret["verts"]:
            for f in v.link_faces:
                if all(fv in vset for fv in f.verts):
                    f.material_index = mi
                    f.smooth = True

    def add_sloped_prism_u(self, u0: float, u1: float, v0: float, v1: float,
                           z0_bot: float, z0_top: float, z1_bot: float, z1_top: float, mat_name: str):
        """Prism sloping along U (from u0 to u1) across v0..v1."""
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0_bot)),
            self.bm.verts.new(to_local(u1, v0, z1_bot)),
            self.bm.verts.new(to_local(u1, v1, z1_bot)),
            self.bm.verts.new(to_local(u0, v1, z0_bot)),
            self.bm.verts.new(to_local(u0, v0, z0_top)),
            self.bm.verts.new(to_local(u1, v0, z1_top)),
            self.bm.verts.new(to_local(u1, v1, z1_top)),
            self.bm.verts.new(to_local(u0, v1, z0_top)),
        ]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi

    def add_sloped_prism_v(self, u0: float, u1: float, v0: float, z0_bot: float, z0_top: float,
                           v1: float, z1_bot: float, z1_top: float, mat_name: str):
        """Prism sloping along V (from v0 to v1) across u0..u1."""
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0_bot)),
            self.bm.verts.new(to_local(u1, v0, z0_bot)),
            self.bm.verts.new(to_local(u1, v1, z1_bot)),
            self.bm.verts.new(to_local(u0, v1, z1_bot)),
            self.bm.verts.new(to_local(u0, v0, z0_top)),
            self.bm.verts.new(to_local(u1, v0, z0_top)),
            self.bm.verts.new(to_local(u1, v1, z1_top)),
            self.bm.verts.new(to_local(u0, v1, z1_top)),
        ]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi

    def add_gable_v(self, u0: float, u1: float, v_a: float, v_b: float, v_peak: float,
                    z_base: float, z_peak: float, mat_name: str, inner_mat: str | None = None, normal_sign: float = 1.0):
        """Solid triangular gable prism on an East/West wall (extruded along U from u0 to u1)."""
        mi = self.midx(mat_name)
        mi_in = self.midx(inner_mat) if inner_mat else mi
        p0 = [self.bm.verts.new(to_local(u0, v_a, z_base)),
              self.bm.verts.new(to_local(u0, v_b, z_base)),
              self.bm.verts.new(to_local(u0, v_peak, z_peak))]
        p1 = [self.bm.verts.new(to_local(u1, v_a, z_base)),
              self.bm.verts.new(to_local(u1, v_b, z_base)),
              self.bm.verts.new(to_local(u1, v_peak, z_peak))]
        f_w = self.bm.faces.new([p0[0], p0[2], p0[1]])
        f_e = self.bm.faces.new([p1[0], p1[1], p1[2]])
        f_w.material_index = mi if normal_sign < 0 else mi_in
        f_e.material_index = mi if normal_sign > 0 else mi_in
        for a, b in ((0, 1), (1, 2), (2, 0)):
            f = self.bm.faces.new([p0[a], p0[b], p1[b], p1[a]])
            f.material_index = mi

    def add_gable_u(self, u_a: float, u_b: float, u_peak: float, v0: float, v1: float,
                    z_base: float, z_peak: float, mat_name: str, inner_mat: str | None = None, normal_sign: float = 1.0):
        """Solid triangular gable prism on a North/South wall (extruded along V from v0 to v1)."""
        mi = self.midx(mat_name)
        mi_in = self.midx(inner_mat) if inner_mat else mi
        p0 = [self.bm.verts.new(to_local(u_a, v0, z_base)),
              self.bm.verts.new(to_local(u_b, v0, z_base)),
              self.bm.verts.new(to_local(u_peak, v0, z_peak))]
        p1 = [self.bm.verts.new(to_local(u_a, v1, z_base)),
              self.bm.verts.new(to_local(u_b, v1, z_base)),
              self.bm.verts.new(to_local(u_peak, v1, z_peak))]
        f_s = self.bm.faces.new([p0[0], p0[1], p0[2]])
        f_n = self.bm.faces.new([p1[0], p1[2], p1[1]])
        f_s.material_index = mi if normal_sign < 0 else mi_in
        f_n.material_index = mi if normal_sign > 0 else mi_in
        for a, b in ((0, 1), (1, 2), (2, 0)):
            f = self.bm.faces.new([p0[a], p1[a], p1[b], p0[b]])
            f.material_index = mi

    def add_wall_u_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, normal_sign: float = 1.0,
                           cap_neg_inner: bool = False, cap_pos_inner: bool = False):
        """Wall running along U with rectangular punched openings and optional distinct interior face material."""
        us = sorted({u0, u1} | {max(u0, min(u1, o[0])) for o in openings} | {max(u0, min(u1, o[1])) for o in openings})
        zs = sorted({z0, z1} | {max(z0, min(z1, o[2])) for o in openings} | {max(z0, min(z1, o[3])) for o in openings})
        base_fm = ({2: inner_mat} if normal_sign > 0 else {3: inner_mat}) if inner_mat else None
        for i in range(len(us) - 1):
            ua, ub = us[i], us[i + 1]
            if ub - ua < 1e-4:
                continue
            um = 0.5 * (ua + ub)
            for j in range(len(zs) - 1):
                za, zb = zs[j], zs[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < um < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                if base_fm is not None:
                    fm = dict(base_fm)
                    if ua > u0 + 1e-4 or cap_neg_inner:
                        fm[4] = inner_mat
                    if ub < u1 - 1e-4 or cap_pos_inner:
                        fm[5] = inner_mat
                    if za > z0 + 1e-4:
                        fm[0] = inner_mat
                    if zb < z1 - 1e-4:
                        fm[1] = inner_mat
                else:
                    fm = None
                self.add_box(ua, ub, v0, v1, za, zb, mat_name, face_mats=fm)

    def add_wall_v_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, normal_sign: float = 1.0,
                           cap_neg_inner: bool = False, cap_pos_inner: bool = False):
        """Wall running along V with rectangular punched openings and optional distinct interior face material."""
        vs = sorted({v0, v1} | {max(v0, min(v1, o[0])) for o in openings} | {max(v0, min(v1, o[1])) for o in openings})
        zs = sorted({z0, z1} | {max(z0, min(z1, o[2])) for o in openings} | {max(z0, min(z1, o[3])) for o in openings})
        base_fm = ({4: inner_mat} if normal_sign > 0 else {5: inner_mat}) if inner_mat else None
        for i in range(len(vs) - 1):
            va, vb = vs[i], vs[i + 1]
            if vb - va < 1e-4:
                continue
            vm = 0.5 * (va + vb)
            for j in range(len(zs) - 1):
                za, zb = zs[j], zs[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < vm < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                if base_fm is not None:
                    fm = dict(base_fm)
                    if va > v0 + 1e-4 or cap_neg_inner:
                        fm[2] = inner_mat
                    if vb < v1 - 1e-4 or cap_pos_inner:
                        fm[3] = inner_mat
                    if za > z0 + 1e-4:
                        fm[0] = inner_mat
                    if zb < z1 - 1e-4:
                        fm[1] = inner_mat
                else:
                    fm = None
                self.add_box(u0, u1, va, vb, za, zb, mat_name, face_mats=fm)

    def to_object(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mn in self.mat_names:
            me.materials.append(MATS[mn])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ---------------------------------------------------------------------------
# 4. ARCHITECTURAL WINDOWS, DOORS & GRAPHICS HELPERS (ZERO COPLANAR OVERLAP)
# ---------------------------------------------------------------------------
def add_window_u(b: UVBuilder, uc: float, w: float, v_ext: float, n_sign: float, z0: float, z1: float,
                 wall_t: float = T_EXT, mulled: int = 1, upper_grid: tuple[int, int] = (3, 2)):
    """Authentic 1927 6-over-1 Colonial Revival double-hung sash window (or mulled bank) along U.
    Fully wraps interior reveal in white wood trim (ZERO raw clapboard visible indoors) with single-sheet glazing."""
    v_in = v_ext - n_sign * wall_t
    va, vb = min(v_ext, v_in), max(v_ext, v_in)
    u0, u1 = uc - 0.5 * w, uc + 0.5 * w
    # Perimeter reveal casing (non-overlapping corner joints -> ZERO gray corner squares!)
    ct = 0.048
    b.add_box(u0 + 0.010, u1 - 0.010, va - 0.014, vb + 0.014, z0 + 0.010, z0 + ct, "AACC_Trim_White")
    b.add_box(u0 + 0.010, u1 - 0.010, va - 0.014, vb + 0.014, z1 - ct, z1 - 0.010, "AACC_Trim_White")
    b.add_box(u0 + 0.010, u0 + ct, va - 0.014, vb + 0.014, z0 + ct + 0.002, z1 - ct - 0.002, "AACC_Trim_White")
    b.add_box(u1 - ct, u1 - 0.010, va - 0.014, vb + 0.014, z0 + ct + 0.002, z1 - ct - 0.002, "AACC_Trim_White")
    # Exterior & interior projecting wood architrave casings + sill (clean butt joints, ZERO coplanar corner squares!)
    for side_v, s_dir in ((v_ext, n_sign), (v_in, -n_sign)):
        ov0 = side_v + s_dir * 0.006
        ov1 = side_v + s_dir * 0.036
        sv0, sv1 = min(ov0, ov1), max(ov0, ov1)
        b.add_box(u0 - 0.075, u0 + 0.035, sv0, sv1, z0 + 0.017, z1 - 0.017, "AACC_Trim_White")
        b.add_box(u1 - 0.035, u1 + 0.075, sv0, sv1, z0 + 0.017, z1 - 0.017, "AACC_Trim_White")
        b.add_box(u0 - 0.085, u1 + 0.085, sv0, sv1, z1 - 0.015, z1 + 0.095, "AACC_Trim_White")
        # Projecting sill & apron
        sp0, sp1 = min(side_v + s_dir * 0.006, side_v + s_dir * 0.068), max(side_v + s_dir * 0.006, side_v + s_dir * 0.068)
        b.add_box(u0 - 0.09, u1 + 0.09, sp0, sp1, z0 - 0.045, z0 + 0.015, "AACC_Trim_White")

    # Mulled sub-units (1, 3, etc.)
    inner_u0, inner_u1 = u0 + ct, u1 - ct
    inner_z0, inner_z1 = z0 + ct, z1 - ct
    mull_w = 0.065 if mulled > 1 else 0.0
    unit_w = (inner_u1 - inner_u0 - mull_w * (mulled - 1)) / mulled
    v_glass = 0.5 * (va + vb)
    zm = 0.5 * (inner_z0 + inner_z1)

    for k in range(mulled):
        su0 = inner_u0 + k * (unit_w + mull_w)
        su1 = su0 + unit_w
        if k > 0:
            b.add_box(su0 - mull_w, su0, va + 0.01, vb - 0.01, inner_z0, inner_z1, "AACC_Trim_White")
        # Sash rails & stiles
        st = 0.034
        b.add_box(su0, su0 + st, v_glass - 0.026, v_glass + 0.026, inner_z0, inner_z1, "AACC_Trim_White")
        b.add_box(su1 - st, su1, v_glass - 0.026, v_glass + 0.026, inner_z0, inner_z1, "AACC_Trim_White")
        b.add_box(su0 + st, su1 - st, v_glass - 0.028, v_glass + 0.028, zm - 0.020, zm + 0.020, "AACC_Trim_White")
        # Upper sash 6-lite colonial muntins (3x2 grid)
        gx, gz = upper_grid
        for ix in range(1, gx):
            mu = su0 + st + ix * (unit_w - 2 * st) / gx
            b.add_box(mu - 0.010, mu + 0.010, v_glass - 0.014, v_glass + 0.014, zm + 0.022, inner_z1 - 0.004, "AACC_Trim_White")
        for iz in range(1, gz):
            mz = zm + 0.020 + iz * (inner_z1 - zm - 0.024) / gz
            b.add_box(su0 + st + 0.002, su1 - st - 0.002, v_glass - 0.014, v_glass + 0.014, mz - 0.010, mz + 0.010, "AACC_Trim_White")
        # Single-sheet clean glass quad strictly inside sash opening
        pts = [
            (su0 + st + 0.003, v_glass, inner_z0 + 0.003),
            (su1 - st - 0.003, v_glass, inner_z0 + 0.003),
            (su1 - st - 0.003, v_glass, inner_z1 - 0.003),
            (su0 + st + 0.003, v_glass, inner_z1 - 0.003),
        ]
        if n_sign < 0:
            pts.reverse()
        b.add_quad(pts, "AACC_Glass")


def add_window_v(b: UVBuilder, u_ext: float, n_sign: float, vc: float, w: float, z0: float, z1: float,
                 wall_t: float = T_EXT, mulled: int = 1, upper_grid: tuple[int, int] = (3, 2)):
    """Authentic 1927 6-over-1 Colonial Revival double-hung sash window (or mulled bank) along V."""
    u_in = u_ext - n_sign * wall_t
    ua, ub = min(u_ext, u_in), max(u_ext, u_in)
    v0, v1 = vc - 0.5 * w, vc + 0.5 * w
    ct = 0.048
    b.add_box(ua - 0.014, ub + 0.014, v0 + 0.010, v1 - 0.010, z0 + 0.010, z0 + ct, "AACC_Trim_White")
    b.add_box(ua - 0.014, ub + 0.014, v0 + 0.010, v1 - 0.010, z1 - ct, z1 - 0.010, "AACC_Trim_White")
    b.add_box(ua - 0.014, ub + 0.014, v0 + 0.010, v0 + ct, z0 + ct + 0.002, z1 - ct - 0.002, "AACC_Trim_White")
    b.add_box(ua - 0.014, ub + 0.014, v1 - ct, v1 - 0.010, z0 + ct + 0.002, z1 - ct - 0.002, "AACC_Trim_White")
    for side_u, s_dir in ((u_ext, n_sign), (u_in, -n_sign)):
        ou0, ou1 = side_u + s_dir * 0.006, side_u + s_dir * 0.036
        su0, su1 = min(ou0, ou1), max(ou0, ou1)
        b.add_box(su0, su1, v0 - 0.075, v0 + 0.035, z0 + 0.017, z1 - 0.017, "AACC_Trim_White")
        b.add_box(su0, su1, v1 - 0.035, v1 + 0.075, z0 + 0.017, z1 - 0.017, "AACC_Trim_White")
        b.add_box(su0, su1, v0 - 0.085, v1 + 0.085, z1 - 0.015, z1 + 0.095, "AACC_Trim_White")
        sp0, sp1 = min(side_u + s_dir * 0.006, side_u + s_dir * 0.068), max(side_u + s_dir * 0.006, side_u + s_dir * 0.068)
        b.add_box(sp0, sp1, v0 - 0.09, v1 + 0.09, z0 - 0.045, z0 + 0.015, "AACC_Trim_White")

    inner_v0, inner_v1 = v0 + ct, v1 - ct
    inner_z0, inner_z1 = z0 + ct, z1 - ct
    mull_w = 0.065 if mulled > 1 else 0.0
    unit_w = (inner_v1 - inner_v0 - mull_w * (mulled - 1)) / mulled
    u_glass = 0.5 * (ua + ub)
    zm = 0.5 * (inner_z0 + inner_z1)

    for k in range(mulled):
        sv0 = inner_v0 + k * (unit_w + mull_w)
        sv1 = sv0 + unit_w
        if k > 0:
            b.add_box(ua + 0.01, ub - 0.01, sv0 - mull_w, sv0, inner_z0, inner_z1, "AACC_Trim_White")
        st = 0.034
        b.add_box(u_glass - 0.026, u_glass + 0.026, sv0, sv0 + st, inner_z0, inner_z1, "AACC_Trim_White")
        b.add_box(u_glass - 0.026, u_glass + 0.026, sv1 - st, sv1, inner_z0, inner_z1, "AACC_Trim_White")
        b.add_box(u_glass - 0.028, u_glass + 0.028, sv0 + st, sv1 - st, zm - 0.020, zm + 0.020, "AACC_Trim_White")
        gx, gz = upper_grid
        for ix in range(1, gx):
            mv = sv0 + st + ix * (unit_w - 2 * st) / gx
            b.add_box(u_glass - 0.014, u_glass + 0.014, mv - 0.010, mv + 0.010, zm + 0.022, inner_z1 - 0.004, "AACC_Trim_White")
        for iz in range(1, gz):
            mz = zm + 0.020 + iz * (inner_z1 - zm - 0.024) / gz
            b.add_box(u_glass - 0.014, u_glass + 0.014, sv0 + st + 0.002, sv1 - st - 0.002, mz - 0.010, mz + 0.010, "AACC_Trim_White")
        pts = [
            (u_glass, sv0 + st + 0.003, inner_z0 + 0.003),
            (u_glass, sv1 - st - 0.003, inner_z0 + 0.003),
            (u_glass, sv1 - st - 0.003, inner_z1 - 0.003),
            (u_glass, sv0 + st + 0.003, inner_z1 - 0.003),
        ]
        if n_sign < 0:
            pts.reverse()
        b.add_quad(pts, "AACC_Glass")


def add_framed_graphic(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                       facing: str, img_mat: str, frame_mat: str = "AACC_Wood_DarkWalnut", pad: float = 0.045):
    """Framed upright UV-mapped plaque/poster/mural with 10mm graphic offset (ZERO coplanar overlap!)."""
    b.add_box(u0, u1, v0, v1, z0, z1, frame_mat)
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    if facing == "N":
        q = [(u1 - pad, v1 + 0.010, z0 + pad), (u0 + pad, v1 + 0.010, z0 + pad),
             (u0 + pad, v1 + 0.010, z1 - pad), (u1 - pad, v1 + 0.010, z1 - pad)]
    elif facing == "S":
        q = [(u0 + pad, v0 - 0.010, z0 + pad), (u1 - pad, v0 - 0.010, z0 + pad),
             (u1 - pad, v0 - 0.010, z1 - pad), (u0 + pad, v0 - 0.010, z1 - pad)]
    elif facing == "W":
        q = [(u0 - 0.010, v1 - pad, z0 + pad), (u0 - 0.010, v0 + pad, z0 + pad),
             (u0 - 0.010, v0 + pad, z1 - pad), (u0 - 0.010, v1 - pad, z1 - pad)]
    else:  # "E"
        q = [(u1 + 0.010, v0 + pad, z0 + pad), (u1 + 0.010, v1 - pad, z0 + pad),
             (u1 + 0.010, v1 - pad, z1 - pad), (u1 + 0.010, v0 + pad, z1 - pad)]
    b.add_quad(q, img_mat, uvs)


def add_prayer_flags(b: UVBuilder, u0: float, v0: float, u1: float, v1: float, z_top: float, n_flags: int = 7, sag: float = 0.09):
    """Iconic colorful AAARCC cultural prayer/heritage pennant string."""
    mats = ["AACC_Flag_Blue", "AACC_Flag_Yellow", "AACC_Flag_Green", "AACC_Flag_Red", "AACC_Flag_Orange"]
    for i in range(n_flags):
        t0 = (i + 0.12) / n_flags
        t1 = (i + 0.88) / n_flags
        tm = 0.5 * (t0 + t1)
        z_dip = z_top - 4.0 * sag * tm * (1.0 - tm)
        fa_u, fa_v = u0 + t0 * (u1 - u0), v0 + t0 * (v1 - v0)
        fb_u, fb_v = u0 + t1 * (u1 - u0), v0 + t1 * (v1 - v0)
        if abs(u1 - u0) >= abs(v1 - v0):
            b.add_box(min(fa_u, fb_u), max(fa_u, fb_u), fa_v - 0.005, fa_v + 0.005, z_dip - 0.19, z_dip, mats[i % len(mats)])
        else:
            b.add_box(fa_u - 0.005, fa_u + 0.005, min(fa_v, fb_v), max(fa_v, fb_v), z_dip - 0.19, z_dip, mats[i % len(mats)])


# ---------------------------------------------------------------------------
# 5. EXTERIOR ARCHITECTURE (100% GIS FID 926 + OFFICIAL PURDUE PHOTO MATCH)
# ---------------------------------------------------------------------------
def build_exterior(b: UVBuilder, g_b: UVBuilder):
    # 5.1 EXACT 20-VERTEX GIS FOUNDATION PLINTH (Z = 0.00 .. Z_PLINTH)
    b.add_prism(GIS_LOCAL_RING, 0.00, Z_PLINTH, "AACC_Foundation_Stone", raw_xy=True)

    # 5.2 MAIN HOUSE NORTH WALL (Fifth Street: u = U_MAIN_W..U_MAIN_E, v = V_MAIN_N)
    # 1F openings: center projecting bay portal (matched strictly to inner bay walls U_NBAY_W+T_EXT..U_NBAY_E-T_EXT) + Front entry
    n_f1_ops = [
        (U_NBAY_W + T_EXT, U_NBAY_E - T_EXT, Z_F1 + 0.04, Z_C1 - 0.14),  # Open cleanly into projecting bay!
        (3.68, 5.28, Z_F1, Z_F1 + 2.18),                                  # Front entry door + twin 4-pane sidelights!
    ]
    b.add_wall_u_punched(U_MAIN_W, U_MAIN_E, V_MAIN_N - T_EXT, V_MAIN_N, Z_PLINTH + 0.004, Z_F2, n_f1_ops,
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)

    # 1F North Projecting 3-Window Bay (exact GIS: u = U_NBAY_W..U_NBAY_E, v = V_MAIN_N..V_NBAY_N)
    bay_uc = 0.5 * (U_NBAY_W + U_NBAY_E)
    b.add_wall_u_punched(U_NBAY_W, U_NBAY_E, V_NBAY_N - T_EXT, V_NBAY_N, Z_PLINTH + 0.004, Z_F2 - 0.04,
                         [(bay_uc - 1.24, bay_uc + 1.24, Z_F1 + 0.56, Z_F1 + 2.18)],
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    b.add_box(U_NBAY_W, U_NBAY_W + T_EXT, V_MAIN_N + 0.004, V_NBAY_N - T_EXT - 0.016, Z_PLINTH + 0.004, Z_F2 - 0.04,
              "AACC_Siding_White", face_mats={5: "AACC_Wall_Cream", 2: "AACC_Wall_Cream", 3: "AACC_Wall_Cream"})
    b.add_box(U_NBAY_E - T_EXT, U_NBAY_E, V_MAIN_N + 0.004, V_NBAY_N - T_EXT - 0.016, Z_PLINTH + 0.004, Z_F2 - 0.04,
              "AACC_Siding_White", face_mats={4: "AACC_Wall_Cream", 2: "AACC_Wall_Cream", 3: "AACC_Wall_Cream"})
    add_window_u(b, bay_uc, 2.48, V_NBAY_N, +1.0, Z_F1 + 0.56, Z_F1 + 2.18, mulled=3)
    # Interior prayer flags strung across top of 3-window front bay (visible from outside just like ext_front1.jpg!)
    add_prayer_flags(b, bay_uc - 1.28, V_NBAY_N - T_EXT - 0.04, bay_uc + 1.28, V_NBAY_N - T_EXT - 0.04, Z_F1 + 2.12, n_flags=9, sag=0.06)

    # 2F North Wall: 4 EVENLY SPACED 6-over-1 windows inside the raised-eave center zone (U_DORM_W..U_DORM_E) + flanking lower-eave wings!
    n_f2_wins = [-1.05, 0.38, 1.81, 3.24]
    n_f2_ops = [(wu - 0.44, wu + 0.44, Z_F2 + 0.68, Z_F2 + 2.16) for wu in n_f2_wins]
    # Flanking West & East sections stop at Z_EAVE_MAIN (5.58)
    b.add_box(U_MAIN_W, U_DORM_W - 0.004, V_MAIN_N - T_EXT, V_MAIN_N, Z_F2 + 0.004, Z_EAVE_MAIN,
              "AACC_Siding_White", face_mats={2: "AACC_Wall_Cream"})
    b.add_box(U_DORM_E + 0.004, U_MAIN_E, V_MAIN_N - T_EXT, V_MAIN_N, Z_F2 + 0.004, Z_EAVE_MAIN,
              "AACC_Siding_White", face_mats={2: "AACC_Wall_Cream"})
    # Center raised-eave 4-window wall rises to Z_EAVE_DORM (5.96) matching ext_front1.jpg & ext_corner_waldron_5th.jpg!
    b.add_wall_u_punched(U_DORM_W, U_DORM_E, V_MAIN_N - T_EXT, V_MAIN_N, Z_F2 + 0.004, Z_EAVE_DORM,
                         n_f2_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    for wu in n_f2_wins:
        add_window_u(b, wu, 0.88, V_MAIN_N, +1.0, Z_F2 + 0.68, Z_F2 + 2.16, mulled=1)

    # 5.3 FRONT ENTRY DOOR + TWIN 4-PANE SIDELIGHTS + GABLED PEDIMENT HOOD + CONTINUOUS PENT ROOF + SIGNAGE + STEPS (ext_front2.jpg!)
    ed_u0, ed_u1 = 3.68, 5.28
    ed_uc = 0.5 * (ed_u0 + ed_u1)
    v_dr = V_MAIN_N - 0.10
    # White colonial entry surround + pilasters + twin 4-pane sidelights (non-overlapping corner joints!)
    b.add_box(ed_u0 + 0.004, ed_u0 + 0.06, V_MAIN_N - T_EXT, V_MAIN_N + 0.04, Z_F1, Z_F1 + 2.118, "AACC_Trim_White")
    b.add_box(ed_u1 - 0.06, ed_u1 - 0.004, V_MAIN_N - T_EXT, V_MAIN_N + 0.04, Z_F1, Z_F1 + 2.118, "AACC_Trim_White")
    b.add_box(ed_u0 + 0.004, ed_u1 - 0.004, V_MAIN_N - T_EXT, V_MAIN_N + 0.04, Z_F1 + 2.12, Z_F1 + 2.18, "AACC_Trim_White")
    # Sidelight mullions & lower solid panels
    for su0, su1 in ((3.74, 4.02), (4.94, 5.22)):
        b.add_box(su0, su1, v_dr - 0.03, v_dr + 0.03, Z_F1, Z_F1 + 0.72, "AACC_Trim_White")
        b.add_box(su1 if su0 < ed_uc else su0 - 0.045, su1 + 0.045 if su0 < ed_uc else su0, v_dr - 0.035, v_dr + 0.035, Z_F1, Z_F1 + 2.12, "AACC_Trim_White")
        for mz in (Z_F1 + 1.07, Z_F1 + 1.42, Z_F1 + 1.77):
            b.add_box(su0 + 0.01, su1 - 0.01, v_dr - 0.014, v_dr + 0.014, mz - 0.012, mz + 0.012, "AACC_Trim_White")
        b.add_quad([(su0 + 0.01, v_dr, Z_F1 + 0.73), (su1 - 0.01, v_dr, Z_F1 + 0.73),
                    (su1 - 0.01, v_dr, Z_F1 + 2.11), (su0 + 0.01, v_dr, Z_F1 + 2.11)], "AACC_Glass")
    # Center white storm/wood colonial front door (u = 4.07..4.89) with large upper glass vision light + brass handle
    du0, du1 = 4.07, 4.89
    b.add_box(du0, du1, v_dr - 0.025, v_dr + 0.025, Z_F1 + 0.01, Z_F1 + 0.68, "AACC_Enamel_White")
    b.add_box(du0, du0 + 0.08, v_dr - 0.025, v_dr + 0.025, Z_F1 + 0.68, Z_F1 + 2.10, "AACC_Enamel_White")
    b.add_box(du1 - 0.08, du1, v_dr - 0.025, v_dr + 0.025, Z_F1 + 0.68, Z_F1 + 2.10, "AACC_Enamel_White")
    b.add_box(du0 + 0.08, du1 - 0.08, v_dr - 0.025, v_dr + 0.025, Z_F1 + 1.12, Z_F1 + 1.18, "AACC_Enamel_White")
    b.add_box(du0 + 0.08, du1 - 0.08, v_dr - 0.025, v_dr + 0.025, Z_F1 + 2.02, Z_F1 + 2.10, "AACC_Enamel_White")
    b.add_quad([(du0 + 0.082, v_dr, Z_F1 + 0.685), (du1 - 0.082, v_dr, Z_F1 + 0.685),
                (du1 - 0.082, v_dr, Z_F1 + 2.015), (du0 + 0.082, v_dr, Z_F1 + 2.015)], "AACC_Glass")
    b.add_box(du1 - 0.11, du1 - 0.07, v_dr + 0.028, v_dr + 0.065, Z_F1 + 0.94, Z_F1 + 1.06, "AACC_Brass")
    # Detailed Black Wall Mailbox (w/ sloped lid & silver slot) + Colonial Glass-Cage Porch Lantern w/ Glowing Bulb (ext_front2.jpg!)
    b.add_box(5.32, 5.48, V_MAIN_N + 0.012, V_MAIN_N + 0.105, Z_F1 + 1.24, Z_F1 + 1.54, "AACC_Metal_Dark")
    b.add_box(5.31, 5.49, V_MAIN_N + 0.012, V_MAIN_N + 0.122, Z_F1 + 1.542, Z_F1 + 1.572, "AACC_Metal_Dark")
    b.add_box(5.36, 5.44, V_MAIN_N + 0.106, V_MAIN_N + 0.114, Z_F1 + 1.44, Z_F1 + 1.465, "AACC_Chrome")
    # Colonial glass-cage wall coach lantern (u = 5.57..5.75, clearly framed warm Edison bulb inside!)
    lu_c, lv_c = 5.66, V_MAIN_N + 0.135
    b.add_box(lu_c - 0.048, lu_c + 0.048, V_MAIN_N + 0.010, V_MAIN_N + 0.032, Z_F1 + 1.78, Z_F1 + 1.96, "AACC_Metal_Dark")  # Wall backplate
    b.add_box(lu_c - 0.014, lu_c + 0.014, V_MAIN_N + 0.032, lv_c, Z_F1 + 1.93, Z_F1 + 1.958, "AACC_Metal_Dark")             # Bracket arm
    b.add_box(lu_c - 0.088, lu_c + 0.088, lv_c - 0.082, lv_c + 0.082, Z_F1 + 1.92, Z_F1 + 1.946, "AACC_Metal_Dark")         # Upper cornice cap
    b.add_cyl(lu_c, lv_c, Z_F1 + 1.948, Z_F1 + 2.005, 0.082, 0.022, 4, "AACC_Metal_Dark", smooth=False)                     # Tapered pyramid roof
    b.add_cyl(lu_c, lv_c, Z_F1 + 2.006, Z_F1 + 2.036, 0.014, 0.008, 8, "AACC_Metal_Dark")                                   # Top finial
    b.add_box(lu_c - 0.070, lu_c + 0.070, lv_c - 0.068, lv_c + 0.068, Z_F1 + 1.68, Z_F1 + 1.706, "AACC_Metal_Dark")         # Bottom base cap
    b.add_cyl(lu_c, lv_c, Z_F1 + 1.648, Z_F1 + 1.678, 0.012, 0.026, 8, "AACC_Metal_Dark")                                   # Bottom drop finial
    for du_c in (-0.064, 0.064):
        for dv_c in (-0.060, 0.060):
            b.add_box(lu_c + du_c - 0.008, lu_c + du_c + 0.008, lv_c + dv_c - 0.008, lv_c + dv_c + 0.008, Z_F1 + 1.708, Z_F1 + 1.918, "AACC_Metal_Dark")
    # Clear glass lantern side panes + brass socket & warm glowing Edison bulb inside cage!
    b.add_quad([(lu_c - 0.056, lv_c + 0.062, Z_F1 + 1.712), (lu_c + 0.056, lv_c + 0.062, Z_F1 + 1.712),
                (lu_c + 0.056, lv_c + 0.062, Z_F1 + 1.914), (lu_c - 0.056, lv_c + 0.062, Z_F1 + 1.914)], "AACC_Lantern_Lens")
    b.add_cyl(lu_c, lv_c, Z_F1 + 1.86, Z_F1 + 1.916, 0.018, 0.018, 10, "AACC_Brass")
    b.add_ellipsoid(lu_c, lv_c, Z_F1 + 1.815, 0.032, 0.032, 0.044, "AACC_Light_Warm", 14, 8)
    add_framed_graphic(g_b, 3.47, 3.63, V_MAIN_N + 0.010, V_MAIN_N + 0.022, Z_F1 + 1.32, Z_F1 + 1.82, "N", "AACC_HouseNum_915", "AACC_Trim_White", pad=0.008)

    # Continuous 1F North Dark-Shingle Pent Roof across full main front (split cleanly around gabled entry hood!)
    b.add_sloped_prism_v(U_MAIN_W - 0.12, 3.36, V_MAIN_N + 0.012, Z_F2 + 0.16, Z_F2 + 0.28, V_NBAY_N + 0.34, Z_C1 + 0.04, Z_C1 + 0.16, "AACC_Roof_Shingle")
    b.add_sloped_prism_v(5.58, U_MAIN_E + 0.12, V_MAIN_N + 0.012, Z_F2 + 0.16, Z_F2 + 0.28, V_NBAY_N + 0.34, Z_C1 + 0.04, Z_C1 + 0.16, "AACC_Roof_Shingle")
    # Crisp continuous white pent-roof fascia & soffit (split cleanly clear of North bay interior ceiling!)
    b.add_box(U_MAIN_W - 0.14, U_MAIN_E + 0.14, V_NBAY_N + 0.345, V_NBAY_N + 0.42, Z_C1 - 0.02, Z_C1 + 0.16, "AACC_Trim_White")
    b.add_box(U_MAIN_W - 0.12, U_NBAY_W - 0.01, V_MAIN_N + 0.01, V_NBAY_N + 0.34, Z_C1 - 0.02, Z_C1 + 0.035, "AACC_Trim_White")
    b.add_box(U_NBAY_E + 0.01, U_MAIN_E + 0.12, V_MAIN_N + 0.01, V_NBAY_N + 0.34, Z_C1 - 0.02, Z_C1 + 0.035, "AACC_Trim_White")
    b.add_box(U_NBAY_W - 0.01, U_NBAY_E + 0.01, V_NBAY_N + 0.01, V_NBAY_N + 0.34, Z_C1 - 0.02, Z_C1 + 0.035, "AACC_Trim_White")

    # Gabled Entry Pediment Hood over Front Entry (u = 3.36..5.58, ext_front2.jpg!)
    ped_u0, ped_u1, ped_uc = 3.36, 5.58, 4.47
    ped_v0, ped_v1 = V_MAIN_N + 0.012, V_NBAY_N + 0.48
    ped_z0, ped_zp = Z_C1 + 0.16, Z_C1 + 1.18
    # Twin scrolled/stepped white wood corbel brackets flanking entry door
    for bu in (3.54, 5.38):
        b.add_box(bu - 0.07, bu + 0.07, V_MAIN_N + 0.012, V_NBAY_N + 0.30, Z_C1 - 0.28, Z_C1 - 0.024, "AACC_Trim_White")
        b.add_box(bu - 0.06, bu + 0.06, V_MAIN_N + 0.012, V_MAIN_N + 0.26, Z_C1 - 0.46, Z_C1 - 0.282, "AACC_Trim_White")
    # Triangular pediment front tympanum + two sloped dark-shingle pediment roof planes + crisp white rakes!
    b.add_gable_u(ped_u0 + 0.08, ped_u1 - 0.08, ped_uc, ped_v1 - 0.12, ped_v1 - 0.02, ped_z0, ped_zp - 0.06, "AACC_Siding_White")
    b.add_sloped_prism_u(ped_u0 - 0.14, ped_uc + 0.02, ped_v0, ped_v1 + 0.08, ped_z0 - 0.08, ped_z0 + 0.04, ped_zp - 0.02, ped_zp + 0.10, "AACC_Roof_Shingle")
    b.add_sloped_prism_u(ped_uc - 0.02, ped_u1 + 0.14, ped_v0, ped_v1 + 0.08, ped_zp - 0.02, ped_zp + 0.10, ped_z0 - 0.08, ped_z0 + 0.04, "AACC_Roof_Shingle")
    b.add_sloped_prism_u(ped_u0 - 0.16, ped_uc, ped_v1 + 0.085, ped_v1 + 0.14, ped_z0 - 0.12, ped_z0 + 0.02, ped_zp - 0.06, ped_zp + 0.08, "AACC_Trim_White")
    b.add_sloped_prism_u(ped_uc, ped_u1 + 0.16, ped_v1 + 0.085, ped_v1 + 0.14, ped_zp - 0.06, ped_zp + 0.08, ped_z0 - 0.12, ped_z0 + 0.02, "AACC_Trim_White")

    # Arched Purdue AAARCC Wall Plaque + 2-Panel Glass Outdoor Bulletin Board (u = 2.08..3.34, ext_front2.jpg!)
    add_framed_graphic(g_b, 2.28, 3.16, V_MAIN_N + 0.012, V_MAIN_N + 0.055, Z_F1 + 1.62, Z_F1 + 2.02, "N", "AACC_Sign_Purdue", "AACC_Brass", pad=0.018)
    add_framed_graphic(g_b, 2.12, 3.32, V_MAIN_N + 0.012, V_MAIN_N + 0.085, Z_F1 + 0.78, Z_F1 + 1.50, "N", "AACC_Bulletin_Board", "AACC_Trim_White", pad=0.045)

    # Concrete 4-Step Front Entry Stoop + White Steel Pipe Handrail on East side (ext_front2.jpg!)
    b.add_box(3.52, 5.42, V_MAIN_N + 0.01, V_MAIN_N + 0.88, 0.00, Z_F1 - 0.01, "AACC_Concrete")
    for si in range(3):
        sv0 = V_MAIN_N + 0.88 + si * 0.30
        sv1 = sv0 + 0.30
        sz1 = (Z_F1 - 0.01) - (si + 1) * 0.16
        b.add_box(3.52, 5.42, sv0, sv1, 0.00, sz1, "AACC_Concrete")
    # White painted tubular steel handrail along East edge of front steps (u = 5.34)
    for pv, pz in ((V_MAIN_N + 0.65, Z_F1 - 0.01), (V_MAIN_N + 1.68, 0.17)):
        b.add_cyl(5.34, pv, pz + 0.004, pz + 0.86, 0.020, 0.020, 10, "AACC_Enamel_White")
    b.add_sloped_prism_v(5.315, 5.365, V_MAIN_N + 0.63, Z_F1 + 0.82, Z_F1 + 0.87, V_MAIN_N + 1.70, 0.17 + 0.82, 0.17 + 0.87, "AACC_Enamel_White")

    # 5.4 WEST 1-STORY SUNROOM WING (exact GIS: u = U_SUN_W..U_MAIN_W, v = V_SUN_S..V_SUN_N, ext_corner_waldron_5th.jpg!)
    # North sunroom wall (3 mulled 6-over-1 windows!)
    sun_nuc = 0.5 * (U_SUN_W + U_MAIN_W)
    b.add_wall_u_punched(U_SUN_W, U_MAIN_W - 0.004, V_SUN_N - T_EXT, V_SUN_N, Z_PLINTH + 0.004, Z_SUN_ROOF,
                         [(sun_nuc - 1.00, sun_nuc + 1.00, Z_F1 + 0.54, Z_F1 + 2.18)],
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    add_window_u(b, sun_nuc, 2.00, V_SUN_N, +1.0, Z_F1 + 0.54, Z_F1 + 2.18, mulled=3)
    # West sunroom wall facing Waldron St (4 mulled 6-over-1 windows!)
    sun_wvc = 0.5 * (V_SUN_S + V_SUN_N) + 0.10
    b.add_wall_v_punched(U_SUN_W, U_SUN_W + T_EXT, V_SUN_S, V_SUN_N - T_EXT - 0.016, Z_PLINTH + 0.004, Z_SUN_ROOF,
                         [(sun_wvc - 1.65, sun_wvc + 1.65, Z_F1 + 0.54, Z_F1 + 2.18)],
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    add_window_v(b, U_SUN_W, -1.0, sun_wvc, 3.30, Z_F1 + 0.54, Z_F1 + 2.18, mulled=4)
    # South sunroom wall with ADA Accessible Entry Door (opening onto SW ADA ramp!)
    b.add_wall_u_punched(U_SUN_W + T_EXT + 0.004, U_MAIN_W - 0.004, V_SUN_S, V_SUN_S + T_EXT, Z_PLINTH + 0.004, Z_SUN_ROOF,
                         [(-5.05, -4.05, Z_F1, Z_F1 + 2.16)],
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    # Accessible glazed colonial door on South sunroom wall (clean non-overlapping jamb/head joints!)
    b.add_box(-5.04, -4.96, V_SUN_S - 0.01, V_SUN_S + T_EXT + 0.01, Z_F1, Z_F1 + 2.078, "AACC_Trim_White")
    b.add_box(-4.14, -4.06, V_SUN_S - 0.01, V_SUN_S + T_EXT + 0.01, Z_F1, Z_F1 + 2.078, "AACC_Trim_White")
    b.add_box(-5.04, -4.06, V_SUN_S - 0.01, V_SUN_S + T_EXT + 0.01, Z_F1 + 2.08, Z_F1 + 2.16, "AACC_Trim_White")
    b.add_box(-4.96, -4.14, V_SUN_S + 0.09, V_SUN_S + 0.14, Z_F1 + 0.01, Z_F1 + 0.88, "AACC_Enamel_White")
    b.add_box(-4.96, -4.86, V_SUN_S + 0.09, V_SUN_S + 0.14, Z_F1 + 0.88, Z_F1 + 2.08, "AACC_Enamel_White")
    b.add_box(-4.24, -4.14, V_SUN_S + 0.09, V_SUN_S + 0.14, Z_F1 + 0.88, Z_F1 + 2.08, "AACC_Enamel_White")
    b.add_box(-4.86, -4.24, V_SUN_S + 0.09, V_SUN_S + 0.14, Z_F1 + 1.98, Z_F1 + 2.08, "AACC_Enamel_White")
    b.add_quad([(-4.242, V_SUN_S + 0.115, Z_F1 + 0.882), (-4.858, V_SUN_S + 0.115, Z_F1 + 0.882),
                (-4.858, V_SUN_S + 0.115, Z_F1 + 1.978), (-4.242, V_SUN_S + 0.115, Z_F1 + 1.978)], "AACC_Glass")
    b.add_box(-4.23, -4.18, V_SUN_S + 0.05, V_SUN_S + 0.088, Z_F1 + 0.94, Z_F1 + 1.04, "AACC_Brass")
    # Flat/low-slope brown membrane Sunroom Roof + crisp white wood cornice fascia (aerial_indiana_6in_leafoff.png!)
    b.add_box(U_SUN_W - 0.16, U_MAIN_W - 0.004, V_SUN_S - 0.16, V_SUN_N + 0.16, Z_SUN_ROOF + 0.004, Z_SUN_ROOF + 0.16, "AACC_Trim_White")
    b.add_box(U_SUN_W - 0.12, U_MAIN_W - 0.008, V_SUN_S - 0.12, V_SUN_N + 0.12, Z_SUN_ROOF + 0.164, Z_SUN_ROOF + 0.24, "AACC_Roof_Sunroom")

    # SW L-Shaped White Concrete ADA Accessible Ramp, Landing & Open South Doorway Steps (100% unobstructed ADA door egress!)
    b.add_box(-5.30, -3.35, -3.72, V_SUN_S - 0.01, 0.00, Z_F1 - 0.01, "AACC_Concrete")
    b.add_sloped_prism_u(-6.15, -5.30, -3.72, -2.55, 0.00, 0.08, 0.00, Z_F1 - 0.01, "AACC_Concrete")
    # Open 2-step concrete approach south of doorway (u = -5.08..-3.98) — ZERO horizontal rail crossing the South ADA door!
    b.add_box(-5.08, -3.98, -4.04, -3.722, 0.00, 0.42, "AACC_Concrete")
    b.add_box(-5.08, -3.98, -4.36, -4.042, 0.00, 0.21, "AACC_Concrete")
    # White steel ADA handrails strictly along the West sloped ramp run & East landing edge (clear of doorway u = -5.05..-4.05!)
    for pv_r in (-3.66, -2.62):
        b.add_cyl(-6.10, pv_r, 0.08, 0.96, 0.018, 0.018, 10, "AACC_Enamel_White")
        b.add_cyl(-5.26, pv_r, Z_F1, Z_F1 + 0.92, 0.018, 0.018, 10, "AACC_Enamel_White")
        b.add_sloped_prism_u(-6.12, -5.24, pv_r - 0.02, pv_r + 0.02, 0.92, 0.97, Z_F1 + 0.88, Z_F1 + 0.93, "AACC_Enamel_White")
        b.add_sloped_prism_u(-6.12, -5.24, pv_r - 0.016, pv_r + 0.016, 0.50, 0.54, Z_F1 + 0.46, Z_F1 + 0.50, "AACC_Enamel_White")
    # Short East landing guardrail return (u = -3.92..-3.40 & East edge u = -3.42, cleanly clear of doorway!)
    for ru, rv in ((-3.92, -3.66), (-3.42, -3.66), (-3.42, V_SUN_S - 0.08)):
        b.add_cyl(ru, rv, Z_F1, Z_F1 + 0.92, 0.018, 0.018, 10, "AACC_Enamel_White")
    b.add_box(-3.94, -3.40, -3.68, -3.64, Z_F1 + 0.88, Z_F1 + 0.93, "AACC_Enamel_White")
    b.add_box(-3.94, -3.40, -3.68, -3.64, Z_F1 + 0.44, Z_F1 + 0.48, "AACC_Enamel_White")
    b.add_box(-3.44, -3.40, -3.64, V_SUN_S - 0.06, Z_F1 + 0.88, Z_F1 + 0.93, "AACC_Enamel_White")
    b.add_box(-3.44, -3.40, -3.64, V_SUN_S - 0.06, Z_F1 + 0.44, Z_F1 + 0.48, "AACC_Enamel_White")

    # Corner Post-Mounted Purdue AAARCC Yard Sign near NW Waldron/Fifth corner (ext_corner_waldron_5th.jpg!)
    b.add_cyl(-6.28, 3.62, 0.00, 1.55, 0.032, 0.032, 12, "AACC_Metal_Dark")
    add_framed_graphic(g_b, -6.32, -6.24, 3.22, 4.02, 1.18, 1.62, "W", "AACC_Sign_Purdue", "AACC_Metal_Dark", pad=0.018)

    # 5.5 WEST SIDE GABLE WALL (u = U_MAIN_W, v = V_MAIN_S..V_MAIN_N, ext_corner_waldron_5th.jpg!)
    # 1F: split cleanly so the section INSIDE the West Sunroom (v = V_SUN_S..V_SUN_N) is smooth cream plaster on BOTH faces!
    b.add_box(U_MAIN_W, U_MAIN_W + T_EXT, V_MAIN_S + T_EXT + 0.004, V_SUN_S - 0.002, Z_PLINTH + 0.004, Z_F2,
              "AACC_Siding_White", face_mats={5: "AACC_Wall_Cream"})
    b.add_wall_v_punched(U_MAIN_W, U_MAIN_W + T_EXT, V_SUN_S, V_SUN_N, Z_PLINTH + 0.004, Z_F2,
                         [(0.05, 1.35, Z_F1, Z_F1 + 2.18)], "AACC_Wall_Cream")
    add_cased_door(b, 0.05, 1.35, U_MAIN_W, U_MAIN_W + T_EXT, Z_F1 + 0.004, Z_F1 + 2.18, axis="V", ajar_deg=-1.0)
    b.add_box(U_MAIN_W, U_MAIN_W + T_EXT, V_SUN_N + 0.002, V_MAIN_N - T_EXT - 0.004, Z_PLINTH + 0.004, Z_F2,
              "AACC_Siding_White", face_mats={5: "AACC_Wall_Cream"})
    # 2F: EXACT 2× 6-over-1 windows (v = +1.95 & v = -1.60) matching ext_corner_waldron_5th.jpg!
    w_f2_ops = [(1.95 - 0.46, 1.95 + 0.46, Z_F2 + 0.68, Z_F2 + 2.16),
                (-1.60 - 0.46, -1.60 + 0.46, Z_F2 + 0.68, Z_F2 + 2.16)]
    b.add_wall_v_punched(U_MAIN_W, U_MAIN_W + T_EXT, V_MAIN_S, V_MAIN_N - T_EXT - 0.004, Z_F2 + 0.004, Z_EAVE_MAIN,
                         w_f2_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    add_window_v(b, U_MAIN_W, -1.0, 1.95, 0.92, Z_F2 + 0.68, Z_F2 + 2.16)
    add_window_v(b, U_MAIN_W, -1.0, -1.60, 0.92, Z_F2 + 0.68, Z_F2 + 2.16)
    # 3F West Attic Gable Triangle + real hollow 6-over-1 attic window (v = V_RIDGE = 0.45, ext_corner_waldron_5th.jpg!)
    b.add_gable_v(U_MAIN_W, U_MAIN_W + T_EXT, V_MAIN_S, V_MAIN_N, V_RIDGE, Z_EAVE_MAIN + 0.004, Z_RIDGE - 0.04,
                  "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    # Crisp 4-bar outer white frame around recessed dark glazing + 6-over-1 muntins (10mm glass-to-muntin clearance -> ZERO SAT!)
    b.add_box(U_MAIN_W - 0.026, U_MAIN_W - 0.008, V_RIDGE - 0.34, V_RIDGE + 0.34, 6.56, 7.62, "AACC_Firebox_Black")
    b.add_box(U_MAIN_W - 0.068, U_MAIN_W - 0.008, V_RIDGE - 0.44, V_RIDGE - 0.342, 6.56, 7.62, "AACC_Trim_White")
    b.add_box(U_MAIN_W - 0.068, U_MAIN_W - 0.008, V_RIDGE + 0.342, V_RIDGE + 0.44, 6.56, 7.62, "AACC_Trim_White")
    b.add_box(U_MAIN_W - 0.068, U_MAIN_W - 0.008, V_RIDGE - 0.44, V_RIDGE + 0.44, 7.622, 7.74, "AACC_Trim_White")
    b.add_box(U_MAIN_W - 0.088, U_MAIN_W - 0.008, V_RIDGE - 0.46, V_RIDGE + 0.46, 6.46, 6.558, "AACC_Trim_White")
    b.add_quad([(U_MAIN_W - 0.036, V_RIDGE + 0.338, 6.564), (U_MAIN_W - 0.036, V_RIDGE - 0.338, 6.564),
                (U_MAIN_W - 0.036, V_RIDGE - 0.338, 7.616), (U_MAIN_W - 0.036, V_RIDGE + 0.338, 7.616)], "AACC_Glass")
    b.add_box(U_MAIN_W - 0.066, U_MAIN_W - 0.048, V_RIDGE - 0.34, V_RIDGE + 0.34, 7.07, 7.11, "AACC_Trim_White")
    for mv in (V_RIDGE - 0.11, V_RIDGE + 0.11):
        b.add_box(U_MAIN_W - 0.062, U_MAIN_W - 0.048, mv - 0.010, mv + 0.010, 7.112, 7.618, "AACC_Trim_White")
    b.add_box(U_MAIN_W - 0.062, U_MAIN_W - 0.048, V_RIDGE - 0.34, V_RIDGE + 0.34, 7.35, 7.37, "AACC_Trim_White")

    # 5.6 EAST SIDE GABLE WALL (u = U_MAIN_E, v = V_SE_STEP..V_MAIN_N)
    e_f1_ops = [
        (2.35 - 0.46, 2.35 + 0.46, Z_F1 + 0.68, Z_F1 + 2.16),    # Entry/Stair Hall window
        (-2.65 - 0.46, -2.65 + 0.46, Z_F1 + 0.96, Z_F1 + 2.16),  # Kitchen East window (int_kitchen2.jpg!)
    ]
    b.add_wall_v_punched(U_MAIN_E - T_EXT, U_MAIN_E, V_SE_STEP, V_MAIN_N - T_EXT - 0.004, Z_PLINTH + 0.004, Z_F2,
                         e_f1_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    add_window_v(b, U_MAIN_E, +1.0, 2.35, 0.92, Z_F1 + 0.68, Z_F1 + 2.16)
    add_window_v(b, U_MAIN_E, +1.0, -2.65, 0.92, Z_F1 + 0.96, Z_F1 + 2.16)
    e_f2_ops = [(1.95 - 0.46, 1.95 + 0.46, Z_F2 + 0.68, Z_F2 + 2.16),
                (-1.60 - 0.46, -1.60 + 0.46, Z_F2 + 0.68, Z_F2 + 2.16)]
    b.add_wall_v_punched(U_MAIN_E - T_EXT, U_MAIN_E, V_SE_STEP, V_MAIN_N - T_EXT - 0.004, Z_F2 + 0.004, Z_EAVE_MAIN,
                         e_f2_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    add_window_v(b, U_MAIN_E, +1.0, 1.95, 0.92, Z_F2 + 0.68, Z_F2 + 2.16)
    add_window_v(b, U_MAIN_E, +1.0, -1.60, 0.92, Z_F2 + 0.68, Z_F2 + 2.16)
    b.add_gable_v(U_MAIN_E - T_EXT, U_MAIN_E, V_MAIN_S, V_MAIN_N, V_RIDGE, Z_EAVE_MAIN + 0.004, Z_RIDGE - 0.04,
                  "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=+1.0)
    # Matching hollow 6-over-1 East attic gable window (12mm glass-to-muntin clearance -> ZERO SAT overlaps!)
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.026, V_RIDGE - 0.34, V_RIDGE + 0.34, 6.56, 7.62, "AACC_Firebox_Black")
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.068, V_RIDGE - 0.44, V_RIDGE - 0.342, 6.56, 7.62, "AACC_Trim_White")
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.068, V_RIDGE + 0.342, V_RIDGE + 0.44, 6.56, 7.62, "AACC_Trim_White")
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.068, V_RIDGE - 0.44, V_RIDGE + 0.44, 7.622, 7.74, "AACC_Trim_White")
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.088, V_RIDGE - 0.46, V_RIDGE + 0.46, 6.46, 6.558, "AACC_Trim_White")
    b.add_quad([(U_MAIN_E + 0.036, V_RIDGE - 0.338, 6.564), (U_MAIN_E + 0.036, V_RIDGE + 0.338, 6.564),
                (U_MAIN_E + 0.036, V_RIDGE + 0.338, 7.616), (U_MAIN_E + 0.036, V_RIDGE - 0.338, 7.616)], "AACC_Glass")
    b.add_box(U_MAIN_E + 0.048, U_MAIN_E + 0.066, V_RIDGE - 0.34, V_RIDGE + 0.34, 7.07, 7.11, "AACC_Trim_White")
    for mv in (V_RIDGE - 0.11, V_RIDGE + 0.11):
        b.add_box(U_MAIN_E + 0.048, U_MAIN_E + 0.062, mv - 0.010, mv + 0.010, 7.112, 7.618, "AACC_Trim_White")
    b.add_box(U_MAIN_E + 0.048, U_MAIN_E + 0.062, V_RIDGE - 0.34, V_RIDGE + 0.34, 7.35, 7.37, "AACC_Trim_White")

    # 5.7 SOUTH REAR ELEVATION: SW DINING BAY + SE 2-STORY CROSS-GABLE WING (exact GIS + aerial_indiana_6in_leafoff.png!)
    # SW Main South wall (u = U_MAIN_W..U_SE_W, v = V_MAIN_S; bay portal strictly matched to bay inner walls!)
    sw_f1_ops = [(U_SBAY_W + T_EXT, U_SBAY_E - T_EXT, Z_F1 + 0.04, Z_C1 - 0.14)]
    b.add_wall_u_punched(U_MAIN_W + T_EXT + 0.004, U_SE_W, V_MAIN_S, V_MAIN_S + T_EXT, Z_PLINTH + 0.004, Z_F2,
                         sw_f1_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    # 1F South Projecting 3-Window Dining Bay (u = U_SBAY_W..U_SBAY_E, v = V_SBAY_S..V_MAIN_S, int_dining_veggies3.jpg!)
    sb_uc = 0.5 * (U_SBAY_W + U_SBAY_E)
    b.add_wall_u_punched(U_SBAY_W, U_SBAY_E, V_SBAY_S, V_SBAY_S + T_EXT, Z_PLINTH + 0.004, Z_F2 - 0.04,
                         [(sb_uc - 0.78, sb_uc + 0.78, Z_F1 + 0.78, Z_F1 + 2.16)],
                         "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    b.add_box(U_SBAY_W, U_SBAY_W + T_EXT, V_SBAY_S + T_EXT + 0.016, V_MAIN_S - 0.004, Z_PLINTH + 0.004, Z_F2 - 0.04,
              "AACC_Siding_White", face_mats={5: "AACC_Wall_Cream", 2: "AACC_Wall_Cream", 3: "AACC_Wall_Cream"})
    b.add_box(U_SBAY_E - T_EXT, U_SBAY_E, V_SBAY_S + T_EXT + 0.016, V_MAIN_S - 0.004, Z_PLINTH + 0.004, Z_F2 - 0.04,
              "AACC_Siding_White", face_mats={4: "AACC_Wall_Cream", 2: "AACC_Wall_Cream", 3: "AACC_Wall_Cream"})
    add_window_u(b, sb_uc, 1.56, V_SBAY_S, -1.0, Z_F1 + 0.78, Z_F1 + 2.16, mulled=3, upper_grid=(2, 2))
    # Crisp white-trimmed low-slope pent roof capping SW Dining Bay
    b.add_sloped_prism_v(U_SBAY_W - 0.14, U_SBAY_E + 0.14, V_SBAY_S - 0.16, Z_C1 + 0.02, Z_C1 + 0.14, V_MAIN_S - 0.006, Z_F2 + 0.06, Z_F2 + 0.18, "AACC_Roof_Shingle")
    b.add_box(U_SBAY_W - 0.16, U_SBAY_E + 0.16, V_SBAY_S - 0.22, V_SBAY_S - 0.162, Z_C1 - 0.02, Z_C1 + 0.14, "AACC_Trim_White")

    # 2F SW Main South wall (2× 6-over-1 windows illuminating 2F IT Computer Lab!)
    sw_f2_ops = [(-1.80 - 0.44, -1.80 + 0.44, Z_F2 + 0.68, Z_F2 + 2.12),
                 (-0.15 - 0.44, -0.15 + 0.44, Z_F2 + 0.68, Z_F2 + 2.12)]
    b.add_wall_u_punched(U_MAIN_W + T_EXT + 0.004, U_SE_W, V_MAIN_S, V_MAIN_S + T_EXT, Z_F2 + 0.004, Z_EAVE_MAIN,
                         sw_f2_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    add_window_u(b, -1.80, 0.88, V_MAIN_S, -1.0, Z_F2 + 0.68, Z_F2 + 2.12)
    add_window_u(b, -0.15, 0.88, V_MAIN_S, -1.0, Z_F2 + 0.68, Z_F2 + 2.12)

    # SE 2-Story Rear Cross-Gable Wing (exact GIS: u = U_SE_W..U_SE_STEP, v = V_SE_S..V_MAIN_S + SE step)
    # West cheek extends seamlessly to V_MAIN_S + T_EXT -> 100% AIRTIGHT corner w/ ZERO daylight slit & ZERO diff-mat overlap!
    b.add_box(U_SE_W, U_SE_W + T_EXT, V_SE_S + T_EXT + 0.004, V_MAIN_S + T_EXT, Z_PLINTH + 0.004, Z_SE_EAVE,
              "AACC_Siding_White", face_mats={5: "AACC_Wall_Cream", 3: "AACC_Wall_Cream"})
    # SE corner step return (u = U_SE_STEP..U_MAIN_E, v = V_SE_STEP; u = U_SE_STEP, v = V_SE_S..V_SE_STEP)
    b.add_box(U_SE_STEP, U_MAIN_E - T_EXT - 0.004, V_SE_STEP, V_SE_STEP + T_EXT, Z_PLINTH + 0.004, Z_SE_EAVE,
              "AACC_Siding_White", face_mats={3: "AACC_Wall_Cream"})
    b.add_box(U_SE_STEP - T_EXT, U_SE_STEP, V_SE_S + T_EXT + 0.004, V_SE_STEP - 0.004, Z_PLINTH + 0.004, Z_SE_EAVE,
              "AACC_Siding_White", face_mats={4: "AACC_Wall_Cream"})
    # South Gable Wall of SE Wing (v = V_SE_S, u = U_SE_W..U_SE_STEP)
    # 1F: Kitchen South window (u = 2.55) + rear service door (u = 4.30)
    se_f1_ops = [
        (2.55 - 0.46, 2.55 + 0.46, Z_F1 + 0.96, Z_F1 + 2.12),
        (4.30 - 0.44, 4.30 + 0.44, Z_F1, Z_F1 + 2.12),
    ]
    b.add_wall_u_punched(U_SE_W, U_SE_STEP, V_SE_S, V_SE_S + T_EXT, Z_PLINTH + 0.004, Z_F2,
                         se_f1_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    add_window_u(b, 2.55, 0.92, V_SE_S, -1.0, Z_F1 + 0.96, Z_F1 + 2.12)
    # Rear kitchen service door (non-overlapping casing corners + real upper glass + lever handle!)
    b.add_box(3.86, 3.94, V_SE_S - 0.01, V_SE_S + T_EXT + 0.01, Z_F1, Z_F1 + 2.038, "AACC_Trim_White")
    b.add_box(4.66, 4.74, V_SE_S - 0.01, V_SE_S + T_EXT + 0.01, Z_F1, Z_F1 + 2.038, "AACC_Trim_White")
    b.add_box(3.86, 4.74, V_SE_S - 0.01, V_SE_S + T_EXT + 0.01, Z_F1 + 2.04, Z_F1 + 2.12, "AACC_Trim_White")
    b.add_box(3.94, 4.66, V_SE_S + 0.09, V_SE_S + 0.14, Z_F1 + 0.01, Z_F1 + 1.06, "AACC_Enamel_White")
    b.add_box(3.94, 4.03, V_SE_S + 0.09, V_SE_S + 0.14, Z_F1 + 1.06, Z_F1 + 2.04, "AACC_Enamel_White")
    b.add_box(4.57, 4.66, V_SE_S + 0.09, V_SE_S + 0.14, Z_F1 + 1.06, Z_F1 + 2.04, "AACC_Enamel_White")
    b.add_box(4.03, 4.57, V_SE_S + 0.09, V_SE_S + 0.14, Z_F1 + 1.95, Z_F1 + 2.04, "AACC_Enamel_White")
    b.add_quad([(4.568, V_SE_S + 0.115, Z_F1 + 1.062), (4.032, V_SE_S + 0.115, Z_F1 + 1.062),
                (4.032, V_SE_S + 0.115, Z_F1 + 1.948), (4.568, V_SE_S + 0.115, Z_F1 + 1.948)], "AACC_Glass")
    b.add_box(4.02, 4.10, V_SE_S + 0.145, V_SE_S + 0.19, Z_F1 + 0.94, Z_F1 + 1.00, "AACC_Chrome")
    b.add_box(3.70, 4.90, V_SE_S - 0.90, V_SE_S - 0.01, 0.00, Z_F1 - 0.01, "AACC_Concrete")
    b.add_box(3.70, 4.90, V_SE_S - 1.24, V_SE_S - 0.90, 0.00, 0.34, "AACC_Concrete")
    # 2F South Gable Wall: 2× 6-over-1 windows (matching aerial_indiana_6in_leafoff.png!)
    se_f2_ops = [
        (2.42 - 0.44, 2.42 + 0.44, Z_F2 + 0.68, Z_F2 + 2.12),
        (4.36 - 0.44, 4.36 + 0.44, Z_F2 + 0.68, Z_F2 + 2.12),
    ]
    b.add_wall_u_punched(U_SE_W, U_SE_STEP, V_SE_S, V_SE_S + T_EXT, Z_F2 + 0.004, Z_SE_EAVE,
                         se_f2_ops, "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    add_window_u(b, 2.42, 0.88, V_SE_S, -1.0, Z_F2 + 0.68, Z_F2 + 2.12)
    add_window_u(b, 4.36, 0.88, V_SE_S, -1.0, Z_F2 + 0.68, Z_F2 + 2.12)
    # Triangular South Cross-Gable Peak (u = U_SE_W..U_SE_STEP, peak at U_SE_RIDGE) + hollow framed attic window (10mm glass clearance!)
    b.add_gable_u(U_SE_W, U_SE_STEP, U_SE_RIDGE, V_SE_S, V_SE_S + T_EXT, Z_SE_EAVE + 0.004, Z_SE_RIDGE - 0.04,
                  "AACC_Siding_White", inner_mat="AACC_Wall_Cream", normal_sign=-1.0)
    b.add_box(U_SE_RIDGE - 0.25, U_SE_RIDGE + 0.25, V_SE_S - 0.024, V_SE_S - 0.008, 6.56, 7.12, "AACC_Firebox_Black")
    b.add_box(U_SE_RIDGE - 0.33, U_SE_RIDGE - 0.252, V_SE_S - 0.062, V_SE_S - 0.008, 6.56, 7.12, "AACC_Trim_White")
    b.add_box(U_SE_RIDGE + 0.252, U_SE_RIDGE + 0.33, V_SE_S - 0.062, V_SE_S - 0.008, 6.56, 7.12, "AACC_Trim_White")
    b.add_box(U_SE_RIDGE - 0.33, U_SE_RIDGE + 0.33, V_SE_S - 0.062, V_SE_S - 0.008, 7.122, 7.20, "AACC_Trim_White")
    b.add_box(U_SE_RIDGE - 0.35, U_SE_RIDGE + 0.35, V_SE_S - 0.076, V_SE_S - 0.008, 6.48, 6.558, "AACC_Trim_White")
    b.add_quad([(U_SE_RIDGE + 0.248, V_SE_S - 0.032, 6.564), (U_SE_RIDGE - 0.248, V_SE_S - 0.032, 6.564),
                (U_SE_RIDGE - 0.248, V_SE_S - 0.032, 7.116), (U_SE_RIDGE + 0.248, V_SE_S - 0.032, 7.116)], "AACC_Glass")
    b.add_box(U_SE_RIDGE - 0.25, U_SE_RIDGE + 0.25, V_SE_S - 0.056, V_SE_S - 0.044, 6.83, 6.86, "AACC_Trim_White")

    # 5.8 MAIN E-W ROOF + RAISED-EAVE NORTH FRONT DORMER SLOPE + SE CROSS-GABLE ROOF + BRICK CHIMNEY!
    # Main North roof slope (flanking West & East strips drop to Z_EAVE_MAIN at V_MAIN_N + 0.34; center dormer slope meets Z_EAVE_DORM at V_MAIN_N + 0.30!)
    ov_u = 0.28
    ov_v = 0.34
    # Full continuous upper North roof slope (from V_RIDGE to V_MAIN_N + ov_v along West & East flanks)
    b.add_sloped_prism_v(U_MAIN_W - ov_u, U_DORM_W - 0.004, V_RIDGE - 0.04, Z_RIDGE - 0.14, Z_RIDGE + 0.04,
                         V_MAIN_N + ov_v, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.04, "AACC_Roof_Shingle")
    b.add_sloped_prism_v(U_DORM_E + 0.004, U_MAIN_E + ov_u, V_RIDGE - 0.04, Z_RIDGE - 0.14, Z_RIDGE + 0.04,
                         V_MAIN_N + ov_v, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.04, "AACC_Roof_Shingle")
    # Center raised-eave 4-window dormer roof plane (slightly shallower pitch from ridge to Z_EAVE_DORM — EXACT match to ext_front1.jpg!)
    b.add_sloped_prism_v(U_DORM_W, U_DORM_E, V_RIDGE - 0.04, Z_RIDGE - 0.14, Z_RIDGE + 0.04,
                         V_MAIN_N + ov_v - 0.02, Z_EAVE_DORM - 0.12, Z_EAVE_DORM + 0.04, "AACC_Roof_Shingle")
    # Small white dormer cheek triangles bridging Z_EAVE_MAIN -> Z_EAVE_DORM at U_DORM_W & U_DORM_E
    b.add_box(U_DORM_W - 0.04, U_DORM_W + 0.01, V_MAIN_N - 0.04, V_MAIN_N + 0.28, Z_EAVE_MAIN, Z_EAVE_DORM - 0.02, "AACC_Trim_White")
    b.add_box(U_DORM_E - 0.01, U_DORM_E + 0.04, V_MAIN_N - 0.04, V_MAIN_N + 0.28, Z_EAVE_MAIN, Z_EAVE_DORM - 0.02, "AACC_Trim_White")

    # Main South roof slope (continuous E-W from V_RIDGE down to V_MAIN_S - ov_v)
    b.add_sloped_prism_v(U_MAIN_W - ov_u, U_MAIN_E + ov_u, V_MAIN_S - ov_v, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.04,
                         V_RIDGE + 0.04, Z_RIDGE - 0.14, Z_RIDGE + 0.04, "AACC_Roof_Shingle")

    # SE 2-Story Rear Cross-Gable Roof (East eave overhang strictly south of V_MAIN_S so zero shingle pokes past East wall!)
    v_se_back = V_RIDGE - 0.90
    b.add_sloped_prism_u(U_SE_W - 0.24, U_SE_RIDGE + 0.04, V_SE_S - 0.26, V_MAIN_S - 0.01,
                         Z_SE_EAVE - 0.14, Z_SE_EAVE + 0.04, Z_SE_RIDGE - 0.14, Z_SE_RIDGE + 0.04, "AACC_Roof_Shingle")
    b.add_sloped_prism_u(U_SE_RIDGE - 0.04, U_MAIN_E + 0.22, V_SE_S - 0.26, V_MAIN_S - 0.01,
                         Z_SE_RIDGE - 0.14, Z_SE_RIDGE + 0.04, Z_SE_EAVE - 0.14, Z_SE_EAVE + 0.04, "AACC_Roof_Shingle")
    # Upper SE cross-gable roof valley tucked cleanly inside East wall (u <= U_MAIN_E - 0.06) meeting Main South slope!
    b.add_sloped_prism_u(U_SE_W + 0.10, U_SE_RIDGE + 0.04, V_MAIN_S - 0.008, v_se_back,
                         Z_SE_EAVE + 0.20, Z_SE_EAVE + 0.38, Z_SE_RIDGE - 0.14, Z_SE_RIDGE + 0.04, "AACC_Roof_Shingle")
    b.add_sloped_prism_u(U_SE_RIDGE - 0.04, U_MAIN_E - 0.06, V_MAIN_S - 0.008, v_se_back,
                         Z_SE_RIDGE - 0.14, Z_SE_RIDGE + 0.04, Z_SE_EAVE + 0.20, Z_SE_EAVE + 0.38, "AACC_Roof_Shingle")
    # Crisp dark-charcoal shingled ridge caps along Main E-W ridge (split around chimney) & SE N-S ridge!
    b.add_box(U_MAIN_W - ov_u, -0.40, V_RIDGE - 0.12, V_RIDGE + 0.12, Z_RIDGE + 0.02, Z_RIDGE + 0.085, "AACC_Roof_Shingle")
    b.add_box(0.76, U_MAIN_E + ov_u, V_RIDGE - 0.12, V_RIDGE + 0.12, Z_RIDGE + 0.02, Z_RIDGE + 0.085, "AACC_Roof_Shingle")
    b.add_box(U_SE_RIDGE - 0.11, U_SE_RIDGE + 0.11, V_SE_S - 0.26, v_se_back, Z_SE_RIDGE + 0.02, Z_SE_RIDGE + 0.082, "AACC_Roof_Shingle")

    # White Roof Rakes, Box Cornice Returns, Gutters, Downspouts & Corner Boards (ext_corner_waldron_5th.jpg!)
    # North stepped gutters (flanks at Z_EAVE_MAIN, center dormer gutter at Z_EAVE_DORM!)
    b.add_box(U_MAIN_W - ov_u - 0.02, U_DORM_W - 0.02, V_MAIN_N + ov_v + 0.005, V_MAIN_N + ov_v + 0.10, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.02, "AACC_Trim_White")
    b.add_box(U_DORM_E + 0.02, U_MAIN_E + ov_u + 0.02, V_MAIN_N + ov_v + 0.005, V_MAIN_N + ov_v + 0.10, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.02, "AACC_Trim_White")
    b.add_box(U_DORM_W - 0.06, U_DORM_E + 0.06, V_MAIN_N + ov_v - 0.015, V_MAIN_N + ov_v + 0.08, Z_EAVE_DORM - 0.12, Z_EAVE_DORM + 0.04, "AACC_Trim_White")
    # South eave gutter
    b.add_box(U_MAIN_W - ov_u - 0.02, U_SE_W - 0.26, V_MAIN_S - ov_v - 0.10, V_MAIN_S - ov_v - 0.005, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.02, "AACC_Trim_White")
    # West & East gable rake fascia boards + classical horizontal box cornice returns!
    for gu, side_d in ((U_MAIN_W - ov_u, -1.0), (U_MAIN_E + ov_u, +1.0)):
        ru0, ru1 = (gu - 0.055, gu - 0.005) if side_d < 0 else (gu + 0.005, gu + 0.055)
        b.add_sloped_prism_v(ru0, ru1, V_RIDGE, Z_RIDGE - 0.16, Z_RIDGE + 0.04, V_MAIN_N + ov_v, Z_EAVE_MAIN - 0.16, Z_EAVE_MAIN + 0.04, "AACC_Trim_White")
        b.add_sloped_prism_v(ru0, ru1, V_MAIN_S - ov_v, Z_EAVE_MAIN - 0.16, Z_EAVE_MAIN + 0.04, V_RIDGE, Z_RIDGE - 0.16, Z_RIDGE + 0.04, "AACC_Trim_White")
        # Horizontal box cornice returns at North & South corners
        bu0, bu1 = (U_MAIN_W - ov_u - 0.06, U_MAIN_W + 0.04) if side_d < 0 else (U_MAIN_E - 0.04, U_MAIN_E + ov_u + 0.06)
        b.add_box(bu0, bu1, V_MAIN_N - 0.34, V_MAIN_N + ov_v + 0.04, Z_EAVE_MAIN - 0.20, Z_EAVE_MAIN - 0.02, "AACC_Trim_White")
        b.add_box(bu0, bu1, V_MAIN_S - ov_v - 0.04, V_MAIN_S + 0.34, Z_EAVE_MAIN - 0.20, Z_EAVE_MAIN - 0.02, "AACC_Trim_White")
    # SE Cross-Gable South rakes
    b.add_sloped_prism_u(U_SE_W - 0.24, U_SE_RIDGE, V_SE_S - 0.31, V_SE_S - 0.265, Z_SE_EAVE - 0.16, Z_SE_EAVE + 0.04, Z_SE_RIDGE - 0.16, Z_SE_RIDGE + 0.04, "AACC_Trim_White")
    b.add_sloped_prism_u(U_SE_RIDGE, U_MAIN_E + 0.22, V_SE_S - 0.31, V_SE_S - 0.265, Z_SE_RIDGE - 0.16, Z_SE_RIDGE + 0.04, Z_SE_EAVE - 0.16, Z_SE_EAVE + 0.04, "AACC_Trim_White")
    # Crisp white corner boards & downspouts
    for cu, cv in ((U_MAIN_W - 0.04, V_MAIN_N + 0.01), (U_MAIN_E + 0.04, V_MAIN_N + 0.01), (U_MAIN_W - 0.04, V_MAIN_S - 0.01)):
        b.add_box(cu - 0.045, cu + 0.045, cv - 0.045, cv + 0.045, Z_PLINTH + 0.02, Z_EAVE_MAIN - 0.18, "AACC_Trim_White")

    # Centered Red-Brick Chimney straddling E-W Ridge (white flashing + concrete crown + dual metal flue caps — ext_front1.jpg!)
    ch_u0, ch_u1 = -0.36, 0.72
    ch_v0, ch_v1 = V_RIDGE - 0.36, V_RIDGE + 0.36
    b.add_box(ch_u0 - 0.03, ch_u1 + 0.03, ch_v0 - 0.03, ch_v1 + 0.03, Z_RIDGE - 0.30, Z_RIDGE + 0.16, "AACC_Trim_White")
    b.add_box(ch_u0, ch_u1, ch_v0, ch_v1, Z_RIDGE + 0.164, 9.72, "AACC_Brick_Chimney")
    b.add_box(ch_u0 - 0.06, ch_u1 + 0.06, ch_v0 - 0.06, ch_v1 + 0.06, 9.724, 9.88, "AACC_Concrete")
    # East rectangular galvanized flue cap & West round metal flue cap (exact match to ext_front1.jpg!)
    b.add_box(0.24, 0.56, V_RIDGE - 0.16, V_RIDGE + 0.16, 9.884, 10.02, "AACC_Metal_Galv")
    b.add_box(0.20, 0.60, V_RIDGE - 0.20, V_RIDGE + 0.20, 10.022, 10.06, "AACC_Metal_Galv")
    b.add_cyl(-0.08, V_RIDGE, 9.884, 10.01, 0.11, 0.11, 16, "AACC_Metal_Galv")
    b.add_cyl(-0.08, V_RIDGE, 10.012, 10.05, 0.16, 0.12, 16, "AACC_Metal_Galv")
    # 2 tiny dark south-slope roof vents (aerial_indiana_6in_leafoff.png)
    for vu in (1.75, 3.35):
        b.add_box(vu - 0.14, vu + 0.14, -0.55, -0.25, 8.22, 8.38, "AACC_Metal_Dark")


# ---------------------------------------------------------------------------
# 6. SCULPTED INTERIOR FURNITURE, PLUMBING & STAIRCASE HELPERS
# ---------------------------------------------------------------------------
def add_fixture_light(coll: bpy.types.Collection, root: bpy.types.Object, name: str,
                      u: float, v: float, z: float, sx: float, sy: float, energy: float,
                      color: tuple[float, float, float] = (1.0, 0.92, 0.80)):
    """100% invisible fixture-matched native Cycles area luminaire (ZERO visible light artifacts!)."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_local(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo


def add_ceiling_dome(b: UVBuilder, uc: float, vc: float, z_ceil: float, light_mat: str = "AACC_Light_Warm"):
    """Classic flush brass/satin-nickel & milk-glass ceiling dome (matches int_frontdesk.jpg & int_kitchen2.jpg!)."""
    b.add_cyl(uc, vc, z_ceil - 0.036, z_ceil - 0.004, 0.19, 0.17, 20, "AACC_Brass")
    b.add_ellipsoid(uc, vc, z_ceil - 0.038, 0.155, 0.155, 0.075, light_mat, 18, 8)
    b.add_cyl(uc, vc, z_ceil - 0.125, z_ceil - 0.110, 0.022, 0.014, 12, "AACC_Brass")


def add_potted_plant(b: UVBuilder, uc: float, vc: float, z0: float, scale: float = 1.0, pot_mat: str = "AACC_Porcelain"):
    """Organic multi-frond potted indoor plant with slim arching leaf blades (ZERO broccoli spheres!)."""
    r_pot = 0.12 * scale
    h_pot = 0.20 * scale
    b.add_cyl(uc, vc, z0 + 0.004, z0 + h_pot, r_pot * 0.78, r_pot, 16, pot_mat)
    b.add_cyl(uc, vc, z0 + h_pot - 0.032, z0 + h_pot - 0.012, r_pot * 0.88, r_pot * 0.88, 16, "AACC_Soil_Dark")
    # 10 varied radiating upright & arching slim botanical fronds!
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0 + (0.25 if i % 2 else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        reach = (0.14 + (i % 3) * 0.055) * scale
        h_tip = (0.16 + ((i * 7) % 4) * 0.045) * scale
        w_lf = 0.026 * scale
        # Base stem -> mid arch -> leaf tip quad ribbon with small thickness prism!
        u0, v0 = uc + 0.015 * scale * ca, vc + 0.015 * scale * sa
        u1, v1 = uc + 0.55 * reach * ca, vc + 0.55 * reach * sa
        u2, v2 = uc + reach * ca, vc + reach * sa
        pu, pv = -sa * w_lf, ca * w_lf
        zm = z0 + h_pot + h_tip * 0.88
        zt = z0 + h_pot + h_tip * (0.62 if i % 2 == 0 else 1.05)
        zb = z0 + h_pot - 0.012
        # Lower & upper angled leaf segments
        b.add_quad([(u0 - pu * 0.4, v0 - pv * 0.4, zb), (u0 + pu * 0.4, v0 + pv * 0.4, zb),
                    (u1 + pu, v1 + pv, zm), (u1 - pu, v1 - pv, zm)], "AACC_Foliage_Green")
        b.add_quad([(u1 - pu, v1 - pv, zm), (u1 + pu, v1 + pv, zm),
                    (u2 + pu * 0.25, v2 + pv * 0.25, zt), (u2 - pu * 0.25, v2 - pv * 0.25, zt)], "AACC_Foliage_Green")


def add_swivel_chair(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float):
    """Sleek contoured ergonomic 5-star caster black-mesh office swivel chair (int_conference_room.jpg!)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lu: float, lv: float) -> tuple[float, float]:
        return (uc + lu * ca - lv * sa, vc + lu * sa + lv * ca)

    # 5-star wheeled caster base + gas-lift cylinder
    b.add_cyl(uc, vc, z0 + 0.06, z0 + 0.43, 0.028, 0.024, 12, "AACC_Metal_Dark")
    for k in range(5):
        a = rad + 2.0 * math.pi * k / 5.0
        eu, ev = uc + 0.27 * math.cos(a), vc + 0.27 * math.sin(a)
        pts_leg = [
            (uc - 0.018 * math.sin(a), vc + 0.018 * math.cos(a)),
            (eu - 0.014 * math.sin(a), ev + 0.014 * math.cos(a)),
            (eu + 0.014 * math.sin(a), ev - 0.014 * math.cos(a)),
            (uc + 0.018 * math.sin(a), vc - 0.018 * math.cos(a)),
        ]
        b.add_prism(pts_leg, z0 + 0.058, z0 + 0.086, "AACC_Metal_Dark")
        b.add_cyl(eu, ev, z0 + 0.004, z0 + 0.056, 0.026, 0.026, 10, "AACC_Metal_Dark")

    # Contoured waterfall seat cushion (beveled octagonal prism aligned to chair yaw!)
    s_pts = [
        loc(-0.22, -0.19), loc(-0.18, -0.23), loc(0.18, -0.23), loc(0.22, -0.19),
        loc(0.22, 0.19), loc(0.18, 0.23), loc(-0.18, 0.23), loc(-0.22, 0.19),
    ]
    b.add_prism(s_pts, z0 + 0.432, z0 + 0.482, "AACC_Mesh_Black")
    # Smooth 9-segment circular-arc curved ergonomic mesh backrest (ZERO sharp vertical fold creases!)
    arc_out, arc_in = [], []
    n_arc = 9
    for ai in range(n_arc + 1):
        t = -1.0 + 2.0 * ai / n_arc
        lx = 0.215 * t
        ly_out = -0.224 + 0.052 * (t * t)
        ly_in = ly_out + 0.026
        arc_out.append(loc(lx, ly_out))
        arc_in.append(loc(lx, ly_in))
    back_poly = arc_out + list(reversed(arc_in))
    b.add_prism(back_poly, z0 + 0.535, z0 + 0.995, "AACC_Mesh_Black", smooth_sides=True)
    # Crisp curved dark top rail & lower lumbar support rail
    b.add_prism(back_poly, z0 + 1.002, z0 + 1.032, "AACC_Metal_Dark", smooth_sides=True)
    b.add_prism(back_poly, z0 + 0.500, z0 + 0.528, "AACC_Metal_Dark", smooth_sides=True)
    # Spine bar + angled T-armrests
    su, sv = loc(0.0, -0.205)
    b.add_cyl(su, sv, z0 + 0.43, z0 + 0.64, 0.022, 0.018, 10, "AACC_Metal_Dark")
    for side in (-0.235, 0.235):
        au0, av0 = loc(side, 0.02)
        au1, av1 = loc(side, -0.13)
        b.add_cyl(au0, av0, z0 + 0.46, z0 + 0.65, 0.014, 0.014, 8, "AACC_Metal_Dark")
        b.add_cyl(au1, av1, z0 + 0.46, z0 + 0.65, 0.014, 0.014, 8, "AACC_Metal_Dark")
        pts_arm = [
            loc(side - 0.024, -0.17), loc(side + 0.024, -0.17),
            loc(side + 0.024, 0.12), loc(side - 0.024, 0.12),
        ]
        b.add_prism(pts_arm, z0 + 0.648, z0 + 0.678, "AACC_Metal_Dark")


def add_lounge_seating(b: UVBuilder, uc: float, vc: float, z0: float, width: float, facing: str,
                       mat_name: str, n_cush: int = 3):
    """Plush beveled modern upholstered sofa or armchair with smooth rounded cushions & rolled arms (int_main_room1.jpg!)."""
    depth = 0.84
    if facing in ("N", "S"):
        u0, u1 = uc - 0.5 * width, uc + 0.5 * width
        v0, v1 = vc - 0.5 * depth, vc + 0.5 * depth
        for lu in (u0 + 0.07, u1 - 0.07):
            for lv in (v0 + 0.07, v1 - 0.07):
                b.add_cyl(lu, lv, z0 + 0.004, z0 + 0.10, 0.020, 0.026, 12, "AACC_Chrome")
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.102, z0 + 0.28, mat_name, 0.028, 3)
        b.add_rounded_box(u0, u0 + 0.14, v0 + 0.02, v1 - 0.02, z0 + 0.26, z0 + 0.63, mat_name, 0.042, 3)
        b.add_rounded_box(u1 - 0.14, u1, v0 + 0.02, v1 - 0.02, z0 + 0.26, z0 + 0.63, mat_name, 0.042, 3)
        bv0, bv1 = (v0 + 0.02, v0 + 0.17) if facing == "N" else (v1 - 0.17, v1 - 0.02)
        b.add_rounded_box(u0 + 0.135, u1 - 0.135, bv0, bv1, z0 + 0.26, z0 + 0.78, mat_name, 0.036, 3)
        inner_u0, inner_u1 = u0 + 0.148, u1 - 0.148
        cw = (inner_u1 - inner_u0) / n_cush
        sv0, sv1 = (v0 + 0.17, v1 - 0.01) if facing == "N" else (v0 + 0.01, v1 - 0.17)
        kb0, kb1 = (v0 + 0.17, v0 + 0.35) if facing == "N" else (v1 - 0.35, v1 - 0.17)
        for i in range(n_cush):
            cu0 = inner_u0 + i * cw + 0.010
            cu1 = inner_u0 + (i + 1) * cw - 0.010
            b.add_rounded_box(cu0, cu1, sv0, sv1, z0 + 0.282, z0 + 0.455, mat_name, 0.048, 3)
            b.add_rounded_box(cu0 + 0.008, cu1 - 0.008, kb0, kb1, z0 + 0.448, z0 + 0.855, mat_name, 0.052, 3)
    else:
        u0, u1 = uc - 0.5 * depth, uc + 0.5 * depth
        v0, v1 = vc - 0.5 * width, vc + 0.5 * width
        for lu in (u0 + 0.07, u1 - 0.07):
            for lv in (v0 + 0.07, v1 - 0.07):
                b.add_cyl(lu, lv, z0 + 0.004, z0 + 0.10, 0.020, 0.026, 12, "AACC_Chrome")
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.102, z0 + 0.28, mat_name, 0.028, 3)
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0, v0 + 0.14, z0 + 0.26, z0 + 0.63, mat_name, 0.042, 3)
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v1 - 0.14, v1, z0 + 0.26, z0 + 0.63, mat_name, 0.042, 3)
        bu0, bu1 = (u0 + 0.02, u0 + 0.17) if facing == "E" else (u1 - 0.17, u1 - 0.02)
        b.add_rounded_box(bu0, bu1, v0 + 0.135, v1 - 0.135, z0 + 0.26, z0 + 0.78, mat_name, 0.036, 3)
        inner_v0, inner_v1 = v0 + 0.148, v1 - 0.148
        cw = (inner_v1 - inner_v0) / n_cush
        su0, su1 = (u0 + 0.17, u1 - 0.01) if facing == "E" else (u0 + 0.01, u1 - 0.17)
        kb0, kb1 = (u0 + 0.17, u0 + 0.35) if facing == "E" else (u1 - 0.35, u1 - 0.17)
        for i in range(n_cush):
            cv0 = inner_v0 + i * cw + 0.010
            cv1 = inner_v0 + (i + 1) * cw - 0.010
            b.add_rounded_box(su0, su1, cv0, cv1, z0 + 0.282, z0 + 0.455, mat_name, 0.048, 3)
            b.add_rounded_box(kb0, kb1, cv0 + 0.008, cv1 - 0.008, z0 + 0.448, z0 + 0.855, mat_name, 0.052, 3)


def add_lion_drum(b: UVBuilder, uc: float, vc: float, z0: float):
    """Iconic AAARCC traditional black-and-red Asian Lion Dance Drum flanking the Lounge fireplace (int_main_room1.jpg!)."""
    b.add_ellipsoid(uc, vc, z0 + 0.27, 0.30, 0.30, 0.265, "AACC_Drum_Black", 22, 12)
    b.add_cyl(uc, vc, z0 + 0.49, z0 + 0.545, 0.25, 0.25, 22, "AACC_Drum_Head")
    # Decorative red satin waist ribbon & brass tack ring around drum head
    b.add_cyl(uc, vc, z0 + 0.11, z0 + 0.18, 0.302, 0.302, 22, "AACC_Drum_Red")
    for i in range(18):
        a = 2.0 * math.pi * i / 18.0
        b.add_ellipsoid(uc + 0.255 * math.cos(a), vc + 0.255 * math.sin(a), z0 + 0.505, 0.012, 0.012, 0.012, "AACC_Brass", 8, 6)


def add_hydroponic_tower(b: UVBuilder, uc: float, vc: float, z0: float):
    """Iconic white multi-tier vertical hydroponic herb tower w/ leafy lettuce & herb sprouts (int_frontdesk.jpg!)."""
    b.add_cyl(uc, vc, z0 + 0.004, z0 + 0.46, 0.28, 0.11, 28, "AACC_Porcelain")
    b.add_cyl(uc, vc, z0 + 0.462, z0 + 1.88, 0.115, 0.115, 24, "AACC_Porcelain")
    for ti, tz in enumerate((0.72, 1.00, 1.28, 1.56, 1.84)):
        b.add_cyl(uc, vc, z0 + tz, z0 + tz + 0.025, 0.26, 0.26, 28, "AACC_Porcelain")
        # 5 lush multi-blade leafy herb/lettuce rosettes sprouting cleanly around each tier!
        for k in range(5):
            a_pod = 2.0 * math.pi * k / 5.0 + ti * 0.62
            pu_c = uc + 0.175 * math.cos(a_pod)
            pv_c = vc + 0.175 * math.sin(a_pod)
            zb = z0 + tz + 0.026
            for lf in range(5):
                ang = a_pod + (lf - 2) * 0.58
                ca, sa = math.cos(ang), math.sin(ang)
                reach = 0.068 + (lf % 2) * 0.022
                w_lf = 0.024
                h_mid = 0.055 + (lf % 3) * 0.018
                h_tip = 0.042 + ((lf + ti) % 2) * 0.028
                px, py = -sa * w_lf, ca * w_lf
                u1, v1 = pu_c + 0.55 * reach * ca, pv_c + 0.55 * reach * sa
                u2, v2 = pu_c + reach * ca, pv_c + reach * sa
                b.add_quad([(pu_c - px * 0.35, pv_c - py * 0.35, zb), (pu_c + px * 0.35, pv_c + py * 0.35, zb),
                            (u1 + px, v1 + py, zb + h_mid), (u1 - px, v1 - py, zb + h_mid)], "AACC_Foliage_Green")
                b.add_quad([(u1 - px, v1 - py, zb + h_mid), (u1 + px, v1 + py, zb + h_mid),
                            (u2 + px * 0.3, v2 + py * 0.3, zb + h_tip), (u2 - px * 0.3, v2 - py * 0.3, zb + h_tip)], "AACC_Foliage_Green")


def add_recessed_vanity(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, facing: str = "W"):
    """Carved recessed porcelain bathroom vanity sink w/ chrome drain, curved gooseneck faucet, cabinet doors & mirror."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Recessed toe-kick + cabinet carcass stopping below basin bottom (z0+0.68)
    b.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.02, v1 - 0.02, z0 + 0.016, z0 + 0.10, "AACC_Metal_Dark")
    b.add_box(u0, u1, v0, v1, z0 + 0.102, z0 + 0.66, "AACC_Enamel_White")
    # Countertop slab with carved central basin cutout
    bu0, bu1 = uc - 0.17, uc + 0.17
    bv0, bv1 = vc - 0.21, vc + 0.21
    b.add_box(u0, bu0 - 0.002, v0 - 0.01, v1 + 0.01, z0 + 0.80, z0 + 0.855, "AACC_Porcelain")
    b.add_box(bu1 + 0.002, u1, v0 - 0.01, v1 + 0.01, z0 + 0.80, z0 + 0.855, "AACC_Porcelain")
    b.add_box(bu0, bu1, v0 - 0.01, bv0 - 0.002, z0 + 0.80, z0 + 0.855, "AACC_Porcelain")
    b.add_box(bu0, bu1, bv1 + 0.002, v1 + 0.01, z0 + 0.80, z0 + 0.855, "AACC_Porcelain")
    # Full 4-sided apron framing between z0+0.662..z0+0.798 (30mm thick -> >=10mm clear of sink basin!) + raised-panel doors & pulls!
    b.add_box(u0, u0 + 0.032, v0, v1, z0 + 0.662, z0 + 0.798, "AACC_Enamel_White")
    b.add_box(u1 - 0.032, u1, v0, v1, z0 + 0.662, z0 + 0.798, "AACC_Enamel_White")
    b.add_box(u0 + 0.036, u1 - 0.036, v0, v0 + 0.032, z0 + 0.662, z0 + 0.798, "AACC_Enamel_White")
    b.add_box(u0 + 0.036, u1 - 0.036, v1 - 0.032, v1, z0 + 0.662, z0 + 0.798, "AACC_Enamel_White")
    if facing == "W":
        for dv0, dv1 in ((v0 + 0.04, vc - 0.015), (vc + 0.015, v1 - 0.04)):
            b.add_box(u0 - 0.022, u0 - 0.006, dv0, dv1, z0 + 0.14, z0 + 0.64, "AACC_Trim_White")
            b.add_box(u0 - 0.040, u0 - 0.024, (vc - 0.04 if dv0 < vc else vc + 0.04) - 0.008,
                      (vc - 0.04 if dv0 < vc else vc + 0.04) + 0.008, z0 + 0.48, z0 + 0.58, "AACC_Chrome")
    else:
        for du0, du1 in ((u0 + 0.04, uc - 0.015), (uc + 0.015, u1 - 0.04)):
            b.add_box(du0, du1, v0 - 0.022, v0 - 0.006, z0 + 0.14, z0 + 0.64, "AACC_Trim_White")
            b.add_box((uc - 0.04 if du0 < uc else uc + 0.04) - 0.008, (uc - 0.04 if du0 < uc else uc + 0.04) + 0.008,
                      v0 - 0.040, v0 - 0.024, z0 + 0.48, z0 + 0.58, "AACC_Chrome")
    # True recessed basin bottom + inner walls + chrome drain
    b.add_box(bu0 + 0.004, bu1 - 0.004, bv0 + 0.004, bv1 - 0.004, z0 + 0.68, z0 + 0.71, "AACC_Porcelain")
    b.add_box(bu0 + 0.004, bu0 + 0.022, bv0 + 0.004, bv1 - 0.004, z0 + 0.712, z0 + 0.852, "AACC_Porcelain")
    b.add_box(bu1 - 0.022, bu1 - 0.004, bv0 + 0.004, bv1 - 0.004, z0 + 0.712, z0 + 0.852, "AACC_Porcelain")
    b.add_box(bu0 + 0.024, bu1 - 0.024, bv0 + 0.004, bv0 + 0.022, z0 + 0.712, z0 + 0.852, "AACC_Porcelain")
    b.add_box(bu0 + 0.024, bu1 - 0.024, bv1 - 0.022, bv1 - 0.004, z0 + 0.712, z0 + 0.852, "AACC_Porcelain")
    b.add_cyl(uc, vc, z0 + 0.712, z0 + 0.720, 0.026, 0.026, 14, "AACC_Metal_Dark")
    # Curved gooseneck faucet & mirror on back wall
    if facing == "W":
        b.add_cyl(u1 - 0.08, vc, z0 + 0.858, z0 + 1.02, 0.014, 0.012, 12, "AACC_Chrome")
        b.add_box(u1 - 0.21, u1 - 0.075, vc - 0.012, vc + 0.012, z0 + 1.01, z0 + 1.032, "AACC_Chrome")
        b.add_cyl(u1 - 0.20, vc, z0 + 0.96, z0 + 1.012, 0.011, 0.013, 12, "AACC_Chrome")
        b.add_box(u1 - 0.035, u1 - 0.005, vc - 0.34, vc + 0.34, z0 + 1.14, z0 + 1.94, "AACC_Trim_White")
        b.add_box(u1 - 0.048, u1 - 0.037, vc - 0.29, vc + 0.29, z0 + 1.19, z0 + 1.89, "AACC_Mirror")
        b.add_box(u1 - 0.07, u1 - 0.01, vc - 0.22, vc + 0.22, z0 + 2.02, z0 + 2.10, "AACC_Light_Warm")
    else:  # facing "S" (back on North wall v1)
        b.add_cyl(uc, v1 - 0.08, z0 + 0.858, z0 + 1.02, 0.014, 0.012, 12, "AACC_Chrome")
        b.add_box(uc - 0.012, uc + 0.012, v1 - 0.21, v1 - 0.075, z0 + 1.01, z0 + 1.032, "AACC_Chrome")
        b.add_cyl(uc, v1 - 0.20, z0 + 0.96, z0 + 1.012, 0.011, 0.013, 12, "AACC_Chrome")
        b.add_box(uc - 0.34, uc + 0.34, v1 - 0.035, v1 - 0.005, z0 + 1.14, z0 + 1.94, "AACC_Trim_White")
        b.add_box(uc - 0.29, uc + 0.29, v1 - 0.048, v1 - 0.037, z0 + 1.19, z0 + 1.89, "AACC_Mirror")
        b.add_box(uc - 0.22, uc + 0.22, v1 - 0.07, v1 - 0.01, z0 + 2.02, z0 + 2.10, "AACC_Light_Warm")


def add_toilet(b: UVBuilder, uc: float, vc: float, z0: float, facing: str = "W"):
    """Smooth porcelain ADA toilet with tank, seat & flush handle."""
    if facing == "W":
        b.add_box(uc + 0.08, uc + 0.30, vc - 0.20, vc + 0.20, z0 + 0.36, z0 + 0.84, "AACC_Porcelain")
        b.add_cyl(uc - 0.06, vc, z0 + 0.016, z0 + 0.42, 0.16, 0.19, 18, "AACC_Porcelain")
    elif facing == "E":
        b.add_box(uc - 0.30, uc - 0.08, vc - 0.20, vc + 0.20, z0 + 0.36, z0 + 0.84, "AACC_Porcelain")
        b.add_cyl(uc + 0.06, vc, z0 + 0.016, z0 + 0.42, 0.16, 0.19, 18, "AACC_Porcelain")
    else:  # "N"
        b.add_box(uc - 0.20, uc + 0.20, vc - 0.30, vc - 0.08, z0 + 0.36, z0 + 0.84, "AACC_Porcelain")
        b.add_cyl(uc, vc + 0.06, z0 + 0.016, z0 + 0.42, 0.16, 0.19, 18, "AACC_Porcelain")


def add_bookcase_stocked(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                         facing: str = "N", frame_mat: str = "AACC_Enamel_White", n_shelves: int = 6):
    """Built-in colonial bookcase packed with varied colorful books & game boxes (int_main_room1.jpg!)."""
    b.add_box(u0, u0 + 0.05, v0, v1, z0, z1, frame_mat)
    b.add_box(u1 - 0.05, u1, v0, v1, z0, z1, frame_mat)
    b.add_box(u0, u1, v0, v1, z0, z0 + 0.08, frame_mat)
    b.add_box(u0, u1, v0, v1, z1 - 0.07, z1, frame_mat)
    if facing == "N":
        b.add_box(u0 + 0.052, u1 - 0.052, v0, v0 + 0.03, z0 + 0.082, z1 - 0.072, frame_mat)
    else:
        b.add_box(u0 + 0.052, u1 - 0.052, v1 - 0.03, v1, z0 + 0.082, z1 - 0.072, frame_mat)
    # Center divider stile
    um = 0.5 * (u0 + u1)
    if u1 - u0 > 1.0:
        b.add_box(um - 0.025, um + 0.025, v0 + 0.032, v1 - 0.004, z0 + 0.082, z1 - 0.072, frame_mat)
    sh_h = (z1 - z0 - 0.16) / n_shelves
    bmats = ["AACC_Book_0", "AACC_Book_1", "AACC_Book_2", "AACC_Book_3", "AACC_Book_4", "AACC_Book_5"]
    for s in range(n_shelves):
        sz = z0 + 0.082 + s * sh_h
        if s > 0:
            b.add_box(u0 + 0.052, u1 - 0.052, v0 + 0.034, v1 - 0.008, sz - 0.024, sz, frame_mat)
        # Varied slim hardcover volumes with small breathing gaps
        cur_u = u0 + 0.07
        bi = s * 7
        while cur_u < u1 - 0.10:
            if u1 - u0 > 1.0 and abs(cur_u - um) < 0.04:
                cur_u = um + 0.045
                continue
            bw = 0.030 + (bi % 4) * 0.011
            bh = min(sh_h - 0.05, 0.18 + ((bi * 3) % 5) * 0.022)
            if cur_u + bw < u1 - 0.06:
                b.add_box(cur_u, cur_u + bw, v0 + 0.05, v1 - 0.05, sz + 0.007, sz + bh, bmats[bi % len(bmats)])
            cur_u += bw + (0.012 if (bi % 6 == 0) else 0.004)
            bi += 1


def add_cased_door(b: UVBuilder, a0: float, a1: float, b0: float, b1: float, z0: float, z1: float,
                   axis: str = "U", swing: float = 1.0, door_mat: str = "AACC_Wood_HoneyOak",
                   casing_mat: str = "AACC_Trim_White", ajar_deg: float = 55.0):
    """Crisp white colonial cased interior doorway (non-overlapping corner joints) with ajar wood leaf & dual-side chrome levers."""
    def _add_dual_lever(hu: float, hv: float, dw: float, ca: float, sa: float, t: float):
        # Door latch point near free edge (dw - 0.09) on BOTH faces of the door leaf!
        lu = hu + (dw - 0.09) * ca
        lv = hv + (dw - 0.09) * sa
        nu, nv = -sa, ca  # unit normal across leaf thickness (from face 0 to face t)
        for off, nd in ((-0.004, -1.0), (t + 0.004, +1.0)):
            # Brushed-chrome rose escutcheon plate + spindle stem + horizontal lever grip pointing toward hinges
            ru, rv = lu + off * nu, lv + off * nv
            # Rose plate
            rpts = [
                (ru - 0.028 * ca, rv - 0.028 * sa), (ru + 0.028 * ca, rv + 0.028 * sa),
                (ru + 0.028 * ca + 0.012 * nd * nu, rv + 0.028 * sa + 0.012 * nd * nv),
                (ru - 0.028 * ca + 0.012 * nd * nu, rv - 0.028 * sa + 0.012 * nd * nv),
            ]
            b.add_prism(rpts, z0 + 0.915, z0 + 0.975, "AACC_Chrome")
            # Spindle stem projecting 34mm off door face
            spts = [
                (ru - 0.010 * ca + 0.012 * nd * nu, rv - 0.010 * sa + 0.012 * nd * nv),
                (ru + 0.010 * ca + 0.012 * nd * nu, rv + 0.010 * sa + 0.012 * nd * nv),
                (ru + 0.010 * ca + 0.044 * nd * nu, rv + 0.010 * sa + 0.044 * nd * nv),
                (ru - 0.010 * ca + 0.044 * nd * nu, rv - 0.010 * sa + 0.044 * nd * nv),
            ]
            b.add_prism(spts, z0 + 0.935, z0 + 0.955, "AACC_Chrome")
            # Horizontal lever bar extending 11cm toward hinge side
            lpts = [
                (ru - 0.115 * ca + 0.036 * nd * nu, rv - 0.115 * sa + 0.036 * nd * nv),
                (ru + 0.015 * ca + 0.036 * nd * nu, rv + 0.015 * sa + 0.036 * nd * nv),
                (ru + 0.015 * ca + 0.056 * nd * nu, rv + 0.015 * sa + 0.056 * nd * nv),
                (ru - 0.115 * ca + 0.056 * nd * nu, rv - 0.115 * sa + 0.056 * nd * nv),
            ]
            b.add_prism(lpts, z0 + 0.936, z0 + 0.956, "AACC_Chrome")

    if axis == "U":
        b.add_box(a0 + 0.004, a0 + 0.044, b0 - 0.012, b1 + 0.012, z0 + 0.004, z1 - 0.046, casing_mat)
        b.add_box(a1 - 0.044, a1 - 0.004, b0 - 0.012, b1 + 0.012, z0 + 0.004, z1 - 0.046, casing_mat)
        b.add_box(a0 + 0.004, a1 - 0.004, b0 - 0.012, b1 + 0.012, z1 - 0.044, z1 - 0.004, casing_mat)
        if ajar_deg >= 0:
            dw = (a1 - a0) - 0.10
            hu, hv = a0 + 0.05, (b1 if swing > 0 else b0)
            ang = math.radians(ajar_deg * swing)
            ca, sa = math.cos(ang), math.sin(ang)
            t = 0.040
            pts = [(hu, hv), (hu + dw * ca, hv + dw * sa),
                   (hu + dw * ca - t * sa, hv + dw * sa + t * ca), (hu - t * sa, hv + t * ca)]
            b.add_prism(pts, z0 + 0.010, z1 - 0.055, door_mat)
            _add_dual_lever(hu, hv, dw, ca, sa, t)
    else:
        b.add_box(b0 - 0.012, b1 + 0.012, a0 + 0.004, a0 + 0.044, z0 + 0.004, z1 - 0.046, casing_mat)
        b.add_box(b0 - 0.012, b1 + 0.012, a1 - 0.044, a1 - 0.004, z0 + 0.004, z1 - 0.046, casing_mat)
        b.add_box(b0 - 0.012, b1 + 0.012, a0 + 0.004, a1 - 0.004, z1 - 0.044, z1 - 0.004, casing_mat)
        if ajar_deg >= 0:
            dw = (a1 - a0) - 0.10
            hu, hv = (b1 if swing > 0 else b0), a0 + 0.05
            ang = math.radians(90.0 - ajar_deg * swing)
            ca, sa = math.cos(ang), math.sin(ang)
            t = 0.040
            pts = [(hu, hv), (hu + dw * ca, hv + dw * sa),
                   (hu + dw * ca - t * sa, hv + dw * sa + t * ca), (hu - t * sa, hv + t * ca)]
            b.add_prism(pts, z0 + 0.010, z1 - 0.055, door_mat)
            _add_dual_lever(hu, hv, dw, ca, sa, t)


def add_stairwell_rail(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float):
    """Code-compliant colonial oak & white-baluster stairwell safety guardrail (>=8mm clearance between diff-mat parts!)."""
    if abs(u1 - u0) >= abs(v1 - v0):
        vc = 0.5 * (v0 + v1)
        b.add_box(u0 - 0.04, u0 + 0.05, vc - 0.048, vc + 0.048, z0 + 0.014, z0 + 1.03, "AACC_Wood_DarkWalnut")
        b.add_box(u1 - 0.05, u1 + 0.04, vc - 0.048, vc + 0.048, z0 + 0.014, z0 + 1.03, "AACC_Wood_DarkWalnut")
        b.add_box(u0 + 0.058, u1 - 0.058, vc - 0.036, vc + 0.036, z0 + 0.022, z0 + 0.072, "AACC_Trim_White")
        b.add_box(u0 + 0.058, u1 - 0.058, vc - 0.042, vc + 0.042, z0 + 0.93, z0 + 0.99, "AACC_Wood_DarkWalnut")
        nb = max(4, int(abs(u1 - u0) / 0.11))
        for i in range(1, nb):
            bu = (u0 + 0.06) + i * ((u1 - 0.06) - (u0 + 0.06)) / nb
            b.add_box(bu - 0.014, bu + 0.014, vc - 0.014, vc + 0.014, z0 + 0.080, z0 + 0.922, "AACC_Trim_White")
    else:
        uc = 0.5 * (u0 + u1)
        b.add_box(uc - 0.048, uc + 0.048, v0 - 0.04, v0 + 0.05, z0 + 0.014, z0 + 1.03, "AACC_Wood_DarkWalnut")
        b.add_box(uc - 0.048, uc + 0.048, v1 - 0.05, v1 + 0.04, z0 + 0.014, z0 + 1.03, "AACC_Wood_DarkWalnut")
        b.add_box(uc - 0.036, uc + 0.036, v0 + 0.058, v1 - 0.058, z0 + 0.022, z0 + 0.072, "AACC_Trim_White")
        b.add_box(uc - 0.042, uc + 0.042, v0 + 0.058, v1 - 0.058, z0 + 0.93, z0 + 0.99, "AACC_Wood_DarkWalnut")
        nb = max(4, int(abs(v1 - v0) / 0.11))
        for i in range(1, nb):
            bv = (v0 + 0.06) + i * ((v1 - 0.06) - (v0 + 0.06)) / nb
            b.add_box(uc - 0.014, uc + 0.014, bv - 0.014, bv + 0.014, z0 + 0.080, z0 + 0.922, "AACC_Trim_White")


# ---------------------------------------------------------------------------
# 7. COMPLETE WALKABLE 2-LEVEL INTERIOR (PHOTO-MATCHED TO ALL 7 PURDUE ROOMS!)
# ---------------------------------------------------------------------------
def build_interior(b: UVBuilder, g_b: UVBuilder, coll: bpy.types.Collection, root: bpy.types.Object):
    in_u0, in_u1 = U_MAIN_W + T_EXT + 0.012, U_MAIN_E - T_EXT - 0.012
    in_v0, in_v1 = V_MAIN_S + T_EXT + 0.012, V_MAIN_N - T_EXT - 0.012
    se_u0, se_u1, se_v0 = U_SE_W + T_EXT + 0.012, U_SE_STEP - T_EXT - 0.012, V_SE_S + T_EXT + 0.012
    sun_u0, sun_u1 = U_SUN_W + T_EXT + 0.012, U_MAIN_W - 0.012
    sun_v0, sun_v1 = V_SUN_S + T_EXT + 0.012, V_SUN_N - T_EXT - 0.012

    # 7.1 FLOOR SLABS & CEILINGS (F1 Hardwood + Kitchen Tile + West Sunroom + F2 Slab w/ Stairwell Cutout + F2 Ceiling!)
    # F1 Subfloor + Finish Floors (bottom offset 14mm above Z_PLINTH -> ZERO coplanar contact with exterior walls!)
    z_fl1_bot = Z_PLINTH + 0.014
    b.add_box(in_u0, in_u1, -0.45, in_v1, z_fl1_bot, Z_F1, "AACC_Floor_Oak")
    b.add_box(in_u0, U_SE_W + 0.02, in_v0, -0.456, z_fl1_bot, Z_F1, "AACC_Floor_Oak")
    # North & South bay floor extensions (strictly inside bay opening clear of main wall faces!)
    b.add_box(U_NBAY_W + T_EXT + 0.012, U_NBAY_E - T_EXT - 0.012, V_MAIN_N + 0.012, V_NBAY_N - T_EXT - 0.012, z_fl1_bot, Z_F1, "AACC_Floor_Oak")
    b.add_box(U_SBAY_W + T_EXT + 0.012, U_SBAY_E - T_EXT - 0.012, V_SBAY_S + T_EXT + 0.012, V_MAIN_S - 0.012, z_fl1_bot, Z_F1, "AACC_Floor_Oak")
    # West Sunroom F1 honey-oak floor & ceiling
    b.add_box(sun_u0, sun_u1, sun_v0, sun_v1, z_fl1_bot, Z_F1, "AACC_Floor_Oak")
    b.add_box(sun_u0, sun_u1, sun_v0, sun_v1, Z_C1, Z_C1 + 0.06, "AACC_Ceiling_White")
    # SE Kitchen F1 cream ceramic tile floor (u = U_SE_W+0.022..in_u1, v = se_v0..-0.456, int_kitchen2.jpg!)
    b.add_box(U_SE_W + T_EXT + 0.012, in_u1, V_SE_STEP + T_EXT + 0.012, -0.456, z_fl1_bot, Z_F1, "AACC_Tile_Kitchen")
    b.add_box(se_u0, se_u1, se_v0, V_SE_STEP + T_EXT + 0.008, z_fl1_bot, Z_F1, "AACC_Tile_Kitchen")

    # Stairwell Opening Box in F2 Floor Slab: u = 3.05..4.15, v = -0.35..2.75 (straight colonial flight rising North->South!)
    st_u0, st_u1 = 3.05, 4.15
    st_v0, st_v1 = -0.35, 2.75
    # F1 Ceilings & F2 Floor Slabs cleanly partitioned edge-to-edge (ZERO overlap & ZERO Kitchen ceiling crack!)
    f2_rects = [
        (in_u0, st_u0, in_v0, in_v1),                                    # West 2/3 of house (Conference, IT Lab, Nook)
        (st_u0, st_u1, in_v0, st_v0),                                    # South of stairwell
        (st_u0, st_u1, st_v1, in_v1),                                    # North of stairwell
        (st_u1, in_u1, in_v0, in_v1),                                    # East of stairwell (meets se slab cleanly at in_v0!)
        (se_u0, se_u1, se_v0, in_v0),                                    # SE Cross-Gable F1 ceiling & F2 floor (airtight seam!)
        (se_u1, in_u1, V_SE_STEP + T_EXT + 0.012, in_v0),                # SE corner step pocket
    ]
    for rx0, rx1, ry0, ry1 in f2_rects:
        b.add_box(rx0, rx1, ry0, ry1, Z_C1, Z_C1 + 0.05, "AACC_Ceiling_White")
        b.add_box(rx0, rx1, ry0, ry1, Z_C1 + 0.056, Z_F2, "AACC_Floor_Oak")
    # North/South bay F1 ceilings (cleanly inside bay!)
    b.add_box(U_NBAY_W + T_EXT + 0.012, U_NBAY_E - T_EXT - 0.012, V_MAIN_N + 0.012, V_NBAY_N - T_EXT - 0.012, Z_C1, Z_C1 + 0.05, "AACC_Ceiling_White")
    b.add_box(U_SBAY_W + T_EXT + 0.012, U_SBAY_E - T_EXT - 0.012, V_SBAY_S + T_EXT + 0.012, V_MAIN_S - 0.012, Z_C1, Z_C1 + 0.05, "AACC_Ceiling_White")
    # F2 Full Ceiling (Z_C2..Z_C2+0.08, watertight under roof!)
    b.add_box(in_u0, in_u1, in_v0, in_v1, Z_C2, Z_C2 + 0.08, "AACC_Ceiling_White")
    b.add_box(se_u0, se_u1, se_v0, in_v0, Z_C2, Z_C2 + 0.08, "AACC_Ceiling_White")

    # 7.2 WALKABLE COLONIAL OAK STAIRCASE (F1 Entry Hall -> F2 Gallery Nook, u = 3.08..4.12, v = 2.65 -> -0.30!)
    n_st = 14
    st_dv = (2.65 - (-0.30)) / n_st
    st_dz = (Z_F2 - Z_F1) / n_st
    for i in range(n_st):
        sv1 = 2.65 - i * st_dv
        sv0 = sv1 - st_dv
        sz1 = Z_F1 + (i + 1) * st_dz
        b.add_box(3.12, 4.04, sv0, sv1, max(Z_F1 + 0.014, sz1 - st_dz - 0.012), sz1 - 0.042, "AACC_Trim_White")
        b.add_box(3.12, 4.04, sv0 - 0.018, sv1, sz1 - 0.034, sz1, "AACC_Wood_DarkWalnut")
    # Smooth continuous sloped carriage soffit underneath stairs (15mm inset clear of stringers!)
    b.add_sloped_prism_v(3.135, 4.065, 2.62, Z_F1 - 0.02, Z_F1 + 0.05, -0.28, Z_F2 - 0.34, Z_F2 - 0.08, "AACC_Ceiling_White")
    # Continuous sloped dark-walnut stringers, sloped handrail & slim white vertical balusters!
    b.add_sloped_prism_v(3.06, 3.115, 2.65, Z_F1 + 0.004, Z_F1 + 0.24, -0.30, Z_F2 - 0.16, Z_F2 + 0.08, "AACC_Trim_White")
    b.add_sloped_prism_v(4.085, 4.14, 2.65, Z_F1 + 0.004, Z_F1 + 0.24, -0.30, Z_F2 - 0.16, Z_F2 + 0.08, "AACC_Trim_White")
    # Newel posts + continuous sloped walnut handrail along East open edge (cleanly >=8mm clear of F2 East stairwell rail!)
    for nv, nz in ((2.62, Z_F1), (-0.30, Z_F2)):
        b.add_box(4.035, 4.105, nv - 0.045, nv + 0.045, nz + 0.006, nz + 1.02, "AACC_Wood_DarkWalnut")
    b.add_sloped_prism_v(4.045, 4.100, 2.62, Z_F1 + 0.89, Z_F1 + 0.95, -0.30, Z_F2 + 0.89, Z_F2 + 0.95, "AACC_Wood_DarkWalnut")
    for i in range(1, 22):
        f = i / 22.0
        bv = 2.62 + f * (-0.30 - 2.62)
        bz = Z_F1 + f * (Z_F2 - Z_F1)
        b.add_box(4.060, 4.086, bv - 0.013, bv + 0.013, bz + 0.08, bz + 0.884, "AACC_Trim_White")
    # Complete F2 stairwell safety guardrails (cleanly >=8mm clear of East wall u=4.16 & sloped stair handrail u<=4.100!)
    add_stairwell_rail(b, st_u0 - 0.06, st_u0 - 0.01, st_v0, st_v1, Z_F2)
    add_stairwell_rail(b, st_u0, st_u1 - 0.04, st_v1 + 0.01, st_v1 + 0.07, Z_F2)
    add_stairwell_rail(b, st_u1 - 0.032, st_u1 - 0.012, st_v0, st_v1, Z_F2)

    # -------------------------------------------------------------------------
    # 7.3 FLOOR 1 PARTITIONS & PHOTO-MATCHED ROOMS!
    # -------------------------------------------------------------------------
    z0, z1 = Z_F1 + 0.004, Z_C1 - 0.004
    # Main E-W dividing wall separating North Lounge/Entry from South Dining/Restroom/Kitchen at v = -0.45
    b.add_wall_u_punched(in_u0, in_u1, -0.52, -0.38, z0, z1, [
        (-2.55, -1.25, z0, z0 + 2.18),  # Wide prayer-flag doorway Lounge <-> Dining Room (int_main_room1.jpg!)
        (4.30, 5.20, z0, z0 + 2.16),    # Entry Hall <-> Kitchen doorway
    ], "AACC_Wall_Cream")
    add_cased_door(b, -2.55, -1.25, -0.52, -0.38, z0, z0 + 2.18, axis="U", ajar_deg=-1.0)
    add_cased_door(b, 4.30, 5.20, -0.52, -0.38, z0, z0 + 2.16, axis="U", ajar_deg=-1.0)
    # Partition separating Main Lounge (West) from Front Entry / Stair Hall (East) at u = 2.86
    b.add_wall_v_punched(2.80, 2.94, -0.376, in_v1, z0, z1, [
        (1.65, 2.95, z0, z0 + 2.22),    # Wide cased archway Front Entry <-> Main Lounge!
    ], "AACC_Wall_Cream")
    add_cased_door(b, 1.65, 2.95, 2.80, 2.94, z0, z0 + 2.22, axis="V", ajar_deg=-1.0)
    # Partition separating Dining Room (West) from SE Kitchen (East) FLUSH w/ SE West cheek U_SE_W+T_EXT & sealed to V_MAIN_S+T_EXT!
    kw_u0, kw_u1 = U_SE_W + T_EXT - 0.12, U_SE_W + T_EXT
    b.add_wall_v_punched(kw_u0, kw_u1, V_MAIN_S + T_EXT, -0.524, z0, z1, [
        (-3.15, -2.25, z0, z0 + 2.16),  # Unobstructed Dining Room <-> Kitchen cased doorway!
    ], "AACC_Wall_Cream")
    add_cased_door(b, -3.15, -2.25, kw_u0, kw_u1, z0, z0 + 2.16, axis="V", ajar_deg=-1.0)
    # 1F ADA Restroom enclosure (u = 0.02..kw_u0, v = -2.12..-0.524, solidly mounts packed ADA wheelchair plaque & mini-split AC!)
    b.add_wall_v_punched(-0.08, 0.04, -2.12, -0.524, z0, z1, [
        (-1.72, -0.82, z0, z0 + 2.10),  # ADA Restroom doorway (int_dining_veggies1.jpg!)
    ], "AACC_Wall_Cream")
    b.add_box(0.044, kw_u0 - 0.004, -2.12, -2.00, z0, z1, "AACC_Wall_Cream")
    add_cased_door(b, -1.72, -0.82, -0.08, 0.04, z0, z0 + 2.10, axis="V", swing=+1.0, door_mat="AACC_Wood_HoneyOak", ajar_deg=12.0)
    # Crisp Packed Blue & White ADA Restroom Wheelchair Plaque & Mini-Split AC Unit solidly wall-mounted on West ADA Restroom wall!
    add_framed_graphic(g_b, -0.104, -0.084, -2.03, -1.83, z0 + 1.32, z0 + 1.58, "W", "AACC_ADA_Sign", "AACC_ADA_Blue", pad=0.008)
    b.add_box(-0.32, -0.084, -1.96, -1.10, z0 + 2.16, z0 + 2.40, "AACC_Enamel_White")
    # Crisp white colonial casing jambs framing North & South projecting bay openings (strictly flush w/ bay inner walls!)
    add_cased_door(b, U_NBAY_W + T_EXT, U_NBAY_E - T_EXT, V_MAIN_N - T_EXT, V_MAIN_N, Z_F1 + 0.04, Z_C1 - 0.14, axis="U", ajar_deg=-1.0)
    add_cased_door(b, U_SBAY_W + T_EXT, U_SBAY_E - T_EXT, V_MAIN_S, V_MAIN_S + T_EXT, Z_F1 + 0.04, Z_C1 - 0.14, axis="U", ajar_deg=-1.0)

    # Continuous subtle white colonial baseboards across F1 rooms (cleanly clear of doorways, fireplace, cabinets & floor z0+0.008!)
    bb_z0, bb_z1 = z0 + 0.008, z0 + 0.125
    b.add_box(sun_u0 + 0.006, sun_u0 + 0.022, sun_v0 + 0.06, sun_v1 - 0.06, bb_z0, bb_z1, "AACC_Trim_White")
    b.add_box(sun_u1 - 0.022, sun_u1 - 0.006, 1.40, sun_v1 - 0.06, bb_z0, bb_z1, "AACC_Trim_White")
    b.add_box(sun_u1 - 0.022, sun_u1 - 0.006, sun_v0 + 0.06, -0.02, bb_z0, bb_z1, "AACC_Trim_White")
    b.add_box(in_u0 + 0.006, in_u0 + 0.022, 1.42, in_v1 - 0.06, bb_z0, bb_z1, "AACC_Trim_White")          # Lounge West (strictly North of Sunroom door!)
    b.add_box(in_u0 + 0.006, in_u0 + 0.022, -0.36, -0.02, bb_z0, bb_z1, "AACC_Trim_White")               # Lounge West South stub
    b.add_box(in_u0 + 0.06, -2.58, -0.372, -0.354, bb_z0, bb_z1, "AACC_Trim_White")                      # Lounge South West of Dining door
    b.add_box(in_u0 + 0.006, in_u0 + 0.022, in_v0 + 0.06, -0.56, bb_z0, bb_z1, "AACC_Trim_White")        # Dining West wall
    b.add_box(in_u0 + 0.06, -2.58, -0.542, -0.526, bb_z0, bb_z1, "AACC_Trim_White")                      # Dining North West stub
    b.add_box(-1.20, -0.10, -0.542, -0.526, bb_z0, bb_z1, "AACC_Trim_White")                             # Dining North center
    b.add_box(2.946, 3.04, in_v1 - 0.022, in_v1 - 0.006, bb_z0, bb_z1, "AACC_Trim_White")                # Entry North West stub
    b.add_box(in_u1 - 0.022, in_u1 - 0.006, -0.34, in_v1 - 0.06, bb_z0, bb_z1, "AACC_Trim_White")        # Entry East wall

    # --- ROOM 1A: WEST SUNROOM & WELCOME DESK (int_frontdesk.jpg!) ---
    # Black entrance welcome mat inside South ADA door
    b.add_box(-5.05, -4.05, sun_v0 + 0.10, sun_v0 + 0.92, z0 + 0.002, z0 + 0.014, "AACC_Mat_Dark")
    # Iconic White 5-Tier Hydroponic Herb Tower by West windows (lush leafy herb sprouts!)
    add_hydroponic_tower(b, -5.32, -0.55, z0)
    # Detailed 14-Fin White Ribbed Cast-Iron Radiator under West windows w/ feet, manifold tie pipes & brass valve!
    for ri in range(14):
        rv = 0.24 + ri * 0.068
        b.add_rounded_box(-5.64, -5.42, rv, rv + 0.044, z0 + 0.075, z0 + 0.64, "AACC_Enamel_White", 0.010, 2)
    for fv in (0.26, 1.14):
        b.add_box(-5.63, -5.43, fv - 0.018, fv + 0.018, z0 + 0.004, z0 + 0.074, "AACC_Enamel_White")
    b.add_box(-5.56, -5.50, 0.22, 1.18, z0 + 0.14, z0 + 0.18, "AACC_Enamel_White")
    b.add_box(-5.56, -5.50, 0.22, 1.18, z0 + 0.54, z0 + 0.58, "AACC_Enamel_White")
    b.add_cyl(-5.53, 0.19, z0 + 0.004, z0 + 0.19, 0.016, 0.016, 10, "AACC_Brass")
    b.add_cyl(-5.53, 0.19, z0 + 0.192, z0 + 0.214, 0.036, 0.036, 12, "AACC_Metal_Dark")
    # Slim white radiator top console shelf holding potted herb cleanly above fins!
    b.add_box(-5.68, -5.36, 0.20, 1.20, z0 + 0.68, z0 + 0.715, "AACC_Wood_HoneyOak")
    add_potted_plant(b, -5.50, 0.68, z0 + 0.718, scale=0.62)
    # Welcome Desk across North end (u = -5.55..-3.65, v = 1.65..2.32)
    b.add_box(-5.55, -3.65, 1.68, 2.28, z0, z0 + 0.78, "AACC_Fabric_Grey")
    b.add_box(-5.58, -3.62, 1.64, 2.32, z0 + 0.782, z0 + 0.84, "AACC_Wood_HoneyOak")
    # Wood-framed clear acrylic reception divider atop desk (int_frontdesk.jpg!)
    b.add_box(-5.55, -5.49, 1.66, 1.72, z0 + 0.842, z0 + 1.66, "AACC_Wood_HoneyOak")
    b.add_box(-3.71, -3.65, 1.66, 1.72, z0 + 0.842, z0 + 1.66, "AACC_Wood_HoneyOak")
    b.add_box(-5.55, -3.65, 1.66, 1.72, z0 + 1.62, z0 + 1.68, "AACC_Wood_HoneyOak")
    b.add_quad([(-5.485, 1.69, z0 + 0.846), (-3.715, 1.69, z0 + 0.846),
                (-3.715, 1.69, z0 + 1.618), (-5.485, 1.69, z0 + 1.618)], "AACC_Glass")
    add_prayer_flags(b, -5.35, 1.64, -3.85, 1.64, z0 + 0.74, n_flags=7, sag=0.05)
    # Check-in staff swivel chair behind desk + wooden check-in stool by East door + cast-iron radiator!
    add_swivel_chair(b, -4.55, 2.66, z0, 180.0)
    b.add_cyl(-3.42, 0.95, z0 + 0.62, z0 + 0.66, 0.16, 0.16, 14, "AACC_Wood_HoneyOak")
    for sx, sy in ((-0.10, -0.10), (0.10, -0.10), (-0.10, 0.10), (0.10, 0.10)):
        b.add_cyl(-3.42 + sx, 0.95 + sy, z0 + 0.004, z0 + 0.62, 0.018, 0.016, 8, "AACC_Wood_HoneyOak")
    # White ribbed cast-iron radiator under North sunroom window
    for ri in range(10):
        ru = -4.20 + ri * 0.065
        b.add_box(ru, ru + 0.042, sun_v1 - 0.24, sun_v1 - 0.04, z0 + 0.06, z0 + 0.52, "AACC_Enamel_White")
    add_ceiling_dome(b, -4.55, 0.55, Z_C1)
    add_fixture_light(coll, root, "L_F1_Sunroom", -4.55, 0.55, Z_C1 - 0.14, 0.45, 0.45, 125.0)

    # --- ROOM 1B: MAIN CULTURAL LOUNGE & LIBRARY (int_main_room1.jpg!) ---
    # Centered Colonial White Fireplace Mantel + Red-Brick Hearth Surround + 65" Wall TV on South wall (u = -0.75..+1.05, v = -0.37..+0.02)!
    fp_uc = 0.15
    b.add_box(fp_uc - 0.90, fp_uc + 0.90, -0.37, 0.02, z0, z1, "AACC_Wall_Cream")
    # Mantel pilasters, frieze, and projecting colonial shelf (resting cleanly atop hearth slab z0+0.036!)
    b.add_box(fp_uc - 0.78, fp_uc - 0.52, 0.026, 0.10, z0 + 0.036, z0 + 1.18, "AACC_Trim_White")
    b.add_box(fp_uc + 0.52, fp_uc + 0.78, 0.026, 0.10, z0 + 0.036, z0 + 1.18, "AACC_Trim_White")
    b.add_box(fp_uc - 0.78, fp_uc + 0.78, 0.026, 0.10, z0 + 0.94, z0 + 1.18, "AACC_Trim_White")
    b.add_box(fp_uc - 0.88, fp_uc + 0.88, 0.026, 0.24, z0 + 1.182, z0 + 1.26, "AACC_Trim_White")
    # Red brick surround + recessed dark hearth firebox + hearth slab
    b.add_box(fp_uc - 0.51, fp_uc + 0.51, 0.026, 0.072, z0 + 0.036, z0 + 0.935, "AACC_Brick_Chimney")
    b.add_box(fp_uc - 0.34, fp_uc + 0.34, 0.076, 0.092, z0 + 0.038, z0 + 0.72, "AACC_Firebox_Black")
    b.add_box(fp_uc - 0.84, fp_uc + 0.84, 0.026, 0.42, z0 + 0.004, z0 + 0.034, "AACC_Tile_Bath")
    # Large 65" flat-screen TV mounted cleanly above mantel + trailing mantel greenery!
    b.add_box(fp_uc - 0.74, fp_uc + 0.74, 0.030, 0.075, z0 + 1.32, z0 + 2.14, "AACC_Metal_Dark")
    b.add_box(fp_uc - 0.71, fp_uc + 0.71, 0.076, 0.086, z0 + 1.35, z0 + 2.11, "AACC_TV_Screen")
    add_potted_plant(b, fp_uc - 0.74, 0.13, z0 + 1.26, scale=0.52)
    add_potted_plant(b, fp_uc + 0.74, 0.13, z0 + 1.26, scale=0.52)
    # TWO ICONIC BLACK-AND-RED TRADITIONAL ASIAN LION DANCE DRUMS flanking the hearth!
    add_lion_drum(b, fp_uc - 1.12, 0.36, z0)
    add_lion_drum(b, fp_uc + 1.12, 0.36, z0)
    # Built-in Recessed White Floor-to-Ceiling Library Bookcase EAST of Fireplace (u = 1.22..2.66, int_main_room1.jpg!)
    add_bookcase_stocked(b, 1.24, 2.66, -0.36, 0.02, z0, z0 + 2.34, facing="N")
    # Colorful Prayer Flags draped across Dining Room doorway WEST of Fireplace!
    add_prayer_flags(b, -2.48, -0.38, -1.32, -0.38, z0 + 2.14, n_flags=8, sag=0.07)
    # Woven Sage-Grey Area Rug + White Leather Sofa + 2 Textured Grey Armchairs + Corner Accent Chair + Mahogany/Steel Coffee Table w/ Origami Bowl!
    b.add_box(-1.55, 1.85, 0.62, 3.25, z0 + 0.002, z0 + 0.014, "AACC_Rug_SageGrey")
    add_lounge_seating(b, fp_uc, 2.90, z0 + 0.015, 2.05, facing="S", mat_name="AACC_Leather_White", n_cush=3)
    add_lounge_seating(b, -1.25, 1.78, z0 + 0.015, 0.92, facing="E", mat_name="AACC_Fabric_Grey", n_cush=1)
    add_lounge_seating(b, 1.55, 1.78, z0 + 0.015, 0.92, facing="W", mat_name="AACC_Fabric_Grey", n_cush=1)
    add_lounge_seating(b, -2.35, 0.72, z0 + 0.004, 0.84, facing="E", mat_name="AACC_Leather_White", n_cush=1)
    # Mahogany & brushed-steel coffee table + translucent glass bowl filled w/ colorful origami cranes + potted plant!
    b.add_box(fp_uc - 0.62, fp_uc + 0.62, 1.28, 1.98, z0 + 0.42, z0 + 0.46, "AACC_Wood_Mahogany")
    for lu in (fp_uc - 0.58, fp_uc + 0.55):
        for lv in (1.32, 1.91):
            b.add_box(lu, lu + 0.03, lv, lv + 0.03, z0 + 0.016, z0 + 0.418, "AACC_Chrome")
    b.add_cyl(fp_uc, 1.62, z0 + 0.464, z0 + 0.56, 0.11, 0.17, 18, "AACC_Porcelain")
    for oc_i, (du, dv, dz, om) in enumerate((
        (-0.05, 0.03, 0.562, "AACC_Flag_Red"), (0.06, -0.02, 0.562, "AACC_Flag_Yellow"),
        (0.01, 0.06, 0.568, "AACC_Flag_Blue"), (-0.04, -0.05, 0.565, "AACC_Flag_Green"),
        (0.05, 0.04, 0.578, "AACC_Flag_Orange"), (-0.01, -0.01, 0.586, "AACC_Flag_Red"),
    )):
        b.add_box(fp_uc + du - 0.035, fp_uc + du + 0.035, 1.62 + dv - 0.025, 1.62 + dv + 0.025, z0 + dz, z0 + dz + 0.032, om)
    add_potted_plant(b, fp_uc + 0.36, 1.62, z0 + 0.46, scale=0.45)
    # Framed Asian American Heritage Poster on West wall (strictly North of Sunroom doorway v=0.05..1.35!) + Ceiling Dome & Lights!
    add_framed_graphic(g_b, in_u0 + 0.012, in_u0 + 0.048, 1.54, 2.64, z0 + 1.25, z0 + 2.08, "E", "AACC_Mural_A", "AACC_Wood_HoneyOak")
    add_ceiling_dome(b, fp_uc, 1.85, Z_C1)
    add_fixture_light(coll, root, "L_F1_Lounge_C", fp_uc, 1.85, Z_C1 - 0.14, 0.65, 0.65, 180.0)
    add_fixture_light(coll, root, "L_F1_Lounge_W", -1.85, 1.85, Z_C1 - 0.14, 0.48, 0.48, 95.0)

    # --- ROOM 1C: SOUTH DINING AREA / PANTRY (int_dining_veggies1.jpg & int_dining_veggies3.jpg!) ---
    # Signature Packed Black-and-White Asian Botanical Accent Wallpaper flanking & above South bay window!
    uvs_wp = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    g_b.add_quad([(in_u0 + 0.02, in_v0 + 0.012, z0 + 0.14), (U_SBAY_W + 0.10, in_v0 + 0.012, z0 + 0.14),
                  (U_SBAY_W + 0.10, in_v0 + 0.012, z1 - 0.04), (in_u0 + 0.02, in_v0 + 0.012, z1 - 0.04)], "AACC_Wallpaper_Botanical", uvs_wp)
    g_b.add_quad([(U_SBAY_E - 0.10, in_v0 + 0.012, z0 + 0.14), (1.16, in_v0 + 0.012, z0 + 0.14),
                  (1.16, in_v0 + 0.012, z1 - 0.04), (U_SBAY_E - 0.10, in_v0 + 0.012, z1 - 0.04)], "AACC_Wallpaper_Botanical", uvs_wp)
    # Black-draped credenza beneath 3-window South bay lined with 5 potted herbs/plants (cleanly clear of bay side casings!)
    sb_uc = 0.5 * (U_SBAY_W + U_SBAY_E)
    b.add_box(U_SBAY_W + 0.30, U_SBAY_E - 0.30, V_SBAY_S + T_EXT + 0.04, V_SBAY_S + T_EXT + 0.48, z0, z0 + 0.74, "AACC_Cloth_Black")
    for pu in (sb_uc - 0.66, sb_uc - 0.33, sb_uc, sb_uc + 0.33, sb_uc + 0.66):
        add_potted_plant(b, pu, V_SBAY_S + T_EXT + 0.26, z0 + 0.742, scale=0.58)
    # Purple-and-white rolling pantry snack cart stocked with noodle cups & snacks (int_dining_veggies3.jpg!)
    b.add_box(0.32, 1.08, in_v0 + 0.08, in_v0 + 0.48, z0 + 0.08, z0 + 0.12, "AACC_Cart_Purple")
    b.add_box(0.32, 1.08, in_v0 + 0.08, in_v0 + 0.48, z0 + 0.42, z0 + 0.46, "AACC_Cart_Purple")
    b.add_box(0.32, 1.08, in_v0 + 0.08, in_v0 + 0.48, z0 + 0.76, z0 + 0.80, "AACC_Cart_Purple")
    for cu in (0.35, 1.05):
        for cv in (in_v0 + 0.11, in_v0 + 0.45):
            b.add_cyl(cu, cv, z0 + 0.004, z0 + 0.80, 0.016, 0.016, 8, "AACC_Cart_Purple")
    for idx_s, su in enumerate((0.44, 0.62, 0.80, 0.96)):
        b.add_cyl(su, in_v0 + 0.28, z0 + 0.804, z0 + 0.93, 0.048, 0.056, 12, f"AACC_Book_{idx_s % 5}")
        b.add_box(su - 0.06, su + 0.06, in_v0 + 0.18, in_v0 + 0.38, z0 + 0.464, z0 + 0.58, f"AACC_Flag_{['Red','Yellow','Orange','Green'][idx_s]}")
    # Round Honey-Oak Dining Table (40 smooth segs!) w/ 4 turned legs, 40-seg wooden snack bowl & 4 contoured white café/folding chairs!
    dt_u, dt_v = -1.25, -2.05
    b.add_cyl(dt_u, dt_v, z0 + 0.72, z0 + 0.76, 0.64, 0.64, 40, "AACC_Wood_HoneyOak", smooth=True)
    b.add_cyl(dt_u, dt_v, z0 + 0.68, z0 + 0.718, 0.54, 0.56, 36, "AACC_Wood_HoneyOak", smooth=True)
    for ang in (45, 135, 225, 315):
        lu = dt_u + 0.42 * math.cos(math.radians(ang))
        lv = dt_v + 0.42 * math.sin(math.radians(ang))
        b.add_cyl(lu, lv, z0 + 0.004, z0 + 0.718, 0.022, 0.032, 16, "AACC_Wood_HoneyOak", smooth=True)
    # Smooth 40-segment wooden center fruit/snack bowl w/ organic smooth fruit assortment!
    b.add_cyl(dt_u, dt_v, z0 + 0.762, z0 + 0.85, 0.14, 0.21, 40, "AACC_Wicker", smooth=True)
    b.add_ellipsoid(dt_u - 0.05, dt_v + 0.02, z0 + 0.875, 0.068, 0.058, 0.044, "AACC_Flag_Orange", 16, 10)
    b.add_ellipsoid(dt_u + 0.055, dt_v - 0.03, z0 + 0.880, 0.062, 0.055, 0.042, "AACC_Flag_Yellow", 16, 10)
    b.add_ellipsoid(dt_u + 0.01, dt_v + 0.055, z0 + 0.872, 0.054, 0.052, 0.040, "AACC_Flag_Red", 16, 10)
    # 4 Contoured Reclined-Back White Folding/Café Chairs (splayed legs, rounded contoured seat & gently curved angled backrest!)
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        ca_c, sa_c = math.cos(rad), math.sin(rad)
        # Local chair coords: +x = outward away from table (back of chair), +y = sideways across chair width
        cu, cv = dt_u + 0.78 * ca_c, dt_v + 0.78 * sa_c

        def cloc(lx: float, ly: float) -> tuple[float, float]:
            return (cu + lx * ca_c - ly * sa_c, cv + lx * sa_c + ly * ca_c)

        # Rounded contoured seat pan
        sp_pts = [cloc(-0.18, -0.17), cloc(-0.15, -0.20), cloc(0.15, -0.20), cloc(0.18, -0.16),
                  cloc(0.18, 0.16), cloc(0.15, 0.20), cloc(-0.15, 0.20), cloc(-0.18, 0.17)]
        b.add_prism(sp_pts, z0 + 0.435, z0 + 0.464, "AACC_Enamel_White", smooth_sides=True)
        # 4 Splayed tubular white steel legs (angled gracefully outward toward floor!)
        for sx, sy in ((-0.14, -0.16), (-0.14, 0.16), (0.14, -0.16), (0.14, 0.16)):
            u_top, v_top = cloc(sx, sy)
            u_bot, v_bot = cloc(sx * 1.24, sy * 1.12)
            # 2-segment angled leg
            u_mid, v_mid = 0.5 * (u_top + u_bot), 0.5 * (v_top + v_bot)
            b.add_cyl(u_bot, v_bot, z0 + 0.004, z0 + 0.22, 0.011, 0.012, 10, "AACC_Enamel_White")
            b.add_cyl(u_mid, v_mid, z0 + 0.21, z0 + 0.44, 0.012, 0.012, 10, "AACC_Enamel_White")
        # Gently reclined backrest uprights (angled back ~10 deg!)
        for sy in (-0.155, 0.155):
            u_b0, v_b0 = cloc(0.15, sy)
            u_b1, v_b1 = cloc(0.20, sy)
            b.add_cyl(u_b0, v_b0, z0 + 0.45, z0 + 0.64, 0.012, 0.012, 10, "AACC_Enamel_White")
            b.add_cyl(u_b1, v_b1, z0 + 0.62, z0 + 0.81, 0.012, 0.012, 10, "AACC_Enamel_White")
        # Smooth 7-segment gently curved ergonomic contoured backrest panel!
        bo, bi = [], []
        for ai in range(8):
            t = -1.0 + 2.0 * ai / 7.0
            ly = 0.195 * t
            lx_out = 0.225 - 0.042 * (t * t)
            lx_in = lx_out - 0.022
            bo.append(cloc(lx_out, ly))
            bi.append(cloc(lx_in, ly))
        b.add_prism(bo + list(reversed(bi)), z0 + 0.65, z0 + 0.82, "AACC_Enamel_White", smooth_sides=True)
    # Overhead cultural prayer flags & ceiling dome in Dining Room
    add_prayer_flags(b, -2.55, -2.10, -0.25, -2.10, Z_C1 - 0.16, n_flags=8, sag=0.14)
    add_ceiling_dome(b, -1.25, -2.05, Z_C1)
    add_fixture_light(coll, root, "L_F1_Dining", -1.25, -2.05, Z_C1 - 0.14, 0.55, 0.55, 145.0)

    # --- ROOM 1D: 1F ADA RESTROOM (u = 0.04..kw_u0, v = -1.98..-0.54) ---
    b.add_box(0.05, kw_u0 - 0.01, -1.98, -0.55, z0 + 0.002, z0 + 0.014, "AACC_Tile_Bath")
    add_recessed_vanity(b, 0.72, kw_u0 - 0.02, -1.68, -0.84, z0, facing="W")
    add_toilet(b, 0.36, -0.78, z0, facing="N")  # Cleanly 16cm clear of vanity cabinet doors -> ZERO SAT overlap!
    b.add_box(0.08, 0.96, -1.96, -1.92, z0 + 0.84, z0 + 0.88, "AACC_Chrome")  # ADA grab bar
    add_ceiling_dome(b, 0.60, -1.20, Z_C1, "AACC_Light_Cool")
    add_fixture_light(coll, root, "L_F1_Bath", 0.60, -1.20, Z_C1 - 0.14, 0.36, 0.36, 90.0, (0.96, 0.98, 1.0))

    # --- ROOM 1E: SE KITCHEN (u = kw_u1..in_u1, v = se_v0..-0.52, int_kitchen2.jpg!) ---
    # Warm taupe accent wall cladding strictly on SOLID West Kitchen wall north of Dining doorway (v = -2.18..-0.54)!
    b.add_box(kw_u1 + 0.006, kw_u1 + 0.026, -2.18, -0.54, z0 + 0.012, z1 - 0.008, "AACC_Wall_KitchenTaupe")
    # Vintage 1927 White Wood-Paneled Lower & Upper Kitchen Cabinets along East wall (raised-panel doors & brushed chrome pulls!)
    b.add_box(in_u1 - 0.56, in_u1 - 0.02, -4.03, -1.37, z0 + 0.004, z0 + 0.095, "AACC_Metal_Dark")
    b.add_box(in_u1 - 0.62, in_u1 - 0.02, -4.05, -1.35, z0 + 0.098, z0 + 0.86, "AACC_Enamel_White")
    for ci in range(4):
        cv0 = -4.00 + ci * 0.65
        cv1 = cv0 + 0.58
        b.add_box(in_u1 - 0.638, in_u1 - 0.622, cv0, cv1, z0 + 0.14, z0 + 0.64, "AACC_Trim_White")
        b.add_box(in_u1 - 0.638, in_u1 - 0.622, cv0, cv1, z0 + 0.68, z0 + 0.83, "AACC_Trim_White")
        b.add_box(in_u1 - 0.654, in_u1 - 0.640, 0.5 * (cv0 + cv1) - 0.06, 0.5 * (cv0 + cv1) + 0.06, z0 + 0.745, z0 + 0.765, "AACC_Chrome")
    b.add_box(in_u1 - 0.65, in_u1 - 0.01, -4.07, -1.33, z0 + 0.862, z0 + 0.905, "AACC_Wood_ButcherBlock")
    # Upper white cabinets flanking East kitchen window (v = -2.65) WITH recessed paneled doors & vertical chrome pulls!
    b.add_box(in_u1 - 0.36, in_u1 - 0.02, -4.05, -3.22, z0 + 1.44, z1 - 0.02, "AACC_Enamel_White")
    b.add_box(in_u1 - 0.36, in_u1 - 0.02, -2.08, -1.35, z0 + 1.44, z1 - 0.02, "AACC_Enamel_White")
    b.add_box(in_u1 - 0.36, in_u1 - 0.02, -3.22, -2.08, z0 + 2.24, z1 - 0.02, "AACC_Enamel_White")
    for cv0, cv1 in ((-4.02, -3.65), (-3.62, -3.25), (-2.05, -1.72), (-1.69, -1.38)):
        b.add_box(in_u1 - 0.380, in_u1 - 0.362, cv0, cv1, z0 + 1.47, z1 - 0.06, "AACC_Trim_White")
        b.add_box(in_u1 - 0.394, in_u1 - 0.382, cv0 + 0.05, cv1 - 0.05, z0 + 1.53, z1 - 0.12, "AACC_Enamel_White")
        pv_h = cv1 - 0.055 if cv0 < -3.7 or cv0 < -1.8 else cv0 + 0.055
        b.add_box(in_u1 - 0.408, in_u1 - 0.395, pv_h - 0.010, pv_h + 0.010, z0 + 1.56, z0 + 1.68, "AACC_Chrome")
    # Stainless Microwave & Drip Coffee Maker on butcher-block counter below East window (int_kitchen2.jpg!)
    b.add_box(in_u1 - 0.56, in_u1 - 0.14, -2.98, -2.42, z0 + 0.908, z0 + 1.20, "AACC_Stainless")
    b.add_box(in_u1 - 0.57, in_u1 - 0.562, -2.92, -2.54, z0 + 0.95, z0 + 1.16, "AACC_Metal_Dark")
    b.add_box(in_u1 - 0.50, in_u1 - 0.22, -2.35, -2.14, z0 + 0.908, z0 + 1.24, "AACC_Metal_Dark")
    # Carved Recessed Stainless Kitchen Sink + Gooseneck Faucet + Paneled Cabinet Doors under South Window!
    b.add_box(1.57, 3.53, se_v0 + 0.02, se_v0 + 0.56, z0 + 0.004, z0 + 0.095, "AACC_Metal_Dark")
    b.add_box(1.55, 3.55, se_v0 + 0.02, se_v0 + 0.62, z0 + 0.098, z0 + 0.66, "AACC_Enamel_White")
    b.add_box(1.55, 3.55, se_v0 + 0.54, se_v0 + 0.62, z0 + 0.662, z0 + 0.86, "AACC_Enamel_White")
    for si in range(3):
        su0 = 1.60 + si * 0.64
        su1 = su0 + 0.58
        b.add_box(su0, su1, se_v0 + 0.622, se_v0 + 0.640, z0 + 0.14, z0 + 0.64, "AACC_Trim_White")
        b.add_box(su0, su1, se_v0 + 0.622, se_v0 + 0.640, z0 + 0.68, z0 + 0.83, "AACC_Trim_White")
        b.add_box(0.5 * (su0 + su1) - 0.05, 0.5 * (su0 + su1) + 0.05, se_v0 + 0.642, se_v0 + 0.658, z0 + 0.745, z0 + 0.765, "AACC_Chrome")
    # Upper white cabinets flanking South kitchen window WITH shaker raised-panel doors & chrome bar pulls (int_kitchen2.jpg!)
    b.add_box(1.42, 2.00, se_v0 + 0.02, se_v0 + 0.36, z0 + 1.44, z1 - 0.02, "AACC_Enamel_White")
    b.add_box(3.10, 3.70, se_v0 + 0.02, se_v0 + 0.36, z0 + 1.44, z1 - 0.02, "AACC_Enamel_White")
    for cu0, cu1, pull_right in ((1.45, 1.97, True), (3.13, 3.67, False)):
        # Crisp shaker stile/rail door frame + recessed center panel + brushed-chrome vertical pull!
        b.add_box(cu0, cu1, se_v0 + 0.362, se_v0 + 0.382, z0 + 1.47, z1 - 0.06, "AACC_Trim_White")
        b.add_box(cu0 + 0.055, cu1 - 0.055, se_v0 + 0.384, se_v0 + 0.394, z0 + 1.54, z1 - 0.13, "AACC_Enamel_White")
        pu_h = cu1 - 0.06 if pull_right else cu0 + 0.06
        b.add_box(pu_h - 0.010, pu_h + 0.010, se_v0 + 0.396, se_v0 + 0.412, z0 + 1.56, z0 + 1.69, "AACC_Chrome")
    # Countertop Drip Coffee Maker + Electric Kettle & Ceramic Mugs on South sink counter (visible in int_f1_kitchen.png!)
    b.add_box(1.66, 1.94, se_v0 + 0.10, se_v0 + 0.36, z0 + 0.908, z0 + 1.24, "AACC_Metal_Dark")
    b.add_box(1.70, 1.90, se_v0 + 0.362, se_v0 + 0.378, z0 + 1.12, z0 + 1.21, "AACC_Stainless")
    b.add_cyl(1.80, se_v0 + 0.44, z0 + 0.910, z0 + 1.07, 0.068, 0.058, 20, "AACC_Porcelain")
    b.add_cyl(3.22, se_v0 + 0.26, z0 + 0.908, z0 + 1.14, 0.072, 0.062, 20, "AACC_Stainless")
    b.add_cyl(3.40, se_v0 + 0.38, z0 + 0.908, z0 + 1.00, 0.040, 0.042, 16, "AACC_Porcelain")
    b.add_cyl(3.08, se_v0 + 0.42, z0 + 0.908, z0 + 1.00, 0.040, 0.042, 16, "AACC_Flag_Red")
    b.add_box(1.55, 2.20, se_v0 + 0.02, se_v0 + 0.64, z0 + 0.862, z0 + 0.905, "AACC_Wood_ButcherBlock")
    b.add_box(2.90, 3.55, se_v0 + 0.02, se_v0 + 0.64, z0 + 0.862, z0 + 0.905, "AACC_Wood_ButcherBlock")
    b.add_box(2.20, 2.90, se_v0 + 0.02, se_v0 + 0.14, z0 + 0.862, z0 + 0.905, "AACC_Wood_ButcherBlock")
    b.add_box(2.20, 2.90, se_v0 + 0.54, se_v0 + 0.64, z0 + 0.862, z0 + 0.905, "AACC_Wood_ButcherBlock")
    # Recessed stainless basin + chrome drain + curved gooseneck faucet
    b.add_box(2.204, 2.896, se_v0 + 0.144, se_v0 + 0.536, z0 + 0.68, z0 + 0.71, "AACC_Stainless")
    b.add_box(2.204, 2.224, se_v0 + 0.144, se_v0 + 0.536, z0 + 0.712, z0 + 0.898, "AACC_Stainless")
    b.add_box(2.876, 2.896, se_v0 + 0.144, se_v0 + 0.536, z0 + 0.712, z0 + 0.898, "AACC_Stainless")
    b.add_cyl(2.55, se_v0 + 0.34, z0 + 0.712, z0 + 0.720, 0.032, 0.032, 14, "AACC_Metal_Dark")
    b.add_cyl(2.55, se_v0 + 0.08, z0 + 0.908, z0 + 1.14, 0.015, 0.013, 12, "AACC_Chrome")
    b.add_box(2.538, 2.562, se_v0 + 0.08, se_v0 + 0.25, z0 + 1.13, z0 + 1.155, "AACC_Chrome")
    b.add_cyl(2.55, se_v0 + 0.24, z0 + 1.07, z0 + 1.132, 0.012, 0.014, 12, "AACC_Chrome")
    # 4-Burner Range + Open Cast-Iron Spider Grates + Red Knobs + Lidded Stockpot + White Range Hood on SOLID West Wall (v = -2.06..-1.28)!
    rg_u0, rg_u1 = kw_u1 + 0.036, kw_u1 + 0.696
    b.add_box(rg_u0, rg_u1, -2.06, -1.28, z0 + 0.012, z0 + 0.90, "AACC_Stainless")
    b.add_box(rg_u1 + 0.002, rg_u1 + 0.025, -2.00, -1.34, z0 + 0.16, z0 + 0.74, "AACC_Metal_Dark")
    b.add_box(rg_u1 + 0.028, rg_u1 + 0.065, -1.94, -1.40, z0 + 0.68, z0 + 0.715, "AACC_Chrome")  # Oven door bar handle!
    for bu in (rg_u0 + 0.19, rg_u0 + 0.48):
        for bv in (-1.86, -1.48):
            # Open 4-bar cast-iron burner grate (clean crossbars + ring!)
            b.add_box(bu - 0.10, bu + 0.10, bv - 0.012, bv + 0.012, z0 + 0.904, z0 + 0.928, "AACC_Metal_Dark")
            b.add_box(bu - 0.012, bu + 0.012, bv - 0.10, bv + 0.10, z0 + 0.904, z0 + 0.928, "AACC_Metal_Dark")
    # Smooth 24-segment lidded stainless stockpot on rear burner!
    b.add_cyl(rg_u0 + 0.19, -1.86, z0 + 0.930, z0 + 1.11, 0.105, 0.105, 24, "AACC_Stainless")
    b.add_cyl(rg_u0 + 0.19, -1.86, z0 + 1.112, z0 + 1.132, 0.110, 0.095, 24, "AACC_Stainless")
    b.add_cyl(rg_u0 + 0.19, -1.86, z0 + 1.134, z0 + 1.158, 0.022, 0.026, 12, "AACC_Metal_Dark")
    for kv in (-1.94, -1.76, -1.58, -1.40):
        b.add_cyl(rg_u1 + 0.02, kv, z0 + 0.80, z0 + 0.84, 0.020, 0.020, 10, "AACC_Red_Knob")
    b.add_box(rg_u0, rg_u1 - 0.04, -2.08, -1.26, z0 + 1.66, z0 + 1.82, "AACC_Enamel_White")
    b.add_box(rg_u0, rg_u0 + 0.42, -2.00, -1.34, z0 + 1.822, z1 - 0.012, "AACC_Wall_KitchenTaupe")
    # Dark Charcoal Double-Door Refrigerator on North Kitchen Wall (u = 2.40..3.24, v = -1.24..-0.56, int_kitchen2.jpg!)
    b.add_box(2.40, 3.24, -1.24, -0.56, z0, z0 + 1.78, "AACC_Fridge_Charcoal")
    b.add_box(2.74, 2.78, -1.27, -1.245, z0 + 1.02, z0 + 1.56, "AACC_Stainless")
    b.add_box(2.86, 2.90, -1.27, -1.245, z0 + 1.02, z0 + 1.56, "AACC_Stainless")
    # Rolling Black-Steel & Dark-Walnut Utility Cart beside range (v = -1.16..-0.60, clear of doorway!)
    b.add_box(1.48, 2.02, -1.16, -0.60, z0 + 0.08, z0 + 0.12, "AACC_Wood_DarkWalnut")
    b.add_box(1.48, 2.02, -1.16, -0.60, z0 + 0.44, z0 + 0.48, "AACC_Wood_DarkWalnut")
    b.add_box(1.48, 2.02, -1.16, -0.60, z0 + 0.80, z0 + 0.84, "AACC_Wood_DarkWalnut")
    for cu in (1.50, 2.00):
        for cv in (-1.14, -0.62):
            b.add_cyl(cu, cv, z0 + 0.004, z0 + 0.90, 0.015, 0.015, 8, "AACC_Metal_Dark")
    b.add_cyl(1.72, -0.78, z0 + 0.844, z0 + 1.02, 0.055, 0.055, 14, "AACC_Stainless")
    b.add_cyl(1.86, -0.98, z0 + 0.844, z0 + 1.02, 0.055, 0.055, 14, "AACC_Stainless")
    add_ceiling_dome(b, 3.55, -2.65, Z_C1, "AACC_Light_Cool")
    add_fixture_light(coll, root, "L_F1_Kitchen", 3.55, -2.65, Z_C1 - 0.14, 0.55, 0.55, 165.0, (0.96, 0.98, 1.0))

    # --- ROOM 1F: FRONT ENTRY VESTIBULE & STAIR HALL (u = 2.94..in_u1, v = -0.38..in_v1) ---
    b.add_box(3.92, 5.04, in_v1 - 0.92, in_v1 - 0.10, z0 + 0.002, z0 + 0.014, "AACC_Mat_Dark")
    add_potted_plant(b, 5.38, 3.72, z0, scale=0.85)
    add_ceiling_dome(b, 4.60, 2.40, Z_C1)
    add_fixture_light(coll, root, "L_F1_EntryHall", 4.60, 2.40, Z_C1 - 0.14, 0.45, 0.45, 125.0)

    # -------------------------------------------------------------------------
    # 7.4 FLOOR 2 PARTITIONS & PHOTO-MATCHED ROOMS!
    # -------------------------------------------------------------------------
    f2_z0, f2_z1 = Z_F2 + 0.004, Z_C2 - 0.004
    # Central 2F Gallery Hall / Nook Spine: v = -0.55 .. +1.05 (u = -0.55 .. +4.15)
    # North 2F Suite Wall (v = +1.05): Conference Room (West) + Archive Closet door + NE Director Office!
    b.add_wall_u_punched(in_u0, st_u0 - 0.09, 0.98, 1.12, f2_z0, f2_z1, [
        (-2.45, -1.65, f2_z0, f2_z0 + 2.08), # Conference Room <-> West Archive/Supply Closet (int_conference_room.jpg!)
        (0.35, 1.25, f2_z0, f2_z0 + 2.12),   # 2F Conference Room doorway
        (1.90, 2.75, f2_z0, f2_z0 + 2.12),   # 2F North Study Alcove archway!
    ], "AACC_Wall_Cream")
    add_cased_door(b, -2.45, -1.65, 0.98, 1.12, f2_z0, f2_z0 + 2.08, axis="U", ajar_deg=-1.0)
    add_cased_door(b, 1.90, 2.75, 0.98, 1.12, f2_z0, f2_z0 + 2.12, axis="U", ajar_deg=-1.0)
    # West Archive Closet stocked shelving behind Conference Room (u = in_u0..-1.06, v = -0.52..0.96)
    add_bookcase_stocked(b, in_u0 + 0.04, -1.12, -0.48, -0.08, f2_z0, f2_z0 + 2.10, facing="N", n_shelves=5)
    # 2F North Study Alcove furnishings (u = 1.66..2.98, v = 1.14..in_v1 — zero bare spaces!)
    b.add_box(1.95, 2.75, 2.85, 3.65, f2_z0 + 0.72, f2_z0 + 0.76, "AACC_Wood_HoneyOak")
    for lu in (2.00, 2.66):
        for lv in (2.90, 3.56):
            b.add_box(lu, lu + 0.04, lv, lv + 0.04, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_HoneyOak")
    add_swivel_chair(b, 2.35, 2.48, f2_z0, 0.0)
    add_potted_plant(b, 1.85, 3.82, f2_z0, scale=0.72)
    add_ceiling_dome(b, 2.32, 2.65, Z_C2)
    add_fixture_light(coll, root, "L_F2_StudyAlcove", 2.32, 2.65, Z_C2 - 0.14, 0.42, 0.42, 105.0)
    b.add_wall_v_punched(1.50, 1.64, 1.124, in_v1, f2_z0, f2_z1, [], "AACC_Wall_Cream")
    b.add_wall_v_punched(4.16, 4.30, 1.124, in_v1, f2_z0, f2_z1, [
        (2.85, 3.72, f2_z0, f2_z0 + 2.12),   # NE Staff Office doorway
    ], "AACC_Wall_Cream")
    # South 2F Suite Wall (v = -0.55): IT Computer Lab (SW: u = in_u0..+1.25) + SE Staff Office (u = +1.35..se_u1) + East 2F Restroom (u = +4.25..in_u1)
    b.add_wall_u_punched(in_u0, 4.25, -0.68, -0.54, f2_z0, f2_z1, [
        (-0.20, 0.72, f2_z0, f2_z0 + 2.12),  # 2F IT Computer Lab doorway
        (2.15, 3.02, f2_z0, f2_z0 + 2.12),   # SE Staff Office doorway
    ], "AACC_Wall_Cream")
    b.add_wall_v_punched(1.24, 1.38, V_MAIN_S + 0.02, -0.684, f2_z0, f2_z1, [], "AACC_Wall_Cream")
    # 2F Restroom Enclosure (East of stair: u = 4.26..in_u1, v = -0.60..+1.12)
    b.add_wall_v_punched(4.16, 4.30, -0.68, 1.12, f2_z0, f2_z1, [
        (-0.48, 0.35, f2_z0, f2_z0 + 2.10),  # 2F Restroom doorway
    ], "AACC_Wall_Cream")
    b.add_box(4.304, in_u1, -0.68, -0.54, f2_z0, f2_z1, "AACC_Wall_Cream")
    b.add_box(4.304, in_u1, 0.98, 1.12, f2_z0, f2_z1, "AACC_Wall_Cream")
    # West Nook Wall closing Gallery Hall at u = -0.95 (v = -0.54..+0.98 — creates exact photo-matched Nook alcove from int_nook.jpg!)
    b.add_box(-1.05, -0.91, -0.536, 0.976, f2_z0, f2_z1, "AACC_Wall_NookBeige")
    # Cased ajar interior doors for all 2F rooms
    add_cased_door(b, 0.35, 1.25, 0.98, 1.12, f2_z0, f2_z0 + 2.12, axis="U", swing=+1.0, ajar_deg=52.0)
    add_cased_door(b, -0.20, 0.72, -0.68, -0.54, f2_z0, f2_z0 + 2.12, axis="U", swing=-1.0, ajar_deg=52.0)
    add_cased_door(b, 2.15, 3.02, -0.68, -0.54, f2_z0, f2_z0 + 2.12, axis="U", swing=-1.0, ajar_deg=48.0)
    add_cased_door(b, -0.48, 0.35, 4.16, 4.30, f2_z0, f2_z0 + 2.10, axis="V", swing=+1.0, ajar_deg=36.0)

    # --- ROOM 2A: 2F GALLERY HALL / NOOK (u = -0.90..+2.95, v = -0.52..+0.96, int_nook.jpg!) ---
    # White board-and-batten colonial wainscot + vertical battens & chair-rail cap along Nook walls (int_nook.jpg!)
    b.add_box(-0.90, 0.28, 0.945, 0.975, f2_z0, f2_z0 + 1.04, "AACC_Trim_White")
    b.add_box(-0.90, 0.28, 0.928, 0.975, f2_z0 + 1.042, f2_z0 + 1.08, "AACC_Trim_White")
    b.add_box(-0.90, -0.28, -0.535, -0.505, f2_z0, f2_z0 + 1.04, "AACC_Trim_White")
    b.add_box(-0.90, -0.28, -0.535, -0.488, f2_z0 + 1.042, f2_z0 + 1.08, "AACC_Trim_White")
    b.add_box(-0.905, -0.875, -0.52, 0.96, f2_z0, f2_z0 + 1.04, "AACC_Trim_White")
    b.add_box(-0.905, -0.858, -0.52, 0.96, f2_z0 + 1.042, f2_z0 + 1.08, "AACC_Trim_White")
    for bu in (-0.72, -0.46, -0.20, 0.06):
        b.add_box(bu - 0.016, bu + 0.016, 0.932, 0.944, f2_z0 + 0.12, f2_z0 + 1.04, "AACC_Trim_White")
    for bv in (-0.30, 0.05, 0.40, 0.75):
        b.add_box(-0.874, -0.862, bv - 0.016, bv + 0.016, f2_z0 + 0.12, f2_z0 + 1.04, "AACC_Trim_White")
    # 2 stacked framed mural prints on West end wall (cleanly above chair-rail cap z=f2_z0+1.08!) + North & South murals
    add_framed_graphic(g_b, -0.90, -0.86, -0.34, 0.78, f2_z0 + 1.74, f2_z0 + 2.30, "E", "AACC_Mural_A", "AACC_Wood_DarkWalnut")
    add_framed_graphic(g_b, -0.90, -0.86, -0.34, 0.78, f2_z0 + 1.12, f2_z0 + 1.68, "E", "AACC_Mural_B", "AACC_Wood_DarkWalnut")
    add_framed_graphic(g_b, -0.78, 0.24, 0.935, 0.972, f2_z0 + 1.24, f2_z0 + 2.14, "S", "AACC_Mural_A", "AACC_Wood_DarkWalnut")
    add_framed_graphic(g_b, -0.82, -0.24, -0.532, -0.495, f2_z0 + 1.24, f2_z0 + 2.14, "N", "AACC_Mural_B", "AACC_Wood_DarkWalnut")
    # White tiled console table centered in Nook w/ lush potted spider plant!
    b.add_box(-0.62, 0.35, -0.08, 0.52, f2_z0 + 0.74, f2_z0 + 0.79, "AACC_Tile_Kitchen")
    for lu in (-0.56, 0.28):
        for lv in (-0.02, 0.44):
            b.add_box(lu, lu + 0.045, lv, lv + 0.045, f2_z0 + 0.004, f2_z0 + 0.738, "AACC_Trim_White")
    add_potted_plant(b, -0.14, 0.22, f2_z0 + 0.792, scale=0.82)
    add_ceiling_dome(b, 0.85, 0.22, Z_C2)
    add_fixture_light(coll, root, "L_F2_Nook", 0.85, 0.22, Z_C2 - 0.14, 0.50, 0.50, 125.0)
    add_ceiling_dome(b, 3.60, 1.20, Z_C2)
    add_fixture_light(coll, root, "L_F2_Stair", 3.60, 1.20, Z_C2 - 0.14, 0.50, 0.50, 120.0)

    # --- ROOM 2B: 2F CONFERENCE ROOM (NW: u = in_u0..1.48, v = 1.14..in_v1, int_conference_room.jpg!) ---
    # Crisp white baseboards (8mm above floor -> ZERO SAT!) + white cast-iron radiator under West window!
    f2_bb0, f2_bb1 = f2_z0 + 0.008, f2_z0 + 0.125
    b.add_box(in_u0 + 0.006, in_u0 + 0.022, 1.16, in_v1 - 0.04, f2_bb0, f2_bb1, "AACC_Trim_White")
    b.add_box(in_u0 + 0.04, 1.46, in_v1 - 0.022, in_v1 - 0.006, f2_bb0, f2_bb1, "AACC_Trim_White")
    b.add_box(1.478, 1.494, 1.16, in_v1 - 0.04, f2_bb0, f2_bb1, "AACC_Trim_White")
    b.add_box(-1.60, 0.30, 1.126, 1.142, f2_bb0, f2_bb1, "AACC_Trim_White")
    # Baseboards in 2F IT Computer Lab (cleanly clear of desk & doorway)
    b.add_box(1.218, 1.234, in_v0 + 0.76, -0.72, f2_bb0, f2_bb1, "AACC_Trim_White")
    b.add_box(in_u0 + 0.04, -0.24, -0.702, -0.686, f2_bb0, f2_bb1, "AACC_Trim_White")
    for ri in range(11):
        rv = 1.48 + ri * 0.072
        b.add_box(in_u0 + 0.05, in_u0 + 0.25, rv, rv + 0.046, f2_z0 + 0.05, f2_z0 + 0.58, "AACC_Enamel_White")
    # Rich Mahogany Conference Table (u = -1.85..+0.25, v = 2.15..3.25) + 6 Contoured Black-Mesh 5-Star Swivel Chairs!
    b.add_box(-1.85, 0.25, 2.15, 3.25, f2_z0 + 0.72, f2_z0 + 0.765, "AACC_Wood_Mahogany")
    b.add_box(-1.48, -1.38, 2.35, 3.05, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_Mahogany")
    b.add_box(-0.22, -0.12, 2.35, 3.05, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_Mahogany")
    for su, sv, yaw in (
        (-1.35, 1.72, 0.0), (-0.25, 1.72, 0.0),
        (-1.35, 3.68, 180.0), (-0.25, 3.68, 180.0),
        (-2.22, 2.70, -90.0), (0.64, 2.70, 90.0),
    ):
        add_swivel_chair(b, su, sv, f2_z0, yaw)
    # Wall-mounted Presentation TV + Nintendo Switch dock on East Conference Wall + Vibrant Framed Graphic Posters & Mini-Split!
    b.add_box(1.42, 1.48, 2.02, 3.38, f2_z0 + 1.18, f2_z0 + 1.98, "AACC_Metal_Dark")
    b.add_box(1.408, 1.418, 2.06, 3.34, f2_z0 + 1.22, f2_z0 + 1.94, "AACC_TV_Screen")
    b.add_box(1.10, 1.46, 2.18, 3.22, f2_z0 + 0.004, f2_z0 + 0.68, "AACC_Wood_Mahogany")
    add_potted_plant(b, -2.55, 3.78, f2_z0 + 0.56, scale=0.68)
    b.add_box(-2.82, -2.28, 3.55, 4.02, f2_z0 + 0.004, f2_z0 + 0.558, "AACC_Wood_HoneyOak")
    # Colorful Posters on South wall (facing North toward conference table, int_conference_room.jpg!)
    add_framed_graphic(g_b, -2.25, -1.62, 1.128, 1.160, f2_z0 + 1.18, f2_z0 + 2.04, "N", "AACC_Conf_Poster_A", "AACC_Wood_HoneyOak")
    add_framed_graphic(g_b, -1.42, -0.78, 1.128, 1.160, f2_z0 + 1.18, f2_z0 + 2.04, "N", "AACC_Conf_Poster_B", "AACC_Wood_HoneyOak")
    b.add_box(-1.95, -1.10, 1.13, 1.38, f2_z0 + 2.14, f2_z0 + 2.38, "AACC_Enamel_White")  # Mini-split AC
    add_ceiling_dome(b, -0.65, 2.70, Z_C2)
    add_fixture_light(coll, root, "L_F2_Conf", -0.65, 2.70, Z_C2 - 0.14, 0.65, 0.65, 165.0)

    # --- ROOM 2C: 2F IT COMPUTER LAB (SW: u = in_u0..1.22, v = in_v0..-0.70) ---
    # L-Shaped Perimeter Oak Computer Lab Desks along South & West walls w/ 4 Illuminated Purdue ITaP Workstations + Printer!
    b.add_box(in_u0 + 0.04, 1.05, in_v0 + 0.04, in_v0 + 0.72, f2_z0 + 0.72, f2_z0 + 0.76, "AACC_Wood_HoneyOak")
    for lu in (in_u0 + 0.08, -1.05, 0.98):
        b.add_box(lu, lu + 0.06, in_v0 + 0.08, in_v0 + 0.68, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Metal_Dark")
    for idx_pc, pu in enumerate((-2.35, -1.30, -0.25, 0.68)):
        # Monitor stand + bezel + packed glowing dark-UI Purdue ITaP screen + keyboard & mouse
        b.add_box(pu - 0.08, pu + 0.08, in_v0 + 0.16, in_v0 + 0.30, f2_z0 + 0.762, f2_z0 + 0.785, "AACC_Metal_Dark")
        b.add_cyl(pu, in_v0 + 0.22, f2_z0 + 0.786, f2_z0 + 0.94, 0.018, 0.018, 10, "AACC_Metal_Dark")
        add_framed_graphic(g_b, pu - 0.26, pu + 0.26, in_v0 + 0.21, in_v0 + 0.245, f2_z0 + 0.88, f2_z0 + 1.20, "N", "AACC_IT_Screen", "AACC_Metal_Dark", pad=0.018)
        b.add_box(pu - 0.18, pu + 0.18, in_v0 + 0.42, in_v0 + 0.56, f2_z0 + 0.762, f2_z0 + 0.780, "AACC_Metal_Dark")
        b.add_ellipsoid(pu + 0.24, in_v0 + 0.49, f2_z0 + 0.774, 0.032, 0.048, 0.014, "AACC_Metal_Dark", 10, 6)
        add_swivel_chair(b, pu, in_v0 + 1.08, f2_z0, 180.0)
    # Network Laser Printer Station on West wall + Framed Whiteboard on East wall!
    b.add_box(in_u0 + 0.04, in_u0 + 0.64, -1.95, -0.95, f2_z0 + 0.004, f2_z0 + 0.74, "AACC_Enamel_White")
    b.add_box(in_u0 + 0.12, in_u0 + 0.56, -1.72, -1.18, f2_z0 + 0.744, f2_z0 + 1.12, "AACC_Fabric_Grey")
    b.add_box(1.19, 1.23, -2.55, -1.15, f2_z0 + 1.08, f2_z0 + 2.02, "AACC_Trim_White")
    b.add_box(1.182, 1.190, -2.50, -1.20, f2_z0 + 1.13, f2_z0 + 1.97, "AACC_Porcelain")
    add_ceiling_dome(b, -0.85, -1.85, Z_C2, "AACC_Light_Cool")
    add_fixture_light(coll, root, "L_F2_ITLab", -0.85, -1.85, Z_C2 - 0.14, 0.60, 0.60, 160.0, (0.95, 0.98, 1.0))

    # --- ROOM 2D: 2F SE DIRECTOR OFFICE (u = 1.40..se_u1, v = se_v0..-0.70) & NE STAFF OFFICE (u = 4.32..in_u1, v = 1.14..in_v1) ---
    b.add_box(2.55, 4.15, -3.55, -2.75, f2_z0 + 0.72, f2_z0 + 0.76, "AACC_Wood_Mahogany")
    b.add_box(2.60, 3.05, -3.50, -2.80, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_Mahogany")
    b.add_box(3.75, 4.10, -3.50, -2.80, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_Mahogany")
    add_framed_graphic(g_b, 3.10, 3.62, -3.35, -3.315, f2_z0 + 0.86, f2_z0 + 1.18, "N", "AACC_IT_Screen", "AACC_Metal_Dark", pad=0.018)
    add_swivel_chair(b, 3.35, -3.98, f2_z0, 0.0)
    add_bookcase_stocked(b, 1.44, 2.38, -1.04, -0.70, f2_z0, f2_z0 + 2.15, facing="S")
    add_ceiling_dome(b, 3.35, -2.65, Z_C2)
    add_fixture_light(coll, root, "L_F2_OfficeSE", 3.35, -2.65, Z_C2 - 0.14, 0.50, 0.50, 140.0)

    # NE Staff Office (desk & swivel chair cleanly clear of West partition u=4.30!)
    b.add_box(5.05, 5.68, 1.85, 3.05, f2_z0 + 0.72, f2_z0 + 0.76, "AACC_Wood_HoneyOak")
    b.add_box(5.08, 5.65, 1.88, 2.22, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_HoneyOak")
    b.add_box(5.08, 5.65, 2.94, 3.02, f2_z0 + 0.004, f2_z0 + 0.718, "AACC_Wood_HoneyOak")
    add_swivel_chair(b, 4.74, 2.45, f2_z0, -90.0)
    add_ceiling_dome(b, 5.02, 2.65, Z_C2)
    add_fixture_light(coll, root, "L_F2_OfficeNE", 5.02, 2.65, Z_C2 - 0.14, 0.42, 0.42, 110.0)

    # --- ROOM 2E: 2F RESTROOM (u = 4.32..in_u1, v = -0.52..0.96) ---
    b.add_box(4.32, in_u1 - 0.01, -0.52, 0.96, f2_z0 + 0.002, f2_z0 + 0.014, "AACC_Tile_Bath")
    add_recessed_vanity(b, 4.58, 5.55, 0.44, 0.94, f2_z0, facing="S")
    add_toilet(b, 5.32, -0.18, f2_z0, facing="W")
    add_ceiling_dome(b, 5.02, 0.22, Z_C2, "AACC_Light_Cool")
    add_fixture_light(coll, root, "L_F2_Bath", 5.02, 0.22, Z_C2 - 0.14, 0.36, 0.36, 95.0, (0.96, 0.98, 1.0))


# ---------------------------------------------------------------------------
# 8. SCENE ASSEMBLY, PACKING & EXPORT
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()

    ext_b = UVBuilder("AAARCC_Exterior")
    int_b = UVBuilder("AAARCC_Interior")
    gfx_b = UVBuilder("AAARCC_Graphics")

    build_exterior(ext_b, gfx_b)
    build_interior(int_b, gfx_b, coll, root)

    ext_b.to_object(coll, root)
    int_b.to_object(coll, root)
    gfx_b.to_object(coll, root)

    # Purge unused orphan datablocks & pack all textures
    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_abs = os.path.abspath(OUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    # Compute summary stats + SHA-256
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    n_verts = n_faces = n_meshes = n_lights = 0
    for o in coll.objects:
        if o.type == "MESH":
            n_meshes += 1
            n_verts += len(o.data.vertices)
            n_faces += len(o.data.polygons)
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                for i in range(3):
                    mn[i] = min(mn[i], w[i])
                    mx[i] = max(mx[i], w[i])
        elif o.type == "LIGHT":
            n_lights += 1
    sha = hashlib.sha256(Path(out_abs).read_bytes()).hexdigest()
    summary = {
        "building_id": BUILDING_ID,
        "scene": SCENE_NAME,
        "collection": COLL_NAME,
        "root": ROOT_NAME,
        "objects": len(coll.objects),
        "meshes": n_meshes,
        "lights": n_lights,
        "verts": n_verts,
        "faces": n_faces,
        "bounds_local_min": [round(x, 4) for x in mn],
        "bounds_local_max": [round(x, 4) for x in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": sum(1 for img in bpy.data.images if img.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "sha256": sha,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
