"""Materials and packed project-relative textures for WALC (second pass r02)."""
import os
import bpy

TEX_REL_DIR = "//../../audit/walc/second_pass/textures"


def _tex_abs(filename):
    base = bpy.path.abspath("//")
    if not base:
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.normpath(os.path.join(base, "textures", filename))
    return os.path.normpath(os.path.join(base, "..", "..", "audit", "walc", "second_pass", "textures", filename))


def load_packed_image(filename, colorspace="sRGB"):
    """Load texture from disk, assign portable project-relative filepath, and pack into .blend."""
    abs_path = _tex_abs(filename)
    img = bpy.data.images.get(filename)
    if img is not None:
        bpy.data.images.remove(img)
    img = bpy.data.images.load(abs_path, check_existing=False)
    img.name = filename
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    img.filepath = f"{TEX_REL_DIR}/{filename}"
    img.pack()
    img.filepath = f"{TEX_REL_DIR}/{filename}"
    return img


def principled(name, color, rough=0.6, metal=0.0, emit=None, emit_strength=2.5, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1.0)
    return m, nt, b


def image_tiled(name, filename, tile_x, tile_y=None, rough=0.85, spec=0.2, bump=0.35, bump_dist=0.004, fit_uv=False, val=1.0, sat=1.0):
    """Image-driven material using UV coords (either world-metre tiling or 0..1 mural fit) with HSV calibration."""
    tile_y = tile_y or tile_x
    m, nt, b = principled(name, (0.35, 0.25, 0.20), rough=rough, spec=spec)
    img = load_packed_image(filename)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    if fit_uv:
        tex.extension = "EXTEND"
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    else:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0 / tile_x, 1.0 / tile_y, 1.0)
        nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    if val != 1.0 or sat != 1.0:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    else:
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if bump > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = bump_dist
        nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def arch_glass(name, tint, refl_tint, shadow_tint, ior=1.52, min_refl=0.14, max_refl=0.58, rough=0.03):
    """Physically plausible architectural glass: Fresnel sky reflection + real light transmission + clean shadows."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = min_refl
    mr.inputs["To Max"].default_value = max_refl

    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (*tint, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (*refl_tint, 1.0)
    gloss.inputs["Roughness"].default_value = rough

    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix_vis.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_vis.inputs[2])

    trans_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_shad.inputs["Color"].default_value = (*shadow_tint, 1.0)
    mix_shad = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_shad.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_shad.inputs[1])
    nt.links.new(trans_shad.outputs["BSDF"], mix_shad.inputs[2])
    nt.links.new(mix_shad.outputs["Shader"], out.inputs["Surface"])

    m.diffuse_color = (*tint, 0.4)
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def fritted_rail_glass(name):
    """Clear glass with subtle vertical white ceramic frit stripes for atrium guardrails (turner_002.jpg)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.18

    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 18.0
    wave.inputs["Distortion"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.68
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.38, 0.38, 0.38, 1.0)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(uv.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.86, 0.92, 0.93, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.88, 0.94, 0.96, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    frit = nt.nodes.new("ShaderNodeBsdfPrincipled")
    frit.inputs["Base Color"].default_value = (0.86, 0.89, 0.90, 1.0)
    frit.inputs["Roughness"].default_value = 0.35

    mix_g = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix_g.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_g.inputs[2])

    mix_f = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix_f.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_f.inputs[1])
    nt.links.new(frit.outputs["BSDF"], mix_f.inputs[2])

    trans_s = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_s.inputs["Color"].default_value = (0.92, 0.95, 0.95, 1.0)
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_f.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(trans_s.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.75, 0.84, 0.86, 0.35)
    return m


