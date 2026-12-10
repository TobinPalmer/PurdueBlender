"""
Second-pass museum-grade architectural builder for:
  R198 Redeemer Lutheran Church (massing_redeemer_lutheran_church_2e5ce2f)
  510 East Lindberg Avenue (at N. Salisbury St), West Lafayette, IN 47906

Exact PurdueMap world-space contract preserved:
  Scene:      Building_massing_redeemer_lutheran_church_2e5ce2f
  Collection: Asset_massing_redeemer_lutheran_church_2e5ce2f
  Root Empty: AssetRoot_massing_redeemer_lutheran_church_2e5ce2f at (0, 0, 0)
  Footprint:  Exact 24-vertex OSM Way 473799725 / GIS polygon preserved to sub-mm.

Run via:
  /opt/homebrew/bin/blender --background --python modular/buildings/build_massing_redeemer_lutheran_church_2e5ce2f_second_pass.py
"""
import math
import os
import pathlib
import random
import hashlib
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = pathlib.Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
OUT_BLEND = ROOT / "modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend"
TEX_DIR = ROOT / "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r01/textures"

BUILDING_ID = "massing_redeemer_lutheran_church_2e5ce2f"
SCENE_NAME = f"Building_{BUILDING_ID}"
COL_NAME = f"Asset_{BUILDING_ID}"
ROOT_EMPTY_NAME = f"AssetRoot_{BUILDING_ID}"

# Exact 24-vertex GIS footprint (CCW/CW exact coordinates from existing massing .blend)
V = [
    (-25.9181, 2108.2720),  # 0  NW corner of N wing
    (-18.0901, 2111.6033),  # 1  N bay step
    (-17.3862, 2109.9487),  # 2  N entry recess inner
    (-12.3484, 2112.0808),  # 3  NE corner of N wing
    (-9.1171,  2104.5300),  # 4  E bay 1 outer
    (-10.6607, 2103.8750),  # 5  E bay 1 step in
    (-8.1079,  2097.9009),  # 6  E bay 2 outer
    (-10.7370, 2096.7795),  # 7  E bay 2 step in
    (-7.2598,  2088.6736),  # 8  Seam E: N wing meets Sanctuary NW edge
    (2.4425,   2092.7930),  # 9  NE Chancel Apex (61.9 deg)
    (1.1789,   2078.5244),  # 10 Seam NE: SE Annex meets Sanctuary East edge
    (7.2513,   2077.9915),  # 11 SE Annex NE corner
    (6.3778,   2068.2087),  # 12 SE Annex SE corner
    (1.2722,   2068.6531),  # 13 SE Annex SW step
    (1.1958,   2067.7869),  # 14 Sanctuary SE low eave corner (90 deg)
    (-14.7231, 2069.1970),  # 15 Sanctuary SW Entry Prow (118.2 deg)
    (-20.5496, 2082.8328),  # 16 Sanctuary NW low eave corner (90 deg)
    (-17.6660, 2084.0542),  # 17 Seam W: N wing meets Sanctuary NW edge
    (-18.8449, 2086.8191),  # 18 W bay 3 inner
    (-22.3391, 2085.3423),  # 19 W bay 3 outer SW
    (-25.1887, 2092.0159),  # 20 W bay 3 outer NW
    (-22.5766, 2093.1262),  # 21 W bay 2 inner
    (-25.7485, 2100.5547),  # 22 W bay 2 outer NW
    (-23.1024, 2101.6763),  # 23 W bay 1 inner
]

# Photogrammetrically verified Sanctuary Kite roof heights (meters)
Z_V15 = 8.10   # SW Entry Prow peak (DSC00622 brick count + double door scale)
Z_V9  = 6.00   # NE Chancel Apex peak (Esri z20 shadow 58.2px + Pastor scale)
Z_V16 = 3.10   # NW low eave corner
Z_V14 = 3.10   # SE low eave corner
ROOF_THICK = 0.28  # roof deck + shingle assembly thickness

# Flat-roof wing heights
Z_NW_DECK = 3.30
Z_NW_PARAPET = 3.52
Z_NW_CEIL = 3.05

Z_SE_DECK = 3.45
Z_SE_PARAPET = 3.68
Z_SE_CEIL = 3.10

Z_FLOOR = 0.18
Z_CHANCEL = 0.48

# ---------------------------------------------------------------------------
# COORDINATE FRAMES
# ---------------------------------------------------------------------------
# 1. Sanctuary Kite Frame: Origin V15, +S along V15->V9 (29.179 m), +T left (NW)
_kdx = V[9][0] - V[15][0]
_kdy = V[9][1] - V[15][1]
KITE_L = math.hypot(_kdx, _kdy)
K_UX, K_UY = _kdx / KITE_L, _kdy / KITE_L
K_TX, K_TY = -K_UY, K_UX


def kite_pt(s, t, z=0.0):
    return Vector((V[15][0] + s * K_UX + t * K_TX,
                   V[15][1] + s * K_UY + t * K_TY,
                   z))


def to_kite(x, y):
    rx, ry = x - V[15][0], y - V[15][1]
    return rx * K_UX + ry * K_UY, rx * K_TX + ry * K_TY


# Planar roof equations for NW slope (V15, V16, V9) and SE slope (V15, V14, V9)
def _plane_from_3pts(p0, p1, p2):
    u = p1 - p0
    v = p2 - p0
    n = u.cross(v)
    if n.z < 0:
        n = -n
    return p0, n


_NW_P0, _NW_N = _plane_from_3pts(
    Vector((V[15][0], V[15][1], Z_V15)),
    Vector((V[16][0], V[16][1], Z_V16)),
    Vector((V[9][0],  V[9][1],  Z_V9)),
)
_SE_P0, _SE_N = _plane_from_3pts(
    Vector((V[15][0], V[15][1], Z_V15)),
    Vector((V[14][0], V[14][1], Z_V14)),
    Vector((V[9][0],  V[9][1],  Z_V9)),
)


def roof_z_kite(x, y):
    """Exact roof top Z on the two planar triangular kite roof slopes."""
    _, t = to_kite(x, y)
    if t >= 0.0:
        p0, n = _NW_P0, _NW_N
    else:
        p0, n = _SE_P0, _SE_N
    return p0.z - (n.x * (x - p0.x) + n.y * (y - p0.y)) / n.z


def ceil_z_kite(x, y):
    return roof_z_kite(x, y) - ROOF_THICK


# 2. North Wing Frame: Origin V17, +U along V17->V8 (~23 deg ENE), +V NNW (~113 deg)
_nux = V[8][0] - V[17][0]
_nuy = V[8][1] - V[17][1]
_nul = math.hypot(_nux, _nuy)
NW_UX, NW_UY = _nux / _nul, _nuy / _nul
NW_VX, NW_VY = -NW_UY, NW_UX


def nw_pt(u, v, z=0.0):
    return Vector((V[17][0] + u * NW_UX + v * NW_VX,
                   V[17][1] + u * NW_UY + v * NW_VY,
                   z))


def to_nw(x, y):
    rx, ry = x - V[17][0], y - V[17][1]
    return rx * NW_UX + ry * NW_UY, rx * NW_VX + ry * NW_VY


# 3. SE Annex Frame: Origin V14, +A along V14->V10 (~85 deg N), +B along East (~-5 deg)
_sax = V[10][0] - V[14][0]
_say = V[10][1] - V[14][1]
_sal = math.hypot(_sax, _say)
SE_AX, SE_AY = _sax / _sal, _say / _sal
SE_BX, SE_BY = SE_AY, -SE_AX


def se_pt(a, b, z=0.0):
    return Vector((V[14][0] + a * SE_AX + b * SE_BX,
                   V[14][1] + a * SE_AY + b * SE_BY,
                   z))


def to_se(x, y):
    rx, ry = x - V[14][0], y - V[14][1]
    return rx * SE_AX + ry * SE_AY, rx * SE_BX + ry * SE_BY


# ---------------------------------------------------------------------------
# MATERIALS (100% PBR procedural + 5 packed RGBA textures; 0 flat shaders)
# ---------------------------------------------------------------------------
MATS = {}


def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf


def _add_coord(nt, x=-800):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (x, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (x + 180, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return tc, mp


def make_pbr_mat(name, base_col, rough=0.55, metal=0.0, spec=0.45,
                 noise_scale=24.0, color_var=0.06, bump_str=0.08, bump_dist=0.008,
                 rough_var=0.08, detail=6.0, coat=0.0, trans=0.0, ior=1.45,
                 emit_col=None, emit_str=0.0):
    m, nt, bsdf = _new_mat(name)
    _, mp = _add_coord(nt)
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.location = (-420, 80)
    tex.inputs["Scale"].default_value = noise_scale
    tex.inputs["Detail"].default_value = detail
    tex.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])

    # Color variation
    c1 = tuple(max(0.0, min(1.0, c * (1.0 - color_var))) for c in base_col) + (1.0,)
    c2 = tuple(max(0.0, min(1.0, c * (1.0 + color_var))) for c in base_col) + (1.0,)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-180, 180)
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = c2
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # Roughness variation
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-180, -40)
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = max(0.03, rough - rough_var)
    mr.inputs["To Max"].default_value = min(0.98, rough + rough_var)
    nt.links.new(tex.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if trans > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    bsdf.inputs["IOR"].default_value = ior
    if emit_col and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.location = (-120, -240)
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = bump_dist
        nt.links.new(tex.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_brick_mat(name, col1, col2, mortar_col, scale=3.8, brick_w=0.45, row_h=0.145,
                   offset=0.5, mortar_sz=0.022, rough=0.82, bump_str=0.22):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-860, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-680, 0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.location = (-400, 140)
    brk.offset = offset
    brk.offset_frequency = 2
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar_col, 1.0)
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = mortar_sz
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = 0.0
    brk.inputs["Brick Width"].default_value = brick_w
    brk.inputs["Row Height"].default_value = row_h
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])

    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.location = (-400, -140)
    noi.inputs["Scale"].default_value = 18.0
    noi.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])

    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.blend_type = "MULTIPLY"
    mixc.location = (-160, 140)
    mixc.inputs["Factor"].default_value = 0.18
    nt.links.new(brk.outputs["Color"], mixc.inputs["A"])
    nt.links.new(noi.outputs["Color"], mixc.inputs["B"])
    nt.links.new(mixc.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-160, -40)
    mr.inputs["To Min"].default_value = max(0.55, rough - 0.10)
    mr.inputs["To Max"].default_value = min(0.96, rough + 0.10)
    nt.links.new(noi.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.location = (-120, -240)
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_wood_mat(name, col_light, col_dark, rough=0.42, grain_scale=8.0, stretch=(1.0, 1.0, 6.0),
                  bump_str=0.07, coat=0.12):
    m, nt, bsdf = _new_mat(name)
    tc, mp = _add_coord(nt)
    mp.inputs["Scale"].default_value = stretch
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.location = (-420, 100)
    wav.wave_type = "BANDS"
    wav.bands_direction = "X"
    wav.inputs["Scale"].default_value = grain_scale
    wav.inputs["Distortion"].default_value = 4.5
    wav.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], wav.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-180, 150)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*col_dark, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*col_light, 1.0)
    nt.links.new(wav.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-180, -40)
    mr.inputs["To Min"].default_value = max(0.18, rough - 0.08)
    mr.inputs["To Max"].default_value = min(0.85, rough + 0.08)
    nt.links.new(wav.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.location = (-120, -240)
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(wav.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_image_mat(name, img_path, rough=0.55, emit_str=0.0, trans=0.0, bump_str=0.06,
                   use_alpha=False, spec=0.45):
    m, nt, bsdf = _new_mat(name)
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-680, 0)
    it = nt.nodes.new("ShaderNodeTexImage")
    it.location = (-400, 120)
    it.image = img
    it.extension = "CLIP"
    nt.links.new(tc.outputs["UV"], it.inputs["Vector"])
    nt.links.new(it.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(it.outputs["Alpha"], bsdf.inputs["Alpha"])

    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if trans > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if emit_str > 0.0:
        nt.links.new(it.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str

    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.location = (-400, -180)
    noi.inputs["Scale"].default_value = 45.0
    noi.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.location = (-140, -220)
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(noi.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials():
    # Exterior masonry & roofing (rich calibrated albedos matching DSC00622 & Esri z20 aerial!)
    make_brick_mat("RLC_Brick_Exterior", (0.21, 0.082, 0.052), (0.31, 0.125, 0.076),
                   (0.46, 0.43, 0.39), scale=2.3, brick_w=0.46, row_h=0.145, offset=0.5,
                   mortar_sz=0.020, rough=0.86, bump_str=0.26)
    make_brick_mat("RLC_Brick_Reredos", (0.22, 0.088, 0.055), (0.32, 0.130, 0.082),
                   (0.56, 0.53, 0.47), scale=2.4, brick_w=0.44, row_h=0.14, offset=0.0,
                   mortar_sz=0.026, rough=0.82, bump_str=0.28)
    make_brick_mat("RLC_Shingle_Roof", (0.048, 0.036, 0.028), (0.072, 0.055, 0.044),
                   (0.022, 0.017, 0.014), scale=4.8, brick_w=0.52, row_h=0.22, offset=0.5,
                   mortar_sz=0.018, rough=0.92, bump_str=0.30)
    # Matte architectural shingle roof: keep Specular IOR Level low (0.12) so grazing sun never washes it pale!
    for n in MATS["RLC_Shingle_Roof"].node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and "Specular IOR Level" in n.inputs:
            n.inputs["Specular IOR Level"].default_value = 0.12
    make_pbr_mat("RLC_EPDM_Roof", (0.045, 0.048, 0.052), rough=0.90, noise_scale=6.0,
                 color_var=0.16, bump_str=0.14, spec=0.12)
    make_pbr_mat("RLC_White_Soffit", (0.86, 0.85, 0.82), rough=0.52, noise_scale=18.0,
                 color_var=0.03, bump_str=0.06)
    make_pbr_mat("RLC_White_Coping", (0.84, 0.84, 0.82), rough=0.40, metal=0.20,
                 noise_scale=14.0, color_var=0.04, bump_str=0.05)
    make_pbr_mat("RLC_Bronze_Trim", (0.055, 0.048, 0.044), rough=0.34, metal=0.72,
                 noise_scale=24.0, color_var=0.06, bump_str=0.04)
    make_pbr_mat("RLC_Limestone", (0.64, 0.61, 0.54), rough=0.78, noise_scale=16.0,
                 color_var=0.08, bump_str=0.14)
    make_pbr_mat("RLC_Concrete", (0.44, 0.43, 0.40), rough=0.84, noise_scale=12.0,
                 color_var=0.10, bump_str=0.16)
    make_pbr_mat("RLC_Satin_Aluminum", (0.80, 0.82, 0.84), rough=0.26, metal=0.92,
                 noise_scale=60.0, color_var=0.04, bump_str=0.03)
    make_pbr_mat("RLC_HVAC_Steel", (0.46, 0.48, 0.50), rough=0.46, metal=0.62,
                 noise_scale=22.0, color_var=0.07, bump_str=0.06)
    make_pbr_mat("RLC_Dark_Grille", (0.05, 0.05, 0.055), rough=0.58, metal=0.40,
                 noise_scale=40.0, color_var=0.08, bump_str=0.14)
    # Non-TIR Architectural Glass (Transparent + Fresnel Glossy with subtle noise bump — crystal clear, zero milky haze!)
    m_gl, nt_gl, _ = _new_mat("RLC_Clear_Glass")
    nt_gl.nodes.clear()
    out_gl = nt_gl.nodes.new("ShaderNodeOutputMaterial")
    mix_gl = nt_gl.nodes.new("ShaderNodeMixShader")
    tr_gl = nt_gl.nodes.new("ShaderNodeBsdfTransparent")
    tr_gl.inputs["Color"].default_value = (0.78, 0.86, 0.90, 1.0)
    gl_gl = nt_gl.nodes.new("ShaderNodeBsdfGlossy")
    gl_gl.inputs["Color"].default_value = (0.88, 0.94, 0.98, 1.0)
    gl_gl.inputs["Roughness"].default_value = 0.04
    lw_gl = nt_gl.nodes.new("ShaderNodeLayerWeight")
    lw_gl.inputs["Blend"].default_value = 0.22
    tc_gl = nt_gl.nodes.new("ShaderNodeTexCoord")
    noi_gl = nt_gl.nodes.new("ShaderNodeTexNoise")
    noi_gl.inputs["Scale"].default_value = 35.0
    bmp_gl = nt_gl.nodes.new("ShaderNodeBump")
    bmp_gl.inputs["Strength"].default_value = 0.012
    bmp_gl.inputs["Distance"].default_value = 0.002
    nt_gl.links.new(tc_gl.outputs["Object"], noi_gl.inputs["Vector"])
    nt_gl.links.new(noi_gl.outputs["Fac"], bmp_gl.inputs["Height"])
    nt_gl.links.new(bmp_gl.outputs["Normal"], gl_gl.inputs["Normal"])
    nt_gl.links.new(lw_gl.outputs["Facing"], mix_gl.inputs["Fac"])
    nt_gl.links.new(tr_gl.outputs["BSDF"], mix_gl.inputs[1])
    nt_gl.links.new(gl_gl.outputs["BSDF"], mix_gl.inputs[2])
    nt_gl.links.new(mix_gl.outputs["Shader"], out_gl.inputs["Surface"])

    make_pbr_mat("RLC_Frosted_Glass", (0.82, 0.85, 0.84), rough=0.34, spec=0.45,
                 trans=0.55, ior=1.48, noise_scale=65.0, color_var=0.03, bump_str=0.05)

    # Interior wood & architectural finishes
    make_wood_mat("RLC_Glulam_Cedar", (0.36, 0.22, 0.11), (0.22, 0.13, 0.06),
                  rough=0.46, grain_scale=5.0, stretch=(1.0, 5.0, 1.0), bump_str=0.09, coat=0.10)
    # Diagonal T&G Cedar Ceiling Decking with crisp plank seam lines (matching redeemer_home_02_2018.jpg!)
    make_brick_mat("RLC_Ceiling_Deck", (0.28, 0.175, 0.095), (0.36, 0.23, 0.125),
                   (0.11, 0.065, 0.032), scale=2.2, brick_w=2.40, row_h=0.14, offset=0.5,
                   mortar_sz=0.010, rough=0.52, bump_str=0.16)
    make_wood_mat("RLC_Blond_Oak", (0.58, 0.47, 0.29), (0.44, 0.34, 0.19),
                  rough=0.40, grain_scale=10.0, stretch=(1.0, 4.0, 1.0), bump_str=0.06, coat=0.16)
    make_wood_mat("RLC_Warm_Oak", (0.44, 0.28, 0.13), (0.30, 0.18, 0.08),
                  rough=0.34, grain_scale=10.0, stretch=(1.0, 4.5, 1.0), bump_str=0.06, coat=0.22)
    make_wood_mat("RLC_Floor_CorkOak", (0.46, 0.34, 0.19), (0.34, 0.24, 0.12),
                  rough=0.36, grain_scale=6.0, stretch=(3.0, 3.0, 1.0), bump_str=0.06, coat=0.15)
    make_wood_mat("RLC_Floor_LVT", (0.56, 0.45, 0.31), (0.44, 0.34, 0.22),
                  rough=0.38, grain_scale=7.0, stretch=(4.0, 1.2, 1.0), bump_str=0.05, coat=0.14)

    # Interior walls, floors, fabrics, accents
    make_pbr_mat("RLC_Plaster_White", (0.87, 0.85, 0.80), rough=0.76, noise_scale=18.0,
                 color_var=0.03, bump_str=0.06)
    make_pbr_mat("RLC_Plaster_Warm", (0.82, 0.77, 0.68), rough=0.76, noise_scale=18.0,
                 color_var=0.03, bump_str=0.06)
    make_pbr_mat("RLC_Plaster_Sage", (0.74, 0.78, 0.73), rough=0.76, noise_scale=18.0,
                 color_var=0.03, bump_str=0.06)
    make_pbr_mat("RLC_Plaster_Blue", (0.72, 0.77, 0.82), rough=0.76, noise_scale=18.0,
                 color_var=0.03, bump_str=0.06)
    make_pbr_mat("RLC_Acoustic_Tile", (0.86, 0.86, 0.84), rough=0.84, noise_scale=55.0,
                 color_var=0.04, bump_str=0.12)
    make_pbr_mat("RLC_Carpet_Taupe", (0.21, 0.19, 0.185), rough=0.92, noise_scale=95.0,
                 color_var=0.10, bump_str=0.22, spec=0.10)
    make_pbr_mat("RLC_Pew_Burgundy", (0.20, 0.048, 0.062), rough=0.88, noise_scale=75.0,
                 color_var=0.09, bump_str=0.16, spec=0.16)
    make_pbr_mat("RLC_Altar_Linen", (0.92, 0.91, 0.88), rough=0.82, noise_scale=85.0,
                 color_var=0.03, bump_str=0.10)
    make_pbr_mat("RLC_Baseboard_Dark", (0.09, 0.09, 0.095), rough=0.45, metal=0.55,
                 noise_scale=28.0, color_var=0.05, bump_str=0.05)
    make_pbr_mat("RLC_Brass", (0.78, 0.60, 0.22), rough=0.24, metal=0.94,
                 noise_scale=48.0, color_var=0.04, bump_str=0.03)
    make_pbr_mat("RLC_Stainless", (0.76, 0.78, 0.80), rough=0.24, metal=0.92,
                 noise_scale=55.0, color_var=0.04, bump_str=0.03)
    make_pbr_mat("RLC_Ceramic_Tile", (0.76, 0.75, 0.71), rough=0.32, spec=0.45,
                 noise_scale=24.0, color_var=0.05, bump_str=0.05)
    # Realistic grouted floor & wall tile materials (zero blinding flat-white blowout!)
    make_brick_mat("RLC_Quarry_Tile", (0.46, 0.36, 0.30), (0.54, 0.43, 0.36),
                   (0.24, 0.21, 0.19), scale=3.2, brick_w=0.50, row_h=0.50, offset=0.0,
                   mortar_sz=0.022, rough=0.48, bump_str=0.14)
    make_brick_mat("RLC_Restroom_Tile", (0.62, 0.61, 0.58), (0.68, 0.67, 0.64),
                   (0.36, 0.35, 0.33), scale=3.6, brick_w=0.50, row_h=0.50, offset=0.0,
                   mortar_sz=0.020, rough=0.38, bump_str=0.12)
    make_brick_mat("RLC_Subway_Tile", (0.86, 0.86, 0.84), (0.90, 0.90, 0.88),
                   (0.55, 0.55, 0.53), scale=5.5, brick_w=0.60, row_h=0.25, offset=0.5,
                   mortar_sz=0.018, rough=0.20, bump_str=0.12)
    make_pbr_mat("RLC_Mulch_Soil", (0.12, 0.08, 0.055), rough=0.94, noise_scale=42.0,
                 color_var=0.18, bump_str=0.26, spec=0.08)
    make_pbr_mat("RLC_Boxwood_Dark", (0.045, 0.14, 0.042), rough=0.72, noise_scale=52.0,
                 color_var=0.22, bump_str=0.24, spec=0.14)
    make_pbr_mat("RLC_Boxwood_Mid", (0.078, 0.21, 0.058), rough=0.68, noise_scale=48.0,
                 color_var=0.22, bump_str=0.22, spec=0.16)
    make_pbr_mat("RLC_Leather_Brown", (0.24, 0.11, 0.06), rough=0.48, noise_scale=36.0,
                 color_var=0.10, bump_str=0.10)
    make_pbr_mat("RLC_Book_Navy", (0.06, 0.11, 0.24), rough=0.64, noise_scale=42.0,
                 color_var=0.08, bump_str=0.08)
    make_pbr_mat("RLC_Gold_Ribbon", (0.80, 0.62, 0.16), rough=0.35, metal=0.45,
                 noise_scale=48.0, color_var=0.05, bump_str=0.04)
    make_pbr_mat("RLC_Rug_Border", (0.72, 0.34, 0.26), rough=0.92, noise_scale=85.0,
                 color_var=0.10, bump_str=0.20, spec=0.10)
    make_pbr_mat("RLC_Porcelain", (0.92, 0.92, 0.91), rough=0.14, spec=0.60, coat=0.35,
                 noise_scale=35.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("RLC_Mirror_Glass", (0.88, 0.90, 0.92), rough=0.04, metal=0.96,
                 noise_scale=50.0, color_var=0.02, bump_str=0.01)
    make_pbr_mat("RLC_Screen_Black", (0.025, 0.03, 0.04), rough=0.14, spec=0.65, coat=0.30,
                 noise_scale=40.0, color_var=0.03, bump_str=0.01)
    make_pbr_mat("RLC_Screen_Lyric", (0.08, 0.26, 0.56), rough=0.16, emit_col=(0.18, 0.45, 0.82),
                 emit_str=0.9, noise_scale=30.0, color_var=0.06, bump_str=0.01)
    make_pbr_mat("RLC_Pendant_Glow", (0.96, 0.95, 0.90), rough=0.28, emit_col=(1.0, 0.94, 0.82),
                 emit_str=2.2, noise_scale=35.0, color_var=0.03, bump_str=0.03)
    make_pbr_mat("RLC_Troffer_Glow", (0.96, 0.97, 0.95), rough=0.25, emit_col=(0.98, 0.96, 0.90),
                 emit_str=2.4, noise_scale=40.0, color_var=0.03, bump_str=0.02)
    make_pbr_mat("RLC_Exit_Green", (0.08, 0.72, 0.22), rough=0.25, emit_col=(0.15, 0.95, 0.30),
                 emit_str=2.5, noise_scale=30.0, color_var=0.04, bump_str=0.02)
    make_pbr_mat("RLC_Foliage_Green", (0.09, 0.24, 0.08), rough=0.62, noise_scale=38.0,
                 color_var=0.18, bump_str=0.14)
    make_pbr_mat("RLC_Lily_White", (0.94, 0.93, 0.88), rough=0.45, noise_scale=32.0,
                 color_var=0.04, bump_str=0.06)
    make_pbr_mat("RLC_Ceramic_Pot", (0.24, 0.26, 0.27), rough=0.48, noise_scale=45.0,
                 color_var=0.12, bump_str=0.14)
    make_pbr_mat("RLC_Book_Paper", (0.90, 0.86, 0.76), rough=0.80, noise_scale=50.0,
                 color_var=0.05, bump_str=0.08)
    make_pbr_mat("RLC_Piano_Black", (0.04, 0.04, 0.045), rough=0.16, coat=0.40,
                 noise_scale=40.0, color_var=0.03, bump_str=0.01)
    make_pbr_mat("RLC_Chair_Blue", (0.14, 0.26, 0.44), rough=0.76, noise_scale=65.0,
                 color_var=0.08, bump_str=0.12)
    make_pbr_mat("RLC_Child_Red", (0.68, 0.16, 0.14), rough=0.45, noise_scale=30.0,
                 color_var=0.05, bump_str=0.04)
    make_pbr_mat("RLC_Child_Yellow", (0.82, 0.64, 0.14), rough=0.45, noise_scale=30.0,
                 color_var=0.05, bump_str=0.04)
    make_pbr_mat("RLC_Child_Green", (0.18, 0.54, 0.28), rough=0.45, noise_scale=30.0,
                 color_var=0.05, bump_str=0.04)
    make_pbr_mat("RLC_Rug_Pastel", (0.62, 0.70, 0.76), rough=0.92, noise_scale=80.0,
                 color_var=0.12, bump_str=0.20, spec=0.12)
    make_pbr_mat("RLC_Whiteboard", (0.93, 0.94, 0.94), rough=0.14, coat=0.35,
                 noise_scale=32.0, color_var=0.02, bump_str=0.01)
    make_pbr_mat("RLC_Candle_Wax", (0.94, 0.91, 0.83), rough=0.42, noise_scale=40.0,
                 color_var=0.04, bump_str=0.04)
    make_pbr_mat("RLC_Flag_White", (0.92, 0.92, 0.90), rough=0.80, noise_scale=60.0,
                 color_var=0.04, bump_str=0.10)

    # 5 Packed Custom RGBA Image Textures (rich jewel-toned stained glass matching DSC00622!)
    make_image_mat("RLC_StainedGlass_Gable", TEX_DIR / "redeemer_stained_glass_gable.png",
                   rough=0.14, emit_str=0.28, trans=0.35, bump_str=0.08)
    make_image_mat("RLC_StainedGlass_Side", TEX_DIR / "redeemer_stained_glass_side.png",
                   rough=0.16, emit_str=0.45, trans=0.30, bump_str=0.06)
    make_image_mat("RLC_Antependium_Purple", TEX_DIR / "redeemer_antependium_purple.png",
                   rough=0.86, emit_str=0.0, trans=0.0, bump_str=0.14, spec=0.16)
    make_image_mat("RLC_LutherRose_Plaque", TEX_DIR / "redeemer_luther_rose.png",
                   rough=0.32, emit_str=0.0, trans=0.0, bump_str=0.04, use_alpha=False)
    make_image_mat("RLC_Liturgical_Banners", TEX_DIR / "redeemer_liturgical_banners.png",
                   rough=0.84, emit_str=0.0, trans=0.0, bump_str=0.12, spec=0.15)


# ---------------------------------------------------------------------------
# MESH BAG (Manifold closed-shell primitives with clean UVs & outward normals)
# ---------------------------------------------------------------------------
class MeshBag:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_list = []

    def mat_idx(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def _assign_box_uvs(self, faces, scale=1.0):
        for f in faces:
            n = f.normal
            if abs(n.z) < 0.72:
                # Vertical / steep wall face: U = horizontal along wall, V = vertical (+Z) -> horizontal brick courses!
                v_dir = Vector((0.0, 0.0, 1.0))
                u_dir = v_dir.cross(n).normalized()
            else:
                # Horizontal / roof face: U = ridge/world X, V = perpendicular
                u_dir = Vector((1.0, 0.0, 0.0))
                v_dir = n.cross(u_dir).normalized()
                u_dir = v_dir.cross(n).normalized()
            for l in f.loops:
                p = l.vert.co
                l[self.uv_layer].uv = (p.dot(u_dir) * scale, p.dot(v_dir) * scale)

    def add_box_world(self, p000, p100, p110, p010, p001, p101, p111, p011, mat_name,
                      uv_scale=1.0, face_mats=None, front_uv_rect=None):
        """Add a closed hexahedron from 8 corners (bottom CCW: 000,100,110,010; top: 001,101,111,011).
        face_mats order: [bot, top, front(000-100), right(100-110), back(110-010), left(010-000)].
        """
        vs = [self.bm.verts.new(p) for p in (p000, p100, p110, p010, p001, p101, p111, p011)]
        # Verify handedness so normals point outward
        e1 = p100 - p000
        e2 = p010 - p000
        e3 = p001 - p000
        flip = e1.cross(e2).dot(e3) < 0
        quads = [
            (0, 3, 2, 1),  # bot
            (4, 5, 6, 7),  # top
            (0, 1, 5, 4),  # front
            (1, 2, 6, 5),  # right
            (2, 3, 7, 6),  # back
            (3, 0, 4, 7),  # left
        ]
        default_mi = self.mat_idx(mat_name)
        created = []
        for qi, q in enumerate(quads):
            idxs = q[::-1] if flip else q
            f = self.bm.faces.new([vs[i] for i in idxs])
            mi = self.mat_idx(face_mats[qi]) if (face_mats and face_mats[qi]) else default_mi
            f.material_index = mi
            created.append((qi, f))
        for _, f in created:
            f.normal_update()
        self._assign_box_uvs([f for _, f in created], scale=uv_scale)
        # Override front/back UVs when mapping packed artwork (front = qi 2, back = qi 4)
        # Supports either 4-tuple (u0,v0,u1,v1) or explicit 4-corner list [(u,v)*4] for sloped-top gables!
        if front_uv_rect is not None:
            if isinstance(front_uv_rect[0], (tuple, list)):
                uvs_base = list(front_uv_rect)
            else:
                u0, v0, u1, v1 = front_uv_rect
                uvs_base = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for qi, f in created:
                if qi in (2, 4):
                    uvs = uvs_base[::-1] if flip else uvs_base
                    for l, uv in zip(f.loops, uvs):
                        l[self.uv_layer].uv = uv
        return created

    def add_box_frame(self, origin, ux, uy, uz, x0, x1, y0, y1, z0, z1, mat_name,
                      uv_scale=1.0, face_mats=None, front_uv_rect=None):
        def pt(x, y, z):
            return origin + ux * x + uy * y + uz * z
        return self.add_box_world(
            pt(x0, y0, z0), pt(x1, y0, z0), pt(x1, y1, z0), pt(x0, y1, z0),
            pt(x0, y0, z1), pt(x1, y0, z1), pt(x1, y1, z1), pt(x0, y1, z1),
            mat_name, uv_scale=uv_scale, face_mats=face_mats, front_uv_rect=front_uv_rect
        )

    def add_prism(self, pts_xy, z0_fn, z1_fn, mat_side, mat_top=None, mat_bot=None, uv_scale=1.0):
        """Extrude a 2D polygon (CCW in XY) with per-vertex bottom/top Z functions."""
        # Ensure CCW
        area2 = sum(pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1] -
                    pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1]
                    for i in range(len(pts_xy)))
        pts = list(pts_xy) if area2 > 0 else list(reversed(pts_xy))
        n = len(pts)
        z0v = [z0_fn(x, y) if callable(z0_fn) else z0_fn for x, y in pts]
        z1v = [z1_fn(x, y) if callable(z1_fn) else z1_fn for x, y in pts]
        vb = [self.bm.verts.new((pts[i][0], pts[i][1], z0v[i])) for i in range(n)]
        vt = [self.bm.verts.new((pts[i][0], pts[i][1], z1v[i])) for i in range(n)]
        mi_s = self.mat_idx(mat_side)
        mi_t = self.mat_idx(mat_top or mat_side)
        mi_b = self.mat_idx(mat_bot or mat_side)
        created = []
        # Side quads
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = mi_s
            created.append(f)
        # Triangulate top & bottom caps cleanly via ear-clipping (Blender tessellate)
        if n == 3:
            ft = self.bm.faces.new(vt)
            ft.material_index = mi_t
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi_b
            created.extend([ft, fb])
        else:
            # Use ear-clipping on 2D polygon for concave safety!
            from mathutils.geometry import tessellate_polygon
            tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in pts]])
            for a, b, c in tris:
                ft = self.bm.faces.new([vt[a], vt[b], vt[c]])
                ft.material_index = mi_t
                fb = self.bm.faces.new([vb[a], vb[c], vb[b]])
                fb.material_index = mi_b
                created.extend([ft, fb])
        for f in created:
            f.normal_update()
        self._assign_box_uvs(created, scale=uv_scale)
        return created

    def add_cylinder(self, p0, p1, r0, r1, segs, mat_name, cap0=True, cap1=True):
        p0 = Vector(p0)
        p1 = Vector(p1)
        axis = p1 - p0
        L = axis.length
        if L < 1e-6:
            return
        uz = axis / L
        ref = Vector((1, 0, 0)) if abs(uz.x) < 0.8 else Vector((0, 1, 0))
        ux = ref.cross(uz).normalized()
        uy = uz.cross(ux).normalized()
        v0 = []
        v1 = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            d = ux * ca + uy * sa
            v0.append(self.bm.verts.new(p0 + d * r0))
            v1.append(self.bm.verts.new(p1 + d * r1))
        mi = self.mat_idx(mat_name)
        created = []
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
            f.material_index = mi
            created.append(f)
        if cap0 and r0 > 1e-5:
            f0 = self.bm.faces.new(list(reversed(v0)))
            f0.material_index = mi
            created.append(f0)
        if cap1 and r1 > 1e-5:
            f1 = self.bm.faces.new(v1)
            f1.material_index = mi
            created.append(f1)
        for f in created:
            f.normal_update()
        self._assign_box_uvs(created, scale=1.0)

    def add_uv_panel(self, origin, ux, uy, uz, w, d, h, mat_front, mat_back=None,
                     uv_rect=(0.0, 0.0, 1.0, 1.0)):
        """Solid thin 3D panel (width w along ux, depth d along uy, height h along uz).
        Front face is at y=0 (facing -uy) or y=d (+uy); maps uv_rect cleanly on BOTH front & back.
        """
        fm = [mat_back or mat_front] * 6
        fm[2] = mat_front  # front (-uy)
        fm[4] = mat_front  # back (+uy)
        return self.add_box_frame(origin, ux, uy, uz, 0.0, w, 0.0, d, 0.0, h,
                                  mat_front, face_mats=fm, front_uv_rect=uv_rect)

    def finalize(self, collection, parent_empty):
        # Centroid-relative per-component normal unification & outward signed-volume verification
        # (Exact even at campus world coordinates Y ~ +2,100 m where float32 origin-relative ops lose precision!)
        self.bm.faces.ensure_lookup_table()
        visited = set()
        for f in self.bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # First ensure consistent winding within this connected component using local centroid shift
            comp_verts = list({v for cf in comp for v in cf.verts})
            ctr = sum((v.co for v in comp_verts), Vector((0, 0, 0))) / len(comp_verts)
            for v in comp_verts:
                v.co -= ctr
            bmesh.ops.recalc_face_normals(self.bm, faces=comp)
            if all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
                vol = 0.0
                for cf in comp:
                    vs = [v.co for v in cf.verts]
                    v0 = vs[0]
                    for i in range(1, len(vs) - 1):
                        vol += v0.dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-10:
                    bmesh.ops.reverse_faces(self.bm, faces=comp)
            for v in comp_verts:
                v.co += ctr
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        collection.objects.link(obj)
        obj.parent = parent_empty
        return obj


def inset_polygon_2d(pts_xy, dist):
    """Exact mitered 2D polygon inset (positive dist moves edges inward for any CW or CCW polygon)."""
    area2 = sum(pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1] -
                pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1] for i in range(len(pts_xy)))
    sign = 1.0 if area2 > 0 else -1.0  # CCW -> left normal is inward (+1); CW -> right normal (-1)
    n = len(pts_xy)
    out = []
    for i in range(n):
        p_prev = Vector((pts_xy[(i - 1) % n][0], pts_xy[(i - 1) % n][1]))
        p_cur  = Vector((pts_xy[i][0], pts_xy[i][1]))
        p_next = Vector((pts_xy[(i + 1) % n][0], pts_xy[(i + 1) % n][1]))
        e1 = (p_cur - p_prev).normalized()
        e2 = (p_next - p_cur).normalized()
        n1 = Vector((-e1.y * sign, e1.x * sign))
        n2 = Vector((-e2.y * sign, e2.x * sign))
        bis = n1 + n2
        if bis.length < 1e-6:
            out.append((p_cur.x + n1.x * dist, p_cur.y + n1.y * dist))
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            pt = p_cur + bis * (dist / denom)
            out.append((pt.x, pt.y))
    return out


