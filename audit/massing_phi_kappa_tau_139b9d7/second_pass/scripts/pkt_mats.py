"""Calibrated linear-RGB PBR materials & 16 packed RGBA textures for Phi Kappa Tau (R213)."""
import os
import bpy

TEX_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "textures"))


def _srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin(r, g, b, a=1.0):
    return (_srgb_to_lin(r), _srgb_to_lin(g), _srgb_to_lin(b), a)


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _pbr(name, col_srgb, rough=0.65, metal=0.0, coat=0.0, bump_scale=0.0, bump_str=0.0, spec=0.45):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = lin(*col_srgb)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if bump_scale > 0.0 and bump_str > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bump_scale
        n.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _brick_mat(name, col1, col2, mortar, scale=6.5, rough=0.78, mortar_sz=0.013, spec=0.35):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = lin(*col1)
    br.inputs["Color2"].default_value = lin(*col2)
    br.inputs["Mortar"].default_value = lin(*mortar)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = mortar_sz
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Brick Width"].default_value = 0.48
    br.inputs["Row Height"].default_value = 0.18
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _img_mat(name, filename, rough=0.45, metal=0.0, coat=0.0, tile=(1.0, 1.0), alpha_cutout=False, emit=0.0, bump_str=0.0, val_mul=1.0, spec=0.40):
    m, nt, bsdf, out = _new_mat(name)
    img_path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tile[0], tile[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    if abs(val_mul - 1.0) > 1e-3:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Value"].default_value = val_mul
        nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha_cutout:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if bump_str > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _glass_arch(name="glass_arch"):
    """Single-sheet Backfacing architectural glass (zero refraction distortion, clean skylight interior!)."""
    m, nt, bsdf, out = _new_mat(name)
    nt.nodes.remove(bsdf)
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.86, 0.91, 0.94, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    mix_front = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix_front.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_front.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_front.inputs[2])
    mix_back = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_back.inputs["Fac"])
    nt.links.new(mix_front.outputs["Shader"], mix_back.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_back.inputs[2])
    nt.links.new(mix_back.outputs["Shader"], out.inputs["Surface"])
    return m


def _glass_frosted(name="glass_frosted"):
    """Milky translucent privacy glass for all restroom exterior windows."""
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = lin(0.90, 0.93, 0.94)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.35
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = 0.92
    return m


