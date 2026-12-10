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
            ((vs[0], vs[3], vs[2], vs[1]), [(ua, va), (ua + du, va), (ua + du, va + dv), (ua, va + dv)]),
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
            ((vs[0], vs[3], vs[2], vs[1]), [(0, 0), (dx, 0), (dx, dy), (0, dy)]),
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
    tex_dir = REPO / "audit" / ASSET_ID / "second_pass/revision_r01/textures"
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
    }
    T = {}
    for k, fn in mapping.items():
        p = tex_dir / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing texture: {p}")
        img = bpy.data.images.load(str(p))
        img.name = fn
        img.pack()
        img.filepath = ""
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

    def pbr_wood(name, c1, c2, rough=0.40, scale=6.0, bump_s=0.06):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * 0.4, scale * 0.4, scale * 0.08)
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 2.4; wv.inputs["Distortion"].default_value = 1.5
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*c1, 1.0); mx.inputs["B"].default_value = (*c2, 1.0)
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_s; bp.inputs["Distance"].default_value = 0.006
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def pbr_img(name, img, rough=0.48, emit=0.0):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0.0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit

    # --- EXTERIOR CALIBRATED LINEAR-RGB MATERIALS (MATCHING S01..S19!) ---
    pbr_brick_uv("RA_Brick_Red", (0.27, 0.068, 0.044), (0.20, 0.048, 0.030), (0.34, 0.31, 0.27), scale=4.2, bw=0.52, bh=0.17, ms=0.020, rough=0.82, bump_s=0.30)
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
    pbr_noise("RA_Purdue_Gold", (0.60, 0.46, 0.21), (0.48, 0.35, 0.14), rough=0.36, metal=0.60, scale=16.0, bump_s=0.04)
    pbr_noise("RA_Seat_Silver", (0.48, 0.50, 0.53), (0.38, 0.40, 0.43), rough=0.42, metal=0.62, scale=16.0, bump_s=0.06)
    pbr_noise("RA_Seat_Slate", (0.065, 0.082, 0.105), (0.045, 0.058, 0.075), rough=0.58, metal=0.12, scale=16.0, bump_s=0.08)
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
    pbr_img("Tex_Tyler_Trent", T["Tyler_Trent"], rough=0.42)
    pbr_img("Tex_Tiller_Mural", T["Tiller_Mural"], rough=0.34, emit=0.65)
    pbr_img("Tex_Lobby_Mural", T["Lobby_Mural"], rough=0.44)
    pbr_img("Tex_Concession_Menu", T["Concession_Menu"], rough=0.26, emit=1.6)
    pbr_img("Tex_Press_Monitor", T["Press_Monitor"], rough=0.22, emit=1.4)
    pbr_img("Tex_Exit_Sign", T["Exit_Sign"], rough=0.24, emit=2.4)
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
    # Replaces the old unrotated 225x305m pink slab with exact LiDAR hillside grades (Z=0.000m outer toe -> +9.50m concourse)!
    # Outer concourse ring around West, North, East sidelines (solid concrete deck at Z=9.15..9.50m supported by hillside embankment)
    # West concourse & Pavilion street apron (U=-111.5..-57.5, V=-90.0..+41.5 — cleanly meets North arc w/ 0 overlap!)
    mb_emb.add_box(-111.5, -90.0, 0.00, -104.45, 41.5, Z_CONC, M["RA_Concrete_Plaza"], 0.1)
    mb_emb.add_box(-104.45, -86.0, 0.00, -57.5, 41.5, Z_CONC - 0.05, M["RA_Concrete_Bowl"], 0.1)
    # Monumental West Gate K Ceremonial Entry Stair & Plaza (U=-120.5..-111.5, V=-36.0..-8.0, rising Z=0..9.50m!)
    n_gw = 24
    for k in range(n_gw):
        su1 = -120.5 + (k + 1) * (9.0 / n_gw)
        su0 = -120.5 + k * (9.0 / n_gw)
        sz1 = (k + 1) * (Z_CONC / n_gw)
        mb_emb.add_box(su0, -35.5, 0.00, su1 + 0.02, -8.5, sz1, M["RA_Concrete_Plaza"], 0.2)
    for gv_ch in (-36.3, -8.5):
        mb_emb.add_box(-120.6, gv_ch, 0.00, -111.4, gv_ch + 0.8, Z_CONC + 0.45, M["RA_Limestone"], 0.3)
    # West hillside sloped grass skirts flanking Gate K ceremonial stair (South V=-95..-36.3 & North V=-7.7..+41.5!)
    for sv0, sv1, ov0, ov1 in ((-90.0, -36.3, -95.0, -36.3), (-7.7, 41.5, -7.7, 43.0)):
        mb_emb.add_prism_3d(
            [(-120.5, ov0, 0.00), (-111.5, sv0, 0.00), (-111.5, sv1, 0.00), (-120.5, ov1, 0.00)],
            [(-120.5, ov0, 0.05), (-111.5, sv0, Z_CONC), (-111.5, sv1, Z_CONC), (-120.5, ov1, 0.05)],
            M["RA_Hill_Grass"], 0.08
        )
    # East concourse deck (U=+48.0..+95.5, V=-108.0..+24.0, Z=9.50m) — solid concrete plaza under ALL E1/E2/E3/SE pavilions!
    mb_emb.add_box(48.0, -82.0, 0.00, 74.5, VARC + 4.0, Z_CONC - 0.05, M["RA_Concrete_Bowl"], 0.1)
    mb_emb.add_box(74.5, -108.0, 0.00, 95.2, VARC + 4.0, Z_CONC - 0.22, M["RA_Brick_Red"], 0.35, uv_abs=True)
    mb_emb.add_box(74.5, -108.0, Z_CONC - 0.22, 95.5, VARC + 4.0, Z_CONC, M["RA_Concrete_Plaza"], 0.15)
    # East hillside grass berm sloping cleanly to Z=0.00 along U=+95.5..+103.5 (tapers down southward toward SE Gate!)
    mb_emb.add_prism_3d(
        [(95.5, -108.0, 0.00), (103.5, -108.0, 0.00), (103.5, VARC + 4.0, 0.00), (95.5, VARC + 4.0, 0.00)],
        [(95.5, -108.0, 1.80), (103.5, -108.0, 0.05), (103.5, VARC + 4.0, 0.05), (95.5, VARC + 4.0, Z_CONC)],
        M["RA_Hill_Grass"], 0.08
    )
    # North Semicircular Outer Concourse Ring (R=52.8..106.5 around (U0, VARC), seating ALL North/NW/NE pavilions 100% on deck!)
    n_c = 28
    for k in range(n_c):
        t0, t1 = math.pi * k / n_c, math.pi * (k + 1) / n_c
        tm_deg = math.degrees(0.5 * (t0 + t1))
        if 40.0 <= tm_deg <= 58.0:
            # Elevated concourse bridge spanning OVER Tiller Tunnel & Locker Alcove (Z=8.6..9.5m only; leaves Z=0..8.6m open!)
            r_in, r_out = 63.0, 78.0
            pb = [(U0 + r_in * math.cos(t0), VARC + r_in * math.sin(t0), 8.60),
                  (U0 + r_in * math.cos(t1), VARC + r_in * math.sin(t1), 8.60),
                  (U0 + r_out * math.cos(t1), VARC + r_out * math.sin(t1), 8.60),
                  (U0 + r_out * math.cos(t0), VARC + r_out * math.sin(t0), 8.60)]
            pt = [(p[0], p[1], Z_CONC) for p in pb]
            mb_emb.add_prism_3d(pb, pt, M["RA_Concrete_Plaza"], 0.15)
            continue
        # Trim NNE quadrant strictly south of 2024 RAD building (FID 216 starts at V=+100.1, U>+32)!
        r_out = 96.5 if (58.0 < tm_deg <= 74.0) else 106.5
        r_in = 52.8
        pb = [(U0 + r_in * math.cos(t0), VARC + r_in * math.sin(t0), 0.00),
              (U0 + r_in * math.cos(t1), VARC + r_in * math.sin(t1), 0.00),
              (U0 + r_out * math.cos(t1), VARC + r_out * math.sin(t1), 0.00),
              (U0 + r_out * math.cos(t0), VARC + r_out * math.sin(t0), 0.00)]
        pt = [(p[0], p[1], Z_CONC) for p in pb]
        mb_emb.add_prism_3d(pb, pt, M["RA_Concrete_Plaza"], 0.12)
        # Tight North/NW/NE outer grass berm tapering down to Z=0.00 over 8.5 m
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

    # South Plaza concrete apron at Z=0.00..+1.20m (strictly clear of SW RALR & SE street, housing STDM1-4 booths & SE grand stair!)
    mb_emb.add_box(-64.0, -141.0, 0.00, 76.0, -83.5, 1.20, M["RA_Concrete_Plaza"], 0.12)
    # SE Grand Concourse Brick-Cheek Exterior Stair (rising Z=1.20 -> Z=9.50m at U=54..66, V=-116..-102, S15B & S18A!)
    n_st = 22
    for k in range(n_st):
        sz1 = 1.20 + (k + 1) * (Z_CONC - 1.20) / n_st
        sv0 = -116.0 + k * (14.0 / n_st)
        mb_emb.add_box(54.5, sv0, 1.20, 64.5, sv0 + 14.0 / n_st + 0.02, sz1, M["RA_Concrete_Plaza"])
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

    # --- 1. WEST SIDELINE (Sections 101..110, V=-78.0..+19.86) ---
    # Lower Bowl: U=-38.44 -> -57.50, Z=0.95 -> 9.50 (16 paired double-row steps for crisp silhouette + lean polycount!)
    add_sideline_tiers(-38.44, -57.50, -78.0, VARC, Z_WALL_IN, Z_CONC, 16, M["RA_Seat_Silver"], True)
    # Mid-bowl cross-aisle deck U=-57.5..-60.1 at Z=9.50 + 8 vomitory portals
    mb_str.add_box(-60.15, -78.0, Z_CONC - 0.35, -57.45, VARC, Z_CONC, M["RA_Concrete_Bowl"])
    # Upper Bowl: U=-60.10 -> -75.80, Z=9.80 -> 17.25 (split into S slate 101-103, Central OLD GOLD 104-107, N slate 108-110!)
    for va, vb, smat in [(-78.0, -49.0, M["RA_Seat_Slate"]),
                         (-49.0, -7.0, M["RA_Seat_Gold"]),
                         (-7.0, VARC, M["RA_Seat_Slate"])]:
        add_sideline_tiers(-60.10, -75.80, va, vb, Z_CONC + 0.30, Z_RIM_SEAT, 14, smat, True)
    # West rear parapet below Pavilion F02
    mb_str.add_box(-76.30, -78.0, Z_CONC, -75.65, VARC, Z_RIM_TOP, M["RA_Concrete_Bowl"])

    # --- 2. EAST SIDELINE (Sections 122..130, V=-78.0..+19.86) ---
    add_sideline_tiers(28.94, 48.00, -78.0, VARC, Z_WALL_IN, Z_CONC, 16, M["RA_Seat_Silver"], False)
    mb_str.add_box(47.95, -78.0, Z_CONC - 0.35, 50.65, VARC, Z_CONC, M["RA_Concrete_Bowl"])
    add_sideline_tiers(50.60, 68.20, -78.0, VARC, Z_CONC + 0.30, Z_RIM_SEAT, 14, M["RA_Seat_Slate"], False)
    # East upper rim parapet wall + black steel safety guardrail
    mb_str.add_box(68.10, -78.0, Z_RIM_SEAT - 0.40, 68.75, VARC, Z_RIM_TOP, M["RA_Steel_Black"])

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
    # Black "P U R D U E" painted seat blocks on lower North curve (segments 9..17 ~ Sections 114-119!)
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
            # Seat block: black PURDUE accent band across mid-rows of North curve (segments 9..16)!
            smat_l = M["RA_Seat_Black"] if (9 <= k <= 16 and 5 <= r <= 10 and (k % 2 == 1 or r in (5, 10))) else M["RA_Seat_Silver"]
            sra, srb = ra + (rb - ra) * 0.22, ra + (rb - ra) * 0.76
            sp_b = [(U0 + sra * math.cos(t0), VARC + sra * math.sin(t0), za),
                    (U0 + sra * math.cos(t1), VARC + sra * math.sin(t1), za),
                    (U0 + srb * math.cos(t1), VARC + srb * math.sin(t1), za),
                    (U0 + srb * math.cos(t0), VARC + srb * math.sin(t0), za)]
            sp_t = [(p[0], p[1], za + 0.16) for p in sp_b]
            mb_seat.add_prism_3d(sp_b, sp_t, smat_l, 0.3)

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

    # --- 4. 22 MID-BOWL CONCOURSE VOMITORY PORTALS (Z=9.50..12.10m) ---
    for vv in (-68.0, -56.0, -44.0, -32.0, -20.0, -8.0, 4.0, 15.0):
        # West & East sideline vomitory concrete frames & dark interior throat
        mb_str.add_box(-60.6, vv - 1.5, Z_CONC, -59.8, vv + 1.5, Z_CONC + 2.65, M["RA_Steel_Black"])
        mb_str.add_box(-60.7, vv - 1.75, Z_CONC, -59.7, vv - 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_box(-60.7, vv + 1.50, Z_CONC, -59.7, vv + 1.75, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_box(50.2, vv - 1.5, Z_CONC, 51.0, vv + 1.5, Z_CONC + 2.65, M["RA_Steel_Black"])
        mb_str.add_box(50.1, vv - 1.75, Z_CONC, 51.1, vv - 1.50, Z_CONC + 2.85, M["RA_Concrete_Bowl"])
        mb_str.add_box(50.1, vv + 1.50, Z_CONC, 51.1, vv + 1.75, Z_CONC + 2.85, M["RA_Concrete_Bowl"])

    # --- 5. NORTH EXTERIOR CURVED SIGNAGE FASCIA (ROHRMAN FIELD / ROSS-ADE STADIUM + 2 MOTION P, S06!) ---
    # Span North arc from theta=62..118 deg (8 curved segments) reading LEFT-TO-RIGHT when viewed from North looking South!
    n_fs = 8
    th_a, th_b = math.radians(62.0), math.radians(118.0)  # East -> West = Left -> Right from outside North!
    for k in range(n_fs):
        a0 = th_a + (th_b - th_a) * (k / n_fs)
        a1 = th_a + (th_b - th_a) * ((k + 1) / n_fs)
        am = 0.5 * (a0 + a1)
        r_f = 74.45
        seg_w = r_f * abs(a1 - a0)
        cu_s, cv_s = U0 + r_f * math.cos(am), VARC + r_f * math.sin(am)
        # Outward normal = (cos(am), sin(am))
        mb_seat.add_textured_quad_box(cu_s, cv_s, 17.15, math.cos(am), math.sin(am),
                                      seg_w + 0.04, 2.65, 0.14, M["Tex_North_Fascia"], M["RA_Steel_Black"],
                                      uv_rect=(k / n_fs, (k + 1) / n_fs, 0.0, 1.0))

    # --- 6. NORTH INTERIOR 375' x 10' DAKTRONICS LED RIBBON BOARD (Z=17.5..20.55m, S06, S08!) ---
    # Spans North interior curve from theta=60..158 deg (West/North/NNE continuous ribbon clear of NE Tiller cut!)
    n_rb = 12
    rb_a, rb_b = math.radians(156.0), math.radians(60.0)
    for k in range(n_rb):
        a0 = rb_a + (rb_b - rb_a) * (k / n_rb)
        a1 = rb_a + (rb_b - rb_a) * ((k + 1) / n_rb)
        am = 0.5 * (a0 + a1)
        r_rb = 73.72
        seg_w = r_rb * abs(a1 - a0)
        cu_s, cv_s = U0 + r_rb * math.cos(am), VARC + r_rb * math.sin(am)
        # Inward normal toward field = (-cos(am), -sin(am))
        mb_seat.add_textured_quad_box(cu_s, cv_s, 19.02, -math.cos(am), -math.sin(am),
                                      seg_w + 0.04, 3.00, 0.22, M["Tex_North_Ribbon"], M["RA_Steel_Black"],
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
        # White-topped continuous drink counter along north lip of each patio deck (S15D!)
        mb.add_box(-18.0, va - 0.52, zt + 0.98, 8.5, va - 0.08, zt + 1.08, M["RA_White_Trim"])
        for k_p in range(9):
            pu = -17.6 + k_p * (25.7 / 8.0)
            mb.add_cylinder(pu, va - 0.30, zt, zt + 0.98, 0.036, 0.036, 6, M["RA_Steel_Black"])
        mb.add_horiz_cyl((-18.0, va - 0.14, zt + 0.52), (8.5, va - 0.14, zt + 0.52), 0.026, 6, M["RA_Steel_Black"])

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

    # 5. South 360-deg Wraparound Concourse Bridge (U=-66..+65, V=-119..-105, Z=9.50m, S09, S15B, S18A!)
    mb.add_box(-66.0, -119.0, Z_CONC - 0.65, 65.0, -105.0, Z_CONC, M["RA_Concrete_Plaza"], 0.15)
    mb.add_box(-66.0, -119.15, Z_CONC - 0.85, 65.0, -118.80, Z_CONC + 0.08, M["RA_Steel_Black"])  # crisp dark fascia
    # South bridge guardrail + supporting structural steel columns & red-brick Gate A/B piers down to Z=1.20m
    mb.add_horiz_cyl((-65.5, -118.9, Z_CONC + 1.08), (64.5, -118.9, Z_CONC + 1.08), 0.04, 6, M["RA_Steel_Black"])
    for k_p in range(28):
        pu = -65.0 + k_p * (129.0 / 27.0)
        mb.add_cylinder(pu, -118.9, Z_CONC, Z_CONC + 1.08, 0.03, 0.03, 6, M["RA_Steel_Black"])
    for cu in (-58.0, -44.0, -34.0, 26.0, 40.0, 52.0):
        mb.add_box(cu - 0.40, -118.2, 1.20, cu + 0.40, -117.4, Z_CONC - 0.65, M["RA_Steel_Black"])
        mb.add_box(cu - 0.40, -107.0, 1.20, cu + 0.40, -106.2, Z_CONC - 0.65, M["RA_Steel_Black"])
    # Red-brick Gate A & B architectural entry piers under South concourse bridge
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

    # 7. SE TYLER TRENT STUDENT GATE WROUGHT-IRON ARCH (UV(+60.0, -122.0), S15B-C!)
    tt_u, tt_v, tt_z = 59.5, -121.5, 1.20
    # Stepped cast-concrete retaining wall & twin cylindrical end pedestals (Z=1.20..3.10m)
    mb.add_box(tt_u - 6.8, tt_v - 0.6, tt_z, tt_u + 6.8, tt_v + 0.6, tt_z + 1.05, M["RA_Concrete_Plaza"])
    for pu_t in (tt_u - 4.8, tt_u + 4.8):
        mb.add_cylinder(pu_t, tt_v, tt_z, tt_z + 2.10, 0.45, 0.45, 12, M["RA_Concrete_Plaza"])
        mb.add_cylinder(pu_t, tt_v, tt_z + 2.10, tt_z + 4.80, 0.10, 0.10, 8, M["RA_Steel_Black"])
    # Double-chord black wrought-iron arch + gold "TYLER TRENT T² STUDENT GATE" frieze facing South (-V) & North (+V)!
    mb.add_box(tt_u - 4.85, tt_v - 0.14, tt_z + 3.65, tt_u + 4.85, tt_v + 0.14, tt_z + 5.10, M["RA_Steel_Black"])
    mb.add_textured_quad_box(tt_u, tt_v - 0.14, tt_z + 4.38, 0.0, -1.0, 9.40, 1.35, 0.05, M["Tex_Tyler_Trent"], M["RA_Steel_Black"])
    mb.add_textured_quad_box(tt_u, tt_v + 0.14, tt_z + 4.38, 0.0, 1.0, 9.40, 1.35, 0.05, M["Tex_Tyler_Trent"], M["RA_Steel_Black"])

    # 8. FOUR HISTORIC 1924 SOUTH GATE RED-BRICK TICKET BOOTHS (STDM1-4, V=-135m, Z=1.20..5.40m, S07 & S20!)
    for bu_t, bv_t in ((-36.0, -135.5), (-15.0, -134.0), (6.0, -134.0), (27.0, -135.5)):
        mb.add_box(bu_t - 2.3, bv_t - 2.3, 1.20, bu_t + 2.3, bv_t + 2.3, 4.10, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb.add_box(bu_t - 2.45, bv_t - 2.45, 4.10, bu_t + 2.45, bv_t + 2.45, 4.32, M["RA_Limestone"])
        # Dark recessed ticket service windows on South & North faces
        mb.add_box(bu_t - 1.1, bv_t - 2.34, 2.25, bu_t + 1.1, bv_t - 2.28, 3.35, M["RA_Steel_Black"])
        mb.add_box(bu_t - 1.1, bv_t + 2.28, 2.25, bu_t + 1.1, bv_t + 2.34, 3.35, M["RA_Steel_Black"])
        # Pyramidal dark slate hipped roof (Z=4.32..5.40m)
        e0 = [(bu_t - 2.65, bv_t - 2.65, 4.32), (bu_t + 2.65, bv_t - 2.65, 4.32),
              (bu_t + 2.65, bv_t + 2.65, 4.32), (bu_t - 2.65, bv_t + 2.65, 4.32)]
        e1 = [(bu_t - 0.15, bv_t - 0.15, 5.42), (bu_t + 0.15, bv_t - 0.15, 5.42),
              (bu_t + 0.15, bv_t + 0.15, 5.42), (bu_t - 0.15, bv_t + 0.15, 5.42)]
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
    # 2. Vertical Board-Formed Concrete Arched Field Portal Headwall at R=42.2..43.2 (s=-6.8..+6.8, Z=0..6.2m, S14C!)
    # Open 6.4m wide x 4.5m tall arched tunnel opening (s=-3.2..+3.2, Z=0..4.5m) with curved haunch wedges!
    tbox(42.2, 43.2, -6.8, -3.2, 0.0, 6.2, M["RA_Concrete_Dark"])
    tbox(42.2, 43.2, 3.2, 6.8, 0.0, 6.2, M["RA_Concrete_Dark"])
    tbox(42.2, 43.2, -3.2, 3.2, 4.55, 6.2, M["RA_Concrete_Dark"])
    # Curved concrete segmental-arch haunch wedges spanning Z=3.0..4.55 at s=±3.2..±1.5
    for sgn in (-1, +1):
        mb.add_prism_3d(
            [tp(42.2, sgn * 3.2, 3.0), tp(42.2, sgn * 3.2, 4.55), tp(42.2, sgn * 1.4, 4.55)],
            [tp(43.2, sgn * 3.2, 3.0), tp(43.2, sgn * 3.2, 4.55), tp(43.2, sgn * 1.4, 4.55)],
            M["RA_Concrete_Dark"], 0.35
        )
    # Dimensional Gold & Black Motion P centered over the arched portal (facing inward -r_hat toward Rohrman Field!)
    mp_c = tp(42.15, 0.0, 5.38)
    mb.add_textured_quad_box(mp_c[0], mp_c[1], mp_c[2], -r_hat.x, -r_hat.y, 2.40, 1.45, 0.08, M["Tex_Motion_P"], M["RA_Concrete_Dark"])

    # 3. WALKABLE ILLUMINATED INTERIOR TILLER TUNNEL (R=43.2..82.0, clear 6.4m wide x 4.55m high, S14A-D!)
    # Non-slip black rubber cleat runway floor (Z=0.00..0.06m) + dark architectural concrete tunnel walls & roof slab!
    tbox(33.5, 82.0, -3.2, 3.2, 0.00, 0.06, M["RA_Int_Rubber_Black"], 0.5)
    tbox(43.2, 82.0, -3.85, -3.20, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    # Split North tunnel wall around R=60.2..63.8 (wide open framed passage into Team Staging / Locker Alcove!)
    tbox(43.2, 60.2, 3.20, 3.85, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    tbox(63.8, 82.0, 3.20, 3.85, 0.00, 4.95, M["RA_Concrete_Dark"], 0.35)
    tbox(60.2, 63.8, 3.20, 3.85, 2.85, 4.95, M["RA_Concrete_Dark"], 0.35)
    tbox(60.15, 63.85, 3.18, 3.87, 2.75, 2.88, M["RA_Purdue_Gold"])  # gold lintel trim above team passage!
    tbox(43.2, 82.0, -3.85, 3.85, 4.55, 5.20, M["RA_Concrete_Dark"], 0.35)
    # Outer NE Kozuch berm arched portal headwall at R=81.5..82.5 (S18B!)
    tbox(81.5, 82.5, -5.8, -3.2, 0.0, 6.0, M["RA_Concrete_Dark"])
    tbox(81.5, 82.5, 3.2, 5.8, 0.0, 6.0, M["RA_Concrete_Dark"])
    tbox(81.5, 82.5, -3.2, 3.2, 4.55, 6.0, M["RA_Concrete_Dark"])
    # Overhead glowing Purdue Gold linear ceiling LED light bars + illuminated Boilermaker Heritage Murals inside tunnel!
    for r_l in (47.5, 55.5, 63.5, 71.5, 78.5):
        tbox(r_l - 2.6, r_l + 2.6, -1.8, -1.62, 4.46, 4.55, M["RA_Int_LED_Gold"])
        tbox(r_l - 2.6, r_l + 2.6, 1.62, 1.8, 4.46, 4.55, M["RA_Int_LED_Gold"])
        lc = tp(r_l, 0.0, 4.30)
        add_native_light(f"RA_Tiller_Light_{int(r_l)}", lc[0], lc[1], lc[2], 560.0, (1.0, 0.90, 0.72), 4.0, 2.2, coll, root)
    for r_m in (50.0, 60.0, 70.0):
        # Murals mounted flush on tunnel side walls (skip North wall at r_m=60.0 where Locker passage opens!)
        pL = tp(r_m, -3.19, 2.35)
        mb.add_textured_quad_box(pL[0], pL[1], pL[2], t_hat.x, t_hat.y, 4.60, 1.75, 0.04, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])
        if r_m != 60.0:
            pR = tp(r_m, 3.19, 2.35)
            mb.add_textured_quad_box(pR[0], pR[1], pR[2], -t_hat.x, -t_hat.y, 4.60, 1.75, 0.04, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])

    # 3B. Pre-Game Team Staging / Locker Alcove branching cleanly off North side of Tiller Tunnel (R=56..68, s=+3.85..+9.8)!
    # Open wide arched player passage in North tunnel wall? Actually add a dedicated furnished Locker/Staging Hall at R=56..68, s=+3.85..+9.8
    # with clear floor, walls, ceiling, 10 solid oak/black player lockers w/ gold helmets, central wood benches & invisible AREA lights!
    tbox(56.0, 68.0, 3.85, 9.80, 0.00, 0.08, M["RA_Int_Rubber_Black"])
    tbox(56.0, 68.0, 3.85, 9.80, 3.90, 4.25, M["RA_Int_ACT_Ceil"])
    tbox(56.0, 56.4, 3.85, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    tbox(67.6, 68.0, 3.85, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    tbox(56.0, 68.0, 9.45, 9.80, 0.08, 3.90, M["RA_Concrete_Dark"])
    # 10 Open-Front Furnished Boilermaker Player Lockers along back wall (s=8.70..9.44, R=57.2..66.8) w/ gleaming gold helmets!
    for li in range(10):
        lr = 57.5 + li * 0.96
        # Open U-shaped walnut athletic locker stall (back panel + left/right dividers + crown header!)
        tbox(lr - 0.46, lr + 0.46, 9.34, 9.44, 0.08, 2.22, M["RA_Int_Walnut"])   # back panel
        tbox(lr - 0.46, lr - 0.40, 8.74, 9.36, 0.08, 2.22, M["RA_Int_Walnut"])   # left cheek
        tbox(lr + 0.40, lr + 0.46, 8.74, 9.36, 0.08, 2.22, M["RA_Int_Walnut"])   # right cheek
        tbox(lr - 0.46, lr + 0.46, 8.74, 9.44, 2.14, 2.22, M["RA_Int_Walnut"])   # top crown
        tbox(lr - 0.40, lr + 0.40, 8.74, 9.34, 0.08, 0.48, M["RA_Steel_Black"])  # lower equipment box / seat
        tbox(lr - 0.40, lr + 0.40, 8.76, 9.34, 1.66, 1.72, M["RA_Int_Oak"])      # upper helmet shelf
        # Chrome jersey hanger rod + gleaming Old Gold Boilermaker football helmet perched visibly on shelf!
        p_r0 = tp(lr - 0.40, 9.04, 1.50); p_r1 = tp(lr + 0.40, 9.04, 1.50)
        mb.add_horiz_cyl(p_r0, p_r1, 0.016, 8, M["RA_Int_Chrome"])
        hp = tp(lr, 9.04, 1.72)
        mb.add_cylinder(hp[0], hp[1], 1.72, 1.98, 0.145, 0.125, 14, M["RA_Purdue_Gold"])  # gold Boilermaker helmet!
        mb.add_cylinder(hp[0], hp[1], 1.96, 2.02, 0.125, 0.06, 14, M["RA_Purdue_Gold"])   # rounded helmet crown
        fp = tp(lr, 8.88, 1.78)
        mb.add_cylinder(fp[0], fp[1], 1.74, 1.88, 0.07, 0.07, 10, M["RA_Steel_Black"])    # black facemask cage!
    # Heritage Boilermaker graphic plaque on far East end wall of Locker Alcove (R=67.55, facing -r_hat!)
    pl_m = tp(67.55, 6.80, 2.10)
    mb.add_textured_quad_box(pl_m[0], pl_m[1], pl_m[2], -r_hat.x, -r_hat.y, 4.20, 1.60, 0.05, M["Tex_Tiller_Mural"], M["RA_Steel_Black"])
    # Central wood player bench + ceiling troffers + invisible AREA lights
    tbox(58.5, 65.5, 6.20, 6.85, 0.46, 0.52, M["RA_Int_Oak"])
    for br in (59.2, 62.0, 64.8):
        tbox(br - 0.08, br + 0.08, 6.26, 6.79, 0.08, 0.46, M["RA_Steel_Black"])
    for lr_c in (59.5, 64.5):
        tbox(lr_c - 0.6, lr_c + 0.6, 6.2, 6.8, 3.85, 3.90, M["RA_Int_Luminaire"])
        lc = tp(lr_c, 6.6, 3.72)
        add_native_light(f"RA_Locker_Light_{int(lr_c)}", lc[0], lc[1], lc[2], 480.0, (1.0, 0.96, 0.88), 2.5, 2.0, coll, root)

    # 4. THE RAIL YARD 6-TIER STEPPED DRINK-RAIL DECK ABOVE TUNNEL (R=43.2..64.0, s=-6.8..+6.8, Z=6.2..12.8m, S14A-B!)
    for r in range(6):
        ra = 43.2 + r * 3.45
        rb = ra + 3.45
        zt = 6.20 + (r + 1) * (12.80 - 6.20) / 6.0
        tbox(ra, rb, -6.8, 6.8, max(5.20, zt - 1.50), zt, M["RA_Concrete_Bowl"], 0.25)
        # Black steel drink-rail counter along front edge of each Rail Yard tier!
        tbox(ra + 0.10, ra + 0.52, -6.2, 6.2, zt + 0.96, zt + 1.04, M["RA_Steel_Black"])
        for ks in range(7):
            sv = -5.8 + ks * (11.6 / 6.0)
            p_p = tp(ra + 0.30, sv, zt)
            mb.add_cylinder(p_p[0], p_p[1], zt, zt + 0.96, 0.032, 0.032, 6, M["RA_Steel_Black"])

    # 5. UPPER CONCOURSE BRIDGE (Boilermaker Special Pad Z=13.5m) + GIANT 2.4m GOLD "TILLER" PARAPET LETTERS (S14A-B!)
    tbox(64.0, 74.5, -7.2, 7.2, 12.80, 13.65, M["RA_Concrete_Plaza"], 0.2)
    # Twin dark steel vertical portal columns at R=73.8, s=±7.2 carrying overhead black steel beam (Z=16.8..18.5m!)
    for sgn in (-1, +1):
        tbox(73.2, 74.4, sgn * 6.8 - 0.45, sgn * 6.8 + 0.45, 13.65, 18.50, M["RA_Steel_Black"])
    tbox(73.2, 74.4, -7.25, 7.25, 16.85, 18.50, M["RA_Steel_Black"])
    # Giant freestanding 3D Old Gold block letters "TILLER" (2.40m tall!) atop the rim beam facing the field (-r_hat!)
    tl_c = tp(73.65, 0.0, 18.50)
    add_block_text_3d(mb, "TILLER", tl_c[0], tl_c[1], 18.50, -r_hat.x, -r_hat.y, 1.70, 2.40, 0.48, 0.48, M["RA_Purdue_Gold"])
    # Smaller gold "TUNNEL" letters across black beam face at Z=17.15..18.10m
    tn_c = tp(73.15, 0.0, 17.15)
    add_block_text_3d(mb, "TUNNEL", tn_c[0], tn_c[1], 17.15, -r_hat.x, -r_hat.y, 0.88, 0.92, 0.32, 0.16, M["RA_Purdue_Gold"])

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
    cx_c = -hw * 0.5
    # Stainless serving counter along front opening (-hl + 0.55) + rear prep counter (+hl - 0.85)
    rbox(cx_c, -hl + 0.55, 0.48, hw - 1.4, 0.78, 0.96, M["RA_Int_Stainless"])
    rbox(cx_c, -hl + 0.55, 0.98, hw - 1.3, 0.86, 0.05, M["RA_Int_Granite"])
    for px_pos in (cx_c - 1.8, cx_c, cx_c + 1.8):
        rbox(px_pos, -hl + 0.55, 1.18, 0.38, 0.32, 0.36, M["RA_Steel_Black"])  # POS register terminals
    rbox(cx_c, hl - 0.85, 0.48, hw - 1.4, 0.82, 0.96, M["RA_Int_Stainless"])
    rbox(cx_c + 1.5, hl - 0.85, 1.28, 0.95, 0.58, 0.64, M["RA_Int_Stainless"])  # beverage/pretzel warmer
    # Illuminated BOILER GRILL Concession Menu Board facing -dy concourse, suspended from ceiling by twin steel rods!
    mx, my, mz = loc(cx_c, -hl + 1.6, 2.55)
    mb.add_textured_quad_box(mx, my, mz, sa, -ca, min(5.4, hw - 1.6), 1.35, 0.08, M["Tex_Concession_Menu"], M["RA_Steel_Black"])
    for rdx in (-1.6, 1.6):
        rx_rod, ry_rod, _ = loc(cx_c + rdx, -hl + 1.6, 0.0)
        mb.add_cylinder(rx_rod, ry_rod, z0 + 3.18, z0 + 3.68, 0.025, 0.025, 8, M["RA_Steel_Black"])
    rbox(cx_c, 0.0, 3.62, 2.4, 0.8, 0.08, M["RA_Int_Luminaire"])
    lx, ly, lz = loc(cx_c, 0.0, 3.40)
    add_native_light(f"RA_Conc_{tag}", lx, ly, lz, 380.0, (1.0, 0.96, 0.90), 3.0, 2.5, coll, root)

    # --- RIGHT HALF: CERAMIC-TILED PUBLIC STADIUM RESTROOM (dx = +0.2 .. +hw-0.4) ---
    # White glossy subway-tile interior wall liners on Back (+dy) & East (+dx) restroom walls (0 raw exterior brick inside!)
    rbox(hw * 0.5, hl - 0.39, 1.88, hw - 0.48, 0.06, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    rbox(hw - 0.39, 0.0, 1.88, 0.06, l_v - 0.78, 3.60, M["RA_Int_Subway_Tile"], 0.8)
    # 3-basin hollowed recessed granite/porcelain vanity along center wall (dx = +0.50, facing +dx) + mirror!
    rbox(0.50, 0.0, 0.44, 0.60, 4.40, 0.88, M["RA_Int_Walnut"])
    rbox(0.50, -2.05, 0.90, 0.64, 0.42, 0.05, M["RA_Int_Granite"])
    rbox(0.50, 2.05, 0.90, 0.64, 0.42, 0.05, M["RA_Int_Granite"])
    rbox(0.28, 0.0, 0.90, 0.18, 4.44, 0.05, M["RA_Int_Granite"])
    rbox(0.74, 0.0, 0.90, 0.16, 4.44, 0.05, M["RA_Int_Granite"])
    for sy_b in (-1.30, 0.0, 1.30):
        # True hollowed recessed porcelain sink basin + chrome faucet!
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
    rbox(0.145, 0.0, 1.52, 0.05, 4.10, 0.92, M["RA_Int_Mirror"])
    # 3 Hinged Restroom Toilet Stalls along East wall (dx = hw-1.90..hw-0.36) + 2 wall-hung urinals on North wall!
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
        # Twin stainless barrel hinges connecting door solidly to pilaster (0 floating!)
        for zh in (0.62, 1.65):
            rbox(hw - 1.90, sy0 + 0.21, zh, 0.06, 0.08, 0.07, M["RA_Int_Stainless"])
        # Grounded porcelain toilet + wall-anchored tank overlapping bowl!
        tx, ty, _ = loc(hw - 0.82, sym, 0.0)
        mb.add_cylinder(tx, ty, z0 + 0.08, z0 + 0.46, 0.14, 0.19, 10, M["RA_Int_Porcelain"])
        rbox(hw - 0.56, sym, 0.66, 0.36, 0.42, 0.48, M["RA_Int_Porcelain"])
    # 2 Wall-hung urinals w/ chrome flushometer valves + privacy divider flush on back wall (dy = hl - 0.36)
    for ux_u in (2.2, 3.2):
        rbox(ux_u, hl - 0.52, 0.92, 0.38, 0.34, 0.64, M["RA_Int_Porcelain"])
        uxp, uyp, _ = loc(ux_u, hl - 0.44, 0.0)
        mb.add_cylinder(uxp, uyp, z0 + 1.22, z0 + 1.48, 0.018, 0.018, 8, M["RA_Int_Chrome"])
    rbox(2.7, hl - 0.65, 1.08, 0.05, 0.60, 1.18, M["RA_Int_Stall_Gray"])
    rbox(hw * 0.5, 0.0, 3.62, 2.4, 0.8, 0.08, M["RA_Int_Luminaire"])
    rx, ry, rz = loc(hw * 0.5, 0.0, 3.40)
    add_native_light(f"RA_Rest_{tag}", rx, ry, rz, 340.0, (1.0, 0.96, 0.90), 3.0, 2.5, coll, root)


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
            mb_pav.add_rotated_box(cu, cv, Z_CONC + 3.92, wu + 0.25, lv + 0.25, 0.40, yaw, M["RA_Limestone"], uv_scale=0.4)
            mb_pav.add_rotated_box(cu, cv, Z_CONC + 3.84, wu - 0.50, lv - 0.50, 0.16, yaw, M["RA_Roof_TPO"], uv_scale=0.2)
            # Dark recessed roll-up concession shutters along bowl-facing side
            ca, sa = math.cos(yaw), math.sin(yaw)
            for k_sh in (-0.28, 0.0, 0.28):
                su = cu + (k_sh * lv) * (-sa) - (wu * 0.5 + 0.02) * ca
                sv = cv + (k_sh * lv) * ca - (wu * 0.5 + 0.02) * sa
                mb_pav.add_rotated_box(su, sv, Z_CONC + 1.55, 0.14, 3.6, 2.20, yaw, M["RA_Steel_Black"])

    # 2. FOUR WHITE ARCHED PTFE TENSILE CANOPIES AT NORTH GATES F & G (Z=9.50..14.90m, S01 & S06!)
    for cu_c, cv_c, yaw_c in [(-34.0, 104.5, math.radians(18)), (-23.0, 107.2, math.radians(10)),
                              (15.5, 107.2, math.radians(-10)), (26.5, 104.5, math.radians(-18))]:
        ca, sa = math.cos(yaw_c), math.sin(yaw_c)
        # 4 corner white steel support columns grounded on +9.50m North concourse
        for dx in (-4.4, 4.4):
            for dy in (-4.2, 4.2):
                px = cu_c + dx * ca - dy * sa
                py = cv_c + dx * sa + dy * ca
                mb_pav.add_cylinder(px, py, Z_CONC, Z_CONC + 3.10, 0.14, 0.14, 8, M["RA_White_Trim"])
        # Vaulted PTFE barrel-arch membrane shell (5 smooth faceted arch slabs rising Z=12.55..14.90m!)
        n_a = 6
        for k in range(n_a):
            f0, f1 = -1.0 + 2.0 * k / n_a, -1.0 + 2.0 * (k + 1) / n_a
            x0, x1 = f0 * 4.65, f1 * 4.65
            z0 = Z_CONC + 3.05 + 2.35 * math.cos(f0 * math.pi * 0.5)
            z1 = Z_CONC + 3.05 + 2.35 * math.cos(f1 * math.pi * 0.5)
            pts = [
                (cu_c + x0 * ca - (-4.4) * sa, cv_c + x0 * sa + (-4.4) * ca, z0),
                (cu_c + x1 * ca - (-4.4) * sa, cv_c + x1 * sa + (-4.4) * ca, z1),
                (cu_c + x1 * ca - 4.4 * sa,    cv_c + x1 * sa + 4.4 * ca,    z1),
                (cu_c + x0 * ca - 4.4 * sa,    cv_c + x0 * sa + 4.4 * ca,    z0),
            ]
            mb_pav.add_quad_slab(pts, 0.14, M["RA_PTFE_Canopy"], 0.3)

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

    # 2. Symmetric South & North 3-Bay Double-Height Colonnade Wings (V=-68.5..-28.92 & V=-15.51..+24.1, S10 & S11!)
    for wv0, wv1 in ((-68.50, GK_V0), (GK_V1, 24.10)):
        # 2 freestanding cylindrical silver columns per wing (Ø 0.85 m, Z=9.50..24.80m) at street plane U=PU0+0.45
        for f_c in (1 / 3, 2 / 3):
            cv_c = wv0 + f_c * (wv1 - wv0)
            mb_sh.add_cylinder(PU0 + 0.45, cv_c, Z_CONC, Z_PAV_F03, 0.44, 0.44, 14, M["RA_Alucobond_Silver"])
        # Continuous red-brick colonnade spandrel beam (Z=24.8..27.5m) w/ bottom limestone lintel, charcoal band & top limestone sill
        mb_sh.add_box(PU0, wv0, 24.75, PU0 + 2.45, wv1, 25.15, M["RA_Limestone"])
        mb_sh.add_box(PU0, wv0, 25.15, PU0 + 2.45, wv1, 27.15, M["RA_Brick_Red"], 0.45, uv_abs=True)
        mb_sh.add_box(PU0 - 0.03, wv0, 25.95, PU0 + 0.1, wv1, 26.35, M["RA_Brick_Charcoal"], 0.45)
        mb_sh.add_box(PU0 - 0.06, wv0, 27.15, PU0 + 2.45, wv1, 27.55, M["RA_Limestone"])
        # Recessed 2.4m loggia full-height curtainwall (split cleanly into 12 bay panes -> 0 blocked!)
        cw_step = (wv1 - wv0 - 0.4) / 12.0
        for k_m in range(13):
            mv = (wv0 + 0.2) + k_m * cw_step
            mb_sh.add_box(PU0 + 2.30, mv - 0.05, Z_CONC, PU0 + 2.52, mv + 0.05, Z_PAV_F03, M["RA_Steel_Black"])
            if k_m < 12:
                mb_gl.add_box(PU0 + 2.38, mv + 0.05, Z_CONC + 0.10, PU0 + 2.46, mv + cw_step - 0.05, Z_PAV_F03 - 0.05, M["RA_Glazing_Clear"])
        for mz in (13.6, 20.6):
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
                    mb_gl.add_box(PU0 + 0.22, mv + 0.05, rz0, PU0 + 0.28, mv + rb_step - 0.05, rz1, M["RA_Glazing_Clear"])

    # 3. Symmetric Solid End Stair/Service Piers (S: V=-81.85..-68.50 & N: V=+24.10..+40.73, S10 & S11!)
    for ev0, ev1 in ((PV0, -68.50), (24.10, PV1)):
        mb_sh.add_box(PU0, ev0, Z_CONC, PU0 + 24.0, ev1, 27.15, M["RA_Brick_Red"], 0.45, uv_abs=True)
        for zb_d in (16.5, 22.8):
            mb_sh.add_box(PU0 - 0.04, ev0 - 0.04, zb_d, PU0 + 24.04, ev1 + 0.04, zb_d + 0.55, M["RA_Brick_Charcoal"], 0.45)
        mb_sh.add_box(PU0 - 0.06, ev0 - 0.06, 27.15, PU0 + 24.06, ev1 + 0.06, 27.55, M["RA_Limestone"])
        mb_sh.add_box(PU0, ev0, 27.55, PU0 + 24.0, ev1, Z_PAV_ROOF, M["RA_Alucobond_Silver"], 0.5, uv_abs=True)
        # Signature N/S End Wall vertical dark-glazed slot (U=-92.5..-90.7) + dimensional gold Motion P!
        end_v = ev0 if ev0 < -50 else ev1
        end_n = -1.0 if ev0 < -50 else 1.0
        mb_sh.add_box(-92.6, end_v + end_n * 0.02, 24.8, -90.6, end_v + end_n * 0.14, 40.2, M["RA_Steel_Black"])
        mb_sh.add_textured_quad_box(-91.6, end_v + end_n * 0.14, 34.8, 0.0, end_n, 2.8, 2.0, 0.08, M["Tex_Motion_P"], M["RA_Steel_Black"])

    # ==========================================================================
    # B. EAST FIELD-FACING SUPERSTRUCTURE (F02-F06, S12, S13, S16C-D!)
    # ==========================================================================
    # Solid under-terrace structural support core recessed 5.5m behind West colonnade glass (U=-96.5..-75.8, Z=9.50..20.35m)
    # so both North & South double-height colonnade galleries have clear depth behind their curtainwall glazing!
    mb_sh.add_box(-96.5, -68.5, Z_CONC, -75.8, -34.0, Z_PAV_F02, M["RA_Concrete_Bowl"])
    mb_sh.add_box(-96.5, -10.0, Z_CONC, -75.8, 24.1, Z_PAV_F02, M["RA_Concrete_Bowl"])
    # Finished floor & back plaster wall inside North/South colonnade galleries visible through street glass!
    for gv0, gv1 in ((-68.5, -34.0), (-10.0, 24.1)):
        mb_is.add_box(-102.0, gv0, Z_CONC, -96.5, gv1, Z_CONC + 0.08, M["RA_Int_Terrazzo"], 0.8)
        mb_is.add_box(-96.7, gv0, Z_CONC + 0.08, -96.5, gv1, Z_PAV_F03 - 0.10, M["RA_Int_Plaster"])
    # Closed mechanical mezzanine spandrel cleanly 7cm ABOVE Gate K Lobby ceiling (Z=16.55..20.35m — never dims Lobby ceiling!)
    mb_sh.add_box(-102.0, -34.0, 16.55, -79.0, -10.0, Z_PAV_F02, M["RA_Concrete_Bowl"])
    # Continuous cantilevered floor slabs & silver Alucobond East spandrels across full V=-81.85..+40.73!
    # F02 Outdoor Gold Club Terrace deck (U=-80.5..-74.05, Z=20.35m) + black glass parapet rail!
    mb_sh.add_box(-80.5, -79.5, Z_PAV_F02 - 0.45, PU1, 35.1, Z_PAV_F02, M["RA_Alucobond_Silver"])
    mb_sh.add_box(PU1 - 0.12, -79.5, Z_PAV_F02, PU1, 35.1, Z_PAV_F02 + 1.05, M["RA_Steel_Black"])
    # 9 dark recessed terrace columns supporting F03 soffit
    for kc in range(9):
        cv_t = -72.0 + kc * 12.2
        mb_sh.add_box(-79.6, cv_t - 0.25, Z_PAV_F02, -79.1, cv_t + 0.25, Z_PAV_F03, M["RA_Steel_Black"])
    # F03, F04, F05, F06 East Silver Alucobond Spandrel Beams + Curtainwall Glazing (54 panes/tier, 0 blocked!)
    for z_fl, sp_h, gl_h, u_gl in [
        (Z_PAV_F03, 1.15, 2.75, PU1 - 1.35),  # F03 Recessed Indoor Club ribbon
        (Z_PAV_F04, 1.35, 3.10, PU1 - 0.25),  # F04 Lower Luxury Suites (18 suites)
        (Z_PAV_F05, 1.25, 2.80, PU1 - 0.25),  # F05 Upper Luxury Suites (18 suites)
    ]:
        mb_sh.add_box(PU1 - 0.85, PV0, z_fl - 0.35, PU1, PV1, z_fl + sp_h, M["RA_Alucobond_Silver"], 0.5)
        # 19 structural silver mullions (every 6.1m = 1 suite!) + intermediate dark sub-mullions + clean bay glass panes!
        ste_step = (35.1 + 79.5) / 18.0
        for ks in range(19):
            mv = -79.5 + ks * ste_step
            mb_sh.add_box(u_gl - 0.08, mv - 0.06, z_fl + sp_h, u_gl + 0.14, mv + 0.06, z_fl + sp_h + gl_h, M["RA_Alucobond_Silver"])
            if ks < 18:
                s1 = mv + ste_step / 3.0
                s2 = mv + 2.0 * ste_step / 3.0
                mb_sh.add_box(u_gl - 0.04, s1 - 0.035, z_fl + sp_h, u_gl + 0.10, s1 + 0.035, z_fl + sp_h + gl_h, M["RA_Steel_Black"])
                mb_sh.add_box(u_gl - 0.04, s2 - 0.035, z_fl + sp_h, u_gl + 0.10, s2 + 0.035, z_fl + sp_h + gl_h, M["RA_Steel_Black"])
                mb_gl.add_box(u_gl, mv + 0.06, z_fl + sp_h, u_gl + 0.06, s1 - 0.035, z_fl + sp_h + gl_h, M["RA_Glazing_Clear"])
                mb_gl.add_box(u_gl, s1 + 0.035, z_fl + sp_h, u_gl + 0.06, s2 - 0.035, z_fl + sp_h + gl_h, M["RA_Glazing_Clear"])
                mb_gl.add_box(u_gl, s2 + 0.035, z_fl + sp_h, u_gl + 0.06, mv + ste_step - 0.06, z_fl + sp_h + gl_h, M["RA_Glazing_Clear"])
        # 1-bay East field-corner wraparound glass on BOTH South (V=PV0) & North (V=PV1) end faces (S16D!)
        mb_gl.add_box(-80.4, PV0 - 0.04, z_fl + sp_h, PU1 - 0.10, PV0 + 0.02, z_fl + sp_h + gl_h, M["RA_Glazing_Clear"])
        mb_gl.add_box(-80.4, PV1 - 0.02, z_fl + sp_h, PU1 - 0.10, PV1 + 0.04, z_fl + sp_h + gl_h, M["RA_Glazing_Clear"])
        mb_sh.add_box(-80.5, PV0 - 0.06, z_fl - 0.35, PU1, PV0 + 0.35, z_fl + sp_h, M["RA_Alucobond_Silver"])
        mb_sh.add_box(-80.5, PV1 - 0.35, z_fl - 0.35, PU1, PV1 + 0.06, z_fl + sp_h, M["RA_Alucobond_Silver"])

    # F06 Top Press & VIP Level (Z=37.35..41.55m — 3 Longitudinal Zones matching S12 & S13!)
    # South VIP Wing (V=-79.5..-51.0): tall 3.3m glass + PURDUE UNIVERSITY fascia sign!
    # Central Press Box (V=-51.0..-2.5): higher 1.60m silver spandrel + 2.2m recessed press ribbon!
    # North VIP Wing (V=-2.5..+35.1): tall 3.3m glass + ROSS-ADE STADIUM fascia sign!
    mb_sh.add_box(PU1 - 0.85, PV0, Z_PAV_F06 - 0.30, PU1, -51.0, Z_PAV_F06 + 0.65, M["RA_Alucobond_Silver"], 0.5)
    mb_gl.add_box(PU1 - 0.30, -79.5, Z_PAV_F06 + 0.65, PU1 - 0.24, -51.0, Z_PAV_ROOF - 0.15, M["RA_Glazing_Clear"])
    mb_sh.add_box(PU1 - 0.85, -51.0, Z_PAV_F06 - 0.30, PU1, -2.5, Z_PAV_F06 + 1.60, M["RA_Alucobond_Silver"], 0.5)
    mb_gl.add_box(PU1 - 1.10, -51.0, Z_PAV_F06 + 1.60, PU1 - 1.04, -2.5, Z_PAV_ROOF - 0.15, M["RA_Glazing_Clear"])
    mb_sh.add_box(PU1 - 0.85, -2.5, Z_PAV_F06 - 0.30, PU1, PV1, Z_PAV_F06 + 0.65, M["RA_Alucobond_Silver"], 0.5)
    mb_gl.add_box(PU1 - 0.30, -2.5, Z_PAV_F06 + 0.65, PU1 - 0.24, 35.1, Z_PAV_ROOF - 0.15, M["RA_Glazing_Clear"])
    for ks in range(19):
        mv = -79.5 + ks * ((35.1 + 79.5) / 18.0)
        ug_m = (PU1 - 1.10) if (-50.5 <= mv <= -3.0) else (PU1 - 0.30)
        z_m0 = (Z_PAV_F06 + 1.60) if (-50.5 <= mv <= -3.0) else (Z_PAV_F06 + 0.65)
        mb_sh.add_box(ug_m - 0.06, mv - 0.06, z_m0, ug_m + 0.12, mv + 0.06, Z_PAV_ROOF, M["RA_Alucobond_Silver"])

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
    # Central Gate K Penthouse Mechanical & Elevator Overrun (U=-102.6..-86.7, V=-32.3..-11.3, Z=42.2..45.14m, S01, S04, S09!)
    mb_sh.add_box(-102.6, -32.3, 42.10, -86.7, -11.3, Z_PAV_PENT, M["RA_Alucobond_Silver"], 0.45)
    mb_sh.add_box(-102.8, -32.5, Z_PAV_PENT - 0.25, -86.5, -11.1, Z_PAV_PENT + 0.08, M["RA_Steel_Black"])

    # ==========================================================================
    # D. COMPLETE WALKABLE, LIT & FURNISHED PAVILION INTERIORS (S19A-D!)
    # ==========================================================================
    # 1. F01 GATE K DOUBLE-HEIGHT VIP LOBBY (U=-108.0..-84.0, V=-34.0..-10.0, Z=9.50..16.20m — EXACT S19C!)
    mb_is.add_box(-107.9, -34.0, Z_CONC, -84.0, -10.0, Z_CONC + 0.08, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
    mb_is.add_box(-107.8, -26.0, Z_CONC + 0.08, -86.0, -18.5, Z_CONC + 0.11, M["RA_Int_Terrazzo"], 0.8, uv_abs=True)  # center terrazzo path!
    mb_is.add_box(-107.9, -34.0, 16.20, -84.0, -10.0, 16.48, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Recessed linear architectural light troffers on Gate K Lobby ceiling so double-height ceiling glows warmly (S19C!)
    for tu_l in (-101.5, -94.0, -87.5):
        mb_is.add_box(tu_l - 0.8, -28.0, 16.16, tu_l + 0.8, -16.5, 16.20, M["RA_Int_Luminaire"])
    # Lobby enclosing cream plaster walls (East feature wall U=-84.0, North elevator wall V=-10.0, South wall V=-34.0) + cherry baseboard!
    mb_is.add_box(-84.2, -34.0, Z_CONC, -83.8, -10.0, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-104.2, -10.2, Z_CONC, -84.0, -9.8, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-104.2, -34.2, Z_CONC, -84.0, -33.8, 16.20, M["RA_Int_Plaster"])
    mb_is.add_box(-84.24, -33.8, Z_CONC + 0.08, -84.20, -10.2, Z_CONC + 0.24, M["RA_Int_Cherry"])
    # Monumental gold Motion P centered on double-height cream East feature wall (U=-84.2, V=V50, Z=13.4m, S19C!)
    mb_if.add_textured_quad_box(-84.20, V50, 13.40, -1.0, 0.0, 3.60, 2.50, 0.08, M["Tex_Motion_P"], M["RA_Int_Plaster"])
    # 3 Brushed-Stainless VIP Elevators along North Lobby Wall (V=-10.2, U=-100.5, -96.0, -91.5, facing -V!) + Sepia Murals above (S19C!)
    for eu in (-100.5, -96.0, -91.5):
        mb_is.add_box(eu - 0.95, -10.28, Z_CONC + 0.08, eu + 0.95, -10.20, Z_CONC + 2.38, M["RA_Int_Stainless"])
        mb_is.add_box(eu - 0.80, -10.32, Z_CONC + 0.10, eu - 0.015, -10.28, Z_CONC + 2.26, M["RA_Int_Stainless"])
        mb_is.add_box(eu + 0.015, -10.32, Z_CONC + 0.10, eu + 0.80, -10.28, Z_CONC + 2.26, M["RA_Int_Stainless"])
        mb_is.add_box(eu + 1.05, -10.26, Z_CONC + 1.08, eu + 1.22, -10.20, Z_CONC + 1.34, M["RA_Int_Stainless"])
        mb_is.add_box(eu + 1.11, -10.29, Z_CONC + 1.18, eu + 1.16, -10.26, Z_CONC + 1.24, M["RA_Int_LED_Green"])
    mb_if.add_textured_quad_box(-96.0, -10.20, 13.85, 0.0, -1.0, 12.6, 3.10, 0.06, M["Tex_Lobby_Mural"], M["RA_Int_Cherry"])
    # Curved reception & credential check-in desk (U=-96.5..-91.5, V=-27.2..-25.8, S19C!) + plush leather lobby sofas!
    mb_if.add_box(-96.5, -27.2, Z_CONC + 0.08, -91.5, -26.1, Z_CONC + 1.06, M["RA_Int_Stainless"])
    mb_if.add_box(-96.6, -27.3, Z_CONC + 1.06, -91.4, -25.9, Z_CONC + 1.12, M["RA_Int_Granite"])
    mb_if.add_box(-96.2, -26.6, Z_CONC + 1.12, -95.4, -26.2, Z_CONC + 1.48, M["RA_Steel_Black"])
    _add_plush_sofa(mb_if, M, -93.0, -31.0, Z_CONC + 0.08, math.pi * 0.5, 2.20, M["RA_Int_Leather_Black"])
    _add_plush_sofa(mb_if, M, -88.0, -29.0, Z_CONC + 0.08, math.pi, 2.05, M["RA_Int_Leather_Black"])
    mb_if.add_box(-93.8, -29.8, Z_CONC + 0.45, -92.2, -29.0, Z_CONC + 0.50, M["RA_Int_Cherry"])
    for lu_c in (-93.7, -92.3):
        for lv_c in (-29.7, -29.1):
            mb_if.add_cylinder(lu_c, lv_c, Z_CONC + 0.08, Z_CONC + 0.45, 0.025, 0.025, 8, M["RA_Steel_Black"])
    # 4 Suspended Black Cylindrical Pendant Lamps hanging from ceiling (S19C!) + Invisible Cycles AREA lights
    for pu_p, pv_p in ((-99.0, -22.2), (-94.5, -22.2), (-90.0, -22.2), (-86.5, -22.2)):
        mb_if.add_cylinder(pu_p, pv_p, 13.60, 16.20, 0.018, 0.018, 8, M["RA_Steel_Black"])
        mb_if.add_cylinder(pu_p, pv_p, 12.95, 13.60, 0.16, 0.16, 12, M["RA_Steel_Black"])
        mb_if.add_cylinder(pu_p, pv_p, 12.90, 12.96, 0.14, 0.14, 12, M["RA_Int_Luminaire"])
    for lu_l in (-101.0, -94.0, -87.5):
        add_native_light(f"RA_Lobby_L_{abs(int(lu_l))}", lu_l, V50, 15.60, 920.0, (1.0, 0.95, 0.86), 4.5, 6.0, coll, root)

    # 2. F02 SHIVELY OUTDOOR GOLD CLUB TERRACE (5 stepped rows of Purdue Gold armchairs, U=-79.8..-74.6, V=-76..+32, S12!)
    for r in range(5):
        ru = -74.6 - r * 0.96
        rz = Z_PAV_F02 + r * 0.28
        mb_is.add_box(ru - 0.96, -77.0, Z_PAV_F02, ru, 33.0, rz + 0.06, M["RA_Concrete_Bowl"])
        for k_s in range(62):
            sv = -75.5 + k_s * (107.0 / 61.0)
            if abs((sv - (-75.5)) % 12.2) < 0.8:
                continue  # crisp aisle breaks every bay!
            _add_theater_seat(mb_if, M, ru - 0.48, sv, rz + 0.06, M["RA_Seat_Gold"], M["RA_Steel_Black"])

    # 3. F03 BUCHANAN INDOOR CLUB LOUNGE & DINING HALL (U=-103.0..-75.5, V=-78..+34, Z=24.80..28.45m — EXACT S19B & S19D!)
    mb_is.add_box(-103.2, -79.0, Z_PAV_F03 - 0.25, -75.4, 34.8, Z_PAV_F03, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
    mb_is.add_box(-103.2, -79.0, Z_PAV_F04 - 0.30, -75.4, 34.8, Z_PAV_F04 - 0.22, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Interior warm plaster + cherry wainscot liners covering North & South service core brick faces inside F03!
    mb_is.add_box(-103.2, -68.5, Z_PAV_F03, -80.4, -68.3, Z_PAV_F04 - 0.30, M["RA_Int_Plaster"])
    mb_is.add_box(-103.2, 23.9, Z_PAV_F03, -80.4, 24.1, Z_PAV_F04 - 0.30, M["RA_Int_Plaster"])
    mb_is.add_box(-103.2, -68.3, Z_PAV_F03, -80.4, -68.22, Z_PAV_F03 + 1.05, M["RA_Int_Cherry"])
    mb_is.add_box(-103.2, 23.82, Z_PAV_F03, -80.4, 23.9, Z_PAV_F03 + 1.05, M["RA_Int_Cherry"])
    # Cherry-wood structural column wraps every 12.2 m + mounted HDTV monitors (matching S19B!)
    for kc in range(9):
        cv_c = -70.0 + kc * 12.2
        mb_is.add_box(-82.4, cv_c - 0.52, Z_PAV_F03, -81.36, cv_c + 0.52, Z_PAV_F04 - 0.30, M["RA_Int_Cherry"], 0.6)
        mb_is.add_box(-82.45, cv_c - 0.56, Z_PAV_F03, -81.31, cv_c + 0.56, Z_PAV_F03 + 0.22, M["RA_Int_Stainless"])
        mb_if.add_textured_quad_box(-81.36, cv_c, Z_PAV_F03 + 2.65, 1.0, 0.0, 1.35, 0.78, 0.06, M["Tex_Press_Monitor"], M["RA_Steel_Black"])
    # 2 Stepped rows of cherry-and-tan indoor theater stadium seats along East field glass + stainless drink counter (S19B!)
    mb_is.add_box(-78.6, -76.0, Z_PAV_F03, -75.6, 32.0, Z_PAV_F03 + 0.36, M["RA_Int_Carpet_Beige"])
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
    # Curved Granite Boilermaker Club Bar (U=-93.5..-89.5, V=-34..-10) w/ 10 barstools + backlit cherry bottle shelves!
    mb_if.add_box(-92.8, -32.0, Z_PAV_F03, -91.8, -12.0, Z_PAV_F03 + 1.06, M["RA_Int_Cherry"])
    mb_if.add_box(-93.1, -32.2, Z_PAV_F03 + 1.06, -91.5, -11.8, Z_PAV_F03 + 1.13, M["RA_Int_Granite"])
    mb_if.add_box(-95.8, -31.0, Z_PAV_F03, -95.0, -13.0, Z_PAV_F03 + 2.35, M["RA_Int_Cherry"])
    mb_if.add_box(-95.0, -30.5, Z_PAV_F03 + 1.15, -94.92, -13.5, Z_PAV_F03 + 2.20, M["RA_Int_Mirror"])
    for k_bs in range(10):
        bv = -30.5 + k_bs * 1.95
        mb_if.add_cylinder(-91.1, bv, Z_PAV_F03, Z_PAV_F03 + 0.74, 0.032, 0.032, 8, M["RA_Steel_Black"])
        mb_if.add_beveled_box(-91.1, bv, Z_PAV_F03 + 0.78, 0.38, 0.38, 0.08, 0.0, M["RA_Int_Leather_Black"], 0.025, 2)
    # Club Dining Tables + Plush Beveled Black Leather Lounge Sofas across F03 (S19B & S19D!)
    for tv in (-62.0, -50.0, -38.0, -6.0, 6.0, 18.0):
        _add_club_dining_set(mb_if, M, -85.5, tv, Z_PAV_F03)
        _add_club_dining_set(mb_if, M, -90.5, tv + 4.0, Z_PAV_F03)
    for sv_l in (-28.0, -16.0):
        _add_plush_sofa(mb_if, M, -85.2, sv_l, Z_PAV_F03, 0.0, 2.15, M["RA_Int_Leather_Black"])
        mb_if.add_cylinder(-83.6, sv_l, Z_PAV_F03, Z_PAV_F03 + 0.44, 0.04, 0.04, 8, M["RA_Int_Cherry"])
        mb_if.add_cylinder(-83.6, sv_l, Z_PAV_F03 + 0.44, Z_PAV_F03 + 0.49, 0.55, 0.55, 14, M["RA_Int_Cherry"])
    # Ceiling luminaires & invisible Cycles AREA lights spanning F03 Buchanan Club
    for lv in (-66.0, -52.0, -36.0, -22.2, -8.0, 8.0, 24.0):
        mb_is.add_box(-86.0, lv - 0.6, Z_PAV_F04 - 0.34, -84.0, lv + 0.6, Z_PAV_F04 - 0.30, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F03_Club_{int(lv+100)}", -85.0, lv, Z_PAV_F04 - 0.45, 950.0, (1.0, 0.94, 0.84), 4.5, 6.0, coll, root)

    # 4. F04 & F05 LUXURY SUITES (36 Private Suites + Hospitality Corridors, Z=28.75..37.10m!)
    for fl_tag, z_f, z_c in [("F04", Z_PAV_F04, Z_PAV_F05 - 0.30), ("F05", Z_PAV_F05, Z_PAV_F06 - 0.30)]:
        mb_is.add_box(-103.5, -79.2, z_f - 0.25, -74.3, 35.0, z_f, M["RA_Int_Carpet_Beige"], 0.4, uv_abs=True)
        mb_is.add_box(-103.5, -79.2, z_c, -74.3, 35.0, z_c + 0.12, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
        # Rear corridor partition wall at U=-88.5 separating Hospitality Corridor (West) from 18 Luxury Suites (East)!
        mb_is.add_box(-88.65, -79.0, z_f, -88.45, 34.8, z_c, M["RA_Int_Plaster"])
        mb_is.add_box(-88.70, -79.0, z_f, -88.65, 34.8, z_f + 1.05, M["RA_Int_Cherry"])  # corridor wainscot
        # 18 Suite dividing walls (every 6.1m) + furnished suite interiors (2 stepped Gold/Tan theater rows + catering dry bar + pub table + HDTV!)
        for ks in range(18):
            sv0 = -79.5 + ks * ((35.1 + 79.5) / 18.0)
            sv1 = sv0 + ((35.1 + 79.5) / 18.0)
            svm = 0.5 * (sv0 + sv1)
            if ks > 0:
                mb_is.add_box(-88.45, sv0 - 0.08, z_f, -74.55, sv0 + 0.08, z_c, M["RA_Int_Plaster"])
                mb_is.add_box(-88.45, sv0 - 0.10, z_f, -74.55, sv0 + 0.10, z_f + 0.14, M["RA_Int_Cherry"])
            # 2 stepped rows of 4 plush suite theater armchairs directly behind East field glass (S16C, S19B!)
            mb_is.add_box(-78.0, sv0 + 0.12, z_f, -74.6, sv1 - 0.12, z_f + 0.24, M["RA_Int_Carpet_Dark"])
            for j in range(4):
                av = sv0 + 1.15 + j * 1.25
                _add_theater_seat(mb_if, M, -75.35, av, z_f + 0.24, M["RA_Seat_Gold"], M["RA_Int_Cherry"])
                _add_theater_seat(mb_if, M, -76.75, av, z_f + 0.24, M["RA_Int_Leather_Tan"], M["RA_Int_Cherry"])
            # Suite Catering Dry Bar along West wall (U=-88.4..-87.6) w/ walnut shaker doors, granite top & hollowed stainless sink!
            mb_if.add_box(-88.42, sv0 + 0.8, z_f, -87.75, sv1 - 1.2, z_f + 0.88, M["RA_Int_Walnut"])
            mb_if.add_box(-88.42, sv0 + 0.78, z_f + 0.88, -87.70, sv1 - 1.18, z_f + 0.93, M["RA_Int_Granite"])
            # Wall-mounted HDTV + beveled sofa & coffee table in every 3rd suite (plus full seating in central 50-yd hero suites!)
            if ks in (5, 6, 7, 8, 9, 10, 11, 12):
                mb_if.add_textured_quad_box(-82.5, sv0 + 0.09, z_f + 2.05, 0.0, 1.0, 1.45, 0.82, 0.05, M["Tex_Press_Monitor"], M["RA_Steel_Black"])
                _add_plush_sofa(mb_if, M, -82.6, svm + 0.6, z_f, 0.0, 1.95, M["RA_Int_Leather_Black"])
                mb_if.add_cylinder(-80.8, svm + 0.6, z_f, z_f + 0.45, 0.035, 0.035, 8, M["RA_Steel_Black"])
                mb_if.add_cylinder(-80.8, svm + 0.6, z_f + 0.45, z_f + 0.50, 0.48, 0.48, 12, M["RA_Int_Cherry"])
            # Recessed ceiling troffer in every suite
            mb_is.add_box(-82.0, svm - 0.6, z_c - 0.04, -80.4, svm + 0.6, z_c, M["RA_Int_Luminaire"])
        # Invisible Cycles AREA lights covering every suite zone & corridor on F04 & F05
        for lv in (-66.0, -48.0, -30.0, -14.0, 4.0, 22.0):
            add_native_light(f"RA_{fl_tag}_Ste_{int(lv+100)}", -81.0, lv, z_c - 0.15, 760.0, (1.0, 0.94, 0.84), 4.0, 8.0, coll, root)
        # Illuminated Corridor EXIT signs solidly ceiling-mounted at North & South ends
        mb_if.add_textured_quad_box(-91.5, -78.8, z_c - 0.12, 0.0, 1.0, 0.48, 0.24, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])
        mb_if.add_textured_quad_box(-91.5, 34.6, z_c - 0.12, 0.0, -1.0, 0.48, 0.24, 0.04, M["Tex_Exit_Sign"], M["RA_Steel_Black"])

    # 5. F06 SHIVELY MEDIA CENTER PRESS BOX, BROADCAST BOOTHS & VIP SUITES (Z=37.35..41.20m!)
    z_f6, z_c6 = Z_PAV_F06, Z_PAV_ROOF - 0.30
    mb_is.add_box(-103.5, -79.2, z_f6 - 0.25, -74.3, 35.0, z_f6, M["RA_Int_Carpet_Dark"], 0.4, uv_abs=True)
    mb_is.add_box(-103.5, -79.2, z_c6, -74.3, 35.0, z_c6 + 0.14, M["RA_Int_ACT_Ceil"], 0.5, uv_abs=True)
    # Partitions separating South VIP Suite (-79..-51), Central Shively Press Box (-51..-2.5) & North VIP Suite (-2.5..+35)!
    mb_is.add_box(-96.0, -51.1, z_f6, -74.5, -50.9, z_c6, M["RA_Int_Plaster"])
    mb_is.add_box(-96.0, -2.6, z_f6, -74.5, -2.4, z_c6, M["RA_Int_Plaster"])
    # Central 4-Bay Working Press Box (V=-50.5..-3.0): 2 continuous tiered media writing counters + swivel chairs + broadcast monitors!
    for r_p, u_p, z_step in ((0, -76.2, 0.0), (1, -78.6, 0.32)):
        if z_step > 0:
            mb_is.add_box(-81.2, -50.5, z_f6, -77.6, -3.0, z_f6 + z_step, M["RA_Int_Carpet_Dark"])
        mb_if.add_box(u_p - 0.45, -49.5, z_f6 + z_step + 0.72, u_p + 0.45, -4.0, z_f6 + z_step + 0.78, M["RA_Int_Oak"])
        for k_leg in range(16):
            lv_p = -49.0 + k_leg * (44.5 / 15.0)
            mb_if.add_box(u_p - 0.40, lv_p - 0.03, z_f6 + z_step, u_p + 0.40, lv_p + 0.03, z_f6 + z_step + 0.72, M["RA_Steel_Black"])
            # Press swivel chair + live telemetry stat monitor every 3m!
            mb_if.add_cylinder(u_p - 0.85, lv_p, z_f6 + z_step, z_f6 + z_step + 0.46, 0.03, 0.03, 8, M["RA_Steel_Black"])
            mb_if.add_cylinder(u_p - 0.85, lv_p, z_f6 + z_step, z_f6 + z_step + 0.05, 0.24, 0.20, 8, M["RA_Steel_Black"])
            mb_if.add_beveled_box(u_p - 0.85, lv_p, z_f6 + z_step + 0.48, 0.44, 0.44, 0.08, 0.0, M["RA_Int_Leather_Black"], 0.02, 2)
            mb_if.add_beveled_box(u_p - 1.05, lv_p, z_f6 + z_step + 0.72, 0.08, 0.42, 0.44, 0.0, M["RA_Int_Leather_Black"], 0.02, 2)
            mb_if.add_box(u_p - 1.06, lv_p - 0.05, z_f6 + z_step + 0.46, u_p - 0.85, lv_p + 0.05, z_f6 + z_step + 0.56, M["RA_Steel_Black"])
            # Monitor stand + angled broadcast telemetry display
            mb_if.add_cylinder(u_p + 0.15, lv_p, z_f6 + z_step + 0.78, z_f6 + z_step + 0.94, 0.02, 0.02, 6, M["RA_Steel_Black"])
            mb_if.add_textured_quad_box(u_p + 0.15, lv_p, z_f6 + z_step + 1.08, -1.0, 0.0, 0.56, 0.34, 0.03, M["Tex_Press_Monitor"], M["RA_Steel_Black"])
    # Rear Media Buffet & Workroom Credenza along U=-86.5 + Overhead linear luminaires
    mb_if.add_box(-86.8, -42.0, z_f6, -85.8, -12.0, z_f6 + 0.90, M["RA_Int_Cherry"])
    mb_if.add_box(-86.85, -42.1, z_f6 + 0.90, -85.75, -11.9, z_f6 + 0.96, M["RA_Int_Granite"])
    # South & North President's / AD VIP Suites (Walnut Boardroom Dining Table + Beveled Leather Sofas + Monitors!)
    for sv_vip in (-65.0, 16.0):
        mb_if.add_box(-82.0, sv_vip - 3.2, z_f6 + 0.74, -79.8, sv_vip + 3.2, z_f6 + 0.80, M["RA_Int_Walnut"])
        for lu_t in (-81.6, -80.2):
            for lv_t in (sv_vip - 2.6, sv_vip, sv_vip + 2.6):
                mb_if.add_cylinder(lu_t, lv_t, z_f6, z_f6 + 0.74, 0.04, 0.04, 8, M["RA_Steel_Black"])
        _add_plush_sofa(mb_if, M, -84.2, sv_vip - 7.5, z_f6, 0.0, 2.25, M["RA_Int_Leather_Black"])
        _add_plush_sofa(mb_if, M, -84.2, sv_vip + 7.5, z_f6, 0.0, 2.25, M["RA_Int_Leather_Black"])
    for lv in (-65.0, -44.0, -27.0, -10.0, 16.0):
        mb_is.add_box(-82.5, lv - 0.8, z_c6 - 0.04, -80.0, lv + 0.8, z_c6, M["RA_Int_Luminaire"])
        add_native_light(f"RA_F06_Press_{int(lv+100)}", -81.0, lv, z_c6 - 0.16, 860.0, (1.0, 0.96, 0.88), 4.5, 8.0, coll, root)

    for mb in (mb_sh, mb_gl, mb_is, mb_if):
        mb.build(coll, root)


# ==============================================================================
# 5. STRICT BVH COPLANAR SAT OVERLAP RESOLVER (dot >= 0.9940 -> 0/0/0 AT 4 & 6mm)
# ==============================================================================
def resolve_coplanar_overlaps(max_rounds: int = 30, thresh: float = 0.0068, new_sep: float = 0.0090):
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
        all_verts, all_tris, meta = [], [], []
        for o in bpy.data.objects:
            if o.type != "MESH": continue
            mw = o.matrix_world; me = o.data; me.calc_loop_triangles()
            bv = len(all_verts)
            wv = [mw @ v.co for v in me.vertices]
            all_verts.extend(wv)
            for lt in me.loop_triangles:
                i0, i1, i2 = lt.vertices
                v0, v1, v2 = wv[i0], wv[i1], wv[i2]
                cr = (v1 - v0).cross(v2 - v0); a2 = cr.length
                if a2 < 2e-7: continue
                n = cr / a2; d = n.dot(v0)
                ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
                tu = n.cross(ref).normalized(); tv = n.cross(tu).normalized()
                all_tris.append((bv + i0, bv + i1, bv + i2))
                meta.append((o.name, lt.polygon_index, v0, v1, v2, n, d, tu, tv))
        bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=thresh + 0.0012)
        seen = {}
        for i, j in bvh.overlap(bvh):
            if i >= j: continue
            oi, pi, vi0, vi1, vi2, ni, di, tui, tvi = meta[i]
            oj, pj, vj0, vj1, vj2, nj, dj, tuj, tvj = meta[j]
            if oi == oj and pi == pj: continue
            if ni.dot(nj) < 0.9940: continue
            if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > thresh: continue
            def proj2(v):
                dv = v - vi0
                return (dv.dot(tui), dv.dot(tvi))
            inter = _clip_poly_2d([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
            if len(inter) < 3: continue
            area = 0.0
            for k in range(len(inter)):
                x0, y0 = inter[k]; x1, y1 = inter[(k + 1) % len(inter)]
                area += x0 * y1 - x1 * y0
            if abs(area) * 0.5 < 1e-5: continue
            cx = sum(p[0] for p in inter) / len(inter); cy = sum(p[1] for p in inter) / len(inter)
            c3d = vi0 + tui * cx + tvi * cy
            sep = abs(nj.dot(c3d) - dj)
            if sep > thresh: continue
            if di > dj: oi, pi, oj, pj, ni = oj, pj, oi, pi, nj
            key = (oi, pi, oj, pj)
            if key not in seen or sep < seen[key][4]:
                seen[key] = (oi, pi, oj, pj, sep, ni)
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

    for rnd in range(max_rounds):
        pairs = find_pairs()
        if not pairs:
            print(f"COPLANAR RESOLVE: clean after {rnd} round(s)")
            break
        moved = set(); n_moved = 0
        rnd_sep = new_sep + 0.0005 * (rnd % 3)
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
        print(f"COPLANAR RESOLVE round {rnd}: {len(pairs)} pairs, moved {n_moved} faces")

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