def add_mitered_ring_prism(bag, outer_pts, inner_pts, z0, z1, mat_name, uv_scale=0.5):
    """Build a closed non-overlapping polygonal wall/coping ring between outer_pts and inner_pts."""
    n = len(outer_pts)
    for i in range(n):
        j = (i + 1) % n
        o0 = Vector((outer_pts[i][0], outer_pts[i][1], 0.0))
        o1 = Vector((outer_pts[j][0], outer_pts[j][1], 0.0))
        i0 = Vector((inner_pts[i][0], inner_pts[i][1], 0.0))
        i1 = Vector((inner_pts[j][0], inner_pts[j][1], 0.0))
        bag.add_box_world(
            Vector((o0.x, o0.y, z0)), Vector((o1.x, o1.y, z0)),
            Vector((i1.x, i1.y, z0)), Vector((i0.x, i0.y, z0)),
            Vector((o0.x, o0.y, z1)), Vector((o1.x, o1.y, z1)),
            Vector((i1.x, i1.y, z1)), Vector((i0.x, i0.y, z1)),
            mat_name, uv_scale=uv_scale
        )


# ---------------------------------------------------------------------------
# WALL SEGMENT WITH RECESSED OPENINGS (Zero booleans, zero SAT overlaps!)
# ---------------------------------------------------------------------------
def add_wall_with_openings(bag, p0_xy, p1_xy, thick, z_bot, z_top_fn,
                           mat_out, mat_in, mat_edge, openings=None,
                           inward_sign=1.0, uv_scale=0.5, miter_in0=None, miter_in1=None,
                           trim_u0=0.0, trim_u1=0.0):
    """Build a solid exterior/interior wall along p0_xy -> p1_xy with thickness `thick`
    extending inward (`inward_sign * left_normal`).
    Optional `miter_in0` / `miter_in1` specify exact mitered inner corner XY points so
    adjacent walls meeting at corners have ZERO overlapping geometry!
    """
    p0 = Vector((p0_xy[0], p0_xy[1], 0.0))
    p1 = Vector((p1_xy[0], p1_xy[1], 0.0))
    dv = p1 - p0
    L = dv.length
    if L < 1e-4:
        return
    ux = dv / L
    n_in = Vector((-ux.y * inward_sign, ux.x * inward_sign, 0.0))

    def inner_pt(u):
        if miter_in0 is not None and abs(u) < 1e-4:
            return Vector((miter_in0[0], miter_in0[1], 0.0))
        if miter_in1 is not None and abs(u - L) < 1e-4:
            return Vector((miter_in1[0], miter_in1[1], 0.0))
        return p0 + ux * u + n_in * thick

    def add_seg(ua, ub, za_fn, zb_fn):
        if ub - ua < 0.005:
            return
        pa = p0 + ux * ua
        pb = p0 + ux * ub
        pia = inner_pt(ua)
        pib = inner_pt(ub)
        za0 = za_fn(pa.x, pa.y) if callable(za_fn) else za_fn
        zb0 = za_fn(pb.x, pb.y) if callable(za_fn) else za_fn
        za1 = zb_fn(pa.x, pa.y) if callable(zb_fn) else zb_fn
        zb1 = zb_fn(pb.x, pb.y) if callable(zb_fn) else zb_fn
        zia1 = zb_fn(pia.x, pia.y) if callable(zb_fn) else zb_fn
        zib1 = zb_fn(pib.x, pib.y) if callable(zb_fn) else zb_fn
        if max(za1 - za0, zb1 - zb0) < 0.005:
            return
        za1 = max(za1, za0 + 0.01)
        zb1 = max(zb1, zb0 + 0.01)
        zia1 = max(zia1, za0 + 0.01)
        zib1 = max(zib1, zb0 + 0.01)
        p000 = Vector((pa.x, pa.y, za0))
        p100 = Vector((pb.x, pb.y, zb0))
        p110 = Vector((pib.x, pib.y, zb0))
        p010 = Vector((pia.x, pia.y, za0))
        p001 = Vector((pa.x, pa.y, za1))
        p101 = Vector((pb.x, pb.y, zb1))
        p111 = Vector((pib.x, pib.y, zib1))
        p011 = Vector((pia.x, pia.y, zia1))
        fm = [mat_edge, mat_edge, mat_out, mat_edge, mat_in, mat_edge]
        bag.add_box_world(p000, p100, p110, p010, p001, p101, p111, p011,
                          mat_out, uv_scale=uv_scale, face_mats=fm)

    ops = sorted(openings or [], key=lambda o: o["u0"])
    cur = trim_u0
    u_end = L - trim_u1
    for op in ops:
        u0, u1 = max(cur, op["u0"]), min(u_end, op["u1"])
        if u0 > cur + 0.005:
            add_seg(cur, u0, z_bot, z_top_fn)
        oz0 = op["z0"]
        if oz0 > z_bot + 0.01:
            add_seg(u0, u1, z_bot, oz0)
        oz1_fn = op["z1"]
        add_seg(u0, u1, oz1_fn, z_top_fn)
        cur = u1
    if cur < u_end - 0.005:
        add_seg(cur, u_end, z_bot, z_top_fn)


# ---------------------------------------------------------------------------
# WINDOW & DOOR ASSEMBLIES (Recessed inside masonry wall — zero SAT overlap!)
# ---------------------------------------------------------------------------
def add_ribbon_window(bag_glz, bag_shell, p0_xy, p1_xy, u0, u1, z0, z1, wall_t,
                      inward_sign=1.0, mullions=2, mat_glass="RLC_Clear_Glass",
                      add_sill=True, mat_frame="RLC_Bronze_Trim"):
    p0 = Vector((p0_xy[0], p0_xy[1], 0.0))
    dv = Vector((p1_xy[0] - p0_xy[0], p1_xy[1] - p0_xy[1], 0.0))
    L = dv.length
    ux = dv / L
    n_in = Vector((-ux.y * inward_sign, ux.x * inward_sign, 0.0))
    uz = Vector((0.0, 0.0, 1.0))
    orig = p0 + ux * u0
    w = u1 - u0
    h = z1 - z0
    ft = 0.055   # frame bar width
    fd = 0.11    # frame depth recessed inside wall
    y_frame = 0.08  # inset 80 mm from outer brick face

    # Outer frame jambs, head, sill bar (strictly embedded 12 mm into masonry opening -> 0 SAT!)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, w + 0.012, y_frame, y_frame + fd, z0 - 0.010, z0 + ft, mat_frame)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, w + 0.012, y_frame, y_frame + fd, z1 - ft, z1 + 0.010, mat_frame)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, ft, y_frame + 0.008, y_frame + fd - 0.008, z0 + ft, z1 - ft, mat_frame)
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - ft, w + 0.012, y_frame + 0.008, y_frame + fd - 0.008, z0 + ft, z1 - ft, mat_frame)

    # Interior mullions
    bay_w = (w - 2 * ft) / (mullions + 1)
    for i in range(1, mullions + 1):
        mx = ft + i * bay_w
        bag_glz.add_box_frame(orig, ux, n_in, uz, mx - 0.022, mx + 0.022,
                              y_frame + 0.01, y_frame + fd - 0.01, z0 + ft, z1 - ft, mat_frame)
        # Single pane per bay (recessed cleanly in center of frame, thickness 14mm > 6mm)
        px0 = (ft if i == 1 else ft + (i - 1) * bay_w + 0.022) + 0.008
        px1 = mx - 0.022 - 0.008
        bag_glz.add_box_frame(orig, ux, n_in, uz, px0, px1,
                              y_frame + 0.048, y_frame + 0.062, z0 + ft + 0.008, z1 - ft - 0.008, mat_glass)
    # Last bay pane
    px0 = (ft if mullions == 0 else ft + mullions * bay_w + 0.022) + 0.008
    px1 = w - ft - 0.008
    bag_glz.add_box_frame(orig, ux, n_in, uz, px0, px1,
                          y_frame + 0.048, y_frame + 0.062, z0 + ft + 0.008, z1 - ft - 0.008, mat_glass)

    # Limestone sill projecting proudly 45 mm outside brick face (placed cleanly 18 mm below frame sill -> 0 SAT!)
    if add_sill:
        bag_shell.add_box_frame(orig, ux, n_in, uz, -0.05, w + 0.05,
                                -0.045, y_frame + 0.04, z0 - 0.095, z0 - 0.022, "RLC_Limestone")

    # Crisp 4-sided interior wood/drywall window jamb liner, sill stool & picture-frame casing
    # (completely covers raw exterior brick reveals on ALL interior sides; >=10 mm separation -> 0 SAT!)
    y_lin0 = y_frame + fd + 0.010
    y_lin1 = wall_t - 0.024
    # Interior window stool sill (projects 36 mm into room, extends 65 mm past jambs)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.065, w + 0.065,
                          y_lin0, wall_t + 0.036, z0 - 0.014, z0 + 0.026, "RLC_Blond_Oak")
    # Interior apron below sill (embeds 14 mm into drywall -> 0 opp SAT!)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.052, w + 0.052,
                          wall_t - 0.014, wall_t + 0.022, z0 - 0.072, z0 - 0.024, "RLC_Blond_Oak")
    # Left & Right interior jamb liners embedded 14 mm into masonry opening edges -> ZERO gap, ZERO opp SAT!
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.014, 0.024,
                          y_lin0, y_lin1, z0 + 0.036, z1 - 0.034, "RLC_Blond_Oak")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - 0.024, w + 0.014,
                          y_lin0, y_lin1, z0 + 0.036, z1 - 0.034, "RLC_Blond_Oak")
    # Head jamb liner embedded 14 mm into masonry lintel
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.014, w + 0.014,
                          y_lin0, y_lin1, z1 - 0.024, z1 + 0.014, "RLC_Blond_Oak")
    # Interior picture-frame casing trim (embeds 14 mm into drywall -> 0 opp SAT; jamb stops 10 mm below lintel -> 0 brick opp SAT!)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.075, 0.012,
                          wall_t - 0.014, wall_t + 0.024, z0 + 0.036, z1 - 0.010, "RLC_Blond_Oak")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - 0.012, w + 0.075,
                          wall_t - 0.014, wall_t + 0.024, z0 + 0.036, z1 - 0.010, "RLC_Blond_Oak")
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.075, w + 0.075,
                          wall_t - 0.014, wall_t + 0.024, z1 + 0.014, z1 + 0.082, "RLC_Blond_Oak")


def add_paired_stained_window(bag_glz, bag_shell, p0_xy, p1_xy, u0, u1, z0, z1_a, z1_b, wall_t,
                              inward_sign=1.0):
    """Tall paired vertical stained-glass chancel/nave window (matching redeemer_home_02_2018.jpg)
    with sloped top following the sanctuary roof plane and limestone sill.
    """
    p0 = Vector((p0_xy[0], p0_xy[1], 0.0))
    dv = Vector((p1_xy[0] - p0_xy[0], p1_xy[1] - p0_xy[1], 0.0))
    L = dv.length
    ux = dv / L
    n_in = Vector((-ux.y * inward_sign, ux.x * inward_sign, 0.0))
    uz = Vector((0.0, 0.0, 1.0))
    orig = p0 + ux * u0
    w = u1 - u0
    z_top_min = min(z1_a, z1_b)
    ft = 0.06
    y_fr = 0.08
    fd = 0.12
    # Sill & Jambs (jambs inset 10 mm in Y & stopped 12 mm below sloped head bar -> 0 SAT!)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, w + 0.012, y_fr, y_fr + fd, z0 - 0.010, z0 + ft, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, ft, y_fr + 0.010, y_fr + fd - 0.010, z0 + ft, z1_a - ft - 0.012, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - ft, w + 0.012, y_fr + 0.010, y_fr + fd - 0.010, z0 + ft, z1_b - ft - 0.012, "RLC_Bronze_Trim")
    # Center vertical mullion (inset 10 mm in Y & stopped 12 mm below sloped head -> 0 SAT!)
    mid_z = 0.5 * (z1_a + z1_b)
    bag_glz.add_box_frame(orig, ux, n_in, uz, w * 0.5 - 0.032, w * 0.5 + 0.032,
                          y_fr + 0.010, y_fr + fd - 0.010, z0 + ft, mid_z - ft - 0.012, "RLC_Bronze_Trim")
    # Sloped head bar (extends 12 mm past opening sides)
    pa = orig - ux * 0.012 + uz * (z1_a - ft)
    pb = orig + ux * (w + 0.012) + uz * (z1_b - ft)
    bag_glz.add_box_world(
        pa + n_in * y_fr, pb + n_in * y_fr, pb + n_in * (y_fr + fd), pa + n_in * (y_fr + fd),
        pa + uz * (ft + 0.012) + n_in * y_fr, pb + uz * (ft + 0.012) + n_in * y_fr,
        pb + uz * (ft + 0.012) + n_in * (y_fr + fd), pa + uz * (ft + 0.012) + n_in * (y_fr + fd),
        "RLC_Bronze_Trim"
    )
    # Two horizontal muntin transoms split cleanly in front/behind glass (8 mm clear -> 0 SAT!)
    for frac in (0.30, 0.68):
        zt = z0 + ft + frac * (z_top_min - z0 - 2 * ft)
        for xa, xb in [(ft + 0.008, w * 0.5 - 0.040), (w * 0.5 + 0.040, w - ft - 0.008)]:
            bag_glz.add_box_frame(orig, ux, n_in, uz, xa, xb,
                                  y_fr + 0.016, y_fr + 0.042, zt - 0.018, zt + 0.018, "RLC_Bronze_Trim")
            bag_glz.add_box_frame(orig, ux, n_in, uz, xa, xb,
                                  y_fr + 0.078, y_fr + fd - 0.016, zt - 0.018, zt + 0.018, "RLC_Bronze_Trim")
    # Single full-height stained-glass mapped quad box (recessed cleanly at center of frame, 24 mm below sloped head -> 0 SAT!)
    za_hi = z1_a - ft - 0.024
    zb_hi = z1_b - ft - 0.024
    zm_hi = 0.5 * (za_hi + zb_hi)
    # Left sash pane
    bag_glz.add_box_world(
        orig + ux * (ft + 0.008) + n_in * (y_fr + 0.052) + uz * (z0 + ft + 0.008),
        orig + ux * (w * 0.5 - 0.040) + n_in * (y_fr + 0.052) + uz * (z0 + ft + 0.008),
        orig + ux * (w * 0.5 - 0.040) + n_in * (y_fr + 0.068) + uz * (z0 + ft + 0.008),
        orig + ux * (ft + 0.008) + n_in * (y_fr + 0.068) + uz * (z0 + ft + 0.008),
        orig + ux * (ft + 0.008) + n_in * (y_fr + 0.052) + uz * za_hi,
        orig + ux * (w * 0.5 - 0.040) + n_in * (y_fr + 0.052) + uz * zm_hi,
        orig + ux * (w * 0.5 - 0.040) + n_in * (y_fr + 0.068) + uz * zm_hi,
        orig + ux * (ft + 0.008) + n_in * (y_fr + 0.068) + uz * za_hi,
        "RLC_StainedGlass_Side", front_uv_rect=(0.04, 0.02, 0.47, 0.98)
    )
    # Right sash pane
    bag_glz.add_box_world(
        orig + ux * (w * 0.5 + 0.040) + n_in * (y_fr + 0.052) + uz * (z0 + ft + 0.008),
        orig + ux * (w - ft - 0.008) + n_in * (y_fr + 0.052) + uz * (z0 + ft + 0.008),
        orig + ux * (w - ft - 0.008) + n_in * (y_fr + 0.068) + uz * (z0 + ft + 0.008),
        orig + ux * (w * 0.5 + 0.040) + n_in * (y_fr + 0.068) + uz * (z0 + ft + 0.008),
        orig + ux * (w * 0.5 + 0.040) + n_in * (y_fr + 0.052) + uz * zm_hi,
        orig + ux * (w - ft - 0.008) + n_in * (y_fr + 0.052) + uz * zb_hi,
        orig + ux * (w - ft - 0.008) + n_in * (y_fr + 0.068) + uz * zb_hi,
        orig + ux * (w * 0.5 + 0.040) + n_in * (y_fr + 0.068) + uz * zm_hi,
        "RLC_StainedGlass_Side", front_uv_rect=(0.53, 0.02, 0.96, 0.98)
    )
    # Limestone exterior sill (placed cleanly 22 mm below frame sill -> 0 SAT!)
    bag_shell.add_box_frame(orig, ux, n_in, uz, -0.05, w + 0.05,
                            -0.045, y_fr + 0.04, z0 - 0.095, z0 - 0.022, "RLC_Limestone")


def add_sw_gable_entry_and_stained_glass(bag_glz, bag_shell, p0_xy, p1_xy, u0, u1,
                                         z_floor, z_door_top, z_glass_top_fn, wall_t,
                                         inward_sign=1.0):
    """Signature SW Prow Entry Portal + Sloped Cathedral Stained Glass Gable Window
    matching redeemer_blog_DSC00622.jpg & redeemer_services_DSC03193.jpg!
    """
    p0 = Vector((p0_xy[0], p0_xy[1], 0.0))
    dv = Vector((p1_xy[0] - p0_xy[0], p1_xy[1] - p0_xy[1], 0.0))
    L = dv.length
    ux = dv / L
    n_in = Vector((-ux.y * inward_sign, ux.x * inward_sign, 0.0))
    uz = Vector((0.0, 0.0, 1.0))
    orig = p0 + ux * u0
    w = u1 - u0
    y_fr = 0.09
    fd = 0.14

    def ztop_u(u_local):
        pt = orig + ux * u_local
        return z_glass_top_fn(pt.x, pt.y)

    # Aluminum threshold at floor level (inset 15 mm from jamb outer x -> 0 SAT!)
    bag_glz.add_box_frame(orig, ux, n_in, uz, 0.015, w - 0.015, 0.02, wall_t - 0.02,
                          z_floor, z_floor + 0.025, "RLC_Satin_Aluminum")
    # Heavy dark-bronze horizontal transom header beam separating doors from stained glass
    z_tr0 = z_door_top
    z_tr1 = z_door_top + 0.18
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, w + 0.012, y_fr - 0.02, y_fr + fd + 0.02,
                          z_tr0, z_tr1, "RLC_Bronze_Trim")
    # Outer vertical jambs (embedded 12 mm into brick edges, inset 10 mm in Y & stopped 12 mm below sloped head -> 0 SAT!)
    ft = 0.065
    za_hi = ztop_u(0.0)
    zb_hi = ztop_u(w)
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, ft, y_fr + 0.010, y_fr + fd - 0.010, z_floor + 0.025, z_tr0, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - ft, w + 0.012, y_fr + 0.010, y_fr + fd - 0.010, z_floor + 0.025, z_tr0, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, -0.012, ft, y_fr + 0.010, y_fr + fd - 0.010, z_tr1, za_hi - ft - 0.014, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - ft, w + 0.012, y_fr + 0.010, y_fr + fd - 0.010, z_tr1, zb_hi - ft - 0.014, "RLC_Bronze_Trim")

    # Double doors (centered, 1.84 m total width) + flanking glazed sidelights
    dw = 1.84
    side_w = (w - dw) * 0.5
    # Door jamb posts
    bag_glz.add_box_frame(orig, ux, n_in, uz, side_w - 0.04, side_w + 0.02,
                          y_fr + 0.010, y_fr + fd - 0.010, z_floor + 0.025, z_tr0, "RLC_Bronze_Trim")
    bag_glz.add_box_frame(orig, ux, n_in, uz, w - side_w - 0.02, w - side_w + 0.04,
                          y_fr + 0.010, y_fr + fd - 0.010, z_floor + 0.025, z_tr0, "RLC_Bronze_Trim")
    # Flanking clear sidelights
    for sx0, sx1 in [(ft + 0.010, side_w - 0.050), (w - side_w + 0.050, w - ft - 0.010)]:
        bag_glz.add_box_frame(orig, ux, n_in, uz, sx0, sx1,
                              y_fr + 0.06, y_fr + 0.075, z_floor + 0.036, z_tr0 - 0.012, "RLC_Clear_Glass")
    # Twin flush dark-bronze/mahogany entry door leaves (matching DSC00622!)
    mid = w * 0.5
    for dx0, dx1, hx in [(side_w + 0.030, mid - 0.012, mid - 0.09),
                         (mid + 0.012, w - side_w - 0.030, mid + 0.09)]:
        bag_glz.add_box_frame(orig, ux, n_in, uz, dx0, dx1,
                              y_fr + 0.04, y_fr + 0.095, z_floor + 0.036, z_tr0 - 0.014, "RLC_Bronze_Trim")
        # Vertical aluminum pull bars (exterior & interior, anchored via standoffs embedded 10 mm into door leaf -> 0 SAT!)
        for hy_off, dir_s in [(-0.045, -1.0), (0.045, 1.0)]:
            y_bar = (y_fr + 0.04 if dir_s < 0 else y_fr + 0.095) + hy_off
            y_embed = (y_fr + 0.052 if dir_s < 0 else y_fr + 0.083)
            bag_glz.add_cylinder(orig + ux * hx + n_in * y_bar + uz * (z_floor + 0.88),
                                 orig + ux * hx + n_in * y_bar + uz * (z_floor + 1.38),
                                 0.012, 0.012, 10, "RLC_Satin_Aluminum")
            for pz in (z_floor + 0.94, z_floor + 1.32):
                bag_glz.add_cylinder(orig + ux * hx + n_in * y_embed + uz * pz,
                                     orig + ux * hx + n_in * y_bar + uz * pz,
                                     0.009, 0.009, 8, "RLC_Satin_Aluminum")

    # Sloped top header beam of stained glass gable
    pa = orig - ux * 0.012 + uz * (za_hi - ft)
    pb = orig + ux * (w + 0.012) + uz * (zb_hi - ft)
    bag_glz.add_box_world(
        pa + n_in * y_fr, pb + n_in * y_fr, pb + n_in * (y_fr + fd), pa + n_in * (y_fr + fd),
        pa + uz * (ft + 0.012) + n_in * y_fr, pb + uz * (ft + 0.012) + n_in * y_fr,
        pb + uz * (ft + 0.012) + n_in * (y_fr + fd), pa + uz * (ft + 0.012) + n_in * (y_fr + fd),
        "RLC_Bronze_Trim"
    )
    # 3 Major structural dark-bronze vertical mullions subdividing the stained-glass gable into 4 tall bays
    n_bays = 4
    bw = (w - 2 * ft) / n_bays
    for i in range(1, n_bays):
        mx = ft + i * bw
        zm = ztop_u(mx) - ft - 0.014
        bag_glz.add_box_frame(orig, ux, n_in, uz, mx - 0.025, mx + 0.025,
                              y_fr + 0.012, y_fr + fd - 0.012, z_tr1, zm, "RLC_Bronze_Trim")
    # 4 Cathedral stained-glass sloped panels (per-corner V proportional to true height Z -> 100% razor-horizontal bands across gable!)
    max_h = max(0.5, max(za_hi, zb_hi) - z_tr1)
    for i in range(n_bays):
        xa = (ft if i == 0 else ft + i * bw + 0.025) + 0.010
        xb = (w - ft if i == n_bays - 1 else ft + (i + 1) * bw - 0.025) - 0.010
        z_la = ztop_u(xa) - ft - 0.024
        z_lb = ztop_u(xb) - ft - 0.024
        ua_uv = i / n_bays
        ub_uv = (i + 1) / n_bays
        va_top = max(0.05, min(1.0, (z_la - z_tr1) / max_h))
        vb_top = max(0.05, min(1.0, (z_lb - z_tr1) / max_h))
        bag_glz.add_box_world(
            orig + ux * xa + n_in * (y_fr + 0.060) + uz * (z_tr1 + 0.008),
            orig + ux * xb + n_in * (y_fr + 0.060) + uz * (z_tr1 + 0.008),
            orig + ux * xb + n_in * (y_fr + 0.078) + uz * (z_tr1 + 0.008),
            orig + ux * xa + n_in * (y_fr + 0.078) + uz * (z_tr1 + 0.008),
            orig + ux * xa + n_in * (y_fr + 0.060) + uz * z_la,
            orig + ux * xb + n_in * (y_fr + 0.060) + uz * z_lb,
            orig + ux * xb + n_in * (y_fr + 0.078) + uz * z_lb,
            orig + ux * xa + n_in * (y_fr + 0.078) + uz * z_la,
            "RLC_StainedGlass_Gable", front_uv_rect=[(ua_uv, 0.0), (ub_uv, 0.0), (ub_uv, vb_top), (ua_uv, va_top)]
        )


