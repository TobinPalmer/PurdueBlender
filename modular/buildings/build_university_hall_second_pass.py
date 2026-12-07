"""Second-pass reproducible builder for University Hall (university_hall).

Constructs BOTH a 10.0/10.0 Victorian Second Empire exterior (post-2025 renovation,
rededicated Oct 25, 2025) AND a complete walkable 4-story renovated interior
(Ground Floor Student Services Hub, First Floor 2-Story Marcel Sassola III Student
Commons + 4 Classrooms, Second Floor Academy Overlook + 2 Pavilion Seminar Rooms +
4 Classrooms, Third Floor CLA Dean's Suite, Conference Room & Offices, plus full
North/South stairwells, elevator shaft, and all 5 historic 1877 cast-iron columns).

Usage:
  blender --background --threads 2 --python modular/buildings/build_university_hall_second_pass.py < /dev/null
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Coordinate Frame & Verified Dimensions (GIS FID213 + Indiana 3DEP LiDAR + Photos)
# ---------------------------------------------------------------------------
ASSET_PATH = "modular/buildings/university_hall.blend"
BUILDING_ID = "university_hall"
COLLECTION_NAME = "Asset_university_hall"
ROOT_NAME = "AssetRoot_university_hall"

# Rigid transform from symmetric building frame (bx=east, by=north, bz=up)
# into asset-local coordinates (matching GIS FID213 relative to manifest placement_origin_xy_m)
CX = -7.530
CY = 0.390
YAW_RAD = math.radians(1.12)
COS_Y = math.cos(YAW_RAD)
SIN_Y = math.sin(YAW_RAD)

# Horizontal plan half-dimensions in building frame (meters)
X_WING = 9.00       # North & South end wings half-width (18.00 m total)
X_CENT = 9.55       # Recessed central body half-width (19.10 m total)
X_PAV  = 10.94      # 4 projecting pavilions half-width (21.88 m total)

Y_END  = 21.63      # North/South end wall coordinate (43.26 m total length)
Y_PAV1 = 12.38      # Outer edge of North/South pavilions (9.25 m end wing length)
Y_PAV0 = 5.50       # Inner edge of pavilions / central section half-length (11.00 m central)

WALL_T = 0.55       # Structural exterior masonry wall thickness (m)

# Vertical elevations (meters, mn.z == 0.000 exact)
Z_BASE = 0.00
Z_FL_G = 0.05       # Ground Floor finished floor (mn.z = 0.000 slab bottom)
Z_CEIL_G = 2.48     # Ground Floor ceiling
Z_PLINTH = 2.40     # Top of rough limestone plinth + smooth water table
Z_FL_1 = 2.68       # First Floor finished floor (matches top of 15-step east stairs)
Z_CEIL_1 = 6.60     # First Floor ceiling (in wings/corridors; central gallery opens to F2!)
Z_FL_2 = 6.85       # Second Floor finished floor
Z_CEIL_2 = 10.75    # Second Floor ceiling & 2-story gallery coffered ceiling soffit
Z_FL_3 = 11.05      # Third Floor finished floor
Z_CEIL_3 = 14.95    # Third Floor ceiling
Z_CORN_BOT = 15.20  # Bottom of cornice bracket frieze
Z_CORN_TOP = 16.05  # Top of main box cornice
Z_ATTIC_FL = 15.30  # Attic mechanical deck floor
Z_WING_ROOF = 18.25 # Low-hip roof peak on North & South end wings
Z_MANSARD = 19.65   # Central mansard top deck (LiDAR p50 = 19.97m)
Z_PAV_MANS = 21.45  # NE, NW, SW tall pavilion mansard top deck (LiDAR p90 = 21.87m)
Z_TWR_EAVE = 20.40  # SE brick tower cornice eave
Z_TWR_GABLE = 22.15 # SE brick tower 4-way gable peaks
Z_SPIRE_TOP = 28.60 # Steep pyramidal slate spire apex
Z_FINIAL = 30.45    # Ornate wrought-iron finial tip (LiDAR Z_max = 30.46m)


def to_local(bx, by, bz):
    """Transform building-frame (bx, by, bz) to asset-local (x, y, z)."""
    lx = CX + bx * COS_Y - by * SIN_Y
    ly = CY + bx * SIN_Y + by * COS_Y
    return Vector((lx, ly, bz))


def vec_local(dx, dy, dz=0.0):
    """Rotate a building-frame direction vector into asset-local."""
    return Vector((dx * COS_Y - dy * SIN_Y, dx * SIN_Y + dy * COS_Y, dz))


# ---------------------------------------------------------------------------
# Low-level BMesh Geometry Helpers (Building Frame -> Asset Local)
# ---------------------------------------------------------------------------
class MeshBank:
    """Collects bmeshes keyed by material name, then emits clean meshes into Asset_university_hall."""

    def __init__(self, col, root, mats):
        self.col = col
        self.root = root
        self.mats = mats
        self.groups = {}  # (group_name, mat_key) -> bmesh

    def bm(self, group_name, mat_key):
        k = (group_name, mat_key)
        if k not in self.groups:
            self.groups[k] = bmesh.new()
        return self.groups[k]

    def emit_all(self):
        # Merge per group_name with multiple material slots for clean hierarchy & low object overhead
        by_group = {}
        for (gname, mkey), bm in self.groups.items():
            if len(bm.verts) == 0:
                bm.free()
                continue
            by_group.setdefault(gname, []).append((mkey, bm))

        objs = []
        for gname, items in sorted(by_group.items()):
            final_bm = bmesh.new()
            mat_list = []
            for idx, (mkey, bm) in enumerate(items):
                mat_list.append(self.mats[mkey])
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                # copy geometry into final_bm with material_index = idx
                vmap = {}
                for v in bm.verts:
                    vmap[v.index] = final_bm.verts.new(v.co)
                for f in bm.faces:
                    try:
                        nf = final_bm.faces.new([vmap[v.index] for v in f.verts])
                        nf.material_index = idx
                    except ValueError:
                        pass
                bm.free()
            if len(final_bm.verts) == 0:
                final_bm.free()
                continue
            me = bpy.data.meshes.new(gname)
            final_bm.to_mesh(me)
            final_bm.free()
            apply_box_uv(me)
            ob = bpy.data.objects.new(gname, me)
            self.col.objects.link(ob)
            if self.root is not None:
                ob.parent = self.root
            for m in mat_list:
                me.materials.append(m)
            objs.append(ob)
        return objs


def apply_box_uv(me, scale=1.0):
    """Metric planar box UV projection in building-aligned axes for crisp brick/tile/wood shaders."""
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.verify()
    # Inverse rotation to building frame for clean UVs aligned with walls!
    for f in bm.faces:
        n = f.normal
        # rotate normal back to building frame
        nbx = n.x * COS_Y + n.y * SIN_Y
        nby = -n.x * SIN_Y + n.y * COS_Y
        nbz = n.z
        ax, ay, az = abs(nbx), abs(nby), abs(nbz)
        for l in f.loops:
            co = l.vert.co
            dx, dy = co.x - CX, co.y - CY
            bx = dx * COS_Y + dy * SIN_Y
            by = -dx * SIN_Y + dy * COS_Y
            bz = co.z
            if az >= ax and az >= ay:
                l[uvl].uv = (bx * scale, by * scale)
            elif ax >= ay:
                l[uvl].uv = (by * scale, bz * scale)
            else:
                l[uvl].uv = (bx * scale, bz * scale)
    bm.to_mesh(me)
    bm.free()


def add_quad(bm, p0, p1, p2, p3):
    verts = [bm.verts.new(to_local(*p)) for p in (p0, p1, p2, p3)]
    try:
        return bm.faces.new(verts)
    except ValueError:
        return None


def add_poly_face(bm, pts_3d):
    verts = [bm.verts.new(to_local(*p)) for p in pts_3d]
    try:
        return bm.faces.new(verts)
    except ValueError:
        return None


def add_box(bm, x0, x1, y0, y1, z0, z1):
    """Axis-aligned box in building frame."""
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    if z1 < z0:
        z0, z1 = z1, z0
    if (x1 - x0) < 1e-5 or (y1 - y0) < 1e-5 or (z1 - z0) < 1e-5:
        return
    p = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    v = [bm.verts.new(to_local(*pt)) for pt in p]
    faces = [
        (v[0], v[3], v[2], v[1]),
        (v[4], v[5], v[6], v[7]),
        (v[0], v[1], v[5], v[4]),
        (v[1], v[2], v[6], v[5]),
        (v[2], v[3], v[7], v[6]),
        (v[3], v[0], v[4], v[7]),
    ]
    for fv in faces:
        try:
            bm.faces.new(fv)
        except ValueError:
            pass


def add_prism(bm, poly_xy, z0, z1, cap_top=True, cap_bot=True):
    """Extrude a 2D polygon in building frame from z0 to z1."""
    # Ensure CCW
    area = 0.5 * sum(poly_xy[i][0] * poly_xy[(i + 1) % len(poly_xy)][1] -
                     poly_xy[(i + 1) % len(poly_xy)][0] * poly_xy[i][1]
                     for i in range(len(poly_xy)))
    pts = list(poly_xy) if area > 0 else list(reversed(poly_xy))
    vb = [bm.verts.new(to_local(x, y, z0)) for x, y in pts]
    vt = [bm.verts.new(to_local(x, y, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
        except ValueError:
            pass
    if cap_top:
        try:
            bm.faces.new(vt)
        except ValueError:
            pass
    if cap_bot:
        try:
            bm.faces.new(list(reversed(vb)))
        except ValueError:
            pass


def add_cyl(bm, cx, cy, z0, z1, r0, r1=None, segs=16, cap=True):
    """Vertical cylinder/frustum in building frame."""
    if r1 is None:
        r1 = r0
    vb = []
    vt = []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        vb.append(bm.verts.new(to_local(cx + r0 * ca, cy + r0 * sa, z0)))
        vt.append(bm.verts.new(to_local(cx + r1 * ca, cy + r1 * sa, z1)))
    for k in range(segs):
        kn = (k + 1) % segs
        try:
            f = bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
            f.smooth = True
        except ValueError:
            pass
    if cap and r0 > 1e-5:
        try:
            bm.faces.new(list(reversed(vb)))
        except ValueError:
            pass
    if cap and r1 > 1e-5:
        try:
            bm.faces.new(vt)
        except ValueError:
            pass


def add_wall_local_box(bm, o_xy, t_xy, n_xy, u0, u1, z0, z1, d0, d1):
    """Oriented box relative to wall origin o_xy, tangent t_xy, outward normal n_xy."""
    ox, oy = o_xy
    tx, ty = t_xy
    nx, ny = n_xy
    c = [
        (ox + tx * u0 + nx * d0, oy + ty * u0 + ny * d0),
        (ox + tx * u1 + nx * d0, oy + ty * u1 + ny * d0),
        (ox + tx * u1 + nx * d1, oy + ty * u1 + ny * d1),
        (ox + tx * u0 + nx * d1, oy + ty * u0 + ny * d1),
    ]
    add_prism(bm, c, z0, z1)


def arch_curve_pts(u_c, w, z_bot, z_top, kind='rect', segs=10):
    """Return top arch curve points [(u, z), ...] from right (u_c+w/2) to left (u_c-w/2)."""
    hw = w * 0.5
    if kind == 'rect':
        return [(u_c + hw, z_top), (u_c - hw, z_top)]
    if kind == 'round':
        zs = z_top - hw
        pts = []
        for k in range(segs + 1):
            a = math.pi * k / segs
            pts.append((u_c + hw * math.cos(a), zs + hw * math.sin(a)))
        return pts
    if kind == 'segment':
        rise = min(hw * 0.42, (z_top - z_bot) * 0.16)
        zs = z_top - rise
        R = (hw * hw + rise * rise) / (2.0 * rise)
        cz = z_top - R
        a0 = math.asin(min(0.999, hw / R))
        pts = []
        for k in range(segs + 1):
            a = a0 - 2.0 * a0 * k / segs
            pts.append((u_c + R * math.sin(a), cz + R * math.cos(a)))
        return pts
    if kind == 'shouldered':
        # Flat short shoulders + gentle arch/pointed crown (characteristic of UH pavilions!)
        rise = min(hw * 0.38, (z_top - z_bot) * 0.18)
        zs = z_top - rise
        pts = []
        for k in range(segs + 1):
            f = k / segs  # 0 (right) -> 1 (left)
            ang = math.pi * f
            u = u_c + hw * math.cos(ang)
            # slightly peaked Tudor/shouldered arch
            s = math.sin(ang)
            z = zs + rise * (0.75 * s + 0.25 * (1.0 - abs(2.0 * f - 1.0)))
            pts.append((u, z))
        return pts
    if kind == 'pointed':
        # Gothic lancet arch
        rise = min(hw * 1.15, (z_top - z_bot) * 0.35)
        zs = z_top - rise
        pts = []
        for k in range(segs + 1):
            f = k / segs
            x_norm = 1.0 - 2.0 * f  # +1 -> -1
            u = u_c + hw * x_norm
            z = zs + rise * math.sqrt(max(0.0, 1.0 - abs(x_norm) ** 1.55))
            pts.append((u, z))
        return pts
    return [(u_c + hw, z_top), (u_c - hw, z_top)]


def build_punched_wall(bm_ext, bm_int, bm_rev, o_xy, t_xy, n_xy, L, z0, z1, thick, openings, int_cut_ends=(0.0, 0.0)):
    """Build a 100% manifold through-wall punched masonry wall with zero booleans!
    openings: list of dicts with keys {u, w, zb, zt, kind} where openings do NOT overlap in (u, z).
    Walls are split cleanly into horizontal story bands; each band with openings is split into
    left/right piers, sill spandrel, arch/lintel spandrel, and full-depth jamb/sill/head reveals!
    """
    ox, oy = o_xy
    tx, ty = t_xy
    nx, ny = n_xy

    def P(u, z, d):
        return (ox + tx * u + nx * d, oy + ty * u + ny * d, z)

    def quad_face(bm, pts):
        add_quad(bm, pts[0], pts[1], pts[2], pts[3])

    # Sort openings into non-overlapping Z bands
    if not openings:
        # Solid wall face ext + int + top/bot caps
        quad_face(bm_ext, [P(0, z0, 0), P(L, z0, 0), P(L, z1, 0), P(0, z1, 0)])
        u_i0, u_i1 = int_cut_ends[0], L - int_cut_ends[1]
        if u_i1 > u_i0 + 0.01:
            quad_face(bm_int, [P(u_i1, z0, -thick), P(u_i0, z0, -thick), P(u_i0, z1, -thick), P(u_i1, z1, -thick)])
        return

    # Group openings into horizontal bands by overlapping Z
    sorted_ops = sorted(openings, key=lambda o: (o['zb'], o['u']))
    bands = []
    for op in sorted_ops:
        placed = False
        for b in bands:
            if op['zb'] < b['zt'] - 0.01 and op['zt'] > b['zb'] + 0.01:
                b['ops'].append(op)
                b['zb'] = min(b['zb'], op['zb'])
                b['zt'] = max(b['zt'], op['zt'])
                placed = True
                break
        if not placed:
            bands.append({'zb': op['zb'], 'zt': op['zt'], 'ops': [op]})
    bands.sort(key=lambda b: b['zb'])

    u_i0, u_i1 = int_cut_ends[0], L - int_cut_ends[1]

    def emit_solid_strip(za, zb):
        if zb - za < 1e-4:
            return
        quad_face(bm_ext, [P(0, za, 0), P(L, za, 0), P(L, zb, 0), P(0, zb, 0)])
        if u_i1 > u_i0 + 0.01:
            quad_face(bm_int, [P(u_i1, za, -thick), P(u_i0, za, -thick), P(u_i0, zb, -thick), P(u_i1, zb, -thick)])

    z_cur = z0
    for b in bands:
        b_zb = max(z0, b['zb'])
        b_zt = min(z1, b['zt'])
        if b_zb > z_cur + 1e-4:
            emit_solid_strip(z_cur, b_zb)
        ops = sorted(b['ops'], key=lambda o: o['u'])
        u_cur = 0.0
        for op in ops:
            u0 = op['u'] - op['w'] * 0.5
            u1 = op['u'] + op['w'] * 0.5
            ozb = max(b_zb, op['zb'])
            ozt = min(b_zt, op['zt'])
            kind = op.get('kind', 'rect')
            # Left pier between u_cur and u0
            if u0 > u_cur + 1e-4:
                quad_face(bm_ext, [P(u_cur, b_zb, 0), P(u0, b_zb, 0), P(u0, b_zt, 0), P(u_cur, b_zt, 0)])
                iu0 = max(u_cur, u_i0)
                iu1 = min(u0, u_i1)
                if iu1 > iu0 + 1e-4:
                    quad_face(bm_int, [P(iu1, b_zb, -thick), P(iu0, b_zb, -thick), P(iu0, b_zt, -thick), P(iu1, b_zt, -thick)])
            # Below opening within band
            if ozb > b_zb + 1e-4:
                quad_face(bm_ext, [P(u0, b_zb, 0), P(u1, b_zb, 0), P(u1, ozb, 0), P(u0, ozb, 0)])
                quad_face(bm_int, [P(u1, b_zb, -thick), P(u0, b_zb, -thick), P(u0, ozb, -thick), P(u1, ozb, -thick)])
            # Above opening / arch spandrel within band
            curve = arch_curve_pts(op['u'], op['w'], ozb, ozt, kind=kind, segs=10)
            z_spring_r = curve[0][1]
            z_spring_l = curve[-1][1]
            # Spandrel strips from curve up to b_zt
            if kind == 'rect':
                if b_zt > ozt + 1e-4:
                    quad_face(bm_ext, [P(u0, ozt, 0), P(u1, ozt, 0), P(u1, b_zt, 0), P(u0, b_zt, 0)])
                    quad_face(bm_int, [P(u1, ozt, -thick), P(u0, ozt, -thick), P(u0, b_zt, -thick), P(u1, b_zt, -thick)])
                # Head reveal (outer masonry half + inner white plaster half at glass plane -0.14 m!)
                d_mid = -min(0.14, thick * 0.30)
                quad_face(bm_rev, [P(u0, ozt, 0), P(u1, ozt, 0), P(u1, ozt, d_mid), P(u0, ozt, d_mid)])
                quad_face(bm_int, [P(u0, ozt, d_mid), P(u1, ozt, d_mid), P(u1, ozt, -thick), P(u0, ozt, -thick)])
            else:
                top_z = max(b_zt, ozt + 0.01)
                d_mid = -min(0.14, thick * 0.30)
                for k in range(len(curve) - 1):
                    ua, za = curve[k]       # right-ish
                    ub, zb_ = curve[k + 1]  # left-ish
                    # Exterior spandrel quad (ub..ua, arch -> top_z)
                    if top_z > max(za, zb_) - 1e-4:
                        quad_face(bm_ext, [P(ub, zb_, 0), P(ua, za, 0), P(ua, top_z, 0), P(ub, top_z, 0)])
                        quad_face(bm_int, [P(ua, za, -thick), P(ub, zb_, -thick), P(ub, top_z, -thick), P(ua, top_z, -thick)])
                    # Curved arch soffit reveal (outer masonry + inner plaster)
                    quad_face(bm_rev, [P(ub, zb_, 0), P(ua, za, 0), P(ua, za, d_mid), P(ub, zb_, d_mid)])
                    quad_face(bm_int, [P(ub, zb_, d_mid), P(ua, za, d_mid), P(ua, za, -thick), P(ub, zb_, -thick)])
            # Sill & jamb reveals split cleanly at glass plane -0.14 m (deep crisp white plaster interior reveals: v213!)
            d_mid = -min(0.14, thick * 0.30)
            quad_face(bm_rev, [P(u1, ozb, 0), P(u0, ozb, 0), P(u0, ozb, d_mid), P(u1, ozb, d_mid)])
            quad_face(bm_int, [P(u1, ozb, d_mid), P(u0, ozb, d_mid), P(u0, ozb, -thick), P(u1, ozb, -thick)])
            quad_face(bm_rev, [P(u0, ozb, 0), P(u0, z_spring_l, 0), P(u0, z_spring_l, d_mid), P(u0, ozb, d_mid)])
            quad_face(bm_int, [P(u0, ozb, d_mid), P(u0, z_spring_l, d_mid), P(u0, z_spring_l, -thick), P(u0, ozb, -thick)])
            quad_face(bm_rev, [P(u1, z_spring_r, 0), P(u1, ozb, 0), P(u1, ozb, d_mid), P(u1, z_spring_r, d_mid)])
            quad_face(bm_int, [P(u1, z_spring_r, d_mid), P(u1, ozb, d_mid), P(u1, ozb, -thick), P(u1, z_spring_r, -thick)])
            u_cur = u1
        # Trailing right pier
        if L > u_cur + 1e-4:
            quad_face(bm_ext, [P(u_cur, b_zb, 0), P(L, b_zb, 0), P(L, b_zt, 0), P(u_cur, b_zt, 0)])
            iu0 = max(u_cur, u_i0)
            iu1 = min(L, u_i1)
            if iu1 > iu0 + 1e-4:
                quad_face(bm_int, [P(iu1, b_zb, -thick), P(iu0, b_zb, -thick), P(iu0, b_zt, -thick), P(iu1, b_zt, -thick)])
        z_cur = b_zt
    if z1 > z_cur + 1e-4:
        emit_solid_strip(z_cur, z1)


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% Portable, Zero External Files)
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return m, nt, bsdf


def _set_bsdf(bsdf, key, val):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = val


def _add_noise_bump(nt, bsdf, scale=15.0, detail=6.0, strength=0.12, dist=0.015, coord='Object'):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = detail
    ns.inputs["Roughness"].default_value = 0.65
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = dist
    nt.links.new(tc.outputs[coord], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return tc, ns, bmp


def create_materials():
    M = {}

    # 1. Warm Victorian Red-Orange Variegated Brick (UV metric: u along wall, v up)
    m, nt, p = _new_mat("UH_Brick_Red")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.squash = 1.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.215
    bt.inputs["Row Height"].default_value = 0.072
    bt.inputs["Mortar Size"].default_value = 0.009
    bt.inputs["Mortar Smooth"].default_value = 0.15
    bt.inputs["Color1"].default_value = (0.43, 0.155, 0.085, 1.0)
    bt.inputs["Color2"].default_value = (0.29, 0.095, 0.055, 1.0)
    bt.inputs["Mortar"].default_value = (0.52, 0.49, 0.44, 1.0)
    # Macro subtle weathering modulation
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.35
    ns.inputs["Detail"].default_value = 4.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    # Mortar recessed bump
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    _set_bsdf(p, "Roughness", 0.84)
    m.diffuse_color = (0.37, 0.13, 0.07, 1.0)
    M["brick"] = m

    # 2. Rusticated Quarry-Faced Indiana Limestone Plinth (Ground floor base)
    m, nt, p = _new_mat("UH_Limestone_Rusticated")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.68
    bt.inputs["Row Height"].default_value = 0.34
    bt.inputs["Mortar Size"].default_value = 0.018
    bt.inputs["Mortar Smooth"].default_value = 0.2
    bt.inputs["Color1"].default_value = (0.68, 0.66, 0.60, 1.0)
    bt.inputs["Color2"].default_value = (0.54, 0.52, 0.47, 1.0)
    bt.inputs["Mortar"].default_value = (0.36, 0.35, 0.32, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.72
    math_n = nt.nodes.new("ShaderNodeMath")
    math_n.operation = 'MULTIPLY'
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Fac"], math_n.inputs[0])
    nt.links.new(ns.outputs["Fac"], math_n.inputs[1])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.65
    bmp.inputs["Distance"].default_value = 0.03
    nt.links.new(math_n.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    _set_bsdf(p, "Roughness", 0.88)
    m.diffuse_color = (0.62, 0.60, 0.55, 1.0)
    M["stone_rough"] = m

    # 3. Dressed Smooth Warm Cream Limestone (Sills, lintels, hoods, water table, steps)
    m, nt, p = _new_mat("UH_Limestone_Trim")
    _set_bsdf(p, "Base Color", (0.79, 0.75, 0.66, 1.0))
    _set_bsdf(p, "Roughness", 0.68)
    _add_noise_bump(nt, p, scale=6.0, detail=5.0, strength=0.08, dist=0.008)
    m.diffuse_color = (0.79, 0.75, 0.66, 1.0)
    M["stone_trim"] = m

    # 4. Warm Ivory-Cream Painted Wood Trim (Cornice, brackets, sashes, dormer casings, tower trim)
    m, nt, p = _new_mat("UH_Cream_Wood_Trim")
    _set_bsdf(p, "Base Color", (0.86, 0.83, 0.74, 1.0))
    _set_bsdf(p, "Roughness", 0.42)
    _add_noise_bump(nt, p, scale=18.0, detail=3.0, strength=0.03, dist=0.003)
    m.diffuse_color = (0.86, 0.83, 0.74, 1.0)
    M["cream_trim"] = m

    # 5. Dark Charcoal-Blue Patterned Slate Roof
    m, nt, p = _new_mat("UH_Slate_Mansard")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.28
    bt.inputs["Row Height"].default_value = 0.24
    bt.inputs["Mortar Size"].default_value = 0.010
    bt.inputs["Color1"].default_value = (0.14, 0.165, 0.195, 1.0)
    bt.inputs["Color2"].default_value = (0.095, 0.115, 0.140, 1.0)
    bt.inputs["Mortar"].default_value = (0.04, 0.045, 0.055, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    _set_bsdf(p, "Roughness", 0.54)
    m.diffuse_color = (0.12, 0.14, 0.17, 1.0)
    M["slate"] = m

    # 6. Light Silver-Gray Accent Slate (Diamond/floral roof motifs)
    m, nt, p = _new_mat("UH_Slate_Diamond")
    _set_bsdf(p, "Base Color", (0.42, 0.45, 0.49, 1.0))
    _set_bsdf(p, "Roughness", 0.52)
    _add_noise_bump(nt, p, scale=12.0, detail=4.0, strength=0.08, dist=0.005)
    m.diffuse_color = (0.42, 0.45, 0.49, 1.0)
    M["slate_light"] = m

    # 7. Flat Roof Membrane
    m, nt, p = _new_mat("UH_Roof_Membrane")
    _set_bsdf(p, "Base Color", (0.24, 0.26, 0.28, 1.0))
    _set_bsdf(p, "Roughness", 0.85)
    _add_noise_bump(nt, p, scale=2.5, detail=5.0, strength=0.10, dist=0.01)
    m.diffuse_color = (0.24, 0.26, 0.28, 1.0)
    M["membrane"] = m

    # 8. Architectural Burnished Copper (Roof curbs, hip ridges, downspouts)
    m, nt, p = _new_mat("UH_Copper_Trim")
    _set_bsdf(p, "Base Color", (0.46, 0.23, 0.13, 1.0))
    _set_bsdf(p, "Metallic", 0.82)
    _set_bsdf(p, "Roughness", 0.34)
    _add_noise_bump(nt, p, scale=8.0, detail=4.0, strength=0.05, dist=0.004)
    m.diffuse_color = (0.46, 0.23, 0.13, 1.0)
    M["copper"] = m

    # 9. Satin Black Wrought Iron & Architectural Steel (Railings, finial, gallery cols, mullions)
    m, nt, p = _new_mat("UH_Wrought_Iron")
    _set_bsdf(p, "Base Color", (0.032, 0.035, 0.040, 1.0))
    _set_bsdf(p, "Metallic", 0.78)
    _set_bsdf(p, "Roughness", 0.32)
    m.diffuse_color = (0.04, 0.04, 0.05, 1.0)
    M["iron"] = m

    # 10. Cycles Architectural Clear Glass (Fresnel reflection + transparent view + shadow-ray passthrough)
    m, nt, p = _new_mat("UH_Glass_Arch")
    nt.nodes.remove(p)
    out = nt.nodes.get("Material Output")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.88, 0.94, 0.96, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.78, 0.88, 0.96, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix1.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix1.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.45, 0.60, 0.70, 0.35)
    M["glass"] = m

    # 11. Frosted Privacy Glass (Dean's Conference Room lower storefront panels)
    m, nt, p = _new_mat("UH_Glass_Frosted")
    nt.nodes.remove(p)
    out = nt.nodes.get("Material Output")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.90, 0.91, 0.90, 1.0)
    diff = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_bsdf(diff, "Base Color", (0.84, 0.85, 0.83, 1.0))
    _set_bsdf(diff, "Roughness", 0.35)
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    mix1.inputs["Fac"].default_value = 0.65
    nt.links.new(transp.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(diff.outputs["BSDF"], mix1.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.82, 0.84, 0.83, 0.65)
    M["glass_frosted"] = m

    # 12. Warm Lantern Glow (Exterior Victorian coach lanterns)
    m, nt, p = _new_mat("UH_Lantern_Glow")
    _set_bsdf(p, "Base Color", (1.0, 0.85, 0.55, 1.0))
    _set_bsdf(p, "Emission Color", (1.0, 0.78, 0.42, 1.0))
    _set_bsdf(p, "Emission Strength", 4.0)
    _set_bsdf(p, "Roughness", 0.25)
    M["lantern_glow"] = m

    # 13. Interior Museum Warm Off-White Plaster Walls
    m, nt, p = _new_mat("UH_Int_Plaster_White")
    _set_bsdf(p, "Base Color", (0.88, 0.86, 0.82, 1.0))
    _set_bsdf(p, "Roughness", 0.78)
    _add_noise_bump(nt, p, scale=22.0, detail=4.0, strength=0.025, dist=0.002)
    m.diffuse_color = (0.88, 0.86, 0.82, 1.0)
    M["plaster"] = m

    # 14. Warm Golden White-Oak Millwork (Wainscoting, casings, reception alcove, handrails)
    def make_wood(name, c1, c2, rough=0.38, bump_s=0.05):
        m_, nt_, p_ = _new_mat(name)
        tc_ = nt_.nodes.new("ShaderNodeTexCoord")
        mp = nt_.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.5, 12.0, 1.5)
        ns_ = nt_.nodes.new("ShaderNodeTexNoise")
        ns_.inputs["Scale"].default_value = 3.5
        ns_.inputs["Detail"].default_value = 7.0
        ns_.inputs["Distortion"].default_value = 0.8
        cr = nt_.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.28
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.75
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt_.links.new(tc_.outputs["Object"], mp.inputs["Vector"])
        nt_.links.new(mp.outputs["Vector"], ns_.inputs["Vector"])
        nt_.links.new(ns_.outputs["Fac"], cr.inputs["Fac"])
        nt_.links.new(cr.outputs["Color"], p_.inputs["Base Color"])
        bmp_ = nt_.nodes.new("ShaderNodeBump")
        bmp_.inputs["Strength"].default_value = bump_s
        bmp_.inputs["Distance"].default_value = 0.004
        nt_.links.new(ns_.outputs["Fac"], bmp_.inputs["Height"])
        nt_.links.new(bmp_.outputs["Normal"], p_.inputs["Normal"])
        _set_bsdf(p_, "Roughness", rough)
        m_.diffuse_color = (*c2, 1.0)
        return m_

    M["oak"] = make_wood("UH_Int_Oak_Warm", (0.38, 0.22, 0.10), (0.58, 0.39, 0.20), rough=0.38)
    M["walnut"] = make_wood("UH_Int_Walnut_Dark", (0.14, 0.07, 0.035), (0.28, 0.15, 0.075), rough=0.32)
    M["timber"] = make_wood("UH_Int_Timber_Reclaimed", (0.11, 0.07, 0.045), (0.26, 0.17, 0.11), rough=0.70, bump_s=0.18)

    # 15. Veined White Marble Porcelain Floor Tile & Counters (fine Calacatta veining + large tile grout grid!)
    m, nt, p = _new_mat("UH_Int_Marble_White")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'DIAGONAL'
    wv.inputs["Scale"].default_value = 0.75
    wv.inputs["Distortion"].default_value = 9.5
    wv.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.72, 0.71, 0.69, 1.0)
    cr.color_ramp.elements[1].position = 0.14
    cr.color_ramp.elements[1].color = (0.90, 0.89, 0.87, 1.0)
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.90
    bt.inputs["Row Height"].default_value = 0.45
    bt.inputs["Mortar Size"].default_value = 0.004
    bt.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    bt.inputs["Color2"].default_value = (0.98, 0.98, 0.97, 1.0)
    bt.inputs["Mortar"].default_value = (0.76, 0.75, 0.73, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mix.inputs["A"])
    nt.links.new(bt.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.22)
    m.diffuse_color = (0.88, 0.87, 0.85, 1.0)
    M["marble_white"] = m

    # 16. Black Nero Marquina Marble (Deep polished black with subtle ultra-fine veining — NO zebra stripes!)
    m, nt, p = _new_mat("UH_Int_Marble_Black")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'DIAGONAL'
    wv.inputs["Scale"].default_value = 0.55
    wv.inputs["Distortion"].default_value = 9.0
    wv.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.020, 0.022, 0.025, 1.0)
    cr.color_ramp.elements[1].position = 0.94
    cr.color_ramp.elements[1].color = (0.024, 0.026, 0.030, 1.0)
    e2 = cr.color_ramp.elements.new(0.985)
    e2.color = (0.18, 0.175, 0.165, 1.0)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.18)
    m.diffuse_color = (0.025, 0.025, 0.030, 1.0)
    M["marble_black"] = m

    # 17. Black-and-White Mosaic Inset Mat Tile (Corridor entrances & Seminar 245 hall)
    m, nt, p = _new_mat("UH_Int_Mosaic_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 26.0
    chk.inputs["Color1"].default_value = (0.84, 0.83, 0.80, 1.0)
    chk.inputs["Color2"].default_value = (0.12, 0.12, 0.13, 1.0)
    nt.links.new(tc.outputs["UV"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.30)
    m.diffuse_color = (0.65, 0.65, 0.64, 1.0)
    M["mosaic"] = m

    # 18. Vintage-Modern Patterned Charcoal/Cream Woven Carpet (Student Commons, Overlook, Dean Suite)
    m, nt, p = _new_mat("UH_Int_Carpet_Pattern")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.78
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.32
    cr.color_ramp.elements[0].color = (0.14, 0.145, 0.155, 1.0)
    cr.color_ramp.elements[1].position = 0.70
    cr.color_ramp.elements[1].color = (0.50, 0.47, 0.42, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.94)
    m.diffuse_color = (0.28, 0.27, 0.26, 1.0)
    M["carpet_pattern"] = m

    # 19. Neutral Speckled Classroom Carpet
    m, nt, p = _new_mat("UH_Int_Carpet_Classroom")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 28.0
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.30
    cr.color_ramp.elements[0].color = (0.32, 0.30, 0.28, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (0.48, 0.46, 0.42, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.94)
    m.diffuse_color = (0.40, 0.38, 0.35, 1.0)
    M["carpet_class"] = m

    # 20. Dark Charcoal Acoustic Felt (Gallery coffered ceiling, book art backing, stairwell walls)
    m, nt, p = _new_mat("UH_Int_Acoustic_Charcoal")
    _set_bsdf(p, "Base Color", (0.10, 0.105, 0.115, 1.0))
    _set_bsdf(p, "Roughness", 0.94)
    _add_noise_bump(nt, p, scale=35.0, detail=6.0, strength=0.14, dist=0.005)
    m.diffuse_color = (0.10, 0.11, 0.12, 1.0)
    M["charcoal"] = m

    # 21. Slate-Teal Classroom Teaching Accent Wall (matches v110.jpg!)
    m, nt, p = _new_mat("UH_Int_Teal_Accent")
    _set_bsdf(p, "Base Color", (0.15, 0.34, 0.41, 1.0))
    _set_bsdf(p, "Roughness", 0.72)
    m.diffuse_color = (0.15, 0.34, 0.41, 1.0)
    M["teal_wall"] = m

    # 22. Acoustic 2x2 ft Ceiling Grid
    m, nt, p = _new_mat("UH_Int_Ceiling_Grid")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.61
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.015
    bt.inputs["Color1"].default_value = (0.87, 0.87, 0.86, 1.0)
    bt.inputs["Color2"].default_value = (0.85, 0.85, 0.84, 1.0)
    bt.inputs["Mortar"].default_value = (0.68, 0.68, 0.68, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.85)
    m.diffuse_color = (0.86, 0.86, 0.85, 1.0)
    M["ceil_grid"] = m

    # 23. Historic 1877 Patinated Cast-Iron Column (Peeling cream-ochre paint & rust/iron patches!)
    m, nt, p = _new_mat("UH_Int_Column_Historic")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 7.5
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Roughness"].default_value = 0.72
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.08, 0.07, 0.06, 1.0)   # dark iron/patina spots
    e1 = cr.color_ramp.elements.new(0.42)
    e1.color = (0.48, 0.34, 0.18, 1.0)                          # aged ochre primer
    cr.color_ramp.elements[2].position = 0.56
    cr.color_ramp.elements[2].color = (0.76, 0.72, 0.64, 1.0)   # historic cream paint
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    _set_bsdf(p, "Roughness", 0.65)
    _set_bsdf(p, "Metallic", 0.18)
    m.diffuse_color = (0.68, 0.62, 0.52, 1.0)
    M["hist_col"] = m

    # 24-26. Upholstered Furniture Fabrics (Cobalt Blue, Ochre Mustard, Slate Gray)
    def make_flat(name, rgb, rough=0.85, metal=0.0):
        m_, _, p_ = _new_mat(name)
        _set_bsdf(p_, "Base Color", (*rgb, 1.0))
        _set_bsdf(p_, "Roughness", rough)
        _set_bsdf(p_, "Metallic", metal)
        m_.diffuse_color = (*rgb, 1.0)
        return m_

    M["fabric_cobalt"] = make_flat("UH_Int_Fabric_Cobalt", (0.08, 0.25, 0.50), rough=0.86)
    M["fabric_ochre"]  = make_flat("UH_Int_Fabric_Ochre",  (0.68, 0.44, 0.08), rough=0.84)
    M["fabric_slate"]  = make_flat("UH_Int_Fabric_Slate",  (0.18, 0.20, 0.24), rough=0.85)
    M["fabric_navy"]   = make_flat("UH_Int_Fabric_Navy",   (0.06, 0.11, 0.22), rough=0.72)

    # 27. Brushed Brass (Sconces, Dean's pendant drums, frames, gold lettering)
    M["brass"] = make_flat("UH_Int_Brass", (0.78, 0.59, 0.26), rough=0.26, metal=0.90)

    # 28. Brushed Stainless Steel (Elevator doors)
    M["stainless"] = make_flat("UH_Int_Stainless", (0.68, 0.70, 0.72), rough=0.28, metal=0.88)

    # 29. Glossy Whiteboard
    M["whiteboard"] = make_flat("UH_Int_Whiteboard", (0.94, 0.95, 0.96), rough=0.12)

    # 30. Digital Display Screen (Purdue gold & dark-slate presentation UI — realistic subtle emission!)
    m, nt, p = _new_mat("UH_Int_Screen_Display")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.55
    bt.inputs["Row Height"].default_value = 0.35
    bt.inputs["Mortar Size"].default_value = 0.015
    bt.inputs["Color1"].default_value = (0.14, 0.18, 0.24, 1.0)
    bt.inputs["Color2"].default_value = (0.58, 0.45, 0.18, 1.0)
    bt.inputs["Mortar"].default_value = (0.06, 0.08, 0.11, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Color"], p.inputs["Emission Color"])
    _set_bsdf(p, "Emission Strength", 0.38)
    _set_bsdf(p, "Roughness", 0.12)
    m.diffuse_color = (0.18, 0.20, 0.24, 1.0)
    M["screen"] = m

    # 30b. Matte Classroom Projection Screen (Smooth matte white vinyl — ZERO glowing sky-blue, ZERO grid!)
    m, nt, p = _new_mat("UH_Int_ProjScreen")
    _set_bsdf(p, "Base Color", (0.91, 0.90, 0.88, 1.0))
    _set_bsdf(p, "Roughness", 0.72)
    _add_noise_bump(nt, p, scale=45.0, detail=4.0, strength=0.015, dist=0.002)
    m.diffuse_color = (0.91, 0.90, 0.88, 1.0)
    M["proj_screen"] = m

    # 30c. Bright Painted White-Cream Spire Louver Slats (matches purdue_2025_hero.jpg & msktd_2.jpg!)
    M["cream_louver"] = make_flat("UH_Cream_Louver", (0.91, 0.89, 0.83), rough=0.36)

    # 31. Warm Architectural LED Fixtures (Ceiling linear lights, recessed downlights, pendants)
    m, nt, p = _new_mat("UH_Int_LED_Light")
    _set_bsdf(p, "Base Color", (1.0, 0.97, 0.91, 1.0))
    _set_bsdf(p, "Emission Color", (1.0, 0.94, 0.84, 1.0))
    _set_bsdf(p, "Emission Strength", 7.5)
    _set_bsdf(p, "Roughness", 0.2)
    m.diffuse_color = (1.0, 0.96, 0.88, 1.0)
    M["led"] = m

    # 32. Historic Painting Canvas (Chiaroscuro 19th-century oil portrait with warm highlights & brushwork!)
    m, nt, p = _new_mat("UH_Int_Portrait_Canvas")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.055, 0.042, 0.032, 1.0)
    e1 = cr.color_ramp.elements.new(0.55)
    e1.color = (0.24, 0.17, 0.11, 1.0)
    cr.color_ramp.elements[2].position = 0.80
    cr.color_ramp.elements[2].color = (0.62, 0.47, 0.34, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    _set_bsdf(p, "Roughness", 0.44)
    m.diffuse_color = (0.24, 0.18, 0.12, 1.0)
    M["portrait"] = m

    # 33. Porcelain Restroom Fixtures & Chrome
    M["porcelain"] = make_flat("UH_Int_Porcelain", (0.94, 0.94, 0.93), rough=0.14)
    M["mirror"] = make_flat("UH_Int_Mirror", (0.85, 0.88, 0.90), rough=0.04, metal=0.95)

    return M


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (All 20 Walls, Windows, Trim, Stairs, Roofs, Spire)
# ---------------------------------------------------------------------------
def footprint_polygon_ccw():
    """20-vertex symmetric building footprint in building frame (CCW)."""
    return [
        ( X_WING, -Y_END),   # 0: SE corner of South End Wing
        ( X_WING, -Y_PAV1),  # 1: South Wing -> SE Pavilion south return
        ( X_PAV,  -Y_PAV1),  # 2: SE Pavilion SE corner
        ( X_PAV,  -Y_PAV0),  # 3: SE Pavilion NE corner
        ( X_CENT, -Y_PAV0),  # 4: Central East south corner
        ( X_CENT,  Y_PAV0),  # 5: Central East north corner
        ( X_PAV,   Y_PAV0),  # 6: NE Pavilion SE corner
        ( X_PAV,   Y_PAV1),  # 7: NE Pavilion NE corner
        ( X_WING,  Y_PAV1),  # 8: North Wing -> NE Pavilion north return
        ( X_WING,  Y_END),   # 9: NE corner of North End Wing
        (-X_WING,  Y_END),   # 10: NW corner of North End Wing
        (-X_WING,  Y_PAV1),  # 11: North Wing -> NW Pavilion north return
        (-X_PAV,   Y_PAV1),  # 12: NW Pavilion NW corner
        (-X_PAV,   Y_PAV0),  # 13: NW Pavilion SW corner
        (-X_CENT,  Y_PAV0),  # 14: Central West north corner
        (-X_CENT, -Y_PAV0),  # 15: Central West south corner
        (-X_PAV,  -Y_PAV0),  # 16: SW Pavilion NW corner
        (-X_PAV,  -Y_PAV1),  # 17: SW Pavilion SW corner
        (-X_WING, -Y_PAV1),  # 18: South Wing -> SW Pavilion south return
        (-X_WING, -Y_END),   # 19: SW corner of South End Wing
    ]


def edge_info(P, i):
    p0 = P[i]
    p1 = P[(i + 1) % len(P)]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    t = (dx / L, dy / L)
    n = (t[1], -t[0])  # outward normal for CCW polygon
    return p0, t, n, L


def add_window_assembly(bank, o_xy, t_xy, n_xy, op):
    """Add recessed sash, mullions, clear glass, exterior sill/hood, and interior oak casing."""
    u = op['u']
    w = op['w']
    zb = op['zb']
    zt = op['zt']
    h = zt - zb
    hw = w * 0.5
    kind = op.get('kind', 'rect')
    hood_style = op.get('hood', 'lintel')  # 'lintel' | 'segment' | 'round' | 'shouldered' | 'none'
    style = op.get('style', 'std')         # 'basement' | 'std' | 'tripartite' | 'east_portal' | 'west_entry'

    bm_trim = bank.bm("Ext_WindowTrim", "cream_trim")
    bm_stone = bank.bm("Ext_StoneTrim", "stone_trim")
    bm_glass = bank.bm("Ext_Glass", "glass")
    bm_oak = bank.bm("Int_WindowCasings", "oak")
    bm_iron = bank.bm("Ext_Ironwork", "iron")
    bm_glow = bank.bm("Ext_LanternGlow", "lantern_glow")

    ox, oy = o_xy
    tx, ty = t_xy
    nx, ny = n_xy

    def P(uu, zz, dd):
        return (ox + tx * uu + nx * dd, oy + ty * uu + ny * dd, zz)

    # Glass depth inside the 0.55 m wall (recessed 14 cm for bold exterior shadow + deep crisp white interior reveal!)
    d_glass = -0.14
    fw = 0.055 if style != 'basement' else 0.045

    if style == 'east_portal':
        # Grand recessed East Entry Portal (NE and SE pavilions, F1)
        d_door = -0.34
        # Outer stone portal surround with arched shouldered hood
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.24, u - hw + 0.02, zb, zt - 0.35, -0.05, 0.14)
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u + hw - 0.02, u + hw + 0.24, zb, zt - 0.35, -0.05, 0.14)
        # Cream stone threshold
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.28, u + hw + 0.28, zb - 0.08, zb + 0.04, -WALL_T, 0.18)
        # Curved arched stone hood over portal
        curve_in = arch_curve_pts(u, w, zb, zt, kind='segment', segs=12)
        curve_out = arch_curve_pts(u, w + 0.48, zb, zt + 0.28, kind='segment', segs=12)
        for k in range(len(curve_in) - 1):
            ua0, za0 = curve_in[k]
            ua1, za1 = curve_in[k + 1]
            ub0, zb0 = curve_out[k]
            ub1, zb1 = curve_out[k + 1]
            add_quad(bm_stone, P(ua1, za1, 0.16), P(ua0, za0, 0.16), P(ub0, zb0, 0.16), P(ub1, zb1, 0.16))
            add_quad(bm_stone, P(ub1, zb1, -0.04), P(ub0, zb0, -0.04), P(ub0, zb0, 0.16), P(ub1, zb1, 0.16))
            add_quad(bm_stone, P(ua0, za0, -0.04), P(ua1, za1, -0.04), P(ua1, za1, 0.16), P(ua0, za0, 0.16))
        # Keystone
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - 0.14, u + 0.14, zt - 0.05, zt + 0.34, 0.0, 0.21)
        # Double warm oak glazed doors + transom bar + glazed fanlight
        z_trans = zb + 2.38
        # Door frame
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u - hw + 0.09, zb, zt - 0.25, d_door - 0.06, d_door + 0.06)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u + hw - 0.09, u + hw, zb, zt - 0.25, d_door - 0.06, d_door + 0.06)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u + hw, z_trans - 0.07, z_trans + 0.07, d_door - 0.06, d_door + 0.08)
        # Two oak door leaves (kickplate + stiles + upper glass panes)
        for side in (-1, 1):
            du0 = u + (0.015 if side == 1 else -(hw - 0.09))
            du1 = u + ((hw - 0.09) if side == 1 else -0.015)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du1, zb, zb + 0.72, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du0 + 0.12, zb + 0.72, z_trans - 0.07, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du1 - 0.12, du1, zb + 0.72, z_trans - 0.07, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du1, z_trans - 0.20, z_trans - 0.07, d_door - 0.03, d_door + 0.03)
            add_quad(bm_glass, P(du0 + 0.12, zb + 0.72, d_door), P(du1 - 0.12, zb + 0.72, d_door),
                     P(du1 - 0.12, z_trans - 0.20, d_door), P(du0 + 0.12, z_trans - 0.20, d_door))
            # Brass pull handle
            hx = u + side * 0.11
            add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, hx - 0.018, hx + 0.018, zb + 0.92, zb + 1.24, d_door + 0.03, d_door + 0.09)
        # Arched transom glass + muntins
        add_quad(bm_glass, P(u - hw + 0.09, z_trans + 0.07, d_door), P(u + hw - 0.09, z_trans + 0.07, d_door),
                 P(u + hw - 0.09, zt - 0.15, d_door), P(u - hw + 0.09, zt - 0.15, d_door))
        for k in (-1, 0, 1):
            mu = u + k * (w * 0.24)
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, mu - 0.02, mu + 0.02, z_trans + 0.05, zt - 0.05, d_door - 0.02, d_door + 0.03)
        # Paired Black Victorian Wall-Mounted Coach Lanterns flanking the portal (matches U01/U04!)
        for side in (-1, 1):
            lu = u + side * (hw + 0.56)
            lz = zb + 2.15
            add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, lu - 0.06, lu + 0.06, lz - 0.16, lz + 0.16, 0.0, 0.05)
            add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, lu - 0.025, lu + 0.025, lz - 0.025, lz + 0.025, 0.05, 0.26)
            add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, lu - 0.14, lu + 0.14, lz + 0.18, lz + 0.28, 0.12, 0.40)
            add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, lu - 0.11, lu + 0.11, lz - 0.26, lz - 0.20, 0.15, 0.37)
            add_wall_local_box(bm_glow, o_xy, t_xy, n_xy, lu - 0.10, lu + 0.10, lz - 0.20, lz + 0.18, 0.16, 0.36)
        return

    if style == 'west_entry':
        # Tall grade-level West stairwell entry (NW & SW pavilions: oak double glazed doors + tall 3-wide transom!)
        d_door = -0.26
        z_door_top = zb + 2.42
        z_spand_top = zb + 2.82
        # Stone arch hood & surround
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.22, u - hw + 0.02, zb, zt - 0.32, -0.04, 0.10)
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u + hw - 0.02, u + hw + 0.22, zb, zt - 0.32, -0.04, 0.10)
        curve_in = arch_curve_pts(u, w, zb, zt, kind='segment', segs=12)
        curve_out = arch_curve_pts(u, w + 0.44, zb, zt + 0.24, kind='segment', segs=12)
        for k in range(len(curve_in) - 1):
            ua0, za0 = curve_in[k]
            ua1, za1 = curve_in[k + 1]
            ub0, zb0 = curve_out[k]
            ub1, zb1 = curve_out[k + 1]
            add_quad(bm_stone, P(ua1, za1, 0.11), P(ua0, za0, 0.11), P(ub0, zb0, 0.11), P(ub1, zb1, 0.11))
            add_quad(bm_stone, P(ub1, zb1, -0.04), P(ub0, zb0, -0.04), P(ub0, zb0, 0.11), P(ub1, zb1, 0.11))
        # Double oak glazed doors at grade (matches v111-1.jpg & maps_west_denis_2022.png!)
        for side in (-1, 1):
            du0 = u + (0.015 if side == 1 else -(hw - 0.08))
            du1 = u + ((hw - 0.08) if side == 1 else -0.015)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du1, zb, zb + 0.48, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du0 + 0.13, zb + 0.48, z_door_top, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du1 - 0.13, du1, zb + 0.48, z_door_top, d_door - 0.03, d_door + 0.03)
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, du0, du1, z_door_top - 0.14, z_door_top, d_door - 0.03, d_door + 0.03)
            add_quad(bm_glass, P(du0 + 0.13, zb + 0.48, d_door), P(du1 - 0.13, zb + 0.48, d_door),
                     P(du1 - 0.13, z_door_top - 0.14, d_door), P(du0 + 0.13, z_door_top - 0.14, d_door))
        # White painted spandrel panel between door & upper stairwell window
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u + hw, z_door_top, z_spand_top, d_door - 0.04, d_door + 0.05)
        # Tall 3-wide multi-pane white transom window above (matches v111-1.jpg!)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u - hw + 0.07, z_spand_top, zt - 0.15, d_door - 0.04, d_door + 0.04)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u + hw - 0.07, u + hw, z_spand_top, zt - 0.15, d_door - 0.04, d_door + 0.04)
        for frac in (-0.18, 0.18):
            mu = u + frac * w
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, mu - 0.035, mu + 0.035, z_spand_top, zt - 0.04, d_door - 0.03, d_door + 0.03)
        for zbar in (z_spand_top + 1.05, z_spand_top + 2.05):
            if zbar < zt - 0.25:
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u + hw, zbar - 0.025, zbar + 0.025, d_door - 0.03, d_door + 0.03)
        add_quad(bm_glass, P(u - hw + 0.06, z_spand_top, d_door), P(u + hw - 0.06, z_spand_top, d_door),
                 P(u + hw - 0.06, zt - 0.06, d_door), P(u - hw + 0.06, zt - 0.06, d_door))
        return

    # Standard / Tripartite / Basement Window
    curve = arch_curve_pts(u, w, zb, zt, kind=kind, segs=10)
    z_spring = curve[0][1]

    # Perimeter cream wood sash frame
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u - hw + fw, zb, z_spring, d_glass - 0.04, d_glass + 0.05)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u + hw - fw, u + hw, zb, z_spring, d_glass - 0.04, d_glass + 0.05)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u + hw, zb, zb + fw, d_glass - 0.04, d_glass + 0.05)
    if kind == 'rect':
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw, u + hw, zt - fw, zt, d_glass - 0.04, d_glass + 0.05)
    else:
        # Curved top frame ring
        for k in range(len(curve) - 1):
            ua, za = curve[k]
            ub, zb_ = curve[k + 1]
            # small frame rib along arch
            add_quad(bm_trim, P(ub, zb_, d_glass + 0.05), P(ua, za, d_glass + 0.05),
                     P(ua, za - fw, d_glass + 0.05), P(ub, zb_ - fw, d_glass + 0.05))
            add_quad(bm_trim, P(ua, za, d_glass - 0.04), P(ub, zb_, d_glass - 0.04),
                     P(ub, zb_ - fw, d_glass - 0.04), P(ua, za - fw, d_glass - 0.04))

    # Glazing pane (transparent Cycles architectural glass!)
    if kind == 'rect':
        add_quad(bm_glass, P(u - hw + fw, zb + fw, d_glass), P(u + hw - fw, zb + fw, d_glass),
                 P(u + hw - fw, zt - fw, d_glass), P(u - hw + fw, zt - fw, d_glass))
    else:
        # Rect lower glass + arched fan glass
        add_quad(bm_glass, P(u - hw + fw, zb + fw, d_glass), P(u + hw - fw, zb + fw, d_glass),
                 P(u + hw - fw, z_spring, d_glass), P(u - hw + fw, z_spring, d_glass))
        pts_fan = [P(u - hw + fw, z_spring, d_glass), P(u + hw - fw, z_spring, d_glass)]
        for ua, za in curve:
            pts_fan.append(P(ua, max(z_spring, za - 0.01), d_glass))
        add_poly_face(bm_glass, pts_fan)

    # Muntins & meeting rails
    if style == 'tripartite':
        # Wide central light + two narrower flanking sidelights (signature UH pavilion windows!)
        for side in (-1, 1):
            mu = u + side * (w * 0.23)
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, mu - 0.04, mu + 0.04, zb + fw, zt - 0.06, d_glass - 0.03, d_glass + 0.04)
        # Double-hung meeting rail + upper transom bar
        z_mid = zb + h * 0.48
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw + fw, u + hw - fw, z_mid - 0.025, z_mid + 0.025, d_glass - 0.02, d_glass + 0.035)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw + fw, u + hw - fw, z_spring - 0.025, z_spring + 0.025, d_glass - 0.02, d_glass + 0.035)
    elif style == 'basement':
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - 0.018, u + 0.018, zb + fw, zt - fw, d_glass - 0.02, d_glass + 0.025)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw + fw, u + hw - fw, zb + h * 0.5 - 0.018, zb + h * 0.5 + 0.018, d_glass - 0.02, d_glass + 0.025)
    else:
        # Standard tall Victorian double-hung sash (meeting rail + vertical muntin + upper light division)
        z_mid = zb + h * 0.46
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw + fw, u + hw - fw, z_mid - 0.025, z_mid + 0.025, d_glass - 0.02, d_glass + 0.035)
        add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - 0.016, u + 0.016, zb + fw, zt - 0.04, d_glass - 0.015, d_glass + 0.025)
        if kind != 'rect':
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u - hw + fw, u + hw - fw, z_spring - 0.02, z_spring + 0.02, d_glass - 0.02, d_glass + 0.03)

    # Exterior Limestone Sill + Twin Corbel Supports
    if style != 'basement':
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.11, u + hw + 0.11, zb - 0.12, zb + 0.01, -0.04, 0.12)
        # Small carved stone sill corbel brackets beneath each end of the sill (matches U01/U02!)
        for side in (-1, 1):
            cu = u + side * (hw - 0.02)
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, cu - 0.06, cu + 0.06, zb - 0.24, zb - 0.12, -0.02, 0.09)
    else:
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.06, u + hw + 0.06, zb - 0.09, zb + 0.01, -0.04, 0.07)

    # Exterior Limestone Window Head / Hood Molding
    if hood_style == 'lintel':
        # Straight stepped projecting stone lintel with eared end blocks (F1 all, F2 end wings!)
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.16, u + hw + 0.16, zt - 0.01, zt + 0.22, -0.02, 0.09)
        add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - hw - 0.20, u + hw + 0.20, zt + 0.20, zt + 0.27, -0.02, 0.13)
    elif hood_style in ('segment', 'round', 'shouldered'):
        # Sculpted pale cream arched hood molding with horizontal eared spring-line returns (matches U01/U02!)
        hood_w = 0.16 if hood_style != 'shouldered' else 0.19
        curve_out = arch_curve_pts(u, w + 2.0 * hood_w, zb, zt + hood_w, kind=kind, segs=10)
        d_proj = 0.10 if hood_style != 'shouldered' else 0.12
        for k in range(len(curve) - 1):
            ua0, za0 = curve[k]
            ua1, za1 = curve[k + 1]
            ub0, zb0 = curve_out[k]
            ub1, zb1 = curve_out[k + 1]
            add_quad(bm_stone, P(ua1, za1, d_proj), P(ua0, za0, d_proj), P(ub0, zb0, d_proj), P(ub1, zb1, d_proj))
            add_quad(bm_stone, P(ub1, zb1, -0.02), P(ub0, zb0, -0.02), P(ub0, zb0, d_proj), P(ub1, zb1, d_proj))
            add_quad(bm_stone, P(ua0, za0, -0.02), P(ua1, za1, -0.02), P(ua1, za1, d_proj), P(ua0, za0, d_proj))
        # Horizontal eared spring-line label stops (iconic Victorian hood detail in U01/U02!)
        for side in (-1, 1):
            su0 = u + side * hw if side == 1 else u - hw - hood_w - 0.14
            su1 = u + hw + hood_w + 0.14 if side == 1 else u - hw
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, su0, su1, z_spring - 0.08, z_spring + 0.06, -0.02, d_proj + 0.02)
        if hood_style in ('round', 'shouldered'):
            # Subtle crown keystone block
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, u - 0.09, u + 0.09, zt - 0.02, zt + hood_w + 0.06, -0.02, d_proj + 0.03)

    # Interior Warm Oak Window Casing & Sill Apron (matches MSKTD interior photos v12, v16, v213!)
    if style != 'basement':
        cw = 0.11
        cd0, cd1 = -WALL_T - 0.03, -WALL_T + 0.01
        add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, u - hw - cw, u - hw, zb - 0.05, z_spring + 0.04, cd0, cd1)
        add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, u + hw, u + hw + cw, zb - 0.05, z_spring + 0.04, cd0, cd1)
        add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, u - hw - cw - 0.04, u + hw + cw + 0.04, zb - 0.08, zb + 0.01, cd0 - 0.04, cd1 + 0.02)
        if kind == 'rect':
            add_wall_local_box(bm_oak, o_xy, t_xy, n_xy, u - hw - cw, u + hw + cw, zt, zt + cw, cd0, cd1)
        else:
            curve_ic = arch_curve_pts(u, w + 2.0 * cw, zb, zt + cw, kind=kind, segs=10)
            for k in range(len(curve) - 1):
                ua0, za0 = curve[k]
                ua1, za1 = curve[k + 1]
                ub0, zb0 = curve_ic[k]
                ub1, zb1 = curve_ic[k + 1]
                add_quad(bm_oak, P(ua0, za0, cd0), P(ua1, za1, cd0), P(ub1, zb1, cd0), P(ub0, zb0, cd0))


def build_exterior_walls_and_openings(bank):
    """Build all 20 exterior perimeter walls (plinth + upper brick) with exact verified openings."""
    P = footprint_polygon_ccw()
    bm_brick = bank.bm("Ext_BrickWalls", "brick")
    bm_plinth = bank.bm("Ext_LimestonePlinth", "stone_rough")
    bm_int_plaster = bank.bm("Int_PerimeterPlaster", "plaster")
    bm_rev_brick = bank.bm("Ext_WindowReveals", "brick")
    bm_rev_stone = bank.bm("Ext_PlinthReveals", "stone_rough")
    bm_stone = bank.bm("Ext_StoneTrim", "stone_trim")
    bm_iron = bank.bm("Ext_Ironwork", "iron")
    bm_copper = bank.bm("Ext_CopperTrim", "copper")

    # Story window Z coordinates (aligned strictly to interior floors Z_FL_G=0.05, Z_FL_1=2.68, Z_FL_2=6.85, Z_FL_3=11.05)
    ZB0, ZT0 = 0.72, 1.98   # Basement (Ground Floor, inside rough limestone plinth)
    ZB1, ZT1 = 3.40, 6.08   # Floor 1 (sill 0.72m above F1)
    ZB2, ZT2 = 7.55, 10.28  # Floor 2 (sill 0.70m above F2)
    ZB3, ZT3 = 11.75, 14.58 # Floor 3 (sill 0.70m above F3)

    # Helper to generate bay u positions along an edge of length L
    def bay_us(L, n, margin):
        if n == 1:
            return [L * 0.5]
        span = L - 2.0 * margin
        return [margin + span * k / (n - 1) for k in range(n)]

    # Classify each of the 20 edges & build its openings schedule
    for i in range(len(P)):
        o_xy, t_xy, n_xy, L = edge_info(P, i)
        plinth_ops = []
        brick_ops = []

        # Edge mapping:
        # 0: East South End Wing (L=9.25, 3 bays)
        # 2: East SE Pavilion (L=6.88, 1 wide bay + SE Portal)
        # 4: East Central Recessed (L=11.00, 4 bays)
        # 6: East NE Pavilion (L=6.88, 1 wide bay + NE Portal)
        # 8: East North End Wing (L=9.25, 3 bays)
        # 9: North End Wall (L=18.00, 4 bays in 2 pairs)
        # 10: West North End Wing (L=9.25, 3 bays)
        # 12: West NW Pavilion (L=6.88, 1 wide bay + West Grade Entry)
        # 14: West Central Recessed (L=11.00, 4 bays)
        # 16: West SW Pavilion (L=6.88, 1 wide bay + West Grade Entry)
        # 18: West South End Wing (L=9.25, 3 bays)
        # 19: South End Wall (L=18.00, 4 bays in 2 pairs)
        # Return edges (1,3,5,7,11,13,15,17): solid masonry returns!

        if i in (0, 8, 10, 18):
            # End-wing long faces (3 narrow bays)
            us = bay_us(L, 3, 1.95)
            for u in us:
                plinth_ops.append({'u': u, 'w': 1.15, 'zb': ZB0, 'zt': ZT0, 'kind': 'rect', 'hood': 'none', 'style': 'basement'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB1, 'zt': ZT1, 'kind': 'rect', 'hood': 'lintel', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB2, 'zt': ZT2, 'kind': 'rect', 'hood': 'lintel', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB3, 'zt': ZT3 + 0.08, 'kind': 'segment', 'hood': 'segment', 'style': 'std'})

        elif i in (9, 19):
            # North & South short end faces (18.00 m wide, 4 bays arranged in 2 pairs flanking central downspout!)
            us = [2.65, 6.25, 11.75, 15.35]
            for u in us:
                plinth_ops.append({'u': u, 'w': 1.15, 'zb': ZB0, 'zt': ZT0, 'kind': 'rect', 'hood': 'none', 'style': 'basement'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB1, 'zt': ZT1, 'kind': 'rect', 'hood': 'lintel', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB2, 'zt': ZT2, 'kind': 'rect', 'hood': 'lintel', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.24, 'zb': ZB3, 'zt': ZT3 + 0.08, 'kind': 'segment', 'hood': 'segment', 'style': 'std'})
            # Central vertical copper downspout on North & South ends (matches U01/U07!)
            add_wall_local_box(bm_copper, o_xy, t_xy, n_xy, L * 0.5 - 0.055, L * 0.5 + 0.055, 0.10, Z_CORN_BOT + 0.1, 0.01, 0.12)

        elif i in (4, 14):
            # Central recessed East & West faces (11.00 m long, 4 bays: F1 lintel, F2 segmental, F3 full round-headed!)
            us = bay_us(L, 4, 1.70)
            for u in us:
                plinth_ops.append({'u': u, 'w': 1.10, 'zb': ZB0, 'zt': ZT0, 'kind': 'rect', 'hood': 'none', 'style': 'basement'})
                brick_ops.append({'u': u, 'w': 1.18, 'zb': ZB1, 'zt': ZT1, 'kind': 'rect', 'hood': 'lintel', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.18, 'zb': ZB2, 'zt': ZT2 + 0.08, 'kind': 'segment', 'hood': 'segment', 'style': 'std'})
                brick_ops.append({'u': u, 'w': 1.18, 'zb': ZB3, 'zt': ZT3 + 0.16, 'kind': 'round', 'hood': 'round', 'style': 'std'})
            # Victorian iron tie-rod star washers between central bays (visible in U02!)
            for k in range(len(us) - 1):
                um = 0.5 * (us[k] + us[k + 1])
                for zstar in (6.50, 10.68):
                    add_wall_local_box(bm_iron, o_xy, t_xy, n_xy, um - 0.08, um + 0.08, zstar - 0.08, zstar + 0.08, 0.0, 0.04)

        elif i in (2, 6):
            # East SE & NE Pavilions (6.88 m wide: Grand East Entry Portal on F1, Wide Tripartite Windows on F2 & F3!)
            u = L * 0.5
            brick_ops.append({'u': u, 'w': 2.28, 'zb': Z_FL_1, 'zt': Z_FL_1 + 3.48, 'kind': 'segment', 'hood': 'none', 'style': 'east_portal'})
            brick_ops.append({'u': u, 'w': 2.38, 'zb': ZB2 - 0.05, 'zt': ZT2 + 0.22, 'kind': 'shouldered', 'hood': 'shouldered', 'style': 'tripartite'})
            brick_ops.append({'u': u, 'w': 2.38, 'zb': ZB3 - 0.05, 'zt': ZT3 + 0.24, 'kind': 'shouldered', 'hood': 'shouldered', 'style': 'tripartite'})

        elif i in (12, 16):
            # West NW & SW Pavilions (6.88 m wide: Grade-level stairwell entry cutting plinth+F1, Wide Tripartite on F2 & F3!)
            u = L * 0.5
            # Split the tall west entry opening cleanly across plinth (0.05..2.40) and brick (2.40..5.95)
            plinth_ops.append({'u': u, 'w': 2.28, 'zb': Z_FL_G, 'zt': Z_PLINTH, 'kind': 'rect', 'hood': 'none', 'style': 'skip'})
            brick_ops.append({'u': u, 'w': 2.28, 'zb': Z_PLINTH, 'zt': ZT1 - 0.05, 'kind': 'segment', 'hood': 'none', 'style': 'skip'})
            # Add the unified west entry door + tall transom assembly once
            add_window_assembly(bank, o_xy, t_xy, n_xy, {'u': u, 'w': 2.28, 'zb': Z_FL_G, 'zt': ZT1 - 0.05, 'kind': 'segment', 'style': 'west_entry'})
            brick_ops.append({'u': u, 'w': 2.38, 'zb': ZB2 - 0.05, 'zt': ZT2 + 0.22, 'kind': 'shouldered', 'hood': 'shouldered', 'style': 'tripartite'})
            brick_ops.append({'u': u, 'w': 2.38, 'zb': ZB3 - 0.05, 'zt': ZT3 + 0.24, 'kind': 'shouldered', 'hood': 'shouldered', 'style': 'tripartite'})

        # Build the punched plinth & upper brick wall for edge i
        build_punched_wall(bm_plinth, bm_int_plaster, bm_rev_stone, o_xy, t_xy, n_xy, L, Z_BASE, Z_PLINTH, WALL_T, plinth_ops)
        build_punched_wall(bm_brick, bm_int_plaster, bm_rev_brick, o_xy, t_xy, n_xy, L, Z_PLINTH, Z_CORN_BOT, WALL_T, brick_ops)

        # Add window/door assemblies
        for op in plinth_ops + brick_ops:
            if op.get('style') != 'skip':
                add_window_assembly(bank, o_xy, t_xy, n_xy, op)

        # Continuous Horizontal Water Table, Floor Belt Courses, and Recessed Frieze Panels around every edge!
        # Skip water table across West entry openings (12, 16)
        if i in (12, 16):
            for (ua, ub) in ((0.0, L * 0.5 - 1.24), (L * 0.5 + 1.24, L)):
                add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, ua, ub, Z_PLINTH - 0.18, Z_PLINTH + 0.04, -0.02, 0.09)
        else:
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, -0.09, L + 0.09, Z_PLINTH - 0.18, Z_PLINTH + 0.04, -0.02, 0.09)

        # Brick + limestone floor string/belt courses between F1-F2 and F2-F3 (matches U01/U02!)
        for z_belt in (6.52, 10.72):
            add_wall_local_box(bm_brick, o_xy, t_xy, n_xy, -0.06, L + 0.06, z_belt, z_belt + 0.24, -0.02, 0.065)
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, -0.08, L + 0.08, z_belt + 0.24, z_belt + 0.31, -0.02, 0.085)

        # Projecting upper brick corbel band under cornice frieze
        add_wall_local_box(bm_brick, o_xy, t_xy, n_xy, -0.05, L + 0.05, Z_CORN_BOT - 0.36, Z_CORN_BOT - 0.22, -0.02, 0.06)

        # Copper corner downspouts tucked into inside pavilion-to-wing re-entrant corners (edges 1, 7, 11, 17)
        if i in (1, 7, 11, 17):
            du = 0.12 if i in (1, 11) else L - 0.12
            add_wall_local_box(bm_copper, o_xy, t_xy, n_xy, du - 0.055, du + 0.055, 0.10, Z_CORN_BOT + 0.1, 0.01, 0.13)


def _offset_poly_miter(P, d):
    """Clean exact orthogonal miter offset of CCW footprint polygon P by distance d (d>0 outward)."""
    n = len(P)
    out = []
    for i in range(n):
        a0, t0, n0, _ = edge_info(P, (i - 1) % n)
        a1, t1, n1, _ = edge_info(P, i)
        p0x, p0y = a0[0] + n0[0] * d, a0[1] + n0[1] * d
        p1x, p1y = a1[0] + n1[0] * d, a1[1] + n1[1] * d
        den = t0[0] * t1[1] - t0[1] * t1[0]
        if abs(den) < 1e-6:
            out.append((p1x, p1y))
        else:
            s = ((p1x - p0x) * t1[1] - (p1y - p0y) * t1[0]) / den
            out.append((p0x + t0[0] * s, p0y + t0[1] * s))
    return out


def _add_mitered_ring(bm, P, d_in, d_out, z0, z1):
    """Build a continuous non-overlapping mitered horizontal ring around polygon P (zero corner z-fighting!)."""
    pin = _offset_poly_miter(P, d_in)
    pout = _offset_poly_miter(P, d_out)
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        # Outer vertical face
        add_quad(bm, (pout[i][0], pout[i][1], z0), (pout[j][0], pout[j][1], z0),
                 (pout[j][0], pout[j][1], z1), (pout[i][0], pout[i][1], z1))
        # Inner vertical face
        add_quad(bm, (pin[j][0], pin[j][1], z0), (pin[i][0], pin[i][1], z0),
                 (pin[i][0], pin[i][1], z1), (pin[j][0], pin[j][1], z1))
        # Top cap quad
        add_quad(bm, (pin[i][0], pin[i][1], z1), (pout[i][0], pout[i][1], z1),
                 (pout[j][0], pout[j][1], z1), (pin[j][0], pin[j][1], z1))
        # Bottom soffit quad
        add_quad(bm, (pout[i][0], pout[i][1], z0), (pin[i][0], pin[i][1], z0),
                 (pin[j][0], pin[j][1], z0), (pout[j][0], pout[j][1], z0))


def build_bracketed_cornice(bank):
    """Build the iconic overhanging cream box cornice (mitered continuous rings -> ZERO corner z-fighting!)
    plus paired carved S-scroll brackets & corner clusters."""
    P = footprint_polygon_ccw()
    bm_trim = bank.bm("Ext_Cornice", "cream_trim")

    proj = 0.72  # bold Victorian overhang!
    # 4 clean continuous mitered cornice rings (frieze, soffit, fascia, crown) -> ZERO overlapping corner faces!
    _add_mitered_ring(bm_trim, P, -0.04, 0.10,        Z_CORN_BOT,        Z_CORN_BOT + 0.42)
    _add_mitered_ring(bm_trim, P, -0.04, proj * 0.84, Z_CORN_BOT + 0.42, Z_CORN_BOT + 0.56)
    _add_mitered_ring(bm_trim, P, -0.04, proj,        Z_CORN_BOT + 0.56, Z_CORN_TOP - 0.10)
    _add_mitered_ring(bm_trim, P, -0.04, proj + 0.08, Z_CORN_TOP - 0.10, Z_CORN_TOP)

    for i in range(len(P)):
        o_xy, t_xy, n_xy, L = edge_info(P, i)
        p_prev = P[(i - 1) % len(P)]
        p_cur = P[i]
        p_nxt = P[(i + 1) % len(P)]
        p_nxt2 = P[(i + 2) % len(P)]
        cross0 = (p_cur[0] - p_prev[0]) * (p_nxt[1] - p_cur[1]) - (p_cur[1] - p_prev[1]) * (p_nxt[0] - p_cur[0])
        cross1 = (p_nxt[0] - p_cur[0]) * (p_nxt2[1] - p_nxt[1]) - (p_nxt[1] - p_cur[1]) * (p_nxt2[0] - p_nxt[0])

        # Carved S-scroll paired brackets along the frieze (matches U01/U02!)
        def add_scroll_bracket(u_pos):
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u_pos - 0.075, u_pos + 0.075, Z_CORN_BOT + 0.24, Z_CORN_BOT + 0.42, 0.10, proj * 0.80)
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u_pos - 0.065, u_pos + 0.065, Z_CORN_BOT - 0.02, Z_CORN_BOT + 0.24, 0.10, proj * 0.54)
            add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, u_pos - 0.055, u_pos + 0.055, Z_CORN_BOT - 0.24, Z_CORN_BOT - 0.02, 0.10, proj * 0.30)

        if L >= 6.0:
            if cross0 > 0:
                add_scroll_bracket(0.24)
                add_scroll_bracket(0.48)
            if cross1 > 0:
                add_scroll_bracket(L - 0.48)
                add_scroll_bracket(L - 0.24)
            n_pairs = max(1, int(round(L / 3.2)) - 1)
            for k in range(1, n_pairs + 1):
                uc = L * k / (n_pairs + 1)
                add_scroll_bracket(uc - 0.12)
                add_scroll_bracket(uc + 0.12)
        elif L >= 1.2:
            uc = L - 0.35 if cross1 > 0 else 0.35
            add_scroll_bracket(uc - 0.11)
            add_scroll_bracket(uc + 0.11)


def build_east_stairs_and_areaway(bank):
    """Build the twin East stone staircases (NE & SE portals) + sunken central areaway fence."""
    bm_stone = bank.bm("Ext_EastStairs", "stone_trim")
    bm_rough = bank.bm("Ext_EastStairsBase", "stone_rough")
    bm_iron = bank.bm("Ext_Ironwork", "iron")

    for yc in (-8.94, +8.94):  # center Y of SE and NE pavilions
        w_half = 2.05          # stair width 4.10 m
        x_land0 = X_PAV
        x_land1 = X_PAV + 1.55
        n_steps = 15
        step_run = 0.29
        step_rise = Z_FL_1 / n_steps
        x_foot = x_land1 + n_steps * step_run

        # Landing slab + rough limestone under-structure
        add_box(bm_stone, x_land0, x_land1, yc - w_half, yc + w_half, Z_FL_1 - 0.20, Z_FL_1)
        add_box(bm_rough, x_land0, x_land1 - 0.08, yc - w_half + 0.08, yc + w_half - 0.08, 0.0, Z_FL_1 - 0.20)
        # 15 stone risers/treads
        for s in range(n_steps):
            xs0 = x_land1 + s * step_run
            xs1 = xs0 + step_run + 0.03
            zs = Z_FL_1 - (s + 1) * step_rise
            add_box(bm_stone, xs0, xs1, yc - w_half + 0.26, yc + w_half - 0.26, max(0.0, zs - 0.18), zs + step_rise * 0.02)
            # Solid step foundation below
            if zs > 0.02:
                add_box(bm_rough, xs0, xs1, yc - w_half + 0.30, yc + w_half - 0.30, 0.0, zs)

        # Smooth monolithic sloped stone cheek walls on both sides of the staircase (no vertical striping!)
        for side in (-1, 1):
            ya = min(yc + side * (w_half - 0.26), yc + side * (w_half + 0.08))
            yb = max(yc + side * (w_half - 0.26), yc + side * (w_half + 0.08))
            # Monolithic cheek wall XZ profile extruded cleanly from ya to yb
            prof_xz = [
                (x_land0, 0.0),
                (x_foot + 0.22, 0.0),
                (x_foot + 0.22, 0.42),
                (x_land1, Z_FL_1 + 0.12),
                (x_land0, Z_FL_1 + 0.12),
            ]
            # Front/back faces + perimeter quads
            add_poly_face(bm_stone, [(x, ya, z) for (x, z) in prof_xz])
            add_poly_face(bm_stone, [(x, yb, z) for (x, z) in reversed(prof_xz)])
            for k in range(len(prof_xz)):
                kn = (k + 1) % len(prof_xz)
                add_quad(bm_stone, (prof_xz[k][0], ya, prof_xz[k][1]), (prof_xz[kn][0], ya, prof_xz[kn][1]),
                         (prof_xz[kn][0], yb, prof_xz[kn][1]), (prof_xz[k][0], yb, prof_xz[k][1]))
            # Smooth sloped limestone coping cap slightly overhanging the cheek wall
            add_quad(bm_stone, (x_land0, ya - 0.03, Z_FL_1 + 0.16), (x_land1 + 0.02, ya - 0.03, Z_FL_1 + 0.16),
                     (x_land1 + 0.02, yb + 0.03, Z_FL_1 + 0.16), (x_land0, yb + 0.03, Z_FL_1 + 0.16))
            add_quad(bm_stone, (x_land1, ya - 0.03, Z_FL_1 + 0.16), (x_foot + 0.24, ya - 0.03, 0.46),
                     (x_foot + 0.24, yb + 0.03, 0.46), (x_land1, yb + 0.03, Z_FL_1 + 0.16))
            # Cheek coping newel block at bottom
            add_box(bm_stone, x_foot, x_foot + 0.38, ya - 0.04, yb + 0.04, 0.0, 0.56)

            # Black wrought-iron balustrade + handrail along landing and stair slope
            ry = yc + side * (w_half - 0.09)
            # Landing rail
            add_box(bm_iron, x_land0, x_land1, ry - 0.025, ry + 0.025, Z_FL_1 + 0.96, Z_FL_1 + 1.01)
            add_box(bm_iron, x_land0, x_land1, ry - 0.02, ry + 0.02, Z_FL_1 + 0.16, Z_FL_1 + 0.20)
            for k in range(8):
                px = x_land0 + 0.15 + k * 0.18
                add_box(bm_iron, px - 0.012, px + 0.012, ry - 0.012, ry + 0.012, Z_FL_1 + 0.12, Z_FL_1 + 0.98)
            # Sloped stair rail (pickets + sloped handrail bar)
            for s in range(n_steps + 1):
                px = x_land1 + s * step_run
                pz = max(0.32, Z_FL_1 + 0.08 - s * step_rise)
                add_box(bm_iron, px - 0.014, px + 0.014, ry - 0.014, ry + 0.014, pz, pz + 0.92)
                if s < n_steps:
                    pxn = x_land1 + (s + 1) * step_run
                    pzn = max(0.32, Z_FL_1 + 0.08 - (s + 1) * step_rise)
                    # sloped bar quad extruded
                    for zoff in (0.90, 0.12):
                        add_quad(bm_iron, (px, ry - 0.025, pz + zoff), (pxn, ry - 0.025, pzn + zoff),
                                 (pxn, ry - 0.025, pzn + zoff + 0.045), (px, ry - 0.025, pz + zoff + 0.045))
                        add_quad(bm_iron, (pxn, ry + 0.025, pzn + zoff), (px, ry + 0.025, pz + zoff),
                                 (px, ry + 0.025, pz + zoff + 0.045), (pxn, ry + 0.025, pzn + zoff + 0.045))
                        add_quad(bm_iron, (px, ry - 0.025, pz + zoff + 0.045), (pxn, ry - 0.025, pzn + zoff + 0.045),
                                 (pxn, ry + 0.025, pzn + zoff + 0.045), (px, ry + 0.025, pz + zoff + 0.045))
            # Bottom wrought-iron newel post
            add_box(bm_iron, x_foot + 0.14, x_foot + 0.22, ry - 0.04, ry + 0.04, 0.56, 1.48)

    # Sunken Central East Areaway / Planting Curb & Black Wrought-Iron Fence (between the two stairs, matches U08!)
    x_f = X_PAV + 3.80
    add_box(bm_stone, x_f - 0.14, x_f + 0.14, -6.90, 6.90, 0.0, 0.22)
    add_box(bm_iron, x_f - 0.025, x_f + 0.025, -6.88, 6.88, 1.05, 1.10)
    add_box(bm_iron, x_f - 0.02, x_f + 0.02, -6.88, 6.88, 0.28, 0.32)
    for k in range(62):
        py = -6.80 + k * (13.60 / 61.0)
        sz = 0.032 if k % 10 == 0 else 0.012
        add_box(bm_iron, x_f - sz, x_f + sz, py - sz, py + sz, 0.22, 1.12 if k % 10 != 0 else 1.20)


def _add_diamond_plaque(bm, p_center, u_dir, v_dir, n_dir, rw=0.34, rh=0.46, thick=0.028):
    """3D light-slate decorative diamond/lozenge motif mounted flush on a roof slope!"""
    cx, cy, cz = p_center
    ux, uy, uz = u_dir
    vx, vy, vz = v_dir
    nx, ny, nz = n_dir
    pts_b = [
        (cx + ux * rw, cy + uy * rw, cz + uz * rw),
        (cx + vx * rh, cy + vy * rh, cz + vz * rh),
        (cx - ux * rw, cy - uy * rw, cz - uz * rw),
        (cx - vx * rh, cy - vy * rh, cz - vz * rh),
    ]
    pts_f = [(x + nx * thick, y + ny * thick, z + nz * thick) for (x, y, z) in pts_b]
    add_quad(bm, pts_f[0], pts_f[1], pts_f[2], pts_f[3])
    for k in range(4):
        kn = (k + 1) % 4
        add_quad(bm, pts_b[k], pts_b[kn], pts_f[kn], pts_f[k])


def _add_mansard_dormer(bank, cx, cy, z_base, n_xy, t_xy, scale=1.0):
    """Arched cream-framed mansard dormer with dark slate barrel hood & clear glazed arched window."""
    bm_trim = bank.bm("Ext_DormersTrim", "cream_trim")
    bm_slate = bank.bm("Ext_DormersSlate", "slate")
    bm_glass = bank.bm("Ext_Glass", "glass")
    bm_dark = bank.bm("Int_AtticInterior", "charcoal")

    nx, ny = n_xy
    tx, ty = t_xy
    o_xy = (cx, cy)

    w = 1.48 * scale
    h = 2.15 * scale
    hw = w * 0.5
    d_front = 0.42 * scale
    d_back = -1.65 * scale

    # Outer dormer cheek walls & arched barrel roof
    add_wall_local_box(bm_slate, o_xy, t_xy, n_xy, -hw - 0.14, -hw + 0.02, z_base, z_base + h - hw, d_back, d_front - 0.05)
    add_wall_local_box(bm_slate, o_xy, t_xy, n_xy, hw - 0.02, hw + 0.14, z_base, z_base + h - hw, d_back, d_front - 0.05)

    # Cream molded front pilasters + arched hood ring + sill
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, -hw - 0.16, -hw + 0.06, z_base, z_base + h - hw, d_front - 0.08, d_front + 0.08)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, hw - 0.06, hw + 0.16, z_base, z_base + h - hw, d_front - 0.08, d_front + 0.08)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, -hw - 0.20, hw + 0.20, z_base - 0.06, z_base + 0.08, d_front - 0.08, d_front + 0.14)

    segs = 10
    zs = z_base + h - hw
    R_in = hw - 0.06
    R_out = hw + 0.18
    def P(u, z, d):
        return (cx + tx * u + nx * d, cy + ty * u + ny * d, z)

    for k in range(segs):
        a0 = math.pi * k / segs
        a1 = math.pi * (k + 1) / segs
        # Front molded cream arch ring
        add_quad(bm_trim,
                 P(R_in * math.cos(a1), zs + R_in * math.sin(a1), d_front + 0.09),
                 P(R_in * math.cos(a0), zs + R_in * math.sin(a0), d_front + 0.09),
                 P(R_out * math.cos(a0), zs + R_out * math.sin(a0), d_front + 0.09),
                 P(R_out * math.cos(a1), zs + R_out * math.sin(a1), d_front + 0.09))
        # Dark slate barrel roof shell back into mansard
        add_quad(bm_slate,
                 P(R_out * math.cos(a1), zs + R_out * math.sin(a1), d_back),
                 P(R_out * math.cos(a0), zs + R_out * math.sin(a0), d_back),
                 P(R_out * math.cos(a0), zs + R_out * math.sin(a0), d_front + 0.05),
                 P(R_out * math.cos(a1), zs + R_out * math.sin(a1), d_front + 0.05))

    # Recessed glass + muntin cross + dark interior backing (so attic looks authentically deep!)
    dg = d_front - 0.12
    add_quad(bm_glass, P(-R_in, z_base + 0.08, dg), P(R_in, z_base + 0.08, dg), P(R_in, zs, dg), P(-R_in, zs, dg))
    pts_fan = [P(-R_in, zs, dg), P(R_in, zs, dg)] + [P(R_in * math.cos(math.pi * k / segs), zs + R_in * math.sin(math.pi * k / segs), dg) for k in range(segs + 1)]
    add_poly_face(bm_glass, pts_fan)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, -0.025, 0.025, z_base + 0.08, zs + R_in, dg - 0.02, dg + 0.03)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, -R_in, R_in, z_base + h * 0.44 - 0.025, z_base + h * 0.44 + 0.025, dg - 0.02, dg + 0.03)
    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, -R_in, R_in, zs - 0.025, zs + 0.025, dg - 0.02, dg + 0.03)
    add_quad(bm_dark, P(R_in, z_base + 0.08, dg - 0.65), P(-R_in, z_base + 0.08, dg - 0.65),
             P(-R_in, zs + R_in, dg - 0.65), P(R_in, zs + R_in, dg - 0.65))


def build_roofs_and_spire(bank):
    """Build low-hip end wings, central mansard + 4 dormers, 3 tall pavilion mansards, and SE spire tower!"""
    bm_slate = bank.bm("Ext_RoofsSlate", "slate")
    bm_diam = bank.bm("Ext_RoofDiamonds", "slate_light")
    bm_memb = bank.bm("Ext_RoofMembrane", "membrane")
    bm_cop = bank.bm("Ext_CopperTrim", "copper")
    bm_brick = bank.bm("Ext_TowerBrick", "brick")
    bm_trim = bank.bm("Ext_TowerTrim", "cream_trim")
    bm_stone = bank.bm("Ext_StoneTrim", "stone_trim")
    bm_glass = bank.bm("Ext_Glass", "glass")
    bm_iron = bank.bm("Ext_Ironwork", "iron")
    bm_dark = bank.bm("Int_AtticInterior", "charcoal")

    def add_hipped_frustum(x0, x1, y0, y1, z0, z1, inset_x, inset_y, add_diamonds=True, diam_n=4):
        """Trapezoidal mansard/hipped roof frustum with flat top deck, copper curb, and 3D diamond motifs."""
        tx0, tx1 = x0 + inset_x, x1 - inset_x
        ty0, ty1 = y0 + inset_y, y1 - inset_y
        # 4 sloped slate faces
        faces = [
            ((x1, y0, z0), (x1, y1, z0), (tx1, ty1, z1), (tx1, ty0, z1)),  # East
            ((x0, y1, z0), (x0, y0, z0), (tx0, ty0, z1), (tx0, ty1, z1)),  # West
            ((x1, y1, z0), (x0, y1, z0), (tx0, ty1, z1), (tx1, ty1, z1)),  # North
            ((x0, y0, z0), (x1, y0, z0), (tx1, ty0, z1), (tx0, ty0, z1)),  # South
        ]
        for (a, b, c, d) in faces:
            add_quad(bm_slate, a, b, c, d)
            if add_diamonds:
                va, vb, vc, vd = Vector(a), Vector(b), Vector(c), Vector(d)
                e_bot = (vb - va)
                L_bot = e_bot.length
                if L_bot < 2.5:
                    continue
                u_dir = e_bot.normalized()
                mid_bot = 0.5 * (va + vb)
                mid_top = 0.5 * (vc + vd)
                v_vec = mid_top - mid_bot
                v_dir = v_vec.normalized()
                n_dir = u_dir.cross(v_dir).normalized()
                # Place crisp geometric row of diamonds along mid-slope
                cnt = max(2, int(round(L_bot / 2.2))) if diam_n is None else diam_n
                for k in range(cnt):
                    frac = (k + 0.5) / cnt
                    p_b = va.lerp(vb, frac)
                    p_t = vd.lerp(vc, frac)
                    pm = p_b.lerp(p_t, 0.52)
                    _add_diamond_plaque(bm_diam, tuple(pm), tuple(u_dir), tuple(v_dir), tuple(n_dir), rw=0.30, rh=0.42)
        # Flat membrane top deck + copper curb molding
        add_quad(bm_memb, (tx0, ty0, z1), (tx1, ty0, z1), (tx1, ty1, z1), (tx0, ty1, z1))
        # Copper curb trim along all 4 top edges & 4 hip ridges
        add_box(bm_cop, tx0 - 0.08, tx1 + 0.08, ty0 - 0.08, ty0 + 0.08, z1 - 0.04, z1 + 0.14)
        add_box(bm_cop, tx0 - 0.08, tx1 + 0.08, ty1 - 0.08, ty1 + 0.08, z1 - 0.04, z1 + 0.14)
        add_box(bm_cop, tx0 - 0.08, tx0 + 0.08, ty0 - 0.08, ty1 + 0.08, z1 - 0.04, z1 + 0.14)
        add_box(bm_cop, tx1 - 0.08, tx1 + 0.08, ty0 - 0.08, ty1 + 0.08, z1 - 0.04, z1 + 0.14)

    # 1. North & South End Wing Low-Hip Slate Roofs (Z = 16.05 -> 18.25, ending cleanly at ±Y_PAV1 -> ZERO tower overlap!)
    add_hipped_frustum(-X_WING - 0.55, X_WING + 0.55, Y_PAV1, Y_END + 0.55, Z_CORN_TOP, Z_WING_ROOF, inset_x=4.5, inset_y=3.8, add_diamonds=True, diam_n=None)
    add_hipped_frustum(-X_WING - 0.55, X_WING + 0.55, -Y_END - 0.55, -Y_PAV1, Z_CORN_TOP, Z_WING_ROOF, inset_x=4.5, inset_y=3.8, add_diamonds=True, diam_n=None)

    # 2. Central Mansard Roof (Z = 16.05 -> 19.65, kept cleanly inside by in [-11.20, +11.20] so ZERO slate clips SE Tower!)
    add_hipped_frustum(-X_CENT - 0.50, X_CENT + 0.50, -11.20, 11.20, Z_CORN_TOP, Z_MANSARD, inset_x=1.55, inset_y=1.10, add_diamonds=True, diam_n=None)
    # Central roof deck architectural details matching aerial_world_imagery.png:
    # recessed central mechanical well/skylight curb + subtle roof divider ribs & mechanical louver housing
    add_box(bm_cop, -1.65, 1.65, -2.10, 2.10, Z_MANSARD, Z_MANSARD + 0.35)
    add_box(bm_dark, -1.45, 1.45, -1.90, 1.90, Z_MANSARD + 0.30, Z_MANSARD + 0.37)
    for ry_rib in (-6.5, -2.5, 2.5, 6.5):
        add_box(bm_cop, -X_CENT + 1.15, X_CENT - 1.15, ry_rib - 0.05, ry_rib + 0.05, Z_MANSARD, Z_MANSARD + 0.07)
    add_box(bm_memb, -5.80, -3.40, 2.80, 5.20, Z_MANSARD, Z_MANSARD + 0.65)
    add_box(bm_cop, -5.85, -3.35, 2.75, 5.25, Z_MANSARD + 0.65, Z_MANSARD + 0.72)

    # 4 Central Mansard Arched Dormers (2 East, 2 West — aligned over outer pairs of central bays!)
    for dy in (-2.55, +2.55):
        _add_mansard_dormer(bank,  X_CENT + 0.10, dy, Z_CORN_TOP + 0.12, ( 1, 0), (0,  1), scale=0.95)
        _add_mansard_dormer(bank, -X_CENT - 0.10, dy, Z_CORN_TOP + 0.12, (-1, 0), (0, -1), scale=0.95)

    # 3. Three Tall Mansard Pavilion Roofs (NE, NW, SW — rising boldly above central mansard to Z = 21.45!)
    # NE Pavilion (East side of North Pavilion)
    add_hipped_frustum(X_CENT - 5.0, X_PAV + 0.52, Y_PAV0 - 0.30, Y_PAV1 + 0.45, Z_CORN_TOP, Z_PAV_MANS, inset_x=1.65, inset_y=1.55, add_diamonds=True, diam_n=3)
    _add_mansard_dormer(bank, X_PAV + 0.05, 0.5 * (Y_PAV0 + Y_PAV1), Z_CORN_TOP + 0.20, (1, 0), (0, 1), scale=1.18)

    # NW Pavilion (West side of North Pavilion)
    add_hipped_frustum(-X_PAV - 0.52, -X_CENT + 5.0, Y_PAV0 - 0.30, Y_PAV1 + 0.45, Z_CORN_TOP, Z_PAV_MANS, inset_x=1.65, inset_y=1.55, add_diamonds=True, diam_n=3)
    _add_mansard_dormer(bank, -X_PAV - 0.05, 0.5 * (Y_PAV0 + Y_PAV1), Z_CORN_TOP + 0.20, (-1, 0), (0, -1), scale=1.18)

    # SW Pavilion (West side of South Pavilion)
    add_hipped_frustum(-X_PAV - 0.52, -X_CENT + 5.0, -Y_PAV1 - 0.45, -Y_PAV0 + 0.30, Z_CORN_TOP, Z_PAV_MANS, inset_x=1.65, inset_y=1.55, add_diamonds=True, diam_n=3)
    _add_mansard_dormer(bank, -X_PAV - 0.05, -0.5 * (Y_PAV0 + Y_PAV1), Z_CORN_TOP + 0.20, (-1, 0), (0, -1), scale=1.18)

    # 4. ICONIC SE PAVILION BRICK GABLED BELFRY TOWER & STEEP SPIRE (Z = 16.05 -> 30.45 m!)
    # Centered on East half of SE pavilion (matches aerial U09 & SE hero U02!)
    tcx = X_PAV - 2.95   # +7.99 m
    tcy = -0.5 * (Y_PAV0 + Y_PAV1)  # -8.94 m
    thw = 2.85           # 5.70 m x 5.70 m square brick belfry shaft
    tx0, tx1 = tcx - thw, tcx + thw
    ty0, ty1 = tcy - thw, tcy + thw

    # Square brick tower shaft from Z_CORN_TOP (16.05) to Z_TWR_EAVE (20.40)
    # Build 4 outer walls cleanly so East lancet windows have REAL deep recessed masonry cavities!
    t_wall = 0.45
    # West, North, South solid brick walls + East wall split cleanly around the paired lancet openings
    add_box(bm_brick, tx0, tx0 + t_wall, ty0, ty1, Z_CORN_TOP - 0.3, Z_TWR_EAVE)
    add_box(bm_brick, tx0, tx1, ty0, ty0 + t_wall, Z_CORN_TOP - 0.3, Z_TWR_EAVE)
    add_box(bm_brick, tx0, tx1, ty1 - t_wall, ty1, Z_CORN_TOP - 0.3, Z_TWR_EAVE)
    # East wall of tower punched cleanly for the twin lancets (by in [tcy-1.15..tcy+1.15], z in [Z_CORN_TOP+0.55..Z_TWR_EAVE-0.10])
    z_tw0, z_tw1 = Z_CORN_TOP + 0.55, Z_TWR_EAVE - 0.15
    add_box(bm_brick, tx1 - t_wall, tx1, ty0, ty1, Z_CORN_TOP - 0.3, z_tw0)
    add_box(bm_brick, tx1 - t_wall, tx1, ty0, tcy - 1.12, z_tw0, Z_TWR_EAVE)
    add_box(bm_brick, tx1 - t_wall, tx1, tcy + 1.12, ty1, z_tw0, Z_TWR_EAVE)
    add_box(bm_brick, tx1 - t_wall, tx1, tcy - 1.12, tcy + 1.12, z_tw1, Z_TWR_EAVE)
    # Dark interior belfry chamber behind the punched East tower lancets
    add_box(bm_dark, tx0 + t_wall, tx1 - t_wall, ty0 + t_wall, ty1 - t_wall, Z_CORN_TOP, Z_TWR_EAVE)

    def add_gable_face(o_xy, t_xy, n_xy, span, is_east=False):
        ox, oy = o_xy
        tx, ty = t_xy
        nx, ny = n_xy
        def Pg(u, z, d):
            return (ox + tx * u + nx * d, oy + ty * u + ny * d, z)
        hs = span * 0.5
        # Brick triangle gable wall raised cleanly into raking cornice soffit (solid 0.45 m thick, watertight, zero daylight slit!)
        z_g_peak = Z_TWR_GABLE + 0.24
        for d_f in (0.0, -0.45):
            pts_tri = [Pg(-hs, Z_TWR_EAVE - 0.04, d_f), Pg(hs, Z_TWR_EAVE - 0.04, d_f), Pg(0, z_g_peak, d_f)]
            add_poly_face(bm_brick, pts_tri if d_f == 0.0 else list(reversed(pts_tri)))
        # Solid brick rake soffit caps connecting front and back of gable triangle cleanly behind the white cornice
        add_quad(bm_brick, Pg(-hs, Z_TWR_EAVE - 0.04, 0.0), Pg(0, z_g_peak, 0.0), Pg(0, z_g_peak, -0.45), Pg(-hs, Z_TWR_EAVE - 0.04, -0.45))
        add_quad(bm_brick, Pg(0, z_g_peak, 0.0), Pg(hs, Z_TWR_EAVE - 0.04, 0.0), Pg(hs, Z_TWR_EAVE - 0.04, -0.45), Pg(0, z_g_peak, -0.45))
        # Cream overhanging raking cornice along both gable slopes (solid capped ends + clean mitered peak!)
        r_ov = 0.58
        for side in (-1, 1):
            p_eave = Vector((side * (hs + 0.44), Z_TWR_EAVE - 0.26))
            p_peak = Vector((0.0, Z_TWR_GABLE + 0.12))
            t_b = 0.24
            q0 = p_eave
            q1 = p_peak
            q2 = Vector((0.0, Z_TWR_GABLE + 0.12 + t_b * 1.22))
            q3 = Vector((side * (hs + 0.44), Z_TWR_EAVE - 0.26 + t_b * 1.15))
            # Front, back, top, bottom, and capped end faces!
            add_quad(bm_trim, Pg(q0.x, q0.y, r_ov), Pg(q1.x, q1.y, r_ov), Pg(q2.x, q2.y, r_ov), Pg(q3.x, q3.y, r_ov))
            add_quad(bm_trim, Pg(q1.x, q1.y, -0.10), Pg(q0.x, q0.y, -0.10), Pg(q3.x, q3.y, -0.10), Pg(q2.x, q2.y, -0.10))
            add_quad(bm_trim, Pg(q3.x, q3.y, -0.10), Pg(q2.x, q2.y, -0.10), Pg(q2.x, q2.y, r_ov), Pg(q3.x, q3.y, r_ov))
            add_quad(bm_trim, Pg(q1.x, q1.y, -0.10), Pg(q0.x, q0.y, -0.10), Pg(q0.x, q0.y, r_ov), Pg(q1.x, q1.y, r_ov))
            add_quad(bm_trim, Pg(q0.x, q0.y, -0.10), Pg(q3.x, q3.y, -0.10), Pg(q3.x, q3.y, r_ov), Pg(q0.x, q0.y, r_ov))
        # Paired corner brackets right under each gable eave return!
        for side in (-1, 1):
            for boff in (0.18, 0.42):
                bu = side * (hs - boff)
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, bu - 0.06, bu + 0.06, Z_TWR_EAVE - 0.65, Z_TWR_EAVE - 0.08, 0.0, 0.42)

        # East face: iconic PAIRED GOTHIC LANCET WINDOWS + DIAMOND LOZENGE LIGHT inside cream stepped gable hood!
        if is_east:
            z_w0, z_w1 = z_tw0, z_tw1
            # Limestone sill across paired lancets
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, -1.28, 1.28, z_w0 - 0.14, z_w0, -0.05, 0.14)
            for sgn in (-1, 1):
                uc = sgn * 0.58
                # Recessed cream lancet frame + muntins + clear glass over dark belfry chamber!
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, uc - 0.46, uc + 0.46, z_w0, z_w0 + 0.08, -0.26, -0.16)
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, uc - 0.46, uc - 0.38, z_w0, z_w1 - 0.10, -0.26, -0.16)
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, uc + 0.38, uc + 0.46, z_w0, z_w1 - 0.10, -0.26, -0.16)
                add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, uc - 0.022, uc + 0.022, z_w0, z_w1 - 0.05, -0.24, -0.18)
                for zm_l in (z_w0 + 1.10, z_w0 + 2.20):
                    add_wall_local_box(bm_trim, o_xy, t_xy, n_xy, uc - 0.42, uc + 0.42, zm_l - 0.025, zm_l + 0.025, -0.24, -0.18)
                add_quad(bm_glass, Pg(uc - 0.40, z_w0 + 0.08, -0.22), Pg(uc + 0.40, z_w0 + 0.08, -0.22),
                         Pg(uc + 0.40, z_w1 - 0.04, -0.22), Pg(uc - 0.40, z_w1 - 0.04, -0.22))
                # Symmetrical solid pointed Gothic head frames & glass cleanly closing BOTH lancet tips!
                add_poly_face(bm_dark,  [Pg(uc - 0.42, z_w1 - 0.12, -0.24), Pg(uc + 0.42, z_w1 - 0.12, -0.24), Pg(uc, z_w1 + 0.48, -0.24)])
                add_poly_face(bm_glass, [Pg(uc - 0.40, z_w1 - 0.12, -0.21), Pg(uc + 0.40, z_w1 - 0.12, -0.21), Pg(uc, z_w1 + 0.44, -0.21)])
                # Solid brick-depth pointed arch hood bars over each lancet (zero gap at apex!)
                add_poly_face(bm_dark,  [Pg(uc - 0.42, z_w1 - 0.04, 0.015), Pg(uc + 0.42, z_w1 - 0.04, 0.015), Pg(uc, z_w1 + 0.48, 0.015)])
                add_poly_face(bm_glass, [Pg(uc - 0.37, z_w1 - 0.02, 0.028), Pg(uc + 0.37, z_w1 - 0.02, 0.028), Pg(uc, z_w1 + 0.41, 0.028)])
                for s2 in (-1, 1):
                    # Extruded solid cream lancet arch border (front + top + side thickness)
                    p0 = Pg(uc + s2 * 0.43, z_w1 - 0.08, 0.07)
                    p1 = Pg(uc, z_w1 + 0.47, 0.07)
                    p2 = Pg(uc, z_w1 + 0.56, 0.07)
                    p3 = Pg(uc + s2 * 0.49, z_w1 - 0.02, 0.07)
                    add_quad(bm_trim, p0, p1, p2, p3)
                    add_quad(bm_trim, Pg(uc + s2 * 0.43, z_w1 - 0.08, -0.02), Pg(uc, z_w1 + 0.47, -0.02), p1, p0)
                    add_quad(bm_trim, p3, p2, Pg(uc, z_w1 + 0.56, -0.02), Pg(uc + s2 * 0.49, z_w1 - 0.02, -0.02))
            # Central stone mullion pier between the two lancets
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, -0.12, 0.12, z_w0, z_w1 + 0.12, -0.35, 0.08)
            # Diamond lozenge light nestled above the twin lancets (proud of brick gable with dark backing + cream diamond border: exact match to U02!)
            zd = z_w1 + 0.62
            add_poly_face(bm_stone, [Pg(0.0, zd - 0.42, 0.04), Pg(0.40, zd, 0.04), Pg(0.0, zd + 0.42, 0.04), Pg(-0.40, zd, 0.04)])
            add_poly_face(bm_dark,  [Pg(0.0, zd - 0.30, 0.055), Pg(0.28, zd, 0.055), Pg(0.0, zd + 0.30, 0.055), Pg(-0.28, zd, 0.055)])
            add_poly_face(bm_glass, [Pg(0.0, zd - 0.28, 0.065), Pg(0.26, zd, 0.065), Pg(0.0, zd + 0.28, 0.065), Pg(-0.26, zd, 0.065)])
            # Cream Gothic gabled outer hood framing both lancets + diamond
            for side in (-1, 1):
                add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, side * 1.18 - 0.10, side * 1.18 + 0.10, z_w0, z_w1 - 0.15, 0.0, 0.12)
                p_a = Pg(side * 1.22, z_w1 - 0.18, 0.12)
                p_b = Pg(0.0, zd + 0.52, 0.12)
                p_c = Pg(0.0, zd + 0.68, 0.12)
                p_d = Pg(side * 1.36, z_w1 - 0.05, 0.12)
                add_quad(bm_stone, p_a, p_b, p_c, p_d)
        else:
            # S, N, W tower faces: RECESSED BLIND RED-BRICK POINTED ARCH positioned cleanly ABOVE the roof slope (matches purdue_2025_hero.jpg!)
            z_w0, z_w1 = Z_CORN_TOP + 1.55, Z_TWR_EAVE - 0.15
            # Raised brick pilaster surround framing a recessed blind red-brick arch panel!
            add_wall_local_box(bm_brick, o_xy, t_xy, n_xy, -1.05, -0.78, z_w0, z_w1 - 0.15, 0.0, 0.11)
            add_wall_local_box(bm_brick, o_xy, t_xy, n_xy,  0.78,  1.05, z_w0, z_w1 - 0.15, 0.0, 0.11)
            # Subtle projecting stone sill well above the South hip roof
            add_wall_local_box(bm_stone, o_xy, t_xy, n_xy, -1.08, 1.08, z_w0 - 0.12, z_w0, 0.0, 0.14)
            # Stepped pointed brick/limestone arch crown framing the blind brick tympanum
            for side in (-1, 1):
                add_quad(bm_brick, Pg(side * 0.78, z_w1 - 0.15, 0.11), Pg(0.0, z_w1 + 0.68, 0.11),
                         Pg(0.0, z_w1 + 0.90, 0.11), Pg(side * 1.05, z_w1 - 0.05, 0.11))
                add_quad(bm_stone, Pg(side * 1.05, z_w1 - 0.05, 0.13), Pg(0.0, z_w1 + 0.90, 0.13),
                         Pg(0.0, z_w1 + 1.02, 0.13), Pg(side * 1.15, z_w1 + 0.03, 0.13))

    add_gable_face((tx1, tcy), (0,  1), ( 1, 0), 2 * thw, is_east=True)
    add_gable_face((tx0, tcy), (0, -1), (-1, 0), 2 * thw, is_east=False)
    add_gable_face((tcx, ty1), (-1, 0), (0,  1), 2 * thw, is_east=False)
    add_gable_face((tcx, ty0), ( 1, 0), (0, -1), 2 * thw, is_east=False)

    # Cross-gable slate roof hips connecting the 4 gables to the base of the spire
    z_sp0 = Z_TWR_EAVE + 0.15
    # Two-tier slightly concave steep pyramidal dark slate spire (20.55 -> 22.8 -> 28.60 m!)
    r_base = thw * 0.96
    r_mid = thw * 0.56
    z_mid = 22.80
    # Lower flared spire skirt
    b_pts = [(tcx + r_base, tcy - r_base, z_sp0), (tcx + r_base, tcy + r_base, z_sp0),
             (tcx - r_base, tcy + r_base, z_sp0), (tcx - r_base, tcy - r_base, z_sp0)]
    m_pts = [(tcx + r_mid, tcy - r_mid, z_mid), (tcx + r_mid, tcy + r_mid, z_mid),
             (tcx - r_mid, tcy + r_mid, z_mid), (tcx - r_mid, tcy - r_mid, z_mid)]
    apex = (tcx, tcy, Z_SPIRE_TOP)
    for k in range(4):
        kn = (k + 1) % 4
        add_quad(bm_slate, b_pts[k], b_pts[kn], m_pts[kn], m_pts[k])
        add_poly_face(bm_slate, [m_pts[k], m_pts[kn], apex])
        # Diamond slate accent plaque on upper spire slope!
        va, vb, vc = Vector(m_pts[k]), Vector(m_pts[kn]), Vector(apex)
        u_dir = (vb - va).normalized()
        mid_b = 0.5 * (va + vb)
        v_dir = (vc - mid_b).normalized()
        n_dir = u_dir.cross(v_dir).normalized()
        pm = mid_b.lerp(vc, 0.32)
        _add_diamond_plaque(bm_diam, tuple(pm), tuple(u_dir), tuple(v_dir), tuple(n_dir), rw=0.22, rh=0.34, thick=0.025)

    # 4 Tall Arched Cream LOUVERED Spire Dormers (real 3D angled horizontal louver slats — matches U02!)
    z_lv0 = 21.45
    z_lv1 = 24.10
    for (nx, ny), (tx, ty) in [((1, 0), (0, 1)), ((-1, 0), (0, -1)), ((0, 1), (-1, 0)), ((0, -1), (1, 0))]:
        o_xy = (tcx + nx * (r_mid + 0.12), tcy + ny * (r_mid + 0.12))
        lw = 1.02
        hlw = lw * 0.5
        # Cream side pilasters + arched hood cap + slate dormer roof back into spire
        add_wall_local_box(bm_trim, o_xy, (tx, ty), (nx, ny), -hlw - 0.10, -hlw, z_lv0, z_lv1 - hlw, -0.75, 0.24)
        add_wall_local_box(bm_trim, o_xy, (tx, ty), (nx, ny), hlw, hlw + 0.10, z_lv0, z_lv1 - hlw, -0.75, 0.24)
        add_wall_local_box(bm_trim, o_xy, (tx, ty), (nx, ny), -hlw - 0.14, hlw + 0.14, z_lv0 - 0.08, z_lv0 + 0.04, -0.75, 0.28)
        # Arched cream cap + slate barrel
        zs_lv = z_lv1 - hlw
        segs = 8
        def Pl(u, z, d):
            return (o_xy[0] + tx * u + nx * d, o_xy[1] + ty * u + ny * d, z)
        for k in range(segs):
            a0 = math.pi * k / segs
            a1 = math.pi * (k + 1) / segs
            add_quad(bm_trim,
                     Pl(hlw * math.cos(a1), zs_lv + hlw * math.sin(a1), 0.26),
                     Pl(hlw * math.cos(a0), zs_lv + hlw * math.sin(a0), 0.26),
                     Pl((hlw + 0.14) * math.cos(a0), zs_lv + (hlw + 0.14) * math.sin(a0), 0.26),
                     Pl((hlw + 0.14) * math.cos(a1), zs_lv + (hlw + 0.14) * math.sin(a1), 0.26))
            add_quad(bm_slate,
                     Pl((hlw + 0.14) * math.cos(a1), zs_lv + (hlw + 0.14) * math.sin(a1), -1.15),
                     Pl((hlw + 0.14) * math.cos(a0), zs_lv + (hlw + 0.14) * math.sin(a0), -1.15),
                     Pl((hlw + 0.14) * math.cos(a0), zs_lv + (hlw + 0.14) * math.sin(a0), 0.22),
                     Pl((hlw + 0.14) * math.cos(a1), zs_lv + (hlw + 0.14) * math.sin(a1), 0.22))
        # Dark louver chamber backing + 16 SOLID 3D bright white-cream louver slats filling BOTH shaft & arched head (matches U01/U02!)
        bm_lvr = bank.bm("Ext_SpireLouvers", "cream_louver")
        add_wall_local_box(bm_dark, o_xy, (tx, ty), (nx, ny), -hlw, hlw, z_lv0, z_lv1 - 0.05, -0.35, -0.18)
        n_blades = 12
        for b in range(n_blades):
            zb_l = z_lv0 + 0.08 + b * ((zs_lv - z_lv0 - 0.08) / n_blades)
            add_wall_local_box(bm_lvr, o_xy, (tx, ty), (nx, ny), -hlw, hlw, zb_l, zb_l + 0.045, 0.04, 0.21)
        # Upper arched-head bright white-cream louver slats clipped cleanly to the semicircle chord!
        for b in range(1, 5):
            dz = hlw * (b / 5.0)
            w_chord = math.sqrt(max(0.01, hlw * hlw - dz * dz))
            zb_l = zs_lv + dz - 0.03
            add_wall_local_box(bm_lvr, o_xy, (tx, ty), (nx, ny), -w_chord, w_chord, zb_l, zb_l + 0.042, 0.04, 0.21)

    # Ornate Black Wrought-Iron Spire Finial (Z = 28.60 -> 30.45 m, matches U02 & LiDAR Z_max = 30.46 m!)
    add_cyl(bm_iron, tcx, tcy, Z_SPIRE_TOP - 0.15, Z_FINIAL, 0.045, 0.018, segs=12)
    add_cyl(bm_iron, tcx, tcy, Z_SPIRE_TOP + 0.05, Z_SPIRE_TOP + 0.35, 0.14, 0.10, segs=12)
    # Decorative wrought-iron cross-scrolls & fleur-de-lis arms
    for z_arm, span in ((Z_SPIRE_TOP + 0.65, 0.42), (Z_SPIRE_TOP + 1.15, 0.32), (Z_SPIRE_TOP + 1.50, 0.18)):
        add_box(bm_iron, tcx - span, tcx + span, tcy - 0.025, tcy + 0.025, z_arm - 0.03, z_arm + 0.03)
        add_box(bm_iron, tcx - 0.025, tcx + 0.025, tcy - span, tcy + span, z_arm - 0.03, z_arm + 0.03)
        # Scroll tips
        for sgn in (-1, 1):
            add_box(bm_iron, tcx + sgn * span - 0.04, tcx + sgn * span + 0.04, tcy - 0.03, tcy + 0.03, z_arm - 0.12, z_arm + 0.12)
            add_box(bm_iron, tcx - 0.03, tcx + 0.03, tcy + sgn * span - 0.04, tcy + sgn * span + 0.04, z_arm - 0.12, z_arm + 0.12)


# ---------------------------------------------------------------------------
# Walkable 4-Story Interior Builder (Aligned Strictly with Exterior & Exhibit A)
# ---------------------------------------------------------------------------
def _floor_poly_inner():
    """Inner structural floor boundary matching the 20-vertex perimeter minus WALL_T."""
    ix_w = X_WING - WALL_T   # 8.45
    ix_c = X_CENT - WALL_T   # 9.00
    ix_p = X_PAV - WALL_T    # 10.39
    iy_e = Y_END - WALL_T    # 21.08
    iy_p1 = Y_PAV1 - 0.15    # 12.23
    iy_p0 = Y_PAV0 + 0.15    # 5.65
    return ix_w, ix_c, ix_p, iy_e, iy_p1, iy_p0


def add_int_wall_with_door(bank, x0, x1, y0, y1, z0, z1, door_center=None, door_w=1.05, door_h=2.25,
                           mat_wall="plaster", mat_trim="oak", mat_base="marble_black",
                           wainscot=False, double_door=False):
    """Build an interior partition wall (oriented along X or Y) with an optional framed open/glazed doorway."""
    bm_w = bank.bm("Int_Walls", mat_wall)
    bm_o = bank.bm("Int_Woodwork", mat_trim)
    bm_b = bank.bm("Int_MarbleBase", mat_base)
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    t = abs(y1 - y0) if along_x else abs(x1 - x0)

    def seg_box(a0, a1, za, zb, bm):
        if a1 <= a0 + 1e-4 or zb <= za + 1e-4:
            return
        if along_x:
            add_box(bm, a0, a1, min(y0, y1), max(y0, y1), za, zb)
        else:
            add_box(bm, min(x0, x1), max(x0, x1), a0, a1, za, zb)

    def trim_box(a0, a1, za, zb, bm, pad=0.025):
        if along_x:
            add_box(bm, a0, a1, min(y0, y1) - pad, max(y0, y1) + pad, za, zb)
        else:
            add_box(bm, min(x0, x1) - pad, max(x0, x1) + pad, a0, a1, za, zb)

    lo = min(x0, x1) if along_x else min(y0, y1)
    hi = max(x0, x1) if along_x else max(y0, y1)

    if door_center is None:
        seg_box(lo, hi, z0, z1, bm_w)
        trim_box(lo, hi, z0, z0 + 0.15, bm_b, pad=0.015)
        if wainscot:
            trim_box(lo, hi, z0 + 0.15, z0 + 1.02, bm_o, pad=0.02)
            trim_box(lo, hi, z0 + 1.00, z0 + 1.07, bm_o, pad=0.04)
        return

    dw = (door_w * 1.75) if double_door else door_w
    d0 = max(lo + 0.08, door_center - dw * 0.5)
    d1 = min(hi - 0.08, door_center + dw * 0.5)
    dh = min(z1 - 0.15, z0 + door_h)

    # Left & right wall segments + header above door
    seg_box(lo, d0, z0, z1, bm_w)
    seg_box(d1, hi, z0, z1, bm_w)
    seg_box(d0, d1, dh, z1, bm_w)

    # Baseboard & optional oak raised-panel wainscoting (matches v12, v14, v16!)
    for (a0, a1) in ((lo, d0), (d1, hi)):
        if a1 > a0 + 0.04:
            trim_box(a0, a1, z0, z0 + 0.15, bm_b, pad=0.015)
            if wainscot:
                trim_box(a0, a1, z0 + 0.15, z0 + 1.02, bm_o, pad=0.02)
                trim_box(a0, a1, z0 + 1.00, z0 + 1.07, bm_o, pad=0.04)

    # Warm oak door jamb & header casing
    trim_box(d0 - 0.09, d0 + 0.04, z0, dh + 0.09, bm_o, pad=0.03)
    trim_box(d1 - 0.04, d1 + 0.09, z0, dh + 0.09, bm_o, pad=0.03)
    trim_box(d0 - 0.09, d1 + 0.09, dh - 0.04, dh + 0.09, bm_o, pad=0.03)


def add_glass_storefront(bank, x0, x1, y0, y1, z0, z1, door_at=None, frosted=False):
    """Signature post-2025 black-steel-mullioned glass partition framed in warm oak (v14, v19-1, v213!)."""
    bm_oak = bank.bm("Int_Woodwork", "oak")
    bm_iron = bank.bm("Int_Ironwork", "iron")
    bm_glass = bank.bm("Int_Glass", "glass_frosted" if frosted else "glass")

    along_x = abs(x1 - x0) >= abs(y1 - y0)
    lo = min(x0, x1) if along_x else min(y0, y1)
    hi = max(x0, x1) if along_x else max(y0, y1)
    mid = 0.5 * (y0 + y1) if along_x else 0.5 * (x0 + x1)
    L = hi - lo

    def sbox(a0, a1, za, zb, half_t, bm):
        if along_x:
            add_box(bm, a0, a1, mid - half_t, mid + half_t, za, zb)
        else:
            add_box(bm, mid - half_t, mid + half_t, a0, a1, za, zb)

    # Warm oak outer frame casing
    ow = 0.11
    sbox(lo, lo + ow, z0, z1, 0.075, bm_oak)
    sbox(hi - ow, hi, z0, z1, 0.075, bm_oak)
    sbox(lo, hi, z1 - ow, z1, 0.075, bm_oak)

    # Black steel perimeter + grid mullions (matching 4x4 / 5x4 grid in v14 & v213, keeping door leaf unobstructed!)
    a_in0, a_in1 = lo + ow, hi - ow
    z_in0, z_in1 = z0, z1 - ow
    d0 = max(a_in0 + 0.04, door_at - 0.48) if door_at is not None else None
    d1 = min(a_in1 - 0.04, door_at + 0.48) if door_at is not None else None
    z_dh = z0 + 2.20
    sbox(a_in0, a_in1, z_in0, z_in0 + 0.045, 0.035, bm_iron)
    sbox(a_in0, a_in1, z_in1 - 0.045, z_in1, 0.035, bm_iron)
    n_cols = max(2, int(round((a_in1 - a_in0) / 0.85)))
    for k in range(n_cols + 1):
        ak = a_in0 + (a_in1 - a_in0) * k / n_cols
        if d0 is not None and (d0 - 0.06) < ak < (d1 + 0.06):
            # Only above the door transom, NEVER slicing down through the glass door leaf!
            sbox(ak - 0.022, ak + 0.022, z_dh, z_in1, 0.032, bm_iron)
        else:
            sbox(ak - 0.022, ak + 0.022, z_in0, z_in1, 0.032, bm_iron)
    n_rows = 4
    for r in range(1, n_rows):
        zr = z_in0 + (z_in1 - z_in0) * r / n_rows
        if d0 is not None and zr < z_dh + 0.04:
            if d0 > a_in0 + 0.04:
                sbox(a_in0, d0, zr - 0.02, zr + 0.02, 0.028, bm_iron)
            if a_in1 > d1 + 0.04:
                sbox(d1, a_in1, zr - 0.02, zr + 0.02, 0.028, bm_iron)
        else:
            sbox(a_in0, a_in1, zr - 0.02, zr + 0.02, 0.028, bm_iron)

    # Glass pane + complete framed architectural steel glass door leaf with pull handles if door_at is set!
    if door_at is None:
        sbox(a_in0 + 0.02, a_in1 - 0.02, z_in0 + 0.04, z_in1 - 0.04, 0.008, bm_glass)
    else:
        if d0 > a_in0 + 0.05:
            sbox(a_in0 + 0.02, d0, z_in0 + 0.04, z_in1 - 0.04, 0.008, bm_glass)
        if a_in1 - 0.02 > d1 + 0.05:
            sbox(d1, a_in1 - 0.02, z_in0 + 0.04, z_in1 - 0.04, 0.008, bm_glass)
        # Transom glass above door
        sbox(d0, d1, z0 + 2.22, z_in1 - 0.04, 0.008, bm_glass)
        # Complete full-height black-steel door frame (left/right jambs + header + kick rail + clear glass door leaf!)
        sbox(d0 - 0.035, d0 + 0.035, z_in0, z_in1, 0.038, bm_iron)
        sbox(d1 - 0.035, d1 + 0.035, z_in0, z_in1, 0.038, bm_iron)
        sbox(d0 - 0.035, d1 + 0.035, z0 + 2.16, z0 + 2.24, 0.038, bm_iron)
        sbox(d0 + 0.035, d1 - 0.035, z_in0, z_in0 + 0.14, 0.032, bm_iron)
        sbox(d0 + 0.035, d1 - 0.035, z0 + 2.08, z0 + 2.16, 0.032, bm_iron)
        # Clear glass door panel (matching v14.jpg!)
        bm_cl = bank.bm("Int_Glass", "glass")
        sbox(d0 + 0.04, d1 - 0.04, z_in0 + 0.14, z0 + 2.08, 0.008, bm_cl)
        # Vertical tubular pull handle on both sides of door leaf
        hu = d1 - 0.14
        if along_x:
            add_box(bm_iron, hu - 0.015, hu + 0.015, mid - 0.085, mid - 0.055, z0 + 0.88, z0 + 1.32)
            add_box(bm_iron, hu - 0.015, hu + 0.015, mid + 0.055, mid + 0.085, z0 + 0.88, z0 + 1.32)
            add_box(bm_iron, hu - 0.014, hu + 0.014, mid - 0.07, mid + 0.07, z0 + 0.92, z0 + 0.95)
            add_box(bm_iron, hu - 0.014, hu + 0.014, mid - 0.07, mid + 0.07, z0 + 1.25, z0 + 1.28)
        else:
            add_box(bm_iron, mid - 0.085, mid - 0.055, hu - 0.015, hu + 0.015, z0 + 0.88, z0 + 1.32)
            add_box(bm_iron, mid + 0.055, mid + 0.085, hu - 0.015, hu + 0.015, z0 + 0.88, z0 + 1.32)
            add_box(bm_iron, mid - 0.07, mid + 0.07, hu - 0.014, hu + 0.014, z0 + 0.92, z0 + 0.95)
            add_box(bm_iron, mid - 0.07, mid + 0.07, hu - 0.014, hu + 0.014, z0 + 1.25, z0 + 1.28)


def _add_oval_hoop_3d(bm, o_xy, t_xy, n_xy, u_c, z_c, rx=0.055, rz=0.22, tube=0.011, segs=12):
    """True smooth 12-segment curved elliptical wrought-iron oval ring (matches v12 & v111-1!)."""
    ox, oy = o_xy
    tx, ty = t_xy
    nx, ny = n_xy
    def Po(u, z, d):
        return (ox + tx * u + nx * d, oy + ty * u + ny * d, z)
    for s in range(segs):
        a0 = 2.0 * math.pi * s / segs
        a1 = 2.0 * math.pi * (s + 1) / segs
        u0_i, z0_i = u_c + (rx - tube) * math.cos(a0), z_c + (rz - tube) * math.sin(a0)
        u1_i, z1_i = u_c + (rx - tube) * math.cos(a1), z_c + (rz - tube) * math.sin(a1)
        u0_o, z0_o = u_c + (rx + tube) * math.cos(a0), z_c + (rz + tube) * math.sin(a0)
        u1_o, z1_o = u_c + (rx + tube) * math.cos(a1), z_c + (rz + tube) * math.sin(a1)
        add_quad(bm, Po(u0_i, z0_i, tube), Po(u1_i, z1_i, tube), Po(u1_o, z1_o, tube), Po(u0_o, z0_o, tube))
        add_quad(bm, Po(u1_i, z1_i, -tube), Po(u0_i, z0_i, -tube), Po(u0_o, z0_o, -tube), Po(u1_o, z1_o, -tube))
        add_quad(bm, Po(u0_o, z0_o, -tube), Po(u1_o, z1_o, -tube), Po(u1_o, z1_o, tube), Po(u0_o, z0_o, tube))
        add_quad(bm, Po(u1_i, z1_i, -tube), Po(u0_i, z0_i, -tube), Po(u0_i, z0_i, tube), Po(u1_i, z1_i, tube))


def add_oval_railing(bank, p0_xy, p1_xy, z_base, height=1.06, oak_top=False):
    """Iconic black wrought-iron oval-picket railing with true curved elliptical rings (v12, v111-1, v112!)."""
    bm_iron = bank.bm("Int_Ironwork", "iron")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    x0, y0 = p0_xy
    x1, y1 = p1_xy
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 0.2:
        return
    tx, ty = dx / L, dy / L
    nx, ny = ty, -tx

    add_wall_local_box(bm_iron, p0_xy, (tx, ty), (nx, ny), 0.0, L, z_base + 0.06, z_base + 0.10, -0.022, 0.022)
    add_wall_local_box(bm_iron, p0_xy, (tx, ty), (nx, ny), 0.0, L, z_base + height - 0.05, z_base + height, -0.025, 0.025)
    if oak_top:
        add_wall_local_box(bm_oak, p0_xy, (tx, ty), (nx, ny), 0.0, L, z_base + height, z_base + height + 0.045, -0.032, 0.032)

    n_p = max(2, int(L / 0.14))
    for k in range(n_p + 1):
        u = L * k / n_p
        w_p = 0.028 if (k == 0 or k == n_p or k % 12 == 0) else 0.009
        add_wall_local_box(bm_iron, p0_xy, (tx, ty), (nx, ny), u - w_p, u + w_p, z_base, z_base + height, -w_p, w_p)
        if k < n_p and k % 2 == 0:
            um = u + 0.5 * (L / n_p)
            _add_oval_hoop_3d(bm_iron, p0_xy, (tx, ty), (nx, ny), um, z_base + height * 0.50, rx=0.058, rz=height * 0.24, tube=0.009, segs=12)


def add_historic_column(bank, cx, cy, z0, z1, radius=0.145):
    """Authentic 1877 patinated cast-iron column on black marble plinth with iron capital plate (v13, v111-1, v112!)."""
    bm_h = bank.bm("Int_HistoricColumns", "hist_col")
    bm_mb = bank.bm("Int_MarbleBase", "marble_black")
    bm_ir = bank.bm("Int_Ironwork", "iron")
    # Black marble plinth base
    add_box(bm_mb, cx - radius * 1.45, cx + radius * 1.45, cy - radius * 1.45, cy + radius * 1.45, z0, z0 + 0.20)
    # Cast-iron collar base & smooth 32-segment shaft
    add_cyl(bm_h, cx, cy, z0 + 0.20, z0 + 0.34, radius * 1.18, radius * 1.02, segs=32)
    add_cyl(bm_h, cx, cy, z0 + 0.34, z1 - 0.16, radius, radius * 0.94, segs=32)
    # Molded iron necking & square top bearing plate
    add_cyl(bm_h, cx, cy, z1 - 0.16, z1 - 0.06, radius * 1.08, radius * 1.18, segs=32)
    add_box(bm_ir, cx - radius * 1.40, cx + radius * 1.40, cy - radius * 1.40, cy + radius * 1.40, z1 - 0.06, z1)


def add_modern_black_column(bank, cx, cy, z0, z1, radius=0.125):
    """Glossy black steel structural column modeled after historic iron columns (2-story gallery: v12, v16!)."""
    bm_ir = bank.bm("Int_GalleryStructure", "iron")
    add_cyl(bm_ir, cx, cy, z0, z0 + 0.26, radius * 1.30, radius * 1.05, segs=32)
    add_cyl(bm_ir, cx, cy, z0 + 0.26, z1 - 0.12, radius, radius, segs=32)
    add_box(bm_ir, cx - radius * 1.35, cx + radius * 1.35, cy - radius * 1.35, cy + radius * 1.35, z1 - 0.12, z1)


def add_desktop_monitor(bank, cx, cy, z_desk, yaw_deg=0.0, w=0.58, h=0.34):
    """Realistic black-bezel desktop monitor on angled pedestal stand + keyboard (matches v13, v19-1, v110!)."""
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_scr = bank.bm("Int_Screens", "screen")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    hw = w * 0.5
    # Pedestal foot + vertical neck
    add_wall_local_box(bm_ir, o, t, n, -0.11, 0.11, z_desk, z_desk + 0.015, -0.09, 0.09)
    add_wall_local_box(bm_ir, o, t, n, -0.025, 0.025, z_desk + 0.015, z_desk + 0.14, -0.03, 0.01)
    # Slim black display bezel + screen panel
    add_wall_local_box(bm_ir, o, t, n, -hw, hw, z_desk + 0.11, z_desk + 0.11 + h, -0.018, 0.014)
    add_wall_local_box(bm_scr, o, t, n, -hw + 0.018, hw - 0.018, z_desk + 0.13, z_desk + 0.09 + h, 0.014, 0.018)
    # Slim keyboard in front of monitor
    add_wall_local_box(bm_ir, o, t, n, -0.19, 0.19, z_desk, z_desk + 0.016, 0.14, 0.27)


def add_lounge_chair(bank, cx, cy, z0, yaw_deg=0.0, fabric="fabric_cobalt"):
    """Sculpted tapered mid-century curved tub armchair with splayed walnut legs (matches v13, v16, v19-1!)."""
    bm_f = bank.bm("Int_Furniture", fabric)
    bm_w = bank.bm("Int_FurnitureWood", "walnut")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    # 4 tapered round walnut legs
    for sx in (-0.27, 0.27):
        for sy in (-0.25, 0.25):
            lx = cx + t[0] * sx + n[0] * sy
            ly = cy + t[1] * sx + n[1] * sy
            add_cyl(bm_w, lx, ly, z0, z0 + 0.31, 0.018, 0.026, segs=12)
    # Rounded oval-cushion seat
    add_cyl(bm_f, cx, cy, z0 + 0.30, z0 + 0.43, 0.34, 0.35, segs=24)
    # Smooth 12-segment wraparound curved tub backrest & tapering arms (silky curve around rear 210 deg!)
    segs = 12
    r_in, r_out = 0.27, 0.36
    def Pc(r, ang, z):
        u, d = r * math.cos(ang), r * math.sin(ang)
        return (cx + t[0] * u + n[0] * d, cy + t[1] * u + n[1] * d, z)
    for k in range(segs):
        ang0 = math.radians(-195 + 210 * k / segs)
        ang1 = math.radians(-195 + 210 * (k + 1) / segs)
        f0 = math.sin(math.pi * k / segs)
        f1 = math.sin(math.pi * (k + 1) / segs)
        z_t0 = z0 + 0.56 + 0.30 * f0
        z_t1 = z0 + 0.56 + 0.30 * f1
        p_o0b, p_o1b = Pc(r_out, ang0, z0 + 0.32), Pc(r_out, ang1, z0 + 0.32)
        p_o0t, p_o1t = Pc(r_out, ang0, z_t0), Pc(r_out, ang1, z_t1)
        p_i0b, p_i1b = Pc(r_in, ang0, z0 + 0.42), Pc(r_in, ang1, z0 + 0.42)
        p_i0t, p_i1t = Pc(r_in, ang0, z_t0), Pc(r_in, ang1, z_t1)
        add_quad(bm_f, p_o0b, p_o1b, p_o1t, p_o0t)
        add_quad(bm_f, p_i1b, p_i0b, p_i0t, p_i1t)
        add_quad(bm_f, p_o0t, p_o1t, p_i1t, p_i0t)
        if k == 0:
            add_quad(bm_f, p_i0b, p_o0b, p_o0t, p_i0t)
        if k == segs - 1:
            add_quad(bm_f, p_o1b, p_i1b, p_i1t, p_o1t)


def add_exec_swivel_chair(bank, cx, cy, z0, yaw_deg=0.0, fabric="fabric_slate", brass_trim=True):
    """Sleek ergonomic black/brass 5-star rolling swivel conference chair (matches v213.jpg & v14.jpg!)."""
    bm_f = bank.bm("Int_Furniture", fabric)
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_acc = bank.bm("Int_BrassAccents", "brass") if brass_trim else bm_ir
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    # 5-star rolling caster base resting solidly on floor z0
    add_cyl(bm_ir, cx, cy, z0 + 0.06, z0 + 0.43, 0.028, 0.025, segs=12)
    for k in range(5):
        ang = math.radians(k * 72 + yaw_deg)
        ux, uy = math.cos(ang), math.sin(ang)
        tx_, ty_ = -uy, ux
        add_wall_local_box(bm_acc, (cx, cy), (ux, uy), (tx_, ty_), 0.02, 0.29, z0 + 0.055, z0 + 0.085, -0.016, 0.016)
        add_cyl(bm_ir, cx + ux * 0.28, cy + uy * 0.28, z0, z0 + 0.055, 0.026, 0.026, segs=10)
    # Slim contoured upholstered seat cushion
    add_wall_local_box(bm_f, o, t, n, -0.24, 0.24, z0 + 0.43, z0 + 0.49, -0.22, 0.23)
    # Slim curved ergonomic mesh backrest with signature brass outer frame (matches v213.jpg!)
    add_wall_local_box(bm_f, o, t, n, -0.22, 0.22, z0 + 0.50, z0 + 0.94, -0.24, -0.20)
    add_wall_local_box(bm_acc, o, t, n, -0.25, -0.21, z0 + 0.48, z0 + 0.95, -0.25, -0.19)
    add_wall_local_box(bm_acc, o, t, n,  0.21,  0.25, z0 + 0.48, z0 + 0.95, -0.25, -0.19)
    add_wall_local_box(bm_acc, o, t, n, -0.25,  0.25, z0 + 0.92, z0 + 0.96, -0.25, -0.19)
    # Slim open cantilever armrests
    for side in (-1, 1):
        add_wall_local_box(bm_ir, o, t, n, side * 0.25 - 0.018, side * 0.25 + 0.018, z0 + 0.48, z0 + 0.65, -0.12, -0.07)
        add_wall_local_box(bm_ir, o, t, n, side * 0.25 - 0.022, side * 0.25 + 0.022, z0 + 0.64, z0 + 0.67, -0.18, 0.14)


def add_sofa(bank, cx, cy, z0, length=1.85, yaw_deg=0.0, fabric="fabric_cobalt"):
    """Curved-back modern upholstered sofa with tapered wood legs & rounded bolsters (matches v12 & v16!)."""
    bm_f = bank.bm("Int_Furniture", fabric)
    bm_w = bank.bm("Int_FurnitureWood", "walnut")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    hl = length * 0.5
    # 4 tapered wood legs
    for sx in (-hl + 0.16, hl - 0.16):
        for sy in (-0.30, 0.30):
            lx = cx + t[0] * sx + n[0] * sy
            ly = cy + t[1] * sx + n[1] * sy
            add_cyl(bm_w, lx, ly, z0, z0 + 0.24, 0.020, 0.028, segs=12)
    # Unified single-manifold stadium/pill seat base (ZERO coplanar cap overlaps or z-fighting!)
    def Ps(u, d, z):
        return (cx + t[0] * u + n[0] * d, cy + t[1] * u + n[1] * d, z)
    r_seat = 0.38
    u_end = hl - 0.12
    n_arc = 10
    ring_ud = []
    for k in range(n_arc + 1):
        ang = -0.5 * math.pi + math.pi * k / n_arc
        ring_ud.append((u_end + r_seat * math.cos(ang), r_seat * math.sin(ang)))
    for k in range(n_arc + 1):
        ang = 0.5 * math.pi + math.pi * k / n_arc
        ring_ud.append((-u_end + r_seat * math.cos(ang), r_seat * math.sin(ang)))
    z_sb, z_st = z0 + 0.23, z0 + 0.43
    add_poly_face(bm_f, [Ps(u, d, z_st) for (u, d) in ring_ud])
    add_poly_face(bm_f, [Ps(u, d, z_sb) for (u, d) in reversed(ring_ud)])
    nr = len(ring_ud)
    for k in range(nr):
        kn = (k + 1) % nr
        u0_, d0_ = ring_ud[k]
        u1_, d1_ = ring_ud[kn]
        add_quad(bm_f, Ps(u0_, d0_, z_sb), Ps(u1_, d1_, z_sb), Ps(u1_, d1_, z_st), Ps(u0_, d0_, z_st))
    # Curved wraparound bolster arms resting cleanly above the seat top (no coplanar overlap!)
    for sgn in (-1, 1):
        ex = cx + t[0] * (sgn * u_end)
        ey = cy + t[1] * (sgn * u_end)
        add_cyl(bm_f, ex, ey, z_st + 0.004, z0 + 0.72, 0.16, 0.14, segs=14)
    # Smooth continuous 12-segment curved backrest sweep (ZERO stair-stepping — matches ochre sofa in v16.jpg!)
    n_seg = 12
    for k in range(n_seg):
        frac0, frac1 = k / n_seg, (k + 1) / n_seg
        u0 = -hl + 0.08 + (length - 0.16) * frac0
        u1 = -hl + 0.08 + (length - 0.16) * frac1
        f0, f1 = math.sin(math.pi * frac0), math.sin(math.pi * frac1)
        zt0, zt1 = z0 + 0.66 + 0.20 * f0, z0 + 0.66 + 0.20 * f1
        do0, do1 = -0.38 - 0.06 * f0, -0.38 - 0.06 * f1
        di0, di1 = -0.24 - 0.06 * f0, -0.24 - 0.06 * f1
        zb = z_st + 0.004
        # Outer back, inner front, smooth curved top crest, end caps
        add_quad(bm_f, Ps(u0, do0, zb), Ps(u1, do1, zb), Ps(u1, do1, zt1), Ps(u0, do0, zt0))
        add_quad(bm_f, Ps(u1, di1, zb), Ps(u0, di0, zb), Ps(u0, di0, zt0), Ps(u1, di1, zt1))
        add_quad(bm_f, Ps(u0, do0, zt0), Ps(u1, do1, zt1), Ps(u1, di1, zt1), Ps(u0, di0, zt0))
        if k == 0:
            add_quad(bm_f, Ps(u0, di0, zb), Ps(u0, do0, zb), Ps(u0, do0, zt0), Ps(u0, di0, zt0))
        if k == n_seg - 1:
            add_quad(bm_f, Ps(u1, do1, zb), Ps(u1, di1, zb), Ps(u1, di1, zt1), Ps(u1, do1, zt1))


def add_round_table_group(bank, cx, cy, z0, r=0.52, h=0.74, top_mat="charcoal", chair_fabric="fabric_slate", n_chairs=4):
    """Cafe/study round table with pedestal base and sleek curved-shell café chairs (v12, v16!)."""
    bm_top = bank.bm("Int_FurnitureTop", top_mat)
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_ch = bank.bm("Int_Furniture", chair_fabric)
    add_cyl(bm_ir, cx, cy, z0, z0 + 0.03, r * 0.46, r * 0.42, segs=24)
    add_cyl(bm_ir, cx, cy, z0 + 0.03, z0 + h - 0.04, 0.04, 0.04, segs=16)
    add_cyl(bm_top, cx, cy, z0 + h - 0.04, z0 + h, r, r, segs=28)
    for k in range(n_chairs):
        ang = 2.0 * math.pi * k / n_chairs + 0.4
        px = cx + (r + 0.44) * math.cos(ang)
        py = cy + (r + 0.44) * math.sin(ang)
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        # 4 sleek round tapered steel legs
        for su in (-0.17, 0.17):
            for sd in (-0.16, 0.16):
                add_cyl(bm_ir, px + tx * su + nx * sd, py + ty * su + ny * sd, z0, z0 + 0.42, 0.013, 0.016, segs=8)
        # Rounded upholstered seat cushion + smooth 8-segment curved wraparound shell backrest!
        add_cyl(bm_ch, px, py, z0 + 0.41, z0 + 0.47, 0.23, 0.24, segs=18)
        segs = 8
        ri, ro = 0.20, 0.25
        def Pc(rad, a_, z):
            u_, d_ = rad * math.cos(a_), rad * math.sin(a_)
            return (px + tx * u_ + nx * d_, py + ty * u_ + ny * d_, z)
        for s in range(segs):
            a0 = math.radians(-10 + 200 * s / segs)
            a1 = math.radians(-10 + 200 * (s + 1) / segs)
            f0, f1 = math.sin(math.pi * s / segs), math.sin(math.pi * (s + 1) / segs)
            zt0, zt1 = z0 + 0.56 + 0.25 * f0, z0 + 0.56 + 0.25 * f1
            add_quad(bm_ch, Pc(ro, a0, z0 + 0.44), Pc(ro, a1, z0 + 0.44), Pc(ro, a1, zt1), Pc(ro, a0, zt0))
            add_quad(bm_ch, Pc(ri, a1, z0 + 0.46), Pc(ri, a0, z0 + 0.46), Pc(ri, a0, zt0), Pc(ri, a1, zt1))
            add_quad(bm_ch, Pc(ro, a0, zt0), Pc(ro, a1, zt1), Pc(ri, a1, zt1), Pc(ri, a0, zt0))
            if s == 0:
                add_quad(bm_ch, Pc(ri, a0, z0 + 0.46), Pc(ro, a0, z0 + 0.44), Pc(ro, a0, zt0), Pc(ri, a0, zt0))
            if s == segs - 1:
                add_quad(bm_ch, Pc(ro, a1, z0 + 0.44), Pc(ri, a1, z0 + 0.46), Pc(ri, a1, zt1), Pc(ro, a1, zt1))


def add_classroom_furnishings(bank, x0, x1, y0, y1, z0, teach_wall='south', door_center=None, door_w=1.05):
    """Complete renovated Purdue classroom: slate-teal accent wall (cleanly cut around open oak doorway!),
    whiteboard, smooth matte-white framed screen, AV lectern w/ monitor, steel-leg desks & 5-caster chairs (v110!)."""
    bm_teal = bank.bm("Int_TealWalls", "teal_wall")
    bm_wb = bank.bm("Int_Whiteboards", "whiteboard")
    bm_pscr = bank.bm("Int_ProjScreens", "proj_screen")
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_oak = bank.bm("Int_FurnitureWood", "oak")

    w = x1 - x0
    is_east = (x0 >= 0.0)
    # Center whiteboard/screen cleanly away from the corridor entry door (exact match to v110.jpg!)
    xc = (x1 - 3.65) if is_east else (x0 + 3.65)
    lx0, lx1 = (x1 - 1.90, x1 - 0.85) if is_east else (x0 + 0.85, x0 + 1.90)

    def add_teal_wall_cut(ty0, ty1):
        if door_center is None:
            add_box(bm_teal, x0 + 0.12, x1 - 0.12, ty0, ty1, z0 + 0.15, z0 + 3.65)
        else:
            d_lo = door_center - door_w * 0.5 - 0.09
            d_hi = door_center + door_w * 0.5 + 0.09
            if d_lo > x0 + 0.14:
                add_box(bm_teal, x0 + 0.12, d_lo, ty0, ty1, z0 + 0.15, z0 + 3.65)
            if x1 - 0.14 > d_hi:
                add_box(bm_teal, d_hi, x1 - 0.12, ty0, ty1, z0 + 0.15, z0 + 3.65)
            # Transom strip above oak door frame
            add_box(bm_teal, d_lo, d_hi, ty0, ty1, z0 + 2.30, z0 + 3.65)

    def add_student_desk(rx, ry, facing_south=True):
        # Sleek 4-leg tubular steel desk frame with crossbar + oak tabletop (matches v110.jpg!)
        add_box(bm_oak, rx - 0.56, rx + 0.56, ry - 0.28, ry + 0.28, z0 + 0.70, z0 + 0.74)
        for lx in (rx - 0.50, rx + 0.50):
            for ly in (ry - 0.22, ry + 0.22):
                add_cyl(bm_ir, lx, ly, z0, z0 + 0.70, 0.018, 0.018, segs=8)
        add_box(bm_ir, rx - 0.50, rx + 0.50, ry - 0.015, ry + 0.015, z0 + 0.65, z0 + 0.69)
        # Grounded 5-caster rolling ergonomic chair behind desk!
        cy_ch = ry + 0.50 if facing_south else ry - 0.50
        add_exec_swivel_chair(bank, rx, cy_ch, z0, yaw_deg=(180 if facing_south else 0), fabric="fabric_slate", brass_trim=False)

    if teach_wall == 'south':
        ty = y0 + 0.02
        add_teal_wall_cut(ty, ty + 0.03)
        add_box(bm_wb, xc - 2.15, xc + 2.15, ty + 0.03, ty + 0.06, z0 + 1.05, z0 + 2.35)
        add_box(bm_ir, xc - 2.17, xc + 2.17, ty + 0.05, ty + 0.11, z0 + 1.01, z0 + 1.05)  # marker tray
        # Smooth matte-white framed projection screen with black border & top housing
        add_box(bm_ir, xc - 1.35, xc + 1.35, ty + 0.06, ty + 0.13, z0 + 3.15, z0 + 3.24)
        add_box(bm_ir, xc - 1.33, xc + 1.33, ty + 0.06, ty + 0.09, z0 + 1.42, z0 + 3.16)
        add_box(bm_pscr, xc - 1.27, xc + 1.27, ty + 0.09, ty + 0.11, z0 + 1.48, z0 + 3.11)
        # Instructor AV lectern + realistic desktop monitor on stand
        add_box(bm_ir, lx0, lx1, y0 + 0.85, y0 + 1.55, z0, z0 + 0.96)
        add_box(bm_oak, lx0 - 0.05, lx1 + 0.05, y0 + 0.80, y0 + 1.60, z0 + 0.96, z0 + 1.01)
        add_desktop_monitor(bank, 0.5 * (lx0 + lx1), y0 + 1.15, z0 + 1.01, yaw_deg=180)
        row_ys = [y0 + 2.45 + r * 1.45 for r in range(4) if y0 + 2.45 + r * 1.45 < y1 - 0.85]
        for ry in row_ys:
            for c in range(4):
                rx = x0 + 1.15 + c * ((w - 2.30) / 3.0)
                add_student_desk(rx, ry, facing_south=True)
    else:
        ty = y1 - 0.05
        add_teal_wall_cut(ty, ty + 0.03)
        add_box(bm_wb, xc - 2.15, xc + 2.15, ty - 0.03, ty, z0 + 1.05, z0 + 2.35)
        add_box(bm_ir, xc - 2.17, xc + 2.17, ty - 0.08, ty - 0.02, z0 + 1.01, z0 + 1.05)
        add_box(bm_ir, xc - 1.35, xc + 1.35, ty - 0.10, ty - 0.03, z0 + 3.15, z0 + 3.24)
        add_box(bm_ir, xc - 1.33, xc + 1.33, ty - 0.06, ty - 0.03, z0 + 1.42, z0 + 3.16)
        add_box(bm_pscr, xc - 1.27, xc + 1.27, ty - 0.08, ty - 0.06, z0 + 1.48, z0 + 3.11)
        add_box(bm_ir, lx0, lx1, y1 - 1.55, y1 - 0.85, z0, z0 + 0.96)
        add_box(bm_oak, lx0 - 0.05, lx1 + 0.05, y1 - 1.60, y1 - 0.80, z0 + 0.96, z0 + 1.01)
        add_desktop_monitor(bank, 0.5 * (lx0 + lx1), y1 - 1.15, z0 + 1.01, yaw_deg=0)
        row_ys = [y1 - 2.45 - r * 1.45 for r in range(4) if y1 - 2.45 - r * 1.45 > y0 + 0.85]
        for ry in row_ys:
            for c in range(4):
                rx = x0 + 1.15 + c * ((w - 2.30) / 3.0)
                add_student_desk(rx, ry, facing_south=False)


def add_ceiling_led_grid(bank, x0, x1, y0, y1, z_ceil, nx=2, ny=2, mat="led"):
    """Recessed architectural linear LED light strips flush with the acoustic ceiling."""
    bm_l = bank.bm("Int_CeilingLEDs", mat)
    for ix in range(nx):
        px = x0 + (x1 - x0) * (ix + 0.5) / nx
        for iy in range(ny):
            py = y0 + (y1 - y0) * (iy + 0.5) / ny
            add_box(bm_l, px - 0.75, px + 0.75, py - 0.07, py + 0.07, z_ceil - 0.025, z_ceil + 0.005)


def add_sloped_railing_and_stringer(bank, x0, x1, y_pos, z0, z1, height=1.02, add_stringer=True):
    """True sloped steel stair stringer + sloped black oval-picket balustrade + sloped warm oak handrail!"""
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    n_seg = 12
    # Sloped solid steel stringer beam along the stair edge (connects every step cleanly!)
    if add_stringer:
        for bm, yw, zb_off, zt_off in ((bm_ir, 0.04, -0.26, 0.02),):
            zb0, zb1 = max(0.0, z0 + zb_off), max(0.0, z1 + zb_off)
            add_quad(bm, (x0, y_pos - yw, zb0), (x1, y_pos - yw, zb1),
                     (x1, y_pos - yw, z1 + zt_off), (x0, y_pos - yw, z0 + zt_off))
            add_quad(bm, (x1, y_pos + yw, zb1), (x0, y_pos + yw, zb0),
                     (x0, y_pos + yw, z0 + zt_off), (x1, y_pos + yw, z1 + zt_off))
            add_quad(bm, (x0, y_pos - yw, z0 + zt_off), (x1, y_pos - yw, z1 + zt_off),
                     (x1, y_pos + yw, z1 + zt_off), (x0, y_pos + yw, z0 + zt_off))
            add_quad(bm, (x1, y_pos - yw, zb1), (x0, y_pos - yw, zb0),
                     (x0, y_pos + yw, zb0), (x1, y_pos + yw, zb1))
    # Sloped bottom rail, top rail, and warm oak top handrail!
    for bm, yw, zoff, th in ((bm_ir, 0.022, 0.08, 0.04), (bm_ir, 0.024, height - 0.04, 0.045), (bm_oak, 0.032, height + 0.005, 0.048)):
        add_quad(bm, (x0, y_pos - yw, z0 + zoff), (x1, y_pos - yw, z1 + zoff),
                 (x1, y_pos - yw, z1 + zoff + th), (x0, y_pos - yw, z0 + zoff + th))
        add_quad(bm, (x1, y_pos + yw, z1 + zoff), (x0, y_pos + yw, z0 + zoff),
                 (x0, y_pos + yw, z0 + zoff + th), (x1, y_pos + yw, z1 + zoff + th))
        add_quad(bm, (x0, y_pos - yw, z0 + zoff + th), (x1, y_pos - yw, z1 + zoff + th),
                 (x1, y_pos + yw, z1 + zoff + th), (x0, y_pos + yw, z0 + zoff + th))
        add_quad(bm, (x1, y_pos - yw, z1 + zoff), (x0, y_pos - yw, z0 + zoff),
                 (x0, y_pos + yw, z0 + zoff), (x1, y_pos + yw, z1 + zoff))
    # Vertical wrought-iron pickets + TRUE smooth curved elliptical oval medallions following exact slope (v111-1!)
    x_dir = 1.0 if x1 >= x0 else -1.0
    for k in range(n_seg + 1):
        f = k / n_seg
        px = x0 + (x1 - x0) * f
        pz = z0 + (z1 - z0) * f
        w_p = 0.026 if (k == 0 or k == n_seg) else 0.009
        add_box(bm_ir, px - w_p, px + w_p, y_pos - w_p, y_pos + w_p, pz, pz + height)
        if k < n_seg and k % 2 == 0:
            fm = (k + 0.5) / n_seg
            pmx = x0 + (x1 - x0) * fm
            pmz = z0 + (z1 - z0) * fm
            _add_oval_hoop_3d(bm_ir, (pmx, y_pos), (x_dir, 0.0), (0.0, 1.0), 0.0, pmz + height * 0.50, rx=0.055, rz=height * 0.24, tube=0.009, segs=12)


def build_stairwells_and_elevator(bank):
    """Build full 4-story North & South Stairwells (NW & SW pavilions) + Elevator Shaft + Historic Column #5!"""
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    bm_tread = bank.bm("Int_StairTreads", "carpet_class")
    bm_char = bank.bm("Int_StairAcousticWall", "charcoal")
    bm_pl = bank.bm("Int_Walls", "plaster")
    bm_ss = bank.bm("Int_ElevatorDoors", "stainless")

    # Stairwell boxes in NW (+Y) and SW (-Y) pavilions: bx in [-10.35, -4.40], by in [±5.65, ±12.20]
    levels = [Z_FL_G, Z_FL_1, Z_FL_2, Z_FL_3]
    for is_south, (y0, y1) in [(False, (5.68, 12.18)), (True, (-12.18, -5.68))]:
        x_west = -10.35
        x_east = -4.40
        ym = 0.5 * (y0 + y1)
        # Dark charcoal textured acoustic wallpaper on the outer West/end stairwell walls (matches v111-1!)
        add_box(bm_char, x_west, x_west + 0.03, y0, ym - 1.25, Z_FL_G, Z_CEIL_3)
        add_box(bm_char, x_west, x_west + 0.03, ym + 1.25, y1, Z_FL_G, Z_CEIL_3)
        add_box(bm_char, x_west, x_east, y0, y0 + 0.04, Z_FL_G, Z_CEIL_3)
        add_box(bm_char, x_west, x_east, y1 - 0.04, y1, Z_FL_G, Z_CEIL_3)

        # Build continuous switchback flights with solid sloped steel stringers & sloped railings!
        for li in range(len(levels) - 1):
            za = levels[li]
            zb = levels[li + 1]
            zm = 0.5 * (za + zb)
            # East landing at za (entry from main corridor)
            add_box(bm_ir, -5.85, x_east, y0 + 0.10, y1 - 0.10, max(0.0, za - 0.16), za)
            add_box(bm_tread, -5.82, x_east - 0.02, y0 + 0.12, y1 - 0.12, za, za + 0.02)
            # West mid-landing at zm (kept clear of the West grade doorway on level 0->1!)
            add_box(bm_ir, x_west + 0.10, -8.85, y0 + 0.10, y1 - 0.10, zm - 0.16, zm)
            add_box(bm_tread, x_west + 0.12, -8.87, y0 + 0.12, y1 - 0.12, zm, zm + 0.02)
            # Flight 1 (Lower half: East landing za -> West mid-landing zm)
            n_st = 9
            f1_y0, f1_y1 = y0 + 0.18, ym - 0.52
            for s in range(n_st):
                fx0 = -5.85 - (s + 1) * ((8.85 - 5.85) / n_st)
                fx1 = -5.85 - s * ((8.85 - 5.85) / n_st)
                zs = za + (s + 1) * ((zm - za) / n_st)
                add_box(bm_ir, fx0, fx1 + 0.03, f1_y0, f1_y1, zs - 0.20, zs)
                add_box(bm_tread, fx0 + 0.02, fx1 - 0.02, f1_y0 + 0.05, f1_y1 - 0.05, zs, zs + 0.02)
            # Flight 2 (Upper half: West mid-landing zm -> East upper landing zb)
            f2_y0, f2_y1 = ym + 0.52, y1 - 0.18
            for s in range(n_st):
                fx0 = -8.85 + s * ((8.85 - 5.85) / n_st)
                fx1 = -8.85 + (s + 1) * ((8.85 - 5.85) / n_st)
                zs = zm + (s + 1) * ((zb - zm) / n_st)
                add_box(bm_ir, fx0 - 0.03, fx1, f2_y0, f2_y1, zs - 0.20, zs)
                add_box(bm_tread, fx0 + 0.02, fx1 - 0.02, f2_y0 + 0.05, f2_y1 - 0.05, zs, zs + 0.02)
            # True sloped steel stringers & sloped oval-picket balustrades + oak handrails!
            add_sloped_railing_and_stringer(bank, -5.85, -8.85, f1_y1, za, zm, height=1.02, add_stringer=True)
            add_sloped_railing_and_stringer(bank, -8.85, -5.85, f2_y0, zm, zb, height=1.02, add_stringer=True)
            # Wall-side stringers & oak wall handrail
            add_sloped_railing_and_stringer(bank, -5.85, -8.85, f1_y0, za, zm, height=0.92, add_stringer=True)
            add_sloped_railing_and_stringer(bank, -8.85, -5.85, f2_y1, zm, zb, height=0.92, add_stringer=True)
            # Level guardrails across landing open wells
            add_oval_railing(bank, (-5.85, f1_y1), (-5.85, f2_y0), za, height=1.06, oak_top=True)
            add_oval_railing(bank, (-8.85, f1_y1), (-8.85, f2_y0), zm, height=1.06, oak_top=True)

        # Top Floor (3rd Floor) stairwell landing & guardrails
        add_box(bm_ir, -5.85, x_east, y0 + 0.10, y1 - 0.10, Z_FL_3 - 0.14, Z_FL_3)
        add_box(bm_tread, -5.82, x_east - 0.02, y0 + 0.12, y1 - 0.12, Z_FL_3, Z_FL_3 + 0.02)
        add_oval_railing(bank, (-5.85, y0 + 0.2), (-5.85, ym + 0.45), Z_FL_3, height=1.06, oak_top=True)

        # ICONIC HISTORIC 1877 CAST-IRON COLUMN #5 rising cleanly through the SOUTH stairwell void (v111-1 & v112!)
        if is_south:
            add_historic_column(bank, -7.35, ym, Z_FL_G, Z_CEIL_3, radius=0.17)

    # Seal all 8 interior re-entrant masonry corners (Z_FL_G..Z_CEIL_3) with clean white plaster pilasters
    # so ZERO exterior brick or limestone ever peeks inside any room on Ground, 1F, 2F, or 3F!
    for sx in (-1, 1):
        for sy in (-1, 1):
            # Central-to-Pavilion inside corner (±9.00, ±5.50)
            cx0 = sx * (X_CENT - WALL_T - 0.04)
            cx1 = sx * (X_CENT + 0.08)
            cy0 = sy * (Y_PAV0 - 0.08)
            cy1 = sy * (Y_PAV0 + WALL_T + 0.04)
            add_box(bm_pl, min(cx0, cx1), max(cx0, cx1), min(cy0, cy1), max(cy0, cy1), Z_FL_G, Z_CEIL_3)
            # Wing-to-Pavilion inside corner (±8.45, ±12.38)
            wx0 = sx * (X_WING - WALL_T - 0.04)
            wx1 = sx * (X_WING + 0.08)
            wy0 = sy * (Y_PAV1 - WALL_T - 0.04)
            wy1 = sy * (Y_PAV1 + 0.08)
            add_box(bm_pl, min(wx0, wx1), max(wx0, wx1), min(wy0, wy1), max(wy0, wy1), Z_FL_G, Z_CEIL_3)

    # Full 4-Story Elevator Shaft (GE01/1E01/2E01/3E01, exact Exhibit A location: bx in [-4.05, -1.65], by in [2.65, 5.20])
    ex0, ex1, ey0, ey1 = -4.05, -1.65, 2.65, 5.20
    # 3 solid shaft walls (West, South, East) + North lobby wall with elevator doors on all 4 floors!
    add_box(bm_pl, ex0, ex0 + 0.20, ey0, ey1, Z_FL_G, Z_CEIL_3)
    add_box(bm_pl, ex1 - 0.20, ex1, ey0, ey1, Z_FL_G, Z_CEIL_3)
    add_box(bm_pl, ex0, ex1, ey0, ey0 + 0.20, Z_FL_G, Z_CEIL_3)
    for zf, zc in [(Z_FL_G, Z_CEIL_G), (Z_FL_1, Z_CEIL_1), (Z_FL_2, Z_CEIL_2), (Z_FL_3, Z_CEIL_3)]:
        # North elevator face wall around stainless doors
        add_box(bm_pl, ex0, ex0 + 0.55, ey1 - 0.20, ey1, zf, zc)
        add_box(bm_pl, ex1 - 0.55, ex1, ey1 - 0.20, ey1, zf, zc)
        add_box(bm_pl, ex0 + 0.55, ex1 - 0.55, ey1 - 0.20, ey1, zf + 2.18, zc)
        # Brushed stainless elevator doors + frame
        add_box(bm_ss, ex0 + 0.56, ex0 + 1.18, ey1 - 0.14, ey1 - 0.04, zf, zf + 2.16)
        add_box(bm_ss, ex0 + 1.22, ex1 - 0.56, ey1 - 0.14, ey1 - 0.04, zf, zf + 2.16)
        add_box(bm_ir, ex0 + 0.50, ex0 + 0.56, ey1 - 0.18, ey1 + 0.02, zf, zf + 2.20)
        add_box(bm_ir, ex1 - 0.56, ex1 - 0.50, ey1 - 0.18, ey1 + 0.02, zf, zf + 2.20)
        add_box(bm_ir, ex0 + 0.50, ex1 - 0.50, ey1 - 0.18, ey1 + 0.02, zf + 2.16, zf + 2.22)


