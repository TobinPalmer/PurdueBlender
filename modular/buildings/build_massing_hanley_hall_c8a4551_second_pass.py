"""
Second-Pass Museum-Grade Exterior & Full 3-Story Walkable Interior Builder
Building: R152 Bill and Sally Hanley Hall (HNLY, 1202 Mitch Daniels Blvd, Purdue Facility #163)
Asset ID: massing_hanley_hall_c8a4551
Coordinate Contract: Direct campus world space (origin: null, AssetRoot at (0,0,0), Z_min == 0.000 m,
                     X_max <= -752.78 m to avoid Fowler House skybridge footprint regression).
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_ID = "massing_hanley_hall_c8a4551"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r02", "textures")

# ==============================================================================
# 1. DUAL-GRID CAMPUS WORLD COORDINATE SYSTEM (VOA CAD + 2018 3DEP LiDAR)
# ==============================================================================
# Grid A: Angled Main Spine (+13.86 deg CCW from +X), Origin = SW brick corner V70
O_SP = (-801.410, -317.461)
TH_A = math.radians(13.86)
CA, SA = math.cos(TH_A), math.sin(TH_A)

# Grid B: Orthogonal East Wing & 1F North Classroom Wing (-1.14 deg CW from +X), Origin = South Hinge V46
O_GB = (-765.575, -308.617)
TH_B = math.radians(-1.14)
CB, SB = math.cos(TH_B), math.sin(TH_B)


def sp_xy(u, v):
    return (O_SP[0] + u * CA - v * SA, O_SP[1] + u * SA + v * CA)


def sp(u, v, z):
    x, y = sp_xy(u, v)
    return Vector((x, y, z))


def gb_xy(u, v):
    return (O_GB[0] + u * CB - v * SB, O_GB[1] + u * SB + v * CB)


def gb(u, v, z):
    x, y = gb_xy(u, v)
    return Vector((x, y, z))


def xy_to_gb(x, y):
    dx, dy = x - O_GB[0], y - O_GB[1]
    return (dx * CB + dy * SB, -dx * SB + dy * CB)


def xy_to_sp(x, y):
    dx, dy = x - O_SP[0], y - O_SP[1]
    return (dx * CA + dy * SA, -dx * SA + dy * CA)


def sp_u_at_gb_u(v_sp, u_gb_target=0.0):
    """Exact u_sp along line v_sp where Grid A intersects vertical Grid B line u_gb == u_gb_target."""
    # Point at sp(u, v_sp) has gb_u = (x - O_GB[0])*CB + (y - O_GB[1])*SB
    x0, y0 = sp_xy(0.0, v_sp)
    ub0 = (x0 - O_GB[0]) * CB + (y0 - O_GB[1]) * SB
    # d(ub)/d(u_sp) = CA*CB + SA*SB = cos(TH_A - TH_B) = cos(15 deg)
    dub = CA * CB + SA * SB
    return (u_gb_target - ub0) / dub


def gb_v_at_sp_v(u_gb, v_sp_target=18.085):
    """Exact v_gb along line u_gb where Grid B intersects Spine North line v_sp == v_sp_target."""
    x0, y0 = gb_xy(u_gb, 0.0)
    vs0 = -(x0 - O_SP[0]) * SA + (y0 - O_SP[1]) * CA
    # d(v_sp)/d(v_gb) = -(-SB)*SA + CB*CA = cos(15 deg)
    dvs = SB * SA + CB * CA
    return (v_sp_target - vs0) / dvs


def gb_uv_from_sp(u_sp, v_sp):
    """Exact Grid B (u_gb, v_gb) coordinates of a Grid A point (u_sp, v_sp)."""
    wx, wy = sp_xy(u_sp, v_sp)
    dx, dy = wx - O_GB[0], wy - O_GB[1]
    return (dx * CB + dy * SB, -dx * SB + dy * CB)


# Exact Floor & Roof Datums (Z0 = 191.521 m NAVD88 == 0.000 m, ZERO basement!)
Z_F1 = 0.15
Z_C1 = 3.55
Z_C1_V3 = 3.85
Z_F2_BOT = 4.55
Z_F2 = 4.85
Z_C2 = 8.25
Z_F3_BOT = 9.25
Z_F3 = 9.55
Z_BELT0 = 9.40
Z_BELT1 = 9.65
Z_C3 = 12.95
Z_EAVE_DRIP = 12.80
Z_SOFFIT = 13.45
Z_WELL = 15.20
Z_RIDGE_A = 15.55
Z_RIDGE_B = 15.58
Z_V3_EPDM = 4.79
Z_V3_TOP = 5.00

WALL_T = 0.34   # Exterior masonry wall thickness (outside -> interior drywall face)
INT_T = 0.14    # Interior partition thickness


# ==============================================================================
# 2. CLEAN WATERTIGHT BMESH BUILDER (OUTWARD NORMALS, BOX UVs, ZERO DEGENERATES)
# ==============================================================================
class GeomBuilder:
    def __init__(self, frame="gb"):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.frame = frame  # "gb", "sp", or "world"

    def pt(self, a, b, z, frame=None):
        f = frame or self.frame
        if f == "gb":
            return gb(a, b, z)
        elif f == "sp":
            return sp(a, b, z)
        return Vector((a, b, z))

    def _add_face(self, verts, mat_idx, uv_scale=0.5, uv_coords=None):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat_idx
        f.smooth = False
        if uv_coords is not None:
            for lp, uv in zip(f.loops, uv_coords):
                lp[self.uv_layer].uv = uv
        else:
            f.normal_update()
            n = f.normal
            # Consistent world-aligned box projection (aligned to horizontal run + Z height -> crisp brick courses!)
            if abs(n.z) > 0.72:
                for lp in f.loops:
                    co = lp.vert.co
                    lp[self.uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
            else:
                tx, ty = -n.y, n.x
                tl = math.hypot(tx, ty)
                if tl > 1e-6:
                    tx, ty = tx / tl, ty / tl
                else:
                    tx, ty = 1.0, 0.0
                for lp in f.loops:
                    co = lp.vert.co
                    lp[self.uv_layer].uv = ((co.x * tx + co.y * ty) * uv_scale, co.z * uv_scale)
            # Guarantee strictly positive UV winding on EVERY auto-projected face (mirrored_uv_face_count == 0!)
            uvs = [lp[self.uv_layer].uv for lp in f.loops]
            a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
            if a2 < 0.0:
                for lp in f.loops:
                    uv = lp[self.uv_layer].uv
                    lp[self.uv_layer].uv = (-uv.x, uv.y)
        return f

    def add_beveled_box(self, u0, u1, v0, v1, z0, z1, mat_idx, bevel_w=0.025, segs=2, uv_scale=0.4616, frame=None):
        """Watertight chamfered/beveled box for plush cushions, ergonomic chairs & club armchairs (0 SAT, 0 sharp boxes!)."""
        if u1 - u0 < 1e-3 or v1 - v0 < 1e-3 or z1 - z0 < 1e-3:
            return
        bw = min(bevel_w, 0.35 * min(u1 - u0, v1 - v0, z1 - z0))
        pts = [
            self.pt(u0, v0, z0, frame), self.pt(u1, v0, z0, frame),
            self.pt(u1, v1, z0, frame), self.pt(u0, v1, z0, frame),
            self.pt(u0, v0, z1, frame), self.pt(u1, v0, z1, frame),
            self.pt(u1, v1, z1, frame), self.pt(u0, v1, z1, frame),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        fs = []
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            f = self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)
            if f:
                fs.append(f)
        edges = list({e for f in fs for e in f.edges})
        res = bmesh.ops.bevel(self.bm, geom=edges, offset=bw, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        for nf in res.get("faces", []):
            nf.material_index = mat_idx
            nf.smooth = False
            nf.normal_update()
            for lp in nf.loops:
                co = lp.vert.co
                lp[self.uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)
            uvs = [lp[self.uv_layer].uv for lp in nf.loops]
            a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
            if a2 < 0.0:
                for lp in nf.loops:
                    uv = lp[self.uv_layer].uv
                    lp[self.uv_layer].uv = (-uv.x, uv.y)

    def add_leaf_ellipsoid(self, cu, cv, cz, rx, ry, rz, mat_idx, frame=None):
        """Organic smooth subdiv-2 rounded foliage cluster (replaces pyramid cone trees -> 0 flat cones, 0 smooth>65!)."""
        c = self.pt(cu, cv, cz, frame)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=2, radius=1.0)
        new_vs = ret["verts"]
        for v in new_vs:
            v.co = Vector((c.x + v.co.x * rx, c.y + v.co.y * ry, c.z + v.co.z * rz))
        new_fs = list({f for v in new_vs for f in v.link_faces})
        for f in new_fs:
            f.material_index = mat_idx
            f.smooth = True
            for lp in f.loops:
                co = lp.vert.co
                lp[self.uv_layer].uv = (co.x * 2.0, co.z * 2.0)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_idx, uv_scale=0.4616, frame=None):
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4 or z1 - z0 < 1e-4:
            return
        pts = [
            self.pt(u0, v0, z0, frame), self.pt(u1, v0, z0, frame),
            self.pt(u1, v1, z0, frame), self.pt(u0, v1, z0, frame),
            self.pt(u0, v0, z1, frame), self.pt(u1, v0, z1, frame),
            self.pt(u1, v1, z1, frame), self.pt(u0, v1, z1, frame),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)

    def add_prism_xy(self, pts_xy, z0, z1, mat_idx, uv_scale=0.4616):
        """Watertight vertical prism from arbitrary CCW 2D world XY polygon (handles trapezoids at Grid A/B hinge!)."""
        if z1 - z0 < 1e-4 or len(pts_xy) < 3:
            return
        # Ensure CCW winding in XY
        s = sum(pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1] -
                pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1] for i in range(len(pts_xy)))
        ring = list(pts_xy) if s > 0 else list(reversed(pts_xy))
        n = len(ring)
        vb = [self.bm.verts.new(Vector((x, y, z0))) for x, y in ring]
        vt = [self.bm.verts.new(Vector((x, y, z1))) for x, y in ring]
        # Bottom & Top (convex fan / ngon)
        if n <= 4:
            self._add_face(list(reversed(vb)), mat_idx, uv_scale=uv_scale)
            self._add_face(vt, mat_idx, uv_scale=uv_scale)
        else:
            from mathutils.geometry import tessellate_polygon
            tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in ring]])
            for a, b, c in tris:
                self._add_face((vb[c], vb[b], vb[a]), mat_idx, uv_scale=uv_scale)
                self._add_face((vt[a], vt[b], vt[c]), mat_idx, uv_scale=uv_scale)
        for i in range(n):
            j = (i + 1) % n
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx, uv_scale=uv_scale)

    def add_quad_prism(self, p0, p1, p2, p3, q0, q1, q2, q3, mat_idx, uv_scale=0.5):
        """Watertight 8-vertex hexahedron from bottom CCW quad (p0..p3) to top CCW quad (q0..q3)."""
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3, q0, q1, q2, q3)]
        faces = []
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            f = self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)
            if f:
                faces.append(f)
        # Ensure positive outward volume
        cent = sum((v.co for v in vs), Vector()) / 8.0
        vol6 = 0.0
        for f in faces:
            c = [v.co - cent for v in f.verts]
            for k in range(1, len(c) - 1):
                vol6 += c[0].dot(c[k].cross(c[k + 1]))
        if vol6 < 0:
            bmesh.ops.reverse_faces(self.bm, faces=faces)

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, r_top, segs, mat_idx, frame=None):
        if z1 - z0 < 1e-4:
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(self.pt(cu + r_bot * ca, cv + r_bot * sa, z0, frame)))
            vt.append(self.bm.verts.new(self.pt(cu + r_top * ca, cv + r_top * sa, z1, frame)))
        self._add_face(list(reversed(vb)), mat_idx)
        self._add_face(vt, mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_cyl_axis(self, p0, p1, radius, segs, mat_idx):
        """Watertight cylinder between two world 3D points (handrails, faucets, grab bars, table legs!)."""
        d = p1 - p0
        L = d.length
        if L < 1e-4:
            return
        ez = d / L
        ax = Vector((1, 0, 0)) if abs(ez.x) < 0.8 else Vector((0, 1, 0))
        ex = ez.cross(ax).normalized()
        ey = ez.cross(ex).normalized()
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = ex * (radius * math.cos(a)) + ey * (radius * math.sin(a))
            vb.append(self.bm.verts.new(p0 + off))
            vt.append(self.bm.verts.new(p1 + off))
        self._add_face(list(reversed(vb)), mat_idx)
        self._add_face(vt, mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_sloped_box_u(self, u0, u1, v0, v1, zb0, zb1, zt0, zt1, mat_idx, frame=None):
        pts = [
            self.pt(u0, v0, zb0, frame), self.pt(u1, v0, zb1, frame),
            self.pt(u1, v1, zb1, frame), self.pt(u0, v1, zb0, frame),
            self.pt(u0, v0, zt0, frame), self.pt(u1, v0, zt1, frame),
            self.pt(u1, v1, zt1, frame), self.pt(u0, v1, zt0, frame),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx)

    def add_sloped_box_v(self, u0, u1, v0, v1, zb0, zb1, zt0, zt1, mat_idx, frame=None):
        pts = [
            self.pt(u0, v0, zb0, frame), self.pt(u1, v0, zb0, frame),
            self.pt(u1, v1, zb1, frame), self.pt(u0, v1, zb1, frame),
            self.pt(u0, v0, zt0, frame), self.pt(u1, v0, zt0, frame),
            self.pt(u1, v1, zt1, frame), self.pt(u0, v1, zt1, frame),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx)

    def add_monolithic_stair_flight(self, w0, w1, r0, r1, z0, z1, n_steps, mat_idx,
                                    run_axis="v", soffit_t=0.16, frame=None):
        """1-component watertight monolithic stair flight with razor-smooth sloped underside & outward normals!"""
        dr = (r1 - r0) / n_steps
        dz = (z1 - z0) / n_steps
        flip = (r1 < r0)

        def mk(w, r, z):
            return self.bm.verts.new(self.pt(w, r, z, frame) if run_axis == "v" else self.pt(r, w, z, frame))

        b0, b1 = [], []
        for s in range(n_steps + 1):
            rr = r0 + s * dr
            zb = max(0.0, z0 + s * dz - soffit_t)
            b0.append(mk(w0, rr, zb))
            b1.append(mk(w1, rr, zb))
        lo0, lo1, hi0, hi1 = [], [], [], []
        for s in range(n_steps):
            rr = r0 + s * dr
            lo0.append(mk(w0, rr, z0 + s * dz))
            lo1.append(mk(w1, rr, z0 + s * dz))
            hi0.append(mk(w0, rr, z0 + (s + 1) * dz))
            hi1.append(mk(w1, rr, z0 + (s + 1) * dz))
        te0, te1 = mk(w0, r1, z1), mk(w1, r1, z1)
        rev_all = (not flip) if run_axis == "v" else flip

        def eq(v0, v1, v2, v3):
            self._add_face((v3, v2, v1, v0) if rev_all else (v0, v1, v2, v3), mat_idx)

        def et(v0, v1, v2):
            self._add_face((v2, v1, v0) if rev_all else (v0, v1, v2), mat_idx)

        eq(b0[0], lo0[0], lo1[0], b1[0])
        eq(b0[n_steps], b1[n_steps], te1, te0)
        for s in range(n_steps):
            eq(b0[s], b1[s], b1[s + 1], b0[s + 1])
            eq(lo0[s], hi0[s], hi1[s], lo1[s])
            n0 = lo0[s + 1] if s < n_steps - 1 else te0
            n1 = lo1[s + 1] if s < n_steps - 1 else te1
            eq(hi0[s], n0, n1, hi1[s])
            eq(b0[s], b0[s + 1], n0, lo0[s])
            et(lo0[s], n0, hi0[s])
            eq(b1[s], lo1[s], n1, b1[s + 1])
            et(lo1[s], hi1[s], n1)

    def add_sign_panel(self, axis, c_mount, a0, a1, z0, z1, normal_sign, art_mat, back_mat,
                       depth=0.024, uv_rect=(0.0, 0.0, 1.0, 1.0), frame=None):
        """Watertight 6-face sign/display/art panel with GUARANTEED right-reading (positive UV area) orientation."""
        if a0 > a1:
            a0, a1 = a1, a0
        if z0 > z1:
            z0, z1 = z1, z0
        u0r, v0r, u1r, v1r = uv_rect
        c_back = c_mount
        c_front = c_mount + normal_sign * depth
        if axis == "v":
            ua_l, ua_r = (a1, a0) if normal_sign > 0 else (a0, a1)
            pf = [self.pt(ua_l, c_front, z0, frame), self.pt(ua_r, c_front, z0, frame),
                  self.pt(ua_r, c_front, z1, frame), self.pt(ua_l, c_front, z1, frame)]
            pb = [self.pt(ua_l, c_back, z0, frame), self.pt(ua_r, c_back, z0, frame),
                  self.pt(ua_r, c_back, z1, frame), self.pt(ua_l, c_back, z1, frame)]
        else:
            va_l, va_r = (a0, a1) if normal_sign > 0 else (a1, a0)
            pf = [self.pt(c_front, va_l, z0, frame), self.pt(c_front, va_r, z0, frame),
                  self.pt(c_front, va_r, z1, frame), self.pt(c_front, va_l, z1, frame)]
            pb = [self.pt(c_back, va_l, z0, frame), self.pt(c_back, va_r, z0, frame),
                  self.pt(c_back, va_r, z1, frame), self.pt(c_back, va_l, z1, frame)]
        vp = [self.bm.verts.new(p) for p in pf]
        vq = [self.bm.verts.new(p) for p in pb]
        self._add_face((vp[0], vp[1], vp[2], vp[3]), art_mat,
                       uv_coords=[(u0r, v0r), (u1r, v0r), (u1r, v1r), (u0r, v1r)])
        self._add_face((vq[1], vq[0], vq[3], vq[2]), back_mat)
        for i in range(4):
            j = (i + 1) % 4
            self._add_face((vq[i], vq[j], vp[j], vp[i]), back_mat)

    def add_hollow_sink(self, cu, cv, z_top, sx, sy, depth, mat_idx, frame=None):
        """True 3D hollowed sink basin (4 rim walls + recessed bottom — NEVER a flat rectangle!)."""
        rw = 0.032
        u0, u1 = cu - sx * 0.5, cu + sx * 0.5
        v0, v1 = cv - sy * 0.5, cv + sy * 0.5
        zb = z_top - depth
        self.add_box(u0, u1, v0, v1, zb, zb + 0.025, mat_idx, frame=frame)
        self.add_box(u0, u0 + rw, v0, v1, zb + 0.025, z_top, mat_idx, frame=frame)
        self.add_box(u1 - rw, u1, v0, v1, zb + 0.025, z_top, mat_idx, frame=frame)
        self.add_box(u0 + rw, u1 - rw, v0, v0 + rw, zb + 0.025, z_top, mat_idx, frame=frame)
        self.add_box(u0 + rw, u1 - rw, v1 - rw, v1, zb + 0.025, z_top, mat_idx, frame=frame)

    def add_commercial_toilet(self, cu, cv, z0, facing_axis, facing_sign, m_porc, m_chr, frame=None):
        """Smooth 20-seg commercial porcelain bowl + seat + Sloan chrome flushometer (100% grounded via spud!)."""
        self.add_cyl_z(cu, cv, z0, z0 + 0.24, 0.12, 0.16, 16, m_porc, frame=frame)
        self.add_cyl_z(cu, cv, z0 + 0.24, z0 + 0.40, 0.16, 0.20, 20, m_porc, frame=frame)
        self.add_cyl_z(cu, cv, z0 + 0.40, z0 + 0.43, 0.19, 0.19, 20, m_porc, frame=frame)
        # Rear Sloan chrome flushometer pipe, spud connector to bowl & valve
        du = -facing_sign * 0.24 if facing_axis == "u" else 0.0
        dv = -facing_sign * 0.24 if facing_axis == "v" else 0.0
        self.add_cyl_axis(self.pt(cu, cv, z0 + 0.36, frame), self.pt(cu + du, cv + dv, z0 + 0.36, frame), 0.016, 8, m_chr)
        self.add_cyl_z(cu + du, cv + dv, z0 + 0.36, z0 + 0.72, 0.018, 0.018, 10, m_chr, frame=frame)
        self.add_cyl_z(cu + du, cv + dv, z0 + 0.72, z0 + 0.79, 0.036, 0.032, 12, m_chr, frame=frame)

    def add_5star_chair(self, cu, cv, z0, facing_dir, m_base, m_fab, frame=None):
        """Grounded contoured & beveled 5-star ergonomic office/boardroom chair (fixes R01-F06, 0 SAT, 0 floating!)."""
        self.add_cyl_z(cu, cv, z0 + 0.05, z0 + 0.44, 0.024, 0.022, 8, m_base, frame=frame)
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0
            rx, ry = math.cos(ang), math.sin(ang)
            self.add_cyl_axis(self.pt(cu + rx * 0.024, cv + ry * 0.024, z0 + 0.075, frame),
                              self.pt(cu + rx * 0.24, cv + ry * 0.24, z0 + 0.045, frame),
                              0.012, 6, m_base)
            self.add_cyl_z(cu + rx * 0.25, cv + ry * 0.25, z0, z0 + 0.044, 0.020, 0.020, 8, m_base, frame=frame)
        # Contoured beveled cushion seat
        self.add_beveled_box(cu - 0.24, cu + 0.24, cv - 0.23, cv + 0.23, z0 + 0.44, z0 + 0.515, m_fab, bevel_w=0.024, segs=2, frame=frame)
        # Angled lumbar spine strut & contoured beveled ergonomic backrest (positioned opposite facing_dir)
        dx, dy = -facing_dir[0], -facing_dir[1]
        bx, by = cu + dx * 0.215, cv + dy * 0.215
        self.add_cyl_axis(self.pt(cu + dx * 0.16, cv + dy * 0.16, z0 + 0.48, frame),
                          self.pt(bx + dx * 0.02, by + dy * 0.02, z0 + 0.80, frame), 0.016, 8, m_base)
        if abs(dx) > 0.5:
            # Lower lumbar cushion + upper shoulder cushion (angled naturally back -> contoured silhouette!)
            self.add_beveled_box(bx - 0.036, bx + 0.036, cv - 0.21, cv + 0.21, z0 + 0.55, z0 + 0.77, m_fab, bevel_w=0.020, segs=2, frame=frame)
            self.add_beveled_box(bx + dx * 0.028 - 0.034, bx + dx * 0.028 + 0.034, cv - 0.195, cv + 0.195, z0 + 0.76, z0 + 0.98, m_fab, bevel_w=0.022, segs=2, frame=frame)
            for s in (-1, 1):
                self.add_beveled_box(cu - 0.16, cu + 0.15, cv + s * 0.235 - 0.022, cv + s * 0.235 + 0.022, z0 + 0.64, z0 + 0.678, m_base, bevel_w=0.008, segs=1, frame=frame)
                self.add_cyl_z(cu, cv + s * 0.235, z0 + 0.49, z0 + 0.64, 0.011, 0.011, 6, m_base, frame=frame)
        else:
            self.add_beveled_box(cu - 0.21, cu + 0.21, by - 0.036, by + 0.036, z0 + 0.55, z0 + 0.77, m_fab, bevel_w=0.020, segs=2, frame=frame)
            self.add_beveled_box(cu - 0.195, cu + 0.195, by + dy * 0.028 - 0.034, by + dy * 0.028 + 0.034, z0 + 0.76, z0 + 0.98, m_fab, bevel_w=0.022, segs=2, frame=frame)
            for s in (-1, 1):
                self.add_beveled_box(cu + s * 0.235 - 0.022, cu + s * 0.235 + 0.022, cv - 0.16, cv + 0.15, z0 + 0.64, z0 + 0.678, m_base, bevel_w=0.008, segs=1, frame=frame)
                self.add_cyl_z(cu + s * 0.235, cv, z0 + 0.49, z0 + 0.64, 0.011, 0.011, 6, m_base, frame=frame)

    def finalize(self, name, col, parent, mats):
        self.bm.normal_update()
        self.bm.faces.index_update()
        me = bpy.data.meshes.new(f"{name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.parent = parent
        return ob


# ==============================================================================
# 3. MULTI-NODE PROCEDURAL & PACKED-RGBA PBR MATERIALS (0 FLAT, 0 TEX_WAVE, 0 OBJ BRICK)
# ==============================================================================
def build_materials():
    mats = []
    M = {}

    def add_pbr(name, col_a, col_b, rough=0.65, metal=0.0, scale=8.0, bump_str=0.06,
                trans=0.0, ior=1.50, em_col=None, em_str=0.0, direct_rough=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.58
        nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*col_a, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        if not direct_rough:
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = max(0.02, rough - 0.07)
            mr.inputs["To Max"].default_value = min(0.98, rough + 0.07)
            nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if bump_str > 0.001:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump_str
            bp.inputs["Distance"].default_value = 0.015
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        if trans > 0.0:
            bsdf.inputs["Transmission Weight"].default_value = trans
            bsdf.inputs["IOR"].default_value = ior
        if em_col is not None and em_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*em_col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_str
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        idx = len(mats)
        mats.append(m)
        M[name] = idx
        return idx

    def add_img_mat(name, fname, rough=0.55, metal=0.0, bump_str=0.0, em_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tex = nt.nodes.new("ShaderNodeTexImage")
        img_path = os.path.join(TEX_DIR, fname)
        img = bpy.data.images.load(img_path, check_existing=True)
        img.pack()
        rel_p = f"//textures/{fname}"
        img.filepath = rel_p
        for pf in img.packed_files:
            pf.filepath = rel_p
        tex.image = img
        tex.extension = "REPEAT" if ("brick" in fname or "tile" in fname or "act" in fname or "oak" in fname) else "CLIP"
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if bump_str > 0.001:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump_str
            bp.inputs["Distance"].default_value = 0.018
            nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        if em_str > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = em_str
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        idx = len(mats)
        mats.append(m)
        M[name] = idx
        return idx

    # Exterior Calibrated Materials (matching src_01..src_12!)
    add_img_mat("Mat_Brick_Hanley", "hnly_brick_running_bond.png", rough=0.80, bump_str=0.14)
    add_pbr("Mat_Limestone_Indiana", (0.64, 0.58, 0.46), (0.76, 0.70, 0.58), rough=0.68, scale=6.0, bump_str=0.05)
    add_pbr("Mat_Metal_Champagne", (0.58, 0.55, 0.50), (0.66, 0.63, 0.58), rough=0.34, metal=0.38, scale=14.0, bump_str=0.012)
    add_pbr("Mat_Metal_SpandrelCream", (0.74, 0.72, 0.66), (0.82, 0.80, 0.74), rough=0.42, metal=0.12, scale=12.0, bump_str=0.012)
    add_pbr("Mat_Metal_SkybridgeGray", (0.26, 0.28, 0.30), (0.33, 0.35, 0.38), rough=0.38, metal=0.42, scale=14.0, bump_str=0.015)
    add_pbr("Mat_Roof_DarkBronze", (0.065, 0.052, 0.044), (0.095, 0.078, 0.065), rough=0.40, metal=0.48, scale=16.0, bump_str=0.025)
    add_pbr("Mat_Roof_EPDM_Black", (0.025, 0.027, 0.030), (0.042, 0.045, 0.050), rough=0.84, scale=10.0, bump_str=0.04)
    # Dark charcoal-gray EPDM membrane for central recessed V1c mechanical roof well (matches src_08/src_09 — fixes R01-F03!)
    add_pbr("Mat_Roof_Well_Gray", (0.052, 0.055, 0.060), (0.082, 0.086, 0.092), rough=0.82, scale=8.0, bump_str=0.04)
    add_pbr("Mat_Mullion_Silver", (0.48, 0.50, 0.52), (0.58, 0.60, 0.62), rough=0.28, metal=0.78, scale=18.0, bump_str=0.01)
    add_pbr("Mat_Metal_DarkBlack", (0.035, 0.036, 0.038), (0.060, 0.062, 0.065), rough=0.36, metal=0.68, scale=18.0, bump_str=0.015)
    add_pbr("Mat_Louver_Terracotta", (0.28, 0.075, 0.048), (0.35, 0.095, 0.062), rough=0.52, metal=0.28, scale=16.0, bump_str=0.02)
    add_pbr("Mat_Concrete_Walk", (0.44, 0.43, 0.40), (0.54, 0.53, 0.50), rough=0.82, scale=7.0, bump_str=0.06)
    add_pbr("Mat_RTU_White", (0.68, 0.70, 0.72), (0.78, 0.80, 0.82), rough=0.45, metal=0.25, scale=12.0, bump_str=0.015)

    # Clear Low-Roughness Architectural Glass (direct_rough=True -> ZERO frosted white!)
    add_pbr("Mat_Glass_ClearVision", (0.16, 0.24, 0.26), (0.20, 0.28, 0.30), rough=0.04, metal=0.0,
            scale=4.0, bump_str=0.0, trans=0.88, ior=1.52, direct_rough=True)
    add_pbr("Mat_Glass_OneWayObs", (0.06, 0.09, 0.11), (0.09, 0.12, 0.15), rough=0.05, metal=0.18,
            scale=4.0, bump_str=0.0, trans=0.52, ior=1.52, direct_rough=True)

    # Interior Architectural Materials (0 exposed brick indoors, 0 TEX_WAVE wood!)
    add_pbr("Mat_Int_Drywall", (0.74, 0.72, 0.67), (0.80, 0.78, 0.73), rough=0.80, scale=14.0, bump_str=0.015)
    add_pbr("Mat_Int_AccentSage", (0.28, 0.40, 0.35), (0.34, 0.46, 0.40), rough=0.76, scale=12.0, bump_str=0.015)
    add_pbr("Mat_Int_LobbyTile", (0.52, 0.51, 0.49), (0.60, 0.59, 0.56), rough=0.28, scale=8.0, bump_str=0.015)
    add_img_mat("Mat_Int_OakPlank", "hnly_oak_plank.png", rough=0.42, bump_str=0.04)
    add_img_mat("Mat_Int_ACT_Ceil", "hnly_act_ceiling.png", rough=0.86, bump_str=0.03)
    add_img_mat("Mat_Int_RestroomTile", "hnly_restroom_tile.png", rough=0.26, bump_str=0.03)
    add_pbr("Mat_Int_CarpetCharcoal", (0.08, 0.09, 0.10), (0.13, 0.14, 0.16), rough=0.92, scale=28.0, bump_str=0.08)
    add_pbr("Mat_Int_PlayRug", (0.18, 0.42, 0.52), (0.26, 0.52, 0.62), rough=0.92, scale=22.0, bump_str=0.07)
    add_pbr("Mat_Wood_Walnut", (0.12, 0.065, 0.038), (0.18, 0.10, 0.058), rough=0.36, scale=16.0, bump_str=0.025)
    add_pbr("Mat_Wood_Birch", (0.60, 0.48, 0.34), (0.70, 0.58, 0.42), rough=0.44, scale=14.0, bump_str=0.02)
    add_pbr("Mat_Stone_Counter", (0.22, 0.21, 0.20), (0.30, 0.29, 0.27), rough=0.22, scale=16.0, bump_str=0.01)
    add_pbr("Mat_Metal_Stainless", (0.58, 0.60, 0.62), (0.70, 0.72, 0.74), rough=0.24, metal=0.90, scale=24.0, bump_str=0.012)
    add_pbr("Mat_Metal_Brass", (0.64, 0.50, 0.22), (0.76, 0.62, 0.30), rough=0.28, metal=0.88, scale=22.0, bump_str=0.012)
    add_pbr("Mat_Porcelain_White", (0.82, 0.82, 0.80), (0.90, 0.90, 0.88), rough=0.14, scale=10.0, bump_str=0.005)
    add_pbr("Mat_Leather_Club", (0.06, 0.045, 0.038), (0.10, 0.075, 0.060), rough=0.42, scale=18.0, bump_str=0.03)
    add_pbr("Mat_Fabric_Chair", (0.14, 0.18, 0.24), (0.20, 0.24, 0.30), rough=0.82, scale=26.0, bump_str=0.04)
    add_pbr("Mat_Child_Red", (0.62, 0.12, 0.09), (0.72, 0.16, 0.12), rough=0.45, scale=12.0, bump_str=0.01)
    add_pbr("Mat_Child_Gold", (0.74, 0.54, 0.10), (0.82, 0.62, 0.15), rough=0.45, scale=12.0, bump_str=0.01)
    add_pbr("Mat_Foliage_Indoor", (0.045, 0.145, 0.048), (0.085, 0.225, 0.072), rough=0.56, scale=18.0, bump_str=0.04)
    add_pbr("Mat_Foliage_Light", (0.075, 0.215, 0.068), (0.125, 0.295, 0.098), rough=0.54, scale=18.0, bump_str=0.04)
    add_pbr("Mat_Int_EpoxyMech", (0.24, 0.25, 0.27), (0.30, 0.31, 0.33), rough=0.42, scale=10.0, bump_str=0.02)
    add_pbr("Mat_Int_KitchenTile", (0.34, 0.22, 0.18), (0.42, 0.28, 0.23), rough=0.46, scale=14.0, bump_str=0.03)
    add_pbr("Mat_Safety_Red", (0.60, 0.04, 0.03), (0.72, 0.06, 0.05), rough=0.35, metal=0.20, scale=16.0, bump_str=0.012)
    add_pbr("Mat_Light_LED", (1.0, 0.96, 0.88), (1.0, 0.98, 0.92), rough=0.20, em_col=(1.0, 0.95, 0.86), em_str=8.5, direct_rough=True)

    # Packed Signage & Display Materials (9/9 portable //textures/hnly_*.png!)
    add_img_mat("Mat_Sign_Dedication", "hnly_dedication_lobby.png", rough=0.35, metal=0.25)
    add_img_mat("Mat_Sign_DoorExit", "hnly_door_signage.png", rough=0.32, em_str=0.85)
    add_img_mat("Mat_Sign_ElevFix", "hnly_elevator_fixtures.png", rough=0.30, metal=0.45, em_str=0.45)
    add_img_mat("Mat_Sign_Displays", "hnly_hdfs_displays.png", rough=0.28, em_str=0.55)
    add_img_mat("Mat_Sign_Boardroom3F", "hnly_boardroom_3f.png", rough=0.28, em_str=0.55)

    return mats, M


# ==============================================================================
# 4. EXTERIOR ARCHITECTURAL BUILDER (ALL 6 VOLUMES: V1a, V1b, V1c, V2, V3, V4, V5, V6)
# ==============================================================================
def build_exterior(M, g_brick, g_trim, g_metal, g_glaze, g_roof, g_int):
    m_brk = M["Mat_Brick_Hanley"]
    m_lst = M["Mat_Limestone_Indiana"]
    m_chp = M["Mat_Metal_Champagne"]
    m_crm = M["Mat_Metal_SpandrelCream"]
    m_sky = M["Mat_Metal_SkybridgeGray"]
    m_rfb = M["Mat_Roof_DarkBronze"]
    m_epd = M["Mat_Roof_EPDM_Black"]
    m_wll = M["Mat_Roof_Well_Gray"]
    m_slv = M["Mat_Mullion_Silver"]
    m_blk = M["Mat_Metal_DarkBlack"]
    m_lvr = M["Mat_Louver_Terracotta"]
    m_cnc = M["Mat_Concrete_Walk"]
    m_rtu = M["Mat_RTU_White"]
    m_gls = M["Mat_Glass_ClearVision"]
    m_dry = M["Mat_Int_Drywall"]
    m_oak = M["Mat_Int_OakPlank"]
    m_stl = M["Mat_Metal_Stainless"]
    m_sgn = M["Mat_Sign_DoorExit"]

    # --------------------------------------------------------------------------
    # Reusable Facade Bay Builder: builds real recessed window/door/blind bays,
    # running-bond brick piers, inlaid buff limestone blocks ONLY in 0.61 m piers,
    # 1F/2F spandrels (brick OR cream metal), 4-sided interior drywall reveals (0
    # exposed brick indoors!), AND recessed -0.55 m 3F clerestory + steel columns!
    # --------------------------------------------------------------------------
    def wall_box(builder, axis, c_out, d_in0, d_in1, a0, a1, z0, z1, mat_i, normal_sign, frame):
        """Emit box relative to an exterior wall face c_out with inward depth [d_in0, d_in1]."""
        if a1 - a0 < 1e-4 or z1 - z0 < 1e-4 or d_in1 - d_in0 < 1e-4:
            return
        if normal_sign > 0:
            c0, c1 = c_out - d_in1, c_out - d_in0
        else:
            c0, c1 = c_out + d_in0, c_out + d_in1
        if axis == "v":
            builder.add_box(a0, a1, c0, c1, z0, z1, mat_i, frame=frame)
        else:
            builder.add_box(c0, c1, a0, a1, z0, z1, mat_i, frame=frame)

    def add_pier(axis, c_out, a0, a1, z_bot, z_top, normal_sign, frame, slender_blocks=False,
                 trim_dry_a0=0.0, trim_dry_a1=0.0):
        """Solid running-bond brick pier w/ limestone water table, optional 0.61 m limestone blocks & interior drywall."""
        if z_bot <= 0.01:
            wall_box(g_trim, axis, c_out, -0.025, 0.26, a0, a1, 0.00, 0.36, m_lst, normal_sign, frame)
            zb_b = 0.36
        else:
            zb_b = z_bot
        if slender_blocks and zb_b <= 0.40 and z_top >= 9.0:
            # Break outer brick cleanly around the 2 proud buff limestone accent blocks (Z=1.35..1.82 & 6.75..7.22 -> 0 SAT!)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, zb_b, 1.35, m_brk, normal_sign, frame)
            wall_box(g_trim, axis, c_out, -0.016, 0.26, a0, a1, 1.35, 1.82, m_lst, normal_sign, frame)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 1.82, 6.75, m_brk, normal_sign, frame)
            wall_box(g_trim, axis, c_out, -0.016, 0.26, a0, a1, 6.75, 7.22, m_lst, normal_sign, frame)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 7.22, z_top, m_brk, normal_sign, frame)
        elif slender_blocks and zb_b >= 4.90 and z_top >= 9.0:
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, zb_b, 6.75, m_brk, normal_sign, frame)
            wall_box(g_trim, axis, c_out, -0.016, 0.26, a0, a1, 6.75, 7.22, m_lst, normal_sign, frame)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 7.22, z_top, m_brk, normal_sign, frame)
        else:
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, zb_b, z_top, m_brk, normal_sign, frame)
        # Interior drywall liner behind pier on 1F & 2F (trimmed at outer corners & 2 mm clear of brick -> 0 SAT!)
        da0, da1 = a0 + trim_dry_a0, a1 - trim_dry_a1
        if da1 - da0 > 0.01:
            if zb_b < 3.55:
                wall_box(g_int, axis, c_out, 0.262, WALL_T, da0 + 0.001, da1 - 0.001, max(Z_F1 + 0.001, zb_b + 0.001), min(Z_C1 - 0.001, z_top), m_dry, normal_sign, frame)
            if z_top > Z_F2:
                wall_box(g_int, axis, c_out, 0.262, WALL_T, da0 + 0.001, da1 - 0.001, max(Z_F2 + 0.001, zb_b + 0.001), min(Z_C2 - 0.001, z_top), m_dry, normal_sign, frame)

    def add_window_unit(axis, c_out, a0, a1, z0, z1, normal_sign, frame, n_panes=2, is_door=False, d_frame=0.14, d_wall=WALL_T):
        """Crisp silver-anodized curtainwall/window unit w/ clear vision glass + airtight 4-sided interior drywall reveals (0 brick sliver!)."""
        mw = 0.055
        md = 0.12 if (d_frame + 0.12 < d_wall - 0.01) else 0.11
        # Exterior perimeter frame (head, sill, jambs — 1 mm shadow line at z0/z1 avoids float32 world-space seam jitter!)
        zf0, zf1 = z0 + 0.001, z1 - 0.001
        af0, af1 = a0 + 0.001, a1 - 0.001
        wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, af0, af0 + mw, zf0, zf1, m_slv, normal_sign, frame)
        wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, af1 - mw, af1, zf0, zf1, m_slv, normal_sign, frame)
        wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, af0 + mw + 0.001, af1 - mw - 0.001, zf0, zf0 + mw, m_slv, normal_sign, frame)
        wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, af0 + mw + 0.001, af1 - mw - 0.001, zf1 - mw, zf1, m_slv, normal_sign, frame)
        # Interior 4-sided warm ivory drywall liner snugly meeting back of aluminum frame (d_frame+md = 0.26 -> ZERO exposed brick sliver in int_02!)
        if d_frame + md + 0.005 < d_wall:
            di0 = d_frame + md + 0.001
            wall_box(g_int, axis, c_out, di0, d_wall, af0, af0 + 0.044, zf0, zf1, m_dry, normal_sign, frame)
            wall_box(g_int, axis, c_out, di0, d_wall, af1 - 0.044, af1, zf0, zf1, m_dry, normal_sign, frame)
            wall_box(g_int, axis, c_out, di0, d_wall, af0 + 0.045, af1 - 0.045, zf0, zf0 + 0.044, m_dry, normal_sign, frame)
            wall_box(g_int, axis, c_out, di0, d_wall, af0 + 0.045, af1 - 0.045, zf1 - 0.044, zf1, m_dry, normal_sign, frame)
        gm = d_frame + md * 0.5
        if is_door:
            z_tr = z0 + 2.20
            am = 0.5 * (af0 + af1)
            wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, af0 + mw + 0.001, af1 - mw - 0.001, z_tr - 0.035, z_tr + 0.035, m_slv, normal_sign, frame)
            wall_box(g_glaze, axis, c_out, gm - 0.012, gm + 0.012, af0 + mw + 0.001, af1 - mw - 0.001, z_tr + 0.036, zf1 - mw - 0.001, m_gls, normal_sign, frame)
            for la, lb, pull_side in [(af0 + mw + 0.01, am - 0.008, +1), (am + 0.008, af1 - mw - 0.01, -1)]:
                sw = 0.075
                wall_box(g_glaze, axis, c_out, d_frame + 0.01, d_frame + md - 0.01, la, lb, zf0 + mw + 0.001, z0 + 0.28, m_chp, normal_sign, frame)
                wall_box(g_glaze, axis, c_out, d_frame + 0.01, d_frame + md - 0.01, la, la + sw, z0 + 0.281, z_tr - 0.036, m_chp, normal_sign, frame)
                wall_box(g_glaze, axis, c_out, d_frame + 0.01, d_frame + md - 0.01, lb - sw, lb, z0 + 0.281, z_tr - 0.036, m_chp, normal_sign, frame)
                wall_box(g_glaze, axis, c_out, d_frame + 0.01, d_frame + md - 0.01, la + sw + 0.001, lb - sw - 0.001, z_tr - 0.11, z_tr - 0.036, m_chp, normal_sign, frame)
                wall_box(g_glaze, axis, c_out, gm - 0.012, gm + 0.012, la + sw + 0.001, lb - sw - 0.001, z0 + 0.281, z_tr - 0.111, m_gls, normal_sign, frame)
                ha = (lb - sw + 0.018) if pull_side > 0 else (la + 0.018)
                wall_box(g_glaze, axis, c_out, d_frame - 0.035, d_frame + 0.009, ha, ha + 0.028, z0 + 0.92, z0 + 1.28, m_stl, normal_sign, frame)
        else:
            ia0, ia1 = af0 + mw + 0.001, af1 - mw - 0.001
            step = (ia1 - ia0) / n_panes
            for p in range(n_panes):
                pa = ia0 + p * step + (0.026 if p > 0 else 0.0)
                pb = ia0 + (p + 1) * step - (0.026 if p < n_panes - 1 else 0.0)
                wall_box(g_glaze, axis, c_out, gm - 0.012, gm + 0.012, pa, pb, zf0 + mw + 0.001, zf1 - mw - 0.001, m_gls, normal_sign, frame)
                if p < n_panes - 1:
                    mx = ia0 + (p + 1) * step
                    wall_box(g_glaze, axis, c_out, d_frame, d_frame + md, mx - 0.025, mx + 0.025, zf0 + mw + 0.001, zf1 - mw - 0.001, m_slv, normal_sign, frame)

    def add_2story_bay(axis, c_out, a0, a1, normal_sign, frame, mode="brick_spandrel",
                       door_1f=False, skip_1f=False, blind_core=False, skybridge_2f=False):
        """Build 1 vertical bay (2.235 m) across 1F & 2F (Z=0.00..9.40) matching VOA CAD & src_01b/01c!"""
        if not skip_1f:
            # Base limestone water table (0.00..0.36; or 0.00..0.15 threshold for door!)
            if door_1f:
                wall_box(g_trim, axis, c_out, -0.025, 0.26, a0, a1, 0.00, Z_F1, m_lst, normal_sign, frame)
                add_window_unit(axis, c_out, a0, a1, Z_F1, 3.55, normal_sign, frame, is_door=True)
            elif blind_core:
                # CRITICAL SP-SRC-01c FINDING: East Core bays are -0.076 m RECESSED BLIND BRICK + limestone bands!
                wall_box(g_trim, axis, c_out, -0.025, 0.26, a0, a1, 0.00, 0.36, m_lst, normal_sign, frame)
                wall_box(g_brick, axis, c_out, 0.076, 0.26, a0, a1, 0.36, 3.30, m_brk, normal_sign, frame)
                wall_box(g_trim, axis, c_out, -0.015, 0.26, a0, a1, 3.30, 3.55, m_lst, normal_sign, frame)
                wall_box(g_int, axis, c_out, 0.26, WALL_T, a0, a1, Z_F1, Z_C1, m_dry, normal_sign, frame)
            else:
                wall_box(g_trim, axis, c_out, -0.025, 0.26, a0, a1, 0.00, 0.36, m_lst, normal_sign, frame)
                wall_box(g_int, axis, c_out, 0.262, WALL_T, a0 + 0.001, a1 - 0.001, Z_F1 + 0.001, 0.359, m_dry, normal_sign, frame)
                add_window_unit(axis, c_out, a0, a1, 0.36, 3.55, normal_sign, frame, n_panes=2)

            # Inter-story spandrel (Z = 3.55..5.25)
            if skybridge_2f:
                # Stop brick cleanly at Z_F2_BOT (4.55) so 2F opens walkably level into V6 Fowler Skybridge Collar!
                wall_box(g_brick, axis, c_out, 0.076, 0.26, a0, a1, 3.55, Z_F2_BOT, m_brk, normal_sign, frame)
            elif mode == "metal_spandrel":
                # SE Orthogonal Return (S42): flush off-white/cream composite metal spandrel (2 vertical panels!)
                am = 0.5 * (a0 + a1)
                wall_box(g_metal, axis, c_out, 0.08, 0.26, a0, am - 0.008, 3.55, 5.25, m_crm, normal_sign, frame)
                wall_box(g_metal, axis, c_out, 0.08, 0.26, am + 0.008, a1, 3.55, 5.25, m_crm, normal_sign, frame)
                wall_box(g_metal, axis, c_out, 0.14, 0.26, am - 0.008, am + 0.008, 3.55, 5.25, m_blk, normal_sign, frame)
            elif blind_core:
                wall_box(g_brick, axis, c_out, 0.076, 0.26, a0, a1, 3.55, 8.15, m_brk, normal_sign, frame)
            else:
                # Standard running-bond brick spandrel + cream limestone sill (5.10..5.25)
                wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 3.55, 5.10, m_brk, normal_sign, frame)
                wall_box(g_trim, axis, c_out, -0.020, 0.26, a0, a1, 5.10, 5.25, m_lst, normal_sign, frame)
        else:
            # 2F-only bay above 1F V3 flat roof (Z = 5.00..9.40)
            wall_box(g_trim, axis, c_out, -0.020, 0.26, a0, a1, 5.00, 5.25, m_lst, normal_sign, frame)

        # 2F Window (5.25..8.15) OR Open Skybridge Portal (Z_F2..Z_C2) + FULL Interior Drywall Spandrel/Header Liner!
        if skybridge_2f:
            # Cased dark-bronze walkthrough portal directly into V6 Fowler Skybridge Gallery (level floor Z = Z_F2 = 4.85!)
            wall_box(g_metal, axis, c_out, 0.002, WALL_T - 0.002, a0 + 0.001, a0 + 0.055, Z_F2 + 0.001, Z_C2 - 0.001, m_blk, normal_sign, frame)
            wall_box(g_metal, axis, c_out, 0.002, WALL_T - 0.002, a1 - 0.055, a1 - 0.001, Z_F2 + 0.001, Z_C2 - 0.001, m_blk, normal_sign, frame)
            wall_box(g_metal, axis, c_out, 0.002, WALL_T - 0.002, a0 + 0.056, a1 - 0.056, Z_C2 - 0.055, Z_C2 - 0.001, m_blk, normal_sign, frame)
            wall_box(g_int, axis, c_out, 0.002, WALL_T - 0.002, a0 + 0.001, a1 - 0.001, Z_F2_BOT + 0.001, Z_F2 - 0.001, m_oak, normal_sign, frame)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 8.85, 9.40, m_brk, normal_sign, frame)
        else:
            if not blind_core:
                # Warm ivory interior drywall behind 2F sill spandrel (Z_F2..5.25) & header (8.15..Z_C2) -> ZERO exposed brick indoors!
                wall_box(g_int, axis, c_out, 0.262, WALL_T, a0 + 0.001, a1 - 0.001, Z_F2 + 0.001, 5.249, m_dry, normal_sign, frame)
                add_window_unit(axis, c_out, a0, a1, 5.25, 8.15, normal_sign, frame, n_panes=2)
                wall_box(g_int, axis, c_out, 0.262, WALL_T, a0 + 0.001, a1 - 0.001, 8.151, Z_C2 - 0.001, m_dry, normal_sign, frame)
            else:
                wall_box(g_int, axis, c_out, 0.262, WALL_T, a0 + 0.001, a1 - 0.001, Z_F2 + 0.001, Z_C2 - 0.001, m_dry, normal_sign, frame)
            wall_box(g_trim, axis, c_out, -0.018, 0.26, a0, a1, 8.15, 8.42, m_lst, normal_sign, frame)
            wall_box(g_brick, axis, c_out, 0.00, 0.26, a0, a1, 8.42, 9.40, m_brk, normal_sign, frame)

    def add_3bay_group(axis, c_out, a_start, normal_sign, frame, mode="brick_spandrel",
                       door_idx=-1, skip_1f=False, blind_core=False, total_w=7.920, skybridge_idx=-1):
        """Exact VOA CAD 3-Bay Group fitting cleanly within total_w (0.000 m pier overshoot -> 0 SAT!)."""
        pw = 0.610
        bw = (total_w - 2.0 * pw) / 3.0
        z_bot = 5.00 if skip_1f else 0.00
        for b in range(3):
            ba0 = a_start + b * (bw + pw)
            ba1 = ba0 + bw
            add_2story_bay(axis, c_out, ba0, ba1, normal_sign, frame, mode=mode,
                           door_1f=(b == door_idx), skip_1f=skip_1f, blind_core=blind_core,
                           skybridge_2f=(b == skybridge_idx))
            if b < 2:
                add_pier(axis, c_out, ba1, ba1 + pw, z_bot, 9.40, normal_sign, frame, slender_blocks=True)

    def add_3f_clerestory_run(axis, c_out, a0, a1, normal_sign, frame, n_bays, blind_panel=False, col_ends=True,
                              trim_belt_a0=0.0, trim_belt_a1=0.0, trim_rec_a0=0.0, trim_rec_a1=0.0):
        """Recessed -0.55 m 3F clerestory ribbon (Z=9.65..13.35) + continuous limestone belt (9.40..9.65)
        + free-standing cylindrical painted steel columns (dia 0.26 m) at -0.22 m (0 corner SAT!)."""
        # Continuous Indiana limestone belt course (+0.04 m proud drip, Z=9.40..9.65)
        wall_box(g_trim, axis, c_out, -0.04, 0.62, a0 + trim_belt_a0, a1 - trim_belt_a1, Z_BELT0, Z_BELT1, m_lst, normal_sign, frame)
        # Recessed -0.55 m 3F ribbon wall/glazing (Z=9.65..13.35, cleanly under Z=13.35 soffit!)
        c_rec = c_out - normal_sign * 0.55
        ra0, ra1 = a0 + trim_rec_a0, a1 - trim_rec_a1
        bay_w = (ra1 - ra0) / n_bays
        for b in range(n_bays):
            ba0 = ra0 + b * bay_w
            ba1 = ba0 + bay_w
            if blind_panel:
                wall_box(g_metal, axis, c_rec, 0.00, 0.14, ba0 + 0.012, ba1 - 0.012, Z_BELT1, 13.35, m_crm, normal_sign, frame)
                wall_box(g_metal, axis, c_rec, 0.04, 0.14, ba0 + 0.001, ba0 + 0.010, Z_BELT1, 13.35, m_blk, normal_sign, frame)
                wall_box(g_metal, axis, c_rec, 0.04, 0.14, ba1 - 0.010, ba1 - 0.001, Z_BELT1, 13.35, m_blk, normal_sign, frame)
                wall_box(g_int, axis, c_rec, 0.142, 0.24, ba0 + 0.002, ba1 - 0.002, Z_BELT1 + 0.002, Z_C3 - 0.002, m_dry, normal_sign, frame)
            else:
                wall_box(g_metal, axis, c_rec, 0.00, 0.16, ba0 + 0.001, ba1 - 0.001, Z_BELT1, 10.10, m_crm, normal_sign, frame)
                wall_box(g_int, axis, c_rec, 0.162, 0.24, ba0 + 0.002, ba1 - 0.002, Z_BELT1 + 0.002, 10.098, m_dry, normal_sign, frame)
                add_window_unit(axis, c_rec, ba0, ba1, 10.10, Z_C3, normal_sign, frame, n_panes=2, d_frame=0.02, d_wall=0.24)
                wall_box(g_metal, axis, c_rec, 0.00, 0.16, ba0 + 0.001, ba1 - 0.001, Z_C3, 13.35, m_crm, normal_sign, frame)
        # Free-standing cylindrical painted steel columns (dia 0.26 m) standing on limestone belt Z=9.65 up to soffit Z=13.35!
        c_col = c_out - normal_sign * 0.22
        start_i = 0 if col_ends else 1
        end_i = n_bays + 1 if col_ends else n_bays
        for i in range(start_i, end_i):
            pos = ra0 + i * bay_w
            if axis == "v":
                g_metal.add_cyl_z(pos, c_col, Z_BELT1, 13.35, 0.13, 0.13, 14, m_crm, frame=frame)
            else:
                g_metal.add_cyl_z(c_col, pos, Z_BELT1, 13.35, 0.13, 0.13, 14, m_crm, frame=frame)

    # ==========================================================================
    # A. VOLUME V2 — 3-STORY ORTHOGONAL EAST WING (Grid B: u_b in [0.00..9.491], v_b in [0.00..28.244])
    # ==========================================================================
    # 1. South SE Orthogonal Return (S40-S44: v_b = 0.000, u_b in [0.000..9.491], normal = -v)
    add_pier("v", 0.000, 0.140, 0.555, 0.00, 9.40, -1, "gb")                            # Kink pier S44 (clear of S45!)
    add_3bay_group("v", 0.000, 0.555, -1, "gb", mode="metal_spandrel", total_w=7.920)   # S42 3-bay metal spandrel!
    add_pier("v", 0.000, 8.475, 9.491, 0.00, 9.40, -1, "gb", trim_dry_a1=0.34)          # SE corner pier S40 (drywall trimmed!)
    add_3f_clerestory_run("v", 0.000, 0.16, 9.491, -1, "gb", n_bays=3, col_ends=True, trim_belt_a1=0.62, trim_rec_a1=0.79)

    # 2. East Elevation (S15-S39: u_b = 9.491, v_b in [0.000..28.244], normal = +u)
    add_pier("u", 9.491, 0.262, 1.015, 0.00, 9.40, +1, "gb", trim_dry_a0=0.078)         # SE corner flush brick (0 white seam!)
    # Black dome architectural wall sconce on SE corner pier (Z=2.55 m, SP-SRC-01c!)
    g_metal.add_cyl_z(9.62, 0.62, 2.48, 2.66, 0.15, 0.06, 12, m_blk, frame="gb")
    # Main East Entrance 3-bay group (v_b = 1.015..8.940; bay 0 = double glazed "Hanley Hall" doors!)
    add_3bay_group("u", 9.491, 1.015, +1, "gb", mode="brick_spandrel", door_idx=0, total_w=7.925)
    # Stainless square accessibility push-button bollard in East plaza in front of doors (SP-SRC-01c!)
    g_metal.add_box(10.65, 10.81, 1.08, 1.24, 0.00, 1.08, m_stl, frame="gb")
    # Wide pier S34 (8.940..10.159)
    add_pier("u", 9.491, 8.940, 10.159, 0.00, 9.40, +1, "gb")
    # East Core Wall Recessed BLIND BRICK Bays S20-S33 (bay 2 opens on 2F into walkable V6 Fowler Skybridge!)
    add_3bay_group("u", 9.491, 10.159, +1, "gb", blind_core=True, total_w=7.925, skybridge_idx=2)
    # Recessed dark service door tucked directly beneath 2F Fowler Skybridge (Z=0.36..2.18, proud on blind brick recess -> 0 SAT!)
    wall_box(g_metal, "u", 9.491, 0.02, 0.074, 15.92, 16.90, 0.362, 2.18, m_blk, +1, "gb")
    # Wide pier S20 (18.084..19.304)
    add_pier("u", 9.491, 18.084, 19.304, 0.00, 9.40, +1, "gb")
    # NE Projecting Wing 3-Bay Glazed Group (S17: v_b = 19.304..27.228) + NE pier (27.228..28.244)
    add_3bay_group("u", 9.491, 19.304, +1, "gb", mode="brick_spandrel", total_w=7.924)
    add_pier("u", 9.491, 27.228, 28.244, 0.00, 9.40, +1, "gb", trim_dry_a1=0.34)
    # 3F East Clerestory: glazed over South Lobby (0.55..8.94), BLIND off-white panels over Core (8.94..19.30), glazed over NE (19.30..27.69)!
    add_3f_clerestory_run("u", 9.491, 0.55, 8.940, +1, "gb", n_bays=3, blind_panel=False, col_ends=False, trim_belt_a0=0.07, trim_rec_a0=0.24)
    add_3f_clerestory_run("u", 9.491, 8.940, 19.304, +1, "gb", n_bays=4, blind_panel=True, col_ends=True)
    add_3f_clerestory_run("u", 9.491, 19.304, 27.69, +1, "gb", n_bays=3, blind_panel=False, col_ends=False, trim_belt_a1=0.07, trim_rec_a1=0.24)
    # Corner limestone belt wraps at SE & NE corners (non-overlapping!)
    g_trim.add_box(8.871, 9.531, -0.04, 0.62, Z_BELT0, Z_BELT1, m_lst, frame="gb")
    g_trim.add_box(8.871, 9.531, 27.624, 28.284, Z_BELT0, Z_BELT1, m_lst, frame="gb")

    # 3. North-Projecting 3F East Wing — North Face (S10-S14: v_b = 28.244, u_b in [-0.458..9.491], normal = +v)
    add_pier("v", 28.244, -0.458, 0.557, 0.00, 9.40, +1, "gb", trim_dry_a0=0.34)
    add_3bay_group("v", 28.244, 0.557, +1, "gb", mode="brick_spandrel", total_w=7.920)
    add_pier("v", 28.244, 8.477, 9.229, 0.00, 9.40, +1, "gb", trim_dry_a1=0.078)        # NE corner flush brick (0 white seam!)
    add_3f_clerestory_run("v", 28.244, -0.458, 8.871, +1, "gb", n_bays=3, col_ends=True, trim_rec_a0=0.55, trim_rec_a1=0.17)

    # 4. East Wing — West Return Face (V2 West: u_b = -0.458, projecting 4.81 m North of V3 at v_b=23.43..28.244,
    #    plus 2F/3F upper wall above V3 flat roof from v_gb_in_n..23.43, SP-SRC-03!)
    v_gb_in_n = gb_v_at_sp_v(-0.458, 18.085)
    v_gb_3f_in = gb_v_at_sp_v(0.092, 17.535)
    add_pier("u", -0.458, 27.228, 27.982, 0.00, 9.40, -1, "gb", trim_dry_a1=0.078)      # NW East Wing corner flush brick!
    add_2story_bay("u", -0.458, 24.988, 27.228, -1, "gb", mode="brick_spandrel")        # Ground+2F S08 bay!
    add_pier("u", -0.458, 23.46, 24.988, 0.00, 9.40, -1, "gb")
    # Upper 2F West return above V3 Z=5.00 roof (extended seamlessly down to v_gb_in_n -> ZERO 2F brick corner crack in r01_probe_ext_01!)
    add_2story_bay("u", -0.458, 21.196, 23.431, -1, "gb", skip_1f=True)
    add_pier("u", -0.458, 20.586, 21.196, 5.00, 9.40, -1, "gb", slender_blocks=True)
    add_2story_bay("u", -0.458, 18.725, 20.586, -1, "gb", skip_1f=True)
    if 18.725 - (v_gb_in_n + 0.002) > 0.02:
        add_pier("u", -0.458, v_gb_in_n + 0.002, 18.725, 5.00, 9.40, -1, "gb")
    # 3F West Return Clerestory cleanly from v_gb_3f_in + 0.24 up to 27.624 (meets 3F North clerestory watertight!)
    add_3f_clerestory_run("u", -0.458, max(v_gb_in_n + 0.02, 18.55), 27.624, -1, "gb", n_bays=3, col_ends=False,
                          trim_rec_a0=max(0.0, (v_gb_3f_in + 0.28) - max(v_gb_in_n + 0.02, 18.55)), trim_rec_a1=0.17)

    # ==========================================================================
    # B. VOLUME V1a & V1b — 3-STORY ANGLED MAIN SPINE & SW NOSE (Grid A: +13.86 deg!)
    # ==========================================================================
    # 1. South Elevation (S45-S69: v_sp = 0.000, u_sp = 0.000..36.910, normal = -v)
    add_pier("v", 0.000, 0.000, 1.016, 0.00, 9.40, -1, "sp", trim_dry_a0=0.34)          # SW corner pier S69 (drywall trimmed!)
    add_3bay_group("v", 0.000, 1.016, -1, "sp", mode="brick_spandrel", total_w=7.920)   # Group 4 (SW Nose)
    add_pier("v", 0.000, 8.936, 10.155, 0.00, 9.40, -1, "sp")                           # Wide Pier 3 (1.219 m)
    add_3bay_group("v", 0.000, 10.155, -1, "sp", mode="brick_spandrel", total_w=7.920)  # Group 3
    add_pier("v", 0.000, 18.075, 19.294, 0.00, 9.40, -1, "sp")                          # Wide Pier 2
    add_3bay_group("v", 0.000, 19.294, -1, "sp", mode="brick_spandrel", total_w=7.920)  # Group 2
    add_pier("v", 0.000, 27.214, 28.433, 0.00, 9.40, -1, "sp")                          # Wide Pier 1
    add_3bay_group("v", 0.000, 28.433, -1, "sp", mode="brick_spandrel", total_w=7.920)  # Group 1
    add_pier("v", 0.000, 36.353, 36.820, 0.00, 9.40, -1, "sp")                          # South hinge kink pier S45
    # Continuous 3F Clerestory Ribbon & 13 Cylindrical Columns along entire South Spine (SP-SRC-01b!)
    add_3f_clerestory_run("v", 0.000, 0.62, 36.820, -1, "sp", n_bays=12, col_ends=True, trim_rec_a0=0.17, trim_rec_a1=0.22)

    # EXACT CLOSED 15-DEG SOUTH KINK HINGE SEAL (seals ext_03 & int_06/09 far-left sky slot with 0 SAT!)
    kink_brk_xy = [sp_xy(36.822, 0.0), gb_xy(0.0, 0.0), gb_xy(0.138, 0.0), gb_xy(0.138, 0.258), sp_xy(36.822, 0.258)]
    g_trim.add_prism_xy([sp_xy(36.822, -0.025), gb_xy(0.0, -0.025), gb_xy(0.138, -0.025), gb_xy(0.138, 0.258), sp_xy(36.822, 0.258)], 0.00, 0.36, m_lst)
    g_brick.add_prism_xy(kink_brk_xy, 0.36, 9.40, m_brk)
    g_trim.add_prism_xy([sp_xy(36.822, -0.04), gb_xy(0.0, -0.04), gb_xy(0.158, -0.04), gb_xy(0.158, 0.618), sp_xy(36.822, 0.618)], Z_BELT0, Z_BELT1, m_lst)
    kink_dry_xy = [sp_xy(36.822, 0.262), gb_xy(0.138, 0.262), gb_xy(0.138, WALL_T), sp_xy(36.822, WALL_T)]
    g_int.add_prism_xy(kink_dry_xy, Z_F1, Z_C1, m_dry)
    g_int.add_prism_xy(kink_dry_xy, Z_F2, Z_C2, m_dry)
    # 3F Recessed Clerestory Kink Corner Closure (v = 0.55..0.79, Z = 9.65..13.35 -> ZERO sky slot in int_09!)
    g_metal.add_prism_xy([sp_xy(36.602, 0.55), gb_xy(0.158, 0.55), gb_xy(0.158, 0.71), sp_xy(36.602, 0.71)], Z_BELT1, 13.35, m_crm)
    g_int.add_prism_xy([sp_xy(36.602, 0.712), gb_xy(0.158, 0.712), gb_xy(0.158, 0.788), sp_xy(36.602, 0.788)], Z_F3, Z_C3, m_dry)

    # 2. SW 3-Story Nose — West End Wall (S70-S82: u_sp = 0.000, v_sp = 0.000..9.956, normal = -u)
    add_pier("u", 0.000, 0.262, 1.012, 0.00, 9.40, -1, "sp", trim_dry_a0=0.078)         # SW corner flush brick (0 white seam!)
    add_3bay_group("u", 0.000, 1.012, -1, "sp", mode="brick_spandrel", total_w=7.920)
    add_pier("u", 0.000, 8.932, 9.956, 0.00, 9.40, -1, "sp", trim_dry_a1=0.34)
    add_3f_clerestory_run("u", 0.000, 0.62, 9.916, -1, "sp", n_bays=3, col_ends=True, trim_rec_a0=0.17, trim_rec_a1=0.20)
    # Corner belt wrap at SW corner (non-overlapping!)
    g_trim.add_box(-0.04, 0.62, -0.04, 0.62, Z_BELT0, Z_BELT1, m_lst, frame="sp")

    # 3. SW Nose North Step-In & Corner Jog (0 white sliver, 0 3F corner notch, 0 SAT!)
    add_pier("v", 9.956, 0.262, 1.017, 0.00, 9.40, +1, "sp", trim_dry_a0=0.078)
    add_pier("u", 1.044, 9.983, 12.369, 0.00, 9.40, -1, "sp", trim_dry_a1=0.34)
    add_pier("v", 12.369, 1.306, 9.153, 0.00, 9.40, +1, "sp", trim_dry_a0=0.078)
    # Flush brick closure closing the 27 mm water-table setback at V1b/V1a inside corner (Z=0.36..9.40 -> ZERO white sliver in r01_probe_ext_02!)
    wall_box(g_brick, "v", 12.369, 0.00, 0.26, 9.154, 9.180, 0.36, 9.40, m_brk, +1, "sp")
    add_3f_clerestory_run("v", 12.369, 1.084, 9.140, +1, "sp", n_bays=3, col_ends=True, trim_rec_a0=0.65, trim_rec_a1=0.00)
    # Tight L-shaped limestone belt hugging actual SW Nose NW step-in walls (0 overlap w/ West or North belt!)
    g_trim.add_box(0.622, 1.084, 9.336, 9.996, Z_BELT0, Z_BELT1, m_lst, frame="sp")
    g_trim.add_box(1.004, 1.664, 9.998, 11.747, Z_BELT0, Z_BELT1, m_lst, frame="sp")
    g_trim.add_box(1.004, 1.082, 11.749, 12.409, Z_BELT0, Z_BELT1, m_lst, frame="sp")
    # Seal 3F recessed West step-in wall + NW corner block cleanly -> ZERO NW corner notch in ext_08 & 0 SAT!
    wall_box(g_metal, "u", 1.044, 0.55, 0.70, 9.41, 11.55, Z_BELT1 + 0.002, 13.348, m_crm, -1, "sp")
    wall_box(g_metal, "v", 9.956, 0.55, 0.70, 0.794, 1.592, Z_BELT1 + 0.002, 13.348, m_crm, +1, "sp")
    g_metal.add_box(1.594, 1.732, 11.552, 11.819, Z_BELT1 + 0.002, 13.348, m_crm, frame="sp")

    # 4. West Turnaround Recessed Main Entry (S88-S96: u_sp = 9.180, v_sp = 12.369..18.085, normal = -u, SP-SRC-05!)
    add_pier("u", 9.180, 12.396, 13.005, 0.00, 9.40, -1, "sp", trim_dry_a0=0.34)
    # Flush brick Z=0.36..9.40 closing the 25 mm water-table clearance at inside corner -> ZERO white sliver in r01_probe_ext_02!
    wall_box(g_brick, "u", 9.180, 0.00, 0.26, 12.371, 12.395, 0.36, 9.40, m_brk, -1, "sp")
    # 2.897 m Double Glazed "Hanley Hall" Doors (v_sp = 13.005..15.902, raised landing Z=0.55..3.55!)
    wall_box(g_trim, "u", 9.180, -0.02, 0.26, 13.005, 15.902, 0.00, 0.55, m_lst, -1, "sp")
    add_window_unit("u", 9.180, 13.005, 15.902, 0.55, 3.55, -1, "sp", is_door=True)
    wall_box(g_brick, "u", 9.180, 0.00, 0.26, 13.005, 15.902, 3.55, 5.10, m_brk, -1, "sp")
    wall_box(g_trim, "u", 9.180, -0.02, 0.26, 13.005, 15.902, 5.10, 5.25, m_lst, -1, "sp")
    wall_box(g_int, "u", 9.180, 0.262, WALL_T, 13.006, 15.901, Z_F2 + 0.001, 5.249, m_dry, -1, "sp")
    add_window_unit("u", 9.180, 13.005, 15.902, 5.25, 8.15, -1, "sp", n_panes=2)
    wall_box(g_int, "u", 9.180, 0.262, WALL_T, 13.006, 15.901, 8.151, Z_C2 - 0.001, m_dry, -1, "sp")
    wall_box(g_trim, "u", 9.180, -0.018, 0.26, 13.005, 15.902, 8.15, 8.42, m_lst, -1, "sp")
    wall_box(g_brick, "u", 9.180, 0.00, 0.26, 13.005, 15.902, 8.42, 9.40, m_brk, -1, "sp")
    # S91 pier (15.902..16.410) + S93 glazed sidelight bay (16.410..17.823) + solid NW corner brick pier (17.825..18.085 -> ZERO black crack!)
    add_pier("u", 9.180, 15.902, 16.410, 0.00, 9.40, -1, "sp")
    g_metal.add_cyl_z(9.05, 16.16, 2.55, 2.73, 0.14, 0.06, 12, m_blk, frame="sp")
    add_2story_bay("u", 9.180, 16.410, 17.820, -1, "sp", mode="brick_spandrel")
    add_pier("u", 9.180, 17.821, 18.085, 0.00, 9.40, -1, "sp", trim_dry_a1=0.264)
    add_3f_clerestory_run("u", 9.180, 12.41, 17.46, -1, "sp", n_bays=2, col_ends=True, trim_belt_a1=0.02, trim_rec_a0=0.0, trim_rec_a1=0.30)

    # 5. Set-Back 3-Story Main Spine — North Upper Wall (V1a North: v_sp = 18.085, u_sp = 9.180..u_sp_n_max ~ 40.79 m, SP-SRC-03!)
    # Includes ALL 3 3-bay groups + Bay 10 across the entire East half above V3 (fixes R01-F02 missing 2F North Spine windows!)
    u_sp_n_max = sp_u_at_gb_u(18.085, -0.458)  # ~ 40.79 m meeting V2 West cleanly!
    u_sp_3f_in = sp_u_at_gb_u(17.535, 0.092)   # Exact 3F recessed clerestory corner intersection!
    add_pier("v", 18.085, 9.442, 10.60, 5.00, 9.40, +1, "sp", trim_dry_a0=0.088)
    add_3bay_group("v", 18.085, 10.60, +1, "sp", skip_1f=True, total_w=7.920)          # Group 1 (West)
    add_pier("v", 18.085, 18.52, 19.74, 5.00, 9.40, +1, "sp")
    add_3bay_group("v", 18.085, 19.74, +1, "sp", skip_1f=True, total_w=7.920)          # Group 2 (Mid)
    add_pier("v", 18.085, 27.66, 28.88, 5.00, 9.40, +1, "sp")
    add_3bay_group("v", 18.085, 28.88, +1, "sp", skip_1f=True, total_w=7.920)          # Group 3 (East — matches src_03!)
    add_pier("v", 18.085, 36.80, 37.76, 5.00, 9.40, +1, "sp")
    add_2story_bay("v", 18.085, 37.76, 39.76, +1, "sp", skip_1f=True)                  # Bay 10 (East corner — matches src_03!)
    add_pier("v", 18.085, 39.76, u_sp_n_max - 0.30, 5.00, 9.40, +1, "sp")
    # 3F North Clerestory Ribbon extending ALL THE WAY to u_sp_3f_in - 0.04 (10 continuous bays -> ZERO 3F corner hole!)
    add_3f_clerestory_run("v", 18.085, 9.14, u_sp_n_max - 0.30, +1, "sp", n_bays=10, col_ends=True,
                          trim_rec_a0=0.80, trim_rec_a1=(u_sp_n_max - 0.30) - (u_sp_3f_in - 0.04))

    # EXACT WATERTIGHT NORTH INSIDE-CORNER SEAL (2F Brick/Drywall + Belt + 3F Clerestory Miter -> f3_hinge_open_exterior_rays == 0!)
    g_brick.add_prism_xy([sp_xy(u_sp_n_max - 0.298, 18.085), gb_xy(-0.459, v_gb_in_n - 0.002),
                          gb_xy(-0.459, v_gb_in_n - 0.26), sp_xy(u_sp_n_max - 0.298, 17.825)], 5.00, 9.40, m_brk)
    g_int.add_prism_xy([sp_xy(u_sp_n_max - 0.298, 17.822), gb_xy(-0.456, v_gb_in_n - 0.262),
                        gb_xy(-0.118, v_gb_in_n - 0.262), sp_xy(u_sp_n_max - 0.298, 17.745)], Z_F2 + 0.001, Z_C2 - 0.001, m_dry)
    g_trim.add_prism_xy([sp_xy(u_sp_n_max - 0.298, 18.125), gb_xy(-0.498, v_gb_in_n - 0.002),
                         gb_xy(-0.459, v_gb_in_n - 0.62), sp_xy(u_sp_n_max - 0.298, 17.465)], Z_BELT0, Z_BELT1, m_lst)
    # Complete watertight 3F inside corner post connecting sp(u_sp_3f_in-0.04, 17.535) to gb(0.092, v_gb_3f_in+0.28) — ZERO leak rays, 0 SAT!
    g_metal.add_prism_xy([sp_xy(u_sp_3f_in - 0.038, 17.535), gb_xy(0.092, v_gb_3f_in + 0.278),
                          gb_xy(0.252, v_gb_3f_in + 0.278), sp_xy(u_sp_3f_in - 0.038, 17.375)], Z_BELT1 + 0.001, 13.349, m_crm)
    g_int.add_prism_xy([sp_xy(u_sp_3f_in - 0.038, 17.372), gb_xy(0.254, v_gb_3f_in + 0.278),
                        gb_xy(0.332, v_gb_3f_in + 0.278), sp_xy(u_sp_3f_in - 0.038, 17.295)], Z_F3 + 0.001, Z_C3 - 0.001, m_dry)

    # ==========================================================================
    # C. VOLUME V3 — 1-STORY NORTH PLAYGROUND CLASSROOM WING (Z = 0.00..5.00 m, EPDM = 4.79 m!)
    # ==========================================================================
    # Exact Grid B v-coordinate where V3 West (-30.925) meets V1a North (v_sp = 18.085) -> 100% WATERTIGHT & 0 SAT!
    v3_west_s = gb_v_at_sp_v(-30.925, 18.085) + 0.002  # Flush brick corner meeting V1a North (0 vertical sliver!)

    # Top champagne-silver parapet fascia (Z = 4.10..5.00 m) with dark vertical joint reveals
    def add_v3_fascia(axis, c_out, a0, a1, normal_sign, n_panels):
        pw = (a1 - a0) / n_panels
        for p in range(n_panels):
            pa, pb = a0 + p * pw, a0 + (p + 1) * pw
            wall_box(g_metal, axis, c_out, -0.02, 0.28, pa + 0.008, pb - 0.008, 4.10, Z_V3_TOP, m_chp, normal_sign, "gb")
            wall_box(g_metal, axis, c_out, 0.02, 0.28, pa, pa + 0.008, 4.10, Z_V3_TOP, m_blk, normal_sign, "gb")
            wall_box(g_metal, axis, c_out, 0.02, 0.28, pb - 0.008, pb, 4.10, Z_V3_TOP, m_blk, normal_sign, "gb")

    # V3 West wall brick + paired terracotta mechanical intake louvers + north punched window (extended cleanly to v3_west_s!)
    wall_box(g_trim, "u", -30.925, -0.02, 0.26, v3_west_s, 23.433, 0.00, 0.36, m_lst, -1, "gb")
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, v3_west_s, 13.10, 0.36, 4.10, m_brk, -1, "gb")
    # Paired terracotta-red horizontal-blade mechanical intake louvers (v_b = 13.10..15.80, Z = 1.15..3.55!)
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 13.10, 15.80, 0.36, 1.15, m_brk, -1, "gb")
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 13.10, 15.80, 3.55, 4.10, m_brk, -1, "gb")
    wall_box(g_metal, "u", -30.925, 0.10, 0.26, 13.10, 15.80, 1.15, 3.55, m_blk, -1, "gb")  # Dark louver plenum backing
    for lv_k in range(18):
        zl = 1.22 + lv_k * 0.128
        wall_box(g_metal, "u", -30.925, 0.01, 0.08, 13.14, 14.40, zl, zl + 0.065, m_lvr, -1, "gb")
        wall_box(g_metal, "u", -30.925, 0.01, 0.08, 14.50, 15.76, zl, zl + 0.065, m_lvr, -1, "gb")
    wall_box(g_metal, "u", -30.925, 0.01, 0.09, 14.40, 14.50, 1.15, 3.55, m_lvr, -1, "gb")
    # Solid brick mid-pier + North punched classroom window (v_b = 18.20..20.20, Z = 1.15..3.55)
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 15.80, 18.20, 0.36, 4.10, m_brk, -1, "gb")
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 18.20, 20.20, 0.36, 1.15, m_brk, -1, "gb")
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 18.20, 20.20, 3.55, 4.10, m_brk, -1, "gb")
    add_window_unit("u", -30.925, 18.20, 20.20, 1.15, 3.55, -1, "gb", n_panes=2)
    wall_box(g_brick, "u", -30.925, 0.00, 0.26, 20.20, 23.433, 0.36, 4.10, m_brk, -1, "gb")
    # Interior drywall liner behind V3 West brick wall (stopped cleanly at v_b = 23.08 clear of North wall!)
    wall_box(g_int, "u", -30.925, 0.26, WALL_T, v3_west_s + 0.30, 18.20, Z_F1, Z_C1_V3, m_dry, -1, "gb")
    wall_box(g_int, "u", -30.925, 0.26, WALL_T, 20.20, 23.08, Z_F1, Z_C1_V3, m_dry, -1, "gb")
    add_v3_fascia("u", -30.925, v3_west_s, 23.433, -1, 5)
    # EXACT WATERTIGHT 1F CLOSURE ALONG V1a NORTH (v_sp = 18.085) FROM V1a NW PIER (9.442) TO V3 WEST (-30.927) -> 0 SLIVER, 0 SAT!
    u_sp_v3w = sp_u_at_gb_u(18.085, -30.927)
    u_sp_v3w_chp = sp_u_at_gb_u(18.105, -30.948)
    wall_box(g_trim, "v", 18.085, -0.02, 0.26, 9.442, u_sp_v3w_chp, 0.00, 0.36, m_lst, +1, "sp")
    wall_box(g_brick, "v", 18.085, 0.00, 0.26, 9.442, u_sp_v3w, 0.36, 4.10, m_brk, +1, "sp")
    wall_box(g_metal, "v", 18.085, -0.02, 0.258, 9.442, u_sp_v3w_chp, 4.10, Z_V3_TOP, m_chp, +1, "sp")
    wall_box(g_int, "v", 18.085, 0.262, WALL_T, 9.530, u_sp_v3w, Z_F1 + 0.001, Z_C1 - 0.001, m_dry, +1, "sp")

    # V3 North Face — West Classroom Wall (S02: u_b = -30.64..-18.512, clear of West wall -30.925..-30.645 -> 0 SAT!)
    wall_box(g_trim, "v", 23.431, -0.02, 0.26, -30.64, -18.512, 0.00, 0.36, m_lst, +1, "gb")
    wall_box(g_brick, "v", 23.431, 0.00, 0.26, -30.64, -28.40, 0.36, 4.10, m_brk, +1, "gb")
    wall_box(g_int, "v", 23.431, 0.26, WALL_T, -30.58, -28.40, Z_F1, Z_C1_V3, m_dry, +1, "gb")
    add_window_unit("v", 23.431, -28.40, -20.20, 0.36, 4.10, +1, "gb", n_panes=4)
    wall_box(g_brick, "v", 23.431, 0.00, 0.26, -20.20, -18.512, 0.36, 4.10, m_brk, +1, "gb")
    wall_box(g_int, "v", 23.431, 0.26, WALL_T, -20.20, -18.512, Z_F1, Z_C1_V3, m_dry, +1, "gb")
    add_v3_fascia("v", 23.431, -30.64, -18.512, +1, 6)

    # V3 North Face — Recessed Metal Playground Entry Alcove (S03-S05: u_b = -18.512..-12.952, recessed to v_b = 21.298!)
    # Champagne-silver metal cheek walls (West u_b=-18.512 & East u_b=-12.952, v_b=21.298..23.431)
    g_metal.add_box(-18.512, -18.23, 21.298, 23.431, 0.00, 4.10, m_chp, frame="gb")
    g_metal.add_box(-13.23, -12.952, 21.298, 23.431, 0.00, 4.10, m_chp, frame="gb")
    # Recessed back wall (v_b = 21.298): champagne metal panel + glazed playground door & sidelight (SP-SRC-04!)
    wall_box(g_metal, "v", 21.298, 0.00, 0.26, -18.23, -15.60, 0.00, 4.10, m_chp, +1, "gb")
    wall_box(g_int, "v", 21.298, 0.26, WALL_T, -18.23, -15.60, Z_F1, Z_C1_V3, m_dry, +1, "gb")
    wall_box(g_trim, "v", 21.298, 0.00, 0.26, -15.60, -13.23, 0.00, Z_F1, m_lst, +1, "gb")
    add_window_unit("v", 21.298, -15.60, -13.23, Z_F1, 4.10, +1, "gb", is_door=True)
    # Overhanging Alcove Metal Canopy projecting +1.15 m North (cleanly between adjacent V3 fascias -> 0 SAT!)
    g_metal.add_box(-18.510, -12.954, 21.298, 24.581, 4.10, Z_V3_TOP, m_chp, frame="gb")

    # V3 North Face — East 7-Bay Playground Classroom Curtainwall (stopped cleanly at -0.49 clear of V2 West -> 0 SAT!)
    wall_box(g_trim, "v", 23.431, -0.02, 0.26, -12.952, -0.49, 0.00, 0.22, m_lst, +1, "gb")
    add_window_unit("v", 23.431, -12.952, -0.49, 0.22, 4.10, +1, "gb", n_panes=7)
    add_v3_fascia("v", 23.431, -12.952, -0.49, +1, 6)

    # V3 Black EPDM Flat Roof Deck (Z = 4.55..4.79 m, cleanly inside parapet walls -> ZERO leaks!)
    # Polygon bounded by u_b in [-30.65, -0.46], North at v_b = 23.15 (notched around alcove), South at V1a North (v_sp = 18.085)!
    v3_roof_poly = [
        gb_xy(-30.65, gb_v_at_sp_v(-30.65, 18.085)),
        gb_xy(-0.46, gb_v_at_sp_v(-0.46, 18.085)),
        gb_xy(-0.46, 23.15),
        gb_xy(-12.95, 23.15),
        gb_xy(-12.95, 21.30),
        gb_xy(-18.51, 21.30),
        gb_xy(-18.51, 23.15),
        gb_xy(-30.65, 23.15),
    ]
    g_roof.add_prism_xy(v3_roof_poly, 4.55, Z_V3_EPDM, m_epd)

    # ==========================================================================
    # D. VOLUME V4 (EAST CANOPY), V5 (WEST CANOPY & STAIRS) & V6 (2F FOWLER SKYBRIDGE COLLAR)
    # ==========================================================================
    # 1. East Courtyard Cantilevered Canopy (V4: u_b = 9.491..12.56, v_b = 0.90..8.94, Z = 4.05..5.00 m -> X_max <= -752.84!)
    g_metal.add_box(9.491, 12.56, 0.90, 8.94, 4.05, 5.00, m_chp, frame="gb")
    # Crisp dark open-joint vertical panel reveal seams strictly proud on outer faces (0 SAT!)
    for k_c in range(1, 6):
        vc = 0.90 + k_c * (8.94 - 0.90) / 6.0
        g_metal.add_box(12.56, 12.576, vc - 0.010, vc + 0.010, 4.06, 4.99, m_blk, frame="gb")
    for k_c in (1, 2):
        uc = 9.491 + k_c * (12.56 - 9.491) / 3.0
        g_metal.add_box(uc - 0.010, uc + 0.010, 0.884, 0.90, 4.06, 4.99, m_blk, frame="gb")
        g_metal.add_box(uc - 0.010, uc + 0.010, 8.94, 8.956, 4.06, 4.99, m_blk, frame="gb")
    # "HANLEY HALL" exterior header plaque above East entrance doors under canopy (TL quadrant)
    g_metal.add_sign_panel("u", 9.491, 1.45, 2.85, 3.60, 4.00, +1, m_sgn, m_blk, depth=0.025,
                           uv_rect=(0.01, 0.51, 0.49, 0.99), frame="gb")

    # 2. West Turnaround Cantilevered Canopy & Grounded Exterior Concrete Stairs (V5: Z >= 0.000 m!, SP-SRC-05!)
    g_metal.add_box(5.78, 9.180, 12.50, 18.20, 4.05, 4.95, m_chp, frame="sp")
    for k_c in range(1, 5):
        vc = 12.50 + k_c * (18.20 - 12.50) / 5.0
        g_metal.add_box(5.764, 5.78, vc - 0.010, vc + 0.010, 4.06, 4.94, m_blk, frame="sp")
    # "HANLEY HALL" exterior header plaque above West entrance doors
    g_metal.add_sign_panel("u", 9.180, 13.75, 15.15, 3.60, 4.00, -1, m_sgn, m_blk, depth=0.025,
                           uv_rect=(0.01, 0.51, 0.49, 0.99), frame="sp")
    # Grounded West Entry Landing (Z = 0.00..0.55 m, stopped at 9.144 -> 11 mm clear of -0.025 limestone sill -> 0 SAT at 6 mm!)
    g_trim.add_box(6.20, 9.144, 12.60, 18.06, 0.00, 0.55, m_cnc, frame="sp")
    g_trim.add_monolithic_stair_flight(12.88, 15.80, 4.80, 6.20, 0.00, 0.55, 4, m_cnc,
                                       run_axis="u", soffit_t=0.00, frame="sp")
    # Sloped brick stair cheek walls w/ sloped Indiana limestone coping + matte-black steel picket handrail (matches SP-SRC-05 1:1!)
    for cv_w in (12.58, 15.80):
        g_brick.add_sloped_box_u(4.80, 6.19, cv_w, cv_w + 0.28, 0.00, 0.00, 0.34, 0.89, m_brk, frame="sp")
        g_trim.add_sloped_box_u(4.78, 6.21, cv_w - 0.02, cv_w + 0.30, 0.34, 0.89, 0.45, 1.00, m_lst, frame="sp")
        yc = cv_w + 0.14
        g_metal.add_sloped_box_u(4.84, 6.18, yc - 0.022, yc + 0.022, 0.96, 1.51, 1.00, 1.55, m_blk, frame="sp")
        g_metal.add_sloped_box_u(4.84, 6.18, yc - 0.020, yc + 0.020, 0.62, 1.17, 0.65, 1.20, m_blk, frame="sp")
        for pk in range(6):
            px = 4.88 + pk * (6.12 - 4.88) / 5.0
            t = (px - 4.80) / (6.20 - 4.80)
            z_cop = 0.45 + t * (1.00 - 0.45) - 0.01
            z_top_r = 0.96 + ((px - 4.84) / (6.18 - 4.84)) * (1.51 - 0.96)
            g_metal.add_cyl_z(px, yc, z_cop, z_top_r, 0.011, 0.011, 6, m_blk, frame="sp")
    # Continuous matte-black steel perimeter guardrail along unguarded 0.55 m West landing drop-off outside sidelight (fixes R01-F02!)
    for zg0, zg1 in [(1.46, 1.50), (1.06, 1.09), (0.68, 0.71)]:
        g_metal.add_box(6.24, 6.28, 16.08, 18.00, zg0, zg1, m_blk, frame="sp")       # West landing rail
        g_metal.add_box(6.282, 9.08, 17.96, 18.00, zg0, zg1, m_blk, frame="sp")      # North landing rail
    for gv in (16.12, 16.75, 17.38, 17.98):
        g_metal.add_cyl_z(6.26, gv, 0.55, 1.46, 0.014, 0.014, 8, m_blk, frame="sp")
    for gu in (7.10, 8.05, 9.02):
        g_metal.add_cyl_z(gu, 17.98, 0.55, 1.46, 0.014, 0.014, 8, m_blk, frame="sp")

    # 3. 2nd-Floor Fowler Memorial House Skybridge Collar (V6: u_b = 9.491..12.32 -> X_max <= -752.88 m!)
    sb_u0, sb_u1 = 9.491, 12.320
    sb_v0, sb_v1 = 15.05, 18.57
    # Hollow walkable elevated skybridge collar: level floor deck (Z_F2_BOT..Z_F2 = 4.55..4.85!), roof slab (8.25..8.85)!
    g_metal.add_box(sb_u0, sb_u1, sb_v0, sb_v1, Z_F2_BOT, Z_F2, m_sky, frame="gb")     # Soffit & level 2F floor deck!
    g_metal.add_box(sb_u0, sb_u1, sb_v0, sb_v1, Z_C2, 8.85, m_sky, frame="gb")         # Roof & top parapet
    # South skybridge wall w/ iconic 2-pane picture window (SP-SRC-01c, SP-SRC-02!)
    g_metal.add_box(sb_u0, sb_u1, sb_v0, sb_v0 + 0.18, Z_F2, 5.65, m_sky, frame="gb")
    g_metal.add_box(sb_u0, sb_u1, sb_v0, sb_v0 + 0.18, 7.85, Z_C2, m_sky, frame="gb")
    g_metal.add_box(sb_u0, sb_u0 + 0.52, sb_v0, sb_v0 + 0.18, 5.65, 7.85, m_sky, frame="gb")
    g_metal.add_box(sb_u1 - 0.32, sb_u1, sb_v0, sb_v0 + 0.18, 5.65, 7.85, m_sky, frame="gb")
    add_window_unit("v", sb_v0, sb_u0 + 0.52, sb_u1 - 0.32, 5.65, 7.85, -1, "gb", n_panes=2, d_frame=0.03, d_wall=0.18)
    # North skybridge wall (4-course cool-gray metal rainscreen + interior drywall + window!)
    g_metal.add_box(sb_u0, sb_u1, sb_v1 - 0.18, sb_v1, Z_F2, 5.65, m_sky, frame="gb")
    g_metal.add_box(sb_u0, sb_u1, sb_v1 - 0.18, sb_v1, 7.85, Z_C2, m_sky, frame="gb")
    g_metal.add_box(sb_u0, sb_u0 + 0.52, sb_v1 - 0.18, sb_v1, 5.65, 7.85, m_sky, frame="gb")
    g_metal.add_box(sb_u1 - 0.32, sb_u1, sb_v1 - 0.18, sb_v1, 5.65, 7.85, m_sky, frame="gb")
    add_window_unit("v", sb_v1, sb_u0 + 0.52, sb_u1 - 0.32, 5.65, 7.85, +1, "gb", n_panes=2, d_frame=0.03, d_wall=0.18)
    # Clean architectural glazed end bulkhead cap at X = -752.84 m (boundary of Hanley Hall asset)
    g_metal.add_box(sb_u1 - 0.16, sb_u1, sb_v0 + 0.18, sb_v1 - 0.18, Z_F2, 5.65, m_sky, frame="gb")
    g_metal.add_box(sb_u1 - 0.16, sb_u1, sb_v0 + 0.18, sb_v1 - 0.18, 7.85, Z_C2, m_sky, frame="gb")
    add_window_unit("u", sb_u1, sb_v0 + 0.18, sb_v1 - 0.18, 5.65, 7.85, +1, "gb", n_panes=2, d_frame=0.02, d_wall=0.16)
    # Crisp 4-course horizontal dark rainscreen joint grooves on South skybridge face (SP-SRC-01c!)
    for z_j in (5.65, 6.75, 7.85):
        g_metal.add_box(sb_u0 + 0.02, sb_u0 + 0.50, sb_v0 - 0.012, sb_v0 + 0.004, z_j - 0.010, z_j + 0.010, m_blk, frame="gb")

    # ==========================================================================
    # E. ICONIC 5:12 DARK-BRONZE STANDING-SEAM HIPPED ROOF + WHITE SOFFIT + 15.20 m WELL (V1c)
    # ==========================================================================
    # 1. Deep Overhanging Paneled White Metal Soffit (Z = 13.35..13.45) + Multi-Stepped Dark-Bronze Fascia (12.80..13.45)
    # Build exact outer eave perimeter points matching OSM way/283275000 & src_08!
    # V2 East Wing eave polygon (Grid B): u_b in [-2.15, 11.25], v_b in [-1.85, 30.09] (clipped SW at u_b = 0.00!)
    # V1a+V1b Spine eave polygon (Grid A): u_sp in [-1.65, 36.91+0.48], v_sp in [-1.45, 19.535] (stepped to 13.82 at SW nose!)
    def add_parallel_ribs_on_poly(top_pts, e_dir, rib_spacing=0.95, hw=0.018, rh=0.042):
        """Universal 2D polygon scanline rib emitter: strictly parallel standing-seam ribs on ANY 3- or 4-vert roof facet!"""
        ex = Vector((e_dir.x, e_dir.y, 0.0))
        if ex.length < 1e-6:
            return
        ex.normalize()
        ey = Vector((-ex.y, ex.x, 0.0))
        orig = top_pts[0]
        pts2 = [((p - orig).dot(ex), (p - orig).dot(ey), p) for p in top_pts]
        s_vals = [x[0] for x in pts2]
        s_min, s_max = min(s_vals), max(s_vals)
        span = s_max - s_min
        if span < 0.55:
            return
        n_ribs = max(2, int(span / rib_spacing))
        n_v = len(pts2)
        for r in range(1, n_ribs):
            sr = s_min + (r / n_ribs) * span
            hits = []
            for i in range(n_v):
                s0, t0, p0_3 = pts2[i]
                s1, t1, p1_3 = pts2[(i + 1) % n_v]
                ds = s1 - s0
                if abs(ds) < 1e-6:
                    continue
                if (s0 <= sr <= s1) or (s1 <= sr <= s0):
                    u_f = (sr - s0) / ds
                    if -1e-5 <= u_f <= 1.0 + 1e-5:
                        u_f = max(0.0, min(1.0, u_f))
                        hits.append((t0 + u_f * (t1 - t0), p0_3.lerp(p1_3, u_f)))
            if len(hits) < 2:
                continue
            hits.sort(key=lambda x: x[0])
            t_lo, p_lo = hits[0]
            t_hi, p_hi = hits[-1]
            seg_len = (p_hi - p_lo).length
            if seg_len < 0.48:
                continue
            # Cleanly inset from hip/valley edges so adjacent slope ribs NEVER collide -> 0 SAT!
            inset_f = min(0.20, 0.14 * seg_len) / seg_len
            rb = p_lo.lerp(p_hi, inset_f) + Vector((0, 0, 0.001))
            rt = p_hi.lerp(p_lo, inset_f) + Vector((0, 0, 0.001))
            if (rt - rb).length < 0.30:
                continue
            g_roof.add_quad_prism(
                rb - ex * hw, rb + ex * hw, rt + ex * hw, rt - ex * hw,
                rb - ex * hw + Vector((0, 0, rh)), rb + ex * hw + Vector((0, 0, rh)),
                rt + ex * hw + Vector((0, 0, rh)), rt - ex * hw + Vector((0, 0, rh)),
                m_rfb
            )

    def add_roof_slope_with_ribs(p0, p1, p2, p3, thick=0.14, rib_spacing=0.95, rib_e_dir=None):
        """Watertight dark-bronze sloped roof deck + strictly PARALLEL 3D raised standing-seam ribs across full facet!"""
        q0 = p0 + Vector((0, 0, thick))
        q1 = p1 + Vector((0, 0, thick))
        q2 = p2 + Vector((0, 0, thick))
        q3 = p3 + Vector((0, 0, thick))
        g_roof.add_quad_prism(p0, p1, p2, p3, q0, q1, q2, q3, m_rfb)
        e_dir = rib_e_dir if rib_e_dir is not None else (p1 - p0).normalized()
        add_parallel_ribs_on_poly([q0, q1, q2, q3], e_dir, rib_spacing=rib_spacing)

    def add_eave_fascia_edge(pa, pb, z_bot=Z_EAVE_DRIP, z_top=Z_SOFFIT, thick=0.06):
        """Multi-stepped dark-bronze eave fascia cleanly outside the white soffit perimeter (0 corner/soffit SAT!)."""
        d = pb - pa
        L = d.length
        if L < 0.05:
            return
        tx, ty = d.x / L, d.y / L
        nx, ny = ty, -tx
        nv = Vector((nx, ny, 0.0))
        # Upper stepped drip fascia strictly outward [0.00..thick] so zero overlap with soffit slab!
        p0 = Vector((pa.x, pa.y, z_bot + 0.16))
        p1 = Vector((pb.x, pb.y, z_bot + 0.16))
        p2 = Vector((pb.x, pb.y, z_bot + 0.16)) + nv * thick
        p3 = Vector((pa.x, pa.y, z_bot + 0.16)) + nv * thick
        g_roof.add_quad_prism(p0, p1, p2, p3,
                              p0 + Vector((0, 0, z_top - z_bot - 0.16)), p1 + Vector((0, 0, z_top - z_bot - 0.16)),
                              p2 + Vector((0, 0, z_top - z_bot - 0.16)), p3 + Vector((0, 0, z_top - z_bot - 0.16)), m_rfb)
        # Stepped lower bevel band strictly outward [0.00..thick*0.65] (Z = 12.80..12.96)
        l0 = Vector((pa.x, pa.y, z_bot))
        l1 = Vector((pb.x, pb.y, z_bot))
        l2 = Vector((pb.x, pb.y, z_bot)) + nv * (thick * 0.65)
        l3 = Vector((pa.x, pa.y, z_bot)) + nv * (thick * 0.65)
        g_roof.add_quad_prism(l0, l1, l2, l3,
                              l0 + Vector((0, 0, 0.16)), l1 + Vector((0, 0, 0.16)),
                              l2 + Vector((0, 0, 0.16)), l3 + Vector((0, 0, 0.16)), m_rfb)

    # Exact unified 3-story soffit slab (Z = 13.35..13.45 m, crisp matte cream white under entire overhang!)
    # Outer CCW eave polygon combining V1b + V1a + V2 cleanly with the iconic 15.0 deg kink!
    # Compute exact intersection of V1a South eave (v_sp = -1.45) and V2 South eave (v_b = -1.85):
    u_sp_kink_s = sp_u_at_gb_u(-1.45, 0.0)
    # Compute exact intersection of V1a North eave (v_sp = 19.535) and V2 West eave (u_b = -2.15):
    u_sp_kink_n = sp_u_at_gb_u(19.535, -2.15)
    v_gb_kink_n = gb_v_at_sp_v(-2.15, 19.535)

    eave_ring_xy = [
        sp_xy(-1.65, -1.45),         # 0: SW Nose SW eave corner (X = -802.66, Y = -319.26? Wait check bounds!)
        sp_xy(u_sp_kink_s, -1.45),   # 1: South 15-deg kink eave corner
        gb_xy(11.24, -1.85),         # 2: SE East Wing eave corner
        gb_xy(11.24, 30.08),         # 3: NE East Wing eave corner
        gb_xy(-2.15, 30.08),         # 4: NW East Wing eave corner
        gb_xy(-2.15, v_gb_kink_n),   # 5: Inner N valley where V2 West eave meets V1a North eave
        sp_xy(7.73, 19.535),         # 6: V1a NW eave corner (above West Entry Canopy)
        sp_xy(7.73, 13.82),          # 7: Step-in valley to SW Nose North eave
        sp_xy(-1.65, 13.82),         # 8: SW Nose NW eave corner (X = -805.81!)
    ]
    # Check exact Y_min of SW Nose SW eave so we stay within baseline Y_min = -318.55 m!
    # sp_xy(-1.65, -1.45) -> X = -801.41 - 1.60 + 0.35 = -802.66, Y = -317.46 - 0.40 - 1.41 = -319.27 -> clamp overhang to -0.95 m on SW!
    eave_ring_xy = [
        sp_xy(-1.20, -0.82),         # 0: SW Nose SW eave corner (Y = -318.54 m == exact OSM O18!)
        sp_xy(sp_u_at_gb_u(-0.82, 0.0), -0.82),  # 1: South 15-deg kink eave corner
        gb_xy(11.20, -1.75),         # 2: SE East Wing eave corner
        gb_xy(11.20, 29.95),         # 3: NE East Wing eave corner (Y = -278.5 m == exact OSM!)
        gb_xy(-2.10, 29.95),         # 4: NW East Wing eave corner
        gb_xy(-2.10, gb_v_at_sp_v(-2.10, 19.50)),  # 5: Inner N valley
        sp_xy(7.78, 19.50),          # 6: V1a NW eave corner
        sp_xy(7.78, 13.80),          # 7: Step-in valley
        sp_xy(-1.20, 13.80),         # 8: SW Nose NW eave corner (X = -805.88 -> use -1.10 -> X = -805.78!)
    ]
    eave_ring_xy[0] = sp_xy(-1.05, -0.82)
    eave_ring_xy[8] = sp_xy(-1.05, 13.80)

    # Emit continuous overhanging white paneled soffit slab (Z = 13.35..13.44 m, 10 mm cleanly under Z_SOFFIT roof -> 0 SAT!)
    g_metal.add_prism_xy(eave_ring_xy, 13.35, Z_SOFFIT - 0.01, m_crm)
    # Emit continuous multi-stepped dark-bronze fascia around ALL 9 outer eave edges (trim reflex corners E1, E5 & E7 -> 0 SAT!)
    for i_e in range(len(eave_ring_xy)):
        xa, ya = eave_ring_xy[i_e]
        xb, yb = eave_ring_xy[(i_e + 1) % len(eave_ring_xy)]
        pa, pb = Vector((xa, ya, 0.0)), Vector((xb, yb, 0.0))
        d = (pb - pa).normalized()
        if i_e in (1, 5, 7):
            pa = pa + d * 0.08
        if (i_e + 1) % len(eave_ring_xy) in (1, 5, 7):
            pb = pb - d * 0.08
        add_eave_fascia_edge(pa, pb)

    # 2. Exact 5:12 Standing-Seam Hipped Roof Slopes + Central Recessed Mechanical Roof Well (V1c, Z = 15.20 m!)
    # Outer roof eave spring elevation = Z_SOFFIT = 13.45 m; ridge ring = Z_RIDGE_A (15.55 m) / Z_RIDGE_B (15.58 m)!
    # Key inner ridge/well ring vertices (forming watertight quad roof slopes with ZERO holes & ZERO SAT!):
    # Well V1c rectangle in Grid A: u_sp in [13.5, 34.0], v_sp in [5.5, 12.6] (top rim Z = 15.55 m, recessed EPDM Z = 15.20 m!)
    # East Wing V2 ridge in Grid B: u_b = 4.60, v_b in [4.80, 23.40] at Z = 15.58 m!
    # SW Nose V1b ridge in Grid A: v_sp = 6.20, u_sp in [4.20, 13.50] at Z = 15.55 m!
    def add_tri_roof_with_ribs(p0, p1, p_apex, thick=0.14, rib_spacing=0.95, rib_e_dir=None):
        """Watertight triangular hip roof facet (eave p0->p1 rising to apex p_apex) + parallel scanline standing-seam ribs!"""
        q0 = p0 + Vector((0, 0, thick))
        q1 = p1 + Vector((0, 0, thick))
        qa = p_apex + Vector((0, 0, thick))
        vs = [g_roof.bm.verts.new(p) for p in (p0, p1, p_apex, q0, q1, qa)]
        faces = []
        for idxs in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
            f = g_roof._add_face([vs[i] for i in idxs], m_rfb)
            if f:
                faces.append(f)
        cent = sum((v.co for v in vs), Vector()) / 6.0
        vol6 = sum((v0.co - cent).dot((v1.co - cent).cross(v2.co - cent))
                   for f in faces for v0, v1, v2 in [(f.verts[0], f.verts[k], f.verts[k + 1]) for k in range(1, len(f.verts) - 1)])
        if vol6 < 0:
            bmesh.ops.reverse_faces(g_roof.bm, faces=faces)
        e_dir = rib_e_dir if rib_e_dir is not None else (p1 - p0).normalized()
        add_parallel_ribs_on_poly([q0, q1, qa], e_dir, rib_spacing=rib_spacing)

    E = [Vector((x, y, Z_SOFFIT)) for x, y in eave_ring_xy]
    E_S_MID = sp(13.50, -0.82, Z_SOFFIT)
    R_SW = sp(4.20, 5.50, Z_RIDGE_A)            # SW Nose hip apex (exact v=5.50 coplanar with W_SW -> 100% planar slope, 0 SAT!)
    W_SW = sp(13.50, 5.50, Z_RIDGE_A)           # Well SW ridge corner
    W_SE = sp(34.20, 5.50, Z_RIDGE_A)           # Well SE ridge corner
    W_NE = sp(34.20, 12.60, Z_RIDGE_A)          # Well NE ridge corner
    W_NW = sp(13.50, 12.60, Z_RIDGE_A)          # Well NW ridge corner
    R_E_S = gb(4.60, 4.80, Z_RIDGE_B)           # East Wing South hip apex (Z=15.58)
    R_E_N = gb(4.60, 23.40, Z_RIDGE_B)          # East Wing North hip apex (Z=15.58)

    # Slight 2 mm inset on shared E_S_MID->W_SW seam prevents float32 world-space seam jitter at X = -793 m -> 0 SAT!
    e_dir_s = (E[1] - E[0]).normalized()
    w_dir_s = (W_SE - W_SW).normalized()
    add_tri_roof_with_ribs(E[8], E[0], R_SW)                                                         # 1. SW Nose West Hip
    add_roof_slope_with_ribs(E[0], E_S_MID - e_dir_s * 0.002, W_SW - w_dir_s * 0.002, R_SW)          # 2. SW Nose South Slope
    add_roof_slope_with_ribs(E_S_MID + e_dir_s * 0.002, E[1], W_SE, W_SW + w_dir_s * 0.002)          # 3. Main Spine South Slope
    add_roof_slope_with_ribs(E[1], E[2], R_E_S, W_SE)            # 4. East Wing South Hip
    add_roof_slope_with_ribs(E[2], E[3], R_E_N, R_E_S)           # 5. East Wing East Slope
    add_tri_roof_with_ribs(E[3], E[4], R_E_N)                    # 6. East Wing North Hip
    add_roof_slope_with_ribs(E[4], E[5], W_NE, R_E_N)            # 7. East Wing West Return Slope
    add_roof_slope_with_ribs(E[5], E[6], W_NW, W_NE)             # 8. Main Spine North Slope
    add_roof_slope_with_ribs(E[6], E[7], R_SW, W_NW)             # 9. V1a West Step-In Slope
    add_tri_roof_with_ribs(E[7], E[8], R_SW)                     # 10. SW Nose North Slope
    # Exact planar triangular valley crests with parallel standing-seam ribs aligned to adjacent wing ridges (fixes R01-F03!)
    e_dir_ew = (R_E_N - R_E_S).normalized()
    add_tri_roof_with_ribs(R_E_S, R_E_N, W_NE, thick=0.14, rib_spacing=0.95, rib_e_dir=e_dir_ew)
    add_tri_roof_with_ribs(R_E_S, W_NE, W_SE, thick=0.14, rib_spacing=0.95, rib_e_dir=e_dir_ew)
    add_tri_roof_with_ribs(W_SW, W_NW, R_SW, thick=0.14, rib_spacing=0.95, rib_e_dir=(W_SW - R_SW).normalized())

    # Central Recessed Flat Gray EPDM Mechanical Roof Well (V1c: u_sp in [13.5..34.2], v_sp in [5.5..12.6], Z = 15.20 m!)
    g_roof.add_box(13.50, 34.20, 5.50, 12.60, 14.95, Z_WELL, m_wll, frame="sp")
    # Inner vertical curb walls around well perimeter rising from Z_WELL (15.20) to Z_RIDGE_A (15.55)
    g_roof.add_box(13.50, 34.20, 5.50, 5.72, Z_WELL, Z_RIDGE_A, m_rfb, frame="sp")
    g_roof.add_box(13.50, 34.20, 12.38, 12.60, Z_WELL, Z_RIDGE_A, m_rfb, frame="sp")
    g_roof.add_box(13.50, 13.72, 5.72, 12.38, Z_WELL, Z_RIDGE_A, m_rfb, frame="sp")
    g_roof.add_box(33.98, 34.20, 5.72, 12.38, Z_WELL, Z_RIDGE_A, m_rfb, frame="sp")
    # Two low white rectangular rooftop RTU / skylight equipment curbs inside V1c well (SP-SRC-08, SP-SRC-12: Z=15.20..15.66!)
    g_roof.add_box(19.20, 23.40, 7.60, 10.40, Z_WELL, 15.62, m_rtu, frame="sp")
    g_roof.add_box(26.10, 29.80, 7.80, 10.20, Z_WELL, 15.66, m_rtu, frame="sp")
    g_roof.add_cyl_z(24.80, 9.00, Z_WELL, 15.58, 0.36, 0.36, 14, m_stl, frame="sp")  # Exhaust vent stack (src_08!)



# ==============================================================================
# 5. FULL WALKABLE 3-STORY INTERIOR ARCHITECTURE, STAIRS, ELEVATOR & FURNISHINGS
# ==============================================================================
def build_interior(M, g_int, g_furn, g_stairs, g_fix, asset_col, root):
    m_dry = M["Mat_Int_Drywall"]
    m_sag = M["Mat_Int_AccentSage"]
    m_ltl = M["Mat_Int_LobbyTile"]
    m_oak = M["Mat_Int_OakPlank"]
    m_act = M["Mat_Int_ACT_Ceil"]
    m_rtl = M["Mat_Int_RestroomTile"]
    m_crp = M["Mat_Int_CarpetCharcoal"]
    m_rug = M["Mat_Int_PlayRug"]
    m_wal = M["Mat_Wood_Walnut"]
    m_brc = M["Mat_Wood_Birch"]
    m_stn = M["Mat_Stone_Counter"]
    m_stl = M["Mat_Metal_Stainless"]
    m_brs = M["Mat_Metal_Brass"]
    m_prc = M["Mat_Porcelain_White"]
    m_lth = M["Mat_Leather_Club"]
    m_fab = M["Mat_Fabric_Chair"]
    m_crd = M["Mat_Child_Red"]
    m_cgd = M["Mat_Child_Gold"]
    m_fol = M["Mat_Foliage_Indoor"]
    m_fll = M["Mat_Foliage_Light"]
    m_epx = M["Mat_Int_EpoxyMech"]
    m_ktl = M["Mat_Int_KitchenTile"]
    m_red = M["Mat_Safety_Red"]
    m_blk = M["Mat_Metal_DarkBlack"]
    m_slv = M["Mat_Mullion_Silver"]
    m_gls = M["Mat_Glass_ClearVision"]
    m_obs = M["Mat_Glass_OneWayObs"]
    m_led = M["Mat_Light_LED"]
    m_ded = M["Mat_Sign_Dedication"]
    m_sgn = M["Mat_Sign_DoorExit"]
    m_elv = M["Mat_Sign_ElevFix"]
    m_dsp = M["Mat_Sign_Displays"]
    m_brd3 = M["Mat_Sign_Boardroom3F"]

    def add_glass_storefront(u_pos, v0, v1, z0, z1, door_v0, door_v1, frame="gb"):
        """Sleek silver-framed interior glass storefront partition w/ wide open double-doorway (encloses 2F MFRI & 3F Boardroom!)."""
        zd = min(z1 - 0.12, z0 + 2.25)
        # Base aluminum sill & ceiling head channel across glass segments
        for sv0, sv1 in [(v0, door_v0), (door_v1, v1)]:
            if sv1 - sv0 < 0.25:
                continue
            g_int.add_box(u_pos - 0.04, u_pos + 0.04, sv0, sv1, z0, z0 + 0.08, m_slv, frame=frame)
            g_int.add_box(u_pos - 0.04, u_pos + 0.04, sv0, sv1, z1 - 0.08, z1, m_slv, frame=frame)
            n_p = max(1, int((sv1 - sv0) / 1.35))
            dw = (sv1 - sv0) / n_p
            for k in range(n_p + 1):
                mv = sv0 + k * dw
                g_int.add_box(u_pos - 0.04, u_pos + 0.04, mv - 0.025, mv + 0.025, z0 + 0.081, z1 - 0.081, m_slv, frame=frame)
            for k in range(n_p):
                gv0 = sv0 + k * dw + 0.026
                gv1 = sv0 + (k + 1) * dw - 0.026
                if gv1 - gv0 > 0.06:
                    g_int.add_box(u_pos - 0.008, u_pos + 0.008, gv0, gv1, z0 + 0.081, z1 - 0.081, m_gls, frame=frame)
        # Door transom header + glass transom above open double doorway (door_v0..door_v1)
        g_int.add_box(u_pos - 0.04, u_pos + 0.04, door_v0 + 0.026, door_v1 - 0.026, zd, zd + 0.06, m_slv, frame=frame)
        g_int.add_box(u_pos - 0.04, u_pos + 0.04, door_v0 + 0.026, door_v1 - 0.026, z1 - 0.08, z1, m_slv, frame=frame)
        g_int.add_box(u_pos - 0.008, u_pos + 0.008, door_v0 + 0.026, door_v1 - 0.026, zd + 0.061, z1 - 0.081, m_gls, frame=frame)

    # --------------------------------------------------------------------------
    # Helper: Partition wall w/ 1 or more real open doorways + ajar wood doors & stainless lever handles!
    # --------------------------------------------------------------------------
    def add_partition(axis, c_pos, a0, a1, z0, z1, frame, mat_w=None, door_c=None, door_cs=None,
                      door_w=0.96, ajar=True, obs_win=False, swing_dir=+1):
        mw = mat_w if mat_w is not None else m_dry
        ht = INT_T * 0.5
        doors = []
        if door_cs is not None:
            doors = sorted(door_cs)
        elif door_c is not None:
            doors = [door_c]
        if doors:
            zd = min(z1 - 0.10, z0 + 2.15)
            cur = a0
            for dc in doors:
                da0, da1 = dc - door_w * 0.5, dc + door_w * 0.5
                if da0 - cur > 0.04:
                    if axis == "v":
                        g_int.add_box(cur, da0, c_pos - ht, c_pos + ht, z0, z1, mw, frame=frame)
                    else:
                        g_int.add_box(c_pos - ht, c_pos + ht, cur, da0, z0, z1, mw, frame=frame)
                cur = da1
                # Transom header + walnut door frame + ajar door leaf w/ brushed-stainless lever handles on BOTH sides!
                if axis == "v":
                    g_int.add_box(da0, da1, c_pos - ht, c_pos + ht, zd, z1, mw, frame=frame)
                    g_int.add_box(da0 + 0.001, da0 + 0.041, c_pos - ht - 0.01, c_pos + ht + 0.01, z0 + 0.001, zd - 0.001, m_wal, frame=frame)
                    g_int.add_box(da1 - 0.041, da1 - 0.001, c_pos - ht - 0.01, c_pos + ht + 0.01, z0 + 0.001, zd - 0.001, m_wal, frame=frame)
                    g_int.add_box(da0 + 0.042, da1 - 0.042, c_pos - ht - 0.01, c_pos + ht + 0.01, zd - 0.04, zd - 0.001, m_wal, frame=frame)
                    if ajar:
                        ly0 = (c_pos + ht + 0.012) if swing_dir > 0 else (c_pos - ht - door_w + 0.08)
                        ly1 = (c_pos + ht + door_w - 0.08) if swing_dir > 0 else (c_pos - ht - 0.012)
                        g_furn.add_box(da0 + 0.042, da0 + 0.088, ly0, ly1, z0 + 0.01, zd - 0.05, m_wal, frame=frame)
                        hl_y = (ly1 - 0.14) if swing_dir > 0 else (ly0 + 0.14)
                        g_furn.add_box(da0 + 0.010, da0 + 0.042, hl_y - 0.06, hl_y + 0.02, z0 + 0.96, z0 + 0.99, m_stl, frame=frame)
                        g_furn.add_box(da0 + 0.088, da0 + 0.120, hl_y - 0.06, hl_y + 0.02, z0 + 0.96, z0 + 0.99, m_stl, frame=frame)
                else:
                    g_int.add_box(c_pos - ht, c_pos + ht, da0, da1, zd, z1, mw, frame=frame)
                    g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da0 + 0.001, da0 + 0.041, z0 + 0.001, zd - 0.001, m_wal, frame=frame)
                    g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da1 - 0.041, da1 - 0.001, z0 + 0.001, zd - 0.001, m_wal, frame=frame)
                    g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da0 + 0.042, da1 - 0.042, zd - 0.04, zd - 0.001, m_wal, frame=frame)
                    if ajar:
                        lx0 = (c_pos + ht + 0.012) if swing_dir > 0 else (c_pos - ht - door_w + 0.08)
                        lx1 = (c_pos + ht + door_w - 0.08) if swing_dir > 0 else (c_pos - ht - 0.012)
                        g_furn.add_box(lx0, lx1, da0 + 0.042, da0 + 0.088, z0 + 0.01, zd - 0.05, m_wal, frame=frame)
                        hl_x = (lx1 - 0.14) if swing_dir > 0 else (lx0 + 0.14)
                        g_furn.add_box(hl_x - 0.06, hl_x + 0.02, da0 + 0.010, da0 + 0.042, z0 + 0.96, z0 + 0.99, m_stl, frame=frame)
                        g_furn.add_box(hl_x - 0.06, hl_x + 0.02, da0 + 0.088, da0 + 0.120, z0 + 0.96, z0 + 0.99, m_stl, frame=frame)
            if a1 - cur > 0.04:
                if axis == "v":
                    g_int.add_box(cur, a1, c_pos - ht, c_pos + ht, z0, z1, mw, frame=frame)
                else:
                    g_int.add_box(c_pos - ht, c_pos + ht, cur, a1, z0, z1, mw, frame=frame)
        elif obs_win and (a1 - a0) > 2.4:
            # MCDLS One-Way Mirrored Observation Window wall (looking from observation corridor into classroom!)
            wa0, wa1 = a0 + 0.55, a1 - 0.55
            if axis == "v":
                g_int.add_box(a0, wa0, c_pos - ht, c_pos + ht, z0, z1, mw, frame=frame)
                g_int.add_box(wa1, a1, c_pos - ht, c_pos + ht, z0, z1, mw, frame=frame)
                g_int.add_box(wa0, wa1, c_pos - ht, c_pos + ht, z0, z0 + 1.02, mw, frame=frame)
                g_int.add_box(wa0, wa1, c_pos - ht, c_pos + ht, z0 + 2.25, z1, mw, frame=frame)
                g_int.add_box(wa0, wa1, c_pos - 0.015, c_pos + 0.015, z0 + 1.02, z0 + 2.25, m_obs, frame=frame)
            else:
                g_int.add_box(c_pos - ht, c_pos + ht, a0, wa0, z0, z1, mw, frame=frame)
                g_int.add_box(c_pos - ht, c_pos + ht, wa1, a1, z0, z1, mw, frame=frame)
                g_int.add_box(c_pos - ht, c_pos + ht, wa0, wa1, z0, z0 + 1.02, mw, frame=frame)
                g_int.add_box(c_pos - ht, c_pos + ht, wa0, wa1, z0 + 2.25, z1, mw, frame=frame)
                g_int.add_box(c_pos - 0.015, c_pos + 0.015, wa0, wa1, z0 + 1.02, z0 + 2.25, m_obs, frame=frame)
        else:
            if axis == "v":
                g_int.add_box(a0, a1, c_pos - ht, c_pos + ht, z0, z1, mw, frame=frame)
            else:
                g_int.add_box(c_pos - ht, c_pos + ht, a0, a1, z0, z1, mw, frame=frame)

    # --------------------------------------------------------------------------
    # Helper: Reusable Furnished Modules (Office, Classroom, Conference, Restroom)
    # --------------------------------------------------------------------------
    def add_office_set(cu, cv, z0, frame, facing_y=+1, bookcase_side=+1, guest_chair=True):
        """Rich grounded faculty/director office: articulated walnut desk + monitor/lamp + 5-star chair + guest chair + individual-book walnut bookcase!"""
        # Low-profile woven office rug (grounded z0..z0+0.014)
        g_furn.add_box(cu - 1.38, cu + 1.38, cv - 1.15, cv + 1.15, z0, z0 + 0.014, m_crp, frame=frame)
        # Articulated walnut executive desk (1.65 x 0.78 m, h = 0.75 m) w/ drawer fronts & brass pulls!
        du, dv = 0.82, 0.39
        g_furn.add_box(cu - du, cu + du, cv - dv, cv + dv, z0 + 0.70, z0 + 0.75, m_wal, frame=frame)
        for ped_u0, ped_u1 in [(cu - du + 0.04, cu - du + 0.42), (cu + du - 0.42, cu + du - 0.04)]:
            g_furn.add_box(ped_u0, ped_u1, cv - dv + 0.04, cv + dv - 0.04, z0 + 0.014, z0 + 0.70, m_wal, frame=frame)
            # Articulated 3-drawer shaker fronts w/ dark reveal gaps + brushed brass pulls on seating face (fixes R01-F06, 0 SAT!)
            pm = 0.5 * (ped_u0 + ped_u1)
            for df_s in (-1, +1):
                y_face = (cv - dv + 0.04) if df_s < 0 else (cv + dv - 0.04)
                y_d0, y_d1 = (y_face - 0.014, y_face - 0.001) if df_s < 0 else (y_face + 0.001, y_face + 0.014)
                y_p0, y_p1 = (y_face - 0.028, y_face - 0.015) if df_s < 0 else (y_face + 0.015, y_face + 0.028)
                for zd0, zd1 in [(z0 + 0.06, z0 + 0.25), (z0 + 0.27, z0 + 0.46), (z0 + 0.48, z0 + 0.67)]:
                    g_furn.add_box(ped_u0 + 0.015, ped_u1 - 0.015, y_d0, y_d1, zd0, zd1, m_wal, frame=frame)
                    if (df_s < 0 and facing_y > 0) or (df_s > 0 and facing_y < 0):
                        zm = 0.5 * (zd0 + zd1)
                        g_furn.add_box(pm - 0.055, pm + 0.055, y_p0, y_p1, zm - 0.010, zm + 0.010, m_brs, frame=frame)
        # Widescreen monitor + stand + keyboard + mouse + brass desk lamp grounded on desk top (z0 + 0.75!)
        g_furn.add_box(cu - 0.14, cu + 0.14, cv - 0.08, cv + 0.08, z0 + 0.75, z0 + 0.77, m_blk, frame=frame)
        g_furn.add_cyl_z(cu, cv, z0 + 0.77, z0 + 0.90, 0.018, 0.018, 8, m_blk, frame=frame)
        g_furn.add_box(cu - 0.30, cu + 0.30, cv - 0.02, cv + 0.02, z0 + 0.90, z0 + 1.24, m_blk, frame=frame)
        g_furn.add_box(cu - 0.22, cu + 0.22, cv - 0.24 * facing_y - 0.07, cv - 0.24 * facing_y + 0.07, z0 + 0.75, z0 + 0.768, m_blk, frame=frame)
        g_furn.add_box(cu + 0.30, cu + 0.38, cv - 0.24 * facing_y - 0.05, cv - 0.24 * facing_y + 0.05, z0 + 0.75, z0 + 0.775, m_blk, frame=frame)
        # Brass architectural desk lamp on left corner
        g_furn.add_cyl_z(cu - 0.62, cv + 0.16 * facing_y, z0 + 0.75, z0 + 0.78, 0.075, 0.075, 10, m_brs, frame=frame)
        g_furn.add_cyl_z(cu - 0.62, cv + 0.16 * facing_y, z0 + 0.78, z0 + 1.12, 0.012, 0.012, 8, m_brs, frame=frame)
        g_furn.add_cyl_z(cu - 0.62, cv + 0.16 * facing_y, z0 + 1.06, z0 + 1.22, 0.12, 0.05, 12, m_prc, frame=frame)
        # 5-star ergonomic chair behind desk + optional guest chair in front!
        g_furn.add_5star_chair(cu, cv - 0.68 * facing_y, z0 + 0.014, (0, facing_y), m_blk, m_fab, frame=frame)
        if guest_chair:
            g_furn.add_5star_chair(cu - 0.32, cv + 0.80 * facing_y, z0 + 0.014, (0, -facing_y), m_blk, m_sag, frame=frame)
        # Tall stocked walnut bookcase with crown cap & 8 varied individual vertical colorful books per shelf (0 blocks, 0 floating!)
        if bookcase_side != 0:
            bu = cu + 1.25 * bookcase_side
            x_bk0, x_bk1 = (bu - 0.04, bu + 0.20) if bookcase_side > 0 else (bu - 0.20, bu + 0.04)
            x_sh0, x_sh1 = (bu - 0.22, bu - 0.04) if bookcase_side > 0 else (bu + 0.04, bu + 0.22)
            x_b0, x_b1 = (bu - 0.20, bu - 0.04) if bookcase_side > 0 else (bu + 0.04, bu + 0.20)
            g_furn.add_box(x_bk0, x_bk1, cv - 0.55, cv + 0.55, z0 + 0.014, z0 + 1.85, m_wal, frame=frame)  # Back spine
            g_furn.add_box(x_sh0, x_sh1, cv - 0.55, cv - 0.50, z0 + 0.014, z0 + 1.85, m_wal, frame=frame)  # Side S
            g_furn.add_box(x_sh0, x_sh1, cv + 0.50, cv + 0.55, z0 + 0.014, z0 + 1.85, m_wal, frame=frame)  # Side N
            g_furn.add_box(x_sh0, x_bk1, cv - 0.56, cv + 0.56, z0 + 1.85, z0 + 1.90, m_wal, frame=frame)  # Walnut crown top!
            book_mats = [m_crd, m_sag, m_cgd, m_fab, m_lth, m_brc, m_crd, m_fab]
            book_hs = [0.26, 0.22, 0.27, 0.20, 0.25, 0.23, 0.28, 0.21]
            for sh_k in range(4):
                zs = z0 + 0.35 + sh_k * 0.36
                g_furn.add_box(x_sh0, x_sh1, cv - 0.50, cv + 0.50, zs - 0.025, zs, m_wal, frame=frame)
                cur_v = cv - 0.46
                for bi in range(8):
                    bw_k = 0.068 + 0.014 * ((bi + sh_k) % 3)
                    bh_k = book_hs[(bi + sh_k * 3) % len(book_hs)]
                    if cur_v + bw_k > cv + 0.46:
                        break
                    g_furn.add_box(x_b0, x_b1, cur_v, cur_v + bw_k - 0.008, zs, zs + bh_k,
                                   book_mats[(bi + sh_k * 2) % len(book_mats)], frame=frame)
                    cur_v += bw_k + 0.020

    def add_child_classroom_set(cu, cv, z0, frame, wall_chart_v=None, chart_dir=-1):
        """MCDLS Child Development Lab Classroom furnishings: circle rug, round birch tables, open colorful cubby shelf & hollow sink!"""
        # Colorful braided circle-time play rug cleanly clear of cubbies & tables
        g_furn.add_cyl_z(cu - 0.55, cv, z0, z0 + 0.015, 1.15, 1.15, 24, m_rug, frame=frame)
        # Two child-height round birch activity tables (spaced 1.96 m apart so chairs never touch -> 0 SAT!)
        for tx, ty in [(cu + 1.35, cv - 0.98), (cu + 1.35, cv + 0.98)]:
            g_furn.add_cyl_z(tx, ty, z0 + 0.48, z0 + 0.52, 0.56, 0.56, 18, m_brc, frame=frame)
            for lg_a in (0.78, 2.35, 3.92, 5.50):
                g_furn.add_cyl_z(tx + 0.36 * math.cos(lg_a), ty + 0.36 * math.sin(lg_a), z0, z0 + 0.48, 0.022, 0.022, 8, m_stl, frame=frame)
            for ci, ang in enumerate((0.0, 1.57, 3.14, 4.71)):
                cx, cy = tx + 0.72 * math.cos(ang), ty + 0.72 * math.sin(ang)
                mc = m_crd if ci % 2 == 0 else m_cgd
                g_furn.add_box(cx - 0.15, cx + 0.15, cy - 0.15, cy + 0.15, z0 + 0.28, z0 + 0.31, mc, frame=frame)
                for lx in (-0.11, 0.11):
                    for ly in (-0.11, 0.11):
                        g_furn.add_cyl_z(cx + lx, cy + ly, z0, z0 + 0.28, 0.012, 0.012, 6, m_stl, frame=frame)
                bx = cx + 0.13 * math.cos(ang)
                by = cy + 0.13 * math.sin(ang)
                if abs(math.cos(ang)) > 0.5:
                    g_furn.add_box(bx - 0.018, bx + 0.018, cy - 0.13, cy + 0.13, z0 + 0.31, z0 + 0.56, mc, frame=frame)
                else:
                    g_furn.add_box(cx - 0.13, cx + 0.13, by - 0.018, by + 0.018, z0 + 0.31, z0 + 0.56, mc, frame=frame)
        # Open Double-Sided Birch Cubby Storage Shelf with 8 colorful wooden toy bins (replaces blank slab in int_02!)
        c_u0, c_u1 = cu - 2.35, cu - 1.95
        c_v0, c_v1 = cv - 1.45, cv + 0.20
        g_furn.add_box(c_u0, c_u1, c_v0, c_v1, z0, z0 + 0.06, m_brc, frame=frame)           # Base plinth
        g_furn.add_box(c_u0, c_u1, c_v0, c_v1, z0 + 0.99, z0 + 1.05, m_brc, frame=frame)    # Top birch deck
        for dv_p in (c_v0, c_v0 + 0.41, c_v0 + 0.82, c_v0 + 1.23, c_v1 - 0.03):
            g_furn.add_box(c_u0, c_u1, dv_p, dv_p + 0.03, z0 + 0.06, z0 + 0.99, m_brc, frame=frame)
        for z_sh in (z0 + 0.37, z0 + 0.68):
            for bi in range(4):
                bv0, bv1 = c_v0 + bi * 0.41 + 0.032, c_v0 + (bi + 1) * 0.41 - 0.002
                g_furn.add_box(c_u0 + 0.01, c_u1 - 0.01, bv0, bv1, z_sh - 0.024, z_sh, m_brc, frame=frame)
        # Colorful wooden toy storage baskets resting inside the open cubbies (0 SAT, 0 floating!)
        bin_mats = [m_crd, m_cgd, m_sag, m_rug]
        for row_i, z_b in enumerate((z0 + 0.06, z0 + 0.37, z0 + 0.68)):
            for bi in range(4):
                bv0, bv1 = c_v0 + bi * 0.41 + 0.06, c_v0 + (bi + 1) * 0.41 - 0.03
                g_furn.add_box(c_u0 + 0.04, c_u1 - 0.04, bv0, bv1, z_b, z_b + 0.21, bin_mats[(bi + row_i) % 4], frame=frame)
        # Handwashing counter w/ 3D hollowed stainless sink & gooseneck faucet!
        g_furn.add_box(cu - 2.35, cu - 1.80, cv + 0.45, cv + 1.65, z0, z0 + 0.72, m_brc, frame=frame)
        g_furn.add_box(cu - 2.35, cu - 1.78, cv + 0.45, cv + 1.65, z0 + 0.72, z0 + 0.76, m_stn, frame=frame)
        g_furn.add_hollow_sink(cu - 2.08, cv + 1.05, z0 + 0.77, 0.36, 0.42, 0.14, m_stl, frame=frame)
        g_furn.add_cyl_z(cu - 2.26, cv + 1.05, z0 + 0.76, z0 + 0.96, 0.014, 0.014, 8, m_stl, frame=frame)
        g_furn.add_box(cu - 2.245, cu - 2.15, cv + 1.036, cv + 1.064, z0 + 0.92, z0 + 0.952, m_stl, frame=frame)
        if wall_chart_v is not None:
            g_furn.add_sign_panel("v", wall_chart_v, cu - 0.85, cu + 0.85, z0 + 1.15, z0 + 2.35, chart_dir,
                                  m_dsp, m_brc, depth=0.024, uv_rect=(0.51, 0.51, 0.99, 0.99), frame=frame)

    def add_restroom_suite(u0, u1, v0, v1, z0, z_ceil, frame):
        """Fully finished ADA restroom: 4-wall porcelain wainscot tile w/ bullnose cap, articulated 4-door shaker vanity, mirrors, soap/towel dispensers & ADA stalls!"""
        g_int.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0, z0 + 0.012, m_rtl, uv_scale=0.65, frame=frame)
        # 4-Wall Gridded Porcelain Wainscot Tile (Z = z0+0.013..z0+1.35) + Dark Stone Bullnose Cap Trim (1.35..1.39) (fixes R01-F07, 0 SAT!)
        zw0, zw1, zwc = z0 + 0.013, z0 + 1.35, z0 + 1.39
        # West & East wainscot walls (flush on partition faces u0-0.008 & u1+0.008)
        g_int.add_box(u0 - 0.008, u0 + 0.008, v0 - 0.046, v1 + 0.008, zw0, zw1, m_rtl, uv_scale=0.75, frame=frame)
        g_int.add_box(u0 - 0.008, u0 + 0.014, v0 - 0.046, v1 + 0.008, zw1, zwc, m_stn, frame=frame)
        g_int.add_box(u1 - 0.008, u1 + 0.008, v0 - 0.046, v1 + 0.008, zw0, zw1, m_rtl, uv_scale=0.75, frame=frame)
        g_int.add_box(u1 - 0.014, u1 + 0.008, v0 - 0.046, v1 + 0.008, zw1, zwc, m_stn, frame=frame)
        # North wainscot wall behind stalls
        g_int.add_box(u0 + 0.015, u1 - 0.015, v1 - 0.008, v1 + 0.008, zw0, zw1, m_rtl, uv_scale=0.75, frame=frame)
        g_int.add_box(u0 + 0.015, u1 - 0.015, v1 - 0.014, v1 + 0.008, zw1, zwc, m_stn, frame=frame)
        # South wainscot wall behind vanity (cleanly stopped at u1-1.18 West of entry door casing -> 0 SAT!)
        g_int.add_box(u0 + 0.015, u1 - 1.18, v0 - 0.048, v0 - 0.032, zw0, zw1, m_rtl, uv_scale=0.75, frame=frame)
        g_int.add_box(u0 + 0.015, u1 - 1.18, v0 - 0.048, v0 - 0.026, zw1, zwc, m_stn, frame=frame)
        # Articulated 4-Door Walnut Shaker Vanity w/ recessed dark toe-kick, vertical chrome pulls & granite backsplash!
        g_furn.add_box(u0 + 0.27, u0 + 2.03, v0 + 0.02, v0 + 0.48, z0 + 0.012, z0 + 0.11, m_blk, frame=frame)
        g_furn.add_box(u0 + 0.25, u0 + 2.05, v0 + 0.02, v0 + 0.56, z0 + 0.11, z0 + 0.82, m_wal, frame=frame)
        dv_w = (2.05 - 0.25) / 4.0
        for dk in range(4):
            du0, du1 = u0 + 0.25 + dk * dv_w + 0.022, u0 + 0.25 + (dk + 1) * dv_w - 0.022
            g_furn.add_box(du0, du1, v0 + 0.562, v0 + 0.580, z0 + 0.14, z0 + 0.78, m_wal, frame=frame)
            pu_c = (du1 - 0.05) if (dk % 2 == 0) else (du0 + 0.05)
            g_furn.add_box(pu_c - 0.010, pu_c + 0.010, v0 + 0.582, v0 + 0.602, z0 + 0.52, z0 + 0.68, m_stl, frame=frame)
        g_furn.add_box(u0 + 0.24, u0 + 2.06, v0 - 0.030, v0 + 0.61, z0 + 0.82, z0 + 0.86, m_stn, frame=frame)
        g_furn.add_box(u0 + 0.24, u0 + 2.06, v0 - 0.030, v0 + 0.02, z0 + 0.86, z0 + 0.96, m_stn, frame=frame)
        for su in (u0 + 0.72, u0 + 1.58):
            g_furn.add_hollow_sink(su, v0 + 0.34, z0 + 0.87, 0.44, 0.34, 0.14, m_prc, frame=frame)
            g_furn.add_cyl_z(su, v0 + 0.14, z0 + 0.86, z0 + 1.04, 0.014, 0.014, 8, m_stl, frame=frame)
            g_furn.add_box(su - 0.014, su + 0.014, v0 + 0.155, v0 + 0.25, z0 + 1.00, z0 + 1.03, m_stl, frame=frame)
            g_furn.add_cyl_z(su + 0.26, v0 + 0.18, z0 + 0.86, z0 + 0.96, 0.020, 0.020, 8, m_stl, frame=frame)
        # Wall-mounted stainless paper-towel dispenser (above wainscot cap) + grounded waste bin beside vanity!
        g_furn.add_box(u0 + 2.14, u0 + 2.44, v0 - 0.048, v0 + 0.10, z0 + 1.42, z0 + 1.84, m_stl, frame=frame)
        g_furn.add_box(u0 + 2.12, u0 + 2.46, v0 + 0.06, v0 + 0.36, z0 + 0.012, z0 + 0.58, m_stl, frame=frame)
        # Framed mirror mounted cleanly above wainscot stone cap (v0 - 0.048 touching drywall -> 0 floating, 0 SAT!)
        g_furn.add_box(u0 + 0.30, u0 + 2.00, v0 - 0.048, v0 - 0.010, z0 + 1.40, z0 + 2.16, m_stl, frame=frame)
        g_furn.add_box(u0 + 0.35, u0 + 1.95, v0 - 0.010, v0 + 0.005, z0 + 1.45, z0 + 2.11, m_obs, frame=frame)
        # Two ADA toilet stalls along North wall (v1 - 1.50 .. v1 - 0.016 cleanly clear of North wainscot tile -> 0 SAT!)
        um = 0.5 * (u0 + u1)
        g_furn.add_box(um - 0.02, um + 0.02, v1 - 1.50, v1 - 0.016, z0 + 0.24, z0 + 1.98, m_slv, frame=frame)
        g_furn.add_cyl_z(um, v1 - 1.44, z0 + 0.012, z0 + 0.24, 0.018, 0.018, 8, m_stl, frame=frame)
        g_furn.add_box(u0 + 0.016, u1 - 0.016, v1 - 1.52, v1 - 1.48, z0 + 1.98, z0 + 2.04, m_slv, frame=frame)
        # Closed West stall door + 50-deg AJAR East stall door connected by twin chrome barrel hinges (0 floating!)
        g_furn.add_box(u0 + 0.14, um - 0.06, v1 - 1.52, v1 - 1.48, z0 + 0.28, z0 + 1.92, m_slv, frame=frame)
        for zh in (z0 + 0.55, z0 + 1.65):
            g_furn.add_box(um - 0.06, um - 0.02, v1 - 1.51, v1 - 1.49, zh, zh + 0.06, m_stl, frame=frame)
            g_furn.add_box(um + 0.02, um + 0.06, v1 - 1.50, v1 - 1.46, zh, zh + 0.06, m_stl, frame=frame)
        g_furn.add_box(um + 0.06, um + 0.10, v1 - 1.48, v1 - 0.78, z0 + 0.28, z0 + 1.92, m_slv, frame=frame)
        # Stainless TP dispensers mounted on center divider (both sides -> 0 floating!)
        g_furn.add_box(um - 0.12, um - 0.02, v1 - 0.80, v1 - 0.56, z0 + 0.65, z0 + 0.85, m_stl, frame=frame)
        g_furn.add_box(um + 0.02, um + 0.12, v1 - 0.80, v1 - 0.56, z0 + 0.65, z0 + 0.85, m_stl, frame=frame)
        for tu in (0.5 * (u0 + um), 0.5 * (um + u1)):
            g_furn.add_commercial_toilet(tu, v1 - 0.52, z0 + 0.012, "v", -1, m_prc, m_stl, frame=frame)
            # ADA stainless cylindrical grab bar anchored cleanly into North wainscot face v1 - 0.009 (0 floating, 0 SAT!)
            g_furn.add_cyl_axis(g_furn.pt(tu - 0.42, v1 - 0.10, z0 + 0.86, frame),
                                g_furn.pt(tu + 0.42, v1 - 0.10, z0 + 0.86, frame), 0.019, 8, m_stl)
            g_furn.add_box(tu - 0.44, tu - 0.40, v1 - 0.10, v1 - 0.009, z0 + 0.84, z0 + 0.88, m_stl, frame=frame)
            g_furn.add_box(tu + 0.40, tu + 0.44, v1 - 0.10, v1 - 0.009, z0 + 0.84, z0 + 0.88, m_stl, frame=frame)

    def add_conference_room(cu, cv, z0, length_v, frame, screen_axis="v", screen_c=0.0, screen_dir=-1,
                            n_chairs_side=4, screen_mat=None, screen_uv=(0.01, 0.51, 0.49, 0.99)):
        """Executive conference/boardroom: walnut table w/ open angled laptops & portfolios, contoured 5-star chairs & custom 85" display!"""
        hl = length_v * 0.5
        hw = 0.72
        g_furn.add_box(cu - 1.95, cu + 1.95, cv - hl - 1.05, cv + hl + 1.05, z0, z0 + 0.014, m_crp, frame=frame)
        g_furn.add_box(cu - hw, cu + hw, cv - hl, cv + hl, z0 + 0.71, z0 + 0.76, m_wal, frame=frame)
        # Center teleconference speakerphone + open angled aluminum laptops + agenda portfolios (fixes R01-F06!)
        g_furn.add_cyl_z(cu, cv, z0 + 0.76, z0 + 0.80, 0.14, 0.12, 12, m_blk, frame=frame)
        for dv_n in (-hl * 0.45, hl * 0.45):
            # Left open brushed-aluminum laptop (keyboard deck + 110-deg angled screen!)
            g_furn.add_box(cu - 0.50, cu - 0.24, cv + dv_n - 0.15, cv + dv_n + 0.15, z0 + 0.76, z0 + 0.774, m_slv, frame=frame)
            g_furn.add_sloped_box_u(cu - 0.24, cu - 0.16, cv + dv_n - 0.145, cv + dv_n + 0.145,
                                    z0 + 0.774, z0 + 0.96, z0 + 0.790, z0 + 0.976, m_blk, frame=frame)
            # Right open brushed-aluminum laptop + white agenda portfolio
            g_furn.add_box(cu + 0.24, cu + 0.50, cv + dv_n - 0.15, cv + dv_n + 0.15, z0 + 0.76, z0 + 0.774, m_slv, frame=frame)
            g_furn.add_sloped_box_u(cu + 0.16, cu + 0.24, cv + dv_n - 0.145, cv + dv_n + 0.145,
                                    z0 + 0.96, z0 + 0.774, z0 + 0.976, z0 + 0.790, m_blk, frame=frame)
        # Dual steel pedestal bases
        for pv in (cv - hl * 0.55, cv + hl * 0.55):
            g_furn.add_cyl_z(cu, pv, z0 + 0.014, z0 + 0.71, 0.24, 0.14, 12, m_blk, frame=frame)
        # Chairs on both long sides + both ends
        for i in range(n_chairs_side):
            pv = cv - hl + 0.55 + i * (length_v - 1.10) / max(1, n_chairs_side - 1)
            g_furn.add_5star_chair(cu - hw - 0.46, pv, z0 + 0.014, (+1, 0), m_blk, m_fab, frame=frame)
            g_furn.add_5star_chair(cu + hw + 0.46, pv, z0 + 0.014, (-1, 0), m_blk, m_fab, frame=frame)
        g_furn.add_5star_chair(cu, cv - hl - 0.48, z0 + 0.014, (0, +1), m_blk, m_fab, frame=frame)
        g_furn.add_5star_chair(cu, cv + hl + 0.48, z0 + 0.014, (0, -1), m_blk, m_fab, frame=frame)
        # 85" Purdue HHS / MFRI / Boardroom Presentation Screen (distinct screen_mat for 3F Boardroom -> fixes R01-F06!)
        sm = screen_mat if screen_mat is not None else m_dsp
        if screen_axis == "v":
            g_furn.add_sign_panel("v", screen_c, cu - 1.05, cu + 1.05, z0 + 1.20, z0 + 2.38, screen_dir,
                                  sm, m_blk, depth=0.035, uv_rect=screen_uv, frame=frame)
        else:
            g_furn.add_sign_panel("u", screen_c, cv - 1.05, cv + 1.05, z0 + 1.20, z0 + 2.38, screen_dir,
                                  sm, m_blk, depth=0.035, uv_rect=screen_uv, frame=frame)

    def add_credenza(u0, u1, v0, v1, z0, frame):
        """Articulated 4-door walnut credenza with stone countertop & brushed brass pulls (replaces solid box in int_06/09!)."""
        g_furn.add_box(u0, u1, v0, v1, z0, z0 + 0.80, m_wal, frame=frame)
        g_furn.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z0 + 0.80, z0 + 0.84, m_stn, frame=frame)
        dw = (u1 - u0) / 4.0
        for dk in range(4):
            du0, du1 = u0 + dk * dw + 0.03, u0 + (dk + 1) * dw - 0.03
            g_furn.add_box(du0, du1, v0 - 0.016, v0, z0 + 0.08, z0 + 0.74, m_wal, frame=frame)
            g_furn.add_box(0.5 * (du0 + du1) - 0.06, 0.5 * (du0 + du1) + 0.06, v0 - 0.032, v0 - 0.016, z0 + 0.62, z0 + 0.65, m_brs, frame=frame)

    def add_monolithic_switchback_core(u0, u1, v0, v1, z_floors, frame, pipe_corner="ne"):
        """3-story walkable monolithic smooth-soffit concrete switchback stair w/ capped 3-rail guardrails & red fire standpipe!"""
        um = 0.5 * (u0 + u1)
        gap = 0.12
        rail_offs = (0.32, 0.62, 0.92)
        rh_t = 0.034
        for idx_f in range(len(z_floors)):
            zf = z_floors[idx_f]
            if idx_f > 0:
                land_t = 0.36 if idx_f == 1 else 0.18
                g_stairs.add_box(u0, u1, v0, v0 + 0.92, zf - land_t, zf, m_ltl, frame=frame)
            if idx_f == len(z_floors) - 1:
                break
            zf_n = z_floors[idx_f + 1]
            z_mid = 0.5 * (zf + zf_n)
            g_stairs.add_box(u0, u1, v1 - 0.92, v1, z_mid - 0.18, z_mid, m_ltl, frame=frame)
            rv0, rv1 = v0 + 0.92, v1 - 0.92
            n_st = 9
            dv = (rv1 - rv0) / n_st
            dz = (z_mid - zf) / n_st
            g_stairs.add_monolithic_stair_flight(u0, um - gap, rv0, rv1, zf, z_mid, n_st, m_ltl, run_axis="v", soffit_t=0.15, frame=frame)
            g_stairs.add_monolithic_stair_flight(um + gap, u1, rv1, rv0, z_mid, zf_n, n_st, m_ltl, run_axis="v", soffit_t=0.15, frame=frame)
            # Flight 1 & 2 flush-capped posts (r=0.011 vs rail +-0.020 -> 0 SAT!) + 3 sloped steel rails + landing turn bars
            u_p1 = um - gap - 0.045
            u_p2 = um + gap + 0.045
            for s in (0, 2, 4, 6, 8):
                pv1 = rv0 + (s + 0.5) * dv
                t1 = (pv1 - rv0) / (rv1 - rv0)
                g_stairs.add_cyl_z(u_p1, pv1, zf + (s + 1) * dz, zf + t1 * (z_mid - zf) + 0.92, 0.011, 0.011, 6, m_blk, frame=frame)
                pv2 = rv1 - (s + 0.5) * dv
                t2 = (rv1 - pv2) / (rv1 - rv0)
                g_stairs.add_cyl_z(u_p2, pv2, z_mid + (s + 1) * dz, z_mid + t2 * (zf_n - z_mid) + 0.92, 0.011, 0.011, 6, m_blk, frame=frame)
            for ro in rail_offs:
                g_stairs.add_sloped_box_v(u_p1 - 0.020, u_p1 + 0.020, rv0, rv1, zf + ro, z_mid + ro, zf + ro + rh_t, z_mid + ro + rh_t, m_blk, frame=frame)
                g_stairs.add_sloped_box_v(u_p2 - 0.020, u_p2 + 0.020, rv0, rv1, zf_n + ro, z_mid + ro, zf_n + ro + rh_t, z_mid + ro + rh_t, m_blk, frame=frame)
                g_stairs.add_box(u_p1 + 0.020, u_p2 - 0.020, rv1, rv1 + 0.040, z_mid + ro, z_mid + ro + rh_t, m_blk, frame=frame)
                if idx_f > 0:
                    g_stairs.add_box(u_p1 + 0.020, u_p2 - 0.020, rv0 - 0.040, rv0, zf + ro, zf + ro + rh_t, m_blk, frame=frame)
            g_stairs.add_cyl_z(u_p1, rv1 + 0.020, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_blk, frame=frame)
            g_stairs.add_cyl_z(u_p2, rv1 + 0.020, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_blk, frame=frame)
        # Wall-bracketed Red Fire Standpipe + turned brass 2.5" hose valves & red handwheels!
        pu_s, pv_s = u1 - 0.08, v1 - 0.10
        g_fix.add_cyl_z(pu_s, pv_s, z_floors[0], z_floors[-1] + 2.05, 0.040, 0.040, 10, m_red, frame=frame)
        for zf in z_floors:
            g_fix.add_box(pu_s, u1 + 0.02, pv_s - 0.03, pv_s + 0.03, zf + 0.55, zf + 0.61, m_blk, frame=frame)
            g_fix.add_box(pu_s, u1 + 0.02, pv_s - 0.03, pv_s + 0.03, zf + 1.85, zf + 1.91, m_blk, frame=frame)
            g_fix.add_box(pu_s - 0.08, pu_s + 0.08, pv_s - 0.045, pv_s + 0.045, zf + 1.10, zf + 1.22, m_brs, frame=frame)
            g_fix.add_cyl_z(pu_s, pv_s, zf + 1.22, zf + 1.28, 0.062, 0.062, 10, m_red, frame=frame)

    # --------------------------------------------------------------------------
    # A. STRUCTURAL FLOOR SLABS & ACOUSTIC CEILINGS (ZERO GAPS, ZERO SAT, ZERO SKY LEAKS!)
    # --------------------------------------------------------------------------
    # Exact non-overlapping plan regions meeting cleanly at u_b = 0.000 (East Wing vs Spine/V3):
    # 1. V2 East Wing (Grid B: u_b in [0.00, 9.15], v_b in [0.34, 27.90])
    #    For 2F/3F slabs & 1F/2F ceilings, notch cleanly around East Core Stairwell (u_b in [5.40, 8.95], v_b in [10.40, 14.40])!
    def add_v2_slab(z0, z1, mat_f, notch_stair=False, is_3f=False):
        u_min = 0.002 if not is_3f else 0.34
        u_max = 9.15 if not is_3f else 8.70
        v_min = 0.34 if not is_3f else 0.78
        v_max = 27.90 if not is_3f else 27.46
        if not notch_stair:
            g_int.add_box(u_min, u_max, v_min, v_max, z0, z1, mat_f, frame="gb")
        else:
            # 1 mm expansion seams prevent float32 world-space seam jitter at X = -762 m -> 0 SAT!
            g_int.add_box(u_min, u_max, v_min, 10.398, z0, z1, mat_f, frame="gb")
            g_int.add_box(u_min, u_max, 14.402, v_max, z0, z1, mat_f, frame="gb")
            g_int.add_box(u_min, 5.398, 10.400, 14.400, z0, z1, mat_f, frame="gb")
            if u_max > 8.952:
                g_int.add_box(8.952, u_max, 10.400, 14.400, z0, z1, mat_f, frame="gb")
        if not is_3f:
            g_int.add_box(-0.116, -0.001, gb_v_at_sp_v(0.00, 17.755), v_max, z0, z1, mat_f, frame="gb")

    def add_spine_slab(z0, z1, mat_f, notch_stair=False, is_3f=False):
        ins = 0.78 if is_3f else 0.34
        v_s = ins
        v_n = 18.085 - ins
        v_nose = 12.369 - ins
        u_w_nose = ins
        u_w_main = 9.180 + ins
        u_e_s = sp_u_at_gb_u(v_s, -0.002 if not is_3f else 0.338)
        u_e_n = sp_u_at_gb_u(v_n, -0.002 if not is_3f else 0.338)
        main_poly = [sp_xy(u_w_main, v_s), sp_xy(u_e_s, v_s), sp_xy(u_e_n, v_n), sp_xy(u_w_main, v_n)]
        g_int.add_prism_xy(main_poly, z0, z1, mat_f)
        # SW Nose cleanly notched around NW corner jog (u_sp >= 1.40 for v_sp > 9.60) & SW Stairwell [1.45..4.65] x [8.55..11.55]!
        u_nw = 1.40 if not is_3f else 1.82
        if not notch_stair:
            g_int.add_box(u_w_nose, u_w_main - 0.002, v_s, 9.60, z0, z1, mat_f, frame="sp")
            g_int.add_box(u_nw, u_w_main - 0.002, 9.602, v_nose, z0, z1, mat_f, frame="sp")
        else:
            g_int.add_box(u_w_nose, u_w_main - 0.002, v_s, 8.548, z0, z1, mat_f, frame="sp")
            g_int.add_box(u_w_nose, 1.448, 8.550, 9.60, z0, z1, mat_f, frame="sp")
            g_int.add_box(4.652, u_w_main - 0.002, 8.550, v_nose, z0, z1, mat_f, frame="sp")

    # Floor 1 Slabs (0.00..0.15 m) & Ceilings (3.55..3.72 m; V3 3.85..4.02 m)
    add_v2_slab(0.00, Z_F1, m_ltl, notch_stair=False)
    add_spine_slab(0.00, Z_F1, m_oak, notch_stair=False)
    # V3 1F Classroom Wing Floor Slab (cleanly north of Spine 17.745 edge -> 0 SAT!)
    v3_int_poly = [
        gb_xy(-30.58, gb_v_at_sp_v(-30.58, 17.752)),
        gb_xy(-0.12, gb_v_at_sp_v(-0.12, 17.752)),
        gb_xy(-0.12, 23.09),
        gb_xy(-12.95, 23.09),
        gb_xy(-12.95, 20.96),
        gb_xy(-18.52, 20.96),
        gb_xy(-18.52, 23.09),
        gb_xy(-30.58, 23.09),
    ]
    g_int.add_prism_xy(v3_int_poly, 0.00, Z_F1, m_oak)
    g_int.add_prism_xy(v3_int_poly, Z_C1_V3, Z_C1_V3 + 0.16, m_act)
    # Crisp vertical white drywall ceiling bulkheads sealing BOTH edges of 30 cm step between V1a/V2 Z_C1 (3.55) & V3 Z_C1_V3 (3.85) (fixes R01-F04, 0 SAT!)
    g_int.add_box(9.55, sp_u_at_gb_u(17.790, -0.125), 17.748, 17.790, Z_C1, Z_C1_V3 - 0.001, m_dry, frame="sp")
    g_int.add_box(-0.116, -0.070, gb_v_at_sp_v(0.00, 17.755), 23.09, Z_C1 + 0.162, Z_C1_V3 + 0.16, m_dry, frame="gb")
    # 1F Ceiling (3.55..3.72) + 2F Floor Slab (4.55..4.85)
    add_v2_slab(Z_C1, Z_C1 + 0.16, m_act, notch_stair=True)
    add_spine_slab(Z_C1, Z_C1 + 0.16, m_act, notch_stair=True)
    add_v2_slab(Z_F2_BOT, Z_F2, m_oak, notch_stair=True)
    add_spine_slab(Z_F2_BOT, Z_F2, m_oak, notch_stair=True)
    # 2F Ceiling (8.25..8.41) + 3F Floor Slab (9.25..9.55)
    add_v2_slab(Z_C2, Z_C2 + 0.16, m_act, notch_stair=True)
    add_spine_slab(Z_C2, Z_C2 + 0.16, m_act, notch_stair=True)
    add_v2_slab(Z_F3_BOT, Z_F3, m_oak, notch_stair=True, is_3f=True)
    add_spine_slab(Z_F3_BOT, Z_F3, m_oak, notch_stair=True, is_3f=True)
    # 3F Ceiling (12.95..13.12, continuous airtight under 13.35 soffit -> ZERO sky leaks!)
    add_v2_slab(Z_C3, Z_C3 + 0.16, m_act, notch_stair=False, is_3f=True)
    add_spine_slab(Z_C3, Z_C3 + 0.16, m_act, notch_stair=False, is_3f=True)

    # --------------------------------------------------------------------------
    # B. 3-STORY ELEVATOR CORE & DUAL MONOLITHIC SWITCHBACK STAIRWELLS
    # --------------------------------------------------------------------------
    # East Core Switchback Stairwell (V2 Middle: u_b = 5.40..8.95, v_b = 10.40..14.40)
    add_monolithic_switchback_core(5.45, 8.90, 10.45, 14.35, [Z_F1, Z_F2, Z_F3], "gb")
    # SW Fire Switchback Stairwell (V1b Nose: u_sp = 1.45..4.65, v_sp = 8.55..11.55 — clear of West drywall!)
    add_monolithic_switchback_core(1.50, 4.60, 8.60, 11.50, [Z_F1, Z_F2, Z_F3], "sp")

    # East Core Passenger Elevator Shaft & Lobbies across ALL 3 Floors (compact 2.20 x 2.20 m shaft u_b=5.40..7.60, v_b=14.55..16.75!)
    # Leaves a generous 1.89 m wide sunlit East Gallery Promenade (u_b=7.60..9.49) opening straight into 2F Fowler Skybridge Collar!
    for idx_fl, (zf, zc) in enumerate([(Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3)]):
        # Elevator shaft front wall facing West into corridor/lobby (v_b = 14.52..17.30)
        g_int.add_box(5.40, 5.62, 14.52, 15.10, zf, zc, m_dry, frame="gb")
        g_int.add_box(5.40, 5.62, 16.30, 17.30, zf, zc, m_dry, frame="gb")
        g_int.add_box(5.40, 5.62, 15.10, 16.30, zf + 2.24, zc, m_dry, frame="gb")
        # North & East enclosure walls sealing elevator shaft cleanly on ALL 3 floors (0 SAT!)
        g_int.add_box(5.62, 7.62, 17.14, 17.30, zf, zc, m_dry, frame="gb")
        g_int.add_box(7.46, 7.62, 14.52, 17.138, zf, zc, m_dry, frame="gb")
        # Brushed-stainless split elevator doors + dark-bronze frame (header cleanly between jambs -> 0 SAT!)
        g_furn.add_box(5.36, 5.42, 15.10, 15.18, zf, zf + 2.24, m_blk, frame="gb")
        g_furn.add_box(5.36, 5.42, 16.22, 16.30, zf, zf + 2.24, m_blk, frame="gb")
        g_furn.add_box(5.36, 5.42, 15.182, 16.218, zf + 2.16, zf + 2.24, m_blk, frame="gb")
        g_furn.add_box(5.42, 5.48, 15.18, 15.692, zf + 0.01, zf + 2.16, m_stl, frame="gb")
        g_furn.add_box(5.42, 5.48, 15.708, 16.22, zf + 0.01, zf + 2.16, m_stl, frame="gb")
        # Packed Brushed-Stainless Hall Call Station + Overhead Green/Red Arrow Hall Lantern + Floor Directory!
        g_furn.add_sign_panel("u", 5.40, 14.68, 14.94, zf + 0.98, zf + 1.32, -1, m_elv, m_stl,
                              depth=0.024, uv_rect=(0.01, 0.02, 0.49, 0.98), frame="gb")
        g_furn.add_sign_panel("u", 5.40, 15.42, 15.98, zf + 2.30, zf + 2.54, -1, m_elv, m_blk,
                              depth=0.028, uv_rect=(0.51, 0.54, 0.99, 0.96), frame="gb")
        g_furn.add_sign_panel("u", 5.40, 16.45, 17.15, zf + 1.36, zf + 1.88, -1, m_elv, m_blk,
                              depth=0.024, uv_rect=(0.51, 0.03, 0.99, 0.50), frame="gb")
        # Stairwell enclosure walls around East Core Stairwell (extend 2F/3F South presentation wall to u_b=2.10 behind MFRI/Boardroom TV!)
        add_partition("u", 5.36, 10.43, 14.37, zf, zc, "gb", door_c=11.40, door_w=0.98)
        u_pres_start = 5.29 if idx_fl == 0 else 2.10
        add_partition("v", 10.36, u_pres_start, 9.15 if idx_fl < 2 else 8.70, zf, zc, "gb")
        add_partition("v", 14.44, 5.29, 9.15 if idx_fl < 2 else 8.70, zf, zc, "gb")
        # SW Fire Stairwell enclosure (non-overlapping corners!)
        add_partition("v", 8.50, 1.45, 4.61, zf, zc, "sp", door_c=2.45, door_w=0.96)
        add_partition("u", 4.68, 8.43, 11.55, zf, zc, "sp")
        # Continuous 4-wall inter-floor stairwell shaft liners across Z_C..Z_next_F (seals 1.30 m plenum & slab undersides -> fixes R01-F04, 0 SAT!)
        if idx_fl < 2:
            zf_next = Z_F2 if idx_fl == 0 else Z_F3
            z_p0, z_p1 = zc + 0.001, zf_next - 0.001
            # East Core Stairwell shaft plenum liner (cleanly between notch [5.398..8.952]x[10.398..14.402] and stairs [5.45..8.90]x[10.45..14.35]!)
            g_int.add_box(5.400, 5.446, 10.448, 14.352, z_p0, z_p1, m_dry, frame="gb")
            g_int.add_box(8.904, 8.950, 10.448, 14.352, z_p0, z_p1, m_dry, frame="gb")
            g_int.add_box(5.400, 8.950, 10.400, 10.446, z_p0, z_p1, m_dry, frame="gb")
            g_int.add_box(5.400, 8.950, 14.354, 14.400, z_p0, z_p1, m_dry, frame="gb")
            # SW Fire Stairwell shaft plenum liner (cleanly between notch [1.448..4.652]x[8.548..11.55] and stairs [1.50..4.60]x[8.60..11.50]!)
            g_int.add_box(1.452, 1.496, 8.598, 11.502, z_p0, z_p1, m_dry, frame="sp")
            g_int.add_box(4.604, 4.648, 8.598, 11.502, z_p0, z_p1, m_dry, frame="sp")
            g_int.add_box(1.452, 4.648, 8.552, 8.596, z_p0, z_p1, m_dry, frame="sp")
            g_int.add_box(1.452, 4.648, 11.504, 11.548, z_p0, z_p1, m_dry, frame="sp")

    # --------------------------------------------------------------------------
    # C. FLOOR 1 ROOMS & FURNISHINGS (Z = 0.15..3.55 m — LOBBY, MCDLS LAB SCHOOL, KITCHEN, RESTROOMS)
    # --------------------------------------------------------------------------
    # 1. 1F East Courtyard Main Lobby (V2 South: u_b = 0.0..9.15, v_b = 0.34..10.30, SP-SRC-07!)
    # Natural-oak acoustic vertical slat feature wall along North lobby wall (v_b = 10.22, u_b = 0.8..5.1)
    for sl_i in range(28):
        su = 0.90 + sl_i * 0.15
        g_furn.add_box(su, su + 0.075, 10.18, 10.26, Z_F1, Z_C1, m_oak, frame="gb")
    # Brass-framed "BILL AND SALLY HANLEY HALL" Dedication Plaque mounted cleanly on oak slat feature wall!
    g_furn.add_sign_panel("v", 10.18, 1.75, 4.35, 1.45, 2.75, -1, m_ded, m_brs, depth=0.032, frame="gb")
    # Framed Purdue HHS / HDFS Heritage Wall Display + walnut baseboard on East-North lobby drywall (right side of int_01!)
    g_furn.add_box(5.29, 9.14, 10.27, 10.29, Z_F1, Z_F1 + 0.12, m_wal, frame="gb")
    g_furn.add_sign_panel("v", 10.29, 6.05, 7.95, 1.35, 2.55, -1, m_dsp, m_wal, depth=0.026,
                          uv_rect=(0.01, 0.01, 0.49, 0.49), frame="gb")
    # Architectural ceramic planter with natural branching walnut trunk & 24 organic leafy ellipsoid clusters (fixes R01-F06, 0 cones, 0 floating!)
    g_furn.add_cyl_z(5.55, 9.65, Z_F1, Z_F1 + 0.48, 0.18, 0.24, 16, m_prc, frame="gb")
    g_furn.add_cyl_z(5.55, 9.65, Z_F1 + 0.481, Z_F1 + 0.515, 0.21, 0.19, 16, m_wal, frame="gb")
    g_furn.add_cyl_z(5.55, 9.65, Z_F1 + 0.515, Z_F1 + 1.24, 0.032, 0.020, 8, m_wal, frame="gb")
    for bdx, bdy, bz0, bz1 in [(-0.22, 0.14, 0.96, 1.38), (0.21, -0.13, 1.00, 1.42),
                               (0.16, 0.20, 1.06, 1.48), (-0.17, -0.18, 1.04, 1.44)]:
        g_furn.add_cyl_axis(g_furn.pt(5.55, 9.65, Z_F1 + bz0, "gb"),
                            g_furn.pt(5.55 + bdx, 9.65 + bdy, Z_F1 + bz1, "gb"), 0.015, 6, m_wal)
    for fi, (fx, fy, fz, rx, ry, rz) in enumerate([
        (0.00, 0.00, 1.34, 0.20, 0.20, 0.15), (-0.22, 0.14, 1.38, 0.17, 0.16, 0.13),
        (0.21, -0.13, 1.42, 0.18, 0.16, 0.13), (0.16, 0.20, 1.48, 0.16, 0.17, 0.13),
        (-0.17, -0.18, 1.44, 0.17, 0.16, 0.13), (-0.28, 0.02, 1.28, 0.14, 0.14, 0.11),
        (0.27, 0.05, 1.32, 0.15, 0.14, 0.11), (0.04, 0.27, 1.34, 0.14, 0.15, 0.11),
        (-0.05, -0.26, 1.30, 0.15, 0.14, 0.11), (-0.14, 0.22, 1.54, 0.15, 0.14, 0.12),
        (0.14, -0.21, 1.56, 0.15, 0.14, 0.12), (0.20, 0.12, 1.58, 0.14, 0.15, 0.12),
        (-0.20, -0.09, 1.55, 0.15, 0.14, 0.12), (-0.08, 0.09, 1.62, 0.17, 0.16, 0.13),
        (0.10, -0.07, 1.64, 0.16, 0.16, 0.13), (0.02, 0.14, 1.72, 0.14, 0.13, 0.11),
        (-0.09, -0.08, 1.70, 0.14, 0.14, 0.11), (0.00, 0.01, 1.80, 0.15, 0.14, 0.12),
        (-0.25, 0.22, 1.46, 0.12, 0.12, 0.10), (0.25, -0.20, 1.48, 0.12, 0.12, 0.10),
        (0.08, 0.26, 1.50, 0.12, 0.12, 0.10), (-0.08, -0.25, 1.48, 0.12, 0.12, 0.10),
    ]):
        g_furn.add_leaf_ellipsoid(5.55 + fx, 9.65 + fy, Z_F1 + fz, rx, ry, rz,
                                  m_fll if (fi % 3 == 1) else m_fol, frame="gb")
    # Curved/L-shaped Oak & Stone Reception Desk (u_b = 1.6..4.4, v_b = 6.4..7.6) w/ monitor + chair
    g_furn.add_box(1.60, 4.40, 6.40, 7.15, Z_F1, Z_F1 + 1.02, m_oak, frame="gb")
    g_furn.add_box(1.56, 4.44, 6.36, 7.19, Z_F1 + 1.02, Z_F1 + 1.07, m_stn, frame="gb")
    g_furn.add_box(1.60, 2.35, 7.15, 8.20, Z_F1, Z_F1 + 0.74, m_oak, frame="gb")
    g_furn.add_box(1.58, 2.37, 7.15, 8.22, Z_F1 + 0.74, Z_F1 + 0.78, m_stn, frame="gb")
    g_furn.add_cyl_z(3.00, 6.80, Z_F1 + 1.07, Z_F1 + 1.20, 0.018, 0.018, 8, m_blk, frame="gb")
    g_furn.add_box(2.70, 3.30, 6.78, 6.82, Z_F1 + 1.20, Z_F1 + 1.54, m_blk, frame="gb")
    g_furn.add_5star_chair(3.00, 7.75, Z_F1, (0, -1), m_blk, m_fab, frame="gb")
    # Plush beveled dark-leather club lounge armchairs (tapered chrome legs + plump beveled seat/back/arm cushions -> fixes R01-F06!)
    g_furn.add_box(4.60, 7.60, 1.60, 4.40, Z_F1, Z_F1 + 0.015, m_crp, frame="gb")
    g_furn.add_beveled_box(5.65, 6.75, 2.55, 3.35, Z_F1 + 0.42, Z_F1 + 0.47, m_oak, bevel_w=0.012, segs=1, frame="gb")
    g_furn.add_box(5.85, 6.18, 2.75, 3.05, Z_F1 + 0.47, Z_F1 + 0.50, m_crd, frame="gb")
    g_furn.add_box(6.25, 6.55, 2.82, 3.16, Z_F1 + 0.47, Z_F1 + 0.495, m_cgd, frame="gb")
    for lx in (5.75, 6.65):
        for ly in (2.65, 3.25):
            g_furn.add_cyl_z(lx, ly, Z_F1 + 0.015, Z_F1 + 0.42, 0.024, 0.024, 8, m_blk, frame="gb")
    for ax, ay, rot in [(5.05, 2.95, +1), (7.35, 2.95, -1)]:
        for lx in (ax - 0.32, ax + 0.32):
            for ly in (ay - 0.34, ay + 0.34):
                g_furn.add_cyl_z(lx, ly, Z_F1 + 0.015, Z_F1 + 0.14, 0.015, 0.022, 8, m_stl, frame="gb")
        g_furn.add_beveled_box(ax - 0.38, ax + 0.38, ay - 0.40, ay + 0.40, Z_F1 + 0.14, Z_F1 + 0.33, m_lth, bevel_w=0.025, segs=2, frame="gb")
        bx = ax - 0.27 * rot
        aa, ab = (bx + 0.095, ax + 0.37) if rot > 0 else (ax - 0.37, bx - 0.095)
        g_furn.add_beveled_box(aa, ab, ay - 0.265, ay + 0.265, Z_F1 + 0.332, Z_F1 + 0.475, m_lth, bevel_w=0.036, segs=2, frame="gb")
        g_furn.add_beveled_box(bx - 0.090, bx + 0.090, ay - 0.38, ay + 0.38, Z_F1 + 0.332, Z_F1 + 0.85, m_lth, bevel_w=0.040, segs=2, frame="gb")
        g_furn.add_beveled_box(aa, ab, ay - 0.40, ay - 0.275, Z_F1 + 0.332, Z_F1 + 0.63, m_lth, bevel_w=0.034, segs=2, frame="gb")
        g_furn.add_beveled_box(aa, ab, ay + 0.275, ay + 0.40, Z_F1 + 0.332, Z_F1 + 0.63, m_lth, bevel_w=0.034, segs=2, frame="gb")
    # Suspended white industrial metal dome pendants in 1F Lobby (SP-SRC-07! Rod grounded to Z_C1!)
    for pu, pv in [(3.00, 3.20), (6.20, 3.00), (6.20, 6.80), (3.00, 7.20)]:
        g_fix.add_cyl_z(pu, pv, Z_C1 - 0.72, Z_C1, 0.012, 0.012, 8, m_slv, frame="gb")
        g_fix.add_cyl_z(pu, pv, Z_C1 - 0.88, Z_C1 - 0.72, 0.24, 0.08, 16, m_prc, frame="gb")
        g_fix.add_cyl_z(pu, pv, Z_C1 - 0.90, Z_C1 - 0.86, 0.16, 0.16, 12, m_led, frame="gb")
    # Glowing Green Commercial EXIT Sign ceiling-mounted cleanly above East Courtyard doors (SP-SRC-07! 0 floating!)
    g_fix.add_sign_panel("u", 9.08, 1.85, 2.42, Z_C1 - 0.26, Z_C1, -1, m_sgn, m_slv, depth=0.04,
                         uv_rect=(0.51, 0.51, 0.99, 0.99), frame="gb")

    # 2. 1F NE Early Childhood Classroom (V2 North: u_b = 0.0..9.15, v_b = 18.80..27.90)
    add_partition("v", 18.80, 0.00, 9.15, Z_F1, Z_C1, "gb", door_c=2.40, door_w=1.05)
    add_child_classroom_set(4.80, 23.40, Z_F1, "gb", wall_chart_v=18.87, chart_dir=+1)
    # MCDLS Welcome Plaque mounted outside classroom corridor entry (BR quadrant)
    g_furn.add_sign_panel("v", 18.73, 3.25, 4.65, 1.35, 2.05, -1, m_sgn, m_oak, depth=0.022,
                          uv_rect=(0.51, 0.01, 0.99, 0.49), frame="gb")

    # 3. 1F North Playground Classroom Wing (V3: 3 MCDLS Lab Classrooms + Observation Corridor + West Mech Room!)
    for pu_d, dc_d in [(-25.20, 17.50), (-18.30, 18.50), (-13.10, 18.50), (-6.60, 19.80)]:
        v_lo_w = max(12.2, gb_v_at_sp_v(pu_d, 17.81))
        v_hi_w = 20.96 if (-18.35 < pu_d < -13.05) else 23.09
        add_partition("u", pu_d, v_lo_w, v_hi_w, Z_F1, Z_C1_V3, "gb", door_c=dc_d, door_w=0.98)
    add_child_classroom_set(-21.75, 19.60, Z_F1, "gb")
    add_child_classroom_set(-9.85, 20.40, Z_F1, "gb")
    add_child_classroom_set(-3.30, 20.40, Z_F1, "gb")
    # Playground Alcove Vestibule cubby bench (-15.7, 18.5)
    g_furn.add_box(-17.80, -16.10, 19.20, 19.75, Z_F1, Z_F1 + 0.44, m_brc, frame="gb")
    # West Mechanical Room: sealed gray industrial epoxy floor + detailed AHU, boiler/expansion tanks, twin ducts & switchgear (fixes R01-F05!)
    mech_poly = [
        gb_xy(-30.52, gb_v_at_sp_v(-30.52, 17.78)),
        gb_xy(-25.28, gb_v_at_sp_v(-25.28, 17.78)),
        gb_xy(-25.28, 23.02),
        gb_xy(-30.52, 23.02),
    ]
    g_int.add_prism_xy(mech_poly, Z_F1, Z_F1 + 0.010, m_epx)
    g_furn.add_box(-29.70, -26.70, 13.60, 15.65, Z_F1 + 0.010, Z_F1 + 1.88, m_slv, frame="gb")
    g_furn.add_box(-29.72, -29.68, 13.90, 15.35, Z_F1 + 0.28, Z_F1 + 1.62, m_blk, frame="gb")  # Intake louver plenum
    g_furn.add_cyl_z(-28.60, 14.60, Z_F1 + 1.88, Z_C1_V3, 0.28, 0.28, 12, m_slv, frame="gb")
    g_furn.add_cyl_z(-27.40, 14.60, Z_F1 + 1.88, Z_C1_V3, 0.22, 0.22, 12, m_slv, frame="gb")
    g_furn.add_cyl_z(-26.40, 19.60, Z_F1 + 0.010, Z_F1 + 1.75, 0.44, 0.44, 16, m_red, frame="gb")  # Hot-water boiler tank
    g_furn.add_cyl_z(-26.40, 21.10, Z_F1 + 0.010, Z_F1 + 1.35, 0.26, 0.26, 14, m_slv, frame="gb")  # Expansion tank
    g_furn.add_box(-29.75, -28.00, 16.50, 18.20, Z_F1 + 0.010, Z_F1 + 2.12, m_blk, frame="gb")  # Electrical switchgear cabinet
    g_furn.add_box(-28.00, -27.95, 16.70, 18.00, Z_F1 + 1.35, Z_F1 + 1.55, m_red, frame="gb")  # Main breaker disconnect handle

    # 4. 1F Angled Main Spine (V1a+V1b): Central Reinforced Corridor w/ REAL DOORWAYS INTO EVERY ROOM!
    add_partition("v", 7.20, 9.55, 36.80, Z_F1, Z_C1, "sp", door_cs=[15.60, 19.80, 27.60], door_w=0.98, swing_dir=-1)
    add_partition("v", 10.60, 9.55, 38.60, Z_F1, Z_C1, "sp", door_cs=[18.28, 22.28, 25.20, 34.80], door_w=0.96, swing_dir=-1)
    # 1F East-Central Parent Welcome Lounge & Stroller Alcove (u_sp = 32.0..38.8, v_sp = 10.7..17.5 -> ZERO empty oak wedge! fixes R01-F05!)
    g_furn.add_box(32.80, 38.20, 11.40, 16.40, Z_F1, Z_F1 + 0.015, m_crp, frame="sp")
    g_furn.add_beveled_box(34.60, 36.40, 13.45, 14.35, Z_F1 + 0.42, Z_F1 + 0.47, m_oak, bevel_w=0.012, segs=1, frame="sp")
    for lx in (34.72, 36.28):
        for ly in (13.55, 14.25):
            g_furn.add_cyl_z(lx, ly, Z_F1 + 0.015, Z_F1 + 0.42, 0.022, 0.022, 8, m_blk, frame="sp")
    for sv_c, sdir in [(12.20, +1), (15.60, -1)]:
        g_furn.add_beveled_box(34.30, 36.70, sv_c - 0.42, sv_c + 0.42, Z_F1 + 0.015, Z_F1 + 0.44, m_lth, bevel_w=0.032, segs=2, frame="sp")
        by_s = sv_c - 0.34 * sdir
        g_furn.add_beveled_box(34.30, 36.70, by_s - 0.10, by_s + 0.10, Z_F1 + 0.442, Z_F1 + 0.88, m_lth, bevel_w=0.035, segs=2, frame="sp")
    # Birch children's storybook shelf tucked cleanly along North side of Parent Lounge (unobstructed corridor vista in probe_05!)
    g_furn.add_box(34.30, 36.70, 16.95, 17.35, Z_F1, Z_F1 + 1.12, m_brc, frame="sp")
    g_furn.add_box(34.50, 36.50, 16.86, 16.95, Z_F1 + 0.72, Z_F1 + 1.02, m_crd, frame="sp")
    # Observation Corridor North wall along v_sp = 17.65 with One-Way Mirrored Observation Glass into V3 Classrooms!
    add_partition("v", 17.65, 13.50, 21.50, Z_F1, Z_C1, "sp", obs_win=True)
    add_partition("v", 17.65, 22.50, 30.50, Z_F1, Z_C1, "sp", obs_win=True)
    # Researcher observation desks w/ slim coding monitors, keyboards & research clipboards + hallway wall poster!
    for obs_u in (17.50, 26.50):
        g_furn.add_box(obs_u - 1.20, obs_u + 1.20, 16.65, 17.35, Z_F1 + 0.70, Z_F1 + 0.75, m_oak, frame="sp")
        for lu in (obs_u - 1.12, obs_u + 1.12):
            g_furn.add_box(lu - 0.04, lu + 0.04, 16.70, 17.30, Z_F1, Z_F1 + 0.70, m_blk, frame="sp")
        g_furn.add_box(obs_u - 0.56, obs_u - 0.32, 17.08, 17.24, Z_F1 + 0.75, Z_F1 + 0.77, m_blk, frame="sp")
        g_furn.add_cyl_z(obs_u - 0.44, 17.16, Z_F1 + 0.77, Z_F1 + 0.88, 0.015, 0.015, 8, m_blk, frame="sp")
        g_furn.add_box(obs_u - 0.68, obs_u - 0.20, 17.14, 17.18, Z_F1 + 0.88, Z_F1 + 1.16, m_blk, frame="sp")
        g_furn.add_box(obs_u + 0.24, obs_u + 0.58, 16.82, 17.08, Z_F1 + 0.75, Z_F1 + 0.77, m_prc, frame="sp")
        g_furn.add_5star_chair(obs_u - 0.50, 16.10, Z_F1, (0, +1), m_blk, m_fab, frame="sp")
        g_furn.add_5star_chair(obs_u + 0.50, 16.10, Z_F1, (0, +1), m_blk, m_fab, frame="sp")
    # Walnut baseboard + framed HDFS research poster along South wall of Observation Corridor (right wall of int_03!)
    g_furn.add_box(14.95, 23.05, 14.57, 14.59, Z_F1, Z_F1 + 0.12, m_wal, frame="sp")
    g_furn.add_sign_panel("v", 14.57, 17.20, 19.20, Z_F1 + 1.15, Z_F1 + 2.25, +1, m_dsp, m_wal, depth=0.024,
                          uv_rect=(0.51, 0.51, 0.99, 0.99), frame="sp")
    # 1F South Spine Rooms (partitions strictly stopped at 7.13 -> 0 T-junction drywall SAT!)
    for pu_s in (9.20, 16.50, 24.50):
        add_partition("u", pu_s, 0.34, 7.13, Z_F1, Z_C1, "sp")
    add_office_set(5.20, 3.80, Z_F1, "sp", facing_y=+1)           # SW Family Assessment Office
    add_office_set(20.50, 3.80, Z_F1, "sp", facing_y=+1)          # Room 157 MCDLS Program Office
    add_conference_room(29.80, 3.80, Z_F1, 3.60, "sp", screen_axis="u", screen_c=24.58, screen_dir=+1, n_chairs_side=3)
    # 1F Commercial Child-Care Prep Kitchen: ceramic quarry tile floor, stainless prep island w/ legs, 6-burner range + hood, double fridge & shaker cabinets! (fixes R01-F05!)
    g_int.add_box(9.52, 16.40, 0.38, 7.10, Z_F1, Z_F1 + 0.010, m_ktl, uv_scale=0.65, frame="sp")
    # Center stainless prep island (4 tubular legs + lower shelf + worktop)
    g_furn.add_box(11.10, 14.90, 3.25, 4.25, Z_F1 + 0.85, Z_F1 + 0.90, m_stl, frame="sp")
    g_furn.add_box(11.20, 14.80, 3.35, 4.15, Z_F1 + 0.24, Z_F1 + 0.28, m_stl, frame="sp")
    for lx in (11.22, 14.78):
        for ly in (3.37, 4.13):
            g_furn.add_cyl_z(lx, ly, Z_F1 + 0.010, Z_F1 + 0.85, 0.025, 0.025, 8, m_stl, frame="sp")
    # North prep counter w/ oak shaker base cabinets, stainless top, hollow double sink & gooseneck faucet (clear of 15.60 door!)
    g_furn.add_box(9.60, 14.80, 6.35, 7.08, Z_F1 + 0.010, Z_F1 + 0.86, m_oak, frame="sp")
    g_furn.add_box(9.60, 14.80, 6.33, 7.10, Z_F1 + 0.86, Z_F1 + 0.90, m_stl, frame="sp")
    g_furn.add_hollow_sink(12.20, 6.72, Z_F1 + 0.91, 0.72, 0.46, 0.20, m_stl, frame="sp")
    g_furn.add_cyl_z(12.20, 6.96, Z_F1 + 0.90, Z_F1 + 1.18, 0.014, 0.014, 8, m_stl, frame="sp")
    # Commercial 6-burner range + cast-iron burner grates + stainless canopy exhaust hood anchored to Z_C1!
    g_furn.add_box(12.40, 14.10, 0.44, 1.32, Z_F1 + 0.010, Z_F1 + 0.88, m_stl, frame="sp")
    for bu_r in (12.68, 13.25, 13.82):
        for bv_r in (0.68, 1.08):
            g_furn.add_box(bu_r - 0.16, bu_r + 0.16, bv_r - 0.14, bv_r + 0.14, Z_F1 + 0.88, Z_F1 + 0.915, m_blk, frame="sp")
    g_furn.add_box(12.25, 14.25, 0.40, 1.48, Z_F1 + 2.15, Z_F1 + 2.65, m_stl, frame="sp")
    g_furn.add_box(12.85, 13.65, 0.55, 1.15, Z_F1 + 2.65, Z_C1, m_stl, frame="sp")
    # Double-door stainless commercial reach-in refrigerator w/ twin chrome handles
    g_furn.add_box(9.70, 11.20, 0.44, 1.35, Z_F1 + 0.010, Z_F1 + 2.08, m_stl, frame="sp")
    g_furn.add_box(10.36, 10.40, 1.352, 1.39, Z_F1 + 1.05, Z_F1 + 1.65, m_blk, frame="sp")
    g_furn.add_box(10.50, 10.54, 1.352, 1.39, Z_F1 + 1.05, Z_F1 + 1.65, m_blk, frame="sp")
    # 1F Men's & Women's ADA Restrooms (cleanly non-overlapping T-junctions!)
    add_partition("v", 14.50, 14.93, 23.07, Z_F1, Z_C1, "sp")
    add_partition("u", 15.00, 10.67, 14.43, Z_F1, Z_C1, "sp")
    add_partition("u", 19.00, 10.67, 14.43, Z_F1, Z_C1, "sp")
    add_partition("u", 23.00, 10.67, 14.43, Z_F1, Z_C1, "sp")
    add_restroom_suite(15.08, 18.92, 10.72, 14.42, Z_F1, Z_C1, "sp")
    add_restroom_suite(19.08, 22.92, 10.72, 14.42, Z_F1, Z_C1, "sp")
    # West Turnaround Drop-Off Check-in Desk (u_sp = 11.2..13.0, v_sp = 13.5..15.8)
    g_furn.add_box(11.40, 12.20, 13.40, 15.60, Z_F1, Z_F1 + 1.04, m_oak, frame="sp")
    g_furn.add_box(11.36, 12.24, 13.36, 15.64, Z_F1 + 1.04, Z_F1 + 1.08, m_stn, frame="sp")

    # --------------------------------------------------------------------------
    # D. FLOOR 2 ROOMS & FURNISHINGS (Z = 4.85..8.25 m — MFRI 210, DEPT HEAD 256, SKYBRIDGE, OFFICES, LABS!)
    # --------------------------------------------------------------------------
    # 1. 2F MFRI — Military Family Research Institute Suite Room 210 (V2 South: u_b = 0.08..9.15, v_b = 0.34..10.30)
    # Full-height silver glass storefront wall w/ open double doors cleanly enclosing Suite 210 from Main Spine Corridor (fixes R01-F05!)
    add_glass_storefront(0.08, 0.36, 10.28, Z_F2, Z_C2, 7.55, 9.35, frame="gb")
    add_conference_room(4.80, 4.90, Z_F2, 4.40, "gb", screen_axis="v", screen_c=10.28, screen_dir=-1, n_chairs_side=4)
    add_credenza(2.60, 7.00, 9.55, 10.18, Z_F2, "gb")
    # ROOM 210 MFRI Plaque mounted flush on North presentation wall cleanly RIGHT of TV & credenza (u_b=7.35..8.75 -> 0 overlap, 0 floating!)
    g_furn.add_sign_panel("v", 10.29, 7.35, 8.75, Z_F2 + 1.35, Z_F2 + 2.05, -1, m_sgn, m_blk, depth=0.024,
                          uv_rect=(0.01, 0.01, 0.49, 0.49), frame="gb")
    # 2. 2F Fowler Skybridge Connector Gallery (walkable LEVEL V6 Collar u_b = 9.49..12.16, 3 panoramic UNOBSTRUCTED windows!)
    g_furn.add_box(9.50, 12.14, 15.23, 18.39, Z_F2, Z_F2 + 0.018, m_oak, frame="gb")
    g_furn.add_box(10.05, 11.75, 17.55, 18.08, Z_F2 + 0.018, Z_F2 + 0.48, m_oak, frame="gb")
    # Mount Purdue HHS Display cleanly on solid East drywall face of Elevator Shaft (u_b=7.62) — ZERO window overlap!
    g_furn.add_sign_panel("u", 7.62, 15.05, 16.65, Z_F2 + 1.15, Z_F2 + 2.35, +1, m_dsp, m_wal, depth=0.026,
                          uv_rect=(0.01, 0.01, 0.49, 0.49), frame="gb")
    # 3. 2F Department Head Suite Room 256 (V2 North: u_b = 0.0..9.15, v_b = 18.80..27.90)
    add_partition("v", 18.80, 0.00, 9.15, Z_F2, Z_C2, "gb", door_c=2.40, door_w=1.00)
    add_office_set(4.80, 23.60, Z_F2, "gb", facing_y=-1)
    # 4. 2F Angled Spine (V1a+V1b): REAL DOORWAYS INTO ALL SOUTH OFFICES, RESTROOMS, NORTH OFFICES, LABS & EAST-CENTRAL SUITES!
    add_partition("v", 7.20, 5.00, 38.55, Z_F2, Z_C2, "sp", door_cs=[6.20, 11.20, 17.80, 24.50, 31.20, 36.20], door_w=0.96, swing_dir=-1)
    add_partition("v", 10.60, 9.55, 39.40, Z_F2, Z_C2, "sp", door_cs=[12.20, 18.28, 22.28, 25.40, 29.80, 33.80, 37.60], door_w=0.92, swing_dir=-1)
    for pu_o in (7.80, 14.50, 21.20, 27.90, 34.20):
        add_partition("u", pu_o, 0.34, 7.13, Z_F2, Z_C2, "sp")
    for cu_o in (4.20, 11.15, 17.85, 24.55, 31.20):
        add_office_set(cu_o, 3.80, Z_F2, "sp", facing_y=+1)
    # 2F East-Central South HDFS Advising Office (cleanly clear of 34.20 partition & South 15-deg kink/storefront!)
    add_office_set(35.80, 3.80, Z_F2, "sp", facing_y=+1, bookcase_side=-1, guest_chair=False)
    # Framed HHS print on West partition wall of Faculty Office (visible in int_08!)
    g_furn.add_sign_panel("u", 14.57, 2.60, 4.10, Z_F2 + 1.25, Z_F2 + 2.25, +1, m_dsp, m_wal, depth=0.024,
                          uv_rect=(0.01, 0.01, 0.49, 0.49), frame="sp")
    add_partition("v", 14.50, 14.93, 23.07, Z_F2, Z_C2, "sp")
    for pu_n in (15.00, 19.00, 23.00):
        add_partition("u", pu_n, 10.67, 14.43, Z_F2, Z_C2, "sp")
    # Open wide cased portals (ajar=False) connecting 2F Coding Lab (15..19) & Copy/Mail Room (19..23) -> 0 sealed rooms! (fixes R01-F05!)
    add_partition("u", 15.00, 14.57, 17.70, Z_F2, Z_C2, "sp", door_c=16.10, door_w=1.20, ajar=False)
    add_partition("u", 19.00, 14.57, 17.70, Z_F2, Z_C2, "sp", door_c=16.10, door_w=1.20, ajar=False)
    add_partition("u", 23.00, 14.57, 17.70, Z_F2, Z_C2, "sp", door_c=16.10, door_w=1.20, ajar=False)
    add_partition("u", 27.80, 10.67, 17.70, Z_F2, Z_C2, "sp")
    # Two new sunlit 2F North East-Central MFRI Research Offices (Room 214 & Room 216 behind new 2F North windows -> ZERO empty wedge!)
    add_partition("u", 31.80, 10.67, 17.70, Z_F2, Z_C2, "sp")
    add_partition("u", 35.80, 10.67, 17.70, Z_F2, Z_C2, "sp")
    add_office_set(33.80, 14.30, Z_F2, "sp", facing_y=-1, bookcase_side=-1)
    add_office_set(37.60, 14.30, Z_F2, "sp", facing_y=-1, bookcase_side=-1)
    add_restroom_suite(15.08, 18.92, 10.72, 14.42, Z_F2, Z_C2, "sp")
    add_restroom_suite(19.08, 22.92, 10.72, 14.42, Z_F2, Z_C2, "sp")
    # Furnish 2F Research Coding Lab (15.4..18.6, 15.0..17.3) & Copy/Print Room (19.4..22.6, 15.0..17.3) — ZERO empty rooms!
    g_furn.add_box(16.00, 18.40, 16.40, 17.15, Z_F2 + 0.70, Z_F2 + 0.75, m_oak, frame="sp")
    g_furn.add_box(16.08, 16.20, 16.46, 17.08, Z_F2, Z_F2 + 0.70, m_blk, frame="sp")
    g_furn.add_box(18.20, 18.32, 16.46, 17.08, Z_F2, Z_F2 + 0.70, m_blk, frame="sp")
    g_furn.add_5star_chair(16.70, 15.85, Z_F2, (0, +1), m_blk, m_fab, frame="sp")
    g_furn.add_5star_chair(17.70, 15.85, Z_F2, (0, +1), m_blk, m_fab, frame="sp")
    g_furn.add_box(19.50, 21.80, 16.50, 17.25, Z_F2, Z_F2 + 0.86, m_wal, frame="sp")
    g_furn.add_box(19.48, 21.82, 16.48, 17.27, Z_F2 + 0.86, Z_F2 + 0.90, m_stn, frame="sp")
    g_furn.add_box(21.65, 22.45, 14.70, 15.35, Z_F2, Z_F2 + 1.05, m_slv, frame="sp")  # Multifunction copier (clear of room center!)
    add_office_set(12.20, 14.20, Z_F2, "sp", facing_y=-1)
    add_office_set(25.40, 14.20, Z_F2, "sp", facing_y=-1)
    g_furn.add_box(28.05, 31.20, 16.80, 17.50, Z_F2, Z_F2 + 0.88, m_wal, frame="sp")
    g_furn.add_box(28.03, 31.22, 16.78, 17.52, Z_F2 + 0.88, Z_F2 + 0.92, m_stn, frame="sp")
    g_furn.add_hollow_sink(29.60, 17.15, Z_F2 + 0.93, 0.56, 0.42, 0.16, m_stl, frame="sp")
    g_furn.add_box(28.05, 28.95, 11.40, 12.25, Z_F2, Z_F2 + 1.98, m_stl, frame="sp")

    # --------------------------------------------------------------------------
    # E. FLOOR 3 ROOMS & FURNISHINGS (Z = 9.55..12.95 m — CLERESTORY EXECUTIVE BOARDROOM, CENTERS & RM 336!)
    # --------------------------------------------------------------------------
    # Full-height silver glass storefront wall w/ open double doors cleanly enclosing 3F Executive Boardroom (fixes R01-F05!)
    add_glass_storefront(0.42, 0.80, 10.28, Z_F3, Z_C3, 7.55, 9.35, frame="gb")
    # Distinct 3F Executive Boardroom Display (Mat_Sign_Boardroom3F -> ZERO duplication of 2F MFRI! fixes R01-F06!)
    add_conference_room(4.40, 5.10, Z_F3, 5.20, "gb", screen_axis="v", screen_c=10.28, screen_dir=-1,
                        n_chairs_side=5, screen_mat=m_brd3, screen_uv=(0.01, 0.01, 0.99, 0.99))
    add_credenza(2.20, 6.60, 9.58, 10.18, Z_F3, "gb")
    add_partition("v", 18.80, 0.36, 8.70, Z_F3, Z_C3, "gb", door_c=2.40, door_w=1.00)
    add_conference_room(4.40, 23.20, Z_F3, 3.80, "gb", screen_axis="v", screen_c=18.88, screen_dir=+1, n_chairs_side=3)
    # Real doorways into ALL 3F faculty suites, restrooms, Room 336 Grad Commons & East-Central Research Suites!
    add_partition("v", 7.20, 5.00, 38.20, Z_F3, Z_C3, "sp", door_cs=[6.40, 11.60, 18.60, 25.60, 31.80, 36.20], door_w=0.96, swing_dir=-1)
    add_partition("v", 10.60, 10.00, 38.90, Z_F3, Z_C3, "sp", door_cs=[12.40, 18.28, 22.28, 25.20, 33.40, 37.20], door_w=0.92, swing_dir=-1)
    for pu_o in (8.20, 15.20, 22.20, 29.00, 34.20):
        add_partition("u", pu_o, 0.80, 7.13, Z_F3, Z_C3, "sp")
    for cu_o in (4.60, 11.70, 18.70, 25.60, 31.80):
        add_office_set(cu_o, 4.00, Z_F3, "sp", facing_y=+1)
    add_office_set(35.80, 4.00, Z_F3, "sp", facing_y=+1, bookcase_side=-1, guest_chair=False)
    add_partition("v", 14.50, 14.93, 23.07, Z_F3, Z_C3, "sp")
    add_partition("u", 15.00, 10.67, 14.43, Z_F3, Z_C3, "sp")
    add_partition("u", 19.00, 10.67, 14.43, Z_F3, Z_C3, "sp")
    add_partition("u", 23.00, 10.67, 14.43, Z_F3, Z_C3, "sp")
    # Open wide cased portal in u_sp=23.00 connecting 3F Center on Aging Lounge directly into Room 336 Grad Commons -> 0 sealed rooms!
    add_partition("u", 23.00, 14.57, 17.25, Z_F3, Z_C3, "sp", door_c=15.95, door_w=1.30, ajar=False)
    add_restroom_suite(15.08, 18.92, 10.72, 14.42, Z_F3, Z_C3, "sp")
    add_restroom_suite(19.08, 22.92, 10.72, 14.42, Z_F3, Z_C3, "sp")
    # 3F Center on Aging Reading Lounge North of 3F Restrooms (u_sp = 15.6..21.6, v_sp = 14.9..16.9 — open West & East!)
    g_furn.add_box(15.60, 21.60, 14.90, 16.90, Z_F3, Z_F3 + 0.015, m_crp, frame="sp")
    g_furn.add_beveled_box(17.20, 19.80, 15.05, 15.80, Z_F3 + 0.015, Z_F3 + 0.44, m_lth, bevel_w=0.030, segs=2, frame="sp")
    g_furn.add_beveled_box(17.20, 19.80, 15.05, 15.22, Z_F3 + 0.442, Z_F3 + 0.86, m_lth, bevel_w=0.030, segs=2, frame="sp")
    g_furn.add_beveled_box(17.60, 19.40, 16.10, 16.65, Z_F3 + 0.42, Z_F3 + 0.47, m_oak, bevel_w=0.012, segs=1, frame="sp")
    for lx in (17.70, 19.30):
        for ly in (16.18, 16.57):
            g_furn.add_cyl_z(lx, ly, Z_F3 + 0.015, Z_F3 + 0.42, 0.022, 0.022, 8, m_blk, frame="sp")
    add_office_set(12.20, 14.20, Z_F3, "sp", facing_y=-1, bookcase_side=-1)
    # 3F Room 336 Grad Research Commons w/ unobstructed HDFS 310 whiteboard (40 cm cleanly clear of 15.30 doorway casing!)
    g_furn.add_sign_panel("u", 23.08, 12.10, 14.90, Z_F3 + 1.05, Z_F3 + 2.30, +1, m_dsp, m_slv, depth=0.026,
                          uv_rect=(0.51, 0.01, 0.99, 0.49), frame="sp")
    add_office_set(25.40, 14.20, Z_F3, "sp", facing_y=-1, bookcase_side=0, guest_chair=False)
    add_office_set(28.60, 14.20, Z_F3, "sp", facing_y=-1, bookcase_side=+1, guest_chair=False)
    # 3F East-Central North Center for Families Suite & Graduate Study Commons (u_sp = 31.4..39.0 -> ZERO empty wedge!)
    add_partition("u", 31.40, 10.67, 17.25, Z_F3, Z_C3, "sp")
    add_partition("u", 35.40, 10.67, 17.25, Z_F3, Z_C3, "sp")
    add_office_set(33.40, 14.10, Z_F3, "sp", facing_y=-1, bookcase_side=-1)
    # 3F Graduate Study Collaborative Table & 4 Ergonomic Chairs
    g_furn.add_box(36.00, 38.60, 12.20, 16.10, Z_F3, Z_F3 + 0.014, m_crp, frame="sp")
    g_furn.add_box(36.70, 37.90, 13.20, 15.20, Z_F3 + 0.71, Z_F3 + 0.76, m_wal, frame="sp")
    g_furn.add_cyl_z(37.30, 13.70, Z_F3 + 0.014, Z_F3 + 0.71, 0.16, 0.12, 12, m_blk, frame="sp")
    g_furn.add_cyl_z(37.30, 14.70, Z_F3 + 0.014, Z_F3 + 0.71, 0.16, 0.12, 12, m_blk, frame="sp")
    for gv_c in (13.65, 14.75):
        g_furn.add_5star_chair(36.22, gv_c, Z_F3 + 0.014, (+1, 0), m_blk, m_fab, frame="sp")
        g_furn.add_5star_chair(38.38, gv_c, Z_F3 + 0.014, (-1, 0), m_blk, m_fab, frame="sp")

    # --------------------------------------------------------------------------
    # F. PHYSICAL RECESSED 2x4 LED CEILING TROFFERS + CAMERA-INVISIBLE AREA LIGHTS (ALL 3 FLOORS!)
    # --------------------------------------------------------------------------
    def add_area_light(name, a, b, z, energy, sx, sy, col=(1.0, 0.95, 0.86), frame="gb"):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = gb(a, b, z) if frame == "gb" else sp(a, b, z)
        lo.rotation_euler = (0.0, 0.0, TH_B if frame == "gb" else TH_A)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        asset_col.objects.link(lo)
        lo.parent = root

    def add_troffer(cu, cv, z_ceil, frame):
        """Physical flush 2x4 ft recessed LED troffer luminaire anchored cleanly to ACT ceiling soffit!"""
        g_fix.add_box(cu - 0.30, cu + 0.30, cv - 0.60, cv + 0.60, z_ceil - 0.025, z_ceil, m_led, frame=frame)

    # 1F, 2F, 3F Physical Troffers & Invisible Broad Soft AREA Lights (every single room brightly illuminated!)
    for fl_idx, zc in enumerate([Z_C1, Z_C2, Z_C3]):
        fn = fl_idx + 1
        # V2 East Wing (South Lobby/MFRI/Boardroom, Core/Elevator, North Classroom/Dept Head/Centers)
        for v_lt, en, nm in [(4.8, 420.0, "S"), (13.0, 280.0, "Core"), (16.5, 260.0, "Elev"), (23.4, 380.0, "N")]:
            add_area_light(f"HNLY_Lt_F{fn}_V2_{nm}", 4.5, v_lt, zc - 0.14, en, 3.2, 4.0, frame="gb")
            if not (fn == 1 and nm == "S"):  # 1F Lobby uses white industrial dome pendants!
                add_troffer(3.2, v_lt, zc, "gb")
                if nm != "Core":
                    add_troffer(6.2, v_lt, zc, "gb")
        # V1a+V1b Angled Spine (troffers cleanly centered in rooms away from partition walls -> 0 SAT!)
        for u_lt in (5.0, 12.0, 17.0, 26.5, 29.8, 33.6, 37.4):
            if u_lt in (5.0, 12.0, 17.0, 26.5, 31.5, 35.8) or u_lt in (29.8, 35.8):
                add_area_light(f"HNLY_Lt_F{fn}_SpS_{int(u_lt)}", u_lt, 3.8, zc - 0.14, 340.0, 3.6, 2.8, frame="sp")
                add_troffer(u_lt, 3.8, zc, "sp")
            if u_lt >= 11.0:
                add_area_light(f"HNLY_Lt_F{fn}_SpC_{int(u_lt)}", u_lt, 8.9, zc - 0.14, 240.0, 3.8, 1.8, frame="sp")
                add_troffer(u_lt, 8.9, zc, "sp")
                add_area_light(f"HNLY_Lt_F{fn}_SpN_{int(u_lt)}", u_lt, 13.8, zc - 0.14, 320.0, 3.4, 2.8, frame="sp")
                add_troffer(u_lt, 13.8, zc, "sp")
        add_area_light(f"HNLY_Lt_F{fn}_SpS_358", 35.8, 3.8, zc - 0.14, 340.0, 3.0, 2.8, frame="sp")
        add_troffer(35.8, 3.8, zc, "sp")
        # Bright Stairwell Shaft Lighting (East Core Stairwell & SW Fire Stairwell on every floor!)
        add_area_light(f"HNLY_Lt_F{fn}_StairEast", 7.20, 12.40, zc - 0.18, 260.0, 2.2, 2.6, frame="gb")
        add_area_light(f"HNLY_Lt_F{fn}_StairSW", 3.05, 10.05, zc - 0.18, 220.0, 2.0, 2.0, frame="sp")
    add_troffer(7.20, 12.40, Z_C3, "gb")
    add_troffer(3.05, 10.05, Z_C3, "sp")
    # 1F V3 North Playground Classroom Wing lights (3 classrooms + Alcove + Mech Room)
    for u_v3, nm in [(-27.8, "Mech"), (-21.8, "Cl1"), (-15.7, "Alc"), (-9.8, "Cl2"), (-3.3, "Cl3")]:
        add_area_light(f"HNLY_Lt_F1_V3_{nm}", u_v3, 19.8, Z_C1_V3 - 0.14, 420.0, 3.8, 3.2, frame="gb")
        add_troffer(u_v3, 19.8, Z_C1_V3, "gb")
    # 2F V6 Fowler Skybridge Collar interior light (anchored cleanly to lowered Z_C2 = 8.25 ceiling -> 0 floating!)
    add_area_light("HNLY_Lt_F2_Skybridge", 10.9, 16.8, Z_C2 - 0.14, 240.0, 1.8, 1.8, frame="gb")
    add_troffer(10.9, 16.8, Z_C2, "gb")


