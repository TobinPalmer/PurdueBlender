"""Calibrated linear-RGB PBR materials & packed RGBA textures for Hillenbrand Hall (R185)."""
import os
import bpy
from hill_core import TEX_DIR


def srgb(r, g, b):
    """Convert 0..1 sRGB triplet to true linear RGB for Blender Principled BSDF."""
    def _c(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (_c(r), _c(g), _c(b), 1.0)


def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def make_pbr(name, col_srgb, rough=0.55, metal=0.0, coat=0.0, noise_scale=0.0, noise_var=0.0, bump_strength=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    c_lin = srgb(*col_srgb)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if noise_scale > 0 and (noise_var > 0 or bump_strength > 0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        if noise_var > 0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = noise_var
            mix.inputs[6].default_value = c_lin
            dark = tuple(max(0.0, v * 0.68) for v in c_lin[:3]) + (1.0,)
            mix.inputs[7].default_value = dark
            nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
            # Scale factor subtly via map range
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = 0.25
            mr.inputs["From Max"].default_value = 0.75
            mr.inputs["To Min"].default_value = 0.0
            mr.inputs["To Max"].default_value = noise_var
            nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = c_lin
        if bump_strength > 0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.015
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = c_lin
    return m


def make_purdue_brick(name, c1_srgb, c2_srgb, mortar_srgb, scale=2.6):
    """Procedural variegated Purdue running-bond brick with subtle mortar relief."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = srgb(*c1_srgb)
    brk.inputs["Color2"].default_value = srgb(*c2_srgb)
    brk.inputs["Mortar"].default_value = srgb(*mortar_srgb)
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = 0.0
    brk.inputs["Brick Width"].default_value = 0.50
    brk.inputs["Row Height"].default_value = 0.165
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_verdigris_metal():
    """Iconic Hillenbrand verdigris patina-green standing-seam copper roof & fascia."""
    m, nt, bsdf, _ = _new_mat("Hill_Verdigris_Copper")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.30
    mr.inputs["From Max"].default_value = 0.72
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    # Verified patina teal-green from purdue_hill_01_hillenbrand_exterior.jpg
    mix.inputs[6].default_value = srgb(0.32, 0.50, 0.43)
    mix.inputs[7].default_value = srgb(0.22, 0.38, 0.33)
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.48
    bsdf.inputs["Roughness"].default_value = 0.42
    # Subtle standing-seam ribbing wave
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 1.4
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_arch_glass():
    """Single-sheet Backfacing architectural glazing (crisp exterior reflection + crystal-clear interior)."""
    m = bpy.data.materials.new("Hill_Arch_Glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.95, 0.98, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = srgb(0.70, 0.80, 0.86)
    gloss.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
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


def make_frosted_glass():
    """Acid-etched milky frosted privacy glass for restrooms & suite bathrooms (zero clear-sky read)."""
    m, nt, bsdf, _ = _new_mat("Hill_Frosted_Glass")
    bsdf.inputs["Base Color"].default_value = srgb(0.90, 0.92, 0.94)
    bsdf.inputs["Roughness"].default_value = 0.62
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.42
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.50
    return m


def make_image_mat(name, filename, emission=0.35, rough=0.32, tile=False, use_alpha=False, metal=0.0):
    """Load & pack a 2x-supersampled RGBA texture onto a Principled material."""
    m, nt, bsdf, _ = _new_mat(name)
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.pack()
    except Exception:
        pass
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "REPEAT" if tile else "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission > 0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def make_emissive_fixture(name, col_srgb, strength=6.0):
    m, nt, bsdf, _ = _new_mat(name)
    c = srgb(*col_srgb)
    bsdf.inputs["Base Color"].default_value = c
    bsdf.inputs["Roughness"].default_value = 0.15
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = c
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def build_all_materials():
    """Build and return the complete calibrated material dictionary for Hillenbrand Hall."""
    mats = {
        # Exterior Masonry & Metals (verified from purdue_hill_01_hillenbrand_exterior.jpg)
        "brick_main": make_purdue_brick("Hill_Brick_Main", (0.44, 0.17, 0.12), (0.29, 0.11, 0.08), (0.46, 0.43, 0.39), scale=5.4),
        "brick_terracotta": make_purdue_brick("Hill_Brick_Terracotta", (0.60, 0.27, 0.14), (0.48, 0.20, 0.10), (0.46, 0.43, 0.39), scale=5.4),
        "brick_charcoal": make_purdue_brick("Hill_Brick_Charcoal", (0.14, 0.13, 0.13), (0.09, 0.08, 0.08), (0.36, 0.34, 0.32), scale=5.4),
        "verdigris_metal": make_verdigris_metal(),
        "limestone": make_pbr("Hill_Limestone", (0.76, 0.72, 0.64), rough=0.72, noise_scale=4.0, noise_var=0.18, bump_strength=0.10),
        "bronze_metal": make_pbr("Hill_Bronze_Metal", (0.14, 0.11, 0.09), rough=0.32, metal=0.82),
        "brushed_silver": make_pbr("Hill_Brushed_Silver", (0.82, 0.84, 0.86), rough=0.22, metal=0.92),
        "purdue_gold": make_pbr("Hill_Purdue_Gold", (0.81, 0.72, 0.55), rough=0.26, metal=0.85),
        "epdm_roof": make_pbr("Hill_EPDM_Roof", (0.18, 0.18, 0.19), rough=0.86, noise_scale=3.0, noise_var=0.18),
        "tpo_roof_white": make_pbr("Hill_TPO_Roof_White", (0.78, 0.79, 0.79), rough=0.72, noise_scale=2.2, noise_var=0.14),
        "hvac_white": make_pbr("Hill_HVAC_White", (0.78, 0.80, 0.82), rough=0.42, metal=0.25),
        "paver_plaza": make_pbr("Hill_Paver_Plaza", (0.72, 0.70, 0.66), rough=0.80, noise_scale=6.0, noise_var=0.14, bump_strength=0.06),
        "paver_brick": make_purdue_brick("Hill_Paver_Brick", (0.46, 0.22, 0.17), (0.36, 0.17, 0.13), (0.54, 0.50, 0.46), scale=3.5),
        "mulch_soil": make_pbr("Hill_Mulch", (0.18, 0.12, 0.08), rough=0.95, noise_scale=12.0, noise_var=0.25),
        "glass_arch": make_arch_glass(),
        "glass_frosted": make_frosted_glass(),

        # Interior Architecture (ZERO raw exterior brick indoors!)
        "int_wall": make_pbr("Hill_Int_Wall", (0.86, 0.83, 0.78), rough=0.78, noise_scale=8.0, noise_var=0.05),
        "int_wall_accent": make_pbr("Hill_Int_Wall_Accent", (0.26, 0.36, 0.34), rough=0.72),
        "int_wall_slate": make_pbr("Hill_Int_Wall_Slate", (0.20, 0.22, 0.25), rough=0.70),
        "ceiling_white": make_pbr("Hill_Ceiling_White", (0.90, 0.89, 0.87), rough=0.82),
        "oak_wood": make_pbr("Hill_Oak_Wood", (0.62, 0.44, 0.26), rough=0.40, noise_scale=8.0, noise_var=0.20),
        "oak_floor": make_image_mat("Hill_Oak_Floor", "hill_oak_planks.png", emission=0.0, rough=0.38, tile=True),
        "walnut_wood": make_pbr("Hill_Walnut_Wood", (0.26, 0.16, 0.10), rough=0.34, noise_scale=6.0, noise_var=0.18),
        "charred_log": make_pbr("Hill_Charred_Log", (0.12, 0.08, 0.06), rough=0.92, noise_scale=16.0, noise_var=0.30, bump_strength=0.26),
        "limestone_hearth": make_purdue_brick("Hill_Limestone_Hearth", (0.76, 0.72, 0.64), (0.66, 0.62, 0.54), (0.52, 0.49, 0.44), scale=2.2),
        "ebony_piano": make_pbr("Hill_Ebony_Piano", (0.04, 0.04, 0.045), rough=0.08, coat=0.95),
        "ivory_keys": make_pbr("Hill_Ivory_Keys", (0.94, 0.93, 0.89), rough=0.18),
        "terrazzo_floor": make_image_mat("Hill_Terrazzo_Floor", "hill_terrazzo_floor.png", emission=0.0, rough=0.24, tile=True),
        "lobby_tile": make_image_mat("Hill_Lobby_Tile", "hill_terrazzo_floor.png", emission=0.0, rough=0.28, tile=True),
        "carpet_corridor": make_pbr("Hill_Carpet_Corridor", (0.28, 0.29, 0.32), rough=0.92, noise_scale=22.0, noise_var=0.16),
        "carpet_dorm": make_pbr("Hill_Carpet_Dorm", (0.44, 0.41, 0.37), rough=0.92, noise_scale=20.0, noise_var=0.14),
        "carpet_datamine": make_pbr("Hill_Carpet_DataMine", (0.22, 0.26, 0.30), rough=0.90, noise_scale=18.0, noise_var=0.16),
        "kitchen_tile": make_purdue_brick("Hill_Kitchen_Tile", (0.46, 0.25, 0.19), (0.40, 0.21, 0.16), (0.28, 0.26, 0.25), scale=6.0),
        "subway_tile": make_purdue_brick("Hill_Subway_Tile", (0.90, 0.91, 0.90), (0.85, 0.87, 0.86), (0.58, 0.60, 0.62), scale=7.5),
        "bath_tile": make_image_mat("Hill_Bath_Tile", "hill_ceramic_floor.png", emission=0.0, rough=0.30, tile=True),
        "counter_granite": make_pbr("Hill_Counter_Granite", (0.24, 0.23, 0.22), rough=0.18, noise_scale=24.0, noise_var=0.26),
        "stainless": make_pbr("Hill_Stainless", (0.76, 0.78, 0.80), rough=0.24, metal=0.92),
        "porcelain_white": make_pbr("Hill_Porcelain", (0.94, 0.94, 0.93), rough=0.12, coat=0.6),
        "mirror_glass": make_pbr("Hill_Mirror", (0.90, 0.93, 0.95), rough=0.02, metal=0.98),
        "whiteboard": make_pbr("Hill_Whiteboard", (0.93, 0.94, 0.94), rough=0.14),
        "corkboard": make_pbr("Hill_Corkboard", (0.58, 0.40, 0.24), rough=0.88, noise_scale=28.0, noise_var=0.22),
        "upholstery_navy": make_pbr("Hill_Upholstery_Navy", (0.14, 0.20, 0.32), rough=0.84, noise_scale=20.0, noise_var=0.14),
        "upholstery_teal": make_pbr("Hill_Upholstery_Teal", (0.16, 0.36, 0.34), rough=0.82, noise_scale=20.0, noise_var=0.14),
        "upholstery_gold": make_pbr("Hill_Upholstery_Gold", (0.74, 0.60, 0.34), rough=0.82, noise_scale=20.0, noise_var=0.14),
        "upholstery_crimson": make_pbr("Hill_Upholstery_Crimson", (0.48, 0.15, 0.14), rough=0.84, noise_scale=20.0, noise_var=0.14),
        "bed_linen": make_pbr("Hill_Bed_Linen", (0.90, 0.89, 0.86), rough=0.88),
        "billiards_felt": make_pbr("Hill_Billiards_Felt", (0.12, 0.42, 0.24), rough=0.88),
        "pingpong_blue": make_pbr("Hill_PingPong_Blue", (0.12, 0.28, 0.54), rough=0.45),
        "food_mac": make_pbr("Hill_Food_Mac", (0.86, 0.64, 0.16), rough=0.38, noise_scale=30.0, noise_var=0.22),
        "food_greens": make_pbr("Hill_Food_Greens", (0.20, 0.48, 0.16), rough=0.52, noise_scale=32.0, noise_var=0.28),
        "food_roast": make_pbr("Hill_Food_Roast", (0.52, 0.26, 0.12), rough=0.42, noise_scale=26.0, noise_var=0.25),
        "food_tomato": make_pbr("Hill_Food_Tomato", (0.72, 0.18, 0.12), rough=0.30, noise_scale=24.0, noise_var=0.20),
        "stair_concrete": make_pbr("Hill_Stair_Concrete", (0.56, 0.56, 0.55), rough=0.82),
        "light_fixture": make_emissive_fixture("Hill_Light_Fixture", (1.0, 0.93, 0.80), strength=5.0),
        "fireplace_glow": make_emissive_fixture("Hill_Fireplace_Glow", (1.0, 0.42, 0.08), strength=8.5),

        # Foliage
        "bark_wood": make_pbr("Hill_Bark_Wood", (0.28, 0.20, 0.14), rough=0.90, noise_scale=10.0, noise_var=0.25),
        "birch_bark": make_pbr("Hill_Birch_Bark", (0.48, 0.40, 0.32), rough=0.84, noise_scale=14.0, noise_var=0.35),
        "foliage_dark": make_pbr("Hill_Foliage_Dark", (0.12, 0.28, 0.11), rough=0.68, noise_scale=12.0, noise_var=0.22),
        "foliage_mid": make_pbr("Hill_Foliage_Mid", (0.22, 0.42, 0.14), rough=0.65, noise_scale=12.0, noise_var=0.22),
        "foliage_gold": make_pbr("Hill_Foliage_Gold", (0.42, 0.52, 0.16), rough=0.68, noise_scale=12.0, noise_var=0.22),

        # Packed 2x-Supersampled RGBA Signage, Screen & Architectural Textures
        "tex_canopy_sign": make_image_mat("Hill_Tex_CanopySign", "hill_canopy_sign_alpha.png", emission=0.0, rough=0.24, use_alpha=True, metal=0.88),
        "tex_dining_sign": make_image_mat("Hill_Tex_DiningSign", "hill_dining_sign_main.png", emission=0.25),
        "tex_menu_safebytes": make_image_mat("Hill_Tex_MenuSafeBytes", "hill_menu_safebytes.png", emission=0.65),
        "tex_menu_comfort": make_image_mat("Hill_Tex_MenuComfort", "hill_menu_comfort.png", emission=0.65),
        "tex_menu_grill": make_image_mat("Hill_Tex_MenuGrill", "hill_menu_grill.png", emission=0.65),
        "tex_menu_salad": make_image_mat("Hill_Tex_MenuSalad", "hill_menu_salad.png", emission=0.65),
        "tex_datamine_mural": make_image_mat("Hill_Tex_DataMineMural", "hill_datamine_mural.png", emission=0.25),
        "tex_directory": make_image_mat("Hill_Tex_Directory", "hill_lobby_directory.png", emission=0.30),
        "tex_phoenix_board": make_image_mat("Hill_Tex_PhoenixBoard", "hill_phoenix_club_board.png", emission=0.20),
        "tex_monitor_datamine": make_image_mat("Hill_Tex_MonDataMine", "hill_monitor_datamine.png", emission=0.85),
        "tex_monitor_desk": make_image_mat("Hill_Tex_MonDesk", "hill_monitor_desk.png", emission=0.85),
        "tex_campus_art": make_image_mat("Hill_Tex_CampusArt", "hill_art_purdue_campus.png", emission=0.05),
        "tex_suite_plaque": make_image_mat("Hill_Tex_SuitePlaque", "hill_suite_door_plaques.png", emission=0.10),
        "tex_sheet_music": make_image_mat("Hill_Tex_SheetMusic", "hill_sheet_music.png", emission=0.05, rough=0.60),
        "tex_laundry_sign": make_image_mat("Hill_Tex_LaundrySign", "hill_laundry_sign.png", emission=0.20),
        "tex_music_poster": make_image_mat("Hill_Tex_MusicPoster", "hill_music_poster.png", emission=0.08),
        "tex_whiteboard_datamine": make_image_mat("Hill_Tex_WhiteboardDM", "hill_whiteboard_datamine.png", emission=0.08, rough=0.22),
    }
    return mats
