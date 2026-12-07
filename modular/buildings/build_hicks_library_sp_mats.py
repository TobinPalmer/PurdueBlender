# Hicks Library second pass - procedural materials (imported by build_hicks_library_second_pass.py)
import bpy, math

def _nt(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled'); p.location = (300, 0)
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, p, out

def _set(p, k, v):
    try:
        p.inputs[k].default_value = v
    except Exception:
        pass

def _rgba(c):
    return (c[0], c[1], c[2], 1.0)

def _uv(nt):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    return tc.outputs['UV']

def _math(nt, op, a, b=None, c=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def _mix(nt, fac, a, b, blend='MIX'):
    """RGBA mix; fac/a/b may be sockets or constants."""
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'
    try:
        n.blend_type = blend
    except Exception:
        pass
    fi = [s for s in n.inputs if s.name == 'Factor' and s.type == 'VALUE'][0]
    ai = [s for s in n.inputs if s.name == 'A' and s.type == 'RGBA'][0]
    bi = [s for s in n.inputs if s.name == 'B' and s.type == 'RGBA'][0]
    ro = [s for s in n.outputs if s.name == 'Result' and s.type == 'RGBA'][0]
    for sock, v in ((fi, fac), (ai, a), (bi, b)):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = _rgba(v) if len(v) == 3 else v
        else:
            nt.links.new(v, sock)
    return ro

def _ramp(nt, fac, c0, c1, p0=0.0, p1=1.0):
    r = nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = p0; e[0].color = _rgba(c0)
    e[1].position = p1; e[1].color = _rgba(c1)
    nt.links.new(fac, r.inputs['Fac'])
    return r.outputs['Color']

def _noise(nt, vec, scale, detail=4.0, rough=0.55):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    try:
        n.inputs['Roughness'].default_value = rough
    except Exception:
        pass
    nt.links.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']

def _bump(nt, p, height, strength, dist):
    b = nt.nodes.new('ShaderNodeBump'); b.invert = True
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = dist
    nt.links.new(height, b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], p.inputs['Normal'])

def plain(name, col, rough=0.8, metal=0.0, spec=0.4, emit=None, estr=0.0):
    m, nt, p, _ = _nt(name)
    _set(p, 'Base Color', _rgba(col)); _set(p, 'Roughness', rough)
    _set(p, 'Metallic', metal); _set(p, 'Specular IOR Level', spec)
    if emit is not None:
        _set(p, 'Emission Color', _rgba(emit)); _set(p, 'Emission Strength', estr)
    m.diffuse_color = _rgba(col)
    return m

def noisy(name, c0, c1, scale, rough=0.8, bumpstr=0.0, fine=0.0, famp=(0.85, 1.12), spec=0.3):
    """Low-frequency colour noise; optional fine grain (fine = noise scale per metre) multiplied in."""
    m, nt, p, _ = _nt(name)
    uv = _uv(nt)
    f = _noise(nt, uv, scale)
    col = _ramp(nt, f, c0, c1, 0.3, 0.7)
    hb = f
    if fine > 0:
        f2 = _noise(nt, uv, fine, 6.0, 0.6)
        v2 = _ramp(nt, f2, (famp[0],) * 3, (famp[1],) * 3, 0.3, 0.7)
        col = _mix(nt, 1.0, col, v2, 'MULTIPLY'); hb = f2
    nt.links.new(col, p.inputs['Base Color'])
    _set(p, 'Roughness', rough); _set(p, 'Specular IOR Level', spec)
    if bumpstr > 0:
        _bump(nt, p, hb, bumpstr, 0.02)
    m.diffuse_color = _rgba(c0)
    return m

def brick(name, c1, c2, mortar, width, row, msize, offset=0.5, freq=2, rough=0.85,
          vary=(0.85, 1.12), vscale=1.6, bump=0.35, bias=0.0, swap=False):
    """TexBrick in UV metres (Scale 1). Multiplied by low-frequency noise.
    swap=True feeds (v, u): brick length runs along V (e.g. down the fall line of a slope)."""
    m, nt, p, _ = _nt(name)
    uv = _uv(nt)
    bv = uv
    if swap:
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv, sp.inputs[0])
        cb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(sp.outputs[1], cb.inputs[0]); nt.links.new(sp.outputs[0], cb.inputs[1])
        bv = cb.outputs[0]
    b = nt.nodes.new('ShaderNodeTexBrick')
    b.offset = offset; b.offset_frequency = freq; b.squash = 1.0; b.squash_frequency = 2
    b.inputs['Color1'].default_value = _rgba(c1)
    b.inputs['Color2'].default_value = _rgba(c2)
    b.inputs['Mortar'].default_value = _rgba(mortar)
    b.inputs['Scale'].default_value = 1.0
    b.inputs['Mortar Size'].default_value = msize
    try:
        b.inputs['Mortar Smooth'].default_value = 0.15
    except Exception:
        pass
    b.inputs['Bias'].default_value = bias
    b.inputs['Brick Width'].default_value = width
    b.inputs['Row Height'].default_value = row
    nt.links.new(bv, b.inputs['Vector'])
    f = _noise(nt, uv, vscale)
    v = _ramp(nt, f, (vary[0],) * 3, (vary[1],) * 3, 0.25, 0.75)
    col = _mix(nt, 1.0, b.outputs['Color'], v, 'MULTIPLY')
    nt.links.new(col, p.inputs['Base Color'])
    _set(p, 'Roughness', rough); _set(p, 'Specular IOR Level', 0.3)
    if bump > 0:
        _bump(nt, p, b.outputs['Fac'], bump, 0.006)
    m.diffuse_color = _rgba(c1)
    return m

