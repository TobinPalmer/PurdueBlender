"""PBR & 14 packed RGBA texture materials for 3rd & West (R201)."""
import bpy
from w3_config import TEX_DIR


def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _pbr(name, color, rough=0.65, metal=0.0, bump_scale=0.0, bump_str=0.0):
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if bump_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def _wall_uv_vec(nt):
    """Project 3D Object coords to (X+Y, Z, 0) so 2D ShaderNodeTexBrick runs HORIZONTALLY on all vertical walls!"""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"]


def _brick_norman(name):
    """Dark brown-red horizontal running-bond Norman brick matching dpd_drone_01/02/05."""
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 2.4
    br.inputs["Brick Width"].default_value = 0.72
    br.inputs["Row Height"].default_value = 0.18
    br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Mortar Smooth"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.145, 0.072, 0.056, 1.0)
    br.inputs["Color2"].default_value = (0.095, 0.048, 0.038, 1.0)
    br.inputs["Mortar"].default_value = (0.20, 0.17, 0.15, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.84
    return m


def _fiber_cement_white(name):
    """Crisp warm off-white SCB architectural fiber-cement cladding w/ subtle horizontal panel seams."""
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 0.42
    br.inputs["Brick Width"].default_value = 1.4
    br.inputs["Row Height"].default_value = 0.55
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (0.78, 0.77, 0.74, 1.0)
    br.inputs["Color2"].default_value = (0.75, 0.74, 0.71, 1.0)
    br.inputs["Mortar"].default_value = (0.50, 0.50, 0.48, 1.0)
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    return m


def _tile_subway(name):
    """Glossy white horizontal ceramic subway tile for ADA & en-suite bathrooms."""
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Brick Width"].default_value = 0.60
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Color1"].default_value = (0.86, 0.87, 0.88, 1.0)
    br.inputs["Color2"].default_value = (0.82, 0.84, 0.86, 1.0)
    br.inputs["Mortar"].default_value = (0.62, 0.64, 0.66, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.18
    return m


def _tile_grid(name, col1, col2, grout, scale=1.6, rough=0.35):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def _wood_parquet(name, c1=(0.46, 0.34, 0.22), c2=(0.38, 0.27, 0.17), scale=2.2, rough=0.42):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = 0.9
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (0.22, 0.16, 0.10, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def _glass_arch(name):
    """Single-sheet Backfacing architectural glass (0 refraction distortion, bright daylight indoors!)."""
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.88, 0.93, 0.95, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.72, 0.82, 0.88, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = 0.24
    nt.links.new(tr.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix_ext.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix_bf.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _glass_frosted(name):
    """Acid-etched translucent frosted privacy glass for ADA & apartment bathrooms."""
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    b.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = 0.45
    return m


def _emit(name, color, strength=3.2):
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _tex_mat(name, filename, rough=0.35, emit_str=0.0, alpha_cut=False):
    m, nt, b, out = _new_mat(name)
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit_str > 0.0 and "Emission Color" in b.inputs:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha_cut:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m


def build_materials() -> dict:
    mats = {
        # Exterior architecture (SCB palette verified against dpd_ext_exterior & drone 01..05)
        "BrickNorman": _brick_norman("W3_BrickNorman"),
        "StoneBase": _pbr("W3_StoneBase", (0.52, 0.50, 0.46), rough=0.78, bump_scale=18.0, bump_str=0.14),
        "WhitePanel": _fiber_cement_white("W3_WhitePanel"),
        "CharcoalACM": _pbr("W3_CharcoalACM", (0.14, 0.15, 0.17), rough=0.38, metal=0.42),
        "BronzeFrame": _pbr("W3_BronzeFrame", (0.09, 0.095, 0.105), rough=0.32, metal=0.62),
        "RoofTPO": _pbr("W3_RoofTPO", (0.76, 0.77, 0.75), rough=0.75, bump_scale=12.0, bump_str=0.06),
        "MechSilver": _pbr("W3_MechSilver", (0.58, 0.60, 0.62), rough=0.42, metal=0.65),
        "MechDark": _pbr("W3_MechDark", (0.16, 0.17, 0.19), rough=0.55, metal=0.45),
        "GlassArch": _glass_arch("W3_Glass_Arch"),
        "GlassFrosted": _glass_frosted("W3_Glass_Frosted"),
        # Site & courtyard hardscape / landscape
        "PaverBrick": _wood_parquet("W3_PaverBrick", (0.42, 0.22, 0.15), (0.34, 0.18, 0.12), scale=3.8, rough=0.82),
        "ConcreteWalk": _pbr("W3_ConcreteWalk", (0.64, 0.63, 0.60), rough=0.82, bump_scale=16.0, bump_str=0.08),
        "SeatConcrete": _pbr("W3_SeatConcrete", (0.58, 0.57, 0.54), rough=0.72),
        "GravelSwale": _pbr("W3_GravelSwale", (0.56, 0.54, 0.50), rough=0.92, bump_scale=42.0, bump_str=0.35),
        "Mulch": _pbr("W3_Mulch", (0.16, 0.10, 0.06), rough=0.94, bump_scale=30.0, bump_str=0.30),
        "LawnTurf": _pbr("W3_LawnTurf", (0.16, 0.30, 0.10), rough=0.90, bump_scale=24.0, bump_str=0.18),
        "Bark": _pbr("W3_Bark", (0.18, 0.13, 0.09), rough=0.92, bump_scale=22.0, bump_str=0.25),
        "LeafA": _pbr("W3_LeafA", (0.14, 0.29, 0.09), rough=0.72),
        "LeafB": _pbr("W3_LeafB", (0.20, 0.36, 0.12), rough=0.70),
        "LeafC": _pbr("W3_LeafC", (0.26, 0.40, 0.14), rough=0.72),
        "FlowerCream": _pbr("W3_FlowerCream", (0.84, 0.80, 0.68), rough=0.65),
        "HammockCanvas": _pbr("W3_HammockCanvas", (0.76, 0.72, 0.63), rough=0.86),
        # Interior architecture & finishes (verified against dpd_int_lobby/common/booths/mail/unit)
        "Drywall": _pbr("W3_Drywall", (0.83, 0.82, 0.79), rough=0.78),
        "CeilingWhite": _pbr("W3_CeilingWhite", (0.88, 0.88, 0.86), rough=0.80),
        "CharcoalWall": _pbr("W3_CharcoalWall", (0.13, 0.14, 0.15), rough=0.68),
        "BoothBlack": _pbr("W3_BoothBlack", (0.022, 0.023, 0.026), rough=0.62),
        "ParquetOak": _wood_parquet("W3_ParquetOak", (0.50, 0.38, 0.25), (0.43, 0.32, 0.20), scale=2.0, rough=0.40),
        "OakLight": _pbr("W3_OakLight", (0.56, 0.43, 0.28), rough=0.45),
        "OakWeathered": _pbr("W3_OakWeathered", (0.31, 0.22, 0.14), rough=0.46),
        "WalnutDark": _pbr("W3_WalnutDark", (0.18, 0.12, 0.08), rough=0.38),
        "WhiteShaker": _pbr("W3_WhiteShaker", (0.88, 0.88, 0.86), rough=0.35),
        "QuartzCharcoal": _pbr("W3_QuartzCharcoal", (0.11, 0.115, 0.125), rough=0.20),
        "QuartzWhite": _pbr("W3_QuartzWhite", (0.84, 0.83, 0.80), rough=0.20),
        "BoothTileDark": _tile_grid("W3_BoothTileDark", (0.12, 0.13, 0.14), (0.15, 0.16, 0.17), (0.26, 0.26, 0.27), scale=1.5, rough=0.28),
        "BoothTileStripe": _pbr("W3_BoothTileStripe", (0.74, 0.67, 0.56), rough=0.30),
        "CarpetWoven": _pbr("W3_CarpetWoven", (0.32, 0.33, 0.35), rough=0.92, bump_scale=48.0, bump_str=0.20),
        "RubberGym": _pbr("W3_RubberGym", (0.12, 0.125, 0.13), rough=0.78, bump_scale=36.0, bump_str=0.14),
        "TileSubway": _tile_subway("W3_TileSubway"),
        "TileFloorBath": _tile_grid("W3_TileFloorBath", (0.76, 0.77, 0.78), (0.72, 0.74, 0.75), (0.54, 0.55, 0.57), scale=2.8, rough=0.34),
        # Metals, porcelain & upholstery
        "BrassGold": _pbr("W3_BrassGold", (0.76, 0.58, 0.22), rough=0.26, metal=0.88),
        "PurdueGoldPaint": _pbr("W3_PurdueGoldPaint", (0.80, 0.56, 0.08), rough=0.32, metal=0.35),
        "Stainless": _pbr("W3_Stainless", (0.72, 0.74, 0.76), rough=0.24, metal=0.88),
        "Chrome": _pbr("W3_Chrome", (0.86, 0.87, 0.89), rough=0.10, metal=0.96),
        "Mirror": _pbr("W3_Mirror", (0.94, 0.95, 0.96), rough=0.02, metal=0.98),
        "SteelSilver": _pbr("W3_SteelSilver", (0.58, 0.60, 0.63), rough=0.34, metal=0.72),
        "SteelDark": _pbr("W3_SteelDark", (0.12, 0.125, 0.135), rough=0.38, metal=0.68),
        "Porcelain": _pbr("W3_Porcelain", (0.92, 0.92, 0.91), rough=0.12),
        "CaramelBoucle": _pbr("W3_CaramelBoucle", (0.44, 0.30, 0.17), rough=0.88, bump_scale=44.0, bump_str=0.18),
        "MustardVelvet": _pbr("W3_MustardVelvet", (0.54, 0.36, 0.08), rough=0.82),
        "CognacLeather": _pbr("W3_CognacLeather", (0.36, 0.17, 0.07), rough=0.44),
        "Houndstooth": _tile_grid("W3_Houndstooth", (0.68, 0.66, 0.62), (0.20, 0.20, 0.22), (0.44, 0.43, 0.41), scale=26.0, rough=0.88),
        "AmberDrape": _pbr("W3_AmberDrape", (0.48, 0.30, 0.10), rough=0.86),
        "NavyMattress": _pbr("W3_NavyMattress", (0.035, 0.062, 0.155), rough=0.86, bump_scale=38.0, bump_str=0.14),
        "BeddingCream": _pbr("W3_BeddingCream", (0.84, 0.82, 0.77), rough=0.85),
        "YogaMat": _pbr("W3_YogaMat", (0.16, 0.36, 0.38), rough=0.78),
        "PoolFelt": _pbr("W3_PoolFelt", (0.10, 0.34, 0.22), rough=0.85),
        "YellowPatio": _pbr("W3_YellowPatio", (0.84, 0.64, 0.12), rough=0.38),
        # Emissive luminaires
        "LightWarm": _emit("W3_LightWarm", (1.0, 0.94, 0.82), strength=4.2),
        "LightCool": _emit("W3_LightCool", (0.96, 0.97, 1.0), strength=3.6),
        # 14 packed 2x-supersampled TrueType RGBA textures
        "TexExtLogo": _tex_mat("W3_Tex_ExtLogo", "tex_3w_ext_logo.png", rough=0.28, emit_str=0.25, alpha_cut=True),
        "TexEntry1401": _tex_mat("W3_Tex_Entry1401", "tex_3w_entry_1401.png", rough=0.25, emit_str=0.35, alpha_cut=True),
        "TexLobbyLogo": _tex_mat("W3_Tex_LobbyLogo", "tex_3w_lobby_logo.png", rough=0.28, emit_str=0.35, alpha_cut=True),
        "TexLocomotive": _tex_mat("W3_Tex_Locomotive", "tex_3w_locomotive_mosaic.png", rough=0.32),
        "TexBookshelf": _tex_mat("W3_Tex_Bookshelf", "tex_3w_bookshelf_mural.png", rough=0.72),
        "TexMailGold": _tex_mat("W3_Tex_MailGold", "tex_3w_mailboxes_gold.png", rough=0.30),
        "TexParcelBlack": _tex_mat("W3_Tex_ParcelBlack", "tex_3w_parcel_lockers.png", rough=0.36),
        "TexDirectory": _tex_mat("W3_Tex_Directory", "tex_3w_directory.png", rough=0.28, emit_str=0.20),
        "TexArtBball": _tex_mat("W3_Tex_ArtBball", "tex_3w_gallery_bball.png", rough=0.35),
        "TexArtCampus": _tex_mat("W3_Tex_ArtCampus", "tex_3w_gallery_campus.png", rough=0.35),
        "TexFitnessWall": _tex_mat("W3_Tex_FitnessWall", "tex_3w_fitness_wall.png", rough=0.45),
        "TexTV": _tex_mat("W3_Tex_TV", "tex_3w_tv_screen.png", rough=0.18, emit_str=1.35),
        "TexPCScreen": _tex_mat("W3_Tex_PCScreen", "tex_3w_pc_screen.png", rough=0.18, emit_str=1.10),
        "TexExitSign": _tex_mat("W3_Tex_ExitSign", "tex_3w_exit_sign.png", rough=0.22, emit_str=1.80),
    }
    return mats
