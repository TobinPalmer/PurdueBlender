"""Matthews Hall (MTHW) second-pass exterior builder (massing_matthews_hall_mthw_9326885).

Run (through the batch wrapper):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_matthews_hall_mthw_9326885 \
      -- --python <abs path of this file>

Opens modular/buildings/massing_matthews_hall_mthw_9326885.blend, removes the first-pass exterior
objects from Asset_massing_matthews_hall_mthw_9326885 (the first pass has no interior objects; AssetRoot is
kept or created at identity), rebuilds the exterior with scripts/second_pass/sp_kit.py and saves the same
file (packed, compressed). Frame: the project's campus metres (X east, Y north, Z up from grade), identity
AssetRoot, exactly as the first pass. The wall plan is the 14-vertex Purdue GIS footprint (FID 235).

Every dimension below is labelled MEASURED (source + method) or EST (estimate). The evidence trail is in
audit/massing_matthews_hall_mthw_9326885/second_pass/change_log.md and the research dossier.
"""
import importlib.util
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BID = 'massing_matthews_hall_mthw_9326885'
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
GIS = os.path.join(REPO, 'audit', 'matthews_hall_mthw_9326885', 'sources', 'feature_235_wgs84.json')
MAIN_NAME = 'Matthews Hall (MTHW)'          # name of the main wall object, kept from the first pass


def load_kit():
    p = os.path.join(REPO, 'scripts', 'second_pass', 'sp_kit.py')
    spec = importlib.util.spec_from_file_location('sp_kit', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = load_kit()

# ----------------------------------------------------------------------------
# Footprint: MEASURED, Purdue GIS "BLDG Building Primary" FID 235 (EPSG:4326 snapshot), converted
# with the project's documented campus transform (same as the first-pass builder).
# ----------------------------------------------------------------------------


def campus_xy(lon, lat):
    return ((lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)), (lat - 40.4274) * 111040.0)


def gis_ring():
    with open(GIS, encoding='utf-8') as f:
        src = json.load(f)
    feat = next(f for f in src['features'] if int(f['id']) == 235)
    if feat['properties'].get('BLDG_ABBR') != 'MTHW':
        raise RuntimeError('GIS feature 235 is not MTHW')
    ring = feat['geometry']['coordinates'][0]
    if ring[0] == ring[-1]:
        ring = ring[:-1]
    if len(ring) != 14:
        raise RuntimeError('expected 14 footprint vertices, got %d' % len(ring))
    return [campus_xy(float(lo), float(la)) for lo, la in ring]


V = gis_ring()                  # v1..v14 in GIS order (clockwise); V[0] = v1
FOOT = K.ccw(V)                 # counter-clockwise copy used by sp_kit (FOOT[0] = v14)


def vtx(k):
    """GIS vertex v<k> (1-based, GIS numbering)."""
    return Vector(V[k - 1])


def lerp(a, b, f):
    return a + (b - a) * f


# Facade lines, start -> end in the counter-clockwise sense (interior on the left of travel, outward
# normal on the right), matching sp_kit.edge_frame.
# S: v13 -> v12 (W to E) is the street (Mitch Daniels Blvd) front with the portico.
FACE = {
    'S': (vtx(13), vtx(12)),
    'E': (vtx(12), vtx(11)),          # main block east face, S to N
    'W': (vtx(2), vtx(13)),           # main block west face, N to S (v2-v1-v14-v13 collinear within 5 mm)
    'NE_main': (vtx(11), vtx(10)),    # main block north face east of the wing, E to W
    'NW_main': (vtx(3), vtx(2)),      # main block north face west of the wing, E to W
    'WingE': (vtx(10), vtx(9)),       # north wing east face (south part), S to N
    'WingW': (vtx(4), vtx(3)),        # north wing west face, N to S
    'WingN': (vtx(5), vtx(4)),        # north wing north face, E to W
    'ProjS': (vtx(9), vtx(8)),        # NE projection south face, W to E
    'ProjE': (vtx(8), vtx(7)),        # NE projection east face, S to N
    'ProjN': (vtx(7), vtx(6)),        # NE projection north face, E to W
    'WingE2': (vtx(6), vtx(5)),       # north wing east face north of the projection, S to N
}


