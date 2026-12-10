"""Photo-matched procedural & 21 packed-image materials for Rank 229: West Lafayette Intermediate School r02."""
import bpy
from wlis_config import TEX_DIR, THETA


def _base_bsdf(name, color, rough=0.55, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _world_uv_rot(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp


def _brick_mat(name, col1, col2, mortar, scale=1.0, brick_w=0.22, row_h=0.072, rough=0.82):
    m, nt, bsdf, _ = _base_bsdf(name, col1, rough=rough)
    mp = _world_uv_rot(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = brick_w
    brk.inputs["Row Height"].default_value = row_h
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _wood_grain_mat(name, col_a, col_b, scale_u=1.2, scale_v=14.0, rough=0.34, coat=0.20):
    m, nt, bsdf, _ = _base_bsdf(name, col_a, rough=rough, coat=coat)
    mp = _world_uv_rot(nt)
    mp.inputs["Scale"].default_value = (scale_u, scale_v, scale_u)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _noise_mat(name, col_a, col_b, scale=8.0, rough=0.72, bump_str=0.06, metal=0.0):
    m, nt, bsdf, _ = _base_bsdf(name, col_a, rough=rough, metal=metal)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if bump_str > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _striped_carpet_mat(name, col_a, col_b, rough=0.90):
    m, nt, bsdf, _ = _base_bsdf(name, col_a, rough=rough)
    mp = _world_uv_rot(nt)
    mp.inputs["Scale"].default_value = (4.5, 0.35, 1.0)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 2.6
    wv.inputs["Distortion"].default_value = 0.45
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _single_sheet_clear_glass(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.78, 0.88, 0.96, 1.0)
    glossy.inputs["Roughness"].default_value = 0.03
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix_ext.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_ext.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_bf.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _kalwall_translucent_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.35
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.20
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.92, 0.95, 0.98, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _img_mat(name, filename, rough=0.45, alpha=False, emit=0.0, tile=1.0, coat=0.0):
    m, nt, bsdf, out = _base_bsdf(name, (1.0, 1.0, 1.0), rough=rough, coat=coat)
    img_path = str(TEX_DIR / filename)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    if tile != 1.0:
        mp = _world_uv_rot(nt)
        mp.inputs["Scale"].default_value = (tile, tile, 1.0)
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


def build_materials():
    mats = {}
    # Richer warm Indiana red-brown brick (even under direct East sun!), pale limestone, crimson steel & silver metal
    mats["brick_ext"] = _brick_mat(
        "WLIS_Brick_Ext", (0.195, 0.062, 0.040), (0.125, 0.038, 0.024), (0.44, 0.41, 0.37),
        scale=1.0, brick_w=0.22, row_h=0.072, rough=0.84
    )
    mats["brick_accent"] = _brick_mat(
        "WLIS_Brick_Accent", (0.165, 0.052, 0.033), (0.105, 0.032, 0.020), (0.42, 0.39, 0.35),
        scale=1.0, brick_w=0.22, row_h=0.072, rough=0.82
    )
    mats["limestone"] = _noise_mat("WLIS_Limestone", (0.68, 0.64, 0.56), (0.60, 0.56, 0.48), scale=6.0, rough=0.74, bump_str=0.06)
    mats["cast_stone"] = _noise_mat("WLIS_CastStone_Base", (0.36, 0.34, 0.32), (0.29, 0.28, 0.26), scale=9.0, rough=0.82, bump_str=0.09)
    mats["bollard_dark"] = _noise_mat("WLIS_Bollard_Dark", (0.16, 0.16, 0.17), (0.11, 0.11, 0.12), scale=12.0, rough=0.78, bump_str=0.08)
    mats["crimson_steel"] = _base_bsdf("WLIS_Crimson_Steel", (0.44, 0.016, 0.022), rough=0.34, metal=0.42, coat=0.25)[0]
    mats["silver_metal"] = _noise_mat("WLIS_Silver_Metal", (0.50, 0.53, 0.57), (0.43, 0.46, 0.50), scale=18.0, rough=0.32, bump_str=0.03, metal=0.68)
    mats["spandrel_gray"] = _noise_mat("WLIS_Spandrel_Gray", (0.56, 0.58, 0.61), (0.50, 0.52, 0.55), scale=14.0, rough=0.38, bump_str=0.02, metal=0.45)
    mats["alum_frame"] = _base_bsdf("WLIS_Alum_Frame", (0.68, 0.70, 0.72), rough=0.26, metal=0.82)[0]
    mats["dark_metal"] = _base_bsdf("WLIS_Dark_Metal", (0.11, 0.12, 0.14), rough=0.36, metal=0.65)[0]
    mats["chrome"] = _base_bsdf("WLIS_Chrome", (0.86, 0.88, 0.90), rough=0.10, metal=0.96)[0]
    mats["tpo_roof"] = _noise_mat("WLIS_TPO_Roof", (0.76, 0.78, 0.80), (0.70, 0.72, 0.74), scale=4.0, rough=0.68, bump_str=0.03)
    mats["glass_clear"] = _single_sheet_clear_glass("WLIS_Glass_Clear")
    mats["kalwall"] = _kalwall_translucent_mat("WLIS_Kalwall_Translucent")

    # Interior architecture, CMU, acoustic panels, terrazzo & millwork
    mats["wall_white"] = _noise_mat("WLIS_Wall_White", (0.87, 0.86, 0.83), (0.83, 0.82, 0.79), scale=12.0, rough=0.84, bump_str=0.02)
    mats["wall_cream"] = _noise_mat("WLIS_Wall_Cream", (0.80, 0.76, 0.68), (0.75, 0.71, 0.63), scale=12.0, rough=0.84, bump_str=0.02)
    mats["wall_cmu"] = _brick_mat("WLIS_Wall_CMU", (0.86, 0.85, 0.82), (0.82, 0.81, 0.78), (0.72, 0.71, 0.68), scale=1.0, brick_w=0.40, row_h=0.20, rough=0.86)
    mats["wall_cmu_cream"] = _brick_mat("WLIS_Wall_CMU_Cream", (0.76, 0.72, 0.64), (0.72, 0.68, 0.60), (0.64, 0.60, 0.53), scale=1.0, brick_w=0.40, row_h=0.20, rough=0.86)
    mats["pilaster_gray"] = _noise_mat("WLIS_Pilaster_Gray", (0.58, 0.59, 0.60), (0.52, 0.53, 0.54), scale=10.0, rough=0.72, bump_str=0.03)
    mats["acoustic_charcoal"] = _noise_mat("WLIS_Acoustic_Charcoal", (0.20, 0.21, 0.23), (0.16, 0.17, 0.19), scale=28.0, rough=0.92, bump_str=0.06)
    mats["wall_crimson"] = _base_bsdf("WLIS_Wall_Crimson", (0.52, 0.028, 0.036), rough=0.62)[0]
    mats["wall_charcoal"] = _base_bsdf("WLIS_Wall_Charcoal", (0.14, 0.15, 0.17), rough=0.72)[0]
    mats["act_ceiling"] = _brick_mat("WLIS_ACT_Ceiling", (0.88, 0.88, 0.87), (0.86, 0.86, 0.85), (0.70, 0.71, 0.72), scale=1.0, brick_w=0.61, row_h=0.61, rough=0.88)
    mats["truss_gray"] = _base_bsdf("WLIS_Truss_Gray", (0.74, 0.75, 0.76), rough=0.42, metal=0.42)[0]
    mats["terrazzo"] = _noise_mat("WLIS_Terrazzo", (0.74, 0.73, 0.70), (0.64, 0.63, 0.60), scale=28.0, rough=0.22, bump_str=0.01)
    mats["terrazzo_dark"] = _noise_mat("WLIS_Terrazzo_Dark", (0.18, 0.19, 0.21), (0.14, 0.15, 0.17), scale=28.0, rough=0.22, bump_str=0.01)
    mats["carpet_charcoal"] = _striped_carpet_mat("WLIS_Carpet_Charcoal", (0.14, 0.15, 0.17), (0.22, 0.23, 0.26), rough=0.92)
    mats["birch_wood"] = _wood_grain_mat("WLIS_Birch_Wood", (0.68, 0.54, 0.36), (0.58, 0.44, 0.28), scale_u=0.8, scale_v=8.0, rough=0.34, coat=0.18)
    mats["oak_wood"] = _wood_grain_mat("WLIS_Oak_Wood", (0.56, 0.40, 0.23), (0.46, 0.32, 0.17), scale_u=0.8, scale_v=8.0, rough=0.36, coat=0.16)
    mats["maple_court"] = _wood_grain_mat("WLIS_Maple_Court", (0.72, 0.55, 0.32), (0.62, 0.45, 0.24), scale_u=0.45, scale_v=12.0, rough=0.20, coat=0.45)
    mats["violin_wood"] = _wood_grain_mat("WLIS_Violin_Wood", (0.44, 0.16, 0.04), (0.28, 0.09, 0.02), scale_u=1.5, scale_v=10.0, rough=0.14, coat=0.68)
    mats["epoxy_lab"] = _base_bsdf("WLIS_Epoxy_Lab", (0.10, 0.11, 0.12), rough=0.26, coat=0.22)[0]
    mats["subway_tile"] = _brick_mat("WLIS_Subway_Tile", (0.89, 0.90, 0.90), (0.86, 0.87, 0.88), (0.62, 0.64, 0.66), scale=1.0, brick_w=0.20, row_h=0.10, rough=0.18)
    mats["restroom_floor"] = _brick_mat("WLIS_Restroom_Floor", (0.48, 0.50, 0.52), (0.44, 0.46, 0.48), (0.32, 0.34, 0.36), scale=1.0, brick_w=0.30, row_h=0.30, rough=0.42)
    mats["porcelain"] = _base_bsdf("WLIS_Porcelain", (0.94, 0.94, 0.93), rough=0.10, coat=0.45)[0]
    mats["mirror"] = _base_bsdf("WLIS_Mirror", (0.95, 0.96, 0.98), rough=0.02, metal=0.98)[0]

    # Furniture, curtains, athletic pads & luminaires
    mats["fabric_red"] = _noise_mat("WLIS_Fabric_Red", (0.58, 0.032, 0.042), (0.46, 0.024, 0.032), scale=35.0, rough=0.88, bump_str=0.04)
    mats["fabric_charcoal"] = _noise_mat("WLIS_Fabric_Charcoal", (0.16, 0.17, 0.19), (0.12, 0.13, 0.15), scale=35.0, rough=0.88, bump_str=0.04)
    mats["fabric_blue"] = _noise_mat("WLIS_Fabric_Blue", (0.10, 0.34, 0.58), (0.08, 0.26, 0.48), scale=35.0, rough=0.86, bump_str=0.04)
    mats["stage_curtain"] = _noise_mat("WLIS_Stage_Curtain", (0.09, 0.10, 0.12), (0.06, 0.07, 0.09), scale=25.0, rough=0.92, bump_str=0.05)
    mats["pad_red"] = _base_bsdf("WLIS_Pad_Red", (0.60, 0.028, 0.036), rough=0.36, coat=0.14)[0]
    mats["hoop_orange"] = _base_bsdf("WLIS_Hoop_Orange", (0.85, 0.22, 0.02), rough=0.30, metal=0.35)[0]
    mats["book_blue"] = _base_bsdf("WLIS_Book_Blue", (0.10, 0.24, 0.52), rough=0.62)[0]
    mats["book_gold"] = _base_bsdf("WLIS_Book_Gold", (0.74, 0.54, 0.10), rough=0.62)[0]
    mats["book_green"] = _base_bsdf("WLIS_Book_Green", (0.12, 0.42, 0.22), rough=0.62)[0]
    mats["white_paint"] = _base_bsdf("WLIS_White_Paint", (0.93, 0.93, 0.92), rough=0.38)[0]
    mats["light_panel"] = _base_bsdf("WLIS_Light_Panel", (0.98, 0.97, 0.94), rough=0.15)[0]
    mats["light_panel"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.97, 0.92, 1.0)
    mats["light_panel"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2

    # Site, courtyard & organic foliage
    mats["asphalt"] = _noise_mat("WLIS_Asphalt", (0.068, 0.072, 0.078), (0.048, 0.052, 0.058), scale=18.0, rough=0.88, bump_str=0.06)
    mats["concrete"] = _noise_mat("WLIS_Concrete", (0.54, 0.53, 0.50), (0.46, 0.45, 0.42), scale=10.0, rough=0.82, bump_str=0.05)
    mats["grass"] = _noise_mat("WLIS_Grass", (0.095, 0.185, 0.048), (0.058, 0.125, 0.028), scale=2.2, rough=0.94, bump_str=0.12)
    mats["mulch"] = _noise_mat("WLIS_Mulch", (0.095, 0.058, 0.036), (0.065, 0.040, 0.025), scale=22.0, rough=0.94, bump_str=0.12)
    mats["bark"] = _noise_mat("WLIS_Bark", (0.11, 0.080, 0.055), (0.075, 0.052, 0.035), scale=16.0, rough=0.92, bump_str=0.14)
    mats["leaf_a"] = _base_bsdf("WLIS_Leaf_A", (0.055, 0.165, 0.036), rough=0.62)[0]
    mats["leaf_b"] = _base_bsdf("WLIS_Leaf_B", (0.092, 0.225, 0.054), rough=0.60)[0]
    mats["shade_sail"] = _base_bsdf("WLIS_Shade_Sail", (0.91, 0.90, 0.87), rough=0.72)[0]
    mats["play_blue"] = _base_bsdf("WLIS_Play_Blue", (0.09, 0.34, 0.66), rough=0.36)[0]
    mats["play_yellow"] = _base_bsdf("WLIS_Play_Yellow", (0.88, 0.68, 0.06), rough=0.36)[0]

    # All 21 packed 2x-supersampled TrueType RGBA textures!
    mats["tex_entry_letters"] = _img_mat("WLIS_Tex_EntryLetters", "tex_wlis_entry_letters.png", rough=0.32, alpha=True)
    mats["tex_us_flag"] = _img_mat("WLIS_Tex_USFlag", "tex_wlis_us_flag.png", rough=0.82)
    mats["tex_office_plaque"] = _img_mat("WLIS_Tex_OfficePlaque", "tex_wlis_office_plaque.png", rough=0.38)
    mats["tex_media_mural"] = _img_mat("WLIS_Tex_MediaMural", "tex_wlis_media_mural.png", rough=0.55, emit=0.18)
    mats["tex_gym_troyer"] = _img_mat("WLIS_Tex_GymTroyer", "tex_wlis_gym_troyer.png", rough=0.48, alpha=True)
    mats["tex_gym_court"] = _img_mat("WLIS_Tex_GymCourt", "tex_wlis_gym_court.png", rough=0.18, coat=0.55)
    mats["tex_scoreboard"] = _img_mat("WLIS_Tex_Scoreboard", "tex_wlis_scoreboard.png", rough=0.25, emit=0.85)
    mats["tex_cafe_vct"] = _img_mat("WLIS_Tex_CafeVCT", "tex_wlis_cafe_vct.png", rough=0.30, tile=0.24)
    mats["tex_cafe_vct_main"] = _img_mat("WLIS_Tex_CafeVCTMain", "tex_wlis_cafe_vct_main.png", rough=0.28, tile=0.26)
    mats["tex_stem_vct"] = _img_mat("WLIS_Tex_StemVCT", "tex_wlis_stem_vct.png", rough=0.30, tile=0.25)
    mats["tex_orch_carpet"] = _img_mat("WLIS_Tex_OrchCarpet", "tex_wlis_orch_carpet.png", rough=0.90, tile=0.32)
    mats["tex_media_carpet"] = _img_mat("WLIS_Tex_MediaCarpet", "tex_wlis_media_carpet.png", rough=0.90, tile=0.38)
    mats["tex_class_board"] = _img_mat("WLIS_Tex_ClassBoard", "tex_wlis_class_board.png", rough=0.22)
    mats["tex_world_map"] = _img_mat("WLIS_Tex_WorldMap", "tex_wlis_world_map.png", rough=0.52)
    mats["tex_stem_board"] = _img_mat("WLIS_Tex_StemBoard", "tex_wlis_stem_board.png", rough=0.22)
    mats["tex_violin_banner"] = _img_mat("WLIS_Tex_ViolinBanner", "tex_wlis_violin_banner.png", rough=0.58)
    mats["tex_cafe_menu"] = _img_mat("WLIS_Tex_CafeMenu", "tex_wlis_cafe_menu.png", rough=0.35)
    mats["tex_chromebook"] = _img_mat("WLIS_Tex_Chromebook", "tex_wlis_chromebook.png", rough=0.18, emit=0.45)
    mats["tex_exit_sign"] = _img_mat("WLIS_Tex_ExitSign", "tex_wlis_exit_sign.png", rough=0.25, emit=1.10)
    mats["tex_wall_clock"] = _img_mat("WLIS_Tex_WallClock", "tex_wlis_wall_clock.png", rough=0.30, alpha=True)
    mats["tex_media_rug"] = _img_mat("WLIS_Tex_MediaRug", "tex_wlis_media_rug.png", rough=0.92)
    return mats
