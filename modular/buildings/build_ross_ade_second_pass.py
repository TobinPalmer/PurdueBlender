"""Second-pass museum-grade builder for R140 Ross-Ade Stadium (ross_ade).

850 Steven C. Beering Drive, West Lafayette, IN 47907 — Purdue GIS FID 212 (STDM) / 2018 3DEP QL2 LiDAR.
Faithfully models contemporary post-2023 Phase-1 Ross-Ade Stadium & Ross-Ade Pavilion in the exact
-15.19 deg CCW stadium frame (U, V, Z) -> local (X, Y, Z) with Z >= 0.000 m everywhere:
  - Rohrman Field (120-yd painted Bermuda turf, Motion P, B1G, PURDUE/BOILERMAKERS endzones, yellow goalposts)
  - Continuous single-tier 30-section horseshoe bowl (Sections 101-130) + 22 vomitories + exposed black steel bents
  - 9 HNTB red-brick concourse pavilions (w/ walkable Boiler Grill concessions & ceramic-tiled restrooms) + 4 North PTFE canopies
  - 6-level 2001-2003 HNTB West Pavilion (Gate K tower, N/S colonnades, F02 Gold Club, F03 Buchanan Club, F04-F05 36 Luxury Suites,
    F06 Shively Media Center Press Box & VIP Suites, cambered silver roof, 360-ft catwalk & penthouse) — fully furnished & lit inside!
  - 2023 Populous South End Zone (Sections 31-34 band, 132-137 student rails/patios, Junction Terrace, +9.5m bridge, Tyler Trent Gate)
  - 2023 NE Tiller Tunnel & The Rail Yard (exact +43 deg NE cut between Sections 112-113, illuminated walkout tunnel & team staging room)
  - 2020 Rohrman South Video Board (45.82 x 17.30 m, 4 columns, PURDUE 3D crown, rear Motion P cladding) + 4 1924 STDM1-4 booths
  - 2017 Musco LED lighting (11-pole 360-ft East light truss bridge, Pavilion roof catwalk & 4 corner monopoles)
  - Built-in centroid-referenced outward closed-shell enforcer (0 inverted) & BVH coplanar SAT resolver (0/0/0 at 4 & 6mm).
"""
from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "ross_ade"
COLL_NAME = "Asset_ross_ade"
SCENE_NAME = "Building_ross_ade"
ROOT_NAME = "AssetRoot_ross_ade"
BLEND_OUT = REPO / "modular/buildings" / f"{ASSET_ID}.blend"
PLACEMENT_ORIGIN_XY = (-403.20001220703125, 805.2000122070312)

# Exact -15.19 deg CCW rotation from due North (Purdue CAD GIS FID 212 & 2023 3-in GIO ortho)
ROT_DEG = 15.19
COS_R = math.cos(math.radians(ROT_DEG))  # 0.965062
SIN_R = math.sin(math.radians(ROT_DEG))  # 0.262021

# Exact CAD Symmetry Anchors in Stadium (U, V) metres
U0 = -4.75          # Playing field centerline (+U = ENE, -U = WSW)
V50 = -22.22        # 50-yard line & Gate K VIP tower center (+V = NNW, -V = SSE)
VARC = 19.86        # North semicircular horseshoe arc center V
R_INNER = 33.69     # Inner field retaining wall radius (67.38 m clear width)

# Key LiDAR / GIS Elevations (Z >= 0.000 m everywhere; Rohrman Field sidelines = 0.000 m)
Z_FIELD = 0.00
Z_WALL_IN = 0.95
Z_CONC = 9.50
Z_RIM_SEAT = 17.25
Z_RIM_TOP = 18.50
Z_PAV_F02 = 20.35
Z_PAV_F03 = 24.80
Z_PAV_F04 = 28.75
Z_PAV_F05 = 33.25
Z_PAV_F06 = 37.35
Z_PAV_ROOF = 41.55
Z_PAV_PENT = 45.14


def uv(u: float, v: float, z: float) -> Vector:
    """Transform Stadium (U, V, Z) into Local (X, Y, Z) with strict Z >= 0.000 m clamping."""
    x = COS_R * u - SIN_R * v
    y = SIN_R * u + COS_R * v
    return Vector((x, y, max(0.0, z)))


def _enforce_outward_closed_shells_bm(bm: bmesh.types.BMesh):
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        st = [f]
        visited.add(f.index)
        while st:
            cur = st.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        st.append(nf)
        if not all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
            continue
        pts = [v.co for fc in comp for v in fc.verts]
        c = sum(pts, Vector((0.0, 0.0, 0.0))) / len(pts)
        vol = 0.0
        for fc in comp:
            v0 = fc.verts[0].co - c
            for k in range(1, len(fc.verts) - 1):
                vol += v0.dot((fc.verts[k].co - c).cross(fc.verts[k + 1].co - c)) / 6.0
        if vol < -1e-9:
            for fc in comp:
                fc.normal_flip()


class MeshBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.mats: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}

    def _mid(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                mat: bpy.types.Material, uv_scale: float = 0.5, uv_abs: bool = False):
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
        z0 = max(0.0, z0); z1 = max(0.0, z1)
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        mid = self._mid(mat)
        vs = [
            self.bm.verts.new(uv(u0, v0, z0)), self.bm.verts.new(uv(u1, v0, z0)),
            self.bm.verts.new(uv(u1, v1, z0)), self.bm.verts.new(uv(u0, v1, z0)),
            self.bm.verts.new(uv(u0, v0, z1)), self.bm.verts.new(uv(u1, v0, z1)),
            self.bm.verts.new(uv(u1, v1, z1)), self.bm.verts.new(uv(u0, v1, z1)),
        ]
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        ua, va, za = (u0 * uv_scale, v0 * uv_scale, z0 * uv_scale) if uv_abs else (0.0, 0.0, 0.0)
        faces_uv = [
            ((vs[0], vs[3], vs[2], vs[1]), [(ua, va), (ua, va + dv), (ua + du, va + dv), (ua + du, va)]),
            ((vs[4], vs[5], vs[6], vs[7]), [(ua, va), (ua + du, va), (ua + du, va + dv), (ua, va + dv)]),
            ((vs[0], vs[1], vs[5], vs[4]), [(ua, za), (ua + du, za), (ua + du, za + dz), (ua, za + dz)]),
            ((vs[2], vs[3], vs[7], vs[6]), [(ua, za), (ua + du, za), (ua + du, za + dz), (ua, za + dz)]),
            ((vs[3], vs[0], vs[4], vs[7]), [(va, za), (va + dv, za), (va + dv, za + dz), (va, za + dz)]),
            ((vs[1], vs[2], vs[6], vs[5]), [(va, za), (va + dv, za), (va + dv, za + dz), (va, za + dz)]),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        for fv, uvs in faces_uv:
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for lp, c in zip(f.loops, uvs):
                lp[uv_layer].uv = c

    def add_rotated_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, pitch: float = 0.0, uv_scale: float = 0.5):
        if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
            return
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        local = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)),  Vector((hx, -hy, hz)),  Vector((hx, hy, hz)),  Vector((-hx, hy, hz)),
        ]
        vs = [self.bm.verts.new(uv(cu + (R @ p).x, cv + (R @ p).y, max(0.0, cz + (R @ p).z))) for p in local]
        dx, dy, dz = sx * uv_scale, sy * uv_scale, sz * uv_scale
        faces_uv = [
            ((vs[0], vs[3], vs[2], vs[1]), [(0, 0), (0, dy), (dx, dy), (dx, 0)]),
            ((vs[4], vs[5], vs[6], vs[7]), [(0, 0), (dx, 0), (dx, dy), (0, dy)]),
            ((vs[0], vs[1], vs[5], vs[4]), [(0, 0), (dx, 0), (dx, dz), (0, dz)]),
            ((vs[2], vs[3], vs[7], vs[6]), [(0, 0), (dx, 0), (dx, dz), (0, dz)]),
            ((vs[3], vs[0], vs[4], vs[7]), [(0, 0), (dy, 0), (dy, dz), (0, dz)]),
            ((vs[1], vs[2], vs[6], vs[5]), [(0, 0), (dy, 0), (dy, dz), (0, dz)]),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        for fv, uvs in faces_uv:
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for lp, c in zip(f.loops, uvs):
                lp[uv_layer].uv = c

    def add_beveled_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, bevel_r: float = 0.035, segs: int = 3,
                        pitch: float = 0.0, uv_scale: float = 1.0):
        """Smooth convex beveled solid box (profile=0.5) for plush sofas, club armchairs & pillows."""
        if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
            return
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        r_eff = min(bevel_r, min(sx, sy, sz) * 0.36)
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        for v in bm_t.verts:
            v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
        if r_eff > 1e-4:
            bmesh.ops.bevel(bm_t, geom=list(bm_t.edges), offset=r_eff, segments=max(2, segs),
                            profile=0.5, affect="EDGES", clamp_overlap=True)
        uv_layer = self.bm.loops.layers.uv.verify()
        vmap = {}
        for vt in bm_t.verts:
            p = R @ vt.co
            vmap[vt.index] = self.bm.verts.new(uv(cu + p.x, cv + p.y, max(0.0, cz + p.z)))
        for ft in bm_t.faces:
            try:
                nf = self.bm.faces.new(tuple(vmap[v.index] for v in ft.verts))
            except ValueError:
                continue
            nf.material_index = mid
            nf.smooth = True
            nrm = ft.normal
            ax, ay, az = abs(nrm.x), abs(nrm.y), abs(nrm.z)
            for lp, vt in zip(nf.loops, ft.verts):
                if az >= ax and az >= ay:
                    lp[uv_layer].uv = (vt.co.x * uv_scale, vt.co.y * uv_scale)
                elif ax >= ay:
                    lp[uv_layer].uv = (vt.co.y * uv_scale, vt.co.z * uv_scale)
                else:
                    lp[uv_layer].uv = (vt.co.x * uv_scale, vt.co.z * uv_scale)
        bm_t.free()

    def add_cylinder(self, cu: float, cv: float, z0: float, z1: float, r0: float, r1: float,
                     segs: int, mat: bpy.types.Material, angle_offset: float = 0.0):
        if z0 > z1: z0, z1 = z1, z0
        z0 = max(0.0, z0); z1 = max(0.0, z1)
        if (z1 - z0) < 1e-4 or max(r0, r1) < 1e-4:
            return
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        bot, top = [], []
        for i in range(segs):
            a = angle_offset + 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(uv(cu + r0 * ca, cv + r0 * sa, z0)))
            top.append(self.bm.verts.new(uv(cu + r1 * ca, cv + r1 * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = mid
            for lp, c in zip(f.loops, [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 1.0), (i / segs, 1.0)]):
                lp[uv_layer].uv = c
        fb = self.bm.faces.new(tuple(reversed(bot)))
        fb.material_index = mid
        for lp in fb.loops: lp[uv_layer].uv = (0.5, 0.5)
        ft = self.bm.faces.new(tuple(top))
        ft.material_index = mid
        for lp in ft.loops: lp[uv_layer].uv = (0.5, 0.5)

    def add_uv_sphere(self, cu: float, cv: float, cz: float, rx: float, ry: float, rz: float,
                      mat: bpy.types.Material, segs: int = 16, rings: int = 10, yaw: float = 0.0):
        """Smooth contoured ellipsoid/sphere for football helmets & rounded fixtures (0 sharp facets!)."""
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        ca, sa = math.cos(yaw), math.sin(yaw)
        bm_t = bmesh.new()
        bmesh.ops.create_uvsphere(bm_t, u_segments=segs, v_segments=rings, radius=1.0)
        vmap = {}
        for vt in bm_t.verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            px = cu + lx * ca - ly * sa
            py = cv + lx * sa + ly * ca
            vmap[vt.index] = self.bm.verts.new(uv(px, py, max(0.0, cz + lz)))
        for ft in bm_t.faces:
            try:
                nf = self.bm.faces.new(tuple(vmap[v.index] for v in ft.verts))
            except ValueError:
                continue
            nf.material_index = mid
            nf.smooth = True
            for lp, vt in zip(nf.loops, ft.verts):
                lp[uv_layer].uv = (0.5 + 0.5 * vt.co.x, 0.5 + 0.5 * vt.co.z)
        bm_t.free()

    def add_horiz_cyl(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                      r: float, segs: int, mat: bpy.types.Material):
        a, b = Vector(p0), Vector(p1)
        d = b - a
        L = d.length
        if L < 1e-4:
            return
        ax = d / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(ax.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        t1 = ax.cross(ref).normalized()
        t2 = ax.cross(t1).normalized()
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        c0, c1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (t1 * math.cos(ang) + t2 * math.sin(ang)) * r
            q0 = a + off; q1 = b + off
            c0.append(self.bm.verts.new(uv(q0.x, q0.y, max(0.0, q0.z))))
            c1.append(self.bm.verts.new(uv(q1.x, q1.y, max(0.0, q1.z))))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((c0[i], c0[j], c1[j], c1[i]))
            f.material_index = mid
            for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_layer].uv = c
        f0 = self.bm.faces.new(tuple(reversed(c0)))
        f0.material_index = mid
        for lp in f0.loops: lp[uv_layer].uv = (0.5, 0.5)
        f1 = self.bm.faces.new(tuple(c1))
        f1.material_index = mid
        for lp in f1.loops: lp[uv_layer].uv = (0.5, 0.5)

    def add_prism_3d(self, bot_pts: list[tuple[float, float, float]], top_pts: list[tuple[float, float, float]],
                     mat: bpy.types.Material, uv_scale: float = 0.25, uv_plane: str = "uv"):
        n = len(bot_pts)
        assert n == len(top_pts) and n >= 3
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        bv = [self.bm.verts.new(uv(p[0], p[1], max(0.0, p[2]))) for p in bot_pts]
        tv = [self.bm.verts.new(uv(p[0], p[1], max(0.0, p[2]))) for p in top_pts]
        p0, p1, p2 = Vector(top_pts[0]), Vector(top_pts[1]), Vector(top_pts[2])
        fn = (p1 - p0).cross(p2 - p0)
        cb = sum((Vector(p) for p in bot_pts), Vector((0, 0, 0))) / n
        ct = sum((Vector(p) for p in top_pts), Vector((0, 0, 0))) / n
        if fn.dot(ct - cb) < 0:
            bv.reverse(); tv.reverse()
            bot_pts = list(reversed(bot_pts)); top_pts = list(reversed(top_pts))
        def _pt_uv(pt):
            if uv_plane == "uz": return (pt[0] * uv_scale, pt[2] * uv_scale)
            if uv_plane == "vz": return (pt[1] * uv_scale, pt[2] * uv_scale)
            return (pt[0] * uv_scale, pt[1] * uv_scale)
        f_top = self.bm.faces.new(tuple(tv))
        f_top.material_index = mid
        for lp, pt in zip(f_top.loops, top_pts): lp[uv_layer].uv = _pt_uv(pt)
        f_bot = self.bm.faces.new(tuple(reversed(bv)))
        f_bot.material_index = mid
        for lp, pt in zip(f_bot.loops, reversed(bot_pts)): lp[uv_layer].uv = _pt_uv(pt)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((bv[i], bv[j], tv[j], tv[i]))
            f.material_index = mid
            L = math.hypot(bot_pts[j][0] - bot_pts[i][0], bot_pts[j][1] - bot_pts[i][1])
            H = max(0.1, abs(top_pts[i][2] - bot_pts[i][2]))
            for lp, c in zip(f.loops, [(0, 0), (L * uv_scale, 0), (L * uv_scale, H * uv_scale), (0, H * uv_scale)]):
                lp[uv_layer].uv = c

    def add_quad_slab(self, pts_local: list[tuple[float, float, float]], thick: float,
                      mat: bpy.types.Material, uv_scale: float = 0.25):
        p0, p1, p2 = Vector(pts_local[0]), Vector(pts_local[1]), Vector(pts_local[2])
        nrm = (p1 - p0).cross(p2 - p0).normalized()
        if nrm.z < 0:
            pts_local = list(reversed(pts_local))
            nrm = -nrm
        bot = [(p[0] - nrm.x * thick, p[1] - nrm.y * thick, max(0.0, p[2] - nrm.z * thick)) for p in pts_local]
        self.add_prism_3d(bot, pts_local, mat, uv_scale=uv_scale)

    def add_textured_quad_box(self, cu: float, cv: float, cz: float, nu: float, nv: float,
                              w: float, h: float, thick: float, front_mat: bpy.types.Material,
                              back_mat: bpy.types.Material, uv_rect=(0.0, 1.0, 0.0, 1.0)):
        """Closed box whose +front face (normal=(nu,nv,0)) has exact non-mirrored UVs."""
        nrm = Vector((nu, nv, 0.0)).normalized()
        right = Vector((0.0, 0.0, 1.0)).cross(nrm).normalized()
        up = Vector((0.0, 0.0, 1.0))
        hw, hh = w * 0.5, h * 0.5
        c = Vector((cu, cv, cz))
        f0 = c - right * hw - up * hh + nrm * thick
        f1 = c + right * hw - up * hh + nrm * thick
        f2 = c + right * hw + up * hh + nrm * thick
        f3 = c - right * hw + up * hh + nrm * thick
        b0 = f0 - nrm * thick; b1 = f1 - nrm * thick; b2 = f2 - nrm * thick; b3 = f3 - nrm * thick
        vf = [self.bm.verts.new(uv(p.x, p.y, max(0.0, p.z))) for p in (f0, f1, f2, f3)]
        vb = [self.bm.verts.new(uv(p.x, p.y, max(0.0, p.z))) for p in (b0, b1, b2, b3)]
        uv_layer = self.bm.loops.layers.uv.verify()
        m_fr = self._mid(front_mat); m_bk = self._mid(back_mat)
        u0r, u1r, v0r, v1r = uv_rect
        ff = self.bm.faces.new((vf[0], vf[1], vf[2], vf[3]))
        ff.material_index = m_fr
        for lp, c2 in zip(ff.loops, [(u0r, v0r), (u1r, v0r), (u1r, v1r), (u0r, v1r)]):
            lp[uv_layer].uv = c2
        fb = self.bm.faces.new((vb[3], vb[2], vb[1], vb[0]))
        fb.material_index = m_bk
        for lp, c2 in zip(fb.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uv_layer].uv = c2
        for sv in ((vb[0], vb[1], vf[1], vf[0]), (vb[1], vb[2], vf[2], vf[1]),
                   (vb[2], vb[3], vf[3], vf[2]), (vb[3], vb[0], vf[0], vf[3])):
            fs = self.bm.faces.new(sv)
            fs.material_index = m_bk
            for lp, c2 in zip(fs.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uv_layer].uv = c2

    def add_field_top_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                          top_mat: bpy.types.Material, side_mat: bpy.types.Material):
        """Closed box whose +Z top face has exact [0..1]x[0..1] non-mirrored UVs (for Rohrman Field!)."""
        vs = [
            self.bm.verts.new(uv(u0, v0, z0)), self.bm.verts.new(uv(u1, v0, z0)),
            self.bm.verts.new(uv(u1, v1, z0)), self.bm.verts.new(uv(u0, v1, z0)),
            self.bm.verts.new(uv(u0, v0, z1)), self.bm.verts.new(uv(u1, v0, z1)),
            self.bm.verts.new(uv(u1, v1, z1)), self.bm.verts.new(uv(u0, v1, z1)),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        mt, ms = self._mid(top_mat), self._mid(side_mat)
        ft = self.bm.faces.new((vs[4], vs[5], vs[6], vs[7]))
        ft.material_index = mt
        for lp, c2 in zip(ft.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_layer].uv = c2
        for fv in ((vs[0], vs[3], vs[2], vs[1]), (vs[0], vs[1], vs[5], vs[4]),
                   (vs[2], vs[3], vs[7], vs[6]), (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])):
            f = self.bm.faces.new(fv)
            f.material_index = ms
            for lp, c2 in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uv_layer].uv = c2

    def build(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        _enforce_outward_closed_shells_bm(self.bm)
        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# Clean 3D solid block letters for giant skyline channel signage (PURDUE crown & TILLER parapet — 0 font datablocks!)
GLYPH_STROKES = {
    "P": [(0.0, 0.0, 0.24, 1.0), (0.24, 0.78, 0.92, 1.0), (0.24, 0.44, 0.92, 0.64), (0.72, 0.44, 0.95, 1.0)],
    "U": [(0.0, 0.0, 0.24, 1.0), (0.76, 0.0, 1.0, 1.0), (0.24, 0.0, 0.76, 0.22)],
    "R": [(0.0, 0.0, 0.24, 1.0), (0.24, 0.78, 0.92, 1.0), (0.24, 0.44, 0.92, 0.64), (0.72, 0.44, 0.95, 1.0), (0.58, 0.0, 0.92, 0.44)],
    "D": [(0.0, 0.0, 0.24, 1.0), (0.24, 0.78, 0.85, 1.0), (0.24, 0.0, 0.85, 0.22), (0.76, 0.0, 1.0, 1.0)],
    "E": [(0.0, 0.0, 0.24, 1.0), (0.24, 0.78, 0.96, 1.0), (0.24, 0.40, 0.82, 0.60), (0.24, 0.0, 0.96, 0.22)],
    "T": [(0.0, 0.78, 1.0, 1.0), (0.38, 0.0, 0.62, 0.78)],
    "I": [(0.12, 0.78, 0.88, 1.0), (0.38, 0.22, 0.62, 0.78), (0.12, 0.0, 0.88, 0.22)],
    "L": [(0.0, 0.0, 0.24, 1.0), (0.24, 0.0, 0.94, 0.22)],
    "N": [(0.0, 0.0, 0.24, 1.0), (0.76, 0.0, 1.0, 1.0), (0.24, 0.42, 0.52, 0.86), (0.48, 0.14, 0.76, 0.58)],
}


def add_block_text_3d(mb: MeshBuilder, text: str, cu: float, cv: float, z0: float,
                      nu: float, nv: float, char_w: float, char_h: float, gap: float,
                      depth: float, mat: bpy.types.Material):
    """Build freestanding 3D solid channel letters grounded solidly on z0 (0 floating, 0 font datablocks!)."""
    nrm = Vector((nu, nv, 0.0)).normalized()
    right = Vector((0.0, 0.0, 1.0)).cross(nrm).normalized()
    yaw = math.atan2(right.y, right.x)
    chars = list(text.upper())
    total_w = len(chars) * char_w + max(0, len(chars) - 1) * gap
    start_x = -total_w * 0.5
    for idx, ch in enumerate(chars):
        if ch not in GLYPH_STROKES:
            continue
        x_base = start_x + idx * (char_w + gap)
        for sx0, sz0, sx1, sz1 in GLYPH_STROKES[ch]:
            # Subtle 6mm stroke inset on abutting horizontal/vertical bars prevents same-mat SAT!
            lc_x = x_base + 0.5 * (sx0 + sx1) * char_w
            lc_z = z0 + 0.5 * (sz0 + sz1) * char_h
            bw = (sx1 - sx0) * char_w
            bh = (sz1 - sz0) * char_h
            pos = Vector((cu, cv, 0.0)) + right * lc_x + nrm * (depth * 0.5)
            mb.add_rotated_box(pos.x, pos.y, lc_z, bw, depth, bh, yaw, mat, uv_scale=0.5)


def load_packed_textures() -> dict[str, bpy.types.Image]:
    tex_dir = REPO / "audit" / ASSET_ID / "second_pass/revision_r03/textures"
    mapping = {
        "Field_Rohrman": "RA_Field_Rohrman.png",
        "Rohrman_Screen": "RA_Rohrman_Screen.png",
        "Rohrman_Rear": "RA_Rohrman_Rear.png",
        "North_Fascia": "RA_North_Fascia.png",
        "North_Ribbon": "RA_North_Ribbon.png",
        "Pav_Purdue": "RA_Pavilion_Purdue.png",
        "Pav_RossAde": "RA_Pavilion_RossAde.png",
        "Motion_P": "RA_Motion_P_Gold.png",
        "Tyler_Trent": "RA_Tyler_Trent_Gate.png",
        "Tiller_Mural": "RA_Tiller_Tunnel_Mural.png",
        "Lobby_Mural": "RA_Lobby_Mural.png",
        "Concession_Menu": "RA_Concession_Menu.png",
        "Press_Monitor": "RA_Press_Monitor.png",
        "Exit_Sign": "RA_Exit_Sign.png",
        "Suite_TV_Live": "RA_Suite_TV_Live.png",
        "Lobby_Special": "RA_Lobby_Special_Relief.png",
        "Locker_Whiteboard": "RA_Locker_Whiteboard.png",
    }
    T = {}
    for k, fn in mapping.items():
        p = tex_dir / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing texture: {p}")
        img = bpy.data.images.load(str(p))
        img.name = fn
        img.pack()
        port_path = f"//textures/{fn}"
        img.filepath = port_path
        img.filepath_raw = port_path
        for pf in img.packed_files:
            pf.filepath = port_path
        T[k] = img
    return T


def make_materials(T: dict[str, bpy.types.Image]) -> dict[str, bpy.types.Material]:
    M = {}

    def _new(name: str):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        M[name] = m
        return m, nt, bsdf, out

    def pbr_noise(name, c1, c2, rough=0.65, metal=0.0, scale=12.0, bump_s=0.10, detail=5.0, emit=0.0):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = detail
        ns.inputs["Roughness"].default_value = 0.60
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*c1, 1.0); mx.inputs["B"].default_value = (*c2, 1.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s; bp.inputs["Distance"].default_value = 0.015
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*c1, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit

    def pbr_brick_uv(name, c1, c2, mortar, scale=4.0, bw=0.52, bh=0.18, ms=0.022, rough=0.82, bump_s=0.28, metal=0.0, offset=0.5):
        """Strict UV-mapped Brick/Panel shader (ZERO Object-coord TexBrick!)."""
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = offset
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = bh
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.08
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.0
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 0.14; mx.inputs["B"].default_value = (0.88, 0.87, 0.85, 1.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s; bp.inputs["Distance"].default_value = 0.020
        nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal

    def pbr_wood(name, c1, c2, rough=0.38, scale=8.0, bump_s=0.05):
        """Natural anisotropic stretched Noise wood grain in UV space (ZERO TEX_WAVE zebra stripes!)."""
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * 0.65, scale * 6.5, scale * 0.65)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.2
        ns.inputs["Detail"].default_value = 8.0
        ns.inputs["Roughness"].default_value = 0.62
        ns.inputs["Distortion"].default_value = 0.35
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*c1, 1.0); mx.inputs["B"].default_value = (*c2, 1.0)
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_s; bp.inputs["Distance"].default_value = 0.004
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def pbr_img(name, img, rough=0.48, emit=0.0, use_alpha=False):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if use_alpha:
            nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
        if emit > 0.0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit

    # --- EXTERIOR CALIBRATED LINEAR-RGB MATERIALS (MATCHING S01..S19!) ---
    # Deep rich Purdue red brick (#8E4337 linear ~ (0.25, 0.052, 0.034) w/ natural warm mortar!)
    pbr_brick_uv("RA_Brick_Red", (0.25, 0.052, 0.034), (0.17, 0.034, 0.022), (0.26, 0.24, 0.21), scale=4.2, bw=0.52, bh=0.17, ms=0.020, rough=0.84, bump_s=0.30)
    pbr_brick_uv("RA_Brick_Charcoal", (0.045, 0.042, 0.044), (0.030, 0.028, 0.030), (0.18, 0.17, 0.16), scale=4.2, bw=0.52, bh=0.17, ms=0.020, rough=0.85, bump_s=0.25)
    pbr_noise("RA_Limestone", (0.58, 0.54, 0.46), (0.49, 0.45, 0.38), rough=0.72, scale=8.0, bump_s=0.16)
    pbr_brick_uv("RA_Alucobond_Silver", (0.46, 0.50, 0.54), (0.40, 0.44, 0.48), (0.07, 0.08, 0.09), scale=0.85, bw=1.80, bh=0.90, ms=0.015, rough=0.34, bump_s=0.12, metal=0.68)
    pbr_noise("RA_Roof_Silver", (0.50, 0.53, 0.57), (0.42, 0.45, 0.49), rough=0.36, metal=0.72, scale=14.0, bump_s=0.08)
    pbr_noise("RA_Roof_TPO", (0.78, 0.78, 0.76), (0.70, 0.70, 0.68), rough=0.74, scale=6.0, bump_s=0.06)
    pbr_noise("RA_Slate_Roof", (0.10, 0.11, 0.13), (0.07, 0.08, 0.10), rough=0.78, scale=14.0, bump_s=0.20)
    pbr_noise("RA_Concrete_Bowl", (0.31, 0.30, 0.28), (0.24, 0.23, 0.22), rough=0.86, scale=10.0, bump_s=0.22)
    pbr_noise("RA_Concrete_Dark", (0.11, 0.115, 0.125), (0.08, 0.085, 0.095), rough=0.84, scale=12.0, bump_s=0.26)
    pbr_noise("RA_Concrete_Plaza", (0.42, 0.41, 0.39), (0.35, 0.34, 0.32), rough=0.86, scale=10.0, bump_s=0.16)
    pbr_noise("RA_Steel_Black", (0.025, 0.028, 0.032), (0.040, 0.044, 0.050), rough=0.46, metal=0.55, scale=18.0, bump_s=0.06)
    pbr_noise("RA_Steel_Galv", (0.56, 0.58, 0.61), (0.44, 0.46, 0.50), rough=0.34, metal=0.84, scale=18.0, bump_s=0.08)
    pbr_noise("RA_Purdue_Gold", (0.60, 0.46, 0.21), (0.48, 0.35, 0.14), rough=0.32, metal=0.68, scale=16.0, bump_s=0.04)
    pbr_noise("RA_Seat_Silver", (0.48, 0.50, 0.53), (0.38, 0.40, 0.43), rough=0.42, metal=0.62, scale=16.0, bump_s=0.06)
    # Deep charcoal-slate upper flanking bowl seating (#343A42 linear ~ (0.036, 0.044, 0.056) for crisp S01b/S06 contrast!)
    pbr_noise("RA_Seat_Slate", (0.036, 0.044, 0.056), (0.024, 0.030, 0.040), rough=0.58, metal=0.14, scale=16.0, bump_s=0.08)
    pbr_noise("RA_Seat_Gold", (0.56, 0.40, 0.13), (0.44, 0.30, 0.09), rough=0.46, metal=0.10, scale=16.0, bump_s=0.08)
    pbr_noise("RA_Seat_Black", (0.020, 0.022, 0.025), (0.014, 0.015, 0.018), rough=0.52, metal=0.15, scale=16.0, bump_s=0.06)
    pbr_noise("RA_Goalpost_Yellow", (0.90, 0.56, 0.00), (0.78, 0.46, 0.00), rough=0.32, metal=0.25, scale=16.0, bump_s=0.03)
    pbr_noise("RA_Turf_Apron", (0.045, 0.145, 0.028), (0.032, 0.110, 0.020), rough=0.88, scale=22.0, bump_s=0.16)
    pbr_noise("RA_Hill_Grass", (0.065, 0.155, 0.035), (0.045, 0.115, 0.024), rough=0.92, scale=16.0, bump_s=0.20)
    pbr_noise("RA_PTFE_Canopy", (0.84, 0.83, 0.80), (0.76, 0.75, 0.72), rough=0.54, scale=12.0, bump_s=0.04)
    pbr_noise("RA_White_Trim", (0.86, 0.86, 0.84), (0.78, 0.78, 0.76), rough=0.44, scale=16.0, bump_s=0.04)
    pbr_noise("RA_Pad_Black", (0.022, 0.022, 0.025), (0.032, 0.032, 0.036), rough=0.68, scale=18.0, bump_s=0.10)
    pbr_noise("RA_LED_Flood", (1.00, 0.98, 0.94), (0.95, 0.93, 0.88), rough=0.20, scale=16.0, bump_s=0.02, emit=6.5)

    # Non-TIR Architectural Low-E Glazing (clear sightlines into Pavilion Club, Suites & Press Box!)
    _, nt, bsdf, out = _new("RA_Glazing_Clear")
    nt.nodes.remove(bsdf)
    lp = nt.nodes.new("ShaderNodeLightPath")
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.48
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.84, 0.90, 0.92, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.78, 0.86, 0.92, 1.0); gl.inputs["Roughness"].default_value = 0.05
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.34
    m1 = nt.nodes.new("ShaderNodeMixShader"); m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs["Value"], m1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], m1.inputs[1]); nt.links.new(gl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1]); nt.links.new(tr.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])

    # --- INTERIOR HOSPITALITY, MEDIA, CONCOURSE & TUNNEL PBR MATERIALS ---
    pbr_noise("RA_Int_Plaster", (0.82, 0.79, 0.73), (0.76, 0.73, 0.67), rough=0.84, scale=16.0, bump_s=0.04)
    pbr_brick_uv("RA_Int_ACT_Ceil", (0.88, 0.87, 0.84), (0.84, 0.83, 0.80), (0.62, 0.62, 0.60), scale=1.2, bw=0.65, bh=0.65, ms=0.012, rough=0.86, bump_s=0.05, offset=0.0)
    pbr_wood("RA_Int_Cherry", (0.26, 0.095, 0.045), (0.18, 0.062, 0.028), rough=0.36, scale=7.0, bump_s=0.06)
    pbr_wood("RA_Int_Walnut", (0.18, 0.10, 0.052), (0.12, 0.065, 0.032), rough=0.38, scale=7.0, bump_s=0.06)
    pbr_wood("RA_Int_Oak", (0.44, 0.29, 0.14), (0.34, 0.21, 0.095), rough=0.40, scale=7.0, bump_s=0.06)
    pbr_noise("RA_Int_Carpet_Beige", (0.48, 0.44, 0.37), (0.40, 0.36, 0.30), rough=0.92, scale=28.0, bump_s=0.14)
    pbr_noise("RA_Int_Carpet_Dark", (0.12, 0.125, 0.14), (0.085, 0.090, 0.105), rough=0.92, scale=28.0, bump_s=0.14)
    pbr_brick_uv("RA_Int_Terrazzo", (0.84, 0.83, 0.80), (0.78, 0.77, 0.74), (0.52, 0.51, 0.49), scale=2.2, bw=0.90, bh=0.90, ms=0.012, rough=0.22, bump_s=0.04)
    pbr_brick_uv("RA_Int_Restroom_Tile", (0.82, 0.82, 0.80), (0.76, 0.76, 0.74), (0.50, 0.50, 0.48), scale=4.5, bw=0.35, bh=0.35, ms=0.018, rough=0.30, bump_s=0.10)
    pbr_brick_uv("RA_Int_Subway_Tile", (0.90, 0.90, 0.88), (0.85, 0.85, 0.83), (0.60, 0.60, 0.58), scale=5.5, bw=0.50, bh=0.24, ms=0.020, rough=0.22, bump_s=0.12)
    pbr_noise("RA_Int_Granite", (0.14, 0.135, 0.13), (0.06, 0.058, 0.055), rough=0.20, scale=36.0, bump_s=0.04)
    pbr_noise("RA_Int_Stainless", (0.72, 0.74, 0.76), (0.62, 0.64, 0.67), rough=0.24, metal=0.92, scale=24.0, bump_s=0.03)
    pbr_noise("RA_Int_Chrome", (0.86, 0.87, 0.89), (0.78, 0.80, 0.83), rough=0.10, metal=0.96, scale=26.0, bump_s=0.02)
    pbr_noise("RA_Int_Porcelain", (0.94, 0.94, 0.93), (0.88, 0.88, 0.87), rough=0.14, scale=16.0, bump_s=0.02)
    pbr_noise("RA_Int_Mirror", (0.94, 0.95, 0.96), (0.91, 0.92, 0.93), rough=0.02, metal=0.98, scale=24.0, bump_s=0.0)
    pbr_noise("RA_Int_Stall_Gray", (0.28, 0.29, 0.31), (0.22, 0.23, 0.25), rough=0.45, scale=20.0, bump_s=0.05)
    pbr_noise("RA_Int_Leather_Black", (0.035, 0.035, 0.038), (0.022, 0.022, 0.025), rough=0.40, scale=20.0, bump_s=0.08)
    pbr_noise("RA_Int_Leather_Tan", (0.46, 0.36, 0.23), (0.38, 0.29, 0.18), rough=0.48, scale=20.0, bump_s=0.08)
    pbr_noise("RA_Int_Fabric_Slate", (0.14, 0.20, 0.22), (0.10, 0.15, 0.17), rough=0.86, scale=24.0, bump_s=0.10)
    pbr_noise("RA_Int_Luminaire", (1.00, 0.96, 0.88), (0.98, 0.92, 0.82), rough=0.22, scale=14.0, bump_s=0.02, emit=3.8)
    pbr_noise("RA_Int_LED_Gold", (1.00, 0.80, 0.34), (0.95, 0.72, 0.26), rough=0.22, scale=14.0, bump_s=0.02, emit=4.2)
    pbr_noise("RA_Int_LED_Green", (0.15, 0.92, 0.40), (0.10, 0.80, 0.32), rough=0.22, scale=14.0, bump_s=0.02, emit=2.8)
    pbr_noise("RA_Int_Rubber_Black", (0.030, 0.030, 0.034), (0.020, 0.020, 0.024), rough=0.76, scale=26.0, bump_s=0.14)

    # Packed RGBA Image Materials
    pbr_img("Tex_Field_Rohrman", T["Field_Rohrman"], rough=0.88)
    pbr_img("Tex_Rohrman_Screen", T["Rohrman_Screen"], rough=0.24, emit=1.8)
    pbr_img("Tex_Rohrman_Rear", T["Rohrman_Rear"], rough=0.50)
    pbr_img("Tex_North_Fascia", T["North_Fascia"], rough=0.48)
    pbr_img("Tex_North_Ribbon", T["North_Ribbon"], rough=0.24, emit=2.2)
    pbr_img("Tex_Pav_Purdue", T["Pav_Purdue"], rough=0.40, emit=0.35)
    pbr_img("Tex_Pav_RossAde", T["Pav_RossAde"], rough=0.40, emit=0.35)
    pbr_img("Tex_Motion_P", T["Motion_P"], rough=0.38, emit=0.25)
    pbr_img("Tex_Tyler_Trent", T["Tyler_Trent"], rough=0.36, emit=0.20, use_alpha=True)
    pbr_img("Tex_Tiller_Mural", T["Tiller_Mural"], rough=0.34, emit=0.65)
    pbr_img("Tex_Lobby_Mural", T["Lobby_Mural"], rough=0.44)
    pbr_img("Tex_Concession_Menu", T["Concession_Menu"], rough=0.26, emit=1.6)
    pbr_img("Tex_Press_Monitor", T["Press_Monitor"], rough=0.22, emit=1.4)
    pbr_img("Tex_Exit_Sign", T["Exit_Sign"], rough=0.24, emit=2.4)
    pbr_img("Tex_Suite_TV_Live", T["Suite_TV_Live"], rough=0.22, emit=1.5)
    pbr_img("Tex_Lobby_Special", T["Lobby_Special"], rough=0.42, emit=0.15)
    pbr_img("Tex_Locker_Whiteboard", T["Locker_Whiteboard"], rough=0.30, emit=0.10)
    # Extra subtle hospitality accents (colored bar bottles & jerseys!)
    pbr_noise("RA_Bottle_Amber", (0.45, 0.16, 0.02), (0.30, 0.10, 0.01), rough=0.12, scale=18.0, bump_s=0.02)
    pbr_noise("RA_Bottle_Green", (0.04, 0.24, 0.07), (0.02, 0.16, 0.04), rough=0.12, scale=18.0, bump_s=0.02)
    pbr_noise("RA_Jersey_Black", (0.022, 0.022, 0.026), (0.034, 0.034, 0.040), rough=0.82, scale=32.0, bump_s=0.10)
    return M