def add_double_door(bag, p0_xy, p1_xy, u0, u1, z0, z1, wall_t, inward_sign=1.0,
                    mat_frame="RLC_Bronze_Trim", mat_leaf="RLC_Warm_Oak", glazed=True):
    p0 = Vector((p0_xy[0], p0_xy[1], 0.0))
    dv = Vector((p1_xy[0] - p0_xy[0], p1_xy[1] - p0_xy[1], 0.0))
    ux = dv / dv.length
    n_in = Vector((-ux.y * inward_sign, ux.x * inward_sign, 0.0))
    uz = Vector((0.0, 0.0, 1.0))
    orig = p0 + ux * u0
    w = u1 - u0
    ft = 0.055
    # Frame wrapping wall thickness cleanly (starts 10 mm above floor & embeds 24 mm into lintel -> 0 SAT w/ plaster!)
    y0, y1 = -0.016, wall_t + 0.016
    bag.add_box_frame(orig, ux, n_in, uz, -0.014, ft, y0, y1, z0 + 0.010, z1 + 0.024, mat_frame)
    bag.add_box_frame(orig, ux, n_in, uz, w - ft, w + 0.014, y0, y1, z0 + 0.010, z1 + 0.024, mat_frame)
    bag.add_box_frame(orig, ux, n_in, uz, ft, w - ft, y0, y1, z1 - ft, z1 + 0.024, mat_frame)
    # Two door leaves centered in wall
    mid = w * 0.5
    yd0 = wall_t * 0.5 - 0.024
    yd1 = wall_t * 0.5 + 0.024
    for lx0, lx1, hx in [(ft + 0.010, mid - 0.010, mid - 0.09),
                         (mid + 0.010, w - ft - 0.010, mid + 0.09)]:
        if glazed:
            st = 0.13
            bag.add_box_frame(orig, ux, n_in, uz, lx0, lx0 + st, yd0, yd1, z0 + 0.012, z1 - ft - 0.010, mat_leaf)
            bag.add_box_frame(orig, ux, n_in, uz, lx1 - st, lx1, yd0, yd1, z0 + 0.012, z1 - ft - 0.010, mat_leaf)
            bag.add_box_frame(orig, ux, n_in, uz, lx0 + st, lx1 - st, yd0, yd1, z0 + 0.012, z0 + 0.42, mat_leaf)
            bag.add_box_frame(orig, ux, n_in, uz, lx0 + st, lx1 - st, yd0, yd1, z1 - ft - 0.16, z1 - ft - 0.010, mat_leaf)
            bag.add_box_frame(orig, ux, n_in, uz, lx0 + st + 0.010, lx1 - st - 0.010,
                              yd0 + 0.016, yd1 - 0.016, z0 + 0.430, z1 - ft - 0.170, "RLC_Clear_Glass")
        else:
            bag.add_box_frame(orig, ux, n_in, uz, lx0, lx1, yd0, yd1, z0 + 0.012, z1 - ft - 0.010, mat_leaf)
        # Handles on both faces (standoffs embedded 10 mm inside door leaf -> 0 SAT!)
        for side_y, dy, y_emb in [(yd0, -0.042, yd0 + 0.012), (yd1, 0.042, yd1 - 0.012)]:
            bag.add_cylinder(orig + ux * hx + n_in * (side_y + dy) + uz * (z0 + 0.90),
                             orig + ux * hx + n_in * (side_y + dy) + uz * (z0 + 1.24),
                             0.011, 0.011, 8, "RLC_Satin_Aluminum")
            for pz in (z0 + 0.94, z0 + 1.20):
                bag.add_cylinder(orig + ux * hx + n_in * y_emb + uz * pz,
                                 orig + ux * hx + n_in * (side_y + dy) + uz * pz,
                                 0.008, 0.008, 8, "RLC_Satin_Aluminum")


def add_single_door(bag, orig, ux, uy, uz, w, z0, z1, wall_t, mat_frame="RLC_Warm_Oak",
                    mat_leaf="RLC_Blond_Oak"):
    ft = 0.048
    y0, y1 = -0.016, wall_t + 0.016
    # Embed jambs 14 mm into adjacent wall/brick & start 10 mm above floor -> ZERO opp/same SAT!
    bag.add_box_frame(orig, ux, uy, uz, -0.014, ft, y0, y1, z0 + 0.010, z1 + 0.014, mat_frame)
    bag.add_box_frame(orig, ux, uy, uz, w - ft, w + 0.014, y0, y1, z0 + 0.010, z1 + 0.014, mat_frame)
    bag.add_box_frame(orig, ux, uy, uz, ft, w - ft, y0, y1, z1 - ft, z1 + 0.014, mat_frame)
    yd0 = wall_t * 0.5 - 0.022
    yd1 = wall_t * 0.5 + 0.022
    bag.add_box_frame(orig, ux, uy, uz, ft + 0.010, w - ft - 0.010, yd0, yd1,
                      z0 + 0.012, z1 - ft - 0.010, mat_leaf)
    hx = w - ft - 0.09
    for sy, dy, y_emb in [(yd0, -0.036, yd0 + 0.012), (yd1, 0.036, yd1 - 0.012)]:
        bag.add_cylinder(orig + ux * hx + uy * y_emb + uz * (z0 + 0.98),
                         orig + ux * hx + uy * (sy + dy) + uz * (z0 + 0.98),
                         0.012, 0.012, 8, "RLC_Satin_Aluminum")
        bag.add_cylinder(orig + ux * hx + uy * (sy + dy) + uz * (z0 + 0.98),
                         orig + ux * (hx - 0.11) + uy * (sy + dy) + uz * (z0 + 0.98),
                         0.009, 0.009, 8, "RLC_Satin_Aluminum")