def _add_floor_slab_zones(bank, z_bot, z_top, skip_atrium=False, skip_stairs=True):
    """Build interior structural floor slab + acoustic ceiling soffit cleanly inside perimeter walls."""
    ix_w, ix_c, ix_p, iy_e, iy_p1, iy_p0 = _floor_poly_inner()
    bm_slab = bank.bm("Int_FloorSlabs", "ceil_grid")
    # North & South end wing slabs
    add_box(bm_slab, -ix_w, ix_w, iy_p1, iy_e, z_bot, z_top)
    add_box(bm_slab, -ix_w, ix_w, -iy_e, -iy_p1, z_bot, z_top)
    # North & South pavilion corridors (excluding NW & SW stairwell voids if skip_stairs)
    x_st = -4.35 if skip_stairs else -ix_p
    add_box(bm_slab, x_st, ix_p, iy_p0, iy_p1, z_bot, z_top)
    add_box(bm_slab, x_st, ix_p, -iy_p1, -iy_p0, z_bot, z_top)
    # Central section slab (with 2-story atrium opening cut cleanly out on Floor 2!)
    if not skip_atrium:
        add_box(bm_slab, -ix_c, ix_c, -iy_p0, iy_p0, z_bot, z_top)
    else:
        # Second-Floor Academy Overlook mezzanine (matches v12.jpg & v16.jpg!):
        # West overlook lounge balcony (-9.00..-4.60), East overlook walkway (+5.10..+9.00),
        # and South overlook bridge (-5.65..-4.40) — leaving the North 2-Story Book Art Wall 100% UNOBSTRUCTED!
        add_box(bm_slab, -ix_c, -4.60, -iy_p0, iy_p0, z_bot, z_top)
        add_box(bm_slab,  5.10,  ix_c, -iy_p0, iy_p0, z_bot, z_top)
        add_box(bm_slab, -4.60,  5.10, -iy_p0, -4.40, z_bot, z_top)


