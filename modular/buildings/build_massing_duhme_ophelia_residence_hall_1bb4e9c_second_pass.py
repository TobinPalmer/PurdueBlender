"""Second-Pass High-Fidelity Builder for Rank 133: Duhme (Ophelia) Residence Hall (DUHM).

Target asset: modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend
Manifest contract:
  - Scene:      Building_massing_duhme_ophelia_residence_hall_1bb4e9c
  - Collection: Asset_massing_duhme_ophelia_residence_hall_1bb4e9c
  - Root:       AssetRoot_massing_duhme_ophelia_residence_hall_1bb4e9c at (0, 0, 0)
  - Placement:  Identity campus world space (meters), exact 52-vertex Purdue GIS OBJECTID 229
                V-plan footprint + exact Indiana 2018 5-ft 3DEP LiDAR heights (11.05 m eave,
                17.00 m main V-wing & South gable ridges, 16.28 m stepped wing-end ridges,
                15.40 m North courtyard bay, 17.35 / 17.81 / 18.20 m Tudor brick chimneys).
  - Portability: 100% procedural PBR + 10 self-contained packed RGBA textures, 0 external libs/fonts.
  - Hygiene:    0 diff-mat / 0 same-mat exact 2D-clipped SAT overlaps @ <= 6.2 mm,
                0 blocked exterior glazing panes, thin-sheet non-TIR glazing,
                100% invisible native Cycles AREA interior lights across all 5 walkable levels (B1-F4).
"""
import hashlib
import json
import math
import os

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Exact Manifest Contract & GIS / LiDAR Constants
# ---------------------------------------------------------------------------
BUILDING_ID = "massing_duhme_ophelia_residence_hall_1bb4e9c"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
TEX_DIR = os.path.join("audit", BUILDING_ID, "second_pass", "textures")

# Exact GIS OBJECTID 229 symmetry frame (0.2916 deg CCW around center (-595.0535, -205.7563))
OX = -595.0535
OY = -205.7563
ROT = math.radians(0.2916)
COS_R = math.cos(ROT)
SIN_R = math.sin(ROT)
INV_SQRT2 = 1.0 / math.sqrt(2.0)

# Exact 5-level vertical stack calibrated to 2018 3DEP LiDAR & purdue_duhme_sq.jpg / sv_01 / sv_07
Z_B1 = -1.35
Z_CB1 = 1.15
Z_F1 = 1.38
Z_CF1 = 4.46
Z_F2 = 4.66
Z_CF2 = 7.62
Z_F3 = 7.82
Z_CF3 = 10.78
Z_F4 = 10.98
Z_CF4 = 13.30

Z_WATER_B = 1.24
Z_WATER_T = 1.40
Z_EAVE = 11.05
Z_RIDGE = 17.00
Z_END_RIDGE = 16.28
Z_N_BAY_RIDGE = 15.40
ROOF_SLOPE = (Z_RIDGE - Z_EAVE) / 6.50  # 0.91538 (~42.47 deg authentic English Tudor pitch)

T_EXT = 0.34  # Two-leaf cavity wall: brick [0..-0.20], glass [-0.17], plaster [-0.22..-0.34]

# Key GIS plan metrics in CORE(u,v) and Wing(s,t) frames:
U_CORE_HALF = 6.50       # South Hero Gable width = 13.00 m (v = -13.322)
V_SOUTH_HERO = -13.322
V_SOUTH_FLANK = -13.005
U_FLANK_OUT = 8.27
V_NORTH_CORE = 0.000
U_NORTH_HALF = 2.883

# Wing frame metrics (identical mirror for NW and NE wings):
# s runs outward along the diagonal wing from 2.04 to 33.36 m
# t runs from inner courtyard wall (t = 2.04) to outer facade wall (t = 15.04), centerline t_mid = 8.54
T_IN = 2.04
T_OUT = 15.04
T_MID = 8.54
S_START = 2.04
S_END_STEP = 29.05
S_END = 33.36
T_END_IN = 2.89
T_END_OUT = 14.34


# ---------------------------------------------------------------------------
# Coordinate Frame Transforms (CORE, NW, NE -> Identity Campus World XY)
# ---------------------------------------------------------------------------
def uv_to_world(u: float, v: float):
    return (OX + u * COS_R - v * SIN_R, OY + u * SIN_R + v * COS_R)


def frame_to_uv(frame: str, x: float, y: float):
    """Map frame-local (x, y) into CORE (u, v).
    - 'CORE': x=u (East), y=v (North)
    - 'NW':   x=s (NW outward), y=t (SW outward from courtyard) -> u=(-s-t)/sqrt2, v=(s-t)/sqrt2
    - 'NE':   x=s (NE outward), y=t (SE outward from courtyard) -> u=(s+t)/sqrt2,  v=(s-t)/sqrt2
    """
    if frame == "CORE":
        return (x, y)
    if frame == "NW":
        return ((-x - y) * INV_SQRT2, (x - y) * INV_SQRT2)
    if frame == "NE":
        return ((x + y) * INV_SQRT2, (x - y) * INV_SQRT2)
    raise ValueError(f"Unknown frame: {frame}")


def frame_to_world(frame: str, x: float, y: float, z: float):
    u, v = frame_to_uv(frame, x, y)
    wx, wy = uv_to_world(u, v)
    return (wx, wy, z)


# ---------------------------------------------------------------------------
# Fast Pure-BMesh UVBuilder (Zero bmesh.ops loops -> < 5s full build!)
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.mat_list = []
        self.mat_idx = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def add_quad_w(self, p0, p1, p2, p3, mat_name: str, uvs=None):
        """Delegate cleanly to add_poly_w so EVERY quad (incl. NE wing & sloped roofs!) gets world-horizontal UVs."""
        self.add_poly_w([p0, p1, p2, p3], mat_name, uvs=uvs)

    def add_poly_w(self, pts_w, mat_name: str, uvs=None):
        if len(pts_w) < 3:
            return
        mi = self._midx(mat_name)
        verts = [self.bm.verts.new(p) for p in pts_w]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = mi
        f.normal_update()
        if uvs is None:
            origin_w = Vector((OX, OY, 0.0))
            n = f.normal
            if n.length < 1e-6:
                n = Vector((0.0, 0.0, 1.0))
            if abs(n.z) < 0.88:
                # Building-centered world-horizontal U & slope/vertical V -> crisp bricks & slate on ALL angles (0, +-45, +-90, +-135, 180)!
                ex = Vector((-n.y, n.x, 0.0))
                if ex.length < 1e-6:
                    ex = Vector((1.0, 0.0, 0.0))
                else:
                    ex.normalize()
                ey = n.cross(ex).normalized()
                if ey.z < 0.0:
                    ex = -ex
                    ey = -ey
                uvs = [((Vector(p) - origin_w).dot(ex), (Vector(p) - origin_w).dot(ey)) for p in pts_w]
            else:
                v0 = Vector(pts_w[0])
                v1 = Vector(pts_w[1])
                ex = (v1 - v0)
                ex = ex.normalized() if ex.length >= 1e-6 else Vector((1.0, 0.0, 0.0))
                ey = n.cross(ex).normalized()
                uvs = [((Vector(p) - v0).dot(ex), (Vector(p) - v0).dot(ey)) for p in pts_w]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def add_box(self, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                mat_name: str, face_mask=(True, True, True, True, True, True)):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        # Note: NW frame is left-handed in (s, t) because det([(-1,-1),(1,-1)]/sqrt2) = +1! Let's check orientation:
        # CORE: det = +1; NW: e_s=(-1,+1)/s2, e_t=(-1,-1)/s2 -> e_s x e_t = (-1)*(-1) - (1)*(-1) = +2/2 = +1 (RIGHT-HANDED!)
        # NE:   e_s=(+1,+1)/s2, e_t=(+1,-1)/s2 -> e_s x e_t = (+1)*(-1) - (1)*(+1) = -2/2 = -1 (LEFT-HANDED!)
        # Handle handedness cleanly so ALL box normals point strictly OUTWARD!
        flip = (frame == "NE")
        c000 = frame_to_world(frame, x0, y0, z0)
        c100 = frame_to_world(frame, x1, y0, z0)
        c110 = frame_to_world(frame, x1, y1, z0)
        c010 = frame_to_world(frame, x0, y1, z0)
        c001 = frame_to_world(frame, x0, y0, z1)
        c101 = frame_to_world(frame, x1, y0, z1)
        c111 = frame_to_world(frame, x1, y1, z1)
        c011 = frame_to_world(frame, x0, y1, z1)
        faces = [
            (c000, c010, c110, c100),  # bottom (-Z)
            (c001, c101, c111, c011),  # top (+Z)
            (c000, c100, c101, c001),  # -Y
            (c110, c010, c011, c111),  # +Y
            (c010, c000, c001, c011),  # -X
            (c100, c110, c111, c101),  # +X
        ]
        for q, emit in zip(faces, face_mask):
            if not emit:
                continue
            if flip:
                self.add_quad_w(q[0], q[3], q[2], q[1], mat_name)
            else:
                self.add_quad_w(q[0], q[1], q[2], q[3], mat_name)

    def add_prism(self, frame: str, pts_2d, z0: float, z1: float, mat_name: str):
        """Extrude a 2D polygon in frame-local coords cleanly with strictly outward normals."""
        if len(pts_2d) < 3 or z1 <= z0 + 1e-5:
            return
        # Convert to world XY first and ensure CCW winding in world XY!
        wpts = [uv_to_world(*frame_to_uv(frame, p[0], p[1])) for p in pts_2d]
        area2 = sum(wpts[i][0] * wpts[(i + 1) % len(wpts)][1] - wpts[(i + 1) % len(wpts)][0] * wpts[i][1]
                    for i in range(len(wpts)))
        if area2 < 0:
            wpts.reverse()
        bot = [(p[0], p[1], z0) for p in wpts]
        top = [(p[0], p[1], z1) for p in wpts]
        self.add_poly_w(list(reversed(bot)), mat_name)
        self.add_poly_w(top, mat_name)
        n = len(wpts)
        for i in range(n):
            j = (i + 1) % n
            self.add_quad_w(bot[i], bot[j], top[j], top[i], mat_name)

    def add_xz_prism(self, frame: str, pts_xz, y0: float, y1: float, mat_name: str):
        """Extrude a 2D (x, z) polygon along frame-local y in [y0..y1] with strictly outward normals."""
        if len(pts_xz) < 3 or y1 <= y0 + 1e-5:
            return
        pts = list(pts_xz)
        # Ensure CCW in (x, z)
        area2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                    for i in range(len(pts)))
        if area2 < 0:
            pts.reverse()
        flip = (frame == "NE")
        front = [frame_to_world(frame, p[0], y0, p[1]) for p in pts]
        back = [frame_to_world(frame, p[0], y1, p[1]) for p in pts]
        # In right-handed frame, CCW in (x, z) has normal along -Y (outward on front y0 face)
        if not flip:
            self.add_poly_w(front, mat_name)
            self.add_poly_w(list(reversed(back)), mat_name)
        else:
            self.add_poly_w(list(reversed(front)), mat_name)
            self.add_poly_w(back, mat_name)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            if not flip:
                self.add_quad_w(front[i], back[i], back[j], front[j], mat_name)
            else:
                self.add_quad_w(front[i], front[j], back[j], back[i], mat_name)

    def add_soft_cushion(self, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                         mat_name: str, r_bev: float = 0.036):
        """Smooth multi-ring rounded upholstery cushion (5 Z-rings w/ smooth curved bevels -> zero angular wedge facets!)."""
        r = min(r_bev, 0.30 * (x1 - x0), 0.30 * (y1 - y0), 0.36 * (z1 - z0))
        if r < 0.005:
            self.add_box(frame, x0, x1, y0, y1, z0, z1, mat_name)
            return
        flip = (frame == "NE")
        mi = self._midx(mat_name)
        # 5-ring rounded quarter-circle profile along Z, plus rounded XY corners (8-point horizontal loop per ring!)
        z_prof = [
            (z0, r),
            (z0 + r * 0.29, r * 0.29),
            (z0 + r, 0.0),
            (z1 - r, 0.0),
            (z1 - r * 0.29, r * 0.29),
            (z1, r),
        ]
        rings = []
        for zv, inset in z_prof:
            xa, xb = x0 + inset, x1 - inset
            ya, yb = y0 + inset, y1 - inset
            cr = min(r * 0.65, 0.24 * (xb - xa), 0.24 * (yb - ya))
            pts_xy = [
                (xa + cr, ya), (xb - cr, ya),
                (xb, ya + cr), (xb, yb - cr),
                (xb - cr, yb), (xa + cr, yb),
                (xa, yb - cr), (xa, ya + cr),
            ]
            rings.append([self.bm.verts.new(frame_to_world(frame, px, py, zv)) for px, py in pts_xy])
        # Bottom and top caps
        try:
            fb = self.bm.faces.new(list(reversed(rings[0])) if not flip else list(rings[0]))
            fb.material_index = mi
            fb.smooth = True
        except ValueError:
            pass
        try:
            ft = self.bm.faces.new(list(rings[-1]) if not flip else list(reversed(rings[-1])))
            ft.material_index = mi
            ft.smooth = True
        except ValueError:
            pass
        # Smooth side rings
        for ri in range(len(rings) - 1):
            ra, rb = rings[ri], rings[ri + 1]
            for i in range(8):
                j = (i + 1) % 8
                q = (ra[i], ra[j], rb[j], rb[i]) if not flip else (ra[i], rb[i], rb[j], ra[j])
                try:
                    f = self.bm.faces.new(q)
                    f.material_index = mi
                    f.smooth = True
                except ValueError:
                    pass

    def add_glass_quad_outward(self, frame: str, pts_f, out_dir_f, mat_name: str):
        """Add thin-sheet glazing quad guaranteed to face strictly along out_dir_f (so Backfacing=0 is ALWAYS exterior!)."""
        wpts = [Vector(frame_to_world(frame, p[0], p[1], p[2])) for p in pts_f]
        w_o0 = Vector(frame_to_world(frame, 0.0, 0.0, 0.0))
        w_o1 = Vector(frame_to_world(frame, out_dir_f[0], out_dir_f[1], out_dir_f[2]))
        out_w = (w_o1 - w_o0).normalized()
        n_w = (wpts[1] - wpts[0]).cross(wpts[2] - wpts[0])
        if n_w.dot(out_w) < 0.0:
            wpts.reverse()
        self.add_poly_w(wpts, mat_name)

    def add_chamfer_box(self, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                        mat_name: str, ch: float = 0.024):
        """Watertight chamfered cushion box (zero floating top step, soft architectural upholstery bevel!)."""
        c = min(ch, 0.25 * (x1 - x0), 0.25 * (y1 - y0), 0.25 * (z1 - z0))
        if c < 0.004:
            self.add_box(frame, x0, x1, y0, y1, z0, z1, mat_name)
            return
        flip = (frame == "NE")
        def ring(xa, xb, ya, yb, z):
            return [
                frame_to_world(frame, xa, ya, z),
                frame_to_world(frame, xb, ya, z),
                frame_to_world(frame, xb, yb, z),
                frame_to_world(frame, xa, yb, z),
            ]
        r0 = ring(x0 + c, x1 - c, y0 + c, y1 - c, z0)
        r1 = ring(x0, x1, y0, y1, z0 + c)
        r2 = ring(x0, x1, y0, y1, z1 - c)
        r3 = ring(x0 + c, x1 - c, y0 + c, y1 - c, z1)
        # Bottom (-Z) and top (+Z) caps
        if not flip:
            self.add_poly_w([r0[0], r0[3], r0[2], r0[1]], mat_name)
            self.add_poly_w([r3[0], r3[1], r3[2], r3[3]], mat_name)
        else:
            self.add_poly_w([r0[0], r0[1], r0[2], r0[3]], mat_name)
            self.add_poly_w([r3[0], r3[3], r3[2], r3[1]], mat_name)
        for ra, rb in ((r0, r1), (r1, r2), (r2, r3)):
            for i in range(4):
                j = (i + 1) % 4
                if not flip:
                    self.add_quad_w(ra[i], ra[j], rb[j], rb[i], mat_name)
                else:
                    self.add_quad_w(ra[i], rb[i], rb[j], ra[j], mat_name)

    def add_cyl(self, frame: str, cx: float, cy: float, z0: float, z1: float,
                r0: float, r1: float, segs: int, mat_name: str, smooth: bool = True):
        if z1 <= z0 + 1e-5:
            return
        wx, wy = uv_to_world(*frame_to_uv(frame, cx, cy))
        mi = self._midx(mat_name)
        bot_v = []
        top_v = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            bot_v.append(self.bm.verts.new((wx + r0 * ca, wy + r0 * sa, z0)))
            top_v.append(self.bm.verts.new((wx + r1 * ca, wy + r1 * sa, z1)))
        for k in range(segs):
            kn = (k + 1) % segs
            try:
                f = self.bm.faces.new((bot_v[k], bot_v[kn], top_v[kn], top_v[k]))
                f.material_index = mi
                f.smooth = smooth
            except ValueError:
                pass
        if r0 > 1e-4:
            try:
                fb = self.bm.faces.new(list(reversed(bot_v)))
                fb.material_index = mi
            except ValueError:
                pass
        if r1 > 1e-4:
            try:
                ft = self.bm.faces.new(top_v)
                ft.material_index = mi
            except ValueError:
                pass

    def add_cyl_y(self, frame: str, cx: float, y0: float, y1: float, cz: float,
                  r: float, segs: int, mat_name: str, smooth: bool = True):
        """Horizontal cylinder extruded along local Y in frame (for circular front-load washer drums & dials!)."""
        if y1 <= y0 + 1e-5:
            return
        mi = self._midx(mat_name)
        v0 = []
        v1 = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            p0 = frame_to_world(frame, cx + r * ca, y0, cz + r * sa)
            p1 = frame_to_world(frame, cx + r * ca, y1, cz + r * sa)
            v0.append(self.bm.verts.new(p0))
            v1.append(self.bm.verts.new(p1))
        flip = (frame == "NE")
        for k in range(segs):
            kn = (k + 1) % segs
            quad = (v0[k], v1[k], v1[kn], v0[kn]) if not flip else (v0[kn], v1[kn], v1[k], v0[k])
            try:
                f = self.bm.faces.new(quad)
                f.material_index = mi
                f.smooth = smooth
            except ValueError:
                pass
        try:
            f0 = self.bm.faces.new(list(v0) if not flip else list(reversed(v0)))
            f0.material_index = mi
        except ValueError:
            pass
        try:
            f1 = self.bm.faces.new(list(reversed(v1)) if not flip else list(v1))
            f1.material_index = mi
        except ValueError:
            pass

    def add_leafy_bush(self, frame: str, cx: float, cy: float, cz: float,
                       rx: float, ry: float, rz: float, mat_name: str, seed: int = 0, u_segs: int = 12, v_segs: int = 6):
        """Organic smooth-shaded foliage cluster (subtle irregular branching silhouette, 0 coarse faceted polyhedra, 0 SAT!)."""
        wx, wy = uv_to_world(*frame_to_uv(frame, cx, cy))
        mi = self._midx(mat_name)
        def jit(th, phi):
            return 1.0 + 0.16 * math.sin(3.0 * th + seed * 1.7) * math.cos(phi) + 0.10 * math.cos(5.0 * th - 2.0 * phi + seed)
        bot_pole = self.bm.verts.new((wx, wy, cz - rz * 0.85))
        top_pole = self.bm.verts.new((wx, wy, cz + rz * (1.02 + 0.08 * math.sin(seed * 2.1))))
        rings = []
        for iv in range(1, v_segs):
            phi = -0.5 * math.pi + math.pi * iv / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs + seed * 0.37
                j = jit(th, phi)
                ring.append(self.bm.verts.new((wx + rx * j * cp * math.cos(th),
                                               wy + ry * j * cp * math.sin(th),
                                               cz + rz * (0.94 + 0.12 * j) * sp)))
            rings.append(ring)
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            for tri in ((bot_pole, rings[0][iun], rings[0][iu]), (top_pole, rings[-1][iu], rings[-1][iun])):
                try:
                    f = self.bm.faces.new(tri)
                    f.material_index = mi
                    f.smooth = True
                except ValueError:
                    pass
        for ir in range(len(rings) - 1):
            r0, r1 = rings[ir], rings[ir + 1]
            for iu in range(u_segs):
                iun = (iu + 1) % u_segs
                try:
                    f = self.bm.faces.new((r0[iu], r0[iun], r1[iun], r1[iu]))
                    f.material_index = mi
                    f.smooth = True
                except ValueError:
                    pass

    def add_ellipsoid(self, frame: str, cx: float, cy: float, cz: float,
                      rx: float, ry: float, rz: float, mat_name: str, u_segs: int = 10, v_segs: int = 6):
        """Pure direct BMesh ellipsoid (zero bmesh.ops slowdown!) with smooth shading."""
        wx, wy = uv_to_world(*frame_to_uv(frame, cx, cy))
        mi = self._midx(mat_name)
        bot_pole = self.bm.verts.new((wx, wy, cz - rz))
        top_pole = self.bm.verts.new((wx, wy, cz + rz))
        rings = []
        for iv in range(1, v_segs):
            phi = -0.5 * math.pi + math.pi * iv / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs
                ring.append(self.bm.verts.new((wx + rx * cp * math.cos(th), wy + ry * cp * math.sin(th), cz + rz * sp)))
            rings.append(ring)
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            try:
                f = self.bm.faces.new((bot_pole, rings[0][iun], rings[0][iu]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
            try:
                f = self.bm.faces.new((top_pole, rings[-1][iu], rings[-1][iun]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
        for ir in range(len(rings) - 1):
            r0, r1 = rings[ir], rings[ir + 1]
            for iu in range(u_segs):
                iun = (iu + 1) % u_segs
                try:
                    f = self.bm.faces.new((r0[iu], r0[iun], r1[iun], r1[iu]))
                    f.material_index = mi
                    f.smooth = True
                except ValueError:
                    pass

    def add_wall_x_punched(self, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z0: float, z1: float, openings, mat_name: str):
        """Manifold punched wall spanning [x0..x1] x [y0..y1] x [z0..z1] with ZERO internal cell-seam faces!"""
        xs = sorted(set([x0, x1] + [c for o in openings for c in (o[0], o[1]) if x0 < c < x1]))
        zs = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1]))
        nx, nz = len(xs) - 1, len(zs) - 1
        solid = [[False] * nz for _ in range(nx)]
        for ix in range(nx):
            xa, xb = xs[ix], xs[ix + 1]
            if xb - xa < 1e-4:
                continue
            xm = 0.5 * (xa + xb)
            for iz in range(nz):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if not any(o[0] < xm < o[1] and o[2] < zm < o[3] for o in openings):
                    solid[ix][iz] = True
        # Merge horizontally adjacent solid runs per Z-band so spandrels/piers are wide single quads (0 narrow slivers, 0 SAT!)
        for iz in range(nz):
            za, zb = zs[iz], zs[iz + 1]
            ix = 0
            while ix < nx:
                if not solid[ix][iz]:
                    ix += 1
                    continue
                ix0 = ix
                while ix < nx and solid[ix][iz]:
                    ix += 1
                ix1 = ix
                # Single merged front (-Y), back (+Y), left (-X) & right (+X) caps for the entire run [xs[ix0]..xs[ix1]]
                em_xm = (ix0 == 0) or (not solid[ix0 - 1][iz])
                em_xp = (ix1 == nx) or (not solid[ix1][iz])
                self.add_box(frame, xs[ix0], xs[ix1], y0, y1, za, zb, mat_name,
                             face_mask=(False, False, True, True, em_xm, em_xp))
                # Emit bottom (-Z) and top (+Z) reveal/boundary caps cleanly merged across consecutive boundary cells
                for side_z, check_fn in ((0, lambda k: (iz == 0) or (not solid[k][iz - 1])),
                                         (1, lambda k: (iz == nz - 1) or (not solid[k][iz + 1]))):
                    k = ix0
                    while k < ix1:
                        if not check_fn(k):
                            k += 1
                            continue
                        k0 = k
                        while k < ix1 and check_fn(k):
                            k += 1
                        fm = (side_z == 0, side_z == 1, False, False, False, False)
                        self.add_box(frame, xs[k0], xs[k], y0, y1, za, zb, mat_name, face_mask=fm)

    def add_wall_y_punched(self, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z0: float, z1: float, openings, mat_name: str):
        """Manifold punched wall spanning [x0..x1] x [y0..y1] x [z0..z1] with ZERO internal cell-seam faces!"""
        ys = sorted(set([y0, y1] + [c for o in openings for c in (o[0], o[1]) if y0 < c < y1]))
        zs = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1]))
        ny, nz = len(ys) - 1, len(zs) - 1
        solid = [[False] * nz for _ in range(ny)]
        for iy in range(ny):
            ya, yb = ys[iy], ys[iy + 1]
            if yb - ya < 1e-4:
                continue
            ym = 0.5 * (ya + yb)
            for iz in range(nz):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if not any(o[0] < ym < o[1] and o[2] < zm < o[3] for o in openings):
                    solid[iy][iz] = True
        for iz in range(nz):
            za, zb = zs[iz], zs[iz + 1]
            iy = 0
            while iy < ny:
                if not solid[iy][iz]:
                    iy += 1
                    continue
                iy0 = iy
                while iy < ny and solid[iy][iz]:
                    iy += 1
                iy1 = iy
                em_ym = (iy0 == 0) or (not solid[iy0 - 1][iz])
                em_yp = (iy1 == ny) or (not solid[iy1][iz])
                self.add_box(frame, x0, x1, ys[iy0], ys[iy1], za, zb, mat_name,
                             face_mask=(False, False, em_ym, em_yp, True, True))
                for side_z, check_fn in ((0, lambda k: (iz == 0) or (not solid[k][iz - 1])),
                                         (1, lambda k: (iz == nz - 1) or (not solid[k][iz + 1]))):
                    k = iy0
                    while k < iy1:
                        if not check_fn(k):
                            k += 1
                            continue
                        k0 = k
                        while k < iy1 and check_fn(k):
                            k += 1
                        fm = (side_z == 0, side_z == 1, False, False, False, False)
                        self.add_box(frame, x0, x1, ys[k0], ys[k], za, zb, mat_name, face_mask=fm)

    def add_quad_framed(self, frame: str, pts_f, mat_name: str, uvs=None):
        """Add a 4-point quad in frame-local coords (x, y, z), respecting world outward normal."""
        wpts = [frame_to_world(frame, p[0], p[1], p[2]) for p in pts_f]
        self.add_quad_w(wpts[0], wpts[1], wpts[2], wpts[3], mat_name, uvs=uvs)

    def to_object(self, coll, root):
        me = bpy.data.meshes.new(self.name)
        for m in self.mat_list:
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        ob.parent = root
        return ob


# ---------------------------------------------------------------------------
# 100% Portable Procedural PBR + 10 Packed RGBA Texture Materials
# ---------------------------------------------------------------------------
def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def make_plain_mat(name, col, rough=0.65, metal=0.0, spec=0.35, em_col=None, em_str=0.0):
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if em_col is not None and em_str > 0.0:
        b.inputs["Emission Color"].default_value = (*em_col, 1.0)
        b.inputs["Emission Strength"].default_value = em_str
    m.diffuse_color = (*col, 1.0)
    return m


def make_noise_mat(name, col1, col2, scale=4.0, rough=0.72, bump=0.12, metal=0.0, spec=0.30):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if bump > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_tudor_brick_mat(name):
    """Deep variegated English Tudor red-brown running-bond brick at true real-world modular scale (23.6 x 7.5 cm, 10 mm mortar!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 2.2
    br.inputs["Mortar Size"].default_value = 0.022
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.52
    br.inputs["Row Height"].default_value = 0.165
    # Authentic high-variegation Purdue English Tudor brick palette + crisp buff mortar joints on ALL angles!
    br.inputs["Color1"].default_value = (0.195, 0.050, 0.028, 1.0)
    br.inputs["Color2"].default_value = (0.064, 0.018, 0.012, 1.0)
    br.inputs["Mortar"].default_value = (0.285, 0.265, 0.238, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])

    # Macro tonal weathering noise
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.75
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(br.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Roughness"].default_value = 0.89
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.14
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.42
    bp.inputs["Distance"].default_value = 0.016
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.24, 0.09, 0.06, 1.0)
    return m


def make_slate_roof_mat(name):
    """Weathered multi-tone English charcoal-brown-gray slate shingle roof matched to sv_01 / sv_07 / esri_z20."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Brick Width"].default_value = 0.42
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (0.068, 0.064, 0.060, 1.0)
    br.inputs["Color2"].default_value = (0.036, 0.034, 0.033, 1.0)
    br.inputs["Mortar"].default_value = (0.018, 0.018, 0.019, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.16
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.40
    bp.inputs["Distance"].default_value = 0.018
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.11, 0.11, 0.11, 1.0)
    return m


def make_wood_grain_mat(name, col1, col2, scale=4.0, rough=0.36):
    """Fine satin architectural wood grain for doors, Tudor millwork & furniture (no harsh brick-like horizontal stripes!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 3.2, scale * 0.45, scale * 0.45)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.35
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_wood_plank_mat(name, col1, col2, scale=2.6, rough=0.38):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.35
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Brick Width"].default_value = 1.60
    br.inputs["Row Height"].default_value = 0.14
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (col2[0] * 0.45, col2[1] * 0.45, col2[2] * 0.45, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_tile_mat(name, col1, col2, mortar, scale=4.5, bw=0.35, rh=0.17, rough=0.28, offset=0.5):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_thin_glass_mat(name, tint=(0.42, 0.48, 0.54), refl_tint=(0.68, 0.78, 0.88), rough=0.03, face_blend=0.38):
    """Direction-aware thin-sheet non-TIR architectural glazing:
    - Exterior front (Backfacing=0): realistic dark-slate tint + Fresnel sky reflection (zero daylight aquarium blowout!)
    - Interior back (Backfacing=1): crystal-clear 92% transparent glass so interior views look cleanly outdoors!
    - Shadow rays: 95% transparent so sunlight streams naturally indoors!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = face_blend
    # Map Facing to [0.34 .. 0.86] for realistic exterior daylight sky reflection
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.34
    mr.inputs["To Max"].default_value = 0.86
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    # Exterior front shader: cool dark architectural tint + crisp sky glossy reflection
    tr_ext = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_ext.inputs["Color"].default_value = (*tint, 1.0)
    gl_ext = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_ext.inputs["Color"].default_value = (*refl_tint, 1.0)
    gl_ext.inputs["Roughness"].default_value = rough
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix_ext.inputs["Fac"])
    nt.links.new(tr_ext.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gl_ext.outputs["BSDF"], mix_ext.inputs[2])
    # Interior back shader: crystal-clear view looking outward from inside rooms!
    tr_int = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_int.inputs["Color"].default_value = (0.92, 0.96, 0.98, 1.0)
    gl_int = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_int.inputs["Color"].default_value = (0.85, 0.90, 0.95, 1.0)
    gl_int.inputs["Roughness"].default_value = 0.04
    mix_int = nt.nodes.new("ShaderNodeMixShader")
    mix_int.inputs["Fac"].default_value = 0.08
    nt.links.new(tr_int.outputs["BSDF"], mix_int.inputs[1])
    nt.links.new(gl_int.outputs["BSDF"], mix_int.inputs[2])
    # Separate front (exterior) vs back (interior) via Backfacing
    mix_side = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_side.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_side.inputs[1])
    nt.links.new(mix_int.outputs["Shader"], mix_side.inputs[2])
    # Shadow rays pass cleanly through glass -> natural interior sunlight!
    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix_side.outputs["Shader"], mix2.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.28, 0.36, 0.44, 0.45)
    return m


def make_tex_mat(name, filename, rough=0.45, metal=0.0, em_str=0.0, uv_scale=1.0):
    m, nt, b, _ = _new_mat(name)
    fpath = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(fpath, check_existing=True)
    img.pack()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if em_str > 0.0:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em_str
    return m


def build_materials():
    mats = {}
    # Exterior Tudor Palette (sv_01, sv_07, sv_09, purdue_duhme_sq.jpg)
    mats["DUHME_Brick"] = make_tudor_brick_mat("DUHME_Brick")
    mats["DUHME_Limestone"] = make_noise_mat("DUHME_Limestone", (0.55, 0.50, 0.41), (0.43, 0.39, 0.32), scale=3.5, rough=0.80, bump=0.18, spec=0.20)
    mats["DUHME_Slate"] = make_slate_roof_mat("DUHME_Slate")
    mats["DUHME_Slate_Cap"] = make_plain_mat("DUHME_Slate_Cap", (0.048, 0.048, 0.050), rough=0.80, spec=0.18)
    mats["DUHME_Copper_Roof"] = make_noise_mat("DUHME_Copper_Roof", (0.12, 0.14, 0.13), (0.075, 0.095, 0.088), scale=5.0, rough=0.45, metal=0.65, bump=0.08)
    mats["DUHME_Copper_Verdigris"] = make_noise_mat("DUHME_Copper_Verdigris", (0.14, 0.36, 0.30), (0.08, 0.24, 0.19), scale=8.0, rough=0.52, metal=0.55)
    mats["DUHME_Bronze_Dark"] = make_plain_mat("DUHME_Bronze_Dark", (0.040, 0.036, 0.032), rough=0.38, metal=0.75)
    mats["DUHME_Iron_Black"] = make_plain_mat("DUHME_Iron_Black", (0.022, 0.022, 0.024), rough=0.42, metal=0.82)
    mats["DUHME_Clay_Pot"] = make_plain_mat("DUHME_Clay_Pot", (0.28, 0.12, 0.07), rough=0.80)
    mats["DUHME_Door_OakDark"] = make_wood_grain_mat("DUHME_Door_OakDark", (0.058, 0.035, 0.020), (0.036, 0.021, 0.012), scale=3.0, rough=0.34)
    mats["DUHME_Glass"] = make_thin_glass_mat("DUHME_Glass", tint=(0.36, 0.42, 0.48), refl_tint=(0.70, 0.80, 0.90), face_blend=0.38)
    mats["DUHME_Glass_Leaded"] = make_thin_glass_mat("DUHME_Glass_Leaded", tint=(0.32, 0.38, 0.44), refl_tint=(0.72, 0.82, 0.92), face_blend=0.42)
    mats["DUHME_Stone_Curb"] = make_noise_mat("DUHME_Stone_Curb", (0.36, 0.32, 0.25), (0.26, 0.22, 0.17), scale=6.0, rough=0.88, bump=0.28, spec=0.16)
    mats["DUHME_Shrub_Dark"] = make_noise_mat("DUHME_Shrub_Dark", (0.028, 0.078, 0.022), (0.014, 0.046, 0.012), scale=14.0, rough=0.92, bump=0.42, spec=0.10)
    mats["DUHME_Shrub_Sage"] = make_noise_mat("DUHME_Shrub_Sage", (0.048, 0.108, 0.030), (0.026, 0.068, 0.018), scale=16.0, rough=0.90, bump=0.38, spec=0.12)
    mats["DUHME_Lavender"] = make_noise_mat("DUHME_Lavender", (0.14, 0.22, 0.06), (0.42, 0.36, 0.06), scale=22.0, rough=0.88, bump=0.34, spec=0.10)
    mats["DUHME_Mulch"] = make_noise_mat("DUHME_Mulch", (0.055, 0.035, 0.022), (0.032, 0.020, 0.012), scale=10.0, rough=0.95, bump=0.30)
    mats["DUHME_Concrete"] = make_noise_mat("DUHME_Concrete", (0.46, 0.44, 0.40), (0.38, 0.36, 0.33), scale=4.0, rough=0.82, bump=0.10)

    # Interior Architectural Palette (2008 R&G Collaborative + 1934 Walter Scholer Tudor!)
    mats["DUHME_Wall_Cream"] = make_plain_mat("DUHME_Wall_Cream", (0.76, 0.72, 0.64), rough=0.78)
    mats["DUHME_Wall_Gold"] = make_plain_mat("DUHME_Wall_Gold", (0.68, 0.59, 0.42), rough=0.74)
    mats["DUHME_Wall_Crimson"] = make_plain_mat("DUHME_Wall_Crimson", (0.28, 0.055, 0.048), rough=0.72)
    mats["DUHME_Wall_Sage"] = make_plain_mat("DUHME_Wall_Sage", (0.58, 0.63, 0.56), rough=0.76)
    mats["DUHME_Trim_White"] = make_plain_mat("DUHME_Trim_White", (0.86, 0.85, 0.82), rough=0.42)
    mats["DUHME_Ceil_White"] = make_plain_mat("DUHME_Ceil_White", (0.84, 0.83, 0.80), rough=0.82)
    mats["DUHME_Ceil_Grid"] = make_tile_mat("DUHME_Ceil_Grid", (0.84, 0.83, 0.80), (0.82, 0.81, 0.78), (0.58, 0.57, 0.55), scale=1.2, bw=0.60, rh=0.60, rough=0.82, offset=0.0)
    mats["DUHME_Ceil_Dark"] = make_plain_mat("DUHME_Ceil_Dark", (0.045, 0.045, 0.048), rough=0.80)
    mats["DUHME_Floor_Slate"] = make_tile_mat("DUHME_Floor_Slate", (0.14, 0.145, 0.15), (0.10, 0.105, 0.11), (0.24, 0.23, 0.21), scale=1.6, bw=0.55, rh=0.45, rough=0.38)
    mats["DUHME_Floor_Oak"] = make_wood_plank_mat("DUHME_Floor_Oak", (0.34, 0.22, 0.12), (0.25, 0.15, 0.08), scale=2.2, rough=0.34)
    mats["DUHME_Floor_Corridor"] = make_noise_mat("DUHME_Floor_Corridor", (0.24, 0.21, 0.18), (0.19, 0.16, 0.14), scale=8.0, rough=0.88)
    mats["DUHME_Floor_Terrazzo"] = make_tile_mat("DUHME_Floor_Terrazzo", (0.28, 0.27, 0.25), (0.24, 0.23, 0.21), (0.18, 0.17, 0.16), scale=2.2, bw=0.55, rh=0.55, rough=0.32, offset=0.0)
    mats["DUHME_Tile_Subway"] = make_tile_mat("DUHME_Tile_Subway", (0.88, 0.88, 0.86), (0.85, 0.85, 0.83), (0.64, 0.64, 0.62), scale=5.0, bw=0.36, rh=0.16, rough=0.22)
    mats["DUHME_Tile_BathFloor"] = make_tile_mat("DUHME_Tile_BathFloor", (0.54, 0.53, 0.50), (0.48, 0.47, 0.44), (0.36, 0.35, 0.33), scale=4.5, bw=0.30, rh=0.30, rough=0.35, offset=0.0)

    # Woodwork, Metals, Porcelain & Furnishings (sleek fine wood grain — zero brick stripes!)
    mats["DUHME_Wood_Oak"] = make_wood_grain_mat("DUHME_Wood_Oak", (0.36, 0.23, 0.12), (0.26, 0.16, 0.08), scale=3.2, rough=0.36)
    mats["DUHME_Wood_Walnut"] = make_wood_grain_mat("DUHME_Wood_Walnut", (0.14, 0.08, 0.045), (0.090, 0.050, 0.026), scale=3.2, rough=0.34)
    mats["DUHME_Wood_Tudor"] = make_wood_grain_mat("DUHME_Wood_Tudor", (0.105, 0.062, 0.034), (0.068, 0.038, 0.020), scale=3.0, rough=0.35)
    mats["DUHME_Brass"] = make_plain_mat("DUHME_Brass", (0.72, 0.56, 0.24), rough=0.26, metal=0.92)
    mats["DUHME_Chrome"] = make_plain_mat("DUHME_Chrome", (0.78, 0.80, 0.82), rough=0.16, metal=0.96)
    mats["DUHME_Steel_Brushed"] = make_plain_mat("DUHME_Steel_Brushed", (0.58, 0.60, 0.62), rough=0.32, metal=0.88)
    mats["DUHME_Mirror"] = make_plain_mat("DUHME_Mirror", (0.94, 0.96, 0.97), rough=0.02, metal=0.98)
    mats["DUHME_Porcelain"] = make_plain_mat("DUHME_Porcelain", (0.92, 0.92, 0.90), rough=0.14, spec=0.55)
    mats["DUHME_Granite_Top"] = make_noise_mat("DUHME_Granite_Top", (0.20, 0.19, 0.18), (0.12, 0.11, 0.10), scale=18.0, rough=0.22)
    mats["DUHME_Stall_Slate"] = make_plain_mat("DUHME_Stall_Slate", (0.28, 0.30, 0.32), rough=0.45)
    mats["DUHME_Screen_OLED"] = make_plain_mat("DUHME_Screen_OLED", (0.018, 0.020, 0.024), rough=0.10, spec=0.45)
    mats["DUHME_Piano_Ebony"] = make_plain_mat("DUHME_Piano_Ebony", (0.015, 0.015, 0.017), rough=0.12, spec=0.60)
    mats["DUHME_Lamp_Warm"] = make_plain_mat("DUHME_Lamp_Warm", (0.98, 0.94, 0.84), rough=0.30, em_col=(1.0, 0.93, 0.78), em_str=3.6)
    mats["DUHME_Lantern_Glow"] = make_plain_mat("DUHME_Lantern_Glow", (1.0, 0.86, 0.56), rough=0.25, em_col=(1.0, 0.82, 0.48), em_str=5.0)
    mats["DUHME_LED_Amber"] = make_plain_mat("DUHME_LED_Amber", (1.0, 0.68, 0.18), rough=0.20, em_col=(1.0, 0.62, 0.12), em_str=4.5)
    mats["DUHME_Fire_Ember"] = make_plain_mat("DUHME_Fire_Ember", (0.95, 0.24, 0.03), rough=0.55, em_col=(1.0, 0.26, 0.03), em_str=3.2)
    mats["DUHME_Charcoal"] = make_plain_mat("DUHME_Charcoal", (0.032, 0.026, 0.022), rough=0.92)
    mats["DUHME_Leather_Black"] = make_plain_mat("DUHME_Leather_Black", (0.045, 0.042, 0.042), rough=0.38)
    mats["DUHME_Leather_Cognac"] = make_plain_mat("DUHME_Leather_Cognac", (0.26, 0.12, 0.055), rough=0.42)
    mats["DUHME_Fabric_Cream"] = make_plain_mat("DUHME_Fabric_Cream", (0.78, 0.72, 0.56), rough=0.85)
    mats["DUHME_Fabric_Crimson"] = make_plain_mat("DUHME_Fabric_Crimson", (0.38, 0.075, 0.065), rough=0.84)
    mats["DUHME_Fabric_Navy"] = make_plain_mat("DUHME_Fabric_Navy", (0.08, 0.12, 0.22), rough=0.84)
    mats["DUHME_Fabric_Sage"] = make_plain_mat("DUHME_Fabric_Sage", (0.16, 0.28, 0.20), rough=0.84)
    mats["DUHME_Fabric_Gold"] = make_plain_mat("DUHME_Fabric_Gold", (0.62, 0.48, 0.18), rough=0.84)
    mats["DUHME_Pool_Felt"] = make_plain_mat("DUHME_Pool_Felt", (0.07, 0.26, 0.15), rough=0.86)
    mats["DUHME_Lamp_Green"] = make_plain_mat("DUHME_Lamp_Green", (0.06, 0.32, 0.16), rough=0.22)
    mats["DUHME_Rug_Rose"] = make_noise_mat("DUHME_Rug_Rose", (0.38, 0.18, 0.16), (0.28, 0.12, 0.11), scale=8.0, rough=0.92)

    # Book spine colors
    book_cols = [(0.42, 0.10, 0.09), (0.09, 0.18, 0.32), (0.12, 0.28, 0.14), (0.58, 0.44, 0.14), (0.26, 0.16, 0.28)]
    for i, c in enumerate(book_cols):
        mats[f"DUHME_Book_{i}"] = make_plain_mat(f"DUHME_Book_{i}", c, rough=0.65)

    # 13 Self-Contained Packed RGBA Textures (incl. 4 distinct refined Purdue/Windsor museum-matted prints!)
    mats["DUHME_Tex_Plaque"] = make_tex_mat("DUHME_Tex_Plaque", "DUHME_Plaque_Bronze.png", rough=0.35, metal=0.65)
    mats["DUHME_Tex_Crest"] = make_tex_mat("DUHME_Tex_Crest", "DUHME_Tudor_Crest.png", rough=0.72)
    mats["DUHME_Tex_Stained"] = make_tex_mat("DUHME_Tex_Stained", "DUHME_Stained_Glass.png", rough=0.20, em_str=1.2)
    mats["DUHME_Tex_Earhart"] = make_tex_mat("DUHME_Tex_Earhart", "DUHME_Earhart_Tribute.png", rough=0.45)
    mats["DUHME_Tex_Dir"] = make_tex_mat("DUHME_Tex_Dir", "DUHME_Windsor_Dir.png", rough=0.38)
    mats["DUHME_Tex_Tunnel"] = make_tex_mat("DUHME_Tex_Tunnel", "DUHME_Tunnel_Sign.png", rough=0.40)
    mats["DUHME_Tex_Floral"] = make_tex_mat("DUHME_Tex_Floral", "DUHME_Floral_Upholstery.png", rough=0.86, uv_scale=2.2)
    mats["DUHME_Tex_CarpetAmber"] = make_tex_mat("DUHME_Tex_CarpetAmber", "DUHME_Carpet_Amber.png", rough=0.90, uv_scale=1.0)
    mats["DUHME_Tex_Art"] = make_tex_mat("DUHME_Tex_Art", "DUHME_Purdue_Art.png", rough=0.48)
    mats["DUHME_Tex_BellTower"] = make_tex_mat("DUHME_Tex_BellTower", "DUHME_Art_BellTower.png", rough=0.48)
    mats["DUHME_Tex_Botanical"] = make_tex_mat("DUHME_Tex_Botanical", "DUHME_Art_Botanical.png", rough=0.48)
    mats["DUHME_Tex_Aviation"] = make_tex_mat("DUHME_Tex_Aviation", "DUHME_Art_Aviation.png", rough=0.48)
    mats["DUHME_Tex_Exit"] = make_tex_mat("DUHME_Tex_Exit", "DUHME_Exit_Sign.png", rough=0.25, em_str=2.6)
    mats["DUHME_Tex_RoomPlaque"] = make_tex_mat("DUHME_Tex_RoomPlaque", "DUHME_Room_Plaques.png", rough=0.34, metal=0.45)
    mats["DUHME_Tex_LaundrySign"] = make_tex_mat("DUHME_Tex_LaundrySign", "DUHME_Laundry_Sign.png", rough=0.38)
    mats["DUHME_Tex_SheetMusic"] = make_tex_mat("DUHME_Tex_SheetMusic", "DUHME_Sheet_Music.png", rough=0.72)
    mats["DUHME_Wicker"] = make_tile_mat("DUHME_Wicker", (0.46, 0.34, 0.19), (0.36, 0.25, 0.13), (0.22, 0.15, 0.08), scale=12.0, bw=0.25, rh=0.12, rough=0.82)
    mats["DUHME_Rubber_Gym"] = make_noise_mat("DUHME_Rubber_Gym", (0.08, 0.085, 0.09), (0.05, 0.052, 0.055), scale=22.0, rough=0.85)
    mats["DUHME_Dormer_Daylight"] = make_plain_mat("DUHME_Dormer_Daylight", (0.80, 0.90, 0.98), rough=0.12, em_col=(0.78, 0.89, 1.0), em_str=1.6)
    return mats


# ---------------------------------------------------------------------------
# Architectural Component Helpers (Zero-SAT, 4-Sided White Interior Reveals!)
# ---------------------------------------------------------------------------
def add_tudor_window_x(ext_b, int_b, gls_b, frame: str, x0: float, x1: float,
                       y_out: float, out_dir: float, z0: float, z1: float,
                       cols: int = 2, transom_h: float = 0.0, leaded: bool = False,
                       quoins: bool = True, basement: bool = False):
    """Punched Tudor casement window on an X-running wall at y = y_out (outward normal = out_dir in {+1, -1}).
    - Exterior brick occupies [y_out .. y_out - out_dir*0.20]
    - Glass mid-plane sits at y_out - out_dir*0.165 (thin-sheet non-TIR!)
    - Interior plaster occupies [y_out - out_dir*0.22 .. y_out - out_dir*0.34]
    - 4-sided white interior trim liners cover [y_out - out_dir*0.195 .. y_out - out_dir*0.348] -> 0 raw brick indoors!
    - Exterior staggered limestone quoins sit strictly proud (+0.012..+0.036 m) -> 0 SAT!
    """
    od = out_dir
    def y_rng(d0, d1):
        ya, yb = y_out + od * d0, y_out + od * d1
        return (min(ya, yb), max(ya, yb))

    # 0. Cream Indiana limestone outer masonry jamb returns (-0.070..+0.008, 8 mm clear of brick & bronze -> 0 raw red brick peek & 0 SAT!)
    jy0, jy1 = y_rng(-0.070, 0.008)
    jt_l = 0.024
    ext_b.add_box(frame, x0 + 0.008, x0 + 0.008 + jt_l, jy0, jy1, z0 + 0.036, z1 - 0.036, "DUHME_Limestone")
    ext_b.add_box(frame, x1 - 0.008 - jt_l, x1 - 0.008, jy0, jy1, z0 + 0.036, z1 - 0.036, "DUHME_Limestone")
    ext_b.add_box(frame, x0 + 0.008, x1 - 0.008, jy0, jy1, z0 + 0.008, z0 + 0.008 + jt_l, "DUHME_Limestone")
    ext_b.add_box(frame, x0 + 0.008, x1 - 0.008, jy0, jy1, z1 - 0.008 - jt_l, z1 - 0.008, "DUHME_Limestone")

    # 1. Bold dark-bronze perimeter casement frame (recessed cleanly inside brick reveal, clear of stone jambs & glass!)
    f_t = 0.050
    fy0, fy1 = y_rng(-0.192, -0.080)
    ext_b.add_box(frame, x0 + 0.008, x0 + 0.008 + f_t, fy0, fy1, z0 + 0.008, z1 - 0.008, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x1 - 0.008 - f_t, x1 - 0.008, fy0, fy1, z0 + 0.008, z1 - 0.008, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x0 + 0.012 + f_t, x1 - 0.012 - f_t, fy0, fy1, z0 + 0.008, z0 + 0.008 + f_t, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x0 + 0.012 + f_t, x1 - 0.012 - f_t, fy0, fy1, z1 - 0.008 - f_t, z1 - 0.008, "DUHME_Bronze_Dark")

    # Vertical cream limestone mullions + bold dark paired casement stiles & optional limestone transom bar (sv_08, sv_09!)
    has_transom = (transom_h > 0.15 and (z1 - z0) > transom_h + 0.45)
    tz = (z1 - transom_h) if has_transom else 0.0
    use_stone_mull = (cols >= 2 and not basement and (x1 - x0) >= 1.15)
    mw = 0.156 if use_stone_mull else 0.048
    if has_transom:
        ty0, ty1 = y_rng(-0.188, -0.025)
        ext_b.add_box(frame, x0 + 0.014 + f_t, x1 - 0.014 - f_t, ty0, ty1, tz - 0.048, tz + 0.048, "DUHME_Limestone")
    if cols >= 2:
        for c in range(1, cols):
            mx = x0 + (x1 - x0) * c / cols
            if use_stone_mull:
                # Cream Indiana limestone vertical mullion (split cleanly around transom if present -> 0 Limestone SAT!)
                my_s0, my_s1 = y_rng(-0.188, -0.025)
                z_segs = [(z0 + 0.016 + f_t, tz - 0.056), (tz + 0.056, z1 - 0.016 - f_t)] if has_transom else [(z0 + 0.016 + f_t, z1 - 0.016 - f_t)]
                for zsa, zsb in z_segs:
                    if zsb > zsa + 0.04:
                        ext_b.add_box(frame, mx - 0.036, mx + 0.036, my_s0, my_s1, zsa, zsb, "DUHME_Limestone")
                        # Bold paired dark-bronze vertical casement sash stiles flanking the limestone mullion (sv_09!)
                        ext_b.add_box(frame, mx - 0.080, mx - 0.044, fy0, fy1, zsa, zsb, "DUHME_Bronze_Dark")
                        ext_b.add_box(frame, mx + 0.044, mx + 0.080, fy0, fy1, zsa, zsb, "DUHME_Bronze_Dark")
            else:
                z_segs = [(z0 + 0.016 + f_t, tz - 0.056), (tz + 0.056, z1 - 0.016 - f_t)] if has_transom else [(z0 + 0.016 + f_t, z1 - 0.016 - f_t)]
                for zsa, zsb in z_segs:
                    if zsb > zsa + 0.04:
                        ext_b.add_box(frame, mx - 0.5 * mw, mx + 0.5 * mw, fy0, fy1, zsa, zsb, "DUHME_Bronze_Dark")

    # Individual thin-sheet non-TIR glazing panes cleanly BETWEEN vertical mullions & transom (guaranteed OUTWARD normal!)
    yg = y_out + od * (-0.165)
    gmat = "DUHME_Glass_Leaded" if leaded else "DUHME_Glass"
    x_spans = []
    for c in range(max(1, cols)):
        xa = (x0 + 0.016 + f_t) if c == 0 else (x0 + (x1 - x0) * c / cols + 0.5 * mw + 0.008)
        xb = (x1 - 0.016 - f_t) if c == cols - 1 else (x0 + (x1 - x0) * (c + 1) / cols - 0.5 * mw - 0.008)
        if xb > xa + 0.04:
            x_spans.append((xa, xb))
    if has_transom:
        z_spans = [(z0 + 0.016 + f_t, tz - 0.056), (tz + 0.056, z1 - 0.016 - f_t)]
    elif not basement and (z1 - z0) > 1.05:
        # Subtle horizontal dark meeting rail inside each individual casement light (0 mullion SAT!)
        mz = 0.5 * (z0 + z1)
        my0, my1 = y_rng(-0.158, -0.130)
        for gx0, gx1 in x_spans:
            ext_b.add_box(frame, gx0, gx1, my0, my1, mz - 0.014, mz + 0.014, "DUHME_Bronze_Dark")
        z_spans = [(z0 + 0.016 + f_t, mz - 0.022), (mz + 0.022, z1 - 0.016 - f_t)]
    else:
        z_spans = [(z0 + 0.016 + f_t, z1 - 0.016 - f_t)]
    for gx0, gx1 in x_spans:
        for gz0, gz1 in z_spans:
            if gz1 <= gz0 + 0.04:
                continue
            gls_b.add_glass_quad_outward(frame, [(gx0, yg, gz0), (gx1, yg, gz0), (gx1, yg, gz1), (gx0, yg, gz1)], (0.0, od, 0.0), gmat)

    # 2. Exterior Indiana Limestone Sill, Lintel & Staggered Tudor Quoins (strictly proud +0.012..+0.055 -> 0 SAT!)
    sy0, sy1 = y_rng(0.012, 0.068)
    ext_b.add_box(frame, x0 - 0.14, x1 + 0.14, sy0, sy1, z0 - 0.11, z0 - 0.008, "DUHME_Limestone")
    ly0, ly1 = y_rng(0.012, 0.046)
    ext_b.add_box(frame, x0 - 0.14, x1 + 0.14, ly0, ly1, z1 + 0.008, z1 + (0.14 if not basement else 0.10), "DUHME_Limestone")
    if quoins and not basement:
        qy0, qy1 = y_rng(0.012, 0.036)
        n_q = max(3, int(round((z1 - z0) / 0.28)))
        qh = (z1 - z0 - 0.024) / n_q
        for qi in range(n_q):
            qa = z0 + 0.012 + qi * qh + 0.006
            qb = z0 + 0.012 + (qi + 1) * qh - 0.006
            qw = 0.21 if (qi % 2 == 0) else 0.13
            ext_b.add_box(frame, x0 - qw, x0 - 0.010, qy0, qy1, qa, qb, "DUHME_Limestone")
            ext_b.add_box(frame, x1 + 0.010, x1 + qw, qy0, qy1, qa, qb, "DUHME_Limestone")

    # 3. 4-Sided Pure-White Interior Window Reveal Liners + Stool Sill running cleanly up to bronze sash (-0.198 -> 0 raw brick & 0 Bronze-Trim SAT!)
    ry0, ry1 = y_rng(-0.348, -0.198)
    rt = 0.024
    int_b.add_box(frame, x0 + 0.008, x0 + 0.008 + rt, ry0, ry1, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, x1 - 0.008 - rt, x1 - 0.008, ry0, ry1, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, x0 + 0.008, x1 - 0.008, ry0, ry1, z1 - 0.008 - rt, z1 - 0.008, "DUHME_Trim_White")
    # Proud interior wood window stool sill
    syi0, syi1 = y_rng(-0.382, -0.198)
    int_b.add_box(frame, x0 + 0.008, x1 - 0.008, syi0, syi1, z0 + 0.008, z0 + 0.008 + rt, "DUHME_Trim_White")
    # Interior perimeter casing trim strictly proud of interior plaster (-0.352..-0.372)
    cy0, cy1 = y_rng(-0.372, -0.352)
    cw = 0.072
    int_b.add_box(frame, x0 - cw, x0 - 0.010, cy0, cy1, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, x1 + 0.010, x1 + cw, cy0, cy1, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, x0 - cw, x1 + cw, cy0, cy1, z1 + 0.012, z1 + cw + 0.012, "DUHME_Trim_White")


def add_tudor_window_y(ext_b, int_b, gls_b, frame: str, y0: float, y1: float,
                       x_out: float, out_dir: float, z0: float, z1: float,
                       cols: int = 2, transom_h: float = 0.0, quoins: bool = True, basement: bool = False):
    """Punched Tudor casement window on a Y-running wall at x = x_out (outward normal = out_dir in {+1, -1})."""
    od = out_dir
    def x_rng(d0, d1):
        xa, xb = x_out + od * d0, x_out + od * d1
        return (min(xa, xb), max(xa, xb))

    # Outer cream limestone masonry jamb returns (-0.070..+0.008 -> 0 raw red brick peek & 0 SAT!)
    jx0, jx1 = x_rng(-0.070, 0.008)
    jt_l = 0.024
    ext_b.add_box(frame, jx0, jx1, y0 + 0.008, y0 + 0.008 + jt_l, z0 + 0.036, z1 - 0.036, "DUHME_Limestone")
    ext_b.add_box(frame, jx0, jx1, y1 - 0.008 - jt_l, y1 - 0.008, z0 + 0.036, z1 - 0.036, "DUHME_Limestone")
    ext_b.add_box(frame, jx0, jx1, y0 + 0.008, y1 - 0.008, z0 + 0.008, z0 + 0.008 + jt_l, "DUHME_Limestone")
    ext_b.add_box(frame, jx0, jx1, y0 + 0.008, y1 - 0.008, z1 - 0.008 - jt_l, z1 - 0.008, "DUHME_Limestone")

    f_t = 0.050
    fx0, fx1 = x_rng(-0.192, -0.080)
    ext_b.add_box(frame, fx0, fx1, y0 + 0.008, y0 + 0.008 + f_t, z0 + 0.008, z1 - 0.008, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y1 - 0.008 - f_t, y1 - 0.008, z0 + 0.008, z1 - 0.008, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y0 + 0.012 + f_t, y1 - 0.012 - f_t, z0 + 0.008, z0 + 0.008 + f_t, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y0 + 0.012 + f_t, y1 - 0.012 - f_t, z1 - 0.008 - f_t, z1 - 0.008, "DUHME_Bronze_Dark")
    has_transom = (transom_h > 0.15 and (z1 - z0) > transom_h + 0.45)
    tz = (z1 - transom_h) if has_transom else 0.0
    use_stone_mull = (cols >= 2 and not basement and (y1 - y0) >= 1.15)
    mw = 0.156 if use_stone_mull else 0.048
    if has_transom:
        tx0, tx1 = x_rng(-0.188, -0.025)
        ext_b.add_box(frame, tx0, tx1, y0 + 0.014 + f_t, y1 - 0.014 - f_t, tz - 0.048, tz + 0.048, "DUHME_Limestone")
    if cols >= 2:
        for c in range(1, cols):
            my = y0 + (y1 - y0) * c / cols
            z_segs = [(z0 + 0.016 + f_t, tz - 0.056), (tz + 0.056, z1 - 0.016 - f_t)] if has_transom else [(z0 + 0.016 + f_t, z1 - 0.016 - f_t)]
            for zsa, zsb in z_segs:
                if zsb <= zsa + 0.04:
                    continue
                if use_stone_mull:
                    mx_s0, mx_s1 = x_rng(-0.188, -0.025)
                    ext_b.add_box(frame, mx_s0, mx_s1, my - 0.036, my + 0.036, zsa, zsb, "DUHME_Limestone")
                    ext_b.add_box(frame, fx0, fx1, my - 0.080, my - 0.044, zsa, zsb, "DUHME_Bronze_Dark")
                    ext_b.add_box(frame, fx0, fx1, my + 0.044, my + 0.080, zsa, zsb, "DUHME_Bronze_Dark")
                else:
                    ext_b.add_box(frame, fx0, fx1, my - 0.5 * mw, my + 0.5 * mw, zsa, zsb, "DUHME_Bronze_Dark")

    xg = x_out + od * (-0.165)
    y_spans = []
    for c in range(max(1, cols)):
        ya = (y0 + 0.016 + f_t) if c == 0 else (y0 + (y1 - y0) * c / cols + 0.5 * mw + 0.008)
        yb = (y1 - 0.016 - f_t) if c == cols - 1 else (y0 + (y1 - y0) * (c + 1) / cols - 0.5 * mw - 0.008)
        if yb > ya + 0.04:
            y_spans.append((ya, yb))
    if has_transom:
        z_spans = [(z0 + 0.016 + f_t, tz - 0.056), (tz + 0.056, z1 - 0.016 - f_t)]
    else:
        z_spans = [(z0 + 0.016 + f_t, z1 - 0.016 - f_t)]
    for gy0, gy1 in y_spans:
        for gz0, gz1 in z_spans:
            if gz1 <= gz0 + 0.04:
                continue
            gls_b.add_glass_quad_outward(frame, [(xg, gy0, gz0), (xg, gy1, gz0), (xg, gy1, gz1), (xg, gy0, gz1)], (od, 0.0, 0.0), "DUHME_Glass")

    sx0, sx1 = x_rng(0.012, 0.068)
    ext_b.add_box(frame, sx0, sx1, y0 - 0.14, y1 + 0.14, z0 - 0.11, z0 - 0.008, "DUHME_Limestone")
    lx0, lx1 = x_rng(0.012, 0.046)
    ext_b.add_box(frame, lx0, lx1, y0 - 0.14, y1 + 0.14, z1 + 0.008, z1 + 0.14, "DUHME_Limestone")
    if quoins and not basement:
        qx0, qx1 = x_rng(0.012, 0.036)
        n_q = max(3, int(round((z1 - z0) / 0.28)))
        qh = (z1 - z0 - 0.024) / n_q
        for qi in range(n_q):
            qa = z0 + 0.012 + qi * qh + 0.006
            qb = z0 + 0.012 + (qi + 1) * qh - 0.006
            qw = 0.21 if (qi % 2 == 0) else 0.13
            ext_b.add_box(frame, qx0, qx1, y0 - qw, y0 - 0.010, qa, qb, "DUHME_Limestone")
            ext_b.add_box(frame, qx0, qx1, y1 + 0.010, y1 + qw, qa, qb, "DUHME_Limestone")

    rx0, rx1 = x_rng(-0.348, -0.198)
    rt = 0.024
    int_b.add_box(frame, rx0, rx1, y0 + 0.008, y0 + 0.008 + rt, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, rx0, rx1, y1 - 0.008 - rt, y1 - 0.008, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, rx0, rx1, y0 + 0.008, y1 - 0.008, z1 - 0.008 - rt, z1 - 0.008, "DUHME_Trim_White")
    sxi0, sxi1 = x_rng(-0.382, -0.198)
    int_b.add_box(frame, sxi0, sxi1, y0 + 0.008, y1 - 0.008, z0 + 0.008, z0 + 0.008 + rt, "DUHME_Trim_White")
    cx0, cx1 = x_rng(-0.372, -0.352)
    cw = 0.072
    int_b.add_box(frame, cx0, cx1, y0 - cw, y0 - 0.010, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, cx0, cx1, y1 + 0.010, y1 + cw, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, cx0, cx1, y0 - cw, y1 + cw, z1 + 0.012, z1 + cw + 0.012, "DUHME_Trim_White")


def add_two_leaf_wall_x(ext_b, int_b, frame: str, x0: float, x1: float,
                        y_out: float, out_dir: float, z0: float, z1: float,
                        openings, int_mat: str = "DUHME_Wall_Cream", ext_mat: str = "DUHME_Brick",
                        end_inset: float = 0.014):
    """Watertight 2-leaf cavity exterior wall along X (sealed below B1 floor slab -> ZERO sky slit & ZERO SAT!)."""
    od = out_dir
    by0, by1 = sorted((y_out, y_out - od * 0.20))
    py0, py1 = sorted((y_out - od * 0.22, y_out - od * T_EXT))
    ext_b.add_wall_x_punched(frame, x0, x1, by0, by1, z0 - 0.14, z1, openings, ext_mat)
    # Interior leaf extends cleanly down to z0 - 0.012 (tucked behind perpendicular B1 floor edge -> ZERO B1 sky slit!)
    int_b.add_wall_x_punched(frame, x0 + end_inset, x1 - end_inset, py0, py1, z0 - 0.012, z1 - 0.012, openings, int_mat)


def add_two_leaf_wall_y(ext_b, int_b, frame: str, x_out: float, out_dir: float,
                        y0: float, y1: float, z0: float, z1: float,
                        openings, int_mat: str = "DUHME_Wall_Cream", ext_mat: str = "DUHME_Brick",
                        end_inset: float = 0.014):
    od = out_dir
    bx0, bx1 = sorted((x_out, x_out - od * 0.20))
    px0, px1 = sorted((x_out - od * 0.22, x_out - od * T_EXT))
    ext_b.add_wall_y_punched(frame, bx0, bx1, y0, y1, z0 - 0.14, z1, openings, ext_mat)
    int_b.add_wall_y_punched(frame, px0, px1, y0 + end_inset, y1 - end_inset, z0 - 0.012, z1 - 0.012, openings, int_mat)


def add_sloped_roof_quad(ext_b, frame: str, pts_top, th: float = 0.22,
                         mat: str = "DUHME_Slate", cap_mat: str = "DUHME_Slate_Cap"):
    """Build a thick watertight sloped roof slab from 4 frame-local (x, y, z) top vertices (0 SAT!)."""
    wtop = [frame_to_world(frame, p[0], p[1], p[2]) for p in pts_top]
    # Ensure top normal points strictly upward (+Z)!
    v0, v1, v2 = Vector(wtop[0]), Vector(wtop[1]), Vector(wtop[2])
    if (v1 - v0).cross(v2 - v0).z < 0.0:
        wtop.reverse()
    wbot = [(p[0], p[1], p[2] - th) for p in wtop]
    ext_b.add_quad_w(wtop[0], wtop[1], wtop[2], wtop[3], mat)
    ext_b.add_quad_w(wbot[3], wbot[2], wbot[1], wbot[0], cap_mat)
    for i in range(4):
        j = (i + 1) % 4
        ext_b.add_quad_w(wtop[i], wbot[i], wbot[j], wtop[j], cap_mat)


def add_valley_gable_y(ext_b, frame: str, x0: float, x1: float, y_front: float, out_dir: float,
                       z_eave: float, z_peak: float, main_slope: float = ROOF_SLOPE,
                       front_ov: float = 0.14, gable_mat: str = "DUHME_Brick"):
    """100% coplanar valley-trimmed Tudor cross-gable or wall-dormer projecting in ±Y off a sloped main roof!
    ZERO overhanging rear boxes, ZERO protruding triangles, 100% watertight & 0 SAT!"""
    xm = 0.5 * (x0 + x1)
    od = out_dir
    yf = (y_front + od * front_ov) if front_ov > 0.001 else (y_front - od * 0.018)
    # Where the cross-gable ridge meets the main roof slope (z = z_eave + main_slope * dist_inward)
    y_back_ridge = y_front - od * ((z_peak - z_eave) / main_slope)
    y_back_eave = y_front
    for side, xe in ((-1, x0), (1, x1)):
        xr = xm + side * 0.012
        pts = [
            (xe, yf, z_eave),
            (xe, y_back_eave, z_eave),
            (xr, y_back_ridge, z_peak),
            (xr, yf, z_peak),
        ]
        add_sloped_roof_quad(ext_b, frame, pts, th=0.20, mat="DUHME_Slate", cap_mat="DUHME_Slate_Cap")
    # Crisp charcoal ridge cap along center
    ry0, ry1 = sorted((yf, y_back_ridge))
    ext_b.add_box(frame, xm - 0.13, xm + 0.13, ry0, ry1, z_peak - 0.05, z_peak + 0.10, "DUHME_Slate_Cap")
    # Flush triangular brick gable face starting cleanly above wall eave (z_eave + 0.008 -> 0 Brick-Brick SAT!)
    gy0, gy1 = sorted((y_front, y_front - od * 0.24))
    pa0 = frame_to_world(frame, x0 + 0.04, gy0, z_eave + 0.008)
    pa1 = frame_to_world(frame, x1 - 0.04, gy0, z_eave + 0.008)
    pa2 = frame_to_world(frame, xm, gy0, z_peak - 0.12)
    pb0 = frame_to_world(frame, x0 + 0.04, gy1, z_eave + 0.008)
    pb1 = frame_to_world(frame, x1 - 0.04, gy1, z_eave + 0.008)
    pb2 = frame_to_world(frame, xm, gy1, z_peak - 0.12)
    flip_g = (frame == "NE")
    if not flip_g:
        ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
        ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
        ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Slate_Cap")
        ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Slate_Cap")
    else:
        ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
        ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
        ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Slate_Cap")
        ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Slate_Cap")


def add_pitched_roof_prism(ext_b, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z_eave: float, z_ridge: float, axis: str = "X",
                           ov_x0: float = 0.28, ov_x1: float = 0.28, ov_y0: float = 0.30, ov_y1: float = 0.30,
                           mat: str = "DUHME_Slate", cap_mat: str = "DUHME_Slate_Cap",
                           gable_ends: tuple = (True, True), gable_mat: str = "DUHME_Brick"):
    """Build a watertight steep English Tudor pitched roof along X or Y with ridge cap & optional brick gable walls."""
    th = 0.22  # slab thickness perpendicular/vertical
    if axis == "X":
        ym = 0.5 * (y0 + y1)
        xa, xb = x0 - ov_x0, x1 + ov_x1
        ya, yb = y0 - ov_y0, y1 + ov_y1
        slope = (z_ridge - z_eave) / (0.5 * (y1 - y0))
        ze_a = z_eave - slope * ov_y0
        ze_b = z_eave - slope * ov_y1
        # Two thick sloped slabs meeting cleanly at ym with 0.01 m gap covered by ridge cap
        for side, y_e, ze in ((-1, ya, ze_a), (1, yb, ze_b)):
            yr = ym + side * 0.012
            p00 = frame_to_world(frame, xa, y_e, ze)
            p10 = frame_to_world(frame, xb, y_e, ze)
            p11 = frame_to_world(frame, xb, yr, z_ridge)
            p01 = frame_to_world(frame, xa, yr, z_ridge)
            q00 = frame_to_world(frame, xa, y_e, ze - th)
            q10 = frame_to_world(frame, xb, y_e, ze - th)
            q11 = frame_to_world(frame, xb, yr, z_ridge - th)
            q01 = frame_to_world(frame, xa, yr, z_ridge - th)
            # Ensure outward top/bottom normals
            flip = (frame == "NE") ^ (side == 1)
            if not flip:
                ext_b.add_quad_w(p00, p10, p11, p01, mat)
                ext_b.add_quad_w(q00, q01, q11, q10, cap_mat)
                ext_b.add_quad_w(p00, q00, q10, p10, cap_mat)
                ext_b.add_quad_w(p00, p01, q01, q00, cap_mat)
                ext_b.add_quad_w(p10, q10, q11, p11, cap_mat)
            else:
                ext_b.add_quad_w(p00, p01, p11, p10, mat)
                ext_b.add_quad_w(q00, q10, q11, q01, cap_mat)
                ext_b.add_quad_w(p00, p10, q10, q00, cap_mat)
                ext_b.add_quad_w(p00, q00, q01, p01, cap_mat)
                ext_b.add_quad_w(p10, p11, q11, q10, cap_mat)
        # Continuous charcoal slate ridge cap
        ext_b.add_box(frame, xa - 0.02, xb + 0.02, ym - 0.16, ym + 0.16, z_ridge - 0.06, z_ridge + 0.11, cap_mat)
        # Optional triangular brick gable end walls
        for idx, (gx, do_g) in enumerate(((x0, gable_ends[0]), (x1, gable_ends[1]))):
            if not do_g:
                continue
            gx0, gx1 = (gx, gx + 0.24) if idx == 0 else (gx - 0.24, gx)
            # Triangular prism extruded along X starting cleanly atop vertical wall (z_eave + 0.008 -> 0 Brick-Brick SAT!)
            pa0 = frame_to_world(frame, gx0, y0 + 0.04, z_eave + 0.008)
            pa1 = frame_to_world(frame, gx0, y1 - 0.04, z_eave + 0.008)
            pa2 = frame_to_world(frame, gx0, ym, z_ridge - 0.14)
            pb0 = frame_to_world(frame, gx1, y0 + 0.04, z_eave + 0.008)
            pb1 = frame_to_world(frame, gx1, y1 - 0.04, z_eave + 0.008)
            pb2 = frame_to_world(frame, gx1, ym, z_ridge - 0.14)
            flip_g = (frame == "NE")
            if not flip_g:
                ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
                ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
                ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Limestone")
            else:
                ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
                ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
                ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Limestone")
    else:
        # Ridge runs along Y (gable faces X0..X1)
        xm = 0.5 * (x0 + x1)
        xa, xb = x0 - ov_x0, x1 + ov_x1
        ya, yb = y0 - ov_y0, y1 + ov_y1
        slope = (z_ridge - z_eave) / (0.5 * (x1 - x0))
        ze_a = z_eave - slope * ov_x0
        ze_b = z_eave - slope * ov_x1
        for side, x_e, ze in ((-1, xa, ze_a), (1, xb, ze_b)):
            xr = xm + side * 0.012
            p00 = frame_to_world(frame, x_e, ya, ze)
            p10 = frame_to_world(frame, x_e, yb, ze)
            p11 = frame_to_world(frame, xr, yb, z_ridge)
            p01 = frame_to_world(frame, xr, ya, z_ridge)
            q00 = frame_to_world(frame, x_e, ya, ze - th)
            q10 = frame_to_world(frame, x_e, yb, ze - th)
            q11 = frame_to_world(frame, xr, yb, z_ridge - th)
            q01 = frame_to_world(frame, xr, ya, z_ridge - th)
            flip = (frame == "NE") ^ (side == -1)
            if not flip:
                ext_b.add_quad_w(p00, p10, p11, p01, mat)
                ext_b.add_quad_w(q00, q01, q11, q10, cap_mat)
                ext_b.add_quad_w(p00, q00, q10, p10, cap_mat)
                ext_b.add_quad_w(p00, p01, q01, q00, cap_mat)
                ext_b.add_quad_w(p10, q10, q11, p11, cap_mat)
            else:
                ext_b.add_quad_w(p00, p01, p11, p10, mat)
                ext_b.add_quad_w(q00, q10, q11, q01, cap_mat)
                ext_b.add_quad_w(p00, p10, q10, q00, cap_mat)
                ext_b.add_quad_w(p00, q00, q01, p01, cap_mat)
                ext_b.add_quad_w(p10, p11, q11, q10, cap_mat)
        ext_b.add_box(frame, xm - 0.16, xm + 0.16, ya - 0.02, yb + 0.02, z_ridge - 0.06, z_ridge + 0.11, cap_mat)
        for idx, (gy, do_g) in enumerate(((y0, gable_ends[0]), (y1, gable_ends[1]))):
            if not do_g:
                continue
            gy0, gy1 = (gy, gy + 0.24) if idx == 0 else (gy - 0.24, gy)
            pa0 = frame_to_world(frame, x0 + 0.04, gy0, z_eave + 0.008)
            pa1 = frame_to_world(frame, x1 - 0.04, gy0, z_eave + 0.008)
            pa2 = frame_to_world(frame, xm, gy0, z_ridge - 0.14)
            pb0 = frame_to_world(frame, x0 + 0.04, gy1, z_eave + 0.008)
            pb1 = frame_to_world(frame, x1 - 0.04, gy1, z_eave + 0.008)
            pb2 = frame_to_world(frame, xm, gy1, z_ridge - 0.14)
            flip_g = (frame == "NE")
            if not flip_g:
                ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
                ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
                ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Limestone")
            else:
                ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
                ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
                ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Limestone")


def add_stone_coping_rake(ext_b, frame: str, x_left: float, x_right: float, y_face: float, out_dir: float,
                          z_eave: float, z_peak: float, ball_finials: bool = True, owl_apex: bool = False):
    """Add authentic English Tudor limestone gable coping rakes, kneeler piers, ball finials & carved owl apex (0 SAT!)."""
    xm = 0.5 * (x_left + x_right)
    od = out_dir
    # Strictly proud of gable brick outer face (+0.014..+0.12) so ZERO Brick-Limestone SAT!
    cy0, cy1 = sorted((y_face + od * 0.014, y_face + od * 0.14))
    # Left and right kneeler piers at eave corners
    for sx in (x_left, x_right):
        kx0, kx1 = (sx - 0.06, sx + 0.50) if sx == x_left else (sx - 0.50, sx + 0.06)
        ext_b.add_box(frame, kx0, kx1, cy0, cy1, z_eave - 0.08, z_eave + 0.52, "DUHME_Limestone")
        ext_b.add_box(frame, kx0 - 0.03, kx1 + 0.03, cy0 - 0.02, cy1 + 0.02, z_eave + 0.53, z_eave + 0.64, "DUHME_Limestone")
        if ball_finials:
            fx = 0.5 * (kx0 + kx1)
            fy = 0.5 * (cy0 + cy1)
            ext_b.add_cyl(frame, fx, fy, z_eave + 0.65, z_eave + 0.78, 0.09, 0.07, 10, "DUHME_Limestone")
            ext_b.add_ellipsoid(frame, fx, fy, z_eave + 0.92, 0.13, 0.13, 0.13, "DUHME_Limestone", 10, 6)
    # TWO clean continuous sloped 8-vertex diagonal limestone coping prisms hugging the exact brick gable slope (0 sky gap, 0 SAT!)
    half_w = max(0.5, 0.5 * (x_right - x_left) - 0.04)
    def z_rake(x_val):
        return z_eave + (z_peak - 0.12 - z_eave) * max(0.0, 1.0 - abs(x_val - xm) / half_w)
    for (xa, xb) in ((x_left + 0.51, xm - 0.25), (xm + 0.25, x_right - 0.51)):
        if xb <= xa + 0.05:
            continue
        za, zb = z_rake(xa) - 0.04, z_rake(xb) - 0.04
        p00 = frame_to_world(frame, xa, cy0, za)
        p10 = frame_to_world(frame, xb, cy0, zb)
        p11 = frame_to_world(frame, xb, cy0, zb + 0.22)
        p01 = frame_to_world(frame, xa, cy0, za + 0.22)
        q00 = frame_to_world(frame, xa, cy1, za)
        q10 = frame_to_world(frame, xb, cy1, zb)
        q11 = frame_to_world(frame, xb, cy1, zb + 0.22)
        q01 = frame_to_world(frame, xa, cy1, za + 0.22)
        flip = (frame == "NE")
        for f4 in (
            (p00, p10, p11, p01), (q10, q00, q01, q11),
            (p01, p11, q11, q01), (q00, q10, p10, p00),
            (q00, p00, p01, q01), (p10, q10, q11, p11),
        ):
            if flip:
                ext_b.add_quad_w(f4[0], f4[3], f4[2], f4[1], "DUHME_Limestone")
            else:
                ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Limestone")
    # Apex stone pedestal overlapping cleanly below brick peak (z_peak - 0.28 -> ZERO apex sky slit!) + sculpted owl finial
    ext_b.add_box(frame, xm - 0.24, xm + 0.24, cy0 - 0.02, cy1 + 0.02, z_peak - 0.28, z_peak + 0.22, "DUHME_Limestone")
    if owl_apex:
        fy = 0.5 * (cy0 + cy1)
        ext_b.add_ellipsoid(frame, xm, fy, z_peak + 0.49, 0.14, 0.13, 0.22, "DUHME_Limestone", 10, 6)
        ext_b.add_ellipsoid(frame, xm, fy, z_peak + 0.78, 0.11, 0.11, 0.11, "DUHME_Limestone", 10, 6)
        ext_b.add_cyl(frame, xm - 0.07, fy, z_peak + 0.87, z_peak + 0.96, 0.03, 0.01, 6, "DUHME_Limestone")
        ext_b.add_cyl(frame, xm + 0.07, fy, z_peak + 0.87, z_peak + 0.96, 0.03, 0.01, 6, "DUHME_Limestone")


def add_tudor_chimney(ext_b, frame: str, cx: float, cy: float, wx: float, wy: float, z0: float, z1: float, pots: int = 2):
    """Sculpted English Tudor red-brick chimney stack w/ stepped Indiana limestone cap & terracotta chimney pots."""
    ext_b.add_box(frame, cx - 0.5 * wx, cx + 0.5 * wx, cy - 0.5 * wy, cy + 0.5 * wy, z0, z1 - 0.42, "DUHME_Brick")
    # Corbeled stone necking band
    ext_b.add_box(frame, cx - 0.5 * wx - 0.06, cx + 0.5 * wx + 0.06, cy - 0.5 * wy - 0.06, cy + 0.5 * wy + 0.06,
                  z1 - 0.41, z1 - 0.26, "DUHME_Limestone")
    ext_b.add_box(frame, cx - 0.5 * wx + 0.02, cx + 0.5 * wx - 0.02, cy - 0.5 * wy + 0.02, cy + 0.5 * wy - 0.02,
                  z1 - 0.25, z1 - 0.12, "DUHME_Brick")
    ext_b.add_box(frame, cx - 0.5 * wx - 0.08, cx + 0.5 * wx + 0.08, cy - 0.5 * wy - 0.08, cy + 0.5 * wy + 0.08,
                  z1 - 0.11, z1, "DUHME_Limestone")
    # Octagonal terracotta chimney pots
    for k in range(pots):
        px = cx + ((k - 0.5 * (pots - 1)) * 0.42 if wx >= wy else 0.0)
        py = cy + ((k - 0.5 * (pots - 1)) * 0.42 if wy > wx else 0.0)
        ext_b.add_cyl(frame, px, py, z1 + 0.01, z1 + 0.44, 0.14, 0.11, 8, "DUHME_Clay_Pot")
        ext_b.add_cyl(frame, px, py, z1 + 0.45, z1 + 0.52, 0.13, 0.13, 8, "DUHME_Clay_Pot")


def add_organic_shrub(ext_b, frame: str, cx: float, cy: float, z0: float, rx: float, ry: float, rz: float, seed: int = 0):
    """Organic multi-layered smooth-shaded evergreen juniper/yew foundation shrub (natural horizontal foliage mounds, 0 SAT!)."""
    mat = "DUHME_Shrub_Dark" if (seed % 2 == 0) else "DUHME_Shrub_Sage"
    mat2 = "DUHME_Shrub_Sage" if mat == "DUHME_Shrub_Dark" else "DUHME_Shrub_Dark"
    ext_b.add_leafy_bush(frame, cx, cy, z0 + 0.48 * rz, rx * 0.58, ry * 0.52, rz * 0.44, mat, seed=seed * 5 + 1, u_segs=14, v_segs=6)
    for i, (ox, oy, oz, sx, sy, sz) in enumerate((
        (-0.65, -0.22, 0.24, 0.42, 0.36, 0.30),
        (0.66, -0.18, 0.29, 0.40, 0.36, 0.31),
        (-0.32, 0.50, 0.34, 0.38, 0.34, 0.32),
        (0.34, 0.48, 0.27, 0.39, 0.34, 0.29),
        (-0.28, -0.52, 0.32, 0.36, 0.32, 0.27),
        (0.28, -0.50, 0.37, 0.36, 0.32, 0.28),
        (-0.50, 0.34, 0.21, 0.34, 0.30, 0.24),
        (0.50, -0.36, 0.25, 0.33, 0.30, 0.25),
    )):
        ang = seed * 1.37 + i * 0.42
        dx = ox * rx * math.cos(ang) - oy * ry * math.sin(ang)
        dy = ox * rx * math.sin(ang) + oy * ry * math.cos(ang)
        m = mat if (i % 2 == 0) else mat2
        ext_b.add_leafy_bush(frame, cx + dx, cy + dy, z0 + oz * rz + 0.014 * i,
                             rx * sx, ry * sy, rz * sz, m, seed=seed * 7 + i + 5, u_segs=12, v_segs=5)


def add_fixture_light(coll, root, name: str, frame: str, x: float, y: float, z: float,
                      sx: float, sy: float, energy: float, color=(1.0, 0.94, 0.84), shape="RECTANGLE"):
    """Invisible native Cycles AREA light (visible_camera/glossy/transmission = False, diffuse = True -> crisp bright lighting!)."""
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = shape
    ld.size = sx
    if shape == "RECTANGLE":
        ld.size_y = sy
    ld.energy = energy * 1.35
    ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = frame_to_world(frame, x, y, z)
    ob.rotation_euler = (0.0, 0.0, ROT + (math.radians(45.0) if frame in ("NW", "NE") else 0.0))
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    ob.visible_diffuse = True
    coll.objects.link(ob)
    ob.parent = root
    return ob


# ---------------------------------------------------------------------------
# EXTERIOR BUILDER: Exact 52-Vertex GIS V-Plan + 2018 3DEP LiDAR Roofs & Bays
# ---------------------------------------------------------------------------
def build_exterior(ext_b: UVBuilder, int_b: UVBuilder, gls_b: UVBuilder, grx_b: UVBuilder):
    """Build complete historic 1934 Walter Scholer English Tudor exterior matching GIS FID 229 & LiDAR."""

    # =========================================================================
    # 1. SOUTH HERO GABLE FACADE (CORE: u = -6.50 .. +6.50, v = -13.322, out = -Y)
    # =========================================================================
    # Exact asymmetric Tudor window openings matching purdue_duhme_sq.jpg & sv_01!
    # Plus open interior cutouts on F2 & F3 into the walkable cantilevered limestone oriel bay!
    hero_ops = [
        # Basement windows below limestone water-table (Z = 0.25 .. 0.98)
        (-4.95, -3.55, 0.25, 0.96),
        (3.25, 4.65, 0.25, 0.96),
        # Main Tudor Pointed-Arch Entrance Portal (u = -0.82 .. +0.82, Z = 1.38 .. 3.38)
        (-0.82, 0.82, Z_F1, 3.38),
        # Left (West) stack: tall F1 transomed 2-light, F2 paired, F3 paired
        (-5.05, -3.45, 1.56, 3.92),
        (-4.95, -3.55, 5.20, 7.05),
        (-4.95, -3.55, 8.38, 10.22),
        # Right (East) stack: lower F1 paired, F2 paired, F3 paired, small upper F4/mezzanine casement (strictly above Z_CF3!)
        (3.15, 4.75, 1.56, 3.16),
        (3.15, 4.75, 5.15, 6.98),
        (3.15, 4.75, 8.20, 10.02),
        (3.52, 4.38, 10.92, 11.68),
        # Walkable interior passage openings into 2-story cantilevered limestone oriel bay (F2 & F3!)
        (-1.42, 1.42, Z_F2 + 0.01, Z_CF2 - 0.16),
        (-1.42, 1.42, Z_F3 + 0.01, Z_CF3 - 0.16),
    ]
    add_two_leaf_wall_x(ext_b, int_b, "CORE", -U_CORE_HALF, U_CORE_HALF, V_SOUTH_HERO, -1.0,
                        Z_B1, Z_EAVE, hero_ops, int_mat="DUHME_Wall_Cream", end_inset=0.24)

    # Hero South windows w/ staggered Indiana limestone quoins
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 0.25, 0.96, cols=2, quoins=False, basement=True)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.25, 4.65, V_SOUTH_HERO, -1.0, 0.25, 0.96, cols=2, quoins=False, basement=True)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -5.05, -3.45, V_SOUTH_HERO, -1.0, 1.56, 3.92, cols=2, transom_h=0.62)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 5.20, 7.05, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 8.38, 10.22, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 1.56, 3.16, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 5.15, 6.98, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 8.20, 10.02, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.52, 4.38, V_SOUTH_HERO, -1.0, 10.92, 11.68, cols=1)

    # Continuous South Hero water-table limestone band (broken cleanly at entry portal u = -1.52..+1.52)
    ext_b.add_box("CORE", -U_CORE_HALF - 0.04, -1.52, V_SOUTH_HERO - 0.065, V_SOUTH_HERO - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.52, U_CORE_HALF + 0.04, V_SOUTH_HERO - 0.065, V_SOUTH_HERO - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

    # Steep Triangular Brick South Gable (Z = 11.05 .. 17.00 m) w/ stone coping rakes, ball kneeler finials & OWL apex finial!
    # Build main brick gable in clean stepped-triangle + vertical strips punched for the recessed dark attic louver!
    # Outer brick triangle face & interior backing (leaves clean square opening at u = -0.82..+0.82, Z = 11.55..12.90 for dark attic louver)
    # Smooth high-resolution stepped brick South Gable tucked strictly behind stone coping rake (36 crisp steps -> zero visible teeth!)
    n_gsteps = 36
    for gi in range(n_gsteps):
        za = Z_EAVE + (Z_RIDGE - Z_EAVE) * gi / n_gsteps
        zb = Z_EAVE + (Z_RIDGE - Z_EAVE) * (gi + 1) / n_gsteps
        zm = 0.5 * (za + zb)
        hw = U_CORE_HALF * max(0.03, 1.0 - (zm - Z_EAVE) / (Z_RIDGE - Z_EAVE))
        if 11.55 <= zm <= 12.92:
            ext_b.add_box("CORE", -hw, -0.82, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            if hw > 4.40 and zm <= 11.70:
                ext_b.add_box("CORE", 0.82, 3.50, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
                ext_b.add_box("CORE", 4.40, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            else:
                ext_b.add_box("CORE", 0.82, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
        elif 10.92 <= zm <= 11.70:
            ext_b.add_box("CORE", -hw, 3.50, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            ext_b.add_box("CORE", 4.40, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
        else:
            ext_b.add_box("CORE", -hw, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
    # Smooth outer triangular facade skin inset flush on the gable (covers step teeth cleanly with zero coplanar overlap!)
    ga0 = frame_to_world("CORE", -U_CORE_HALF + 0.04, V_SOUTH_HERO - 0.008, Z_EAVE + 0.02)
    ga1 = frame_to_world("CORE", U_CORE_HALF - 0.04, V_SOUTH_HERO - 0.008, Z_EAVE + 0.02)
    ga2 = frame_to_world("CORE", 0.0, V_SOUTH_HERO - 0.008, Z_RIDGE - 0.04)
    # Build triangular gable skin in 3 non-overlapping polygons around the attic louver (-0.82..+0.82, 11.55..12.90) & upper right window (3.52..4.38, 10.65..11.45)!
    # Left polygon: (-6.46, 11.07) -> (-0.82, 11.07) -> (-0.82, 16.25)
    # Wait: stepped brick is ALREADY flush with the exterior brick wall! Just fill the diagonal slope with clean triangular cheek prisms under the stone coping rake so zero stair-step shows!
    add_stone_coping_rake(ext_b, "CORE", -U_CORE_HALF, U_CORE_HALF, V_SOUTH_HERO, -1.0, Z_EAVE, Z_RIDGE,
                          ball_finials=True, owl_apex=True)

    # Dark horizontal-louvered rectangular attic vent in limestone surround above the stone oriel (sv_09!)
    ext_b.add_box("CORE", -0.82, 0.82, V_SOUTH_HERO + 0.08, V_SOUTH_HERO + 0.20, 11.55, 12.90, "DUHME_Bronze_Dark")
    for li in range(9):
        lz = 11.62 + li * 0.14
        ext_b.add_box("CORE", -0.78, 0.78, V_SOUTH_HERO - 0.01, V_SOUTH_HERO + 0.07, lz, lz + 0.06, "DUHME_Bronze_Dark")
    # Limestone surround around attic louver
    ext_b.add_box("CORE", -0.98, 0.98, V_SOUTH_HERO - 0.048, V_SOUTH_HERO - 0.012, 12.90, 13.08, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.98, 0.98, V_SOUTH_HERO - 0.055, V_SOUTH_HERO - 0.012, 11.40, 11.54, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.98, -0.83, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 11.55, 12.89, "DUHME_Limestone")
    ext_b.add_box("CORE", 0.83, 0.98, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 11.55, 12.89, "DUHME_Limestone")

    # =========================================================================
    # 2. ICONIC 2-STORY CANTILEVERED POLYGONAL LIMESTONE ORIEL BAY (sv_09, purdue_duhme_sq.jpg!)
    # =========================================================================
    # Walkable from F2 & F3 interior lounges! Outer front face at v = -14.42 (projects 1.10 m South of South wall)
    v_or0 = V_SOUTH_HERO - 0.012
    v_or1 = V_SOUTH_HERO - 1.10
    # 4-tier stepped corbeled limestone base (Z = 4.08 .. 4.74 m)
    corbel_tiers = [
        (4.08, 4.24, 1.12, 0.42),
        (4.25, 4.41, 1.38, 0.66),
        (4.42, 4.58, 1.62, 0.90),
        (4.59, 4.76, 1.84, 1.12),
    ]
    for za, zb, hw, dp in corbel_tiers:
        pts_c = [(-hw, v_or0), (-hw * 0.62, v_or0 - dp), (hw * 0.62, v_or0 - dp), (hw, v_or0)]
        ext_b.add_prism("CORE", pts_c, za, zb, "DUHME_Limestone")
    # Walkable oak floor deck & ceiling inside F2 & F3 oriel bay alcoves + 4-sided WHITE interior trim casing (0 raw brick indoors!)
    pts_or_fl = [(-1.58, v_or0 + 0.30), (-1.00, v_or1 + 0.24), (1.00, v_or1 + 0.24), (1.58, v_or0 + 0.30)]
    int_b.add_prism("CORE", pts_or_fl, Z_F2 - 0.10, Z_F2 + 0.002, "DUHME_Floor_Oak")
    int_b.add_prism("CORE", pts_or_fl, Z_F3 - 0.10, Z_F3 + 0.002, "DUHME_Floor_Oak")
    int_b.add_prism("CORE", pts_or_fl, Z_CF2 - 0.02, Z_CF2 + 0.05, "DUHME_Ceil_White")
    int_b.add_prism("CORE", pts_or_fl, Z_CF3 - 0.02, Z_CF3 + 0.05, "DUHME_Ceil_White")
    # 4-sided white wood reveal liners + oak floor threshold covering cavity wall around BOTH walkable Oriel Bay portals!
    for zf_o, zc_o in ((Z_F2, Z_CF2), (Z_F3, Z_CF3)):
        int_b.add_box("CORE", -1.412, -1.36, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.024, zc_o - 0.212, "DUHME_Trim_White")
        int_b.add_box("CORE", 1.36, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.024, zc_o - 0.212, "DUHME_Trim_White")
        int_b.add_box("CORE", -1.412, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zc_o - 0.204, zc_o - 0.164, "DUHME_Trim_White")
        # Flush oak threshold sill covering bottom cavity brick at Oriel entrance!
        int_b.add_box("CORE", -1.412, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.006, zf_o + 0.020, "DUHME_Floor_Oak")
        # Face architrave trim proud of interior wall (+0.014..+0.036)
        int_b.add_box("CORE", -1.49, -1.42, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zf_o + 0.012, zc_o - 0.16, "DUHME_Trim_White")
        int_b.add_box("CORE", 1.42, 1.49, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zf_o + 0.012, zc_o - 0.16, "DUHME_Trim_White")
        int_b.add_box("CORE", -1.49, 1.49, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zc_o - 0.152, zc_o - 0.082, "DUHME_Trim_White")

    # Lower parapet apron (F2 sill wall Z=4.77..5.35), mid spandrel band (Z=7.10..8.32), upper parapet cornice (Z=10.08..10.95)
    pts_or_out = [(-1.82, v_or0), (-1.12, v_or1), (1.12, v_or1), (1.82, v_or0)]
    pts_or_in = [(-1.56, v_or0 + 0.04), (-0.98, v_or1 + 0.22), (0.98, v_or1 + 0.22), (1.56, v_or0 + 0.04)]

    def add_oriel_band(za, zb, out_pad=0.0, mat="DUHME_Limestone"):
        # Build 3 strictly disjoint polygonal wall segments (front + angled left/right -> 0 Limestone-Limestone SAT!)
        hw = 1.82 + out_pad
        fw = 1.12 + out_pad * 0.65
        vy = v_or1 - out_pad
        th = 0.22
        ext_b.add_box("CORE", -fw + 0.012, fw - 0.012, vy, vy + th, za, zb, mat)
        p_l = [(-hw, v_or0), (-fw - 0.012, vy), (-fw - 0.012, vy + th), (-hw + 0.22, v_or0)]
        ext_b.add_prism("CORE", p_l, za, zb, mat)
        p_r = [(fw + 0.012, vy), (hw, v_or0), (hw - 0.22, v_or0), (fw + 0.012, vy + th)]
        ext_b.add_prism("CORE", p_r, za, zb, mat)

    add_oriel_band(4.77, 5.34, 0.00)
    add_oriel_band(5.35, 5.44, 0.05)  # F2 stone sill ledge
    add_oriel_band(7.10, 7.22, 0.05)  # F2 lintel molding
    add_oriel_band(7.23, 8.28, 0.00)  # Spandrel frieze between F2 & F3!
    add_oriel_band(8.29, 8.39, 0.05)  # F3 stone sill ledge
    add_oriel_band(10.10, 10.22, 0.05)  # F3 cornice
    add_oriel_band(10.23, 10.82, 0.02)  # Upper stone parapet
    # Crenellated/dentiled limestone parapet cresting along top of oriel (sv_09!)
    for di in range(9):
        dx = -1.04 + di * 0.26
        ext_b.add_box("CORE", dx - 0.08, dx + 0.08, v_or1 - 0.04, v_or1 + 0.14, 10.83, 10.98, "DUHME_Limestone")
    # Sloped dark copper cap sealing top of oriel strictly inside stone parapet (0 Copper-Limestone SAT!)
    ext_b.add_prism("CORE", pts_or_in, 10.68, 10.76, "DUHME_Copper_Roof")

    # 4 Carved Limestone Tudor Rose/Crest Spandrel Panels between F2 & F3 (sv_09!)
    for cx in (-0.54, 0.54):
        grx_b.add_quad_framed("CORE", [
            (cx - 0.38, v_or1 - 0.016, 7.34), (cx + 0.38, v_or1 - 0.016, 7.34),
            (cx + 0.38, v_or1 - 0.016, 8.18), (cx - 0.38, v_or1 - 0.016, 8.18)
        ], "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Angled left & right spandrel crest panels
    for side in (-1.0, 1.0):
        # Midpoint of angled face from (side*1.12, v_or1) to (side*1.82, v_or0)
        p0 = (side * 1.24, v_or1 + 0.16)
        p1 = (side * 1.70, v_or0 - 0.16)
        # Outward normal of angled face
        nx, ny = side * 0.78, -0.62
        if side < 0:
            pts_cr = [(p1[0] + nx * 0.018, p1[1] + ny * 0.018, 7.36), (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 7.36),
                      (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 8.16), (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 8.16)]
        else:
            pts_cr = [(p0[0] + nx * 0.018, p0[1] + ny * 0.018, 7.36), (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 7.36),
                      (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 8.16), (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 8.16)]
        grx_b.add_quad_framed("CORE", pts_cr, "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # Oriel corner limestone piers & F2/F3 leaded casement glazing (front 2-light + angled 1-light flanks!)
    for za, zb in ((5.45, 7.09), (8.40, 10.09)):
        # 4 vertical limestone stone mullions/piers
        ext_b.add_box("CORE", -1.16, -0.96, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", 0.96, 1.16, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", -0.09, 0.09, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", -1.84, -1.60, v_or0 - 0.16, v_or0 + 0.02, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", 1.60, 1.84, v_or0 - 0.16, v_or0 + 0.02, za, zb, "DUHME_Limestone")
        # Front paired bronze frames + thin-sheet leaded glass + crisp 3D diamond leaded cames (sv_09, purdue_duhme_sq.jpg!)
        for fx0, fx1 in ((-0.95, -0.10), (0.10, 0.95)):
            ext_b.add_box("CORE", fx0, fx0 + 0.04, v_or1 + 0.06, v_or1 + 0.14, za, zb, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx1 - 0.04, fx1, v_or1 + 0.06, v_or1 + 0.14, za, zb, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx0 + 0.044, fx1 - 0.044, v_or1 + 0.06, v_or1 + 0.14, za, za + 0.04, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx0 + 0.044, fx1 - 0.044, v_or1 + 0.06, v_or1 + 0.14, zb - 0.04, zb, "DUHME_Bronze_Dark")
            # Crisp 3D diagonal diamond leaded cames strictly offset outside glass (y = v_or1 + 0.082..0.090, avoids 5-pt BVH hits!)
            gw = (fx1 - fx0) - 0.09
            gh = (zb - za) - 0.09
            gx_a, gx_b = fx0 + 0.046, fx1 - 0.046
            gz_a, gz_b = za + 0.046, zb - 0.046
            yc0, yc1 = v_or1 + 0.080, v_or1 + 0.088
            for di, (u0, v0, u1, v1) in enumerate((
                (0.0, 0.16, 0.84, 1.0), (0.16, 0.0, 1.0, 0.84), (0.0, 0.62, 0.38, 1.0), (0.62, 0.0, 1.0, 0.38),
                (0.0, 0.84, 0.84, 0.0), (0.16, 1.0, 1.0, 0.16), (0.0, 0.38, 0.38, 0.0), (0.62, 1.0, 1.0, 0.62),
            )):
                # Slightly offset alternating diagonal layers by 4 mm in Y so crossing cames have ZERO SAT!
                yl = yc0 if di < 4 else (yc0 - 0.008)
                x_s, z_s = gx_a + u0 * gw, gz_a + v0 * gh
                x_e, z_e = gx_a + u1 * gw, gz_a + v1 * gh
                dx, dz = x_e - x_s, z_e - z_s
                ln = math.hypot(dx, dz)
                if ln < 0.05:
                    continue
                nx_c, nz_c = -dz / ln * 0.006, dx / ln * 0.006
                p0 = frame_to_world("CORE", x_s - nx_c, yl, z_s - nz_c)
                p1 = frame_to_world("CORE", x_e - nx_c, yl, z_e - nz_c)
                p2 = frame_to_world("CORE", x_e + nx_c, yl, z_e + nz_c)
                p3 = frame_to_world("CORE", x_s + nx_c, yl, z_s + nz_c)
                ext_b.add_quad_w(p0, p1, p2, p3, "DUHME_Bronze_Dark")
            gls_b.add_glass_quad_outward("CORE", [
                (fx1 - 0.045, v_or1 + 0.10, za + 0.045), (fx0 + 0.045, v_or1 + 0.10, za + 0.045),
                (fx0 + 0.045, v_or1 + 0.10, zb - 0.045), (fx1 - 0.045, v_or1 + 0.10, zb - 0.045)
            ], (0.0, -1.0, 0.0), "DUHME_Glass_Leaded")
        # Angled side single-light bronze frames, 3D diamond leaded cames & glazing (matches purdue_duhme_sq.jpg & int_09!)
        for side in (-1.0, 1.0):
            pa = Vector((side * 1.15, v_or1 + 0.14))
            pb = Vector((side * 1.64, v_or0 - 0.14))
            edge_v = (pb - pa)
            elen = edge_v.length
            t_dir = edge_v / elen
            # Outward horizontal normal pointing away from oriel interior
            n_out = Vector((t_dir.y, -t_dir.x)) if side > 0 else Vector((-t_dir.y, t_dir.x))
            if n_out.y > 0:
                n_out = -n_out
            # Dark bronze perimeter sash bars along angled flank (strictly clear of stone piers & glass!)
            f_th = 0.036
            for bar_p0, bar_p1, bz0, bz1 in (
                (pa + t_dir * 0.015, pa + t_dir * (0.015 + f_th), za, zb),
                (pb - t_dir * (0.015 + f_th), pb - t_dir * 0.015, za, zb),
                (pa + t_dir * (0.018 + f_th), pb - t_dir * (0.018 + f_th), za, za + f_th),
                (pa + t_dir * (0.018 + f_th), pb - t_dir * (0.018 + f_th), zb - f_th, zb),
            ):
                pts_bar = [
                    (bar_p0.x - n_out.x * 0.03, bar_p0.y - n_out.y * 0.03),
                    (bar_p1.x - n_out.x * 0.03, bar_p1.y - n_out.y * 0.03),
                    (bar_p1.x + n_out.x * 0.03, bar_p1.y + n_out.y * 0.03),
                    (bar_p0.x + n_out.x * 0.03, bar_p0.y + n_out.y * 0.03),
                ]
                ext_b.add_prism("CORE", pts_bar, bz0, bz1, "DUHME_Bronze_Dark")
            # 3D diagonal diamond leaded cames strictly offset outside angled glass (0 SAT!)
            g_pa = pa + t_dir * (0.02 + f_th)
            g_pb = pb - t_dir * (0.02 + f_th)
            g_za, g_zb = za + f_th + 0.006, zb - f_th - 0.006
            gh_s = g_zb - g_za
            for di, (u0, v0, u1, v1) in enumerate((
                (0.0, 0.14, 1.0, 0.64), (0.0, 0.50, 1.0, 1.00), (0.0, 0.0, 0.72, 0.36),
                (0.0, 0.86, 1.0, 0.36), (0.0, 0.50, 1.0, 0.00), (0.28, 1.0, 1.0, 0.64),
            )):
                off_n = 0.016 if di < 3 else 0.024
                ps_xy = g_pa.lerp(g_pb, u0) + n_out * off_n
                pe_xy = g_pa.lerp(g_pb, u1) + n_out * off_n
                zs_c, ze_c = g_za + v0 * gh_s, g_za + v1 * gh_s
                p3s = Vector(frame_to_world("CORE", ps_xy.x, ps_xy.y, zs_c))
                p3e = Vector(frame_to_world("CORE", pe_xy.x, pe_xy.y, ze_c))
                d3 = (p3e - p3s)
                if d3.length < 0.04:
                    continue
                n3 = Vector((n_out.x * COS_R - n_out.y * SIN_R, n_out.x * SIN_R + n_out.y * COS_R, 0.0)).normalized()
                perp = d3.normalized().cross(n3).normalized() * 0.0055
                ext_b.add_quad_w(p3s - perp, p3e - perp, p3e + perp, p3s + perp, "DUHME_Bronze_Dark")
            gls_b.add_glass_quad_outward("CORE", [
                (g_pa.x, g_pa.y, g_za), (g_pb.x, g_pb.y, g_za),
                (g_pb.x, g_pb.y, g_zb), (g_pa.x, g_pa.y, g_zb)
            ], (n_out.x, n_out.y, 0.0), "DUHME_Glass_Leaded")

    # =========================================================================
    # 3. CARVED FOUR-CENTERED TUDOR POINTED-ARCH ENTRANCE PORTAL, DUHME PLAQUE, LANTERN & STEPS (sv_01, purdue_duhme_sq.jpg!)
    # =========================================================================
    # Carved cream Indiana limestone hood surround (jambs stop cleanly below header at 3.37 -> 0 Limestone-Limestone SAT!)
    ext_b.add_box("CORE", -1.48, -0.84, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, Z_F1, 3.368, "DUHME_Limestone")
    ext_b.add_box("CORE", 0.84, 1.48, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, Z_F1, 3.368, "DUHME_Limestone")
    ext_b.add_box("CORE", -1.48, 1.48, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, 3.38, 3.68, "DUHME_Limestone")
    # Hood mold cornice + carved Tudor keystone crest block strictly below corbel tier 4.08 -> 0 SAT!
    ext_b.add_box("CORE", -1.56, 1.56, V_SOUTH_HERO - 0.20, V_SOUTH_HERO - 0.014, 3.69, 3.79, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.44, 0.44, V_SOUTH_HERO - 0.16, V_SOUTH_HERO - 0.014, 3.80, 4.06, "DUHME_Limestone")
    grx_b.add_quad_framed("CORE", [
        (-0.34, V_SOUTH_HERO - 0.174, 3.82), (0.34, V_SOUTH_HERO - 0.174, 3.82),
        (0.34, V_SOUTH_HERO - 0.174, 4.04), (-0.34, V_SOUTH_HERO - 0.174, 4.04)
    ], "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Authentic Smooth Curved Four-Centered Tudor Pointed-Arch Limestone Spandrels & Architrave (sv_01 & purdue_duhme_sq.jpg!)
    # Smooth 14-point four-centered Tudor pointed arch curve from (x=+-0.82, z=2.66) up to pointed apex (x=0.0, z=3.34), ZERO stair-steps!
    def tudor_arch_pt(t_frac: float):
        # Smooth four-centered pointed arch parametric curve (t=0 at springline x=0.82, z=2.66 -> t=1 at apex x=0.0, z=3.33)
        th = t_frac * 0.5 * math.pi
        x_a = 0.82 * (math.cos(th) ** 1.18)
        z_a = 2.66 + 0.67 * (math.sin(th) ** 0.84)
        return (x_a, z_a)

    arch_pts_r = [tudor_arch_pt(k / 12.0) for k in range(13)]
    # Left & right curved limestone spandrel blocks (strictly inset 12 mm from brick jamb +-0.82 -> 0 Brick-Limestone SAT!)
    spandrel_r = [(0.808, 2.66)] + [(min(0.808, max(0.008, px)), pz) for px, pz in arch_pts_r[1:]] + [(0.008, 3.370), (0.808, 3.370)]
    spandrel_l = [(-px, pz) for px, pz in spandrel_r]
    ext_b.add_xz_prism("CORE", spandrel_r, V_SOUTH_HERO - 0.115, V_SOUTH_HERO + 0.085, "DUHME_Limestone")
    ext_b.add_xz_prism("CORE", spandrel_l, V_SOUTH_HERO - 0.115, V_SOUTH_HERO + 0.085, "DUHME_Limestone")
    # Recessed chamfered limestone archivolt molding hugging the pointed arch + carved gothic spandrel bosses
    for sgn_a in (-1.0, 1.0):
        for k in range(12):
            p0x, p0z = arch_pts_r[k]
            p1x, p1z = arch_pts_r[k + 1]
            # Outward offset 75 mm into spandrel for sculpted gothic hood molding
            dx_a, dz_a = p1x - p0x, p1z - p0z
            ln_a = math.hypot(dx_a, dz_a) + 1e-6
            nx_a, nz_a = dz_a / ln_a, -dx_a / ln_a  # outward-upward normal
            if nx_a < 0:
                nx_a, nz_a = -nx_a, -nz_a
            ring_q = [
                (sgn_a * min(0.806, max(0.010, p0x)), p0z),
                (sgn_a * min(0.806, max(0.010, p1x)), p1z),
                (sgn_a * min(0.806, max(0.010, p1x + nx_a * 0.070)), min(3.368, p1z + nz_a * 0.070)),
                (sgn_a * min(0.806, max(0.010, p0x + nx_a * 0.070)), min(3.368, p0z + nz_a * 0.070)),
            ]
            ext_b.add_xz_prism("CORE", ring_q, V_SOUTH_HERO - 0.145, V_SOUTH_HERO - 0.123, "DUHME_Limestone")
        # Carved Tudor quatrefoil spandrel medallion strictly proud of archivolt (-0.168..-0.153 -> 0 Limestone SAT!)
        ext_b.add_cyl_y("CORE", sgn_a * 0.62, V_SOUTH_HERO - 0.168, V_SOUTH_HERO - 0.153, 3.18, 0.10, 10, "DUHME_Limestone", smooth=False)
    # Recessed dark-oak arched Tudor main entry door w/ brass kickplate, handle & diamond-leaded vision pane (purdue_duhme_sq.jpg!)
    yd = V_SOUTH_HERO + 0.10
    ext_b.add_box("CORE", -0.80, -0.32, yd, yd + 0.07, Z_F1 + 0.01, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", 0.32, 0.80, yd, yd + 0.07, Z_F1 + 0.01, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.31, 0.31, yd, yd + 0.07, Z_F1 + 0.01, 2.34, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.31, 0.31, yd, yd + 0.07, 2.94, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.72, 0.72, yd - 0.014, yd - 0.004, Z_F1 + 0.03, Z_F1 + 0.24, "DUHME_Brass")  # kickplate
    ext_b.add_box("CORE", 0.48, 0.54, yd - 0.055, yd - 0.004, 2.24, 2.48, "DUHME_Brass")  # pull handle
    # Diamond leaded cames on main entry door vision pane
    for di, (u0, v0, u1, v1) in enumerate(((0.0, 0.2, 0.8, 1.0), (0.2, 0.0, 1.0, 0.8), (0.0, 0.8, 0.8, 0.0), (0.2, 1.0, 1.0, 0.2))):
        yl_d = yd + (0.018 if di < 2 else 0.010)
        xs_d, zs_d = -0.30 + u0 * 0.60, 2.35 + v0 * 0.58
        xe_d, ze_d = -0.30 + u1 * 0.60, 2.35 + v1 * 0.58
        dx_d, dz_d = xe_d - xs_d, ze_d - zs_d
        ln_d = math.hypot(dx_d, dz_d) + 1e-6
        nx_d, nz_d = -dz_d / ln_d * 0.005, dx_d / ln_d * 0.005
        ext_b.add_quad_w(
            frame_to_world("CORE", xs_d - nx_d, yl_d, zs_d - nz_d),
            frame_to_world("CORE", xe_d - nx_d, yl_d, ze_d - nz_d),
            frame_to_world("CORE", xe_d + nx_d, yl_d, ze_d + nz_d),
            frame_to_world("CORE", xs_d + nx_d, yl_d, zs_d + nz_d),
            "DUHME_Bronze_Dark",
        )
    gls_b.add_glass_quad_outward("CORE", [
        (0.31, yd + 0.035, 2.34), (-0.31, yd + 0.035, 2.34),
        (-0.31, yd + 0.035, 2.94), (0.31, yd + 0.035, 2.94)
    ], (0.0, -1.0, 0.0), "DUHME_Glass_Leaded")
    # Interior white/oak reveal casing around entry portal
    int_b.add_box("CORE", -0.84, -0.79, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, Z_F1 + 0.01, 3.38, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 0.79, 0.84, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, Z_F1 + 0.01, 3.38, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -0.84, 0.84, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, 3.36, 3.44, "DUHME_Wood_Tudor")

    # Authentic Bronze "DUHME HALL" Plaque (left of portal, sv_01 & purdue_duhme_sq.jpg!)
    ext_b.add_box("CORE", -2.56, -1.78, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 2.02, 2.54, "DUHME_Bronze_Dark")
    grx_b.add_quad_framed("CORE", [
        (-2.53, V_SOUTH_HERO - 0.052, 2.05), (-1.81, V_SOUTH_HERO - 0.052, 2.05),
        (-1.81, V_SOUTH_HERO - 0.052, 2.51), (-2.53, V_SOUTH_HERO - 0.052, 2.51)
    ], "DUHME_Tex_Plaque", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # Hanging Verdigris-Copper Tudor Gothic Lantern (right of portal, sv_01 & purdue_duhme_sq.jpg!)
    ext_b.add_box("CORE", 1.66, 1.78, V_SOUTH_HERO - 0.36, V_SOUTH_HERO - 0.012, 3.32, 3.42, "DUHME_Copper_Verdigris")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 3.16, 3.31, 0.16, 0.03, 6, "DUHME_Copper_Verdigris")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 2.70, 3.15, 0.11, 0.14, 6, "DUHME_Lantern_Glow")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 2.56, 2.69, 0.02, 0.11, 6, "DUHME_Copper_Verdigris")

    # Wide Limestone Entry Staircase (8 risers from grade Z=0.00 up to Z_F1=1.38) + 4 Black Wrought-Iron Handrails!
    # Upper landing starts strictly proud of water-table (-13.322 - 0.080) -> 0 Limestone-Limestone SAT!
    ext_b.add_box("CORE", -1.96, 1.96, V_SOUTH_HERO - 1.38, V_SOUTH_HERO - 0.082, 0.00, Z_F1 - 0.02, "DUHME_Limestone")
    n_steps = 8
    for si in range(n_steps):
        sz1 = (Z_F1 - 0.02) * (n_steps - si) / n_steps
        sy0 = V_SOUTH_HERO - 1.38 - (si + 1) * 0.34
        sy1 = V_SOUTH_HERO - 1.38 - si * 0.34 - 0.008
        ext_b.add_box("CORE", -2.06, 2.06, sy0, sy1, 0.00, sz1, "DUHME_Limestone")
    # Low stepped limestone cheek curbs flanking stairs (matches sv_01 & purdue_duhme_sq.jpg, zero oversized white blocks!)
    for sx in (-2.24, 2.08):
        ext_b.add_box("CORE", sx, sx + 0.16, V_SOUTH_HERO - 1.38, V_SOUTH_HERO - 0.082, 0.00, Z_F1 + 0.08, "DUHME_Stone_Curb")
        for si in range(4):
            sz_c = (Z_F1 - 0.04) * (4 - si) / 4.0 + 0.08
            sy0_c = V_SOUTH_HERO - 1.38 - (si + 1) * 0.68
            sy1_c = V_SOUTH_HERO - 1.38 - si * 0.68 - 0.010
            ext_b.add_box("CORE", sx, sx + 0.16, sy0_c, sy1_c, 0.00, sz_c, "DUHME_Stone_Curb")
    # 4 Black Wrought-Iron Handrails (outer left/right + twin inner divider rails matching sv_01!)
    for rx in (-2.08, -0.78, 0.78, 2.08):
        # Posts on top landing & bottom step
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_SOUTH_HERO - 1.30, V_SOUTH_HERO - 1.26, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_SOUTH_HERO - 4.02, V_SOUTH_HERO - 3.98, 0.18, 1.06, "DUHME_Iron_Black")
        # Mid post
        ext_b.add_box("CORE", rx - 0.018, rx + 0.018, V_SOUTH_HERO - 2.66, V_SOUTH_HERO - 2.62, 0.70, 1.58, "DUHME_Iron_Black")
        # Single continuous sloped diagonal handrail bar (0 overlapping iron segments!)
        ya, yb = V_SOUTH_HERO - 1.26, V_SOUTH_HERO - 4.00
        za, zb = Z_F1 + 0.84, 1.02
        p00 = frame_to_world("CORE", rx - 0.024, ya, za)
        p10 = frame_to_world("CORE", rx + 0.024, ya, za)
        p11 = frame_to_world("CORE", rx + 0.024, ya, za + 0.045)
        p01 = frame_to_world("CORE", rx - 0.024, ya, za + 0.045)
        q00 = frame_to_world("CORE", rx - 0.024, yb, zb)
        q10 = frame_to_world("CORE", rx + 0.024, yb, zb)
        q11 = frame_to_world("CORE", rx + 0.024, yb, zb + 0.045)
        q01 = frame_to_world("CORE", rx - 0.024, yb, zb + 0.045)
        for f4 in ((p00, q00, q01, p01), (q10, p10, p11, q11), (p01, q01, q11, p11), (q00, p00, p10, q10)):
            ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")
        # Flat top landing rail returning to wall (starts behind top post!)
        ext_b.add_box("CORE", rx - 0.024, rx + 0.024, V_SOUTH_HERO - 1.24, V_SOUTH_HERO - 0.04, Z_F1 + 0.84, Z_F1 + 0.885, "DUHME_Iron_Black")

    # Warm weathered low stone-curbed mulch beds w/ lush smooth-shaded organic evergreen juniper hedges & natural edging (sv_01, purdue_duhme_sq.jpg!)
    for (bx0, bx1, seed0) in ((-6.45, -2.38, 1), (2.38, 6.45, 7)):
        ext_b.add_box("CORE", bx0, bx1, V_SOUTH_HERO - 2.32, V_SOUTH_HERO - 0.06, 0.00, 0.11, "DUHME_Mulch")
        ext_b.add_box("CORE", bx0 - 0.06, bx1 + 0.06, V_SOUTH_HERO - 2.44, V_SOUTH_HERO - 2.33, 0.00, 0.19, "DUHME_Stone_Curb")
        for k in range(5):
            sx = bx0 + 0.44 + k * 0.79 + (0.05 if k % 2 else -0.05)
            sy = V_SOUTH_HERO - 1.12 + (0.12 if k % 2 else -0.08)
            rz = 0.40 + 0.07 * ((k + seed0) % 3)
            add_organic_shrub(ext_b, "CORE", sx, sy, 0.11, 0.60, 0.50, rz, seed=seed0 + k)
            # Soft smooth-shaded low spreading sage & golden-green perennial tufts along curb
            for sub_i in (-0.22, 0.20):
                fx = sx + sub_i
                fy = V_SOUTH_HERO - 1.88 + (0.10 if (k + (1 if sub_i > 0 else 0)) % 2 else -0.08)
                ext_b.add_leafy_bush("CORE", fx, fy, 0.17, 0.28, 0.22, 0.13,
                                     "DUHME_Lavender" if ((k + (1 if sub_i > 0 else 0)) % 2 == 0) else "DUHME_Shrub_Sage",
                                     seed=seed0 * 3 + k * 2 + (1 if sub_i > 0 else 0), u_segs=12, v_segs=5)

    # =========================================================================
    # 4. FLANKING RECESSED SOUTH TRANSITION BAYS (u = -8.27..-6.50 & +6.50..+8.27, v = -13.005)
    # =========================================================================
    for side in (-1.0, 1.0):
        xa, xb = (side * U_CORE_HALF, side * U_FLANK_OUT)
        x0, x1 = min(xa, xb), max(xa, xb)
        xm = 0.5 * (x0 + x1)
        # Uniform F1/F2 window width (xm +- 0.44 -> ZERO 20 mm float32 sliver strips & ZERO SAT-1 overlaps!)
        flank_ops = [
            (xm - 0.44, xm + 0.44, 1.56, 3.92),  # F1 tall transomed single
            (xm - 0.44, xm + 0.44, 5.20, 7.05),  # F2 tall single
            (xm - 0.34, xm + 0.34, 9.25, 10.02),  # F3 small square attic window
        ]
        add_two_leaf_wall_x(ext_b, int_b, "CORE", x0, x1, V_SOUTH_FLANK, -1.0, Z_B1, Z_EAVE, flank_ops)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.44, xm + 0.44, V_SOUTH_FLANK, -1.0, 1.56, 3.92, cols=1, transom_h=0.58)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.44, xm + 0.44, V_SOUTH_FLANK, -1.0, 5.20, 7.05, cols=1)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.34, xm + 0.34, V_SOUTH_FLANK, -1.0, 9.25, 10.02, cols=1)
        ext_b.add_box("CORE", x0, x1, V_SOUTH_FLANK - 0.065, V_SOUTH_FLANK - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        # Return cheek connecting v=-13.322 to v=-13.005 strictly on exterior brick side + interior cream corner liner (0 raw brick indoors!)
        cx0, cx1 = (U_CORE_HALF - 0.10, U_CORE_HALF) if side > 0 else (-U_CORE_HALF, -U_CORE_HALF + 0.10)
        ext_b.add_box("CORE", cx0, cx1, V_SOUTH_HERO + 0.212, V_SOUTH_FLANK - 0.012, Z_B1, Z_EAVE, "DUHME_Brick")
        px0, px1 = (U_CORE_HALF - 0.23, U_CORE_HALF - 0.012) if side > 0 else (-U_CORE_HALF + 0.012, -U_CORE_HALF + 0.23)
        int_b.add_box("CORE", px0, px1, V_SOUTH_HERO + T_EXT - 0.08, V_SOUTH_FLANK + T_EXT - 0.012, Z_B1 + 0.014, Z_CF3 - 0.002, "DUHME_Wall_Cream")
        # Prominent dark-bronze vertical rainwater downspout w/ Tudor collector leader head & bottom shoe in South re-entrant corners (sv_01, sv_09!)
        dsx = side * (U_CORE_HALF + 0.14)
        dsy = V_SOUTH_FLANK - 0.14
        ext_b.add_cyl("CORE", dsx, dsy, 0.095, Z_EAVE - 0.36, 0.054, 0.054, 10, "DUHME_Bronze_Dark")
        ext_b.add_box("CORE", dsx - 0.10, dsx + 0.10, dsy - 0.10, dsy + 0.10, Z_EAVE - 0.35, Z_EAVE - 0.06, "DUHME_Bronze_Dark")
        ext_b.add_box("CORE", dsx - 0.06, dsx + 0.06, dsy - 0.24, dsy + 0.05, 0.00, 0.09, "DUHME_Bronze_Dark")

    # =========================================================================
    # 5. NORTH COURTYARD CORE FACE (CORE: u = -2.883 .. +2.883, v = 0.000, out = +Y)
    # =========================================================================
    # Direct straight axial portal opening onto the Windsor Halls diamond courtyard (aligns with Shealy/Warren/Vawter!)
    north_ops = [
        (-1.05, 1.05, Z_F1, 3.55),           # F1 Courtyard Arched Double Exit Doors
        (-1.15, 1.15, 5.20, 7.05),           # F2 Triple Courtyard Window
        (-1.15, 1.15, 8.38, 10.22),          # F3 Triple Courtyard Window
        (-0.72, 0.72, 11.45, 12.80),         # F4 Attic Courtyard Window
    ]
    add_two_leaf_wall_x(ext_b, int_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_B1, Z_EAVE, north_ops)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -1.15, 1.15, V_NORTH_CORE, +1.0, 5.20, 7.05, cols=3)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -1.15, 1.15, V_NORTH_CORE, +1.0, 8.38, 10.22, cols=3)
    ext_b.add_box("CORE", -U_NORTH_HALF, -1.16, V_NORTH_CORE + 0.012, V_NORTH_CORE + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.16, U_NORTH_HALF, V_NORTH_CORE + 0.012, V_NORTH_CORE + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    # North Courtyard Tudor Limestone Door Surround (jambs stop below header at 3.538 -> 0 Limestone-Limestone SAT!)
    ext_b.add_box("CORE", -1.32, -1.06, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.12, Z_F1, 3.538, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.06, 1.32, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.12, Z_F1, 3.538, "DUHME_Limestone")
    ext_b.add_box("CORE", -1.38, 1.38, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.14, 3.55, 3.82, "DUHME_Limestone")
    # Glazed oak double courtyard doors
    ydn = V_NORTH_CORE - 0.14
    for dx0, dx1 in ((-1.02, -0.02), (0.02, 1.02)):
        ext_b.add_box("CORE", dx0, dx0 + 0.12, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 3.53, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx1 - 0.12, dx1, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 3.53, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx0 + 0.124, dx1 - 0.124, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 2.15, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx0 + 0.124, dx1 - 0.124, ydn - 0.04, ydn + 0.04, 3.38, 3.53, "DUHME_Door_OakDark")
        gls_b.add_glass_quad_outward("CORE", [
            (dx0 + 0.125, ydn, 2.16), (dx1 - 0.125, ydn, 2.16),
            (dx1 - 0.125, ydn, 3.37), (dx0 + 0.125, ydn, 3.37)
        ], (0.0, 1.0, 0.0), "DUHME_Glass")
    # North Courtyard Steps (Z = 0.00..1.36, strictly proud of water-table +0.080 -> 0 Limestone SAT!)
    ext_b.add_box("CORE", -1.65, 1.65, V_NORTH_CORE + 0.082, V_NORTH_CORE + 1.15, 0.00, Z_F1 - 0.02, "DUHME_Limestone")
    for si in range(7):
        sz1 = (Z_F1 - 0.02) * (7 - si) / 7.0
        ext_b.add_box("CORE", -1.65, 1.65, V_NORTH_CORE + 1.16 + si * 0.34, V_NORTH_CORE + 1.15 + (si + 1) * 0.34 - 0.008,
                      0.00, sz1, "DUHME_Limestone")
    for rx in (-1.52, 1.52):
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 1.06, V_NORTH_CORE + 1.10, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 3.38, V_NORTH_CORE + 3.42, 0.18, 1.06, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 0.04, V_NORTH_CORE + 1.04, Z_F1 + 0.84, Z_F1 + 0.89, "DUHME_Iron_Black")
        # Sloped black wrought-iron stair rail descending North courtyard steps!
        ya, yb = V_NORTH_CORE + 1.12, V_NORTH_CORE + 3.38
        za, zb = Z_F1 + 0.84, 1.02
        p00 = frame_to_world("CORE", rx - 0.024, ya, za)
        p10 = frame_to_world("CORE", rx + 0.024, ya, za)
        p11 = frame_to_world("CORE", rx + 0.024, ya, za + 0.045)
        p01 = frame_to_world("CORE", rx - 0.024, ya, za + 0.045)
        q00 = frame_to_world("CORE", rx - 0.024, yb, zb)
        q10 = frame_to_world("CORE", rx + 0.024, yb, zb)
        q11 = frame_to_world("CORE", rx + 0.024, yb, zb + 0.045)
        q01 = frame_to_world("CORE", rx - 0.024, yb, zb + 0.045)
        for f4 in ((p00, p01, q01, q00), (q10, q11, p11, p10), (p01, p11, q11, q01), (q00, q10, p10, p00)):
            ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")

    # =========================================================================
    # 6. BOTH 45-DEGREE DIAGONAL WINGS: NW WING & NE WING (EXACT GIS FID 229!)
    # =========================================================================
    for wframe in ("NW", "NE"):
        # --- 6A. OUTER FACADE (t = T_OUT = 15.04, out = +Y in wing frame, s = -3.35 .. 29.05) ---
        # Notice s = -3.35 meets CORE flanking wall cleanly at (u = ±8.27, v = -13.005)!
        outer_ops = []
        outer_wins = []
        # Exact window bay centers along s (matched to sv_02, sv_07, sv_08!)
        if wframe == "NW":
            # SW Wing outer bays:
            # s = -1.8..+0.8 is the projecting 1F copper-roofed polygonal bay window (punched open on F1!)
            outer_ops.append((-1.90, 0.55, Z_F1 + 0.01, Z_CF1 - 0.18))
            outer_wins += [
                # F2 & F3 paired above SW copper polygonal bay (wall dormer breaks eave above F3!)
                (-1.55, 0.15, 5.20, 7.05, 2, 0.0, True, False),
                (-1.55, 0.15, 8.45, 10.35, 2, 0.0, True, False),
            ]
            # Mid & outer bays along SW wing (s = 3.6, 7.2, 10.8, 14.4, 19.6, 23.6, 27.4)
            bay_s = [3.6, 7.2, 10.8, 14.4, 19.6, 23.6, 27.4]
        else:
            # SE Wing outer bays:
            # F1 Grand 4-light stone-mullioned Living Room transomed window (s = 0.2..3.6, sv_08!)
            outer_wins += [
                (0.20, 3.60, 1.56, 3.96, 4, 0.64, True, False),
                (1.10, 2.70, 5.20, 7.05, 2, 0.0, True, False),
                (1.10, 2.70, 8.45, 10.35, 2, 0.0, True, False),
            ]
            # Mid & outer bays along SE wing centered cleanly between room piers (incl. basement window cleanly at s=14.4 under corbeled 3F stone bay!)
            bay_s = [7.4, 11.0, 19.6, 23.6, 27.4]
            outer_wins.append((13.78, 15.02, 0.25, 0.96, 2, 0.0, False, True))
            outer_wins.append((13.66, 15.14, 1.56, 3.62, 2, 0.0, True, False))
            outer_wins.append((13.66, 15.14, 5.20, 7.05, 2, 0.0, True, False))

        for bi, sc in enumerate(bay_s):
            w_half = 0.74 if sc != 27.4 else 0.44
            cols = 2 if sc != 27.4 else 1
            # B1 basement window
            outer_wins.append((sc - 0.62, sc + 0.62, 0.25, 0.96, 2, 0.0, False, True))
            # F1, F2, F3 windows
            outer_wins.append((sc - w_half, sc + w_half, 1.56, 3.62, cols, 0.0, True, False))
            outer_wins.append((sc - w_half, sc + w_half, 5.20, 7.05, cols, 0.0, True, False))
            outer_wins.append((sc - w_half, sc + w_half, 8.38, 10.22, cols, 0.0, True, False))

        for (sx0, sx1, za, zb, cols, th, q, bsm) in outer_wins:
            outer_ops.append((sx0, sx1, za, zb))

        # Wing outer walls start cleanly at s = -3.05 + unbroken miter corner pier (-3.35..-3.06) -> 100% watertight & 0 SAT!
        ext_b.add_box(wframe, -3.35, -3.062, T_OUT - 0.20, T_OUT, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Brick")
        int_b.add_box(wframe, -3.32, -3.062, T_OUT - T_EXT, T_OUT - 0.22, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Wall_Cream")
        add_two_leaf_wall_x(ext_b, int_b, wframe, -3.05, S_END_STEP, T_OUT, +1.0, Z_B1 + 0.012, Z_EAVE - 0.012, outer_ops, end_inset=0.24)
        for (sx0, sx1, za, zb, cols, th, q, bsm) in outer_wins:
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, sx0, sx1, T_OUT, +1.0, za, zb,
                               cols=cols, transom_h=th, quoins=q, basement=bsm)
        # Water table along main outer wing wall (break cleanly ONLY at NW 1F bay — continuous under SE corbeled 3F bay!)
        if wframe == "NW":
            ext_b.add_box(wframe, -3.30, -2.52, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
            ext_b.add_box(wframe, 1.02, S_END_STEP, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        else:
            ext_b.add_box(wframe, -3.30, S_END_STEP, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # --- 6B. SW 1F POLYGONAL BAY w/ BRICK+QUOINS BASE & COPPER HIP ROOF (sv_02, ppbuc01766!) & SE CORBELED 3F GABLED STONE BAY (sv_08!) ---
        if wframe == "NW":
            # Projecting 1F polygonal bay window (s = -2.45 .. +0.95, t = 15.04 .. 16.08, Z = 0.00..4.58 m)
            t0_b, t1_b = T_OUT + 0.012, T_OUT + 1.05
            pts_bay = [(-2.45, t0_b), (-1.58, t1_b), (0.08, t1_b), (0.95, t0_b)]
            # Authentic red Tudor brick base w/ staggered limestone corner quoins + water-table & stone sill cap (sv_02, ppbuc01766!)
            ext_b.add_prism("NW", pts_bay, 0.00, Z_WATER_B - 0.006, "DUHME_Brick")
            pts_wt = [(-2.50, t0_b), (-1.61, t1_b + 0.055), (0.11, t1_b + 0.055), (1.00, t0_b)]
            ext_b.add_prism("NW", pts_wt, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
            ext_b.add_prism("NW", pts_bay, Z_WATER_T + 0.008, 1.58, "DUHME_Limestone")
            # Staggered Indiana limestone corner quoins along the 2 front outer corners of the brick bay base
            for qi in range(4):
                qa = 0.04 + qi * 0.295
                qb = qa + 0.265
                qw = 0.24 if (qi % 2 == 0) else 0.16
                ext_b.add_box("NW", -1.61, -1.61 + qw, t1_b + 0.010, t1_b + 0.042, qa, qb, "DUHME_Limestone")
                ext_b.add_box("NW", 0.11 - qw, 0.11, t1_b + 0.010, t1_b + 0.042, qa, qb, "DUHME_Limestone")
            # Walkable oak floor & white ceiling inside 1F polygonal bay + 4-sided WHITE interior reveal casing (0 raw brick indoors!)
            pts_bi = [(-2.15, t0_b - 0.34), (-1.42, t1_b - 0.22), (-0.08, t1_b - 0.22), (0.65, t0_b - 0.34)]
            int_b.add_prism("NW", pts_bi, Z_F1 - 0.12, Z_F1 + 0.002, "DUHME_Floor_Oak")
            int_b.add_prism("NW", pts_bi, 3.96, 4.08, "DUHME_Ceil_White")
            int_b.add_box("NW", -1.89, -1.83, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_F1 + 0.014, Z_CF1 - 0.22, "DUHME_Trim_White")
            int_b.add_box("NW", 0.49, 0.54, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_F1 + 0.014, Z_CF1 - 0.22, "DUHME_Trim_White")
            int_b.add_box("NW", -1.89, 0.54, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_CF1 - 0.212, Z_CF1 - 0.184, "DUHME_Trim_White")
            # 4 Limestone corner mullions (Z = 1.59..3.98) + cornice band (3.99..4.35)
            for bx in (-1.62, -0.75, 0.12):
                ext_b.add_box("NW", bx - 0.09, bx + 0.09, t1_b - 0.20, t1_b + 0.01, 1.59, 3.98, "DUHME_Limestone")
            ext_b.add_box("NW", -2.45, -2.24, t0_b, t0_b + 0.20, 1.59, 3.98, "DUHME_Limestone")
            ext_b.add_box("NW", 0.74, 0.95, t0_b, t0_b + 0.20, 1.59, 3.98, "DUHME_Limestone")
            # Front 2 panes + 2 angled side panes w/ bold dark bronze casement sashes, limestone transom bars & outward-wound glass!
            for fx0, fx1 in ((-1.52, -0.84), (-0.66, 0.02)):
                ext_b.add_box("NW", fx0, fx0 + 0.042, t1_b - 0.12, t1_b - 0.04, 1.59, 3.98, "DUHME_Bronze_Dark")
                ext_b.add_box("NW", fx1 - 0.042, fx1, t1_b - 0.12, t1_b - 0.04, 1.59, 3.98, "DUHME_Bronze_Dark")
                ext_b.add_box("NW", fx0 + 0.046, fx1 - 0.046, t1_b - 0.12, t1_b - 0.04, 1.59, 1.63, "DUHME_Bronze_Dark")
                ext_b.add_box("NW", fx0 + 0.046, fx1 - 0.046, t1_b - 0.12, t1_b - 0.04, 3.94, 3.98, "DUHME_Bronze_Dark")
                ext_b.add_box("NW", fx0 + 0.046, fx1 - 0.046, t1_b - 0.14, t1_b - 0.02, 3.30, 3.38, "DUHME_Limestone")
                gls_b.add_glass_quad_outward("NW", [(fx0 + 0.046, t1_b - 0.08, 1.64), (fx1 - 0.046, t1_b - 0.08, 1.64),
                                                    (fx1 - 0.046, t1_b - 0.08, 3.29), (fx0 + 0.046, t1_b - 0.08, 3.29)], (0.0, 1.0, 0.0), "DUHME_Glass")
                gls_b.add_glass_quad_outward("NW", [(fx0 + 0.046, t1_b - 0.08, 3.39), (fx1 - 0.046, t1_b - 0.08, 3.39),
                                                    (fx1 - 0.046, t1_b - 0.08, 3.93), (fx0 + 0.046, t1_b - 0.08, 3.93)], (0.0, 1.0, 0.0), "DUHME_Glass")
            for p_sa, p_sb in (((-2.24, t0_b + 0.12), (-1.62, t1_b - 0.08)), ((0.12, t1_b - 0.08), (0.74, t0_b + 0.12))):
                va, vb = Vector(p_sa), Vector(p_sb)
                td = (vb - va).normalized()
                no = Vector((-td.y, td.x))
                if no.y < 0:
                    no = -no
                pts_tr = [(va.x - no.x * 0.04, va.y - no.y * 0.04), (vb.x - no.x * 0.04, vb.y - no.y * 0.04),
                          (vb.x + no.x * 0.05, vb.y + no.y * 0.05), (va.x + no.x * 0.05, va.y + no.y * 0.05)]
                ext_b.add_prism("NW", pts_tr, 3.30, 3.38, "DUHME_Limestone")
                gls_b.add_glass_quad_outward("NW", [(p_sa[0], p_sa[1], 1.63), (p_sb[0], p_sb[1], 1.63),
                                                    (p_sb[0], p_sb[1], 3.29), (p_sa[0], p_sa[1], 3.29)], (no.x, no.y, 0.0), "DUHME_Glass")
                gls_b.add_glass_quad_outward("NW", [(p_sa[0], p_sa[1], 3.39), (p_sb[0], p_sb[1], 3.39),
                                                    (p_sb[0], p_sb[1], 3.93), (p_sa[0], p_sa[1], 3.93)], (no.x, no.y, 0.0), "DUHME_Glass")
            # Limestone frieze & standing-seam dark copper hip roof (Z = 3.99..4.98, sv_02!)
            ext_b.add_prism("NW", pts_bay, 3.99, 4.34, "DUHME_Limestone")
            for hi in range(6):
                t_f = hi / 6.0
                z_a = 4.36 + hi * 0.115
                z_b = z_a + 0.105
                s_in = 1.0 - t_f * 0.72
                pts_h = [(-2.48 * s_in - 0.75 * (1 - s_in), t0_b + 0.010 * hi),
                         (-1.60 * s_in - 0.75 * (1 - s_in), t0_b + (t1_b - t0_b + 0.06) * s_in),
                         (0.10 * s_in - 0.75 * (1 - s_in), t0_b + (t1_b - t0_b + 0.06) * s_in),
                         (0.98 * s_in - 0.75 * (1 - s_in), t0_b + 0.010 * hi)]
                ext_b.add_prism("NW", pts_h, z_a, z_b, "DUHME_Copper_Roof")
        else:
            # SE Wing corbeled 3F glazed limestone polygonal bay w/ steep limestone-coped Tudor gable roof (sv_08, esri_z20; NO ground brick cube!)
            t0_b, t1_b = T_OUT + 0.014, T_OUT + 1.24
            pts_se = [(12.60, t0_b), (13.30, t1_b), (15.50, t1_b), (16.20, t0_b)]
            # Sculpted 3-tier corbeled stone base & glazed 3-sided Tudor limestone bay on F3 (sv_08; starts at 7.22 clear of 2F lintel 7.19!)
            for ci, (za, zb, sc_b) in enumerate(((7.22, 7.44, 0.52), (7.45, 7.67, 0.78), (7.68, 7.90, 1.00))):
                tb_c = T_OUT + 0.014 + (t1_b - T_OUT - 0.014) * sc_b
                pts_c = [(14.40 - 1.80 * sc_b, t0_b), (14.40 - 1.10 * sc_b, tb_c),
                         (14.40 + 1.10 * sc_b, tb_c), (14.40 + 1.80 * sc_b, t0_b)]
                ext_b.add_prism("NE", pts_c, za, zb, "DUHME_Limestone")
            # Apron sill band (7.91..8.40) + stone cornice (10.18..10.62) + dark deep shadow backdrop (>0.95 m behind glass -> 0 blocked!)
            ext_b.add_prism("NE", pts_se, 7.91, 8.38, "DUHME_Limestone")
            ext_b.add_prism("NE", pts_se, 10.18, 10.62, "DUHME_Limestone")
            ext_b.add_box("NE", 12.90, 15.90, t0_b + 0.02, t0_b + 0.14, 8.39, 10.17, "DUHME_Charcoal")
            # 6 Limestone mullions/corner piers + bold dark bronze frames on ALL 3 faces + outward-wound reflective glass!
            for mx in (13.34, 14.04, 14.76, 15.46):
                ext_b.add_box("NE", mx - 0.08, mx + 0.08, t1_b - 0.22, t1_b + 0.01, 8.39, 10.17, "DUHME_Limestone")
            ext_b.add_box("NE", 12.60, 12.82, t0_b, t0_b + 0.20, 8.39, 10.17, "DUHME_Limestone")
            ext_b.add_box("NE", 15.98, 16.20, t0_b, t0_b + 0.20, 8.39, 10.17, "DUHME_Limestone")
            for fx0, fx1 in ((13.43, 13.95), (14.13, 14.67), (14.85, 15.37)):
                ext_b.add_box("NE", fx0, fx0 + 0.038, t1_b - 0.12, t1_b - 0.04, 8.39, 10.17, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx1 - 0.038, fx1, t1_b - 0.12, t1_b - 0.04, 8.39, 10.17, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx0 + 0.042, fx1 - 0.042, t1_b - 0.12, t1_b - 0.04, 8.39, 8.43, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx0 + 0.042, fx1 - 0.042, t1_b - 0.12, t1_b - 0.04, 10.13, 10.17, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx0 + 0.042, fx1 - 0.042, t1_b - 0.10, t1_b - 0.05, 9.26, 9.30, "DUHME_Bronze_Dark")
                gls_b.add_glass_quad_outward("NE", [(fx0 + 0.044, t1_b - 0.08, 8.44), (fx1 - 0.044, t1_b - 0.08, 8.44),
                                                    (fx1 - 0.044, t1_b - 0.08, 9.25), (fx0 + 0.044, t1_b - 0.08, 9.25)], (0.0, 1.0, 0.0), "DUHME_Glass_Leaded")
                gls_b.add_glass_quad_outward("NE", [(fx0 + 0.044, t1_b - 0.08, 9.31), (fx1 - 0.044, t1_b - 0.08, 9.31),
                                                    (fx1 - 0.044, t1_b - 0.08, 10.12), (fx0 + 0.044, t1_b - 0.08, 10.12)], (0.0, 1.0, 0.0), "DUHME_Glass_Leaded")
            # Bold bronze-framed & mullioned angled side windows on SE 3F limestone bay (eliminates opaque white flanks!)
            for p_sa, p_sb in (((12.82, t0_b + 0.16), (13.30, t1_b - 0.12)), ((15.50, t1_b - 0.12), (15.98, t0_b + 0.16))):
                va, vb = Vector(p_sa), Vector(p_sb)
                td = (vb - va).normalized()
                no = Vector((-td.y, td.x))
                if no.y < 0:
                    no = -no
                # Bronze perimeter bars + horizontal meeting bar
                for ba, bb, bz0, bz1 in (
                    (va + td * 0.01, va + td * 0.05, 8.39, 10.17),
                    (vb - td * 0.05, vb - td * 0.01, 8.39, 10.17),
                    (va + td * 0.055, vb - td * 0.055, 8.39, 8.43),
                    (va + td * 0.055, vb - td * 0.055, 10.13, 10.17),
                    (va + td * 0.055, vb - td * 0.055, 9.26, 9.30),
                ):
                    pts_b = [(ba.x - no.x * 0.03, ba.y - no.y * 0.03), (bb.x - no.x * 0.03, bb.y - no.y * 0.03),
                             (bb.x + no.x * 0.03, bb.y + no.y * 0.03), (ba.x + no.x * 0.03, ba.y + no.y * 0.03)]
                    ext_b.add_prism("NE", pts_b, bz0, bz1, "DUHME_Bronze_Dark")
                ga, gb = va + td * 0.056, vb - td * 0.056
                gls_b.add_glass_quad_outward("NE", [(ga.x, ga.y, 8.44), (gb.x, gb.y, 8.44),
                                                    (gb.x, gb.y, 9.25), (ga.x, ga.y, 9.25)], (no.x, no.y, 0.0), "DUHME_Glass_Leaded")
                gls_b.add_glass_quad_outward("NE", [(ga.x, ga.y, 9.31), (gb.x, gb.y, 9.31),
                                                    (gb.x, gb.y, 10.12), (ga.x, ga.y, 10.12)], (no.x, no.y, 0.0), "DUHME_Glass_Leaded")
            # Authentic steep limestone-coped Tudor gable roof crowning SE 3F bay intersecting main slate roof (sv_08, esri_z20!)
            add_valley_gable_y(ext_b, "NE", 12.80, 16.00, t1_b - 0.14, +1.0, 10.63, 13.95, front_ov=0.00, gable_mat="DUHME_Limestone")
            add_stone_coping_rake(ext_b, "NE", 12.80, 16.00, t1_b - 0.14, +1.0, 10.63, 13.95, ball_finials=False, owl_apex=False)
            # Slate-capped side triangular roof cheeks sealing back from angled corners to main brick wall
            ext_b.add_prism("NE", pts_se, 10.625, 10.74, "DUHME_Slate_Cap")

        # --- 6C. FLUSH VALLEY-TRIMMED CHIMNEY CROSS-GABLE + WALL DORMERS ON OUTER WING (sv_07, esri_z20!) ---
        # Grand Cross-Gable flush on brick wall at t = T_OUT (ZERO floating shadow lip! Peak Z = 16.05 m)
        cg_s0, cg_s1 = 18.05, 25.15
        add_valley_gable_y(ext_b, wframe, cg_s0, cg_s1, T_OUT, +1.0, Z_EAVE, 16.05, front_ov=0.00)
        add_stone_coping_rake(ext_b, wframe, cg_s0, cg_s1, T_OUT, +1.0, Z_EAVE, 16.05, ball_finials=True, owl_apex=False)
        # Recessed dark attic vent w/ limestone surround in cross-gable peak
        ext_b.add_box(wframe, 21.25, 21.95, T_OUT + 0.014, T_OUT + 0.044, 12.75, 13.85, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, 21.14, 22.06, T_OUT + 0.014, T_OUT + 0.060, 12.64, 12.74, "DUHME_Limestone")
        ext_b.add_box(wframe, 21.14, 22.06, T_OUT + 0.014, T_OUT + 0.060, 13.86, 13.98, "DUHME_Limestone")
        # Broad Tudor brick chimney rising STRAIGHT OUT OF THE CROSS-GABLE PEAK (matches sv_07 & LiDAR!)
        ch_z1 = 17.35 if wframe == "NW" else 17.81
        add_tudor_chimney(ext_b, wframe, 21.60, T_OUT - 0.85, 1.48, 0.92, 14.80, ch_z1, pots=2)

        # Flush Valley-Trimmed Triangular Tudor Wall-Dormers rising unbroken in brick around 3F windows (sv_02, sv_07, sv_08!)
        dormer_specs = [(-0.70, 2.70, 13.85), (7.20, 2.50, 13.65), (14.40, 2.50, 13.65), (27.40, 1.70, 13.25)] if wframe == "NW" else [
            (1.90, 2.70, 13.85), (10.00, 2.50, 13.65), (27.40, 1.70, 13.25)
        ]
        for (ds, dw, dpk) in dormer_specs:
            add_valley_gable_y(ext_b, wframe, ds - 0.5 * dw, ds + 0.5 * dw, T_OUT, +1.0, Z_EAVE, dpk, front_ov=0.00)

        # --- 6D. INNER COURTYARD FACADE (t = T_IN = 2.04, out = -Y in wing frame, s = S_START .. S_END_STEP) ---
        # Window centers aligned cleanly with room bays (3.8, 7.4, 11.0, 14.8, 19.4, 23.6, 27.4 -> piers at 5.6, 9.2, 12.8, 17.0, 21.5, 25.6!)
        in_ops = []
        in_wins = []
        for sc in (3.8, 7.4, 11.0, 14.8, 19.4, 23.6, 27.4):
            wh = 0.68 if sc != 27.4 else 0.46
            cols = 2 if sc != 27.4 else 1
            in_wins.append((sc - 0.56, sc + 0.56, 0.25, 0.96, 2, 0.0, False, True))
            # Omit F1 courtyard window at s=11.0 on NE wing behind the grand arched Living Room fireplace!
            if not (wframe == "NE" and abs(sc - 11.0) < 0.5):
                in_wins.append((sc - wh, sc + wh, 1.56, 3.62, cols, 0.0, True, False))
            in_wins.append((sc - wh, sc + wh, 5.20, 7.05, cols, 0.0, True, False))
            in_wins.append((sc - wh, sc + wh, 8.38, 10.22, cols, 0.0, True, False))
        for (sx0, sx1, za, zb, cols, th, q, bsm) in in_wins:
            in_ops.append((sx0, sx1, za, zb))
        # Unbroken inner 135 deg miter corner pier (S_START..S_START+0.288) -> 100% watertight & 0 SAT!
        ext_b.add_box(wframe, S_START, S_START + 0.288, T_IN, T_IN + 0.20, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Brick")
        int_b.add_box(wframe, S_START + 0.04, S_START + 0.288, T_IN + 0.22, T_IN + T_EXT, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Wall_Cream")
        # Interior cream plaster miter bridge sealing the 135 deg CORE-to-Wing inner corner (eliminates raw red brick sliver in int_01!)
        sgn_m = -1.0 if wframe == "NW" else 1.0
        int_b.add_prism("CORE", [
            (sgn_m * 2.878, -0.342), (sgn_m * 3.148, -0.220),
            (sgn_m * 3.055, -0.165), (sgn_m * 2.878, -0.224),
        ], Z_B1 + 0.014, Z_CF3 - 0.014, "DUHME_Wall_Cream")
        add_two_leaf_wall_x(ext_b, int_b, wframe, S_START + 0.30, S_END_STEP, T_IN, -1.0, Z_B1 + 0.012, Z_EAVE - 0.012, in_ops, end_inset=0.24)
        for (sx0, sx1, za, zb, cols, th, q, bsm) in in_wins:
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, sx0, sx1, T_IN, -1.0, za, zb,
                               cols=cols, transom_h=th, quoins=q, basement=bsm)
        ext_b.add_box(wframe, S_START + 0.04, S_END_STEP, T_IN - 0.065, T_IN - 0.014, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # Flush Valley-Trimmed Inner Courtyard Cross-Gable Pavilion (GIS edges 1-3 & 12-14, s = 18.4..25.8, esri_z20!)
        add_valley_gable_y(ext_b, wframe, 18.40, 25.80, T_IN, -1.0, Z_EAVE, 15.85, front_ov=0.00)
        add_stone_coping_rake(ext_b, wframe, 18.40, 25.80, T_IN, -1.0, Z_EAVE, 15.85, ball_finials=True, owl_apex=False)
        ext_b.add_box(wframe, 21.75, 22.45, T_IN - 0.044, T_IN - 0.014, 12.65, 13.70, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, 21.64, 22.56, T_IN - 0.060, T_IN - 0.014, 12.54, 12.64, "DUHME_Limestone")
        ext_b.add_box(wframe, 21.64, 22.56, T_IN - 0.060, T_IN - 0.014, 13.71, 13.82, "DUHME_Limestone")

        # --- 6E. STEPPED WING-END PAVILION (s = 29.05 .. 33.36, narrowed width t = 2.89..14.34, sv_07!) ---
        # Watertight step-in brick return cheeks overlapping perpendicularly behind stepped wall (seals SE/SW corner slit -> 0 seam, 0 SAT!)
        ext_b.add_box(wframe, S_END_STEP - 0.14, S_END_STEP + 0.010, T_IN + 0.212, T_END_IN + 0.18, Z_B1 - 0.14, Z_EAVE - 0.012, "DUHME_Brick")
        ext_b.add_box(wframe, S_END_STEP - 0.14, S_END_STEP + 0.010, T_END_OUT - 0.18, T_OUT - 0.212, Z_B1 - 0.14, Z_EAVE - 0.012, "DUHME_Brick")
        # Interior cream plaster liners wrapping BOTH step-in return cheeks & inner edges cleanly (0 raw red brick in int_14 & int_18!)
        int_b.add_box(wframe, S_END_STEP - 0.28, S_END_STEP - 0.155, T_IN + T_EXT + 0.014, T_END_IN + T_EXT, Z_B1 - 0.012, Z_CF3 - 0.012, "DUHME_Wall_Cream")
        int_b.add_box(wframe, S_END_STEP - 0.28, S_END_STEP - 0.155, T_END_OUT - T_EXT, T_OUT - T_EXT - 0.014, Z_B1 - 0.012, Z_CF3 - 0.012, "DUHME_Wall_Cream")
        int_b.add_box(wframe, S_END_STEP - 0.145, S_END_STEP + 0.008, T_END_IN + 0.194, T_END_IN + T_EXT, Z_B1 - 0.012, Z_CF3 - 0.012, "DUHME_Wall_Cream")
        int_b.add_box(wframe, S_END_STEP - 0.145, S_END_STEP + 0.008, T_END_OUT - T_EXT, T_END_OUT - 0.194, Z_B1 - 0.012, Z_CF3 - 0.012, "DUHME_Wall_Cream")
        # Interior cream plaster corner pilasters sealing BOTH outer & inner wing-end wall corners cleanly (0 raw red brick in int_20!)
        int_b.add_box(wframe, S_END - T_EXT - 0.08, S_END - T_EXT + 0.02, T_END_OUT - T_EXT - 0.08, T_END_OUT - T_EXT + 0.02, Z_B1 + 0.014, Z_CF3 - 0.014, "DUHME_Wall_Cream")
        int_b.add_box(wframe, S_END - T_EXT - 0.08, S_END - T_EXT + 0.02, T_END_IN + T_EXT - 0.02, T_END_IN + T_EXT + 0.08, Z_B1 + 0.014, Z_CF3 - 0.014, "DUHME_Wall_Cream")
        # Outer & inner side walls of stepped end pavilion (sv_07 far-left: F1 paired, F2 paired, F3 low horizontal paired!)
        for t_w, od in ((T_END_OUT, +1.0), (T_END_IN, -1.0)):
            ew_ops = [
                (30.40, 31.85, 0.25, 0.96),
                (30.40, 31.85, 1.56, 3.55),
                (30.40, 31.85, 5.20, 7.05),
                (30.40, 31.85, 9.25, 10.05),  # Authentic low F3 horizontal paired window right under eave (sv_07!)
            ]
            add_two_leaf_wall_x(ext_b, int_b, wframe, S_END_STEP + 0.014, S_END - 0.214, t_w, od, Z_B1 + 0.024, Z_EAVE - 0.024, ew_ops, end_inset=0.16)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 0.25, 0.96, cols=2, quoins=False, basement=True)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 1.56, 3.55, cols=2)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 5.20, 7.05, cols=2)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 9.25, 10.05, cols=2)
            wy0, wy1 = sorted((t_w + od * 0.012, t_w + od * 0.065))
            ext_b.add_box(wframe, S_END_STEP, S_END, wy0, wy1, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # Full-Width Tudor End Gable Wall at s = S_END = 33.36 (t = 2.89 .. 14.34, out = +X in wing frame, sv_05 & sv_07!)
        end_ops = [
            (4.80, 6.20, 1.56, 3.55), (10.40, 11.80, 1.56, 3.55),
            (7.80, 9.40, Z_F1, 3.45),  # Wing-end fire egress door
            (4.80, 6.20, 5.20, 7.05), (10.40, 11.80, 5.20, 7.05),
            (4.80, 6.20, 8.38, 10.22), (10.40, 11.80, 8.38, 10.22),
        ]
        add_two_leaf_wall_y(ext_b, int_b, wframe, S_END, +1.0, T_END_IN, T_END_OUT, Z_B1, Z_EAVE, end_ops, end_inset=0.38)
        for (ya, yb, za, zb) in ((4.80, 6.20, 1.56, 3.55), (10.40, 11.80, 1.56, 3.55),
                                 (4.80, 6.20, 5.20, 7.05), (10.40, 11.80, 5.20, 7.05),
                                 (4.80, 6.20, 8.38, 10.22), (10.40, 11.80, 8.38, 10.22)):
            add_tudor_window_y(ext_b, int_b, gls_b, wframe, ya, yb, S_END, +1.0, za, zb, cols=2)
        # Wing-end secondary dark-oak entry door w/ stone surround, vision lite, concrete steps & black iron handrails!
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.12, 7.68, 9.52, 3.46, 3.68, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.10, 7.68, 7.82, Z_F1, 3.448, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.10, 9.38, 9.52, Z_F1, 3.448, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 7.82, 9.38, Z_F1 + 0.01, 2.38, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 7.82, 8.12, 2.388, 3.44, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 9.08, 9.38, 2.388, 3.44, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 8.128, 9.072, 3.24, 3.44, "DUHME_Door_OakDark")
        gls_b.add_glass_quad_outward(wframe, [(S_END - 0.10, 8.13, 2.39), (S_END - 0.10, 9.07, 2.39),
                                              (S_END - 0.10, 9.07, 3.23), (S_END - 0.10, 8.13, 3.23)], (1.0, 0.0, 0.0), "DUHME_Glass")
        ext_b.add_box(wframe, S_END + 0.072, S_END + 1.40, 7.50, 9.70, 0.00, Z_F1 - 0.02, "DUHME_Concrete")
        for si in range(6):
            ext_b.add_box(wframe, S_END + 1.41 + si * 0.30, S_END + 1.40 + (si + 1) * 0.30 - 0.008,
                          7.50, 9.70, 0.00, (Z_F1 - 0.02) * (6 - si) / 6.0, "DUHME_Concrete")
        # Twin black wrought-iron handrails flanking wing-end egress stairs!
        for ry in (7.58, 9.62):
            ext_b.add_box(wframe, S_END + 1.32, S_END + 1.36, ry - 0.02, ry + 0.02, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
            ext_b.add_box(wframe, S_END + 3.08, S_END + 3.12, ry - 0.02, ry + 0.02, 0.22, 1.08, "DUHME_Iron_Black")
            ext_b.add_box(wframe, S_END + 0.04, S_END + 1.30, ry - 0.02, ry + 0.02, Z_F1 + 0.84, Z_F1 + 0.89, "DUHME_Iron_Black")
            xa, xb = S_END + 1.38, S_END + 3.08
            za, zb = Z_F1 + 0.84, 1.04
            p00 = frame_to_world(wframe, xa, ry - 0.024, za)
            p10 = frame_to_world(wframe, xa, ry + 0.024, za)
            p11 = frame_to_world(wframe, xa, ry + 0.024, za + 0.045)
            p01 = frame_to_world(wframe, xa, ry - 0.024, za + 0.045)
            q00 = frame_to_world(wframe, xb, ry - 0.024, zb)
            q10 = frame_to_world(wframe, xb, ry + 0.024, zb)
            q11 = frame_to_world(wframe, xb, ry + 0.024, zb + 0.045)
            q01 = frame_to_world(wframe, xb, ry - 0.024, zb + 0.045)
            for f4 in ((p00, q00, q01, p01), (q10, p10, p11, q11), (p01, q01, q11, p11), (q00, p00, p10, q10)):
                if wframe == "NE":
                    ext_b.add_quad_w(f4[0], f4[3], f4[2], f4[1], "DUHME_Iron_Black")
                else:
                    ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.065, T_END_IN, 7.46, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.065, 9.74, T_END_OUT, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # --- 6F. EXACT 22.5-DEG MITERED MAIN WING ROOF (Z = 11.05..17.00) + STEPPED WING-END ROOF (16.28) ---
        ov_w = 0.28
        ze_w = Z_EAVE - ROOF_SLOPE * ov_w
        # Exact 22.5 deg miter plane joining CORE E-W roof (v = -6.50) to NW/NE wings!
        # s_miter(t) = -0.652 - (sqrt(2) - 1) * (t - T_MID)
        k_m = math.sqrt(2.0) - 1.0
        def s_mit(t_val):
            return -0.652 - k_m * (t_val - T_MID)
        # Inner slope upper deck (stops behind inner wall face t=T_IN+0.14) + broken lower eave strips around inner cross-gable!
        z_eb = Z_EAVE + ROOF_SLOPE * 0.14
        add_sloped_roof_quad(ext_b, wframe, [
            (s_mit(T_IN + 0.14) + 0.014, T_IN + 0.14, z_eb),
            (S_END_STEP + 0.02, T_IN + 0.14, z_eb),
            (S_END_STEP + 0.02, T_MID - 0.012, Z_RIDGE),
            (s_mit(T_MID) + 0.014, T_MID - 0.012, Z_RIDGE),
        ], th=0.22)
        for ea, eb in ((s_mit(T_IN - ov_w) + 0.014, 18.38), (25.82, S_END_STEP + 0.02)):
            add_sloped_roof_quad(ext_b, wframe, [
                (ea, T_IN - ov_w, ze_w), (eb, T_IN - ov_w, ze_w),
                (eb, T_IN + 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
                (max(ea, s_mit(T_IN + 0.126) + 0.014), T_IN + 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
            ], th=0.22)
        # Outer slope upper deck (stops behind outer wall face t=T_OUT-0.14) + broken lower eave strips BETWEEN wall-dormers & cross-gables (sv_02, sv_07, sv_08!)
        add_sloped_roof_quad(ext_b, wframe, [
            (s_mit(T_MID) + 0.014, T_MID + 0.012, Z_RIDGE),
            (S_END_STEP + 0.02, T_MID + 0.012, Z_RIDGE),
            (S_END_STEP + 0.02, T_OUT - 0.14, z_eb),
            (s_mit(T_OUT - 0.14) + 0.014, T_OUT - 0.14, z_eb),
        ], th=0.22)
        # Collect all outer flush gable/dormer spans along s to break the outer slate eave cleanly around each one!
        brk_spans = sorted([(ds - 0.5 * dw - 0.02, ds + 0.5 * dw + 0.02) for (ds, dw, _) in dormer_specs]
                           + [(cg_s0 - 0.02, cg_s1 + 0.02)]
                           + ([(12.78, 16.02)] if wframe == "NE" else []))
        cur_s = s_mit(T_OUT + ov_w) + 0.014
        for ba, bb in brk_spans:
            if ba > cur_s + 0.12:
                add_sloped_roof_quad(ext_b, wframe, [
                    (cur_s, T_OUT - 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
                    (ba, T_OUT - 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
                    (ba, T_OUT + ov_w, ze_w),
                    (cur_s, T_OUT + ov_w, ze_w),
                ], th=0.22)
            cur_s = max(cur_s, bb)
        if S_END_STEP + 0.02 > cur_s + 0.12:
            add_sloped_roof_quad(ext_b, wframe, [
                (cur_s, T_OUT - 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
                (S_END_STEP + 0.02, T_OUT - 0.126, Z_EAVE + ROOF_SLOPE * 0.126),
                (S_END_STEP + 0.02, T_OUT + ov_w, ze_w),
                (cur_s, T_OUT + ov_w, ze_w),
            ], th=0.22)
        # Wing ridge cap along t = T_MID (starts cleanly outside CORE ridge cap -> 0 Slate_Cap SAT!)
        ext_b.add_box(wframe, s_mit(T_MID) + 0.24, S_END_STEP + 0.04, T_MID - 0.16, T_MID + 0.16,
                      Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")
        # Step-down brick gable end at s = S_END_STEP sealing main roof down to stepped pavilion roof!
        gx0, gx1 = S_END_STEP - 0.24, S_END_STEP
        pa0 = frame_to_world(wframe, gx0, T_IN + 0.04, Z_EAVE + 0.008)
        pa1 = frame_to_world(wframe, gx0, T_OUT - 0.04, Z_EAVE + 0.008)
        pa2 = frame_to_world(wframe, gx0, T_MID, Z_RIDGE - 0.14)
        pb0 = frame_to_world(wframe, gx1, T_IN + 0.04, Z_EAVE + 0.008)
        pb1 = frame_to_world(wframe, gx1, T_OUT - 0.04, Z_EAVE + 0.008)
        pb2 = frame_to_world(wframe, gx1, T_MID, Z_RIDGE - 0.14)
        if wframe != "NE":
            ext_b.add_poly_w([pa0, pa2, pa1], "DUHME_Brick")
            ext_b.add_poly_w([pb0, pb1, pb2], "DUHME_Brick")
            ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Slate_Cap")
            ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Slate_Cap")
        else:
            ext_b.add_poly_w([pa0, pa1, pa2], "DUHME_Brick")
            ext_b.add_poly_w([pb0, pb2, pb1], "DUHME_Brick")
            ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Slate_Cap")
            ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Slate_Cap")

        # Stepped wing-end pavilion roof (s = 29.05 .. 33.36, Z = 11.05 .. 16.28 m)
        add_pitched_roof_prism(ext_b, wframe, S_END_STEP + 0.03, S_END, T_END_IN, T_END_OUT, Z_EAVE, Z_END_RIDGE, axis="X",
                               ov_x0=0.0, ov_x1=0.18, ov_y0=0.26, ov_y1=0.26, gable_ends=(False, True))
        # Narrow attic window high in the wing-end gable peak strictly proud of brick gable (+0.012..+0.05)
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.044, 8.20, 9.02, 12.60, 13.95, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.060, 8.08, 9.14, 12.48, 12.59, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.060, 8.08, 9.14, 13.96, 14.08, "DUHME_Limestone")

    # =========================================================================
    # 7. 100% WATERTIGHT 22.5-DEG / 45-DEG CENTRAL CORE ROOF, SOUTH HERO GABLE,
    #    NORTH COURTYARD GABLE & HERO CHIMNEY (MATCHES esri_z20_duhme_aerial.jpg!)
    # =========================================================================
    ov_c = 0.28
    ze_c = Z_EAVE - ROOF_SLOPE * ov_c
    k_m = math.sqrt(2.0) - 1.0
    u_r_mit = 5.578
    u_s_eave = 8.273 + k_m * ov_c
    u_n_eave = 2.883 - k_m * ov_c
    # CORE E-W Main South Slopes (split cleanly along South Hero 45-deg valleys -> keeps F4 Hero Gable & upper window 100% open!)
    add_sloped_roof_quad(ext_b, "CORE", [
        (-u_s_eave + 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (-U_CORE_HALF - 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (-0.014, -6.50 - 0.012, Z_RIDGE),
        (-u_r_mit + 0.014, -6.50 - 0.012, Z_RIDGE),
    ], th=0.22)
    add_sloped_roof_quad(ext_b, "CORE", [
        (U_CORE_HALF + 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (u_s_eave - 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (u_r_mit - 0.014, -6.50 - 0.012, Z_RIDGE),
        (0.014, -6.50 - 0.012, Z_RIDGE),
    ], th=0.22)
    # CORE E-W Main North Slope (stops flush behind North Courtyard gable brick face -> ZERO dark eave bar cutting across North gable!)
    add_sloped_roof_quad(ext_b, "CORE", [
        (-u_r_mit + 0.014, -6.50 + 0.012, Z_RIDGE),
        (+u_r_mit - 0.014, -6.50 + 0.012, Z_RIDGE),
        (+U_NORTH_HALF - 0.014, V_NORTH_CORE - 0.020, Z_EAVE + ROOF_SLOPE * 0.020),
        (-U_NORTH_HALF + 0.014, V_NORTH_CORE - 0.020, Z_EAVE + ROOF_SLOPE * 0.020),
    ], th=0.22)
    # Continuous CORE E-W ridge cap connecting NW & NE wing ridges cleanly at Z = 17.00 m!
    ext_b.add_box("CORE", -u_r_mit - 0.14, u_r_mit + 0.14, -6.50 - 0.16, -6.50 + 0.16,
                  Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")

    # SOUTH HERO CROSS-GABLE ROOF (tucked cleanly 20 mm behind South Hero outer brick face -> ZERO Brick-Slate SAT!)
    v_hero_f = V_SOUTH_HERO + 0.022
    for side, ue in ((-1, -(U_CORE_HALF - 0.014)), (1, U_CORE_HALF - 0.014)):
        ur = side * 0.012
        add_sloped_roof_quad(ext_b, "CORE", [
            (ue, v_hero_f, Z_EAVE),
            (ue, V_SOUTH_FLANK, Z_EAVE),
            (ur, -6.50, Z_RIDGE),
            (ur, v_hero_f, Z_RIDGE),
        ], th=0.22)
    ext_b.add_box("CORE", -0.16, 0.16, v_hero_f, -6.50 - 0.17, Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")

    # NORTH COURTYARD PROJECTING GABLE BAY (exact coplanar valley meeting Core North Slope — ZERO coping SAT!)
    add_valley_gable_y(ext_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_EAVE, Z_N_BAY_RIDGE, front_ov=0.00)
    add_stone_coping_rake(ext_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_EAVE, Z_N_BAY_RIDGE,
                          ball_finials=True, owl_apex=False)
    # Recessed attic vent in North courtyard gable peak
    ext_b.add_box("CORE", -0.34, 0.34, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.044, 12.15, 13.15, "DUHME_Bronze_Dark")
    ext_b.add_box("CORE", -0.44, 0.44, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.060, 12.04, 12.14, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.44, 0.44, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.060, 13.16, 13.28, "DUHME_Limestone")

    # Tall Slender Tudor Brick Chimney on right slope of South Hero Gable (LiDAR 18.20 m, purdue_duhme_sq.jpg, sv_01!)
    add_tudor_chimney(ext_b, "CORE", 5.25, -11.45, 0.92, 0.92, 12.00, 18.20, pots=2)


# ---------------------------------------------------------------------------
# INTERIOR FURNITURE & ARCHITECTURAL CRAFT HELPERS (0 SAT, Museum-Grade!)
# ---------------------------------------------------------------------------
def add_ceiling_troffer(b: UVBuilder, frame: str, cx: float, cy: float, zc: float, sx: float = 0.72, sy: float = 0.72):
    b.add_box(frame, cx - 0.5 * sx - 0.04, cx + 0.5 * sx + 0.04, cy - 0.5 * sy - 0.04, cy + 0.5 * sy + 0.04,
              zc - 0.042, zc - 0.008, "DUHME_Trim_White")
    b.add_box(frame, cx - 0.5 * sx, cx + 0.5 * sx, cy - 0.5 * sy, cy + 0.5 * sy,
              zc - 0.056, zc - 0.044, "DUHME_Lamp_Warm")


def add_modern_chandelier(b: UVBuilder, frame: str, cx: float, cy: float, zc: float):
    """Photo-matched 2008 R&G Collaborative brushed-chrome 4-arm chandelier w/ glowing frosted cylinders (rgcollaborative_image1.jpg!)."""
    b.add_cyl(frame, cx, cy, zc - 0.52, zc - 0.01, 0.022, 0.022, 10, "DUHME_Chrome")
    b.add_cyl(frame, cx, cy, zc - 0.04, zc - 0.008, 0.09, 0.09, 12, "DUHME_Chrome")
    b.add_box(frame, cx - 0.38, cx + 0.38, cy - 0.02, cy + 0.02, zc - 0.56, zc - 0.52, "DUHME_Chrome")
    b.add_box(frame, cx - 0.02, cx + 0.02, cy - 0.38, cy + 0.38, zc - 0.56, zc - 0.52, "DUHME_Chrome")
    for dx, dy in ((-0.36, 0.0), (0.36, 0.0), (0.0, -0.36), (0.0, 0.36)):
        b.add_cyl(frame, cx + dx, cy + dy, zc - 0.51, zc - 0.28, 0.048, 0.052, 10, "DUHME_Lamp_Warm")


def add_framed_art(grx: UVBuilder, b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                   z0: float, z1: float, facing: str, tex_mat: str, frame_mat: str = "DUHME_Wood_Walnut"):
    """Framed artwork/signage strictly proud of interior walls with zero SAT overlap."""
    b.add_box(frame, x0, x1, y0, y1, z0, z1, frame_mat)
    pad = 0.045
    eps = 0.012
    if facing == "-Y":
        pts = [(x0 + pad, y0 - eps, z0 + pad), (x1 - pad, y0 - eps, z0 + pad),
               (x1 - pad, y0 - eps, z1 - pad), (x0 + pad, y0 - eps, z1 - pad)]
    elif facing == "+Y":
        pts = [(x1 - pad, y1 + eps, z0 + pad), (x0 + pad, y1 + eps, z0 + pad),
               (x0 + pad, y1 + eps, z1 - pad), (x1 - pad, y1 + eps, z1 - pad)]
    elif facing == "-X":
        pts = [(x0 - eps, y1 - pad, z0 + pad), (x0 - eps, y0 + pad, z0 + pad),
               (x0 - eps, y0 + pad, z1 - pad), (x0 - eps, y1 - pad, z1 - pad)]
    else:  # "+X"
        pts = [(x1 + eps, y0 + pad, z0 + pad), (x1 + eps, y1 - pad, z0 + pad),
               (x1 + eps, y1 - pad, z1 - pad), (x1 + eps, y0 + pad, z1 - pad)]
    if frame == "NE":
        pts = [pts[1], pts[0], pts[3], pts[2]]
    grx.add_quad_framed(frame, pts, tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])


def add_exit_sign(grx: UVBuilder, b: UVBuilder, frame: str, cx: float, cy: float, zc: float, axis: str = "X"):
    """Ceiling-hung glowing red EXIT sign."""
    z0, z1 = zc - 0.30, zc - 0.10
    if axis == "X":
        b.add_box(frame, cx - 0.22, cx + 0.22, cy - 0.03, cy + 0.03, z0, z1, "DUHME_Iron_Black")
        b.add_cyl(frame, cx, cy, z1 + 0.005, zc - 0.008, 0.012, 0.012, 6, "DUHME_Chrome")
        for sgn in (-1, 1):
            y = cy + sgn * 0.042
            pts = [(cx - 0.20, y, z0 + 0.02), (cx + 0.20, y, z0 + 0.02),
                   (cx + 0.20, y, z1 - 0.02), (cx - 0.20, y, z1 - 0.02)]
            if (sgn > 0) ^ (frame == "NE"):
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad_framed(frame, pts, "DUHME_Tex_Exit", [(0, 0), (1, 0), (1, 1), (0, 1)])
    else:
        b.add_box(frame, cx - 0.03, cx + 0.03, cy - 0.22, cy + 0.22, z0, z1, "DUHME_Iron_Black")
        b.add_cyl(frame, cx, cy, z1 + 0.005, zc - 0.008, 0.012, 0.012, 6, "DUHME_Chrome")
        for sgn in (-1, 1):
            x = cx + sgn * 0.042
            pts = [(x, cy - 0.20, z0 + 0.02), (x, cy + 0.20, z0 + 0.02),
                   (x, cy + 0.20, z1 - 0.02), (x, cy - 0.20, z1 - 0.02)]
            if (sgn < 0) ^ (frame == "NE"):
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad_framed(frame, pts, "DUHME_Tex_Exit", [(0, 0), (1, 0), (1, 1), (0, 1)])


def add_cased_door(b: UVBuilder, frame: str, c0: float, c1: float, t0: float, t1: float,
                   z0: float, z1: float, axis: str = "X", ajar_deg: float = 12.0,
                   mat: str = "DUHME_Wood_Oak", swing_dir: float = 1.0, plaque_dir: float = 0.0,
                   grx: UVBuilder = None, plaque_idx: int = -1):
    """Cased wooden interior doorway w/ sealed walnut head stop (0 header slit!), shaped brass L-levers & engraved room plaque."""
    jt = 0.038
    sd = 1.0 if swing_dir >= 0.0 else -1.0
    if axis == "X":
        b.add_box(frame, c0, c0 + jt, t0 - 0.012, t1 + 0.012, z0, z1 - jt - 0.024, "DUHME_Wood_Walnut")
        b.add_box(frame, c1 - jt, c1, t0 - 0.012, t1 + 0.012, z0, z1 - jt - 0.024, "DUHME_Wood_Walnut")
        # Deep head casing + integral door head-stop lip sealing 100% of any header light gap!
        b.add_box(frame, c0, c1, t0 - 0.012, t1 + 0.012, z1 - jt - 0.016, z1 + 0.030, "DUHME_Wood_Walnut")
        dw = (c1 - c0) - 2 * jt - 0.010
        tm = 0.5 * (t0 + t1)
        rad = math.radians(ajar_deg)
        hx, hy = c0 + jt + 0.005, tm
        dx, dy = math.cos(rad), sd * math.sin(rad)
        ex, ey = hx + dw * dx, hy + dw * dy
        nx, ny = -0.022 * dy, 0.022 * dx
        if ajar_deg == 0.0 and dw > 1.35:
            # Symmetrical paired double oak doors meeting at a dark-walnut center astragal w/ twin brass L-levers (0 header slit!)
            dm = 0.5 * (c0 + c1)
            b.add_box(frame, c0 + jt + 0.005, dm - 0.008, tm - 0.022, tm + 0.022, z0 + 0.006, z1 - jt - 0.017, mat)
            b.add_box(frame, dm + 0.008, c1 - jt - 0.005, tm - 0.022, tm + 0.022, z0 + 0.006, z1 - jt - 0.017, mat)
            b.add_box(frame, dm - 0.006, dm + 0.006, tm - 0.028, tm + 0.028, z0 + 0.006, z1 - jt - 0.017, "DUHME_Wood_Walnut")
            for lx_d, s_d in ((dm - 0.11, -1.0), (dm + 0.11, 1.0)):
                for lsgn in (-1.0, 1.0):
                    b.add_cyl(frame, lx_d, tm + lsgn * 0.036, z0 + 0.94, z0 + 1.03, 0.026, 0.026, 10, "DUHME_Brass")
                    b.add_box(frame, min(lx_d, lx_d + s_d * 0.11), max(lx_d, lx_d + s_d * 0.11),
                              tm + lsgn * 0.048 - 0.010, tm + lsgn * 0.048 + 0.010, z0 + 0.975, z0 + 1.000, "DUHME_Brass")
        else:
            b.add_prism(frame, [(hx - nx, hy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (hx + nx, hy + ny)],
                        z0 + 0.006, z1 - jt - 0.017, mat)
            # Shaped brass L-handle levers (backplate + stand-off + horizontal grip bar) on BOTH faces!
            lx, ly = hx + (dw - 0.11) * dx, hy + (dw - 0.11) * dy
            for lsgn in (-1.0, 1.0):
                rx_b, ry_b = lx + lsgn * 1.65 * nx, ly + lsgn * 1.65 * ny
                b.add_cyl(frame, rx_b, ry_b, z0 + 0.94, z0 + 1.03, 0.026, 0.026, 10, "DUHME_Brass")
                gx0, gy0 = lx + lsgn * 2.4 * nx, ly + lsgn * 2.4 * ny
                gx1, gy1 = gx0 - 0.11 * dx, gy0 - 0.11 * dy
                bnx, bny = 0.010 * dy, -0.010 * dx
                b.add_prism(frame, [(gx0 - bnx, gy0 - bny), (gx1 - bnx, gy1 - bny), (gx1 + bnx, gy1 + bny), (gx0 + bnx, gy0 + bny)],
                            z0 + 0.975, z0 + 1.000, "DUHME_Brass")
        if plaque_dir != 0.0:
            py0, py1 = (t1 + 0.014, t1 + 0.028) if plaque_dir > 0 else (t0 - 0.028, t0 - 0.014)
            b.add_box(frame, c1 + 0.06, c1 + 0.24, py0, py1, z0 + 1.44, z0 + 1.62, "DUHME_Wood_Tudor")
            if grx is not None and plaque_idx >= 0:
                r_p, c_p = divmod(plaque_idx % 16, 4)
                u0_p, u1_p = c_p * 0.25 + 0.01, (c_p + 1) * 0.25 - 0.01
                v0_p, v1_p = 1.0 - (r_p + 1) * 0.25 + 0.01, 1.0 - r_p * 0.25 - 0.01
                yp_f = (py1 + 0.008) if plaque_dir > 0 else (py0 - 0.008)
                pts_pq = [(c1 + 0.232, yp_f, z0 + 1.448), (c1 + 0.068, yp_f, z0 + 1.448),
                          (c1 + 0.068, yp_f, z0 + 1.612), (c1 + 0.232, yp_f, z0 + 1.612)] if plaque_dir > 0 else [
                          (c1 + 0.068, yp_f, z0 + 1.448), (c1 + 0.232, yp_f, z0 + 1.448),
                          (c1 + 0.232, yp_f, z0 + 1.612), (c1 + 0.068, yp_f, z0 + 1.612)]
                if frame == "NE":
                    pts_pq = [pts_pq[1], pts_pq[0], pts_pq[3], pts_pq[2]]
                grx.add_quad_framed(frame, pts_pq, "DUHME_Tex_RoomPlaque", [(u0_p, v0_p), (u1_p, v0_p), (u1_p, v1_p), (u0_p, v1_p)])
    else:
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c0, c0 + jt, z0, z1 - jt - 0.024, "DUHME_Wood_Walnut")
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c1 - jt, c1, z0, z1 - jt - 0.024, "DUHME_Wood_Walnut")
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c0, c1, z1 - jt - 0.016, z1 + 0.030, "DUHME_Wood_Walnut")
        dw = (c1 - c0) - 2 * jt - 0.010
        tm = 0.5 * (t0 + t1)
        rad = math.radians(ajar_deg)
        hx, hy = tm, c0 + jt + 0.005
        dx, dy = sd * math.sin(rad), math.cos(rad)
        ex, ey = hx + dw * dx, hy + dw * dy
        nx, ny = 0.022 * dy, -0.022 * dx
        if ajar_deg == 0.0 and dw > 1.35:
            # Symmetrical paired double oak doors meeting at a dark-walnut center astragal w/ twin brass L-levers (0 header slit!)
            dm = 0.5 * (c0 + c1)
            b.add_box(frame, tm - 0.022, tm + 0.022, c0 + jt + 0.005, dm - 0.008, z0 + 0.006, z1 - jt - 0.017, mat)
            b.add_box(frame, tm - 0.022, tm + 0.022, dm + 0.008, c1 - jt - 0.005, z0 + 0.006, z1 - jt - 0.017, mat)
            b.add_box(frame, tm - 0.028, tm + 0.028, dm - 0.006, dm + 0.006, z0 + 0.006, z1 - jt - 0.017, "DUHME_Wood_Walnut")
            for ly_d, s_d in ((dm - 0.11, -1.0), (dm + 0.11, 1.0)):
                for lsgn in (-1.0, 1.0):
                    b.add_cyl(frame, tm + lsgn * 0.036, ly_d, z0 + 0.94, z0 + 1.03, 0.026, 0.026, 10, "DUHME_Brass")
                    b.add_box(frame, tm + lsgn * 0.048 - 0.010, tm + lsgn * 0.048 + 0.010,
                              min(ly_d, ly_d + s_d * 0.11), max(ly_d, ly_d + s_d * 0.11), z0 + 0.975, z0 + 1.000, "DUHME_Brass")
        else:
            b.add_prism(frame, [(hx - nx, hy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (hx + nx, hy + ny)],
                        z0 + 0.006, z1 - jt - 0.017, mat)
            lx, ly = hx + (dw - 0.11) * dx, hy + (dw - 0.11) * dy
            for lsgn in (-1.0, 1.0):
                rx_b, ry_b = lx + lsgn * 1.65 * nx, ly + lsgn * 1.65 * ny
                b.add_cyl(frame, rx_b, ry_b, z0 + 0.94, z0 + 1.03, 0.026, 0.026, 10, "DUHME_Brass")
                gx0, gy0 = lx + lsgn * 2.4 * nx, ly + lsgn * 2.4 * ny
                gx1, gy1 = gx0 - 0.11 * dx, gy0 - 0.11 * dy
                bnx, bny = -0.010 * dy, 0.010 * dx
                b.add_prism(frame, [(gx0 - bnx, gy0 - bny), (gx1 - bnx, gy1 - bny), (gx1 + bnx, gy1 + bny), (gx0 + bnx, gy0 + bny)],
                            z0 + 0.975, z0 + 1.000, "DUHME_Brass")
        if plaque_dir != 0.0:
            px0, px1 = (t1 + 0.014, t1 + 0.028) if plaque_dir > 0 else (t0 - 0.028, t0 - 0.014)
            b.add_box(frame, px0, px1, c1 + 0.06, c1 + 0.24, z0 + 1.44, z0 + 1.62, "DUHME_Wood_Tudor")


def add_elevator_portal(b: UVBuilder, frame: str, xc: float, y_wall: float, out_dir: float, z0: float):
    """3-sided brushed-steel elevator portal, split sliding stainless doors, hall call station & glowing amber indicator."""
    od = out_dir
    def yr(d0, d1):
        return tuple(sorted((y_wall + od * d0, y_wall + od * d1)))
    # Outer brushed-steel surround strictly proud (+0.012..+0.075, side jambs stop cleanly below transom -> 0 Steel-Steel SAT!)
    f0, f1 = yr(0.012, 0.075)
    b.add_box(frame, xc - 0.72, xc - 0.58, f0, f1, z0 + 0.028, z0 + 2.112, "DUHME_Steel_Brushed")
    b.add_box(frame, xc + 0.58, xc + 0.72, f0, f1, z0 + 0.028, z0 + 2.112, "DUHME_Steel_Brushed")
    b.add_box(frame, xc - 0.72, xc + 0.72, f0, f1, z0 + 2.12, z0 + 2.26, "DUHME_Steel_Brushed")
    # Recessed sliding doors (clear of wall & threshold!)
    d0, d1 = yr(0.012, 0.045)
    b.add_box(frame, xc - 0.57, xc - 0.012, d0, d1, z0 + 0.028, z0 + 2.11, "DUHME_Chrome")
    b.add_box(frame, xc + 0.012, xc + 0.57, d0, d1, z0 + 0.028, z0 + 2.11, "DUHME_Chrome")
    # Grooved threshold sill
    s0, s1 = yr(0.012, 0.11)
    b.add_box(frame, xc - 0.72, xc + 0.72, s0, s1, z0 + 0.008, z0 + 0.022, "DUHME_Steel_Brushed")
    # Glowing amber floor indicator above transom
    i0, i1 = yr(0.078, 0.095)
    b.add_box(frame, xc - 0.18, xc + 0.18, i0, i1, z0 + 2.15, z0 + 2.23, "DUHME_LED_Amber")
    # Hall call button faceplate on right jamb
    c0, c1 = yr(0.014, 0.036)
    b.add_box(frame, xc + 0.80, xc + 0.94, c0, c1, z0 + 1.02, z0 + 1.28, "DUHME_Brass")
    c2, c3 = yr(0.038, 0.052)
    b.add_box(frame, xc + 0.85, xc + 0.89, c2, c3, z0 + 1.18, z0 + 1.22, "DUHME_LED_Amber")
    b.add_box(frame, xc + 0.85, xc + 0.89, c2, c3, z0 + 1.08, z0 + 1.12, "DUHME_LED_Amber")


def add_beveled_sofa(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, width: float,
                     facing: str, base_mat: str = "DUHME_Tex_Floral", seat_mat: str = "DUHME_Fabric_Cream",
                     pillow_mat: str = "DUHME_Fabric_Crimson", pillows: bool = True):
    """Plush rounded modern/Tudor sofa w/ steel legs, smooth 5-ring rounded cushions & plush corner pillows (0 SAT!)."""
    depth = 0.88
    def bev_cush(x0, x1, y0, y1, za, zb, cm):
        b.add_soft_cushion(frame, x0, x1, y0, y1, za, zb, cm, r_bev=0.040)

    def add_sq_pillow(px, py, pz, w_p, t_p, h_p, axis_p, pm):
        if axis_p == "X":
            b.add_soft_cushion(frame, px - 0.5 * w_p, px + 0.5 * w_p, py - 0.5 * t_p, py + 0.5 * t_p, pz, pz + h_p, pm, r_bev=0.036)
        else:
            b.add_soft_cushion(frame, px - 0.5 * t_p, px + 0.5 * t_p, py - 0.5 * w_p, py + 0.5 * w_p, pz, pz + h_p, pm, r_bev=0.036)

    if facing in ("+Y", "-Y"):
        x0, x1 = cx - 0.5 * width, cx + 0.5 * width
        y0, y1 = cy - 0.5 * depth, cy + 0.5 * depth
        for lx in (x0 + 0.06, x1 - 0.11):
            for ly in (y0 + 0.06, y1 - 0.11):
                b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.14, "DUHME_Steel_Brushed")
        b.add_box(frame, x0, x1, y0, y1, z0 + 0.146, z0 + 0.28, "DUHME_Wood_Walnut")
        b.add_soft_cushion(frame, x0, x0 + 0.18, y0, y1, z0 + 0.288, z0 + 0.62, base_mat, r_bev=0.034)
        b.add_soft_cushion(frame, x1 - 0.18, x1, y0, y1, z0 + 0.288, z0 + 0.62, base_mat, r_bev=0.034)
        by0, by1 = (y0, y0 + 0.20) if facing == "+Y" else (y1 - 0.20, y1)
        sy0, sy1 = (y0 + 0.21, y1 - 0.02) if facing == "+Y" else (y0 + 0.02, y1 - 0.21)
        b.add_soft_cushion(frame, x0 + 0.19, x1 - 0.19, by0, by1, z0 + 0.288, z0 + 0.80, base_mat, r_bev=0.034)
        n_c = max(1, int(round((width - 0.38) / 0.65)))
        cw = (width - 0.38 - (n_c - 1) * 0.016) / n_c
        for k in range(n_c):
            ca = x0 + 0.19 + k * (cw + 0.016)
            cb = ca + cw
            bev_cush(ca, cb, sy0, sy1, z0 + 0.288, z0 + 0.45, seat_mat)
            bby0, bby1 = (by1 + 0.01, by1 + 0.15) if facing == "+Y" else (by0 - 0.15, by0 - 0.01)
            bev_cush(ca + 0.008, cb - 0.008, bby0, bby1, z0 + 0.46, z0 + 0.84, base_mat)
        if pillows and width >= 1.5:
            pyc = (by1 + 0.215) if facing == "+Y" else (by0 - 0.215)
            add_sq_pillow(x0 + 0.34, pyc, z0 + 0.460, 0.27, 0.11, 0.24, "X", pillow_mat)
            add_sq_pillow(x1 - 0.34, pyc, z0 + 0.460, 0.27, 0.11, 0.24, "X", pillow_mat)
    else:
        y0, y1 = cy - 0.5 * width, cy + 0.5 * width
        x0, x1 = cx - 0.5 * depth, cx + 0.5 * depth
        for lx in (x0 + 0.06, x1 - 0.11):
            for ly in (y0 + 0.06, y1 - 0.11):
                b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.14, "DUHME_Steel_Brushed")
        b.add_box(frame, x0, x1, y0, y1, z0 + 0.146, z0 + 0.28, "DUHME_Wood_Walnut")
        b.add_soft_cushion(frame, x0, x1, y0, y0 + 0.18, z0 + 0.288, z0 + 0.62, base_mat, r_bev=0.034)
        b.add_soft_cushion(frame, x0, x1, y1 - 0.18, y1, z0 + 0.288, z0 + 0.62, base_mat, r_bev=0.034)
        bx0, bx1 = (x0, x0 + 0.20) if facing == "+X" else (x1 - 0.20, x1)
        sx0, sx1 = (x0 + 0.21, x1 - 0.02) if facing == "+X" else (x0 + 0.02, x1 - 0.21)
        b.add_soft_cushion(frame, bx0, bx1, y0 + 0.19, y1 - 0.19, z0 + 0.288, z0 + 0.80, base_mat, r_bev=0.034)
        n_c = max(1, int(round((width - 0.38) / 0.65)))
        cw = (width - 0.38 - (n_c - 1) * 0.016) / n_c
        for k in range(n_c):
            ca = y0 + 0.19 + k * (cw + 0.016)
            cb = ca + cw
            bev_cush(sx0, sx1, ca, cb, z0 + 0.288, z0 + 0.45, seat_mat)
            bbx0, bbx1 = (bx1 + 0.01, bx1 + 0.15) if facing == "+X" else (bx0 - 0.15, bx0 - 0.01)
            bev_cush(bbx0, bbx1, ca + 0.008, cb - 0.008, z0 + 0.46, z0 + 0.84, base_mat)
        if pillows and width >= 1.5:
            pxc = (bx1 + 0.215) if facing == "+X" else (bx0 - 0.215)
            add_sq_pillow(pxc, y0 + 0.34, z0 + 0.460, 0.27, 0.11, 0.24, "Y", pillow_mat)
            add_sq_pillow(pxc, y1 - 0.34, z0 + 0.460, 0.27, 0.11, 0.24, "Y", pillow_mat)


def add_ottoman(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, sx: float = 0.85, sy: float = 0.65):
    """Photo-matched smooth-beveled black leather lounge ottoman w/ brushed steel legs (rgcollaborative_image1.jpg!)."""
    x0, x1 = cx - 0.5 * sx, cx + 0.5 * sx
    y0, y1 = cy - 0.5 * sy, cy + 0.5 * sy
    for lx in (x0 + 0.06, x1 - 0.11):
        for ly in (y0 + 0.06, y1 - 0.11):
            b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.18, "DUHME_Steel_Brushed")
    b.add_soft_cushion(frame, x0, x1, y0, y1, z0 + 0.188, z0 + 0.41, "DUHME_Leather_Black", r_bev=0.036)


def add_contoured_chair(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, facing: str = "+Y",
                        frame_mat: str = "DUHME_Wood_Walnut", seat_mat: str = "DUHME_Leather_Cognac"):
    """Sculpted wood-framed slat-back chair w/ tapered legs, cushioned seat pad, twin stiles & dual curved slats (0 L-slabs!)."""
    for lx in (cx - 0.17, cx + 0.17):
        for ly in (cy - 0.17, cy + 0.17):
            b.add_cyl(frame, lx, ly, z0 + 0.008, z0 + 0.445, 0.015, 0.020, 8, frame_mat)
    # Cushioned seat pad
    b.add_soft_cushion(frame, cx - 0.20, cx + 0.20, cy - 0.20, cy + 0.20, z0 + 0.450, z0 + 0.505, seat_mat, r_bev=0.016)
    # Twin vertical back stiles + dual contoured horizontal back rails (no solid plank L-slab!)
    if facing in ("+Y", "-Y"):
        by = (cy - 0.18) if facing == "+Y" else (cy + 0.18)
        for sx in (cx - 0.17, cx + 0.17):
            b.add_box(frame, sx - 0.018, sx + 0.018, by - 0.018, by + 0.018, z0 + 0.508, z0 + 0.89, frame_mat)
        b.add_soft_cushion(frame, cx - 0.15, cx + 0.15, by - 0.016, by + 0.016, z0 + 0.62, z0 + 0.71, frame_mat, r_bev=0.008)
        b.add_soft_cushion(frame, cx - 0.15, cx + 0.15, by - 0.016, by + 0.016, z0 + 0.78, z0 + 0.88, frame_mat, r_bev=0.010)
    else:
        bx = (cx - 0.18) if facing == "+X" else (cx + 0.18)
        for sy in (cy - 0.17, cy + 0.17):
            b.add_box(frame, bx - 0.018, bx + 0.018, sy - 0.018, sy + 0.018, z0 + 0.508, z0 + 0.89, frame_mat)
        b.add_soft_cushion(frame, bx - 0.016, bx + 0.016, cy - 0.15, cy + 0.15, z0 + 0.62, z0 + 0.71, frame_mat, r_bev=0.008)
        b.add_soft_cushion(frame, bx - 0.016, bx + 0.016, cy - 0.15, cy + 0.15, z0 + 0.78, z0 + 0.88, frame_mat, r_bev=0.010)


def add_wardrobe(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, open_dir: str = "+X"):
    """Paneled double-door oak student wardrobe w/ recessed Shaker walnut door panels, crown cap & twin brass pulls!"""
    b.add_box(frame, x0, x1, y0, y1, z0 + 0.008, z1 - 0.04, "DUHME_Wood_Oak")
    b.add_box(frame, x0 - 0.015, x1 + 0.015, y0 - 0.015, y1 + 0.015, z1 - 0.032, z1, "DUHME_Wood_Walnut")
    if open_dir in ("+X", "-X"):
        dx0, dx1 = (x1 + 0.008, x1 + 0.024) if open_dir == "+X" else (x0 - 0.024, x0 - 0.008)
        px0, px1 = (x1 + 0.030, x1 + 0.046) if open_dir == "+X" else (x0 - 0.046, x0 - 0.030)
        ym = 0.5 * (y0 + y1)
        b.add_box(frame, dx0, dx1, y0 + 0.04, ym - 0.016, z0 + 0.10, z1 - 0.08, "DUHME_Wood_Walnut")
        b.add_box(frame, dx0, dx1, ym + 0.016, y1 - 0.04, z0 + 0.10, z1 - 0.08, "DUHME_Wood_Walnut")
        b.add_box(frame, px0, px1, ym - 0.075, ym - 0.055, z0 + 0.94, z0 + 1.18, "DUHME_Brass")
        b.add_box(frame, px0, px1, ym + 0.055, ym + 0.075, z0 + 0.94, z0 + 1.18, "DUHME_Brass")
    else:
        dy0, dy1 = (y1 + 0.008, y1 + 0.024) if open_dir == "+Y" else (y0 - 0.024, y0 - 0.008)
        py0, py1 = (y1 + 0.030, y1 + 0.046) if open_dir == "+Y" else (y0 - 0.046, y0 - 0.030)
        xm = 0.5 * (x0 + x1)
        b.add_box(frame, x0 + 0.04, xm - 0.016, dy0, dy1, z0 + 0.10, z1 - 0.08, "DUHME_Wood_Walnut")
        b.add_box(frame, xm + 0.016, x1 - 0.04, dy0, dy1, z0 + 0.10, z1 - 0.08, "DUHME_Wood_Walnut")
        b.add_box(frame, xm - 0.075, xm - 0.055, py0, py1, z0 + 0.94, z0 + 1.18, "DUHME_Brass")
        b.add_box(frame, xm + 0.055, xm + 0.075, py0, py1, z0 + 0.94, z0 + 1.18, "DUHME_Brass")


def add_stocked_bookcase(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                         z0: float, z1: float, open_dir: str = "+Y"):
    """Open-fronted 4-shelf walnut bookcase stocked with colorful books (0 SAT!)."""
    if open_dir in ("+Y", "-Y"):
        by0, by1 = (y0, y0 + 0.05) if open_dir == "+Y" else (y1 - 0.05, y1)
        sy0, sy1 = (y0 + 0.06, y1) if open_dir == "+Y" else (y0, y1 - 0.06)
        b.add_box(frame, x0, x1, by0, by1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x0, x0 + 0.06, sy0, sy1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x1 - 0.06, x1, sy0, sy1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1, z0 + 0.008, z0 + 0.10, "DUHME_Wood_Walnut")
        b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1, z1 - 0.06, z1, "DUHME_Wood_Walnut")
        n_sh = 4
        sh_h = (z1 - z0 - 0.20) / n_sh
        n_bk = max(4, int((x1 - x0 - 0.22) / 0.14))
        for si in range(n_sh):
            bz = z0 + 0.11 + si * sh_h
            if si > 0:
                b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1 - 0.01, bz - 0.03, bz, "DUHME_Wood_Walnut")
            for k in range(n_bk):
                bx = x0 + 0.10 + k * 0.135
                if bx + 0.11 > x1 - 0.08:
                    break
                bh = min(sh_h - 0.08, 0.20 + 0.03 * ((k * 3 + si) % 4))
                b.add_box(frame, bx, bx + 0.11, sy0 + 0.02, sy1 - 0.05, bz + 0.008, bz + bh, f"DUHME_Book_{(k + si * 2) % 5}")
    else:
        bx0, bx1 = (x0, x0 + 0.05) if open_dir == "+X" else (x1 - 0.05, x1)
        sx0, sx1 = (x0 + 0.06, x1) if open_dir == "+X" else (x0, x1 - 0.06)
        b.add_box(frame, bx0, bx1, y0, y1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0, y0 + 0.06, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y1 - 0.06, y1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0 + 0.07, y1 - 0.07, z0 + 0.008, z0 + 0.10, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0 + 0.07, y1 - 0.07, z1 - 0.06, z1, "DUHME_Wood_Walnut")
        n_sh = 4
        sh_h = (z1 - z0 - 0.20) / n_sh
        n_bk = max(4, int((y1 - y0 - 0.22) / 0.14))
        for si in range(n_sh):
            bz = z0 + 0.11 + si * sh_h
            if si > 0:
                b.add_box(frame, sx0, sx1 - 0.01, y0 + 0.07, y1 - 0.07, bz - 0.03, bz, "DUHME_Wood_Walnut")
            for k in range(n_bk):
                by = y0 + 0.10 + k * 0.135
                if by + 0.11 > y1 - 0.08:
                    break
                bh = min(sh_h - 0.08, 0.20 + 0.03 * ((k * 3 + si) % 4))
                b.add_box(frame, sx0 + 0.02, sx1 - 0.05, by, by + 0.11, bz + 0.008, bz + bh, f"DUHME_Book_{(k + si * 2) % 5}")


def add_study_desk(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, axis: str = "X", chair_side: float = 1.0):
    """Articulated 3-drawer oak student desk w/ sleek black laptop, brass lamp & oak slat-back chair."""
    if axis == "X":
        b.add_box(frame, cx - 0.62, cx + 0.62, cy - 0.32, cy + 0.32, z0 + 0.72, z0 + 0.76, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.60, cx - 0.26, cy - 0.29, cy + 0.29, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        for di in range(3):
            dz = z0 + 0.08 + di * 0.20
            fy0, fy1 = (cy + 0.295, cy + 0.312) if chair_side > 0 else (cy - 0.312, cy - 0.295)
            b.add_box(frame, cx - 0.56, cx - 0.30, fy0, fy1, dz, dz + 0.16, "DUHME_Wood_Walnut")
        b.add_box(frame, cx + 0.54, cx + 0.60, cy - 0.29, cy + 0.29, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        # Laptop w/ jet-black OLED screen
        b.add_box(frame, cx - 0.06, cx + 0.30, cy - 0.12, cy + 0.12, z0 + 0.768, z0 + 0.788, "DUHME_Iron_Black")
        sy = cy - 0.11 if chair_side > 0 else cy + 0.09
        b.add_box(frame, cx - 0.06, cx + 0.30, sy, sy + 0.02, z0 + 0.790, z0 + 1.02, "DUHME_Screen_OLED")
        # Brass desk lamp
        b.add_cyl(frame, cx - 0.42, cy - chair_side * 0.12, z0 + 0.768, z0 + 1.04, 0.065, 0.022, 10, "DUHME_Brass")
        b.add_cyl(frame, cx - 0.42, cy - chair_side * 0.12, z0 + 1.04, z0 + 1.22, 0.13, 0.08, 12, "DUHME_Lamp_Warm")
        # Contoured slat-back study chair (zero 2-plank L-slab!)
        ch_y = cy + chair_side * 0.52
        add_contoured_chair(b, frame, cx + 0.10, ch_y, z0, facing=("-Y" if chair_side > 0 else "+Y"),
                            frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")
    else:
        b.add_box(frame, cx - 0.32, cx + 0.32, cy - 0.62, cy + 0.62, z0 + 0.72, z0 + 0.76, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.29, cx + 0.29, cy - 0.60, cy - 0.26, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.29, cx + 0.29, cy + 0.54, cy + 0.60, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.12, cx + 0.12, cy - 0.06, cy + 0.30, z0 + 0.768, z0 + 0.788, "DUHME_Iron_Black")
        sx = cx - 0.11 if chair_side > 0 else cx + 0.09
        b.add_box(frame, sx, sx + 0.02, cy - 0.06, cy + 0.30, z0 + 0.790, z0 + 1.02, "DUHME_Screen_OLED")
        ch_x = cx + chair_side * 0.52
        add_contoured_chair(b, frame, ch_x, cy + 0.10, z0, facing=("-X" if chair_side > 0 else "+X"),
                            frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")


def add_twin_bed(b: UVBuilder, frame: str, x0: float, y0: float, z0: float, orient: str = "X", quilt: str = "DUHME_Fabric_Crimson"):
    """Sculpted oak student bed w/ paneled headboard, layered folded duvet turn-down & twin plump rounded pillows!"""
    if orient == "X":
        b.add_box(frame, x0, x0 + 0.06, y0, y0 + 1.04, z0 + 0.008, z0 + 1.06, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 1.96, x0 + 2.02, y0, y0 + 1.04, z0 + 0.008, z0 + 0.58, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.065, x0 + 1.955, y0 + 0.02, y0 + 1.02, z0 + 0.22, z0 + 0.38, "DUHME_Wood_Oak")
        b.add_soft_cushion(frame, x0 + 0.08, x0 + 1.94, y0 + 0.04, y0 + 1.00, z0 + 0.388, z0 + 0.55, "DUHME_Trim_White", r_bev=0.022)
        b.add_soft_cushion(frame, x0 + 0.62, x0 + 1.95, y0 + 0.03, y0 + 1.01, z0 + 0.556, z0 + 0.62, quilt, r_bev=0.022)
        # Folded cream sheet turn-down cuff + twin plump pillows
        b.add_soft_cushion(frame, x0 + 0.48, x0 + 0.64, y0 + 0.035, y0 + 1.005, z0 + 0.560, z0 + 0.635, "DUHME_Fabric_Cream", r_bev=0.020)
        b.add_ellipsoid(frame, x0 + 0.26, y0 + 0.30, z0 + 0.615, 0.16, 0.21, 0.075, "DUHME_Trim_White", 12, 6)
        b.add_ellipsoid(frame, x0 + 0.26, y0 + 0.74, z0 + 0.615, 0.16, 0.21, 0.075, "DUHME_Trim_White", 12, 6)
    else:
        b.add_box(frame, x0, x0 + 1.04, y0, y0 + 0.06, z0 + 0.008, z0 + 1.06, "DUHME_Wood_Oak")
        b.add_box(frame, x0, x0 + 1.04, y0 + 1.96, y0 + 2.02, z0 + 0.008, z0 + 0.58, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.02, x0 + 1.02, y0 + 0.065, y0 + 1.955, z0 + 0.22, z0 + 0.38, "DUHME_Wood_Oak")
        b.add_soft_cushion(frame, x0 + 0.04, x0 + 1.00, y0 + 0.08, y0 + 1.94, z0 + 0.388, z0 + 0.55, "DUHME_Trim_White", r_bev=0.022)
        b.add_soft_cushion(frame, x0 + 0.03, x0 + 1.01, y0 + 0.62, y0 + 1.95, z0 + 0.556, z0 + 0.62, quilt, r_bev=0.022)
        b.add_soft_cushion(frame, x0 + 0.035, x0 + 1.005, y0 + 0.48, y0 + 0.64, z0 + 0.560, z0 + 0.635, "DUHME_Fabric_Cream", r_bev=0.020)
        b.add_ellipsoid(frame, x0 + 0.30, y0 + 0.26, z0 + 0.615, 0.21, 0.16, 0.075, "DUHME_Trim_White", 12, 6)
        b.add_ellipsoid(frame, x0 + 0.74, y0 + 0.26, z0 + 0.615, 0.21, 0.16, 0.075, "DUHME_Trim_White", 12, 6)


def add_community_bath(b: UVBuilder, gls: UVBuilder, coll, root, frame: str,
                       x0: float, x1: float, y0: float, y1: float, z0: float, zc: float, tag: str):
    """4-wall subway-tile community bathroom w/ true 3D hollow recessed porcelain vanity sinks, curved goosenecks,
    reflective mirror, soap/paper-towel dispensers, waste bin, floor-pilastered stalls w/ ajar door & walk-in shower!"""
    # Tiled bath floor & 4-wall subway-tile wainscot (strictly clear of window sills & partitions -> 0 SAT!)
    b.add_box(frame, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0 + 0.006, z0 + 0.018, "DUHME_Tile_BathFloor")
    wt = 1.18
    b.add_box(frame, x0 + 0.01, x0 + 0.032, y0 + 0.04, y1 - 0.04, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    b.add_box(frame, x1 - 0.032, x1 - 0.01, y0 + 0.04, y1 - 0.04, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    b.add_box(frame, x0 + 0.04, x1 - 0.04, y1 - 0.032, y1 - 0.01, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    # Vanity along x0 wall (x0+0.04 .. x0+0.62, y0+0.35 .. y1-0.35)
    vy0, vy1 = y0 + 0.35, min(y1 - 0.35, y0 + 2.85)
    # Lower oak cabinet stops cleanly BELOW recessed porcelain sink bowls (z0 + 0.64) + seamless upper front/end apron fascia (z0 + 0.648..0.792)!
    b.add_box(frame, x0 + 0.045, x0 + 0.58, vy0, vy1, z0 + 0.024, z0 + 0.64, "DUHME_Wood_Oak")
    b.add_box(frame, x0 + 0.505, x0 + 0.58, vy0, vy1, z0 + 0.648, z0 + 0.792, "DUHME_Wood_Oak")
    b.add_box(frame, x0 + 0.045, x0 + 0.495, vy0, vy0 + 0.04, z0 + 0.648, z0 + 0.792, "DUHME_Wood_Oak")
    b.add_box(frame, x0 + 0.045, x0 + 0.495, vy1 - 0.04, vy1, z0 + 0.648, z0 + 0.792, "DUHME_Wood_Oak")
    n_dr = 4 if (vy1 - vy0) > 1.7 else 2
    dr_w = (vy1 - vy0 - 0.08 - (n_dr - 1) * 0.03) / n_dr
    for di in range(n_dr):
        da = vy0 + 0.04 + di * (dr_w + 0.03)
        db = da + dr_w
        b.add_box(frame, x0 + 0.588, x0 + 0.606, da, db, z0 + 0.08, z0 + 0.58, "DUHME_Wood_Walnut")
        py_pull = db - 0.06 if (di % 2 == 0) else da + 0.06
        b.add_box(frame, x0 + 0.614, x0 + 0.630, py_pull - 0.012, py_pull + 0.012, z0 + 0.36, z0 + 0.52, "DUHME_Chrome")
    # Granite countertop punched with 2 sink openings!
    sy_mids = [vy0 + 0.55, vy1 - 0.55] if (vy1 - vy0) > 1.7 else [0.5 * (vy0 + vy1)]
    # Top granite frame strips around recessed white porcelain sinks (z0 + 0.80 .. z0 + 0.85)
    b.add_box(frame, x0 + 0.045, x0 + 0.16, vy0, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    b.add_box(frame, x0 + 0.50, x0 + 0.62, vy0, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    prev_y = vy0
    for scy in sy_mids:
        b.add_box(frame, x0 + 0.165, x0 + 0.495, prev_y, scy - 0.23, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
        # True 3D hollow recessed pure-white porcelain sink basin (bottom + 4 sloping/vertical rim walls!)
        b.add_box(frame, x0 + 0.17, x0 + 0.49, scy - 0.22, scy + 0.22, z0 + 0.66, z0 + 0.69, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.17, x0 + 0.21, scy - 0.22, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.45, x0 + 0.49, scy - 0.22, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.215, x0 + 0.445, scy - 0.22, scy - 0.18, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.215, x0 + 0.445, scy + 0.18, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        # Chrome drain + curved gooseneck faucet + soap dispenser
        b.add_cyl(frame, x0 + 0.33, scy, z0 + 0.692, z0 + 0.702, 0.032, 0.032, 10, "DUHME_Chrome")
        b.add_cyl(frame, x0 + 0.11, scy, z0 + 0.856, z0 + 1.04, 0.016, 0.014, 8, "DUHME_Chrome")
        b.add_box(frame, x0 + 0.11, x0 + 0.25, scy - 0.014, scy + 0.014, z0 + 1.02, z0 + 1.05, "DUHME_Chrome")
        b.add_cyl(frame, x0 + 0.24, scy, z0 + 0.96, z0 + 1.03, 0.012, 0.014, 8, "DUHME_Chrome")
        b.add_box(frame, x0 + 0.04, x0 + 0.11, scy + 0.28, scy + 0.37, z0 + 1.02, z0 + 1.18, "DUHME_Steel_Brushed")  # soap
        prev_y = scy + 0.23
    b.add_box(frame, x0 + 0.165, x0 + 0.495, prev_y, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    # Reflective vanity mirror + linear LED vanity light bar
    b.add_box(frame, x0 + 0.038, x0 + 0.062, vy0 + 0.06, vy1 - 0.06, z0 + 1.22, z0 + 2.08, "DUHME_Mirror")
    b.add_box(frame, x0 + 0.042, x0 + 0.10, vy0 + 0.15, vy1 - 0.15, z0 + 2.12, z0 + 2.20, "DUHME_Lamp_Warm")
    # Paper-towel dispenser & stainless waste bin
    b.add_box(frame, x0 + 0.04, x0 + 0.16, vy1 + 0.08, vy1 + 0.32, z0 + 1.24, z0 + 1.62, "DUHME_Steel_Brushed")
    b.add_box(frame, x0 + 0.06, x0 + 0.38, vy1 + 0.06, vy1 + 0.36, z0 + 0.024, z0 + 0.56, "DUHME_Steel_Brushed")
    # 2 COMPLETELY ENCLOSED 3-Sided Floor-Pilastered Toilet Stalls along x1 wall (ZERO exposed/open toilets!)
    stall_divs = [y0 + 0.18, y0 + 1.22, y0 + 2.26]
    if stall_divs[-1] <= y1 - 0.12:
        for yd in stall_divs:
            # Full-depth side divider panel + floor-anchored front pilaster (divider stops 12 mm behind pilaster -> 0 SAT!)
            b.add_box(frame, x1 - 1.248, x1 - 0.04, yd - 0.020, yd + 0.020, z0 + 0.24, z0 + 1.98, "DUHME_Stall_Slate")
            b.add_box(frame, x1 - 1.38, x1 - 1.26, yd - 0.030, yd + 0.030, z0 + 0.024, z0 + 2.06, "DUHME_Stall_Slate")
        # Continuous brushed-chrome overhead headrail tying all 3 pilasters together
        b.add_box(frame, x1 - 1.36, x1 - 1.28, stall_divs[0] - 0.02, stall_divs[-1] + 0.02, z0 + 2.068, z0 + 2.11, "DUHME_Chrome")
        # Stall 1 Door (CLOSED w/ chrome slide-latch) & Stall 2 Door (AJAR 34 deg inward showing connected porcelain toilet!)
        b.add_box(frame, x1 - 1.345, x1 - 1.295, stall_divs[0] + 0.045, stall_divs[1] - 0.045, z0 + 0.26, z0 + 1.96, "DUHME_Stall_Slate")
        b.add_box(frame, x1 - 1.372, x1 - 1.352, stall_divs[1] - 0.14, stall_divs[1] - 0.06, z0 + 1.04, z0 + 1.10, "DUHME_Chrome")
        # Stall 2 Door hinged at (x1 - 1.32, stall_divs[1] + 0.045), ajar 34 deg inward into Stall 2
        d2_w = (stall_divs[2] - stall_divs[1]) - 0.09
        rad2 = math.radians(34.0)
        hx2, hy2 = x1 - 1.32, stall_divs[1] + 0.045
        ex2, ey2 = hx2 + d2_w * math.sin(rad2), hy2 + d2_w * math.cos(rad2)
        nx2, ny2 = 0.022 * math.cos(rad2), -0.022 * math.sin(rad2)
        b.add_prism(frame, [(hx2 - nx2, hy2 - ny2), (ex2 - nx2, ey2 - ny2), (ex2 + nx2, ey2 + ny2), (hx2 + nx2, hy2 + ny2)],
                    z0 + 0.26, z0 + 1.96, "DUHME_Stall_Slate")
        # 2 Connected 2-Piece Sculpted Porcelain Toilets (solid rear deck bridging bowl & tank -> ZERO floating tank gap!) + TP dispensers!
        for si in range(2):
            sy = 0.5 * (stall_divs[si] + stall_divs[si + 1])
            b.add_cyl(frame, x1 - 0.46, sy, z0 + 0.024, z0 + 0.38, 0.14, 0.18, 12, "DUHME_Porcelain")
            b.add_box(frame, x1 - 0.44, x1 - 0.06, sy - 0.15, sy + 0.15, z0 + 0.30, z0 + 0.415, "DUHME_Porcelain")  # connected deck!
            b.add_ellipsoid(frame, x1 - 0.50, sy, z0 + 0.41, 0.22, 0.18, 0.055, "DUHME_Porcelain", 12, 6)
            b.add_box(frame, x1 - 0.25, x1 - 0.06, sy - 0.20, sy + 0.20, z0 + 0.422, z0 + 0.83, "DUHME_Porcelain")
            b.add_box(frame, x1 - 0.26, x1 - 0.055, sy - 0.21, sy + 0.21, z0 + 0.836, z0 + 0.868, "DUHME_Porcelain")  # tank lid
            b.add_cyl(frame, x1 - 0.265, sy + 0.16, z0 + 0.74, z0 + 0.78, 0.015, 0.015, 6, "DUHME_Chrome")
            # Wall-mounted chrome TP dispenser on stall south divider
            b.add_box(frame, x1 - 0.62, x1 - 0.44, stall_divs[si] + 0.028, stall_divs[si] + 0.12, z0 + 0.64, z0 + 0.76, "DUHME_Steel_Brushed")
    # Walk-in shower stall at far end (y1 - 1.15 .. y1 - 0.05) w/ chrome showerhead, pipe arm & mixing valve
    if y1 - y0 > 3.2:
        b.add_box(frame, x1 - 1.38, x1 - 0.04, y1 - 1.18, y1 - 1.14, z0 + 0.024, z0 + 2.08, "DUHME_Stall_Slate")
        b.add_cyl(frame, x1 - 0.14, y1 - 0.62, z0 + 1.15, z0 + 1.24, 0.055, 0.055, 10, "DUHME_Chrome")
        b.add_box(frame, x1 - 0.28, x1 - 0.05, y1 - 0.64, y1 - 0.60, z0 + 1.98, z0 + 2.02, "DUHME_Chrome")
        b.add_cyl(frame, x1 - 0.28, y1 - 0.62, z0 + 1.88, z0 + 1.98, 0.06, 0.02, 10, "DUHME_Chrome")
    # Overhead troffer + 2 circular recessed ceiling downlight cans & native invisible AREA light
    xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    add_ceiling_troffer(b, frame, xm, ym, zc, 0.65, 0.65)
    for dy_c in (-1.15, 1.15):
        if y0 + 0.45 < ym + dy_c < y1 - 0.45:
            b.add_cyl(frame, xm, ym + dy_c, zc - 0.028, zc - 0.008, 0.11, 0.11, 14, "DUHME_Trim_White")
            b.add_cyl(frame, xm, ym + dy_c, zc - 0.038, zc - 0.030, 0.082, 0.082, 14, "DUHME_Lamp_Warm")
    add_fixture_light(coll, root, f"L_Bath_{tag}", frame, xm, ym, zc - 0.14, 1.2, 1.2, 180.0)


def add_switchback_stair(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                         z_bot: float, z_top: float, is_top_floor: bool = False):
    """Grounded switchback staircase w/ seamless terrazzo landings, oak treads, white risers, continuous inner guardrails & wall handrails w/ 3 steel brackets (0 SAT!)."""
    xm = 0.5 * (x0 + x1)
    zm = 0.5 * (z_bot + z_top)
    ly0 = y1 - 1.15
    # Mid landing at y1 end
    b.add_box(frame, x0 + 0.04, x1 - 0.04, ly0, y1 - 0.04, zm - 0.14, zm, "DUHME_Floor_Terrazzo")
    n_s = 8
    fy0 = y0 + 0.85
    # SINGLE SEAMLESS terrazzo top landing slab bridging full width (x0+0.02..x1-0.02, y0+0.02..fy0-0.048 -> ZERO double groove seam!)
    b.add_box(frame, x0 + 0.02, x1 - 0.02, y0 + 0.02, fy0 - 0.048, z_top - 0.14, z_top, "DUHME_Floor_Terrazzo")
    run = ly0 - fy0
    for i in range(n_s):
        ya = fy0 + run * i / n_s
        yb = fy0 + run * (i + 1) / n_s - 0.004
        za = z_bot + (zm - z_bot) * i / n_s
        zb = z_bot + (zm - z_bot) * (i + 1) / n_s
        b.add_box(frame, x0 + 0.05, xm - 0.06, ya, yb, max(z_bot + 0.008, za - 0.14), zb - 0.036, "DUHME_Trim_White")
        b.add_box(frame, x0 + 0.05, xm - 0.06, ya - 0.014, yb, zb - 0.030, zb, "DUHME_Wood_Oak")
    for i in range(n_s):
        ya = ly0 - run * (i + 1) / n_s
        yb = ly0 - run * i / n_s - 0.004
        za = zm + (z_top - zm) * i / n_s
        zb = zm + (z_top - zm) * (i + 1) / n_s
        b.add_box(frame, xm + 0.06, x1 - 0.05, ya, yb, za - 0.14, zb - 0.036, "DUHME_Trim_White")
        b.add_box(frame, xm + 0.06, x1 - 0.05, ya, yb + 0.014, zb - 0.030, zb, "DUHME_Wood_Oak")
    # Grounded steel center newel posts (per-floor cleanly non-overlapping vertically!)
    b.add_box(frame, xm - 0.04, xm + 0.04, fy0 - 0.04, fy0 + 0.04, z_bot + 0.012, z_top - 0.012, "DUHME_Iron_Black")
    b.add_box(frame, xm - 0.04, xm + 0.04, ly0 - 0.04, ly0 + 0.04, z_bot + 0.012, z_top - 0.012, "DUHME_Iron_Black")
    # Continuous sloped diagonal walnut wall handrails + inner Flight 2 guardrail descending cleanly to mid landing!
    def add_sloped_rail(hx0, hx1, ya, yb, za, zb, mat_r="DUHME_Wood_Walnut", h_r=0.065):
        p00 = frame_to_world(frame, hx0, ya, za)
        p10 = frame_to_world(frame, hx1, ya, za)
        p11 = frame_to_world(frame, hx1, ya, za + h_r)
        p01 = frame_to_world(frame, hx0, ya, za + h_r)
        q00 = frame_to_world(frame, hx0, yb, zb)
        q10 = frame_to_world(frame, hx1, yb, zb)
        q11 = frame_to_world(frame, hx1, yb, zb + h_r)
        q01 = frame_to_world(frame, hx0, yb, zb + h_r)
        flip_r = (frame == "NE") ^ (yb < ya)
        for f4 in ((p00, p01, q01, q00), (q10, q11, p11, p10), (p01, p11, q11, q01), (q00, q10, p10, p00)):
            if flip_r:
                b.add_quad_w(f4[0], f4[3], f4[2], f4[1], mat_r)
            else:
                b.add_quad_w(f4[0], f4[1], f4[2], f4[3], mat_r)
    # Wall handrails (sturdy 6 cm wide x 6.5 cm tall walnut rails + wall returns + 3 black iron brackets!)
    add_sloped_rail(x0 + 0.055, x0 + 0.115, fy0 + 0.05, ly0 - 0.05, z_bot + 0.90, zm + 0.86)
    add_sloped_rail(x1 - 0.115, x1 - 0.055, ly0 - 0.05, fy0 + 0.05, zm + 0.90, z_top + 0.86)
    # Continuous inner steel+walnut guardrail & balusters along Flight 2 descending from top landing down to mid landing!
    add_sloped_rail(xm + 0.055, xm + 0.105, ly0 - 0.05, fy0 + 0.05, zm + 0.90, z_top + 0.86)
    add_sloped_rail(xm + 0.062, xm + 0.098, ly0 - 0.05, fy0 + 0.05, zm + 0.06, z_top + 0.02, "DUHME_Iron_Black", h_r=0.045)
    for bi in range(5):
        bf = (bi + 0.5) / 5.0
        by_b = ly0 - 0.05 + bf * (fy0 - ly0 + 0.10)
        zb_lo = zm + 0.11 + bf * (z_top - zm - 0.04)
        zb_hi = zm + 0.89 + bf * (z_top - zm - 0.04)
        b.add_box(frame, xm + 0.068, xm + 0.092, by_b - 0.012, by_b + 0.012, zb_lo, zb_hi, "DUHME_Iron_Black")
    # 3 sturdy black-iron wall mounting brackets + wall return blocks per flight!
    for br_f in (0.12, 0.50, 0.88):
        by_l = fy0 + 0.05 + br_f * (ly0 - fy0 - 0.10)
        bz_l = z_bot + 0.90 + br_f * (zm - z_bot - 0.04)
        b.add_box(frame, x0 + 0.008, x0 + 0.095, by_l - 0.018, by_l + 0.018, bz_l - 0.055, bz_l - 0.008, "DUHME_Iron_Black")
        by_r = ly0 - 0.05 + br_f * (fy0 - ly0 + 0.10)
        bz_r = zm + 0.90 + br_f * (z_top - zm - 0.04)
        b.add_box(frame, x1 - 0.095, x1 - 0.008, by_r - 0.018, by_r + 0.018, bz_r - 0.055, bz_r - 0.008, "DUHME_Iron_Black")
    # Top-floor horizontal return rail into right wall + continuous safety guardrail grounded on seamless terrazzo landing!
    if is_top_floor:
        b.add_box(frame, x1 - 0.115, x1 - 0.055, y0 + 0.08, fy0 + 0.04, z_top + 0.86, z_top + 0.925, "DUHME_Wood_Walnut")
        b.add_box(frame, x1 - 0.095, x1 - 0.008, y0 + 0.14, y0 + 0.18, z_top + 0.805, z_top + 0.855, "DUHME_Iron_Black")
        b.add_box(frame, xm - 0.04, xm + 0.04, fy0 - 0.04, fy0 + 0.04, z_top + 0.012, z_top + 0.96, "DUHME_Iron_Black")
        b.add_box(frame, x0 + 0.04, xm - 0.05, fy0 - 0.09, fy0 - 0.05, z_top + 0.008, z_top + 0.052, "DUHME_Iron_Black")
        b.add_box(frame, x0 + 0.04, xm - 0.05, fy0 - 0.095, fy0 - 0.045, z_top + 0.92, z_top + 0.985, "DUHME_Wood_Walnut")
        for bi in range(5):
            bx = x0 + 0.18 + bi * (xm - x0 - 0.30) / 4.0
            b.add_box(frame, bx - 0.015, bx + 0.015, fy0 - 0.082, fy0 - 0.058, z_top + 0.060, z_top + 0.912, "DUHME_Iron_Black")


def furnish_wing_end_lounge(int_b: UVBuilder, grx_b: UVBuilder, coll, root,
                            wframe: str, zf: float, zc: float, tag: str, art_mat: str = "DUHME_Tex_BellTower"):
    """Partition & fully furnish the stepped wing-end pavilion (s = 29.06..32.96, t = 6.64..13.98) on F1/F2/F3:
    creates an egress vestibule serving the wing-end stair + a sunlit Corner Wing-End Study Lounge!"""
    # West partition closing off main wing corridor at s = 29.06..29.22 w/ cased corridor-end doorway
    int_b.add_wall_y_punched(wframe, 29.06, 29.22, 6.64, T_END_OUT - T_EXT - 0.012, zf + 0.008, zc - 0.008,
                             [(7.90, 8.95, zf + 0.008, zf + 2.24)], "DUHME_Wall_Cream")
    add_cased_door(int_b, wframe, 7.90, 8.95, 29.06, 29.22, zf + 0.008, zf + 2.24, axis="Y", ajar_deg=12.0, swing_dir=1.0)
    # Cross partition at t = 9.52..9.68 separating egress vestibule (t=6.64..9.52) from Corner Study Lounge (t=9.68..13.98)
    int_b.add_wall_x_punched(wframe, 29.24, S_END - T_EXT - 0.012, 9.52, 9.68, zf + 0.008, zc - 0.008,
                             [(30.10, 31.10, zf + 0.008, zf + 2.24)], "DUHME_Wall_Cream")
    add_cased_door(int_b, wframe, 30.10, 31.10, 9.52, 9.68, zf + 0.008, zf + 2.24, axis="X", ajar_deg=16.0, swing_dir=1.0)
    # Egress vestibule carpet runner + troffer + light
    int_b.add_box(wframe, 29.34, 32.65, 7.45, 9.15, zf + 0.006, zf + 0.018, "DUHME_Floor_Corridor")
    add_ceiling_troffer(int_b, wframe, 31.05, 8.10, zc, 0.58, 0.58)
    add_fixture_light(coll, root, f"L_{tag}_Vest", wframe, 31.05, 8.10, zc - 0.14, 1.2, 1.2, 130.0)
    # Sunlit Corner Study Lounge (s = 29.24..32.94, t = 9.70..13.96): Persian rug, walnut table, 4 contoured chairs, bookcase & art!
    int_b.add_box(wframe, 29.90, 32.55, 10.30, 13.40, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
    # Walnut group study table (30.55..32.05, 11.20..12.50) + open books + shaded brass lamp
    int_b.add_box(wframe, 30.55, 32.05, 11.20, 12.50, zf + 0.72, zf + 0.77, "DUHME_Wood_Walnut")
    for lx in (30.65, 31.88):
        for ly in (11.30, 12.33):
            int_b.add_box(wframe, lx, lx + 0.07, ly, ly + 0.07, zf + 0.022, zf + 0.712, "DUHME_Wood_Walnut")
    int_b.add_box(wframe, 30.80, 31.14, 11.55, 11.88, zf + 0.776, zf + 0.810, "DUHME_Book_0")
    int_b.add_box(wframe, 30.84, 31.10, 11.58, 11.84, zf + 0.816, zf + 0.844, "DUHME_Book_3")
    int_b.add_cyl(wframe, 31.65, 11.85, zf + 0.776, zf + 1.06, 0.07, 0.022, 10, "DUHME_Brass")
    int_b.add_cyl(wframe, 31.65, 11.85, zf + 1.06, zf + 1.24, 0.14, 0.09, 12, "DUHME_Lamp_Warm")
    # 4 contoured slat-back walnut study chairs tucked around table
    for cx_c in (30.95, 31.65):
        add_contoured_chair(int_b, wframe, cx_c, 10.82, zf + 0.014, facing="+Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")
        add_contoured_chair(int_b, wframe, cx_c, 12.88, zf + 0.014, facing="-Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")
    # Tall stocked walnut bookcase against solid west partition (s = 29.24..29.68, t = 10.45..13.20)
    add_stocked_bookcase(int_b, wframe, 29.24, 29.68, 10.45, 13.20, zf, zf + 2.15, open_dir="+X")
    # Framed Purdue print on solid south cross-wall (t = 9.70..9.76, s = 31.35..32.55)
    add_framed_art(grx_b, int_b, wframe, 31.35, 32.55, 9.70, 9.76, zf + 1.18, zf + 2.08, "+Y", art_mat, "DUHME_Wood_Walnut")
    # Dark-walnut baseboards along study lounge walls
    int_b.add_box(wframe, 31.14, S_END - T_EXT - 0.02, 9.69, 9.715, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box(wframe, 29.26, 30.06, 9.69, 9.715, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box(wframe, 29.26, S_END - T_EXT - 0.02, T_END_OUT - T_EXT - 0.036, T_END_OUT - T_EXT - 0.012, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
    add_ceiling_troffer(int_b, wframe, 31.25, 11.85, zc, 0.72, 0.72)
    add_fixture_light(coll, root, f"L_{tag}_Lounge", wframe, 31.25, 11.85, zc - 0.14, 1.8, 1.8, 200.0)


def add_banker_lamp(b: UVBuilder, frame: str, cx: float, cy: float, z0: float):
    """Sculpted brass banker's lamp w/ stepped circular base, slender stem, tilted emerald-glass shade & glowing warm bulb!"""
    b.add_cyl(frame, cx, cy, z0, z0 + 0.025, 0.088, 0.072, 14, "DUHME_Brass")
    b.add_cyl(frame, cx, cy, z0 + 0.026, z0 + 0.31, 0.016, 0.012, 10, "DUHME_Brass")
    b.add_box(frame, cx - 0.16, cx + 0.16, cy - 0.014, cy + 0.014, z0 + 0.30, z0 + 0.324, "DUHME_Brass")
    # Sloped trapezoidal emerald glass banker's hood (open underneath w/ glowing warm bulb!)
    pts_hood = [(cy - 0.095, z0 + 0.275), (cy + 0.095, z0 + 0.275),
                (cy + 0.060, z0 + 0.395), (cy - 0.060, z0 + 0.395)]
    # Extrude along X (cx-0.145 .. cx+0.145)
    p_l = [frame_to_world(frame, cx - 0.145, py, pz) for py, pz in pts_hood]
    p_r = [frame_to_world(frame, cx + 0.145, py, pz) for py, pz in pts_hood]
    flip_h = (frame == "NE")
    for k in range(4):
        kn = (k + 1) % 4
        q = (p_l[k], p_r[k], p_r[kn], p_l[kn])
        if flip_h:
            b.add_quad_w(q[0], q[3], q[2], q[1], "DUHME_Lamp_Green")
        else:
            b.add_quad_w(q[0], q[1], q[2], q[3], "DUHME_Lamp_Green")
    # Brass end caps closing the banker's hood
    for sx in (cx - 0.155, cx + 0.145):
        b.add_box(frame, sx, sx + 0.010, cy - 0.065, cy + 0.065, z0 + 0.285, z0 + 0.385, "DUHME_Brass")
    b.add_ellipsoid(frame, cx, cy, z0 + 0.285, 0.045, 0.035, 0.032, "DUHME_Lamp_Warm", 8, 5)


def add_wicker_basket(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, towel_mat: str):
    """3D hollow woven wicker laundry basket w/ rim walls & layered folded towels inside (replaces solid soap blocks!)."""
    wt = 0.024
    zt = z0 + 0.24
    b.add_box(frame, x0, x1, y0, y1, z0, z0 + 0.020, "DUHME_Wicker")
    b.add_box(frame, x0, x0 + wt, y0, y1, z0 + 0.024, zt, "DUHME_Wicker")
    b.add_box(frame, x1 - wt, x1, y0, y1, z0 + 0.024, zt, "DUHME_Wicker")
    b.add_box(frame, x0 + wt + 0.004, x1 - wt - 0.004, y0, y0 + wt, z0 + 0.024, zt, "DUHME_Wicker")
    b.add_box(frame, x0 + wt + 0.004, x1 - wt - 0.004, y1 - wt, y1, z0 + 0.024, zt, "DUHME_Wicker")
    # Rim collar lip
    b.add_box(frame, x0 - 0.008, x1 + 0.008, y0 - 0.008, y0 + wt + 0.006, zt + 0.004, zt + 0.026, "DUHME_Wicker")
    b.add_box(frame, x0 - 0.008, x1 + 0.008, y1 - wt - 0.006, y1 + 0.008, zt + 0.004, zt + 0.026, "DUHME_Wicker")
    # Layered soft folded towels nestled inside the hollow basket!
    b.add_soft_cushion(frame, x0 + 0.035, x1 - 0.035, y0 + 0.035, y1 - 0.035, z0 + 0.028, z0 + 0.11, "DUHME_Trim_White", r_bev=0.016)
    b.add_soft_cushion(frame, x0 + 0.045, x1 - 0.045, y0 + 0.045, y1 - 0.045, z0 + 0.118, z0 + 0.20, towel_mat, r_bev=0.016)
    b.add_soft_cushion(frame, x0 + 0.065, x1 - 0.065, y0 + 0.065, y1 - 0.065, z0 + 0.208, z0 + 0.275, "DUHME_Fabric_Cream", r_bev=0.014)


def add_angled_music_stand(b: UVBuilder, grx: UVBuilder, frame: str, mx: float, my: float, z0: float):
    """Black steel orchestral music stand w/ 45-deg slanted conductor desk, lip ledge & mapped sheet-music score!"""
    b.add_cyl(frame, mx, my, z0 + 0.022, z0 + 0.055, 0.22, 0.045, 8, "DUHME_Iron_Black")
    b.add_cyl(frame, mx, my, z0 + 0.060, z0 + 1.06, 0.016, 0.014, 8, "DUHME_Iron_Black")
    # Tilted conductor desk facing +Y (toward orchestra chairs at y=6.45)
    # Bottom edge at (my + 0.09, z0 + 1.04), top edge at (my - 0.12, z0 + 1.32) -> 53 deg reading tilt!
    w_d = 0.26
    y_bot, z_bot = my + 0.09, z0 + 1.04
    y_top, z_top = my - 0.12, z0 + 1.32
    # Normal toward (+Y, +Z): dy = +0.28, dz = +0.21 -> unit (0.8, 0.6)
    ny_n, nz_n = 0.012, 0.009
    pts_f = [
        frame_to_world(frame, mx - w_d, y_bot + ny_n, z_bot + nz_n),
        frame_to_world(frame, mx + w_d, y_bot + ny_n, z_bot + nz_n),
        frame_to_world(frame, mx + w_d, y_top + ny_n, z_top + nz_n),
        frame_to_world(frame, mx - w_d, y_top + ny_n, z_top + nz_n),
    ]
    pts_b = [
        frame_to_world(frame, mx - w_d, y_bot - ny_n, z_bot - nz_n),
        frame_to_world(frame, mx + w_d, y_bot - ny_n, z_bot - nz_n),
        frame_to_world(frame, mx + w_d, y_top - ny_n, z_top - nz_n),
        frame_to_world(frame, mx - w_d, y_top - ny_n, z_top - nz_n),
    ]
    flip_m = (frame == "NE")
    def _q(p0, p1, p2, p3, mat):
        if flip_m:
            b.add_quad_w(p0, p3, p2, p1, mat)
        else:
            b.add_quad_w(p0, p1, p2, p3, mat)
    _q(pts_f[0], pts_f[3], pts_f[2], pts_f[1], "DUHME_Iron_Black")
    _q(pts_b[0], pts_b[1], pts_b[2], pts_b[3], "DUHME_Iron_Black")
    for k in range(4):
        kn = (k + 1) % 4
        _q(pts_b[k], pts_f[k], pts_f[kn], pts_b[kn], "DUHME_Iron_Black")
    # Bottom sheet-music lip ledge
    b.add_box(frame, mx - w_d, mx + w_d, y_bot + 0.014, y_bot + 0.056, z_bot - 0.010, z_bot + 0.015, "DUHME_Iron_Black")
    # Crisp printed sheet-music score mapped proud on the slanted front face!
    sy_off, sz_off = 0.022, 0.0165
    pts_sm = [
        (mx + 0.22, y_bot + sy_off - 0.02, z_bot + sz_off + 0.025),
        (mx - 0.22, y_bot + sy_off - 0.02, z_bot + sz_off + 0.025),
        (mx - 0.22, y_top + sy_off + 0.02, z_top + sz_off - 0.025),
        (mx + 0.22, y_top + sy_off + 0.02, z_top + sz_off - 0.025),
    ]
    if flip_m:
        pts_sm = [pts_sm[1], pts_sm[0], pts_sm[3], pts_sm[2]]
    grx.add_quad_framed(frame, pts_sm, "DUHME_Tex_SheetMusic", [(0, 0), (1, 0), (1, 1), (0, 1)])


# ---------------------------------------------------------------------------
# COMPLETE 5-LEVEL WALKABLE INTERIOR BUILDER (B1, F1, F2, F3, F4)
# ---------------------------------------------------------------------------
def build_interior(int_b: UVBuilder, gls_b: UVBuilder, grx_b: UVBuilder, coll, root):
    """Build all 5 walkable furnished levels (B1, F1, F2, F3, F4) with ~90 invisible native AREA lights."""

    # =========================================================================
    # 1. WATERTIGHT FLOOR & CEILING PLATES (CORE + NW WING + NE WING, 0 SAT!)
    # =========================================================================
    # Core interior polygon bounded by South wall (v=-12.96), flanking walls (v=-12.64),
    # NW/NE wing start seams (s_nw=2.08, s_ne=2.08), and North wall (v=-0.34).
    # Split cleanly into non-overlapping slabs punched at Central Stair (u=-3.8..-1.2, v=-4.2..-0.6) & Elevator (u=1.2..3.2, v=-3.8..-1.0)!
    core_poly = [
        (-6.15, -12.96), (6.15, -12.96),
        (6.15, -12.64), (7.95, -12.64),
        (11.98, -8.98), (2.82, -0.34),
        (-2.82, -0.34), (-11.98, -8.98),
        (-7.95, -12.64), (-6.15, -12.64),
    ]
    # Stairwell cutout on F1..F4: central stair sits in CORE at u = -4.2..-1.6, v = -5.6..-2.2
    # Wait: let's place Central Stair & Elevator symmetrically in CORE at:
    #   - Central Elevator Shaft: u = +2.40 .. +4.40, v = -5.80 .. -3.40 (portal faces South toward Lobby/Oriel!)
    #   - Central Switchback Stairwell: u = -4.60 .. -2.00, v = -5.80 .. -2.20 (door opens South at v=-5.80!)
    # That leaves the ENTIRE North-South axial vista (u = -1.90 .. +2.30, v = -12.96 .. -0.34) 100% OPEN from the
    # South Tudor Main Door straight through the Grand Lobby to the North Windsor Courtyard Archway!!
    # Let's build Core floor slabs out of clean non-overlapping rectangles + diagonal wing-root triangles!
    levels = [
        ("B1", Z_B1, Z_CB1, "DUHME_Floor_Terrazzo", "DUHME_Ceil_Grid"),
        ("F1", Z_F1, Z_CF1, "DUHME_Floor_Slate", "DUHME_Ceil_White"),
        ("F2", Z_F2, Z_CF2, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
        ("F3", Z_F3, Z_CF3, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
        ("F4", Z_F4, Z_CF4, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
    ]

    for lv_name, zf, zc, core_fl_mat, ceil_mat in levels:
        # Core slab pieces: fl_th=0.12 & ceil_th=0.06 -> 20 mm clean structural gap between EVERY ceiling & floor above (0 SAT!)
        fl_th = 0.12
        cl_th = 0.06
        if lv_name == "F4":
            # F4 Attic CORE stays strictly inside the 42.5-deg slate roof envelope (ZERO protruding slabs!)
            int_b.add_box("CORE", -3.65, 3.65, -12.96, -9.82, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -4.60, 4.40, -9.81, -5.82, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -3.20, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -3.65, 3.65, -12.96, -9.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -4.60, 4.40, -9.81, -5.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -3.20, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -4.60, -1.99, -5.81, -3.20, zc, zc + cl_th, ceil_mat)
            # Clean cream Tudor attic knee walls + corner filler pilasters enclosing F4 CORE (0 dark corner slits!)
            int_b.add_box("CORE", -3.81, -3.65, -12.96, -9.82, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 3.65, 3.81, -12.96, -9.82, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", -4.60, -3.82, -9.82, -9.20, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 3.82, 4.41, -9.82, -9.20, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", -1.98, 2.55, -3.20, -3.04, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 2.39, 2.55, -3.40, -3.21, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
        else:
            # South core hall (v = -12.96 .. -5.82, u = -6.16 .. +6.16)
            int_b.add_box("CORE", -6.16, 6.16, -12.96, -5.82, zf - fl_th, zf, core_fl_mat)
            # Center North-South vista corridor (u = -1.98 .. +2.38, v = -5.81 .. -0.34)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -0.34, zf - fl_th, zf, core_fl_mat)
            # Stairwell floor ONLY on B1 (open shaft above B1!)
            if lv_name == "B1":
                int_b.add_box("CORE", -4.60, -1.99, -5.81, -3.20, zf - fl_th, zf, core_fl_mat)
            # Core Ceiling (same layout, punched at stair shaft on B1..F3!)
            int_b.add_box("CORE", -6.16, 6.16, -12.96, -5.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -0.34, zc, zc + cl_th, ceil_mat)
        # 100% Watertight Core-to-Wing floor & ceiling bridges (ZERO open vertical shafts & ZERO SAT!)
        for wframe in ("NW", "NE"):
            sgn = -1.0 if wframe == "NW" else 1.0
            if lv_name == "F4":
                # F4 Attic wings start at s = 2.12 inside 42.5-deg roof clearance: t = 5.20 .. 11.88, stopping cleanly inside step-down gable (28.78)!
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.26, 5.20, 11.88, zf - fl_th, zf, "DUHME_Floor_Oak")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.26, 5.20, 11.88, zc, zc + cl_th, "DUHME_Ceil_White")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.26, 5.04, 5.19, zf - 0.012, zc + 0.012, "DUHME_Wall_Cream")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.26, 11.89, 12.04, zf - 0.012, zc + 0.012, "DUHME_Wall_Cream")
                # Interior plaster end wall strictly IN FRONT of exterior brick gable (28.81) -> ZERO raw red brick or floor slit on F4!
                int_b.add_box(wframe, S_END_STEP - 0.44, S_END_STEP - 0.28, 5.20, 11.88, zf - 0.012, zc + 0.012, "DUHME_Wall_Cream")
                # Sealed convex F4 bridge connecting CORE (u=±4.42/±4.62) cleanly to F4 wing (s=2.10, t=5.20..11.88)!
                u_in = 4.42 if sgn > 0 else -4.62
                v_north = -3.40 if sgn > 0 else -3.20
                br_f4 = [(u_in, -9.20), (sgn * 9.88, -6.91), (sgn * 6.00, -3.05), (u_in, v_north)]
                int_b.add_prism("CORE", br_f4, zf - fl_th, zf, "DUHME_Floor_Oak")
                int_b.add_prism("CORE", br_f4, zc, zc + cl_th, "DUHME_Ceil_White")
                # Enclosing knee walls sealing the two exposed diagonal edges of F4 bridge
                int_b.add_prism("CORE", [(u_in, -9.36), (sgn * 9.98, -7.05), (sgn * 9.88, -6.91), (u_in, -9.20)],
                                zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_prism("CORE", [(u_in, v_north), (sgn * 6.00, -3.05), (sgn * 5.90, -2.90), (u_in, v_north + 0.16)],
                                zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            else:
                wfl = "DUHME_Floor_Terrazzo" if lv_name == "B1" else "DUHME_Floor_Oak"
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, T_IN + T_EXT, T_OUT - T_EXT, zf - fl_th, zf, wfl)
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, T_IN + T_EXT, T_OUT - T_EXT, zc, zc + cl_th, ceil_mat)
                # 3 strictly convex non-overlapping bridge polygons sealing 100% of CORE-to-Wing floor & ceiling!
                br_south = [(sgn * 6.174, -12.64), (sgn * 8.14, -12.64), (sgn * 11.88, -8.90),
                            (sgn * 8.79, -5.82), (sgn * 6.174, -5.82)]
                int_b.add_prism("CORE", br_south, zf - fl_th, zf, wfl)
                int_b.add_prism("CORE", br_south, zc, zc + cl_th, ceil_mat)
                if sgn > 0:
                    br_n1 = [(4.42, -5.81), (8.78, -5.81), (6.37, -3.40), (4.42, -3.40)]
                    br_n2 = [(2.394, -3.38), (6.36, -3.38), (3.31, -0.34), (2.394, -0.34)]
                else:
                    br_n1 = [(-8.78, -5.81), (-4.62, -5.81), (-4.62, -3.20), (-6.17, -3.20)]
                    br_n2 = [(-6.16, -3.18), (-1.994, -3.18), (-1.994, -0.34), (-3.31, -0.34)]
                for bp in (br_n1, br_n2):
                    int_b.add_prism("CORE", bp, zf - fl_th, zf, wfl)
                    int_b.add_prism("CORE", bp, zc, zc + cl_th, ceil_mat)
                if lv_name == "B1":
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, T_END_IN + T_EXT, T_END_OUT - T_EXT, zf - fl_th, zf, wfl)
                else:
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, 6.64, T_END_OUT - T_EXT, zf - fl_th, zf, wfl)
                if lv_name == "F3":
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, T_END_IN + T_EXT, T_END_OUT - T_EXT, zc, zc + cl_th, ceil_mat)
                else:
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, 6.64, T_END_OUT - T_EXT, zc, zc + cl_th, ceil_mat)

    # =========================================================================
    # 2. VERTICAL CIRCULATION CORES: CENTRAL ELEVATOR + 3 ENCLOSED SWITCHBACK STAIRWELLS
    # =========================================================================
    # Central Elevator Shaft Enclosure (CORE: u = 2.40 .. 4.40, v = -5.80 .. -3.40, B1 through F4!)
    int_b.add_box("CORE", 2.40, 2.56, -5.80, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 4.24, 4.40, -5.80, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 2.57, 4.23, -3.56, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 2.57, 4.23, -5.80, -5.64, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    # Elevator portals on ALL 5 levels facing South (-Y at v = -5.80)!
    for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4):
        add_elevator_portal(int_b, "CORE", 3.40, -5.80, -1.0, zf)

    # Central Switchback Stairwell Enclosure (CORE: u = -4.60 .. -2.00, v = -5.80 .. -3.20, cleanly inside F4 roof!)
    st_ops = [(-3.85, -2.75, zf + 0.008, zf + 2.24) for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4)]
    int_b.add_box("CORE", -4.60, -4.44, -5.80, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", -2.16, -2.00, -5.80, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", -4.43, -2.17, -3.36, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    # Crisp walnut corner pilasters sealing central stairwell rear corners cleanly (0 crack, 0 SAT!)
    int_b.add_box("CORE", -4.428, -4.388, -3.412, -3.372, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", -2.212, -2.172, -3.412, -3.372, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wood_Walnut")
    int_b.add_wall_x_punched("CORE", -4.43, -2.17, -5.80, -5.64, Z_B1 + 0.008, Z_CF4 - 0.008, st_ops, "DUHME_Wall_Cream")
    for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4):
        add_cased_door(int_b, "CORE", -3.85, -2.75, -5.80, -5.64, zf + 0.008, zf + 2.24, axis="X", ajar_deg=0.0, swing_dir=1.0)
    # 4 Continuous Switchback Stair Flights (B1->F1, F1->F2, F2->F3, F3->F4)
    for fi, (zb, zt) in enumerate(((Z_B1, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4))):
        add_switchback_stair(int_b, "CORE", -4.44, -2.16, -5.64, -3.36, zb, zt, is_top_floor=(fi == 3))
        add_fixture_light(coll, root, f"L_CStair_{fi}", "CORE", -3.30, -4.50, zt - 0.16, 1.0, 1.0, 65.0)
    add_ceiling_troffer(int_b, "CORE", -3.30, -4.50, Z_CF4, 0.70, 0.70)

    # Wing-End Switchback Stairwells (NW & NE stepped ends: s = 29.10..32.96, t = 3.24..6.60, B1 -> F3)
    for wframe in ("NW", "NE"):
        wst_ops = [(4.20, 5.30, zf + 0.008, zf + 2.24) for zf in (Z_B1, Z_F1, Z_F2, Z_F3)]
        int_b.add_wall_y_punched(wframe, 29.06, 29.22, 3.24, 6.60, Z_B1 + 0.008, Z_CF3 - 0.008, wst_ops, "DUHME_Wall_Cream")
        int_b.add_box(wframe, 29.23, 32.96, 6.46, 6.62, Z_B1 + 0.008, Z_CF3 - 0.008, "DUHME_Wall_Cream")
        for zf in (Z_B1, Z_F1, Z_F2, Z_F3):
            add_cased_door(int_b, wframe, 4.20, 5.30, 29.06, 29.22, zf + 0.008, zf + 2.24, axis="Y", ajar_deg=12.0)
        for fi, (zb, zt) in enumerate(((Z_B1, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3))):
            # Keep wing-end stairwell 0.55 m clear of outer gable windows (s = 29.24..32.45 -> 0 blocked end-gable glass!)
            add_switchback_stair(int_b, wframe, 29.24, 32.42, 3.30, 6.44, zb, zt, is_top_floor=(fi == 2))
            add_fixture_light(coll, root, f"L_{wframe}Stair_{fi}", wframe, 30.85, 4.85, zt - 0.16, 1.0, 1.0, 85.0)

    # =========================================================================
    # 3. LEVEL F1: GRAND TUDOR LOBBY, MAIN LIVING ROOM (rgcollaborative_image1.jpg!),
    #    AMELIA EARHART READING ROOM & 1F RESIDENTIAL WINGS!
    # =========================================================================
    # --- 3A. GRAND TUDOR ENTRY LOBBY & NORTH COURTYARD VISTA (CORE F1) ---
    # Restored paneled dark-oak Tudor wainscoting (base plinth + recessed stiles/rails + molded chair-rail cap, 0 SAT!)
    for wx0, wx1, in_sgn in ((-1.94, -1.89, +1.0), (2.31, 2.36, -1.0)):
        int_b.add_box("CORE", wx0, wx1, -5.78, -0.38, Z_F1 + 0.008, Z_F1 + 1.18, "DUHME_Wood_Tudor")
        # Chair-rail top cap & baseboard plinth slightly proud toward hallway
        cx0, cx1 = (wx0, wx1 + 0.036) if in_sgn > 0 else (wx0 - 0.036, wx1)
        int_b.add_box("CORE", cx0, cx1, -5.78, -0.38, Z_F1 + 1.188, Z_F1 + 1.245, "DUHME_Wood_Walnut")
        px0, px1 = (wx1 + 0.008, wx1 + 0.026) if in_sgn > 0 else (wx0 - 0.026, wx0 - 0.008)
        int_b.add_box("CORE", px0, px1, -5.78, -0.38, Z_F1 + 0.008, Z_F1 + 0.14, "DUHME_Wood_Walnut")
        # 5 carved vertical Tudor wainscot stiles framing recessed panels
        for sy_p in (-5.70, -4.62, -3.54, -2.46, -1.38, -0.46):
            int_b.add_box("CORE", px0, px1, sy_p - 0.045, sy_p + 0.045, Z_F1 + 0.148, Z_F1 + 1.178, "DUHME_Wood_Walnut")
    # Tudor oak beam ceiling coffers in Grand Lobby
    for cv in (-11.2, -8.6, -6.0, -3.2):
        int_b.add_box("CORE", -5.80 if cv < -5.9 else -1.94, 5.80 if cv < -5.9 else 2.34,
                      cv - 0.14, cv + 0.14, Z_CF1 - 0.24, Z_CF1 - 0.008, "DUHME_Wood_Tudor")
    # Illuminated Tudor Friendship Stained-Glass Transom Panel above North Courtyard Archway!
    add_framed_art(grx_b, int_b, "CORE", -1.10, 1.10, -0.44, -0.36, 3.60, 4.22, "-Y", "DUHME_Tex_Stained", "DUHME_Wood_Tudor")
    # Walnut Front Reception Desk (right side of Lobby: u = 2.8..5.4, v = -8.6..-7.4) w/ monitor, lamp & Windsor Directory!
    int_b.add_box("CORE", 2.80, 5.30, -8.35, -7.55, Z_F1 + 0.008, Z_F1 + 1.06, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 2.74, 5.36, -8.42, -7.48, Z_F1 + 1.068, Z_F1 + 1.12, "DUHME_Granite_Top")
    int_b.add_box("CORE", 3.60, 4.18, -7.95, -7.91, Z_F1 + 1.13, Z_F1 + 1.48, "DUHME_Screen_OLED")
    int_b.add_cyl("CORE", 3.12, -7.85, Z_F1 + 1.13, Z_F1 + 1.44, 0.07, 0.025, 10, "DUHME_Brass")
    int_b.add_cyl("CORE", 3.12, -7.85, Z_F1 + 1.44, Z_F1 + 1.62, 0.14, 0.09, 12, "DUHME_Lamp_Warm")
    # Framed "OPHELIA DUHME HALL" Directory on Elevator West wall facing West into Lobby vista!
    add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.95, -3.95, Z_F1 + 1.24, Z_F1 + 2.48, "-X", "DUHME_Tex_Dir", "DUHME_Wood_Tudor")
    # Lobby Oriental Rug, Oak Seating Bench & Tudor Iron Chandelier
    int_b.add_box("CORE", -2.20, 2.20, -11.40, -7.60, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Rug_Rose")
    int_b.add_box("CORE", -5.20, -3.10, -8.30, -7.60, Z_F1 + 0.008, Z_F1 + 0.44, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -5.12, -3.18, -8.24, -7.66, Z_F1 + 0.448, Z_F1 + 0.54, "DUHME_Leather_Cognac")
    add_modern_chandelier(int_b, "CORE", 0.0, -9.50, Z_CF1)
    add_fixture_light(coll, root, "L_F1_Lobby_S", "CORE", 0.0, -9.60, Z_CF1 - 0.28, 2.4, 2.4, 340.0)
    add_ceiling_troffer(int_b, "CORE", 0.20, -4.35, Z_CF1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F1_Lobby_N", "CORE", 0.20, -4.35, Z_CF1 - 0.18, 1.8, 1.8, 240.0)
    add_exit_sign(grx_b, int_b, "CORE", 0.20, -1.20, Z_CF1, axis="X")

    # --- 3B. GRAND MAIN LIVING ROOM (NE Wing F1, s = 2.2 .. 15.8: FAITHFUL TO rgcollaborative_image1.jpg!!) ---
    # Partition closing Living Room at s = 15.8 w/ cased double archway into 1F NE Residential Corridor
    int_b.add_wall_y_punched("NE", 15.72, 15.88, T_IN + T_EXT, T_OUT - T_EXT, Z_F1 + 0.008, Z_CF1 - 0.008,
                             [(7.60, 9.50, Z_F1 + 0.008, Z_F1 + 2.36)], "DUHME_Wall_Gold")
    add_cased_door(int_b, "NE", 7.60, 9.50, 15.72, 15.88, Z_F1 + 0.008, Z_F1 + 2.36, axis="Y", ajar_deg=0.0)
    # Warm golden-tan & deep Purdue crimson accent interior liners (cleanly between courtyard windows 3.8, 7.4 -> 0 blocked glass!)
    int_b.add_box("NE", 4.72, 6.48, T_IN + T_EXT + 0.014, T_IN + T_EXT + 0.044, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Crimson")
    int_b.add_box("NE", 15.66, 15.708, 9.60, T_OUT - T_EXT - 0.02, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Crimson")
    # Photo-matched swirling amber-gold patterned carpet (DUHME_Tex_CarpetAmber)
    int_b.add_box("NE", 2.60, 15.20, 4.20, 13.80, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Tex_CarpetAmber")
    # TRUE BLACK RECESSED CEILING PLENUM + DROPPED WHITE ACOUSTIC CLOUDS & 3 CHROME CHANDELIERS (matches rgcollaborative_image1.jpg!)
    int_b.add_box("NE", 2.80, 15.40, 2.50, 14.40, Z_CF1 - 0.045, Z_CF1 - 0.010, "DUHME_Ceil_Dark")
    int_b.add_box("NE", 2.90, 15.20, 2.52, 3.62, Z_CF1 - 0.24, Z_CF1 - 0.16, "DUHME_Ceil_Grid")
    int_b.add_box("NE", 2.90, 15.20, 6.24, 14.30, Z_CF1 - 0.24, Z_CF1 - 0.16, "DUHME_Ceil_Grid")
    # Crisp dark-walnut ceiling cloud edge fascias framing the dark recessed chandelier trough (t = 3.62..6.24)
    int_b.add_box("NE", 2.90, 15.20, 3.63, 3.66, Z_CF1 - 0.246, Z_CF1 - 0.154, "DUHME_Wood_Walnut")
    int_b.add_box("NE", 2.90, 15.20, 6.20, 6.23, Z_CF1 - 0.246, Z_CF1 - 0.154, "DUHME_Wood_Walnut")
    for dl_s in (4.8, 7.6, 10.4, 13.2):
        for dl_t in (7.8, 10.6, 13.0):
            int_b.add_cyl("NE", dl_s, dl_t, Z_CF1 - 0.262, Z_CF1 - 0.246, 0.095, 0.095, 12, "DUHME_Trim_White")
            int_b.add_cyl("NE", dl_s, dl_t, Z_CF1 - 0.272, Z_CF1 - 0.264, 0.068, 0.068, 12, "DUHME_Lamp_Warm")
    for ch_s in (5.2, 9.0, 12.8):
        add_modern_chandelier(int_b, "NE", ch_s, 4.92, Z_CF1 - 0.052)
        add_fixture_light(coll, root, f"L_F1_Liv_{int(ch_s)}", "NE", ch_s, 8.80, Z_CF1 - 0.30, 2.2, 2.2, 330.0)
    # GRAND ARCHED RED-BRICK TUDOR FIREPLACE w/ TRUE 0.50 m DEEP RECESSED SOOT FIREBOX (matches rgcollaborative_image1.jpg!)
    # Left & right brick chimney piers + upper brick chimney breast above segmental arch (zero flat pasted firebox!)
    int_b.add_box("NE", 9.30, 10.20, 2.44, 3.12, Z_F1 + 0.19, Z_CF1 - 0.26, "DUHME_Brick")
    int_b.add_box("NE", 11.80, 12.70, 2.44, 3.12, Z_F1 + 0.19, Z_CF1 - 0.26, "DUHME_Brick")
    int_b.add_box("NE", 10.21, 11.79, 2.44, 3.12, Z_F1 + 1.31, Z_CF1 - 0.26, "DUHME_Brick")
    # Recessed dark soot firebrick back wall + angled cheek liners + throat roof inside true 0.50 m cavity (strictly clear of brick spandrels 2.96..3.11 -> 0 SAT!)
    int_b.add_box("NE", 10.22, 11.78, 2.44, 2.58, Z_F1 + 0.20, Z_F1 + 1.29, "DUHME_Charcoal")
    int_b.add_box("NE", 10.22, 10.29, 2.59, 2.94, Z_F1 + 0.20, Z_F1 + 1.04, "DUHME_Charcoal")
    int_b.add_box("NE", 11.71, 11.78, 2.59, 2.94, Z_F1 + 0.20, Z_F1 + 1.04, "DUHME_Charcoal")
    int_b.add_box("NE", 10.30, 11.70, 2.59, 2.94, Z_F1 + 1.24, Z_F1 + 1.29, "DUHME_Charcoal")
    # Raised stone hearth extending continuously inside firebox & out into room
    int_b.add_box("NE", 9.10, 12.90, 2.44, 3.52, Z_F1 + 0.008, Z_F1 + 0.18, "DUHME_Limestone")
    int_b.add_box("NE", 9.20, 12.80, 3.132, 3.32, Z_F1 + 1.56, Z_F1 + 1.70, "DUHME_Wood_Tudor")  # oak mantle shelf proud of brick!
    # Smooth brick spandrels filling corners between segmental arch curve & Z_F1 + 1.31 (recessed cleanly at 2.98..3.11)
    for sp_sgn in (-1.0, 1.0):
        sp_pts = [(11.00 + sp_sgn * 0.79, Z_F1 + 1.305), (11.00 + sp_sgn * 0.79, Z_F1 + 0.96)]
        for k in range(7):
            ang_sp = math.radians(0.0 + 90.0 * k / 6.0) if sp_sgn > 0 else math.radians(180.0 - 90.0 * k / 6.0)
            sp_pts.append((11.00 + 0.78 * math.cos(ang_sp), Z_F1 + 0.96 + 0.34 * math.sin(ang_sp)))
        if sp_sgn < 0:
            sp_pts = list(reversed(sp_pts))
        int_b.add_xz_prism("NE", sp_pts, 2.96, 3.108, "DUHME_Brick")
    # Smooth proud brick arch hood ring tracing the curved segmental arch (12 clean wedged voussoir segments!)
    for k in range(12):
        a0 = math.radians(180.0 * k / 12.0)
        a1 = math.radians(180.0 * (k + 1) / 12.0)
        v_pts = [
            (11.00 + 0.78 * math.cos(a0), Z_F1 + 0.96 + 0.34 * math.sin(a0)),
            (11.00 + 0.96 * math.cos(a0), Z_F1 + 0.96 + 0.48 * math.sin(a0)),
            (11.00 + 0.96 * math.cos(a1), Z_F1 + 0.96 + 0.48 * math.sin(a1)),
            (11.00 + 0.78 * math.cos(a1), Z_F1 + 0.96 + 0.34 * math.sin(a1)),
        ]
        int_b.add_xz_prism("NE", v_pts, 3.130, 3.185, "DUHME_Brick")
    # Wrought-iron fire grate, glowing warm amber embers & stacked charred logs RECESSED INSIDE the true firebox!
    int_b.add_box("NE", 10.50, 11.50, 2.66, 2.98, Z_F1 + 0.19, Z_F1 + 0.23, "DUHME_Fire_Ember")
    int_b.add_box("NE", 10.42, 11.58, 2.99, 3.04, Z_F1 + 0.19, Z_F1 + 0.30, "DUHME_Iron_Black")
    for gr_x in (10.52, 10.76, 11.00, 11.24, 11.48):
        int_b.add_box("NE", gr_x - 0.014, gr_x + 0.014, 2.68, 3.02, Z_F1 + 0.235, Z_F1 + 0.265, "DUHME_Iron_Black")
    int_b.add_box("NE", 10.56, 11.44, 2.72, 2.83, Z_F1 + 0.270, Z_F1 + 0.36, "DUHME_Charcoal")
    int_b.add_box("NE", 10.64, 11.36, 2.84, 2.94, Z_F1 + 0.270, Z_F1 + 0.35, "DUHME_Charcoal")
    int_b.add_box("NE", 10.70, 11.30, 2.77, 2.88, Z_F1 + 0.368, Z_F1 + 0.44, "DUHME_Charcoal")
    # Photo-matched Floral-Red & Cream Lounge Sofas (sleek modern lines matching rgcollaborative_image1.jpg!), Armchairs & Black Leather Ottomans!
    add_beveled_sofa(int_b, "NE", 7.40, 9.60, Z_F1 + 0.022, 2.60, "+Y", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson", pillows=False)
    add_beveled_sofa(int_b, "NE", 7.40, 12.60, Z_F1 + 0.022, 2.40, "-Y", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold", pillows=False)
    add_beveled_sofa(int_b, "NE", 4.80, 11.10, Z_F1 + 0.022, 1.35, "+X", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson", pillows=False)
    add_beveled_sofa(int_b, "NE", 10.60, 11.10, Z_F1 + 0.022, 1.35, "-X", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson", pillows=False)
    add_ottoman(int_b, "NE", 6.80, 11.10, Z_F1 + 0.022, 0.95, 0.72)
    add_ottoman(int_b, "NE", 8.15, 11.10, Z_F1 + 0.022, 0.95, 0.72)
    # Study/social bistro tables w/ contoured black leather cafe chairs near fireplace (rgcollaborative_image1.jpg!)
    for ts in (12.8, 14.3):
        int_b.add_cyl("NE", ts, 6.20, Z_F1 + 0.022, Z_F1 + 0.74, 0.05, 0.05, 12, "DUHME_Iron_Black")
        int_b.add_cyl("NE", ts, 6.20, Z_F1 + 0.745, Z_F1 + 0.79, 0.52, 0.52, 28, "DUHME_Wood_Walnut")
        add_contoured_chair(int_b, "NE", ts, 5.48, Z_F1 + 0.014, facing="+Y", frame_mat="DUHME_Iron_Black", seat_mat="DUHME_Leather_Black")
        add_contoured_chair(int_b, "NE", ts, 6.92, Z_F1 + 0.014, facing="-Y", frame_mat="DUHME_Iron_Black", seat_mat="DUHME_Leather_Black")
    add_framed_art(grx_b, int_b, "NE", 10.10, 11.90, 3.132, 3.19, Z_F1 + 1.82, Z_F1 + 2.66, "+Y", "DUHME_Tex_Art", "DUHME_Wood_Tudor")

    # --- 3C. AMELIA EARHART READING ROOM & RECEPTION PARLOR (NW Wing F1, s = 2.2 .. 15.8) ---
    int_b.add_wall_y_punched("NW", 15.72, 15.88, T_IN + T_EXT, T_OUT - T_EXT, Z_F1 + 0.008, Z_CF1 - 0.008,
                             [(7.60, 9.50, Z_F1 + 0.008, Z_F1 + 2.36)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.50, 15.72, 15.88, Z_F1 + 0.008, Z_F1 + 2.36, axis="Y", ajar_deg=0.0)
    int_b.add_box("NW", 2.80, 15.00, 3.40, 13.80, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Rug_Rose")
    # Centerpiece Archival AMELIA EARHART Tribute Wall Display (1935-1937 Duhme Resident!) on partition s = 15.72
    add_framed_art(grx_b, int_b, "NW", 15.62, 15.70, 10.20, 13.40, Z_F1 + 1.08, Z_F1 + 2.68, "-X", "DUHME_Tex_Earhart", "DUHME_Wood_Tudor")
    # Built-in oak window seat inside the 1F SW copper-roofed polygonal bay (s = -1.6..+0.2, t = 14.8..15.8)!
    int_b.add_box("NW", -1.45, 0.15, 14.85, 15.65, Z_F1 + 0.008, Z_F1 + 0.46, "DUHME_Wood_Tudor")
    int_b.add_soft_cushion("NW", -1.40, 0.10, 14.88, 15.62, Z_F1 + 0.468, Z_F1 + 0.56, "DUHME_Fabric_Crimson", r_bev=0.024)
    # 3 Grand Stocked Walnut Bookcases (2 along inner courtyard piers + 1 full-height showcase bookcase flanking Earhart wall in int_03!)
    add_stocked_bookcase(int_b, "NW", 4.75, 6.45, 2.44, 2.92, Z_F1, Z_F1 + 2.28, open_dir="+Y")
    add_stocked_bookcase(int_b, "NW", 8.35, 10.05, 2.44, 2.92, Z_F1, Z_F1 + 2.28, open_dir="+Y")
    add_stocked_bookcase(int_b, "NW", 15.18, 15.68, 3.60, 7.10, Z_F1, Z_F1 + 2.32, open_dir="-X")
    # Grand library reading tables w/ 4 contoured slat-back walnut chairs, open books & sculpted brass banker's lamps!
    for rs in (5.6, 11.4):
        int_b.add_box("NW", rs - 1.35, rs + 1.35, 7.60, 9.40, Z_F1 + 0.72, Z_F1 + 0.78, "DUHME_Wood_Walnut")
        for lx in (rs - 1.20, rs + 1.12):
            for ly in (7.72, 9.20):
                int_b.add_box("NW", lx, lx + 0.08, ly, ly + 0.08, Z_F1 + 0.022, Z_F1 + 0.712, "DUHME_Wood_Walnut")
        for ch_x in (rs - 0.65, rs + 0.65):
            add_contoured_chair(int_b, "NW", ch_x, 7.18, Z_F1 + 0.014, facing="+Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")
            add_contoured_chair(int_b, "NW", ch_x, 9.82, Z_F1 + 0.014, facing="-Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Cognac")
        # Open hardcover books & notebooks on reading table
        int_b.add_box("NW", rs - 0.92, rs - 0.58, 7.95, 8.32, Z_F1 + 0.786, Z_F1 + 0.822, "DUHME_Book_0")
        int_b.add_box("NW", rs + 0.55, rs + 0.90, 8.75, 9.10, Z_F1 + 0.786, Z_F1 + 0.818, "DUHME_Book_1")
        # Sculpted brass emerald-hood banker's lamp!
        add_banker_lamp(int_b, "NW", rs, 8.50, Z_F1 + 0.786)
        add_ceiling_troffer(int_b, "NW", rs, 8.50, Z_CF1, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_F1_Earhart_{int(rs)}", "NW", rs, 8.50, Z_CF1 - 0.16, 2.2, 2.2, 300.0)
    # Museum display pedestal w/ brass Amelia Earhart Lockheed Electra 10E model airplane!
    int_b.add_box("NW", 14.35, 15.05, 11.45, 12.15, Z_F1 + 0.022, Z_F1 + 1.02, "DUHME_Wood_Tudor")
    int_b.add_box("NW", 14.32, 15.08, 11.42, 12.18, Z_F1 + 1.028, Z_F1 + 1.06, "DUHME_Granite_Top")
    int_b.add_cyl("NW", 14.70, 11.80, Z_F1 + 1.068, Z_F1 + 1.24, 0.03, 0.015, 8, "DUHME_Brass")
    int_b.add_box("NW", 14.42, 14.98, 11.75, 11.85, Z_F1 + 1.245, Z_F1 + 1.31, "DUHME_Brass")  # fuselage
    int_b.add_box("NW", 14.62, 14.78, 11.42, 12.18, Z_F1 + 1.255, Z_F1 + 1.28, "DUHME_Brass")  # wings
    int_b.add_box("NW", 14.42, 14.50, 11.64, 11.96, Z_F1 + 1.28, Z_F1 + 1.30, "DUHME_Brass")   # tailplane
    add_framed_art(grx_b, int_b, "NW", 12.20, 13.70, 2.44, 2.52, Z_F1 + 1.18, Z_F1 + 2.24, "+Y", "DUHME_Tex_Aviation", "DUHME_Wood_Tudor")
    add_beveled_sofa(int_b, "NW", 8.50, 12.60, Z_F1 + 0.022, 2.20, "-Y", "DUHME_Fabric_Navy", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold")
    add_beveled_sofa(int_b, "NW", 8.50, 4.60, Z_F1 + 0.022, 2.20, "+Y", "DUHME_Fabric_Navy", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold")
    # Cozy cognac-leather reading armchairs flanking the Earhart reading parlor
    add_beveled_sofa(int_b, "NW", 12.10, 12.50, Z_F1 + 0.022, 1.12, "-Y", "DUHME_Leather_Cognac", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold", pillows=False)
    add_beveled_sofa(int_b, "NW", 12.10, 4.60, Z_F1 + 0.022, 1.12, "+Y", "DUHME_Leather_Cognac", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold", pillows=False)

    # --- 3D. 1F OUTER WING RESIDENTIAL SUITES, ADA RESTROOMS & WING-END STUDY LOUNGES (s = 15.88 .. 32.96 on BOTH NW & NE!) ---
    quilts = ("DUHME_Fabric_Crimson", "DUHME_Fabric_Navy", "DUHME_Fabric_Sage", "DUHME_Fabric_Gold")
    suite_arts = ("DUHME_Tex_BellTower", "DUHME_Tex_Botanical", "DUHME_Tex_Aviation", "DUHME_Tex_Art")
    for wi, wframe in enumerate(("NW", "NE")):
        # Corridor walls (t = 7.50..7.66 & 9.44..9.60) w/ varied realistic door angles & engraved bronze room plaques!
        c_in_ops = [(17.6, 18.6, Z_F1 + 0.008, Z_F1 + 2.24), (21.6, 22.6, Z_F1 + 0.008, Z_F1 + 2.24), (25.6, 26.6, Z_F1 + 0.008, Z_F1 + 2.24)]
        c_out_ops = [(17.6, 18.6, Z_F1 + 0.008, Z_F1 + 2.24), (21.6, 22.6, Z_F1 + 0.008, Z_F1 + 2.24), (25.6, 26.6, Z_F1 + 0.008, Z_F1 + 2.24)]
        int_b.add_wall_x_punched(wframe, 15.89, 29.04, 7.50, 7.66, Z_F1 + 0.008, Z_CF1 - 0.008, c_in_ops, "DUHME_Wall_Cream")
        int_b.add_wall_x_punched(wframe, 15.89, 29.04, 9.44, 9.60, Z_F1 + 0.008, Z_CF1 - 0.008, c_out_ops, "DUHME_Wall_Cream")
        f1_in_aj = (0.0, 12.0, 0.0)
        f1_out_aj = (8.0, 0.0, 10.0)
        for di, (c0, c1, za, zb) in enumerate(c_in_ops):
            add_cased_door(int_b, wframe, c0, c1, 7.50, 7.66, za, zb, axis="X", ajar_deg=f1_in_aj[di], swing_dir=-1.0, plaque_dir=1.0, grx=grx_b, plaque_idx=di)
        for di, (c0, c1, za, zb) in enumerate(c_out_ops):
            add_cased_door(int_b, wframe, c0, c1, 9.44, 9.60, za, zb, axis="X", ajar_deg=f1_out_aj[di], swing_dir=1.0, plaque_dir=-1.0, grx=grx_b, plaque_idx=(di + 1) % 4)
        int_b.add_box(wframe, 15.95, 29.00, 7.72, 9.38, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Floor_Corridor")
        # Subdivide into 1F ADA Bath (s = 15.89..21.5, inner) + 5 furnished student rooms aligned strictly to solid wall piers (21.5, 25.6)!
        for sp in (21.5, 25.6):
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, T_IN + T_EXT + 0.014, 7.48, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Cream")
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, 9.62, T_OUT - T_EXT - 0.014, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Cream")
        add_community_bath(int_b, gls_b, coll, root, wframe, 15.92, 18.60, 2.44, 7.44, Z_F1, Z_CF1, f"F1_{wframe}")
        for ri, (rs0, rs1, side_t) in enumerate([(21.6, 25.5, "IN"), (25.7, 29.0, "IN"),
                                                 (15.9, 21.4, "OUT"), (21.6, 25.5, "OUT"), (25.7, 29.0, "OUT")]):
            q = quilts[(ri + wi) % 4]
            if side_t == "IN":
                add_twin_bed(int_b, wframe, rs0 + 0.25, 3.30, Z_F1, "X", q)
                add_study_desk(int_b, wframe, rs1 - 0.90, 5.80, Z_F1, "X", -1.0)
                add_wardrobe(int_b, wframe, rs0 + 0.25, rs0 + 0.85, 6.20, 7.30, Z_F1, Z_F1 + 2.02, open_dir="+X")
                add_fixture_light(coll, root, f"L_F1_{wframe}_R{ri}", wframe, 0.5 * (rs0 + rs1), 4.95, Z_CF1 - 0.16, 1.2, 1.2, 150.0)
            else:
                add_twin_bed(int_b, wframe, rs0 + 0.25, 12.60, Z_F1, "X", q)
                add_study_desk(int_b, wframe, rs1 - 0.90, 10.60, Z_F1, "X", 1.0)
                add_wardrobe(int_b, wframe, rs0 + 0.25, rs0 + 0.85, 9.75, 10.85, Z_F1, Z_F1 + 2.02, open_dir="+X")
                add_fixture_light(coll, root, f"L_F1_{wframe}_R{ri}", wframe, 0.5 * (rs0 + rs1), 12.10, Z_CF1 - 0.16, 1.2, 1.2, 150.0)
        for lc in (18.5, 23.0, 27.2):
            add_ceiling_troffer(int_b, wframe, lc, 8.55, Z_CF1, 0.65, 0.65)
            add_fixture_light(coll, root, f"L_F1_{wframe}_C{int(lc)}", wframe, lc, 8.55, Z_CF1 - 0.14, 1.2, 1.2, 150.0)
        add_exit_sign(grx_b, int_b, wframe, 28.4, 8.55, Z_CF1, axis="Y")
        # Partitioned & furnished 1F Wing-End Corner Study Lounge (s = 29.06..32.96 -> ZERO empty end pavilions!)
        furnish_wing_end_lounge(int_b, grx_b, coll, root, wframe, Z_F1, Z_CF1, f"F1_{wframe}_End",
                                art_mat="DUHME_Tex_Aviation" if wi == 0 else "DUHME_Tex_Botanical")

    # =========================================================================
    # 4. LEVEL B1 (HALF-BASEMENT): COMMERCIAL LAUNDRY, MUSIC PRACTICE ROOM,
    #    RECREATION & BILLIARDS LOUNGE, STUDY NOOKS & WINDSOR TUNNEL PORTAL!
    # =========================================================================
    # Central B1 Lobby + WINDSOR UNDERGROUND TUNNEL CONNECTOR (North wall v = -0.34, recessed dark-oak/bronze double tunnel doors w/ glazed vision lites & chrome panic push bars!)
    int_b.add_box("CORE", -1.45, -1.12, -0.72, -0.36, Z_B1 + 0.008, Z_B1 + 2.34, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 1.12, 1.45, -0.72, -0.36, Z_B1 + 0.008, Z_B1 + 2.34, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -1.11, 1.11, -0.72, -0.36, Z_B1 + 1.84, Z_B1 + 2.34, "DUHME_Wood_Tudor")
    # Recessed brushed-steel threshold + warm recessed tunnel corridor depth behind vision lites
    int_b.add_box("CORE", -1.11, 1.11, -0.70, -0.46, Z_B1 + 0.008, Z_B1 + 0.022, "DUHME_Steel_Brushed")
    int_b.add_box("CORE", -1.11, 1.11, -0.44, -0.36, Z_B1 + 0.024, Z_B1 + 1.83, "DUHME_Wall_Gold")
    int_b.add_box("CORE", -0.80, 0.80, -0.48, -0.45, Z_B1 + 1.56, Z_B1 + 1.72, "DUHME_Lamp_Warm")  # warm distant tunnel corridor light visible through vision glass!
    # Paired recessed dark-oak & bronze double tunnel doors w/ kickplates, upper glazed vision lites & brushed-chrome horizontal panic push bars!
    for s_sgn in (-1.0, 1.0):
        dx0, dx1 = (-1.10, -0.016) if s_sgn < 0 else (0.016, 1.10)
        gx0, gx1 = (-0.88, -0.22) if s_sgn < 0 else (0.22, 0.88)
        # Lower solid dark-oak panel + brushed-steel kickplate
        int_b.add_box("CORE", dx0, dx1, -0.62, -0.54, Z_B1 + 0.026, Z_B1 + 1.04, "DUHME_Door_OakDark")
        int_b.add_box("CORE", dx0 + 0.03, dx1 - 0.03, -0.640, -0.628, Z_B1 + 0.030, Z_B1 + 0.28, "DUHME_Steel_Brushed")
        # Upper stiles + top rail framing upper glazed vision lite
        int_b.add_box("CORE", dx0, gx0, -0.62, -0.54, Z_B1 + 1.046, Z_B1 + 1.83, "DUHME_Door_OakDark")
        int_b.add_box("CORE", gx1, dx1, -0.62, -0.54, Z_B1 + 1.046, Z_B1 + 1.83, "DUHME_Door_OakDark")
        int_b.add_box("CORE", gx0 + 0.006, gx1 - 0.006, -0.62, -0.54, Z_B1 + 1.69, Z_B1 + 1.83, "DUHME_Door_OakDark")
        # Dark-bronze vision lite trim bezel + glazing pane
        int_b.add_box("CORE", gx0 + 0.006, gx0 + 0.030, -0.630, -0.530, Z_B1 + 1.046, Z_B1 + 1.684, "DUHME_Bronze_Dark")
        int_b.add_box("CORE", gx1 - 0.030, gx1 - 0.006, -0.630, -0.530, Z_B1 + 1.046, Z_B1 + 1.684, "DUHME_Bronze_Dark")
        int_b.add_box("CORE", gx0 + 0.034, gx1 - 0.034, -0.630, -0.530, Z_B1 + 1.046, Z_B1 + 1.072, "DUHME_Bronze_Dark")
        int_b.add_box("CORE", gx0 + 0.034, gx1 - 0.034, -0.630, -0.530, Z_B1 + 1.658, Z_B1 + 1.684, "DUHME_Bronze_Dark")
        int_b.add_glass_quad_outward("CORE", [
            (gx0 + 0.036, -0.58, Z_B1 + 1.076), (gx1 - 0.036, -0.58, Z_B1 + 1.076),
            (gx1 - 0.036, -0.58, Z_B1 + 1.654), (gx0 + 0.036, -0.58, Z_B1 + 1.654),
        ], (0.0, -1.0, 0.0), "DUHME_Glass")
        # Brushed-chrome horizontal commercial panic push bar + twin end mounting brackets!
        int_b.add_box("CORE", dx0 + 0.12, dx1 - 0.12, -0.688, -0.654, Z_B1 + 0.91, Z_B1 + 0.97, "DUHME_Chrome")
        int_b.add_box("CORE", dx0 + 0.12, dx0 + 0.18, -0.652, -0.628, Z_B1 + 0.90, Z_B1 + 0.98, "DUHME_Bronze_Dark")
        int_b.add_box("CORE", dx1 - 0.18, dx1 - 0.12, -0.652, -0.628, Z_B1 + 0.90, Z_B1 + 0.98, "DUHME_Bronze_Dark")
    # Dark-bronze vertical center astragal between the double tunnel doors
    int_b.add_box("CORE", -0.014, 0.014, -0.642, -0.535, Z_B1 + 0.026, Z_B1 + 1.83, "DUHME_Bronze_Dark")
    add_framed_art(grx_b, int_b, "CORE", -1.35, 1.35, -0.79, -0.73, Z_B1 + 1.86, Z_B1 + 2.32, "-Y", "DUHME_Tex_Tunnel", "DUHME_Wood_Tudor")
    # B1 Central Lobby welcome rug, oak seating bench & grounded walnut cove baseboards!
    int_b.add_box("CORE", -2.10, 2.10, -11.10, -8.10, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Floor_Corridor")
    int_b.add_box("CORE", -1.98, -1.955, -5.78, -3.22, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", 2.355, 2.38, -5.78, -3.42, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", -2.68, -2.00, -5.835, -5.810, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", -4.58, -3.90, -5.835, -5.810, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", 2.40, 2.66, -5.835, -5.810, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", 4.14, 4.40, -5.835, -5.810, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    int_b.add_box("CORE", -5.20, -3.10, -8.30, -7.65, Z_B1 + 0.008, Z_B1 + 0.44, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -5.12, -3.18, -8.24, -7.71, Z_B1 + 0.448, Z_B1 + 0.52, "DUHME_Leather_Cognac")
    add_ceiling_troffer(int_b, "CORE", 0.0, -9.2, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_Lobby_S", "CORE", 0.0, -9.2, Z_CB1 - 0.14, 2.0, 2.0, 240.0)
    add_ceiling_troffer(int_b, "CORE", 0.2, -3.0, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_Lobby_N", "CORE", 0.2, -3.0, Z_CB1 - 0.14, 1.8, 1.8, 220.0)

    # B1 NW WING: COMMERCIAL LAUNDRY (s = 3..12.8) + MUSIC PRACTICE ROOM w/ UPRIGHT PIANO (s = 13.0..21.5) + B1 BATH/STUDY!
    int_b.add_wall_y_punched("NW", 12.80, 12.96, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.60, 9.20, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.20, 12.80, 12.96, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=0.0)
    int_b.add_wall_y_punched("NW", 21.44, 21.60, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.60, 9.20, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.20, 21.44, 21.60, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=0.0)
    # 8 Front-Load Commercial Washers/Dryers w/ TRUE 16-segment circular brushed-chrome porthole drums & control dials!
    for side_y, od_y in ((2.50, 1.0), (13.78, -1.0)):
        for mi in range(4):
            ms = 4.2 + mi * 2.2
            int_b.add_box("NW", ms, ms + 0.88, side_y, side_y + 0.82, Z_B1 + 0.008, Z_B1 + 1.12, "DUHME_Steel_Brushed")
            # Dark control fascia + circular chrome selector dial & amber LEDs
            fy0, fy1 = (side_y + 0.828, side_y + 0.848) if od_y > 0 else (side_y - 0.028, side_y - 0.008)
            int_b.add_box("NW", ms + 0.06, ms + 0.82, fy0, fy1, Z_B1 + 0.94, Z_B1 + 1.08, "DUHME_Iron_Black")
            dy0, dy1 = (fy1 + 0.008, fy1 + 0.028) if od_y > 0 else (fy0 - 0.028, fy0 - 0.008)
            int_b.add_cyl_y("NW", ms + 0.44, dy0, dy1, Z_B1 + 1.01, 0.036, 12, "DUHME_Chrome")
            int_b.add_box("NW", ms + 0.64, ms + 0.72, dy0, dy1, Z_B1 + 0.99, Z_B1 + 1.03, "DUHME_LED_Amber")
            # 16-segment circular brushed-chrome porthole bezel + proud dark circular glass drum (0 Chrome-OLED SAT!)
            py0, py1 = (side_y + 0.828, side_y + 0.868) if od_y > 0 else (side_y - 0.048, side_y - 0.008)
            gy0, gy1 = (py1 + 0.008, py1 + 0.024) if od_y > 0 else (py0 - 0.024, py0 - 0.008)
            int_b.add_cyl_y("NW", ms + 0.44, py0, py1, Z_B1 + 0.56, 0.25, 16, "DUHME_Chrome")
            int_b.add_cyl_y("NW", ms + 0.44, gy0, gy1, Z_B1 + 0.56, 0.185, 16, "DUHME_Screen_OLED")
    # Twin butcher-block oak folding islands w/ 3D hollow woven wicker baskets & layered folded towels + commercial utility sink + signage!
    for fi_l, fs in enumerate((6.4, 10.6)):
        int_b.add_box("NW", fs - 1.10, fs + 1.10, 7.60, 9.20, Z_B1 + 0.84, Z_B1 + 0.90, "DUHME_Wood_Oak")
        for lx in (fs - 1.00, fs + 0.92):
            for ly in (7.68, 9.04):
                int_b.add_box("NW", lx, lx + 0.08, ly, ly + 0.08, Z_B1 + 0.008, Z_B1 + 0.832, "DUHME_Steel_Brushed")
        add_wicker_basket(int_b, "NW", fs - 0.66, fs - 0.06, 7.98, 8.76, Z_B1 + 0.908, "DUHME_Fabric_Navy" if fi_l == 0 else "DUHME_Fabric_Crimson")
        add_wicker_basket(int_b, "NW", fs + 0.08, fs + 0.68, 8.04, 8.78, Z_B1 + 0.908, "DUHME_Fabric_Crimson" if fi_l == 0 else "DUHME_Fabric_Sage")
    # Commercial stainless utility sink + gooseneck faucet along far solid partition (s = 12.16..12.76, t = 5.45..6.70)
    int_b.add_box("NW", 12.16, 12.76, 5.45, 6.70, Z_B1 + 0.56, Z_B1 + 0.60, "DUHME_Steel_Brushed")
    int_b.add_box("NW", 12.16, 12.20, 5.45, 6.70, Z_B1 + 0.604, Z_B1 + 0.90, "DUHME_Steel_Brushed")
    int_b.add_box("NW", 12.72, 12.76, 5.45, 6.70, Z_B1 + 0.604, Z_B1 + 1.12, "DUHME_Steel_Brushed")
    int_b.add_box("NW", 12.208, 12.712, 5.45, 5.49, Z_B1 + 0.604, Z_B1 + 0.90, "DUHME_Steel_Brushed")
    int_b.add_box("NW", 12.208, 12.712, 6.66, 6.70, Z_B1 + 0.604, Z_B1 + 0.90, "DUHME_Steel_Brushed")
    for lx_s in (12.20, 12.68):
        for ly_s in (5.50, 6.60):
            int_b.add_cyl("NW", lx_s, ly_s, Z_B1 + 0.008, Z_B1 + 0.555, 0.022, 0.022, 8, "DUHME_Chrome")
    int_b.add_cyl("NW", 12.68, 6.08, Z_B1 + 1.00, Z_B1 + 1.24, 0.016, 0.014, 8, "DUHME_Chrome")
    int_b.add_box("NW", 12.46, 12.68, 6.066, 6.094, Z_B1 + 1.22, Z_B1 + 1.25, "DUHME_Chrome")
    int_b.add_cyl("NW", 12.47, 6.08, Z_B1 + 1.14, Z_B1 + 1.22, 0.012, 0.014, 8, "DUHME_Chrome")
    # Framed "DUHME LAUNDRY ROOM" wall sign prominently on far partition (s = 12.72..12.78, t = 9.75..11.45)
    add_framed_art(grx_b, int_b, "NW", 12.72, 12.78, 9.75, 11.45, Z_B1 + 1.25, Z_B1 + 2.15, "-X", "DUHME_Tex_LaundrySign", "DUHME_Wood_Tudor")
    for ls in (6.0, 11.2):
        add_ceiling_troffer(int_b, "NW", ls, 8.40, Z_CB1, 0.75, 0.75)
        add_fixture_light(coll, root, f"L_B1_Laundry_{int(ls)}", "NW", ls, 8.40, Z_CB1 - 0.14, 2.0, 2.0, 260.0)

    # B1 Music Practice Room (s = 12.96..21.44): Ebony Upright Piano, 2 Tilted Orchestral Music Stands w/ Sheet Music, 3 Contoured Chairs & Slatted Acoustic Panels!
    int_b.add_box("NW", 15.2, 20.6, 4.6, 12.2, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Rug_Rose")
    int_b.add_box("NW", 17.5, 19.2, 2.55, 3.15, Z_B1 + 0.008, Z_B1 + 1.32, "DUHME_Piano_Ebony")
    int_b.add_box("NW", 17.55, 19.15, 3.16, 3.50, Z_B1 + 0.72, Z_B1 + 0.80, "DUHME_Piano_Ebony")
    int_b.add_box("NW", 17.64, 19.06, 3.18, 3.46, Z_B1 + 0.808, Z_B1 + 0.835, "DUHME_Trim_White")  # ivory keys
    for ki in range(14):
        int_b.add_box("NW", 17.70 + ki * 0.095, 17.74 + ki * 0.095, 3.18, 3.34, Z_B1 + 0.840, Z_B1 + 0.862, "DUHME_Piano_Ebony")
    # Piano bench
    int_b.add_box("NW", 17.90, 18.80, 3.72, 4.12, Z_B1 + 0.44, Z_B1 + 0.50, "DUHME_Piano_Ebony")
    for lx in (17.94, 18.70):
        for ly in (3.76, 4.02):
            int_b.add_box("NW", lx, lx + 0.06, ly, ly + 0.06, Z_B1 + 0.022, Z_B1 + 0.432, "DUHME_Piano_Ebony")
    # 2 Black Orchestral Music Stands w/ 53-deg slanted conductor desks + mapped sheet-music scores & 3 Contoured Rehearsal Chairs!
    for ms_x, ms_y in ((16.30, 5.45), (19.65, 5.45)):
        add_angled_music_stand(int_b, grx_b, "NW", ms_x, ms_y, Z_B1)
    for ch_x, ch_y in ((16.15, 6.45), (17.85, 6.75), (19.55, 6.45)):
        add_contoured_chair(int_b, "NW", ch_x, ch_y, Z_B1 + 0.014, facing="-Y", frame_mat="DUHME_Iron_Black", seat_mat="DUHME_Fabric_Navy")
    # Stocked Walnut Sheet-Music Bookcase along West partition (s = 13.02..13.50, t = 4.20..6.70, clear of baseboard!)
    add_stocked_bookcase(int_b, "NW", 13.02, 13.50, 4.20, 6.70, Z_B1, Z_B1 + 2.15, open_dir="+X")
    # 4 Studio Slatted-Walnut & Fabric Acoustic Absorption/Diffuser Panels on Music Room partitions (0 SAT!)
    for ap_t, ap_m in ((10.2, "DUHME_Fabric_Navy"), (12.4, "DUHME_Fabric_Gold")):
        int_b.add_box("NW", 12.974, 13.02, ap_t - 0.72, ap_t + 0.72, Z_B1 + 0.92, Z_B1 + 2.18, "DUHME_Wood_Walnut")
        int_b.add_box("NW", 13.028, 13.05, ap_t - 0.66, ap_t + 0.66, Z_B1 + 0.98, Z_B1 + 2.12, ap_m)
        for ri_a in range(6):
            ry_a = ap_t - 0.55 + ri_a * 0.22
            int_b.add_box("NW", 13.058, 13.078, ry_a - 0.024, ry_a + 0.024, Z_B1 + 0.99, Z_B1 + 2.11, "DUHME_Wood_Walnut")
    for ap_t, ap_m in ((4.2, "DUHME_Fabric_Gold"), (10.6, "DUHME_Fabric_Navy")):
        int_b.add_box("NW", 21.38, 21.426, ap_t - 0.72, ap_t + 0.72, Z_B1 + 0.92, Z_B1 + 2.18, "DUHME_Wood_Walnut")
        int_b.add_box("NW", 21.35, 21.372, ap_t - 0.66, ap_t + 0.66, Z_B1 + 0.98, Z_B1 + 2.12, ap_m)
        for ri_a in range(6):
            ry_a = ap_t - 0.55 + ri_a * 0.22
            int_b.add_box("NW", 21.322, 21.342, ry_a - 0.024, ry_a + 0.024, Z_B1 + 0.99, Z_B1 + 2.11, "DUHME_Wood_Walnut")
    add_beveled_sofa(int_b, "NW", 18.4, 11.4, Z_B1 + 0.022, 2.2, "-Y", "DUHME_Fabric_Sage", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    add_ceiling_troffer(int_b, "NW", 18.4, 8.4, Z_CB1, 0.75, 0.75)
    add_fixture_light(coll, root, "L_B1_Music", "NW", 18.4, 8.4, Z_CB1 - 0.14, 2.0, 2.0, 240.0)
    # B1 NW Study Lounge, Restroom & Wing-End Group Study Room (s = 21.6..32.8 -> ZERO empty cavernous basement end!)
    add_community_bath(int_b, gls_b, coll, root, "NW", 22.3, 25.8, 2.5, 6.8, Z_B1, Z_CB1, "B1_NW")
    # Partition separating B1 NW Study Lounge from end-pavilion stairwell/egress study room at s = 29.06..29.22
    int_b.add_wall_y_punched("NW", 29.06, 29.22, 6.64, T_END_OUT - T_EXT - 0.02, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(8.20, 9.30, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 8.20, 9.30, 29.06, 29.22, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=12.0, swing_dir=1.0)
    # B1 NW Study Lounge furnishings (s = 21.8..28.8): Area rug strictly under sofa/table, 2 study desks clear of rug, bookcase & wall art
    int_b.add_box("NW", 22.8, 28.2, 8.4, 11.9, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Rug_Rose")
    add_study_desk(int_b, "NW", 23.6, 13.0, Z_B1, "X", -1.0)
    add_study_desk(int_b, "NW", 27.2, 13.0, Z_B1, "X", -1.0)
    add_beveled_sofa(int_b, "NW", 25.6, 9.6, Z_B1 + 0.022, 2.2, "+Y", "DUHME_Fabric_Navy", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    int_b.add_box("NW", 24.8, 26.4, 10.6, 11.4, Z_B1 + 0.42, Z_B1 + 0.47, "DUHME_Wood_Walnut")
    for lx in (24.88, 26.26):
        for ly in (10.66, 11.28):
            int_b.add_box("NW", lx, lx + 0.06, ly, ly + 0.06, Z_B1 + 0.022, Z_B1 + 0.412, "DUHME_Wood_Walnut")
    add_stocked_bookcase(int_b, "NW", 21.66, 22.12, 10.2, 13.2, Z_B1, Z_B1 + 2.08, open_dir="+X")
    add_framed_art(grx_b, int_b, "NW", 28.98, 29.04, 10.4, 12.2, Z_B1 + 1.15, Z_B1 + 2.02, "-X", "DUHME_Tex_Botanical", "DUHME_Wood_Walnut")
    add_ceiling_troffer(int_b, "NW", 26.2, 10.4, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_NW_Study", "NW", 26.2, 10.4, Z_CB1 - 0.14, 1.8, 1.8, 220.0)
    # B1 NW End-Pavilion Group Study Room (s = 29.3..32.8, t = 6.8..13.9): group conference table w/ 4 contoured chairs + troffer!
    int_b.add_box("NW", 30.2, 32.0, 9.4, 11.8, Z_B1 + 0.72, Z_B1 + 0.77, "DUHME_Wood_Walnut")
    for lx in (30.30, 31.83):
        for ly in (9.50, 11.63):
            int_b.add_box("NW", lx, lx + 0.07, ly, ly + 0.07, Z_B1 + 0.008, Z_B1 + 0.712, "DUHME_Wood_Walnut")
    for ch_y in (10.05, 11.15):
        add_contoured_chair(int_b, "NW", 29.82, ch_y, Z_B1, facing="+X", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Black")
        add_contoured_chair(int_b, "NW", 32.38, ch_y, Z_B1, facing="-X", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Black")
    add_ceiling_troffer(int_b, "NW", 31.1, 10.6, Z_CB1, 0.68, 0.68)
    add_fixture_light(coll, root, "L_B1_NW_End", "NW", 31.1, 10.6, Z_CB1 - 0.14, 1.6, 1.6, 180.0)

    # B1 NE WING: STUDENT RECREATION, BILLIARDS & TV LOUNGE (s=2.2..18.42) + FITNESS & STUDY LOUNGE (18.58..25.52) + MECHANICAL (25.68..28.9)!
    # Extended dark-carpet floor right up to baseboards (t = 2.48..14.60 -> ZERO ambiguous pale strip under baseboard!)
    int_b.add_box("NE", 2.8, 18.36, 2.48, 14.60, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Floor_Corridor")
    # Billiards Pool Table w/ walnut cushion rails, 6 pockets, 15 racked balls & triple billiard pendant!
    pxc, pyc = 8.4, 8.4
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc - 0.72, pyc + 0.72, Z_B1 + 0.68, Z_B1 + 0.80, "DUHME_Wood_Walnut")
    for lx in (pxc - 1.18, pxc + 1.06):
        for ly in (pyc - 0.62, pyc + 0.50):
            int_b.add_box("NE", lx, lx + 0.12, ly, ly + 0.12, Z_B1 + 0.022, Z_B1 + 0.672, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.22, pxc + 1.22, pyc - 0.62, pyc + 0.62, Z_B1 + 0.808, Z_B1 + 0.84, "DUHME_Pool_Felt")
    # Raised walnut rails + 6 dark pockets
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc - 0.72, pyc - 0.62, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc + 0.62, pyc + 0.72, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.32, pxc - 1.22, pyc - 0.61, pyc + 0.61, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc + 1.22, pxc + 1.32, pyc - 0.61, pyc + 0.61, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    for pkx in (pxc - 1.20, pxc, pxc + 1.20):
        for pky in (pyc - 0.60, pyc + 0.60):
            int_b.add_cyl("NE", pkx, pky, Z_B1 + 0.844, Z_B1 + 0.86, 0.055, 0.055, 10, "DUHME_Iron_Black")
    # Racked 15-ball triangle + cue ball
    ball_mats = ("DUHME_Fabric_Crimson", "DUHME_Fabric_Gold", "DUHME_Fabric_Navy", "DUHME_Book_2", "DUHME_Book_4")
    int_b.add_ellipsoid("NE", pxc - 0.65, pyc, Z_B1 + 0.875, 0.032, 0.032, 0.032, "DUHME_Trim_White", 8, 5)
    for row in range(5):
        for col in range(row + 1):
            bx = pxc + 0.42 + row * 0.058
            by = pyc + (col - 0.5 * row) * 0.066
            int_b.add_ellipsoid("NE", bx, by, Z_B1 + 0.875, 0.030, 0.030, 0.030, ball_mats[(row + col) % 5], 8, 5)
    # Triple green-shade billiard pendant above pool table
    for bx in (pxc - 0.65, pxc, pxc + 0.65):
        int_b.add_cyl("NE", bx, pyc, Z_CB1 - 0.58, Z_CB1 - 0.01, 0.014, 0.014, 6, "DUHME_Brass")
        int_b.add_cyl("NE", bx, pyc, Z_CB1 - 0.72, Z_CB1 - 0.58, 0.22, 0.06, 12, "DUHME_Lamp_Green")
        int_b.add_ellipsoid("NE", bx, pyc, Z_CB1 - 0.72, 0.06, 0.06, 0.05, "DUHME_Lamp_Warm", 8, 5)
    # TV Lounge corner: OLED TV centered strictly on solid pier (s=16.35..18.05, >0.85 m clear of BOTH basement windows!) + walnut console seated cleanly on carpet!
    int_b.add_box("NE", 16.20, 18.20, 2.50, 3.02, Z_B1 + 0.022, Z_B1 + 0.56, "DUHME_Wood_Walnut")
    int_b.add_box("NE", 16.35, 18.05, 2.48, 2.58, Z_B1 + 0.92, Z_B1 + 1.94, "DUHME_Screen_OLED")
    add_beveled_sofa(int_b, "NE", 17.2, 6.2, Z_B1 + 0.022, 2.5, "-Y", "DUHME_Leather_Cognac", "DUHME_Leather_Cognac", "DUHME_Fabric_Crimson")
    add_ottoman(int_b, "NE", 17.2, 4.9, Z_B1 + 0.022, 1.0, 0.65)
    # Partition closing Rec Room at s = 18.42..18.58 (strictly clear of BOTH 19.4 & 19.6 basement windows -> 0 blocked glass!)
    int_b.add_wall_y_punched("NE", 18.42, 18.58, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.50, 9.40, Z_B1 + 0.008, Z_B1 + 2.24)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NE", 7.50, 9.40, 18.42, 18.58, Z_B1 + 0.008, Z_B1 + 2.24, axis="Y", ajar_deg=0.0, swing_dir=1.0)
    add_framed_art(grx_b, int_b, "NE", 18.34, 18.40, 4.40, 6.20, Z_B1 + 1.15, Z_B1 + 2.05, "-X", "DUHME_Tex_BellTower", "DUHME_Wood_Walnut")
    add_framed_art(grx_b, int_b, "NE", 18.34, 18.40, 10.60, 12.40, Z_B1 + 1.15, Z_B1 + 2.05, "-X", "DUHME_Tex_Aviation", "DUHME_Wood_Walnut")
    # B1 NE Fitness & Study Lounge (s = 18.58..25.52): Gym rubber mat, 2 Commercial Treadmills w/ Handrails, Open 2-Tier A-Frame Dumbbell Rack, Mirror, Study Table & Snack Counter!
    int_b.add_box("NE", 19.05, 25.10, 9.40, 13.85, Z_B1 + 0.006, Z_B1 + 0.020, "DUHME_Rubber_Gym")
    for tm_s in (20.65, 22.45):
        int_b.add_box("NE", tm_s - 0.42, tm_s + 0.42, 11.40, 13.20, Z_B1 + 0.024, Z_B1 + 0.16, "DUHME_Iron_Black")  # deck
        int_b.add_box("NE", tm_s - 0.34, tm_s + 0.34, 11.48, 13.10, Z_B1 + 0.166, Z_B1 + 0.19, "DUHME_Charcoal")    # belt
        int_b.add_box("NE", tm_s - 0.40, tm_s - 0.34, 13.02, 13.14, Z_B1 + 0.166, Z_B1 + 1.16, "DUHME_Chrome")      # left upright
        int_b.add_box("NE", tm_s + 0.34, tm_s + 0.40, 13.02, 13.14, Z_B1 + 0.166, Z_B1 + 1.16, "DUHME_Chrome")      # right upright
        # Side safety handrails extending 0.70 m back + rear support struts!
        for hr_x in (tm_s - 0.39, tm_s + 0.35):
            int_b.add_box("NE", hr_x, hr_x + 0.04, 12.32, 13.01, Z_B1 + 0.92, Z_B1 + 0.96, "DUHME_Chrome")
            int_b.add_box("NE", hr_x, hr_x + 0.04, 12.32, 12.37, Z_B1 + 0.166, Z_B1 + 0.916, "DUHME_Iron_Black")
        # Angled commercial OLED console housing + bright display & start button!
        int_b.add_box("NE", tm_s - 0.43, tm_s + 0.43, 12.86, 13.22, Z_B1 + 1.166, Z_B1 + 1.32, "DUHME_Iron_Black")
        int_b.add_box("NE", tm_s - 0.34, tm_s + 0.34, 12.82, 12.852, Z_B1 + 1.19, Z_B1 + 1.30, "DUHME_Screen_OLED")
        int_b.add_box("NE", tm_s - 0.06, tm_s + 0.06, 12.82, 12.852, Z_B1 + 1.168, Z_B1 + 1.185, "DUHME_LED_Amber")
    # OPEN 2-Tier Angled Steel A-Frame Dumbbell Rack w/ 5 Pairs of 3D Hex Dumbbells (replaces solid coffin block!) + Fitness Mirror!
    for end_y in (10.42, 12.52):
        # Twin angled A-frame legs + bottom steel foot bar
        int_b.add_box("NE", 24.16, 24.78, end_y, end_y + 0.05, Z_B1 + 0.024, Z_B1 + 0.075, "DUHME_Iron_Black")
        int_b.add_box("NE", 24.22, 24.28, end_y, end_y + 0.05, Z_B1 + 0.080, Z_B1 + 0.84, "DUHME_Iron_Black")
        int_b.add_box("NE", 24.66, 24.72, end_y, end_y + 0.05, Z_B1 + 0.080, Z_B1 + 0.84, "DUHME_Iron_Black")
    # Lower & upper open steel cradle rails (leaving clean open air underneath & between tiers!)
    for rz, rx_off in ((0.42, 0.0), (0.80, 0.03)):
        int_b.add_box("NE", 24.28 + rx_off, 24.33 + rx_off, 10.48, 12.51, Z_B1 + rz, Z_B1 + rz + 0.045, "DUHME_Iron_Black")
        int_b.add_box("NE", 24.60 - rx_off, 24.65 - rx_off, 10.48, 12.51, Z_B1 + rz, Z_B1 + rz + 0.045, "DUHME_Iron_Black")
        for db_i in range(5):
            db_y = 10.68 + db_i * 0.41
            # Chrome grip bar (along X) + twin 8-sided black rubber hex weight bells on both ends!
            r_wt = 0.068 + db_i * 0.008 if rz < 0.6 else 0.050 + db_i * 0.006
            zc_db = Z_B1 + rz + 0.048 + r_wt
            int_b.add_box("NE", 24.34, 24.59, db_y - 0.016, db_y + 0.016, zc_db - 0.016, zc_db + 0.016, "DUHME_Chrome")
            for wx0, wx1 in ((24.25, 24.33), (24.60, 24.68)):
                int_b.add_box("NE", wx0, wx1, db_y - r_wt, db_y + r_wt, zc_db - r_wt, zc_db + r_wt, "DUHME_Charcoal")
    int_b.add_box("NE", 25.42, 25.48, 10.10, 13.40, Z_B1 + 0.42, Z_B1 + 2.16, "DUHME_Mirror")
    # Snack Counter & Group Study Table w/ 4 Contoured Chairs on inner side of B1 Fitness/Study Lounge
    int_b.add_box("NE", 20.4, 24.4, 2.46, 3.12, Z_B1 + 0.008, Z_B1 + 0.90, "DUHME_Wood_Oak")
    int_b.add_box("NE", 20.4, 24.4, 2.46, 3.14, Z_B1 + 0.908, Z_B1 + 0.95, "DUHME_Granite_Top")
    int_b.add_box("NE", 24.5, 25.35, 2.46, 3.24, Z_B1 + 0.008, Z_B1 + 1.98, "DUHME_Steel_Brushed")  # stainless fridge
    int_b.add_box("NE", 21.1, 23.5, 5.10, 6.50, Z_B1 + 0.72, Z_B1 + 0.77, "DUHME_Wood_Walnut")
    for lx in (21.22, 23.32):
        for ly in (5.20, 6.32):
            int_b.add_box("NE", lx, lx + 0.07, ly, ly + 0.07, Z_B1 + 0.008, Z_B1 + 0.712, "DUHME_Wood_Walnut")
    for ch_x in (21.75, 22.85):
        add_contoured_chair(int_b, "NE", ch_x, 4.72, Z_B1, facing="+Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Black")
        add_contoured_chair(int_b, "NE", ch_x, 6.88, Z_B1, facing="-Y", frame_mat="DUHME_Wood_Walnut", seat_mat="DUHME_Leather_Black")
    # Partition at s = 25.52 enclosing B1 NE Mechanical & Utility Room (s = 25.68..28.90 -> ZERO unfinished corridor!)
    int_b.add_wall_y_punched("NE", 25.52, 25.68, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.60, 8.70, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NE", 7.60, 8.70, 25.52, 25.68, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=10.0, swing_dir=1.0)
    int_b.add_box("NE", 26.2, 28.4, 10.6, 13.6, Z_B1 + 0.008, Z_B1 + 2.10, "DUHME_Steel_Brushed")  # HVAC air handler
    int_b.add_cyl("NE", 27.2, 4.4, Z_B1 + 0.008, Z_B1 + 1.95, 0.48, 0.48, 12, "DUHME_Steel_Brushed")  # hot water boiler
    int_b.add_cyl("NE", 27.2, 5.8, Z_B1 + 0.008, Z_B1 + 1.95, 0.48, 0.48, 12, "DUHME_Steel_Brushed")
    for bs in (7.0, 14.5, 22.3, 27.2):
        add_ceiling_troffer(int_b, "NE", bs, 8.4, Z_CB1, 0.75, 0.75)
        add_fixture_light(coll, root, f"L_B1_NE_{int(bs)}", "NE", bs, 8.4, Z_CB1 - 0.14, 2.0, 2.0, 250.0)
    # Continuous Grounded Dark-Walnut Cove Baseboards along ALL B1 Perimeter Walls AND Interior Cross-Partitions (Z_B1 + 0.002 -> ZERO floor gap!)
    for bw, segs in (("NW", ((2.20, 12.78), (12.98, 21.42), (21.62, 28.60))),
                     ("NE", ((2.20, 18.40), (18.60, 25.50), (25.70, 28.60)))):
        for bs0, bs1 in segs:
            int_b.add_box(bw, bs0, bs1, T_IN + T_EXT + 0.012, T_IN + T_EXT + 0.036, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
            int_b.add_box(bw, bs0, bs1, T_OUT - T_EXT - 0.036, T_OUT - T_EXT - 0.012, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
    # Grounded baseboards along EVERY B1 interior cross-partition (broken cleanly at doorways -> fixes int_14 & int_16 left walls!)
    for bw, p_x, d0, d1 in (("NW", 12.80, 7.56, 9.24), ("NW", 21.44, 7.56, 9.24),
                            ("NE", 18.42, 7.46, 9.44), ("NE", 25.52, 7.56, 8.74)):
        for bx0, bx1 in ((p_x - 0.030, p_x - 0.008), (p_x + 0.168, p_x + 0.190)):
            int_b.add_box(bw, bx0, bx1, T_IN + T_EXT + 0.040, d0, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")
            int_b.add_box(bw, bx0, bx1, d1, T_OUT - T_EXT - 0.040, Z_B1 + 0.002, Z_B1 + 0.13, "DUHME_Wood_Walnut")

    # =========================================================================
    # 5. LEVELS F2 & F3: CANTILEVERED ORIEL BAY STUDY LOUNGES, RESIDENTIAL WINGS,
    #    COMMUNITY KITCHENETTES & 4-WALL SUBWAY-TILE COMMUNITY BATHROOMS!
    # =========================================================================
    for fl_idx, (zf, zc) in enumerate(((Z_F2, Z_CF2), (Z_F3, Z_CF3)), start=2):
        # --- 5A. CENTRAL SOUTH CANTILEVERED ORIEL BAY STUDY LOUNGE (CORE F2 & F3!) ---
        # Built-in cushioned window bench inside the sculpted 3-sided limestone oriel bay (v = -14.1..-13.4)!
        int_b.add_box("CORE", -1.04, 1.04, -14.12, -13.52, zf + 0.008, zf + 0.44, "DUHME_Wood_Tudor")
        int_b.add_box("CORE", -1.00, 1.00, -14.08, -13.56, zf + 0.448, zf + 0.54, "DUHME_Fabric_Crimson")
        # Lounge rug, grand study table, sofas, stocked walnut bookcases & framed Purdue Windsor art!
        int_b.add_box("CORE", -3.40, 3.40, -12.20, -7.20, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
        add_beveled_sofa(int_b, "CORE", -2.50, -9.60, zf + 0.022, 2.10, "+X", "DUHME_Fabric_Navy", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
        add_beveled_sofa(int_b, "CORE", 2.50, -9.60, zf + 0.022, 2.10, "-X", "DUHME_Fabric_Navy", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
        int_b.add_box("CORE", -0.95, 0.95, -10.30, -8.90, zf + 0.42, zf + 0.47, "DUHME_Wood_Walnut")
        for lx in (-0.86, 0.80):
            for ly in (-10.22, -9.04):
                int_b.add_box("CORE", lx, lx + 0.06, ly, ly + 0.06, zf + 0.022, zf + 0.412, "DUHME_Wood_Walnut")
        # Styled coffee-table layered hardcover books, sculpted turned vase w/ botanical greenery & shaded brass accent lamp!
        int_b.add_box("CORE", -0.58, -0.22, -9.85, -9.52, zf + 0.476, zf + 0.506, "DUHME_Book_0")
        int_b.add_box("CORE", -0.56, -0.24, -9.83, -9.54, zf + 0.508, zf + 0.520, "DUHME_Trim_White")
        int_b.add_box("CORE", -0.54, -0.26, -9.82, -9.56, zf + 0.524, zf + 0.552, "DUHME_Book_3")
        # Sculpted turned brass/ceramic vase (foot + bulbous belly + narrow waist + flared lip + 3 green botanical sprigs!)
        int_b.add_cyl("CORE", 0.42, -9.55, zf + 0.476, zf + 0.510, 0.058, 0.044, 14, "DUHME_Brass")
        int_b.add_ellipsoid("CORE", 0.42, -9.55, zf + 0.590, 0.082, 0.082, 0.086, "DUHME_Brass", 14, 8)
        int_b.add_cyl("CORE", 0.42, -9.55, zf + 0.665, zf + 0.745, 0.038, 0.056, 14, "DUHME_Brass")
        for vx, vy, vz, vr in ((0.37, -9.52, 0.805, 0.072), (0.47, -9.58, 0.825, 0.078), (0.42, -9.54, 0.865, 0.068)):
            int_b.add_ellipsoid("CORE", vx, vy, zf + vz, vr, vr * 0.85, vr * 0.72, "DUHME_Shrub_Sage", 10, 6)
        # Small shaded brass accent lamp on coffee table opposite end
        int_b.add_cyl("CORE", -0.60, -9.22, zf + 0.476, zf + 0.72, 0.055, 0.018, 10, "DUHME_Brass")
        int_b.add_cyl("CORE", -0.60, -9.22, zf + 0.72, zf + 0.88, 0.115, 0.075, 12, "DUHME_Lamp_Warm")
        add_framed_art(grx_b, int_b, "CORE", -2.95, -1.75, -12.96, -12.88, zf + 1.25, zf + 2.15, "+Y", "DUHME_Tex_BellTower", "DUHME_Wood_Walnut")
        add_framed_art(grx_b, int_b, "CORE", 1.75, 2.95, -12.96, -12.88, zf + 1.25, zf + 2.15, "+Y", "DUHME_Tex_Botanical", "DUHME_Wood_Walnut")
        add_stocked_bookcase(int_b, "CORE", -5.95, -5.50, -11.40, -8.20, zf, zf + 2.18, open_dir="+X")
        add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.90, -3.50, zf + 1.15, zf + 2.18, "-X", "DUHME_Tex_Art", "DUHME_Wood_Walnut")
        # Walnut baseboards along South Lounge piers
        int_b.add_box("CORE", -6.10, -1.42, -12.94, -12.91, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
        int_b.add_box("CORE", 1.42, 6.10, -12.94, -12.91, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
        add_ceiling_troffer(int_b, "CORE", 0.0, -9.80, zc, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_F{fl_idx}_OrielLounge", "CORE", 0.0, -9.80, zc - 0.16, 2.2, 2.2, 300.0)
        add_ceiling_troffer(int_b, "CORE", 0.20, -3.00, zc, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F{fl_idx}_CoreHall", "CORE", 0.20, -3.00, zc - 0.16, 1.8, 1.8, 220.0)
        add_exit_sign(grx_b, int_b, "CORE", 0.20, -1.60, zc, axis="X")

        # --- 5B. DOUBLE-LOADED NW & NE RESIDENTIAL WINGS (s = 2.2 .. 29.05) ---
        for wi, wframe in enumerate(("NW", "NE")):
            # Corridor walls (t = 7.50..7.66 & 9.44..9.60) w/ varied realistic door angles & engraved bronze numbered room plaques!
            door_s = [4.0, 8.2, 12.6, 17.6, 21.8, 26.0]
            in_dops = [(ds, ds + 1.00, zf + 0.008, zf + 2.24) for ds in door_s]
            out_dops = [(ds, ds + 1.00, zf + 0.008, zf + 2.24) for ds in door_s]
            int_b.add_wall_x_punched(wframe, 2.20, 29.04, 7.50, 7.66, zf + 0.008, zc - 0.008, in_dops, "DUHME_Wall_Cream")
            int_b.add_wall_x_punched(wframe, 2.20, 29.04, 9.44, 9.60, zf + 0.008, zc - 0.008, out_dops, "DUHME_Wall_Cream")
            fl_pbase = 4 if fl_idx == 2 else 8
            in_ajs = (0.0, 0.0, 12.0, 0.0, 8.0, 0.0)
            out_ajs = (10.0, 0.0, 0.0, 14.0, 0.0, 6.0)
            for di, (c0, c1, za, zb) in enumerate(in_dops):
                add_cased_door(int_b, wframe, c0, c1, 7.50, 7.66, za, zb, axis="X", ajar_deg=in_ajs[di], swing_dir=-1.0,
                               plaque_dir=1.0, grx=grx_b, plaque_idx=fl_pbase + (di % 4))
            for di, (c0, c1, za, zb) in enumerate(out_dops):
                add_cased_door(int_b, wframe, c0, c1, 9.44, 9.60, za, zb, axis="X", ajar_deg=out_ajs[di], swing_dir=1.0,
                               plaque_dir=-1.0, grx=grx_b, plaque_idx=fl_pbase + ((di + 2) % 4))
            # Corridor carpet runner & baseboards (broken cleanly at every door!)
            int_b.add_box(wframe, 2.30, 29.00, 7.72, 9.38, zf + 0.006, zf + 0.018, "DUHME_Floor_Corridor")
            prev_s = 2.22
            for ds in door_s:
                int_b.add_box(wframe, prev_s, ds - 0.02, 7.67, 7.70, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, prev_s, ds - 0.02, 9.40, 9.43, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
                prev_s = ds + 1.02
            int_b.add_box(wframe, prev_s, 29.02, 7.67, 7.70, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
            int_b.add_box(wframe, prev_s, 29.02, 9.40, 9.43, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
            # Subdivide wings cleanly on solid brick piers BETWEEN all inner & outer windows (0 Trim-Wall SAT, 0 blocked glass!)
            seps = [5.6, 9.2, 12.8, 17.0, 21.5, 25.6]
            for sp in seps:
                int_b.add_box(wframe, sp - 0.08, sp + 0.08, T_IN + T_EXT + 0.014, 7.48, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_box(wframe, sp - 0.08, sp + 0.08, 9.62, T_OUT - T_EXT - 0.014, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            # Inner Bay 0: COMPLETE 4-Wall Community Kitchenette on solid West wall (s=2.36..3.12, facing +X, 100% clear of door & window!)
            int_b.add_box(wframe, 2.20, 2.36, T_IN + T_EXT + 0.014, 7.48, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box(wframe, 2.38, 5.50, 2.42, 7.46, zf + 0.006, zf + 0.018, "DUHME_Tile_BathFloor")
            # Properly oriented Stainless French-Door Refrigerator at t = 6.32..7.22 (facing +X into room!)
            int_b.add_box(wframe, 2.38, 3.00, 6.32, 7.22, zf + 0.022, zf + 2.02, "DUHME_Steel_Brushed")
            int_b.add_box(wframe, 3.012, 3.09, 6.33, 6.76, zf + 0.66, zf + 2.00, "DUHME_Steel_Brushed")  # left French door
            int_b.add_box(wframe, 3.012, 3.09, 6.78, 7.21, zf + 0.66, zf + 2.00, "DUHME_Steel_Brushed")  # right French door
            int_b.add_box(wframe, 3.012, 3.09, 6.33, 7.21, zf + 0.04, zf + 0.63, "DUHME_Steel_Brushed")  # bottom freezer drawer
            int_b.add_box(wframe, 3.102, 3.128, 6.71, 6.74, zf + 1.02, zf + 1.66, "DUHME_Chrome")         # handles
            int_b.add_box(wframe, 3.102, 3.128, 6.80, 6.83, zf + 1.02, zf + 1.66, "DUHME_Chrome")
            int_b.add_box(wframe, 3.102, 3.128, 6.52, 7.02, zf + 0.54, zf + 0.57, "DUHME_Chrome")
            # Lower Shaker Oak Cabinets + Chrome Bar Pulls (t = 3.10..6.26; stops below sink bowl at t=4.18..4.92!)
            int_b.add_box(wframe, 2.38, 3.02, 3.10, 4.17, zf + 0.022, zf + 0.87, "DUHME_Wood_Oak")
            int_b.add_box(wframe, 2.38, 3.02, 4.18, 4.92, zf + 0.022, zf + 0.68, "DUHME_Wood_Oak")
            int_b.add_box(wframe, 2.38, 3.02, 4.93, 6.26, zf + 0.022, zf + 0.87, "DUHME_Wood_Oak")
            for c_i, (ct0, ct1) in enumerate(((3.14, 3.62), (3.66, 4.14), (4.22, 4.88), (4.97, 5.58), (5.62, 6.22))):
                int_b.add_box(wframe, 3.030, 3.048, ct0, ct1, zf + 0.08, zf + 0.64, "DUHME_Wood_Walnut")
                py_p = ct1 - 0.06 if (c_i % 2 == 0) else ct0 + 0.06
                int_b.add_box(wframe, 3.056, 3.072, py_p - 0.012, py_p + 0.012, zf + 0.42, zf + 0.58, "DUHME_Chrome")
            # Granite Countertop punched at t = 4.18..4.92 for TRUE 3D HOLLOW RECESSED STAINLESS SINK & Curved Gooseneck Faucet!
            int_b.add_box(wframe, 2.38, 3.08, 3.10, 4.17, zf + 0.88, zf + 0.93, "DUHME_Granite_Top")
            int_b.add_box(wframe, 2.38, 3.08, 4.93, 6.26, zf + 0.88, zf + 0.93, "DUHME_Granite_Top")
            int_b.add_box(wframe, 2.38, 2.50, 4.18, 4.92, zf + 0.88, zf + 0.93, "DUHME_Granite_Top")
            int_b.add_box(wframe, 2.96, 3.08, 4.18, 4.92, zf + 0.88, zf + 0.93, "DUHME_Granite_Top")
            # True 3D hollow stainless sink basin + drain + gooseneck faucet
            int_b.add_box(wframe, 2.51, 2.95, 4.20, 4.90, zf + 0.70, zf + 0.73, "DUHME_Steel_Brushed")
            int_b.add_box(wframe, 2.51, 2.54, 4.20, 4.90, zf + 0.734, zf + 0.935, "DUHME_Steel_Brushed")
            int_b.add_box(wframe, 2.92, 2.95, 4.20, 4.90, zf + 0.734, zf + 0.935, "DUHME_Steel_Brushed")
            int_b.add_box(wframe, 2.545, 2.915, 4.20, 4.23, zf + 0.734, zf + 0.935, "DUHME_Steel_Brushed")
            int_b.add_box(wframe, 2.545, 2.915, 4.87, 4.90, zf + 0.734, zf + 0.935, "DUHME_Steel_Brushed")
            int_b.add_cyl(wframe, 2.73, 4.55, zf + 0.732, zf + 0.742, 0.036, 0.036, 10, "DUHME_Chrome")
            int_b.add_cyl(wframe, 2.44, 4.55, zf + 0.936, zf + 1.18, 0.016, 0.014, 8, "DUHME_Chrome")
            int_b.add_box(wframe, 2.44, 2.66, 4.536, 4.564, zf + 1.16, zf + 1.19, "DUHME_Chrome")
            int_b.add_cyl(wframe, 2.65, 4.55, zf + 1.08, zf + 1.16, 0.012, 0.014, 8, "DUHME_Chrome")
            # Subway-Tile Backsplash + Upper Shaker Cabinets w/ Paneled Walnut Doors & Chrome Pulls + Built-in Stainless Microwave Oven!
            int_b.add_box(wframe, 2.374, 2.40, 3.10, 6.26, zf + 0.938, zf + 1.50, "DUHME_Tile_Subway")
            int_b.add_box(wframe, 2.38, 2.78, 3.10, 4.90, zf + 1.51, zf + 2.22, "DUHME_Wood_Oak")
            int_b.add_box(wframe, 2.38, 2.78, 5.66, 6.26, zf + 1.51, zf + 2.22, "DUHME_Wood_Oak")
            for ui, (ut0, ut1) in enumerate(((3.14, 3.68), (3.72, 4.26), (4.30, 4.86), (5.70, 6.22))):
                int_b.add_box(wframe, 2.788, 2.806, ut0, ut1, zf + 1.55, zf + 2.18, "DUHME_Wood_Walnut")
                py_u = ut1 - 0.06 if (ui % 2 == 0) else ut0 + 0.06
                int_b.add_box(wframe, 2.814, 2.830, py_u - 0.012, py_u + 0.012, zf + 1.60, zf + 1.76, "DUHME_Chrome")
            int_b.add_box(wframe, 2.38, 2.82, 4.94, 5.62, zf + 1.51, zf + 1.94, "DUHME_Steel_Brushed")  # stainless microwave
            int_b.add_box(wframe, 2.830, 2.848, 4.98, 5.44, zf + 1.56, zf + 1.88, "DUHME_Screen_OLED")
            int_b.add_box(wframe, 2.830, 2.848, 5.48, 5.58, zf + 1.58, zf + 1.86, "DUHME_Iron_Black")
            int_b.add_box(wframe, 2.856, 2.874, 5.42, 5.45, zf + 1.62, zf + 1.82, "DUHME_Chrome")
            # Silky 48-segment Round Walnut Dining Table w/ 3 Sculpted Twin-Slat Dining Chairs + Botanical Wall Art!
            tx_k, ty_k = 4.35, 4.65
            int_b.add_cyl(wframe, tx_k, ty_k, zf + 0.062, zf + 0.74, 0.055, 0.055, 14, "DUHME_Iron_Black")
            int_b.add_cyl(wframe, tx_k, ty_k, zf + 0.022, zf + 0.055, 0.28, 0.24, 24, "DUHME_Iron_Black")
            int_b.add_cyl(wframe, tx_k, ty_k, zf + 0.746, zf + 0.79, 0.54, 0.54, 48, "DUHME_Wood_Walnut")
            for ch_a in (30.0, 150.0, 270.0):
                ar = math.radians(ch_a)
                ca_k, sa_k = math.cos(ar), math.sin(ar)
                cx_k, cy_k = tx_k + 0.72 * ca_k, ty_k + 0.72 * sa_k
                int_b.add_cyl(wframe, cx_k, cy_k, zf + 0.022, zf + 0.45, 0.024, 0.024, 10, "DUHME_Chrome")
                int_b.add_cyl(wframe, cx_k, cy_k, zf + 0.455, zf + 0.498, 0.20, 0.20, 20, "DUHME_Leather_Black")
                # Twin chrome stiles + dual contoured horizontal walnut slats (zero single-plank slab!)
                bx_k, by_k = cx_k + 0.175 * ca_k, cy_k + 0.175 * sa_k
                tx_v, ty_v = -sa_k * 0.16, ca_k * 0.16
                nx_v, ny_v = ca_k * 0.015, sa_k * 0.015
                for st_s in (-0.85, 0.85):
                    int_b.add_cyl(wframe, bx_k + st_s * tx_v, by_k + st_s * ty_v, zf + 0.495, zf + 0.87, 0.012, 0.012, 8, "DUHME_Chrome")
                for sz0, sz1 in ((0.61, 0.69), (0.76, 0.85)):
                    pts_cb = [
                        (bx_k - tx_v - nx_v, by_k - ty_v - ny_v), (bx_k + tx_v - nx_v, by_k + ty_v - ny_v),
                        (bx_k + tx_v + nx_v, by_k + ty_v + ny_v), (bx_k - tx_v + nx_v, by_k - ty_v + ny_v),
                    ]
                    int_b.add_prism(wframe, pts_cb, zf + sz0, zf + sz1, "DUHME_Wood_Walnut")
            add_framed_art(grx_b, int_b, wframe, 5.44, 5.50, 4.00, 5.20, zf + 1.25, zf + 2.10, "-X", "DUHME_Tex_Botanical", "DUHME_Wood_Walnut")
            int_b.add_box(wframe, 5.48, 5.51, 2.44, 7.44, zf + 0.022, zf + 0.14, "DUHME_Wood_Walnut")
            add_ceiling_troffer(int_b, wframe, 3.65, 4.95, zc, 0.65, 0.65)
            add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_Kit", wframe, 3.65, 4.95, zc - 0.14, 1.4, 1.4, 180.0)
            # Inner Bay 4: 4-Wall Subway-Tile Community Bathroom (s = 17.1..21.4, window at 19.4 sits cleanly in center clear of stalls!)
            add_community_bath(int_b, gls_b, coll, root, wframe, 17.12, 21.38, 2.44, 7.44, zf, zc, f"F{fl_idx}_{wframe}")
            # Furnish all 11 Residential Suites on this wing w/ beds, desks, paneled wardrobes, rugs, baseboards & framed art!
            bays_in = [(5.7, 9.1), (9.3, 12.7), (12.9, 16.9), (21.6, 25.5), (25.7, 29.0)]
            bays_out = [(2.3, 5.5), (5.7, 9.1), (9.3, 12.7), (12.9, 16.9), (17.1, 21.4), (21.6, 25.5), (25.7, 29.0)]
            for bi, (s0, s1) in enumerate(bays_in):
                q = quilts[(bi + fl_idx + wi) % 4]
                art_m = suite_arts[(bi + fl_idx + wi) % 4]
                add_twin_bed(int_b, wframe, s0 + 0.22, 3.30, zf, "X", q)
                add_study_desk(int_b, wframe, s1 - 0.85, 5.75, zf, "X", -1.0)
                add_wardrobe(int_b, wframe, s0 + 0.22, s0 + 0.82, 6.20, 7.30, zf, zf + 2.02, open_dir="+X")
                int_b.add_box(wframe, s0 + 0.80, s1 - 0.80, 4.35, 5.45, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
                add_framed_art(grx_b, int_b, wframe, s1 - 0.14, s1 - 0.08, 4.40, 5.40, zf + 1.25, zf + 2.02, "-X", art_m, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, s0 + 0.02, s1 - 0.02, 2.42, 2.445, zf + 0.008, zf + 0.12, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, s1 - 0.115, s1 - 0.09, 2.46, 7.42, zf + 0.008, zf + 0.12, "DUHME_Wood_Walnut")
                add_ceiling_troffer(int_b, wframe, 0.5 * (s0 + s1), 4.95, zc, 0.58, 0.58)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_I{bi}", wframe, 0.5 * (s0 + s1), 4.95, zc - 0.14, 1.4, 1.4, 160.0)
            for bi, (s0, s1) in enumerate(bays_out):
                q = quilts[(bi + fl_idx + wi + 2) % 4]
                art_m = suite_arts[(bi + fl_idx + wi + 1) % 4]
                add_twin_bed(int_b, wframe, s0 + 0.22, 12.60, zf, "X", q)
                add_study_desk(int_b, wframe, s1 - 0.85, 10.65, zf, "X", 1.0)
                add_wardrobe(int_b, wframe, s0 + 0.22, s0 + 0.82, 9.75, 10.85, zf, zf + 2.02, open_dir="+X")
                int_b.add_box(wframe, s0 + 0.80, s1 - 0.80, 11.40, 12.50, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
                add_framed_art(grx_b, int_b, wframe, s1 - 0.14, s1 - 0.08, 11.50, 12.50, zf + 1.25, zf + 2.02, "-X", art_m, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, s0 + 0.02, s1 - 0.02, 14.655, 14.68, zf + 0.008, zf + 0.12, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, s1 - 0.115, s1 - 0.09, 9.66, 14.64, zf + 0.008, zf + 0.12, "DUHME_Wood_Walnut")
                add_ceiling_troffer(int_b, wframe, 0.5 * (s0 + s1), 12.10, zc, 0.58, 0.58)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_O{bi}", wframe, 0.5 * (s0 + s1), 12.10, zc - 0.14, 1.4, 1.4, 160.0)
            # Corridor troffers + native lights + glowing EXIT signs at both ends
            for lc in (5.0, 11.5, 18.0, 24.5, 28.0):
                add_ceiling_troffer(int_b, wframe, lc, 8.55, zc, 0.65, 0.65)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_C{int(lc)}", wframe, lc, 8.55, zc - 0.14, 1.4, 1.4, 150.0)
            add_exit_sign(grx_b, int_b, wframe, 3.2, 8.55, zc, axis="Y")
            add_exit_sign(grx_b, int_b, wframe, 28.2, 8.55, zc, axis="Y")
            # Partitioned & furnished F2/F3 Wing-End Corner Study Lounge (s = 29.06..32.96 -> ZERO empty end pavilions!)
            furnish_wing_end_lounge(int_b, grx_b, coll, root, wframe, zf, zc, f"F{fl_idx}_{wframe}_End",
                                    art_mat=suite_arts[(fl_idx + wi) % 4])

    # =========================================================================
    # 6. LEVEL F4 (4TH STORY TUDOR ATTIC): SOUTH GABLE QUIET STUDY LOUNGE,
    #    FURNISHED ELEVATOR LOBBY & PARTITIONED DOUBLE-LOADED DORMER STUDY WINGS!
    # =========================================================================
    # Exposed dark-oak Tudor collar beams across F4 South Gable Study Lounge (strictly inside knee walls u = ±3.64!)
    for bv in (-11.4, -7.8):
        int_b.add_box("CORE", -3.62, 3.62, bv - 0.12, bv + 0.12, Z_CF4 - 0.22, Z_CF4 - 0.012, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -3.10, 3.10, -12.00, -7.20, Z_F4 + 0.006, Z_F4 + 0.018, "DUHME_Tex_CarpetAmber")
    add_beveled_sofa(int_b, "CORE", -2.25, -9.80, Z_F4 + 0.022, 2.20, "+X", "DUHME_Fabric_Crimson", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    add_beveled_sofa(int_b, "CORE", 2.25, -9.80, Z_F4 + 0.022, 2.20, "-X", "DUHME_Fabric_Crimson", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    int_b.add_box("CORE", -0.88, 0.88, -10.50, -9.10, Z_F4 + 0.42, Z_F4 + 0.47, "DUHME_Wood_Walnut")
    for lx in (-0.80, 0.74):
        for ly in (-10.42, -9.24):
            int_b.add_box("CORE", lx, lx + 0.06, ly, ly + 0.06, Z_F4 + 0.022, Z_F4 + 0.412, "DUHME_Wood_Walnut")
    add_stocked_bookcase(int_b, "CORE", -3.60, -3.16, -12.20, -10.00, Z_F4, Z_F4 + 1.98, open_dir="+X")
    add_stocked_bookcase(int_b, "CORE", 3.16, 3.60, -12.20, -10.00, Z_F4, Z_F4 + 1.98, open_dir="-X")
    # Furnished F4 Attic Elevator Lobby (console table, brass lamp, stacked books, framed Aviation & BellTower prints, walnut baseboards!)
    int_b.add_box("CORE", -0.85, 0.85, -3.66, -3.22, Z_F4 + 0.74, Z_F4 + 0.79, "DUHME_Wood_Walnut")
    for lx in (-0.78, 0.72):
        for ly in (-3.62, -3.30):
            int_b.add_box("CORE", lx, lx + 0.06, ly, ly + 0.06, Z_F4 + 0.008, Z_F4 + 0.732, "DUHME_Wood_Walnut")
    int_b.add_cyl("CORE", -0.52, -3.44, Z_F4 + 0.798, Z_F4 + 1.08, 0.07, 0.024, 10, "DUHME_Brass")
    int_b.add_cyl("CORE", -0.52, -3.44, Z_F4 + 1.08, Z_F4 + 1.26, 0.14, 0.09, 12, "DUHME_Lamp_Warm")
    int_b.add_box("CORE", 0.15, 0.52, -3.55, -3.32, Z_F4 + 0.798, Z_F4 + 0.835, "DUHME_Book_1")
    int_b.add_box("CORE", 0.18, 0.48, -3.53, -3.35, Z_F4 + 0.842, Z_F4 + 0.872, "DUHME_Book_0")
    add_framed_art(grx_b, int_b, "CORE", -0.78, 0.78, -3.28, -3.21, Z_F4 + 1.15, Z_F4 + 2.02, "-Y", "DUHME_Tex_Aviation", "DUHME_Wood_Walnut")
    add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.90, -3.50, Z_F4 + 1.05, Z_F4 + 2.00, "-X", "DUHME_Tex_BellTower", "DUHME_Wood_Walnut")
    int_b.add_box("CORE", -1.96, 2.36, -3.22, -3.20, Z_F4 + 0.008, Z_F4 + 0.13, "DUHME_Wood_Walnut")
    add_ceiling_troffer(int_b, "CORE", 0.0, -9.60, Z_CF4, 0.78, 0.78)
    add_fixture_light(coll, root, "L_F4_AtticLounge", "CORE", 0.0, -9.60, Z_CF4 - 0.16, 2.2, 2.2, 300.0)
    add_ceiling_troffer(int_b, "CORE", 0.20, -4.40, Z_CF4, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F4_Lobby_N", "CORE", 0.20, -4.40, Z_CF4 - 0.16, 1.8, 1.8, 240.0)
    # PARTITIONED Double-Loaded F4 NW & NE Attic Wings: Central Corridor (t=7.72..9.36) + 8 Enclosed Private Dormer Study Studios per Wing!
    f4_door_s = [4.6, 11.0, 17.6, 24.2]
    f4_seps = [8.4, 15.0, 21.6]
    f4_bays = [(2.24, 8.30), (8.50, 14.90), (15.10, 21.50), (21.70, 28.56)]
    for wi, wframe in enumerate(("NW", "NE")):
        f4_in_ops = [(ds, ds + 0.96, Z_F4 + 0.008, Z_F4 + 2.04) for ds in f4_door_s]
        f4_out_ops = [(ds, ds + 0.96, Z_F4 + 0.008, Z_F4 + 2.04) for ds in f4_door_s]
        int_b.add_wall_x_punched(wframe, 2.14, S_END_STEP - 0.45, 7.56, 7.72, Z_F4 + 0.008, Z_CF4 - 0.008, f4_in_ops, "DUHME_Wall_Cream")
        int_b.add_wall_x_punched(wframe, 2.14, S_END_STEP - 0.45, 9.36, 9.52, Z_F4 + 0.008, Z_CF4 - 0.008, f4_out_ops, "DUHME_Wall_Cream")
        f4_in_aj = (0.0, 12.0, 0.0, 8.0)
        f4_out_aj = (10.0, 0.0, 12.0, 0.0)
        for di, (c0, c1, za, zb) in enumerate(f4_in_ops):
            add_cased_door(int_b, wframe, c0, c1, 7.56, 7.72, za, zb, axis="X", ajar_deg=f4_in_aj[di], swing_dir=-1.0,
                           plaque_dir=1.0, grx=grx_b, plaque_idx=12 + (di % 4))
        for di, (c0, c1, za, zb) in enumerate(f4_out_ops):
            add_cased_door(int_b, wframe, c0, c1, 9.36, 9.52, za, zb, axis="X", ajar_deg=f4_out_aj[di], swing_dir=1.0,
                           plaque_dir=-1.0, grx=grx_b, plaque_idx=12 + ((di + 2) % 4))
        # Attic corridor carpet runner, walnut baseboards, troffers, EXIT signs & framed end-wall art!
        int_b.add_box(wframe, 2.24, S_END_STEP - 0.50, 7.78, 9.30, Z_F4 + 0.006, Z_F4 + 0.018, "DUHME_Floor_Corridor")
        prev_s = 2.16
        for ds in f4_door_s:
            int_b.add_box(wframe, prev_s, ds - 0.02, 7.73, 7.755, Z_F4 + 0.008, Z_F4 + 0.13, "DUHME_Wood_Walnut")
            int_b.add_box(wframe, prev_s, ds - 0.02, 9.325, 9.35, Z_F4 + 0.008, Z_F4 + 0.13, "DUHME_Wood_Walnut")
            prev_s = ds + 0.98
        int_b.add_box(wframe, prev_s, S_END_STEP - 0.46, 7.73, 7.755, Z_F4 + 0.008, Z_F4 + 0.13, "DUHME_Wood_Walnut")
        int_b.add_box(wframe, prev_s, S_END_STEP - 0.46, 9.325, 9.35, Z_F4 + 0.008, Z_F4 + 0.13, "DUHME_Wood_Walnut")
        add_framed_art(grx_b, int_b, wframe, S_END_STEP - 0.52, S_END_STEP - 0.46, 8.05, 9.05, Z_F4 + 1.05, Z_F4 + 1.92, "-X",
                       "DUHME_Tex_Art" if wi == 0 else "DUHME_Tex_Botanical", "DUHME_Wood_Walnut")
        for lc in (5.2, 11.6, 18.2, 24.8):
            add_ceiling_troffer(int_b, wframe, lc, 8.54, Z_CF4, 0.62, 0.62)
            add_fixture_light(coll, root, f"L_F4_{wframe}_C{int(lc)}", wframe, lc, 8.54, Z_CF4 - 0.14, 1.4, 1.4, 150.0)
        add_exit_sign(grx_b, int_b, wframe, 3.2, 8.54, Z_CF4, axis="Y")
        add_exit_sign(grx_b, int_b, wframe, 27.6, 8.54, Z_CF4, axis="Y")
        # Cross-walls enclosing Bay-0 West end (s = 2.12..2.22 -> cleanly seals F4 suites from elevator lobby!) + subdividing 4 inner & 4 outer enclosed dormer study studios per wing
        int_b.add_box(wframe, 2.12, 2.22, 5.21, 7.54, Z_F4 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
        int_b.add_box(wframe, 2.12, 2.22, 9.54, 11.87, Z_F4 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
        for sp in f4_seps:
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, 5.21, 7.54, Z_F4 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, 9.54, 11.87, Z_F4 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
        for bi, (bs0, bs1) in enumerate(f4_bays):
            bm = 0.5 * (bs0 + bs1)
            q_in = quilts[(bi + wi) % 4]
            q_out = quilts[(bi + wi + 2) % 4]
            # Helper to build authentic sloped Tudor attic ceiling eave soffits, oak collar beams & sunlit dormer window alcove!
            def _add_attic_dormer_eave(y_knee: float, in_sgn: float):
                # Sloped drywall eave soffit along knee wall (broken cleanly around dormer window at bm ± 0.64!)
                y_top = y_knee + in_sgn * 0.66
                yk_in = y_knee + in_sgn * 0.012
                z_eave = Z_F4 + 1.78
                z_ceil = Z_CF4 - 0.012
                for seg_a, seg_b in ((bs0 + 0.04, bm - 0.66), (bm + 0.66, bs1 - 0.04)):
                    p0 = [frame_to_world(wframe, seg_a, yk_in, z_eave), frame_to_world(wframe, seg_a, yk_in, z_ceil),
                          frame_to_world(wframe, seg_a, y_top, z_ceil)]
                    p1 = [frame_to_world(wframe, seg_b, yk_in, z_eave), frame_to_world(wframe, seg_b, yk_in, z_ceil),
                          frame_to_world(wframe, seg_b, y_top, z_ceil)]
                    flip_e = (wframe == "NE") ^ (in_sgn < 0)
                    # Sloped visible ceiling soffit face (p0[0] -> p1[0] -> p1[2] -> p0[2]) + vertical end cheeks closing cleanly!
                    for qf in ((p0[0], p1[0], p1[2], p0[2]), (p0[2], p1[2], p1[1], p0[1]), (p0[1], p1[1], p1[0], p0[0])):
                        if flip_e:
                            int_b.add_quad_w(qf[0], qf[3], qf[2], qf[1], "DUHME_Wall_Cream")
                        else:
                            int_b.add_quad_w(qf[0], qf[1], qf[2], qf[3], "DUHME_Wall_Cream")
                    # Triangular end cheeks framing the dormer alcove!
                    for tri in ((p0[0], p0[2], p0[1]), (p1[0], p1[1], p1[2])):
                        if flip_e:
                            int_b.add_poly_w([tri[0], tri[2], tri[1]], "DUHME_Wall_Cream")
                        else:
                            int_b.add_poly_w([tri[0], tri[1], tri[2]], "DUHME_Wall_Cream")
                # Exposed dark-oak Tudor collar beams across the attic studio ceiling!
                yb0, yb1 = (y_top + 0.01, 7.53) if in_sgn > 0 else (9.55, y_top - 0.01)
                for cbs in (bs0 + 1.35, bs1 - 1.35):
                    int_b.add_box(wframe, cbs - 0.07, cbs + 0.07, yb0, yb1, Z_CF4 - 0.16, Z_CF4 - 0.012, "DUHME_Wood_Tudor")
                # White-cased gabled sunlit 2-light leaded dormer window alcove centered at bm!
                dw0, dw1 = bm - 0.56, bm + 0.56
                dz0, dz1 = Z_F4 + 0.96, Z_CF4 - 0.24
                yc0, yc1 = (y_knee + 0.014, y_knee + 0.074) if in_sgn > 0 else (y_knee - 0.074, y_knee - 0.014)
                yg0, yg1 = (y_knee + 0.014, y_knee + 0.032) if in_sgn > 0 else (y_knee - 0.032, y_knee - 0.014)
                ym0, ym1 = (y_knee + 0.038, y_knee + 0.068) if in_sgn > 0 else (y_knee - 0.068, y_knee - 0.038)
                ys0, ys1 = (y_knee + 0.014, y_knee + 0.140) if in_sgn > 0 else (y_knee - 0.140, y_knee - 0.014)
                # Outer white dormer trim casing + warm oak sill ledge
                int_b.add_box(wframe, dw0 - 0.07, dw0, yc0, yc1, dz0, dz1, "DUHME_Trim_White")
                int_b.add_box(wframe, dw1, dw1 + 0.07, yc0, yc1, dz0, dz1, "DUHME_Trim_White")
                int_b.add_box(wframe, dw0 - 0.07, dw1 + 0.07, yc0, yc1, dz1 + 0.008, dz1 + 0.08, "DUHME_Trim_White")
                int_b.add_box(wframe, dw0 - 0.10, dw1 + 0.10, ys0, ys1, dz0 - 0.055, dz0 - 0.008, "DUHME_Wood_Oak")
                # Soft sunlit sky-tinted daylight backing + crisp dark-bronze leaded casement mullions!
                int_b.add_box(wframe, dw0 + 0.01, dw1 - 0.01, yg0, yg1, dz0 + 0.01, dz1 - 0.01, "DUHME_Dormer_Daylight")
                int_b.add_box(wframe, bm - 0.024, bm + 0.024, ym0, ym1, dz0 + 0.01, dz1 - 0.01, "DUHME_Bronze_Dark")
                for mz in (dz0 + 0.34, dz0 + 0.68, dz0 + 1.00):
                    if mz < dz1 - 0.08:
                        int_b.add_box(wframe, dw0 + 0.01, bm - 0.028, ym0, ym1, mz - 0.012, mz + 0.012, "DUHME_Bronze_Dark")
                        int_b.add_box(wframe, bm + 0.028, dw1 - 0.01, ym0, ym1, mz - 0.012, mz + 0.012, "DUHME_Bronze_Dark")

            _add_attic_dormer_eave(5.20, +1.0)
            _add_attic_dormer_eave(11.88, -1.0)
            # Inner attic studio (t = 5.20..7.55)
            add_twin_bed(int_b, wframe, bs0 + 0.30, 5.32, Z_F4, "X", q_in)
            add_study_desk(int_b, wframe, bs1 - 0.95, 5.65, Z_F4, "X", 1.0)
            add_wardrobe(int_b, wframe, bs0 + 0.30, bs0 + 0.86, 6.65, 7.45, Z_F4, Z_F4 + 1.92, open_dir="+X")
            int_b.add_box(wframe, bm - 0.70, bm + 0.70, 6.45, 7.35, Z_F4 + 0.006, Z_F4 + 0.018, "DUHME_Rug_Rose")
            add_framed_art(grx_b, int_b, wframe, bs1 - 0.14, bs1 - 0.08, 6.15, 7.05, Z_F4 + 1.08, Z_F4 + 1.84, "-X", suite_arts[(bi + wi) % 4], "DUHME_Wood_Walnut")
            int_b.add_box(wframe, bs0 + 0.04, bs1 - 0.04, 5.205, 5.23, Z_F4 + 0.008, Z_F4 + 0.12, "DUHME_Wood_Walnut")
            add_ceiling_troffer(int_b, wframe, bm, 6.65, Z_CF4, 0.55, 0.55)
            add_fixture_light(coll, root, f"L_F4_{wframe}_I{bi}", wframe, bm, 6.65, Z_CF4 - 0.14, 1.4, 1.2, 145.0)
            # Outer attic studio (t = 9.53..11.88)
            add_twin_bed(int_b, wframe, bs0 + 0.30, 10.72, Z_F4, "X", q_out)
            add_study_desk(int_b, wframe, bs1 - 0.95, 11.42, Z_F4, "X", -1.0)
            add_wardrobe(int_b, wframe, bs0 + 0.30, bs0 + 0.86, 9.62, 10.42, Z_F4, Z_F4 + 1.92, open_dir="+X")
            int_b.add_box(wframe, bm - 0.70, bm + 0.70, 9.72, 10.62, Z_F4 + 0.006, Z_F4 + 0.018, "DUHME_Rug_Rose")
            add_framed_art(grx_b, int_b, wframe, bs1 - 0.14, bs1 - 0.08, 10.05, 10.95, Z_F4 + 1.08, Z_F4 + 1.84, "-X", suite_arts[(bi + wi + 2) % 4], "DUHME_Wood_Walnut")
            int_b.add_box(wframe, bs0 + 0.04, bs1 - 0.04, 11.85, 11.875, Z_F4 + 0.008, Z_F4 + 0.12, "DUHME_Wood_Walnut")
            add_ceiling_troffer(int_b, wframe, bm, 10.45, Z_CF4, 0.55, 0.55)
            add_fixture_light(coll, root, f"L_F4_{wframe}_O{bi}", wframe, bm, 10.45, Z_CF4 - 0.14, 1.4, 1.2, 145.0)


# ---------------------------------------------------------------------------
# Main Build & Clean Export
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()
    ext_b = UVBuilder("DUHME_Exterior_Shell", mats)
    int_b = UVBuilder("DUHME_Interior_Walkable", mats)
    gls_b = UVBuilder("DUHME_Glazing", mats)
    grx_b = UVBuilder("DUHME_Signage_Art", mats)

    build_exterior(ext_b, int_b, gls_b, grx_b)
    build_interior(int_b, gls_b, grx_b, coll, root)

    ext_b.to_object(coll, root)
    int_b.to_object(coll, root)
    gls_b.to_object(coll, root)
    grx_b.to_object(coll, root)

    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND), compress=True)

    sha = hashlib.sha256(open(os.path.abspath(OUT_BLEND), "rb").read()).hexdigest()
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    lights = [o for o in coll.all_objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    mn = [round(min(p[i] for p in pts), 4) for i in range(3)]
    mx = [round(max(p[i] for p in pts), 4) for i in range(3)]
    print(json.dumps({
        "building_id": BUILDING_ID,
        "scene": scene.name,
        "collection": coll.name,
        "root": root.name,
        "objects": len(coll.all_objects),
        "meshes": len(meshes),
        "lights": len(lights),
        "verts": verts,
        "faces": faces,
        "bounds_world_min": mn,
        "bounds_world_max": mx,
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "sha256": sha,
    }, indent=2))


if __name__ == "__main__":
    main()
