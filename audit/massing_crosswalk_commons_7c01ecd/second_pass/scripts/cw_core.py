"""Core manifest constants, calibrated UV<->WORLD coordinate transform (OSM way 231217849),
and Cycles PBR + packed RGBA shader factory for Rank 205: Crosswalk Commons (925 Hilltop Dr).
"""

import json
import math
import os
import bpy

ASSET_ID = "massing_crosswalk_commons_7c01ecd"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact calibrated orthogonal UV frame locked to OSM way 231217849 & baseline .blend world bounds!
CX = -831.5804
CY = 801.9810
THETA_DEG = -12.2000
THETA_RAD = math.radians(THETA_DEG)
UX, UY = math.cos(THETA_RAD), math.sin(THETA_RAD)
VX, VY = -math.sin(THETA_RAD), math.cos(THETA_RAD)

# 4-Story Elevations verified against 2018 Indiana 5-ft 3DEP LiDAR NDHM (med=12.71, p90=13.45, max=14.50 m)!
Z_L1 = 0.00
Z_L1_TOP = 0.14
Z_L1_CEIL = 3.05
Z_L2 = 3.25
Z_L2_TOP = 3.38
Z_L2_CEIL = 6.15
Z_L3 = 6.35
Z_L3_TOP = 6.48
Z_L3_CEIL = 9.25
Z_L4 = 9.45
Z_L4_TOP = 9.58
Z_L4_CEIL = 12.35
Z_ROOF = 12.60
Z_PARAPET = 13.10
Z_TOWER_PARAPET = 14.35


def uv_to_world(u, v):
    """Transform local rotated building coordinates (u=East-ESE, v=North-NNE) -> campus WORLD (x, y)."""
    return (CX + u * UX + v * VX, CY + u * UY + v * VY)


def uvz_to_world(u, v, z):
    return (CX + u * UX + v * VX, CY + u * UY + v * VY, z)


def load_footprint(root_dir):
    p = os.path.join(root_dir, "audit", ASSET_ID, "second_pass", "sources", "cw_footprint_calibrated.json")
    data = json.load(open(p, encoding="utf-8"))
    return [(float(x), float(y)) for x, y in data["pts_world"]], [(float(u), float(v)) for u, v in data["pts_uv"]]


def _load_packed(tex_dir, fn, cs="sRGB"):
    img = bpy.data.images.load(os.path.join(tex_dir, fn), check_existing=True)
    img.colorspace_settings.name = cs
    try:
        img.pack()
    except Exception:
        pass
    return img