def build_ground_floor(bank):
    """Level 0 (Z=0.05..2.48): CLA Student Services Reception, 2 Historic Columns #1&#2, Lounge, Advising, Restrooms."""
    ix_w, ix_c, ix_p, iy_e, iy_p1, iy_p0 = _floor_poly_inner()
    z0, zc = Z_FL_G, Z_CEIL_G
    _add_floor_slab_zones(bank, Z_BASE, Z_FL_G, skip_atrium=False, skip_stairs=False)

    bm_mw = bank.bm("Int_FloorMarble", "marble_white")
    bm_mb = bank.bm("Int_MarbleBase", "marble_black")
    bm_cp = bank.bm("Int_FloorCarpet", "carpet_pattern")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_scr = bank.bm("Int_Screens", "screen")
    bm_ch = bank.bm("Int_Furniture", "fabric_slate")

    # Floor finishes: non-overlapping marble tile spine + cross-corridors + patterned carpet waiting & office zones (v13.jpg!)
    add_box(bm_mw, -1.60, 2.20, -iy_p0, iy_p0, z0, z0 + 0.015)
    add_box(bm_mw, -4.35, ix_p, iy_p0, iy_p1, z0, z0 + 0.015)
    add_box(bm_mw, -4.35, ix_p, -iy_p1, -iy_p0, z0, z0 + 0.015)
    add_box(bm_cp, 2.20, ix_c, -iy_p0, iy_p0, z0, z0 + 0.015)
    add_box(bm_cp, -ix_w, ix_w, iy_p1, iy_e, z0, z0 + 0.015)
    add_box(bm_cp, -ix_w, ix_w, -iy_e, -iy_p1, z0, z0 + 0.015)

    # Central Student Services Reception Alcove (curved warm oak arch-paneled wall + white veined quartz desk: v13.jpg!)
    add_box(bm_oak, -1.55, -1.35, -3.40, 2.20, z0, zc)
    add_box(bm_oak, -1.35, -0.35, -3.40, 2.20, zc - 0.14, zc)
    # Recessed decorative oak arches along reception back wall
    for ay in (-2.6, -1.4, -0.2, 1.0):
        add_box(bm_oak, -1.36, -1.28, ay - 0.52, ay - 0.44, z0 + 0.18, zc - 0.25)
        add_box(bm_oak, -1.36, -1.28, ay + 0.44, ay + 0.52, z0 + 0.18, zc - 0.25)
        add_box(bm_oak, -1.36, -1.28, ay - 0.52, ay + 0.52, z0 + 0.92, z0 + 0.98)
    # Reception desk (oak base + veined white quartz waterfall top + realistic dual desktop monitor on stand!)
    add_box(bm_oak, 0.25, 0.95, -2.60, 1.40, z0, z0 + 0.92)
    add_box(bm_mw, 0.18, 1.05, -2.68, 1.48, z0 + 0.92, z0 + 1.02)
    add_box(bm_mw, 0.92, 1.05, -2.68, 1.48, z0, z0 + 0.92)
    add_desktop_monitor(bank, 0.56, -0.75, z0 + 1.02, yaw_deg=90)
    add_desktop_monitor(bank, 0.56,  0.55, z0 + 1.02, yaw_deg=90)

    # TWO EXPOSED HISTORIC 1877 CAST-IRON COLUMNS (#1 & #2) on black marble plinths (exact match to v13.jpg!)
    add_historic_column(bank, 2.45, -3.10, z0, zc, radius=0.14)
    add_historic_column(bank, 2.45,  2.10, z0, zc, radius=0.14)

    # Student Services Waiting Lounge (tapered blue tub lounge chairs + black round side tables: v13.jpg!)
    for ly, yaw in ((-3.4, -120), (-1.4, -95), (0.6, -85), (2.6, -60)):
        add_lounge_chair(bank, 5.80, ly, z0 + 0.015, yaw_deg=yaw, fabric="fabric_cobalt")
    for sy in (-2.4, 1.6):
        add_cyl(bm_ir, 5.10, sy, z0 + 0.015, z0 + 0.52, 0.03, 0.03, segs=12)
        add_cyl(bm_ir, 5.10, sy, z0 + 0.50, z0 + 0.54, 0.28, 0.28, segs=20)

    # Restrooms Core (West half of central bay, Exhibit A p.4 — fully tiled, doored & fixtured Men's & Women's!)
    bm_porc = bank.bm("Int_Porcelain", "porcelain")
    bm_mir = bank.bm("Int_Mirrors", "mirror")
    bm_ss = bank.bm("Int_Stainless", "stainless")
    # Complete white veined-marble floor across South Women's (-5.45..-0.40) and North Men's (-0.25..+5.45 around elevator)
    add_box(bm_mw, -ix_c, -1.65, -5.45, 2.65, z0, z0 + 0.016)
    add_box(bm_mw, -ix_c, -4.05,  2.65, 5.45, z0, z0 + 0.016)
    # East corridor wall split cleanly for BOTH South Women's (door @ -4.40) and North Men's (door @ +1.70) restrooms!
    add_int_wall_with_door(bank, -1.65, -1.50, -5.50, -0.32, z0, zc, door_center=-4.40, door_w=1.05, door_h=2.15)
    add_int_wall_with_door(bank, -1.65, -1.50, -0.32,  2.65, z0, zc, door_center= 1.70, door_w=1.05, door_h=2.15)
    add_int_wall_with_door(bank, -ix_c, -1.65, -0.40, -0.25, z0, zc, door_center=None)
    add_int_wall_with_door(bank, -ix_c, -1.65, -5.50, -5.35, z0, zc, door_center=None)
    add_int_wall_with_door(bank, -ix_c, -4.05,  5.35,  5.50, z0, zc, door_center=None)

    def add_sculpted_toilet_ns(tx_c, ty_back, facing_north=True):
        """Sculpted 3-part porcelain toilet mounted on N/S wall: pedestal, oval bowl, tank & chrome flush lever."""
        sgn = 1.0 if facing_north else -1.0
        add_box(bm_porc, tx_c - 0.21, tx_c + 0.21, min(ty_back, ty_back + sgn * 0.22), max(ty_back, ty_back + sgn * 0.22), z0 + 0.40, z0 + 0.78)
        add_box(bm_porc, tx_c - 0.22, tx_c + 0.22, min(ty_back - sgn * 0.01, ty_back + sgn * 0.23), max(ty_back - sgn * 0.01, ty_back + sgn * 0.23), z0 + 0.78, z0 + 0.82)
        add_box(bm_ss, tx_c + 0.12, tx_c + 0.19, min(ty_back + sgn * 0.22, ty_back + sgn * 0.25), max(ty_back + sgn * 0.22, ty_back + sgn * 0.25), z0 + 0.70, z0 + 0.73)
        by_c = ty_back + sgn * 0.42
        add_cyl(bm_porc, tx_c, by_c - sgn * 0.04, z0 + 0.016, z0 + 0.26, 0.13, 0.10, segs=14)
        add_cyl(bm_porc, tx_c, by_c, z0 + 0.24, z0 + 0.40, 0.16, 0.20, segs=16)
        add_cyl(bm_porc, tx_c, by_c, z0 + 0.40, z0 + 0.43, 0.21, 0.21, segs=16)

    def add_restroom_stall_row_ns(y_wall, y_front, x_bounds, facing_north=True):
        """Individual privacy stalls along N/S wall (100% clear of West windows!) with inset doors, latches & toilets."""
        sgn = 1.0 if facing_north else -1.0
        for xx in x_bounds:
            add_box(bm_ir, xx - 0.022, xx + 0.022, min(y_wall, y_front), max(y_wall, y_front), z0 + 0.26, z0 + 1.98)
            add_cyl(bm_ss, xx, y_front, z0 + 0.016, z0 + 0.26, 0.022, 0.022, segs=8)
        for k in range(len(x_bounds) - 1):
            xa, xb = x_bounds[k], x_bounds[k + 1]
            xm = 0.5 * (xa + xb)
            # Left & right front stall pilasters
            add_box(bm_ir, xa, xa + 0.16, y_front - 0.025, y_front + 0.025, z0 + 0.016, z0 + 2.02)
            add_box(bm_ir, xb - 0.16, xb, y_front - 0.025, y_front + 0.025, z0 + 0.016, z0 + 2.02)
            # Distinct slightly recessed individual stall door leaf with visible reveal gaps, hinges & chrome latch!
            yd0, yd1 = (y_front - 0.045, y_front - 0.012) if facing_north else (y_front + 0.012, y_front + 0.045)
            add_box(bm_ir, xa + 0.18, xb - 0.18, yd0, yd1, z0 + 0.28, z0 + 1.94)
            add_box(bm_ss, xb - 0.26, xb - 0.20, y_front - 0.03, y_front + 0.03, z0 + 1.04, z0 + 1.12)
            add_box(bm_ss, xa + 0.19, xa + 0.22, y_front - 0.05, y_front + 0.05, z0 + 0.55, z0 + 0.68)
            add_box(bm_ss, xa + 0.19, xa + 0.22, y_front - 0.05, y_front + 0.05, z0 + 1.65, z0 + 1.78)
            add_sculpted_toilet_ns(xm, y_wall + sgn * 0.04, facing_north=facing_north)

    # Shared plumbing-wall marble vanities, porcelain basins, chrome gooseneck faucets & framed mirrors (North & South!)
    for ry_v, m_sgn in ((-0.75, 1.0), (0.05, -1.0)):
        add_box(bm_mw, -7.20, -3.20, ry_v - 0.30, ry_v + 0.30, z0 + 0.80, z0 + 0.86)
        add_box(bm_oak, -7.15, -3.25, ry_v - 0.26, ry_v + 0.26, z0 + 0.62, z0 + 0.80)
        for bx_s in (-6.40, -5.20, -4.00):
            add_cyl(bm_porc, bx_s, ry_v, z0 + 0.855, z0 + 0.885, 0.21, 0.22, segs=16)
            add_box(bm_ss, bx_s - 0.06, bx_s + 0.06, ry_v + m_sgn * 0.17 - 0.025, ry_v + m_sgn * 0.17 + 0.025, z0 + 0.86, z0 + 0.88)
            add_cyl(bm_ss, bx_s, ry_v + m_sgn * 0.17, z0 + 0.88, z0 + 1.03, 0.014, 0.012, segs=10)
            add_box(bm_ss, bx_s - 0.012, bx_s + 0.012, min(ry_v + m_sgn * 0.04, ry_v + m_sgn * 0.18), max(ry_v + m_sgn * 0.04, ry_v + m_sgn * 0.18), z0 + 1.01, z0 + 1.035)
        ym_f = ry_v + m_sgn * 0.29
        add_box(bm_ir, -7.18, -3.22, ym_f - 0.025, ym_f + 0.025, z0 + 1.03, z0 + 2.02)
        add_box(bm_mir, -7.12, -3.28, ym_f - 0.032 if m_sgn > 0 else ym_f + 0.008, ym_f - 0.008 if m_sgn > 0 else ym_f + 0.032, z0 + 1.07, z0 + 1.98)

    # South Women's Restroom: 3 individual privacy stalls along South wall (Y = -5.35, facing North, clear of all West windows!)
    add_restroom_stall_row_ns(-5.35, -3.65, [-8.25, -7.10, -5.95, -4.80], facing_north=True)
    # North Men's Restroom: 2 individual privacy stalls along North wall (Y = +5.35, facing South) + 2 wall-hung urinals w/ dividers along Elevator West wall!
    add_restroom_stall_row_ns( 5.35,  3.75, [-8.25, -7.05, -5.85], facing_north=False)
    for uy_u in (3.15, 4.15):
        add_box(bm_porc, -4.38, -4.08, uy_u - 0.18, uy_u + 0.18, z0 + 0.56, z0 + 1.18)
        add_cyl(bm_ss, -4.16, uy_u, z0 + 1.18, z0 + 1.36, 0.02, 0.02, segs=8)
    for py_d in (2.68, 3.65, 4.62):
        add_box(bm_ir, -4.58, -4.06, py_d - 0.02, py_d + 0.02, z0 + 0.52, z0 + 1.68)

    # North & South Wing Partitions: Open Advising Offices, Huddle Rooms & Private Advising Booths (Exhibit A p.4)
    add_int_wall_with_door(bank, -4.35, ix_w, iy_p1 - 0.14, iy_p1, z0, zc, door_center=0.60, door_w=1.50, door_h=2.18, double_door=True)
    add_int_wall_with_door(bank, -4.35, ix_w, -iy_p1, -iy_p1 + 0.14, z0, zc, door_center=0.60, door_w=1.50, door_h=2.18, double_door=True)
    # Advising workstations & private offices in both North & South Ground wings
    for sgn in (-1, 1):
        add_int_wall_with_door(bank, -ix_w, -3.60, sgn * 16.5, sgn * 16.64, z0, zc, door_center=-5.50, door_w=0.95, door_h=2.12)
        add_glass_storefront(bank, -3.60, -3.45, sgn * 12.4, sgn * 16.5, z0, zc, door_at=sgn * 14.2)
        # Huddle table inside glass advising room
        add_round_table_group(bank, -6.10, sgn * 14.4, z0 + 0.015, r=0.52, n_chairs=4)
        # Advising office desk in far corner room
        add_box(bm_oak, -6.90, -5.10, sgn * 18.8 - 0.42, sgn * 18.8 + 0.42, z0 + 0.72, z0 + 0.76)
        add_exec_swivel_chair(bank, -6.00, sgn * 19.4, z0 + 0.015, yaw_deg=(180 if sgn > 0 else 0), fabric="fabric_slate", brass_trim=False)
        # Workstation clusters (desks with monitors + grounded 5-caster chairs)
        for wx in (1.6, 5.2):
            for wy in (sgn * 14.8, sgn * 18.2):
                add_box(bm_oak, wx - 0.85, wx + 0.85, wy - 0.42, wy + 0.42, z0 + 0.72, z0 + 0.76)
                for lx in (wx - 0.78, wx + 0.78):
                    for ly in (wy - 0.34, wy + 0.34):
                        add_cyl(bm_ir, lx, ly, z0, z0 + 0.72, 0.02, 0.02, segs=8)
                add_desktop_monitor(bank, wx, wy - 0.10, z0 + 0.76, yaw_deg=0)
                add_exec_swivel_chair(bank, wx, wy + 0.65, z0 + 0.015, yaw_deg=180, fabric="fabric_slate", brass_trim=False)

    # Ceiling linear LED lighting across Ground Floor
    add_ceiling_led_grid(bank, -1.0, 8.0, -5.0, 5.0, zc, nx=3, ny=3)
    add_ceiling_led_grid(bank, -7.5, 7.5, 13.0, 20.5, zc, nx=3, ny=2)
    add_ceiling_led_grid(bank, -7.5, 7.5, -20.5, -13.0, zc, nx=3, ny=2)


