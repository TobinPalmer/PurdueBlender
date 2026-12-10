"""
Second-Pass Museum-Grade Builder for R216 — Purdue University Evans Scholars House
(massing_house_301841610_b6ad6ed, 1001 Hilltop Drive, West Lafayette, IN 47906)
Purdue GIS FID 631 (SOES, Extrution = 31 ft = 9.45 m), OSM Way 301841610.

Verified against all 4 Microsoft Bing Bird's Eye z21 obliques, Google z20 / Esri z19 aerials,
and Purdue GIS FID 631:
  - 2 full stories of deep warm red-russet brick (Z_EAVE=6.48m, Z_RIDGE=9.45m)
  - Iconic East Classical Gable Portico facing Hilltop Dr w/ white triangular pediment,
    packed-RGBA Round Evans Scholars Crest, brick corner piers, 4 white Tuscan columns & balustrades
  - Iconic white louvered cupola w/ spun-gold dome & brass finial crowning East cross-ridge
  - Tall NE exterior red-brick fireplace chimney w/ stone medallion plaque
  - South parking-lot curved dark Evans-green barrel entry awning + 3 walkways
  - North golf-course rear long Evans-green terrace awning, raised NW concrete patio deck & 4 HVAC units
  - Complete walkable 2-story collegiate interior (East Trophy Foyer, NE Fireside Great Room,
    SE Study Library, Formal Dining/Chapter Hall, Game Lounge w/ Billiards, 1F Powder Room,
    Commercial Kitchen w/ recessed hollow 3-comp sink, Director's Suite, Laundry, 2F Overlook,
    12 furnished Scholars' Bedrooms & 2 boutique Communal Spa Bathrooms w/ recessed hollow sinks).
"""

import bpy
import bmesh
import math
import os
import struct
import zlib
from mathutils import Vector, Matrix

# ==============================================================================
# 1. CONTRACT & EXACT GIS FOOTPRINT CONSTANTS (local_coordinates: true)
# ==============================================================================
ASSET_ID = "massing_house_301841610_b6ad6ed"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"

# Exact GIS azimuth rotation (-0.3805 rad = -21.801 deg)
THETA = -0.3805
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Exact orthogonal H-plan footprint in building-aligned (u, v) meters
U_W_OUT, U_W_IN = -24.15, -14.94      # West cross-wing (9.21 m wide)
U_E_IN, U_E_OUT = 13.71, 22.88        # East cross-wing (9.17 m wide)
U_PORT_E = 25.96                      # East formal pedimented portico projection (3.08 m deep)

V_W_S, V_W_N = -12.86, 12.53          # West wing S..N (25.39 m)
V_C_S, V_C_N = -8.00, 7.62            # Central spine S..N (15.62 m)
V_E_S, V_E_N = -11.82, 11.97          # East wing S..N (23.79 m)
V_PORT_S, V_PORT_N = -3.99, 8.17      # East portico S..N (12.16 m, center V=+2.09)
V_PORT_C = 0.5 * (V_PORT_S + V_PORT_N)  # +2.09

# Exact ridge axes
U_RIDGE_W = 0.5 * (U_W_OUT + U_W_IN)  # -19.545
U_RIDGE_E = 0.5 * (U_E_IN + U_E_OUT)  # +18.295
V_RIDGE_C = 0.5 * (V_C_S + V_C_N)     # -0.190

# Vertical architectural datum (meters; Z=0.00 grade, Z_RIDGE=9.45m matching GIS 31 ft!)
Z_GRADE = 0.00
Z_PLINTH = 0.36
Z_1_FLR = 0.36
Z_1_CLG = 3.36
Z_2_FLR = 3.64
Z_2_CLG = 6.32
Z_EAVE = 6.48
Z_RIDGE = 9.45
ROOF_OV = 0.45

WALL_T = 0.34
INT_T = 0.14

# Standard 2-story Georgian/Colonial window vertical bands
W1_RECT = (0.98, 2.58)
W2_RECT = (4.36, 5.76)
HW1 = 0.58   # 1.16 m wide 1F windows
HW2 = 0.54   # 1.08 m wide 2F windows

# Exact 18-vertex closed GIS main building footprint (excluding open East portico deck)
MAIN_FOOTPRINT_UV = [
    (U_W_OUT, V_W_N), (U_W_IN, V_W_N), (U_W_IN, V_C_N),
    (U_E_IN, V_C_N), (U_E_IN, V_E_N), (U_E_OUT, V_E_N),
    (U_E_OUT, V_E_S), (U_E_IN, V_E_S), (U_E_IN, V_C_S),
    (U_W_IN, V_C_S), (U_W_IN, V_W_S), (U_W_OUT, V_W_S),
]


def uv_to_local(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def local_to_uv(x: float, y: float) -> tuple[float, float]:
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)


# ==============================================================================
# 2. PACKED RGBA PROCEDURAL ART, CREST, SIGNAGE & RUG TEXTURE GENERATOR
# ==============================================================================
def _pack_rgba_png(name: str, w: int, h: int, pixels_rgba: bytearray) -> bpy.types.Image:
    raw = bytearray()
    stride = w * 4
    for y in range(h - 1, -1, -1):
        raw.append(0)
        raw.extend(pixels_rgba[y * stride:(y + 1) * stride])

    def _chunk(tag: bytes, data: bytes) -> bytes:
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + _chunk(b"IEND", b"")
    tmp_path = f"/tmp/{name}.png"
    with open(tmp_path, "wb") as f:
        f.write(png_bytes)
    img = bpy.data.images.load(tmp_path, check_existing=False)
    img.name = name
    img.pack()
    img.filepath = ""
    img.filepath_raw = ""
    try:
        os.remove(tmp_path)
    except OSError:
        pass
    return img


def _draw_rect(buf, w, h, x0, y0, x1, y1, col):
    r, g, b, a = col
    for y in range(max(0, y0), min(h, y1)):
        row = y * w * 4
        for x in range(max(0, x0), min(w, x1)):
            i = row + x * 4
            buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = a


def _draw_circle(buf, w, h, cx, cy, rad, col):
    r, g, b, a = col
    r2 = rad * rad
    for y in range(max(0, int(cy - rad) - 1), min(h, int(cy + rad) + 2)):
        dy2 = (y - cy) ** 2
        row = y * w * 4
        for x in range(max(0, int(cx - rad) - 1), min(w, int(cx + rad) + 2)):
            if (x - cx) ** 2 + dy2 <= r2:
                i = row + x * 4
                buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = a


def _draw_ring(buf, w, h, cx, cy, r_in, r_out, col):
    r, g, b, a = col
    ri2, ro2 = r_in * r_in, r_out * r_out
    for y in range(max(0, int(cy - r_out) - 1), min(h, int(cy + r_out) + 2)):
        dy2 = (y - cy) ** 2
        row = y * w * 4
        for x in range(max(0, int(cx - r_out) - 1), min(w, int(cx + r_out) + 2)):
            d2 = (x - cx) ** 2 + dy2
            if ri2 <= d2 <= ro2:
                i = row + x * 4
                buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = a