def face_point(face, s):
    """World XY at distance s (m) along a facade line from its start."""
    a, b = FACE[face]
    t = (b - a).normalized()
    return a + t * s


def face_len(face):
    a, b = FACE[face]
    return (b - a).length


# ----------------------------------------------------------------------------
# Heights (m above grade z=0). EST unless marked; refined from the dossier, see change_log.md.
# ----------------------------------------------------------------------------
H = dict(
    water_top=1.00,          # limestone water table top (EST, M1 photo)
    gf_sill=1.25, gf_head=3.45,
    belt_z0=4.05, belt_z1=4.62,   # heavy stone belt course between floors 1 and 2 (EST, M1)
    f2_sill=4.62, f2_head=7.00,   # 2nd-floor windows sit on the belt course (M1)
    string_z0=7.72, string_z1=7.90,
    f3_sill=7.90, f3_head=9.95,
    bed_z0=10.95, bed_z1=11.20,   # light bed mould under the soffit (M1)
    soffit=11.20,
    wall_top=11.45,               # wall prism top (hidden inside the eave block)
    eave=11.45,                   # roof eave plane (top of fascia)
)
EAVE_OVERHANG = 1.30   # EST, M1: deep bracketed eave
ROOF_PITCH = 20.0      # EST: roof not visible from the ground in M1 -> low hip

# ----------------------------------------------------------------------------
# Materials (procedural; linear RGB). EST colours matched to the dossier photos, see change_log.md.
# ----------------------------------------------------------------------------
COL = dict(
    brick=(0.26, 0.065, 0.040), mortar=(0.30, 0.28, 0.25),
    stone=(0.62, 0.56, 0.45),
    frame=(0.030, 0.026, 0.022), glass=(0.020, 0.025, 0.030),
    roof=(0.090, 0.085, 0.080), membrane=(0.25, 0.25, 0.25),
    soffit=(0.66, 0.60, 0.50), bracket=(0.055, 0.040, 0.030), fascia=(0.040, 0.036, 0.032),
    door=(0.030, 0.022, 0.016), steps=(0.50, 0.48, 0.44), lamp=(0.80, 0.74, 0.58),
)


def materials(A):
    K.standard_materials(A, brick=COL['brick'], stone=COL['stone'], frame=COL['frame'], glass=COL['glass'],
                         roof=COL['roof'], membrane=COL['membrane'])
    bpy.data.materials.remove(A.mats['brick'])      # replaced by a brick with this building's mortar colour
    A.mats['brick'] = K.mat_brick('MTHW_SP_Brick', COL['brick'], mortar=COL['mortar'], var=0.10)
    for key in ('soffit', 'bracket', 'fascia', 'door', 'steps', 'lamp'):
        rough = {'soffit': 0.75, 'bracket': 0.6, 'fascia': 0.45, 'door': 0.5, 'steps': 0.85, 'lamp': 0.3}[key]
        metal = {'fascia': 0.3, 'door': 0.2}.get(key, 0.0)
        A.mats[key] = K.mat_plain('MTHW_SP_' + key.capitalize(), COL[key], rough, metal)
    return A.mats


def ensure_root(A):
    """sp_kit.Asset keeps an existing AssetRoot; the first-pass file may lack one: create it at identity."""
    if A.root is None:
        root = bpy.data.objects.new('AssetRoot', None)
        root.empty_display_type = 'PLAIN_AXES'
        A.col.objects.link(root)
        root.matrix_world = Matrix.Identity(4)
        A.root = root
    return A.root


# ----------------------------------------------------------------------------
# Facade helpers on sp_kit.Wing
# ----------------------------------------------------------------------------

