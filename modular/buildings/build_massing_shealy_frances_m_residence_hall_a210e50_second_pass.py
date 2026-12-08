"""
Second-pass 10/10 architectural builder for:
  Rank 129: Frances M. Shealy Residence Hall (SHLY, Windsor Halls Unit B, 1937)
  207 N. Russell St., West Lafayette, IN 47906
  Asset ID: massing_shealy_frances_m_residence_hall_a210e50

Architecture & exact sources verified in research/second_pass/buildings/massing_shealy_frances_m_residence_hall_a210e50/README.md:
- Official 56-vertex Purdue GIS FID 277 chevron/boomerang footprint (1,815.01 m^2)
- Official GIS floor elevations: B=-2.41m (-7.9ft), F01=1.22m (+4.0ft), F02=4.85m (+15.9ft),
  F03=7.92m (+26.0ft), F04=11.00m (+36.1ft), verified against 2018 Indiana QL2 3DEP LiDAR NDHM
  (main continuous slate ridge 17.00m, central North crow-stepped gable apex 18.37m, South courtyard
  gable 16.30m, chimneys 17.40-17.94m).
- Direct Street View (sv_01..sv_04), 16K Scholer mirror-twin close-ups (sv_05..sv_09),
  Esri z20 leaf-off aerial (esri_z20_shealy_aerial.jpg), and A2SO4 historic renovation dossier.
"""

import math
import os
import sys
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "massing_shealy_frances_m_residence_hall_a210e50"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

# Exact Symmetry Frame anchored to GIS FID 277 North Entrance Wall (v09-v10)
OX = -595.416
OY = -134.392
THETA = 0.0050904  # +0.2917 deg CCW from +X
CT = math.cos(THETA)
ST = math.sin(THETA)
S2 = math.sqrt(2.0)
IS2 = 1.0 / S2

# Floor & Roof Elevations (meters, campus world Z; grade = 0.00)
Z_B_FL = -2.41
Z_B_CEIL = 0.96
Z_GRADE = 0.00
Z_WT = 1.18        # Indiana limestone water-table top
Z_F1 = 1.22        # 1st Floor (Grand Tudor Public Floor)
Z_F1_CEIL = 4.58
Z_F2 = 4.85        # 2nd Floor Residential
Z_F2_CEIL = 7.68
Z_F3 = 7.92        # 3rd Floor Wall-Gable Residential
Z_F3_CEIL = 10.75
Z_F4 = 11.00       # 4th Floor Dormer Attic
Z_EAVE = 10.22     # Main wing slate roof eave at t = +/-6.51 m
Z_RIDGE = 17.00    # Continuous chevron slate ridge (LiDAR verified)
Z_N_PEAK = 18.37   # Central North crow-stepped gable apex (LiDAR verified)
Z_S_PEAK = 16.30   # Central South courtyard gable apex (LiDAR verified)

# Exact Wing Centerlines
U_C = 5.4025
V_RIDGE = -6.661
WALL_T = 0.42
HALF_W_MAIN = 6.51
HALF_W_END = 5.64
SLOPE_MAIN = (Z_RIDGE - Z_EAVE) / HALF_W_MAIN  # ~1.0415 (~46.2 deg steep Tudor slate)


# =============================================================================
# COORDINATE TRANSFORMS
# =============================================================================
def uv_to_world(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))


def wing_to_uv(side, s, t):
    """side=+1 East Wing (SE), side=-1 West Wing (SW).
    s runs outward along wing from (side*U_C, V_RIDGE);
    t runs outward toward outer NE/NW face (+t) and courtyard (-t)."""
    u = side * (U_C + (s + t) * IS2)
    v = V_RIDGE + (-s + t) * IS2
    return (u, v)


def wing_to_world(side, s, t, z):
    u, v = wing_to_uv(side, s, t)
    return uv_to_world(u, v, z)


def roof_z_at_t(t_abs):
    return Z_RIDGE - t_abs * SLOPE_MAIN


# =============================================================================
# PACKED RGBA PNG TEXTURE SYNTHESIS (ZERO EXTERNAL IMAGE DEPENDENCIES)
# =============================================================================
def _write_png_bytes(w, h, rgba_bytes):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def pack_rgba_image(name, w, h, buf):
    import tempfile
    png_data = _write_png_bytes(w, h, buf)
    tmp = os.path.join(tempfile.gettempdir(), f"{name}.png")
    with open(tmp, "wb") as f:
        f.write(png_data)
    img = bpy.data.images.load(tmp, check_existing=False)
    img.name = name
    img.pack()
    try:
        os.remove(tmp)
    except OSError:
        pass
    return img


def _make_canvas(w, h, r, g, b, a=255):
    return bytearray([r, g, b, a] * (w * h))


def _set_px(buf, w, h, x, y, r, g, b, a=255):
    if 0 <= x < w and 0 <= y < h:
        idx = (y * w + x) * 4
        buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = a


def _fill_rect(buf, w, h, x0, y0, x1, y1, r, g, b, a=255):
    for y in range(max(0, int(y0)), min(h, int(y1))):
        for x in range(max(0, int(x0)), min(w, int(x1))):
            _set_px(buf, w, h, x, y, r, g, b, a)


def _fill_ellipse(buf, w, h, cx, cy, rx, ry, r, g, b, a=255):
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                _set_px(buf, w, h, x, y, r, g, b, a)