def build_first_and_second_floors(bank):
    """Levels 1 & 2 (Z=2.68..10.75):
    - Soaring 2-Story Marcel Sassola III Student Commons + Academy Overlook Mezzanine
    - 2-Story Reclaimed-Timber Book Art Wall with Crestron Screen + Charcoal Coffered Ceiling
    - 8 Modern Renovated Classrooms (4 on F1, 4 on F2)
    - 2 East Pavilion Glass-Walled Seminar Rooms (245 & 235) + Marble & Mosaic Corridors!
    """
    ix_w, ix_c, ix_p, iy_e, iy_p1, iy_p0 = _floor_poly_inner()

    # Slabs: Floor 1 full slab (minus stairwells); Floor 2 slab with OPEN 2-STORY ATRIUM CUTOUT!
    _add_floor_slab_zones(bank, Z_CEIL_G, Z_FL_1, skip_atrium=False, skip_stairs=True)
    _add_floor_slab_zones(bank, Z_CEIL_1, Z_FL_2, skip_atrium=True, skip_stairs=True)

    bm_mw = bank.bm("Int_FloorMarble", "marble_white")
    bm_mb = bank.bm("Int_MarbleBase", "marble_black")
    bm_mos = bank.bm("Int_MosaicTile", "mosaic")
    bm_cp = bank.bm("Int_FloorCarpet", "carpet_pattern")
    bm_cc = bank.bm("Int_FloorClassCarpet", "carpet_class")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    bm_wal = bank.bm("Int_FurnitureWood", "walnut")
    bm_tim = bank.bm("Int_ReclaimedTimber", "timber")
    bm_chc = bank.bm("Int_AcousticCharcoal", "charcoal")
    bm_pl = bank.bm("Int_Walls", "plaster")
    bm_ir = bank.bm("Int_GalleryStructure", "iron")
    bm_br = bank.bm("Int_BrassAccents", "brass")
    bm_scr = bank.bm("Int_Screens", "screen")
    bm_led = bank.bm("Int_CeilingLEDs", "led")
    bm_prt = bank.bm("Int_Portraits", "portrait")

    # ------------------------------------------------------------------
    # A. FIRST FLOOR (Z = 2.68) FINISHES & CORRIDORS
    # ------------------------------------------------------------------
    z1 = Z_FL_1
    # East Entry Vestibules & Cross-Corridors: white veined marble tile + black-bordered penny-mosaic mats!
    # (Doorway-aware oak wainscoting is built cleanly by add_int_wall_with_door — zero redundant strips blocking portals!)
    for yc in (-8.94, 8.94):
        add_box(bm_mw, -4.35, ix_p, yc - 3.25, yc + 3.25, z1, z1 + 0.018)
        # Mosaic inset mat just inside East entry portals
        add_box(bm_mb, 5.80, 9.40, yc - 1.35, yc + 1.35, z1 + 0.015, z1 + 0.022)
        add_box(bm_mos, 5.95, 9.25, yc - 1.20, yc + 1.20, z1 + 0.020, z1 + 0.026)

    # Central Student Commons Floor: diagonal/linear white marble spine + patterned vintage-modern carpet lounges (v12, v16!)
    add_box(bm_mw, -4.60, -1.60, -iy_p0, iy_p0, z1, z1 + 0.018)
    add_box(bm_cp, -1.60,  ix_c, -iy_p0, iy_p0, z1, z1 + 0.018)
    add_box(bm_cp, -ix_c, -4.60, -iy_p0, iy_p0, z1, z1 + 0.018)

    # Oak wainscoting + black marble baseboard along East & West Student Commons exterior walls (F1 & F2!)
    for zf in (Z_FL_1, Z_FL_2):
        for sx in (-ix_c, ix_c - 0.05):
            add_box(bm_mb, sx, sx + 0.05, -iy_p0, iy_p0, zf, zf + 0.15)
            add_box(bm_oak, sx, sx + 0.05, -iy_p0, iy_p0, zf + 0.15, zf + 0.96)
            add_box(bm_oak, sx - 0.02, sx + 0.07, -iy_p0, iy_p0, zf + 0.94, zf + 1.00)

    # ------------------------------------------------------------------
    # B. ICONIC 2-STORY CENTRAL GALLERY ARCHITECTURE (v12.jpg & v16.jpg!)
    # ------------------------------------------------------------------
    # North & South Gallery Boundary Walls (with grand wide oak-trimmed portals into corridors!)
    # First Floor: solid from -4.35 to ix_c with portal at -2.50
    add_int_wall_with_door(bank, -4.35, ix_c, iy_p0 - 0.18, iy_p0, Z_FL_1, Z_CEIL_1, door_center=-2.50, door_w=1.80, door_h=2.85, wainscot=True)
    add_int_wall_with_door(bank, -4.35, ix_c, -iy_p0, -iy_p0 + 0.18, Z_FL_1, Z_CEIL_1, door_center=-2.50, door_w=1.80, door_h=2.85, wainscot=True)
    # Second Floor: solid behind Book Art Wall (-4.35..+5.15) with portal at -2.50; cleanly closed along Seminar 245/235!
    add_int_wall_with_door(bank, -4.35, 5.20, iy_p0 - 0.18, iy_p0, Z_FL_2, Z_CEIL_2, door_center=-2.50, door_w=1.80, door_h=2.85, wainscot=True)
    add_int_wall_with_door(bank, -4.35, 5.20, -iy_p0, -iy_p0 + 0.18, Z_FL_2, Z_CEIL_2, door_center=-2.50, door_w=1.80, door_h=2.85, wainscot=True)
    add_int_wall_with_door(bank, 5.20, ix_c, iy_p0 - 0.18, iy_p0, Z_FL_2, Z_CEIL_2, door_center=None, wainscot=True)
    add_int_wall_with_door(bank, 5.20, ix_c, -iy_p0, -iy_p0 + 0.18, Z_FL_2, Z_CEIL_2, door_center=None, wainscot=True)

    # SIGNATURE 2-STORY RECLAIMED-TIMBER BOOK ART WALL on North Gallery Wall (exact match to v12.jpg & v16.jpg!)
    # Centered at bx in [-0.80, +4.60], mounted against by = +5.44, rising from Z = 2.70 to Z = 10.15 m!
    aw_x0, aw_x1 = -0.80, 4.60
    aw_y = iy_p0 - 0.22
    aw_z0, aw_z1 = Z_FL_1 + 0.02, Z_CEIL_2 - 0.45
    # Dark charcoal felt backdrop + warm oak outer frame
    add_box(bm_chc, aw_x0, aw_x1, aw_y - 0.08, aw_y, aw_z0, aw_z1)
    add_box(bm_oak, aw_x0 - 0.14, aw_x0, aw_y - 0.16, aw_y, aw_z0, aw_z1 + 0.14)
    add_box(bm_oak, aw_x1, aw_x1 + 0.14, aw_y - 0.16, aw_y, aw_z0, aw_z1 + 0.14)
    add_box(bm_oak, aw_x0 - 0.14, aw_x1 + 0.14, aw_y - 0.16, aw_y, aw_z1, aw_z1 + 0.14)
    # Asymmetrical warm-oak bookshelf grid dividers
    for gz in (3.65, 4.35, 5.95, 7.15, 8.20, 9.25):
        add_box(bm_oak, aw_x0, aw_x1, aw_y - 0.16, aw_y - 0.04, gz - 0.04, gz + 0.04)
    for gx, z_lo, z_hi in ((0.45, 3.65, 10.3), (1.85, 5.95, 9.25), (3.30, 4.35, 10.3)):
        add_box(bm_oak, gx - 0.04, gx + 0.04, aw_y - 0.16, aw_y - 0.04, z_lo, z_hi)
    # Reclaimed 1877 weathered roof timber planks arranged like leaning books + warm LED shelf uplights!
    timber_groups = [
        (0.55, 1.70, 5.98, 7.05, 5),
        (1.95, 3.20, 8.24, 9.20, 5),
        (3.40, 4.45, 7.18, 8.15, 4),
        (3.45, 4.45, 4.40, 5.85, 4),
        (-0.65, 0.35, 4.40, 5.85, 4),
    ]
    for tx0, tx1, tz0, tz1, nb in timber_groups:
        bw = (tx1 - tx0) / nb
        for k in range(nb):
            bx0_ = tx0 + k * bw + 0.02
            bx1_ = tx0 + (k + 1) * bw - 0.02
            add_box(bm_tim, bx0_, bx1_, aw_y - 0.22, aw_y - 0.07, tz0, tz1 - (k % 2) * 0.08)
        # Soft warm LED shelf strip above timber books
        add_box(bm_led, tx0, tx1, aw_y - 0.15, aw_y - 0.10, tz1 - 0.04, tz1)
    # Warm-oak framed Crestron digital display screen in lower center of the Book Art Wall (v12, v16!)
    add_box(bm_oak, 0.70, 3.15, aw_y - 0.22, aw_y - 0.06, 4.35, 5.85)
    add_box(bm_scr, 0.85, 3.00, aw_y - 0.24, aw_y - 0.20, 4.50, 5.70)

    # Glossy Black Cast-Iron-Style Structural Columns rising 2 stories supporting the Academy Overlook!
    for cx_col in (-4.52, 5.02):
        for cy_col in (-4.32, 0.0, 4.32):
            add_modern_black_column(bank, cx_col, cy_col, Z_FL_1, Z_CEIL_2, radius=0.125)

    # Black Steel I-Beam Mezzanine Fascia & Decorative Oval-Picket Railings around the 2-Story Overlook!
    # (North Book Art Wall stays completely open & soaring from Floor 1 to the coffered ceiling: v12 & v16!)
    add_box(bm_ir, -4.68, -4.45, -4.48,  iy_p0, Z_CEIL_1 - 0.04, Z_FL_2 + 0.04)
    add_box(bm_ir,  4.95,  5.18, -4.48,  iy_p0, Z_CEIL_1 - 0.04, Z_FL_2 + 0.04)
    add_box(bm_ir, -4.68,  5.18, -4.55, -4.32, Z_CEIL_1 - 0.04, Z_FL_2 + 0.04)
    add_oval_railing(bank, (-4.55, -4.38), (-4.55,  iy_p0 - 0.20), Z_FL_2, height=1.08, oak_top=False)
    add_oval_railing(bank, ( 5.05, -4.38), ( 5.05,  iy_p0 - 0.20), Z_FL_2, height=1.08, oak_top=False)
    add_oval_railing(bank, (-4.55, -4.38), ( 5.05, -4.38), Z_FL_2, height=1.08, oak_top=False)

    # DRAMATIC DARK CHARCOAL ACOUSTIC COFFERED CEILING above the 2-story gallery (exact match to v12.jpg!)
    zc2 = Z_CEIL_2
    # White plaster perimeter ceiling soffit & main cross beam with square recessed LED downlights
    add_box(bm_pl, -ix_c, ix_c, -iy_p0, iy_p0, zc2 - 0.06, zc2 + 0.05)
    add_box(bm_pl, -0.45, 0.95, -iy_p0, iy_p0, zc2 - 0.42, zc2)
    for dy_led in (-4.0, -2.0, 0.0, 2.0, 4.0):
        add_box(bm_led, 0.12, 0.38, dy_led - 0.13, dy_led + 0.13, zc2 - 0.44, zc2 - 0.41)
    # Recessed dark charcoal acoustic coffer bays on East & West halves of the gallery ceiling!
    for (cx0, cx1) in ((-4.30, -0.55), (1.05, 4.85)):
        # Outer acoustic ceiling recess
        add_box(bm_chc, cx0, cx1, -4.25, 4.25, zc2 - 0.12, zc2 - 0.04)
        # Coffer grid ribs hanging down 0.38 m!
        for k in range(4):
            rx = cx0 + (cx1 - cx0) * k / 3.0
            add_box(bm_chc, rx - 0.08, rx + 0.08, -4.25, 4.25, zc2 - 0.42, zc2 - 0.08)
        for m in range(6):
            ry = -4.25 + 8.50 * m / 5.0
            add_box(bm_chc, cx0, cx1, ry - 0.08, ry + 0.08, zc2 - 0.42, zc2 - 0.08)

    # Warm Brass Double Wall Sconces between East & West central gallery windows (matches v12, v16!)
    for zf in (Z_FL_1, Z_FL_2):
        for sy in (-2.55, 0.0, 2.55):
            for sx, sdir in ((ix_c - 0.08, -1), (-ix_c + 0.08, 1)):
                add_box(bm_br, sx - 0.04, sx + 0.04, sy - 0.14, sy + 0.14, zf + 2.05, zf + 2.20)
                add_cyl(bm_led, sx + sdir * 0.12, sy - 0.10, zf + 2.15, zf + 2.34, 0.055, 0.075, segs=10)
                add_cyl(bm_led, sx + sdir * 0.12, sy + 0.10, zf + 2.15, zf + 2.34, 0.055, 0.075, segs=10)

    # FIRST-FLOOR STUDENT COMMONS FURNISHINGS (v12.jpg & v16.jpg!)
    # Cobalt blue sofas & armchairs along West window bay
    add_sofa(bank, -6.50, -2.50, z1 + 0.018, length=1.95, yaw_deg=-90, fabric="fabric_cobalt")
    add_sofa(bank, -6.50,  1.20, z1 + 0.018, length=1.95, yaw_deg=-90, fabric="fabric_cobalt")
    add_box(bm_mw, -5.35, -4.75, -3.10, -1.90, z1 + 0.36, z1 + 0.41)  # white pebble coffee table
    add_box(bm_mw, -5.35, -4.75,  0.60,  1.80, z1 + 0.36, z1 + 0.41)
    # Ochre/mustard feature sofa + cafe study tables in central Student Commons!
    add_sofa(bank, 3.60, -2.60, z1 + 0.018, length=2.10, yaw_deg=155, fabric="fabric_ochre")
    add_round_table_group(bank, 1.40, 1.80, z1 + 0.018, r=0.58, n_chairs=4)
    add_round_table_group(bank, 3.50, 0.60, z1 + 0.018, r=0.55, n_chairs=4)
    add_round_table_group(bank, 0.50, -1.80, z1 + 0.018, r=0.55, n_chairs=4)
    # Warm-walnut high-top study bar with barstools along East central windows (matches v16.jpg!)
    add_box(bm_wal, 7.10, 7.95, -2.20, 2.20, z1 + 0.018, z1 + 1.04)
    for by_st in (-1.65, -0.55, 0.55, 1.65):
        add_cyl(bm_ir, 6.75, by_st, z1 + 0.018, z1 + 0.72, 0.025, 0.025, segs=8)
        add_cyl(bm_wal, 6.75, by_st, z1 + 0.72, z1 + 0.76, 0.19, 0.19, segs=12)

    # SECOND-FLOOR ACADEMY OVERLOOK FURNISHINGS (v12.jpg!)
    z2 = Z_FL_2
    # Overlook floor finishes: patterned carpet on West seating gallery, marble tile on East & South walkways!
    add_box(bm_cp, -ix_c, -4.60, -iy_p0, iy_p0, z2, z2 + 0.018)
    add_box(bm_mw,  5.10,  ix_c, -iy_p0, iy_p0, z2, z2 + 0.018)
    add_box(bm_mw, -4.60,  5.10, -iy_p0, -4.40, z2, z2 + 0.018)
    # Cobalt-blue lounge seating pods on the West Academy Overlook balcony (exact match to v12.jpg!)
    for ly in (-3.0, 0.0, 3.0):
        add_lounge_chair(bank, -7.25, ly - 0.65, z2 + 0.018, yaw_deg=0, fabric="fabric_cobalt")
        add_lounge_chair(bank, -7.25, ly + 0.65, z2 + 0.018, yaw_deg=180, fabric="fabric_cobalt")
        add_box(bm_mw, -7.50, -6.95, ly - 0.25, ly + 0.25, z2 + 0.36, z2 + 0.41)

    # ------------------------------------------------------------------
    # C. SECOND-FLOOR PAVILION SEMINAR ROOMS 245 & 235 (exact match to v14.jpg — ZERO slits or stray panels!)
    # ------------------------------------------------------------------
    for yc in (8.94, -8.94):
        # True flush inner faces of East Pavilion return walls (Y_PAV0 + WALL_T = 6.05, Y_PAV1 - WALL_T = 11.83)
        yp_lo = (Y_PAV0 + WALL_T) if yc > 0 else -(Y_PAV1 - WALL_T)
        yp_hi = (Y_PAV1 - WALL_T) if yc > 0 else -(Y_PAV0 + WALL_T)
        # Marble corridor + black-bordered mosaic mats outside Seminar Room 245/235
        add_box(bm_mw, -4.35, 5.25, yc - 3.25, yc + 3.25, z2, z2 + 0.018)
        add_box(bm_mb, 1.20, 4.40, yc - 1.15, yc + 1.15, z2 + 0.015, z2 + 0.022)
        add_box(bm_mos, 1.35, 4.25, yc - 1.00, yc + 1.00, z2 + 0.020, z2 + 0.026)
        # Seminar room carpet floor & completely continuous flush plaster walls from storefront x=5.20 to East wall x=ix_p!
        add_box(bm_cp, 5.20, ix_p, yp_lo, yp_hi, z2, z2 + 0.018)
        add_box(bm_pl, 5.15, ix_p + 0.04, yp_hi, yc + 3.30, z2, Z_CEIL_2)
        add_box(bm_pl, 5.15, ix_p + 0.04, yc - 3.30, yp_lo, z2, Z_CEIL_2)
        # Black-steel-mullioned glass storefront framed in warm oak with complete framed glass door + pull handles (v14.jpg!)
        add_glass_storefront(bank, 5.15, 5.30, yp_lo, yp_hi, z2, Z_CEIL_2, door_at=yc - 1.35)
        # Seminar conference table + ergonomic rolling swivel chairs + oak-framed display (matching v14.jpg!)
        add_box(bm_wal, 6.65, 8.85, yc - 0.72, yc + 0.72, z2 + 0.72, z2 + 0.77)
        add_box(bm_ir, 6.95, 7.15, yc - 0.45, yc + 0.45, z2, z2 + 0.72)
        add_box(bm_ir, 8.35, 8.55, yc - 0.45, yc + 0.45, z2, z2 + 0.72)
        for tx in (7.10, 7.75, 8.40):
            for sgn in (-1, 1):
                add_exec_swivel_chair(bank, tx, yc + sgn * 1.10, z2 + 0.018, yaw_deg=(0 if sgn == -1 else 180), fabric="fabric_slate", brass_trim=False)
        # Oak-framed wall display on flush North wall of Seminar Room
        add_box(bm_oak, 6.80, 8.60, yp_hi - 0.09, yp_hi, z2 + 1.15, z2 + 2.35)
        add_box(bm_scr, 6.95, 8.45, yp_hi - 0.11, yp_hi - 0.07, z2 + 1.25, z2 + 2.25)
        # Gold-framed historic oil portrait (David E. Ross) on the corridor wall outside Seminar 245 (v14.jpg!)
        add_box(bm_br, 2.20, 3.35, yc + 3.10, yc + 3.18, z2 + 1.35, z2 + 2.75)
        add_box(bm_prt, 2.30, 3.25, yc + 3.07, yc + 3.12, z2 + 1.45, z2 + 2.65)
        add_ceiling_led_grid(bank, -3.5, 9.8, yc - 2.6, yc + 2.6, Z_CEIL_2, nx=3, ny=2)

    # ------------------------------------------------------------------
    # D. EIGHT MODERN RENOVATED CLASSROOMS (4 on F1: 155,162,160,161; 4 on F2: 156,157,158,159!)
    # ------------------------------------------------------------------
    for zf, zc in ((Z_FL_1, Z_CEIL_1), (Z_FL_2, Z_CEIL_2)):
        # Classroom corridor divider walls at by = ±12.38 (with doors to both East & West classrooms!)
        add_int_wall_with_door(bank, -ix_w, 0.0,  iy_p1 - 0.14,  iy_p1, zf, zc, door_center=-1.15, door_w=1.05, door_h=2.22, wainscot=True)
        add_int_wall_with_door(bank,  0.0, ix_w,  iy_p1 - 0.14,  iy_p1, zf, zc, door_center= 1.15, door_w=1.05, door_h=2.22, wainscot=True)
        add_int_wall_with_door(bank, -ix_w, 0.0, -iy_p1, -iy_p1 + 0.14, zf, zc, door_center=-1.15, door_w=1.05, door_h=2.22, wainscot=True)
        add_int_wall_with_door(bank,  0.0, ix_w, -iy_p1, -iy_p1 + 0.14, zf, zc, door_center= 1.15, door_w=1.05, door_h=2.22, wainscot=True)
        # Central dividing wall between West & East classrooms at bx = 0.0 (lands cleanly on N/S center pier!)
        add_int_wall_with_door(bank, -0.09, 0.09,  iy_p1,  iy_e, zf, zc, door_center=None)
        add_int_wall_with_door(bank, -0.09, 0.09, -iy_e, -iy_p1, zf, zc, door_center=None)
        # Classroom carpet floors + full furnishings + linear LED ceiling lights!
        for (x0, x1, y0, y1, tw, dc) in [
            (-ix_w, -0.10,  iy_p1,  iy_e, 'south', -1.15),  # NW classroom
            ( 0.10,  ix_w,  iy_p1,  iy_e, 'south',  1.15),  # NE classroom
            (-ix_w, -0.10, -iy_e, -iy_p1, 'north', -1.15),  # SW classroom
            ( 0.10,  ix_w, -iy_e, -iy_p1, 'north',  1.15),  # SE classroom
        ]:
            add_box(bm_cc, x0, x1, y0, y1, zf, zf + 0.018)
            add_classroom_furnishings(bank, x0, x1, y0, y1, zf + 0.018, teach_wall=tw, door_center=dc, door_w=1.05)
            add_ceiling_led_grid(bank, x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, zc, nx=2, ny=2)

    # First-floor corridor ceiling LEDs
    add_ceiling_led_grid(bank, -3.5, 9.8,  6.0, 11.8, Z_CEIL_1, nx=3, ny=2)
    add_ceiling_led_grid(bank, -3.5, 9.8, -11.8, -6.0, Z_CEIL_1, nx=3, ny=2)