def textured_slats(name, c1, c2, gap, w, h, ms, rough=0.58, bump=0.35):
    m, nt, b = principled(name, c1, rough=rough, spec=0.25)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    br.inputs["Mortar Size"].default_value = ms
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*gap, 1.0)
    nt.links.new(uv.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def epdm_roof(name):
    """Dark charcoal EPDM membrane roof with subtle seam & weathering variation (aerial_world_imagery.png)."""
    m, nt, b = principled(name, (0.055, 0.060, 0.065), rough=0.86, spec=0.18)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.25
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.014, 0.016, 0.019, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.028, 0.031, 0.035, 1.0)
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    nt.links.new(noise.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def build_materials():
    """Construct complete calibrated exterior + interior material library for WALC."""
    M = {}
    # Exterior masonry, limestone, roof, frames, glazing (calibrated for Cycles AgX + bright daylight sun)
    M["brick"] = image_tiled("WALC_SP_Brick_Running", "walc_brick_running.png", 2.032, 2.031, rough=0.88, spec=0.12, bump=0.40, val=0.58, sat=1.18)
    M["brickd"] = image_tiled("WALC_SP_Brick_Basketweave", "walc_brick_basketweave.png", 1.7242, 1.7242, rough=0.88, spec=0.12, bump=0.40, val=0.58, sat=1.18)
    M["stone"] = image_tiled("WALC_SP_Limestone", "walc_limestone_ashlar.png", 4.8, 4.8, rough=0.80, spec=0.18, bump=0.20, val=0.78, sat=1.05)
    M["roof"] = image_tiled("WALC_SP_Roof_Tile", "walc_roof_tile.png", 3.6, 3.6, rough=0.72, spec=0.22, bump=0.48, bump_dist=0.012, val=0.62, sat=1.22)
    M["flat"] = epdm_roof("WALC_SP_Flat_Roof")
    M["wframe"] = principled("WALC_SP_Window_Frame_Taupe", (0.20, 0.19, 0.16), rough=0.42, metal=0.25)[0]
    M["frame"] = principled("WALC_SP_Frame_Bronze_Taupe", (0.065, 0.062, 0.054), rough=0.36, metal=0.55)[0]
    M["gutter"] = principled("WALC_SP_Gutter_Bronze", (0.055, 0.042, 0.034), rough=0.38, metal=0.72)[0]
    M["eave"] = principled("WALC_SP_Soffit_Warm_Dark", (0.040, 0.030, 0.024), rough=0.68, metal=0.12)[0]
    M["letter"] = principled("WALC_SP_Letter_Bronze", (0.075, 0.058, 0.042), rough=0.35, metal=0.82)[0]
    M["glass"] = arch_glass(
        "WALC_SP_Glass",
        tint=(0.48, 0.60, 0.66),
        refl_tint=(0.68, 0.80, 0.88),
        shadow_tint=(0.88, 0.92, 0.94),
        min_refl=0.24,
        max_refl=0.62,
        rough=0.025,
    )
    M["canopy"] = arch_glass(
        "WALC_SP_Canopy_Verdigris",
        tint=(0.30, 0.68, 0.64),
        refl_tint=(0.46, 0.80, 0.76),
        shadow_tint=(0.62, 0.86, 0.83),
        min_refl=0.22,
        max_refl=0.55,
        rough=0.04,
    )
    M["intglass"] = arch_glass(
        "WALC_SP_Interior_Glass",
        tint=(0.91, 0.95, 0.96),
        refl_tint=(0.90, 0.95, 0.97),
        shadow_tint=(0.98, 0.99, 0.99),
        min_refl=0.04,
        max_refl=0.22,
        rough=0.02,
    )
    M["railglass"] = fritted_rail_glass("WALC_SP_Rail_Glass")

    # Interior architectural finishes
    M["slab"] = principled("WALC_SP_Concrete_Slab", (0.58, 0.58, 0.56), rough=0.82)[0]
    M["column"] = principled("WALC_SP_Concrete_Column", (0.52, 0.52, 0.50), rough=0.78, spec=0.25)[0]
    M["white"] = principled("WALC_SP_Wall_White", (0.84, 0.83, 0.80), rough=0.84)[0]
    M["theater_wall"] = principled("WALC_SP_Theater_Wall", (0.56, 0.48, 0.34), rough=0.82)[0]
    M["acoustic"] = principled("WALC_SP_Acoustic_Panel", (0.16, 0.17, 0.19), rough=0.92)[0]
    M["carpet_commons"] = image_tiled("WALC_SP_Carpet_Commons", "walc_carpet_commons.png", 4.0, 4.0, rough=0.96, spec=0.08, bump=0.06)
    M["carpet"] = image_tiled("WALC_SP_Carpet", "walc_carpet_reading.png", 4.0, 4.0, rough=0.95, spec=0.08, bump=0.06)
    M["woodfloor"] = textured_slats("WALC_SP_Wood_Floor", (0.38, 0.27, 0.18), (0.32, 0.22, 0.15), (0.16, 0.11, 0.08), 1.4, 0.18, 0.005, rough=0.52, bump=0.08)
    M["tile_walk"] = textured_slats("WALC_SP_Tile_Walkway", (0.42, 0.36, 0.30), (0.36, 0.31, 0.25), (0.22, 0.19, 0.16), 0.9, 0.45, 0.008, rough=0.45, bump=0.06)
    M["wood"] = principled("WALC_SP_Wood_Dark", (0.28, 0.15, 0.08), rough=0.46)[0]
    M["slats"] = textured_slats("WALC_SP_Wood_Slats", (0.34, 0.20, 0.11), (0.28, 0.16, 0.09), (0.03, 0.025, 0.02), 4.0, 0.10, 0.028, rough=0.55, bump=0.42)
    M["steel"] = principled("WALC_SP_Steel_Dark", (0.065, 0.068, 0.072), rough=0.36, metal=0.82)[0]
    M["stainless"] = principled("WALC_SP_Stainless", (0.76, 0.78, 0.80), rough=0.22, metal=0.94)[0]
    M["elev_dark"] = principled("WALC_SP_Elevator_Frame", (0.11, 0.11, 0.12), rough=0.38, metal=0.55)[0]

    # Furniture, accents, murals, lighting
    M["table"] = principled("WALC_SP_Table_White", (0.84, 0.84, 0.82), rough=0.44)[0]
    M["tablewood"] = principled("WALC_SP_Table_Wood", (0.32, 0.18, 0.09), rough=0.38)[0]
    M["chair"] = principled("WALC_SP_Chair_Charcoal", (0.07, 0.07, 0.075), rough=0.72)[0]
    M["seat"] = principled("WALC_SP_Theatre_Seat", (0.08, 0.075, 0.075), rough=0.78)[0]
    M["fabric"] = principled("WALC_SP_Upholstery", (0.26, 0.28, 0.30), rough=0.88)[0]
    M["red"] = principled("WALC_SP_Accent_Red", (0.58, 0.045, 0.045), rough=0.74)[0]
    M["teal"] = principled("WALC_SP_Accent_Teal", (0.12, 0.38, 0.40), rough=0.80)[0]
    M["orange"] = principled("WALC_SP_Accent_Orange", (0.76, 0.27, 0.05), rough=0.72)[0]
    M["lime"] = principled("WALC_SP_Accent_Lime", (0.48, 0.58, 0.12), rough=0.72)[0]
    M["books"] = image_tiled("WALC_SP_Book_Spines", "walc_book_spines.png", 1.85, 2.05, rough=0.72, spec=0.22, bump=0.25, bump_dist=0.008)
    M["curtain"] = principled("WALC_SP_Stage_Curtain", (0.64, 0.42, 0.11), rough=0.82, spec=0.25)[0]
    M["mural"] = image_tiled("WALC_SP_Mural_Sepia", "walc_boilerhouse_mural.png", 1.0, 1.0, rough=0.82, spec=0.12, bump=0.0, fit_uv=True)
    M["painting"] = image_tiled("WALC_SP_Painting", "walc_reading_room_mural.png", 1.0, 1.0, rough=0.68, spec=0.18, bump=0.0, fit_uv=True)
    M["screen"] = principled("WALC_SP_Screen", (0.86, 0.87, 0.88), rough=0.50)[0]
    M["monitor"] = principled("WALC_SP_Monitor", (0.04, 0.06, 0.09), rough=0.15, spec=0.7)[0]
    M["light"] = principled("WALC_SP_Light_Panel", (1.0, 0.98, 0.94), emit=(1.0, 0.97, 0.90), emit_strength=4.5)[0]
    M["theater_led"] = principled("WALC_SP_Theater_LED", (1.0, 0.99, 0.96), emit=(1.0, 0.98, 0.95), emit_strength=14.0)[0]
    M["lampshade"] = principled("WALC_SP_Lamp_Glow", (1.0, 0.92, 0.76), emit=(1.0, 0.88, 0.65), emit_strength=4.2)[0]
    return M
