"""Core manifest constants, authoritative 34-vertex OSM polygon loader, and
Cycles PBR + packed RGBA shader factory for Rank 183:
West Lafayette Junior-Senior High School (massing_west_lafayette_junior_senior_high_school_fa45bd1).
"""

import json
import os
import bpy

ASSET_ID = "massing_west_lafayette_junior_senior_high_school_fa45bd1"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

ORIGIN = (40.4274, -86.9137)
M_PER_LAT = 111040.0
M_PER_LON = 84810.60416539927

# Vertical floor & ceiling datums (strictly inside 0.0..11.40 m envelope!)
Z_L1 = 0.00
Z_L1_TOP = 0.12
Z_L1_CEIL = 3.30
Z_L2 = 3.55
Z_L2_TOP = 3.67
Z_L2_CEIL = 6.85
Z_L3 = 7.10
Z_L3_TOP = 7.22
Z_L3_CEIL = 10.10


def load_osm_footprint(root_dir):
    """Load exact 34-vertex closed CCW campus-world polygon from OSM way 283537867."""
    p = os.path.join(
        root_dir,
        "audit",
        ASSET_ID,
        "second_pass",
        "sources",
        "osm_way_283537867_raw.json",
    )
    raw = json.load(open(p, encoding="utf-8"))
    way = next(e for e in raw["elements"] if e["type"] == "way" and e["id"] == 283537867)
    nodes = {e["id"]: (e["lat"], e["lon"]) for e in raw["elements"] if e["type"] == "node"}
    pts = [
        ((nodes[n][1] - ORIGIN[1]) * M_PER_LON, (nodes[n][0] - ORIGIN[0]) * M_PER_LAT)
        for n in way["nodes"][:-1]
    ]
    if len(pts) != 34 or way["nodes"][0] != way["nodes"][-1]:
        raise RuntimeError("OSM way 283537867 unexpected vertex count")
    area = sum(
        pts[i][0] * pts[(i + 1) % 34][1] - pts[(i + 1) % 34][0] * pts[i][1]
        for i in range(34)
    ) * 0.5
    if area < 0:
        pts.reverse()
    return pts