def _emissive(name, col_srgb, strength=6.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = lin(*col_srgb)
    bsdf.inputs["Emission Color"].default_value = lin(*col_srgb)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def build_materials():
    mats = {}
    # Exterior Masonry & Cladding (photo-matched to pkt_house_416_chauncey.png & gsv_01..06!)
    mats["brick_red"] = _brick_mat("pkt_brick_red", (0.41, 0.14, 0.09), (0.32, 0.10, 0.07), (0.48, 0.44, 0.40), scale=5.8, rough=0.86, mortar_sz=0.011, spec=0.18)
    mats["brick_tan"] = _brick_mat("pkt_brick_tan", (0.68, 0.56, 0.39), (0.58, 0.47, 0.32), (0.62, 0.57, 0.49), scale=5.8, rough=0.82, mortar_sz=0.011, spec=0.18)
    mats["cmu_plinth"] = _img_mat("pkt_cmu_plinth", "pkt_cmu_plinth.png", rough=0.88, tile=(1.5, 1.5), bump_str=0.28, val_mul=0.85, spec=0.15)
    mats["clapboard_grey"] = _img_mat("pkt_clapboard_grey", "pkt_clapboard_siding.png", rough=0.74, tile=(1.0, 1.35), bump_str=0.26, val_mul=0.72, spec=0.14)
    mats["limestone_white"] = _pbr("pkt_limestone_white", (0.85, 0.84, 0.80), rough=0.74, bump_scale=18.0, bump_str=0.06, spec=0.18)
    mats["white_trim"] = _pbr("pkt_white_trim", (0.90, 0.90, 0.88), rough=0.48, spec=0.22)
    mats["shingle_roof"] = _brick_mat("pkt_shingle_roof", (0.09, 0.10, 0.11), (0.06, 0.07, 0.08), (0.03, 0.03, 0.04), scale=5.0, rough=0.95, mortar_sz=0.016, spec=0.04)
    mats["wrought_iron"] = _pbr("pkt_wrought_iron", (0.10, 0.11, 0.12), rough=0.38, metal=0.82)
    mats["galv_metal"] = _pbr("pkt_galv_metal", (0.62, 0.64, 0.66), rough=0.36, metal=0.88)
    mats["tan_gutter"] = _pbr("pkt_tan_gutter", (0.76, 0.72, 0.64), rough=0.45, metal=0.25)
    mats["mahogany_wood"] = _pbr("pkt_mahogany_wood", (0.28, 0.13, 0.08), rough=0.34, coat=0.35)
    mats["oak_wood"] = _pbr("pkt_oak_wood", (0.54, 0.36, 0.19), rough=0.42, coat=0.18)
    mats["dark_wood"] = _pbr("pkt_dark_wood", (0.20, 0.14, 0.10), rough=0.44)
    mats["brass_metal"] = _pbr("pkt_brass_metal", (0.78, 0.62, 0.26), rough=0.26, metal=0.92)
    mats["bronze_metal"] = _pbr("pkt_bronze_metal", (0.30, 0.23, 0.16), rough=0.34, metal=0.85)
    mats["chrome_metal"] = _pbr("pkt_chrome_metal", (0.86, 0.88, 0.90), rough=0.14, metal=0.98)
    mats["stainless"] = _pbr("pkt_stainless", (0.74, 0.76, 0.78), rough=0.26, metal=0.92)
    mats["mirror_glass"] = _pbr("pkt_mirror_glass", (0.94, 0.96, 0.97), rough=0.03, metal=0.98)

    # Glass
    mats["glass_arch"] = _glass_arch("pkt_glass_arch")
    mats["glass_frosted"] = _glass_frosted("pkt_glass_frosted")

    # Site & Landscaping
    mats["lawn_grass"] = _pbr("pkt_lawn_grass", (0.22, 0.38, 0.16), rough=0.92, bump_scale=20.0, bump_str=0.14)
    mats["concrete_walk"] = _pbr("pkt_concrete_walk", (0.70, 0.69, 0.66), rough=0.82, bump_scale=16.0, bump_str=0.08)
    mats["asphalt_lot"] = _pbr("pkt_asphalt_lot", (0.22, 0.23, 0.25), rough=0.88, bump_scale=32.0, bump_str=0.16)
    mats["mulch_red"] = _pbr("pkt_mulch_red", (0.34, 0.16, 0.11), rough=0.95, bump_scale=34.0, bump_str=0.26)
    mats["tree_bark"] = _pbr("pkt_tree_bark", (0.28, 0.22, 0.17), rough=0.92, bump_scale=18.0, bump_str=0.28)
    mats["foliage_dark"] = _pbr("pkt_foliage_dark", (0.12, 0.25, 0.09), rough=0.86, spec=0.06)
    mats["foliage_mid"] = _pbr("pkt_foliage_mid", (0.17, 0.34, 0.12), rough=0.84, spec=0.06)
    mats["foliage_light"] = _pbr("pkt_foliage_light", (0.23, 0.42, 0.15), rough=0.84, spec=0.06)
    mats["foliage_blossom"] = _pbr("pkt_foliage_blossom", (0.80, 0.56, 0.62), rough=0.82, spec=0.06)

    # Interior Finishes
    mats["plaster_warm"] = _pbr("pkt_plaster_warm", (0.89, 0.86, 0.80), rough=0.78)
    mats["plaster_sage"] = _pbr("pkt_plaster_sage", (0.76, 0.80, 0.76), rough=0.78)
    mats["ceiling_white"] = _pbr("pkt_ceiling_white", (0.93, 0.93, 0.91), rough=0.84)
    mats["oak_floor"] = _img_mat("pkt_oak_floor", "pkt_oak_planks.png", rough=0.40, tile=(0.8, 0.8), bump_str=0.08)
    mats["ceramic_floor"] = _img_mat("pkt_ceramic_floor", "pkt_ceramic_floor.png", rough=0.38, tile=(1.5, 1.5), bump_str=0.10)
    mats["kitchen_tile"] = _brick_mat("pkt_kitchen_tile", (0.46, 0.21, 0.15), (0.42, 0.19, 0.14), (0.26, 0.22, 0.20), scale=6.0, rough=0.50, mortar_sz=0.022, spec=0.30)
    mats["subway_tile"] = _brick_mat("pkt_subway_tile", (0.94, 0.94, 0.93), (0.91, 0.92, 0.91), (0.68, 0.70, 0.72), scale=7.5, rough=0.24)
    mats["carpet_corr"] = _pbr("pkt_carpet_corr", (0.34, 0.16, 0.17), rough=0.92, bump_scale=40.0, bump_str=0.08)
    mats["carpet_dorm"] = _pbr("pkt_carpet_dorm", (0.46, 0.44, 0.40), rough=0.92, bump_scale=36.0, bump_str=0.08)
    mats["rug_persian"] = _pbr("pkt_rug_persian", (0.50, 0.14, 0.15), rough=0.90)
    mats["granite_counter"] = _pbr("pkt_granite_counter", (0.26, 0.27, 0.28), rough=0.22, coat=0.40, bump_scale=35.0, bump_str=0.03)
    mats["porcelain_white"] = _pbr("pkt_porcelain_white", (0.95, 0.96, 0.96), rough=0.14, coat=0.55)
    mats["limestone_hearth"] = _brick_mat("pkt_limestone_hearth", (0.76, 0.72, 0.65), (0.68, 0.64, 0.57), (0.56, 0.54, 0.49), scale=3.6, rough=0.76)
    mats["firebox_dark"] = _pbr("pkt_firebox_dark", (0.09, 0.08, 0.08), rough=0.92)
    mats["charred_log"] = _pbr("pkt_charred_log", (0.14, 0.10, 0.08), rough=0.94, bump_scale=24.0, bump_str=0.25)
    mats["fireplace_glow"] = _emissive("pkt_fireplace_glow", (1.0, 0.42, 0.08), strength=14.0)
    mats["warm_led"] = _emissive("pkt_warm_led", (1.0, 0.95, 0.84), strength=9.0)

    # Upholstery, Bedding & Rec Accents
    mats["upholstery_crimson"] = _pbr("pkt_upholstery_crimson", (0.52, 0.11, 0.14), rough=0.84)
    mats["upholstery_navy"] = _pbr("pkt_upholstery_navy", (0.14, 0.20, 0.34), rough=0.84)
    mats["upholstery_gold"] = _pbr("pkt_upholstery_gold", (0.76, 0.62, 0.28), rough=0.80)
    mats["linen_white"] = _pbr("pkt_linen_white", (0.93, 0.92, 0.89), rough=0.86)
    mats["billiards_felt"] = _pbr("pkt_billiards_felt", (0.10, 0.40, 0.22), rough=0.88)
    mats["pingpong_blue"] = _pbr("pkt_pingpong_blue", (0.10, 0.26, 0.54), rough=0.45)
    mats["ball_red"] = _pbr("pkt_ball_red", (0.76, 0.12, 0.12), rough=0.10, coat=0.8)
    mats["ball_yellow"] = _pbr("pkt_ball_yellow", (0.90, 0.74, 0.12), rough=0.10, coat=0.8)
    mats["ball_black"] = _pbr("pkt_ball_black", (0.05, 0.05, 0.06), rough=0.10, coat=0.8)
    mats["appliance_white"] = _pbr("pkt_appliance_white", (0.90, 0.91, 0.92), rough=0.28, coat=0.3)
    mats["book_red"] = _pbr("pkt_book_red", (0.56, 0.14, 0.14), rough=0.72)
    mats["book_blue"] = _pbr("pkt_book_blue", (0.16, 0.26, 0.48), rough=0.72)
    mats["book_green"] = _pbr("pkt_book_green", (0.16, 0.36, 0.22), rough=0.72)
    mats["book_gold"] = _pbr("pkt_book_gold", (0.72, 0.58, 0.24), rough=0.68)

    # 12 Packed Graphic Signage / Art / Screen Textures (16/16 total packed!)
    mats["sign_pediment_pkt"] = _img_mat("pkt_sign_pediment", "pkt_pediment_letters_alpha.png", rough=0.35, alpha_cutout=True)
    mats["sign_416_alpha"] = _img_mat("pkt_sign_416", "pkt_416_header_alpha.png", rough=0.45, alpha_cutout=True)
    mats["sign_fdc"] = _img_mat("pkt_sign_fdc", "pkt_fdc_plaque.png", rough=0.38)
    mats["sign_crest_foyer"] = _img_mat("pkt_sign_crest", "pkt_crest_foyer.png", rough=0.35)
    mats["sign_composites"] = _img_mat("pkt_sign_composites", "pkt_composites.png", rough=0.32)
    mats["sign_flag_banner"] = _img_mat("pkt_sign_flag", "pkt_flag_banner.png", rough=0.82)
    mats["sign_whiteboard"] = _img_mat("pkt_sign_whiteboard", "pkt_whiteboard.png", rough=0.20, coat=0.4)
    mats["sign_laundry"] = _img_mat("pkt_sign_laundry", "pkt_laundry_sign.png", rough=0.36)
    mats["screen_tv_mackey"] = _img_mat("pkt_screen_tv", "pkt_tv_mackey.png", rough=0.14, emit=1.6)
    mats["art_purdue"] = _img_mat("pkt_art_purdue", "pkt_art_purdue.png", rough=0.38)
    mats["art_dining"] = _img_mat("pkt_art_dining", "pkt_art_dining.png", rough=0.38)
    mats["sign_door_plaque"] = _img_mat("pkt_sign_door_plaque", "pkt_door_plaque.png", rough=0.35)
    mats["art_sheet_music"] = _img_mat("pkt_art_sheet_music", "pkt_sheet_music.png", rough=0.65)
    return mats
