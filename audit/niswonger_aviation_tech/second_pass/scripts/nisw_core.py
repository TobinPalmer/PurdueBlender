"""Core manifest constants, 17-vertex local OSM polygon loader, and Cycles PBR +
packed RGBA shader factory for Rank 197:
Niswonger Aviation Technology Building (`niswonger_aviation_tech`, NISW).
"""

import json
import os
import bpy

ASSET_ID = "niswonger_aviation_tech"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Authoritative manifest local placement contract (LOCAL coordinates around (0,0,0)!)
PLACEMENT_ORIGIN_XY = (-1325.0, -1229.5)

Z_L1 = 0.00
Z_L1_TOP = 0.12
Z_L1_CEIL = 3.45
Z_L2 = 3.70
Z_L2_TOP = 3.82
Z_L2_CEIL = 6.55


def load_local_footprint(root_dir):
    """Load exact 17-vertex closed CCW LOCAL polygon from OSM way 256667242."""
    p = os.path.join(root_dir, "audit", ASSET_ID, "second_pass", "sources", "nisw_footprint_local.json")
    data = json.load(open(p, encoding="utf-8"))
    pts = [(float(x), float(y)) for x, y in data["pts_local"]]
    if len(pts) != 17:
        raise RuntimeError(f"Expected 17 vertices for OSM way 256667242, got {len(pts)}")
    return pts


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


def _new_tex_pbr(name, img_albedo, roughness=0.65, metallic=0.0, img_bump=None, bump_strength=0.24,
                 uv_scale=(1.0, 1.0), box_proj=False, coat=0.0):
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