def herringbone(name, c0, c1, mortar, w=0.1, mw=0.03, rough=0.8):
    """45-degree herringbone of 2w x w pavers in UV metres."""
    m, nt, p, _ = _nt(name)
    uv = _uv(nt)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv, sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    k = 1.0 / (math.sqrt(2.0) * w)
    x = _math(nt, 'MULTIPLY', _math(nt, 'ADD', u, v), k)
    y = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', v, u), k)
    i = _math(nt, 'FLOOR', x); j = _math(nt, 'FLOOR', y)
    t = _math(nt, 'ADD', _math(nt, 'SUBTRACT', j, i), 1.0)
    e = _math(nt, 'SUBTRACT', t, _math(nt, 'MULTIPLY', _math(nt, 'FLOOR', _math(nt, 'DIVIDE', t, 4.0)), 4.0))
    isH = _math(nt, 'LESS_THAN', e, 1.5)
    xs = _math(nt, 'SUBTRACT', i, _math(nt, 'LESS_THAN', e, 0.5))
    ys = _math(nt, 'SUBTRACT', j, _math(nt, 'GREATER_THAN', e, 2.5))
    dx = _math(nt, 'SUBTRACT', x, xs); dy = _math(nt, 'SUBTRACT', y, ys)
    dd = _math(nt, 'SUBTRACT', dx, dy)
    L = _math(nt, 'ADD', dy, _math(nt, 'MULTIPLY', isH, dd))
    S = _math(nt, 'SUBTRACT', dx, _math(nt, 'MULTIPLY', isH, dd))
    edge = _math(nt, 'MINIMUM', _math(nt, 'MINIMUM', L, _math(nt, 'SUBTRACT', 2.0, L)),
                 _math(nt, 'MINIMUM', S, _math(nt, 'SUBTRACT', 1.0, S)))
    mort = _math(nt, 'LESS_THAN', edge, mw)
    cx = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(xs, cx.inputs[0]); nt.links.new(ys, cx.inputs[1])
    nt.links.new(_math(nt, 'MULTIPLY', isH, 7.3), cx.inputs[2])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    try:
        wn.noise_dimensions = '3D'
    except Exception:
        pass
    nt.links.new(cx.outputs[0], wn.inputs['Vector'])
    pc = _ramp(nt, wn.outputs['Value'], c0, c1)
    f = _noise(nt, uv, 1.2)
    vv = _ramp(nt, f, (0.88,) * 3, (1.1,) * 3, 0.25, 0.75)
    pc2 = _mix(nt, 1.0, pc, vv, 'MULTIPLY')
    col = _mix(nt, mort, pc2, mortar)
    nt.links.new(col, p.inputs['Base Color'])
    _set(p, 'Roughness', rough); _set(p, 'Specular IOR Level', 0.3)
    _bump(nt, p, mort, 0.25, 0.004)
    m.diffuse_color = _rgba(c0)
    return m

def glass(name, ior=2.2, tcol=(0.2, 0.19, 0.17), gcol=(0.9, 0.9, 0.9), rough=0.03):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = ior
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = tuple(tcol) + (1,)
    try:
        gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    except Exception:
        gl = nt.nodes.new('ShaderNodeBsdfAnisotropic')
    gl.inputs['Color'].default_value = tuple(gcol) + (1,)
    gl.inputs['Roughness'].default_value = rough
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs['Fac'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.1, 0.11, 0.12, 0.4)
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    return m

