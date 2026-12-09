"""Procedural PBR & 12 packed TrueType RGBA materials for R189 PVAB."""
import bpy
from pvab_config import TEX_DIR


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _simple(name, col, rough=0.65, metal=0.0, coat=0.0, emit=None, emit_str=0.0):
    m, _, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat > 0 and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emit is not None and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_str
    return m


def _brick_mat(name, col1, col2, mortar, scale=2.6, m_sz=0.024, bump=0.22, rough=0.84, uv=True):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV" if uv else "Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = m_sz
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Brick Width"].default_value = 0.52
    br.inputs["Row Height"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    return m


def _grid_tile_mat(name, col1, col2, grout, scale=1.6, m_sz=0.025, bw=0.5, rh=0.5, offset=0.0, rough=0.35, bump=0.12):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = m_sz
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    return m


def _ribbed_metal_mat(name, col_a, col_b, rib_scale=2.8, rough=0.42, metal=0.22):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = rib_scale
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def _wood_mat(name, col_a, col_b, rough=0.38):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 8.0, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def _glass_arch(name="PVAB_Glass_Arch"):
    """Single-sheet Backfacing architectural glass (opaque-reflective outside, crystal clear both ways, shadow pass-through!)."""
    m, nt, b, out = _new_mat(name)
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.78, 0.85, 0.90, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    mix_f = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix_f.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_f.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_f.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_f.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_bf.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _tex_mat(name, filename, rough=0.35, emit_str=0.0):
    m, nt, b, _ = _new_mat(name)
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if emit_str > 0 and "Emission Color" in b.inputs:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit_str
    b.inputs["Roughness"].default_value = rough
    return m


def build_materials():
    M = {}
    # Exterior Authentic PVAB Cladding (exact match to Building 74 photo + 8 GSV views!)
    M["Brick"] = _brick_mat("PVAB_Brick", (0.21, 0.078, 0.048), (0.14, 0.052, 0.034), (0.34, 0.31, 0.28), scale=2.8, bump=0.25)
    M["MetalPale"] = _ribbed_metal_mat("PVAB_MetalPale", (0.74, 0.74, 0.71), (0.64, 0.64, 0.61), rib_scale=2.8, rough=0.40, metal=0.18)
    M["MetalTaupe"] = _ribbed_metal_mat("PVAB_MetalTaupe", (0.35, 0.31, 0.24), (0.28, 0.245, 0.185), rib_scale=2.6, rough=0.46, metal=0.22)
    M["TrimWhite"] = _simple("PVAB_TrimWhite", (0.80, 0.80, 0.78), rough=0.36, metal=0.15)
    M["RoofMetal"] = _ribbed_metal_mat("PVAB_RoofMetal", (0.66, 0.67, 0.65), (0.58, 0.59, 0.57), rib_scale=2.0, rough=0.45, metal=0.30)
    M["RoofMembrane"] = _simple("PVAB_RoofMembrane", (0.56, 0.56, 0.54), rough=0.78)
    M["Concrete"] = _simple("PVAB_Concrete", (0.52, 0.51, 0.48), rough=0.86)
    M["ConcreteWalk"] = _simple("PVAB_ConcreteWalk", (0.62, 0.60, 0.56), rough=0.84)
    M["BronzeFrame"] = _simple("PVAB_BronzeFrame", (0.095, 0.082, 0.072), rough=0.32, metal=0.65)
    M["OverheadDoor"] = _grid_tile_mat("PVAB_OverheadDoor", (0.76, 0.76, 0.74), (0.72, 0.72, 0.70), (0.45, 0.45, 0.44), scale=0.85, m_sz=0.02, bw=4.0, rh=0.52, rough=0.40, bump=0.16)
    M["GlassArch"] = _glass_arch("PVAB_Glass_Arch")
    M["GlassFrosted"] = _simple("PVAB_Glass_Frosted", (0.84, 0.88, 0.90), rough=0.32, coat=0.4)
    M["SteelDark"] = _simple("PVAB_SteelDark", (0.11, 0.12, 0.13), rough=0.38, metal=0.72)
    M["SteelGalv"] = _simple("PVAB_SteelGalv", (0.58, 0.60, 0.62), rough=0.36, metal=0.78)
    M["HVACBody"] = _simple("PVAB_HVACBody", (0.46, 0.48, 0.49), rough=0.48, metal=0.42)
    M["Grass"] = _simple("PVAB_Grass", (0.16, 0.28, 0.10), rough=0.92)
    M["Mulch"] = _simple("PVAB_Mulch", (0.14, 0.095, 0.065), rough=0.95)
    M["Asphalt"] = _simple("PVAB_Asphalt", (0.16, 0.165, 0.17), rough=0.88)
    M["CurbYellow"] = _simple("PVAB_CurbYellow", (0.76, 0.56, 0.08), rough=0.72)
    M["FoliageDark"] = _simple("PVAB_FoliageDark", (0.075, 0.165, 0.062), rough=0.76)
    M["FoliageMid"] = _simple("PVAB_FoliageMid", (0.115, 0.235, 0.085), rough=0.72)
    M["FlowerPink"] = _simple("PVAB_FlowerPink", (0.68, 0.16, 0.34), rough=0.62)
    M["FlowerCream"] = _simple("PVAB_FlowerCream", (0.86, 0.82, 0.76), rough=0.62)
    M["PineBark"] = _simple("PVAB_PineBark", (0.16, 0.11, 0.08), rough=0.92)

    # Interior Architecture & Surfaces
    M["Drywall"] = _simple("PVAB_Drywall", (0.84, 0.82, 0.78), rough=0.80)
    M["DrywallAccent"] = _simple("PVAB_DrywallAccent", (0.22, 0.25, 0.30), rough=0.76)
    M["CeilingGrid"] = _grid_tile_mat("PVAB_CeilingGrid", (0.86, 0.86, 0.85), (0.84, 0.84, 0.83), (0.64, 0.65, 0.66), scale=0.82, m_sz=0.018, bw=1.0, rh=0.5, rough=0.78, bump=0.06)
    M["LobbyTile"] = _grid_tile_mat("PVAB_LobbyTile", (0.72, 0.70, 0.66), (0.68, 0.66, 0.62), (0.50, 0.49, 0.46), scale=1.35, m_sz=0.016, bw=0.8, rh=0.8, rough=0.28, bump=0.05)
    M["Carpet"] = _grid_tile_mat("PVAB_Carpet", (0.21, 0.23, 0.27), (0.18, 0.20, 0.24), (0.15, 0.17, 0.20), scale=1.6, m_sz=0.014, bw=0.8, rh=0.8, rough=0.92, bump=0.08)
    M["WarehouseFloor"] = _grid_tile_mat("PVAB_WarehouseFloor", (0.44, 0.45, 0.45), (0.40, 0.41, 0.42), (0.30, 0.31, 0.32), scale=0.35, m_sz=0.008, bw=1.0, rh=1.0, rough=0.42, bump=0.06)
    M["SafetyYellow"] = _simple("PVAB_SafetyYellow", (0.86, 0.66, 0.06), rough=0.45)
    M["TileFloor"] = _grid_tile_mat("PVAB_TileFloor", (0.82, 0.83, 0.82), (0.78, 0.79, 0.78), (0.54, 0.56, 0.56), scale=2.2, m_sz=0.022, bw=0.65, rh=0.65, rough=0.28, bump=0.08)
    M["TileWall"] = _grid_tile_mat("PVAB_TileWall", (0.90, 0.91, 0.90), (0.87, 0.88, 0.87), (0.60, 0.62, 0.62), scale=3.0, m_sz=0.028, bw=0.62, rh=0.30, offset=0.5, rough=0.22, bump=0.10)
    M["SlateCap"] = _simple("PVAB_SlateCap", (0.18, 0.20, 0.22), rough=0.35)
    M["StallPart"] = _simple("PVAB_StallPart", (0.68, 0.70, 0.72), rough=0.38)
    M["Quartz"] = _simple("PVAB_Quartz", (0.86, 0.85, 0.83), rough=0.22, coat=0.35)
    M["Ceramic"] = _simple("PVAB_Ceramic", (0.94, 0.94, 0.93), rough=0.14, coat=0.5)
    M["Mirror"] = _simple("PVAB_Mirror", (0.86, 0.88, 0.90), rough=0.03, metal=0.95)
    M["Stainless"] = _simple("PVAB_Stainless", (0.72, 0.74, 0.76), rough=0.26, metal=0.88)
    M["Chrome"] = _simple("PVAB_Chrome", (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    M["WoodOak"] = _wood_mat("PVAB_WoodOak", (0.56, 0.42, 0.26), (0.44, 0.31, 0.18), rough=0.38)
    M["WoodWalnut"] = _wood_mat("PVAB_WoodWalnut", (0.24, 0.14, 0.085), (0.17, 0.095, 0.055), rough=0.34)
    M["WoodMaple"] = _wood_mat("PVAB_WoodMaple", (0.72, 0.60, 0.44), (0.62, 0.50, 0.35), rough=0.40)
    M["WoodPallet"] = _wood_mat("PVAB_WoodPallet", (0.50, 0.38, 0.24), (0.38, 0.28, 0.17), rough=0.78)
    M["FabNavy"] = _simple("PVAB_FabNavy", (0.11, 0.18, 0.30), rough=0.85)
    M["FabGold"] = _simple("PVAB_FabGold", (0.66, 0.54, 0.30), rough=0.82)
    M["FabCharcoal"] = _simple("PVAB_FabCharcoal", (0.16, 0.17, 0.19), rough=0.84)
    M["RackTeal"] = _simple("PVAB_RackTeal", (0.08, 0.28, 0.32), rough=0.40, metal=0.55)
    M["RackOrange"] = _simple("PVAB_RackOrange", (0.78, 0.26, 0.05), rough=0.38, metal=0.45)
    M["ToolRed"] = _simple("PVAB_ToolRed", (0.62, 0.08, 0.07), rough=0.30, metal=0.45)
    M["ForkYellow"] = _simple("PVAB_ForkYellow", (0.84, 0.58, 0.05), rough=0.32, metal=0.35)
    M["MowerGreen"] = _simple("PVAB_MowerGreen", (0.08, 0.36, 0.12), rough=0.32, metal=0.35)
    M["Cardboard"] = _simple("PVAB_Cardboard", (0.54, 0.41, 0.26), rough=0.86)
    M["MattressWrap"] = _simple("PVAB_MattressWrap", (0.78, 0.82, 0.86), rough=0.38)
    M["TireRubber"] = _simple("PVAB_TireRubber", (0.07, 0.07, 0.075), rough=0.82)
    M["VanWhite"] = _simple("PVAB_VanWhite", (0.84, 0.85, 0.86), rough=0.22, metal=0.12, coat=0.6)
    M["CopperPipe"] = _simple("PVAB_CopperPipe", (0.68, 0.34, 0.18), rough=0.28, metal=0.90)
    M["TrofferEmit"] = _simple("PVAB_TrofferEmit", (0.98, 0.96, 0.92), rough=0.2, emit=(1.0, 0.97, 0.92), emit_str=3.2)
    M["WallPackEmit"] = _simple("PVAB_WallPackEmit", (0.95, 0.88, 0.72), rough=0.25, emit=(1.0, 0.90, 0.72), emit_str=2.2)

    # 12 Packed TrueType RGBA Signage & Screen Materials
    M["TexTransom"] = _tex_mat("PVAB_Tex_Transom", "tex_pvab_transom_logo.png", rough=0.25, emit_str=0.25)
    M["TexLobbyCrest"] = _tex_mat("PVAB_Tex_LobbyCrest", "tex_pvab_lobby_crest.png", rough=0.30, emit_str=0.15)
    M["TexDirectory"] = _tex_mat("PVAB_Tex_Directory", "tex_pvab_directory.png", rough=0.32, emit_str=0.15)
    M["TexCampusMap"] = _tex_mat("PVAB_Tex_CampusMap", "tex_pvab_campus_map.png", rough=0.38, emit_str=0.05)
    M["TexConfScreen"] = _tex_mat("PVAB_Tex_ConfScreen", "tex_pvab_conf_screen.png", rough=0.18, emit_str=1.35)
    M["TexWorkOrders"] = _tex_mat("PVAB_Tex_WorkOrders", "tex_pvab_work_orders.png", rough=0.24, emit_str=0.10)
    M["TexPCScreen"] = _tex_mat("PVAB_Tex_PCScreen", "tex_pvab_pc_screen.png", rough=0.18, emit_str=1.20)
    M["TexSafetySign"] = _tex_mat("PVAB_Tex_SafetySign", "tex_pvab_safety_sign.png", rough=0.32, emit_str=0.08)
    M["TexBayNumbers"] = _tex_mat("PVAB_Tex_BayNumbers", "tex_pvab_bay_numbers.png", rough=0.32, emit_str=0.12)
    M["TexVanDecal"] = _tex_mat("PVAB_Tex_VanDecal", "tex_pvab_van_decal.png", rough=0.26, emit_str=0.04)
    M["TexExit"] = _tex_mat("PVAB_Tex_Exit", "tex_pvab_exit_sign.png", rough=0.25, emit_str=1.80)
    M["TexMonument"] = _tex_mat("PVAB_Tex_Monument", "tex_pvab_ext_monument.png", rough=0.34, emit_str=0.04)
    return M