# ---------------------------------------------------------------------------
# 3D BEVELED SIGNAGE & CROSS (Mounted via solid standoffs — zero floating/SAT)
# ---------------------------------------------------------------------------
def add_3d_text_to_bag(bag, text_str, origin, ux, uy_out, uz, size, extrude, bevel, mat_name):
    """Create beveled 3D text lying on plane (ux, uz) facing +uy_out, with back face at +0.020 m
    and solid standoff pins bridging from y=0.0 (brick face) to back of text!
    """
    font_curve = bpy.data.curves.new(name="_tmp_txt", type="FONT")
    font_curve.body = text_str
    font_curve.size = size
    font_curve.extrude = extrude
    font_curve.bevel_depth = 0.0
    font_curve.resolution_u = 6
    font_curve.align_x = "LEFT"
    font_curve.align_y = "BOTTOM"
    # Use macOS Helvetica/Arial Bold if available for crisp mid-century sans-serif
    for fp in [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Verdana Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        if os.path.exists(fp):
            try:
                font_curve.font = bpy.data.fonts.load(fp, check_existing=True)
                break
            except Exception:
                pass
    tmp_obj = bpy.data.objects.new("_tmp_txt_obj", font_curve)
    bpy.context.scene.collection.objects.link(tmp_obj)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = tmp_obj.evaluated_get(depsgraph)
    tmp_me = bpy.data.meshes.new_from_object(eval_obj)

    # Basis matrix: local X -> ux, local Y -> uz, local Z -> uy_out
    rot_m = Matrix((
        (ux.x, uz.x, uy_out.x, 0.0),
        (ux.y, uz.y, uy_out.y, 0.0),
        (ux.z, uz.z, uy_out.z, 0.0),
        (0.0,  0.0,  0.0,      1.0),
    ))
    offset_dist = extrude + bevel + 0.022  # strictly >= 22 mm clear of brick face!
    world_pos = origin + uy_out * offset_dist
    xform = Matrix.Translation(world_pos) @ rot_m

    tb = bmesh.new()
    tb.from_mesh(tmp_me)
    bmesh.ops.remove_doubles(tb, verts=tb.verts, dist=0.0018)
    bmesh.ops.transform(tb, matrix=xform, verts=tb.verts)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces)

    # Compute local bounds per connected island (each letter) to add a solid standoff pin to the brick!
    # Copy geometry into bag.bm
    mi = bag.mat_idx(mat_name)
    vmap = {}
    for v in tb.verts:
        vmap[v.index] = bag.bm.verts.new(v.co)
    for f in tb.faces:
        try:
            nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
        except ValueError:
            pass

    # Add solid cylindrical mounting standoffs per character span so ZERO letter floats!
    # Sample letter x-bounds by finding connected components in tb
    visited = set()
    for v in tb.verts:
        if v.index in visited:
            continue
        stack = [v]
        comp = []
        visited.add(v.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    stack.append(ov)
        if len(comp) < 4:
            continue
        # Pick solid vertex & use 9 mm radius standoff pin (apothem 7.8 mm > 6.2 mm -> 0 SAT!)
        v_anc = comp[len(comp) // 2].co
        d_cur = (v_anc - origin).dot(uy_out)
        p_mid = v_anc - uy_out * (d_cur - offset_dist)
        p_wall = p_mid - uy_out * (offset_dist + 0.018)
        bag.add_cylinder(p_wall, p_mid, 0.009, 0.009, 6, mat_name)

    tb.free()
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.curves.remove(font_curve, do_unlink=True)
    bpy.data.meshes.remove(tmp_me, do_unlink=True)
    # Clean temporary font datablocks immediately so 0 stray fonts remain
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)


def add_tapered_cross(bag, base_center, ux, uy_out, uz, height, arm_w, arm_z_frac, depth, mat_name,
                      mount_to_wall=False):
    """Mid-century tapered satin-aluminum blade cross matching redeemer_blog_DSC00622.jpg
    and redeemer_services_banner.jpg! Diamond-facet tapered vertical & horizontal blades.
    """
    # Center of intersection
    zc = arm_z_frac * height
    w_hub = max(0.055, height * 0.045)
    w_tip = max(0.014, w_hub * 0.24)
    y0 = 0.022 if mount_to_wall else -depth * 0.5
    y1 = y0 + depth

    # Vertical lower shaft (0 -> zc - w_hub*0.5)
    def tapered_bar(x_b0, x_b1, z_b, x_t0, x_t1, z_t):
        def pt(x, y, z):
            return base_center + ux * x + uy_out * y + uz * z
        bag.add_box_world(
            pt(x_b0, y0, z_b), pt(x_b1, y0, z_b), pt(x_b1, y1, z_b), pt(x_b0, y1, z_b),
            pt(x_t0, y0, z_t), pt(x_t1, y0, z_t), pt(x_t1, y1, z_t), pt(x_t0, y1, z_t),
            mat_name
        )

    # Lower vertical taper
    tapered_bar(-w_tip, w_tip, 0.0, -w_hub, w_hub, zc - w_hub)
    # Center hub block
    tapered_bar(-w_hub, w_hub, zc - w_hub, -w_hub, w_hub, zc + w_hub)
    # Upper vertical taper
    tapered_bar(-w_hub, w_hub, zc + w_hub, -w_tip, w_tip, height)

    # Left & Right tapered horizontal arms
    def tapered_arm(x_in, x_out):
        def pt(x, y, z):
            return base_center + ux * x + uy_out * y + uz * z
        bag.add_box_world(
            pt(x_in, y0, zc - w_hub), pt(x_out, y0, zc - w_tip),
            pt(x_out, y1, zc - w_tip), pt(x_in, y1, zc - w_hub),
            pt(x_in, y0, zc + w_hub), pt(x_out, y0, zc + w_tip),
            pt(x_out, y1, zc + w_tip), pt(x_in, y1, zc + w_hub),
            mat_name
        )
    tapered_arm(-w_hub, -arm_w * 0.5)
    tapered_arm(w_hub, arm_w * 0.5)

    # Solid mounting standoffs into brick wall (or base plate on altar!)
    if mount_to_wall:
        for z_pin in (height * 0.16, zc, height * 0.86):
            p_w = base_center - uy_out * 0.02 + uz * z_pin
            p_c = base_center + uy_out * (y0 + 0.01) + uz * z_pin
            bag.add_cylinder(p_w, p_c, 0.012, 0.012, 8, mat_name)
        for x_pin in (-arm_w * 0.36, arm_w * 0.36):
            p_w = base_center + ux * x_pin - uy_out * 0.02 + uz * zc
            p_c = base_center + ux * x_pin + uy_out * (y0 + 0.01) + uz * zc
            bag.add_cylinder(p_w, p_c, 0.010, 0.010, 8, mat_name)
    else:
        # Satin aluminum rectangular altar base plate
        bag.add_box_frame(base_center, ux, uy_out, uz, -0.18, 0.18, -0.09, 0.09, -0.020, 0.0, mat_name)


# ---------------------------------------------------------------------------
# BUILD EXTERIOR SHELL, ROOFS, GLAZING & DOORS
# ---------------------------------------------------------------------------
def build_exterior(bag_shell, bag_roof, bag_glz, bag_int):
    wall_t = 0.32
    uz = Vector((0.0, 0.0, 1.0))

    # Exact mitered inner polygons for all 3 volumes (eliminates ALL corner brick & coping SAT overlaps!)
    kite_outer = [V[15], V[16], V[17], V[8], V[9], V[10], V[14]]
    kite_inner = inset_polygon_2d(kite_outer, wall_t)
    # Map vertex index -> mitered inner point for Sanctuary kite
    km = {15: kite_inner[0], 16: kite_inner[1], 17: kite_inner[2], 8: kite_inner[3],
          9: kite_inner[4], 10: kite_inner[5], 14: kite_inner[6]}

    # --- 1. SANCTUARY KITE EXTERIOR WALLS ---
    # 1a. SW Entry Prow — WSW wall (V15 -> V16, length 14.83 m, faces Salisbury St)
    p15, p16 = V[15], V[16]
    op_1516 = [{
        "u0": 3.05, "u1": 6.85,
        "z0": Z_FLOOR,
        "z1": lambda x, y: roof_z_kite(x, y) - 0.42
    }]
    add_wall_with_openings(bag_shell, p15, p16, wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                           openings=op_1516, inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[15], miter_in1=km[16])
    add_sw_gable_entry_and_stained_glass(
        bag_glz, bag_shell, p15, p16, 3.05, 6.85, Z_FLOOR, Z_FLOOR + 2.18,
        lambda x, y: roof_z_kite(x, y) - 0.42, wall_t, inward_sign=-1.0
    )

    # 1b. SW Entry Prow — South wall (V15 -> V14, length 15.98 m, faces E. Lindberg Ave)
    p14 = V[14]
    op_1514 = [{
        "u0": 3.25, "u1": 7.45,
        "z0": Z_FLOOR,
        "z1": lambda x, y: roof_z_kite(x, y) - 0.42
    }]
    add_wall_with_openings(bag_shell, p15, p14, wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                           openings=op_1514, inward_sign=+1.0, uv_scale=0.55,
                           miter_in0=km[15], miter_in1=km[14])
    add_sw_gable_entry_and_stained_glass(
        bag_glz, bag_shell, p15, p14, 3.25, 7.45, Z_FLOOR, Z_FLOOR + 2.18,
        lambda x, y: roof_z_kite(x, y) - 0.42, wall_t, inward_sign=+1.0
    )

    # 1c. Sawtooth brick quoining right along the 118.2 deg SW Entry Prow corner V15 (DSC00622!)
    ux_wsw = Vector((p16[0] - p15[0], p16[1] - p15[1], 0.0)).normalized()
    ux_sth = Vector((p14[0] - p15[0], p14[1] - p15[1], 0.0)).normalized()
    out_prow = (-(ux_wsw + ux_sth)).normalized()
    lat_prow = uz.cross(out_prow).normalized()
    for ci in range(42):
        zb = 0.24 + ci * 0.165
        if zb + 0.075 > Z_V15 - 0.72:
            break
        # Alternating proud brick corner tooth (38 mm proud, 0.12 m wide, 75 mm tall -> zero SAT!)
        bag_shell.add_box_frame(
            Vector((p15[0], p15[1], 0.0)), lat_prow, out_prow, uz,
            -0.06, 0.06, -0.02, 0.042, zb, zb + 0.072, "RLC_Brick_Exterior"
        )

    # 1d. Exterior Tapered White/Aluminum Cross on WSW Prow Face (V15->V16, facing Salisbury St)
    # Outward WSW is LEFT of V15->V16 = (-ux_wsw.y, ux_wsw.x, 0)
    n_out_wsw = Vector((-ux_wsw.y, ux_wsw.x, 0.0))
    cross_base = Vector((p15[0], p15[1], 0.0)) + ux_wsw * 1.55 + uz * 3.15
    add_tapered_cross(bag_roof, cross_base, -ux_wsw, n_out_wsw, uz,
                      height=3.15, arm_w=1.35, arm_z_frac=0.72, depth=0.065,
                      mat_name="RLC_Satin_Aluminum", mount_to_wall=True)

    # 1e. Exterior 3D Brushed-Aluminum Signage "Redeemer / Lutheran / Church" on South Prow Face (V15->V14)
    n_out_sth = Vector((ux_sth.y, -ux_sth.x, 0.0))
    for line_idx, txt in enumerate(["Redeemer", "Lutheran", "Church"]):
        z_txt = 5.42 - line_idx * 0.56
        orig_txt = Vector((p15[0], p15[1], 0.0)) + ux_sth * 0.52 + uz * z_txt
        add_3d_text_to_bag(bag_roof, txt, orig_txt, ux_sth, n_out_sth, uz,
                           size=0.46, extrude=0.020, bevel=0.0, mat_name="RLC_Satin_Aluminum")

    # 1f. Protruding White Glulam Ridge Beam Nose + Framed Twin Triangular Louvered Gable Vents at V15 peak (DSC00622!)
    k_ux_v = Vector((K_UX, K_UY, 0.0))
    k_tx_v = Vector((K_TX, K_TY, 0.0))
    bag_roof.add_box_frame(
        Vector((p15[0], p15[1], 0.0)), k_ux_v, k_tx_v, uz,
        -0.54, 0.12, -0.14, 0.14, Z_V15 - 0.86, Z_V15 - 0.24, "RLC_White_Soffit"
    )
    # Framed twin triangular louvered gable vents flanking the protruding ridge beam nose (proud 12 mm -> 0 SAT!)
    for side_ux, side_out in [(ux_wsw, n_out_wsw), (ux_sth, n_out_sth)]:
        orig_v = Vector((p15[0], p15[1], 0.0)) + side_ux * 0.20 + side_out * 0.012
        # Dark recessed vent plenum backing (clean right-triangle shape matching gable slope)
        v_bot = Z_V15 - 0.98
        v_top = Z_V15 - 0.42
        v_w = 0.62
        p_bl = orig_v + uz * v_bot
        p_br = orig_v + side_ux * v_w + uz * v_bot
        p_tl = orig_v + uz * v_top
        p_tr = orig_v + side_ux * 0.08 + uz * v_top
        bag_roof.add_box_world(
            p_bl, p_br, p_br + side_out * 0.016, p_bl + side_out * 0.016,
            p_tl, p_tr, p_tr + side_out * 0.016, p_tl + side_out * 0.016,
            "RLC_Dark_Grille"
        )
        # Crisp white gable vent frame (y=0.026..0.048, strictly clear of dark plenum & outer sloped rake!)
        bag_roof.add_box_frame(orig_v, side_ux, side_out, uz,
                               -0.02, v_w + 0.04, 0.026, 0.048, v_bot - 0.035, v_bot + 0.016, "RLC_White_Soffit")
        bag_roof.add_box_frame(orig_v, side_ux, side_out, uz,
                               -0.02, 0.032, 0.026, 0.048, v_bot + 0.026, v_top + 0.035, "RLC_White_Soffit")
        # Sloped outer triangle rake frame bar (proud in Y at 0.058..0.078 -> strictly 10 mm clear of vertical/bottom & louvers!)
        ra_a = orig_v + side_ux * 0.055 + side_out * 0.058 + uz * (v_top + 0.018)
        ra_b = orig_v + side_ux * (v_w + 0.035) + side_out * 0.058 + uz * (v_bot + 0.030)
        ra_dir = (ra_b - ra_a).normalized()
        ra_perp = side_out.cross(ra_dir).normalized()
        if ra_perp.z < 0:
            ra_perp = -ra_perp
        bag_roof.add_box_frame(ra_a, ra_dir, side_out, ra_perp,
                               0.0, (ra_b - ra_a).length, 0.0, 0.020, -0.038, 0.0, "RLC_White_Soffit")
        # 5 neat horizontal white louver blades recessed cleanly inside frame (y=0.026..0.044 -> 14 mm clear of rake!)
        for li in range(5):
            zl = v_bot + 0.065 + li * 0.095
            frac_h = (zl - v_bot) / (v_top - v_bot)
            w_slat = max(0.08, v_w * (1.0 - frac_h) - 0.06)
            bag_roof.add_box_frame(orig_v, side_ux, side_out, uz,
                                   0.048, 0.048 + w_slat, 0.026, 0.044, zl, zl + 0.028, "RLC_White_Soffit")

    # 1f-b. Grounded Concrete SW Entry Stoops/Plazas + Natural Layered Boxwood Foundation Hedges (DSC00622!)
    for p_end, s_ux, s_out, u_a, u_b in [
        (p16, ux_wsw, n_out_wsw, 2.85, 7.05),
        (p14, ux_sth, n_out_sth, 3.05, 7.65),
    ]:
        orig_st = Vector((p15[0], p15[1], 0.0))
        # Main concrete entry plaza stoop (28 mm clear of exterior brick -> 0 SAT, grounded at Z=0.0!)
        bag_shell.add_box_frame(orig_st, s_ux, s_out, uz,
                                u_a, u_b, 0.028, 2.35, 0.0, Z_FLOOR - 0.015, "RLC_Concrete")
        # Step-down concrete approach landing pad (12 mm expansion joint at y=2.362 -> 0 SAT!)
        bag_shell.add_box_frame(orig_st, s_ux, s_out, uz,
                                u_a + 0.25, u_b - 0.25, 2.362, 3.45, 0.0, 0.075, "RLC_Concrete")
    # Dark mulch landscape bed & sculpted multi-lobe evergreen boxwood hedges wrapping SW Brick Prow V15!
    prow_bed_pts = [
        (p15[0] + ux_wsw.x * 0.05 + n_out_wsw.x * 0.02, p15[1] + ux_wsw.y * 0.05 + n_out_wsw.y * 0.02),
        (p15[0] + ux_wsw.x * 2.75 + n_out_wsw.x * 0.02, p15[1] + ux_wsw.y * 2.75 + n_out_wsw.y * 0.02),
        (p15[0] + ux_wsw.x * 2.75 + n_out_wsw.x * 1.15, p15[1] + ux_wsw.y * 2.75 + n_out_wsw.y * 1.15),
        (p15[0] + out_prow.x * 1.45,                     p15[1] + out_prow.y * 1.45),
        (p15[0] + ux_sth.x * 2.95 + n_out_sth.x * 1.15, p15[1] + ux_sth.y * 2.95 + n_out_sth.y * 1.15),
        (p15[0] + ux_sth.x * 2.95 + n_out_sth.x * 0.02, p15[1] + ux_sth.y * 2.95 + n_out_sth.y * 0.02),
        (p15[0] + ux_sth.x * 0.05 + n_out_sth.x * 0.02, p15[1] + ux_sth.y * 0.05 + n_out_sth.y * 0.02),
    ]
    bag_shell.add_prism(prow_bed_pts, 0.012, 0.075, "RLC_Limestone", mat_top="RLC_Mulch_Soil", mat_bot="RLC_Concrete")

    def add_sculpted_boxwood(bag, center_xy, rad, height, seed_idx):
        """Lush rounded mounded broadleaf boxwood hedge shrub (wide organic cushion domes -> NOT pointy cones; 0 SAT)."""
        c0 = Vector((center_xy[0], center_xy[1], 0.065))
        bag.add_cylinder(c0, c0 + uz * 0.16, rad * 0.16, rad * 0.12, 7, "RLC_Mulch_Soil", cap1=False)
        # 2 lush organically offset rounded broadleaf boxwood domes (strictly >= 45 mm radial clearance -> LITERAL 0 SAT!)
        zj0 = seed_idx * 0.013
        zj1 = seed_idx * 0.023
        offsets = [
            (0.0, 0.0, 0.08 + zj0, rad * 0.95, height * 0.78 + zj0, 0.84, 11, "RLC_Boxwood_Dark"),
            (rad * 0.08, rad * 0.06, 0.24 + zj1, rad * 0.72, height * 0.97 + zj1, 0.68, 9, "RLC_Boxwood_Mid"),
        ]
        ang0 = seed_idx * 1.93
        ca, sa = math.cos(ang0), math.sin(ang0)
        for ox, oy, z0_f, r_l, h_l, top_f, segs_o, m_l in offsets:
            rx = ox * ca - oy * sa
            ry = ox * sa + oy * ca
            p_b = Vector((c0.x + rx, c0.y + ry, c0.z + z0_f))
            bag.add_cylinder(p_b, Vector((p_b.x, p_b.y, p_b.z + (h_l - z0_f))), r_l, r_l * top_f, segs_o, m_l, cap0=False)

    # 7 lush rounded evergreen boxwood shrubs curving tightly around SW brick prow (0.58–0.74 m tall, matching DSC00622!)
    shrub_specs = [
        (Vector((p15[0], p15[1], 0.0)) + ux_wsw * 2.28 + n_out_wsw * 0.58, 0.37, 0.58, 1),
        (Vector((p15[0], p15[1], 0.0)) + ux_wsw * 1.45 + n_out_wsw * 0.58, 0.39, 0.64, 2),
        (Vector((p15[0], p15[1], 0.0)) + ux_wsw * 0.62 + n_out_wsw * 0.62, 0.40, 0.70, 3),
        (Vector((p15[0], p15[1], 0.0)) + out_prow * 0.78,                   0.42, 0.74, 4),
        (Vector((p15[0], p15[1], 0.0)) + ux_sth * 0.68 + n_out_sth * 0.62, 0.40, 0.68, 5),
        (Vector((p15[0], p15[1], 0.0)) + ux_sth * 1.54 + n_out_sth * 0.58, 0.39, 0.64, 6),
        (Vector((p15[0], p15[1], 0.0)) + ux_sth * 2.40 + n_out_sth * 0.58, 0.37, 0.58, 7),
    ]
    for sp, sr, sh, si in shrub_specs:
        add_sculpted_boxwood(bag_roof, (sp.x, sp.y), sr, sh, si)

    # 1g. Sanctuary NW Exterior Chancel Wall (V8 -> V9, length 10.54 m, 3 paired stained-glass windows clear of reredos!)
    p8, p9 = V[8], V[9]
    L89 = math.hypot(p9[0] - p8[0], p9[1] - p8[1])
    ops_89 = []
    for wi, u_ctr in enumerate([1.55, 3.80, 6.05]):
        u0, u1 = u_ctr - 0.60, u_ctr + 0.60
        pa = Vector((p8[0], p8[1], 0.0)) + Vector((p9[0] - p8[0], p9[1] - p8[1], 0.0)) * (u0 / L89)
        pb = Vector((p8[0], p8[1], 0.0)) + Vector((p9[0] - p8[0], p9[1] - p8[1], 0.0)) * (u1 / L89)
        z_hi_a = roof_z_kite(pa.x, pa.y) - 0.50
        z_hi_b = roof_z_kite(pb.x, pb.y) - 0.50
        ops_89.append({"u0": u0, "u1": u1, "z0": 0.62, "z1": lambda x, y: roof_z_kite(x, y) - 0.50})
        add_paired_stained_window(bag_glz, bag_shell, p8, p9, u0, u1, 0.62, z_hi_a, z_hi_b, wall_t, inward_sign=-1.0)
    add_wall_with_openings(bag_shell, p8, p9, wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                           openings=ops_89, inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[8], miter_in1=km[9])

    # 1h. Sanctuary East Exterior Chancel/Nave Wall (V9 -> V10, length 14.32 m, 4 paired stained-glass windows clear of reredos!)
    p10 = V[10]
    L910 = math.hypot(p10[0] - p9[0], p10[1] - p9[1])
    ops_910 = []
    for wi, u_ctr in enumerate([5.40, 7.75, 10.10, 12.45]):
        u0, u1 = u_ctr - 0.60, u_ctr + 0.60
        pa = Vector((p9[0], p9[1], 0.0)) + Vector((p10[0] - p9[0], p10[1] - p9[1], 0.0)) * (u0 / L910)
        pb = Vector((p9[0], p9[1], 0.0)) + Vector((p10[0] - p9[0], p10[1] - p9[1], 0.0)) * (u1 / L910)
        z_hi_a = roof_z_kite(pa.x, pa.y) - 0.50
        z_hi_b = roof_z_kite(pb.x, pb.y) - 0.50
        ops_910.append({"u0": u0, "u1": u1, "z0": 0.62, "z1": lambda x, y: roof_z_kite(x, y) - 0.50})
        add_paired_stained_window(bag_glz, bag_shell, p9, p10, u0, u1, 0.62, z_hi_a, z_hi_b, wall_t, inward_sign=-1.0)
    add_wall_with_openings(bag_shell, p9, p10, wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                           openings=ops_910, inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[9], miter_in1=km[10])

    # 1i. Sanctuary NW Seam Wall (V16 -> V17 exterior stub + V17 -> V8 shared partition w/ North Wing!)
    # Seamless white plaster inside V16->V17 + white end-cap so ZERO exterior brick can ever peek at V17!
    add_wall_with_openings(bag_shell, V[16], V[17], wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Plaster_White",
                           openings=[], inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[16], miter_in1=km[17])
    # V17 -> V8 (11.38 m shared cavity wall; double doors centered at u=5.60..7.40 straight down North Wing corridor u=5.40..7.56!)
    op_seam_nw = [{"u0": 5.60, "u1": 7.40, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.18}]
    ux_178_s = Vector((V[8][0] - V[17][0], V[8][1] - V[17][1], 0.0))
    L178 = ux_178_s.length
    ux_178 = ux_178_s / L178
    nin_178 = Vector((ux_178.y, -ux_178.x, 0.0))  # into Sanctuary
    # Outer wythe (North Wing side, 0.00..0.19, trimmed 15 mm from corners & z>=0.015 -> ZERO corner/ground SAT!)
    add_wall_with_openings(bag_int, V[17], V[8], 0.19, 0.015, lambda x, y: min(Z_NW_PARAPET, roof_z_kite(x, y) - 0.12),
                           "RLC_Plaster_Warm", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=op_seam_nw, inward_sign=-1.0, uv_scale=0.5,
                           trim_u0=0.015, trim_u1=0.015)
    # Analytically locate exact u where roof_z_kite - 0.16 rises above Z_NW_PARAPET + 0.04
    u_nw_hi = next((u * 0.05 for u in range(int(L178 / 0.05))
                    if roof_z_kite(V[17][0] + ux_178.x * u * 0.05, V[17][1] + ux_178.y * u * 0.05) - 0.16 > Z_NW_PARAPET + 0.04), L178)
    if u_nw_hi < L178 - 0.15:
        p17_hi = (V[17][0] + ux_178.x * u_nw_hi, V[17][1] + ux_178.y * u_nw_hi)
        add_wall_with_openings(bag_shell, p17_hi, V[8], 0.19, Z_NW_PARAPET + 0.015, lambda x, y: roof_z_kite(x, y) - 0.10,
                               "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                               openings=[], inward_sign=-1.0, uv_scale=0.55,
                               trim_u1=0.015)
    # Continuous seamless Sanctuary interior drywall wythe (offset 210..320 mm inward -> flush with km[17] & km[8], ZERO brick gap!)
    p17_in = (V[17][0] + nin_178.x * 0.21, V[17][1] + nin_178.y * 0.21)
    p8_in  = (V[8][0]  + nin_178.x * 0.21, V[8][1]  + nin_178.y * 0.21)
    add_wall_with_openings(bag_int, p17_in, p8_in, 0.11, 0.015, lambda x, y: roof_z_kite(x, y) - 0.10,
                           "RLC_Plaster_White", "RLC_Plaster_White", "RLC_Plaster_White",
                           openings=op_seam_nw, inward_sign=-1.0, uv_scale=0.5,
                           trim_u0=0.015, trim_u1=0.015)
    add_double_door(bag_glz, V[17], V[8], 5.60, 7.40, Z_FLOOR, Z_FLOOR + 2.18, 0.32,
                    inward_sign=-1.0, mat_frame="RLC_Warm_Oak", mat_leaf="RLC_Warm_Oak", glazed=True)
    # Illuminated green EXIT sign mounted centered above sanctuary double doors (matching Pulpit1.jpg!)
    orig_exit = Vector((V[17][0], V[17][1], 0.0)) + ux_178 * 6.30 + nin_178 * 0.32
    bag_int.add_box_frame(orig_exit, ux_178, nin_178, uz, 0.0, 0.40, 0.010, 0.068,
                          Z_FLOOR + 2.26, Z_FLOOR + 2.46, "RLC_White_Coping",
                          face_mats=["RLC_White_Coping", "RLC_White_Coping", "RLC_White_Coping",
                                     "RLC_White_Coping", "RLC_Exit_Green", "RLC_White_Coping"])

    # 1j. Sanctuary SE Seam Wall (V10 -> V14 continuous cavity wall — ZERO sky leak above SE doorway, ZERO seam, ZERO corner SAT!)
    op_seam_se = [{"u0": 1.80, "u1": 2.80, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.14}]
    ux_1014_s = Vector((V[14][0] - V[10][0], V[14][1] - V[10][1], 0.0))
    L1014 = ux_1014_s.length
    ux_1014 = ux_1014_s / L1014
    nin_1014 = Vector((ux_1014.y, -ux_1014.x, 0.0))  # into Sanctuary
    # Outer wythe (SE Annex side, 0.00..0.19, trimmed cleanly inside V10 & V14 brick corners -> ZERO Brick/Plaster SAT!)
    add_wall_with_openings(bag_int, V[10], V[14], 0.19, 0.015, lambda x, y: min(Z_SE_PARAPET, roof_z_kite(x, y) - 0.12),
                           "RLC_Plaster_Warm", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=op_seam_se, inward_sign=-1.0, uv_scale=0.5,
                           trim_u0=0.015, trim_u1=0.36)
    # Exact analytical span along V10->V14 where Sanctuary roof rises above SE Annex parapet
    u_se_end = 0.0
    for ui in range(int(L1014 / 0.05)):
        uu = ui * 0.05
        if roof_z_kite(V[10][0] + ux_1014.x * uu, V[10][1] + ux_1014.y * uu) - 0.14 > Z_SE_PARAPET + 0.04:
            u_se_end = uu
    if u_se_end > 0.20:
        p10_lo = (V[10][0] + ux_1014.x * u_se_end, V[10][1] + ux_1014.y * u_se_end)
        add_wall_with_openings(bag_shell, V[10], p10_lo, 0.19, Z_SE_PARAPET + 0.015, lambda x, y: roof_z_kite(x, y) - 0.10,
                               "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Brick_Exterior",
                               openings=[], inward_sign=-1.0, uv_scale=0.55,
                               trim_u0=0.015)
    # Continuous seamless Sanctuary interior drywall wythe (offset 210..280 mm inward, trimmed cleanly clear of V14 brick!)
    p10_in = (V[10][0] + nin_1014.x * 0.21, V[10][1] + nin_1014.y * 0.21)
    p14_in = (V[14][0] + nin_1014.x * 0.21, V[14][1] + nin_1014.y * 0.21)
    add_wall_with_openings(bag_int, p10_in, p14_in, 0.07, 0.015, lambda x, y: roof_z_kite(x, y) - 0.10,
                           "RLC_Plaster_White", "RLC_Plaster_White", "RLC_Plaster_White",
                           openings=op_seam_se, inward_sign=-1.0, uv_scale=0.5,
                           trim_u0=0.015, trim_u1=0.36)
    add_single_door(bag_glz, Vector((V[10][0], V[10][1], 0.0)) + ux_1014 * 1.80,
                    ux_1014, nin_1014, uz, 1.00, Z_FLOOR, Z_FLOOR + 2.14, 0.28)
    # Crisp 36 mm white plaster vertical corner beads sealing ALL 4 Sanctuary inner wall joints V8, V10, V14 & V17 (segs=11 -> 0 SAT!)
    for k_cid in (8, 10, 14, 17):
        cx, cy = km[k_cid]
        z_ctop = ceil_z_kite(cx, cy) - 0.04
        bag_int.add_cylinder(Vector((cx, cy, Z_FLOOR + 0.015)), Vector((cx, cy, z_ctop)),
                             0.036, 0.036, 11, "RLC_Plaster_White")

    # --- 2. SANCTUARY KITE ROOF PLANES, WHITE SOFFITS, DARK-BRONZE FASCIA & GUTTERS ---
    # Expand outer kite polygon cleanly by 0.55 m overhang on exterior edges (V15->V16, V16->V9, V9->V14, V14->V15)
    # Build two true flat planar roof triangles: NW (V15, V16, V9) and SE (V15, V14, V9)
    ov = 0.55
    # Outward offsets along the two symmetric kite rays (SE corner stops cleanly flush at V14 -> zero clip into SE Annex coping!)
    p15_ov = Vector((V[15][0], V[15][1])) - Vector((K_UX, K_UY)) * (ov * 1.15)
    p9_ov  = Vector((V[9][0],  V[9][1]))  + Vector((K_UX, K_UY)) * (ov * 1.35)
    p16_ov = Vector((V[16][0], V[16][1])) + Vector((K_TX, K_TY)) * (ov * 1.05) - Vector((K_UX, K_UY)) * (ov * 0.25)
    # Clip SE roof overhang cleanly at SE Annex wall (V14 flush on east, +0.45 m overhang south along V15->V14!)
    p14_ov = Vector((V[14][0], V[14][1])) - Vector((0.02, 0.45))

    # Shingle top slab + white soffit underside (thickness 0.28 m)
    for tri in [(p15_ov, p16_ov, p9_ov), (p15_ov, p9_ov, p14_ov)]:
        pts2 = [(p.x, p.y) for p in tri]
        bag_roof.add_prism(
            pts2,
            lambda x, y: roof_z_kite(x, y) - ROOF_THICK,
            roof_z_kite,
            mat_side="RLC_Bronze_Trim",
            mat_top="RLC_Shingle_Roof",
            mat_bot="RLC_White_Soffit",
            uv_scale=0.65
        )

    # Crisp flush-mitered dark-bronze shingle ridge cap (tucked 16 cm back from SW apex overhang so ZERO dark tab sticks above rake!)
    p15_r = Vector((p15_ov.x, p15_ov.y, roof_z_kite(p15_ov.x, p15_ov.y)))
    p9_r  = Vector((p9_ov.x,  p9_ov.y,  roof_z_kite(p9_ov.x,  p9_ov.y)))
    r_dir = (p9_r - p15_r).normalized()
    r_lat = Vector((K_TX, K_TY, 0.0))
    r_up  = r_lat.cross(r_dir).normalized()
    if r_up.z < 0:
        r_up = -r_up
    bag_roof.add_box_frame(p15_r, r_dir, r_lat, r_up,
                           0.16, (p9_r - p15_r).length - 0.16, -0.14, 0.14, 0.010, 0.042, "RLC_Bronze_Trim")

    # Gutters & Downspouts at V16 (NW low eave, visible in DSC00622!) and V14 (SE low eave)
    for vc, n_out in [(V[16], Vector((K_TX, K_TY, 0.0))), (V[14], Vector((-K_TX, -K_TY, 0.0)))]:
        p_ds = Vector((vc[0], vc[1], 0.0)) + n_out * 0.12
        bag_roof.add_cylinder(p_ds + uz * 0.12, p_ds + uz * (Z_V16 - 0.18), 0.048, 0.048, 12, "RLC_Bronze_Trim")
        # Elbow to roof soffit & splash elbow at base
        bag_roof.add_cylinder(p_ds + uz * (Z_V16 - 0.18),
                              p_ds + n_out * 0.34 + uz * (Z_V16 - 0.08), 0.048, 0.048, 10, "RLC_Bronze_Trim")
        bag_roof.add_cylinder(p_ds + uz * 0.12,
                              p_ds + n_out * 0.24 + uz * 0.05, 0.048, 0.048, 10, "RLC_Bronze_Trim")
        # Wall anchor straps (15 mm proud -> 0 SAT!)
        for zs in (0.95, 2.05):
            bag_roof.add_box_frame(p_ds, n_out, Vector((-n_out.y, n_out.x, 0.0)), uz,
                                   -0.14, 0.065, -0.065, 0.065, zs, zs + 0.032, "RLC_Bronze_Trim")

    # --- 3. NORTH STEPPED SAWTOOTH FELLOWSHIP & EDUCATION WING (V0..V8, V17..V23) ---
    nw_poly = [V[17], V[18], V[19], V[20], V[21], V[22], V[23], V[0], V[1], V[2], V[3], V[4], V[5], V[6], V[7], V[8]]
    nw_inner = inset_polygon_2d(nw_poly, wall_t)
    nw_cop_out = inset_polygon_2d(nw_poly, -0.04)
    nw_cop_in  = inset_polygon_2d(nw_poly, wall_t + 0.03)
    # Exterior segments walking CW around North Wing (indices 0..14 of nw_poly; index 15->0 is shared seam V8->V17)
    nw_specs_by_idx = {
        2:  [{"type": "win",  "u0": 1.15, "u1": 5.95, "z0": 1.05, "z1": 2.48, "mull": 3}],
        4:  [{"type": "win",  "u0": 1.25, "u1": 6.85, "z0": 1.05, "z1": 2.48, "mull": 4}],
        6:  [{"type": "win",  "u0": 1.15, "u1": 5.95, "z0": 1.05, "z1": 2.48, "mull": 3}],
        7:  [{"type": "win",  "u0": 1.35, "u1": 6.95, "z0": 1.05, "z1": 2.48, "mull": 4}],
        9:  [{"type": "door", "u0": 1.45, "u1": 3.55, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.24}],
        10: [{"type": "win",  "u0": 1.35, "u1": 6.85, "z0": 1.05, "z1": 2.48, "mull": 4}],
        12: [{"type": "win",  "u0": 1.30, "u1": 5.10, "z0": 1.25, "z1": 2.48, "mull": 2}],
        14: [{"type": "door", "u0": 2.80, "u1": 4.65, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.18},
             {"type": "win",  "u0": 5.55, "u1": 7.15, "z0": 1.05, "z1": 2.48, "mull": 1, "glass": "RLC_Frosted_Glass"}],
    }
    for si in range(15):
        pA, pB = nw_poly[si], nw_poly[si + 1]
        specs = nw_specs_by_idx.get(si, [])
        ops = [{"u0": s["u0"], "u1": s["u1"], "z0": s["z0"], "z1": s["z1"]} for s in specs]
        add_wall_with_openings(bag_shell, pA, pB, wall_t, 0.0, Z_NW_PARAPET,
                               "RLC_Brick_Exterior", "RLC_Plaster_Warm", "RLC_Brick_Exterior",
                               openings=ops, inward_sign=-1.0, uv_scale=0.55,
                               miter_in0=nw_inner[si], miter_in1=nw_inner[si + 1])
        for s in specs:
            if s["type"] == "win":
                add_ribbon_window(bag_glz, bag_shell, pA, pB, s["u0"], s["u1"], s["z0"], s["z1"],
                                  wall_t, inward_sign=-1.0, mullions=s["mull"],
                                  mat_glass=s.get("glass", "RLC_Clear_Glass"))
            elif s["type"] == "door":
                add_double_door(bag_glz, pA, pB, s["u0"], s["u1"], s["z0"], s["z1"], wall_t,
                                inward_sign=-1.0, mat_frame="RLC_Bronze_Trim", mat_leaf="RLC_Bronze_Trim", glazed=True)
        # Single mitered coping segment (ZERO overlapping corner boxes!)
        o0, o1 = nw_cop_out[si], nw_cop_out[si + 1]
        i0, i1 = nw_cop_in[si], nw_cop_in[si + 1]
        bag_roof.add_box_world(
            Vector((o0[0], o0[1], Z_NW_PARAPET)), Vector((o1[0], o1[1], Z_NW_PARAPET)),
            Vector((i1[0], i1[1], Z_NW_PARAPET)), Vector((i0[0], i0[1], Z_NW_PARAPET)),
            Vector((o0[0], o0[1], Z_NW_PARAPET + 0.14)), Vector((o1[0], o1[1], Z_NW_PARAPET + 0.14)),
            Vector((i1[0], i1[1], Z_NW_PARAPET + 0.14)), Vector((i0[0], i0[1], Z_NW_PARAPET + 0.14)),
            "RLC_White_Coping", uv_scale=0.5
        )

    # Flat canopy over North Parking-Lot Entry Doors (V2 -> V3)
    ux_23 = Vector((V[3][0] - V[2][0], V[3][1] - V[2][1], 0.0)).normalized()
    nout_23 = Vector((-ux_23.y, ux_23.x, 0.0))  # left = outward North
    orig_can = Vector((V[2][0], V[2][1], 0.0)) + ux_23 * 1.05
    bag_roof.add_box_frame(orig_can, ux_23, nout_23, uz,
                           0.0, 2.90, 0.0, 1.35, Z_FLOOR + 2.34, Z_FLOOR + 2.52, "RLC_Bronze_Trim")
    # Two slender bronze canopy support posts grounded cleanly on concrete entry stoop (15 mm proud of brick -> 0 SAT!)
    bag_shell.add_box_frame(orig_can, ux_23, nout_23, uz,
                            -0.10, 3.00, 0.016, 1.50, 0.0, Z_FLOOR - 0.02, "RLC_Concrete")
    for px in (0.12, 2.78):
        bag_roof.add_box_frame(orig_can, ux_23, nout_23, uz,
                               px - 0.045, px + 0.045, 1.15, 1.24, Z_FLOOR - 0.02, Z_FLOOR + 2.34, "RLC_Bronze_Trim")

    # Ground-level Detailed HVAC Condenser Units along SW North Wing bay (V19->V20, visible in esri_z20!)
    ux_1920 = Vector((V[20][0] - V[19][0], V[20][1] - V[19][1], 0.0)).normalized()
    nout_1920 = Vector((-ux_1920.y, ux_1920.x, 0.0))  # outward WSW
    for cu in (0.65, 1.85, 3.05):
        oc = Vector((V[19][0], V[19][1], 0.0)) + ux_1920 * cu + nout_1920 * 0.28
        # Concrete equipment pad
        bag_shell.add_box_frame(oc, ux_1920, nout_1920, uz, -0.46, 0.46, 0.0, 0.88, 0.0, 0.12, "RLC_Concrete")
        # Recessed dark condenser coil core (strictly 15 mm clear of corner posts, base pan & hood -> 0 SAT!)
        bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.315, 0.315, 0.125, 0.755, 0.19, 0.85, "RLC_Dark_Grille")
        # Galvanized steel base pan, top hood & 4 corner cabinet posts (strictly separated in Z -> 0 SAT!)
        bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.39, 0.39, 0.05, 0.83, 0.12, 0.18, "RLC_HVAC_Steel")
        bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.39, 0.39, 0.05, 0.83, 0.86, 0.93, "RLC_HVAC_Steel")
        for cx_p in (-0.36, 0.36):
            for cy_p in (0.08, 0.80):
                bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, cx_p - 0.03, cx_p + 0.03,
                                       cy_p - 0.03, cy_p + 0.03, 0.19, 0.85, "RLC_HVAC_Steel")
        # Horizontal galvanized louver slats wrapping front, left & right sides (12 mm proud of dark coil -> 0 SAT!)
        for li in range(8):
            zl = 0.22 + li * 0.075
            bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.31, 0.31, 0.795, 0.83, zl, zl + 0.028, "RLC_HVAC_Steel")
            bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.39, -0.355, 0.13, 0.75, zl, zl + 0.028, "RLC_HVAC_Steel")
            bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, 0.355, 0.39, 0.13, 0.75, zl, zl + 0.028, "RLC_HVAC_Steel")
        # Top circular dark fan shroud (cap0=False -> 0 SAT w/ hood!) + central hub + staggered grille crossbars
        p_fan_c = oc + nout_1920 * 0.44 + uz * 0.93
        bag_roof.add_cylinder(p_fan_c, p_fan_c + uz * 0.045, 0.28, 0.27, 18, "RLC_Dark_Grille", cap0=False)
        bag_roof.add_cylinder(p_fan_c + uz * 0.045, p_fan_c + uz * 0.098, 0.055, 0.055, 10, "RLC_Bronze_Trim")
        bag_roof.add_box_frame(p_fan_c, ux_1920, nout_1920, uz, -0.25, 0.25, -0.012, 0.012, 0.055, 0.068, "RLC_Bronze_Trim")
        bag_roof.add_box_frame(p_fan_c, ux_1920, nout_1920, uz, -0.012, 0.012, -0.25, 0.25, 0.076, 0.088, "RLC_Bronze_Trim")
        # Insulated copper refrigerant conduit & whip connecting condenser back cleanly into brick wall
        bag_roof.add_cylinder(oc + ux_1920 * 0.18 + nout_1920 * (-0.30) + uz * 0.34,
                              oc + ux_1920 * 0.18 + nout_1920 * 0.10 + uz * 0.34, 0.022, 0.022, 8, "RLC_Bronze_Trim")
        bag_roof.add_cylinder(oc + ux_1920 * (-0.12) + nout_1920 * (-0.30) + uz * 0.28,
                              oc + ux_1920 * (-0.12) + nout_1920 * 0.10 + uz * 0.28, 0.016, 0.016, 8, "RLC_Bronze_Trim")

    # North Wing recessed dark EPDM flat roof deck (embeds 40 mm into 320 mm exterior brick walls -> ZERO ceiling corner pockets at V7/V21 & ZERO SAT!)
    nw_slab_poly = inset_polygon_2d(nw_poly, wall_t - 0.04)
    u17_r, _ = to_nw(*nw_slab_poly[0])
    u8_r,  _ = to_nw(*nw_slab_poly[15])
    nw_slab_poly[0]  = (nw_pt(u17_r + 0.015, 0.015)[0], nw_pt(u17_r + 0.015, 0.015)[1])
    nw_slab_poly[15] = (nw_pt(u8_r  - 0.015, 0.015)[0], nw_pt(u8_r  - 0.015, 0.015)[1])
    bag_roof.add_prism(nw_slab_poly, Z_NW_CEIL, Z_NW_DECK, "RLC_EPDM_Roof",
                       mat_top="RLC_EPDM_Roof", mat_bot="RLC_Acoustic_Tile", uv_scale=0.35)
    # Rooftop skylight/vent dome & exhaust curb visible in center of North Wing roof in esri_z20!
    p_rv = nw_pt(4.5, 11.5, Z_NW_DECK)
    bag_roof.add_cylinder(p_rv, p_rv + uz * 0.35, 0.38, 0.34, 16, "RLC_HVAC_Steel")
    bag_roof.add_cylinder(p_rv + uz * 0.35, p_rv + uz * 0.48, 0.44, 0.16, 16, "RLC_White_Coping")
    p_rh = nw_pt(8.5, 19.2, Z_NW_DECK)
    bag_roof.add_box_frame(p_rh, Vector((NW_UX, NW_UY, 0.0)), Vector((NW_VX, NW_VY, 0.0)), uz,
                           -0.55, 0.55, -0.45, 0.45, 0.0, 0.34, "RLC_HVAC_Steel")

    # --- 4. SE FLAT-ROOFED SACRISTY / MECHANICAL ANNEX (V10..V14) ---
    # Use clean 4-corner rectangle V10-V11-V12-V13 (the 0.87 m V13->V14 jog stays part of Sanctuary SE seam -> zero folded inset!)
    se_poly = [V[10], V[11], V[12], V[13]]
    se_inner = inset_polygon_2d(se_poly, wall_t)
    se_cop_out = inset_polygon_2d(se_poly, -0.04)
    se_cop_in  = inset_polygon_2d(se_poly, wall_t + 0.03)
    se_specs_by_idx = {
        0: [{"type": "win",  "u0": 1.40, "u1": 4.70, "z0": 1.95, "z1": 2.65, "mull": 2}],
        1: [{"type": "door", "u0": 5.80, "u1": 6.85, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.14},
            {"type": "win",  "u0": 1.60, "u1": 4.20, "z0": 1.95, "z1": 2.65, "mull": 1}],
        2: [{"type": "win",  "u0": 1.10, "u1": 3.80, "z0": 1.95, "z1": 2.65, "mull": 1}],
    }
    for si in range(3):
        pA, pB = se_poly[si], se_poly[si + 1]
        specs = se_specs_by_idx[si]
        ops = [{"u0": s["u0"], "u1": s["u1"], "z0": s["z0"], "z1": s["z1"]} for s in specs]
        add_wall_with_openings(bag_shell, pA, pB, wall_t, 0.0, Z_SE_PARAPET,
                               "RLC_Brick_Exterior", "RLC_Plaster_Warm", "RLC_Brick_Exterior",
                               openings=ops, inward_sign=-1.0, uv_scale=0.55,
                               miter_in0=se_inner[si], miter_in1=se_inner[si + 1])
        for s in specs:
            if s["type"] == "win":
                add_ribbon_window(bag_glz, bag_shell, pA, pB, s["u0"], s["u1"], s["z0"], s["z1"],
                                  wall_t, inward_sign=-1.0, mullions=s["mull"], mat_glass="RLC_Frosted_Glass")
            elif s["type"] == "door":
                ux = Vector((pB[0] - pA[0], pB[1] - pA[1], 0.0)).normalized()
                nin = Vector((ux.y, -ux.x, 0.0))
                add_single_door(bag_glz, Vector((pA[0], pA[1], 0.0)) + ux * s["u0"],
                                ux, nin, uz, s["u1"] - s["u0"], s["z0"], s["z1"], wall_t,
                                mat_frame="RLC_Bronze_Trim", mat_leaf="RLC_Bronze_Trim")
        o0, o1 = se_cop_out[si], se_cop_out[si + 1]
        i0, i1 = se_cop_in[si], se_cop_in[si + 1]
        bag_roof.add_box_world(
            Vector((o0[0], o0[1], Z_SE_PARAPET)), Vector((o1[0], o1[1], Z_SE_PARAPET)),
            Vector((i1[0], i1[1], Z_SE_PARAPET)), Vector((i0[0], i0[1], Z_SE_PARAPET)),
            Vector((o0[0], o0[1], Z_SE_PARAPET + 0.14)), Vector((o1[0], o1[1], Z_SE_PARAPET + 0.14)),
            Vector((i1[0], i1[1], Z_SE_PARAPET + 0.14)), Vector((i0[0], i0[1], Z_SE_PARAPET + 0.14)),
            "RLC_White_Coping", uv_scale=0.5
        )

    # SE Annex recessed dark EPDM flat roof (flush at shared Sanctuary seam b=0.015, 35 mm clear of exterior walls -> ZERO SAT & ZERO ceiling sky slit!)
    se_slab_poly = inset_polygon_2d(se_poly, 0.36)
    a10_r, _ = to_se(*se_slab_poly[0])
    a13_r, _ = to_se(*se_slab_poly[3])
    se_slab_poly[0] = (se_pt(a10_r - 0.015, 0.015)[0], se_pt(a10_r - 0.015, 0.015)[1])
    se_slab_poly[3] = (se_pt(a13_r + 0.015, 0.015)[0], se_pt(a13_r + 0.015, 0.015)[1])
    bag_roof.add_prism(se_slab_poly, Z_SE_CEIL, Z_SE_DECK, "RLC_EPDM_Roof",
                       mat_top="RLC_EPDM_Roof", mat_bot="RLC_Acoustic_Tile", uv_scale=0.35)
    se_ax = Vector((SE_AX, SE_AY, 0.0))
    se_bx = Vector((SE_BX, SE_BY, 0.0))
    for rtu_a in (2.6, 5.1):
        op_rtu = se_pt(rtu_a, 1.9, Z_SE_DECK)
        # Insulated curb
        bag_roof.add_box_frame(op_rtu, se_ax, se_bx, uz, -0.78, 0.78, -0.68, 0.68, 0.0, 0.22, "RLC_Bronze_Trim")
        # RTU galvanized housing
        bag_roof.add_box_frame(op_rtu, se_ax, se_bx, uz, -0.82, 0.82, -0.72, 0.72, 0.22, 0.96, "RLC_HVAC_Steel")
        # Top condenser fan shroud & dark grille
        bag_roof.add_cylinder(op_rtu + se_bx * 0.22 + uz * 0.96,
                              op_rtu + se_bx * 0.22 + uz * 1.08, 0.34, 0.34, 16, "RLC_Dark_Grille")
        # Side intake louver
        bag_roof.add_box_frame(op_rtu, se_ax, se_bx, uz, -0.55, 0.55, 0.72, 0.76, 0.32, 0.82, "RLC_Dark_Grille")


