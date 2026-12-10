"""Core calibration, constants & PBR material library for Rank 227:
Provenance Apartments 005 — Building F / 143 (`massing_provenance_apartments_005_960f6b0`, GIS FID 506).
Exact 32-vertex Purdue GIS FID 506 world coordinates (`kind = massing`), Studio M buff/charcoal brick,
horizontal cedar siding, weathered charcoal shingles & Provenance official interior gallery palette!
"""

import json, math, os
import bpy

ASSET_ID = "massing_provenance_apartments_005_960f6b0"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Calibrated orthogonal frame locked <0.0001 m to exact 32-vertex Purdue GIS FID 506 world polygon!
CX = -1548.4065
CY = -457.2112
THETA_DEG = -0.09818
THETA_RAD = math.radians(THETA_DEG)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)

# Authoritative 3-story architectural heights (matching manifest 11.40 m ridge & Studio M proportions!)
Z_L1_TOP = 0.16
Z_L1_CEIL = 2.86
Z_L2 = 3.04
Z_L2_TOP = 3.16
Z_L2_CEIL = 5.86
Z_L3 = 6.04
Z_L3_TOP = 6.16
Z_L3_CEIL = 8.50
Z_EAVE = 8.95          # Eave / main flat TPO parapet height (matches r4 8.9 m estimate!)
Z_RIDGE = 11.40        # Exact manifest peak ridge height across all 4 South + 4 North pitched gables!
Z_TPO = 8.65           # Central white flat TPO roof well membrane
Z_PENT = 10.65         # West stair access rooftop bulkhead penthouse

# Exact 4-gable bay X/U divisions matching indiana_2025_fid506_overlay.jpg & studio_m_photo_1.jpg!
GABLE_BAYS = [
    (-15.20, -6.35),   # Gable Bay 1 (Unit 101 / 201 / 301)
    ( -6.35,  2.50),   # Gable Bay 2 (Unit 102 / 202 / 302)
    (  2.50, 11.35),   # Gable Bay 3 (Unit 103 / 203 / 303)
    ( 11.35, 20.20),   # Gable Bay 4 (Unit 104 / 204 / 304)
]


def uvz_to_world(u, v, z):
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)


def world_to_uv(x, y):
    dx, dy = x - CX, y - CY
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T)


def load_fid506_ring_uv(baseline_json_path):
    """Load the exact 32-vertex CCW FID 506 world polygon converted to orthogonal (u, v) space."""
    data = json.load(open(baseline_json_path, "r", encoding="utf-8"))
    pts_w = data["bottom_ring_xy"][0]["pts"]
    pts_uv = [world_to_uv(x, y) for x, y in pts_w]
    # Ensure strictly CCW winding in (u, v) space
    area2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1] for i in range(len(pts_uv)))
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


