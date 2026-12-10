"""Museum-grade PBR & packed RGBA materials for Rank 92: Kappa Kappa Gamma (325 Waldron St.)."""
from pathlib import Path
import bpy

TEX_DIR = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_house_301840871_5d1bc06/second_pass/textures")


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (250, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _simple(name, col, rough=0.55, metal=0.0, coat=0.0, emit=None, emit_str=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit is not None and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def _rostone_ashlar():
    """Signature 1935 Purdue Rostone / Indiana Limestone pale-cream rectangular ashlar stone block wall."""
    m, nt, bsdf, _ = _new_mat("KKG_Rostone_Ashlar")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Crisp rectangular cut-stone ashlar coursing (brick node w/ warm cream stone blocks + recessed joints)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.60, 0.55, 0.43, 1.0)  # Warm creamy buff Rostone
    brk.inputs["Color2"].default_value = (0.52, 0.48, 0.37, 1.0)  # Subtle cut-stone variation
    brk.inputs["Mortar"].default_value = (0.34, 0.31, 0.24, 1.0)  # Crisp recessed mortar joint
    brk.inputs["Scale"].default_value = 1.65
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = 0.05
    brk.inputs["Brick Width"].default_value = 1.35
    brk.inputs["Row Height"].default_value = 0.62
    # Subtle stone surface mineral mottling
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 6.5
    noi.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.14
    mix.inputs["B"].default_value = (0.88, 0.86, 0.80, 1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.86, 0.84, 0.78, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 0.99, 0.96, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    nt.links.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.74
    return m


def _mansard_slate():
    """Variegated blue-green / sage-green / slate-gray / muted-plum French mansard slate shingles!"""
    m, nt, bsdf, _ = _new_mat("KKG_Mansard_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.06, 0.11, 0.14, 1.0)  # Deep blue-green French slate
    brk.inputs["Color2"].default_value = (0.13, 0.19, 0.15, 1.0)  # Sage-green weathered slate
    brk.inputs["Mortar"].default_value = (0.03, 0.04, 0.05, 1.0)
    brk.inputs["Scale"].default_value = 3.8
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Brick Width"].default_value = 0.52
    brk.inputs["Row Height"].default_value = 0.65
    # Secondary shingle color variation (warm grey-plum & sea-green slates matching photo!)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 5.5
    vor.inputs["Randomness"].default_value = 0.85
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[0].color = (0.05, 0.09, 0.13, 1.0)
    e1 = cr.color_ramp.elements.new(0.45)
    e1.color = (0.11, 0.17, 0.14, 1.0)
    e2 = cr.color_ramp.elements.new(0.75)
    e2.color = (0.17, 0.16, 0.18, 1.0)
    cr.color_ramp.elements[3].position = 0.95
    cr.color_ramp.elements[3].color = (0.14, 0.21, 0.19, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.48
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.52
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    return m


def _wood_floor(name, col1, col2, scale=4.0, rough=0.34):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (col2[0] * 0.65, col2[1] * 0.65, col2[2] * 0.65, 1.0)
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Brick Width"].default_value = 2.6
    brk.inputs["Row Height"].default_value = 0.24
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Coat Weight"].default_value = 0.25
    return m


def _architectural_glass():
    """Single-sheet Backfacing architectural glazing (outward sky reflection, 100% clear inward transmission!)."""
    m, nt, _, out = _new_mat("KKG_Arch_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.76, 0.86, 0.94, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], mix_ext.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_ext.inputs[2])
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _frosted_privacy_glass():
    """Frosted milky privacy glazing for restroom windows (diffuses outdoor view while transmitting bright daylight!)."""
    m, nt, _, out = _new_mat("KKG_Frosted_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.86, 0.91, 0.95, 1.0)
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (0.88, 0.92, 0.95, 1.0)
    mix_f = nt.nodes.new("ShaderNodeMixShader")
    mix_f.inputs["Fac"].default_value = 0.62
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(diff.outputs["BSDF"], mix_f.inputs[1])
    nt.links.new(transl.outputs["BSDF"], mix_f.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_f.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _img_mat(name, fname, rough=0.55, emit_str=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    p = TEX_DIR / fname
    img = bpy.data.images.load(str(p), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP" if "tile" not in fname and "rug" not in fname else "REPEAT"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit_str > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def build_materials():
    """Build and return dictionary of all KKG materials."""
    M = {}
    # Exterior Architectural Materials
    M["rostone"]      = _rostone_ashlar()
    M["limestone"]    = _simple("KKG_Limestone_Trim", (0.64, 0.59, 0.47), rough=0.68)
    M["limestone_dk"] = _simple("KKG_Limestone_Plinth", (0.48, 0.44, 0.35), rough=0.76)
    M["slate"]        = _mansard_slate()
    M["roof_deck"]    = _simple("KKG_Roof_Membrane", (0.36, 0.37, 0.36), rough=0.84)
    M["kappa_blue"]   = _simple("KKG_Kappa_Blue_Shutter", (0.06, 0.13, 0.27), rough=0.44)
    M["kappa_navy"]   = _simple("KKG_Kappa_Navy", (0.04, 0.08, 0.18), rough=0.40)
    M["kappa_light"]  = _simple("KKG_Kappa_PowderBlue", (0.22, 0.36, 0.58), rough=0.62)
    M["cream_sash"]   = _simple("KKG_Cream_Window_Sash", (0.76, 0.72, 0.62), rough=0.38)
    M["verdigris"]    = _simple("KKG_Verdigris_Copper", (0.12, 0.31, 0.26), rough=0.46, metal=0.68)
    M["wrought_iron"] = _simple("KKG_Wrought_Iron", (0.03, 0.03, 0.035), rough=0.34, metal=0.86)
    M["bronze"]       = _simple("KKG_Dark_Bronze", (0.12, 0.09, 0.05), rough=0.30, metal=0.88)
    M["brass"]        = _simple("KKG_Polished_Brass", (0.76, 0.58, 0.20), rough=0.22, metal=0.92)
    M["chrome"]       = _simple("KKG_Chrome", (0.84, 0.86, 0.88), rough=0.14, metal=0.96)
    M["stainless"]    = _simple("KKG_Stainless", (0.58, 0.60, 0.62), rough=0.26, metal=0.92)
    M["glass"]        = _architectural_glass()
    M["frosted_glass"]= _frosted_privacy_glass()
    M["mirror"]       = _simple("KKG_Mirror", (0.90, 0.92, 0.94), rough=0.02, metal=0.98)
    M["tile_bath_flr"]= _wood_floor("KKG_Bath_Floor_Tile", (0.72, 0.75, 0.78), (0.86, 0.85, 0.82), scale=3.8, rough=0.26)
    M["charred_log"]  = _simple("KKG_Charred_Log", (0.04, 0.03, 0.025), rough=0.92)

    # Interior Finishes
    M["plaster_cream"]= _simple("KKG_Plaster_Cream", (0.80, 0.76, 0.68), rough=0.80)
    M["plaster_blue"] = _simple("KKG_Plaster_PowderBlue", (0.48, 0.60, 0.74), rough=0.78)
    M["wainscot_wh"]  = _simple("KKG_Wainscot_White", (0.86, 0.84, 0.79), rough=0.38)
    M["ceil_white"]   = _simple("KKG_Ceiling_White", (0.88, 0.86, 0.83), rough=0.86)
    M["oak_floor"]    = _wood_floor("KKG_Oak_Floor", (0.34, 0.20, 0.09), (0.25, 0.14, 0.06), scale=3.2, rough=0.28)
    M["walnut"]       = _wood_floor("KKG_Walnut_Wood", (0.16, 0.08, 0.04), (0.11, 0.05, 0.025), scale=2.5, rough=0.30)
    M["mahogany"]     = _simple("KKG_Mahogany", (0.16, 0.055, 0.03), rough=0.24, coat=0.40)
    M["piano_black"]  = _simple("KKG_Piano_GlossBlack", (0.015, 0.015, 0.018), rough=0.05, coat=0.95)
    M["marble_wh"]    = _simple("KKG_White_Marble", (0.84, 0.82, 0.78), rough=0.18, coat=0.35)
    M["porcelain"]    = _simple("KKG_Porcelain", (0.92, 0.92, 0.90), rough=0.12, coat=0.50)
    M["tile_bath"]    = _wood_floor("KKG_Bath_Subway_Tile", (0.76, 0.82, 0.87), (0.70, 0.77, 0.82), scale=5.0, rough=0.20)
    M["tile_kitchen"] = _wood_floor("KKG_Kitchen_Quarry_Tile", (0.28, 0.24, 0.21), (0.22, 0.19, 0.16), scale=4.5, rough=0.48)
    M["carpet_hall"]  = _simple("KKG_Hall_Carpet_Blue", (0.10, 0.19, 0.34), rough=0.90)
    M["stall_panel"]  = _simple("KKG_Stall_SlateCream", (0.62, 0.65, 0.68), rough=0.36)

    # Upholstery, Linens, Books & Accents
    M["sofa_cream"]   = _simple("KKG_Sofa_Cream", (0.78, 0.74, 0.66), rough=0.86)
    M["sofa_blue"]    = _simple("KKG_Sofa_Blue", (0.13, 0.25, 0.44), rough=0.84)
    M["fabric_gold"]  = _simple("KKG_Accent_Gold", (0.68, 0.52, 0.18), rough=0.80)
    M["linen_white"]  = _simple("KKG_Linen_White", (0.89, 0.88, 0.85), rough=0.88)
    M["book_red"]     = _simple("KKG_Book_Burgundy", (0.36, 0.06, 0.08), rough=0.65)
    M["book_green"]   = _simple("KKG_Book_Forest", (0.07, 0.24, 0.13), rough=0.65)
    M["book_navy"]    = _simple("KKG_Book_Navy", (0.06, 0.12, 0.28), rough=0.65)
    M["book_tan"]     = _simple("KKG_Book_Ochre", (0.56, 0.38, 0.14), rough=0.65)
    M["warm_glow"]    = _simple("KKG_Fixture_WarmGlow", (1.0, 0.94, 0.82), rough=0.25, emit=(1.0, 0.92, 0.76), emit_str=5.5)
    M["hearth_fire"]  = _simple("KKG_Hearth_Embers", (0.95, 0.34, 0.05), rough=0.50, emit=(1.0, 0.40, 0.08), emit_str=10.0)

    # Site & Landscaping (rich deep natural greens & dark red Japanese maple matching photo!)
    M["concrete"]     = _simple("KKG_Courtyard_Walk", (0.54, 0.53, 0.50), rough=0.84)
    M["lawn_grass"]   = _simple("KKG_Courtyard_Lawn", (0.07, 0.20, 0.05), rough=0.88)
    M["mulch"]        = _simple("KKG_Garden_Mulch", (0.11, 0.07, 0.04), rough=0.94)
    M["spruce"]       = _simple("KKG_Evergreen_Spruce", (0.04, 0.14, 0.05), rough=0.78)
    M["boxwood"]      = _simple("KKG_Boxwood_Hedge", (0.06, 0.19, 0.06), rough=0.76)
    M["maple_red"]    = _simple("KKG_Japanese_Maple", (0.18, 0.03, 0.04), rough=0.72)
    M["flower_gold"]  = _simple("KKG_Flower_Daylily", (0.84, 0.54, 0.05), rough=0.62)
    M["flower_purp"]  = _simple("KKG_Flower_Iris", (0.22, 0.18, 0.58), rough=0.64)
    M["bark"]         = _simple("KKG_Tree_Bark", (0.12, 0.08, 0.05), rough=0.90)

    # Packed 2x-Supersampled RGBA Image Textures
    M["tex_monument"]  = _img_mat("KKG_Tex_MonumentSign", "kkg_monument_sign.png", rough=0.68)
    M["tex_portal"]    = _img_mat("KKG_Tex_PortalKKG", "kkg_portal_letters.png", rough=0.66)
    M["tex_charter"]   = _img_mat("KKG_Tex_CharterPlaque", "kkg_charter_plaque.png", rough=0.35)
    M["tex_composite"] = _img_mat("KKG_Tex_Composite", "kkg_composite_wall.png", rough=0.32)
    M["tex_art_parlor"]= _img_mat("KKG_Tex_ArtParlor", "kkg_art_parlor_campus.png", rough=0.38)
    M["tex_art_dining"]= _img_mat("KKG_Tex_ArtDining", "kkg_art_dining_fleur.png", rough=0.38)
    M["tex_art_lib"]   = _img_mat("KKG_Tex_ArtLibrary", "kkg_art_library_crest.png", rough=0.38)
    M["tex_art_flora"] = _img_mat("KKG_Tex_ArtSuiteFloral", "kkg_art_suite_floral.png", rough=0.38)
    M["tex_art_sketch"]= _img_mat("KKG_Tex_ArtSuiteSketch", "kkg_art_suite_purdue.png", rough=0.38)
    M["tex_tv"]        = _img_mat("KKG_Tex_SmartTV", "kkg_tv_recruitment.png", rough=0.18, emit_str=0.85)
    M["tex_laptop"]    = _img_mat("KKG_Tex_Laptop", "kkg_laptop_screen.png", rough=0.18, emit_str=0.65)
    M["tex_clock"]     = _img_mat("KKG_Tex_Clock", "kkg_clock_face.png", rough=0.35)
    M["tex_exit"]      = _img_mat("KKG_Tex_ExitSign", "kkg_exit_sign.png", rough=0.25, emit_str=2.2)
    M["tex_rug_parlor"]= _img_mat("KKG_Tex_RugParlor", "kkg_rug_parlor.png", rough=0.88)
    M["tex_rug_suite"] = _img_mat("KKG_Tex_RugSuite", "kkg_rug_suite.png", rough=0.88)
    M["tex_slate_flr"] = _img_mat("KKG_Tex_GreenSlateFloor", "kkg_green_slate_tile.png", rough=0.36)
    return M