def wing_edge_at(W, face, s):
    """(edge index, u) of the Wing edge that carries facade `face` at distance s from its start."""
    p = face_point(face, s)
    a0, b0 = FACE[face]
    tf = (b0 - a0).normalized()
    for i in range(len(W.P)):
        a, t, n, L = W.edge(i)
        if t.dot(tf) < 0.999:
            continue
        u = (p - a).dot(t)
        if -0.02 <= u <= L + 0.02 and abs((p - a).dot(n)) < 0.05:
            return i, u
    raise RuntimeError('no wall edge for %s at s=%.2f' % (face, s))


def put(W, face, s, zb, w, h, **kw):
    """Recessed opening centred at s (m along `face`), sill zb, size w x h (sp_kit.Wing.opening args)."""
    i, u = wing_edge_at(W, face, s)
    W.opening(i, u, zb, w, h, **kw)
    return i, u


def face_frame(face):
    """(origin, unit tangent, outward normal, length) of a facade line, as sp_kit.edge_frame."""
    a, b = FACE[face]
    t = (b - a)
    L = t.length
    t = t / L
    return a, t, Vector((t.y, -t.x)), L


def box_on(bmx, face, u0, u1, z0, z1, d0, d1):
    a, t, n, L = face_frame(face)
    K.bm_box_oriented(bmx, a, t, n, u0, u1, z0, z1, d0, d1)


def cylinder(bmx, c, r, z0, z1, segs=16, r_top=None):
    """Vertical (optionally tapered) closed cylinder at XY centre c."""
    r_top = r if r_top is None else r_top
    bot = [bmx.verts.new((c.x + r * math.cos(2 * math.pi * k / segs), c.y + r * math.sin(2 * math.pi * k / segs), z0))
           for k in range(segs)]
    top = [bmx.verts.new((c.x + r_top * math.cos(2 * math.pi * k / segs), c.y + r_top * math.sin(2 * math.pi * k / segs), z1))
           for k in range(segs)]
    for k in range(segs):
        bmx.faces.new((bot[k], bot[(k + 1) % segs], top[(k + 1) % segs], top[k]))
    bmx.faces.new(top)
    bmx.faces.new(list(reversed(bot)))


def ring_prism(bmx, outer, inner, z0, z1):
    """Closed prism between two matching CCW outlines (outer, inner) from z0 to z1 (a frame/band ring)."""
    k = len(outer)
    ob = [bmx.verts.new((x, y, z0)) for x, y in outer]
    ot = [bmx.verts.new((x, y, z1)) for x, y in outer]
    ib = [bmx.verts.new((x, y, z0)) for x, y in inner]
    it = [bmx.verts.new((x, y, z1)) for x, y in inner]
    for i in range(k):
        j = (i + 1) % k
        bmx.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bmx.faces.new((ib[j], ib[i], it[i], it[j]))
        bmx.faces.new((ot[i], ot[j], it[j], it[i]))
        bmx.faces.new((ob[j], ob[i], ib[i], ib[j]))


def add_part(A, name, bmx, mat, uv='walls'):
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
    ob = A.add_mesh('MTHW_' + name, bmx, [A.mat(mat)])
    if uv == 'walls':
        K.uv_walls(ob)
    return ob


def band_ring(A, name, z0, z1, proj, mat='stone', back=0.05):
    """Continuous horizontal course around the whole footprint with true mitred corners
    (offset outlines), projecting `proj` m from the wall face."""
    bmx = bmesh.new()
    ring_prism(bmx, K.offset_poly(FOOT, proj), K.offset_poly(FOOT, -back), z0, z1)
    return add_part(A, name, bmx, mat)