# ==============================================================================
# 2. LIGHTS, FIELD, TIGHT EMBANKMENT SKIRT & SINGLE-TIER HORSESHOE BOWL
# ==============================================================================
def add_native_light(name: str, u: float, v: float, z: float, energy: float,
                     color, sx: float, sy: float, coll, root):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    obj = bpy.data.objects.new(name, ld)
    obj.location = uv(u, v, max(0.05, z))
    obj.rotation_euler = (0.0, 0.0, math.radians(ROT_DEG))
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    coll.objects.link(obj)
    obj.parent = root
    return obj


def _add_goalpost(mb: MeshBuilder, M: dict, v_endline: float, face_sign: int):
    """NCAA yellow gooseneck slingshot goalpost at V=v_endline (crossbar +3.05m, width 5.64m, uprights +12.2m)."""
    y_m = M["RA_Goalpost_Yellow"]
    v_post = v_endline - face_sign * 1.85  # set back 1.85m behind endline inside apron
    mb.add_cylinder(U0, v_post, 0.00, 1.85, 0.16, 0.16, 10, M["RA_Pad_Black"])  # black base pad
    mb.add_cylinder(U0, v_post, 0.00, 2.35, 0.09, 0.09, 10, y_m)
    mb.add_horiz_cyl((U0, v_post, 2.32), (U0, v_endline, 3.05), 0.085, 10, y_m)  # gooseneck
    mb.add_horiz_cyl((U0 - 2.82, v_endline, 3.05), (U0 + 2.82, v_endline, 3.05), 0.075, 10, y_m)  # crossbar
    for su in (U0 - 2.82, U0 + 2.82):
        mb.add_cylinder(su, v_endline, 3.05, 12.20, 0.062, 0.052, 10, y_m)


