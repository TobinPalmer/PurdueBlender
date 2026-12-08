# Frozen copy of build_massing_union_club_hotel_0d22460_lib.py used for revision r02.
"""Union Club Hotel (massing_union_club_hotel_0d22460) second-pass helper library.

Building-specific helpers on top of scripts/second_pass/sp_kit.py (read-only shared kit):
materials (variegated slate, cream frames), world-coordinate window placement on Wing
edges, paired windows with one shared limestone surround/reveal, coped gable walls,
gable roof prisms, a per-edge mansard, louvred dormers, crenellations, dentil courses
and text-to-mesh lettering.

All geometry is built in research-local metres (x east, y north, z up from grade);
the main builder translates finished meshes into the asset's campus frame at the end.
"""
import math
import os
import importlib.util
import bpy
import bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def load_kit():
    p = os.path.join(REPO, 'scripts', 'second_pass', 'sp_kit.py')
    spec = importlib.util.spec_from_file_location('sp_kit', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = load_kit()

# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------


def mat_slate(name, scale_w=0.30, row=0.21):
    """Variegated purple / blue-grey / green-grey slate courses on roof UVs
    (u along eave, v up-slope; see sp_kit.uv_roof)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = 0.55
    tc = nt.nodes.new('ShaderNodeTexCoord')
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = 0.5
    bt.inputs['Scale'].default_value = 1.0
    bt.inputs['Brick Width'].default_value = scale_w
    bt.inputs['Row Height'].default_value = row
    bt.inputs['Mortar Size'].default_value = 0.008
    bt.inputs['Color1'].default_value = (0, 0, 0, 1)
    bt.inputs['Color2'].default_value = (1, 1, 1, 1)
    bt.inputs['Mortar'].default_value = (0, 0, 0, 1)
    nt.links.new(tc.outputs['UV'], bt.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    stops = [(0.0, (0.115, 0.085, 0.105)), (0.22, (0.135, 0.120, 0.150)), (0.45, (0.105, 0.115, 0.105)),
             (0.62, (0.150, 0.125, 0.140)), (0.80, (0.095, 0.100, 0.120))]
    els[0].position = stops[0][0]; els[0].color = (*stops[0][1], 1)
    els[1].position = stops[1][0]; els[1].color = (*stops[1][1], 1)
    for pos, col in stops[2:]:
        e = els.new(pos); e.color = (*col, 1)
    nt.links.new(bt.outputs['Color'], ramp.inputs['Fac'])
    # r02: Mix sockets picked by identifier; the r01 by-name links ('A', 'Result') bind the float
    # sockets, which are unavailable in RGBA mode, so the slate colour never reached Base Color.
    col = _mix_rgb(nt, bt.outputs['Fac'], ramp.outputs['Color'], (0.035, 0.032, 0.035))
    nt.links.new(col, p.inputs['Base Color'])
    m.diffuse_color = (0.12, 0.11, 0.13, 1)
    return m


def setup_materials(A):
    p = A.prefix
    A.mats.update({
        'brick': mat_brick2(p + '_Brick'),
        'brick55': mat_brick2(p + '_Brick1955', header_every=0),
        'stone': K.mat_plain(p + '_Limestone', (0.60, 0.55, 0.44), 0.75),
        'frame': K.mat_plain(p + '_CreamFrame', (0.70, 0.66, 0.55), 0.5),
        'glass': mat_glass2(p + '_Glass'),
        'skyglass': K.mat_glass(p + '_SkyGlass', (0.30, 0.34, 0.37), 0.15),
        'carved': mat_carved(p + '_CarvedStone'),
        'slate': mat_slate(p + '_Slate'),
        'roof': mat_slate(p + '_SlateB'),
        'membrane': K.mat_plain(p + '_Membrane', (0.08, 0.08, 0.085), 0.9),
        'metal': K.mat_plain(p + '_BlackMetal', (0.02, 0.02, 0.022), 0.4, 0.5),
        'dark': K.mat_plain(p + '_DarkRecess', (0.03, 0.03, 0.03), 0.8),
        'soffit': K.mat_plain(p + '_Soffit', (0.65, 0.62, 0.55), 0.7),
        'louvre': K.mat_plain(p + '_Louvre', (0.07, 0.07, 0.07), 0.6, 0.3),
        'lamp': K.mat_plain(p + '_LampGlass', (0.85, 0.78, 0.55), 0.3),
        'alu': K.mat_plain(p + '_Aluminium', (0.72, 0.72, 0.72), 0.3, 1.0),
        'bronze': K.mat_plain(p + '_DarkBronze', (0.10, 0.07, 0.045), 0.5, 0.4),
        'panel': K.mat_plain(p + '_SlateGreyPanel', (0.15, 0.17, 0.20), 0.6),
        'flag_red': K.mat_plain(p + '_FlagRed', (0.50, 0.04, 0.06), 0.8),
        'flag_white': K.mat_plain(p + '_FlagWhite', (0.80, 0.80, 0.78), 0.8),
        'flag_navy': K.mat_plain(p + '_FlagNavy', (0.02, 0.035, 0.16), 0.8),
        'flag_blue': K.mat_plain(p + '_FlagBlue', (0.04, 0.12, 0.50), 0.8),
        'flag_gold': K.mat_plain(p + '_FlagGold', (0.72, 0.52, 0.16), 0.8),
        'flag_black': K.mat_plain(p + '_FlagBlack', (0.02, 0.02, 0.02), 0.8),
    })
    return A.mats

# ----------------------------------------------------------------------------
# Placement helpers
# ----------------------------------------------------------------------------


def edge_for(W, x, y):
    """Nearest polygon edge of Wing W to point (x, y): returns (edge index, u along edge)."""
    best = None
    p = Vector((x, y))
    for i in range(len(W.P)):
        a, t, n, L = W.edge(i)
        d = p - a
        u = d.dot(t)
        if u < -0.05 or u > L + 0.05:
            continue
        dist = abs(d.dot(n))
        if best is None or dist < best[0]:
            best = (dist, i, u)
    if best is None:
        raise ValueError(f'no edge near {x},{y} on {W.name}')
    if best[0] > 0.15:   # diagnostic only: a point this far off its face is probably a typo
        print(f'EDGE_FAR {W.name} ({x:.2f}, {y:.2f}) edge {best[1]} dist {best[0]:.2f} u {best[2]:.2f}')
    return best[1], best[2]


def _box(bmx, a, t, n, u0, u1, z0, z1, d0, d1):
    K.bm_box_oriented(bmx, a, t, n, u0, u1, z0, z1, d0, d1)


def surround(W, i, u0, u1, zb, zt, sw=0.13, depth=0.22, proj=0.05, mullions=(), sill=True, head=True,
             mat='stone', sill_ext=0.08):
    """Limestone reveal and surround for a rectangular opening group spanning u0..u1.
    Lines the reveals (5 mm into the opening, so no brick shows inside) and adds stone
    mullions at the listed (uc, w) positions between adjacent cutters."""
    a, t, n, L = W.edge(i)
    st = W.part(mat)
    dback = -depth + 0.035
    _box(st, a, t, n, u0 - sw, u0 + 0.005, zb, zt, dback, proj)
    _box(st, a, t, n, u1 - 0.005, u1 + sw, zb, zt, dback, proj)
    if head:
        _box(st, a, t, n, u0 - sw, u1 + sw, zt - 0.005, zt + sw, dback, proj)
    if sill:
        _box(st, a, t, n, u0 - sw - sill_ext, u1 + sw + sill_ext, zb - 0.11, zb + 0.005, dback, proj + 0.04)
    for uc, w in mullions:
        _box(st, a, t, n, uc - w / 2 - 0.005, uc + w / 2 + 0.005, zb, zt, dback, proj)


def win(W, x, y, zb, w, h, sw=0.13, mull=(1, 2), transom=None, depth=0.22, sill=True, head=True, door=False,
        frame_w=0.06, frame_mat='frame'):
    """Single rectangular window (or door) at world (x, y) on W with a stone reveal/surround."""
    i, u = edge_for(W, x, y)
    W.opening(i, u, zb, w, h, kind='rect', depth=depth, mull=mull, frame_w=frame_w, sill=False,
              transom=transom, door=door, frame_mat=frame_mat)
    if sw:
        surround(W, i, u - w / 2, u + w / 2, zb, zb + h, sw=sw, depth=depth, sill=sill and not door, head=head)
    return i, u


def pair(W, x, y, zb, h, lw=0.72, gap=0.2, sw=0.13, mull=(1, 2), transom=None, depth=0.22, n=2):
    """Group of n lights (default a pair) separated by stone mullions, one shared surround."""
    i, u = edge_for(W, x, y)
    tot = n * lw + (n - 1) * gap
    u0 = u - tot / 2
    mulls = []
    for k in range(n):
        uc = u0 + lw / 2 + k * (lw + gap)
        W.opening(i, uc, zb, lw, h, kind='rect', depth=depth, mull=mull, frame_w=0.055, sill=False,
                  transom=transom)
        if k < n - 1:
            mulls.append((uc + lw / 2 + gap / 2, gap))
    surround(W, i, u0, u0 + tot, zb, zb + h, sw=sw, depth=depth, mullions=mulls)
    return i, u


def arched(W, x, y, zb, w, h, ring=0.14, n=1, gap=0.25, depth=0.22, keystone=False, sill=True, mat='stone'):
    """Round-arched light(s) with a stone voussoir ring and sill."""
    i, u = edge_for(W, x, y)
    tot = n * w + (n - 1) * gap
    u0 = u - tot / 2
    a, t, nn, L = W.edge(i)
    for k in range(n):
        uc = u0 + w / 2 + k * (w + gap)
        W.opening(i, uc, zb, w, h, kind='round', depth=depth, mull=(1, 1), frame_w=0.05, sill=False,
                  head=ring, head_mat=mat, keystone=keystone)
    if sill:
        st = W.part(mat)
        _box(st, a, t, nn, u0 - 0.12, u0 + tot + 0.12, zb - 0.11, zb + 0.005, -depth + 0.035, 0.09)
    return i, u


def string_course(W, z, h, proj=0.06, edges=None, mat='stone'):
    W.band(z, h, proj=proj, mat=mat, edges=edges)


def edges_facing(W, nx, ny, tol=0.8):
    """Indices of Wing edges whose outward normal is within tol (dot) of (nx, ny)."""
    out = []
    v = Vector((nx, ny)).normalized()
    for i in range(len(W.P)):
        a, t, n, L = W.edge(i)
        if n.dot(v) > tol and L > 0.3:
            out.append(i)
    return out


def dentils(W, z0, z1, step=0.6, bw=0.22, proj=0.12, edges=None, mat='stone', margin=0.3):
    bmx = W.part(mat)
    E = range(len(W.P)) if edges is None else edges
    for i in E:
        a, t, n, L = W.edge(i)
        k = int((L - 2 * margin) / step)
        if k < 1:
            continue
        s0 = (L - k * step) / 2
        for j in range(k + 1):
            uc = s0 + j * step
            _box(bmx, a, t, n, uc - bw / 2, uc + bw / 2, z0, z1, -0.02, proj)

# ----------------------------------------------------------------------------
# Free-standing parts (added straight to the asset)
# ----------------------------------------------------------------------------


def add(A, name, bmx, mat, uv='walls'):
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
    mats = [A.mat(m) for m in (mat if isinstance(mat, (list, tuple)) else [mat])]
    ob = A.add_mesh(f'{A.prefix}_{name}', bmx, mats)
    if uv == 'walls':
        K.uv_walls(ob)
    elif uv == 'roof':
        K.uv_roof(ob)
    return ob


def frame_of(p0, p1):
    """Origin, unit tangent, outward normal (right of p0->p1), length for a wall line."""
    a = Vector(p0); b = Vector(p1)
    t = b - a; L = t.length; t = t / L
    n = Vector((t.y, -t.x))
    return a, t, n, L


def gable_wall(A, name, p0, p1, z0, z_eave, z_apex, thick=0.45, mat='brick', coping=True, cw=0.40, ch=0.16,
               kneeler=True, bands=(), out=0.0):
    """Coped parapet gable wall standing on the line p0->p1 (outward normal on the right).
    bands: list of (z, h) stone courses across the gable face."""
    a, t, n, L = frame_of(p0, p1)
    prof = [(0, z0), (L, z0), (L, z_eave), (L / 2, z_apex), (0, z_eave)]
    bmx = bmesh.new()
    K.bm_profile_extrude(bmx, a, t, n, prof, -thick + out, out, 0)
    add(A, name + '_Gable', bmx, mat)
    st = bmesh.new()
    if coping:
        k = (z_apex - z_eave) / (L / 2)
        ov = 0.08
        dz = ch * math.sqrt(1 + k * k)
        outer = [(-ov, z_eave - ov * k + dz), (L / 2, z_apex + dz), (L + ov, z_eave - ov * k + dz)]
        inner = [(L + ov, z_eave - ov * k - 0.02), (L / 2, z_apex - 0.02), (-ov, z_eave - ov * k - 0.02)]
        K.bm_profile_extrude(st, a, t, n, outer + inner, -thick - 0.05 + out, 0.06 + out, 0)
    if kneeler:
        for u0, u1 in ((-0.08, 0.5), (L - 0.5, L + 0.08)):
            _box(st, a, t, n, u0, u1, z_eave - 0.42, z_eave + 0.04, -thick - 0.04 + out, 0.07 + out)
    for zb, h in bands:
        # clip the band to the gable outline at its height
        if zb + h <= z_eave:
            u0, u1 = 0, L
        else:
            f = max(0.0, (zb + h - z_eave) / (z_apex - z_eave))
            u0, u1 = f * L / 2, L - f * L / 2
        _box(st, a, t, n, u0 - 0.02, u1 + 0.02, zb, zb + h, -0.02 + out, 0.05 + out)
    if len(st.verts):
        add(A, name + '_GableStone', st, 'stone')
    else:
        st.free()


def gable_roof(A, name, a2, b2, half_w, z_eave, z_ridge, ov_side=0.30, ov0=0.0, ov1=0.0, th=0.14, mat='slate'):
    """Slate gable roof slab; ridge from a2 to b2 (2D) at z_ridge, eaves half_w either side at z_eave."""
    a, t, n, L = frame_of(a2, b2)
    m = Vector((-t.y, t.x))
    k = (z_ridge - z_eave) / half_w
    e = half_w + ov_side
    ze = z_ridge - e * k
    prof = [(-e, ze), (0, z_ridge), (e, ze), (e, ze - th), (0, z_ridge - th * math.sqrt(1 + k * k)), (-e, ze - th)]
    bmx = bmesh.new()
    K.bm_profile_extrude(bmx, a, m, t, prof, -ov0, L + ov1, 0)
    return add(A, name + '_Roof', bmx, mat, uv='roof')


def _line_isect(p, d, q, e):
    den = d.x * e.y - d.y * e.x
    if abs(den) < 1e-9:
        return None
    s = ((q.x - p.x) * e.y - (q.y - p.y) * e.x) / den
    return p + d * s


def _offset_per_edge(P, offs):
    n = len(P)
    lines = []
    for i in range(n):
        a, t, nn, L = K.edge_frame(P, i)
        lines.append((a + nn * offs[i], t))
    out = []
    for i in range(n):
        p0, d0 = lines[(i - 1) % n]
        p1, d1 = lines[i]
        q = _line_isect(p0, d0, p1, d1)
        out.append(q if q is not None else p1)
    return out


def mansard(A, name, poly, z_eave, z_top, run=2.0, ov=0.15, vertical=(), vert_off=-0.02, mat='slate',
            vmat='brick', top_mat='membrane'):
    """Mansard over a (possibly non-convex) footprint with per-edge control.
    vertical: indices (on the CCW polygon) of edges that rise vertically (party walls / abutments)."""
    P = K.ccw(poly)
    n = len(P)
    base = _offset_per_edge(P, [vert_off if i in vertical else ov for i in range(n)])
    top = _offset_per_edge(P, [vert_off if i in vertical else -run for i in range(n)])
    bmx = bmesh.new()
    bv = [bmx.verts.new((p.x, p.y, z_eave)) for p in base]
    tv = [bmx.verts.new((p.x, p.y, z_top)) for p in top]
    for i in range(n):
        j = (i + 1) % n
        f = bmx.faces.new((bv[i], bv[j], tv[j], tv[i]))
        f.material_index = 1 if i in vertical else 0
    f = bmx.faces.new(tv); f.material_index = 2
    f = bmx.faces.new(list(reversed(bv))); f.material_index = 3
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
    ob = A.add_mesh(f'{A.prefix}_{name}_Mansard', bmx, [A.mat(mat), A.mat(vmat), A.mat(top_mat), A.mat('soffit')])
    K.uv_roof(ob)
    return ob, base, top


def dormer(A, name, x, y, facing, w=1.3, h=1.25, z0=10.45, depth=1.9, pitch=50, louvre=True, mat='slate'):
    """Louvred gablet dormer on a mansard slope. facing: outward unit (fx, fy) of the slope.
    (x, y): centre of the dormer front at roof-eave line."""
    f = Vector(facing).normalized()
    t = Vector((-f.y, f.x))
    c = Vector((x, y))
    a = c - t * (w / 2)
    hw = w / 2
    zr = z0 + h + hw * math.tan(math.radians(pitch))
    # body: front (stone-trimmed) + cheeks, from the front plane back into the roof
    bmx = bmesh.new()
    prof = [(0, z0), (w, z0), (w, z0 + h), (hw, zr), (0, z0 + h)]
    K.bm_profile_extrude(bmx, a, t, f, prof, -depth, 0.0, 0)
    add(A, name + '_Dormer', bmx, mat)
    st = bmesh.new()
    _box(st, a, t, f, -0.06, w + 0.06, z0 - 0.12, z0 + 0.02, -0.1, 0.06)
    _box(st, a, t, f, -0.06, 0.1, z0, z0 + h, -0.05, 0.04)
    _box(st, a, t, f, w - 0.1, w + 0.06, z0, z0 + h, -0.05, 0.04)
    add(A, name + '_DormerTrim', st, 'stone')
    if louvre:
        lv = bmesh.new()
        _box(lv, a, t, f, 0.1, w - 0.1, z0 + 0.02, z0 + h - 0.02, -0.06, 0.005)
        nb = int((h - 0.1) / 0.11)
        for k in range(nb):
            zz = z0 + 0.08 + k * 0.11
            _box(lv, a, t, f, 0.1, w - 0.1, zz, zz + 0.035, -0.05, 0.03)
        add(A, name + '_DormerLouvre', lv, 'louvre')
    # small gable roof over the dormer
    gable_roof(A, name + '_Dormer', c, c - f * depth, hw, z0 + h, zr, ov_side=0.14, ov0=0.1, ov1=0.0, th=0.08,
               mat=mat)


def gablet(A, name, x, y, facing, w=2.45, rise=1.2, z0=10.52, depth=1.6, lv=(0.56, 0.42), mat='slate'):
    """Low triangular louvred gablet (MARR-EXT-02 crop): slate-grey triangular front with light
    limestone raking trim and a small cream louvre at its base; the ridge dies into the main slope.
    (x, y): centre of the front base line; facing: outward unit (fx, fy)."""
    f = Vector(facing).normalized()
    t = Vector((-f.y, f.x))
    c = Vector((x, y))
    a = c - t * (w / 2)
    hw = w / 2
    zr = z0 + rise
    k = rise / hw
    bmx = bmesh.new()
    K.bm_profile_extrude(bmx, a, t, f, [(0, z0), (w, z0), (hw, zr)], -depth, 0.0, 0)
    add(A, name + '_Gablet', bmx, 'panel')
    tr = bmesh.new()
    e, vt = 0.05, 0.13 * math.sqrt(1 + k * k)
    zb = z0 - e * k
    K.bm_profile_extrude(tr, a, t, f, [(-e, zb), (vt / k - e, zb), (hw, zr - vt), (hw, zr)], -0.03, 0.05, 0)
    K.bm_profile_extrude(tr, a, t, f, [(w + e, zb), (hw, zr), (hw, zr - vt), (w + e - vt / k, zb)], -0.03, 0.05, 0)
    _box(tr, a, t, f, -e, w + e, z0 - 0.08, z0 + 0.04, -0.03, 0.05)
    lw, lh = lv
    _box(tr, a, t, f, hw - lw / 2 - 0.05, hw + lw / 2 + 0.05, z0 + 0.04, z0 + 0.14 + lh, -0.02, 0.04)
    add(A, name + '_GabletTrim', tr, 'stone')
    sl = bmesh.new()
    _box(sl, a, t, f, hw - lw / 2, hw + lw / 2, z0 + 0.09, z0 + 0.09 + lh, -0.04, 0.045)
    add(A, name + '_GabletRecess', sl, 'dark')
    sl = bmesh.new()
    for i in range(5):
        zz = z0 + 0.12 + i * (lh - 0.06) / 5
        _box(sl, a, t, f, hw - lw / 2, hw + lw / 2, zz, zz + 0.045, -0.02, 0.06)
    add(A, name + '_GabletLouvre', sl, 'frame')
    gable_roof(A, name + '_Gablet', c + f * 0.08, c - f * depth, hw, z0, zr, ov_side=0.08, th=0.06, mat=mat)


def crenellate(A, name, poly, z0, z1, thick=0.4, merlon=0.9, crenel=0.6, cz=None, coping=0.08, mat='brick'):
    """Parapet ring z0..cz (crenel bottom) with merlons up to z1 and stone caps."""
    P = K.ccw(poly)
    cz = cz if cz is not None else z0 + (z1 - z0) * 0.45
    bmx = bmesh.new(); st = bmesh.new()
    inner = K.offset_poly(P, -thick)
    k = len(P)
    ob_ = [bmx.verts.new((x, y, z0)) for x, y in P]; ot = [bmx.verts.new((x, y, cz)) for x, y in P]
    ib = [bmx.verts.new((x, y, z0)) for x, y in inner]; it = [bmx.verts.new((x, y, cz)) for x, y in inner]
    for i in range(k):
        j = (i + 1) % k
        bmx.faces.new((ob_[i], ob_[j], ot[j], ot[i])); bmx.faces.new((ib[j], ib[i], it[i], it[j]))
        bmx.faces.new((ot[i], ot[j], it[j], it[i]))
    for i in range(k):
        a, t, n, L = K.edge_frame(P, i)
        m = max(1, int(round((L + crenel) / (merlon + crenel))))
        mw = (L - (m - 1) * crenel) / m if m > 1 else L
        for j in range(m):
            u0 = j * (mw + crenel)
            u0c = u0 - (thick if j == 0 else 0)
            _box(bmx, a, t, n, max(u0c, -thick) if j == 0 else u0, u0 + mw, cz, z1, -thick, 0.0)
            _box(st, a, t, n, (u0 - 0.04) if j else -0.04, u0 + mw + 0.04, z1, z1 + coping, -thick - 0.04, 0.05)
        # caps on crenel bottoms
        for j in range(m - 1):
            u0 = j * (mw + crenel) + mw
            _box(st, a, t, n, u0, u0 + crenel, cz, cz + coping * 0.8, -thick - 0.02, 0.04)
    add(A, name + '_Battlement', bmx, mat)
    add(A, name + '_BattlementCaps', st, 'stone')


def text_mesh(A, name, text, loc, rot_deg, size=0.4, extrude=0.02, mat='metal', bold=0.008):
    """Raised lettering as a mesh (font curve evaluated and baked), centred on loc."""
    cu = bpy.data.curves.new(name + '_txt', 'FONT')
    cu.body = text
    cu.size = size
    cu.extrude = extrude
    cu.offset = bold
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(name + '_txt', cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(r) for r in rot_deg)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.name = f'{A.prefix}_{name}'
    o = bpy.data.objects.new(f'{A.prefix}_{name}', me)
    A.col.objects.link(o)
    if A.root is not None:
        o.parent = A.root
    me.materials.append(A.mat(mat))
    return o


def lantern(A, name, x, y, z, s=0.32, fin=0.18):
    """Black box lantern with warm glass panes (wall or beam mounted)."""
    bm1 = bmesh.new()
    K.bm_prism(bm1, [(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)],
               z, z + 0.06)
    K.bm_prism(bm1, [(x - s / 2 - 0.03, y - s / 2 - 0.03), (x + s / 2 + 0.03, y - s / 2 - 0.03),
                     (x + s / 2 + 0.03, y + s / 2 + 0.03), (x - s / 2 - 0.03, y + s / 2 + 0.03)],
               z + 0.06 + s * 1.3, z + 0.12 + s * 1.3)
    K.bm_prism(bm1, [(x - 0.05, y - 0.05), (x + 0.05, y - 0.05), (x + 0.05, y + 0.05), (x - 0.05, y + 0.05)],
               z + 0.12 + s * 1.3, z + 0.12 + fin + s * 1.3)
    for dx in (-1, 1):
        for dy in (-1, 1):
            cx, cy = x + dx * (s / 2 - 0.015), y + dy * (s / 2 - 0.015)
            K.bm_prism(bm1, [(cx - 0.015, cy - 0.015), (cx + 0.015, cy - 0.015), (cx + 0.015, cy + 0.015),
                             (cx - 0.015, cy + 0.015)], z + 0.06, z + 0.06 + s * 1.3)
    add(A, name + '_Lantern', bm1, 'metal')
    bm2 = bmesh.new()
    i = s / 2 - 0.02
    K.bm_prism(bm2, [(x - i, y - i), (x + i, y - i), (x + i, y + i), (x - i, y + i)], z + 0.06, z + 0.06 + s * 1.3)
    add(A, name + '_LanternGlass', bm2, 'lamp')


# ----------------------------------------------------------------------------
# r02 additions: anti-coplanar box wrapper, materials, tower parapet
# ----------------------------------------------------------------------------

_box_orig = K.bm_box_oriented
_JIT = [0]


def _grow(a, b, e):
    return (a - e, b + e) if a <= b else (a + e, b - e)


def bm_box_jitter(bm, origin, t, n, u0, u1, z0, z1, d0, d1, mat_index=0):
    """Anti-coplanar wrapper for sp_kit.bm_box_oriented (installed on the kit module, so it is
    also used by Wing.opening frames and Wing.band courses). Each box grows outward on all faces
    by 0.25-1.45 mm, cycling through 11 levels, so overlapping trim members built one after the
    other (frame stiles/rails/transoms, band corners, surround heads/jambs) never share a plane.
    r01 rendered those coplanar overlaps as black squares and slivers."""
    k = _JIT[0]
    _JIT[0] = k + 1
    e = 0.00025 + (k % 11) * 0.00012
    u0, u1 = _grow(u0, u1, e)
    z0, z1 = _grow(z0, z1, e)
    d0, d1 = _grow(d0, d1, e)
    return _box_orig(bm, origin, t, n, u0, u1, z0, z1, d0, d1, mat_index)


K.bm_box_oriented = bm_box_jitter


def _sock(coll, ident):
    for s in coll:
        if s.identifier == ident:
            return s
    raise KeyError(f'socket identifier {ident!r} not found')


def _mix_rgb(nt, fac, a, b, blend='MIX'):
    """ShaderNodeMix in RGBA mode, sockets picked by identifier (names are ambiguous)."""
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = blend
    f = _sock(mx.inputs, 'Factor_Float')
    if isinstance(fac, (int, float)):
        f.default_value = fac
    else:
        nt.links.new(fac, f)
    for v, ident in ((a, 'A_Color'), (b, 'B_Color')):
        s = _sock(mx.inputs, ident)
        if isinstance(v, (tuple, list)):
            s.default_value = (v[0], v[1], v[2], 1.0)
        else:
            nt.links.new(v, s)
    return _sock(mx.outputs, 'Result_Color')


def _ramp(nt, stops, interp='CONSTANT'):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = interp
    els = r.color_ramp.elements
    els[0].position = stops[0][0]
    els[0].color = (*stops[0][1], 1)
    els[1].position = stops[1][0]
    els[1].color = (*stops[1][1], 1)
    for pos, col in stops[2:]:
        e = els.new(pos)
        e.color = (*col, 1)
    return r


# per-brick tones (r02, research 9d4b8125: warm terracotta, matte; only ~4 % dark bricks now,
# the darker headers come from the header courses below): deep red, red-orange, orange, brown
BRICK_STOPS = [(0.0, (0.150, 0.046, 0.030)), (0.04, (0.235, 0.062, 0.035)), (0.30, (0.290, 0.080, 0.042)),
               (0.52, (0.255, 0.072, 0.044)), (0.70, (0.335, 0.106, 0.054)), (0.88, (0.215, 0.068, 0.042))]
MORTAR = (0.42, 0.385, 0.32)       # light warm buff / cream-grey ~10 mm joint (research 9d4b8125)
HEADER_TINT = (0.62, 0.50, 0.45)   # darker russet header courses (multiplied onto the brick tone)


def _math(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    for v, s in ((a, n.inputs[0]), (b, n.inputs[1])):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            s.default_value = float(v)
        else:
            nt.links.new(v, s)
    return n.outputs[0]


def mat_brick2(name, mortar=MORTAR, brick_w=0.215, course=0.0762, joint=0.005, header_every=6,
               header_tint=HEADER_TINT):
    """Variegated terracotta brick, 10 mm light buff joint (Mortar Size is per side) and a mortar
    bump. header_every=6 gives 5:1 American bond: every 6th course is a half-width header course
    tinted darker russet (1929/1939 walls); header_every=0 gives running bond (1955 block).
    UV u = metres along the wall, v = metres up (sp_kit.uv_walls)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = 0.86
    tc = nt.nodes.new('ShaderNodeTexCoord')
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = 0.5
    bt.offset_frequency = 2
    bt.squash = 0.5 if header_every else 1.0
    bt.squash_frequency = header_every if header_every else 2
    bt.inputs['Scale'].default_value = 1.0
    bt.inputs['Brick Width'].default_value = brick_w
    bt.inputs['Row Height'].default_value = course
    bt.inputs['Mortar Size'].default_value = joint
    bt.inputs['Bias'].default_value = 0.0
    bt.inputs['Color1'].default_value = (0, 0, 0, 1)
    bt.inputs['Color2'].default_value = (1, 1, 1, 1)
    bt.inputs['Mortar'].default_value = (0, 0, 0, 1)
    nt.links.new(tc.outputs['UV'], bt.inputs['Vector'])
    ramp = _ramp(nt, BRICK_STOPS)
    nt.links.new(bt.outputs['Color'], ramp.inputs['Fac'])
    base = ramp.outputs['Color']
    if header_every:
        # same row index as the brick texture (rownum % squash_frequency == 0 is squashed):
        # |fmod(floor(v / course), n)| < 0.5 -> header course
        sx = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['UV'], sx.inputs['Vector'])
        row = _math(nt, 'FLOOR', _math(nt, 'DIVIDE', sx.outputs['Y'], course))
        hdr = _math(nt, 'LESS_THAN', _math(nt, 'ABSOLUTE', _math(nt, 'MODULO', row, header_every)), 0.5)
        base = _mix_rgb(nt, hdr, base, header_tint, blend='MULTIPLY')
    col = _mix_rgb(nt, bt.outputs['Fac'], base, mortar)
    nt.links.new(col, p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.3
    bump.inputs['Distance'].default_value = 0.004
    nt.links.new(bt.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (0.25, 0.08, 0.05, 1)
    return m


def mat_glass2(name):
    """Window glass: per-pane random interior tone (dark rooms, some drawn light sheers) under a
    Fresnel sky tint and a sharp specular (r01 review: glass read as opaque flat dark panels).
    The walls behind the panes are solid, so transmission would only show brick."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = 0.04
    p.inputs['Specular IOR Level'].default_value = 1.0
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    ramp = _ramp(nt, [(0.0, (0.010, 0.012, 0.015)), (0.40, (0.028, 0.030, 0.033)),
                      (0.70, (0.150, 0.132, 0.098)), (0.86, (0.205, 0.190, 0.155))])
    nt.links.new(geo.outputs['Random Per Island'], ramp.inputs['Fac'])
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.3
    col = _mix_rgb(nt, lw.outputs['Fresnel'], ramp.outputs['Color'], (0.12, 0.14, 0.17))
    nt.links.new(col, p.inputs['Base Color'])
    m.diffuse_color = (0.03, 0.035, 0.04, 1)
    return m


def mat_carved(name, rgb=(0.60, 0.55, 0.44)):
    """Limestone with a cellular relief bump and darker hollows for the carved tower panels."""
    m = K.mat_plain(name, rgb, 0.8)
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 7.0
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.9
    bp.inputs['Distance'].default_value = 0.03
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    ramp = _ramp(nt, [(0.0, (rgb[0] * 0.55, rgb[1] * 0.55, rgb[2] * 0.55)), (0.18, rgb)], 'LINEAR')
    nt.links.new(vo.outputs['Distance'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    return m


def ring_wall(bmx, P, thick, z0, z1):
    """Closed wall ring (outer CCW polygon P, given thickness) between z0 and z1."""
    inner = K.offset_poly(P, -thick)
    k = len(P)
    ob_ = [bmx.verts.new((x, y, z0)) for x, y in P]
    ot = [bmx.verts.new((x, y, z1)) for x, y in P]
    ib = [bmx.verts.new((x, y, z0)) for x, y in inner]
    it = [bmx.verts.new((x, y, z1)) for x, y in inner]
    for i in range(k):
        j = (i + 1) % k
        bmx.faces.new((ob_[i], ob_[j], ot[j], ot[i]))
        bmx.faces.new((ib[j], ib[i], it[i], it[j]))
        bmx.faces.new((ot[i], ot[j], it[j], it[i]))
        bmx.faces.new((ob_[j], ob_[i], ib[i], ib[j]))
    return bmx


def tower_top(A, name, poly, z0, z1, thick=0.4, cop_h=0.2, cop_ov=0.07, panels=(), strips=(),
              peak_w=1.5, peak_h=0.16, corner_w=0.55, corner_h=0.07):
    """Flat stone-coped tower parapet (MARR-EXT-01 crop): brick ring z0..z1, a coping slab
    z1..z1+cop_h with a low raised gablet over each carved panel and slightly raised corner
    blocks. panels / strips: (edge, u_centre, width, z_bottom, z_top) carved limestone slabs
    standing 45 mm proud of the brick (edges of the CCW polygon, u from the edge start)."""
    P = K.ccw(poly)
    add(A, name + '_Parapet', ring_wall(bmesh.new(), P, thick, z0, z1), 'brick')
    st = bmesh.new()
    ring_wall(st, [tuple(q) for q in K.offset_poly(P, cop_ov)], thick + cop_ov + 0.04, z1, z1 + cop_h)
    zc = z1 + cop_h
    for i in range(len(P)):
        a, t, n, L = K.edge_frame(P, i)
        _box(st, a, t, n, -cop_ov, corner_w, zc - 0.01, zc + corner_h, -corner_w, cop_ov)
    for (i, uc, w, za, zb) in panels:
        a, t, n, L = K.edge_frame(P, i)
        hw = peak_w / 2
        prof = [(uc - hw, zc - 0.01), (uc + hw, zc - 0.01), (uc + hw, zc + 0.05), (uc, zc + 0.05 + peak_h),
                (uc - hw, zc + 0.05)]
        K.bm_profile_extrude(st, a, t, n, prof, -thick - 0.04, cop_ov + 0.012, 0)
    add(A, name + '_Coping', st, 'stone')
    cv = bmesh.new()
    bd = bmesh.new()
    for (i, uc, w, za, zb) in list(panels) + list(strips):
        a, t, n, L = K.edge_frame(P, i)
        _box(cv, a, t, n, uc - w / 2, uc + w / 2, za, zb, -0.03, 0.045)
        # raised plain border so the panel reads as a framed relief
        for u0, u1, q0, q1 in ((uc - w / 2, uc - w / 2 + 0.06, za, zb), (uc + w / 2 - 0.06, uc + w / 2, za, zb),
                               (uc - w / 2, uc + w / 2, za, za + 0.06), (uc - w / 2, uc + w / 2, zb - 0.06, zb)):
            _box(bd, a, t, n, u0, u1, q0, q1, 0.0, 0.07)
    if len(cv.verts):
        add(A, name + '_Carved', cv, 'carved')
        add(A, name + '_PanelFrames', bd, 'stone')
    else:
        cv.free()
        bd.free()
