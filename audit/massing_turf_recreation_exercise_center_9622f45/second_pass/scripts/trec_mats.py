"""Procedural PBR + packed RGBA image materials for Rank 167 TREC."""
from pathlib import Path
import bpy

TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _simple_pbr(name, color, rough=0.55, metal=0.0, spec=0.5, noise_scale=0.0, bump_str=0.0, emit=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    m.diffuse_color = (*color[:3], 1.0)
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        c0 = tuple(max(0.0, v * 0.86) for v in color[:3]) + (1.0,)
        c1 = tuple(min(1.0, v * 1.12) for v in color[:3]) + (1.0,)
        ramp.color_ramp.elements[0].color = c0
        ramp.color_ramp.elements[1].color = c1
        nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if bump_str > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _brick_mat(name, vertical=False):
    m, nt, bsdf, _ = _new_mat(name)
    m.diffuse_color = (0.31, 0.13, 0.09, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    if vertical:
        mp.inputs["Rotation"].default_value = (0.0, 0.0, 1.5707963)
        mp.inputs["Scale"].default_value = (1.6, 1.6, 1.0)
    else:
        mp.inputs["Scale"].default_value = (1.15, 1.15, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0 if vertical else 0.5
    brk.inputs["Color1"].default_value = (0.145, 0.032, 0.018, 1.0)
    brk.inputs["Color2"].default_value = (0.032, 0.014, 0.012, 1.0)
    brk.inputs["Mortar"].default_value = (0.20, 0.18, 0.15, 1.0)
    brk.inputs["Scale"].default_value = 4.2
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = -0.15
    brk.inputs["Brick Width"].default_value = 0.65
    brk.inputs["Row Height"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])

    # Subtle macro weathering variation
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.35
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.28
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.72, 0.70, 0.68, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 0.99, 0.98, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.84
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.45
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _ribbed_metal_mat(name, base_col, rib_scale=14.0, rough=0.42, metal=0.22, bump_str=0.32, horiz=False):
    m, nt, bsdf, _ = _new_mat(name)
    m.diffuse_color = (*base_col, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y" if horiz else "X"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = rib_scale
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0 = tuple(max(0.0, v * 0.62) for v in base_col) + (1.0,)
    c1 = tuple(min(1.0, v * 1.08) for v in base_col) + (1.0,)
    ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].color = c1
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.032
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _tile_grid_mat(name, col1, col2, mortar, scale=3.2, rough=0.30):
    """Procedural ceramic tile grid with subtle grout joints and glossy sheen."""
    m, nt, bsdf, _ = _new_mat(name)
    m.diffuse_color = (*col1, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.10
    brk.inputs["Brick Width"].default_value = 0.50
    brk.inputs["Row Height"].default_value = 0.50
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _glass_backfacing_mat(name, tint=(0.68, 0.78, 0.88), refl_mix=0.28):
    """Single-sheet architectural glazing using Backfacing so daylight enters cleanly with exterior sheen."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*tint, 0.35)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)

    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (*tint, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04

    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = refl_mix

    front_mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Facing"], front_mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], front_mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], front_mix.inputs[2])

    # Backfacing -> pure transparent so interior daylight & reverse view stay crystal clear
    back_mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], back_mix.inputs["Fac"])
    nt.links.new(front_mix.outputs["Shader"], back_mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], back_mix.inputs[2])

    # Shadow rays -> pure transparent so Cycles sunlight pours through clerestory & NE curtain wall!
    lp = nt.nodes.new("ShaderNodeLightPath")
    sh_mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], sh_mix.inputs["Fac"])
    nt.links.new(back_mix.outputs["Shader"], sh_mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], sh_mix.inputs[2])

    nt.links.new(sh_mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _image_mat(name, filename, rough=0.65, emit=0.0, bump_noise=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    img_path = (TEX_DIR / filename).resolve()
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if bump_noise > 0.0:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 95.0
        ns.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_noise
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials():
    """Build and return dictionary of all TREC exterior, interior, and packed-texture materials."""
    mats = {}
    # Exterior masonry & cladding (calibrated linear-RGB albedos matching sv_01..sv_11!)
    mats["brick"] = _brick_mat("Mat_Brick_Purdue", vertical=False)
    mats["brick_soldier"] = _brick_mat("Mat_Brick_Soldier", vertical=True)
    mats["metal_cream"] = _ribbed_metal_mat("Mat_MetalPanel_Cream", (0.42, 0.41, 0.34), rib_scale=8.0, rough=0.46, metal=0.18, bump_str=0.85)
    mats["roof_seam"] = _ribbed_metal_mat("Mat_Roof_StandingSeam", (0.56, 0.58, 0.58), rib_scale=6.0, rough=0.34, metal=0.45, bump_str=0.30)
    mats["canopy_acm"] = _simple_pbr("Mat_Canopy_ACM", (0.56, 0.57, 0.56), rough=0.30, metal=0.48)
    mats["alum_silver"] = _simple_pbr("Mat_Alum_Silver", (0.52, 0.54, 0.56), rough=0.26, metal=0.84)
    mats["downspout_white"] = _simple_pbr("Mat_Downspout_White", (0.66, 0.66, 0.63), rough=0.38, metal=0.15)
    mats["metal_dark"] = _simple_pbr("Mat_Metal_Dark", (0.06, 0.06, 0.07), rough=0.42, metal=0.65)
    mats["louver_gray"] = _ribbed_metal_mat("Mat_Louver_Gray", (0.11, 0.12, 0.13), rib_scale=30.0, rough=0.45, metal=0.55, bump_str=0.60, horiz=True)
    mats["door_maroon"] = _simple_pbr("Mat_Door_Maroon", (0.15, 0.022, 0.022), rough=0.42, metal=0.18)
    mats["door_white"] = _ribbed_metal_mat("Mat_Door_White", (0.72, 0.72, 0.70), rib_scale=4.0, rough=0.38, metal=0.12, bump_str=0.28, horiz=True)
    mats["bollard_yellow"] = _simple_pbr("Mat_Bollard_Yellow", (0.76, 0.54, 0.03), rough=0.34, metal=0.22)
    mats["red_fdc"] = _simple_pbr("Mat_Red_FDC", (0.48, 0.035, 0.03), rough=0.30, metal=0.45)
    mats["transformer_gray"] = _simple_pbr("Mat_Transformer_Gray", (0.24, 0.26, 0.25), rough=0.50, metal=0.35)
    mats["stainless"] = _simple_pbr("Mat_Stainless", (0.64, 0.66, 0.68), rough=0.20, metal=0.92)

    # Single-sheet Backfacing glazing
    mats["glass_curtain"] = _glass_backfacing_mat("Mat_Glass_Curtain", tint=(0.30, 0.48, 0.74), refl_mix=0.40)
    mats["glass_interior"] = _glass_backfacing_mat("Mat_Glass_Interior", tint=(0.76, 0.84, 0.90), refl_mix=0.16)

    # Site & organic landscaping
    mats["concrete"] = _simple_pbr("Mat_Concrete_Apron", (0.36, 0.34, 0.30), rough=0.84, noise_scale=3.5, bump_str=0.14)
    mats["gravel"] = _simple_pbr("Mat_Gravel_Splash", (0.20, 0.19, 0.18), rough=0.94, noise_scale=42.0, bump_str=0.65)
    mats["grass"] = _simple_pbr("Mat_Grass_Lawn", (0.075, 0.155, 0.038), rough=0.90, noise_scale=8.0, bump_str=0.18)
    mats["mulch"] = _simple_pbr("Mat_Mulch_Dark", (0.055, 0.032, 0.018), rough=0.96, noise_scale=28.0, bump_str=0.42)
    mats["shrub_leaf"] = _simple_pbr("Mat_Shrub_Foliage", (0.045, 0.145, 0.024), rough=0.66, noise_scale=14.0, bump_str=0.16)
    mats["shrub_wood"] = _simple_pbr("Mat_Shrub_Wood", (0.10, 0.06, 0.03), rough=0.88)

    # Interior architecture & finishes
    mats["int_cmu"] = _simple_pbr("Mat_Int_CMU_Cream", (0.60, 0.57, 0.50), rough=0.78, noise_scale=4.0, bump_str=0.07)
    mats["int_liner"] = _ribbed_metal_mat("Mat_Int_Liner_Pale", (0.64, 0.63, 0.58), rib_scale=10.0, rough=0.58, metal=0.12, bump_str=0.22)
    mats["int_roof_liner"] = _simple_pbr("Mat_Int_RoofLiner_White", (0.78, 0.78, 0.76), rough=0.82, noise_scale=1.5, bump_str=0.05)
    mats["steel_truss"] = _simple_pbr("Mat_Steel_Truss", (0.52, 0.54, 0.56), rough=0.40, metal=0.50)
    mats["pad_charcoal"] = _simple_pbr("Mat_Pad_Charcoal", (0.045, 0.045, 0.052), rough=0.62)
    mats["pad_white"] = _simple_pbr("Mat_Pad_White", (0.72, 0.72, 0.69), rough=0.52)
    mats["hvac_galv"] = _simple_pbr("Mat_HVAC_Galv", (0.48, 0.50, 0.52), rough=0.32, metal=0.80, noise_scale=5.0, bump_str=0.04)
    mats["turf_apron"] = _simple_pbr("Mat_Turf_Apron", (0.025, 0.115, 0.035), rough=0.88, noise_scale=85.0, bump_str=0.16)
    mats["terrazzo"] = _tile_grid_mat("Mat_Floor_Terrazzo", (0.39, 0.38, 0.35), (0.36, 0.35, 0.32), (0.22, 0.21, 0.19), scale=1.2, rough=0.24)
    mats["tile_floor"] = _tile_grid_mat("Mat_Floor_Tile", (0.36, 0.37, 0.36), (0.31, 0.32, 0.31), (0.18, 0.18, 0.18), scale=3.2, rough=0.32)
    mats["conc_sealed"] = _simple_pbr("Mat_Floor_Concrete", (0.26, 0.27, 0.26), rough=0.42, noise_scale=6.0, bump_str=0.05)
    mats["drywall"] = _simple_pbr("Mat_Wall_Drywall", (0.68, 0.66, 0.61), rough=0.76)
    mats["tile_wall"] = _tile_grid_mat("Mat_Wall_Tile", (0.58, 0.60, 0.58), (0.52, 0.54, 0.52), (0.26, 0.27, 0.26), scale=4.5, rough=0.22)
    mats["walnut"] = _simple_pbr("Mat_Wood_Walnut", (0.11, 0.055, 0.026), rough=0.36, noise_scale=8.0, bump_str=0.06)
    mats["oak"] = _simple_pbr("Mat_Wood_Oak", (0.32, 0.19, 0.08), rough=0.40, noise_scale=9.0, bump_str=0.06)
    mats["quartz"] = _simple_pbr("Mat_Quartz_White", (0.78, 0.77, 0.74), rough=0.18)
    mats["porcelain"] = _simple_pbr("Mat_Porcelain", (0.88, 0.88, 0.86), rough=0.10)
    mats["mirror"] = _simple_pbr("Mat_Mirror", (0.88, 0.90, 0.92), rough=0.02, metal=0.98)
    mats["locker_black"] = _simple_pbr("Mat_Locker_Black", (0.045, 0.045, 0.052), rough=0.36, metal=0.45)
    mats["locker_gold"] = _simple_pbr("Mat_Locker_Gold", (0.58, 0.40, 0.10), rough=0.34, metal=0.58)
    mats["stall_charcoal"] = _simple_pbr("Mat_Stall_Charcoal", (0.11, 0.12, 0.14), rough=0.44)
    mats["goal_white"] = _simple_pbr("Mat_Goal_White", (0.86, 0.86, 0.84), rough=0.30, metal=0.20)
    mats["lax_orange"] = _simple_pbr("Mat_Lax_Orange", (0.72, 0.14, 0.02), rough=0.34, metal=0.22)
    mats["cone_orange"] = _simple_pbr("Mat_Cone_Orange", (0.80, 0.18, 0.015), rough=0.42)
    mats["bleacher_alum"] = _simple_pbr("Mat_Bleacher_Alum", (0.56, 0.58, 0.60), rough=0.30, metal=0.80)
    mats["netting_black"] = _simple_pbr("Mat_Netting_Black", (0.03, 0.03, 0.035), rough=0.80)
    mats["led_emissive"] = _simple_pbr("Mat_Emissive_LED", (1.0, 0.98, 0.94), rough=0.20, emit=6.0)

    # Packed RGBA image textures
    mats["tex_turf"] = _image_mat("Mat_Tex_Turf", "trec_turf_field.png", rough=0.88, emit=0.0, bump_noise=0.16)
    mats["tex_scoreboard"] = _image_mat("Mat_Tex_Scoreboard", "trec_scoreboard.png", rough=0.24, emit=1.15)
    mats["tex_banner"] = _image_mat("Mat_Tex_Banner", "trec_banner_boilerup.png", rough=0.55, emit=0.08)
    mats["tex_lobby_welcome"] = _image_mat("Mat_Tex_LobbyWelcome", "trec_lobby_welcome.png", rough=0.35, emit=0.15)
    mats["tex_tv_schedule"] = _image_mat("Mat_Tex_TVSchedule", "trec_tv_schedule.png", rough=0.22, emit=0.95)
    mats["tex_ext_plaque"] = _image_mat("Mat_Tex_ExtPlaque", "trec_ext_plaque.png", rough=0.32, emit=0.0)
    mats["tex_rules"] = _image_mat("Mat_Tex_Rules", "trec_rules_sign.png", rough=0.45, emit=0.0)
    # Use crisp packed schedule/RecWell UI texture on all POS & office monitors (ZERO flat blank blue screens!)
    mats["screen_ui"] = mats["tex_tv_schedule"]
    return mats