# ==============================================================================
# 6. MAIN SCENE ASSEMBLY & PORTABLE .BLEND EXPORT
# ==============================================================================
def build_hanley():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    asset_col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(asset_col)
    # Identity AssetRoot at (0,0,0) preserving direct campus world coordinates!
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    asset_col.objects.link(root)

    mats, M = build_materials()

    g_brick = GeomBuilder("gb")
    g_trim = GeomBuilder("gb")
    g_metal = GeomBuilder("gb")
    g_glaze = GeomBuilder("gb")
    g_roof = GeomBuilder("gb")
    g_int = GeomBuilder("gb")
    g_furn = GeomBuilder("gb")
    g_stairs = GeomBuilder("gb")
    g_fix = GeomBuilder("gb")

    build_exterior(M, g_brick, g_trim, g_metal, g_glaze, g_roof, g_int)
    build_interior(M, g_int, g_furn, g_stairs, g_fix, asset_col, root)

    g_brick.finalize("HNLY_Exterior_BrickWalls", asset_col, root, mats)
    g_trim.finalize("HNLY_Exterior_LimestoneAndStairs", asset_col, root, mats)
    g_metal.finalize("HNLY_Exterior_CanopiesClerestorySkybridge", asset_col, root, mats)
    g_glaze.finalize("HNLY_Exterior_GlazingAndDoors", asset_col, root, mats)
    g_roof.finalize("HNLY_Exterior_StandingSeamRoofAndWells", asset_col, root, mats)
    g_int.finalize("HNLY_Interior_SlabsCeilingsPartitions", asset_col, root, mats)
    g_furn.finalize("HNLY_Interior_FurnishingsAndSignage", asset_col, root, mats)
    g_stairs.finalize("HNLY_Interior_SwitchbackStairs", asset_col, root, mats)
    g_fix.finalize("HNLY_Interior_LightingAndLifeSafety", asset_col, root, mats)

    # Guarantee 100% portable //textures/<name> paths across BOTH img.filepath and img.packed_files[*].filepath!
    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()
        rel_p = f"//textures/{os.path.basename(img.name)}"
        img.filepath = rel_p
        for pf in img.packed_files:
            pf.filepath = rel_p
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    meshes = [o for o in asset_col.objects if o.type == "MESH"]
    lights = [o for o in asset_col.objects if o.type == "LIGHT"]
    v_tot = sum(len(o.data.vertices) for o in meshes)
    p_tot = sum(len(o.data.polygons) for o in meshes)
    print(f"SUCCESS: Saved {BLEND_OUT}")
    print(f"  Objects: {len(asset_col.objects)} ({len(meshes)} meshes, {len(lights)} invisible AREA lights, 1 root)")
    print(f"  Geometry: {v_tot:,} verts, {p_tot:,} polys, {len(mats)} mats, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    build_hanley()
