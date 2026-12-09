"""
Museum-Grade Procedural & Packed-RGBA Cycles PBR Materials (r02 Polish)
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV).
- Rich variegated Purdue russet-red brick, pale silver fluted corrugated penthouses
- Procedural ceramic floor & wall tile grids, subtle carpet-tile & 2x4 ceiling grids
- 14 packed TrueType RGBA textures (0 unpacked) + single-sheet Backfacing glazing
"""
import os
import bpy
from shreve_config import TEX_DIR


def _new_mat(name: str):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _pbr(name, color, rough=0.55, metal=0.0, spec=0.45, bump_scale=None, bump_str=0.08):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if bump_scale:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.65
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _brick_mat(name):
    """Deep variegated Purdue russet-red/terracotta running-bond brick matching sv_01..14."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.25, 1.25, 1.25)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Color1"].default_value = (0.185, 0.044, 0.025, 1.0)
    bt.inputs["Color2"].default_value = (0.108, 0.026, 0.015, 1.0)
    bt.inputs["Mortar"].default_value = (0.30, 0.28, 0.25, 1.0)
    bt.inputs["Scale"].default_value = 6.2
    bt.inputs["Mortar Size"].default_value = 0.016
    bt.inputs["Mortar Smooth"].default_value = 0.14
    bt.inputs["Bias"].default_value = -0.10
    bt.inputs["Brick Width"].default_value = 0.54
    bt.inputs["Row Height"].default_value = 0.17
    nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.40
    ns.inputs["Detail"].default_value = 4.5
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.74, 0.72, 0.70, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.80
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _limestone_mat(name):
    """Indiana Bedford pale warm buff limestone ashlar."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Color1"].default_value = (0.55, 0.50, 0.42, 1.0)
    bt.inputs["Color2"].default_value = (0.49, 0.44, 0.37, 1.0)
    bt.inputs["Mortar"].default_value = (0.39, 0.35, 0.30, 1.0)
    bt.inputs["Scale"].default_value = 1.65
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Brick Width"].default_value = 1.20
    bt.inputs["Row Height"].default_value = 0.46
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.74
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _fluted_metal_mat(name):
    """Crisp pale-silver vertically fluted corrugated metal siding for Shreve rooftop penthouses."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 22.0
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.46, 0.49, 0.52, 1.0)
    mix.inputs[7].default_value = (0.68, 0.70, 0.72, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.60
    bsdf.inputs["Roughness"].default_value = 0.34
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.52
    bp.inputs["Distance"].default_value = 0.022
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _grid_tile_mat(name, c1, c2, mortar, scale=4.0, w=0.5, h=0.5, rough=0.35, m_sz=0.018, bump=0.14, offset=0.0):
    """Procedural ceramic tile / carpet-tile / acoustic ceiling-tile grid."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = offset
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    bt.inputs["Scale"].default_value = scale
    bt.inputs["Mortar Size"].default_value = m_sz
    bt.inputs["Mortar Smooth"].default_value = 0.10
    bt.inputs["Brick Width"].default_value = w
    bt.inputs["Row Height"].default_value = h
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if bump > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(bt.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _terrazzo_mat(name):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vn = nt.nodes.new("ShaderNodeTexVoronoi")
    vn.inputs["Scale"].default_value = 42.0
    nt.links.new(tc.outputs["Object"], vn.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.72, 0.67, 0.58, 1.0)
    cr.color_ramp.elements[1].position = 0.68
    cr.color_ramp.elements[1].color = (0.58, 0.53, 0.46, 1.0)
    nt.links.new(vn.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    return m


def _wood_mat(name, c1, c2, rough=0.38, scale=8.0):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.8, 0.8, 4.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 4.5
    wv.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*c1, 1.0)
    mix.inputs[7].default_value = (*c2, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _glass_arch_mat(name, tint=(0.88, 0.94, 0.97), refl=0.15):
    """Single-sheet Backfacing architectural glass: bright exterior sightlines + full daylight."""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (*tint, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = refl
    nt.links.new(lw.outputs["Facing"], mult.inputs[0])
    inv_bf = nt.nodes.new("ShaderNodeMath")
    inv_bf.operation = "SUBTRACT"
    inv_bf.inputs[0].default_value = 1.0
    nt.links.new(geom.outputs["Backfacing"], inv_bf.inputs[1])
    fac = nt.nodes.new("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    nt.links.new(mult.outputs["Value"], fac.inputs[0])
    nt.links.new(inv_bf.outputs["Value"], fac.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _emissive_mat(name, color=(1.0, 0.96, 0.88), strength=3.4):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _packed_tex_mat(name, filename, rough=0.35, emit_str=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    p = os.path.abspath(str(TEX_DIR / filename))
    img = bpy.data.images.load(p, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit_str > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def build_materials() -> dict:
    """Create and return complete Shreve Hall material dictionary (14 packed RGBA textures)."""
    return {
        "Brick": _brick_mat("SHRV_Brick_Purdue"),
        "Limestone": _limestone_mat("SHRV_Limestone_Bedford"),
        "Spandrel": _pbr("SHRV_Spandrel_Taupe", (0.40, 0.34, 0.30), rough=0.62, bump_scale=28.0, bump_str=0.04),
        "Penthouse": _fluted_metal_mat("SHRV_Penthouse_Metal"),
        "AlumSilver": _pbr("SHRV_Alum_Silver", (0.68, 0.70, 0.72), rough=0.28, metal=0.82),
        "AlumWhite": _pbr("SHRV_Alum_White", (0.82, 0.82, 0.80), rough=0.34, metal=0.18),
        "SteelDark": _pbr("SHRV_Steel_Dark", (0.12, 0.13, 0.15), rough=0.40, metal=0.68),
        "RoofMembrane": _pbr("SHRV_Roof_Membrane", (0.66, 0.66, 0.64), rough=0.84, bump_scale=18.0, bump_str=0.05),
        "RoofWalkPad": _pbr("SHRV_Roof_WalkPad", (0.22, 0.23, 0.24), rough=0.85),
        "ConcreteWalk": _pbr("SHRV_Concrete_Walk", (0.56, 0.54, 0.50), rough=0.82, bump_scale=24.0, bump_str=0.06),
        "ConcreteWall": _pbr("SHRV_Concrete_Wall", (0.44, 0.42, 0.38), rough=0.86, bump_scale=16.0, bump_str=0.09),
        "Grass": _pbr("SHRV_Grass_Turf", (0.10, 0.21, 0.065), rough=0.90, bump_scale=34.0, bump_str=0.12),
        "Mulch": _pbr("SHRV_Mulch_Bed", (0.13, 0.08, 0.05), rough=0.92, bump_scale=42.0, bump_str=0.14),
        "Boxwood": _pbr("SHRV_Boxwood_Leaf", (0.055, 0.145, 0.042), rough=0.68),
        "PlantLeaf": _pbr("SHRV_Plant_Leaf", (0.10, 0.27, 0.09), rough=0.50),
        "PlantStem": _pbr("SHRV_Plant_Stem", (0.20, 0.15, 0.09), rough=0.78),
        "GlassArch": _glass_arch_mat("SHRV_Glass_Arch", tint=(0.88, 0.94, 0.97), refl=0.15),
        "GlassInt": _glass_arch_mat("SHRV_Glass_Interior", tint=(0.94, 0.97, 0.98), refl=0.08),
        "GlassDark": _pbr("SHRV_Glass_Smoked", (0.05, 0.07, 0.09), rough=0.08, metal=0.15, spec=0.80),
        # Interior architecture w/ visible procedural tile, carpet-tile & ceiling-grid shaders
        "Terrazzo": _terrazzo_mat("SHRV_Terrazzo_Warm"),
        "Drywall": _pbr("SHRV_Drywall_Cream", (0.86, 0.83, 0.77), rough=0.78),
        "DrywallCool": _pbr("SHRV_Drywall_WarmGray", (0.76, 0.75, 0.72), rough=0.76),
        "Ceiling": _grid_tile_mat("SHRV_Ceiling_Acoustic", (0.91, 0.90, 0.87), (0.88, 0.87, 0.84), (0.72, 0.71, 0.68),
                                  scale=1.6, w=1.0, h=0.5, rough=0.84, m_sz=0.012, bump=0.06, offset=0.0),
        "Walnut": _wood_mat("SHRV_Walnut_Panel", (0.17, 0.095, 0.048), (0.25, 0.145, 0.078), rough=0.36),
        "Maple": _wood_mat("SHRV_Maple_Wood", (0.68, 0.54, 0.37), (0.76, 0.63, 0.45), rough=0.38),
        "OakLight": _wood_mat("SHRV_Oak_Light", (0.60, 0.46, 0.30), (0.68, 0.54, 0.37), rough=0.40),
        "CarpetNavy": _grid_tile_mat("SHRV_Carpet_Navy", (0.10, 0.15, 0.24), (0.12, 0.18, 0.28), (0.08, 0.12, 0.19),
                                     scale=2.2, w=0.6, h=0.6, rough=0.92, m_sz=0.010, bump=0.05, offset=0.0),
        "CarpetSlate": _grid_tile_mat("SHRV_Carpet_Slate", (0.24, 0.26, 0.29), (0.28, 0.30, 0.33), (0.19, 0.21, 0.23),
                                      scale=2.2, w=0.6, h=0.6, rough=0.92, m_sz=0.010, bump=0.05, offset=0.0),
        "CarpetCream": _pbr("SHRV_Carpet_Cream", (0.78, 0.73, 0.62), rough=0.90, bump_scale=54.0, bump_str=0.06),
        "TileFloor": _grid_tile_mat("SHRV_Tile_Floor", (0.62, 0.61, 0.58), (0.56, 0.55, 0.52), (0.34, 0.34, 0.33),
                                    scale=4.2, w=0.5, h=0.5, rough=0.36, m_sz=0.022, bump=0.18, offset=0.0),
        "TileWall": _grid_tile_mat("SHRV_Tile_Wall", (0.82, 0.84, 0.82), (0.77, 0.79, 0.77), (0.44, 0.46, 0.46),
                                   scale=5.6, w=0.6, h=0.3, rough=0.22, m_sz=0.020, bump=0.16, offset=0.5),
        "SlateCap": _pbr("SHRV_Slate_Cap", (0.20, 0.22, 0.25), rough=0.34),
        "Quartz": _pbr("SHRV_Quartz_White", (0.88, 0.87, 0.84), rough=0.22),
        "Ceramic": _pbr("SHRV_Ceramic_White", (0.92, 0.92, 0.91), rough=0.16),
        "StallPart": _pbr("SHRV_Stall_Partition", (0.44, 0.47, 0.51), rough=0.44),
        "Mirror": _pbr("SHRV_Mirror", (0.90, 0.92, 0.94), rough=0.03, metal=0.96),
        "Chrome": _pbr("SHRV_Chrome", (0.84, 0.85, 0.87), rough=0.14, metal=0.95),
        "Brass": _pbr("SHRV_Brass_Gold", (0.74, 0.58, 0.24), rough=0.26, metal=0.88),
        "PianoEbony": _pbr("SHRV_Piano_Ebony", (0.04, 0.04, 0.05), rough=0.10, spec=0.65),
        "FeltGreen": _pbr("SHRV_Billiards_Felt", (0.08, 0.34, 0.16), rough=0.86),
        "PingPongBlue": _pbr("SHRV_PingPong_Blue", (0.10, 0.24, 0.46), rough=0.42),
        "FabGold": _pbr("SHRV_Fabric_Gold", (0.62, 0.46, 0.16), rough=0.86),
        "FabNavy": _pbr("SHRV_Fabric_Navy", (0.10, 0.16, 0.28), rough=0.86),
        "FabBurgundy": _pbr("SHRV_Fabric_Burgundy", (0.16, 0.025, 0.030), rough=0.86),
        "FabCharcoal": _pbr("SHRV_Fabric_Charcoal", (0.18, 0.19, 0.22), rough=0.84),
        "FabBlueLight": _pbr("SHRV_Fabric_BlueLight", (0.34, 0.46, 0.60), rough=0.84),
        "FabCream": _pbr("SHRV_Fabric_Cream", (0.78, 0.72, 0.62), rough=0.88),
        "Stainless": _pbr("SHRV_Stainless", (0.68, 0.70, 0.73), rough=0.24, metal=0.90),
        "LightDiff": _emissive_mat("SHRV_Light_Diffuser", (1.0, 0.97, 0.90), strength=3.4),
        "LampShade": _emissive_mat("SHRV_Lamp_Shade", (1.0, 0.93, 0.80), strength=1.8),
        # 14 Packed TrueType RGBA Signage / Art / Screen Materials
        "TexPlaqueExt": _packed_tex_mat("SHRV_Tex_PlaqueExt", "tex_shreve_plaque_ext.png", rough=0.32),
        "TexLobbyWall": _packed_tex_mat("SHRV_Tex_LobbyWall", "tex_shreve_lobby_wall.png", rough=0.34),
        "TexURSCSign": _packed_tex_mat("SHRV_Tex_URSCSign", "tex_shreve_ursc_sign.png", rough=0.30, emit_str=0.22),
        "TexFrontDesk": _packed_tex_mat("SHRV_Tex_FrontDesk", "tex_shreve_front_desk.png", rough=0.32),
        "TexITScreen": _packed_tex_mat("SHRV_Tex_ITScreen", "tex_shreve_it_screen.png", rough=0.20, emit_str=0.85),
        "TexTVStudy": _packed_tex_mat("SHRV_Tex_TVStudy", "tex_shreve_tv_study.png", rough=0.20, emit_str=0.75),
        "TexWhiteboard": _packed_tex_mat("SHRV_Tex_Whiteboard", "tex_shreve_whiteboard.png", rough=0.28),
        "TexExit": _packed_tex_mat("SHRV_Tex_Exit", "tex_shreve_exit.png", rough=0.25, emit_str=1.6),
        "TexBoilerPoster": _packed_tex_mat("SHRV_Tex_BoilerPoster", "tex_shreve_boiler_poster.png", rough=0.40),
        "TexLaundrySign": _packed_tex_mat("SHRV_Tex_LaundrySign", "tex_shreve_laundry_sign.png", rough=0.36),
        "TexHeritageArt": _packed_tex_mat("SHRV_Tex_HeritageArt", "tex_shreve_heritage_art.png", rough=0.36),
        "TexFloorDir": _packed_tex_mat("SHRV_Tex_FloorDir", "tex_shreve_floor_dir.png", rough=0.32),
        "TexRecTV": _packed_tex_mat("SHRV_Tex_RecTV", "tex_shreve_rec_tv.png", rough=0.20, emit_str=0.85),
        "TexDormBoard": _packed_tex_mat("SHRV_Tex_DormBoard", "tex_shreve_dorm_board.png", rough=0.55),
    }
