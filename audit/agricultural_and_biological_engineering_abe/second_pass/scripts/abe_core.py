"""Core calibration, manifest constants & PBR material library for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`, 225 S. University St.).
`kind = detailed` (LOCAL coordinates around `(0, 0, 0)`, exact manifest `scene = Scene`, `THETA = -1.85060 deg`).
"""

import json, math, os
import bpy

ASSET_ID = "agricultural_and_biological_engineering_abe"
SCENE_NAME = "Scene"  # EXACT manifest contract!
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Calibrated orthogonal local frame locked <0.005 m to exact 22-vertex GIS FID 406 footprint!
THETA_DEG = -1.85060
THETA_RAD = math.radians(THETA_DEG)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)

# Authoritative Purdue GIS FID 406 + Manifest (Z_max = 20.25 m) vertical elevations:
# Historic 1928 3-Story North Wing (v in [+12.68, +26.29]):
Z_L1_TOP = 0.20
Z_L1_CEIL = 3.80
Z_L2 = 3.96
Z_L2_TOP = 4.10
Z_L2_CEIL = 7.36
Z_L3 = 7.52
Z_L3_TOP = 7.66
Z_L3_CEIL = 10.76
Z_1928_EAVE = 11.75
Z_1928_RIDGE = 15.15

# Glass Atrium Connector (v in [+3.85, +12.68]):
Z_ATRIUM_ROOF = 12.60

# 2021 5-Story Flad Architects South Addition (v in [-26.98, +3.91]):
Z_L4 = 10.92
Z_L4_TOP = 11.06
Z_L4_CEIL = 13.84
Z_L5 = 14.00
Z_L5_TOP = 14.14
Z_L5_CEIL = 16.75
Z_2021_EAVE = 17.20
Z_2021_TPO = 16.92
Z_2021_RIDGE = 20.25  # Exact manifest Z_max = 20.25 m!


def uvz_to_local(u, v, z):
    """Transform orthogonal build-frame (u, v, z) to exact manifest LOCAL (x, y, z)."""
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z)


def local_to_uv(x, y):
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)


def load_footprint_uv(fp_json_path):
    """Load exact 22-vertex CCW local footprint ring converted to orthogonal (u, v) space."""
    pts_l = json.load(open(fp_json_path, "r", encoding="utf-8"))["pts_local_xy"]
    pts_uv = [local_to_uv(x, y) for x, y in pts_l]
    area2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1]
                for i in range(len(pts_uv)))
    if area2 < 0:
        pts_uv.reverse()
    return pts_uv


def _load_packed(tex_dir, fn, colorspace="sRGB"):
    p = os.path.join(tex_dir, fn)
    im = bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name = colorspace
    im.pack()
    return im


