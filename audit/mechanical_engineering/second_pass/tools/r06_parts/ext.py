# ======================================================================== r03 overrides: exterior
# Appended by audit/mechanical_engineering/second_pass/tools/assemble_r03.py after the Rossen local r5 base.
# Every top-level name defined again in this section replaces the r5 definition (the assembler removes the
# earlier copy), so the code below is the authoritative r03 exterior.
BAR_DEG = math.degrees(math.atan2(U2.y, U2.x))
TEXTS = []  # (name, body, size, (x, y, z), heading, material key) created in main()


def glass_mat(name, tint, refl=(0.9, 0.92, 0.95), rough=0.03, add=0.10, dark=(0.06, 0.08, 0.10)):
    """Daylight glazing: Fresnel-weighted mix of a lightly tinted transparent BSDF and a sharp glossy reflection,
    so a lit interior reads faintly through the glass (brief 1.5 'through the glazing')."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*refl, 1)
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    ad.use_clamp = True
    ad.inputs[1].default_value = add
    mx = nt.nodes.new("ShaderNodeMixShader")
    # r06 (review_r05 I3): the Fresnel node inverts the IOR on back faces, so every ray leaving a thin pane past
    # ~41 degrees was totally reflected and the guard panels rendered near-black; reflect on front faces only
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    fb = nt.nodes.new("ShaderNodeMath")
    fb.operation = "SUBTRACT"
    fb.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], fb.inputs[1])
    fm = nt.nodes.new("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    nt.links.new(fr.outputs[0], fm.inputs[0])
    nt.links.new(fb.outputs[0], fm.inputs[1])
    nt.links.new(fm.outputs[0], ad.inputs[0])
    nt.links.new(ad.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.diffuse_color = (*dark, 1)
    return m


def noise_mat(name, c1, c2, scale, rough):
    """Speckled floor finish (terrazzo, vinyl, carpet, concrete): noise between two colours on metre UVs."""
    m, nt, b = principled(name, c1, rough=rough, spec=0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.38
    cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*[(x + y) / 2 for x, y in zip(c1, c2)], 1)
    return m


def ceiling_tile(name, rot_deg, c=(0.80, 0.80, 0.78), line=(0.50, 0.50, 0.49), size=0.6):
    """Suspended acoustic ceiling: 0.6 m tile grid rotated onto the wing's axes."""
    m, nt, b = principled(name, c, rough=0.9, spec=0.1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*c, 1)
    br.inputs["Color2"].default_value = (*[x * 0.97 for x in c], 1)
    br.inputs["Mortar"].default_value = (*line, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    return m


def checker_mat(name, light, dark, size, rot_deg=0.0, loc=(0.0, 0.0), rough=0.3, spec=0.45, scale=40.0):
    """r04: two-tone checkerboard floor (terrazzo squares of 'size' metres) on rotated metre UVs; each tone is a
    speckled noise ramp between the two colours of its pair (light, dark = (colour_a, colour_b))."""
    m, nt, b = principled(name, light[0], rough=rough, spec=spec)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (loc[0], loc[1], 0.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0 / size
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    for pair, slot in ((light, "Color1"), (dark, "Color2")):
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.38
        cr.color_ramp.elements[0].color = (*pair[0], 1)
        cr.color_ramp.elements[1].position = 0.62
        cr.color_ramp.elements[1].color = (*pair[1], 1)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], ck.inputs[slot])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*[(x + y) / 2 for x, y in zip(light[0], dark[0])], 1)
    return m


def gloss(m, rough, spec=0.5, offset=None):
    """r04: retune a brick() material - glazed finish (lower roughness) and an optional bond offset (0 = stack)."""
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = rough
            n.inputs["Specular IOR Level"].default_value = spec
        elif n.type == "TEX_BRICK" and offset is not None:
            n.offset = offset
    return m


