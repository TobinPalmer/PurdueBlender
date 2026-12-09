"""
Core geometry constants, exact Purdue GIS FID 1202 master-aligned local transform, PBR shaders,
19 packed RGBA textures, and zero-SAT BMesh accumulator for
Rank 179: Kozuch Football Performance Complex (`massing_purdue_football_performance_complex_f106c29`).
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

ASSET_ID = "massing_purdue_football_performance_complex_f106c29"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
TEX_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/textures")

# Exact manifest placement metadata (master marker at [-266.617178, 982.336821]; GIS centroid shifted +5.572502 in local X!)
PLACEMENT_ORIGIN_XY = [-266.617178, 982.336821]
SHIFT_X = 5.572502
THETA = 0.046834  # +2.6834 deg exact orthogonal orientation matching Purdue GIS FID 1202!
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Exact 22-vertex orthogonal UV footprint constants (verified to <= 10 cm of Purdue GIS FID 1202!)
U_W = -82.80        # West Blake Lobby Entrance curtain wall (facing Ross-Ade Stadium)
U_MOLL_W = -28.73   # West step where Mollenkopf Athletic Center adjoins South side
U_TOW_W = -1.34     # North stair/core tower projection West edge
U_MOLL_E = 5.65     # East step of Mollenkopf North recess
U_TOW_E = 23.40     # North stair/core tower projection East edge
U_EAST_W = 32.14    # West edge of massive East Training Wing
U_REC1_W = 50.41    # East Wing South architectural recess 1 West edge
U_REC1_E = 58.74    # East Wing South architectural recess 1 East edge
U_REC2_W = 74.33    # East Wing South architectural recess 2 West edge
U_EAST_ST = 78.80   # East Wing SE setback edge
U_E = 83.60         # East John R. Wooden Drive outer wall

V_S_EAST = -28.80   # South wall of East Training Wing (overlooking sunken turf sprint lane)
V_S_REC = -26.05    # South architectural recess wall of East Wing
V_E_STEP = -5.99    # SE step return edge
V_S_MAIN = -5.30    # South wall of West Bar & Center Link (adjoining Mollenkopf)
V_S_MOLL = 2.97     # Mollenkopf North indent wall
V_N_MAIN = 21.90    # Long 166 m North facade overlooking outdoor turf practice fields!
V_N_TOW = 26.23     # North tower bump-out facade

# Calibrated 3-story architectural elevations (matching Populous photos & manifest Z = [0.0, 14.55]!)
Z_L1 = 0.25         # Level 1 finished floor (Blake Lobby, Hydrotherapy, Locker Room, Weight Room)
Z_L1_CEIL = 4.35    # Level 1 ceiling soffit (4.10 m clear height!)
Z_L2 = 4.65         # Level 2 finished floor (Team Auditorium, Player Lounge, Position Rooms, Recruiting Balcony)
Z_L2_CEIL = 8.45    # Level 2 ceiling soffit (3.80 m clear height; Weight Room soars double-height to 8.45 m!)
Z_L3 = 8.75         # Level 3 finished floor (Head Coach Suite, Recruiting War Room, Coaches Offices, Video Suite)
Z_L3_CEIL = 11.75   # Level 3 ceiling soffit
Z_ROOF_DECK = 12.10 # Main white TPO roof deck
Z_FASCIA_BOT = 11.75
Z_FASCIA_VALLEY = 13.15  # Inflected aerospace fascia V-crease height at u = -46
Z_FASCIA_EAST = 13.90    # Gently rising East wing aerospace fascia peak
Z_PROW_TOP = 14.55       # Iconic NW Motion P aerospace prow apex (exact manifest max Z!)

MATS = {}


def W(u, v, z):
    """Map rotated orthogonal building coords (u, v, z) into exact master-aligned LOCAL asset coords (x, y, z)."""
    return Vector((SHIFT_X + u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def fascia_top_z(u):
    """Exact Populous V-inflected aerospace roofline height along East-West axis u!"""
    if u <= -46.0:
        t = min(1.0, max(0.0, (-46.0 - u) / 43.2))
        return Z_FASCIA_VALLEY + t * (Z_PROW_TOP - Z_FASCIA_VALLEY)
    t = min(1.0, max(0.0, (u + 46.0) / 130.0))
    return Z_FASCIA_VALLEY + t * (Z_FASCIA_EAST - Z_FASCIA_VALLEY)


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


def _add_noise_bump(m, scale=28.0, strength=0.10, c2=None, dist=0.005):
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.60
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


def _mat_panel_grid(name, base, seam, rough=0.30, metal=0.68, scale=0.62, bw=1.8, rh=0.95):
    """Architectural composite aluminum panel cladding with crisp reveal joint grid."""
    m = _bsdf(name, base, rough, metal, 0.58)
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
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Mortar Smooth"].default_value = 0.08
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.94, base[1] * 0.94, base[2] * 0.94, 1.0)
    brk.inputs["Mortar"].default_value = (*seam, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_floor(name, base, mortar, scale=1.2, bw=1.1, rh=0.55, rough=0.32):
    m = _bsdf(name, base, rough, 0.0, 0.44)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.90, base[1] * 0.90, base[2] * 0.90, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.10
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_glass_arch(name, tint_out=(0.18, 0.28, 0.36), tint_in=(0.92, 0.95, 0.98), reflect_out=0.44, rough=0.02):
    """Single-sheet architectural glazing w/ Backfacing Fresnel outside, crystal-clear inside & Is Shadow Ray bypass."""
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
    lw.inputs["Blend"].default_value = 0.24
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
    """Translucent acid-etched privacy glass for exterior restroom windows."""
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
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.90, 0.94, 0.96, 1.0)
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


def _mat_pool_water(name):
    """Shimmering turquoise-blue hydrotherapy plunge pool water with gentle surface ripples."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (0.04, 0.44, 0.68, 0.65)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.28, 0.76, 0.94, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.78, 0.94, 1.00, 1.0)
    gl.inputs["Roughness"].default_value = 0.06
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], gl.inputs["Normal"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.28
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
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


def _mat_image(name, filename, rough=0.34, emit=0.0, repeat=False, bump=0.0, use_alpha=False):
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
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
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
    # Populous Aerospace Exterior Palette (matched to frp_kfpc_entrance_photo.jpg & populous_01..06!)
    MATS["champagne"] = _mat_panel_grid("KFPC_Champagne_Metal", (0.56, 0.50, 0.36), (0.14, 0.13, 0.10), rough=0.28, metal=0.68, scale=0.45, bw=2.2, rh=1.15)
    MATS["champagne_soffit"] = _mat_panel_grid("KFPC_Champagne_Soffit", (0.46, 0.40, 0.26), (0.12, 0.10, 0.07), rough=0.34, metal=0.62, scale=0.45, bw=2.2, rh=1.15)
    MATS["charcoal"] = _mat_panel_grid("KFPC_Charcoal_Metal", (0.045, 0.048, 0.055), (0.012, 0.014, 0.016), rough=0.34, metal=0.64, scale=0.55, bw=2.0, rh=1.0)
    MATS["mullion_silver"] = _bsdf("KFPC_Mullion_SilverAnodized", (0.62, 0.64, 0.66), 0.24, 0.88, 0.72)
    MATS["stainless_saf"] = _bsdf("KFPC_SAF_BrushedStainless", (0.58, 0.60, 0.62), 0.20, 0.95, 0.80)
    _add_noise_bump(MATS["stainless_saf"], 90.0, 0.04, (0.50, 0.52, 0.55), dist=0.003)
    MATS["chrome"] = _bsdf("KFPC_Chrome", (0.85, 0.87, 0.89), 0.10, 0.96, 0.84)
    MATS["steel_black"] = _bsdf("KFPC_Steel_MatteBlack", (0.028, 0.030, 0.035), 0.38, 0.72, 0.52)
    MATS["gold_purdue"] = _bsdf("KFPC_Purdue_OldGold", (0.68, 0.54, 0.24), 0.24, 0.88, 0.76)
    MATS["roof_tpo"] = _bsdf("KFPC_Roof_WhiteTPO", (0.76, 0.77, 0.76), 0.72, 0.0, 0.22)
    _add_noise_bump(MATS["roof_tpo"], 14.0, 0.08, (0.68, 0.69, 0.69))
    MATS["concrete"] = _mat_tile_floor("KFPC_Concrete_Site", (0.46, 0.45, 0.43), (0.30, 0.29, 0.28), scale=0.45, bw=2.0, rh=2.0, rough=0.80)
    MATS["asphalt"] = _bsdf("KFPC_Asphalt", (0.11, 0.115, 0.12), 0.88, 0.0, 0.18)
    _add_noise_bump(MATS["asphalt"], 40.0, 0.16, (0.075, 0.08, 0.085))
    MATS["turf_ext"] = _bsdf("KFPC_Turf_Green", (0.065, 0.22, 0.068), 0.86, 0.0, 0.10)
    _add_noise_bump(MATS["turf_ext"], 58.0, 0.20, (0.042, 0.16, 0.045))
    MATS["mulch"] = _bsdf("KFPC_Mulch", (0.045, 0.028, 0.016), 0.94, 0.0, 0.06)
    MATS["bark"] = _bsdf("KFPC_Bark", (0.11, 0.078, 0.050), 0.88, 0.0, 0.08)
    MATS["foliage"] = _bsdf("KFPC_Foliage_Forest", (0.018, 0.048, 0.014), 0.80, 0.0, 0.08)
    MATS["foliage_olive"] = _bsdf("KFPC_Foliage_Olive", (0.032, 0.068, 0.018), 0.78, 0.0, 0.10)
    MATS["foliage_sage"] = _bsdf("KFPC_Foliage_Sage", (0.048, 0.088, 0.028), 0.76, 0.0, 0.10)
    MATS["grass_gold"] = _bsdf("KFPC_OrnamentalGrass_Gold", (0.34, 0.26, 0.12), 0.84, 0.0, 0.10)
    MATS["grass_tan"] = _bsdf("KFPC_OrnamentalGrass_Tan", (0.46, 0.37, 0.20), 0.82, 0.0, 0.10)

    # Glazing & Water
    MATS["glass_ext"] = _mat_glass_arch("KFPC_Glass_Exterior", (0.20, 0.30, 0.38), (0.92, 0.95, 0.98), reflect_out=0.44, rough=0.02)
    MATS["glass_frosted"] = _mat_glass_frosted("KFPC_Glass_FrostedPrivacy", (0.86, 0.90, 0.92), rough=0.38)
    MATS["glass_clear"] = _mat_glass_arch("KFPC_Glass_ClearInterior", (0.88, 0.93, 0.96), (0.92, 0.95, 0.98), reflect_out=0.06, rough=0.015)
    MATS["pool_water"] = _mat_pool_water("KFPC_Pool_Water")
    MATS["pool_mosaic"] = _mat_tile_floor("KFPC_Pool_MosaicBlue", (0.04, 0.34, 0.62), (0.02, 0.20, 0.42), scale=6.5, bw=0.28, rh=0.28, rough=0.22)

    # Interior Finishes
    MATS["floor_lobby"] = _mat_tile_floor("KFPC_Floor_TerrazzoDark", (0.14, 0.15, 0.16), (0.08, 0.085, 0.09), scale=0.85, bw=1.2, rh=1.2, rough=0.26)
    MATS["floor_slate"] = _mat_tile_floor("KFPC_Floor_HydroSlate", (0.065, 0.070, 0.078), (0.030, 0.032, 0.036), scale=1.4, bw=1.2, rh=0.55, rough=0.34)
    MATS["floor_gym"] = _bsdf("KFPC_Floor_GymRubber", (0.048, 0.050, 0.054), 0.72, 0.0, 0.22)
    _add_noise_bump(MATS["floor_gym"], 85.0, 0.10, (0.034, 0.036, 0.040), dist=0.004)
    MATS["floor_carpet"] = _bsdf("KFPC_Floor_CarpetCharcoal", (0.085, 0.090, 0.098), 0.88, 0.0, 0.12)
    _add_noise_bump(MATS["floor_carpet"], 65.0, 0.12, (0.065, 0.068, 0.074), dist=0.004)
    MATS["floor_oak"] = _mat_tile_floor("KFPC_Floor_WarmOak", (0.42, 0.28, 0.14), (0.24, 0.16, 0.08), scale=1.8, bw=1.4, rh=0.22, rough=0.38)
    MATS["tile_bath"] = _mat_panel_grid("KFPC_Tile_Restroom", (0.64, 0.66, 0.66), (0.34, 0.36, 0.38), rough=0.34, metal=0.0, scale=3.2, bw=0.45, rh=0.26)
    MATS["wall_dark"] = _mat_panel_grid("KFPC_Wall_ArchDark", (0.042, 0.045, 0.052), (0.015, 0.016, 0.018), rough=0.48, metal=0.18, scale=0.8, bw=1.6, rh=1.0)
    MATS["wall_light"] = _bsdf("KFPC_Wall_GypsumLight", (0.76, 0.75, 0.72), 0.74, 0.0, 0.18)
    MATS["ceil_grid"] = _mat_tile_floor("KFPC_Ceil_AcousticGrid", (0.82, 0.82, 0.80), (0.45, 0.45, 0.44), scale=0.95, bw=1.2, rh=0.60, rough=0.76)
    MATS["ceil_dark"] = _bsdf("KFPC_Ceil_ExposedDark", (0.075, 0.078, 0.085), 0.68, 0.20, 0.24)
    MATS["base_cove"] = _bsdf("KFPC_Base_Black", (0.035, 0.038, 0.042), 0.42, 0.12, 0.36)

    # Furnishings & Athletic Equipment
    MATS["wood_walnut"] = _bsdf("KFPC_Wood_DarkWalnut", (0.14, 0.082, 0.042), 0.36, 0.0, 0.40)
    MATS["wood_oak"] = _bsdf("KFPC_Wood_NaturalOak", (0.46, 0.31, 0.16), 0.38, 0.0, 0.38)
    MATS["fabric_cream"] = _bsdf("KFPC_Fabric_Cream", (0.72, 0.69, 0.62), 0.78, 0.0, 0.16)
    MATS["fabric_charcoal"] = _bsdf("KFPC_Fabric_Charcoal", (0.068, 0.072, 0.080), 0.74, 0.0, 0.18)
    MATS["leather_black"] = _bsdf("KFPC_Leather_Black", (0.036, 0.038, 0.042), 0.38, 0.0, 0.44)
    MATS["counter_quartz"] = _bsdf("KFPC_Counter_Quartz", (0.76, 0.75, 0.72), 0.18, 0.0, 0.62)
    MATS["counter_dark"] = _bsdf("KFPC_Counter_DarkSlate", (0.09, 0.095, 0.105), 0.22, 0.0, 0.56)
    MATS["porcelain"] = _bsdf("KFPC_Porcelain", (0.92, 0.92, 0.91), 0.14, 0.0, 0.66)
    MATS["mirror"] = _bsdf("KFPC_Mirror", (0.88, 0.90, 0.92), 0.02, 0.98, 0.95)
    MATS["felt_green"] = _bsdf("KFPC_Billiard_Green", (0.04, 0.26, 0.11), 0.84, 0.0, 0.10)
    MATS["safety_red"] = _bsdf("KFPC_Safety_Red", (0.68, 0.055, 0.045), 0.32, 0.12, 0.48)
    MATS["hdpe_white"] = _bsdf("KFPC_White_Trim", (0.86, 0.87, 0.85), 0.32, 0.0, 0.42)
    MATS["book_gold"] = _bsdf("KFPC_Book_Gold", (0.62, 0.48, 0.16), 0.64, 0.0, 0.22)
    MATS["book_navy"] = _bsdf("KFPC_Book_Navy", (0.08, 0.14, 0.28), 0.64, 0.0, 0.22)
    MATS["book_burg"] = _bsdf("KFPC_Book_Burgundy", (0.36, 0.08, 0.09), 0.64, 0.0, 0.22)

    # Luminaires
    MATS["led_white"] = _mat_emit("KFPC_LED_White", (0.98, 0.99, 1.00), strength=6.5)
    MATS["led_gold"] = _mat_emit("KFPC_LED_WarmGold", (1.00, 0.86, 0.56), strength=5.0)

    # All 19 Packed TrueType RGBA Signage, Display & Architectural Textures!
    MATS["tex_motion_p_ext"] = _mat_image("KFPC_Tex_MotionP_Ext", "KFPC_MotionP_Ext_Tex.png", rough=0.28, emit=0.0, use_alpha=True)
    MATS["tex_1228"] = _mat_image("KFPC_Tex_1228", "KFPC_1228_Sign_Tex.png", rough=0.28, emit=0.0, use_alpha=True)
    MATS["tex_ent_name"] = _mat_image("KFPC_Tex_EntranceName", "KFPC_Entrance_Name_Tex.png", rough=0.28, emit=0.0, use_alpha=True)
    MATS["tex_blake_hdr"] = _mat_image("KFPC_Tex_BlakeHeader", "KFPC_Blake_Header_Tex.png", rough=0.36, emit=0.35)
    MATS["tex_sched_led"] = _mat_image("KFPC_Tex_ScheduleLED", "KFPC_Schedule_LED_Tex.png", rough=0.16, emit=1.6)
    MATS["tex_cradle_qb"] = _mat_image("KFPC_Tex_CradleQBs", "KFPC_Cradle_QBs_Tex.png", rough=0.28, emit=0.45)
    MATS["tex_history"] = _mat_image("KFPC_Tex_History", "KFPC_History_Tradition_Tex.png", rough=0.28, emit=0.45)
    MATS["tex_hydro_purdue"] = _mat_image("KFPC_Tex_HydroPurdue", "KFPC_Hydro_Purdue_Tex.png", rough=0.28, emit=1.1)
    MATS["tex_hydro_fb"] = _mat_image("KFPC_Tex_HydroFootball", "KFPC_Hydro_Football_Tex.png", rough=0.28, emit=1.1)
    MATS["tex_hydro_p"] = _mat_image("KFPC_Tex_HydroMotionP", "KFPC_Hydro_MotionP_Tex.png", rough=0.36, emit=0.30, bump=0.26)
    MATS["tex_wt_banner"] = _mat_image("KFPC_Tex_WeightBanner", "KFPC_WeightRoom_Banner_Tex.png", rough=0.30, emit=0.40)
    MATS["tex_turf_lane"] = _mat_image("KFPC_Tex_TurfLane", "KFPC_Turf_Lane_Tex.png", rough=0.84, bump=0.12)
    MATS["tex_locker_hdr"] = _mat_image("KFPC_Tex_LockerHeader", "KFPC_Locker_Header_Tex.png", rough=0.26, emit=0.65)
    MATS["tex_aud_screen"] = _mat_image("KFPC_Tex_AudScreen", "KFPC_Auditorium_Screen_Tex.png", rough=0.16, emit=1.7)
    MATS["tex_playbook"] = _mat_image("KFPC_Tex_PlaybookWB", "KFPC_Playbook_Whiteboard_Tex.png", rough=0.24)
    MATS["tex_depthchart"] = _mat_image("KFPC_Tex_DepthChart", "KFPC_DepthChart_Board_Tex.png", rough=0.24, emit=0.40)
    MATS["tex_lobby_rug"] = _mat_image("KFPC_Tex_LobbyRug", "KFPC_Lobby_Rug_Tex.png", rough=0.88)
    MATS["tex_exit"] = _mat_image("KFPC_Tex_ExitSign", "KFPC_Exit_Sign_Tex.png", rough=0.20, emit=2.6)
    MATS["tex_suite"] = _mat_image("KFPC_Tex_SuitePlaque", "KFPC_Suite_Plaque_Tex.png", rough=0.30)


class MeshGroup:
    """Fast smooth-preserving BMesh accumulator strictly in master-aligned LOCAL GIS asset space."""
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

    def box(self, obj, mat, u0, u1, v0, v1, z0, z1, smooth=False):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._get(obj, mat)
        pts = [W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
               W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1)]
        vs = [bm.verts.new(p) for p in pts]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in idx]).smooth = smooth

    def box_rot(self, obj, mat, uc, vc, z0, z1, ang_deg, du0, du1, dv0, dv1, smooth=False):
        bm = self._get(obj, mat)
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        corners = [(du0, dv0), (du1, dv0), (du1, dv1), (du0, dv1)]
        pts = [W(uc + du * ca - dv * sa, vc + du * sa + dv * ca, z) for z in (z0, z1) for du, dv in corners]
        vs = [bm.verts.new(p) for p in pts]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in idx]).smooth = smooth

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

    def quad_3d(self, obj, mat, pts8, smooth=False):
        bm = self._get(obj, mat)
        vs = [bm.verts.new(W(*p)) for p in pts8]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in idx]).smooth = smooth

    def quad_uv(self, obj, mat, p0, p1, p2, p3, uv0=(0, 0), uv1=(1, 0), uv2=(1, 1), uv3=(0, 1)):
        bm = self._get(obj, mat)
        uv_l = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for lp, uv in zip(f.loops, (uv0, uv1, uv2, uv3)):
            lp[uv_l].uv = uv

    def quad_glass_outward(self, obj, mat, p0, p1, p2, p3):
        bm = self._get(obj, mat)
        bm.faces.new([bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)])

    def cyl(self, obj, mat, uc, vc, z0, z1, r, segs=14, r_top=None):
        rt = r if r_top is None else r_top
        bm = self._get(obj, mat)
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(bm.verts.new(W(uc + r * ca, vc + r * sa, z0)))
            vt.append(bm.verts.new(W(uc + rt * ca, vc + rt * sa, z1)))
        bm.faces.new(list(reversed(vb))).smooth = False
        bm.faces.new(vt).smooth = False
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new([vb[i], vb[j], vt[j], vt[i]]).smooth = True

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
        rverts = []
        for zr, ins in [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]:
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

    def ornamental_grass(self, obj, uc, vc, z0, scale=1.0, seed=1):
        """Multi-blade golden prairie grass tuft matching West entry planters in frp_kfpc_entrance_photo.jpg!"""
        rng = random.Random(seed)
        mats = ["grass_gold", "grass_tan", "foliage_sage"]
        for k in range(22):
            az = (k / 22.0) * 2.0 * math.pi + rng.uniform(-0.22, 0.22)
            ca, sa = math.cos(az), math.sin(az)
            h_b = rng.uniform(0.42, 0.78) * scale
            r_out = rng.uniform(0.22, 0.44) * scale
            bm = self._get(obj, mats[(k + seed) % 3])
            p0 = W(uc + 0.03 * ca, vc + 0.03 * sa, z0)
            p1 = W(uc + r_out * 0.55 * ca, vc + r_out * 0.55 * sa, z0 + h_b * 0.75)
            p2 = W(uc + r_out * ca, vc + r_out * sa, z0 + h_b * 0.92)
            side = Vector((-sa * COS_T - ca * SIN_T, -sa * SIN_T + ca * COS_T, 0.0)).normalized() * (0.022 * scale)
            bm.faces.new([bm.verts.new(p0), bm.verts.new(p1 + side), bm.verts.new(p2), bm.verts.new(p1 - side)]).smooth = True

    def organic_tree(self, obj, uc, vc, z0, height=5.8, seed=17):
        """Fine-leaved multi-branch ornamental deciduous tree (420 delicate leaves, zero diamond plates!)."""
        self.cyl(obj, "bark", uc, vc, z0, z0 + height * 0.42, 0.11, segs=12, r_top=0.07)
        self.cyl(obj, "bark", uc, vc, z0 + height * 0.42, z0 + height * 0.78, 0.068, segs=10, r_top=0.024)
        rng = random.Random(seed)
        fmats = ["foliage", "foliage_olive", "foliage_sage"]
        for b in range(12):
            az = b * (2.0 * math.pi / 12.0) + rng.uniform(-0.18, 0.18)
            z_b = z0 + height * (0.34 + 0.36 * (b / 12.0))
            r_b = (1.15 - 0.35 * (b / 12.0)) * (height / 5.8)
            px1, py1, pz1 = uc + r_b * math.cos(az), vc + r_b * math.sin(az), z_b + 0.85
            self.pipe(obj, "bark", (uc, vc, z_b), (px1, py1, pz1), 0.030, 0.012, segs=6)
            for sgn in (-1, 1):
                az2 = az + sgn * 0.44
                self.pipe(obj, "bark", (px1, py1, pz1), (px1 + 0.42 * math.cos(az2), py1 + 0.42 * math.sin(az2), pz1 + 0.38), 0.012, 0.006, segs=5)
        for k in range(420):
            h_f = k / 420.0
            z_l = z0 + height * (0.33 + 0.67 * h_f) + rng.uniform(-0.14, 0.14)
            profile = (math.sin(max(0.04, min(0.98, h_f)) * math.pi) ** 0.74) * (1.0 - 0.20 * h_f)
            rad_max = 1.55 * (height / 5.8) * profile + 0.10
            az = k * 2.39996 + rng.uniform(-0.42, 0.42)
            rr = rad_max * (rng.uniform(0.18, 1.0) ** 0.65)
            ca, sa = math.cos(az), math.sin(az)
            bm = self._get(obj, fmats[(k + seed) % 3])
            pitch = rng.uniform(-0.14, 0.18)
            ll, lw = rng.uniform(0.16, 0.24), rng.uniform(0.075, 0.115)
            p0 = W(uc + rr * ca, vc + rr * sa, z_l)
            p1 = W(uc + (rr + ll * 0.5) * ca, vc + (rr + ll * 0.5) * sa, z_l + pitch)
            p2 = W(uc + (rr + ll) * ca, vc + (rr + ll) * sa, z_l + pitch * 1.3)
            side = Vector((-sa * COS_T - ca * SIN_T, -sa * SIN_T + ca * COS_T, rng.uniform(-0.45, 0.45))).normalized()
            bm.faces.new([bm.verts.new(p0), bm.verts.new(p1 + side * lw), bm.verts.new(p2), bm.verts.new(p1 - side * lw)]).smooth = True

    def curved_arc_shell(self, obj, mat, pts_in_b, pts_out_b, pts_in_t, pts_out_t):
        """Build a single watertight smooth curved upholstered U-shell with zero interior dividing faces (0 SAT!)."""
        bm = self._get(obj, mat)
        n = len(pts_in_b)
        vib = [bm.verts.new(W(*p)) for p in pts_in_b]
        vob = [bm.verts.new(W(*p)) for p in pts_out_b]
        vit = [bm.verts.new(W(*p)) for p in pts_in_t]
        vot = [bm.verts.new(W(*p)) for p in pts_out_t]
        for k in range(n - 1):
            for fvs in [
                (vob[k], vob[k + 1], vot[k + 1], vot[k]),
                (vib[k + 1], vib[k], vit[k], vit[k + 1]),
                (vot[k], vot[k + 1], vit[k + 1], vit[k]),
                (vib[k], vib[k + 1], vob[k + 1], vob[k]),
            ]:
                try:
                    bm.faces.new(fvs).smooth = True
                except ValueError:
                    pass
        for fvs in [(vib[0], vob[0], vot[0], vit[0]), (vob[-1], vib[-1], vit[-1], vot[-1])]:
            try:
                bm.faces.new(fvs).smooth = False
            except ValueError:
                pass

    def sphere(self, obj, mat, uc, vc, zc, r, rx=None, ry=None, rz=None, segs=16, rings=10, ang_deg=0.0):
        """Build a smooth rounded UV ellipsoid/sphere (for authentic gold football helmets & athletic balls!)."""
        bm = self._get(obj, mat)
        rx = rx if rx is not None else r
        ry = ry if ry is not None else r
        rz = rz if rz is not None else r
        ar = math.radians(ang_deg)
        ca, sa = math.cos(ar), math.sin(ar)

        def spt(x, y, z):
            return W(uc + x * ca - y * sa, vc + x * sa + y * ca, zc + z)

        top = bm.verts.new(spt(0.0, 0.0, rz))
        bot = bm.verts.new(spt(0.0, 0.0, -rz))
        grid = []
        for ri in range(1, rings):
            phi = math.pi * (ri / rings)
            sp, cp = math.sin(phi), math.cos(phi)
            ring = []
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                ring.append(bm.verts.new(spt(rx * sp * math.cos(th), ry * sp * math.sin(th), rz * cp)))
            grid.append(ring)
        for si in range(segs):
            sn = (si + 1) % segs
            bm.faces.new([top, grid[0][si], grid[0][sn]]).smooth = True
            bm.faces.new([bot, grid[-1][sn], grid[-1][si]]).smooth = True
        for ri in range(len(grid) - 1):
            for si in range(segs):
                sn = (si + 1) % segs
                bm.faces.new([grid[ri][si], grid[ri + 1][si], grid[ri + 1][sn], grid[ri][sn]]).smooth = True

    def seamless_wall_with_doors(self, obj, mat, axis, coord, a0, a1, z0, z1, openings, half_t=0.07):
        """Single seamless polygon-cut drywall slab with doorway cutouts touching z0 -> ZERO vertical/horizontal wall seams!"""
        bm = self._get(obj, mat)
        prof = [(a0, z0)]
        for da, db, zh in sorted(openings):
            if da > a0 + 0.02 and db < a1 - 0.02:
                prof.extend([(da, z0), (da, zh), (db, zh), (db, z0)])
        prof.extend([(a1, z0), (a1, z1), (a0, z1)])

        def pt(a, d, z):
            return W(coord + d, a, z) if axis == "u" else W(a, coord + d, z)

        vp = [bm.verts.new(pt(a, +half_t, z)) for a, z in prof]
        vm = [bm.verts.new(pt(a, -half_t, z)) for a, z in prof]
        try:
            bm.faces.new(vp)
            bm.faces.new(list(reversed(vm)))
        except ValueError:
            pass
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new([vp[i], vm[i], vm[j], vp[j]])
            except ValueError:
                pass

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