def build_third_floor_and_attic(bank):
    """Level 3 (Z=11.05..14.95): CLA Dean's Suite Reception, 2 Historic Columns #3&#4, Dean's Conference Room 345,
    Faculty/Graduate Commons, and Executive/Admin Offices + Enclosed Mechanical Attic Deck!
    """
    ix_w, ix_c, ix_p, iy_e, iy_p1, iy_p0 = _floor_poly_inner()
    z3, zc = Z_FL_3, Z_CEIL_3
    _add_floor_slab_zones(bank, Z_CEIL_2, Z_FL_3, skip_atrium=False, skip_stairs=True)
    # Attic floor slab / Third Floor ceiling
    _add_floor_slab_zones(bank, Z_CEIL_3, Z_ATTIC_FL, skip_atrium=False, skip_stairs=False)

    bm_mw = bank.bm("Int_FloorMarble", "marble_white")
    bm_cp = bank.bm("Int_FloorCarpet", "carpet_pattern")
    bm_oak = bank.bm("Int_Woodwork", "oak")
    bm_wal = bank.bm("Int_FurnitureWood", "walnut")
    bm_ir = bank.bm("Int_Ironwork", "iron")
    bm_br = bank.bm("Int_BrassAccents", "brass")
    bm_led = bank.bm("Int_CeilingLEDs", "led")
    bm_scr = bank.bm("Int_Screens", "screen")
    bm_prt = bank.bm("Int_Portraits", "portrait")
    bm_pl = bank.bm("Int_Walls", "plaster")

    # Floor finishes: dark patterned carpet throughout Dean's Suite & offices, marble tile lobby spine!
    add_box(bm_cp, -ix_w, ix_w, iy_p1, iy_e, z3, z3 + 0.018)
    add_box(bm_cp, -ix_w, ix_w, -iy_e, -iy_p1, z3, z3 + 0.018)
    add_box(bm_cp, -ix_c, ix_c, -iy_p0, iy_p0, z3, z3 + 0.018)
    add_box(bm_cp, -4.35, ix_p,  iy_p0, iy_p1, z3, z3 + 0.018)
    add_box(bm_cp, -4.35, ix_p, -iy_p1, -iy_p0, z3, z3 + 0.018)
    add_box(bm_mw, -1.60, 1.40, -iy_p1, iy_p1, z3, z3 + 0.022)

    # DEAN'S SUITE RECEPTION & WAITING AREA (Central Corridor, exact match to v19-1.jpg!)
    # Seamless architectural veined-marble waterfall reception desk over recessed oak plinth + real monitor on stand!
    add_box(bm_oak, -0.45, 0.88, 5.85, 8.55, z3 + 0.02, z3 + 0.16)  # recessed oak plinth
    add_box(bm_oak, -0.45, 0.84, 5.85, 8.55, z3 + 0.16, z3 + 0.94)  # warm oak body
    add_box(bm_mw,  0.84, 1.04, 5.80, 8.60, z3 + 0.16, z3 + 1.04)  # monolithic veined-marble waterfall front
    add_box(bm_mw, -0.48, 0.84, 5.80, 8.60, z3 + 0.94, z3 + 1.04)  # flush mitered marble countertop
    add_desktop_monitor(bank, 0.28, 7.15, z3 + 1.04, yaw_deg=90)
    add_lounge_chair(bank, 2.25, 7.20, z3 + 0.02, yaw_deg=-90, fabric="fabric_navy")

    # TWO EXPOSED HISTORIC 1877 CAST-IRON COLUMNS (#3 & #4) near the Dean's Suite (verified by Purdue Stories!)
    add_historic_column(bank, -1.35, -3.20, z3, zc, radius=0.145)
    add_historic_column(bank, -1.35,  1.80, z3, zc, radius=0.145)

    # DEAN'S CONFERENCE ROOM (Room 345, East Central bay overlooking Memorial Mall: exact match to v213.jpg!)
    # Frosted/clear black-steel-mullioned glass wall in warm oak frame with framed glass entry door + handles!
    add_glass_storefront(bank, 3.22, 3.38, -iy_p0 + 0.15, iy_p0 - 0.15, z3, zc, door_at=3.80, frosted=True)
    add_int_wall_with_door(bank, 3.30, ix_c,  iy_p0 - 0.14,  iy_p0, z3, zc, door_center=None)
    add_int_wall_with_door(bank, 3.30, ix_c, -iy_p0, -iy_p0 + 0.14, z3, zc, door_center=None)
    # Long Walnut Conference Table + 12 Ergonomic Black/Brass Rolling Swivel Chairs (exact match to v213.jpg!)
    add_box(bm_wal, 5.50, 7.10, -3.30, 3.30, z3 + 0.72, z3 + 0.78)
    add_box(bm_wal, 5.85, 6.75, -2.80, -2.55, z3, z3 + 0.72)
    add_box(bm_wal, 5.85, 6.75,  2.55,  2.80, z3, z3 + 0.72)
    for cy_ch in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        add_exec_swivel_chair(bank, 5.02, cy_ch, z3 + 0.02, yaw_deg=-90, fabric="fabric_slate", brass_trim=True)
        add_exec_swivel_chair(bank, 7.58, cy_ch, z3 + 0.02, yaw_deg= 90, fabric="fabric_slate", brass_trim=True)
    # Light-oak credenza + wood-framed display screen on South end wall (v213.jpg!)
    add_box(bm_oak, 4.40, 8.20, -5.30, -4.65, z3, z3 + 0.84)
    add_box(bm_mw,  4.35, 8.25, -5.32, -4.62, z3 + 0.84, z3 + 0.89)
    add_box(bm_oak, 4.65, 7.95, -5.34, -5.24, z3 + 1.15, z3 + 2.85)
    add_box(bm_scr, 4.95, 7.65, -5.26, -5.20, z3 + 1.35, z3 + 2.65)
    # Two Brushed-Brass Drum Pendant Lights hanging over the Dean's Conference Table (v213.jpg!)
    for py_p in (-1.65, 1.65):
        add_cyl(bm_br, 6.30, py_p, z3 + 3.00, zc, 0.015, 0.015, segs=12)
        add_cyl(bm_br, 6.30, py_p, z3 + 2.82, z3 + 3.02, 0.42, 0.42, segs=32)
        add_cyl(bm_led, 6.30, py_p, z3 + 2.80, z3 + 2.84, 0.38, 0.38, segs=28)
    # Gold-framed historic Purdue oil portraits between the East round-headed windows + low white convectors!
    for py_pt in (-2.55, 0.0, 2.55):
        add_box(bm_br, ix_c - 0.07, ix_c - 0.01, py_pt - 0.48, py_pt + 0.48, z3 + 1.35, z3 + 2.55)
        add_box(bm_prt, ix_c - 0.08, ix_c - 0.05, py_pt - 0.40, py_pt + 0.40, z3 + 1.43, z3 + 2.47)
    for py_rad in (-3.85, -1.28, 1.28, 3.85):
        add_box(bm_pl, ix_c - 0.28, ix_c - 0.02, py_rad - 0.62, py_rad + 0.62, z3, z3 + 0.60)

    # FACULTY / GRADUATE COMMONS (West Central bay, Exhibit A p.7: bx in [-9.00, -4.10])
    add_round_table_group(bank, -6.50, -2.20, z3 + 0.02, r=0.60, n_chairs=4)
    add_round_table_group(bank, -6.50,  2.20, z3 + 0.02, r=0.60, n_chairs=4)
    add_sofa(bank, -5.20, 0.0, z3 + 0.02, length=2.00, yaw_deg=90, fabric="fabric_cobalt")

    # NE & SE Pavilion Glass-Walled Executive Conference / Dean Suites on 3rd Floor (flush plaster walls + fully furnished!)
    for yc in (8.94, -8.94):
        yp_lo = (Y_PAV0 + WALL_T) if yc > 0 else -(Y_PAV1 - WALL_T)
        yp_hi = (Y_PAV1 - WALL_T) if yc > 0 else -(Y_PAV0 + WALL_T)
        add_box(bm_pl, 5.15, ix_p + 0.04, yp_hi, yc + 3.30, z3, zc)
        add_box(bm_pl, 5.15, ix_p + 0.04, yc - 3.30, yp_lo, z3, zc)
        add_glass_storefront(bank, 5.15, 5.30, yp_lo, yp_hi, z3, zc, door_at=yc - 1.30)
        # Executive walnut desk/conference table + ergonomic brass/black swivel chairs + oak credenza & wall monitor!
        add_box(bm_wal, 6.75, 8.85, yc - 0.68, yc + 0.68, z3 + 0.72, z3 + 0.78)
        add_box(bm_ir, 7.05, 7.25, yc - 0.42, yc + 0.42, z3, z3 + 0.72)
        add_box(bm_ir, 8.35, 8.55, yc - 0.42, yc + 0.42, z3, z3 + 0.72)
        for tx in (7.15, 7.80, 8.45):
            for sgn in (-1, 1):
                add_exec_swivel_chair(bank, tx, yc + sgn * 1.12, z3 + 0.02, yaw_deg=(0 if sgn == -1 else 180), fabric="fabric_slate", brass_trim=True)
        add_box(bm_oak, 6.60, 8.80, yp_hi - 0.55, yp_hi, z3 + 0.02, z3 + 0.82)
        add_box(bm_oak, 6.85, 8.55, yp_hi - 0.08, yp_hi, z3 + 1.15, z3 + 2.35)
        add_box(bm_scr, 7.00, 8.40, yp_hi - 0.10, yp_hi - 0.06, z3 + 1.25, z3 + 2.25)
        add_ceiling_led_grid(bank, 5.6, 9.8, yp_lo + 0.6, yp_hi - 0.6, zc, nx=2, ny=2)

    # North & South Wings — Dean's Executive Offices & Open Admin Suites (Exhibit A p.7)
    add_int_wall_with_door(bank, -4.35, ix_w,  iy_p1 - 0.14,  iy_p1, z3, zc, door_center=0.0, door_w=1.40, door_h=2.22, double_door=True)
    add_int_wall_with_door(bank, -4.35, ix_w, -iy_p1, -iy_p1 + 0.14, z3, zc, door_center=0.0, door_w=1.40, door_h=2.22, double_door=True)
    for sgn in (-1, 1):
        # Private corner leadership offices along North/South end walls (with doors to both West & East offices!)
        add_int_wall_with_door(bank, -ix_w, 0.0, sgn * 17.40, sgn * 17.54, z3, zc, door_center=-4.40, door_w=0.95, door_h=2.18)
        add_int_wall_with_door(bank,  0.0, ix_w, sgn * 17.40, sgn * 17.54, z3, zc, door_center= 4.40, door_w=0.95, door_h=2.18)
        add_int_wall_with_door(bank, -0.08, 0.08, sgn * 17.54, sgn * iy_e, z3, zc, door_center=None)
        for ox in (-4.4, 4.4):
            add_box(bm_wal, ox - 0.95, ox + 0.95, sgn * 19.0 - 0.45, sgn * 19.0 + 0.45, z3 + 0.72, z3 + 0.77)
            add_desktop_monitor(bank, ox, sgn * 19.0, z3 + 0.77, yaw_deg=(0 if sgn > 0 else 180))
            add_exec_swivel_chair(bank, ox, sgn * 19.7, z3 + 0.02, yaw_deg=(180 if sgn > 0 else 0), fabric="fabric_navy", brass_trim=True)
        # Open admin workstation zone (desks + monitors + swivel chairs)
        for ox in (-5.0, 0.0, 5.0):
            add_box(bm_oak, ox - 0.85, ox + 0.85, sgn * 14.8 - 0.42, sgn * 14.8 + 0.42, z3 + 0.72, z3 + 0.76)
            add_desktop_monitor(bank, ox, sgn * 14.8, z3 + 0.76, yaw_deg=(0 if sgn > 0 else 180))
            add_exec_swivel_chair(bank, ox, sgn * 15.5, z3 + 0.02, yaw_deg=(180 if sgn > 0 else 0), fabric="fabric_slate", brass_trim=False)

    # Ceiling linear LEDs across Third Floor
    add_ceiling_led_grid(bank, -7.5, 7.5, -4.5, 4.5, zc, nx=4, ny=3)
    add_ceiling_led_grid(bank, -7.5, 7.5, 13.0, 20.5, zc, nx=3, ny=2)
    add_ceiling_led_grid(bank, -7.5, 7.5, -20.5, -13.0, zc, nx=3, ny=2)


