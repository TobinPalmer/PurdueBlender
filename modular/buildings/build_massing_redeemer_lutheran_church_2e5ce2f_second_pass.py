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
    make_pbr_mat("RLC_Ceramic_Tile", (0.80, 0.79, 0.75), rough=0.28, spec=0.55,
                 noise_scale=24.0, color_var=0.05, bump_str=0.05)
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
    # Frame wrapping wall thickness cleanly (starts 10 mm above floor & flush at jambs -> 0 SAT w/ plaster!)
    y0, y1 = -0.016, wall_t + 0.016
    bag.add_box_frame(orig, ux, n_in, uz, 0.000, ft, y0, y1, z0 + 0.010, z1, mat_frame)
    bag.add_box_frame(orig, ux, n_in, uz, w - ft, w, y0, y1, z0 + 0.010, z1, mat_frame)
    bag.add_box_frame(orig, ux, n_in, uz, ft, w - ft, y0, y1, z1 - ft, z1, mat_frame)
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
    bmesh.ops.remove_doubles(tb, verts=tb.verts, dist=0.0005)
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

    # 1f. Protruding White Glulam Ridge Beam Nose + Twin Triangular Louvered Gable Vents at V15 peak (DSC00622!)
    k_ux_v = Vector((K_UX, K_UY, 0.0))
    k_tx_v = Vector((K_TX, K_TY, 0.0))
    bag_roof.add_box_frame(
        Vector((p15[0], p15[1], 0.0)), k_ux_v, k_tx_v, uz,
        -0.58, 0.12, -0.14, 0.14, Z_V15 - 0.86, Z_V15 - 0.18, "RLC_White_Soffit"
    )
    # Twin triangular louvered gable vents flanking the protruding ridge beam nose (proud 14 mm -> 0 SAT!)
    for side_ux, side_out in [(ux_wsw, n_out_wsw), (ux_sth, n_out_sth)]:
        orig_v = Vector((p15[0], p15[1], 0.0)) + side_ux * 0.22 + side_out * 0.014
        for li in range(4):
            zl = Z_V15 - 0.96 + li * 0.105
            w_slat = max(0.14, 0.56 - li * 0.11)
            bag_roof.add_box_frame(orig_v, side_ux, side_out, uz,
                                   0.0, w_slat, 0.0, 0.045, zl, zl + 0.045, "RLC_White_Soffit")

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
    add_wall_with_openings(bag_shell, V[16], V[17], wall_t, 0.0, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_Warm", "RLC_Brick_Exterior",
                           openings=[], inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[16], miter_in1=km[17])
    # V17 -> V8 (11.38 m shared interior wall between Sanctuary and North Wing, mitered watertight at V17 & V8!)
    op_seam_nw = [{"u0": 5.20, "u1": 7.10, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.18}]
    add_wall_with_openings(bag_int, V[17], V[8], 0.28, 0.0, lambda x, y: min(Z_NW_PARAPET, ceil_z_kite(x, y)),
                           "RLC_Plaster_Warm", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=op_seam_nw, inward_sign=-1.0, uv_scale=0.5,
                           miter_in0=km[17], miter_in1=km[8])
    # Upper clerestory brick wall ONLY where Sanctuary roof rises cleanly above North Wing parapet (u = 2.6..11.38 -> zero roof sliver!)
    ux_178_s = Vector((V[8][0] - V[17][0], V[8][1] - V[17][1], 0.0))
    L178 = ux_178_s.length
    p17_hi = (V[17][0] + ux_178_s.x * (2.6 / L178), V[17][1] + ux_178_s.y * (2.6 / L178))
    add_wall_with_openings(bag_shell, p17_hi, V[8], 0.28, Z_NW_PARAPET + 0.02, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Plaster_White",
                           openings=[], inward_sign=-1.0, uv_scale=0.55,
                           miter_in1=km[8])
    add_double_door(bag_glz, V[17], V[8], 5.20, 7.10, Z_FLOOR, Z_FLOOR + 2.18, 0.28,
                    inward_sign=-1.0, mat_frame="RLC_Warm_Oak", mat_leaf="RLC_Warm_Oak", glazed=True)
    # Illuminated green EXIT sign mounted above sanctuary double doors (matching Pulpit1.jpg!)
    ux_178 = Vector((V[8][0] - V[17][0], V[8][1] - V[17][1], 0.0)).normalized()
    nin_178 = Vector((ux_178.y, -ux_178.x, 0.0))  # into Sanctuary
    orig_exit = Vector((V[17][0], V[17][1], 0.0)) + ux_178 * 5.95 + nin_178 * 0.28
    bag_int.add_box_frame(orig_exit, ux_178, nin_178, uz, 0.0, 0.40, 0.0, 0.06,
                          Z_FLOOR + 2.26, Z_FLOOR + 2.46, "RLC_White_Coping",
                          face_mats=["RLC_White_Coping", "RLC_White_Coping", "RLC_White_Coping",
                                     "RLC_White_Coping", "RLC_Exit_Green", "RLC_White_Coping"])

    # 1j. Sanctuary SE Seam Wall (V10 -> V14 shared partition w/ SE Annex, mitered watertight at V10 & V14 -> zero sky gap or roof sliver!)
    op_seam_se = [{"u0": 1.80, "u1": 2.80, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.14}]
    add_wall_with_openings(bag_int, V[10], V[14], 0.28, 0.0, lambda x, y: min(Z_SE_PARAPET, ceil_z_kite(x, y)),
                           "RLC_Plaster_White", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=op_seam_se, inward_sign=-1.0, uv_scale=0.5,
                           miter_in0=km[10], miter_in1=km[14])
    # Upper clerestory wall ONLY near V10 where ceil_z_kite > Z_SE_PARAPET (u = 0.0..2.2 m -> seals V10 corner cleanly with zero V14 roof poke!)
    ux_1014_s = Vector((V[14][0] - V[10][0], V[14][1] - V[10][1], 0.0))
    L1014 = ux_1014_s.length
    p10_lo = (V[10][0] + ux_1014_s.x * (2.2 / L1014), V[10][1] + ux_1014_s.y * (2.2 / L1014))
    add_wall_with_openings(bag_shell, V[10], p10_lo, 0.28, Z_SE_PARAPET + 0.02, ceil_z_kite,
                           "RLC_Brick_Exterior", "RLC_Plaster_White", "RLC_Plaster_White",
                           openings=[], inward_sign=-1.0, uv_scale=0.55,
                           miter_in0=km[10])
    ux_1014 = ux_1014_s / L1014
    nin_1014 = Vector((ux_1014.y, -ux_1014.x, 0.0))
    add_single_door(bag_glz, Vector((V[10][0], V[10][1], 0.0)) + ux_1014 * 1.80,
                    ux_1014, nin_1014, uz, 1.00, Z_FLOOR, Z_FLOOR + 2.14, 0.28)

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

    # Crisp dark-bronze ridge cap running along V15_ov -> V9_ov (strictly above roof_z_kite by 0.008..0.065 m -> 0 SAT!)
    p15_r = Vector((p15_ov.x, p15_ov.y, roof_z_kite(p15_ov.x, p15_ov.y)))
    p9_r  = Vector((p9_ov.x,  p9_ov.y,  roof_z_kite(p9_ov.x,  p9_ov.y)))
    r_dir = (p9_r - p15_r).normalized()
    r_lat = Vector((K_TX, K_TY, 0.0))
    r_up  = r_lat.cross(r_dir).normalized()
    if r_up.z < 0:
        r_up = -r_up
    bag_roof.add_box_frame(p15_r, r_dir, r_lat, r_up,
                           0.0, (p9_r - p15_r).length, -0.18, 0.18, 0.012, 0.075, "RLC_Bronze_Trim")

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
             {"type": "win",  "u0": 5.30, "u1": 7.50, "z0": 1.05, "z1": 2.48, "mull": 1}],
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
                                  wall_t, inward_sign=-1.0, mullions=s["mull"])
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

    # Ground-level HVAC condenser units along SW North Wing bay (V19->V20, visible in esri_z20!)
    ux_1920 = Vector((V[20][0] - V[19][0], V[20][1] - V[19][1], 0.0)).normalized()
    nout_1920 = Vector((-ux_1920.y, ux_1920.x, 0.0))  # outward WSW
    for cu in (0.65, 1.85, 3.05):
        oc = Vector((V[19][0], V[19][1], 0.0)) + ux_1920 * cu + nout_1920 * 0.25
        bag_shell.add_box_frame(oc, ux_1920, nout_1920, uz, -0.45, 0.45, 0.0, 0.85, 0.0, 0.12, "RLC_Concrete")
        bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.38, 0.38, 0.06, 0.78, 0.12, 0.92, "RLC_HVAC_Steel")
        bag_roof.add_box_frame(oc, ux_1920, nout_1920, uz, -0.30, 0.30, 0.14, 0.70, 0.92, 0.96, "RLC_Dark_Grille")

    # North Wing recessed dark EPDM flat roof deck (inset inside masonry walls -> ZERO brick/EPDM SAT!)
    nw_slab_poly = inset_polygon_2d(nw_poly, wall_t - 0.02)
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

    # SE Annex recessed dark EPDM flat roof (inset 0.35 m cleanly inside 4-corner walls -> ZERO brick/EPDM SAT!)
    se_slab_poly = inset_polygon_2d(se_poly, 0.35)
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
    # Twin Potted White Peace Lilies flanking altar cross (redeemer_services_banner.jpg!)
    for ty in (-0.82, 0.82):
        pl = p_alt + k_ux * 0.06 + k_tx * ty + uz * 0.996
        bag_furn.add_cylinder(pl, pl + uz * 0.20, 0.075, 0.10, 14, "RLC_Ceramic_Pot")
        # Rich cluster of arching green foliage leaves (staggered base Z & cap0=False -> ZERO SAT!)
        for li in range(10):
            ang = li * (2.0 * math.pi / 10.0)
            rad_d = k_ux * math.cos(ang) + k_tx * math.sin(ang)
            z_base_l = 0.14 + (li % 5) * 0.010
            bag_furn.add_cylinder(pl + rad_d * 0.03 + uz * z_base_l,
                                  pl + rad_d * 0.24 + uz * (0.34 + (li % 3) * 0.04),
                                  0.011, 0.042, 6, "RLC_Foliage_Green", cap0=False)
        for bi in range(4):
            ang = bi * (math.pi * 0.5) + 0.4
            rad_d = k_ux * math.cos(ang) + k_tx * math.sin(ang)
            stem_top = pl + rad_d * 0.12 + uz * (0.44 + (bi % 2) * 0.05)
            bag_furn.add_cylinder(pl + rad_d * 0.02 + uz * (0.14 + bi * 0.012), stem_top,
                                  0.006, 0.005, 6, "RLC_Foliage_Green", cap0=False)
            bag_furn.add_cylinder(stem_top, stem_top + uz * 0.11 + rad_d * 0.03,
                                  0.036, 0.008, 8, "RLC_Lily_White", cap0=False)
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
    # Flared reading desk top + lip + open Bible + gooseneck mic
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.32, 0.30, -0.44, 0.44, 1.04, 1.18, "RLC_Blond_Oak")
    bag_furn.add_box_frame(p_pul, k_ux, k_tx, uz, -0.14, 0.14, -0.20, 0.20, 1.18, 1.22, "RLC_Book_Paper")
    bag_furn.add_cylinder(p_pul + k_ux * (-0.18) + k_tx * 0.26 + uz * 1.18,
                          p_pul + k_ux * (-0.04) + k_tx * 0.14 + uz * 1.44, 0.006, 0.006, 8, "RLC_Bronze_Trim")
    bag_furn.add_cylinder(p_pul + k_ux * (-0.04) + k_tx * 0.14 + uz * 1.44,
                          p_pul + k_ux * 0.02 + k_tx * 0.09 + uz * 1.48, 0.016, 0.014, 8, "RLC_Dark_Grille")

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

    # 11. Brushed-Steel Modern Ceiling Fan anchored solidly into central glulam ridge beam (ZERO floating!)
    p_fan_top = kite_pt(18.8, 0.0, ceil_z_kite(*kite_pt(18.8, 0.0)[:2]) - 0.52)
    p_fan_hub = p_fan_top - uz * 1.50
    bag_furn.add_cylinder(p_fan_top + uz * 0.06, p_fan_top - uz * 0.14, 0.09, 0.07, 14, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fan_top - uz * 0.14, p_fan_hub, 0.016, 0.016, 10, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_fan_hub + uz * 0.08, p_fan_hub - uz * 0.08, 0.12, 0.12, 16, "RLC_Satin_Aluminum")
    for bi in range(3):
        ang = bi * (2.0 * math.pi / 3.0) + 0.35
        b_dir = k_ux * math.cos(ang) + k_tx * math.sin(ang)
        b_lat = uz.cross(b_dir)
        bag_furn.add_box_frame(p_fan_hub, b_dir, b_lat, uz, 0.10, 0.92, -0.055, 0.055, -0.012, 0.012, "RLC_Satin_Aluminum")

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
    # 8 rows on NW (left) bank, 8 rows on SE (right) bank, gently canted 10 deg toward the altar (V9)
    for row in range(8):
        s_row = 17.65 - row * 1.28
        max_t = min(kite_half_width_at(s_row) - 1.35, 7.6)
        pew_len = max(2.4, max_t - 1.25)
        for side in (+1.0, -1.0):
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

    # 15. 4 Colorful Hanging Liturgical Banners on White Piers (clear of Right Lyric Monitor at u=8.92 -> zero overlap!)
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
            bag_furn.add_cylinder(pb_w + bux * dx_b - bnin * 0.018 + uz * z_top_b,
                                  pb_w + bux * dx_b + bnin * 0.06 + uz * z_top_b,
                                  0.010, 0.010, 8, "RLC_Warm_Oak")
        bag_furn.add_cylinder(pb_w - bux * 0.38 + bnin * 0.06 + uz * z_top_b,
                              pb_w + bux * 0.38 + bnin * 0.06 + uz * z_top_b,
                              0.014, 0.014, 10, "RLC_Warm_Oak")
        u0_b, u1_b = bi * 0.25, (bi + 1) * 0.25
        bag_furn.add_uv_panel(
            pb_w - bux * 0.31 + bnin * 0.05 + uz * z_bot_b,
            bux, bnin, uz, 0.62, 0.018, (z_top_b - 0.015) - z_bot_b,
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
    # Balcony structural floor slab (s = 0.7..6.0 m, tapering cleanly inside SW kite walls!)
    balc_z = 2.95
    balc_poly = [
        (kite_pt(0.75,  0.35)[0], kite_pt(0.75,  0.35)[1]),
        (kite_pt(5.85,  6.20)[0], kite_pt(5.85,  6.20)[1]),
        (kite_pt(5.85, -6.20)[0], kite_pt(5.85, -6.20)[1]),
        (kite_pt(0.75, -0.35)[0], kite_pt(0.75, -0.35)[1]),
    ]
    bag_int.add_prism(balc_poly, balc_z - 0.24, balc_z, "RLC_Blond_Oak",
                      mat_top="RLC_Carpet_Taupe", mat_bot="RLC_Plaster_White", uv_scale=0.5)
    # Two stout glulam columns supporting the balcony front edge cleanly on carpet top (Z_FLOOR + 0.014 -> 0 SAT!)
    for ct in (-3.6, 3.6):
        pc = kite_pt(5.45, ct, Z_FLOOR + 0.014)
        bag_int.add_box_frame(pc, k_ux, k_tx, uz, -0.12, 0.12, -0.12, 0.12, 0.0, balc_z - 0.24 - (Z_FLOOR + 0.014), "RLC_Glulam_Cedar")
    # Balcony front oak-capped modesty parapet railing overlooking the nave & altar!
    bag_int.add_box_frame(kite_pt(5.65, 0.0, balc_z), k_ux, k_tx, uz,
                          0.0, 0.18, -6.10, 6.10, 0.0, 0.96, "RLC_Blond_Oak")
    bag_int.add_box_frame(kite_pt(5.61, 0.0, balc_z), k_ux, k_tx, uz,
                          0.0, 0.26, -6.12, 6.12, 0.96, 1.03, "RLC_Warm_Oak")

    # Staircase ascending from SW Narthex up to Balcony (open-riser oak treads on twin sloped stringers -> 0 SAT!)
    n_st = 14
    st_dz = (balc_z - Z_FLOOR) / n_st
    for ty_str in (6.36, 7.42):
        ps0 = kite_pt(9.55, ty_str, Z_FLOOR)
        ps1 = kite_pt(5.85, ty_str, balc_z - 0.24)
        s_dir = (ps1 - ps0).normalized()
        s_up = k_tx.cross(s_dir).normalized()
        if s_up.z < 0:
            s_up = -s_up
        bag_int.add_box_frame(ps0, s_dir, k_tx, s_up, 0.0, (ps1 - ps0).length, -0.04, 0.04, -0.14, 0.06, "RLC_Warm_Oak")
    for si in range(n_st):
        sx0 = 9.55 - si * 0.265
        sz1 = Z_FLOOR + (si + 1) * st_dz
        bag_int.add_box_frame(kite_pt(sx0, 6.40, 0.0), k_ux, k_tx, uz,
                              -0.25, 0.0, 0.0, 0.98, sz1 - 0.055, sz1, "RLC_Blond_Oak")
    # Stair handrail posts & slanted rail
    p_sh0 = kite_pt(9.55, 6.32, Z_FLOOR + 0.92)
    p_sh1 = kite_pt(5.85, 6.32, balc_z + 0.96)
    bag_int.add_cylinder(kite_pt(9.55, 6.32, Z_FLOOR), p_sh0, 0.032, 0.032, 8, "RLC_Warm_Oak")
    bag_int.add_cylinder(kite_pt(5.85, 6.32, balc_z), p_sh1, 0.032, 0.032, 8, "RLC_Warm_Oak")
    bag_int.add_cylinder(p_sh0, p_sh1, 0.026, 0.026, 10, "RLC_Warm_Oak")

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


def add_bookcase(bag, pos, ux, uy, uz, w=1.20, d=0.34, h=1.85, mat="RLC_Warm_Oak"):
    bag.add_box_frame(pos, ux, uy, uz, 0.0, 0.035, 0.0, d, 0.0, h, mat)
    bag.add_box_frame(pos, ux, uy, uz, w - 0.035, w, 0.0, d, 0.0, h, mat)
    bag.add_box_frame(pos, ux, uy, uz, 0.035, w - 0.035, 0.0, 0.025, 0.0, h, mat)
    book_mats = ["RLC_Pew_Burgundy", "RLC_Chair_Blue", "RLC_Child_Green", "RLC_Book_Paper"]
    shelf_step = (h - 0.14) / 4.0
    book_h = min(0.22, shelf_step - 0.065)
    for si in range(5):
        zs = 0.08 + si * shelf_step
        bag.add_box_frame(pos, ux, uy, uz, 0.035, w - 0.035, 0.025, d, zs, zs + 0.03, mat)
        if si < 4 and book_h > 0.08:
            for bi in range(4):
                bx = 0.08 + bi * ((w - 0.24) / 4.0)
                bag.add_box_frame(pos, ux, uy, uz, bx, bx + 0.16, 0.05, d - 0.05,
                                  zs + 0.03, zs + 0.03 + book_h, book_mats[(si + bi) % len(book_mats)])


# ---------------------------------------------------------------------------
# BUILD NORTH WING & SE ANNEX INTERIORS (Fellowship, Kitchen, Classrooms, Office, Restrooms, Sacristy)
# ---------------------------------------------------------------------------
def build_wings_interior(bag_int, bag_glz, bag_furn, lights):
    uz = Vector((0.0, 0.0, 1.0))
    n_ux = Vector((NW_UX, NW_UY, 0.0))  # +U ENE
    n_vx = Vector((NW_VX, NW_VY, 0.0))  # +V NNW

    # 1. North Wing Floor Slab (inset 0.34 m strictly inside 0.32 m masonry walls -> ZERO brick/concrete SAT!)
    nw_poly = inset_polygon_2d([V[17], V[18], V[19], V[20], V[21], V[22], V[23], V[0], V[1], V[2], V[3], V[4], V[5], V[6], V[7], V[8]], 0.34)
    bag_int.add_prism(nw_poly, 0.0, Z_FLOOR, "RLC_Concrete",
                      mat_top="RLC_Floor_LVT", mat_bot="RLC_Concrete", uv_scale=0.45)

    # Ceramic tile floor patches (separate Men's & Women's restroom pads clear of divider wall -> 0 SAT!)
    Z_TILE = Z_FLOOR + 0.012
    bag_int.add_box_frame(nw_pt(8.18, 9.02, Z_FLOOR), n_ux, n_vx, uz, 0.0, 5.75, 0.0, 5.95, 0.0, 0.012, "RLC_Ceramic_Tile")
    bag_int.add_box_frame(nw_pt(7.86, 0.40, Z_FLOOR), n_ux, n_vx, uz, 0.0, 3.15, 0.0, 3.04, 0.0, 0.012, "RLC_Ceramic_Tile")
    bag_int.add_box_frame(nw_pt(7.86, 3.68, Z_FLOOR), n_ux, n_vx, uz, 0.0, 3.15, 0.0, 2.86, 0.0, 0.012, "RLC_Ceramic_Tile")

    # 2. North Wing Interior Partition Walls (clean T-junction trims -> 0 partition SAT!)
    def nw_part(u0, v0, u1, v1, mat="RLC_Plaster_Warm", door_at=None, pass_through=None):
        p0 = nw_pt(u0, v0, 0.0)
        p1 = nw_pt(u1, v1, 0.0)
        ops = []
        if door_at is not None:
            ops.append({"u0": door_at[0], "u1": door_at[1], "z0": Z_FLOOR, "z1": Z_FLOOR + 2.12})
        if pass_through is not None:
            ops.append({"u0": pass_through[0], "u1": pass_through[1], "z0": Z_FLOOR + 0.95, "z1": Z_FLOOR + 2.00})
        add_wall_with_openings(bag_int, (p0.x, p0.y), (p1.x, p1.y), 0.14, Z_FLOOR, Z_NW_CEIL,
                               mat, mat, mat, openings=ops, inward_sign=+1.0, uv_scale=0.5)
        if door_at is not None:
            dv = (p1 - p0).normalized()
            nin = Vector((-dv.y, dv.x, 0.0))
            add_single_door(bag_glz, p0 + dv * door_at[0], dv, nin, uz,
                            door_at[1] - door_at[0], Z_FLOOR, Z_FLOOR + 2.12, 0.14)

    # West wall of corridor (separated cleanly by 0.0 at cross-walls -> zero T-junction overlap!)
    nw_part(5.4, 0.35, 5.4, 10.18, "RLC_Plaster_Warm", door_at=(3.8, 4.75))
    nw_part(5.4, 10.36, 5.4, 18.18, "RLC_Plaster_Sage", door_at=(3.4, 4.35))
    nw_part(6.6, 18.36, 6.6, 25.0, "RLC_Plaster_Blue", door_at=(2.2, 3.15))
    # Cross walls between the 3 West Classrooms (trimmed cleanly before corridor spine!)
    nw_part(-0.7, 10.20, 5.24, 10.20, "RLC_Plaster_Warm")
    nw_part(2.2, 18.20, 6.44, 18.20, "RLC_Plaster_Sage")
    # East wall of corridor: Restrooms & Kitchen (trimmed cleanly at T-junctions!)
    nw_part(7.7, 0.35, 7.7, 6.58, "RLC_Plaster_Warm", door_at=(1.2, 2.1))
    nw_part(7.72, 3.5, 11.1, 3.5, "RLC_Plaster_Warm")
    nw_part(7.72, 6.6, 11.1, 6.6, "RLC_Plaster_Warm", door_at=(0.8, 1.7))
    nw_part(8.0, 8.82, 8.0, 15.18, "RLC_Plaster_White", door_at=(2.4, 3.35))
    nw_part(8.02, 8.80, 14.0, 8.80, "RLC_Plaster_White")
    nw_part(8.02, 15.20, 14.30, 15.20, "RLC_Plaster_Warm", pass_through=(2.0, 4.8))
    # Kitchen pass-through counter (top at 0.985, 35 mm proud of pass-through sill -> 0 SAT!)
    bag_furn.add_box_frame(nw_pt(9.95, 15.05, Z_FLOOR), n_ux, n_vx, uz,
                           0.0, 2.75, -0.02, 0.46, 0.915, 0.985, "RLC_Blond_Oak")

    # Recessed LED Ceiling Troffers cleanly seated flush below North Wing acoustic ceiling (Z_NW_CEIL)
    for tu, tv in [(10.8, 18.2), (10.8, 21.8), (13.8, 18.2), (13.8, 21.8),
                   (11.0, 12.0), (2.2, 6.5), (2.2, 14.2), (4.4, 21.6), (6.5, 11.5), (6.5, 4.5)]:
        pt_t = nw_pt(tu, tv, Z_NW_CEIL)
        bag_int.add_box_frame(pt_t, n_ux, n_vx, uz, -0.60, 0.60, -0.30, 0.30, -0.04, 0.0, "RLC_Troffer_Glow")

    # 3. FELLOWSHIP HALL FURNISHINGS (NE open hall: u=6.8..15.8, v=15.5..24.8)
    # 4 Banquet Fellowship Tables w/ 6 chairs each (soup suppers, EFL, Chinese ministry, coffee hour!)
    for tu, tv in [(9.3, 18.0), (13.2, 18.0), (9.3, 21.3), (13.2, 21.3)]:
        add_rect_table(bag_furn, nw_pt(tu, tv, Z_FLOOR), n_ux, n_vx, uz, 2.20, 0.86, 0.74,
                       mat_top="RLC_Blond_Oak", chairs_per_side=3, mat_chair="RLC_Chair_Blue")
    # Coffee & Hospitality Buffet Counter along Kitchen Pass-Through / West Wall
    p_buf = nw_pt(7.05, 19.2, Z_FLOOR)
    bag_furn.add_box_frame(p_buf, n_ux, n_vx, uz, 0.0, 0.56, -1.60, 1.60, 0.0, 0.88, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_buf, n_ux, n_vx, uz, -0.02, 0.60, -1.64, 1.64, 0.88, 0.93, "RLC_Limestone")
    # Stainless coffee urns on buffet counter
    for cy in (-0.85, -0.25):
        bag_furn.add_cylinder(p_buf + n_ux * 0.28 + n_vx * cy + uz * 0.93,
                              p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.38, 0.12, 0.12, 14, "RLC_Stainless")
        bag_furn.add_cylinder(p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.38,
                              p_buf + n_ux * 0.28 + n_vx * cy + uz * 1.44, 0.13, 0.04, 14, "RLC_Bronze_Trim")
    lights.append(("RLC_Light_Fellowship1", nw_pt(10.5, 19.5, 2.65), 420, 2.2, (1.0, 0.96, 0.90)))
    lights.append(("RLC_Light_Fellowship2", nw_pt(13.5, 21.5, 2.65), 420, 2.2, (1.0, 0.96, 0.90)))

    # 4. COMMERCIAL CHURCH KITCHEN (u=8.2..13.9, v=9.0..15.0, seated cleanly on Z_TILE!)
    p_k = nw_pt(8.6, 9.02, Z_TILE)
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 0.0, 1.50, 0.0, 0.66, 0.0, 0.88, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 0.0, 1.50, 0.0, 0.68, 0.88, 0.92, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.55, 2.85, 0.0, 0.74, 0.0, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.62, 2.78, 0.06, 0.66, 0.90, 0.94, "RLC_Dark_Grille")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.48, 2.92, 0.0, 0.82, 2.02, 2.48, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 1.92, 2.48, 0.04, 0.42, 2.48, Z_NW_CEIL - Z_TILE, "RLC_Stainless")
    bag_furn.add_box_frame(p_k, n_ux, n_vx, uz, 3.10, 4.45, 0.0, 0.78, 0.0, 2.08, "RLC_Stainless")
    for hx in (3.68, 3.87):
        bag_furn.add_cylinder(p_k + n_ux * hx + n_vx * 0.82 + uz * 0.95,
                              p_k + n_ux * hx + n_vx * 0.82 + uz * 1.62, 0.012, 0.012, 8, "RLC_Bronze_Trim")
        for hz in (1.00, 1.57):
            bag_furn.add_cylinder(p_k + n_ux * hx + n_vx * 0.78 + uz * hz,
                                  p_k + n_ux * hx + n_vx * 0.82 + uz * hz, 0.010, 0.010, 8, "RLC_Bronze_Trim")
    p_isl = nw_pt(10.8, 12.2, Z_TILE)
    bag_furn.add_box_frame(p_isl, n_ux, n_vx, uz, -1.15, 1.15, -0.45, 0.45, 0.84, 0.90, "RLC_Stainless")
    bag_furn.add_box_frame(p_isl, n_ux, n_vx, uz, -1.08, 1.08, -0.38, 0.38, 0.24, 0.28, "RLC_Stainless")
    for ix in (-1.08, 1.08):
        for iy in (-0.38, 0.38):
            bag_furn.add_cylinder(p_isl + n_ux * ix + n_vx * iy, p_isl + n_ux * ix + n_vx * iy + uz * 0.84,
                                  0.024, 0.024, 10, "RLC_Stainless")
    p_sk = nw_pt(8.6, 14.36, Z_TILE)
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.0, 2.6, 0.0, 0.62, 0.0, 0.88, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_sk, n_ux, n_vx, uz, 0.0, 2.6, 0.0, 0.64, 0.88, 0.92, "RLC_Stainless")
    bag_furn.add_cylinder(p_sk + n_ux * 1.3 + n_vx * 0.54 + uz * 0.92,
                          p_sk + n_ux * 1.3 + n_vx * 0.54 + uz * 1.24, 0.016, 0.014, 10, "RLC_Satin_Aluminum")
    bag_furn.add_cylinder(p_sk + n_ux * 1.3 + n_vx * 0.54 + uz * 1.24,
                          p_sk + n_ux * 1.3 + n_vx * 0.34 + uz * 1.18, 0.014, 0.012, 10, "RLC_Satin_Aluminum")
    lights.append(("RLC_Light_Kitchen", nw_pt(11.0, 12.0, 2.65), 340, 1.8, (1.0, 0.97, 0.92)))

    # 5. CLASSROOM 1 — ADULT BIBLE STUDY & EFL ROOM (NW Bay: u=2.5..6.4, v=18.5..24.9)
    add_rect_table(bag_furn, nw_pt(4.45, 21.8, Z_FLOOR), n_vx, -n_ux, uz, 2.60, 0.92, 0.74,
                   mat_top="RLC_Blond_Oak", chairs_per_side=3, mat_chair="RLC_Chair_Blue")
    add_bookcase(bag_furn, nw_pt(2.8, 18.42, Z_FLOOR), n_ux, n_vx, uz, w=1.40, d=0.34, h=1.80)
    # Wall whiteboard embedded 12 mm into east partition (v=23.2 -> 0 SAT, 0 floating!)
    bag_furn.add_box_frame(nw_pt(6.60, 23.2, Z_FLOOR), n_ux, n_vx, uz,
                           -0.04, 0.015, -0.95, 0.95, 0.95, 2.05, "RLC_Whiteboard")
    lights.append(("RLC_Light_EFL", nw_pt(4.5, 21.6, 2.65), 300, 1.6, (1.0, 0.96, 0.90)))

    # 6. CLASSROOM 2 — CHILDREN'S SUNDAY SCHOOL & PURDUE PRESCHOOL LANGUAGE ROOM (Mid-W: u=-0.4..5.2, v=10.5..18.0)
    bag_furn.add_box_frame(nw_pt(2.2, 14.3, Z_FLOOR), n_ux, n_vx, uz, -1.8, 1.8, -2.2, 2.2, 0.0, 0.012, "RLC_Rug_Pastel")
    add_round_table(bag_furn, nw_pt(1.5, 13.0, Z_FLOOR + 0.012), n_ux, n_vx, uz, radius=0.62, height=0.56)
    add_round_table(bag_furn, nw_pt(3.1, 15.6, Z_FLOOR + 0.012), n_ux, n_vx, uz, radius=0.62, height=0.56)
    add_bookcase(bag_furn, nw_pt(1.0, 10.38, Z_FLOOR), n_ux, n_vx, uz, w=2.40, d=0.36, h=1.05, mat="RLC_Blond_Oak")
    # Wall whiteboard embedded 12 mm into east partition (v=16.3 -> 0 SAT, 0 floating!)
    bag_furn.add_box_frame(nw_pt(5.40, 16.3, Z_FLOOR), n_ux, n_vx, uz,
                           -0.04, 0.015, -0.95, 0.95, 0.90, 1.95, "RLC_Whiteboard")
    lights.append(("RLC_Light_Preschool", nw_pt(2.4, 14.2, 2.65), 340, 1.8, (1.0, 0.96, 0.90)))

    # 7. CLASSROOM 3 — PASTOR'S STUDY & CHURCH OFFICE (SW Bay: u=-3.3..5.2, v=3.4..10.0)
    p_desk = nw_pt(0.6, 6.6, Z_FLOOR)
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.88, 0.88, -0.44, 0.44, 0.72, 0.77, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.84, -0.40, -0.40, 0.40, 0.0, 0.72, "RLC_Warm_Oak")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, 0.40, 0.84, -0.40, 0.40, 0.0, 0.72, "RLC_Warm_Oak")
    # Monitor on desk
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.06, 0.06, 0.14, 0.24, 0.77, 0.88, "RLC_Bronze_Trim")
    bag_furn.add_box_frame(p_desk, n_ux, n_vx, uz, -0.28, 0.28, 0.14, 0.19, 0.88, 1.22, "RLC_Screen_Black")
    add_chair(bag_furn, p_desk + n_vx * (-0.72), n_vx, -n_ux, uz, "RLC_Pew_Burgundy")
    add_chair(bag_furn, p_desk + n_ux * (-0.48) + n_vx * 0.92, -n_vx, n_ux, uz, "RLC_Chair_Blue")
    add_chair(bag_furn, p_desk + n_ux * (0.48) + n_vx * 0.92, -n_vx, n_ux, uz, "RLC_Chair_Blue")
    add_bookcase(bag_furn, nw_pt(0.8, 9.76, Z_FLOOR), n_ux, -n_vx, uz, w=2.20, d=0.36, h=2.00)
    # 2 Metal filing cabinets
    for fx in (3.4, 4.0):
        bag_furn.add_box_frame(nw_pt(fx, 9.6, Z_FLOOR), n_ux, n_vx, uz, -0.22, 0.22, -0.30, 0.30, 0.0, 1.32, "RLC_HVAC_Steel")
    lights.append(("RLC_Light_Office", nw_pt(1.2, 6.6, 2.65), 320, 1.8, (1.0, 0.95, 0.86)))

    # 8. MEN'S & WOMEN'S RESTROOMS (u=7.9..11.1, v=0.4..6.5, seated cleanly on Z_TILE!)
    for rv in (1.9, 5.1):
        pt_t = nw_pt(10.65, rv, Z_TILE)
        bag_furn.add_box_frame(pt_t, n_ux, n_vx, uz, -0.22, 0.0, -0.24, 0.24, 0.38, 0.82, "RLC_Porcelain")
        bag_furn.add_cylinder(pt_t - n_ux * 0.36, pt_t - n_ux * 0.36 + uz * 0.42, 0.16, 0.20, 14, "RLC_Porcelain")
        pv = nw_pt(8.45, rv, Z_TILE)
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.28, 0.28, -0.58, 0.58, 0.0, 0.82, "RLC_Blond_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.30, 0.30, -0.60, 0.60, 0.82, 0.86, "RLC_Limestone")
        bag_furn.add_cylinder(pv + uz * 0.86, pv + uz * 0.89, 0.22, 0.24, 14, "RLC_Porcelain")
        for sy in (-0.36, 0.36):
            bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.27, -0.22, sy - 0.025, sy + 0.025, 0.86, 1.10, "RLC_Warm_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.28, -0.22, -0.44, 0.44, 1.10, 1.82, "RLC_Warm_Oak")
        bag_furn.add_box_frame(pv, n_ux, n_vx, uz, -0.22, -0.20, -0.39, 0.39, 1.15, 1.77, "RLC_Mirror_Glass")
    lights.append(("RLC_Light_Corridor", nw_pt(6.5, 9.5, 2.65), 240, 1.5, (1.0, 0.96, 0.90)))

    # 9. SE ANNEX INTERIOR — SACRISTY / ALTAR GUILD & CHOIR ROBING / MECHANICAL (V10..V13)
    se_ax = Vector((SE_AX, SE_AY, 0.0))
    se_bx = Vector((SE_BX, SE_BY, 0.0))
    se_poly = inset_polygon_2d([V[10], V[11], V[12], V[13]], 0.35)
    bag_int.add_prism(se_poly, 0.0, Z_FLOOR, "RLC_Concrete",
                      mat_top="RLC_Ceramic_Tile", mat_bot="RLC_Concrete", uv_scale=0.5)
    # Partition dividing Sacristy (a=5.2..10.2) from Choir Robing & Mechanical (a=0.8..5.2)
    p_sp0 = se_pt(5.2, 0.25, 0.0)
    p_sp1 = se_pt(5.2, 5.45, 0.0)
    add_wall_with_openings(bag_int, (p_sp0.x, p_sp0.y), (p_sp1.x, p_sp1.y), 0.14, Z_FLOOR, Z_SE_CEIL,
                           "RLC_Plaster_Warm", "RLC_Plaster_Warm", "RLC_Plaster_Warm",
                           openings=[{"u0": 1.4, "u1": 2.35, "z0": Z_FLOOR, "z1": Z_FLOOR + 2.12}], inward_sign=+1.0)
    add_single_door(bag_glz, p_sp0 + se_bx * 1.4, se_bx, se_ax, uz, 0.95, Z_FLOOR, Z_FLOOR + 2.12, 0.14)
    # Sacristy Vestment Wardrobe & Altar Guild Sacrarium Counter
    bag_furn.add_box_frame(se_pt(9.2, 2.8, Z_FLOOR), se_ax, se_bx, uz, -0.35, 0.35, -1.20, 1.20, 0.0, 2.15, "RLC_Warm_Oak")
    bag_furn.add_box_frame(se_pt(7.2, 4.9, Z_FLOOR), se_ax, se_bx, uz, -1.35, 1.35, -0.36, 0.36, 0.0, 0.88, "RLC_Blond_Oak")
    bag_furn.add_box_frame(se_pt(7.2, 4.9, Z_FLOOR), se_ax, se_bx, uz, -1.38, 1.38, -0.38, 0.38, 0.88, 0.93, "RLC_Limestone")
    # Choir Robing Shelf & Mechanical Air-Handler Unit
    add_bookcase(bag_furn, se_pt(4.5, 0.7, Z_FLOOR), se_bx, -se_ax, uz, w=1.80, d=0.42, h=1.95)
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

