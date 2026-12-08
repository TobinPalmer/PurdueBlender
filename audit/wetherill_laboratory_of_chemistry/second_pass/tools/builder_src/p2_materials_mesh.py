

# ----------------------------------------------------------------------------------------------
# Materials (procedural only; get-or-create by name, node tree rebuilt every run)
# ----------------------------------------------------------------------------------------------

def _inp(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    return None


def _set(node, names, val):
    s = _inp(node, *names) if isinstance(names, (tuple, list)) else _inp(node, names)
    if s is not None:
        try:
            s.default_value = val
        except Exception:
            pass
    return s


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (600, 0)
    return m, nt, out


def _rgba(c):
    return (c[0], c[1], c[2], 1.0)


def _principled(nt, color, rough, metal=0.0, spec=0.5):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.location = (300, 0)
    _set(b, 'Base Color', _rgba(color))
    _set(b, 'Roughness', rough)
    _set(b, 'Metallic', metal)
    _set(b, ('Specular IOR Level', 'Specular'), spec)
    return b


def _uv(nt):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-900, 0)
    return tc.outputs['UV']


def _ramp(nt, fac_socket, c0, c1, p0=0.3, p1=0.7):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = p0
    r.color_ramp.elements[0].color = _rgba(c0)
    r.color_ramp.elements[1].position = p1
    r.color_ramp.elements[1].color = _rgba(c1)
    nt.links.new(fac_socket, r.inputs['Fac'])
    return r.outputs['Color']


def _noise(nt, vec, scale, detail=4.0, rough=0.55):
    n = nt.nodes.new('ShaderNodeTexNoise')
    _set(n, 'Scale', scale)
    _set(n, 'Detail', detail)
    _set(n, 'Roughness', rough)
    nt.links.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']


def _bump(nt, b, height_socket, strength, dist=0.02, invert=False):
    bn = nt.nodes.new('ShaderNodeBump')
    bn.invert = invert
    _set(bn, 'Strength', strength)
    _set(bn, 'Distance', dist)
    nt.links.new(height_socket, bn.inputs['Height'])
    nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])