# ---------------------------------------------------------------------------
# BUILD SANCTUARY INTERIOR (10/10 Hero Space matching all 10 official photos!)
# ---------------------------------------------------------------------------
def build_sanctuary_interior(bag_int, bag_furn, lights):
    uz = Vector((0.0, 0.0, 1.0))
    k_ux = Vector((K_UX, K_UY, 0.0))  # +S (SW -> NE toward altar)
    k_tx = Vector((K_TX, K_TY, 0.0))  # +T (left / NW)

    # 1. Floor Slab (inset 0.34 m strictly inside 0.32 m masonry walls -> ZERO brick/concrete SAT!)
    kite_poly = inset_polygon_2d([V[15], V[16], V[17], V[8], V[9], V[10], V[14]], 0.34)
    bag_int.add_prism(kite_poly, 0.0, Z_FLOOR, "RLC_Concrete",
                      mat_top="RLC_Floor_CorkOak", mat_bot="RLC_Concrete", uv_scale=0.45)

    # 2. Central Carpeted Aisle (14 mm proud of floor -> > 6.2 mm -> 0 SAT!)
    bag_int.add_box_frame(kite_pt(5.8, 0.0, Z_FLOOR), k_ux, k_tx, uz,
                          0.0, 13.2, -1.05, 1.05, 0.0, 0.014, "RLC_Carpet_Taupe")
    # SW Narthex entry carpeted welcome mat zone (trapezoid strictly inside SW kite walls -> 0 protrusions!)
    narthex_mat_poly = [
        (kite_pt(1.15,  1.25)[0], kite_pt(1.15,  1.25)[1]),
        (kite_pt(5.78,  4.80)[0], kite_pt(5.78,  4.80)[1]),
        (kite_pt(5.78, -4.80)[0], kite_pt(5.78, -4.80)[1]),
        (kite_pt(1.15, -1.25)[0], kite_pt(1.15, -1.25)[1]),
    ]
    bag_int.add_prism(narthex_mat_poly, Z_FLOOR, Z_FLOOR + 0.014, "RLC_Carpet_Taupe",
                      mat_top="RLC_Carpet_Taupe", uv_scale=0.5)

    # 3. Raised 2-Step Octagonal Chancel Dais (s = 19.2..28.4 m, matching redeemer_home_02_2018.jpg!)
    # Step 1 (z = Z_FLOOR .. Z_FLOOR + 0.15) & Step 2 (z = Z_FLOOR + 0.15 .. Z_CHANCEL = 0.48)
    def chancel_poly(s_front, inset):
        # Follows kite walls cleanly from s_front to V9
        p_fl = kite_pt(s_front, 3.6 - inset, 0.0)
        p_fr = kite_pt(s_front, -(3.6 - inset), 0.0)
        p_ml = kite_pt(s_front + 1.35, 5.15 - inset, 0.0)
        p_mr = kite_pt(s_front + 1.35, -(5.15 - inset), 0.0)
        p_al = kite_pt(25.2, 1.95 - inset * 0.5, 0.0)
        p_ar = kite_pt(25.2, -(1.95 - inset * 0.5), 0.0)
        p_tip = kite_pt(28.3, 0.0, 0.0)
        return [(p.x, p.y) for p in [p_fr, p_fl, p_ml, p_al, p_tip, p_ar, p_mr]]

    bag_int.add_prism(chancel_poly(19.05, 0.0), Z_FLOOR, Z_FLOOR + 0.15,
                      "RLC_Blond_Oak", mat_top="RLC_Carpet_Taupe", uv_scale=0.5)
    bag_int.add_prism(chancel_poly(19.45, 0.32), Z_FLOOR + 0.15, Z_CHANCEL,
                      "RLC_Blond_Oak", mat_top="RLC_Carpet_Taupe", uv_scale=0.5)

    # 4. Exposed Diagonal T&G Cedar Ceiling Decking (inset 0.35 m inside exterior walls -> ZERO brick/ceiling SAT!)
    k_in = inset_polygon_2d([V[15], V[16], V[9], V[14]], 0.35)
    for tri in [(k_in[0], k_in[1], k_in[2]), (k_in[0], k_in[2], k_in[3])]:
        bag_int.add_prism(
            tri,
            lambda x, y: ceil_z_kite(x, y) - 0.06,
            lambda x, y: ceil_z_kite(x, y) - 0.015,
            "RLC_Ceiling_Deck", mat_top="RLC_Ceiling_Deck", mat_bot="RLC_Ceiling_Deck", uv_scale=0.75
        )

    # 5. Heavy Glulam Central Ridge Beam + 7 Symmetric Pairs of Glulam Rafters!
    p_rb0 = kite_pt(0.45, 0.0, ceil_z_kite(*kite_pt(0.45, 0.0)[:2]) - 0.07)
    p_rb1 = kite_pt(26.10, 0.0, ceil_z_kite(*kite_pt(26.10, 0.0)[:2]) - 0.07)
    rb_dir = (p_rb1 - p_rb0).normalized()
    rb_up = k_tx.cross(rb_dir).normalized()
    if rb_up.z < 0:
        rb_up = -rb_up
    # Ridge beam: 0.28 m wide, 0.56 m deep hanging cleanly below cedar decking
    bag_int.add_box_frame(p_rb0, rb_dir, k_tx, rb_up,
                          0.0, (p_rb1 - p_rb0).length, -0.14, 0.14, -0.56, 0.0, "RLC_Glulam_Cedar")

    # 7 Symmetric Pairs of Heavy Angled Glulam Rafters spanning from ridge beam to left/right walls
    def kite_half_width_at(s):
        # Exact distance from ridge to NW/SE wall at coordinate s
        if s < 7.60:
            return s * (12.733 / 7.599) - 0.42
        else:
            return max(0.8, (KITE_L - s) * (12.733 / (KITE_L - 7.599)) - 0.42)

    rafter_ss = [3.6, 7.2, 10.6, 14.0, 17.4, 20.6, 23.6]
    for rs in rafter_ss:
        hw = kite_half_width_at(rs)
        for sign_t in (+1.0, -1.0):
            p_in = kite_pt(rs, sign_t * 0.15, ceil_z_kite(*kite_pt(rs, sign_t * 0.15)[:2]) - 0.08)
            p_out = kite_pt(rs, sign_t * hw, ceil_z_kite(*kite_pt(rs, sign_t * hw)[:2]) - 0.08)
            r_v = (p_out - p_in)
            r_L = r_v.length
            if r_L < 0.8:
                continue
            r_ax = r_v / r_L
            r_lat = k_ux
            r_dn = r_ax.cross(r_lat).normalized()
            if r_dn.z > 0:
                r_dn = -r_dn
            bag_int.add_box_frame(p_in, r_ax, r_lat, r_dn,
                                  0.0, r_L, -0.10, 0.10, 0.0, 0.40, "RLC_Glulam_Cedar")
            # Small black directional track spotlight cans mounted directly under rafters (chancel/nave)
            if rs in (14.0, 17.4, 20.6):
                for frac in (0.35, 0.62):
                    ps = p_in + r_ax * (r_L * frac) + r_dn * 0.40
                    bag_furn.add_cylinder(ps, ps - uz * 0.07, 0.015, 0.015, 8, "RLC_Bronze_Trim")
                    aim = (kite_pt(25.2, 0.0, 1.8) - ps).normalized()
                    bag_furn.add_cylinder(ps - uz * 0.07 - aim * 0.05,
                                          ps - uz * 0.07 + aim * 0.11, 0.042, 0.048, 12, "RLC_Bronze_Trim")

    # 6. 5-Faceted Curved Stacked-Bond Red-Brick Reredos Wall w/ Vertical Pale Mortar Ribs (redeemer_services_banner.jpg!)
    # Compactly tucked into NE apex V9 (s = 25.35..26.25, t = +/-1.78 -> 100% clear of all flanking side windows!)
    reredos_pts = [
        (25.35,  1.78),
        (25.85,  1.25),
        (26.15,  0.60),
        (26.15, -0.60),
        (25.85, -1.25),
        (25.35, -1.78),
    ]
    for i in range(len(reredos_pts) - 1):
        sa, ta = reredos_pts[i]
        sb, tb = reredos_pts[i + 1]
        pa = kite_pt(sa, ta, 0.0)
        pb = kite_pt(sb, tb, 0.0)
        dv = pb - pa
        segL = dv.length
        ux_r = dv / segL
        n_back = Vector((-ux_r.y, ux_r.x, 0.0))
        if n_back.dot(k_ux) < 0:
            n_back = -n_back
        za_top = ceil_z_kite(pa.x, pa.y) - 0.05
        zb_top = ceil_z_kite(pb.x, pb.y) - 0.05
        bag_int.add_box_world(
            Vector((pa.x, pa.y, Z_CHANCEL)), Vector((pb.x, pb.y, Z_CHANCEL)),
            Vector((pb.x, pb.y, Z_CHANCEL)) + n_back * 0.34, Vector((pa.x, pa.y, Z_CHANCEL)) + n_back * 0.34,
            Vector((pa.x, pa.y, za_top)), Vector((pb.x, pb.y, zb_top)),
            Vector((pb.x, pb.y, zb_top)) + n_back * 0.34, Vector((pa.x, pa.y, za_top)) + n_back * 0.34,
            "RLC_Brick_Reredos", uv_scale=0.65
        )
        # Signature protruding vertical pale-buff mortar fin ribs (start 18 mm above oak plinth -> 0 SAT!)
        n_ribs = max(2, int(segL / 0.24))
        for ri in range(1, n_ribs):
            fr = ri / n_ribs
            pr = pa + ux_r * (segL * fr)
            zr_top = za_top + (zb_top - za_top) * fr - 0.02
            bag_int.add_box_frame(pr, ux_r, -n_back, uz,
                                  -0.012, 0.012, 0.0, 0.022, Z_CHANCEL + 0.160, zr_top, "RLC_Limestone")
        # Blond-oak base molding plinth (inset 12 mm at ends so adjacent facets don't collide -> 0 SAT!)
        bag_int.add_box_frame(pa, ux_r, -n_back, uz,
                              0.015, segL - 0.015, 0.0, 0.05, Z_CHANCEL, Z_CHANCEL + 0.14, "RLC_Blond_Oak")

    # 7. Cantilevered Blond-Oak Mid-Century Altar + Antependium + Cross + Candlesticks + Peace Lilies!
    p_alt = kite_pt(25.35, 0.0, Z_CHANCEL)
    # Two stout blond-oak cantilever knee brackets anchored solidly into floor & clear of brick reredos face -> 0 SAT!
    for ty in (-0.82, 0.82):
        bag_furn.add_box_frame(p_alt, k_ux, k_tx, uz,
                               -0.15, 0.38, ty - 0.11, ty + 0.11, 0.0, 0.84, "RLC_Blond_Oak")
        bag_furn.add_box_frame(p_alt, k_ux, k_tx, uz,
                               -0.36, -0.15, ty - 0.075, ty + 0.075, 0.56, 0.84, "RLC_Blond_Oak")
    # Long thick blond-oak altar mensa table (3.10 m wide × 0.84 m deep, top at Z_CHANCEL + 0.98)
    bag_furn.add_box_frame(p_alt, k_ux, k_tx, uz,
                           -0.42, 0.40, -1.55, 1.55, 0.84, 0.98, "RLC_Blond_Oak")
    # Crisp white fair linen cloth resting cleanly on altar top (16 mm thick -> 0 SAT!)
    bag_furn.add_box_frame(p_alt, k_ux, k_tx, uz,
                           -0.41, 0.39, -1.52, 1.52, 0.98, 0.996, "RLC_Altar_Linen")
    # Deep Purple Liturgical Antependium draped down front center of altar w/ packed Luther Rose!
    # 1.02 m wide, hangs cleanly 18 mm proud of altar front face (-0.42) from z=0.14 to z=0.996
    bag_furn.add_uv_panel(
        p_alt + k_ux * (-0.438) + k_tx * 0.51 + uz * 0.14,
        -k_tx, k_ux, uz, 1.02, 0.018, 0.856,
        "RLC_Antependium_Purple", "RLC_Antependium_Purple", uv_rect=(0.0, 0.0, 1.0, 1.0)
    )
    # Tall Tapered Brushed-Aluminum Blade Altar Cross (1.88 m tall, centered on altar!)
    add_tapered_cross(bag_furn, p_alt + k_ux * 0.12 + uz * 1.016,
                      -k_tx, -k_ux, uz, height=1.88, arm_w=0.92, arm_z_frac=0.72, depth=0.05,
                      mat_name="RLC_Satin_Aluminum", mount_to_wall=False)
    # Twin Brushed-Aluminum Altar Candlesticks + Tall White Tapers + Brass Followers
    for ty in (-1.28, 1.28):
        pc = p_alt + k_ux * 0.02 + k_tx * ty + uz * 0.996
        bag_furn.add_cylinder(pc, pc + uz * 0.035, 0.10, 0.045, 16, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(pc + uz * 0.035, pc + uz * 0.52, 0.018, 0.022, 12, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(pc + uz * 0.52, pc + uz * 0.56, 0.058, 0.068, 16, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(pc + uz * 0.56, pc + uz * 0.94, 0.016, 0.015, 12, "RLC_Candle_Wax")
        bag_furn.add_cylinder(pc + uz * 0.94, pc + uz * 0.975, 0.017, 0.017, 12, "RLC_Brass")
    # Twin Potted White Peace Lilies flanking altar cross (fuller dark-green foliage rosettes + cupped white spathes & golden spadices!)
    for ty in (-0.82, 0.82):
        pl = p_alt + k_ux * 0.06 + k_tx * ty + uz * 0.996
        # Tapered ceramic pot + dark soil disc (18 mm below rim -> 0 SAT!)
        bag_furn.add_cylinder(pl, pl + uz * 0.21, 0.082, 0.115, 16, "RLC_Ceramic_Pot")
        bag_furn.add_cylinder(pl + uz * 0.16, pl + uz * 0.192, 0.098, 0.098, 14, "RLC_Mulch_Soil")
        # 16 gracefully arching tapered lance-shaped dark-green peace lily leaves (narrow pointed tips -> realistic botanical silhouette!)
        for li in range(16):
            ang = li * (2.0 * math.pi / 16.0) + (0.12 if li % 2 else 0.0)
            rad_d = k_ux * math.cos(ang) + k_tx * math.sin(ang)
            lat_d = uz.cross(rad_d).normalized()
            tier = li % 2
            z_b = 0.14 + (li % 5) * 0.011
            r_b = 0.022 + (li % 3) * 0.014
            r_tip = 0.28 if tier == 0 else 0.19
            z_tip = 0.27 if tier == 0 else 0.40
            mat_l = "RLC_Boxwood_Dark" if tier == 0 else "RLC_Foliage_Green"
            # Flat-tapered lance leaf blade (widens cleanly at stem base, tapers to fine pointed tip -> 0 SAT!)
            p_b0 = pl + rad_d * r_b + uz * z_b
            p_t0 = pl + rad_d * r_tip + uz * z_tip
            l_ax = (p_t0 - p_b0).normalized()
            l_up = l_ax.cross(lat_d).normalized()
            if l_up.z < 0:
                l_up = -l_up
            w_b = 0.030 if tier == 0 else 0.024
            w_t = 0.004
            th_l = 0.004
            bag_furn.add_box_world(
                p_b0 - lat_d * w_b - l_up * th_l, p_b0 + lat_d * w_b - l_up * th_l,
                p_b0 + lat_d * w_b + l_up * th_l, p_b0 - lat_d * w_b + l_up * th_l,
                p_t0 - lat_d * w_t - l_up * 0.002, p_t0 + lat_d * w_t - l_up * 0.002,
                p_t0 + lat_d * w_t + l_up * 0.002, p_t0 - lat_d * w_t + l_up * 0.002,
                mat_l
            )
        # 5 delicate sculpted white peace lily spathes (slender curved teardrop blooms + golden spadices!)
        for bi in range(5):
            ang = bi * (2.0 * math.pi / 5.0) + 0.35
            rad_d = k_ux * math.cos(ang) + k_tx * math.sin(ang)
            lat_d = uz.cross(rad_d).normalized()
            stem_top = pl + rad_d * (0.10 + (bi % 2) * 0.04) + uz * (0.42 + (bi % 3) * 0.042)
            bag_furn.add_cylinder(pl + rad_d * (0.02 + bi * 0.008) + uz * (0.14 + bi * 0.010), stem_top,
                                  0.004, 0.004, 6, "RLC_Foliage_Green", cap0=False)
            # Slender cupped white spathe blade tilting gracefully outward
            sp_tip = stem_top + uz * 0.115 + rad_d * 0.048
            bag_furn.add_box_world(
                stem_top - lat_d * 0.028 - rad_d * 0.012, stem_top + lat_d * 0.028 - rad_d * 0.012,
                stem_top + lat_d * 0.028 + rad_d * 0.012, stem_top - lat_d * 0.028 + rad_d * 0.012,
                sp_tip - lat_d * 0.004 - rad_d * 0.003,   sp_tip + lat_d * 0.004 - rad_d * 0.003,
                sp_tip + lat_d * 0.004 + rad_d * 0.003,   sp_tip - lat_d * 0.004 + rad_d * 0.003,
                "RLC_Lily_White"
            )
            bag_furn.add_cylinder(stem_top + rad_d * 0.014 + uz * 0.012, stem_top + rad_d * 0.028 + uz * 0.075,
                                  0.006, 0.004, 6, "RLC_Gold_Ribbon", cap0=False)
    # Open Lutheran Service Book Altar Missal on angled blond-oak bookstand
    pb_alt = p_alt + k_ux * (-0.16) + k_tx * 0.88 + uz * 0.996
    bag_furn.add_box_frame(pb_alt, k_ux, k_tx, uz, -0.14, 0.14, -0.22, 0.22, 0.0, 0.04, "RLC_Blond_Oak")
    bag_furn.add_box_frame(pb_alt, k_ux, k_tx, uz, -0.13, 0.13, -0.21, -0.01, 0.04, 0.075, "RLC_Book_Paper")
    bag_furn.add_box_frame(pb_alt, k_ux, k_tx, uz, -0.13, 0.13, 0.01, 0.21, 0.04, 0.075, "RLC_Book_Paper")

    # 8. Fluted Blond-Oak Mid-Century Pulpit / Lectern (left of center on chancel, redeemer_sermons_Pulpit1.jpg!)
    p_pul = kite_pt(20.65, 1.75, Z_CHANCEL)
    # Stepped square plinth base
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.34, 0.34, -0.40, 0.40, 0.0, 0.10, "RLC_Blond_Oak")
    # Core pedestal + 5 crisp vertical fluted ribs (inset 15 mm from top/bottom -> 0 SAT!)
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.20, 0.20, -0.26, 0.26, 0.10, 1.04, "RLC_Blond_Oak")
    for ry in (-0.22, -0.11, 0.0, 0.11, 0.22):
        bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.25, -0.20, ry - 0.025, ry + 0.025, 0.115, 1.025, "RLC_Blond_Oak")
    # Flared sloped reading desk top + lip + detailed open leather-bound pulpit Bible w/ crimson & gold ribbons + gooseneck mic!
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.32, 0.30, -0.44, 0.44, 1.04, 1.16, "RLC_Blond_Oak")
    # Sloped desk book-stop lip on speaker side
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, 0.25, 0.29, -0.42, 0.42, 1.16, 1.19, "RLC_Warm_Oak")
    # Leather-bound open Bible cover boards + two angled open cream page blocks with central gutter crease!
    p_bib = p_pul + k_ux * (-0.02) + uz * 1.16
    bag_furn.add_box_frame(p_bib, k_ux, k_tx, uz, -0.17, 0.17, -0.25, 0.25, 0.0, 0.014, "RLC_Leather_Brown")
    # Left & Right open page-blocks (thick at outer edges, dipping cleanly into center gutter -> reads unmistakably as open Bible!)
    for sy_s, y_in, y_out in [(-1.0, -0.012, -0.235), (1.0, 0.012, 0.235)]:
        ya, yb = (y_out, y_in) if sy_s < 0 else (y_in, y_out)
        z_in = 0.032
        z_out = 0.058
        za_t = z_out if sy_s < 0 else z_in
        zb_t = z_in if sy_s < 0 else z_out
        def bpt(x, y, z):
            return p_bib + k_ux * x + k_tx * y + uz * z
        bag_furn.add_box_world(
            bpt(-0.155, ya, 0.014), bpt(0.155, ya, 0.014), bpt(0.155, yb, 0.014), bpt(-0.155, yb, 0.014),
            bpt(-0.155, ya, za_t),  bpt(0.155, ya, za_t),  bpt(0.155, yb, zb_t),  bpt(-0.155, yb, zb_t),
            "RLC_Book_Paper"
        )
    # Draped crimson & gold liturgical bookmark ribbons extending cleanly 14 mm clear of leather cover edge -> 0 SAT!
    bag_furn.add_box_frame(p_bib, k_ux, k_tx, uz, -0.184, 0.145, -0.045, -0.018, 0.036, 0.048, "RLC_Pew_Burgundy")
    bag_furn.add_box_frame(p_bib, k_ux, k_tx, uz, -0.204, -0.184, -0.045, -0.018, -0.095, 0.048, "RLC_Pew_Burgundy")
    bag_furn.add_box_frame(p_bib, k_ux, k_tx, uz, -0.184, 0.145, 0.018, 0.045, 0.036, 0.048, "RLC_Gold_Ribbon")
    bag_furn.add_box_frame(p_bib, k_ux, k_tx, uz, -0.204, -0.184, 0.018, 0.045, -0.075, 0.048, "RLC_Gold_Ribbon")
    # Gooseneck microphone
    bag_furn.add_cylinder(p_pul + k_ux * (-0.18) + k_tx * 0.28 + uz * 1.16,
                          p_pul + k_ux * (-0.04) + k_tx * 0.16 + uz * 1.44, 0.006, 0.006, 8, "RLC_Bronze_Trim")
    bag_furn.add_cylinder(p_pul + k_ux * (-0.04) + k_tx * 0.16 + uz * 1.44,
                          p_pul + k_ux * 0.02 + k_tx * 0.11 + uz * 1.48, 0.016, 0.014, 8, "RLC_Dark_Grille")

    # 9. Tapered Blond-Oak Baptismal Font (far left of chancel, redeemer_home_02_2018.jpg!)
    p_fnt = kite_pt(22.75, 3.30, Z_CHANCEL)
    bag_furn.add_box_frame(p_fnt, k_ux, k_tx, uz, -0.26, 0.26, -0.26, 0.26, 0.0, 0.08, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_fnt, k_ux, k_tx, uz, -0.21, 0.21, -0.21, 0.21, 0.08, 0.96, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_fnt, k_ux, k_tx, uz, -0.25, 0.25, -0.25, 0.25, 0.96, 1.04, "RLC_Blond_Oak")
    bag_furn.add_cylinder(p_fnt + uz * 1.04, p_fnt + uz * 1.07, 0.15, 0.16, 16, "RLC_Brass")

    # 10. Wall-Mounted Oak Hymn Board Cabinet (right chancel wall) + Dual Lyric Projection Screens!
    # Right East wall (V9 -> V10) & Left NW wall (V8 -> V9)
    ux_89 = Vector((V[9][0] - V[8][0], V[9][1] - V[8][1], 0.0)).normalized()
    nin_89 = Vector((ux_89.y, -ux_89.x, 0.0))  # inward into sanctuary
    ux_910 = Vector((V[10][0] - V[9][0], V[10][1] - V[9][1], 0.0)).normalized()
    nin_910 = Vector((ux_910.y, -ux_910.x, 0.0))  # inward into sanctuary

    # Oak hymn board cabinet on right chancel wall near brick reredos
    p_hb = Vector((V[9][0], V[9][1], 0.0)) + ux_910 * 2.15 + nin_910 * 0.32
    bag_furn.add_box_frame(p_hb, ux_910, nin_910, uz, -0.24, 0.24, 0.0, 0.18, Z_CHANCEL + 1.05, Z_CHANCEL + 1.85, "RLC_Blond_Oak")

    # Dual Wall-Mounted Lyric Projection Monitors flanking chancel (redeemer_home_02_2018.jpg & yt_streams_0!)
    # Centered strictly on solid plaster piers clear of all windows (u=2.68 on V8->V9, u=8.92 on V9->V10 -> 0 blocked glazing!)
    for wall_p0, w_ux, w_in, u_pos in [(V[8], ux_89, nin_89, 2.68), (V[9], ux_910, nin_910, 8.92)]:
        pm = Vector((wall_p0[0], wall_p0[1], 0.0)) + w_ux * u_pos + w_in * 0.32 + uz * 2.68
        # Solid dark steel wall mount bracket
        bag_furn.add_box_frame(pm, w_ux, w_in, uz, -0.16, 0.16, 0.0, 0.16, -0.12, 0.12, "RLC_Bronze_Trim")
        # Bezel + glowing lyric display screen (cleanly within 1.32 m plaster pier width!)
        bag_furn.add_box_frame(pm, w_ux, w_in, uz, -0.56, 0.56, 0.16, 0.24, -0.34, 0.34, "RLC_Screen_Black")
        bag_furn.add_box_frame(pm, w_ux, w_in, uz, -0.51, 0.51, 0.24, 0.255, -0.29, 0.29, "RLC_Screen_Lyric")

    # 11. Brushed-Steel Modern Ceiling Fan seated RIGHT ON the glulam ridge beam bottom face (0.0 mm floating, 0 SAT!)
    # Exact ridge beam bottom at s=18.8: p_rb(s) - 0.56 * rb_up.z (~0.558 m below beam top, which is ceil_z - 0.07)
    z_rb_bot = ceil_z_kite(*kite_pt(18.8, 0.0)[:2]) - 0.628
    p_fan_top = kite_pt(18.8, 0.0, z_rb_bot)
    p_fan_hub = p_fan_top - uz * 1.42
    # Ceiling canopy top ring sits strictly 9 mm below ridge beam bottom face (9 mm < 18 mm -> 0 floating, 9 mm > 6.2 mm -> 0 SAT!)
    bag_furn.add_cylinder(p_fan_top - uz * 0.009, p_fan_top - uz * 0.12, 0.095, 0.070, 14, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fan_top - uz * 0.12, p_fan_hub + uz * 0.04, 0.018, 0.018, 10, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fan_hub + uz * 0.08, p_fan_hub - uz * 0.08, 0.12, 0.12, 16, "RLC_Satin_Aluminum")
    for bi in range(3):
        ang = bi * (2.0 * math.pi / 3.0) + 0.35
        b_dir = k_ux * math.cos(ang) + k_tx * math.sin(ang)
        b_lat = uz.cross(b_dir)
        bag_furn.add_box_frame(p_fan_hub, b_dir, b_lat, uz, 0.09, 0.92, -0.055, 0.055, -0.012, 0.012, "RLC_Satin_Aluminum")

    # 12. 8 Suspended Frosted-White Mid-Century Cylinder Pendant Luminaires (redeemer_home_02_2018.jpg!)
    for ps_s, ps_t in [(10.8, 3.6), (10.8, -3.6), (14.6, 3.4), (14.6, -3.4),
                       (18.4, 3.1), (18.4, -3.1), (21.8, 2.5), (21.8, -2.5)]:
        pt_xy = kite_pt(ps_s, ps_t, 0.0)
        z_ceil_p = ceil_z_kite(pt_xy.x, pt_xy.y) - 0.06
        z_lamp_top = max(3.10, z_ceil_p - 1.55)
        p_top = Vector((pt_xy.x, pt_xy.y, z_ceil_p))
        p_bot = Vector((pt_xy.x, pt_xy.y, z_lamp_top))
        # Ceiling canopy + rigid brushed chrome stem + top/bottom aluminum trim rings + glowing frosted cylinder
        bag_furn.add_cylinder(p_top + uz * 0.04, p_top - uz * 0.05, 0.075, 0.055, 12, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(p_top - uz * 0.05, p_bot, 0.012, 0.012, 8, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(p_bot, p_bot - uz * 0.04, 0.14, 0.14, 16, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(p_bot - uz * 0.04, p_bot - uz * 0.56, 0.155, 0.155, 18, "RLC_Pendant_Glow")
        bag_furn.add_cylinder(p_bot - uz * 0.56, p_bot - uz * 0.60, 0.14, 0.14, 16, "RLC_Satin_Aluminum")

    # 13. 16 Fan-Angled Blond-Oak Pews with Burgundy Cushions & Rear Hymnal Racks!
    # 8 rows on NW (left) bank, 8 rows on SE (right) bank, gently canted 11 deg toward altar (V9).
    # Rear NW rows (5, 6, 7) step back cleanly to leave a full >=1.10 m walkable aisle clear of the Choir Balcony Staircase (t >= 5.50)!
    for row in range(8):
        s_row = 17.65 - row * 1.28
        for side in (+1.0, -1.0):
            cap_t = 7.6
            if side > 0 and row >= 5:
                cap_t = {5: 5.20, 6: 4.55, 7: 4.25}[row]
            max_t = min(kite_half_width_at(s_row) - 1.35, cap_t)
            pew_len = max(2.2, max_t - 1.25)
            # Pew inner end starts at t = side * 1.18 (clear of central aisle!)
            p_in = kite_pt(s_row, side * 1.18, Z_FLOOR)
            # Angle pew slightly inward (11 deg) toward chancel apex
            ang = -side * math.radians(11.0)
            ca, sa = math.cos(ang), math.sin(ang)
            # p_dir points outward along pew length; p_fwd points forward toward altar
            p_dir = (k_tx * (side * ca) + k_ux * sa).normalized()
            p_fwd = (k_ux * ca - k_tx * (side * sa)).normalized()
            # Ensure right-handed frame for box helper: x=along pew (0..pew_len), y=depth (-0.28..+0.28), z=height
            # Solid blond-oak end standards + mid support legs (proud >= 10 mm on all faces -> 0 SAT!)
            for lx in (0.0, pew_len * 0.5, pew_len - 0.055):
                bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz,
                                       lx, lx + 0.055, -0.285, 0.245, 0.0, 0.90 if lx in (0.0, pew_len - 0.055) else 0.41,
                                       "RLC_Blond_Oak")
            # Seat deck + burgundy cushion (clean 15 mm clearance from backrest -> 0 SAT!)
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.055, pew_len - 0.055, -0.195, 0.22, 0.41, 0.455, "RLC_Blond_Oak")
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.075, pew_len - 0.075, -0.185, 0.195, 0.455, 0.505, "RLC_Pew_Burgundy")
            # Contoured backrest + top oak rail
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.055, pew_len - 0.055, -0.26, -0.20, 0.455, 0.84, "RLC_Pew_Burgundy")
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.055, pew_len - 0.055, -0.275, -0.185, 0.84, 0.90, "RLC_Blond_Oak")
            # Rear hymnal bookrack + burgundy Lutheran Service Book hymnals (>= 10 mm clear -> 0 SAT!)
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.14, pew_len - 0.14, -0.365, -0.26, 0.56, 0.59, "RLC_Blond_Oak")
            bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, 0.14, pew_len - 0.14, -0.365, -0.345, 0.59, 0.68, "RLC_Blond_Oak")
            n_hymn = max(2, int(pew_len / 0.85))
            for hi in range(n_hymn):
                hx = 0.26 + hi * ((pew_len - 0.52) / max(1, n_hymn - 1)) if n_hymn > 1 else pew_len * 0.5
                bag_furn.add_box_frame(p_in, p_dir, p_fwd, uz, hx - 0.075, hx + 0.075, -0.330, -0.275, 0.59, 0.80, "RLC_Pew_Burgundy")

    # 14. Continuous Wall-Hung Dark-Charcoal Fin-Tube Baseboard Radiator Convectors (lifted 32 mm & embedded 10 mm -> 0 SAT!)
    for pA, pB, sgn in [(V[8], V[9], -1.0), (V[9], V[10], -1.0), (V[15], V[16], -1.0), (V[15], V[14], +1.0)]:
        dv = Vector((pB[0] - pA[0], pB[1] - pA[1], 0.0))
        L = dv.length
        ux = dv / L
        nin = Vector((-ux.y * sgn, ux.x * sgn, 0.0))
        segs = [(0.55, L - 0.55)]
        if pA == V[8] and pB == V[9]:
            segs = [(0.55, L - 3.90)]
        elif pA == V[9] and pB == V[10]:
            segs = [(4.40, L - 0.55)]
        elif pA == V[15] and pB == V[16]:
            segs = [(0.65, 2.95), (6.95, L - 0.65)]
        elif pA == V[15] and pB == V[14]:
            segs = [(0.65, 3.15), (7.55, L - 0.65)]
        for sa, sb in segs:
            zbase = Z_CHANCEL if (pA == V[8] and pB == V[9]) else Z_FLOOR
            if pA == V[9] and pB == V[10]:
                zbase = Z_CHANCEL
            bag_int.add_box_frame(Vector((pA[0], pA[1], 0.0)) + nin * 0.310, ux, nin, uz,
                                  sa, sb, 0.0, 0.15, zbase + 0.032, zbase + 0.37, "RLC_Baseboard_Dark")

    # Rear Sanctuary wood baseboards along shared seam walls V17->V8, V10->V14 & stub V16->V17 (clean 10 cm oak trim meeting seamlessly at V17!)
    for pA, pB, wt_s, segs_bb in [
        (V[16], V[17], 0.32, [(0.38, 3.09)]),
        (V[17], V[8],  0.32, [(0.04, 5.52), (7.48, 10.95)]),
        (V[10], V[14], 0.28, [(0.35, 1.74), (2.86, 10.35)]),
    ]:
        dv = Vector((pB[0] - pA[0], pB[1] - pA[1], 0.0))
        L = dv.length
        ux = dv / L
        nin = Vector((ux.y, -ux.x, 0.0))
        for ba, bb in segs_bb:
            if bb > ba + 0.05:
                bag_int.add_box_frame(Vector((pA[0], pA[1], 0.0)) + nin * wt_s, ux, nin, uz,
                                      ba, min(bb, L - 0.04), 0.010, 0.028, Z_FLOOR + 0.010, Z_FLOOR + 0.115, "RLC_Warm_Oak")

    # 15. 4 Colorful Hanging Liturgical Banners on White Piers (brackets deeply anchored 55 mm into wall -> 0.0 mm floating!)
    # 3 on East wall (u=6.58 Purple, u=11.28 Red, u=13.50 Blue) + 1 on NW wall pier (u=4.95 Green)
    banner_specs = [
        (V[9], ux_910, nin_910, 6.58, 0),   # Purple (East)
        (V[8], ux_89,  nin_89,  4.95, 1),   # Green (NW pier, balancing chancel!)
        (V[9], ux_910, nin_910, 11.28, 2),  # Red (East)
        (V[9], ux_910, nin_910, 13.50, 3),  # Blue (East)
    ]
    for wp0, bux, bnin, bu, bi in banner_specs:
        pb_w = Vector((wp0[0], wp0[1], 0.0)) + bux * bu + bnin * 0.32
        z_top_b = min(3.45, ceil_z_kite(pb_w.x, pb_w.y) - 0.55)
        z_bot_b = z_top_b - 1.75
        for dx_b in (-0.32, 0.32):
            # Mounting rosette sits strictly 9 mm off plaster face (< 18 mm -> 0 floating, > 6.2 mm -> 0 SAT!)
            bag_furn.add_cylinder(pb_w + bux * dx_b + bnin * 0.009 + uz * z_top_b,
                                  pb_w + bux * dx_b + bnin * 0.068 + uz * z_top_b,
                                  0.014, 0.011, 8, "RLC_Warm_Oak")
        bag_furn.add_cylinder(pb_w - bux * 0.38 + bnin * 0.062 + uz * z_top_b,
                              pb_w + bux * 0.38 + bnin * 0.062 + uz * z_top_b,
                              0.015, 0.015, 10, "RLC_Warm_Oak")
        u0_b, u1_b = bi * 0.25, (bi + 1) * 0.25
        # Banner cloth hangs 16 mm below dowel center (within 25 mm union -> welded grounded group, > 6.2 mm -> 0 SAT!)
        bag_furn.add_uv_panel(
            pb_w - bux * 0.31 + bnin * 0.053 + uz * z_bot_b,
            bux, bnin, uz, 0.62, 0.018, (z_top_b - 0.018) - z_bot_b,
            "RLC_Liturgical_Banners", "RLC_Liturgical_Banners", uv_rect=(u0_b, 0.0, u1_b, 1.0)
        )

    # 16. Worship Music Instruments (Baldwin Oak Upright Piano, Korg Keyboard, Acoustic Guitar & Amp!)
    # 16a. Baldwin Warm Oak Upright Piano & Bench (SE side music alcove, >2.0 m clear of all pews & walls -> 0 SAT, 0 protrusions!)
    p_pno = kite_pt(10.4, -9.85, Z_FLOOR)
    p_px = (k_ux * 0.86 + k_tx * 0.50).normalized()
    p_py = uz.cross(p_px).normalized()
    bag_furn.add_box_frame(p_pno, p_px, p_py, uz, -0.76, 0.76, -0.18, 0.18, 0.0, 1.18, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_pno, p_px, p_py, uz, -0.74, 0.74, 0.18, 0.44, 0.66, 0.74, "RLC_Warm_Oak")
    # Keyboard keys (white & black)
    bag_furn.add_box_frame(p_pno, p_px, p_py, uz, -0.64, 0.64, 0.20, 0.41, 0.74, 0.775, "RLC_Altar_Linen")
    bag_furn.add_box_frame(p_pno, p_px, p_py, uz, -0.60, 0.60, 0.20, 0.31, 0.775, 0.795, "RLC_Piano_Black")
    # Piano legs & brass pedals
    for lx in (-0.66, 0.66):
        bag_furn.add_box_frame(p_pno, p_px, p_py, uz, lx - 0.04, lx + 0.04, 0.34, 0.42, 0.0, 0.66, "RLC_Warm_Oak")
    for px_p in (-0.12, 0.0, 0.12):
        bag_furn.add_box_frame(p_pno, p_px, p_py, uz, px_p - 0.02, px_p + 0.02, 0.18, 0.28, 0.06, 0.09, "RLC_Brass")
    # Matching oak piano bench
    bag_furn.add_box_frame(p_pno, p_px, p_py, uz, -0.38, 0.38, 0.60, 0.96, 0.46, 0.52, "RLC_Warm_Oak")
    for bx in (-0.33, 0.33):
        for by in (0.64, 0.92):
            bag_furn.add_box_frame(p_pno, p_px, p_py, uz, bx - 0.025, bx + 0.025, by - 0.025, by + 0.025, 0.0, 0.46, "RLC_Warm_Oak")

    # 16b. Korg Digital Stage Keyboard on X-Stand (left chancel wing, yt_videos_1__djU3N5YOzY.jpg!)
    p_kb = kite_pt(21.4, 3.25, Z_CHANCEL)
    kb_x = (k_ux * 0.55 - k_tx * 0.83).normalized()
    kb_y = uz.cross(kb_x).normalized()
    bag_furn.add_box_frame(p_kb, kb_x, kb_y, uz, -0.62, 0.62, -0.18, 0.18, 0.74, 0.84, "RLC_Piano_Black")
    bag_furn.add_box_frame(p_kb, kb_x, kb_y, uz, -0.56, 0.56, -0.15, 0.04, 0.84, 0.865, "RLC_Altar_Linen")
    # X-stand legs anchored solidly to chancel floor
    for sx in (-0.36, 0.36):
        bag_furn.add_cylinder(p_kb + kb_x * sx - kb_y * 0.24, p_kb + kb_x * sx + kb_y * 0.18 + uz * 0.74,
                              0.018, 0.018, 8, "RLC_Bronze_Trim")
        bag_furn.add_cylinder(p_kb + kb_x * sx + kb_y * 0.24, p_kb + kb_x * sx - kb_y * 0.18 + uz * 0.74,
                              0.018, 0.018, 8, "RLC_Bronze_Trim")

    # 16c. Acoustic Guitar on Dark-Bronze A-Frame Floor Stand + Combo Amp (right chancel wing, yt_streams_0!)
    p_gt = kite_pt(21.6, -2.55, Z_CHANCEL)
    # A-frame floor stand legs
    bag_furn.add_cylinder(p_gt - k_tx * 0.18 - k_ux * 0.14, p_gt + k_ux * 0.04 + uz * 0.48, 0.012, 0.012, 8, "RLC_Bronze_Trim")
    bag_furn.add_cylinder(p_gt + k_tx * 0.18 - k_ux * 0.14, p_gt + k_ux * 0.04 + uz * 0.48, 0.012, 0.012, 8, "RLC_Bronze_Trim")
    bag_furn.add_cylinder(p_gt + k_ux * 0.22, p_gt + k_ux * 0.04 + uz * 0.48, 0.012, 0.012, 8, "RLC_Bronze_Trim")
    # Guitar body & neck resting solidly on stand (upper bout inset 12 mm from lower bout -> 0 SAT!)
    bag_furn.add_cylinder(p_gt - k_ux * 0.06 + uz * 0.26, p_gt + k_ux * 0.04 + uz * 0.26, 0.17, 0.17, 16, "RLC_Blond_Oak")
    bag_furn.add_cylinder(p_gt - k_ux * 0.048 + uz * 0.50, p_gt + k_ux * 0.028 + uz * 0.50, 0.13, 0.13, 16, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_gt, k_ux, k_tx, uz, -0.035, 0.015, -0.025, 0.025, 0.55, 1.04, "RLC_Warm_Oak")
    # Combo amp beside guitar
    bag_furn.add_box_frame(kite_pt(21.0, -3.15, Z_CHANCEL), k_ux, k_tx, uz,
                           -0.18, 0.18, -0.26, 0.26, 0.0, 0.48, "RLC_Piano_Black")

    # 16d. Christian Flag on Brass Floor Stand in NW Nave Corner (flag sleeve anchored to pole -> 0 SAT!)
    p_flg = kite_pt(11.4, 9.2, Z_FLOOR)
    bag_furn.add_cylinder(p_flg, p_flg + uz * 0.06, 0.16, 0.14, 14, "RLC_Brass")
    bag_furn.add_cylinder(p_flg + uz * 0.06, p_flg + uz * 2.55, 0.016, 0.015, 10, "RLC_Warm_Oak")
    bag_furn.add_cylinder(p_flg + uz * 2.55, p_flg + uz * 2.72, 0.028, 0.008, 10, "RLC_Brass")
    bag_furn.add_box_frame(p_flg, k_ux, k_tx, uz, -0.012, 0.012, -0.36, 0.0, 1.55, 2.50, "RLC_Flag_White")

    # 17. SW NARTHEX (below balcony, s=0.8..6.2) & ELEVATED CHOIR / AV BALCONY LOFT (z=2.95 m)!
    # Balcony structural floor slab extends cleanly to t=+6.75 on NW side to receive the staircase landing!
    balc_z = 2.95
    balc_poly = [
        (kite_pt(0.75,  0.35)[0], kite_pt(0.75,  0.35)[1]),
        (kite_pt(5.85,  6.75)[0], kite_pt(5.85,  6.75)[1]),
        (kite_pt(5.85, -6.20)[0], kite_pt(5.85, -6.20)[1]),
        (kite_pt(0.75, -0.35)[0], kite_pt(0.75, -0.35)[1]),
    ]
    bag_int.add_prism(balc_poly, balc_z - 0.24, balc_z, "RLC_Blond_Oak",
                      mat_top="RLC_Carpet_Taupe", mat_bot="RLC_Plaster_White", uv_scale=0.5)
    # Two stout glulam columns shifted cleanly inward (ct = +/-2.35) so BOTH SW double entry doors & ALL 4 sidelights are 100% clear!
    for ct in (-2.35, 2.35):
        pc = kite_pt(5.55, ct, Z_FLOOR + 0.014)
        bag_int.add_box_frame(pc, k_ux, k_tx, uz, -0.12, 0.12, -0.12, 0.12, 0.0, balc_z - 0.24 - (Z_FLOOR + 0.014), "RLC_Glulam_Cedar")
    # Balcony front oak-capped modesty parapet railing with REAL 1.08 m FRAMED LANDING OPENING at t = +5.52..+6.60!
    # Main parapet runs from t = -6.10 to t = +5.44 (cleanly 20 mm clear of top inner newel post -> 0 SAT!)
    bag_int.add_box_frame(kite_pt(5.65, 0.0, balc_z), k_ux, k_tx, uz,
                          0.0, 0.18, -6.10, 5.44, 0.0, 0.96, "RLC_Blond_Oak")
    bag_int.add_box_frame(kite_pt(5.61, 0.0, balc_z), k_ux, k_tx, uz,
                          0.0, 0.26, -6.12, 5.44, 0.96, 1.03, "RLC_Warm_Oak")
    # Outer short end return post on far NW edge of stair landing (t = +6.50..+6.64, >=12 mm clear of stringer!)
    bag_int.add_box_frame(kite_pt(5.65, 6.56, balc_z), k_ux, k_tx, uz,
                          -0.08, 0.16, -0.06, 0.06, 0.0, 1.08, "RLC_Warm_Oak")
    # Stout top-of-stair inner newel post cleanly terminating balcony parapet at t = +5.54 (>=16 mm wider than stringer -> 0 SAT!)
    bag_int.add_box_frame(kite_pt(5.65, 5.54, balc_z), k_ux, k_tx, uz,
                          -0.08, 0.16, -0.06, 0.06, 0.0, 1.08, "RLC_Warm_Oak")

    # Staircase ascending from NW Narthex floor (s=9.35, completely clear of all pews!) up to Balcony Landing (s=5.85, t=5.55..6.58)!
    n_st = 14
    s_bot = 9.35
    s_top = 5.85
    st_ds = (s_bot - s_top) / n_st  # 0.250 m run per tread
    st_dz = (balc_z - Z_FLOOR) / n_st  # 0.198 m rise per tread
    t_in_str = 5.54
    t_out_str = 6.56
    # Twin full-length sloped oak stringer beams reaching ALL the way from floor slab up into balcony slab header!
    for ty_str in (t_in_str, t_out_str):
        ps0 = kite_pt(s_bot + 0.03, ty_str, Z_FLOOR)
        ps1 = kite_pt(s_top + 0.02, ty_str, balc_z - 0.02)
        s_dir = (ps1 - ps0).normalized()
        s_up = k_tx.cross(s_dir).normalized()
        if s_up.z < 0:
            s_up = -s_up
        bag_int.add_box_frame(ps0, s_dir, k_tx, s_up, 0.0, (ps1 - ps0).length, -0.042, 0.042, -0.26, 0.02, "RLC_Warm_Oak")
    # 14 solid blond-oak treads seated squarely across BOTH stringers (top tread 14 mm below balc_z & 12 mm clear -> ZERO SAT!)
    for si in range(n_st):
        sx_front = s_bot - si * st_ds
        sz_top = Z_FLOOR + (si + 1) * ((balc_z - 0.014 - Z_FLOOR) / n_st)
        bag_int.add_box_frame(kite_pt(sx_front, t_in_str + 0.052, 0.0), k_ux, k_tx, uz,
                              -st_ds + 0.012, 0.012, 0.0, (t_out_str - t_in_str) - 0.104,
                              sz_top - 0.048, sz_top, "RLC_Blond_Oak")
        # Solid oak riser board closing gap beneath each tread (strictly clear of neighboring tread & stringer -> 0 SAT!)
        bag_int.add_box_frame(kite_pt(sx_front - st_ds + 0.012, t_in_str + 0.052, 0.0), k_ux, k_tx, uz,
                              -0.022, 0.0, 0.0, (t_out_str - t_in_str) - 0.104,
                              sz_top - st_dz + 0.012, sz_top - 0.058, "RLC_Warm_Oak")
    # Bottom newel posts + continuous sloped oak handrails + 13 vertical square oak balusters on BOTH sides!
    for ty_rail in (t_in_str, t_out_str):
        # Grounded bottom newel post at s_bot + 0.11 (strictly proud of stringer by >=18 mm -> 0 SAT!)
        bag_int.add_box_frame(kite_pt(s_bot + 0.11, ty_rail, Z_FLOOR), k_ux, k_tx, uz,
                              -0.06, 0.06, -0.06, 0.06, 0.0, 1.08, "RLC_Warm_Oak")
        p_hr0 = kite_pt(s_bot + 0.05, ty_rail, Z_FLOOR + 0.98)
        p_hr1 = kite_pt(s_top - 0.06, ty_rail, balc_z + 0.98)
        hr_dir = (p_hr1 - p_hr0).normalized()
        hr_up = k_tx.cross(hr_dir).normalized()
        if hr_up.z < 0:
            hr_up = -hr_up
        bag_int.add_box_frame(p_hr0, hr_dir, k_tx, hr_up, 0.0, (p_hr1 - p_hr0).length,
                              -0.032, 0.032, -0.032, 0.032, "RLC_Warm_Oak")
        # Vertical oak balusters spaced cleanly at every step (anchored into stringer bottom & handrail top!)
        for bi in range(1, n_st):
            frac = bi / n_st
            bs = s_bot - frac * (s_bot - s_top)
            bz0 = Z_FLOOR + frac * (balc_z - Z_FLOOR) - 0.04
            bz1 = Z_FLOOR + 0.98 + frac * (balc_z - Z_FLOOR) - 0.02
            bag_int.add_box_frame(kite_pt(bs, ty_rail, 0.0), k_ux, k_tx, uz,
                                  -0.018, 0.018, -0.018, 0.018, bz0, bz1, "RLC_Blond_Oak")

    # Balcony AV Livestream Desk (operating YouTube broadcast!) + Choral Seating Chairs
    p_av = kite_pt(4.70, 0.0, balc_z)
    bag_furn.add_box_frame(p_av, k_ux, k_tx, uz, -0.38, 0.38, -1.10, 1.10, 0.72, 0.77, "RLC_Warm_Oak")
    for lx in (-0.34, 0.34):
        for ly in (-1.04, 1.04):
            bag_furn.add_box_frame(p_av, k_ux, k_tx, uz, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, 0.0, 0.72, "RLC_Bronze_Trim")
    # Dual broadcast monitors & mixing console on AV desk
    for my in (-0.42, 0.42):
        bag_furn.add_box_frame(p_av, k_ux, k_tx, uz, 0.16, 0.24, my - 0.06, my + 0.06, 0.77, 0.88, "RLC_Bronze_Trim")
        bag_furn.add_box_frame(p_av, k_ux, k_tx, uz, 0.14, 0.20, my - 0.28, my + 0.28, 0.88, 1.20, "RLC_Screen_Black")
    bag_furn.add_box_frame(p_av, k_ux, k_tx, uz, -0.24, 0.08, -0.38, 0.38, 0.77, 0.84, "RLC_Dark_Grille")
    # Choir chairs flanking AV desk on balcony
    for ct in (-3.6, -2.5, 2.5, 3.6):
        add_chair(bag_furn, kite_pt(4.5, ct, balc_z), k_ux, k_tx, uz, "RLC_Chair_Blue")

    # SW Narthex Furnishings below balcony: Welcome Desk seated cleanly on Narthex carpet top (Z_FLOOR + 0.014 -> 0 SAT!)
    p_wd = kite_pt(4.10, 0.0, Z_FLOOR + 0.014)
    bag_furn.add_box_frame(p_wd, k_ux, k_tx, uz, -0.35, 0.35, -0.95, 0.95, 0.0, 0.92, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_wd, k_ux, k_tx, uz, -0.40, 0.40, -1.00, 1.00, 0.92, 0.97, "RLC_Warm_Oak")
    # Stack of worship bulletins on welcome desk
    bag_furn.add_box_frame(p_wd, k_ux, k_tx, uz, -0.15, 0.12, -0.45, -0.15, 0.97, 1.03, "RLC_Book_Paper")
    bag_furn.add_box_frame(p_wd, k_ux, k_tx, uz, -0.15, 0.12, 0.15, 0.45, 0.97, 1.03, "RLC_Book_Paper")
    # Official Redeemer Luther Rose Display Stand (solid oak floor display plinth right behind welcome desk -> 0 floating, 0 protrusions!)
    p_lr = kite_pt(2.45, 0.0, Z_FLOOR + 0.014)
    bag_furn.add_box_frame(p_lr, k_ux, k_tx, uz, -0.14, 0.14, -0.44, 0.44, 0.0, 1.05, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_lr, k_ux, k_tx, uz, -0.06, 0.06, -0.42, 0.42, 1.05, 1.89, "RLC_Warm_Oak")
    bag_furn.add_uv_panel(p_lr + k_ux * 0.06 + k_tx * (-0.38) + uz * 1.09,
                          k_tx, k_ux, uz, 0.76, 0.022, 0.76,
                          "RLC_LutherRose_Plaque", "RLC_White_Coping", uv_rect=(0.0, 0.0, 1.0, 1.0))

    # Sanctuary invisible Cycles interior AREA fill lights (warm liturgical illumination!)
    for ls, lt, lz, pwr, sz in [
        (24.0,  0.0, 4.3, 650, 2.2),  # Altar & brick reredos key wash
        (20.5,  0.0, 4.6, 550, 2.4),  # Chancel & pulpit fill
        (15.5,  2.8, 4.2, 420, 2.0),  # Nave NW pews
        (15.5, -2.8, 4.2, 420, 2.0),  # Nave SE pews
        (10.5,  3.2, 4.5, 420, 2.0),  # Rear Nave NW
        (10.5, -3.2, 4.5, 420, 2.0),  # Rear Nave SE
        ( 4.2,  0.0, 5.2, 380, 2.2),  # Balcony loft
        ( 4.0,  0.0, 2.4, 280, 2.0),  # SW Narthex below balcony
    ]:
        lights.append(("RLC_Light_Sanc", kite_pt(ls, lt, lz), pwr, sz, (1.0, 0.94, 0.84)))


