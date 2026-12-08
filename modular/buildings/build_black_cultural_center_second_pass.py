"""Second-pass architectural & full 2-level interior builder for Purdue University's
Black Cultural Center (BCC, 1100 Third Street, West Lafayette, IN — Walter S. Blackburn, 1999).

Strictly preserves manifest contract:
  - Scene: Scene
  - Collection: Asset_black_cultural_center
  - Root Empty: AssetRoot_black_cultural_center at (0, 0, 0)
  - local_coordinates: true (exact 61-vertex GIS FID 645 local frame centered at (-493.868, 14.068))
  - 100% portable procedural PBR + pure-Python packed RGBA textures (0 external links)
  - 100% native Cycles interior illumination (all AREA lights visible_camera/glossy/transmission=False)
  - Zero true-2D different-material SAT coplanar overlaps & zero blocked glazing panes.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# 1. EXACT GIS FID 645 GEOMETRY & MANIFEST CONSTANTS (LOCAL CENTERED METERS)
# ---------------------------------------------------------------------------
BUILDING_ID = "black_cultural_center"
SCENE_NAME = "Scene"
COLL_NAME = "Asset_black_cultural_center"
ROOT_NAME = "AssetRoot_black_cultural_center"
OUT_BLEND = "modular/buildings/black_cultural_center.blend"

# Exact building axis rotation derived from GIS FID 645 NW/SW walls (-0.9827 deg)
THETA = -0.017151
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Exact 61-vertex GIS FID 645 local-centered polygon (raw local X, Y in meters)
GIS_LOCAL_RING: list[tuple[float, float]] = [
    (-17.743, -5.571), (-17.661, -0.796), (-16.366, -0.818), (-16.117, 13.709),
    (-2.259, 13.471), (-2.237, 14.766), (2.535, 14.684), (2.519, 12.271),
    (5.540, 12.219), (5.543, 13.352), (17.743, 13.128), (17.506, -0.688),
    (15.577, -0.655), (12.947, -4.987), (13.200, -5.163), (13.441, -5.355),
    (13.879, -4.931), (14.585, -5.662), (14.165, -6.068), (14.616, -6.745),
    (14.951, -7.486), (15.518, -7.344), (15.764, -8.330), (15.198, -8.472),
    (15.249, -9.284), (15.170, -10.093), (15.731, -10.254), (15.451, -11.231),
    (14.890, -11.070), (14.529, -11.799), (14.056, -12.460), (14.461, -12.881),
    (13.731, -13.587), (13.325, -13.167), (12.648, -13.617), (11.908, -13.953),
    (12.049, -14.520), (11.064, -14.766), (10.923, -14.199), (10.111, -14.251),
    (9.302, -14.172), (9.141, -14.733), (8.165, -14.453), (8.326, -13.892),
    (7.597, -13.530), (6.936, -13.057), (6.516, -13.463), (5.811, -12.732),
    (6.249, -12.309), (5.646, -11.331), (5.268, -10.181), (5.156, -10.179),
    (5.157, -10.103), (2.113, -10.051), (2.044, -14.038), (-6.891, -13.885),
    (-6.886, -13.606), (-7.647, -13.593), (-7.652, -13.872), (-16.587, -13.719),
    (-16.451, -5.591),
]

# Major UV-aligned plan coordinates (verified from rotated GIS FID 645)
U_W_STAIR = -17.645
U_W_MAIN = -16.350
U_SW_SLOT_W = -7.413
U_SW_SLOT_E = -6.652
U_N_CORE_W = -2.489
U_N_CORE_E = 2.285
U_ENT_W = 2.285
U_ENT_E = 5.330
U_NE_W = 5.330
U_E_MAIN = 17.515

V_S_MAIN = -14.001
V_S_SLOT = -13.722
V_S_VEST = -10.013
V_W_STAIR_S = -5.874
V_W_STAIR_N = -1.099
V_NE_S = -0.387
V_N_VEST = 12.312
V_N_MAIN = 13.430
V_N_CORE = 14.725

# Exact SE Limestone Rotunda Drum in UV (from least-squares fit to GIS FID 645 arc!)
U_ROT = 10.362
V_ROT = -9.030
R_ROT_OUT = 5.044
R_ROT_IN = 4.62
R_PIER_OUT = 5.605
PIER_DEGS = [45.0, 15.0, -15.0, -45.0, -75.0, -105.0, -135.0]

# Central Octagonal Village Courtyard Lobby & Clerestory Cupola (aerial_indiana_6in_leafoff.png!)
U_ATRIUM = 3.85
V_ATRIUM = -2.10
R_ATRIUM_IN = 3.85
R_CUPOLA = 2.65

# Verified Vertical Elevations (GIS F02=14.6ft=4.45m, R=34ft=10.36m + photo proportions!)
T_EXT = 0.36
Z_BASE = 0.00
Z_F1 = 0.14        # Ground interior finished floor
Z_C1 = 4.10        # 1F ceiling bottom
Z_F2 = 4.45        # 2F finished floor (exact GIS F02 = 14.6 ft!)
Z_C2 = 8.15        # 2F ceiling bottom
Z_ROOF = 8.55      # Main flat white TPO roof deck
Z_PAR_SW = 8.95    # SW / West / NW wing parapet top
Z_PAR_NE = 9.20    # NE patterned-brick Multipurpose Hall parapet top
Z_PAR_CORE = 9.68  # Projecting West & North solid brick stair cores
Z_ROT_PAR = 9.78   # SE Limestone Rotunda curved parapet top
Z_ROT_PIER = 10.28 # SE Limestone Rotunda 7 stepped pier finials (exact GIS R = 34 ft!)
Z_CUP_EAVE = 10.85 # Central octagonal cupola clerestory eave
Z_CUP_PEAK = 12.15 # Central octagonal cupola standing-seam peak


def to_local(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


# ---------------------------------------------------------------------------
# 2. PROCEDURAL PBR MATERIALS + PURE-PYTHON PACKED RGBA TEXTURES
# ---------------------------------------------------------------------------
MATS: dict[str, bpy.types.Material] = {}


def _new_mat(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.ShaderNodeBsdfPrincipled]:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (320, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf


def _triplanar_hv(nt: bpy.types.NodeTree, scale_h: float = 1.0, scale_v: float = 1.0):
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
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(sep_p.outputs["X"], mix_h.inputs["A"])
    nt.links.new(sep_p.outputs["Y"], mix_h.inputs["B"])
    mh = nt.nodes.new("ShaderNodeMath"); mh.operation = "MULTIPLY"; mh.inputs[1].default_value = scale_h
    mv = nt.nodes.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = scale_v
    nt.links.new(mix_h.outputs["Result"], mh.inputs[0])
    nt.links.new(sep_p.outputs["Z"], mv.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mh.outputs["Value"], comb.inputs["X"])
    nt.links.new(mv.outputs["Value"], comb.inputs["Y"])
    return comb.outputs["Vector"], tc.outputs["Object"]


def _make_simple_pbr(name: str, c0: tuple[float, float, float], c1: tuple[float, float, float] | None = None,
                     rough: float = 0.72, metal: float = 0.0, noise_scale: float = 14.0,
                     bump_strength: float = 0.05, ior: float = 1.45, spec: float = 0.45):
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


def _make_wood(name: str, c0: tuple[float, float, float], c1: tuple[float, float, float],
               rough: float = 0.40, plank: bool = False, plank_w: float = 0.11, grain_axis: str = "X"):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 18.0, 16.0) if grain_axis == "X" else (18.0, 1.6, 16.0)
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
    if plank:
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = 1.65
        br.inputs["Row Height"].default_value = plank_w
        br.inputs["Mortar Size"].default_value = 0.003
        br.inputs["Mortar Smooth"].default_value = 0.15
        br.inputs["Color1"].default_value = (*c0, 1.0)
        br.inputs["Color2"].default_value = (*c1, 1.0)
        br.inputs["Mortar"].default_value = (c0[0] * 0.45, c0[1] * 0.45, c0[2] * 0.45, 1.0)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs["Factor"].default_value = 0.55
        nt.links.new(mix.outputs["Result"], m2.inputs["A"])
        nt.links.new(br.outputs["Color"], m2.inputs["B"])
        nt.links.new(m2.outputs["Result"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.004
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.04; bp.inputs["Distance"].default_value = 0.003
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# Pure-Python crisp 5x7 font & RGBA Canvas (zero PIL dependency inside Blender!)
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
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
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


def _pack_rgba(name: str, w: int, h: int, buf: bytearray, rough: float = 0.45,
               emission: float = 0.0, triplanar_scale: tuple[float, float] | None = None,
               bump_strength: float = 0.0, spec: float = 0.25):
    flipped = bytearray(w * h * 4)
    rb = w * 4
    for y in range(h):
        flipped[y * rb:(y + 1) * rb] = buf[(h - 1 - y) * rb:(h - y) * rb]
    bimg = bpy.data.images.new(f"{name}_Tex", width=w, height=h, alpha=True)
    bimg.pixels.foreach_set([c / 255.0 for c in flipped])
    bimg.pack()
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bimg
    if triplanar_scale is not None:
        hv, _ = _triplanar_hv(nt, scale_h=triplanar_scale[0], scale_v=triplanar_scale[1])
        nt.links.new(hv, tex.inputs["Vector"])
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    if bump_strength > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.012
        nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _pack_png(name: str, rel_path: str, rough: float = 0.45, emission: float = 0.0, spec: float = 0.22):
    bimg = bpy.data.images.load(os.path.abspath(rel_path))
    bimg.name = f"{name}_Tex"
    bimg.pack()
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bimg
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _create_packed_graphics():
    # 1. Iconic Zaire/Congo African Interlocking Diamond/Octagon Patterned Brick Tapestry (sv_2026-04_east_russell_mid.jpg!)
    # Tile represents 1.72m wide x 1.26m tall (8 bricks wide x 18 courses tall), deepened for neutral physical daylight!
    W, H = 512, 384
    c = Canvas(W, H, (68, 60, 52, 255))  # Muted warm dark mortar background
    cols_n, rows_n = 8, 18
    bw, rh = W / cols_n, H / rows_n
    for r in range(rows_n):
        off = 0.5 if (r % 2 == 1) else 0.0
        for col in range(-1, cols_n + 1):
            bx = (col + off) * bw
            by = r * rh
            u = ((col + off) % 4.0) - 2.0
            v = ((r % 9) - 4.0) * 0.48
            d = abs(u) + abs(v)
            if 1.15 <= d <= 1.78:
                shade = 30 + ((r * 13 + col * 7) % 14)
                col_b = (shade, shade - 3, shade - 5, 255)
            elif 0.55 <= d < 1.15 and (r % 9 in (3, 4, 5)) and abs(u) < 0.7:
                col_b = (128, 96, 62, 255)
            else:
                v0 = (r * 19 + col * 31) % 24
                col_b = (92 + v0, 41 + v0 // 2, 26 + v0 // 3, 255)
            c.rect(int(bx) + 2, int(by) + 2, int(bx + bw) - 2, int(by + rh) - 2, col_b)
    _pack_rgba("BCC_Brick_Pattern", W, H, c.buf, rough=0.90, triplanar_scale=(1.0 / 1.72, 1.0 / 1.26), bump_strength=0.40, spec=0.12)

    # 2. Carved Cast-Stone African Lattice Relief Medallion (warm golden-ochre Indiana limestone tone!)
    c = Canvas(256, 256, (172, 152, 114, 255))
    c.frame(6, 6, 250, 250, 12, (136, 118, 84, 255))
    c.frame(22, 22, 234, 234, 6, (192, 174, 134, 255))
    for d in range(28, 110, 18):
        c.circle(128, 128, d, (124, 106, 74, 255), ring_w=5)
    c.rect(120, 28, 136, 228, (124, 106, 74, 255))
    c.rect(28, 120, 228, 136, (124, 106, 74, 255))
    for ox, oy in ((72, 72), (184, 72), (72, 184), (184, 184)):
        c.circle(ox, oy, 22, (138, 120, 86, 255), ring_w=6)
    c.circle(128, 128, 20, (196, 178, 138, 255))
    _pack_rgba("BCC_Medallion_Carved", 256, 256, c.buf, rough=0.82, bump_strength=0.45, spec=0.16)

    # 3-6 & 8: High-resolution anti-aliased TrueType PNGs loaded & 100% packed inside .blend!
    tex_dir = os.path.join("audit", "black_cultural_center", "second_pass", "textures")
    _pack_png("BCC_Banner_Gold", os.path.join(tex_dir, "BCC_Banner_Gold.png"), rough=0.74)
    _pack_png("BCC_Banner_Art", os.path.join(tex_dir, "BCC_Banner_Art.png"), rough=0.74)
    _pack_png("BCC_Sign_North", os.path.join(tex_dir, "BCC_Sign_North.png"), rough=0.36)
    _pack_png("BCC_Gallery_Header", os.path.join(tex_dir, "BCC_Gallery_Header.png"), rough=0.56)
    _pack_png("BCC_Gallery_Mural", os.path.join(tex_dir, "BCC_Gallery_Mural.png"), rough=0.52)
    _pack_png("BCC_IT_Screen", os.path.join(tex_dir, "BCC_IT_Screen.png"), rough=0.18, emission=1.10)
    _pack_png("BCC_ADA_Restroom", os.path.join(tex_dir, "BCC_ADA_Restroom.png"), rough=0.34)

    # 7. Vibrant African Kente Textile & Black Diaspora Exhibition Artwork!
    c = Canvas(384, 256, (28, 24, 22, 255))
    kcols = [(216, 162, 34, 255), (178, 42, 32, 255), (36, 116, 58, 255), (28, 26, 28, 255), (228, 198, 72, 255)]
    for gy in range(8):
        for gx in range(12):
            col = kcols[(gx + gy * 2) % len(kcols)]
            c.rect(gx * 32 + 2, gy * 32 + 2, (gx + 1) * 32 - 2, (gy + 1) * 32 - 2, col)
            if (gx + gy) % 2 == 0:
                c.rect(gx * 32 + 8, gy * 32 + 12, (gx + 1) * 32 - 8, gy * 32 + 20, (24, 22, 22, 255))
    _pack_rgba("BCC_Artwork_Kente", 384, 256, c.buf, rough=0.68)

    c = Canvas(384, 256, (196, 118, 44, 255))
    c.rect(0, 140, 384, 256, (132, 46, 28, 255))
    c.circle(192, 116, 68, (238, 194, 62, 255))
    for sx, sh in ((86, 120), (146, 148), (238, 138), (298, 116)):
        c.circle(sx, 240 - sh, 18, (26, 22, 24, 255))
        c.rect(sx - 16, 258 - sh, sx + 16, 248, (26, 22, 24, 255))
    _pack_rgba("BCC_Artwork_Diaspora", 384, 256, c.buf, rough=0.45)


def build_materials():
    # Warm Golden-Ochre Indiana Limestone Ashlar (neutral-daylight calibrated to ext_visit_indiana.jpg & sv_2026-04_se_rotunda_corner.jpg!)
    m, nt, bsdf = _new_mat("BCC_Limestone_Ashlar")
    bsdf.inputs["Roughness"].default_value = 0.84
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    hv, _ = _triplanar_hv(nt, 1.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.62
    br.inputs["Row Height"].default_value = 0.34
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Mortar Smooth"].default_value = 0.18
    br.inputs["Color1"].default_value = (0.48, 0.38, 0.21, 1.0)
    br.inputs["Color2"].default_value = (0.40, 0.31, 0.16, 1.0)
    br.inputs["Mortar"].default_value = (0.24, 0.19, 0.10, 1.0)
    nt.links.new(hv, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Smooth Carved Indiana Limestone Trim & Dark Limestone Groove Shadow
    _make_simple_pbr("BCC_Limestone_Trim", (0.50, 0.40, 0.22), (0.42, 0.33, 0.17), rough=0.82, noise_scale=14.0, bump_strength=0.06, spec=0.16)
    _make_simple_pbr("BCC_Limestone_Groove", (0.25, 0.20, 0.12), (0.20, 0.16, 0.09), rough=0.90, noise_scale=18.0, bump_strength=0.04, spec=0.10)

    # Rich Deep Variegated Purdue Red-Brown Running-Bond Brick (neutral-daylight calibrated, harmonized w/ BCC_Brick_Pattern!)
    m, nt, bsdf = _new_mat("BCC_Brick_Red")
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    hv, _ = _triplanar_hv(nt, 1.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.215
    br.inputs["Row Height"].default_value = 0.070
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (0.145, 0.036, 0.019, 1.0)
    br.inputs["Color2"].default_value = (0.088, 0.022, 0.012, 1.0)
    br.inputs["Mortar"].default_value = (0.068, 0.058, 0.048, 1.0)
    nt.links.new(hv, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.42; bp.inputs["Distance"].default_value = 0.010
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Dark Anodized Architectural Bronze (window mullions, curtain walls, entry doors, wrought-iron balcony!)
    _make_simple_pbr("BCC_Bronze_Dark", (0.048, 0.036, 0.028), (0.032, 0.024, 0.018), rough=0.34, metal=0.78, noise_scale=28.0, bump_strength=0.02)
    _make_simple_pbr("BCC_Iron_Black", (0.026, 0.026, 0.028), (0.018, 0.018, 0.020), rough=0.40, metal=0.82, noise_scale=30.0, bump_strength=0.03)
    _make_simple_pbr("BCC_Roof_TPO", (0.58, 0.59, 0.58), (0.50, 0.51, 0.50), rough=0.88, ior=1.15, spec=0.04, noise_scale=6.0, bump_strength=0.04)
    _make_simple_pbr("BCC_Cupola_Metal", (0.64, 0.65, 0.64), (0.55, 0.56, 0.55), rough=0.46, metal=0.35, noise_scale=18.0, bump_strength=0.04)
    _make_simple_pbr("BCC_Concrete", (0.44, 0.43, 0.41), (0.37, 0.36, 0.34), rough=0.90, noise_scale=16.0, bump_strength=0.10)
    _make_simple_pbr("BCC_Chrome", (0.76, 0.78, 0.80), rough=0.14, metal=0.95)
    _make_simple_pbr("BCC_Brass", (0.68, 0.50, 0.20), rough=0.26, metal=0.88)

    # Clear Single-Sheet Architectural Glazing (subtle oblique reflection, crystal-clear interior view!)
    m, nt, bsdf = _new_mat("BCC_Glass")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.91, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 0.88
    bsdf.inputs["Alpha"].default_value = 0.24

    # Interior Walls, Ceilings, Floors, Tiles & Wood
    _make_simple_pbr("BCC_Wall_Cream", (0.68, 0.62, 0.51), (0.63, 0.57, 0.46), rough=0.88, noise_scale=12.0, bump_strength=0.02)
    _make_simple_pbr("BCC_Wall_Ochre", (0.52, 0.36, 0.16), (0.46, 0.31, 0.13), rough=0.84, noise_scale=12.0, bump_strength=0.025)
    _make_simple_pbr("BCC_Wall_GalleryCharcoal", (0.068, 0.072, 0.078), (0.052, 0.056, 0.062), rough=0.84, noise_scale=14.0, bump_strength=0.02)
    _make_simple_pbr("BCC_Ceiling_White", (0.80, 0.79, 0.76), (0.76, 0.75, 0.72), rough=0.92, noise_scale=10.0, bump_strength=0.02)
    _make_simple_pbr("BCC_Trim_White", (0.78, 0.76, 0.72), rough=0.42)
    _make_simple_pbr("BCC_Porcelain", (0.86, 0.86, 0.85), rough=0.14)
    _make_simple_pbr("BCC_Mirror", (0.88, 0.90, 0.92), rough=0.015, metal=0.98)

    # Procedural 2x2 ACT Ceiling Grid & Ceramic Bath / Lobby Tile
    for tname, c1, c2, mort, sz, rough in (
        ("BCC_Ceiling_ACT", (0.78, 0.77, 0.74), (0.75, 0.74, 0.71), (0.48, 0.48, 0.46), 0.61, 0.90),
        ("BCC_Tile_Lobby", (0.64, 0.58, 0.46), (0.56, 0.50, 0.38), (0.28, 0.24, 0.18), 0.45, 0.30),
        ("BCC_Tile_Bath", (0.76, 0.77, 0.78), (0.70, 0.71, 0.73), (0.42, 0.43, 0.45), 0.24, 0.26),
        ("BCC_Subway_Tile", (0.80, 0.79, 0.76), (0.76, 0.75, 0.72), (0.48, 0.48, 0.46), 0.20, 0.20),
    ):
        m, nt, bsdf = _new_mat(tname)
        bsdf.inputs["Roughness"].default_value = rough
        if tname == "BCC_Subway_Tile":
            hv, _ = _triplanar_hv(nt, 1.0, 1.0)
            vec_out = hv
        else:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            vec_out = tc.outputs["Object"]
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5 if tname == "BCC_Subway_Tile" else 0.0
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = sz
        br.inputs["Row Height"].default_value = 0.10 if tname == "BCC_Subway_Tile" else sz
        br.inputs["Mortar Size"].default_value = 0.008
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mort, 1.0)
        nt.links.new(vec_out, br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.16; bp.inputs["Distance"].default_value = 0.005
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Floors & Wood Furniture
    _make_wood("BCC_Floor_Maple", (0.58, 0.42, 0.23), (0.48, 0.34, 0.17), rough=0.30, plank=True, plank_w=0.075, grain_axis="Y")
    _make_wood("BCC_Floor_Oak", (0.44, 0.29, 0.16), (0.35, 0.22, 0.11), rough=0.38, plank=True, plank_w=0.11, grain_axis="X")
    _make_wood("BCC_Wood_Oak", (0.46, 0.31, 0.17), (0.37, 0.24, 0.12), rough=0.38)
    _make_wood("BCC_Wood_Walnut", (0.16, 0.09, 0.05), (0.11, 0.06, 0.03), rough=0.34)
    _make_simple_pbr("BCC_Carpet_Dark", (0.095, 0.082, 0.075), (0.068, 0.058, 0.052), rough=0.94, noise_scale=42.0, bump_strength=0.12)
    _make_simple_pbr("BCC_Carpet_Ochre", (0.34, 0.20, 0.08), (0.24, 0.13, 0.05), rough=0.94, noise_scale=36.0, bump_strength=0.12)
    _make_simple_pbr("BCC_Leather_Cognac", (0.28, 0.12, 0.05), (0.22, 0.09, 0.035), rough=0.42, noise_scale=22.0, bump_strength=0.04)
    _make_simple_pbr("BCC_Fabric_Charcoal", (0.11, 0.11, 0.12), (0.08, 0.08, 0.09), rough=0.88, noise_scale=38.0, bump_strength=0.06)
    _make_simple_pbr("BCC_Fabric_Burgundy", (0.26, 0.045, 0.055), (0.19, 0.032, 0.040), rough=0.86, noise_scale=34.0, bump_strength=0.06)
    _make_simple_pbr("BCC_Foliage_Green", (0.036, 0.105, 0.022), (0.018, 0.062, 0.012), rough=0.80, noise_scale=24.0, bump_strength=0.12)
    _make_simple_pbr("BCC_Foliage_Coleus", (0.135, 0.022, 0.030), (0.078, 0.014, 0.018), rough=0.78, noise_scale=28.0, bump_strength=0.12)
    _make_simple_pbr("BCC_Flower_White", (0.78, 0.74, 0.64), (0.68, 0.64, 0.52), rough=0.72, noise_scale=30.0, bump_strength=0.06)
    _make_simple_pbr("BCC_Soil", (0.08, 0.055, 0.035), (0.05, 0.035, 0.02), rough=0.95, noise_scale=30.0, bump_strength=0.18)
    _make_simple_pbr("BCC_Terracotta_Pot", (0.36, 0.14, 0.07), (0.28, 0.10, 0.05), rough=0.76, noise_scale=18.0, bump_strength=0.08)

    # Emissive Luminaires (physical globes & recessed coffers — paired with invisible Cycles AREA lights!)
    for lname, col, strength in (
        ("BCC_Light_Warm", (1.0, 0.90, 0.72), 4.2),
        ("BCC_Light_Cool", (0.94, 0.97, 1.0), 3.6),
    ):
        m, nt, bsdf = _new_mat(lname)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
        bsdf.inputs["Roughness"].default_value = 0.25

    # Varied Book Spine Palette for BCC Library (Room 219)
    for bi, bcol in enumerate([
        (0.38, 0.08, 0.06), (0.08, 0.18, 0.34), (0.12, 0.28, 0.14),
        (0.56, 0.38, 0.08), (0.28, 0.14, 0.32), (0.44, 0.20, 0.08),
    ]):
        _make_simple_pbr(f"BCC_Book_{bi}", bcol, rough=0.72)

    _create_packed_graphics()


# ---------------------------------------------------------------------------
# 3. UV-ALIGNED BMESH BUILDER (CLEAN BOXES, BEVELED CUSHIONS, ARCS & GRAPHICS)
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map: dict[str, int] = {}
        self.mat_names: list[str] = []

    def midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_names)
            self.mat_names.append(mat_name)
        return self.mat_map[mat_name]

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat_name: str, face_mats: dict[int, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0)), self.bm.verts.new(to_local(u1, v0, z0)),
            self.bm.verts.new(to_local(u1, v1, z0)), self.bm.verts.new(to_local(u0, v1, z0)),
            self.bm.verts.new(to_local(u0, v0, z1)), self.bm.verts.new(to_local(u1, v0, z1)),
            self.bm.verts.new(to_local(u1, v1, z1)), self.bm.verts.new(to_local(u0, v1, z1)),
        ]
        # 0:-Z, 1:+Z, 2:-V(South), 3:+V(North), 4:-U(West), 5:+U(East)
        defs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
        for fi, idx in enumerate(defs):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = self.midx(face_mats[fi]) if (face_mats and fi in face_mats) else mi

    def add_rounded_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                        mat_name: str, bevel_w: float = 0.036, segs: int = 3):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0)), self.bm.verts.new(to_local(u1, v0, z0)),
            self.bm.verts.new(to_local(u1, v1, z0)), self.bm.verts.new(to_local(u0, v1, z0)),
            self.bm.verts.new(to_local(u0, v0, z1)), self.bm.verts.new(to_local(u1, v0, z1)),
            self.bm.verts.new(to_local(u1, v1, z1)), self.bm.verts.new(to_local(u0, v1, z1)),
        ]
        defs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
        edges = set()
        for idx in defs:
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi
            f.smooth = True
            for e in f.edges:
                edges.add(e)
        bw = min(bevel_w, 0.35 * min(u1 - u0, v1 - v0, z1 - z0))
        ret = bmesh.ops.bevel(self.bm, geom=list(edges), offset=bw, segments=segs, profile=0.5,
                              affect="EDGES", clamp_overlap=True)
        for f in ret.get("faces", []):
            f.material_index = mi
            f.smooth = True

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
                  raw_xy: bool = False, smooth_sides: bool = False,
                  side_mats: dict[int, str] | None = None):
        mi = self.midx(mat_name)
        conv = (lambda x, y, z: Vector((x, y, z))) if raw_xy else to_local
        # Ensure CCW polygon so normals point outward
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] - poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1]
                   for i in range(len(poly_uv)))
        pts = list(poly_uv) if area >= 0 else list(reversed(poly_uv))
        bot = [self.bm.verts.new(conv(u, v, z0)) for u, v in pts]
        top = [self.bm.verts.new(conv(u, v, z1)) for u, v in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = self.midx(side_mats[i]) if (side_mats and i in side_mats) else mi
            f.smooth = smooth_sides
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi

    def add_cyl(self, uc: float, vc: float, z0: float, z1: float, r0: float, r1: float,
                segs: int, mat_name: str, smooth: bool = True, rot_deg: float = 0.0):
        mi = self.midx(mat_name)
        bot, top = [], []
        r0_rad = math.radians(rot_deg)
        for i in range(segs):
            a = r0_rad + 2.0 * math.pi * i / segs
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

    def add_sloped_prism_v(self, u0: float, u1: float, v0: float, z0_bot: float, z0_top: float,
                           v1: float, z1_bot: float, z1_top: float, mat_name: str):
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0_bot)), self.bm.verts.new(to_local(u1, v0, z0_bot)),
            self.bm.verts.new(to_local(u1, v1, z1_bot)), self.bm.verts.new(to_local(u0, v1, z1_bot)),
            self.bm.verts.new(to_local(u0, v0, z0_top)), self.bm.verts.new(to_local(u1, v0, z0_top)),
            self.bm.verts.new(to_local(u1, v1, z1_top)), self.bm.verts.new(to_local(u0, v1, z1_top)),
        ]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi

    def add_sloped_prism_u(self, u0: float, z0_bot: float, z0_top: float,
                           u1: float, z1_bot: float, z1_top: float, v0: float, v1: float, mat_name: str):
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_local(u0, v0, z0_bot)), self.bm.verts.new(to_local(u1, v0, z1_bot)),
            self.bm.verts.new(to_local(u1, v1, z1_bot)), self.bm.verts.new(to_local(u0, v1, z0_bot)),
            self.bm.verts.new(to_local(u0, v0, z0_top)), self.bm.verts.new(to_local(u1, v0, z1_top)),
            self.bm.verts.new(to_local(u1, v1, z1_top)), self.bm.verts.new(to_local(u0, v1, z0_top)),
        ]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = mi

    def add_wall_u_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, normal_sign: float = 1.0):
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
                    if ua > u0 + 1e-4:
                        fm[4] = inner_mat
                    if ub < u1 - 1e-4:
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
                           inner_mat: str | None = None, normal_sign: float = 1.0):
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
                    if va > v0 + 1e-4:
                        fm[2] = inner_mat
                    if vb < v1 - 1e-4:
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
# 4. ARCHITECTURAL WINDOWS, GRAPHICS & EXTERIOR HELPERS (ZERO SAT OVERLAP!)
# ---------------------------------------------------------------------------
def add_bronze_window_u(b: UVBuilder, uc: float, w: float, v_ext: float, n_sign: float,
                        z0: float, z1: float, wall_t: float = T_EXT,
                        cols: int = 1, transom_frac: float = 0.0, sill_stone: bool = True):
    """Recessed dark-bronze architectural window along U w/ stone sill & clear single-sheet glass."""
    v_in = v_ext - n_sign * wall_t
    va, vb = min(v_ext, v_in), max(v_ext, v_in)
    u0, u1 = uc - 0.5 * w, uc + 0.5 * w
    vf0, vf1 = va + 0.06, vb - 0.06
    vg = 0.5 * (va + vb)
    ft = 0.050
    # Outer bronze frame (inset 12mm inside masonry reveal -> ZERO SAT overlap!)
    b.add_box(u0 + 0.012, u1 - 0.012, vf0, vf1, z0 + 0.012, z0 + ft, "BCC_Bronze_Dark")
    b.add_box(u0 + 0.012, u1 - 0.012, vf0, vf1, z1 - ft, z1 - 0.012, "BCC_Bronze_Dark")
    b.add_box(u0 + 0.012, u0 + ft, vf0, vf1, z0 + ft + 0.002, z1 - ft - 0.002, "BCC_Bronze_Dark")
    b.add_box(u1 - ft, u1 - 0.012, vf0, vf1, z0 + ft + 0.002, z1 - ft - 0.002, "BCC_Bronze_Dark")
    # Optional projecting limestone sill (offset >=10mm clear of window opening bottom)
    if sill_stone:
        sv0, sv1 = (v_ext - 0.02, v_ext + 0.07) if n_sign > 0 else (v_ext - 0.07, v_ext + 0.02)
        b.add_box(u0 - 0.04, u1 + 0.04, sv0, sv1, z0 - 0.11, z0 - 0.012, "BCC_Limestone_Trim")
    # Internal vertical mullions & optional transom bar (12mm clear of glass plane!)
    iu0, iu1 = u0 + ft, u1 - ft
    iz0, iz1 = z0 + ft, z1 - ft
    for ci in range(1, cols):
        mu = iu0 + ci * (iu1 - iu0) / cols
        b.add_box(mu - 0.022, mu + 0.022, vg + 0.012, vg + 0.050, iz0 + 0.004, iz1 - 0.004, "BCC_Bronze_Dark")
        b.add_box(mu - 0.022, mu + 0.022, vg - 0.050, vg - 0.012, iz0 + 0.004, iz1 - 0.004, "BCC_Bronze_Dark")
    if transom_frac > 0.0:
        zt = iz0 + (iz1 - iz0) * transom_frac
        b.add_box(iu0 + 0.004, iu1 - 0.004, vg + 0.012, vg + 0.050, zt - 0.024, zt + 0.024, "BCC_Bronze_Dark")
        b.add_box(iu0 + 0.004, iu1 - 0.004, vg - 0.050, vg - 0.012, zt - 0.024, zt + 0.024, "BCC_Bronze_Dark")
    pts = [(iu0 + 0.004, vg, iz0 + 0.004), (iu1 - 0.004, vg, iz0 + 0.004),
           (iu1 - 0.004, vg, iz1 - 0.004), (iu0 + 0.004, vg, iz1 - 0.004)]
    if n_sign < 0:
        pts.reverse()
    b.add_quad(pts, "BCC_Glass")


def add_bronze_window_v(b: UVBuilder, u_ext: float, n_sign: float, vc: float, w: float,
                        z0: float, z1: float, wall_t: float = T_EXT,
                        cols: int = 1, transom_frac: float = 0.0, sill_stone: bool = True):
    """Recessed dark-bronze architectural window along V w/ stone sill & clear single-sheet glass."""
    u_in = u_ext - n_sign * wall_t
    ua, ub = min(u_ext, u_in), max(u_ext, u_in)
    v0, v1 = vc - 0.5 * w, vc + 0.5 * w
    uf0, uf1 = ua + 0.06, ub - 0.06
    ug = 0.5 * (ua + ub)
    ft = 0.050
    b.add_box(uf0, uf1, v0 + 0.012, v1 - 0.012, z0 + 0.012, z0 + ft, "BCC_Bronze_Dark")
    b.add_box(uf0, uf1, v0 + 0.012, v1 - 0.012, z1 - ft, z1 - 0.012, "BCC_Bronze_Dark")
    b.add_box(uf0, uf1, v0 + 0.012, v0 + ft, z0 + ft + 0.002, z1 - ft - 0.002, "BCC_Bronze_Dark")
    b.add_box(uf0, uf1, v1 - ft, v1 - 0.012, z0 + ft + 0.002, z1 - ft - 0.002, "BCC_Bronze_Dark")
    if sill_stone:
        su0, su1 = (u_ext - 0.02, u_ext + 0.07) if n_sign > 0 else (u_ext - 0.07, u_ext + 0.02)
        b.add_box(su0, su1, v0 - 0.04, v1 + 0.04, z0 - 0.11, z0 - 0.012, "BCC_Limestone_Trim")
    iv0, iv1 = v0 + ft, v1 - ft
    iz0, iz1 = z0 + ft, z1 - ft
    for ci in range(1, cols):
        mv = iv0 + ci * (iv1 - iv0) / cols
        b.add_box(ug + 0.012, ug + 0.050, mv - 0.022, mv + 0.022, iz0 + 0.004, iz1 - 0.004, "BCC_Bronze_Dark")
        b.add_box(ug - 0.050, ug - 0.012, mv - 0.022, mv + 0.022, iz0 + 0.004, iz1 - 0.004, "BCC_Bronze_Dark")
    if transom_frac > 0.0:
        zt = iz0 + (iz1 - iz0) * transom_frac
        b.add_box(ug + 0.012, ug + 0.050, iv0 + 0.004, iv1 - 0.004, zt - 0.024, zt + 0.024, "BCC_Bronze_Dark")
        b.add_box(ug - 0.050, ug - 0.012, iv0 + 0.004, iv1 - 0.004, zt - 0.024, zt + 0.024, "BCC_Bronze_Dark")
    pts = [(ug, iv0 + 0.004, iz0 + 0.004), (ug, iv1 - 0.004, iz0 + 0.004),
           (ug, iv1 - 0.004, iz1 - 0.004), (ug, iv0 + 0.004, iz1 - 0.004)]
    if n_sign < 0:
        pts.reverse()
    b.add_quad(pts, "BCC_Glass")


def add_framed_graphic(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                       facing: str, img_mat: str, frame_mat: str = "BCC_Wood_Walnut", pad: float = 0.04):
    """Framed UV-mapped graphic plaque/mural/banner with 10mm offset (ZERO SAT overlap!)."""
    if frame_mat:
        b.add_box(u0, u1, v0, v1, z0, z1, frame_mat)
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    if facing == "N":
        q = [(u1 - pad, v1 + 0.010, z0 + pad), (u0 + pad, v1 + 0.010, z0 + pad),
             (u0 + pad, v1 + 0.010, z1 - pad), (u1 - pad, v1 + 0.010, z1 - pad)]
    elif facing == "S":
        q = [(u0 + pad, v0 - 0.010, z0 + pad), (u1 - pad, v0 - 0.010, z0 + pad),
             (u1 - pad, v0 - 0.010, z1 - pad), (u0 + pad, v0 - 0.010, z1 - pad)]
    elif facing == "E":
        q = [(u1 + 0.010, v0 + pad, z0 + pad), (u1 + 0.010, v1 - pad, z0 + pad),
             (u1 + 0.010, v1 - pad, z1 - pad), (u1 + 0.010, v0 + pad, z1 - pad)]
    else:  # "W"
        q = [(u0 - 0.010, v1 - pad, z0 + pad), (u0 - 0.010, v0 + pad, z0 + pad),
             (u0 - 0.010, v0 + pad, z1 - pad), (u0 - 0.010, v1 - pad, z1 - pad)]
    b.add_quad(q, img_mat, uvs)


def add_planter_round(b: UVBuilder, uc: float, vc: float, z0: float, r: float = 0.56, h: float = 0.64):
    """Iconic smooth cast-concrete round entry planter flanking South keyhole portal w/ organic ruffled leafy foliage, white blossoms & bronze uplight (int_matterport_lobby_thumb.jpg!)."""
    b.add_cyl(uc, vc, z0, z0 + h, r, r, 32, "BCC_Concrete", smooth=True)
    b.add_cyl(uc, vc, z0 + h - 0.04, z0 + h + 0.012, r - 0.07, r - 0.07, 28, "BCC_Soil")
    # 38 overlapping multi-layered ruffled leafy foliage blades (deep forest green + burgundy coleus + delicate cream blossoms!)
    for i in range(38):
        ang = 2.0 * math.pi * (i * 0.6180339)  # golden-angle natural phyllotaxis spiral!
        tier = i % 3
        rad = (0.14 + tier * 0.115) * (r / 0.56)
        pu, pv = uc + rad * math.cos(ang), vc + rad * math.sin(ang)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        zb = z0 + h + 0.005 + (i % 2) * 0.015
        len_l = 0.15 + (i % 3) * 0.045
        hw_l = 0.045 + (i % 2) * 0.018
        rise_m = 0.11 + (2 - tier) * 0.045 + (i % 3) * 0.02
        droop_t = rise_m - (0.03 + tier * 0.035)
        mat = "BCC_Foliage_Coleus" if i % 3 == 0 else "BCC_Foliage_Green"
        # Two-segment curved lanceolate leaf blade (stem -> arched mid-leaf -> drooping tip!)
        p_stem = (pu, pv, zb)
        p_ml = (pu + 0.52 * len_l * ca - hw_l * tx, pv + 0.52 * len_l * sa - hw_l * ty, zb + rise_m)
        p_mr = (pu + 0.52 * len_l * ca + hw_l * tx, pv + 0.52 * len_l * sa + hw_l * ty, zb + rise_m)
        p_tip = (pu + len_l * ca, pv + len_l * sa, zb + droop_t)
        b.add_quad([p_stem, p_mr, p_tip, p_ml], mat)
        if i % 5 == 0:
            # Tiny ruffled cream-white flower clusters perched in inner canopy
            b.add_ellipsoid(pu + 0.35 * len_l * ca, pv + 0.35 * len_l * sa, zb + rise_m + 0.035, 0.028, 0.028, 0.020, "BCC_Flower_White", 7, 5)
    # Iconic dark-bronze architectural uplight bollard mounted on center stem (ext_visit_indiana.jpg!)
    b.add_cyl(uc, vc, z0 + h + 0.01, z0 + h + 0.17, 0.034, 0.034, 12, "BCC_Bronze_Dark")
    b.add_cyl(uc, vc, z0 + h + 0.17, z0 + h + 0.29, 0.105, 0.115, 18, "BCC_Bronze_Dark", smooth=True)


def add_keyhole_portal(b: UVBuilder, g_b: UVBuilder, uc: float, v_front: float, t: float,
                       z0: float, z_top: float, w: float = 3.16, arch_r: float = 1.04,
                       arch_zc: float = 2.08, n_medallions: int = 4, wall_mat: str = "BCC_Brick_Red",
                       facing: str = "S"):
    """True smooth circular African Keyhole Arch Portal w/ ZERO pinch cracks, exact tangent springers, coping & carved medallions!"""
    u0, u1 = uc - 0.5 * w, uc + 0.5 * w
    va, vb = (v_front, v_front + t) if facing == "S" else (v_front - t, v_front)
    z_sp_bot = 0.90
    z_sp_top = 1.38
    half_pass = 0.64
    dy_sp = z_sp_top - arch_zc
    x_sp = math.sqrt(max(0.04, arch_r * arch_r - dy_sp * dy_sp))
    # Left & right lower rectangular jamb piers (z0..z_sp_bot)
    b.add_box(u0, uc - half_pass, va, vb, z0, z_sp_bot, wall_mat)
    b.add_box(uc + half_pass, u1, va, vb, z0, z_sp_bot, wall_mat)
    # Beveled cream limestone springer blocks transitioning narrow base -> exact circular keyhole start!
    for side in (-1.0, +1.0):
        if side < 0:
            b.add_box(u0, uc - x_sp - 0.24, va, vb, z_sp_bot + 0.002, z_sp_top, wall_mat)
            pts_sp = [(uc - x_sp - 0.23, z_sp_bot + 0.002), (uc - half_pass, z_sp_bot + 0.002),
                      (uc - half_pass, z_sp_bot + 0.14), (uc - x_sp, z_sp_top),
                      (uc - x_sp - 0.23, z_sp_top)]
        else:
            b.add_box(uc + x_sp + 0.24, u1, va, vb, z_sp_bot + 0.002, z_sp_top, wall_mat)
            pts_sp = [(uc + half_pass, z_sp_bot + 0.002), (uc + x_sp + 0.23, z_sp_bot + 0.002),
                      (uc + x_sp + 0.23, z_sp_top), (uc + x_sp, z_sp_top),
                      (uc + half_pass, z_sp_bot + 0.14)]
        mi_st = b.midx("BCC_Limestone_Trim")
        f0 = [b.bm.verts.new(to_local(pu, va - 0.015, pz)) for pu, pz in pts_sp]
        f1 = [b.bm.verts.new(to_local(pu, vb + 0.015, pz)) for pu, pz in pts_sp]
        n = len(pts_sp)
        for i in range(n):
            j = (i + 1) % n
            fc = b.bm.faces.new([f0[i], f0[j], f1[j], f1[i]]); fc.material_index = mi_st
        fa = b.bm.faces.new(f0); fa.material_index = mi_st
        fb = b.bm.faces.new(list(reversed(f1))); fb.material_index = mi_st

    # Helper to extrude a strictly non-degenerate CCW quad along V = [va..vb]
    mi_w = b.midx(wall_mat)

    def _extrude_uz_quad(quad_uz: list[tuple[float, float]]):
        # Enforce positive signed area in (u, z) -> zero flipped normals or dark pinch cracks!
        area2 = sum(quad_uz[i][0] * quad_uz[(i + 1) % 4][1] - quad_uz[(i + 1) % 4][0] * quad_uz[i][1] for i in range(4))
        if abs(area2) < 1e-6:
            return
        q = quad_uz if area2 > 0 else list(reversed(quad_uz))
        v_a = [b.bm.verts.new(to_local(qu, va, qz)) for qu, qz in q]
        v_b = [b.bm.verts.new(to_local(qu, vb, qz)) for qu, qz in q]
        for i in range(4):
            j = (i + 1) % 4
            fc = b.bm.faces.new([v_a[i], v_a[j], v_b[j], v_b[i]]); fc.material_index = mi_w
        fc1 = b.bm.faces.new(v_a); fc1.material_index = mi_w
        fc2 = b.bm.faces.new(list(reversed(v_b))); fc2.material_index = mi_w

    # 1) Lower horseshoe spandrels (z_sp_top .. arch_zc): horizontal quad strips directly to u1 (right) & u0 (left) -> ZERO pinch cracks!
    ang0 = math.atan2(z_sp_top - arch_zc, x_sp)  # negative angle (~ -41 deg)
    n_lo = 8
    for k in range(n_lo):
        a0 = ang0 + (0.0 - ang0) * (k / n_lo)
        a1 = ang0 + (0.0 - ang0) * ((k + 1) / n_lo)
        # Right lower horseshoe strip
        p0_u, p0_z = uc + arch_r * math.cos(a0), arch_zc + arch_r * math.sin(a0)
        p1_u, p1_z = uc + arch_r * math.cos(a1), arch_zc + arch_r * math.sin(a1)
        _extrude_uz_quad([(p0_u, p0_z), (u1, p0_z), (u1, p1_z), (p1_u, p1_z)])
        # Left lower horseshoe strip (exact mirror)
        l0_u, l1_u = uc - arch_r * math.cos(a0), uc - arch_r * math.cos(a1)
        _extrude_uz_quad([(u0, p0_z), (l0_u, p0_z), (l1_u, p1_z), (u0, p1_z)])

    # 2) Upper semicircular arch spandrel (0 .. pi -> [u0..u1, arch_zc..z_arch_top]) via exact ray-AABB intersection!
    z_arch_top = arch_zc + arch_r + 0.22
    n_hi = 24

    def _ray_upper(ang: float) -> tuple[float, float]:
        ca, sa = math.cos(ang), math.sin(ang)
        ts = []
        if ca > 1e-6:
            ts.append((u1 - uc) / ca)
        elif ca < -1e-6:
            ts.append((u0 - uc) / ca)
        if sa > 1e-6:
            ts.append((z_arch_top - arch_zc) / sa)
        t_hit = min(t_v for t_v in ts if t_v > 0.0)
        return uc + t_hit * ca, arch_zc + t_hit * sa

    c_r = math.atan2(z_arch_top - arch_zc, u1 - uc)
    c_l = math.atan2(z_arch_top - arch_zc, u0 - uc)
    hi_angs = sorted({math.pi * (k / n_hi) for k in range(n_hi + 1)} | {c_r, c_l})
    for k in range(len(hi_angs) - 1):
        a0, a1 = hi_angs[k], hi_angs[k + 1]
        p0_u, p0_z = uc + arch_r * math.cos(a0), arch_zc + arch_r * math.sin(a0)
        p1_u, p1_z = uc + arch_r * math.cos(a1), arch_zc + arch_r * math.sin(a1)
        o0_u, o0_z = _ray_upper(a0)
        o1_u, o1_z = _ray_upper(a1)
        _extrude_uz_quad([(p0_u, p0_z), (o0_u, o0_z), (o1_u, o1_z), (p1_u, p1_z)])

    # Upper frieze wall above keyhole arch (z_arch_top..z_top - 0.18) + projecting cream limestone coping cap!
    b.add_box(u0, u1, va, vb, z_arch_top + 0.002, z_top - 0.18, wall_mat)
    b.add_box(u0 - 0.08, u1 + 0.08, va - 0.08, vb + 0.08, z_top - 0.175, z_top, "BCC_Limestone_Trim")

    # Recessed carved square cast-stone African lattice medallions across upper frieze (ext_visit_indiana.jpg!)
    zm_c = 0.5 * (z_arch_top + z_top - 0.18)
    msz = 0.34
    span_m = w - 0.82
    for mi_i in range(n_medallions):
        mu = (uc - 0.5 * span_m) + span_m * (mi_i / max(1, n_medallions - 1)) if n_medallions > 1 else uc
        if facing == "S":
            add_framed_graphic(g_b, mu - 0.5 * msz, mu + 0.5 * msz, va - 0.036, va - 0.012,
                               zm_c - 0.5 * msz, zm_c + 0.5 * msz, "S", "BCC_Medallion_Carved", "BCC_Limestone_Trim", pad=0.018)
        else:
            add_framed_graphic(g_b, mu - 0.5 * msz, mu + 0.5 * msz, vb + 0.012, vb + 0.036,
                               zm_c - 0.5 * msz, zm_c + 0.5 * msz, "N", "BCC_Medallion_Carved", "BCC_Limestone_Trim", pad=0.018)


# ---------------------------------------------------------------------------
# 5. EXTERIOR ARCHITECTURE (100% GIS FID 645 + 360-DEGREE PHOTO MATCH)
# ---------------------------------------------------------------------------
def build_exterior(b: UVBuilder, g_b: UVBuilder):
    # 5.1 EXACT 61-VERTEX GIS FOUNDATION SLAB BASE (Z = 0.00 .. Z_F1 - 0.014)
    b.add_prism(GIS_LOCAL_RING, Z_BASE, Z_F1 - 0.014, "BCC_Concrete", raw_xy=True)

    # 5.2 ICONIC SE WARM CREAM INDIANA LIMESTONE ROTUNDA DRUM (7 PROJECTING PIERS + CORBELS + BANNERS!)
    # Drum runs around center (U_ROT, V_ROT) from angle +52 deg (NE chamfer junction) to -142 deg (South entry junction)
    n_bays = 6  # 6 curved window bays between the 7 exact 30-degree piers!
    for bi in range(n_bays):
        a0 = math.radians(PIER_DEGS[bi])
        a1 = math.radians(PIER_DEGS[bi + 1])  # a1 < a0 (clockwise from +45 down to -135)
        # Split each 30-deg bay into 3 sub-arcs: pier shoulder (4.5 deg), window opening (21 deg), pier shoulder (4.5 deg)
        # Window elevations: 1F (1.05..3.55), 2F (4.95..7.85), drum parapet (9.78)
        def _arc_shell(ang_a: float, ang_b: float, r_in: float, r_out: float, z0: float, z1: float,
                       ext_mat: str, in_mat: str, n_sub: int = 3):
            mi_e, mi_i = b.midx(ext_mat), b.midx(in_mat)
            for s in range(n_sub):
                ta = ang_a + (ang_b - ang_a) * (s / n_sub)
                tb = ang_a + (ang_b - ang_a) * ((s + 1) / n_sub)
                # Ensure CCW order for outward normals (ta > tb -> clockwise, so swap for CCW)
                ca, sa = math.cos(ta), math.sin(ta)
                cb, sb = math.cos(tb), math.sin(tb)
                p_in_a = (U_ROT + r_in * ca, V_ROT + r_in * sa)
                p_in_b = (U_ROT + r_in * cb, V_ROT + r_in * sb)
                p_out_b = (U_ROT + r_out * cb, V_ROT + r_out * sb)
                p_out_a = (U_ROT + r_out * ca, V_ROT + r_out * sa)
                # Side indices in CCW poly [p_in_a, p_out_a, p_out_b, p_in_b]:
                # side 0: p_in_a->p_out_a (end), side 1: p_out_a->p_out_b (OUTER!), side 2: end, side 3: p_in_b->p_in_a (INNER!)
                poly = [p_in_a, p_out_a, p_out_b, p_in_b]
                b.add_prism(poly, z0, z1, ext_mat, side_mats={1: ext_mat, 3: in_mat})

        # Solid lower water-table plinth (0.14..1.05), mid spandrel (3.55..4.95), upper parapet (7.85..Z_ROT_PAR)
        _arc_shell(a0, a1, R_ROT_IN, R_ROT_OUT + 0.14, Z_F1, 0.92, "BCC_Limestone_Trim", "BCC_Wall_GalleryCharcoal", 3)
        _arc_shell(a0, a1, R_ROT_IN, R_ROT_OUT, 0.924, 1.08, "BCC_Limestone_Trim", "BCC_Wall_GalleryCharcoal", 3)
        _arc_shell(a0, a1, R_ROT_IN, R_ROT_OUT, 3.55, 4.95, "BCC_Limestone_Ashlar", "BCC_Wall_Cream", 3)
        _arc_shell(a0, a1, R_ROT_IN, R_ROT_OUT, 7.85, Z_ROT_PAR - 0.14, "BCC_Limestone_Ashlar", "BCC_Wall_Cream", 3)
        _arc_shell(a0, a1, R_ROT_IN - 0.04, R_ROT_OUT + 0.06, Z_ROT_PAR - 0.135, Z_ROT_PAR, "BCC_Limestone_Trim", "BCC_Limestone_Trim", 3)

        # Window piers on each side of bay opening (outer 5.5 deg each side)
        w_pad = math.radians(5.8)
        for z_lo, z_hi, in_m in ((1.084, 3.546, "BCC_Wall_GalleryCharcoal"), (4.954, 7.846, "BCC_Wall_Cream")):
            _arc_shell(a0, a0 - w_pad, R_ROT_IN, R_ROT_OUT, z_lo, z_hi, "BCC_Limestone_Ashlar", in_m, 1)
            _arc_shell(a1 + w_pad, a1, R_ROT_IN, R_ROT_OUT, z_lo, z_hi, "BCC_Limestone_Ashlar", in_m, 1)
            # Curved bay dark-bronze window frame, mullions & clear single-sheet glass (strictly chord-aligned -> >=20mm clearance!)
            wa0, wa1 = a0 - w_pad - 0.008, a1 + w_pad + 0.008
            r_gl = 0.5 * (R_ROT_IN + R_ROT_OUT)
            half_da = 0.5 * abs(wa0 - wa1)
            r_ch = r_gl * math.cos(half_da)
            hw_ch = r_gl * math.sin(half_da)
            am = 0.5 * (wa0 + wa1)
            cm, sm = math.cos(am), math.sin(am)
            tu, tv = -sm, cm
            uc, vc = U_ROT + r_ch * cm, V_ROT + r_ch * sm

            def _chord_bar(t0: float, t1: float, d0: float, d1: float, za: float, zb: float, mat: str):
                b.add_prism([
                    (uc + t0 * tu + d0 * cm, vc + t0 * tv + d0 * sm),
                    (uc + t1 * tu + d0 * cm, vc + t1 * tv + d0 * sm),
                    (uc + t1 * tu + d1 * cm, vc + t1 * tv + d1 * sm),
                    (uc + t0 * tu + d1 * cm, vc + t0 * tv + d1 * sm),
                ], za, zb, mat)

            # Bronze frame sill/head bars (inset 12mm clear of stone reveals!)
            for fr_z0, fr_z1 in ((z_lo + 0.012, z_lo + 0.062), (z_hi - 0.062, z_hi - 0.012)):
                _chord_bar(-hw_ch, hw_ch, -0.055, 0.055, fr_z0, fr_z1, "BCC_Bronze_Dark")
            # Transom bar (at 72% height matching ext_visit_indiana.jpg!) + center vertical mullion (>=20mm clear of glass!)
            zt = z_lo + (z_hi - z_lo) * 0.72
            for d0, d1 in ((0.020, 0.055), (-0.055, -0.020)):
                _chord_bar(-hw_ch, hw_ch, d0, d1, zt - 0.025, zt + 0.025, "BCC_Bronze_Dark")
                _chord_bar(-0.026, 0.026, d0, d1, z_lo + 0.068, z_hi - 0.068, "BCC_Bronze_Dark")
            # Single-sheet clear glazing chord quad (100% unobstructed view into 1F Rotunda Gallery & 2F Reading Room!)
            b.add_quad([
                (uc - hw_ch * tu, vc - hw_ch * tv, z_lo + 0.066),
                (uc + hw_ch * tu, vc + hw_ch * tv, z_lo + 0.066),
                (uc + hw_ch * tu, vc + hw_ch * tv, z_hi - 0.066),
                (uc - hw_ch * tu, vc - hw_ch * tv, z_hi - 0.066),
            ], "BCC_Glass")

    # 7 Projecting Tapered Limestone Rotunda Piers + Stepped Finials + Carved Trapezoidal Banner Corbels + Banners!
    for pi_idx, pdeg in enumerate(PIER_DEGS):
        ang = math.radians(pdeg)
        ca, sa = math.cos(ang), math.sin(ang)
        tu, tv = -sa, ca  # tangent unit vector
        hw = 0.505        # exact 1.01m pier width from GIS FID 645!
        r_base_in = R_ROT_OUT - 0.12

        def _pier_poly(r0: float, r1: float, half_w: float) -> list[tuple[float, float]]:
            return [
                (U_ROT + r0 * ca - half_w * tu, V_ROT + r0 * sa - half_w * tv),
                (U_ROT + r1 * ca - half_w * tu, V_ROT + r1 * sa - half_w * tv),
                (U_ROT + r1 * ca + half_w * tu, V_ROT + r1 * sa + half_w * tv),
                (U_ROT + r0 * ca + half_w * tu, V_ROT + r0 * sa + half_w * tv),
            ]

        # Heavy stepped water-table base pedestal (8mm Z-offset clear of drum Z_F1 / 1.084 -> ZERO same-mat SAT overlap!)
        b.add_prism(_pier_poly(R_ROT_OUT + 0.012, R_PIER_OUT + 0.14, hw + 0.08), Z_F1 + 0.008, 0.934, "BCC_Limestone_Trim")
        b.add_prism(_pier_poly(R_ROT_OUT + 0.012, R_PIER_OUT + 0.07, hw + 0.04), 0.944, 1.076, "BCC_Limestone_Trim")
        # Full-height tapered ashlar limestone shaft (Z = 1.092 .. 7.646 -> 8mm clear of drum window bands!)
        b.add_prism(_pier_poly(r_base_in, R_PIER_OUT, hw), 1.092, 7.646, "BCC_Limestone_Ashlar")
        # Bold carved projecting trapezoidal banner corbel capital (Z = 7.65 .. 8.75, ext_visit_indiana.jpg!)
        b.add_prism(_pier_poly(r_base_in, R_PIER_OUT + 0.28, hw + 0.06), 7.654, 8.75, "BCC_Limestone_Trim")
        # Stepped crenellated limestone pier finial rising 0.50m above curved parapet (Z = 8.75 .. Z_ROT_PIER = 10.28!)
        b.add_prism(_pier_poly(r_base_in, R_PIER_OUT - 0.06, hw * 0.72), 8.754, Z_ROT_PIER - 0.08, "BCC_Limestone_Ashlar")
        b.add_prism(_pier_poly(r_base_in, R_PIER_OUT - 0.02, hw * 0.78), Z_ROT_PIER - 0.076, Z_ROT_PIER, "BCC_Limestone_Trim")

        # Dark-iron vertical banner pole brackets & hanging Purdue BCC banners on piers 2..6 (ext_visit_indiana.jpg!)
        if 1 <= pi_idx <= 5:
            r_b0, r_b1 = R_PIER_OUT + 0.30, R_PIER_OUT + 1.05
            for bz in (5.65, 8.38):
                b.add_prism(_pier_poly(R_PIER_OUT + 0.02, r_b1, 0.024), bz - 0.024, bz + 0.024, "BCC_Iron_Black")
            b.add_prism(_pier_poly(r_b0 - 0.02, r_b0 + 0.02, 0.024), 5.60, 8.44, "BCC_Iron_Black")
            # Double-sided crisp UV-mapped vertical banner (right-reading on BOTH faces!)
            bmat = "BCC_Banner_Gold" if pi_idx % 2 == 1 else "BCC_Banner_Art"
            uvs_b = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
            for sgn in (-1.0, +1.0):
                off_t = 0.014 * sgn
                p0 = (U_ROT + (r_b0 + 0.04) * ca + off_t * tu, V_ROT + (r_b0 + 0.04) * sa + off_t * tv, 5.70)
                p1 = (U_ROT + (r_b1 - 0.03) * ca + off_t * tu, V_ROT + (r_b1 - 0.03) * sa + off_t * tv, 5.70)
                p2 = (U_ROT + (r_b1 - 0.03) * ca + off_t * tu, V_ROT + (r_b1 - 0.03) * sa + off_t * tv, 8.32)
                p3 = (U_ROT + (r_b0 + 0.04) * ca + off_t * tu, V_ROT + (r_b0 + 0.04) * sa + off_t * tv, 8.32)
                g_b.add_quad([p0, p1, p2, p3] if sgn > 0 else [p1, p0, p3, p2], bmat, uvs_b)

    # Solid curved limestone drum closure continuing past Pier 7 (-135 deg -> -168 deg) cleanly into South Entry Wall (seals SW Rotunda gap!)
    _arc_shell(math.radians(-135.0), math.radians(-168.0), R_ROT_IN, R_ROT_OUT, Z_F1 + 0.008, Z_ROT_PAR - 0.14,
               "BCC_Limestone_Ashlar", "BCC_Wall_Cream", 4)
    _arc_shell(math.radians(-135.0), math.radians(-168.0), R_ROT_IN - 0.04, R_ROT_OUT + 0.06, Z_ROT_PAR - 0.135, Z_ROT_PAR,
               "BCC_Limestone_Trim", "BCC_Limestone_Trim", 4)
    # Short limestone return wall connecting Rotunda drum end cleanly to South Vestibule East jamb (16mm below coping -> ZERO same-mat SAT!)
    b.add_box(5.33, 5.74, -10.50, -9.90, Z_F1, Z_ROT_PAR - 0.156, "BCC_Limestone_Ashlar", face_mats={3: "BCC_Wall_Cream"})

    # 5.3 ICONIC SOUTH KEYHOLE BRICK ENTRY PORTAL + RECESSED 2-STORY GLAZED ENTRY VESTIBULE!
    # Keyhole brick portal stands cleanly 12mm proud of foundation & 12mm clear of SW wing East corner!
    add_keyhole_portal(b, g_b, uc=3.82, v_front=V_S_MAIN - 0.012, t=0.58, z0=Z_BASE, z_top=5.18,
                       w=3.04, arch_r=1.04, arch_zc=2.08, n_medallions=4, wall_mat="BCC_Brick_Red", facing="S")
    # Twin round concrete planters with coleus foliage & light bollards flanking keyhole portal!
    add_planter_round(b, 2.52, V_S_MAIN - 0.62, Z_BASE, r=0.54, h=0.62)
    add_planter_round(b, 5.12, V_S_MAIN - 0.62, Z_BASE, r=0.54, h=0.62)
    # Recessed paved limestone entry court floor & flanking limestone side walls (10mm clear of foundation -> ZERO same-mat SAT!)
    b.add_box(U_ENT_W, U_ENT_E + 0.20, V_S_MAIN + 0.56, V_S_VEST, Z_BASE, Z_F1 - 0.004, "BCC_Concrete")
    # West cheek of entry court (East face of SW wing u = U_ENT_W, v = -14.00..-10.01): 1F limestone + 2F brick!
    b.add_box(U_ENT_W - T_EXT, U_ENT_W, V_S_MAIN + T_EXT + 0.004, V_S_VEST, Z_F1, Z_F2,
              "BCC_Limestone_Ashlar", face_mats={4: "BCC_Wall_Cream"})
    b.add_box(U_ENT_W - T_EXT, U_ENT_W, V_S_MAIN + T_EXT + 0.004, V_S_VEST, Z_F2 + 0.004, Z_PAR_SW - 0.104,
              "BCC_Brick_Red", face_mats={4: "BCC_Wall_Cream"})
    # Recessed South Main Entry Wall at v = V_S_VEST (-10.013), u = U_ENT_W..U_ENT_E (2.285..5.330)!
    # 1F: Cream limestone wall punched for dark-bronze double glazed entry doors + sidelights (u = 2.68..4.94, z = Z_F1..3.35)
    b.add_wall_u_punched(U_ENT_W, U_ENT_E, V_S_VEST, V_S_VEST + T_EXT, Z_F1, Z_F2,
                         [(2.68, 4.94, Z_F1, 3.35)], "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    # Dark-bronze double glazed entry doors + arched sidelight frames (non-overlapping rails & mullions!)
    vg_s = V_S_VEST + 0.18
    for du in (2.72, 3.22, 3.81, 4.40, 4.90):
        b.add_box(du - 0.032, du + 0.032, vg_s - 0.045, vg_s + 0.045, Z_F1 + 0.072, 2.374, "BCC_Bronze_Dark")
        b.add_box(du - 0.032, du + 0.032, vg_s - 0.045, vg_s + 0.045, 2.442, 3.294, "BCC_Bronze_Dark")
    for dz in (Z_F1 + 0.01, 2.38, 3.30):
        b.add_box(2.70, 4.92, vg_s - 0.045, vg_s + 0.045, dz, dz + 0.055, "BCC_Bronze_Dark")
    # Chrome vertical push/pull door handles on double center leaves
    for hu in (3.70, 3.92):
        b.add_cyl(hu, vg_s - 0.068, Z_F1 + 0.90, Z_F1 + 1.38, 0.014, 0.014, 10, "BCC_Brass")
    b.add_quad([(4.88, vg_s, Z_F1 + 0.07), (2.74, vg_s, Z_F1 + 0.07),
                (2.74, vg_s, 3.29), (4.88, vg_s, 3.29)], "BCC_Glass")
    # 2F: Full-width dark-bronze 3x3 glazed curtain wall overlooking entry (z = 4.65..8.55, sv_2019-08_south_portal_entry.jpg!)
    b.add_box(U_ENT_W, U_ENT_E, V_S_VEST, V_S_VEST + T_EXT, Z_F2 + 0.004, 4.65, "BCC_Limestone_Trim", face_mats={3: "BCC_Wall_Cream"})
    b.add_box(U_ENT_W, U_ENT_E, V_S_VEST, V_S_VEST + T_EXT, 8.55, Z_PAR_SW, "BCC_Limestone_Trim", face_mats={3: "BCC_Wall_Cream"})
    add_bronze_window_u(b, 0.5 * (U_ENT_W + U_ENT_E), (U_ENT_E - U_ENT_W) - 0.16, V_S_VEST, -1.0, 4.66, 8.54, cols=3, transom_frac=0.66, sill_stone=False)

    # 5.4 SW WING SOUTH FACADE (Two 8.94m bays split by recessed vertical red-brick slot, sv_2019-08_south_west_wing.jpg!)
    # 1F Scored Cream Limestone (Z_F1..Z_F2) w/ 2 narrow vertical windows per bay (4 total)
    sw_e_f1_ops = [(-3.95, -3.15, 0.96, 3.12), (-1.45, -0.65, 0.96, 3.12)]
    sw_w_f1_ops = [(-14.15, -13.35, 0.96, 3.12), (-11.65, -10.85, 0.96, 3.12)]
    b.add_wall_u_punched(U_SW_SLOT_E, U_ENT_W, V_S_MAIN, V_S_MAIN + T_EXT, Z_F1, Z_F2,
                         sw_e_f1_ops, "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_wall_u_punched(U_W_MAIN, U_SW_SLOT_W, V_S_MAIN, V_S_MAIN + T_EXT, Z_F1, Z_F2,
                         sw_w_f1_ops, "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    # Recessed vertical red-brick slot (flush inside w/ cream plaster -> ZERO raw brick indoors!)
    b.add_box(U_SW_SLOT_W + 0.008, U_SW_SLOT_E - 0.008, V_S_SLOT, V_S_MAIN + T_EXT, Z_F1, Z_PAR_SW - 0.104,
              "BCC_Brick_Red", face_mats={3: "BCC_Wall_Cream"})
    # Subtle projecting limestone belt course & bold architectural horizontal + vertical grid scoring channels (sv_2019-08_south_west_wing.jpg!)
    for bu0, bu1 in ((U_W_MAIN - 0.02, U_SW_SLOT_W + 0.02), (U_SW_SLOT_E - 0.02, U_ENT_W + 0.02)):
        b.add_box(bu0, bu1, V_S_MAIN - 0.07, V_S_MAIN - 0.008, Z_F2 - 0.14, Z_F2 + 0.04, "BCC_Limestone_Trim")
        for gz in (1.02, 2.78, 3.68):
            b.add_box(bu0 + 0.04, bu1 - 0.04, V_S_MAIN - 0.026, V_S_MAIN - 0.008, gz, gz + 0.036, "BCC_Limestone_Groove")
    for vu_g in (-15.05, -12.50, -9.55, -5.25, -2.30, 0.70):
        b.add_box(vu_g - 0.018, vu_g + 0.018, V_S_MAIN - 0.026, V_S_MAIN - 0.008, Z_F1 + 0.08, Z_F2 - 0.16, "BCC_Limestone_Groove")
    for op in sw_e_f1_ops + sw_w_f1_ops:
        add_bronze_window_u(b, 0.5 * (op[0] + op[1]), op[1] - op[0], V_S_MAIN, -1.0, op[2], op[3], cols=1)

    # 2F SW South Wall: Rich Red Brick (Z_F2..7.55) w/ 4+4=8 small square windows + Upper African Diamond Patterned Brick Frieze (7.55..Z_PAR_SW)!
    sw_e_f2_ws = [-5.55, -3.55, -1.55, 0.45]
    sw_w_f2_ws = [-14.95, -12.95, -10.95, -8.95]
    sw_e_f2_ops = [(wu - 0.44, wu + 0.44, 5.85, 6.82) for wu in sw_e_f2_ws]
    sw_w_f2_ops = [(wu - 0.44, wu + 0.44, 5.85, 6.82) for wu in sw_w_f2_ws]
    b.add_wall_u_punched(U_SW_SLOT_E, U_ENT_W, V_S_MAIN, V_S_MAIN + T_EXT, Z_F2 + 0.004, 7.25,
                         sw_e_f2_ops, "BCC_Brick_Red", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_wall_u_punched(U_W_MAIN, U_SW_SLOT_W, V_S_MAIN, V_S_MAIN + T_EXT, Z_F2 + 0.004, 7.25,
                         sw_w_f2_ops, "BCC_Brick_Red", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    # Iconic African geometric diamond-weave brick frieze band across top of 2F South wall (7.25..Z_PAR_SW)!
    b.add_box(U_SW_SLOT_E, U_ENT_W, V_S_MAIN, V_S_MAIN + T_EXT, 7.254, Z_PAR_SW - 0.10, "BCC_Brick_Pattern", face_mats={3: "BCC_Wall_Cream"})
    b.add_box(U_W_MAIN, U_SW_SLOT_W, V_S_MAIN, V_S_MAIN + T_EXT, 7.254, Z_PAR_SW - 0.10, "BCC_Brick_Pattern", face_mats={3: "BCC_Wall_Cream"})
    b.add_box(U_W_MAIN - 0.04, U_ENT_W + 0.04, V_S_MAIN - 0.04, V_S_MAIN + T_EXT + 0.04, Z_PAR_SW - 0.096, Z_PAR_SW, "BCC_Bronze_Dark")
    for op in sw_e_f2_ops + sw_w_f2_ops:
        add_bronze_window_u(b, 0.5 * (op[0] + op[1]), op[1] - op[0], V_S_MAIN, -1.0, op[2], op[3], cols=1)

    # 5.5 WEST FACADE (SW BAY + PROJECTING SOLID RED-BRICK WEST STAIR TOWER + NW BAY, sv_2019-08_sw_west_oblique.jpg!)
    # SW West bay (v = -13.64..-5.874): 1F limestone w/ 2 vertical windows, 2F brick w/ 3 taller windows + diamond frieze!
    w_sw_f1_ops = [(-11.40, -10.52, 0.96, 3.12), (-8.80, -7.92, 0.96, 3.12)]
    w_sw_f2_ops = [(-12.35, -11.50, 5.15, 6.85), (-10.10, -9.25, 5.15, 6.85), (-7.85, -7.00, 5.15, 6.85)]
    b.add_wall_v_punched(U_W_MAIN, U_W_MAIN + T_EXT, V_S_MAIN + T_EXT + 0.004, V_W_STAIR_S, Z_F1, Z_F2,
                         w_sw_f1_ops, "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_wall_v_punched(U_W_MAIN, U_W_MAIN + T_EXT, V_S_MAIN + T_EXT + 0.004, V_W_STAIR_S, Z_F2 + 0.004, 7.25,
                         w_sw_f2_ops, "BCC_Brick_Red", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_box(U_W_MAIN, U_W_MAIN + T_EXT, V_S_MAIN + T_EXT + 0.004, V_W_STAIR_S, 7.254, Z_PAR_SW - 0.10, "BCC_Brick_Pattern", face_mats={5: "BCC_Wall_Cream"})
    b.add_box(U_W_MAIN - 0.07, U_W_MAIN - 0.008, V_S_MAIN + 0.02, V_W_STAIR_S - 0.02, Z_F2 - 0.14, Z_F2 + 0.04, "BCC_Limestone_Trim")
    for op in w_sw_f1_ops + w_sw_f2_ops:
        add_bronze_window_v(b, U_W_MAIN, -1.0, 0.5 * (op[0] + op[1]), op[1] - op[0], op[2], op[3], cols=1)

    # Tall Projecting Full-Height Solid Red-Brick West Stair Tower (interior faces & end-caps wrapped in cream plaster!)
    b.add_box(U_W_STAIR, U_W_STAIR + T_EXT, V_W_STAIR_S, V_W_STAIR_N, Z_F1, Z_PAR_CORE - 0.10, "BCC_Brick_Red", face_mats={5: "BCC_Wall_Cream"})
    b.add_box(U_W_STAIR + T_EXT + 0.004, U_W_MAIN + T_EXT, V_W_STAIR_S, V_W_STAIR_S + T_EXT, Z_F1, Z_PAR_CORE - 0.10,
              "BCC_Brick_Red", face_mats={3: "BCC_Wall_Cream", 5: "BCC_Wall_Cream"})
    b.add_box(U_W_STAIR + T_EXT + 0.004, U_W_MAIN + T_EXT, V_W_STAIR_N - T_EXT, V_W_STAIR_N, Z_F1, Z_PAR_CORE - 0.10,
              "BCC_Brick_Red", face_mats={2: "BCC_Wall_Cream", 5: "BCC_Wall_Cream"})
    # West stair tower dark-bronze parapet coping & AIRTIGHT flat roof extending cleanly over U_W_MAIN + T_EXT (ZERO 2F stairwell sky hole!)
    b.add_box(U_W_STAIR - 0.04, U_W_MAIN + 0.04, V_W_STAIR_S - 0.04, V_W_STAIR_N + 0.04, Z_PAR_CORE - 0.096, Z_PAR_CORE, "BCC_Bronze_Dark")
    b.add_box(U_W_STAIR + 0.04, U_W_MAIN + T_EXT + 0.04, V_W_STAIR_S + 0.04, V_W_STAIR_N - 0.04, Z_PAR_CORE - 0.28, Z_PAR_CORE - 0.12, "BCC_Roof_TPO")
    # Detailed West stair core service exit door: dark-bronze frame, warm buff-cream flush steel leaf, vision lite, chrome pull & concrete stoop (sv_2019-08_sw_west_oblique.jpg!)
    b.add_box(U_W_STAIR - 0.032, U_W_STAIR - 0.008, -4.38, -3.32, Z_F1 + 0.01, Z_F1 + 2.22, "BCC_Bronze_Dark")
    b.add_box(U_W_STAIR - 0.046, U_W_STAIR - 0.036, -4.31, -3.39, Z_F1 + 0.04, Z_F1 + 2.15, "BCC_Trim_White")
    b.add_box(U_W_STAIR - 0.056, U_W_STAIR - 0.048, -4.05, -3.65, Z_F1 + 1.38, Z_F1 + 1.98, "BCC_Bronze_Dark")
    b.add_box(U_W_STAIR - 0.058, U_W_STAIR - 0.048, -4.30, -3.40, Z_F1 + 0.04, Z_F1 + 0.26, "BCC_Chrome")
    b.add_cyl(U_W_STAIR - 0.072, -3.50, Z_F1 + 0.94, Z_F1 + 1.24, 0.014, 0.014, 10, "BCC_Chrome")
    b.add_box(U_W_STAIR - 0.12, U_W_STAIR - 0.008, -4.65, -3.05, Z_BASE, Z_F1 - 0.004, "BCC_Concrete")

    # NW West bay (v = -1.099..13.430): 1F limestone w/ 3 vertical windows, 2F brick w/ 4 windows + diamond frieze!
    w_nw_f1_ops = [(1.20, 2.08, 0.96, 3.12), (5.20, 6.08, 0.96, 3.12), (9.20, 10.08, 0.96, 3.12)]
    w_nw_f2_ops = [(1.20, 2.08, 5.15, 6.85), (4.40, 5.28, 5.15, 6.85), (7.60, 8.48, 5.15, 6.85), (10.80, 11.68, 5.15, 6.85)]
    b.add_wall_v_punched(U_W_MAIN, U_W_MAIN + T_EXT, V_W_STAIR_N + 0.004, V_N_MAIN - T_EXT - 0.004, Z_F1, Z_F2,
                         w_nw_f1_ops, "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_wall_v_punched(U_W_MAIN, U_W_MAIN + T_EXT, V_W_STAIR_N + 0.004, V_N_MAIN - T_EXT - 0.004, Z_F2 + 0.004, 7.25,
                         w_nw_f2_ops, "BCC_Brick_Red", inner_mat="BCC_Wall_Cream", normal_sign=-1.0)
    b.add_box(U_W_MAIN, U_W_MAIN + T_EXT, V_W_STAIR_N + 0.004, V_N_MAIN - T_EXT - 0.004, 7.254, Z_PAR_SW - 0.10, "BCC_Brick_Pattern", face_mats={5: "BCC_Wall_Cream"})
    b.add_box(U_W_MAIN - 0.07, U_W_MAIN - 0.008, V_W_STAIR_N + 0.02, V_N_MAIN - 0.02, Z_F2 - 0.14, Z_F2 + 0.04, "BCC_Limestone_Trim")
    b.add_box(U_W_MAIN - 0.04, U_W_MAIN + T_EXT + 0.04, V_S_MAIN + T_EXT + 0.044, V_W_STAIR_S - 0.044, Z_PAR_SW - 0.096, Z_PAR_SW, "BCC_Bronze_Dark")
    b.add_box(U_W_MAIN - 0.04, U_W_MAIN + T_EXT + 0.04, V_W_STAIR_N + 0.044, V_N_MAIN - T_EXT - 0.044, Z_PAR_SW - 0.096, Z_PAR_SW, "BCC_Bronze_Dark")
    for op in w_nw_f1_ops + w_nw_f2_ops:
        add_bronze_window_v(b, U_W_MAIN, -1.0, 0.5 * (op[0] + op[1]), op[1] - op[0], op[2], op[3], cols=1)

    # 5.6 NORTH REAR FACADE (NW BAY + PROJECTING NORTH BRICK CORE w/ SIGN + NORTH LIMESTONE ARCHED PORTAL, sv_2026-04_ne_russell_north.jpg!)
    # Restroom window (-5.60..-4.70) raised cleanly as a high privacy clerestory clear above vanity light bar!
    n_nw_f1_ops = [(-13.20, -12.30, 0.96, 3.12), (-9.40, -8.50, 0.96, 3.12), (-5.60, -4.70, 2.42, 3.18)]
    n_nw_f2_ops = [(-13.20, -12.30, 5.15, 6.85), (-9.40, -8.50, 5.15, 6.85), (-6.20, -5.30, 6.45, 7.15), (-4.00, -3.10, 6.45, 7.15)]
    b.add_wall_u_punched(U_W_MAIN, U_N_CORE_W, V_N_MAIN - T_EXT, V_N_MAIN, Z_F1, Z_F2,
                         n_nw_f1_ops, "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=+1.0)
    b.add_wall_u_punched(U_W_MAIN, U_N_CORE_W, V_N_MAIN - T_EXT, V_N_MAIN, Z_F2 + 0.004, 7.25,
                         n_nw_f2_ops, "BCC_Brick_Red", inner_mat="BCC_Wall_Cream", normal_sign=+1.0)
    b.add_box(U_W_MAIN, U_N_CORE_W, V_N_MAIN - T_EXT, V_N_MAIN, 7.254, Z_PAR_SW - 0.10, "BCC_Brick_Pattern", face_mats={2: "BCC_Wall_Cream"})
    b.add_box(U_W_MAIN + 0.02, U_N_CORE_W - 0.02, V_N_MAIN + 0.008, V_N_MAIN + 0.07, Z_F2 - 0.14, Z_F2 + 0.04, "BCC_Limestone_Trim")
    b.add_box(U_W_MAIN - 0.04, U_N_CORE_W + 0.04, V_N_MAIN - T_EXT - 0.04, V_N_MAIN + 0.04, Z_PAR_SW - 0.096, Z_PAR_SW, "BCC_Bronze_Dark")
    for op in n_nw_f1_ops + n_nw_f2_ops:
        add_bronze_window_u(b, 0.5 * (op[0] + op[1]), op[1] - op[0], V_N_MAIN, +1.0, op[2], op[3], cols=1)

    # Tall Projecting Solid Red-Brick North Central Core (interior South end-caps wrapped in cream plaster -> ZERO raw brick indoors!)
    b.add_box(U_N_CORE_W, U_N_CORE_E, V_N_CORE - T_EXT, V_N_CORE, Z_F1, Z_PAR_CORE - 0.10, "BCC_Brick_Red", face_mats={2: "BCC_Wall_Cream"})
    b.add_box(U_N_CORE_W, U_N_CORE_W + T_EXT, V_N_MAIN, V_N_CORE - T_EXT - 0.004, Z_F1, Z_PAR_CORE - 0.10,
              "BCC_Brick_Red", face_mats={2: "BCC_Wall_Cream", 5: "BCC_Wall_Cream"})
    b.add_box(U_N_CORE_E - T_EXT, U_N_CORE_E, V_N_VEST + 0.004, V_N_CORE - T_EXT - 0.004, Z_F1, Z_PAR_CORE - 0.10,
              "BCC_Brick_Red", face_mats={2: "BCC_Wall_Cream", 4: "BCC_Wall_Cream"})
    b.add_box(U_N_CORE_W - 0.04, U_N_CORE_E + 0.04, V_N_MAIN - 0.04, V_N_CORE + 0.04, Z_PAR_CORE - 0.096, Z_PAR_CORE, "BCC_Bronze_Dark")
    # Airtight North core TPO roof tucked cleanly inside parapet while overlapping Z_C2 interior ceiling!
    b.add_box(U_N_CORE_W + 0.04, U_N_CORE_E - 0.04, V_N_MAIN - T_EXT + 0.04, V_N_CORE - 0.04, Z_PAR_CORE - 0.28, Z_PAR_CORE - 0.12, "BCC_Roof_TPO")
    # Crisp architectural 'BLACK CULTURAL CENTER' sign across North core (sv_2026-04_ne_russell_north.jpg!)
    add_framed_graphic(g_b, -1.65, 1.45, V_N_CORE + 0.010, V_N_CORE + 0.036, 3.65, 4.22, "N", "BCC_Sign_North", "BCC_Bronze_Dark", pad=0.012)

    # Recessed North Secondary Limestone Arched Entry Portal & 2F Curtain Wall (u = 2.285..5.330, v = V_N_VEST = 12.312!)
    add_keyhole_portal(b, g_b, uc=3.81, v_front=V_N_VEST + 0.85, t=0.48, z0=Z_BASE, z_top=4.65,
                       w=3.02, arch_r=1.02, arch_zc=1.96, n_medallions=3, wall_mat="BCC_Limestone_Ashlar", facing="N")
    b.add_wall_u_punched(U_ENT_W, U_ENT_E, V_N_VEST - T_EXT, V_N_VEST, Z_F1, Z_F2,
                         [(2.78, 4.84, Z_F1, 3.25)], "BCC_Limestone_Ashlar", inner_mat="BCC_Wall_Cream", normal_sign=+1.0)
    vg_n = V_N_VEST - 0.18
    for du in (2.82, 3.81, 4.80):
        b.add_box(du - 0.032, du + 0.032, vg_n - 0.045, vg_n + 0.045, Z_F1 + 0.008, 3.24, "BCC_Bronze_Dark")
    b.add_quad([(2.84, vg_n, Z_F1 + 0.05), (4.78, vg_n, Z_F1 + 0.05),
                (4.78, vg_n, 3.22), (2.84, vg_n, 3.22)], "BCC_Glass")
    b.add_box(U_ENT_W, U_ENT_E, V_N_VEST - T_EXT, V_N_VEST, Z_F2 + 0.004, 4.65, "BCC_Limestone_Trim", face_mats={2: "BCC_Wall_Cream"})
    b.add_box(U_ENT_W, U_ENT_E, V_N_VEST - T_EXT, V_N_VEST, 8.55, Z_PAR_SW, "BCC_Limestone_Trim", face_mats={2: "BCC_Wall_Cream"})
    add_bronze_window_u(b, 0.5 * (U_ENT_W + U_ENT_E), (U_ENT_E - U_ENT_W) - 0.16, V_N_VEST, +1.0, 4.66, 8.54, cols=3, transom_frac=0.66, sill_stone=False)

    # 5.7 MONUMENTAL WINDOWLESS NE MULTIPURPOSE HALL (FULL-HEIGHT ZAIRE/CONGO PATTERNED BRICK TAPESTRY, sv_2026-04_east_russell_mid.jpg!)
    # North wall of NE wing (u = 5.330..17.515, v = 13.430)
    b.add_box(U_NE_W, U_E_MAIN, V_N_MAIN - T_EXT, V_N_MAIN, Z_F1, Z_PAR_NE - 0.10, "BCC_Brick_Pattern", face_mats={2: "BCC_Wall_Cream"})
    # West return cheek of NE wing along North entry court (strictly outside North glass -> ZERO raw brick indoors!)
    b.add_box(U_NE_W, U_NE_W + T_EXT, V_N_VEST + 0.004, V_N_MAIN - T_EXT - 0.004, Z_F1, Z_PAR_NE - 0.10,
              "BCC_Brick_Pattern", face_mats={2: "BCC_Wall_Cream", 5: "BCC_Wall_Cream"})
    # East Russell St monumental patterned-brick wall (u = 17.515, v = -0.387..13.430)
    b.add_box(U_E_MAIN - T_EXT, U_E_MAIN, V_NE_S, V_N_MAIN - T_EXT - 0.004, Z_F1, Z_PAR_NE - 0.10, "BCC_Brick_Pattern", face_mats={4: "BCC_Wall_Cream"})
    # South step & diagonal NE chamfer connecting NE Multipurpose Hall into SE Rotunda (true solid RED BRICK outside per sv_2026-04_east_russell_mid.jpg!)
    b.add_box(15.586, U_E_MAIN - T_EXT - 0.004, V_NE_S, V_NE_S + T_EXT, Z_F1, Z_PAR_NE - 0.10, "BCC_Brick_Pattern", face_mats={3: "BCC_Wall_Cream"})
    # Diagonal chamfer prism (15.586, -0.387) -> (13.65, -5.65) in EXPLICIT CCW ORDER -> side 3 (p_c1->p_c0) = SE exterior RED BRICK (sv_2026-04_east_russell_mid.jpg!)
    p_c0, p_c1 = (15.586, V_NE_S), (13.650, -5.650)
    dx_c, dy_c = p_c1[0] - p_c0[0], p_c1[1] - p_c0[1]
    L_c = math.hypot(dx_c, dy_c)
    nx_c, ny_c = dy_c / L_c, -dx_c / L_c  # TRUE inward normal (-U, +V)!
    # Explicit CCW quad: p_c0 -> p_c0_in -> p_c1_in -> p_c1 (signed area > 0 -> add_prism preserves exact side indices!)
    ch_poly = [p_c0, (p_c0[0] + T_EXT * nx_c, p_c0[1] + T_EXT * ny_c),
               (p_c1[0] + T_EXT * nx_c, p_c1[1] + T_EXT * ny_c), p_c1]
    b.add_prism(ch_poly, Z_F1, Z_PAR_NE - 0.104, "BCC_Brick_Red", side_mats={1: "BCC_Wall_Cream", 3: "BCC_Brick_Red"})
    # NE dark-bronze parapet coping wrapping North, East, South step & diagonal chamfer!
    b.add_box(U_NE_W - 0.04, U_E_MAIN + 0.04, V_N_MAIN - T_EXT - 0.04, V_N_MAIN + 0.04, Z_PAR_NE - 0.096, Z_PAR_NE, "BCC_Bronze_Dark")
    b.add_box(U_E_MAIN - T_EXT - 0.04, U_E_MAIN + 0.04, V_NE_S - 0.04, V_N_MAIN - T_EXT - 0.044, Z_PAR_NE - 0.096, Z_PAR_NE, "BCC_Bronze_Dark")
    b.add_box(15.54, U_E_MAIN - T_EXT - 0.044, V_NE_S - 0.04, V_NE_S + T_EXT + 0.04, Z_PAR_NE - 0.096, Z_PAR_NE, "BCC_Bronze_Dark")
    ch_cap = [
        (p_c0[0] - 0.04 * nx_c, p_c0[1] - 0.04 * ny_c),
        (p_c0[0] + (T_EXT + 0.04) * nx_c, p_c0[1] + (T_EXT + 0.04) * ny_c),
        (p_c1[0] + (T_EXT + 0.04) * nx_c, p_c1[1] + (T_EXT + 0.04) * ny_c),
        (p_c1[0] - 0.04 * nx_c, p_c1[1] - 0.04 * ny_c),
    ]
    b.add_prism(ch_cap, Z_PAR_NE - 0.096, Z_PAR_NE, "BCC_Bronze_Dark")

    # 5.8 BRIGHT WHITE/LIGHT-GREY TPO FLAT ROOF + ICONIC CENTRAL OCTAGONAL SKYLIGHT CUPOLA (100% WATERTIGHT!)
    # Exact square-minus-octagon opening around cupola: half_sq = R_CUPOLA * cos(22.5 deg) = 2.448m -> ZERO corner gaps!
    cup_h = R_CUPOLA * math.cos(math.radians(22.5))
    cup_s = R_CUPOLA * math.sin(math.radians(22.5))
    b.add_box(U_W_MAIN + T_EXT, U_ATRIUM - cup_h, V_S_MAIN + T_EXT, V_N_MAIN - T_EXT, Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")
    b.add_box(U_ATRIUM - cup_h + 0.004, U_ATRIUM + cup_h - 0.004, V_S_VEST + T_EXT, V_ATRIUM - cup_h, Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")
    b.add_box(U_ATRIUM - cup_h + 0.004, U_ATRIUM + cup_h - 0.004, V_ATRIUM + cup_h, V_N_VEST - T_EXT, Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")
    b.add_box(U_ATRIUM + cup_h, U_E_MAIN - T_EXT, V_NE_S + T_EXT, V_N_MAIN - T_EXT, Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")
    # 4 Exact Triangular TPO Corner Seals closing square-to-octagon cupola perimeter 100% watertight!
    for su, sv in ((1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)):
        tri = [
            (U_ATRIUM + su * (cup_h - 0.006), V_ATRIUM + sv * (cup_h - 0.006)),
            (U_ATRIUM + su * (cup_h - 0.006), V_ATRIUM + sv * cup_s),
            (U_ATRIUM + su * cup_s, V_ATRIUM + sv * (cup_h - 0.006)),
        ]
        if su * sv < 0:
            tri.reverse()
        b.add_prism(tri, Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")
    # SE Rotunda circular roof deck (Z = Z_ROT_PAR - 0.55 .. Z_ROT_PAR - 0.32 -> recessed cleanly behind curved limestone parapet!)
    b.add_cyl(U_ROT, V_ROT, Z_ROT_PAR - 0.55, Z_ROT_PAR - 0.32, R_ROT_IN + 0.06, R_ROT_IN + 0.06, 24, "BCC_Roof_TPO")
    # Triangular bridge deck connecting SE Rotunda to NE Multipurpose Hall behind chamfer (cleanly non-overlapping!)
    b.add_prism([(U_ATRIUM + cup_h + 0.006, V_NE_S + T_EXT - 0.006), (15.10, V_NE_S + T_EXT - 0.006), (12.60, -4.60),
                 (U_ATRIUM + cup_h + 0.006, -9.90)], Z_ROOF - 0.24, Z_ROOF, "BCC_Roof_TPO")

    # ICONIC CENTRAL OCTAGONAL CLERESTORY SKYLIGHT CUPOLA (centered over 2-story Octagonal Village Courtyard Lobby!)
    # 8-sided base curb (Z_ROOF..9.35), 8 clerestory bronze windows (9.35..10.65), 8-facet white standing-seam octagonal roof (10.65..Z_CUP_PEAK)!
    oct_r_out = R_CUPOLA
    oct_r_in = R_CUPOLA - 0.26
    for oi in range(8):
        a0 = math.radians(22.5 + oi * 45.0)
        a1 = math.radians(22.5 + (oi + 1) * 45.0)
        p0o, p1o = (U_ATRIUM + oct_r_out * math.cos(a0), V_ATRIUM + oct_r_out * math.sin(a0)), (U_ATRIUM + oct_r_out * math.cos(a1), V_ATRIUM + oct_r_out * math.sin(a1))
        p0i, p1i = (U_ATRIUM + oct_r_in * math.cos(a0), V_ATRIUM + oct_r_in * math.sin(a0)), (U_ATRIUM + oct_r_in * math.cos(a1), V_ATRIUM + oct_r_in * math.sin(a1))
        # Lower white cupola curb & upper eave fascia
        b.add_prism([p0i, p0o, p1o, p1i], Z_ROOF - 0.20, 9.42, "BCC_Cupola_Metal", side_mats={1: "BCC_Cupola_Metal", 3: "BCC_Wall_Cream"})
        b.add_prism([p0i, p0o, p1o, p1i], 10.62, Z_CUP_EAVE, "BCC_Cupola_Metal", side_mats={1: "BCC_Cupola_Metal", 3: "BCC_Wall_Cream"})
        # Corner mullions + clear clerestory glazing letting real daylight pour into the 2-story Octagonal Lobby!
        pm_o = (0.5 * (p0o[0] + p1o[0]), 0.5 * (p0o[1] + p1o[1]))
        b.add_cyl(p0o[0], p0o[1], 9.424, 10.616, 0.11, 0.11, 8, "BCC_Bronze_Dark")
        r_cg = 0.5 * (oct_r_in + oct_r_out)
        g0 = (U_ATRIUM + r_cg * math.cos(a0 + 0.05), V_ATRIUM + r_cg * math.sin(a0 + 0.05))
        g1 = (U_ATRIUM + r_cg * math.cos(a1 - 0.05), V_ATRIUM + r_cg * math.sin(a1 - 0.05))
        b.add_quad([(g0[0], g0[1], 9.44), (g1[0], g1[1], 9.44), (g1[0], g1[1], 10.60), (g0[0], g0[1], 10.60)], "BCC_Glass")
    # Sloped 8-sided white standing-seam octagonal pyramidal roof & flat lantern cap (exact match to aerial_indiana_6in_leafoff.png!)
    b.add_cyl(U_ATRIUM, V_ATRIUM, Z_CUP_EAVE + 0.004, Z_CUP_PEAK - 0.18, oct_r_out + 0.22, 1.05, 8, "BCC_Cupola_Metal", smooth=False, rot_deg=22.5)
    b.add_cyl(U_ATRIUM, V_ATRIUM, Z_CUP_PEAK - 0.176, Z_CUP_PEAK, 1.08, 1.02, 8, "BCC_Cupola_Metal", smooth=False, rot_deg=22.5)
    # Verified rooftop exhaust vents & mechanical curbs (matched to aerial_indiana_6in_leafoff.png!)
    for vu, vv, sx, sy, sh in (
        (-9.5, 6.2, 1.4, 0.9, 0.58), (-9.8, -5.8, 1.1, 0.8, 0.50),
        (9.2, 6.8, 1.4, 0.9, 0.62), (9.5, -5.5, 1.1, 0.8, 0.50),
        (-3.2, 3.8, 0.7, 0.7, 0.45), (-11.2, 3.0, 0.8, 0.8, 0.48),
    ):
        b.add_box(vu - 0.5 * sx, vu + 0.5 * sx, vv - 0.5 * sy, vv + 0.5 * sy, Z_ROOF + 0.006, Z_ROOF + sh, "BCC_Cupola_Metal")
        b.add_box(vu - 0.5 * sx + 0.06, vu + 0.5 * sx - 0.06, vv - 0.5 * sy + 0.06, vv + 0.5 * sy - 0.06, Z_ROOF + sh + 0.004, Z_ROOF + sh + 0.08, "BCC_Bronze_Dark")


# ---------------------------------------------------------------------------
# 6. SCULPTED INTERIOR FURNITURE, PLUMBING, BALCONY & STAIR HELPERS
# ---------------------------------------------------------------------------
def add_fixture_light(coll: bpy.types.Collection, root: bpy.types.Object, name: str,
                      u: float, v: float, z: float, sx: float, sy: float, energy: float,
                      color: tuple[float, float, float] = (1.0, 0.93, 0.82)):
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


def add_ceiling_troffer(b: UVBuilder, uc: float, vc: float, z_ceil: float, sx: float = 0.56, sy: float = 0.56,
                        light_mat: str = "BCC_Light_Warm"):
    b.add_box(uc - 0.5 * sx, uc + 0.5 * sx, vc - 0.5 * sy, vc + 0.5 * sy, z_ceil - 0.036, z_ceil - 0.008, "BCC_Bronze_Dark")
    b.add_box(uc - 0.5 * sx + 0.03, uc + 0.5 * sx - 0.03, vc - 0.5 * sy + 0.03, vc + 0.5 * sy - 0.03, z_ceil - 0.044, z_ceil - 0.038, light_mat)


def add_potted_plant(b: UVBuilder, uc: float, vc: float, z0: float, scale: float = 1.0):
    r_pot = 0.17 * scale
    h_pot = 0.30 * scale
    b.add_cyl(uc, vc, z0 + 0.008, z0 + h_pot, r_pot * 0.76, r_pot, 20, "BCC_Terracotta_Pot")
    b.add_cyl(uc, vc, z0 + h_pot - 0.04, z0 + h_pot - 0.016, r_pot * 0.88, r_pot * 0.88, 18, "BCC_Soil")
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0 + (0.22 if i % 2 else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        reach = (0.20 + (i % 3) * 0.07) * scale
        h_tip = (0.24 + ((i * 5) % 4) * 0.06) * scale
        w_lf = 0.036 * scale
        u0, v0 = uc + 0.02 * scale * ca, vc + 0.02 * scale * sa
        u1, v1 = uc + 0.55 * reach * ca, vc + 0.55 * reach * sa
        u2, v2 = uc + reach * ca, vc + reach * sa
        pu, pv = -sa * w_lf, ca * w_lf
        zb = z0 + h_pot - 0.015
        zm = z0 + h_pot + h_tip * 0.88
        zt = z0 + h_pot + h_tip * (0.65 if i % 2 == 0 else 1.05)
        b.add_quad([(u0 - pu * 0.4, v0 - pv * 0.4, zb), (u0 + pu * 0.4, v0 + pv * 0.4, zb),
                    (u1 + pu, v1 + pv, zm), (u1 - pu, v1 - pv, zm)], "BCC_Foliage_Green")
        b.add_quad([(u1 - pu, v1 - pv, zm), (u1 + pu, v1 + pv, zm),
                    (u2 + pu * 0.25, v2 + pv * 0.25, zt), (u2 - pu * 0.25, v2 - pv * 0.25, zt)], "BCC_Foliage_Green")


def add_swivel_chair(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float, seat_mat: str = "BCC_Fabric_Charcoal"):
    """Smooth curved-back 5-star caster ergonomic office/lab swivel chair."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lu: float, lv: float) -> tuple[float, float]:
        return (uc + lu * ca - lv * sa, vc + lu * sa + lv * ca)

    b.add_cyl(uc, vc, z0 + 0.06, z0 + 0.43, 0.028, 0.024, 12, "BCC_Iron_Black")
    for k in range(5):
        a = rad + 2.0 * math.pi * k / 5.0
        eu, ev = uc + 0.27 * math.cos(a), vc + 0.27 * math.sin(a)
        b.add_prism([
            (uc - 0.018 * math.sin(a), vc + 0.018 * math.cos(a)),
            (eu - 0.014 * math.sin(a), ev + 0.014 * math.cos(a)),
            (eu + 0.014 * math.sin(a), ev - 0.014 * math.cos(a)),
            (uc + 0.018 * math.sin(a), vc - 0.018 * math.cos(a)),
        ], z0 + 0.058, z0 + 0.086, "BCC_Iron_Black")
        b.add_cyl(eu, ev, z0 + 0.008, z0 + 0.054, 0.025, 0.025, 10, "BCC_Iron_Black")
    s_pts = [loc(-0.22, -0.19), loc(-0.18, -0.23), loc(0.18, -0.23), loc(0.22, -0.19),
             loc(0.22, 0.19), loc(0.18, 0.23), loc(-0.18, 0.23), loc(-0.22, 0.19)]
    b.add_prism(s_pts, z0 + 0.432, z0 + 0.484, seat_mat, smooth_sides=True)
    # Smooth 9-segment circular-arc ergonomic backrest!
    arc_o, arc_i = [], []
    for ai in range(10):
        t = -1.0 + 2.0 * ai / 9.0
        lx = 0.215 * t
        ly_o = -0.224 + 0.052 * (t * t)
        arc_o.append(loc(lx, ly_o))
        arc_i.append(loc(lx, ly_o + 0.028))
    bp = arc_o + list(reversed(arc_i))
    b.add_prism(bp, z0 + 0.535, z0 + 0.990, seat_mat, smooth_sides=True)
    b.add_prism(bp, z0 + 0.998, z0 + 1.028, "BCC_Iron_Black", smooth_sides=True)
    b.add_prism(bp, z0 + 0.500, z0 + 0.527, "BCC_Iron_Black", smooth_sides=True)
    su, sv = loc(0.0, -0.205)
    b.add_cyl(su, sv, z0 + 0.43, z0 + 0.64, 0.022, 0.018, 10, "BCC_Iron_Black")


