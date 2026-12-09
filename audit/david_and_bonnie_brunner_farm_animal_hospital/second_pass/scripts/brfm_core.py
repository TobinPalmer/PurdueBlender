"""
Core geometry constants, exact Purdue GIS FID 408 local transform, PBR shaders,
and zero-SAT BMesh accumulator for Rank 175: David and Bonnie Brunner Farm Animal Hospital (BRFM).
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

ASSET_ID = "david_and_bonnie_brunner_farm_animal_hospital"
SCENE_NAME = "Scene"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
TEX_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/textures")

# Exact manifest placement origin (stored as scene metadata; geometry lives in LOCAL coordinates around (0,0,0)!)
PLACEMENT_ORIGIN_XY = [220.99837938145174, -1034.971977165294]
THETA = -0.027625  # -1.5828 deg exact orthogonal building orientation matching GIS FID 408
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Exact 16-vertex rotated orthogonal UV footprint constants (verified to <= 2 cm of GIS FID 408!)
U_W = -30.40       # West Drive-Through exterior wall
U_SW_STEP = -18.12 # South SW 0.95 m setback step
U_NW_STEP = -17.60 # NW Drive-Through -> North middle wall step
U_REC_W = -7.04    # Entrance D West return wall of Client Reception Wing
U_REC_E = 15.70    # Client Reception Wing East return wall
U_E_SET = 26.26    # NE / SE setback East wall
U_E_OUT = 30.73    # East Support/Utility Wing outer wall (facing S. Grant St.)

V_N_REC = 25.99    # North Client Reception Wing facade (7 narrow vertical windows)
V_N_MID = 22.33    # North flat-roof middle facade (West & East of Reception)
V_NW_BAY = 19.29   # NW Drive-Through EXIT & roll-up door facade
V_E_N = 14.41      # East Wing North return
V_E_S = -15.46     # East Wing South return
V_S_SW = -22.50    # SW Drive-Through ENTRANCE facade
V_S_OUT = -23.40   # South Cattle Barn Alley facade

# Photogrammetrically calibrated elevations (from pvm_int_drive_through_unloading_02.jpg + Esri z19 aerial)
Z_FLR = 0.04
Z_OFF_CEIL = 3.35   # Reception, Offices, Conference, Restrooms ceiling
Z_SURG_CEIL = 4.05  # Surgery Suite 120 laminar ceiling
Z_BARN_CEIL = 4.35  # Corrugated white metal barn/treatment/drive-through ceiling
Z_ROOF_LOW = 5.15   # Lower perimeter white TPO flat roof deck
Z_PARA_LOW = 5.65   # Lower flat-roof limestone coping top
Z_ROOF_MID = 6.05   # Central raised white TPO high-bay roof deck
Z_PARA_MID = 6.42   # Central raised white TPO parapet top
Z_HIP_EAVE = 6.25   # Raised North & East terracotta hip-roof eave soffit
Z_HIP_RIDGE = 8.45  # Terracotta clay-tile hip-roof ridge

MATS = {}


def W(u, v, z):
    """Map rotated orthogonal building coords (u, v, z) into exact LOCAL asset coords (x, y, z)."""
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def _bsdf(name, color, rough=0.5, metal=0.0, spec=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1.0)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _add_noise_bump(m, scale=28.0, strength=0.14, c2=None, dist=0.006):
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    if c2 is not None:
        c1 = bsdf.inputs["Base Color"].default_value[:3]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.inputs["A"].default_value = (*c1, 1.0)
        mix.inputs["B"].default_value = (*c2, 1.0)
        nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = dist
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])


def _mat_brick(name, c1, c2, mortar, scale=3.4):
    m = _bsdf(name, c1, 0.80, 0.0, 0.22)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 0.56
    brk.inputs["Row Height"].default_value = 0.175
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.24
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_wall(name, base, mortar, scale=2.2, bw=0.52, rh=0.26, rough=0.60):
    m = _bsdf(name, base, rough, 0.0, 0.30)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.96, base[1] * 0.96, base[2] * 0.96, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_floor(name, base, mortar, scale=1.4, bw=1.2, rh=0.32, rough=0.45):
    m = _bsdf(name, base, rough, 0.0, 0.36)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.35
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.92, base[1] * 0.92, base[2] * 0.92, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.10
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_corrugated_ceil(name, base_rgb=(0.82, 0.83, 0.82)):
    """White corrugated ribbed steel barn/clinical ceiling matching BRFM interior photos."""
    m = _bsdf(name, base_rgb, 0.36, 0.18, 0.48)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.wave_type = 'BANDS'
    wav.bands_direction = 'X'
    wav.wave_profile = 'SIN'
    wav.inputs["Scale"].default_value = 4.2
    nt.links.new(tc.outputs["Object"], wav.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (base_rgb[0] * 0.88, base_rgb[1] * 0.89, base_rgb[2] * 0.88, 1.0)
    mix.inputs["B"].default_value = (*base_rgb, 1.0)
    nt.links.new(wav.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.24
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(wav.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_glass_arch(name, tint_out=(0.20, 0.32, 0.40), tint_in=(0.92, 0.95, 0.98), reflect_out=0.42, rough=0.02):
    """Single-sheet glazing w/ Backfacing Fresnel outside, crystal-clear inside, and Is Shadow Ray bypass."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint_out, 0.35)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_shad.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    tr_out = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_out.inputs["Color"].default_value = (*tint_out, 1.0)
    gl_out = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_out.inputs["Color"].default_value = (0.86, 0.92, 0.98, 1.0)
    gl_out.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    f_out = nt.nodes.new("ShaderNodeMath")
    f_out.operation = 'MULTIPLY_ADD'
    f_out.inputs[1].default_value = reflect_out
    f_out.inputs[2].default_value = 0.14
    nt.links.new(lw.outputs["Facing"], f_out.inputs[0])
    mx_out = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f_out.outputs["Value"], mx_out.inputs["Fac"])
    nt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
    nt.links.new(gl_out.outputs["BSDF"], mx_out.inputs[2])
    tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
    gl_in = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_in.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    gl_in.inputs["Roughness"].default_value = 0.015
    mx_in = nt.nodes.new("ShaderNodeMixShader")
    mx_in.inputs["Fac"].default_value = 0.03
    nt.links.new(tr_in.outputs["BSDF"], mx_in.inputs[1])
    nt.links.new(gl_in.outputs["BSDF"], mx_in.inputs[2])
    mx_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mx_bf.inputs["Fac"])
    nt.links.new(mx_out.outputs["Shader"], mx_bf.inputs[1])
    nt.links.new(mx_in.outputs["Shader"], mx_bf.inputs[2])
    mx_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt.links.new(mx_bf.outputs["Shader"], mx_sh.inputs[1])
    nt.links.new(tr_shad.outputs["BSDF"], mx_sh.inputs[2])
    nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _mat_glass_frosted(name, tint=(0.86, 0.90, 0.92), rough=0.38):
    """Translucent acid-etched privacy glass for exterior restroom windows (diffused daylight, zero clear exterior view!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint, 0.78)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_shad.inputs["Color"].default_value = (0.78, 0.82, 0.85, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.0
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.90, 0.94, 0.96, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 95.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bmp.outputs["Normal"], transl.inputs["Normal"])
    mx_f = nt.nodes.new("ShaderNodeMixShader")
    mx_f.inputs["Fac"].default_value = 0.58
    nt.links.new(bsdf.outputs["BSDF"], mx_f.inputs[1])
    nt.links.new(transl.outputs["BSDF"], mx_f.inputs[2])
    mx_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt.links.new(mx_f.outputs["Shader"], mx_sh.inputs[1])
    nt.links.new(tr_shad.outputs["BSDF"], mx_sh.inputs[2])
    nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _mat_clay_tile_roof(name, filename):
    """Rich Spanish barrel clay-tile roof combining packed texture + crisp wave-rib/course bump relief."""
    path = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'REPEAT'
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    # High-frequency Spanish barrel-tile vertical ribs (X) + horizontal lap courses (Y) in UV space
    wav_u = nt.nodes.new("ShaderNodeTexWave")
    wav_u.wave_type = 'BANDS'
    wav_u.bands_direction = 'X'
    wav_u.wave_profile = 'SIN'
    wav_u.inputs["Scale"].default_value = 14.0
    nt.links.new(tc.outputs["UV"], wav_u.inputs["Vector"])
    wav_v = nt.nodes.new("ShaderNodeTexWave")
    wav_v.wave_type = 'BANDS'
    wav_v.bands_direction = 'Y'
    wav_v.wave_profile = 'SAW'
    wav_v.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["UV"], wav_v.inputs["Vector"])
    comb_h = nt.nodes.new("ShaderNodeMath")
    comb_h.operation = 'MULTIPLY_ADD'
    comb_h.inputs[1].default_value = 0.72
    nt.links.new(wav_u.outputs["Fac"], comb_h.inputs[0])
    m_v = nt.nodes.new("ShaderNodeMath")
    m_v.operation = 'MULTIPLY'
    m_v.inputs[1].default_value = 0.28
    nt.links.new(wav_v.outputs["Fac"], m_v.inputs[0])
    nt.links.new(m_v.outputs["Value"], comb_h.inputs[2])
    # Modulate base terracotta tone with rib crevices for crisp aerial & street readability
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = 'RGBA'
    mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.42
    nt.links.new(tex.outputs["Color"], mix_c.inputs["A"])
    mix_s = nt.nodes.new("ShaderNodeMix")
    mix_s.data_type = 'RGBA'
    mix_s.inputs["A"].default_value = (0.48, 0.38, 0.34, 1.0)
    mix_s.inputs["B"].default_value = (1.00, 0.98, 0.96, 1.0)
    nt.links.new(comb_h.outputs["Value"], mix_s.inputs["Factor"])
    nt.links.new(mix_s.outputs["Result"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.46
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.36
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.58
    bmp.inputs["Distance"].default_value = 0.032
    nt.links.new(comb_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_emit(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1.0)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.20
    return m


def _mat_image(name, filename, rough=0.34, emit=0.0, repeat=False, bump=0.0):
    path = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'REPEAT' if repeat else 'CLIP'
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if bump > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.010
        nt.links.new(tex.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def init_materials():
    MATS.clear()
    # Exterior 2022 Flad Architects Purdue Veterinary palette (exact match to pvm_int_drive_through_unloading_02.jpg)
    MATS["brick"] = _mat_brick("BRFM_Brick_Purdue", c1=(0.24, 0.068, 0.032), c2=(0.135, 0.038, 0.018), mortar=(0.38, 0.35, 0.30), scale=3.4)
    MATS["limestone"] = _bsdf("BRFM_Indiana_Limestone", (0.58, 0.54, 0.46), 0.76, 0.0, 0.24)
    _add_noise_bump(MATS["limestone"], 18.0, 0.12, (0.48, 0.44, 0.38))
    MATS["tile_roof"] = _mat_clay_tile_roof("BRFM_Roof_ClayTile", "BRFM_Tile_Roof_Tex.png")
    MATS["tile_ridge"] = _bsdf("BRFM_Roof_ClayRidge", (0.34, 0.088, 0.042), 0.46, 0.0, 0.36)
    _add_noise_bump(MATS["tile_ridge"], 24.0, 0.14, (0.24, 0.062, 0.030))
    MATS["roof_tpo"] = _bsdf("BRFM_Roof_WhiteTPO", (0.74, 0.75, 0.74), 0.72, 0.0, 0.22)
    _add_noise_bump(MATS["roof_tpo"], 12.0, 0.08, (0.64, 0.65, 0.65))
    MATS["bronze_dark"] = _bsdf("BRFM_Anodized_DarkBronze", (0.042, 0.038, 0.035), 0.36, 0.72, 0.56)
    MATS["rollup_bronze"] = _mat_tile_wall("BRFM_Rollup_DarkBronze", (0.068, 0.062, 0.056), (0.028, 0.026, 0.024), scale=2.2, bw=4.0, rh=0.45, rough=0.42)
    MATS["louver_blade"] = _bsdf("BRFM_Louver_Bronze", (0.14, 0.14, 0.15), 0.38, 0.70, 0.54)
    MATS["louver_plenum"] = _bsdf("BRFM_Louver_DarkPlenum", (0.014, 0.016, 0.018), 0.88, 0.0, 0.12)
    MATS["concrete"] = _mat_tile_floor("BRFM_Concrete_Site", (0.44, 0.43, 0.41), (0.30, 0.29, 0.28), scale=0.60, bw=1.5, rh=1.5, rough=0.82)
    MATS["asphalt"] = _bsdf("BRFM_Asphalt_Drive", (0.11, 0.115, 0.12), 0.88, 0.0, 0.18)
    _add_noise_bump(MATS["asphalt"], 42.0, 0.18, (0.075, 0.078, 0.082))
    MATS["ada_blue"] = _bsdf("BRFM_ADA_StripeBlue", (0.10, 0.42, 0.78), 0.52, 0.0, 0.30)
    MATS["fence_dark"] = _bsdf("BRFM_PastureFence_Wood", (0.055, 0.042, 0.032), 0.76, 0.0, 0.18)
    MATS["mulch"] = _bsdf("BRFM_Mulch_Dark", (0.040, 0.024, 0.014), 0.94, 0.0, 0.06)
    MATS["grass"] = _bsdf("BRFM_Lawn_Grass", (0.12, 0.22, 0.075), 0.88, 0.0, 0.08)
    _add_noise_bump(MATS["grass"], 38.0, 0.18, (0.08, 0.16, 0.05))
    MATS["bark"] = _bsdf("BRFM_Tree_Bark", (0.11, 0.075, 0.048), 0.88, 0.0, 0.08)
    MATS["foliage"] = _bsdf("BRFM_Foliage_Forest", (0.016, 0.044, 0.014), 0.80, 0.0, 0.08)
    _add_noise_bump(MATS["foliage"], 46.0, 0.24, (0.009, 0.026, 0.008))
    MATS["foliage_olive"] = _bsdf("BRFM_Foliage_Olive", (0.026, 0.062, 0.018), 0.78, 0.0, 0.10)
    MATS["foliage_sage"] = _bsdf("BRFM_Foliage_Sage", (0.044, 0.086, 0.026), 0.76, 0.0, 0.10)

    # Glazing
    MATS["glass_ext"] = _mat_glass_arch("BRFM_Glass_Exterior", (0.20, 0.32, 0.40), (0.92, 0.95, 0.98), reflect_out=0.42, rough=0.02)
    MATS["glass_frosted"] = _mat_glass_frosted("BRFM_Glass_FrostedPrivacy", (0.86, 0.90, 0.92), rough=0.38)
    MATS["glass_clear"] = _mat_glass_arch("BRFM_Glass_ClearInterior", (0.88, 0.93, 0.96), (0.92, 0.95, 0.98), reflect_out=0.05, rough=0.015)

    # Interior Finishes (matched directly to official PVM Virtual Tour photography!)
    MATS["wall_cmu"] = _mat_tile_wall("BRFM_Wall_GlazedCMU", (0.74, 0.74, 0.70), (0.50, 0.50, 0.47), scale=2.2, bw=0.52, rh=0.26, rough=0.44)
    MATS["wall_slate"] = _bsdf("BRFM_Wall_ReceptionSlate", (0.14, 0.22, 0.31), 0.68, 0.0, 0.22)
    MATS["wall_office"] = _bsdf("BRFM_Wall_OfficeGypsum", (0.76, 0.74, 0.70), 0.76, 0.0, 0.18)
    MATS["wall_stall_white"] = _bsdf("BRFM_Wall_StallConcrete", (0.78, 0.78, 0.75), 0.52, 0.0, 0.28)
    MATS["ceil_corrugated"] = _mat_corrugated_ceil("BRFM_Ceil_CorrugatedMetal", (0.80, 0.81, 0.80))
    MATS["ceiling"] = _bsdf("BRFM_Ceil_Gypsum", (0.82, 0.82, 0.81), 0.80, 0.0, 0.14)
    MATS["floor_barn"] = _bsdf("BRFM_Floor_BarnConcrete", (0.26, 0.27, 0.26), 0.48, 0.0, 0.36)
    _add_noise_bump(MATS["floor_barn"], 54.0, 0.08, (0.20, 0.21, 0.20), dist=0.004)
    MATS["floor_clinical"] = _bsdf("BRFM_Floor_ClinicalEpoxy", (0.30, 0.32, 0.32), 0.36, 0.0, 0.44)
    _add_noise_bump(MATS["floor_clinical"], 72.0, 0.06, (0.23, 0.25, 0.26), dist=0.004)
    MATS["floor_lobby"] = _mat_tile_floor("BRFM_Floor_LobbyOakTile", (0.52, 0.47, 0.40), (0.34, 0.30, 0.26), scale=1.6, bw=1.1, rh=0.24, rough=0.38)
    MATS["tile_bath"] = _mat_tile_wall("BRFM_Tile_Restroom", (0.58, 0.62, 0.62), (0.30, 0.34, 0.36), scale=3.8, bw=0.32, rh=0.32, rough=0.36)
    MATS["tile_floor"] = _mat_tile_floor("BRFM_Tile_BathFloor", (0.20, 0.23, 0.26), (0.10, 0.12, 0.14), scale=3.2, bw=0.34, rh=0.34, rough=0.38)
    MATS["epoxy_cove"] = _bsdf("BRFM_Base_CoveGray", (0.14, 0.15, 0.16), 0.44, 0.0, 0.38)

    # Equipment, Livestock Steel, Clinical & Barn Finishes
    MATS["galvanized"] = _bsdf("BRFM_Galvanized_CattleSteel", (0.52, 0.55, 0.57), 0.38, 0.78, 0.58)
    _add_noise_bump(MATS["galvanized"], 48.0, 0.06, (0.44, 0.47, 0.49), dist=0.004)
    MATS["stainless"] = _bsdf("BRFM_Stainless_316", (0.68, 0.71, 0.73), 0.22, 0.92, 0.70)
    MATS["stainless_brushed"] = _bsdf("BRFM_Stainless_Brushed", (0.48, 0.51, 0.54), 0.20, 0.96, 0.78)
    _add_noise_bump(MATS["stainless_brushed"], 85.0, 0.05, (0.42, 0.45, 0.48), dist=0.003)
    MATS["chrome"] = _bsdf("BRFM_Chrome", (0.84, 0.86, 0.88), 0.10, 0.96, 0.82)
    MATS["steel_dark"] = _bsdf("BRFM_Steel_DarkChute", (0.07, 0.075, 0.08), 0.42, 0.68, 0.48)
    MATS["rubber_black"] = _bsdf("BRFM_Rubber_Mat", (0.036, 0.038, 0.040), 0.76, 0.0, 0.22)
    MATS["counter_quartz"] = _bsdf("BRFM_Counter_SlateQuartz", (0.18, 0.21, 0.24), 0.18, 0.0, 0.62)
    MATS["door_oak"] = _bsdf("BRFM_Door_NaturalOak", (0.48, 0.32, 0.16), 0.40, 0.0, 0.38)
    MATS["wood_walnut"] = _bsdf("BRFM_Wood_Walnut", (0.20, 0.12, 0.065), 0.44, 0.0, 0.34)
    MATS["safety_red"] = _bsdf("BRFM_HoseReel_Red", (0.68, 0.055, 0.045), 0.32, 0.14, 0.48)
    MATS["safety_yellow"] = _bsdf("BRFM_Hoist_Yellow", (0.90, 0.66, 0.025), 0.34, 0.12, 0.46)
    MATS["strap_orange"] = _bsdf("BRFM_TiltTable_OrangeStrap", (0.86, 0.24, 0.035), 0.56, 0.0, 0.28)
    MATS["locker_blue"] = _bsdf("BRFM_Cabinet_SlateBlue", (0.14, 0.24, 0.36), 0.40, 0.28, 0.44)
    MATS["pipe_green"] = _bsdf("BRFM_O2_Green", (0.08, 0.38, 0.20), 0.38, 0.22, 0.44)
    MATS["hdpe_white"] = _bsdf("BRFM_HDPE_White", (0.86, 0.87, 0.85), 0.34, 0.0, 0.42)
    MATS["porcelain"] = _bsdf("BRFM_Porcelain", (0.92, 0.92, 0.91), 0.14, 0.0, 0.66)
    MATS["mirror"] = _bsdf("BRFM_Mirror", (0.88, 0.90, 0.92), 0.02, 0.98, 0.95)
    MATS["chair_charcoal"] = _bsdf("BRFM_Chair_Charcoal", (0.13, 0.14, 0.16), 0.56, 0.0, 0.26)
    MATS["chair_blue"] = _bsdf("BRFM_Lounge_Blue", (0.16, 0.26, 0.38), 0.72, 0.0, 0.18)
    MATS["heater_beige"] = _bsdf("BRFM_UnitHeater_Beige", (0.66, 0.63, 0.56), 0.46, 0.30, 0.40)
    MATS["bedding"] = _bsdf("BRFM_Bedding_Shavings", (0.68, 0.56, 0.34), 0.88, 0.0, 0.10)
    MATS["hay_gold"] = _bsdf("BRFM_Hay_Bale", (0.58, 0.46, 0.16), 0.90, 0.0, 0.10)
    MATS["pad_recovery"] = _bsdf("BRFM_Recovery_BluePad", (0.14, 0.28, 0.42), 0.66, 0.0, 0.22)
    MATS["book_gold"] = _bsdf("BRFM_Book_Gold", (0.62, 0.48, 0.16), 0.68, 0.0, 0.22)
    MATS["book_navy"] = _bsdf("BRFM_Book_Navy", (0.08, 0.16, 0.32), 0.68, 0.0, 0.22)
    MATS["book_burg"] = _bsdf("BRFM_Book_Burgundy", (0.36, 0.08, 0.09), 0.68, 0.0, 0.22)
    MATS["duct_insul"] = _bsdf("BRFM_Roof_AHU_Silver", (0.68, 0.70, 0.72), 0.34, 0.76, 0.58)
    MATS["nema_gray"] = _bsdf("BRFM_NEMA_Gray", (0.34, 0.37, 0.40), 0.44, 0.42, 0.44)

    # Luminaires
    MATS["led_white"] = _mat_emit("BRFM_LED_Saucer", (0.98, 0.99, 1.00), strength=6.0)
    MATS["led_warm"] = _mat_emit("BRFM_LED_Warm", (1.00, 0.88, 0.68), strength=4.5)
    MATS["led_exam"] = _mat_emit("BRFM_LED_Surgical", (0.96, 0.99, 1.00), strength=8.0)

    # 18 Packed Signage, Display & Architectural Surface Textures (plus tile_roof above = 19 total packed images!)
    MATS["tex_plaque"] = _mat_image("BRFM_Tex_PlaqueExt", "BRFM_Plaque_Ext_Tex.png", rough=0.30, emit=0.14)
    MATS["tex_ent_d"] = _mat_image("BRFM_Tex_EntranceD", "BRFM_EntranceD_Tex.png", rough=0.28, emit=0.18)
    MATS["tex_exit_bay"] = _mat_image("BRFM_Tex_ExitBay", "BRFM_ExitBay_Tex.png", rough=0.28, emit=0.18)
    MATS["tex_lobby_title"] = _mat_image("BRFM_Tex_LobbyTitle", "BRFM_Lobby_Title_Tex.png", rough=0.68, bump=0.14)
    MATS["tex_limestone_wall"] = _mat_image("BRFM_Tex_LimestoneWall", "BRFM_Limestone_Wall_Tex.png", rough=0.70, repeat=True, bump=0.14)
    MATS["tex_barnwood"] = _mat_image("BRFM_Tex_Barnwood", "BRFM_Barnwood_Tex.png", rough=0.58, repeat=True, bump=0.18)
    MATS["tex_rm187"] = _mat_image("BRFM_Tex_Room187", "BRFM_Room187_Plaque_Tex.png", rough=0.30)
    MATS["tex_suite"] = _mat_image("BRFM_Tex_SuitePlaque", "BRFM_Suite_Plaque_Tex.png", rough=0.30)
    MATS["tex_dir"] = _mat_image("BRFM_Tex_Directory", "BRFM_Directory_Tex.png", rough=0.28, emit=0.12)
    MATS["tex_bio"] = _mat_image("BRFM_Tex_Biosecurity", "BRFM_Biosecurity_Sign_Tex.png", rough=0.34)
    MATS["tex_rad_tv"] = _mat_image("BRFM_Tex_RadiologyTV", "BRFM_Radiology_TV_Tex.png", rough=0.16, emit=1.9)
    MATS["tex_ecg"] = _mat_image("BRFM_Tex_ECGMonitor", "BRFM_ECG_Monitor_Tex.png", rough=0.18, emit=1.8)
    MATS["tex_screen"] = _mat_image("BRFM_Tex_ReceptionScreen", "BRFM_Reception_Screen_Tex.png", rough=0.18, emit=1.6)
    MATS["tex_wb"] = _mat_image("BRFM_Tex_Whiteboard", "BRFM_Whiteboard_Tex.png", rough=0.24)
    MATS["tex_poster"] = _mat_image("BRFM_Tex_VetMedPoster", "BRFM_VetMed_Poster_Tex.png", rough=0.30)
    MATS["tex_exit"] = _mat_image("BRFM_Tex_ExitSign", "BRFM_Exit_Sign_Tex.png", rough=0.22, emit=2.6)
    MATS["tex_hoist_sign"] = _mat_image("BRFM_Tex_HoistSign", "BRFM_Safety_Hoist_Tex.png", rough=0.34)
    MATS["tex_rug"] = _mat_image("BRFM_Tex_OfficeRug", "BRFM_Office_Rug_Tex.png", rough=0.88)


class MeshGroup:
    """Fast smooth-preserving BMesh accumulator strictly in LOCAL GIS asset space."""
    def __init__(self):
        self.bms = {}

    def _get(self, obj_name, mat_key):
        k = (obj_name, mat_key)
        bm = self.bms.get(k)
        if bm is None:
            bm = bmesh.new()
            bm.loops.layers.uv.verify()
            self.bms[k] = bm
        return bm

    def box(self, obj, mat, u0, u1, v0, v1, z0, z1, smooth=False, uv_box_scale=0.0):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._get(obj, mat)
        uv_l = bm.loops.layers.uv.verify()
        pts = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        local_uvs = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
                     (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        for idx, ax in [((0, 3, 2, 1), 'z'), ((4, 5, 6, 7), 'z'),
                        ((0, 1, 5, 4), 'y'), ((2, 3, 7, 6), 'y'),
                        ((1, 2, 6, 5), 'x'), ((3, 0, 4, 7), 'x')]:
            f = bm.faces.new([vs[i] for i in idx])
            f.smooth = smooth
            if uv_box_scale > 0.0:
                for lp, vi in zip(f.loops, idx):
                    lu, lv, lz = local_uvs[vi]
                    if ax == 'z':
                        lp[uv_l].uv = (lu * uv_box_scale, lv * uv_box_scale)
                    elif ax == 'y':
                        lp[uv_l].uv = (lu * uv_box_scale, lz * uv_box_scale)
                    else:
                        lp[uv_l].uv = (lv * uv_box_scale, lz * uv_box_scale)

    def box_rot(self, obj, mat, uc, vc, z0, z1, ang_deg, du0, du1, dv0, dv1, smooth=False):
        bm = self._get(obj, mat)
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        corners = [(du0, dv0), (du1, dv0), (du1, dv1), (du0, dv1)]
        pts = [W(uc + du * ca - dv * sa, vc + du * sa + dv * ca, z) for z in (z0, z1) for du, dv in corners]
        vs = [bm.verts.new(p) for p in pts]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = bm.faces.new([vs[i] for i in idx])
            f.smooth = smooth

    def prism_z(self, obj, mat, poly_uv, z0, z1):
        bm = self._get(obj, mat)
        n = len(poly_uv)
        vb = [bm.verts.new(W(u, v, z0)) for u, v in poly_uv]
        vt = [bm.verts.new(W(u, v, z1)) for u, v in poly_uv]
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([vb[i], vb[j], vt[j], vt[i]])

    def quad_3d(self, obj, mat, pts8, smooth=False, uv_scale=0.0):
        bm = self._get(obj, mat)
        uv_l = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(W(*p)) for p in pts8]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = bm.faces.new([vs[i] for i in idx])
            f.smooth = smooth
            if uv_scale > 0.0:
                for lp, vi in zip(f.loops, idx):
                    u, v, z = pts8[vi]
                    lp[uv_l].uv = ((u + v) * uv_scale, z * uv_scale)

    def quad_uv(self, obj, mat, p0, p1, p2, p3, uv0=(0, 0), uv1=(1, 0), uv2=(1, 1), uv3=(0, 1)):
        bm = self._get(obj, mat)
        uv_l = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for lp, uv in zip(f.loops, (uv0, uv1, uv2, uv3)):
            lp[uv_l].uv = uv

    def quad_glass_outward(self, obj, mat, p0, p1, p2, p3):
        bm = self._get(obj, mat)
        vs = [bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        bm.faces.new(vs)

    def cyl(self, obj, mat, uc, vc, z0, z1, r, segs=14, r_top=None):
        rt = r if r_top is None else r_top
        bm = self._get(obj, mat)
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(bm.verts.new(W(uc + r * ca, vc + r * sa, z0)))
            vt.append(bm.verts.new(W(uc + rt * ca, vc + rt * sa, z1)))
        f0 = bm.faces.new(list(reversed(vb))); f0.smooth = False
        f1 = bm.faces.new(vt); f1.smooth = False
        for i in range(segs):
            j = (i + 1) % segs
            fs = bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.smooth = True

    def oval_cyl(self, obj, mat, uc, vc, z0, z1, ru, rv, segs=16, ru_top=None, rv_top=None, ang_deg=0.0):
        rut = ru if ru_top is None else ru_top
        rvt = rv if rv_top is None else rv_top
        ar = math.radians(ang_deg)
        ca0, sa0 = math.cos(ar), math.sin(ar)
        bm = self._get(obj, mat)
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            x0, y0 = ru * math.cos(a), rv * math.sin(a)
            x1, y1 = rut * math.cos(a), rvt * math.sin(a)
            vb.append(bm.verts.new(W(uc + x0 * ca0 - y0 * sa0, vc + x0 * sa0 + y0 * ca0, z0)))
            vt.append(bm.verts.new(W(uc + x1 * ca0 - y1 * sa0, vc + x1 * sa0 + y1 * ca0, z1)))
        bm.faces.new(list(reversed(vb))).smooth = False
        bm.faces.new(vt).smooth = False
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new([vb[i], vb[j], vt[j], vt[i]]).smooth = True

    def pipe(self, obj, mat, p0_uvz, p1_uvz, r0, r1=None, segs=10):
        r1 = r0 if r1 is None else r1
        a, b = W(*p0_uvz), W(*p1_uvz)
        vec = b - a
        L = vec.length
        if L < 1e-5:
            return
        z_ax = vec / L
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = z_ax.cross(up).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        bm = self._get(obj, mat)
        va, vb = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            d = x_ax * math.cos(ang) + y_ax * math.sin(ang)
            va.append(bm.verts.new(a + d * r0))
            vb.append(bm.verts.new(b + d * r1))
        bm.faces.new(list(reversed(va))).smooth = False
        bm.faces.new(vb).smooth = False
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new([va[i], va[j], vb[j], vb[i]]).smooth = True

    def cushion_box(self, obj, mat, u0, u1, v0, v1, z0, z1, bevel=0.05):
        bm = self._get(obj, mat)
        b = min(bevel, 0.35 * (u1 - u0), 0.35 * (v1 - v0), 0.35 * (z1 - z0))
        rings = [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]
        rverts = []
        for zr, ins in rings:
            rverts.append([
                bm.verts.new(W(u0 + ins, v0 + ins, zr)), bm.verts.new(W(u1 - ins, v0 + ins, zr)),
                bm.verts.new(W(u1 - ins, v1 - ins, zr)), bm.verts.new(W(u0 + ins, v1 - ins, zr)),
            ])
        bm.faces.new(list(reversed(rverts[0]))).smooth = True
        bm.faces.new(rverts[-1]).smooth = True
        for ri in range(len(rverts) - 1):
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new([rverts[ri][k], rverts[ri][kn], rverts[ri + 1][kn], rverts[ri + 1][k]]).smooth = True

    def organic_shrub(self, obj, uc, vc, z0, scale=1.0, seed=1):
        """Multi-frond branching organic evergreen shrub (ZERO boxy hedges, ZERO icosphere meatballs!)."""
        rng = random.Random(seed)
        fmats = ["foliage", "foliage_olive", "foliage_sage"]
        for k in range(18):
            az = (k / 18.0) * 2.0 * math.pi + rng.uniform(-0.18, 0.18)
            tier = k % 3
            el = 0.25 + tier * 0.32 + rng.uniform(-0.08, 0.08)
            length = (0.42 - tier * 0.06) * scale * rng.uniform(0.85, 1.15)
            w_l = 0.11 * scale * rng.uniform(0.85, 1.15)
            mk = fmats[(k + seed) % 3]
            bm = self._get(obj, mk)
            ca, sa = math.cos(az), math.sin(az)
            p_base = W(uc + 0.03 * ca, vc + 0.03 * sa, z0 + 0.04 + tier * 0.09 * scale)
            p_mid = W(uc + length * 0.55 * ca, vc + length * 0.55 * sa, z0 + 0.06 + (tier * 0.10 + length * math.sin(el) * 0.72) * scale)
            p_tip = W(uc + length * ca, vc + length * sa, z0 + 0.04 + (tier * 0.09 + length * math.sin(el) * 0.85) * scale)
            side = Vector((-sa * COS_T - ca * SIN_T, -sa * SIN_T + ca * COS_T, 0.0)).normalized()
            v0 = bm.verts.new(p_base)
            v1 = bm.verts.new(p_mid + side * w_l)
            v2 = bm.verts.new(p_tip)
            v3 = bm.verts.new(p_mid - side * w_l)
            f = bm.faces.new([v0, v1, v2, v3])
            f.smooth = True

    def organic_tree(self, obj, uc, vc, z0, height=3.2, seed=7):
        """Refined multi-branch ornamental deciduous landscape tree w/ fine leafy canopy (pvm_int_drive_through_unloading_02.jpg!)."""
        self.cyl(obj, "bark", uc, vc, z0, z0 + height * 0.42, 0.068, segs=12, r_top=0.044)
        self.cyl(obj, "bark", uc, vc, z0 + height * 0.42, z0 + height * 0.78, 0.043, segs=10, r_top=0.016)
        rng = random.Random(seed)
        fmats = ["foliage", "foliage_olive", "foliage_sage"]
        # 12 ascending limbs + secondary fine twigs
        twig_tips = []
        for b in range(12):
            az = b * (2.0 * math.pi / 12.0) + rng.uniform(-0.18, 0.18)
            h_f = 0.34 + 0.38 * (b / 12.0)
            z_b = z0 + height * h_f
            r_b = (0.58 - 0.22 * (b / 12.0)) * (height / 3.2)
            px1, py1, pz1 = uc + r_b * math.cos(az), vc + r_b * math.sin(az), z_b + 0.52
            self.pipe(obj, "bark", (uc, vc, z_b), (px1, py1, pz1), 0.018, 0.007, segs=6)
            twig_tips.append((px1, py1, pz1))
            for sgn in (-1, 1):
                az2 = az + sgn * 0.42
                px2 = px1 + 0.26 * math.cos(az2)
                py2 = py1 + 0.26 * math.sin(az2)
                pz2 = pz1 + 0.24
                self.pipe(obj, "bark", (px1, py1, pz1), (px2, py2, pz2), 0.007, 0.004, segs=5)
                twig_tips.append((px2, py2, pz2))
        # 420 fine, delicate organic leaves clustered densely in a tapered conical-ovoid ornamental crown!
        for k in range(420):
            h_f = k / 420.0
            z_l = z0 + height * (0.33 + 0.67 * h_f) + rng.uniform(-0.08, 0.08)
            profile = (math.sin(max(0.04, min(0.98, h_f)) * math.pi) ** 0.78) * (1.0 - 0.28 * h_f)
            rad_max = 0.78 * (height / 3.2) * profile + 0.06
            az = k * 2.39996 + rng.uniform(-0.45, 0.45)
            rr = rad_max * (rng.uniform(0.18, 1.0) ** 0.65)
            ca, sa = math.cos(az), math.sin(az)
            bm = self._get(obj, fmats[(k + seed) % 3])
            pitch = rng.uniform(-0.10, 0.14)
            leaf_l = rng.uniform(0.12, 0.19)
            leaf_w = rng.uniform(0.058, 0.092)
            p0 = W(uc + rr * ca, vc + rr * sa, z_l)
            p1 = W(uc + (rr + leaf_l * 0.50) * ca, vc + (rr + leaf_l * 0.50) * sa, z_l + pitch)
            p2 = W(uc + (rr + leaf_l) * ca, vc + (rr + leaf_l) * sa, z_l + pitch * 1.3)
            side = Vector((-sa * COS_T - ca * SIN_T, -sa * SIN_T + ca * COS_T, rng.uniform(-0.45, 0.45))).normalized()
            vs = [bm.verts.new(p0), bm.verts.new(p1 + side * leaf_w), bm.verts.new(p2), bm.verts.new(p1 - side * leaf_w)]
            bm.faces.new(vs).smooth = True

    def build_objects(self, col, root):
        by_obj = {}
        for (oname, mkey), bm in self.bms.items():
            by_obj.setdefault(oname, []).append((mkey, bm))
        created = 0
        for oname, parts in sorted(by_obj.items()):
            me = bpy.data.meshes.new(oname + "_Mesh")
            bm_all = bmesh.new()
            uv_dst = bm_all.loops.layers.uv.verify()
            for mi, (mkey, bm_src) in enumerate(parts):
                me.materials.append(MATS[mkey])
                uv_src = bm_src.loops.layers.uv.verify()
                vmap = {v: bm_all.verts.new(v.co) for v in bm_src.verts}
                for f in bm_src.faces:
                    try:
                        nf = bm_all.faces.new([vmap[v] for v in f.verts])
                        nf.material_index = mi
                        nf.smooth = f.smooth
                        for ls, ld in zip(f.loops, nf.loops):
                            ld[uv_dst].uv = ls[uv_src].uv
                    except ValueError:
                        pass
                bm_src.free()
            bm_all.normal_update()
            bm_all.to_mesh(me)
            bm_all.free()
            ob = bpy.data.objects.new(oname, me)
            ob.parent = root
            col.objects.link(ob)
            created += 1
        return created
