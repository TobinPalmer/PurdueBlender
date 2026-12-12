"""Second-pass EXTERIOR builder: Agricultural Administration Building (AGAD), Purdue (1908-09, R. P. Daggett).

Deterministic, headless:
  python audit/second_pass_rossen_next30/tools/run_blender.py --building agricultural_administration_building -- \
      --python modular/buildings/build_agricultural_administration_building_second_pass.py

Dimensions: research/second_pass/buildings/agricultural_administration_building/README.md (GIS FID 267 ring,
LiDAR roof planes, elevation heights, window families) plus modeler measurements on S07/S08/S09 recorded in
audit/agricultural_administration_building/second_pass/change_log.md.  Exterior-only mode (brief 1.6): no interior.
The z=0 outline of AGAD_GIS_outline_primary_shell is the exact 24-vertex GIS ring (no footprint change).
Vertical datum: research answer 2 (52e50fce): water table 2.70-3.02, F1 3.36-6.68, F2 8.50-11.50, capitals
11.88-12.48, architrave 12.48-12.90 (= GIS F03 slab), brick frieze 12.90-13.78, modillion cornice 13.78-14.66.
North centre (E05 bay N6): photo composition (S03/S04/S05/S09, hires_pb_120) at true vertical scale.
"""
import hashlib
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sp_kit as K  # noqa: E402

BID = 'agricultural_administration_building'
BLEND = os.path.join(HERE,BID+'.blend')
BASE = os.path.join(HERE,'source_r01.blend')
BASE_SHA = 'f5375efb4b13574fd677e1ba22b6b50a60b51befa06b2445f218800fab910be7'
REV = 'r03'

# ----------------------------------------------------------------------------------------------
# GIS ring (local metres, clockwise), dossier section 2 / cache refs ring_local_xy.json
# ----------------------------------------------------------------------------------------------
RING = [(-34.164, -9.205), (-33.667, 16.568), (-16.1, 16.23), (-16.131, 14.504), (-7.791, 14.357),
        (-7.787, 14.711), (3.831, 14.591), (3.824, 13.86), (11.734, 13.781), (11.75, 15.326),
        (29.258, 14.731), (28.102, -25.567), (10.725, -25.071), (11.319, -4.181), (-1.276, -3.824),
        (-1.319, -5.409), (-5.087, -5.311), (-5.047, -3.735), (-16.789, -3.441), (-16.941, -9.628),
        (-18.416, -9.595), (-18.499, -13.429), (-33.029, -13.115), (-32.945, -9.229)]
# two-storey block: ring minus porch (v15,v16) and terrace (v20..v23)
P2_IDX = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 17, 18, 19]
P2 = [RING[i] for i in P2_IDX]

# ----------------------------------------------------------------------------------------------
# Heights (dossier 3.x; z=0 local grade)
# ----------------------------------------------------------------------------------------------
Z_BASE = 2.70            # top of limestone ashlar base = water-table bottom (research answer 2: 2.70-3.02)
BRICK_D = -0.08          # brick plane relative to GIS line (base is 0.08 proud)
F1_SILL, F1_HEAD = 3.36, 6.68      # research answer 2 (S03/S06/S09, +-0.05)
F2_SILL, F2_HEAD = 8.50, 11.50     # lug sills 8.26-8.50; F2 keystones run up to ARC0
STAIR_HEAD = 11.65                 # E2/W2 stair-window crown (S08)
CAP0, CAP1 = 11.88, 12.48          # giant pilaster capitals
ARC0, ARC1 = 12.48, 12.90          # architrave (= GIS F03 slab 40.95 ft)
COR0, EAVE = 13.78, 14.66          # brick frieze 12.90-13.78; modillion cornice 13.78-14.66 (LiDAR eave)
MOD0, MOD1 = 13.84, 14.08          # modillion band: 0.24 m blocks, 0.30 wide @ 0.60
B_SILL, B_SPRING, B_CROWN = 0.45, 1.65, 2.02
PITCH = math.tan(math.radians(38.1))
THETA = math.radians(1.5)  # building axes are rotated ~1.5 deg clockwise from local axes

# ----------------------------------------------------------------------------------------------
# Small deterministic RNG (blind heights etc.)
# ----------------------------------------------------------------------------------------------
_SEED = [20261207]


def rnd():
    _SEED[0] = (1103515245 * _SEED[0] + 12345) % 2147483648
    return _SEED[0] / 2147483648.0


# ----------------------------------------------------------------------------------------------
# Facade frame helper
# ----------------------------------------------------------------------------------------------
class Face:
    """Straight wall run of a CW ring: u along the run from a, d along the outward normal (d=0: GIS line)."""

    def __init__(self, a, b, name=''):
        self.a = Vector(a)
        v = Vector(b) - self.a
        self.L = v.length
        self.t = v / self.L
        self.n = Vector((-self.t.y, self.t.x))
        self.name = name

    def ux(self, x):
        return (x - self.a.x) / self.t.x

    def uy(self, y):
        return (y - self.a.y) / self.t.y

    def p(self, u, d, z):
        q = self.a + self.t * u + self.n * d
        return (q.x, q.y, z)


def ring_face(i, name=''):
    return Face(RING[i], RING[(i + 1) % len(RING)], name)


def edge_cw(P, i):
    a = Vector(P[i]); b = Vector(P[(i + 1) % len(P)])
    t = b - a; L = t.length; t = t / L
    return a, t, Vector((-t.y, t.x)), L


def off_cw(P, d):
    """Mitred offset of a CW polygon; d>0 outward."""
    n = len(P); out = []
    for i in range(n):
        a0, t0, n0, _ = edge_cw(P, (i - 1) % n)
        a1, t1, n1, _ = edge_cw(P, i)
        p0 = a0 + n0 * d; p1 = a1 + n1 * d
        den = t0.x * t1.y - t0.y * t1.x
        if abs(den) < 0.05:
            out.append(((p1 + (Vector(P[i]) + n0 * d)) / 2).to_tuple()); continue
        s = ((p1.x - p0.x) * t1.y - (p1.y - p0.y) * t1.x) / den
        q = p0 + t0 * s
        out.append((q.x, q.y))
    return out


def rot_back(xr, yr, z=None):
    """Rotated (building-axis) frame -> local XY."""
    c, s = math.cos(THETA), math.sin(THETA)
    x = xr * c + yr * s
    y = -xr * s + yr * c
    return (x, y) if z is None else (x, y, z)


def to_rot(x, y):
    c, s = math.cos(THETA), math.sin(THETA)
    return (x * c - y * s, x * s + y * c)


# ----------------------------------------------------------------------------------------------
# Geometry accumulators (one bmesh per material key; walls get booleans)
# ----------------------------------------------------------------------------------------------
BM = {}
OPEN = set()            # keys holding single-sided sheets (no normal recalculation)
CUT = {'base': bmesh.new(), 'brick': bmesh.new()}


def bmk(key):
    if key not in BM:
        BM[key] = bmesh.new()
    return BM[key]


def box(key, F, u0, u1, z0, z1, d0, d1):
    if abs(u1 - u0) < 1e-4 or abs(z1 - z0) < 1e-4 or abs(d1 - d0) < 1e-4:
        return
    K.bm_box_oriented(bmk(key), F.a, F.t, F.n, min(u0, u1), max(u0, u1), min(z0, z1), max(z0, z1),
                      min(d0, d1), max(d0, d1))


def pex(key, F, prof, d0, d1):
    K.bm_profile_extrude(bmk(key), F.a, F.t, F.n, prof, min(d0, d1), max(d0, d1))


def sheet(key, F, prof, d):
    """Single outward-facing polygon in a facade plane (glass, blinds, interior backing)."""
    OPEN.add(key)
    b = bmk(key)
    vs = [b.verts.new(F.p(u, d, z)) for u, z in prof]
    f = b.faces.new(vs)
    f.normal_update()
    if f.normal.dot(Vector((F.n.x, F.n.y, 0.0))) < 0:
        f.normal_flip()


def cut(wall, F, prof, d0, d1=0.30):
    # The inherited shallow brick panels stay blind. Windows and doorways pass
    # through the recorded 0.41 m masonry into their corresponding spaces.
    inside = -0.58 if d0<=-.38 else d0
    K.bm_profile_extrude(CUT[wall], F.a, F.t, F.n, prof, min(inside, d1), max(inside, d1))


def rp(u0, u1, z0, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def seg_pts(uc, hw, zs, zc, n=12):
    """Segmental arc from (uc+hw, zs) over the crown zc to (uc-hw, zs)."""
    rise = max(1e-3, zc - zs)
    R = (hw * hw + rise * rise) / (2 * rise)
    cz = zc - R
    a0 = math.asin(min(1.0, hw / R))
    return [(uc + R * math.sin(a0 - 2 * a0 * i / n), cz + R * math.cos(a0 - 2 * a0 * i / n)) for i in range(n + 1)]


def seg_prof(uc, hw, z0, zs, zc, n=12):
    return [(uc - hw, z0), (uc + hw, z0)] + seg_pts(uc, hw, zs, zc, n)


def seg_ring(uc, hw_in, hw_out, zs, zc_in, zc_out, n=14):
    outer = seg_pts(uc, hw_out, zs, zc_out, n)
    inner = seg_pts(uc, hw_in, zs, zc_in, n)
    return outer + list(reversed(inner))


def beam(key, p0, p1, w):
    """Square-section bar between two 3D points (handrails, posts)."""
    b = bmk(key)
    p0 = Vector(p0); p1 = Vector(p1)
    e = (p1 - p0).normalized()
    up = Vector((0, 0, 1)) if abs(e.z) < 0.9 else Vector((1, 0, 0))
    s1 = e.cross(up).normalized() * (w / 2)
    s2 = e.cross(s1).normalized() * (w / 2)
    vs = [b.verts.new(p + o) for p in (p0, p1) for o in (s1 + s2, s1 - s2, -s1 - s2, -s1 + s2)]
    for i in range(4):
        j = (i + 1) % 4
        b.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))
    b.faces.new((vs[3], vs[2], vs[1], vs[0]))
    b.faces.new((vs[4], vs[5], vs[6], vs[7]))