def _new_pbr(name, color, roughness=0.55, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def _new_tex_pbr(name, img_albedo, roughness=0.68, metallic=0.0, img_bump=None, bump_strength=0.25,
                 uv_scale=(0.5, 0.5), box_proj=False, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], uv_scale[0])
    nt.links.new(tc.outputs["Object" if box_proj else "UV"], mp.inputs["Vector"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img_albedo
    if box_proj:
        tex.projection = "BOX"
        tex.projection_blend = 0.08
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if img_bump is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img_bump
        if box_proj:
            tb.projection = "BOX"
            tb.projection_blend = 0.08
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_strength
        bmp.inputs["Distance"].default_value = 0.015
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _new_sign_mat(name, img, emit_strength=0.0, roughness=0.30):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def _new_alpha_sign_mat(name, img, roughness=0.34, metallic=0.10):
    """Transparent-alpha architectural logo directly on siding/drywall (ZERO background sticker!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _new_backfacing_glass(name, ext_tint, int_tint, ext_refl=0.32, int_refl=0.06, roughness=0.04):
    """Single-sheet museum architectural glass using Geometry.Backfacing."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    tr_e = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_e.inputs["Color"].default_value = (*ext_tint, 1.0)
    gl_e = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_e.inputs["Color"].default_value = (0.82, 0.90, 0.94, 1.0)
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
    """Double-sided acid-etched translucent frosted privacy glass for ADA Restroom & Suite Bath!"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.90, 0.94, 0.95, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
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
    im_st = _load_packed(tex_dir, "cw_ledgestone_albedo.png")
    im_stb = _load_packed(tex_dir, "cw_ledgestone_bump.png", "Non-Color")
    im_tan = _load_packed(tex_dir, "cw_siding_tan_albedo.png")
    im_brn = _load_packed(tex_dir, "cw_siding_brown_albedo.png")
    im_sdb = _load_packed(tex_dir, "cw_siding_bump.png", "Non-Color")
    im_brk = _load_packed(tex_dir, "cw_brick_russet_albedo.png")
    im_brkb = _load_packed(tex_dir, "cw_brick_russet_bump.png", "Non-Color")
    im_carp = _load_packed(tex_dir, "cw_carpet_pattern.png")
    im_wood = _load_packed(tex_dir, "cw_wood_plank.png")
    im_sub = _load_packed(tex_dir, "cw_subway_tile.png")
    im_tfl = _load_packed(tex_dir, "cw_tile_floor.png")
    im_act = _load_packed(tex_dir, "cw_act_ceil.png")

    mats = {
        # Exact Crosswalk Commons exterior palette (explicit planar UV mapping -> zero rotated-brick artifacts!)
        "ledgestone": _new_tex_pbr("CW_Ledgestone", im_st, 0.78, 0.0, im_stb, 0.34, (0.45, 0.45), box_proj=False),
        "siding_tan": _new_tex_pbr("CW_Siding_Tan", im_tan, 0.68, 0.0, im_sdb, 0.22, (0.45, 0.45), box_proj=False),
        "siding_brown": _new_tex_pbr("CW_Siding_Espresso", im_brn, 0.68, 0.0, im_sdb, 0.22, (0.45, 0.45), box_proj=False),
        "brick_russet": _new_tex_pbr("CW_Brick_Russet", im_brk, 0.78, 0.0, im_brkb, 0.28, (0.48, 0.48), box_proj=False),
        "bronze_dark": _new_pbr("CW_Bronze_Dark", (0.11, 0.09, 0.08), 0.34, 0.74),
        "trim_white": _new_pbr("CW_Trim_White", (0.91, 0.91, 0.89), 0.46),
        "coping_tan": _new_pbr("CW_Coping_Tan", (0.74, 0.69, 0.58), 0.44, 0.25),
        "roof_tpo": _new_pbr("CW_Roof_White_TPO", (0.82, 0.83, 0.82), 0.84),
        "concrete": _new_pbr("CW_Concrete", (0.64, 0.63, 0.60), 0.86),
        "asphalt": _new_pbr("CW_Asphalt", (0.20, 0.21, 0.22), 0.88),
        "stripe_white": _new_pbr("CW_Stripe_White", (0.90, 0.90, 0.88), 0.72),
        "hvac_grey": _new_pbr("CW_HVAC_Grey", (0.48, 0.50, 0.52), 0.44, 0.72),
        "umbrella_red": _new_pbr("CW_Umbrella_Crimson", (0.38, 0.015, 0.020), 0.68),
        # Signature Crosswalk Commons Interior Palette (cw_web_08..20!)
        "carpet_pat": _new_tex_pbr("CW_Carpet_Pattern", im_carp, 0.88, 0.0, None, 0.0, (0.40, 0.40), box_proj=False),
        "wood_plank": _new_tex_pbr("CW_Wood_Plank", im_wood, 0.36, 0.0, None, 0.0, (0.45, 0.45), box_proj=False, coat=0.25),
        "subway_tile": _new_tex_pbr("CW_Subway_Tile", im_sub, 0.20, 0.0, None, 0.0, (0.60, 0.60), box_proj=False, coat=0.45),
        "tile_floor": _new_tex_pbr("CW_Tile_Floor", im_tfl, 0.28, 0.0, None, 0.0, (0.55, 0.55), box_proj=False, coat=0.25),
        "act_ceil": _new_tex_pbr("CW_ACT_Ceiling", im_act, 0.84, 0.0, None, 0.0, (0.75, 0.75), box_proj=False),
        "plaster_cream": _new_pbr("CW_Plaster_Cream", (0.87, 0.84, 0.78), 0.78),
        "plaster_white": _new_pbr("CW_Plaster_White", (0.92, 0.92, 0.90), 0.78),
        "accent_teal": _new_pbr("CW_Accent_Teal", (0.15, 0.39, 0.43), 0.70),       # Exact cw_web_13/14 teal!
        "accent_rust": _new_pbr("CW_Accent_Terracotta", (0.36, 0.085, 0.040), 0.72),  # Exact cw_web_11/19 bistro rust!
        "slate_floor": _new_pbr("CW_Slate_Floor", (0.24, 0.23, 0.22), 0.34, coat=0.30),
        "slate_hearth": _new_pbr("CW_Slate_Hearth", (0.14, 0.15, 0.17), 0.48),
        "cherry_wood": _new_pbr("CW_Cherry_Wood", (0.26, 0.075, 0.028), 0.32, coat=0.35),  # Exact cw_web_14/16 rich cherry!
        "walnut": _new_pbr("CW_Walnut_Wood", (0.22, 0.12, 0.07), 0.38, coat=0.25),
        "oak_light": _new_pbr("CW_Oak_Light", (0.66, 0.49, 0.29), 0.38, coat=0.20),
        "granite": _new_pbr("CW_Granite", (0.44, 0.43, 0.42), 0.24, coat=0.35),
        "laminate_white": _new_pbr("CW_Laminate_White", (0.92, 0.92, 0.91), 0.26, coat=0.30),
        "leather_brown": _new_pbr("CW_Leather_Brown", (0.20, 0.13, 0.09), 0.48, coat=0.18),
        "fabric_rust": _new_pbr("CW_Fabric_Rust", (0.34, 0.075, 0.042), 0.84),
        "fabric_charcoal": _new_pbr("CW_Fabric_Charcoal", (0.18, 0.19, 0.21), 0.86),
        "fabric_cream": _new_pbr("CW_Fabric_Cream", (0.84, 0.80, 0.72), 0.86),
        "fabric_teal": _new_pbr("CW_Fabric_Teal", (0.16, 0.40, 0.44), 0.84),
        "felt_green": _new_pbr("CW_Felt_Green", (0.09, 0.34, 0.18), 0.88),
        "pingpong_blue": _new_pbr("CW_PingPong_Navy", (0.08, 0.14, 0.26), 0.44),
        "steel_dark": _new_pbr("CW_Steel_Dark", (0.11, 0.12, 0.14), 0.40, 0.72),
        "chrome": _new_pbr("CW_Chrome", (0.85, 0.87, 0.89), 0.15, 0.95),
        "porcelain": _new_pbr("CW_Porcelain", (0.93, 0.94, 0.95), 0.14, coat=0.55),
        "basin_dark": _new_pbr("CW_Basin_Shadow", (0.025, 0.028, 0.035), 0.18, coat=0.45),
        "mirror_glass": _new_pbr("CW_Mirror", (0.94, 0.96, 0.97), 0.008, 1.0),
        "mulch": _new_pbr("CW_Mulch", (0.14, 0.09, 0.06), 0.94),
        "foliage_a": _new_pbr("CW_Foliage_Mid", (0.14, 0.31, 0.11), 0.62),
        "foliage_b": _new_pbr("CW_Foliage_Dark", (0.09, 0.22, 0.08), 0.66),
        "foliage_c": _new_pbr("CW_Foliage_Sun", (0.21, 0.39, 0.14), 0.58),
        "bark": _new_pbr("CW_Bark", (0.20, 0.14, 0.10), 0.90),
        "glass_ext": _new_backfacing_glass("CW_Glass_Ext", (0.48, 0.62, 0.66), (0.88, 0.93, 0.95), ext_refl=0.34, int_refl=0.06),
        "glass_int": _new_backfacing_glass("CW_Glass_Int", (0.90, 0.94, 0.96), (0.90, 0.94, 0.96), ext_refl=0.08, int_refl=0.08),
        "glass_frosted": _new_frosted_glass("CW_Glass_Frosted"),
        "emit_cool": _new_emissive("CW_Emit_Cool", (0.98, 0.98, 1.0), 4.6),
        "emit_warm": _new_emissive("CW_Emit_Warm", (1.0, 0.90, 0.72), 4.8),
        "emit_fire": _new_emissive("CW_Emit_Fire", (1.0, 0.44, 0.08), 6.5),
    }

    mats["CW_Sign_LogoAlpha"] = _new_alpha_sign_mat("CW_Sign_LogoAlpha", _load_packed(tex_dir, "cw_sign_logo_alpha.png"))
    for k, fn, em in [
        ("CW_Sign_Monument", "cw_sign_monument.png", 0.0),
        ("CW_Sign_Events", "cw_sign_events.png", 0.15),
        ("CW_Sign_Laundry", "cw_sign_laundry.png", 0.0),
        ("CW_Sign_Art", "cw_sign_art.png", 0.0),
        ("CW_Sign_ArtCampus", "cw_sign_art_campus.png", 0.0),
        ("CW_Sign_Monitor", "cw_sign_monitor.png", 1.35),
        ("CW_Sign_Exit", "cw_sign_exit.png", 2.4),
    ]:
        mats[k] = _new_sign_mat(k, _load_packed(tex_dir, fn), emit_strength=em)
    return mats
