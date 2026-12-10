"""PBR procedural & 16 packed RGBA texture materials for The Pete Dye Clubhouse (R217)."""
import bpy
from pdc_config import TEX_DIR


def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _pbr(name, color, rough=0.65, metal=0.0, bump_scale=0.0, bump_str=0.0, spec=0.45):
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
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
    """Map world/object coords to (X+Y, Z, 0) so masonry courses run HORIZONTALLY on rotated walls!"""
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


def _fieldstone_indiana(name):
    """Warm golden-buff variegated coursed Indiana ashlar fieldstone matching exterior_04 & exterior_37!"""
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.45
    br.inputs["Scale"].default_value = 1.65
    br.inputs["Brick Width"].default_value = 0.62
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.28
    br.inputs["Color1"].default_value = (0.68, 0.50, 0.27, 1.0)
    br.inputs["Color2"].default_value = (0.45, 0.31, 0.15, 1.0)
    br.inputs["Mortar"].default_value = (0.60, 0.53, 0.42, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 8.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.34
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(vec, ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def _limestone_ashlar(name):
    """Smooth large-format pale Indiana limestone panels w/ crisp recessed ashlar panel joints (ces_web_02/07!)."""
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 0.85
    br.inputs["Brick Width"].default_value = 1.45
    br.inputs["Row Height"].default_value = 0.58
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Color1"].default_value = (0.78, 0.74, 0.66, 1.0)
    br.inputs["Color2"].default_value = (0.72, 0.68, 0.60, 1.0)
    br.inputs["Mortar"].default_value = (0.56, 0.53, 0.47, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.76
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.24
    return m


def _slate_roof_tile(name):
    """Matte dark-charcoal architectural slate roof tiles matching ces_web_02 & exterior_37 (zero glossy glare!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 2.6
    br.inputs["Brick Width"].default_value = 0.48
    br.inputs["Row Height"].default_value = 0.28
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Color1"].default_value = (0.145, 0.155, 0.170, 1.0)
    br.inputs["Color2"].default_value = (0.105, 0.115, 0.128, 1.0)
    br.inputs["Mortar"].default_value = (0.06, 0.065, 0.072, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.14
    return m


def _walnut_millwork(name, c1=(0.105, 0.068, 0.044), c2=(0.062, 0.038, 0.025), rough=0.38):
    """Sleek luxury architectural espresso-walnut wood grain millwork (zero brick joints!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 8.5)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Distortion"].default_value = 1.4
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (*c2, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (*c1, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.42
    return m


def _wood_planks(name, c1, c2, grout, scale=1.8, bw=2.6, rh=0.18, rough=0.40):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Mortar Smooth"].default_value = 0.25
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    return m


def _tile_subway(name):
    m, nt, b, _ = _new_mat(name)
    vec = _wall_uv_vec(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Brick Width"].default_value = 0.58
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Color1"].default_value = (0.86, 0.87, 0.88, 1.0)
    br.inputs["Color2"].default_value = (0.82, 0.84, 0.86, 1.0)
    br.inputs["Mortar"].default_value = (0.60, 0.62, 0.64, 1.0)
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.18
    return m


def _tile_grid(name, c1, c2, grout, scale=2.5, rough=0.30):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def _marble_veined_black(name):
    """Deep honed Nero Marquina black marble w/ delicate warm-gold & cream hairline veins (ktgy_bhp_01.jpg!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.inputs["Scale"].default_value = 1.65
    wv.inputs["Distortion"].default_value = 8.5
    wv.inputs["Detail"].default_value = 5.0
    wv.inputs["Detail Scale"].default_value = 2.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.022, 0.023, 0.026, 1.0)
    e1 = cr.color_ramp.elements.new(0.84)
    e1.color = (0.038, 0.036, 0.040, 1.0)
    e2 = cr.color_ramp.elements.new(0.94)
    e2.color = (0.34, 0.28, 0.20, 1.0)
    cr.color_ramp.elements[-1].position = 1.0
    cr.color_ramp.elements[-1].color = (0.64, 0.56, 0.44, 1.0)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.16
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.65
    return m


def _glass_arch(name):
    """Single-sheet Backfacing architectural glass (0 refraction distortion, bright interior views!)."""
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.88, 0.93, 0.95, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.70, 0.80, 0.86, 1.0)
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
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    b.inputs["Roughness"].default_value = 0.44
    if "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = 0.45
    return m


def _emit(name, color, strength=3.8):
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _tex_mat(name, filename, rough=0.35, emit_str=0.0, alpha_cut=False, tiled_scale=0.0):
    m, nt, b, _ = _new_mat(name)
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    if tiled_scale > 0.0:
        tex.extension = "REPEAT"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (tiled_scale, tiled_scale, 1.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    else:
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
    return {
        # Exterior architecture (photo-matched to exterior_04, exterior_37, ces_web_02/07/08!)
        "Fieldstone": _fieldstone_indiana("PDC_Fieldstone"),
        "Limestone": _limestone_ashlar("PDC_Limestone"),
        "SlateRoof": _slate_roof_tile("PDC_SlateRoof"),
        "BlackMetal": _pbr("PDC_BlackMetal", (0.045, 0.048, 0.054), rough=0.36, metal=0.58),
        "BronzeFrame": _pbr("PDC_BronzeFrame", (0.055, 0.056, 0.060), rough=0.32, metal=0.65),
        "TerracePaver": _tile_grid("PDC_TerracePaver", (0.44, 0.46, 0.48), (0.38, 0.40, 0.42), (0.62, 0.62, 0.60), scale=1.4, rough=0.68),
        "GlassArch": _glass_arch("PDC_Glass_Arch"),
        "GlassFrosted": _glass_frosted("PDC_Glass_Frosted"),
        "UmbrellaCream": _pbr("PDC_UmbrellaCream", (0.86, 0.84, 0.78), rough=0.82),
        # Golf complex site & landscape
        "FairwayTurf": _pbr("PDC_FairwayTurf", (0.14, 0.30, 0.08), rough=0.92, bump_scale=22.0, bump_str=0.14, spec=0.10),
        "PuttingGreen": _pbr("PDC_PuttingGreen", (0.20, 0.40, 0.11), rough=0.88, bump_scale=40.0, bump_str=0.08, spec=0.10),
        "BunkerSand": _pbr("PDC_BunkerSand", (0.82, 0.78, 0.66), rough=0.95, bump_scale=38.0, bump_str=0.24, spec=0.08),
        "Asphalt": _pbr("PDC_Asphalt", (0.14, 0.15, 0.16), rough=0.88, bump_scale=28.0, bump_str=0.20, spec=0.14),
        "ConcreteWalk": _pbr("PDC_ConcreteWalk", (0.68, 0.66, 0.62), rough=0.82, bump_scale=16.0, bump_str=0.08),
        "Mulch": _pbr("PDC_Mulch", (0.16, 0.10, 0.06), rough=0.94, bump_scale=30.0, bump_str=0.28),
        "Bark": _pbr("PDC_Bark", (0.18, 0.13, 0.09), rough=0.92, bump_scale=20.0, bump_str=0.25),
        "LeafA": _pbr("PDC_LeafA", (0.12, 0.27, 0.08), rough=0.78, spec=0.08),
        "LeafB": _pbr("PDC_LeafB", (0.18, 0.34, 0.11), rough=0.76, spec=0.08),
        "LeafC": _pbr("PDC_LeafC", (0.25, 0.39, 0.13), rough=0.76, spec=0.08),
        "PineDark": _pbr("PDC_PineDark", (0.08, 0.18, 0.08), rough=0.82, spec=0.08),
        "FlowerWhite": _pbr("PDC_FlowerWhite", (0.90, 0.89, 0.84), rough=0.72),
        # Interior Boilerhouse Prime & Clubhouse finishes (sleek KTGY espresso walnut, long oak planks & deep black marble!)
        "WalnutDark": _walnut_millwork("PDC_WalnutDark", (0.105, 0.068, 0.044), (0.062, 0.038, 0.025), rough=0.38),
        "WalnutFloor": _wood_planks("PDC_WalnutFloor", (0.18, 0.12, 0.076), (0.13, 0.085, 0.055), (0.06, 0.04, 0.026), scale=2.0, bw=2.8, rh=0.16, rough=0.34),
        "OakLight": _wood_planks("PDC_OakLight", (0.50, 0.36, 0.22), (0.42, 0.30, 0.18), (0.22, 0.15, 0.09), scale=1.8, bw=2.6, rh=0.18, rough=0.40),
        "SlattedOak": _wood_planks("PDC_SlattedOak", (0.52, 0.36, 0.20), (0.40, 0.27, 0.14), (0.09, 0.06, 0.04), scale=2.6, bw=4.0, rh=0.12, rough=0.44),
        "TealFrieze": _pbr("PDC_TealFrieze", (0.16, 0.32, 0.39), rough=0.74),
        "SlateWall": _pbr("PDC_SlateWall", (0.20, 0.26, 0.32), rough=0.76),
        "RestroomPaint": _pbr("PDC_RestroomPaint", (0.76, 0.74, 0.70), rough=0.78),
        "Drywall": _pbr("PDC_Drywall", (0.85, 0.83, 0.79), rough=0.78),
        "CeilingDark": _pbr("PDC_CeilingDark", (0.09, 0.10, 0.11), rough=0.80),
        "CeilingWhite": _pbr("PDC_CeilingWhite", (0.88, 0.87, 0.85), rough=0.80),
        "BlackMarble": _marble_veined_black("PDC_BlackMarble"),
        "PennyMosaic": _tile_grid("PDC_PennyMosaic", (0.86, 0.84, 0.80), (0.80, 0.78, 0.74), (0.56, 0.54, 0.50), scale=16.0, rough=0.28),
        "QuartzWhite": _pbr("PDC_QuartzWhite", (0.86, 0.85, 0.82), rough=0.20),
        "TileSubway": _tile_subway("PDC_TileSubway"),
        "TileFloorBath": _tile_grid("PDC_TileFloorBath", (0.78, 0.79, 0.80), (0.74, 0.75, 0.77), (0.56, 0.57, 0.59), scale=2.8, rough=0.34),
        # Luxury metals, upholstery & bottles
        "BrassGold": _pbr("PDC_BrassGold", (0.76, 0.58, 0.24), rough=0.26, metal=0.88),
        "Chrome": _pbr("PDC_Chrome", (0.86, 0.87, 0.89), rough=0.10, metal=0.96),
        "Stainless": _pbr("PDC_Stainless", (0.70, 0.72, 0.74), rough=0.24, metal=0.88),
        "Mirror": _pbr("PDC_Mirror", (0.94, 0.95, 0.96), rough=0.02, metal=0.98),
        "SteelDark": _pbr("PDC_SteelDark", (0.06, 0.065, 0.075), rough=0.38, metal=0.72),
        "Porcelain": _pbr("PDC_Porcelain", (0.93, 0.93, 0.91), rough=0.12),
        "NavyVelvet": _pbr("PDC_NavyVelvet", (0.06, 0.14, 0.25), rough=0.82),
        "TealVelvet": _pbr("PDC_TealVelvet", (0.04, 0.26, 0.30), rough=0.80),
        "CharcoalVelvet": _pbr("PDC_CharcoalVelvet", (0.14, 0.15, 0.17), rough=0.84),
        "EmeraldDrape": _pbr("PDC_EmeraldDrape", (0.05, 0.14, 0.11), rough=0.86),
        "TableLinen": _pbr("PDC_TableLinen", (0.90, 0.88, 0.84), rough=0.84),
        "BottleAmber": _pbr("PDC_BottleAmber", (0.34, 0.13, 0.02), rough=0.06, metal=0.18, spec=0.85),
        "BottleRuby": _pbr("PDC_BottleRuby", (0.24, 0.03, 0.04), rough=0.06, metal=0.18, spec=0.85),
        "BottleGreen": _pbr("PDC_BottleGreen", (0.04, 0.15, 0.05), rough=0.06, metal=0.18, spec=0.85),
        "BottleClear": _pbr("PDC_BottleClear", (0.68, 0.72, 0.74), rough=0.05, metal=0.22, spec=0.90),
        "PurdueGold": _pbr("PDC_PurdueGold", (0.82, 0.62, 0.14), rough=0.36, metal=0.35),
        "PoleWhite": _pbr("PDC_PoleWhite", (0.90, 0.90, 0.88), rough=0.32, metal=0.20),
        # Emissive luminaires & fireplace glow
        "LightWarm": _emit("PDC_LightWarm", (1.0, 0.92, 0.78), strength=4.2),
        "LightAmber": _emit("PDC_LightAmber", (1.0, 0.72, 0.36), strength=5.0),
        "LightCool": _emit("PDC_LightCool", (0.96, 0.97, 1.0), strength=3.6),
        "FireGlow": _emit("PDC_FireGlow", (1.0, 0.45, 0.10), strength=7.0),
        # 16 packed 2x-supersampled TrueType RGBA textures
        "TexMonument": _tex_mat("PDC_Tex_Monument", "tex_pdc_monument_sign.png", rough=0.40, alpha_cut=True),
        "TexEntry1295": _tex_mat("PDC_Tex_Entry1295", "tex_pdc_entry_1295.png", rough=0.25, emit_str=0.35, alpha_cut=True),
        "TexBHPSign": _tex_mat("PDC_Tex_BHPSign", "tex_pdc_bhp_sign.png", rough=0.25, emit_str=0.45, alpha_cut=True),
        "TexFlagUS": _tex_mat("PDC_Tex_FlagUS", "tex_pdc_flag_us.png", rough=0.78),
        "TexFlagPurdue": _tex_mat("PDC_Tex_FlagPurdue", "tex_pdc_flag_purdue.png", rough=0.78),
        "TexFlagPGA": _tex_mat("PDC_Tex_FlagPGA", "tex_pdc_flag_pga.png", rough=0.78),
        "TexPeteAlice": _tex_mat("PDC_Tex_PeteAlice", "tex_pdc_pete_alice_portrait.png", rough=0.32, emit_str=0.18),
        "TexScorecardArt": _tex_mat("PDC_Tex_ScorecardArt", "tex_pdc_scorecard_art.png", rough=0.35),
        "TexPlaidCarpet": _tex_mat("PDC_Tex_PlaidCarpet", "tex_pdc_plaid_carpet.png", rough=0.90, tiled_scale=0.38),
        "TexCubbyPennant": _tex_mat("PDC_Tex_CubbyPennant", "tex_pdc_cubby_pennant.png", rough=0.40, emit_str=0.45),
        "TexWhiskeyLockers": _tex_mat("PDC_Tex_WhiskeyLockers", "tex_pdc_whiskey_lockers.png", rough=0.35, emit_str=0.55),
        "TexWineCellar": _tex_mat("PDC_Tex_WineCellar", "tex_pdc_wine_cellar.png", rough=0.25, emit_str=0.48),
        "TexProShopSign": _tex_mat("PDC_Tex_ProShopSign", "tex_pdc_proshop_sign.png", rough=0.30, emit_str=0.25),
        "TexCourseMap": _tex_mat("PDC_Tex_CourseMap", "tex_pdc_course_map.png", rough=0.35),
        "TexArtBoilerGolf": _tex_mat("PDC_Tex_ArtBoilerGolf", "tex_pdc_art_boiler_golf.png", rough=0.32),
        "TexArtPeteQuote": _tex_mat("PDC_Tex_ArtPeteQuote", "tex_pdc_art_pete_quote.png", rough=0.35),
        "TexTV": _tex_mat("PDC_Tex_TV", "tex_pdc_tv_leaderboard.png", rough=0.18, emit_str=1.30),
        "TexExitSign": _tex_mat("PDC_Tex_ExitSign", "tex_pdc_exit_sign.png", rough=0.22, emit_str=1.80),
    }