# Minimal crisp 5x7 pixel bitmap font for clean packed-RGBA signage (ZERO FONT datablocks!)
_FONT5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "C": ["01110","10001","10000","10000","10000","10001","01110"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "G": ["01110","10001","10000","10111","10001","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "0": ["01110","10011","10101","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "6": ["01110","10000","10000","11110","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


def _draw_text(buf, w, h, text, cx, cy, scale, col):
    text = text.upper()
    total_w = len(text) * 6 * scale - scale
    x_start = int(cx - total_w // 2)
    y_top = int(cy + (7 * scale) // 2)
    for idx, ch in enumerate(text):
        glyph = _FONT5X7.get(ch, _FONT5X7[" "])
        gx = x_start + idx * 6 * scale
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    px0 = gx + rx * scale
                    py0 = y_top - (ry + 1) * scale
                    _draw_rect(buf, w, h, px0, py0, px0 + scale, py0 + scale, col)


def generate_packed_textures() -> dict[str, bpy.types.Image]:
    imgs = {}
    EVANS_GRN = (14, 72, 44, 255)
    DEEP_GRN  = (8, 48, 28, 255)
    GOLD      = (216, 178, 72, 255)
    CREAM     = (244, 240, 228, 255)
    STONE     = (226, 220, 206, 255)
    CHARCOAL  = (34, 40, 38, 255)

    # 1. Round Pediment Evans Scholars Crest (512x512 — text cleanly inset inside green medallion ring!)
    w, h = 512, 512
    buf = bytearray(w * h * 4)
    _draw_rect(buf, w, h, 0, 0, w, h, EVANS_GRN)
    _draw_circle(buf, w, h, 256, 256, 252, GOLD)
    _draw_circle(buf, w, h, 256, 256, 236, EVANS_GRN)
    _draw_ring(buf, w, h, 256, 256, 214, 224, CREAM)
    # Crossed golden golf clubs emblem + ES monogram + cleanly inset EVANS SCHOLARS / PURDUE 1967
    for t in range(-100, 101):
        _draw_circle(buf, w, h, 256 + t, 256 + int(t * 0.68), 6, GOLD)
        _draw_circle(buf, w, h, 256 + t, 256 - int(t * 0.68), 6, GOLD)
    _draw_circle(buf, w, h, 256, 256, 86, DEEP_GRN)
    _draw_ring(buf, w, h, 256, 256, 80, 88, GOLD)
    _draw_text(buf, w, h, "ES", 256, 258, 10, CREAM)
    _draw_text(buf, w, h, "EVANS SCHOLARS", 256, 378, 3, CREAM)
    _draw_text(buf, w, h, "PURDUE 1967", 256, 134, 3, GOLD)
    imgs["ES_PedimentCrest"] = _pack_rgba_png("Tex_ES_PedimentCrest", w, h, buf)

    # 2. Entry Monument Sign ("EVANS SCHOLARS / 1001 HILLTOP DRIVE", 512x256 — high-contrast bold dark engraving!)
    w, h = 512, 256
    buf = bytearray(w * h * 4)
    ENGRAVE_DARK = (10, 32, 18, 255)
    ENGRAVE_SUB  = (18, 22, 20, 255)
    _draw_rect(buf, w, h, 0, 0, w, h, (232, 226, 212, 255))
    _draw_rect(buf, w, h, 10, 10, w - 10, h - 10, DEEP_GRN)
    _draw_rect(buf, w, h, 24, 24, w - 24, h - 24, (236, 230, 216, 255))
    _draw_rect(buf, w, h, 36, 114, w - 36, 122, GOLD)
    _draw_text(buf, w, h, "EVANS SCHOLARS", 256, 174, 5, ENGRAVE_DARK)
    _draw_text(buf, w, h, "EVANS SCHOLARS", 257, 173, 5, ENGRAVE_DARK)
    _draw_text(buf, w, h, "1001 HILLTOP DRIVE", 256, 74, 4, ENGRAVE_SUB)
    _draw_text(buf, w, h, "1001 HILLTOP DRIVE", 257, 73, 4, ENGRAVE_SUB)
    imgs["ES_MonumentSign"] = _pack_rgba_png("Tex_ES_MonumentSign", w, h, buf)

    # 3. Framed Interior Evans Scholars Crest & Golf Heritage Art (512x384)
    w, h = 512, 384
    buf = bytearray(w * h * 4)
    _draw_rect(buf, w, h, 0, 0, w, h, DEEP_GRN)
    _draw_rect(buf, w, h, 16, 16, w - 16, h - 16, GOLD)
    _draw_rect(buf, w, h, 24, 24, w - 24, h - 24, EVANS_GRN)
    _draw_circle(buf, w, h, 256, 212, 92, GOLD)
    _draw_circle(buf, w, h, 256, 212, 82, DEEP_GRN)
    _draw_text(buf, w, h, "ES", 256, 214, 10, CREAM)
    _draw_text(buf, w, h, "PURDUE EVANS SCHOLARS", 256, 74, 3, GOLD)
    imgs["ES_ArtCrest"] = _pack_rgba_png("Tex_ES_ArtCrest", w, h, buf)

    # 4. Framed Chapter Composite Portrait Board (512x384)
    w, h = 512, 384
    buf = bytearray(w * h * 4)
    _draw_rect(buf, w, h, 0, 0, w, h, (238, 234, 222, 255))
    _draw_rect(buf, w, h, 14, 14, w - 14, h - 14, DEEP_GRN)
    _draw_rect(buf, w, h, 22, 22, w - 22, h - 22, (242, 238, 228, 255))
    _draw_text(buf, w, h, "PURDUE CHAPTER", 256, 336, 3, DEEP_GRN)
    for r_i in range(4):
        for c_i in range(7):
            x0, y0 = 46 + c_i * 62, 42 + r_i * 66
            _draw_rect(buf, w, h, x0, y0, x0 + 44, y0 + 52, (56, 76, 66, 255))
            _draw_circle(buf, w, h, x0 + 22, y0 + 34, 10, (218, 186, 158, 255))
            _draw_rect(buf, w, h, x0 + 9, y0 + 6, x0 + 35, y0 + 22, (26, 56, 40, 255))
    imgs["ES_ArtComposite"] = _pack_rgba_png("Tex_ES_ArtComposite", w, h, buf)

    # 5. Ackerman-Allen Golf Course Fairway Landscape Painting (512x384)
    w, h = 512, 384
    buf = bytearray(w * h * 4)
    for y in range(h):
        row = y * w * 4
        t = y / float(h)
        if y > 175:
            r, g, b = int(172 + 52 * (1 - t)), int(206 + 34 * (1 - t)), int(236 + 14 * (1 - t))
        elif y > 110:
            r, g, b = int(58 + 38 * t), int(124 + 46 * t), int(56 + 18 * t)
        else:
            r, g, b = 38, 102, 46
        for x in range(w):
            i = row + x * 4
            buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = 255
    # Sand bunker + putting green + white flagstick
    _draw_circle(buf, w, h, 140, 128, 34, (232, 222, 188, 255))
    _draw_circle(buf, w, h, 340, 140, 58, (64, 152, 68, 255))
    _draw_rect(buf, w, h, 342, 140, 346, 228, (245, 245, 240, 255))
    _draw_rect(buf, w, h, 346, 206, 376, 226, GOLD)
    for tx, ty, tr in ((78, 198, 30), (124, 192, 26), (436, 198, 34), (476, 190, 24)):
        _draw_rect(buf, w, h, tx - 4, 150, tx + 4, ty, (86, 62, 42, 255))
        _draw_circle(buf, w, h, tx, ty, tr, (36, 94, 44, 255))
    imgs["ES_ArtGolf"] = _pack_rgba_png("Tex_ES_ArtGolf", w, h, buf)

    # 6. Woven Evans Green & Gold Collegiate Area Rug (512x512)
    w, h = 512, 512
    buf = bytearray(w * h * 4)
    _draw_rect(buf, w, h, 0, 0, w, h, CREAM)
    _draw_rect(buf, w, h, 14, 14, w - 14, h - 14, EVANS_GRN)
    _draw_rect(buf, w, h, 44, 44, w - 44, h - 44, GOLD)
    _draw_rect(buf, w, h, 56, 56, w - 56, h - 56, DEEP_GRN)
    _draw_rect(buf, w, h, 68, 68, w - 68, h - 68, (240, 236, 226, 255))
    # Central geometric diamond medallion
    for y in range(148, 364):
        for x in range(148, 364):
            d = abs(x - 256) + abs(y - 256)
            if 82 <= d <= 104:
                i = (y * w + x) * 4
                buf[i:i + 4] = bytes(EVANS_GRN)
            elif 68 <= d < 82:
                i = (y * w + x) * 4
                buf[i:i + 4] = bytes(GOLD)
    _draw_circle(buf, w, h, 256, 256, 40, DEEP_GRN)
    _draw_circle(buf, w, h, 256, 256, 30, CREAM)
    imgs["ES_RugWoven"] = _pack_rgba_png("Tex_ES_RugWoven", w, h, buf)

    return imgs


# ==============================================================================
# 3. MULTI-NODE PBR MATERIALS (0 FLAT 2-NODE SHADERS, PROCEDURAL BUMP ON ALL!)
# ==============================================================================
def _make_pbr(name: str, col_a, col_b, rough: float = 0.55, metal: float = 0.0,
              scale: float = 12.0, bump_str: float = 0.08, brick: bool = False,
              brick_mort=(0.68, 0.65, 0.60, 1.0), brick_scale: float = 5.0,
              brick_w: float = 0.50, brick_h: float = 0.25, mortar_sz: float = 0.020,
              checker: bool = False, checker_scale: float = 3.2,
              wood_wave: bool = False, wood_plank: bool = False) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    use_uv = brick or wood_wave or wood_plank
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])

    if brick:
        bt = nt.nodes.new("ShaderNodeTexBrick")
        bt.offset = 0.5
        bt.inputs["Scale"].default_value = brick_scale
        bt.inputs["Brick Width"].default_value = brick_w
        bt.inputs["Row Height"].default_value = brick_h
        bt.inputs["Mortar Size"].default_value = mortar_sz
        bt.inputs["Mortar Smooth"].default_value = 0.12
        bt.inputs["Color1"].default_value = col_a
        bt.inputs["Color2"].default_value = col_b
        bt.inputs["Mortar"].default_value = brick_mort
        nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = 0.14
        nt.links.new(bt.outputs["Color"], mix.inputs["A"])
        nt.links.new(ns.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.015
        nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    elif wood_plank:
        # Straight oak hardwood floorboards aligned with building UV axes (ZERO wavy diagonal ripples!)
        bt = nt.nodes.new("ShaderNodeTexBrick")
        bt.offset = 0.5
        bt.inputs["Scale"].default_value = 3.2
        bt.inputs["Brick Width"].default_value = 2.6
        bt.inputs["Row Height"].default_value = 0.22
        bt.inputs["Mortar Size"].default_value = 0.008
        bt.inputs["Mortar Smooth"].default_value = 0.10
        bt.inputs["Color1"].default_value = col_a
        bt.inputs["Color2"].default_value = col_b
        bt.inputs["Mortar"].default_value = (col_a[0] * 0.45, col_a[1] * 0.45, col_a[2] * 0.45, 1.0)
        nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
        mp2 = nt.nodes.new("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (1.0, 14.0, 1.0)
        nt.links.new(tc.outputs["UV"], mp2.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 8.0
        ns.inputs["Detail"].default_value = 5.0
        nt.links.new(mp2.outputs["Vector"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = col_a
        cr.color_ramp.elements[1].color = col_b
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = 0.25
        nt.links.new(bt.outputs["Color"], mix.inputs["A"])
        nt.links.new(cr.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.005
        nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    elif checker:
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = checker_scale
        ck.inputs["Color1"].default_value = col_a
        ck.inputs["Color2"].default_value = col_b
        nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
        nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 24.0
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.005
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    elif wood_wave:
        # Fine straight natural furniture wood grain on UV coords (ZERO zebra ripples!)
        mp.inputs["Scale"].default_value = (1.6, 12.0, 1.0)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.62
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = col_a
        cr.color_ramp.elements[1].color = col_b
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = col_a
        cr.color_ramp.elements[1].color = col_b
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_image_mat(name: str, img: bpy.types.Image, rough: float = 0.48, bump_str: float = 0.04) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 45.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_glass(name: str, frosted: bool = False) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.90, 0.94, 0.96, 1.0)
    if frosted:
        # Visibly milky translucent frosted privacy glass (soft daylight transmission + zero clear sightline!)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.42
        bsdf.inputs["Transmission Weight"].default_value = 0.55
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 80.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.08
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        mx2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
        nt.links.new(bsdf.outputs["BSDF"], mx2.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
        nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
        return m
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.93, 0.97, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.48
    mx1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mx1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx1.inputs[2])
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(mx1.outputs["Shader"], mx2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_emissive(name: str, col, strength: float = 4.5) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Emission Color"].default_value = col
    bsdf.inputs["Emission Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 28.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    imgs = generate_packed_textures()
    mats = {}
    # Exterior masonry, roof, trim & authentic deep Evans forest-green signature accents
    mats["ES_RedBrick"]     = _make_pbr("ES_RedBrick", (0.16, 0.036, 0.022, 1), (0.27, 0.068, 0.038, 1), 0.80, 0.0, 12.0, 0.18, brick=True, brick_mort=(0.46, 0.43, 0.38, 1), brick_scale=7.5, brick_w=0.52, brick_h=0.22, mortar_sz=0.016)
    mats["ES_ShingleRoof"]  = _make_pbr("ES_ShingleRoof", (0.040, 0.044, 0.050, 1), (0.076, 0.082, 0.090, 1), 0.86, 0.0, 18.0, 0.28, brick=True, brick_mort=(0.018, 0.020, 0.024, 1), brick_scale=6.5, brick_w=0.60, brick_h=0.28, mortar_sz=0.024)
    mats["ES_Limestone"]    = _make_pbr("ES_Limestone", (0.68, 0.65, 0.58, 1), (0.78, 0.75, 0.68, 1), 0.72, 0.0, 10.0, 0.08)
    mats["ES_Concrete"]     = _make_pbr("ES_Concrete", (0.54, 0.53, 0.50, 1), (0.64, 0.63, 0.60, 1), 0.84, 0.0, 8.0, 0.10)
    mats["ES_WhiteTrim"]    = _make_pbr("ES_WhiteTrim", (0.84, 0.83, 0.80, 1), (0.91, 0.90, 0.87, 1), 0.42, 0.0, 18.0, 0.03)
    mats["ES_EvansGreen"]   = _make_pbr("ES_EvansGreen", (0.005, 0.034, 0.014, 1), (0.009, 0.052, 0.020, 1), 0.52, 0.0, 18.0, 0.06)
    mats["ES_AwningGreen"]  = _make_pbr("ES_AwningGreen", (0.004, 0.032, 0.013, 1), (0.008, 0.048, 0.019, 1), 0.70, 0.0, 28.0, 0.08)
    mats["ES_GoldDome"]     = _make_pbr("ES_GoldDome", (0.78, 0.59, 0.18, 1), (0.92, 0.74, 0.26, 1), 0.22, 0.92, 16.0, 0.03)
    mats["ES_Brass"]        = _make_pbr("ES_Brass", (0.72, 0.55, 0.22, 1), (0.86, 0.68, 0.30, 1), 0.25, 0.88, 22.0, 0.03)
    mats["ES_DarkIron"]     = _make_pbr("ES_DarkIron", (0.045, 0.048, 0.052, 1), (0.075, 0.080, 0.085, 1), 0.44, 0.78, 20.0, 0.06)
    mats["ES_CastIron"]     = _make_pbr("ES_CastIron", (0.035, 0.036, 0.038, 1), (0.062, 0.065, 0.068, 1), 0.56, 0.72, 24.0, 0.10)
    mats["ES_VentMetal"]    = _make_pbr("ES_VentMetal", (0.48, 0.50, 0.52, 1), (0.62, 0.64, 0.66, 1), 0.36, 0.80, 18.0, 0.05)
    mats["ES_HVACGrey"]     = _make_pbr("ES_HVACGrey", (0.28, 0.30, 0.31, 1), (0.38, 0.40, 0.42, 1), 0.52, 0.55, 18.0, 0.08)
    mats["ES_Terracotta"]   = _make_pbr("ES_Terracotta", (0.36, 0.13, 0.07, 1), (0.48, 0.18, 0.10, 1), 0.76, 0.0, 12.0, 0.12)
    mats["ES_ShrubLeaf"]    = _make_pbr("ES_ShrubLeaf", (0.012, 0.048, 0.014, 1), (0.028, 0.092, 0.024, 1), 0.80, 0.0, 26.0, 0.20)
    mats["ES_Mulch"]        = _make_pbr("ES_Mulch", (0.075, 0.045, 0.028, 1), (0.125, 0.078, 0.048, 1), 0.92, 0.0, 22.0, 0.22)
    mats["ES_FlagRed"]      = _make_pbr("ES_FlagRed", (0.50, 0.04, 0.05, 1), (0.62, 0.06, 0.07, 1), 0.76, 0.0, 28.0, 0.05)
    mats["ES_FlagNavy"]     = _make_pbr("ES_FlagNavy", (0.03, 0.06, 0.18, 1), (0.05, 0.09, 0.25, 1), 0.76, 0.0, 28.0, 0.05)

    # Glazing & Emissives
    mats["ES_Glass"]        = _make_glass("ES_Glass", frosted=False)
    mats["ES_FrostedGlass"] = _make_glass("ES_FrostedGlass", frosted=True)
    mats["ES_LampWarm"]     = _make_emissive("ES_LampWarm", (1.0, 0.94, 0.80, 1.0), 4.5)
    mats["ES_Mirror"]       = _make_pbr("ES_Mirror", (0.86, 0.89, 0.91, 1), (0.92, 0.94, 0.96, 1), 0.03, 0.96, 30.0, 0.005)
    mats["ES_ScreenDark"]   = _make_pbr("ES_ScreenDark", (0.018, 0.020, 0.024, 1), (0.032, 0.036, 0.042, 1), 0.12, 0.10, 24.0, 0.01)

    # Interior architecture & millwork
    mats["ES_PlasterWall"]   = _make_pbr("ES_PlasterWall", (0.83, 0.81, 0.76, 1), (0.88, 0.86, 0.82, 1), 0.74, 0.0, 14.0, 0.03)
    mats["ES_DiningWall"]    = _make_pbr("ES_DiningWall", (0.76, 0.80, 0.75, 1), (0.82, 0.85, 0.81, 1), 0.72, 0.0, 14.0, 0.03)
    mats["ES_LoungeWall"]    = _make_pbr("ES_LoungeWall", (0.80, 0.78, 0.72, 1), (0.86, 0.84, 0.78, 1), 0.72, 0.0, 14.0, 0.03)
    mats["ES_PlasterCeiling"]= _make_pbr("ES_PlasterCeiling", (0.90, 0.89, 0.87, 1), (0.94, 0.93, 0.91, 1), 0.82, 0.0, 16.0, 0.02)
    mats["ES_Wainscot"]      = _make_pbr("ES_Wainscot", (0.86, 0.85, 0.82, 1), (0.92, 0.91, 0.88, 1), 0.44, 0.0, 18.0, 0.03)
    mats["ES_OakFloor"]      = _make_pbr("ES_OakFloor", (0.32, 0.19, 0.095, 1), (0.45, 0.28, 0.145, 1), 0.40, 0.0, 8.0, 0.04, wood_plank=True)
    mats["ES_WarmOak"]       = _make_pbr("ES_WarmOak", (0.42, 0.27, 0.14, 1), (0.55, 0.37, 0.21, 1), 0.38, 0.0, 9.0, 0.04, wood_wave=True)
    mats["ES_Walnut"]        = _make_pbr("ES_Walnut", (0.14, 0.078, 0.040, 1), (0.23, 0.128, 0.068, 1), 0.34, 0.0, 10.0, 0.04, wood_wave=True)
    mats["ES_Mahogany"]      = _make_pbr("ES_Mahogany", (0.22, 0.082, 0.046, 1), (0.32, 0.128, 0.074, 1), 0.32, 0.0, 10.0, 0.04, wood_wave=True)
    mats["ES_CheckeredMarble"]= _make_pbr("ES_CheckeredMarble", (0.86, 0.85, 0.82, 1), (0.10, 0.18, 0.14, 1), 0.26, 0.0, 22.0, 0.02, checker=True, checker_scale=2.4)
    mats["ES_KitchenTile"]   = _make_pbr("ES_KitchenTile", (0.76, 0.75, 0.72, 1), (0.83, 0.82, 0.79, 1), 0.46, 0.0, 12.0, 0.05, brick=True, brick_mort=(0.56, 0.55, 0.52, 1), brick_scale=4.5, brick_w=0.45, brick_h=0.45, mortar_sz=0.018)
    mats["ES_BathTile"]      = _make_pbr("ES_BathTile", (0.86, 0.87, 0.86, 1), (0.92, 0.93, 0.92, 1), 0.30, 0.0, 16.0, 0.04, brick=True, brick_mort=(0.68, 0.70, 0.69, 1), brick_scale=5.2, brick_w=0.42, brick_h=0.42, mortar_sz=0.016)
    mats["ES_SubwayTile"]    = _make_pbr("ES_SubwayTile", (0.90, 0.91, 0.90, 1), (0.95, 0.96, 0.95, 1), 0.22, 0.0, 18.0, 0.05, brick=True, brick_mort=(0.64, 0.66, 0.65, 1), brick_scale=8.0, brick_w=0.52, brick_h=0.22, mortar_sz=0.018)
    mats["ES_MarbleWhite"]   = _make_pbr("ES_MarbleWhite", (0.82, 0.82, 0.80, 1), (0.93, 0.93, 0.91, 1), 0.20, 0.0, 6.0, 0.02)
    mats["ES_MarbleDark"]    = _make_pbr("ES_MarbleDark", (0.10, 0.16, 0.13, 1), (0.18, 0.26, 0.21, 1), 0.22, 0.0, 7.0, 0.02)
    mats["ES_Porcelain"]     = _make_pbr("ES_Porcelain", (0.92, 0.93, 0.93, 1), (0.97, 0.97, 0.97, 1), 0.14, 0.0, 24.0, 0.01)
    mats["ES_Stainless"]     = _make_pbr("ES_Stainless", (0.64, 0.66, 0.68, 1), (0.76, 0.78, 0.80, 1), 0.26, 0.88, 22.0, 0.03)
    mats["ES_Chrome"]        = _make_pbr("ES_Chrome", (0.80, 0.82, 0.84, 1), (0.92, 0.93, 0.95, 1), 0.10, 0.96, 26.0, 0.01)
    mats["ES_StallDivider"]  = _make_pbr("ES_StallDivider", (0.78, 0.80, 0.79, 1), (0.84, 0.86, 0.85, 1), 0.42, 0.0, 18.0, 0.03)
    mats["ES_Firebrick"]     = _make_pbr("ES_Firebrick", (0.20, 0.085, 0.052, 1), (0.30, 0.125, 0.075, 1), 0.88, 0.0, 12.0, 0.20, brick=True, brick_mort=(0.12, 0.10, 0.09, 1), brick_scale=8.5, brick_w=0.52, brick_h=0.22, mortar_sz=0.018)
    mats["ES_FireLog"]       = _make_pbr("ES_FireLog", (0.11, 0.065, 0.038, 1), (0.18, 0.105, 0.062, 1), 0.86, 0.0, 16.0, 0.18, wood_wave=True)

    # Upholstery, felt, linens, books & laundry props
    mats["ES_SofaGreen"]     = _make_pbr("ES_SofaGreen", (0.038, 0.175, 0.098, 1), (0.062, 0.235, 0.132, 1), 0.82, 0.0, 30.0, 0.07)
    mats["ES_SofaCamel"]     = _make_pbr("ES_SofaCamel", (0.42, 0.26, 0.13, 1), (0.54, 0.35, 0.19, 1), 0.62, 0.0, 22.0, 0.05)
    mats["ES_SofaCream"]     = _make_pbr("ES_SofaCream", (0.78, 0.75, 0.68, 1), (0.86, 0.83, 0.77, 1), 0.84, 0.0, 30.0, 0.06)
    mats["ES_GoldAccent"]    = _make_pbr("ES_GoldAccent", (0.68, 0.52, 0.16, 1), (0.80, 0.64, 0.24, 1), 0.74, 0.0, 28.0, 0.05)
    mats["ES_PoolFelt"]      = _make_pbr("ES_PoolFelt", (0.025, 0.24, 0.11, 1), (0.042, 0.31, 0.15, 1), 0.90, 0.0, 36.0, 0.06)
    mats["ES_CarpetCream"]   = _make_pbr("ES_CarpetCream", (0.76, 0.73, 0.66, 1), (0.83, 0.80, 0.74, 1), 0.90, 0.0, 38.0, 0.08)
    mats["ES_BedSheet"]      = _make_pbr("ES_BedSheet", (0.88, 0.87, 0.84, 1), (0.94, 0.93, 0.91, 1), 0.84, 0.0, 30.0, 0.04)
    mats["ES_BedGreen"]      = _make_pbr("ES_BedGreen", (0.06, 0.22, 0.13, 1), (0.10, 0.29, 0.18, 1), 0.84, 0.0, 30.0, 0.05)
    mats["ES_BedNavy"]       = _make_pbr("ES_BedNavy", (0.06, 0.11, 0.24, 1), (0.10, 0.17, 0.34, 1), 0.84, 0.0, 30.0, 0.05)
    mats["ES_BedSage"]       = _make_pbr("ES_BedSage", (0.28, 0.42, 0.32, 1), (0.36, 0.51, 0.41, 1), 0.84, 0.0, 30.0, 0.05)
    mats["ES_BedCream"]      = _make_pbr("ES_BedCream", (0.78, 0.75, 0.68, 1), (0.86, 0.83, 0.77, 1), 0.84, 0.0, 30.0, 0.05)
    mats["ES_BedBlush"]      = _make_pbr("ES_BedBlush", (0.62, 0.42, 0.36, 1), (0.72, 0.52, 0.46, 1), 0.84, 0.0, 30.0, 0.05)
    mats["ES_PlantLeaf"]     = _make_pbr("ES_PlantLeaf", (0.05, 0.20, 0.06, 1), (0.10, 0.30, 0.10, 1), 0.64, 0.0, 22.0, 0.08)
    mats["ES_BookGreen"]     = _make_pbr("ES_BookGreen", (0.04, 0.19, 0.10, 1), (0.07, 0.26, 0.14, 1), 0.62, 0.0, 24.0, 0.04)
    mats["ES_BookGold"]      = _make_pbr("ES_BookGold", (0.58, 0.42, 0.12, 1), (0.72, 0.54, 0.18, 1), 0.58, 0.0, 24.0, 0.04)
    mats["ES_BookCrimson"]   = _make_pbr("ES_BookCrimson", (0.36, 0.06, 0.07, 1), (0.48, 0.10, 0.11, 1), 0.62, 0.0, 24.0, 0.04)
    mats["ES_BookNavy"]      = _make_pbr("ES_BookNavy", (0.06, 0.12, 0.28, 1), (0.10, 0.18, 0.38, 1), 0.62, 0.0, 24.0, 0.04)
    mats["ES_BookIvory"]     = _make_pbr("ES_BookIvory", (0.76, 0.72, 0.63, 1), (0.85, 0.81, 0.73, 1), 0.64, 0.0, 24.0, 0.04)
    mats["ES_DetBlue"]       = _make_pbr("ES_DetBlue", (0.08, 0.32, 0.66, 1), (0.14, 0.42, 0.78, 1), 0.32, 0.0, 20.0, 0.02)
    mats["ES_DetOrg"]        = _make_pbr("ES_DetOrg", (0.76, 0.28, 0.04, 1), (0.88, 0.38, 0.08, 1), 0.32, 0.0, 20.0, 0.02)

    # Packed-RGBA image materials
    mats["ES_PedimentCrest"] = _make_image_mat("ES_PedimentCrest", imgs["ES_PedimentCrest"], rough=0.38, bump_str=0.02)
    mats["ES_MonumentSign"]  = _make_image_mat("ES_MonumentSign", imgs["ES_MonumentSign"], rough=0.58, bump_str=0.05)
    mats["ES_ArtCrest"]      = _make_image_mat("ES_ArtCrest", imgs["ES_ArtCrest"], rough=0.45, bump_str=0.03)
    mats["ES_ArtComposite"]  = _make_image_mat("ES_ArtComposite", imgs["ES_ArtComposite"], rough=0.42, bump_str=0.02)
    mats["ES_ArtGolf"]       = _make_image_mat("ES_ArtGolf", imgs["ES_ArtGolf"], rough=0.48, bump_str=0.04)
    mats["ES_RugWoven"]      = _make_image_mat("ES_RugWoven", imgs["ES_RugWoven"], rough=0.88, bump_str=0.08)
    return mats


# ==============================================================================
# 4. CLEAN WATER-TIGHT MESHGROUP BUILDER (OUTWARD NORMALS & BOX UVs)
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map: dict[str, int] = {}
        self.mat_list: list[str] = []
        self.wall_boxes: list[tuple[float, float, float, float, float, float]] = []

    def _mid(self, mat_name: str) -> int:
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_map[mat_name]

    def _box_uv(self, faces, scale: float = 0.5):
        for f in faces:
            f.normal_update()
            n = f.normal
            nu, nv = local_to_uv(n.x, n.y)
            au, av, az = abs(nu), abs(nv), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                u, v = local_to_uv(co.x, co.y)
                if az >= au and az >= av:
                    l[self.uv_layer].uv = (u * scale, v * scale)
                elif au >= av:
                    l[self.uv_layer].uv = (v * scale, co.z * scale)
                else:
                    l[self.uv_layer].uv = (u * scale, co.z * scale)

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat_name: str, face_mats: dict[str, str] | None = None, track_wall: bool = False):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        if track_wall:
            self.wall_boxes.append((u0, u1, v0, v1, z0, z1))
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0), uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1), uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        defs = [
            ("D", [0, 3, 2, 1]), ("U", [4, 5, 6, 7]),
            ("S", [0, 1, 5, 4]), ("N", [2, 3, 7, 6]),
            ("W", [3, 0, 4, 7]), ("E", [1, 2, 6, 5]),
        ]
        fmap = face_mats or {}
        nf = []
        for tag, idxs in defs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = self._mid(fmap.get(tag, mat_name))
            nf.append(f)
        self._box_uv(nf)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float,
                  mat_name: str, top_mat: str | None = None, bot_mat: str | None = None):
        if len(poly_uv) < 3 or z1 <= z0 + 1e-5:
            return
        area2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] - poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1]
                    for i in range(len(poly_uv)))
        pts2 = list(poly_uv) if area2 > 0 else list(reversed(poly_uv))
        n = len(pts2)
        vb = [self.bm.verts.new(uv_to_local(u, v, z0)) for u, v in pts2]
        vt = [self.bm.verts.new(uv_to_local(u, v, z1)) for u, v in pts2]
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat_name); nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat or mat_name); nf.append(ft)
        ms = self._mid(mat_name)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = ms
            nf.append(fs)
        self._box_uv(nf)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat_name: str,
                      s_mat: str | None = None, n_mat: str | None = None, side_mat: str | None = None):
        if len(poly_uz) < 3 or v1 <= v0 + 1e-5:
            return
        area2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % len(poly_uz)][1] - poly_uz[(i + 1) % len(poly_uz)][0] * poly_uz[i][1]
                    for i in range(len(poly_uz)))
        pts = list(poly_uz) if area2 > 0 else list(reversed(poly_uz))
        n = len(pts)
        vs0 = [self.bm.verts.new(uv_to_local(u, v0, z)) for u, z in pts]
        vs1 = [self.bm.verts.new(uv_to_local(u, v1, z)) for u, z in pts]
        nf = []
        fs0 = self.bm.faces.new(vs0); fs0.material_index = self._mid(s_mat or mat_name); nf.append(fs0)
        fs1 = self.bm.faces.new(list(reversed(vs1))); fs1.material_index = self._mid(n_mat or mat_name); nf.append(fs1)
        ms = self._mid(side_mat or mat_name)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vs0[j], vs0[i], vs1[i], vs1[j]])
            f.material_index = ms
            nf.append(f)
        self._box_uv(nf)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat_name: str,
                      w_mat: str | None = None, e_mat: str | None = None, side_mat: str | None = None):
        if len(poly_vz) < 3 or u1 <= u0 + 1e-5:
            return
        area2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % len(poly_vz)][1] - poly_vz[(i + 1) % len(poly_vz)][0] * poly_vz[i][1]
                    for i in range(len(poly_vz)))
        pts = list(poly_vz) if area2 > 0 else list(reversed(poly_vz))
        n = len(pts)
        vw = [self.bm.verts.new(uv_to_local(u0, v, z)) for v, z in pts]
        ve = [self.bm.verts.new(uv_to_local(u1, v, z)) for v, z in pts]
        nf = []
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = self._mid(w_mat or mat_name); nf.append(fw)
        fe = self.bm.faces.new(ve); fe.material_index = self._mid(e_mat or mat_name); nf.append(fe)
        ms = self._mid(side_mat or mat_name)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            f.material_index = ms
            nf.append(f)
        self._box_uv(nf)

    def add_sloped_slab(self, top_uvz: list[tuple[float, float, float]], thickness: float,
                        top_mat: str, bot_mat: str, edge_mat: str):
        pts = [uv_to_local(*p) for p in top_uvz]
        n = len(pts)
        # Ensure upward-facing normal
        e1 = pts[1] - pts[0]
        e2 = pts[2] - pts[0]
        if e1.cross(e2).z < 0:
            pts = list(reversed(pts))
        vt = [self.bm.verts.new(p) for p in pts]
        vb = [self.bm.verts.new(Vector((p.x, p.y, p.z - thickness))) for p in pts]
        nf = []
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat); nf.append(ft)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat); nf.append(fb)
        me = self._mid(edge_mat)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = me
            nf.append(fs)
        self._box_uv(nf)
        # Align top sloped roof facet UVs strictly parallel to eave (X along eave, Y up slope -> horizontal shingle courses!)
        ft.normal_update()
        nu, nv = local_to_uv(ft.normal.x, ft.normal.y)
        hl = math.hypot(nu, nv)
        if hl > 1e-4:
            hu, hv = nu / hl, nv / hl
            tu, tv = -hv, hu
            for l in ft.loops:
                u, v = local_to_uv(l.vert.co.x, l.vert.co.y)
                l[self.uv_layer].uv = ((u * tu + v * tv) * 0.5, -(u * hu + v * hv) * 0.55)

    def add_medallion_u(self, u0: float, u1: float, vc: float, zc: float, rad: float,
                        rim_mat: str, face_mat: str, segs: int = 28):
        """Circular gold-rimmed pediment medallion along +U with right-reading circular UV crest disc (0 SAT!)."""
        vw, ve = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            dv, dz = rad * math.cos(a), rad * math.sin(a)
            vw.append(self.bm.verts.new(uv_to_local(u0, vc + dv, zc + dz)))
            ve.append(self.bm.verts.new(uv_to_local(u1, vc + dv, zc + dz)))
        mid_r = self._mid(rim_mat)
        nf = []
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = mid_r; nf.append(fw)
        fe = self.bm.faces.new(ve); fe.material_index = mid_r; nf.append(fe)
        for k in range(segs):
            nk = (k + 1) % segs
            fs = self.bm.faces.new([vw[k], vw[nk], ve[nk], ve[k]]); fs.material_index = mid_r; nf.append(fs)
        self._box_uv(nf)
        rad_i = rad * 0.94
        uf = u1 + 0.008
        vd = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            vd.append(self.bm.verts.new(uv_to_local(uf, vc + rad_i * math.cos(a), zc + rad_i * math.sin(a))))
        fd = self.bm.faces.new(vd)
        fd.material_index = self._mid(face_mat)
        for k, l in enumerate(fd.loops):
            a = 2.0 * math.pi * k / segs
            l[self.uv_layer].uv = (0.5 + 0.49 * math.cos(a), 0.5 + 0.49 * math.sin(a))

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat_name: str,
                segs: int = 16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb, vt = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uv_to_local(u + r * ca, v + r * sa, z0)))
            vt.append(self.bm.verts.new(uv_to_local(u + rt * ca, v + rt * sa, z1)))
        mid = self._mid(mat_name)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new([vb[k], vb[nk], vt[nk], vt[k]])
            f.material_index = mid
            nf.append(f)
        self._box_uv(nf)

    def add_tube(self, p0_uvz: tuple[float, float, float], p1_uvz: tuple[float, float, float],
                 r: float, mat_name: str, segs: int = 10):
        a = uv_to_local(*p0_uvz)
        b = uv_to_local(*p1_uvz)
        d = b - a
        if d.length < 1e-5:
            return
        ax = d.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        t1 = ax.cross(ref).normalized()
        t2 = ax.cross(t1).normalized()
        v0, v1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = (t1 * math.cos(ang) + t2 * math.sin(ang)) * r
            v0.append(self.bm.verts.new(a + off))
            v1.append(self.bm.verts.new(b + off))
        mid = self._mid(mat_name)
        nf = []
        f0 = self.bm.faces.new(list(reversed(v0))); f0.material_index = mid; nf.append(f0)
        f1 = self.bm.faces.new(v1); f1.material_index = mid; nf.append(f1)
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new([v0[k], v0[nk], v1[nk], v1[k]])
            f.material_index = mid
            nf.append(f)
        self._box_uv(nf)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float,
                   mat_name: str, segs: int = 12, rings: int = 8):
        c = uv_to_local(u, v, z)
        mid = self._mid(mat_name)
        v_bot = self.bm.verts.new(c + Vector((0, 0, -rz)))
        v_top = self.bm.verts.new(c + Vector((0, 0, +rz)))
        ring_vs = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            row = []
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                du, dv, dz = rx * cp * math.cos(th), ry * cp * math.sin(th), rz * sp
                row.append(self.bm.verts.new(uv_to_local(u + du, v + dv, z + dz)))
            ring_vs.append(row)
        nf = []
        for si in range(segs):
            ns = (si + 1) % segs
            f1 = self.bm.faces.new([v_bot, ring_vs[0][ns], ring_vs[0][si]]); f1.material_index = mid; nf.append(f1)
            f2 = self.bm.faces.new([v_top, ring_vs[-1][si], ring_vs[-1][ns]]); f2.material_index = mid; nf.append(f2)
        for ri in range(len(ring_vs) - 1):
            for si in range(segs):
                ns = (si + 1) % segs
                f = self.bm.faces.new([ring_vs[ri][si], ring_vs[ri][ns], ring_vs[ri + 1][ns], ring_vs[ri + 1][si]])
                f.material_index = mid; nf.append(f)
        self._box_uv(nf)

    def add_wall_openings(self, axis: str, c0: float, thick: float, s0: float, s1: float, z0: float, z1: float,
                          openings: list[tuple[float, float, float, float]], ext_mat: str,
                          inner_face: str | None = None, inner_mat: str | None = None,
                          reveal_mat: str | None = None, inner_max_z: float = 999.0):
        """Subdivide wall into watertight non-overlapping rectangular solid blocks around all openings."""
        s_cuts = sorted({round(x, 4) for x in [s0, s1] + [x for op in openings for x in (op[0], op[1]) if s0 < x < s1]})
        z_cuts = sorted({round(x, 4) for x in [z0, z1] + ([inner_max_z] if z0 < inner_max_z < z1 else []) +
                         [x for op in openings for x in (op[2], op[3]) if z0 < x < z1]})

        def _is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            return any(op[0] < sm < op[1] and op[2] < zm < op[3] for op in openings)

        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if _is_open(sa, sb, za, zb):
                    continue
                fm = {}
                if inner_face and inner_mat and 0.5 * (za + zb) <= inner_max_z:
                    fm[inner_face] = inner_mat
                if reveal_mat:
                    if i > 0 and _is_open(s_cuts[i - 1], sa, za, zb):
                        fm["W" if axis == "U" else "S"] = reveal_mat
                    if i + 2 < len(s_cuts) and _is_open(sb, s_cuts[i + 2], za, zb):
                        fm["E" if axis == "U" else "N"] = reveal_mat
                    if j > 0 and _is_open(sa, sb, z_cuts[j - 1], za):
                        fm["D"] = reveal_mat
                    if j + 2 < len(z_cuts) and _is_open(sa, sb, zb, z_cuts[j + 2]):
                        fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, c0, c0 + thick, za, zb, ext_mat, fm, track_wall=True)
                else:
                    self.add_box(c0, c0 + thick, sa, sb, za, zb, ext_mat, fm, track_wall=True)

    def add_art_frame(self, axis: str, wall_face: float, out_dir: int, sc: float, zc: float,
                      w: float, h: float, art_mat: str, frame_mat: str = "ES_Brass"):
        """Flush wall-mounted framed artwork (UV 0..1 right-reading, 0 floating gap!)."""
        hw, hh, ft = w * 0.5, h * 0.5, 0.045
        d0 = wall_face + (0.004 if out_dir > 0 else -0.028)
        d1 = wall_face + (0.028 if out_dir > 0 else -0.004)
        if axis == "U":
            self.add_box(sc - hw, sc + hw, d0, d1, zc + hh - ft, zc + hh, frame_mat)
            self.add_box(sc - hw, sc + hw, d0, d1, zc - hh, zc - hh + ft, frame_mat)
            self.add_box(sc - hw, sc - hw + ft, d0, d1, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            self.add_box(sc + hw - ft, sc + hw, d0, d1, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            vc = wall_face + (0.022 if out_dir > 0 else -0.022)
            va, vb, za, zb = sc - hw + ft, sc + hw - ft, zc - hh + ft, zc + hh - ft
            pts = [(vb, vc, za), (va, vc, za), (va, vc, zb), (vb, vc, zb)] if out_dir > 0 else [(va, vc, za), (vb, vc, za), (vb, vc, zb), (va, vc, zb)]
        else:
            self.add_box(d0, d1, sc - hw, sc + hw, zc + hh - ft, zc + hh, frame_mat)
            self.add_box(d0, d1, sc - hw, sc + hw, zc - hh, zc - hh + ft, frame_mat)
            self.add_box(d0, d1, sc - hw, sc - hw + ft, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            self.add_box(d0, d1, sc + hw - ft, sc + hw, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            uc = wall_face + (0.022 if out_dir > 0 else -0.022)
            va, vb, za, zb = sc - hw + ft, sc + hw - ft, zc - hh + ft, zc + hh - ft
            pts = [(uc, va, za), (uc, vb, za), (uc, vb, zb), (uc, va, zb)] if out_dir > 0 else [(uc, vb, za), (uc, va, za), (uc, va, zb), (uc, vb, zb)]
        vs = [self.bm.verts.new(uv_to_local(*p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(art_mat)
        for l, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            l[self.uv_layer].uv = uv

    def add_uv01_panel(self, axis: str, face_c: float, out_dir: int, sc: float, zc: float, w: float, h: float, mat: str):
        """Right-reading UV 0..1 textured panel proud of backing surface."""
        hw, hh = w * 0.5, h * 0.5
        va, vb, za, zb = sc - hw, sc + hw, zc - hh, zc + hh
        if axis == "U":
            pts = [(vb, face_c, za), (va, face_c, za), (va, face_c, zb), (vb, face_c, zb)] if out_dir > 0 else [(va, face_c, za), (vb, face_c, za), (vb, face_c, zb), (va, face_c, zb)]
        else:
            pts = [(face_c, va, za), (face_c, vb, za), (face_c, vb, zb), (face_c, va, zb)] if out_dir > 0 else [(face_c, vb, za), (face_c, va, za), (face_c, va, zb), (face_c, vb, zb)]
        vs = [self.bm.verts.new(uv_to_local(*p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        for l, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            l[self.uv_layer].uv = uv

    def add_rug(self, u0: float, u1: float, v0: float, v1: float, z0: float, mat: str = "ES_RugWoven"):
        z1 = z0 + 0.010
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0), uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1), uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        fb = self.bm.faces.new([vs[0], vs[3], vs[2], vs[1]]); fb.material_index = mid
        ft = self.bm.faces.new([vs[4], vs[5], vs[6], vs[7]]); ft.material_index = mid
        for l, uv in zip(ft.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            l[self.uv_layer].uv = uv
        sides = []
        for a, b, c, d in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs = self.bm.faces.new([vs[a], vs[b], vs[c], vs[d]]); fs.material_index = mid; sides.append(fs)
        self._box_uv(sides + [fb])

    def to_object(self, coll, root, mats: dict[str, bpy.types.Material]):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for mn in self.mat_list:
            me.materials.append(mats[mn])
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ==============================================================================
# 5. EXTERIOR ARCHITECTURE: WINDOWS, EAST PORTICO, SOUTH AWNING, ROOF, CUPOLA
# ==============================================================================
MILLWORK_REG: list = []
OPENING_BLOCKERS: list = []
LIGHTS_SPEC: list = []


def add_rect_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float, wall_t: float,
                    sc: float, w: float, za: float, zb: float, out_dir: int,
                    glass_mat: str = "ES_Glass", shutters: bool = True):
    """Crisp 6-over-6 white colonial double-hung window w/ limestone sill/lintel, optional Evans-green shutters & interior casing."""
    hw = w * 0.5
    c_in = wall_ext - out_dir * wall_t
    c_mid = 0.5 * (wall_ext + c_in)
    f0, f1 = c_mid - 0.045, c_mid + 0.045
    sill_d0 = wall_ext + (0.008 if out_dir > 0 else -0.078)
    sill_d1 = wall_ext + (0.078 if out_dir > 0 else -0.008)
    lin_d0 = wall_ext + (0.008 if out_dir > 0 else -0.032)
    lin_d1 = wall_ext + (0.032 if out_dir > 0 else -0.008)
    sh_d0 = wall_ext + (0.008 if out_dir > 0 else -0.034)
    sh_d1 = wall_ext + (0.034 if out_dir > 0 else -0.008)
    ic0 = c_in + (-0.026 if out_dir > 0 else 0.008)
    ic1 = c_in + (-0.008 if out_dir > 0 else 0.026)
    zm = 0.5 * (za + zb)

    if axis == "U":
        g_trim.add_box(sc - hw - 0.06, sc + hw + 0.06, sill_d0, sill_d1, za - 0.075, za - 0.008, "ES_Limestone")
        g_trim.add_box(sc - hw - 0.07, sc + hw + 0.07, lin_d0, lin_d1, zb + 0.008, zb + 0.13, "ES_Limestone")
        # Outer white sash frame & meeting rail
        g_trim.add_box(sc - hw + 0.006, sc - hw + 0.056, f0, f1, za + 0.010, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(sc + hw - 0.056, sc + hw - 0.006, f0, f1, za + 0.010, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, za + 0.010, za + 0.058, "ES_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, zb - 0.058, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, zm - 0.022, zm + 0.022, "ES_WhiteTrim")
        # Offset horizontal & vertical muntins (10mm depth separation -> 0 SAT!)
        for zh in (za + (zm - za) * 0.5, zm + (zb - zm) * 0.5):
            g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.022, c_mid - 0.010, zh - 0.010, zh + 0.010, "ES_WhiteTrim")
        for sv in (sc - hw * 0.33, sc + hw * 0.33):
            g_trim.add_box(sv - 0.010, sv + 0.010, c_mid + 0.010, c_mid + 0.022, za + 0.058, zm - 0.024, "ES_WhiteTrim")
            g_trim.add_box(sv - 0.010, sv + 0.010, c_mid + 0.010, c_mid + 0.022, zm + 0.024, zb - 0.058, "ES_WhiteTrim")
        g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, za + 0.058, zm - 0.024, glass_mat)
        g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, zm + 0.024, zb - 0.058, glass_mat)
        # Flanking dark Evans-green colonial shutters (cleanly clear of sill & lintel -> 0 SAT!)
        if shutters:
            for sa, sb in ((sc - hw - 0.36, sc - hw - 0.04), (sc + hw + 0.04, sc + hw + 0.36)):
                g_trim.add_box(sa, sb, sh_d0, sh_d1, za + 0.01, zb - 0.01, "ES_EvansGreen")
        # Interior white casing & sill
        g_trim.add_box(sc - hw - 0.075, sc - hw - 0.006, ic0, ic1, za - 0.01, zb + 0.01, "ES_WhiteTrim")
        g_trim.add_box(sc + hw + 0.006, sc + hw + 0.075, ic0, ic1, za - 0.01, zb + 0.01, "ES_WhiteTrim")
        g_trim.add_box(sc - hw - 0.085, sc + hw + 0.085, ic0, ic1, zb + 0.012, zb + 0.088, "ES_WhiteTrim")
        g_trim.add_box(sc - hw - 0.085, sc + hw + 0.085, ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), za - 0.065, za - 0.012, "ES_WhiteTrim")
    else:
        g_trim.add_box(sill_d0, sill_d1, sc - hw - 0.06, sc + hw + 0.06, za - 0.075, za - 0.008, "ES_Limestone")
        g_trim.add_box(lin_d0, lin_d1, sc - hw - 0.07, sc + hw + 0.07, zb + 0.008, zb + 0.13, "ES_Limestone")
        g_trim.add_box(f0, f1, sc - hw + 0.006, sc - hw + 0.056, za + 0.010, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(f0, f1, sc + hw - 0.056, sc + hw - 0.006, za + 0.010, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, za + 0.010, za + 0.058, "ES_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, zb - 0.058, zb - 0.008, "ES_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, zm - 0.022, zm + 0.022, "ES_WhiteTrim")
        for zh in (za + (zm - za) * 0.5, zm + (zb - zm) * 0.5):
            g_trim.add_box(c_mid - 0.022, c_mid - 0.010, sc - hw + 0.058, sc + hw - 0.058, zh - 0.010, zh + 0.010, "ES_WhiteTrim")
        for sv in (sc - hw * 0.33, sc + hw * 0.33):
            g_trim.add_box(c_mid + 0.010, c_mid + 0.022, sv - 0.010, sv + 0.010, za + 0.058, zm - 0.024, "ES_WhiteTrim")
            g_trim.add_box(c_mid + 0.010, c_mid + 0.022, sv - 0.010, sv + 0.010, zm + 0.024, zb - 0.058, "ES_WhiteTrim")
        g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, za + 0.058, zm - 0.024, glass_mat)
        g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, zm + 0.024, zb - 0.058, glass_mat)
        if shutters:
            for sa, sb in ((sc - hw - 0.36, sc - hw - 0.04), (sc + hw + 0.04, sc + hw + 0.36)):
                g_trim.add_box(sh_d0, sh_d1, sa, sb, za + 0.01, zb - 0.01, "ES_EvansGreen")
        g_trim.add_box(ic0, ic1, sc - hw - 0.075, sc - hw - 0.006, za - 0.01, zb + 0.01, "ES_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc + hw + 0.006, sc + hw + 0.075, za - 0.01, zb + 0.01, "ES_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc - hw - 0.085, sc + hw + 0.085, zb + 0.012, zb + 0.088, "ES_WhiteTrim")
        g_trim.add_box(ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), sc - hw - 0.085, sc + hw + 0.085, za - 0.065, za - 0.012, "ES_WhiteTrim")


def add_ext_double_door(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float, wall_t: float,
                        sc: float, w: float, z0: float, z1: float, out_dir: int,
                        door_mat: str = "ES_EvansGreen", transom: bool = True):
    """Glazed exterior double door w/ sealed center astragal, limestone lintel, brass handles & interior casing."""
    hw = w * 0.5
    c_in = wall_ext - out_dir * wall_t
    c_mid = 0.5 * (wall_ext + c_in)
    OPENING_BLOCKERS.append((axis, min(wall_ext, c_in) - 0.04, max(wall_ext, c_in) + 0.04, sc - hw - 0.14, sc + hw + 0.14, z0))
    z_dr = (z1 - 0.42) if transom else (z1 - 0.06)
    ex0 = wall_ext + (0.008 if out_dir > 0 else -0.036)
    ex1 = wall_ext + (0.036 if out_dir > 0 else -0.008)
    ic0 = c_in + (-0.028 if out_dir > 0 else 0.008)
    ic1 = c_in + (-0.008 if out_dir > 0 else 0.028)

    if axis == "U":
        g_trim.add_box(sc - hw - 0.10, sc + hw + 0.10, ex0, ex1, z1 + 0.008, z1 + 0.15, "ES_Limestone")
        g_trim.add_box(sc - hw - 0.09, sc - hw - 0.006, ic0, ic1, z0 + 0.032, z1 + 0.01, "ES_WhiteTrim")
        g_trim.add_box(sc + hw + 0.006, sc + hw + 0.09, ic0, ic1, z0 + 0.032, z1 + 0.01, "ES_WhiteTrim")
        g_trim.add_box(sc - hw - 0.10, sc + hw + 0.10, ic0, ic1, z1 + 0.014, z1 + 0.10, "ES_WhiteTrim")
        g_trim.add_box(sc - hw + 0.006, sc - hw + 0.056, c_mid - 0.04, c_mid + 0.04, z0 + 0.01, z1 - 0.008, "ES_WhiteTrim")
        g_trim.add_box(sc + hw - 0.056, sc + hw - 0.006, c_mid - 0.04, c_mid + 0.04, z0 + 0.01, z1 - 0.008, "ES_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.04, c_mid + 0.04, z_dr, z_dr + 0.055, "ES_WhiteTrim")
        if transom:
            g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, z_dr + 0.058, z1 - 0.012, "ES_Glass")
        # Two glazed door leaves + sealed center astragal (0 slit leak!)
        for da, db in ((sc - hw + 0.06, sc - 0.010), (sc + 0.010, sc + hw - 0.06)):
            g_trim.add_box(da, db, c_mid - 0.028, c_mid + 0.028, z0 + 0.014, z0 + 1.02, door_mat)
            g_trim.add_box(da, da + 0.09, c_mid - 0.028, c_mid + 0.028, z0 + 1.024, z_dr - 0.006, door_mat)
            g_trim.add_box(db - 0.09, db, c_mid - 0.028, c_mid + 0.028, z0 + 1.024, z_dr - 0.006, door_mat)
            g_trim.add_box(da + 0.094, db - 0.094, c_mid - 0.028, c_mid + 0.028, z_dr - 0.11, z_dr - 0.006, door_mat)
            g_glass.add_box(da + 0.094, db - 0.094, c_mid - 0.003, c_mid + 0.003, z0 + 1.024, z_dr - 0.114, "ES_Glass")
        g_trim.add_box(sc - 0.009, sc + 0.009, c_mid - 0.028, c_mid + 0.028, z0 + 0.014, z_dr - 0.006, door_mat)
        for lu in (sc - 0.06, sc + 0.06):
            for sgn in (-1, +1):
                g_trim.add_tube((lu, c_mid + sgn * 0.030, z0 + 0.96), (lu, c_mid + sgn * 0.072, z0 + 0.96), 0.010, "ES_Brass", 8)
    else:
        g_trim.add_box(ex0, ex1, sc - hw - 0.10, sc + hw + 0.10, z1 + 0.008, z1 + 0.15, "ES_Limestone")
        g_trim.add_box(ic0, ic1, sc - hw - 0.09, sc - hw - 0.006, z0 + 0.032, z1 + 0.01, "ES_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc + hw + 0.006, sc + hw + 0.09, z0 + 0.032, z1 + 0.01, "ES_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc - hw - 0.10, sc + hw + 0.10, z1 + 0.014, z1 + 0.10, "ES_WhiteTrim")
        g_trim.add_box(c_mid - 0.04, c_mid + 0.04, sc - hw + 0.006, sc - hw + 0.056, z0 + 0.01, z1 - 0.008, "ES_WhiteTrim")
        g_trim.add_box(c_mid - 0.04, c_mid + 0.04, sc + hw - 0.056, sc + hw - 0.006, z0 + 0.01, z1 - 0.008, "ES_WhiteTrim")
        g_trim.add_box(c_mid - 0.04, c_mid + 0.04, sc - hw + 0.058, sc + hw - 0.058, z_dr, z_dr + 0.055, "ES_WhiteTrim")
        if transom:
            g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, z_dr + 0.058, z1 - 0.012, "ES_Glass")
        for da, db in ((sc - hw + 0.06, sc - 0.010), (sc + 0.010, sc + hw - 0.06)):
            g_trim.add_box(c_mid - 0.028, c_mid + 0.028, da, db, z0 + 0.014, z0 + 1.02, door_mat)
            g_trim.add_box(c_mid - 0.028, c_mid + 0.028, da, da + 0.09, z0 + 1.024, z_dr - 0.006, door_mat)
            g_trim.add_box(c_mid - 0.028, c_mid + 0.028, db - 0.09, db, z0 + 1.024, z_dr - 0.006, door_mat)
            g_trim.add_box(c_mid - 0.028, c_mid + 0.028, da + 0.094, db - 0.094, z_dr - 0.11, z_dr - 0.006, door_mat)
            g_glass.add_box(c_mid - 0.003, c_mid + 0.003, da + 0.094, db - 0.094, z0 + 1.024, z_dr - 0.114, "ES_Glass")
        g_trim.add_box(c_mid - 0.028, c_mid + 0.028, sc - 0.009, sc + 0.009, z0 + 0.014, z_dr - 0.006, door_mat)
        for lv in (sc - 0.06, sc + 0.06):
            for sgn in (-1, +1):
                g_trim.add_tube((c_mid + sgn * 0.030, lv, z0 + 0.96), (c_mid + sgn * 0.072, lv, z0 + 0.96), 0.010, "ES_Brass", 8)


def add_carriage_lantern(g_trim: MeshGroup, u: float, v: float, zc: float, axis: str, out_dir: int):
    off = out_dir * 0.14
    lu, lv = (u, v + off) if axis == "U" else (u + off, v)
    if axis == "U":
        d0, d1 = (v + 0.008, v + 0.032) if out_dir > 0 else (v - 0.032, v - 0.008)
        g_trim.add_box(u - 0.06, u + 0.06, d0, d1, zc - 0.10, zc + 0.10, "ES_DarkIron")
        g_trim.add_tube((u, v + out_dir * 0.028, zc + 0.04), (lu, lv, zc + 0.04), 0.012, "ES_DarkIron", 8)
    else:
        d0, d1 = (u + 0.008, u + 0.032) if out_dir > 0 else (u - 0.032, u - 0.008)
        g_trim.add_box(d0, d1, v - 0.06, v + 0.06, zc - 0.10, zc + 0.10, "ES_DarkIron")
        g_trim.add_tube((u + out_dir * 0.028, v, zc + 0.04), (lu, lv, zc + 0.04), 0.012, "ES_DarkIron", 8)
    g_trim.add_cyl(lu, lv, zc - 0.15, zc - 0.11, 0.065, "ES_DarkIron", 6)
    g_trim.add_cyl(lu, lv, zc - 0.105, zc + 0.085, 0.060, "ES_LampWarm", 6, r_top=0.075)
    g_trim.add_cyl(lu, lv, zc + 0.09, zc + 0.16, 0.092, "ES_DarkIron", 6, r_top=0.018)


def add_downspout(g_trim: MeshGroup, u: float, v: float, z0: float, z1: float, out_u: float = 0.0, out_v: float = 0.0):
    hw = 0.042
    g_trim.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.120, z1 - 0.145, "ES_WhiteTrim")
    g_trim.add_box(u - 0.075, u + 0.075, v - 0.075, v + 0.075, z1 - 0.140, z1, "ES_WhiteTrim")
    g_trim.add_box(u - hw + out_u * 0.07, u + hw + out_u * 0.15,
                   v - hw + out_v * 0.07, v + hw + out_v * 0.15, z0 + 0.018, z0 + 0.114, "ES_WhiteTrim")


def add_botanical_shrub(g_site: MeshGroup, u: float, v: float, z0: float, r: float = 0.68, h: float = 0.88, seed: int = 0):
    """Lush full multi-cluster organic foundation boxwood hedge clump (15 overlapping foliage lobes, rich deep evergreen!)."""
    g_site.add_cyl(u, v, z0 + 0.008, z0 + 0.09, r * 1.05, "ES_Mulch", 14)
    g_site.add_cyl(u, v, z0 + 0.06, z0 + h * 0.45, 0.055, "ES_Walnut", 8)
    # Dense lower skirt ring (8 overlapping organic clusters)
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0) + seed * 0.6
        dr = r * (0.48 if k % 2 == 0 else 0.38)
        dz = h * (0.34 if k % 2 == 0 else 0.46)
        sr = r * (0.46 if k % 2 == 0 else 0.40)
        g_site.add_sphere(u + dr * math.cos(ang), v + dr * math.sin(ang), z0 + dz, sr, sr * 0.92, sr * 0.74, "ES_ShrubLeaf", 10, 6)
    # Upper fullness crown ring (6 overlapping clusters) + crest tuft
    for k in range(6):
        ang = k * (2.0 * math.pi / 6.0) + seed * 0.9 + 0.3
        dr = r * 0.28
        dz = h * (0.64 + 0.06 * (k % 2))
        sr = r * 0.36
        g_site.add_sphere(u + dr * math.cos(ang), v + dr * math.sin(ang), z0 + dz, sr, sr * 0.90, sr * 0.72, "ES_ShrubLeaf", 10, 6)
    g_site.add_sphere(u, v, z0 + h * 0.80, r * 0.38, r * 0.36, r * 0.30, "ES_ShrubLeaf", 10, 6)


def add_iron_patio_set(g_site: MeshGroup, u: float, v: float, z0: float):
    g_site.add_cyl(u, v, z0 + 0.006, z0 + 0.04, 0.24, "ES_DarkIron", 14)
    g_site.add_cyl(u, v, z0 + 0.042, z0 + 0.72, 0.028, "ES_DarkIron", 10)
    g_site.add_cyl(u, v, z0 + 0.724, z0 + 0.76, 0.44, "ES_DarkIron", 18)
    for du in (-0.64, +0.64):
        cu = u + du
        for lu in (-0.18, +0.18):
            for lv in (-0.18, +0.18):
                g_site.add_cyl(cu + lu, v + lv, z0 + 0.006, z0 + 0.44, 0.013, "ES_DarkIron", 8)
        g_site.add_cyl(cu, v, z0 + 0.442, z0 + 0.468, 0.21, "ES_DarkIron", 14)
        bu = cu + (0.19 if du > 0 else -0.19)
        g_site.add_tube((bu, v - 0.17, z0 + 0.465), (bu, v - 0.17, z0 + 0.88), 0.013, "ES_DarkIron", 8)
        g_site.add_tube((bu, v + 0.17, z0 + 0.465), (bu, v + 0.17, z0 + 0.88), 0.013, "ES_DarkIron", 8)
        g_site.add_tube((bu, v - 0.18, z0 + 0.88), (bu, v + 0.18, z0 + 0.88), 0.015, "ES_DarkIron", 8)
        g_site.add_tube((bu, v - 0.17, z0 + 0.68), (bu, v + 0.17, z0 + 0.68), 0.011, "ES_DarkIron", 8)


def build_hipped_gabled_roof(g_roof: MeshGroup, g_trim: MeshGroup):
    """
    Exact 14-Facet Watertight Analytical Hipped-and-Gabled Roof matching Google z20 & all 4 Bing Bird's Eye z21 views!
    - West & East cross-wings: fully hipped N & S ends meeting Central Spine flush at Z_RIDGE = 9.45 m
    - East Formal Classical Portico: full gable projecting East (+U) meeting East Wing ridge flush at Z_RIDGE = 9.45 m
    - ZERO interpenetrating planes, ZERO coplanar SAT overlaps!
    """
    ov = ROOF_OV
    t_s = 0.22
    ze, zr = Z_EAVE, Z_RIDGE

    uw_l, uw_r = U_W_OUT - ov, U_W_IN + ov      # -24.60, -14.49
    ue_l, ue_r = U_E_IN - ov, U_E_OUT + ov      # +13.26, +23.33
    up_e = U_PORT_E + ov                        # +26.41

    vws, vwn = V_W_S - ov, V_W_N + ov           # -13.31, +12.98
    vcs, vcn = V_C_S - ov, V_C_N + ov           # -8.45,  +8.07
    ves, ven = V_E_S - ov, V_E_N + ov           # -12.27, +12.42
    vps, vpn = V_PORT_S - ov, V_PORT_N + ov     # -4.44,  +8.62

    # Exact hip peaks along West & East N-S ridges (strictly matching coplanar facet math!)
    v_ws_h, v_wn_h = -8.255, 7.925
    v_es_h, v_en_h = -7.235, 8.620

    # 1. CENTRAL E-W SPINE ROOF (2 sloped planes meeting at V_RIDGE_C = -0.19)
    g_roof.add_sloped_slab([(uw_r, vcs, ze), (ue_l, vcs, ze), (U_RIDGE_E, V_RIDGE_C, zr), (U_RIDGE_W, V_RIDGE_C, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(U_RIDGE_W, V_RIDGE_C, zr), (U_RIDGE_E, V_RIDGE_C, zr), (ue_l, vcn, ze), (uw_r, vcn, ze)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")

    # 2. WEST CROSS-WING HIPPED ROOF (5 exact coplanar facets)
    # West outer slope (trapezoid)
    g_roof.add_sloped_slab([(uw_l, vws, ze), (U_RIDGE_W, v_ws_h, zr), (U_RIDGE_W, v_wn_h, zr), (uw_l, vwn, ze)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    # South & North hip triangles
    g_roof.add_sloped_slab([(uw_l, vws, ze), (uw_r, vws, ze), (U_RIDGE_W, v_ws_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(uw_r, vwn, ze), (uw_l, vwn, ze), (U_RIDGE_W, v_wn_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    # East inner slopes (SW & NW quads split cleanly at Central Spine valley!)
    g_roof.add_sloped_slab([(U_RIDGE_W, v_ws_h, zr), (uw_r, vws, ze), (uw_r, vcs, ze), (U_RIDGE_W, V_RIDGE_C, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(U_RIDGE_W, V_RIDGE_C, zr), (uw_r, vcn, ze), (uw_r, vwn, ze), (U_RIDGE_W, v_wn_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")

    # 3. EAST CROSS-WING HIPPED ROOF (6 exact coplanar facets notched for Central Spine on W & Portico Gable on E!)
    # South & North hip triangles
    g_roof.add_sloped_slab([(ue_l, ves, ze), (ue_r, ves, ze), (U_RIDGE_E, v_es_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(ue_r, ven, ze), (ue_l, ven, ze), (U_RIDGE_E, v_en_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    # West inner slopes (SW & NW quads)
    g_roof.add_sloped_slab([(ue_l, ves, ze), (U_RIDGE_E, v_es_h, zr), (U_RIDGE_E, V_RIDGE_C, zr), (ue_l, vcs, ze)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(ue_l, vcn, ze), (U_RIDGE_E, V_RIDGE_C, zr), (U_RIDGE_E, v_en_h, zr), (ue_l, ven, ze)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    # East outer slopes (SE & NE quads flanking East Portico gable!)
    g_roof.add_sloped_slab([(U_RIDGE_E, v_es_h, zr), (ue_r, ves, ze), (ue_r, vps, ze), (U_RIDGE_E, V_PORT_C, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(U_RIDGE_E, V_PORT_C, zr), (ue_r, vpn, ze), (ue_r, ven, ze), (U_RIDGE_E, v_en_h, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")

    # 4. EAST FORMAL CLASSICAL PORTICO GABLE ROOF (2 exact coplanar slopes meeting at V_PORT_C = +2.09!)
    g_roof.add_sloped_slab([(ue_r, vps, ze), (up_e, vps, ze), (up_e, V_PORT_C, zr), (U_RIDGE_E, V_PORT_C, zr)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    g_roof.add_sloped_slab([(U_RIDGE_E, V_PORT_C, zr), (up_e, V_PORT_C, zr), (up_e, vpn, ze), (ue_r, vpn, ze)],
                           t_s, "ES_ShingleRoof", "ES_WhiteTrim", "ES_WhiteTrim")
    # Crisp dark charcoal architectural ridge caps along all main ridges for sharp roof silhouette articulation!
    g_roof.add_box(U_RIDGE_W + 0.14, U_RIDGE_E - 0.14, V_RIDGE_C - 0.11, V_RIDGE_C + 0.11, zr + 0.008, zr + 0.085, "ES_ShingleRoof")
    g_roof.add_box(U_RIDGE_W - 0.11, U_RIDGE_W + 0.11, v_ws_h, v_wn_h, zr + 0.008, zr + 0.085, "ES_ShingleRoof")
    g_roof.add_box(U_RIDGE_E - 0.11, U_RIDGE_E + 0.11, v_es_h, 0.38, zr + 0.008, zr + 0.085, "ES_ShingleRoof")
    g_roof.add_box(U_RIDGE_E - 0.11, U_RIDGE_E + 0.11, 1.72, v_en_h, zr + 0.008, zr + 0.085, "ES_ShingleRoof")
    g_roof.add_box(U_RIDGE_E + 0.14, up_e - 0.06, V_PORT_C - 0.11, V_PORT_C + 0.11, zr + 0.008, zr + 0.085, "ES_ShingleRoof")

    # 5. ICONIC WHITE LOUVERED CUPOLA WITH SPUN-GOLD DOME & BRASS FINIAL ON EAST CROSS-RIDGE (u=U_RIDGE_E, v=+1.05)!
    cu, cv = U_RIDGE_E, 1.05
    # Square white paneled base straddling ridge (Z=8.95..9.88) + molded water table cap
    g_trim.add_box(cu - 0.62, cu + 0.62, cv - 0.62, cv + 0.62, 8.95, 9.84, "ES_WhiteTrim")
    g_trim.add_box(cu - 0.68, cu + 0.68, cv - 0.68, cv + 0.68, 9.844, 9.93, "ES_WhiteTrim")
    # Louvered lantern body (4 corner posts + dark recessed inner core strictly inside posts + horizontal white louvers!)
    g_trim.add_box(cu - 0.418, cu + 0.418, cv - 0.418, cv + 0.418, 9.934, 10.68, "ES_DarkIron")
    for su in (-0.50, +0.50):
        for sv in (-0.50, +0.50):
            g_trim.add_box(cu + su - 0.075, cu + su + 0.075, cv + sv - 0.075, cv + sv + 0.075, 9.934, 10.68, "ES_WhiteTrim")
    for lz in (10.04, 10.18, 10.32, 10.46, 10.60):
        g_trim.add_box(cu - 0.42, cu + 0.42, cv - 0.52, cv - 0.45, lz - 0.022, lz + 0.022, "ES_WhiteTrim")
        g_trim.add_box(cu - 0.42, cu + 0.42, cv + 0.45, cv + 0.52, lz - 0.022, lz + 0.022, "ES_WhiteTrim")
        g_trim.add_box(cu - 0.52, cu - 0.45, cv - 0.42, cv + 0.42, lz - 0.022, lz + 0.022, "ES_WhiteTrim")
        g_trim.add_box(cu + 0.45, cu + 0.52, cv - 0.42, cv + 0.42, lz - 0.022, lz + 0.022, "ES_WhiteTrim")
    # Molded cornice cap + gleaming spun-gold dome + turned brass finial spire!
    g_trim.add_box(cu - 0.66, cu + 0.66, cv - 0.66, cv + 0.66, 10.684, 10.80, "ES_WhiteTrim")
    g_trim.add_cyl(cu, cv, 10.804, 10.90, 0.52, "ES_GoldDome", 20, r_top=0.49)
    g_trim.add_sphere(cu, cv, 10.90, 0.49, 0.49, 0.44, "ES_GoldDome", 20, 10)
    g_trim.add_cyl(cu, cv, 11.33, 11.42, 0.08, "ES_Brass", 12, r_top=0.03)
    g_trim.add_cyl(cu, cv, 11.424, 11.78, 0.022, "ES_Brass", 10, r_top=0.008)
    g_trim.add_sphere(cu, cv, 11.55, 0.068, 0.068, 0.068, "ES_GoldDome", 12, 8)

    # 6. CENTRAL SPINE METAL VENT STACKS & EXHAUST CAPS (matching closeup_east_portico_cupola.jpg!)
    for vu, vv, rad in ((-11.2, 2.2, 0.09), (-4.5, 1.8, 0.11), (1.8, 3.2, 0.10), (2.5, 3.0, 0.10), (10.2, 2.0, 0.09)):
        z_ns = zr - (zr - ze) * abs(vv - V_RIDGE_C) / (vcn - V_RIDGE_C)
        g_roof.add_cyl(vu, vv, z_ns - 0.08, z_ns + 0.42, rad, "ES_VentMetal", 10)
        g_roof.add_cyl(vu, vv, z_ns + 0.424, z_ns + 0.50, rad * 1.45, "ES_VentMetal", 10, r_top=rad * 0.7)


def build_exterior(g_shell: MeshGroup, g_trim: MeshGroup, g_roof: MeshGroup, g_glass: MeshGroup, g_site: MeshGroup):
    # 1. LIMESTONE WATER-TABLE FOUNDATION PLINTH (Z = 0.00..Z_PLINTH = 0.36)
    g_shell.add_prism(MAIN_FOOTPRINT_UV, Z_GRADE, Z_PLINTH, "ES_Limestone")

    # Helper to build 2-story red-brick exterior wall with white boxed eave cornice & clean openings
    def _ext_wall(axis: str, c0: float, s0: float, s1: float, openings, inner_face: str, out_dir: int, ext_a=0, ext_b=0, eave_gap=None):
        g_shell.add_wall_openings(axis, c0, WALL_T, s0, s1, Z_PLINTH, Z_EAVE, openings,
                                  "ES_RedBrick", inner_face=inner_face, inner_mat="ES_PlasterWall",
                                  reveal_mat="ES_WhiteTrim", inner_max_z=Z_2_CLG)
        wall_ext = (c0 + WALL_T) if out_dir > 0 else c0
        e0 = wall_ext + (0.008 if out_dir > 0 else -0.14)
        e1 = wall_ext + (0.14 if out_dir > 0 else -0.008)
        sa = s0 + (-0.14 if ext_a > 0 else (0.15 if ext_a < 0 else 0.0))
        sb = s1 + (0.14 if ext_b > 0 else (-0.15 if ext_b < 0 else 0.0))
        segs = [(sa, eave_gap[0]), (eave_gap[1], sb)] if eave_gap else [(sa, sb)]
        for xa, xb in segs:
            if xb <= xa + 0.05:
                continue
            if axis == "U":
                g_trim.add_box(xa, xb, e0, e1, Z_EAVE - 0.22, Z_EAVE - 0.01, "ES_WhiteTrim")
            else:
                g_trim.add_box(e0, e1, xa, xb, Z_EAVE - 0.22, Z_EAVE - 0.01, "ES_WhiteTrim")

    # 2. ALL 8 RE-ENTRANT CORNER PIERS (34x34 cm, sealing every interior corner watertight!)
    for cu0, cu1, cv0, cv1, fm in [
        (U_W_IN - WALL_T, U_W_IN, V_C_S, V_C_S + WALL_T, {"N": "ES_PlasterWall", "W": "ES_PlasterWall"}),
        (U_W_IN - WALL_T, U_W_IN, V_C_N - WALL_T, V_C_N, {"S": "ES_PlasterWall", "W": "ES_PlasterWall"}),
        (U_E_IN, U_E_IN + WALL_T, V_C_S, V_C_S + WALL_T, {"N": "ES_PlasterWall", "E": "ES_PlasterWall"}),
        (U_E_IN, U_E_IN + WALL_T, V_C_N - WALL_T, V_C_N, {"S": "ES_PlasterWall", "E": "ES_PlasterWall"}),
    ]:
        g_shell.add_box(cu0, cu1, cv0, cv1, Z_PLINTH, Z_2_CLG, "ES_RedBrick", fm, track_wall=True)
        g_shell.add_box(cu0, cu1, cv0, cv1, Z_2_CLG, Z_EAVE, "ES_RedBrick", track_wall=True)

    # 3. SOUTH CENTRAL FACADE (v = V_C_S = -8.00, facing parking lot: curved green barrel awning + 6 pairs of 2-story windows!)
    sc_wins = [-12.20, -8.80, -5.60, 1.40, 5.20, 9.00]
    sc_ops = [(uc - HW1, uc + HW1, *W1_RECT) for uc in sc_wins] + [(uc - HW2, uc + HW2, *W2_RECT) for uc in sc_wins]
    # Central South side entry double door under curved green barrel awning (u = -3.40..-1.80)
    sc_ops.append((-3.40, -1.80, Z_1_FLR, Z_1_FLR + 2.48))
    sc_ops.append((-2.60 - HW2, -2.60 + HW2, *W2_RECT))
    _ext_wall("U", V_C_S, U_W_IN, U_E_IN, sc_ops, inner_face="N", out_dir=-1, ext_a=-1, ext_b=-1)
    for uc in sc_wins:
        add_rect_window(g_trim, g_glass, "U", V_C_S, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=-1, shutters=True)
        add_rect_window(g_trim, g_glass, "U", V_C_S, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1, shutters=True)
    add_rect_window(g_trim, g_glass, "U", V_C_S, WALL_T, -2.60, 2 * HW2, *W2_RECT, out_dir=-1, shutters=True)
    add_ext_double_door(g_trim, g_glass, "U", V_C_S, WALL_T, -2.60, 1.60, Z_1_FLR, Z_1_FLR + 2.48, out_dir=-1, door_mat="ES_EvansGreen")
    add_carriage_lantern(g_trim, -3.72, V_C_S, 2.25, "U", -1)
    add_carriage_lantern(g_trim, -1.48, V_C_S, 2.25, "U", -1)

    # CURVED BARREL-VAULTED DARK EVANS-GREEN FABRIC AWNING on South Parking Facade (u=-4.10..-1.10, v=-10.60..-8.00)!
    aw_u0, aw_u1, aw_v0, aw_v1 = -4.10, -1.10, V_C_S - 2.60, V_C_S - 0.02
    aw_uc, aw_r, aw_z0 = -2.60, 1.50, 2.68
    n_seg = 12
    for k in range(n_seg):
        a0, a1 = math.pi * (k / n_seg), math.pi * ((k + 1) / n_seg)
        r_out, r_in = aw_r, aw_r - 0.06
        quad = [
            (aw_uc + r_in * math.cos(a0), aw_z0 + 0.55 * r_in * math.sin(a0)),
            (aw_uc + r_out * math.cos(a0), aw_z0 + 0.55 * r_out * math.sin(a0)),
            (aw_uc + r_out * math.cos(a1), aw_z0 + 0.55 * r_out * math.sin(a1)),
            (aw_uc + r_in * math.cos(a1), aw_z0 + 0.55 * r_in * math.sin(a1)),
        ]
        g_trim.add_extrude_v(quad, aw_v0, aw_v1, "ES_AwningGreen")
    # Front scalloped awning valance + 4 slender black steel canopy posts grounded on concrete entry pad!
    g_trim.add_box(aw_u0, aw_u0 + 0.05, aw_v0, aw_v1, aw_z0 - 0.24, aw_z0, "ES_AwningGreen")
    g_trim.add_box(aw_u1 - 0.05, aw_u1, aw_v0, aw_v1, aw_z0 - 0.24, aw_z0, "ES_AwningGreen")
    for pu in (aw_u0 + 0.06, aw_u1 - 0.06):
        g_site.add_cyl(pu, aw_v0 + 0.08, Z_GRADE + 0.14, aw_z0 - 0.22, 0.028, "ES_DarkIron", 10)
    # South concrete entry plaza & 3 walkways to parking lot (matching closeup_south_parking_facade.jpg!)
    g_site.add_box(-4.30, -0.90, V_C_S - 3.60, V_C_S - 0.02, Z_GRADE, 0.14, "ES_Concrete")
    g_site.add_box(-4.10, -1.10, V_C_S - 1.10, V_C_S - 0.02, 0.144, 0.35, "ES_Concrete")
    g_site.add_box(-14.94, 13.71, V_C_S - 4.80, V_C_S - 3.62, Z_GRADE, 0.10, "ES_Concrete")  # Parking-lot front curb walk
    g_site.add_box(-14.60, -13.10, V_C_S - 3.60, V_C_S - 0.02, Z_GRADE, 0.10, "ES_Concrete")  # SW courtyard walk
    g_site.add_box(11.90, 13.40, V_C_S - 3.60, V_C_S - 0.02, Z_GRADE, 0.10, "ES_Concrete")   # SE courtyard walk

    # 4. WEST CROSS-WING EXTERIOR WALLS (u = U_W_OUT..-14.94, v = V_W_S..V_W_N)
    # South end (v = V_W_S = -12.86): 2 bays 1F & 2F
    ws_ops = [(-21.30 - HW1, -21.30 + HW1, *W1_RECT), (-17.75 - HW1, -17.75 + HW1, *W1_RECT),
              (-21.30 - HW2, -21.30 + HW2, *W2_RECT), (-17.75 - HW2, -17.75 + HW2, *W2_RECT)]
    _ext_wall("U", V_W_S, U_W_OUT, U_W_IN, ws_ops, inner_face="N", out_dir=-1, ext_a=+1, ext_b=+1)
    for uc in (-21.30, -17.75):
        add_rect_window(g_trim, g_glass, "U", V_W_S, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=-1, shutters=True)
        add_rect_window(g_trim, g_glass, "U", V_W_S, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1, shutters=True)

    # North end (v = V_W_N = +12.53): 2 bays 1F & 2F (frosted on 2F West Spa Bath!)
    wn_ops = [(-21.30 - HW1, -21.30 + HW1, *W1_RECT), (-17.75 - HW1, -17.75 + HW1, *W1_RECT),
              (-21.30 - HW2, -21.30 + HW2, *W2_RECT), (-17.75 - HW2, -17.75 + HW2, *W2_RECT)]
    _ext_wall("U", V_W_N - WALL_T, U_W_OUT, U_W_IN, wn_ops, inner_face="S", out_dir=+1, ext_a=+1, ext_b=+1)
    for uc in (-21.30, -17.75):
        add_rect_window(g_trim, g_glass, "U", V_W_N, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=+1, shutters=False)
        add_rect_window(g_trim, g_glass, "U", V_W_N, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat="ES_FrostedGlass", shutters=False)

    # West outer long wall (u = U_W_OUT = -24.15, v = V_W_S+WALL_T..V_W_N-WALL_T): 6 symmetric bays!
    w_vs = [-10.00, -6.20, -2.40, 2.20, 6.00, 9.80]
    wo_ops = [(vc - HW1, vc + HW1, *W1_RECT) for vc in w_vs] + [(vc - HW2, vc + HW2, *W2_RECT) for vc in w_vs]
    _ext_wall("V", U_W_OUT, V_W_S + WALL_T, V_W_N - WALL_T, wo_ops, inner_face="E", out_dir=-1, ext_a=+1, ext_b=+1)
    for vc in w_vs:
        add_rect_window(g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 2 * HW1, *W1_RECT, out_dir=-1, shutters=True)
        add_rect_window(g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=-1,
                        glass_mat=("ES_FrostedGlass" if vc > 4.5 else "ES_Glass"), shutters=True)

    # West Wing inner South & North re-entrant returns (u = U_W_IN - WALL_T)
    _ext_wall("V", U_W_IN - WALL_T, V_W_S + WALL_T, V_C_S, [(-10.40 - HW1, -10.40 + HW1, *W1_RECT), (-10.40 - HW2, -10.40 + HW2, *W2_RECT)], inner_face="W", out_dir=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, -10.40, 2 * HW1, *W1_RECT, out_dir=+1, shutters=False)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, -10.40, 2 * HW2, *W2_RECT, out_dir=+1, shutters=False)

    _ext_wall("V", U_W_IN - WALL_T, V_C_N, V_W_N - WALL_T, [(10.10 - HW1, 10.10 + HW1, *W1_RECT), (10.10 - HW2, 10.10 + HW2, *W2_RECT)], inner_face="W", out_dir=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, 10.10, 2 * HW1, *W1_RECT, out_dir=+1, shutters=False)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, 10.10, 2 * HW2, *W2_RECT, out_dir=+1, glass_mat="ES_FrostedGlass", shutters=False)

    # 5. NORTH CENTRAL GOLF-COURSE FACADE (v = V_C_N = +7.62: glazed patio French doors, NW green awning & raised NW patio!)
    nc_wins = [-12.20, -2.60, 1.40, 5.20, 9.00]
    nc_ops = [(uc - HW1, uc + HW1, *W1_RECT) for uc in nc_wins] + [(uc - HW2, uc + HW2, *W2_RECT) for uc in nc_wins]
    # Wide glazed French patio double doors opening onto NW concrete rear terrace (u=-9.60..-7.80 & -6.60..-4.80)
    nc_ops.extend([(-9.60, -7.80, Z_1_FLR, Z_1_FLR + 2.48), (-6.60, -4.80, Z_1_FLR, Z_1_FLR + 2.48),
                   (-8.70 - HW2, -8.70 + HW2, *W2_RECT), (-5.70 - HW2, -5.70 + HW2, *W2_RECT)])
    _ext_wall("U", V_C_N - WALL_T, U_W_IN, U_E_IN, nc_ops, inner_face="S", out_dir=+1, ext_a=-1, ext_b=-1)
    for uc in nc_wins:
        add_rect_window(g_trim, g_glass, "U", V_C_N, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=+1, shutters=False)
        add_rect_window(g_trim, g_glass, "U", V_C_N, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1, shutters=False)
    for uc in (-8.70, -5.70):
        add_rect_window(g_trim, g_glass, "U", V_C_N, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1, shutters=False)
        add_ext_double_door(g_trim, g_glass, "U", V_C_N, WALL_T, uc, 1.80, Z_1_FLR, Z_1_FLR + 2.48, out_dir=+1, door_mat="ES_WhiteTrim")

    # Long sloped dark Evans-green fabric rear terrace awning (u=-14.60..-4.50, v=V_C_N..V_C_N+1.90) + NW Raised Concrete Patio Deck!
    aw_poly = [(V_C_N + 0.02, 3.22), (V_C_N + 1.88, 2.52), (V_C_N + 1.88, 2.44), (V_C_N + 0.02, 3.14)]
    g_trim.add_extrude_u(aw_poly, -14.60, -4.50, "ES_AwningGreen")
    g_trim.add_box(-14.60, -4.50, V_C_N + 1.82, V_C_N + 1.88, 2.26, 2.44, "ES_AwningGreen")  # Front valance
    for pu in (-14.40, -10.80, -7.60, -4.65):
        g_site.add_cyl(pu, V_C_N + 1.82, Z_PLINTH + 0.004, 2.28, 0.025, "ES_DarkIron", 8)
    # Raised NW Concrete Golf-Course Patio Deck (u=-14.90..-4.20, v=V_C_N+0.02..V_W_N-0.10, Z=0.00..0.36) + white railing & steps!
    g_site.add_box(-14.90, -4.20, V_C_N + 0.02, V_W_N - 0.10, Z_GRADE, Z_PLINTH, "ES_Concrete")
    # Concrete patio steps descending East from patio onto back golf lawn
    for st in range(3):
        g_site.add_box(-4.18 + st * 0.34, -4.18 + (st + 1) * 0.34, 8.60, 10.60, Z_GRADE, Z_PLINTH - (st + 1) * 0.10, "ES_Concrete")
    # Crisp white colonial railing along North edge of patio deck (posts terminate cleanly beneath top rail -> 0 SAT!)
    g_site.add_box(-14.80, -4.30, V_W_N - 0.23, V_W_N - 0.17, Z_PLINTH + 0.008, Z_PLINTH + 0.06, "ES_WhiteTrim")
    g_site.add_box(-14.80, -4.30, V_W_N - 0.24, V_W_N - 0.16, Z_PLINTH + 0.90, Z_PLINTH + 0.96, "ES_WhiteTrim")
    for k in range(5):
        pu = -14.74 + k * (10.38 / 4.0)
        g_site.add_box(pu - 0.045, pu + 0.045, V_W_N - 0.252, V_W_N - 0.148, Z_PLINTH + 0.064, Z_PLINTH + 0.896, "ES_WhiteTrim")
        g_site.add_box(pu - 0.052, pu + 0.052, V_W_N - 0.258, V_W_N - 0.142, Z_PLINTH + 0.964, Z_PLINTH + 1.005, "ES_WhiteTrim")
    for k in range(1, 56):
        bu = -14.74 + k * (10.38 / 56.0)
        if any(abs(bu - (-14.74 + j * (10.38 / 4.0))) < 0.08 for j in range(5)):
            continue
        g_site.add_box(bu - 0.012, bu + 0.012, V_W_N - 0.212, V_W_N - 0.188, Z_PLINTH + 0.064, Z_PLINTH + 0.896, "ES_WhiteTrim")
    add_iron_patio_set(g_site, -11.40, 10.40, Z_PLINTH)
    add_iron_patio_set(g_site, -7.20, 10.40, Z_PLINTH)

    # Row of 4 Detailed Exterior HVAC Condenser Units along NE Central Rear Wall (louvers, fan grilles, copper conduits!)
    g_site.add_box(2.20, 10.60, V_C_N + 0.08, V_C_N + 1.15, Z_GRADE, 0.12, "ES_Concrete")
    for hu in (3.00, 5.20, 7.40, 9.60):
        vc = V_C_N + 0.62
        # Base pan, recessed dark coil core (strictly inside corner posts -> 0 SAT!), 4 corner housing posts & top cap deck
        g_site.add_box(hu - 0.44, hu + 0.44, vc - 0.42, vc + 0.42, 0.124, 0.19, "ES_HVACGrey")
        g_site.add_box(hu - 0.335, hu + 0.335, vc - 0.315, vc + 0.315, 0.194, 0.90, "ES_CastIron")
        for su in (-0.39, +0.39):
            for sv in (-0.37, +0.37):
                g_site.add_box(hu + su - 0.048, hu + su + 0.048, vc + sv - 0.048, vc + sv + 0.048, 0.194, 0.90, "ES_HVACGrey")
        # 7 horizontal side intake louver slats on West, North & East faces
        for lk in range(7):
            lz = 0.24 + lk * 0.095
            g_site.add_box(hu - 0.33, hu + 0.33, vc + 0.35, vc + 0.43, lz, lz + 0.042, "ES_HVACGrey")
            g_site.add_box(hu - 0.43, hu - 0.37, vc - 0.31, vc + 0.31, lz, lz + 0.042, "ES_HVACGrey")
            g_site.add_box(hu + 0.37, hu + 0.43, vc - 0.31, vc + 0.31, lz, lz + 0.042, "ES_HVACGrey")
        g_site.add_box(hu - 0.44, hu + 0.44, vc - 0.42, vc + 0.42, 0.904, 0.975, "ES_HVACGrey")
        # Top circular fan shroud, recessed fan well, motor hub & 8 non-overlapping radial wire grille spokes!
        g_site.add_cyl(hu, vc, 0.978, 0.992, 0.33, "ES_DarkIron", 18)
        g_site.add_cyl(hu, vc, 0.994, 1.022, 0.065, "ES_HVACGrey", 12)
        for ang_d in range(0, 360, 45):
            ar = math.radians(ang_d)
            g_site.add_tube((hu + 0.074 * math.cos(ar), vc + 0.074 * math.sin(ar), 1.008),
                            (hu + 0.320 * math.cos(ar), vc + 0.320 * math.sin(ar), 1.008), 0.007, "ES_VentMetal", 6)
        g_site.add_tube((hu - 0.12, V_C_N + 0.02, 0.48), (hu - 0.12, vc - 0.34, 0.48), 0.020, "ES_DarkIron", 8)
        g_site.add_tube((hu + 0.12, V_C_N + 0.02, 0.62), (hu + 0.12, vc - 0.34, 0.62), 0.016, "ES_Brass", 8)

    # 6. EAST CROSS-WING EXTERIOR WALLS + TALL NE RED-BRICK CHIMNEY + ICONIC EAST CLASSICAL PORTICO!
    # East Wing South end (v = V_E_S = -11.82): 2 bays 1F & 2F
    es_ops = [(16.50 - HW1, 16.50 + HW1, *W1_RECT), (20.10 - HW1, 20.10 + HW1, *W1_RECT),
              (16.50 - HW2, 16.50 + HW2, *W2_RECT), (20.10 - HW2, 20.10 + HW2, *W2_RECT)]
    _ext_wall("U", V_E_S, U_E_IN, U_E_OUT, es_ops, inner_face="N", out_dir=-1, ext_a=+1, ext_b=+1)
    for uc in (16.50, 20.10):
        add_rect_window(g_trim, g_glass, "U", V_E_S, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=-1, shutters=True)
        add_rect_window(g_trim, g_glass, "U", V_E_S, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1, shutters=True)

    # East Wing North end (v = V_E_N = +11.97): flanking windows around TALL EXTERIOR NE BRICK CHIMNEY at u = 18.30!
    en_ops = [(15.65 - HW1, 15.65 + HW1, *W1_RECT), (20.95 - HW1, 20.95 + HW1, *W1_RECT),
              (15.65 - HW2, 15.65 + HW2, *W2_RECT), (20.95 - HW2, 20.95 + HW2, *W2_RECT)]
    _ext_wall("U", V_E_N - WALL_T, U_E_IN, U_E_OUT, en_ops, inner_face="S", out_dir=+1, ext_a=+1, ext_b=+1, eave_gap=(17.34, 19.26))
    for uc in (15.65, 20.95):
        add_rect_window(g_trim, g_glass, "U", V_E_N, WALL_T, uc, 2 * HW1, *W1_RECT, out_dir=+1, shutters=False)
        add_rect_window(g_trim, g_glass, "U", V_E_N, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat="ES_FrostedGlass", shutters=False)

    # TALL EXTERIOR NE RED-BRICK FIREPLACE CHIMNEY (u=18.30, v=V_E_N..V_E_N+0.92, rising to Z=10.65 w/ white stone medallion!)
    g_shell.add_box(17.15, 19.45, V_E_N + 0.008, V_E_N + 0.92, Z_GRADE, 3.60, "ES_RedBrick")
    g_trim.add_box(17.10, 19.50, V_E_N + 0.008, V_E_N + 0.96, 3.604, 3.72, "ES_Limestone")
    g_shell.add_box(17.38, 19.22, V_E_N + 0.008, V_E_N + 0.84, 3.724, 7.20, "ES_RedBrick")
    g_trim.add_box(17.32, 19.28, V_E_N + 0.008, V_E_N + 0.88, 7.204, 7.32, "ES_Limestone")
    g_shell.add_box(17.55, 19.05, V_E_N + 0.008, V_E_N + 0.78, 7.324, 10.35, "ES_RedBrick")
    # Distinctive white limestone square medallion plaque near chimney top (seen in closeup_north_golf_rear.jpg!)
    g_trim.add_box(17.95, 18.65, V_E_N + 0.786, V_E_N + 0.84, 9.20, 9.90, "ES_Limestone")
    g_trim.add_box(17.46, 19.14, V_E_N + 0.008, V_E_N + 0.86, 10.356, 10.52, "ES_Limestone")
    for cu in (17.95, 18.65):
        g_trim.add_cyl(cu, V_E_N + 0.42, 10.524, 10.88, 0.16, "ES_Terracotta", 12, r_top=0.14)

    # East Wing inner West re-entrant returns (u = U_E_IN)
    _ext_wall("V", U_E_IN, V_E_S + WALL_T, V_C_S, [(-9.90 - HW1, -9.90 + HW1, *W1_RECT), (-9.90 - HW2, -9.90 + HW2, *W2_RECT)], inner_face="E", out_dir=-1)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, -9.90, 2 * HW1, *W1_RECT, out_dir=-1, shutters=False)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, -9.90, 2 * HW2, *W2_RECT, out_dir=-1, shutters=False)

    _ext_wall("V", U_E_IN, V_C_N, V_E_N - WALL_T, [(9.80 - HW1, 9.80 + HW1, *W1_RECT), (9.80 - HW2, 9.80 + HW2, *W2_RECT)], inner_face="E", out_dir=-1)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, 9.80, 2 * HW1, *W1_RECT, out_dir=-1, shutters=False)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, 9.80, 2 * HW2, *W2_RECT, out_dir=-1, glass_mat="ES_FrostedGlass", shutters=False)

    # East Outer Formal Facade Wall (u = U_E_OUT - WALL_T, v = V_E_S+WALL_T..V_E_N-WALL_T): Formal double entry + flanking windows!
    e_vs = [-9.60, -6.40, -1.20, 5.40, 9.80]
    eo_ops = [(vc - HW1, vc + HW1, *W1_RECT) for vc in e_vs] + [(vc - HW2, vc + HW2, *W2_RECT) for vc in e_vs]
    # Grand formal double entry doors centered on East Classical Portico (v = V_PORT_C = +2.09 -> +1.19..+2.99)
    eo_ops.extend([(V_PORT_C - 0.90, V_PORT_C + 0.90, Z_1_FLR, Z_1_FLR + 2.68), (V_PORT_C - HW2, V_PORT_C + HW2, *W2_RECT)])
    _ext_wall("V", U_E_OUT - WALL_T, V_E_S + WALL_T, V_E_N - WALL_T, eo_ops, inner_face="W", out_dir=+1, ext_a=+1, ext_b=+1, eave_gap=(V_PORT_S - 0.09, V_PORT_N + 0.09))
    for vc in e_vs:
        add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 2 * HW1, *W1_RECT, out_dir=+1, shutters=True)
        add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat=("ES_FrostedGlass" if vc > 4.5 else "ES_Glass"), shutters=True)
    add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, V_PORT_C, 2 * HW2, *W2_RECT, out_dir=+1, shutters=True)
    add_ext_double_door(g_trim, g_glass, "V", U_E_OUT, WALL_T, V_PORT_C, 1.80, Z_1_FLR, Z_1_FLR + 2.68, out_dir=+1, door_mat="ES_Mahogany")
    add_carriage_lantern(g_trim, U_E_OUT, V_PORT_C - 1.25, 2.30, "V", +1)
    add_carriage_lantern(g_trim, U_E_OUT, V_PORT_C + 1.25, 2.30, "V", +1)

    # 7. ICONIC EAST FORMAL CLASSICAL PEDIMENTED PORTICO (u = U_E_OUT..U_PORT_E, v = V_PORT_S..V_PORT_N, facing Hilltop Dr!)
    # Raised limestone-capped front porch deck + wide front entry steps descending East
    g_site.add_box(U_E_OUT + 0.01, U_PORT_E, V_PORT_S, V_PORT_N, Z_GRADE, Z_PLINTH, "ES_Limestone")
    for st in range(3):
        g_site.add_box(U_PORT_E + 0.01 + st * 0.38, U_PORT_E + 0.01 + (st + 1) * 0.38, V_PORT_C - 1.55, V_PORT_C + 1.55,
                       Z_GRADE, Z_PLINTH - (st + 1) * 0.10, "ES_Limestone")
    # Winding East formal concrete entry walk connecting front steps toward Hilltop Dr
    g_site.add_box(U_PORT_E + 1.16, U_PORT_E + 3.20, V_PORT_C - 1.20, V_PORT_C + 1.20, Z_GRADE, 0.08, "ES_Concrete")

    # 2 Square Red-Brick Corner Piers (shaft seated cleanly ABOVE limestone base -> 0 SAT!)
    for pv in (V_PORT_S + 0.36, V_PORT_N - 0.36):
        g_trim.add_box(U_PORT_E - 0.72, U_PORT_E, pv - 0.36, pv + 0.36, Z_PLINTH + 0.008, Z_PLINTH + 0.24, "ES_Limestone")
        g_shell.add_box(U_PORT_E - 0.68, U_PORT_E - 0.04, pv - 0.32, pv + 0.32, Z_PLINTH + 0.246, 5.80, "ES_RedBrick")
        g_trim.add_box(U_PORT_E - 0.72, U_PORT_E, pv - 0.36, pv + 0.36, 5.806, 5.96, "ES_WhiteTrim")
    # 4 Classical White Tuscan Columns spanning the East Portico front
    col_vs = [V_PORT_S + 2.35, V_PORT_C - 1.55, V_PORT_C + 1.55, V_PORT_N - 2.35]
    cu_col = U_PORT_E - 0.36
    for pv in col_vs:
        g_trim.add_box(cu_col - 0.28, cu_col + 0.28, pv - 0.28, pv + 0.28, Z_PLINTH + 0.008, Z_PLINTH + 0.24, "ES_Limestone")
        g_trim.add_cyl(cu_col, pv, Z_PLINTH + 0.244, Z_PLINTH + 0.38, 0.24, "ES_WhiteTrim", 18, r_top=0.20)
        g_trim.add_cyl(cu_col, pv, Z_PLINTH + 0.384, 5.68, 0.205, "ES_WhiteTrim", 20, r_top=0.180)
        g_trim.add_cyl(cu_col, pv, 5.684, 5.82, 0.19, "ES_WhiteTrim", 18, r_top=0.25)
        g_trim.add_box(cu_col - 0.28, cu_col + 0.28, pv - 0.28, pv + 0.28, 5.824, 5.96, "ES_WhiteTrim")
    # White Colonial Porch Balustrades between piers & flanking columns (leaving central entry bay open!)
    for va, vb in ((V_PORT_S + 0.70, col_vs[0] - 0.26), (col_vs[0] + 0.26, col_vs[1] - 0.26),
                   (col_vs[2] + 0.26, col_vs[3] - 0.26), (col_vs[3] + 0.26, V_PORT_N - 0.70)):
        g_trim.add_box(cu_col - 0.035, cu_col + 0.035, va, vb, Z_PLINTH + 0.10, Z_PLINTH + 0.16, "ES_WhiteTrim")
        g_trim.add_box(cu_col - 0.045, cu_col + 0.045, va, vb, Z_PLINTH + 0.88, Z_PLINTH + 0.94, "ES_WhiteTrim")
        nb = max(2, int((vb - va) / 0.16))
        for k in range(1, nb):
            bv = va + (vb - va) * (k / nb)
            g_trim.add_box(cu_col - 0.015, cu_col + 0.015, bv - 0.015, bv + 0.015, Z_PLINTH + 0.164, Z_PLINTH + 0.876, "ES_WhiteTrim")
    # Side porch balustrades (South & North returns)
    for pv in (V_PORT_S + 0.36, V_PORT_N - 0.36):
        g_trim.add_box(U_E_OUT + 0.04, U_PORT_E - 0.72, pv - 0.035, pv + 0.035, Z_PLINTH + 0.10, Z_PLINTH + 0.16, "ES_WhiteTrim")
        g_trim.add_box(U_E_OUT + 0.04, U_PORT_E - 0.72, pv - 0.045, pv + 0.045, Z_PLINTH + 0.88, Z_PLINTH + 0.94, "ES_WhiteTrim")
        for k in range(1, 14):
            bu = U_E_OUT + 0.04 + (U_PORT_E - 0.76 - U_E_OUT) * (k / 14.0)
            g_trim.add_box(bu - 0.015, bu + 0.015, pv - 0.015, pv + 0.015, Z_PLINTH + 0.164, Z_PLINTH + 0.876, "ES_WhiteTrim")

    # White Classical Entablature, Porch Ceiling Soffit & Full Triangular Gable Pediment w/ Round Evans Scholars Crest!
    g_trim.add_box(U_E_OUT + 0.01, U_PORT_E + 0.08, V_PORT_S - 0.08, V_PORT_N + 0.08, 5.966, 6.46, "ES_WhiteTrim", {"D": "ES_PlasterCeiling"})
    ped_tri = [(V_PORT_S - 0.08, 6.466), (V_PORT_N + 0.08, 6.466), (V_PORT_C, Z_RIDGE - 0.18)]
    g_trim.add_extrude_u(ped_tri, U_PORT_E - 0.38, U_PORT_E + 0.02, "ES_WhiteTrim")
    # True circular gold-rimmed Evans Scholars Pediment Crest Medallion centered on white East gable tympanum!
    g_trim.add_medallion_u(U_PORT_E + 0.024, U_PORT_E + 0.068, V_PORT_C, 7.72, 0.82, "ES_GoldDome", "ES_PedimentCrest", segs=28)

    # 8. EAST LAWN FLAGPOLE & BRICK/LIMESTONE "EVANS SCHOLARS / 1001 HILLTOP DRIVE" MONUMENT SIGN!
    # Flagpole (US Flag + Evans Green Chapter Flag as clean non-overlapping manifold cloth geometry, 0 SAT / 0 FONT!)
    fu, fv = U_PORT_E + 1.80, V_PORT_S - 2.20
    g_site.add_cyl(fu, fv, Z_GRADE, 0.18, 0.32, "ES_Concrete", 14)
    g_site.add_cyl(fu, fv, 0.184, 8.20, 0.048, "ES_VentMetal", 12, r_top=0.028)
    g_site.add_sphere(fu, fv, 8.24, 0.075, 0.075, 0.075, "ES_GoldDome", 12, 8)
    # US Flag (upper: cleanly tiled non-overlapping canton & 11 red/white stripes -> 0 SAT!)
    g_site.add_box(fu + 0.04, fu + 0.62, fv - 0.015, fv + 0.015, 7.60, 8.05, "ES_FlagNavy")
    for k in range(11):
        za = 7.20 + k * (0.85 / 11.0)
        zb = za + (0.85 / 11.0) - 0.002
        x_a = fu + 0.624 if zb > 7.595 else fu + 0.04
        g_site.add_box(x_a, fu + 1.45, fv - 0.015, fv + 0.015, za, zb, "ES_FlagRed" if k % 2 == 0 else "ES_WhiteTrim")
    # Evans Green Flag (lower: gold medallion proud by 8mm -> 0 SAT!)
    g_site.add_box(fu + 0.04, fu + 1.25, fv - 0.012, fv + 0.012, 6.30, 7.05, "ES_EvansGreen")
    g_site.add_box(fu + 0.42, fu + 0.86, fv - 0.021, fv - 0.014, 6.46, 6.89, "ES_GoldDome")
    g_site.add_box(fu + 0.42, fu + 0.86, fv + 0.014, fv + 0.021, 6.46, 6.89, "ES_GoldDome")

    # Low Brick & Limestone Monument Sign near SE Hilltop Dr approach (u=U_E_OUT+1.4, v=V_E_S+1.4, facing East!)
    mu, mv = U_E_OUT + 1.60, V_E_S + 2.20
    g_site.add_box(mu - 0.30, mu + 0.30, mv - 1.55, mv + 1.55, Z_GRADE, 0.22, "ES_Limestone")
    for pv in (mv - 1.32, mv + 1.32):
        g_site.add_box(mu - 0.24, mu + 0.24, pv - 0.22, pv + 0.22, 0.224, 1.38, "ES_RedBrick")
        g_site.add_box(mu - 0.28, mu + 0.28, pv - 0.26, pv + 0.26, 1.384, 1.48, "ES_Limestone")
    g_site.add_box(mu - 0.16, mu + 0.16, mv - 1.09, mv + 1.09, 0.224, 1.24, "ES_Limestone")
    g_site.add_uv01_panel("V", mu + 0.168, +1, mv, 0.74, 2.08, 0.96, "ES_MonumentSign")
    g_site.add_uv01_panel("V", mu - 0.168, -1, mv, 0.74, 2.08, 0.96, "ES_MonumentSign")

    # 9. ROOF, CUPOLA, DOWNSPOUTS & LAYERED BOTANICAL FOUNDATION SHRUBS
    build_hipped_gabled_roof(g_roof, g_trim)
    for du, dv, ou, ov, dz0 in (
        (U_W_OUT - 0.06, V_W_S + 0.14, -1, 0, Z_GRADE), (U_W_IN + 0.06, V_W_S + 0.14, +1, 0, Z_GRADE),
        (U_W_OUT - 0.06, V_W_N - 0.14, -1, 0, Z_GRADE), (U_W_IN + 0.06, V_W_N - 0.14, +1, 0, Z_PLINTH),
        (U_E_IN - 0.06, V_E_S + 0.14, -1, 0, Z_GRADE),  (U_E_OUT + 0.06, V_E_S + 0.14, +1, 0, Z_GRADE),
        (U_E_IN - 0.06, V_E_N - 0.14, -1, 0, Z_GRADE),  (U_E_OUT + 0.06, V_E_N - 0.14, +1, 0, Z_GRADE),
    ):
        add_downspout(g_trim, du, dv, dz0, Z_EAVE - 0.23, out_u=ou, out_v=ov)

    # Lush continuous layered foundation boxwood hedges along South, East & West foundation beds!
    shrub_spots = [
        (-11.8, V_C_S - 0.82, 0.66, 0.88), (-9.8, V_C_S - 0.82, 0.62, 0.82), (-7.6, V_C_S - 0.82, 0.68, 0.90),
        (-5.6, V_C_S - 0.82, 0.62, 0.82), (0.2, V_C_S - 0.82, 0.66, 0.88), (2.2, V_C_S - 0.82, 0.64, 0.84),
        (4.4, V_C_S - 0.82, 0.68, 0.90), (6.6, V_C_S - 0.82, 0.64, 0.86), (8.8, V_C_S - 0.82, 0.66, 0.88),
        (10.8, V_C_S - 0.82, 0.62, 0.82),
        (U_E_OUT + 0.85, -8.2, 0.68, 0.92), (U_E_OUT + 0.85, -6.6, 0.64, 0.86), (U_E_OUT + 0.85, -5.1, 0.66, 0.88),
        (U_E_OUT + 0.85, 9.2, 0.66, 0.90), (U_E_OUT + 0.85, 10.9, 0.68, 0.92),
        (-22.8, V_W_S - 0.85, 0.68, 0.90), (-19.6, V_W_S - 0.85, 0.64, 0.84), (-16.2, V_W_S - 0.85, 0.66, 0.88),
    ]
    for idx, (su, sv, sr, sh) in enumerate(shrub_spots):
        add_botanical_shrub(g_site, su, sv, Z_GRADE, sr, sh, seed=idx)


# ==============================================================================
# 6. INTERIOR MILLWORK, DOORS, STAIRS & MUSEUM-GRADE FURNITURE HELPERS
# ==============================================================================
def add_baseboard_crown(g: MeshGroup, axis: str, wall_face: float, out_dir: int,
                        s0: float, s1: float, z_flr: float, z_clg: float, wainscot: bool = False):
    if s1 <= s0 + 0.12:
        return
    MILLWORK_REG.append((axis, wall_face, out_dir, s0, s1, z_flr))
    def _strip(d0, d1, za, zb, mat="ES_WhiteTrim"):
        c0, c1 = (wall_face + d0, wall_face + d1) if out_dir > 0 else (wall_face - d1, wall_face - d0)
        if axis == "U":
            g.add_box(s0 + 0.01, s1 - 0.01, c0, c1, za, zb, mat)
        else:
            g.add_box(c0, c1, s0 + 0.01, s1 - 0.01, za, zb, mat)
    _strip(0.008, 0.024, z_flr + 0.014, z_flr + 0.125, "ES_WhiteTrim")
    _strip(0.008, 0.032, z_clg - 0.090, z_clg - 0.010, "ES_WhiteTrim")
    if wainscot:
        _strip(0.008, 0.020, z_flr + 0.133, z_flr + 0.98, "ES_Wainscot")
        _strip(0.008, 0.034, z_flr + 0.988, z_flr + 1.045, "ES_WhiteTrim")


def add_cased_opening_trim(g: MeshGroup, axis: str, wall_c: float, wall_t: float,
                           s0: float, s1: float, z_flr: float, z_top: float):
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + wall_t + 0.04, s0 - 0.13, s1 + 0.13, z_flr))
    for d0, d1 in ((wall_c - 0.028, wall_c - 0.008), (wall_c + wall_t + 0.008, wall_c + wall_t + 0.028)):
        if axis == "V":
            g.add_box(d0, d1, s0 - 0.09, s0 - 0.008, z_flr + 0.014, z_top + 0.005, "ES_WhiteTrim")
            g.add_box(d0, d1, s1 + 0.008, s1 + 0.09, z_flr + 0.014, z_top + 0.005, "ES_WhiteTrim")
            g.add_box(d0, d1, s0 - 0.10, s1 + 0.10, z_top + 0.012, z_top + 0.11, "ES_WhiteTrim")
        else:
            g.add_box(s0 - 0.09, s0 - 0.008, d0, d1, z_flr + 0.014, z_top + 0.005, "ES_WhiteTrim")
            g.add_box(s1 + 0.008, s1 + 0.09, d0, d1, z_flr + 0.014, z_top + 0.005, "ES_WhiteTrim")
            g.add_box(s0 - 0.10, s1 + 0.10, d0, d1, z_top + 0.012, z_top + 0.11, "ES_WhiteTrim")


def add_interior_door(g_furn: MeshGroup, axis: str, wall_c: float, s_c: float, z_flr: float,
                      w: float = 0.90, h: float = 2.12, plaque: bool = False):
    hs = w * 0.5
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + INT_T + 0.04, s_c - hs - 0.10, s_c + hs + 0.10, z_flr))
    c0, c1 = wall_c - 0.018, wall_c + INT_T + 0.018
    cm = wall_c + INT_T * 0.5
    ds0, ds1 = s_c - hs + 0.042, s_c + hs - 0.042
    lv = ds1 - 0.052
    if axis == "V":
        g_furn.add_box(c0, c1, s_c - hs - 0.055, s_c - hs + 0.032, z_flr + 0.016, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(c0, c1, s_c + hs - 0.032, s_c + hs + 0.055, z_flr + 0.016, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(c0, c1, s_c - hs - 0.065, s_c + hs + 0.065, z_flr + h + 0.048, z_flr + h + 0.11, "ES_WhiteTrim")
        g_furn.add_box(c0, c1, s_c - hs + 0.038, s_c + hs - 0.038, z_flr + h - 0.032, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(cm - 0.020, cm + 0.020, ds0, ds1, z_flr + 0.020, z_flr + h - 0.040, "ES_Walnut")
        for pa, pb in ((cm - 0.034, cm - 0.026), (cm + 0.026, cm + 0.034)):
            for sa, sb in ((ds0 + 0.095, s_c - 0.04), (s_c + 0.04, ds1 - 0.095)):
                for za, zb in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(pa, pb, sa, sb, za, zb, "ES_Mahogany")
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(cm - 0.024, ds0 + 0.008, hz - 0.04, hz + 0.04, 0.009, "ES_Brass", 8)
        for uh, sgn in ((cm - 0.021, -1), (cm + 0.021, +1)):
            g_furn.add_tube((uh, lv, z_flr + 0.96), (uh + sgn * 0.011, lv, z_flr + 0.96), 0.022, "ES_Brass", 10)
            g_furn.add_tube((uh + sgn * 0.011, lv, z_flr + 0.96), (uh + sgn * 0.056, lv, z_flr + 0.96), 0.009, "ES_Brass", 8)
            g_furn.add_tube((uh + sgn * 0.056, lv, z_flr + 0.96), (uh + sgn * 0.056, lv - 0.095, z_flr + 0.96), 0.009, "ES_Brass", 8)
        if plaque:
            g_furn.add_box(wall_c - 0.020, wall_c - 0.008, s_c + hs + 0.10, s_c + hs + 0.22, z_flr + 1.46, z_flr + 1.56, "ES_Brass")
            g_furn.add_box(wall_c + INT_T + 0.008, wall_c + INT_T + 0.020, s_c + hs + 0.10, s_c + hs + 0.22, z_flr + 1.46, z_flr + 1.56, "ES_Brass")
    else:
        g_furn.add_box(s_c - hs - 0.055, s_c - hs + 0.032, c0, c1, z_flr + 0.016, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(s_c + hs - 0.032, s_c + hs + 0.055, c0, c1, z_flr + 0.016, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(s_c - hs - 0.065, s_c + hs + 0.065, c0, c1, z_flr + h + 0.048, z_flr + h + 0.11, "ES_WhiteTrim")
        g_furn.add_box(s_c - hs + 0.038, s_c + hs - 0.038, c0, c1, z_flr + h - 0.032, z_flr + h + 0.04, "ES_WhiteTrim")
        g_furn.add_box(ds0, ds1, cm - 0.020, cm + 0.020, z_flr + 0.020, z_flr + h - 0.040, "ES_Walnut")
        for pa, pb in ((cm - 0.034, cm - 0.026), (cm + 0.026, cm + 0.034)):
            for sa, sb in ((ds0 + 0.095, s_c - 0.04), (s_c + 0.04, ds1 - 0.095)):
                for za, zb in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(sa, sb, pa, pb, za, zb, "ES_Mahogany")
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(ds0 + 0.008, cm - 0.024, hz - 0.04, hz + 0.04, 0.009, "ES_Brass", 8)
        for vh, sgn in ((cm - 0.021, -1), (cm + 0.021, +1)):
            g_furn.add_tube((lv, vh, z_flr + 0.96), (lv, vh + sgn * 0.011, z_flr + 0.96), 0.022, "ES_Brass", 10)
            g_furn.add_tube((lv, vh + sgn * 0.011, z_flr + 0.96), (lv, vh + sgn * 0.056, z_flr + 0.96), 0.009, "ES_Brass", 8)
            g_furn.add_tube((lv, vh + sgn * 0.056, z_flr + 0.96), (lv - 0.095, vh + sgn * 0.056, z_flr + 0.96), 0.009, "ES_Brass", 8)
        if plaque:
            g_furn.add_box(s_c + hs + 0.10, s_c + hs + 0.22, wall_c - 0.020, wall_c - 0.008, z_flr + 1.46, z_flr + 1.56, "ES_Brass")
            g_furn.add_box(s_c + hs + 0.10, s_c + hs + 0.22, wall_c + INT_T + 0.008, wall_c + INT_T + 0.020, z_flr + 1.46, z_flr + 1.56, "ES_Brass")


def add_balustrade(g: MeshGroup, axis: str, c: float, s0: float, s1: float, z0: float, z1: float,
                   post_step: float = 1.8, end_posts: bool = True):
    L = s1 - s0
    if L < 0.15:
        return
    n_p = max(2, int(round(L / post_step)) + 1)
    p_indices = range(n_p) if end_posts else range(1, n_p - 1)
    if axis == "U":
        g.add_box(s0, s1, c - 0.032, c + 0.032, z0, z0 + 0.05, "ES_WhiteTrim")
        g.add_box(s0, s1, c - 0.042, c + 0.042, z1 - 0.06, z1, "ES_Walnut")
        for k in p_indices:
            sp = s0 + L * (k / (n_p - 1))
            g.add_box(sp - 0.048, sp + 0.048, c - 0.048, c + 0.048, z0 + 0.054, z1 - 0.064, "ES_WhiteTrim")
            g.add_box(sp - 0.056, sp + 0.056, c - 0.056, c + 0.056, z1 + 0.002, z1 + 0.045, "ES_Walnut")
        n_b = max(2, int(L / 0.14))
        for k in range(1, n_b):
            sb = s0 + L * (k / n_b)
            if any(abs(sb - (s0 + L * (j / (n_p - 1)))) < 0.09 for j in p_indices):
                continue
            g.add_box(sb - 0.014, sb + 0.014, c - 0.014, c + 0.014, z0 + 0.054, z1 - 0.064, "ES_WhiteTrim")
    else:
        g.add_box(c - 0.032, c + 0.032, s0, s1, z0, z0 + 0.05, "ES_WhiteTrim")
        g.add_box(c - 0.042, c + 0.042, s0, s1, z1 - 0.06, z1, "ES_Walnut")
        for k in p_indices:
            sp = s0 + L * (k / (n_p - 1))
            g.add_box(c - 0.048, c + 0.048, sp - 0.048, sp + 0.048, z0 + 0.054, z1 - 0.064, "ES_WhiteTrim")
            g.add_box(c - 0.056, c + 0.056, sp - 0.056, sp + 0.056, z1 + 0.002, z1 + 0.045, "ES_Walnut")
        n_b = max(2, int(L / 0.14))
        for k in range(1, n_b):
            sb = s0 + L * (k / n_b)
            if any(abs(sb - (s0 + L * (j / (n_p - 1)))) < 0.09 for j in p_indices):
                continue
            g.add_box(c - 0.014, c + 0.014, sb - 0.014, sb + 0.014, z0 + 0.054, z1 - 0.064, "ES_WhiteTrim")


def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                     axis: str = "U", run_dir: int = +1, n_steps: int = 16, top_newels: bool = False):
    dz = (z1 - z0) / n_steps
    if axis == "U":
        L = u1 - u0; ds = L / n_steps
        for k in range(n_steps):
            sa = (u0 + k * ds) if run_dir > 0 else (u1 - (k + 1) * ds)
            sb = sa + ds; zt = z0 + (k + 1) * dz
            g.add_box(sa + 0.002, sb - 0.002, v0 + 0.062, v1 - 0.062, zt - 0.036, zt, "ES_WarmOak")
            rz0 = (z0 + 0.012) if k == 0 else (zt - dz)
            g.add_box((sa + 0.002 if run_dir > 0 else sb - 0.025), (sa + 0.025 if run_dir > 0 else sb - 0.002),
                      v0 + 0.062, v1 - 0.062, rz0, zt - 0.038, "ES_WhiteTrim")
        ua, ub = (u0, u1) if run_dir > 0 else (u1, u0)
        sof = [(ua + run_dir * 0.04, z0 + 0.022), (ua + run_dir * 0.24, z0 + 0.022), (ub, z1 - 0.24), (ub, z1 - 0.04), (ua + run_dir * 0.04, z0 + 0.14)]
        g.add_extrude_v(sof, v0 + 0.074, v1 - 0.074, "ES_PlasterCeiling")
        for rc in (v0 + 0.03, v1 - 0.03):
            g.add_extrude_v([(ua, z0), (ub, z1 - 0.16), (ub, z1), (ua, z0 + 0.20)], rc - 0.024, rc + 0.024, "ES_WhiteTrim")
            g.add_extrude_v([(ua, z0 + 0.88), (ub, z1 + 0.88), (ub, z1 + 0.94), (ua, z0 + 0.94)], rc - 0.032, rc + 0.032, "ES_Walnut")
            na_u = ua - run_dir * 0.056
            g.add_box(na_u - 0.048, na_u + 0.048, rc - 0.048, rc + 0.048, z0 + 0.008, z0 + 0.96, "ES_WhiteTrim")
            g.add_box(na_u - 0.056, na_u + 0.056, rc - 0.056, rc + 0.056, z0 + 0.962, z0 + 1.005, "ES_Walnut")
            if top_newels:
                nb_u = ub + run_dir * 0.056
                g.add_box(nb_u - 0.048, nb_u + 0.048, rc - 0.048, rc + 0.048, z1 + 0.006, z1 + 0.96, "ES_WhiteTrim")
                g.add_box(nb_u - 0.056, nb_u + 0.056, rc - 0.056, rc + 0.056, z1 + 0.962, z1 + 1.005, "ES_Walnut")
            for k in range(1, n_steps):
                frac = k / n_steps
                su, zb = ua + (ub - ua) * frac, z0 + (z1 - z0) * frac
                g.add_box(su - 0.013, su + 0.013, rc - 0.013, rc + 0.013, zb + 0.04, zb + 0.88, "ES_WhiteTrim")
    else:
        L = v1 - v0; ds = L / n_steps
        for k in range(n_steps):
            sa = (v0 + k * ds) if run_dir > 0 else (v1 - (k + 1) * ds)
            sb = sa + ds; zt = z0 + (k + 1) * dz
            g.add_box(u0 + 0.062, u1 - 0.062, sa + 0.002, sb - 0.002, zt - 0.036, zt, "ES_WarmOak")
            rz0 = (z0 + 0.012) if k == 0 else (zt - dz)
            g.add_box(u0 + 0.062, u1 - 0.062, (sa + 0.002 if run_dir > 0 else sb - 0.025), (sa + 0.025 if run_dir > 0 else sb - 0.002),
                      rz0, zt - 0.038, "ES_WhiteTrim")
        va, vb = (v0, v1) if run_dir > 0 else (v1, v0)
        sof = [(va + run_dir * 0.04, z0 + 0.022), (va + run_dir * 0.24, z0 + 0.022), (vb, z1 - 0.24), (vb, z1 - 0.04), (va + run_dir * 0.04, z0 + 0.14)]
        g.add_extrude_u(sof, u0 + 0.074, u1 - 0.074, "ES_PlasterCeiling")
        for rc in (u0 + 0.03, u1 - 0.03):
            g.add_extrude_u([(va, z0), (vb, z1 - 0.16), (vb, z1), (va, z0 + 0.20)], rc - 0.024, rc + 0.024, "ES_WhiteTrim")
            g.add_extrude_u([(va, z0 + 0.88), (vb, z1 + 0.88), (vb, z1 + 0.94), (va, z0 + 0.94)], rc - 0.032, rc + 0.032, "ES_Walnut")
            na_v = va - run_dir * 0.056
            g.add_box(rc - 0.048, rc + 0.048, na_v - 0.048, na_v + 0.048, z0 + 0.008, z0 + 0.96, "ES_WhiteTrim")
            g.add_box(rc - 0.056, rc + 0.056, na_v - 0.056, na_v + 0.056, z0 + 0.962, z0 + 1.005, "ES_Walnut")
            for k in range(1, n_steps):
                frac = k / n_steps
                sv, zb = va + (vb - va) * frac, z0 + (z1 - z0) * frac
                g.add_box(rc - 0.013, rc + 0.013, sv - 0.013, sv + 0.013, zb + 0.04, zb + 0.88, "ES_WhiteTrim")


def add_sofa(g: MeshGroup, u: float, v: float, z0: float, length: float, depth: float,
             facing: str = "N", fabric: str = "ES_SofaGreen", pillow_mat: str = "ES_GoldAccent"):
    hl, hd = length * 0.5, depth * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hl, u + hl, v - hd, v + hd
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "ES_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        for au0, au1, ac in ((u0, u0 + 0.15, u0 + 0.075), (u1 - 0.15, u1, u1 - 0.075)):
            g.add_box(au0, au1, v0 + 0.02, v1 - 0.02, z0 + 0.295, z0 + 0.56, fabric)
            g.add_tube((ac, v0 + 0.04, z0 + 0.57), (ac, v1 - 0.04, z0 + 0.57), 0.062, fabric, 12)
        if facing == "N":
            prof = [(v0 + 0.02, z0 + 0.295), (v0 + 0.14, z0 + 0.295), (v0 + 0.14, z0 + 0.725),
                    (v0 + 0.06, z0 + 0.725), (v0 + 0.036, z0 + 0.715), (v0 + 0.024, z0 + 0.695), (v0 + 0.02, z0 + 0.675)]
            cv0, cv1, bv, pv = v0 + 0.13, v1 - 0.02, v0 + 0.195, v0 + 0.325
        else:
            prof = [(v1 - 0.14, z0 + 0.295), (v1 - 0.02, z0 + 0.295), (v1 - 0.02, z0 + 0.675),
                    (v1 - 0.024, z0 + 0.695), (v1 - 0.036, z0 + 0.715), (v1 - 0.06, z0 + 0.725), (v1 - 0.14, z0 + 0.725)]
            cv0, cv1, bv, pv = v0 + 0.02, v1 - 0.13, v1 - 0.195, v1 - 0.325
        g.add_extrude_u(prof, u0 + 0.165, u1 - 0.165, fabric)
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca, cb = u0 + 0.17 + k * cw + 0.015, u0 + 0.17 + (k + 1) * cw - 0.015
            g.add_box(ca, cb, cv0 + 0.02, cv1 - 0.04, z0 + 0.304, z0 + 0.44, fabric)
            vf = cv1 - 0.04 if facing == "N" else cv0 + 0.04
            g.add_tube((ca + 0.022, vf, z0 + 0.372), (cb - 0.022, vf, z0 + 0.372), 0.056, fabric, 10)
            g.add_box(ca + 0.008, cb - 0.008, bv - 0.065, bv + 0.065, z0 + 0.448, z0 + 0.765, fabric)
            g.add_tube((ca + 0.028, bv, z0 + 0.765), (cb - 0.028, bv, z0 + 0.765), 0.052, fabric, 12)
        if length >= 1.5:
            g.add_sphere(u0 + 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
            g.add_sphere(u1 - 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
    else:
        u0, u1, v0, v1 = u - hd, u + hd, v - hl, v + hl
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "ES_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        for av0, av1, ac in ((v0, v0 + 0.15, v0 + 0.075), (v1 - 0.15, v1, v1 - 0.075)):
            g.add_box(u0 + 0.02, u1 - 0.02, av0, av1, z0 + 0.295, z0 + 0.56, fabric)
            g.add_tube((u0 + 0.04, ac, z0 + 0.57), (u1 - 0.04, ac, z0 + 0.57), 0.062, fabric, 12)
        if facing == "E":
            prof = [(u0 + 0.02, z0 + 0.295), (u0 + 0.14, z0 + 0.295), (u0 + 0.14, z0 + 0.725),
                    (u0 + 0.06, z0 + 0.725), (u0 + 0.036, z0 + 0.715), (u0 + 0.024, z0 + 0.695), (u0 + 0.02, z0 + 0.675)]
            cu0, cu1, bu, pu = u0 + 0.13, u1 - 0.02, u0 + 0.195, u0 + 0.325
        else:
            prof = [(u1 - 0.14, z0 + 0.295), (u1 - 0.02, z0 + 0.295), (u1 - 0.02, z0 + 0.675),
                    (u1 - 0.024, z0 + 0.695), (u1 - 0.036, z0 + 0.715), (u1 - 0.06, z0 + 0.725), (u1 - 0.14, z0 + 0.725)]
            cu0, cu1, bu, pu = u0 + 0.02, u1 - 0.13, u1 - 0.195, u1 - 0.325
        g.add_extrude_v(prof, v0 + 0.165, v1 - 0.165, fabric)
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca, cb = v0 + 0.17 + k * cw + 0.015, v0 + 0.17 + (k + 1) * cw - 0.015
            g.add_box(cu0 + 0.02, cu1 - 0.04, ca, cb, z0 + 0.304, z0 + 0.44, fabric)
            uf = cu1 - 0.04 if facing == "E" else cu0 + 0.04
            g.add_tube((uf, ca + 0.022, z0 + 0.372), (uf, cb - 0.022, z0 + 0.372), 0.056, fabric, 10)
            g.add_box(bu - 0.065, bu + 0.065, ca + 0.008, cb - 0.008, z0 + 0.448, z0 + 0.765, fabric)
            g.add_tube((bu, ca + 0.028, z0 + 0.765), (bu, cb - 0.028, z0 + 0.765), 0.052, fabric, 12)
        if length >= 1.5:
            g.add_sphere(pu, v0 + 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)
            g.add_sphere(pu, v1 - 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)


def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "ES_Walnut", runner_mat: str | None = None, leg_mat: str | None = None):
    lm = leg_mat or top_mat
    g.add_box(u0, u1, v0, v1, z0 + h - 0.042, z0 + h, top_mat)
    g.add_box(u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, z0 + h - 0.105, z0 + h - 0.046, lm)
    for lu in (u0 + 0.11, u1 - 0.11):
        for lv in (v0 + 0.11, v1 - 0.11):
            g.add_cyl(lu, lv, z0, z0 + h - 0.107, 0.024, lm, 10, r_top=0.034)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5 * (v0 + v1)
            g.add_box(u0 + 0.14, u1 - 0.14, vm - 0.16, vm + 0.16, z0 + h + 0.004, z0 + h + 0.012, runner_mat)
        else:
            um = 0.5 * (u0 + u1)
            g.add_box(um - 0.16, um + 0.16, v0 + 0.14, v1 - 0.14, z0 + h + 0.004, z0 + h + 0.012, runner_mat)


def add_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
              seat_mat: str = "ES_SofaGreen", frame_mat: str = "ES_Walnut"):
    hs = 0.22
    for lu in (u - hs + 0.03, u + hs - 0.03):
        for lv in (v - hs + 0.03, v + hs - 0.03):
            g.add_cyl(lu, lv, z0, z0 + 0.44, 0.016, frame_mat, 8)
    g.add_box(u - hs, u + hs, v - hs, v + hs, z0 + 0.442, z0 + 0.478, frame_mat)
    sv0 = (v - hs + 0.045) if facing == "N" else (v - hs + 0.02)
    sv1 = (v + hs - 0.045) if facing == "S" else (v + hs - 0.02)
    su0 = (u - hs + 0.045) if facing == "E" else (u - hs + 0.02)
    su1 = (u + hs - 0.045) if facing == "W" else (u + hs - 0.02)
    g.add_box(su0, su1, sv0, sv1, z0 + 0.488, z0 + 0.524, seat_mat)
    if facing in ("N", "S"):
        bv = (v - hs + 0.02) if facing == "N" else (v + hs - 0.02)
        for du in (-hs + 0.025, hs - 0.025):
            g.add_box(u + du - 0.018, u + du + 0.018, bv - 0.018, bv + 0.018, z0 + 0.480, z0 + 0.864, frame_mat)
        g.add_box(u - hs + 0.01, u + hs - 0.01, bv - 0.018, bv + 0.018, z0 + 0.870, z0 + 0.930, frame_mat)
        for du in (-0.09, 0.0, 0.09):
            g.add_box(u + du - 0.016, u + du + 0.016, bv - 0.008, bv + 0.008, z0 + 0.486, z0 + 0.862, frame_mat)
    else:
        bu = (u - hs + 0.02) if facing == "E" else (u + hs - 0.02)
        for dv in (-hs + 0.025, hs - 0.025):
            g.add_box(bu - 0.018, bu + 0.018, v + dv - 0.018, v + dv + 0.018, z0 + 0.480, z0 + 0.864, frame_mat)
        g.add_box(bu - 0.018, bu + 0.018, v - hs + 0.01, v + hs - 0.01, z0 + 0.870, z0 + 0.930, frame_mat)
        for dv in (-0.09, 0.0, 0.09):
            g.add_box(bu - 0.008, bu + 0.008, v + dv - 0.016, v + dv + 0.016, z0 + 0.486, z0 + 0.862, frame_mat)


def add_billiards_table(g: MeshGroup, u: float, v: float, z0: float):
    """Custom collegiate walnut & emerald-felt billiards table w/ 6 pockets, cue balls & rack (0 SAT / 0 float!)."""
    hl, hw = 1.28, 0.68
    for lu in (u - hl + 0.22, u + hl - 0.22):
        for lv in (v - hw + 0.16, v + hw - 0.16):
            g.add_cyl(lu, lv, z0, z0 + 0.64, 0.055, "ES_Walnut", 12, r_top=0.072)
    g.add_box(u - hl, u + hl, v - hw, v + hw, z0 + 0.644, z0 + 0.78, "ES_Walnut")
    # Emerald playing bed slightly recessed inside walnut cushion rails
    g.add_box(u - hl + 0.10, u + hl - 0.10, v - hw + 0.10, v + hw - 0.10, z0 + 0.784, z0 + 0.808, "ES_PoolFelt")
    # 4 perimeter walnut cushion rails
    g.add_box(u - hl, u + hl, v - hw, v - hw + 0.095, z0 + 0.784, z0 + 0.855, "ES_Mahogany")
    g.add_box(u - hl, u + hl, v + hw - 0.095, v + hw, z0 + 0.784, z0 + 0.855, "ES_Mahogany")
    g.add_box(u - hl, u - hl + 0.095, v - hw + 0.098, v + hw - 0.098, z0 + 0.784, z0 + 0.855, "ES_Mahogany")
    g.add_box(u + hl - 0.095, u + hl, v - hw + 0.098, v + hw - 0.098, z0 + 0.784, z0 + 0.855, "ES_Mahogany")
    # 6 dark pocket wells recessed cleanly inside inner playing corners (flush below cushion rail top -> 0 SAT!)
    for pu in (u - hl + 0.145, u, u + hl - 0.145):
        for pv in (v - hw + 0.145, v + hw - 0.145):
            g.add_cyl(pu, pv, z0 + 0.810, z0 + 0.822, 0.042, "ES_DarkIron", 14)
    g.add_sphere(u - 0.65, v, z0 + 0.838, 0.028, 0.028, 0.028, "ES_BedSheet", 10, 8)
    ball_mats = ["ES_GoldAccent", "ES_FlagRed", "ES_SofaGreen", "ES_BookNavy", "ES_DetOrg", "ES_DarkIron"]
    bi = 0
    for row in range(3):
        for col in range(row + 1):
            bu = u + 0.48 + row * 0.056
            bv = v + (col - row * 0.5) * 0.060
            g.add_sphere(bu, bv, z0 + 0.838, 0.028, 0.028, 0.028, ball_mats[bi % len(ball_mats)], 10, 8)
            bi += 1


def add_bookcase(g: MeshGroup, u: float, v: float, z0: float, width: float = 1.45, h: float = 2.05, facing: str = "S"):
    hw, d = width * 0.5, 0.34
    bmats = ["ES_BookGreen", "ES_BookGold", "ES_BookCrimson", "ES_BookNavy", "ES_BookIvory"]
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        u0, u1 = u - hw, u + hw
        bk0, bk1 = (v0, v0 + 0.024) if facing == "N" else (v1 - 0.024, v1)
        g.add_box(u0 + 0.036, u1 - 0.036, bk0, bk1, z0 + 0.008, z0 + h - 0.008, "ES_Walnut")
        g.add_box(u0, u0 + 0.032, v0, v1, z0, z0 + h, "ES_Walnut")
        g.add_box(u1 - 0.032, u1, v0, v1, z0, z0 + h, "ES_Walnut")
        g.add_box(u0 - 0.015, u1 + 0.015, v0 - 0.01, v1 + 0.01, z0 + h + 0.004, z0 + h + 0.045, "ES_Walnut")
        sv0, sv1 = (v0 + 0.030, v1 - 0.010) if facing == "N" else (v0 + 0.010, v1 - 0.030)
        for si in range(5):
            zs = z0 + 0.06 + si * 0.38
            g.add_box(u0 + 0.036, u1 - 0.036, sv0, sv1, zs, zs + 0.026, "ES_Walnut")
            if si < 4:
                nb = int((width - 0.14) / 0.10)
                for bi in range(nb):
                    bu0 = u0 + 0.06 + bi * 0.095
                    bh = 0.24 + ((si * 7 + bi * 3) % 4) * 0.022
                    g.add_box(bu0, bu0 + 0.075, sv0 + 0.02, sv1 - 0.02, zs + 0.030, zs + 0.030 + bh, bmats[(si + bi) % 5])
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        v0, v1 = v - hw, v + hw
        bk0, bk1 = (u0, u0 + 0.024) if facing == "E" else (u1 - 0.024, u1)
        g.add_box(bk0, bk1, v0 + 0.036, v1 - 0.036, z0 + 0.008, z0 + h - 0.008, "ES_Walnut")
        g.add_box(u0, u1, v0, v0 + 0.032, z0, z0 + h, "ES_Walnut")
        g.add_box(u0, u1, v1 - 0.032, v1, z0, z0 + h, "ES_Walnut")
        g.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.015, v1 + 0.015, z0 + h + 0.004, z0 + h + 0.045, "ES_Walnut")
        su0, su1 = (u0 + 0.030, u1 - 0.010) if facing == "E" else (u0 + 0.010, u1 - 0.030)
        for si in range(5):
            zs = z0 + 0.06 + si * 0.38
            g.add_box(su0, su1, v0 + 0.036, v1 - 0.036, zs, zs + 0.026, "ES_Walnut")
            if si < 4:
                nb = int((width - 0.14) / 0.10)
                for bi in range(nb):
                    bv0 = v0 + 0.06 + bi * 0.095
                    bh = 0.24 + ((si * 7 + bi * 3) % 4) * 0.022
                    g.add_box(su0 + 0.02, su1 - 0.02, bv0, bv0 + 0.075, zs + 0.030, zs + 0.030 + bh, bmats[(si + bi) % 5])


def add_trophy_case(g: MeshGroup, u: float, v: float, z0: float, width: float = 1.60, facing: str = "E"):
    """Walnut & brass caddie/golf trophy display cabinet w/ golden golf cups on shelves (0 float / 0 SAT!)."""
    hw, d = width * 0.5, 0.38
    u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
    v0, v1 = v - hw, v + hw
    g.add_box(u0, u1, v0, v1, z0, z0 + 0.72, "ES_Walnut")
    g.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.015, v1 + 0.015, z0 + 0.724, z0 + 0.76, "ES_Mahogany")
    bk0, bk1 = (u0, u0 + 0.024) if facing == "E" else (u1 - 0.024, u1)
    g.add_box(bk0, bk1, v0 + 0.036, v1 - 0.036, z0 + 0.764, z0 + 2.02, "ES_Walnut")
    g.add_box(u0, u1, v0, v0 + 0.032, z0 + 0.764, z0 + 2.02, "ES_Walnut")
    g.add_box(u0, u1, v1 - 0.032, v1, z0 + 0.764, z0 + 2.02, "ES_Walnut")
    g.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.015, v1 + 0.015, z0 + 2.024, z0 + 2.07, "ES_Mahogany")
    su0, su1 = (u0 + 0.030, u1 - 0.012) if facing == "E" else (u0 + 0.012, u1 - 0.030)
    um = 0.5 * (su0 + su1)
    for zs in (z0 + 1.15, z0 + 1.58):
        g.add_box(su0, su1, v0 + 0.036, v1 - 0.036, zs, zs + 0.024, "ES_Walnut")
        for tv in (v - 0.45, v, v + 0.45):
            g.add_cyl(um, tv, zs + 0.026, zs + 0.075, 0.055, "ES_DarkIron", 10)
            g.add_cyl(um, tv, zs + 0.077, zs + 0.16, 0.020, "ES_GoldDome", 10)
            g.add_cyl(um, tv, zs + 0.162, zs + 0.28, 0.035, "ES_GoldDome", 12, r_top=0.072)


def add_potted_plant(g: MeshGroup, u: float, v: float, z0: float, h: float = 1.15):
    g.add_cyl(u, v, z0, z0 + 0.34, 0.15, "ES_Terracotta", 14, r_top=0.20)
    g.add_cyl(u, v, z0 + 0.342, z0 + 0.38, 0.215, "ES_Terracotta", 14)
    g.add_cyl(u, v, z0 + 0.33, z0 + 0.365, 0.18, "ES_DarkIron", 12)
    z_top = z0 + h * 0.88
    g.add_cyl(u, v, z0 + 0.35, z_top, 0.022, "ES_Walnut", 8, r_top=0.013)
    for k in range(8):
        ang = k * (2 * math.pi / 8.0) + 0.25
        zk = z0 + h * (0.43 + 0.056 * k)
        r = 0.16 + 0.05 * (k % 2)
        lu, lv = u + r * math.cos(ang), v + r * math.sin(ang)
        g.add_tube((u, v, zk - 0.04), (lu, lv, zk + 0.04), 0.009, "ES_Walnut", 6)
        g.add_sphere(lu, lv, zk + 0.05, 0.105, 0.075, 0.026, "ES_PlantLeaf", 10, 6)
        g.add_sphere(lu + 0.045 * math.cos(ang + 0.6), lv + 0.045 * math.sin(ang + 0.6), zk + 0.068, 0.075, 0.055, 0.022, "ES_PlantLeaf", 8, 6)
    g.add_sphere(u, v, z_top + 0.035, 0.11, 0.11, 0.042, "ES_PlantLeaf", 10, 6)


def add_floral_urn(g: MeshGroup, u: float, v: float, z0: float, scale: float = 1.0):
    """Turned brass floral urn w/ multi-stem layered botanical leaves & cream/gold blossom sprigs (0 faceted spheres!)."""
    s = scale
    g.add_cyl(u, v, z0, z0 + 0.035 * s, 0.095 * s, "ES_Brass", 16, r_top=0.065 * s)
    g.add_cyl(u, v, z0 + 0.037 * s, z0 + 0.11 * s, 0.045 * s, "ES_Brass", 14, r_top=0.055 * s)
    g.add_cyl(u, v, z0 + 0.112 * s, z0 + 0.25 * s, 0.075 * s, "ES_Brass", 16, r_top=0.135 * s)
    g.add_cyl(u, v, z0 + 0.252 * s, z0 + 0.28 * s, 0.145 * s, "ES_Brass", 16, r_top=0.140 * s)
    g.add_cyl(u, v, z0 + 0.24 * s, z0 + 0.27 * s, 0.115 * s, "ES_DarkIron", 12)
    # 9 arched botanical stems with layered elliptical foliage & cream/gold blossom buds
    for k in range(9):
        ang = k * (2.0 * math.pi / 9.0) + 0.18
        r = (0.14 if k % 2 == 0 else 0.09) * s
        h_tip = (0.44 if k % 2 == 0 else 0.50) * s
        tu, tv = u + r * math.cos(ang), v + r * math.sin(ang)
        g.add_tube((u, v, z0 + 0.25 * s), (tu, tv, z0 + h_tip), 0.007 * s, "ES_Walnut", 6)
        # Dual leaf blades along each stem
        g.add_sphere(u + r * 0.65 * math.cos(ang), v + r * 0.65 * math.sin(ang), z0 + h_tip * 0.86,
                     0.058 * s, 0.038 * s, 0.016 * s, "ES_PlantLeaf", 8, 5)
        g.add_sphere(tu, tv, z0 + h_tip, 0.048 * s, 0.034 * s, 0.018 * s, "ES_PlantLeaf", 8, 5)
        # Blossom accent bud at alternating stem tips
        bmat = "ES_BedSheet" if k % 3 != 0 else "ES_GoldAccent"
        g.add_sphere(tu + 0.015 * s * math.cos(ang), tv + 0.015 * s * math.sin(ang), z0 + h_tip + 0.022 * s,
                     0.028 * s, 0.028 * s, 0.024 * s, bmat, 8, 6)
    g.add_tube((u, v, z0 + 0.274 * s), (u, v, z0 + 0.50 * s), 0.008 * s, "ES_Walnut", 6)
    g.add_sphere(u, v, z0 + 0.51 * s, 0.038 * s, 0.038 * s, 0.032 * s, "ES_BedSheet", 8, 6)


def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 180.0, kind: str = "drum", size=(0.8, 0.8), color=(1.0, 0.95, 0.88)):
    LIGHTS_SPEC.append((name, u, v, z_clg - 0.22, power, size[0], size[1], color))
    if kind == "chandelier":
        g.add_cyl(u, v, z_clg - 0.05, z_clg - 0.006, 0.10, "ES_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.46, z_clg - 0.052, 0.018, "ES_Brass", 10)
        g.add_cyl(u, v, z_clg - 0.54, z_clg - 0.462, 0.28, "ES_Brass", 18)
        for k in range(6):
            ang = k * math.pi / 3.0
            au, av = u + 0.34 * math.cos(ang), v + 0.34 * math.sin(ang)
            g.add_tube((u, v, z_clg - 0.50), (au, av, z_clg - 0.50), 0.011, "ES_Brass", 8)
            g.add_cyl(au, av, z_clg - 0.495, z_clg - 0.36, 0.048, "ES_LampWarm", 10, r_top=0.056)
    else:
        g.add_cyl(u, v, z_clg - 0.05, z_clg - 0.006, 0.22, "ES_Brass", 18)
        g.add_cyl(u, v, z_clg - 0.16, z_clg - 0.052, 0.20, "ES_LampWarm", 18)


def add_wall_sconce(g: MeshGroup, u: float, v: float, z: float, axis: str, out_dir: int):
    if axis == "U":
        d0, d1 = (v + 0.004, v + 0.026) if out_dir > 0 else (v - 0.026, v - 0.004)
        g.add_box(u - 0.045, u + 0.045, d0, d1, z - 0.09, z + 0.09, "ES_Brass")
        sv = v + out_dir * 0.11
        g.add_tube((u, v + out_dir * 0.022, z - 0.02), (u, sv, z - 0.02), 0.010, "ES_Brass", 8)
        g.add_cyl(u, sv, z - 0.015, z + 0.14, 0.045, "ES_LampWarm", 10, r_top=0.060)
    else:
        d0, d1 = (u + 0.004, u + 0.026) if out_dir > 0 else (u - 0.026, u - 0.004)
        g.add_box(d0, d1, v - 0.045, v + 0.045, z - 0.09, z + 0.09, "ES_Brass")
        su = u + out_dir * 0.11
        g.add_tube((u + out_dir * 0.022, v, z - 0.02), (su, v, z - 0.02), 0.010, "ES_Brass", 8)
        g.add_cyl(su, v, z - 0.015, z + 0.14, 0.045, "ES_LampWarm", 10, r_top=0.060)


def add_bed(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
            duvet_mat: str = "ES_BedGreen", w: float = 1.12, length: float = 2.02, throw_mat: str = "ES_GoldAccent"):
    hw, hl = w * 0.5, length * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hw, u + hw, v - hl, v + hl
        hv0, hv1 = (v0, v0 + 0.07) if facing == "N" else (v1 - 0.07, v1)
        fv0, fv1 = (v1 - 0.055, v1) if facing == "N" else (v0, v0 + 0.055)
        g.add_box(u0, u1, hv0, hv1, z0, z0 + 1.08, "ES_Walnut")
        g.add_box(u0 - 0.02, u1 + 0.02, hv0 - 0.015, hv1 + 0.015, z0 + 1.084, z0 + 1.125, "ES_Mahogany")
        g.add_box(u0, u1, fv0, fv1, z0, z0 + 0.44, "ES_Walnut")
        g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.074, v1 - 0.074, z0 + 0.22, z0 + 0.34, "ES_Walnut")
        for lu in (u0 + 0.06, u1 - 0.06):
            for lv in (v0 + 0.10, v1 - 0.10):
                g.add_cyl(lu, lv, z0, z0 + 0.22, 0.026, "ES_Walnut", 8)
        g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.074, v1 - 0.060, z0 + 0.344, z0 + 0.54, "ES_BedSheet")
        dv0, dv1 = (v0 + 0.58, v1 - 0.074) if facing == "N" else (v0 + 0.088, v1 - 0.58)
        g.add_box(u0 + 0.02, u1 - 0.02, dv0, dv1, z0 + 0.362, z0 + 0.57, duvet_mat)
        tv0, tv1 = (v1 - 0.62, v1 - 0.14) if facing == "N" else (v0 + 0.14, v0 + 0.62)
        g.add_box(u0 + 0.008, u1 - 0.008, tv0, tv1, z0 + 0.574, z0 + 0.596, throw_mat)
        pv = (v0 + 0.27) if facing == "N" else (v1 - 0.27)
        for dp in (-hw * 0.42, +hw * 0.42):
            g.add_sphere(u + dp, pv, z0 + 0.595, hw * 0.36, 0.17, 0.072, "ES_BedSheet", 10, 8)
        av = (v0 + 0.46) if facing == "N" else (v1 - 0.46)
        g.add_sphere(u, av, z0 + 0.605, hw * 0.30, 0.10, 0.068, throw_mat, 10, 8)
    else:
        u0, u1, v0, v1 = u - hl, u + hl, v - hw, v + hw
        hu0, hu1 = (u0, u0 + 0.07) if facing == "E" else (u1 - 0.07, u1)
        fu0, fu1 = (u1 - 0.055, u1) if facing == "E" else (u0, u0 + 0.055)
        g.add_box(hu0, hu1, v0, v1, z0, z0 + 1.08, "ES_Walnut")
        g.add_box(hu0 - 0.015, hu1 + 0.015, v0 - 0.02, v1 + 0.02, z0 + 1.084, z0 + 1.125, "ES_Mahogany")
        g.add_box(fu0, fu1, v0, v1, z0, z0 + 0.44, "ES_Walnut")
        g.add_box(u0 + 0.074, u1 - 0.074, v0 + 0.03, v1 - 0.03, z0 + 0.22, z0 + 0.34, "ES_Walnut")
        for lu in (u0 + 0.10, u1 - 0.10):
            for lv in (v0 + 0.06, v1 - 0.06):
                g.add_cyl(lu, lv, z0, z0 + 0.22, 0.026, "ES_Walnut", 8)
        g.add_box(u0 + 0.074, u1 - 0.060, v0 + 0.04, v1 - 0.04, z0 + 0.344, z0 + 0.54, "ES_BedSheet")
        du0, du1 = (u0 + 0.58, u1 - 0.074) if facing == "E" else (u0 + 0.088, u1 - 0.58)
        g.add_box(du0, du1, v0 + 0.02, v1 - 0.02, z0 + 0.362, z0 + 0.57, duvet_mat)
        tu0, tu1 = (u1 - 0.62, u1 - 0.14) if facing == "E" else (u0 + 0.14, u0 + 0.62)
        g.add_box(tu0, tu1, v0 + 0.008, v1 - 0.008, z0 + 0.574, z0 + 0.596, throw_mat)
        pu = (u0 + 0.27) if facing == "E" else (u1 - 0.27)
        for dp in (-hw * 0.42, +hw * 0.42):
            g.add_sphere(pu, v + dp, z0 + 0.595, 0.17, hw * 0.36, 0.072, "ES_BedSheet", 10, 8)
        au = (u0 + 0.46) if facing == "E" else (u1 - 0.46)
        g.add_sphere(au, v, z0 + 0.605, 0.10, hw * 0.30, 0.068, throw_mat, 10, 8)


def add_dresser_with_mirror(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    w, d, h = 1.10, 0.48, 0.84
    hw = w * 0.5
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        sgn = +1 if facing == "N" else -1
        g.add_box(u - hw + 0.04, u + hw - 0.04, v0 + 0.04, v1 - 0.04, z0, z0 + 0.068, "ES_Mahogany")
        g.add_box(u - hw, u + hw, v0, v1, z0 + 0.072, z0 + h - 0.036, "ES_Walnut")
        g.add_box(u - hw - 0.02, u + hw + 0.02, v0 - 0.015, v1 + 0.015, z0 + h - 0.032, z0 + h, "ES_Mahogany")
        vf = v1 if facing == "N" else v0
        df0, df1 = (vf + 0.004, vf + 0.018) if facing == "N" else (vf - 0.018, vf - 0.004)
        for dk in range(4):
            dza = z0 + 0.10 + dk * 0.172; dzb = dza + 0.148; dzm = 0.5 * (dza + dzb)
            g.add_box(u - hw + 0.05, u + hw - 0.05, df0, df1, dza, dzb, "ES_Mahogany")
            for pu in (u - 0.24, u + 0.24):
                g.add_tube((pu, vf + sgn * 0.016, dzm), (pu, vf + sgn * 0.036, dzm), 0.011, "ES_Brass", 8)
                g.add_sphere(pu, vf + sgn * 0.038, dzm, 0.018, 0.014, 0.018, "ES_Brass", 8, 6)
        mv = (v0 + 0.06) if facing == "N" else (v1 - 0.06)
        for du in (-0.36, +0.36):
            g.add_box(u + du - 0.022, u + du + 0.022, mv - 0.022, mv + 0.022, z0 + h + 0.004, z0 + h + 0.078, "ES_Walnut")
        g.add_box(u - 0.42, u + 0.42, mv - 0.026, mv + 0.026, z0 + h + 0.080, z0 + h + 0.76, "ES_Walnut")
        mf = mv + (0.028 if facing == "N" else -0.036)
        g.add_box(u - 0.36, u + 0.36, mf, mf + 0.008, z0 + h + 0.14, z0 + h + 0.70, "ES_Mirror")
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        sgn = +1 if facing == "E" else -1
        g.add_box(u0 + 0.04, u1 - 0.04, v - hw + 0.04, v + hw - 0.04, z0, z0 + 0.068, "ES_Mahogany")
        g.add_box(u0, u1, v - hw, v + hw, z0 + 0.072, z0 + h - 0.036, "ES_Walnut")
        g.add_box(u0 - 0.015, u1 + 0.015, v - hw - 0.02, v + hw + 0.02, z0 + h - 0.032, z0 + h, "ES_Mahogany")
        uf = u1 if facing == "E" else u0
        df0, df1 = (uf + 0.004, uf + 0.018) if facing == "E" else (uf - 0.018, uf - 0.004)
        for dk in range(4):
            dza = z0 + 0.10 + dk * 0.172; dzb = dza + 0.148; dzm = 0.5 * (dza + dzb)
            g.add_box(df0, df1, v - hw + 0.05, v + hw - 0.05, dza, dzb, "ES_Mahogany")
            for pv in (v - 0.24, v + 0.24):
                g.add_tube((uf + sgn * 0.016, pv, dzm), (uf + sgn * 0.036, pv, dzm), 0.011, "ES_Brass", 8)
                g.add_sphere(uf + sgn * 0.038, pv, dzm, 0.014, 0.018, 0.018, "ES_Brass", 8, 6)
        mu = (u0 + 0.06) if facing == "E" else (u1 - 0.06)
        for dv in (-0.36, +0.36):
            g.add_box(mu - 0.022, mu + 0.022, v + dv - 0.022, v + dv + 0.022, z0 + h + 0.004, z0 + h + 0.078, "ES_Walnut")
        g.add_box(mu - 0.026, mu + 0.026, v - 0.42, v + 0.42, z0 + h + 0.080, z0 + h + 0.76, "ES_Walnut")
        mf = mu + (0.028 if facing == "E" else -0.036)
        g.add_box(mf, mf + 0.008, v - 0.36, v + 0.36, z0 + h + 0.14, z0 + h + 0.70, "ES_Mirror")


def add_nightstand(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N"):
    w, d, h = 0.48, 0.42, 0.60
    hw, hd = w * 0.5, d * 0.5
    u0, u1 = (u - hw, u + hw) if facing in ("N", "S") else (u - hd, u + hd)
    v0, v1 = (v - hd, v + hd) if facing in ("N", "S") else (v - hw, v + hw)
    for lu in (u0 + 0.04, u1 - 0.04):
        for lv in (v0 + 0.04, v1 - 0.04):
            g.add_cyl(lu, lv, z0, z0 + 0.16, 0.018, "ES_Walnut", 8, r_top=0.024)
    g.add_box(u0, u1, v0, v1, z0 + 0.164, z0 + h - 0.030, "ES_Walnut")
    g.add_box(u0 - 0.015, u1 + 0.015, v0 - 0.015, v1 + 0.015, z0 + h - 0.026, z0 + h, "ES_Mahogany")
    for dk in range(2):
        dza, dzb = z0 + 0.19 + dk * 0.185, z0 + 0.355 + dk * 0.185; dzm = 0.5 * (dza + dzb)
        if facing in ("N", "S"):
            sgn = +1 if facing == "N" else -1; vf = v1 if facing == "N" else v0
            df0, df1 = (vf + 0.004, vf + 0.016) if facing == "N" else (vf - 0.016, vf - 0.004)
            g.add_box(u0 + 0.04, u1 - 0.04, df0, df1, dza, dzb, "ES_Mahogany")
            g.add_tube((u, vf + sgn * 0.014, dzm), (u, vf + sgn * 0.034, dzm), 0.010, "ES_Brass", 8)
        else:
            sgn = +1 if facing == "E" else -1; uf = u1 if facing == "E" else u0
            df0, df1 = (uf + 0.004, uf + 0.016) if facing == "E" else (uf - 0.016, uf - 0.004)
            g.add_box(df0, df1, v0 + 0.04, v1 - 0.04, dza, dzb, "ES_Mahogany")
            g.add_tube((uf + sgn * 0.014, v, dzm), (uf + sgn * 0.034, v, dzm), 0.010, "ES_Brass", 8)
    g.add_cyl(u, v, z0 + h + 0.004, z0 + h + 0.045, 0.072, "ES_Brass", 12)
    g.add_cyl(u, v, z0 + h + 0.047, z0 + h + 0.28, 0.016, "ES_Brass", 10, r_top=0.012)
    g.add_cyl(u, v, z0 + h + 0.25, z0 + h + 0.43, 0.125, "ES_LampWarm", 14, r_top=0.088)


def add_wardrobe(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S", w: float = 1.04, d: float = 0.54, h: float = 2.02):
    hw = w * 0.5
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        sgn = +1 if facing == "N" else -1
        g.add_box(u - hw + 0.03, u + hw - 0.03, v0 + 0.03, v1 - 0.03, z0, z0 + 0.075, "ES_Mahogany")
        g.add_box(u - hw, u + hw, v0, v1, z0 + 0.079, z0 + h - 0.055, "ES_Walnut")
        g.add_box(u - hw - 0.025, u + hw + 0.025, v0 - 0.02, v1 + 0.02, z0 + h - 0.050, z0 + h, "ES_Mahogany")
        vf = v1 if facing == "N" else v0
        df0, df1 = (vf + 0.004, vf + 0.018) if facing == "N" else (vf - 0.018, vf - 0.004)
        for da, db, hu in ((u - hw + 0.04, u - 0.015, u - 0.06), (u + 0.015, u + hw - 0.04, u + 0.06)):
            g.add_box(da, db, df0, df1, z0 + 0.12, z0 + h - 0.10, "ES_Mahogany")
            g.add_tube((hu, vf + sgn * 0.016, z0 + 1.05), (hu, vf + sgn * 0.042, z0 + 1.05), 0.009, "ES_Brass", 8)
            g.add_tube((hu, vf + sgn * 0.016, z0 + 1.25), (hu, vf + sgn * 0.042, z0 + 1.25), 0.009, "ES_Brass", 8)
            g.add_tube((hu, vf + sgn * 0.042, z0 + 1.04), (hu, vf + sgn * 0.042, z0 + 1.26), 0.010, "ES_Brass", 8)
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        sgn = +1 if facing == "E" else -1
        g.add_box(u0 + 0.03, u1 - 0.03, v - hw + 0.03, v + hw - 0.03, z0, z0 + 0.075, "ES_Mahogany")
        g.add_box(u0, u1, v - hw, v + hw, z0 + 0.079, z0 + h - 0.055, "ES_Walnut")
        g.add_box(u0 - 0.02, u1 + 0.02, v - hw - 0.025, v + hw + 0.025, z0 + h - 0.050, z0 + h, "ES_Mahogany")
        uf = u1 if facing == "E" else u0
        df0, df1 = (uf + 0.004, uf + 0.018) if facing == "E" else (uf - 0.018, uf - 0.004)
        for da, db, hv in ((v - hw + 0.04, v - 0.015, v - 0.06), (v + 0.015, v + hw - 0.04, v + 0.06)):
            g.add_box(df0, df1, da, db, z0 + 0.12, z0 + h - 0.10, "ES_Mahogany")
            g.add_tube((uf + sgn * 0.016, hv, z0 + 1.05), (uf + sgn * 0.042, hv, z0 + 1.05), 0.009, "ES_Brass", 8)
            g.add_tube((uf + sgn * 0.016, hv, z0 + 1.25), (uf + sgn * 0.042, hv, z0 + 1.25), 0.009, "ES_Brass", 8)
            g.add_tube((uf + sgn * 0.042, hv, z0 + 1.04), (uf + sgn * 0.042, hv, z0 + 1.26), 0.010, "ES_Brass", 8)


def add_desk_set(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    w, d, h = 1.24, 0.62, 0.75
    hw, hd = w * 0.5, d * 0.5
    if facing in ("N", "S"):
        add_table(g, u - hw, u + hw, v - hd, v + hd, z0, h=h, top_mat="ES_WarmOak")
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.004, z0 + h + 0.04, 0.075, "ES_Brass", 12)
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.042, z0 + h + 0.30, 0.012, "ES_Brass", 8)
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.28, z0 + h + 0.44, 0.11, "ES_LampWarm", 12, r_top=0.075)
        cv = v + (0.50 if facing == "N" else -0.50)
        add_chair(g, u, cv, z0, facing=("S" if facing == "N" else "N"), seat_mat="ES_SofaGreen", frame_mat="ES_WarmOak")
    else:
        add_table(g, u - hd, u + hd, v - hw, v + hw, z0, h=h, top_mat="ES_WarmOak")
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.004, z0 + h + 0.04, 0.075, "ES_Brass", 12)
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.042, z0 + h + 0.30, 0.012, "ES_Brass", 8)
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.28, z0 + h + 0.44, 0.11, "ES_LampWarm", 12, r_top=0.075)
        cu = u + (0.50 if facing == "E" else -0.50)
        add_chair(g, cu, v, z0, facing=("W" if facing == "E" else "E"), seat_mat="ES_SofaGreen", frame_mat="ES_WarmOak")


def add_washer_dryer(g: MeshGroup, u_back: float, v_c: float, z0: float, out_dir: int = -1):
    u0, u1 = (u_back - 0.72, u_back - 0.02) if out_dir < 0 else (u_back + 0.02, u_back + 0.72)
    for lu in (u0 + 0.06, u1 - 0.06):
        for lv in (v_c - 0.28, v_c + 0.28):
            g.add_cyl(lu, lv, z0, z0 + 0.024, 0.024, "ES_DarkIron", 8)
    g.add_box(u0, u1, v_c - 0.34, v_c + 0.34, z0 + 0.026, z0 + 0.918, "ES_WhiteTrim")
    g.add_box(u0 - 0.004, u1 + 0.004, v_c - 0.344, v_c + 0.344, z0 + 0.922, z0 + 0.946, "ES_MarbleWhite")
    cp0, cp1 = (u0 - 0.016, u0 - 0.004) if out_dir < 0 else (u1 + 0.004, u1 + 0.016)
    g.add_box(cp0, cp1, v_c - 0.32, v_c + 0.32, z0 + 0.78, z0 + 0.916, "ES_Stainless")
    uf = u0 if out_dir < 0 else u1
    dd0, dd1 = (uf - 0.024, uf - 0.018) if out_dir < 0 else (uf + 0.018, uf + 0.024)
    g.add_box(dd0, dd1, v_c - 0.28, v_c - 0.11, z0 + 0.80, z0 + 0.896, "ES_WhiteTrim")
    g.add_box(dd0, dd1, v_c + 0.11, v_c + 0.28, z0 + 0.815, z0 + 0.885, "ES_ScreenDark")
    g.add_tube((uf + out_dir * 0.014, v_c, z0 + 0.848), (uf + out_dir * 0.040, v_c, z0 + 0.848), 0.032, "ES_Chrome", 14)
    zc = z0 + 0.44
    g.add_tube((uf + out_dir * 0.014, v_c, zc), (uf + out_dir * 0.026, v_c, zc), 0.160, "ES_ScreenDark", 18)
    r_in, r_out = 0.162, 0.228
    b0, b1 = (uf - 0.044, uf - 0.004) if out_dir < 0 else (uf + 0.004, uf + 0.044)
    for k in range(12):
        a0, a1 = 2.0 * math.pi * k / 12.0, 2.0 * math.pi * (k + 1) / 12.0
        q = [(v_c + r_in * math.cos(a0), zc + r_in * math.sin(a0)), (v_c + r_out * math.cos(a0), zc + r_out * math.sin(a0)),
             (v_c + r_out * math.cos(a1), zc + r_out * math.sin(a1)), (v_c + r_in * math.cos(a1), zc + r_in * math.sin(a1))]
        g.add_extrude_u(q, b0, b1, "ES_Chrome")
    h0, h1 = (uf - 0.056, uf - 0.046) if out_dir < 0 else (uf + 0.046, uf + 0.056)
    g.add_box(h0, h1, v_c + 0.175, v_c + 0.220, zc - 0.055, zc + 0.055, "ES_Stainless")


def add_detergent_jug(g: MeshGroup, u: float, v: float, z0: float, mat: str):
    g.add_cyl(u, v, z0, z0 + 0.19, 0.068, mat, 14, r_top=0.060)
    g.add_cyl(u, v, z0 + 0.192, z0 + 0.24, 0.060, mat, 14, r_top=0.028)
    g.add_cyl(u, v, z0 + 0.242, z0 + 0.285, 0.026, "ES_WhiteTrim", 12)
    g.add_tube((u, v + 0.055, z0 + 0.08), (u, v + 0.082, z0 + 0.14), 0.011, mat, 8)
    g.add_tube((u, v + 0.082, z0 + 0.14), (u, v + 0.052, z0 + 0.20), 0.011, mat, 8)


def add_communal_spa_bath(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z_flr: float, z_clg: float, side: str = "W"):
    """Boutique 2F Communal Spa Bathroom w/ 3 carved recessed hollow porcelain sinks, shaker vanity, 3 stalls & 2 tiled showers (0 blocked glazing!)."""
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.004, z_flr + 0.014, "ES_BathTile")
    # Shift vanity away from South entry door (door sits near u1-1.05 for W bath, u0+1.05 for E bath)
    vu0, vu1 = (u0 + 0.45, u1 - 2.15) if side == "W" else (u0 + 2.15, u1 - 0.45)
    vw = vu1 - vu0
    g_furn.add_box(vu0 + 0.04, vu1 - 0.04, v0 + 0.02, v0 + 0.54, z_flr + 0.016, z_flr + 0.092, "ES_WhiteTrim")
    g_furn.add_box(vu0, vu1, v0 + 0.02, v0 + 0.60, z_flr + 0.096, z_flr + 0.84, "ES_WhiteTrim")
    dw = (vw - 0.08) / 6.0
    for dk in range(6):
        da, db = vu0 + 0.04 + dk * dw + 0.014, vu0 + 0.04 + (dk + 1) * dw - 0.014
        g_furn.add_box(da, db, v0 + 0.604, v0 + 0.618, z_flr + 0.14, z_flr + 0.78, "ES_Wainscot")
        hu = (db - 0.05) if (dk % 2 == 0) else (da + 0.05)
        g_furn.add_tube((hu, v0 + 0.616, z_flr + 0.64), (hu, v0 + 0.644, z_flr + 0.64), 0.009, "ES_Brass", 8)
    # Carved marble top w/ 3 open recessed hollow porcelain sinks
    g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.02, v0 + 0.21, z_flr + 0.844, z_flr + 0.895, "ES_MarbleWhite")
    g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.51, v0 + 0.63, z_flr + 0.844, z_flr + 0.895, "ES_MarbleWhite")
    s_centers = [vu0 + vw * ((k + 0.5) / 3.0) for k in range(3)]
    deck_edges = [vu0 - 0.02]
    for su in s_centers:
        deck_edges.extend([su - 0.21, su + 0.21])
    deck_edges.append(vu1 + 0.02)
    for k in range(0, len(deck_edges), 2):
        xa, xb = deck_edges[k], deck_edges[k + 1]
        if xb - xa > 0.02:
            g_furn.add_box(xa, xb, v0 + 0.212, v0 + 0.508, z_flr + 0.844, z_flr + 0.895, "ES_MarbleWhite")
    for su in s_centers:
        g_furn.add_box(su - 0.208, su + 0.208, v0 + 0.212, v0 + 0.508, z_flr + 0.72, z_flr + 0.75, "ES_Porcelain")
        g_furn.add_box(su - 0.208, su - 0.180, v0 + 0.212, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "ES_Porcelain")
        g_furn.add_box(su + 0.180, su + 0.208, v0 + 0.212, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "ES_Porcelain")
        g_furn.add_box(su - 0.178, su + 0.178, v0 + 0.212, v0 + 0.238, z_flr + 0.752, z_flr + 0.888, "ES_Porcelain")
        g_furn.add_box(su - 0.178, su + 0.178, v0 + 0.482, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "ES_Porcelain")
        g_furn.add_cyl(su, v0 + 0.36, z_flr + 0.752, z_flr + 0.758, 0.032, "ES_DarkIron", 12)
        g_furn.add_cyl(su, v0 + 0.12, z_flr + 0.898, z_flr + 1.07, 0.015, "ES_Chrome", 10)
        g_furn.add_tube((su, v0 + 0.12, z_flr + 1.06), (su, v0 + 0.28, z_flr + 1.02), 0.012, "ES_Chrome", 8)
        for du in (-0.11, +0.11):
            g_furn.add_cyl(su + du, v0 + 0.12, z_flr + 0.898, z_flr + 0.945, 0.014, "ES_Chrome", 8)
        g_furn.add_cyl(su + 0.28, v0 + 0.14, z_flr + 0.898, z_flr + 1.01, 0.032, "ES_DetBlue", 10)
        g_furn.add_box(su - 0.40, su + 0.40, v0 + 0.004, v0 + 0.028, z_flr + 1.08, z_flr + 2.02, "ES_Brass")
        g_furn.add_box(su - 0.36, su + 0.36, v0 + 0.028, v0 + 0.036, z_flr + 1.12, z_flr + 1.98, "ES_Mirror")
    for scu in (vu0 + 0.04, 0.5 * (s_centers[0] + s_centers[1]), 0.5 * (s_centers[1] + s_centers[2]), vu1 - 0.04):
        add_wall_sconce(g_furn, scu, v0, z_flr + 1.62, "U", +1)

    # 3 Toilet Stalls along SOLID INTERIOR wall (v=5.55..8.79 -> 100% clear of South door AND re-entrant window at v=9.8/10.1!)
    if side == "W":
        su0, su1, front_u, out_d = u1 - 1.48, u1 - 0.02, u1 - 1.48, -1
        sh_u0, sh_u1, sh_front, sh_out, sh_wall = u0 + 0.02, u0 + 1.42, u0 + 1.42, +1, u0
    else:
        su0, su1, front_u, out_d = u0 + 0.02, u0 + 1.48, u0 + 1.48, +1
        sh_u0, sh_u1, sh_front, sh_out, sh_wall = u1 - 1.42, u1 - 0.02, u1 - 1.42, -1, u1

    st_v0 = v0 + 1.35  # 4.20 + 1.35 = 5.55 .. 8.79 (0.45m+ clear of re-entrant window AND 1.35m clear of South door!)
    for k in range(4):
        dv = st_v0 + k * 1.08
        g_furn.add_box(su0, su1, dv - 0.018, dv + 0.018, z_flr + 0.22, z_flr + 2.02, "ES_StallDivider")
        g_furn.add_box(front_u - 0.025, front_u + 0.025, dv - 0.025, dv + 0.025, z_flr + 0.016, z_flr + 2.04, "ES_Stainless")
    g_furn.add_box(front_u - 0.028, front_u + 0.028, st_v0 - 0.025, st_v0 + 3 * 1.08 + 0.025, z_flr + 2.044, z_flr + 2.088, "ES_Stainless")
    for k in range(3):
        vc = st_v0 + 0.54 + k * 1.08
        if k == 2:
            # Swing NORTHMOST Stall #3 ajar (100% clear of South entry doorway!)
            hv = vc + 0.47
            ang = math.radians(55.0)
            du_d, dv_d = out_d * 0.88 * math.sin(ang), -0.88 * math.cos(ang)
            nx, ny = -dv_d / 0.88 * 0.016, du_d / 0.88 * 0.016
            p0 = (front_u + out_d * 0.026, hv)
            p1 = (p0[0] + du_d, p0[1] + dv_d)
            g_furn.add_prism([(p0[0]-nx,p0[1]-ny),(p1[0]-nx,p1[1]-ny),(p1[0]+nx,p1[1]+ny),(p0[0]+nx,p0[1]+ny)], z_flr + 0.24, z_flr + 1.98, "ES_StallDivider")
            for hz in (z_flr + 0.52, z_flr + 1.68):
                g_furn.add_tube((front_u, hv, hz), (p0[0] + out_d * 0.02, hv, hz), 0.011, "ES_Chrome", 8)
        else:
            g_furn.add_box(front_u - 0.016, front_u + 0.016, vc - 0.47, vc + 0.47, z_flr + 0.24, z_flr + 1.98, "ES_StallDivider")
            g_furn.add_tube((front_u + out_d * 0.016, vc + 0.35, z_flr + 1.15), (front_u + out_d * 0.048, vc + 0.35, z_flr + 1.15), 0.011, "ES_Chrome", 8)
            g_furn.add_box(front_u - 0.036 if out_d < 0 else front_u + 0.018, front_u - 0.018 if out_d < 0 else front_u + 0.036,
                           vc + 0.31, vc + 0.41, z_flr + 0.98, z_flr + 1.08, "ES_Chrome")
        for hz in (z_flr + 0.52, z_flr + 1.68):
            g_furn.add_cyl(front_u, vc + (0.49 if k == 2 else -0.49), hz - 0.04, hz + 0.04, 0.012, "ES_Chrome", 8)
        tu = (su1 - 0.34) if side == "W" else (su0 + 0.34)
        g_furn.add_cyl(tu, vc, z_flr + 0.016, z_flr + 0.39, 0.15, "ES_Porcelain", 14, r_top=0.20)
        g_furn.add_cyl(tu, vc, z_flr + 0.392, z_flr + 0.43, 0.22, "ES_Porcelain", 16)
        tk_u0, tk_u1 = (su1 - 0.22, su1 - 0.03) if side == "W" else (su0 + 0.03, su0 + 0.22)
        g_furn.add_box(tk_u0, tk_u1, vc - 0.21, vc + 0.21, z_flr + 0.40, z_flr + 0.84, "ES_Porcelain")
        g_furn.add_tube((tu - out_d * 0.14, vc + 0.18, z_flr + 0.78), (tu - out_d * 0.14, vc + 0.26, z_flr + 0.78), 0.008, "ES_Chrome", 8)
        tp_v = st_v0 + k * 1.08 + 0.024
        g_furn.add_box(tu - 0.07, tu + 0.07, tp_v, tp_v + 0.08, z_flr + 0.66, z_flr + 0.78, "ES_Stainless")

    # 2 Tiled Walk-in Showers on OUTER wall cleanly BETWEEN the two outer frosted windows (v=6.92..9.08 -> 0 blocked windows!)
    sh_v0 = 6.92
    for k in range(2):
        va, vb = sh_v0 + k * 1.08, sh_v0 + 1.03 + k * 1.08
        vm = 0.5 * (va + vb)
        g_furn.add_box(sh_u0, sh_u1, va, vb, z_flr + 0.016, z_flr + 0.048, "ES_MarbleWhite")
        g_furn.add_box(sh_front - 0.04, sh_front + 0.04, va, vb, z_flr + 0.050, z_flr + 0.115, "ES_MarbleWhite")
        g_furn.add_cyl(0.5 * (sh_u0 + sh_u1), vm, z_flr + 0.050, z_flr + 0.056, 0.045, "ES_DarkIron", 12)
        g_furn.add_box(sh_u0, sh_u1, vb, vb + 0.05, z_flr + 0.016, z_flr + 2.25, "ES_SubwayTile")
        if k == 0:
            g_furn.add_box(sh_u0, sh_u1, va - 0.05, va, z_flr + 0.016, z_flr + 2.25, "ES_SubwayTile")
        g_furn.add_tube((sh_front, va + 0.01, z_flr + 2.12), (sh_front, vb - 0.01, z_flr + 2.12), 0.014, "ES_Chrome", 10)
        for pk in range(5):
            pv = va + 0.05 + pk * 0.052
            pu_off = sh_front + (0.018 if pk % 2 == 0 else -0.018)
            g_furn.add_box(pu_off - 0.012, pu_off + 0.012, pv - 0.022, pv + 0.022, z_flr + 0.14, z_flr + 2.10, "ES_BedSheet")
        g_furn.add_tube((sh_wall, vm, z_flr + 2.02), (sh_wall + sh_out * 0.24, vm, z_flr + 1.95), 0.012, "ES_Chrome", 8)
        g_furn.add_cyl(sh_wall + sh_out * 0.24, vm, z_flr + 1.90, z_flr + 1.955, 0.055, "ES_Chrome", 12, r_top=0.025)
        g_furn.add_tube((sh_wall, vm, z_flr + 1.12), (sh_wall + sh_out * 0.045, vm, z_flr + 1.12), 0.055, "ES_Chrome", 12)
        nu0, nu1 = (sh_wall + 0.004, sh_wall + 0.11) if sh_out > 0 else (sh_wall - 0.11, sh_wall - 0.004)
        g_furn.add_box(nu0, nu1, vm + 0.16, vm + 0.44, z_flr + 1.18, z_flr + 1.21, "ES_MarbleWhite")
        g_furn.add_cyl(0.5 * (nu0 + nu1), vm + 0.24, z_flr + 1.214, z_flr + 1.38, 0.028, "ES_DetBlue", 10)
        g_furn.add_cyl(0.5 * (nu0 + nu1), vm + 0.36, z_flr + 1.214, z_flr + 1.36, 0.026, "ES_DetOrg", 10)

    # Central Warm Oak Spa Changing Bench in open North tiled zone (100% clear of all doors & windows!)
    um = 0.5 * (u0 + u1)
    g_furn.add_box(um - 1.05, um + 1.05, v1 - 1.75, v1 - 1.28, z_flr + 0.42, z_flr + 0.465, "ES_WarmOak")
    for lu in (um - 0.98, um + 0.98):
        for lv in (v1 - 1.69, v1 - 1.34):
            g_furn.add_cyl(lu, lv, z_flr + 0.016, z_flr + 0.42, 0.022, "ES_WarmOak", 8)
    add_ceiling_fixture(g_furn, f"LT_2F_Bath_{side}1", um, v0 + 2.20, z_clg, power=200.0, kind="drum", size=(0.8, 0.8), color=(0.98, 0.98, 0.96))
    add_ceiling_fixture(g_furn, f"LT_2F_Bath_{side}2", um, v0 + 5.80, z_clg, power=200.0, kind="drum", size=(0.8, 0.8), color=(0.98, 0.98, 0.96))


# ==============================================================================
# 7. FLOOR/CEILING SLABS & FULL WALKABLE 1F INTERIOR (Z_1_FLR=0.36..Z_1_CLG=3.36)
# ==============================================================================
STAIR_MAIN_CUT = (15.10, 19.50, -3.55, -1.75)   # East Foyer Grand Oak Stairwell (ascends East -> West)
STAIR_WEST_CUT = (-22.20, -17.80, -1.60, 0.10)  # West Wing Egress Stairwell (ascends East -> West)
MILLWORK_EXCLUDE_UV: list[tuple[float, float, float, float, float]] = []
MILLWORK_BASE_EXCLUDE_UV: list[tuple[float, float, float, float, float]] = []


def _add_slab_with_cutout(g: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z0: float, z1: float, top_mat: str, bot_mat: str,
                          cut: tuple[float, float, float, float] | None = None):
    if cut is None:
        g.add_box(u0, u1, v0, v1, z0, z1, top_mat, {"D": bot_mat})
        return
    cu0, cu1, cv0, cv1 = cut
    u_pts = sorted({round(x, 4) for x in (u0, u1, cu0, cu1) if u0 <= x <= u1})
    v_pts = sorted({round(x, 4) for x in (v0, v1, cv0, cv1) if v0 <= x <= v1})
    for i in range(len(u_pts) - 1):
        ua, ub = u_pts[i], u_pts[i + 1]
        um = 0.5 * (ua + ub)
        for j in range(len(v_pts) - 1):
            va, vb = v_pts[j], v_pts[j + 1]
            vm = 0.5 * (va + vb)
            if cu0 < um < cu1 and cv0 < vm < cv1:
                continue
            g.add_box(ua, ub, va, vb, z0, z1, top_mat, {"D": bot_mat})


def _add_floor_slabs(g_int: MeshGroup):
    """Watertight 1F oak/marble floor overlay, 2F floor/1F ceiling deck w/ clean stair cutouts, & 2F ceiling seal."""
    # 1F Continuous Warm Oak Hardwood Floor (Z = 0.362..0.374, 12mm thick -> >6mm separation from plinth & furniture!)
    g_int.add_box(U_W_OUT + WALL_T, U_W_IN - WALL_T, V_W_S + WALL_T, V_W_N - WALL_T, Z_1_FLR + 0.002, Z_1_FLR + 0.014, "ES_OakFloor")
    g_int.add_box(U_W_IN - WALL_T + 0.002, U_E_IN + WALL_T - 0.002, V_C_S + WALL_T, V_C_N - WALL_T, Z_1_FLR + 0.002, Z_1_FLR + 0.014, "ES_OakFloor")
    g_int.add_box(U_E_IN + WALL_T, U_E_OUT - WALL_T, V_E_S + WALL_T, V_E_N - WALL_T, Z_1_FLR + 0.002, Z_1_FLR + 0.014, "ES_OakFloor")

    # 2F Structural Floor / 1F Flat Plaster Ceiling Slab (Z = Z_1_CLG=3.36 .. Z_2_FLR=3.64) w/ both stairwell cutouts!
    _add_slab_with_cutout(g_int, U_W_OUT + WALL_T, U_W_IN - WALL_T, V_W_S + WALL_T, V_W_N - WALL_T,
                          Z_1_CLG, Z_2_FLR, "ES_OakFloor", "ES_PlasterCeiling", STAIR_WEST_CUT)
    _add_slab_with_cutout(g_int, U_W_IN - WALL_T + 0.002, U_E_IN + WALL_T - 0.002, V_C_S + WALL_T, V_C_N - WALL_T,
                          Z_1_CLG, Z_2_FLR, "ES_OakFloor", "ES_PlasterCeiling", None)
    _add_slab_with_cutout(g_int, U_E_IN + WALL_T, U_E_OUT - WALL_T, V_E_S + WALL_T, V_E_N - WALL_T,
                          Z_1_CLG, Z_2_FLR, "ES_OakFloor", "ES_PlasterCeiling", STAIR_MAIN_CUT)

    # 2F Flat Plaster Ceiling Slab sealing 100% beneath roof eaves (Z = Z_2_CLG=6.32 .. Z_EAVE-0.02=6.46)
    g_int.add_box(U_W_OUT + WALL_T, U_W_IN - WALL_T, V_W_S + WALL_T, V_W_N - WALL_T, Z_2_CLG, Z_EAVE - 0.02, "ES_PlasterCeiling")
    g_int.add_box(U_W_IN - WALL_T + 0.002, U_E_IN + WALL_T - 0.002, V_C_S + WALL_T, V_C_N - WALL_T, Z_2_CLG, Z_EAVE - 0.02, "ES_PlasterCeiling")
    g_int.add_box(U_E_IN + WALL_T, U_E_OUT - WALL_T, V_E_S + WALL_T, V_E_N - WALL_T, Z_2_CLG, Z_EAVE - 0.02, "ES_PlasterCeiling")


def _add_int_wall(g_int: MeshGroup, axis: str, c0: float, s0: float, s1: float,
                  z0: float, z1: float, openings=None, mat: str = "ES_PlasterWall"):
    g_int.add_wall_openings(axis, c0, INT_T, s0, s1, z0, z1, openings or [], mat, reveal_mat="ES_WhiteTrim")


def build_interior_1f(g_int: MeshGroup, g_furn: MeshGroup):
    z0, z1 = Z_1_FLR + 0.014, Z_1_CLG
    zf = z0  # Top of 1F oak floor (Z = 0.374, 12mm above slab bottom -> 0 SAT!)

    # ---- A. 1F STRUCTURAL INTERIOR PARTITIONS (all clear of exterior glazing!) ----
    # 1. East Wing North/South partitions creating Trophy Foyer (v=-4.20..+4.10), NE Great Room (+4.24..+11.63), SE Library (-11.48..-4.34)
    _add_int_wall(g_int, "U", -4.34, 14.05, 22.54, z0, z1, [(16.80, 19.80, z0, z0 + 2.48)])
    add_cased_opening_trim(g_int, "U", -4.34, INT_T, 16.80, 19.80, z0, z0 + 2.48)
    _add_int_wall(g_int, "U", 4.10, 14.05, 22.54, z0, z1, [(16.80, 19.80, z0, z0 + 2.48)])
    add_cased_opening_trim(g_int, "U", 4.10, INT_T, 16.80, 19.80, z0, z0 + 2.48)

    # 2. East Wing / Central Spine dividing wall (u=13.91..14.05, v=-7.66..+7.28): grand archway from Foyer into Dining Hall!
    _add_int_wall(g_int, "V", 13.91, -7.66, 7.28, z0, z1, [(0.80, 3.30, z0, z0 + 2.52)])
    add_cased_opening_trim(g_int, "V", 13.91, INT_T, 0.80, 3.30, z0, z0 + 2.52)

    # 3. Dining Hall / West Central Zone dividing wall (u=-0.94..-0.80, v=-7.66..+7.28)
    _add_int_wall(g_int, "V", -0.94, -7.66, 7.28, z0, z1, [(-2.20, 0.60, z0, z0 + 2.48), (3.10, 4.10, z0, z0 + 2.12)])
    add_cased_opening_trim(g_int, "V", -0.94, INT_T, -2.20, 0.60, z0, z0 + 2.48)
    add_interior_door(g_furn, "V", -0.94, 3.60, z0, w=1.00, h=2.12)

    # 4. Commercial Kitchen South partition (v=+1.30..+1.44, u=-15.14..-0.94) w/ door near West hall
    _add_int_wall(g_int, "U", 1.30, -15.14, -0.94, z0, z1, [(-12.20, -11.20, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", 1.30, -11.70, z0, w=1.00, h=2.12)

    # 5. West Wing / Central Spine dividing wall (u=-15.28..-15.14, v=-7.66..+7.28) w/ West corridor archway
    _add_int_wall(g_int, "V", -15.28, -7.66, 7.28, z0, z1, [(-1.30, 0.80, z0, z0 + 2.48)])
    add_cased_opening_trim(g_int, "V", -15.28, INT_T, -1.30, 0.80, z0, z0 + 2.48)

    # 6. 1F Formal Guest Powder Room enclosure (u=-15.14..-13.10, v=-7.66..-4.30) — 100% clear of South window at u=-12.20!
    _add_int_wall(g_int, "U", -4.44, -15.14, -13.10, z0, z1, [])
    _add_int_wall(g_int, "V", -13.10, -7.66, -4.30, z0, z1, [(-6.10, -5.20, z0, z0 + 2.12)])
    add_interior_door(g_furn, "V", -13.10, -5.65, z0, w=0.90, h=2.12)

    # 7. West Wing internal partitions: Director's Suite (v<-3.50, entry door at u=-19.95 into sitting hall!), West Stairwell, Laundry
    _add_int_wall(g_int, "U", -3.50, -23.81, -15.28, z0, z1, [(-20.45, -19.45, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", -3.50, -19.95, z0, w=1.00, h=2.12, plaque=True)
    _add_int_wall(g_int, "U", 3.10, -23.81, -15.28, z0, z1, [(-17.30, -16.30, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", 3.10, -16.80, z0, w=1.00, h=2.12)
    # Director's En-Suite Bath (u=-19.20..-15.28, v=-7.60..-3.50) — door moved to WEST wall (u=-19.34) so South wall is 100% solid behind queen bed!
    _add_int_wall(g_int, "U", -7.74, -19.20, -15.28, z0, z1, [])
    _add_int_wall(g_int, "V", -19.34, -7.74, -3.50, z0, z1, [(-6.05, -5.15, z0, z0 + 2.12)])
    add_interior_door(g_furn, "V", -19.34, -5.60, z0, w=0.90, h=2.12)

    # ---- B. EAST FORMAL TROPHY FOYER & GRAND OAK STAIRWELL (u=14.05..22.54, v=-4.20..+4.10) ----
    # Checkered marble inlay floor (Z = zf+0.002..zf+0.012, 10mm thick -> 0 tile-edge or floor SAT!)
    g_int.add_box(14.08, 22.50, -4.18, 4.08, zf + 0.002, zf + 0.012, "ES_CheckeredMarble")
    zf_foy = zf + 0.012
    # Grand Oak Staircase rising East -> West into 2F Main Overlook Gallery
    add_stair_flight(g_furn, *STAIR_MAIN_CUT, zf_foy, Z_2_FLR, axis="U", run_dir=-1, n_steps=16, top_newels=False)
    # Circular marble center table w/ multi-stem layered brass floral urn opposite East Grand Entry
    g_furn.add_cyl(18.60, V_PORT_C, zf_foy, zf_foy + 0.74, 0.14, "ES_Walnut", 16, r_top=0.10)
    g_furn.add_cyl(18.60, V_PORT_C, zf_foy + 0.742, zf_foy + 0.79, 0.56, "ES_MarbleWhite", 24)
    add_floral_urn(g_furn, 18.60, V_PORT_C, zf_foy + 0.794, scale=1.25)
    # Caddie & Golf Trophy Display Cabinet on solid West Foyer wall (clear of baseboard, archway & stair!)
    add_trophy_case(g_furn, 14.085, -0.35, zf_foy, width=1.50, facing="E")
    # Formal framed chapter artwork & brass sconces on North Foyer wall
    g_furn.add_art_frame("U", 4.10, -1, 15.40, z0 + 1.72, 1.15, 0.92, "ES_ArtCrest", "ES_Brass")
    g_furn.add_art_frame("U", 4.10, -1, 21.15, z0 + 1.72, 1.15, 0.92, "ES_ArtComposite", "ES_Brass")
    add_wall_sconce(g_furn, 14.55, 4.10, z0 + 1.72, "U", -1)
    add_wall_sconce(g_furn, 16.25, 4.10, z0 + 1.72, "U", -1)
    add_wall_sconce(g_furn, 20.30, 4.10, z0 + 1.72, "U", -1)
    add_wall_sconce(g_furn, 22.00, 4.10, z0 + 1.72, "U", -1)
    add_potted_plant(g_furn, 21.95, 3.55, zf_foy, h=1.35)
    add_potted_plant(g_furn, 21.95, -3.55, zf_foy, h=1.35)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_Main", 18.60, V_PORT_C, z1, power=320.0, kind="chandelier", size=(1.5, 1.5))
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_Stair", 17.30, -0.50, z1, power=200.0, kind="drum", size=(1.0, 1.0))

    # ---- C. NE FIRESIDE GREAT ROOM (u=14.05..22.54, v=+4.24..+11.63) ----
    # Limestone & Firebrick Fireplace centered at u=18.30 on North wall (directly backing real NE exterior chimney!)
    fu = 18.30
    # Exclude ONLY baseboard at fireplace hearth so crown molding runs unbroken across entire North wall!
    MILLWORK_BASE_EXCLUDE_UV.append((fu - 1.25, fu + 1.25, 11.10, 11.75, Z_1_FLR))
    g_furn.add_box(fu - 1.18, fu + 1.18, 11.02, 11.62, zf, zf + 0.095, "ES_Limestone")
    g_furn.add_box(fu - 1.04, fu - 0.56, 11.20, 11.62, zf + 0.098, zf + 1.056, "ES_Limestone")
    g_furn.add_box(fu + 0.56, fu + 1.04, 11.20, 11.62, zf + 0.098, zf + 1.056, "ES_Limestone")
    g_furn.add_box(fu - 1.04, fu + 1.04, 11.20, 11.62, zf + 1.060, zf + 1.38, "ES_Limestone")
    g_furn.add_box(fu - 0.556, fu + 0.556, 11.55, 11.62, zf + 0.098, zf + 1.056, "ES_Firebrick")
    # Grounded cast-iron cradle grate, 3 staggered fireplace logs & brass andirons (0 floating, 0 SAT!)
    for au in (fu - 0.36, fu + 0.36):
        g_furn.add_box(au - 0.025, au + 0.025, 11.26, 11.50, zf + 0.098, zf + 0.16, "ES_DarkIron")
        g_furn.add_cyl(au, 11.26, zf + 0.162, zf + 0.42, 0.022, "ES_Brass", 10)
        g_furn.add_sphere(au, 11.26, zf + 0.44, 0.045, 0.045, 0.045, "ES_Brass", 10, 8)
    g_furn.add_box(fu - 0.34, fu + 0.34, 11.31, 11.48, zf + 0.164, zf + 0.192, "ES_DarkIron")
    g_furn.add_tube((fu - 0.32, 11.42, zf + 0.238), (fu + 0.32, 11.44, zf + 0.248), 0.048, "ES_Walnut", 10)
    g_furn.add_tube((fu - 0.28, 11.34, zf + 0.238), (fu + 0.28, 11.36, zf + 0.248), 0.045, "ES_Walnut", 10)
    g_furn.add_tube((fu - 0.24, 11.38, zf + 0.318), (fu + 0.26, 11.40, zf + 0.308), 0.044, "ES_Mahogany", 10)
    # Carved walnut mantel shelf + framed Evans Scholars Crest + flanking brass sconces
    g_furn.add_box(fu - 1.16, fu + 1.16, 11.12, 11.62, zf + 1.384, zf + 1.48, "ES_Walnut")
    g_furn.add_art_frame("U", 11.63, -1, fu, z0 + 2.28, 1.32, 0.96, "ES_ArtCrest", "ES_Brass")
    add_wall_sconce(g_furn, fu - 0.85, 11.63, z0 + 2.24, "U", -1)
    add_wall_sconce(g_furn, fu + 0.85, 11.63, z0 + 2.24, "U", -1)
    # Great Room Conversation Grouping (woven rug cleanly inside open conversation pit -> 0 leg/rug SAT!)
    g_furn.add_rug(16.55, 20.05, 7.25, 9.65, zf, "ES_RugWoven")
    zf_gr = zf + 0.011
    add_sofa(g_furn, 18.30, 6.65, zf, 2.30, 0.92, facing="N", fabric="ES_SofaGreen", pillow_mat="ES_GoldAccent")
    add_sofa(g_furn, 15.85, 8.40, zf, 1.90, 0.90, facing="E", fabric="ES_SofaCamel", pillow_mat="ES_SofaGreen")
    add_sofa(g_furn, 20.75, 8.40, zf, 1.90, 0.90, facing="W", fabric="ES_SofaCamel", pillow_mat="ES_SofaGreen")
    add_table(g_furn, 17.60, 19.00, 8.05, 8.85, zf_gr, h=0.46, top_mat="ES_Walnut")
    add_bookcase(g_furn, 15.40, 4.275, zf, width=1.45, h=2.05, facing="N")
    add_bookcase(g_furn, 21.10, 4.275, zf, width=1.45, h=2.05, facing="N")
    add_potted_plant(g_furn, 14.65, 11.00, zf, h=1.25)
    add_potted_plant(g_furn, 21.95, 11.00, zf, h=1.25)
    add_ceiling_fixture(g_furn, "LT_1F_GreatRoom", 18.30, 8.20, z1, power=340.0, kind="chandelier", size=(1.6, 1.6))

    # ---- D. SE SCHOLAR STUDY LIBRARY (u=14.05..22.54, v=-11.48..-4.34) ----
    add_bookcase(g_furn, 15.40, -4.375, zf, width=1.45, h=2.05, facing="S")
    add_bookcase(g_furn, 21.10, -4.375, zf, width=1.45, h=2.05, facing="S")
    add_bookcase(g_furn, 14.085, -6.00, zf, width=1.50, h=2.05, facing="E")
    g_furn.add_art_frame("V", 14.05, +1, -7.80, z0 + 1.72, 1.25, 0.88, "ES_ArtGolf", "ES_Brass")
    for tv in (-6.80, -9.40):
        add_table(g_furn, 16.40, 20.20, tv - 0.52, tv + 0.52, zf, h=0.75, top_mat="ES_WarmOak")
        for lu in (17.50, 19.10):
            g_furn.add_cyl(lu, tv, zf + 0.754, zf + 0.79, 0.075, "ES_Brass", 12)
            g_furn.add_cyl(lu, tv, zf + 0.792, zf + 1.06, 0.014, "ES_Brass", 8)
            g_furn.add_cyl(lu, tv, zf + 1.04, zf + 1.18, 0.13, "ES_SofaGreen", 12, r_top=0.08)
        for cu in (17.05, 18.30, 19.55):
            add_chair(g_furn, cu, tv - 0.82, zf, facing="N", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
            add_chair(g_furn, cu, tv + 0.82, zf, facing="S", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
    add_ceiling_fixture(g_furn, "LT_1F_Library_1", 18.30, -6.80, z1, power=240.0, kind="chandelier", size=(1.2, 1.2))
    add_ceiling_fixture(g_furn, "LT_1F_Library_2", 18.30, -9.40, z1, power=240.0, kind="chandelier", size=(1.2, 1.2))

    # ---- E. CENTRAL-EAST FORMAL DINING & CHAPTER HALL (u=-0.80..+13.91, v=-7.66..+7.28) ----
    # Wainscoting on solid dining partitions
    for vs, ve in ((-7.55, -2.40), (0.80, 2.90), (4.30, 7.15)):
        add_baseboard_crown(g_int, "V", -0.80, +1, vs, ve, z0, z1, wainscot=True)
    for vs, ve in ((-7.55, 0.60), (3.50, 7.15)):
        add_baseboard_crown(g_int, "V", 13.91, -1, vs, ve, z0, z1, wainscot=True)
    # 4 Banquet Walnut Dining Tables (32 chairs!) w/ gold runners & floral centerpieces
    for tu0, tu1 in ((1.60, 5.40), (7.60, 11.40)):
        for tv in (-4.10, +3.70):
            add_table(g_furn, tu0, tu1, tv - 0.58, tv + 0.58, zf, h=0.76, top_mat="ES_Walnut")
            g_furn.add_box(tu0 + 0.25, tu1 - 0.25, tv - 0.16, tv + 0.16, zf + 0.764, zf + 0.774, "ES_GoldAccent")
            tm = 0.5 * (tu0 + tu1)
            add_floral_urn(g_furn, tm, tv, zf + 0.776, scale=0.82)
            for k in range(4):
                cu = tu0 + 0.45 + k * 0.96
                add_chair(g_furn, cu, tv - 0.88, zf, facing="N", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
                add_chair(g_furn, cu, tv + 0.88, zf, facing="S", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
    # Marble Buffet Sideboard along solid East wall + Chapter Lectern + Chapter Artwork
    g_furn.add_box(13.28, 13.86, -5.60, -2.60, zf, zf + 0.84, "ES_Walnut")
    g_furn.add_box(13.24, 13.88, -5.64, -2.56, zf + 0.844, zf + 0.89, "ES_MarbleWhite")
    g_furn.add_art_frame("V", 13.91, -1, -4.10, z0 + 1.85, 1.55, 1.05, "ES_ArtComposite", "ES_Brass")
    # Chapter Lectern centered near East focal wall
    g_furn.add_box(12.20, 12.68, -0.35, 0.35, zf, zf + 1.08, "ES_Walnut")
    g_furn.add_box(12.14, 12.74, -0.40, 0.40, zf + 1.084, zf + 1.15, "ES_Mahogany")
    for lu, lv, tag in ((3.50, -4.10, "SW"), (9.50, -4.10, "SE"), (3.50, 3.70, "NW"), (9.50, 3.70, "NE")):
        add_ceiling_fixture(g_furn, f"LT_1F_Dining_{tag}", lu, lv, z1, power=280.0, kind="chandelier", size=(1.5, 1.5))

    # ---- F. NW COMMERCIAL CHAPTER KITCHEN (u=-15.14..-0.94, v=+1.44..+7.28) ----
    MILLWORK_EXCLUDE_UV.append((-15.20, -0.90, 1.40, 7.35, Z_1_FLR))
    g_int.add_box(-15.13, -0.95, 1.45, 7.27, zf + 0.002, zf + 0.012, "ES_KitchenTile")
    zf_k = zf + 0.012
    # Subway tile backsplash along South partition (u=-9.80..-1.10, v=1.45..1.47)
    g_int.add_box(-9.80, -1.10, 1.45, 1.475, zf_k + 0.88, zf_k + 2.05, "ES_SubwayTile")
    # Twin Stainless Double-Door Commercial Refrigerators on solid South wall (u=-10.30..-8.10)
    for ru0 in (-10.30, -9.15):
        g_furn.add_box(ru0, ru0 + 1.05, 1.48, 2.26, zf_k, zf_k + 2.12, "ES_Stainless")
        for da, db, hu in ((ru0 + 0.03, ru0 + 0.51, ru0 + 0.45), (ru0 + 0.54, ru0 + 1.02, ru0 + 0.60)):
            g_furn.add_box(da, db, 2.264, 2.288, zf_k + 0.12, zf_k + 1.88, "ES_Stainless")
            g_furn.add_tube((hu, 2.290, zf_k + 0.90), (hu, 2.330, zf_k + 0.90), 0.011, "ES_Chrome", 8)
            g_furn.add_tube((hu, 2.290, zf_k + 1.38), (hu, 2.330, zf_k + 1.38), 0.011, "ES_Chrome", 8)
            g_furn.add_tube((hu, 2.330, zf_k + 0.89), (hu, 2.330, zf_k + 1.39), 0.011, "ES_Chrome", 8)
    # 6-Burner Commercial Gas Range w/ anchored rail, knobs, twin oven doors & overhead stainless hood (u=-7.85..-5.85)
    g_furn.add_box(-7.85, -5.85, 1.48, 2.28, zf_k, zf_k + 0.90, "ES_Stainless")
    for dk in range(2):
        da = -7.78 + dk * 0.96
        g_furn.add_box(da, da + 0.88, 2.284, 2.304, zf_k + 0.14, zf_k + 0.68, "ES_Stainless")
        g_furn.add_tube((da + 0.10, 2.304, zf_k + 0.62), (da + 0.10, 2.352, zf_k + 0.62), 0.010, "ES_Chrome", 8)
        g_furn.add_tube((da + 0.78, 2.304, zf_k + 0.62), (da + 0.78, 2.352, zf_k + 0.62), 0.010, "ES_Chrome", 8)
        g_furn.add_tube((da + 0.09, 2.352, zf_k + 0.62), (da + 0.79, 2.352, zf_k + 0.62), 0.011, "ES_Chrome", 8)
    for k in range(6):
        ku = -7.65 + k * 0.32
        g_furn.add_cyl(ku, 2.295, zf_k + 0.77, zf_k + 0.82, 0.026, "ES_DarkIron", 10)
        g_furn.add_box(ku - 0.12, ku + 0.12, 1.62, 2.18, zf_k + 0.904, zf_k + 0.938, "ES_DarkIron")
    # Overhead stainless exhaust hood & duct
    g_furn.add_box(-8.00, -5.70, 1.48, 2.40, zf_k + 2.08, zf_k + 2.46, "ES_Stainless")
    g_furn.add_box(-7.20, -6.50, 1.56, 2.04, zf_k + 2.464, z1 - 0.01, "ES_Stainless")
    # Stainless Counter & TRUE CARVED RECESSED HOLLOW 3-Compartment Commercial Sink (u=-5.65..-1.20)
    g_furn.add_box(-5.65, -1.20, 1.48, 2.24, zf_k, zf_k + 0.86, "ES_Stainless")
    # Counter deck segments around 3 open sink basins (u = -4.60..-4.05, -3.95..-3.40, -3.30..-2.75)
    g_furn.add_box(-5.66, -1.19, 1.48, 1.66, zf_k + 0.864, zf_k + 0.905, "ES_Stainless")
    g_furn.add_box(-5.66, -1.19, 2.08, 2.26, zf_k + 0.864, zf_k + 0.905, "ES_Stainless")
    for xa, xb in ((-5.66, -4.60), (-4.05, -3.95), (-3.40, -3.30), (-2.75, -1.19)):
        g_furn.add_box(xa, xb, 1.662, 2.078, zf_k + 0.864, zf_k + 0.905, "ES_Stainless")
    for ba, bb in ((-4.598, -4.052), (-3.948, -3.402), (-3.298, -2.752)):
        g_furn.add_box(ba, bb, 1.662, 2.078, zf_k + 0.64, zf_k + 0.67, "ES_DarkIron")
        g_furn.add_box(ba, ba + 0.022, 1.662, 2.078, zf_k + 0.672, zf_k + 0.898, "ES_Stainless")
        g_furn.add_box(bb - 0.022, bb, 1.662, 2.078, zf_k + 0.672, zf_k + 0.898, "ES_Stainless")
        g_furn.add_box(ba + 0.024, bb - 0.024, 1.662, 1.684, zf_k + 0.672, zf_k + 0.898, "ES_Stainless")
        g_furn.add_box(ba + 0.024, bb - 0.024, 2.056, 2.078, zf_k + 0.672, zf_k + 0.898, "ES_Stainless")
        g_furn.add_cyl(0.5 * (ba + bb), 1.87, zf_k + 0.672, zf_k + 0.678, 0.035, "ES_Chrome", 10)
    # Commercial gooseneck pre-rinse sprayer
    g_furn.add_cyl(-3.68, 1.58, zf_k + 0.908, zf_k + 1.48, 0.016, "ES_Chrome", 10)
    g_furn.add_tube((-3.68, 1.58, zf_k + 1.46), (-3.68, 1.84, zf_k + 1.38), 0.013, "ES_Chrome", 8)
    # Central Stainless & Warm Oak Butcher-Block Prep Island (u=-8.60..-3.40, v=3.85..4.85)
    for lu in (-8.48, -6.00, -3.52):
        for lv in (3.95, 4.75):
            g_furn.add_cyl(lu, lv, zf_k, zf_k + 0.85, 0.028, "ES_Stainless", 10)
    g_furn.add_box(-8.52, -3.48, 3.90, 4.80, zf_k + 0.24, zf_k + 0.275, "ES_Stainless")
    g_furn.add_box(-8.60, -3.40, 3.85, 4.85, zf_k + 0.854, zf_k + 0.915, "ES_WarmOak")
    g_furn.add_cyl(-6.60, 4.35, zf_k + 0.918, zf_k + 1.18, 0.16, "ES_Stainless", 16)
    g_furn.add_cyl(-6.60, 4.35, zf_k + 1.184, zf_k + 1.21, 0.168, "ES_Stainless", 16)
    # East solid wall commercial stainless coffee station w/ shaker cabinet doors, dual-carafe brewer, mugs & upper shelf!
    g_furn.add_box(-1.72, -0.98, 4.64, 6.66, zf_k, zf_k + 0.08, "ES_DarkIron")
    g_furn.add_box(-1.76, -0.98, 4.60, 6.70, zf_k + 0.084, zf_k + 0.85, "ES_Stainless")
    g_furn.add_box(-1.78, -0.97, 4.58, 6.72, zf_k + 0.854, zf_k + 0.895, "ES_MarbleWhite")
    for dk in range(3):
        da = 4.64 + dk * 0.68
        g_furn.add_box(-1.778, -1.764, da + 0.02, da + 0.64, zf_k + 0.12, zf_k + 0.81, "ES_VentMetal")
        g_furn.add_tube((-1.776, da + 0.33, zf_k + 0.70), (-1.812, da + 0.33, zf_k + 0.70), 0.008, "ES_Chrome", 8)
    # Dual-carafe commercial stainless coffee brewer w/ glass carafes, warming plates & non-overlapping brew head
    g_furn.add_box(-1.62, -1.04, 5.20, 6.10, zf_k + 0.898, zf_k + 0.97, "ES_Stainless")
    g_furn.add_box(-1.26, -1.04, 5.20, 6.10, zf_k + 0.974, zf_k + 1.376, "ES_Stainless")
    g_furn.add_box(-1.64, -1.04, 5.20, 6.10, zf_k + 1.380, zf_k + 1.50, "ES_DarkIron")
    for cv in (5.42, 5.88):
        g_furn.add_cyl(-1.46, cv, zf_k + 0.974, zf_k + 0.992, 0.10, "ES_DarkIron", 14)
        g_furn.add_cyl(-1.46, cv, zf_k + 0.994, zf_k + 1.21, 0.088, "ES_ScreenDark", 14, r_top=0.068)
        g_furn.add_cyl(-1.46, cv, zf_k + 1.212, zf_k + 1.25, 0.072, "ES_DarkIron", 12)
    # Ceramic coffee mugs + flush wall-mounted bracketed stainless upper shelf w/ canisters (6mm off wall -> 0 float!)
    for mv in (4.82, 4.98, 6.32, 6.48):
        g_furn.add_cyl(-1.42, mv, zf_k + 0.898, zf_k + 1.00, 0.042, "ES_Porcelain", 12)
    g_furn.add_box(-1.38, -0.946, 4.70, 6.60, zf_k + 1.72, zf_k + 1.755, "ES_Stainless")
    for bv in (4.85, 5.65, 6.45):
        g_furn.add_box(-1.34, -0.946, bv - 0.016, bv + 0.016, zf_k + 1.58, zf_k + 1.716, "ES_Stainless")
    for cv, cm in ((5.00, "ES_EvansGreen"), (5.35, "ES_Brass"), (5.95, "ES_EvansGreen"), (6.30, "ES_Brass")):
        g_furn.add_cyl(-1.18, cv, zf_k + 1.758, zf_k + 1.98, 0.072, cm, 12)
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_W", -10.60, 4.35, z1, power=260.0, kind="drum", size=(1.2, 1.2), color=(0.98, 0.98, 0.96))
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_E", -4.80, 4.35, z1, power=260.0, kind="drum", size=(1.2, 1.2), color=(0.98, 0.98, 0.96))

    # ---- G. SW GAME LOUNGE, SOUTH MUDROOM & 1F GUEST POWDER ROOM (u=-15.14..-0.94, v=-7.66..+1.30) ----
    # 1. Enclosed 1F Formal Guest Powder Room (u=-15.14..-13.10, v=-7.66..-4.44)
    MILLWORK_EXCLUDE_UV.append((-15.20, -13.05, -7.70, -4.40, Z_1_FLR))
    g_int.add_box(-15.13, -13.11, -7.65, -4.45, zf + 0.002, zf + 0.012, "ES_BathTile")
    zf_p = zf + 0.012
    # Shaker Vanity w/ recessed toe-kick, 3 paneled shaker doors, brass pulls & TRUE carved hollow porcelain sink!
    g_furn.add_box(-14.91, -13.49, -4.96, -4.46, zf_p, zf_p + 0.085, "ES_WhiteTrim")
    g_furn.add_box(-14.95, -13.45, -5.02, -4.46, zf_p + 0.088, zf_p + 0.83, "ES_WhiteTrim")
    for dk in range(3):
        da = -14.91 + dk * 0.48
        g_furn.add_box(da + 0.015, da + 0.465, -5.038, -5.024, zf_p + 0.13, zf_p + 0.77, "ES_Wainscot")
        hu = (da + 0.41) if dk == 0 else (da + 0.07 if dk == 1 else da + 0.24)
        g_furn.add_tube((hu, -5.036, zf_p + 0.64), (hu, -5.066, zf_p + 0.64), 0.009, "ES_Brass", 8)
    # Chrome towel ring on West wall beside vanity
    g_furn.add_tube((-15.13, -5.35, zf_p + 1.16), (-15.05, -5.35, zf_p + 1.16), 0.014, "ES_Chrome", 10)
    g_furn.add_box(-15.06, -15.03, -5.45, -5.25, zf_p + 0.72, zf_p + 1.15, "ES_BedSheet")
    g_furn.add_box(-14.97, -13.43, -5.04, -4.91, zf_p + 0.834, zf_p + 0.88, "ES_MarbleWhite")
    g_furn.add_box(-14.97, -13.43, -4.61, -4.46, zf_p + 0.834, zf_p + 0.88, "ES_MarbleWhite")
    g_furn.add_box(-14.97, -14.42, -4.908, -4.612, zf_p + 0.834, zf_p + 0.88, "ES_MarbleWhite")
    g_furn.add_box(-13.98, -13.43, -4.908, -4.612, zf_p + 0.834, zf_p + 0.88, "ES_MarbleWhite")
    g_furn.add_box(-14.418, -13.982, -4.908, -4.612, zf_p + 0.70, zf_p + 0.73, "ES_Porcelain")
    g_furn.add_box(-14.418, -14.392, -4.908, -4.612, zf_p + 0.732, zf_p + 0.874, "ES_Porcelain")
    g_furn.add_box(-14.008, -13.982, -4.908, -4.612, zf_p + 0.732, zf_p + 0.874, "ES_Porcelain")
    g_furn.add_box(-14.390, -14.010, -4.908, -4.882, zf_p + 0.732, zf_p + 0.874, "ES_Porcelain")
    g_furn.add_box(-14.390, -14.010, -4.638, -4.612, zf_p + 0.732, zf_p + 0.874, "ES_Porcelain")
    g_furn.add_cyl(-14.20, -4.76, zf_p + 0.732, zf_p + 0.738, 0.032, "ES_DarkIron", 10)
    g_furn.add_cyl(-14.20, -4.53, zf_p + 0.884, zf_p + 1.06, 0.014, "ES_Chrome", 10)
    g_furn.add_tube((-14.20, -4.53, zf_p + 1.05), (-14.20, -4.70, zf_p + 1.01), 0.011, "ES_Chrome", 8)
    g_furn.add_box(-14.60, -13.80, -4.472, -4.448, zf_p + 1.08, zf_p + 1.98, "ES_Brass")
    g_furn.add_box(-14.56, -13.84, -4.480, -4.472, zf_p + 1.12, zf_p + 1.94, "ES_Mirror")
    add_wall_sconce(g_furn, -14.74, -4.44, z0 + 1.56, "U", -1)
    add_wall_sconce(g_furn, -13.66, -4.44, z0 + 1.56, "U", -1)
    # Porcelain toilet on solid West wall (u=-15.14, v=-6.60)
    g_furn.add_cyl(-14.80, -6.60, zf_p, zf_p + 0.39, 0.15, "ES_Porcelain", 14, r_top=0.20)
    g_furn.add_cyl(-14.80, -6.60, zf_p + 0.392, zf_p + 0.43, 0.22, "ES_Porcelain", 16)
    g_furn.add_box(-15.11, -14.92, -6.82, -6.38, zf_p + 0.40, zf_p + 0.84, "ES_Porcelain")
    add_ceiling_fixture(g_furn, "LT_1F_Powder", -14.12, -6.05, z1, power=160.0, kind="drum", size=(0.7, 0.7))

    # 2. Billiards & TV Game Lounge + South Parking Mudroom
    add_billiards_table(g_furn, -8.80, -4.90, zf)
    g_furn.add_rug(-9.60, -4.40, -1.80, 0.60, zf, "ES_RugWoven")
    zf_gm = zf + 0.011
    # Paneled walnut media console (recessed plinth, 4 mahogany doors w/ brass pulls, soundbar) & flatscreen TV!
    g_furn.add_box(-8.14, -5.86, 0.84, 1.24, zf, zf + 0.065, "ES_Mahogany")
    g_furn.add_box(-8.20, -5.80, 0.80, 1.265, zf + 0.068, zf + 0.59, "ES_Walnut")
    g_furn.add_box(-8.22, -5.78, 0.78, 1.265, zf + 0.594, zf + 0.635, "ES_Mahogany")
    for dk in range(4):
        da = -8.14 + dk * 0.58
        g_furn.add_box(da + 0.02, da + 0.54, 0.782, 0.796, zf + 0.11, zf + 0.55, "ES_Mahogany")
        hu = (da + 0.48) if (dk % 2 == 0) else (da + 0.08)
        g_furn.add_tube((hu, 0.784, zf + 0.38), (hu, 0.752, zf + 0.38), 0.009, "ES_Brass", 8)
    g_furn.add_box(-7.55, -6.45, 0.90, 1.06, zf + 0.638, zf + 0.71, "ES_DarkIron")  # Soundbar
    g_furn.add_box(-7.95, -6.05, 1.260, 1.292, zf + 0.90, zf + 1.98, "ES_DarkIron")
    g_furn.add_box(-7.90, -6.10, 1.250, 1.258, zf + 0.94, zf + 1.94, "ES_ScreenDark")
    add_sofa(g_furn, -7.00, -1.35, zf_gm, 2.30, 0.92, facing="N", fabric="ES_SofaGreen", pillow_mat="ES_GoldAccent")
    add_sofa(g_furn, -9.35, -0.20, zf_gm, 1.05, 0.88, facing="E", fabric="ES_SofaCamel", pillow_mat="ES_SofaGreen")
    add_sofa(g_furn, -4.65, -0.20, zf_gm, 1.05, 0.88, facing="W", fabric="ES_SofaCamel", pillow_mat="ES_SofaGreen")
    add_table(g_furn, -7.65, -6.35, -0.50, 0.15, zf_gm, h=0.45, top_mat="ES_Walnut")
    # South Parking Mudroom Bench (clear of baseboard -> 0 SAT!) & Scholar Mail-Cubbies flush on solid East wall
    g_furn.add_box(-1.46, -0.975, -7.20, -4.60, zf, zf + 0.46, "ES_WarmOak")
    g_furn.add_box(-1.32, -0.948, -7.20, -4.60, zf + 1.48, zf + 2.02, "ES_Walnut")
    add_ceiling_fixture(g_furn, "LT_1F_Game_Billiards", -8.80, -4.90, z1, power=260.0, kind="chandelier", size=(1.3, 1.3))
    add_ceiling_fixture(g_furn, "LT_1F_Game_TV", -7.00, -0.40, z1, power=240.0, kind="drum", size=(1.2, 1.2))
    add_ceiling_fixture(g_furn, "LT_1F_Mudroom", -2.60, -5.60, z1, power=180.0, kind="drum", size=(0.9, 0.9))

    # ---- H. WEST WING 1F: DIRECTOR'S SUITE, WEST STAIRWELL & LAUNDRY (u=-23.81..-15.28) ----
    # 1. House Director's Suite (v=-12.52..-3.50): South bath partition (v=-7.74) is now 100% solid behind queen bed!
    add_bed(g_furn, -17.30, -8.82, zf, facing="S", duvet_mat="ES_BedGreen", w=1.56, length=2.04, throw_mat="ES_GoldAccent")
    add_nightstand(g_furn, -18.42, -8.02, zf, facing="S")
    add_nightstand(g_furn, -16.18, -8.02, zf, facing="S")
    g_furn.add_art_frame("U", -7.74, -1, -17.30, z0 + 1.85, 1.25, 0.88, "ES_ArtGolf", "ES_Brass")
    # Dresser & Wardrobe on solid North partition (clear of entry door at u=-19.95 & West En-Suite door at v=-5.60!)
    add_wardrobe(g_furn, -22.95, -3.54, zf, facing="S")
    add_dresser_with_mirror(g_furn, -21.45, -3.54, zf, facing="S")
    add_desk_set(g_furn, -22.20, -8.20, zf, facing="E")
    g_furn.add_rug(-22.20, -19.80, -11.40, -9.20, zf, "ES_RugWoven")
    add_ceiling_fixture(g_furn, "LT_1F_Dir_Bed", -19.50, -10.20, z1, power=240.0, kind="drum", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Dir_Study", -21.50, -5.80, z1, power=200.0, kind="drum", size=(0.9, 0.9))
    # Director's En-Suite Bath (u=-19.20..-15.28, v=-7.60..-3.50): full tiled walk-in shower, shaker vanity, toilet, towel bar & baseboards!
    MILLWORK_EXCLUDE_UV.append((-19.25, -15.24, -7.65, -3.45, Z_1_FLR))
    g_int.add_box(-19.19, -15.29, -7.59, -3.51, zf + 0.002, zf + 0.012, "ES_BathTile")
    zf_db = zf + 0.012
    # Shaker Vanity w/ recessed toe-kick, 3 shaker doors & brass pulls + carved hollow porcelain sink
    g_furn.add_box(-19.06, -17.64, -4.04, -3.52, zf_db, zf_db + 0.085, "ES_WhiteTrim")
    g_furn.add_box(-19.10, -17.60, -4.10, -3.52, zf_db + 0.088, zf_db + 0.84, "ES_WhiteTrim")
    for dk in range(3):
        da = -19.06 + dk * 0.48
        g_furn.add_box(da + 0.015, da + 0.465, -4.118, -4.104, zf_db + 0.13, zf_db + 0.78, "ES_Wainscot")
        hu = (da + 0.41) if dk == 0 else (da + 0.07 if dk == 1 else da + 0.24)
        g_furn.add_tube((hu, -4.116, zf_db + 0.64), (hu, -4.146, zf_db + 0.64), 0.009, "ES_Brass", 8)
    g_furn.add_box(-19.12, -17.58, -4.12, -3.98, zf_db + 0.844, zf_db + 0.89, "ES_MarbleWhite")
    g_furn.add_box(-19.12, -17.58, -3.68, -3.52, zf_db + 0.844, zf_db + 0.89, "ES_MarbleWhite")
    g_furn.add_box(-19.12, -18.58, -3.978, -3.682, zf_db + 0.844, zf_db + 0.89, "ES_MarbleWhite")
    g_furn.add_box(-18.12, -17.58, -3.978, -3.682, zf_db + 0.844, zf_db + 0.89, "ES_MarbleWhite")
    g_furn.add_box(-18.578, -18.122, -3.978, -3.682, zf_db + 0.71, zf_db + 0.74, "ES_Porcelain")
    g_furn.add_box(-18.578, -18.550, -3.978, -3.682, zf_db + 0.742, zf_db + 0.884, "ES_Porcelain")
    g_furn.add_box(-18.150, -18.122, -3.978, -3.682, zf_db + 0.742, zf_db + 0.884, "ES_Porcelain")
    g_furn.add_box(-18.548, -18.152, -3.978, -3.952, zf_db + 0.742, zf_db + 0.884, "ES_Porcelain")
    g_furn.add_box(-18.548, -18.152, -3.708, -3.682, zf_db + 0.742, zf_db + 0.884, "ES_Porcelain")
    g_furn.add_cyl(-18.35, -3.83, zf_db + 0.742, zf_db + 0.748, 0.032, "ES_DarkIron", 10)
    g_furn.add_cyl(-18.35, -3.60, zf_db + 0.894, zf_db + 1.07, 0.014, "ES_Chrome", 10)
    g_furn.add_tube((-18.35, -3.60, zf_db + 1.06), (-18.35, -3.77, zf_db + 1.02), 0.011, "ES_Chrome", 8)
    g_furn.add_box(-18.75, -17.95, -3.532, -3.508, zf_db + 1.08, zf_db + 1.98, "ES_Brass")
    g_furn.add_box(-18.71, -17.99, -3.540, -3.532, zf_db + 1.12, zf_db + 1.94, "ES_Mirror")
    add_wall_sconce(g_furn, -18.88, -3.50, z0 + 1.56, "U", -1)
    add_wall_sconce(g_furn, -17.82, -3.50, z0 + 1.56, "U", -1)
    # Tiled Walk-in Shower in SE corner of Director's En-Suite Bath (u=-16.80..-15.30, v=-7.58..-6.32)
    g_furn.add_box(-16.78, -15.30, -7.58, -6.34, zf_db, zf_db + 0.042, "ES_MarbleWhite")
    g_furn.add_box(-16.82, -16.74, -7.58, -6.34, zf_db + 0.044, zf_db + 0.11, "ES_MarbleWhite")
    g_furn.add_cyl(-16.05, -6.96, zf_db + 0.044, zf_db + 0.050, 0.042, "ES_DarkIron", 12)
    g_furn.add_box(-16.82, -15.30, -6.34, -6.28, zf_db, zf_db + 2.25, "ES_SubwayTile")
    g_furn.add_box(-15.32, -15.29, -7.58, -6.34, zf_db + 0.044, zf_db + 2.25, "ES_SubwayTile")
    g_furn.add_tube((-16.78, -7.56, zf_db + 2.12), (-16.78, -6.34, zf_db + 2.12), 0.014, "ES_Chrome", 10)
    for pk in range(5):
        pv = -7.52 + pk * 0.052
        pu_off = -16.78 + (0.018 if pk % 2 == 0 else -0.018)
        g_furn.add_box(pu_off - 0.012, pu_off + 0.012, pv - 0.022, pv + 0.022, zf_db + 0.14, zf_db + 2.10, "ES_BedSheet")
    g_furn.add_tube((-15.30, -6.96, zf_db + 2.02), (-15.54, -6.96, zf_db + 1.95), 0.012, "ES_Chrome", 8)
    g_furn.add_cyl(-15.54, -6.96, zf_db + 1.90, zf_db + 1.955, 0.055, "ES_Chrome", 12, r_top=0.025)
    g_furn.add_tube((-15.30, -6.96, zf_db + 1.12), (-15.345, -6.96, zf_db + 1.12), 0.055, "ES_Chrome", 12)
    # Porcelain toilet neatly North of shower + chrome towel bar w/ folded bath towel on South wall + crisp white baseboards!
    g_furn.add_cyl(-15.62, -5.25, zf_db, zf_db + 0.39, 0.15, "ES_Porcelain", 14, r_top=0.20)
    g_furn.add_cyl(-15.62, -5.25, zf_db + 0.392, zf_db + 0.43, 0.22, "ES_Porcelain", 16)
    g_furn.add_box(-15.48, -15.30, -5.47, -5.03, zf_db + 0.40, zf_db + 0.84, "ES_Porcelain")
    g_furn.add_tube((-18.20, -7.594, zf_db + 1.18), (-18.20, -7.51, zf_db + 1.18), 0.012, "ES_Chrome", 8)
    g_furn.add_tube((-17.50, -7.594, zf_db + 1.18), (-17.50, -7.51, zf_db + 1.18), 0.012, "ES_Chrome", 8)
    g_furn.add_tube((-18.22, -7.51, zf_db + 1.18), (-17.48, -7.51, zf_db + 1.18), 0.011, "ES_Chrome", 8)
    g_furn.add_box(-18.12, -17.58, -7.535, -7.485, zf_db + 0.62, zf_db + 1.17, "ES_BedGreen")
    # Crisp white bath baseboards along clear wall runs
    g_int.add_box(-19.16, -16.86, -7.592, -7.574, zf_db + 0.006, zf_db + 0.115, "ES_WhiteTrim")
    g_int.add_box(-17.54, -15.32, -3.526, -3.508, zf_db + 0.006, zf_db + 0.115, "ES_WhiteTrim")
    g_int.add_box(-15.306, -15.288, -6.24, -3.54, zf_db + 0.006, zf_db + 0.115, "ES_WhiteTrim")
    add_ceiling_fixture(g_furn, "LT_1F_Dir_Bath", -17.25, -5.55, z1, power=200.0, kind="drum", size=(0.8, 0.8))

    # 2. West Egress Stairwell (u=-23.81..-15.28, v=-3.36..+3.10)
    add_stair_flight(g_furn, *STAIR_WEST_CUT, zf, Z_2_FLR, axis="U", run_dir=-1, n_steps=16, top_newels=False)
    add_ceiling_fixture(g_furn, "LT_1F_WestStair", -19.50, 1.80, z1, power=200.0, kind="drum", size=(0.9, 0.9))

    # 3. NW Chapter Laundry & Caddie Locker Room (u=-23.81..-15.28, v=+3.24..+12.19)
    MILLWORK_EXCLUDE_UV.append((-23.85, -15.24, 3.20, 12.24, Z_1_FLR))
    g_int.add_box(-23.80, -15.29, 3.25, 12.18, zf + 0.002, zf + 0.012, "ES_BathTile")
    zf_l = zf + 0.012
    # 4 Beveled-Drum Front-Load Washers/Dryers along solid East wall (v=4.15..6.85 -> 100% clear of v=10.10 window!)
    for lv in (4.15, 5.05, 5.95, 6.85):
        add_washer_dryer(g_furn, -15.28, lv, zf_l, out_dir=-1)
    # Bracketed white architectural detergent shelf w/ 6 sculpted jugs above machines (crisp white corbel brackets!)
    g_furn.add_box(-15.66, -15.29, 3.80, 7.25, zf_l + 1.56, zf_l + 1.595, "ES_WhiteTrim")
    for bv in (4.00, 5.52, 7.05):
        g_furn.add_box(-15.58, -15.29, bv - 0.022, bv + 0.022, zf_l + 1.44, zf_l + 1.558, "ES_WhiteTrim")
    for jv, jm in ((4.15, "ES_DetBlue"), (4.65, "ES_DetOrg"), (5.30, "ES_DetBlue"), (5.85, "ES_DetOrg"), (6.45, "ES_DetBlue"), (6.95, "ES_DetOrg")):
        add_detergent_jug(g_furn, -15.48, jv, zf_l + 1.598, jm)
    # Central Marble Folding Table w/ crisp rounded-fold towels (r=0.017 -> 0 SAT!)
    add_table(g_furn, -20.20, -18.70, 5.50, 8.50, zf_l, h=0.88, top_mat="ES_MarbleWhite", leg_mat="ES_Stainless")
    for tk, tv in enumerate((6.10, 7.00, 7.90)):
        tmat = ("ES_BedSheet", "ES_BedGreen", "ES_GoldAccent")[tk]
        for layer in range(3):
            zl = zf_l + 0.884 + layer * 0.038
            g_furn.add_box(-19.65, -19.25, tv - 0.19, tv + 0.19, zl, zl + 0.034, tmat)
            g_furn.add_tube((-19.65, tv - 0.17, zl + 0.017), (-19.65, tv + 0.17, zl + 0.017), 0.017, tmat, 8)
    # Walnut Caddie Golf-Bag Locker Cubbies w/ detailed golf bags (base cuff, ball pocket, strap, collar & sculpted club heads!)
    g_furn.add_box(-22.60, -18.20, 3.26, 3.80, zf_l, zf_l + 0.08, "ES_Walnut")
    g_furn.add_box(-22.60, -18.20, 3.26, 3.80, zf_l + 1.98, zf_l + 2.04, "ES_Walnut")
    for k in range(6):
        lu = -22.60 + k * (4.40 / 5.0)
        g_furn.add_box(lu - 0.02, lu + 0.02, 3.26, 3.80, zf_l + 0.084, zf_l + 1.976, "ES_Walnut")
        if k < 5:
            gu = lu + 0.44
            g_furn.add_cyl(gu, 3.56, zf_l + 0.084, zf_l + 0.16, 0.138, "ES_DarkIron", 14)
            g_furn.add_cyl(gu, 3.56, zf_l + 0.162, zf_l + 0.90, 0.128, "ES_EvansGreen", 14, r_top=0.142)
            g_furn.add_cyl(gu, 3.56, zf_l + 0.902, zf_l + 0.96, 0.148, "ES_WhiteTrim", 14)
            # Front zippered ball pocket + angled leather carry strap
            g_furn.add_box(gu - 0.075, gu + 0.075, 3.68, 3.74, zf_l + 0.24, zf_l + 0.64, "ES_SofaCamel")
            g_furn.add_tube((gu + 0.11, 3.64, zf_l + 0.28), (gu + 0.13, 3.66, zf_l + 0.84), 0.016, "ES_SofaCamel", 8)
            # 5 staggered steel shafts w/ sculpted woods & iron club heads
            for cu_off, cv_off, ch, cmat, cr in (
                (-0.06, -0.02, 1.30, "ES_DarkIron", 0.044), (0.0, 0.03, 1.24, "ES_Brass", 0.036),
                (0.06, -0.02, 1.18, "ES_Stainless", 0.032), (-0.03, 0.04, 1.14, "ES_Stainless", 0.030),
                (0.04, 0.04, 1.10, "ES_Stainless", 0.028),
            ):
                g_furn.add_cyl(gu + cu_off, 3.56 + cv_off, zf_l + 0.962, zf_l + ch, 0.007, "ES_Chrome", 6)
                g_furn.add_sphere(gu + cu_off + 0.022, 3.56 + cv_off, zf_l + ch + 0.015, cr, cr * 0.65, cr * 0.72, cmat, 10, 6)
    add_ceiling_fixture(g_furn, "LT_1F_Laundry_S", -19.50, 5.80, z1, power=220.0, kind="drum", size=(1.0, 1.0), color=(0.98, 0.98, 0.96))
    add_ceiling_fixture(g_furn, "LT_1F_Laundry_N", -19.50, 9.60, z1, power=220.0, kind="drum", size=(1.0, 1.0), color=(0.98, 0.98, 0.96))


# ==============================================================================
# 8. FULL WALKABLE 2F INTERIOR (Z_2_FLR=3.64..Z_2_CLG=6.32) + AUTO MILLWORK
# ==============================================================================
def _furnish_spine_bedroom(g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                           z0: float, z1: float, side: str, tag: str, duvet_mat: str, throw_mat: str):
    """Furnish a 2F Scholar's Bedroom with ALL furniture strictly on solid interior walls (0 blocked glazing, 0 float!)."""
    zf = z0 + 0.006
    um = 0.5 * (u0 + u1)
    if side == "S":
        # Corridor wall is North (v1 = -1.89), door at u0+0.90; exterior window is South (v0 = -7.66)
        add_bed(g_furn, u1 - 1.06, -4.60, zf, facing="W", duvet_mat=duvet_mat, w=1.12, length=2.02, throw_mat=throw_mat)
        add_nightstand(g_furn, u1 - 0.25, -3.62, zf, facing="W")
        add_wardrobe(g_furn, u0 + 0.02, -5.40, zf, facing="E")
        add_dresser_with_mirror(g_furn, u0 + 0.02, -3.85, zf, facing="E")
        add_desk_set(g_furn, u1 - 1.05, v1 - 0.34, zf, facing="S")
        g_furn.add_rug(um - 0.70, um + 0.40, -6.55, -5.55, zf, "ES_RugWoven")
        g_furn.add_art_frame("V", u1, -1, -4.60, z0 + 1.72, 0.90, 0.65, "ES_ArtGolf", "ES_Brass")
        add_ceiling_fixture(g_furn, f"LT_2F_{tag}", um, -4.75, z1, power=190.0, kind="drum", size=(0.9, 0.9))
    else:
        # Corridor wall is South (v0 = +1.79), door at u0+0.90; exterior window is North (v1 = +7.28)
        add_bed(g_furn, u1 - 1.06, 4.60, zf, facing="W", duvet_mat=duvet_mat, w=1.12, length=2.02, throw_mat=throw_mat)
        add_nightstand(g_furn, u1 - 0.25, 3.62, zf, facing="W")
        add_wardrobe(g_furn, u0 + 0.02, 5.30, zf, facing="E")
        add_dresser_with_mirror(g_furn, u0 + 0.02, 3.75, zf, facing="E")
        add_desk_set(g_furn, u1 - 1.05, v0 + 0.34, zf, facing="N")
        g_furn.add_rug(um - 0.70, um + 0.40, 5.45, 6.45, zf, "ES_RugWoven")
        g_furn.add_art_frame("V", u1, -1, 4.60, z0 + 1.72, 0.90, 0.65, "ES_ArtCrest", "ES_Brass")
        add_ceiling_fixture(g_furn, f"LT_2F_{tag}", um, 4.55, z1, power=190.0, kind="drum", size=(0.9, 0.9))


def build_interior_2f(g_int: MeshGroup, g_furn: MeshGroup):
    z0, z1 = Z_2_FLR, Z_2_CLG
    zf = z0 + 0.006

    # ---- A. 2F CENTRAL CORRIDOR & SUITE PARTITIONS (v=-1.89..-1.75 & +1.65..+1.79) ----
    # South Spine Suites: u splits at -10.57, -4.17, +3.23, +7.03 (100% clear of all South & North 2F windows!)
    s_suites = [
        (-15.14, -10.57, "Rm201", "ES_BedGreen", "ES_GoldAccent"),
        (-10.43, -4.17,  "Rm203", "ES_BedNavy",  "ES_GoldAccent"),
        (-4.03,   3.23,  "Rm205", "ES_BedCream", "ES_SofaGreen"),
        (3.37,    7.03,  "Rm207", "ES_BedGreen", "ES_GoldAccent"),
        (7.17,   13.91,  "Rm209", "ES_BedNavy",  "ES_GoldAccent"),
    ]
    n_suites = [
        (-15.14, -10.57, "Rm202", "ES_BedCream", "ES_SofaGreen"),
        (-10.43, -4.17,  "Rm204", "ES_BedGreen", "ES_GoldAccent"),
        # (-4.03 .. +3.23) is open 2F Central Scholars' Study Lounge!
        (3.37,    7.03,  "Rm208", "ES_BedNavy",  "ES_GoldAccent"),
        (7.17,   13.91,  "Rm210", "ES_BedCream", "ES_SofaGreen"),
    ]

    # Corridor South wall (v=-1.89..-1.75) with doors into all 5 South suites
    s_doors = [(ua + 0.45, ua + 1.35, z0, z0 + 2.12) for ua, _, _, _, _ in s_suites]
    _add_int_wall(g_int, "U", -1.89, -15.14, 13.91, z0, z1, s_doors)
    for ua, _, _, _, _ in s_suites:
        add_interior_door(g_furn, "U", -1.89, ua + 0.90, z0, w=0.90, h=2.12, plaque=True)

    # Corridor North wall (v=+1.65..+1.79) with doors into 4 North suites + wide cased archway into Central Study Lounge!
    n_doors = [(ua + 0.45, ua + 1.35, z0, z0 + 2.12) for ua, _, _, _, _ in n_suites]
    n_doors.append((-1.80, 1.00, z0, z0 + 2.38))
    _add_int_wall(g_int, "U", 1.65, -15.14, 13.91, z0, z1, n_doors)
    for ua, _, _, _, _ in n_suites:
        add_interior_door(g_furn, "U", 1.65, ua + 0.90, z0, w=0.90, h=2.12, plaque=True)
    add_cased_opening_trim(g_int, "U", 1.65, INT_T, -1.80, 1.00, z0, z0 + 2.38)

    # Demising walls between Spine suites (South & North)
    for du in (-10.57, -4.17, 3.23, 7.03):
        _add_int_wall(g_int, "V", du, -7.66, -1.89, z0, z1, [])
        _add_int_wall(g_int, "V", du, 1.79, 7.28, z0, z1, [])

    # Spine end-walls separating Spine from West & East Wings (wide open corridor archways v=-1.60..+1.50!)
    _add_int_wall(g_int, "V", -15.28, -7.66, 7.28, z0, z1, [(-1.60, 1.50, z0, z0 + 2.38)])
    add_cased_opening_trim(g_int, "V", -15.28, INT_T, -1.60, 1.50, z0, z0 + 2.38)
    _add_int_wall(g_int, "V", 13.91, -7.66, 7.28, z0, z1, [(-1.60, 1.50, z0, z0 + 2.38)])
    add_cased_opening_trim(g_int, "V", 13.91, INT_T, -1.60, 1.50, z0, z0 + 2.38)

    # Furnish all 9 Spine Scholars' Bedrooms
    for ua, ub, tag, dmat, tmat in s_suites:
        _furnish_spine_bedroom(g_furn, ua, ub, -7.66, -1.89, z0, z1, "S", tag, dmat, tmat)
    for ua, ub, tag, dmat, tmat in n_suites:
        _furnish_spine_bedroom(g_furn, ua, ub, 1.79, 7.28, z0, z1, "N", tag, dmat, tmat)

    # ---- B. 2F CENTRAL SCHOLARS' STUDY LOUNGE (u=-4.03..+3.23, v=+1.79..+7.28) ----
    g_furn.add_rug(-2.60, 1.80, 3.10, 6.10, zf, "ES_RugWoven")
    zf_sl = zf + 0.011
    add_sofa(g_furn, -0.40, 3.55, zf_sl, 2.20, 0.90, facing="N", fabric="ES_SofaGreen", pillow_mat="ES_GoldAccent")
    add_table(g_furn, -1.10, 0.30, 4.75, 5.45, zf_sl, h=0.46, top_mat="ES_Walnut")
    add_bookcase(g_furn, -3.995, 4.55, zf, width=1.60, h=2.05, facing="E")
    add_bookcase(g_furn, 3.195, 4.55, zf, width=1.60, h=2.05, facing="W")
    add_potted_plant(g_furn, -3.45, 6.65, zf, h=1.15)
    add_potted_plant(g_furn, 2.65, 6.65, zf, h=1.15)
    add_ceiling_fixture(g_furn, "LT_2F_StudyLounge", -0.40, 4.65, z1, power=240.0, kind="chandelier", size=(1.3, 1.3))

    # Central 2F Corridor Lighting & Runners
    for cu, tag in ((-11.50, "W"), (-4.50, "CW"), (2.50, "CE"), (9.50, "E")):
        add_ceiling_fixture(g_furn, f"LT_2F_Corr_{tag}", cu, -0.05, z1, power=160.0, kind="drum", size=(0.9, 0.9))

    # ---- C. WEST WING 2F: STAIRWELL HALL, SW DOUBLE SUITE (Rm 211) & NW SPA BATH ----
    # Partitions at v=-3.94..-3.80 (to Rm 211) & v=+4.06..+4.20 (to NW Spa Bath) — 100% clear of West outer windows!
    _add_int_wall(g_int, "U", -3.94, -23.81, -15.28, z0, z1, [(-17.30, -16.40, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", -3.94, -16.85, z0, w=0.90, h=2.12, plaque=True)
    _add_int_wall(g_int, "U", 4.06, -23.81, -15.28, z0, z1, [(-16.81, -15.85, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", 4.06, -16.33, z0, w=0.96, h=2.12)

    # Guarded West Stairwell Overlook Balustrades seated solidly on 2F floor (open West exit u=-22.20!)
    wu0, wu1, wv0, wv1 = STAIR_WEST_CUT
    add_balustrade(g_furn, "U", wv0 - 0.06, wu0 - 0.06, wu1 + 0.06, z0 + 0.006, z0 + 0.94, end_posts=True)
    add_balustrade(g_furn, "U", wv1 + 0.06, wu0 - 0.06, wu1 + 0.06, z0 + 0.006, z0 + 0.94, end_posts=True)
    add_balustrade(g_furn, "V", wu1 + 0.06, wv0 + 0.02, wv1 - 0.02, z0 + 0.006, z0 + 0.94, end_posts=False)
    # Furnish 2F West Overlook Landing w/ Study Grouping, Rug, Stocked Bookcase, Reading Armchair, Plant & Chapter Art!
    g_furn.add_rug(-21.90, -18.00, 0.95, 3.15, zf, "ES_RugWoven")
    zf_wl = zf + 0.011
    add_table(g_furn, -20.80, -19.10, 1.65, 2.45, zf_wl, h=0.75, top_mat="ES_Walnut")
    for cu in (-20.30, -19.60):
        add_chair(g_furn, cu, 1.32, zf_wl, facing="N", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
        add_chair(g_furn, cu, 2.78, zf_wl, facing="S", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
    add_bookcase(g_furn, -21.20, 4.025, zf, width=1.60, h=2.05, facing="S")
    add_sofa(g_furn, -16.80, 2.20, zf, 1.05, 0.88, facing="W", fabric="ES_SofaCamel", pillow_mat="ES_SofaGreen")
    add_potted_plant(g_furn, -23.25, 3.50, zf, h=1.20)
    g_furn.add_art_frame("U", 4.06, -1, -18.80, z0 + 1.72, 1.20, 0.88, "ES_ArtGolf", "ES_Brass")
    g_furn.add_art_frame("U", -3.80, +1, -20.00, z0 + 1.72, 1.20, 0.88, "ES_ArtCrest", "ES_Brass")
    add_ceiling_fixture(g_furn, "LT_2F_WestHall", -19.50, 2.10, z1, power=240.0, kind="chandelier", size=(1.2, 1.2))

    # West SW Double-Scholar Corner Suite (Rm 211: u=-23.81..-15.28, v=-12.52..-3.94)
    add_bed(g_furn, -21.20, -5.02, zf, facing="S", duvet_mat="ES_BedGreen", w=1.12, length=2.02, throw_mat="ES_GoldAccent")
    add_bed(g_furn, -18.80, -5.02, zf, facing="S", duvet_mat="ES_BedNavy",  w=1.12, length=2.02, throw_mat="ES_GoldAccent")
    add_nightstand(g_furn, -20.00, -4.22, zf, facing="S")
    add_wardrobe(g_furn, -15.30, -5.40, zf, facing="W")
    add_dresser_with_mirror(g_furn, -15.30, -7.00, zf, facing="W")
    add_desk_set(g_furn, -21.00, -8.50, zf, facing="E")
    add_desk_set(g_furn, -18.00, -8.50, zf, facing="W")
    g_furn.add_rug(-21.20, -17.80, -11.30, -9.80, zf, "ES_RugWoven")
    g_furn.add_art_frame("U", -3.94, -1, -20.00, z0 + 1.80, 1.15, 0.85, "ES_ArtGolf", "ES_Brass")
    add_ceiling_fixture(g_furn, "LT_2F_Rm211_N", -19.50, -6.50, z1, power=200.0, kind="drum", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_2F_Rm211_S", -19.50, -10.20, z1, power=200.0, kind="drum", size=(1.0, 1.0))

    # West NW Boutique Communal Spa Bath (u=-23.81..-15.28, v=+4.20..+12.19)
    MILLWORK_EXCLUDE_UV.append((-23.85, -15.24, 4.15, 12.24, z0))
    add_communal_spa_bath(g_int, g_furn, -23.81, -15.28, 4.20, 12.19, z0, z1, side="W")

    # ---- D. EAST WING 2F: MAIN STAIRWELL OVERLOOK, SE DOUBLE SUITE (Rm 212) & NE SPA BATH ----
    _add_int_wall(g_int, "U", -4.34, 14.05, 22.54, z0, z1, [(15.75, 16.65, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", -4.34, 16.20, z0, w=0.90, h=2.12, plaque=True)
    _add_int_wall(g_int, "U", 4.06, 14.05, 22.54, z0, z1, [(14.62, 15.58, z0, z0 + 2.12)])
    add_interior_door(g_furn, "U", 4.06, 15.10, z0, w=0.96, h=2.12)

    # Guarded Main Stairwell Overlook Balustrades (open West exit u=15.10!)
    mu0, mu1, mv0, mv1 = STAIR_MAIN_CUT
    add_balustrade(g_furn, "U", mv0 - 0.06, mu0 - 0.06, mu1 + 0.06, z0 + 0.006, z0 + 0.94, end_posts=True)
    add_balustrade(g_furn, "U", mv1 + 0.06, mu0 - 0.06, mu1 + 0.06, z0 + 0.006, z0 + 0.94, end_posts=True)
    add_balustrade(g_furn, "V", mu1 + 0.06, mv0 + 0.02, mv1 - 0.02, z0 + 0.006, z0 + 0.94, end_posts=False)
    # Furnish 2F East Overlook Gallery w/ Reading Study Table, Woven Rug, Loveseat (clear of rug!), Console, Plants & Art!
    g_furn.add_rug(17.65, 21.15, -0.55, 2.35, zf, "ES_RugWoven")
    zf_el = zf + 0.011
    add_table(g_furn, 18.40, 20.30, 0.30, 1.20, zf_el, h=0.75, top_mat="ES_Walnut")
    for cu in (18.95, 19.75):
        add_chair(g_furn, cu, -0.05, zf_el, facing="N", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
        add_chair(g_furn, cu, 1.55, zf_el, facing="S", seat_mat="ES_SofaGreen", frame_mat="ES_Walnut")
    add_sofa(g_furn, 16.45, 2.45, zf, 1.65, 0.88, facing="S", fabric="ES_SofaGreen", pillow_mat="ES_GoldAccent")
    g_furn.add_box(18.50, 20.30, 3.55, 4.02, zf, zf + 0.80, "ES_Walnut")
    g_furn.add_box(18.46, 20.34, 3.53, 4.03, zf + 0.804, zf + 0.845, "ES_MarbleWhite")
    add_floral_urn(g_furn, 19.40, 3.78, zf + 0.848, scale=0.80)
    add_potted_plant(g_furn, 21.90, 3.50, zf, h=1.25)
    add_potted_plant(g_furn, 21.90, -3.55, zf, h=1.25)
    g_furn.add_art_frame("U", 4.06, -1, 19.40, z0 + 1.76, 1.30, 0.94, "ES_ArtCrest", "ES_Brass")
    add_wall_sconce(g_furn, 18.45, 4.06, z0 + 1.76, "U", -1)
    add_wall_sconce(g_furn, 20.35, 4.06, z0 + 1.76, "U", -1)
    g_furn.add_art_frame("U", -4.20, +1, 19.60, z0 + 1.72, 1.35, 0.94, "ES_ArtComposite", "ES_Brass")
    add_ceiling_fixture(g_furn, "LT_2F_EastGallery", 18.80, 1.10, z1, power=280.0, kind="chandelier", size=(1.4, 1.4))

    # East SE Double-Scholar Corner Suite (Rm 212: u=14.05..22.54, v=-11.48..-4.34)
    add_bed(g_furn, 18.40, -5.42, zf, facing="S", duvet_mat="ES_BedGreen", w=1.12, length=2.02, throw_mat="ES_GoldAccent")
    add_bed(g_furn, 20.80, -5.42, zf, facing="S", duvet_mat="ES_BedCream", w=1.12, length=2.02, throw_mat="ES_SofaGreen")
    add_nightstand(g_furn, 19.60, -4.62, zf, facing="S")
    add_wardrobe(g_furn, 14.07, -5.50, zf, facing="E")
    add_dresser_with_mirror(g_furn, 14.07, -7.10, zf, facing="E")
    add_desk_set(g_furn, 17.20, -8.50, zf, facing="E")
    add_desk_set(g_furn, 20.10, -8.50, zf, facing="W")
    g_furn.add_rug(16.80, 20.20, -10.60, -9.50, zf, "ES_RugWoven")
    g_furn.add_art_frame("U", -4.34, -1, 19.60, z0 + 1.80, 1.15, 0.85, "ES_ArtComposite", "ES_Brass")
    add_ceiling_fixture(g_furn, "LT_2F_Rm212_N", 18.30, -6.60, z1, power=200.0, kind="drum", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_2F_Rm212_S", 18.30, -9.80, z1, power=200.0, kind="drum", size=(1.0, 1.0))

    # East NE Boutique Communal Spa Bath (u=14.05..22.54, v=+4.20..+11.63)
    MILLWORK_EXCLUDE_UV.append((14.00, 22.58, 4.15, 11.68, z0))
    add_communal_spa_bath(g_int, g_furn, 14.05, 22.54, 4.20, 11.63, z0, z1, side="E")


def add_missing_millwork(g_int: MeshGroup, g_shell: MeshGroup):
    """Auto-add continuous crown molding & baseboard on EVERY un-trimmed 1F & 2F interior wall (0 SAT, crisp 90° wraps!)."""
    all_walls = list(g_shell.wall_boxes) + list(g_int.wall_boxes)

    def _in_footprint(u: float, v: float) -> bool:
        if U_W_OUT + WALL_T - 0.02 <= u <= U_W_IN - WALL_T + 0.02 and V_W_S + WALL_T - 0.02 <= v <= V_W_N - WALL_T + 0.02:
            return True
        if U_W_IN - WALL_T - 0.02 <= u <= U_E_IN + WALL_T + 0.02 and V_C_S + WALL_T - 0.02 <= v <= V_C_N - WALL_T + 0.02:
            return True
        if U_E_IN + WALL_T - 0.02 <= u <= U_E_OUT - WALL_T + 0.02 and V_E_S + WALL_T - 0.02 <= v <= V_E_N - WALL_T + 0.02:
            return True
        return False

    def _is_excluded(u: float, v: float, z_flr: float, kind: str) -> bool:
        for eu0, eu1, ev0, ev1, ez in MILLWORK_EXCLUDE_UV:
            if abs(ez - z_flr) < 0.5 and eu0 <= u <= eu1 and ev0 <= v <= ev1:
                return True
        if kind == "base":
            for eu0, eu1, ev0, ev1, ez in MILLWORK_BASE_EXCLUDE_UV:
                if abs(ez - z_flr) < 0.5 and eu0 <= u <= eu1 and ev0 <= v <= ev1:
                    return True
        return False

    def _subtract(segs, cuts):
        out = list(segs)
        for ca, cb in cuts:
            nxt = []
            for a, b in out:
                if cb <= a or ca >= b:
                    nxt.append((a, b))
                else:
                    if ca > a:
                        nxt.append((a, ca))
                    if cb < b:
                        nxt.append((cb, b))
            out = nxt
        return [(a, b) for a, b in out if b - a >= 0.02]

    def _merge(segs, tol=0.05):
        if not segs:
            return []
        segs = sorted(segs)
        out = [segs[0]]
        for a, b in segs[1:]:
            if a <= out[-1][1] + tol:
                out[-1] = (out[-1][0], max(out[-1][1], b))
            else:
                out.append((a, b))
        return out

    CORNER_INSET_V = 0.002

    for z_flr, z_clg, base_off in ((Z_1_FLR, Z_1_CLG, 0.032), (Z_2_FLR, Z_2_CLG, 0.016)):
        for kind, z_a, z_b, d0, d1, pad_s in (
            ("base",  z_flr + base_off, z_flr + base_off + 0.110, 0.008, 0.024, 0.028),
            ("crown", z_clg - 0.090, z_clg - 0.010, 0.008, 0.032, 0.036),
        ):
            faces_by_key: dict[tuple[str, float, int], list[tuple[float, float]]] = {}
            for u0, u1, v0, v1, za, zb in all_walls:
                if not (za <= z_a + 0.015 and zb >= z_b - 0.015):
                    continue
                du, dv = u1 - u0, v1 - v0
                if du >= 0.18 and dv <= 0.45:
                    for vf, od in ((v0, -1), (v1, +1)):
                        if _in_footprint(0.5 * (u0 + u1), vf + od * 0.12):
                            faces_by_key.setdefault(("U", round(vf, 3), od), []).append((u0, u1))
                if dv >= 0.18 and du <= 0.45:
                    for uf, od in ((u0, -1), (u1, +1)):
                        if _in_footprint(uf + od * 0.12, 0.5 * (v0 + v1)):
                            faces_by_key.setdefault(("V", round(uf, 3), od), []).append((v0, v1))

            for (axis, face_c, od), raw_segs in faces_by_key.items():
                merged = _merge(raw_segs)
                c0, c1 = (face_c + d0, face_c + d1) if od > 0 else (face_c - d1, face_c - d0)
                cuts: list[tuple[float, float]] = []
                for ma, mc, mod, ms0, ms1, mz in MILLWORK_REG:
                    if ma == axis and mod == od and abs(mc - face_c) < 0.03 and abs(mz - z_flr) < 0.5:
                        cuts.append((ms0 - 0.04, ms1 + 0.04))
                if kind == "base":
                    for oa, oc0, oc1, os0, os1, oz in OPENING_BLOCKERS:
                        if oa == axis and oc0 <= face_c <= oc1 and abs(oz - z_flr) < 0.5:
                            cuts.append((os0 - 0.02, os1 + 0.02))
                for wu0, wu1, wv0, wv1, wza, wzb in all_walls:
                    if wza >= z_b or wzb <= z_a:
                        continue
                    # Only cut perpendicular walls that protrude IN FRONT OF face_c (inside corners!), NEVER outside corners!
                    if axis == "U":
                        protrudes = (wv1 > face_c + 0.005) if od > 0 else (wv0 < face_c - 0.005)
                        if protrudes and wv0 < c1 + 0.008 and wv1 > c0 - 0.008:
                            cuts.append((wu0 - pad_s, wu1 + pad_s))
                    else:
                        protrudes = (wu1 > face_c + 0.005) if od > 0 else (wu0 < face_c - 0.005)
                        if protrudes and wu0 < c1 + 0.008 and wu1 > c0 - 0.008:
                            cuts.append((wv0 - pad_s, wv1 + pad_s))
                ex_list = list(MILLWORK_EXCLUDE_UV) + (list(MILLWORK_BASE_EXCLUDE_UV) if kind == "base" else [])
                for eu0, eu1, ev0, ev1, ez in ex_list:
                    if abs(ez - z_flr) < 0.5:
                        if axis == "U" and ev0 <= face_c + od * 0.08 <= ev1:
                            cuts.append((eu0, eu1))
                        elif axis == "V" and eu0 <= face_c + od * 0.08 <= eu1:
                            cuts.append((ev0, ev1))

                final_segs = _subtract(merged, cuts)
                for sa, sb in final_segs:
                    sa_i = sa + (CORNER_INSET_V if axis == "V" else 0.004)
                    sb_i = sb - (CORNER_INSET_V if axis == "V" else 0.004)
                    if sb_i - sa_i < 0.10:
                        continue
                    sm = 0.5 * (sa_i + sb_i)
                    tu, tv = (sm, face_c + od * 0.08) if axis == "U" else (face_c + od * 0.08, sm)
                    if not _in_footprint(tu, tv) or _is_excluded(tu, tv, z_flr, kind):
                        continue
                    if axis == "U":
                        g_int.add_box(sa_i, sb_i, c0, c1, z_a, z_b, "ES_WhiteTrim")
                    else:
                        g_int.add_box(c0, c1, sa_i, sb_i, z_a, z_b, "ES_WhiteTrim")


# ==============================================================================
# 9. MASTER SCENE ASSEMBLY & CONTRACT-COMPLIANT BLEND SAVE
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MILLWORK_REG.clear()
    OPENING_BLOCKERS.clear()
    LIGHTS_SPEC.clear()
    MILLWORK_EXCLUDE_UV.clear()
    MILLWORK_BASE_EXCLUDE_UV.clear()

    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Strict single asset collection & origin root contract
    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    # Build all packed-RGBA textures & multi-node bumped PBR materials (0 flat 2-node shaders!)
    mats = build_materials()

    g_shell = MeshGroup("ES_ExteriorShell")
    g_trim  = MeshGroup("ES_ExteriorTrim")
    g_roof  = MeshGroup("ES_RoofSystem")
    g_glass = MeshGroup("ES_Glazing")
    g_site  = MeshGroup("ES_SiteContext")
    g_int   = MeshGroup("ES_InteriorShell")
    g_furn  = MeshGroup("ES_InteriorFurniture")

    build_exterior(g_shell, g_trim, g_roof, g_glass, g_site)
    _add_floor_slabs(g_int)
    build_interior_1f(g_int, g_furn)
    build_interior_2f(g_int, g_furn)
    add_missing_millwork(g_int, g_shell)

    for g in (g_shell, g_trim, g_roof, g_glass, g_site, g_int, g_furn):
        g.to_object(coll, root, mats)

    # Create invisible Cycles AREA lights for every interior fixture (visible_camera/glossy/transmission/shadow = False!)
    for name, lu, lv, lz, power, sx, sy, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = power
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.color = col
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = uv_to_local(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_volume_scatter = False
        lobj.visible_shadow = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Purge any stray unused datablocks (0 FONT datablocks, 0 stray cameras!)
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    # Remove any accidental .blend1 backup
    b1 = OUT_BLEND + "1"
    if os.path.exists(b1):
        os.remove(b1)
    print(f"[OK] Saved R216 Evans Scholars House -> {OUT_BLEND}")
    print(f"     Objects={len(coll.objects)}, Lights={len(LIGHTS_SPEC)}, Images={len(bpy.data.images)}, Mats={len(bpy.data.materials)}")


if __name__ == "__main__":
    build_all()