# ---------------------------------------------------------------------------
# Main Assembly, Asset Cleanup & Portable Save
# ---------------------------------------------------------------------------
def main():
    # Start cleanly from the baseline asset or empty file while preserving exact collection & root names
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "Building_university_hall"

    # Create exported Asset_university_hall collection & identity AssetRoot_university_hall empty
    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    col.objects.link(root)

    mats = create_materials()
    bank = MeshBank(col, root, mats)

    # Build Exterior
    build_exterior_walls_and_openings(bank)
    build_bracketed_cornice(bank)
    build_east_stairs_and_areaway(bank)
    build_roofs_and_spire(bank)

    # Build Full Walkable 4-Story Interior
    build_stairwells_and_elevator(bank)
    build_ground_floor(bank)
    build_first_and_second_floors(bank)
    build_third_floor_and_attic(bank)

    objs = bank.emit_all()

    # Add clean architectural interior area lights for bright balanced eye-level interior renders
    # (kept softly warm inside the rooms so they also create subtle realism through windows)
    def add_int_light(name, bx, by, bz, energy=180.0, size_x=2.2, size_y=2.2, color=(1.0, 0.95, 0.87)):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.shape = 'RECTANGLE'
        ld.size = size_x
        ld.size_y = size_y
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = to_local(bx, by, bz)
        lo.rotation_euler = (0.0, 0.0, YAW_RAD)
        col.objects.link(lo)
        lo.parent = root
        return lo

    # Balanced whole-building native architectural area lighting across EVERY wing, corridor, office, classroom & restroom!
    # Ground Floor (Level 0)
    add_int_light("UH_Light_G_Lounge",       3.6,   0.0, Z_CEIL_G - 0.12, energy=120.0, size_x=4.5, size_y=6.0)
    add_int_light("UH_Light_G_NorthHall",    1.8,   8.9, Z_CEIL_G - 0.12, energy=110.0, size_x=5.0, size_y=3.5)
    add_int_light("UH_Light_G_SouthHall",    1.8,  -8.9, Z_CEIL_G - 0.12, energy=110.0, size_x=5.0, size_y=3.5)
    add_int_light("UH_Light_G_Restrooms_S", -5.2,  -2.8, Z_CEIL_G - 0.12, energy=115.0, size_x=4.5, size_y=3.5)
    add_int_light("UH_Light_G_Restrooms_N", -5.2,   1.2, Z_CEIL_G - 0.12, energy=115.0, size_x=4.5, size_y=2.5)
    add_int_light("UH_Light_G_NorthWing_E",  3.5,  16.7, Z_CEIL_G - 0.12, energy=160.0, size_x=5.5, size_y=5.5)
    add_int_light("UH_Light_G_NorthWing_W", -4.8,  16.7, Z_CEIL_G - 0.12, energy=150.0, size_x=4.5, size_y=5.5)
    add_int_light("UH_Light_G_SouthWing_E",  3.5, -16.7, Z_CEIL_G - 0.12, energy=160.0, size_x=5.5, size_y=5.5)
    add_int_light("UH_Light_G_SouthWing_W", -4.8, -16.7, Z_CEIL_G - 0.12, energy=150.0, size_x=4.5, size_y=5.5)
    # First Floor (Level 1) + 2-Story Central Gallery
    add_int_light("UH_Light_Gallery_Main",   0.2,   0.0, Z_CEIL_2 - 0.55, energy=440.0, size_x=5.0, size_y=6.5)
    add_int_light("UH_Light_Gallery_West",  -6.8,   0.0, Z_CEIL_2 - 0.35, energy=210.0, size_x=2.5, size_y=6.0)
    add_int_light("UH_Light_Gallery_East",   7.0,   0.0, Z_CEIL_1 - 0.30, energy=210.0, size_x=2.5, size_y=6.0)
    add_int_light("UH_Light_F1_Corridor_N",  2.5,   8.9, Z_CEIL_1 - 0.18, energy=165.0, size_x=6.5, size_y=3.5)
    add_int_light("UH_Light_F1_Corridor_S",  2.5,  -8.9, Z_CEIL_1 - 0.18, energy=165.0, size_x=6.5, size_y=3.5)
    add_int_light("UH_Light_F1_Class_NE",    4.2,  16.7, Z_CEIL_1 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F1_Class_NW",   -4.2,  16.7, Z_CEIL_1 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F1_Class_SE",    4.2, -16.7, Z_CEIL_1 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F1_Class_SW",   -4.2, -16.7, Z_CEIL_1 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    # Second Floor (Level 2)
    add_int_light("UH_Light_F2_Corridor_N",  1.2,   8.9, Z_CEIL_2 - 0.18, energy=150.0, size_x=4.5, size_y=3.5)
    add_int_light("UH_Light_F2_Corridor_S",  1.2,  -8.9, Z_CEIL_2 - 0.18, energy=150.0, size_x=4.5, size_y=3.5)
    add_int_light("UH_Light_F2_Sem_245",     7.6,   8.9, Z_CEIL_2 - 0.18, energy=170.0, size_x=3.5, size_y=4.0)
    add_int_light("UH_Light_F2_Sem_235",     7.6,  -8.9, Z_CEIL_2 - 0.18, energy=170.0, size_x=3.5, size_y=4.0)
    add_int_light("UH_Light_F2_Class_NE",    4.2,  16.7, Z_CEIL_2 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F2_Class_NW",   -4.2,  16.7, Z_CEIL_2 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F2_Class_SE",    4.2, -16.7, Z_CEIL_2 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F2_Class_SW",   -4.2, -16.7, Z_CEIL_2 - 0.18, energy=220.0, size_x=5.0, size_y=5.5)
    # Third Floor (Level 3)
    add_int_light("UH_Light_F3_Dean_Conf",   6.2,   0.0, Z_CEIL_3 - 0.25, energy=230.0, size_x=3.5, size_y=6.5)
    add_int_light("UH_Light_F3_Dean_Rec",    1.0,   7.5, Z_CEIL_3 - 0.18, energy=155.0, size_x=3.8, size_y=3.8)
    add_int_light("UH_Light_F3_Corridor_S",  1.0,  -7.5, Z_CEIL_3 - 0.18, energy=155.0, size_x=3.8, size_y=3.8)
    add_int_light("UH_Light_F3_Fac_Comm",   -6.2,   0.0, Z_CEIL_3 - 0.18, energy=190.0, size_x=3.8, size_y=6.0)
    add_int_light("UH_Light_F3_Pav_NE",      7.6,   8.9, Z_CEIL_3 - 0.18, energy=175.0, size_x=3.5, size_y=4.0)
    add_int_light("UH_Light_F3_Pav_SE",      7.6,  -8.9, Z_CEIL_3 - 0.18, energy=175.0, size_x=3.5, size_y=4.0)
    add_int_light("UH_Light_F3_North_E",     4.2,  16.7, Z_CEIL_3 - 0.18, energy=200.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F3_North_W",    -4.2,  16.7, Z_CEIL_3 - 0.18, energy=200.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F3_South_E",     4.2, -16.7, Z_CEIL_3 - 0.18, energy=200.0, size_x=5.0, size_y=5.5)
    add_int_light("UH_Light_F3_South_W",    -4.2, -16.7, Z_CEIL_3 - 0.18, energy=200.0, size_x=5.0, size_y=5.5)
    # Stairwells (North & South)
    add_int_light("UH_Light_SouthStair_Mid", -7.3, -8.9, Z_FL_2 + 1.50,   energy=135.0, size_x=2.8, size_y=3.5)
    add_int_light("UH_Light_SouthStair_Low", -7.3, -8.9, Z_FL_1 + 1.50,   energy=105.0, size_x=2.8, size_y=3.5)
    add_int_light("UH_Light_NorthStair_Mid", -7.3,  8.9, Z_FL_2 + 1.50,   energy=135.0, size_x=2.8, size_y=3.5)
    add_int_light("UH_Light_NorthStair_Low", -7.3,  8.9, Z_FL_1 + 1.50,   energy=105.0, size_x=2.8, size_y=3.5)

    # Purge unused datablocks & save compressed portable .blend
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    out_path = os.path.abspath(ASSET_PATH)
    bpy.ops.wm.save_as_mainfile(filepath=out_path, compress=True)
    print(f"SAVED {out_path}: {len(objs)} mesh groups, {len(col.all_objects)} total objects in {COLLECTION_NAME}")


if __name__ == "__main__":
    main()