def add_contoured_chair(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float,
                        upholstery: str = "BCC_Fabric_Burgundy", frame_mat: str = "BCC_Wood_Oak"):
    """Contoured curved-back 4-legged dining/library/auditorium chair."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lx: float, ly: float) -> tuple[float, float]:
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca)

    for sx, sy in ((-0.16, -0.17), (0.16, -0.17), (-0.16, 0.17), (0.16, 0.17)):
        lu, lv = loc(sx, sy)
        b.add_cyl(lu, lv, z0 + 0.008, z0 + 0.44, 0.016, 0.018, 10, frame_mat)
    sp = [loc(-0.20, -0.18), loc(-0.16, -0.21), loc(0.16, -0.21), loc(0.20, -0.18),
          loc(0.20, 0.18), loc(0.16, 0.21), loc(-0.16, 0.21), loc(-0.20, 0.18)]
    b.add_prism(sp, z0 + 0.442, z0 + 0.486, upholstery, smooth_sides=True)
    for sx in (-0.17, 0.17):
        bu, bv = loc(sx, -0.18)
        b.add_cyl(bu, bv, z0 + 0.44, z0 + 0.85, 0.015, 0.015, 10, frame_mat)
    arc_o, arc_i = [], []
    for ai in range(8):
        t = -1.0 + 2.0 * ai / 7.0
        lx = 0.20 * t
        ly_o = -0.22 + 0.045 * (t * t)
        arc_o.append(loc(lx, ly_o))
        arc_i.append(loc(lx, ly_o + 0.028))
    b.add_prism(arc_o + list(reversed(arc_i)), z0 + 0.62, z0 + 0.86, upholstery, smooth_sides=True)


def add_lounge_sofa(b: UVBuilder, uc: float, vc: float, z0: float, width: float, facing: str,
                    mat_name: str = "BCC_Leather_Cognac", n_cush: int = 3):
    """Plush beveled rounded-cushion contemporary lounge sofa or armchair."""
    depth = 0.86
    if facing in ("N", "S"):
        u0, u1 = uc - 0.5 * width, uc + 0.5 * width
        v0, v1 = vc - 0.5 * depth, vc + 0.5 * depth
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                b.add_cyl(lu, lv, z0 + 0.008, z0 + 0.11, 0.022, 0.028, 12, "BCC_Wood_Walnut")
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.112, z0 + 0.28, mat_name, 0.028, 3)
        b.add_rounded_box(u0, u0 + 0.15, v0 + 0.02, v1 - 0.02, z0 + 0.26, z0 + 0.64, mat_name, 0.044, 3)
        b.add_rounded_box(u1 - 0.15, u1, v0 + 0.02, v1 - 0.02, z0 + 0.26, z0 + 0.64, mat_name, 0.044, 3)
        bv0, bv1 = (v0 + 0.02, v0 + 0.18) if facing == "N" else (v1 - 0.18, v1 - 0.02)
        b.add_rounded_box(u0 + 0.145, u1 - 0.145, bv0, bv1, z0 + 0.26, z0 + 0.80, mat_name, 0.038, 3)
        iu0, iu1 = u0 + 0.155, u1 - 0.155
        cw = (iu1 - iu0) / n_cush
        sv0, sv1 = (v0 + 0.18, v1 - 0.01) if facing == "N" else (v0 + 0.01, v1 - 0.18)
        kb0, kb1 = (v0 + 0.18, v0 + 0.36) if facing == "N" else (v1 - 0.36, v1 - 0.18)
        for i in range(n_cush):
            cu0, cu1 = iu0 + i * cw + 0.010, iu0 + (i + 1) * cw - 0.010
            b.add_rounded_box(cu0, cu1, sv0, sv1, z0 + 0.282, z0 + 0.455, mat_name, 0.048, 3)
            b.add_rounded_box(cu0 + 0.008, cu1 - 0.008, kb0, kb1, z0 + 0.448, z0 + 0.86, mat_name, 0.052, 3)
    else:
        u0, u1 = uc - 0.5 * depth, uc + 0.5 * depth
        v0, v1 = vc - 0.5 * width, vc + 0.5 * width
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                b.add_cyl(lu, lv, z0 + 0.008, z0 + 0.11, 0.022, 0.028, 12, "BCC_Wood_Walnut")
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.112, z0 + 0.28, mat_name, 0.028, 3)
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v0, v0 + 0.15, z0 + 0.26, z0 + 0.64, mat_name, 0.044, 3)
        b.add_rounded_box(u0 + 0.02, u1 - 0.02, v1 - 0.15, v1, z0 + 0.26, z0 + 0.64, mat_name, 0.044, 3)
        bu0, bu1 = (u0 + 0.02, u0 + 0.18) if facing == "E" else (u1 - 0.18, u1 - 0.02)
        b.add_rounded_box(bu0, bu1, v0 + 0.145, v1 - 0.145, z0 + 0.26, z0 + 0.80, mat_name, 0.038, 3)
        iv0, iv1 = v0 + 0.155, v1 - 0.155
        cw = (iv1 - iv0) / n_cush
        su0, su1 = (u0 + 0.18, u1 - 0.01) if facing == "E" else (u0 + 0.01, u1 - 0.18)
        kb0, kb1 = (u0 + 0.18, u0 + 0.36) if facing == "E" else (u1 - 0.36, u1 - 0.18)
        for i in range(n_cush):
            cv0, cv1 = iv0 + i * cw + 0.010, iv0 + (i + 1) * cw - 0.010
            b.add_rounded_box(su0, su1, cv0, cv1, z0 + 0.282, z0 + 0.455, mat_name, 0.048, 3)
            b.add_rounded_box(kb0, kb1, cv0 + 0.008, cv1 - 0.008, z0 + 0.448, z0 + 0.86, mat_name, 0.052, 3)


def add_bookstack(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float, n_shelves: int = 6):
    """Double-sided oak BCC Library bookstack packed with varied colorful books + solid center spine (ZERO shelf light gaps!)."""
    vm = 0.5 * (v0 + v1)
    b.add_box(u0, u0 + 0.045, v0, v1, z0 + 0.008, z1, "BCC_Wood_Oak")
    b.add_box(u1 - 0.045, u1, v0, v1, z0 + 0.008, z1, "BCC_Wood_Oak")
    b.add_box(u0 + 0.048, u1 - 0.048, v0, v1, z0 + 0.008, z0 + 0.09, "BCC_Wood_Oak")
    b.add_box(u0 + 0.048, u1 - 0.048, v0, v1, z1 - 0.05, z1, "BCC_Wood_Oak")
    # Solid full-height central oak backing panel eliminating any white light gaps between shelves!
    b.add_box(u0 + 0.050, u1 - 0.050, vm - 0.014, vm + 0.014, z0 + 0.094, z1 - 0.054, "BCC_Wood_Walnut")
    sh_h = (z1 - z0 - 0.15) / n_shelves
    bmats = [f"BCC_Book_{k}" for k in range(6)]
    for s in range(n_shelves):
        sz = z0 + 0.092 + s * sh_h
        if s > 0:
            b.add_box(u0 + 0.048, u1 - 0.048, v0 + 0.018, vm - 0.018, sz - 0.024, sz, "BCC_Wood_Oak")
            b.add_box(u0 + 0.048, u1 - 0.048, vm + 0.018, v1 - 0.018, sz - 0.024, sz, "BCC_Wood_Oak")
        for side_v0, side_v1 in ((v0 + 0.03, vm - 0.022), (vm + 0.022, v1 - 0.03)):
            cur_u = u0 + 0.07
            bi = s * 11 + (0 if side_v0 < vm else 37)
            while cur_u < u1 - 0.10:
                bw = 0.032 + (bi % 4) * 0.012
                bh = min(sh_h - 0.045, 0.21 + ((bi * 3) % 5) * 0.022)
                if cur_u + bw < u1 - 0.06:
                    b.add_box(cur_u, cur_u + bw, side_v0, side_v1, sz + 0.008, sz + bh, bmats[bi % 6])
                cur_u += bw + (0.014 if bi % 7 == 0 else 0.005)
                bi += 1


def add_cased_door(b: UVBuilder, a0: float, a1: float, b0: float, b1: float, z0: float, z1: float,
                   axis: str = "U", swing: float = 1.0, door_mat: str = "BCC_Wood_Oak",
                   casing_mat: str = "BCC_Wood_Walnut", ajar_deg: float = 42.0):
    """Non-overlapping cased interior doorway w/ ajar oak leaf & dual-side chrome horizontal lever handles."""
    def _lever(hu, hv, dw, ca, sa, t):
        lu, lv = hu + (dw - 0.09) * ca, hv + (dw - 0.09) * sa
        nu, nv = -sa, ca
        for off, nd in ((-0.005, -1.0), (t + 0.005, +1.0)):
            ru, rv = lu + off * nu, lv + off * nv
            b.add_prism([(ru - 0.026 * ca, rv - 0.026 * sa), (ru + 0.026 * ca, rv + 0.026 * sa),
                         (ru + 0.026 * ca + 0.012 * nd * nu, rv + 0.026 * sa + 0.012 * nd * nv),
                         (ru - 0.026 * ca + 0.012 * nd * nu, rv - 0.026 * sa + 0.012 * nd * nv)], z0 + 0.92, z0 + 0.98, "BCC_Chrome")
            b.add_prism([(ru - 0.11 * ca + 0.032 * nd * nu, rv - 0.11 * sa + 0.032 * nd * nv),
                         (ru + 0.015 * ca + 0.032 * nd * nu, rv + 0.015 * sa + 0.032 * nd * nv),
                         (ru + 0.015 * ca + 0.052 * nd * nu, rv + 0.015 * sa + 0.052 * nd * nv),
                         (ru - 0.11 * ca + 0.052 * nd * nu, rv - 0.11 * sa + 0.052 * nd * nv)], z0 + 0.94, z0 + 0.96, "BCC_Chrome")

    if axis == "U":
        b.add_box(a0 + 0.008, a0 + 0.052, b0 - 0.014, b1 + 0.014, z0 + 0.008, z1 - 0.054, casing_mat)
        b.add_box(a1 - 0.052, a1 - 0.008, b0 - 0.014, b1 + 0.014, z0 + 0.008, z1 - 0.054, casing_mat)
        b.add_box(a0 + 0.008, a1 - 0.008, b0 - 0.014, b1 + 0.014, z1 - 0.050, z1 - 0.008, casing_mat)
        if ajar_deg >= 0:
            dw = (a1 - a0) - 0.12
            hu, hv = a0 + 0.06, (b1 if swing > 0 else b0)
            ang = math.radians(ajar_deg * swing)
            ca, sa = math.cos(ang), math.sin(ang)
            t = 0.044
            b.add_prism([(hu, hv), (hu + dw * ca, hv + dw * sa),
                         (hu + dw * ca - t * sa, hv + dw * sa + t * ca), (hu - t * sa, hv + t * ca)],
                        z0 + 0.014, z1 - 0.062, door_mat)
            _lever(hu, hv, dw, ca, sa, t)
    else:
        b.add_box(b0 - 0.014, b1 + 0.014, a0 + 0.008, a0 + 0.052, z0 + 0.008, z1 - 0.054, casing_mat)
        b.add_box(b0 - 0.014, b1 + 0.014, a1 - 0.052, a1 - 0.008, z0 + 0.008, z1 - 0.054, casing_mat)
        b.add_box(b0 - 0.014, b1 + 0.014, a0 + 0.008, a1 - 0.008, z1 - 0.050, z1 - 0.008, casing_mat)
        if ajar_deg >= 0:
            dw = (a1 - a0) - 0.12
            hu, hv = (b1 if swing > 0 else b0), a0 + 0.06
            ang = math.radians(90.0 - ajar_deg * swing)
            ca, sa = math.cos(ang), math.sin(ang)
            t = 0.044
            b.add_prism([(hu, hv), (hu + dw * ca, hv + dw * sa),
                         (hu + dw * ca - t * sa, hv + dw * sa + t * ca), (hu - t * sa, hv + t * ca)],
                        z0 + 0.014, z1 - 0.062, door_mat)
            _lever(hu, hv, dw, ca, sa, t)


def add_restroom_suite(b: UVBuilder, g_b: UVBuilder, coll: bpy.types.Collection, root: bpy.types.Object,
                       u0: float, u1: float, v0: float, v1: float, z0: float, z_ceil: float, tag: str):
    """Complete tiled ADA public restroom w/ subway-tile wainscot, 2-sink carved vanity, reflective mirror & 2 toilet stalls."""
    b.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z0 + 0.008, z0 + 0.022, "BCC_Tile_Bath")
    # Glazed horizontal subway-tile wainscot along North & East walls (cleanly clear of floor & doorway!)
    b.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.028, v1 - 0.010, z0 + 0.030, z0 + 1.48, "BCC_Subway_Tile")
    b.add_box(u1 - 0.028, u1 - 0.010, v0 + 0.02, v1 - 0.032, z0 + 0.030, z0 + 1.48, "BCC_Subway_Tile")
    # Double carved recessed porcelain sink vanity along North wall (v1 - 0.62 .. v1 - 0.04)
    vu0, vu1 = u0 + 0.25, u0 + 2.25
    vv0, vv1 = v1 - 0.62, v1 - 0.04
    b.add_box(vu0 + 0.06, vu1 - 0.06, vv0 + 0.05, vv1 - 0.02, z0 + 0.028, z0 + 0.12, "BCC_Iron_Black")
    b.add_box(vu0, vu1, vv0, vv1, z0 + 0.128, z0 + 0.68, "BCC_Wood_Oak")
    # Carved 2-basin countertop slab (basins at vu0+0.50 and vu0+1.50)
    b.add_box(vu0, vu1, vv0 - 0.01, vv0 + 0.10, z0 + 0.82, z0 + 0.87, "BCC_Porcelain")
    b.add_box(vu0, vu1, vv1 - 0.12, vv1 + 0.01, z0 + 0.82, z0 + 0.87, "BCC_Porcelain")
    b.add_box(vu0, vu0 + 0.30, vv0 + 0.104, vv1 - 0.124, z0 + 0.82, z0 + 0.87, "BCC_Porcelain")
    b.add_box(vu0 + 0.70, vu0 + 1.30, vv0 + 0.104, vv1 - 0.124, z0 + 0.82, z0 + 0.87, "BCC_Porcelain")
    b.add_box(vu0 + 1.70, vu1, vv0 + 0.104, vv1 - 0.124, z0 + 0.82, z0 + 0.87, "BCC_Porcelain")
    b.add_box(vu0, vu1, vv0, vv0 + 0.034, z0 + 0.688, z0 + 0.812, "BCC_Wood_Oak")  # Front apron
    # 4 Recessed Shaker cabinet door panels & dark-bronze bar pulls along oak vanity front!
    dw_v = (vu1 - vu0 - 0.10) / 4.0
    for di in range(4):
        du0 = vu0 + 0.05 + di * dw_v + 0.015
        du1 = vu0 + 0.05 + (di + 1) * dw_v - 0.015
        b.add_box(du0, du1, vv0 - 0.014, vv0 - 0.004, z0 + 0.16, z0 + 0.64, "BCC_Wood_Walnut")
        b.add_box(du0 + 0.035, du1 - 0.035, vv0 - 0.022, vv0 - 0.016, z0 + 0.20, z0 + 0.60, "BCC_Wood_Oak")
        pu = du1 - 0.055 if di % 2 == 0 else du0 + 0.055
        b.add_box(pu - 0.008, pu + 0.008, vv0 - 0.042, vv0 - 0.024, z0 + 0.48, z0 + 0.60, "BCC_Bronze_Dark")
    for bc in (vu0 + 0.50, vu0 + 1.50):
        # Recessed porcelain basin bottom & walls + drain + curved chrome gooseneck faucet!
        b.add_box(bc - 0.195, bc + 0.195, vv0 + 0.11, vv1 - 0.13, z0 + 0.70, z0 + 0.73, "BCC_Porcelain")
        b.add_cyl(bc, 0.5 * (vv0 + vv1), z0 + 0.736, z0 + 0.744, 0.028, 0.028, 12, "BCC_Iron_Black")
        b.add_cyl(bc, vv1 - 0.06, z0 + 0.878, z0 + 1.05, 0.014, 0.012, 12, "BCC_Chrome")
        b.add_box(bc - 0.012, bc + 0.012, vv1 - 0.21, vv1 - 0.06, z0 + 1.04, z0 + 1.064, "BCC_Chrome")
        b.add_cyl(bc, vv1 - 0.20, z0 + 0.98, z0 + 1.038, 0.012, 0.014, 12, "BCC_Chrome")
    # Framed true-metallic vanity mirror & linear vanity luminaire
    b.add_box(vu0 + 0.08, vu1 - 0.08, v1 - 0.065, v1 - 0.036, z0 + 1.12, z0 + 2.02, "BCC_Bronze_Dark")
    b.add_box(vu0 + 0.14, vu1 - 0.14, v1 - 0.078, v1 - 0.068, z0 + 1.18, z0 + 1.96, "BCC_Mirror")
    b.add_box(vu0 + 0.35, vu1 - 0.35, v1 - 0.10, v1 - 0.04, z0 + 2.12, z0 + 2.20, "BCC_Light_Cool")
    # 2 Commercial Toilet Stalls along East wall (dark-bronze partitions, trimmed overhead headrail strictly spanning pilasters, hinged doors & porcelain toilets!)
    st_u0 = u1 - 1.65
    sv_min, sv_max = v0 + 0.15, v0 + 0.15
    for si, sv in enumerate((v0 + 0.75, v0 + 2.15)):
        if sv + 0.65 > v1 - 0.68:
            continue
        sv_max = max(sv_max, sv + 0.62)
        b.add_box(u1 - 0.36, u1 - 0.14, sv - 0.20, sv + 0.20, z0 + 0.38, z0 + 0.86, "BCC_Porcelain")
        b.add_cyl(u1 - 0.48, sv, z0 + 0.030, z0 + 0.43, 0.16, 0.19, 18, "BCC_Porcelain")
        # Partition wall & front pilaster + slightly ajar stall door!
        b.add_box(st_u0, u1 - 0.04, sv + 0.62, sv + 0.66, z0 + 0.32, z0 + 1.95, "BCC_Bronze_Dark")
        b.add_box(st_u0, st_u0 + 0.05, sv - 0.60, sv - 0.44, z0 + 0.030, z0 + 2.10, "BCC_Bronze_Dark")
        b.add_box(st_u0, st_u0 + 0.05, sv + 0.44, sv + 0.62, z0 + 0.030, z0 + 2.10, "BCC_Bronze_Dark")
        b.add_box(st_u0 + 0.01, st_u0 + 0.04, sv - 0.42, sv + 0.42, z0 + 0.34, z0 + 1.92, "BCC_Wood_Oak")
    # Overhead stainless stall headrail trimmed cleanly at leftmost & rightmost pilasters (ZERO floating cantilever!)
    b.add_box(st_u0 - 0.01, st_u0 + 0.06, sv_min, sv_max, z0 + 2.11, z0 + 2.16, "BCC_Chrome")
    add_ceiling_troffer(b, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil, 0.60, 0.60, "BCC_Light_Cool")
    add_fixture_light(coll, root, f"L_Bath_{tag}", 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil - 0.14, 0.65, 0.65, 160.0, (0.95, 0.98, 1.0))


# ---------------------------------------------------------------------------
# 7. COMPLETE WALKABLE 2-LEVEL INTERIOR (100% NATIVE CYCLES ILLUMINATION!)
# ---------------------------------------------------------------------------
def build_interior(b: UVBuilder, g_b: UVBuilder, coll: bpy.types.Collection, root: bpy.types.Object):
    in_u0, in_u1 = U_W_MAIN + T_EXT + 0.016, U_E_MAIN - T_EXT - 0.016
    in_v0, in_v1 = V_S_MAIN + T_EXT + 0.016, V_N_MAIN - T_EXT - 0.016
    z1_lo, z1_hi = Z_F1 + 0.008, Z_C1 - 0.008
    z2_lo, z2_hi = Z_F2 + 0.008, Z_C2 - 0.008

    # 7.1 FLOOR 1 SLABS (cleanly partitioned by room finish -> ZERO same/diff-mat overlap!)
    # SW Formal Lounge & NW Wing hardwood oak floor
    b.add_box(in_u0, U_ENT_W - 0.01, in_v0, in_v1, Z_F1 - 0.036, Z_F1, "BCC_Floor_Oak")
    # Central Village Courtyard Lobby & Entry Axis: warm limestone-tile perimeter + dark carpet octagonal field (clear of reception desk!)
    b.add_box(U_ENT_W, 7.40, V_S_VEST + T_EXT + 0.016, V_N_VEST - T_EXT - 0.016, Z_F1 - 0.036, Z_F1, "BCC_Tile_Lobby")
    b.add_cyl(U_ATRIUM, V_ATRIUM, Z_F1 + 0.008, Z_F1 + 0.022, 2.20, 2.20, 8, "BCC_Carpet_Dark", smooth=False, rot_deg=22.5)
    b.add_cyl(U_ATRIUM, V_ATRIUM, Z_F1 + 0.028, Z_F1 + 0.038, 1.10, 1.10, 8, "BCC_Carpet_Ochre", smooth=False, rot_deg=22.5)
    # 1F SE Rotunda Exhibition Gallery floor (8mm clear of closure stone base + continuous curved charcoal baseboard -> ZERO SAT & ZERO light sliver!)
    b.add_cyl(U_ROT, V_ROT, Z_F1 + 0.016, Z_F1 + 0.028, R_ROT_IN + 0.015, R_ROT_IN + 0.015, 36, "BCC_Carpet_Dark")
    for k in range(18):
        aa = math.radians(45.0 - 180.0 * (k / 18.0))
        ab = math.radians(45.0 - 180.0 * ((k + 1) / 18.0))
        r_bb0, r_bb1 = R_ROT_IN - 0.032, R_ROT_IN - 0.006
        b.add_prism([
            (U_ROT + r_bb0 * math.cos(ab), V_ROT + r_bb0 * math.sin(ab)),
            (U_ROT + r_bb1 * math.cos(ab), V_ROT + r_bb1 * math.sin(ab)),
            (U_ROT + r_bb1 * math.cos(aa), V_ROT + r_bb1 * math.sin(aa)),
            (U_ROT + r_bb0 * math.cos(aa), V_ROT + r_bb0 * math.sin(aa)),
        ], Z_F1 + 0.036, Z_F1 + 0.145, "BCC_Wall_GalleryCharcoal")
    # NE Double-Height Multipurpose Performance & Dance Hall: authentic sprung maple hardwood dance floor!
    b.add_box(7.42, in_u1, V_NE_S + T_EXT + 0.016, in_v1, Z_F1 - 0.036, Z_F1, "BCC_Floor_Maple")
    # Bridge floor between Lobby, SE Rotunda & NE Hall (cleanly stops clear of Rotunda!)
    b.add_box(7.42, 12.60, -6.20, V_NE_S + T_EXT + 0.012, Z_F1 - 0.036, Z_F1, "BCC_Tile_Lobby")
    # West Stairwell Tower interior F1 floor slab (u = U_W_STAIR + T_EXT .. in_u0)
    b.add_box(U_W_STAIR + T_EXT + 0.012, in_u0 - 0.004, V_W_STAIR_S + T_EXT + 0.012, V_W_STAIR_N - T_EXT - 0.012, Z_F1 - 0.036, Z_F1, "BCC_Concrete")

    # 7.2 FLOOR 1 CEILINGS & FLOOR 2 SLABS (FLUSH TO EXACT OCTAGONAL BALCONY EDGE -> ZERO FLOATING RAILINGS OR DROP-OFFS!)
    r_rot_fl = R_ROT_IN - 0.02   # 4.60m exact 48-seg Rotunda floor radius
    r_fan = r_rot_fl + 0.032     # 4.632m -> westmost u = 5.730, northmost v = -4.398 (strictly outside 48-seg cylinder!)
    r_bal = R_ATRIUM_IN - 0.10   # exact octagonal balcony rim
    bal_h = r_bal * math.cos(math.radians(22.5))
    bal_s = r_bal * math.sin(math.radians(22.5))
    f2_slabs = [
        (in_u0, -13.20, in_v0, -5.76),                        # SW far-west (cleanly South of enclosed West Stairwell shaft!)
        (in_u0, -13.20, -1.24, in_v1),                        # NW far-west (cleanly North of enclosed West Stairwell shaft!)
        (-13.18, 0.00, in_v0, in_v1),                         # Main West half (SW Library + NW Lab)
        (0.02, U_ENT_W - T_EXT - 0.016, in_v0, -5.95),        # South of atrium West (cleanly clear of entry cheek!)
        (0.02, 2.26, 1.75, in_v1),                            # North of atrium West (F2 offices)
        (2.28, U_ROT - r_fan - 0.008, V_S_VEST + T_EXT + 0.016, -5.95),    # South 2F entry overlook (strictly West of Rotunda fan!)
        (2.28, 7.40, 1.75, V_N_VEST - T_EXT - 0.016),         # North 2F entry overlook gallery!
        (7.42, 13.80, V_ROT + r_fan + 0.008, V_NE_S + T_EXT),              # NE 2F connector (strictly North of Rotunda fan!)
        # Exact perimeter mezzanine decks flush against the 8-sided Octagonal Balcony (ZERO unguarded drop-off!)
        (0.02, U_ATRIUM - bal_h - 0.004, -5.94, 1.74),        # West octagonal balcony deck!
        (U_ATRIUM - bal_h + 0.004, U_ROT - r_fan - 0.008, -5.94, V_ATRIUM - bal_h - 0.004),   # South balcony deck!
        (U_ATRIUM - bal_h + 0.004, 7.40, V_ATRIUM + bal_h + 0.004, 1.74),                     # North balcony deck!
        (U_ATRIUM + bal_h + 0.004, 7.40, V_ROT + r_fan + 0.008, V_ATRIUM + bal_h - 0.004),    # East balcony deck!
    ]
    for rx0, rx1, ry0, ry1 in f2_slabs:
        b.add_box(rx0, rx1, ry0, ry1, Z_C1, Z_C1 + 0.06, "BCC_Ceiling_ACT")
        b.add_box(rx0, rx1, ry0, ry1, Z_C1 + 0.072, Z_F2, "BCC_Floor_Oak")
    # 4 Exact Triangular Balcony Corner Wedges closing square-to-octagon 2F balcony floor & 1F ceiling 100% flush!
    for su, sv in ((1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)):
        tri_b = [
            (U_ATRIUM + su * (bal_h - 0.004), V_ATRIUM + sv * (bal_h - 0.004)),
            (U_ATRIUM + su * (bal_h - 0.004), V_ATRIUM + sv * bal_s),
            (U_ATRIUM + su * bal_s, V_ATRIUM + sv * (bal_h - 0.004)),
        ]
        if su * sv < 0:
            tri_b.reverse()
        b.add_prism(tri_b, Z_C1, Z_C1 + 0.06, "BCC_Ceiling_ACT")
        b.add_prism(tri_b, Z_C1 + 0.072, Z_F2, "BCC_Floor_Oak")
    # Small South-East bridge strip strictly OUTSIDE Rotunda circle (u = 5.73..6.84, v = -5.94..-5.57 -> dist to Rotunda >= 4.69m > 4.60m!)
    b.add_box(U_ROT - r_fan - 0.002, 6.84, -5.94, V_ATRIUM - bal_h - 0.004, Z_C1, Z_C1 + 0.06, "BCC_Ceiling_ACT")
    b.add_box(U_ROT - r_fan - 0.002, 6.84, -5.94, V_ATRIUM - bal_h - 0.004, Z_C1 + 0.072, Z_F2, "BCC_Floor_Oak")

    # Exact non-overlapping radial transition fans filling ONLY the spandrel corners OUTSIDE Rotunda circle (ZERO same-mat Z-fighting!)
    def _add_rotunda_spandrel_fans(z0: float, z1: float, mat_name: str):
        # 1) West-South spandrel (v <= -5.954, u >= U_ROT - r_fan)
        a_ws0 = 180.0
        a_ws1 = math.degrees(math.pi - math.asin(max(-1.0, min(1.0, (-5.954 - V_ROT) / r_fan))))
        piv_ws = (U_ROT - r_fan - 0.002, -5.954)
        for k in range(8):
            aa = math.radians(a_ws1 + (a_ws0 - a_ws1) * (k / 8.0))
            ab = math.radians(a_ws1 + (a_ws0 - a_ws1) * ((k + 1) / 8.0))
            b.add_prism([piv_ws, (U_ROT + r_fan * math.cos(ab), V_ROT + r_fan * math.sin(ab)),
                         (U_ROT + r_fan * math.cos(aa), V_ROT + r_fan * math.sin(aa))], z0, z1, mat_name)
        # 2) North-West spandrel (u >= 7.422, v <= V_ROT + r_fan)
        a_nw0 = math.degrees(math.acos(max(-1.0, min(1.0, (7.422 - U_ROT) / r_fan))))
        piv_nw = (7.422, V_ROT + r_fan + 0.002)
        for k in range(8):
            aa = math.radians(90.0 + (a_nw0 - 90.0) * (k / 8.0))
            ab = math.radians(90.0 + (a_nw0 - 90.0) * ((k + 1) / 8.0))
            b.add_prism([piv_nw, (U_ROT + r_fan * math.cos(ab), V_ROT + r_fan * math.sin(ab)),
                         (U_ROT + r_fan * math.cos(aa), V_ROT + r_fan * math.sin(aa))], z0, z1, mat_name)
        # 3) North-East spandrel (behind diagonal brick chamfer, a in 48..90 deg)
        piv_ne = (13.30, V_ROT + r_fan + 0.002)
        for k in range(8):
            aa = math.radians(48.0 + 42.0 * (k / 8.0))
            ab = math.radians(48.0 + 42.0 * ((k + 1) / 8.0))
            b.add_prism([piv_ne, (U_ROT + r_fan * math.cos(ab), V_ROT + r_fan * math.sin(ab)),
                         (U_ROT + r_fan * math.cos(aa), V_ROT + r_fan * math.sin(aa))], z0, z1, mat_name)

    _add_rotunda_spandrel_fans(Z_C1, Z_C1 + 0.06, "BCC_Ceiling_ACT")
    _add_rotunda_spandrel_fans(Z_C1 + 0.072, Z_F2, "BCC_Floor_Oak")
    # 2F SE Rotunda Reading Room floor slab & 1F Rotunda ceiling (48-seg smooth circle, ZERO overlap w/ spandrel fans!)
    b.add_cyl(U_ROT, V_ROT, Z_C1, Z_C1 + 0.06, r_rot_fl, r_rot_fl, 48, "BCC_Ceiling_ACT")
    b.add_cyl(U_ROT, V_ROT, Z_C1 + 0.072, Z_F2, r_rot_fl, r_rot_fl, 48, "BCC_Floor_Oak")

    # 7.3 FLOOR 2 CEILINGS (airtight around Cupola, West Stair Tower & North Core -> ZERO sky holes!)
    cup_h = R_CUPOLA * math.cos(math.radians(22.5))
    cup_s = R_CUPOLA * math.sin(math.radians(22.5))
    b.add_box(in_u0, 0.00, in_v0, in_v1, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    # Solid finished interior ceilings sealing West Stair Tower & North Central Core shafts 100% airtight!
    b.add_box(U_W_STAIR + T_EXT + 0.008, in_u0 - 0.004, V_W_STAIR_S + T_EXT + 0.008, V_W_STAIR_N - T_EXT - 0.008, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_White")
    b.add_box(U_N_CORE_W + T_EXT + 0.008, U_N_CORE_E - T_EXT - 0.008, in_v1 + 0.004, V_N_CORE - T_EXT - 0.008, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_White")
    b.add_box(0.02, U_N_CORE_E - T_EXT - 0.008, V_N_VEST - T_EXT - 0.012, in_v1, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_box(0.02, U_ROT - r_fan - 0.008, V_S_VEST + T_EXT + 0.016, V_ATRIUM - cup_h, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_box(U_ROT - r_fan - 0.002, 7.40, -5.94, V_ATRIUM - cup_h, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_box(0.02, 7.40, V_ATRIUM + cup_h, V_N_VEST - T_EXT - 0.016, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_box(0.02, U_ATRIUM - cup_h, V_ATRIUM - cup_h + 0.004, V_ATRIUM + cup_h - 0.004, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_box(U_ATRIUM + cup_h, 7.40, V_ATRIUM - cup_h + 0.004, V_ATRIUM + cup_h - 0.004, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    # 4 Exact Triangular ACT Ceiling Corner Seals closing square-to-octagon cupola perimeter!
    for su, sv in ((1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)):
        tri = [
            (U_ATRIUM + su * (cup_h - 0.006), V_ATRIUM + sv * (cup_h - 0.006)),
            (U_ATRIUM + su * (cup_h - 0.006), V_ATRIUM + sv * cup_s),
            (U_ATRIUM + su * cup_s, V_ATRIUM + sv * (cup_h - 0.006)),
        ]
        if su * sv < 0:
            tri.reverse()
        b.add_prism(tri, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    # 2F NE connector ceiling + Rotunda ceiling
    b.add_box(7.42, 13.80, V_ROT + r_fan + 0.008, V_NE_S + T_EXT, Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    _add_rotunda_spandrel_fans(Z_C2, Z_C2 + 0.08, "BCC_Ceiling_ACT")
    b.add_cyl(U_ROT, V_ROT, Z_C2 + 0.45, Z_C2 + 0.55, r_rot_fl, r_rot_fl, 24, "BCC_Ceiling_White")
    # NE Multipurpose Hall double-height acoustic ceiling w/ warm oak acoustic baffles!
    b.add_box(7.42, in_u1, V_NE_S + T_EXT + 0.016, in_v1, Z_C2 + 0.12, Z_C2 + 0.20, "BCC_Ceiling_White")
    for bu in range(8, 17, 2):
        b.add_box(bu - 0.08, bu + 0.08, V_NE_S + 0.65, in_v1 - 0.45, Z_C2 - 0.24, Z_C2 + 0.10, "BCC_Wood_Oak")

    # -------------------------------------------------------------------------
    # 7.4 CENTRAL TWO-STORY OCTAGONAL VILLAGE COURTYARD LOBBY + WROUGHT-IRON 2F BALCONY!
    # -------------------------------------------------------------------------
    # 8 Architectural Warm-Cream Octagonal Atrium Piers rising full 2-story height (non-overlapping pedestal & collar!)
    for oi in range(8):
        ang = math.radians(22.5 + oi * 45.0)
        pu, pv = U_ATRIUM + R_ATRIUM_IN * math.cos(ang), V_ATRIUM + R_ATRIUM_IN * math.sin(ang)
        b.add_box(pu - 0.25, pu + 0.25, pv - 0.25, pv + 0.25, Z_F1 + 0.008, Z_F1 + 0.20, "BCC_Limestone_Trim")
        b.add_box(pu - 0.22, pu + 0.22, pv - 0.22, pv + 0.22, Z_F1 + 0.208, Z_F2 - 0.268, "BCC_Wall_Cream")
        b.add_box(pu - 0.25, pu + 0.25, pv - 0.25, pv + 0.25, Z_F2 - 0.260, Z_F2 + 0.02, "BCC_Wall_Ochre")
        b.add_box(pu - 0.22, pu + 0.22, pv - 0.22, pv + 0.22, Z_F2 + 0.028, Z_C2 - 0.008, "BCC_Wall_Cream")

    # Iconic 2F Black Wrought-Iron Geometric Balcony Guardrail GROUNDED onto solid 2F oak deck w/ flush walnut handrail!
    for oi in range(8):
        a0 = math.radians(22.5 + oi * 45.0)
        a1 = math.radians(22.5 + (oi + 1) * 45.0)
        r_rail = R_ATRIUM_IN - 0.04  # Seated solidly 6cm onto the 2F balcony slab!
        p0 = (U_ATRIUM + r_rail * math.cos(a0), V_ATRIUM + r_rail * math.sin(a0))
        p1 = (U_ATRIUM + r_rail * math.cos(a1), V_ATRIUM + r_rail * math.sin(a1))
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        # Skip thin overlap with piers by starting 0.27m from each pier center
        f0, f1 = 0.27 / L, 1.0 - 0.27 / L
        q0 = (p0[0] + dx * f0, p0[1] + dy * f0)
        q1 = (p0[0] + dx * f1, p0[1] + dy * f1)

        def _rail_bar(za: float, zb: float, hw: float, mat: str):
            b.add_prism([
                (q0[0] - hw * nx, q0[1] - hw * ny), (q1[0] - hw * nx, q1[1] - hw * ny),
                (q1[0] + hw * nx, q1[1] + hw * ny), (q0[0] + hw * nx, q0[1] + hw * ny),
            ], za, zb, mat)

        _rail_bar(Z_F2 + 0.036, Z_F2 + 0.086, 0.032, "BCC_Iron_Black")        # Bottom shoe rail
        _rail_bar(Z_F2 + 0.886, Z_F2 + 0.944, 0.032, "BCC_Iron_Black")        # Upper iron top rail
        _rail_bar(Z_F2 + 0.950, Z_F2 + 1.015, 0.046, "BCC_Wood_Walnut")       # Warm walnut handrail seated FLUSH atop iron rail!
        # 3 Solid steel mounting stanchion posts grounding shoe rail directly into 2F oak balcony slab!
        for tf in (f0 + 0.04, 0.5 * (f0 + f1), f1 - 0.04):
            su, sv = p0[0] + dx * tf, p0[1] + dy * tf
            b.add_box(su - 0.024, su + 0.024, sv - 0.024, sv + 0.024, Z_F2 + 0.006, Z_F2 + 0.032, "BCC_Iron_Black")
        # Dense code-compliant black wrought-iron vertical balusters (<= 0.11m spacing) + decorative brass diamond medallions!
        nb = max(12, int((L - 0.54) / 0.105))
        for k in range(1, nb):
            t = f0 + (f1 - f0) * (k / nb)
            bu, bv = p0[0] + dx * t, p0[1] + dy * t
            b.add_cyl(bu, bv, Z_F2 + 0.092, Z_F2 + 0.880, 0.011, 0.011, 8, "BCC_Iron_Black")
            if k % 5 == 0:
                b.add_ellipsoid(bu, bv, Z_F2 + 0.50, 0.038, 0.038, 0.052, "BCC_Brass", 8, 6)

    # Curved Oak Reception Welcome Desk on West edge of Octagonal Lobby (u = 0.70..1.75, v = -3.40..-0.80)
    b.add_box(0.85, 1.55, -3.35, -0.85, Z_F1 + 0.008, Z_F1 + 1.04, "BCC_Wood_Oak")
    b.add_box(0.80, 1.64, -3.40, -0.80, Z_F1 + 1.048, Z_F1 + 1.10, "BCC_Limestone_Trim")
    add_swivel_chair(b, 0.42, -2.10, Z_F1, -90.0)
    add_framed_graphic(g_b, 1.12, 1.16, -2.40, -1.80, Z_F1 + 1.12, Z_F1 + 1.48, "W", "BCC_IT_Screen", "BCC_Iron_Black", pad=0.018)
    # Potted indoor palms/foliage framing South & North atrium entries + warm native skylight & lobby lights!
    for pu, pv in ((2.65, -8.80), (5.05, -8.80), (2.65, 9.60), (5.05, 9.60)):
        add_potted_plant(b, pu, pv, Z_F1, scale=1.25)
    add_fixture_light(coll, root, "L_Atrium_Skylight", U_ATRIUM, V_ATRIUM, Z_CUP_EAVE - 0.30, 3.2, 3.2, 650.0, (1.0, 0.96, 0.88))
    add_fixture_light(coll, root, "L_Lobby_South", 3.85, -7.80, Z_C1 - 0.14, 1.4, 1.4, 240.0)
    add_fixture_light(coll, root, "L_Lobby_North", 3.85, 6.80, Z_C1 - 0.14, 1.4, 1.4, 240.0)
    add_ceiling_troffer(b, 3.85, -7.80, Z_C1, 0.72, 0.72)
    add_ceiling_troffer(b, 3.85, 6.80, Z_C1, 0.72, 0.72)

    # -------------------------------------------------------------------------
    # 7.5 1F SE ROTUNDA EXHIBITION GALLERY (PHOTO-MATCHED TO int_rotunda_exhibition_gallery.jpg!)
    # -------------------------------------------------------------------------
    # Dark charcoal exhibition entry portal between Lobby and SE Rotunda + header plaque + flanking dark slatted African sconces (int_rotunda_exhibition_gallery.jpg!)
    b.add_box(6.25, 6.65, -7.65, -7.20, Z_F1 + 0.028, Z_C1 - 0.008, "BCC_Wall_Cream")
    b.add_box(8.80, 9.20, -5.05, -4.60, Z_F1 + 0.028, Z_C1 - 0.008, "BCC_Wall_Cream")
    # Twin flanking dark slatted wooden African archway light sconces on the Rotunda entry piers (8mm clear of walnut backbox!)
    for su, sv in ((6.20, -7.16), (8.76, -4.56)):
        b.add_box(su - 0.14, su + 0.10, sv - 0.10, sv + 0.14, Z_F1 + 1.65, Z_F1 + 2.38, "BCC_Wood_Walnut")
        b.add_box(su - 0.16, su + 0.08, sv - 0.08, sv + 0.16, Z_F1 + 1.72, Z_F1 + 2.31, "BCC_Light_Warm")
        for sz in (1.80, 1.94, 2.08, 2.22):
            b.add_box(su - 0.18, su + 0.090, sv - 0.09, sv + 0.18, Z_F1 + sz, Z_F1 + sz + 0.035, "BCC_Bronze_Dark")
    # Diagonal dark-charcoal exhibition archway fascia facing NW toward Lobby (with packed retrospective header!)
    p_g0, p_g1 = (6.65, -7.35), (8.95, -4.95)
    b.add_prism([p_g0, p_g1, (p_g1[0] + 0.30, p_g1[1] - 0.30), (p_g0[0] + 0.30, p_g0[1] - 0.30)],
                Z_F1 + 2.68, Z_C1 - 0.02, "BCC_Wall_GalleryCharcoal")
    # UV-mapped 'THE BLACK CULTURAL CENTER: 50 YEAR RETROSPECTIVE' header plaque (right-reading facing NW toward Lobby!)
    g_b.add_quad([(p_g1[0] - 0.02, p_g1[1] + 0.02, Z_F1 + 2.78), (p_g0[0] - 0.02, p_g0[1] + 0.02, Z_F1 + 2.78),
                  (p_g0[0] - 0.02, p_g0[1] + 0.02, Z_C1 - 0.14), (p_g1[0] - 0.02, p_g1[1] + 0.02, Z_C1 - 0.14)],
                 "BCC_Gallery_Header", [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # ICONIC SUSPENDED OCTAGONAL DARK-FRAMED BACKLIT CEILING COFFER & BRUSHED-BOWL PENDANT (int_rotunda_exhibition_gallery.jpg!)
    b.add_cyl(U_ROT, V_ROT, Z_C1 - 0.24, Z_C1 - 0.02, 2.55, 2.55, 8, "BCC_Wall_GalleryCharcoal", smooth=False, rot_deg=22.5)
    b.add_cyl(U_ROT, V_ROT, Z_C1 - 0.255, Z_C1 - 0.242, 2.28, 2.28, 8, "BCC_Light_Warm", smooth=False, rot_deg=22.5)
    b.add_cyl(U_ROT, V_ROT, Z_C1 - 0.56, Z_C1 - 0.26, 0.16, 0.68, 28, "BCC_Chrome", smooth=True)  # Brushed steel dome bowl!
    # Iconic Golden-Ochre Central Heritage Mural standing between SE Rotunda windows (facing NW!)
    m_ang = math.radians(-45.0)
    mu_c, mv_c = U_ROT + (R_ROT_IN - 0.22) * math.cos(m_ang), V_ROT + (R_ROT_IN - 0.22) * math.sin(m_ang)
    mt_u, mt_v = -math.sin(m_ang), math.cos(m_ang)
    mw_h = 1.38
    b.add_prism([
        (mu_c - mw_h * mt_u, mv_c - mw_h * mt_v), (mu_c + mw_h * mt_u, mv_c + mw_h * mt_v),
        (mu_c + mw_h * mt_u + 0.12 * math.cos(m_ang), mv_c + mw_h * mt_v + 0.12 * math.sin(m_ang)),
        (mu_c - mw_h * mt_u + 0.12 * math.cos(m_ang), mv_c - mw_h * mt_v + 0.12 * math.sin(m_ang)),
    ], Z_F1 + 0.044, Z_F1 + 3.15, "BCC_Wall_GalleryCharcoal")
    g_b.add_quad([
        (mu_c + (mw_h - 0.06) * mt_u - 0.015 * math.cos(m_ang), mv_c + (mw_h - 0.06) * mt_v - 0.015 * math.sin(m_ang), Z_F1 + 0.12),
        (mu_c - (mw_h - 0.06) * mt_u - 0.015 * math.cos(m_ang), mv_c - (mw_h - 0.06) * mt_v - 0.015 * math.sin(m_ang), Z_F1 + 0.12),
        (mu_c - (mw_h - 0.06) * mt_u - 0.015 * math.cos(m_ang), mv_c - (mw_h - 0.06) * mt_v - 0.015 * math.sin(m_ang), Z_F1 + 3.06),
        (mu_c + (mw_h - 0.06) * mt_u - 0.015 * math.cos(m_ang), mv_c + (mw_h - 0.06) * mt_v - 0.015 * math.sin(m_ang), Z_F1 + 3.06),
    ], "BCC_Gallery_Mural", [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # 2 Museum Display Pedestals w/ sculpted African terracotta vessels inside Rotunda Gallery
    for pu, pv in ((U_ROT - 1.45, V_ROT + 0.60), (U_ROT + 0.75, V_ROT + 1.35)):
        b.add_box(pu - 0.34, pu + 0.34, pv - 0.34, pv + 0.34, Z_F1 + 0.028, Z_F1 + 1.06, "BCC_Wall_GalleryCharcoal")
        b.add_ellipsoid(pu, pv, Z_F1 + 1.28, 0.18, 0.18, 0.21, "BCC_Terracotta_Pot", 20, 12)
        b.add_cyl(pu, pv, Z_F1 + 1.46, Z_F1 + 1.56, 0.09, 0.13, 18, "BCC_Terracotta_Pot")
    add_fixture_light(coll, root, "L_F1_Rotunda", U_ROT, V_ROT, Z_C1 - 0.38, 2.4, 2.4, 380.0, (1.0, 0.92, 0.78))

    # -------------------------------------------------------------------------
    # 7.6 NE DOUBLE-HEIGHT MULTIPURPOSE PERFORMANCE & DANCE HALL (u = 7.50..17.10, v = 0.00..13.00!)
    # -------------------------------------------------------------------------
    # Separating wall between Central Lobby & NE Multipurpose Hall at u = 7.42 (full 2-story height w/ wide double entry doors!)
    b.add_wall_v_punched(7.36, 7.54, V_NE_S + 0.15, in_v1, Z_F1 + 0.008, Z_C2 + 0.10,
                         [(2.20, 4.20, Z_F1 + 0.008, Z_F1 + 2.45)], "BCC_Wall_Cream")
    add_cased_door(b, 2.20, 4.20, 7.36, 7.54, Z_F1 + 0.008, Z_F1 + 2.45, axis="V", swing=+1.0, ajar_deg=35.0)
    # Raised hardwood performance stage platform w/ access steps, walnut speaker podium w/ lectern & mic, and dark-oak baseboards!
    b.add_box(8.80, 15.80, 10.10, 12.90, Z_F1 + 0.008, Z_F1 + 0.48, "BCC_Wood_Walnut")
    b.add_box(8.80, 9.80, 9.75, 10.09, Z_F1 + 0.008, Z_F1 + 0.24, "BCC_Wood_Walnut")
    b.add_box(11.95, 12.65, 10.45, 10.95, Z_F1 + 0.488, Z_F1 + 1.56, "BCC_Wood_Oak")
    b.add_box(11.88, 12.72, 10.40, 11.02, Z_F1 + 1.568, Z_F1 + 1.62, "BCC_Wood_Walnut")
    b.add_cyl(12.30, 10.58, Z_F1 + 1.628, Z_F1 + 1.84, 0.008, 0.008, 8, "BCC_Iron_Black")
    b.add_ellipsoid(12.30, 10.58, Z_F1 + 1.86, 0.024, 0.024, 0.032, "BCC_Iron_Black", 8, 6)
    # Continuous dark-oak baseboards along NE Multipurpose Hall walls
    b.add_box(7.55, in_u1 - 0.01, in_v1 - 0.025, in_v1 - 0.006, Z_F1 + 0.008, Z_F1 + 0.14, "BCC_Wood_Walnut")
    b.add_box(in_u1 - 0.025, in_u1 - 0.006, V_NE_S + 0.42, in_v1 - 0.03, Z_F1 + 0.008, Z_F1 + 0.14, "BCC_Wood_Walnut")
    # Iconic Dance Rehearsal Mirror Wall & Oak Ballet Barre along East Multipurpose Wall (Jahari Dance Troupe!)
    b.add_box(in_u1 - 0.06, in_u1 - 0.015, 1.40, 9.40, Z_F1 + 0.42, Z_F1 + 2.75, "BCC_Bronze_Dark")
    b.add_box(in_u1 - 0.072, in_u1 - 0.064, 1.48, 9.32, Z_F1 + 0.50, Z_F1 + 2.67, "BCC_Mirror")
    b.add_box(in_u1 - 0.24, in_u1 - 0.18, 1.60, 9.20, Z_F1 + 1.02, Z_F1 + 1.07, "BCC_Wood_Oak")
    for bv in (2.20, 4.40, 6.60, 8.60):
        b.add_box(in_u1 - 0.21, in_u1 - 0.07, bv - 0.02, bv + 0.02, Z_F1 + 0.99, Z_F1 + 1.02, "BCC_Bronze_Dark")
    # Large framed African Kente & Diaspora murals on North & West walls of Multipurpose Hall!
    add_framed_graphic(g_b, 10.60, 14.00, in_v1 - 0.07, in_v1 - 0.02, Z_F1 + 2.40, Z_F1 + 4.40, "S", "BCC_Artwork_Kente", "BCC_Wood_Walnut")
    add_framed_graphic(g_b, 7.55, 7.61, 5.50, 8.60, Z_F1 + 1.80, Z_F1 + 3.80, "E", "BCC_Artwork_Diaspora", "BCC_Wood_Walnut")
    # Rows of contoured burgundy auditorium/event chairs facing North stage
    for rv in (3.20, 4.60, 6.00, 7.40):
        for ru in (9.20, 10.40, 11.60, 13.00, 14.20):
            add_contoured_chair(b, ru, rv, Z_F1, 180.0, "BCC_Fabric_Burgundy", "BCC_Wood_Oak")
    for lu, lv in ((10.2, 3.8), (14.4, 3.8), (10.2, 9.2), (14.4, 9.2)):
        add_ceiling_troffer(b, lu, lv, Z_C2 + 0.12, 0.95, 0.95)
        add_fixture_light(coll, root, f"L_MPR_{int(lu)}_{int(lv)}", lu, lv, Z_C2 - 0.15, 1.8, 1.8, 420.0)

    # -------------------------------------------------------------------------
    # 7.7 1F SW FORMAL LOUNGE & ART GALLERY + NW OFFICES & 1F ADA RESTROOMS!
    # -------------------------------------------------------------------------
    # Dividing wall separating SW Formal Lounge (v < -4.2) from NW Admin/Restrooms/Corridor (stops cleanly East of enclosed West Stairwell at u = -13.16!)
    b.add_wall_u_punched(-13.16, 0.00, -4.35, -4.18, z1_lo, z1_hi, [
        (-12.60, -11.00, z1_lo, z1_lo + 2.35),  # Corridor doorway to NW suite & West stair
        (-3.20, -1.60, z1_lo, z1_lo + 2.35),    # Wide archway into Formal Lounge
    ], "BCC_Wall_Cream")
    # Dividing wall separating SW Lounge from South Lobby at u = -0.08 (wide cased gallery portal!)
    b.add_wall_v_punched(-0.16, 0.02, in_v0, -4.36, z1_lo, z1_hi, [
        (-10.40, -7.80, z1_lo, z1_lo + 2.65),
    ], "BCC_Wall_Cream")
    add_cased_door(b, -10.40, -7.80, -0.16, 0.02, z1_lo, z1_lo + 2.65, axis="V", ajar_deg=-1.0)
    # Formal Lounge furnishings: woven ochre accent rug, cognac leather sofa, 2 charcoal armchairs, walnut coffee table, 2 glass art vitrines!
    b.add_box(-10.60, -3.40, -11.80, -6.40, Z_F1 + 0.006, Z_F1 + 0.020, "BCC_Carpet_Ochre")
    add_lounge_sofa(b, -7.00, -10.80, Z_F1 + 0.022, 2.35, facing="N", mat_name="BCC_Leather_Cognac", n_cush=3)
    add_lounge_sofa(b, -9.80, -8.80, Z_F1 + 0.022, 1.02, facing="E", mat_name="BCC_Fabric_Charcoal", n_cush=1)
    add_lounge_sofa(b, -4.20, -8.80, Z_F1 + 0.022, 1.02, facing="W", mat_name="BCC_Fabric_Charcoal", n_cush=1)
    b.add_box(-8.00, -6.00, -9.35, -8.25, Z_F1 + 0.42, Z_F1 + 0.47, "BCC_Wood_Walnut")
    # Decorative art books & bronze centerpiece bowl on Formal Lounge coffee table
    b.add_box(-7.55, -7.15, -9.05, -8.72, Z_F1 + 0.476, Z_F1 + 0.515, "BCC_Book_0")
    b.add_box(-7.52, -7.18, -9.02, -8.75, Z_F1 + 0.520, Z_F1 + 0.555, "BCC_Book_2")
    b.add_cyl(-6.60, -8.80, Z_F1 + 0.476, Z_F1 + 0.57, 0.10, 0.18, 20, "BCC_Brass", smooth=True)
    for lu in (-7.90, -6.15):
        for lv in (-9.25, -8.35):
            b.add_box(lu, lu + 0.05, lv, lv + 0.05, Z_F1 + 0.024, Z_F1 + 0.418, "BCC_Wood_Walnut")
    # 2 Museum Artifact Display Vitrines (with 4 slim dark-bronze corner posts -> physically grounded cap!) + Framed Kente & Diaspora Art!
    for vu in (-13.20, -2.10):
        b.add_box(vu - 0.45, vu + 0.45, -10.20, -9.30, Z_F1 + 0.008, Z_F1 + 0.96, "BCC_Wood_Walnut")
        b.add_box(vu - 0.44, vu + 0.44, -10.19, -9.31, Z_F1 + 1.88, Z_F1 + 1.94, "BCC_Bronze_Dark")
        for pu in (vu - 0.42, vu + 0.40):
            for pv in (-10.17, -9.33):
                b.add_box(pu, pu + 0.022, pv, pv + 0.022, Z_F1 + 0.966, Z_F1 + 1.874, "BCC_Bronze_Dark")
        b.add_ellipsoid(vu, -9.75, Z_F1 + 1.24, 0.16, 0.16, 0.24, "BCC_Brass", 18, 12)
    # Continuous dark-walnut baseboards in Formal Lounge (aligned cleanly with u = -13.16 partition!)
    b.add_box(-13.14, -0.20, -4.385, -4.365, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-15.90, -0.20, in_v0 + 0.008, in_v0 + 0.028, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.008, in_u0 + 0.028, in_v0 + 0.032, -5.80, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    add_framed_graphic(g_b, -10.80, -8.40, -4.42, -4.36, Z_F1 + 1.30, Z_F1 + 2.85, "S", "BCC_Artwork_Diaspora", "BCC_Wood_Walnut")
    add_framed_graphic(g_b, -7.80, -5.40, -4.42, -4.36, Z_F1 + 1.30, Z_F1 + 2.85, "S", "BCC_Artwork_Kente", "BCC_Wood_Walnut")
    for lu, lv in ((-11.5, -9.0), (-5.5, -9.0)):
        add_ceiling_troffer(b, lu, lv, Z_C1, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F1_Lounge_{int(abs(lu))}", lu, lv, Z_C1 - 0.14, 1.4, 1.4, 240.0)

    # 1F NW Suite: Performing Arts Rehearsal Studio (u = -15.8..-6.2, v = 0.0..13.0) + 1F ADA Restroom (u = -6.0..-2.2, v = 8.2..13.0)
    b.add_wall_v_punched(-6.15, -5.98, 0.00, in_v1, z1_lo, z1_hi, [(2.80, 4.20, z1_lo, z1_lo + 2.30)], "BCC_Wall_Cream")
    b.add_wall_u_punched(-5.96, -0.16, 8.10, 8.26, z1_lo, z1_hi, [(-5.40, -4.30, z1_lo, z1_lo + 2.20)], "BCC_Wall_Cream")
    b.add_wall_v_punched(-2.30, -2.14, 8.28, in_v1, z1_lo, z1_hi, [], "BCC_Wall_Cream")
    add_cased_door(b, -5.40, -4.30, 8.10, 8.26, z1_lo, z1_lo + 2.20, axis="U", swing=+1.0, ajar_deg=30.0)
    add_framed_graphic(g_b, -4.10, -3.86, 8.06, 8.09, z1_lo + 1.36, z1_lo + 1.66, "S", "BCC_ADA_Restroom", "BCC_Bronze_Dark", pad=0.010)
    add_restroom_suite(b, g_b, coll, root, -5.96, -2.32, 8.28, in_v1, Z_F1, Z_C1, "F1")
    # NW Rehearsal Studio (Black Voices of Inspiration & Haraka Writers): richly furnished & brightly lit!
    b.add_box(-13.80, -10.80, 5.40, 6.80, Z_F1 + 0.72, Z_F1 + 0.77, "BCC_Wood_Oak")
    for lu in (-13.65, -10.95):
        for lv in (5.50, 6.65):
            b.add_box(lu, lu + 0.06, lv, lv + 0.06, Z_F1 + 0.008, Z_F1 + 0.714, "BCC_Wood_Oak")
    for cu in (-13.2, -12.2, -11.2):
        add_contoured_chair(b, cu, 4.85, Z_F1, 0.0)
        add_contoured_chair(b, cu, 7.35, Z_F1, 180.0)
    # 2-Tier Walnut Choral Rehearsal Risers + Burgundy Choir Chairs along North wall of NW Rehearsal Studio!
    b.add_box(-14.60, -8.80, 11.40, 12.80, Z_F1 + 0.008, Z_F1 + 0.36, "BCC_Wood_Walnut")
    b.add_box(-14.60, -8.80, 10.45, 11.39, Z_F1 + 0.008, Z_F1 + 0.18, "BCC_Wood_Walnut")
    for cu in (-13.9, -12.7, -11.5, -10.3, -9.3):
        add_contoured_chair(b, cu, 12.10, Z_F1 + 0.36, 0.0, "BCC_Fabric_Burgundy", "BCC_Wood_Oak")
        add_contoured_chair(b, cu, 10.92, Z_F1 + 0.18, 0.0, "BCC_Fabric_Burgundy", "BCC_Wood_Oak")
    # 4 Black Steel Sheet-Music Stands facing choir risers & piano!
    for mu in (-13.6, -12.2, -10.8, -9.4):
        b.add_cyl(mu, 9.45, Z_F1 + 0.008, Z_F1 + 0.04, 0.14, 0.04, 10, "BCC_Iron_Black")
        b.add_cyl(mu, 9.45, Z_F1 + 0.044, Z_F1 + 1.06, 0.014, 0.014, 8, "BCC_Iron_Black")
        b.add_box(mu - 0.24, mu + 0.24, 9.38, 9.52, Z_F1 + 1.064, Z_F1 + 1.38, "BCC_Iron_Black")
    # Framed Burgundy & Ochre Acoustic Wall Panels + Framed Kente Art + Paneled Sheet-Music Storage Cabinet!
    for av in (3.0, 6.8, 10.6):
        b.add_box(in_u0 + 0.014, in_u0 + 0.064, av - 0.72, av + 0.72, Z_F1 + 1.25, Z_F1 + 2.65, "BCC_Wood_Walnut")
        b.add_box(in_u0 + 0.068, in_u0 + 0.092, av - 0.66, av + 0.66, Z_F1 + 1.31, Z_F1 + 2.59,
                  "BCC_Fabric_Burgundy" if av != 6.8 else "BCC_Wall_Ochre")
    add_framed_graphic(g_b, -11.95, -9.75, in_v1 - 0.07, in_v1 - 0.02, Z_F1 + 1.55, Z_F1 + 2.95, "S", "BCC_Artwork_Kente", "BCC_Wood_Walnut")
    # Paneled Oak Sheet-Music & Percussion Storage Cabinet on East wall South of piano
    b.add_box(-6.75, -6.18, 5.20, 7.60, Z_F1 + 0.008, Z_F1 + 1.95, "BCC_Wood_Oak")
    for dv in (5.35, 6.45):
        b.add_box(-6.775, -6.755, dv, dv + 1.00, Z_F1 + 0.14, Z_F1 + 1.84, "BCC_Wood_Walnut")
        b.add_box(-6.792, -6.780, dv + 0.46, dv + 0.50, Z_F1 + 0.90, Z_F1 + 1.12, "BCC_Bronze_Dark")
    # Upright mahogany rehearsal piano & piano bench along East wall of NW Rehearsal Studio (Black Voices of Inspiration!)
    b.add_box(-6.95, -6.28, 8.80, 10.40, Z_F1 + 0.008, Z_F1 + 1.26, "BCC_Wood_Walnut")
    b.add_box(-7.22, -6.96, 8.84, 10.36, Z_F1 + 0.68, Z_F1 + 0.78, "BCC_Wood_Walnut")
    b.add_box(-7.20, -6.98, 8.92, 10.28, Z_F1 + 0.784, Z_F1 + 0.812, "BCC_Porcelain")
    b.add_box(-7.75, -7.35, 9.15, 10.05, Z_F1 + 0.44, Z_F1 + 0.49, "BCC_Wood_Walnut")
    for blv in (9.20, 9.95):
        b.add_box(-7.70, -7.40, blv, blv + 0.05, Z_F1 + 0.008, Z_F1 + 0.434, "BCC_Wood_Walnut")
    # Continuous dark-walnut baseboards across 1F NW Rehearsal Studio & Central-West Gallery
    b.add_box(in_u0 + 0.008, in_u0 + 0.028, -1.20, in_v1 - 0.03, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.032, -6.18, in_v1 - 0.028, in_v1 - 0.008, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-6.178, -6.156, 4.24, in_v1 - 0.03, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-5.974, -5.952, 4.24, 8.08, Z_F1 + 0.008, Z_F1 + 0.13, "BCC_Wood_Walnut")
    # Central-West 1F Heritage Gallery: slatted oak bench + detailed 4-door museum credenza w/ brass pulls, pottery & art books!
    b.add_box(-4.60, -2.20, 2.60, 3.25, Z_F1 + 0.42, Z_F1 + 0.48, "BCC_Wood_Oak")
    for bu in (-4.45, -2.40):
        b.add_box(bu, bu + 0.08, 2.66, 3.19, Z_F1 + 0.008, Z_F1 + 0.414, "BCC_Wood_Walnut")
    # Detailed 4-door paneled walnut museum credenza (recessed plinth, 4 doors w/ brass pulls, top tabletop & pottery!)
    b.add_box(-5.86, -5.34, 4.86, 7.14, Z_F1 + 0.008, Z_F1 + 0.10, "BCC_Iron_Black")
    b.add_box(-5.90, -5.32, 4.80, 7.20, Z_F1 + 0.106, Z_F1 + 0.82, "BCC_Wood_Walnut")
    b.add_box(-5.92, -5.28, 4.78, 7.22, Z_F1 + 0.826, Z_F1 + 0.87, "BCC_Wood_Oak")
    for ci in range(4):
        cv0 = 4.86 + ci * 0.57
        b.add_box(-5.316, -5.302, cv0 + 0.03, cv0 + 0.53, Z_F1 + 0.15, Z_F1 + 0.77, "BCC_Wood_Oak")
        pv_h = cv0 + 0.46 if ci % 2 == 0 else cv0 + 0.10
        b.add_box(-5.298, -5.282, pv_h - 0.01, pv_h + 0.01, Z_F1 + 0.54, Z_F1 + 0.68, "BCC_Brass")
    # Sculpted African terracotta vase & stacked exhibition catalogs atop credenza!
    b.add_ellipsoid(-5.60, 5.45, Z_F1 + 1.07, 0.15, 0.15, 0.19, "BCC_Terracotta_Pot", 18, 12)
    b.add_cyl(-5.60, 5.45, Z_F1 + 1.24, Z_F1 + 1.33, 0.07, 0.10, 14, "BCC_Terracotta_Pot")
    b.add_box(-5.76, -5.42, 6.20, 6.62, Z_F1 + 0.876, Z_F1 + 0.918, "BCC_Book_0")
    b.add_box(-5.74, -5.44, 6.22, 6.60, Z_F1 + 0.922, Z_F1 + 0.960, "BCC_Book_2")
    add_framed_graphic(g_b, -5.94, -5.90, 5.00, 7.00, Z_F1 + 1.25, Z_F1 + 2.55, "E", "BCC_Artwork_Diaspora", "BCC_Wood_Walnut")
    add_framed_graphic(g_b, -5.94, -5.90, 0.40, 2.30, Z_F1 + 1.25, Z_F1 + 2.55, "E", "BCC_Artwork_Kente", "BCC_Wood_Walnut")
    # Bright balanced lighting across NW Rehearsal Studio (3 troffers) & Central-West Gallery (2 troffers)!
    for lu, lv in ((-13.4, 3.8), (-11.6, 8.8), (-8.4, 6.4), (-3.5, 5.2), (-3.5, 1.0)):
        add_ceiling_troffer(b, lu, lv, Z_C1, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F1_NW_{int(abs(lu))}_{int(lv)}", lu, lv, Z_C1 - 0.14, 1.4, 1.4, 240.0)

    # -------------------------------------------------------------------------
    # 7.8 ENCLOSED CODE-COMPLIANT WEST SWITCHBACK STAIRWELL (u = -17.30..-13.18, v = -5.75..-1.25, F1 <-> F2!)
    # -------------------------------------------------------------------------
    # Full-height continuous fire-rated stairwell enclosure walls (Z_F1..Z_C2 -> wraps slab edge in cream plaster & seals all corners airtight!)
    b.add_wall_u_punched(in_u0, -13.18, -5.76, -5.58, z1_lo, z2_hi, [], "BCC_Wall_Cream")
    b.add_wall_u_punched(in_u0, -13.18, -1.42, -1.24, z1_lo, z2_hi, [], "BCC_Wall_Cream")
    b.add_wall_v_punched(-13.34, -13.18, -5.582, -1.418, z1_lo, z2_hi, [
        (-5.35, -4.15, z1_lo, z1_lo + 2.30),
        (-2.95, -1.75, z2_lo, z2_lo + 2.30),
    ], "BCC_Wall_Cream")
    add_cased_door(b, -5.35, -4.15, -13.34, -13.18, z1_lo, z1_lo + 2.30, axis="V", swing=+1.0, ajar_deg=42.0)
    add_cased_door(b, -2.95, -1.75, -13.34, -13.18, z2_lo, z2_lo + 2.30, axis="V", swing=+1.0, ajar_deg=42.0)

    # True 2-flight U-shaped switchback stair cleanly inside [-17.28..-13.36, -5.56..-1.44]!
    z_mid = 0.5 * (Z_F1 + Z_F2)  # 2.27m exact mid-landing!
    n_fl = 8
    du_st = 2.20 / n_fl
    dz_st = (z_mid - Z_F1) / n_fl
    # Grounded Full-Width West Mid-Landing anchored straight into West Stair Tower walls!
    b.add_box(U_W_STAIR + T_EXT + 0.012, -15.84, -5.54, -1.46, z_mid - 0.18, z_mid - 0.044, "BCC_Concrete")
    b.add_box(U_W_STAIR + T_EXT + 0.012, -15.84, -5.54, -1.46, z_mid - 0.036, z_mid, "BCC_Wood_Oak")
    # 2 Solid steel support columns grounding East corners of mid-landing down to F1 slab!
    for lv_p in (-5.44, -1.56):
        b.add_box(-15.92, -15.84, lv_p - 0.04, lv_p + 0.04, Z_F1 + 0.008, z_mid - 0.186, "BCC_Iron_Black")
    # Flight 1 (Lower): Runs WEST (u = -13.64 -> -15.84) along South half (v = -5.48 .. -3.86), Z_F1 -> z_mid!
    for i in range(n_fl):
        su1 = -13.64 - i * du_st
        su0 = su1 - du_st
        sz1 = Z_F1 + (i + 1) * dz_st
        nose = 0.0 if i == n_fl - 1 else 0.016
        b.add_box(su0, su1, -5.48, -3.86, max(Z_F1 + 0.012, sz1 - dz_st - 0.014), sz1 - 0.044, "BCC_Concrete")
        b.add_box(su0 - nose, su1, -5.48, -3.86, sz1 - 0.036, sz1, "BCC_Wood_Oak")
    b.add_sloped_prism_u(-13.66, Z_F1 - 0.04, Z_F1 + 0.08, -15.82, z_mid - 0.38, z_mid - 0.14, -5.49, -3.85, "BCC_Ceiling_White")
    # Flight 2 (Upper Return): Runs EAST (u = -15.84 -> -13.64) along North half (v = -3.14 .. -1.52), z_mid -> Z_F2!
    for i in range(n_fl):
        su0 = -15.84 + i * du_st
        su1 = su0 + du_st
        sz1 = z_mid + (i + 1) * dz_st
        nose = 0.0 if i == n_fl - 1 else 0.016
        b.add_box(su0, su1, -3.14, -1.52, max(z_mid + 0.012, sz1 - dz_st - 0.014), sz1 - 0.044, "BCC_Concrete")
        b.add_box(su0, su1 + nose, -3.14, -1.52, sz1 - 0.036, sz1, "BCC_Wood_Oak")
    b.add_sloped_prism_u(-15.82, z_mid - 0.34, z_mid - 0.08, -13.66, Z_F2 - 0.44, Z_F2 - 0.14, -3.15, -1.51, "BCC_Ceiling_White")
    # 2F East Landing inside shaft connecting upper flight cleanly to 2F corridor door (u = -13.64..-13.35, v = -5.54..-1.46)!
    b.add_box(-13.64, -13.35, -5.54, -1.46, Z_C1, Z_C1 + 0.06, "BCC_Ceiling_White")
    b.add_box(-13.64, -13.35, -5.54, -1.46, Z_C1 + 0.072, Z_F2, "BCC_Floor_Oak")
    # Grounded steel corner newel posts + sloped steel stringers + handrails + dense vertical balusters along inner stairwell well!
    # Lower flight inner rail (v = -3.80) w/ sloped closed steel stringer grounding 100% of balusters!
    b.add_box(-13.67, -13.61, -3.83, -3.77, Z_F1 + 0.008, Z_F1 + 0.98, "BCC_Iron_Black")
    b.add_box(-15.87, -15.81, -3.83, -3.77, z_mid + 0.008, z_mid + 0.98, "BCC_Iron_Black")
    b.add_sloped_prism_u(-13.64, Z_F1 + 0.010, Z_F1 + 0.130, -15.84, z_mid - 0.120, z_mid + 0.040, -3.848, -3.752, "BCC_Iron_Black")
    b.add_sloped_prism_u(-13.64, Z_F1 + 0.90, Z_F1 + 0.96, -15.84, z_mid + 0.90, z_mid + 0.96, -3.83, -3.77, "BCC_Iron_Black")
    for k in range(1, 18):
        f = k / 18.0
        bu = -13.64 - f * 2.20
        bz = Z_F1 + f * (z_mid - Z_F1)
        z_str_top = (Z_F1 + 0.130) + f * ((z_mid + 0.040) - (Z_F1 + 0.130))
        b.add_cyl(bu, -3.80, z_str_top - 0.020, bz + 0.894, 0.011, 0.011, 8, "BCC_Iron_Black")
    # Upper flight inner rail (v = -3.20) + sloped steel stringer + grounded newel posts at z_mid & Z_F2!
    b.add_box(-15.87, -15.81, -3.23, -3.17, z_mid + 0.008, z_mid + 0.98, "BCC_Iron_Black")
    b.add_box(-13.67, -13.61, -3.23, -3.17, Z_F2 + 0.008, Z_F2 + 0.98, "BCC_Iron_Black")
    b.add_sloped_prism_u(-15.84, z_mid + 0.010, z_mid + 0.130, -13.64, Z_F2 - 0.120, Z_F2 + 0.040, -3.248, -3.152, "BCC_Iron_Black")
    b.add_sloped_prism_u(-15.84, z_mid + 0.90, z_mid + 0.96, -13.64, Z_F2 + 0.90, Z_F2 + 0.96, -3.23, -3.17, "BCC_Iron_Black")
    for k in range(1, 18):
        f = k / 18.0
        bu = -15.84 + f * 2.20
        bz = z_mid + f * (Z_F2 - z_mid)
        z_str_top = (z_mid + 0.130) + f * ((Z_F2 + 0.040) - (z_mid + 0.130))
        b.add_cyl(bu, -3.20, z_str_top - 0.020, bz + 0.894, 0.011, 0.011, 8, "BCC_Iron_Black")
    # 2F Safety Guardrail across open drop-off along South side of 2F East landing (u = -13.64, v = -5.54..-3.20) w/ grounded newels & shoe rail!
    b.add_box(-13.67, -13.61, -5.52, -5.46, Z_F2 + 0.008, Z_F2 + 1.00, "BCC_Iron_Black")
    b.add_box(-13.67, -13.61, -5.45, -3.24, Z_F2 + 0.010, Z_F2 + 0.056, "BCC_Iron_Black")
    b.add_box(-13.67, -13.61, -5.48, -3.22, Z_F2 + 0.94, Z_F2 + 1.00, "BCC_Iron_Black")
    for k in range(1, 20):
        bv = -5.46 + k * (2.22 / 20.0)
        b.add_cyl(-13.64, bv, Z_F2 + 0.062, Z_F2 + 0.934, 0.011, 0.011, 8, "BCC_Iron_Black")
    add_ceiling_troffer(b, -15.20, -3.50, Z_C2, 0.72, 0.72)
    add_fixture_light(coll, root, "L_WestStair", -15.20, -3.50, Z_C2 - 0.16, 1.4, 1.8, 260.0)

    # -------------------------------------------------------------------------
    # 7.9 FLOOR 2: SE ROTUNDA READING ROOM, SW BCC LIBRARY (RM 219), NW COMPUTER LAB (RM 204) & 2F RESTROOM!
    # -------------------------------------------------------------------------
    # 2F SE Rotunda Reading Room (sunlit panoramic curved library reading room w/ pendant ring chandelier & table books!)
    b.add_cyl(U_ROT, V_ROT, Z_F2 + 0.72, Z_F2 + 0.77, 1.35, 1.35, 40, "BCC_Wood_Oak", smooth=True)
    b.add_cyl(U_ROT, V_ROT, Z_F2 + 0.008, Z_F2 + 0.714, 0.24, 0.18, 24, "BCC_Wood_Walnut", smooth=True)
    # Centerpiece brass lamp & stacked hardcover books on 2F Rotunda round conference table!
    b.add_cyl(U_ROT, V_ROT, Z_F2 + 0.776, Z_F2 + 1.16, 0.08, 0.022, 16, "BCC_Brass")
    b.add_cyl(U_ROT, V_ROT, Z_F2 + 1.166, Z_F2 + 1.32, 0.22, 0.11, 18, "BCC_Light_Warm")
    b.add_box(U_ROT - 0.72, U_ROT - 0.36, V_ROT + 0.20, V_ROT + 0.48, Z_F2 + 0.776, Z_F2 + 0.816, "BCC_Book_1")
    b.add_box(U_ROT + 0.38, U_ROT + 0.74, V_ROT - 0.44, V_ROT - 0.18, Z_F2 + 0.776, Z_F2 + 0.816, "BCC_Book_0")
    # Suspended architectural circular ring chandelier in 2F Rotunda ceiling!
    b.add_cyl(U_ROT, V_ROT, Z_C2 + 0.02, Z_C2 + 0.09, 1.25, 1.25, 32, "BCC_Bronze_Dark", smooth=True)
    b.add_cyl(U_ROT, V_ROT, Z_C2 + 0.004, Z_C2 + 0.018, 1.15, 1.15, 32, "BCC_Light_Warm", smooth=True)
    for ang in (0, 60, 120, 180, 240, 300):
        rad = math.radians(ang)
        add_contoured_chair(b, U_ROT + 1.85 * math.cos(rad), V_ROT + 1.85 * math.sin(rad), Z_F2, ang + 90.0, "BCC_Fabric_Burgundy", "BCC_Wood_Oak")
    add_fixture_light(coll, root, "L_F2_Rotunda", U_ROT, V_ROT, Z_C2 - 0.08, 2.2, 2.2, 320.0)

    # 2F SW BCC LIBRARY (Room 219: u = -15.8..0.0, v = -13.4..-4.4 — 6,000+ books & study tables!)
    b.add_wall_u_punched(-13.16, 0.00, -4.35, -4.18, z2_lo, z2_hi, [(-3.20, -1.60, z2_lo, z2_lo + 2.35)], "BCC_Wall_Cream")
    b.add_wall_v_punched(-0.16, 0.02, in_v0, -4.36, z2_lo, z2_hi, [(-9.80, -8.00, z2_lo, z2_lo + 2.40)], "BCC_Wall_Cream")
    add_cased_door(b, -9.80, -8.00, -0.16, 0.02, z2_lo, z2_lo + 2.40, axis="V", swing=-1.0, ajar_deg=45.0)
    # 4 Double-sided floor-to-ceiling oak bookstacks (pulled cleanly clear of South windows -> ZERO window clip!)
    for sv in (-12.00, -10.20, -8.40, -6.60):
        add_bookstack(b, -15.10, -10.20, sv - 0.30, sv + 0.30, Z_F2, Z_F2 + 2.28, n_shelves=6)
    # Continuous dark-walnut baseboards across 2F Library, Computer Lab & Mezzanine!
    b.add_box(-13.14, -0.20, -4.385, -4.365, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-15.90, -0.20, in_v0 + 0.008, in_v0 + 0.028, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.008, in_u0 + 0.028, in_v0 + 0.032, -5.80, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.008, in_u0 + 0.028, -1.20, in_v1 - 0.03, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.032, -6.18, in_v1 - 0.028, in_v1 - 0.008, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-6.178, -6.156, 4.24, in_v1 - 0.03, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    b.add_box(-5.974, -5.952, 4.24, 8.08, Z_F2 + 0.008, Z_F2 + 0.13, "BCC_Wood_Walnut")
    # Clean interior walnut chair-rail molding along 2F exterior walls masking exterior brick/frieze masonry joint at Z=7.25!
    b.add_box(in_u0 + 0.008, -0.20, in_v0 + 0.008, in_v0 + 0.026, 7.22, 7.28, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.008, in_u0 + 0.026, in_v0 + 0.030, -5.80, 7.22, 7.28, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.008, in_u0 + 0.026, -1.20, in_v1 - 0.03, 7.22, 7.28, "BCC_Wood_Walnut")
    b.add_box(in_u0 + 0.030, -6.18, in_v1 - 0.026, in_v1 - 0.008, 7.22, 7.28, "BCC_Wood_Walnut")
    # Library oak reading tables, brass banker's lamps, contoured chairs & circulation desk!
    for tv in (-11.0, -7.2):
        b.add_box(-7.80, -4.40, tv - 0.60, tv + 0.60, Z_F2 + 0.72, Z_F2 + 0.77, "BCC_Wood_Oak")
        for lu in (-7.65, -4.60):
            for lv in (tv - 0.52, tv + 0.47):
                b.add_box(lu, lu + 0.05, lv, lv + 0.05, Z_F2 + 0.008, Z_F2 + 0.716, "BCC_Wood_Oak")
        for cu in (-7.0, -6.1, -5.2):
            add_contoured_chair(b, cu, tv - 0.92, Z_F2, 0.0, "BCC_Fabric_Charcoal", "BCC_Wood_Oak")
            add_contoured_chair(b, cu, tv + 0.92, Z_F2, 180.0, "BCC_Fabric_Charcoal", "BCC_Wood_Oak")
        # Brass library table lamp
        b.add_cyl(-6.10, tv, Z_F2 + 0.778, Z_F2 + 1.12, 0.06, 0.018, 14, "BCC_Brass")
        b.add_cyl(-6.10, tv, Z_F2 + 1.124, Z_F2 + 1.24, 0.16, 0.08, 16, "BCC_Light_Warm")
    # Library circulation desk near East entrance
    b.add_box(-2.40, -1.65, -12.00, -10.20, Z_F2 + 0.008, Z_F2 + 1.02, "BCC_Wood_Oak")
    add_swivel_chair(b, -2.85, -11.10, Z_F2, -90.0)
    for lu, lv in ((-12.6, -9.0), (-6.0, -9.0)):
        add_ceiling_troffer(b, lu, lv, Z_C2, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F2_Lib_{int(abs(lu))}", lu, lv, Z_C2 - 0.14, 1.6, 1.6, 260.0)

    # 2F NW COMPUTER LAB (Room 204: u = -15.8..-6.2, v = 0.0..13.0 — 16 Glowing Purdue ITaP Workstations!)
    b.add_wall_v_punched(-6.15, -5.98, 0.00, in_v1, z2_lo, z2_hi, [(2.80, 4.20, z2_lo, z2_lo + 2.30)], "BCC_Wall_Cream")
    add_cased_door(b, 2.80, 4.20, -6.15, -5.98, z2_lo, z2_lo + 2.30, axis="V", swing=-1.0, ajar_deg=48.0)
    for row_v in (2.40, 5.60, 8.80, 11.40):
        b.add_box(-14.80, -8.00, row_v - 0.42, row_v + 0.42, Z_F2 + 0.72, Z_F2 + 0.765, "BCC_Wood_Oak")
        for lu in (-14.70, -11.40, -8.12):
            b.add_box(lu, lu + 0.06, row_v - 0.36, row_v + 0.36, Z_F2 + 0.008, Z_F2 + 0.716, "BCC_Iron_Black")
        for pc_u in (-14.0, -12.3, -10.6, -8.9):
            b.add_box(pc_u - 0.08, pc_u + 0.08, row_v - 0.22, row_v - 0.08, Z_F2 + 0.77, Z_F2 + 0.79, "BCC_Iron_Black")
            b.add_cyl(pc_u, row_v - 0.16, Z_F2 + 0.792, Z_F2 + 0.94, 0.018, 0.018, 10, "BCC_Iron_Black")
            add_framed_graphic(g_b, pc_u - 0.28, pc_u + 0.28, row_v - 0.17, row_v - 0.135, Z_F2 + 0.88, Z_F2 + 1.22, "N", "BCC_IT_Screen", "BCC_Iron_Black", pad=0.018)
            b.add_box(pc_u - 0.18, pc_u + 0.18, row_v + 0.08, row_v + 0.22, Z_F2 + 0.77, Z_F2 + 0.788, "BCC_Iron_Black")
            add_swivel_chair(b, pc_u, row_v + 0.76, Z_F2, 180.0)
    # Wall whiteboard on East wall of Computer Lab + HP printer table!
    b.add_box(-6.22, -6.16, 6.20, 9.60, Z_F2 + 1.15, Z_F2 + 2.35, "BCC_Bronze_Dark")
    b.add_box(-6.235, -6.224, 6.26, 9.54, Z_F2 + 1.21, Z_F2 + 2.29, "BCC_Porcelain")
    for lu, lv in ((-12.0, 4.0), (-12.0, 9.6), (-8.5, 6.8)):
        add_ceiling_troffer(b, lu, lv, Z_C2, 0.72, 0.72, "BCC_Light_Cool")
        add_fixture_light(coll, root, f"L_F2_Lab_{int(abs(lu))}_{int(lv)}", lu, lv, Z_C2 - 0.14, 1.5, 1.5, 220.0, (0.95, 0.98, 1.0))

    # 2F Tiled ADA Restroom (stacked cleanly above 1F Restroom: u = -5.96..-2.32, v = 8.28..in_v1) + 2F Admin Offices!
    b.add_wall_u_punched(-5.96, -0.16, 8.10, 8.26, z2_lo, z2_hi, [(-5.40, -4.30, z2_lo, z2_lo + 2.20)], "BCC_Wall_Cream")
    b.add_wall_v_punched(-2.30, -2.14, 8.28, in_v1, z2_lo, z2_hi, [], "BCC_Wall_Cream")
    add_cased_door(b, -5.40, -4.30, 8.10, 8.26, z2_lo, z2_lo + 2.20, axis="U", swing=+1.0, ajar_deg=30.0)
    add_restroom_suite(b, g_b, coll, root, -5.96, -2.32, 8.28, in_v1, Z_F2, Z_C2, "F2")
    # 2F Central-West Mezzanine Study Tables & Lounge Seating (eliminating sparse zones on F2 cutaway!)
    for sv in (3.20, 6.10):
        b.add_box(-4.80, -2.00, sv - 0.55, sv + 0.55, Z_F2 + 0.72, Z_F2 + 0.77, "BCC_Wood_Oak")
        for lu in (-4.68, -2.14):
            for lv in (sv - 0.46, sv + 0.41):
                b.add_box(lu, lu + 0.05, lv, lv + 0.05, Z_F2 + 0.008, Z_F2 + 0.714, "BCC_Wood_Oak")
        for cu in (-4.10, -2.70):
            add_contoured_chair(b, cu, sv - 0.88, Z_F2, 0.0, "BCC_Fabric_Charcoal", "BCC_Wood_Oak")
            add_contoured_chair(b, cu, sv + 0.88, Z_F2, 180.0, "BCC_Fabric_Charcoal", "BCC_Wood_Oak")
    add_ceiling_troffer(b, -3.40, 4.65, Z_C2, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F2_Mezz_W", -3.40, 4.65, Z_C2 - 0.14, 1.4, 1.4, 220.0)
    # 2F South & North Atrium Gallery Overlook Lighting
    add_ceiling_troffer(b, 3.85, -7.80, Z_C2, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F2_Gallery_S", 3.85, -7.80, Z_C2 - 0.14, 1.4, 1.4, 210.0)
    add_ceiling_troffer(b, 3.85, 6.80, Z_C2, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F2_Gallery_N", 3.85, 6.80, Z_C2 - 0.14, 1.4, 1.4, 210.0)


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

    ext_b = UVBuilder("BCC_Exterior")
    int_b = UVBuilder("BCC_Interior")
    gfx_b = UVBuilder("BCC_Graphics")

    build_exterior(ext_b, gfx_b)
    build_interior(int_b, gfx_b, coll, root)

    ext_b.to_object(coll, root)
    int_b.to_object(coll, root)
    gfx_b.to_object(coll, root)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_abs = os.path.abspath(OUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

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
    print(json.dumps({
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
    }, indent=2))


if __name__ == "__main__":
    main()