def build_all(P):
    """P: dict of tunable colours. Returns dict of materials."""
    M = {}
    M['brick'] = brick('HIKS_SP_Brick_Wall', P['brick_c1'], P['brick_c2'], P['brick_mortar'],
                       0.2032, 0.0677, 0.0095, vary=P['brick_vary'], vscale=2.2)
    # berm field (PHYS23 zoom): brick-on-edge pavers in running bond, length down the fall line (V); r02 (review F9):
    # buff/orange-brown variegation and dark, recessed (shadowed, sand-filled) joints
    M['berm'] = brick('HIKS_SP_Brick_Berm_Pavers', P['paver_c0'], P['paver_c1'], P['paver_mortar'],
                      0.2032, 0.0677, 0.007, offset=0.5, freq=2, vary=(0.78, 1.18), vscale=1.1, bump=0.4, swap=True)
    # toe band and hip bands: single course of pavers laid across the band
    M['soldier'] = brick('HIKS_SP_Brick_Curb_Soldier', P['paver_c0'], P['paver_c1'], P['paver_mortar'],
                         0.0677, 0.2032, 0.005, offset=0.0, freq=1, vary=(0.85, 1.05), bump=0.3)
    M['hipband'] = brick('HIKS_SP_Brick_Hip_Band', P['paver_c0'], P['paver_c1'], P['paver_mortar'],
                         0.0677, 0.21, 0.005, offset=0.0, freq=1, vary=(0.84, 1.02), bump=0.3)
    M['concrete'] = brick('HIKS_SP_Concrete_Paving', P['conc_c1'], P['conc_c2'], P['conc_joint'],
                          1.5, 1.5, 0.008, offset=0.0, freq=1, vary=(0.9, 1.08), vscale=0.6, bump=0.3, rough=0.9)
    M['lawn'] = noisy('HIKS_SP_Lawn', P['lawn_c0'], P['lawn_c1'], 1.3, rough=0.95, bumpstr=0.25, fine=55.0, famp=(0.7, 1.2), spec=0.06)
    M['soil'] = plain('HIKS_SP_Soil_Section', P['soil'], 0.95)
    M['membrane'] = noisy('HIKS_SP_Roof_Membrane', P['membrane'], tuple(c * 0.92 for c in P['membrane']), 0.4, rough=0.6)
    M['bronze'] = plain('HIKS_SP_Dark_Bronze_Metal', P['bronze'], 0.38, 0.65, 0.5)
    # PHYS23 5x zoom of the east recess head: thin dark band at the lintel edge, light soffit behind it
    M['fascia'] = noisy('HIKS_SP_Fascia_Dark_Band', P['fascia'], tuple(c * 0.9 for c in P['fascia']), 3.0, rough=0.45)
    M['soffit'] = noisy('HIKS_SP_Soffit_Panel', P['soffit'], tuple(c * 0.93 for c in P['soffit']), 2.0, rough=0.7)
    M['limestone'] = noisy('HIKS_SP_Limestone', P['limestone'], tuple(c * 0.9 for c in P['limestone']), 6.0, rough=0.8, bumpstr=0.1)
    M['plaster'] = plain('HIKS_SP_Interior_Plaster', P['plaster'], 0.9)
    M['floor'] = plain('HIKS_SP_Lobby_Floor', P['floor'], 0.35)
    M['glass'] = glass('HIKS_SP_Storefront_Glass')
    M['panel'] = plain('HIKS_SP_Ceiling_Light_Panel', (0.9, 0.9, 0.88), 0.5, emit=(1.0, 0.95, 0.85), estr=P['panel_strength'])
    M['core'] = plain('HIKS_SP_Lobby_Core_Finish', P['core'], 0.8)
    M['dark'] = plain('HIKS_SP_Dark_Interior_Backing', (0.05, 0.05, 0.05), 0.9)
    # r02: slot glazing reads near-black in PHYS23 and the 1982 photos (deep-set, tinted): low reflectance
    M['slotglass'] = glass('HIKS_SP_Slot_Glass', ior=1.5, tcol=(0.03, 0.03, 0.03), gcol=(0.2, 0.2, 0.2), rough=0.08)
    # r02: vertical toe-curb faces (soldier ends) are dark red-brown in the hi-res PHYS23 toe crops
    M['curbface'] = brick('HIKS_SP_Brick_Curb_Face', tuple(c * 0.25 for c in P['paver_c0']),
                          tuple(c * 0.25 for c in P['paver_c1']), tuple(c * 0.2 for c in P['paver_mortar']),
                          0.0677, 0.2032, 0.005, offset=0.0, freq=1, vary=(0.8, 1.05), bump=0.3)
    # r02: weathered, very dark front faces of the limestone toe caps (hi-res PHYS23 toe-cap crop)
    M['capside'] = noisy('HIKS_SP_Limestone_Cap_Weathered', (0.12, 0.11, 0.10), (0.09, 0.085, 0.075), 6.0, rough=0.85,
                         bumpstr=0.1)
    # r02 (review F10): projecting soldier-course heads in the wall brick (bricks on end, one row per course) and dark
    # sealant lines for the control joints
    M['wsoldier'] = brick('HIKS_SP_Brick_Soldier_Course', P['brick_c1'], P['brick_c2'], P['brick_mortar'],
                          0.0677, 0.2032, 0.0095, offset=0.0, freq=1, vary=P['brick_vary'], vscale=2.2)
    M['cjoint'] = plain('HIKS_SP_Control_Joint_Sealant', (0.035, 0.033, 0.03), 0.9)
    # r02 (review F11): thin light grey coping (2015 photo, 1982 photos, 2023 orthophoto white edge)
    M['coping'] = noisy('HIKS_SP_Coping_Light_Grey', P['coping'], tuple(c * 0.93 for c in P['coping']), 2.0, rough=0.5)
    # r02: solid light sill panel of the W storefront (1982 e-Archives 151); E door decals (hi-res PHYS23)
    M['sillpanel'] = M['limestone']
    M['signyellow'] = plain('HIKS_SP_Sign_Yellow', (0.78, 0.56, 0.02), 0.45)
    M['signwhite'] = plain('HIKS_SP_Sign_Lettering_White', (0.85, 0.85, 0.84), 0.5)
    return M