FONT_5X7 = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","10010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '3': ["11110","00001","00001","01110","00001","00001","11110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '9': ["01110","10001","10001","01111","00001","00001","01110"],
    '0': ["01110","10011","10101","10101","11001","10001","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '>': ["10000","01000","00100","00010","00100","01000","10000"],
    '<': ["00001","00010","00100","01000","00100","00010","00001"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
}


def _draw_text(buf, w, h, text, cx, cy, scale, r, g, b):
    text = text.upper()
    tw = len(text) * 6 * scale - scale
    x0 = int(cx - tw / 2)
    y0 = int(cy - 3.5 * scale)
    for ci, ch in enumerate(text):
        glyph = FONT_5X7.get(ch, FONT_5X7[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    _fill_rect(buf, w, h,
                               x0 + (ci * 6 + gx) * scale, y0 + gy * scale,
                               x0 + (ci * 6 + gx + 1) * scale, y0 + (gy + 1) * scale,
                               r, g, b)


def build_packed_textures():
    imgs = {}

    # 1. Bronze Building Name Plaque ("SHEALY HALL / 1937")
    w, h = 512, 256
    buf = _make_canvas(w, h, 72, 50, 32)
    _fill_rect(buf, w, h, 14, 14, w - 14, h - 14, 178, 138, 72)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 58, 39, 25)
    _draw_text(buf, w, h, "FRANCES M.", w // 2, 74, 5, 224, 186, 108)
    _draw_text(buf, w, h, "SHEALY HALL", w // 2, 138, 7, 236, 198, 120)
    _draw_text(buf, w, h, "WINDSOR  1937", w // 2, 200, 4, 205, 168, 96)
    imgs["SHLY_Plaque_Tex"] = pack_rgba_image("SHLY_Plaque_Tex", w, h, buf)

    # 2. Carved Indiana Limestone Heraldic Lion-and-Shield Overdoor Relief (high-contrast carved relief!)
    w, h = 512, 384
    buf = _make_canvas(w, h, 178, 166, 144)
    _fill_rect(buf, w, h, 14, 14, w - 14, h - 14, 108, 96, 78)
    _fill_rect(buf, w, h, 28, 28, w - 28, h - 28, 162, 150, 128)
    # Quatrefoil carved shadows in corners
    for cx, cy in [(64, 64), (w - 64, 64), (64, h - 64), (w - 64, h - 64)]:
        _fill_ellipse(buf, w, h, cx, cy, 24, 24, 98, 86, 68)
        _fill_ellipse(buf, w, h, cx, cy, 14, 14, 206, 194, 170)
    # Sculpted heraldic shield (center-right) with bold dark undercut shadow
    for y in range(106, 310):
        t = (y - 106) / 204.0
        half = 70 if t < 0.55 else int(70 * max(0.0, 1.0 - ((t - 0.55) / 0.45) ** 1.4))
        _fill_rect(buf, w, h, 294 - half - 8, y, 294 + half + 10, y + 1, 90, 78, 62)
        _fill_rect(buf, w, h, 290 - half, y, 290 + half, y + 1, 214, 202, 178)
    _fill_rect(buf, w, h, 242, 170, 338, 190, 114, 102, 82)
    _fill_ellipse(buf, w, h, 290, 228, 22, 22, 118, 106, 86)
    _fill_ellipse(buf, w, h, 290, 228, 10, 10, 224, 212, 188)
    # Rampant sculpted stone lion holding the shield (bold carved relief + drop shadow!)
    for dx, dy, c in [(6, 6, (94, 82, 66)), (0, 0, (218, 206, 182))]:
        _fill_ellipse(buf, w, h, 174 + dx, 126 + dy, 38, 36, *c)
        _fill_ellipse(buf, w, h, 170 + dx, 202 + dy, 35, 58, *c)
        _fill_ellipse(buf, w, h, 156 + dx, 274 + dy, 30, 38, *c)
        _fill_rect(buf, w, h, 192 + dx, 162 + dy, 254 + dx, 184 + dy, *c)
        _fill_rect(buf, w, h, 190 + dx, 214 + dy, 248 + dx, 234 + dy, *c)
        _fill_ellipse(buf, w, h, 118 + dx, 232 + dy, 13, 44, *c)
    _fill_ellipse(buf, w, h, 182, 122, 22, 20, 232, 220, 196)
    imgs["SHLY_LionShield_Tex"] = pack_rgba_image("SHLY_LionShield_Tex", w, h, buf)

    # 3. Lobby Geometric Mosaic Tile Texture (cream, warm buff, charcoal border)
    w, h = 512, 512
    buf = _make_canvas(w, h, 214, 204, 184)
    tile = 32
    for gy in range(0, h, tile):
        for gx in range(0, w, tile):
            is_dark = ((gx // tile + gy // tile) % 4 == 0)
            is_mid = ((gx // tile + gy // tile) % 2 == 1)
            c = (74, 72, 68) if is_dark else ((188, 176, 154) if is_mid else (222, 213, 194))
            _fill_rect(buf, w, h, gx + 2, gy + 2, gx + tile - 2, gy + tile - 2, *c)
    imgs["SHLY_Mosaic_Tex"] = pack_rgba_image("SHLY_Mosaic_Tex", w, h, buf)

    # 4. Vintage Persian Collegiate Woven Rug Texture (deep muted burgundy, aged old gold, navy floral medallion)
    w, h = 512, 384
    buf = _make_canvas(w, h, 86, 24, 24)
    _fill_rect(buf, w, h, 14, 14, w - 14, h - 14, 152, 122, 68)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 26, 36, 56)
    _fill_rect(buf, w, h, 48, 48, w - 48, h - 48, 156, 126, 72)
    _fill_rect(buf, w, h, 56, 56, w - 56, h - 56, 94, 28, 26)
    # Fine ornamental border ticks & woven warp/weft grain
    for x in range(28, w - 28, 16):
        _fill_rect(buf, w, h, x, 30, x + 8, 42, 156, 126, 72)
        _fill_rect(buf, w, h, x, h - 42, x + 8, h - 30, 156, 126, 72)
    for y in range(28, h - 28, 16):
        _fill_rect(buf, w, h, 30, y, 42, y + 8, 156, 126, 72)
        _fill_rect(buf, w, h, w - 42, y, w - 30, y + 8, 156, 126, 72)
    _fill_ellipse(buf, w, h, w // 2, h // 2, 112, 68, 26, 36, 56)
    _fill_ellipse(buf, w, h, w // 2, h // 2, 82, 48, 152, 122, 68)
    _fill_ellipse(buf, w, h, w // 2, h // 2, 44, 26, 94, 28, 26)
    imgs["SHLY_Rug_Tex"] = pack_rgba_image("SHLY_Rug_Tex", w, h, buf)

    # 5. Framed Historic Portrait / Architectural Etching ("SHEALY HALL 1937")
    w, h = 384, 512
    buf = _make_canvas(w, h, 228, 220, 202)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 196, 186, 166)
    _fill_rect(buf, w, h, 36, 36, w - 36, h - 96, 168, 188, 208)  # Sky
    _fill_rect(buf, w, h, 36, 290, w - 36, h - 96, 82, 108, 66)  # Lawn
    # Tudor building silhouette painting
    _fill_rect(buf, w, h, 76, 185, 308, 310, 128, 56, 42)
    for y in range(118, 186):
        span = int((y - 118) * 1.1)
        _fill_rect(buf, w, h, 192 - span, y, 192 + span, y + 1, 68, 68, 72)
    _fill_rect(buf, w, h, 166, 195, 218, 285, 212, 202, 180)  # Limestone oriel
    _draw_text(buf, w, h, "SHEALY HALL 1937", w // 2, 456, 3, 52, 38, 26)
    imgs["SHLY_Art_Tex"] = pack_rgba_image("SHLY_Art_Tex", w, h, buf)

    # 6. Windsor Underground Tunnel Directional Sign
    w, h = 512, 256
    buf = _make_canvas(w, h, 38, 34, 30)
    _fill_rect(buf, w, h, 12, 12, w - 12, h - 12, 196, 164, 92)
    _fill_rect(buf, w, h, 20, 20, w - 20, h - 20, 32, 28, 26)
    _draw_text(buf, w, h, "WINDSOR TUNNELS", w // 2, 58, 4, 224, 188, 102)
    _draw_text(buf, w, h, "< WOOD   WARREN >", w // 2, 126, 4, 240, 236, 224)
    _draw_text(buf, w, h, "DINING COURT  DUHME", w // 2, 194, 3, 216, 210, 196)
    imgs["SHLY_TunnelSign_Tex"] = pack_rgba_image("SHLY_TunnelSign_Tex", w, h, buf)

    return imgs


# =============================================================================
# PROCEDURAL PBR MATERIALS (CYCLES, NON-TIR THIN-SHEET GLAZING)
# =============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _add_noise_var(nt, bsdf, c1, c2, scale=12.0, rough=0.75, bump_str=0.12, bump_scale=24.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (*c1, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough

    if bump_str > 0.0:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_materials(imgs):
    mats = {}

    # 1. Variegated Purdue Tudor Russet-Brown Brick (UV-mapped horizontal courses, rich Purdue albedo!)
    m, nt, bsdf, _ = _new_mat("SHLY_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 3.8
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.12
    brick.inputs["Brick Width"].default_value = 0.52
    brick.inputs["Row Height"].default_value = 0.19
    brick.inputs["Color1"].default_value = (0.145, 0.036, 0.020, 1.0)
    brick.inputs["Color2"].default_value = (0.072, 0.018, 0.011, 1.0)
    brick.inputs["Mortar"].default_value = (0.28, 0.25, 0.21, 1.0)
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.30
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.72, 0.68, 0.64, 1.0)
    ramp.color_ramp.elements[1].color = (1.12, 1.06, 0.98, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["brick"] = m

    # 2. Indiana Limestone (warm buff-cream, calibrated for sunlit Cycles AgX)
    m, nt, bsdf, _ = _new_mat("SHLY_Limestone")
    _add_noise_var(nt, bsdf, (0.42, 0.37, 0.29), (0.55, 0.49, 0.39), scale=2.2, rough=0.82, bump_str=0.14, bump_scale=18.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.20
    mats["limestone"] = m

    # 3. Variegated Charcoal Tudor Slate Roof Shingles (UV-mapped horizontal shingle courses!)
    m, nt, bsdf, _ = _new_mat("SHLY_Slate_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Mortar Size"].default_value = 0.016
    brick.inputs["Brick Width"].default_value = 0.38
    brick.inputs["Row Height"].default_value = 0.26
    brick.inputs["Color1"].default_value = (0.068, 0.070, 0.074, 1.0)
    brick.inputs["Color2"].default_value = (0.125, 0.120, 0.112, 1.0)
    brick.inputs["Mortar"].default_value = (0.024, 0.025, 0.026, 1.0)
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["slate_roof"] = m

    # 4. Weathered Dark Bronze-Brown Copper (bay roofs, gutters, downspouts, flashing)
    m, nt, bsdf, _ = _new_mat("SHLY_Copper_Dark")
    _add_noise_var(nt, bsdf, (0.10, 0.075, 0.058), (0.17, 0.125, 0.095), scale=3.5, rough=0.42, bump_str=0.06)
    bsdf.inputs["Metallic"].default_value = 0.78
    mats["copper_dark"] = m

    # 5. Oxidized Verdigris Green Copper (SW wing roof cupola & gothic entry wall lantern)
    m, nt, bsdf, _ = _new_mat("SHLY_Copper_Verdigris")
    _add_noise_var(nt, bsdf, (0.14, 0.34, 0.29), (0.24, 0.46, 0.39), scale=6.0, rough=0.52, bump_str=0.08)
    bsdf.inputs["Metallic"].default_value = 0.55
    mats["verdigris"] = m

    # 6. Dark Bronze Casement Window Frame & Wrought Iron Handrails
    m, nt, bsdf, _ = _new_mat("SHLY_Bronze_Frame")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.038, 0.034, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["bronze"] = m

    # 7. Thin-Sheet Non-TIR Architectural Window Glass (ZERO TIR!)
    m, nt, bsdf, out = _new_mat("SHLY_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.86, 0.91, 0.95, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.90, 0.94, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = m

    # 8. Quarter-Sawn Tudor Dark Oak (rich deep walnut-oak wainscot, colonnade, beams)
    m, nt, bsdf, _ = _new_mat("SHLY_QuarterSawn_Oak")
    _add_noise_var(nt, bsdf, (0.068, 0.032, 0.015), (0.135, 0.068, 0.032), scale=7.0, rough=0.46, bump_str=0.07)
    mats["oak_dark"] = m

    # 8b. Deep Espresso Tudor Entry Door Oak (matches sv_01 & sv_05 dark arched entry doors!)
    m, nt, bsdf, _ = _new_mat("SHLY_Entry_Door_Oak")
    _add_noise_var(nt, bsdf, (0.022, 0.010, 0.005), (0.048, 0.022, 0.011), scale=8.0, rough=0.52, bump_str=0.08)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    mats["door_oak"] = m

    # 9. Warm Honey Oak (dorm desks, beds, chairs, dressers, parlor floor)
    m, nt, bsdf, _ = _new_mat("SHLY_Oak_Warm")
    _add_noise_var(nt, bsdf, (0.34, 0.19, 0.085), (0.48, 0.29, 0.14), scale=8.0, rough=0.42, bump_str=0.05)
    mats["oak_warm"] = m

    # 10. Interior Warm Cream Plaster (low-glare matte)
    m, nt, bsdf, _ = _new_mat("SHLY_Plaster")
    _add_noise_var(nt, bsdf, (0.74, 0.69, 0.60), (0.82, 0.78, 0.69), scale=4.0, rough=0.88, bump_str=0.03)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    mats["plaster"] = m

    # 11. Interior Cleft Slate Floor Tile (A2SO4 colonnaded study hall)
    m, nt, bsdf, _ = _new_mat("SHLY_Slate_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 2.2
    brick.inputs["Mortar Size"].default_value = 0.014
    brick.inputs["Brick Width"].default_value = 0.50
    brick.inputs["Row Height"].default_value = 0.50
    brick.inputs["Color1"].default_value = (0.095, 0.105, 0.115, 1.0)
    brick.inputs["Color2"].default_value = (0.145, 0.150, 0.155, 1.0)
    brick.inputs["Mortar"].default_value = (0.22, 0.22, 0.22, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.48
    mats["slate_floor"] = m

    # 12. Residential Corridor & Dorm Carpet (warm taupe-oatmeal)
    m, nt, bsdf, _ = _new_mat("SHLY_Carpet")
    _add_noise_var(nt, bsdf, (0.28, 0.24, 0.20), (0.36, 0.31, 0.26), scale=28.0, rough=0.95, bump_str=0.10, bump_scale=60.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["carpet"] = m

    # 13. Rich Oxblood Leather / Velvet Upholstery (matte calibrated for AgX)
    m, nt, bsdf, _ = _new_mat("SHLY_Leather_Oxblood")
    _add_noise_var(nt, bsdf, (0.065, 0.010, 0.010), (0.11, 0.018, 0.016), scale=12.0, rough=0.68, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    mats["oxblood"] = m

    # 14. Deep Forest Green Velvet / Study Chairs & Banker Shades
    m, nt, bsdf, _ = _new_mat("SHLY_Fabric_Green")
    _add_noise_var(nt, bsdf, (0.012, 0.058, 0.028), (0.022, 0.088, 0.042), scale=16.0, rough=0.92, bump_str=0.06)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["green_fabric"] = m

    # 15. Purdue Old Gold & Navy Bed Linens / Bedding
    m, nt, bsdf, _ = _new_mat("SHLY_Linen_Cream")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.83, 0.77, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05
    mats["linen"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Duvet_Navy")
    _add_noise_var(nt, bsdf, (0.025, 0.042, 0.095), (0.042, 0.065, 0.135), scale=16.0, rough=0.93, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["duvet_navy"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Duvet_Burgundy")
    _add_noise_var(nt, bsdf, (0.12, 0.018, 0.026), (0.18, 0.032, 0.042), scale=16.0, rough=0.93, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["duvet_burgundy"] = m

    # 16. Brushed Brass (chandeliers, sconces, banker lamps, hardware)
    m, nt, bsdf, _ = _new_mat("SHLY_Brass")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.56, 0.22, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.26
    mats["brass"] = m

    # 17. Brushed Stainless Steel & Chrome (washers, bathroom fixtures)
    m, nt, bsdf, _ = _new_mat("SHLY_Chrome")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.80, 0.82, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["chrome"] = m

    # 18. Bathroom Ceramic Tile & Porcelain & Mirror
    m, nt, bsdf, _ = _new_mat("SHLY_Bath_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.5
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Brick Width"].default_value = 0.45
    brick.inputs["Row Height"].default_value = 0.25
    brick.inputs["Color1"].default_value = (0.82, 0.80, 0.75, 1.0)
    brick.inputs["Color2"].default_value = (0.78, 0.76, 0.71, 1.0)
    brick.inputs["Mortar"].default_value = (0.55, 0.54, 0.50, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.25
    mats["bath_tile"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Porcelain")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.89, 0.87, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    mats["porcelain"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Mirror")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.95, 0.96, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.02
    mats["mirror"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Washer_Porthole")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.05, 0.06, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.08
    mats["washer_porthole"] = m

    # 19. Warm Lamp Shade / Hearth Ember Glow (accent only; room lighting is native AREA lights)
    m, nt, bsdf, _ = _new_mat("SHLY_Lamp_Shade")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.86, 0.68, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.60
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.82, 0.52, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.6
    mats["lamp_shade"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Hearth_Glow")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.36, 0.06, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 6.5
    mats["hearth_glow"] = m

    # 20. Site Concrete Walkways, Mulch & Boxwood Shrubs
    m, nt, bsdf, _ = _new_mat("SHLY_Concrete")
    _add_noise_var(nt, bsdf, (0.50, 0.48, 0.44), (0.62, 0.60, 0.55), scale=3.0, rough=0.88, bump_str=0.08)
    mats["concrete"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Mulch")
    _add_noise_var(nt, bsdf, (0.055, 0.036, 0.022), (0.095, 0.062, 0.038), scale=18.0, rough=0.95, bump_str=0.22)
    mats["mulch"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Foliage")
    _add_noise_var(nt, bsdf, (0.012, 0.038, 0.009), (0.032, 0.080, 0.020), scale=18.0, rough=0.90, bump_str=0.42, bump_scale=48.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["foliage"] = m

    # 21. Image-Mapped Materials (Packed RGBA)
    def _img_mat(mname, img_key, rough=0.55, metal=0.0):
        m, nt, bsdf, _ = _new_mat(mname)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = imgs[img_key]
        tex.extension = 'CLIP' if "Mosaic" not in img_key else 'REPEAT'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs and rough > 0.7:
            bsdf.inputs["Specular IOR Level"].default_value = 0.08
        return m

    mats["plaque_tex"] = _img_mat("SHLY_Plaque_Mat", "SHLY_Plaque_Tex", rough=0.32, metal=0.65)
    mats["lion_tex"] = _img_mat("SHLY_LionShield_Mat", "SHLY_LionShield_Tex", rough=0.78, metal=0.0)
    mats["mosaic_tex"] = _img_mat("SHLY_Mosaic_Mat", "SHLY_Mosaic_Tex", rough=0.38, metal=0.0)
    mats["rug_tex"] = _img_mat("SHLY_Rug_Mat", "SHLY_Rug_Tex", rough=0.94, metal=0.0)
    mats["art_tex"] = _img_mat("SHLY_Art_Mat", "SHLY_Art_Tex", rough=0.45, metal=0.0)
    mats["tunnel_sign_tex"] = _img_mat("SHLY_TunnelSign_Mat", "SHLY_TunnelSign_Tex", rough=0.42, metal=0.1)

    return mats


# =============================================================================
# CLEAN BMESH BUILDER BUCKET (ZERO-SAT COPLANAR-SAFE PRIMITIVES)
# =============================================================================
class MeshBucket:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_index = {}

    def mat_idx(self, mat):
        if mat.name not in self.mat_index:
            self.mat_index[mat.name] = len(self.mat_list)
            self.mat_list.append(mat)
        return self.mat_index[mat.name]

    def add_face(self, pts, mat, uvs=None):
        verts = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self.mat_idx(mat)
        f.normal_update()
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            # True world-scale horizontal/vertical (or roof-slope) UV projection so TexBrick & Slate ALWAYS run horizontally!
            n = f.normal
            az = abs(n.z)
            if az > 0.92:
                for loop in f.loops:
                    co = loop.vert.co
                    loop[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
            else:
                horiz = Vector((-n.y, n.x, 0.0))
                if horiz.length > 1e-5:
                    horiz.normalize()
                else:
                    horiz = Vector((1.0, 0.0, 0.0))
                # Up-slope tangent (works seamlessly for BOTH vertical walls AND 46-deg slate roof slopes!)
                up_tan = horiz.cross(n).normalized()
                if up_tan.z < 0:
                    up_tan = -up_tan
                for loop in f.loops:
                    co = loop.vert.co
                    loop[self.uv_layer].uv = (co.dot(horiz) * 0.5, co.dot(up_tan) * 0.5)
        return f

    def add_quad(self, p0, p1, p2, p3, mat, uvs=None):
        return self.add_face([p0, p1, p2, p3], mat, uvs)

    def add_box_frame(self, to_w, x0, x1, y0, y1, z0, z1, mat, skip_faces=()):
        """Axis-aligned box in any frame transformed by `to_w(x, y, z)`."""
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        p000 = to_w(x0, y0, z0); p100 = to_w(x1, y0, z0)
        p110 = to_w(x1, y1, z0); p010 = to_w(x0, y1, z0)
        p001 = to_w(x0, y0, z1); p101 = to_w(x1, y0, z1)
        p111 = to_w(x1, y1, z1); p011 = to_w(x0, y1, z1)
        faces = {
            '-z': [p000, p010, p110, p100],
            '+z': [p001, p101, p111, p011],
            '-y': [p000, p100, p101, p001],
            '+y': [p110, p010, p011, p111],
            '-x': [p010, p000, p001, p011],
            '+x': [p100, p110, p111, p101],
        }
        # Ensure outward winding even if to_w is mirrored (e.g. West wing side=-1!)
        vx = (p100 - p000)
        vy = (p010 - p000)
        vz = (p001 - p000)
        flip = vx.cross(vy).dot(vz) < 0
        for key, pts in faces.items():
            if key in skip_faces:
                continue
            self.add_face(list(reversed(pts)) if flip else pts, mat)

    def add_prism(self, poly_xy_to_w, z0, z1, mat, cap_bot=True, cap_top=True):
        """Extrude 2D polygon [(x,y), ...] from z0 to z1 using `poly_xy_to_w(x, y, z)`."""
        n = len(poly_xy_to_w[0])
        pts2 = poly_xy_to_w[0]
        fn = poly_xy_to_w[1]
        # Compute signed area in world XY to guarantee outward winding
        w2 = [fn(x, y, z0) for x, y in pts2]
        area2 = sum((w2[i].x * w2[(i + 1) % n].y - w2[(i + 1) % n].x * w2[i].y) for i in range(n))
        if area2 < 0:
            pts2 = list(reversed(pts2))
        bot = [fn(x, y, z0) for x, y in pts2]
        top = [fn(x, y, z1) for x, y in pts2]
        if cap_bot:
            self.add_face(list(reversed(bot)), mat)
        if cap_top:
            self.add_face(top, mat)
        for i in range(n):
            j = (i + 1) % n
            self.add_face([bot[i], bot[j], top[j], top[i]], mat)

    def add_cylinder(self, center, radius, z0, z1, segs, mat):
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            dx, dy = radius * math.cos(a), radius * math.sin(a)
            bot.append(Vector((center.x + dx, center.y + dy, z0)))
            top.append(Vector((center.x + dx, center.y + dy, z1)))
        self.add_face(list(reversed(bot)), mat)
        self.add_face(top, mat)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face([bot[i], bot[j], top[j], top[i]], mat)

    def add_dome(self, center, rx, ry, z0, rz, segs, rings, mat):
        # Hemisphere / cupola dome
        ring_pts = []
        for r in range(rings):
            phi = 0.5 * math.pi * r / rings
            cr, sr = math.cos(phi), math.sin(phi)
            pts = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                pts.append(Vector((center.x + rx * cr * math.cos(a),
                                   center.y + ry * cr * math.sin(a),
                                   z0 + rz * sr)))
            ring_pts.append(pts)
        apex = Vector((center.x, center.y, z0 + rz))
        self.add_face(list(reversed(ring_pts[0])), mat)
        for r in range(rings - 1):
            for i in range(segs):
                j = (i + 1) % segs
                self.add_face([ring_pts[r][i], ring_pts[r][j],
                               ring_pts[r + 1][j], ring_pts[r + 1][i]], mat)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face([ring_pts[-1][i], ring_pts[-1][j], apex], mat)

    def add_shrub_cluster(self, center, rx, ry, z0, rz, mat, seed=0):
        """Smooth organic ruffled evergreen boxwood shrub (non-collapsed bottom hemisphere -> ZERO SAT!)."""
        sub_bm = bmesh.new()
        bmesh.ops.create_icosphere(sub_bm, subdivisions=3, radius=1.0)
        for v in sub_bm.verts:
            x, y, z = v.co.x, v.co.y, v.co.z
            ang = math.atan2(y, x)
            ruffle = (1.0 + 0.14 * math.sin(ang * 6.0 + seed * 1.7 + z * 5.0)
                      + 0.09 * math.cos(ang * 4.0 - z * 7.0 + seed)
                      + 0.05 * math.sin(ang * 9.0 + z * 8.0))
            # Compress lower hemisphere gently (never clamp flat -> zero self-coplanar triangles!)
            z_shaped = z * 0.35 if z < 0 else z
            v.co = Vector((
                center.x + x * rx * ruffle,
                center.y + y * ry * ruffle,
                z0 + (z_shaped + 0.35) * (rz / 1.35) * (0.94 + 0.07 * math.sin(ang * 5.0 + seed))
            ))
        mat_i = self.mat_idx(mat)
        for f in sub_bm.faces:
            pts = [v.co.copy() for v in f.verts]
            nf = self.add_face(pts, mat)
            if nf is not None:
                nf.material_index = mat_i
                nf.smooth = True
        sub_bm.free()

    def add_uv_panel(self, p0, p1, p2, p3, mat):
        self.add_face([p0, p1, p2, p3], mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    def to_object(self, coll, root):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.mat_list:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# =============================================================================
# ARCHITECTURAL WINDOW & WALL BAND ENGINE (ZERO-SAT, ZERO-BLOCKED GLAZING!)
# =============================================================================
def add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, to_w,
                     a0, a1, n_out, n_in, z0, z1, openings, mats,
                     wall_mat_key="brick", int_mat_key="plaster",
                     emit_interior=True, quoins=True, is_transom_bar=False):
    """
    Build a punched masonry wall in local frame `to_w(a, n, z)` where:
      - `a` runs along wall length `[a0, a1]`
      - `n` is outward normal direction: exterior face at `n_out`, interior face at `n_in`
        (handles both `n_out > n_in` and `n_out < n_in`!)
      - `openings`: list of dicts `{a0, a1, z0, z1, cols, transom_z, kind}`
        where `kind` in ('casement', 'transom', 'ribbon4', 'basement', 'narrow', 'door_arch', 'door_rect')
    Guarantees:
      - Exact non-overlapping exterior brick bands around every opening
      - Clean masonry reveals (`n_in .. n_out`) with zero coplanar overlap
      - Seamless edge-to-edge interior plaster bands (if emit_interior=True)
      - Recessed thin-sheet non-TIR glazing centered inside wall reveal (0% blocked!)
      - Crisp quoined Indiana limestone surrounds offset cleanly OUTSIDE `n_out` by >= 0.012m!
    """
    sgn = 1.0 if n_out > n_in else -1.0
    n_lo, n_hi = (n_in, n_out) if sgn > 0 else (n_out, n_in)
    n_mid = 0.5 * (n_out + n_in)
    wall_mat = mats[wall_mat_key]
    int_mat = mats[int_mat_key]

    # Collect sorted unique vertical Z breaks and horizontal A breaks
    ops = [op for op in openings if op["a1"] > a0 + 0.02 and op["a0"] < a1 - 0.02 and op["z1"] > z0 + 0.02 and op["z0"] < z1 - 0.02]
    z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, op["z0"])) for op in ops] + [max(z0, min(z1, op["z1"])) for op in ops]))

    # Emit non-overlapping exterior brick & interior plaster strips row by row
    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        if zb - za < 1e-3:
            continue
        row_ops = sorted([op for op in ops if op["z0"] <= za + 1e-4 and op["z1"] >= zb - 1e-4], key=lambda o: o["a0"])
        cursor = a0
        for op in row_ops:
            oa0 = max(a0, op["a0"])
            oa1 = min(a1, op["a1"])
            if oa0 > cursor + 1e-3:
                _emit_wall_quad(bm_ext, to_w, cursor, oa0, n_out, za, zb, sgn, wall_mat)
                if emit_interior:
                    _emit_wall_quad(bm_int, to_w, cursor, oa0, n_in, za, zb, -sgn, int_mat)
            cursor = max(cursor, oa1)
        if a1 > cursor + 1e-3:
            _emit_wall_quad(bm_ext, to_w, cursor, a1, n_out, za, zb, sgn, wall_mat)
            if emit_interior:
                _emit_wall_quad(bm_int, to_w, cursor, a1, n_in, za, zb, -sgn, int_mat)

    # Emit clean opening reveals, limestone surrounds, bronze casement frames, mullions, and non-TIR glass
    for op in ops:
        oa0, oa1 = max(a0, op["a0"]), min(a1, op["a1"])
        oz0, oz1 = max(z0, op["z0"]), min(z1, op["z1"])
        if oa1 - oa0 < 0.10 or oz1 - oz0 < 0.10:
            continue
        kind = op.get("kind", "casement")
        # 4 masonry reveal faces (jambs, sill, head) inset cleanly between n_lo and n_hi
        _emit_reveal_quads(bm_ext, to_w, oa0, oa1, n_lo, n_hi, oz0, oz1, mats["limestone"] if kind != "basement" else wall_mat)

        # Exterior Indiana Limestone Surround (offset outward from n_out + 0.014m -> ZERO SAT!)
        if quoins and kind not in ("door_arch",):
            _add_limestone_window_surround(bm_trim, to_w, oa0, oa1, n_out, sgn, oz0, oz1, mats["limestone"], kind)

        # Window frame + mullions + thin-sheet non-TIR glass (strictly inside reveal, offset 14mm from reveals)
        if kind not in ("door_arch", "door_rect", "open_arch"):
            cols = op.get("cols", 2)
            tz = op.get("transom_z", None)
            _add_casement_unit(bm_win, bm_trim, to_w, oa0, oa1, n_mid, sgn, oz0, oz1, cols, tz, mats, kind)


def _emit_wall_quad(bm, to_w, a0, a1, n_pos, z0, z1, normal_sgn, mat):
    p0 = to_w(a0, n_pos, z0)
    p1 = to_w(a1, n_pos, z0)
    p2 = to_w(a1, n_pos, z1)
    p3 = to_w(a0, n_pos, z1)
    # Check outward normal against to_w(a0, n_pos + normal_sgn, z0) - p0
    want = to_w(a0, n_pos + normal_sgn * 0.1, z0) - p0
    actual = (p1 - p0).cross(p3 - p0)
    if actual.dot(want) < 0:
        bm.add_face([p1, p0, p3, p2], mat)
    else:
        bm.add_face([p0, p1, p2, p3], mat)


def _emit_reveal_quads(bm, to_w, a0, a1, n_lo, n_hi, z0, z1, mat):
    # Inset reveal quads by 0.008m inside wall depth so never coplanar with ext/int skins
    nl, nh = n_lo + 0.006, n_hi - 0.006
    if nh <= nl + 0.01:
        nl, nh = n_lo, n_hi
    # Bottom sill reveal (+Z), Top head reveal (-Z), Left jamb (+a), Right jamb (-a)
    # Left jamb at a0, normal toward +a
    p0, p1, p2, p3 = to_w(a0, nl, z0), to_w(a0, nh, z0), to_w(a0, nh, z1), to_w(a0, nl, z1)
    want = to_w(a0 + 0.1, nl, z0) - p0
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).dot(want) >= 0 else [p1, p0, p3, p2], mat)
    # Right jamb at a1, normal toward -a
    p0, p1, p2, p3 = to_w(a1, nl, z0), to_w(a1, nh, z0), to_w(a1, nh, z1), to_w(a1, nl, z1)
    want = to_w(a1 - 0.1, nl, z0) - p0
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).dot(want) >= 0 else [p1, p0, p3, p2], mat)
    # Bottom sill at z0, normal +Z
    p0, p1, p2, p3 = to_w(a0, nl, z0), to_w(a1, nl, z0), to_w(a1, nh, z0), to_w(a0, nh, z0)
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).z >= 0 else [p1, p0, p3, p2], mat)
    # Top head at z1, normal -Z
    p0, p1, p2, p3 = to_w(a0, nl, z1), to_w(a1, nl, z1), to_w(a1, nh, z1), to_w(a0, nh, z1)
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).z <= 0 else [p1, p0, p3, p2], mat)


def _add_limestone_window_surround(bm_trim, to_w, a0, a1, n_out, sgn, z0, z1, mat, kind):
    """Crisp Indiana limestone sill, lintel, and alternating quoined jamb blocks (offset >=12mm outside n_out)."""
    n0 = n_out + sgn * 0.012
    n_sill = n_out + sgn * 0.095
    n_trim = n_out + sgn * 0.055
    na, nb = (n0, n_sill) if sgn > 0 else (n_sill, n0)
    ta, tb = (n0, n_trim) if sgn > 0 else (n_trim, n0)

    # Projecting stone sill below opening (clear of jambs by 0.012m vertically)
    sill_h = 0.11 if kind != "basement" else 0.08
    bm_trim.add_box_frame(to_w, a0 - 0.14, a1 + 0.14, na, nb, z0 - sill_h, z0 - 0.010, mat)

    # Flat stone lintel above opening (clear of jambs by 0.012m)
    lint_h = 0.15 if kind != "basement" else 0.10
    bm_trim.add_box_frame(to_w, a0 - 0.15, a1 + 0.15, ta, tb, z1 + 0.010, z1 + lint_h, mat)

    if kind == "basement":
        # Simple narrow stone jambs
        bm_trim.add_box_frame(to_w, a0 - 0.10, a0 - 0.010, ta, tb, z0 + 0.006, z1 - 0.006, mat)
        bm_trim.add_box_frame(to_w, a1 + 0.010, a1 + 0.10, ta, tb, z0 + 0.006, z1 - 0.006, mat)
        return

    # Alternating Tudor limestone quoins up left & right jambs (strictly non-touching vertical courses!)
    n_courses = max(3, int(round((z1 - z0) / 0.34)))
    dz = (z1 - z0 - 0.020) / n_courses
    for i in range(n_courses):
        cza = z0 + 0.010 + i * dz + 0.008
        czb = z0 + 0.010 + (i + 1) * dz - 0.008
        qw = 0.21 if (i % 2 == 0) else 0.12
        bm_trim.add_box_frame(to_w, a0 - qw, a0 - 0.010, ta, tb, cza, czb, mat)
        bm_trim.add_box_frame(to_w, a1 + 0.010, a1 + qw, ta, tb, cza, czb, mat)


def _add_casement_unit(bm_win, bm_trim, to_w, a0, a1, n_mid, sgn, z0, z1, cols, transom_z, mats, kind):
    """Dark bronze Tudor casement perimeter frame, stone mullions, muntins, and thin-sheet non-TIR glass."""
    fr = 0.048
    gap = 0.012
    # Frame sits inside opening inset by gap from reveals
    fa0, fa1 = a0 + gap, a1 - gap
    fz0, fz1 = z0 + gap, z1 - gap
    fn0, fn1 = n_mid - 0.032, n_mid + 0.032
    bronze = mats["bronze"]
    stone = mats["limestone"]
    glass = mats["glass"]

    # Outer bronze rails (top & bottom strictly between left & right stiles -> ZERO SAT!)
    bm_win.add_box_frame(to_w, fa0, fa0 + fr, fn0, fn1, fz0, fz1, bronze)
    bm_win.add_box_frame(to_w, fa1 - fr, fa1, fn0, fn1, fz0, fz1, bronze)
    bm_win.add_box_frame(to_w, fa0 + fr + 0.008, fa1 - fr - 0.008, fn0, fn1, fz0, fz0 + fr, bronze)
    bm_win.add_box_frame(to_w, fa0 + fr + 0.008, fa1 - fr - 0.008, fn0, fn1, fz1 - fr, fz1, bronze)

    ia0, ia1 = fa0 + fr + 0.008, fa1 - fr - 0.008
    iz0, iz1 = fz0 + fr + 0.008, fz1 - fr - 0.008
    if ia1 <= ia0 + 0.08 or iz1 <= iz0 + 0.08:
        return

    # Vertical stone/bronze mullions dividing into `cols` lights
    mw = 0.095 if (cols >= 2 and kind in ("transom", "ribbon4", "casement")) else 0.042
    mull_mat = stone if (cols >= 2 and kind in ("transom", "ribbon4", "casement")) else bronze
    mull_n0, mull_n1 = (n_mid - 0.055, n_mid + 0.055) if mull_mat == stone else (fn0 + 0.006, fn1 - 0.006)
    cell_w = (ia1 - ia0 - (cols - 1) * mw) / cols
    a_ranges = []
    for c in range(cols):
        ca0 = ia0 + c * (cell_w + mw)
        ca1 = ca0 + cell_w
        a_ranges.append((ca0 + 0.008, ca1 - 0.008))
        if c < cols - 1:
            bm_trim.add_box_frame(to_w, ca1, ca1 + mw, mull_n0, mull_n1, iz0, iz1, mull_mat)

    # Horizontal transom bar (for tall F01 study/dining windows!)
    z_ranges = []
    if transom_z is not None and iz0 + 0.25 < transom_z < iz1 - 0.20:
        th = 0.085
        # Split horizontal transom strictly between vertical mullions -> ZERO SAT!
        for ca0, ca1 in a_ranges:
            bm_trim.add_box_frame(to_w, ca0, ca1, mull_n0, mull_n1, transom_z - th * 0.5, transom_z + th * 0.5, stone)
        z_ranges.append((iz0 + 0.008, transom_z - th * 0.5 - 0.008))
        z_ranges.append((transom_z + th * 0.5 + 0.008, iz1 - 0.008))
    else:
        z_ranges.append((iz0 + 0.008, iz1 - 0.008))

    # Single thin-sheet non-TIR glass quad per pane (centered at n_mid, facing outward)
    for ca0, ca1 in a_ranges:
        for cz0, cz1 in z_ranges:
            if ca1 > ca0 + 0.04 and cz1 > cz0 + 0.04:
                _emit_wall_quad(bm_win, to_w, ca0, ca1, n_mid, cz0, cz1, sgn, glass)
                # Twin leaded Tudor muntin bars at 34% & 66% height (keeps pane center 100% open & unobstructed!)
                if cz1 - cz0 > 0.85:
                    for frac in (0.34, 0.66):
                        zm = cz0 + frac * (cz1 - cz0)
                        bm_win.add_box_frame(to_w, ca0 + 0.008, ca1 - 0.008,
                                             n_mid + sgn * 0.012, n_mid + sgn * 0.024,
                                             zm - 0.011, zm + 0.011, bronze)


# =============================================================================
# EXTERIOR ARCHITECTURAL SPECIALTIES (GABLES, ORIELS, BAYS, CHIMNEYS, ROOF)
# =============================================================================
def add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, to_w,
                   a0, a1, n_out, n_in, z_base, z_peak, mats,
                   coping=True, finial=True, crow_stepped=False,
                   gable_windows=(), roof_back_n=None):
    """Build a crisp brick gable triangle (optionally punched with F03/F04 windows),
    Indiana limestone parapet coping (+ optional crow-steps & stone finial), and
    intersecting pitched slate cross-gable roof returning back to `roof_back_n`."""
    sgn = 1.0 if n_out > n_in else -1.0
    n_lo, n_hi = (n_in, n_out) if sgn > 0 else (n_out, n_in)
    ac = 0.5 * (a0 + a1)
    half_w = 0.5 * (a1 - a0)
    h = z_peak - z_base
    if half_w < 0.2 or h < 0.2:
        return

    # If gable has a rectangular window band below z_mid, split cleanly into
    # punched lower rectangle + solid upper triangle so ZERO glazing is ever blocked!
    if gable_windows:
        z_split = max(op["z1"] for op in gable_windows) + 0.16
        # Compute narrower width at z_split along gable slope
        frac = max(0.0, min(0.88, (z_split - z_base) / h))
        # Build tapered trapezoid slices cleanly around windows using horizontal bands
        # Safe: every window sits strictly inside the trapezoid!
        z_cur = z_base
        win_sorted = sorted(gable_windows, key=lambda o: o["z0"])
        for op in win_sorted:
            # Lower trapezoid from z_cur to op["z0"]
            if op["z0"] > z_cur + 0.02:
                _emit_gable_trapezoid(bm_ext, bm_int, to_w, a0, a1, n_out, n_in, z_base, z_peak, z_cur, op["z0"], mats)
            # Window row from op["z0"] to op["z1"]: left trapezoid, right trapezoid, window reveal + unit
            f0 = (op["z0"] - z_base) / h
            f1 = (op["z1"] - z_base) / h
            la0 = a0 + half_w * f0; la1 = a0 + half_w * f1
            ra0 = a1 - half_w * f0; ra1 = a1 - half_w * f1
            oa0, oa1 = max(la1 + 0.08, op["a0"]), min(ra1 - 0.08, op["a1"])
            # Left cheek quad (out + in)
            _emit_quad_pts(bm_ext, to_w, [(la0, n_out, op["z0"]), (oa0, n_out, op["z0"]), (oa0, n_out, op["z1"]), (la1, n_out, op["z1"])], sgn, mats["brick"])
            _emit_quad_pts(bm_int, to_w, [(la0, n_in, op["z0"]), (oa0, n_in, op["z0"]), (oa0, n_in, op["z1"]), (la1, n_in, op["z1"])], -sgn, mats["plaster"])
            # Right cheek quad (out + in)
            _emit_quad_pts(bm_ext, to_w, [(oa1, n_out, op["z0"]), (ra0, n_out, op["z0"]), (ra1, n_out, op["z1"]), (oa1, n_out, op["z1"])], sgn, mats["brick"])
            _emit_quad_pts(bm_int, to_w, [(oa1, n_in, op["z0"]), (ra0, n_in, op["z0"]), (ra1, n_in, op["z1"]), (oa1, n_in, op["z1"])], -sgn, mats["plaster"])
            # Reveal + stone surround + casement glazing
            _emit_reveal_quads(bm_ext, to_w, oa0, oa1, n_lo, n_hi, op["z0"], op["z1"], mats["limestone"])
            _add_limestone_window_surround(bm_trim, to_w, oa0, oa1, n_out, sgn, op["z0"], op["z1"], mats["limestone"], op.get("kind", "casement"))
            _add_casement_unit(bm_win, bm_trim, to_w, oa0, oa1, 0.5 * (n_out + n_in), sgn, op["z0"], op["z1"], op.get("cols", 2), None, mats, op.get("kind", "casement"))
            z_cur = op["z1"]
        # Upper triangle above highest window
        f_top = (z_cur - z_base) / h
        ta0 = a0 + half_w * f_top
        ta1 = a1 - half_w * f_top
        _emit_tri(bm_ext, to_w, (ta0, n_out, z_cur), (ta1, n_out, z_cur), (ac, n_out, z_peak), sgn, mats["brick"])
        _emit_tri(bm_int, to_w, (ta0, n_in, z_cur), (ta1, n_in, z_cur), (ac, n_in, z_peak), -sgn, mats["plaster"])
    else:
        _emit_tri(bm_ext, to_w, (a0, n_out, z_base), (a1, n_out, z_base), (ac, n_out, z_peak), sgn, mats["brick"])
        _emit_tri(bm_int, to_w, (a0, n_in, z_base), (a1, n_in, z_base), (ac, n_in, z_peak), -sgn, mats["plaster"])

    # Indiana limestone parapet coping or crow-steps along gable rake
    if crow_stepped:
        steps = 5
        for side_s in (-1, 1):
            for st_i in range(steps):
                t0 = st_i / steps
                t1 = (st_i + 1) / steps
                sa = ac + side_s * half_w * (1.0 - t1)
                sb = ac + side_s * half_w * (1.0 - t0)
                if sa > sb:
                    sa, sb = sb, sa
                # Keep left & right top steps 0.18m clear of apex finial block (ZERO SAT!)
                if st_i == steps - 1:
                    if side_s < 0:
                        sb = min(sb, ac - 0.20)
                    else:
                        sa = max(sa, ac + 0.20)
                sz0 = z_base + h * t0
                sz1 = z_base + h * t1 + 0.16
                if sb > sa + 0.06:
                    bm_ext.add_box_frame(to_w, sa + 0.02, sb - 0.02, n_lo + 0.02, n_hi - 0.02, sz0 + 0.02, sz1 - 0.15, mats["brick"])
                    bm_trim.add_box_frame(to_w, sa + 0.015, sb - 0.015, n_lo - 0.04, n_hi + 0.06, sz1 - 0.13, sz1 + 0.03, mats["limestone"])
    elif coping:
        cn0, cn1 = n_lo - 0.05, n_hi + 0.065
        for side_s in (-1, 1):
            ax = a0 if side_s < 0 else a1
            _add_raked_coping(bm_trim, to_w, ax, z_base, ac, z_peak, cn0, cn1, 0.22, mats["limestone"])
        # Kneeler blocks kept >= 10cm clear of ceiling slab below
        bm_trim.add_box_frame(to_w, a0 - 0.16, a0 + 0.18, cn0 - 0.01, cn1 + 0.01, z_base - 0.08, z_base + 0.10, mats["limestone"])
        bm_trim.add_box_frame(to_w, a1 - 0.18, a1 + 0.16, cn0 - 0.01, cn1 + 0.01, z_base - 0.08, z_base + 0.10, mats["limestone"])

    if finial:
        # Classic Tudor Indiana limestone ball/acorn apex finial (12mm vertical gaps -> ZERO SAT!)
        c_top = to_w(ac, 0.5 * (n_lo + n_hi), z_peak + 0.05)
        bm_trim.add_box_frame(to_w, ac - 0.16, ac + 0.16, n_lo - 0.03, n_hi + 0.04, z_peak + 0.05, z_peak + 0.28, mats["limestone"])
        bm_trim.add_cylinder(c_top, 0.11, z_peak + 0.292, z_peak + 0.44, 10, mats["limestone"])
        bm_trim.add_dome(c_top, 0.14, 0.14, z_peak + 0.452, 0.22, 10, 5, mats["limestone"])

    # Intersecting pitched slate cross-gable roof behind the parapet gable
    if roof_back_n is not None:
        nb_start = n_in - sgn * 0.032
        nb_end = roof_back_n
        # Two crisp slate roof planes (left & right slopes, trimmed 14mm at ridge so zero coplanar rim!)
        z_r_peak = z_peak - 0.24
        z_r_eave = z_base - 0.04
        for side_s in (-1, 1):
            ae = a0 + 0.016 if side_s < 0 else a1 - 0.016
            ac_s = ac - 0.014 if side_s < 0 else ac + 0.014
            p0 = to_w(ae, nb_start, z_r_eave)
            p1 = to_w(ae, nb_end, z_r_eave)
            p2 = to_w(ac_s, nb_end, z_r_peak)
            p3 = to_w(ac_s, nb_start, z_r_peak)
            _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, 0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Copper ridge cap offset cleanly above roof plane
        r0 = to_w(ac, nb_start - sgn * 0.02, z_r_peak + 0.028)
        r1 = to_w(ac, nb_end + sgn * 0.02, z_r_peak + 0.028)
        _add_ridge_cap(bm_roof, r0, r1, 0.10, 0.08, mats["copper_dark"])


def _emit_gable_trapezoid(bm_ext, bm_int, to_w, a0, a1, n_out, n_in, z_base, z_peak, za, zb, mats):
    sgn = 1.0 if n_out > n_in else -1.0
    hw = 0.5 * (a1 - a0)
    h = z_peak - z_base
    f0, f1 = (za - z_base) / h, (zb - z_base) / h
    la0, ra0 = a0 + hw * f0, a1 - hw * f0
    la1, ra1 = a0 + hw * f1, a1 - hw * f1
    _emit_quad_pts(bm_ext, to_w, [(la0, n_out, za), (ra0, n_out, za), (ra1, n_out, zb), (la1, n_out, zb)], sgn, mats["brick"])
    _emit_quad_pts(bm_int, to_w, [(la0, n_in, za), (ra0, n_in, za), (ra1, n_in, zb), (la1, n_in, zb)], -sgn, mats["plaster"])


def _emit_quad_pts(bm, to_w, lpts, normal_sgn, mat):
    wpts = [to_w(*p) for p in lpts]
    want = to_w(lpts[0][0], lpts[0][1] + normal_sgn * 0.1, lpts[0][2]) - wpts[0]
    if (wpts[1] - wpts[0]).cross(wpts[3] - wpts[0]).dot(want) < 0:
        wpts = list(reversed(wpts))
    bm.add_face(wpts, mat)


def _emit_tri(bm, to_w, lp0, lp1, lp2, normal_sgn, mat):
    w0, w1, w2 = to_w(*lp0), to_w(*lp1), to_w(*lp2)
    want = to_w(lp0[0], lp0[1] + normal_sgn * 0.1, lp0[2]) - w0
    if (w1 - w0).cross(w2 - w0).dot(want) < 0:
        bm.add_face([w0, w2, w1], mat)
    else:
        bm.add_face([w0, w1, w2], mat)


def _add_raked_coping(bm_trim, to_w, a_eave, z_eave, a_apex, z_apex, n0, n1, thick, mat):
    # Offset slab strictly along rake from eave+0.02 to apex-0.02
    da = a_apex - a_eave
    dz = z_apex - z_eave
    L = math.hypot(da, dz)
    if L < 0.05:
        return
    # Outward-up perpendicular in (a, z)
    na = -dz / L
    nz = da / L
    if nz < 0:
        na, nz = -na, -nz
    # Trim slightly at ends so left/right coping meet cleanly below finial without overlap
    e0 = 0.04 / L
    e1 = 1.0 - 0.14 / L
    aa, za = a_eave + da * e0, z_eave + dz * e0
    ab, zb = a_eave + da * e1, z_eave + dz * e1
    q0 = (aa, za); q1 = (ab, zb)
    q2 = (ab + na * thick, zb + nz * thick); q3 = (aa + na * thick, za + nz * thick)
    pts_a = [to_w(q[0], n0, q[1]) for q in (q0, q1, q2, q3)]
    pts_b = [to_w(q[0], n1, q[1]) for q in (q0, q1, q2, q3)]
    bm_trim.add_face(pts_a, mat)
    bm_trim.add_face(list(reversed(pts_b)), mat)
    for i in range(4):
        j = (i + 1) % 4
        bm_trim.add_face([pts_a[i], pts_a[j], pts_b[j], pts_b[i]], mat)


def _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, thick, top_mat, bot_mat, skip_rim=False):
    n = (p1 - p0).cross(p3 - p0)
    if n.length < 1e-6:
        return
    n.normalize()
    if n.z < 0:
        p0, p1, p2, p3 = p3, p2, p1, p0
        n = -n
    off = -n * thick
    b0, b1, b2, b3 = p0 + off, p1 + off, p2 + off, p3 + off
    bm_roof.add_face([p0, p1, p2, p3], top_mat)
    bm_roof.add_face([b3, b2, b1, b0], bot_mat)
    if not skip_rim:
        for a, b, c, d in [(p0, p1, b1, b0), (p2, p3, b3, b2)]:
            bm_roof.add_face([a, b, c, d], top_mat)


def _add_ridge_cap(bm, p0, p1, half_w, height, mat):
    d = p1 - p0
    L = d.length
    if L < 0.05:
        return
    u = d / L
    side = Vector((-u.y, u.x, 0.0))
    if side.length < 1e-5:
        return
    side.normalize()
    up = Vector((0, 0, 1))
    # Triangular tent cap
    a0, a1 = p0 - side * half_w, p0 + side * half_w
    a2 = p0 + up * height
    b0, b1 = p1 - side * half_w, p1 + side * half_w
    b2 = p1 + up * height
    bm.add_face([a0, b0, b2, a2], mat)
    bm.add_face([a1, a2, b2, b1], mat)
    bm.add_face([a0, a2, a1], mat)
    bm.add_face([b0, b1, b2], mat)


def add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, to_w,
                         s_center, t_wall, s_front_half, s_total_half, t_proj,
                         z_base, z_top, mats):
    """Build a 1-story 3-sided Indiana limestone polygonal bay window with quoined plinth,
    3 tall transomed dark-bronze windows, molded limestone cornice, and faceted weathered
    standing-seam copper hipped cap roof (matching sv_02, sv_05, sv_09)."""
    # 4 vertices of the projecting bay outer skin in (s, t)
    p0 = (s_center - s_total_half, t_wall)
    p1 = (s_center - s_front_half, t_wall + t_proj)
    p2 = (s_center + s_front_half, t_wall + t_proj)
    p3 = (s_center + s_total_half, t_wall)
    thick = 0.28

    # Inner polygon points (inset cleanly inside bay walls, zero overlap with main slab!)
    ip0 = (s_center - s_total_half + thick + 0.03, t_wall + 0.03)
    ip1 = (s_center - s_front_half + thick * 0.45 + 0.02, t_wall + t_proj - thick - 0.02)
    ip2 = (s_center + s_front_half - thick * 0.45 - 0.02, t_wall + t_proj - thick - 0.02)
    ip3 = (s_center + s_total_half - thick - 0.03, t_wall + 0.03)

    # Bay floor slab (interior oak/slate at Z_F1) & ceiling soffit at z_top - 0.14
    bm_int.add_prism(([ip0, ip1, ip2, ip3], to_w), Z_F1 - 0.12, Z_F1, mats["slate_floor"])
    bm_int.add_prism(([ip0, ip1, ip2, ip3], to_w), z_top - 0.14, z_top - 0.02, mats["plaster"])

    # Build each of the 3 outer bay facets with plinth + tall transomed window + limestone corner quoins
    facets = [(p0, p1, ip0, ip1, 1), (p1, p2, ip1, ip2, 2), (p2, p3, ip2, ip3, 1)]
    for (fa, fb, ia, ib, cols) in facets:
        ds, dt = fb[0] - fa[0], fb[1] - fa[1]
        L = math.hypot(ds, dt)
        ux, uy = ds / L, dt / L
        # Outward normal (+t side)
        nx, ny = -uy, ux
        if ny < 0 and abs(nx) < 0.99:
            nx, ny = -nx, -ny
        if (fa == p0 and nx > 0) or (fa == p2 and nx < 0):
            nx, ny = -nx, -ny

        def _ftw(a, n, z, _fa=fa, _ux=ux, _uy=uy, _nx=nx, _ny=ny):
            return to_w(_fa[0] + a * _ux + n * _nx, _fa[1] + a * _uy + n * _ny, z)

        margin = 0.22 if cols == 2 else 0.24
        ops = [{
            "a0": margin, "a1": L - margin,
            "z0": Z_WT + 0.16, "z1": z_top - 0.34,
            "cols": cols, "transom_z": z_top - 1.02, "kind": "transom"
        }]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _ftw,
                         0.0, L, 0.0, -thick, z_base, z_top, ops, mats,
                         wall_mat_key="limestone", int_mat_key="plaster",
                         emit_interior=True, quoins=False)
        # Limestone water-table belt course on bay face (trimmed inside corners -> ZERO SAT!)
        bm_trim.add_box_frame(_ftw, 0.06, L - 0.06, 0.012, 0.095, Z_WT - 0.12, Z_WT + 0.02, mats["limestone"])
        # Molded limestone cornice crowning bay
        bm_trim.add_box_frame(_ftw, 0.06, L - 0.06, 0.012, 0.16, z_top - 0.20, z_top, mats["limestone"])

    # Faceted weathered standing-seam copper hipped roof above limestone cornice
    apex = to_w(s_center, t_wall - 0.05, z_top + 0.92)
    eave_pts = [
        to_w(p0[0] - 0.10, p0[1], z_top + 0.015),
        to_w(p1[0] - 0.08, p1[1] + 0.12, z_top + 0.015),
        to_w(p2[0] + 0.08, p2[1] + 0.12, z_top + 0.015),
        to_w(p3[0] + 0.10, p3[1], z_top + 0.015),
    ]
    for i in range(3):
        bm_roof.add_face([eave_pts[i], eave_pts[i + 1], apex], mats["copper_dark"])
    # Standing-seam copper ribs along hips
    for ep in eave_pts[1:3]:
        _add_ridge_cap(bm_roof, ep, apex, 0.03, 0.035, mats["copper_dark"])


def add_north_oriel_and_portal(bm_ext, bm_trim, bm_win, bm_door, bm_int, mats):
    """Shealy Hall's signature North 3rd St. Plaza centerpiece (sv_01, sv_05):
    - Tudor-arched Indiana limestone portal with carved Lion-and-Shield overdoor relief
    - Deep arched dark oak entry door + limestone steps + black wrought-iron handrails
    - Hanging verdigris-copper Gothic wall lantern + bronze 'FRANCES M. SHEALY HALL 1937' plaque
    - Cantilevered 2-story 3-sided Indiana limestone oriel bay (F02 + F03) on stepped corbels
      with carved Gothic spandrel shield panels & crenellated stone parapet."""
    stone = mats["limestone"]
    bronze = mats["bronze"]
    oak = mats["door_oak"]

    # 1. Limestone steps & landing leading up from 3rd St Plaza (Z=0.00 -> Z_F1=1.22)
    # 7 crisp limestone risers from V=0.02 out to V=2.65
    n_steps = 6
    step_d = 0.34
    step_h = (Z_F1 - 0.02) / n_steps
    # Top landing at door threshold
    bm_trim.add_box_frame(uv_to_world, -1.75, 1.75, 0.02, 1.05, 0.0, Z_F1 - 0.02, stone)
    for i in range(n_steps):
        vy0 = 1.06 + i * step_d
        vy1 = vy0 + step_d - 0.008
        sz1 = (n_steps - 1 - i) * step_h + step_h * 0.85
        if sz1 > 0.04:
            bm_trim.add_box_frame(uv_to_world, -1.68, 1.68, vy0, vy1, 0.0, sz1, stone)
    # Stone cheek walls flanking steps
    for sx in (-1, 1):
        bm_trim.add_box_frame(uv_to_world, sx * 1.78 if sx > 0 else -2.08, sx * 2.08 if sx > 0 else -1.78,
                              0.02, 3.12, 0.0, 0.72, stone)
        # Black wrought-iron handrails (vertical balusters cleanly inset from stone cheek walls & landing!)
        rx = sx * 1.54
        for pi, py in enumerate([0.36, 0.98, 1.74, 2.46, 3.04]):
            pz0 = Z_F1 + 0.008 if py <= 1.05 else max(0.02, Z_F1 - 0.02 - ((py - 1.05) / (n_steps * step_d)) * Z_F1)
            bm_door.add_box_frame(uv_to_world, rx - 0.022, rx + 0.022, py - 0.022, py + 0.022, pz0, pz0 + 0.90, bronze)
        # Sloped handrail segment
        p_top = uv_to_world(rx, 0.34, Z_F1 + 0.92)
        p_mid = uv_to_world(rx, 0.98, Z_F1 + 0.92)
        p_bot = uv_to_world(rx, 3.06, 0.94)
        _add_ridge_cap(bm_door, p_top, p_mid, 0.028, 0.032, bronze)
        _add_ridge_cap(bm_door, p_mid, p_bot, 0.028, 0.032, bronze)

    # 2. Tudor-arched Indiana Limestone Portal Surround (jambs stop cleanly BELOW entablature!)
    bm_trim.add_box_frame(uv_to_world, -1.58, -1.04, 0.014, 0.28, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, 1.04, 1.58, 0.014, 0.28, Z_F1, 3.66, stone)
    # Carved limestone overdoor entablature housing the iconic Lion-and-Shield relief!
    bm_trim.add_box_frame(uv_to_world, -1.66, 1.66, 0.014, 0.32, 3.68, 4.56, stone)
    bm_trim.add_box_frame(uv_to_world, -1.78, 1.78, 0.014, 0.38, 4.58, 4.74, stone)  # Cornice shelf
    # Packed Lion-and-Shield carved relief panel (offset 14mm proud of V=0.32 -> ZERO SAT!)
    p0 = uv_to_world(-0.72, 0.334, 3.74)
    p1 = uv_to_world(0.72, 0.334, 3.74)
    p2 = uv_to_world(0.72, 0.334, 4.52)
    p3 = uv_to_world(-0.72, 0.334, 4.52)
    bm_trim.add_uv_panel(p1, p0, p3, p2, mats["lion_tex"])

    # Dark Tudor Oak Recessed Double Entry Door with sealed perimeter jambs & OPEN vision-lite cutouts!
    bm_door.add_box_frame(uv_to_world, -1.01, -0.95, -0.29, -0.15, Z_F1 + 0.01, 3.65, oak)
    bm_door.add_box_frame(uv_to_world, 0.95, 1.01, -0.29, -0.15, Z_F1 + 0.01, 3.65, oak)
    bm_door.add_box_frame(uv_to_world, -0.94, 0.94, -0.29, -0.15, 3.61, 3.65, oak)
    for sx in (-1, 1):
        d0, d1 = (-0.94, -0.015) if sx < 0 else (0.015, 0.94)
        cx = 0.5 * (d0 + d1)
        bm_door.add_box_frame(uv_to_world, d0, d1, -0.26, -0.18, Z_F1 + 0.02, 2.34, oak)
        bm_door.add_box_frame(uv_to_world, d0, d1, -0.26, -0.18, 3.24, 3.60, oak)
        bm_door.add_box_frame(uv_to_world, d0, cx - 0.17, -0.26, -0.18, 2.35, 3.23, oak)
        bm_door.add_box_frame(uv_to_world, cx + 0.17, d1, -0.26, -0.18, 2.35, 3.23, oak)
        _emit_wall_quad(bm_win, uv_to_world, cx - 0.16, cx + 0.16, -0.22, 2.36, 3.22, 1.0, mats["glass"])
        bm_door.add_box_frame(uv_to_world, sx * 0.08 - 0.015, sx * 0.08 + 0.015, -0.16, -0.10, 2.05, 2.32, mats["brass"])

    # Hanging Verdigris-Copper Gothic Wall Lantern (east/left of North doorway per sv_01!)
    bm_door.add_box_frame(uv_to_world, 1.88, 2.02, 0.016, 0.42, 3.39, 3.47, bronze)
    c_lan = uv_to_world(1.95, 0.34, 2.86)
    bm_door.add_cylinder(c_lan, 0.13, 2.86, 3.23, 6, mats["lamp_shade"])
    bm_door.add_dome(c_lan, 0.16, 0.16, 3.245, 0.14, 6, 3, mats["verdigris"])
    bm_door.add_cylinder(c_lan, 0.04, 2.74, 2.845, 6, mats["verdigris"])

    # Bronze Building Plaque "FRANCES M. SHEALY HALL / WINDSOR 1937" (west of doorway, offset 14mm)
    bm_trim.add_box_frame(uv_to_world, -2.54, -1.78, 0.014, 0.048, 2.66, 3.12, bronze)
    q0 = uv_to_world(-2.50, 0.062, 2.70)
    q1 = uv_to_world(-1.82, 0.062, 2.70)
    q2 = uv_to_world(-1.82, 0.062, 3.08)
    q3 = uv_to_world(-2.50, 0.062, 3.08)
    bm_trim.add_uv_panel(q1, q0, q3, q2, mats["plaque_tex"])

    # 3. Cantilevered 2-Story 3-Sided Indiana Limestone Oriel Bay (F02 & F03: Z = 4.78 .. 11.42)
    # Stepped corbelled limestone base (starts cleanly at V=0.028 -> ZERO SAT with wall/oriel!)
    corbel_tiers = [
        (4.78, 4.98, 1.62, 1.05, 0.45),
        (5.00, 5.22, 1.84, 1.18, 0.72),
        (5.24, 5.44, 2.08, 1.32, 0.98),
    ]
    for z0, z1, hw_base, hw_front, proj in corbel_tiers:
        poly = [(-hw_base, 0.028), (-hw_front, proj), (hw_front, proj), (hw_base, 0.028)]
        bm_trim.add_prism((poly, uv_to_world), z0, z1, stone)

    # 3-sided oriel masonry walls across F02 (5.48..7.62), carved spandrel (7.64..8.46), F03 (8.48..10.75)
    o_p0, o_p1, o_p2, o_p3 = (-2.12, 0.014), (-1.34, 1.04), (1.34, 1.04), (2.12, 0.014)
    o_ip0, o_ip1, o_ip2, o_ip3 = (-1.80, 0.045), (-1.15, 0.74), (1.15, 0.74), (1.80, 0.045)
    # Oriel interior floor slabs (F02 & F03) & ceiling (cleanly inset from stone facade!)
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), Z_F2 + 0.65, Z_F2 + 0.71, mats["oak_warm"])
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), Z_F3 - 0.10, Z_F3 + 0.02, mats["oak_warm"])
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), 10.78, 10.90, mats["plaster"])

    for (fa, fb, cols) in [(o_p0, o_p1, 1), (o_p1, o_p2, 2), (o_p2, o_p3, 1)]:
        du, dv = fb[0] - fa[0], fb[1] - fa[1]
        L = math.hypot(du, dv)
        ux, uy = du / L, dv / L
        nx, ny = -uy, ux
        if ny < 0:
            nx, ny = -nx, -ny

        def _otw(a, n, z, _fa=fa, _ux=ux, _uy=uy, _nx=nx, _ny=ny):
            return uv_to_world(_fa[0] + a * _ux + n * _nx, _fa[1] + a * _uy + n * _ny, z)

        m_side = 0.24 if cols == 2 else 0.18
        ops = [
            {"a0": m_side, "a1": L - m_side, "z0": 5.56, "z1": 7.34, "cols": cols, "kind": "casement"},
            {"a0": m_side, "a1": L - m_side, "z0": 8.60, "z1": 10.38, "cols": cols, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _otw,
                         0.0, L, 0.0, -0.26, 5.48, 10.90, ops, mats,
                         wall_mat_key="limestone", int_mat_key="plaster",
                         emit_interior=True, quoins=False)
        # Carved Tudor Gothic spandrel shield moldings between F02 and F03 (sv_01 & sv_05!)
        bm_trim.add_box_frame(_otw, 0.02, L - 0.02, 0.012, 0.085, 7.52, 7.64, stone)
        bm_trim.add_box_frame(_otw, 0.02, L - 0.02, 0.012, 0.085, 8.38, 8.50, stone)
        n_shields = 3 if cols == 2 else 1
        sw = (L - 0.36) / n_shields
        for si in range(n_shields):
            sa = 0.18 + si * sw + 0.06
            sb = 0.18 + (si + 1) * sw - 0.06
            bm_trim.add_box_frame(_otw, sa, sb, 0.012, 0.065, 7.72, 8.30, stone)
        # Crenellated limestone battlement parapet at top of oriel (Z = 10.92 .. 11.46)
        bm_trim.add_box_frame(_otw, 0.06, L - 0.06, 0.012, 0.13, 10.92, 11.12, stone)
        n_merl = 3 if cols == 2 else 2
        mw = L / n_merl
        for mi in range(n_merl):
            ma = mi * mw + 0.08
            mb = (mi + 1) * mw - 0.08
            bm_trim.add_box_frame(_otw, ma, mb, -0.18, 0.10, 11.14, 11.46, stone)
    # Flat lead/copper cap inside crenellated oriel top (inset from outer parapet!)
    bm_trim.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), 10.94, 11.06, mats["copper_dark"])


def add_crenellated_2story_wing_bay(bm_ext, bm_trim, bm_win, bm_int, side, s0, s1, t_wall, mats):
    """Iconic 2-story projecting crenellated brick-and-limestone rectangular bay on NW & NE wings
    (clearly visible in sv_02, sv_04, sv_09 right below the tall brick chimneys!)."""
    stone = mats["limestone"]
    t_proj = t_wall + 0.62

    def _btw(a, n, z):
        return wing_to_world(side, a, n, z)

    # Corbelled Indiana limestone ledge base at F02 sill (Z = 4.46 .. 4.92)
    bm_trim.add_box_frame(_btw, s0 - 0.08, s1 + 0.08, t_wall + 0.014, t_proj - 0.18, 4.46, 4.66, stone)
    bm_trim.add_box_frame(_btw, s0 - 0.14, s1 + 0.14, t_wall + 0.014, t_proj + 0.06, 4.68, 4.90, stone)

    # Front punched brick face across F02 & F03 (Z = 4.92 .. 10.80)
    ops = [
        {"a0": s0 + 0.44, "a1": s1 - 0.44, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        {"a0": s0 + 0.44, "a1": s1 - 0.44, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _btw,
                     s0, s1, t_proj, t_proj - 0.32, 4.92, 10.80, ops, mats,
                     wall_mat_key="brick", int_mat_key="plaster", emit_interior=True, quoins=False)

    # Left & right return cheeks connecting back to t_wall (cleanly inset from front & wall faces!)
    bm_ext.add_box_frame(_btw, s0 + 0.015, s0 + 0.26, t_wall + 0.028, t_proj - 0.020, 4.92, 10.80, mats["brick"])
    bm_ext.add_box_frame(_btw, s1 - 0.26, s1 - 0.015, t_wall + 0.028, t_proj - 0.020, 4.92, 10.80, mats["brick"])

    # Carved double-shield limestone spandrel between F02 & F03 (strictly between corner quoins -> ZERO SAT!)
    bm_trim.add_box_frame(_btw, s0 + 0.32, s1 - 0.32, t_proj + 0.012, t_proj + 0.085, 7.46, 7.58, stone)
    bm_trim.add_box_frame(_btw, s0 + 0.32, s1 - 0.32, t_proj + 0.012, t_proj + 0.085, 8.24, 8.36, stone)
    sm = 0.5 * (s0 + s1)
    bm_trim.add_box_frame(_btw, sm - 0.56, sm - 0.08, t_proj + 0.012, t_proj + 0.068, 7.64, 8.18, stone)
    bm_trim.add_box_frame(_btw, sm + 0.08, sm + 0.56, t_proj + 0.012, t_proj + 0.068, 7.64, 8.18, stone)

    # Limestone corner quoins up both corners of bay (strictly outside [s0+0.32, s1-0.32])
    for qi in range(12):
        qz0 = 4.96 + qi * 0.48
        qz1 = qz0 + 0.42
        qw = 0.28 if qi % 2 == 0 else 0.18
        bm_trim.add_box_frame(_btw, s0 - 0.04, s0 + qw, t_proj + 0.012, t_proj + 0.065, qz0, qz1, stone)
        bm_trim.add_box_frame(_btw, s1 - qw, s1 + 0.04, t_proj + 0.012, t_proj + 0.065, qz0, qz1, stone)

    # Battlemented / crenellated limestone parapet at top (Z = 10.82 .. 11.42)
    bm_trim.add_box_frame(_btw, s0 - 0.06, s1 + 0.06, t_wall + 0.02, t_proj + 0.09, 10.82, 11.00, stone)
    for mi in range(3):
        ma = s0 + mi * ((s1 - s0) / 3.0) + 0.08
        mb = s0 + (mi + 1) * ((s1 - s0) / 3.0) - 0.08
        bm_trim.add_box_frame(_btw, ma, mb, t_proj - 0.24, t_proj + 0.06, 11.02, 11.40, stone)
    # Flat copper cap inside battlements
    bm_trim.add_box_frame(_btw, s0 + 0.04, s1 - 0.04, t_wall + 0.02, t_proj - 0.26, 11.02, 11.12, mats["copper_dark"])


def add_roof_dormer(bm_ext, bm_trim, bm_win, bm_roof, bm_int, side, s_center, t_front, z_floor, mats):
    """Pitched charcoal-slate F04 courtyard roof dormer (4 total: 2 per courtyard wing per esri_z20!)."""
    half_w = 1.05
    z_eave_d = z_floor + 2.05
    z_peak_d = z_floor + 3.05
    t_back = t_front + 2.65  # Extends cleanly into main sloped roof (courtyard is -t, so + goes inward!)

    def _dtw(a, n, z):
        return wing_to_world(side, a, n, z)

    # Front dormer wall with paired casement window (pushed proudly in front of roof slope -> 0% blocked!)
    ops = [{"a0": s_center - 0.72, "a1": s_center + 0.72, "z0": z_floor + 0.42, "z1": z_eave_d - 0.16, "cols": 2, "kind": "casement"}]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _dtw,
                     s_center - half_w, s_center + half_w, t_front, t_front + 0.24, z_floor + 0.12, z_eave_d,
                     ops, mats, wall_mat_key="limestone", int_mat_key="plaster", emit_interior=True, quoins=False)
    # Front gable triangle
    _emit_tri(bm_ext, _dtw, (s_center - half_w, t_front, z_eave_d), (s_center + half_w, t_front, z_eave_d),
              (s_center, t_front, z_peak_d), -1.0, mats["limestone"])
    # Side slate-clad dormer cheeks
    bm_roof.add_box_frame(_dtw, s_center - half_w, s_center - half_w + 0.20, t_front + 0.26, t_back, z_floor + 0.12, z_eave_d - 0.02, mats["slate_roof"])
    bm_roof.add_box_frame(_dtw, s_center + half_w - 0.20, s_center + half_w, t_front + 0.26, t_back, z_floor + 0.12, z_eave_d - 0.02, mats["slate_roof"])
    # Pitched slate dormer roof slopes (trimmed 14mm at ridge so zero coplanar rim!)
    for ds in (-1, 1):
        ae = s_center + ds * (half_w + 0.16)
        ac_s = s_center + ds * 0.014
        p0 = _dtw(ae, t_front - 0.16, z_eave_d - 0.08)
        p1 = _dtw(ae, t_back, z_eave_d - 0.08)
        p2 = _dtw(ac_s, t_back, z_peak_d + 0.06)
        p3 = _dtw(ac_s, t_front - 0.16, z_peak_d + 0.06)
        _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, 0.10, mats["slate_roof"], mats["plaster"], skip_rim=True)
    _add_ridge_cap(bm_roof, _dtw(s_center, t_front - 0.16, z_peak_d + 0.085), _dtw(s_center, t_back, z_peak_d + 0.085), 0.07, 0.06, mats["copper_dark"])


def add_brick_chimney(bm_ext, bm_trim, to_w, a0, a1, n0, n1, z0, z_top, mats):
    """Tall English Tudor rectangular red-brick chimney stack with stepped Indiana limestone cap."""
    bm_ext.add_box_frame(to_w, a0, a1, n0, n1, z0, z_top - 0.36, mats["brick"])
    bm_trim.add_box_frame(to_w, a0 - 0.10, a1 + 0.10, n0 - 0.10, n1 + 0.10, z_top - 0.34, z_top - 0.16, mats["limestone"])
    bm_trim.add_box_frame(to_w, a0 - 0.04, a1 + 0.04, n0 - 0.04, n1 + 0.04, z_top - 0.14, z_top, mats["limestone"])
    # Twin dark terra-cotta / bronze flue pots
    am = 0.5 * (a0 + a1)
    nm = 0.5 * (n0 + n1)
    for da in (-0.34, 0.34):
        c = to_w(am + da, nm, z_top)
        bm_trim.add_cylinder(c, 0.14, z_top + 0.01, z_top + 0.34, 10, mats["brick"])


def add_verdigris_cupola(bm_roof, bm_trim, mats):
    """Iconic small oxidized verdigris-green copper roof cupola/ventilator on the SW wing ridge
    (clearly verified in esri_z20_shealy_aerial.jpg on the West wing near sW=27.5m)."""
    c = wing_to_world(-1, 27.2, 0.0, Z_RIDGE - 0.30)
    bm_trim.add_cylinder(c, 0.72, Z_RIDGE - 0.30, Z_RIDGE + 0.42, 8, mats["limestone"])
    bm_roof.add_cylinder(c, 0.62, Z_RIDGE + 0.44, Z_RIDGE + 1.15, 8, mats["bronze"])
    bm_roof.add_cylinder(c, 0.76, Z_RIDGE + 1.16, Z_RIDGE + 1.28, 8, mats["verdigris"])
    bm_roof.add_dome(c, 0.72, 0.72, Z_RIDGE + 1.29, 0.78, 12, 6, mats["verdigris"])
    bm_roof.add_cylinder(c, 0.04, Z_RIDGE + 2.07, Z_RIDGE + 2.55, 8, mats["verdigris"])


# =============================================================================
# FULL EXTERIOR SHELL (56-VERTEX CHEVRON + CONTINUOUS SLATE ROOF + ALL GABLES)
# =============================================================================
def build_exterior_shell(buckets, mats):
    bm_ext = buckets["ext"]
    bm_trim = buckets["trim"]
    bm_roof = buckets["roof"]
    bm_win = buckets["win"]
    bm_door = buckets["door"]
    bm_int = buckets["int"]

    stone = mats["limestone"]
    copper = mats["copper_dark"]

    # -------------------------------------------------------------------------
    # A. CENTRAL NORTH FRONT BLOCK (U = -6.50 .. +6.50, V = 0.00) + CHAMFERS
    # -------------------------------------------------------------------------
    # North central wall (crow-stepped gable rises from Z=11.00 to Z_N_PEAK=18.37!)
    n_ops = [
        # Basement windows below water table
        {"a0": -5.65, "a1": -4.05, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
        {"a0": 4.05,  "a1": 5.65,  "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
        # 1F Central entrance doorway (opening behind Tudor portal)
        {"a0": -1.02, "a1": 1.02,  "z0": Z_F1, "z1": 3.66, "cols": 2, "kind": "door_arch"},
        # 1F flanking windows (sv_01: left/east paired casement, right/west tall transomed window!)
        {"a0": -5.35, "a1": -3.55, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 1.85, "z1": 3.55, "cols": 2, "kind": "casement"},
        # 2F central oriel opening (open into cantilevered oriel!) + flanking paired casements
        {"a0": -1.65, "a1": 1.65,  "z0": 5.52, "z1": 7.36, "cols": 2, "kind": "open_arch"},
        {"a0": -5.25, "a1": -3.55, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        # 3F central oriel opening + flanking paired casements
        {"a0": -1.65, "a1": 1.65,  "z0": 8.58, "z1": 10.42, "cols": 2, "kind": "open_arch"},
        {"a0": -5.25, "a1": -3.55, "z0": 8.56, "z1": 10.30, "cols": 2, "kind": "casement"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 8.56, "z1": 10.30, "cols": 2, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -6.50, 6.50, 0.0, -WALL_T, -0.10, 11.40, n_ops, mats)
    # North wall limestone water-table belt course (trimmed clear of portal & corner quoins!)
    bm_trim.add_box_frame(uv_to_world, -6.48, -1.80, 0.012, 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
    bm_trim.add_box_frame(uv_to_world, 1.80, 6.48, 0.012, 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
    # Corner limestone quoins at U = +/-6.50 (start cleanly above water table!)
    for sx in (-1, 1):
        for qi in range(18):
            qz0 = 1.24 + qi * 0.56
            qz1 = qz0 + 0.48
            qw = 0.30 if qi % 2 == 0 else 0.18
            ua, ub = (-6.50, -6.50 + qw) if sx < 0 else (6.50 - qw, 6.50)
            bm_trim.add_box_frame(uv_to_world, ua, ub, 0.014, 0.06, qz0, qz1, stone)

    # Central North Crow-Stepped Gable (Z = 11.40 -> Z_N_PEAK = 18.37, returning back to V = -6.661!)
    n_gable_wins = [
        {"a0": -4.65, "a1": -3.65, "z0": 11.95, "z1": 12.82, "cols": 1, "kind": "casement"},
        {"a0": 3.65,  "a1": 4.65,  "z0": 11.95, "z1": 12.82, "cols": 1, "kind": "casement"},
        {"a0": -0.95, "a1": 0.95,  "z0": 13.45, "z1": 14.95, "cols": 2, "kind": "casement"},
    ]
    # Emit lower crow-stepped band (11.40..13.20) with small flanking attic windows, then crow-stepped gable triangle
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -6.50, 6.50, 0.0, -WALL_T, 11.40, 13.10, n_gable_wins[:2], mats)
    add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, uv_to_world,
                   -6.50, 6.50, 0.0, -WALL_T, 13.10, Z_N_PEAK, mats,
                   coping=False, finial=True, crow_stepped=True,
                   gable_windows=[n_gable_wins[2]], roof_back_n=V_RIDGE)

    # Add signature North Portal + Lion-and-Shield Relief + 2-Story Cantilevered Limestone Oriel!
    add_north_oriel_and_portal(bm_ext, bm_trim, bm_win, bm_door, bm_int, mats)

    # Flanking North Transition Cheeks (U = -8.27..-6.50 and +6.50..+8.27 at V = -0.32, per GIS v07-v08 & v11-v12)
    for sx in (-1, 1):
        ua, ub = (-8.27, -6.50) if sx < 0 else (6.50, 8.27)
        um = 0.5 * (ua + ub)
        c_ops = [
            {"a0": um - 0.45, "a1": um + 0.45, "z0": 1.48, "z1": 4.02, "cols": 1, "transom_z": 3.22, "kind": "transom"},
            {"a0": um - 0.45, "a1": um + 0.45, "z0": 5.52, "z1": 7.22, "cols": 1, "kind": "narrow"},
            {"a0": um - 0.42, "a1": um + 0.42, "z0": 8.65, "z1": 9.48, "cols": 1, "kind": "narrow"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                         ua, ub, -0.32, -0.32 - WALL_T, -0.10, Z_EAVE + 0.25, c_ops, mats)
        bm_trim.add_box_frame(uv_to_world, ua + 0.04, ub - 0.04, -0.306, -0.21, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Short return step V = -0.32 .. 0.00 at U = +/-6.50 (kept strictly outside interior plaster at V=-0.42!)
        bm_ext.add_box_frame(uv_to_world, sx * 6.50 - 0.16 if sx > 0 else -6.50,
                             sx * 6.50 if sx > 0 else -6.50 + 0.16,
                             -0.305, -0.015, -0.10, Z_EAVE + 0.25, mats["brick"])
        # Interior plaster corner casing sealing the North U=+/-6.50 miter across F01, F02 & F03 (zero raw brick indoors!)
        for zf_p, zc_p in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(uv_to_world, sx * 6.32 - 0.22, sx * 6.32 + 0.22,
                                 -0.78, -0.34, zf_p + 0.012, zc_p - 0.055, mats["plaster"])
        # Triangular brick gable cheek filler sealing the small North crow-step roof transition (cleanly clear of F03 plaster!)
        bm_ext.add_box_frame(uv_to_world, sx * 6.58 if sx > 0 else -6.92,
                             sx * 6.92 if sx > 0 else -6.58,
                             -3.60, -0.34, Z_EAVE + 0.02, 13.40, mats["brick"])
        # Vertical weathered copper downspout in cheek corner (sv_01 & sv_05!)
        dc = uv_to_world(sx * 6.66, -0.20, 0.0)
        bm_roof.add_cylinder(dc, 0.055, 0.0, Z_EAVE + 0.15, 8, copper)

    # -------------------------------------------------------------------------
    # B. CENTRAL SOUTH COURTYARD ENTRANCE FACADE (U = -2.883 .. +2.883, V = -13.322)
    # -------------------------------------------------------------------------
    s_ops = [
        {"a0": -1.02, "a1": 1.02, "z0": Z_F1, "z1": 3.66, "cols": 2, "kind": "door_arch"},
        {"a0": -1.45, "a1": 1.45, "z0": 5.52, "z1": 7.32, "cols": 3, "kind": "casement"},
        {"a0": -1.45, "a1": 1.45, "z0": 8.54, "z1": 10.30, "cols": 3, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -2.883, 2.883, -13.322, -13.322 + WALL_T, -0.10, 10.85, s_ops, mats)
    # South courtyard Tudor limestone portal (jambs stop below entablature!) + aligned open-lite double oak doors
    bm_trim.add_box_frame(uv_to_world, -1.52, -1.04, -13.60, -13.336, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, 1.04, 1.52, -13.60, -13.336, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, -1.62, 1.62, -13.64, -13.336, 3.68, 4.46, stone)
    bm_trim.add_box_frame(uv_to_world, -2.84, -1.56, -13.43, -13.336, Z_WT - 0.12, Z_WT + 0.02, stone)
    bm_trim.add_box_frame(uv_to_world, 1.56, 2.84, -13.43, -13.336, Z_WT - 0.12, Z_WT + 0.02, stone)
    # South double doors with sealed perimeter oak jambs & OPEN vision-lite cutouts (0% blocked glass!)
    bm_door.add_box_frame(uv_to_world, -1.01, -0.95, -13.19, -13.05, Z_F1 + 0.01, 3.65, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, 0.95, 1.01, -13.19, -13.05, Z_F1 + 0.01, 3.65, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, -0.94, 0.94, -13.19, -13.05, 3.61, 3.65, mats["door_oak"])
    for sx in (-1, 1):
        d0, d1 = (-0.94, -0.015) if sx < 0 else (0.015, 0.94)
        cx = 0.5 * (d0 + d1)
        bm_door.add_box_frame(uv_to_world, d0, d1, -13.16, -13.08, Z_F1 + 0.02, 2.34, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, d0, d1, -13.16, -13.08, 3.22, 3.60, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, d0, cx - 0.17, -13.16, -13.08, 2.35, 3.21, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, cx + 0.17, d1, -13.16, -13.08, 2.35, 3.21, mats["door_oak"])
        _emit_wall_quad(bm_win, uv_to_world, cx - 0.16, cx + 0.16, -13.12, 2.36, 3.20, -1.0, mats["glass"])
    # South courtyard limestone entry steps (kept cleanly clear of wall water table at V=-13.43!)
    bm_trim.add_box_frame(uv_to_world, -1.52, 1.52, -14.35, -13.45, 0.0, Z_F1 - 0.03, stone)
    for i in range(6):
        vy1 = -14.36 - i * 0.34
        vy0 = vy1 - 0.332
        sz1 = (5 - i) * (Z_F1 / 6.0) + 0.16
        bm_trim.add_box_frame(uv_to_world, -1.62, 1.62, vy0, vy1, 0.0, sz1, stone)
    # South Courtyard Central Parapet Gable (Z = 10.85 -> Z_S_PEAK = 16.30, cross-roof meets main South slope at V=-9.8 -> clear of 4F lounge!)
    add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, uv_to_world,
                   -3.05, 3.05, -13.322, -13.322 + WALL_T, 10.85, Z_S_PEAK, mats,
                   coping=True, finial=True, crow_stepped=False,
                   gable_windows=[{"a0": -0.78, "a1": 0.78, "z0": 11.75, "z1": 13.35, "cols": 2, "kind": "casement"}],
                   roof_back_n=-9.40)

    # -------------------------------------------------------------------------
    # C. SYMMETRIC EAST (+1) & WEST (-1) WINGS — EXACT 56-VERTEX CHEVRON WALLS
    # -------------------------------------------------------------------------
    for side in (-1, 1):
        def _wtw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)

        # --- C1. OUTER WING FACE (+t): s = -2.46 .. 12.77 at t = +6.51 ---
        # West wing (-1) has 1F polygonal bay at s = -1.83..+1.87 (open behind bay on F01!)
        # followed by 4 tall transomed dining/study windows!
        # East wing (+1) has 5 tall transomed parlor windows along s = -1.6..12.2!
        outer_main_ops = []
        # Basement windows
        for sc in [3.2, 6.0, 8.8, 11.4]:
            outer_main_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
        if side == -1:
            # Open archway into 1F NW polygonal bay (s = -1.45 .. +1.45)
            outer_main_ops.append({"a0": -1.45, "a1": 1.45, "z0": Z_F1, "z1": 4.25, "cols": 2, "kind": "open_arch"})
            f1_centers = [3.3, 5.8, 8.3, 10.8]
        else:
            f1_centers = [0.4, 3.3, 5.8, 8.3, 10.8]
        for sc in f1_centers:
            outer_main_ops.append({"a0": sc - 0.82, "a1": sc + 0.82, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"})
        # F02 paired casements along entire outer main wing
        for sc in [0.1, 3.3, 5.8, 8.3, 10.8]:
            outer_main_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
        # F03 wall-gable openings breaking through eave (sv_02, sv_04, sv_09!):
        #  - Bay 1 (over s=0.1): paired casement in wall-gable
        #  - Bay 2 (over s=5.8): WIDE 4-LIGHT MULLIONED RIBBON WINDOW in broad cross-gable!
        #  - Bay 3 (over s=10.8): paired casement in wall-gable
        outer_main_ops.append({"a0": -0.70, "a1": 0.90, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"})
        outer_main_ops.append({"a0": 3.95,  "a1": 7.65, "z0": 8.48, "z1": 10.12, "cols": 4, "kind": "ribbon4"})
        outer_main_ops.append({"a0": 10.00, "a1": 11.60, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"})

        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         -2.46, 12.77, HALF_W_MAIN, HALF_W_MAIN - WALL_T, -0.10, Z_EAVE, outer_main_ops, mats)
        # Water table belt course (trimmed strictly inside wall corners -> ZERO SAT!)
        if side == -1:
            bm_trim.add_box_frame(_wtw, 1.94, 12.74, HALF_W_MAIN + 0.012, HALF_W_MAIN + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
            add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, _wtw,
                                 0.02, HALF_W_MAIN, 0.98, 1.85, 1.02, -0.10, 4.52, mats)
        else:
            bm_trim.add_box_frame(_wtw, -2.42, 12.74, HALF_W_MAIN + 0.012, HALF_W_MAIN + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # 3 Iconic F03 Wall-Gables rising boldly above Z_EAVE along outer main face (sv_02, sv_04, sv_09!)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       -1.55, 1.75, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 13.85, mats,
                       coping=True, finial=False, roof_back_n=1.80)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       3.35, 8.25, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 14.95, mats,
                       coping=True, finial=True, roof_back_n=1.20)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       9.45, 12.15, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 13.45, mats,
                       coping=True, finial=False, roof_back_n=2.40)

        # Vertical copper downspouts along outer main face (sv_09!)
        for ds in [2.15, 8.95]:
            dc = wing_to_world(side, ds, HALF_W_MAIN + 0.09, 0.0)
            bm_roof.add_cylinder(dc, 0.055, 0.0, Z_EAVE, 8, copper)

        # --- C2. MID-OUTER CRENELLATED BAY ZONE: s = 12.77 .. 18.86 ---
        t_mid = 6.82 if side == -1 else 7.05
        # Return step from HALF_W_MAIN to t_mid at s=12.77 (cleanly outside inner plaster face!)
        bm_ext.add_box_frame(_wtw, 12.78, 13.05, HALF_W_MAIN + 0.015, t_mid - 0.015, -0.10, Z_EAVE + 0.30, mats["brick"])
        mid_ops = [
            {"a0": 13.35, "a1": 14.75, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 15.80, "a1": 17.60, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            # F01 windows (on East wing +1, s=14.4..17.7 opens into the NE 1F polygonal bay!)
            {"a0": 13.30, "a1": 14.80, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"},
            {"a0": 15.65, "a1": 17.85, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22,
             "kind": "open_arch" if side == 1 else "transom"},
            # F02 & F03 windows (left of crenellated bay + open behind crenellated bay)
            {"a0": 13.35, "a1": 14.75, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 15.70, "a1": 17.90, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "open_arch"},
            {"a0": 13.35, "a1": 14.75, "z0": 8.48, "z1": 10.18, "cols": 2, "kind": "casement"},
            {"a0": 15.70, "a1": 17.90, "z0": 8.48, "z1": 10.18, "cols": 2, "kind": "open_arch"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         12.77, 18.86, t_mid, t_mid - WALL_T, -0.10, Z_EAVE + 0.50, mid_ops, mats)
        if side == 1:
            # East Wing NE 1F Polygonal Bay Window (GIS v16-v20: s=13.86..18.29, t=8.06!)
            add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, _wtw,
                                 16.07, t_mid, 1.35, 2.21, 1.02, -0.10, 4.52, mats)
        else:
            bm_trim.add_box_frame(_wtw, 12.80, 18.82, t_mid + 0.012, t_mid + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # Small crenellated dormer cap above s=12.95..15.10 (sv_04, sv_09!)
        bm_trim.add_box_frame(_wtw, 12.90, 15.12, t_mid - 0.28, t_mid + 0.08, Z_EAVE + 0.52, Z_EAVE + 0.86, stone)
        # Signature 2-Story Crenellated Oriel Bay at s = 15.35 .. 18.35!
        add_crenellated_2story_wing_bay(bm_ext, bm_trim, bm_win, bm_int, side, 15.35, 18.35, t_mid, mats)
        # Tall Wing Outer Brick Chimney rising directly behind the crenellated bay (LiDAR: 17.42m W / 17.94m E!)
        z_chim = 17.42 if side == -1 else 17.94
        add_brick_chimney(bm_ext, bm_trim, _wtw, 15.95, 17.75, 4.65, 5.95, 10.60, z_chim, mats)

        # --- C3. PROJECTING 8.08m OUTER CROSS-GABLE: s = 18.86 .. 26.94 at t = +7.37 ---
        t_xg = 7.37
        bm_ext.add_box_frame(_wtw, 18.88, 19.16, t_mid + 0.015, t_xg - 0.015, -0.10, Z_EAVE + 0.35, mats["brick"])
        bm_ext.add_box_frame(_wtw, 26.64, 26.92, HALF_W_MAIN + 0.015, t_xg - 0.015, -0.10, Z_EAVE + 0.35, mats["brick"])
        # Interior plaster casing hiding the outer cross-gable brick step inside 2F/3F Community Bath!
        for zf_p, zc_p in [(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(_wtw, 18.92, 19.22, 5.95, 6.78, zf_p + 0.012, zc_p - 0.055, mats["plaster"])
        xg_ops = []
        for sc in [20.9, 24.9]:
            xg_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         18.86, 26.94, t_xg, t_xg - WALL_T, -0.10, 10.75, xg_ops, mats)
        bm_trim.add_box_frame(_wtw, 18.90, 26.90, t_xg + 0.012, t_xg + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Grand full-height cross-gable rising from 10.75 to 16.25 with narrow F04 attic window (sv_02, sv_04, sv_09!)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       18.86, 26.94, t_xg, t_xg - WALL_T, 10.75, 16.25, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": 22.45, "a1": 23.35, "z0": 11.75, "z1": 13.45, "cols": 1, "kind": "narrow"}],
                       roof_back_n=0.05)

        # --- C4. OUTER RECESSED LINK (s=26.94..29.98, t=6.50) & END BAY (s=29.98..34.25, t=5.64) ---
        link_ops = [
            {"a0": 27.75, "a1": 29.15, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 27.75, "a1": 29.15, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 8.48, "z1": 10.10, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         26.94, 29.98, 6.50, 6.50 - WALL_T, -0.10, Z_EAVE, link_ops, mats)
        bm_trim.add_box_frame(_wtw, 26.98, 29.94, 6.512, 6.61, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Return step 6.50 -> 5.64 at s=29.98 (strictly outside inner wall face!)
        bm_ext.add_box_frame(_wtw, 29.70, 29.96, HALF_W_END + 0.015, 6.48, -0.10, Z_EAVE, mats["brick"])
        end_o_ops = [
            {"a0": 31.30, "a1": 32.85, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 31.30, "a1": 32.85, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         29.98, 34.25, HALF_W_END, HALF_W_END - WALL_T, -0.10, Z_EAVE + 0.85, end_o_ops, mats)
        bm_trim.add_box_frame(_wtw, 30.02, 34.22, HALF_W_END + 0.012, HALF_W_END + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # --- C5. COURTYARD WING FACE (-t): s = 2.93 .. 34.25 (verified in esri_z20!) ---
        # Inner courtyard wall (s = 2.93 .. 18.86 at t = -6.50)
        ct_ops = []
        for sc in [5.4, 8.6, 11.8, 15.0, 17.5]:
            ct_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 1.65, "z1": 3.65, "cols": 2, "kind": "casement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 8.48, "z1": 10.05, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         2.93, 18.86, -6.50, -6.50 + WALL_T, -0.10, Z_EAVE, ct_ops, mats)
        bm_trim.add_box_frame(_wtw, 2.98, 18.82, -6.61, -6.512, Z_WT - 0.12, Z_WT + 0.02, stone)

        # 2 Pitched Charcoal-Slate F04 Courtyard Roof Dormers per wing (pushed proud to t=-5.85 -> 0% blocked!)
        for sc_d in [7.8, 13.8]:
            add_roof_dormer(bm_ext, bm_trim, bm_win, bm_roof, bm_int, side, sc_d, -5.85, Z_F4, mats)

        # Projecting 8.08m Courtyard Cross-Gable (s = 18.86 .. 26.94 at t = -6.82)
        t_cxg = -6.82
        bm_ext.add_box_frame(_wtw, 18.88, 19.16, t_cxg + 0.015, -6.52, -0.10, Z_EAVE + 0.35, mats["brick"])
        # Interior plaster casing hiding courtyard cross-gable brick return inside 2F/3F East Stairwell!
        if side == 1:
            for zf_p, zc_p in [(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
                bm_int.add_box_frame(_wtw, 26.32, 26.60, -6.78, -5.95, zf_p + 0.012, zc_p - 0.055, mats["plaster"])
        bm_ext.add_box_frame(_wtw, 26.64, 26.92, t_cxg + 0.015, -6.52, -0.10, Z_EAVE + 0.35, mats["brick"])
        cxg_ops = []
        for sc in [20.9, 24.9]:
            cxg_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         18.86, 26.94, t_cxg, t_cxg + WALL_T, -0.10, 10.75, cxg_ops, mats)
        bm_trim.add_box_frame(_wtw, 18.90, 26.90, t_cxg - 0.11, t_cxg - 0.012, Z_WT - 0.12, Z_WT + 0.02, stone)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       18.86, 26.94, t_cxg, t_cxg + WALL_T, 10.75, 16.05, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": 22.15, "a1": 23.65, "z0": 11.70, "z1": 13.30, "cols": 2, "kind": "casement"}],
                       roof_back_n=-0.05)

        # Courtyard Outer Recessed Link (s=26.94..29.98, t=-6.50) w/ Secondary Courtyard Entry Doorway!
        clink_ops = [
            {"a0": 27.85, "a1": 29.05, "z0": Z_F1, "z1": 3.45, "cols": 1, "kind": "door_rect"},
            {"a0": 27.75, "a1": 29.15, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 8.48, "z1": 10.05, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         26.94, 29.98, -6.50, -6.50 + WALL_T, -0.10, Z_EAVE, clink_ops, mats)
        # Secondary oak courtyard exit door + limestone steps (starts at Z=0.00 above concrete walkway at -0.015!)
        bm_door.add_box_frame(_wtw, 27.90, 29.00, -6.28, -6.20, Z_F1 + 0.02, 3.40, mats["oak_dark"])
        bm_trim.add_box_frame(_wtw, 27.55, 29.35, -7.85, -6.52, 0.0, Z_F1 - 0.04, stone)
        # Courtyard End Bay (s=29.98..34.25, t=-5.64) — return step strictly outside inner plaster!
        bm_ext.add_box_frame(_wtw, 29.70, 29.96, -6.48, -HALF_W_END - 0.015, -0.10, Z_EAVE, mats["brick"])
        cend_ops = [
            {"a0": 31.30, "a1": 32.85, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 31.30, "a1": 32.85, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         29.98, 34.25, -HALF_W_END, -HALF_W_END + WALL_T, -0.10, Z_EAVE + 0.85, cend_ops, mats)
        bm_trim.add_box_frame(_wtw, 30.02, 34.22, -HALF_W_END - 0.11, -HALF_W_END - 0.012, Z_WT - 0.12, Z_WT + 0.02, stone)

        # --- C6. FULL-WIDTH WING END PARAPET GABLE WALL (s = 34.25, t = -5.64 .. +5.64) ---
        def _endtw(a, n, z, _s=side):
            return wing_to_world(_s, n, a, z)  # a = t (-5.64..+5.64), n = s (34.25 outward!)

        end_ops = []
        for tc in [-2.65, 2.65]:
            end_ops.append({"a0": tc - 0.72, "a1": tc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 1.65, "z1": 3.65, "cols": 2, "kind": "casement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _endtw,
                         -HALF_W_END, HALF_W_END, 34.25, 34.25 - WALL_T, -0.10, Z_EAVE + 0.90, end_ops, mats)
        bm_trim.add_box_frame(_endtw, -HALF_W_END + 0.04, HALF_W_END - 0.04, 34.262, 34.36, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Wing End Limestone-Coped Parapet Gable (Z = 11.12 -> Z_RIDGE + 0.30 = 17.30)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _endtw,
                       -HALF_W_END, HALF_W_END, 34.25, 34.25 - WALL_T, Z_EAVE + 0.90, Z_RIDGE + 0.30, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": -1.10, "a1": 1.10, "z0": 11.85, "z1": 13.55, "cols": 2, "kind": "casement"}],
                       roof_back_n=None)

    # -------------------------------------------------------------------------
    # D. CONTINUOUS STEEP VARIEGATED CHARCOAL SLATE CHEVRON ROOF (46.2 deg!)
    # -------------------------------------------------------------------------
    eave_oh = 0.32
    z_eave_tip = Z_EAVE - eave_oh * SLOPE_MAIN
    # Central North flanking roof cheeks ONLY outside the crow-stepped central gable (U=-8.24..-6.52 and +6.52..+8.24!)
    for sx in (-1, 1):
        ua, ub = (-8.24, -6.54) if sx < 0 else (6.54, 8.24)
        ru_a, ru_b = (-U_C + 0.015, -2.50) if sx < 0 else (2.50, U_C - 0.015)
        _emit_thick_roof_slab(bm_roof,
                              uv_to_world(ua, -0.32 + eave_oh, z_eave_tip),
                              uv_to_world(ub, -0.32 + eave_oh, z_eave_tip),
                              uv_to_world(ru_b, V_RIDGE + 0.018, Z_RIDGE),
                              uv_to_world(ru_a, V_RIDGE + 0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
    # Central South continuous slate roof slope sealing the entire South chevron valley behind South gable (V=-13.30..V_RIDGE)!
    _emit_thick_roof_slab(bm_roof,
                          uv_to_world(2.88, -13.30, Z_EAVE + 0.02),
                          uv_to_world(-2.88, -13.30, Z_EAVE + 0.02),
                          uv_to_world(-U_C + 0.015, V_RIDGE - 0.018, Z_RIDGE),
                          uv_to_world(U_C - 0.015, V_RIDGE - 0.018, Z_RIDGE),
                          0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
    # Central E-W copper ridge cap (offset cleanly above ridge!)
    _add_ridge_cap(bm_roof, uv_to_world(-U_C + 0.04, V_RIDGE, Z_RIDGE + 0.035),
                   uv_to_world(U_C - 0.04, V_RIDGE, Z_RIDGE + 0.035), 0.12, 0.09, copper)

    # 2. East (+1) & West (-1) Wing Continuous Slate Roof Slopes (outer +t & courtyard -t!)
    for side in (-1, 1):
        # Main outer slope (s = -2.44 .. 29.96, trimmed 18mm from ridge & end-wall!)
        p_o0 = wing_to_world(side, -2.44, HALF_W_MAIN + eave_oh, z_eave_tip)
        p_o1 = wing_to_world(side, 29.96, HALF_W_MAIN + eave_oh, z_eave_tip)
        p_r1 = wing_to_world(side, 29.96, 0.018, Z_RIDGE)
        p_r0 = wing_to_world(side, 0.02, 0.018, Z_RIDGE)
        _emit_thick_roof_slab(bm_roof, p_o0, p_o1, p_r1, p_r0, 0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # End-bay outer slope (s = 30.00 .. 33.80, stopping cleanly behind end parapet brick wall!)
        z_end_tip = roof_z_at_t(HALF_W_END + eave_oh)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 30.00, HALF_W_END + eave_oh, z_end_tip),
                              wing_to_world(side, 33.80, HALF_W_END + eave_oh, z_end_tip),
                              wing_to_world(side, 33.80, 0.018, Z_RIDGE),
                              wing_to_world(side, 30.00, 0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)

        # Courtyard (-t) main slope (s = 2.95 .. 29.96)
        p_c0 = wing_to_world(side, 2.95, -HALF_W_MAIN - eave_oh, z_eave_tip)
        p_c1 = wing_to_world(side, 29.96, -HALF_W_MAIN - eave_oh, z_eave_tip)
        _emit_thick_roof_slab(bm_roof, p_c1, p_c0, wing_to_world(side, 0.02, -0.018, Z_RIDGE),
                              wing_to_world(side, 29.96, -0.018, Z_RIDGE), 0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Courtyard end-bay slope (s = 30.00 .. 33.80)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 33.80, -HALF_W_END - eave_oh, z_end_tip),
                              wing_to_world(side, 30.00, -HALF_W_END - eave_oh, z_end_tip),
                              wing_to_world(side, 30.00, -0.018, Z_RIDGE),
                              wing_to_world(side, 33.80, -0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)

        # Continuous copper wing ridge cap (stops cleanly behind end gable wall at s=33.80!)
        _add_ridge_cap(bm_roof, wing_to_world(side, 0.04, 0.0, Z_RIDGE + 0.035),
                       wing_to_world(side, 33.80, 0.0, Z_RIDGE + 0.035), 0.12, 0.09, copper)
        # Outer & courtyard dark copper box gutters
        _add_ridge_cap(bm_roof, p_o0 + Vector((0, 0, -0.06)), p_o1 + Vector((0, 0, -0.06)), 0.09, 0.10, copper)
        _add_ridge_cap(bm_roof, p_c0 + Vector((0, 0, -0.06)), p_c1 + Vector((0, 0, -0.06)), 0.09, 0.10, copper)

    # 3. Third Chimney (North-East of Central Gable at U=+4.8..6.2, V=-3.4..-2.0, LiDAR: 17.40m!)
    add_brick_chimney(bm_ext, bm_trim, uv_to_world, 4.65, 6.25, -3.55, -2.25, Z_F4 + 0.012, 17.40, mats)

    # 4. Iconic Oxidized Verdigris-Green Copper Roof Cupola on SW Wing Ridge (esri_z20!)
    add_verdigris_cupola(bm_roof, bm_trim, mats)


# =============================================================================
# FURNITURE & INTERIOR ARCHITECTURE HELPERS (ZERO-SAT SEPARATED GEOMETRY)
# =============================================================================
def add_bookcase(bm, to_w, a0, a1, n0, n1, z0, z1, mats):
    """Quarter-sawn oak built-in Tudor bookcase with recessed shelves & colorful book rows."""
    oak = mats["oak_dark"]
    d = n1 - n0
    sgn = 1.0 if d > 0 else -1.0
    na, nb = (n0, n1) if sgn > 0 else (n1, n0)
    # Back panel & side uprights
    bm.add_box_frame(to_w, a0, a0 + 0.06, na, nb, z0, z1, oak)
    bm.add_box_frame(to_w, a1 - 0.06, a1, na, nb, z0, z1, oak)
    bm.add_box_frame(to_w, a0 + 0.07, a1 - 0.07, na if sgn > 0 else nb - 0.04, na + 0.04 if sgn > 0 else nb, z0, z1, oak)
    # Shelves strictly between uprights (ZERO SAT!)
    n_sh = 5
    for si in range(n_sh + 1):
        sz = z0 + si * ((z1 - z0 - 0.05) / n_sh)
        bm.add_box_frame(to_w, a0 + 0.07, a1 - 0.07, na + 0.05 if sgn > 0 else na, nb if sgn > 0 else nb - 0.05, sz, sz + 0.04, oak)
        if si < n_sh:
            # Varied-width realistic hardcover book spines resting cleanly 8mm above shelf
            book_mats = [mats["oxblood"], mats["duvet_navy"], mats["green_fabric"], mats["oak_warm"], mats["duvet_burgundy"]]
            n_bk = max(6, int((a1 - a0) / 0.15))
            bw = (a1 - a0 - 0.20) / n_bk
            for bi in range(n_bk):
                ba0 = a0 + 0.10 + bi * bw + 0.010
                ba1 = ba0 + bw - 0.022
                bh = 0.20 + 0.045 * ((bi * 3 + si * 2) % 4)
                bm.add_box_frame(to_w, ba0, ba1, na + 0.08 if sgn > 0 else na + 0.04, nb - 0.04 if sgn > 0 else nb - 0.08,
                                 sz + 0.048, min(sz + 0.048 + bh, sz + ((z1 - z0 - 0.05) / n_sh) - 0.02),
                                 book_mats[(bi + si * 2) % len(book_mats)])


def add_fireplace(bm_trim, bm_furn, to_w, ac, n_wall, sgn, z_fl, mats, with_art=True):
    """Carved Indiana limestone Tudor fireplace mantel with dark firebox, iron grate, glowing embers & framed portrait."""
    stone = mats["limestone"]
    bronze = mats["bronze"]
    na = n_wall + sgn * 0.014
    nb = n_wall + sgn * 0.56
    n0, n1 = (na, nb) if sgn > 0 else (nb, na)

    # Hearth slab on floor (offset +0.010m above floor!)
    h0, h1 = (na, n_wall + sgn * 0.96) if sgn > 0 else (n_wall + sgn * 0.96, na)
    bm_trim.add_box_frame(to_w, ac - 1.38, ac + 1.38, h0, h1, z_fl + 0.010, z_fl + 0.09, stone)
    # Left & right carved limestone jamb piers + mantel lintel + projecting mantel shelf
    bm_trim.add_box_frame(to_w, ac - 1.24, ac - 0.62, n0, n1, z_fl + 0.098, z_fl + 1.34, stone)
    bm_trim.add_box_frame(to_w, ac + 0.62, ac + 1.24, n0, n1, z_fl + 0.098, z_fl + 1.34, stone)
    bm_trim.add_box_frame(to_w, ac - 1.24, ac + 1.24, n0, n1, z_fl + 1.35, z_fl + 1.72, stone)
    s0, s1 = (na, n_wall + sgn * 0.68) if sgn > 0 else (n_wall + sgn * 0.68, na)
    bm_trim.add_box_frame(to_w, ac - 1.38, ac + 1.38, s0, s1, z_fl + 1.73, z_fl + 1.88, stone)
    # Dark firebox back + wrought-iron grate + charred timber logs + organic glowing ember bed!
    fb0, fb1 = (na, n_wall + sgn * 0.14) if sgn > 0 else (n_wall + sgn * 0.14, na)
    bm_furn.add_box_frame(to_w, ac - 0.60, ac + 0.60, fb0, fb1, z_fl + 0.10, z_fl + 1.32, bronze)
    g0, g1 = (n_wall + sgn * 0.18, n_wall + sgn * 0.44) if sgn > 0 else (n_wall + sgn * 0.44, n_wall + sgn * 0.18)
    bm_furn.add_box_frame(to_w, ac - 0.44, ac + 0.44, g0, g1, z_fl + 0.16, z_fl + 0.22, bronze)
    # Glowing orange-red ember mounds under charred dark-oak logs
    gn = n_wall + sgn * 0.30
    for ei, da in enumerate([-0.24, -0.08, 0.08, 0.24]):
        bm_furn.add_dome(to_w(ac + da, gn, z_fl + 0.23), 0.09, 0.08, z_fl + 0.23, 0.07 + 0.02 * (ei % 2), 8, 4, mats["hearth_glow"])
    # 3 Charred fireplace logs resting on grate
    bm_furn.add_box_frame(to_w, ac - 0.38, ac + 0.38, g0 + 0.02, g0 + 0.11, z_fl + 0.24, z_fl + 0.35, mats["door_oak"])
    bm_furn.add_box_frame(to_w, ac - 0.34, ac + 0.34, g1 - 0.11, g1 - 0.02, z_fl + 0.24, z_fl + 0.34, mats["door_oak"])
    bm_furn.add_box_frame(to_w, ac - 0.30, ac + 0.30, g0 + 0.08, g1 - 0.08, z_fl + 0.365, z_fl + 0.46, mats["door_oak"])
    # Upper chimney breast oak frame + properly oriented "SHEALY HALL 1937" portrait (never mirrored!)
    if with_art:
        bm_furn.add_box_frame(to_w, ac - 0.68, ac + 0.68, n_wall + sgn * 0.015 if sgn > 0 else n_wall + sgn * 0.08,
                              n_wall + sgn * 0.08 if sgn > 0 else n_wall + sgn * 0.015,
                              z_fl + 2.02, z_fl + 3.06, mats["oak_dark"])
        fn = n_wall + sgn * 0.095
        p0 = to_w(ac - 0.58, fn, z_fl + 2.10)
        p1 = to_w(ac + 0.58, fn, z_fl + 2.10)
        p2 = to_w(ac + 0.58, fn, z_fl + 2.98)
        p3 = to_w(ac - 0.58, fn, z_fl + 2.98)
        # Ensure U runs left-to-right when viewed from in front (+sgn normal!)
        view_dir = to_w(ac, fn + sgn * 0.2, z_fl + 2.5) - to_w(ac, fn, z_fl + 2.5)
        right_vec = Vector((0, 0, 1)).cross(view_dir)
        if (p1 - p0).dot(right_vec) >= 0:
            bm_furn.add_uv_panel(p0, p1, p2, p3, mats["art_tex"])
        else:
            bm_furn.add_uv_panel(p1, p0, p3, p2, mats["art_tex"])


def add_sofa(bm, to_w, ac, nc, w, d, facing_sgn, z_fl, mat_fab, mats):
    """Articulated Chesterfield / Tudor club sofa or armchair (zero coplanar cushions/arms!)."""
    oak = mats["oak_dark"]
    hw, hd = 0.5 * w, 0.5 * d
    # 4 oak feet (start cleanly at z_fl + 0.022 -> clear of rugs at z_fl + 0.010!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx = ac + sx * (hw - 0.09)
            fy = nc + sy * (hd - 0.09)
            bm.add_box_frame(to_w, fx - 0.04, fx + 0.04, fy - 0.04, fy + 0.04, z_fl + 0.022, z_fl + 0.14, oak)
    # Base rail
    bm.add_box_frame(to_w, ac - hw + 0.02, ac + hw - 0.02, nc - hd + 0.02, nc + hd - 0.02, z_fl + 0.148, z_fl + 0.28, oak)
    # Left & right arms (separated cleanly from seat & back!)
    bm.add_box_frame(to_w, ac - hw, ac - hw + 0.20, nc - hd, nc + hd, z_fl + 0.29, z_fl + 0.66, mat_fab)
    bm.add_box_frame(to_w, ac + hw - 0.20, ac + hw, nc - hd, nc + hd, z_fl + 0.29, z_fl + 0.66, mat_fab)
    # Backrest on -facing_sgn side
    if facing_sgn > 0:
        b0, b1 = nc - hd, nc - hd + 0.22
        s0, s1 = nc - hd + 0.24, nc + hd
    else:
        b0, b1 = nc + hd - 0.22, nc + hd
        s0, s1 = nc - hd, nc + hd - 0.24
    bm.add_box_frame(to_w, ac - hw + 0.22, ac + hw - 0.22, b0, b1, z_fl + 0.29, z_fl + 0.88, mat_fab)
    # Seat cushions (split cleanly into 2 or 3 cushions for sofa, 1 for armchair)
    n_c = 3 if w >= 1.7 else (2 if w >= 1.2 else 1)
    cw = (w - 0.44 - (n_c - 1) * 0.02) / n_c
    for ci in range(n_c):
        ca0 = ac - hw + 0.22 + ci * (cw + 0.02)
        bm.add_box_frame(to_w, ca0, ca0 + cw, s0, s1, z_fl + 0.29, z_fl + 0.46, mat_fab)


def add_study_table_set(bm, to_w, ac, nc, L, W, z_fl, mats, with_lamps=True):
    """Long quarter-sawn oak library study table with 4-6 forest-green chairs & brass banker lamps."""
    oak = mats["oak_dark"]
    hl, hw = 0.5 * L, 0.5 * W
    # Table legs + apron + top (legs start cleanly at z_fl + 0.022 -> clear of rugs!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bm.add_box_frame(to_w, ac + sx * (hl - 0.14) - 0.045, ac + sx * (hl - 0.14) + 0.045,
                             nc + sy * (hw - 0.12) - 0.045, nc + sy * (hw - 0.12) + 0.045,
                             z_fl + 0.022, z_fl + 0.72, oak)
    bm.add_box_frame(to_w, ac - hl, ac + hl, nc - hw, nc + hw, z_fl + 0.728, z_fl + 0.78, oak)
    # Chairs along both long sides
    n_ch = max(2, int(L / 0.92))
    step = (L - 0.40) / n_ch
    for ci in range(n_ch):
        cx = ac - hl + 0.20 + (ci + 0.5) * step
        for sy in (-1, 1):
            cy = nc + sy * (hw + 0.28)
            bm.add_box_frame(to_w, cx - 0.21, cx + 0.21, cy - 0.20, cy + 0.20, z_fl + 0.42, z_fl + 0.48, mats["green_fabric"])
            for lx in (-0.17, 0.17):
                for ly in (-0.16, 0.16):
                    bm.add_box_frame(to_w, cx + lx - 0.02, cx + lx + 0.02, cy + ly - 0.02, cy + ly + 0.02, z_fl + 0.022, z_fl + 0.412, oak)
            by0, by1 = (cy + 0.16, cy + 0.22) if sy > 0 else (cy - 0.22, cy - 0.16)
            bm.add_box_frame(to_w, cx - 0.20, cx + 0.20, by0, by1, z_fl + 0.49, z_fl + 0.88, oak)
    # Classic brass & emerald-glass banker lamps centered on table (10mm clear above tabletop -> ZERO SAT!)
    if with_lamps:
        for lx in ([ac - hl * 0.42, ac + hl * 0.42] if L > 1.8 else [ac]):
            p = to_w(lx, nc, z_fl + 0.790)
            bm.add_cylinder(p, 0.09, z_fl + 0.790, z_fl + 0.82, 10, mats["brass"])
            bm.add_cylinder(p, 0.02, z_fl + 0.830, z_fl + 1.12, 8, mats["brass"])
            bm.add_box_frame(to_w, lx - 0.14, lx + 0.14, nc - 0.08, nc + 0.08, z_fl + 1.13, z_fl + 1.22, mats["green_fabric"])
            bm.add_box_frame(to_w, lx - 0.11, lx + 0.11, nc - 0.05, nc + 0.05, z_fl + 1.07, z_fl + 1.115, mats["lamp_shade"])


def add_dorm_bed(bm, to_w, a0, n0, along_a, z_fl, duvet_mat, mats):
    """Windsor Twin XL wooden dorm bed (2.05m x 1.00m) with mattress, cream sheet cuff, draped duvet & pillow."""
    oak = mats["oak_warm"]
    L, W = 2.04, 1.00
    a1 = a0 + (L if along_a else W)
    n1 = n0 + (W if along_a else L)
    # 4 bedposts + headboard + footboard
    bm.add_box_frame(to_w, a0, a0 + 0.06, n0, n1, z_fl + 0.008, z_fl + 0.96, oak)
    bm.add_box_frame(to_w, a1 - 0.06, a1, n0, n1, z_fl + 0.008, z_fl + 0.62, oak)
    bm.add_box_frame(to_w, a0 + 0.07, a1 - 0.07, n0 + 0.02, n1 - 0.02, z_fl + 0.36, z_fl + 0.46, oak)
    # Mattress (cream linen)
    bm.add_box_frame(to_w, a0 + 0.08, a1 - 0.08, n0 + 0.04, n1 - 0.04, z_fl + 0.468, z_fl + 0.64, mats["linen"])
    # Draped duvet covering lower 72% of bed (cleanly offset above mattress)
    if along_a:
        bm.add_box_frame(to_w, a0 + 0.56, a1 - 0.06, n0 + 0.02, n1 - 0.02, z_fl + 0.648, z_fl + 0.72, duvet_mat)
        # Pillow at head
        bm.add_box_frame(to_w, a0 + 0.12, a0 + 0.48, n0 + 0.14, n1 - 0.14, z_fl + 0.648, z_fl + 0.78, mats["linen"])
    else:
        bm.add_box_frame(to_w, a0 + 0.02, a1 - 0.02, n0 + 0.56, n1 - 0.06, z_fl + 0.648, z_fl + 0.72, duvet_mat)
        bm.add_box_frame(to_w, a0 + 0.14, a1 - 0.14, n0 + 0.12, n0 + 0.48, z_fl + 0.648, z_fl + 0.78, mats["linen"])


def add_dorm_desk(bm, to_w, ac, nc, facing_sgn, z_fl, mats):
    """Windsor oak student desk with pedestal drawers, chair & glowing study lamp."""
    oak = mats["oak_warm"]
    bm.add_box_frame(to_w, ac - 0.60, ac + 0.60, nc - 0.32, nc + 0.32, z_fl + 0.72, z_fl + 0.76, oak)
    bm.add_box_frame(to_w, ac - 0.58, ac - 0.22, nc - 0.30, nc + 0.30, z_fl + 0.008, z_fl + 0.712, oak)
    bm.add_box_frame(to_w, ac + 0.52, ac + 0.58, nc - 0.30, nc + 0.30, z_fl + 0.008, z_fl + 0.712, oak)
    # Desk chair
    cy = nc + facing_sgn * 0.46
    bm.add_box_frame(to_w, ac - 0.20, ac + 0.20, cy - 0.20, cy + 0.20, z_fl + 0.42, z_fl + 0.47, mats["oak_dark"])
    bm.add_box_frame(to_w, ac - 0.18, ac + 0.18, cy + facing_sgn * 0.16 - 0.03, cy + facing_sgn * 0.16 + 0.03, z_fl + 0.48, z_fl + 0.84, oak)
    for lx in (-0.16, 0.16):
        for ly in (-0.16, 0.16):
            bm.add_box_frame(to_w, ac + lx - 0.02, ac + lx + 0.02, cy + ly - 0.02, cy + ly + 0.02, z_fl + 0.008, z_fl + 0.415, oak)
    # Desk lamp (10mm clear above desk top -> ZERO SAT!)
    lp = to_w(ac - 0.42, nc - facing_sgn * 0.14, z_fl + 0.770)
    bm.add_cylinder(lp, 0.07, z_fl + 0.770, z_fl + 0.795, 8, mats["brass"])
    bm.add_cylinder(lp, 0.015, z_fl + 0.805, z_fl + 1.06, 6, mats["brass"])
    bm.add_cylinder(lp, 0.11, z_fl + 1.070, z_fl + 1.22, 10, mats["lamp_shade"])


def add_stair_flight(bm, to_w, a0, a1, n0, n1, z0, z1, n_steps, mats):
    """Quarter-sawn oak grand staircase flight with dark oak treads, risers & balusters (handles forward & return flights!)."""
    oak = mats["oak_dark"]
    da = (a1 - a0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        p_a = a0 + i * da
        p_b = a0 + (i + 1) * da
        sa0, sa1 = (p_a, p_b - 0.008) if p_b > p_a else (p_b + 0.008, p_a)
        sz1 = min(z1 - 0.014, z0 + (i + 1) * dz)
        bm.add_box_frame(to_w, sa0, sa1, n0, n1, max(z0 + 0.012, sz1 - dz - 0.14), sz1, oak)
    # Oak balustrade rails along both sides
    for rn in (n0 + 0.05, n1 - 0.05):
        for i in range(0, n_steps + 1, 2):
            ba = a0 + i * da
            bz = z0 + i * dz
            bm.add_box_frame(to_w, ba - 0.022, ba + 0.022, rn - 0.022, rn + 0.022, bz + 0.006, bz + 0.94, oak)
        _add_ridge_cap(bm, to_w(a0, rn, z0 + 0.95), to_w(a1, rn, z1 + 0.95), 0.036, 0.042, oak)


# =============================================================================
# FULL 5-LEVEL TUDOR INTERIORS (B, F01, F02, F03, F04) + NATIVE CYCLES LIGHTS
# =============================================================================
def build_interiors_and_site(buckets, mats, coll, root):
    bm_int = buckets["int"]
    bm_fix = buckets["fix"]
    bm_furn = buckets["furn"]
    bm_trim = buckets["trim"]
    bm_site = buckets["site"]

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS CHEVRON FLOOR SLABS & CEILINGS (ZERO EXTERIOR POKE-THROUGH!)
    # -------------------------------------------------------------------------
    # Central polygon (inset cleanly inside exterior walls!)
    c_poly = [
        (-8.00, -0.78), (8.00, -0.78),
        (2.80, -12.88), (-2.80, -12.88),
    ]
    # Wing slab polygons (start cleanly at wing centerline junction, zero overlap with central block!)
    def _wing_poly(side, t_max_out=6.03, t_max_ct=-6.03, stair_cut=False):
        if stair_cut and side == 1:
            return [
                (3.04, t_max_ct), (20.10, t_max_ct), (20.10, -2.18), (26.05, -2.18),
                (26.05, t_max_ct), (29.94, t_max_ct), (29.94, -5.18), (33.76, -5.18),
                (33.76, 5.18), (29.94, 5.18), (29.94, t_max_out), (3.04, t_max_out)
            ]
        return [
            (3.04, t_max_ct), (29.94, t_max_ct), (29.94, -5.18), (33.76, -5.18),
            (33.76, 5.18), (29.94, 5.18), (29.94, t_max_out), (3.04, t_max_out)
        ]

    # Exact central core octagon meeting s = 3.015 on BOTH East & West wings cleanly inset 25mm inside walls!
    e_ct = wing_to_uv(1, 3.015, -6.00)
    e_out = wing_to_uv(1, 3.015, 6.00)
    w_out = wing_to_uv(-1, 3.015, 6.00)
    w_ct = wing_to_uv(-1, 3.015, -6.00)
    core_poly = [
        (-6.04, -0.49), (6.04, -0.49),
        (7.86, -0.81), e_out, e_ct,
        (2.78, -12.83), (-2.78, -12.83),
        w_ct, w_out, (-7.86, -0.81),
    ]

    # Floor slab schedule: 14cm floor slab top at z_fl; ceiling slab 4cm thick ending at z_cl (>=10cm plenum gap!)
    levels = [
        (Z_B_FL, 0.16, mats["concrete"],   mats["concrete"],    mats["concrete"],    Z_B_CEIL),
        (Z_F1,   0.14, mats["mosaic_tex"], mats["slate_floor"], mats["oak_warm"],    Z_F1_CEIL),
        (Z_F2,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      Z_F2_CEIL),
        (Z_F3,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      Z_F3_CEIL),
        (Z_F4,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      None),
    ]
    for z_fl, th, m_core, m_w, m_e, z_cl in levels:
        # Floor slabs (top at z_fl) — for F04 narrow width cleanly inside steep slate roof!
        if z_fl == Z_F4:
            ec4 = wing_to_uv(1, 2.96, -4.05); eo4 = wing_to_uv(1, 2.96, 4.05)
            wo4 = wing_to_uv(-1, 2.96, 4.05); wc4 = wing_to_uv(-1, 2.96, -4.05)
            c4 = [(-4.60, -2.00), (4.60, -2.00), eo4, ec4, (2.10, -11.20), (-2.10, -11.20), wc4, wo4]
            bm_int.add_prism((c4, uv_to_world), z_fl - th, z_fl, m_core)
            for side in (-1, 1):
                if side == 1:
                    wp4 = [
                        (3.04, -4.05), (20.10, -4.05), (20.10, -2.18), (26.05, -2.18),
                        (26.05, -4.05), (33.76, -4.05), (33.76, 4.05), (3.04, 4.05)
                    ]
                else:
                    wp4 = [(3.04, -4.05), (33.76, -4.05), (33.76, 4.05), (3.04, 4.05)]
                bm_int.add_prism((wp4, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), z_fl - th, z_fl, m_w)
            c4c = [(-3.40, -3.20), (3.40, -3.20), wing_to_uv(1, 2.96, 2.65), wing_to_uv(1, 2.96, -2.65),
                   (1.40, -9.80), (-1.40, -9.80), wing_to_uv(-1, 2.96, -2.65), wing_to_uv(-1, 2.96, 2.65)]
            bm_int.add_prism((c4c, uv_to_world), 13.75, 13.86, mats["plaster"])
            for side in (-1, 1):
                wpc = [(3.04, -2.65), (33.76, -2.65), (33.76, 2.65), (3.04, 2.65)]
                bm_int.add_prism((wpc, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), 13.75, 13.86, mats["plaster"])
        else:
            bm_int.add_prism((core_poly, uv_to_world), z_fl - th, z_fl, m_core)
            need_fl_cut = z_fl in (Z_F2, Z_F3)
            for side, m_wng in ((-1, m_w), (1, m_e)):
                wp = _wing_poly(side, stair_cut=need_fl_cut)
                bm_int.add_prism((wp, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), z_fl - th, z_fl, m_wng)
            # Clean downward-facing plaster ceiling slabs strictly below floor plenum (>=10cm clear!)
            if z_cl is not None:
                need_cl_cut = z_cl in (Z_F1_CEIL, Z_F2_CEIL, Z_F3_CEIL)
                bm_int.add_prism((core_poly, uv_to_world), z_cl - 0.04, z_cl, mats["plaster"])
                for side in (-1, 1):
                    bm_int.add_prism((_wing_poly(side, stair_cut=need_cl_cut), lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)),
                                     z_cl - 0.04, z_cl, mats["plaster"])

    # Basement foundation perimeter walls (stop at -0.115 >=15mm clear of brick z0=-0.10 + non-overlapping 135-deg corner piers!)
    bm_int.add_box_frame(uv_to_world, -6.08, 6.08, -0.46, -0.10, Z_B_FL + 0.012, -0.115, mats["plaster"])
    bm_int.add_box_frame(uv_to_world, -2.54, 2.54, -13.20, -12.86, Z_B_FL + 0.012, -0.115, mats["plaster"])
    # Continuous dark-oak chair-rail trim sealing Z=-0.115..-0.10 joint cleanly inside North & South basement walls
    bm_int.add_box_frame(uv_to_world, -6.06, 6.06, -0.53, -0.472, -0.16, -0.04, mats["oak_dark"])
    bm_int.add_box_frame(uv_to_world, -2.52, 2.52, -12.848, -12.796, -0.16, -0.04, mats["oak_dark"])
    for sx in (-1, 1):
        # Seal South & North 135-deg basement miter corners cleanly (zero XY overlap with perimeter walls!)
        bm_int.add_box_frame(uv_to_world, sx * 2.86 - 0.28, sx * 2.86 + 0.28, -13.26, -12.76, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
        bm_int.add_box_frame(uv_to_world, sx * 6.38 - 0.26, sx * 6.38 + 0.26, -0.82, -0.34, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    for side in (-1, 1):
        def _bw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        bm_int.add_box_frame(_bw, 3.20, 33.74, 6.06, 6.40, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 3.20, 33.74, -6.40, -6.06, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 33.78, 34.14, -6.04, 6.04, Z_B_FL + 0.012, -0.115, mats["plaster"])
        # Continuous dark-oak chair-rail trim sealing Z=-0.115..-0.10 basement wall joint!
        bm_int.add_box_frame(_bw, 3.22, 33.72, 5.98, 6.048, -0.16, -0.04, mats["oak_dark"])
        bm_int.add_box_frame(_bw, 3.22, 33.72, -6.048, -5.98, -0.16, -0.04, mats["oak_dark"])

    # -------------------------------------------------------------------------
    # 2. 1st FLOOR (Z_F1 = 1.22m) — GRAND HISTORIC TUDOR PUBLIC SPACES (A2SO4)
    # -------------------------------------------------------------------------
    # A. CENTRAL HISTORIC TUDOR LOBBY (U = -6..+6, V = -12.8..-0.5)
    # Coffered quarter-sawn oak ceiling beams across Lobby (exact architectural spans, zero floating ends!)
    for vb, ub_span in [(-2.4, 5.80), (-5.0, 5.30), (-7.6, 5.30), (-10.2, 4.60)]:
        bm_int.add_box_frame(uv_to_world, -ub_span, ub_span, vb - 0.14, vb + 0.14, Z_F1_CEIL - 0.36, Z_F1_CEIL - 0.215, mats["oak_dark"])
    for ub in [-2.8, 0.0, 2.8]:
        bm_int.add_box_frame(uv_to_world, ub - 0.12, ub + 0.12, -12.75, -0.55, Z_F1_CEIL - 0.20, Z_F1_CEIL - 0.055, mats["oak_dark"])
    # Hanging Tudor Brass Chandeliers in Central Lobby bays
    for cv in (-3.7, -6.3, -8.9):
        cp = uv_to_world(0.0, cv, Z_F1_CEIL - 0.06)
        bm_fix.add_cylinder(cp, 0.018, Z_F1_CEIL - 0.88, Z_F1_CEIL - 0.06, 8, mats["brass"])
        bm_fix.add_cylinder(cp, 0.38, Z_F1_CEIL - 0.94, Z_F1_CEIL - 0.89, 12, mats["brass"])
        for ai in range(6):
            ang = ai * math.pi / 3.0
            lp = cp + Vector((0.36 * math.cos(ang), 0.36 * math.sin(ang), 0.0))
            bm_fix.add_cylinder(lp, 0.045, Z_F1_CEIL - 0.88, Z_F1_CEIL - 0.72, 8, mats["lamp_shade"])
    # Quarter-sawn oak 135-deg corner pilasters sealing the South Lobby-to-Wing wall miters across F01, F02 & F03!
    for sx in (-1, 1):
        for (zf_p, zc_p) in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(uv_to_world, sx * 2.85 - 0.22, sx * 2.85 + 0.22,
                                 -13.18, -12.78, zf_p + 0.012, zc_p - 0.055, mats["oak_dark"])

    # Quarter-sawn oak wainscoting with molded cap rail on North Lobby piers
    for sx in (-1, 1):
        wa, wb = (1.65, 3.35) if sx > 0 else (-3.35, -1.65)
        bm_int.add_box_frame(uv_to_world, wa, wb, -0.52, -0.45, Z_F1 + 0.012, Z_F1 + 1.12, mats["oak_dark"])
        bm_int.add_box_frame(uv_to_world, wa - 0.03, wb + 0.03, -0.56, -0.44, Z_F1 + 1.13, Z_F1 + 1.20, mats["oak_dark"])
    # Carved Indiana Limestone Lobby Fireplace on West-central Lobby pier (facing East into Lobby!)
    bm_int.add_box_frame(uv_to_world, -6.20, -5.35, -8.40, -4.60, Z_F1 + 0.01, Z_F1_CEIL - 0.055, mats["plaster"])
    add_fireplace(bm_trim, bm_furn, lambda a, n, z: uv_to_world(n, a, z),
                  -6.50, -5.35, +1.0, Z_F1, mats, with_art=True)

    # Lobby Persian Rug (centered on N-S axis, offset +10mm above mosaic floor!)
    rp0, rp1, rp2, rp3 = (uv_to_world(-2.4, -9.2, Z_F1 + 0.010), uv_to_world(2.4, -9.2, Z_F1 + 0.010),
                          uv_to_world(2.4, -4.0, Z_F1 + 0.010), uv_to_world(-2.4, -4.0, Z_F1 + 0.010))
    bm_furn.add_uv_panel(rp0, rp1, rp2, rp3, mats["rug_tex"])
    # Lobby Chesterfield oxblood sofas, coffee table, reception desk & built-in oak bookcases
    add_sofa(bm_furn, uv_to_world, 0.0, -4.55, 2.25, 0.92, -1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, uv_to_world, 0.0, -8.65, 2.25, 0.92, +1.0, Z_F1, mats["oxblood"], mats)
    # Coffee table in center of rug (legs start at Z_F1 + 0.022 clear of rug!)
    bm_furn.add_box_frame(bm_furn_tw := uv_to_world, -0.82, 0.82, -7.05, -6.15, Z_F1 + 0.42, Z_F1 + 0.48, mats["oak_dark"])
    for lx in (-0.70, 0.70):
        for ly in (-6.95, -6.25):
            bm_furn.add_box_frame(uv_to_world, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1 + 0.022, Z_F1 + 0.412, mats["oak_dark"])
    # Tudor oak reception desk on East side of Lobby with brass banker lamp & sign-in register
    bm_furn.add_box_frame(uv_to_world, 3.85, 4.95, -5.85, -3.65, Z_F1 + 0.012, Z_F1 + 1.06, mats["oak_dark"])
    bm_furn.add_box_frame(uv_to_world, 3.78, 5.02, -5.92, -3.58, Z_F1 + 1.072, Z_F1 + 1.13, mats["limestone"])
    lp_rec = uv_to_world(4.35, -4.15, Z_F1 + 1.142)
    bm_furn.add_cylinder(lp_rec, 0.09, Z_F1 + 1.142, Z_F1 + 1.17, 10, mats["brass"])
    bm_furn.add_cylinder(lp_rec, 0.02, Z_F1 + 1.18, Z_F1 + 1.46, 8, mats["brass"])
    bm_furn.add_box_frame(uv_to_world, 4.21, 4.49, -4.23, -4.07, Z_F1 + 1.47, Z_F1 + 1.56, mats["green_fabric"])
    bm_furn.add_box_frame(uv_to_world, 4.18, 4.56, -5.25, -4.80, Z_F1 + 1.142, Z_F1 + 1.18, mats["oxblood"])  # Guest ledger
    # Built-in Lobby Oak Bookcases flanking South Courtyard doorway (cleanly clear of corner pilasters at +/-2.63!)
    add_bookcase(bm_furn, uv_to_world, -2.56, -1.16, -12.82, -12.42, Z_F1 + 0.01, Z_F1 + 2.35, mats)
    add_bookcase(bm_furn, uv_to_world, 1.16, 2.56, -12.82, -12.42, Z_F1 + 0.01, Z_F1 + 2.35, mats)

    # Grand Oak Staircase rising cleanly through open stairwell from F01 -> F02 -> F03 -> F04 inside East Stair Core!
    def _etw(a, n, z):
        return wing_to_world(1, a, n, z)
    def _wtw(a, n, z):
        return wing_to_world(-1, a, n, z)
    stair_flights = [(Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4)]
    prev_mid = Z_F1
    for fi, (zf_lo, zf_hi) in enumerate(stair_flights):
        zm = 0.5 * (zf_lo + zf_hi)
        add_stair_flight(bm_int, _etw, 20.4, 24.4, -5.50, -4.05, zf_lo, zm, 10, mats)
        bm_int.add_box_frame(_etw, 24.42, 25.85, -5.60, -2.35, zm - 0.14, zm, mats["oak_dark"])
        # Continuous stacked structural oak columns from 1F floor -> mid-landing 1 -> mid-landing 2 -> mid-landing 3!
        for ps in (24.52, 25.75):
            for pt in (-5.50, -2.45):
                bm_int.add_box_frame(_etw, ps - 0.07, ps + 0.07, pt - 0.07, pt + 0.07, prev_mid + 0.012, zm - 0.15, mats["oak_dark"])
        # Mid-landing guardrail
        bm_int.add_box_frame(_etw, 24.45, 25.82, -2.42, -2.34, zm + 0.88, zm + 0.94, mats["oak_dark"])
        add_stair_flight(bm_int, _etw, 24.4, 20.4, -3.85, -2.40, zm, zf_hi, 10, mats)
        # Stairwell perimeter safety guardrail along corridor edge t=-2.12 on F02, F03 & F04!
        bm_int.add_box_frame(_etw, 20.14, 26.02, -2.14, -2.06, zf_hi + 0.88, zf_hi + 0.95, mats["oak_dark"])
        for bs in [20.20, 21.65, 23.10, 24.55, 25.96]:
            bm_int.add_box_frame(_etw, bs - 0.03, bs + 0.03, -2.13, -2.07, zf_hi + 0.012, zf_hi + 0.87, mats["oak_dark"])
        prev_mid = zm

    # B. 1F WEST WING — COLONNADED SLATE-FLOOR STUDY HALL (FORMER DINING ROOM, A2SO4!)
    # Spans s = 2.0 .. 18.4, t = -2.2 .. +6.0 (entire NW sunlit wing!)
    # Partition separating Study Hall from courtyard-side corridor/offices at t = -2.30 (with 2 arched doorways!)
    bm_int.add_box_frame(_wtw, 3.05, 8.20, -2.42, -2.18, Z_F1 + 0.01, Z_F1_CEIL - 0.01, mats["plaster"])
    bm_int.add_box_frame(_wtw, 10.10, 18.40, -2.42, -2.18, Z_F1 + 0.01, Z_F1_CEIL - 0.01, mats["plaster"])
    # End partition at s = 18.60 separating Study Hall from SW Wing 1F resident suites (cleanly sealed to inner wall!)
    bm_int.add_box_frame(_wtw, 18.55, 18.78, -2.17, 6.02, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    # Framed Shealy Hall architectural print + wainscot on Study Hall far end wall
    bm_furn.add_box_frame(_wtw, 18.47, 18.53, 1.50, 3.10, Z_F1 + 1.50, Z_F1 + 2.66, mats["oak_dark"])
    sp0, sp1 = _wtw(18.455, 3.00, Z_F1 + 1.58), _wtw(18.455, 1.60, Z_F1 + 1.58)
    sp2, sp3 = _wtw(18.455, 1.60, Z_F1 + 2.58), _wtw(18.455, 3.00, Z_F1 + 2.58)
    bm_furn.add_uv_panel(sp0, sp1, sp2, sp3, mats["art_tex"])
    # Iconic Quarter-Sawn Oak Colonnade Piers + Overhead Tudor Ceiling Tie-Beams (10-15mm clean vertical gaps!)
    for sc in [4.2, 7.6, 11.0, 14.4, 17.4]:
        # Sculpted oak square colonnade columns along t = +0.55
        bm_int.add_box_frame(_wtw, sc - 0.24, sc + 0.24, 0.30, 0.78, Z_F1 + 0.012, Z_F1 + 0.42, mats["limestone"])
        bm_int.add_box_frame(_wtw, sc - 0.19, sc + 0.19, 0.35, 0.73, Z_F1 + 0.432, Z_F1_CEIL - 0.54, mats["oak_dark"])
        bm_int.add_box_frame(_wtw, sc - 0.26, sc + 0.26, 0.28, 0.80, Z_F1_CEIL - 0.528, Z_F1_CEIL - 0.425, mats["oak_dark"])
        # Transverse Tudor ceiling beam spanning t = -2.14 .. +6.00 cleanly ABOVE longitudinal beam!
        bm_int.add_box_frame(_wtw, sc - 0.14, sc + 0.14, -2.14, 6.00, Z_F1_CEIL - 0.215, Z_F1_CEIL - 0.055, mats["oak_dark"])
    # Longitudinal colonnade architrave beam connecting piers (cleanly between capital and transverse beams!)
    bm_int.add_box_frame(_wtw, 3.10, 18.50, 0.38, 0.70, Z_F1_CEIL - 0.412, Z_F1_CEIL - 0.23, mats["oak_dark"])
    # Built-in Oak Bookcases along inner Study Hall wall (t = -2.16 .. -1.72)
    add_bookcase(bm_furn, _wtw, 3.60, 7.80, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    add_bookcase(bm_furn, _wtw, 10.60, 14.80, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    add_bookcase(bm_furn, _wtw, 15.10, 18.20, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    # 4 Grand Oak Study Tables with Forest-Green Chairs & Emerald Brass Banker Lamps!
    for sc in [5.4, 9.2, 13.0, 16.4]:
        add_study_table_set(bm_furn, _wtw, sc, 3.35, 2.50, 1.15, Z_F1, mats, with_lamps=True)
    # Sunlit NW Polygonal Bay Window Reading Nook (two oxblood wingback chairs + round side table!)
    add_sofa(bm_furn, _wtw, -0.75, 5.75, 0.92, 0.86, -1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, _wtw, 0.85, 5.75, 0.92, 0.86, -1.0, Z_F1, mats["oxblood"], mats)

    # C. 1F EAST WING — HISTORIC TUDOR PARLOR & MUSIC LOUNGE (s = 3.0 .. 18.5, t = -2.2 .. +6.0)
    # Partition walls (stop cleanly below ceiling at Z_F1_CEIL - 0.055, sealed tightly at corner!)
    bm_int.add_box_frame(_etw, 3.08, 8.20, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_etw, 10.10, 18.52, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_etw, 18.54, 18.78, -2.42, 6.02, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    # Parlor coffered beams
    for sc in [5.0, 9.0, 13.0, 17.0]:
        bm_int.add_box_frame(_etw, sc - 0.13, sc + 0.13, -2.14, 6.00, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.055, mats["oak_dark"])
    # Second Carved Indiana Limestone Fireplace on Parlor end wall (s = 18.53, facing West into Parlor!)
    add_fireplace(bm_trim, bm_furn, lambda a, n, z: _etw(n, a, z), 2.10, 18.53, -1.0, Z_F1, mats, with_art=True)
    # Parlor Persian Rugs + Chesterfield Sofas + Grounded Coffee Table + Articulated Upright Oak Piano!
    for sc in [7.2, 13.8]:
        q0, q1, q2, q3 = (_etw(sc - 2.3, -0.3, Z_F1 + 0.010), _etw(sc + 2.3, -0.3, Z_F1 + 0.010),
                          _etw(sc + 2.3, 4.3, Z_F1 + 0.010), _etw(sc - 2.3, 4.3, Z_F1 + 0.010))
        bm_furn.add_uv_panel(q0, q1, q2, q3, mats["rug_tex"])
    add_sofa(bm_furn, _etw, 13.8, 0.35, 2.25, 0.92, +1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, _etw, 13.8, 3.85, 2.25, 0.92, -1.0, Z_F1, mats["green_fabric"], mats)
    # Grounded Parlor Coffee Table (4 oak legs cleanly reaching rug!)
    bm_furn.add_box_frame(_etw, 13.0, 14.6, 1.65, 2.55, Z_F1 + 0.42, Z_F1 + 0.48, mats["oak_dark"])
    for lx in (13.12, 14.48):
        for ly in (1.76, 2.44):
            bm_furn.add_box_frame(_etw, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1 + 0.022, Z_F1 + 0.410, mats["oak_dark"])
    # Articulated Upright Tudor Dark-Oak Piano (white & black keys, brass pedals, music rack & 4-legged bench!)
    bm_furn.add_box_frame(_etw, 4.65, 6.25, -2.12, -1.64, Z_F1 + 0.012, Z_F1 + 1.32, mats["oak_dark"])
    bm_furn.add_box_frame(_etw, 4.72, 6.18, -1.63, -1.32, Z_F1 + 0.68, Z_F1 + 0.78, mats["oak_dark"])
    bm_furn.add_box_frame(_etw, 4.80, 6.10, -1.62, -1.36, Z_F1 + 0.79, Z_F1 + 0.825, mats["linen"])  # White keys
    for ki in range(14):
        if ki % 7 in (2, 6):
            continue
        kx = 4.86 + ki * 0.084
        bm_furn.add_box_frame(_etw, kx, kx + 0.036, -1.60, -1.46, Z_F1 + 0.835, Z_F1 + 0.858, mats["bronze"])  # Black sharp keys
    for px in (5.34, 5.45, 5.56):
        bm_furn.add_box_frame(_etw, px - 0.018, px + 0.018, -1.62, -1.52, Z_F1 + 0.06, Z_F1 + 0.10, mats["brass"])  # Pedals
    # Grounded 4-legged piano bench
    bm_furn.add_box_frame(_etw, 5.05, 5.85, -1.12, -0.76, Z_F1 + 0.44, Z_F1 + 0.50, mats["oak_dark"])
    for lx in (5.12, 5.78):
        for ly in (-1.06, -0.82):
            bm_furn.add_box_frame(_etw, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_F1 + 0.012, Z_F1 + 0.430, mats["oak_dark"])
    add_bookcase(bm_furn, _etw, 10.60, 14.40, -2.16, -1.72, Z_F1 + 0.012, Z_F1 + 2.40, mats)

    # -------------------------------------------------------------------------
    # 3. 2nd & 3rd FLOORS (Z_F2=4.85m, Z_F3=7.92m) — ORIEL LOUNGE, CORRIDORS,
    #    WINDSOR SINGLE & DOUBLE STUDENT ROOMS, AND COMMUNITY BATH SUITES!
    # -------------------------------------------------------------------------
    for fl_idx, (zf, zc) in enumerate([(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]):
        # A. Central Oriel Study Lounge (U = -6..+6, V = -8.2..-0.5, opening into 2-story North Limestone Oriel!)
        # Partition wall behind lounge forming corridor along V = -8.6..-12.6
        bm_int.add_box_frame(uv_to_world, -5.80, -1.35, -8.35, -8.15, zf + 0.01, zc - 0.01, mats["plaster"])
        bm_int.add_box_frame(uv_to_world, 1.35, 5.80, -8.35, -8.15, zf + 0.01, zc - 0.01, mats["plaster"])
        # Persian rug + central study table + armchairs + bookshelves + sunlit oriel window seat!
        o0, o1, o2, o3 = (uv_to_world(-2.8, -6.8, zf + 0.010), uv_to_world(2.8, -6.8, zf + 0.010),
                          uv_to_world(2.8, -2.2, zf + 0.010), uv_to_world(-2.8, -2.2, zf + 0.010))
        bm_furn.add_uv_panel(o0, o1, o2, o3, mats["rug_tex"])
        add_study_table_set(bm_furn, uv_to_world, 0.0, -4.50, 2.60, 1.15, zf, mats, with_lamps=True)
        add_sofa(bm_furn, uv_to_world, -4.25, -4.50, 1.05, 0.90, +1.0, zf, mats["oxblood"], mats)
        add_sofa(bm_furn, uv_to_world, 4.25, -4.50, 1.05, 0.90, -1.0, zf, mats["green_fabric"], mats)
        # Oriel window cushion bench inside cantilevered bay!
        bm_furn.add_box_frame(uv_to_world, -1.30, 1.30, -0.40, 0.56, zf + 0.01, zf + 0.44, mats["oak_dark"])
        bm_furn.add_box_frame(uv_to_world, -1.24, 1.24, -0.36, 0.52, zf + 0.45, zf + 0.54, mats["oxblood"])
        add_bookcase(bm_furn, uv_to_world, -5.40, -1.80, -8.13, -7.75, zf + 0.01, zf + 2.25, mats)
        add_bookcase(bm_furn, uv_to_world, 1.80, 5.40, -8.13, -7.75, zf + 0.01, zf + 2.25, mats)

        # B. Double-Loaded Chevron Residential Wing Corridors & Furnished Student Rooms (Both Wings!)
        for side in (-1, 1):
            def _ftw(a, n, z, _s=side):
                return wing_to_world(_s, a, n, z)
            # Corridor walls at t = -1.05 and t = +1.05 (enclose starting wall at s=3.4 so first rooms are 100% private!)
            bm_int.add_box_frame(_ftw, 3.31, 3.49, 1.18, 5.96, zf + 0.012, zc - 0.055, mats["plaster"])
            bm_int.add_box_frame(_ftw, 3.31, 3.49, -5.96, -1.18, zf + 0.012, zc - 0.055, mats["plaster"])
            room_bays = [(3.4, 8.6), (8.6, 13.8), (13.8, 19.0), (19.0, 25.4), (25.4, 30.0)]
            for r_i, (sa, sb) in enumerate(room_bays):
                # Transverse room dividing walls (stop 14mm clear of corridor & outer walls -> ZERO SAT!)
                bm_int.add_box_frame(_ftw, sb - 0.09, sb + 0.09, 1.18, 5.96, zf + 0.012, zc - 0.055, mats["plaster"])
                if not (side == 1 and r_i == 3):  # Keep stair core open on East wing courtyard side s=19..26
                    bm_int.add_box_frame(_ftw, sb - 0.09, sb + 0.09, -5.96, -1.18, zf + 0.012, zc - 0.055, mats["plaster"])
                # Corridor walls with open/paneled door framing (12mm horizontal jamb clearance -> ZERO SAT!)
                dc_s = sa + 1.25
                for ct_s in (-1, 1):
                    if side == 1 and ct_s == -1 and r_i == 3:
                        continue  # Stair hall opening
                    t0, t1 = (1.02, 1.15) if ct_s > 0 else (-1.15, -1.02)
                    bm_int.add_box_frame(_ftw, sa + 0.04, dc_s - 0.49, t0, t1, zf + 0.012, zc - 0.055, mats["plaster"])
                    bm_int.add_box_frame(_ftw, dc_s + 0.49, sb - 0.11, t0, t1, zf + 0.012, zc - 0.055, mats["plaster"])
                    bm_int.add_box_frame(_ftw, dc_s - 0.475, dc_s + 0.475, t0, t1, zf + 2.14, zc - 0.055, mats["plaster"])
                    if r_i > 0:
                        bm_fix.add_box_frame(_ftw, dc_s - 0.45, dc_s + 0.45, t0 + 0.02, t1 - 0.02, zf + 0.012, zf + 2.12, mats["oak_dark"])

                # Furnish Showcase Windsor Double & Single Rooms (r_i == 0, 1, 2 on outer & courtyard sides!)
                if r_i in (0, 1, 2):
                    # Outer (+t) Windsor Double Room (11'4" x 16'3.5" -> 5.0m x 4.8m!)
                    add_dorm_bed(bm_furn, _ftw, sa + 0.35, 3.85, True, zf, mats["duvet_navy"], mats)
                    add_dorm_bed(bm_furn, _ftw, sb - 2.35, 3.85, True, zf, mats["duvet_burgundy"], mats)
                    add_dorm_desk(bm_furn, _ftw, sa + 1.35, 1.65, +1.0, zf, mats)
                    add_dorm_desk(bm_furn, _ftw, sb - 1.35, 1.65, +1.0, zf, mats)
                    # Oak dresser between beds
                    bm_furn.add_box_frame(_ftw, 0.5 * (sa + sb) - 0.42, 0.5 * (sa + sb) + 0.42,
                                          5.20, 5.72, zf + 0.01, zf + 0.92, mats["oak_warm"])
                    # Courtyard (-t) Windsor Single Room (8'7" x 17'10")
                    add_dorm_bed(bm_furn, _ftw, sa + 0.45, -5.45, True, zf,
                                 mats["duvet_burgundy"] if (r_i + fl_idx) % 2 == 0 else mats["duvet_navy"], mats)
                    add_dorm_desk(bm_furn, _ftw, sb - 1.40, -1.70, -1.0, zf, mats)
                    bm_furn.add_box_frame(_ftw, sa + 0.45, sa + 1.25, -2.10, -1.55, zf + 0.01, zf + 0.92, mats["oak_warm"])

            # C. Community Restroom & Shower Suite (West Wing, s = 19.0 .. 25.4, t = 1.18 .. 5.95!)
            if side == -1:
                bm_fix.add_box_frame(_ftw, 19.12, 25.28, 1.18, 5.92, zf + 0.010, zf + 0.026, mats["bath_tile"])
                bm_fix.add_box_frame(_ftw, 19.35, 22.85, 1.24, 1.88, zf + 0.036, zf + 0.84, mats["oak_dark"])
                bm_fix.add_box_frame(_ftw, 19.30, 22.90, 1.22, 1.92, zf + 0.85, zf + 0.91, mats["limestone"])
                # Continuous bronze-framed reflective mirror wall (clean, zero wall notch!)
                bm_fix.add_box_frame(_ftw, 19.38, 22.82, 1.18, 1.22, zf + 1.16, zf + 2.08, mats["bronze"])
                bm_fix.add_box_frame(_ftw, 19.44, 22.76, 1.23, 1.255, zf + 1.21, zf + 2.03, mats["mirror"])
                for sk_s in [19.95, 21.10, 22.25]:
                    # Recessed porcelain sink rim + dark chrome drain center (>=10mm clear & thick -> ZERO SAT!) + curved chrome gooseneck faucet + soap dispenser
                    bm_fix.add_cylinder(_ftw(sk_s, 1.58, zf + 0.922), 0.23, zf + 0.922, zf + 0.948, 14, mats["porcelain"])
                    bm_fix.add_cylinder(_ftw(sk_s, 1.58, zf + 0.958), 0.14, zf + 0.958, zf + 0.970, 12, mats["chrome"])
                    bm_fix.add_cylinder(_ftw(sk_s, 1.34, zf + 0.922), 0.022, zf + 0.922, zf + 1.07, 8, mats["chrome"])
                    bm_fix.add_box_frame(_ftw, sk_s - 0.018, sk_s + 0.018, 1.34, 1.48, zf + 1.04, zf + 1.07, mats["chrome"])
                    bm_fix.add_cylinder(_ftw(sk_s + 0.30, 1.36, zf + 0.922), 0.035, zf + 0.922, zf + 1.04, 8, mats["brass"])
                # Paper towel dispenser on end wall
                bm_fix.add_box_frame(_ftw, 25.12, 25.26, 1.60, 1.98, zf + 1.20, zf + 1.64, mats["chrome"])
                for st_i, st_s in enumerate([19.4, 20.6, 21.8, 23.0, 24.2]):
                    bm_fix.add_box_frame(_ftw, st_s, st_s + 0.06, 4.35, 5.88, zf + 0.036, zf + 2.12, mats["limestone"])
                    if st_i < 2:
                        bm_fix.add_box_frame(_ftw, st_s + 0.35, st_s + 0.80, 5.52, 5.84, zf + 0.036, zf + 0.84, mats["porcelain"])
                        bm_fix.add_cylinder(_ftw(st_s + 0.58, 5.30, zf + 0.036), 0.19, zf + 0.036, zf + 0.42, 12, mats["porcelain"])
                    else:
                        bm_fix.add_cylinder(_ftw(st_s + 0.60, 5.58, zf + 1.98), 0.09, zf + 1.98, zf + 2.02, 10, mats["chrome"])
                        bm_fix.add_cylinder(_ftw(st_s + 0.60, 5.80, zf + 1.15), 0.06, zf + 1.15, zf + 1.24, 8, mats["chrome"])

    # -------------------------------------------------------------------------
    # 4. 4th FLOOR (Z_F4 = 11.00m) — ATTIC DORMER QUIET LOUNGE & STUDY SUITES
    # -------------------------------------------------------------------------
    # Knee walls cleanly inside sloped roof at t = +/-3.90m (Z_F4+0.012 .. 12.40 -> ZERO SAT with slate roof!)
    for side in (-1, 1):
        def _f4tw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        bm_int.add_box_frame(_f4tw, 3.08, 33.70, 3.84, 3.98, Z_F4 + 0.012, 12.40, mats["plaster"])
        bm_int.add_box_frame(_f4tw, 3.08, 33.70, -3.98, -3.84, Z_F4 + 0.012, 12.40, mats["plaster"])
        for sc in [7.8, 13.8, 22.8]:
            add_dorm_desk(bm_furn, _f4tw, sc, -3.10, +1.0, Z_F4, mats)
            add_dorm_bed(bm_furn, _f4tw, sc - 1.0, 2.65, True, Z_F4, mats["duvet_navy"], mats)
    add_study_table_set(bm_furn, uv_to_world, 0.0, -5.80, 2.40, 1.10, Z_F4, mats, with_lamps=True)
    # Open oak bookcases facing SOUTH (-V) toward study table & camera so colorful book rows shine!
    add_bookcase(bm_furn, uv_to_world, -3.80, -1.20, -1.85, -2.20, Z_F4 + 0.012, Z_F4 + 2.15, mats)
    add_bookcase(bm_furn, uv_to_world, 1.20, 3.80, -1.85, -2.20, Z_F4 + 0.012, Z_F4 + 2.15, mats)

    # -------------------------------------------------------------------------
    # 5. BASEMENT (Z_B_FL = -2.41m) — WINDSOR UNDERGROUND TUNNEL HUB,
    #    STUDENT REC LOUNGE & RESIDENT LAUNDRY ROOM!
    # -------------------------------------------------------------------------
    # Arched brick-trimmed tunnel portal (piers stop cleanly below lintel -> ZERO SAT!)
    bm_int.add_box_frame(uv_to_world, -2.65, -1.35, -12.78, -12.10, Z_B_FL + 0.012, Z_B_FL + 2.43, mats["brick"])
    bm_int.add_box_frame(uv_to_world, 1.35, 2.65, -12.78, -12.10, Z_B_FL + 0.012, Z_B_FL + 2.43, mats["brick"])
    bm_int.add_box_frame(uv_to_world, -2.65, 2.65, -12.78, -12.10, Z_B_FL + 2.45, Z_B_CEIL - 0.055, mats["brick"])
    # Packed "WINDSOR TUNNELS" directional sign (properly left-to-right facing North into Rec Lounge!)
    bm_fix.add_box_frame(uv_to_world, -1.32, 1.32, -12.08, -12.02, Z_B_FL + 2.52, Z_B_FL + 3.16, mats["bronze"])
    ts0, ts1 = uv_to_world(1.26, -12.005, Z_B_FL + 2.56), uv_to_world(-1.26, -12.005, Z_B_FL + 2.56)
    ts2, ts3 = uv_to_world(-1.26, -12.005, Z_B_FL + 3.12), uv_to_world(1.26, -12.005, Z_B_FL + 3.12)
    bm_fix.add_uv_panel(ts0, ts1, ts2, ts3, mats["tunnel_sign_tex"])
    # Dark oak underground tunnel double doors recessed inside brick portal!
    bm_fix.add_box_frame(uv_to_world, -1.30, -0.02, -12.76, -12.66, Z_B_FL + 0.012, Z_B_FL + 2.40, mats["door_oak"])
    bm_fix.add_box_frame(uv_to_world, 0.02, 1.30, -12.76, -12.66, Z_B_FL + 0.012, Z_B_FL + 2.40, mats["door_oak"])
    for sx in (-1, 1):
        bm_fix.add_box_frame(uv_to_world, sx * 0.10 - 0.018, sx * 0.10 + 0.018, -12.64, -12.58, Z_B_FL + 0.95, Z_B_FL + 1.22, mats["brass"])

    # B. Basement Student Rec Lounge (billiards table w/ billiard balls + cue rack + sofas + kitchenette)
    bm_furn.add_box_frame(uv_to_world, -1.35, 1.35, -7.25, -5.75, Z_B_FL + 0.72, Z_B_FL + 0.84, mats["oak_dark"])
    bm_furn.add_box_frame(uv_to_world, -1.20, 1.20, -7.10, -5.90, Z_B_FL + 0.852, Z_B_FL + 0.88, mats["green_fabric"])
    for bi, (bu, bv, bm_ball) in enumerate([(-0.55, -6.50, mats["linen"]), (0.35, -6.50, mats["oxblood"]),
                                            (0.45, -6.42, mats["duvet_navy"]), (0.45, -6.58, mats["brass"])]):
        bm_furn.add_dome(uv_to_world(bu, bv, Z_B_FL + 0.89), 0.032, 0.032, Z_B_FL + 0.89, 0.032, 8, 4, bm_ball)
    for lx in (-1.15, 1.15):
        for ly in (-7.05, -5.95):
            bm_furn.add_box_frame(uv_to_world, lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, Z_B_FL + 0.012, Z_B_FL + 0.710, mats["oak_dark"])
    add_sofa(bm_furn, uv_to_world, -3.80, -3.20, 2.20, 0.90, -1.0, Z_B_FL, mats["oxblood"], mats)
    add_sofa(bm_furn, uv_to_world, 3.80, -3.20, 2.20, 0.90, -1.0, Z_B_FL, mats["duvet_navy"], mats)
    bm_fix.add_box_frame(uv_to_world, -1.60, 1.60, -1.22, -0.52, Z_B_FL + 0.012, Z_B_FL + 0.90, mats["oak_warm"])
    bm_fix.add_box_frame(uv_to_world, -1.64, 1.64, -1.26, -0.50, Z_B_FL + 0.912, Z_B_FL + 0.96, mats["limestone"])
    bm_fix.add_box_frame(uv_to_world, 1.75, 2.65, -1.32, -0.54, Z_B_FL + 0.012, Z_B_FL + 1.95, mats["chrome"])

    # C. Basement Resident Laundry Room (front-load washers w/ control panels + utility sink + detergent shelf!)
    bm_int.add_box_frame(_wtw, 4.0, 13.5, 1.05, 1.22, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_wtw, 13.4, 13.6, 1.24, 5.95, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    for wi in range(6):
        ws = 5.0 + wi * 1.15
        bm_fix.add_box_frame(_wtw, ws, ws + 0.78, 5.10, 5.88, Z_B_FL + 0.012, Z_B_FL + 1.05, mats["chrome"])
        # Control panel strip & rotary dial on top front
        bm_fix.add_box_frame(_wtw, ws + 0.04, ws + 0.74, 5.06, 5.088, Z_B_FL + 0.88, Z_B_FL + 1.01, mats["bronze"])
        bm_fix.add_box_frame(_wtw, ws + 0.14, ws + 0.64, 5.04, 5.088, Z_B_FL + 0.28, Z_B_FL + 0.78, mats["bronze"])
        bm_fix.add_box_frame(_wtw, ws + 0.20, ws + 0.58, 5.01, 5.028, Z_B_FL + 0.34, Z_B_FL + 0.72, mats["washer_porthole"])
    # Wall-mounted oak detergent shelf + stainless utility sink along far end wall (s = 12.6..13.35)
    bm_fix.add_box_frame(_wtw, 12.68, 13.36, 2.20, 3.60, Z_B_FL + 0.78, Z_B_FL + 0.92, mats["chrome"])
    for lx in (12.74, 13.30):
        for ly in (2.28, 3.52):
            bm_fix.add_box_frame(_wtw, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_B_FL + 0.012, Z_B_FL + 0.768, mats["chrome"])
    bm_furn.add_box_frame(_wtw, 13.06, 13.38, 1.90, 4.10, Z_B_FL + 1.56, Z_B_FL + 1.62, mats["oak_warm"])
    for di, (dy, dm) in enumerate([(2.2, mats["duvet_navy"]), (2.7, mats["oxblood"]), (3.2, mats["green_fabric"]), (3.7, mats["linen"])]):
        bm_furn.add_cylinder(_wtw(13.20, dy, Z_B_FL + 1.632), 0.09, Z_B_FL + 1.632, Z_B_FL + 1.92, 10, dm)
    bm_furn.add_box_frame(_wtw, 6.20, 9.60, 2.55, 3.45, Z_B_FL + 0.82, Z_B_FL + 0.88, mats["oak_warm"])
    for lx in (6.35, 9.45):
        for ly in (2.65, 3.35):
            bm_furn.add_box_frame(_wtw, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_B_FL + 0.012, Z_B_FL + 0.808, mats["oak_dark"])
    for ti, (tx, tm) in enumerate([(6.8, mats["linen"]), (7.6, mats["duvet_navy"]), (8.4, mats["duvet_burgundy"])]):
        for lay in range(3):
            bm_furn.add_box_frame(_wtw, tx - 0.24, tx + 0.24, 2.75, 3.22,
                                  Z_B_FL + 0.892 + lay * 0.072, Z_B_FL + 0.952 + lay * 0.072, tm)

    # -------------------------------------------------------------------------
    # 6. SITE CONTEXT — WINDSOR COURTYARD WALKWAYS, MULCH BEDS & BOXWOOD SHRUBS
    # -------------------------------------------------------------------------
    # Concrete walkways top at Z = -0.015 (15mm clear below Z=0.00 limestone steps -> ZERO SAT!)
    bm_site.add_box_frame(uv_to_world, -3.20, 3.20, 0.05, 6.20, -0.09, -0.015, mats["concrete"])
    bm_site.add_box_frame(uv_to_world, -2.10, 2.10, -28.0, -13.35, -0.09, -0.015, mats["concrete"])
    for side in (-1, 1):
        bm_site.add_box_frame(lambda a, n, z, _s=side: wing_to_world(_s, a, n, z),
                              25.5, 31.0, -11.5, -6.54, -0.09, -0.015, mats["concrete"])
    # Planting mulch beds & lush organic ruffled boxwood shrub clusters (zero gumdrops, zero SAT!)
    for sx in (-1, 1):
        ua, ub = (-6.40, -2.15) if sx < 0 else (2.15, 6.40)
        bm_site.add_box_frame(uv_to_world, ua, ub, 0.08, 2.35, -0.06, 0.04, mats["mulch"])
        for bi, bu in enumerate([ua + 0.72, 0.5 * (ua + ub), ub - 0.72]):
            c = uv_to_world(bu, 1.25, 0.056)
            bm_site.add_shrub_cluster(c, 0.68, 0.56, 0.056, 0.82 + 0.12 * (bi % 2), mats["foliage"], seed=bi + (0 if sx < 0 else 7))
            bm_site.add_shrub_cluster(c + Vector((0.36, 0.16, 0.0)), 0.46, 0.42, 0.070, 0.60, mats["foliage"], seed=bi + 13)
    for side in (-1, 1):
        for si, sc in enumerate([5.4, 9.2, 13.0, 16.8]):
            c = wing_to_world(side, sc, -7.55, 0.02)
            bm_site.add_shrub_cluster(c, 0.78, 0.66, 0.02, 0.76, mats["foliage"], seed=si + (20 if side < 0 else 30))

    # -------------------------------------------------------------------------
    # 7. 100% NATIVE INVISIBLE CYCLES AREA LIGHTS (ZERO BAD VISIBLE LIGHTS!)
    # -------------------------------------------------------------------------
    def add_area_light(name, pos, energy, sx, sy, color=(1.0, 0.90, 0.74), rot_z=0.0):
        ldata = bpy.data.lights.new(name, type='AREA')
        ldata.energy = energy
        ldata.color = color
        ldata.shape = 'RECTANGLE'
        ldata.size = sx
        ldata.size_y = sy
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = pos
        lobj.rotation_euler = (0.0, 0.0, rot_z)
        # Invisible to camera, glossy, transmission, volume -> ZERO glowing white rectangles!
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_volume_scatter = False
        lobj.visible_diffuse = True
        coll.objects.link(lobj)
        lobj.parent = root
        return lobj

    # 1F Central Lobby, West Colonnaded Study Hall & East Historic Parlor
    for i, (u, v) in enumerate([(0.0, -3.5), (0.0, -7.2), (0.0, -10.8), (-3.8, -5.5), (3.8, -5.5)]):
        add_area_light(f"L_F1_Lobby_{i}", uv_to_world(u, v, Z_F1_CEIL - 0.14), 480.0, 2.2, 2.2)
    for side, tag in ((-1, "StudyHall"), (1, "Parlor")):
        for i, sc in enumerate([5.2, 9.6, 14.0, 17.2]):
            add_area_light(f"L_F1_{tag}_{i}", wing_to_world(side, sc, 2.2, Z_F1_CEIL - 0.14), 520.0, 2.4, 2.0,
                           rot_z=THETA + (-0.7854 if side > 0 else 0.7854))
        add_area_light(f"L_F1_{tag}_Corr", wing_to_world(side, 10.5, -4.2, Z_F1_CEIL - 0.14), 280.0, 2.0, 1.4)

    # 2F & 3F Central Oriel Lounges, Corridors, Showcase Rooms & Community Baths
    for fl_tag, zc in [("F2", Z_F2_CEIL), ("F3", Z_F3_CEIL)]:
        add_area_light(f"L_{fl_tag}_OrielLounge_C", uv_to_world(0.0, -4.4, zc - 0.12), 420.0, 2.4, 2.0)
        add_area_light(f"L_{fl_tag}_OrielLounge_N", uv_to_world(0.0, -1.2, zc - 0.12), 260.0, 1.6, 1.2)
        for side, stag in ((-1, "W"), (1, "E")):
            for i, sc in enumerate([6.0, 11.2, 16.4]):
                add_area_light(f"L_{fl_tag}_{stag}_Dbl_{i}", wing_to_world(side, sc, 3.6, zc - 0.12), 260.0, 1.6, 1.6)
                add_area_light(f"L_{fl_tag}_{stag}_Sgl_{i}", wing_to_world(side, sc, -3.6, zc - 0.12), 220.0, 1.4, 1.4)
            add_area_light(f"L_{fl_tag}_{stag}_Corr", wing_to_world(side, 12.0, 0.0, zc - 0.12), 220.0, 1.2, 3.0)
        # Community Bath cool-warm vanity light (West wing s=22, t=3.5)
        add_area_light(f"L_{fl_tag}_Bath", wing_to_world(-1, 22.0, 3.5, zc - 0.12), 360.0, 2.2, 1.8, color=(1.0, 0.96, 0.90))
        # East Stair Core light
        add_area_light(f"L_{fl_tag}_Stair", wing_to_world(1, 22.8, -4.0, zc - 0.12), 300.0, 1.8, 1.8)

    # 4F Dormer Attic & Basement Tunnel Hub / Rec Lounge / Laundry
    add_area_light("L_F4_Center", uv_to_world(0.0, -5.8, 13.60), 340.0, 2.2, 1.8)
    for side, stag in ((-1, "W"), (1, "E")):
        for sc in [8.0, 16.0, 24.0]:
            add_area_light(f"L_F4_{stag}_{int(sc)}", wing_to_world(side, sc, 0.0, 13.60), 260.0, 1.6, 1.6)
    add_area_light("L_B_TunnelHub", uv_to_world(0.0, -9.8, Z_B_CEIL - 0.12), 360.0, 2.0, 2.0)
    add_area_light("L_B_RecLounge", uv_to_world(0.0, -5.0, Z_B_CEIL - 0.12), 420.0, 2.4, 2.2)
    add_area_light("L_B_Laundry", wing_to_world(-1, 8.2, 3.6, Z_B_CEIL - 0.12), 380.0, 2.4, 1.8, color=(1.0, 0.96, 0.92))


# =============================================================================
# MAIN ENTRYPOINT — CLEAN SCENE, BUILD, SAVE PORTABLE BLEND
# =============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    imgs = build_packed_textures()
    mats = build_materials(imgs)

    buckets = {
        "ext":  MeshBucket("Shealy_Exterior_Masonry"),
        "trim": MeshBucket("Shealy_Limestone_Trim"),
        "roof": MeshBucket("Shealy_Roof_Slate_Copper"),
        "win":  MeshBucket("Shealy_Windows_Glazing"),
        "door": MeshBucket("Shealy_Doors_Hardware"),
        "int":  MeshBucket("Shealy_Interior_Structure"),
        "fix":  MeshBucket("Shealy_Interior_Fixtures"),
        "furn": MeshBucket("Shealy_Interior_Furniture"),
        "site": MeshBucket("Shealy_Site_Landscape"),
    }

    build_exterior_shell(buckets, mats)
    build_interiors_and_site(buckets, mats, coll, root)

    total_polys = 0
    for key, b in buckets.items():
        obj = b.to_object(coll, root)
        total_polys += len(obj.data.polygons)
        print(f"  Mesh {obj.name:28s}: {len(obj.data.vertices):6d} verts, {len(obj.data.polygons):6d} polys")

    # Pack all images & save clean portable blend (zero cameras/stray objects, no .blend1 backup!)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects, {total_polys} total polygons, {len(bpy.data.images)} packed images.")


if __name__ == "__main__":
    main()