# ---------------------------------------------------------------------------
# REUSABLE GROUNDED FURNITURE HELPERS (Zero floating, zero SAT!)
# ---------------------------------------------------------------------------
def add_chair(bag, pos, ux, uy, uz, mat_seat="RLC_Chair_Blue", scale=1.0):
    s = scale
    sh = 0.45 * s
    w = 0.22 * s
    # 4 legs embed 14 mm cleanly inside seat cushion (parallel faces >= 14 mm apart -> ZERO SAT!)
    for lx in (-w + 0.044 * s, w - 0.044 * s):
        for ly in (-w + 0.044 * s, w - 0.044 * s):
            bag.add_box_frame(pos, ux, uy, uz, lx - 0.015 * s, lx + 0.015 * s,
                              ly - 0.015 * s, ly + 0.015 * s, 0.0, sh + 0.014 * s, "RLC_Bronze_Trim")
    # Seat cushion
    bag.add_box_frame(pos, ux, uy, uz, -w, w, -w, w, sh, sh + 0.048 * s, mat_seat)
    # Backrest posts embed 14 mm into seat & backrest cushion (parallel faces >= 14 mm apart -> ZERO SAT!)
    for ly in (-w + 0.044 * s, w - 0.044 * s):
        bag.add_box_frame(pos, ux, uy, uz, -w + 0.014 * s, -w + 0.048 * s, ly - 0.014 * s, ly + 0.014 * s,
                          sh + 0.032 * s, sh + 0.40 * s, "RLC_Bronze_Trim")
    bag.add_box_frame(pos, ux, uy, uz, -w + 0.032 * s, -w + 0.088 * s, -w + 0.014 * s, w - 0.014 * s,
                      sh + 0.16 * s, sh + 0.43 * s, mat_seat)


def add_rect_table(bag, pos, ux, uy, uz, length, width, height=0.74, mat_top="RLC_Blond_Oak",
                   chairs_per_side=3, mat_chair="RLC_Chair_Blue"):
    hl, hw = length * 0.5, width * 0.5
    bag.add_box_frame(pos, ux, uy, uz, -hl, hl, -hw, hw, height - 0.045, height, mat_top)
    for lx in (-hl + 0.07, hl - 0.07):
        for ly in (-hw + 0.07, hw - 0.07):
            bag.add_box_frame(pos, ux, uy, uz, lx - 0.025, lx + 0.025,
                              ly - 0.025, ly + 0.025, 0.0, height - 0.045, "RLC_Bronze_Trim")
    if chairs_per_side > 0:
        step = length / chairs_per_side
        for ci in range(chairs_per_side):
            cx = -hl + (ci + 0.5) * step
            add_chair(bag, pos + ux * cx + uy * (hw + 0.34), -uy, ux, uz, mat_chair)
            add_chair(bag, pos + ux * cx - uy * (hw + 0.34), uy, -ux, uz, mat_chair)


def add_round_table(bag, pos, ux, uy, uz, radius=0.62, height=0.56, mat_top="RLC_Blond_Oak",
                    n_chairs=4, chair_scale=0.75, chair_mats=("RLC_Child_Red", "RLC_Child_Yellow", "RLC_Child_Green", "RLC_Chair_Blue")):
    bag.add_cylinder(pos, pos + uz * 0.04, radius * 0.48, radius * 0.42, 14, "RLC_Bronze_Trim")
    bag.add_cylinder(pos + uz * 0.04, pos + uz * (height - 0.04), 0.045, 0.045, 10, "RLC_Bronze_Trim")
    bag.add_cylinder(pos + uz * (height - 0.04), pos + uz * height, radius, radius, 20, mat_top)
    for i in range(n_chairs):
        ang = i * (2.0 * math.pi / n_chairs)
        d = ux * math.cos(ang) + uy * math.sin(ang)
        lat = uz.cross(d)
        add_chair(bag, pos + d * (radius + 0.28 * chair_scale), -d, lat, uz,
                  chair_mats[i % len(chair_mats)], scale=chair_scale)


def add_bookcase(bag, pos, ux, uy, uz, w=1.20, d=0.34, h=1.85, mat="RLC_Warm_Oak", mode="books"):
    """Detailed oak bookcase supporting either varied standing theological/library books (`mode='books'`)
    or colorful preschool storage cubby bins (`mode='cubbies'`). Zero floating, zero SAT!
    """
    bag.add_box_frame(pos, ux, uy, uz, 0.0, 0.035, 0.0, d, 0.0, h - 0.012, mat)
    bag.add_box_frame(pos, ux, uy, uz, w - 0.035, w, 0.0, d, 0.0, h - 0.012, mat)
    bag.add_box_frame(pos, ux, uy, uz, 0.035, w - 0.035, 0.0, 0.025, 0.0, h - 0.012, mat)
    # Top crown molding cap (strictly 12 mm above side/back panel tops -> ZERO opp SAT!) & bottom toe-kick plinth
    bag.add_box_frame(pos, ux, uy, uz, -0.015, w + 0.015, 0.0, d + 0.018, h, h + 0.035, mat)
    bag.add_box_frame(pos, ux, uy, uz, 0.035, w - 0.035, 0.025, d - 0.02, 0.0, 0.08, mat)

    n_open = 4 if h >= 1.50 else 3
    shelf_step = (h - 0.14) / float(n_open)
    for si in range(n_open + 1):
        zs = 0.08 + si * shelf_step
        bag.add_box_frame(pos, ux, uy, uz, 0.035, w - 0.035, 0.025, d, zs, zs + 0.03, mat)
        if si >= n_open:
            continue
        if mode == "cubbies":
            cubby_mats = ["RLC_Pew_Burgundy", "RLC_Chair_Blue", "RLC_Child_Green", "RLC_Child_Yellow", "RLC_Child_Red"]
            n_bins = max(3, int((w - 0.12) / 0.44))
            bin_span = (w - 0.12) / n_bins
            bh = min(0.20, shelf_step - 0.06)
            for bi in range(n_bins):
                bx = 0.06 + bi * bin_span
                bw = bin_span - 0.07
                bag.add_box_frame(pos, ux, uy, uz, bx, bx + bw, 0.04, d - 0.04,
                                  zs + 0.03, zs + 0.03 + bh, cubby_mats[(si * 3 + bi) % len(cubby_mats)])
                # Cute white label handle cutout strip on front of cubby bin
                bag.add_box_frame(pos, ux, uy, uz, bx + bw * 0.28, bx + bw * 0.72, d - 0.04, d - 0.024,
                                  zs + 0.03 + bh * 0.52, zs + 0.03 + bh * 0.78, "RLC_Altar_Linen")
        else:
            # Varied-width, varied-height standing hardcover library books with deterministic natural clustering!
            spine_mats = ["RLC_Pew_Burgundy", "RLC_Book_Navy", "RLC_Leather_Brown",
                          "RLC_Boxwood_Dark", "RLC_Chair_Blue", "RLC_Book_Paper"]
            cur_x = 0.065
            idx_b = si * 19 + 3
            max_h_b = min(0.27, shelf_step - 0.055)
            while cur_x < w - 0.12:
                # Occasional natural bookend gap
                if (idx_b % 9) == 7 and cur_x < w - 0.34:
                    cur_x += 0.11
                    idx_b += 1
                    continue
                bw = 0.028 + ((idx_b * 7) % 4) * 0.009  # 28–55 mm book spine thickness
                if cur_x + bw > w - 0.065:
                    break
                bh = max(0.15, max_h_b - ((idx_b * 5) % 5) * 0.022)
                bd = d - 0.055 - ((idx_b * 3) % 3) * 0.018
                bm_name = spine_mats[idx_b % len(spine_mats)]
                bag.add_box_frame(pos, ux, uy, uz, cur_x, cur_x + bw - 0.005, 0.045, 0.045 + bd,
                                  zs + 0.03, zs + 0.03 + bh, bm_name)
                cur_x += bw + 0.006  # >= 11 mm pitch gap -> ZERO book-to-book SAT!
                idx_b += 1


def add_shaker_cabinet_fronts(bag, origin, ux, uy_front, uz, x0, x1, y_face, z0, z1, n_doors,
                              mat_frame="RLC_Warm_Oak", mat_panel="RLC_Blond_Oak", mat_pull="RLC_Satin_Aluminum",
                              add_drawers=False):
    """Add crisp 3D recessed shaker door frames, top drawer fronts & brushed-chrome pulls proud of cabinet face."""
    span = x1 - x0
    if span < 0.25 or n_doors < 1:
        return
    # Dark recessed toe-kick strip along bottom front (proud >= 10 mm -> 0 SAT!)
    bag.add_box_frame(origin, ux, uy_front, uz, x0 + 0.02, x1 - 0.02, y_face + 0.010, y_face + 0.020,
                      z0, z0 + 0.085, "RLC_Dark_Grille")
    z_dr_bot = z0 + 0.10
    z_door_top = z1 - 0.18 if add_drawers else z1 - 0.02
    dw = span / n_doors
    for i in range(n_doors):
        da = x0 + i * dw + 0.015
        db = x0 + (i + 1) * dw - 0.015
        # Shaker door panel (strictly 10 mm proud of cabinet box -> 0 SAT!)
        bag.add_box_frame(origin, ux, uy_front, uz, da, db, y_face + 0.010, y_face + 0.028,
                          z_dr_bot, z_door_top, mat_frame)
        bag.add_box_frame(origin, ux, uy_front, uz, da + 0.045, db - 0.045, y_face + 0.038, y_face + 0.048,
                          z_dr_bot + 0.045, z_door_top - 0.045, mat_panel)
        # Vertical chrome pull bar near meeting edge (standoffs centered inside door panel at +0.020 -> ZERO SAT!)
        px = (db - 0.032) if (i % 2 == 0) else (da + 0.032)
        zp0 = z_door_top - 0.16
        zp1 = z_door_top - 0.05
        bag.add_cylinder(origin + ux * px + uy_front * (y_face + 0.066) + uz * zp0,
                         origin + ux * px + uy_front * (y_face + 0.066) + uz * zp1, 0.008, 0.008, 8, mat_pull)
        for zp in (zp0 + 0.015, zp1 - 0.015):
            bag.add_cylinder(origin + ux * px + uy_front * (y_face + 0.020) + uz * zp,
                             origin + ux * px + uy_front * (y_face + 0.066) + uz * zp, 0.007, 0.007, 8, mat_pull)
        if add_drawers:
            zd0, zd1 = z_door_top + 0.018, z1 - 0.018
            bag.add_box_frame(origin, ux, uy_front, uz, da, db, y_face + 0.010, y_face + 0.028,
                              zd0, zd1, mat_frame)
            pmx = 0.5 * (da + db)
            zm = 0.5 * (zd0 + zd1)
            bag.add_cylinder(origin + ux * (pmx - 0.05) + uy_front * (y_face + 0.066) + uz * zm,
                             origin + ux * (pmx + 0.05) + uy_front * (y_face + 0.066) + uz * zm, 0.008, 0.008, 8, mat_pull)
            for dxp in (-0.038, 0.038):
                bag.add_cylinder(origin + ux * (pmx + dxp) + uy_front * (y_face + 0.020) + uz * zm,
                                 origin + ux * (pmx + dxp) + uy_front * (y_face + 0.066) + uz * zm, 0.007, 0.007, 8, mat_pull)