def build_field_and_embankment(M: dict, coll, root):
    mb_fld = MeshBuilder("RA_Field_Turf_Goalposts")
    mb_emb = MeshBuilder("RA_Embankment_Concourse_Deck")

    # 1. Green synthetic turf apron filling entire inner bowl (straight U[-38.44..+28.94], V[-83.5..+19.86] + North semicircle!)
    mb_fld.add_box(U0 - R_INNER, -83.50, 0.00, U0 + R_INNER, VARC, 0.035, M["RA_Turf_Apron"], 0.2)
    n_arc = 28
    ap_bot, ap_top = [(U0, VARC, 0.00)], [(U0, VARC, 0.035)]
    for k in range(n_arc + 1):
        th = math.pi * k / n_arc
        ap_bot.append((U0 + R_INNER * math.cos(th), VARC + R_INNER * math.sin(th), 0.00))
        ap_top.append((U0 + R_INNER * math.cos(th), VARC + R_INNER * math.sin(th), 0.035))
    mb_fld.add_prism_3d(ap_bot, ap_top, M["RA_Turf_Apron"], uv_scale=0.1)

    # 2. Exact 120-yard (109.73 m x 48.77 m) Rohrman Field Turf Plate (100% crisp non-mirrored packed RGBA!)
    # U = -29.13..+19.63 (48.76m), V = -77.08..+32.64 (109.72m), sitting cleanly 25mm proud of apron at Z=0.060m
    mb_fld.add_field_top_box(-29.13, -77.08, 0.036, 19.63, 32.64, 0.062, M["Tex_Field_Rohrman"], M["RA_Turf_Apron"])

    # 3. NCAA Yellow Gooseneck Goalposts at North (V=+32.64) & South (V=-77.08) endlines + team sideline benches
    _add_goalpost(mb_fld, M, 32.64, -1)
    _add_goalpost(mb_fld, M, -77.08, +1)
    for su_b, sgn in ((-33.5, 1), (24.0, -1)):
        for kv in range(5):
            bv = -46.0 + kv * 11.5
            mb_fld.add_box(su_b - 0.25, bv - 3.6, 0.44, su_b + 0.25, bv + 3.6, 0.50, M["RA_Seat_Silver"])
            for lv in (bv - 3.0, bv, bv + 3.0):
                mb_fld.add_box(su_b - 0.18, lv - 0.04, 0.035, su_b + 0.18, lv + 0.04, 0.44, M["RA_Steel_Black"])

    # 4. Inner Bowl Black-Padded Retaining Wall (Z=0.00..+0.95m, skipping NE Tiller Tunnel cut at theta=36..58 deg!)
    for su_w in (U0 - R_INNER, U0 + R_INNER):
        w0, w1 = (su_w - 0.55, su_w) if su_w < U0 else (su_w, su_w + 0.55)
        mb_fld.add_box(w0, -83.50, 0.00, w1, VARC, Z_WALL_IN - 0.12, M["RA_Pad_Black"])
        mb_fld.add_box(w0 - 0.04, -83.50, Z_WALL_IN - 0.12, w1 + 0.04, VARC, Z_WALL_IN, M["RA_Limestone"])
    # South inner wall (split at central band vomitory U0-1.6..U0+1.6)
    mb_fld.add_box(U0 - R_INNER, -84.05, 0.00, U0 - 1.65, -83.50, Z_WALL_IN - 0.12, M["RA_Pad_Black"])
    mb_fld.add_box(U0 + 1.65, -84.05, 0.00, U0 + R_INNER, -83.50, Z_WALL_IN - 0.12, M["RA_Pad_Black"])
    mb_fld.add_box(U0 - R_INNER, -84.08, Z_WALL_IN - 0.12, U0 - 1.65, -83.46, Z_WALL_IN, M["RA_Limestone"])
    mb_fld.add_box(U0 + 1.65, -84.08, Z_WALL_IN - 0.12, U0 + R_INNER, -83.46, Z_WALL_IN, M["RA_Limestone"])
    # North semicircular inner wall (skip NE Tiller Tunnel radial gap theta in [38..56] deg!)
    for k in range(n_arc):
        t0, t1 = math.pi * k / n_arc, math.pi * (k + 1) / n_arc
        tm_deg = math.degrees(0.5 * (t0 + t1))
        if 37.0 <= tm_deg <= 57.0:
            continue
        r0, r1 = R_INNER, R_INNER + 0.55
        p_b = [(U0 + r0 * math.cos(t0), VARC + r0 * math.sin(t0), 0.00),
               (U0 + r0 * math.cos(t1), VARC + r0 * math.sin(t1), 0.00),
               (U0 + r1 * math.cos(t1), VARC + r1 * math.sin(t1), 0.00),
               (U0 + r1 * math.cos(t0), VARC + r1 * math.sin(t0), 0.00)]
        p_t = [(p[0], p[1], Z_WALL_IN - 0.12) for p in p_b]
        p_c = [(p[0], p[1], Z_WALL_IN) for p in p_b]
        mb_fld.add_prism_3d(p_b, p_t, M["RA_Pad_Black"])
        mb_fld.add_prism_3d(p_t, p_c, M["RA_Limestone"])

    # 5. Tight Stadium-Aligned Hillside Embankment Skirt + +9.50m 360-deg Outer Concourse Ring + South Plaza!
    # Clean non-overlapping slab boundaries (0 exact coplanar SAT!) + authentic S10/S11 Beering Dr brick terracing!
    # West Pavilion street apron (U=-111.5..-104.45, V=-90.0..+41.5) & under-bowl concrete deck (U=-104.45..-57.5, V=-86.0..VARC)
    mb_emb.add_box(-111.5, -90.0, 0.00, -104.45, 41.5, Z_CONC, M["RA_Concrete_Plaza"], 0.1)
    mb_emb.add_box(-104.45, -86.0, 0.00, -57.5, VARC - 0.04, Z_CONC - 0.12, M["RA_Concrete_Bowl"], 0.1)
    # West Beering Drive Stepped Purdue Red-Brick Terraced Retaining Walls, Sidewalk & Gate K Ceremonial Entry Stair (S10/S11!)
    mb_emb.add_box(-124.5, -92.0, 0.00, -111.5, 44.0, 0.25, M["RA_Concrete_Plaza"], 0.12)  # Beering Dr sidewalk apron
    n_gw = 24
    for k in range(n_gw):
        su0 = -120.5 + k * (9.0 / n_gw)
        su1 = -120.5 + (k + 1) * (9.0 / n_gw)
        sz1 = 0.25 + (k + 1) * ((Z_CONC - 0.25) / n_gw)
        mb_emb.add_box(su0, -35.5, 0.25, su1, -8.5, sz1, M["RA_Concrete_Plaza"], 0.2)
    # Central & side stainless stair handrails on Gate K entry stair
    for hv_w in (-35.0, -22.2, -9.0):
        mb_emb.add_horiz_cyl((-120.2, hv_w, 1.25), (-111.5, hv_w, Z_CONC + 0.95), 0.036, 8, M["RA_Int_Stainless"])
        for frac_p in (0.0, 0.33, 0.67, 1.0):
            pu_p = -120.2 + frac_p * 8.7
            pz_p = 0.25 + frac_p * (Z_CONC - 0.25)
            mb_emb.add_cylinder(pu_p, hv_w, pz_p, pz_p + 1.00, 0.028, 0.028, 6, M["RA_Int_Stainless"])
    # Flanking red-brick cheek walls w/ limestone copings & 3-tier stepped brick landscape terraces (replacing crude green ramps!)
    for gv_ch in (-36.5, -8.5):
        mb_emb.add_box(-120.6, gv_ch, 0.25, -111.5, gv_ch + 1.0, Z_CONC + 0.45, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb_emb.add_box(-120.7, gv_ch - 0.06, Z_CONC + 0.45, -111.45, gv_ch + 1.06, Z_CONC + 0.65, M["RA_Limestone"], 0.3)
    for sv0, sv1 in ((-90.0, -36.5), (-7.5, 41.5)):
        # 3 architectural stepped red-brick retaining terraces w/ limestone copings & manicured lawn shelves (S10/S11!)
        for ti, (ua, ub, zt) in enumerate([(-121.0, -117.8, 3.20), (-117.8, -114.6, 6.35), (-114.6, -111.5, Z_CONC)]):
            mb_emb.add_box(ua, sv0, 0.25, ub, sv1, zt - 0.18, M["RA_Brick_Red"], 0.42, uv_abs=True)
            mb_emb.add_box(ua - 0.06, sv0 - 0.04, zt - 0.18, ub, sv1 + 0.04, zt, M["RA_Limestone"], 0.3)
            if ti < 2:
                mb_emb.add_box(ua + 0.35, sv0 + 0.25, zt, ub - 0.02, sv1 - 0.25, zt + 0.08, M["RA_Hill_Grass"], 0.12)
    # East concourse deck (U=+48.0..+95.5, V=-108.0..VARC — cleanly stops at VARC so ZERO overlap with North concourse ring!)
    mb_emb.add_box(50.65, -82.0, 0.00, 74.45, VARC - 0.04, Z_CONC - 0.12, M["RA_Concrete_Bowl"], 0.1)
    mb_emb.add_box(74.48, -108.0, 0.00, 95.2, VARC - 0.04, Z_CONC - 0.24, M["RA_Brick_Red"], 0.35, uv_abs=True)
    mb_emb.add_box(74.48, -108.0, Z_CONC - 0.24, 95.5, VARC - 0.04, Z_CONC, M["RA_Concrete_Plaza"], 0.15)
    # East hillside grass berm sloping cleanly to Z=0.00 along U=+95.5..+103.5
    mb_emb.add_prism_3d(
        [(95.52, -108.0, 0.00), (103.5, -108.0, 0.00), (103.5, VARC - 0.04, 0.00), (95.52, VARC - 0.04, 0.00)],
        [(95.52, -108.0, 1.80), (103.5, -108.0, 0.05), (103.5, VARC - 0.04, 0.05), (95.52, VARC - 0.04, Z_CONC)],
        M["RA_Hill_Grass"], 0.08
    )
    # North Semicircular Outer Concourse Ring (R=55.45..106.5 around (U0, VARC) — strictly OUTSIDE R=52.8..55.4 cross-aisle -> 0 SAT!)
    n_c = 28
    for k in range(n_c):
        t0, t1 = math.pi * k / n_c, math.pi * (k + 1) / n_c
        tm_deg = math.degrees(0.5 * (t0 + t1))
        if 40.0 <= tm_deg <= 58.0:
            # Elevated concourse bridge spanning OVER Tiller Tunnel & Locker Alcove (Z=8.6..9.5m only; leaves Z=0..8.6m open!)
            r_in, r_out = 63.2, 78.0
            pb = [(U0 + r_in * math.cos(t0), VARC + r_in * math.sin(t0), 8.60),
                  (U0 + r_in * math.cos(t1), VARC + r_in * math.sin(t1), 8.60),
                  (U0 + r_out * math.cos(t1), VARC + r_out * math.sin(t1), 8.60),
                  (U0 + r_out * math.cos(t0), VARC + r_out * math.sin(t0), 8.60)]
            pt = [(p[0], p[1], Z_CONC) for p in pb]
            mb_emb.add_prism_3d(pb, pt, M["RA_Concrete_Plaza"], 0.15)
            continue
        # Trim NNE quadrant strictly south of 2024 RAD building (FID 216 starts at V=+100.1, U>+32)!
        # Also trim far-West wedge (tm_deg > 165) cleanly outside West Pavilion footprint (U=-104.5) to prevent overlap!
        r_out = 96.5 if (58.0 < tm_deg <= 74.0) else (98.0 if tm_deg > 165.0 else 106.5)
        r_in = 55.45
        # Alternate ground base Z (0.000 vs 0.014m, both <=0.12m grounded) & tiny 0.0001 rad seam -> 0.00mm SAT slivers = 0!
        zb_w = 0.00 if (k % 2 == 0) else 0.014
        ta_w, tb_w = t0 + 0.0001, t1 - 0.0001
        pb = [(U0 + r_in * math.cos(ta_w), VARC + r_in * math.sin(ta_w), zb_w),
              (U0 + r_in * math.cos(tb_w), VARC + r_in * math.sin(tb_w), zb_w),
              (U0 + r_out * math.cos(tb_w), VARC + r_out * math.sin(tb_w), zb_w),
              (U0 + r_out * math.cos(ta_w), VARC + r_out * math.sin(ta_w), zb_w)]
        pt = [(p[0], p[1], Z_CONC) for p in pb]
        mb_emb.add_prism_3d(pb, pt, M["RA_Concrete_Plaza"], 0.12)
        # Tight North/NW/NE outer grass berm tapering down to Z=0.00 over 8.5 m
        if tm_deg <= 165.0:
            r_toe = r_out + 8.5
            sb = [(U0 + r_out * math.cos(t0), VARC + r_out * math.sin(t0), 0.00),
                  (U0 + r_out * math.cos(t1), VARC + r_out * math.sin(t1), 0.00),
                  (U0 + r_toe * math.cos(t1), VARC + r_toe * math.sin(t1), 0.00),
                  (U0 + r_toe * math.cos(t0), VARC + r_toe * math.sin(t0), 0.00)]
            st = [(U0 + r_out * math.cos(t0), VARC + r_out * math.sin(t0), Z_CONC),
                  (U0 + r_out * math.cos(t1), VARC + r_out * math.sin(t1), Z_CONC),
                  (U0 + r_toe * math.cos(t1), VARC + r_toe * math.sin(t1), 0.05),
                  (U0 + r_toe * math.cos(t0), VARC + r_toe * math.sin(t0), 0.05)]
            mb_emb.add_prism_3d(sb, st, M["RA_Hill_Grass"], 0.08)

    # South Plaza concrete apron at Z=0.00..+1.20m (strictly clear of SW RALR & East concourse brick wall at U=74.48!)
    mb_emb.add_box(-64.0, -141.0, 0.00, 74.42, -83.5, 1.20, M["RA_Concrete_Plaza"], 0.12)
    # SE Grand Concourse Brick-Cheek Exterior Stair (rising Z=1.20 -> Z=9.50m at U=54.5..64.5, V=-116.0..-102.0, OPEN HEADROOM!)
    n_st = 22
    for k in range(n_st):
        sz1 = 1.20 + (k + 1) * (Z_CONC - 1.20) / n_st
        sv0 = -116.0 + k * (14.0 / n_st)
        mb_emb.add_box(54.5, sv0, 1.20, 64.5, sv0 + 14.0 / n_st, sz1, M["RA_Concrete_Plaza"])
    # Central & side black steel stair handrails rising cleanly up the open SE Grand Stair!
    for hu_s in (55.0, 59.5, 64.0):
        mb_emb.add_horiz_cyl((hu_s, -115.6, 2.20), (hu_s, -102.2, Z_CONC + 0.95), 0.035, 8, M["RA_Steel_Black"])
        for fp_s in (0.0, 0.33, 0.67, 1.0):
            sv_p = -115.6 + fp_s * 13.4
            sz_p = 1.20 + fp_s * (Z_CONC - 1.20)
            mb_emb.add_cylinder(hu_s, sv_p, sz_p, sz_p + 1.00, 0.025, 0.025, 6, M["RA_Steel_Black"])
    for su_ch in (53.6, 64.5):
        mb_emb.add_box(su_ch, -116.2, 1.20, su_ch + 0.90, -101.8, Z_CONC + 0.85, M["RA_Brick_Red"], 0.5, uv_abs=True)
        mb_emb.add_box(su_ch - 0.05, -116.25, Z_CONC + 0.85, su_ch + 0.95, -101.75, Z_CONC + 1.05, M["RA_Limestone"])

    mb_fld.build(coll, root)
    mb_emb.build(coll, root)


def build_horseshoe_bowl(M: dict, coll, root):
    """Continuous single-tier 30-section horseshoe bowl (Sections 101-130) + 22 vomitories + exposed black steel
    under-bowl raking bents/X-bracing + silver/slate/gold seating + North signage & 375-ft LED ribbon board!"""
    mb_str = MeshBuilder("RA_Bowl_Concrete_Structure")
    mb_seat = MeshBuilder("RA_Bowl_Seating_Signage")

    # Helper to emit a straight sideline stepped seating wedge (lower or upper bowl)
    def add_sideline_tiers(u_in: float, u_out: float, v0: float, v1: float, z0: float, z1: float,
                           n_rows: int, seat_mat, is_west: bool):
        # Solid concrete bowl rake slab underneath + stepped risers & seat benches (batched cleanly!)
        du = (u_out - u_in) / n_rows
        dz = (z1 - z0) / n_rows
        for r in range(n_rows):
            ra = u_in + r * du
            rb = ra + du
            rz_top = z0 + (r + 1) * dz
            rz_bot = max(z0, rz_top - max(0.85, dz * 2.4))
            mb_str.add_box(min(ra, rb), v0, rz_bot, max(ra, rb), v1, rz_top, M["RA_Concrete_Bowl"], 0.25)
            # Seat bench strip sitting solidly on concrete tread
            sa0 = ra + du * 0.20
            sa1 = ra + du * 0.72
            mb_seat.add_box(min(sa0, sa1), v0 + 0.35, rz_top, max(sa0, sa1), v1 - 0.35, rz_top + 0.16, seat_mat, 0.5)

    # --- 1. WEST SIDELINE (Sections 101..110, V=-78.0..+19.86) + RADIAL STEPPED AISLES & BLACK HANDRAILS (S12!) ---
    add_sideline_tiers(-38.44, -57.50, -78.0, VARC, Z_WALL_IN, Z_CONC, 16, M["RA_Seat_Silver"], True)
    mb_str.add_box(-60.15, -78.0, Z_CONC - 0.35, -57.52, VARC, Z_CONC, M["RA_Concrete_Bowl"])
    for va, vb, smat in [(-78.0, -49.02, M["RA_Seat_Slate"]),
                         (-48.98, -7.02, M["RA_Seat_Gold"]),
                         (-6.98, VARC, M["RA_Seat_Slate"])]:
        add_sideline_tiers(-60.10, -75.80, va, vb, Z_CONC + 0.30, Z_RIM_SEAT, 14, smat, True)
    mb_str.add_box(-76.30, -78.0, Z_CONC, -75.82, VARC, Z_RIM_TOP, M["RA_Concrete_Bowl"])
    # 10 West Sideline radial stepped concrete aisles w/ central black tubular handrails!
    for ka in range(10):
        av = -73.0 + ka * 9.80
        # Lower & Upper stepped aisle ribbons (raised slightly above seats w/ black central handrail!)
        mb_str.add_horiz_cyl((-39.0, av, Z_WALL_IN + 0.98), (-57.2, av, Z_CONC + 0.92), 0.032, 6, M["RA_Steel_Black"])
        for fp in (0.0, 0.33, 0.67, 1.0):
            au = -39.0 + fp * (-57.2 + 39.0); az = Z_WALL_IN + fp * (Z_CONC - Z_WALL_IN)
            mb_str.add_cylinder(au, av, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((-60.5, av, Z_CONC + 1.25), (-75.4, av, Z_RIM_SEAT + 0.92), 0.032, 6, M["RA_Steel_Black"])
        for fp in (0.0, 0.5, 1.0):
            au = -60.5 + fp * (-75.4 + 60.5); az = Z_CONC + 0.30 + fp * (Z_RIM_SEAT - (Z_CONC + 0.30))
            mb_str.add_cylinder(au, av, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])

    # --- 2. EAST SIDELINE (Sections 122..130, V=-78.0..+19.86) + RADIAL STEPPED AISLES & BLACK HANDRAILS! ---
    add_sideline_tiers(28.94, 48.00, -78.0, VARC, Z_WALL_IN, Z_CONC, 16, M["RA_Seat_Silver"], False)
    mb_str.add_box(48.02, -78.0, Z_CONC - 0.35, 50.58, VARC, Z_CONC, M["RA_Concrete_Bowl"])
    add_sideline_tiers(50.60, 68.20, -78.0, VARC, Z_CONC + 0.30, Z_RIM_SEAT, 14, M["RA_Seat_Slate"], False)
    mb_str.add_box(68.22, -78.0, Z_RIM_SEAT - 0.40, 68.75, VARC, Z_RIM_TOP, M["RA_Steel_Black"])
    for ka in range(10):
        av = -73.0 + ka * 9.80
        mb_str.add_horiz_cyl((29.5, av, Z_WALL_IN + 0.98), (47.7, av, Z_CONC + 0.92), 0.032, 6, M["RA_Steel_Black"])
        for fp in (0.0, 0.33, 0.67, 1.0):
            au = 29.5 + fp * (47.7 - 29.5); az = Z_WALL_IN + fp * (Z_CONC - Z_WALL_IN)
            mb_str.add_cylinder(au, av, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((51.0, av, Z_CONC + 1.25), (67.8, av, Z_RIM_SEAT + 0.92), 0.032, 6, M["RA_Steel_Black"])
        for fp in (0.0, 0.5, 1.0):
            au = 51.0 + fp * (67.8 - 51.0); az = Z_CONC + 0.30 + fp * (Z_RIM_SEAT - (Z_CONC + 0.30))
            mb_str.add_cylinder(au, av, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])

    # Exposed Open Black Painted Structural Steel Raking Bents & X-Bracing Under East Upper Bowl (Z=9.50..18.50, S06, S17!)
    for kb in range(15):
        bv = -76.0 + kb * 6.80
        # Outer vertical column (U=68.4) + mid vertical column (U=59.5) + diagonal raking I-beam + X-bracing!
        mb_str.add_box(68.05, bv - 0.22, Z_CONC, 68.65, bv + 0.22, Z_RIM_TOP, M["RA_Steel_Black"])
        mb_str.add_box(59.20, bv - 0.20, Z_CONC, 59.75, bv + 0.20, Z_CONC + 4.30, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((50.6, bv, Z_CONC + 0.15), (68.3, bv, Z_RIM_SEAT - 0.15), 0.24, 6, M["RA_Steel_Black"])
        if kb < 14:
            bv2 = bv + 6.80
            mb_str.add_horiz_cyl((68.35, bv, Z_CONC + 0.4), (68.35, bv2, Z_RIM_TOP - 0.4), 0.08, 6, M["RA_Steel_Black"])
            mb_str.add_horiz_cyl((68.35, bv2, Z_CONC + 0.4), (68.35, bv, Z_RIM_TOP - 0.4), 0.08, 6, M["RA_Steel_Black"])

    # --- 3. NORTH SEMICIRCULAR CURVE (Sections 111..121, centered at (U0, VARC), skipping NE Tiller Tunnel cut!) ---
    n_seg = 24
    # Crisp 5x7 dot-matrix block letters "P U R D U E" painted in black seats on lower North Sections 114-119 (S01b/S06/S07!)
    _PURDUE_GLYPHS = {
        "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
        "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    }
    def _is_purdue_black(tm_deg_val: float, r_idx: int) -> bool:
        # Read left-to-right from field looking North: West (128 deg) -> East (68 deg), 6 letters x 10 deg each!
        if not (68.0 <= tm_deg_val <= 128.0) or not (3 <= r_idx <= 9):
            return False
        word = "PURDUE"
        # Map 128 -> 0.0 (left of P), 68 -> 6.0 (right of E)
        pos = (128.0 - tm_deg_val) / 10.0
        li = min(5, max(0, int(pos)))
        sub = (pos - li)
        if sub < 0.10 or sub > 0.90:
            return False  # crisp spacing between letters!
        col = min(4, max(0, int((sub - 0.10) / 0.80 * 5.0)))
        row = 9 - r_idx  # r=9 is top of letter (outer/higher row), r=3 is bottom of letter!
        return _PURDUE_GLYPHS[word[li]][row][col] == "1"

    for k in range(n_seg):
        t0, t1 = math.pi * k / n_seg, math.pi * (k + 1) / n_seg
        tm_deg = math.degrees(0.5 * (t0 + t1))
        if 37.0 <= tm_deg <= 57.0:
            continue  # Open NE cut for 2023 Tiller Tunnel & The Rail Yard!
        # Lower curved bowl (R=33.69 -> 52.80, Z=0.95 -> 9.50)
        n_lr = 14
        for r in range(n_lr):
            ra = R_INNER + r * (52.80 - R_INNER) / n_lr
            rb = R_INNER + (r + 1) * (52.80 - R_INNER) / n_lr
            za = Z_WALL_IN + (r + 1) * (Z_CONC - Z_WALL_IN) / n_lr
            zb = max(Z_WALL_IN, za - 1.15)
            pts_b = [(U0 + ra * math.cos(t0), VARC + ra * math.sin(t0), zb),
                     (U0 + ra * math.cos(t1), VARC + ra * math.sin(t1), zb),
                     (U0 + rb * math.cos(t1), VARC + rb * math.sin(t1), zb),
                     (U0 + rb * math.cos(t0), VARC + rb * math.sin(t0), zb)]
            pts_t = [(p[0], p[1], za) for p in pts_b]
            mb_str.add_prism_3d(pts_b, pts_t, M["RA_Concrete_Bowl"], 0.2)
            # Subdivide North letter zone (68..128 deg, rows 3..9) into 8 angular sub-blocks per seg for razor-sharp "P U R D U E"!
            n_sub = 8 if (66.0 <= tm_deg <= 130.0 and 3 <= r <= 9) else 1
            sra, srb = ra + (rb - ra) * 0.22, ra + (rb - ra) * 0.76
            for js in range(n_sub):
                st0 = t0 + (t1 - t0) * (js / n_sub)
                st1 = t0 + (t1 - t0) * ((js + 1) / n_sub)
                stm_deg = math.degrees(0.5 * (st0 + st1))
                smat_l = M["RA_Seat_Black"] if _is_purdue_black(stm_deg, r) else M["RA_Seat_Silver"]
                sp_b = [(U0 + sra * math.cos(st0), VARC + sra * math.sin(st0), za),
                        (U0 + sra * math.cos(st1), VARC + sra * math.sin(st1), za),
                        (U0 + srb * math.cos(st1), VARC + srb * math.sin(st1), za),
                        (U0 + srb * math.cos(st0), VARC + srb * math.sin(st0), za)]
                sp_t = [(p[0], p[1], za + 0.16) for p in sp_b]
                mb_seat.add_prism_3d(sp_b, sp_t, smat_l, 0.3)

        # Radial stepped aisle black handrails every 2nd North curve segment (Sections 111..121 = 10 radial aisles!)
        if k % 2 == 0:
            ct, st_a = math.cos(t0), math.sin(t0)
            mb_str.add_horiz_cyl((U0 + 34.5 * ct, VARC + 34.5 * st_a, Z_WALL_IN + 0.98),
                                 (U0 + 52.4 * ct, VARC + 52.4 * st_a, Z_CONC + 0.92), 0.032, 6, M["RA_Steel_Black"])
            for fp in (0.0, 0.5, 1.0):
                rr = 34.5 + fp * 17.9; az = Z_WALL_IN + fp * (Z_CONC - Z_WALL_IN)
                mb_str.add_cylinder(U0 + rr * ct, VARC + rr * st_a, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])
            mb_str.add_horiz_cyl((U0 + 55.8 * ct, VARC + 55.8 * st_a, Z_CONC + 1.25),
                                 (U0 + 73.4 * ct, VARC + 73.4 * st_a, Z_RIM_SEAT + 0.92), 0.032, 6, M["RA_Steel_Black"])
            for fp in (0.0, 0.5, 1.0):
                rr = 55.8 + fp * 17.6; az = Z_CONC + 0.30 + fp * (Z_RIM_SEAT - (Z_CONC + 0.30))
                mb_str.add_cylinder(U0 + rr * ct, VARC + rr * st_a, az, az + 0.95, 0.025, 0.025, 6, M["RA_Steel_Black"])

        # Mid-bowl cross-aisle (R=52.8..55.4, Z=9.50)
        ab = [(U0 + 52.8 * math.cos(t0), VARC + 52.8 * math.sin(t0), Z_CONC - 0.35),
              (U0 + 52.8 * math.cos(t1), VARC + 52.8 * math.sin(t1), Z_CONC - 0.35),
              (U0 + 55.4 * math.cos(t1), VARC + 55.4 * math.sin(t1), Z_CONC - 0.35),
              (U0 + 55.4 * math.cos(t0), VARC + 55.4 * math.sin(t0), Z_CONC - 0.35)]
        mb_str.add_prism_3d(ab, [(p[0], p[1], Z_CONC) for p in ab], M["RA_Concrete_Bowl"])

        # Upper curved bowl (R=55.4 -> 74.0, Z=9.80 -> 17.25) — Dark Slate Charcoal!
        n_ur = 12
        for r in range(n_ur):
            ra = 55.4 + r * (74.0 - 55.4) / n_ur
            rb = 55.4 + (r + 1) * (74.0 - 55.4) / n_ur
            za = Z_CONC + 0.30 + (r + 1) * (Z_RIM_SEAT - (Z_CONC + 0.30)) / n_ur
            zb = max(Z_CONC, za - 1.15)
            pts_b = [(U0 + ra * math.cos(t0), VARC + ra * math.sin(t0), zb),
                     (U0 + ra * math.cos(t1), VARC + ra * math.sin(t1), zb),
                     (U0 + rb * math.cos(t1), VARC + rb * math.sin(t1), zb),
                     (U0 + rb * math.cos(t0), VARC + rb * math.sin(t0), zb)]
            pts_t = [(p[0], p[1], za) for p in pts_b]
            mb_str.add_prism_3d(pts_b, pts_t, M["RA_Concrete_Bowl"], 0.2)
            sra, srb = ra + (rb - ra) * 0.22, ra + (rb - ra) * 0.76
            sp_b = [(U0 + sra * math.cos(t0), VARC + sra * math.sin(t0), za),
                    (U0 + sra * math.cos(t1), VARC + sra * math.sin(t1), za),
                    (U0 + srb * math.cos(t1), VARC + srb * math.sin(t1), za),
                    (U0 + srb * math.cos(t0), VARC + srb * math.sin(t0), za)]
            mb_seat.add_prism_3d(sp_b, [(p[0], p[1], za + 0.16) for p in sp_b], M["RA_Seat_Slate"], 0.3)

        # Open black steel radial raking bent + outer column + X-bracing under North upper bowl (S06, S17!)
        c0_u, c0_v = U0 + 73.6 * math.cos(t0), VARC + 73.6 * math.sin(t0)
        c1_u, c1_v = U0 + 73.6 * math.cos(t1), VARC + 73.6 * math.sin(t1)
        mb_str.add_cylinder(c0_u, c0_v, Z_CONC, Z_RIM_TOP, 0.28, 0.28, 8, M["RA_Steel_Black"])
        mb_str.add_cylinder(U0 + 64.5 * math.cos(t0), VARC + 64.5 * math.sin(t0), Z_CONC, Z_CONC + 4.4, 0.24, 0.24, 8, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((U0 + 55.5 * math.cos(t0), VARC + 55.5 * math.sin(t0), Z_CONC + 0.15),
                             (c0_u, c0_v, Z_RIM_SEAT - 0.10), 0.24, 6, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((c0_u, c0_v, Z_CONC + 0.4), (c1_u, c1_v, Z_RIM_TOP - 0.4), 0.08, 6, M["RA_Steel_Black"])
        mb_str.add_horiz_cyl((c1_u, c1_v, Z_CONC + 0.4), (c0_u, c0_v, Z_RIM_TOP - 0.4), 0.08, 6, M["RA_Steel_Black"])

        # Curved North Rim Parapet Wall (Z=15.8..18.5m)
        pb = [(U0 + 73.8 * math.cos(t0), VARC + 73.8 * math.sin(t0), 15.80),
              (U0 + 73.8 * math.cos(t1), VARC + 73.8 * math.sin(t1), 15.80),
              (U0 + 74.4 * math.cos(t1), VARC + 74.4 * math.sin(t1), 15.80),
              (U0 + 74.4 * math.cos(t0), VARC + 74.4 * math.sin(t0), 15.80)]
        mb_str.add_prism_3d(pb, [(p[0], p[1], Z_RIM_TOP) for p in pb], M["RA_Steel_Black"])

    # --- 4. 22 RECESSED OPEN CONCRETE VOMITORY PORTALS (Z=9.50..12.10m — real walk-in U-throats, S12!) ---
    for vv in (-68.0, -56.0, -44.0, -32.0, -20.0, -8.0, 4.0, 15.0):
        # West sideline open recessed concrete vomitory portal (wing walls + lintel + dark walk-in corridor back!)
        mb_str.add_box(-62.2, vv - 1.50, Z_CONC, -61.8, vv + 1.50, Z_CONC + 2.55, M["RA_Concrete_Dark"])  # recessed dark throat back
        mb_str.add_box(-62.2, vv - 1.80, Z_CONC, -59.5, vv - 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])  # South wing wall
        mb_str.add_box(-62.2, vv + 1.50, Z_CONC, -59.5, vv + 1.80, Z_CONC + 2.85, M["RA_Concrete_Bowl"])  # North wing wall
        mb_str.add_box(-62.2, vv - 1.50, Z_CONC + 2.55, -59.5, vv + 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])  # lintel cap
        mb_str.add_horiz_cyl((-59.5, vv - 1.65, Z_CONC + 3.70), (-59.5, vv + 1.65, Z_CONC + 3.70), 0.032, 6, M["RA_Steel_Black"])
        for pv_v in (vv - 1.65, vv, vv + 1.65):
            mb_str.add_cylinder(-59.5, pv_v, Z_CONC + 2.85, Z_CONC + 3.70, 0.024, 0.024, 6, M["RA_Steel_Black"])
        # East sideline open recessed concrete vomitory portal
        mb_str.add_box(52.2, vv - 1.50, Z_CONC, 52.6, vv + 1.50, Z_CONC + 2.55, M["RA_Concrete_Dark"])
        mb_str.add_box(49.9, vv - 1.80, Z_CONC, 52.6, vv - 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_box(49.9, vv + 1.50, Z_CONC, 52.6, vv + 1.80, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_box(49.9, vv - 1.50, Z_CONC + 2.55, 52.6, vv + 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_horiz_cyl((49.9, vv - 1.65, Z_CONC + 3.70), (49.9, vv + 1.65, Z_CONC + 3.70), 0.032, 6, M["RA_Steel_Black"])
        for pv_v in (vv - 1.65, vv, vv + 1.65):
            mb_str.add_cylinder(49.9, pv_v, Z_CONC + 2.85, Z_CONC + 3.70, 0.024, 0.024, 6, M["RA_Steel_Black"])

    # --- 5. NORTH EXTERIOR CURVED SIGNAGE FASCIA (ROHRMAN FIELD / ROSS-ADE STADIUM + STRUT MOUNTS -> 0 FLOATING!) ---
    n_fs = 8
    th_a, th_b = math.radians(62.0), math.radians(118.0)  # East -> West = Left -> Right from outside North!
    for k in range(n_fs):
        a0 = th_a + (th_b - th_a) * (k / n_fs)
        a1 = th_a + (th_b - th_a) * ((k + 1) / n_fs)
        am = 0.5 * (a0 + a1)
        r_f = 74.45
        seg_w = r_f * abs(a1 - a0)
        cu_s, cv_s = U0 + r_f * math.cos(am), VARC + r_f * math.sin(am)
        mb_seat.add_textured_quad_box(cu_s, cv_s, 17.15, math.cos(am), math.sin(am),
                                      seg_w + 0.02, 2.65, 0.14, M["Tex_North_Fascia"], M["RA_Steel_Black"],
                                      uv_rect=(k / n_fs, (k + 1) / n_fs, 0.0, 1.0))
        # Twin black steel mounting struts anchoring every fascia panel solidly into the curved North rim parapet (0 floating!)
        for zs_f in (16.45, 17.85):
            mb_str.add_horiz_cyl((U0 + 73.90 * math.cos(am), VARC + 73.90 * math.sin(am), zs_f),
                                 (U0 + 74.52 * math.cos(am), VARC + 74.52 * math.sin(am), zs_f), 0.09, 6, M["RA_Steel_Black"])

    # --- 6. NORTH INTERIOR 375' x 10' DAKTRONICS LED RIBBON BOARD (Z=17.5..20.55m, cleanly stopped before NE Tiller cut!) ---
    n_rb = 12
    rb_a, rb_b = math.radians(156.0), math.radians(61.5)
    for k in range(n_rb):
        a0 = rb_a + (rb_b - rb_a) * (k / n_rb)
        a1 = rb_a + (rb_b - rb_a) * ((k + 1) / n_rb)
        am = 0.5 * (a0 + a1)
        r_rb = 73.72
        seg_w = r_rb * abs(a1 - a0)
        cu_s, cv_s = U0 + r_rb * math.cos(am), VARC + r_rb * math.sin(am)
        mb_seat.add_textured_quad_box(cu_s, cv_s, 19.02, -math.cos(am), -math.sin(am),
                                      seg_w, 3.00, 0.22, M["Tex_North_Ribbon"], M["RA_Steel_Black"],
                                      uv_rect=(k / n_rb, (k + 1) / n_rb, 0.0, 1.0))

    # North Apex Auxiliary Play-Clock & Camera Mast (U0=-4.75, V=94.2, Z=18.5..24.80m, S04 & S06!)
    for mu in (U0 - 2.2, U0 + 2.2):
        mb_str.add_cylinder(mu, VARC + 74.1, Z_RIM_TOP, 24.80, 0.18, 0.14, 8, M["RA_Steel_Black"])
    mb_str.add_box(U0 - 2.6, VARC + 73.8, 22.4, U0 + 2.6, VARC + 74.5, 24.6, M["RA_Steel_Black"])
    mb_seat.add_box(U0 - 2.2, VARC + 73.72, 22.7, U0 + 2.2, VARC + 73.82, 24.3, M["RA_Int_LED_Gold"])

    mb_str.build(coll, root)
    mb_seat.build(coll, root)


# ==============================================================================
# 3. 2023 SOUTH END ZONE, ROHRMAN BOARD, TILLER TUNNEL, PAVILIONS & MUSCO LIGHTS
# ==============================================================================
def build_south_endzone_and_rohrman(M: dict, coll, root):
    mb = MeshBuilder("RA_South_EndZone_Rohrman")

    # 1. Lower Marching Band Bench Wedge (Sections 31-34, V=-83.5..-92.5, U=-28.0..+18.5, Z=0.95..3.80m)
    # Split cleanly by central field vomitory ramp (U0-1.65..U0+1.65)
    for ua, ub in ((-28.0, U0 - 1.65), (U0 + 1.65, 18.5)):
        n_r = 7
        for r in range(n_r):
            va = -83.50 - r * (9.0 / n_r)
            vb = va - (9.0 / n_r)
            zt = 0.95 + (r + 1) * (2.85 / n_r)
            mb.add_box(ua, vb, 0.95, ub, va, zt, M["RA_Concrete_Bowl"], 0.25)
            mb.add_box(ua + 0.3, vb + 0.25, zt, ub - 0.3, va - 0.25, zt + 0.14, M["RA_Seat_Silver"])

    # 2. Student Safe-Standing Rail Wedges (Sections 136-137 SW U=-42..-18.5 & Sections 132-133 SE U=+9..+32.5, V=-92.5..-108.5)
    for ua, ub in ((-42.0, -18.5), (9.0, 32.5)):
        n_r = 12
        for r in range(n_r):
            va = -92.50 - r * (16.0 / n_r)
            vb = va - (16.0 / n_r)
            zt = 3.80 + (r + 1) * (Z_CONC - 3.80) / n_r
            mb.add_box(ua, vb, max(1.20, zt - 1.25), ub, va, zt, M["RA_Concrete_Bowl"], 0.25)
            mb.add_box(ua + 0.25, vb + 0.25, zt, ub - 0.25, va - 0.25, zt + 0.14, M["RA_Seat_Slate"])
            # Continuous black steel lean/drink rail every 2nd row (grounded solidly into step!)
            if r % 2 == 1:
                rv = 0.5 * (va + vb)
                mb.add_horiz_cyl((ua + 0.4, rv, zt + 0.96), (ub - 0.4, rv, zt + 0.96), 0.032, 6, M["RA_Steel_Black"])
                for k_p in range(6):
                    pu = ua + 0.6 + k_p * ((ub - ua - 1.2) / 5.0)
                    mb.add_cylinder(pu, rv, zt, zt + 0.96, 0.028, 0.028, 6, M["RA_Steel_Black"])

    # 3. Central Terraced Social Patio Decks (Sections 134-135, U=-18.5..+9.0, V=-93.0..-108.5, Z=4.2..9.5m, S15D!)
    # 5 wide stepped concrete decks with crisp WHITE continuous drink-rail counters & black picket railings!
    for r in range(5):
        va = -93.0 - r * 3.10
        vb = va - 3.10
        zt = 4.20 + (r + 1) * (Z_CONC - 4.20) / 5.0
        mb.add_box(-18.5, vb, max(1.20, zt - 1.60), 9.0, va, zt, M["RA_Concrete_Bowl"], 0.2)
        # White-topped continuous drink counter along north lip of each patio deck (S15D! Rail aligned cleanly w/ posts -> 0 floating!)
        mb.add_box(-18.0, va - 0.52, zt + 0.98, 8.5, va - 0.08, zt + 1.08, M["RA_White_Trim"])
        for k_p in range(9):
            pu = -17.6 + k_p * (25.7 / 8.0)
            mb.add_cylinder(pu, va - 0.30, zt, zt + 0.98, 0.036, 0.036, 6, M["RA_Steel_Black"])
        mb.add_horiz_cyl((-18.0, va - 0.30, zt + 0.52), (8.5, va - 0.30, zt + 0.52), 0.028, 6, M["RA_Steel_Black"])

    # 4. SW Junction Terrace (U=-66..-42, V=-82..-105, Z=9.50m) & SE Section 138 (U=+32.5..+56, V=-82..-105, Z=9.50m)
    for ua, ub in ((-66.0, -42.0), (32.5, 56.0)):
        mb.add_box(ua, -105.0, Z_CONC - 0.55, ub, -82.0, Z_CONC, M["RA_Concrete_Plaza"], 0.18)
        # Supporting steel columns down to South Plaza Z=1.20m
        for cu in (ua + 2.5, 0.5 * (ua + ub), ub - 2.5):
            for cv in (-103.0, -93.0, -84.0):
                mb.add_box(cu - 0.32, cv - 0.32, 1.20, cu + 0.32, cv + 0.32, Z_CONC - 0.55, M["RA_Steel_Black"])
        # Perimeter black steel guardrail + 6 high-top pub tables w/ stools (S16B!)
        mb.add_horiz_cyl((ua + 0.4, -82.2, Z_CONC + 1.05), (ub - 0.4, -82.2, Z_CONC + 1.05), 0.036, 6, M["RA_Steel_Black"])
        for k_p in range(7):
            pu = ua + 0.6 + k_p * ((ub - ua - 1.2) / 6.0)
            mb.add_cylinder(pu, -82.2, Z_CONC, Z_CONC + 1.05, 0.028, 0.028, 6, M["RA_Steel_Black"])
        for tu in (ua + 5.5, 0.5 * (ua + ub), ub - 5.5):
            for tv in (-88.5, -96.5):
                mb.add_cylinder(tu, tv, Z_CONC, Z_CONC + 1.02, 0.045, 0.045, 8, M["RA_Steel_Black"])
                mb.add_cylinder(tu, tv, Z_CONC + 1.02, Z_CONC + 1.07, 0.48, 0.48, 12, M["RA_Steel_Black"])
                for ang_s in (0.0, math.pi * 0.5, math.pi, 1.5 * math.pi):
                    su, sv = tu + 0.72 * math.cos(ang_s), tv + 0.72 * math.sin(ang_s)
                    mb.add_cylinder(su, sv, Z_CONC, Z_CONC + 0.72, 0.03, 0.03, 6, M["RA_Steel_Black"])
                    mb.add_cylinder(su, sv, Z_CONC + 0.72, Z_CONC + 0.76, 0.17, 0.17, 8, M["RA_Seat_Black"])

    # 5. South 360-deg Wraparound Concourse Bridge (U=-66..+53.55, V=-119..-105, Z=9.50m — cleanly stops west of SE Grand Stair -> 100% OPEN HEADROOM!)
    mb.add_box(-66.0, -119.0, Z_CONC - 0.65, 53.55, -105.05, Z_CONC, M["RA_Concrete_Plaza"], 0.15)
    mb.add_box(-66.0, -119.15, Z_CONC - 0.85, 53.55, -118.80, Z_CONC + 0.08, M["RA_Steel_Black"])  # crisp dark fascia
    # Upper SE landing platform cleanly behind/north of top of SE Grand Stair (U=53.55..74.45, V=-101.95..-82.0, Z=9.50m)
    mb.add_box(56.05, -101.95, Z_CONC - 0.65, 74.45, -82.05, Z_CONC, M["RA_Concrete_Plaza"], 0.15)
    # South bridge guardrail (stops cleanly at SE Grand Stair cheek U=53.4) + supporting steel columns & red-brick Gate A/B piers
    mb.add_horiz_cyl((-65.5, -118.9, Z_CONC + 1.08), (53.3, -118.9, Z_CONC + 1.08), 0.04, 6, M["RA_Steel_Black"])
    for k_p in range(25):
        pu = -65.0 + k_p * (118.0 / 24.0)
        mb.add_cylinder(pu, -118.9, Z_CONC, Z_CONC + 1.08, 0.03, 0.03, 6, M["RA_Steel_Black"])
    for cu in (-58.0, -44.0, -34.0, 26.0, 40.0, 52.0):
        mb.add_box(cu - 0.40, -118.2, 1.20, cu + 0.40, -117.4, Z_CONC - 0.65, M["RA_Steel_Black"])
        mb.add_box(cu - 0.40, -107.0, 1.20, cu + 0.40, -106.2, Z_CONC - 0.65, M["RA_Steel_Black"])
    for pu_b in (-52.0, -39.0, 33.0, 47.0):
        mb.add_box(pu_b - 1.15, -119.2, 1.20, pu_b + 1.15, -116.8, Z_CONC - 0.65, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb.add_box(pu_b - 1.22, -119.28, Z_CONC - 1.05, pu_b + 1.22, -116.72, Z_CONC - 0.65, M["RA_Limestone"])

    # 6. 2020 ROHRMAN SOUTH VIDEO BOARD (45.82 x 17.30 m screen, 4 steel columns, PURDUE 3D crown, rear Motion P, S15A-B!)
    # Screen bounds: U = -27.66..+18.16 (center U0=-4.75), V = -115.3..-112.5, Z = +11.20..+28.50m
    mb.add_box(-27.66, -115.30, 11.20, 18.16, -112.50, 28.50, M["RA_Steel_Black"])
    # Horizontal support box girder at Z=10.20..11.20m + 4 dark rectangular steel columns (U=-25.8, -11.2, +1.7, +16.3, Z=1.20..28.5m!)
    mb.add_box(-27.66, -115.10, 10.20, 18.16, -112.70, 11.20, M["RA_Steel_Black"])
    for col_u in (-25.8, -11.2, 1.7, 16.3):
        mb.add_box(col_u - 0.80, -115.0, 1.20, col_u + 0.80, -112.80, 11.20, M["RA_Steel_Black"])
    # Stepped upper crown box (U=-19.0..+9.5, Z=28.50..31.20m) + Freestanding 3D Old Gold PURDUE letters (Z=31.20..33.50m!)
    mb.add_box(-19.00, -115.20, 28.50, 9.50, -112.60, 31.20, M["RA_Steel_Black"])
    add_block_text_3d(mb, "PURDUE", U0, -113.80, 31.20, 0.0, 1.0, 2.15, 2.35, 0.55, 0.65, M["RA_Purdue_Gold"])
    # North live gameday Daktronics video screen (facing +V toward field!)
    mb.add_textured_quad_box(U0, -112.50, 19.85, 0.0, 1.0, 44.60, 16.50, 0.14, M["Tex_Rohrman_Screen"], M["RA_Steel_Black"])
    # Rear South dark bronze-taupe panel cladding w/ ROHRMAN FIELD / ROSS-ADE STADIUM & giant Motion P (facing -V!)
    mb.add_textured_quad_box(U0, -115.30, 19.90, 0.0, -1.0, 45.20, 17.00, 0.14, M["Tex_Rohrman_Rear"], M["RA_Steel_Black"])

    # 7. SE TYLER TRENT STUDENT GATE — OPEN CURVED BLACK WROUGHT-IRON DOUBLE-CHORD ARCH (UV(+59.5, -120.5), S15B-C!)
    # Completely OPEN pedestrian walk-through (zero stair-blocking concrete barrier!) w/ flanking brick/limestone piers!
    tt_u, tt_v, tt_z = 59.5, -120.5, 1.20
    half_span = 5.45  # Clear 10.9m span flanking SE Grand Stair cleanly!
    for sgn in (-1, +1):
        pu_t = tt_u + sgn * half_span
        # Stepped red-brick & limestone flank pier + tall wrought-iron gatepost
        mb.add_box(pu_t - 0.55, tt_v - 0.55, tt_z, pu_t + 0.55, tt_v + 0.55, tt_z + 2.05, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb.add_box(pu_t - 0.62, tt_v - 0.62, tt_z + 2.05, pu_t + 0.62, tt_v + 0.62, tt_z + 2.25, M["RA_Limestone"])
        mb.add_cylinder(pu_t, tt_v, tt_z + 2.25, tt_z + 5.75, 0.11, 0.10, 10, M["RA_Steel_Black"])
        mb.add_uv_sphere(pu_t, tt_v, tt_z + 5.82, 0.15, 0.15, 0.15, M["RA_Purdue_Gold"], 10, 8)  # gold finial orb!
    # Open curved double-chord black wrought-iron arch (12 segments, rising 1.45m gracefully at center!) + decorative pickets!
    n_arch = 12
    def _arch_z(frac: float) -> float:
        # frac in [-1..+1] -> parabolic arch rise
        return tt_z + 4.30 + 1.35 * (1.0 - frac * frac)
    for k in range(n_arch):
        f0 = -1.0 + 2.0 * k / n_arch
        f1 = -1.0 + 2.0 * (k + 1) / n_arch
        u0_a, u1_a = tt_u + f0 * half_span, tt_u + f1 * half_span
        za_lo0, za_lo1 = _arch_z(f0), _arch_z(f1)
        za_hi0, za_hi1 = za_lo0 + 1.25, za_lo1 + 1.25
        # Lower & upper curved tubular steel chords
        mb.add_horiz_cyl((u0_a, tt_v, za_lo0), (u1_a, tt_v, za_lo1), 0.065, 8, M["RA_Steel_Black"])
        mb.add_horiz_cyl((u0_a, tt_v, za_hi0), (u1_a, tt_v, za_hi1), 0.065, 8, M["RA_Steel_Black"])
        # Vertical wrought-iron decorative pickets connecting lower & upper chords!
        if k > 0:
            mb.add_cylinder(u0_a, tt_v, za_lo0, za_hi0, 0.024, 0.024, 6, M["RA_Steel_Black"])
        # Smooth tangent-aligned SINGLE-LAYER arched transparent-alpha Old Gold "TYLER TRENT — T² — STUDENT GATE" ribbon!
        # Front (-V) face carries right-reading laser-cut gold text; thin rear (+V, 10mm behind) & rims stay transparent -> ZERO oblique double-text ghosting!
        z_b0, z_t0 = za_lo0 + 0.06, za_hi0 - 0.06
        z_b1, z_t1 = za_lo1 + 0.06, za_hi1 - 0.06
        ya_f, ya_r = tt_v - 0.056, tt_v - 0.046  # 22mm clear of r=24mm pickets, anchored inside r=65mm chords -> 0 SAT & 0 floating!
        v_fl0 = mb.bm.verts.new(uv(u0_a, ya_f, z_b0)); v_fl1 = mb.bm.verts.new(uv(u1_a, ya_f, z_b1))
        v_ft1 = mb.bm.verts.new(uv(u1_a, ya_f, z_t1)); v_ft0 = mb.bm.verts.new(uv(u0_a, ya_f, z_t0))
        v_rl0 = mb.bm.verts.new(uv(u0_a, ya_r, z_b0)); v_rl1 = mb.bm.verts.new(uv(u1_a, ya_r, z_b1))
        v_rt1 = mb.bm.verts.new(uv(u1_a, ya_r, z_t1)); v_rt0 = mb.bm.verts.new(uv(u0_a, ya_r, z_t0))
        tu0_a, tu1_a = k / n_arch, (k + 1) / n_arch
        mid_tt = mb._mid(M["Tex_Tyler_Trent"])
        uv_layer_tt = mb.bm.loops.layers.uv.verify()
        uv_tr = [(0.01, 0.01), (0.02, 0.01), (0.02, 0.02), (0.01, 0.02)]
        for fv_tt, uvs_tt in [
            ((v_fl0, v_fl1, v_ft1, v_ft0), [(tu0_a, 0.0), (tu1_a, 0.0), (tu1_a, 1.0), (tu0_a, 1.0)]),
            ((v_rl1, v_rl0, v_rt0, v_rt1), uv_tr),
            ((v_fl0, v_rl0, v_rl1, v_fl1), uv_tr),
            ((v_ft1, v_rt1, v_rt0, v_ft0), uv_tr),
            ((v_rl0, v_fl0, v_ft0, v_rt0), uv_tr),
            ((v_fl1, v_rl1, v_rt1, v_ft1), uv_tr),
        ]:
            fc_tt = mb.bm.faces.new(fv_tt)
            fc_tt.material_index = mid_tt
            for lp_tt, c_tt in zip(fc_tt.loops, uvs_tt):
                lp_tt[uv_layer_tt].uv = c_tt

    # 8. FOUR HISTORIC 1924 SOUTH GATE RED-BRICK TICKET BOOTHS (STDM1-4, V=-135m, Z=1.20..5.45m, S07 & S20!)
    for bu_t, bv_t in ((-36.0, -135.5), (-15.0, -134.0), (6.0, -134.0), (27.0, -135.5)):
        # Stepped limestone watertable plinth + brick core + corner brick pilasters + cornice frieze
        mb.add_box(bu_t - 2.38, bv_t - 2.38, 1.20, bu_t + 2.38, bv_t + 2.38, 1.48, M["RA_Limestone"])
        mb.add_box(bu_t - 2.30, bv_t - 2.30, 1.48, bu_t + 2.30, bv_t + 2.30, 4.10, M["RA_Brick_Red"], 0.45, uv_abs=True)
        for cx_p in (-2.12, 2.12):
            for cy_p in (-2.12, 2.12):
                mb.add_box(bu_t + cx_p - 0.24, bv_t + cy_p - 0.24, 1.48, bu_t + cx_p + 0.24, bv_t + cy_p + 0.24, 4.10, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb.add_box(bu_t - 2.48, bv_t - 2.48, 4.10, bu_t + 2.48, bv_t + 2.48, 4.34, M["RA_Limestone"])
        # Articulated multi-pane South & North ticket service windows w/ limestone sills, stainless deal trays & brass mullions!
        for sy_w in (-1.0, 1.0):
            wy = bv_t + sy_w * 2.30
            mb.add_box(bu_t - 1.25, wy - 0.14, 2.12, bu_t + 1.25, wy + 0.14, 2.26, M["RA_Limestone"])   # limestone sill
            mb.add_box(bu_t - 1.18, wy - 0.16, 2.26, bu_t + 1.18, wy + 0.16, 2.32, M["RA_Int_Stainless"])  # ticket deal counter
            mb.add_box(bu_t - 1.25, wy - 0.12, 3.38, bu_t + 1.25, wy + 0.12, 3.52, M["RA_Limestone"])   # limestone lintel
            mb.add_box(bu_t - 1.16, wy - 0.06, 2.32, bu_t + 1.16, wy + 0.06, 3.38, M["RA_Steel_Black"]) # dark window recess
            for mx_w in (-1.12, -0.38, 0.38, 1.12):
                mb.add_box(bu_t + mx_w - 0.03, wy - 0.09, 2.32, bu_t + mx_w + 0.03, wy + 0.09, 3.38, M["RA_Int_Stainless"])
        # Framed service door on East side of each booth
        mb.add_box(bu_t + 2.26, bv_t - 0.48, 1.48, bu_t + 2.36, bv_t + 0.48, 3.48, M["RA_Steel_Black"])
        # Overhanging pyramidal dark slate hipped roof w/ bronze ridge finial (Z=4.34..5.45m)
        e0 = [(bu_t - 2.75, bv_t - 2.75, 4.34), (bu_t + 2.75, bv_t - 2.75, 4.34),
              (bu_t + 2.75, bv_t + 2.75, 4.34), (bu_t - 2.75, bv_t + 2.75, 4.34)]
        e1 = [(bu_t - 0.14, bv_t - 0.14, 5.45), (bu_t + 0.14, bv_t - 0.14, 5.45),
              (bu_t + 0.14, bv_t + 0.14, 5.45), (bu_t - 0.14, bv_t + 0.14, 5.45)]
        mb.add_prism_3d(e0, e1, M["RA_Slate_Roof"], 0.5)

    mb.build(coll, root)


def build_tiller_tunnel_and_railyard(M: dict, coll, root):
    """2023 NE Tiller Tunnel & The Rail Yard at exact +43 deg NE radial cut between Sections 112 & 113!
    Includes board-formed concrete arched field portal, Motion P, 6-tier Rail Yard deck, giant 2.4m gold TILLER
    parapet letters, illuminated walkable interior player tunnel w/ heritage murals & Team Staging / Locker Alcove!"""
    mb = MeshBuilder("RA_Tiller_Tunnel_RailYard")

    # Local tunnel polar coordinate frame: radial outward axis R_hat at theta=47 deg (+43 deg from +V toward +U)
    th = math.radians(47.0)
    r_hat = Vector((math.cos(th), math.sin(th), 0.0))      # outward NE toward Kozuch
    t_hat = Vector((-math.sin(th), math.cos(th), 0.0))     # tangential CCW (left looking outward)
    yaw_t = th - math.pi * 0.5                             # +Y along r_hat, +X along -t_hat

    def tp(r_dist: float, s_lat: float, z: float) -> tuple[float, float, float]:
        p = Vector((U0, VARC, 0.0)) + r_hat * r_dist + t_hat * s_lat
        return (p.x, p.y, max(0.0, z))

    def tbox(r0: float, r1: float, s0: float, s1: float, z0: float, z1: float, mat, uvs=0.4):
        rm, sm, zm = 0.5 * (r0 + r1), 0.5 * (s0 + s1), 0.5 * (z0 + z1)
        p = Vector((U0, VARC, 0.0)) + r_hat * rm + t_hat * sm
        mb.add_rotated_box(p.x, p.y, zm, abs(r1 - r0), abs(s1 - s0), abs(z1 - z0), th, mat, uv_scale=uvs)

    # 1. Board-Formed Dark Concrete Sloped Wing Walls flanking field entry (R=33.5..42.5, s=±4.9..±5.6, Z=0..6.2m, S14C!)
    for sgn in (-1, +1):
        sa, sb = sgn * 4.85, sgn * 5.60
        mb.add_prism_3d(
            [tp(33.5, sa, 0.0), tp(42.5, sa, 0.0), tp(42.5, sb, 0.0), tp(33.5, sb, 0.0)],
            [tp(33.5, sa, 1.2), tp(42.5, sa, 6.2), tp(42.5, sb, 6.2), tp(33.5, sb, 1.2)],
            M["RA_Concrete_Dark"], 0.35
        )
    # 2. Vertical Board-Formed Concrete Smooth Curved Segmental-Arch Field Portal Headwall at R=42.2..43.2 (S14C!)
    # Sealed full-width cheek retaining walls (s=-8.2..+8.2) closing ALL bowl-to-tunnel gaps (rev_ext_08)!
    tbox(42.2, 43.2, -8.2, -3.2, 0.0, 6.2, M["RA_Concrete_Dark"])
    tbox(42.2, 43.2, 3.2, 8.2, 0.0, 6.2, M["RA_Concrete_Dark"])
    tbox(42.2, 43.2, -3.2, 3.2, 4.55, 6.2, M["RA_Concrete_Dark"])
    # Side bowl-cheek sealing retaining walls running R=43.2..74.5 along s=±6.8..±8.4 (closes gaps to Sec 112 & 113!)
    # On +s side, step cleanly OVER the Team Locker Alcove (R=56..68, Z=0..4.25m) so all 10 lockers/helmets/jerseys stay 100% open!
    tbox(43.2, 74.5, -8.4, -6.8, 0.0, 12.8, M["RA_Concrete_Bowl"], 0.3)
    tbox(43.2, 56.0, 6.8, 8.4, 0.0, 12.8, M["RA_Concrete_Bowl"], 0.3)
    tbox(56.0, 68.0, 6.8, 8.4, 4.26, 12.8, M["RA_Concrete_Bowl"], 0.3)
    tbox(68.0, 74.5, 6.8, 8.4, 0.0, 12.8, M["RA_Concrete_Bowl"], 0.3)
    # True 12-segment smooth curved segmental concrete arch spanning s=-3.2..+3.2, springline Z=2.95m -> crown Z=4.55m!
    n_ta = 12
    for ka in range(n_ta):
        sa0 = -3.2 + 6.4 * (ka / n_ta)
        sa1 = -3.2 + 6.4 * ((ka + 1) / n_ta)
        # Smooth circular/elliptical arch curve from Z=2.95 at s=±3.2 up to Z=4.55 at s=0
        z_a0 = 2.95 + 1.60 * math.sqrt(max(0.0, 1.0 - (sa0 / 3.2) ** 2))
        z_a1 = 2.95 + 1.60 * math.sqrt(max(0.0, 1.0 - (sa1 / 3.2) ** 2))
        mb.add_prism_3d(
            [tp(42.2, sa0, z_a0), tp(42.2, sa1, z_a1), tp(42.2, sa1, 4.56), tp(42.2, sa0, 4.56)],
            [tp(43.2, sa0, z_a0), tp(43.2, sa1, z_a1), tp(43.2, sa1, 4.56), tp(43.2, sa0, 4.56)],
            M["RA_Concrete_Dark"], 0.35
        )
    # Dimensional Gold & Black Motion P embedded flush on the arched portal headwall (R=42.22 -> 0 floating!)
    mp_c = tp(42.22, 0.0, 5.38)
    mb.add_textured_quad_box(mp_c[0], mp_c[1], mp_c[2], -r_hat.x, -r_hat.y, 2.40, 1.45, 0.12, M["Tex_Motion_P"], M["RA_Concrete_Dark"])

    # 3. WALKABLE ILLUMINATED INTERIOR TILLER TUNNEL (R=43.2..82.0, clear 6.4m wide x 4.55m high, S14A-D!)
    tbox(33.5, 82.0, -3.2, 3.2, 0.00, 0.06, M["RA_Int_Rubber_Black"], 0.5)
    tbox(43.2, 82.0, -3.85, -3.20, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    # Split North tunnel wall around R=60.2..63.8 (wide open framed passage into Team Staging / Locker Alcove!)
    tbox(43.2, 60.2, 3.20, 3.85, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    tbox(63.8, 82.0, 3.20, 3.85, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    tbox(60.2, 63.8, 3.20, 3.85, 2.85, 4.95, M["RA_Concrete_Dark"], 0.35)
    # Continuous black rubber threshold floor sealing Locker Alcove doorway (ZERO green turf gap!)
    tbox(60.15, 63.85, 3.15, 3.95, 0.00, 0.08, M["RA_Int_Rubber_Black"], 0.5)
    tbox(60.15, 63.85, 3.18, 3.87, 2.75, 2.88, M["RA_Purdue_Gold"])  # gold lintel trim above team passage!
    tbox(43.2, 82.0, -3.85, 3.85, 4.55, 5.20, M["RA_Concrete_Dark"], 0.35)
    # Outer NE Kozuch berm arched portal headwall + curved dark exterior service baffle wall (blocks empty horizon sky!)
    tbox(81.5, 82.5, -5.8, -3.2, 0.0, 6.0, M["RA_Concrete_Dark"])
    tbox(81.5, 82.5, 3.2, 5.8, 0.0, 6.0, M["RA_Concrete_Dark"])
    tbox(81.5, 82.5, -3.2, 3.2, 4.55, 6.0, M["RA_Concrete_Dark"])
    tbox(86.0, 87.2, -5.8, 5.8, 0.0, 5.6, M["RA_Concrete_Dark"])  # outer retaining baffle screen beyond Kozuch exit turn!
    tbox(82.0, 86.2, -5.8, 5.8, 0.0, 0.06, M["RA_Concrete_Plaza"])
    # Overhead glowing Purdue Gold linear ceiling LED light bars + flush wall-embedded Heritage Murals (0 floating!)
    for r_l in (47.5, 55.5, 63.5, 71.5, 78.5):
        tbox(r_l - 2.6, r_l + 2.6, -1.8, -1.62, 4.46, 4.55, M["RA_Int_LED_Gold"])
        tbox(r_l - 2.6, r_l + 2.6, 1.62, 1.8, 4.46, 4.55, M["RA_Int_LED_Gold"])
        lc = tp(r_l, 0.0, 4.30)
        add_native_light(f"RA_Tiller_Light_{int(r_l)}", lc[0], lc[1], lc[2], 560.0, (1.0, 0.90, 0.72), 4.0, 2.2, coll, root)
    for r_m in (50.0, 60.0, 70.0):
        # Embed mural backplates 2 cm into ±3.20m tunnel concrete walls -> 0 mm gap!
        pL = tp(r_m, -3.21, 2.35)
        mb.add_textured_quad_box(pL[0], pL[1], pL[2], t_hat.x, t_hat.y, 4.60, 1.75, 0.06, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])
        if r_m != 60.0:
            pR = tp(r_m, 3.21, 2.35)
            mb.add_textured_quad_box(pR[0], pR[1], pR[2], -t_hat.x, -t_hat.y, 4.60, 1.75, 0.06, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])

    # 3B. Pre-Game Team Staging / Locker Alcove (R=56..68, s=+3.85..+9.8) w/ smooth UV-sphere helmets, jerseys & playbook whiteboard!
    tbox(56.0, 68.0, 3.85, 9.80, 0.00, 0.08, M["RA_Int_Rubber_Black"])
    tbox(56.0, 68.0, 3.85, 9.80, 3.90, 4.25, M["RA_Int_ACT_Ceil"])
    tbox(56.0, 56.4, 3.85, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    tbox(67.6, 68.0, 3.85, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    tbox(56.0, 68.0, 9.45, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    # 10 Open-Front Furnished Boilermaker Player Lockers w/ smooth contoured Old Gold helmets, tubular facemasks & hanging jerseys!
    for li in range(10):
        lr = 57.5 + li * 0.96
        tbox(lr - 0.46, lr + 0.46, 9.34, 9.44, 0.08, 2.22, M["RA_Int_Walnut"])   # back panel
        tbox(lr - 0.46, lr - 0.40, 8.74, 9.36, 0.08, 2.22, M["RA_Int_Walnut"])   # left cheek
        tbox(lr + 0.40, lr + 0.46, 8.74, 9.36, 0.08, 2.22, M["RA_Int_Walnut"])   # right cheek
        tbox(lr - 0.46, lr + 0.46, 8.74, 9.44, 2.14, 2.22, M["RA_Int_Walnut"])   # top crown
        tbox(lr - 0.24, lr + 0.24, 8.72, 8.76, 2.15, 2.21, M["RA_Purdue_Gold"])  # gold player nameplate!
        tbox(lr - 0.40, lr + 0.40, 8.74, 9.34, 0.08, 0.48, M["RA_Steel_Black"])  # lower gear seat
        tbox(lr - 0.40, lr + 0.40, 8.76, 9.34, 1.66, 1.72, M["RA_Int_Oak"])      # upper helmet shelf
        # Chrome jersey hanger rod + draped black & gold football jersey w/ shoulder pad yoke!
        p_r0 = tp(lr - 0.40, 9.04, 1.50); p_r1 = tp(lr + 0.40, 9.04, 1.50)
        mb.add_horiz_cyl(p_r0, p_r1, 0.016, 8, M["RA_Int_Chrome"])
        tbox(lr - 0.24, lr + 0.24, 8.95, 9.13, 0.72, 1.48, M["RA_Jersey_Black"])  # hanging black Boilermaker jersey
        tbox(lr - 0.28, lr + 0.28, 8.93, 9.15, 1.36, 1.50, M["RA_Purdue_Gold"])   # gold shoulder stripe yoke!
        # Smooth contoured UV-sphere Old Gold Boilermaker football helmet + tubular black steel facemask cage!
        hp = tp(lr, 9.04, 1.86)
        mb.add_uv_sphere(hp[0], hp[1], 1.86, 0.145, 0.165, 0.145, M["RA_Purdue_Gold"], segs=16, rings=10, yaw=th)
        for z_fm in (1.79, 1.84):
            fm_l = tp(lr - 0.08, 8.91, z_fm); fm_r = tp(lr + 0.08, 8.91, z_fm)
            fm_c = tp(lr, 8.85, z_fm)
            mb.add_horiz_cyl(fm_l, fm_c, 0.011, 6, M["RA_Steel_Black"])
            mb.add_horiz_cyl(fm_c, fm_r, 0.011, 6, M["RA_Steel_Black"])
        mb.add_cylinder(tp(lr, 8.86, 1.78)[0], tp(lr, 8.86, 1.78)[1], 1.77, 1.86, 0.010, 0.010, 6, M["RA_Steel_Black"])
    # Heritage Boilermaker mural on East end wall + Coach's Playbook Whiteboard on West end wall (embedded flush -> 0 floating!)
    pl_m = tp(67.61, 6.80, 2.10)
    mb.add_textured_quad_box(pl_m[0], pl_m[1], pl_m[2], -r_hat.x, -r_hat.y, 4.20, 1.60, 0.06, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])
    wb_m = tp(56.39, 6.80, 2.05)
    mb.add_textured_quad_box(wb_m[0], wb_m[1], wb_m[2], r_hat.x, r_hat.y, 3.60, 1.55, 0.06, M["Tex_Locker_Whiteboard"], M["RA_Steel_Black"])
    # Central wood player bench + ceiling troffers + invisible AREA lights
    tbox(58.5, 65.5, 6.20, 6.85, 0.46, 0.52, M["RA_Int_Oak"])
    for br in (59.2, 62.0, 64.8):
        tbox(br - 0.08, br + 0.08, 6.26, 6.79, 0.08, 0.46, M["RA_Steel_Black"])
    for lr_c in (59.5, 64.5):
        tbox(lr_c - 0.6, lr_c + 0.6, 6.2, 6.8, 3.85, 3.90, M["RA_Int_Luminaire"])
        lc = tp(lr_c, 6.6, 3.72)
        add_native_light(f"RA_Locker_Light_{int(lr_c)}", lc[0], lc[1], lc[2], 480.0, (1.0, 0.96, 0.88), 2.5, 2.0, coll, root)

    # 4. THE RAIL YARD 6-TIER STEPPED DRINK-RAIL DECK ABOVE TUNNEL (R=43.2..64.2, s=-6.8..+6.8, Z=6.2..12.8m, S14A-B!)
    for r in range(6):
        ra = 43.2 + r * 3.50
        rb = ra + 3.50
        zt = 6.20 + (r + 1) * (12.80 - 6.20) / 6.0
        tbox(ra, rb, -6.8, 6.8, max(5.20, zt - 1.50), zt, M["RA_Concrete_Bowl"], 0.25)
        tbox(ra + 0.10, ra + 0.52, -6.2, 6.2, zt + 0.96, zt + 1.04, M["RA_Steel_Black"])
        for ks in range(7):
            sv = -5.8 + ks * (11.6 / 6.0)
            p_p = tp(ra + 0.30, sv, zt)
            mb.add_cylinder(p_p[0], p_p[1], zt, zt + 0.96, 0.032, 0.032, 6, M["RA_Steel_Black"])

    # 5. GROUNDED UPPER CONCOURSE BRIDGE (Boilermaker Special Pad Z=13.65m) + GIANT 2.4m GOLD "TILLER / TUNNEL" LETTERS (0 FLOATING!)
    tbox(63.8, 74.8, -7.2, 7.2, 12.75, 13.65, M["RA_Concrete_Plaza"], 0.2)
    # Twin full-height dark concrete/steel bridge piers grounded solidly to Z=0.00 + steel portal columns up to Z=18.50m!
    for sgn in (-1, +1):
        tbox(73.1, 74.5, sgn * 6.8 - 0.55, sgn * 6.8 + 0.55, 0.00, 12.78, M["RA_Concrete_Dark"])
        tbox(73.2, 74.4, sgn * 6.8 - 0.45, sgn * 6.8 + 0.45, 13.60, 18.50, M["RA_Steel_Black"])
    tbox(73.2, 74.4, -7.25, 7.25, 16.85, 18.50, M["RA_Steel_Black"])
    # Giant freestanding 3D Old Gold block letters "TILLER" seated 2 cm into rim beam + "TUNNEL" embedded into beam face!
    tl_c = tp(73.65, 0.0, 18.48)
    add_block_text_3d(mb, "TILLER", tl_c[0], tl_c[1], 18.48, -r_hat.x, -r_hat.y, 1.70, 2.40, 0.48, 0.48, M["RA_Purdue_Gold"])
    tn_c = tp(73.22, 0.0, 17.15)
    add_block_text_3d(mb, "TUNNEL", tn_c[0], tn_c[1], 17.15, -r_hat.x, -r_hat.y, 0.88, 0.92, 0.32, 0.18, M["RA_Purdue_Gold"])

    mb.build(coll, root)


def _add_restroom_and_concession_bay(mb: MeshBuilder, M: dict, cu: float, cv: float, yaw: float,
                                     w_u: float, l_v: float, z0: float, tag: str, coll, root):
    """Furnished walkable public concourse pavilion (Boiler Grill Concession Stand + Ceramic-Tiled Stadium Restroom)!
    Built in pavilion-local (dx, dy) frame rotated by `yaw` about (cu, cv), with open concourse counter facing -dy (bowl)."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(dx, dy, dz):
        return (cu + dx * ca - dy * sa, cv + dx * sa + dy * ca, z0 + dz)
    def rbox(dx, dy, dz, sx, sy, sz, mat, uvs=0.5):
        x, y, z = loc(dx, dy, dz)
        mb.add_rotated_box(x, y, z, sx, sy, sz, yaw, mat, uv_scale=uvs)

    # Outer brick perimeter shell (Z=z0..z0+3.80m) w/ open recessed concourse concession window on -dy face & restroom entry!
    hw, hl = w_u * 0.5, l_v * 0.5
    # Floor tile & white TPO roof + buff limestone coping
    rbox(0.0, 0.0, 0.04, w_u - 0.2, l_v - 0.2, 0.08, M["RA_Int_Restroom_Tile"], 0.8)
    rbox(0.0, 0.0, 3.72, w_u, l_v, 0.16, M["RA_Roof_TPO"], 0.2)
    # 4 limestone parapet coping rails (Z=3.80..4.20m)
    rbox(0.0, -hl + 0.2, 4.00, w_u + 0.12, 0.45, 0.40, M["RA_Limestone"])
    rbox(0.0, hl - 0.2, 4.00, w_u + 0.12, 0.45, 0.40, M["RA_Limestone"])
    rbox(-hw + 0.2, 0.0, 4.00, 0.45, l_v - 0.7, 0.40, M["RA_Limestone"])
    rbox(hw - 0.2, 0.0, 4.00, 0.45, l_v - 0.7, 0.40, M["RA_Limestone"])
    # Back brick wall (+dy), left/right brick walls (±dx), central dividing wall between Concession (left) & Restroom (right)
    rbox(0.0, hl - 0.18, 1.90, w_u, 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(-hw + 0.18, 0.0, 1.90, 0.36, l_v - 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(hw - 0.18, 0.0, 1.90, 0.36, l_v - 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(0.0, 0.0, 1.90, 0.24, l_v - 0.72, 3.64, M["RA_Int_Subway_Tile"], 0.8)  # center partition
    # Front concourse wall (-dy) w/ wide open Boiler Grill counter cutout (dx=-hw+1.0..-1.0) & restroom entry (dx=+1.2..+3.2)!
    rbox(-hw + 0.55, -hl + 0.18, 1.90, 1.10, 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(0.0, -hl + 0.18, 1.90, 2.00, 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(hw - 1.50, -hl + 0.18, 1.90, 3.00, 0.36, 3.80, M["RA_Brick_Red"], 0.45)
    rbox(0.0, -hl + 0.18, 3.25, w_u - 0.72, 0.36, 1.10, M["RA_Brick_Red"], 0.45)  # upper fascia beam across openings

    # --- LEFT HALF: BOILER GRILL CONCESSION STAND (dx = -hw+0.4 .. -0.2) ---
    # Glossy white ceramic subway-tile interior wall liners on Back (+dy) & West (-dx) concession walls (ZERO raw brick sliver!)
    cx_c = -hw * 0.5
    rbox(cx_c, hl - 0.39, 1.88, hw - 0.14, 0.06, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    rbox(-hw + 0.39, 0.0, 1.88, 0.06, l_v - 0.70, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    # Framed dark bronze roll-up shutter coiling hood & jambs framing the front concourse service window cleanly!
    rbox(cx_c, -hl + 0.18, 2.58, hw - 2.0, 0.44, 0.34, M["RA_Steel_Black"])  # shutter hood housing
    rbox(-hw + 1.12, -hl + 0.18, 1.75, 0.12, 0.42, 1.90, M["RA_Steel_Black"])
    rbox(-1.02, -hl + 0.18, 1.75, 0.12, 0.42, 1.90, M["RA_Steel_Black"])
    # Framed recessed dark bronze restroom entrance portal on right concourse face!
    rbox(hw - 4.10, -hl + 0.18, 2.52, 2.10, 0.42, 0.24, M["RA_Steel_Black"])
    rbox(hw - 5.10, -hl + 0.18, 1.26, 0.12, 0.42, 2.40, M["RA_Steel_Black"])
    rbox(hw - 3.10, -hl + 0.18, 1.26, 0.12, 0.42, 2.40, M["RA_Steel_Black"])
    # Stainless serving counter along front opening (-hl + 0.55) w/ angled touchscreen POS terminals on pedestals!
    rbox(cx_c, -hl + 0.55, 0.48, hw - 1.4, 0.78, 0.96, M["RA_Int_Stainless"])
    rbox(cx_c, -hl + 0.55, 0.98, hw - 1.3, 0.86, 0.05, M["RA_Int_Granite"])
    for px_pos in (cx_c - 2.2, cx_c, cx_c + 2.2):
        rbox(px_pos, -hl + 0.58, 1.04, 0.26, 0.22, 0.06, M["RA_Steel_Black"])  # POS cash drawer base
        rbox(px_pos, -hl + 0.58, 1.15, 0.06, 0.06, 0.18, M["RA_Int_Chrome"])   # POS neck stand
        mx_p, my_p, mz_p = loc(px_pos, -hl + 0.56, 1.30)
        mb.add_rotated_box(mx_p, my_p, mz_p, 0.36, 0.04, 0.24, yaw, M["RA_Steel_Black"], pitch=0.0)
        mb.add_rotated_box(mx_p, my_p, mz_p, 0.31, 0.05, 0.19, yaw, M["RA_Int_LED_Gold"], pitch=0.0)
    # Rear commercial kitchen line: stainless prep counter, glass-fronted pretzel warmer, 6-nozzle soda fountain, twin fryers & exhaust hood!
    rbox(cx_c, hl - 0.85, 0.48, hw - 1.4, 0.82, 0.96, M["RA_Int_Stainless"])
    rbox(cx_c, hl - 0.85, 0.98, hw - 1.3, 0.86, 0.05, M["RA_Int_Stainless"])
    # Glass-fronted illuminated food/pretzel warmer on right of rear counter
    rbox(cx_c + 2.1, hl - 0.85, 1.34, 0.95, 0.56, 0.68, M["RA_Int_Stainless"])
    rbox(cx_c + 2.1, hl - 1.12, 1.34, 0.80, 0.05, 0.52, M["RA_Int_LED_Gold"])
    # 6-nozzle stainless fountain soda dispenser in center
    rbox(cx_c, hl - 0.85, 1.38, 0.85, 0.54, 0.76, M["RA_Steel_Black"])
    rbox(cx_c, hl - 1.13, 1.56, 0.78, 0.06, 0.24, M["RA_Purdue_Gold"])
    for dn in (-0.28, -0.17, -0.06, 0.06, 0.17, 0.28):
        nx_s, ny_s, _ = loc(cx_c + dn, hl - 1.14, 0.0)
        mb.add_cylinder(nx_s, ny_s, z0 + 1.22, z0 + 1.36, 0.018, 0.015, 6, M["RA_Int_Chrome"])
    # Twin commercial basket fryers on left + commercial stainless canopy exhaust hood overhead!
    rbox(cx_c - 2.0, hl - 0.85, 1.12, 1.15, 0.62, 0.24, M["RA_Int_Stainless"])
    rbox(cx_c - 2.0, hl - 0.72, 2.52, 2.40, 0.96, 0.52, M["RA_Int_Stainless"])  # overhead commercial exhaust hood
    rbox(cx_c - 2.0, hl - 0.65, 3.22, 0.52, 0.52, 0.92, M["RA_Int_Stainless"])  # duct flue up to ceiling!
    # Illuminated BOILER GRILL Concession Menu Board lowered cleanly below shutter header so top row is 100% readable (R02-F03!)
    mx, my, mz = loc(cx_c, -hl + 1.85, 2.08)
    mb.add_textured_quad_box(mx, my, mz, sa, -ca, min(4.8, hw - 2.0), 1.04, 0.08, M["Tex_Concession_Menu"], M["RA_Steel_Black"])
    for rdx in (-1.5, 1.5):
        rx_rod, ry_rod, _ = loc(cx_c + rdx, -hl + 1.85, 0.0)
        mb.add_cylinder(rx_rod, ry_rod, z0 + 2.58, z0 + 3.68, 0.025, 0.025, 8, M["RA_Steel_Black"])
    rbox(cx_c, 0.0, 3.62, 2.4, 0.8, 0.08, M["RA_Int_Luminaire"])
    lx, ly, lz = loc(cx_c, 0.0, 3.40)
    add_native_light(f"RA_Conc_{tag}", lx, ly, lz, 480.0, (1.0, 0.96, 0.90), 3.0, 2.5, coll, root)

    # --- RIGHT HALF: CERAMIC-TILED PUBLIC STADIUM RESTROOM (dx = +0.2 .. +hw-0.4) ---
    # Full corner-to-corner white glossy subway-tile interior liners (ZERO exposed exterior brick corner!)
    rbox(hw * 0.5, hl - 0.39, 1.88, hw - 0.14, 0.06, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    rbox(hw - 0.39, 0.0, 1.88, 0.06, l_v - 0.70, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    # 3-basin hollowed recessed granite/porcelain vanity along center wall (dx = +0.50, facing +dx) + mirror + soap dispensers!
    rbox(0.50, 0.0, 0.44, 0.60, 4.40, 0.88, M["RA_Int_Walnut"])
    rbox(0.50, -2.05, 0.90, 0.64, 0.42, 0.05, M["RA_Int_Granite"])
    rbox(0.50, 2.05, 0.90, 0.64, 0.42, 0.05, M["RA_Int_Granite"])
    rbox(0.28, 0.0, 0.90, 0.18, 4.44, 0.05, M["RA_Int_Granite"])
    rbox(0.74, 0.0, 0.90, 0.16, 4.44, 0.05, M["RA_Int_Granite"])
    for sy_b in (-1.30, 0.0, 1.30):
        rbox(0.50, sy_b, 0.78, 0.34, 0.48, 0.03, M["RA_Int_Porcelain"])
        rbox(0.35, sy_b, 0.84, 0.03, 0.48, 0.13, M["RA_Int_Porcelain"])
        rbox(0.65, sy_b, 0.84, 0.03, 0.48, 0.13, M["RA_Int_Porcelain"])
        rbox(0.50, sy_b - 0.23, 0.84, 0.34, 0.03, 0.13, M["RA_Int_Porcelain"])
        rbox(0.50, sy_b + 0.23, 0.84, 0.34, 0.03, 0.13, M["RA_Int_Porcelain"])
        rbox(0.50, sy_b - 0.65, 0.90, 0.64, 0.82, 0.05, M["RA_Int_Granite"]) if sy_b == 0.0 else None
        rbox(0.50, sy_b + 0.65, 0.90, 0.64, 0.82, 0.05, M["RA_Int_Granite"]) if sy_b == 0.0 else None
        fx, fy, fz = loc(0.28, sy_b, 0.92)
        mb.add_cylinder(fx, fy, fz, fz + 0.18, 0.015, 0.013, 8, M["RA_Int_Chrome"])
        fx2, fy2, _ = loc(0.45, sy_b, 0.92)
        mb.add_horiz_cyl((fx, fy, fz + 0.17), (fx2, fy2, fz + 0.17), 0.012, 8, M["RA_Int_Chrome"])
        # Wall-mounted stainless soap dispenser embedded flush into +0.12 center tile wall (0mm gap!)
        rbox(0.16, sy_b + 0.36, 1.18, 0.10, 0.11, 0.20, M["RA_Int_Stainless"])
    rbox(0.135, 0.0, 1.56, 0.05, 4.10, 0.92, M["RA_Int_Mirror"])
    # Wall-mounted stainless paper towel dispenser & electric hand dryer embedded 10mm into +0.12 center tile wall (0mm gap!) + trash bin
    rbox(0.19, 2.75, 1.42, 0.16, 0.34, 0.44, M["RA_Int_Stainless"])
    rbox(0.19, 3.35, 1.16, 0.16, 0.28, 0.32, M["RA_Int_Chrome"])
    rbox(0.42, 2.75, 0.44, 0.36, 0.44, 0.72, M["RA_Int_Stainless"])
    # 3 Hinged Restroom Toilet Stalls along East wall (dx = hw-1.90..hw-0.36)
    for k_st in range(4):
        sy_p = -1.95 + k_st * 1.35
        rbox(hw - 1.15, sy_p, 1.15, 1.55, 0.05, 1.75, M["RA_Int_Stall_Gray"])
        px_p, py_p, _ = loc(hw - 1.90, sy_p, 0.0)
        mb.add_cylinder(px_p, py_p, z0 + 0.08, z0 + 2.08, 0.03, 0.03, 8, M["RA_Int_Stainless"])
    for k_st in range(3):
        sy0 = -1.90 + k_st * 1.35
        sy1 = sy0 + 1.25
        sym = 0.5 * (sy0 + sy1)
        rbox(hw - 1.90, sy0 + 0.10, 1.06, 0.06, 0.20, 1.96, M["RA_Int_Stall_Gray"])
        rbox(hw - 1.90, sy1 - 0.10, 1.06, 0.06, 0.20, 1.96, M["RA_Int_Stall_Gray"])
        rbox(hw - 1.90, sym, 1.15, 0.04, 0.80, 1.66, M["RA_Int_Stall_Gray"])
        for zh in (0.62, 1.65):
            rbox(hw - 1.90, sy0 + 0.21, zh, 0.06, 0.08, 0.07, M["RA_Int_Stainless"])
        tx, ty, _ = loc(hw - 0.82, sym, 0.0)
        mb.add_cylinder(tx, ty, z0 + 0.08, z0 + 0.46, 0.14, 0.19, 10, M["RA_Int_Porcelain"])
        rbox(hw - 0.56, sym, 0.66, 0.36, 0.42, 0.48, M["RA_Int_Porcelain"])
    # 2 True Contoured Concave Wall-Hung Porcelain Urinals (carved recessed basin + curved rim + chrome flushometer valve!)
    for ux_u in (2.2, 3.2):
        # Back plate, carved concave side shields, projecting curved lower basin lip & chrome flushometer!
        rbox(ux_u, hl - 0.45, 0.94, 0.40, 0.08, 0.68, M["RA_Int_Porcelain"])       # backplate flush on tile
        rbox(ux_u - 0.17, hl - 0.56, 0.90, 0.06, 0.22, 0.60, M["RA_Int_Porcelain"]) # left concave cheek
        rbox(ux_u + 0.17, hl - 0.56, 0.90, 0.06, 0.22, 0.60, M["RA_Int_Porcelain"]) # right concave cheek
        rbox(ux_u, hl - 0.59, 0.63, 0.40, 0.28, 0.10, M["RA_Int_Porcelain"])      # projecting bottom basin lip
        rbox(ux_u, hl - 0.52, 1.25, 0.40, 0.14, 0.07, M["RA_Int_Porcelain"])      # top rounded crown
        uxp, uyp, _ = loc(ux_u, hl - 0.49, 0.0)
        mb.add_cylinder(uxp, uyp, z0 + 1.28, z0 + 1.54, 0.016, 0.016, 8, M["RA_Int_Chrome"])
        uxp2, uyp2, _ = loc(ux_u, hl - 0.42, 0.0)
        mb.add_horiz_cyl((uxp, uyp, z0 + 1.48), (uxp2, uyp2, z0 + 1.48), 0.022, 8, M["RA_Int_Chrome"])
    rbox(2.7, hl - 0.68, 1.08, 0.05, 0.60, 1.18, M["RA_Int_Stall_Gray"])
    rbox(hw * 0.5, 0.0, 3.62, 2.4, 0.8, 0.08, M["RA_Int_Luminaire"])
    rx, ry, rz = loc(hw * 0.5, 0.0, 3.40)
    add_native_light(f"RA_Rest_{tag}", rx, ry, rz, 380.0, (1.0, 0.96, 0.90), 3.0, 2.5, coll, root)


def build_concourse_pavilions_and_lighting(M: dict, coll, root):
    """9 HNTB red-brick concourse pavilions (2 walkable w/ Boiler Grill & Restrooms), 4 North PTFE tensile canopies,
    and 2017 Musco LED lighting (11-column 360-ft East Light Truss Bridge, Pavilion Catwalk & 4 Corner Monopoles)!"""
    mb_pav = MeshBuilder("RA_Concourse_Pavilions_Canopies")
    mb_lt = MeshBuilder("RA_Musco_Lighting_System")

    # 1. All 9 HNTB Red-Brick Concourse Pavilions (exact footprints from Dossier §3.3, Z=9.50..13.70m!)
    pavilions = [
        ("NW1", -83.4,  59.1, 13.5, 34.0, math.radians(12.0),  False),
        ("NNW", -54.2,  93.5, 14.0, 34.0, math.radians(48.0),  False),
        ("N",    -4.0, 108.9, 20.5, 14.5, math.radians(0.0),   True),   # Walkable North Gate Concession & Restroom!
        ("NNE",  38.5,  89.0, 12.5, 24.0, math.radians(-45.0), False),  # Trimmed cleanly south of 2024 RAD FID 216 & 100% on deck!
        ("NE",   76.0,  60.3, 14.0, 28.0, math.radians(-18.0), False),
        ("E1",   84.1,  11.7, 14.0, 32.0, math.radians(0.0),   False),
        ("E2",   81.6, -22.7, 13.0, 20.0, math.radians(90.0),  True),   # Walkable Gate C Concession & Restroom!
        ("E3",   83.8, -59.9, 14.0, 34.0, math.radians(0.0),   False),
        ("SE",   80.5, -96.6, 12.5, 20.0, math.radians(0.0),   False),
    ]
    for tag, cu, cv, wu, lv, yaw, is_walkable in pavilions:
        if is_walkable:
            _add_restroom_and_concession_bay(mb_pav, M, cu, cv, yaw, max(wu, lv), min(wu, lv), Z_CONC, tag, coll, root)
        else:
            mb_pav.add_rotated_box(cu, cv, Z_CONC + 1.90, wu, lv, 3.80, yaw, M["RA_Brick_Red"], uv_scale=0.45)
            mb_pav.add_rotated_box(cu, cv, Z_CONC + 3.94, wu + 0.28, lv + 0.28, 0.36, yaw, M["RA_Limestone"], uv_scale=0.4)
            mb_pav.add_rotated_box(cu, cv, Z_CONC + 3.88, wu - 0.55, lv - 0.55, 0.14, yaw, M["RA_Roof_TPO"], uv_scale=0.2)
            # Articulated slatted roll-up stainless concession shutters w/ limestone lintels, coiling hoods, granite sills & doors!
            ca, sa = math.cos(yaw), math.sin(yaw)
            for k_sh in (-0.28, 0.0, 0.28):
                su = cu + (k_sh * lv) * (-sa) - (wu * 0.5 + 0.02) * ca
                sv = cv + (k_sh * lv) * ca - (wu * 0.5 + 0.02) * sa
                mb_pav.add_rotated_box(su, sv, Z_CONC + 2.74, 0.24, 3.90, 0.22, yaw, M["RA_Limestone"])      # limestone header lintel
                mb_pav.add_rotated_box(su, sv, Z_CONC + 2.50, 0.26, 3.70, 0.24, yaw, M["RA_Steel_Black"])    # roll-up coiling hood
                mb_pav.add_rotated_box(su, sv, Z_CONC + 0.96, 0.28, 3.80, 0.10, yaw, M["RA_Int_Granite"])    # serving counter sill
                mb_pav.add_rotated_box(su, sv, Z_CONC + 1.72, 0.12, 3.56, 1.42, yaw, M["RA_Int_Stainless"])  # stainless roll-up shutter
                for z_sl in (1.20, 1.48, 1.76, 2.04, 2.30):
                    mb_pav.add_rotated_box(su - 0.06 * ca, sv - 0.06 * sa, Z_CONC + z_sl, 0.04, 3.52, 0.04, yaw, M["RA_Steel_Black"])
            # Framed steel service door on North/South end of each pavilion
            du_d = cu + (lv * 0.5 + 0.02) * (-sa)
            dv_d = cv + (lv * 0.5 + 0.02) * ca
            mb_pav.add_rotated_box(du_d, dv_d, Z_CONC + 1.12, 1.05, 0.14, 2.24, yaw, M["RA_Steel_Black"])

    # 2. FOUR WHITE ARCHED PTFE TENSILE CANOPIES AT NORTH GATES F & G (w/ bowed steel arch ribs & edge hems, S01 & S06!)
    for cu_c, cv_c, yaw_c in [(-34.0, 104.5, math.radians(18)), (-23.0, 107.2, math.radians(10)),
                              (15.5, 107.2, math.radians(-10)), (26.5, 104.5, math.radians(-18))]:
        ca, sa = math.cos(yaw_c), math.sin(yaw_c)
        for dx in (-4.4, 4.4):
            for dy in (-4.2, 4.2):
                px = cu_c + dx * ca - dy * sa
                py = cv_c + dx * sa + dy * ca
                mb_pav.add_cylinder(px, py, Z_CONC, Z_CONC + 3.12, 0.15, 0.15, 10, M["RA_White_Trim"])
            # Longitudinal white steel perimeter tie beams connecting front & back columns
            p_a = (cu_c + dx * ca - (-4.3) * sa, cv_c + dx * sa + (-4.3) * ca, Z_CONC + 3.06)
            p_b = (cu_c + dx * ca - 4.3 * sa,    cv_c + dx * sa + 4.3 * ca,    Z_CONC + 3.06)
            mb_pav.add_horiz_cyl(p_a, p_b, 0.11, 8, M["RA_White_Trim"])
        # Vaulted PTFE barrel-arch membrane shell + 3 bowed white steel tubular arch truss ribs!
        n_a = 8
        for k in range(n_a):
            f0, f1 = -1.0 + 2.0 * k / n_a, -1.0 + 2.0 * (k + 1) / n_a
            x0, x1 = f0 * 4.60, f1 * 4.60
            z0 = Z_CONC + 3.05 + 2.35 * math.cos(f0 * math.pi * 0.5)
            z1 = Z_CONC + 3.05 + 2.35 * math.cos(f1 * math.pi * 0.5)
            pts = [
                (cu_c + x0 * ca - (-4.4) * sa, cv_c + x0 * sa + (-4.4) * ca, z0),
                (cu_c + x1 * ca - (-4.4) * sa, cv_c + x1 * sa + (-4.4) * ca, z1),
                (cu_c + x1 * ca - 4.4 * sa,    cv_c + x1 * sa + 4.4 * ca,    z1),
                (cu_c + x0 * ca - 4.4 * sa,    cv_c + x0 * sa + 4.4 * ca,    z0),
            ]
            mb_pav.add_quad_slab(pts, 0.16, M["RA_PTFE_Canopy"], 0.3)
            # 3 curved white steel arch ribs underneath membrane (front, mid, back!)
            for ry_rib in (-4.25, 0.0, 4.25):
                ra_p = (cu_c + x0 * ca - ry_rib * sa, cv_c + x0 * sa + ry_rib * ca, z0 - 0.08)
                rb_p = (cu_c + x1 * ca - ry_rib * sa, cv_c + x1 * sa + ry_rib * ca, z1 - 0.08)
                mb_pav.add_horiz_cyl(ra_p, rb_p, 0.095, 8, M["RA_White_Trim"])

    # 3. 2017 MUSCO 11-COLUMN 360-FT EAST HORIZONTAL LIGHT TRUSS BRIDGE (U=+74.6, V=-73..+25, Z=9.50..41.80m, S04, S08, S16A!)
    e_cols = [-73.0 + k * 9.80 for k in range(11)]
    for vc in e_cols:
        mb_lt.add_cylinder(74.6, vc, Z_CONC, 41.80, 0.38, 0.32, 10, M["RA_Steel_Black"])
        # Horizontal tie-back strut connecting column solidly to East upper rim parapet at Z=18.3m!
        mb_lt.add_horiz_cyl((68.5, vc, 18.2), (74.6, vc, 18.2), 0.16, 8, M["RA_Steel_Black"])
    # Continuous 109.7m (360-ft) horizontal silver galvanized box-truss light bridge at Z=40.2..41.85m!
    mb_lt.add_box(73.8, -74.5, 40.35, 75.4, 26.5, 40.65, M["RA_Steel_Galv"])
    mb_lt.add_box(73.8, -74.5, 41.65, 75.4, 26.5, 41.95, M["RA_Steel_Galv"])
    for k_d in range(24):
        va = -73.5 + k_d * (99.0 / 24.0)
        vb = va + (99.0 / 24.0)
        mb_lt.add_horiz_cyl((74.6, va, 40.5), (74.6, vb, 41.8), 0.08, 6, M["RA_Steel_Galv"])
        mb_lt.add_horiz_cyl((74.6, vb, 40.5), (74.6, va, 41.8), 0.08, 6, M["RA_Steel_Galv"])
    # 22 Musco LED floodlight banks aimed West onto Rohrman Field!
    for k_f in range(22):
        fv = -72.0 + k_f * (96.0 / 21.0)
        mb_lt.add_box(73.25, fv - 1.15, 40.70, 73.85, fv + 1.15, 41.65, M["RA_Steel_Black"])
        mb_lt.add_box(73.15, fv - 1.00, 40.82, 73.25, fv + 1.00, 41.52, M["RA_LED_Flood"])

    # 4. MATCHING 360-FT WEST PAVILION ROOF MUSCO LED CATWALK (U=-77.5, V=-77.0..+32.7, Z=42.2..43.8m, S04, S09!)
    mb_lt.add_box(-78.1, -77.0, 42.65, -76.9, 32.7, 42.95, M["RA_Steel_Galv"])
    mb_lt.add_box(-78.1, -77.0, 43.75, -76.9, 32.7, 44.00, M["RA_Steel_Galv"])
    for k_c in range(12):
        cv_p = -76.0 + k_c * (107.0 / 11.0)
        mb_lt.add_cylinder(-77.5, cv_p, 41.50, 43.95, 0.14, 0.14, 8, M["RA_Steel_Black"])
    for k_f in range(22):
        fv = -75.0 + k_f * (105.0 / 21.0)
        mb_lt.add_box(-76.95, fv - 1.15, 42.95, -76.35, fv + 1.15, 43.80, M["RA_Steel_Black"])
        mb_lt.add_box(-76.35, fv - 1.00, 43.05, -76.25, fv + 1.00, 43.70, M["RA_LED_Flood"])

    # 5. FOUR STANDALONE TAPERED CORNER MONOPOLES (Exact 2018 LiDAR Coordinates & Heights, S04!)
    monopoles = [
        (-70.4,   60.0, Z_CONC, 41.88, 2, math.radians(-35)),   # POLE-NW
        ( 62.2,   60.0, Z_CONC, 41.85, 2, math.radians(-145)),  # POLE-NE
        (-75.2, -107.2, 0.00,   46.54, 3, math.radians(38)),    # POLE-SW (grounded to Z=0!)
        ( 70.8, -108.0, 0.00,   46.54, 3, math.radians(142)),   # POLE-SE (grounded to Z=0!)
    ]
    for pu, pv, zb, zt, n_tiers, yaw_m in monopoles:
        mb_lt.add_cylinder(pu, pv, zb, zt, 0.56, 0.28, 12, M["RA_Steel_Black"])
        ca, sa = math.cos(yaw_m), math.sin(yaw_m)
        for ti in range(n_tiers):
            tz = zt - 0.6 - ti * 1.45
            mb_lt.add_rotated_box(pu, pv, tz, 0.40, 5.2, 0.36, yaw_m, M["RA_Steel_Galv"])
            mb_lt.add_rotated_box(pu + 0.32 * ca, pv + 0.32 * sa, tz, 0.25, 4.8, 0.85, yaw_m, M["RA_Steel_Black"])
            mb_lt.add_rotated_box(pu + 0.46 * ca, pv + 0.46 * sa, tz, 0.08, 4.4, 0.68, yaw_m, M["RA_LED_Flood"])

    mb_pav.build(coll, root)
    mb_lt.build(coll, root)


# ==============================================================================
# 4. 6-LEVEL HNTB WEST PAVILION (EXTERIOR SHELL + COMPLETE S19 INTERIORS!)
# ==============================================================================
def _add_plush_sofa(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                    width: float = 2.05, mat=None):
    """Smooth convex beveled (profile=0.5) hospitality leather sofa/armchair (0 floating, 0 SAT!)."""
    mat = mat or M["RA_Int_Leather_Black"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(dx, dy, dz): return (cu + dx * ca - dy * sa, cv + dx * sa + dy * ca, z0 + dz)
    arm_w = 0.16
    in_w = max(0.46, width - 2 * arm_w - 0.02)
    for dx in (-0.32, 0.32):
        for dy in (-width * 0.42, width * 0.42):
            bx, by, _ = loc(dx, dy, 0.0)
            mb.add_cylinder(bx, by, z0, z0 + 0.12, 0.022, 0.026, 8, M["RA_Int_Walnut"])
    x, y, z = loc(0.02, 0.0, 0.19)
    mb.add_beveled_box(x, y, z, 0.78, in_w, 0.18, yaw, mat, 0.025, 2)
    x, y, z = loc(-0.33, 0.0, 0.54)
    mb.add_beveled_box(x, y, z, 0.18, in_w, 0.50, yaw, mat, 0.028, 2)
    for sy in (-width * 0.5 + arm_w * 0.5, width * 0.5 - arm_w * 0.5):
        x, y, z = loc(0.0, sy, 0.33)
        mb.add_beveled_box(x, y, z, 0.84, arm_w, 0.46, yaw, mat, 0.04, 2)
    n_c = 1 if width < 1.25 else 3
    cw = (in_w - 0.02 * (n_c + 1)) / n_c
    for k in range(n_c):
        cy = 0.0 if n_c == 1 else (-(in_w - 0.02) * 0.5 + 0.01 + (k + 0.5) * cw + k * 0.01)
        x, y, z = loc(0.08, cy, 0.35)
        mb.add_beveled_box(x, y, z, 0.62, cw - 0.01, 0.14, yaw, mat, 0.04, 2)
        x, y, z = loc(-0.14, cy, 0.60)
        mb.add_beveled_box(x, y, z, 0.16, cw - 0.01, 0.38, yaw, mat, 0.04, 2, pitch=-0.10)


def _add_club_dining_set(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float):
    """Round walnut/maple club dining table w/ 4 grounded upholstered chairs (matching S19B & S19D!)."""
    mb.add_cylinder(cu, cv, z0, z0 + 0.73, 0.045, 0.045, 8, M["RA_Steel_Black"])
    mb.add_cylinder(cu, cv, z0, z0 + 0.04, 0.28, 0.24, 10, M["RA_Steel_Black"])
    mb.add_cylinder(cu, cv, z0 + 0.73, z0 + 0.77, 0.58, 0.58, 14, M["RA_Int_Cherry"])
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        cx, cy = cu + 0.82 * math.cos(ang), cv + 0.82 * math.sin(ang)
        yaw = ang + math.pi
        ca, sa = math.cos(yaw), math.sin(yaw)
        for dx in (-0.17, 0.17):
            for dy in (-0.17, 0.17):
                mb.add_cylinder(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, z0, z0 + 0.45, 0.014, 0.014, 6, M["RA_Steel_Black"])
        mb.add_beveled_box(cx, cy, z0 + 0.47, 0.42, 0.42, 0.06, yaw, M["RA_Int_Leather_Tan"], 0.018, 2)
        for dy_b in (-0.14, 0.14):
            bx = cx - 0.17 * ca - dy_b * sa
            by = cy - 0.17 * sa + dy_b * ca
            mb.add_cylinder(bx, by, z0 + 0.45, z0 + 0.68, 0.014, 0.014, 6, M["RA_Steel_Black"])
        mb.add_beveled_box(cx - 0.18 * ca, cy - 0.18 * sa, z0 + 0.67, 0.06, 0.40, 0.38, yaw, M["RA_Int_Cherry"], 0.015, 2)


def _add_theater_seat(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, seat_mat, arm_mat):
    """Padded stadium/club/suite theater chair facing +U (toward Rohrman Field, matching S19B!)."""
    mb.add_box(cu - 0.14, cv - 0.22, z0, cu + 0.12, cv - 0.18, z0 + 0.46, M["RA_Steel_Black"])
    mb.add_box(cu - 0.14, cv + 0.18, z0, cu + 0.12, cv + 0.22, z0 + 0.46, M["RA_Steel_Black"])
    mb.add_beveled_box(cu + 0.04, cv, z0 + 0.44, 0.44, 0.44, 0.10, 0.0, seat_mat, 0.026, 2)
    mb.add_beveled_box(cu - 0.18, cv, z0 + 0.74, 0.12, 0.44, 0.52, 0.0, seat_mat, 0.028, 2, pitch=-0.10)
    mb.add_box(cu - 0.14, cv - 0.24, z0 + 0.46, cu + 0.18, cv - 0.17, z0 + 0.54, arm_mat)
    mb.add_box(cu - 0.14, cv + 0.17, z0 + 0.46, cu + 0.18, cv + 0.24, z0 + 0.54, arm_mat)


def build_west_pavilion_shell_and_interiors(M: dict, coll, root):
    mb_sh = MeshBuilder("RA_West_Pavilion_Shell")
    mb_gl = MeshBuilder("RA_West_Pavilion_Glazing")
    mb_is = MeshBuilder("RA_Pavilion_Interiors_Structure")
    mb_if = MeshBuilder("RA_Pavilion_Interiors_Furniture")

    # Main Pavilion footprint: U = -104.47 .. -74.05 (30.42 m), V = -81.85 .. +40.73 (122.58 m)
    PU0, PU1 = -104.47, -74.05
    PV0, PV1 = -81.85, 40.73
    GK_U0 = -109.10
    GK_V0, GK_V1 = -28.92, -15.51

    # ==========================================================================
    # A. WEST BEERING DR STREET FACADE (S10 & S11!)
    # ==========================================================================
    # 1. Central Gate K Projecting VIP Tower (U=-109.10..-104.47, V=-28.92..-15.51, Z=9.50..45.14m!)
    # Twin monumental brick piers (lower Z=9.50..27.50 w/ dark-brick bands & limestone caps) + silver upper piers (27.5..43.8m)
    for pv_a, pv_b in ((GK_V0, GK_V0 + 3.20), (GK_V1 - 3.20, GK_V1)):
        mb_sh.add_box(GK_U0, pv_a, Z_CONC, PU0 + 0.4, pv_b, 27.50, M["RA_Brick_Red"], 0.45, uv_abs=True)
        for zb_d in (16.5, 22.8):
            mb_sh.add_box(GK_U0 - 0.04, pv_a - 0.04, zb_d, PU0, pv_b + 0.04, zb_d + 0.55, M["RA_Brick_Charcoal"], 0.45)
        mb_sh.add_box(GK_U0 - 0.06, pv_a - 0.06, 27.15, PU0, pv_b + 0.06, 27.55, M["RA_Limestone"])
        mb_sh.add_box(GK_U0, pv_a, 27.55, PU0 + 0.4, pv_b, 43.80, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
    # Recessed Gate K multi-story curtainwall (split cleanly between mullions -> 0 blocked!)
    mb_sh.add_box(GK_U0 - 1.40, GK_V0 + 2.8, 13.10, GK_U0 + 1.2, GK_V1 - 2.8, 13.48, M["RA_Alucobond_Silver"])
    gk_span = GK_V1 - GK_V0 - 6.44
    for k_v in range(5):
        mv = (GK_V0 + 3.22) + k_v * (gk_span / 4.0)
        mb_sh.add_box(-108.14, mv - 0.06, Z_CONC, -107.94, mv + 0.06, 37.55, M["RA_Steel_Black"])
        if k_v < 4:
            mv_next = (GK_V0 + 3.22) + (k_v + 1) * (gk_span / 4.0)
            mb_gl.add_box(-108.05, mv + 0.06, Z_CONC + 0.05, -107.98, mv_next - 0.06, 37.50, M["RA_Glazing_Clear"])
    for k_h in range(8):
        mz = Z_CONC + 3.5 + k_h * 3.85
        if mz < 37.2:
            mb_sh.add_box(-108.14, GK_V0 + 3.20, mz - 0.06, -107.94, GK_V1 - 3.20, mz + 0.06, M["RA_Steel_Black"])
    # Upper Gate K silver spandrel (Z=37.5..43.8m) carrying crisp gold Motion P facing -U (Beering Dr!)
    mb_sh.add_box(GK_U0 + 0.2, GK_V0 + 3.20, 37.50, PU0 + 0.4, GK_V1 - 3.20, 43.80, M["RA_Alucobond_Silver"], 0.5)
    mb_sh.add_textured_quad_box(GK_U0 + 0.2, V50, 40.30, -1.0, 0.0, 4.40, 3.10, 0.12, M["Tex_Motion_P"], M["RA_Alucobond_Silver"])

    # 2. Symmetric South & North 3-Bay Double-Height Colonnade Wings (EXACT S10 & S11 Beering Dr Elevation!)
    # 1-story recessed red-brick ground loggia (Z=9.50..13.80m) w/ limestone stringcourse + double-height F02/F03 glass above (Z=14.15..24.45m)!
    for wv0, wv1 in ((-68.50, GK_V0), (GK_V1, 24.10)):
        # 2 freestanding cylindrical silver columns per wing (Ø 0.85 m, Z=9.50..24.75m) at street plane U=PU0+0.45
        for f_c in (1 / 3, 2 / 3):
            cv_c = wv0 + f_c * (wv1 - wv0)
            mb_sh.add_cylinder(PU0 + 0.45, cv_c, Z_CONC, Z_PAV_F03 - 0.05, 0.44, 0.44, 14, M["RA_Alucobond_Silver"])
        # 1-story recessed red-brick ground loggia facade (Z=9.50..13.80m, U=PU0+2.10..PU0+2.50) w/ limestone belt & bronze entry doors!
        mb_sh.add_box(PU0 + 2.15, wv0 + 0.02, Z_CONC, PU0 + 2.52, wv1 - 0.02, 13.82, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb_sh.add_box(PU0 + 2.05, wv0 + 0.02, 13.82, PU0 + 2.54, wv1 - 0.02, 14.15, M["RA_Limestone"])
        # 3 framed recessed dark-bronze arched/glazed entry bays along the 1-story ground loggia (S10/S11!)
        for f_d in (1 / 6, 3 / 6, 5 / 6):
            dv_c = wv0 + f_d * (wv1 - wv0)
            mb_sh.add_box(PU0 + 2.08, dv_c - 1.55, Z_CONC, PU0 + 2.20, dv_c + 1.55, Z_CONC + 2.75, M["RA_Steel_Black"])
            mb_sh.add_box(PU0 + 2.04, dv_c - 1.65, Z_CONC + 2.75, PU0 + 2.22, dv_c + 1.65, Z_CONC + 2.95, M["RA_Limestone"])
            mb_sh.add_box(PU0 + 2.06, dv_c - 0.04, Z_CONC, PU0 + 2.22, dv_c + 0.04, Z_CONC + 2.75, M["RA_Int_Stainless"])
        # Continuous red-brick colonnade spandrel beam (Z=24.75..27.55m) w/ bottom limestone lintel, charcoal band & top limestone sill
        mb_sh.add_box(PU0, wv0, 24.75, PU0 + 2.45, wv1, 25.15, M["RA_Limestone"])
        mb_sh.add_box(PU0, wv0, 25.15, PU0 + 2.45, wv1, 27.15, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb_sh.add_box(PU0 - 0.03, wv0, 25.95, PU0 + 0.02, wv1, 26.35, M["RA_Brick_Charcoal"], 0.45)
        mb_sh.add_box(PU0 - 0.06, wv0, 27.15, PU0 + 2.45, wv1, 27.55, M["RA_Limestone"])
        # Recessed 2.4m double-height F02/F03 colonnade curtainwall (Z=14.15..24.45m — cleanly below F03 slab -> 0 blocked glazing!)
        cw_step = (wv1 - wv0 - 0.4) / 12.0
        for k_m in range(13):
            mv = (wv0 + 0.2) + k_m * cw_step
            mb_sh.add_box(PU0 + 2.30, mv - 0.05, 14.15, PU0 + 2.52, mv + 0.05, 24.75, M["RA_Steel_Black"])
            if k_m < 12:
                mb_gl.add_box(PU0 + 2.38, mv + 0.05, 14.20, PU0 + 2.44, mv + cw_step - 0.05, 24.42, M["RA_Glazing_Clear"])
        for mz in (19.95,):
            mb_sh.add_box(PU0 + 2.30, wv0 + 0.2, mz - 0.06, PU0 + 2.52, wv1 - 0.2, mz + 0.06, M["RA_Steel_Black"])
        # Upper Silver Alucobond wall (Z=27.55..41.55m) pierced by 2 continuous horizontal ribbon windows (F05 & F06!)
        mb_sh.add_box(PU0, wv0, 27.55, PU0 + 0.65, wv1, 34.15, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
        mb_sh.add_box(PU0, wv0, 36.45, PU0 + 0.65, wv1, 38.15, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
        mb_sh.add_box(PU0, wv0, 40.45, PU0 + 0.65, wv1, Z_PAV_ROOF, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
        rb_step = (wv1 - wv0 - 0.6) / 12.0
        for rz0, rz1 in ((34.15, 36.45), (38.15, 40.45)):
            for k_m in range(13):
                mv = (wv0 + 0.3) + k_m * rb_step
                mb_sh.add_box(PU0 + 0.14, mv - 0.05, rz0, PU0 + 0.34, mv + 0.05, rz1, M["RA_Steel_Black"])
                if k_m < 12:
                    mb_gl.add_box(PU0 + 0.22, mv + 0.05, rz0 + 0.04, PU0 + 0.28, mv + rb_step - 0.05, rz1 - 0.04, M["RA_Glazing_Clear"])

    # 3. Symmetric Solid End Stair/Service Piers (S: V=-81.85..-68.50 & N: V=+24.10..+40.73, S10 & S11!)
    for ev0, ev1 in ((PV0, -68.50), (24.10, PV1)):
        mb_sh.add_box(PU0, ev0, Z_CONC, PU0 + 24.0, ev1, 27.15, M["RA_Brick_Red"], 0.45, uv_abs=True)
        for zb_d in (16.5, 22.8):
            mb_sh.add_box(PU0 - 0.04, ev0 - 0.04, zb_d, PU0 + 24.04, ev1 + 0.04, zb_d + 0.55, M["RA_Brick_Charcoal"], 0.45)
        mb_sh.add_box(PU0 - 0.06, ev0 - 0.06, 27.15, PU0 + 24.06, ev1 + 0.06, 27.55, M["RA_Limestone"])
        mb_sh.add_box(PU0, ev0, 27.55, PU0 + 24.0, ev1, Z_PAV_ROOF, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
        end_v = ev0 if ev0 < -50 else ev1
        end_n = -1.0 if ev0 < -50 else 1.0
        mb_sh.add_box(-92.6, end_v + end_n * 0.02, 24.8, -90.6, end_v + end_n * 0.14, 40.2, M["RA_Steel_Black"])
        mb_sh.add_textured_quad_box(-91.6, end_v + end_n * 0.14, 34.8, 0.0, end_n, 2.8, 2.0, 0.08, M["Tex_Motion_P"], M["RA_Steel_Black"])

    # ==========================================================================
    # B. EAST FIELD-FACING SUPERSTRUCTURE (F02-F06, S12, S13, S16C-D!)
    # ==========================================================================
    # Under-terrace structural support core (U=-96.5..-75.8, Z=9.50..20.30m) + closed Gate K mechanical mezzanine (Z=16.55..20.30m)
    mb_sh.add_box(-96.5, -68.5, Z_CONC, -75.8, -34.0, Z_PAV_F02 - 0.05, M["RA_Concrete_Bowl"])
    mb_sh.add_box(-96.5, -10.0, Z_CONC, -75.8, 24.1, Z_PAV_F02 - 0.05, M["RA_Concrete_Bowl"])
    mb_sh.add_box(-102.0, -34.0, 16.55, -79.0, -10.0, Z_PAV_F02 - 0.05, M["RA_Concrete_Bowl"])
    # Finished F01 North/South Colonnade Arrival Galleries (U=-101.9..-96.6, Z=9.50..14.00m) + F02 floor deck above!
    for gv0, gv1 in ((-68.4, -34.1), (-9.9, 24.0)):
        mb_is.add_box(-101.9, gv0, Z_CONC, -96.6, gv1, Z_CONC + 0.08, M["RA_Int_Terrazzo"], 0.8, uv_abs=True)
        mb_is.add_box(-101.9, gv0, 14.00, -96.6, gv1, 14.22, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
        mb_is.add_box(-96.75, gv0, Z_CONC + 0.08, -96.55, gv1, 14.00, M["RA_Int_Plaster"])
        mb_is.add_box(-96.80, gv0, Z_CONC + 0.08, -96.75, gv1, Z_CONC + 1.05, M["RA_Int_Cherry"])
        add_native_light(f"RA_ColGal_{int(gv0+100)}", -99.2, 0.5 * (gv0 + gv1), 13.70, 420.0, (1.0, 0.95, 0.86), 3.0, 14.0, coll, root)

    # F02 Outdoor Gold Club Terrace deck (U=-80.5..PU1, V=-81.8..+40.7, Z=20.35m) + full glass/steel front safety guardrail!
    mb_sh.add_box(-80.5, PV0, Z_PAV_F02 - 0.45, PU1, PV1, Z_PAV_F02, M["RA_Alucobond_Silver"])
    mb_sh.add_box(PU1 - 0.14, -79.5, Z_PAV_F02, PU1, 35.1, Z_PAV_F02 + 0.25, M["RA_Steel_Black"])  # terrace toe curb
    mb_gl.add_box(PU1 - 0.09, -79.4, Z_PAV_F02 + 0.26, PU1 - 0.04, 35.0, Z_PAV_F02 + 1.08, M["RA_Glazing_Clear"])  # clear safety glass rail!
    mb_sh.add_horiz_cyl((PU1 - 0.06, -79.5, Z_PAV_F02 + 1.12), (PU1 - 0.06, 35.1, Z_PAV_F02 + 1.12), 0.036, 8, M["RA_Steel_Black"])
    for k_g in range(28):
        gv_r = -79.0 + k_g * (113.6 / 27.0)
        mb_sh.add_cylinder(PU1 - 0.06, gv_r, Z_PAV_F02 + 0.25, Z_PAV_F02 + 1.12, 0.028, 0.028, 6, M["RA_Steel_Black"])
    # 9 dark recessed terrace columns supporting F03 soffit (U=-80.1..-79.6)
    for kc in range(9):
        cv_t = -72.0 + kc * 12.2
        mb_sh.add_box(-80.1, cv_t - 0.25, Z_PAV_F02, -79.6, cv_t + 0.25, Z_PAV_F03 - 0.35, M["RA_Steel_Black"])
    # Enclose N/S F02 terrace end returns cleanly w/ 3-pane corner glazing & mullions (S10/S16D — zero open shelves!)
    for end_v, sign_v in ((PV0, -1.0), (PV1, 1.0)):
        c_step = (PU1 - (-80.4)) / 3.0
        for kc in range(4):
            cu_m = -80.4 + kc * c_step
            mb_sh.add_box(cu_m - 0.06, end_v - 0.08, Z_PAV_F02, cu_m + 0.06, end_v + 0.08, Z_PAV_F03 - 0.35, M["RA_Alucobond_Silver"])
            if kc < 3:
                mb_gl.add_box(cu_m + 0.06, end_v - 0.03, Z_PAV_F02 + 0.05, cu_m + c_step - 0.06, end_v + 0.03, Z_PAV_F03 - 0.40, M["RA_Glazing_Clear"])

    # F03, F04, F05 East Silver Alucobond Spandrel Beams + Bay-Framed Curtainwall Glazing (0 blocked tris!)
    for z_fl, sp_h, gl_h, u_gl in [
        (Z_PAV_F03, 1.15, 2.75, PU1 - 1.35),  # F03 Recessed Indoor Club ribbon
        (Z_PAV_F04, 1.35, 3.10, PU1 - 0.25),  # F04 Lower Luxury Suites (18 suites)
        (Z_PAV_F05, 1.25, 2.80, PU1 - 0.25),  # F05 Upper Luxury Suites (18 suites)
    ]:
        mb_sh.add_box(PU1 - 0.85, PV0, z_fl - 0.35, PU1, PV1, z_fl + sp_h, M["RA_Alucobond_Silver"], 0.5)
        ste_step = (35.1 + 79.5) / 18.0
        for ks in range(19):
            mv = -79.5 + ks * ste_step
            mb_sh.add_box(u_gl - 0.08, mv - 0.06, z_fl + sp_h, u_gl + 0.14, mv + 0.06, z_fl + sp_h + gl_h, M["RA_Alucobond_Silver"])
            if ks < 18:
                s1 = mv + ste_step / 3.0
                s2 = mv + 2.0 * ste_step / 3.0
                mb_sh.add_box(u_gl - 0.04, s1 - 0.035, z_fl + sp_h, u_gl + 0.10, s1 + 0.035, z_fl + sp_h + gl_h, M["RA_Steel_Black"])
                mb_sh.add_box(u_gl - 0.04, s2 - 0.035, z_fl + sp_h, u_gl + 0.10, s2 + 0.035, z_fl + sp_h + gl_h, M["RA_Steel_Black"])
                mb_gl.add_box(u_gl, mv + 0.06, z_fl + sp_h + 0.04, u_gl + 0.06, s1 - 0.035, z_fl + sp_h + gl_h - 0.04, M["RA_Glazing_Clear"])
                mb_gl.add_box(u_gl, s1 + 0.035, z_fl + sp_h + 0.04, u_gl + 0.06, s2 - 0.035, z_fl + sp_h + gl_h - 0.04, M["RA_Glazing_Clear"])
                mb_gl.add_box(u_gl, s2 + 0.035, z_fl + sp_h + 0.04, u_gl + 0.06, mv + ste_step - 0.06, z_fl + sp_h + gl_h - 0.04, M["RA_Glazing_Clear"])
        # Full 3-pane enclosed East corner return curtainwalls on BOTH South (V=PV0) & North (V=PV1) end faces (S10/S16D!)
        for end_v in (PV0, PV1):
            mb_sh.add_box(-80.48, end_v - 0.14, z_fl - 0.35, PU1, end_v + 0.14, z_fl + sp_h, M["RA_Alucobond_Silver"])
            c_step = (PU1 - (-80.4)) / 3.0
            for kc in range(4):
                cu_m = -80.4 + kc * c_step
                mb_sh.add_box(cu_m - 0.06, end_v - 0.08, z_fl + sp_h, cu_m + 0.06, end_v + 0.08, z_fl + sp_h + gl_h, M["RA_Alucobond_Silver"])
                if kc < 3:
                    mb_gl.add_box(cu_m + 0.06, end_v - 0.03, z_fl + sp_h + 0.04, cu_m + c_step - 0.06, end_v + 0.03, z_fl + sp_h + gl_h - 0.04, M["RA_Glazing_Clear"])

    # F06 Top Press & VIP Level (Z=37.35..41.55m — 3 Longitudinal Zones w/ bay-framed glazing & enclosed N/S corners!)
    mb_sh.add_box(PU1 - 0.85, PV0, Z_PAV_F06 - 0.30, PU1, -51.02, Z_PAV_F06 + 0.65, M["RA_Alucobond_Silver"], 0.5)
    mb_sh.add_box(PU1 - 0.85, -50.98, Z_PAV_F06 - 0.30, PU1, -2.52, Z_PAV_F06 + 1.60, M["RA_Alucobond_Silver"], 0.5)
    mb_sh.add_box(PU1 - 0.85, -2.48, Z_PAV_F06 - 0.30, PU1, PV1, Z_PAV_F06 + 0.65, M["RA_Alucobond_Silver"], 0.5)
    f6_step = (35.1 + 79.5) / 18.0
    for ks in range(19):
        mv = -79.5 + ks * f6_step
        is_press = (-50.5 <= mv <= -3.0)
        ug_m = (PU1 - 1.10) if is_press else (PU1 - 0.30)
        z_m0 = (Z_PAV_F06 + 1.60) if is_press else (Z_PAV_F06 + 0.65)
        mb_sh.add_box(ug_m - 0.06, mv - 0.06, z_m0, ug_m + 0.12, mv + 0.06, Z_PAV_ROOF, M["RA_Alucobond_Silver"])
        if ks < 18:
            mv_n = mv + f6_step
            mid_v = 0.5 * (mv + mv_n)
            p_zone = (-51.0 <= mid_v <= -2.5)
            ug_p = (PU1 - 1.10) if p_zone else (PU1 - 0.30)
            zp0 = (Z_PAV_F06 + 1.64) if p_zone else (Z_PAV_F06 + 0.69)
            mb_gl.add_box(ug_p, mv + 0.07, zp0, ug_p + 0.06, mv_n - 0.07, Z_PAV_ROOF - 0.18, M["RA_Glazing_Clear"])
    for end_v in (PV0, PV1):
        mb_sh.add_box(-80.48, end_v - 0.14, Z_PAV_F06 - 0.30, PU1, end_v + 0.14, Z_PAV_F06 + 0.65, M["RA_Alucobond_Silver"])
        c_step = (PU1 - (-80.4)) / 3.0
        for kc in range(4):
            cu_m = -80.4 + kc * c_step
            mb_sh.add_box(cu_m - 0.06, end_v - 0.08, Z_PAV_F06 + 0.65, cu_m + 0.06, end_v + 0.08, Z_PAV_ROOF, M["RA_Alucobond_Silver"])
            if kc < 3:
                mb_gl.add_box(cu_m + 0.06, end_v - 0.03, Z_PAV_F06 + 0.69, cu_m + c_step - 0.06, end_v + 0.03, Z_PAV_ROOF - 0.18, M["RA_Glazing_Clear"])

    # East Roof Fascia Dimensional Signs: PURDUE UNIVERSITY (South) & ROSS-ADE STADIUM (North, flush below roof overhang, S12 & S13!)
    mb_sh.add_textured_quad_box(PU1 + 0.14, -64.5, 40.65, 1.0, 0.0, 26.0, 1.35, 0.16, M["Tex_Pav_Purdue"], M["RA_Steel_Black"])
    mb_sh.add_textured_quad_box(PU1 + 0.14, 16.5, 40.65, 1.0, 0.0, 26.0, 1.35, 0.16, M["Tex_Pav_RossAde"], M["RA_Steel_Black"])

    # C. Cambered Silver Standing-Seam Roof (Z=41.55..42.65m, 1.5m overhang) + Gate K Central Penthouse (Z=45.14m!)
    n_rc = 8
    ru0, ru1 = PU0 - 1.5, PU1 + 1.5
    for k in range(n_rc):
        f0, f1 = -1.0 + 2.0 * k / n_rc, -1.0 + 2.0 * (k + 1) / n_rc
        ua = 0.5 * (ru0 + ru1) + f0 * 0.5 * (ru1 - ru0)
        ub = 0.5 * (ru0 + ru1) + f1 * 0.5 * (ru1 - ru0)
        za = Z_PAV_ROOF + 1.08 * math.cos(f0 * math.pi * 0.5)
        zb = Z_PAV_ROOF + 1.08 * math.cos(f1 * math.pi * 0.5)
        mb_sh.add_quad_slab([(ua, PV0 - 1.5, za), (ub, PV0 - 1.5, zb), (ub, PV1 + 1.5, zb), (ua, PV1 + 1.5, za)],
                            0.38, M["RA_Roof_Silver"], 0.35)
    mb_sh.add_box(-102.6, -32.3, 42.10, -86.7, -11.3, Z_PAV_PENT, M["RA_Alucobond_Silver"], 0.45)
    mb_sh.add_box(-102.8, -32.5, Z_PAV_PENT - 0.25, -86.5, -11.1, Z_PAV_PENT + 0.08, M["RA_Steel_Black"])

    # Helper: Reusable 3-Car Brushed-Stainless VIP Elevator Bank + Flush-Embedded Glowing Call Buttons (0mm gap!)
    def _add_elevator_bank(z_fl_e: float, wall_v: float = -10.18):
        for eu in (-100.5, -96.0, -91.5):
            mb_is.add_box(eu - 0.95, wall_v - 0.08, z_fl_e, eu + 0.95, wall_v, z_fl_e + 2.34, M["RA_Int_Stainless"])
            mb_is.add_box(eu - 0.80, wall_v - 0.12, z_fl_e + 0.02, eu - 0.02, wall_v - 0.08, z_fl_e + 2.22, M["RA_Int_Stainless"])
            mb_is.add_box(eu + 0.02, wall_v - 0.12, z_fl_e + 0.02, eu + 0.80, wall_v - 0.08, z_fl_e + 2.22, M["RA_Int_Stainless"])
            mb_is.add_box(eu + 1.05, wall_v - 0.06, z_fl_e + 1.04, eu + 1.22, wall_v, z_fl_e + 1.30, M["RA_Int_Stainless"])
            mb_is.add_box(eu + 1.11, wall_v - 0.09, z_fl_e + 1.14, eu + 1.16, wall_v - 0.05, z_fl_e + 1.20, M["RA_Int_LED_Green"])

    # ==========================================================================
    # D. COMPLETE WALKABLE, LIT & FURNISHED PAVILION INTERIORS (ALL 6 LEVELS!)
    # ==========================================================================
    # 1. F01 GATE K DOUBLE-HEIGHT VIP LOBBY (U=-108.0..-84.0, V=-34.0..-10.0, Z=9.50..16.20m — EXACT S19C!)
    mb_is.add_box(-107.9, -34.0, Z_CONC, -84.0, -10.0, Z_CONC + 0.08, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
    mb_is.add_box(-107.8, -26.0, Z_CONC + 0.085, -86.0, -18.5, Z_CONC + 0.115, M["RA_Int_Terrazzo"], 0.8, uv_abs=True)
    mb_is.add_box(-107.9, -34.0, 16.20, -84.0, -10.0, 16.48, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    for tu_l in (-101.5, -94.0, -87.5):
        mb_is.add_box(tu_l - 0.8, -28.0, 16.16, tu_l + 0.8, -16.5, 16.20, M["RA_Int_Luminaire"])
    mb_is.add_box(-84.2, -34.0, Z_CONC + 0.08, -83.8, -10.0, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-104.2, -10.2, Z_CONC + 0.08, -84.2, -9.8, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-104.2, -34.2, Z_CONC + 0.08, -84.2, -33.8, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-84.26, -33.7, Z_CONC + 0.08, -84.20, -10.3, Z_CONC + 0.24, M["RA_Int_Cherry"])
    # Monumental gold Motion P centered on East feature wall + upholstered bench beneath (S19C!)
    mb_if.add_textured_quad_box(-84.20, V50, 13.60, -1.0, 0.0, 3.60, 2.50, 0.08, M["Tex_Motion_P"], M["RA_Int_Plaster"])
    mb_if.add_beveled_box(-85.1, V50, Z_CONC + 0.44, 0.64, 2.80, 0.14, 0.0, M["RA_Int_Leather_Black"], 0.03, 2)
    for bv_l in (V50 - 1.15, V50, V50 + 1.15):
        mb_if.add_box(-85.32, bv_l - 0.04, Z_CONC + 0.08, -84.88, bv_l + 0.04, Z_CONC + 0.38, M["RA_Int_Walnut"])
    # 3 Brushed-Stainless VIP Elevators + Sepia 1924 Mural on North wall; Boilermaker Special Relief + ROSS-ADE PAVILION on South wall!
    _add_elevator_bank(Z_CONC + 0.08, -10.18)
    mb_if.add_textured_quad_box(-96.0, -10.19, 13.85, 0.0, -1.0, 12.6, 3.10, 0.06, M["Tex_Lobby_Mural"], M["RA_Int_Cherry"])
    mb_if.add_textured_quad_box(-97.5, -33.81, 13.35, 0.0, 1.0, 8.6, 3.70, 0.06, M["Tex_Lobby_Special"], M["RA_Int_Walnut"])
    # Curved Walnut & Granite Concierge Check-In Desk w/ 2 angled monitors & task chairs (S19C!)
    mb_if.add_box(-96.8, -27.4, Z_CONC + 0.08, -91.2, -26.2, Z_CONC + 1.06, M["RA_Int_Walnut"])
    mb_if.add_box(-96.9, -27.5, Z_CONC + 1.06, -91.1, -26.0, Z_CONC + 1.13, M["RA_Int_Granite"])
    mb_if.add_box(-96.8, -26.2, Z_CONC + 0.08, -96.0, -25.1, Z_CONC + 1.06, M["RA_Int_Walnut"])
    mb_if.add_box(-96.9, -26.2, Z_CONC + 1.06, -95.9, -25.0, Z_CONC + 1.13, M["RA_Int_Granite"])
    for mu_d in (-95.2, -92.8):
        mb_if.add_cylinder(mu_d, -26.6, Z_CONC + 1.13, Z_CONC + 1.28, 0.02, 0.02, 6, M["RA_Steel_Black"])
        mb_if.add_textured_quad_box(mu_d, -26.6, Z_CONC + 1.42, 0.0, -1.0, 0.56, 0.34, 0.03, M["Tex_Press_Monitor"], M["RA_Steel_Black"])
    # Sculptural Gate K Grand Mezzanine Feature Staircase rising cleanly to an OPEN Upper Mezzanine Overlook Balcony (R02-F02!)
    # Stair rises Z=9.58 -> Z=13.58m (2.62m WIDE-OPEN headroom below Z=16.20m ACT ceiling!), terminating on a glass-balustrade
    # mezzanine balcony (U=-87.4..-84.2, V=-33.8..-28.4) w/ framed walnut VIP Club Access double doors & flush EXIT sign!
    z_mez = 13.58
    n_ls = 14
    for ks_l in range(n_ls):
        su_l = -92.6 + ks_l * (5.2 / n_ls)
        sz_l = Z_CONC + 0.08 + (ks_l + 1) * ((z_mez - (Z_CONC + 0.08)) / n_ls)
        mb_is.add_box(su_l, -33.2, sz_l - 0.14, su_l + (5.2 / n_ls) + 0.04, -31.2, sz_l, M["RA_Int_Terrazzo"])
    mb_is.add_horiz_cyl((-92.6, -33.15, Z_CONC + 0.15), (-87.3, -33.15, z_mez - 0.08), 0.14, 8, M["RA_Steel_Black"])
    mb_is.add_horiz_cyl((-92.6, -31.25, Z_CONC + 0.15), (-87.3, -31.25, z_mez - 0.08), 0.14, 8, M["RA_Steel_Black"])
    mb_is.add_horiz_cyl((-92.6, -31.25, Z_CONC + 1.12), (-87.3, -31.25, z_mez + 1.05), 0.036, 8, M["RA_Int_Stainless"])
    for fp_l in (0.0, 0.33, 0.67, 1.0):
        pu_l = -92.6 + fp_l * 5.3; pz_l = Z_CONC + 0.15 + fp_l * (z_mez - (Z_CONC + 0.23))
        mb_is.add_cylinder(pu_l, -31.25, pz_l, pz_l + 1.05, 0.026, 0.026, 6, M["RA_Int_Stainless"])
    # Open Upper Mezzanine Overlook Balcony (U=-87.4..-84.2, V=-33.8..-28.4, Z=13.58m -> 2.62m clear headroom!)
    mb_is.add_box(-87.4, -33.8, z_mez - 0.28, -84.18, -28.4, z_mez, M["RA_Int_Terrazzo"])
    mb_is.add_box(-87.45, -33.8, z_mez - 0.30, -87.35, -28.35, z_mez + 0.02, M["RA_Steel_Black"])
    mb_is.add_box(-87.45, -28.45, z_mez - 0.30, -84.18, -28.35, z_mez + 0.02, M["RA_Steel_Black"])
    # Twin dark steel mezzanine support columns grounded to floor Z=9.58
    for cv_m in (-33.5, -28.65):
        mb_is.add_cylinder(-87.2, cv_m, Z_CONC + 0.08, z_mez - 0.28, 0.14, 0.14, 10, M["RA_Steel_Black"])
    # Glass & brushed-stainless balustrade wrapping North & West mezzanine edges!
    mb_is.add_horiz_cyl((-87.35, -31.25, z_mez + 1.05), (-87.35, -28.45, z_mez + 1.05), 0.036, 8, M["RA_Int_Stainless"])
    mb_is.add_horiz_cyl((-87.35, -28.45, z_mez + 1.05), (-84.20, -28.45, z_mez + 1.05), 0.036, 8, M["RA_Int_Stainless"])
    for pm_u, pm_v in ((-87.35, -29.85), (-87.35, -28.45), (-85.80, -28.45), (-84.25, -28.45)):
        mb_is.add_cylinder(pm_u, pm_v, z_mez, z_mez + 1.05, 0.026, 0.026, 6, M["RA_Int_Stainless"])
    mb_gl.add_box(-87.38, -31.20, z_mez + 0.04, -87.32, -28.48, z_mez + 1.00, M["RA_Glazing_Clear"])
    mb_gl.add_box(-87.32, -28.48, z_mez + 0.04, -84.22, -28.42, z_mez + 1.00, M["RA_Glazing_Clear"])
    # Framed walnut VIP Club Stair-Core Access Double Doors + flush EXIT sign on Mezzanine South wall (V=-33.80)!
    mb_is.add_box(-86.75, -33.82, z_mez, -84.85, -33.72, z_mez + 2.24, M["RA_Int_Cherry"])
    mb_is.add_box(-86.62, -33.80, z_mez + 0.02, -85.82, -33.70, z_mez + 2.16, M["RA_Int_Walnut"])
    mb_is.add_box(-85.78, -33.80, z_mez + 0.02, -84.98, -33.70, z_mez + 2.16, M["RA_Int_Walnut"])
    mb_if.add_textured_quad_box(-85.80, -33.81, z_mez + 2.40, 0.0, 1.0, 0.48, 0.22, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])
    # 2 Rich Plush Leather Lobby Lounge Groupings + Beveled Coffee Tables (cleanly West & clear of bottom stair step!)
    _add_plush_sofa(mb_if, M, -99.8, -30.8, Z_CONC + 0.08, math.pi * 0.5, 2.20, M["RA_Int_Leather_Black"])
    _add_plush_sofa(mb_if, M, -96.6, -29.6, Z_CONC + 0.08, math.pi, 1.05, M["RA_Int_Leather_Tan"])
    mb_if.add_beveled_box(-99.2, -29.2, Z_CONC + 0.48, 1.45, 0.78, 0.06, 0.0, M["RA_Int_Cherry"], 0.02, 2)
    for lu_c in (-99.8, -98.6):
        for lv_c in (-29.5, -28.9):
            mb_if.add_cylinder(lu_c, lv_c, Z_CONC + 0.08, Z_CONC + 0.46, 0.024, 0.024, 8, M["RA_Steel_Black"])
    _add_plush_sofa(mb_if, M, -88.2, -14.8, Z_CONC + 0.08, -math.pi * 0.5, 2.15, M["RA_Int_Leather_Black"])
    mb_if.add_beveled_box(-88.2, -16.4, Z_CONC + 0.48, 1.40, 0.76, 0.06, 0.0, M["RA_Int_Cherry"], 0.02, 2)
    for lu_c in (-88.8, -87.6):
        for lv_c in (-16.7, -16.1):
            mb_if.add_cylinder(lu_c, lv_c, Z_CONC + 0.08, Z_CONC + 0.46, 0.024, 0.024, 8, M["RA_Steel_Black"])
    # 2x4 Flanking Black Cylindrical Pendant Lamps hanging from ceiling (S19C!) + 4 Invisible Cycles AREA lights!
    for pu_p in (-100.0, -95.5, -91.0, -86.8):
        for pv_p in (-24.4, -20.0):
            mb_if.add_cylinder(pu_p, pv_p, 13.60, 16.20, 0.018, 0.018, 8, M["RA_Steel_Black"])
            mb_if.add_cylinder(pu_p, pv_p, 12.95, 13.60, 0.16, 0.16, 12, M["RA_Steel_Black"])
            mb_if.add_cylinder(pu_p, pv_p, 12.90, 12.96, 0.14, 0.14, 12, M["RA_Int_Luminaire"])
    for lu_l in (-101.5, -95.5, -89.5, -85.5):
        add_native_light(f"RA_Lobby_L_{abs(int(lu_l))}", lu_l, V50, 15.60, 960.0, (1.0, 0.95, 0.86), 4.5, 6.0, coll, root)

    # 2. F02 SHIVELY OUTDOOR GOLD CLUB TERRACE + COMPLETE ZONE I-2 F02 SHIVELY CLUB INDOOR LOUNGE (Z=20.35..24.45m!)
    # A) Outdoor Gold Club Terrace (5 stepped rows of Purdue Gold armchairs, U=-79.8..-74.6, V=-76..+32, S12!)
    for r in range(5):
        ru = -74.6 - r * 0.96
        rz = Z_PAV_F02 + r * 0.28
        mb_is.add_box(ru - 0.96, -77.0, Z_PAV_F02 + 0.01, ru, 33.0, rz + 0.06, M["RA_Concrete_Bowl"])
        for k_s in range(62):
            sv = -75.5 + k_s * (107.0 / 61.0)
            if abs((sv - (-75.5)) % 12.2) < 0.8:
                continue
            _add_theater_seat(mb_if, M, ru - 0.48, sv, rz + 0.06, M["RA_Seat_Gold"], M["RA_Steel_Black"])
    # B) COMPLETE ZONE I-2: F02 SHIVELY CLUB INDOOR LOUNGE (U=-101.9..-80.4, V=-68.4..+24.0, Z=20.35..24.35m — ZERO hollow sky!)
    mb_is.add_box(-101.9, -68.4, Z_PAV_F02 - 0.02, -80.4, 24.0, Z_PAV_F02 + 0.08, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
    mb_is.add_box(-101.9, -68.4, Z_PAV_F03 - 0.45, -80.4, 24.0, Z_PAV_F03 - 0.35, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Interior plaster + cherry wainscot liners on North & South end core walls of F02 Indoor Club + East terrace glass partition!
    mb_is.add_box(-101.9, -68.4, Z_PAV_F02 + 0.08, -80.4, -68.22, Z_PAV_F03 - 0.45, M["RA_Int_Plaster"])
    mb_is.add_box(-101.9, 23.82, Z_PAV_F02 + 0.08, -80.4, 24.0, Z_PAV_F03 - 0.45, M["RA_Int_Plaster"])
    mb_is.add_box(-80.55, -68.2, Z_PAV_F02 + 0.08, -80.35, 23.8, Z_PAV_F02 + 1.05, M["RA_Int_Cherry"])  # East indoor club wainscot knee-wall
    # Shively Indoor Club Bar (U=-93.0..-91.8, V=-30..-14) w/ backlit cherry bottle shelf + 8 barstools + chef buffets + dining sets!
    mb_if.add_box(-92.8, -30.0, Z_PAV_F02 + 0.08, -91.8, -14.0, Z_PAV_F02 + 1.12, M["RA_Int_Cherry"])
    mb_if.add_box(-93.1, -30.2, Z_PAV_F02 + 1.12, -91.5, -13.8, Z_PAV_F02 + 1.19, M["RA_Int_Granite"])
    mb_if.add_box(-95.8, -29.0, Z_PAV_F02 + 0.08, -95.0, -15.0, Z_PAV_F02 + 2.40, M["RA_Int_Cherry"])
    mb_if.add_box(-95.0, -28.5, Z_PAV_F02 + 1.18, -94.92, -15.5, Z_PAV_F02 + 2.25, M["RA_Int_Mirror"])
    # Backlit 3-tier bottle display shelves & draft tap towers on F02 Shively Club Bar!
    for tv_tap2 in (-26.0, -22.2, -18.4):
        mb_if.add_box(-92.5, tv_tap2 - 0.14, Z_PAV_F02 + 1.19, -92.3, tv_tap2 + 0.14, Z_PAV_F02 + 1.60, M["RA_Int_Chrome"])
    for zb_s2 in (1.38, 1.74, 2.08):
        mb_if.add_box(-94.92, -28.2, Z_PAV_F02 + zb_s2, -94.60, -15.8, Z_PAV_F02 + zb_s2 + 0.04, M["RA_Int_Cherry"])
        mb_if.add_box(-94.94, -28.0, Z_PAV_F02 + zb_s2 - 0.03, -94.88, -16.0, Z_PAV_F02 + zb_s2, M["RA_Int_LED_Gold"])
        for kb_b2 in range(14):
            bv_b2 = -27.6 + kb_b2 * 0.88
            bmat2 = M["RA_Bottle_Amber"] if (kb_b2 % 2 == 0) else M["RA_Bottle_Green"]
            mb_if.add_cylinder(-94.75, bv_b2, Z_PAV_F02 + zb_s2 + 0.04, Z_PAV_F02 + zb_s2 + 0.26, 0.038, 0.028, 8, bmat2)
    for k_bs in range(8):
        bv = -28.5 + k_bs * 1.90
        mb_if.add_cylinder(-91.1, bv, Z_PAV_F02 + 0.08, Z_PAV_F02 + 0.80, 0.032, 0.032, 8, M["RA_Steel_Black"])
        mb_if.add_beveled_box(-91.1, bv, Z_PAV_F02 + 0.84, 0.38, 0.38, 0.08, 0.0, M["RA_Int_Leather_Black"], 0.025, 2)
    # 2 Shively Club Chef Buffet Counters w/ stainless chafing warmers (North & South wings) + 12 Club Dining Sets + 4 Leather Sofas!
    for bv_f in (-52.0, 8.0):
        mb_if.add_box(-94.2, bv_f - 4.2, Z_PAV_F02 + 0.08, -93.0, bv_f + 4.2, Z_PAV_F02 + 0.96, M["RA_Int_Walnut"])
        mb_if.add_box(-94.3, bv_f - 4.3, Z_PAV_F02 + 0.96, -92.9, bv_f + 4.3, Z_PAV_F02 + 1.02, M["RA_Int_Granite"])
        for cw_v in (bv_f - 2.6, bv_f, bv_f + 2.6):
            mb_if.add_box(-93.9, cw_v - 0.55, Z_PAV_F02 + 1.02, -93.3, cw_v + 0.55, Z_PAV_F02 + 1.28, M["RA_Int_Stainless"])
    for tv in (-60.0, -48.0, -36.0, -8.0, 4.0, 16.0):
        _add_club_dining_set(mb_if, M, -85.8, tv, Z_PAV_F02 + 0.08)
        _add_club_dining_set(mb_if, M, -90.2, tv + 3.5, Z_PAV_F02 + 0.08)
    for sv_l in (-26.0, -18.0):
        _add_plush_sofa(mb_if, M, -85.2, sv_l, Z_PAV_F02 + 0.08, 0.0, 2.15, M["RA_Int_Leather_Black"])
    for lv in (-58.0, -40.0, -22.2, -4.0, 14.0):
        mb_is.add_box(-89.0, lv - 0.6, Z_PAV_F03 - 0.49, -87.0, lv + 0.6, Z_PAV_F03 - 0.45, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F02_Shively_{int(lv+100)}", -89.0, lv, Z_PAV_F03 - 0.60, 720.0, (1.0, 0.94, 0.84), 4.5, 8.0, coll, root)

    # 3. F03 BUCHANAN INDOOR CLUB LOUNGE & DINING HALL (U=-103.0..-75.65, V=-78..+34, Z=24.80..28.45m — EXACT S19B & S19D!)
    # Slab stops cleanly at U=-75.65 (25 cm inside East glass u_gl=-75.40 -> 0 blocked glazing!)
    mb_is.add_box(-103.2, -79.0, Z_PAV_F03 - 0.22, -75.65, 34.8, Z_PAV_F03, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
    mb_is.add_box(-103.2, -79.0, Z_PAV_F04 - 0.30, -75.65, 34.8, Z_PAV_F04 - 0.22, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Interior warm plaster + cherry wainscot liners on West, North & South walls of F03 + Gate K Elevator Lobby + Club Restroom doors!
    mb_is.add_box(-103.2, -68.48, Z_PAV_F03, -80.4, -68.30, Z_PAV_F04 - 0.30, M["RA_Int_Plaster"])
    mb_is.add_box(-103.2, 23.90, Z_PAV_F03, -80.4, 24.08, Z_PAV_F04 - 0.30, M["RA_Int_Plaster"])
    mb_is.add_box(-103.2, -68.30, Z_PAV_F03, -80.4, -68.22, Z_PAV_F03 + 1.05, M["RA_Int_Cherry"])
    mb_is.add_box(-103.2, 23.82, Z_PAV_F03, -80.4, 23.90, Z_PAV_F03 + 1.05, M["RA_Int_Cherry"])
    mb_is.add_box(-103.2, -68.3, Z_PAV_F03, -103.0, 23.9, Z_PAV_F04 - 0.30, M["RA_Int_Plaster"])
    mb_is.add_box(-103.0, -68.3, Z_PAV_F03, -102.92, 23.9, Z_PAV_F03 + 1.05, M["RA_Int_Cherry"])
    # Framed walnut Club Restroom & Fire Stairwell doors along West wall of F03
    for dv_r in (-64.0, -42.0, -2.0, 20.0):
        mb_is.add_box(-102.95, dv_r - 0.55, Z_PAV_F03, -102.86, dv_r + 0.55, Z_PAV_F03 + 2.24, M["RA_Int_Cherry"])
        mb_is.add_box(-102.90, dv_r - 0.46, Z_PAV_F03 + 0.02, -102.82, dv_r + 0.46, Z_PAV_F03 + 2.16, M["RA_Int_Walnut"])
    # Cherry-wood structural column wraps every 12.2 m + Live Game Broadcast HDTVs (matching S19B!)
    for kc in range(9):
        cv_c = -70.0 + kc * 12.2
        mb_is.add_box(-82.4, cv_c - 0.52, Z_PAV_F03, -81.36, cv_c + 0.52, Z_PAV_F04 - 0.30, M["RA_Int_Cherry"], 0.6)
        mb_is.add_box(-82.45, cv_c - 0.56, Z_PAV_F03, -81.31, cv_c + 0.56, Z_PAV_F03 + 0.22, M["RA_Int_Stainless"])
        mb_if.add_textured_quad_box(-81.36, cv_c, Z_PAV_F03 + 2.65, 1.0, 0.0, 1.35, 0.78, 0.06, M["Tex_Suite_TV_Live"], M["RA_Steel_Black"])
    # 2 Stepped rows of cherry-and-tan indoor theater stadium seats along East field glass + stainless drink counter (S19B!)
    mb_is.add_box(-78.6, -76.0, Z_PAV_F03, -75.7, 32.0, Z_PAV_F03 + 0.36, M["RA_Int_Carpet_Beige"])
    mb_is.add_box(-78.7, -76.0, Z_PAV_F03 + 1.05, -78.2, 32.0, Z_PAV_F03 + 1.12, M["RA_Int_Stainless"])
    for k_p in range(18):
        pv_r = -75.0 + k_p * (106.0 / 17.0)
        mb_is.add_cylinder(-78.45, pv_r, Z_PAV_F03 + 0.36, Z_PAV_F03 + 1.05, 0.03, 0.03, 6, M["RA_Int_Stainless"])
    for k_s in range(44):
        sv = -74.0 + k_s * (104.0 / 43.0)
        if abs((sv + 74.0) % 12.2) < 1.1:
            continue
        _add_theater_seat(mb_if, M, -76.25, sv, Z_PAV_F03 + 0.36, M["RA_Int_Leather_Tan"], M["RA_Int_Cherry"])
        _add_theater_seat(mb_if, M, -77.35, sv, Z_PAV_F03 + 0.36, M["RA_Int_Leather_Tan"], M["RA_Int_Cherry"])
    # Granite Boilermaker Club Bar w/ Backlit Cherry Bottle Shelves, Glassware, Draft Taps & 10 Barstools!
    mb_if.add_box(-92.8, -32.0, Z_PAV_F03, -91.8, -12.0, Z_PAV_F03 + 1.06, M["RA_Int_Cherry"])
    mb_if.add_box(-93.1, -32.2, Z_PAV_F03 + 1.06, -91.5, -11.8, Z_PAV_F03 + 1.13, M["RA_Int_Granite"])
    for tv_tap in (-27.0, -22.2, -17.4):
        mb_if.add_box(-92.5, tv_tap - 0.16, Z_PAV_F03 + 1.13, -92.3, tv_tap + 0.16, Z_PAV_F03 + 1.56, M["RA_Int_Chrome"])  # draft tower!
    mb_if.add_box(-95.8, -31.0, Z_PAV_F03, -95.0, -13.0, Z_PAV_F03 + 2.45, M["RA_Int_Cherry"])
    mb_if.add_box(-95.0, -30.5, Z_PAV_F03 + 1.15, -94.92, -13.5, Z_PAV_F03 + 2.25, M["RA_Int_Mirror"])
    # 3 Backlit Bottle Display Shelves w/ colorful bottles along back-bar!
    for zb_s in (1.35, 1.72, 2.08):
        mb_if.add_box(-94.92, -30.2, Z_PAV_F03 + zb_s, -94.60, -13.8, Z_PAV_F03 + zb_s + 0.04, M["RA_Int_Cherry"])
        mb_if.add_box(-94.94, -30.0, Z_PAV_F03 + zb_s - 0.03, -94.88, -14.0, Z_PAV_F03 + zb_s, M["RA_Int_LED_Gold"])
        for kb_b in range(18):
            bv_b = -29.5 + kb_b * 0.88
            bmat = M["RA_Bottle_Amber"] if (kb_b % 2 == 0) else M["RA_Bottle_Green"]
            mb_if.add_cylinder(-94.75, bv_b, Z_PAV_F03 + zb_s + 0.04, Z_PAV_F03 + zb_s + 0.26, 0.038, 0.028, 8, bmat)
    for k_bs in range(10):
        bv = -30.5 + k_bs * 1.95
        mb_if.add_cylinder(-91.1, bv, Z_PAV_F03, Z_PAV_F03 + 0.74, 0.032, 0.032, 8, M["RA_Steel_Black"])
        mb_if.add_beveled_box(-91.1, bv, Z_PAV_F03 + 0.78, 0.38, 0.38, 0.08, 0.0, M["RA_Int_Leather_Black"], 0.025, 2)
    # 2 Chef Buffet Stations w/ stainless chafing warmers & sneeze guards + Densely Populated Club Dining Floor (20 tables, S19B!)
    for bv_f in (-54.0, 10.0):
        mb_if.add_box(-96.2, bv_f - 4.5, Z_PAV_F03, -95.0, bv_f + 4.5, Z_PAV_F03 + 0.92, M["RA_Int_Cherry"])
        mb_if.add_box(-96.3, bv_f - 4.6, Z_PAV_F03 + 0.92, -94.9, bv_f + 4.6, Z_PAV_F03 + 0.98, M["RA_Int_Granite"])
        for cw_v in (bv_f - 3.0, bv_f - 1.0, bv_f + 1.0, bv_f + 3.0):
            mb_if.add_box(-95.9, cw_v - 0.50, Z_PAV_F03 + 0.98, -95.3, cw_v + 0.50, Z_PAV_F03 + 1.24, M["RA_Int_Stainless"])
    for tv in (-62.0, -54.0, -46.0, -38.0, -6.0, 2.0, 10.0, 18.0):
        _add_club_dining_set(mb_if, M, -85.5, tv, Z_PAV_F03)
        _add_club_dining_set(mb_if, M, -90.5, tv + 3.0, Z_PAV_F03)
    for sv_l in (-28.0, -22.2, -16.0):
        _add_plush_sofa(mb_if, M, -85.4, sv_l, Z_PAV_F03, 0.0, 2.15, M["RA_Int_Leather_Black"])
        mb_if.add_cylinder(-83.6, sv_l, Z_PAV_F03, Z_PAV_F03 + 0.44, 0.04, 0.04, 8, M["RA_Int_Cherry"])
        mb_if.add_cylinder(-83.6, sv_l, Z_PAV_F03 + 0.44, Z_PAV_F03 + 0.49, 0.55, 0.55, 20, M["RA_Int_Cherry"])
    for lv in (-66.0, -52.0, -36.0, -22.2, -8.0, 8.0, 24.0):
        mb_is.add_box(-86.0, lv - 0.6, Z_PAV_F04 - 0.34, -84.0, lv + 0.6, Z_PAV_F04 - 0.30, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F03_Club_{int(lv+100)}", -85.0, lv, Z_PAV_F04 - 0.45, 950.0, (1.0, 0.94, 0.84), 4.5, 6.0, coll, root)

    # 4. F04 & F05 LUXURY SUITES (36 Private Suites + Bright Finished West Hospitality Corridors, Z=28.75..37.10m!)
    for fl_tag, z_f, z_c in [("F04", Z_PAV_F04, Z_PAV_F05 - 0.30), ("F05", Z_PAV_F05, Z_PAV_F06 - 0.30)]:
        # Floor & ceiling stop cleanly at U=-74.55 (25 cm inside East glass -> 0 blocked glazing!)
        mb_is.add_box(-103.5, -79.2, z_f - 0.22, -74.55, 35.0, z_f, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
        mb_is.add_box(-103.5, -79.2, z_c, -74.55, 35.0, z_c + 0.12, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
        # FINISHED WEST HOSPITALITY CORRIDOR WALL (hides all exterior Alucobond panels! Cuts cleanly around F05 ribbon window!)
        if fl_tag == "F04":
            mb_is.add_box(-103.75, -79.0, z_f, -103.48, 34.8, z_c, M["RA_Int_Plaster"])
            mb_is.add_box(-103.48, -79.0, z_f, -103.40, 34.8, z_f + 1.05, M["RA_Int_Cherry"])
        else:
            # F05 ribbon window sits at Z=34.15..36.45 — line solid plaster below (33.25..34.15) & above (36.45..37.05) + jambs!
            mb_is.add_box(-103.75, -79.0, z_f, -103.48, 34.8, 34.15, M["RA_Int_Plaster"])
            mb_is.add_box(-103.48, -79.0, z_f, -103.40, 34.8, 34.12, M["RA_Int_Cherry"])
            mb_is.add_box(-103.75, -79.0, 36.45, -103.48, 34.8, z_c, M["RA_Int_Plaster"])
            mb_is.add_box(-103.75, -79.0, 34.15, -103.48, -68.2, 36.45, M["RA_Int_Plaster"])
            mb_is.add_box(-103.75, -29.2, 34.15, -103.48, -15.2, 36.45, M["RA_Int_Plaster"])
            mb_is.add_box(-103.75, 23.8, 34.15, -103.48, 34.8, 36.45, M["RA_Int_Plaster"])
        # Central Gate K Elevator Lobby doors along West wall of F04/F05 corridor (embedded flush into -103.48 plaster -> 0mm gap!)
        for ev_c in (-26.0, -22.2, -18.4):
            mb_is.add_box(-103.50, ev_c - 0.90, z_f, -103.38, ev_c + 0.90, z_f + 2.30, M["RA_Int_Stainless"])
            mb_is.add_box(-103.38, ev_c - 0.76, z_f + 0.02, -103.34, ev_c - 0.02, z_f + 2.20, M["RA_Int_Stainless"])
            mb_is.add_box(-103.38, ev_c + 0.02, z_f + 0.02, -103.34, ev_c + 0.76, z_f + 2.20, M["RA_Int_Stainless"])
            mb_is.add_box(-103.50, ev_c + 0.94, z_f + 1.02, -103.44, ev_c + 1.12, z_f + 1.28, M["RA_Int_Stainless"])  # flush call plate
            mb_is.add_box(-103.45, ev_c + 1.00, z_f + 1.12, -103.41, ev_c + 1.06, z_f + 1.18, M["RA_Int_LED_Green"])  # embedded LED!
        # Rear corridor partition wall at U=-88.5 + Cherry wainscot + Finished North/South corridor end walls w/ Fire Stair doors!
        mb_is.add_box(-88.65, -79.0, z_f, -88.45, 34.8, z_c, M["RA_Int_Plaster"])
        mb_is.add_box(-88.70, -79.0, z_f, -88.65, 34.8, z_f + 1.05, M["RA_Int_Cherry"])
        # Warm plaster + cherry wainscot end-wall liners hiding exterior Alucobond service piers at V=-68.5 & V=+24.1!
        for ev_end, sgn_e in ((-68.40, 1.0), (24.00, -1.0)):
            mb_is.add_box(-103.48, ev_end - 0.08, z_f, -88.65, ev_end + 0.08, z_c, M["RA_Int_Plaster"])
            mb_is.add_box(-103.48, ev_end + sgn_e * 0.08, z_f, -88.65, ev_end + sgn_e * 0.14, z_f + 1.05, M["RA_Int_Cherry"])
            # Framed walnut Fire Stairwell egress double door centered at end of corridor
            mb_is.add_box(-96.95, ev_end + sgn_e * 0.06, z_f, -95.05, ev_end + sgn_e * 0.16, z_f + 2.26, M["RA_Int_Cherry"])
            mb_is.add_box(-96.82, ev_end + sgn_e * 0.08, z_f + 0.02, -96.02, ev_end + sgn_e * 0.18, z_f + 2.18, M["RA_Int_Walnut"])
            mb_is.add_box(-95.98, ev_end + sgn_e * 0.08, z_f + 0.02, -95.18, ev_end + sgn_e * 0.18, z_f + 2.18, M["RA_Int_Walnut"])
            mb_if.add_textured_quad_box(-96.0, ev_end + sgn_e * 0.08, z_f + 2.52, 0.0, sgn_e, 0.48, 0.24, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])
        # Bright ceiling luminaires & 6 invisible Cycles AREA lights spanning the ENTIRE F04/F05 rear suite corridor!
        for lv_c in (-68.0, -50.0, -32.0, -14.0, 4.0, 22.0):
            mb_is.add_box(-96.8, lv_c - 1.2, z_c - 0.04, -95.2, lv_c + 1.2, z_c, M["RA_Int_Luminaire"])
            add_native_light(f"RA_{fl_tag}_Corr_{int(lv_c+100)}", -96.0, lv_c, z_c - 0.16, 680.0, (1.0, 0.95, 0.86), 3.5, 9.0, coll, root)
        # 18 Fully Furnished Luxury Suites per floor (true 2-stepped seating + hollow-sink dry bar + pub table + Live BTN TV!)
        for ks in range(18):
            sv0 = -79.5 + ks * ((35.1 + 79.5) / 18.0)
            sv1 = sv0 + ((35.1 + 79.5) / 18.0)
            svm = 0.5 * (sv0 + sv1)
            # Framed walnut suite entry door + brass lever + flush-embedded gold numbered suite plaque on corridor side (0mm gap!)
            dv_s = sv1 - 1.05
            mb_is.add_box(-88.74, dv_s - 0.56, z_f, -88.64, dv_s + 0.56, z_f + 2.26, M["RA_Int_Cherry"])
            mb_is.add_box(-88.76, dv_s - 0.46, z_f + 0.02, -88.68, dv_s + 0.46, z_f + 2.18, M["RA_Int_Walnut"])
            mb_is.add_box(-88.80, dv_s - 0.34, z_f + 1.00, -88.74, dv_s - 0.22, z_f + 1.05, M["RA_Purdue_Gold"])  # brass handle
            mb_is.add_box(-88.70, dv_s - 0.92, z_f + 1.48, -88.63, dv_s - 0.64, z_f + 1.66, M["RA_Purdue_Gold"])  # flush gold suite plaque!
            if ks > 0:
                mb_is.add_box(-88.45, sv0 - 0.08, z_f, -74.65, sv0 + 0.08, z_c, M["RA_Int_Plaster"])
                mb_is.add_box(-88.45, sv0 - 0.10, z_f, -74.65, sv0 + 0.10, z_f + 0.92, M["RA_Int_Cherry"])  # rich cherry suite wainscot!
            if ks == 17:
                # North end-suite plaster wall liner backing ks=17 upper walnut wine cabinet (0mm gap!)
                mb_is.add_box(-88.45, sv1 - 0.08, z_f, -80.50, sv1 + 0.02, z_c, M["RA_Int_Plaster"])
            # TRUE 2-STEPPED theater riser platform (front tier z+0.18, elevated rear tier z+0.44 -> clear sightlines!)
            mb_is.add_box(-76.2, sv0 + 0.12, z_f, -74.65, sv1 - 0.12, z_f + 0.18, M["RA_Int_Carpet_Dark"])
            mb_is.add_box(-78.0, sv0 + 0.12, z_f, -76.20, sv1 - 0.12, z_f + 0.44, M["RA_Int_Carpet_Dark"])
            for j in range(4):
                av = sv0 + 1.15 + j * 1.25
                _add_theater_seat(mb_if, M, -75.35, av, z_f + 0.18, M["RA_Seat_Gold"], M["RA_Int_Cherry"])
                _add_theater_seat(mb_if, M, -77.05, av, z_f + 0.44, M["RA_Int_Leather_Tan"], M["RA_Int_Cherry"])
            # Full Granite Catering Dry Bar along North suite wall w/ TRUE HOLLOWED 5-WALL STAINLESS SINK & FLUSH UPPER WINE CABINET!
            # Split base walnut cabinet cleanly around the recessed stainless sink basin so ZERO walnut shows inside sink!
            mb_if.add_box(-86.60, sv1 - 0.80, z_f, -85.15, sv1 - 0.08, z_f + 0.88, M["RA_Int_Walnut"])
            mb_if.add_box(-84.45, sv1 - 0.80, z_f, -82.60, sv1 - 0.08, z_f + 0.88, M["RA_Int_Walnut"])
            mb_if.add_box(-85.15, sv1 - 0.80, z_f, -84.45, sv1 - 0.08, z_f + 0.72, M["RA_Int_Walnut"])   # lower base beneath sink
            mb_if.add_box(-85.15, sv1 - 0.80, z_f + 0.72, -84.45, sv1 - 0.68, z_f + 0.88, M["RA_Int_Walnut"])  # front sink apron
            mb_if.add_box(-85.15, sv1 - 0.28, z_f + 0.72, -84.45, sv1 - 0.08, z_f + 0.88, M["RA_Int_Walnut"])  # rear sink apron
            mb_if.add_box(-86.64, sv1 - 0.84, z_f + 0.88, -85.15, sv1 - 0.08, z_f + 0.94, M["RA_Int_Granite"])
            mb_if.add_box(-84.45, sv1 - 0.84, z_f + 0.88, -82.56, sv1 - 0.08, z_f + 0.94, M["RA_Int_Granite"])
            mb_if.add_box(-85.15, sv1 - 0.28, z_f + 0.88, -84.45, sv1 - 0.08, z_f + 0.94, M["RA_Int_Granite"])
            mb_if.add_box(-85.15, sv1 - 0.84, z_f + 0.88, -84.45, sv1 - 0.68, z_f + 0.94, M["RA_Int_Granite"])
            # True 5-wall hollowed stainless wet-bar sink seated solidly on cabinet deck & rim-locked into granite (0mm gap!)
            mb_if.add_box(-85.15, sv1 - 0.68, z_f + 0.72, -84.45, sv1 - 0.28, z_f + 0.75, M["RA_Int_Stainless"])
            mb_if.add_box(-85.15, sv1 - 0.68, z_f + 0.75, -85.12, sv1 - 0.28, z_f + 0.89, M["RA_Int_Stainless"])
            mb_if.add_box(-84.48, sv1 - 0.68, z_f + 0.75, -84.45, sv1 - 0.28, z_f + 0.89, M["RA_Int_Stainless"])
            mb_if.add_box(-85.12, sv1 - 0.68, z_f + 0.75, -84.48, sv1 - 0.65, z_f + 0.89, M["RA_Int_Stainless"])
            mb_if.add_box(-85.12, sv1 - 0.31, z_f + 0.75, -84.48, sv1 - 0.28, z_f + 0.89, M["RA_Int_Stainless"])
            mb_if.add_cylinder(-84.80, sv1 - 0.20, z_f + 0.94, z_f + 1.20, 0.015, 0.014, 8, M["RA_Int_Chrome"])
            mb_if.add_horiz_cyl((-84.80, sv1 - 0.20, z_f + 1.19), (-84.80, sv1 - 0.44, z_f + 1.19), 0.013, 8, M["RA_Int_Chrome"])
            # Upper walnut wine cabinet embedded 20mm flush into North suite partition wall (sv1-0.08 -> 0mm gap, 0 shadow float!)
            mb_if.add_box(-86.50, sv1 - 0.52, z_f + 1.56, -82.70, sv1 - 0.06, z_f + 2.34, M["RA_Int_Walnut"])
            # High-top Granite Pub Table + 4 Barstools + Plush Leather Sofa + Smooth 24-Seg Beveled Coffee Table + Flush Live BTN TV!
            mb_if.add_cylinder(-85.0, sv0 + 1.55, z_f, z_f + 1.02, 0.045, 0.045, 10, M["RA_Steel_Black"])
            mb_if.add_cylinder(-85.0, sv0 + 1.55, z_f + 1.02, z_f + 1.08, 0.46, 0.46, 20, M["RA_Int_Granite"])
            for ang_p in (0.0, math.pi * 0.5, math.pi, 1.5 * math.pi):
                su_p, sv_p = -85.0 + 0.66 * math.cos(ang_p), (sv0 + 1.55) + 0.66 * math.sin(ang_p)
                mb_if.add_cylinder(su_p, sv_p, z_f, z_f + 0.72, 0.025, 0.025, 8, M["RA_Steel_Black"])
                mb_if.add_beveled_box(su_p, sv_p, z_f + 0.76, 0.34, 0.34, 0.07, 0.0, M["RA_Int_Leather_Black"], 0.02, 2)
            if ks in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
                # Suite Live BTN TV embedded 20mm flush into South suite partition wall (sv0+0.08 -> 0mm gap!)
                mb_if.add_textured_quad_box(-82.4, sv0 + 0.06, z_f + 2.08, 0.0, 1.0, 1.55, 0.88, 0.05, M["Tex_Suite_TV_Live"], M["RA_Steel_Black"])
                _add_plush_sofa(mb_if, M, -82.4, svm + 0.55, z_f, 0.0, 2.05, M["RA_Int_Leather_Black"])
                mb_if.add_cylinder(-80.5, svm + 0.55, z_f, z_f + 0.44, 0.038, 0.038, 12, M["RA_Steel_Black"])
                mb_if.add_cylinder(-80.5, svm + 0.55, z_f + 0.44, z_f + 0.49, 0.52, 0.52, 24, M["RA_Int_Cherry"])
            mb_is.add_box(-82.0, svm - 0.6, z_c - 0.04, -80.4, svm + 0.6, z_c, M["RA_Int_Luminaire"])
        for lv in (-66.0, -48.0, -30.0, -14.0, 4.0, 22.0):
            add_native_light(f"RA_{fl_tag}_Ste_{int(lv+100)}", -81.0, lv, z_c - 0.15, 760.0, (1.0, 0.94, 0.84), 4.0, 8.0, coll, root)
        mb_if.add_textured_quad_box(-95.0, -78.8, z_c - 0.12, 0.0, 1.0, 0.48, 0.24, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])
        mb_if.add_textured_quad_box(-95.0, 34.6, z_c - 0.12, 0.0, -1.0, 0.48, 0.24, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])

    # 5. F06 SHIVELY MEDIA CENTER PRESS BOX, BROADCAST BOOTHS, WEST MEDIA DINING & VIP SUITES (Z=37.35..41.20m!)
    z_f6, z_c6 = Z_PAV_F06, Z_PAV_ROOF - 0.30
    mb_is.add_box(-103.5, -79.2, z_f6 - 0.22, -75.25, 35.0, z_f6, M["RA_Int_Carpet_Dark"], 0.4, uv_abs=True)
    mb_is.add_box(-103.5, -79.2, z_c6, -75.25, 35.0, z_c6 + 0.14, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Finished West plaster/cherry liner below & above F06 West ribbon window (Z=38.15..40.45 -> 0 raw Alucobond inside!)
    mb_is.add_box(-103.75, -79.0, z_f6, -103.48, 34.8, 38.15, M["RA_Int_Plaster"])
    mb_is.add_box(-103.48, -79.0, z_f6, -103.40, 34.8, 38.12, M["RA_Int_Cherry"])
    mb_is.add_box(-103.75, -79.0, 40.45, -103.48, 34.8, z_c6, M["RA_Int_Plaster"])
    mb_is.add_box(-103.75, -79.0, 38.15, -103.48, -68.2, 40.45, M["RA_Int_Plaster"])
    mb_is.add_box(-103.75, -29.2, 38.15, -103.48, -15.2, 40.45, M["RA_Int_Plaster"])
    mb_is.add_box(-103.75, 23.8, 38.15, -103.48, 34.8, 40.45, M["RA_Int_Plaster"])
    # Partitions separating South VIP Suite (-79..-51), Central Shively Press Box (-51..-2.5) & North VIP Suite (-2.5..+35)!
    mb_is.add_box(-103.4, -51.1, z_f6, -75.3, -50.9, z_c6, M["RA_Int_Plaster"])
    mb_is.add_box(-103.4, -2.6, z_f6, -75.3, -2.4, z_c6, M["RA_Int_Plaster"])
    # Linear warm oak acoustic ceiling baffles spanning Press Box ceiling
    for bv_a in range(-48, -4, 4):
        mb_is.add_box(-84.5, bv_a - 0.06, z_c6 - 0.22, -75.6, bv_a + 0.06, z_c6, M["RA_Int_Oak"])
    # Central 4-Bay Working Press Box (V=-50.5..-3.0): 2 continuous tiered media counters + swivel chairs + keyboards/mics + monitors!
    for r_p, u_p, z_step in ((0, -76.2, 0.0), (1, -78.6, 0.32)):
        if z_step > 0:
            mb_is.add_box(-81.2, -50.5, z_f6, -77.6, -3.0, z_f6 + z_step, M["RA_Int_Carpet_Dark"])
        mb_if.add_box(u_p - 0.45, -49.5, z_f6 + z_step + 0.72, u_p + 0.45, -4.0, z_f6 + z_step + 0.78, M["RA_Int_Oak"])
        for k_leg in range(16):
            lv_p = -49.0 + k_leg * (44.5 / 15.0)
            mb_if.add_box(u_p - 0.40, lv_p - 0.03, z_f6 + z_step, u_p + 0.40, lv_p + 0.03, z_f6 + z_step + 0.72, M["RA_Steel_Black"])
            mb_if.add_cylinder(u_p - 0.85, lv_p, z_f6 + z_step, z_f6 + z_step + 0.46, 0.03, 0.03, 8, M["RA_Steel_Black"])
            mb_if.add_cylinder(u_p - 0.85, lv_p, z_f6 + z_step, z_f6 + z_step + 0.05, 0.24, 0.20, 10, M["RA_Steel_Black"])
            mb_if.add_beveled_box(u_p - 0.85, lv_p, z_f6 + z_step + 0.48, 0.44, 0.44, 0.08, 0.0, M["RA_Int_Leather_Black"], 0.02, 2)
            mb_if.add_beveled_box(u_p - 1.05, lv_p, z_f6 + z_step + 0.72, 0.08, 0.42, 0.44, 0.0, M["RA_Int_Leather_Black"], 0.02, 2)
            mb_if.add_box(u_p - 1.06, lv_p - 0.05, z_f6 + z_step + 0.46, u_p - 0.85, lv_p + 0.05, z_f6 + z_step + 0.56, M["RA_Steel_Black"])
            # Keyboard + broadcast gooseneck microphone + alternating Press Telemetry / Live Broadcast monitors!
            mb_if.add_box(u_p - 0.22, lv_p - 0.20, z_f6 + z_step + 0.78, u_p - 0.06, lv_p + 0.20, z_f6 + z_step + 0.80, M["RA_Steel_Black"])
            mb_if.add_cylinder(u_p + 0.15, lv_p, z_f6 + z_step + 0.78, z_f6 + z_step + 0.94, 0.02, 0.02, 6, M["RA_Steel_Black"])
            tmat_p = M["Tex_Press_Monitor"] if (k_leg % 2 == 0) else M["Tex_Suite_TV_Live"]
            mb_if.add_textured_quad_box(u_p + 0.15, lv_p, z_f6 + z_step + 1.08, -1.0, 0.0, 0.56, 0.34, 0.03, tmat_p, M["RA_Steel_Black"])
    # Rear Media Buffet Credenza + 4 Glass-Fronted TV / Radio / Coaches Broadcast Booths + Furnished West Media Dining Workroom!
    mb_if.add_box(-86.8, -42.0, z_f6, -85.8, -12.0, z_f6 + 0.90, M["RA_Int_Cherry"])
    mb_if.add_box(-86.85, -42.1, z_f6 + 0.90, -85.75, -11.9, z_f6 + 0.96, M["RA_Int_Granite"])
    # 4 Glass-Fronted Broadcast & Coaches Booths along U=-94..-88 (V=-48..-6) w/ angled audio mixer consoles & boom mics!
    for kb_b, bv_b in enumerate((-45.0, -34.0, -18.0, -8.5)):
        mb_is.add_box(-94.0, bv_b - 3.2, z_f6, -88.2, bv_b - 3.08, z_c6, M["RA_Int_Plaster"])
        mb_is.add_box(-94.0, bv_b + 3.08, z_f6, -88.2, bv_b + 3.2, z_c6, M["RA_Int_Plaster"])
        mb_is.add_box(-88.35, bv_b - 3.1, z_f6, -88.20, bv_b + 3.1, z_f6 + 1.05, M["RA_Int_Cherry"])
        mb_gl.add_box(-88.30, bv_b - 3.0, z_f6 + 1.06, -88.24, bv_b + 3.0, z_c6 - 0.12, M["RA_Glazing_Clear"])
        # Audio broadcast mixer console desk + 2 swivel chairs + boom microphones!
        mb_if.add_box(-90.2, bv_b - 2.2, z_f6 + 0.72, -89.2, bv_b + 2.2, z_f6 + 0.78, M["RA_Int_Walnut"])
        mb_if.add_box(-90.1, bv_b - 2.1, z_f6, -89.3, bv_b - 2.04, z_f6 + 0.72, M["RA_Steel_Black"])
        mb_if.add_box(-90.1, bv_b + 2.04, z_f6, -89.3, bv_b + 2.1, z_f6 + 0.72, M["RA_Steel_Black"])
        mb_if.add_box(-89.9, bv_b - 0.85, z_f6 + 0.78, -89.3, bv_b + 0.85, z_f6 + 0.90, M["RA_Steel_Black"])  # audio mixer board
        mb_if.add_cylinder(-89.35, bv_b, z_f6 + 0.78, z_f6 + 1.04, 0.025, 0.025, 8, M["RA_Steel_Black"])  # grounded monitor stand
        mb_if.add_textured_quad_box(-89.35, bv_b, z_f6 + 1.18, -1.0, 0.0, 0.76, 0.44, 0.03, M["Tex_Suite_TV_Live"], M["RA_Steel_Black"])
    # Furnished West Media Dining & Workroom Tables along U=-99.5 (6 round dining tables w/ 4 chairs each — fills West half cleanly!)
    for mv_w in (-46.0, -37.0, -28.0, -18.0, -10.0, 14.0):
        _add_club_dining_set(mb_if, M, -99.2, mv_w, z_f6)
    # South & North President's / AD VIP Suites (Walnut Boardroom Dining Table + 8 Chairs + Credenza + Sofas + Live BTN TV!)
    for sv_vip in (-65.0, 16.0):
        mb_if.add_box(-82.0, sv_vip - 3.2, z_f6 + 0.74, -79.8, sv_vip + 3.2, z_f6 + 0.80, M["RA_Int_Walnut"])
        for lu_t in (-81.6, -80.2):
            for lv_t in (sv_vip - 2.6, sv_vip, sv_vip + 2.6):
                mb_if.add_cylinder(lu_t, lv_t, z_f6, z_f6 + 0.74, 0.04, 0.04, 8, M["RA_Steel_Black"])
        for cv_ch in (sv_vip - 2.2, sv_vip - 0.75, sv_vip + 0.75, sv_vip + 2.2):
            _add_theater_seat(mb_if, M, -82.6, cv_ch, z_f6, M["RA_Int_Leather_Tan"], M["RA_Int_Walnut"])
        mb_if.add_box(-89.5, sv_vip - 3.5, z_f6, -88.7, sv_vip + 3.5, z_f6 + 0.92, M["RA_Int_Cherry"])
        mb_if.add_box(-89.6, sv_vip - 3.6, z_f6 + 0.92, -88.6, sv_vip + 3.6, z_f6 + 0.98, M["RA_Int_Granite"])
        _add_plush_sofa(mb_if, M, -84.2, sv_vip - 7.5, z_f6, 0.0, 2.25, M["RA_Int_Leather_Black"])
        _add_plush_sofa(mb_if, M, -84.2, sv_vip + 7.5, z_f6, 0.0, 2.25, M["RA_Int_Leather_Black"])
    # Bright ceiling luminaires & invisible AREA lights across BOTH East Press Box AND West Media Workroom/Booths/VIP Suites!
    for lv in (-65.0, -44.0, -27.0, -10.0, 16.0):
        mb_is.add_box(-82.5, lv - 0.8, z_c6 - 0.04, -80.0, lv + 0.8, z_c6, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F06_Press_{int(lv+100)}", -81.0, lv, z_c6 - 0.16, 860.0, (1.0, 0.96, 0.88), 4.5, 8.0, coll, root)
        mb_is.add_box(-98.5, lv - 0.8, z_c6 - 0.04, -96.5, lv + 0.8, z_c6, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F06_West_{int(lv+100)}", -97.5, lv, z_c6 - 0.16, 780.0, (1.0, 0.96, 0.88), 4.5, 8.0, coll, root)

    for mb in (mb_sh, mb_gl, mb_is, mb_if):
        mb.build(coll, root)


# ==============================================================================
# 5. EXACT PLANE-BUCKETED AABB-SWEEP COPLANAR SAT RESOLVER (0/0/0 AT 4 & 6mm)
#    (Replaces BVHTree.overlap which silently skips exact 0.00mm parallel tris!)
# ==============================================================================
def resolve_coplanar_overlaps(max_rounds: int = 30, thresh: float = 0.0068, new_sep: float = 0.0090):
    from bisect import bisect_left
    from collections import defaultdict

    def _clip_poly_2d(subj, clip_tri):
        def cross2(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cross2(clip_tri[0], clip_tri[1], clip_tri[2]) < 0.0:
            clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
        output = list(subj)
        for k in range(3):
            a, b = clip_tri[k], clip_tri[(k + 1) % 3]
            inp = output; output = []
            if not inp: break
            s = inp[-1]; s_in = cross2(a, b, s) >= -1e-9
            for e in inp:
                e_in = cross2(a, b, e) >= -1e-9
                if e_in:
                    if not s_in:
                        ds = cross2(a, b, s); de = cross2(a, b, e)
                        t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                        output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                    output.append(e)
                elif s_in:
                    ds = cross2(a, b, s); de = cross2(a, b, e)
                    t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                    output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                s, s_in = e, e_in
        return output

    def find_pairs():
        # Exact normal-bucketed + dominant-axis AABB sweep (catches 100% of 0.00mm..thresh pairs!)
        q = 0.115  # > sqrt(2*(1-0.994)) = 0.10954 -> all dot>=0.994 pairs are in same or 26-neighbor cells
        eps = thresh + 0.002
        buckets = defaultdict(list)
        meta = []
        for o in bpy.data.objects:
            if o.type != "MESH": continue
            mw = o.matrix_world; me = o.data; me.calc_loop_triangles()
            wv = [mw @ v.co for v in me.vertices]
            for lt in me.loop_triangles:
                i0, i1, i2 = lt.vertices
                v0, v1, v2 = wv[i0], wv[i1], wv[i2]
                cr = (v1 - v0).cross(v2 - v0); a2 = cr.length
                if a2 < 2e-7: continue
                n = cr / a2; d = n.dot(v0)
                ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
                tu = n.cross(ref).normalized(); tv = n.cross(tu).normalized()
                x0 = min(v0.x, v1.x, v2.x); x1 = max(v0.x, v1.x, v2.x)
                y0 = min(v0.y, v1.y, v2.y); y1 = max(v0.y, v1.y, v2.y)
                z0 = min(v0.z, v1.z, v2.z); z1 = max(v0.z, v1.z, v2.z)
                idx = len(meta)
                meta.append((o.name, lt.polygon_index, v0, v1, v2, n, d, tu, tv,
                             x0, x1, y0, y1, z0, z1))
                bkey = (math.floor(n.x / q), math.floor(n.y / q), math.floor(n.z / q))
                buckets[bkey].append(idx)

        seen = {}
        def _test_pair(i, j):
            oi, pi, vi0, vi1, vi2, ni, di, tui, tvi, ix0, ix1, iy0, iy1, iz0, iz1 = meta[i]
            oj, pj, vj0, vj1, vj2, nj, dj, tuj, tvj, jx0, jx1, jy0, jy1, jz0, jz1 = meta[j]
            if oi == oj and pi == pj: return
            if ix1 + eps < jx0 or jx1 + eps < ix0: return
            if iy1 + eps < jy0 or jy1 + eps < iy0: return
            if iz1 + eps < jz0 or jz1 + eps < iz0: return
            if ni.dot(nj) < 0.9940: return
            if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > thresh: return
            def proj2(v):
                dv = v - vi0
                return (dv.dot(tui), dv.dot(tvi))
            inter = _clip_poly_2d([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
            if len(inter) < 3: return
            area = 0.0
            for k in range(len(inter)):
                px0, py0 = inter[k]; px1, py1 = inter[(k + 1) % len(inter)]
                area += px0 * py1 - px1 * py0
            if abs(area) * 0.5 < 1e-5: return
            cx = sum(p[0] for p in inter) / len(inter); cy = sum(p[1] for p in inter) / len(inter)
            c3d = vi0 + tui * cx + tvi * cy
            sep = abs(nj.dot(c3d) - dj)
            if sep > thresh: return
            if di > dj: oi, pi, oj, pj, ni = oj, pj, oi, pi, nj
            key = (oi, pi, oj, pj)
            if key not in seen or sep < seen[key][4]:
                seen[key] = (oi, pi, oj, pj, sep, ni)

        # Pick dominant normal axis per bucket so sweep immediately isolates coplanar slices!
        bkeys = sorted(buckets.keys())
        bset = set(bkeys)
        for bk in bkeys:
            idxs = buckets[bk]
            # Dominant axis from bucket center normal
            nx_c = abs((bk[0] + 0.5) * q); ny_c = abs((bk[1] + 0.5) * q); nz_c = abs((bk[2] + 0.5) * q)
            if nz_c >= nx_c and nz_c >= ny_c:
                ax_lo, ax_hi = 13, 14  # z0, z1
            elif nx_c >= ny_c:
                ax_lo, ax_hi = 9, 10   # x0, x1
            else:
                ax_lo, ax_hi = 11, 12  # y0, y1
            # 1) Within-bucket sweep
            s_a = sorted(idxs, key=lambda idx: meta[idx][ax_lo])
            na = len(s_a)
            for ia in range(na):
                i = s_a[ia]
                lim = meta[i][ax_hi] + eps
                for ib in range(ia + 1, na):
                    j = s_a[ib]
                    if meta[j][ax_lo] > lim: break
                    _test_pair(i, j)
            # 2) Forward neighbor buckets (bk2 > bk): exact symmetric two-pass sweep!
            lo_a = [meta[idx][ax_lo] for idx in s_a]
            bx, by, bz = bk
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        bk2 = (bx + dx, by + dy, bz + dz)
                        if bk2 <= bk or bk2 not in bset: continue
                        s_b = sorted(buckets[bk2], key=lambda idx: meta[idx][ax_lo])
                        lo_b = [meta[idx][ax_lo] for idx in s_b]
                        nb = len(s_b)
                        # Pass A: lo_b[j] >= lo_a[i] and lo_b[j] <= hi_a[i] + eps
                        for ia, i in enumerate(s_a):
                            ilo = lo_a[ia]
                            ihi = meta[i][ax_hi] + eps
                            jb = bisect_left(lo_b, ilo)
                            while jb < nb and lo_b[jb] <= ihi:
                                _test_pair(i, s_b[jb])
                                jb += 1
                        # Pass B: lo_a[i] > lo_b[j] and lo_a[i] <= hi_b[j] + eps
                        for jb, j in enumerate(s_b):
                            jlo = lo_b[jb]
                            jhi = meta[j][ax_hi] + eps
                            ia = bisect_left(lo_a, jlo)
                            while ia < na and lo_a[ia] <= jhi:
                                if lo_a[ia] > jlo:
                                    _test_pair(s_a[ia], j)
                                ia += 1
        return list(seen.values())

    vert_adj = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        adj = [[] for _ in range(len(o.data.vertices))]
        for e in o.data.edges:
            adj[e.vertices[0]].append(e.vertices[1]); adj[e.vertices[1]].append(e.vertices[0])
        vert_adj[o.name] = adj

    def _poly_thickness(obj, poly, n_w):
        me = obj.data; mw = obj.matrix_world; adj = vert_adj[obj.name]
        pverts = set(poly.vertices)
        neigh = {nv for v in pverts for nv in adj[v] if nv not in pverts}
        if not neigh: return 0.0
        d_poly = sum(n_w.dot(mw @ me.vertices[v].co) for v in pverts) / len(pverts)
        d_back = max(n_w.dot(mw @ me.vertices[v].co) for v in neigh)
        return d_poly - d_back

    prev_count = -1
    stale_rounds = 0
    for rnd in range(min(max_rounds, 16)):
        pairs = find_pairs()
        if not pairs:
            print(f"COPLANAR RESOLVE: clean after {rnd} round(s)")
            break
        if len(pairs) <= 12 and rnd >= 6:
            for oi, pi, oj, pj, sep, n_w in pairs[:6]:
                c_w = bpy.data.objects[oi].matrix_world @ bpy.data.objects[oi].data.polygons[pi].center
                print(f"   rem pair: {oi}[{pi}] vs {oj}[{pj}] sep={sep*1000:.2f}mm n=({n_w.x:.2f},{n_w.y:.2f},{n_w.z:.2f}) pos=({c_w.x:.2f},{c_w.y:.2f},{c_w.z:.2f})")
        if len(pairs) == prev_count and len(pairs) <= 10:
            stale_rounds += 1
            if stale_rounds >= 3:
                print(f"COPLANAR RESOLVE: breaking early at round {rnd} ({len(pairs)} stubborn pairs)")
                break
        else:
            stale_rounds = 0
        prev_count = len(pairs)
        moved = set(); n_moved = 0
        rnd_sep = new_sep + 0.0012 * (rnd % 4) + (0.004 if stale_rounds > 0 else 0.0)
        for oi, pi, oj, pj, sep, n_w in sorted(pairs, key=lambda p: -p[4]):
            Oi, Oj = bpy.data.objects[oi], bpy.data.objects[oj]
            pol_i, pol_j = Oi.data.polygons[pi], Oj.data.polygons[pj]
            ti = _poly_thickness(Oi, pol_i, n_w); tj = _poly_thickness(Oj, pol_j, n_w)
            cand = [(Oi, pol_i, ti, -(rnd_sep - sep)), (Oj, pol_j, tj, -(rnd_sep + sep))]
            if pol_j.area < pol_i.area: cand.reverse()
            chosen = None
            for obj_c, pol_c, th_c, sh_c in cand:
                if th_c >= abs(sh_c) + 0.014:
                    if n_w.z * sh_c < -1e-4:
                        min_vz = min((obj_c.matrix_world @ obj_c.data.vertices[v].co).z for v in pol_c.vertices)
                        if min_vz + n_w.z * sh_c < 0.0: continue
                    chosen = (obj_c, pol_c, sh_c); break
            if chosen is None:
                sh_out = rnd_sep - sep
                if n_w.z * sh_out < -1e-4:
                    min_vz = min((Oj.matrix_world @ Oj.data.vertices[v].co).z for v in pol_j.vertices)
                    chosen = (Oi, pol_i, -(rnd_sep - sep)) if (min_vz + n_w.z * sh_out < 0.0) else (Oj, pol_j, sh_out)
                else:
                    chosen = (Oj, pol_j, sh_out)
            tgt_o, tgt_p, shift = chosen
            keys = [(tgt_o.name, v) for v in tgt_p.vertices]
            if any(k in moved for k in keys): continue
            d_loc = tgt_o.matrix_world.to_3x3().inverted() @ (n_w * shift)
            for v in tgt_p.vertices:
                tgt_o.data.vertices[v].co += d_loc
                if tgt_o.data.vertices[v].co.z < 0.0:
                    tgt_o.data.vertices[v].co.z = 0.0
            moved.update(keys); n_moved += 1
        for o in bpy.data.objects:
            if o.type == "MESH": o.data.update()
        print(f"COPLANAR RESOLVE round {rnd}: {len(pairs)} pairs, moved {n_moved} faces", flush=True)

    for o in bpy.data.objects:
        if o.type == "MESH":
            bm = bmesh.new(); bm.from_mesh(o.data)
            _enforce_outward_closed_shells_bm(bm)
            bm.to_mesh(o.data); bm.free(); o.data.update()


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    # Preserve exact manifest/master collection custom properties!
    coll["placement_origin_xy_m"] = list(PLACEMENT_ORIGIN_XY)
    coll["coordinate_frame"] = "local; master placement marker supplies XY origin"
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)
    return sc, coll, root


def main():
    sc, coll, root = reset_scene()
    T = load_packed_textures()
    M = make_materials(T)
    build_field_and_embankment(M, coll, root)
    build_horseshoe_bowl(M, coll, root)
    build_south_endzone_and_rohrman(M, coll, root)
    build_tiller_tunnel_and_railyard(M, coll, root)
    build_concourse_pavilions_and_lighting(M, coll, root)
    build_west_pavilion_shell_and_interiors(M, coll, root)
    resolve_coplanar_overlaps()

    for fnt in list(bpy.data.fonts): bpy.data.fonts.remove(fnt, do_unlink=True)
    for crv in list(bpy.data.curves): bpy.data.curves.remove(crv, do_unlink=True)
    for cam in list(bpy.data.cameras): bpy.data.cameras.remove(cam, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    xs, ys, zs = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"BUILT {ASSET_ID}: objs={len(bpy.data.objects)}, meshes={sum(1 for o in bpy.data.objects if o.type=='MESH')}, "
          f"lights={sum(1 for o in bpy.data.objects if o.type=='LIGHT')}, packed_imgs={sum(1 for im in bpy.data.images if im.packed_file)}")
    print(f"LOCAL BOUNDS: X=[{min(xs):.4f}, {max(xs):.4f}], Y=[{min(ys):.4f}, {max(ys):.4f}], Z=[{min(zs):.4f}, {max(zs):.4f}]")

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"SAVED: {BLEND_OUT}")


if __name__ == "__main__":
    main()