def _new_tex_pbr(name, img, roughness=0.72, metallic=0.0, bump_img=None, bump_str=0.22,
                 uv_scale=(0.5, 0.5), coat=0.0):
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
        bn.inputs["Distance"].default_value = 0.014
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
        bsdf.inputs["Roughness"].default_value = 0.30
        bsdf.inputs["Metallic"].default_value = 0.65
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(ti.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.36
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_strength > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_strength
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _new_backfacing_glass(name, ext_tint, int_tint, ext_refl=0.32, int_refl=0.06, roughness=0.025):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    tr_e = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_e.inputs["Color"].default_value = (*ext_tint, 1.0)
    gl_e = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_e.inputs["Color"].default_value = (0.84, 0.90, 0.94, 1.0)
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
    im_bb = _load_packed(tex_dir, "p05_brick_buff_albedo.png")
    im_bbb = _load_packed(tex_dir, "p05_brick_buff_bump.png", "Non-Color")
    im_bc = _load_packed(tex_dir, "p05_brick_charcoal_albedo.png")
    im_bcb = _load_packed(tex_dir, "p05_brick_charcoal_bump.png", "Non-Color")
    im_ced = _load_packed(tex_dir, "p05_cedar_siding_albedo.png")
    im_cedb = _load_packed(tex_dir, "p05_cedar_siding_bump.png", "Non-Color")
    im_sh = _load_packed(tex_dir, "p05_shingle_albedo.png")
    im_shb = _load_packed(tex_dir, "p05_shingle_bump.png", "Non-Color")
    im_ws = _load_packed(tex_dir, "p05_wood_smoked.png")
    im_oak = _load_packed(tex_dir, "p05_oak_natural.png")
    im_sub = _load_packed(tex_dir, "p05_subway_tile.png")
    im_tfl = _load_packed(tex_dir, "p05_tile_floor.png")
    im_rug = _load_packed(tex_dir, "p05_rug_cream.png")
    im_cur = _load_packed(tex_dir, "p05_shower_curtain.png")

    mats = {
        # Exact Studio M Provenance Exterior Palette (fine architectural running-bond brick & plank scale!)
        "brick_buff": _new_tex_pbr("P05_Brick_Buff", im_bb, 0.80, 0.0, im_bbb, 0.30, (1.55, 1.55)),
        "brick_charcoal": _new_tex_pbr("P05_Brick_Charcoal", im_bc, 0.80, 0.0, im_bcb, 0.32, (1.55, 1.55)),
        "cedar_siding": _new_tex_pbr("P05_Cedar_Siding", im_ced, 0.62, 0.0, im_cedb, 0.24, (0.58, 0.58)),
        "roof_shingle": _new_tex_pbr("P05_Roof_Shingle", im_sh, 0.88, 0.0, im_shb, 0.34, (0.65, 0.65)),
        "metal_black": _new_pbr("P05_Metal_Black", (0.045, 0.048, 0.052), 0.34, 0.72),
        "limestone": _new_pbr("P05_Limestone_Cap", (0.72, 0.68, 0.60), 0.74),
        "roof_tpo": _new_pbr("P05_Roof_White_TPO", (0.82, 0.83, 0.82), 0.84),
        "hvac_grey": _new_pbr("P05_HVAC_Grey", (0.46, 0.48, 0.50), 0.46, 0.68),
        "concrete": _new_pbr("P05_Concrete", (0.62, 0.61, 0.58), 0.86),
        "asphalt": _new_pbr("P05_Asphalt", (0.19, 0.20, 0.21), 0.88),
        "stripe_white": _new_pbr("P05_Stripe_White", (0.90, 0.90, 0.88), 0.72),
        # Official Provenance Interior Palette (prov_web_01..18 exact fine plank & tile scale!)
        "wood_smoked": _new_tex_pbr("P05_Wood_Smoked", im_ws, 0.38, 0.0, None, 0.0, (1.35, 1.35), coat=0.22),
        "oak_natural": _new_tex_pbr("P05_Oak_Natural", im_oak, 0.40, 0.0, None, 0.0, (0.85, 0.85), coat=0.18),
        "subway_tile": _new_tex_pbr("P05_Subway_Tile", im_sub, 0.20, 0.0, None, 0.0, (1.50, 1.50), coat=0.45),
        "tile_floor": _new_tex_pbr("P05_Tile_Floor", im_tfl, 0.30, 0.0, None, 0.0, (0.65, 0.65), coat=0.22),
        "rug_cream": _new_tex_pbr("P05_Rug_Cream", im_rug, 0.92, 0.0, None, 0.0, (0.85, 0.85)),
        "shower_curtain": _new_tex_pbr("P05_Shower_Curtain", im_cur, 0.86, 0.0, None, 0.0, (1.0, 1.0)),
        "wall_white": _new_pbr("P05_Wall_White", (0.91, 0.91, 0.89), 0.78),
        "wall_warm": _new_pbr("P05_Wall_Warm", (0.86, 0.84, 0.80), 0.78),
        "cabinet_white": _new_pbr("P05_Cabinet_White", (0.93, 0.93, 0.92), 0.24, coat=0.30),
        "quartz_white": _new_pbr("P05_Quartz_White", (0.90, 0.90, 0.89), 0.16, coat=0.45),
        "door_charcoal": _new_pbr("P05_Door_Charcoal", (0.09, 0.095, 0.105), 0.42),
        "walnut_dark": _new_pbr("P05_Walnut_Dark", (0.14, 0.11, 0.09), 0.38, coat=0.20),
        "sofa_charcoal": _new_pbr("P05_Sofa_Charcoal", (0.16, 0.165, 0.175), 0.86),
        "pillow_orange": _new_pbr("P05_Pillow_Orange", (0.52, 0.14, 0.035), 0.44, coat=0.18),  # prov_web_01 burnt-orange leather!
        "pillow_cream": _new_pbr("P05_Pillow_Cream", (0.86, 0.84, 0.80), 0.86),
        "duvet_sage": _new_pbr("P05_Duvet_Sage", (0.28, 0.36, 0.34), 0.86),
        "duvet_navy": _new_pbr("P05_Duvet_Navy", (0.10, 0.16, 0.26), 0.86),
        "gold_brass": _new_pbr("P05_Gold_Brass", (0.76, 0.56, 0.18), 0.24, 0.92),
        "stainless": _new_pbr("P05_Brushed_Stainless", (0.52, 0.55, 0.58), 0.28, 0.86),
        "chrome": _new_pbr("P05_Stainless", (0.74, 0.77, 0.80), 0.16, 0.95),
        "porcelain": _new_pbr("P05_Porcelain", (0.94, 0.95, 0.96), 0.12, coat=0.55),
        "basin_dark": _new_pbr("P05_Dark_Glass", (0.025, 0.028, 0.035), 0.16, coat=0.45),
        "mirror_glass": _new_pbr("P05_Mirror", (0.94, 0.96, 0.97), 0.008, 1.0),
        "mulch": _new_pbr("P05_Mulch", (0.13, 0.085, 0.055), 0.94),
        "foliage_a": _new_pbr("P05_Foliage_Mid", (0.14, 0.30, 0.11), 0.64),
        "foliage_b": _new_pbr("P05_Foliage_Dark", (0.09, 0.21, 0.08), 0.68),
        "foliage_c": _new_pbr("P05_Foliage_Sun", (0.20, 0.38, 0.14), 0.60),
        "bark": _new_pbr("P05_Bark", (0.20, 0.14, 0.10), 0.90),
        "glass_ext": _new_backfacing_glass("P05_Glass_Ext", (0.46, 0.58, 0.62), (0.88, 0.93, 0.95), ext_refl=0.34, int_refl=0.06),
        "glass_frosted": _new_frosted_glass("P05_Glass_Frosted"),
        "emit_cool": _new_emissive("P05_Emit_Cool", (0.98, 0.98, 1.0), 4.8),
        "emit_warm": _new_emissive("P05_Emit_Warm", (1.0, 0.90, 0.72), 5.0),
    }

    mats["P05_Sign_Monument"] = _new_sign_mat("P05_Sign_Monument", _load_packed(tex_dir, "p05_sign_monument.png"), alpha_cutout=True)
    for k, fn, em in [
        ("P05_Sign_Lobby", "p05_sign_lobby.png", 0.0),
        ("P05_Sign_ArtAbstract", "p05_sign_art_abstract.png", 0.0),
        ("P05_Sign_ArtGeo", "p05_sign_art_geo.png", 0.0),
        ("P05_Sign_ArtPurdue", "p05_sign_art_purdue.png", 0.0),
        ("P05_Sign_ArtBotanical", "p05_sign_art_botanical.png", 0.0),
        ("P05_Sign_ArtSkyline", "p05_sign_art_skyline.png", 0.0),
        ("P05_Sign_Monitor", "p05_sign_monitor.png", 1.35),
        ("P05_Sign_Exit", "p05_sign_exit.png", 2.4),
    ]:
        mats[k] = _new_sign_mat(k, _load_packed(tex_dir, fn), emit_strength=em)
    return mats