def _new_pbr(name, color, roughness=0.5, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def _new_tex_pbr(name, img, roughness=0.72, metallic=0.0, bump_img=None, bump_str=0.24,
                 uv_scale=(1.0, 1.0), coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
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
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump_str
        bn.inputs["Distance"].default_value = 0.015
        nt.links.new(tb.outputs["Color"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _new_sign_mat(name, img, emit_strength=0.0, alpha_cutout=False):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.extension = "CLIP"
    if alpha_cutout:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.25
        bsdf.inputs["Metallic"].default_value = 0.10
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(ti.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.42
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_strength > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_strength
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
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
    im_br = _load_packed(tex_dir, "abe_brick_albedo.png")
    im_brb = _load_packed(tex_dir, "abe_brick_bump.png", "Non-Color")
    im_ls = _load_packed(tex_dir, "abe_limestone_albedo.png")
    im_lsb = _load_packed(tex_dir, "abe_limestone_bump.png", "Non-Color")
    im_ct = _load_packed(tex_dir, "abe_clay_tile_albedo.png")
    im_ctb = _load_packed(tex_dir, "abe_clay_tile_bump.png", "Non-Color")
    im_oak = _load_packed(tex_dir, "abe_oak_slats.png")
    im_hex = _load_packed(tex_dir, "abe_hex_carpet.png")
    im_ter = _load_packed(tex_dir, "abe_terrazzo_floor.png")
    im_tg = _load_packed(tex_dir, "abe_tile_grey.png")
    im_sub = _load_packed(tex_dir, "abe_subway_tile.png")
    im_lcg = _load_packed(tex_dir, "abe_lounge_carpet.png")
    im_map = _load_packed(tex_dir, "abe_maple_top.png")

    mats = {
        # Exact Purdue ABE Exterior Palette (fine architectural UV scales!)
        "brick_purdue": _new_tex_pbr("ABE_Brick_Purdue", im_br, 0.80, 0.0, im_brb, 0.30, (1.50, 1.50)),
        "limestone": _new_tex_pbr("ABE_Limestone", im_ls, 0.74, 0.0, im_lsb, 0.22, (0.75, 0.75)),
        "clay_tile": _new_tex_pbr("ABE_Clay_Tile", im_ct, 0.86, 0.0, im_ctb, 0.34, (0.85, 0.85)),
        "bronze_dark": _new_pbr("ABE_Bronze_Dark", (0.055, 0.052, 0.050), 0.32, 0.74),
        "metal_silver": _new_pbr("ABE_Metal_Silver", (0.58, 0.61, 0.64), 0.32, 0.84),
        "window_white": _new_pbr("ABE_Window_White", (0.90, 0.90, 0.88), 0.36),
        "roof_tpo": _new_pbr("ABE_Roof_White_TPO", (0.82, 0.83, 0.82), 0.86),
        "roof_dark": _new_pbr("ABE_Roof_Dark_Membrane", (0.16, 0.17, 0.19), 0.86),
        "concrete": _new_pbr("ABE_Concrete", (0.64, 0.63, 0.60), 0.86),
        "paver_warm": _new_pbr("ABE_Paver_Warm", (0.48, 0.36, 0.30), 0.84),
        "asphalt": _new_pbr("ABE_Asphalt", (0.20, 0.21, 0.22), 0.88),
        "mulch": _new_pbr("ABE_Mulch", (0.13, 0.085, 0.055), 0.94),
        "foliage_a": _new_pbr("ABE_Foliage_Mid", (0.14, 0.30, 0.11), 0.64),
        "foliage_b": _new_pbr("ABE_Foliage_Dark", (0.09, 0.21, 0.08), 0.68),
        "foliage_c": _new_pbr("ABE_Foliage_Sun", (0.20, 0.38, 0.14), 0.60),
        "bark": _new_pbr("ABE_Bark", (0.20, 0.14, 0.10), 0.90),
        # Official Flad / MSKTD / Pepper Interior Palette!
        "oak_slats": _new_tex_pbr("ABE_Oak_Slats", im_oak, 0.42, 0.0, None, 0.0, (0.65, 0.65), coat=0.16),
        "hex_carpet": _new_tex_pbr("ABE_Hex_Carpet", im_hex, 0.90, 0.0, None, 0.0, (0.55, 0.55)),
        "terrazzo": _new_tex_pbr("ABE_Terrazzo", im_ter, 0.26, 0.0, None, 0.0, (0.55, 0.55), coat=0.35),
        "tile_grey": _new_tex_pbr("ABE_Tile_Grey", im_tg, 0.34, 0.0, None, 0.0, (0.65, 0.65), coat=0.18),
        "subway_tile": _new_tex_pbr("ABE_Subway_Tile", im_sub, 0.20, 0.0, None, 0.0, (1.50, 1.50), coat=0.45),
        "lounge_carpet": _new_tex_pbr("ABE_Lounge_Carpet", im_lcg, 0.90, 0.0, None, 0.0, (0.55, 0.55)),
        "maple_top": _new_tex_pbr("ABE_Maple_Top", im_map, 0.36, 0.0, None, 0.0, (0.85, 0.85), coat=0.22),
        "wall_white": _new_pbr("ABE_Wall_White", (0.91, 0.91, 0.89), 0.78),
        "wall_lime": _new_pbr("ABE_Accent_Lime", (0.52, 0.68, 0.14), 0.72),        # flad_02 / msktd_10 exact!
        "wall_terracotta": _new_pbr("ABE_Accent_Terracotta", (0.58, 0.22, 0.06), 0.66),  # pepper_04 restroom exact!
        "ceiling_dark": _new_pbr("ABE_Ceiling_Acoustic", (0.24, 0.26, 0.29), 0.86),
        "epoxy_black": _new_pbr("ABE_Epoxy_Black", (0.04, 0.045, 0.05), 0.22, coat=0.35),
        "quartz_white": _new_pbr("ABE_Quartz_White", (0.91, 0.91, 0.89), 0.18, coat=0.42),
        "door_charcoal": _new_pbr("ABE_Door_Charcoal", (0.10, 0.105, 0.115), 0.42),
        "sofa_charcoal": _new_pbr("ABE_Sofa_Charcoal", (0.16, 0.17, 0.19), 0.86),
        "chair_cobalt": _new_pbr("ABE_Chair_Cobalt", (0.04, 0.22, 0.42), 0.82),     # msktd_08 exact!
        "chair_teal": _new_pbr("ABE_Chair_Teal", (0.06, 0.38, 0.44), 0.82),         # flad_04 exact!
        "ottoman_yellow": _new_pbr("ABE_Ottoman_Yellow", (0.86, 0.68, 0.08), 0.84), # msktd_06 exact!
        "jd_green": _new_pbr("ABE_Tractor_Green", (0.08, 0.36, 0.10), 0.24, 0.25, coat=0.55),  # flad_06 John Deere!
        "jd_yellow": _new_pbr("ABE_Crane_Yellow", (0.88, 0.68, 0.04), 0.26, 0.20, coat=0.40),  # flad_06 / pepper_05!
        "rubber_black": _new_pbr("ABE_Rubber_Tire", (0.04, 0.04, 0.045), 0.88),
        "gold_brass": _new_pbr("ABE_Gold_Brass", (0.76, 0.56, 0.18), 0.24, 0.92),
        "stainless": _new_pbr("ABE_Brushed_Stainless", (0.54, 0.57, 0.60), 0.28, 0.86),
        "chrome": _new_pbr("ABE_Chrome", (0.76, 0.79, 0.82), 0.16, 0.95),
        "porcelain": _new_pbr("ABE_Porcelain", (0.94, 0.95, 0.96), 0.12, coat=0.55),
        "basin_dark": _new_pbr("ABE_Dark_Glass", (0.025, 0.028, 0.035), 0.16, coat=0.45),
        "mirror_glass": _new_pbr("ABE_Mirror", (0.94, 0.96, 0.97), 0.008, 1.0),
        "glass_ext": _new_backfacing_glass("ABE_Glass_Ext", (0.44, 0.58, 0.64), (0.88, 0.93, 0.96), ext_refl=0.36, int_refl=0.05),
        "glass_int": _new_backfacing_glass("ABE_Glass_Int", (0.82, 0.90, 0.94), (0.88, 0.93, 0.96), ext_refl=0.14, int_refl=0.08),
        "glass_frosted": _new_frosted_glass("ABE_Glass_Frosted"),
        "emit_cool": _new_emissive("ABE_Emit_Cool", (0.97, 0.98, 1.0), 4.6),
        "emit_warm": _new_emissive("ABE_Emit_Warm", (1.0, 0.92, 0.76), 4.8),
    }

    mats["ABE_Sign_Canopy"] = _new_sign_mat("ABE_Sign_Canopy", _load_packed(tex_dir, "abe_sign_canopy.png"), alpha_cutout=True)
    for k, fn, em in [
        ("ABE_Sign_1928", "abe_sign_1928.png", 0.0),
        ("ABE_Sign_Monument", "abe_sign_monument.png", 0.0),
        ("ABE_Living_Moss", "abe_living_moss_wall.png", 0.0),
        ("ABE_Sign_Directory", "abe_sign_directory.png", 0.0),
        ("ABE_Display_Makerspace", "abe_display_makerspace.png", 1.15),
        ("ABE_Display_Bioprocess", "abe_display_bioprocess.png", 1.35),
        ("ABE_Art_PrecisionAg", "abe_art_precision_ag.png", 0.0),
        ("ABE_Art_Heritage", "abe_art_heritage.png", 0.0),
        ("ABE_Art_WaterEnv", "abe_art_water_env.png", 0.0),
        ("ABE_Sign_Exit", "abe_sign_exit.png", 2.4),
        ("ABE_Sign_Advisory", "abe_sign_advisory.png", 0.0),
        ("ABE_Chart_Safety", "abe_chart_bioprocess_safety.png", 0.0),
    ]:
        mats[k] = _new_sign_mat(k, _load_packed(tex_dir, fn), emit_strength=em)
    return mats
