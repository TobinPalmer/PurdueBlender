"""
Second-Pass Museum-Grade Builder — R144 Wood Street Parking Garage (PGW)
Asset ID : massing_wood_street_garage_pgw_2fa056e
Address  : 120 S Grant St, West Lafayette, IN 47907 (Purdue GIS FID 254 / BID0000793)
Contract : Scene=Building_massing_wood_street_garage_pgw_2fa056e
           Collection=Asset_massing_wood_street_garage_pgw_2fa056e (sole)
           Root=AssetRoot_massing_wood_street_garage_pgw_2fa056e (identity, 100% parented)
           local_coordinates=True, all vertices z >= 0.000 m, exact 18-vertex GIS FID 254 perimeter
Targets  : 0/0/0 strict BVH SAT (4mm & 6mm), 0 inverted shells, 0 non-manifold edges,
           0 BFS floating >18mm, 0 blocked glazing, 0 flat shaders, 0 visible AREA lights,
           5/5 packed 2x RGBA signage textures with empty filepath.
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

# ==============================================================================
# 1. EXACT GIS FID 254 TRANSFORM, STRUCTURAL GRID & DOUBLE-HELIX ELEVATION MODEL
# ==============================================================================
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_ID = "massing_wood_street_garage_pgw_2fa056e"
BLEND_OUT = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r02", "textures")

# Rigid local rotated frame (u, v, z) aligned to exact 179.52 deg GIS FID 254 bearing
CX, CY = 1.262766, -0.074881
THETA = math.radians(-0.4838)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    """Map rotated building coordinates (u=East, v=North, z=Up) to campus-local (x, y, z)."""
    x = CX + u * COS_T + v * SIN_T
    y = CY - u * SIN_T + v * COS_T
    return Vector((x, y, z))


# Main garage outer spandrel planes (exact fit to GIS FID 254 main rectangle 34.92 m x 115.08 m)
U0, U1 = -17.46, +17.46
V0, V1 = -57.54, +57.54
SPINE_HW = 0.30          # Central spine column & shear wall half-width (u in [-0.30, +0.30])
SPANDREL_T = 0.22        # Architectural precast spandrel thickness
COL_HW = 0.34            # Exterior proud column half-width along V (0.68 m wide)
COL_PROUD = 0.20         # Exterior column projection proud of outer spandrel face
COL_IN = 0.35            # Exterior column inward depth from outer spandrel face
T_SLAB = 0.24            # Structural deck slab thickness
H_STORY = 3.048          # Exact 10'-0" vertical story module (verified by 3DEP LiDAR S13)

# Exact 14-column (13-bay) imperial longitudinal structural grid:
# 24' + 4x32' + 3x24' + 4x32' + 24' = 376'-0" (114.6048 m centerline-to-centerline)
BAY_FT = [24, 32, 32, 32, 32, 24, 24, 24, 32, 32, 32, 32, 24]
_g_acc = [0.0]
for bft in BAY_FT:
    _g_acc.append(_g_acc[-1] + bft * 0.3048)
_g_half = _g_acc[-1] * 0.5
G_VS = [_g_half - d for d in _g_acc]  # G01 (+57.3024) down to G14 (-57.3024)
# G06 = G_VS[5] = +10.9728 (West 1-story step line!)
# G07 = G_VS[6] = +3.6576, G08 = G_VS[7] = -3.6576 (Central crown crossover Bay 07!)
# G09 = G_VS[8] = -10.9728 (East 1-story step line!)
V_STEP_N = G_VS[5]   # +10.9728 m
V_CROWN_N = G_VS[6]  # +3.6576 m
V_CROWN_S = G_VS[7]  # -3.6576 m
V_STEP_S = G_VS[8]   # -10.9728 m
V_TURN_N = 45.00
V_TURN_S = -45.00

# Base turnaround datum for Deck 2 (k=0) through Deck 8 (k=6):
# Deck 8 (k=6) turnaround = 0.912 + 6 * 3.048 = 19.200 m (matches LiDAR +19.20 m to 0.00 m!)
Z_TURN0 = 0.912
Z_GROUND = 0.18  # Continuous ground floor slab top (z=0.00..0.18 m)


def ramp_dz(s):
    """Continuous piecewise-linear helix rise dz(s) in [0.0, 3.048] along travel coordinate s.
    s = +v on West Bay (driving North), s = -v on East Bay (driving South).
    Matches 3DEP LiDAR S13: turnaround 0.00, crown s in [-3.66, +3.66] at +1.524 m (5'-0"),
    step s = +10.97 at +1.700 m (Deck 8 = +20.90 m, parapet +21.98 m; k-1 below = +17.852 m),
    rising linearly to +3.048 m at s = +45.00 m!"""
    if s <= -45.0:
        return 0.0
    elif s <= -3.6576:
        t = (s - (-45.0)) / (-3.6576 - (-45.0))
        return 1.524 * t
    elif s <= 3.6576:
        return 1.524
    elif s <= 10.9728:
        t = (s - 3.6576) / (10.9728 - 3.6576)
        return 1.524 + 0.176 * t
    elif s <= 45.0:
        t = (s - 10.9728) / (45.0 - 10.9728)
        return 1.700 + (H_STORY - 1.700) * t
    else:
        return H_STORY


def deck_z(side, k, v):
    """Exact deck top surface elevation at (side in {'W','E'}, loop k=0..6, longitudinal coord v)."""
    s = v if side == "W" else -v
    return Z_TURN0 + k * H_STORY + ramp_dz(s)


# ==============================================================================
# 2. CLEAN WATERTIGHT BMESH BUILDER (OUTWARD NORMALS, BOX UVs, ZERO DEGENERATES)
# ==============================================================================
class GeoBuilder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _add_face(self, verts, mat_idx, uv_coords=None, uv_scale=0.35):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat_idx
        f.smooth = False
        if uv_coords is not None:
            for loop, uv in zip(f.loops, uv_coords):
                loop[self.uv_layer].uv = uv
        else:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                if az >= ax and az >= ay:
                    loop[self.uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
                elif ax >= ay:
                    loop[self.uv_layer].uv = (co.y * uv_scale, co.z * uv_scale)
                else:
                    loop[self.uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_idx, uv_scale=0.35):
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
        if z0 > z1:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)

    def add_sloped_v_box(self, u0, u1, v0, v1, zb0, zb1, zt0, zt1, mat_idx, uv_scale=0.35):
        """Closed 8-vert hexahedron sloped along V (v0 -> v1)."""
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
            zb0, zb1 = zb1, zb0
            zt0, zt1 = zt1, zt0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (zt0 - zb0) < 1e-4 or (zt1 - zb1) < 1e-4:
            return
        pts = [
            uvz(u0, v0, zb0), uvz(u1, v0, zb0), uvz(u1, v1, zb1), uvz(u0, v1, zb1),
            uvz(u0, v0, zt0), uvz(u1, v0, zt0), uvz(u1, v1, zt1), uvz(u0, v1, zt1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)

    def add_sloped_u_box(self, u0, u1, v0, v1, zb0, zb1, zt0, zt1, mat_idx, uv_scale=0.35):
        """Closed 8-vert hexahedron sloped along U (u0 -> u1), e.g. T2 raked 35 deg header."""
        if u0 > u1:
            u0, u1 = u1, u0
            zb0, zb1 = zb1, zb0
            zt0, zt1 = zt1, zt0
        if v0 > v1:
            v0, v1 = v1, v0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (zt0 - zb0) < 1e-4 or (zt1 - zb1) < 1e-4:
            return
        pts = [
            uvz(u0, v0, zb0), uvz(u1, v0, zb1), uvz(u1, v1, zb1), uvz(u0, v1, zb0),
            uvz(u0, v0, zt0), uvz(u1, v0, zt1), uvz(u1, v1, zt1), uvz(u0, v1, zt0),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)

    def add_angled_strip_on_deck(self, uc, vc, length, width, yaw_rad, z_fn, mat_idx, thick=0.014):
        """Crisp painted stripe lying cleanly ON TOP of sloped deck surface z_fn(v) (0 SAT, 0 floating!)."""
        hl, hw = length * 0.5, width * 0.5
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        corners = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
        vb, vt = [], []
        for lx, ly in corners:
            u = uc + lx * cy - ly * sy
            v = vc + lx * sy + ly * cy
            zb = z_fn(v)
            vb.append(self.bm.verts.new(uvz(u, v, zb)))
            vt.append(self.bm.verts.new(uvz(u, v, zb + thick)))
        self._add_face([vb[0], vb[3], vb[2], vb[1]], mat_idx)
        self._add_face([vt[0], vt[1], vt[2], vt[3]], mat_idx)
        for i in range(4):
            j = (i + 1) % 4
            self._add_face([vb[i], vb[j], vt[j], vt[i]], mat_idx)

    def add_arrow_on_deck(self, uc, vc, dir_sign, z_fn, mat_idx, thick=0.014):
        """Single watertight non-overlapping 7-vertex directional floor arrow prism (1 component -> 0 same_mat SAT!)."""
        # Local arrow pointing along +V (scaled by dir_sign = +1 North or -1 South):
        # 2D CCW convex decomposition? Better: 2 non-overlapping quads (shaft + triangle head) sharing exact edge -> 1 connected manifold!
        s = dir_sign
        # Shaft: u in [-0.11, +0.11], v in [-1.00*s, +0.35*s]
        # Head triangle: (-0.42, +0.35*s), (+0.42, +0.35*s), (0.0, +1.15*s)
        # Single 7-vert polygon in CCW order:
        pts_2d = [
            (-0.11, -1.00 * s), (+0.11, -1.00 * s),
            (+0.11, +0.35 * s), (+0.42, +0.35 * s),
            (0.00, +1.15 * s),
            (-0.42, +0.35 * s), (-0.11, +0.35 * s),
        ]
        if s < 0:
            pts_2d = list(reversed(pts_2d))
        vb, vt = [], []
        for lu, lv in pts_2d:
            u, v = uc + lu, vc + lv
            zb = z_fn(v)
            vb.append(self.bm.verts.new(uvz(u, v, zb)))
            vt.append(self.bm.verts.new(uvz(u, v, zb + thick)))
        # Split top/bottom into 2 convex faces (shaft quad + head tri) sharing vertices -> 100% convex & 1 component!
        # Wait: indices in pts_2d depend on s; let's build cleanly without reversing:
        bm_s = [(-0.11, -1.00 * s), (+0.11, -1.00 * s), (+0.11, +0.35 * s), (-0.11, +0.35 * s)]
        bm_h = [(-0.42, +0.35 * s), (+0.42, +0.35 * s), (0.00, +1.15 * s)]
        # Clear unused verts above and emit clean 7-vert connected manifold:
        for v in vb + vt:
            self.bm.verts.remove(v)
        # 7 unique shared bottom verts + 7 unique shared top verts:
        p7 = [
            (-0.11, -1.00 * s),  # 0: shaft BL
            (+0.11, -1.00 * s),  # 1: shaft BR
            (+0.11, +0.35 * s),  # 2: neck R
            (+0.42, +0.35 * s),  # 3: wing R
            (0.00, +1.15 * s),   # 4: tip
            (-0.42, +0.35 * s),  # 5: wing L
            (-0.11, +0.35 * s),  # 6: neck L
        ]
        vb = [self.bm.verts.new(uvz(uc + lu, vc + lv, z_fn(vc + lv))) for lu, lv in p7]
        vt = [self.bm.verts.new(uvz(uc + lu, vc + lv, z_fn(vc + lv) + thick)) for lu, lv in p7]
        # Top faces (CCW when looking from +Z; swap if s < 0!)
        t_faces = [(0, 1, 2, 6), (6, 2, 4), (2, 3, 4), (5, 6, 4)]
        for tf in t_faces:
            if s > 0:
                self._add_face([vt[i] for i in tf], mat_idx)
                self._add_face([vb[i] for i in reversed(tf)], mat_idx)
            else:
                self._add_face([vt[i] for i in reversed(tf)], mat_idx)
                self._add_face([vb[i] for i in tf], mat_idx)
        # 7 outer perimeter side walls
        for i in range(7):
            j = (i + 1) % 7
            if s > 0:
                self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx)
            else:
                self._add_face((vb[j], vb[i], vt[i], vt[j]), mat_idx)

    def add_monolithic_stair_flight(self, w0, w1, r0, r1, z0, z1, n_steps, mat_idx, run_axis="v", soffit_t=0.18):
        """Single watertight monolithic concrete stair flight prism with a razor-smooth sloped underside
        (1 connected component -> 0 step-block soffit seams, 0 step-to-waist SAT, 0 floating, z >= 0.00!)."""
        dr = (r1 - r0) / n_steps
        dz = (z1 - z0) / n_steps
        flip = (r1 < r0)

        def mk_v(w, r, z):
            return self.bm.verts.new(uvz(w, r, z) if run_axis == "v" else uvz(r, w, z))

        b0, b1 = [], []
        for s in range(n_steps + 1):
            rr = r0 + s * dr
            zb = max(0.0, z0 + s * dz - soffit_t)
            b0.append(mk_v(w0, rr, zb))
            b1.append(mk_v(w1, rr, zb))
        lo0, lo1, hi0, hi1 = [], [], [], []
        for s in range(n_steps):
            rr = r0 + s * dr
            lo0.append(mk_v(w0, rr, z0 + s * dz))
            lo1.append(mk_v(w1, rr, z0 + s * dz))
            hi0.append(mk_v(w0, rr, z0 + (s + 1) * dz))
            hi1.append(mk_v(w1, rr, z0 + (s + 1) * dz))
        top_end0 = mk_v(w0, r1, z1)
        top_end1 = mk_v(w1, r1, z1)

        def emit_quad(v0, v1, v2, v3, rev=False):
            verts = (v3, v2, v1, v0) if rev else (v0, v1, v2, v3)
            self._add_face(verts, mat_idx)

        def emit_tri(v0, v1, v2, rev=False):
            verts = (v2, v1, v0) if rev else (v0, v1, v2)
            self._add_face(verts, mat_idx)

        # Exact right-handed outward winding for both run_axis=="v" and run_axis=="u" & both directions!
        rev_all = (not flip) if run_axis == "v" else flip

        # 1. Start vertical face at r0 (b0[0]..lo0[0]) & End vertical face at r1 (b0[n]..top_end0)
        emit_quad(b0[0], lo0[0], lo1[0], b1[0], rev=rev_all)
        emit_quad(b0[n_steps], b1[n_steps], top_end1, top_end0, rev=rev_all)

        # 2. Smooth sloped soffit (one continuous flat quad from b0[0]..b0[n_steps] -> ZERO underside step seams!)
        # Connect slice-by-slice along shared b[s] vertices (all coplanar on exact same sloped plane -> 100% smooth!)
        for s in range(n_steps):
            emit_quad(b0[s], b1[s], b1[s + 1], b0[s + 1], rev=rev_all)
            # Riser vertical face (lo[s] -> hi[s])
            emit_quad(lo0[s], hi0[s], hi1[s], lo1[s], rev=rev_all)
            # Tread horizontal face (hi[s] -> next lo[s+1] or top_end)
            nxt0 = lo0[s + 1] if s < n_steps - 1 else top_end0
            nxt1 = lo1[s + 1] if s < n_steps - 1 else top_end1
            emit_quad(hi0[s], nxt0, nxt1, hi1[s], rev=rev_all)
            # Side cheek faces (w0 side & w1 side) cleanly decomposed into 1 quad + 1 triangle per step!
            # w0 cheek (outward normal -w): (b0[s], b0[s+1], nxt0, lo0[s]) + tri (lo0[s], nxt0, hi0[s])
            emit_quad(b0[s], b0[s + 1], nxt0, lo0[s], rev=rev_all)
            emit_tri(lo0[s], nxt0, hi0[s], rev=rev_all)
            # w1 cheek (outward normal +w): opposite order
            emit_quad(b1[s], lo1[s], nxt1, b1[s + 1], rev=rev_all)
            emit_tri(lo1[s], hi1[s], nxt1, rev=rev_all)

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, r_top, segs, mat_idx):
        if z1 - z0 < 1e-4:
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uvz(cu + r_bot * ca, cv + r_bot * sa, z0)))
            vt.append(self.bm.verts.new(uvz(cu + r_top * ca, cv + r_top * sa, z1)))
        self._add_face(list(reversed(vb)), mat_idx)
        self._add_face(vt, mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_sign_panel(self, axis, c_mount, a0, a1, z0, z1, normal_sign, art_mat, back_mat,
                       depth=0.025, uv_rect=(0.0, 0.0, 1.0, 1.0), double_sided=False):
        """Watertight 6-face sign panel with GUARANTEED right-reading (non-mirrored) UVs."""
        if a0 > a1:
            a0, a1 = a1, a0
        if z0 > z1:
            z0, z1 = z1, z0
        u0r, v0r, u1r, v1r = uv_rect
        if axis == "v":
            # Normal = normal_sign * +V; viewer looking against normal has right = -normal_sign * +U
            c_back = c_mount
            c_front = c_mount + normal_sign * depth
            ua_l, ua_r = (a1, a0) if normal_sign > 0 else (a0, a1)
            p_bl = uvz(ua_l, c_front, z0)
            p_br = uvz(ua_r, c_front, z0)
            p_tr = uvz(ua_r, c_front, z1)
            p_tl = uvz(ua_l, c_front, z1)
            q_bl = uvz(ua_l, c_back, z0)
            q_br = uvz(ua_r, c_back, z0)
            q_tr = uvz(ua_r, c_back, z1)
            q_tl = uvz(ua_l, c_back, z1)
        else:
            # axis == "u": Normal = normal_sign * +U; viewer looking against normal has right = normal_sign * +V
            c_back = c_mount
            c_front = c_mount + normal_sign * depth
            va_l, va_r = (a0, a1) if normal_sign > 0 else (a1, a0)
            p_bl = uvz(c_front, va_l, z0)
            p_br = uvz(c_front, va_r, z0)
            p_tr = uvz(c_front, va_r, z1)
            p_tl = uvz(c_front, va_l, z1)
            q_bl = uvz(c_back, va_l, z0)
            q_br = uvz(c_back, va_r, z0)
            q_tr = uvz(c_back, va_r, z1)
            q_tl = uvz(c_back, va_l, z1)
        vp = [self.bm.verts.new(p) for p in (p_bl, p_br, p_tr, p_tl)]
        vq = [self.bm.verts.new(q) for q in (q_bl, q_br, q_tr, q_tl)]
        # Front face (outward CCW = bl, br, tr, tl)
        self._add_face((vp[0], vp[1], vp[2], vp[3]), art_mat,
                       uv_coords=[(u0r, v0r), (u1r, v0r), (u1r, v1r), (u0r, v1r)])
        # Back face (outward CCW = q_br, q_bl, q_tl, q_tr)
        if double_sided:
            self._add_face((vq[1], vq[0], vq[3], vq[2]), art_mat,
                           uv_coords=[(u0r, v0r), (u1r, v0r), (u1r, v1r), (u0r, v1r)])
        else:
            self._add_face((vq[1], vq[0], vq[3], vq[2]), back_mat)
        # 4 side edges
        for i in range(4):
            j = (i + 1) % 4
            self._add_face((vq[i], vq[j], vp[j], vp[i]), back_mat)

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
# 3. MULTI-NODE PROCEDURAL & PACKED-RGBA PBR MATERIALS (0 FLAT, 0 TEX_WAVE)
# ==============================================================================
def build_materials():
    mats = []
    M = {}

    def add_pbr(name, col_a, col_b, rough=0.78, metallic=0.0, scale=6.0, bump_str=0.08,
                bump_dist=0.015, transmission=0.0, ior=1.48, emission=None, em_str=0.0,
                rough_var=0.06, detail=5.0, direct_rough=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = detail
        noise.inputs["Roughness"].default_value = 0.58
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.22
        ramp.color_ramp.elements[0].color = (*col_a, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if not direct_rough:
            map_r = nt.nodes.new("ShaderNodeMapRange")
            map_r.inputs["To Min"].default_value = max(0.02, rough - rough_var)
            map_r.inputs["To Max"].default_value = min(0.98, rough + rough_var)
            nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
            nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["IOR"].default_value = ior
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        if emission is not None and em_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_str
        if bump_str > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str
            bump.inputs["Distance"].default_value = bump_dist
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        idx = len(mats)
        mats.append(m)
        M[name] = idx
        return idx

    def add_img_mat(name, fname, rough=0.35, metallic=0.05, em_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tex = nt.nodes.new("ShaderNodeTexImage")
        img_path = os.path.join(TEX_DIR, fname)
        img = bpy.data.images.load(img_path, check_existing=True)
        img.pack()
        portable_rel = f"//textures/{fname}"
        img.filepath = portable_rel
        for pf in img.packed_files:
            pf.filepath = portable_rel
        tex.image = img
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if em_str > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = em_str
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        idx = len(mats)
        mats.append(m)
        M[name] = idx
        return idx

    # Primary architectural concrete palette calibrated to S01/S02 daylight & S06/S07 roof photos
    # Warm sand-buff architectural precast (columns, 1.35m spandrels, T1/T2/T3 piers & penthouse)
    add_pbr("Mat_Precast_WarmBuff", (0.40, 0.34, 0.26), (0.49, 0.42, 0.33),
            rough=0.78, scale=2.2, bump_str=0.05, bump_dist=0.008, rough_var=0.04)
    # Slightly darker recessed spandrel variant for subtle architectural relief
    add_pbr("Mat_Precast_Spandrel", (0.37, 0.31, 0.24), (0.45, 0.38, 0.30),
            rough=0.80, scale=2.6, bump_str=0.05, bump_dist=0.008, rough_var=0.04)
    # Pale cream-grey coping blocks & ramp wall caps (S06/S07)
    add_pbr("Mat_Precast_Coping", (0.54, 0.50, 0.43), (0.62, 0.58, 0.51),
            rough=0.74, scale=3.5, bump_str=0.04, bump_dist=0.006, rough_var=0.04)
    # Bare weathered light-grey broom-finished deck concrete (F02 brightened to match S08 & Deck 8!)
    add_pbr("Mat_Deck_Concrete", (0.35, 0.36, 0.35), (0.44, 0.45, 0.44),
            rough=0.86, scale=1.4, bump_str=0.06, bump_dist=0.008, rough_var=0.05)
    # Interior precast double-tee soffit & girder concrete (F02 brightened to match S08!)
    add_pbr("Mat_Soffit_Concrete", (0.36, 0.35, 0.33), (0.44, 0.43, 0.41),
            rough=0.84, scale=2.5, bump_str=0.05, bump_dist=0.007, rough_var=0.04)
    # Dark smoked-bronze reflective tower curtainwall glass (S01-S05; direct low roughness 0.05!)
    add_pbr("Mat_Glass_SmokedBronze", (0.045, 0.034, 0.025), (0.062, 0.048, 0.036),
            rough=0.05, metallic=0.0, scale=12.0, bump_str=0.0, transmission=0.50, ior=1.52, direct_rough=True)
    # Crystal-clear architectural lobby & booth glazing (F04: true Roughness=0.04, dark-tinted clear glass, 0 frost!)
    add_pbr("Mat_Glass_ClearLobby", (0.18, 0.21, 0.22), (0.24, 0.27, 0.28),
            rough=0.04, metallic=0.0, scale=10.0, bump_str=0.0, transmission=0.88, ior=1.50, direct_rough=True)
    # Turned brushed brass (F01 fire standpipe hose valves, gauge bezels, hardware)
    add_pbr("Mat_Metal_Brass", (0.64, 0.47, 0.16), (0.76, 0.58, 0.22),
            rough=0.28, metallic=0.90, scale=14.0, bump_str=0.02, bump_dist=0.002, rough_var=0.04)
    # Dark-bronze anodized aluminum mullions, flashing, stair railings, rooftop light poles
    add_pbr("Mat_Metal_DarkBronze", (0.028, 0.023, 0.020), (0.042, 0.036, 0.031),
            rough=0.34, metallic=0.78, scale=14.0, bump_str=0.02, bump_dist=0.003, rough_var=0.04)
    # Sleek brushed stainless steel (elevator doors, call stations, LED luminaire housings)
    add_pbr("Mat_Metal_Stainless", (0.60, 0.61, 0.63), (0.67, 0.68, 0.70),
            rough=0.22, metallic=0.92, scale=4.5, bump_str=0.008, bump_dist=0.002, rough_var=0.02)
    # Painted white metal (curved Grant St pipe guardrails, roof bollards, South exit booth)
    add_pbr("Mat_Metal_White", (0.78, 0.78, 0.76), (0.86, 0.86, 0.84),
            rough=0.36, metallic=0.15, scale=10.0, bump_str=0.02, bump_dist=0.003, rough_var=0.04)
    # Clean interior painted gypsum/concrete lobby walls
    add_pbr("Mat_Int_LobbyWall", (0.76, 0.75, 0.71), (0.82, 0.81, 0.77),
            rough=0.72, scale=4.0, bump_str=0.03, bump_dist=0.004, rough_var=0.03)
    # Polished light-terrazzo elevator lobby floor
    add_pbr("Mat_Int_LobbyFloor", (0.52, 0.50, 0.46), (0.60, 0.58, 0.54),
            rough=0.32, scale=18.0, bump_str=0.02, bump_dist=0.003, rough_var=0.04)
    # Safety yellow (portal bollards, column lower bumper guards, clearance bar framing)
    add_pbr("Mat_Safety_Yellow", (0.72, 0.46, 0.02), (0.84, 0.56, 0.04),
            rough=0.38, metallic=0.08, scale=10.0, bump_str=0.03, bump_dist=0.003, rough_var=0.04)
    # Fire protection red (gate arm stripes, fire standpipes, extinguisher cabinets)
    add_pbr("Mat_Safety_Red", (0.48, 0.035, 0.030), (0.58, 0.050, 0.042),
            rough=0.32, metallic=0.12, scale=10.0, bump_str=0.02, bump_dist=0.003, rough_var=0.04)
    # ADA accessible stall blue
    add_pbr("Mat_Paint_ADABlue", (0.04, 0.16, 0.48), (0.06, 0.22, 0.58),
            rough=0.65, scale=8.0, bump_str=0.03, bump_dist=0.004, rough_var=0.04)
    # Crisp white traffic stall stripe & directional arrow paint
    add_pbr("Mat_Paint_WhiteLine", (0.80, 0.80, 0.77), (0.88, 0.88, 0.85),
            rough=0.68, scale=8.0, bump_str=0.03, bump_dist=0.004, rough_var=0.04)
    # Black elastomeric deck expansion joint & kiosk dark trim
    add_pbr("Mat_Dark_Elastomer", (0.025, 0.026, 0.028), (0.045, 0.046, 0.048),
            rough=0.78, scale=12.0, bump_str=0.04, bump_dist=0.005, rough_var=0.05)
    # Concrete wheel stops (light precast)
    add_pbr("Mat_WheelStop", (0.54, 0.53, 0.50), (0.64, 0.63, 0.60),
            rough=0.84, scale=8.0, bump_str=0.05, bump_dist=0.006, rough_var=0.04)
    # Emissive garage linear LED & stairwell warm-amber luminaires (F02 brighter ceiling fixtures!)
    add_pbr("Mat_Light_DeckLED", (0.98, 0.95, 0.88), (1.0, 0.98, 0.92),
            rough=0.22, scale=8.0, bump_str=0.0, emission=(1.0, 0.94, 0.82), em_str=9.0, rough_var=0.02)
    add_pbr("Mat_Light_StairWarm", (1.0, 0.84, 0.55), (1.0, 0.88, 0.64),
            rough=0.25, scale=8.0, bump_str=0.0, emission=(1.0, 0.72, 0.34), em_str=12.0, rough_var=0.02)
    add_pbr("Mat_Light_PoleLED", (0.96, 0.95, 0.90), (1.0, 0.98, 0.94),
            rough=0.22, scale=8.0, bump_str=0.0, emission=(1.0, 0.94, 0.82), em_str=3.5, rough_var=0.02)
    add_pbr("Mat_Light_KioskScreen", (0.45, 0.76, 0.95), (0.58, 0.84, 0.98),
            rough=0.18, scale=8.0, bump_str=0.0, emission=(0.45, 0.78, 0.98), em_str=2.2, rough_var=0.02)

    # 7 Packed 2x-supersampled TrueType RGBA signage & fixture materials (0 external/host paths!)
    add_img_mat("Mat_Sign_Clearance", "pgw_clearance_bar.png", rough=0.35, metallic=0.08, em_str=0.15)
    add_img_mat("Mat_Sign_Portal", "pgw_portal_enter_exit.png", rough=0.32, metallic=0.08, em_str=0.22)
    add_img_mat("Mat_Sign_Wayfinding", "pgw_wayfinding_sign.png", rough=0.30, metallic=0.05, em_str=0.65)
    add_img_mat("Mat_Sign_Levels", "pgw_level_plaques.png", rough=0.35, metallic=0.05, em_str=0.12)
    add_img_mat("Mat_Sign_ElevDir", "pgw_elevator_directory.png", rough=0.30, metallic=0.10, em_str=0.15)
    add_img_mat("Mat_Sign_ADAKiosk", "pgw_ada_and_kiosk.png", rough=0.36, metallic=0.06, em_str=0.28)
    add_img_mat("Mat_Sign_ElevFix", "pgw_elevator_fixtures.png", rough=0.26, metallic=0.35, em_str=0.55)

    return mats, M


# ==============================================================================
# 4. BUILD MAIN GARAGE STRUCTURE, SPLIT-SLOPED DOUBLE-HELIX DECKS & DOUBLE-TEES
# ==============================================================================
def build_pgw():
    # Clean fresh scene adhering strictly to manifest contract
    scene = bpy.context.scene
    scene.name = f"Building_{ASSET_ID}"
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)
    for ma in list(bpy.data.materials):
        bpy.data.materials.remove(ma)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im)
    for lt in list(bpy.data.lights):
        bpy.data.lights.remove(lt)

    asset_col = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(asset_col)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    asset_col.objects.link(root)

    mats, M = build_materials()

    # Semantic GeoBuilders (cleanly separated so SAT/rendering/inspection are crystal clear)
    gb_struct = GeoBuilder()   # Exterior columns, central spine columns, inverted-T girders, double-tee ribs
    gb_spand = GeoBuilder()    # Recessed 1.35 m precast spandrels, ground walls, roof parapet coping
    gb_decks = GeoBuilder()    # Ground slab + 7 continuous split-sloped double-helix decks & ramp divider walls
    gb_towers = GeoBuilder()   # T1 (Mid-W), T2 (NW Core +27.83m), T3 (SW Stair) precast shells & lobbies
    gb_glaze = GeoBuilder()    # Smoked-bronze tower curtainwalls, dark-bronze mullions & lobby doors
    gb_stairs = GeoBuilder()   # Full-height walkable switchback concrete stairs & steel handrails inside T1/T2/T3
    gb_stripe = GeoBuilder()   # 65-deg white stall striping, ADA blue stalls, directional arrows, wheel stops, exp joints
    gb_portals = GeoBuilder()  # Entry/exit gates, kiosks, yellow bollards, white guardrails, SE exit booth, signage
    gb_fix = GeoBuilder()      # Ceiling LED strips, 8 rooftop light poles, roof bollards, fire standpipes/extinguishers

    m_col = M["Mat_Precast_WarmBuff"]
    m_sp = M["Mat_Precast_Spandrel"]
    m_cop = M["Mat_Precast_Coping"]
    m_deck = M["Mat_Deck_Concrete"]
    m_sof = M["Mat_Soffit_Concrete"]
    m_glass = M["Mat_Glass_SmokedBronze"]
    m_gclr = M["Mat_Glass_ClearLobby"]
    m_brz = M["Mat_Metal_DarkBronze"]
    m_brs = M["Mat_Metal_Brass"]
    m_stl = M["Mat_Metal_Stainless"]
    m_wht = M["Mat_Metal_White"]
    m_lwal = M["Mat_Int_LobbyWall"]
    m_lflr = M["Mat_Int_LobbyFloor"]
    m_yel = M["Mat_Safety_Yellow"]
    m_red = M["Mat_Safety_Red"]
    m_ada = M["Mat_Paint_ADABlue"]
    m_line = M["Mat_Paint_WhiteLine"]
    m_exp = M["Mat_Dark_Elastomer"]
    m_ws = M["Mat_WheelStop"]
    m_led = M["Mat_Light_DeckLED"]
    m_swrm = M["Mat_Light_StairWarm"]
    m_pled = M["Mat_Light_PoleLED"]
    m_scr = M["Mat_Light_KioskScreen"]

    # --------------------------------------------------------------------------
    # A. GROUND FLOOR SLAB (Z = 0.00..0.18 m, 100% grounded!) & SMOOTH PORTAL APRON RAMPS
    # --------------------------------------------------------------------------
    U_IN0, U_IN1 = U0 + SPANDREL_T, U1 - SPANDREL_T   # -17.24 .. +17.24
    V_IN0, V_IN1 = V0 + SPANDREL_T, V1 - SPANDREL_T   # -57.32 .. +57.32
    # Main ground floor slab cleanly split around the 2 smooth k=0 turnaround entry ramps (2 mm inset -> 0 float32 SAT!)
    U_G0, U_G1 = U_IN0 + 0.002, U_IN1 - 0.002
    V_G0, V_G1 = V_IN0 + 0.002, V_IN1 - 0.002
    gb_decks.add_box(U_G0, -SPINE_HW, V_G0, -55.00, 0.00, Z_GROUND, m_deck)         # West S portal entry flat
    gb_decks.add_box(U_G0, -SPINE_HW, -45.00, V_G1, 0.00, Z_GROUND, m_deck)         # West main ground floor
    gb_decks.add_box(-SPINE_HW, +SPINE_HW, V_G0, V_G1, 0.00, Z_GROUND, m_deck)      # Central spine strip
    gb_decks.add_box(+SPINE_HW, U_G1, V_G0, +45.00, 0.00, Z_GROUND, m_deck)         # East main ground floor
    gb_decks.add_box(+SPINE_HW, U_G1, +55.00, V_G1, 0.00, Z_GROUND, m_deck)         # East N turnaround flat
    # Smooth monolithic concrete drive ramps connecting Level 1 (0.18 m) -> Deck 2 (0.912 m) with ZERO ledge!
    gb_decks.add_sloped_v_box(U_G0, -SPINE_HW, -55.00, -45.00, 0.00, 0.00, Z_GROUND, Z_TURN0, m_deck)
    gb_decks.add_sloped_v_box(+SPINE_HW, U_G1, +45.00, +55.00, 0.00, 0.00, Z_TURN0, Z_GROUND, m_deck)
    # Threshold aprons + gentle 0.55 m street bevel lips strictly outside V0/U0 (0 SAT w/ main slab & spandrels!)
    gb_decks.add_box(-11.30, -4.50, V0 - 1.10, V0, 0.00, Z_GROUND, m_deck)
    gb_decks.add_box(-11.30, -4.50, V0, V_IN0, 0.00, Z_GROUND, m_deck)
    gb_decks.add_sloped_v_box(-11.30, -4.50, V0 - 1.65, V0 - 1.10, 0.00, 0.00, 0.02, Z_GROUND, m_deck)
    gb_decks.add_box(+6.30, +15.00, V0 - 1.10, V0, 0.00, Z_GROUND, m_deck)
    gb_decks.add_box(+6.30, +15.00, V0, V_IN0, 0.00, Z_GROUND, m_deck)
    gb_decks.add_sloped_v_box(+6.30, +15.00, V0 - 1.65, V0 - 1.10, 0.00, 0.00, 0.02, Z_GROUND, m_deck)
    gb_decks.add_box(U0 - 1.00, U0, G_VS[1] + COL_HW, G_VS[0] - COL_HW, 0.00, Z_GROUND, m_deck)
    gb_decks.add_box(U0, U_IN0, G_VS[1] + COL_HW, G_VS[0] - COL_HW, 0.00, Z_GROUND, m_deck)
    gb_decks.add_sloped_u_box(U0 - 1.55, U0 - 1.00, G_VS[1] + COL_HW, G_VS[0] - COL_HW, 0.00, 0.00, 0.02, Z_GROUND, m_deck)
    gb_decks.add_box(U0 - 1.00, U0, G_VS[8] + COL_HW, G_VS[7] - COL_HW, 0.00, Z_GROUND, m_deck)
    gb_decks.add_box(U0, U_IN0, G_VS[8] + COL_HW, G_VS[7] - COL_HW, 0.00, Z_GROUND, m_deck)
    gb_decks.add_sloped_u_box(U0 - 1.55, U0 - 1.00, G_VS[8] + COL_HW, G_VS[7] - COL_HW, 0.00, 0.00, 0.02, Z_GROUND, m_deck)

    # --------------------------------------------------------------------------
    # B. EXTERIOR PROUD COLUMNS (14 West + 14 East + 2 Spine N/S) & CENTRAL SPINE COLUMNS
    # --------------------------------------------------------------------------
    # Compute exact top elevation of every exterior column (0.20 m proud above highest adjacent roof parapet!)
    def ext_col_top(side, idx):
        gv = G_VS[idx]
        # Adjacent bays north (idx-1) and south (idx)
        z_max = 0.0
        for b_idx in (idx - 1, idx):
            if 0 <= b_idx < 13:
                if side == "W":
                    top_k = 5 if b_idx <= 4 else 6
                else:
                    top_k = 6 if b_idx <= 7 else 5
                # Parapet top at gv for loop top_k
                z_par = deck_z(side, top_k, gv) + 1.08
                z_max = max(z_max, z_par)
        return z_max + 0.22  # Crisp proud column cap rhythm (S01-S04)

    for idx, gv in enumerate(G_VS):
        # West proud column: u in [U0 - COL_PROUD, U0 + SPANDREL_T] -> projects 0.20 m proud!
        # Inner depth stays cleanly at U0 + SPANDREL_T so slabs/double-tees meet flush at U_IN0 with 0 SAT!
        zw = ext_col_top("W", idx)
        gb_struct.add_box(U0 - COL_PROUD, U_IN0, gv - COL_HW, gv + COL_HW, 0.00, zw, m_col)
        gb_struct.add_box(U0 - COL_PROUD - 0.01, U_IN0, gv - COL_HW - 0.01, gv + COL_HW + 0.01, zw, zw + 0.05, m_cop)
        # East proud column: u in [U_IN1, U1 + COL_PROUD]
        ze = ext_col_top("E", idx)
        gb_struct.add_box(U_IN1, U1 + COL_PROUD, gv - COL_HW, gv + COL_HW, 0.00, ze, m_col)
        gb_struct.add_box(U_IN1, U1 + COL_PROUD + 0.01, gv - COL_HW - 0.01, gv + COL_HW + 0.01, ze, ze + 0.05, m_cop)

    # North & South central spine proud exterior columns (u in [-0.35, +0.35])
    z_end_col = Z_TURN0 + 6 * H_STORY + 1.08 + 0.22  # 20.50 m
    gb_struct.add_box(-0.35, +0.35, V_IN1, V1 + COL_PROUD, 0.00, z_end_col, m_col)
    gb_struct.add_box(-0.36, +0.36, V_IN1, V1 + COL_PROUD + 0.01, z_end_col, z_end_col + 0.05, m_cop)
    gb_struct.add_box(-0.35, +0.35, V0 - COL_PROUD, V_IN0, 0.00, z_end_col, m_col)
    gb_struct.add_box(-0.36, +0.36, V0 - COL_PROUD - 0.01, V_IN0, z_end_col, z_end_col + 0.05, m_cop)

    # Central interior spine columns (G02..G13, u in [-SPINE_HW, +SPINE_HW], v in [gv-0.30, gv+0.30])
    # Grounded cleanly on top of Z_GROUND (0.18 m) up to top deck spine elevation (0 SAT with ground slab!)
    for idx in range(1, 13):
        gv = G_VS[idx]
        z_top_w = deck_z("W", 5 if gv > V_STEP_N + 0.1 else 6, gv)
        z_top_e = deck_z("E", 6 if gv > V_STEP_S - 0.1 else 5, gv)
        z_col_top = max(z_top_w, z_top_e)
        gb_struct.add_box(-SPINE_HW, +SPINE_HW, gv - 0.30, gv + 0.30, Z_GROUND, z_col_top, m_col)
        # Safety-yellow bumper guard bands on W & E faces at every level (0.012 m thin skin outside column!)
        for k_lvl in range(7):
            for side, su in [("W", -1), ("E", +1)]:
                if side == "W" and gv > V_STEP_N + 0.1 and k_lvl == 6:
                    continue
                if side == "E" and gv < V_STEP_S - 0.1 and k_lvl == 6:
                    continue
                zd = deck_z(side, k_lvl, gv)
                if zd < Z_GROUND + 0.05 or zd + 1.15 > z_col_top - 0.05:
                    continue
                u_a = -SPINE_HW - 0.014 if su < 0 else SPINE_HW
                u_b = -SPINE_HW if su < 0 else SPINE_HW + 0.014
                gb_portals.add_box(u_a, u_b, gv - 0.29, gv + 0.29, zd + 0.02, zd + 1.15, m_yel)
                # Color-coded Level designation plaque above yellow bumper on every second column!
                if idx in (2, 4, 6, 7, 9, 11):
                    lvl_idx = min(7, k_lvl + 1)  # 1..7 (Level 2..8)
                    gx, gy = lvl_idx % 4, 1 - (lvl_idx // 4)  # PIL top-down -> Blender bottom-up V!
                    uv_r = (gx * 0.25 + 0.01, gy * 0.50 + 0.01, (gx + 1) * 0.25 - 0.01, (gy + 1) * 0.50 - 0.01)
                    c_mnt = -SPINE_HW if su < 0 else SPINE_HW
                    gb_portals.add_sign_panel("u", c_mnt, gv - 0.24, gv + 0.24,
                                              zd + 1.38, zd + 1.98, su,
                                              M["Mat_Sign_Levels"], m_brz, depth=0.018, uv_rect=uv_r)

    # --------------------------------------------------------------------------
    # C. CONTINUOUS SPLIT-SLOPED DOUBLE-HELIX DECK SLABS & DOUBLE-TEE RIBS (Decks 2..8)
    # --------------------------------------------------------------------------
    # Longitudinal segments along V matching all slope breakpoints & column steps cleanly:
    # Breakpoints sorted South -> North:
    V_BREAKS = [V_IN0, V_TURN_S, V_STEP_S, V_CROWN_S, V_CROWN_N, V_STEP_N, V_TURN_N, V_IN1]

    def emit_deck_segment(side, k, va, vb, is_top_deck=False):
        """Emit one watertight sloped slab segment + double-tee ceiling ribs + linear LED strips + striping."""
        u_a = U_IN0 if side == "W" else SPINE_HW
        u_b = -SPINE_HW if side == "W" else U_IN1
        za = deck_z(side, k, va)
        zb = deck_z(side, k, vb)
        # Skip only if below ground (never happens for k>=0 since Z_TURN0=0.912)
        if min(za, zb) - T_SLAB < Z_GROUND:
            return
        gb_decks.add_sloped_v_box(u_a, u_b, va, vb, za - T_SLAB, zb - T_SLAB, za, zb, m_deck)

        # Ribbed clear-span precast double-tee ceiling soffit stems (on suspended Decks 3..8, k >= 1!)
        if k >= 1:
            stem_w = 0.16
            stem_d = 0.40
            # Place stems every 2.44 m strictly clear of all G_VS column lines & segment boundaries
            stem_vs = []
            v_cur = math.ceil((va + 0.85) / 2.44) * 2.44
            while v_cur <= vb - 0.85:
                if all(abs(v_cur - gv) > 0.65 for gv in G_VS):
                    z0 = deck_z(side, k, v_cur - stem_w * 0.5) - T_SLAB
                    z1 = deck_z(side, k, v_cur + stem_w * 0.5) - T_SLAB
                    gb_struct.add_sloped_v_box(u_a + 0.02, u_b - 0.02,
                                               v_cur - stem_w * 0.5, v_cur + stem_w * 0.5,
                                               z0 - stem_d, z1 - stem_d, z0, z1, m_sof)
                    stem_vs.append(v_cur)
                v_cur += 2.44

            # Linear LED ceiling luminaire housings centered STRICTLY midway between every 2nd double-tee stem (F02 brighter!)
            u_mid = 0.5 * (u_a + u_b)
            for idx_st in range(0, max(0, len(stem_vs) - 1), 2):
                v_s0, v_s1 = stem_vs[idx_st], stem_vs[idx_st + 1]
                if v_s1 - v_s0 < 2.0:
                    continue
                v_lum = 0.5 * (v_s0 + v_s1)
                if all(abs(v_lum - gv) > 1.1 for gv in G_VS):
                    z_l0 = deck_z(side, k, v_lum - 0.78) - T_SLAB
                    z_l1 = deck_z(side, k, v_lum + 0.78) - T_SLAB
                    gb_fix.add_sloped_v_box(u_mid - 0.11, u_mid + 0.11, v_lum - 0.78, v_lum + 0.78,
                                            z_l0 - 0.05, z_l1 - 0.05, z_l0, z_l1, m_stl)
                    gb_fix.add_sloped_v_box(u_mid - 0.09, u_mid + 0.09, v_lum - 0.74, v_lum + 0.74,
                                            z_l0 - 0.075, z_l1 - 0.075, z_l0 - 0.05, z_l1 - 0.05, m_led)

            # Hanging overhead Purdue black-and-gold wayfinding sign (EXIT • ELEVATORS • STAIRS) near crossovers
            for v_sign in (-44.0, -5.0, +5.0, +44.0):
                if va + 1.2 <= v_sign <= vb - 1.2:
                    zs = deck_z(side, k, v_sign) - T_SLAB
                    z_s_top = zs - 0.24
                    z_s_bot = z_s_top - 0.34
                    # Twin vertical hanger rods solidly touching soffit (0 mm gap -> 0 BFS floating!)
                    for du in (-0.95, +0.95):
                        gb_portals.add_cyl_z(u_mid + du, v_sign, z_s_top, zs, 0.012, 0.012, 6, m_brz)
                    gb_portals.add_sign_panel("v", v_sign - 0.02, u_mid - 1.25, u_mid + 1.25,
                                              z_s_bot, z_s_top, +1, M["Mat_Sign_Wayfinding"], m_brz,
                                              depth=0.04, double_sided=True)

        # Crisp white 65-deg angled parking stall striping & wheel stops ON TOP of every deck!
        # Keep out of N/S turnaround arcs (|v| < 44.5) and out of central crossover gap (|v| > 4.6)
        v_st_lo = max(va + 1.8, -44.2)
        v_st_hi = min(vb - 1.8, +44.2)
        if v_st_hi > v_st_lo + 1.0:
            z_fn = lambda vv, sd=side, kk=k: deck_z(sd, kk, vv)
            yaw_out = math.radians(+25.0)
            yaw_in = math.radians(-25.0)
            v_cur = math.ceil(v_st_lo / 3.05) * 3.05
            while v_cur <= v_st_hi:
                if abs(v_cur) > 4.6 and abs(v_cur - V_STEP_N) > 1.8 and abs(v_cur - V_STEP_S) > 1.8:
                    # Outer row stripe (length 4.5 m, width 0.11 m)
                    u_out = (u_a + 2.45) if side == "W" else (u_b - 2.45)
                    gb_stripe.add_angled_strip_on_deck(u_out, v_cur, 4.50, 0.11, yaw_out, z_fn, m_line)
                    # Inner row stripe (along central ramp wall)
                    u_in = (u_b - 2.45) if side == "W" else (u_a + 2.45)
                    gb_stripe.add_angled_strip_on_deck(u_in, v_cur, 4.50, 0.11, yaw_in, z_fn, m_line)
                    # Precast concrete wheel stop cleanly MIDWAY between adjacent stall stripes (0 SAT!)
                    v_ws = v_cur + 1.525
                    if (not is_top_deck) and v_ws + 0.65 <= v_st_hi and abs(v_ws) > 4.6 and abs(v_ws - V_STEP_N) > 1.8 and abs(v_ws - V_STEP_S) > 1.8:
                        u_ws = (u_a + 0.68) if side == "W" else (u_b - 0.68)
                        z_ws0 = z_fn(v_ws - 0.55)
                        z_ws1 = z_fn(v_ws + 0.55)
                        gb_stripe.add_sloped_v_box(u_ws - 0.08, u_ws + 0.08, v_ws - 0.55, v_ws + 0.55,
                                                   z_ws0, z_ws1, z_ws0 + 0.12, z_ws1 + 0.12, m_ws)
                v_cur += 3.05

            # Painted white directional drive-lane arrows (single 7-vert connected manifold -> 0 same_mat SAT!)
            u_mid = 0.5 * (u_a + u_b)
            v_arr = math.ceil((va + 5.0) / 14.0) * 14.0
            while v_arr <= vb - 5.0:
                if abs(v_arr) > 5.0:
                    dir_s = +1.0 if side == "W" else -1.0
                    gb_stripe.add_arrow_on_deck(u_mid, v_arr, dir_s, z_fn, m_line)
                v_arr += 14.0

        # Longitudinal black elastomeric expansion joint cleanly along outer stall edge on Roof Deck 8 (S06! 0 SAT w/ arrows!)
        if is_top_deck:
            u_exp = (u_a + 5.15) if side == "W" else (u_b - 5.15)
            gb_stripe.add_sloped_v_box(u_exp - 0.09, u_exp + 0.09, va + 0.30, vb - 0.30,
                                       deck_z(side, k, va + 0.30), deck_z(side, k, vb - 0.30),
                                       deck_z(side, k, va + 0.30) + 0.012, deck_z(side, k, vb - 0.30) + 0.012, m_exp)

    # Emit all 7 continuous helix loops k = 0..6 (respecting G06/G09 roof steps & smooth Level 1 entry ramps!)
    for k in range(7):
        for i in range(len(V_BREAKS) - 1):
            va, vb = V_BREAKS[i], V_BREAKS[i + 1]
            v_mid = 0.5 * (va + vb)
            # West bay: skip k=0 South turnaround (replaced by smooth Level 1 ramp -55..-45!) and k=6 north of G06
            if not (k == 0 and v_mid < V_TURN_S) and not (k == 6 and v_mid > V_STEP_N):
                is_w_top = (k == 6) or (k == 5 and v_mid > V_STEP_N)
                emit_deck_segment("W", k, va, vb, is_top_deck=is_w_top)
            # East bay: skip k=0 North turnaround (replaced by smooth Level 1 ramp +45..+55!) and k=6 south of G09
            if not (k == 0 and v_mid > V_TURN_N) and not (k == 6 and v_mid < V_STEP_S):
                is_e_top = (k == 6) or (k == 5 and v_mid < V_STEP_S)
                emit_deck_segment("E", k, va, vb, is_top_deck=is_e_top)

    # Central spine bridge slabs at N Turnaround, S Turnaround, and Central High Crown Crossover!
    # Placed strictly BETWEEN central spine columns (v outside [gv-0.30, gv+0.30]) -> 0 SAT, 100% flush!
    for k in range(7):
        # South turnaround bridge for upper decks k=1..6 (k=0 stays flush at Level 1 Z_GROUND!)
        if k >= 1:
            z_s = Z_TURN0 + k * H_STORY
            for va_b, vb_b in [(V_IN0, G_VS[12] - 0.30), (G_VS[12] + 0.30, V_TURN_S)]:
                gb_decks.add_box(-SPINE_HW, +SPINE_HW, va_b, vb_b, z_s - T_SLAB, z_s, m_deck)
        # North turnaround bridge (for k=0..5 -> rises to z = Z_TURN0 + (k+1)*H_STORY = z_turn(k+1))
        if k <= 5:
            z_n = Z_TURN0 + (k + 1) * H_STORY
            for va_b, vb_b in [(V_TURN_N, G_VS[1] - 0.30), (G_VS[1] + 0.30, V_IN1)]:
                gb_decks.add_box(-SPINE_HW, +SPINE_HW, va_b, vb_b, z_n - T_SLAB, z_n, m_deck)
        # Central High Crown Crossover bridge (Bay 07, v in [V_CROWN_S+0.30, V_CROWN_N-0.30])
        z_c = Z_TURN0 + k * H_STORY + 1.524
        gb_decks.add_box(-SPINE_HW, +SPINE_HW, V_CROWN_S + 0.30, V_CROWN_N - 0.30, z_c - T_SLAB, z_c, m_deck)

    # Ground-floor ADA Van-Accessible Parking Zone cleanly SOUTH of Bay W01 turning throat (F03!)
    # Two marked ADA stalls at v=47.4 and v=41.8 flanking a shared 2.4 m diagonal cross-hatched loading aisle (v=44.6),
    # plus 1 ADA stall near T1 Mid-West lobby (v=7.2), with packed white ISA wheelchair stencils & upright ADA signs!
    def add_ada_stall_pair(v_north_st, v_south_st):
        u_lo_a, u_hi_a = U_IN0 + 0.45, U_IN0 + 5.15
        v_aisle = 0.5 * (v_north_st + v_south_st)
        # 2 ADA stalls (width 2.70 m each) with white border stripes + packed ISA wheelchair stencil tile on concrete
        for vs in (v_north_st, v_south_st):
            # Crisp white perimeter frame lines (0 SAT!)
            gb_stripe.add_box(u_lo_a, u_hi_a, vs - 1.38, vs - 1.26, Z_GROUND, Z_GROUND + 0.014, m_line)
            gb_stripe.add_box(u_lo_a, u_hi_a, vs + 1.26, vs + 1.38, Z_GROUND, Z_GROUND + 0.014, m_line)
            # Crisp 1.35 m x 1.35 m packed white-on-blue ISA Wheelchair Stencil (TL quadrant: u 0..0.5, v 0.5..1.0)
            p_bl = uvz(u_lo_a + 1.75, vs - 0.68, Z_GROUND + 0.014)
            p_br = uvz(u_lo_a + 3.10, vs - 0.68, Z_GROUND + 0.014)
            p_tr = uvz(u_lo_a + 3.10, vs + 0.68, Z_GROUND + 0.014)
            p_tl = uvz(u_lo_a + 1.75, vs + 0.68, Z_GROUND + 0.014)
            q_bl = uvz(u_lo_a + 1.75, vs - 0.68, Z_GROUND)
            q_br = uvz(u_lo_a + 3.10, vs - 0.68, Z_GROUND)
            q_tr = uvz(u_lo_a + 3.10, vs + 0.68, Z_GROUND)
            q_tl = uvz(u_lo_a + 1.75, vs + 0.68, Z_GROUND)
            vp = [gb_stripe.bm.verts.new(p) for p in (p_bl, p_br, p_tr, p_tl)]
            vq = [gb_stripe.bm.verts.new(p) for p in (q_bl, q_br, q_tr, q_tl)]
            gb_stripe._add_face((vp[0], vp[1], vp[2], vp[3]), M["Mat_Sign_ADAKiosk"],
                                uv_coords=[(0.01, 0.51), (0.49, 0.51), (0.49, 0.99), (0.01, 0.99)])
            gb_stripe._add_face((vq[3], vq[2], vq[1], vq[0]), m_ada)
            for ii in range(4):
                jj = (ii + 1) % 4
                gb_stripe._add_face((vq[ii], vq[jj], vp[jj], vp[ii]), m_ada)
            # Precast wheel stop + grounded upright steel ADA sign pole & RESERVED PARKING plaque (TR quadrant!)
            gb_stripe.add_box(u_lo_a + 0.16, u_lo_a + 0.34, vs - 0.72, vs + 0.72, Z_GROUND, Z_GROUND + 0.12, m_ws)
            gb_portals.add_cyl_z(u_lo_a - 0.18, vs, Z_GROUND, Z_GROUND + 2.16, 0.028, 0.028, 8, m_stl)
            gb_portals.add_sign_panel("u", u_lo_a - 0.162, vs - 0.24, vs + 0.24, Z_GROUND + 1.55, Z_GROUND + 2.12, +1,
                                      M["Mat_Sign_ADAKiosk"], m_stl, depth=0.018,
                                      uv_rect=(0.51, 0.51, 0.99, 0.99))
        # Diagonal cross-hatched van-accessible loading aisle between the two ADA stalls (0 SAT!)
        for k_h in range(-2, 3):
            u_hc = u_lo_a + 0.75 + (k_h + 2) * 0.80
            gb_stripe.add_angled_strip_on_deck(u_hc, v_aisle, 1.85, 0.11, math.radians(45.0), lambda vv: Z_GROUND, m_ada)

    add_ada_stall_pair(47.2, 42.0)
    add_ada_stall_pair(10.0, 4.8)

    # F03: Protective white steel pedestrian pipe guardrail + safety-yellow curb guarding T2 ground stair/lobby edge
    # along the North side of Bay W01 drive lane (leaving clean 1.6 m pedestrian entry opening at u in [-15.2, -13.6]!)
    gb_portals.add_box(-13.60, -8.85, V_IN1 - 0.24, V_IN1 - 0.02, Z_GROUND, Z_GROUND + 0.14, m_yel)
    for pu_g in (-13.45, -12.30, -11.15, -10.00, -8.98):
        gb_portals.add_cyl_z(pu_g, V_IN1 - 0.13, Z_GROUND + 0.14, Z_GROUND + 1.06, 0.026, 0.026, 8, m_wht)
    gb_portals.add_box(-13.48, -8.95, V_IN1 - 0.16, V_IN1 - 0.10, Z_GROUND + 1.02, Z_GROUND + 1.08, m_wht)
    gb_portals.add_box(-13.48, -8.95, V_IN1 - 0.16, V_IN1 - 0.10, Z_GROUND + 0.58, Z_GROUND + 0.64, m_wht)
    # High-visibility pedestrian zebra crosswalk stripes leading into T2 elevator lobby opening
    for cw_u in (-15.05, -14.65, -14.25, -13.85):
        gb_stripe.add_box(cw_u - 0.11, cw_u + 0.11, V_IN1 - 1.10, V_IN1 - 0.12, Z_GROUND, Z_GROUND + 0.014, m_yel)

    # --------------------------------------------------------------------------
    # D. CENTRAL RAMP DIVIDER SHEAR WALL & ROOF L-SHAPED GUARDWALLS + WHITE BOLLARDS (S06, S07, S10)
    # --------------------------------------------------------------------------
    # Continuous central ramp concrete divider wall between spine columns along v in [-45, -3.66] & [+3.66, +45]
    # On every bay between adjacent spine columns (G_VS[i+1]+0.30 .. G_VS[i]-0.30), build solid concrete wall
    # rising from ground up to 1.08 m above the HIGHER adjacent top deck (with pale coping cap on Roof Deck 8!)
    for i in range(1, 12):
        if i == 6:  # Bay 07 (v in [-3.66, +3.66]) is the OPEN Central High Crown E-W crossover!
            continue
        vb = min(G_VS[i] - 0.30, V_TURN_N)
        va = max(G_VS[i + 1] + 0.30, V_TURN_S)
        if vb - va < 0.50:
            continue
        v_mid = 0.5 * (va + vb)
        kw = 5 if v_mid > V_STEP_N else 6
        ke = 6 if v_mid > V_STEP_S else 5
        za_top = max(deck_z("W", kw, va), deck_z("E", ke, va)) + 1.08
        zb_top = max(deck_z("W", kw, vb), deck_z("E", ke, vb)) + 1.08
        # Solid structural shear wall along spine u in [-0.16, +0.16] (cleanly inside spine column width 0.60!)
        gb_decks.add_sloped_v_box(-0.16, +0.16, va, vb, Z_GROUND, Z_GROUND, za_top, zb_top, m_col)
        # Pale precast coping cap along Roof Deck 8 central divider wall (S06/S07!)
        gb_spand.add_sloped_v_box(-0.19, +0.19, va, vb, za_top, zb_top, za_top + 0.08, zb_top + 0.08, m_cop)

        # Paired white vertical steel pipe bollards standing cleanly on Roof Deck 8 in front of divider wall (S06/S07!)
        v_bol = va + 1.40
        while v_bol <= vb - 1.40:
            for side_b, u_bol, kk_b in [("W", -0.46, kw), ("E", +0.46, ke)]:
                zb_bol = deck_z(side_b, kk_b, v_bol)
                for dv_p in (-0.18, +0.18):
                    gb_fix.add_cyl_z(u_bol, v_bol + dv_p, zb_bol, zb_bol + 1.02, 0.052, 0.052, 8, m_wht)
            v_bol += 3.15

    # L-shaped transverse roof ramp-pit guardwalls at G06 (West, v=+10.97) & G09 (East, v=-10.97) (S02, S03, S10!)
    # West G06 transverse guardwall (u in [U_IN0, -SPINE_HW], v in [V_STEP_N-0.30, V_STEP_N+0.02])
    z_g06_deck = deck_z("W", 6, V_STEP_N)  # 20.90 m
    gb_spand.add_box(U_IN0, -SPINE_HW, V_STEP_N - 0.30, V_STEP_N + 0.02, z_g06_deck, z_g06_deck + 1.12, m_col)
    gb_spand.add_box(U_IN0, -SPINE_HW, V_STEP_N - 0.33, V_STEP_N + 0.05, z_g06_deck + 1.12, z_g06_deck + 1.20, m_cop)
    # East G09 transverse guardwall (u in [+SPINE_HW, U_IN1], v in [V_STEP_S-0.02, V_STEP_S+0.30])
    z_g09_deck = deck_z("E", 6, V_STEP_S)  # 20.90 m
    gb_spand.add_box(+SPINE_HW, U_IN1, V_STEP_S - 0.02, V_STEP_S + 0.30, z_g09_deck, z_g09_deck + 1.12, m_col)
    gb_spand.add_box(+SPINE_HW, U_IN1, V_STEP_S - 0.05, V_STEP_S + 0.33, z_g09_deck + 1.12, z_g09_deck + 1.20, m_cop)

    # --------------------------------------------------------------------------
    # E. ARCHITECTURAL 1.35 m PRECAST SPANDREL PANELS & GROUND RETAINING WALLS (ALL 4 FACES)
    # --------------------------------------------------------------------------
    # 1. West & East Elevations (13 bays each, recessed 0.20 m behind proud column outer faces!)
    for side in ("W", "E"):
        u_a = U0 if side == "W" else U_IN1
        u_b = U_IN0 if side == "W" else U1
        for i in range(13):
            v_n = G_VS[i] - COL_HW
            v_s = G_VS[i + 1] + COL_HW
            if side == "W":
                top_k = 5 if i <= 4 else 6
            else:
                top_k = 6 if i <= 7 else 5

            # Subdivide Bay W07 around Mid-West Glazed Tower T1 (v in [-2.33, +3.09])!
            if side == "W" and i == 6:
                sub_spans = [(v_s, -2.33), (+3.09, v_n)]
            else:
                sub_spans = [(v_s, v_n)]

            for va, vb in sub_spans:
                if vb - va < 0.12:
                    continue
                # Ground-level base/retaining wall rules (verified against S01-S05, S10-S12!):
                if side == "W" and i == 0:
                    # Bay W01: FULL 2-lane Grant St vehicular portal -> NO ground wall (z=0..2.75 open!)
                    pass
                elif side == "W" and i == 7:
                    # Bay W08: FULL lower-level ramp portal -> NO ground wall (z=0..2.65 open!)
                    pass
                elif side == "W" and i in (10, 11, 12):
                    # Bays W11-W13 (SW Grant St): SOLID full-height precast retaining wall z=0..Deck 3 spandrel (S01!)
                    za_r = deck_z("W", 1, va) - 0.27
                    zb_r = deck_z("W", 1, vb) - 0.27
                    gb_spand.add_sloped_v_box(u_a, u_b, va, vb, 0.00, 0.00, za_r, zb_r, m_sp)
                elif side == "W" and i == 6:
                    # Bay W07 hyphens flanking T1: solid precast base
                    za_r = deck_z("W", 0, va) + 1.08
                    zb_r = deck_z("W", 0, vb) + 1.08
                    gb_spand.add_sloped_v_box(u_a, u_b, va, vb, 0.00, 0.00, za_r, zb_r, m_sp)
                else:
                    # All other West bays (W02-W06, W09-W10) & ALL East bays (E01-E13): 1.12 m solid curb/bumper wall!
                    gb_spand.add_box(u_a, u_b, va, vb, 0.00, 1.12, m_sp)

                # Suspended 1.35 m-tall architectural precast spandrels for every deck loop up to top_k
                for k in range(top_k + 1):
                    za_d = deck_z(side, k, va)
                    zb_d = deck_z(side, k, vb)
                    # Skip lowest spandrel k=0 where ground portals or solid SW wall already cover that zone
                    if k == 0:
                        if side == "W" and i in (0, 6, 7, 10, 11, 12):
                            continue
                        if min(za_d, zb_d) < 1.35:
                            continue
                    zb0 = max(1.12, za_d - 0.27)
                    zb1 = max(1.12, zb_d - 0.27)
                    zt0 = za_d + 1.08
                    zt1 = zb_d + 1.08
                    if zt0 - zb0 < 0.20 or zt1 - zb1 < 0.20:
                        continue
                    gb_spand.add_sloped_v_box(u_a, u_b, va, vb, zb0, zb1, zt0, zt1, m_sp)
                    # Crisp beveled pale coping strip along topmost Deck 8 parapet
                    if k == top_k:
                        gb_spand.add_sloped_v_box(u_a - 0.02, u_b + 0.02, va, vb,
                                                  zt0, zt1, zt0 + 0.06, zt1 + 0.06, m_cop)

    # 2. South Elevation (W. Wood Street, v in [V0, V_IN0]) — 2 clear-span bays, 0 extra columns!
    # West bay notched cleanly east of SW Tower T3 (u in [-11.63, -0.35]); East bay u in [+0.35, +17.24]
    # Ground level: South ENTER portal open at u in [-11.40, -4.40]; South EXIT portal open at u in [+6.20, +15.10]
    gb_spand.add_box(-4.40, -0.35, V0, V_IN0, 0.00, 2.00, m_sp)     # Low ground wall east of ENTER
    gb_spand.add_box(+0.35, +6.20, V0, V_IN0, 0.00, 2.00, m_sp)     # Low ground wall west of EXIT
    gb_spand.add_box(+15.10, U_IN1, V0, V_IN0, 0.00, 2.00, m_sp)    # Solid ground pier east of EXIT
    # Upper horizontal spandrels on South (k=1..6: +3.69..+5.04 up to +18.93..+20.28 m = 6 bold bands!)
    # Split each clear-span bay with a subtle 0.03 m flush precast vertical joint (matching S01!)
    south_panels = [(-11.63, -5.99), (-5.96, -0.35), (+0.35, +8.78), (+8.81, U_IN1)]
    for k in range(1, 7):
        z_d = Z_TURN0 + k * H_STORY
        for pa, pb in south_panels:
            gb_spand.add_box(pa, pb, V0, V_IN0, z_d - 0.27, z_d + 1.08, m_sp)
            if k == 6:
                gb_spand.add_box(pa, pb, V0 - 0.02, V_IN0 + 0.02, z_d + 1.08, z_d + 1.14, m_cop)

    # 3. North Elevation (Rawls Drive, v in [V_IN1, V1]) — 2 clear-span bays, 0 portals, notched east of NW Core T2!
    # Solid ground retaining base (North drive sits at +1.47 m, z=0..2.06 m solid!)
    gb_spand.add_box(-7.68, -0.35, V_IN1, V1, 0.00, 2.06, m_sp)
    gb_spand.add_box(+0.35, U_IN1, V_IN1, V1, 0.00, 2.06, m_sp)
    north_panels = [(-7.68, -0.35), (+0.35, +8.78), (+8.81, U_IN1)]
    for k in range(1, 7):
        z_d = Z_TURN0 + k * H_STORY
        for pa, pb in north_panels:
            gb_spand.add_box(pa, pb, V_IN1, V1, z_d - 0.27, z_d + 1.08, m_sp)
            if k == 6:
                gb_spand.add_box(pa, pb, V_IN1 - 0.02, V1 + 0.02, z_d + 1.08, z_d + 1.14, m_cop)

    # --------------------------------------------------------------------------
    # F. THREE PROJECTING PERIMETER GLAZED CIRCULATION TOWERS (T1, T2, T3)
    #    WITH WALKABLE SWITCHBACK STAIRS, STEEL HANDRAILS & ELEVATOR LOBBIES!
    # --------------------------------------------------------------------------
    def add_curtainwall_bay(axis, c_outer, a0, a1, z0, z1, n_cols, story_zs, normal_sign,
                            door_at_ground=False, raked_top=None):
        """Build a crisp dark-bronze anodized curtainwall with smoked-bronze glass panes (0 SAT, 0 blocked!).
        raked_top=(z_top_at_a0, z_top_at_a1) optional for T2's 35-deg raked East glass slot."""
        m_w = 0.065
        m_d = 0.14
        # Outer edge is c_outer; mullion occupies [c_a, c_b] inward along normal_sign
        if normal_sign > 0:
            c_a, c_b = c_outer - m_d, c_outer
        else:
            c_a, c_b = c_outer, c_outer + m_d
        c_gm = 0.5 * (c_a + c_b)
        g_ht = 0.014

        def box_cw(ca, cb, pa, pb, za, zb, mat_i):
            if axis == "v":
                gb_glaze.add_box(pa, pb, ca, cb, za, zb, mat_i)
            else:
                gb_glaze.add_box(ca, cb, pa, pb, za, zb, mat_i)

        # Vertical mullions (left jamb, intermediate mullions, right jamb)
        xs = [a0 + (a1 - a0) * i / n_cols for i in range(n_cols + 1)]
        for idx_m, xm in enumerate(xs):
            ma = a0 if idx_m == 0 else xm - m_w * 0.5
            mb = a1 if idx_m == n_cols else xm + m_w * 0.5
            if raked_top is not None:
                t_a = (ma - a0) / (a1 - a0)
                t_b = (mb - a0) / (a1 - a0)
                zt_a = raked_top[0] + (raked_top[1] - raked_top[0]) * t_a
                zt_b = raked_top[0] + (raked_top[1] - raked_top[0]) * t_b
                if axis == "v":
                    gb_glaze.add_sloped_u_box(ma, mb, c_a, c_b, z0, z0, zt_a, zt_b, m_brz)
                else:
                    gb_glaze.add_sloped_v_box(c_a, c_b, ma, mb, z0, z0, zt_a, zt_b, m_brz)
            else:
                box_cw(c_a, c_b, ma, mb, z0, z1, m_brz)

        # Horizontal transoms & smoked-bronze glass panes cleanly BETWEEN vertical mullions!
        z_levels = sorted(set([z0] + [z for z in story_zs if z0 + 0.25 < z < z1 - 0.25] + [z1]))
        for j in range(n_cols):
            pa = (a0 + m_w) if j == 0 else (xs[j] + m_w * 0.5)
            pb = (a1 - m_w) if j == n_cols - 1 else (xs[j + 1] - m_w * 0.5)
            if pb - pa < 0.08:
                continue
            for iz in range(len(z_levels)):
                zz = z_levels[iz]
                # Bottom sill / intermediate transom / top header
                if iz == 0:
                    box_cw(c_a, c_b, pa, pb, z0, z0 + m_w, m_brz)
                elif iz == len(z_levels) - 1:
                    if raked_top is not None:
                        t_a = (pa - a0) / (a1 - a0)
                        t_b = (pb - a0) / (a1 - a0)
                        zt_a = raked_top[0] + (raked_top[1] - raked_top[0]) * t_a
                        zt_b = raked_top[0] + (raked_top[1] - raked_top[0]) * t_b
                        if axis == "v":
                            gb_glaze.add_sloped_u_box(pa, pb, c_a, c_b, zt_a - m_w, zt_b - m_w, zt_a, zt_b, m_brz)
                        else:
                            gb_glaze.add_sloped_v_box(c_a, c_b, pa, pb, zt_a - m_w, zt_b - m_w, zt_a, zt_b, m_brz)
                    else:
                        box_cw(c_a, c_b, pa, pb, z1 - m_w, z1, m_brz)
                else:
                    box_cw(c_a, c_b, pa, pb, zz - m_w * 0.5, zz + m_w * 0.5, m_brz)
                # Glass pane strictly inside transom opening
                if iz < len(z_levels) - 1:
                    za_g = (z0 + m_w) if iz == 0 else (zz + m_w * 0.5)
                    if iz == len(z_levels) - 2 and raked_top is not None:
                        t_a = (pa - a0) / (a1 - a0)
                        t_b = (pb - a0) / (a1 - a0)
                        zb_ga = raked_top[0] + (raked_top[1] - raked_top[0]) * t_a - m_w
                        zb_gb = raked_top[0] + (raked_top[1] - raked_top[0]) * t_b - m_w
                        if axis == "v":
                            gb_glaze.add_sloped_u_box(pa, pb, c_gm - g_ht, c_gm + g_ht, za_g, za_g, zb_ga, zb_gb, m_glass)
                        else:
                            gb_glaze.add_sloped_v_box(c_gm - g_ht, c_gm + g_ht, pa, pb, za_g, za_g, zb_ga, zb_gb, m_glass)
                    else:
                        zb_g = (z1 - m_w) if iz == len(z_levels) - 2 else (z_levels[iz + 1] - m_w * 0.5)
                        mat_p = m_gclr if (door_at_ground and iz == 0) else m_glass
                        if door_at_ground and iz == 0:
                            # F04: Articulated clear dark-framed glazed entrance door (kickplate, side stiles, mid-rail,
                            # clear glass above/below mid-rail, vertical stainless pull handle — ZERO frosted white!)
                            st_w = 0.055
                            z_kick = za_g + 0.18
                            z_mid_a, z_mid_b = za_g + 0.96, za_g + 1.04
                            box_cw(c_a, c_b, pa, pb, za_g, z_kick, m_brz)                    # Bottom kickplate
                            box_cw(c_a, c_b, pa, pa + st_w, z_kick, zb_g, m_brz)             # Left door stile
                            box_cw(c_a, c_b, pb - st_w, pb, z_kick, zb_g, m_brz)             # Right door stile
                            box_cw(c_a, c_b, pa + st_w, pb - st_w, z_mid_a, z_mid_b, m_brz)  # Mid-rail push bar
                            box_cw(c_gm - g_ht, c_gm + g_ht, pa + st_w, pb - st_w, z_kick, z_mid_a, mat_p)
                            box_cw(c_gm - g_ht, c_gm + g_ht, pa + st_w, pb - st_w, z_mid_b, zb_g, mat_p)
                            # Brushed-stainless vertical pull handle anchored solidly ON the door stile (0 floating, 0 SAT!)
                            u_h_a = pa + 0.012 if j % 2 == 1 else pb - 0.044
                            u_h_b = u_h_a + 0.032
                            c_out_h = (c_a - 0.042, c_a) if normal_sign < 0 else (c_b, c_b + 0.042)
                            box_cw(c_out_h[0], c_out_h[1], u_h_a, u_h_b, za_g + 0.90, za_g + 1.24, m_stl)
                        else:
                            box_cw(c_gm - g_ht, c_gm + g_ht, pa, pb, za_g, zb_g, mat_p)

    def add_switchback_stairs(u_lo, u_hi, v_lo, v_hi, z_floors, run_axis="v", pipe_wall="w"):
        """F01: Monolithic smooth-soffit concrete switchback stairs, 3-rail continuous guardrails w/ exact capped posts
        & landing-turn connectors, plus shaft-wall-bracketed red fire standpipe w/ brass hose valves!"""
        ua, ub = u_lo + 0.14, u_hi - 0.14
        va, vb = v_lo + 0.14, v_hi - 0.14
        um = 0.5 * (ua + ub)
        vm = 0.5 * (va + vb)
        gap = 0.10
        rail_offs = (0.32, 0.62, 0.92)  # Lower mid-rail, upper mid-rail, top handrail (3 continuous rails!)
        rh_t = 0.036

        for idx_f in range(len(z_floors)):
            zf = z_floors[idx_f]
            if idx_f > 0:
                if run_axis == "v":
                    gb_stairs.add_box(ua, ub, va, va + 0.90, max(0.0, zf - 0.20), zf, m_col)
                else:
                    gb_stairs.add_box(ua, ua + 0.90, va, vb, max(0.0, zf - 0.20), zf, m_col)
            if idx_f == len(z_floors) - 1:
                break
            zf_next = z_floors[idx_f + 1]
            z_mid = 0.5 * (zf + zf_next)
            n_steps = 8

            if run_axis == "v":
                gb_stairs.add_box(ua, ub, vb - 0.90, vb, z_mid - 0.20, z_mid, m_col)
                gb_fix.add_box(um - 0.35, um + 0.35, vb - 0.55, vb - 0.35, z_mid - 0.27, z_mid - 0.20, m_swrm)
                r_v0, r_v1 = va + 0.90, vb - 0.90
                dv = (r_v1 - r_v0) / n_steps
                dz = (z_mid - zf) / n_steps
                # Monolithic smooth-soffit concrete flights (1 connected shell each -> ZERO soffit seams, ZERO SAT!)
                gb_stairs.add_monolithic_stair_flight(ua, um - gap, r_v0, r_v1, zf, z_mid, n_steps, m_col, run_axis="v")
                gb_stairs.add_monolithic_stair_flight(um + gap, ub, r_v1, r_v0, z_mid, zf_next, n_steps, m_col, run_axis="v")
                # Flight 1 posts strictly capped AT top rail underside (r=0.011 vs rail +-0.020 -> 10+ mm SAT clearance!)
                u_p1 = um - gap - 0.045
                for s in (0, 2, 4, 6, 7):
                    pv_p = r_v0 + (s + 0.5) * dv
                    z_tr = zf + (s + 1) * dz
                    t_p = (pv_p - r_v0) / (r_v1 - r_v0)
                    z_top_cap = zf + t_p * (z_mid - zf) + 0.92
                    gb_stairs.add_cyl_z(u_p1, pv_p, z_tr, z_top_cap, 0.011, 0.011, 6, m_brz)
                for ro in rail_offs:
                    gb_stairs.add_sloped_v_box(u_p1 - 0.020, u_p1 + 0.020, r_v0, r_v1,
                                               zf + ro, z_mid + ro, zf + ro + rh_t, z_mid + ro + rh_t, m_brz)
                # Flight 2 posts strictly capped AT top rail underside + 3 continuous sloped rails
                u_p2 = um + gap + 0.045
                for s in (0, 2, 4, 6, 7):
                    pv_p = r_v1 - (s + 0.5) * dv
                    z_tr = z_mid + (s + 1) * dz
                    t_p = (r_v1 - pv_p) / (r_v1 - r_v0)
                    z_top_cap = z_mid + t_p * (zf_next - z_mid) + 0.92
                    gb_stairs.add_cyl_z(u_p2, pv_p, z_tr, z_top_cap, 0.011, 0.011, 6, m_brz)
                for ro in rail_offs:
                    gb_stairs.add_sloped_v_box(u_p2 - 0.020, u_p2 + 0.020, r_v0, r_v1,
                                               zf_next + ro, z_mid + ro, zf_next + ro + rh_t, z_mid + ro + rh_t, m_brz)
                # Continuous horizontal landing-turn guardrail connectors across the center gap at BOTH landings!
                for ro in rail_offs:
                    gb_stairs.add_box(u_p1 + 0.020, u_p2 - 0.020, r_v1, r_v1 + 0.040,
                                      z_mid + ro, z_mid + ro + rh_t, m_brz)
                    if idx_f > 0:
                        gb_stairs.add_box(u_p1 + 0.020, u_p2 - 0.020, r_v0 - 0.040, r_v0,
                                          zf + ro, zf + ro + rh_t, m_brz)
                # End newel posts on half-landing cleanly centered at r_v1 + 0.020 (r=0.011 -> >8 mm from rail faces!)
                gb_stairs.add_cyl_z(u_p1, r_v1 + 0.020, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_brz)
                gb_stairs.add_cyl_z(u_p2, r_v1 + 0.020, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_brz)
            else:
                gb_stairs.add_box(ub - 0.90, ub, va, vb, z_mid - 0.20, z_mid, m_col)
                gb_fix.add_box(ub - 0.55, ub - 0.35, vm - 0.35, vm + 0.35, z_mid - 0.27, z_mid - 0.20, m_swrm)
                r_u0, r_u1 = ua + 0.90, ub - 0.90
                du = (r_u1 - r_u0) / n_steps
                dz = (z_mid - zf) / n_steps
                gb_stairs.add_monolithic_stair_flight(va, vm - gap, r_u0, r_u1, zf, z_mid, n_steps, m_col, run_axis="u")
                gb_stairs.add_monolithic_stair_flight(vm + gap, vb, r_u1, r_u0, z_mid, zf_next, n_steps, m_col, run_axis="u")
                v_p1 = vm - gap - 0.045
                for s in (0, 2, 4, 6, 7):
                    pu_p = r_u0 + (s + 0.5) * du
                    z_tr = zf + (s + 1) * dz
                    t_p = (pu_p - r_u0) / (r_u1 - r_u0)
                    z_top_cap = zf + t_p * (z_mid - zf) + 0.92
                    gb_stairs.add_cyl_z(pu_p, v_p1, z_tr, z_top_cap, 0.011, 0.011, 6, m_brz)
                for ro in rail_offs:
                    gb_stairs.add_sloped_u_box(r_u0, r_u1, v_p1 - 0.020, v_p1 + 0.020,
                                               zf + ro, z_mid + ro, zf + ro + rh_t, z_mid + ro + rh_t, m_brz)
                v_p2 = vm + gap + 0.045
                for s in (0, 2, 4, 6, 7):
                    pu_p = r_u1 - (s + 0.5) * du
                    z_tr = z_mid + (s + 1) * dz
                    t_p = (r_u1 - pu_p) / (r_u1 - r_u0)
                    z_top_cap = z_mid + t_p * (zf_next - z_mid) + 0.92
                    gb_stairs.add_cyl_z(pu_p, v_p2, z_tr, z_top_cap, 0.011, 0.011, 6, m_brz)
                for ro in rail_offs:
                    gb_stairs.add_sloped_u_box(r_u0, r_u1, v_p2 - 0.020, v_p2 + 0.020,
                                               zf_next + ro, z_mid + ro, zf_next + ro + rh_t, z_mid + ro + rh_t, m_brz)
                for ro in rail_offs:
                    gb_stairs.add_box(r_u1, r_u1 + 0.040, v_p1 + 0.020, v_p2 - 0.020,
                                      z_mid + ro, z_mid + ro + rh_t, m_brz)
                    if idx_f > 0:
                        gb_stairs.add_box(r_u0 - 0.040, r_u0, v_p1 + 0.020, v_p2 - 0.020,
                                          zf + ro, zf + ro + rh_t, m_brz)
                gb_stairs.add_cyl_z(r_u1 + 0.020, v_p1, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_brz)
                gb_stairs.add_cyl_z(r_u1 + 0.020, v_p2, z_mid, z_mid + 0.92, 0.011, 0.011, 6, m_brz)

        # F01: Wall-bracketed Red Fire Standpipe riser w/ dark-steel wall clamps & turned brass 2.5" hose valves!
        if pipe_wall == "t1_nw":
            # Mounted cleanly against T1's solid North inner precast return jamb (u in [-18.35, U0], v >= +2.66 -> 0 SAT!)
            pu_s, pv_s, br_u0, br_u1, br_v0, br_v1 = -18.02, +2.54, -18.05, -17.99, +2.54, +2.68
        elif pipe_wall == "t2_e":
            pu_s, pv_s, br_u0, br_u1, br_v0, br_v1 = ub - 0.06, va + 0.12, ub - 0.06, u_hi + 0.08, va + 0.09, va + 0.15
        else:  # t3_e (against East precast flank pier)
            pu_s, pv_s, br_u0, br_u1, br_v0, br_v1 = ub - 0.06, vb - 0.12, ub - 0.06, u_hi + 0.08, vb - 0.15, vb - 0.09
        gb_fix.add_cyl_z(pu_s, pv_s, Z_GROUND, z_floors[-1] + 2.02, 0.042, 0.042, 10, m_red)
        for zf in z_floors:
            # Steel wall clamping bracket anchoring riser solidly to adjacent concrete shaft wall
            gb_fix.add_box(br_u0, br_u1, br_v0, br_v1, zf + 0.55, zf + 0.61, m_brz)
            gb_fix.add_box(br_u0, br_u1, br_v0, br_v1, zf + 1.85, zf + 1.91, m_brz)
            # Turned brass 2.5" Fire Department hose valve body + brass cap + red handwheel at zf + 1.15 m
            gb_fix.add_box(pu_s - 0.09, pu_s + 0.09, pv_s - 0.05, pv_s + 0.05, zf + 1.10, zf + 1.22, m_brs)
            gb_fix.add_cyl_z(pu_s, pv_s, zf + 1.22, zf + 1.28, 0.065, 0.065, 10, m_red)

    # --------------------------------------------------------------------------
    # TOWER T2 — NORTHWEST ELEVATOR & STAIR CORE (v01-v07, u in [-17.46, -7.68], v in [+57.54, +60.62], TOP +27.83 m!)
    # --------------------------------------------------------------------------
    T2_Z_PENT = 27.83
    T2_Z_GLS = 23.80
    T2_Z_SHD = 21.80
    t2_stories = [Z_GROUND] + [Z_TURN0 + k * H_STORY for k in range(1, 7)]  # 0.18, 3.96, 7.01, ..., 19.20
    # Ground floor lobby slab inside T2 (clear of G01 column v<=57.64 -> 0 SAT!)
    gb_towers.add_box(-17.24, -7.68, G_VS[0] + COL_HW, 60.15, 0.00, Z_GROUND, m_lflr)
    gb_towers.add_box(-17.24, -15.05, 60.15, 60.62, 0.00, Z_GROUND, m_lflr)
    # 1. Twin-panel Precast Elevator Shaft & Overrun Penthouse (West side of T2: u in [-17.24, -15.05] to +60.62,
    #    and upper overrun u in [-17.24, -12.60] above +23.80 up to +27.83 m!)
    gb_towers.add_box(-17.24, -15.05, 60.15, 60.62, Z_GROUND, T2_Z_PENT, m_col)       # Proud North-West elevator pier
    gb_towers.add_box(-17.24, -15.05, 59.45, 60.15, Z_GROUND, T2_Z_GLS, m_col)        # NW corner solid wrap (below penthouse)
    gb_towers.add_box(-17.24, -16.96, G_VS[0] + COL_HW, 58.30, Z_GROUND, T2_Z_GLS, m_col)  # SW corner pilaster of T2
    gb_towers.add_box(-17.24, -12.60, G_VS[0] + COL_HW, 60.15, T2_Z_GLS, T2_Z_PENT, m_col)  # Upper twin-panel penthouse box
    gb_towers.add_box(-17.26, -12.58, G_VS[0] + COL_HW, 60.64, T2_Z_PENT, T2_Z_PENT + 0.12, m_brz)  # Dark-bronze roof coping
    # West return smoked-bronze vertical glass slot on Grant St (recessed 4 cm behind precast face -> 0 SAT!)
    add_curtainwall_bay("u", -17.20, 58.30, 59.45, Z_GROUND, T2_Z_GLS, 1, t2_stories, -1)
    # 2. West Smoked-Bronze Stair/Lobby Slot & PGW1 ADA Entrance (u in [-15.05, -12.60], recessed 4 cm!)
    add_curtainwall_bay("v", 60.11, -15.05, -12.60, Z_GROUND, T2_Z_GLS, 2, t2_stories, +1, door_at_ground=True)
    # F04: PGW1 — ACCESSIBLE ENTRANCE exterior header plaque mounted flush onto North curtainwall transom/jambs!
    gb_portals.add_sign_panel("v", 60.11, -15.05, -12.60, 3.30, 3.92, +1, M["Mat_Sign_Portal"], m_brz,
                              depth=0.03, uv_rect=(0.51, 0.01, 0.99, 0.49))
    # 3. Middle Precast Pier (u in [-12.60, -10.80], v in [57.54, 60.15], z = 0.18..23.60)
    gb_towers.add_box(-12.60, -10.80, 59.65, 60.15, Z_GROUND, 23.60, m_col)
    gb_towers.add_box(-12.60, -10.80, 59.63, 60.17, 23.60, 23.70, m_brz)
    # 4. East Smoked-Bronze Curtainwall Slot w/ iconic 35-deg RAKED HEADER (+23.60 W -> +21.80 E, S02!)
    add_curtainwall_bay("v", 60.11, -10.80, -8.85, Z_GROUND, 23.35, 2, t2_stories, +1, raked_top=(23.35, T2_Z_SHD - 0.25))
    # Raked roof cap slab enclosing East stairwell top
    gb_towers.add_sloped_u_box(-10.80, -8.85, 57.54, 60.15, 23.35, T2_Z_SHD - 0.25, 23.60, T2_Z_SHD, m_col)
    gb_towers.add_sloped_u_box(-10.80, -8.85, 57.54, 60.17, 23.60, T2_Z_SHD, 23.70, T2_Z_SHD + 0.10, m_brz)
    # 5. East Precast Shoulder Pier (u in [-8.85, -7.68], v in [57.54, 60.15], z = 0.18..21.80)
    gb_towers.add_box(-8.85, -7.68, 57.54, 60.15, Z_GROUND, T2_Z_SHD, m_col)
    gb_towers.add_box(-8.85, -7.66, 57.52, 60.17, T2_Z_SHD, T2_Z_SHD + 0.10, m_brz)
    # Walkable Switchback Stairwell inside T2 East shaft (u in [-12.50, -8.90], v in [57.60, 60.00])
    add_switchback_stairs(-12.50, -8.90, 57.60, 60.00, t2_stories, run_axis="u", pipe_wall="t2_e")

    # T2 Enclosed Elevator Lobbies facing the North Turnaround at EVERY level (Levels 1..8!)
    # Placed cleanly inside T2 (u in [-16.90, -12.60], v = 57.54 facing South into garage deck!)
    for idx_l, zf in enumerate(t2_stories):
        # Lobby floor slab + F05 safety-yellow curb nosing strip along front edge!
        if idx_l > 0:
            gb_towers.add_box(-16.90, -12.60, 57.54, 59.45, zf - 0.20, zf, m_lflr)
            gb_portals.add_box(-16.90, -12.60, 57.50, 57.54, zf - 0.06, zf, m_yel)
        # Exact ceiling soffit height (underside of next lobby floor slab, or penthouse underside at top -> 0 floating!)
        z_ce = (t2_stories[idx_l + 1] - 0.20) if idx_l < len(t2_stories) - 1 else T2_Z_GLS
        gb_towers.add_box(-16.88, -12.62, 58.60, 58.84, zf, z_ce, m_lwal)
        # Overhead flush LED lobby ceiling dome anchored flush to ceiling slab!
        gb_fix.add_cyl_z(-14.75, 58.05, z_ce - 0.08, z_ce, 0.24, 0.20, 12, m_led)
        # Twin brushed-stainless split elevator doors + dark-bronze frames + F05 framed Arrow Hall Lanterns!
        for u_el in (-15.85, -13.65):
            gb_towers.add_box(u_el - 0.62, u_el - 0.54, 58.54, 58.60, zf, zf + 2.16, m_brz)
            gb_towers.add_box(u_el + 0.54, u_el + 0.62, 58.54, 58.60, zf, zf + 2.16, m_brz)
            gb_towers.add_box(u_el - 0.62, u_el + 0.62, 58.54, 58.60, zf + 2.16, zf + 2.24, m_brz)
            gb_towers.add_box(u_el - 0.54, u_el - 0.008, 58.56, 58.60, zf + 0.01, zf + 2.16, m_stl)
            gb_towers.add_box(u_el + 0.008, u_el + 0.54, 58.56, 58.60, zf + 0.01, zf + 2.16, m_stl)
            # F05: Framed overhead Elevator Hall Lantern w/ green UP / red DOWN arrows & digital floor display!
            gb_portals.add_sign_panel("v", 58.60, u_el - 0.22, u_el + 0.22, zf + 2.30, zf + 2.50, -1,
                                      M["Mat_Sign_ElevFix"], m_brz, depth=0.032, uv_rect=(0.51, 0.14, 0.99, 0.86))
        # F05: Detailed brushed-stainless Hall Call Station (illuminated UP/DOWN buttons + fire key switch!)
        gb_portals.add_sign_panel("v", 58.60, -14.87, -14.63, zf + 0.98, zf + 1.30, -1,
                                  M["Mat_Sign_ElevFix"], m_stl, depth=0.024, uv_rect=(0.01, 0.02, 0.49, 0.98))
        gb_portals.add_sign_panel("v", 58.60, -15.18, -14.32, zf + 1.42, zf + 1.98, -1,
                                  M["Mat_Sign_ElevDir"], m_brz, depth=0.022)

    # --------------------------------------------------------------------------
    # TOWER T1 — MID-WEST GLAZED ELEVATOR/STAIR TOWER (v15-v00, u in [-20.61, -17.46], v in [-2.33, +3.09], TOP +23.78 m!)
    # --------------------------------------------------------------------------
    T1_Z_TOP = 23.78  # Exact GIS R = 78.02 ft!
    T1_Z_PIER = 23.00
    t1_stories = [Z_GROUND] + [deck_z("W", k, 0.0) for k in range(7)]  # 0.18, 2.44, 5.48, ..., 20.72
    gb_towers.add_box(-20.61, U0, -2.33, +3.09, 0.00, Z_GROUND, m_lflr)
    # Flanking smooth warm-buff precast cheek piers (North v in [+1.71, +3.09], South v in [-2.33, -0.95])
    gb_towers.add_box(-20.61, -19.45, +1.71, +3.09, Z_GROUND, T1_Z_PIER, m_col)
    gb_towers.add_box(-20.61, -19.45, -2.33, -0.95, Z_GROUND, T1_Z_PIER, m_col)
    gb_towers.add_box(-20.63, -19.43, +1.69, +3.11, T1_Z_PIER, T1_Z_PIER + 0.08, m_brz)
    gb_towers.add_box(-20.63, -19.43, -2.35, -0.93, T1_Z_PIER, T1_Z_PIER + 0.08, m_brz)
    # Inner precast return jambs connecting to West garage wall (stopped under roof cap -> 0 SAT!)
    gb_towers.add_box(-18.35, U0, +2.66, +3.09, Z_GROUND, T1_Z_TOP - 0.28, m_col)
    gb_towers.add_box(-18.35, U0, -2.33, -1.90, Z_GROUND, T1_Z_TOP - 0.28, m_col)
    # Roof cap over T1 glazed shaft (+23.78 m)
    gb_towers.add_box(-20.61, U0, -1.90, +2.66, T1_Z_TOP - 0.28, T1_Z_TOP, m_col)
    gb_towers.add_box(-20.63, U0, -1.92, +2.68, T1_Z_TOP, T1_Z_TOP + 0.10, m_brz)
    # Central West Smoked-Bronze Curtainwall (recessed 4 cm behind cheek piers -> 0 SAT!)
    add_curtainwall_bay("u", -20.57, -0.95, +1.71, Z_GROUND, T1_Z_TOP - 0.28, 2, t1_stories, -1, door_at_ground=True)
    # Full-height North & South smoked-bronze return glass slots (recessed 4 cm behind piers!)
    gb_towers.add_box(-19.45, -18.35, +2.65, +3.09, Z_GROUND, 0.90, m_col)
    gb_towers.add_box(-19.45, -18.35, -2.33, -1.89, Z_GROUND, 0.90, m_col)
    add_curtainwall_bay("v", +3.05, -19.45, -18.35, 0.90, T1_Z_TOP - 0.28, 1, t1_stories, +1)
    add_curtainwall_bay("v", -2.29, -19.45, -18.35, 0.90, T1_Z_TOP - 0.28, 1, t1_stories, -1)
    # Walkable Switchback Stairwell inside T1 (u in [-20.42, -17.65], v in [-1.85, +2.60])
    add_switchback_stairs(-20.42, -17.65, -1.85, +2.60, t1_stories, run_axis="v", pipe_wall="t1_nw")

    # --------------------------------------------------------------------------
    # TOWER T3 — SOUTHWEST GLAZED STAIR TOWER (v10-v13, u in [-17.00, -11.63], v in [-60.19, -57.54], TOP +22.34 m!)
    # --------------------------------------------------------------------------
    T3_Z_TOP = 22.34
    T3_Z_E = 21.90
    t3_stories = [Z_GROUND] + [Z_TURN0 + k * H_STORY for k in range(1, 7)]  # 0.18, 3.96, ..., 19.20
    gb_towers.add_box(-17.00, -11.63, -60.19, V0, 0.00, Z_GROUND, m_lflr)
    # Corner-wrapping Smoked-Bronze Curtainwall (recessed 4 cm behind SW pier edges -> 0 SAT!)
    add_curtainwall_bay("u", -16.96, -60.01, V0, Z_GROUND, T3_Z_TOP - 0.26, 2, t3_stories, -1, door_at_ground=True)
    add_curtainwall_bay("v", -60.15, -16.82, -14.78, Z_GROUND, T3_Z_TOP - 0.26, 2, t3_stories, -1)
    # Corner vertical dark-bronze mullion post cleanly bridging the 90-deg SW corner wrap!
    gb_glaze.add_box(-16.96, -16.82, -60.15, -60.01, Z_GROUND, T3_Z_TOP - 0.26, m_brz)
    # Central Precast Pier (u in [-14.78, -13.18], stopped under roof cap -> 0 SAT!)
    gb_towers.add_box(-14.78, -13.18, -60.19, -59.65, Z_GROUND, T3_Z_TOP - 0.26, m_col)
    # Recessed 1-Pane East Smoked-Bronze Glass Slot (u in [-13.18, -12.43], z=0.80..21.90 m, S01!)
    gb_towers.add_box(-13.18, -12.43, -60.19, -59.85, Z_GROUND, 0.80, m_col)
    add_curtainwall_bay("v", -60.01, -13.18, -12.43, 0.80, T3_Z_E - 0.24, 1, t3_stories, -1)
    # East Precast Flank Pier (u in [-12.43, -11.63], z=0.18..21.90 m)
    gb_towers.add_box(-12.43, -11.63, -60.19, V0, Z_GROUND, T3_Z_E, m_col)
    gb_towers.add_box(-12.43, -11.61, -60.21, V0, T3_Z_E, T3_Z_E + 0.08, m_brz)
    # Roof cap over T3
    gb_towers.add_box(-17.00, -13.18, -60.19, V0, T3_Z_TOP - 0.26, T3_Z_TOP, m_col)
    gb_towers.add_box(-17.02, -13.18, -60.21, V0, T3_Z_TOP, T3_Z_TOP + 0.10, m_brz)
    gb_towers.add_box(-13.18, -12.43, -60.05, V0, T3_Z_E - 0.24, T3_Z_E, m_col)
    # F04: Full-height warm-buff concrete closure return sealing the narrow vertical slit beside T3 West jamb!
    gb_towers.add_box(U_IN0, -16.96, V0, V_IN0, 0.00, Z_TURN0 + 6 * H_STORY + 1.08, m_col)
    # Walkable Switchback Stairwell inside T3 (u in [-16.82, -12.50], v in [-59.95, -57.62])
    add_switchback_stairs(-16.82, -12.50, -59.95, -57.62, t3_stories, run_axis="u", pipe_wall="t3_e")

    # --------------------------------------------------------------------------
    # G. FOUR VERIFIED VEHICULAR PORTALS, GATES, KIOSKS, BOLLARDS & SE EXIT BOOTH (D-05, S01-S05, S09-S10)
    # --------------------------------------------------------------------------
    def add_gate_kiosk(ku, kv, arm_dir_u=0.0, arm_dir_v=0.0, arm_len=2.60, screen_face="s", with_pad=True):
        """Grounded ticket/card-reader kiosk + mechanical barrier gate arm (red/white striped) on concrete island."""
        if with_pad:
            gb_portals.add_box(ku - 0.45, ku + 0.45, kv - 0.55, kv + 0.55, Z_GROUND, Z_GROUND + 0.14, m_col)
        # Yellow steel kiosk housing (z=0.32..1.52)
        gb_portals.add_box(ku - 0.26, ku + 0.26, kv - 0.24, kv + 0.24, Z_GROUND + 0.14, Z_GROUND + 1.34, m_yel)
        # Dark top cap hood
        gb_portals.add_box(ku - 0.29, ku + 0.29, kv - 0.27, kv + 0.27, Z_GROUND + 1.34, Z_GROUND + 1.44, m_brz)
        # F05: Crisp packed Purdue Parking Kiosk Faceplate (LCD display, card tap pad, green ticket button & slot!)
        if screen_face == "s":
            gb_portals.add_sign_panel("v", kv - 0.24, ku - 0.20, ku + 0.20, Z_GROUND + 0.56, Z_GROUND + 1.24, -1,
                                      M["Mat_Sign_ADAKiosk"], m_brz, depth=0.022, uv_rect=(0.01, 0.01, 0.49, 0.49))
        elif screen_face == "n":
            gb_portals.add_sign_panel("v", kv + 0.24, ku - 0.20, ku + 0.20, Z_GROUND + 0.56, Z_GROUND + 1.24, +1,
                                      M["Mat_Sign_ADAKiosk"], m_brz, depth=0.022, uv_rect=(0.01, 0.01, 0.49, 0.49))
        else:
            gb_portals.add_sign_panel("u", ku - 0.26, kv - 0.20, kv + 0.20, Z_GROUND + 0.56, Z_GROUND + 1.24, -1,
                                      M["Mat_Sign_ADAKiosk"], m_brz, depth=0.022, uv_rect=(0.01, 0.01, 0.49, 0.49))
        # Alternating red & white mechanical barrier gate arm cantilevered solidly out of kiosk!
        n_seg = 6
        seg_l = arm_len / n_seg
        for si in range(n_seg):
            t0 = 0.26 + si * seg_l
            t1 = 0.26 + (si + 1) * seg_l
            m_seg = m_red if si % 2 == 0 else m_wht
            if abs(arm_dir_u) > 0.5:
                ua_s = ku + arm_dir_u * t0
                ub_s = ku + arm_dir_u * t1
                gb_portals.add_box(min(ua_s, ub_s), max(ua_s, ub_s), kv - 0.035, kv + 0.035,
                                   Z_GROUND + 0.88, Z_GROUND + 0.98, m_seg)
            else:
                va_s = kv + arm_dir_v * t0
                vb_s = kv + arm_dir_v * t1
                gb_portals.add_box(ku - 0.035, ku + 0.035, min(va_s, vb_s), max(va_s, vb_s),
                                   Z_GROUND + 0.88, Z_GROUND + 0.98, m_seg)

    def add_hanging_clearance_bar(axis, c_pos, a0, a1, z_bar, z_ceil_fn, normal_sign):
        """Grounded hanging 7'-2" clearance bar suspended by twin steel hanger rods into overhead spandrel!"""
        bar_h = 0.24
        for rod_a in (a0 + 0.45, a1 - 0.45):
            zc = z_ceil_fn(rod_a) if callable(z_ceil_fn) else z_ceil_fn
            if axis == "v":
                gb_portals.add_cyl_z(rod_a, c_pos, z_bar + bar_h, zc, 0.014, 0.014, 6, m_brz)
            else:
                gb_portals.add_cyl_z(c_pos, rod_a, z_bar + bar_h, zc, 0.014, 0.014, 6, m_brz)
        gb_portals.add_sign_panel(axis, c_pos - normal_sign * 0.025, a0, a1, z_bar, z_bar + bar_h,
                                  normal_sign, M["Mat_Sign_Clearance"], m_yel, depth=0.05, double_sided=True)

    # 1. South (W. Wood St) Inbound ENTER Portal (u in [-11.30, -4.50], v = V0)
    z_sp_s_bot = Z_TURN0 + H_STORY - 0.27  # 3.69 m
    add_hanging_clearance_bar("v", V0 + 0.08, -10.80, -5.00, 2.26, z_sp_s_bot, -1)
    # Portal header sign mounted flush on spandrel above ENTER portal (Quadrant 0 TL: u 0..0.5, v 0.5..1.0)
    gb_portals.add_sign_panel("v", V0, -9.90, -5.90, z_sp_s_bot + 0.18, z_sp_s_bot + 1.18, -1,
                              M["Mat_Sign_Portal"], m_brz, depth=0.04, uv_rect=(0.01, 0.51, 0.49, 0.99))
    for bu in (-11.05, -4.75):
        gb_portals.add_cyl_z(bu, V0 - 0.35, Z_GROUND, Z_GROUND + 1.08, 0.085, 0.085, 10, m_yel)
    add_gate_kiosk(-10.10, V0 + 0.80, arm_dir_u=+1.0, arm_len=2.80, screen_face="s")

    # 2. South (W. Wood St) 2-Lane Outbound EXIT Portal (u in [+6.30, +15.00], v = V0) + White Exit Booth!
    add_hanging_clearance_bar("v", V0 + 0.08, +6.60, +14.70, 2.26, z_sp_s_bot, -1)
    gb_portals.add_sign_panel("v", V0, +8.50, +12.80, z_sp_s_bot + 0.18, z_sp_s_bot + 1.18, -1,
                              M["Mat_Sign_Portal"], m_brz, depth=0.04, uv_rect=(0.51, 0.51, 0.99, 0.99))
    for bu in (+6.50, +14.80):
        gb_portals.add_cyl_z(bu, V0 - 0.35, Z_GROUND, Z_GROUND + 1.08, 0.085, 0.085, 10, m_yel)
    # Unified concrete center gate island carrying both exit kiosks + front protective yellow bollard (0 SAT!)
    gb_portals.add_box(+10.65 - 0.46, +10.65 + 0.46, V0 - 0.55, V0 + 1.45, Z_GROUND, Z_GROUND + 0.14, m_col)
    gb_portals.add_cyl_z(+10.65, V0 - 0.85, Z_GROUND, Z_GROUND + 1.08, 0.085, 0.085, 10, m_yel)
    add_gate_kiosk(+10.65, V0 + 0.92, arm_dir_u=-1.0, arm_len=2.65, screen_face="n", with_pad=False)
    add_gate_kiosk(+10.65, V0 - 0.08, arm_dir_u=+1.0, arm_len=2.65, screen_face="n", with_pad=False)

    # F04: Articulated Freestanding White Cashier/Exit Booth on SE apron (mullions, sliding transaction window +
    # stainless shelf, East hinged access door, packed CASHIER header plaque & lit interior desk/monitor/stool!)
    bu0, bu1, bv0, bv1 = +15.05, +17.15, -60.35, -58.65
    gb_portals.add_box(bu0, bu1, bv0, bv1, 0.00, 0.14, m_col)            # Concrete pad
    # Hollow lower booth walls (0.10 m thick) enclosing real interior floor space!
    gb_portals.add_box(bu0 + 0.06, bu1 - 0.06, bv0 + 0.06, bv0 + 0.16, 0.14, 1.06, m_wht)   # South lower wall
    gb_portals.add_box(bu0 + 0.06, bu1 - 0.06, bv1 - 0.16, bv1 - 0.06, 0.14, 1.06, m_wht)   # North lower wall
    gb_portals.add_box(bu0 + 0.06, bu0 + 0.16, bv0 + 0.16, bv1 - 0.16, 0.14, 1.06, m_wht)   # West lower wall (lane side)
    # East wall with framed access door opening (v in [-59.95, -59.05], door z=0.14..2.08!)
    gb_portals.add_box(bu1 - 0.16, bu1 - 0.06, bv0 + 0.16, -59.95, 0.14, 1.06, m_wht)
    gb_portals.add_box(bu1 - 0.16, bu1 - 0.06, -59.05, bv1 - 0.16, 0.14, 1.06, m_wht)
    # Dark-bronze window sill & header rails + 4 corner mullions + intermediate center mullions
    for cu_b in (bu0 + 0.06, bu1 - 0.16):
        for cv_b in (bv0 + 0.06, bv1 - 0.16):
            gb_portals.add_box(cu_b, cu_b + 0.10, cv_b, cv_b + 0.10, 1.06, 2.12, m_brz)
    # Sill & header rails on S, N, W faces
    gb_portals.add_box(bu0 + 0.16, bu1 - 0.16, bv0 + 0.06, bv0 + 0.16, 1.06, 1.12, m_brz)
    gb_portals.add_box(bu0 + 0.16, bu1 - 0.16, bv0 + 0.06, bv0 + 0.16, 2.06, 2.12, m_brz)
    gb_portals.add_box(bu0 + 0.16, bu1 - 0.16, bv1 - 0.16, bv1 - 0.06, 1.06, 1.12, m_brz)
    gb_portals.add_box(bu0 + 0.16, bu1 - 0.16, bv1 - 0.16, bv1 - 0.06, 2.06, 2.12, m_brz)
    gb_portals.add_box(bu0 + 0.06, bu0 + 0.16, bv0 + 0.16, bv1 - 0.16, 1.06, 1.12, m_brz)
    gb_portals.add_box(bu0 + 0.06, bu0 + 0.16, bv0 + 0.16, bv1 - 0.16, 2.06, 2.12, m_brz)
    # Intermediate vertical window mullions on S, N, and W sliding transaction window frame
    um_b, vm_b = 0.5 * (bu0 + bu1), 0.5 * (bv0 + bv1)
    gb_portals.add_box(um_b - 0.03, um_b + 0.03, bv0 + 0.07, bv0 + 0.15, 1.12, 2.06, m_brz)
    gb_portals.add_box(um_b - 0.03, um_b + 0.03, bv1 - 0.15, bv1 - 0.07, 1.12, 2.06, m_brz)
    gb_portals.add_box(bu0 + 0.07, bu0 + 0.15, vm_b - 0.03, vm_b + 0.03, 1.12, 2.06, m_brz)
    # Clear low-roughness architectural glazing panes cleanly between mullions!
    gb_glaze.add_box(bu0 + 0.16, um_b - 0.03, bv0 + 0.10, bv0 + 0.12, 1.12, 2.06, m_gclr)
    gb_glaze.add_box(um_b + 0.03, bu1 - 0.16, bv0 + 0.10, bv0 + 0.12, 1.12, 2.06, m_gclr)
    gb_glaze.add_box(bu0 + 0.16, um_b - 0.03, bv1 - 0.12, bv1 - 0.10, 1.12, 2.06, m_gclr)
    gb_glaze.add_box(um_b + 0.03, bu1 - 0.16, bv1 - 0.12, bv1 - 0.10, 1.12, 2.06, m_gclr)
    gb_glaze.add_box(bu0 + 0.10, bu0 + 0.12, bv0 + 0.16, vm_b - 0.03, 1.12, 2.06, m_gclr)  # Sliding window leaf
    gb_glaze.add_box(bu0 + 0.10, bu0 + 0.12, vm_b + 0.03, bv1 - 0.16, 1.12, 2.06, m_gclr)
    # Cantilevered brushed-stainless exterior transaction counter shelf on exit-lane (-u) face!
    gb_portals.add_box(bu0 - 0.18, bu0 + 0.06, bv0 + 0.25, bv1 - 0.25, 1.00, 1.06, m_stl)
    # East framed service access door (u = bu1 - 0.14 .. bu1 - 0.08, v in [-59.95, -59.05]) w/ glass lite & lever
    gb_portals.add_box(bu1 - 0.16, bu1 - 0.06, -59.95, -59.89, 0.14, 2.12, m_brz)
    gb_portals.add_box(bu1 - 0.16, bu1 - 0.06, -59.11, -59.05, 0.14, 2.12, m_brz)
    gb_portals.add_box(bu1 - 0.16, bu1 - 0.06, -59.89, -59.11, 2.06, 2.12, m_brz)
    gb_portals.add_box(bu1 - 0.14, bu1 - 0.08, -59.89, -59.11, 0.16, 1.10, m_wht)
    gb_glaze.add_box(bu1 - 0.12, bu1 - 0.10, -59.84, -59.16, 1.10, 2.02, m_gclr)
    gb_portals.add_box(bu1 - 0.08, bu1 - 0.02, -59.82, -59.70, 0.96, 1.00, m_stl)  # Lever handle
    # East sidelite glass above lower walls
    gb_glaze.add_box(bu1 - 0.12, bu1 - 0.10, bv0 + 0.16, -59.95, 1.06, 2.12, m_gclr)
    gb_glaze.add_box(bu1 - 0.12, bu1 - 0.10, -59.05, bv1 - 0.16, 1.06, 2.12, m_gclr)
    # Lit interior cashier desk, POS monitor, cash drawer, swivel stool & overhead LED ceiling light!
    gb_portals.add_box(bu0 + 0.16, bu0 + 0.72, bv0 + 0.18, bv1 - 0.18, 0.96, 1.02, m_lwal)   # Cashier counter top
    gb_portals.add_box(bu0 + 0.18, bu0 + 0.68, bv0 + 0.22, bv0 + 0.30, 0.14, 0.96, m_brz)    # Desk leg S
    gb_portals.add_box(bu0 + 0.18, bu0 + 0.68, bv1 - 0.30, bv1 - 0.22, 0.14, 0.96, m_brz)    # Desk leg N
    gb_portals.add_box(bu0 + 0.28, bu0 + 0.62, vm_b - 0.22, vm_b + 0.22, 1.02, 1.12, m_brz)  # Cash drawer
    gb_portals.add_cyl_z(bu0 + 0.45, vm_b + 0.32, 1.02, 1.24, 0.022, 0.022, 6, m_brz)        # POS monitor stand
    gb_portals.add_box(bu0 + 0.40, bu0 + 0.48, vm_b + 0.16, vm_b + 0.50, 1.24, 1.50, m_scr)  # Glowing POS monitor
    gb_portals.add_cyl_z(um_b + 0.12, vm_b, 0.18, 0.66, 0.025, 0.025, 8, m_brz)              # Cashier stool post
    gb_portals.add_cyl_z(um_b + 0.12, vm_b, 0.14, 0.18, 0.22, 0.18, 10, m_brz)               # Stool base
    gb_portals.add_cyl_z(um_b + 0.12, vm_b, 0.66, 0.72, 0.18, 0.18, 12, m_exp)               # Stool seat
    gb_fix.add_box(um_b - 0.32, um_b + 0.32, vm_b - 0.10, vm_b + 0.10, 2.06, 2.12, m_led)    # Interior booth ceiling LED
    # Flat overhang roof fascia + packed CASHIER / EXIT BOOTH header plaque on West exit-lane face!
    gb_portals.add_box(bu0 - 0.14, bu1 + 0.14, bv0 - 0.14, bv1 + 0.14, 2.12, 2.48, m_wht)
    gb_portals.add_box(bu0 - 0.15, bu1 + 0.15, bv0 - 0.15, bv1 + 0.15, 2.48, 2.55, m_brz)
    gb_portals.add_sign_panel("u", bu0 - 0.14, bv0 + 0.10, bv1 - 0.10, 2.15, 2.45, -1,
                              M["Mat_Sign_ADAKiosk"], m_brz, depth=0.02, uv_rect=(0.51, 0.01, 0.99, 0.49))

    # 3. West (S. Grant St) Bay W01 2-Lane Portal (v in [G_VS[1]+COL_HW, G_VS[0]-COL_HW], u = U0, S02/S03!)
    gb_spand.add_box(U0, U_IN0, G_VS[1] + COL_HW, G_VS[0] - COL_HW, 3.69, 5.04, m_sp)
    add_hanging_clearance_bar("u", U0 + 0.08, G_VS[1] + 0.55, G_VS[0] - 0.55, 2.26, 3.69, -1)
    gb_portals.add_sign_panel("u", U0, G_VS[1] + 1.60, G_VS[0] - 1.60, 3.88, 4.86, -1,
                              M["Mat_Sign_Portal"], m_brz, depth=0.04, uv_rect=(0.01, 0.01, 0.49, 0.49))
    for bv in (G_VS[1] + 0.55, G_VS[0] - 0.55):
        gb_portals.add_cyl_z(U0 - 0.35, bv, Z_GROUND, Z_GROUND + 1.08, 0.085, 0.085, 10, m_yel)
    # White pedestrian steel pipe guardrails cleanly NORTH of Bay W01 vehicular apron (0 SAT!)
    for pv in (G_VS[0] + 0.12, G_VS[0] + 0.80, G_VS[0] + 1.48):
        gb_portals.add_cyl_z(U0 - 0.82, pv, 0.00, 1.02, 0.028, 0.028, 8, m_wht)
    gb_portals.add_box(U0 - 0.85, U0 - 0.79, G_VS[0] + 0.12, G_VS[0] + 1.48, 0.98, 1.04, m_wht)
    gb_portals.add_box(U0 - 0.85, U0 - 0.79, G_VS[0] + 0.12, G_VS[0] + 1.48, 0.52, 0.58, m_wht)

    # 4. West (S. Grant St) Bay W08 Lower-Level Ramp Portal (v in [G_VS[8]+COL_HW, G_VS[7]-COL_HW], u = U0, S04/S05!)
    add_hanging_clearance_bar("u", U0 + 0.08, G_VS[8] + 0.55, G_VS[7] - 0.55, 2.26,
                              lambda vv: deck_z("W", 1, vv) - 0.27, -1)
    for bv in (G_VS[8] + 0.55, G_VS[7] - 0.55):
        gb_portals.add_cyl_z(U0 - 0.35, bv, Z_GROUND, Z_GROUND + 1.08, 0.085, 0.085, 10, m_yel)

    # --------------------------------------------------------------------------
    # H. 8 CENTRAL SPINE ROOFTOP TWIN-HEAD CUTOFF LIGHT POLES ON DECK 8 (S06, S10, S13!)
    # --------------------------------------------------------------------------
    # Exact positions along spine: Y = -50, -40, -30, -10, +10, +30, +40, +50 m -> reaching +24.4..+26.1 m!
    for pv in (-50.0, -40.0, -30.0, -10.0, +10.0, +30.0, +40.0, +50.0):
        # Determine exact base Z on central spine wall or turnaround deck
        if abs(pv) >= 45.0:
            z_base = Z_TURN0 + 6 * H_STORY  # 19.20 m on turnaround deck!
            # Place concrete cylindrical base solidly on turnaround deck (u=0.0, clear of columns!)
            gb_fix.add_cyl_z(0.0, pv, z_base, z_base + 0.65, 0.26, 0.24, 10, m_col)
            z_pole0 = z_base + 0.65
        else:
            kw = 5 if pv > V_STEP_N else 6
            ke = 6 if pv > V_STEP_S else 5
            z_wall_top = max(deck_z("W", kw, pv), deck_z("E", ke, pv)) + 1.16  # On top of coping cap!
            gb_fix.add_box(-0.18, +0.18, pv - 0.18, pv + 0.18, z_wall_top, z_wall_top + 0.20, m_col)
            z_pole0 = z_wall_top + 0.20
        z_pole1 = z_pole0 + 4.90
        # Tapered dark-bronze steel pole shaft + crossarm cleanly ON TOP & BETWEEN shoebox heads (0 SAT!)
        gb_fix.add_cyl_z(0.0, pv, z_pole0, z_pole1, 0.095, 0.062, 8, m_brz)
        gb_fix.add_box(-0.42, +0.42, pv - 0.04, pv + 0.04, z_pole1, z_pole1 + 0.08, m_brz)
        for sx in (-1.0, +1.0):
            ua_h = sx * 0.42 if sx > 0 else sx * 0.96
            ub_h = sx * 0.96 if sx > 0 else sx * 0.42
            gb_fix.add_box(ua_h, ub_h, pv - 0.18, pv + 0.18, z_pole1 - 0.04, z_pole1 + 0.10, m_brz)
            gb_fix.add_box(ua_h + 0.04, ub_h - 0.04, pv - 0.14, pv + 0.14, z_pole1 - 0.06, z_pole1 - 0.04, m_pled)

    # --------------------------------------------------------------------------
    # I. FINALIZE ALL 9 SEMANTIC MESHES (100% PARENTED TO AssetRoot)
    # --------------------------------------------------------------------------
    gb_struct.finalize("PGW_Structure_ColumnsRibs", asset_col, root, mats)
    gb_spand.finalize("PGW_Exterior_SpandrelsWalls", asset_col, root, mats)
    gb_decks.finalize("PGW_Decks_DoubleHelix", asset_col, root, mats)
    gb_towers.finalize("PGW_Circulation_Towers", asset_col, root, mats)
    gb_glaze.finalize("PGW_Tower_Curtainwalls", asset_col, root, mats)
    gb_stairs.finalize("PGW_Tower_Stairs", asset_col, root, mats)
    gb_stripe.finalize("PGW_Deck_StripingStops", asset_col, root, mats)
    gb_portals.finalize("PGW_Portals_GatesSignage", asset_col, root, mats)
    gb_fix.finalize("PGW_Lighting_LifeSafety", asset_col, root, mats)

    # --------------------------------------------------------------------------
    # J. CAMERA-INVISIBLE NATIVE CYCLES AREA LIGHTS (WARM GARAGE & STAIRWELL GLOW)
    # --------------------------------------------------------------------------
    def add_area_light(name, u, v, z, energy, sx, sy, color=(1.0, 0.88, 0.70)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        lo = bpy.data.objects.new(name, ld)
        lo.location = uvz(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_diffuse = True
        asset_col.objects.link(lo)
        lo.parent = root

    # F02: Bright, evenly distributed broad soft AREA lighting along ALL covered parking decks (Decks 1..7),
    # crown crossovers, portals & SE cashier booth interior (matching bright concrete S08, ZERO charcoal tunnels!)
    for k in (1, 2, 3, 4, 5):
        for side, uu in [("W", -8.8), ("E", +8.8)]:
            for vv in (-44.0, -32.0, -20.0, -8.0, +4.0, +16.0, +28.0, +40.0):
                z_lt = deck_z(side, k, vv) - T_SLAB - 0.16
                add_area_light(f"PGW_Lt_D{k+2}_{side}_{int(vv)}", uu, vv, z_lt, 680.0, 3.8, 10.5, (1.0, 0.93, 0.82))
        # Central crown E-W crossover fill light
        z_cr = Z_TURN0 + k * H_STORY + 1.524 - T_SLAB - 0.16
        add_area_light(f"PGW_Lt_Crown_D{k+2}", 0.0, 0.0, z_cr, 620.0, 6.0, 4.5, (1.0, 0.93, 0.82))
    # Ground Level 1 (k=0) full-bay covered lighting under the West ADA & East Exit soffits (F02 zero dark tunnels!)
    for vv_g in (0.0, +10.0, +20.0, +30.0, +40.0):
        z_lt_w = deck_z("W", 0, vv_g) - T_SLAB - 0.14
        add_area_light(f"PGW_Lt_D1_W_{int(vv_g)}", -8.8, vv_g, z_lt_w, 680.0, 3.8, 9.5, (1.0, 0.93, 0.82))
    for vv_g in (-40.0, -30.0, -20.0, -10.0, 0.0):
        z_lt_e = deck_z("E", 0, vv_g) - T_SLAB - 0.14
        add_area_light(f"PGW_Lt_D1_E_{int(vv_g)}", +8.8, vv_g, z_lt_e, 680.0, 3.8, 9.5, (1.0, 0.93, 0.82))
    # Ground portal, ADA zone, SE Cashier Booth interior & T1/T2/T3 elevator/stairwell lights
    add_area_light("PGW_Lt_SouthEnter", -7.8, -54.0, 3.20, 680.0, 4.0, 6.0, (1.0, 0.93, 0.82))
    add_area_light("PGW_Lt_SouthExit", +10.6, -54.0, 3.20, 720.0, 5.0, 6.0, (1.0, 0.93, 0.82))
    add_area_light("PGW_Lt_WestW01", -11.5, +53.0, 3.20, 680.0, 5.0, 5.5, (1.0, 0.93, 0.82))
    add_area_light("PGW_Lt_WestW01_ADA", -11.5, +44.5, 3.20, 580.0, 4.5, 7.0, (1.0, 0.93, 0.82))
    add_area_light("PGW_Lt_SE_Booth", 16.10, -59.50, 1.98, 140.0, 0.9, 0.7, (1.0, 0.92, 0.78))
    for k_t in range(7):
        add_area_light(f"PGW_Lt_T2_L{k_t+1}", -14.7, 58.1, t2_stories[k_t] + 2.55, 220.0, 1.5, 0.8, (1.0, 0.86, 0.62))
        add_area_light(f"PGW_Lt_T1_L{k_t+1}", -19.0, 0.4, t1_stories[k_t] + 2.40, 260.0, 1.2, 1.2, (1.0, 0.76, 0.42))
        add_area_light(f"PGW_Lt_T3_L{k_t+1}", -14.8, -58.8, t3_stories[k_t] + 2.40, 240.0, 1.2, 1.2, (1.0, 0.76, 0.42))

    # All 7 textures are already packed with portable //textures/<name> paths in add_img_mat()!
    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()
        rel_p = f"//textures/{os.path.basename(img.name)}"
        img.filepath = rel_p
        for pf in img.packed_files:
            pf.filepath = rel_p
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # Save .blend (no .blend1 backup clutter)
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
    build_pgw()