def _new_alpha_sign_mat(name, img, roughness=0.34, metallic=0.12):
    """Transparent-alpha architectural wall lettering directly over masonry (ZERO plaque!)."""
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
    """Single-sheet museum glazing using Geometry.Backfacing (zero double refraction!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    tr_e = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_e.inputs["Color"].default_value = (*ext_tint, 1.0)
    gl_e = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_e.inputs["Color"].default_value = (0.72, 0.88, 0.94, 1.0)
    gl_e.inputs["Roughness"].default_value = roughness
    me = nt.nodes.new("ShaderNodeMixShader")
    me.inputs["Fac"].default_value = ext_refl
    nt.links.new(tr_e.outputs["BSDF"], me.inputs[1])
    nt.links.new(gl_e.outputs["BSDF"], me.inputs[2])

    tr_i = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_i.inputs["Color"].default_value = (*int_tint, 1.0)
    gl_i = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_i.inputs["Color"].default_value = (0.90, 0.95, 0.98, 1.0)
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


def _new_emissive(name, color, strength):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def build_materials(tex_dir):
    """Create & pack all Niswonger Aviation Technology exterior, interior & display PBR materials."""
    im_br = _load_packed(tex_dir, "nisw_brick_red_albedo.png")
    im_brb = _load_packed(tex_dir, "nisw_brick_red_bump.png", "Non-Color")
    im_lime = _load_packed(tex_dir, "nisw_limestone.png")
    im_terr = _load_packed(tex_dir, "nisw_terrazzo.png")
    im_cafe = _load_packed(tex_dir, "nisw_tile_cafe_check.png")
    im_rtile = _load_packed(tex_dir, "nisw_tile_restroom.png")
    im_act = _load_packed(tex_dir, "nisw_act_ceil.png")
    im_carp = _load_packed(tex_dir, "nisw_carpet_charcoal.png")
    im_seam = _load_packed(tex_dir, "nisw_standing_seam.png")

    mats = {
        "brick_red": _new_tex_pbr("NISW_Brick_Red", im_br, 0.78, 0.0, im_brb, 0.28, (0.50, 0.50), box_proj=True),
        "limestone": _new_tex_pbr("NISW_Limestone", im_lime, 0.64, 0.0, None, 0.0, (0.22, 0.22), box_proj=True),
        "terrazzo": _new_tex_pbr("NISW_Terrazzo_Atrium", im_terr, 0.20, 0.0, None, 0.0, (0.38, 0.38), box_proj=True, coat=0.45),
        "terrazzo_dark": _new_pbr("NISW_Terrazzo_Border", (0.14, 0.16, 0.18), 0.20, 0.0, coat=0.45),
        "tile_cafe": _new_tex_pbr("NISW_Tile_Cafe_Check", im_cafe, 0.28, 0.0, None, 0.0, (0.45, 0.45), box_proj=True, coat=0.25),
        "tile_restroom": _new_tex_pbr("NISW_Tile_Restroom", im_rtile, 0.28, 0.0, None, 0.0, (0.55, 0.55), box_proj=True, coat=0.25),
        "act_ceil": _new_tex_pbr("NISW_ACT_Ceiling", im_act, 0.84, 0.0, None, 0.0, (0.82, 0.82), box_proj=True),
        "carpet": _new_tex_pbr("NISW_Carpet_Charcoal", im_carp, 0.90, 0.0, None, 0.0, (0.65, 0.65), box_proj=True),
        "standing_seam": _new_tex_pbr("NISW_Roof_StandingSeam", im_seam, 0.34, 0.72, None, 0.0, (0.45, 0.45), box_proj=True),
        "corrugated_white": _new_tex_pbr("NISW_Deck_CorrugatedWhite", im_seam, 0.56, 0.18, None, 0.0, (0.55, 0.55), box_proj=True),
        "roof_dark": _new_pbr("NISW_Roof_Dark_EPDM", (0.13, 0.14, 0.15), 0.90),
        "acm_champagne": _new_pbr("NISW_ACM_Champagne", (0.68, 0.65, 0.59), 0.30, 0.78),
        "acm_charcoal": _new_pbr("NISW_ACM_Charcoal", (0.08, 0.09, 0.10), 0.34, 0.62),
        "steel_gunmetal": _new_pbr("NISW_Steel_Gunmetal", (0.20, 0.22, 0.25), 0.38, 0.76),
        "steel_dark": _new_pbr("NISW_Steel_Dark", (0.11, 0.12, 0.14), 0.42, 0.68),
        "steel_white": _new_pbr("NISW_Steel_White", (0.88, 0.89, 0.90), 0.46, 0.24),
        "alu_silver": _new_pbr("NISW_Alu_Silver", (0.74, 0.76, 0.78), 0.26, 0.86),
        "chrome": _new_pbr("NISW_Chrome", (0.84, 0.86, 0.88), 0.16, 0.95),
        "galv": _new_pbr("NISW_Galvanized", (0.58, 0.60, 0.62), 0.36, 0.82),
        "bronze": _new_pbr("NISW_Bronze_Trim", (0.14, 0.12, 0.10), 0.34, 0.72),
        "purdue_gold": _new_pbr("NISW_Purdue_Gold", (0.68, 0.56, 0.32), 0.28, 0.85),
        "cherry_wood": _new_pbr("NISW_Cherry_Wood", (0.52, 0.25, 0.12), 0.36, coat=0.25),
        "terracotta": _new_pbr("NISW_Terracotta_Acoustic", (0.58, 0.22, 0.11), 0.74),
        "oak_light": _new_pbr("NISW_Oak_Blonde", (0.66, 0.48, 0.28), 0.40, coat=0.20),
        "walnut": _new_pbr("NISW_Walnut_Wood", (0.26, 0.15, 0.08), 0.40, coat=0.20),
        "plaster": _new_pbr("NISW_Drywall_WarmWhite", (0.89, 0.88, 0.85), 0.78),
        "acoustic_dark": _new_pbr("NISW_Acoustic_Dark", (0.09, 0.10, 0.12), 0.88),
        "concrete_floor": _new_pbr("NISW_Concrete_Hangar", (0.56, 0.57, 0.58), 0.42, coat=0.20),
        "concrete_walk": _new_pbr("NISW_Concrete_Sidewalk", (0.68, 0.67, 0.64), 0.86),
        "curb_yellow": _new_pbr("NISW_Curb_Yellow", (0.86, 0.64, 0.08), 0.65),
        "granite": _new_pbr("NISW_Granite_Counter", (0.48, 0.48, 0.47), 0.24, coat=0.35),
        "laminate_white": _new_pbr("NISW_Laminate_White", (0.90, 0.91, 0.92), 0.30, coat=0.25),
        "chalkboard": _new_pbr("NISW_Chalkboard", (0.14, 0.16, 0.15), 0.82),
        "fabric_charcoal": _new_pbr("NISW_Fabric_Charcoal", (0.15, 0.16, 0.19), 0.86),
        "fabric_navy": _new_pbr("NISW_Fabric_Navy", (0.11, 0.18, 0.30), 0.84),
        "tool_red": _new_pbr("NISW_ToolChest_Red", (0.64, 0.07, 0.08), 0.28, 0.20, coat=0.40),
        "fuselage_white": _new_pbr("NISW_Fuselage_White", (0.92, 0.93, 0.94), 0.20, 0.05, coat=0.55),
        "turbine_blue": _new_pbr("NISW_Turbine_Titanium", (0.36, 0.44, 0.54), 0.26, 0.88),
        "porcelain": _new_pbr("NISW_Porcelain", (0.92, 0.93, 0.94), 0.16, coat=0.55),
        "basin_dark": _new_pbr("NISW_Basin_Shadow", (0.28, 0.30, 0.32), 0.35),
        "mirror_glass": _new_pbr("NISW_Mirror_Glass", (0.94, 0.96, 0.97), 0.008, 1.0, coat=0.0),
        "mulch": _new_pbr("NISW_Mulch", (0.14, 0.09, 0.06), 0.94),
        "foliage": _new_pbr("NISW_Boxwood_Green", (0.14, 0.32, 0.11), 0.62),
        "conifer": _new_pbr("NISW_Spruce_Dark", (0.08, 0.22, 0.09), 0.70),
        "bark": _new_pbr("NISW_Bark", (0.20, 0.14, 0.09), 0.90),
        # Signature teal-blue aviation exterior curtain-wall glazing matching msktd_04 & msktd_05!
        "glass_ext": _new_backfacing_glass("NISW_Glass_TealExt", (0.36, 0.64, 0.72), (0.86, 0.93, 0.95), ext_refl=0.38, int_refl=0.06),
        "glass_int": _new_backfacing_glass("NISW_Glass_Interior", (0.88, 0.93, 0.96), (0.88, 0.93, 0.96), ext_refl=0.08, int_refl=0.08),
        "emit_cool": _new_emissive("NISW_Emit_Cool", (0.98, 0.98, 1.0), 4.6),
        "emit_warm": _new_emissive("NISW_Emit_Warm", (1.0, 0.91, 0.76), 4.2),
    }

    mats["NISW_Sign_Historic"] = _new_alpha_sign_mat("NISW_Sign_Historic", _load_packed(tex_dir, "nisw_sign_historic_airport.png"))
    sign_specs = [
        ("NISW_Sign_West", "nisw_sign_west_nameplate.png", 0.0),
        ("NISW_Sign_SATT", "nisw_sign_satt_lobby.png", 0.0),
        ("NISW_Sign_Board", "nisw_sign_flight_board.png", 1.35),
        ("NISW_Sign_Radar", "nisw_sign_atc_radar.png", 1.45),
        ("NISW_Sign_PFD", "nisw_sign_pfd_cockpit.png", 1.45),
        ("NISW_Sign_Runway", "nisw_sign_runway_sim.png", 1.55),
        ("NISW_Sign_Lecture", "nisw_sign_lecture_slide.png", 0.75),
        ("NISW_Sign_Heritage", "nisw_sign_heritage_photo.png", 0.0),
        ("NISW_Sign_Exit", "nisw_sign_exit.png", 2.4),
        ("NISW_Flag_USA", "nisw_flag_usa.png", 0.0),
        ("NISW_Flag_Purdue", "nisw_flag_purdue.png", 0.0),
        ("NISW_Flag_India", "nisw_flag_india.png", 0.0),
        ("NISW_Flag_Japan", "nisw_flag_japan.png", 0.0),
    ]
    for k, fn, em in sign_specs:
        mats[k] = _new_sign_mat(k, _load_packed(tex_dir, fn), emit_strength=em)
    return mats
