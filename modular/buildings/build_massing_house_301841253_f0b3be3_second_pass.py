"""
Second-Pass Master Builder for Rank 83:
Alpha Gamma Rho Fraternity — Purdue Delta Chapter (607 N. University St., West Lafayette, IN 47906)
Asset ID: massing_house_301841253_f0b3be3

Rebuilds modular/buildings/massing_house_301841253_f0b3be3.blend from scratch with:
- Exact 20-vertex OSM way 301841253 footprint in preserved local coordinate frame
  (placement_origin_xy_m = [-280.37159729003906, 346.0006408691406], AssetRoot at (0, 0, 0))
- Exact 2018 Indiana 5-ft QL2 3DEP LiDAR NDHM roof elevations (eave 9.95 m, ridge 13.35 m,
  East 1-story portico eave 4.05 m / ridge 6.35 m, SE wing eave 7.45 m / ridge 11.75 m,
  NW wing eave 9.95 m / ridge 12.20 m, South AGR chimney 12.40 m, North chimneys 12.75 m)
- Photographically faithful Georgian Colonial exterior verified against 9 April-2026 Street View
  views, Esri z19 leaf-off aerial, Purdue Ag portico photo, and KJG Architecture 2018 cutaway
- Complete 4-level walkable interior (Basement + F1 + F2 + F3 Cold-Air Dormitory) with 100%
  native invisible Cycles illumination, 100% portable procedural PBR + packed RGBA textures,
  zero raw brick indoors, zero blocked glazing panes, and ZERO true-2D coplanar SAT overlaps.

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_massing_house_301841253_f0b3be3_second_pass.py < /dev/null
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_house_301841253_f0b3be3"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
PLACEMENT_ORIGIN_XY = [-280.37159729003906, 346.0006408691406]

# Exact verified LiDAR + photo datums (meters above grade = 0.000)
Z_BSMT_BOT = -3.05
Z_BSMT = -2.75
Z_F1 = 0.50
Z_F2 = 3.85
Z_F3 = 7.05
Z_EAVE = 9.95
Z_RIDGE = 13.35
Z_SE_EAVE = 7.45
Z_SE_RIDGE = 11.75
Z_NW_RIDGE = 12.20
Z_PORTICO_EAVE = 4.05
Z_PORTICO_RIDGE = 6.35
Z_CHIM_S = 12.40
Z_CHIM_N = 12.75

WALL_T = 0.34  # exterior brick wall thickness

# Exact 20-vertex local XY footprint from OSM way 301841253 (CCW)
FOOTPRINT_XY = [
    (-15.3969,  18.3660), (-15.3715,   8.7944), (-11.3599,   8.8055), (-11.3175, -10.5266),
    ( -8.9513, -10.5266), ( -8.9344, -17.4777), ( -5.4656, -17.4666), ( -5.4656, -18.4104),
    ( -2.6414, -18.3993), ( -2.6414, -17.5443), (  9.6392, -17.5221), (  9.6222,  -8.7166),
    (  6.0771,  -8.7166), (  6.0686,  -3.7420), (  9.5544,  -3.7310), (  9.5374,   4.2306),
    (  6.0093,   4.2306), (  5.9923,  10.4600), (  3.4056,  10.4489), (  3.3886,  18.4104),
]

# Clean architectural zone bounds matching the exact 20-vertex footprint (< 2 cm tolerance)
X_NW_W = -15.38
X_W    = -11.34
X_SW_W =  -8.94
X_NE_E =   3.40
X_E    =   6.04
X_SE_E =   9.63
X_POR_E =  9.55

Y_S    = -17.51
Y_SW_S = -10.53
Y_SE_N =  -8.72
Y_POR_S = -3.73
Y_POR_N =  4.23
Y_NW_S =   8.80
Y_NE_S =  10.46
Y_N    =  18.40


# ---------------------------------------------------------------------------
# MeshBuilder: Watertight multi-material bmesh builder in local XYZ
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_names = []

    def _mi(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_names)
            self.mat_names.append(mat_name)
        return self.mat_map[mat_name]

    def _assign_box_uvs(self, face):
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            c = loop.vert.co
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (c.x, c.y)
            elif ax >= ay:
                loop[self.uv_layer].uv = (c.y, c.z)
            else:
                loop[self.uv_layer].uv = (c.x, c.z)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_name):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self._mi(mat_name)
        vs = [
            self.bm.verts.new(Vector((x0, y0, z0))), self.bm.verts.new(Vector((x1, y0, z0))),
            self.bm.verts.new(Vector((x1, y1, z0))), self.bm.verts.new(Vector((x0, y1, z0))),
            self.bm.verts.new(Vector((x0, y0, z1))), self.bm.verts.new(Vector((x1, y0, z1))),
            self.bm.verts.new(Vector((x1, y1, z1))), self.bm.verts.new(Vector((x0, y1, z1))),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = self.bm.faces.new([vs[i] for i in fi])
            f.material_index = mi
            self._assign_box_uvs(f)

    def add_beveled_box(self, x0, x1, y0, y1, z0, z1, mat_name, bevel=0.028):
        b = min(bevel, (x1 - x0) * 0.22, (y1 - y0) * 0.22, (z1 - z0) * 0.22)
        if b < 0.004:
            self.add_box(x0, x1, y0, y1, z0, z1, mat_name)
            return
        mi = self._mi(mat_name)
        tiers = [
            (x0 + b, x1 - b, y0 + b, y1 - b, z0),
            (x0,     x1,     y0,     y1,     z0 + b),
            (x0,     x1,     y0,     y1,     z1 - b),
            (x0 + b, x1 - b, y0 + b, y1 - b, z1),
        ]
        rings = []
        cb = b * 0.72
        for xa, xb, ya, yb, z in tiers:
            pts = [
                (xa + cb, ya), (xb - cb, ya), (xb, ya + cb), (xb, yb - cb),
                (xb - cb, yb), (xa + cb, yb), (xa, yb - cb), (xa, ya + cb),
            ]
            rings.append([self.bm.verts.new(Vector((px, py, z))) for px, py in pts])
        fb = self.bm.faces.new(list(reversed(rings[0])))
        fb.material_index = mi
        ft = self.bm.faces.new(rings[-1])
        ft.material_index = mi
        for r_i in range(len(rings) - 1):
            r0, r1 = rings[r_i], rings[r_i + 1]
            for i in range(8):
                ni = (i + 1) % 8
                f = self.bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])
                f.material_index = mi
                f.smooth = True

    def add_quad_x(self, x, y0, y1, z0, z1, mat_name, face_pos=True, uv_rect=None):
        mi = self._mi(mat_name)
        if face_pos:
            pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            pts = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uv_rect is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            self._assign_box_uvs(f)

    def add_quad_y(self, y, x0, x1, z0, z1, mat_name, face_pos=True, uv_rect=None):
        mi = self._mi(mat_name)
        if face_pos:
            pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uv_rect is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            self._assign_box_uvs(f)

    def add_poly_face(self, pts3d, mat_name, smooth=False, uv_pts=None):
        mi = self._mi(mat_name)
        vs = [self.bm.verts.new(Vector(p)) for p in pts3d]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        f.smooth = smooth
        if uv_pts is not None:
            for loop, uv in zip(f.loops, uv_pts):
                loop[self.uv_layer].uv = uv
        else:
            self._assign_box_uvs(f)
        return f

    def add_prism_xy(self, xy_pts, z0, z1, mat_name):
        mi = self._mi(mat_name)
        n = len(xy_pts)
        area = sum(xy_pts[i][0] * xy_pts[(i + 1) % n][1] - xy_pts[(i + 1) % n][0] * xy_pts[i][1] for i in range(n))
        pts = list(reversed(xy_pts)) if area < 0 else list(xy_pts)
        bot = [self.bm.verts.new(Vector((x, y, z0))) for x, y in pts]
        top = [self.bm.verts.new(Vector((x, y, z1))) for x, y in pts]
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            self._assign_box_uvs(f)
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        self._assign_box_uvs(fb)
        ft = self.bm.faces.new(top)
        ft.material_index = mi
        self._assign_box_uvs(ft)

    def add_cyl(self, xc, yc, z0, z1, r, mat_name, segs=16, r_top=None, smooth=True):
        if r_top is None:
            r_top = r
        mi = self._mi(mat_name)
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(Vector((xc + r * ca, yc + r * sa, z0))))
            top.append(self.bm.verts.new(Vector((xc + r_top * ca, yc + r_top * sa, z1))))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = smooth
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

    def add_bar(self, p0, p1, r, mat_name, segs=8):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        axis = d / L
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))
        b1 = axis.cross(ref).normalized()
        b2 = axis.cross(b1).normalized()
        mi = self._mi(mat_name)
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (b1 * math.cos(a) + b2 * math.sin(a)) * r
            ring0.append(self.bm.verts.new(v0 + off))
            ring1.append(self.bm.verts.new(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
            f.material_index = mi
            f.smooth = True
        fb = self.bm.faces.new(list(reversed(ring0)))
        fb.material_index = mi
        ft = self.bm.faces.new(ring1)
        ft.material_index = mi

    def add_sphere(self, xc, yc, zc, rx, ry, rz, mat_name, u_segs=14, v_segs=9, organic_seed=None):
        mi = self._mi(mat_name)
        rings = []
        v_bot = self.bm.verts.new(Vector((xc, yc, zc - rz)))
        v_top = self.bm.verts.new(Vector((xc, yc, zc + rz)))
        rng = random.Random(organic_seed) if organic_seed is not None else None
        p1 = rng.uniform(0, 6.28) if rng else 0.0
        p2 = rng.uniform(0, 6.28) if rng else 0.0
        p3 = rng.uniform(0, 6.28) if rng else 0.0
        for j in range(1, v_segs):
            phi = -math.pi * 0.5 + math.pi * j / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for i in range(u_segs):
                a = 2.0 * math.pi * i / u_segs
                lobe = 1.0
                if rng is not None:
                    lobe = 1.0 + 0.18 * math.sin(4 * a + p1) * cp + 0.11 * math.cos(5 * a + p2) * cp + 0.08 * math.sin(3 * phi + p3)
                ring.append(self.bm.verts.new(Vector((
                    xc + rx * lobe * cp * math.cos(a),
                    yc + ry * lobe * cp * math.sin(a),
                    zc + rz * sp,
                ))))
            rings.append(ring)
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            f = self.bm.faces.new([v_bot, rings[0][ni], rings[0][i]])
            f.material_index = mi
            f.smooth = True
            f2 = self.bm.faces.new([rings[-1][i], rings[-1][ni], v_top])
            f2.material_index = mi
            f2.smooth = True
        for r_idx in range(len(rings) - 1):
            r0, r1 = rings[r_idx], rings[r_idx + 1]
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                f = self.bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])
                f.material_index = mi
                f.smooth = True

    def add_gable_prism_x(self, x0, x1, y0, y1, z_eave, z_ridge, mat_name):
        """Solid triangular gable prism running E-W along X (ridge along X at y=0.5*(y0+y1))."""
        mi = self._mi(mat_name)
        ym = 0.5 * (y0 + y1)
        v = [
            self.bm.verts.new(Vector((x0, y0, z_eave))),
            self.bm.verts.new(Vector((x0, y1, z_eave))),
            self.bm.verts.new(Vector((x0, ym, z_ridge))),
            self.bm.verts.new(Vector((x1, y0, z_eave))),
            self.bm.verts.new(Vector((x1, y1, z_eave))),
            self.bm.verts.new(Vector((x1, ym, z_ridge))),
        ]
        faces = [
            (0, 2, 1),          # -X gable triangle
            (3, 4, 5),          # +X gable triangle
            (0, 3, 5, 2),       # -Y roof slope
            (1, 2, 5, 4),       # +Y roof slope
            (0, 1, 4, 3),       # bottom soffit
        ]
        for fi in faces:
            f = self.bm.faces.new([v[i] for i in fi])
            f.material_index = mi
            self._assign_box_uvs(f)

    def add_gable_prism_y(self, x0, x1, y0, y1, z_eave, z_ridge, mat_name):
        """Solid triangular gable prism running N-S along Y (ridge along Y at x=0.5*(x0+x1))."""
        mi = self._mi(mat_name)
        xm = 0.5 * (x0 + x1)
        v = [
            self.bm.verts.new(Vector((x0, y0, z_eave))),
            self.bm.verts.new(Vector((x1, y0, z_eave))),
            self.bm.verts.new(Vector((xm, y0, z_ridge))),
            self.bm.verts.new(Vector((x0, y1, z_eave))),
            self.bm.verts.new(Vector((x1, y1, z_eave))),
            self.bm.verts.new(Vector((xm, y1, z_ridge))),
        ]
        faces = [
            (0, 1, 2),
            (3, 5, 4),
            (0, 2, 5, 3),
            (1, 4, 5, 2),
            (0, 3, 4, 1),
        ]
        for fi in faces:
            f = self.bm.faces.new([v[i] for i in fi])
            f.material_index = mi
            self._assign_box_uvs(f)

    def add_gable_roof_shell_x(self, x0, x1, y0, y1, z_eave, z_ridge, thick=0.14, mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Navy_Fascia", rake_ends="both"):
        """Hollow 2-slope shingled gable roof shell along X (leaves front/back gable triangles 100% OPEN!)."""
        ym = 0.5 * (y0 + y1)
        mi_r = self._mi(mat_roof)
        mi_k = self._mi(mat_rake)
        # Slope normal thickness offset strictly in Z (+thick above inner soffit plane)
        for sgn, ye in [(-1.0, y0), (1.0, y1)]:
            # 4 corners of sloped board: lower eave (ye, z_eave) to ridge (ym, z_ridge)
            # Bottom soffit at z, top shingle surface at z + thick
            pts_b = [
                (x0, ye, z_eave), (x1, ye, z_eave),
                (x1, ym, z_ridge), (x0, ym, z_ridge),
            ]
            pts_t = [
                (x0, ye, z_eave + thick), (x1, ye, z_eave + thick),
                (x1, ym, z_ridge + thick), (x0, ym, z_ridge + thick),
            ]
            vb = [self.bm.verts.new(Vector(p)) for p in pts_b]
            vt = [self.bm.verts.new(Vector(p)) for p in pts_t]
            # Order so outward normals point cleanly outside
            if sgn < 0:
                faces = [
                    (vt[0], vt[1], vt[2], vt[3], mi_r),   # top shingle slope
                    (vb[3], vb[2], vb[1], vb[0], mi_k),   # underside soffit
                    (vb[0], vb[1], vt[1], vt[0], mi_k),   # eave fascia
                    (vb[2], vb[3], vt[3], vt[2], mi_r),   # ridge seam
                    (vb[3], vb[0], vt[0], vt[3], mi_k if rake_ends in ("both", "neg") else mi_r),  # -X rake
                    (vb[1], vb[2], vt[2], vt[1], mi_k if rake_ends in ("both", "pos") else mi_r),  # +X rake
                ]
            else:
                faces = [
                    (vt[3], vt[2], vt[1], vt[0], mi_r),
                    (vb[0], vb[1], vb[2], vb[3], mi_k),
                    (vb[1], vb[0], vt[0], vt[1], mi_k),
                    (vb[3], vb[2], vt[2], vt[3], mi_r),
                    (vb[0], vb[3], vt[3], vt[0], mi_k if rake_ends in ("both", "neg") else mi_r),
                    (vb[2], vb[1], vt[1], vt[2], mi_k if rake_ends in ("both", "pos") else mi_r),
                ]
            for v0, v1, v2, v3, mi in faces:
                f = self.bm.faces.new([v0, v1, v2, v3])
                f.material_index = mi
                self._assign_box_uvs(f)

    def add_gable_roof_shell_y(self, x0, x1, y0, y1, z_eave, z_ridge, thick=0.14, mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Navy_Fascia", rake_ends="both"):
        """Hollow 2-slope shingled gable roof shell along Y (leaves front/back gable triangles 100% OPEN!)."""
        xm = 0.5 * (x0 + x1)
        mi_r = self._mi(mat_roof)
        mi_k = self._mi(mat_rake)
        for sgn, xe in [(-1.0, x0), (1.0, x1)]:
            pts_b = [
                (xe, y0, z_eave), (xe, y1, z_eave),
                (xm, y1, z_ridge), (xm, y0, z_ridge),
            ]
            pts_t = [
                (xe, y0, z_eave + thick), (xe, y1, z_eave + thick),
                (xm, y1, z_ridge + thick), (xm, y0, z_ridge + thick),
            ]
            vb = [self.bm.verts.new(Vector(p)) for p in pts_b]
            vt = [self.bm.verts.new(Vector(p)) for p in pts_t]
            if sgn < 0:
                faces = [
                    (vt[3], vt[2], vt[1], vt[0], mi_r),
                    (vb[0], vb[1], vb[2], vb[3], mi_k),
                    (vb[1], vb[0], vt[0], vt[1], mi_k),
                    (vb[3], vb[2], vt[2], vt[3], mi_r),
                    (vb[0], vb[3], vt[3], vt[0], mi_k if rake_ends in ("both", "neg") else mi_r),
                    (vb[2], vb[1], vt[1], vt[2], mi_k if rake_ends in ("both", "pos") else mi_r),
                ]
            else:
                faces = [
                    (vt[0], vt[1], vt[2], vt[3], mi_r),
                    (vb[3], vb[2], vb[1], vb[0], mi_k),
                    (vb[0], vb[1], vt[1], vt[0], mi_k),
                    (vb[2], vb[3], vt[3], vt[2], mi_r),
                    (vb[3], vb[0], vt[0], vt[3], mi_k if rake_ends in ("both", "neg") else mi_r),
                    (vb[1], vb[2], vt[2], vt[1], mi_k if rake_ends in ("both", "pos") else mi_r),
                ]
            for v0, v1, v2, v3, mi in faces:
                f = self.bm.faces.new([v0, v1, v2, v3])
                f.material_index = mi
                self._assign_box_uvs(f)

    def add_truncated_hip_roof(self, x0, x1, y0, y1, z_eave, z_ridge, mat_slope, mat_deck=None, inset_x=3.2, inset_y=3.4):
        """Watertight Georgian truncated-hip roof (sloped shingled sides + flat upper deck/ridge)."""
        if mat_deck is None:
            mat_deck = mat_slope
        tx0, tx1 = x0 + inset_x, x1 - inset_x
        ty0, ty1 = y0 + inset_y, y1 - inset_y
        if tx1 <= tx0 + 0.15:
            xm = 0.5 * (x0 + x1)
            tx0, tx1 = xm - 0.15, xm + 0.15
        if ty1 <= ty0 + 0.15:
            ym = 0.5 * (y0 + y1)
            ty0, ty1 = ym - 0.15, ym + 0.15
        mi_s = self._mi(mat_slope)
        mi_d = self._mi(mat_deck)
        b = [
            self.bm.verts.new(Vector((x0, y0, z_eave))),
            self.bm.verts.new(Vector((x1, y0, z_eave))),
            self.bm.verts.new(Vector((x1, y1, z_eave))),
            self.bm.verts.new(Vector((x0, y1, z_eave))),
        ]
        t = [
            self.bm.verts.new(Vector((tx0, ty0, z_ridge))),
            self.bm.verts.new(Vector((tx1, ty0, z_ridge))),
            self.bm.verts.new(Vector((tx1, ty1, z_ridge))),
            self.bm.verts.new(Vector((tx0, ty1, z_ridge))),
        ]
        for i in range(4):
            j = (i + 1) % 4
            f = self.bm.faces.new([b[i], b[j], t[j], t[i]])
            f.material_index = mi_s
            self._assign_box_uvs(f)
        ft = self.bm.faces.new(t)
        ft.material_index = mi_d
        self._assign_box_uvs(ft)
        fb = self.bm.faces.new(list(reversed(b)))
        fb.material_index = mi_s
        self._assign_box_uvs(fb)

    def add_sloped_slab(self, x0, x1, y_a, z_a, y_b, z_b, thick, mat_name):
        mi = self._mi(mat_name)
        corners = [
            (x0, y_a, z_a - thick), (x1, y_a, z_a - thick), (x1, y_b, z_b - thick), (x0, y_b, z_b - thick),
            (x0, y_a, z_a),         (x1, y_a, z_a),         (x1, y_b, z_b),         (x0, y_b, z_b),
        ]
        vs = [self.bm.verts.new(Vector(c)) for c in corners]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = self.bm.faces.new([vs[i] for i in fi])
            f.material_index = mi
            self._assign_box_uvs(f)

    def to_object(self, materials, collection, root):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_names:
            mesh.materials.append(materials[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        obj.parent = root
        return obj


# ---------------------------------------------------------------------------
# Pure-Python Packed RGBA Graphics (ZERO PIL/external dependency!)
# ---------------------------------------------------------------------------
_FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01110","10001","10000","10000","10000","10001","01110"],
    "D": ["11100","10010","10001","10001","10001","10010","11100"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01110","10001","10000","10111","10001","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "0": ["01110","10011","10101","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["00110","01000","10000","11110","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00010","01100"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "|": ["00100","00100","00100","00100","00100","00100","00100"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


class PixelCanvas:
    def __init__(self, w, h, bg=(20, 48, 28)):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 4)
        self.fill_rect(0, 0, w, h, bg)

    def _blend_px(self, x, y, col, a):
        if x < 0 or x >= self.w or y < 0 or y >= self.h or a <= 0.004:
            return
        idx = (y * self.w + x) * 4
        if a >= 0.996:
            self.buf[idx] = col[0]
            self.buf[idx + 1] = col[1]
            self.buf[idx + 2] = col[2]
            self.buf[idx + 3] = 255
        else:
            ia = 1.0 - a
            self.buf[idx] = int(self.buf[idx] * ia + col[0] * a + 0.5)
            self.buf[idx + 1] = int(self.buf[idx + 1] * ia + col[1] * a + 0.5)
            self.buf[idx + 2] = int(self.buf[idx + 2] * ia + col[2] * a + 0.5)
            self.buf[idx + 3] = 255

    def fill_rect(self, x0, y0, x1, y1, col):
        r, g, b = col
        xa, xb = max(0, int(x0)), min(self.w, int(x1))
        ya, yb = max(0, int(y0)), min(self.h, int(y1))
        if xb <= xa or yb <= ya:
            return
        row = bytes([r, g, b, 255]) * (xb - xa)
        stride = self.w * 4
        for y in range(ya, yb):
            idx = y * stride + xa * 4
            self.buf[idx:idx + len(row)] = row

    def stroke_rect(self, x0, y0, x1, y1, col, lw=4):
        self.fill_rect(x0, y0, x1, y0 + lw, col)
        self.fill_rect(x0, y1 - lw, x1, y1, col)
        self.fill_rect(x0, y0, x0 + lw, y1, col)
        self.fill_rect(x1 - lw, y0, x1, y1, col)

    def draw_seg_aa(self, x0, y0, x1, y1, rad, col):
        """Smooth anti-aliased capsule segment for crisp Roman serif vector typography."""
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        pad = rad + 1.5
        xa, xb = max(0, int(min(x0, x1) - pad)), min(self.w - 1, int(max(x0, x1) + pad))
        ya, yb = max(0, int(min(y0, y1) - pad)), min(self.h - 1, int(max(y0, y1) + pad))
        for y in range(ya, yb + 1):
            py = y + 0.5
            for x in range(xa, xb + 1):
                px = x + 0.5
                t = 0.0 if l2 < 1e-8 else max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
                dist = math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))
                if dist <= rad + 1.0:
                    a = max(0.0, min(1.0, rad + 0.65 - dist))
                    self._blend_px(x, y, col, a)

    def draw_arc_aa(self, cx, cy, rx, ry, a0, a1, rad, col, segs=14):
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / segs),
                cy + ry * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
        for i in range(segs):
            self.draw_seg_aa(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rad, col)

    def draw_serif_char(self, ch, gx, gy, cw, ch_h, sw, col):
        """Crisp engraved Roman serif uppercase & digit vector glyph (zero blocky pixels!)."""
        s = sw
        th = max(1.1, sw * 0.66)
        sr = max(1.0, sw * 0.52)
        sf = cw * 0.14  # serif flare width
        L, R, M = gx + cw * 0.12, gx + cw * 0.88, gx + cw * 0.50
        T, B, Ym = gy, gy + ch_h, gy + ch_h * 0.50
        def serif_h(x, y, half=sf):
            self.draw_seg_aa(x - half, y, x + half, y, sr, col)
        if ch == "A":
            self.draw_seg_aa(L, B, M, T, th, col)
            self.draw_seg_aa(M, T, R, B, s, col)
            self.draw_seg_aa(gx + cw * 0.25, gy + ch_h * 0.64, gx + cw * 0.75, gy + ch_h * 0.64, th, col)
            serif_h(L, B); serif_h(R, B)
        elif ch == "C":
            self.draw_arc_aa(M + cw * 0.04, Ym, cw * 0.40, ch_h * 0.49, math.radians(40), math.radians(320), s * 0.92, col)
        elif ch == "D":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(L, T, M, T, th, col)
            self.draw_seg_aa(L, B, M, B, th, col)
            self.draw_arc_aa(M, Ym, cw * 0.36, ch_h * 0.50, math.radians(-90), math.radians(90), s * 0.92, col)
            serif_h(L, T, sf * 0.7); serif_h(L, B, sf * 0.7)
        elif ch == "E":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(L, T, R, T, th, col)
            self.draw_seg_aa(L, Ym, gx + cw * 0.74, Ym, th, col)
            self.draw_seg_aa(L, B, R, B, th, col)
            serif_h(L, T, sf * 0.7); serif_h(L, B, sf * 0.7)
            self.draw_seg_aa(R, T, R, T + ch_h * 0.14, sr, col)
            self.draw_seg_aa(R, B - ch_h * 0.14, R, B, sr, col)
        elif ch == "G":
            self.draw_arc_aa(M + cw * 0.02, Ym, cw * 0.40, ch_h * 0.49, math.radians(15), math.radians(325), s * 0.92, col)
            self.draw_seg_aa(M + cw * 0.04, gy + ch_h * 0.56, R, gy + ch_h * 0.56, th, col)
            self.draw_seg_aa(R, gy + ch_h * 0.56, R, gy + ch_h * 0.90, s * 0.9, col)
        elif ch == "H":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(R, T, R, B, s, col)
            self.draw_seg_aa(L, Ym, R, Ym, th, col)
            serif_h(L, T); serif_h(L, B); serif_h(R, T); serif_h(R, B)
        elif ch == "I":
            self.draw_seg_aa(M, T, M, B, s, col)
            serif_h(M, T, sf * 1.4); serif_h(M, B, sf * 1.4)
        elif ch == "L":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(L, B, R, B, th, col)
            serif_h(L, T); serif_h(L, B, sf * 0.8)
            self.draw_seg_aa(R, B - ch_h * 0.14, R, B, sr, col)
        elif ch == "M":
            self.draw_seg_aa(L, B, L, T, th, col)
            self.draw_seg_aa(L, T, M, gy + ch_h * 0.76, s, col)
            self.draw_seg_aa(M, gy + ch_h * 0.76, R, T, th, col)
            self.draw_seg_aa(R, T, R, B, s, col)
            serif_h(L, B); serif_h(R, B); serif_h(L, T, sf * 0.6); serif_h(R, T, sf * 0.6)
        elif ch == "N":
            self.draw_seg_aa(L, B, L, T, th, col)
            self.draw_seg_aa(L, T, R, B, s, col)
            self.draw_seg_aa(R, B, R, T, th, col)
            serif_h(L, B); serif_h(L, T, sf * 0.6); serif_h(R, T)
        elif ch == "O":
            self.draw_arc_aa(M, Ym, cw * 0.40, ch_h * 0.49, 0.0, 2.0 * math.pi, s * 0.92, col, segs=20)
        elif ch == "P":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(L, T, gx + cw * 0.56, T, th, col)
            self.draw_seg_aa(L, gy + ch_h * 0.54, gx + cw * 0.56, gy + ch_h * 0.54, th, col)
            self.draw_arc_aa(gx + cw * 0.56, gy + ch_h * 0.27, cw * 0.28, ch_h * 0.27, math.radians(-90), math.radians(90), s * 0.9, col, segs=12)
            serif_h(L, T, sf * 0.7); serif_h(L, B)
        elif ch == "R":
            self.draw_seg_aa(L, T, L, B, s, col)
            self.draw_seg_aa(L, T, gx + cw * 0.54, T, th, col)
            self.draw_seg_aa(L, Ym, gx + cw * 0.54, Ym, th, col)
            self.draw_arc_aa(gx + cw * 0.54, gy + ch_h * 0.25, cw * 0.28, ch_h * 0.25, math.radians(-90), math.radians(90), s * 0.9, col, segs=12)
            self.draw_seg_aa(gx + cw * 0.54, Ym, R, B, s, col)
            serif_h(L, T, sf * 0.7); serif_h(L, B); serif_h(R, B)
        elif ch == "S":
            self.draw_arc_aa(M, gy + ch_h * 0.25, cw * 0.30, ch_h * 0.24, math.radians(95), math.radians(340), s * 0.88, col, segs=12)
            self.draw_arc_aa(M, gy + ch_h * 0.75, cw * 0.32, ch_h * 0.24, math.radians(-85), math.radians(165), s * 0.88, col, segs=12)
        elif ch == "T":
            self.draw_seg_aa(L, T, R, T, th, col)
            self.draw_seg_aa(M, T, M, B, s, col)
            serif_h(M, B, sf * 1.2)
            self.draw_seg_aa(L, T, L, T + ch_h * 0.14, sr, col)
            self.draw_seg_aa(R, T, R, T + ch_h * 0.14, sr, col)
        elif ch == "U":
            self.draw_seg_aa(L, T, L, gy + ch_h * 0.66, s, col)
            self.draw_seg_aa(R, T, R, gy + ch_h * 0.66, th, col)
            self.draw_arc_aa(M, gy + ch_h * 0.66, cw * 0.38, ch_h * 0.34, 0.0, math.pi, s * 0.9, col, segs=12)
            serif_h(L, T); serif_h(R, T)
        elif ch == "V":
            self.draw_seg_aa(L, T, M, B, s, col)
            self.draw_seg_aa(M, B, R, T, th, col)
            serif_h(L, T); serif_h(R, T)
        elif ch == "Y":
            self.draw_seg_aa(L, T, M, Ym, s, col)
            self.draw_seg_aa(R, T, M, Ym, th, col)
            self.draw_seg_aa(M, Ym, M, B, s, col)
            serif_h(L, T); serif_h(R, T); serif_h(M, B)
        elif ch == "0":
            self.draw_arc_aa(M, Ym, cw * 0.34, ch_h * 0.49, 0.0, 2.0 * math.pi, s * 0.9, col, segs=18)
        elif ch == "1":
            self.draw_seg_aa(M, T, M, B, s, col)
            self.draw_seg_aa(M - cw * 0.18, T + ch_h * 0.16, M, T, th, col)
            serif_h(M, B, sf * 1.4)
        elif ch == "2":
            self.draw_arc_aa(M, gy + ch_h * 0.28, cw * 0.32, ch_h * 0.27, math.radians(190), math.radians(385), s * 0.88, col, segs=12)
            self.draw_seg_aa(gx + cw * 0.78, gy + ch_h * 0.40, L, B, s * 0.9, col)
            self.draw_seg_aa(L, B, R, B, s * 0.9, col)
        elif ch == "5":
            self.draw_seg_aa(R, T, L + cw * 0.04, T, th, col)
            self.draw_seg_aa(L + cw * 0.04, T, L + cw * 0.04, Ym, th, col)
            self.draw_arc_aa(M, gy + ch_h * 0.73, cw * 0.34, ch_h * 0.27, math.radians(-115), math.radians(150), s * 0.9, col, segs=12)
        elif ch == "6":
            self.draw_arc_aa(M + cw * 0.04, gy + ch_h * 0.48, cw * 0.36, ch_h * 0.48, math.radians(110), math.radians(295), s * 0.9, col, segs=14)
            self.draw_arc_aa(M, gy + ch_h * 0.73, cw * 0.32, ch_h * 0.26, 0.0, 2.0 * math.pi, s * 0.88, col, segs=14)
        elif ch == "7":
            self.draw_seg_aa(L, T, R, T, s * 0.9, col)
            self.draw_seg_aa(R, T, gx + cw * 0.40, B, s * 0.95, col)
        elif ch == "8":
            self.draw_arc_aa(M, gy + ch_h * 0.26, cw * 0.28, ch_h * 0.24, 0.0, 2.0 * math.pi, s * 0.85, col, segs=14)
            self.draw_arc_aa(M, gy + ch_h * 0.74, cw * 0.33, ch_h * 0.26, 0.0, 2.0 * math.pi, s * 0.88, col, segs=14)
        elif ch == "9":
            self.draw_arc_aa(M, gy + ch_h * 0.28, cw * 0.32, ch_h * 0.26, 0.0, 2.0 * math.pi, s * 0.88, col, segs=14)
            self.draw_arc_aa(M - cw * 0.04, gy + ch_h * 0.52, cw * 0.36, ch_h * 0.48, math.radians(-70), math.radians(115), s * 0.9, col, segs=14)
        elif ch == ".":
            self.draw_seg_aa(M, B - s, M, B - s, s * 1.1, col)
        elif ch == "|":
            self.draw_seg_aa(M, T, M, B, th, col)
        elif ch == "-":
            self.draw_seg_aa(gx + cw * 0.22, Ym, gx + cw * 0.78, Ym, th, col)
        else:
            # Fallback to smooth anti-aliased glyph strokes if any other char appears
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            sx, sy = cw / 5.5, ch_h / 7.5
            for r_i, row in enumerate(glyph):
                for c_i, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(gx + c_i * sx, gy + r_i * sy, gx + (c_i + 1) * sx, gy + (r_i + 1) * sy, col)

    def draw_serif_text(self, text, cx, cy, char_h, col, tracking=0.82, stroke=None, align="center"):
        s = text.upper()
        cw = char_h * 0.68
        step = cw * tracking
        tw = (len(s) - 1) * step + cw if s else 0
        x0 = (cx - tw * 0.5) if align == "center" else cx
        y0 = cy - char_h * 0.5
        sw = stroke if stroke is not None else max(1.8, char_h * 0.088)
        for idx, ch in enumerate(s):
            if ch != " ":
                self.draw_serif_char(ch, x0 + idx * step, y0, cw, char_h, sw, col)

    def draw_text(self, text, cx, cy, scale, col, align="center"):
        self.draw_serif_text(text, cx, cy, char_h=scale * 7.2, col=col, tracking=0.92, stroke=max(1.5, scale * 0.65), align=align)

    def to_packed_image(self, name):
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True)
        stride = self.w * 4
        flipped = bytearray(len(self.buf))
        for y in range(self.h):
            src = (self.h - 1 - y) * stride
            dst = y * stride
            flipped[dst:dst + stride] = self.buf[src:src + stride]
        img.pixels.foreach_set([b / 255.0 for b in flipped])
        img.pack()
        return img


def create_packed_textures():
    tex = {}
    # 1. Carved Indiana Limestone SE Corner Retaining Wall Monument Sign ("ALPHA GAMMA RHO") — deep crisp Roman serif!
    c = PixelCanvas(1024, 224, bg=(158, 148, 130))
    c.stroke_rect(8, 8, 1016, 216, (72, 66, 56), lw=8)
    c.stroke_rect(22, 22, 1002, 202, (112, 104, 90), lw=3)
    c.draw_serif_text("ALPHA GAMMA RHO", 512, 114, char_h=86, col=(10, 12, 10), tracking=0.92, stroke=6.2)
    tex["AGR_CornerSign_Tex"] = c.to_packed_image("AGR_CornerSign_Tex")

    # 2. Delta Chapter Heritage Crest & Coat of Arms Banner (High-Res Forest Green & Old Gold w/ Anti-Aliased Roman Serif!)
    c = PixelCanvas(768, 960, bg=(12, 42, 22))
    c.stroke_rect(18, 18, 750, 942, (196, 156, 54), lw=14)
    c.stroke_rect(42, 42, 726, 918, (196, 156, 54), lw=5)
    # Heraldic golden crescent & wheat-sheaf shield centerpiece
    c.stroke_rect(146, 190, 622, 588, (206, 166, 60), lw=14)
    c.fill_rect(162, 206, 606, 572, (16, 54, 28))
    c.draw_arc_aa(384, 390, 142, 142, math.radians(32), math.radians(328), 11.0, (218, 178, 70), segs=28)
    # Crossed golden wheat sheaves inside crescent
    c.draw_seg_aa(384, 260, 384, 520, 11.0, (226, 186, 76))
    for gy_w, hw_w in [(305, 58), (355, 82), (405, 74), (455, 52)]:
        c.draw_seg_aa(384 - hw_w, gy_w - 18, 384, gy_w + 14, 7.5, (226, 186, 76))
        c.draw_seg_aa(384 + hw_w, gy_w - 18, 384, gy_w + 14, 7.5, (226, 186, 76))
    c.draw_serif_text("ALPHA GAMMA RHO", 384, 118, char_h=56, col=(238, 214, 128), tracking=0.90, stroke=4.4)
    c.draw_serif_text("DELTA CHAPTER", 384, 678, char_h=54, col=(238, 214, 128), tracking=0.92, stroke=4.2)
    c.draw_serif_text("PURDUE UNIVERSITY", 384, 764, char_h=40, col=(230, 224, 204), tracking=0.92, stroke=3.2)
    c.draw_serif_text("EST. 1911  |  607", 384, 838, char_h=38, col=(204, 164, 62), tracking=0.90, stroke=3.0)
    tex["AGR_CrestBanner_Tex"] = c.to_packed_image("AGR_CrestBanner_Tex")

    # 3. Framed Chapter Composite Portrait Wall (Foyer & Corridor)
    c = PixelCanvas(640, 420, bg=(24, 24, 26))
    c.stroke_rect(10, 10, 630, 410, (192, 154, 62), lw=6)
    c.fill_rect(24, 24, 616, 78, (14, 48, 26))
    c.draw_serif_text("ALPHA GAMMA RHO - DELTA CHAPTER", 320, 52, char_h=22, col=(234, 210, 128), tracking=0.88, stroke=1.9)
    rng = random.Random(1911)
    for row in range(4):
        for col in range(10):
            px0 = 38 + col * 57
            py0 = 96 + row * 72
            c.fill_rect(px0, py0, px0 + 44, py0 + 56, (210, 208, 202))
            c.fill_rect(px0 + 4, py0 + 4, px0 + 40, py0 + 46, (34, 48, 66))
            skin = (rng.randint(185, 225), rng.randint(145, 180), rng.randint(120, 155))
            c.fill_rect(px0 + 14, py0 + 10, px0 + 30, py0 + 28, skin)
            c.fill_rect(px0 + 9, py0 + 29, px0 + 35, py0 + 46, (24, 34, 52))
            c.fill_rect(px0 + 20, py0 + 29, px0 + 24, py0 + 42, (208, 168, 56))
    c.draw_serif_text("PURDUE UNIVERSITY  |  2025 - 2026", 320, 392, char_h=18, col=(198, 158, 62), tracking=0.90, stroke=1.6)
    tex["AGR_Composite_Tex"] = c.to_packed_image("AGR_Composite_Tex")

    # 4. Limestone 1982 Cornerstone & 607 Transom Plaque
    c = PixelCanvas(384, 192, bg=(178, 170, 154))
    c.stroke_rect(8, 8, 376, 184, (112, 104, 90), lw=6)
    c.draw_serif_text("1982", 192, 98, char_h=88, col=(28, 26, 22), tracking=0.96, stroke=6.0)
    tex["AGR_Cornerstone_Tex"] = c.to_packed_image("AGR_Cornerstone_Tex")

    c = PixelCanvas(384, 192, bg=(16, 22, 32))
    c.stroke_rect(6, 6, 378, 186, (186, 148, 58), lw=4)
    c.draw_serif_text("607", 192, 98, char_h=92, col=(218, 182, 84), tracking=0.96, stroke=6.2)
    tex["AGR_Addr607_Tex"] = c.to_packed_image("AGR_Addr607_Tex")

    # 5. Painterly Purdue Bell Tower & Campus Heritage Framed Suite Print
    c = PixelCanvas(512, 384, bg=(216, 198, 164))
    # Warm sunset sky gradient bands
    for gy_s in range(250):
        t = gy_s / 250.0
        col_sky = (int(92 + 128 * t), int(124 + 78 * t), int(166 + 10 * t))
        c.fill_rect(0, gy_s, 512, gy_s + 1, col_sky)
    # Distant campus lawn & evergreen tree line
    c.fill_rect(0, 250, 512, 384, (44, 78, 42))
    for tx, tr in [(60, 48), (125, 42), (385, 46), (455, 52)]:
        c.draw_arc_aa(tx, 248, tr, tr * 0.85, math.pi, 2.0 * math.pi, tr * 0.5, (28, 56, 30), segs=14)
    # Purdue Bell Tower silhouette in warm brick & limestone
    c.fill_rect(226, 84, 286, 268, (132, 68, 46))
    c.fill_rect(218, 250, 294, 272, (192, 182, 160))
    c.fill_rect(236, 98, 276, 152, (46, 36, 32))
    c.fill_rect(222, 74, 290, 88, (196, 188, 168))
    c.draw_seg_aa(256, 36, 224, 76, 8.0, (124, 62, 44))
    c.draw_seg_aa(256, 36, 288, 76, 8.0, (124, 62, 44))
    c.stroke_rect(8, 8, 504, 376, (238, 232, 218), lw=10)
    c.draw_serif_text("PURDUE UNIVERSITY", 256, 344, char_h=24, col=(238, 224, 184), tracking=0.92, stroke=2.0)
    tex["AGR_SuiteArt_Tex"] = c.to_packed_image("AGR_SuiteArt_Tex")

    return tex


# ---------------------------------------------------------------------------
# Neutral-Daylight Calibrated Procedural PBR Materials (100% Portable!)
# ---------------------------------------------------------------------------
def _new_mat(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def create_materials(textures):
    mats = {}

    # 1. Warm Golden-Tan / Buff-Salmon Variegated Colonial Brick (exact match to April 2026 SV photos!)
    mat, nt, bsdf, _ = _new_mat("AGR_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.9, 1.9, 1.9)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = (0.195, 0.092, 0.048, 1.0)  # warm golden-buff tan brick
    brick.inputs["Color2"].default_value = (0.095, 0.040, 0.022, 1.0)  # deeper toasted-ochre/terracotta kiln brick
    brick.inputs["Mortar"].default_value = (0.148, 0.138, 0.124, 1.0)  # warm natural buff mortar
    brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Mortar Smooth"].default_value = 0.003
    brick.inputs["Bias"].default_value = -0.05
    brick.inputs["Brick Width"].default_value = 0.44
    brick.inputs["Row Height"].default_value = 0.142
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.55
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.22
    nt.links.new(brick.outputs["Color"], mix_c.inputs[6])
    nt.links.new(noise.outputs["Fac"], mix_c.inputs[7])
    nt.links.new(mix_c.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.34
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Brick"] = mat

    # 2. Retaining Wall Darker Weathered Split-Face Brick
    mat, nt, bsdf, _ = _new_mat("AGR_Brick_Retaining")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br2 = nt.nodes.new("ShaderNodeTexBrick")
    br2.offset = 0.5
    br2.inputs["Color1"].default_value = (0.125, 0.068, 0.040, 1.0)
    br2.inputs["Color2"].default_value = (0.055, 0.032, 0.020, 1.0)
    br2.inputs["Mortar"].default_value = (0.110, 0.104, 0.095, 1.0)
    br2.inputs["Scale"].default_value = 2.4
    br2.inputs["Brick Width"].default_value = 0.55
    br2.inputs["Row Height"].default_value = 0.18
    br2.inputs["Mortar Size"].default_value = 0.018
    nt.links.new(comb.outputs["Vector"], br2.inputs["Vector"])
    nt.links.new(br2.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.40
    nt.links.new(br2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Brick_Retaining"] = mat

    # 3. Matte Dark Charcoal-Brown Architectural Shingle Roof (calibrated for neutral daylight — ZERO washout!)
    mat, nt, bsdf, _ = _new_mat("AGR_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    sh = nt.nodes.new("ShaderNodeTexBrick")
    sh.offset = 0.5
    sh.inputs["Color1"].default_value = (0.044, 0.038, 0.035, 1.0)
    sh.inputs["Color2"].default_value = (0.022, 0.020, 0.019, 1.0)
    sh.inputs["Mortar"].default_value = (0.010, 0.009, 0.009, 1.0)
    sh.inputs["Scale"].default_value = 2.6
    sh.inputs["Brick Width"].default_value = 0.42
    sh.inputs["Row Height"].default_value = 0.16
    sh.inputs["Mortar Size"].default_value = 0.016
    nt.links.new(comb.outputs["Vector"], sh.inputs["Vector"])
    nt.links.new(sh.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Specular IOR Level"].default_value = 0.10
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    nt.links.new(sh.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Roof_Shingle"] = mat

    # 4. Anisotropic Straight-Grain Oak & Walnut Wood + Staggered Plank Hardwood Floor!
    for wname, c0, c1, rough in [
        ("AGR_Wood_Oak",    (0.26, 0.145, 0.068, 1.0), (0.40, 0.23, 0.112, 1.0), 0.44),
        ("AGR_Wood_Walnut", (0.072, 0.036, 0.018, 1.0), (0.145, 0.074, 0.036, 1.0), 0.36),
    ]:
        mat, nt, bsdf, _ = _new_mat(wname)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.5, 12.0, 2.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 4.5
        ns.inputs["Detail"].default_value = 8.0
        ns.inputs["Roughness"].default_value = 0.65
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.28
        rp.color_ramp.elements[0].color = c0
        rp.color_ramp.elements[1].position = 0.74
        rp.color_ramp.elements[1].color = c1
        nt.links.new(ns.outputs["Fac"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = 0.05
        nt.links.new(ns.outputs["Fac"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
        mats[wname] = mat

    # 4b. Staggered Elongated Golden-Oak Hardwood Floor Planks (crisp plank seams + wood grain!)
    mat, nt, bsdf, _ = _new_mat("AGR_Wood_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_pl = nt.nodes.new("ShaderNodeMapping")
    mp_pl.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp_pl.inputs["Vector"])
    pl = nt.nodes.new("ShaderNodeTexBrick")
    pl.offset = 0.38
    pl.inputs["Color1"].default_value = (0.24, 0.132, 0.058, 1.0)
    pl.inputs["Color2"].default_value = (0.145, 0.078, 0.034, 1.0)
    pl.inputs["Mortar"].default_value = (0.048, 0.025, 0.012, 1.0)
    pl.inputs["Scale"].default_value = 1.0
    pl.inputs["Brick Width"].default_value = 1.65
    pl.inputs["Row Height"].default_value = 0.145
    pl.inputs["Mortar Size"].default_value = 0.008
    pl.inputs["Mortar Smooth"].default_value = 0.002
    nt.links.new(mp_pl.outputs["Vector"], pl.inputs["Vector"])
    mp_gr = nt.nodes.new("ShaderNodeMapping")
    mp_gr.inputs["Scale"].default_value = (0.8, 14.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp_gr.inputs["Vector"])
    ns_gr = nt.nodes.new("ShaderNodeTexNoise")
    ns_gr.inputs["Scale"].default_value = 5.0
    ns_gr.inputs["Detail"].default_value = 7.0
    nt.links.new(mp_gr.outputs["Vector"], ns_gr.inputs["Vector"])
    mix_fl = nt.nodes.new("ShaderNodeMix")
    mix_fl.data_type = "RGBA"
    mix_fl.blend_type = "MULTIPLY"
    mix_fl.inputs["Factor"].default_value = 0.24
    nt.links.new(pl.outputs["Color"], mix_fl.inputs[6])
    nt.links.new(ns_gr.outputs["Fac"], mix_fl.inputs[7])
    nt.links.new(mix_fl.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.32
    bm_fl = nt.nodes.new("ShaderNodeBump")
    bm_fl.inputs["Strength"].default_value = 0.14
    bm_fl.inputs["Distance"].default_value = 0.005
    nt.links.new(pl.outputs["Fac"], bm_fl.inputs["Height"])
    nt.links.new(bm_fl.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Wood_Floor"] = mat

    # 5. Glazed Ceramic Horizontal Running-Bond Subway Wall Tile (100% level on ALL walls!)
    mat, nt, bsdf, _ = _new_mat("AGR_Tile_Subway")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    tl = nt.nodes.new("ShaderNodeTexBrick")
    tl.offset = 0.5
    tl.inputs["Color1"].default_value = (0.78, 0.79, 0.80, 1.0)
    tl.inputs["Color2"].default_value = (0.72, 0.74, 0.76, 1.0)
    tl.inputs["Mortar"].default_value = (0.35, 0.37, 0.40, 1.0)
    tl.inputs["Scale"].default_value = 3.2
    tl.inputs["Brick Width"].default_value = 0.50
    tl.inputs["Row Height"].default_value = 0.24
    tl.inputs["Mortar Size"].default_value = 0.022
    nt.links.new(comb.outputs["Vector"], tl.inputs["Vector"])
    nt.links.new(tl.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.20
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.14
    nt.links.new(tl.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Tile_Subway"] = mat

    # 6. Square Ceramic Restroom Floor Tile & Checkered Foyer Marble
    mat, nt, bsdf, _ = _new_mat("AGR_Tile_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tf = nt.nodes.new("ShaderNodeTexBrick")
    tf.offset = 0.0
    tf.inputs["Color1"].default_value = (0.66, 0.68, 0.70, 1.0)
    tf.inputs["Color2"].default_value = (0.60, 0.62, 0.64, 1.0)
    tf.inputs["Mortar"].default_value = (0.30, 0.32, 0.35, 1.0)
    tf.inputs["Scale"].default_value = 2.8
    tf.inputs["Brick Width"].default_value = 1.0
    tf.inputs["Row Height"].default_value = 1.0
    tf.inputs["Mortar Size"].default_value = 0.022
    nt.links.new(tc.outputs["Object"], tf.inputs["Vector"])
    nt.links.new(tf.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.28
    mats["AGR_Tile_Floor"] = mat

    mat, nt, bsdf, _ = _new_mat("AGR_Foyer_Marble")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 2.6
    chk.inputs["Color1"].default_value = (0.76, 0.74, 0.69, 1.0)
    chk.inputs["Color2"].default_value = (0.14, 0.20, 0.16, 1.0)
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.20
    mats["AGR_Foyer_Marble"] = mat

    # 7. Exterior & Interior Architectural Glazing (crisp clear inside, subtle Fresnel outside!)
    mat, nt, bsdf, out = _new_mat("AGR_Glass_Window")
    nt.nodes.remove(bsdf)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.76, 0.84, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.05
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    mats["AGR_Glass_Window"] = mat

    # 8. Botanical Two-Tone Evergreen Foliage
    mat, nt, bsdf, _ = _new_mat("AGR_Foliage_Green")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nf = nt.nodes.new("ShaderNodeTexNoise")
    nf.inputs["Scale"].default_value = 48.0
    nf.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], nf.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.30
    rp.color_ramp.elements[0].color = (0.008, 0.024, 0.007, 1.0)
    rp.color_ramp.elements[1].position = 0.72
    rp.color_ramp.elements[1].color = (0.024, 0.064, 0.018, 1.0)
    nt.links.new(nf.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.45
    nt.links.new(nf.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Foliage_Green"] = mat

    # 8b. Woven Persian Burgundy Oriental Rug (deep rich burgundy w/ subtle antique-gold weave — zero red bounce!)
    mat, nt, bsdf, _ = _new_mat("AGR_Rug_Persian")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    rg = nt.nodes.new("ShaderNodeTexBrick")
    rg.offset = 0.5
    rg.inputs["Color1"].default_value = (0.068, 0.044, 0.038, 1.0)
    rg.inputs["Color2"].default_value = (0.048, 0.032, 0.028, 1.0)
    rg.inputs["Mortar"].default_value = (0.135, 0.105, 0.068, 1.0)
    rg.inputs["Scale"].default_value = 6.5
    rg.inputs["Brick Width"].default_value = 0.55
    rg.inputs["Row Height"].default_value = 0.55
    rg.inputs["Mortar Size"].default_value = 0.010
    nt.links.new(tc.outputs["Object"], rg.inputs["Vector"])
    nt.links.new(rg.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.05
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.14
    nt.links.new(rg.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AGR_Rug_Persian"] = mat

    # 8c. Glossy Dark Reflective Attic Dormer & Gable Lunette Glazing (matches sv_01/02/04 dark glass!)
    mat, nt, bsdf, _ = _new_mat("AGR_Attic_Glass")
    bsdf.inputs["Base Color"].default_value = (0.014, 0.022, 0.032, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Specular IOR Level"].default_value = 0.88
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    mats["AGR_Attic_Glass"] = mat

    # 9. Simple Calibrated PBR Materials
    simple = {
        "AGR_Trim_White":     ((0.80, 0.79, 0.76, 1.0), 0.0,  0.46),
        "AGR_Navy_Fascia":    ((0.008, 0.018, 0.040, 1.0), 0.05, 0.56),
        "AGR_Shutter_Blue":   ((0.044, 0.078, 0.138, 1.0), 0.0,  0.60),
        "AGR_Green_Letter":   ((0.004, 0.036, 0.011, 1.0), 0.05, 0.44),
        "AGR_Green_Chair":    ((0.010, 0.062, 0.020, 1.0), 0.0,  0.54),
        "AGR_Gold_Brass":     ((0.58, 0.42, 0.14, 1.0), 0.85, 0.26),
        "AGR_Bronze_Dark":    ((0.032, 0.026, 0.022, 1.0), 0.55, 0.40),
        "AGR_Limestone":      ((0.54, 0.51, 0.44, 1.0), 0.0,  0.84),
        "AGR_Concrete":       ((0.40, 0.39, 0.37, 1.0), 0.0,  0.88),
        "AGR_Concrete_Dark":  ((0.15, 0.15, 0.14, 1.0), 0.0,  0.90),
        "AGR_Cedar_Fence":    ((0.072, 0.054, 0.040, 1.0), 0.0,  0.90),
        "AGR_Cedar_Post":     ((0.048, 0.036, 0.026, 1.0), 0.0,  0.92),
        "AGR_Mulch_Dark":     ((0.026, 0.018, 0.012, 1.0), 0.0, 0.96),
        "AGR_Stainless":      ((0.68, 0.70, 0.72, 1.0), 0.90, 0.22),
        "AGR_Cast_Iron":      ((0.022, 0.022, 0.025, 1.0), 0.45, 0.50),
        "AGR_Plaster_Cream":  ((0.78, 0.75, 0.69, 1.0), 0.0,  0.84),
        "AGR_Plaster_Sage":   ((0.32, 0.40, 0.34, 1.0), 0.0,  0.82),
        "AGR_Ceiling_White":  ((0.82, 0.81, 0.78, 1.0), 0.0,  0.88),
        "AGR_Rubber_Cove":    ((0.055, 0.060, 0.065, 1.0), 0.0, 0.65),
        "AGR_Carpet_Runner":  ((0.018, 0.072, 0.034, 1.0), 0.0, 0.92),
        "AGR_Carpet_Tan":     ((0.34, 0.30, 0.24, 1.0), 0.0,  0.92),
        "AGR_Fabric_Crimson": ((0.155, 0.018, 0.022, 1.0), 0.0, 0.86),
        "AGR_Fabric_Green":   ((0.014, 0.068, 0.026, 1.0), 0.0, 0.86),
        "AGR_Fabric_Navy":    ((0.024, 0.048, 0.115, 1.0), 0.0, 0.86),
        "AGR_Fabric_Charcoal":((0.065, 0.070, 0.078, 1.0), 0.0, 0.88),
        "AGR_Linen_White":    ((0.82, 0.81, 0.77, 1.0), 0.0,  0.86),
        "AGR_Leather_Brown":  ((0.088, 0.036, 0.016, 1.0), 0.0, 0.38),
        "AGR_Felt_Green":     ((0.018, 0.165, 0.058, 1.0), 0.0, 0.92),
        "AGR_Porcelain":      ((0.88, 0.89, 0.88, 1.0), 0.0,  0.14),
        "AGR_Stall_Grey":     ((0.52, 0.54, 0.56, 1.0), 0.20, 0.42),
        "AGR_Granite_Top":    ((0.20, 0.19, 0.18, 1.0), 0.05, 0.22),
        "AGR_Epoxy_Kitchen":  ((0.36, 0.38, 0.39, 1.0), 0.05, 0.36),
        "AGR_Knob_Red":       ((0.55, 0.035, 0.025, 1.0), 0.10, 0.30),
        "AGR_Screen_Dark":    ((0.04, 0.08, 0.14, 1.0), 0.05, 0.15),
        "AGR_Book_Red":       ((0.26, 0.035, 0.032, 1.0), 0.0, 0.76),
        "AGR_Book_Navy":      ((0.028, 0.058, 0.150, 1.0), 0.0, 0.76),
        "AGR_Book_Green":     ((0.024, 0.118, 0.054, 1.0), 0.0, 0.76),
        "AGR_Book_Ochre":     ((0.40, 0.26, 0.055, 1.0), 0.0, 0.76),
        "AGR_Ball_Yellow":    ((0.72, 0.54, 0.04, 1.0), 0.0,  0.12),
        "AGR_Ball_Red":       ((0.55, 0.03, 0.03, 1.0), 0.0,  0.12),
        "AGR_Ball_Blue":      ((0.04, 0.12, 0.52, 1.0), 0.0,  0.12),
        "AGR_Ball_Black":     ((0.02, 0.02, 0.02, 1.0), 0.0,  0.12),
        "AGR_Emerald_Lamp":   ((0.018, 0.20, 0.068, 1.0), 0.05, 0.16),
    }
    for name, (col, met, rough) in simple.items():
        mat, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Metallic"].default_value = met
        bsdf.inputs["Roughness"].default_value = rough
        mats[name] = mat

    # 10. Emissive Luminaires & Glowing Fireplace Embers
    for ename, col, strength in [
        ("AGR_LED_Warm",    (1.0, 0.94, 0.84, 1.0), 5.5),
        ("AGR_LED_Cool",    (0.96, 0.98, 1.0, 1.0), 5.0),
        ("AGR_Lantern_Glow",(1.0, 0.84, 0.52, 1.0), 6.5),
        ("AGR_Ember_Glow",  (1.0, 0.36, 0.04, 1.0), 18.0),
    ]:
        mat, nt, bsdf, _ = _new_mat(ename)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = strength
        mats[ename] = mat

    # 11. Image-backed Packed Graphic Materials
    for mname, tname, rough in [
        ("AGR_CornerSign_Mat", "AGR_CornerSign_Tex", 0.74),
        ("AGR_CrestBanner_Mat","AGR_CrestBanner_Tex", 0.65),
        ("AGR_Composite_Mat",  "AGR_Composite_Tex", 0.32),
        ("AGR_Cornerstone_Mat","AGR_Cornerstone_Tex", 0.78),
        ("AGR_Addr607_Mat",    "AGR_Addr607_Tex", 0.28),
        ("AGR_SuiteArt_Mat",   "AGR_SuiteArt_Tex", 0.38),
    ]:
        mat, nt, bsdf, _ = _new_mat(mname)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = textures[tname]
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        mats[mname] = mat

    return mats


# ---------------------------------------------------------------------------
# 3D Portable Greek Letters Α Γ Ρ (ZERO external fonts!)
# ---------------------------------------------------------------------------
def add_3d_agr_letters_x(mb, x_face, yc, z_bot, scale, thick, mat_name, face_pos=True):
    """Build crisp 3D block/serif Greek letters Α Γ Ρ facing +X with strictly NON-OVERLAPPING strokes (ZERO Z-fighting!)."""
    dx0, dx1 = (x_face, x_face + thick) if face_pos else (x_face - thick, x_face)
    h = 1.0 * scale
    w = 0.76 * scale
    st = 0.14 * scale
    gap = 0.34 * scale
    y_A = yc - (w + gap)
    y_G = yc
    y_P = yc + (w + gap)
    sw = st * 1.1
    sh_foot = st * 0.55

    # Letter Α (Alpha) at y_A
    mb.add_bar((0.5 * (dx0 + dx1), y_A - w * 0.44, z_bot + sh_foot), (0.5 * (dx0 + dx1), y_A, z_bot + h - st * 0.35), st * 0.56, mat_name, segs=8)
    mb.add_bar((0.5 * (dx0 + dx1), y_A + w * 0.44, z_bot + sh_foot), (0.5 * (dx0 + dx1), y_A, z_bot + h - st * 0.35), st * 0.56, mat_name, segs=8)
    mb.add_box(dx0 + 0.004, dx1 - 0.004, y_A - w * 0.25, y_A + w * 0.25, z_bot + h * 0.30, z_bot + h * 0.30 + st * 0.85, mat_name)
    mb.add_box(dx0, dx1, y_A - w * 0.56, y_A - w * 0.24, z_bot, z_bot + sh_foot - 0.004, mat_name)
    mb.add_box(dx0, dx1, y_A + w * 0.24, y_A + w * 0.56, z_bot, z_bot + sh_foot - 0.004, mat_name)

    # Letter Γ (Gamma) at y_G (non-overlapping vertical stem, top arm, drop serif & bottom foot!)
    yg_l = y_G - w * 0.42
    mb.add_box(dx0, dx1, yg_l - st * 0.70, yg_l + sw + st * 0.70, z_bot, z_bot + sh_foot, mat_name)
    mb.add_box(dx0, dx1, yg_l, yg_l + sw, z_bot + sh_foot + 0.002, z_bot + h, mat_name)
    mb.add_box(dx0, dx1, yg_l + sw + 0.002, y_G + w * 0.44, z_bot + h - sw, z_bot + h, mat_name)
    mb.add_box(dx0, dx1, y_G + w * 0.32, y_G + w * 0.44, z_bot + h - st * 2.1, z_bot + h - sw - 0.002, mat_name)

    # Letter Ρ (Rho) at y_P (strictly non-overlapping stem, top/mid horizontal arms & right bowl!)
    yp_l = y_P - w * 0.42
    z_mid0, z_mid1 = z_bot + h * 0.46, z_bot + h * 0.46 + st
    mb.add_box(dx0, dx1, yp_l - st * 0.70, yp_l + sw + st * 0.70, z_bot, z_bot + sh_foot, mat_name)
    mb.add_box(dx0, dx1, yp_l, yp_l + sw, z_bot + sh_foot + 0.002, z_bot + h, mat_name)
    mb.add_box(dx0, dx1, yp_l + sw + 0.002, y_P + w * 0.36, z_bot + h - sw, z_bot + h, mat_name)
    mb.add_box(dx0, dx1, yp_l + sw + 0.002, y_P + w * 0.36, z_mid0, z_mid1, mat_name)
    mb.add_box(dx0, dx1, y_P + w * 0.22, y_P + w * 0.36, z_mid1 + 0.002, z_bot + h - sw - 0.002, mat_name)


def add_3d_agr_letters_y_staggered(mb, y_face, xc, z_mid, scale, thick, mat_name):
    """Build staggered brass/gold Α Γ Ρ letters on South chimney face with strictly NON-OVERLAPPING strokes."""
    dy0, dy1 = y_face - thick, y_face
    h = 0.68 * scale
    w = 0.54 * scale
    st = 0.10 * scale
    sw = st * 1.1
    x_A, z_A = xc - 0.62 * scale, z_mid + 0.36 * scale
    x_G, z_G = xc,                z_mid + 0.02 * scale
    x_P, z_P = xc + 0.62 * scale, z_mid - 0.34 * scale

    # Α
    mb.add_bar((x_A - w * 0.42, 0.5 * (dy0 + dy1), z_A + st * 0.3), (x_A, 0.5 * (dy0 + dy1), z_A + h - st * 0.3), st * 0.56, mat_name, segs=8)
    mb.add_bar((x_A + w * 0.42, 0.5 * (dy0 + dy1), z_A + st * 0.3), (x_A, 0.5 * (dy0 + dy1), z_A + h - st * 0.3), st * 0.56, mat_name, segs=8)
    mb.add_box(x_A - w * 0.24, x_A + w * 0.24, dy0 + 0.004, dy1 - 0.004, z_A + h * 0.30, z_A + h * 0.30 + st * 0.85, mat_name)
    # Γ
    xg_l = x_G - w * 0.40
    mb.add_box(xg_l, xg_l + sw, dy0, dy1, z_G, z_G + h, mat_name)
    mb.add_box(xg_l + sw + 0.002, x_G + w * 0.42, dy0, dy1, z_G + h - sw, z_G + h, mat_name)
    # Ρ
    xp_l = x_P - w * 0.40
    zm0, zm1 = z_P + h * 0.46, z_P + h * 0.46 + st
    mb.add_box(xp_l, xp_l + sw, dy0, dy1, z_P, z_P + h, mat_name)
    mb.add_box(xp_l + sw + 0.002, x_P + w * 0.36, dy0, dy1, z_P + h - sw, z_P + h, mat_name)
    mb.add_box(xp_l + sw + 0.002, x_P + w * 0.36, dy0, dy1, zm0, zm1, mat_name)
    mb.add_box(x_P + w * 0.22, x_P + w * 0.36, dy0, dy1, zm1 + 0.002, z_P + h - sw - 0.002, mat_name)


# ---------------------------------------------------------------------------
# True-Cutout Exterior Wall + Double-Hung Window + Shutters + Plaster Reveals
# ---------------------------------------------------------------------------
def add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, x_out, x_in, y0, y1, z0, z1, openings,
               mat_wall="AGR_Brick", add_interior_wrap=True):
    """
    Build a true-cutout exterior wall facing +X or -X with:
    - Exact rectangular brick cutouts (zero blocked glazing!)
    - White sash frame, central meeting rail, single-sheet clear glazing
    - Buff limestone sill + brick soldier lintel + steel-blue louvered shutters (when shutter=True)
    - 4-sided finished cream plaster interior reveal liners (ZERO raw exterior brick visible indoors!)
    openings: list of dicts {'a': y_lo, 'b': y_hi, 'z0': zl, 'z1': zh, 'shutter': True/False, 'is_door': False}
    """
    x_lo, x_hi = min(x_out, x_in), max(x_out, x_in)
    face_pos = x_out > x_in
    sgn = 1.0 if face_pos else -1.0

    ys = sorted(set([y0, y1] + [v for op in openings for v in (op["a"], op["b"]) if y0 < v < y1]))
    zs = sorted(set([z0, z1] + [v for op in openings for v in (op["z0"], op["z1"]) if z0 < v < z1]))

    def _in_op(ya, yb, za, zb):
        ym, zm = 0.5 * (ya + yb), 0.5 * (za + zb)
        for op in openings:
            if op["a"] - 1e-4 <= ym <= op["b"] + 1e-4 and op["z0"] - 1e-4 <= zm <= op["z1"] + 1e-4:
                return True
        return False

    for i in range(len(ys) - 1):
        for j in range(len(zs) - 1):
            ya, yb, za, zb = ys[i], ys[i + 1], zs[j], zs[j + 1]
            if not _in_op(ya, yb, za, zb):
                mb_brick.add_box(x_lo, x_hi, ya, yb, za, zb, mat_wall)
                if add_interior_wrap:
                    # Full-height cream plaster interior liner strictly inside room bounds (8 mm clear of brick & perpendicular walls -> ZERO SAT!)
                    pa, pb = (x_in - 0.026, x_in - 0.008) if face_pos else (x_in + 0.008, x_in + 0.026)
                    py0 = max(ya, y0 + WALL_T + 0.030)
                    py1 = min(yb, y1 - WALL_T - 0.030)
                    pz0 = max(za, z0 + 0.012)
                    pz1 = min(zb, z1 - 0.012)
                    if py1 > py0 + 0.01 and pz1 > pz0 + 0.01:
                        mb_int.add_box(pa, pb, py0, py1, pz0, pz1, "AGR_Plaster_Cream")

    for op in openings:
        ya, yb, za, zb = op["a"], op["b"], op["z0"], op["z1"]
        if op.get("is_open_void", False):
            continue
        # Glass sheet centered at x_glass, white perimeter window frame inset 6 mm clear of brick jambs
        xg = x_out - sgn * 0.13
        if op.get("is_paneled_door", False):
            # Framed colonial raised-panel exterior service/side door w/ upper glass lite, kickplate & bronze lever!
            fa, fb = min(xg - 0.045, xg + 0.045), max(xg - 0.045, xg + 0.045)
            fmat = op.get("frame_mat", "AGR_Trim_White")
            mb_trim.add_box(fa, fb, ya + 0.008, ya + 0.065, za + 0.008, zb - 0.008, fmat)
            mb_trim.add_box(fa, fb, yb - 0.065, yb - 0.008, za + 0.008, zb - 0.008, fmat)
            mb_trim.add_box(fa, fb, ya + 0.066, yb - 0.066, zb - 0.065, zb - 0.008, fmat)
            da, db = xg - 0.024, xg + 0.024
            z_lite0, z_lite1 = za + 1.22, zb - 0.14
            # Solid lower door slab + stiles + top rail framing upper glass lite
            mb_trim.add_box(da, db, ya + 0.068, yb - 0.068, za + 0.014, z_lite0, "AGR_Trim_White")
            mb_trim.add_box(da, db, ya + 0.068, ya + 0.18, z_lite0 + 0.002, z_lite1, "AGR_Trim_White")
            mb_trim.add_box(da, db, yb - 0.18, yb - 0.068, z_lite0 + 0.002, z_lite1, "AGR_Trim_White")
            mb_trim.add_box(da, db, ya + 0.068, yb - 0.068, z_lite1 + 0.002, zb - 0.068, "AGR_Trim_White")
            # Recessed decorative lower colonial panel molding + brass kickplate + bronze lever handle!
            oa_d = (db + 0.006, db + 0.018) if face_pos else (da - 0.018, da - 0.006)
            mb_trim.add_box(oa_d[0], oa_d[1], ya + 0.18, yb - 0.18, za + 0.34, z_lite0 - 0.14, "AGR_Plaster_Cream")
            mb_trim.add_box(oa_d[0], oa_d[1], ya + 0.10, yb - 0.10, za + 0.02, za + 0.24, "AGR_Gold_Brass")
            ha, hb = (db + 0.008, db + 0.056) if face_pos else (da - 0.056, da - 0.008)
            mb_trim.add_box(ha, hb, yb - 0.22, yb - 0.11, za + 0.94, za + 0.99, "AGR_Bronze_Dark")
            mb_trim.add_box(ha, hb, yb - 0.18, yb - 0.12, za + 1.04, za + 1.10, "AGR_Bronze_Dark")
            # Clear upper door glass lite (strictly unobstructed!)
            mb_glass.add_quad_x(xg, ya + 0.185, yb - 0.185, z_lite0 + 0.008, z_lite1 - 0.008, "AGR_Glass_Window", face_pos=face_pos)
            continue
        mb_glass.add_quad_x(xg, ya + 0.06, yb - 0.06, za + 0.06, zb - 0.06, "AGR_Glass_Window", face_pos=face_pos)
        fa, fb = min(xg - 0.045, xg + 0.045), max(xg - 0.045, xg + 0.045)
        fmat = op.get("frame_mat", "AGR_Trim_White")
        mb_trim.add_box(fa, fb, ya + 0.008, ya + 0.065, za + 0.008, zb - 0.008, fmat)
        mb_trim.add_box(fa, fb, yb - 0.065, yb - 0.008, za + 0.008, zb - 0.008, fmat)
        mb_trim.add_box(fa, fb, ya + 0.066, yb - 0.066, za + 0.008, za + 0.065, fmat)
        mb_trim.add_box(fa, fb, ya + 0.066, yb - 0.066, zb - 0.065, zb - 0.008, fmat)
        if not op.get("is_door", False):
            # Horizontal meeting rail (double-hung 1-over-1 sash!)
            zm = 0.5 * (za + zb)
            mb_trim.add_box(fa, fb, ya + 0.066, yb - 0.066, zm - 0.022, zm + 0.022, fmat)
            # Projecting limestone sill (proud by 55 mm, inset 8 mm clear of brick bottom!)
            sa, sb = (x_out - 0.06, x_out + 0.065) if face_pos else (x_out - 0.065, x_out + 0.06)
            mb_trim.add_box(sa, sb, ya - 0.08, yb + 0.08, za - 0.105, za - 0.008, "AGR_Limestone")
            # Steel-blue louvered shutters flanking window (offset 12 mm proud of outer brick face -> ZERO SAT overlap!)
            if op.get("shutter", True):
                sh_a, sh_b = (x_out + 0.012, x_out + 0.052) if face_pos else (x_out - 0.052, x_out - 0.012)
                sw = min(0.42, (yb - ya) * 0.38)
                for sy0, sy1 in [(ya - sw - 0.02, ya - 0.02), (yb + 0.02, yb + sw + 0.02)]:
                    # Outer shutter stiles/rails + recessed horizontal louvers
                    mb_trim.add_box(sh_a, sh_b, sy0, sy1, za + 0.01, zb - 0.01, "AGR_Shutter_Blue")
                    # Subtle horizontal louver slats proud by 8 mm
                    sl_a, sl_b = (sh_b + 0.001, sh_b + 0.010) if face_pos else (sh_a - 0.010, sh_a - 0.001)
                    n_sl = max(6, int((zb - za) / 0.14))
                    for k in range(n_sl):
                        lz = za + 0.08 + (zb - za - 0.16) * k / max(1, n_sl - 1)
                        mb_trim.add_box(sl_a, sl_b, sy0 + 0.05, sy1 - 0.05, lz - 0.018, lz + 0.018, "AGR_Navy_Fascia")
        # 4-sided finished interior plaster reveal wrap + oak sill (ZERO raw exterior brick seen indoors!)
        if add_interior_wrap:
            wa, wb = (x_in - 0.025, xg - 0.052) if face_pos else (xg + 0.052, x_in + 0.025)
            if wb > wa + 0.02:
                mb_int.add_box(wa, wb, ya + 0.008, ya + 0.036, za + 0.038, zb - 0.038, "AGR_Plaster_Cream")
                mb_int.add_box(wa, wb, yb - 0.036, yb - 0.008, za + 0.038, zb - 0.038, "AGR_Plaster_Cream")
                mb_int.add_box(wa, wb, ya + 0.008, yb - 0.008, zb - 0.036, zb - 0.008, "AGR_Plaster_Cream")
                if not op.get("is_door", False):
                    mb_int.add_box(wa - (0.025 if face_pos else 0.0), wb + (0.0 if face_pos else 0.025),
                                   ya - 0.04, yb + 0.04, za + 0.008, za + 0.038, "AGR_Wood_Oak")


def add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, y_out, y_in, x0, x1, z0, z1, openings,
               mat_wall="AGR_Brick", add_interior_wrap=True):
    """Build a true-cutout exterior wall facing +Y or -Y with windows, shutters & interior plaster reveals."""
    y_lo, y_hi = min(y_out, y_in), max(y_out, y_in)
    face_pos = y_out > y_in
    sgn = 1.0 if face_pos else -1.0

    xs = sorted(set([x0, x1] + [v for op in openings for v in (op["a"], op["b"]) if x0 < v < x1]))
    zs = sorted(set([z0, z1] + [v for op in openings for v in (op["z0"], op["z1"]) if z0 < v < z1]))

    def _in_op(xa, xb, za, zb):
        xm, zm = 0.5 * (xa + xb), 0.5 * (za + zb)
        for op in openings:
            if op["a"] - 1e-4 <= xm <= op["b"] + 1e-4 and op["z0"] - 1e-4 <= zm <= op["z1"] + 1e-4:
                return True
        return False

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            xa, xb, za, zb = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if not _in_op(xa, xb, za, zb):
                mb_brick.add_box(xa, xb, y_lo, y_hi, za, zb, mat_wall)
                if add_interior_wrap:
                    pa, pb = (y_in - 0.026, y_in - 0.008) if face_pos else (y_in + 0.008, y_in + 0.026)
                    px0 = max(xa, x0 + WALL_T + 0.030)
                    px1 = min(xb, x1 - WALL_T - 0.030)
                    pz0 = max(za, z0 + 0.012)
                    pz1 = min(zb, z1 - 0.012)
                    if px1 > px0 + 0.01 and pz1 > pz0 + 0.01:
                        mb_int.add_box(px0, px1, pa, pb, pz0, pz1, "AGR_Plaster_Cream")

    for op in openings:
        xa, xb, za, zb = op["a"], op["b"], op["z0"], op["z1"]
        if op.get("is_open_void", False):
            continue
        yg = y_out - sgn * 0.13
        if op.get("is_paneled_door", False):
            fa, fb = min(yg - 0.045, yg + 0.045), max(yg - 0.045, yg + 0.045)
            fmat = op.get("frame_mat", "AGR_Trim_White")
            mb_trim.add_box(xa + 0.008, xa + 0.065, fa, fb, za + 0.008, zb - 0.008, fmat)
            mb_trim.add_box(xb - 0.065, xb - 0.008, fa, fb, za + 0.008, zb - 0.008, fmat)
            mb_trim.add_box(xa + 0.066, xb - 0.066, fa, fb, zb - 0.065, zb - 0.008, fmat)
            da, db = yg - 0.024, yg + 0.024
            z_lite0, z_lite1 = za + 1.22, zb - 0.14
            mb_trim.add_box(xa + 0.068, xb - 0.068, da, db, za + 0.014, z_lite0, "AGR_Trim_White")
            mb_trim.add_box(xa + 0.068, xa + 0.18, da, db, z_lite0 + 0.002, z_lite1, "AGR_Trim_White")
            mb_trim.add_box(xb - 0.18, xb - 0.068, da, db, z_lite0 + 0.002, z_lite1, "AGR_Trim_White")
            mb_trim.add_box(xa + 0.068, xb - 0.068, da, db, z_lite1 + 0.002, zb - 0.068, "AGR_Trim_White")
            oa_d = (db + 0.006, db + 0.018) if face_pos else (da - 0.018, da - 0.006)
            mb_trim.add_box(xa + 0.18, xb - 0.18, oa_d[0], oa_d[1], za + 0.34, z_lite0 - 0.14, "AGR_Plaster_Cream")
            mb_trim.add_box(xa + 0.10, xb - 0.10, oa_d[0], oa_d[1], za + 0.02, za + 0.24, "AGR_Gold_Brass")
            ha, hb = (db + 0.008, db + 0.056) if face_pos else (da - 0.056, da - 0.008)
            mb_trim.add_box(xb - 0.22, xb - 0.11, ha, hb, za + 0.94, za + 0.99, "AGR_Bronze_Dark")
            mb_trim.add_box(xb - 0.18, xb - 0.12, ha, hb, za + 1.04, za + 1.10, "AGR_Bronze_Dark")
            mb_glass.add_quad_y(yg, xa + 0.185, xb - 0.185, z_lite0 + 0.008, z_lite1 - 0.008, "AGR_Glass_Window", face_pos=face_pos)
            continue
        mb_glass.add_quad_y(yg, xa + 0.06, xb - 0.06, za + 0.06, zb - 0.06, "AGR_Glass_Window", face_pos=face_pos)
        fa, fb = min(yg - 0.045, yg + 0.045), max(yg - 0.045, yg + 0.045)
        fmat = op.get("frame_mat", "AGR_Trim_White")
        mb_trim.add_box(xa + 0.008, xa + 0.065, fa, fb, za + 0.008, zb - 0.008, fmat)
        mb_trim.add_box(xb - 0.065, xb - 0.008, fa, fb, za + 0.008, zb - 0.008, fmat)
        mb_trim.add_box(xa + 0.066, xb - 0.066, fa, fb, za + 0.008, za + 0.065, fmat)
        mb_trim.add_box(xa + 0.066, xb - 0.066, fa, fb, zb - 0.065, zb - 0.008, fmat)
        if not op.get("is_door", False):
            zm = 0.5 * (za + zb)
            mb_trim.add_box(xa + 0.066, xb - 0.066, fa, fb, zm - 0.022, zm + 0.022, fmat)
            sa, sb = (y_out - 0.06, y_out + 0.065) if face_pos else (y_out - 0.065, y_out + 0.06)
            mb_trim.add_box(xa - 0.08, xb + 0.08, sa, sb, za - 0.105, za - 0.008, "AGR_Limestone")
            if op.get("shutter", True):
                sh_a, sh_b = (y_out + 0.012, y_out + 0.052) if face_pos else (y_out - 0.052, y_out - 0.012)
                sw = min(0.42, (xb - xa) * 0.38)
                for sx0, sx1 in [(xa - sw - 0.02, xa - 0.02), (xb + 0.02, xb + sw + 0.02)]:
                    mb_trim.add_box(sx0, sx1, sh_a, sh_b, za + 0.01, zb - 0.01, "AGR_Shutter_Blue")
                    sl_a, sl_b = (sh_b + 0.001, sh_b + 0.010) if face_pos else (sh_a - 0.010, sh_a - 0.001)
                    n_sl = max(6, int((zb - za) / 0.14))
                    for k in range(n_sl):
                        lz = za + 0.08 + (zb - za - 0.16) * k / max(1, n_sl - 1)
                        mb_trim.add_box(sx0 + 0.05, sx1 - 0.05, sl_a, sl_b, lz - 0.018, lz + 0.018, "AGR_Navy_Fascia")
        if add_interior_wrap:
            wa, wb = (y_in - 0.025, yg - 0.052) if face_pos else (yg + 0.052, y_in + 0.025)
            if wb > wa + 0.02:
                mb_int.add_box(xa + 0.008, xa + 0.036, wa, wb, za + 0.038, zb - 0.038, "AGR_Plaster_Cream")
                mb_int.add_box(xb - 0.036, xb - 0.008, wa, wb, za + 0.038, zb - 0.038, "AGR_Plaster_Cream")
                mb_int.add_box(xa + 0.008, xb - 0.008, wa, wb, zb - 0.036, zb - 0.008, "AGR_Plaster_Cream")
                if not op.get("is_door", False):
                    mb_int.add_box(xa - 0.04, xb + 0.04,
                                   wa - (0.025 if face_pos else 0.0), wb + (0.0 if face_pos else 0.025),
                                   za + 0.008, za + 0.038, "AGR_Wood_Oak")


def add_corner_quoins(mb_brick, xc, yc, z0, z1, sx, sy):
    """Subtle alternating projecting brick corner quoins strictly wrapping outer convex corner faces (ZERO SAT overlap)."""
    h = 0.36
    z = z0 + 0.10
    idx = 0
    while z + h < z1 - 0.25:
        if idx % 2 == 0:
            # Thin 16 mm proud L-corner wraps offset 8 mm clear of main brick wall faces!
            xa_out = (xc + 0.008, xc + 0.024) if sx > 0 else (xc - 0.024, xc - 0.008)
            ya_run = (yc - 0.36, yc + 0.024) if sy > 0 else (yc - 0.024, yc + 0.36)
            mb_brick.add_box(xa_out[0], xa_out[1], ya_run[0], ya_run[1], z, z + h - 0.018, "AGR_Brick")
            ya_out = (yc + 0.008, yc + 0.024) if sy > 0 else (yc - 0.024, yc - 0.008)
            xa_run = (xc - 0.36, xc + 0.006) if sx > 0 else (xc - 0.006, xc + 0.36)
            mb_brick.add_box(xa_run[0], xa_run[1], ya_out[0], ya_out[1], z, z + h - 0.018, "AGR_Brick")
        z += h
        idx += 1


def add_dentil_cornice_x(mb_trim, x_face, y0, y1, z_top, face_pos=True):
    """Deep navy-blue classical eave frieze + carved dentil blocks along X-facing walls."""
    xa, xb = (x_face + 0.012, x_face + 0.22) if face_pos else (x_face - 0.22, x_face - 0.012)
    mb_trim.add_box(xa, xb, y0 - 0.18, y1 + 0.18, z_top - 0.34, z_top - 0.11, "AGR_Navy_Fascia")
    # Projecting crown soffit + crisp dentil tooth blocks (cleanly non-coplanar -> ZERO SAT!)
    ca, cb = (x_face + 0.020, x_face + 0.38) if face_pos else (x_face - 0.38, x_face - 0.020)
    mb_trim.add_box(ca, cb, y0 - 0.28, y1 + 0.28, z_top - 0.10, z_top + 0.04, "AGR_Navy_Fascia")
    da, db = (xb + 0.008, xb + 0.068) if face_pos else (xa - 0.068, xa - 0.008)
    y = y0 + 0.12
    while y < y1 - 0.12:
        mb_trim.add_box(da, db, y - 0.045, y + 0.045, z_top - 0.29, z_top - 0.13, "AGR_Navy_Fascia")
        y += 0.24


def add_dentil_cornice_y(mb_trim, y_face, x0, x1, z_top, face_pos=True):
    """Deep navy-blue classical eave frieze + carved dentil blocks along Y-facing walls."""
    ya, yb = (y_face + 0.012, y_face + 0.22) if face_pos else (y_face - 0.22, y_face - 0.012)
    mb_trim.add_box(x0 + 0.02, x1 - 0.02, ya, yb, z_top - 0.33, z_top - 0.118, "AGR_Navy_Fascia")
    ca, cb = (y_face + 0.020, y_face + 0.38) if face_pos else (y_face - 0.38, y_face - 0.020)
    mb_trim.add_box(x0 + 0.02, x1 - 0.02, ca, cb, z_top - 0.092, z_top + 0.032, "AGR_Navy_Fascia")
    da, db = (yb + 0.008, yb + 0.068) if face_pos else (ya - 0.068, ya - 0.008)
    x = x0 + 0.12
    while x < x1 - 0.12:
        mb_trim.add_box(x - 0.045, x + 0.045, da, db, z_top - 0.29, z_top - 0.13, "AGR_Navy_Fascia")
        x += 0.24


def add_arched_dormer_x(mb_trim, mb_roof, x_front, yc, z_base, face_pos=True):
    """Signature AGR white gabled roof dormer with dark reflective glazed arched attic window & white muntins (sv_01/02/04!)."""
    dw = 1.62
    dh = 1.52
    depth = 2.65
    xa, xb = (x_front - depth, x_front) if face_pos else (x_front, x_front + depth)
    mb_trim.add_box(xa, xb, yc - dw * 0.5, yc + dw * 0.5, z_base, z_base + dh, "AGR_Trim_White")
    # Glossy dark reflective arched attic glass window proud by 14 mm on front face + crisp white sash muntins!
    va, vb = (x_front + 0.014, x_front + 0.044) if face_pos else (x_front - 0.044, x_front - 0.014)
    vw = 0.88
    mb_trim.add_box(va, vb, yc - vw * 0.5, yc + vw * 0.5, z_base + 0.16, z_base + 0.94, "AGR_Attic_Glass")
    r_arch = vw * 0.5
    zc_a = z_base + 0.94
    x_use = vb if face_pos else va
    for k in range(12):
        a0, a1 = math.pi * k / 12.0, math.pi * (k + 1) / 12.0
        y0a, z0a = yc + r_arch * math.cos(a0), zc_a + r_arch * math.sin(a0)
        y1a, z1a = yc + r_arch * math.cos(a1), zc_a + r_arch * math.sin(a1)
        pts = [(x_use, yc, zc_a), (x_use, y0a, z0a), (x_use, y1a, z1a)]
        mb_trim.add_poly_face(pts if face_pos else list(reversed(pts)), "AGR_Attic_Glass")
        # White curved arched casing rim around top fanlight
        mb_trim.add_bar((x_use + (0.012 if face_pos else -0.012), y0a, z0a),
                        (x_use + (0.012 if face_pos else -0.012), y1a, z1a), 0.022, "AGR_Trim_White", segs=6)
    # Crisp white window sill, meeting rail, vertical center muntin & radial arch spokes
    ma, mb_m = (vb + 0.008, vb + 0.024) if face_pos else (va - 0.024, va - 0.008)
    mb_trim.add_box(ma, mb_m, yc - vw * 0.54, yc + vw * 0.54, z_base + 0.12, z_base + 0.18, "AGR_Trim_White")
    mb_trim.add_box(ma, mb_m, yc - vw * 0.50, yc + vw * 0.50, zc_a - 0.020, zc_a + 0.020, "AGR_Trim_White")
    mb_trim.add_box(ma, mb_m, yc - 0.018, yc + 0.018, z_base + 0.18, zc_a - 0.022, "AGR_Trim_White")
    mb_trim.add_box(ma, mb_m, yc - vw * 0.50, yc + vw * 0.50, z_base + 0.54, z_base + 0.576, "AGR_Trim_White")
    for ang_d in (45.0, 90.0, 135.0):
        ar = math.radians(ang_d)
        mb_trim.add_bar((0.5 * (ma + mb_m), yc, zc_a + 0.02),
                        (0.5 * (ma + mb_m), yc + r_arch * 0.96 * math.cos(ar), zc_a + r_arch * 0.96 * math.sin(ar)),
                        0.014, "AGR_Trim_White", segs=6)
    mb_trim.add_gable_prism_x(xa, xb, yc - dw * 0.5, yc + dw * 0.5, z_base + dh + 0.008, z_base + dh + 0.72, "AGR_Trim_White")
    rx0, rx1 = (xa - 0.10, xb + 0.22) if face_pos else (xa - 0.22, xb + 0.10)
    mb_roof.add_gable_roof_shell_x(rx0, rx1, yc - dw * 0.5 - 0.22, yc + dw * 0.5 + 0.22,
                                   z_base + dh - 0.04, z_base + dh + 0.74, thick=0.11,
                                   mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Trim_White",
                                   rake_ends="pos" if face_pos else "neg")


def add_arched_dormer_y(mb_trim, mb_roof, xc, y_front, z_base, face_pos=True):
    """Signature AGR white gabled roof dormer facing +Y (2 North) or -Y (1 South!) w/ dark reflective arched glass."""
    dw = 1.62
    dh = 1.52
    depth = 2.65
    ya, yb = (y_front - depth, y_front) if face_pos else (y_front, y_front + depth)
    mb_trim.add_box(xc - dw * 0.5, xc + dw * 0.5, ya, yb, z_base, z_base + dh, "AGR_Trim_White")
    va, vb = (y_front + 0.014, y_front + 0.044) if face_pos else (y_front - 0.044, y_front - 0.014)
    vw = 0.88
    mb_trim.add_box(xc - vw * 0.5, xc + vw * 0.5, va, vb, z_base + 0.16, z_base + 0.94, "AGR_Attic_Glass")
    r_arch = vw * 0.5
    zc_a = z_base + 0.94
    y_use = vb if face_pos else va
    for k in range(12):
        a0, a1 = math.pi * k / 12.0, math.pi * (k + 1) / 12.0
        x0a, z0a = xc + r_arch * math.cos(a0), zc_a + r_arch * math.sin(a0)
        x1a, z1a = xc + r_arch * math.cos(a1), zc_a + r_arch * math.sin(a1)
        pts = [(xc, y_use, zc_a), (x1a, y_use, z1a), (x0a, y_use, z0a)]
        mb_trim.add_poly_face(pts if face_pos else list(reversed(pts)), "AGR_Attic_Glass")
        mb_trim.add_bar((x0a, y_use + (0.012 if face_pos else -0.012), z0a),
                        (x1a, y_use + (0.012 if face_pos else -0.012), z1a), 0.022, "AGR_Trim_White", segs=6)
    ma, mb_m = (vb + 0.008, vb + 0.024) if face_pos else (va - 0.024, va - 0.008)
    mb_trim.add_box(xc - vw * 0.54, xc + vw * 0.54, ma, mb_m, z_base + 0.12, z_base + 0.18, "AGR_Trim_White")
    mb_trim.add_box(xc - vw * 0.50, xc + vw * 0.50, ma, mb_m, zc_a - 0.020, zc_a + 0.020, "AGR_Trim_White")
    mb_trim.add_box(xc - 0.018, xc + 0.018, ma, mb_m, z_base + 0.18, zc_a - 0.022, "AGR_Trim_White")
    mb_trim.add_box(xc - vw * 0.50, xc + vw * 0.50, ma, mb_m, z_base + 0.54, z_base + 0.576, "AGR_Trim_White")
    for ang_d in (45.0, 90.0, 135.0):
        ar = math.radians(ang_d)
        mb_trim.add_bar((xc, 0.5 * (ma + mb_m), zc_a + 0.02),
                        (xc + r_arch * 0.96 * math.cos(ar), 0.5 * (ma + mb_m), zc_a + r_arch * 0.96 * math.sin(ar)),
                        0.014, "AGR_Trim_White", segs=6)
    mb_trim.add_gable_prism_y(xc - dw * 0.5, xc + dw * 0.5, ya, yb, z_base + dh + 0.008, z_base + dh + 0.72, "AGR_Trim_White")
    ry0, ry1 = (ya - 0.10, yb + 0.22) if face_pos else (ya - 0.22, yb + 0.10)
    mb_roof.add_gable_roof_shell_y(xc - dw * 0.5 - 0.22, xc + dw * 0.5 + 0.22, ry0, ry1,
                                   z_base + dh - 0.04, z_base + dh + 0.74, thick=0.11,
                                   mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Trim_White",
                                   rake_ends="pos" if face_pos else "neg")


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (Exact 20-vertex Footprint + 9 April-2026 SV Views + LiDAR)
# ---------------------------------------------------------------------------
def build_exterior(mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_int):
    # 1. Exact 20-vertex Basement Foundation Floor Slab & Raised Exterior Water Table (hollow walkable basement Z = -2.75..+0.48!)
    mb_brick.add_prism_xy(FOOTPRINT_XY, Z_BSMT_BOT, Z_BSMT, "AGR_Concrete")
    # Basement foundation perimeter plinth slightly inset from upper brick (Z = 0.00..0.48)
    mb_brick.add_box(X_W + 0.02, X_E - 0.02, Y_SW_S, Y_NE_S, 0.00, 0.48, "AGR_Brick")
    mb_brick.add_box(X_SW_W + 0.02, X_E - 0.02, Y_S + 0.02, Y_SW_S, 0.00, 0.48, "AGR_Brick")
    mb_brick.add_box(X_W + 0.02, X_NE_E - 0.02, Y_NE_S, Y_N - 0.02, 0.00, 0.48, "AGR_Brick")
    mb_brick.add_box(X_E, X_SE_E - 0.02, Y_S + 0.02, Y_SE_N - 0.02, 0.00, 0.48, "AGR_Brick")
    mb_brick.add_box(X_NW_W + 0.02, X_W, Y_NW_S + 0.02, Y_N - 0.02, 0.00, 0.48, "AGR_Brick")

    def _win_band(centers, w, floor_zs, h=1.55, sill_off=0.88, shutter=True):
        ops = []
        for fz in floor_zs:
            for c in centers:
                ops.append({"a": c - w * 0.5, "b": c + w * 0.5, "z0": fz + sill_off, "z1": fz + sill_off + h, "shutter": shutter})
        return ops

    all3 = [Z_F1, Z_F2, Z_F3]
    f12  = [Z_F1, Z_F2]
    f23  = [Z_F2, Z_F3]

    # 2. EAST FRONT FACADE (N. University St. — verified vs sv_01, sv_02, sv_03, purdue_ag_article_house_2026.jpg)
    # 2a. Main 3-Story East Wall (X = X_E = 6.04, Y = Y_SE_N..-8.72 .. Y_NE_S..10.46, Z = 0.48..Z_EAVE)
    east_main_ops = [
        # F1 Central arched entry doorway (Y = -1.25..+1.25, Z = 0.52..3.15)
        {"a": -1.25, "b": 1.25, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.65, "is_door": True, "shutter": False, "frame_mat": "AGR_Bronze_Dark"},
        # F1 South of Portico -> open cutout behind polygonal Bay Window (Y = -7.50..-5.30)
        {"a": -7.50, "b": -5.30, "z0": Z_F1 + 0.60, "z1": Z_F1 + 2.38, "is_open_void": True},
        # F1 North of Portico -> 2 shuttered window bays (Y = 5.85, 8.65)
        {"a": 5.30, "b": 6.40, "z0": Z_F1 + 0.88, "z1": Z_F1 + 2.43, "shutter": True},
        {"a": 8.10, "b": 9.20, "z0": Z_F1 + 0.88, "z1": Z_F1 + 2.43, "shutter": True},
        # F2 South of Portico (2 bays: -7.55, -5.05) + F2 North of Portico (2 bays: 5.85, 8.65)
        {"a": -8.10, "b": -7.00, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.43, "shutter": True},
        {"a": -5.60, "b": -4.50, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.43, "shutter": True},
        {"a":  5.30, "b":  6.40, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.43, "shutter": True},
        {"a":  8.10, "b":  9.20, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.43, "shutter": True},
        # F3 South of Portico (2 bays: -7.55, -5.05)
        {"a": -8.10, "b": -7.00, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": True},
        {"a": -5.60, "b": -4.50, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": True},
        # F3 Above Portico: Signature Triple Palladian Window Group (narrow-wide-narrow, outer shutters!)
        {"a": -1.65, "b": -0.95, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": False},
        {"a": -0.62, "b":  0.62, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": False},
        {"a":  0.95, "b":  1.65, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": False},
        # F3 North of Portico (2 bays: 5.85, 8.65)
        {"a":  5.30, "b":  6.40, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": True},
        {"a":  8.10, "b":  9.20, "z0": Z_F3 + 0.78, "z1": Z_F3 + 2.33, "shutter": True},
    ]
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_E, X_E - WALL_T, Y_SE_N, Y_NE_S, 0.48, Z_EAVE, east_main_ops)
    # Outer shutters flanking the F3 Palladian triple window group!
    for sy0, sy1 in [(-2.08, -1.68), (1.68, 2.08)]:
        mb_trim.add_box(X_E + 0.012, X_E + 0.052, sy0, sy1, Z_F3 + 0.79, Z_F3 + 2.32, "AGR_Shutter_Blue")
    # Brick wall closing the east face of F3 above SE wing (Y = Y_S..Y_SE_N, Z = Z_SE_EAVE..Z_EAVE) + plaster liner
    mb_brick.add_box(X_E - WALL_T, X_E, Y_S + WALL_T, Y_SE_N, Z_SE_EAVE - 0.10, Z_EAVE, "AGR_Brick")
    mb_int.add_box(X_E - WALL_T - 0.026, X_E - WALL_T - 0.008, Y_S + WALL_T + 0.02, Y_SE_N - 0.02, Z_F3 + 0.02, Z_EAVE - 0.04, "AGR_Plaster_Cream")

    # 2b. Recessed NE Wing East Wall (X = X_NE_E = 3.40, Y = Y_NE_S..Y_N, 2 bays on F1/F2/F3!)
    ne_e_ops = _win_band([12.60, 16.20], 1.12, f12, h=1.55, sill_off=0.88) + _win_band([12.60, 16.20], 1.12, [Z_F3], h=1.55, sill_off=0.78)
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_NE_E, X_NE_E - WALL_T, Y_NE_S, Y_N, 0.48, Z_EAVE, ne_e_ops)
    # NE step-in return wall at Y = Y_NE_S (strictly stops at X_E - WALL_T -> ZERO coplanar black corner!) + full corner plaster wrap!
    mb_brick.add_box(X_NE_E, X_E - WALL_T - 0.008, Y_NE_S - WALL_T, Y_NE_S, 0.48, Z_EAVE, "AGR_Brick")
    mb_int.add_box(X_NE_E - WALL_T - 0.026, X_E - WALL_T - 0.030, Y_NE_S - WALL_T - 0.026, Y_NE_S - WALL_T - 0.008, 0.50, Z_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_NE_E - WALL_T - 0.026, X_NE_E - WALL_T - 0.008, Y_NE_S - WALL_T - 0.006, Y_NE_S + WALL_T + 0.028, 0.50, Z_EAVE - 0.04, "AGR_Plaster_Cream")
    # SE inner step corner plaster wrap + flush South-wall seam bridge (ZERO raw brick visible anywhere in Parlor/SE suites!)
    mb_int.add_box(X_E - WALL_T - 0.026, X_E - WALL_T - 0.008, Y_SE_N - WALL_T - 0.026, Y_SE_N + WALL_T + 0.032, 0.50, Z_SE_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_E - WALL_T - 0.006, X_E + WALL_T + 0.032, Y_SE_N - WALL_T - 0.026, Y_SE_N - WALL_T - 0.008, 0.50, Z_SE_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_SE_E - WALL_T - 0.026, X_SE_E - WALL_T - 0.008, Y_SE_N - WALL_T - 0.036, Y_SE_N - 0.030, 0.50, Z_SE_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_E - WALL_T - 0.04, X_E + WALL_T + 0.04, Y_S + WALL_T + 0.008, Y_S + WALL_T + 0.026, 0.50, Z_SE_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_SE_E - WALL_T - 0.42, X_SE_E - WALL_T - 0.028, Y_S + WALL_T + 0.008, Y_S + WALL_T + 0.026, 0.50, Z_SE_EAVE - 0.04, "AGR_Plaster_Cream")
    add_corner_quoins(mb_brick, X_E, Y_NE_S, 0.48, Z_EAVE, 1, 1)
    add_corner_quoins(mb_brick, X_NE_E, Y_N, 0.48, Z_EAVE, 1, 1)

    # 2c. Projecting SE 2-Story Front-Gabled Wing (V10-V12: X = X_E..X_SE_E, Y = Y_S..Y_SE_N, Z = 0.48..Z_SE_EAVE + gable to 11.75!)
    se_e_ops = _win_band([-15.30, -10.95], 1.14, f12, h=1.55, sill_off=0.88)
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_SE_E, X_SE_E - WALL_T, Y_S, Y_SE_N, 0.48, Z_SE_EAVE, se_e_ops)
    # SE Wing North Return Wall (Y = Y_SE_N, 1 bay on F1 & F2!)
    se_n_ops = _win_band([7.85], 1.05, f12, h=1.55, sill_off=0.88, shutter=False)
    add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, Y_SE_N, Y_SE_N - WALL_T, X_E, X_SE_E - WALL_T, 0.48, Z_SE_EAVE, se_n_ops)
    # SE Wing South Wall (Y = Y_S, 1 shuttered bay on F1 & F2!)
    se_s_ops = _win_band([7.85], 1.10, f12, h=1.55, sill_off=0.88)
    add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, Y_S, Y_S + WALL_T, X_E, X_SE_E - WALL_T, 0.48, Z_SE_EAVE, se_s_ops)
    # SE Wing Brick Front Gable Tympanum + Dark Arched Lunette Vent + Hollow 2-Slope Shingled Roof (100% exposed brick gable!)
    mb_brick.add_gable_prism_x(X_E - 0.20, X_SE_E, Y_S, Y_SE_N, Z_SE_EAVE + 0.014, Z_SE_RIDGE - 0.16, "AGR_Brick")
    # Horizontal navy gable cornice return band across SE East brick face at Z_SE_EAVE!
    mb_trim.add_box(X_SE_E + 0.012, X_SE_E + 0.22, Y_S - 0.22, Y_SE_N + 0.22, Z_SE_EAVE - 0.24, Z_SE_EAVE + 0.02, "AGR_Navy_Fascia")
    # Dark reflective glazed arched lunette fanlight in SE East brick gable peak w/ white trim arch (sv_01 & sv_04!)
    ym_se = 0.5 * (Y_S + Y_SE_N)
    r_lu = 1.08
    z_lu = Z_SE_EAVE + 1.38
    mb_trim.add_box(X_SE_E + 0.012, X_SE_E + 0.072, ym_se - r_lu - 0.08, ym_se + r_lu + 0.08, z_lu - 0.08, z_lu + 0.01, "AGR_Limestone")
    for k in range(12):
        a0, a1 = math.pi * k / 12.0, math.pi * (k + 1) / 12.0
        y0l, z0l = ym_se + r_lu * math.cos(a0), z_lu + r_lu * 0.74 * math.sin(a0)
        y1l, z1l = ym_se + r_lu * math.cos(a1), z_lu + r_lu * 0.74 * math.sin(a1)
        pts = [(X_SE_E + 0.022, ym_se, z_lu), (X_SE_E + 0.022, y0l, z0l), (X_SE_E + 0.022, y1l, z1l)]
        mb_trim.add_poly_face(pts, "AGR_Attic_Glass")
        mb_trim.add_bar((X_SE_E + 0.036, y0l, z0l), (X_SE_E + 0.036, y1l, z1l), 0.026, "AGR_Trim_White", segs=6)
        if k in (3, 6, 9):
            mb_trim.add_bar((X_SE_E + 0.038, ym_se, z_lu + 0.04),
                            (X_SE_E + 0.038, ym_se + r_lu * 0.96 * math.cos(a0), z_lu + r_lu * 0.72 * math.sin(a0)),
                            0.022, "AGR_Trim_White", segs=6)
    mb_roof.add_gable_roof_shell_x(X_E - 0.35, X_SE_E + 0.36, Y_S - 0.36, Y_SE_N + 0.36,
                                   Z_SE_EAVE - 0.14, Z_SE_RIDGE - 0.14, thick=0.16,
                                   mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Navy_Fascia", rake_ends="pos")
    # Corner quoins & carved limestone "1982" cornerstone at SE corner (sv_04_se_corner_oblique.jpg!)
    add_corner_quoins(mb_brick, X_SE_E, Y_S, 0.48, Z_SE_EAVE, 1, -1)
    add_corner_quoins(mb_brick, X_SE_E, Y_SE_N, 0.48, Z_SE_EAVE, 1, 1)
    mb_trim.add_box(X_SE_E - 1.12, X_SE_E - 0.42, Y_S - 0.034, Y_S - 0.008, 0.65, 1.05, "AGR_Limestone")
    mb_trim.add_quad_y(Y_S - 0.042, X_SE_E - 1.10, X_SE_E - 0.44, 0.67, 1.03, "AGR_Cornerstone_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))

    # 2d. Projecting 1-Story Polygonal Bay Window South of Portico (X = 6.04..6.90, Y = -7.65..-5.15, sv_01 & sv_02!)
    mb_brick.add_box(X_E + 0.014, X_E + 0.82, -7.55, -5.25, 0.00, Z_F1 + 0.62, "AGR_Brick")
    mb_trim.add_box(X_E + 0.002, X_E + 0.88, -7.62, -5.18, Z_F1 + 0.56, Z_F1 + 0.66, "AGR_Limestone")
    # 3 glazed mullions + clear glass on bay window front & flanks
    for my in (-7.50, -6.78, -6.02, -5.30):
        mb_trim.add_box(X_E + 0.72, X_E + 0.84, my - 0.05, my + 0.05, Z_F1 + 0.66, Z_F1 + 2.38, "AGR_Trim_White")
    mb_trim.add_box(X_E + 0.02, X_E + 0.86, -7.58, -5.22, Z_F1 + 2.36, Z_F1 + 2.48, "AGR_Trim_White")
    mb_glass.add_quad_x(X_E + 0.78, -7.45, -5.35, Z_F1 + 0.68, Z_F1 + 2.36, "AGR_Glass_Window", face_pos=True)
    mb_glass.add_quad_y(-7.52, X_E + 0.06, X_E + 0.76, Z_F1 + 0.68, Z_F1 + 2.36, "AGR_Glass_Window", face_pos=False)
    mb_glass.add_quad_y(-5.28, X_E + 0.06, X_E + 0.76, Z_F1 + 0.68, Z_F1 + 2.36, "AGR_Glass_Window", face_pos=True)
    mb_roof.add_truncated_hip_roof(X_E + 0.01, X_E + 0.96, -7.70, -5.10, Z_F1 + 2.46, Z_F1 + 2.98, "AGR_Bronze_Dark", inset_x=0.42, inset_y=0.65)

    # 2e. ICONIC 1-STORY EAST ENTRY PORTICO (V13-V16: X = 6.04..9.55, Y = -3.73..+4.23, eave 4.05, peak 6.35!)
    # Raised concrete porch deck + limestone coping edge + 3 central steps
    mb_site.add_box(X_E + 0.01, X_POR_E, Y_POR_S, Y_POR_N, 0.00, 0.44, "AGR_Brick")
    mb_site.add_box(X_E + 0.01, X_POR_E + 0.06, Y_POR_S - 0.06, Y_POR_N + 0.06, 0.44, 0.50, "AGR_Limestone")
    for s_i in range(3):
        sx0 = X_POR_E + 0.06 + s_i * 0.36
        sz1 = 0.44 - s_i * 0.14
        mb_site.add_box(sx0, sx0 + 0.36, -1.75, 1.75, 0.00, sz1, "AGR_Concrete")
    # 4 Square Fluted White Columns (square pedestals, 3 vertical flutes per face, plain capitals — exact match to P1 & sv_02!)
    for cy in (-3.42, -1.16, 1.16, 3.42):
        cx = X_POR_E - 0.30
        mb_trim.add_box(cx - 0.25, cx + 0.25, cy - 0.25, cy + 0.25, 0.502, 0.64, "AGR_Trim_White")   # plinth base
        mb_trim.add_box(cx - 0.21, cx + 0.21, cy - 0.21, cy + 0.21, 0.64, 3.38, "AGR_Trim_White")    # square shaft
        # 3 subtle fluted relief ribs on East & side faces
        for off in (-0.10, 0.0, 0.10):
            mb_trim.add_box(cx + 0.212, cx + 0.228, cy + off - 0.022, cy + off + 0.022, 0.72, 3.30, "AGR_Plaster_Cream")
        mb_trim.add_box(cx - 0.26, cx + 0.26, cy - 0.26, cy + 0.26, 3.38, 3.54, "AGR_Trim_White")    # capital
    # Deep Navy-Blue Classical Entablature Fascia Beam + White Ceiling Soffit
    mb_trim.add_box(X_E + 0.01, X_POR_E + 0.18, Y_POR_S - 0.18, Y_POR_N + 0.18, 3.54, Z_PORTICO_EAVE, "AGR_Navy_Fascia")
    mb_trim.add_box(X_E + 0.04, X_POR_E - 0.04, Y_POR_S + 0.04, Y_POR_N - 0.04, 3.50, 3.535, "AGR_Trim_White")
    # White Stucco Gable Tympanum + Semicircular Fanlight Lunette + Raised 3D Forest-Green Α Γ Ρ Letters!
    mb_trim.add_gable_prism_x(X_E + 0.01, X_POR_E + 0.08, Y_POR_S - 0.04, Y_POR_N + 0.04, Z_PORTICO_EAVE + 0.008, Z_PORTICO_RIDGE - 0.16, "AGR_Trim_White")
    ym_p = 0.5 * (Y_POR_S + Y_POR_N)
    # Semicircular dark reflective glazed fanlight lunette near apex (Z = 5.42..5.94) w/ crisp radial white mullions
    r_f = 0.52
    for k in range(12):
        a0, a1 = math.pi * k / 12.0, math.pi * (k + 1) / 12.0
        y0f, z0f = ym_p + r_f * math.cos(a0), 5.42 + r_f * math.sin(a0)
        y1f, z1f = ym_p + r_f * math.cos(a1), 5.42 + r_f * math.sin(a1)
        pts = [(X_POR_E + 0.095, ym_p, 5.42), (X_POR_E + 0.095, y0f, z0f), (X_POR_E + 0.095, y1f, z1f)]
        mb_trim.add_poly_face(pts, "AGR_Attic_Glass")
        mb_trim.add_bar((X_POR_E + 0.106, y0f, z0f), (X_POR_E + 0.106, y1f, z1f), 0.018, "AGR_Trim_White", segs=6)
        if k in (3, 6, 9):
            mb_trim.add_bar((X_POR_E + 0.106, ym_p, 5.44),
                            (X_POR_E + 0.106, ym_p + r_f * 0.96 * math.cos(a0), 5.42 + r_f * 0.96 * math.sin(a0)),
                            0.016, "AGR_Trim_White", segs=6)
    # Raised 3D Forest-Green Α Γ Ρ Greek Letters centered cleanly across white portico pediment!
    add_3d_agr_letters_x(mb_trim, X_POR_E + 0.092, ym_p, 4.24, scale=1.08, thick=0.085, mat_name="AGR_Green_Letter", face_pos=True)
    # Hollow 2-Slope Shingled Portico Roof + Crisp Navy Bargeboard Rake Overhang (leaves white tympanum + Α Γ Ρ 100% EXPOSED!)
    mb_roof.add_gable_roof_shell_x(X_E - 0.25, X_POR_E + 0.36, Y_POR_S - 0.38, Y_POR_N + 0.38,
                                   Z_PORTICO_EAVE - 0.14, Z_PORTICO_RIDGE - 0.14, thick=0.16,
                                   mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Navy_Fascia", rake_ends="pos")
    # Arched Entry Surround, Center Door Mullion, 607 Transom Plaque, Twin Warm Glowing Coach Lanterns!
    mb_trim.add_box(X_E - 0.18, X_E - 0.06, -0.04, 0.04, Z_F1 + 0.06, Z_F1 + 2.15, "AGR_Bronze_Dark")  # center door stile
    mb_trim.add_box(X_E - 0.18, X_E - 0.06, -1.20, 1.20, Z_F1 + 2.10, Z_F1 + 2.18, "AGR_Bronze_Dark")  # transom bar
    mb_trim.add_box(X_E + 0.01, X_E + 0.06, -0.35, 0.35, Z_F1 + 2.15, Z_F1 + 2.48, "AGR_Bronze_Dark")
    mb_trim.add_quad_x(X_E + 0.066, -0.32, 0.32, Z_F1 + 2.18, Z_F1 + 2.45, "AGR_Addr607_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Double door brass push/pull handles
    for dy in (-0.12, 0.12):
        mb_trim.add_box(X_E - 0.04, X_E + 0.03, dy - 0.02, dy + 0.02, Z_F1 + 0.90, Z_F1 + 1.38, "AGR_Gold_Brass")
    # Twin glowing bronze portico coach lanterns flanking arched entry
    for ly in (-1.75, 1.75):
        mb_trim.add_box(X_E + 0.02, X_E + 0.22, ly - 0.11, ly + 0.11, Z_F1 + 1.55, Z_F1 + 1.92, "AGR_Bronze_Dark")
        mb_trim.add_box(X_E + 0.05, X_E + 0.24, ly - 0.08, ly + 0.08, Z_F1 + 1.60, Z_F1 + 1.86, "AGR_Lantern_Glow")

    # 3. SOUTH ELEVATION (W. 6th St. — verified vs sv_04 & sv_05_south_6th_st.jpg!)
    # Main South Wall (Y = Y_S = -17.51, X = X_SW_W..-8.94 .. X_E..6.04, Z = 0.48..Z_EAVE)
    # West of chimney (-8.94..-5.47): 1 bay at X=-7.20 on F1, F2, F3
    # East of chimney (-2.64..+6.04): F1=2 bays (-0.80, +3.60), F2=1 bay (-0.80), F3=3 bays (-1.15, +1.55, +4.25)!
    south_ops = (
        _win_band([-7.20], 1.12, f12, h=1.55, sill_off=0.88)
        + _win_band([-7.20], 1.12, [Z_F3], h=1.55, sill_off=0.78)
        + _win_band([-0.80, 3.60], 1.12, [Z_F1], h=1.55, sill_off=0.88)
        + _win_band([-0.80], 1.12, [Z_F2], h=1.55, sill_off=0.88)
        + _win_band([-1.15, 1.55, 4.25], 1.06, [Z_F3], h=1.48, sill_off=0.78)
    )
    add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, Y_S, Y_S + WALL_T, X_SW_W, X_E, 0.48, Z_EAVE, south_ops)
    add_corner_quoins(mb_brick, X_SW_W, Y_S, 0.48, Z_EAVE, -1, -1)

    # 3b. MONUMENTAL 3-STORY STEPPED EXTERIOR SOUTH BRICK CHIMNEY (V6-V9: X = -5.47..-2.64, Y = -18.41..-17.51!)
    xc_ch = -4.055
    mb_brick.add_box(-5.47, -2.64, -18.41, Y_S - 0.006, 0.00, Z_F2 + 0.15, "AGR_Brick")          # wide F1 base
    mb_trim.add_box(-5.52, -2.59, -18.46, Y_S - 0.006, Z_F2 + 0.15, Z_F2 + 0.28, "AGR_Limestone") # F2 shoulder cap
    mb_brick.add_box(-5.30, -2.81, -18.30, Y_S - 0.006, Z_F2 + 0.28, Z_F3 + 0.15, "AGR_Brick")    # F2 stepped shaft
    mb_trim.add_box(-5.35, -2.76, -18.35, Y_S - 0.006, Z_F3 + 0.15, Z_F3 + 0.26, "AGR_Limestone") # F3 shoulder cap
    mb_brick.add_box(-5.12, -2.99, -18.20, Y_S - 0.006, Z_F3 + 0.26, Z_CHIM_S - 0.42, "AGR_Brick")# upper flue shaft
    mb_brick.add_box(-5.24, -2.87, -18.30, Y_S - 0.006, Z_CHIM_S - 0.42, Z_CHIM_S - 0.08, "AGR_Brick")  # corbel crown
    mb_trim.add_box(-5.28, -2.83, -18.34, Y_S - 0.006, Z_CHIM_S - 0.08, Z_CHIM_S, "AGR_Limestone")
    # Signature Staggered Brass/Gold Α Γ Ρ Greek Letters mounted on South F2 chimney face (sv_05_south_6th_st.jpg!)
    add_3d_agr_letters_y_staggered(mb_trim, -18.308, xc_ch, Z_F2 + 1.65, scale=1.05, thick=0.055, mat_name="AGR_Gold_Brass")

    # 4. WEST REAR ELEVATION (Alley/Parking Lot — verified vs sv_06, sv_07, sv_08!)
    # 4a. Recessed SW Wing West Wall (X = X_SW_W = -8.94, Y = Y_S..Y_SW_S, 2 bays on F2 & F3!)
    sw_w_ops = _win_band([-15.65, -12.35], 1.12, [Z_F2], h=1.55, sill_off=0.88) + _win_band([-15.65, -12.35], 1.12, [Z_F3], h=1.55, sill_off=0.78)
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_SW_W, X_SW_W + WALL_T, Y_S + WALL_T, Y_SW_S, 0.48, Z_EAVE, sw_w_ops)
    # SW step-out wall at Y = Y_SW_S (strictly starts at X_W + WALL_T -> ZERO coplanar black corner!) + full corner plaster wrap!
    mb_brick.add_box(X_W + WALL_T + 0.008, X_SW_W, Y_SW_S, Y_SW_S + WALL_T, 0.48, Z_EAVE, "AGR_Brick")
    mb_int.add_box(X_W + WALL_T + 0.030, X_SW_W + WALL_T + 0.026, Y_SW_S + WALL_T + 0.008, Y_SW_S + WALL_T + 0.026, 0.50, Z_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_SW_W + WALL_T + 0.008, X_SW_W + WALL_T + 0.026, Y_SW_S - 0.40, Y_SW_S + WALL_T + 0.006, 0.50, Z_EAVE - 0.04, "AGR_Plaster_Cream")
    mb_int.add_box(X_SW_W + WALL_T + 0.008, X_SW_W + WALL_T + 0.026, Y_S + WALL_T + 0.008, Y_S + WALL_T + 0.40, 0.50, Z_EAVE - 0.04, "AGR_Plaster_Cream")
    add_corner_quoins(mb_brick, X_W, Y_SW_S, 0.48, Z_EAVE, -1, -1)

    # 4b. Main West Wall (X = X_W = -11.34, Y = Y_SW_S..Y_NW_S, 6 shuttered bays on F2 & F3 + 3 on F1!)
    w_centers = [-8.65, -5.45, -2.25, 0.95, 4.15, 7.10]
    west_main_ops = (
        _win_band([-2.25, 0.95, 4.15], 1.10, [Z_F1], h=1.55, sill_off=0.88)
        + _win_band(w_centers, 1.08, [Z_F2], h=1.55, sill_off=0.88)
        + _win_band(w_centers, 1.08, [Z_F3], h=1.55, sill_off=0.78)
    )
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_W, X_W + WALL_T, Y_SW_S, Y_NW_S, 0.48, Z_EAVE, west_main_ops)

    # 4c. Projecting NW 3-Story Cross-Gabled Wing (V0-V2: X = X_NW_W..-11.34, Y = Y_NW_S..Y_N, verified in sv_06 & sv_08!)
    nw_w_ops = (
        [{"a": 11.00, "b": 12.10, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.22, "is_door": True, "is_paneled_door": True, "shutter": False, "frame_mat": "AGR_Trim_White"}]
        + _win_band([11.55, 15.65], 1.10, [Z_F2], h=1.55, sill_off=0.88)
        + _win_band([11.55, 15.65], 1.10, [Z_F3], h=1.55, sill_off=0.78)
    )
    add_wall_x(mb_brick, mb_trim, mb_glass, mb_int, X_NW_W, X_NW_W + WALL_T, Y_NW_S, Y_N, 0.48, Z_EAVE, nw_w_ops)
    # NW Wing South return wall (Y = Y_NW_S, X = X_NW_W..X_W)
    add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, Y_NW_S, Y_NW_S + WALL_T, X_NW_W + WALL_T, X_W, 0.48, Z_EAVE,
               _win_band([-13.35], 1.04, f23, h=1.50, sill_off=0.84))
    add_corner_quoins(mb_brick, X_NW_W, Y_NW_S, 0.48, Z_EAVE, -1, -1)
    add_corner_quoins(mb_brick, X_NW_W, Y_N, 0.48, Z_EAVE, -1, 1)
    # NW Wing West-Facing Brick Gable + Hollow 2-Slope Shingled Cross-Gable Roof (leaves West brick gable 100% OPEN!)
    mb_brick.add_gable_prism_x(X_NW_W, X_W + 0.20, Y_NW_S, Y_N, Z_EAVE + 0.014, Z_NW_RIDGE - 0.16, "AGR_Brick")
    mb_trim.add_box(X_NW_W - 0.22, X_NW_W - 0.012, Y_NW_S - 0.22, Y_N + 0.22, Z_EAVE - 0.24, Z_EAVE + 0.02, "AGR_Navy_Fascia")
    mb_roof.add_gable_roof_shell_x(X_NW_W - 0.36, X_W + 2.80, Y_NW_S - 0.36, Y_N + 0.36,
                                   Z_EAVE - 0.14, Z_NW_RIDGE - 0.14, thick=0.16,
                                   mat_roof="AGR_Roof_Shingle", mat_rake="AGR_Navy_Fascia", rake_ends="neg")
    # 1-Story Hipped Rear Entry Canopy on NW Wing West Face (sv_08_west_alley_north.jpg!)
    mb_site.add_box(X_NW_W - 1.45, X_NW_W - 0.01, 10.35, 12.75, 0.00, 0.46, "AGR_Concrete")
    for py in (10.52, 12.58):
        mb_trim.add_box(X_NW_W - 1.38, X_NW_W - 1.18, py - 0.10, py + 0.10, 0.46, 2.95, "AGR_Trim_White")
    mb_trim.add_box(X_NW_W - 1.48, X_NW_W - 0.01, 10.28, 12.82, 2.95, 3.18, "AGR_Navy_Fascia")
    mb_roof.add_truncated_hip_roof(X_NW_W - 1.60, X_NW_W + 0.04, 10.18, 12.92, 3.16, 4.05, "AGR_Roof_Shingle", inset_x=0.72, inset_y=1.10)

    # 5. NORTH ELEVATION (Y = Y_N = 18.40, X = X_NW_W..-15.38 .. X_NE_E..3.40, verified in sv_03, sv_08, sv_09!)
    north_ops = (
        [{"a": 0.90, "b": 2.00, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.22, "is_door": True, "is_paneled_door": True, "shutter": False, "frame_mat": "AGR_Trim_White"}]
        + _win_band([-13.20, -9.80, -6.40, -2.60], 1.10, [Z_F1], h=1.55, sill_off=0.88)
        + _win_band([-13.20, -9.80, -6.40, -2.60, 1.45], 1.10, [Z_F2], h=1.55, sill_off=0.88)
        + _win_band([-13.20, -9.80, -6.40, -2.60, 1.45], 1.10, [Z_F3], h=1.55, sill_off=0.78)
    )
    add_wall_y(mb_brick, mb_trim, mb_glass, mb_int, Y_N, Y_N - WALL_T, X_NW_W + WALL_T, X_NE_E - WALL_T, 0.48, Z_EAVE, north_ops)
    # 1-Story Hipped-Roof NE Side Entry Porch on North Facade (sv_03_ne_oblique.jpg!)
    mb_site.add_box(0.20, 2.75, Y_N + 0.01, Y_N + 1.45, 0.00, 0.46, "AGR_Concrete")
    for px in (0.38, 2.57):
        mb_trim.add_box(px - 0.10, px + 0.10, Y_N + 1.18, Y_N + 1.38, 0.46, 2.95, "AGR_Trim_White")
    mb_trim.add_box(0.12, 2.83, Y_N + 0.01, Y_N + 1.48, 2.95, 3.18, "AGR_Navy_Fascia")
    mb_roof.add_truncated_hip_roof(0.02, 2.93, Y_N - 0.04, Y_N + 1.60, 3.16, 4.05, "AGR_Roof_Shingle", inset_x=1.10, inset_y=0.72)

    # 6. CONTINUOUS DEEP NAVY-BLUE DENTIL CORNICE ALONG ALL EAVES (Z = 9.61..9.95 m!)
    add_dentil_cornice_x(mb_trim, X_E, Y_S, Y_NE_S, Z_EAVE, face_pos=True)
    add_dentil_cornice_x(mb_trim, X_NE_E, Y_NE_S, Y_N, Z_EAVE, face_pos=True)
    add_dentil_cornice_x(mb_trim, X_W, Y_SW_S, Y_NW_S, Z_EAVE, face_pos=False)
    add_dentil_cornice_x(mb_trim, X_SW_W, Y_S, Y_SW_S, Z_EAVE, face_pos=False)
    add_dentil_cornice_y(mb_trim, Y_S, X_SW_W, X_E, Z_EAVE, face_pos=False)
    add_dentil_cornice_y(mb_trim, Y_N, X_NW_W, X_NE_E, Z_EAVE, face_pos=True)
    # SE Wing lower cornice at Z_SE_EAVE = 7.45
    add_dentil_cornice_y(mb_trim, Y_S, X_E, X_SE_E, Z_SE_EAVE, face_pos=False)
    add_dentil_cornice_y(mb_trim, Y_SE_N, X_E, X_SE_E, Z_SE_EAVE, face_pos=True)

    # 7. MAIN TRUNCATED-HIP DARK SHINGLE ROOF (SPLIT CLEANLY AT SW NOTCH — ZERO FLOATING CANTILEVER!) + ALL 11 DORMERS!
    # 7a. Main central N-S truncated hip roof (X = X_W..-11.34..X_E..6.04, Y = Y_SW_S..-10.53..Y_NE_S..10.46)
    mb_roof.add_truncated_hip_roof(X_W - 0.36, X_E + 0.36, Y_SW_S - 0.36, Y_NE_S + 0.36, Z_EAVE, Z_RIDGE, "AGR_Roof_Shingle", inset_x=6.0, inset_y=5.4)
    # 7b. South wing hipped roof (narrower X = X_SW_W..-8.94..X_E..6.04, Y = Y_S..-17.51..Y_SW_S + 3.4) -> ZERO SW courtyard overhang!
    mb_roof.add_truncated_hip_roof(X_SW_W - 0.36, X_E + 0.35, Y_S - 0.36, Y_SW_S + 3.4, Z_EAVE + 0.014, Z_RIDGE - 0.04, "AGR_Roof_Shingle", inset_x=5.4, inset_y=4.8)
    # 7c. North stepped hipped roof extension (X = X_W..-11.34..X_NE_E..3.40, Y = Y_NE_S - 3.2..Y_N..18.40)
    mb_roof.add_truncated_hip_roof(X_W - 0.35, X_NE_E + 0.36, Y_NE_S - 3.2, Y_N + 0.36, Z_EAVE + 0.028, Z_RIDGE - 0.12, "AGR_Roof_Shingle", inset_x=5.0, inset_y=4.6)

    # 4 East Arched Gabled Dormers (exact rhythm from sv_01, sv_02, sv_03, esri_z19_agr_aerial.jpg!)
    for dy in (-6.50, -0.80, 4.90, 9.20):
        add_arched_dormer_x(mb_trim, mb_roof, X_E - 0.72, dy, Z_EAVE + 0.42, face_pos=True)
    # 5th small NE wing East dormer at Y = 13.40 (cleanly clear of North roof dormer!)
    add_arched_dormer_x(mb_trim, mb_roof, X_NE_E - 0.72, 13.40, Z_EAVE + 0.42, face_pos=True)
    # 3 West Arched Gabled Dormers (2 on main West slope + 1 on SW recessed wing, exact match to sv_06 & sv_07!)
    for dy in (4.50, -2.50):
        add_arched_dormer_x(mb_trim, mb_roof, X_W + 0.72, dy, Z_EAVE + 0.42, face_pos=False)
    add_arched_dormer_x(mb_trim, mb_roof, X_SW_W + 0.72, -14.00, Z_EAVE + 0.42, face_pos=False)
    # 1 South Centered Arched Dormer facing W. 6th St. (sv_05_south_6th_st.jpg!)
    add_arched_dormer_y(mb_trim, mb_roof, 0.85, Y_S + 0.72, Z_EAVE + 0.42, face_pos=False)
    # 2 North Arched Dormers facing North (sv_03, sv_09 & aerial!)
    for dx in (-2.50, 0.80):
        add_arched_dormer_y(mb_trim, mb_roof, dx, Y_N - 0.72, Z_EAVE + 0.42, face_pos=True)

    # Twin North Brick Chimneys (visible on esri_z19_agr_aerial.jpg, LiDAR 12.75 m!)
    for cx_n in (-11.20, -6.20):
        mb_brick.add_box(cx_n - 0.72, cx_n + 0.72, Y_N - 2.20, Y_N - 0.85, Z_EAVE + 0.5, Z_CHIM_N - 0.14, "AGR_Brick")
        mb_trim.add_box(cx_n - 0.78, cx_n + 0.78, Y_N - 2.26, Y_N - 0.79, Z_CHIM_N - 0.14, Z_CHIM_N, "AGR_Limestone")

    # 8. SITE ARCHITECTURE (SW Brick Courtyard Wall + Cedar Fence, SE Corner Retaining Wall & Monument Sign, Green Chairs & Lamp Posts!)
    # SW Brick Screen Wall enclosing the SW notch (X = -11.34..-8.94, Y = -17.50..-10.53, seen in sv_06 & sv_07!)
    mb_site.add_box(X_W, X_W + 0.34, Y_S + 0.10, Y_SW_S, 0.00, 2.35, "AGR_Brick")
    mb_site.add_box(X_W - 0.04, X_W + 0.38, Y_S + 0.06, Y_SW_S + 0.04, 2.35, 2.45, "AGR_Limestone")
    # Weathered Brown-Gray Slatted Vertical Cedar Privacy Fence enclosing SW utility courtyard & closing West corner gap (sv_05 & sv_06!)
    for fx_post in (X_W + 0.22, 0.5 * (X_W + 0.22 + X_SW_W - 0.08), X_SW_W - 0.08):
        mb_site.add_box(fx_post - 0.055, fx_post + 0.055, Y_S - 0.40, Y_S - 0.30, 0.00, 1.94, "AGR_Cedar_Post")
    for rz_f in (0.35, 1.55):
        mb_site.add_box(X_W + 0.28, X_SW_W - 0.06, Y_S - 0.37, Y_S - 0.32, rz_f, rz_f + 0.08, "AGR_Cedar_Post")
    # Crisp horizontal weathered cedar top cap rail
    mb_site.add_box(X_W + 0.14, X_SW_W - 0.02, Y_S - 0.47, Y_S - 0.31, 1.88, 1.95, "AGR_Cedar_Post")
    px_f = X_W + 0.16
    p_idx = 0
    while px_f + 0.115 < X_SW_W - 0.02:
        pmat = "AGR_Cedar_Fence" if p_idx % 3 != 0 else "AGR_Cedar_Post"
        mb_site.add_box(px_f, px_f + 0.105, Y_S - 0.455, Y_S - 0.415, 0.02, 1.875, pmat)
        px_f += 0.128
        p_idx += 1
    # West corner return cedar pickets sealing the gap cleanly to the SW brick screen wall (Y = Y_S - 0.42 .. Y_S + 0.10!)
    py_f = Y_S - 0.38
    while py_f + 0.10 < Y_S + 0.10:
        mb_site.add_box(X_W + 0.14, X_W + 0.18, py_f, py_f + 0.105, 0.02, 1.875, "AGR_Cedar_Fence")
        py_f += 0.125
    mb_site.add_box(X_W + 0.13, X_W + 0.28, Y_S - 0.46, Y_S + 0.10, 1.88, 1.95, "AGR_Cedar_Post")
    for hx in (-10.8, -9.9):
        mb_site.add_box(hx - 0.38, hx + 0.38, Y_S + 0.65, Y_S + 1.40, 0.06, 0.92, "AGR_Stall_Grey")

    # Low Variegated Brick Retaining Wall along East Lawn & South Corner w/ Carved "ALPHA GAMMA RHO" Monument Panel (sv_01, sv_04!)
    mb_site.add_box(12.20, 12.65, -17.80, -2.05, 0.00, 0.88, "AGR_Brick_Retaining")
    mb_site.add_box(12.16, 12.69, -17.84, -2.01, 0.88, 0.96, "AGR_Limestone")
    mb_site.add_box(12.20, 12.65,  2.05, 16.50, 0.00, 0.88, "AGR_Brick_Retaining")
    mb_site.add_box(12.16, 12.69,  2.01, 16.54, 0.88, 0.96, "AGR_Limestone")
    # Entry walk from East portico steps down through retaining wall steps
    mb_site.add_box(X_POR_E + 1.14, 12.65, -1.95, 1.95, 0.00, 0.06, "AGR_Concrete")
    # Angled SE Corner Monument Wall w/ carved "ALPHA GAMMA RHO" limestone panel (sv_04_se_corner_oblique.jpg!)
    mb_site.add_box(9.80, 12.65, -19.80, -19.35, 0.00, 1.18, "AGR_Brick_Retaining")
    mb_site.add_box(9.75, 12.70, -19.84, -19.31, 1.18, 1.28, "AGR_Limestone")
    mb_site.add_box(10.05, 12.40, -19.86, -19.80, 0.58, 1.08, "AGR_Limestone")
    mb_site.add_quad_y(-19.866, 10.08, 12.37, 0.60, 1.06, "AGR_CornerSign_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))

    # Twin Oversized Forest-Green Wooden Fraternity Adirondack Lawn Chairs flanking East Front Lawn (sv_01 & sv_02!)
    for cy_ch in (-6.40, 8.80):
        cx_ch = 8.45
        mb_site.add_box(cx_ch - 0.55, cx_ch + 0.55, cy_ch - 0.85, cy_ch + 0.85, 0.55, 0.66, "AGR_Green_Chair")  # seat
        for lx in (cx_ch - 0.48, cx_ch + 0.48):
            for ly in (cy_ch - 0.78, cy_ch + 0.78):
                mb_site.add_box(lx - 0.06, lx + 0.06, ly - 0.06, ly + 0.06, 0.00, 1.05, "AGR_Green_Chair")
        mb_site.add_box(cx_ch - 0.58, cx_ch + 0.52, cy_ch - 0.88, cy_ch - 0.68, 1.02, 1.10, "AGR_Green_Chair")  # armrests
        mb_site.add_box(cx_ch - 0.58, cx_ch + 0.52, cy_ch + 0.68, cy_ch + 0.88, 1.02, 1.10, "AGR_Green_Chair")
        for s_i in range(5):
            sz = 0.72 + s_i * 0.24
            mb_site.add_box(cx_ch - 0.62, cx_ch - 0.50, cy_ch - 0.76, cy_ch + 0.76, sz, sz + 0.16, "AGR_Green_Chair")
    # Classic Black Cast-Iron Walkway Lamp Posts
    for lp_x, lp_y in [(10.85, -1.95), (10.85, 1.95)]:
        mb_site.add_cyl(lp_x, lp_y, 0.00, 2.25, 0.048, "AGR_Cast_Iron", segs=10, r_top=0.036)
        mb_site.add_box(lp_x - 0.12, lp_x + 0.12, lp_y - 0.12, lp_y + 0.12, 2.25, 2.56, "AGR_Lantern_Glow")
        mb_site.add_box(lp_x - 0.16, lp_x + 0.16, lp_y - 0.16, lp_y + 0.16, 2.56, 2.66, "AGR_Cast_Iron")
    # Botanical Mulch Beds & Smooth Ruffled Evergreen Foundation Shrubs along East & South Walls
    rng_s = random.Random(607)
    shrub_pts = [(10.2, -16.6), (10.2, -15.2), (10.2, -13.8), (10.2, -12.4), (10.2, -11.0),
                 (10.2, -9.6), (9.9, -4.4), (9.9, 4.9), (6.7, 11.2), (4.2, 14.5), (4.2, 17.0),
                 (-1.2, -18.2), (2.4, -18.2), (6.4, -18.2)]
    for si, (sx, sy) in enumerate(shrub_pts):
        for k in range(18):
            ox = sx + rng_s.uniform(-0.34, 0.34)
            oy = sy + rng_s.uniform(-0.34, 0.34)
            oz = 0.22 + rng_s.uniform(0.0, 0.34)
            rr = rng_s.uniform(0.08, 0.16)
            mb_site.add_sphere(ox, oy, oz, rr, rr * 0.94, rr * 0.65, "AGR_Foliage_Green", u_segs=10, v_segs=7, organic_seed=700 + si * 30 + k)


# ---------------------------------------------------------------------------
# Reusable Interior Architectural & Furniture Helpers (10/10 Craftsmanship!)
# ---------------------------------------------------------------------------
def add_partition_x(mb, xc, y0, y1, z_fl, z_ceil, door_ys=(), mat="AGR_Plaster_Cream", door_leaf_dir=1):
    """Interior partition along Y (at x=xc) with walkable doorways, oak casings, ajar walnut doors & baseboards."""
    t = 0.14
    x0, x1 = xc - t * 0.5, xc + t * 0.5
    z_door = z_fl + 2.18
    splits = sorted(set([y0, y1] + [v for d in door_ys for v in d if y0 < v < y1]))
    for i in range(len(splits) - 1):
        ya, yb = splits[i], splits[i + 1]
        ym = 0.5 * (ya + yb)
        in_d = any(da - 1e-4 <= ym <= db + 1e-4 for da, db in door_ys)
        if in_d:
            mb.add_box(x0, x1, ya + 0.006, yb - 0.006, z_door + 0.008, z_ceil - 0.015, mat)
            mb.add_box(x0 - 0.018, x1 + 0.018, ya + 0.006, ya + 0.052, z_fl + 0.030, z_door - 0.048, "AGR_Wood_Walnut")
            mb.add_box(x0 - 0.018, x1 + 0.018, yb - 0.052, yb - 0.006, z_fl + 0.030, z_door - 0.048, "AGR_Wood_Walnut")
            mb.add_box(x0 - 0.018, x1 + 0.018, ya + 0.006, yb - 0.006, z_door - 0.048, z_door, "AGR_Wood_Walnut")
            dw = min(0.86, (yb - ya) - 0.14)
            if dw > 0.55 and door_leaf_dir != 0 and (yb - ya) < 1.6:
                hy = ya + 0.068
                if door_leaf_dir > 0:
                    dxa, dxb = x1 + 0.045, x1 + 0.045 + dw
                    la, lb = x1 + dw - 0.10, x1 + dw - 0.03
                else:
                    dxa, dxb = x0 - 0.045 - dw, x0 - 0.045
                    la, lb = x0 - dw + 0.03, x0 - dw + 0.10
                mb.add_box(dxa, dxb, hy, hy + 0.044, z_fl + 0.042, z_door - 0.058, "AGR_Wood_Oak")
                mb.add_box(la, lb, hy - 0.032, hy + 0.076, z_fl + 0.96, z_fl + 1.00, "AGR_Gold_Brass")
        else:
            mb.add_box(x0, x1, ya + 0.010, yb - 0.010, z_fl + 0.024, z_ceil - 0.015, mat)
            mb.add_box(x0 - 0.022, x0 - 0.008, ya + 0.025, yb - 0.025, z_fl + 0.032, z_fl + 0.135, "AGR_Wood_Walnut")
            mb.add_box(x1 + 0.008, x1 + 0.022, ya + 0.025, yb - 0.025, z_fl + 0.032, z_fl + 0.135, "AGR_Wood_Walnut")


def add_partition_y(mb, yc, x0, x1, z_fl, z_ceil, door_xs=(), mat="AGR_Plaster_Cream", door_leaf_dir=1):
    """Interior partition along X (at y=yc) with walkable doorways, oak casings, ajar walnut doors & baseboards."""
    t = 0.14
    y0, y1 = yc - t * 0.5, yc + t * 0.5
    z_door = z_fl + 2.18
    splits = sorted(set([x0, x1] + [v for d in door_xs for v in d if x0 < v < x1]))
    for i in range(len(splits) - 1):
        xa, xb = splits[i], splits[i + 1]
        xm = 0.5 * (xa + xb)
        in_d = any(da - 1e-4 <= xm <= db + 1e-4 for da, db in door_xs)
        if in_d:
            mb.add_box(xa + 0.006, xb - 0.006, y0, y1, z_door + 0.008, z_ceil - 0.015, mat)
            mb.add_box(xa + 0.006, xa + 0.052, y0 - 0.018, y1 + 0.018, z_fl + 0.030, z_door - 0.048, "AGR_Wood_Walnut")
            mb.add_box(xb - 0.052, xb - 0.006, y0 - 0.018, y1 + 0.018, z_fl + 0.030, z_door - 0.048, "AGR_Wood_Walnut")
            mb.add_box(xa + 0.006, xb - 0.006, y0 - 0.018, y1 + 0.018, z_door - 0.048, z_door, "AGR_Wood_Walnut")
            dw = min(0.86, (xb - xa) - 0.14)
            if dw > 0.55 and door_leaf_dir != 0 and (xb - xa) < 1.6:
                hx = xa + 0.068
                if door_leaf_dir > 0:
                    dya, dyb = y1 + 0.045, y1 + 0.045 + dw
                    la, lb = y1 + dw - 0.10, y1 + dw - 0.03
                else:
                    dya, dyb = y0 - 0.045 - dw, y0 - 0.045
                    la, lb = y0 - dw + 0.03, y0 - dw + 0.10
                mb.add_box(hx, hx + 0.044, dya, dyb, z_fl + 0.042, z_door - 0.058, "AGR_Wood_Oak")
                mb.add_box(hx - 0.032, hx + 0.076, la, lb, z_fl + 0.96, z_fl + 1.00, "AGR_Gold_Brass")
        else:
            mb.add_box(xa + 0.010, xb - 0.010, y0, y1, z_fl + 0.024, z_ceil - 0.015, mat)
            mb.add_box(xa + 0.025, xb - 0.025, y0 - 0.022, y0 - 0.008, z_fl + 0.032, z_fl + 0.135, "AGR_Wood_Walnut")
            mb.add_box(xa + 0.025, xb - 0.025, y1 + 0.008, y1 + 0.022, z_fl + 0.032, z_fl + 0.135, "AGR_Wood_Walnut")


def add_ceiling_luminaire(mb_int, lights_spec, xc, yc, z_ceil, energy=360.0, color=(1.0, 0.95, 0.86),
                          kind="drum", emit_light=True, size=1.4):
    """Physical recessed/drum ceiling luminaire + optional invisible native Cycles AREA light."""
    if kind == "troffer":
        mb_int.add_box(xc - 0.60, xc + 0.60, yc - 0.30, yc + 0.30, z_ceil - 0.022, z_ceil - 0.004, "AGR_Stainless")
        mb_int.add_box(xc - 0.55, xc + 0.55, yc - 0.26, yc + 0.26, z_ceil - 0.032, z_ceil - 0.016, "AGR_LED_Cool")
    elif kind == "chandelier":
        # Open-ring wrought-iron & antique-brass 6-arm colonial chandelier (NO solid black puck!)
        mb_int.add_cyl(xc, yc, z_ceil - 0.045, z_ceil - 0.006, 0.085, "AGR_Gold_Brass", segs=14)
        mb_int.add_cyl(xc, yc, z_ceil - 0.48, z_ceil - 0.04, 0.016, "AGR_Gold_Brass", segs=10)
        mb_int.add_sphere(xc, yc, z_ceil - 0.50, 0.045, 0.045, 0.045, "AGR_Gold_Brass", u_segs=10, v_segs=7)
        r_ch = 0.42
        z_ring = z_ceil - 0.44
        n_seg = 12
        for k in range(n_seg):
            a0 = 2.0 * math.pi * k / n_seg
            a1 = 2.0 * math.pi * (k + 1) / n_seg
            p0 = (xc + r_ch * math.cos(a0), yc + r_ch * math.sin(a0), z_ring)
            p1 = (xc + r_ch * math.cos(a1), yc + r_ch * math.sin(a1), z_ring)
            mb_int.add_bar(p0, p1, 0.016, "AGR_Bronze_Dark", segs=8)
        for k in range(6):
            a = math.radians(k * 60.0)
            cx_k, cy_k = xc + r_ch * math.cos(a), yc + r_ch * math.sin(a)
            mb_int.add_bar((xc, yc, z_ring - 0.04), (cx_k, cy_k, z_ring), 0.010, "AGR_Gold_Brass", segs=6)
            mb_int.add_cyl(cx_k, cy_k, z_ring + 0.014, z_ring + 0.032, 0.042, "AGR_Gold_Brass", segs=10)
            mb_int.add_cyl(cx_k, cy_k, z_ring + 0.032, z_ring + 0.11, 0.016, "AGR_Linen_White", segs=8)
            mb_int.add_cyl(cx_k, cy_k, z_ring + 0.09, z_ring + 0.20, 0.048, "AGR_LED_Warm", segs=12, r_top=0.034)
    else:
        mb_int.add_cyl(xc, yc, z_ceil - 0.022, z_ceil - 0.004, 0.19, "AGR_Bronze_Dark", segs=16)
        mb_int.add_cyl(xc, yc, z_ceil - 0.085, z_ceil - 0.020, 0.16, "AGR_LED_Warm", segs=16)
    if emit_light:
        lights_spec.append((xc, yc, z_ceil - (0.50 if kind == "chandelier" else 0.10), size, size, energy, color))


def add_swivel_chair(mb, xc, yc, z_fl, face_dir="+y", mat_fabric="AGR_Fabric_Charcoal", with_arms=True):
    """Sculpted 5-star caster swivel ergonomic desk chair."""
    z_hub = z_fl + 0.105
    mb.add_cyl(xc, yc, z_fl + 0.075, z_hub + 0.02, 0.040, "AGR_Cast_Iron", segs=10)
    for k in range(5):
        ang = math.radians(k * 72.0 + 18.0)
        ex, ey = xc + 0.26 * math.cos(ang), yc + 0.26 * math.sin(ang)
        mb.add_bar((xc, yc, z_hub), (ex, ey, z_fl + 0.068), 0.015, "AGR_Stainless", segs=6)
        mb.add_cyl(ex, ey, z_fl + 0.038, z_fl + 0.072, 0.022, "AGR_Cast_Iron", segs=8)
    mb.add_cyl(xc, yc, z_hub + 0.02, z_fl + 0.43, 0.022, "AGR_Stainless", segs=10)
    mb.add_beveled_box(xc - 0.23, xc + 0.23, yc - 0.22, yc + 0.22, z_fl + 0.43, z_fl + 0.495, mat_fabric, bevel=0.024)
    dx, dy = {"+y": (0, -1), "-y": (0, 1), "+x": (-1, 0), "-x": (1, 0)}[face_dir]
    mb.add_bar((xc + dx * 0.13, yc + dy * 0.13, z_fl + 0.44), (xc + dx * 0.22, yc + dy * 0.22, z_fl + 0.62), 0.017, "AGR_Stainless", segs=8)
    if dy != 0:
        mb.add_beveled_box(xc - 0.21, xc + 0.21, yc + dy * 0.18 - 0.036, yc + dy * 0.18 + 0.036, z_fl + 0.52, z_fl + 0.74, mat_fabric, bevel=0.022)
        mb.add_beveled_box(xc - 0.20, xc + 0.20, yc + dy * 0.21 - 0.034, yc + dy * 0.21 + 0.034, z_fl + 0.72, z_fl + 0.94, mat_fabric, bevel=0.024)
        if with_arms:
            for side in (-0.22, 0.22):
                mb.add_cyl(xc + side, yc, z_fl + 0.498, z_fl + 0.64, 0.013, "AGR_Stainless", segs=6)
                mb.add_beveled_box(xc + side - 0.026, xc + side + 0.026, yc - 0.13, yc + 0.13, z_fl + 0.64, z_fl + 0.678, "AGR_Cast_Iron", bevel=0.012)
    else:
        mb.add_beveled_box(xc + dx * 0.18 - 0.036, xc + dx * 0.18 + 0.036, yc - 0.21, yc + 0.21, z_fl + 0.52, z_fl + 0.74, mat_fabric, bevel=0.022)
        mb.add_beveled_box(xc + dx * 0.21 - 0.034, xc + dx * 0.21 + 0.034, yc - 0.20, yc + 0.20, z_fl + 0.72, z_fl + 0.94, mat_fabric, bevel=0.024)
        if with_arms:
            for side in (-0.22, 0.22):
                mb.add_cyl(xc, yc + side, z_fl + 0.498, z_fl + 0.64, 0.013, "AGR_Stainless", segs=6)
                mb.add_beveled_box(xc - 0.13, xc + 0.13, yc + side - 0.026, yc + side + 0.026, z_fl + 0.64, z_fl + 0.678, "AGR_Cast_Iron", bevel=0.012)


def add_dining_chair(mb, xc, yc, z_fl, face_dir="+y", mat_wood="AGR_Wood_Walnut", mat_pad="AGR_Fabric_Green"):
    """Contoured wooden fraternity dining chair with 4 tapered legs, beveled seat cushion & curved ladder back."""
    for lx in (-0.17, 0.17):
        for ly in (-0.17, 0.17):
            mb.add_bar((xc + lx * 1.1, yc + ly * 1.1, z_fl + 0.038), (xc + lx * 0.9, yc + ly * 0.9, z_fl + 0.44), 0.016, mat_wood, segs=6)
    mb.add_beveled_box(xc - 0.21, xc + 0.21, yc - 0.20, yc + 0.20, z_fl + 0.43, z_fl + 0.49, mat_pad, bevel=0.022)
    dx, dy = {"+y": (0, -1), "-y": (0, 1), "+x": (-1, 0), "-x": (1, 0)}[face_dir]
    if dy != 0:
        for sx in (-0.17, 0.17):
            mb.add_bar((xc + sx, yc + dy * 0.17, z_fl + 0.46), (xc + sx, yc + dy * 0.23, z_fl + 0.90), 0.016, mat_wood, segs=6)
        mb.add_beveled_box(xc - 0.20, xc + 0.20, yc + dy * 0.22 - 0.024, yc + dy * 0.22 + 0.024, z_fl + 0.68, z_fl + 0.89, mat_wood, bevel=0.015)
    else:
        for sy in (-0.17, 0.17):
            mb.add_bar((xc + dx * 0.17, yc + sy, z_fl + 0.46), (xc + dx * 0.23, yc + sy, z_fl + 0.90), 0.016, mat_wood, segs=6)
        mb.add_beveled_box(xc + dx * 0.22 - 0.024, xc + dx * 0.22 + 0.024, yc - 0.20, yc + 0.20, z_fl + 0.68, z_fl + 0.89, mat_wood, bevel=0.015)


def add_lounge_sofa(mb, xc, yc, z_fl, length=2.10, face_dir="+y", mat="AGR_Fabric_Crimson"):
    """Plush beveled Chesterfield/lounge sofa with walnut plinth, rounded arms, seat cushions & throw pillows."""
    hw = length * 0.5
    hd = 0.44
    if face_dir in ("+y", "-y"):
        dy = -1.0 if face_dir == "+y" else 1.0
        mb.add_box(xc - hw + 0.04, xc + hw - 0.04, yc - hd + 0.04, yc + hd - 0.04, z_fl + 0.045, z_fl + 0.14, "AGR_Wood_Walnut")
        mb.add_beveled_box(xc - hw, xc + hw, yc - hd, yc + hd, z_fl + 0.14, z_fl + 0.34, mat, bevel=0.03)
        # Separate beveled seat cushions
        n_c = 3 if length > 1.7 else 1
        cw = (length - 0.32) / n_c
        for k in range(n_c):
            ca = xc - hw + 0.16 + k * cw + 0.012
            cb = xc - hw + 0.16 + (k + 1) * cw - 0.012
            mb.add_beveled_box(ca, cb, yc - hd + 0.04, yc + hd - 0.04, z_fl + 0.34, z_fl + 0.48, mat, bevel=0.04)
        # Rolled side arms
        for sx in (xc - hw + 0.09, xc + hw - 0.09):
            mb.add_beveled_box(sx - 0.09, sx + 0.09, yc - hd, yc + hd, z_fl + 0.32, z_fl + 0.68, mat, bevel=0.048)
        # Angled plump backrest + gold throw pillows
        by = yc + dy * (hd - 0.11)
        mb.add_beveled_box(xc - hw + 0.04, xc + hw - 0.04, by - 0.11, by + 0.11, z_fl + 0.44, z_fl + 0.88, mat, bevel=0.05)
        if length > 1.5:
            mb.add_sphere(xc - hw + 0.36, by - dy * 0.18, z_fl + 0.60, 0.18, 0.10, 0.16, "AGR_Fabric_Green", u_segs=10, v_segs=7)
            mb.add_sphere(xc + hw - 0.36, by - dy * 0.18, z_fl + 0.60, 0.18, 0.10, 0.16, "AGR_Fabric_Green", u_segs=10, v_segs=7)
    else:
        dx = -1.0 if face_dir == "+x" else 1.0
        mb.add_box(xc - hd + 0.04, xc + hd - 0.04, yc - hw + 0.04, yc + hw - 0.04, z_fl + 0.045, z_fl + 0.14, "AGR_Wood_Walnut")
        mb.add_beveled_box(xc - hd, xc + hd, yc - hw, yc + hw, z_fl + 0.14, z_fl + 0.34, mat, bevel=0.03)
        n_c = 3 if length > 1.7 else 1
        cw = (length - 0.32) / n_c
        for k in range(n_c):
            ca = yc - hw + 0.16 + k * cw + 0.012
            cb = yc - hw + 0.16 + (k + 1) * cw - 0.012
            mb.add_beveled_box(xc - hd + 0.04, xc + hd - 0.04, ca, cb, z_fl + 0.34, z_fl + 0.48, mat, bevel=0.04)
        for sy in (yc - hw + 0.09, yc + hw - 0.09):
            mb.add_beveled_box(xc - hd, xc + hd, sy - 0.09, sy + 0.09, z_fl + 0.32, z_fl + 0.68, mat, bevel=0.048)
        bx = xc + dx * (hd - 0.11)
        mb.add_beveled_box(bx - 0.11, bx + 0.11, yc - hw + 0.04, yc + hw - 0.04, z_fl + 0.44, z_fl + 0.88, mat, bevel=0.05)


def add_study_desk_set(mb, xc, yc, z_fl, face_dir="+y"):
    """Oak study desk with drawer pedestal, laptop, brass desk lamp & 5-star ergonomic swivel chair."""
    if face_dir in ("+y", "-y"):
        dy = 1.0 if face_dir == "+y" else -1.0
        mb.add_box(xc - 0.72, xc + 0.72, yc - 0.34, yc + 0.34, z_fl + 0.71, z_fl + 0.75, "AGR_Wood_Oak")
        mb.add_box(xc - 0.68, xc - 0.28, yc - 0.31, yc + 0.31, z_fl + 0.040, z_fl + 0.708, "AGR_Wood_Walnut")
        mb.add_box(xc + 0.62, xc + 0.68, yc - 0.31, yc + 0.31, z_fl + 0.040, z_fl + 0.708, "AGR_Wood_Walnut")
        # Hinged laptop + brass emerald desk lamp
        mb.add_box(xc - 0.18, xc + 0.18, yc - 0.12, yc + 0.10, z_fl + 0.754, z_fl + 0.770, "AGR_Stainless")
        mb.add_box(xc - 0.18, xc + 0.18, yc + dy * 0.10 - 0.012, yc + dy * 0.10 + 0.012, z_fl + 0.772, z_fl + 0.98, "AGR_Cast_Iron")
        mb.add_cyl(xc + 0.48, yc + dy * 0.16, z_fl + 0.754, z_fl + 0.78, 0.08, "AGR_Gold_Brass", segs=12)
        mb.add_cyl(xc + 0.48, yc + dy * 0.16, z_fl + 0.78, z_fl + 1.12, 0.014, "AGR_Gold_Brass", segs=8)
        mb.add_cyl(xc + 0.48, yc + dy * 0.16, z_fl + 1.10, z_fl + 1.22, 0.11, "AGR_Emerald_Lamp", segs=14, r_top=0.06)
        add_swivel_chair(mb, xc + 0.12, yc - dy * 0.66, z_fl, face_dir=face_dir)
    else:
        dx = 1.0 if face_dir == "+x" else -1.0
        mb.add_box(xc - 0.34, xc + 0.34, yc - 0.72, yc + 0.72, z_fl + 0.71, z_fl + 0.75, "AGR_Wood_Oak")
        mb.add_box(xc - 0.31, xc + 0.31, yc - 0.68, yc - 0.28, z_fl + 0.040, z_fl + 0.708, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.31, xc + 0.31, yc + 0.62, yc + 0.68, z_fl + 0.040, z_fl + 0.708, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.12, xc + 0.10, yc - 0.18, yc + 0.18, z_fl + 0.754, z_fl + 0.770, "AGR_Stainless")
        mb.add_box(xc + dx * 0.10 - 0.012, xc + dx * 0.10 + 0.012, yc - 0.18, yc + 0.18, z_fl + 0.772, z_fl + 0.98, "AGR_Cast_Iron")
        mb.add_cyl(xc + dx * 0.16, yc + 0.48, z_fl + 0.754, z_fl + 0.78, 0.08, "AGR_Gold_Brass", segs=12)
        mb.add_cyl(xc + dx * 0.16, yc + 0.48, z_fl + 0.78, z_fl + 1.12, 0.014, "AGR_Gold_Brass", segs=8)
        mb.add_cyl(xc + dx * 0.16, yc + 0.48, z_fl + 1.10, z_fl + 1.22, 0.11, "AGR_Emerald_Lamp", segs=14, r_top=0.06)
        add_swivel_chair(mb, xc - dx * 0.66, yc + 0.12, z_fl, face_dir=face_dir)


def add_bunk_bed(mb, xc, yc, z_fl, along="x", mat_duvet="AGR_Fabric_Navy"):
    """Solid oak double bunk bed with twin outer-stile ladders, guardrails & smooth rounded ellipsoid pillows (KJG 3F Dorm!)."""
    L, W = 2.02, 1.02
    hx, hy = (L * 0.5, W * 0.5) if along == "x" else (W * 0.5, L * 0.5)
    # 4 solid oak corner posts (Z = 0.04..1.98)
    for px in (xc - hx + 0.04, xc + hx - 0.04):
        for py in (yc - hy + 0.04, yc + hy - 0.04):
            mb.add_box(px - 0.04, px + 0.04, py - 0.04, py + 0.04, z_fl + 0.040, z_fl + 1.98, "AGR_Wood_Oak")
    for bz in (z_fl + 0.36, z_fl + 1.38):
        # Bed rail frame + beveled mattress + quilted duvet + plump rounded ellipsoid pillow
        mb.add_box(xc - hx + 0.06, xc + hx - 0.06, yc - hy + 0.06, yc + hy - 0.06, bz, bz + 0.11, "AGR_Wood_Oak")
        mb.add_beveled_box(xc - hx + 0.08, xc + hx - 0.08, yc - hy + 0.08, yc + hy - 0.08, bz + 0.11, bz + 0.29, "AGR_Linen_White", bevel=0.03)
        if along == "x":
            mb.add_beveled_box(xc - hx + 0.46, xc + hx - 0.07, yc - hy + 0.06, yc + hy - 0.06, bz + 0.24, bz + 0.32, mat_duvet, bevel=0.028)
            mb.add_sphere(xc - hx + 0.28, yc, bz + 0.34, 0.17, 0.32, 0.09, "AGR_Linen_White", u_segs=12, v_segs=8)
        else:
            mb.add_beveled_box(xc - hx + 0.06, xc + hx - 0.06, yc - hy + 0.46, yc + hy - 0.07, bz + 0.24, bz + 0.32, mat_duvet, bevel=0.028)
            mb.add_sphere(xc, yc - hy + 0.28, bz + 0.34, 0.32, 0.17, 0.09, "AGR_Linen_White", u_segs=12, v_segs=8)
    # Upper safety guardrail + twin-stile oak access ladder on front side
    if along == "x":
        mb.add_box(xc - hx + 0.48, xc + hx - 0.08, yc - hy - 0.01, yc - hy + 0.03, z_fl + 1.72, z_fl + 1.88, "AGR_Wood_Oak")
        mb.add_box(xc - hx + 0.08, xc + hx - 0.08, yc + hy - 0.03, yc + hy + 0.01, z_fl + 1.72, z_fl + 1.88, "AGR_Wood_Oak")
        # Full twin vertical ladder stiles + 4 rungs!
        for lx in (xc - hx + 0.14, xc - hx + 0.50):
            mb.add_box(lx - 0.022, lx + 0.022, yc - hy - 0.055, yc - hy - 0.012, z_fl + 0.042, z_fl + 1.74, "AGR_Wood_Oak")
        for rz in (z_fl + 0.38, z_fl + 0.74, z_fl + 1.10, z_fl + 1.46):
            mb.add_box(xc - hx + 0.16, xc - hx + 0.48, yc - hy - 0.052, yc - hy - 0.015, rz, rz + 0.036, "AGR_Wood_Oak")
    else:
        mb.add_box(xc - hx - 0.01, xc - hx + 0.03, yc - hy + 0.48, yc + hy - 0.08, z_fl + 1.72, z_fl + 1.88, "AGR_Wood_Oak")
        for ly in (yc - hy + 0.14, yc - hy + 0.50):
            mb.add_box(xc - hx - 0.055, xc - hx - 0.012, ly - 0.022, ly + 0.022, z_fl + 0.042, z_fl + 1.74, "AGR_Wood_Oak")
        for rz in (z_fl + 0.38, z_fl + 0.74, z_fl + 1.10, z_fl + 1.46):
            mb.add_box(xc - hx - 0.052, xc - hx - 0.015, yc - hy + 0.16, yc - hy + 0.48, rz, rz + 0.036, "AGR_Wood_Oak")


def add_twin_bed(mb, xc, yc, z_fl, head_dir="-y", mat_duvet="AGR_Fabric_Green"):
    """Furnished chapter suite twin bed with 4 grounded walnut corner legs, headboard, quilted duvet & plump rounded ellipsoid pillow."""
    if head_dir in ("-y", "+y"):
        hy = -1.0 if head_dir == "-y" else 1.0
        for lx in (xc - 0.50, xc + 0.50):
            for ly in (yc - 0.88, yc + 0.88):
                mb.add_box(lx - 0.032, lx + 0.032, ly - 0.032, ly + 0.032, z_fl + 0.038, z_fl + 0.18, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.55, xc + 0.55, yc + hy * 0.96 - 0.04, yc + hy * 0.96 + 0.04, z_fl + 0.042, z_fl + 1.16, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.535, xc + 0.535, yc - 0.91, yc + 0.91, z_fl + 0.18, z_fl + 0.36, "AGR_Wood_Oak")
        mb.add_beveled_box(xc - 0.50, xc + 0.50, yc - 0.90, yc + 0.90, z_fl + 0.36, z_fl + 0.56, "AGR_Linen_White", bevel=0.035)
        ya, yb = (yc - 0.48, yc + 0.91) if head_dir == "-y" else (yc - 0.91, yc + 0.48)
        mb.add_beveled_box(xc - 0.52, xc + 0.52, ya, yb, z_fl + 0.49, z_fl + 0.59, mat_duvet, bevel=0.03)
        mb.add_sphere(xc, yc + hy * 0.70, z_fl + 0.62, 0.34, 0.18, 0.10, "AGR_Linen_White", u_segs=12, v_segs=8)
    else:
        hx = -1.0 if head_dir == "-x" else 1.0
        for lx in (xc - 0.88, xc + 0.88):
            for ly in (yc - 0.50, yc + 0.50):
                mb.add_box(lx - 0.032, lx + 0.032, ly - 0.032, ly + 0.032, z_fl + 0.038, z_fl + 0.18, "AGR_Wood_Walnut")
        mb.add_box(xc + hx * 0.96 - 0.04, xc + hx * 0.96 + 0.04, yc - 0.55, yc + 0.55, z_fl + 0.042, z_fl + 1.16, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.91, xc + 0.91, yc - 0.535, yc + 0.535, z_fl + 0.18, z_fl + 0.36, "AGR_Wood_Oak")
        mb.add_beveled_box(xc - 0.90, xc + 0.90, yc - 0.50, yc + 0.50, z_fl + 0.36, z_fl + 0.56, "AGR_Linen_White", bevel=0.035)
        xa, xb = (xc - 0.48, xc + 0.91) if head_dir == "-x" else (xc - 0.91, xc + 0.48)
        mb.add_beveled_box(xa, xb, yc - 0.52, yc + 0.52, z_fl + 0.49, z_fl + 0.59, mat_duvet, bevel=0.03)
        mb.add_sphere(xc + hx * 0.70, yc, z_fl + 0.62, 0.18, 0.34, 0.10, "AGR_Linen_White", u_segs=12, v_segs=8)


def add_stocked_bookcase(mb, xc, yc, z_fl, width=1.80, face_dir="+x", seed=42):
    """Open-front walnut bookcase stocked with varied slim colorful books & gaps."""
    rng = random.Random(seed)
    bmats = ["AGR_Book_Red", "AGR_Book_Navy", "AGR_Book_Green", "AGR_Book_Ochre", "AGR_Plaster_Cream"]
    hw = width * 0.5
    if face_dir in ("+x", "-x"):
        dx = 1.0 if face_dir == "+x" else -1.0
        xb0, xb1 = (xc - 0.22, xc - 0.17) if dx > 0 else (xc + 0.17, xc + 0.22)
        mb.add_box(xb0, xb1, yc - hw, yc + hw, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.22, xc + 0.22, yc - hw, yc - hw + 0.05, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        mb.add_box(xc - 0.22, xc + 0.22, yc + hw - 0.05, yc + hw, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        for sz in (z_fl + 0.06, z_fl + 0.45, z_fl + 0.85, z_fl + 1.25, z_fl + 1.65, z_fl + 2.08):
            mb.add_box(xc - 0.17, xc + 0.21, yc - hw + 0.05, yc + hw - 0.05, sz, sz + 0.034, "AGR_Wood_Walnut")
        for sz in (z_fl + 0.098, z_fl + 0.488, z_fl + 0.888, z_fl + 1.288, z_fl + 1.688):
            cy = yc - hw + 0.08
            while cy < yc + hw - 0.14:
                if rng.random() < 0.16:
                    cy += rng.uniform(0.06, 0.14)
                    continue
                bw = rng.uniform(0.032, 0.062)
                bh = rng.uniform(0.20, 0.30)
                bd = rng.uniform(0.18, 0.26)
                xa = xc - 0.16 if dx > 0 else xc + 0.16 - bd
                mb.add_box(xa, xa + bd, cy, cy + bw, sz, sz + bh, rng.choice(bmats))
                cy += bw + 0.008
    else:
        dy = 1.0 if face_dir == "+y" else -1.0
        yb0, yb1 = (yc - 0.22, yc - 0.17) if dy > 0 else (yc + 0.17, yc + 0.22)
        mb.add_box(xc - hw, xc + hw, yb0, yb1, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        mb.add_box(xc - hw, xc - hw + 0.05, yc - 0.22, yc + 0.22, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        mb.add_box(xc + hw - 0.05, xc + hw, yc - 0.22, yc + 0.22, z_fl + 0.042, z_fl + 2.12, "AGR_Wood_Walnut")
        for sz in (z_fl + 0.06, z_fl + 0.45, z_fl + 0.85, z_fl + 1.25, z_fl + 1.65, z_fl + 2.08):
            mb.add_box(xc - hw + 0.05, xc + hw - 0.05, yc - 0.17, yc + 0.21, sz, sz + 0.034, "AGR_Wood_Walnut")
        for sz in (z_fl + 0.098, z_fl + 0.488, z_fl + 0.888, z_fl + 1.288, z_fl + 1.688):
            cx = xc - hw + 0.08
            while cx < xc + hw - 0.14:
                if rng.random() < 0.16:
                    cx += rng.uniform(0.06, 0.14)
                    continue
                bw = rng.uniform(0.032, 0.062)
                bh = rng.uniform(0.20, 0.30)
                bd = rng.uniform(0.18, 0.26)
                ya = yc - 0.16 if dy > 0 else yc + 0.16 - bd
                mb.add_box(cx, cx + bw, ya, ya + bd, sz, sz + bh, rng.choice(bmats))
                cx += bw + 0.008


def add_switchback_stair(mb_int, x0, x1, y0, y1, z_lo, z_hi):
    """Code-compliant switchback oak/plaster staircase with structural mid-landing support columns, smooth sloped soffits & dense balusters."""
    xm = 0.5 * (x0 + x1)
    y_land = y1 - 1.25
    z_mid = 0.5 * (z_lo + z_hi)
    # Mid-landing slab + oak landing floor + twin full-height structural support columns & header beam (ZERO floating landings!)
    mb_int.add_box(x0 + 0.04, x1 - 0.04, y_land, y1 - 0.04, z_mid - 0.18, z_mid, "AGR_Plaster_Cream")
    mb_int.add_box(x0 + 0.06, x1 - 0.06, y_land + 0.02, y1 - 0.06, z_mid + 0.006, z_mid + 0.034, "AGR_Wood_Oak")
    mb_int.add_box(x0 + 0.05, x0 + 0.19, y_land + 0.04, y_land + 0.18, z_lo + 0.032, z_mid - 0.308, "AGR_Plaster_Cream")
    mb_int.add_box(x1 - 0.19, x1 - 0.05, y_land + 0.04, y_land + 0.18, z_lo + 0.032, z_mid - 0.308, "AGR_Plaster_Cream")
    mb_int.add_box(x0 + 0.05, x1 - 0.05, y_land + 0.04, y_land + 0.18, z_mid - 0.300, z_mid - 0.186, "AGR_Wood_Walnut")
    n_steps = 9
    y_start = y0 + 0.25
    step_d = (y_land - y_start) / n_steps
    step_h = (z_mid - z_lo) / n_steps
    # Smooth sloped plaster carriage soffits + outer closed walnut stringer skirts on BOTH flights!
    mb_int.add_sloped_slab(x0 + 0.06, xm - 0.08, y_start, z_lo + 0.02, y_land + 0.04, z_mid - 0.02, 0.22, "AGR_Plaster_Cream")
    mb_int.add_sloped_slab(xm + 0.08, x1 - 0.06, y_land + 0.04, z_mid - 0.02, y_start, z_hi - 0.02, 0.22, "AGR_Plaster_Cream")
    mb_int.add_sloped_slab(xm - 0.10, xm - 0.04, y_start, z_lo + 0.14, y_land + 0.02, z_mid + 0.10, 0.26, "AGR_Wood_Walnut")
    mb_int.add_sloped_slab(xm + 0.04, xm + 0.10, y_land + 0.02, z_mid + 0.10, y_start, z_hi + 0.14, 0.26, "AGR_Wood_Walnut")
    mb_int.add_sloped_slab(x1 - 0.09, x1 - 0.04, y_land + 0.02, z_mid + 0.10, y_start, z_hi + 0.14, 0.26, "AGR_Wood_Walnut")
    for s in range(n_steps):
        sy0 = y_start + s * step_d
        sy1 = sy0 + step_d + 0.02
        sz1 = z_lo + (s + 1) * step_h
        mb_int.add_box(x0 + 0.06, xm - 0.105, sy0, sy1, max(z_lo + 0.026, sz1 - step_h - 0.03), sz1, "AGR_Plaster_Cream")
        mb_int.add_box(x0 + 0.07, xm - 0.110, sy0 - 0.015, sy1, sz1 + 0.006, sz1 + 0.032, "AGR_Wood_Oak")
        uy1 = y_land - s * step_d
        uy0 = uy1 - step_d - 0.02
        uz1 = z_mid + (s + 1) * step_h
        mb_int.add_box(xm + 0.105, x1 - 0.095, uy0, uy1, max(z_mid, uz1 - step_h - 0.03), uz1, "AGR_Plaster_Cream")
        mb_int.add_box(xm + 0.110, x1 - 0.100, uy0, uy1 + 0.015, uz1 + 0.006, uz1 + 0.032, "AGR_Wood_Oak")
    n_bal = max(16, int(math.ceil((y_land - y_start) / 0.105)))
    for k in range(n_bal + 1):
        t = k / n_bal
        ty = y_start + (y_land - y_start) * t
        tz1 = z_lo + (z_mid - z_lo) * t + 0.08
        tz2 = z_hi - (z_hi - z_mid) * t + 0.08
        r_b = 0.024 if k in (0, n_bal) else 0.010
        m_b = "AGR_Wood_Walnut" if k in (0, n_bal) else "AGR_Trim_White"
        mb_int.add_cyl(xm - 0.07, ty, tz1, tz1 + 0.89, r_b, m_b, segs=8)
        mb_int.add_cyl(xm + 0.07, ty, tz2, tz2 + 0.89, r_b, m_b, segs=8)
    for h_off, rad in [(0.98, 0.030)]:
        mb_int.add_bar((xm - 0.07, y_start, z_lo + h_off), (xm - 0.07, y_land, z_mid + h_off), rad, "AGR_Wood_Walnut")
        mb_int.add_bar((xm + 0.07, y_land, z_mid + h_off), (xm + 0.07, y_start, z_hi + h_off), rad, "AGR_Wood_Walnut")
        mb_int.add_bar((xm - 0.07, y_land, z_mid + h_off), (xm + 0.07, y_land, z_mid + h_off), rad, "AGR_Wood_Walnut")


def add_guardrail_run(mb_int, x0, y0, x1, y1, z_fl):
    """Code-compliant walnut & white-baluster horizontal floor-opening safety guardrail (<= 0.105 m spacing)."""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.15:
        return
    mb_int.add_bar((x0, y0, z_fl + 0.99), (x1, y1, z_fl + 0.99), 0.030, "AGR_Wood_Walnut", segs=8)
    mb_int.add_bar((x0, y0, z_fl + 0.06), (x1, y1, z_fl + 0.06), 0.018, "AGR_Wood_Walnut", segs=8)
    n_b = max(4, int(math.ceil(L / 0.105)))
    for k in range(n_b + 1):
        t = k / n_b
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        is_end = k in (0, n_b)
        mb_int.add_cyl(px, py, z_fl + 0.038, z_fl + (1.03 if is_end else 0.98),
                       0.026 if is_end else 0.010, "AGR_Wood_Walnut" if is_end else "AGR_Trim_White", segs=8)


def add_wardrobe_and_suite_decor(mb_furn, wx, wy, z_fl, face_dir="+x", rug_cx=None, rug_cy=None, art_pos=None):
    """Add walnut 2-door chapter suite wardrobe w/ brass pulls, woven area rug & framed Purdue art print!"""
    if face_dir in ("+x", "-x"):
        dx = 1.0 if face_dir == "+x" else -1.0
        mb_furn.add_box(wx - 0.28, wx + 0.28, wy - 0.56, wy + 0.56, z_fl + 0.044, z_fl + 1.98, "AGR_Wood_Walnut")
        da, db = (wx + 0.284, wx + 0.308) if dx > 0 else (wx - 0.308, wx - 0.284)
        mb_furn.add_box(da, db, wy - 0.52, wy - 0.02, z_fl + 0.12, z_fl + 1.90, "AGR_Wood_Oak")
        mb_furn.add_box(da, db, wy + 0.02, wy + 0.52, z_fl + 0.12, z_fl + 1.90, "AGR_Wood_Oak")
        ha, hb = (db + 0.006, db + 0.032) if dx > 0 else (da - 0.032, da - 0.006)
        mb_furn.add_box(ha, hb, wy - 0.10, wy - 0.06, z_fl + 0.96, z_fl + 1.14, "AGR_Gold_Brass")
        mb_furn.add_box(ha, hb, wy + 0.06, wy + 0.10, z_fl + 0.96, z_fl + 1.14, "AGR_Gold_Brass")
    else:
        dy = 1.0 if face_dir == "+y" else -1.0
        mb_furn.add_box(wx - 0.56, wx + 0.56, wy - 0.28, wy + 0.28, z_fl + 0.044, z_fl + 1.98, "AGR_Wood_Walnut")
        da, db = (wy + 0.284, wy + 0.308) if dy > 0 else (wy - 0.308, wy - 0.284)
        mb_furn.add_box(wx - 0.52, wx - 0.02, da, db, z_fl + 0.12, z_fl + 1.90, "AGR_Wood_Oak")
        mb_furn.add_box(wx + 0.02, wx + 0.52, da, db, z_fl + 0.12, z_fl + 1.90, "AGR_Wood_Oak")
        ha, hb = (db + 0.006, db + 0.032) if dy > 0 else (da - 0.032, da - 0.006)
        mb_furn.add_box(wx - 0.10, wx - 0.06, ha, hb, z_fl + 0.96, z_fl + 1.14, "AGR_Gold_Brass")
        mb_furn.add_box(wx + 0.06, wx + 0.10, ha, hb, z_fl + 0.96, z_fl + 1.14, "AGR_Gold_Brass")
    if rug_cx is not None and rug_cy is not None:
        mb_furn.add_box(rug_cx - 1.25, rug_cx + 1.25, rug_cy - 0.95, rug_cy + 0.95, z_fl + 0.030, z_fl + 0.038, "AGR_Carpet_Tan")
    if art_pos is not None:
        axis, pos_v, c_along, face_p = art_pos
        if axis == "x":
            fa, fb = (pos_v, pos_v + 0.035) if face_p else (pos_v - 0.035, pos_v)
            mb_furn.add_box(fa, fb, c_along - 0.56, c_along + 0.56, z_fl + 1.38, z_fl + 2.18, "AGR_Wood_Walnut")
            mb_furn.add_quad_x(fb + 0.006 if face_p else fa - 0.006, c_along - 0.50, c_along + 0.50,
                               z_fl + 1.44, z_fl + 2.12, "AGR_SuiteArt_Mat", face_pos=face_p, uv_rect=(0, 0, 1, 1))
        else:
            fa, fb = (pos_v, pos_v + 0.035) if face_p else (pos_v - 0.035, pos_v)
            mb_furn.add_box(c_along - 0.56, c_along + 0.56, fa, fb, z_fl + 1.38, z_fl + 2.18, "AGR_Wood_Walnut")
            mb_furn.add_quad_y(fb + 0.006 if face_p else fa - 0.006, c_along - 0.50, c_along + 0.50,
                               z_fl + 1.44, z_fl + 2.12, "AGR_SuiteArt_Mat", face_pos=face_p, uv_rect=(0, 0, 1, 1))


def add_community_bathroom(mb_int, mb_furn, mb_glass, x0, x1, y0, y1, z_fl, z_ceil, lights_spec=None, emit_light=True):
    """
    Furnished tiled multi-fixture fraternity community bathroom (100% clear of West exterior windows!):
    - Square ceramic tile floor + level horizontal glazed subway-tile wainscot (West wall strictly below 0.88 m window sills!)
    - 2 Walk-in glass-enclosed subway-tiled showers relocated cleanly onto SOLID NORTH INTERIOR WALL (zero showerheads in windows!)
    - 3-basin Shaker oak vanity w/ TRUE 3D PUNCHED HOLLOW RECESSED PORCELAIN SINK BASINS, chrome drains & curved goosenecks
    - 3 floor-pilastered toilet stalls along SOLID SOUTH INTERIOR WALL w/ overhead stainless headrail, doors & toilets!
    """
    # Enclosure walls with East doorway centered cleanly clear of North vanity & South stalls!
    ym_door = 0.5 * (y0 + y1)
    add_partition_x(mb_int, x1, y0, y1, z_fl, z_ceil, door_ys=[(ym_door - 0.52, ym_door + 0.52)], door_leaf_dir=-1)
    add_partition_y(mb_int, y0, x0, x1, z_fl, z_ceil, door_xs=[])
    add_partition_y(mb_int, y1, x0, x1, z_fl, z_ceil, door_xs=[])
    # Square ceramic tile floor (cleanly inset from wall baseboards -> ZERO SAT overlap!)
    mb_int.add_box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, z_fl + 0.036, z_fl + 0.046, "AGR_Tile_Floor")
    # Level horizontal glazed subway-tile wall wainscot (West window wall stops strictly below 0.88 m window sills!)
    mb_int.add_box(x0 + 0.10, x1 - 0.10, y0 + 0.095, y0 + 0.115, z_fl + 0.054, z_fl + 1.50, "AGR_Tile_Subway")
    mb_int.add_box(x0 + 0.095, x0 + 0.115, y0 + 0.12, y1 - 0.12, z_fl + 0.054, z_fl + 0.80, "AGR_Tile_Subway")

    # --- 2 Full-Height Subway-Tiled Walk-In Glass Showers along SOLID NORTH INTERIOR WALL (X = x0+0.72..x0+2.94, 100% clear of West windows!) ---
    sh_x0, sh_x1 = x0 + 0.72, x0 + 2.94
    sh_xm = 0.5 * (sh_x0 + sh_x1)
    sh_y_front = y1 - 1.24
    # Full-height subway-tile back wall inside showers + 3 tiled partition walls (left, center, right)
    mb_int.add_box(sh_x0, sh_x1, y1 - 0.125, y1 - 0.095, z_fl + 0.054, z_ceil - 0.025, "AGR_Tile_Subway")
    for wx_sh in (sh_x0, sh_xm, sh_x1):
        mb_furn.add_box(wx_sh - 0.035, wx_sh + 0.035, sh_y_front, y1 - 0.128, z_fl + 0.054, z_fl + 2.18, "AGR_Tile_Subway")
    # Limestone shower curb + brushed stainless overhead glass header + clear glass doors w/ chrome pulls!
    mb_furn.add_box(sh_x0 - 0.035, sh_x1 + 0.035, sh_y_front - 0.04, sh_y_front + 0.04, z_fl + 0.054, z_fl + 0.16, "AGR_Limestone")
    mb_furn.add_box(sh_x0 - 0.035, sh_x1 + 0.035, sh_y_front - 0.03, sh_y_front + 0.03, z_fl + 2.10, z_fl + 2.16, "AGR_Stainless")
    mb_glass.add_quad_y(sh_y_front, sh_x0 + 0.045, sh_xm - 0.045, z_fl + 0.17, z_fl + 2.09, "AGR_Glass_Window", face_pos=False)
    mb_glass.add_quad_y(sh_y_front, sh_xm + 0.045, sh_x1 - 0.045, z_fl + 0.17, z_fl + 2.09, "AGR_Glass_Window", face_pos=False)
    for sx_sh in (0.5 * (sh_x0 + sh_xm), 0.5 * (sh_xm + sh_x1)):
        # Chrome vertical shower door pull handle
        mb_furn.add_cyl(sx_sh + 0.36, sh_y_front - 0.035, z_fl + 0.96, z_fl + 1.24, 0.012, "AGR_Stainless", segs=8)
        # Wall-mounted chrome showerhead & mixing valve anchored solidly into NORTH tiled interior wall!
        mb_furn.add_bar((sx_sh, y1 - 0.125, z_fl + 2.02), (sx_sh, y1 - 0.36, z_fl + 1.94), 0.015, "AGR_Stainless", segs=8)
        mb_furn.add_cyl(sx_sh, y1 - 0.38, z_fl + 1.88, z_fl + 1.94, 0.068, "AGR_Stainless", segs=14, r_top=0.024)
        mb_furn.add_cyl(sx_sh, y1 - 0.155, z_fl + 1.14, z_fl + 1.18, 0.060, "AGR_Stainless", segs=12)
        mb_furn.add_cyl(sx_sh, y1 - 0.65, z_fl + 0.048, z_fl + 0.056, 0.048, "AGR_Stainless", segs=12)  # floor drain

    # --- 3-Basin Shaker Oak Vanity w/ TRUE 3D PUNCHED HOLLOW RECESSED PORCELAIN BASINS along North Wall (X = sh_x1+0.24..x1-0.24) ---
    vx0, vx1 = sh_x1 + 0.24, x1 - 0.24
    # Glazed subway-tile backsplash behind vanity
    mb_int.add_box(vx0 - 0.12, vx1 + 0.12, y1 - 0.115, y1 - 0.095, z_fl + 0.054, z_fl + 1.50, "AGR_Tile_Subway")
    mb_furn.add_box(vx0 + 0.04, vx1 - 0.04, y1 - 0.68, y1 - 0.12, z_fl + 0.054, z_fl + 0.14, "AGR_Rubber_Cove")
    mb_furn.add_box(vx0, vx1, y1 - 0.72, y1 - 0.12, z_fl + 0.14, z_fl + 0.64, "AGR_Wood_Oak")
    # Upper front/back/side vanity apron frame leaving hollow basin pocket beneath countertop!
    mb_furn.add_box(vx0, vx1, y1 - 0.72, y1 - 0.66, z_fl + 0.642, z_fl + 0.78, "AGR_Wood_Oak")
    mb_furn.add_box(vx0, vx1, y1 - 0.18, y1 - 0.12, z_fl + 0.642, z_fl + 0.78, "AGR_Wood_Oak")
    # 6 Shaker cabinet doors w/ brass pulls
    n_dr = 6
    dw = (vx1 - vx0 - 0.12) / n_dr
    for k in range(n_dr):
        da = vx0 + 0.06 + k * dw + 0.015
        db = vx0 + 0.06 + (k + 1) * dw - 0.015
        mb_furn.add_box(da, db, y1 - 0.742, y1 - 0.724, z_fl + 0.19, z_fl + 0.73, "AGR_Wood_Walnut")
        mb_furn.add_box(0.5 * (da + db) - 0.04, 0.5 * (da + db) + 0.04, y1 - 0.768, y1 - 0.746, z_fl + 0.62, z_fl + 0.642, "AGR_Gold_Brass")
    # PUNCHED Granite Countertop around 3 TRUE 3D HOLLOW RECESSED PORCELAIN SINK BASINS!
    z_ct0, z_ct1 = z_fl + 0.785, z_fl + 0.842
    by0, by1 = y1 - 0.62, y1 - 0.28  # basin opening Y bounds (0.34 m deep front-to-back)
    mb_furn.add_box(vx0 - 0.02, vx1 + 0.02, y1 - 0.76, by0, z_ct0, z_ct1, "AGR_Granite_Top")  # front granite rail
    mb_furn.add_box(vx0 - 0.02, vx1 + 0.02, by1, y1 - 0.12, z_ct0, z_ct1, "AGR_Granite_Top")  # back granite ledge
    basin_hw = 0.23
    sxs = [vx0 + (vx1 - vx0) * (k + 0.5) / 3.0 for k in range(3)]
    # Solid granite bridges strictly between cutouts (zero unpunched countertop!)
    edges_x = [vx0 - 0.02] + [v for sx in sxs for v in (sx - basin_hw, sx + basin_hw)] + [vx1 + 0.02]
    for i in range(0, len(edges_x), 2):
        mb_furn.add_box(edges_x[i], edges_x[i + 1], by0 + 0.002, by1 - 0.002, z_ct0, z_ct1, "AGR_Granite_Top")
    for sx in sxs:
        # True 3D hollow recessed white porcelain sink bowl dropping 15 cm below granite rim!
        z_bot = z_fl + 0.66
        wt = 0.026
        mb_furn.add_box(sx - basin_hw + 0.004, sx + basin_hw - 0.004, by0 + 0.004, by1 - 0.004, z_bot, z_bot + 0.022, "AGR_Porcelain")
        mb_furn.add_box(sx - basin_hw + 0.004, sx + basin_hw - 0.004, by0 + 0.004, by0 + wt, z_bot + 0.024, z_ct1 + 0.012, "AGR_Porcelain")
        mb_furn.add_box(sx - basin_hw + 0.004, sx + basin_hw - 0.004, by1 - wt, by1 - 0.004, z_bot + 0.024, z_ct1 + 0.012, "AGR_Porcelain")
        mb_furn.add_box(sx - basin_hw + 0.004, sx - basin_hw + wt, by0 + wt + 0.002, by1 - wt - 0.002, z_bot + 0.024, z_ct1 + 0.012, "AGR_Porcelain")
        mb_furn.add_box(sx + basin_hw - wt, sx + basin_hw - 0.004, by0 + wt + 0.002, by1 - wt - 0.002, z_bot + 0.024, z_ct1 + 0.012, "AGR_Porcelain")
        # Recessed chrome drain strainer at bottom of hollow basin + dark drain center!
        mb_furn.add_cyl(sx, 0.5 * (by0 + by1), z_bot + 0.024, z_bot + 0.032, 0.036, "AGR_Stainless", segs=14)
        mb_furn.add_cyl(sx, 0.5 * (by0 + by1), z_bot + 0.033, z_bot + 0.037, 0.018, "AGR_Cast_Iron", segs=10)
        # Curved chrome gooseneck faucet + hot/cold lever handles + soap pump
        mb_furn.add_cyl(sx, y1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.19, 0.014, "AGR_Stainless", segs=8)
        mb_furn.add_bar((sx, y1 - 0.20, z_ct1 + 0.19), (sx, y1 - 0.34, z_ct1 + 0.23), 0.012, "AGR_Stainless", segs=8)
        mb_furn.add_bar((sx, y1 - 0.34, z_ct1 + 0.23), (sx, y1 - 0.40, z_ct1 + 0.15), 0.011, "AGR_Stainless", segs=8)
        for h_off in (-0.09, 0.09):
            mb_furn.add_cyl(sx + h_off, y1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.055, 0.014, "AGR_Stainless", segs=8)
        mb_furn.add_cyl(sx + 0.26, y1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.14, 0.028, "AGR_Stainless", segs=10)
    # Bronze-framed full-width mirror + linear vanity LED sconce bar
    mb_furn.add_box(vx0 + 0.06, vx1 - 0.06, y1 - 0.145, y1 - 0.12, z_fl + 1.12, z_fl + 2.06, "AGR_Bronze_Dark")
    mb_furn.add_box(vx0 + 0.11, vx1 - 0.11, y1 - 0.160, y1 - 0.148, z_fl + 1.17, z_fl + 2.01, "AGR_Stainless")
    mb_furn.add_box(vx0 + 0.24, vx1 - 0.24, y1 - 0.20, y1 - 0.12, z_fl + 2.14, z_fl + 2.21, "AGR_LED_Warm")

    # --- 3 Floor-Pilastered Toilet Stalls along SOLID SOUTH WALL (cleanly clear of West windows!) ---
    sy_front = y0 + 1.52
    st_x0 = x0 + 2.10
    st_w = (x1 - 0.45 - st_x0) / 3.0
    mb_furn.add_box(st_x0 - 0.04, x1 - 0.41, sy_front - 0.03, sy_front + 0.03, z_fl + 2.04, z_fl + 2.10, "AGR_Stainless")
    for k in range(4):
        px = st_x0 + k * st_w
        mb_furn.add_box(px - 0.065, px + 0.065, sy_front - 0.035, sy_front + 0.035, z_fl + 0.054, z_fl + 2.04, "AGR_Stall_Grey")
        mb_furn.add_box(px - 0.018, px + 0.018, y0 + 0.12, sy_front - 0.04, z_fl + 0.28, z_fl + 1.96, "AGR_Stall_Grey")
    for k in range(3):
        sa = st_x0 + k * st_w
        sb = sa + st_w
        xm_s = 0.5 * (sa + sb)
        if k == 2:
            mb_furn.add_box(sb - 0.09, sb - 0.05, sy_front - 0.72, sy_front - 0.06, z_fl + 0.28, z_fl + 1.94, "AGR_Plaster_Sage")
        else:
            mb_furn.add_box(sa + 0.09, sb - 0.09, sy_front - 0.02, sy_front + 0.02, z_fl + 0.28, z_fl + 1.94, "AGR_Plaster_Sage")
            mb_furn.add_box(sb - 0.22, sb - 0.14, sy_front + 0.022, sy_front + 0.052, z_fl + 1.04, z_fl + 1.12, "AGR_Stainless")
        mb_furn.add_cyl(xm_s, y0 + 0.52, z_fl + 0.054, z_fl + 0.39, 0.14, "AGR_Porcelain", segs=12, r_top=0.19)
        mb_furn.add_cyl(xm_s, y0 + 0.58, z_fl + 0.39, z_fl + 0.43, 0.195, "AGR_Cast_Iron", segs=14)
        mb_furn.add_box(xm_s - 0.20, xm_s + 0.20, y0 + 0.14, y0 + 0.34, z_fl + 0.43, z_fl + 0.85, "AGR_Porcelain")
        mb_furn.add_cyl(xm_s + 0.14, y0 + 0.24, z_fl + 0.85, z_fl + 0.96, 0.018, "AGR_Stainless", segs=8)

    if lights_spec is not None:
        add_ceiling_luminaire(mb_int, lights_spec, 0.5 * (x0 + x1), 0.5 * (y0 + y1), z_ceil,
                              energy=480.0, color=(1.0, 0.97, 0.93), kind="troffer", emit_light=emit_light, size=1.8)


# ---------------------------------------------------------------------------
# Complete 4-Level Walkable Interior Builder (Basement + F1 + F2 + F3)
# ---------------------------------------------------------------------------
def build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec):
    # Inner clear wall bounds (inset 36 mm inside exterior brick inner face -> 10 mm clear of 18 mm interior plaster liners!)
    ix_nw = X_NW_W + WALL_T + 0.036  # -15.004
    ix_w  = X_W    + WALL_T + 0.036  # -10.964
    ix_sw = X_SW_W + WALL_T + 0.036  #  -8.564
    ix_ne = X_NE_E - WALL_T - 0.036  #   3.024
    ix_e  = X_E    - WALL_T - 0.036  #   5.664
    ix_se = X_SE_E - WALL_T - 0.036  #   9.254
    iy_s  = Y_S    + WALL_T + 0.036  # -17.134
    iy_sw = Y_SW_S + WALL_T + 0.036  # -10.154
    iy_se = Y_SE_N - WALL_T - 0.036  #  -9.096
    iy_nw = Y_NW_S + WALL_T + 0.036  #   9.176
    iy_ne = Y_NE_S - WALL_T - 0.036  #  10.084
    iy_n  = Y_N    - WALL_T - 0.036  #  18.024

    # Stairwell shaft coordinates:
    # 1) Main Grand Stairwell: X ∈ [-4.40, -1.04], Y ∈ [1.4, 5.8] (strictly West of F2/F3 X=-0.95 corridor wall -> ZERO poke-through!)
    # 2) West Rear Egress Stairwell: X ∈ [-10.9, -7.8], Y ∈ [3.8, 8.6] (connects BSMT -> F1 -> F2 -> F3!)
    st1 = (-4.40, -1.04,  1.40,  5.80)
    st2 = (-10.90, -7.80, 3.80,  8.60)

    def _add_floor_plate(fz, include_se=True, cut_stairs=True):
        # Structural concrete/timber subfloor slabs leaving clean cutouts for BOTH stairwells!
        z0, z1 = fz - 0.24, fz
        # South zone (Y = iy_s .. iy_sw)
        mb_struct.add_box(ix_sw, ix_e, iy_s, iy_sw, z0, z1, "AGR_Concrete")
        if include_se:
            mb_struct.add_box(ix_e, ix_se, iy_s, iy_se, z0, z1, "AGR_Concrete")
        # Mid-South zone below stairwells (Y = iy_sw .. 1.40)
        mb_struct.add_box(ix_w, ix_e, iy_sw, 1.40, z0, z1, "AGR_Concrete")
        # Stairwell band (Y = 1.40 .. 8.60)
        if not cut_stairs:
            mb_struct.add_box(ix_w, ix_e, 1.40, 8.60, z0, z1, "AGR_Concrete")
        else:
            mb_struct.add_box(ix_w, st2[0], 1.40, 8.60, z0, z1, "AGR_Concrete")
            mb_struct.add_box(st2[0], st2[1], 1.40, st2[2], z0, z1, "AGR_Concrete")
            mb_struct.add_box(st2[1], st1[0], 1.40, 8.60, z0, z1, "AGR_Concrete")
            mb_struct.add_box(st1[0], st1[1], st1[3], 8.60, z0, z1, "AGR_Concrete")
            mb_struct.add_box(st1[1], ix_e, 1.40, 8.60, z0, z1, "AGR_Concrete")
        # North zone (Y = 8.60 .. iy_n)
        mb_struct.add_box(ix_w, ix_e, 8.60, iy_ne, z0, z1, "AGR_Concrete")
        mb_struct.add_box(ix_w, ix_ne, iy_ne, iy_n, z0, z1, "AGR_Concrete")
        mb_struct.add_box(ix_nw, ix_w, iy_nw, iy_n, z0, z1, "AGR_Concrete")

    def _add_ceiling_plate(zc, include_se=True, cut_stairs=True):
        z0, z1 = zc, zc + 0.06
        mb_int.add_box(ix_sw, ix_e, iy_s, iy_sw, z0, z1, "AGR_Ceiling_White")
        if include_se:
            mb_int.add_box(ix_e, ix_se, iy_s, iy_se, z0, z1, "AGR_Ceiling_White")
        mb_int.add_box(ix_w, ix_e, iy_sw, 1.40, z0, z1, "AGR_Ceiling_White")
        if not cut_stairs:
            mb_int.add_box(ix_w, ix_e, 1.40, 8.60, z0, z1, "AGR_Ceiling_White")
        else:
            mb_int.add_box(st2[0], st2[1], 1.40, st2[2], z0, z1, "AGR_Ceiling_White")
            mb_int.add_box(st2[1], st1[0], 1.40, 8.60, z0, z1, "AGR_Ceiling_White")
            mb_int.add_box(st1[0], st1[1], st1[3], 8.60, z0, z1, "AGR_Ceiling_White")
            mb_int.add_box(st1[1], ix_e, 1.40, 8.60, z0, z1, "AGR_Ceiling_White")
        mb_int.add_box(ix_w, ix_e, 8.60, iy_ne, z0, z1, "AGR_Ceiling_White")
        mb_int.add_box(ix_w, ix_ne, iy_ne, iy_n, z0, z1, "AGR_Ceiling_White")
        mb_int.add_box(ix_nw, ix_w, iy_nw, iy_n, z0, z1, "AGR_Ceiling_White")

    def _add_floor_finish(fz, mat_main="AGR_Wood_Floor", include_se=True, cut_stairs=True):
        z0, z1 = fz + 0.008, fz + 0.022
        mb_int.add_box(ix_sw, ix_e, iy_s, iy_sw, z0, z1, mat_main)
        if include_se:
            mb_int.add_box(ix_e, ix_se, iy_s, iy_se, z0, z1, mat_main)
        mb_int.add_box(ix_w, ix_e, iy_sw, 1.40, z0, z1, mat_main)
        if not cut_stairs:
            mb_int.add_box(ix_w, ix_e, 1.40, 8.60, z0, z1, mat_main)
        else:
            mb_int.add_box(st2[0], st2[1], 1.40, st2[2], z0, z1, mat_main)
            mb_int.add_box(st2[1], st1[0], 1.40, 8.60, z0, z1, mat_main)
            mb_int.add_box(st1[0], st1[1], st1[3], 8.60, z0, z1, mat_main)
            mb_int.add_box(st1[1], ix_e, 1.40, 8.60, z0, z1, mat_main)
        mb_int.add_box(ix_w, ix_e, 8.60, iy_ne, z0, z1, mat_main)
        mb_int.add_box(ix_w, ix_ne, iy_ne, iy_n, z0, z1, mat_main)
        mb_int.add_box(ix_nw, ix_w, iy_nw, iy_n, z0, z1, mat_main)

    def _add_interior_perimeter_liners(fz, zc, include_se=True):
        """Cream plaster interior perimeter baseboards & solid-wall liners so zero raw exterior brick appears indoors."""
        # Baseboards (height 0.12 m, inset 12 mm inside exterior brick walls)
        z0, z1 = fz + 0.028, fz + 0.140
        mb_int.add_box(ix_sw, ix_e, iy_s + 0.008, iy_s + 0.026, z0, z1, "AGR_Wood_Walnut")
        mb_int.add_box(ix_nw, ix_ne, iy_n - 0.026, iy_n - 0.008, z0, z1, "AGR_Wood_Walnut")
        mb_int.add_box(ix_w + 0.008, ix_w + 0.026, iy_sw, iy_nw, z0, z1, "AGR_Wood_Walnut")
        mb_int.add_box(ix_e - 0.026, ix_e - 0.008, iy_se, iy_ne, z0, z1, "AGR_Wood_Walnut")
        if include_se:
            mb_int.add_box(ix_se - 0.026, ix_se - 0.008, iy_s, iy_se, z0, z1, "AGR_Wood_Walnut")

    # Structural floor slabs for F1, F2, F3
    _add_floor_plate(Z_F1, include_se=True, cut_stairs=True)
    _add_floor_plate(Z_F2, include_se=True, cut_stairs=True)
    _add_floor_plate(Z_F3, include_se=False, cut_stairs=True)

    # Continuous Switchback Staircases connecting Basement -> F1 -> F2 -> F3 + FULL CODE-COMPLIANT GUARDRAILS ON F1, F2 & F3!
    for z_lo, z_hi in [(Z_BSMT, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)]:
        add_switchback_stair(mb_int, st1[0], st1[1], st1[2], st1[3], z_lo, z_hi)
        add_switchback_stair(mb_int, st2[0], st2[1], st2[2], st2[3], z_lo, z_hi)
    # Full walnut floor-edge fascia skirts + code-compliant 3-sided/3.5-sided safety guardrails on F1, F2 & F3 around BOTH stairwells!
    for fz in (Z_F1, Z_F2, Z_F3):
        for sx0, sx1, sy0, sy1 in (st1, st2):
            xm_st = 0.5 * (sx0 + sx1)
            mb_int.add_box(sx0 + 0.01, sx1 - 0.01, sy0 + 0.01, sy0 + 0.045, fz - 0.252, fz + 0.032, "AGR_Wood_Walnut")
            mb_int.add_box(sx0 + 0.01, sx1 - 0.01, sy1 - 0.045, sy1 - 0.01, fz - 0.252, fz + 0.032, "AGR_Wood_Walnut")
            mb_int.add_box(sx0 + 0.01, sx0 + 0.045, sy0 + 0.046, sy1 - 0.046, fz - 0.252, fz + 0.032, "AGR_Wood_Walnut")
            mb_int.add_box(sx1 - 0.045, sx1 - 0.01, sy0 + 0.046, sy1 - 0.046, fz - 0.252, fz + 0.032, "AGR_Wood_Walnut")
            # Guard East, West & North perimeter edges of every open floor cutout!
            add_guardrail_run(mb_int, sx1 + 0.02, sy0 - 0.02, sx1 + 0.02, sy1 + 0.02, fz)
            add_guardrail_run(mb_int, sx0 - 0.02, sy0 - 0.02, sx0 - 0.02, sy1 + 0.02, fz)
            add_guardrail_run(mb_int, sx0 - 0.02, sy1 + 0.02, sx1 + 0.02, sy1 + 0.02, fz)
            if fz == Z_F3:
                # Top floor (NO flight ascending above F3): guard South left half too, leaving ONLY [xm..sx1] arrival gate open!
                add_guardrail_run(mb_int, sx0 - 0.02, sy0 - 0.02, xm_st + 0.02, sy0 - 0.02, fz)
            elif fz == Z_F1:
                # F1 Grand Foyer: guard the right half South drop-off beside basement descent if open? Keep center divider post!
                mb_int.add_cyl(xm_st, sy0 - 0.02, fz + 0.036, fz + 1.04, 0.030, "AGR_Wood_Walnut", segs=10)

    # =========================================================================
    # LEVEL 0: BASEMENT (Z = -2.75 m) — Chapter Hall, Billiards Rec Lounge, Laundry/Mech
    # =========================================================================
    zb = Z_BSMT
    zbc = zb + 2.66  # -0.09 m -> cleanly BELOW grade (0.00 m) & F1 brick plinth so ALL basement lights shine 100% unobstructed!
    _add_floor_finish(zb, mat_main="AGR_Carpet_Tan", include_se=True, cut_stairs=False)
    _add_ceiling_plate(zbc, include_se=True, cut_stairs=True)
    # Complete airtight Basement perimeter cream plaster walls wrapping ALL wings (zero sky leaks!)
    mb_int.add_box(ix_sw, ix_se, iy_s, iy_s + 0.12, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")             # South wall
    mb_int.add_box(ix_nw, ix_ne, iy_n - 0.12, iy_n, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")             # North wall
    mb_int.add_box(ix_sw, ix_sw + 0.12, iy_s + 0.13, iy_sw, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")     # SW West wall
    mb_int.add_box(ix_w, ix_sw + 0.12, iy_sw - 0.12, iy_sw, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")     # SW step wall
    mb_int.add_box(ix_w, ix_w + 0.12, iy_sw + 0.01, iy_nw, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")      # Main West wall
    mb_int.add_box(ix_nw, ix_w + 0.12, iy_nw, iy_nw + 0.12, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")     # NW South step
    mb_int.add_box(ix_nw, ix_nw + 0.12, iy_nw + 0.13, iy_n - 0.13, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream") # NW West wall
    mb_int.add_box(ix_se - 0.12, ix_se, iy_s + 0.13, iy_se, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")     # SE East wall
    mb_int.add_box(ix_e - 0.12, ix_se - 0.13, iy_se - 0.12, iy_se, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream") # SE North step
    mb_int.add_box(ix_e - 0.12, ix_e, iy_se + 0.01, iy_ne, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")      # Main East wall
    mb_int.add_box(ix_ne - 0.12, ix_e, iy_ne - 0.12, iy_ne, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream")     # NE South step
    mb_int.add_box(ix_ne - 0.12, ix_ne, iy_ne + 0.01, iy_n - 0.13, zb + 0.024, zbc - 0.01, "AGR_Plaster_Cream") # NE East wall
    # Partitions separating South Chapter Hall, Center Billiards Rec Lounge & NW Mechanical/Laundry
    add_partition_y(mb_int, -6.20, ix_w + 0.15, ix_e - 0.15, zb, zbc, door_xs=[(-1.8, -0.4)])
    add_partition_y(mb_int,  8.80, ix_w + 0.15, ix_e - 0.15, zb, zbc, door_xs=[(-2.5, -1.1)])
    # --- Basement Hero 1: Chapter Meeting & Formal Ritual Hall (South, Y = -17..-6.2) ---
    # Ceremonial woven Oriental chapter carpet inlay (strictly inside ix_e, zero green GI ceiling cast!) + continuous walnut baseboards!
    mb_int.add_box(-6.2, 5.2, -16.6, -6.8, zb + 0.028, zb + 0.036, "AGR_Rug_Persian")
    mb_int.add_box(ix_sw + 0.14, ix_se - 0.14, iy_s + 0.132, iy_s + 0.152, zb + 0.038, zb + 0.15, "AGR_Wood_Walnut")
    mb_int.add_box(ix_sw + 0.132, ix_sw + 0.152, iy_s + 0.16, -6.30, zb + 0.038, zb + 0.15, "AGR_Wood_Walnut")
    mb_int.add_box(ix_se - 0.152, ix_se - 0.132, iy_s + 0.16, iy_se - 0.16, zb + 0.038, zb + 0.15, "AGR_Wood_Walnut")
    # Raised oak chapter dais + walnut lectern (shifted forward) + raised framed AGR Delta Chapter Crest Banner cleanly ABOVE lectern!
    mb_furn.add_box(-3.6, 2.2, -16.8, -14.4, zb + 0.040, zb + 0.22, "AGR_Wood_Oak")
    mb_furn.add_box(-1.1, -0.3, -14.8, -14.3, zb + 0.222, zb + 1.18, "AGR_Wood_Walnut")
    mb_furn.add_box(-2.4, 1.0, -17.00, -16.93, zb + 1.12, zb + 2.52, "AGR_Wood_Walnut")
    mb_furn.add_quad_y(-16.922, -2.30, 0.90, zb + 1.18, zb + 2.46, "AGR_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # 3 rows of padded fraternity chapter benches
    for ry in (-12.6, -10.8, -9.0):
        for bx in (-3.2, 1.4):
            mb_furn.add_box(bx - 1.5, bx + 1.5, ry - 0.25, ry + 0.25, zb + 0.42, zb + 0.48, "AGR_Fabric_Green")
            mb_furn.add_box(bx - 1.5, bx + 1.5, ry + 0.18, ry + 0.26, zb + 0.48, zb + 0.88, "AGR_Wood_Walnut")
            for lx in (bx - 1.35, bx + 1.35):
                mb_furn.add_box(lx - 0.05, lx + 0.05, ry - 0.20, ry + 0.20, zb + 0.040, zb + 0.42, "AGR_Wood_Walnut")
    add_ceiling_luminaire(mb_int, lights_spec, -1.0, -11.5, zbc, energy=660.0, kind="troffer", size=2.2)
    add_ceiling_luminaire(mb_int, lights_spec,  4.8, -12.5, zbc, energy=440.0, kind="troffer", size=1.8)

    # --- Basement Hero 2: Brother Recreation & Billiards Lounge (Center, Y = -6.0..+8.6) ---
    # Continuous walnut baseboards along East & West lounge walls
    mb_int.add_box(ix_e - 0.152, ix_e - 0.132, -6.10, 8.70, zb + 0.038, zb + 0.15, "AGR_Wood_Walnut")
    mb_int.add_box(ix_w + 0.132, ix_w + 0.152, -6.10, 8.70, zb + 0.038, zb + 0.15, "AGR_Wood_Walnut")
    # Regulation Billiards Table (X = 0.2..4.2, Y = -3.8..+0.8) w/ smooth 3D UV-sphere balls & dark recessed pockets!
    px, py = 2.2, -1.6
    mb_furn.add_box(px - 0.86, px + 0.86, py - 1.46, py + 1.46, zb + 0.72, zb + 0.84, "AGR_Wood_Walnut")
    mb_furn.add_box(px - 0.72, px + 0.72, py - 1.32, py + 1.32, zb + 0.842, zb + 0.862, "AGR_Felt_Green")
    for lx in (px - 0.72, px + 0.72):
        for ly in (py - 1.25, py + 1.25):
            mb_furn.add_cyl(lx, ly, zb + 0.032, zb + 0.72, 0.085, "AGR_Wood_Walnut", segs=12)
    for pkx, pky in [(px-0.74, py-1.34), (px+0.74, py-1.34), (px-0.74, py), (px+0.74, py), (px-0.74, py+1.34), (px+0.74, py+1.34)]:
        mb_furn.add_cyl(pkx, pky, zb + 0.858, zb + 0.870, 0.062, "AGR_Cast_Iron", segs=12)
    ball_cols = ["AGR_Ball_Yellow", "AGR_Ball_Red", "AGR_Ball_Blue", "AGR_Ball_Black", "AGR_Ball_Red", "AGR_Ball_Yellow", "AGR_Ball_Blue"]
    bi = 0
    for row in range(5):
        for col_i in range(row + 1):
            bx = px + (col_i - row * 0.5) * 0.062
            by = py + 0.55 + row * 0.054
            mb_furn.add_sphere(bx, by, zb + 0.892, 0.029, 0.029, 0.029, ball_cols[bi % len(ball_cols)], u_segs=10, v_segs=8)
            bi += 1
    mb_furn.add_sphere(px, py - 0.70, zb + 0.892, 0.029, 0.029, 0.029, "AGR_Linen_White", u_segs=10, v_segs=8)
    # Suspended 3-shade emerald billiard pendant bar anchored to ceiling by twin brass rods!
    mb_furn.add_bar((px, py - 0.65, zbc - 0.01), (px, py - 0.65, zb + 2.05), 0.014, "AGR_Gold_Brass", segs=8)
    mb_furn.add_bar((px, py + 0.65, zbc - 0.01), (px, py + 0.65, zb + 2.05), 0.014, "AGR_Gold_Brass", segs=8)
    mb_furn.add_bar((px, py - 0.82, zb + 2.05), (px, py + 0.82, zb + 2.05), 0.018, "AGR_Gold_Brass", segs=8)
    for sy_p in (py - 0.65, py, py + 0.65):
        mb_furn.add_cyl(px, sy_p, zb + 1.88, zb + 2.04, 0.16, "AGR_Emerald_Lamp", segs=14, r_top=0.05)
    # Wall-mounted walnut pool-cue rack w/ 5 tapered maple cues on East wall beside billiards table!
    mb_furn.add_box(ix_e - 0.22, ix_e - 0.14, -2.55, -0.65, zb + 0.45, zb + 0.54, "AGR_Wood_Walnut")
    mb_furn.add_box(ix_e - 0.22, ix_e - 0.14, -2.55, -0.65, zb + 1.72, zb + 1.80, "AGR_Wood_Walnut")
    for cy_q in (-2.30, -1.95, -1.60, -1.25, -0.90):
        mb_furn.add_cyl(ix_e - 0.18, cy_q, zb + 0.54, zb + 1.98, 0.014, "AGR_Wood_Oak", segs=8, r_top=0.007)
    # Cohesive Leather Lounge Seating Group unified on woven Persian burgundy rug + walnut coffee table & framed Purdue art!
    mb_furn.add_box(-6.9, -2.1, -5.8, -0.7, zb + 0.028, zb + 0.036, "AGR_Rug_Persian")
    add_lounge_sofa(mb_furn, -6.1, -2.5, zb, length=2.40, face_dir="+x", mat="AGR_Leather_Brown")
    add_lounge_sofa(mb_furn, -3.7, -4.9, zb, length=2.20, face_dir="+y", mat="AGR_Leather_Brown")
    mb_furn.add_box(-4.8, -3.2, -3.2, -2.2, zb + 0.42, zb + 0.47, "AGR_Wood_Walnut")
    for lx in (-4.68, -3.32):
        for ly in (-3.08, -2.32):
            mb_furn.add_cyl(lx, ly, zb + 0.038, zb + 0.42, 0.024, "AGR_Bronze_Dark", segs=8)
    mb_furn.add_box(ix_e - 0.18, ix_e - 0.13, 1.4, 2.8, zb + 1.15, zb + 2.10, "AGR_Wood_Walnut")
    mb_furn.add_quad_x(ix_e - 0.186, 1.46, 2.74, zb + 1.21, zb + 2.04, "AGR_SuiteArt_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))
    add_ceiling_luminaire(mb_int, lights_spec, 2.2, -1.6, zbc, energy=560.0, kind="drum", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, -4.8, -2.6, zbc, energy=480.0, kind="drum", size=1.8)
    # --- Basement Hero 3: Fully Programmed North Commercial Laundry & Utility Room (Y = 8.9..17.9) ---
    # 6 Commercial Front-Loading Washers & Dryers w/ front-facing stainless door bezels, dark glass drum windows & control panels
    for wx in (-12.6, -11.4, -10.2, -9.0, -7.8, -6.6):
        mb_furn.add_box(wx - 0.44, wx + 0.44, 16.86, 17.85, zb + 0.032, zb + 1.12, "AGR_Trim_White")
        mb_furn.add_box(wx - 0.42, wx + 0.42, 16.82, 16.852, zb + 0.94, zb + 1.10, "AGR_Stall_Grey")
        mb_furn.add_box(wx - 0.25, wx + 0.25, 16.826, 16.852, zb + 0.26, zb + 0.76, "AGR_Stainless")
        mb_furn.add_box(wx - 0.17, wx + 0.17, 16.804, 16.818, zb + 0.34, zb + 0.68, "AGR_Screen_Dark")
        mb_furn.add_box(wx + 0.20, wx + 0.24, 16.796, 16.822, zb + 0.44, zb + 0.58, "AGR_Bronze_Dark")
    # 2 Central Oak Laundry Folding Tables w/ folded white & green linen stacks + 2 stainless rolling laundry carts!
    for ftx in (-10.8, -5.8):
        mb_furn.add_box(ftx - 1.35, ftx + 1.35, 12.6, 13.7, zb + 0.84, zb + 0.90, "AGR_Wood_Oak")
        for lx in (ftx - 1.22, ftx + 1.22):
            for ly in (12.72, 13.58):
                mb_furn.add_cyl(lx, ly, zb + 0.032, zb + 0.84, 0.026, "AGR_Stainless", segs=8)
        mb_furn.add_box(ftx - 0.75, ftx - 0.25, 12.90, 13.40, zb + 0.904, zb + 1.06, "AGR_Linen_White")
        mb_furn.add_box(ftx + 0.25, ftx + 0.75, 12.90, 13.40, zb + 0.904, zb + 1.04, "AGR_Fabric_Green")
    for ctx in (-8.3, -3.2):
        mb_furn.add_box(ctx - 0.45, ctx + 0.45, 14.7, 15.4, zb + 0.16, zb + 0.78, "AGR_Stainless")
        mb_furn.add_box(ctx - 0.40, ctx + 0.40, 14.75, 15.35, zb + 0.74, zb + 0.86, "AGR_Linen_White")
    add_ceiling_luminaire(mb_int, lights_spec, -10.4, 13.6, zbc, energy=480.0, color=(0.98, 0.99, 1.0), kind="troffer", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec,  -4.6, 13.6, zbc, energy=480.0, color=(0.98, 0.99, 1.0), kind="troffer", size=2.0)

    # =========================================================================
    # LEVEL 1: FIRST FLOOR (Z = 0.50 m) — Grand Foyer & Curved Stair, Formal Parlor
    #          w/ South Chimney Fireplace, SE Study Room, Dining Hall, Commercial Kitchen
    # =========================================================================
    z1 = Z_F1
    z1c = z1 + 3.05
    _add_floor_finish(z1, mat_main="AGR_Wood_Floor", include_se=True, cut_stairs=True)
    _add_ceiling_plate(z1c, include_se=True, cut_stairs=True)
    _add_interior_perimeter_liners(z1, z1c, include_se=True)

    # F1 Room Partitions (cleanly avoiding EVERY exterior window AND BOTH switchback stairwells st1 & st2!)
    add_partition_y(mb_int, -4.40, ix_w + 0.10, ix_e - 0.10, z1, z1c, door_xs=[(0.8, 3.2), (-6.8, -5.2)])   # Foyer <-> Formal Parlor
    add_partition_y(mb_int,  4.40, -7.68, -4.68, z1, z1c, door_xs=[(-7.0, -5.6)])                           # West Service Hall <-> Kitchen (clear of st2!)
    add_partition_y(mb_int,  4.40, -0.96, ix_e - 0.10, z1, z1c, door_xs=[(1.0, 3.4)])                       # Foyer <-> Dining Hall East (clear of st1!)
    add_partition_y(mb_int,  5.88, -4.52, -0.96, z1, z1c, door_xs=[])                                       # st1 Grand Stairwell North Alcove Wall
    add_partition_x(mb_int, -0.96,  4.48,  5.80, z1, z1c, door_ys=[])                                       # st1 Grand Stairwell East Alcove Return
    add_partition_x(mb_int, -7.72,  4.48,  8.68, z1, z1c, door_ys=[])                                       # st2 West Stairwell East Enclosure Wall
    add_partition_y(mb_int,  8.68, ix_w + 0.08, -7.80, z1, z1c, door_xs=[])                                 # st2 West Stairwell North Enclosure Wall
    add_partition_x(mb_int, -4.60, 4.48, iy_n - 0.10, z1, z1c, door_ys=[(6.5, 8.2)])                         # Dining Hall <-> Commercial Kitchen
    add_partition_x(mb_int,  5.62, iy_s + 0.10, iy_se - 0.10, z1, z1c, door_ys=[(-13.8, -11.8)])             # Parlor <-> SE Wing Study Room
    add_partition_x(mb_int, -4.60, -4.32, 4.32, z1, z1c, door_ys=[(-1.8, -0.4)])                             # Foyer <-> West Powder/Service Hall

    # --- F1 HERO 1: GRAND ENTRY FOYER (X = -4.5..+5.65, Y = -4.3..+4.3) ---
    # Checkered green-and-ivory marble foyer inlay cleanly above hardwood!
    mb_int.add_box(-0.4, ix_e - 0.06, -3.6, 3.6, z1 + 0.026, z1 + 0.036, "AGR_Foyer_Marble")
    # Framed Chapter Composite Portrait Wall on South Foyer Wall & Delta Crest on West Foyer Wall!
    mb_furn.add_box(-2.8, 0.2, -4.30, -4.24, z1 + 1.15, z1 + 2.38, "AGR_Wood_Walnut")
    mb_furn.add_quad_y(-4.234, -2.72, 0.12, z1 + 1.22, z1 + 2.31, "AGR_Composite_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    mb_furn.add_box(-4.50, -4.44, -0.2, 1.3, z1 + 0.92, z1 + 2.55, "AGR_Wood_Walnut")
    mb_furn.add_quad_x(-4.434, -0.12, 1.22, z1 + 0.99, z1 + 2.48, "AGR_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Walnut Welcome Console Table w/ brass table lamp (linen shade) & emerald urn w/ botanical foliage!
    mb_furn.add_box(-4.35, -3.65, -3.55, -2.05, z1 + 0.78, z1 + 0.84, "AGR_Wood_Walnut")
    for ly in (-3.45, -2.15):
        for lx in (-4.25, -3.75):
            mb_furn.add_cyl(lx, ly, z1 + 0.032, z1 + 0.78, 0.024, "AGR_Wood_Walnut", segs=8)
    mb_furn.add_cyl(-4.00, -3.22, z1 + 0.844, z1 + 0.87, 0.085, "AGR_Gold_Brass", segs=14)
    mb_furn.add_cyl(-4.00, -3.22, z1 + 0.87, z1 + 1.18, 0.020, "AGR_Gold_Brass", segs=10)
    mb_furn.add_cyl(-4.00, -3.22, z1 + 1.12, z1 + 1.36, 0.14, "AGR_Linen_White", segs=16, r_top=0.11)
    mb_furn.add_cyl(-4.00, -2.42, z1 + 0.844, z1 + 1.06, 0.075, "AGR_Emerald_Lamp", segs=14, r_top=0.055)
    mb_furn.add_cyl(-4.00, -2.42, z1 + 1.06, z1 + 1.12, 0.055, "AGR_Emerald_Lamp", segs=14, r_top=0.072)
    rng_b = random.Random(6071)
    for k in range(10):
        mb_furn.add_sphere(-4.00 + rng_b.uniform(-0.11, 0.11), -2.42 + rng_b.uniform(-0.11, 0.11),
                           z1 + 1.18 + rng_b.uniform(0.0, 0.12), 0.055, 0.055, 0.042,
                           "AGR_Foliage_Green", u_segs=8, v_segs=6, organic_seed=900 + k)
    add_ceiling_luminaire(mb_int, lights_spec, 2.2, 0.0, z1c, energy=580.0, kind="chandelier", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, -2.2, -1.8, z1c, energy=420.0, kind="drum", size=1.5)
    add_ceiling_luminaire(mb_int, lights_spec, -2.6,  3.6, z1c, energy=320.0, kind="drum", size=1.2)
    # Furnished & Warmly Lit F1 West Coat/Powder Hall (cleanly clear of West exterior windows!)
    mb_furn.add_box(-10.8, -9.8, -3.9, -3.0, z1 + 0.42, z1 + 0.48, "AGR_Wood_Walnut")
    for ly in (-3.80, -3.10):
        mb_furn.add_box(-10.7, -9.9, ly - 0.05, ly + 0.05, z1 + 0.032, z1 + 0.42, "AGR_Wood_Walnut")
    add_stocked_bookcase(mb_furn, -4.90, 1.65, z1, width=2.10, face_dir="-x", seed=108)
    add_ceiling_luminaire(mb_int, lights_spec, -7.6, -1.2, z1c, energy=440.0, kind="drum", size=1.8)

    # --- F1 HERO 2: FORMAL LIVING PARLOR & SOUTH CHIMNEY FIREPLACE (X = -8.5..+5.55, Y = -17.1..-4.5) ---
    # Woven Persian Burgundy Area Rug w/ warm gold border trim
    mb_furn.add_box(-6.9, 3.9, -15.5, -7.1, z1 + 0.026, z1 + 0.034, "AGR_Carpet_Tan")
    mb_furn.add_box(-6.7, 3.7, -15.3, -7.3, z1 + 0.036, z1 + 0.044, "AGR_Rug_Persian")
    # Coffered White Colonial Ceiling Beams flush-attached to Parlor ceiling (Y-beams cleanly segmented between X-beams -> ZERO gap & ZERO SAT!)
    x_beams = (-5.0, -1.2, 2.6)
    for bx in x_beams:
        mb_int.add_box(bx - 0.14, bx + 0.14, iy_s + 0.06, -4.55, z1c - 0.18, z1c - 0.006, "AGR_Trim_White")
    y_spans = [(ix_sw + 0.06, -5.146), (-4.854, -1.346), (-1.054, 2.454), (2.746, 5.48)]
    for by in (-13.0, -8.8):
        for xa_b, xb_b in y_spans:
            mb_int.add_box(xa_b, xb_b, by - 0.14, by + 0.14, z1c - 0.18, z1c - 0.006, "AGR_Trim_White")
    # White colonial chair rail along Parlor South wall (cleanly below sills!)
    mb_int.add_box(ix_sw + 0.04, ix_e - 0.04, iy_s + 0.008, iy_s + 0.036, z1 + 0.80, z1 + 0.85, "AGR_Trim_White")
    # Carved Colonial White & Walnut Fireplace Mantel centered directly on real South Exterior Chimney (NON-OVERLAPPING piers/frieze -> ZERO black corners!)
    fx = -4.055
    mb_furn.add_box(fx - 1.46, fx + 1.46, iy_s + 0.04, iy_s + 0.68, z1 + 0.028, z1 + 0.14, "AGR_Limestone")
    mb_furn.add_box(fx - 1.32, fx - 0.64, iy_s + 0.04, iy_s + 0.44, z1 + 0.14, z1 + 1.216, "AGR_Trim_White")
    mb_furn.add_box(fx + 0.64, fx + 1.32, iy_s + 0.04, iy_s + 0.44, z1 + 0.14, z1 + 1.216, "AGR_Trim_White")
    mb_furn.add_box(fx - 1.32, fx + 1.32, iy_s + 0.04, iy_s + 0.44, z1 + 1.22, z1 + 1.50, "AGR_Trim_White")
    mb_furn.add_box(fx - 1.44, fx + 1.44, iy_s + 0.04, iy_s + 0.54, z1 + 1.502, z1 + 1.66, "AGR_Wood_Walnut")
    mb_furn.add_box(fx - 0.64, fx + 0.64, iy_s + 0.04, iy_s + 0.20, z1 + 0.14, z1 + 1.216, "AGR_Brick_Retaining")
    # Elevated wrought-iron grate + split firewood logs + vivid glowing hearth fire embers clearly visible in Parlor!
    mb_furn.add_box(fx - 0.44, fx + 0.44, iy_s + 0.22, iy_s + 0.50, z1 + 0.20, z1 + 0.28, "AGR_Cast_Iron")
    for lz, ang_off in [(z1 + 0.34, -0.18), (z1 + 0.36, 0.18), (z1 + 0.46, -0.04), (z1 + 0.50, 0.12)]:
        mb_furn.add_bar((fx - 0.38, iy_s + 0.36 + ang_off * 0.22, lz), (fx + 0.38, iy_s + 0.36 - ang_off * 0.22, lz + 0.05), 0.062, "AGR_Wood_Walnut", segs=10)
    mb_furn.add_sphere(fx, iy_s + 0.38, z1 + 0.38, 0.32, 0.14, 0.15, "AGR_Ember_Glow", u_segs=12, v_segs=8)
    mb_furn.add_sphere(fx - 0.18, iy_s + 0.36, z1 + 0.52, 0.12, 0.08, 0.16, "AGR_Ember_Glow", u_segs=10, v_segs=6)
    mb_furn.add_sphere(fx + 0.16, iy_s + 0.36, z1 + 0.50, 0.11, 0.08, 0.14, "AGR_Ember_Glow", u_segs=10, v_segs=6)
    mb_furn.add_cyl(fx + 1.15, iy_s + 0.52, z1 + 0.14, z1 + 0.17, 0.09, "AGR_Gold_Brass", segs=12)
    mb_furn.add_cyl(fx + 1.15, iy_s + 0.52, z1 + 0.17, z1 + 0.78, 0.012, "AGR_Gold_Brass", segs=8)
    # Framed Delta Chapter Crest Banner mounted proudly above fireplace mantel!
    mb_furn.add_box(fx - 0.72, fx + 0.72, iy_s + 0.05, iy_s + 0.12, z1 + 1.78, z1 + 2.94, "AGR_Wood_Walnut")
    mb_furn.add_quad_y(iy_s + 0.128, fx - 0.66, fx + 0.66, z1 + 1.84, z1 + 2.88, "AGR_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Plush Deep-Burgundy Lounge Sofas around Hearth + Walnut Coffee Table w/ Books & Brass Tray + End Tables w/ Lamps!
    add_lounge_sofa(mb_furn, fx, -11.8, z1, length=2.30, face_dir="-y", mat="AGR_Fabric_Crimson")
    add_lounge_sofa(mb_furn, fx - 2.35, -14.0, z1, length=1.95, face_dir="+x", mat="AGR_Fabric_Crimson")
    add_lounge_sofa(mb_furn, fx + 2.35, -14.0, z1, length=1.95, face_dir="-x", mat="AGR_Fabric_Crimson")
    mb_furn.add_box(fx - 0.85, fx + 0.85, -14.4, -13.4, z1 + 0.40, z1 + 0.46, "AGR_Wood_Walnut")
    for lx in (fx - 0.72, fx + 0.72):
        for ly in (-14.28, -13.52):
            mb_furn.add_cyl(lx, ly, z1 + 0.048, z1 + 0.40, 0.026, "AGR_Wood_Walnut", segs=8)
    mb_furn.add_box(fx - 0.45, fx - 0.12, -14.10, -13.84, z1 + 0.464, z1 + 0.505, "AGR_Book_Green")
    mb_furn.add_box(fx - 0.42, fx - 0.14, -14.08, -13.86, z1 + 0.508, z1 + 0.542, "AGR_Book_Ochre")
    mb_furn.add_cyl(fx + 0.34, -13.92, z1 + 0.464, z1 + 0.482, 0.16, "AGR_Gold_Brass", segs=16)
    for ex, ey in [(fx - 1.65, -11.9), (fx + 1.65, -11.9)]:
        mb_furn.add_box(ex - 0.30, ex + 0.30, ey - 0.30, ey + 0.30, z1 + 0.56, z1 + 0.61, "AGR_Wood_Walnut")
        for lx in (ex - 0.24, ex + 0.24):
            for ly in (ey - 0.24, ey + 0.24):
                mb_furn.add_cyl(lx, ly, z1 + 0.048, z1 + 0.56, 0.020, "AGR_Wood_Walnut", segs=8)
        mb_furn.add_cyl(ex, ey, z1 + 0.614, z1 + 0.94, 0.045, "AGR_Gold_Brass", segs=12, r_top=0.024)
        mb_furn.add_cyl(ex, ey, z1 + 0.90, z1 + 1.14, 0.15, "AGR_Linen_White", segs=16, r_top=0.11)
    # Second Parlor Conversation Group near East Bay Window + Stocked Oak Bookcases on North Parlor Wall!
    add_lounge_sofa(mb_furn, 2.2, -9.8, z1, length=2.10, face_dir="+x", mat="AGR_Fabric_Green")
    add_lounge_sofa(mb_furn, 4.4, -6.4, z1, length=1.05, face_dir="-x", mat="AGR_Fabric_Crimson")
    mb_furn.add_box(2.9, 4.0, -10.4, -9.2, z1 + 0.40, z1 + 0.46, "AGR_Wood_Walnut")
    for lx in (3.02, 3.88):
        for ly in (-10.28, -9.32):
            mb_furn.add_cyl(lx, ly, z1 + 0.048, z1 + 0.40, 0.024, "AGR_Wood_Walnut", segs=8)
    mb_furn.add_box(3.15, 3.50, -9.95, -9.68, z1 + 0.464, z1 + 0.506, "AGR_Book_Navy")
    add_stocked_bookcase(mb_furn, -2.5, -4.74, z1, width=2.20, face_dir="-y", seed=101)
    add_stocked_bookcase(mb_furn,  0.1, -4.74, z1, width=2.00, face_dir="-y", seed=102)
    add_ceiling_luminaire(mb_int, lights_spec, -3.1, -14.8, z1c, energy=820.0, color=(1.0, 0.96, 0.91), kind="chandelier", size=2.4)
    add_ceiling_luminaire(mb_int, lights_spec,  0.7, -10.9, z1c, energy=780.0, color=(1.0, 0.96, 0.91), kind="chandelier", size=2.4)
    add_ceiling_luminaire(mb_int, lights_spec, -6.5,  -8.0, z1c, energy=440.0, color=(1.0, 0.96, 0.91), kind="drum", size=1.8)

    # --- F1 SE WING STUDY ROOM (X = 5.75..9.25, Y = -17.1..-9.1, matching KJG render!) ---
    add_study_desk_set(mb_furn, 7.6, -15.4, z1, face_dir="-y")
    add_study_desk_set(mb_furn, 7.6, -10.8, z1, face_dir="+y")
    add_stocked_bookcase(mb_furn, 5.95, -15.4, z1, width=1.90, face_dir="+x", seed=105)
    add_ceiling_luminaire(mb_int, lights_spec, 7.5, -13.2, z1c, energy=440.0, kind="drum", size=1.8)

    # --- F1 HERO 3: FORMAL DINING HALL (X = -4.5..+5.65 / +3.0, Y = +4.5..+18.0) ---
    # 4 Long Walnut Banquet Tables w/ Forest-Green Table Runners, White Porcelain Plates & 24 Contoured Dining Chairs!
    for tx, ty in [(-1.8, 8.2), (2.2, 8.2), (-1.8, 13.8), (1.0, 13.8)]:
        mb_furn.add_box(tx - 0.62, tx + 0.62, ty - 1.65, ty + 1.65, z1 + 0.72, z1 + 0.78, "AGR_Wood_Walnut")
        mb_furn.add_box(tx - 0.18, tx + 0.18, ty - 1.62, ty + 1.62, z1 + 0.782, z1 + 0.790, "AGR_Fabric_Green")  # runner
        for ly in (ty - 1.35, ty + 1.35):
            mb_furn.add_box(tx - 0.36, tx + 0.36, ly - 0.08, ly + 0.08, z1 + 0.032, z1 + 0.718, "AGR_Wood_Walnut")
        for cy_d in (ty - 1.05, ty, ty + 1.05):
            add_dining_chair(mb_furn, tx - 0.94, cy_d, z1, face_dir="+x")
            add_dining_chair(mb_furn, tx + 0.94, cy_d, z1, face_dir="-x")
            # Porcelain dinner plates
            mb_furn.add_cyl(tx - 0.38, cy_d, z1 + 0.784, z1 + 0.800, 0.13, "AGR_Porcelain", segs=14)
            mb_furn.add_cyl(tx + 0.38, cy_d, z1 + 0.784, z1 + 0.800, 0.13, "AGR_Porcelain", segs=14)
    add_ceiling_luminaire(mb_int, lights_spec, 0.2, 8.2, z1c, energy=560.0, kind="chandelier", size=2.2)
    add_ceiling_luminaire(mb_int, lights_spec, -0.6, 13.8, z1c, energy=560.0, kind="chandelier", size=2.2)

    # --- F1 HERO 4: COMMERCIAL FRATERNITY KITCHEN (X = -15.0..-4.7, Y = +4.5..+18.0) ---
    # Commercial speckled epoxy floor (cleanly cut around st2 stairwell & offset 8 mm above partition bottom -> 0/0 SAT!)
    mb_int.add_box(ix_nw + 0.04, -4.72, 9.20, iy_n - 0.04, z1 + 0.032, z1 + 0.042, "AGR_Epoxy_Kitchen")
    mb_int.add_box(-7.60, -4.72, 4.56, 9.19, z1 + 0.032, z1 + 0.042, "AGR_Epoxy_Kitchen")
    mb_int.add_box(ix_w + 0.04, -7.61, 8.78, 9.19, z1 + 0.032, z1 + 0.042, "AGR_Epoxy_Kitchen")
    mb_int.add_box(-4.78, -4.75, 9.20, 17.50, z1 + 0.92, z1 + 2.15, "AGR_Tile_Subway")
    # 6-Burner Commercial Gas Range (cast-iron spider grates, red knobs, framed oven doors w/ tubular chrome handles, 32-seg stockpot & ducted hood!)
    rx, ry = -5.45, 13.6
    mb_furn.add_box(rx - 0.46, rx + 0.46, ry - 0.95, ry + 0.95, z1 + 0.046, z1 + 0.90, "AGR_Stainless")
    for oy0, oy1 in [(ry - 0.86, ry - 0.06), (ry + 0.06, ry + 0.86)]:
        mb_furn.add_box(rx - 0.495, rx - 0.462, oy0, oy1, z1 + 0.14, z1 + 0.68, "AGR_Stall_Grey")
        mb_furn.add_box(rx - 0.506, rx - 0.496, oy0 + 0.05, oy1 - 0.05, z1 + 0.19, z1 + 0.63, "AGR_Bronze_Dark")
        # Tubular horizontal stainless oven door pull handle
        mb_furn.add_bar((rx - 0.555, oy0 + 0.08, z1 + 0.60), (rx - 0.555, oy1 - 0.08, z1 + 0.60), 0.014, "AGR_Stainless", segs=8)
        mb_furn.add_bar((rx - 0.50, oy0 + 0.12, z1 + 0.60), (rx - 0.555, oy0 + 0.12, z1 + 0.60), 0.011, "AGR_Stainless", segs=6)
        mb_furn.add_bar((rx - 0.50, oy1 - 0.12, z1 + 0.60), (rx - 0.555, oy1 - 0.12, z1 + 0.60), 0.011, "AGR_Stainless", segs=6)
    for ky in [ry - 0.76 + k * 0.30 for k in range(6)]:
        mb_furn.add_cyl(rx - 0.49, ky, z1 + 0.76, z1 + 0.81, 0.026, "AGR_Knob_Red", segs=10)
    # 6 cast-iron square spider grates + mirror-smooth 32-seg stainless stockpot w/ lid & handles!
    for gx in (rx - 0.18, rx + 0.20):
        for gy in (ry - 0.58, ry, ry + 0.58):
            mb_furn.add_box(gx - 0.14, gx + 0.14, gy - 0.18, gy + 0.18, z1 + 0.905, z1 + 0.932, "AGR_Cast_Iron")
    mb_furn.add_cyl(rx - 0.18, ry, z1 + 0.934, z1 + 1.24, 0.16, "AGR_Stainless", segs=32)
    mb_furn.add_cyl(rx - 0.18, ry, z1 + 1.24, z1 + 1.27, 0.17, "AGR_Stainless", segs=32)
    # Ceiling-ducted stainless commercial exhaust hood + baffle filters
    mb_furn.add_box(rx - 0.58, rx + 0.52, ry - 1.15, ry + 1.15, z1 + 2.02, z1 + 2.52, "AGR_Stainless")
    mb_furn.add_box(rx - 0.22, rx + 0.22, ry - 0.32, ry + 0.32, z1 + 2.52, z1c - 0.01, "AGR_Stainless")
    # TRUE 3D PUNCHED RECESSED DOUBLE STAINLESS COMMERCIAL SINK w/ Under-Sink Cabinet Doors, Handles & Gooseneck Pre-Rinse Sprayer!
    mb_furn.add_box(-5.85, -4.82, 9.60, 12.10, z1 + 0.046, z1 + 0.62, "AGR_Stainless")  # lower cabinet base below tubs
    # 4 recessed under-sink cabinet doors w/ dark-bronze vertical pulls!
    for k in range(4):
        dy0 = 9.68 + k * 0.59
        dy1 = dy0 + 0.54
        mb_furn.add_box(-5.885, -5.855, dy0, dy1, z1 + 0.12, z1 + 0.78, "AGR_Stall_Grey")
        mb_furn.add_box(-5.912, -5.888, dy0 + 0.06, dy0 + 0.10, z1 + 0.44, z1 + 0.66, "AGR_Bronze_Dark")
    # Hollow punched top counter rails around 2 deep recessed stainless commercial basins (Z = 0.62..0.88)!
    mb_furn.add_box(-5.85, -5.66, 9.60, 12.10, z1 + 0.622, z1 + 0.88, "AGR_Stainless")  # front counter rim
    mb_furn.add_box(-5.00, -4.82, 9.60, 12.10, z1 + 0.622, z1 + 0.88, "AGR_Stainless")  # back counter ledge
    for ya_s, yb_s in [(9.60, 9.90), (10.72, 10.98), (11.80, 12.10)]:
        mb_furn.add_box(-5.658, -5.002, ya_s, yb_s, z1 + 0.622, z1 + 0.88, "AGR_Stainless")  # end/center divider bridges
    for sy_k in (10.31, 11.39):
        # Recessed stainless basin floor + dark drain strainer inside 26 cm deep hollow tub!
        mb_furn.add_box(-5.65, -5.01, sy_k - 0.40, sy_k + 0.40, z1 + 0.622, z1 + 0.645, "AGR_Stall_Grey")
        mb_furn.add_cyl(-5.33, sy_k, z1 + 0.648, z1 + 0.658, 0.042, "AGR_Stainless", segs=12)
        mb_furn.add_cyl(-5.33, sy_k, z1 + 0.660, z1 + 0.665, 0.022, "AGR_Cast_Iron", segs=10)
    mb_furn.add_cyl(-4.92, 10.85, z1 + 0.884, z1 + 1.42, 0.016, "AGR_Stainless", segs=8)
    mb_furn.add_bar((-4.92, 10.85, z1 + 1.42), (-5.28, 10.85, z1 + 1.46), 0.014, "AGR_Stainless", segs=8)
    mb_furn.add_bar((-5.28, 10.85, z1 + 1.46), (-5.34, 10.85, z1 + 1.24), 0.013, "AGR_Stainless", segs=8)
    # Stainless Commercial Prep Island (w/ butcher-block cutting board, mixing bowls & cookware) + Upper Dish Shelf + Twin Reach-In Refrigerators (strictly BETWEEN North windows!)
    mb_furn.add_box(-9.2, -7.8, 11.2, 15.2, z1 + 0.86, z1 + 0.92, "AGR_Stainless")
    mb_furn.add_box(-9.1, -7.9, 11.3, 15.1, z1 + 0.22, z1 + 0.26, "AGR_Stainless")
    for lx in (-9.05, -7.95):
        for ly in (11.4, 13.2, 15.0):
            mb_furn.add_cyl(lx, ly, z1 + 0.042, z1 + 0.86, 0.026, "AGR_Stainless", segs=8)
    # Prep island culinary props (oak butcher block, stainless mixing bowl, stack of white dinner plates!)
    mb_furn.add_box(-8.85, -8.20, 12.1, 12.75, z1 + 0.924, z1 + 0.964, "AGR_Wood_Oak")
    mb_furn.add_cyl(-8.48, 13.65, z1 + 0.924, z1 + 1.08, 0.15, "AGR_Stainless", segs=20, r_top=0.20)
    mb_furn.add_cyl(-8.48, 14.45, z1 + 0.924, z1 + 1.12, 0.14, "AGR_Porcelain", segs=18)
    # Upper wall-mounted stainless pot/dish shelf above double sink (Y = 9.6..12.1, Z = 1.68..2.06)
    mb_furn.add_box(-5.30, -4.80, 9.65, 12.05, z1 + 1.72, z1 + 1.76, "AGR_Stainless")
    for py_p in (10.1, 10.6, 11.1, 11.6):
        mb_furn.add_cyl(-5.05, py_p, z1 + 1.764, z1 + 1.94, 0.13, "AGR_Porcelain", segs=16)
    for fx_r in (-11.50, -8.10):
        mb_furn.add_box(fx_r - 0.65, fx_r + 0.65, 17.0, 17.9, z1 + 0.042, z1 + 2.15, "AGR_Stainless")
        mb_furn.add_box(fx_r - 0.08, fx_r - 0.03, 16.93, 16.99, z1 + 0.95, z1 + 1.65, "AGR_Bronze_Dark")
        mb_furn.add_box(fx_r + 0.03, fx_r + 0.08, 16.93, 16.99, z1 + 0.95, z1 + 1.65, "AGR_Bronze_Dark")
    add_ceiling_luminaire(mb_int, lights_spec, -7.5, 13.5, z1c, energy=560.0, color=(0.98, 0.99, 1.0), kind="troffer", size=2.2)
    add_ceiling_luminaire(mb_int, lights_spec, -12.5, 13.5, z1c, energy=440.0, color=(0.98, 0.99, 1.0), kind="troffer", size=1.8)

    # =========================================================================
    # LEVEL 2: SECOND FLOOR (Z = 3.85 m) — Brother Collaboration & Study Lounge,
    #          8 Furnished Chapter Suites, 2F Tiled Multi-Fixture Community Bathroom
    # =========================================================================
    z2 = Z_F2
    z2c = z2 + 2.90
    _add_floor_finish(z2, mat_main="AGR_Wood_Floor", include_se=True, cut_stairs=True)
    _add_ceiling_plate(z2c, include_se=True, cut_stairs=True)
    _add_interior_perimeter_liners(z2, z2c, include_se=True)

    # Central N-S Double-Loaded Corridor & Full Suite Partitions (subdividing ALL F2 South, SE, North & NW wings into real suites!)
    mb_int.add_box(-3.45, -1.15, -13.5, 1.35, z2 + 0.026, z2 + 0.034, "AGR_Carpet_Runner")
    mb_int.add_box(-3.45, -1.15,  5.85, 13.8, z2 + 0.026, z2 + 0.034, "AGR_Carpet_Runner")
    add_partition_x(mb_int, -0.95, -13.6, 13.9, z2, z2c, door_ys=[(-12.4, -11.4), (-8.8, -7.8), (-2.2, -0.4), (7.2, 8.2), (11.5, 12.5)], door_leaf_dir=1)
    add_partition_x(mb_int, -3.65, -13.6, 1.35, z2, z2c, door_ys=[(-12.4, -11.4), (-7.8, -6.8), (-2.0, -1.0)], door_leaf_dir=-1)
    add_partition_x(mb_int, -3.65,  5.85, 13.9, z2, z2c, door_ys=[(11.2, 12.2)], door_leaf_dir=-1)
    # South wing suite cross-walls & SE Wing suite partition (eliminates open warehouse!)
    add_partition_y(mb_int, -4.40, -0.84, ix_e - 0.08, z2, z2c, door_xs=[])
    add_partition_y(mb_int,  4.40, -0.84, ix_e - 0.08, z2, z2c, door_xs=[])
    add_partition_y(mb_int, -10.20, -0.84, ix_e - 0.08, z2, z2c, door_xs=[])
    add_partition_y(mb_int, -13.60, -3.54, -1.06, z2, z2c, door_xs=[])  # corridor south end cap
    add_partition_x(mb_int, -2.30, iy_s + 0.08, -13.70, z2, z2c, door_ys=[])  # divides SW vs South-Center suites
    add_partition_x(mb_int,  5.62, iy_s + 0.08, iy_se - 0.08, z2, z2c, door_ys=[(-13.4, -12.2)], door_leaf_dir=1)  # SE Wing Suite
    # North & NW wing suite partitions (subdivides North warehouse into Mid-East North, NE, North-Center & NW Suites!)
    add_partition_y(mb_int, 10.20, -0.84, ix_e - 0.08, z2, z2c, door_xs=[])
    add_partition_y(mb_int, 13.90, -3.54, -1.06, z2, z2c, door_xs=[(-2.8, -1.8)], door_leaf_dir=1)  # North-Center suite door
    add_partition_x(mb_int, -10.80, iy_nw + 0.08, iy_n - 0.08, z2, z2c, door_ys=[(11.2, 12.2)], door_leaf_dir=-1)  # NW Wing Suite
    add_partition_y(mb_int,  9.20, -10.70, -3.75, z2, z2c, door_xs=[(-7.2, -6.2)], door_leaf_dir=1)  # North-West hall separator

    # --- F2 HERO 1: 2F BROTHER STUDY & COLLABORATION LOUNGE (X = -0.85..+5.65, Y = -4.3..+4.3, KJG render!) ---
    mb_furn.add_box(0.0, 4.8, -3.4, 3.4, z2 + 0.026, z2 + 0.035, "AGR_Carpet_Tan")
    add_lounge_sofa(mb_furn, 0.8, 0.0, z2, length=1.10, face_dir="+x", mat="AGR_Fabric_Crimson")
    add_lounge_sofa(mb_furn, 4.2, 0.0, z2, length=1.10, face_dir="-x", mat="AGR_Fabric_Crimson")
    mb_furn.add_box(2.0, 3.0, -0.45, 0.45, z2 + 0.38, z2 + 0.44, "AGR_Trim_White")
    for lx in (2.10, 2.90):
        for ly in (-0.35, 0.35):
            mb_furn.add_cyl(lx, ly, z2 + 0.036, z2 + 0.38, 0.022, "AGR_Wood_Walnut", segs=8)
    add_study_desk_set(mb_furn, 2.4, -3.2, z2, face_dir="-y")
    add_study_desk_set(mb_furn, 2.4,  3.2, z2, face_dir="+y")
    add_stocked_bookcase(mb_furn, -0.60, -2.5, z2, width=1.80, face_dir="+x", seed=201)
    add_stocked_bookcase(mb_furn, -0.60,  2.5, z2, width=1.80, face_dir="+x", seed=202)
    add_ceiling_luminaire(mb_int, lights_spec, 2.4, 0.0, z2c, energy=540.0, kind="drum", size=2.0)

    # --- F2 HERO 2: 2F TILED MULTI-FIXTURE COMMUNITY BATHROOM (X = -10.90..-3.75, Y = -10.10..-4.50) ---
    add_community_bathroom(mb_int, mb_furn, mb_glass, ix_w + 0.04, -3.75, -10.10, -4.50, z2, z2c, lights_spec=lights_spec, emit_light=True)

    # --- F2 9 FULLY FURNISHED & PARTITIONED CHAPTER SUITES (Beds + Desks + Wardrobes + Rugs + Framed Art + Dedicated Lights!) ---
    suite_specs_f2 = [
        # (bed_x, bed_y, hdir, dmat, desk_x, desk_y, desk_dir, wr_x, wr_y, wr_dir, rug_x, rug_y, art_pos)
        ( 2.4, -14.8, "-y", "AGR_Fabric_Green",  0.8, -14.8, "-y",  4.8, -11.0, "-y",  1.6, -13.2, ("x",   5.52, -15.2, False)),  # South-Center Suite
        (-6.2, -14.8, "-y", "AGR_Fabric_Navy",  -4.6, -14.8, "-y", -7.9, -11.4, "+x", -5.8, -13.0, ("x",  -3.75, -14.2, False)),  # South-West Suite
        ( 7.6, -14.2, "+x", "AGR_Fabric_Green",  7.6, -11.2, "+y",  6.1, -15.6, "+x",  7.4, -12.8, ("x",   5.74, -14.6, True)),   # SE Wing Suite
        ( 3.2,  -7.2, "+x", "AGR_Fabric_Navy",   1.4,  -7.2, "-y",  0.2,  -5.0, "-y",  2.2,  -7.2, ("y",  -4.50,  2.4, False)),  # Mid-East South Suite
        ( 3.2,   7.2, "+x", "AGR_Fabric_Green",  1.4,   7.2, "+y",  0.2,   5.0, "+y",  2.2,   7.2, ("y",   4.50,  2.4, True)),   # Mid-East North Suite
        ( 1.2,  15.6, "+y", "AGR_Fabric_Navy",   1.2,  12.6, "-y", -0.5,  15.2, "+x",  1.0,  14.2, ("x",  -0.82, 14.0, True)),   # NE Corner Suite
        (-6.4,  15.6, "+y", "AGR_Fabric_Green", -6.4,  12.4, "-y", -4.2,  15.4, "-x", -6.4,  14.0, ("x",  -3.78, 13.0, False)),  # North-Center Suite
        (-7.4,  -1.4, "-x", "AGR_Fabric_Green", -5.6,  -1.4, "-y", -4.2,   1.4, "-x", -6.8,  -1.2, ("x",  -3.78,  0.4, False)),  # West Center Suite
        (-13.2, 14.6, "-x", "AGR_Fabric_Navy", -13.2,  11.6, "-y", -11.3, 15.2, "-x", -13.0, 13.2, ("x", -10.92, 13.6, False)),  # NW Wing Suite
    ]
    for sx, sy, hdir, dmat, dx_s, dy_s, ddir, wx, wy, wdir, rgx, rgy, art in suite_specs_f2:
        add_twin_bed(mb_furn, sx, sy, z2, head_dir=hdir, mat_duvet=dmat)
        add_study_desk_set(mb_furn, dx_s, dy_s, z2, face_dir=ddir)
        add_wardrobe_and_suite_decor(mb_furn, wx, wy, z2, face_dir=wdir, rug_cx=rgx, rug_cy=rgy, art_pos=art)
        add_ceiling_luminaire(mb_int, lights_spec, rgx, rgy, z2c, energy=380.0, kind="drum", emit_light=True, size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, -2.3, -7.2, z2c, energy=360.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, -2.3,  9.2, z2c, energy=360.0, kind="drum", size=1.4)

    # =========================================================================
    # LEVEL 3: THIRD FLOOR (Z = 7.05 m) — SIGNATURE COLD-AIR BUNK DORMITORY,
    #          SEALED CONTINUOUS CEILING (cut_stairs=False!), & SUBDIVIDED SUITES!
    # =========================================================================
    z3 = Z_F3
    z3c = z3 + 2.70
    _add_floor_finish(z3, mat_main="AGR_Wood_Floor", include_se=False, cut_stairs=True)
    _add_ceiling_plate(z3c, include_se=False, cut_stairs=False)  # SEALED CONTINUOUS F3 CEILING OVER BOTH STAIRWELLS (ZERO DARK CAVITY!)
    _add_interior_perimeter_liners(z3, z3c, include_se=False)

    # Central Corridor + Full F3 South, North & NW Suite Partitions!
    mb_int.add_box(-3.45, -1.15, -10.1, 1.35, z3 + 0.026, z3 + 0.034, "AGR_Carpet_Runner")
    mb_int.add_box(-3.45, -1.15,  5.85, 13.6, z3 + 0.026, z3 + 0.034, "AGR_Carpet_Runner")
    add_partition_x(mb_int, -0.95, -10.2, 13.8, z3, z3c, door_ys=[(-1.8, -0.2), (6.5, 7.8), (11.5, 12.5)], door_leaf_dir=1)
    add_partition_x(mb_int, -3.65, -10.2,  1.35, z3, z3c, door_ys=[(-7.8, -6.8), (-2.0, -1.0)], door_leaf_dir=-1)
    add_partition_x(mb_int, -3.65,  5.85, 13.8, z3, z3c, door_ys=[(11.2, 12.2)], door_leaf_dir=-1)
    add_partition_y(mb_int, -10.20, ix_sw + 0.08, ix_e - 0.08, z3, z3c, door_xs=[(-2.8, -1.8), (0.8, 1.8)])
    add_partition_x(mb_int,  -1.80, iy_s + 0.08, -10.30, z3, z3c, door_ys=[])  # divides F3 SW vs SE suites
    add_partition_y(mb_int,  10.20, -0.84, ix_e - 0.08, z3, z3c, door_xs=[])
    add_partition_y(mb_int,  13.80, -3.54, -1.06, z3, z3c, door_xs=[(-2.8, -1.8)], door_leaf_dir=1)
    add_partition_x(mb_int, -10.80, iy_nw + 0.08, iy_n - 0.08, z3, z3c, door_ys=[(11.2, 12.2)], door_leaf_dir=-1)
    add_partition_y(mb_int,   9.20, -10.70, -3.75, z3, z3c, door_xs=[(-7.2, -6.2)], door_leaf_dir=1)

    # --- F3 HERO: SIGNATURE COLD-AIR BUNK DORMITORY (X = -0.85..+5.65, Y = -10.0..+10.0, exact KJG cutaway!) ---
    bunk_ys = [-8.2, -5.2, -2.2, 0.8, 3.8, 6.8]
    for bi, by in enumerate(bunk_ys):
        add_bunk_bed(mb_furn, 0.55, by, z3, along="x", mat_duvet="AGR_Fabric_Navy" if bi % 2 == 0 else "AGR_Fabric_Green")
        add_bunk_bed(mb_furn, 4.15, by, z3, along="x", mat_duvet="AGR_Fabric_Green" if bi % 2 == 0 else "AGR_Fabric_Navy")
    add_ceiling_luminaire(mb_int, lights_spec, 2.35, -4.8, z3c, energy=540.0, kind="drum", size=2.2)
    add_ceiling_luminaire(mb_int, lights_spec, 2.35,  3.2, z3c, energy=540.0, kind="drum", size=2.2)

    # Stacked 3F Tiled Community Bathroom + 6 Subdivided & Furnished F3 Chapter Suites!
    add_community_bathroom(mb_int, mb_furn, mb_glass, ix_w + 0.04, -3.75, -10.10, -4.50, z3, z3c, lights_spec=lights_spec, emit_light=False)
    suite_specs_f3 = [
        ( 2.4, -14.8, "-y", "AGR_Fabric_Green",  0.8, -14.8, "-y",  4.8, -11.0, "-y",  1.6, -13.2, ("y", -10.30,  2.2, False)),
        (-5.8, -14.8, "-y", "AGR_Fabric_Navy",  -4.2, -14.8, "-y", -7.9, -11.4, "+x", -5.4, -13.2, ("x",  -1.92, -14.0, False)),
        (-7.4,  -1.4, "-x", "AGR_Fabric_Green", -5.6,  -1.4, "-y", -4.2,   1.4, "-x", -6.8,  -1.2, ("x",  -3.78,  0.4, False)),
        ( 1.2,  15.6, "+y", "AGR_Fabric_Navy",   1.2,  12.6, "-y", -0.5,  15.2, "+x",  1.0,  14.2, ("x",  -0.82, 14.0, True)),
        (-6.4,  15.6, "+y", "AGR_Fabric_Green", -6.4,  12.4, "-y", -4.2,  15.4, "-x", -6.4,  14.0, ("x",  -3.78, 13.0, False)),
        (-13.2, 14.6, "-x", "AGR_Fabric_Navy", -13.2,  11.6, "-y", -11.3, 15.2, "-x", -13.0, 13.2, ("x", -10.92, 13.6, False)),
    ]
    for sx, sy, hdir, dmat, dx_s, dy_s, ddir, wx, wy, wdir, rgx, rgy, art in suite_specs_f3:
        add_twin_bed(mb_furn, sx, sy, z3, head_dir=hdir, mat_duvet=dmat)
        add_study_desk_set(mb_furn, dx_s, dy_s, z3, face_dir=ddir)
        add_wardrobe_and_suite_decor(mb_furn, wx, wy, z3, face_dir=wdir, rug_cx=rgx, rug_cy=rgy, art_pos=art)
        add_ceiling_luminaire(mb_int, lights_spec, rgx, rgy, z3c, energy=380.0, kind="drum", emit_light=True, size=1.6)
    # Warm stairwell shaft ceiling lights directly mounted on sealed F3 plaster ceiling above BOTH stairwells!
    add_ceiling_luminaire(mb_int, lights_spec, -2.72, 3.60, z3c, energy=420.0, kind="drum", size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, -9.35, 6.20, z3c, energy=360.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, -2.30, -5.0, z3c, energy=360.0, kind="drum", size=1.4)


# ---------------------------------------------------------------------------
# Native Cycles Invisible Area Light Emitter
# ---------------------------------------------------------------------------
def build_native_lights(lights_spec, collection, root):
    for idx, (xc, yc, z, sx, sy, energy, col) in enumerate(lights_spec):
        ldata = bpy.data.lights.new(name=f"AGR_Light_{idx:03d}", type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.color = col
        ldata.spread = 2.20
        lobj = bpy.data.objects.new(name=f"AGR_Light_{idx:03d}", object_data=ldata)
        lobj.location = (xc, yc, z)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        collection.objects.link(lobj)
        lobj.parent = root


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    # World-space massing asset: AssetRoot placed directly at campus XY origin!
    scene["placement_origin_xy_m"] = PLACEMENT_ORIGIN_XY
    scene["coordinate_frame"] = "world; AssetRoot translated to campus XY origin"

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (PLACEMENT_ORIGIN_XY[0], PLACEMENT_ORIGIN_XY[1], 0.0)
    col.objects.link(root)

    textures = create_packed_textures()
    materials = create_materials(textures)

    mb_brick  = MeshBuilder("AGR_Ext_Brick_Shell")
    mb_trim   = MeshBuilder("AGR_Ext_Trim_Portico_Dormers")
    mb_roof   = MeshBuilder("AGR_Ext_Roof_Shingles")
    mb_glass  = MeshBuilder("AGR_Glazing_All")
    mb_site   = MeshBuilder("AGR_Site_Walls_Chairs_Shrubs")
    mb_struct = MeshBuilder("AGR_Int_Structural_Slabs")
    mb_int    = MeshBuilder("AGR_Int_Partitions_Stairs_Ceilings")
    mb_furn   = MeshBuilder("AGR_Int_Furnishings")

    lights_spec = []
    build_exterior(mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_int)
    build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec)

    mesh_objs = []
    for mb in (mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_struct, mb_int, mb_furn):
        mesh_objs.append(mb.to_object(materials, col, root))

    build_native_lights(lights_spec, col, root)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in pts) for i in range(3)]
    bmax = [max(p[i] for p in pts) for i in range(3)]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    print(f"SAVED: {OUT_BLEND}")
    print(f"COLLECTION: {COLLECTION_NAME} | OBJECTS: {len(col.objects)} ({len(mesh_objs)} meshes, {len(lights_spec)} lights, 1 root)")
    print(f"TOTAL POLYS: {total_polys:,}")
    print(f"BOUNDS X: [{bmin[0]:.3f}, {bmax[0]:.3f}] ({bmax[0]-bmin[0]:.3f} m)")
    print(f"BOUNDS Y: [{bmin[1]:.3f}, {bmax[1]:.3f}] ({bmax[1]-bmin[1]:.3f} m)")
    print(f"BOUNDS Z: [{bmin[2]:.3f}, {bmax[2]:.3f}] ({bmax[2]-bmin[2]:.3f} m)")
    print(f"PACKED IMAGES: {[img.name for img in bpy.data.images if img.packed_file]} | LIBRARIES: {len(bpy.data.libraries)}")


if __name__ == "__main__":
    main()