def _load_packed_image(tex_dir, filename, colorspace="sRGB"):
    path = os.path.join(tex_dir, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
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


def _new_tex_pbr(name, img_albedo, roughness=0.65, metallic=0.0, img_bump=None, bump_strength=0.22,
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


def _new_sign_mat(name, img, emit_strength=0.0, roughness=0.32):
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


def _new_alpha_sign_mat(name, img, roughness=0.34, metallic=0.18):
    """Transparent-alpha architectural facade lettering (ZERO backing slab!)."""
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


def _new_backfacing_glass(name, ext_tint, int_tint, ext_refl=0.28, int_refl=0.05, roughness=0.04):
    """Single-sheet museum glazing using Geometry.Backfacing: crisp architectural reflectivity
    from outside, clear unobstructed interior view from inside, zero solid-pane double refraction!
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    tr_ext = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_ext.inputs["Color"].default_value = (*ext_tint, 1.0)
    gl_ext = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_ext.inputs["Color"].default_value = (0.76, 0.86, 0.94, 1.0)
    gl_ext.inputs["Roughness"].default_value = roughness
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = ext_refl
    nt.links.new(tr_ext.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gl_ext.outputs["BSDF"], mix_ext.inputs[2])

    tr_int = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_int.inputs["Color"].default_value = (*int_tint, 1.0)
    gl_int = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_int.inputs["Color"].default_value = (0.90, 0.94, 0.98, 1.0)
    gl_int.inputs["Roughness"].default_value = roughness
    mix_int = nt.nodes.new("ShaderNodeMixShader")
    mix_int.inputs["Fac"].default_value = int_refl
    nt.links.new(tr_int.outputs["BSDF"], mix_int.inputs[1])
    nt.links.new(gl_int.outputs["BSDF"], mix_int.inputs[2])

    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(mix_int.outputs["Shader"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    return mat


def _new_frosted_glass(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.91, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.55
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
    """Create & pack all WLJSHS exterior, interior, signage & glass Cycles PBR materials."""
    im_br_r = _load_packed_image(tex_dir, "wl_brick_red_albedo.png")
    im_br_rb = _load_packed_image(tex_dir, "wl_brick_red_bump.png", "Non-Color")
    im_br_b = _load_packed_image(tex_dir, "wl_brick_buff_albedo.png")
    im_br_bb = _load_packed_image(tex_dir, "wl_brick_buff_bump.png", "Non-Color")
    im_lime = _load_packed_image(tex_dir, "wl_limestone_albedo.png")
    im_terr = _load_packed_image(tex_dir, "wl_terrazzo_albedo.png")
    im_carp = _load_packed_image(tex_dir, "wl_carpet_charcoal.png")
    im_tile = _load_packed_image(tex_dir, "wl_tile_restroom.png")
    im_court = _load_packed_image(tex_dir, "wl_gym_court.png")
    im_pool = _load_packed_image(tex_dir, "wl_pool_water_lanes.png")
    im_act = _load_packed_image(tex_dir, "wl_act_ceil.png")

    mats = {
        "brick_red": _new_tex_pbr("WL_Brick_Red", im_br_r, 0.80, 0.0, im_br_rb, 0.25, (0.45, 0.45), box_proj=True),
        "brick_buff": _new_tex_pbr("WL_Brick_Buff", im_br_b, 0.78, 0.0, im_br_bb, 0.22, (0.45, 0.45), box_proj=True),
        "limestone": _new_tex_pbr("WL_Limestone_Precast", im_lime, 0.64, 0.0, None, 0.0, (0.20, 0.20), box_proj=True),
        "terrazzo": _new_tex_pbr("WL_Terrazzo_Light", im_terr, 0.24, 0.0, None, 0.0, (0.35, 0.35), box_proj=True, coat=0.35),
        "terrazzo_dark": _new_pbr("WL_Terrazzo_Dark", (0.14, 0.15, 0.16), 0.24, 0.0, coat=0.35),
        "carpet": _new_tex_pbr("WL_Carpet_Charcoal", im_carp, 0.90, 0.0, None, 0.0, (0.65, 0.65), box_proj=True),
        "tile_restroom": _new_tex_pbr("WL_Tile_Restroom", im_tile, 0.30, 0.0, None, 0.0, (0.55, 0.55), box_proj=True, coat=0.25),
        "gym_court": _new_tex_pbr("WL_Gym_Court_Maple", im_court, 0.22, 0.0, None, 0.0, (1.0, 1.0), box_proj=False, coat=0.55),
        "pool_lanes": _new_tex_pbr("WL_Pool_Tile_Lanes", im_pool, 0.18, 0.0, None, 0.0, (1.0, 1.0), box_proj=False, coat=0.40),
        "pool_water": _new_backfacing_glass("WL_Pool_Water", (0.52, 0.88, 0.96), (0.65, 0.92, 0.98), ext_refl=0.24, int_refl=0.10, roughness=0.03),
        "roof_white": _new_pbr("WL_Roof_White_TPO", (0.76, 0.77, 0.78), 0.84),
        "roof_dark": _new_pbr("WL_Roof_Dark_EPDM", (0.13, 0.14, 0.15), 0.90),
        "roof_grey": _new_pbr("WL_Roof_Grey_Membrane", (0.48, 0.49, 0.50), 0.86),
        "bronze": _new_pbr("WL_Bronze_Anodized", (0.12, 0.11, 0.10), 0.34, 0.70),
        "alu_silver": _new_pbr("WL_Aluminum_Mullion", (0.72, 0.74, 0.76), 0.26, 0.85),
        "chrome": _new_pbr("WL_Stainless_Chrome", (0.82, 0.84, 0.86), 0.18, 0.94),
        "steel_dark": _new_pbr("WL_Steel_Dark", (0.12, 0.13, 0.15), 0.42, 0.65),
        "steel_white": _new_pbr("WL_Steel_Truss_White", (0.86, 0.87, 0.88), 0.48, 0.25),
        "galv": _new_pbr("WL_Galvanized_Duct", (0.58, 0.60, 0.62), 0.36, 0.82),
        "crimson": _new_pbr("WL_RedDevil_Crimson", (0.56, 0.055, 0.068), 0.46),
        "crimson_wood": _new_pbr("WL_Cafeteria_Crimson_Canopy", (0.46, 0.048, 0.056), 0.38, coat=0.20),
        "oak_light": _new_pbr("WL_Oak_Blonde", (0.64, 0.46, 0.26), 0.42, coat=0.18),
        "walnut": _new_pbr("WL_Walnut_Wood", (0.28, 0.16, 0.08), 0.40, coat=0.20),
        "granite": _new_pbr("WL_Granite_Counter", (0.52, 0.51, 0.49), 0.26, coat=0.35),
        "plaster": _new_pbr("WL_Drywall_OffWhite", (0.88, 0.87, 0.84), 0.78),
        "cmu_white": _new_pbr("WL_CMU_White_Gym", (0.86, 0.87, 0.88), 0.82),
        "act_ceil": _new_tex_pbr("WL_ACT_Ceiling", im_act, 0.84, 0.0, None, 0.0, (0.82, 0.82), box_proj=True),
        "mirror_glass": _new_pbr("WL_Mirror_Glass", (0.94, 0.96, 0.97), 0.008, 1.0, coat=0.0),
        "velvet_red": _new_pbr("WL_Velvet_Crimson", (0.50, 0.045, 0.060), 0.72),
        "acoustic_dark": _new_pbr("WL_Acoustic_Charcoal", (0.10, 0.11, 0.13), 0.88),
        "fabric_charcoal": _new_pbr("WL_Fabric_Charcoal", (0.16, 0.17, 0.20), 0.86),
        "fabric_red": _new_pbr("WL_Fabric_Crimson", (0.62, 0.06, 0.07), 0.80),
        "fabric_navy": _new_pbr("WL_Fabric_Navy", (0.12, 0.19, 0.32), 0.84),
        "book_blue": _new_pbr("WL_Book_Blue", (0.14, 0.24, 0.48), 0.68),
        "book_gold": _new_pbr("WL_Book_Gold", (0.68, 0.52, 0.16), 0.68),
        "book_green": _new_pbr("WL_Book_Green", (0.14, 0.38, 0.22), 0.68),
        "porcelain": _new_pbr("WL_Porcelain_White", (0.92, 0.93, 0.94), 0.16, coat=0.55),
        "basin_dark": _new_pbr("WL_Basin_Shadow", (0.28, 0.30, 0.32), 0.35),
        "brass": _new_pbr("WL_Trophy_Brass", (0.78, 0.62, 0.22), 0.22, 0.92),
        "concrete": _new_pbr("WL_Concrete_Walk", (0.66, 0.65, 0.62), 0.86),
        "asphalt": _new_pbr("WL_Asphalt_Drive", (0.16, 0.17, 0.18), 0.90),
        "mulch": _new_pbr("WL_Mulch_Dark", (0.14, 0.09, 0.06), 0.94),
        "foliage": _new_pbr("WL_Foliage_Leaf", (0.14, 0.34, 0.11), 0.62),
        "flower_red": _new_pbr("WL_Flower_Red", (0.68, 0.12, 0.16), 0.56),
        "bark": _new_pbr("WL_Bark_Brown", (0.20, 0.14, 0.09), 0.90),
        "conifer": _new_pbr("WL_Conifer_Dark", (0.09, 0.22, 0.08), 0.72),
        "glass_ext": _new_backfacing_glass("WL_Glass_Exterior", (0.58, 0.72, 0.80), (0.86, 0.92, 0.95), ext_refl=0.34, int_refl=0.06),
        "glass_int": _new_backfacing_glass("WL_Glass_Interior", (0.88, 0.93, 0.96), (0.88, 0.93, 0.96), ext_refl=0.08, int_refl=0.08),
        "glass_frosted": _new_frosted_glass("WL_Glass_Frosted"),
        "emit_cool": _new_emissive("WL_Emit_LED_Cool", (0.98, 0.98, 1.0), 4.5),
        "emit_warm": _new_emissive("WL_Emit_LED_Warm", (1.0, 0.92, 0.78), 4.0),
        "emit_purple": _new_emissive("WL_Emit_Stage_Blue", (0.34, 0.36, 0.95), 3.2),
    }

    # Packed signage & graphic wall panels
    mats["WL_Sign_Grant"] = _new_alpha_sign_mat("WL_Sign_Grant", _load_packed_image(tex_dir, "wl_sign_grant_facade.png"), roughness=0.30, metallic=0.22)
    mats["WL_Sign_JamesGuy"] = _new_alpha_sign_mat("WL_Sign_JamesGuy", _load_packed_image(tex_dir, "wl_sign_james_guy.png"), roughness=0.32, metallic=0.25)
    sign_specs = [
        ("WL_Sign_MainEnt", "wl_sign_main_entrance.png", 0.0),
        ("WL_Sign_Marquee", "wl_sign_marquee.png", 1.2),
        ("WL_Sign_Pride", "wl_sign_red_devil_pride.png", 0.0),
        ("WL_Sign_Swim", "wl_sign_wl_swimming.png", 0.0),
        ("WL_Sign_USFlag", "wl_sign_us_flag.png", 0.0),
        ("WL_Sign_PAC", "wl_sign_pac_lobby.png", 0.0),
        ("WL_Sign_Servery", "wl_sign_cafeteria_servery.png", 0.0),
        ("WL_Sign_Scoreboard", "wl_sign_gym_scoreboard.png", 1.8),
        ("WL_Sign_Board", "wl_sign_classroom_board.png", 0.0),
        ("WL_Sign_Exit", "wl_sign_exit.png", 2.4),
        ("WL_Sign_Playbill", "wl_sign_playbill.png", 0.0),
        ("WL_Sign_Banner", "wl_sign_banner_champ.png", 0.0),
        ("WL_Sign_Stem", "wl_sign_stem_screen.png", 1.15),
        ("WL_Sign_Mural", "wl_sign_learning_mural.png", 0.0),
    ]
    for key, fn, emit in sign_specs:
        mats[key] = _new_sign_mat(key, _load_packed_image(tex_dir, fn), emit_strength=emit)
    return mats