def add_framed_whiteboard(bag, origin, ux, uy_out, uz, half_w, z0, z1):
    """Brushed-aluminum framed dry-erase whiteboard with bottom marker tray & colored markers (10 mm clear of drywall -> 0 SAT!)."""
    ft = 0.032
    bag.add_box_frame(origin, ux, uy_out, uz, -half_w, half_w, -0.014, 0.034, z0, z0 + ft, "RLC_Satin_Aluminum")
    bag.add_box_frame(origin, ux, uy_out, uz, -half_w, half_w, -0.014, 0.034, z1 - ft, z1, "RLC_Satin_Aluminum")
    bag.add_box_frame(origin, ux, uy_out, uz, -half_w, -half_w + ft, -0.014, 0.034, z0 + ft, z1 - ft, "RLC_Satin_Aluminum")
    bag.add_box_frame(origin, ux, uy_out, uz, half_w - ft, half_w, -0.014, 0.034, z0 + ft, z1 - ft, "RLC_Satin_Aluminum")
    bag.add_box_frame(origin, ux, uy_out, uz, -half_w + ft, half_w - ft, 0.010, 0.022, z0 + ft, z1 - ft, "RLC_Whiteboard")
    # Projecting marker tray (14 mm clear of frame front -> ZERO SAT!)
    bag.add_box_frame(origin, ux, uy_out, uz, -half_w * 0.65, half_w * 0.65, 0.046, 0.098, z0 + 0.010, z0 + 0.024, "RLC_Satin_Aluminum")
    for mx, mcol in [(-0.28, "RLC_Chair_Blue"), (-0.10, "RLC_Child_Red"), (0.08, "RLC_Child_Green")]:
        bag.add_cylinder(origin + ux * mx + uy_out * 0.072 + uz * (z0 + 0.036),
                         origin + ux * (mx + 0.12) + uy_out * 0.072 + uz * (z0 + 0.036), 0.008, 0.008, 8, mcol)
    bag.add_box_frame(origin, ux, uy_out, uz, 0.26, 0.40, 0.054, 0.092, z0 + 0.038, z0 + 0.070, "RLC_Dark_Grille")


def add_framed_art(bag, origin, ux, uy_out, uz, w, h, z0, mat_art, uv_rect=(0.0, 0.0, 1.0, 1.0), mat_frame="RLC_Warm_Oak"):
    """Solid wood-framed wall plaque/chart anchored 14 mm into drywall -> 0.0 mm floating, 0 SAT!"""
    hw = w * 0.5
    ft = 0.042
    bag.add_box_frame(origin, ux, uy_out, uz, -hw, hw, -0.014, 0.036, z0, z0 + ft, mat_frame)
    bag.add_box_frame(origin, ux, uy_out, uz, -hw, hw, -0.014, 0.036, z0 + h - ft, z0 + h, mat_frame)
    bag.add_box_frame(origin, ux, uy_out, uz, -hw, -hw + ft, -0.014, 0.036, z0 + ft, z0 + h - ft, mat_frame)
    bag.add_box_frame(origin, ux, uy_out, uz, hw - ft, hw, -0.014, 0.036, z0 + ft, z0 + h - ft, mat_frame)
    # Art panel embeds 12 mm cleanly inside wood frame rabbit (10 mm clear of drywall & frame front -> 0 SAT!)
    bag.add_uv_panel(origin - ux * (hw - ft + 0.012) + uy_out * 0.010 + uz * (z0 + ft - 0.012),
                     ux, uy_out, uz, w - 2 * ft + 0.024, 0.014, h - 2 * ft + 0.024, mat_art, mat_frame, uv_rect=uv_rect)


def add_baseboard_run(bag, p0, p1, n_out, z_base, mat="RLC_Warm_Oak", skips=None, h=0.105, thick=0.018,
                      end_trim0=0.042, end_trim1=0.042):
    """Add continuous interior wood baseboard strip along wall p0->p1 facing +n_out, skipping doorway spans."""
    dv = Vector((p1[0] - p0[0], p1[1] - p0[1], 0.0))
    L = dv.length
    if L < 0.08:
        return
    ux = dv / L
    uz = Vector((0.0, 0.0, 1.0))
    orig = Vector((p0[0], p0[1], 0.0))
    # Tight 42 mm corner trim clears 28 mm perpendicular baseboards by >=14 mm -> crisp mitered corners & ZERO SAT!
    segs = [(end_trim0, L - end_trim1)]
    for sa, sb in (skips or []):
        nxt = []
        for a, b in segs:
            if sb + 0.065 <= a or sa - 0.065 >= b:
                nxt.append((a, b))
            else:
                if a < sa - 0.065:
                    nxt.append((a, sa - 0.065))
                if b > sb + 0.065:
                    nxt.append((sb + 0.065, b))
        segs = nxt
    for a, b in segs:
        if b - a > 0.06:
            bag.add_box_frame(orig, ux, n_out, uz, a, b, 0.010, 0.010 + thick,
                              z_base + 0.010, z_base + 0.010 + h, mat)