def subtract(ob, cutter_bm):
    """EXACT boolean difference of a bmesh cutter from object `ob`, applied (as sp_kit.Wing.build does)."""
    bmesh.ops.recalc_face_normals(cutter_bm, faces=cutter_bm.faces)
    me = bpy.data.meshes.new('MTHW_TmpCutter')
    cutter_bm.to_mesh(me)
    cutter_bm.free()
    cut = bpy.data.objects.new('MTHW_TmpCutter', me)
    bpy.context.scene.collection.objects.link(cut)
    mod = ob.modifiers.new('cut', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cut
    mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    newme = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    name, n_old = old.name, len(old.polygons)
    ob.modifiers.clear()
    ob.data = newme
    bpy.data.meshes.remove(old)
    newme.name = name
    bpy.data.objects.remove(cut, do_unlink=True)
    bpy.data.meshes.remove(me)
    if len(newme.polygons) == n_old:      # fail loudly if the boolean was not evaluated
        raise RuntimeError('boolean on %s changed nothing (object not in the evaluated view layer?)' % ob.name)
    return ob


# ----------------------------------------------------------------------------
# Eave, roof, downspouts
# ----------------------------------------------------------------------------

def corner_turn(P, i):
    """Sine of the turn at vertex i of CCW polygon P (between edge i-1 and edge i):
    > 0 convex, < 0 re-entrant, ~0 straight (the collinear west-face joints v1 and v14)."""
    _, t0, _, _ = K.edge_frame(P, (i - 1) % len(P))
    _, t1, _, _ = K.edge_frame(P, i)
    return t0.x * t1.y - t0.y * t1.x


def eave(A, poly, z_soffit, z_eave, overhang, brk_spacing=0.70, brk_h=0.36, brk_w=0.13, name='Eave'):
    """Boxed eave over `poly`: soffit slab (cream underside), dark fascia ring at the drip edge and
    closely spaced dark brackets under the soffit (M1: bracketed overhanging eave)."""
    out = K.offset_poly(poly, overhang)
    bmx = bmesh.new()
    K.bm_prism(bmx, out, z_soffit, z_eave)
    add_part(A, name + '_Soffit', bmx, 'soffit', uv=None)
    bmx = bmesh.new()
    ring_prism(bmx, K.offset_poly(poly, overhang + 0.05), K.offset_poly(poly, overhang - 0.03),
               z_soffit - 0.08, z_eave + 0.06)
    add_part(A, name + '_Fascia', bmx, 'fascia')
    bmx = bmesh.new()
    n_br = 0
    def margin(j):
        s = corner_turn(poly, j)
        if abs(s) < 0.02:
            return brk_spacing / 2
        return 0.30 if s > 0 else overhang + 0.05

    for i in range(len(poly)):
        a, t, n, L = K.edge_frame(poly, i)
        m0, m1 = margin(i), margin((i + 1) % len(poly))
        span = L - m0 - m1
        if span < 0:
            continue
        k = max(1, int(round(span / brk_spacing)))
        for j in range(k + 1):
            u = m0 + span * j / k
            K.bm_box_oriented(bmx, a, t, n, u - brk_w / 2, u + brk_w / 2, z_soffit - brk_h, z_soffit, -0.02,
                              overhang - 0.10)
            n_br += 1
    add_part(A, name + '_Brackets', bmx, 'bracket')
    return n_br


def hip(A, name, quad, z_eave, pitch, overhang):
    """sp_kit full hip roof over a (near-)rectangle; the eave detail is built by eave()."""
    return K.hip_roof(A, name, quad, z_eave, pitch, overhang=overhang, fascia=0, mat='roof', top_mat='membrane')


def downspouts(A, spots, z_top, overhang, w=0.11, off=0.10):
    """Rectangular leaders from the gutter line to grade at (face, s) spots (M1: dark leaders)."""
    bmx = bmesh.new()
    for face, s in spots:
        box_on(bmx, face, s - w / 2, s + w / 2, 0.12, z_top - 0.10, off - w / 2, off + w / 2)
        box_on(bmx, face, s - w / 2, s + w / 2, z_top - 0.30, z_top - 0.10, off - w / 2, overhang - 0.05)
        box_on(bmx, face, s - w / 2 - 0.03, s + w / 2 + 0.03, 0.0, 0.25, off - w / 2 - 0.03, off + w / 2 + 0.12)
    return add_part(A, 'Downspouts', bmx, 'fascia')


# ----------------------------------------------------------------------------
# Street portico (M1): one-storey limestone porch, round columns between square antae/side walls,
# entablature with an inscription panel whose top meets the belt course, steps, lanterns.
# ----------------------------------------------------------------------------

def portico(A, face, p):
    s0, s1, D, zf = p['s0'], p['s1'], p['depth'], p['floor']
    aw, ct, at, ft, kt = p['anta_w'], p['col_top'], p['arch_top'], p['frieze_top'], p['corn_top']
    st = bmesh.new()
    a, t, n, L = face_frame(face)
    box_on(st, face, s0, s1, 0.0, zf, -0.05, D)                                   # podium / porch floor
    nst = p['steps']
    rise = zf / nst
    for k in range(1, nst):                                                     # front steps
        box_on(st, face, s0 + p['step_inset'], s1 - p['step_inset'], 0.0, zf - k * rise,
               D + (k - 1) * p['tread'], D + k * p['tread'])
    for u0, u1 in ((s0, s0 + aw), (s1 - aw, s1)):                                # antae / side walls
        box_on(st, face, u0, u1, zf, ct, -0.05, D)
        box_on(st, face, u0 - 0.04, u1 + 0.04, zf, zf + 0.30, -0.05, D + 0.04)    # anta base
        box_on(st, face, u0 - 0.05, u1 + 0.05, ct - 0.22, ct, -0.05, D + 0.05)    # anta capital
    box_on(st, face, s0, s1, ct, at, -0.05, D)                                   # architrave + porch ceiling
    box_on(st, face, s0 + 0.02, s1 - 0.02, at, ft, -0.05, D - 0.02)               # frieze
    box_on(st, face, s0 - 0.18, s1 + 0.18, ft, kt, -0.05, D + 0.22)               # cornice
    box_on(st, face, s0 - 0.08, s1 + 0.08, ft - 0.06, ft, -0.05, D + 0.10)        # bed mould
    nc = p['n_cols']
    for k in range(1, nc + 1):                                                  # columns
        u = s0 + aw / 2 + (s1 - s0 - aw) * k / (nc + 1)
        c = a + t * u + n * (D - p['col_back'])
        r = p['col_r']
        box_on(st, face, u - r - 0.07, u + r + 0.07, zf, zf + 0.12, D - p['col_back'] - r - 0.07,
               D - p['col_back'] + r + 0.07)                                     # plinth
        cylinder(st, c, r + 0.05, zf + 0.12, zf + 0.24, 20)                      # torus (simplified)
        cylinder(st, c, r, zf + 0.24, ct - 0.30, 20, r_top=r * 0.86)             # shaft with taper
        cylinder(st, c, r * 0.95, ct - 0.30, ct - 0.14, 20, r_top=r * 1.12)      # echinus (simplified)
        box_on(st, face, u - r - 0.08, u + r + 0.08, ct - 0.14, ct, D - p['col_back'] - r - 0.08,
               D - p['col_back'] + r + 0.08)                                     # abacus
    add_part(A, 'Portico_Stone', st, 'stone')
    # inscription panel on the frieze (lettering not modelled; text unverified)
    pn = bmesh.new()
    mid = (s0 + s1) / 2
    box_on(pn, face, mid - p['panel_w'] / 2, mid + p['panel_w'] / 2, at + 0.06, ft - 0.06, D - 0.02, D + 0.005)
    add_part(A, 'Portico_Panel', pn, 'steps')
    # lanterns on the anta fronts
    lf = bmesh.new()
    lg = bmesh.new()
    for u in (s0 + aw / 2, s1 - aw / 2):
        box_on(lf, face, u - 0.05, u + 0.05, p['lamp_z'] - 0.05, p['lamp_z'] + 0.25, D, D + 0.12)      # bracket
        box_on(lf, face, u - 0.17, u + 0.17, p['lamp_z'] + 0.52, p['lamp_z'] + 0.60, D + 0.06, D + 0.40)  # cap
        box_on(lg, face, u - 0.14, u + 0.14, p['lamp_z'], p['lamp_z'] + 0.52, D + 0.09, D + 0.37)       # glass
    add_part(A, 'Portico_LanternFrame', lf, 'fascia')
    add_part(A, 'Portico_LanternGlass', lg, 'lamp')


# ----------------------------------------------------------------------------
# Facade schedules. s = metres along the facade line from its start (see FACE), floors from H.
# ----------------------------------------------------------------------------
WIN = dict(depth=0.25, frame_w=0.07, sill_mat='stone', frame_mat='frame', glass_mat='glass')
F2 = dict(zb=H['f2_sill'], h=H['f2_head'] - H['f2_sill'], w=1.55, mull=(2, 3), sill=False)
F3 = dict(zb=H['f3_sill'], h=H['f3_head'] - H['f3_sill'], w=1.55, mull=(2, 3), sill=False)
GF = dict(zb=H['gf_sill'], h=H['gf_head'] - H['gf_sill'], w=1.75, mull=(2, 3), sill=True)


def bays(L, n, margin):
    step = (L - 2 * margin) / n
    return [margin + step * (k + 0.5) for k in range(n)]


S_BAYS = [face_len('S') / 2 + (k - 2) * 3.90 for k in range(5)]        # EST, M1: 5 bays, wide end piers

# face -> list of (floor spec, [s positions]); PROVISIONAL rhythm on faces without photo evidence yet.
SCHEDULE = {
    'S': [(GF, [S_BAYS[0], S_BAYS[4]]), (F2, S_BAYS), (F3, S_BAYS)],
}
for _face, _n, _m in (('E', 13, 4.2), ('W', 13, 4.2), ('WingW', 4, 2.0), ('WingN', 3, 2.5)):
    _pos = bays(face_len(_face), _n, _m)
    SCHEDULE[_face] = [(GF, _pos), (F2, _pos), (F3, _pos)]

PORTICO = dict(s0=S_BAYS[1] - 1.10, s1=S_BAYS[3] + 1.10, depth=2.40, floor=0.60, anta_w=0.62,
               col_top=3.65, arch_top=3.95, frieze_top=4.40, corn_top=H['belt_z1'], n_cols=4, col_r=0.23,
               col_back=0.40, steps=4, tread=0.33, step_inset=0.30, panel_w=4.2, lamp_z=2.30)
DOORS = dict(zb=PORTICO['floor'], h=2.75, w=1.45, mull=(2, 1), transom=2.15, door=True, sill=False,
             glass_mat='door')
DOWNSPOUTS = [('S', (S_BAYS[0] + S_BAYS[1]) / 2), ('S', (S_BAYS[3] + S_BAYS[4]) / 2)]   # EST, M1


def x_on(p, q, y):
    """x of the line p-q at height y (plan)."""
    return p.x + (q.x - p.x) * (y - p.y) / (q.y - p.y)


def y_on(p, q, x):
    """y of the line p-q at x (plan)."""
    return p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x)


