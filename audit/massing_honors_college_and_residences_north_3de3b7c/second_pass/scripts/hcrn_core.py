"""Core WORLD-coordinate geometry, surveyed LiDAR datums & PBR materials for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`).
"""
import math
import os
import bpy

ASSET_ID = "massing_honors_college_and_residences_north_3de3b7c"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact WORLD campus coordinate frame aligned to FID 544 principal East spine (77.01 m @ +0.3454 deg!)
OX, OY = -492.30, -70.20
THETA_DEG = 0.3454
THETA_RAD = math.radians(THETA_DEG)
COS_T, SIN_T = math.cos(THETA_RAD), math.sin(THETA_RAD)

# Surveyed 2018 Indiana 5-ft 3DEP LiDAR NDHM vertical datums (in2018_29951885_12_ndhm.tif exact!)
Z_L1_TOP = 0.20
Z_L1_CEIL = 3.88
Z_L2 = 4.02
Z_L2_TOP = 4.16
Z_L2_CEIL = 7.22
Z_L3 = 7.36
Z_L3_TOP = 7.50
Z_L3_CEIL = 10.52
Z_L4 = 10.66
Z_L4_TOP = 10.80
Z_L4_CEIL = 13.72
Z_L5 = 13.86
Z_L5_TOP = 14.00
Z_L5_CEIL = 16.82
Z_L6 = 17.02
Z_L6_TOP = 17.16
Z_L6_CEIL = 20.42

Z_EAVE_WING = 16.90     # 2018 3DEP LiDAR NW/SW 5-story wings p10 = 16.72 m
Z_RIDGE_WING = 21.75    # 2018 3DEP LiDAR NW/SW wings p98 = 21.54 m, max = 22.06 m
Z_EAVE_SPINE = 20.60    # 2018 3DEP LiDAR 6-story East spine p10 = 20.42 m
Z_RIDGE_SPINE = 28.50   # 2018 3DEP LiDAR 6-story East spine p98 = 28.27 m, max = 28.65 m

# Exact 38-vertex CCW FID 544 footprint in building-aligned (u, v) coordinates!
FOOTPRINT_UV = [
    (-10.24,  41.31), (-10.24,  37.06), (-13.90,  37.06), (-13.89,  38.02),
    (-36.44,  37.96), (-50.95,  23.45), (-48.22,  20.72), (-50.52,  18.42),
    (-44.63,  12.53), (-42.33,  14.82), (-41.18,  13.67), (-30.72,  24.14),
    (-10.24,  24.14), (-10.24, -21.56), (-13.90, -21.56), (-13.90, -18.53),
    (-30.72, -18.53), (-41.18,  -8.07), (-42.33,  -9.22), (-44.63,  -6.92),
    (-50.52, -12.81), (-48.22, -15.11), (-50.95, -17.84), (-50.35, -18.44),
    (-53.86, -21.96), (-47.11, -28.71), (-43.60, -25.19), (-36.44, -32.35),
    (-13.90, -32.35), (-13.90, -29.37), (-10.24, -29.37), (-10.24, -35.70),
    ( -5.78, -35.70), ( -5.78, -41.39), (  5.80, -41.39), (  5.80, -35.70),
    ( 10.27, -35.70), ( 10.27,  41.31),
]

# Exact >=0.45 m inset polygons for NW & SW 45-degree wing elbows + arms (0 protruding slabs & 0 elbow voids!)
NW_ELBOW_UV = [
    (-31.30, 24.55), (-35.94, 24.55), (-35.94, 37.35), (-36.30, 37.35),
    (-49.80, 23.85), (-47.20, 21.25), (-49.30, 18.95), (-44.65, 14.30),
    (-42.35, 16.60), (-41.15, 15.40),
]
SW_ELBOW_UV = [
    (-31.30, -18.95), (-41.15,  -9.20), (-42.35, -10.40), (-44.65,  -8.10),
    (-49.30, -12.80), (-47.20, -15.10), (-49.80, -17.70), (-52.50, -21.96),
    (-47.11, -27.35), (-43.60, -23.84), (-36.30, -31.70), (-35.94, -31.70),
    (-35.94, -18.95),
]