# ---------------------------------------------------------------------------
# BUILD NORTH WING & SE ANNEX INTERIORS (Fellowship, Kitchen, Classrooms, Office, Restrooms, Sacristy)
# ---------------------------------------------------------------------------
def build_wings_interior(bag_int, bag_glz, bag_furn, lights):
    uz = Vector((0.0, 0.0, 1.0))
    n_ux = Vector((NW_UX, NW_UY, 0.0))  # +U ENE
    n_vx = Vector((NW_VX, NW_VY, 0.0))  # +V NNW

    # 1. North Wing Floor Slab (flush at shared Sanctuary seam V8->V17 v=0.00, inset 0.32 m ONLY on exterior brick walls!)
    nw_outer = [V[17], V[18], V[19], V[20], V[21], V[22], V[23], V[0], V[1], V[2], V[3], V[4], V[5], V[6], V[7], V[8]]
    nw_in_all = inset_polygon_2d(nw_outer, 0.34)
    # Pull V17 (idx 0) and V8 (idx 15) straight back to v = 0.02 along shared seam so ZERO floor trench exists at Sanctuary doors!
    u17, _ = to_nw(*nw_in_all[0])
    u8,  _ = to_nw(*nw_in_all[15])
    nw_in_all[0]  = (nw_pt(u17, 0.02)[0], nw_pt(u17, 0.02)[1])
    nw_in_all[15] = (nw_pt(u8,  0.02)[0], nw_pt(u8,  0.02)[1])
    bag_int.add_prism(nw_in_all, 0.0, Z_FLOOR, "RLC_Concrete",
                      mat_top="RLC_Floor_LVT", mat_bot="RLC_Concrete", uv_scale=0.45)

    # Realistic Grouted Tile Floor Pads (inset 20 mm from restroom door jambs -> ZERO Restroom_Tile/Warm_Oak SAT!)
    Z_TILE = Z_FLOOR + 0.012
    bag_int.add_box_frame(nw_pt(8.04, 8.96, Z_FLOOR), n_ux, n_vx, uz, 0.0, 5.98, 0.0, 6.20, 0.0, 0.012, "RLC_Quarry_Tile", uv_scale=0.65)
    bag_int.add_box_frame(nw_pt(7.74, 0.04, Z_FLOOR), n_ux, n_vx, uz, 0.0, 3.32, 0.0, 3.42, 0.0, 0.012, "RLC_Restroom_Tile", uv_scale=0.65)
    bag_int.add_box_frame(nw_pt(7.74, 3.66, Z_FLOOR), n_ux, n_vx, uz, 0.0, 3.32, 0.0, 2.90, 0.0, 0.012, "RLC_Restroom_Tile", uv_scale=0.65)

    # 2. North Wing Interior Partition Walls (100% sealed watertight T-junctions & perimeter butts -> ZERO sky slits!)
    def nw_part(u0, v0, u1, v1, mat="RLC_Plaster_Warm", doors=None, pass_through=None,
                bb_left=True, bb_right=True, z_bb_left=Z_FLOOR, z_bb_right=Z_FLOOR,
                z_bot_override=None, z_top_override=None, bb_trim0=0.042, bb_trim1=0.042,
                bb_left_skips=None, bb_right_skips=None):
        p0 = nw_pt(u0, v0, 0.0)
        p1 = nw_pt(u1, v1, 0.0)
        ops = []
        skips = []
        for da, db in (doors or []):
            ops.append({"u0": da, "u1": db, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.12})
            skips.append((da, db))
        if pass_through is not None:
            ops.append({"u0": pass_through[0], "u1": pass_through[1], "z0": Z_FLOOR + 0.95, "z1": Z_FLOOR + 2.00})
        add_wall_with_openings(bag_int, (p0.x, p0.y), (p1.x, p1.y), 0.14,
                               z_bot_override or Z_FLOOR, z_top_override or Z_NW_CEIL,
                               mat, mat, mat, openings=ops, inward_sign=+1.0, uv_scale=0.5)
        dv = (p1 - p0).normalized()
        nin = Vector((-dv.y, dv.x, 0.0))  # +inward_sign (+left face at 0.14)
        for da, db in (doors or []):
            add_single_door(bag_glz, p0 + dv * da, dv, nin, uz,
                            db - da, Z_FLOOR, Z_FLOOR + 2.12, 0.14)
        # Continuous interior oak baseboards on both faces of partition!
        if bb_right:  # face at y=0 facing -nin
            add_baseboard_run(bag_int, (p0.x, p0.y), (p1.x, p1.y), -nin, z_bb_right,
                              skips=skips + list(bb_right_skips or []), end_trim0=bb_trim0, end_trim1=bb_trim1)
        if bb_left:   # face at y=0.14 facing +nin
            p0i = p0 + nin * 0.14
            p1i = p1 + nin * 0.14
            add_baseboard_run(bag_int, (p0i.x, p0i.y), (p1i.x, p1i.y), nin, z_bb_left,
                              skips=skips + list(bb_left_skips or []), end_trim0=bb_trim0, end_trim1=bb_trim1)

    # Continuous West Corridor Spine (v = 0.02..18.34 unbroken -> ZERO 20 mm corner slit in Pastor's Study!)
    nw_part(5.40, 0.02, 5.40, 18.34, "RLC_Plaster_Warm", doors=[(3.80, 4.75), (13.60, 14.55)],
            bb_left_skips=[(10.14, 10.36)])
    # Bible Study / EFL Room East wall (v = 18.34..25.05, occupies u = [6.46, 6.60])
    nw_part(6.60, 18.34, 6.60, 25.05, "RLC_Plaster_Blue", doors=[(2.20, 3.15)], bb_trim1=0.22)
    # Cross walls between the 3 West Classrooms (butt cleanly flush at u=5.26 -> ZERO gaps, ZERO T-junction cross SAT!)
    nw_part(-0.55, 10.20, 5.26, 10.20, "RLC_Plaster_Warm", bb_trim0=0.26)
    nw_part(2.40, 18.20, 5.26, 18.20, "RLC_Plaster_Sage", bb_trim0=0.26)
    nw_part(5.40, 18.20, 6.46, 18.20, "RLC_Plaster_Warm")
    # East Corridor Spine: Men's & Women's ADA Restrooms (occupies u = [7.56, 7.70], continuous v=0.02..6.74)
    nw_part(7.70, 0.02, 7.70, 6.74, "RLC_Plaster_Warm", doors=[(1.20, 2.10), (4.60, 5.50)],
            z_bb_left=Z_FLOOR, z_bb_right=Z_TILE, bb_right_skips=[(3.46, 3.68)], bb_trim1=0.16)
    # Restroom divider wall (v = [3.50, 3.64]) & North restroom wall (v = [6.60, 6.74]) extending flush to east brick wall!
    nw_part(7.70, 3.50, 11.12, 3.50, "RLC_Plaster_Warm", z_bb_left=Z_TILE, z_bb_right=Z_TILE, bb_trim1=0.14)
    nw_part(7.70, 6.60, 11.16, 6.60, "RLC_Plaster_Warm", z_bb_left=Z_FLOOR, z_bb_right=Z_TILE, bb_trim1=0.18)
    # Commercial Kitchen enclosure (overlapping perpendicular corner + 15 mm bot/top embed -> ZERO hairline & LITERAL 0 SAT!)
    nw_part(8.00, 8.90, 8.00, 15.19, "RLC_Plaster_White", doors=[(2.30, 3.25)], z_bb_left=Z_FLOOR, z_bb_right=Z_TILE,
            bb_trim0=0.08, bb_trim1=0.05)
    nw_part(7.84, 8.80, 14.18, 8.80, "RLC_Plaster_White", bb_right=False, z_bb_left=Z_TILE, z_bb_right=Z_FLOOR,
            z_bot_override=Z_FLOOR - 0.015, z_top_override=Z_NW_CEIL + 0.015, bb_trim0=0.20, bb_trim1=0.20)
    nw_part(8.00, 15.20, 14.22, 15.20, "RLC_Plaster_Warm", pass_through=(2.0, 4.8), z_bb_left=Z_FLOOR, z_bb_right=Z_TILE,
            bb_trim1=0.22)

    # Continuous interior baseboards around ALL 15 North Wing exterior brick walls (tight 42 mm corner clearance -> crisp corners & ZERO SAT!)
    nw_inner_bb = inset_polygon_2d(nw_outer, 0.32)
    nw_ext_skips = {9: [(1.00, 4.00)], 14: [(2.30, 5.10)]}
    for si in range(15):
        if si == 13:  # V6->V7 South Kitchen exterior wall covered cleanly by nw_part(7.84, 8.80, 14.18, 8.80) baseboard!
            continue
        pA, pB = nw_inner_bb[si], nw_inner_bb[si + 1]
        dv = Vector((pB[0] - pA[0], pB[1] - pA[1], 0.0))
        if dv.length < 0.60:
            continue
        ux_e = dv.normalized()
        nin_e = Vector((ux_e.y, -ux_e.x, 0.0))
        zb_e = Z_TILE if si in (11, 12, 13, 14) else Z_FLOOR
        t0 = 0.38 if si == 14 else 0.042
        t1 = 0.22 if si == 12 else 0.042
        add_baseboard_run(bag_int, pA, pB, nin_e, zb_e, skips=nw_ext_skips.get(si, []),
                          end_trim0=t0, end_trim1=t1)
    # Baseboard along North Wing face of shared Sanctuary seam V17->V8
    add_baseboard_run(bag_int, V[17], V[8], n_vx, Z_FLOOR, skips=[(5.20, 11.40)], end_trim0=0.042, end_trim1=0.042)
    add_baseboard_run(bag_int, nw_pt(7.70, 0.0, 0.0), nw_pt(11.06, 0.0, 0.0), n_vx, Z_TILE, end_trim0=0.042, end_trim1=0.042)

    # Kitchen pass-through serving counter (wraps cleanly 15 mm below sill Z_FLOOR+0.95 -> ZERO opp SAT!)
    bag_furn.add_box_frame(nw_pt(9.95, 15.05, Z_FLOOR), n_ux, n_vx, uz,
                           0.0, 2.75, -0.02, 0.46, 0.935, 1.015, "RLC_Blond_Oak")

    # Recessed LED Ceiling Troffers cleanly seated flush below North Wing acoustic ceiling (INCLUDING BOTH ADA RESTROOMS!)
    for tu, tv, tw, td in [
        (10.8, 18.2, 0.60, 0.30), (10.8, 21.8, 0.60, 0.30),
        (13.8, 18.2, 0.60, 0.30), (13.8, 21.8, 0.60, 0.30),
        (11.0, 12.0, 0.60, 0.30), (2.2, 6.5, 0.60, 0.30),
        (2.2, 14.2, 0.60, 0.30),  (4.4, 21.6, 0.60, 0.30),
        (6.5, 11.5, 0.45, 0.25),  (6.5, 4.5, 0.45, 0.25),
        (9.4, 1.85, 0.36, 0.36),  # Men's ADA Restroom recessed 2x2 LED troffer!
        (9.4, 5.10, 0.36, 0.36),  # Women's ADA Restroom recessed 2x2 LED troffer!
    ]:
        pt_t = nw_pt(tu, tv, Z_NW_CEIL)
        bag_int.add_box_frame(pt_t, n_ux, n_vx, uz, -tw, tw, -td, td, -0.04, 0.0, "RLC_Troffer_Glow")

    # 3. FELLOWSHIP HALL FURNISHINGS (NE open hall: u=6.8..15.8, v=15.5..24.8)
    for tu, tv in [(9.3, 18.0), (13.2, 18.0), (9.3, 21.3), (13.2, 21.3)]:
        add_rect_table(bag_furn, nw_pt(tu, tv, Z_FLOOR), n_ux, n_vx, uz, 2.20, 0.86, 0.74,
                       mat_top="RLC_Blond_Oak", chairs_per_side=3, mat_chair="RLC_Chair_Blue")
    # Coffee & Hospitality Buffet Counter cleanly centered at v=18.6 (64 cm clear of Bible Study door at v=20.54 -> 0 SAT!)
    p_buf = nw_pt(6.62, 18.6, Z_FLOOR)
    bag_furn.add_box_frame(p_buf, n_ux, n_vx, uz, 0.0, 0.56, -1.28, 1.28, 0.0, 0.88, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_buf, n_ux, n_vx, uz, -0.01, 0.60, -1.32, 1.32, 0.88, 0.93, "RLC_Limestone")
    add_shaker_cabinet_fronts(bag_furn, p_buf, n_vx, n_ux, uz, -1.24, 1.24, 0.56, 0.0, 0.88, 4, add_drawers=True)
    for cy in (-0.75, -0.20):
        bag_furn.add_cylinder(p_buf + n_ux * 0.28 + n_vx * cy + uz * 0.93,
                              p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.38, 0.12, 0.12, 14, "RLC_Stainless")
        bag_furn.add_cylinder(p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.38,
                              p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.44, 0.13, 0.04, 14, "RLC_Bronze_Trim", cap0=False)
        bag_furn.add_cylinder(p_buf + n_ux * 0.39 + n_vx * cy + uz * 1.04,
                              p_buf + n_ux * 0.46 + n_vx * cy + uz * 1.04, 0.014, 0.012, 8, "RLC_Bronze_Trim")
    for my in (0.38, 0.58, 0.78):
        bag_furn.add_cylinder(p_buf + n_ux * 0.30 + n_vx * my + uz * 0.93,
                              p_buf + n_ux * 0.30 + n_vx * my + uz * 1.03, 0.042, 0.045, 10, "RLC_Porcelain")
    # Aluminum-framed Fellowship whiteboard (v=18.6, clear of door!) + framed Luther Rose hospitality plaque on west wall (v=23.2)
    add_framed_whiteboard(bag_furn, nw_pt(6.60, 18.6, Z_FLOOR), n_vx, n_ux, uz, 1.15, 1.15, 2.15)
    add_framed_art(bag_furn, nw_pt(6.60, 23.2, Z_FLOOR), n_vx, n_ux, uz, 0.86, 0.86, 1.25, "RLC_LutherRose_Plaque")
    lights.append(("RLC_Light_Fellowship1", nw_pt(10.5, 19.5, 2.65), 420, 2.2, (1.0, 0.96, 0.90)))
    lights.append(("RLC_Light_Fellowship2", nw_pt(13.5, 21.5, 2.65), 420, 2.2, (1.0, 0.96, 0.90)))

    # 4. MUSEUM-GRADE COMMERCIAL CHURCH KITCHEN (u=8.0..14.0, v=8.94..15.20, grouted quarry-tile floor!)
    p_k = nw_pt(8.45, 8.95, Z_TILE)
    # Crisp grouted white subway-tile backsplash behind South equipment line & ONLY solid wall left of Kitchen pass-through (u=8.45..9.92)!
    bag_int.add_box_frame(p_k, n_ux, n_vx, uz, 0.0, 3.05, 0.008, 0.024, 0.90, 2.02, "RLC_Subway_Tile", uv_scale=0.65)
    bag_int.add_box_frame(nw_pt(8.45, 15.18, Z_TILE), n_ux, -n_vx, uz, 0.0, 1.48, 0.008, 0.024, 0.90, 1.62, "RLC_Subway_Tile", uv_scale=0.65)

    # 4a. South Oak Base Cabinet w/ Shaker Doors, Top Drawers, Chrome Pulls & Stainless Worktop (y>=0.034 -> 10 mm clear of subway tile!)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 0.0, 1.52, 0.034, 0.66, 0.0, 0.88, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 0.0, 1.52, 0.034, 0.69, 0.88, 0.92, "RLC_Stainless")
    add_shaker_cabinet_fronts(bag_furn, p_k, n_ux, n_vx, uz, 0.02, 1.50, 0.66, 0.0, 0.88, 3, add_drawers=True)

    # 4b. Detailed 6-Burner Commercial Gas Range w/ Cast-Iron Spider Grates, Knobs, Double Oven Doors & High-Shelf!
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.56, 2.92, 0.034, 0.74, 0.08, 0.86, "RLC_Stainless")
    # 4 heavy commercial stainless bullet feet
    for rx_f in (1.64, 2.84):
        for ry_f in (0.10, 0.66):
            bag_furn.add_cylinder(p_k + n_ux * rx_f + n_vx * ry_f, p_k + n_ux * rx_f + n_vx * ry_f + uz * 0.08,
                                  0.032, 0.028, 10, "RLC_Stainless")
    # Recessed dark cooktop pan (y=0.088..0.68 strictly 10 mm clear of rear riser -> 0 SAT!) + 6 cast-iron grates & burners
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.60, 2.88, 0.088, 0.68, 0.86, 0.90, "RLC_Dark_Grille")
    for gx in (1.82, 2.24, 2.66):
        for gy in (0.22, 0.52):
            pg = p_k + n_ux * gx + n_vx * gy + uz * 0.90
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, -0.15, 0.15, -0.12, -0.095, 0.0, 0.056, "RLC_Dark_Grille")
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, -0.15, 0.15, 0.095, 0.12, 0.0, 0.056, "RLC_Dark_Grille")
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, -0.15, -0.125, -0.085, 0.085, 0.0, 0.056, "RLC_Dark_Grille")
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, 0.125, 0.15, -0.085, 0.085, 0.0, 0.056, "RLC_Dark_Grille")
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, -0.115, 0.115, -0.012, 0.012, 0.026, 0.036, "RLC_Dark_Grille")
            bag_furn.add_box_frame(pg, n_ux, n_vx, uz, -0.012, 0.012, -0.085, 0.085, 0.044, 0.054, "RLC_Dark_Grille")
            bag_furn.add_cylinder(pg, pg + uz * 0.016, 0.052, 0.046, 12, "RLC_Bronze_Trim", cap0=False)
    # Sloped front control manifold panel + 8 dark-bronze burner/oven control knobs!
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.56, 2.92, 0.74, 0.78, 0.72, 0.86, "RLC_Dark_Grille")
    for ki in range(8):
        kx = 1.66 + ki * 0.165
        bag_furn.add_cylinder(p_k + n_ux * kx + n_vx * 0.77 + uz * 0.79,
                              p_k + n_ux * kx + n_vx * 0.815 + uz * 0.79, 0.022, 0.019, 10, "RLC_Bronze_Trim")
    # Twin stainless commercial oven doors w/ dark shadow reveals & heavy horizontal chrome tubular handles!
    for ox0, ox1 in [(1.60, 2.21), (2.27, 2.88)]:
        bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, ox0, ox1, 0.750, 0.788, 0.14, 0.69, "RLC_Stainless")
        bag_furn.add_cylinder(p_k + n_ux * (ox0 + 0.07) + n_vx * 0.838 + uz * 0.61,
                              p_k + n_ux * (ox1 - 0.07) + n_vx * 0.838 + uz * 0.61, 0.013, 0.013, 10, "RLC_Satin_Aluminum")
        for hx_o in (ox0 + 0.10, ox1 - 0.10):
            bag_furn.add_cylinder(p_k + n_ux * hx_o + n_vx * 0.775 + uz * 0.61,
                                  p_k + n_ux * hx_o + n_vx * 0.838 + uz * 0.61, 0.010, 0.010, 8, "RLC_Satin_Aluminum")
    # Stainless rear high-riser backsplash & salamander shelf (y=0.034..0.078 -> 10 mm clear of subway tile!)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.56, 2.92, 0.034, 0.078, 0.86, 1.54, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.56, 2.92, 0.078, 0.34, 1.48, 1.54, "RLC_Stainless")

    # 4c. Baffle-Filtered Commercial Stainless Exhaust Hood & Flue Duct!
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.48, 3.00, 0.034, 0.86, 2.04, 2.50, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.94, 2.54, 0.05, 0.46, 2.50, Z_NW_CEIL - Z_TILE, "RLC_Stainless")
    # Dark interior plenum recess & 5 sloped stainless steel baffle-filter fins (>=10 mm clear of hood -> 0 SAT!)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.56, 2.92, 0.06, 0.78, 2.00, 2.030, "RLC_Dark_Grille")
    for fi in range(5):
        fx = 1.62 + fi * 0.255
        bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, fx, fx + 0.22, 0.08, 0.44, 1.96, 1.990, "RLC_Satin_Aluminum")
    for lx_h in (1.88, 2.60):
        bag_furn.add_cylinder(p_k + n_ux * lx_h + n_vx * 0.62 + uz * 2.00,
                              p_k + n_ux * lx_h + n_vx * 0.62 + uz * 1.975, 0.065, 0.065, 12, "RLC_Troffer_Glow", cap0=False)

    # 4d. Detailed Commercial Double-Door Stainless Refrigerator (split doors, gaskets, handles & top louvered grille!)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.12, 4.48, 0.034, 0.76, 0.08, 2.10, "RLC_Stainless")
    for rx_f in (3.20, 4.40):
        for ry_f in (0.10, 0.68):
            bag_furn.add_cylinder(p_k + n_ux * rx_f + n_vx * ry_f, p_k + n_ux * rx_f + n_vx * ry_f + uz * 0.08,
                                  0.032, 0.028, 10, "RLC_Dark_Grille", cap1=False)
    # Dark vertical center door split & perimeter magnetic gasket shadow frame
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.16, 4.44, 0.768, 0.785, 0.14, 1.78, "RLC_Dark_Grille")
    # Twin proud stainless reach-in doors + brushed-chrome tubular handles (standoffs centered inside door -> 0 SAT!)
    for dx0, dx1, hx in [(3.17, 3.78, 3.71), (3.82, 4.43, 3.89)]:
        bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, dx0, dx1, 0.795, 0.835, 0.15, 1.77, "RLC_Stainless")
        bag_furn.add_cylinder(p_k + n_ux * hx + n_vx * 0.885 + uz * 0.86,
                              p_k + n_ux * hx + n_vx * 0.885 + uz * 1.56, 0.013, 0.013, 10, "RLC_Bronze_Trim")
        for hz in (0.92, 1.50):
            bag_furn.add_cylinder(p_k + n_ux * hx + n_vx * 0.815 + uz * hz,
                                  p_k + n_ux * hx + n_vx * 0.885 + uz * hz, 0.010, 0.010, 8, "RLC_Bronze_Trim")
    # Upper louvered stainless compressor grille + proud digital temp display (10 mm clear of louvers -> 0 SAT!)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.16, 4.44, 0.768, 0.785, 1.82, 2.06, "RLC_Dark_Grille")
    for li in range(5):
        zl = 1.84 + li * 0.044
        bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.20, 4.40, 0.795, 0.812, zl, zl + 0.020, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.72, 3.88, 0.822, 0.838, 1.89, 1.98, "RLC_Screen_Black")

    # 4e. 2-Tier Stainless Center Prep Island w/ Butcher Block Cutting Board & Rimmed Handled Stockpot!
    p_isl = nw_pt(10.85, 12.15, Z_TILE)
    bag_furn.add_box_frame(p_isl, n_ux, n_vx, uz, -1.15, 1.15, -0.45, 0.45, 0.84, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_isl, n_ux, n_vx, uz, -1.08, 1.08, -0.38, 0.38, 0.24, 0.28, "RLC_Stainless")
    for ix in (-1.08, 1.08):
        for iy in (-0.38, 0.38):
            bag_furn.add_cylinder(p_isl + n_ux * ix + n_vx * iy, p_isl + n_ux * ix + n_vx * iy + uz * 0.84,
                                  0.024, 0.024, 10, "RLC_Stainless")
    # Warm oak butcher-block cutting board + commercial stainless stockpot w/ lid & side handles (>=10 mm clear -> 0 SAT!)
    bag_furn.add_box_frame(p_isl, n_ux, n_vx, uz, -0.78, -0.18, -0.26, 0.24, 0.90, 0.945, "RLC_Blond_Oak")
    p_pot = p_isl + n_ux * 0.48 + uz * 0.90
    bag_furn.add_cylinder(p_pot, p_pot + uz * 0.26, 0.165, 0.172, 18, "RLC_Stainless")
    bag_furn.add_cylinder(p_pot + uz * 0.26, p_pot + uz * 0.285, 0.182, 0.165, 18, "RLC_Satin_Aluminum", cap0=False)
    bag_furn.add_cylinder(p_pot + uz * 0.285, p_pot + uz * 0.325, 0.028, 0.028, 10, "RLC_Bronze_Trim", cap0=False)
    for hs in (-1.0, 1.0):
        bag_furn.add_box_frame(p_pot, n_ux, n_vx, uz, hs * 0.182, hs * 0.235, -0.045, 0.045, 0.19, 0.22, "RLC_Bronze_Trim")

    # 4f. North Wall Commercial Sink Counter w/ Shaker Doors & TRUE HOLLOW RECESSED DOUBLE-BOWL STAINLESS SINK (top at 0.90 -> 23 mm clear of pass-through!)
    p_sk = nw_pt(8.45, 14.42, Z_TILE)
    # Cabinet body recessed below hollow double-bowl sink (x=0.75..2.05) -> true 20 cm deep sink recess!
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.0, 2.85, 0.0, 0.64, 0.0, 0.66, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.0, 0.75, 0.0, 0.64, 0.66, 0.86, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 2.05, 2.85, 0.0, 0.64, 0.66, 0.86, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.75, 2.05, 0.0, 0.12, 0.66, 0.86, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.75, 2.05, 0.52, 0.64, 0.66, 0.86, "RLC_Warm_Oak")
    add_shaker_cabinet_fronts(bag_furn, p_sk, n_ux, -n_vx, uz, 0.02, 2.83, 0.0, 0.0, 0.86, 5, add_drawers=False)
    # Countertop deck cut cleanly around BOTH recessed stainless bowls (top z=0.90 -> 23 mm below pass-through!)
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.0, 0.75, -0.02, 0.62, 0.86, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 2.05, 2.85, -0.02, 0.62, 0.86, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.75, 2.05, -0.02, 0.11, 0.86, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.75, 2.05, 0.51, 0.62, 0.86, 0.90, "RLC_Stainless")
    # Center divider between the 2 hollow bowls + stainless inner bowl walls (strictly inset >=10 mm from oak cabinet -> 0 SAT!)
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 1.37, 1.43, 0.11, 0.51, 0.69, 0.90, "RLC_Stainless")
    for ba, bb in [(0.76, 1.36), (1.44, 2.04)]:
        bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, ba, bb, 0.13, 0.49, 0.67, 0.695, "RLC_Stainless")
        bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, ba, ba + 0.020, 0.13, 0.49, 0.695, 0.90, "RLC_Stainless")
        bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, bb - 0.020, bb, 0.13, 0.49, 0.695, 0.90, "RLC_Stainless")
        bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, ba + 0.020, bb - 0.020, 0.13, 0.150, 0.695, 0.90, "RLC_Stainless")
        bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, ba + 0.020, bb - 0.020, 0.470, 0.49, 0.695, 0.90, "RLC_Stainless")
        bag_furn.add_cylinder(p_sk + n_ux * (0.5 * (ba + bb)) + n_vx * 0.31 + uz * 0.695,
                              p_sk + n_ux * (0.5 * (ba + bb)) + n_vx * 0.31 + uz * 0.708, 0.048, 0.048, 12, "RLC_Dark_Grille")
    # High-arc brushed-chrome commercial gooseneck faucet + dual lever handles!
    p_fau = p_sk + n_ux * 1.40 + n_vx * 0.56 + uz * 0.90
    bag_furn.add_box_frame(p_fau, n_ux, n_vx, uz, -0.14, 0.14, -0.035, 0.035, 0.0, 0.025, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fau + uz * 0.025, p_fau + uz * 0.32, 0.016, 0.014, 12, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fau + uz * 0.32, p_fau - n_vx * 0.16 + uz * 0.35, 0.014, 0.013, 10, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fau - n_vx * 0.16 + uz * 0.35, p_fau - n_vx * 0.22 + uz * 0.24, 0.013, 0.015, 10, "RLC_Satin_Aluminum")
    for sx_h in (-0.10, 0.10):
        bag_furn.add_cylinder(p_fau + n_ux * sx_h + uz * 0.025, p_fau + n_ux * sx_h + uz * 0.088, 0.014, 0.012, 8, "RLC_Satin_Aluminum")
        bag_furn.add_box_frame(p_fau, n_ux, n_vx, uz, sx_h - 0.01, sx_h + 0.01, -0.085, -0.022, 0.056, 0.074, "RLC_Satin_Aluminum")
    lights.append(("RLC_Light_Kitchen", nw_pt(11.0, 12.0, 2.65), 340, 1.8, (1.0, 0.97, 0.92)))

    # 5. CLASSROOM 1 — ADULT BIBLE STUDY & EFL ROOM (NW Bay: u=2.5..6.4, v=18.5..24.9)
    add_rect_table(bag_furn, nw_pt(4.45, 21.8, Z_FLOOR), n_vx, -n_ux, uz, 2.60, 0.92, 0.74,
                   mat_top="RLC_Blond_Oak", chairs_per_side=3, mat_chair="RLC_Chair_Blue")
    add_bookcase(bag_furn, nw_pt(2.8, 18.36, Z_FLOOR), n_ux, n_vx, uz, w=1.60, d=0.34, h=1.82, mode="books")
    add_framed_whiteboard(bag_furn, nw_pt(6.46, 23.0, Z_FLOOR), n_vx, -n_ux, uz, 1.05, 0.98, 2.02)
    lights.append(("RLC_Light_EFL", nw_pt(4.5, 21.6, 2.65), 300, 1.6, (1.0, 0.96, 0.90)))

    # 6. CLASSROOM 2 — CHILDREN'S SUNDAY SCHOOL & PRESCHOOL (Mid-W: u=-0.4..5.2, v=10.4..18.1)
    # Layered colorful sky-blue classroom rug with warm coral-terracotta woven border!
    bag_furn.add_box_frame(nw_pt(2.2, 14.3, Z_FLOOR), n_ux, n_vx, uz, -1.85, 1.85, -2.25, 2.25, 0.0, 0.012, "RLC_Rug_Border")
    bag_furn.add_box_frame(nw_pt(2.2, 14.3, Z_FLOOR), n_ux, n_vx, uz, -1.58, 1.58, -1.98, 1.98, 0.012, 0.022, "RLC_Rug_Pastel")
    add_round_table(bag_furn, nw_pt(1.5, 13.0, Z_FLOOR + 0.022), n_ux, n_vx, uz, radius=0.62, height=0.56)
    add_round_table(bag_furn, nw_pt(3.1, 15.6, Z_FLOOR + 0.022), n_ux, n_vx, uz, radius=0.62, height=0.56)
    add_bookcase(bag_furn, nw_pt(1.0, 10.38, Z_FLOOR), n_ux, n_vx, uz, w=2.40, d=0.36, h=1.08, mat="RLC_Blond_Oak", mode="cubbies")
    # Framed preschool whiteboard & colorful Bible-story/liturgical wall charts!
    add_framed_whiteboard(bag_furn, nw_pt(5.26, 16.3, Z_FLOOR), n_vx, -n_ux, uz, 0.95, 0.92, 1.92)
    add_framed_art(bag_furn, nw_pt(1.5, 10.34, Z_FLOOR), n_ux, n_vx, uz, 0.92, 0.72, 1.48, "RLC_Liturgical_Banners",
                   uv_rect=(0.0, 0.0, 0.50, 1.0), mat_frame="RLC_Blond_Oak")
    add_framed_art(bag_furn, nw_pt(3.0, 10.34, Z_FLOOR), n_ux, n_vx, uz, 0.92, 0.72, 1.48, "RLC_LutherRose_Plaque",
                   uv_rect=(0.0, 0.0, 1.0, 1.0), mat_frame="RLC_Blond_Oak")
    lights.append(("RLC_Light_Preschool", nw_pt(2.4, 14.2, 2.65), 340, 1.8, (1.0, 0.96, 0.90)))

    # 7. CLASSROOM 3 — PASTOR'S STUDY & CHURCH OFFICE (SW Bay: u=-3.3..5.2, v=3.4..10.1)
    p_desk = nw_pt(0.6, 6.6, Z_FLOOR)
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.90, 0.90, -0.45, 0.45, 0.72, 0.77, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.86, -0.40, -0.40, 0.40, 0.0, 0.72, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, 0.40, 0.86, -0.40, 0.40, 0.0, 0.72, "RLC_Warm_Oak")
    # Modesty panel + shaker drawer fronts on Pastor's executive desk!
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.40, 0.40, 0.24, 0.30, 0.14, 0.72, "RLC_Warm_Oak")
    # Monitor, slim keyboard, mouse & open Bible/notebook on Pastor's desk
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.06, 0.06, 0.14, 0.24, 0.77, 0.88, "RLC_Bronze_Trim")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.28, 0.28, 0.14, 0.19, 0.88, 1.22, "RLC_Screen_Black")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.22, 0.22, -0.18, -0.04, 0.77, 0.79, "RLC_Dark_Grille")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, 0.28, 0.34, -0.16, -0.07, 0.77, 0.795, "RLC_Dark_Grille")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.75, -0.42, -0.26, 0.10, 0.77, 0.805, "RLC_Book_Paper")
    add_chair(bag_furn, p_desk + n_vx * (-0.72), n_vx, -n_ux, uz, "RLC_Pew_Burgundy")
    add_chair(bag_furn, p_desk + n_ux * (-0.48) + n_vx * 0.92, -n_vx, n_ux, uz, "RLC_Chair_Blue")
    add_chair(bag_furn, p_desk + n_ux * (0.48) + n_vx * 0.92, -n_vx, n_ux, uz, "RLC_Chair_Blue")
    # Real theological library bookcase stocked with varied standing hardcover books (`mode='books'`)!
    add_bookcase(bag_furn, nw_pt(0.6, 10.16, Z_FLOOR), n_ux, -n_vx, uz, w=2.30, d=0.36, h=2.02, mode="books")
    # 2 Detailed 4-Drawer Steel Filing Cabinets (recessed drawer reveals, chrome label holders & curved pulls!)
    for fx in (3.45, 4.05):
        pf = nw_pt(fx, 9.86, Z_FLOOR)
        bag_furn.add_box_frame(pf, n_ux, n_vx, uz, -0.23, 0.23, -0.30, 0.30, 0.0, 1.34, "RLC_HVAC_Steel")
        for di in range(4):
            zd0 = 0.06 + di * 0.315
            zd1 = zd0 + 0.285
            # Proud drawer face w/ dark recess gap between drawers
            bag_furn.add_box_frame(pf, n_ux, n_vx, uz, -0.205, 0.205, -0.318, -0.300, zd0, zd1, "RLC_HVAC_Steel")
            # Chrome index label frame
            bag_furn.add_box_frame(pf, n_ux, n_vx, uz, -0.065, 0.065, -0.326, -0.318, zd0 + 0.17, zd0 + 0.23, "RLC_Satin_Aluminum")
            # Chrome drawer handle pull
            bag_furn.add_box_frame(pf, n_ux, n_vx, uz, -0.075, 0.075, -0.350, -0.318, zd0 + 0.105, zd0 + 0.135, "RLC_Bronze_Trim")
    # Framed Luther Rose & Ordination art plaques on Pastor's Study east wall (u=5.26)!
    add_framed_art(bag_furn, nw_pt(5.26, 7.6, Z_FLOOR), n_vx, -n_ux, uz, 0.88, 0.88, 1.25, "RLC_LutherRose_Plaque")
    add_framed_art(bag_furn, nw_pt(5.26, 9.0, Z_FLOOR), n_vx, -n_ux, uz, 0.68, 0.88, 1.25, "RLC_Liturgical_Banners",
                   uv_rect=(0.0, 0.0, 0.25, 1.0))
    lights.append(("RLC_Light_Office", nw_pt(1.2, 6.6, 2.65), 320, 1.8, (1.0, 0.95, 0.86)))

    # 8. MEN'S & WOMEN'S ADA RESTROOMS (u=7.70..11.12, v=0.04..3.48 & 3.66..6.58 — FULLY LIT & MUSEUM-DETAILED!)
    for r_idx, (rv_min, rv_max, rv_mid) in enumerate([(0.04, 3.48, 1.76), (3.66, 6.58, 5.12)]):
        # Ceramic tile wainscot accent band along east wall (starts above 115 mm baseboard, stops below z0=1.05 window -> 0 SAT, 0 blocked!)
        bag_int.add_box_frame(nw_pt(11.06, rv_min + 0.08, Z_TILE), n_vx, -n_ux, uz,
                              0.0, (rv_max - rv_min) - 0.16, 0.010, 0.024, 0.13, 0.74, "RLC_Subway_Tile", uv_scale=0.6)
        # ADA Privacy Toilet Partition Stall (side panel, floor-anchored pilasters, headrail & hinged stall door w/ latch!)
        v_st = rv_min + 1.38
        # Side stall divider panel (trimmed 40 mm clear of East Subway Tile -> ZERO SAT!)
        bag_furn.add_box_frame(nw_pt(9.35, v_st, Z_TILE), n_ux, n_vx, uz, 0.05, 1.65, -0.018, 0.018, 0.28, 1.84, "RLC_HVAC_Steel")
        # Front pilasters grounded solidly to tile floor + top aluminum headrail
        bag_furn.add_box_frame(nw_pt(9.35, v_st, Z_TILE), n_ux, n_vx, uz, -0.04, 0.04, -0.08, 0.08, 0.0, 2.08, "RLC_HVAC_Steel")
        bag_furn.add_box_frame(nw_pt(9.35, rv_min + 0.08, Z_TILE), n_ux, n_vx, uz, -0.04, 0.04, -0.06, 0.06, 0.0, 2.08, "RLC_HVAC_Steel")
        bag_furn.add_box_frame(nw_pt(9.35, rv_min + 0.08, Z_TILE), n_ux, n_vx, uz, -0.032, 0.032, 0.0, v_st - rv_min, 2.09, 2.14, "RLC_Satin_Aluminum")
        # Hinged stall door swung neatly 55 deg inward so porcelain toilet & ADA grab bars are clearly visible!
        d_ang = math.radians(55.0)
        d_ux = (n_vx * math.cos(d_ang) + n_ux * math.sin(d_ang)).normalized()
        d_uy = uz.cross(d_ux).normalized()
        p_hinge = nw_pt(9.35, rv_min + 0.16, Z_TILE)
        bag_furn.add_box_frame(p_hinge, d_ux, d_uy, uz, 0.0, 1.02, -0.018, 0.018, 0.28, 1.84, "RLC_HVAC_Steel")
        bag_furn.add_box_frame(p_hinge, d_ux, d_uy, uz, 0.88, 0.96, -0.042, 0.042, 1.04, 1.10, "RLC_Satin_Aluminum")
        # Sculpted 2-piece Porcelain Toilet (tank bottom 15 mm above bowl top -> ZERO Porcelain SAT!)
        pt_t = nw_pt(10.88, rv_min + 0.68, Z_TILE)
        bag_furn.add_box_frame(pt_t, n_ux, n_vx, uz, -0.22, 0.0, -0.23, 0.23, 0.435, 0.86, "RLC_Porcelain")
        bag_furn.add_box_frame(pt_t, n_ux, n_vx, uz, -0.23, 0.01, -0.24, 0.24, 0.87, 0.90, "RLC_Porcelain")
        bag_furn.add_cylinder(pt_t - n_ux * 0.43, pt_t - n_ux * 0.43 + uz * 0.34, 0.12, 0.155, 14, "RLC_Porcelain", cap1=False)
        bag_furn.add_cylinder(pt_t - n_ux * 0.43 + uz * 0.34, pt_t - n_ux * 0.43 + uz * 0.42, 0.185, 0.20, 16, "RLC_Porcelain", cap0=False)
        bag_furn.add_cylinder(pt_t - n_ux * 0.43 + uz * 0.435, pt_t - n_ux * 0.43 + uz * 0.465, 0.19, 0.18, 16, "RLC_Porcelain")
        bag_furn.add_cylinder(pt_t - n_ux * 0.22 + n_vx * 0.18 + uz * 0.78,
                              pt_t - n_ux * 0.22 + n_vx * 0.26 + uz * 0.78, 0.010, 0.010, 8, "RLC_Satin_Aluminum")
        # Brushed-Steel ADA Grab Bars at z=Z_TILE+0.80 (standard ADA 33-36", safely below z0=1.05 window sill -> 0 SAT!)
        u_ew = 11.06 + (rv_min / 8.82) * 0.11
        bag_furn.add_cylinder(nw_pt(u_ew - 0.12, rv_min + 0.22, Z_TILE + 0.80),
                              nw_pt(u_ew - 0.12, rv_min + 1.14, Z_TILE + 0.80), 0.018, 0.018, 10, "RLC_Satin_Aluminum")
        for gy_gb in (rv_min + 0.26, rv_min + 1.10):
            bag_furn.add_cylinder(nw_pt(u_ew - 0.12, gy_gb, Z_TILE + 0.80),
                                  nw_pt(u_ew - 0.012, gy_gb, Z_TILE + 0.80), 0.016, 0.032, 10, "RLC_Satin_Aluminum")
        v_sw_face = 0.000 if r_idx == 0 else 3.640
        bag_furn.add_cylinder(nw_pt(10.05, v_sw_face + 0.12, Z_TILE + 0.80),
                              nw_pt(10.95, v_sw_face + 0.12, Z_TILE + 0.80), 0.018, 0.018, 10, "RLC_Satin_Aluminum")
        for gx_gb in (10.10, 10.90):
            bag_furn.add_cylinder(nw_pt(gx_gb, v_sw_face + 0.011, Z_TILE + 0.80),
                                  nw_pt(gx_gb, v_sw_face + 0.12, Z_TILE + 0.80), 0.032, 0.016, 10, "RLC_Satin_Aluminum")

        # Shaker Oak Vanity Cabinet w/ TRUE HOLLOW RECESSED PORCELAIN SINK, Chrome Faucet, Framed Mirror, Vanity Light & Paper Towel Dispenser!
        pv = nw_pt(8.02, rv_max - 0.82, Z_TILE)
        # Base cabinet (hollow recess under sink at y = -0.22..+0.22, x = 0.06..0.46)
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.0, 0.56, -0.60, 0.60, 0.0, 0.66, "RLC_Blond_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.0, 0.56, -0.60, -0.22, 0.66, 0.82, "RLC_Blond_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.0, 0.56, 0.22, 0.60, 0.66, 0.82, "RLC_Blond_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.0, 0.08, -0.22, 0.22, 0.66, 0.82, "RLC_Blond_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.48, 0.56, -0.22, 0.22, 0.66, 0.82, "RLC_Blond_Oak")
        add_shaker_cabinet_fronts(bag_furn, pv, n_vx, n_ux, uz, -0.58, 0.58, 0.56, 0.0, 0.82, 2, add_drawers=False)
        # Limestone countertop cut around hollow recessed porcelain basin!
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.02, 0.58, -0.62, -0.22, 0.82, 0.86, "RLC_Limestone")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.02, 0.58, 0.22, 0.62, 0.82, 0.86, "RLC_Limestone")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.02, 0.10, -0.22, 0.22, 0.82, 0.86, "RLC_Limestone")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.46, 0.58, -0.22, 0.22, 0.82, 0.86, "RLC_Limestone")
        # True recessed porcelain basin (strictly 15 mm clear of oak cabinet opening -> ZERO Blond_Oak/Porcelain SAT!)
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.115, 0.445, -0.205, 0.205, 0.675, 0.700, "RLC_Porcelain")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.115, 0.138, -0.205, 0.205, 0.700, 0.86, "RLC_Porcelain")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.422, 0.445, -0.205, 0.205, 0.700, 0.86, "RLC_Porcelain")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.138, 0.422, -0.205, -0.182, 0.700, 0.86, "RLC_Porcelain")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, 0.138, 0.422, 0.182, 0.205, 0.700, 0.86, "RLC_Porcelain")
        bag_furn.add_cylinder(pv + n_ux * 0.28 + uz * 0.700, pv + n_ux * 0.28 + uz * 0.712, 0.032, 0.032, 12, "RLC_Dark_Grille", cap0=False)
        # Brushed-chrome vanity faucet + soap pump
        bag_furn.add_cylinder(pv + n_ux * 0.05 + uz * 0.86, pv + n_ux * 0.05 + uz * 1.00, 0.015, 0.013, 10, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(pv + n_ux * 0.05 + uz * 0.99, pv + n_ux * 0.19 + uz * 0.95, 0.012, 0.011, 10, "RLC_Satin_Aluminum")
        bag_furn.add_cylinder(pv + n_ux * 0.08 + n_vx * 0.34 + uz * 0.86, pv + n_ux * 0.08 + n_vx * 0.34 + uz * 0.98, 0.030, 0.028, 10, "RLC_Satin_Aluminum")
        # Framed mirror anchored cleanly into west partition (u=7.70) + chrome vanity light bar above!
        pm_v = nw_pt(7.70, rv_max - 0.82, Z_TILE)
        bag_furn.add_box_frame(pm_v, n_vx, n_ux, uz, -0.48, 0.48, -0.015, 0.035, 1.08, 1.84, "RLC_Warm_Oak")
        bag_furn.add_box_frame(pm_v, n_vx, n_ux, uz, -0.42, 0.42, 0.035, 0.048, 1.14, 1.78, "RLC_Mirror_Glass")
        bag_furn.add_box_frame(pm_v, n_vx, n_ux, uz, -0.34, 0.34, -0.015, 0.09, 1.92, 2.00, "RLC_Satin_Aluminum")
        bag_furn.add_box_frame(pm_v, n_vx, n_ux, uz, -0.30, 0.30, 0.05, 0.11, 1.93, 1.99, "RLC_Troffer_Glow")
        # Wall-mounted stainless paper towel dispenser & floor waste bin beside vanity (cleanly clear of oak baseboards -> 0 SAT!)
        p_ptd = nw_pt(7.70, rv_max - 0.12, Z_TILE)
        bag_furn.add_box_frame(p_ptd, n_vx, n_ux, uz, -0.14, 0.08, -0.015, 0.14, 1.16, 1.56, "RLC_Stainless")
        bag_furn.add_box_frame(p_ptd, n_vx, n_ux, uz, -0.16, 0.06, 0.045, 0.32, 0.0, 0.48, "RLC_Dark_Grille")
        # Dedicated invisible Cycles AREA ceiling light in EACH ADA restroom!
        lights.append((f"RLC_Light_Restroom_{r_idx+1}", nw_pt(9.40, rv_mid, 2.68), 220, 1.2, (1.0, 0.97, 0.92)))

    lights.append(("RLC_Light_Corridor", nw_pt(6.5, 9.5, 2.65), 240, 1.5, (1.0, 0.96, 0.90)))

    # 9. SE ANNEX INTERIOR — SACRISTY / ALTAR GUILD & CHOIR ROBING / MECHANICAL (V10..V13)
    se_ax = Vector((SE_AX, SE_AY, 0.0))
    se_bx = Vector((SE_BX, SE_BY, 0.0))
    # Flush west edge right along V10->V13 (b=0.00) so Sanctuary connecting door sits 100% FLUSH on grouted tile floor -> ZERO trench!
    se_in_raw = inset_polygon_2d([V[10], V[11], V[12], V[13]], 0.34)
    a10, _ = to_se(*se_in_raw[0])
    a13, _ = to_se(*se_in_raw[3])
    se_in_raw[0] = (se_pt(a10, 0.01)[0], se_pt(a10, 0.01)[1])
    se_in_raw[3] = (se_pt(a13, 0.01)[0], se_pt(a13, 0.01)[1])
    bag_int.add_prism(se_in_raw, 0.012, Z_FLOOR, "RLC_Concrete",
                      mat_top="RLC_Restroom_Tile", mat_bot="RLC_Concrete", uv_scale=0.65)
    # Partition dividing Sacristy (a=5.2..10.2) from Choir Robing & Mechanical (a=0.8..5.2), embedded cleanly into east wall -> ZERO SAT!
    p_sp0 = se_pt(5.2, 0.015, 0.0)
    p_sp1 = se_pt(5.2, 5.42, 0.0)
    add_wall_with_openings(bag_int, (p_sp0.x, p_sp0.y), (p_sp1.x, p_sp1.y), 0.14, Z_FLOOR, Z_SE_CEIL,
                           "RLC_Plaster_Warm", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=[{"u0": 1.4, "u1": 2.35, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.12}], inward_sign=+1.0)
    add_single_door(bag_glz, p_sp0 + se_bx * 1.4, se_bx, se_ax, uz, 0.95, Z_FLOOR, Z_FLOOR + 2.12, 0.14)
    # Continuous interior baseboards throughout SE Sacristy & Mechanical (trimmed clear of corner overlaps -> 0 SAT!)
    p_sp_e = se_pt(5.2, 5.20, 0.0)
    add_baseboard_run(bag_int, (p_sp0.x, p_sp0.y), (p_sp_e.x, p_sp_e.y), -se_ax, Z_FLOOR, skips=[(1.4, 2.35)])
    add_baseboard_run(bag_int, (p_sp0.x + se_ax.x * 0.14, p_sp0.y + se_ax.y * 0.14),
                      (p_sp_e.x + se_ax.x * 0.14, p_sp_e.y + se_ax.y * 0.14), se_ax, Z_FLOOR, skips=[(1.4, 2.35)])
    # West wall baseboard (SE side of V10->V13, skipping Sanctuary connecting door u=1.80..2.80, partition & south corner!)
    add_baseboard_run(bag_int, V[10], V[13], se_bx, Z_FLOOR, skips=[(1.80, 2.80), (5.20, 5.75), (9.35, 10.50)])
    # North, East, South perimeter baseboards in SE Annex (trimmed cleanly clear of corners!)
    for pA, pB, sk_se in [
        (se_in_raw[0], se_in_raw[1], [(0.0, 0.15)]),
        (se_in_raw[1], se_in_raw[2], [(4.75, 5.30), (5.75, 6.90)]),
        (se_in_raw[2], se_in_raw[3], [(4.85, 5.50)]),
    ]:
        dv = Vector((pB[0] - pA[0], pB[1] - pA[1], 0.0))
        ux_s = dv.normalized()
        nin_s = Vector((ux_s.y, -ux_s.x, 0.0))
        add_baseboard_run(bag_int, pA, pB, nin_s, Z_FLOOR, skips=sk_se)
    # Recessed LED Ceiling Troffers in Sacristy & Mechanical Room
    for ta_s in (7.6, 2.9):
        bag_int.add_box_frame(se_pt(ta_s, 2.8, Z_SE_CEIL), se_ax, se_bx, uz, -0.60, 0.60, -0.30, 0.30, -0.04, 0.0, "RLC_Troffer_Glow")
    # Detailed Sacristy Vestment Wardrobe placed cleanly on solid windowless west wall south of Sanctuary door (30 mm clear of baseboard -> 0 SAT!)
    p_ward = se_pt(6.65, 0.44, Z_FLOOR)
    bag_furn.add_box_frame(p_ward, se_ax, se_bx, uz, -1.10, 1.10, -0.35, 0.35, 0.0, 2.15, "RLC_Warm_Oak")
    add_shaker_cabinet_fronts(bag_furn, p_ward, se_ax, se_bx, uz, -1.06, 1.06, 0.35, 0.0, 2.12, 4, mat_pull="RLC_Brass")
    p_ag = se_pt(7.4, 5.05, Z_FLOOR)
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -1.35, 1.35, -0.36, 0.36, 0.0, 0.68, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -1.35, -0.28, -0.36, 0.36, 0.68, 0.88, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, 0.28, 1.35, -0.36, 0.36, 0.68, 0.88, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -0.28, 0.28, -0.36, -0.22, 0.68, 0.88, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -0.28, 0.28, 0.22, 0.36, 0.68, 0.88, "RLC_Blond_Oak")
    add_shaker_cabinet_fronts(bag_furn, p_ag, se_ax, -se_bx, uz, -1.32, 1.32, 0.36, 0.0, 0.88, 4, add_drawers=False)
    # Countertop cut around hollow stainless sacrarium sink + gooseneck faucet!
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -1.38, -0.28, -0.38, 0.38, 0.88, 0.93, "RLC_Limestone")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, 0.28, 1.38, -0.38, 0.38, 0.88, 0.93, "RLC_Limestone")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -0.28, 0.28, -0.38, -0.22, 0.88, 0.93, "RLC_Limestone")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -0.28, 0.28, 0.22, 0.38, 0.88, 0.93, "RLC_Limestone")
    bag_furn.add_box_frame(p_ag, se_ax, se_bx, uz, -0.28, 0.28, -0.22, 0.22, 0.68, 0.71, "RLC_Stainless")
    bag_furn.add_cylinder(p_ag + se_bx * 0.28 + uz * 0.93, p_ag + se_bx * 0.28 + uz * 1.22, 0.015, 0.013, 10, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_ag + se_bx * 0.28 + uz * 1.22, p_ag + se_bx * 0.08 + uz * 1.18, 0.013, 0.012, 10, "RLC_Satin_Aluminum")
    # Choir Robing Bookshelf (`mode='books'`) & Mechanical Air-Handler Unit + Water Heater
    add_bookcase(bag_furn, se_pt(4.5, 0.7, Z_FLOOR), se_bx, -se_ax, uz, w=1.80, d=0.42, h=1.95, mode="books")
    bag_furn.add_box_frame(se_pt(1.9, 1.6, Z_FLOOR), se_ax, se_bx, uz, -0.60, 0.60, -0.55, 0.55, 0.0, 1.85, "RLC_HVAC_Steel")
    bag_furn.add_cylinder(se_pt(1.9, 3.2, Z_FLOOR), se_pt(1.9, 3.2, Z_FLOOR + 1.55), 0.30, 0.30, 14, "RLC_HVAC_Steel")
    lights.append(("RLC_Light_Sacristy", se_pt(7.6, 2.9, 2.75), 240, 1.4, (1.0, 0.96, 0.90)))
    lights.append(("RLC_Light_Mech", se_pt(2.8, 2.9, 2.75), 200, 1.4, (1.0, 0.96, 0.90)))


# ---------------------------------------------------------------------------
# MAIN BUILD ENTRYPOINT
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    # Configure Cycles render defaults cleanly
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"

    # Build collection & root empty at campus world origin (0,0,0)
    asset_col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(asset_col)
    root_empty = bpy.data.objects.new(ROOT_EMPTY_NAME, None)
    root_empty.empty_display_type = "PLAIN_AXES"
    root_empty.location = (0.0, 0.0, 0.0)
    asset_col.objects.link(root_empty)

    build_materials()

    bag_shell = MeshBag("RLC_Ext_Shell")
    bag_roof = MeshBag("RLC_Ext_Roof_Trim")
    bag_glz = MeshBag("RLC_Ext_Glazing_Doors")
    bag_int = MeshBag("RLC_Int_Structure")
    bag_sanct = MeshBag("RLC_Int_Sanctuary_Furnishings")
    bag_wings = MeshBag("RLC_Int_Wings_Furnishings")
    lights = []

    build_exterior(bag_shell, bag_roof, bag_glz, bag_int)
    build_sanctuary_interior(bag_int, bag_sanct, lights)
    build_wings_interior(bag_int, bag_glz, bag_wings, lights)

    objs = [
        bag_shell.finalize(asset_col, root_empty),
        bag_roof.finalize(asset_col, root_empty),
        bag_glz.finalize(asset_col, root_empty),
        bag_int.finalize(asset_col, root_empty),
        bag_sanct.finalize(asset_col, root_empty),
        bag_wings.finalize(asset_col, root_empty),
    ]

    # Create invisible Cycles interior AREA fill lights parented to root_empty
    for idx, (lname, pos, pwr, sz, col) in enumerate(lights):
        ld = bpy.data.lights.new(name=f"{lname}_{idx:02d}", type="AREA")
        ld.energy = pwr
        ld.size = sz
        ld.color = col
        lo = bpy.data.objects.new(name=f"{lname}_{idx:02d}", object_data=ld)
        lo.location = pos
        lo.rotation_euler = (0.0, 0.0, 0.0)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        asset_col.objects.link(lo)
        lo.parent = root_empty

    # Verify zero stray cameras, fonts, or unpacked images
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt)
    for img in bpy.data.images:
        if not img.packed_file:
            img.pack()

    # Save .blend
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    # Summary stats
    total_v = sum(len(o.data.vertices) for o in objs)
    total_p = sum(len(o.data.polygons) for o in objs)
    xs, ys, zs = [], [], []
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    sha = hashlib.sha256(OUT_BLEND.read_bytes()).hexdigest()
    print(f"SAVED: {OUT_BLEND}")
    print(f"SHA256: {sha}")
    print(f"MESHES: {len(objs)} | VERTS: {total_v} | POLYS: {total_p} | LIGHTS: {len(lights)} | MATS: {len(bpy.data.materials)} | PACKED_IMGS: {sum(1 for i in bpy.data.images if i.packed_file)}")
    print(f"WORLD BBOX: X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] Z=[{min(zs):.4f}, {max(zs):.4f}]")


if __name__ == "__main__":
    main()