def wing_quad(y_s):
    """North wing roof rectangle: wing side walls (v4-v3 and v5-v10 lines) extended south to y_s so the
    hidden part of its hip lies inside the main roof (valleys form at the intersection). With equal pitches
    the wing roof stays below the main roof wherever it is nearer its own eave than the main eave, so the
    hidden south hip needs y_s well south of the main north wall (ridge start ~14 m inside)."""
    v3, v4, v5, v10 = vtx(3), vtx(4), vtx(5), vtx(10)
    return [(x_on(v4, v3, y_s), y_s), (x_on(v5, v10, y_s), y_s), (v5.x, v5.y), (v4.x, v4.y)]


def proj_quad(x_w):
    """NE projection (v6-v7-v8-v9) roof rectangle, extended west to x_w inside the wing roof, so its
    hidden west hip lies under the wing's east slope."""
    v6, v7, v8, v9 = vtx(6), vtx(7), vtx(8), vtx(9)
    return [(x_w, y_on(v9, v8, x_w)), (v8.x, v8.y), (v7.x, v7.y), (x_w, y_on(v6, v7, x_w))]


def build(asset_path):
    A = K.Asset(asset_path, BID, keep_regex=None, prefix='MTHW')
    ensure_root(A)
    materials(A)
    W = K.Wing(A, 'Main', FOOT, 0.0, H['soffit'], wall_mat='brick')
    for face, rows in SCHEDULE.items():
        for spec, pos in rows:
            kw = dict(WIN)
            kw.update({k: v for k, v in spec.items() if k not in ('zb', 'h', 'w')})
            for s in pos:
                put(W, face, s, spec['zb'], spec['w'], spec['h'], **kw)
    for s in S_BAYS[1:4]:
        kw = dict(WIN)
        kw.update({k: v for k, v in DOORS.items() if k not in ('zb', 'h', 'w')})
        put(W, 'S', s, DOORS['zb'], DOORS['w'], DOORS['h'], **kw)
    walls = W.build()
    if len(walls.data.polygons) <= len(FOOT) + 2:
        raise RuntimeError('wall openings were not cut')
    walls.name = MAIN_NAME
    walls.data.name = MAIN_NAME
    # courses (stone), mitred around the footprint
    wt = band_ring(A, 'WaterTable', 0.0, H['water_top'], 0.08)
    band_ring(A, 'BeltCourse_Lower', H['belt_z0'], H['belt_z0'] + 0.34, 0.10)
    band_ring(A, 'BeltCourse_Cornice', H['belt_z0'] + 0.34, H['belt_z1'], 0.20)
    band_ring(A, 'StringCourse', H['string_z0'], H['string_z1'], 0.06)
    band_ring(A, 'BedMould', H['bed_z0'], H['bed_z1'], 0.10)
    # open the water table where the porch doors are
    cut = bmesh.new()
    box_on(cut, 'S', PORTICO['s0'] + PORTICO['anta_w'], PORTICO['s1'] - PORTICO['anta_w'],
           PORTICO['floor'] - 0.01, H['water_top'] + 0.2, -0.3, 0.4)
    subtract(wt, cut)
    portico(A, 'S', PORTICO)
    n_br = eave(A, FOOT, H['soffit'], H['eave'], EAVE_OVERHANG)
    main_quad = [tuple(vtx(13)), tuple(vtx(12)), tuple(vtx(11)), tuple(vtx(2))]
    z_main = hip(A, 'Main', main_quad, H['eave'], ROOF_PITCH, EAVE_OVERHANG)
    z_wing = hip(A, 'Wing', wing_quad(-305.0), H['eave'] - 0.005, ROOF_PITCH, EAVE_OVERHANG)
    z_proj = hip(A, 'Proj', proj_quad(-228.0), H['eave'] - 0.010, ROOF_PITCH, EAVE_OVERHANG)
    downspouts(A, DOWNSPOUTS, H['soffit'], EAVE_OVERHANG)
    for o in A.col.all_objects:
        if o.type == 'MESH':
            o['mthw_sp_evidence'] = 'see audit/%s/second_pass/change_log.md' % BID
    A.save()
    summary = dict(asset=asset_path, objects=len(A.col.all_objects), brackets=n_br, ridge_main=z_main,
                   ridge_wing=z_wing, ridge_proj=z_proj, wall_polys=len(walls.data.polygons))
    print('MTHW_BUILD', json.dumps(summary))
    return summary


if __name__ == '__main__':
    import sys
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    build(os.path.abspath(args[0]) if args else ASSET)