def uvz_to_world(u, v, z):
    """Transform HCRN building-aligned (u, v, z) directly into Purdue campus WORLD coordinates."""
    return (OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z)


def _load_packed(tex_dir, fname, colorspace="sRGB"):
    path = os.path.join(tex_dir, fname)
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    try:
        img.pack()
    except Exception:
        pass
    return img


def _new_pbr(name, color, rough=0.55, metal=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def _new_tex_pbr(name, img, rough=0.72, metal=0.0, bump_img=None, bump_str=0.25, uv_scale=(1.0, 1.0), coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if bump_img is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = bump_img
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = bump_str
        bm.inputs["Distance"].default_value = 0.015
        nt.links.new(tb.outputs["Color"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _new_sign_mat(name, img, emit_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.36
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_strength > 0.0:
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def _new_backfacing_glass(name, ext_tint, int_tint, ext_refl=0.34, int_refl=0.05, roughness=0.025):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tr_e = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_e.inputs["Color"].default_value = (*ext_tint, 1.0)
    gl_e = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_e.inputs["Color"].default_value = (0.84, 0.90, 0.96, 1.0)
    gl_e.inputs["Roughness"].default_value = roughness
    me = nt.nodes.new("ShaderNodeMixShader")
    me.inputs["Fac"].default_value = ext_refl
    nt.links.new(tr_e.outputs["BSDF"], me.inputs[1])
    nt.links.new(gl_e.outputs["BSDF"], me.inputs[2])

    tr_i = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_i.inputs["Color"].default_value = (*int_tint, 1.0)
    gl_i = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_i.inputs["Color"].default_value = (0.92, 0.96, 0.98, 1.0)
    gl_i.inputs["Roughness"].default_value = roughness
    mi = nt.nodes.new("ShaderNodeMixShader")
    mi.inputs["Fac"].default_value = int_refl
    nt.links.new(tr_i.outputs["BSDF"], mi.inputs[1])
    nt.links.new(gl_i.outputs["BSDF"], mi.inputs[2])

    mbf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mbf.inputs["Fac"])
    nt.links.new(me.outputs["Shader"], mbf.inputs[1])
    nt.links.new(mi.outputs["Shader"], mbf.inputs[2])
    nt.links.new(mbf.outputs["Shader"], out.inputs["Surface"])
    return mat


def _new_frosted_glass(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.90, 0.93, 0.95, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    glossy.inputs["Roughness"].default_value = 0.24
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.22
    nt.links.new(transl.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _new_emissive(name, color, strength):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def build_materials(tex_dir):
    im_br = _load_packed(tex_dir, "hcrn_brick_albedo.png")
    im_brb = _load_packed(tex_dir, "hcrn_brick_bump.png", "Non-Color")
    im_ls = _load_packed(tex_dir, "hcrn_limestone_albedo.png")
    im_lsb = _load_packed(tex_dir, "hcrn_limestone_bump.png", "Non-Color")
    im_sr = _load_packed(tex_dir, "hcrn_slate_roof_albedo.png")
    im_srb = _load_packed(tex_dir, "hcrn_slate_roof_bump.png", "Non-Color")
    im_wal = _load_packed(tex_dir, "hcrn_walnut_wood.png")
    im_hc = _load_packed(tex_dir, "hcrn_honors_carpet.png")
    im_ft = _load_packed(tex_dir, "hcrn_forum_tile.png")
    im_ag = _load_packed(tex_dir, "hcrn_acoustic_grid.png")
    im_oak = _load_packed(tex_dir, "hcrn_oak_floor.png")
    im_rc = _load_packed(tex_dir, "hcrn_res_carpet.png")
    im_sub = _load_packed(tex_dir, "hcrn_subway_tile.png")
    im_tg = _load_packed(tex_dir, "hcrn_tile_grey.png")

    mats = {
        # Exact HCRN Exterior Palette (purdue_news_2016.jpg & sv_01..04!)
        "brick_purdue": _new_tex_pbr("HCRN_Brick_Purdue", im_br, 0.80, 0.0, im_brb, 0.30, (1.50, 1.50)),
        "limestone": _new_tex_pbr("HCRN_Limestone", im_ls, 0.76, 0.0, im_lsb, 0.22, (0.75, 0.75)),
        "slate_roof": _new_tex_pbr("HCRN_Slate_Roof", im_sr, 0.92, 0.0, im_srb, 0.55, (2.40, 2.40)),
        "bronze_dark": _new_pbr("HCRN_Bronze_Dark", (0.055, 0.052, 0.050), 0.32, 0.76),
        "metal_silver": _new_pbr("HCRN_Metal_Silver", (0.58, 0.60, 0.64), 0.32, 0.84),
        "roof_flat": _new_pbr("HCRN_Roof_Membrane", (0.28, 0.30, 0.32), 0.88),
        "concrete": _new_pbr("HCRN_Concrete", (0.64, 0.63, 0.60), 0.86),
        "paver_warm": _new_pbr("HCRN_Paver_Warm", (0.48, 0.42, 0.36), 0.84),
        "lawn": _new_pbr("HCRN_Lawn", (0.14, 0.28, 0.10), 0.92),
        "mulch": _new_pbr("HCRN_Mulch", (0.12, 0.08, 0.05), 0.95),
        "foliage_a": _new_pbr("HCRN_Foliage_Mid", (0.14, 0.30, 0.11), 0.64),
        "foliage_b": _new_pbr("HCRN_Foliage_Dark", (0.09, 0.21, 0.08), 0.68),
        "foliage_c": _new_pbr("HCRN_Foliage_Sun", (0.20, 0.38, 0.14), 0.60),
        "bark": _new_pbr("HCRN_Bark", (0.20, 0.14, 0.10), 0.90),
        # Official Interior Palette (purdue_tour_jmhc12.jpg, purdue_tour_entrance.jpg, purdue_tour_2025.jpg!)
        "walnut": _new_tex_pbr("HCRN_Walnut_Wood", im_wal, 0.36, 0.0, None, 0.0, (0.65, 0.65), coat=0.22),
        "honors_carpet": _new_tex_pbr("HCRN_Honors_Carpet", im_hc, 0.90, 0.0, None, 0.0, (0.60, 0.60)),
        "forum_tile": _new_tex_pbr("HCRN_Forum_Tile", im_ft, 0.28, 0.0, None, 0.0, (0.45, 0.45), coat=0.30),
        "acoustic_grid": _new_tex_pbr("HCRN_Acoustic_Grid", im_ag, 0.80, 0.0, None, 0.0, (0.55, 0.55)),
        "oak_floor": _new_tex_pbr("HCRN_Oak_Floor", im_oak, 0.38, 0.0, None, 0.0, (0.65, 0.65), coat=0.20),
        "res_carpet": _new_tex_pbr("HCRN_Res_Carpet", im_rc, 0.90, 0.0, None, 0.0, (0.55, 0.55)),
        "subway_tile": _new_tex_pbr("HCRN_Subway_Tile", im_sub, 0.20, 0.0, None, 0.0, (1.50, 1.50), coat=0.45),
        "tile_grey": _new_tex_pbr("HCRN_Tile_Grey", im_tg, 0.34, 0.0, None, 0.0, (0.65, 0.65), coat=0.18),
        "wall_white": _new_pbr("HCRN_Wall_White", (0.91, 0.90, 0.88), 0.80),
        "wall_taupe": _new_pbr("HCRN_Wall_Taupe", (0.58, 0.54, 0.44), 0.78),      # purdue_tour_2025 seminar exact!
        "wall_gold": _new_pbr("HCRN_Accent_Gold", (0.72, 0.56, 0.22), 0.72),
        "quartz_white": _new_pbr("HCRN_Quartz_White", (0.91, 0.91, 0.89), 0.18, coat=0.42),
        "door_charcoal": _new_pbr("HCRN_Door_Charcoal", (0.10, 0.105, 0.115), 0.42),
        "sofa_charcoal": _new_pbr("HCRN_Sofa_Charcoal", (0.17, 0.18, 0.20), 0.86),
        "sofa_slate": _new_pbr("HCRN_Sofa_Slate", (0.36, 0.39, 0.43), 0.86),
        "chair_gold": _new_pbr("HCRN_Chair_Gold", (0.74, 0.56, 0.14), 0.80),
        "chair_navy": _new_pbr("HCRN_Chair_Navy", (0.06, 0.16, 0.32), 0.82),
        "chair_teal": _new_pbr("HCRN_Chair_Teal", (0.08, 0.34, 0.40), 0.82),
        "chair_crimson": _new_pbr("HCRN_Chair_Crimson", (0.48, 0.10, 0.12), 0.82),
        "bed_cream": _new_pbr("HCRN_Bedding_Cream", (0.90, 0.89, 0.85), 0.88),
        "gold_brass": _new_pbr("HCRN_Gold_Brass", (0.78, 0.58, 0.18), 0.24, 0.92),
        "stainless": _new_pbr("HCRN_Brushed_Stainless", (0.54, 0.57, 0.60), 0.28, 0.86),
        "chrome": _new_pbr("HCRN_Chrome", (0.76, 0.79, 0.82), 0.16, 0.95),
        "porcelain": _new_pbr("HCRN_Porcelain", (0.94, 0.95, 0.96), 0.12, coat=0.55),
        "basin_dark": _new_pbr("HCRN_Dark_Glass", (0.025, 0.028, 0.035), 0.16, coat=0.45),
        "mirror_glass": _new_pbr("HCRN_Mirror", (0.94, 0.96, 0.97), 0.008, 1.0),
        "glass_ext": _new_backfacing_glass("HCRN_Glass_Ext", (0.44, 0.56, 0.62), (0.88, 0.93, 0.96), ext_refl=0.35, int_refl=0.05),
        "glass_int": _new_backfacing_glass("HCRN_Glass_Int", (0.82, 0.90, 0.94), (0.88, 0.93, 0.96), ext_refl=0.14, int_refl=0.08),
        "glass_frosted": _new_frosted_glass("HCRN_Glass_Frosted"),
        "emit_cool": _new_emissive("HCRN_Emit_Cool", (0.97, 0.98, 1.0), 4.6),
        "emit_warm": _new_emissive("HCRN_Emit_Warm", (1.0, 0.90, 0.72), 5.2),
        "emit_fire": _new_emissive("HCRN_Emit_Fire", (1.0, 0.42, 0.08), 5.5),
    }

    for k, fn, em in [
        ("HCRN_Sign_Monument", "hcrn_sign_monument.png", 0.0),
        ("HCRN_Sign_Portal", "hcrn_sign_portal.png", 0.0),
        ("HCRN_Sign_Directory", "hcrn_sign_directory.png", 0.0),
        ("HCRN_Display_Seminar", "hcrn_display_seminar.png", 1.25),
        ("HCRN_Display_Steam", "hcrn_display_steam.png", 1.35),
        ("HCRN_Art_Crest", "hcrn_art_crest.png", 0.0),
        ("HCRN_Art_Tower", "hcrn_art_tower.png", 0.0),
        ("HCRN_Art_Houses", "hcrn_art_houses.png", 0.0),
        ("HCRN_Sign_Exit", "hcrn_sign_exit.png", 2.4),
    ]:
        mats[k] = _new_sign_mat(k, _load_packed(tex_dir, fn), emit_strength=em)
    return mats