def emit(name, color=(1.0, 0.96, 0.88), strength=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def brick_v(name, c1, c2, c3, mortar, mix3=0.35, w=0.2032, h=0.0677, bump=0.3, var=0.25):
    """r06 (review_r05 M1): variegated clinker brick - the r5 two-tone brick texture plus an independent third tone
    (dark headers / burnt units) picked by a second brick texture whose layout is shifted by whole bricks (so the
    per-brick hash differs), and a soft large-scale noise that varies the wall's value by +/- var."""
    m = brick(name, c1, c2, mortar, w=w, h=h, bump=bump)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    br = next(n for n in nt.nodes if n.type == "TEX_BRICK")
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (7 * w, 4 * h, 0.0)
    b2 = nt.nodes.new("ShaderNodeTexBrick")
    b2.offset = 0.5
    for k in ("Scale", "Brick Width", "Row Height", "Mortar Size", "Bias"):
        b2.inputs[k].default_value = br.inputs[k].default_value
    b2.inputs["Bias"].default_value = 0.0   # tint = per-brick hash in 0..1 (Cycles svm_brick)
    b2.inputs["Color1"].default_value = (1, 1, 1, 1)
    b2.inputs["Color2"].default_value = (0, 0, 0, 1)
    b2.inputs["Mortar"].default_value = (0, 0, 0, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], b2.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(b2.outputs["Color"], sep.inputs["Color"])
    th = nt.nodes.new("ShaderNodeMapRange")   # sharp threshold: the top mix3 share of bricks take tone 3
    th.inputs["From Min"].default_value = 1.0 - mix3 - 0.03
    th.inputs["From Max"].default_value = 1.0 - mix3 + 0.03
    nt.links.new(sep.outputs[0], th.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(th.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(br.outputs["Color"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*c3, 1)
    # keep the mortar joints: where the base texture is mortar (Fac = 1) use the base colour
    mk = nt.nodes.new("ShaderNodeMix")
    mk.data_type = "RGBA"
    nt.links.new(br.outputs["Fac"], mk.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], mk.inputs["A"])
    nt.links.new(br.outputs["Color"], mk.inputs["B"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 1.0 - var
    rm.inputs["To Max"].default_value = 1.0 + var
    rm.inputs["From Min"].default_value = 0.3
    rm.inputs["From Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], rm.inputs["Value"])
    ml = nt.nodes.new("ShaderNodeMix")
    ml.data_type = "RGBA"
    ml.blend_type = "MULTIPLY"
    ml.inputs["Factor"].default_value = 1.0
    nt.links.new(mk.outputs["Result"], ml.inputs["A"])
    nt.links.new(rm.outputs["Result"], ml.inputs["B"])
    nt.links.new(ml.outputs["Result"], b.inputs["Base Color"])
    m.diffuse_color = (*[(x + y) / 2 for x, y in zip(c1, c2)], 1)
    return m


def mats():
    M = {}
    # r06 (review_r05 M1): the 1932/1929/1942 brick is a dark, cool, variegated clinker red-brown with dark
    # headers and a grey mortar (M20, M21, M25 overcast); values are estimates sampled by eye from those photos
    M["brick_old"] = brick_v(PFX + "Brick_1930s_RedBrown", (0.105, 0.036, 0.027), (0.078, 0.030, 0.025),
                             (0.040, 0.022, 0.021), (0.30, 0.285, 0.26), mix3=0.30)
    # r06: Gatewood is a deeper russet red-brown blend (M02, I17), warmer than the old wings
    M["brick_gw"] = brick_v(PFX + "Brick_Gatewood_Red", (0.150, 0.046, 0.026), (0.110, 0.036, 0.022),
                            (0.065, 0.026, 0.018), (0.36, 0.34, 0.30), mix3=0.22, var=0.18)
    M["brick_soldier"] = brick(PFX + "Brick_Gatewood_Soldier_Course", (0.165, 0.050, 0.028), (0.125, 0.040, 0.024),
                               (0.36, 0.34, 0.30), rot=math.radians(90))
    M["brick_pat"] = brick(PFX + "Brick_Patterned_Panel", (0.065, 0.028, 0.022), (0.12, 0.042, 0.03), (0.30, 0.285, 0.26),
                           w=0.2032, h=0.0677, bump=0.6, rot=math.radians(45))
    # the 1932 court facade kept inside the Gatewood atrium is painted (atrium photos)
    M["brick_paint"] = brick(PFX + "Brick_Painted_Atrium_Wall", (0.60, 0.53, 0.42), (0.56, 0.49, 0.39),
                             (0.64, 0.59, 0.50), bump=0.12)
    M["stone"] = principled(PFX + "Limestone_Smooth", (0.50, 0.42, 0.30), rough=0.8, spec=0.2)[0]
    M["stone_old"] = principled(PFX + "Limestone_Weathered_Carved", (0.40, 0.34, 0.25), rough=0.9, spec=0.15)[0]
    # r05 (E4): the gutters/downpipes read as dark weathered bronze-patina, not bright verdigris
    M["copper"] = principled(PFX + "Copper_Patina_Gutter", (0.07, 0.10, 0.085), rough=0.55, metal=0.4)[0]
    M["frame"] = principled(PFX + "Window_Frame_DarkBronze", (0.035, 0.03, 0.025), rough=0.45, metal=0.5)[0]
    M["glass"] = glass_mat(PFX + "Glass_Clear_Window", (0.80, 0.84, 0.86))
    M["glass_dark"] = principled(PFX + "Glass_Dark_Basement", (0.05, 0.07, 0.09), rough=0.06, metal=0.4)[0]
    M["door_glass"] = glass_mat(PFX + "Entry_Glass_Warm", (0.82, 0.80, 0.74), refl=(0.9, 0.88, 0.84))
    # r05 (review_r04 I1): clearer balustrade glass - lighter tint, weaker glancing reflection
    # r06 (review_r05 I3): clear, low-iron guard glass (I14, I27): near-white tint, front-face reflections only
    M["rail_glass"] = glass_mat(PFX + "Int_Balcony_Glass", (0.97, 0.985, 0.98), rough=0.02, add=-0.03)
    M["glassblock"] = principled(PFX + "Glass_Block", (0.30, 0.36, 0.38), rough=0.35, spec=0.6)[0]
    # r05 (E8): lighter gridded glass-block panel for the NE end basement row (M05, 2015)
    M["glassblock_grid"] = brick(PFX + "Glass_Block_Grid", (0.46, 0.52, 0.53), (0.40, 0.46, 0.48), (0.62, 0.62, 0.60),
                                 w=0.19, h=0.19, bump=0.2)
    M["tile_old"] = tile(PFX + "Roof_Tile_1932", (0.24, 0.05, 0.032), (0.19, 0.04, 0.026))
    # r05 (E7): 1929 roof band reads darker brown-red than the 1932 tile in M13/M14
    M["tile_1929"] = tile(PFX + "Roof_Tile_1929", (0.17, 0.045, 0.03), (0.13, 0.035, 0.024))
    # r06 (review_r05 R2/M3): the 1929 gable is a muted brown seam/shingle roof in M16/M17, not clay tile
    M["roof_brown"] = tile(PFX + "Roof_1929_Muted_Brown", (0.105, 0.062, 0.042), (0.09, 0.054, 0.038))
    M["glassblock_unit"] = principled(PFX + "Glass_Block_Unit", (0.52, 0.58, 0.60), rough=0.22, spec=0.7)[0]
    M["tile_gw"] = tile(PFX + "Roof_Tile_Gatewood", (0.30, 0.07, 0.04), (0.26, 0.06, 0.035))
    M["memb_dark"] = principled(PFX + "Roof_Membrane_Dark", (0.04, 0.042, 0.045), rough=0.9)[0]
    # r06 (review_r05 M2): 1942/1948 flats and the 1929 flank decks are dark charcoal membrane/gravel (M16, M17)
    M["memb_gray"] = noise_mat(PFX + "Roof_Membrane_Gray", (0.055, 0.057, 0.06), (0.095, 0.096, 0.097), 18.0, 0.92)
    M["memb_white"] = principled(PFX + "Roof_Membrane_White", (0.72, 0.72, 0.70), rough=0.85)[0]
    M["metal_dark"] = principled(PFX + "Eave_Gutter_Dark", (0.06, 0.06, 0.055), rough=0.4, metal=0.6)[0]
    M["metal_panel"] = principled(PFX + "Rooftop_Metal_Panel", (0.55, 0.57, 0.58), rough=0.4, metal=0.6)[0]
    M["vent"] = principled(PFX + "Roof_Vent_Terracotta", (0.33, 0.10, 0.06), rough=0.6)[0]
    M["letter"] = principled(PFX + "Engraved_Lettering", (0.30, 0.28, 0.23), rough=0.9)[0]
    M["bronze"] = principled(PFX + "Bronze_Lettering", (0.50, 0.34, 0.14), rough=0.3, metal=0.9)[0]
    M["bronze_dark"] = principled(PFX + "Bronze_Plaque", (0.10, 0.065, 0.035), rough=0.4, metal=0.8)[0]
    # ---- r04 exterior additions: portal limestone and carving (M20, M21, M23), Gatewood light-well precast (M19),
    # 1942 roof duct (M16, M17), entrance ramps and guards (M21, M16)
    M["stone_portal"] = principled(PFX + "Limestone_Portal_Smooth", (0.55, 0.51, 0.42), rough=0.85, spec=0.2)[0]
    M["stone_carved"] = carved_mat(PFX + "Limestone_Portal_Carved", (0.53, 0.49, 0.40), (0.33, 0.30, 0.24))
    M["precast_buff"] = principled(PFX + "Precast_Buff_Light_Well", (0.62, 0.55, 0.42), rough=0.85, spec=0.2)[0]
    M["duct"] = principled(PFX + "Rooftop_Duct_Galvanized", (0.66, 0.67, 0.66), rough=0.35, metal=0.85)[0]
    M["steel"] = principled(PFX + "Ramp_Guard_Steel", (0.62, 0.63, 0.62), rough=0.3, metal=0.9)[0]
    M["concrete_ext"] = principled(PFX + "Ramp_Concrete", (0.55, 0.54, 0.51), rough=0.85, spec=0.2)[0]
    # ---- interior finishes (atrium, lab and classroom photos; see interior_layout.md)
    M["int_wall"] = principled(PFX + "Int_Wall_Cream_Plaster", (0.72, 0.68, 0.58), rough=0.85, spec=0.2)[0]
    M["int_wall_gw"] = principled(PFX + "Int_Wall_Gatewood_Beige", (0.70, 0.62, 0.50), rough=0.85, spec=0.2)[0]
    M["chalkboard"] = principled(PFX + "Int_Chalkboard_Slate", (0.035, 0.045, 0.062), rough=0.85, spec=0.15)[0]  # r05 I2
    M["int_white"] = principled(PFX + "Int_Wall_Lab_White", (0.80, 0.80, 0.78), rough=0.85, spec=0.2)[0]
    M["wainscot"] = principled(PFX + "Int_Wainscot_GrayGreen", (0.25, 0.30, 0.26), rough=0.45, spec=0.4)[0]
    M["terrazzo"] = noise_mat(PFX + "Int_Floor_Terrazzo", (0.52, 0.50, 0.46), (0.74, 0.72, 0.67), 38.0, 0.35)
    M["vinyl"] = noise_mat(PFX + "Int_Floor_Vinyl_Speckled", (0.48, 0.48, 0.47), (0.62, 0.62, 0.60), 60.0, 0.5)
    M["carpet"] = noise_mat(PFX + "Int_Floor_Carpet_Gray", (0.24, 0.24, 0.26), (0.31, 0.31, 0.33), 90.0, 1.0)
    M["concrete"] = noise_mat(PFX + "Int_Floor_Sealed_Concrete", (0.40, 0.39, 0.37), (0.50, 0.49, 0.46), 6.0, 0.7)
    M["ceil_bar"] = ceiling_tile(PFX + "Int_Ceiling_Tile_Bar_Axis", -BAR_DEG)
    M["ceil_g3"] = ceiling_tile(PFX + "Int_Ceiling_Tile_Court_Axis", -BAR_DEG - 45.0)
    M["plaster_ceil"] = principled(PFX + "Int_Ceiling_Plaster", (0.80, 0.79, 0.76), rough=0.9, spec=0.1)[0]
    M["wood"] = principled(PFX + "Int_Wood_Handrail", (0.33, 0.19, 0.09), rough=0.45, spec=0.4)[0]
    M["column"] = principled(PFX + "Int_Column_DarkBrown", (0.13, 0.075, 0.045), rough=0.4, spec=0.4)[0]
    M["metal_rail"] = principled(PFX + "Int_Metal_Rail", (0.09, 0.09, 0.09), rough=0.35, metal=0.7)[0]
    M["int_light"] = emit(PFX + "Int_Ceiling_Light_Panel", (1.0, 0.96, 0.88), 2.4)   # r05 I1: brighter (was 1.0)
    M["desk"] = principled(PFX + "Int_Desk_Top", (0.55, 0.45, 0.32), rough=0.5)[0]
    M["furn_dark"] = principled(PFX + "Int_Furniture_Dark_Base", (0.10, 0.10, 0.10), rough=0.6, metal=0.3)[0]
    M["chair"] = principled(PFX + "Int_Chair_Black", (0.03, 0.03, 0.03), rough=0.6)[0]
    M["lab_top"] = principled(PFX + "Int_Lab_Bench_Wood_Top", (0.45, 0.30, 0.16), rough=0.5)[0]
    M["lab_base"] = principled(PFX + "Int_Lab_Bench_Steel", (0.45, 0.47, 0.46), rough=0.45, metal=0.5)[0]
    M["machine"] = principled(PFX + "Int_Machine_Tool_Green", (0.30, 0.38, 0.33), rough=0.5, metal=0.3)[0]
    M["board"] = principled(PFX + "Int_Whiteboard", (0.88, 0.88, 0.88), rough=0.2, spec=0.5)[0]
    M["sofa"] = principled(PFX + "Int_Leather_Sofa", (0.20, 0.10, 0.05), rough=0.45)[0]
    M["clock_face"] = principled(PFX + "Int_Clock_Face", (0.90, 0.90, 0.88), rough=0.3)[0]
    # r04 clock and finish additions (I25 / I26 clock close-ups)
    M["iron_green"] = principled(PFX + "Int_Clock_Cast_Iron_Green", (0.05, 0.15, 0.08), rough=0.45, metal=0.2)[0]
    M["brass"] = principled(PFX + "Int_Clock_Brass_Wheels", (0.66, 0.48, 0.17), rough=0.25, metal=0.95)[0]
    M["oak"] = principled(PFX + "Int_Oak_Light", (0.58, 0.42, 0.24), rough=0.5)[0]
    M["frame_brown"] = principled(PFX + "Int_Clock_Frame_Brown", (0.16, 0.085, 0.06), rough=0.45, metal=0.3)[0]
    M["door"] = principled(PFX + "Int_Door_Wood", (0.40, 0.25, 0.12), rough=0.5)[0]
    # r04 renovated bar corridor (I28 post-2025 photo): light grey speckled resilient floor with dark grey inlay
    # bands, white 2x2 lay-in ceiling with linear LED slots, red-oak doors with vision lites in light grey
    # hollow-metal frames, light grey aluminium storefronts with a frosted film band
    M["vinyl_corr"] = noise_mat(PFX + "Int_Floor_Resilient_LightGray", (0.60, 0.60, 0.58), (0.72, 0.72, 0.70), 140.0, 0.3)
    M["inlay_dark"] = principled(PFX + "Int_Floor_Inlay_DarkGray", (0.11, 0.11, 0.115), rough=0.35, spec=0.4)[0]
    M["ceil_corr"] = ceiling_tile(PFX + "Int_Ceiling_LayIn_2x2_White", -BAR_DEG, c=(0.86, 0.86, 0.85),
                                  line=(0.64, 0.64, 0.63), size=0.6096)
    M["led_slot"] = emit(PFX + "Int_Linear_LED_Slot", (1.0, 0.98, 0.94), 5.0)   # r05 I1: brighter (was 3.0)
    M["oak_door"] = principled(PFX + "Int_Door_Red_Oak_Veneer", (0.42, 0.18, 0.06), rough=0.45, spec=0.4)[0]
    M["frame_grey"] = principled(PFX + "Int_Frame_Hollow_Metal_LightGray", (0.42, 0.44, 0.45), rough=0.4, metal=0.5)[0]
    M["frost"] = principled(PFX + "Int_Glass_Frosted_Film", (0.78, 0.80, 0.80), rough=0.3, spec=0.5)[0]
    # ---- r04 finishes from the post-2025 corridor and room photos (I28, I31, I32/I42, I35, I38, I40; research
    # ANSWER 9/11); colours are photo estimates. Terrazzo squares 3 ft on the bar axis, a square edge on the
    # corridor centre line (b 10.15): Location maps world xy to (u, 10.15 - v) after the -BAR_DEG rotation.
    o, c, s = uv(0, 0), U2.x, U2.y
    tz_loc = (-(c * o.x + s * o.y), (s * o.x - c * o.y) + 10.15)
    M["terrazzo_check"] = checker_mat(PFX + "Int_Floor_Terrazzo_Checkerboard", ((0.58, 0.57, 0.54), (0.70, 0.69, 0.66)),
                                      ((0.33, 0.33, 0.32), (0.43, 0.43, 0.41)), 0.9144, -BAR_DEG, tz_loc)
    M["brick_glazed"] = gloss(brick(PFX + "Int_Brick_Salt_Glazed_Buff", (0.50, 0.30, 0.10), (0.42, 0.24, 0.08),
                                    (0.45, 0.42, 0.36), bump=0.15), 0.25, 0.6)
    M["tile_navy"] = gloss(brick(PFX + "Int_Tile_Navy_Vertical_Stack", (0.015, 0.03, 0.09), (0.02, 0.04, 0.11),
                                 (0.05, 0.06, 0.08), w=0.075, h=0.30, bump=0.1), 0.2, 0.6, offset=0.0)
    M["brick_slate"] = brick(PFX + "Int_Brick_Painted_Slate_Blue", (0.10, 0.13, 0.15), (0.09, 0.115, 0.135),
                             (0.085, 0.11, 0.13), bump=0.3)
    M["donor_black"] = principled(PFX + "Int_Donor_Wall_Black", (0.018, 0.02, 0.024), rough=0.35, spec=0.5)[0]
    M["panel_black"] = principled(PFX + "Int_Exhibit_Panel_Black", (0.025, 0.025, 0.025), rough=0.6)[0]
    M["letter_white"] = principled(PFX + "Int_Wall_Letters_White", (0.85, 0.85, 0.83), rough=0.5)[0]
    M["letter_gold"] = principled(PFX + "Int_Wall_Letters_Gold", (0.62, 0.45, 0.15), rough=0.3, metal=0.9)[0]
    M["red_box"] = principled(PFX + "Int_Exhibit_Case_Red", (0.45, 0.04, 0.03), rough=0.5)[0]
    M["royal_blue"] = principled(PFX + "Int_Wall_Royal_Blue", (0.01, 0.07, 0.40), rough=0.8, spec=0.2)[0]
    M["sage"] = principled(PFX + "Int_Wall_Sage_Green", (0.19, 0.35, 0.16), rough=0.8, spec=0.2)[0]
    M["carpet_blue"] = noise_mat(PFX + "Int_Carpet_Blue_Marbled", (0.01, 0.03, 0.20), (0.14, 0.18, 0.34), 4.0, 1.0)
    M["carpet_marble"] = noise_mat(PFX + "Int_Carpet_Grey_Marbled", (0.16, 0.16, 0.17), (0.34, 0.34, 0.35), 5.0, 1.0)
    M["chair_yellow"] = principled(PFX + "Int_Chair_Yellow", (0.80, 0.50, 0.03), rough=0.5)[0]
    M["chair_grey"] = principled(PFX + "Int_Chair_Grey", (0.24, 0.25, 0.26), rough=0.6)[0]
    M["cabinet_yellow"] = principled(PFX + "Int_Safety_Cabinet_Yellow", (0.85, 0.62, 0.02), rough=0.4, metal=0.3)[0]
    M["pipe_red"] = principled(PFX + "Int_Sprinkler_Main_Red", (0.45, 0.03, 0.02), rough=0.4, metal=0.3)[0]
    M["col_grey"] = principled(PFX + "Int_Steel_Column_Grey", (0.33, 0.35, 0.36), rough=0.45, metal=0.3)[0]
    M["duct_white"] = principled(PFX + "Int_Duct_White", (0.82, 0.82, 0.80), rough=0.5, metal=0.2)[0]
    M["tv_black"] = principled(PFX + "Int_TV_Bezel_Black", (0.01, 0.01, 0.012), rough=0.3, spec=0.6)[0]
    M["tv_screen"] = emit(PFX + "Int_TV_Screen", (0.30, 0.42, 0.62), 0.8)
    M["bench_blue"] = principled(PFX + "Int_Bench_Blue_Upholstery", (0.03, 0.10, 0.30), rough=0.8)[0]
    return M


# ---------------------------------------------------------------- mesh accumulation (r03: per-face materials)
class MB:
    """Accumulates polygons per material; vertical faces get metre-scaled planar UVs, slopes get slope UVs.
    r03: box(..., fm={face key: material}) gives single faces (e.g. the inner wall face 'f2') another material."""

    def __init__(self):
        self.parts = {}

    def poly(self, mat, pts):
        self.parts.setdefault(mat, []).append([Vector(p) for p in pts])

    def box(self, mat, origin, ax, ay, sx, sy, z0, z1, skip=(), fm=None):
        o = Vector((origin[0], origin[1]))
        a = Vector((ax[0], ax[1])) * sx
        b = Vector((ay[0], ay[1])) * sy
        c = [o, o + a, o + a + b, o + b]
        if a.cross(b) < 0:
            c = [o, o + b, o + a + b, o + a]
        lo = [Vector((p.x, p.y, z0)) for p in c]
        hi = [Vector((p.x, p.y, z1)) for p in c]
        faces = {"bottom": [lo[0], lo[3], lo[2], lo[1]], "top": [hi[0], hi[1], hi[2], hi[3]],
                 "f0": [lo[0], lo[1], hi[1], hi[0]], "f1": [lo[1], lo[2], hi[2], hi[1]],
                 "f2": [lo[2], lo[3], hi[3], hi[2]], "f3": [lo[3], lo[0], hi[0], hi[3]]}
        for k, f in faces.items():
            if k not in skip:
                self.poly((fm or {}).get(k, mat), f)

    def build(self, name, M, parent):
        objs = []
        for mat, polys in self.parts.items():
            bm = bmesh.new()
            uvl = bm.loops.layers.uv.new("UVMap")
            for q in polys:
                n = Vector((0, 0, 0))
                for i in range(len(q)):
                    n += q[i].cross(q[(i + 1) % len(q)])
                if n.length < 1e-9:
                    continue
                try:
                    f = bm.faces.new([bm.verts.new(p) for p in q])
                except ValueError:
                    continue
                n.normalize()
                if abs(n.z) > 0.97:
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.x, l.vert.co.y)
                elif abs(n.z) > 0.08:
                    h = Vector((n.x, n.y, 0)).normalized()
                    t = Vector((-h.y, h.x, 0))
                    s = t.cross(n).normalized()  # up-slope direction
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.dot(t), l.vert.co.dot(s))
                else:
                    t = Vector((-n.y, n.x, 0)).normalized()
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.dot(t), l.vert.co.z)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            me = bpy.data.meshes.new(f"{name}_{mat}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(M[mat])
            ob = bpy.data.objects.new(f"{name}_{mat}", me)
            bpy.data.collections[COLL].objects.link(ob)
            ob.parent = parent
            objs.append(ob)
        self.parts = {}
        return objs


# ---------------------------------------------------------------- facade families (r03 re-measured)
# rows: (label, sill z, head z, width, vertical mullions, transom fraction(s) or None[, glass material])
# r06: width may be (each, (centre offsets...)) for several lights per bay (Gatewood paired F1)
GW_R1 = ("1", 0.6, 3.8, (0.74, (-0.50, 0.50)), 0, [0.82])
GW_R2 = ("2", 8.5, 11.7, 1.90, (0.2, 0.8), [0.80])
GW_R3 = ("3", 13.25, 15.35, 1.75, 1, [0.80])


def row_lights(uc, row):
    """r06: (u0, u1) of every light of a facade row centred on uc (one, or several when width is a tuple)."""
    w = row[3]
    if isinstance(w, tuple):
        return [(uc + o - w[0] / 2, uc + o + w[0] / 2) for o in w[1]]
    return [(uc - w / 2, uc + w / 2)]


FAM = {
    # 1932 bar: basement row under the stone water table, two tall floors of three-transom sash pairs, short top
    # floor; sills/heads re-measured on the ruler-scaled 2015 NE-corner photo and the 2015 study sections (r03)
    "old": dict(pitch=3.49, end=1.7, mat="brick_old",
                rows=[("b", 0.4, 2.25, 1.6, 1, [0.5]), ("1", 4.3, 7.2, 1.75, 1, [0.25, 0.5, 0.75]),
                      ("2", 8.75, 11.45, 1.75, 1, [0.25, 0.5, 0.75]), ("3", 13.15, 15.05, 1.5, 1, [0.5])],
                pier=(0.55, 0.10, 3.4, 15.45)),
    # Gatewood: tall floor-1 windows, blank band at the high-bay labs, floor-2 and floor-3 rows (2024 photos)
    # r06 (review_r05 W1; M02, M24, I17): modern dark-bronze aluminium units that fill the pilaster bays - a PAIR of
    # tall narrow F1 lights per bay (width given as (each, centre offsets)), a wide 3-part F2 unit (narrow side
    # lights, wide centre, one slim upper transom) and a wide 2-part F3/F4 unit. Widths are estimates scaled on
    # the 2.23 m g1 bay (M02) - F1 2 x 0.74 m with a 0.26 m brick pier, F2 1.90 m, F3 1.75 m.
    "gw16": dict(pitch=3.25, end=1.2, mat="brick_gw", heads="brick_soldier",
                 rows=[GW_R1, GW_R2, GW_R3], pier=(1.02, 0.12, 0.6, 15.6)),
    "gw20": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[GW_R1, GW_R2, GW_R3, ("4", 16.7, 18.9) + GW_R3[3:]],
                 pier=(1.0, 0.12, 0.6, 19.35)),
    "gw18": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[GW_R1, GW_R2, GW_R3], pier=(1.0, 0.12, 0.6, 15.6)),
    "gw13": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[GW_R1, GW_R2], pier=(1.0, 0.12, 0.6, 12.7)),
    # 1929 / 1942: basement rows sit below the raised ground floors (crawl space), so they get dark glass
    "1929": dict(pitch=4.5, end=1.4, mat="brick_old",
                 rows=[("b", 0.3, 1.1, 2.3, 2, None, "glass_dark"), ("1", 1.9, 4.6, 2.6, 3, 0.7),
                       ("2", 5.4, 8.1, 2.6, 3, 0.7), ("3", 8.9, 11.3, 2.6, 3, 0.7)],
                 pier=(0.8, 0.12, 1.4, 12.4)),
    "1942": dict(pitch=3.4, end=1.3, mat="brick_old",
                 rows=[("b", 0.3, 1.0, 1.7, 1, None, "glass_dark"), ("1", 1.7, 4.2, 2.0, 1, 0.7),
                       ("2", 4.9, 7.2, 2.0, 1, 0.7)], pier=(0.5, 0.08, 1.3, 7.6)),
}
# Gatewood bands: stone base, floor-3 stringcourse, brick eave frieze (the r5 4.6/10.15 courses are not in the photos)
GW_BANDS16 = [(0.0, 0.6, 0.06, "stone"), (12.95, 13.25, 0.18, "stone"), (15.5, 15.75, 0.06, "brick_gw")]
GW_BANDS20 = [(0.0, 0.6, 0.06, "stone"), (12.95, 13.25, 0.18, "stone"), (16.45, 16.7, 0.10, "stone"),
              (19.35, 19.6, 0.06, "brick_gw")]
INNER = {"brick_old": "int_wall", "brick_gw": "int_wall_gw", "brick_paint": "int_wall"}
GI = 0.2  # glass line: window() puts the frames at 0.14-0.20 and the glass at 0.20-0.24 behind the wall face


def wbox(mb, wm, im, A, t, out, a, b, za, zb, ru0, ru1, zlo, zhi, th=WALL_T, gi=GI, voids=()):
    """Wall piece u a..b, z za..zb of a run u ru0..ru1, z zlo..zhi, in two layers (r03 revision): the outer
    gi metres keep the wall material on every face (exterior reveals, returns at the pier steps); the inner layer
    takes the interior finish im on its inner side and on the jambs, heads and sills behind the glass, on a raised
    run base and on run ends that open into a building volume at least as tall as the piece (re-entrant corners,
    pier steps); convex corners keep the wall material so nothing z-fights with the neighbouring outer face.
    voids: openings built separately (portal), whose reveals stay in the wall material."""
    inw = -out
    P = A + t * a
    if not im:
        mb.box(wm, P, t, inw, b - a, th, za, zb)
        return
    e = 1e-4

    def at_void(face):
        for (v0, v1, vz0, vz1) in voids:
            zo = min(zb, vz1) - max(za, vz0) > e
            uo = min(b, v1) - max(a, v0) > e
            if (face == "f1" and abs(b - v0) < e and zo) or (face == "f3" and abs(a - v1) < e and zo) or \
                    (face == "bottom" and abs(za - vz1) < e and uo) or (face == "top" and abs(zb - vz0) < e and uo):
                return True
        return False

    def opens(u, s, d):
        q = A + t * (u + s * 0.05) + inw * d
        return covered((q.x, q.y)) >= zb - 1e-3

    raised = zlo > 0.05
    fo, fi = {}, {"f2": im}
    for key, u, s, ru in (("f1", b, 1.0, ru1), ("f3", a, -1.0, ru0)):
        if at_void(key):
            fo[key] = fi[key] = wm
        elif abs(u - ru) < 1e-6:  # run end: corner, pier step or the edge of a covered stretch
            fi[key] = im if opens(u, s, (gi + th) / 2) else wm
            fo[key] = im if (opens(u, s, gi / 2) and opens(u, s, -0.10)) else wm
        else:  # window jamb
            fi[key] = im
    if za <= zlo + 1e-6:
        fo["bottom"] = fi["bottom"] = im if raised else wm
    else:
        fi["bottom"] = wm if at_void("bottom") else im
    fi["top"] = wm if (zb >= zhi - 1e-6 or at_void("top")) else im
    mb.box(wm, P, t, inw, b - a, gi, za, zb, skip=("f2",), fm=fo)
    mb.box(wm, P + inw * gi, t, inw, b - a, th - gi, za, zb, skip=("f0",), fm=fi)


def window(mb, A, t, out, u0, u1, za, zb, nm, transom, inset=0.2, glass="glass"):
    inw = -out
    mb.box(glass, A + t * u0 + inw * inset, t, inw, u1 - u0, 0.04, za, zb)
    p = A + inw * (inset - 0.06)
    fw = 0.07
    mb.box("frame", p + t * u0, t, inw, fw, 0.06, za, zb)
    mb.box("frame", p + t * (u1 - fw), t, inw, fw, 0.06, za, zb)
    mb.box("frame", p + t * u0, t, inw, u1 - u0, 0.06, za, za + fw)
    mb.box("frame", p + t * u0, t, inw, u1 - u0, 0.06, zb - fw, zb)
    w = u1 - u0
    # r05: nm may be a tuple of mullion fractions (Gatewood narrow side lights) instead of an even count
    fr = list(nm) if isinstance(nm, (list, tuple)) else [k / (nm + 1) for k in range(1, nm + 1)]
    for f in fr:
        uu = u0 + w * f - 0.03
        mb.box("frame", p + t * uu, t, inw, 0.06, 0.06, za, zb)
    for tr in (transom if isinstance(transom, (list, tuple)) else ([transom] if transom else [])):
        zt = za + (zb - za) * tr
        mb.box("frame", p + t * u0, t, inw, w, 0.06, zt, zt + 0.06)
    if za >= 0.5:  # stone sill (doors at grade get none, so nothing drops below z = 0)
        mb.box("stone", A + t * (u0 - 0.08) + out * 0.06, t, inw, w + 0.16, 0.3, za - 0.10, za + 0.03)


def facade(mb, A, B, z_top, fam, openings_extra=(), skip_bay=lambda i, u: False, mat=None, piers=True,
           wall_mat=None, bands=(), z_bottom=0.0, ignore=(), gaps=(), gaps_z=8.0, skip_row=lambda uc, lab: False,
           heads=None, inner="auto", bay_at=None, pier_at=None):
    """Exterior wall from A to B (counter-clockwise polygon edge => outward is to the right of A->B).
    gaps: (u0, u1) spans along the wall with no piers, and no bands below gaps_z (entrance surrounds).
    r03: a row may carry a 7th element (glass material key, or 'void'); the inner wall face gets the interior
    finish (INNER); heads=<material> (or fam['heads']) adds a soldier course over every clear-glazed window."""
    A, B = Vector(A), Vector(B)
    d = B - A
    L = d.length
    if L < 0.4:
        return
    t = d / L
    out = Vector((t.y, -t.x))
    wm = wall_mat or fam["mat"]
    im = INNER.get(wm) if inner == "auto" else inner
    hd = heads or (fam.get("heads") if fam is not None else None)
    holes = []
    if fam is not None:  # r04: bay_at / pier_at give explicit bay centres and pier lines (uneven 1932 rhythm)
        centers, pitch = (list(bay_at), fam["pitch"]) if bay_at is not None else bays(L, fam)
        for i, uc in enumerate(centers):
            if skip_bay(i, uc):
                continue
            for row in fam["rows"]:
                lab, za, zb, w, nm, tr = row[:6]
                if zb > z_top - 0.4 or skip_row(uc, lab):
                    continue
                for (h0, h1) in row_lights(uc, row):
                    holes.append((h0, h1, za, zb, nm, tr) + tuple(row[6:7]))
    for o in openings_extra:
        holes.append(o)
    for (u0, u1, cov) in runs(A, t, out, L, ignore=ignore):
        zb0 = max(z_bottom, cov)
        if zb0 >= z_top - 1e-3:
            continue
        hh = [h for h in holes if h[0] >= u0 - 1e-3 and h[1] <= u1 + 1e-3 and h[2] >= zb0 - 1e-6]
        vd = [h[:4] for h in hh if len(h) > 6 and h[6] == "void"]
        for (a, b, za, zb) in rect_fill(u0, u1, zb0, z_top, [h[:4] for h in hh]):
            wbox(mb, wm, im, A, t, out, a, b, za, zb, u0, u1, zb0, z_top, voids=vd)
        for h in hh:
            g = h[6] if len(h) > 6 else "glass"
            if g == "void":
                continue
            window(mb, A, t, out, h[0], h[1], h[2], h[3], h[4], h[5], glass=g)
            if hd and g == "glass":
                mb.box(hd, A + t * (h[0] - 0.05), t, out, h[1] - h[0] + 0.1, 0.02, h[3], h[3] + 0.22)
        if fam is not None and piers:
            pw, pp, pz0, pz1 = fam["pier"]
            centers, pitch = (list(bay_at), fam["pitch"]) if bay_at is not None else bays(L, fam)
            edges = list(pier_at) if pier_at is not None else \
                [c - pitch / 2 for c in centers] + ([centers[-1] + pitch / 2] if centers else [])
            for ue in edges:
                if any(g0 - pw / 2 <= ue <= g1 + pw / 2 for g0, g1 in gaps):
                    continue
                if u0 + pw / 2 <= ue <= u1 - pw / 2:
                    z0 = max(pz0, zb0)
                    z1 = min(pz1, z_top)
                    if z1 > z0:
                        mb.box(wm, A + t * (ue - pw / 2), t, out, pw, pp, z0, z1)
        for (bz0, bz1, proj, bmat) in bands:
            if bz0 >= zb0 and bz1 <= z_top + 0.01:
                segs = [(u0, u1)]
                for g0, g1 in gaps:  # bands stop at entrance surrounds
                    if bz0 < gaps_z:
                        segs = [s for a, b in segs for s in ((a, min(b, g0)), (max(a, g1), b)) if s[1] - s[0] > 0.01]
                for a, b in segs:
                    mb.box(bmat, A + t * a, t, out, b - a, proj, bz0, bz1)


# ---------------------------------------------------------------- 1932 north wing (r03)
def louvre(mb, P, t, o, w, z0, z1, pitch=0.14):
    """r06: louvred panel on a wall face starting at P, running w along t, projecting along o: dark frame,
    recessed dark back and sloped-looking horizontal slats."""
    mb.box("metal_dark", P, t, o, w, 0.05, z0, z1)
    n = int((z1 - z0 - 0.12) / pitch)
    for k in range(n):
        z = z0 + 0.08 + k * pitch
        mb.box("metal_panel", Vector(P) + Vector(t) * 0.06, t, o, w - 0.12, 0.11, z, z + 0.035)
        mb.box("metal_panel", Vector(P) + Vector(t) * 0.06, t, o, w - 0.12, 0.08, z + 0.035, z + 0.06)


def roof_unit(mb, c, size, z0, h, fans=1):
    """r06: packaged rooftop air handler on a curb at uv centre c: metal cabinet, lid, round fan hoods."""
    la, lb = size
    mb.box("metal_dark", uv(c[0] - la / 2 - 0.1, c[1] - lb / 2 - 0.1), U2, V2, la + 0.2, lb + 0.2, z0, z0 + 0.25)
    mb.box("metal_panel", uv(c[0] - la / 2, c[1] - lb / 2), U2, V2, la, lb, z0 + 0.25, z0 + h)
    mb.box("metal_panel", uv(c[0] - la / 2 - 0.05, c[1] - lb / 2 - 0.05), U2, V2, la + 0.1, lb + 0.1,
           z0 + h, z0 + h + 0.06)
    for k in range(5):  # access-panel seams on the long side
        mb.box("metal_dark", uv(c[0] - la / 2 + la * (k + 0.5) / 5, c[1] - lb / 2 - 0.01), U2, V2, 0.02, 0.02,
               z0 + 0.35, z0 + h - 0.1)
    for k in range(fans):
        fc = uv(c[0] - la / 2 + la * (k + 0.5) / fans, c[1])
        cyl(mb, "metal_dark", (fc.x, fc.y), min(0.55, lb * 0.3), z0 + h + 0.06, z0 + h + 0.32)
        cyl(mb, "vent", (fc.x, fc.y), min(0.45, lb * 0.24), z0 + h + 0.32, z0 + h + 0.36)


def build_1932(mb):
    poly = VOL["w1932"]  # [uv(0,0), uv(69.73,0), uv(69.73,19.55), uv(0,19.55)]
    fam = FAM["old"]
    L = 69.73
    pc = 54.07  # pavilion = bays 3+4 from the NE end (u 50.58..57.56)
    # stone base course, water table under the floor-1 sills, floor-3 sill course, brick frieze and stone cornice
    old_bands = [(0.0, 0.3, 0.06, "stone"), (2.8, 3.4, 0.2, "stone"), (12.95, 13.1, 0.10, "stone"),
                 (15.45, 15.8, 0.10, "brick_old"), (15.8, 16.2, 0.32, "stone")]
    A, B = Vector(uv(L, 0)), Vector(uv(0, 0))  # NW (mall) facade walked NE -> SW
    t = (B - A).normalized()
    out = Vector((t.y, -t.x))
    s_pc = L - pc
    # r04 bay rhythm (research ANSWER 10: plans I02-I05 + M23): fourteen 3.515 m bays SW of the pavilion and three
    # NE of it, piers midway between bays, pavilion piers carrying the downpipes at s_pc +/- 4.85; no pilasters
    pv = 4.85
    bay_u = [1.93 + 3.515 * k for k in range(14)] + [60.53, 64.05, 67.57]
    bay_at = sorted(L - u_ for u_ in bay_u)
    ne = [s for s in bay_at if s < s_pc]
    sw = [s for s in bay_at if s > s_pc]
    pier_at = [ne[0] - 1.76] + [(a + b) / 2 for a, b in zip(ne, ne[1:])] + [s_pc - pv, s_pc + pv] + \
        [(a + b) / 2 for a, b in zip(sw, sw[1:])] + [sw[-1] + 1.76]
    extra = []
    # r04 (research REQ 12a/b; door-scale heights tied to this portal): 0.78 m flanking windows - G 1x2 0.40-2.15
    # under the water table, F1 1x3 4.05-6.35, F2 1x3 from the keystone top to the crest top; no F3 flanking
    # windows (solid brick out to the downpipes, only the triple window over the crest)
    kz = 5.15 + 2.25 + 0.04   # old_portal spring line + R3 (r06: 2.25, no projecting keystone) + moulding
    for side in (-1, 1):
        c = s_pc + side * 3.63
        for (za, zb, tr) in ((0.40, 2.15, [0.5]), (4.05, 6.35, [1 / 3, 2 / 3]), (kz, 9.82, [1 / 3, 2 / 3])):
            extra.append((c - 0.39, c + 0.39, za, zb, 0, tr))
    # r05 (review_r04 E1): the attic triple window is wider - three 0.70 m lights between 0.25 m stone mullions
    # under a continuous stone head and sill (M01, M21, ren22_p01; widths estimated on the 2.10 m door frame)
    for k in (-0.95, 0.0, 0.95):
        extra.append((s_pc + k - 0.35, s_pc + k + 0.35, 13.2, 15.05, 0, None))
    extra.append((s_pc - 1.02, s_pc + 1.02, 0.0, 6.17, 0, None, "void"))  # portal opening (built separately)
    facade(mb, A, B, 16.2, fam, openings_extra=extra, bands=old_bands, gaps=[(s_pc - 2.2, s_pc + 2.2)],
           gaps_z=8.0, bay_at=bay_at, pier_at=pier_at)
    for sg in (-1, 1):  # stone mullions of the triple window (M21)
        mb.box("stone_portal", A + t * (s_pc + sg * 0.475 - 0.125), t, out, 0.25, 0.08, 13.2, 15.05)
    mb.box("stone_portal", A + t * (s_pc - 1.45), t, out, 2.9, 0.10, 15.05, 15.32)   # continuous head
    mb.box("stone_portal", A + t * (s_pc - 1.45), t, out, 2.9, 0.12, 12.98, 13.24)   # continuous sill
    C = A + t * s_pc
    old_portal(mb, C, t, out)
    portal_ramps(mb, C, t, out)
    crest_1932(mb, C, t, out)

    def bay_details(A_, t_, o_, uc):
        # herringbone spandrel between floors 1 and 2 on a stone strip, framed panel lines under the floor-1
        # sills, two-course corbelled head over the floor-2 windows (2015 NE-corner photo, ruler-scaled)
        mb.box("brick_pat", A_ + t_ * (uc - 0.85), t_, o_, 1.7, 0.03, 7.4, 8.6)
        mb.box("stone", A_ + t_ * (uc - 0.95), t_, o_, 1.9, 0.06, 7.3, 7.4)
        mb.box("brick_old", A_ + t_ * (uc - 0.8), t_, o_, 1.6, 0.04, 3.48, 3.52)
        mb.box("brick_old", A_ + t_ * (uc - 0.8), t_, o_, 1.6, 0.04, 4.10, 4.14)
        mb.box("brick_old", A_ + t_ * (uc - 0.975), t_, o_, 1.95, 0.04, 11.55, 11.75)
        mb.box("brick_old", A_ + t_ * (uc - 1.075), t_, o_, 2.15, 0.08, 11.75, 11.9)

    for uc in bay_at:
        bay_details(A, t, out, uc)
    for uu, so in ((s_pc - pv, 0.10), (s_pc + pv, 0.10), (0.40, 0.10), (L - 0.35, 0.03)):  # copper downpipes (M21, M23)
        mb.box("copper", A + t * (uu - 0.08) + out * so, t, out, 0.16, 0.14, 0.0, 15.6)
    # NE end (u = L): 4 bays
    # r05 (review_r04 E8): the NE end basement openings are glass-block panels in the latest photo (M05, 2015);
    # research notes they may have changed in later renovations
    fam_ne = dict(fam, pitch=4.0, rows=[("b", 0.4, 2.25, 1.6, 0, None, "glassblock_grid")] + list(fam["rows"][1:]))
    facade(mb, uv(L, 19.55), uv(L, 0), 16.2, fam_ne, bands=old_bands)
    A2, B2 = Vector(uv(L, 19.55)), Vector(uv(L, 0))
    t2 = (B2 - A2).normalized()
    o2 = Vector((t2.y, -t2.x))
    for uc in bays(19.55, fam_ne)[0]:
        bay_details(A2, t2, o2, uc)
    # SE face (court side): same family where it rises above neighbours
    facade(mb, uv(0, 19.55), uv(L, 19.55), 16.2, fam, bands=old_bands)
    # SW end (u = 0): mostly behind Gatewood; the exposed strip carries one window column (M02, M12)
    sw_ops = [(0.55, 1.75, r[1], r[2], 1, r[5]) for r in fam["rows"]]
    facade(mb, uv(0, 0), uv(0, 19.55), 16.2, None, openings_extra=sw_ops, wall_mat="brick_old", bands=old_bands)
    # roof: truncated hip, eave 16.2, crest 19.0 (LiDAR), flat crown membrane, terracotta vents
    rp = [Vector(p) for p in poly]
    hip_roof(mb, rp, 16.25, [6.0] * 4, 19.0, "tile_old", "memb_dark", over=0.5, fascia="copper")
    # r04: uv is left-handed, so walk the rooftop boxes counter-clockwise in xy (outer face = brick, not int_wall)
    q = ccw([uv(32.0, 12.4), uv(47.3, 12.4), uv(47.3, 19.6), uv(32.0, 19.6)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.35, None, wall_mat="brick_old", z_bottom=16.2)
    flat(mb, "memb_dark", q, 19.35)
    coping(mb, q, 19.45)
    q = ccw([uv(42.0, 19.6), uv(47.3, 19.6), uv(47.3, 23.6), uv(42.0, 23.6)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.8, None, wall_mat="brick_old", z_bottom=11.7, ignore=("w1929",))
    flat(mb, "memb_dark", q, 19.8)
    coping(mb, q, 19.9)
    # r06 (review_r05 E10): central penthouse detail read on the M16/M17 aerials (sizes are estimates): louvred
    # intake panels on the exposed SE (court) and NE faces, a steel door on the SE face, rooftop air handler and
    # exhaust fans (the mall-side face is buried by the hip crown at 19.0)
    for u0 in (33.0, 36.4):
        louvre(mb, uv(u0, 19.6), U2, V2, 2.6, 16.9, 18.9)
    louvre(mb, uv(47.3, 17.6), V2, U2, 1.8, 17.6, 18.9)
    mb.box("metal_dark", uv(40.0, 19.6), U2, V2, 1.0, 0.05, 16.25, 18.4)       # SE door (estimate)
    mb.box("stone", uv(39.85, 19.6), U2, V2, 1.3, 0.08, 18.4, 18.55)            # its head
    roof_unit(mb, (35.2, 15.2), (5.0, 3.4), 19.45, 1.7, fans=2)
    roof_unit(mb, (41.6, 15.4), (3.0, 2.4), 19.45, 1.2, fans=1)
    for u in (11.0, 23.0, 37.0, 49.5, 55.5):
        c = uv(u, 10.6)
        cyl(mb, "vent", c, 0.42, 18.95, 19.75)
        cyl(mb, "vent", c, 0.55, 19.75, 19.9)


# ---------------------------------------------------------------- Gatewood (r03)
def build_g1(mb):
    """Gatewood mall wing: NW face uses the GIS pilaster rhythm (piers at v=2.30, bays at v=2.50). r03: Gatewood
    bands, soldier-course heads, stone caps on the narrow piers and bands on the wide piers, returns to the eave."""
    fam = FAM["gw16"]
    z = 16.0
    rows = fam["rows"]

    def bay_windows(u0, u1):
        c = (u0 + u1) / 2
        return [(h0, h1, r[1], r[2], r[4], r[5]) for r in rows for (h0, h1) in row_lights(c, r)]

    segs = [(-28.61, -26.09, 2.30, "corner"), (-26.09, -25.87, 2.50, None), (-25.87, -20.91, 3.82, "portal"),
            (-20.91, -20.71, 2.50, None), (-20.71, -18.27, 2.30, "pier"), (-18.27, -16.04, 2.50, "bay"),
            (-16.04, -15.02, 2.30, None), (-15.02, -12.79, 2.50, "bay"), (-12.79, -11.77, 2.30, None),
            (-11.77, -9.54, 2.50, "bay"), (-9.54, -8.53, 2.30, None), (-8.53, -6.29, 2.50, "bay"),
            (-6.29, -3.76, 2.30, "pier")]
    for (u0, u1, v, kind) in segs:
        A, B = uv(u1, v), uv(u0, v)
        L = u1 - u0
        if kind == "portal":
            gw_portal(mb, uv(u1, 2.30), uv(u0, 2.30), v)
            continue
        ex = []
        if kind == "bay":
            ex = [(o[0] - u0, o[1] - u0, *o[2:]) for o in bay_windows(u0, u1)]
            ex = [(L - b, L - a, *rest) for (a, b, *rest) in ex]
        elif kind == "corner":
            mb.box("stone", A + (B - A).normalized() * 0.85 + (Vector((-(B - A).y, (B - A).x)).normalized() * -0.05),
                   (B - A).normalized(), Vector((-(B - A).y, (B - A).x)).normalized() * -1, 0.8, 0.06, 0.7, 1.5)
            # r05 (review_r04 E9): the corner stone carries the date '2011' (M02)
            tq = (B - A).normalized()
            Pq = A + tq * 1.25 + Vector((tq.y, -tq.x)) * 0.115
            TEXTS.append(("GW_Cornerstone_2011", "2011", 0.2, (Pq.x, Pq.y, 1.02), math.atan2(tq.y, tq.x), "letter"))
        facade(mb, A, B, z, None, openings_extra=ex, wall_mat="brick_gw", ignore=("g1",), bands=GW_BANDS16,
               heads="brick_soldier")
        if v == 2.30 and kind is None:  # stone caps on the narrow piers (2024 Commons photo)
            c = (u0 + u1) / 2
            mb.box("stone", uv(c - 0.55, v - 0.12), U2, V2, 1.1, 0.32, 3.1, 3.6)
        elif kind in ("pier", "corner"):
            mb.box("stone", uv(u0, v - 0.08), U2, V2, u1 - u0, 0.28, 3.4, 4.0)
    for u in (-26.09, -20.71, -18.27, -16.04, -15.02, -12.79, -11.77, -9.54, -8.53, -6.29):
        mb.box("brick_gw", uv(u, 2.30), V2, U2, 0.2, 0.001, 0.0, z)  # returns between the 2.30 and 2.50 planes
    # NE face, walked ccw (v 14.30 -> 2.30) so 'out' points away from g1; the part hidden by gw_low (v > 5.15,
    # below 13.3) is dropped by runs() and replaced by the int_gw party wall
    facade(mb, uv(-3.76, 14.30), uv(-3.76, 2.30), z, FAM["gw16"], bands=GW_BANDS16, ignore=("g1",))
    facade(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), z, FAM["gw16"], bands=GW_BANDS16)
    facade(mb, uv(-28.61, 2.30), uv(-28.61, 14.30), z, FAM["gw16"], bands=GW_BANDS16)
    q = [Vector(uv(-28.61, 2.30)), Vector(uv(-3.76, 2.30)), Vector(uv(-3.76, 14.30)), Vector(uv(-28.61, 14.30))]
    hip_roof(mb, q, 16.0, [6.0] * 4, 19.0, "tile_gw", "tile_gw", over=0.6)


def gw_portal(mb, A, B, v_door):
    """Gatewood portal bay (r03 rebuild; 2024 Commons view, Scholer 0727-35, study photos x483-x486), walked NE -> SW
    from A (u -20.91) to B (u -25.87) on the v = 2.30 plane: limestone arch on square piers (plinth, two fillets,
    capital) with a flat lintel carrying the bronze 'ROGER B. GATEWOOD WING' plaque, a moulded voussoir ring with
    keystone and brick tympanum, an open porch (stone soffit, paving) in front of the recessed glazed entry, a glazed
    side door SW of the arch, and the two-bay upper wall with a continuous floor-2 sill, the floor-3 stringcourse
    and the eave frieze."""
    A, B = Vector(A), Vector(B)
    L = (B - A).length
    t = (B - A) / L
    out = Vector((t.y, -t.x))
    inw = -out
    rec = v_door - 2.30
    zs, sc, r_in, r_out = 5.35, 2.0, 1.42, 2.05
    pf = 0.55

    def at(s, d=0.0):
        return A + t * s + out * d

    # porch: paving, side walls, soffit and the glazed back wall at v_door
    mb.box("stone", at(-0.05, pf), t, inw, 4.1, pf + rec, 0.0, 0.06)
    for s0, s1 in ((-0.3, 0.0), (4.0, 4.12)):
        mb.box("brick_gw", at(s0, -0.15), t, inw, s1 - s0, rec - 0.15, 0.0, 4.8)
    mb.box("stone", at(0.0, -0.15), t, inw, 4.0, rec - 0.15, 4.8, 5.0)
    D = at(0.0, -rec)
    window(mb, D, t, out, 0.6, 3.4, 0.06, 4.6, 3, [0.78], inset=0.05, glass="door_glass")
    for (a_, b_, za, zb) in rect_fill(0.0, 4.0, 0.0, 7.8, [(0.6, 3.4, 0.06, 4.6)]):
        wbox(mb, "brick_gw", "int_wall_gw", D, t, out, a_, b_, za, zb, 0.0, 4.0, 0.0, 7.8, th=0.3, gi=0.05)
    # arch piers
    for s0, s1 in ((-0.05, 1.0), (3.0, 4.05)):
        w = s1 - s0
        mb.box("stone", at(s0, pf), t, inw, w, pf + 0.15, 0.0, zs - 0.35)
        mb.box("stone", at(s0 - 0.04, pf + 0.05), t, inw, w + 0.08, pf + 0.2, 0.0, 1.1)
        for z0, z1 in ((1.25, 1.43), (4.15, 4.3)):
            mb.box("stone", at(s0 - 0.02, pf + 0.03), t, inw, w + 0.04, pf + 0.18, z0, z1)
        mb.box("stone", at(s0 - 0.06, pf + 0.07), t, inw, w + 0.12, pf + 0.22, zs - 0.35, zs)
    # lintel with the bronze plaque and lettering
    mb.box("stone", at(1.0, 0.5), t, inw, 2.0, 0.65, 4.8, 5.3)
    mb.box("bronze_dark", at(1.15, 0.515), t, inw, 1.7, 0.015, 4.85, 5.2)
    C = at(sc, 0.518)
    hdg = math.atan2(t.y, t.x)
    TEXTS.append(("GW_Plaque_0", "ROGER B. GATEWOOD WING", 0.13, (C.x, C.y, 5.03), hdg, "bronze"))
    TEXTS.append(("GW_Plaque_1", "OF MECHANICAL ENGINEERING", 0.085, (C.x, C.y, 4.885), hdg, "bronze"))
    # voussoir ring with inner and outer fasciae, keystone, tympanum
    Cc = at(sc)
    n = 18

    def ring(r0, r1, d0, d1, mat):
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            p = [(r0, a0), (r1, a0), (r1, a1), (r0, a1)]
            qf = [Vector(((Cc + t * (r * math.cos(a)) + out * d1).x, (Cc + t * (r * math.cos(a)) + out * d1).y,
                          zs + r * math.sin(a))) for r, a in p]
            qb = [Vector(((Cc + t * (r * math.cos(a)) + out * d0).x, (Cc + t * (r * math.cos(a)) + out * d0).y,
                          zs + r * math.sin(a))) for r, a in p]
            mb.poly(mat, qf[::-1])
            for k in range(4):
                mb.poly(mat, [qf[k], qb[k], qb[(k + 1) % 4], qf[(k + 1) % 4]])

    ring(r_in, r_out, 0.0, 0.5, "stone")
    ring(r_in, r_in + 0.1, 0.5, 0.55, "stone")
    ring(r_out - 0.1, r_out, 0.5, 0.55, "stone")
    mb.box("stone", Cc - t * 0.3 + out * 0.62, t, inw, 0.6, 0.62, 6.6, 7.75)
    tym = [Vector(((Cc + t * (r_in * math.cos(math.pi * i / n)) - out * 0.05).x,
                   (Cc + t * (r_in * math.cos(math.pi * i / n)) - out * 0.05).y, zs + r_in * math.sin(math.pi * i / n)))
           for i in range(n + 1)]
    mb.poly("brick_gw", tym[::-1])
    mb.box("brick_gw", at(1.0, 0.0), t, inw, 2.0, 0.1, 5.3, zs)
    spand = [Vector((at(-0.05).x, at(-0.05).y, zs)), Vector((at(-0.05).x, at(-0.05).y, 7.8)),
             Vector((at(4.05).x, at(4.05).y, 7.8)), Vector((at(4.05).x, at(4.05).y, zs))]
    spand += [Vector(((Cc + t * (r_out * math.cos(math.pi * i / n))).x, (Cc + t * (r_out * math.cos(math.pi * i / n))).y,
                      zs + r_out * math.sin(math.pi * i / n))) for i in range(1, n)]
    mb.poly("brick_gw", spand[::-1])
    # glazed side door SW of the arch
    for (a_, b_, za, zb) in rect_fill(4.05, L, 0.0, 7.8, [(4.2, 4.9, 0.0, 3.2)]):
        wbox(mb, "brick_gw", "int_wall_gw", A, t, out, a_, b_, za, zb, 4.05, L, 0.0, 7.8)
    window(mb, A, t, out, 4.2, 4.9, 0.0, 3.2, 0, [0.8], glass="door_glass")
    # upper wall: two windows per floor, continuous floor-2 sill, stringcourse, frieze
    # r06 (review_r05 W1): same modern aluminium system as the bays - 3-part F2, 2-part F3 (M02, I17)
    holes = [(0.45, 2.15, 8.6, 11.7), (2.81, 4.51, 8.6, 11.7), (0.55, 2.05, 13.25, 15.35), (2.91, 4.41, 13.25, 15.35)]
    for (a_, b_, za, zb) in rect_fill(0.0, L, 7.8, 16.0, holes):
        wbox(mb, "brick_gw", "int_wall_gw", A, t, out, a_, b_, za, zb, 0.0, L, 7.8, 16.0)
    for (a_, b_, za, zb) in holes:
        window(mb, A, t, out, a_, b_, za, zb, (0.2, 0.8) if zb < 12 else 1, [0.80])
        mb.box("brick_soldier", A + t * (a_ - 0.05), t, out, b_ - a_ + 0.1, 0.02, zb, zb + 0.22)
    mb.box("stone", A + t * 0.05, t, out, L - 0.1, 0.04, 8.45, 8.62)
    mb.box("stone", A, t, out, L, 0.18, 12.95, 13.25)
    mb.box("brick_gw", A, t, out, L, 0.06, 15.5, 15.75)


def build_gatewood(mb):
    build_g1(mb)
    # west wing: GIS north-south west wall, other walls on the courtyard block's 45-degree frame; eave 15.8
    g2 = ccw([tuple(p) for p in VOL["g2_west"]])
    build_quad_block(mb, g2, 15.8, FAM["gw16"], GW_BANDS16, lambda P: roof_g2(mb, P))
    # courtyard block: eave 20.0, equal 6.5 m hip bands rising to the 23.0 light-well rim, well floor 17.8
    g3 = ccw([tuple(p) for p in VOL["g3_court"]])
    S = [Vector(p) for p in VOL["g3_south"]]
    fam = FAM["gw20"]
    facade(mb, S[0], S[1], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[1], S[2], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    rec_ops = [(0.5, 6.9, 0.0, 4.3, 5, 0.7, "door_glass")]  # recessed south entrance storefront
    facade(mb, S[2], S[3], 20.0, dict(fam, rows=fam["rows"][1:]), openings_extra=rec_ops, bands=GW_BANDS20,
           ignore=("g3",))
    facade(mb, S[3], S[4], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[4], S[5], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    P = [Vector(p) for p in g3]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a.y < -25 and b.y < -25:
            continue  # south edge handled above
        facade(mb, a, b, 20.0, fam, bands=GW_BANDS20)
    hip_roof(mb, P, 20.0, [6.5] * 4, 23.0, "tile_gw", "memb_white", over=0.6, well=([6.5] * 4, 23.0, 17.8))
    # low connector over the atrium (roof 12.7) with the five pyramid skylights over void B (r04: ANSWER 9, p46)
    for poly in VOL["gw_low"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            facade(mb, P[i], P[(i + 1) % len(P)], 13.3, FAM["gw13"], bands=GW_BANDS16[:1])
        slab(mb, P, [sky_poly(c, SKY_R) for c in skylights()], 12.7, 0.0, "memb_white", None, None)
        coping(mb, P, 13.3)
    for c in skylights():
        skylight(mb, c)
    for poly in VOL["gw_east"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            facade(mb, P[i], P[(i + 1) % len(P)], 19.2, dict(FAM["gw18"], end=0.45, pitch=2.9), bands=GW_BANDS16)
        flat(mb, "memb_white", P, 17.8)
        coping(mb, P, 19.2)
    q = [uv(18.0, 43.0), uv(23.2, 43.0), uv(23.2, 52.6), uv(18.0, 52.6)]  # brick rooftop enclosure (LiDAR 21.7)
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 21.7, None, wall_mat="brick_gw", z_bottom=17.8)
    flat(mb, "memb_white", [(p.x, p.y) for p in inset_poly([Vector(p) for p in q], [0.3] * 4)], 21.0)
    coping(mb, q, 21.75)
    for k in range(2):
        mb.box("metal_dark", uv(18.6 + k * 2.5, 43.0), U2, -V2, 1.6, 0.04, 18.6, 19.8)
    # r06 (review_r05 E10): SW mechanical penthouse (M16, M17; sizes estimated): louvre bands on the long faces,
    # air-handling units with fan hoods on its roof, an exhaust fan curb
    for v0 in (44.0, 47.6):
        louvre(mb, uv(18.0, v0), V2, -U2, 3.0, 18.4, 20.9)
        louvre(mb, uv(23.2, v0), V2, U2, 3.0, 18.4, 20.9)
    roof_unit(mb, (20.6, 45.4), (3.4, 3.2), 21.0, 1.6, fans=2)
    roof_unit(mb, (20.6, 50.4), (2.8, 2.4), 21.0, 1.1, fans=1)
    q = [uv(10.8, 31.0), uv(23.0, 31.0), uv(23.0, 36.8), uv(10.8, 36.8)]  # ribbed metal-clad box (M13, LiDAR 16.3)
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 15.6, None, wall_mat="metal_panel", z_bottom=12.7)
    a, b, c, d = [Vector((p.x, p.y, 15.6)) for p in q]
    r0, r1 = Vector((*uv(10.8, 33.9), 16.4)), Vector((*uv(23.0, 33.9), 16.4))
    mb.poly("metal_panel", [a, b, r1, r0])
    mb.poly("metal_panel", [c, d, r0, r1])
    mb.poly("metal_panel", [d, a, r0])
    mb.poly("metal_panel", [b, c, r1])
    for k in range(1, 21):
        mb.box("metal_dark", uv(10.8 + k * 0.6, 31.0), U2, -V2, 0.04, 0.03, 13.0, 15.5)
    for c in ((3.6, -13.6), (4.6, -15.4)):  # exhaust stacks (LiDAR 23.3)
        cyl(mb, "metal_panel", c, 0.42, 17.8, 23.3)
    build_side_entry(mb)
    build_dock(mb)
    build_annex_108(mb)