def cyl(key, cx, cy, r, z0, z1, segs=16):
    P = [(cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    K.bm_prism(bmk(key), P, z0, z1)


def prism(key, P, z0, z1):
    K.bm_prism(bmk(key), P, z0, z1)


# ----------------------------------------------------------------------------------------------
# Materials (procedural only)
# ----------------------------------------------------------------------------------------------
MAT = {}


def _nodes(m):
    m.use_nodes = True
    return m.node_tree


def mat_glass(name):
    m = bpy.data.materials.new(name)
    nt = _nodes(m)
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    # r02: lighter transmission (blinds behind the glass read, S07/S08) and a stronger blue-grey reflection
    # (unobstructed panes read light in S03/S07/S08; sp_render's sky is dim, so IOR 2.1 read near-black)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (0.80, 0.84, 0.86, 1)
    gl = nt.nodes.new('ShaderNodeBsdfPrincipled')
    gl.inputs['Base Color'].default_value = (0.80, 0.88, 0.95, 1)
    gl.inputs['Metallic'].default_value = 1.0
    gl.inputs['Roughness'].default_value = 0.04
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 3.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs['Fac'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.10, 0.12, 0.14, 1)
    return m


def mat_seam(name, rgb, pitch=0.42):
    """Standing-seam metal: seams every `pitch` m along UV u (uv_roof: u along eave)."""
    m = bpy.data.materials.new(name)
    nt = _nodes(m)
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = 0.48
    p.inputs['Metallic'].default_value = 0.15
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = pitch
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    # r02: seam band 0.075 -> 0.09 of the pitch and DARKER than the pan (x0.72, was x1.18): S09 shows the seams as
    # dark lines ~19 px apart (= 0.45 m at the dossier's 42.4 px/m), i.e. the shadowed rib side reads, not a highlight
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.09
    mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    mixc.inputs[6].default_value = (*rgb, 1)
    mixc.inputs[7].default_value = (*(c * 0.72 for c in rgb), 1)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.03
    nt.links.new(tc.outputs['UV'], sp.inputs[0])
    nt.links.new(sp.outputs[0], dv.inputs[0])
    nt.links.new(dv.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], lt.inputs[0])
    nt.links.new(lt.outputs[0], mixc.inputs[0])
    nt.links.new(mixc.outputs[2], p.inputs['Base Color'])
    nt.links.new(lt.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def build_materials():
    MAT.update({
        'ashlar': K.mat_brick('AGAD_SP_Limestone_Ashlar', (0.50, 0.465, 0.39), mortar=(0.40, 0.37, 0.31),
                              var=0.05, brick_w=1.25, course=0.35, rough=0.82),
        'stone': K.mat_plain('AGAD_SP_Limestone_Trim', (0.53, 0.495, 0.415), 0.74),
        'incise': K.mat_plain('AGAD_SP_Limestone_Incised', (0.17, 0.155, 0.13), 0.85),
        # r02 re-freeze: painted galvanised sheet-metal cornice (research answer 3, dossier materials row:
        # #9C9FA6-#A6AAB0, metallic ~0.20, roughness ~0.42); mid-range sRGB #A1A5AB -> linear below
        'cornice': K.mat_plain('AGAD_SP_Cornice_Painted_Metal', (0.356, 0.376, 0.407), 0.42, 0.20),
        'brick': K.mat_brick('AGAD_SP_Brick_Russet', (0.14, 0.052, 0.038), mortar=(0.20, 0.185, 0.165),
                             var=0.24, brick_w=0.213, course=0.0675, rough=0.88),
        'brick_dark': K.mat_brick('AGAD_SP_Brick_Base_Panel', (0.072, 0.025, 0.020), mortar=(0.15, 0.14, 0.13),
                                  var=0.22, brick_w=0.213, course=0.0675, rough=0.9),
        'frame': K.mat_plain('AGAD_SP_Bronze_Frame', (0.020, 0.018, 0.016), 0.40, 0.55),
        'glass': mat_glass('AGAD_SP_Glass'),
        'blind': K.mat_plain('AGAD_SP_Blind_Cream', (0.60, 0.56, 0.47), 0.9),
        'shade': K.mat_plain('AGAD_SP_Shade_Dark', (0.035, 0.035, 0.04), 0.9),
        'backing': K.mat_plain('AGAD_SP_Interior_Dark', (0.012, 0.012, 0.013), 0.95),
        'door': K.mat_plain('AGAD_SP_Bronze_Door', (0.028, 0.021, 0.015), 0.35, 0.6),
        'roof': mat_seam('AGAD_SP_Roof_StandingSeam', (0.48, 0.15, 0.10)),   # r02: dossier sRGB #B86B58
        'membrane': K.mat_plain('AGAD_SP_Roof_Membrane', (0.065, 0.068, 0.072), 0.9),
        'rail': K.mat_plain('AGAD_SP_Aluminium_Rail', (0.70, 0.70, 0.72), 0.3, 0.85),
        'vent_white': K.mat_plain('AGAD_SP_Vent_White', (0.70, 0.70, 0.68), 0.5),
        'vent_dark': K.mat_plain('AGAD_SP_Vent_Dark', (0.05, 0.05, 0.05), 0.5, 0.4),
    })
    return MAT


# ----------------------------------------------------------------------------------------------
# Faces of the two-storey block (P2) and the EXACT boolean helper
# ----------------------------------------------------------------------------------------------
def pface(i, name=''):
    return Face(P2[i], P2[(i + 1) % len(P2)], name)


def apply_bool(ob, cbm, op='DIFFERENCE', name='cut'):
    """EXACT boolean of object `ob` with the closed bmesh `cbm`; result baked into ob.data."""
    if len(cbm.verts) == 0:
        cbm.free()
        return ob
    bmesh.ops.recalc_face_normals(cbm, faces=cbm.faces)
    me = bpy.data.meshes.new('AGAD_tmp_' + name)
    cbm.to_mesh(me)
    cbm.free()
    co = bpy.data.objects.new('AGAD_tmp_' + name, me)
    ob.users_collection[0].objects.link(co)
    mod = ob.modifiers.new('agad_bool', 'BOOLEAN')
    mod.operation = op
    mod.object = co
    mod.solver = 'EXACT'
    try:
        mod.use_self = True
    except Exception:
        pass
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    newme = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    mats = list(old.materials)
    ob.modifiers.clear()
    ob.data = newme
    bpy.data.meshes.remove(old)
    newme.materials.clear()
    for m in mats:
        newme.materials.append(m)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.meshes.remove(me)
    return ob


# ----------------------------------------------------------------------------------------------
# Window, head, sill, basement, panel and pilaster helpers
# ----------------------------------------------------------------------------------------------
def arch_z(uc, hw, zs, zc, u):
    rise = max(1e-3, zc - zs)
    R = (hw * hw + rise * rise) / (2 * rise)
    du = u - uc
    return zc - R + math.sqrt(max(0.0, R * R - du * du))


def opening_prof(uc, w, z0, zt, crown=None):
    if crown is None or crown <= zt + 1e-3:
        return rp(uc - w / 2, uc + w / 2, z0, zt)
    return seg_prof(uc, w / 2, z0, zt, crown, 14)


def glazing(F, uc, w, z0, zt, crown=None, cols=1, mull=0.16, rails=(), blinds=True,
            dg=-0.27, fr=(-0.30, -0.24), dback=-0.48, dblind=-0.33, bw=0.065):
    """Glass, dark interior backing, bronze frame/mullions/rails and occasional cream blinds."""
    prof = opening_prof(uc, w, z0, zt, crown)
    sheet('glass', F, prof, dg)
    sheet('backing', F, prof, dback)
    f0, f1 = fr
    u0, u1 = uc - w / 2, uc + w / 2
    arched = crown is not None and crown > zt + 1e-3
    box('frame', F, u0, u1, z0, z0 + bw, f0, f1)
    box('frame', F, u0, u0 + bw, z0, zt, f0, f1)
    box('frame', F, u1 - bw, u1, z0, zt, f0, f1)
    if arched:
        pex('frame', F, seg_ring(uc, w / 2 - bw, w / 2, zt, crown - bw, crown), f0, f1)
    else:
        box('frame', F, u0, u1, zt - bw, zt, f0, f1)
    sw = (w - (cols - 1) * mull) / cols
    for k in range(1, cols):
        um = u0 + k * sw + (k - 1) * mull
        top = arch_z(uc, w / 2, zt, crown, um + mull / 2) if arched else zt
        box('frame', F, um, um + mull, z0, top, f0 - 0.01, f1 + 0.01)
    for zr, hr in rails:
        box('frame', F, u0, u1, zr - hr / 2, zr + hr / 2, f0, f1 - 0.005)
    if not blinds:
        return
    # r02: cream shades are common in S03/S07/S08 (upper sash shade at the meeting rail or part-way down,
    # lower-sash blinds at varied heights, some full height); non-overlapping sheets per sash column
    rtop = max([zr for zr, _ in rails] + [z0])
    up = rtop > z0 + 0.5
    for k in range(cols):
        su0 = u0 + k * (sw + mull)
        a0, a1 = su0 + 0.02, su0 + sw - 0.02
        r = rnd()
        if r < 0.12:
            sheet('blind', F, rp(a0, a1, z0 + 0.08, zt - 0.06), dblind)
            continue
        if up and r < 0.52:
            zb = rtop + 0.04 if rnd() < 0.6 else zt - (0.35 + 0.45 * rnd()) * (zt - rtop)
            sheet('blind', F, rp(a0, a1, zb, zt - 0.05), dblind)
        if rnd() < 0.30:
            ztop = rtop - 0.05 if up else zt - 0.05
            zb = ztop - (0.25 + 0.55 * rnd()) * (ztop - z0)
            sheet('blind', F, rp(a0, a1, max(z0 + 0.08, zb), ztop), dblind)


def head_flat(F, uc, w, H, earl=0.72, earr=0.72, d0=-0.10, d1=-0.04):
    """Crossette-eared flat lintel (S07): L-shaped ear stones, rise blocks, keystone, brick between."""
    for s, e in ((-1, earl), (1, earr)):
        e = max(0.10, e)
        j = uc + s * w / 2
        box('stone', F, j - s * 0.20, j + s * e, H, H + 0.16, d0, d1)
        box('stone', F, j, j + s * e, H - 0.14, H, d0, d1)
        box('stone', F, j - s * 0.30, j + s * min(0.17, e), H + 0.16, H + 0.42, d0, d1)
    box('stone', F, uc - 0.15, uc + 0.15, H - 0.03, H + 0.50, d0, d1 + 0.03)


def head_arch(F, uc, w, zs, zc, earl=0.36, earr=0.36, top=ARC0, kw=0.42, d0=-0.10, d1=-0.04):
    """F2 head (S03/S08 crops): segmental brick arch with stone springer ears and a tall trapezoidal keystone
    that butts against the architrave (research answer 2)."""
    for s, e in ((-1, earl), (1, earr)):
        e = max(0.08, e)
        j = uc + s * w / 2
        box('stone', F, j, j + s * e, zs - 0.24, zs + 0.42, d0, d1)
        zi = arch_z(uc, w / 2, zs, zc, j - s * 0.14) + 0.03
        box('stone', F, j - s * 0.14, j, zi, zs + 0.42, d0, d1)
    kt = kw / 2 + 0.07
    pex('stone', F, [(uc - kw / 2, zc - 0.04), (uc + kw / 2, zc - 0.04), (uc + kt, top), (uc - kt, top)],
        d0, d1 + 0.03)


def lug_sill(F, uc, w, z, ext=0.15, h=0.24, ext2=None):
    """F2 stone sill; ext/ext2 = projection past the jambs at the u-start / u-end side."""
    e2 = ext if ext2 is None else ext2
    box('stone', F, uc - w / 2 - ext, uc + w / 2 + e2, z - h, z, -0.10, 0.06)


KIND = {'pair': (2, 0.36), 'npair': (2, 0.12), 'single': (1, 0.0)}   # r02: pair centre strip 0.16 -> 0.36 (S07)
MAIN_BW = 0.11                                                       # r02: outer sash frame 0.065 -> 0.11 (S07)


def window(F, uc, w, kind, z0, zt, floor, earl, earr, wall='brick', scap=0.25):
    """Main window: brick cut, glazing, head; floor 1 = flat crossette, floor 2 = segmental arch.
    scap: F2 sill projection cap (r02: 0.25 short lugs on the north faces, S03/S08; 0.72 on E10, S07)."""
    cols, mull = KIND[kind]
    h = zt - z0
    if floor == 2:
        rise = 0.085 * w
        zs = zt - rise
        cut(wall, F, opening_prof(uc, w, z0, zs, zt), -0.50)
        hs = zs - z0
        glazing(F, uc, w, z0, zs, zt, cols, mull, rails=((z0 + 0.34 * hs, 0.05), (z0 + 0.72 * hs, 0.065)),
                bw=MAIN_BW)
        head_arch(F, uc, w, zs, zt, min(0.36, earl), min(0.36, earr))
        lug_sill(F, uc, w, z0, ext=max(0.04, min(scap, earl - 0.02)), ext2=max(0.04, min(scap, earr - 0.02)))
    else:
        cut(wall, F, rp(uc - w / 2, uc + w / 2, z0, zt), -0.50)
        glazing(F, uc, w, z0, zt, None, cols, mull, rails=((z0 + 0.31 * h, 0.05), (z0 + 0.62 * h, 0.065)),
                bw=MAIN_BW)
        head_flat(F, uc, w, zt, earl, earr)


def bsmt_win(RF, uc, w, wide=False, z0=B_SILL, zs=B_SPRING, zc=B_CROWN):
    """Segmental-arched basement window cut into the ashlar base, stone sill, trapezoid keystone."""
    prof = seg_prof(uc, w / 2, z0, zs, zc, 12)
    cut('base', RF, prof, -0.40)
    sheet('glass', RF, prof, -0.17)
    sheet('backing', RF, prof, -0.38)
    bw, f0, f1 = 0.06, -0.19, -0.13
    box('frame', RF, uc - w / 2, uc + w / 2, z0, z0 + bw, f0, f1)
    box('frame', RF, uc - w / 2, uc - w / 2 + bw, z0, zs, f0, f1)
    box('frame', RF, uc + w / 2 - bw, uc + w / 2, z0, zs, f0, f1)
    pex('frame', RF, seg_ring(uc, w / 2 - bw, w / 2, zs, zc - bw, zc, 12), f0, f1)
    if wide:
        box('frame', RF, uc - 0.05, uc + 0.05, z0, zc, f0, f1)
    box('frame', RF, uc - w / 2, uc + w / 2, z0 + 0.48 * (zs - z0), z0 + 0.48 * (zs - z0) + 0.05, f0, f1 - 0.005)
    box('stone', RF, uc - w / 2 - 0.08, uc + w / 2 + 0.08, z0 - 0.08, z0, -0.12, 0.05)
    kb, kt = (0.38, 0.62) if wide else (0.31, 0.55)
    pex('stone', RF, [(uc - kb / 2, zc - 0.03), (uc + kb / 2, zc - 0.03), (uc + kt / 2, Z_BASE - 0.02),
                      (uc - kt / 2, Z_BASE - 0.02)], -0.02, 0.03)


def base_panel(RF, uc, w, z0=1.28, z1=2.32):
    """Recessed dark-brick spandrel panel in the ashlar base (dossier 4.1 BASE_BRICK_PANEL)."""
    cut('base', RF, rp(uc - w / 2, uc + w / 2, z0, z1), -0.06)
    box('brick_dark', RF, uc - w / 2, uc + w / 2, z0, z1, -0.075, -0.058)


def base_fill(RF, occ, explicit=(), lo=0.0, hi=None):
    """Explicit panels plus the generic rule in the remaining gaps between basement openings."""
    hi = RF.L if hi is None else hi
    for uc, w in explicit:
        base_panel(RF, uc, w)
    items = sorted([(a, b, 0) for a, b in occ] + [(uc - w / 2, uc + w / 2, 1) for uc, w in explicit])
    prev_end, prev_fl = lo, 0
    for a, b, fl in items + [(hi, hi, 0)]:
        gap = a - prev_end
        if not (fl or prev_fl) and gap >= 0.9:
            # 1.93 m standard panel, ~1.35 m on narrower piers (dossier 4.1), 0.14 m margins on the narrowest.
            # re-freeze: margin term 1.14 -> 0.92 so the wider (2.42) basement arches keep the r02 panel widths
            # (research answer 3: do not rescale BASE_BRICK_PANEL)
            base_panel(RF, (a + prev_end) / 2, min(1.93, max(gap - 0.92, min(1.35, gap - 0.28))))
        prev_end, prev_fl = b, fl


def volute(F, u, z, r=0.085, d0=0.03, d1=0.075, n=10):
    pex('stone', F, [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)],
        d0, d1)


def pilaster(F, u0, u1, cs=False, ce=False, z0=F1_SILL, z1=CAP0, cap=True):
    """Giant brick pilaster (+0.09 proud of the brick field) with a carved limestone capital CAP0-CAP1
    (astragal, bell with corner volutes, abacus).  cap=False: plain brick pier up to the architrave.
    cs/ce: convex corner at the face start/end -> projecting layers wrap past the corner line."""
    a = -0.01 if cs else u0
    b = F.L + 0.01 if ce else u1
    box('brick', F, a, b, z0, z1 if cap else ARC0, -0.10, 0.01)
    if not cap:
        return
    zb, zm = CAP0 + 0.07, CAP0 + 0.40
    box('stone', F, -0.02 if cs else u0 - 0.01, F.L + 0.02 if ce else u1 + 0.01, CAP0, zb, -0.10, 0.03)
    box('stone', F, -0.04 if cs else u0 - 0.02, F.L + 0.04 if ce else u1 + 0.02, zb, zm, -0.10, 0.04)
    box('stone', F, -0.08 if cs else u0 - 0.06, F.L + 0.08 if ce else u1 + 0.06, zm, CAP1, -0.10, 0.08)
    if u1 - u0 > 0.45:
        for u in ((u0 + 0.12) if not cs else None, (u1 - 0.12) if not ce else None):
            if u is not None:
                volute(F, u, zm - 0.12, r=0.105)


# ----------------------------------------------------------------------------------------------
# Facade layout table (dossier 4.2-4.6 + modeler photo measurements, change_log.md) and face builder
# ----------------------------------------------------------------------------------------------
# r02: pair 2.59 -> 2.75 (S07 pixel scale); re-freeze: npair 1.60 -> 1.72, single 1.28 -> 1.38 (research answer 3)
WIDTH = {'pair': 2.75, 'npair': 1.72, 'single': 1.38}
CORNER_W = 1.45


def ears(F, spans, pils, i, default):
    """Free width beside opening i for head ears: nearest pilaster / face end (-0.05) or half the gap to the
    neighbouring opening (-0.03), capped at the default."""
    a, b = spans[i]
    left, right = a - 0.05, F.L - b - 0.05
    for p0, p1 in pils:
        if p1 <= a + 1e-6:
            left = min(left, a - p1 - 0.05)
        elif p0 >= b - 1e-6:
            right = min(right, p0 - b - 0.05)
    for j, (c, d) in enumerate(spans):
        if j == i:
            continue
        if d <= a + 1e-6:
            left = min(left, (a - d) / 2 - 0.03)
        elif c >= b - 1e-6:
            right = min(right, (c - b) / 2 - 0.03)
    return max(0.06, min(default, left)), max(0.06, min(default, right))


def facade_specs():
    """Positions are world x (ax 'x') or world y (ax 'y') along the face, or ('u', value) along the run."""
    S = []

    def spec(pi, ax, **kw):
        F = pface(pi)
        if ax == 'x':
            def cv(v, F=F):
                return v[1] if isinstance(v, tuple) else F.ux(v)
        else:
            def cv(v, F=F):
                return v[1] if isinstance(v, tuple) else F.uy(v)
        d = dict(pi=pi, F=F, cv=cv)
        d.update(kw)
        S.append(d)

    P, N, W1, NN = 'pair', 'npair', 'single', 'nn'
    # E00 west: SW corner | W5 W4 W3 singles evenly in one brick panel (S10 pb 2862) | pil y3.0 | W2 | pil y9.2 | W1
    F0 = pface(0)
    a0, b0 = CORNER_W, F0.uy(3.00) - 0.5
    singles = [('u', a0 + (b0 - a0) * (k + 0.5) / 3.0) for k in range(3)]
    spec(0, 'y', corner=(True, True), pils=[(3.00, 1.0), (9.20, 1.0)],
         wins=[(u, W1) for u in singles] + [(12.30, P)],
         bs=[(u, 'n') for u in singles] + [(12.30, 'w')], occ=[(6.03, 0.975)], blk=[(6.03, 1.62)])
    n1 = (-30.15, -24.88, -19.61)
    spec(1, 'x', corner=(True, True), pils=[(-27.515, 1.0), (-22.245, 1.0)],
         wins=[(x, P) for x in n1], bs=[(x, 'w') for x in n1])
    spec(2, 'y', rpils=[(0.0, pface(2).L - 0.12, True, False)], fill=False)
    # E03 / E07 hyphen bays: research answer 3 (S03 refit) windows -14.21/-9.71 and 5.58/9.98, pilasters 1.00
    spec(3, 'x', pils=[(-11.96, 1.00)], wins=[(-14.21, P), (-9.71, P)], bs=[(-14.21, 'w'), (-9.71, 'w')])
    spec(4, 'y', rpils=[(0.04, pface(4).L, False, True)], fill=False)
    # E05 (research answer 2, S03/S09): plain brick corner piers under the console pendants (c+-4.55..5.60),
    # giant pilasters c+-(3.00..4.15) with capitals; the continuous frame c+-2.95 is built by north_centre()
    L5 = pface(5).L
    spec(5, 'x', rpils=[(0.0, NC_C - 4.55, True, False, False), (NC_C - 4.15, NC_C - 3.00, False, False),
                        (NC_C + 3.00, NC_C + 4.15, False, False), (NC_C + 4.55, L5, False, True, False)],
         panels=[(('u', 1.02), 1.60), (('u', 10.60), 1.60)], occ=[(('u', 5.81), 3.76)])
    spec(6, 'y', rpils=[(0.0, pface(6).L - 0.06, True, False)], fill=False)
    spec(7, 'x', pils=[(7.78, 1.00)], wins=[(5.58, P), (9.98, P)], bs=[(5.58, 'w'), (9.98, 'w')])
    spec(8, 'y', rpils=[(0.12, pface(8).L, False, True)], fill=False)
    n9 = (15.25, 20.50, 25.75)
    spec(9, 'x', corner=(True, True), pils=[(17.875, 1.0), (23.125, 1.0)],
         wins=[(x, P) for x in n9], bs=[(x, 'w') for x in n9])
    # E10 (research answer 3, S07 walk-axis fit): E1 9.70 / E3 -0.98, portal pilasters + base panels 7.00 / 1.73,
    # explicit narrow basement arches 8.91, 10.74 (E1) and -0.18, -2.01 (E3).  The E3/E4 pilaster stays centred
    # between its windows (-2.83 -> -2.905) until research request 4 answers what it is.
    e10 = (9.70, -0.98, -4.83, -8.82, -13.5, -18.0, -22.5)
    spec(10, 'y', corner=(True, True),
         pils=[(7.00, 1.0), (1.73, 1.0), (-2.905, 0.7), (-6.82, 0.7), (-11.195, 1.45), (-15.75, 1.0), (-20.25, 1.0)],
         wins=[(y, P) for y in e10],
         bs=[(y, 'n') for y in (8.91, 10.74, -0.18, -2.01)] + [(y, NN) for y in e10[2:]],
         panels=[(12.6, 1.93), (7.00, 1.93), (1.73, 1.93)], occ=[(4.37, 1.47)], blk=[(4.37, 1.62)], f2sill=0.72)
    spec(11, 'x', corner=(True, True), pils=[(22.15, 1.0), (16.65, 1.0)],
         wins=[(x, P) for x in (24.9, 19.4, 13.9)], bs=[(19.4, 'w'), (13.9, 'w')], occ=[(25.35, 0.85)])
    e12 = (-21.8, -17.0, -12.2, -7.4)
    spec(12, 'y', corner=(True, False), wins=[(y, P) for y in e12], bs=[(y, NN) for y in e12])
    e13 = (8.6, 5.0, 1.4)
    spec(13, 'x', wins=[(x, N) for x in e13], bs=[(x, 'n') for x in e13])
    L14 = pface(14).L
    spec(14, 'x', w1=[(('u', L14 / 2), W1)], f1z=(4.40, F1_HEAD), w2=[(('u', L14 / 2), N)], fill=False)
    e17 = (-7.3, -10.8, -14.3)
    spec(15, 'x', wins=[(x, N) for x in e17], bs=[(x, 'n') for x in e17])
    spec(16, 'y', corner=(False, True), wins=[(-6.5, W1)], bs=[(-6.5, 'n')])
    spec(17, 'x', corner=(True, True), wins=[(x, W1) for x in (-20.0, -23.7, -27.3, -31.0)],
         f1z=(3.55, F1_HEAD), fill=False)
    return S


def build_face(s):
    F, cv = s['F'], s['cv']
    pils = []
    cs0, ce0 = s.get('corner', (False, False))
    if cs0:
        pils.append((0.0, CORNER_W, True, False))
    if ce0:
        pils.append((F.L - CORNER_W, F.L, False, True))
    for c, w in s.get('pils', []):
        u = cv(c)
        pils.append((u - w / 2, u + w / 2, False, False))
    pils += list(s.get('rpils', []))
    for p in pils:
        pilaster(F, p[0], p[1], p[2], p[3], cap=p[4] if len(p) > 4 else True)
    pr = [(p[0], p[1]) for p in pils]
    blk = [(cv(c) - hw, cv(c) + hw) for c, hw in s.get('blk', [])]
    for floor in (1, 2):
        lst = list(s.get('wins', [])) + list(s.get('w%d' % floor, []))
        wins = sorted((cv(c), WIDTH[k], k) for c, k in lst)
        spans = [(u - w / 2, u + w / 2) for u, w, _ in wins] + blk
        z0, zt = s.get('f%dz' % floor, (F1_SILL, F1_HEAD) if floor == 1 else (F2_SILL, F2_HEAD))
        for i, (u, w, k) in enumerate(wins):
            el, er = ears(F, spans, pr, i, 0.72 if floor == 1 else 0.80)
            window(F, u, w, k, z0, zt, floor, el, er, scap=s.get('f2sill', 0.25))
            box('stone', F, u - w / 2, u + w / 2, z0 - 0.03, z0 + 0.02, -0.31, -0.07)
    occ = []
    for c, code in s.get('bs', []):
        u = cv(c)
        if code == 'nn':
            items = [(u - 0.89, 0.95, False), (u + 0.89, 0.95, False)]
        elif code == 'w':
            items = [(u, 2.42, True)]          # re-freeze: 2.20 -> 2.42 (research answer 3)
        else:
            items = [(u, 0.95, False)]
        for uc, w, wide in items:
            bsmt_win(F, uc, w, wide)
            occ.append((uc - w / 2 - 0.08, uc + w / 2 + 0.08))
    occ += [(cv(c) - hw, cv(c) + hw) for c, hw in s.get('occ', [])]
    if s.get('fill', True):
        base_fill(F, occ, [(cv(c), w) for c, w in s.get('panels', [])])


# ----------------------------------------------------------------------------------------------
# Special openings: doors, AGAD3 storefront, stair windows, north portal, terrace and porch
# ----------------------------------------------------------------------------------------------
def door_unit(F, uc, w, z0, zt, transom=None, dd=-0.25, leaves=2, fw=0.08, dback=-0.47):
    """Dark-bronze frame, glazed leaves (stiles, rails, aluminium push bars), optional glazed transom."""
    u0, u1 = uc - w / 2, uc + w / 2
    sheet('glass', F, rp(u0, u1, z0, zt), dd - 0.01)
    sheet('backing', F, rp(u0, u1, z0, zt), dback)
    f0, f1 = dd - 0.035, dd + 0.035
    box('door', F, u0, u0 + fw, z0, zt, f0, f1)
    box('door', F, u1 - fw, u1, z0, zt, f0, f1)
    box('door', F, u0, u1, zt - fw, zt, f0, f1)
    top = zt - fw
    if transom is not None:
        box('door', F, u0, u1, transom - fw / 2, transom + fw / 2, f0, f1)
        top = transom - fw / 2
    lw = (w - 2 * fw) / leaves
    g0, g1 = f0 + 0.01, f1 - 0.01
    for k in range(leaves):
        a = u0 + fw + k * lw
        b = a + lw
        box('door', F, a, a + 0.09, z0, top, g0, g1)
        box('door', F, b - 0.09, b, z0, top, g0, g1)
        box('door', F, a, b, z0, z0 + 0.24, g0, g1)
        box('door', F, a, b, top - 0.09, top, g0, g1)
        box('rail', F, a + 0.14, b - 0.14, z0 + 0.98, z0 + 1.03, f1, f1 + 0.05)


def storefront(F, c, z0=0.05, zt=4.44, dd=-0.25):
    """AGAD3 stacked-glass storefront (S07, research update 8800dc3b): sidelight-door-sidelight, 3 transom rows.
    re-freeze (research answer 3): head 4.22 -> 4.44, transom bars at 2.13 / 2.90 / 3.67."""
    hw = 1.14
    sheet('glass', F, rp(c - hw, c + hw, z0, zt), dd - 0.01)
    sheet('backing', F, rp(c - hw, c + hw, z0, zt), -0.47)
    f0, f1 = dd - 0.04, dd + 0.04
    for a, b in ((-1.14, -1.06), (-0.515, -0.435), (0.435, 0.515), (1.06, 1.14)):
        box('door', F, c + a, c + b, z0, zt, f0, f1)
    for zc, h in ((z0 + 0.04, 0.08), (2.13, 0.08), (2.90, 0.07), (3.67, 0.07), (zt - 0.04, 0.08)):
        box('door', F, c - hw, c + hw, zc - h / 2, zc + h / 2, f0, f1)
    box('door', F, c - 0.435, c + 0.435, z0, z0 + 0.25, f0 + 0.01, f1 - 0.01)
    box('rail', F, c - 0.30, c + 0.30, 1.00, 1.05, f1, f1 + 0.05)
    for s in (-1, 1):
        a, b = sorted((c + s * 0.515, c + s * 1.06))
        box('door', F, a, b, z0, z0 + 0.32, f0 + 0.01, f1 - 0.01)


def stair_window(F, c, z0, w=2.20):
    """Stair-hall window (E2/W2): 2 x 7 lights under a segmental head (crown STAIR_HEAD, keystone to the
    architrave), crossette sill surround (S07/S08, research answer 2)."""
    zt = STAIR_HEAD
    zs = zt - 0.085 * w
    cut('brick', F, opening_prof(c, w, z0, zs, zt), -0.50)
    hs = zs - z0
    rails = [(z0 + f * hs, h) for f, h in ((0.163, .05), (0.326, .05), (0.489, .10), (0.617, .05), (0.744, .05),
                                            (0.872, .065))]
    glazing(F, c, w, z0, zs, zt, 2, 0.14, rails=rails)
    head_arch(F, c, w, zs, zt, 0.36, 0.36)
    box('stone', F, c - 1.50, c + 1.50, z0 - 0.12, z0, -0.10, 0.06)
    for s in (-1, 1):
        a, b = sorted((c + s * 1.32, c + s * 1.62))
        box('stone', F, a, b, z0 - 0.33, z0 + 0.77, -0.10, -0.03)
        a, b = sorted((c + s * 1.10, c + s * 1.62))
        box('stone', F, a, b, z0 + 0.43, z0 + 0.77, -0.10, -0.03)
    box('stone', F, c - w / 2, c + w / 2, z0 - 0.03, z0 + 0.02, -0.31, -0.07)


def east_portal():
    """E10 bay E2 (y=4.37): storefront in a limestone surround + keystone, stair window above."""
    F = pface(10)
    c = F.uy(4.37)
    for wall in ('base', 'brick'):
        cut(wall, F, rp(c - 1.16, c + 1.16, 0.05, 4.46), -0.50)
    storefront(F, c)
    for s in (-1, 1):
        a, b = sorted((c + s * 1.14, c + s * 1.47))
        box('stone', F, a, b, 0.0, 4.44, -0.30, 0.04)
    # research answer 3 (S07 walk-axis fit): jambs 0.33 to 4.44, lintel 4.44-4.83, keystone 0.50 wide,
    # body 4.47-5.10 + cap 5.10-5.16 (was lintel 4.22-4.59, keystone to 4.90)
    box('stone', F, c - 1.47, c + 1.47, 4.44, 4.83, -0.30, 0.05)
    box('stone', F, c - 0.25, c + 0.25, 4.47, 5.10, -0.10, 0.09)
    for du in (-0.13, 0.0, 0.13):
        box('stone', F, c + du - 0.035, c + du + 0.035, 4.54, 5.06, 0.09, 0.115)
    box('stone', F, c - 0.31, c + 0.31, 5.10, 5.16, -0.10, 0.12)
    stair_window(F, c, 6.26)                  # sill 5.94 -> 6.26 (research answer 3); crown stays STAIR_HEAD


def west_entrance():
    """E00 bay W2 (y=6.03): stair-hall door in a limestone surround + stair window (dossier 4.4)."""
    F = pface(0)
    c = F.uy(6.03)
    for wall in ('base', 'brick'):
        cut(wall, F, rp(c - 0.69, c + 0.69, 0.05, 3.47), -0.50)
    door_unit(F, c, 1.35, 0.05, 3.45, transom=2.55, leaves=2)
    for s in (-1, 1):
        a, b = sorted((c + s * 0.675, c + s * 0.975))
        box('stone', F, a, b, 0.0, 3.45, -0.30, 0.04)
    box('stone', F, c - 0.975, c + 0.975, 3.45, 3.85, -0.30, 0.05)
    box('stone', F, c - 0.20, c + 0.20, 3.47, 4.05, -0.10, 0.08)
    stair_window(F, c, 5.85)


def se_door():
    """E11 eastern bay (x=25.35): secondary exit door in a limestone surround (S01 walk, S11 OSM node)."""
    F = pface(11)
    c = F.ux(25.35)
    cut('base', F, rp(c - 0.575, c + 0.575, 0.05, 2.60), -0.50)
    door_unit(F, c, 1.15, 0.05, 2.60, None, -0.25, 1)
    for s in (-1, 1):
        a, b = sorted((c + s * 0.575, c + s * 0.825))
        box('stone', F, a, b, 0.0, 2.60, -0.25, 0.05)
    box('stone', F, c - 0.85, c + 0.85, 2.60, 3.02, -0.25, 0.06)


# ----------------------------------------------------------------------------------------------
# North centre (E05 bay N6), photo composition: S03 / S04 / S05 / S09 + archival hires_pb_120
# (crops in audit/.../second_pass/r01/evidence).  Heights and widths confirmed by research answer 2
# (52e50fce; S03 21.18 px/m, S09 42.38 px/m) at true vertical scale with the 12.48 architrave datum.
# ----------------------------------------------------------------------------------------------
NC_C = 5.807
NC_LAND = 1.67          # 7-riser landing (research answer 2)


def inscription(F, text, uc, zc, h, wmax, d0, d1, key='incise'):
    """Blender built-in font text converted to a mesh in the facade plane: cap height h, width <= wmax.
    Text x runs against +u: u grows to the viewer's left on an outward-facing wall, so this reads correctly."""
    cu = bpy.data.curves.new('AGAD_tmp_text', 'FONT')
    cu.body = text
    cu.align_x = 'CENTER'
    cu.resolution_u = 3
    cu.extrude = 0.5
    ob = bpy.data.objects.new('AGAD_tmp_text', cu)
    bpy.context.scene.collection.objects.link(ob)
    try:
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    finally:
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(cu)
        for f in [f for f in bpy.data.fonts if f.users == 0]:
            bpy.data.fonts.remove(f)
    if len(me.vertices) == 0:
        bpy.data.meshes.remove(me)
        print('AGAD WARNING: inscription produced no geometry:', text)
        return False
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    k = h / max(1e-6, max(ys) - min(ys))
    kx = min(k, wmax / max(1e-6, max(xs) - min(xs)))
    xm, ym = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        x, y, z = v.co
        v.co = F.p(uc - (x - xm) * kx, d0 + (z + 0.5) * (d1 - d0), zc + (y - ym) * k)
    bmk(key).from_mesh(me)
    bpy.data.meshes.remove(me)
    return True


def north_centre():
    """E05 bay N6 (research answer 2): one continuous limestone frame (outer c+-2.95, panelled 0.65 m jambs) from
    the landing to a segmental arch whose keystone touches the architrave.  Inside it: sidelight | Tuscan column |
    double door with 4-light transom | column | sidelight, an impost entablature 4.98-5.71, a segmental archivolt
    to 6.63 over the tympanum (ERECTED / A.D. 1908. and a carved cartouche), a brick spandrel, a sill band on two
    corbels under the mullions and the 4.60 x 4.30 m window (3 lights x 4 rows + dark arch head).  7-riser stair
    to the 1.67 landing with stepped cheek blocks (rear block higher) and three aluminium rails; console pendants
    with paired scroll brackets on the plain corner piers (S03, S04, S05, S09, hires_pb_120)."""
    F = pface(5)
    c, L = NC_C, NC_LAND
    DT, TR, SB = 4.98, 3.80, 3.30                      # door top, transom bar, sidelight glass bottom
    LT, IT, SP = 5.23, 5.59, 5.71                      # lintel top, impost-block top, archivolt springing
    HCI, HCO = 6.33, 6.63                              # archivolt inner / outer crown
    SL0, SL1 = 7.20, 7.65                              # window sill band
    WSI, WCI = 11.37, 11.95                            # window springing / inner crown (frame inner arc)
    WSO, WCO = 11.56, 12.35                            # frame outer arc springing / crown
    FI, FO = 2.30, 2.95                                # frame inner / outer half-width
    FD0, FD1 = -0.32, 0.16                             # frame depth (the back fills the opening reveals)
    MU = FI / 3.0                                      # mullions of the three equal lights (c+-0.767)

    def sym(key, p, q, z0, z1, d0, d1):
        for s in (-1, 1):
            a, b = sorted((c + s * p, c + s * q))
            box(key, F, a, b, z0, z1, d0, d1)

    # openings: door (base + brick), sidelights, window
    for wall in ('base', 'brick'):
        cut(wall, F, rp(c - 1.235, c + 1.235, L - 0.05, DT), -0.50)
    for s in (-1, 1):
        a, b = sorted((c + s * 1.80, c + s * FI))
        cut('brick', F, rp(a, b, SB, DT), -0.50)
    cut('brick', F, opening_prof(c, 2 * FI, SL1, WSI, WCI), -0.50)

    # frame: jambs with a long recessed panel (S09), water table returned round them, arched head, keystone
    sym('stone', FI - 0.01, FO, 0.0, WSI, FD0, 0.12)
    sym('stone', FI - 0.01, FI + 0.10, 0.0, WSI, 0.12, FD1)
    sym('stone', FO - 0.10, FO, 0.0, WSI, 0.12, FD1)
    sym('stone', FI + 0.10, FO - 0.10, 0.0, F1_SILL, 0.12, FD1)
    sym('stone', FI + 0.10, FO - 0.10, 6.92, WSI, 0.12, FD1)
    sym('stone', FI - 0.01, FO + 0.06, Z_BASE, 2.86, FD0, FD1 + 0.08)
    sym('stone', FI - 0.01, FO + 0.04, 2.86, 3.02, FD0, FD1 + 0.04)
    head = ([(c + FO, WSI)] + seg_pts(c, FO, WSO, WCO, 18) + [(c - FO, WSI)]
            + list(reversed(seg_pts(c, FI - 0.01, WSI, WCI - 0.01, 18))))
    pex('stone', F, head, FD0, FD1)
    pex('stone', F, [(c - 0.20, WCI - 0.08), (c + 0.20, WCI - 0.08), (c + 0.25, ARC0), (c - 0.25, ARC0)],
        FD0, FD1 + 0.06)

    # portal: stone piers behind the columns, dado panels under the sidelights, sidelights, door + 4-light transom
    sym('stone', 1.225, 1.81, L, DT, -0.40, 0.03)
    sym('stone', 1.80, FI - 0.005, L, SB + 0.01, -0.32, 0.03)
    for s in (-1, 1):
        a, b = sorted((c + s * 1.80, c + s * FI))
        for u0, u1, z0, z1 in ((a, a + 0.08, L, SB), (b - 0.08, b, L, SB), (a, b, L, L + 0.10), (a, b, SB - 0.10, SB)):
            box('stone', F, u0, u1, z0, z1, 0.03, 0.05)       # dado: raised border round a recessed field
        sheet('glass', F, rp(a, b, SB, DT), -0.20)
        sheet('backing', F, rp(a, b, SB, DT), -0.46)
        box('door', F, a, a + 0.06, SB, DT, -0.23, -0.17)
        box('door', F, b - 0.06, b, SB, DT, -0.23, -0.17)
        box('door', F, a, b, SB, SB + 0.06, -0.23, -0.17)
        box('door', F, a, b, DT - 0.06, DT, -0.23, -0.17)
    door_unit(F, c, 2.47, L, DT, transom=TR, dd=-0.30, leaves=2)
    for du in (-0.578, 0.578):
        box('door', F, c + du - 0.03, c + du + 0.03, L + 0.24, DT - 0.08, -0.325, -0.275)
    box('door', F, c - 0.03, c + 0.03, TR, DT - 0.08, -0.325, -0.275)

    # Tuscan columns on 0.36 m plinths (c+-1.53), capitals, impost blocks + cornice, lintel, tympanum, archivolt
    dc = 0.12
    for s in (-1, 1):
        u = c + s * 1.53
        x, y, _ = F.p(u, dc, 0.0)
        box('stone', F, u - 0.26, u + 0.26, L, L + 0.36, dc - 0.26, dc + 0.26)
        cyl('stone', x, y, 0.26, L + 0.36, L + 0.42, 24)
        cyl('stone', x, y, 0.24, L + 0.42, L + 0.46, 24)
        cyl('stone', x, y, 0.22, L + 0.46, DT - 0.27, 24)
        cyl('stone', x, y, 0.24, DT - 0.27, DT - 0.21, 24)
        cyl('stone', x, y, 0.27, DT - 0.21, DT - 0.09, 24)
        box('stone', F, u - 0.29, u + 0.29, DT - 0.09, DT, dc - 0.29, dc + 0.29)
        box('stone', F, u - 0.35, u + 0.35, DT, IT, -0.10, 0.40)
        box('stone', F, u - 0.41, u + 0.41, IT, SP, -0.10, 0.46)
    sym('stone', 1.88, FI - 0.005, DT - 0.01, IT, -0.32, 0.08)
    box('stone', F, c - FI + 0.005, c + FI - 0.005, IT, SP, -0.10, 0.16)
    box('stone', F, c - 1.18, c + 1.18, DT - 0.01, LT, -0.40, 0.12)
    pex('stone', F, seg_prof(c, 1.45, LT, SP, HCI, 16), -0.12, 0.04)
    pex('stone', F, seg_ring(c, 1.45, 1.80, SP, HCI, HCO, 18), -0.10, 0.24)
    inscription(F, 'ERECTED', c, 5.87, 0.30, 1.60, 0.030, 0.052)
    inscription(F, 'A.D. 1908.', c, 5.56, 0.23, 1.32, 0.030, 0.052)
    zo = 6.18
    pex('stone', F, [(c + 0.40 * math.cos(math.pi * k / 10), zo + 0.15 * math.sin(math.pi * k / 10))
                     for k in range(20)], 0.04, 0.09)
    for s in (-1, 1):
        volute(F, c + s * 0.52, zo - 0.04, r=0.09, d0=0.04, d1=0.08)

    # brick spandrel 6.63-7.20 (wall left uncut), sill band 7.20-7.65 on two corbels under the mullions,
    # 4.60 x 4.30 m window: 3 lights x 4 rows + dark arch head
    box('stone', F, c - FI + 0.005, c + FI - 0.005, SL0, SL1 - 0.14, -0.32, 0.08)
    box('stone', F, c - FI + 0.005, c + FI - 0.005, SL1 - 0.14, SL1 + 0.01, -0.32, 0.14)
    for s in (-1, 1):
        u = c + s * MU
        box('stone', F, u - 0.12, u + 0.12, SL0 - 0.26, SL0, -0.10, 0.06)
        box('stone', F, u - 0.12, u + 0.12, SL0 - 0.13, SL0, 0.06, 0.11)
    rows = [(SL1 + (WSI - SL1) * k / 4.0, 0.05) for k in (1, 2, 3)] + [(WSI, 0.09)]
    glazing(F, c, 2 * FI, SL1, WSI, WCI, 3, 0.16, rails=rows, blinds=False)
    pex('frame', F, seg_pts(c, FI - 0.06, WSI + 0.045, WCI - 0.06, 18), -0.265, -0.250)

    # 7-riser stair to the 1.67 landing (d <= 2.20: manifest Y bound), stepped cheek blocks, 3 rails
    n, front, back = 7, 2.20, 0.80
    h = L / n
    t = (front - back) / (n - 1)
    prof = [(-0.40, 0.0), (front, 0.0)]
    for k in range(n):
        d = front - t * k
        prof.append((d, h * (k + 1)))
        if k < n - 1:
            prof.append((d - t, h * (k + 1)))
    prof.append((-0.40, L))
    K.bm_profile_extrude(bmk('stone'), F.a, F.n, F.t, prof, c - 2.65, c + 2.65)
    # cheek walls (S04/S09, research answer 2): rear block to 0.25 above the landing, lower front block to 1.45;
    # the caps keep Y max inside the manifest bound
    sym('stone', 2.65, 3.60, 0.0, L + 0.17, FD1, 1.25)
    sym('stone', 2.61, 3.64, L + 0.17, L + 0.25, FD1, 1.29)
    sym('stone', 2.65, 3.60, 0.0, 1.37, 1.25, front - 0.04)
    sym('stone', 2.62, 3.63, 1.37, 1.45, 1.21, front - 0.01)

    def rz(d):
        return h + (front - d) * (L - h) / (front - back) + 0.90

    def tread(d):
        return min(L, h * (1 + int((front - d) / t)))
    for du in (-2.45, 0.0, 2.45):
        u = c + du
        beam('rail', F.p(u, front - 0.10, rz(front - 0.10)), F.p(u, back, rz(back)), 0.05)
        beam('rail', F.p(u, back, rz(back)), F.p(u, back - 0.30, rz(back)), 0.05)
        for dp in (front - 0.10, 1.55, back + 0.02):
            beam('rail', F.p(u, dp, tread(dp)), F.p(u, dp, rz(dp) + 0.02), 0.045)

    # corner console pendants (S03/S09, research answer 2): a 4-block stepped drop 11.05-12.48 on each plain
    # corner pier (c+-4.55..5.60) under a pair of scroll consoles spanning the architrave and frieze
    cons = [(0.06, ARC0 + 0.04), (0.17, ARC0 + 0.04), (0.19, ARC0 + 0.40), (0.22, 13.25), (0.29, 13.58),
            (0.30, MOD0), (0.06, MOD0)]
    for s in (-1, 1):
        um = c + s * 5.075
        for hw, z0, z1, dd in ((0.525, 12.13, ARC0, 0.10), (0.42, 11.78, 12.13, 0.085),
                               (0.31, 11.43, 11.78, 0.07), (0.20, 11.05, 11.43, 0.055)):
            box('stone', F, um - hw, um + hw, z0, z1, -0.10, dd)
        box('stone', F, um - 0.525, um + 0.525, ARC0, MOD0, -0.10, 0.08)
        for du in (-0.26, 0.26):
            u = um + du
            K.bm_profile_extrude(bmk('stone'), F.a, F.n, F.t, cons, u - 0.15, u + 0.15)
            volute(F, u, ARC0 + 0.17, r=0.09, d0=0.15, d1=0.21)
            volute(F, u, 13.55, r=0.11, d0=0.25, d1=0.32)


def terrace():
    """West-wing 1908 one-storey terrace (E20-E22): ashlar walls, dark membrane deck at 3.43, 0.45 m limestone
    coping to 3.54, centre door (x=-25.64) and two windows on E21 (dossier 4.5, S01/S02/S12)."""
    T = [(RING[20][0], RING[20][1] + 0.30), RING[21], RING[22], (RING[23][0], RING[23][1] + 0.30)]
    prism('ashlar', T, Z_BASE, 3.40)                 # starts on the shell top (no coplanar overlap)
    F20, F21, F22 = ring_face(20), ring_face(21), ring_face(22)
    box('stone', F21, -0.04, F21.L + 0.04, 3.40, 3.54, -0.41, 0.04)
    box('stone', F20, -0.10, F20.L - 0.41, 3.40, 3.54, -0.41, 0.04)
    box('stone', F22, 0.41, F22.L + 0.10, 3.40, 3.54, -0.41, 0.04)
    Tn = [(RING[20][0], RING[20][1] + 0.70), RING[21], RING[22], (RING[23][0], RING[23][1] + 0.70)]
    prism('membrane', off_cw(Tn, -0.40), 3.36, 3.43)
    c = 7.14
    cut('base', F21, rp(c - 0.70, c + 0.70, 0.05, 2.55), -0.50)
    door_unit(F21, c, 1.40, 0.05, 2.55, None, -0.25, 2)
    for u in (11.70, 2.60):
        cut('base', F21, rp(u - 0.64, u + 0.64, 0.80, 2.40), -0.50)
        glazing(F21, u, 1.28, 0.80, 2.40, None, 1, 0.0, rails=((1.62, 0.05),), blinds=False)
        box('stone', F21, u - 0.74, u + 0.74, 0.70, 0.80, -0.30, 0.06)


def porch():
    """South courtyard 1-storey porch (E14-E16): stone walls to 3.05, south double doors, low hipped
    standing-seam roof 3.00-3.55 (dossier 4.5, S01/S02)."""
    Pp = [(RING[14][0], RING[14][1] + 0.30), RING[15], RING[16], (RING[17][0], RING[17][1] + 0.30)]
    prism('stone', Pp, Z_BASE, 3.05)                 # starts on the shell top (no coplanar overlap)
    F15 = ring_face(15)
    c = F15.L / 2
    cut('base', F15, rp(c - 0.90, c + 0.90, 0.05, 2.55), -0.50)
    door_unit(F15, c, 1.80, 0.05, 2.55, None, -0.25, 2)
    R = [to_rot(*p) for p in Pp]
    xs = [p[0] for p in R]
    ys = [p[1] for p in R]
    hip_bm(bmk('roof_porch'), min(xs) - 0.15, max(xs) + 0.15, min(ys) - 0.15, max(ys) + 0.15, 3.00, 0.503)


# ----------------------------------------------------------------------------------------------
# Continuous bands, modillion cornice and the north pavilion pediment
# ----------------------------------------------------------------------------------------------
def ring_band(key, z0, z1, di, do, gaps=None, P=None):
    """Mitred band around polygon P (default P2) between offsets di..do, split at gaps {edge: [(u0, u1)]}."""
    P = P2 if P is None else P
    gaps = gaps or {}
    Pi, Po = off_cw(P, di), off_cw(P, do)
    n = len(P)
    for i in range(n):
        F = Face(P[i], P[(i + 1) % n])
        cuts = sorted(gaps.get(i, []))
        starts = [(Pi[i], Po[i])] + [(F.p(g1, di, 0)[:2], F.p(g1, do, 0)[:2]) for g0, g1 in cuts]
        ends = [(F.p(g0, di, 0)[:2], F.p(g0, do, 0)[:2]) for g0, g1 in cuts] + [(Pi[(i + 1) % n], Po[(i + 1) % n])]
        for (si, so), (ei, eo) in zip(starts, ends):
            K.bm_prism(bmk(key), [tuple(si), tuple(so), tuple(eo), tuple(ei)], z0, z1)


def bands():
    g_wt = {10: [(pface(10).uy(4.37) - 1.50, pface(10).uy(4.37) + 1.50)],
            0: [(pface(0).uy(6.03) - 1.0, pface(0).uy(6.03) + 1.0)],
            11: [(pface(11).ux(25.35) - 0.85, pface(11).ux(25.35) + 0.85)],
            5: [(5.807 - 2.90, 5.807 + 2.90)]}           # dies into the north frame jambs (outer c+-2.95)
    g_sc = {k: v for k, v in g_wt.items() if k != 11}
    # research answer 2 datum: water table 2.70-3.02, first-floor sill course to 3.36, architrave 12.48-12.90,
    # bed moulding + modillions 13.78-14.08, corona + cyma 14.08-14.66
    ring_band('stone', Z_BASE, 2.86, -0.10, 0.06, g_wt)         # water table drip
    ring_band('stone', 2.86, 3.02, -0.10, 0.025, g_wt)          # water table wash
    ring_band('stone', 3.02, F1_SILL, -0.12, 0.035, g_sc)       # first-floor sill course
    ring_band('stone', ARC0, ARC1, -0.12, 0.04)                 # architrave
    ring_band('stone', ARC1 - 0.08, ARC1, -0.12, 0.07)          # architrave lip
    ring_band('cornice', COR0, MOD0, -0.20, -0.05)              # bed moulding
    ring_band('cornice', MOD0, MOD1, -0.20, 0.0)                # modillion band
    ring_band('cornice', MOD1, 14.40, -0.78, 0.29)              # corona
    ring_band('cornice', 14.40, EAVE, -0.78, 0.31)              # crown (cyma)
    for i in range(len(P2)):
        F = pface(i)
        if F.L < 0.9:
            continue
        # modillions 0.30 W x 0.24 H at 0.60 centres (S03/S08/S09 crops, r01 evidence; research answer 2)
        m = int((F.L - 0.6) / 0.60) + 1
        u0 = (F.L - (m - 1) * 0.60) / 2
        for k in range(m):
            u = u0 + 0.60 * k
            box('cornice', F, u - 0.15, u + 0.15, MOD0, MOD1, -0.02, 0.26)


def pediment():
    """E05 pavilion pediment (S03/S09): raking corona + bed moulding with raking modillions over a brick
    tympanum, stone lozenge, brick acroterion pedestal with a stone cap at the apex (dossier 4.2).
    r02 re-freeze: corona apex 16.72 -> 17.08 and rake 21.4 -> 24.0 deg (S03 matched-view apex +0.38 m, S09 +0.5 m,
    registration-shifted LiDAR rake fits 16.85-17.19 m / 22.4-23.6 deg; method in change_log r02)."""
    F = pface(5)
    c = 5.81

    def zt(u):
        return 17.08 - 0.445 * abs(u - c)
    for ua, ub in ((0.25, c), (c, 11.37)):
        pex('cornice', F, [(ua, zt(ua) - 0.22), (ub, zt(ub) - 0.22), (ub, zt(ub)), (ua, zt(ua))], -0.30, 0.36)
        pex('cornice', F, [(ua, zt(ua) - 0.40), (ub, zt(ub) - 0.40), (ub, zt(ub) - 0.22), (ua, zt(ua) - 0.22)],
            -0.30, 0.12)
    for s in (-1, 1):
        for k in range(7):                       # stop where the soffit meets the horizontal crown (14.66)
            u = c + s * (0.40 + 0.56 * k)        # 0.60 along the rake, 0.28 wide (photo modillion rhythm)
            a, b = u - 0.14, u + 0.14
            pex('cornice', F, [(a, zt(a) - 0.37), (b, zt(b) - 0.37), (b, zt(b) - 0.21), (a, zt(a) - 0.21)], 0.0, 0.30)
    pex('brick', F, [(0.9, 14.62), (10.72, 14.62), (c, 16.91)], -1.5, -0.08)
    # flat stone lozenge 0.44 x 0.24 about 1.1 m below the apex (S03/S09 crops; was a 0.5 m square at 15.6)
    pex('stone', F, [(c, 15.86), (c + 0.22, 15.98), (c, 16.10), (c - 0.22, 15.98)], -0.10, -0.04)
    # apex pedestal ~1.5 m wide standing ~0.1 m above the corona apex (S03 1.6 m, S09 1.8 m; was 1.35 m)
    box('brick', F, c - 0.75, c + 0.75, 16.70, 17.13, -0.60, 0.25)
    box('stone', F, c - 0.795, c + 0.795, 17.13, 17.22, -0.65, 0.30)
    # low flat-topped brick wing blocks behind the eave ends (research answer 2: u 0-1.3 / 10.3-11.62, ~15.55;
    # the modeler's S03/S09 crops read >= 15.9, so 15.85 is used and the difference is logged)
    wt = 15.85
    for a, b in ((0.0, 1.30), (F.L - 1.30, F.L)):
        box('brick', F, a, b, 14.40, wt - 0.06, -1.60, -0.32)
        box('stone', F, a - 0.03, b + 0.03, wt - 0.06, wt, -1.63, -0.29)


# ----------------------------------------------------------------------------------------------
# Roofs: three equal-pitch (38.1 deg) hipped solids fitted to the LiDAR planes (dossier 3.3) in the rotated
# building frame, unioned with the E05 pediment gable; eaves sit 0.2-0.46 m inside the wall lines and die into
# the cornice crown (inner edge -0.78 m).
# ----------------------------------------------------------------------------------------------
ROOF_ZB = 14.50
ROOFS = [('main', -33.604, 28.504, -3.504, 13.754),
         ('west', -33.634, -16.926, -9.784, 15.404),
         ('east', 11.666, 28.534, -24.504, 15.264)]


def hip_bm(bm, x0, x1, y0, y1, zb, p, skirt=0.0):
    """Closed hipped solid over the rotated-frame rectangle [x0,x1] x [y0,y1], eave zb, pitch p (rise/run).
    skirt > 0 adds vertical sides down to zb - skirt (keeps boolean operands off the coplanar eave plane)."""
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def V(x, y, z):
        return bm.verts.new(rot_back(x, y, z))
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = [V(x, y, zb) for x, y in corners]
    if hx >= hy:
        zr = zb + p * hy
        R = [V(cx - (hx - hy), cy, zr), V(cx + (hx - hy), cy, zr)]
        faces = [(B[0], B[1], R[1], R[0]), (B[1], B[2], R[1]), (B[2], B[3], R[0], R[1]), (B[3], B[0], R[0])]
    else:
        zr = zb + p * hx
        R = [V(cx, cy - (hy - hx), zr), V(cx, cy + (hy - hx), zr)]
        faces = [(B[0], B[1], R[0]), (B[1], B[2], R[1], R[0]), (B[2], B[3], R[1]), (B[3], B[0], R[0], R[1])]
    for f in faces:
        bm.faces.new(f)
    if skirt > 0:
        D = [V(x, y, zb - skirt) for x, y in corners]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((D[i], D[j], B[j], B[i]))
        bm.faces.new((D[3], D[2], D[1], D[0]))
    else:
        bm.faces.new((B[3], B[2], B[1], B[0]))
    return bm


def roof_z(x, y):
    """Height of the unioned hipped roof at local (x, y) (pediment gable ignored)."""
    xr, yr = to_rot(x, y)
    z = ROOF_ZB
    for _, x0, x1, y0, y1 in ROOFS:
        if x0 <= xr <= x1 and y0 <= yr <= y1:
            z = max(z, ROOF_ZB + PITCH * min(xr - x0, x1 - xr, yr - y0, y1 - yr))
    return z


def vents():
    """Rooftop equipment (LiDAR DSM + S08/S10, dossier 3.4): east-wing dark stack to 21.8, white hatch and curb,
    dark cap, small vent pipe.  Local XY centres; boxes aligned to the building axes, seated on the slope."""
    def rbox(key, x, y, sx, sy, h):
        xr, yr = to_rot(x, y)
        P = [rot_back(xr + a * sx / 2, yr + b * sy / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        zs = [roof_z(px, py) for px, py in P]
        prism(key, P, min(zs) - 0.05, max(zs) + h)

    def rcyl(key, x, y, r, h=0.0, top=None):
        zs = [roof_z(x + r * math.cos(a), y + r * math.sin(a)) for a in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi)]
        cyl(key, x, y, r, min(zs) - 0.05, top if top is not None else max(zs) + h, 16)
    rcyl('vent_dark', 18.0, -10.5, 0.375, top=21.8)
    rbox('vent_white', -13.5, 0.5, 0.9, 0.9, 0.35)
    rbox('vent_dark', -7.0, 3.5, 0.5, 0.5, 0.5)
    rbox('vent_white', 18.2, 3.0, 0.6, 0.6, 0.45)
    rcyl('vent_dark', -29.8, 4.2, 0.125, h=0.6)


def roof_union(A):
    _, x0, x1, y0, y1 = ROOFS[0]
    mbm = hip_bm(bmesh.new(), x0, x1, y0, y1, ROOF_ZB, PITCH)
    bmesh.ops.recalc_face_normals(mbm, faces=mbm.faces)
    roof = A.add_mesh('AGAD_Roof', mbm, [MAT['roof']])
    op = bmesh.new()
    for _, a0, a1, b0, b1 in ROOFS[1:]:
        hip_bm(op, a0, a1, b0, b1, ROOF_ZB, PITCH, skirt=0.08)
    F5 = pface(5)
    K.bm_profile_extrude(op, F5.a, F5.t, F5.n, [(0.02, 14.40), (11.60, 14.40), (5.81, 17.03)], -7.0, -0.25)
    apply_bool(roof, op, 'UNION', 'roof')
    K.uv_roof(roof)
    return roof


# ----------------------------------------------------------------------------------------------
# Assembly
# ----------------------------------------------------------------------------------------------
NAMES = {'ashlar': 'AGAD_Terrace_Ashlar', 'stone': 'AGAD_Limestone_Trim', 'cornice': 'AGAD_Cornice',
         'brick': 'AGAD_Brick_Pilasters', 'brick_dark': 'AGAD_Base_Panels', 'frame': 'AGAD_Window_Frames',
         'glass': 'AGAD_Glass', 'blind': 'AGAD_Blinds', 'backing': 'AGAD_Interior_Backing', 'door': 'AGAD_Doors',
         'membrane': 'AGAD_Terrace_Deck', 'rail': 'AGAD_Rails', 'vent_white': 'AGAD_Roof_Vents_White',
         'vent_dark': 'AGAD_Roof_Vents_Dark', 'roof_porch': 'AGAD_Porch_Roof', 'incise': 'AGAD_Inscription'}
MATKEY = {'roof_porch': 'roof'}
UV_WALL_KEYS = ('ashlar', 'stone', 'cornice', 'brick', 'brick_dark')


def summary(A):
    import json
    import numpy as np
    out = {'revision': REV, 'objects': {}}
    lo = np.full(3, 1e9)
    hi = np.full(3, -1e9)
    for o in sorted(A.col.all_objects, key=lambda ob: ob.name):
        if o.type != 'MESH':
            out['objects'][o.name] = {'type': o.type, 'parent': o.parent.name if o.parent else None}
            continue
        n = len(o.data.vertices)
        a = np.empty(n * 3)
        o.data.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)
        lo = np.minimum(lo, a.min(0))
        hi = np.maximum(hi, a.max(0))
        out['objects'][o.name] = {'verts': n, 'faces': len(o.data.polygons),
                                  'materials': [m.name for m in o.data.materials],
                                  'parent': o.parent.name if o.parent else None}
    out['object_count'] = len(out['objects'])
    out['bounds_min'] = [round(float(v), 4) for v in lo]
    out['bounds_max'] = [round(float(v), 4) for v in hi]
    sh = bpy.data.objects.get('AGAD_GIS_outline_primary_shell')
    if sh is not None:
        z0 = [v.co for v in sh.data.vertices if abs(v.co.z) < 1e-5]
        zmin = min(v.co.z for v in sh.data.vertices)
        r2z = max(min(math.hypot(p[0] - v.x, p[1] - v.y) for v in z0) for p in RING) if z0 else None
        z2r = max(min(math.hypot(p[0] - v.x, p[1] - v.y) for p in RING) for v in z0) if z0 else None
        out['footprint'] = {'z0_verts': len(z0), 'ring_verts': len(RING), 'max_ring_to_z0_m': r2z,
                            'max_z0_to_ring_m': z2r, 'shell_min_z': zmin}
    print('AGAD_SUMMARY ' + json.dumps(out, sort_keys=True))
    return out


def finish_inside_wall(obj, inner, material):
    """Use the registered inward wall planes for plaster without coating exterior reveals."""
    segments=[(Vector(a),Vector(b)) for a,b in zip(inner,inner[1:]+inner[:1])]
    obj.data.materials.append(material)
    index=len(obj.data.materials)-1
    for poly in obj.data.polygons:
        if abs(poly.normal.z)>.18:
            continue
        p=Vector(poly.center[:2])
        for a,b in segments:
            v=b-a
            r=(p-a).dot(v)/v.length_squared
            if -.001<=r<=1.001 and (p-a-r*v).length<.006:
                poly.material_index=index
                break


def main(save=True):
    with open(BASE,'rb') as source:
        if hashlib.sha256(source.read()).hexdigest()!=BASE_SHA:
            raise ValueError("AGAD r03 requires the exact baseline R01 asset")
    A = K.Asset(BASE, BID, prefix='AGAD')
    A.path = BLEND
    bpy.context.preferences.filepaths.save_version=0
    pv = bpy.data.collections.get('AGAD_Preview_Only')
    if pv is not None:
        pv.hide_render = True           # kept in the scene layout, excluded from renders
    for sc in bpy.data.scenes:
        sc.render.filepath = '//'       # baseline pointed at another machine's absolute path
        sc.render.engine = 'CYCLES'     # r02: baseline scene was EEVEE (headless EEVEE crashes here; brief 4)
        sc.cycles.device = 'CPU'
    if A.root is None:
        root = bpy.data.objects.new('AssetRoot', None)
        root.empty_display_type = 'PLAIN_AXES'
        A.col.objects.link(root)
        if root.name != 'AssetRoot':
            print('AGAD WARNING: name AssetRoot taken, root is', root.name)
        A.root = root
    build_materials()
    for s in facade_specs():
        build_face(s)
    east_portal()
    west_entrance()
    se_door()
    north_centre()
    terrace()
    porch()
    bands()
    pediment()
    vents()
    # limestone ashlar base on the exact GIS ring (footprint unchanged) and the brick block, with all cutters
    bm = K.bm_prism(bmesh.new(), RING, 0.0, Z_BASE)
    shell = A.add_mesh('AGAD_GIS_outline_primary_shell', bm, [MAT['ashlar']])
    apply_bool(shell, CUT['base'], 'DIFFERENCE', 'base')
    inside = K.bm_prism(bmesh.new(), off_cw(RING,-.41), .019, Z_BASE+.11)
    apply_bool(shell, inside, 'DIFFERENCE', 'basement interior volume')
    K.uv_walls(shell)
    bm = K.bm_prism(bmesh.new(), off_cw(P2, BRICK_D), 2.62, COR0)
    brick = A.add_mesh('AGAD_Brick_Walls', bm, [MAT['brick']])
    apply_bool(brick, CUT['brick'], 'DIFFERENCE', 'brick')
    inside = K.bm_prism(bmesh.new(), off_cw(P2,BRICK_D-.41), 2.57, COR0+.11)
    apply_bool(brick, inside, 'DIFFERENCE', 'office interior volume')
    K.uv_walls(brick)
    lining=K.mat_plain('AGAD Interior warm cream masonry lining',(.68,.63,.52),.76)
    finish_inside_wall(shell,off_cw(RING,-.41),lining)
    finish_inside_wall(brick,off_cw(P2,BRICK_D-.41),lining)
    roof_union(A)
    for key in sorted(BM.keys()):
        b = BM.pop(key)
        if key == 'backing':
            b.free()
            continue
        if key not in OPEN:
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
        ob = A.add_mesh(NAMES.get(key, 'AGAD_' + key.title()), b, [MAT[MATKEY.get(key, key)]])
        if key in UV_WALL_KEYS:
            K.uv_walls(ob)
        elif key == 'roof_porch':
            K.uv_roof(ob)
    glass=bpy.data.objects['AGAD_Glass']
    glass_mat=glass.data.materials[0]
    glass_mat.node_tree.nodes.clear()
    bsdf=glass_mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    output=glass_mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    glass_mat.node_tree.links.new(bsdf.outputs['BSDF'],output.inputs['Surface'])
    bsdf.inputs['Base Color'].default_value=(.955,.976,.98,1)
    bsdf.inputs['Roughness'].default_value=.036
    bsdf.inputs['Transmission Weight'].default_value=1
    bsdf.inputs['IOR'].default_value=1.46
    glass.modifiers.new('Thin vision glazing','SOLIDIFY').thickness=.008
    import build_interior
    build_interior.build(A, K, RING, P2, off_cw, apply_bool)
    out = summary(A)
    if save:
        A.save()
        print('AGAD saved', BLEND)
    return out


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    main(save=('--dry' not in argv) and os.environ.get('AGAD_DRYRUN') != '1')