def mat_plain(name, color, rough=0.6, metal=0.0, spec=0.5, noise=0.0, emit=None, estr=0.0):
    m, nt, out = _new_mat(name)
    b = _principled(nt, color, rough, metal, spec)
    if noise > 0:
        uv = _uv(nt)
        f = _noise(nt, uv, 6.0)
        c0 = tuple(max(0.0, k * (1 - noise)) for k in color)
        c1 = tuple(min(1.0, k * (1 + noise)) for k in color)
        nt.links.new(_ramp(nt, f, c0, c1), b.inputs['Base Color'])
    if emit is not None:
        _set(b, ('Emission Color', 'Emission'), _rgba(emit))
        _set(b, 'Emission Strength', estr)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_brick(name, c1, c2, mortar, bw=0.2127, rh=0.0677, ms=0.0095, rough=0.84):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.offset_frequency = 2
    br.squash = 1.0
    br.squash_frequency = 1
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', ms)
    _set(br, 'Mortar Smooth', 0.12)
    _set(br, 'Bias', -0.08)
    _set(br, 'Brick Width', bw)
    _set(br, 'Row Height', rh)
    nt.links.new(uv, br.inputs['Vector'])
    # Multi-scale brick variegation: subtle kiln-fired crimson/russet/clinker variation across wall
    f1 = _noise(nt, uv, 3.2, 4.0, 0.6)
    f2 = _noise(nt, uv, 0.75, 2.0, 0.5)
    c1a = tuple(k * 0.72 for k in c1)
    c1b = tuple(min(1.0, k * 1.18) for k in c1)
    nt.links.new(_ramp(nt, f1, c1a, c1b, 0.25, 0.75), br.inputs['Color1'])
    c2a = tuple(k * 0.78 for k in c2)
    c2b = tuple(min(1.0, k * 1.25) for k in c2)
    nt.links.new(_ramp(nt, f2, c2a, c2b, 0.30, 0.72), br.inputs['Color2'])
    br.inputs['Mortar'].default_value = _rgba(mortar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.32, 0.012, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_stone(name, c0, c1, rough=0.68, scale=1.6, bump=0.08, joints=False):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    f = _noise(nt, uv, scale, 5.0, 0.6)
    col_out = _ramp(nt, f, c0, c1, 0.22, 0.78)
    if joints:
        # Subtle dressed Indiana limestone ashlar joints & per-block tonal nuance
        br = nt.nodes.new('ShaderNodeTexBrick')
        br.offset = 0.5
        br.offset_frequency = 2
        _set(br, 'Scale', 1.0)
        _set(br, 'Mortar Size', 0.005)
        _set(br, 'Mortar Smooth', 0.35)
        _set(br, 'Brick Width', 1.35)
        _set(br, 'Row Height', 0.52)
        nt.links.new(uv, br.inputs['Vector'])
        nt.links.new(col_out, br.inputs['Color1'])
        br.inputs['Color2'].default_value = _rgba(tuple(k * 0.94 for k in c1))
        br.inputs['Mortar'].default_value = _rgba(tuple(k * 0.76 for k in c0))
        nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
        _bump(nt, b, br.outputs['Fac'], 0.14, 0.006, invert=True)
    else:
        nt.links.new(col_out, b.inputs['Base Color'])
        f2 = _noise(nt, uv, 40.0, 3.0, 0.5)
        _bump(nt, b, f2, bump, 0.005)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_ashlar(name, c0, c1, mortar, bw=1.25, rh=0.46, rough=0.7):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.offset_frequency = 2
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', 0.012)
    _set(br, 'Mortar Smooth', 0.2)
    _set(br, 'Brick Width', bw)
    _set(br, 'Row Height', rh)
    nt.links.new(uv, br.inputs['Vector'])
    f = _noise(nt, uv, 1.8, 4.0)
    nt.links.new(_ramp(nt, f, c0, c1, 0.3, 0.7), br.inputs['Color1'])
    br.inputs['Color2'].default_value = _rgba(tuple(k * 0.97 for k in c1))
    br.inputs['Mortar'].default_value = _rgba(mortar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.35, 0.012, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_tile(name, c0, c1, period=0.22, course=0.34):
    """Weathered crimson-terracotta ribbed barrel clay roof tile with crisp fluted ribs and course shadow."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, 0.58)
    uv = _uv(nt)
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'X'
    w.wave_profile = 'SIN'
    _set(w, 'Scale', 1.0 / period)
    _set(w, 'Distortion', 0.0)
    nt.links.new(uv, w.inputs['Vector'])
    w2 = nt.nodes.new('ShaderNodeTexWave')
    w2.wave_type = 'BANDS'
    w2.bands_direction = 'Y'
    w2.wave_profile = 'SAW'
    _set(w2, 'Scale', 1.0 / course)
    _set(w2, 'Distortion', 0.0)
    nt.links.new(uv, w2.inputs['Vector'])
    # Combine strong vertical rib shading + horizontal course overlap + subtle weathering mottling
    m1 = nt.nodes.new('ShaderNodeMath')
    m1.operation = 'MULTIPLY'
    nt.links.new(w.outputs['Fac'], m1.inputs[0])
    m1.inputs[1].default_value = 0.55
    m2 = nt.nodes.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    nt.links.new(w2.outputs['Fac'], m2.inputs[0])
    m2.inputs[1].default_value = 0.25
    add1 = nt.nodes.new('ShaderNodeMath')
    add1.operation = 'ADD'
    nt.links.new(m1.outputs[0], add1.inputs[0])
    nt.links.new(m2.outputs[0], add1.inputs[1])
    f = _noise(nt, uv, 0.9, 4.0, 0.6)
    m3 = nt.nodes.new('ShaderNodeMath')
    m3.operation = 'MULTIPLY'
    nt.links.new(f, m3.inputs[0])
    m3.inputs[1].default_value = 0.35
    add2 = nt.nodes.new('ShaderNodeMath')
    add2.operation = 'ADD'
    nt.links.new(add1.outputs[0], add2.inputs[0])
    nt.links.new(m3.outputs[0], add2.inputs[1])
    nt.links.new(_ramp(nt, add2.outputs[0], c0, c1, 0.15, 0.95), b.inputs['Base Color'])
    # Strong fluted tile rib bump combined with course lap
    bh = nt.nodes.new('ShaderNodeMath')
    bh.operation = 'ADD'
    nt.links.new(m1.outputs[0], bh.inputs[0])
    nt.links.new(m2.outputs[0], bh.inputs[1])
    _bump(nt, b, bh.outputs[0], 0.85, 0.045)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_ceiling_grid(name, c_tile=(0.82, 0.80, 0.76), c_bar=(0.64, 0.63, 0.60), cell=0.61):
    """2x2 ft suspended acoustic ceiling tile with crisp recessed T-bar grid and subtle warm mineral speckle."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c_tile, 0.88)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.offset_frequency = 1
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', 0.018)
    _set(br, 'Mortar Smooth', 0.08)
    _set(br, 'Brick Width', cell)
    _set(br, 'Row Height', cell)
    nt.links.new(uv, br.inputs['Vector'])
    f = _noise(nt, uv, 24.0, 5.0, 0.65)
    c0 = tuple(k * 0.94 for k in c_tile)
    nt.links.new(_ramp(nt, f, c0, c_tile, 0.3, 0.75), br.inputs['Color1'])
    br.inputs['Color2'].default_value = _rgba(c_tile)
    br.inputs['Mortar'].default_value = _rgba(c_bar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.22, 0.008, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_glass(name, trans=(0.5, 0.53, 0.53), refl=(0.85, 0.88, 0.9), base=0.06):
    m, nt, out = _new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = _rgba(trans)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Color'].default_value = _rgba(refl)
    _set(gl, 'Roughness', 0.03)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    _set(lw, 'Blend', 0.35)
    ad = nt.nodes.new('ShaderNodeMath')
    ad.operation = 'ADD'
    ad.use_clamp = True
    nt.links.new(lw.outputs['Fresnel'], ad.inputs[0])
    ad.inputs[1].default_value = base
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ad.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.blend_method = 'HASHED'
    except Exception:
        pass
    return m


def mat_emit(name, color, strength):
    m, nt, out = _new_mat(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = _rgba(color)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


P = 'WTHR2 | '
MATDEF = {
    # exterior
    # colours re-set from research RR7 / sources/color_calibration_samples.jpg (research commit 7d085665):
    # brick body ~sRGB 125-136/68-82/56-68 with darker headers and pale buff mortar (sunlit pier medians incl.
    # mortar ~141/113/96); limestone ~194-231/189-223/183-203 (near neutral); verdigris copper mottled
    # 60-99/78-128/74-127 over dark bronze-brown recesses 48-66/55-70/52-65; clay tile ~178-215/115-145/95-122.
    # Brick Color1/Color2 are mixed per brick (bias 0), so the mean brick is ~0.5*0.91*c1 + 0.5*c2 = sRGB 125/71/58.
    # r02: the r01 review measured rendered brick ~156/128/116 (10-25 % light vs photos 118-144/95-113/89-98) and
    # limestone ~186/187/182 (cool vs warm cream 194-231/189-223/183-203), so brick and mortar are ~22 % darker
    # (linear) and the limestone family is warmer and slightly lighter.
    # r03: enriched variegated Purdue reddish-crimson brick (matching front_full_1600 / streetview_northwest_2017),
    # deeper weathered crimson-terracotta ribbed tile roof (maps_far_front_georgeon_2017 / oep_wthr_southwest_view),
    # subtle Indiana limestone ashlar joints, darker recessed AC housings, and gridded warm acoustic ceilings.
    'brick': lambda n: mat_brick(n, (0.24, 0.048, 0.032), (0.095, 0.022, 0.017), (0.39, 0.34, 0.26)),
    'brick_court': lambda n: mat_brick(n, (0.42, 0.30, 0.19), (0.34, 0.24, 0.15), (0.45, 0.42, 0.37)),
    'lime': lambda n: mat_stone(n, (0.58, 0.53, 0.44), (0.74, 0.67, 0.55), joints=True),
    'lime_carved': lambda n: mat_stone(n, (0.52, 0.47, 0.385), (0.66, 0.60, 0.50), 0.74, 3.2, 0.18),
    'ashlar': lambda n: mat_ashlar(n, (0.57, 0.52, 0.43), (0.69, 0.625, 0.52), (0.44, 0.40, 0.33), 1.6, 0.78),
    'incised': lambda n: mat_plain(n, (0.15, 0.13, 0.10), 0.9),
    'copper': lambda n: mat_stone(n, (0.045, 0.072, 0.075), (0.11, 0.19, 0.18), 0.55, 2.5, 0.05),
    'copper_dark': lambda n: mat_plain(n, (0.041, 0.048, 0.042), 0.6, 0.1),
    'tile': lambda n: mat_tile(n, (0.145, 0.028, 0.020), (0.32, 0.072, 0.044)),
    'membrane': lambda n: mat_plain(n, (0.42, 0.42, 0.40), 0.85, noise=0.12),
    'gravel': lambda n: mat_plain(n, (0.32, 0.31, 0.29), 0.95, noise=0.25),
    'frame': lambda n: mat_plain(n, (0.022, 0.022, 0.022), 0.5),
    'glass': lambda n: mat_glass(n),
    'panel_dark': lambda n: mat_plain(n, (0.065, 0.070, 0.075), 0.45, 0.2),
    'panel_grey': lambda n: mat_plain(n, (0.14, 0.145, 0.15), 0.55, 0.3),
    'blind': lambda n: mat_plain(n, (0.62, 0.60, 0.55), 0.8),
    'ac': lambda n: mat_plain(n, (0.24, 0.24, 0.23), 0.55, 0.25),
    'louver': lambda n: mat_plain(n, (0.11, 0.11, 0.11), 0.5, 0.45),
    'galv': lambda n: mat_plain(n, (0.62, 0.64, 0.65), 0.32, 0.85),
    'door_dark': lambda n: mat_plain(n, (0.03, 0.028, 0.025), 0.45, 0.3),
    'bronze': lambda n: mat_plain(n, (0.13, 0.08, 0.04), 0.4, 0.8),
    'iron': lambda n: mat_plain(n, (0.015, 0.015, 0.015), 0.5, 0.6),
    'lamp_green': lambda n: mat_plain(n, (0.07, 0.17, 0.12), 0.45, 0.4),
    'lamp_glass': lambda n: mat_plain(n, (0.75, 0.75, 0.70), 0.3),
    'rail_white': lambda n: mat_plain(n, (0.75, 0.75, 0.73), 0.4, 0.2),
    'concrete': lambda n: mat_plain(n, (0.40, 0.39, 0.36), 0.9, noise=0.1),
    'dock_dark': lambda n: mat_plain(n, (0.05, 0.05, 0.05), 0.8),
    'bollard': lambda n: mat_plain(n, (0.6, 0.45, 0.02), 0.5),
    # interior
    'terrazzo': lambda n: mat_stone(n, (0.50, 0.46, 0.40), (0.62, 0.58, 0.51), 0.3, 25.0, 0.01),
    'vinyl': lambda n: mat_plain(n, (0.46, 0.45, 0.42), 0.5, noise=0.05),
    'plaster': lambda n: mat_plain(n, (0.76, 0.73, 0.67), 0.88),
    'ceiling': lambda n: mat_ceiling_grid(n, (0.84, 0.82, 0.77), (0.64, 0.62, 0.58)),
    'ceiling_flat': lambda n: mat_plain(n, (0.85, 0.83, 0.79), 0.88),
    'partition': lambda n: mat_plain(n, (0.72, 0.70, 0.64), 0.85),
    'light_panel': lambda n: mat_emit(n, (1.0, 0.95, 0.86), 2.4),
    'hall_light': lambda n: mat_emit(n, (1.0, 0.94, 0.82), 5.5),
    'lobby_light': lambda n: mat_emit(n, (1.0, 0.91, 0.76), 4.5),
    'plaster_warm': lambda n: mat_plain(n, (0.84, 0.80, 0.72), 0.84),
    'casework': lambda n: mat_plain(n, (0.42, 0.40, 0.35), 0.6),
    'phenolic': lambda n: mat_plain(n, (0.03, 0.03, 0.03), 0.35),
    'hood': lambda n: mat_plain(n, (0.66, 0.66, 0.62), 0.45),
    'steel': lambda n: mat_plain(n, (0.6, 0.6, 0.6), 0.3, 0.9),
    'wood_door': lambda n: mat_plain(n, (0.30, 0.17, 0.08), 0.55, noise=0.08),
    'seat': lambda n: mat_plain(n, (0.10, 0.07, 0.05), 0.7),
    'seat_fabric': lambda n: mat_plain(n, (0.25, 0.04, 0.04), 0.9),
    'wood_panel': lambda n: mat_plain(n, (0.36, 0.21, 0.10), 0.5, noise=0.1),
    'chalkboard': lambda n: mat_plain(n, (0.03, 0.06, 0.045), 0.8),
    'screen': lambda n: mat_plain(n, (0.75, 0.75, 0.75), 0.9),
    'marble': lambda n: mat_stone(n, (0.62, 0.58, 0.52), (0.74, 0.71, 0.66), 0.2, 4.0, 0.0),
    'teal': lambda n: mat_plain(n, (0.0, 0.17, 0.18), 0.5),
    'accent_green': lambda n: mat_plain(n, (0.08, 0.30, 0.10), 0.5),
    'oak': lambda n: mat_plain(n, (0.45, 0.30, 0.16), 0.5, noise=0.1),
    'sculpt_black': lambda n: mat_plain(n, (0.015, 0.015, 0.017), 0.42, 0.25),
    # Tuned for AgX +2.0 EV interior exposure (4x linear -> ~3.1) for vivid neon cyan/emerald/coral matching leighty_commons_1.jpg.
    'sculpt_cyan': lambda n: mat_emit(n, (0.0, 0.58, 1.0), 0.78),
    'sculpt_green': lambda n: mat_emit(n, (0.0, 0.85, 0.16), 0.76),
    'sculpt_coral': lambda n: mat_emit(n, (1.0, 0.14, 0.22), 0.78),
    'mech': lambda n: mat_plain(n, (0.30, 0.30, 0.29), 0.6, 0.4),
    'stair_tread': lambda n: mat_stone(n, (0.48, 0.46, 0.42), (0.56, 0.54, 0.50), 0.5, 10.0, 0.02),
    'black_mat': lambda n: mat_plain(n, (0.01, 0.01, 0.01), 0.9),
}
_MATS = {}


def M(key):
    m = _MATS.get(key)
    if m is None:
        m = MATDEF[key](P + key)
        _MATS[key] = m
    return m


# ----------------------------------------------------------------------------------------------
# Mesh creation from an accumulator (BF -> local rotation, metric UVs, deterministic materials)
# ----------------------------------------------------------------------------------------------

def mesh_from_acc(name, acc, coll, root, obj=None):
    if not acc.f:
        return None
    order = []
    idx = {}
    for k in acc.fm:
        if k not in idx:
            idx[k] = len(order)
            order.append(k)
    verts = [to_local(p) for p in acc.v]
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(verts, [], acc.f)
    me.update(calc_edges=True)
    for k in order:
        me.materials.append(M(k))
    mi = [idx[k] for k in acc.fm]
    if len(me.polygons) == len(mi):
        me.polygons.foreach_set('material_index', mi)
    uvl = me.uv_layers.new(name='UVMap')
    uvs = []
    V = acc.v
    for f in acc.f:
        pts = [V[i] for i in f]
        nx, ny, nz = newell(pts)
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / L, ny / L, nz / L
        if abs(nz) > 0.995:
            for p in pts:
                uvs.extend((p[0], p[1]))
        elif abs(nz) > 0.7:
            # sloped roof: u along the eave, v up the slope (tile courses follow every roof face)
            h = math.hypot(nx, ny) or 1.0
            tx, ty = -ny / h, nx / h
            sx, sy, sz = -nx * nz / h, -ny * nz / h, h
            for p in pts:
                uvs.extend((p[0] * tx + p[1] * ty, p[0] * sx + p[1] * sy + p[2] * sz))
        else:
            h = math.hypot(nx, ny) or 1.0
            tx, ty = -ny / h, nx / h
            for p in pts:
                uvs.extend((p[0] * tx + p[1] * ty, p[2]))
    if len(uvs) == 2 * len(me.loops):
        uvl.data.foreach_set('uv', uvs)
    me.validate(clean_customdata=False)
    if obj is None:
        obj = bpy.data.objects.new(name, me)
        coll.objects.link(obj)
    else:
        obj.modifiers.clear()
        old = obj.data
        obj.data = me
        if old is not None and old.users == 0:
            bpy.data.meshes.remove(old)
        me.name = name + '_mesh'
    obj.parent = root
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)
    if coll not in obj.users_collection:
        coll.objects.link(obj)
    return obj


class Builder:
    """Named accumulators; each becomes one object (kept first-pass names are reused)."""

    def __init__(self, coll, root):
        self.coll, self.root = coll, root
        self.accs = {}
        self.order = []

    def __call__(self, name):
        a = self.accs.get(name)
        if a is None:
            a = Acc()
            self.accs[name] = a
            self.order.append(name)
        return a

    def flush(self):
        made = 0
        removed = 0
        for name in self.order:
            acc = self.accs[name]
            if not acc.f:
                old_obj = bpy.data.objects.get(name)
                if old_obj is not None and old_obj.type == 'MESH':
                    old_me = old_obj.data
                    bpy.data.objects.remove(old_obj, do_unlink=True)
                    if old_me is not None and old_me.users == 0:
                        bpy.data.meshes.remove(old_me)
                    removed += 1
                continue
            obj = bpy.data.objects.get(name)
            if obj is not None and obj.type != 'MESH':
                obj = None
                name = name + '_m'
            mesh_from_acc(name, acc, self.coll, self.root, obj)
            made += 1
        log('meshes written:', made, '| empty base meshes removed:', removed)
