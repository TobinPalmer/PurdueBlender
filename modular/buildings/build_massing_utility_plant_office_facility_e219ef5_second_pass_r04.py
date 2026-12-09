"""Second-Pass Architectural 3D Builder (revision_r03) for Rank 184:
Utility Plant Office Facility (UPOF) — massing_utility_plant_office_facility_e219ef5
419 S. Grant St., West Lafayette, IN 47907 (Purdue Bldg #1384, Built 2000, Occupied 2001)

Coordinate Space:
  TRUE PURDUE CAMPUS WORLD SPACE (identity root at 0,0,0), matching manifest.json
  bounds_world_m: X=[95.5476, 116.7672], Y=[-1064.2407, -1040.1006], Z=[0.0, ~11.1]
  and OSM Way 301832277 / Purdue BuildingShapes GIS FID 296 to sub-10cm precision.
"""
from __future__ import annotations

import math
import numpy as np
import os
import pathlib
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

# ==============================================================================
# 1. CONTRACT & WORLD COORDINATE FRAME
# ==============================================================================
ASSET_ID = "massing_utility_plant_office_facility_e219ef5"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")

# Exact local orthogonal frame derived from OSM Way 301832277 & Purdue GIS FID 296
OX = 95.6748
OY = -1064.2407
THETA = math.radians(0.3147)
CT = math.cos(THETA)
ST = math.sin(THETA)

def uv(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))

# Main 2-story shell & interior clear coordinates
ROOF_U0, ROOF_U1 = 0.03, 18.15   # roof ring strictly inside manifest bounds
ROOF_V0, ROOF_V1 = 0.03, 24.01
WALL_U0, WALL_U1 = 0.14, 18.00
WALL_V0, WALL_V1 = 0.14, 23.90
EXT_T = 0.18
INT_T = 0.10
U0, U1 = WALL_U0 + EXT_T + INT_T, WALL_U1 - EXT_T - INT_T  # 0.42, 17.72
V0, V1 = WALL_V0 + EXT_T + INT_T, WALL_V1 - EXT_T - INT_T  # 0.42, 23.62

# East 1-story entry pavilion coordinates
PAV_ROOF_U0, PAV_ROOF_U1 = 18.14, 21.12
PAV_ROOF_V0, PAV_ROOF_V1 = 6.68, 13.34
PAV_U0, PAV_U1 = 18.00, 20.80
PAV_V0, PAV_V1 = 6.80, 13.22
PAV_IU1 = PAV_U1 - EXT_T - INT_T  # 20.71
PAV_IV0 = PAV_V0 + EXT_T + INT_T  # 7.08
PAV_IV1 = PAV_V1 - EXT_T - INT_T  # 12.94

# Vertical elevations (verified Purdue GIS FID 296: F01=0, F02=13.3ft=4.054m, R=32.5ft=9.906m)
Z_F1 = 0.20
Z_C1 = 3.30
Z_F2 = 4.05
Z_C2 = 7.20
Z_ROOF_WEST = 8.25
Z_ROOF_EAST = 9.85
ROOF_THK = 0.22

def z_roof_top(u: float) -> float:
    t = max(0.0, min(1.0, (u - ROOF_U0) / (ROOF_U1 - ROOF_U0)))
    return Z_ROOF_WEST + (Z_ROOF_EAST - Z_ROOF_WEST) * t

def z_pav_roof_top(u: float) -> float:
    t = max(0.0, min(1.0, (u - PAV_ROOF_U0) / (PAV_ROOF_U1 - PAV_ROOF_U0)))
    return 4.08 - 0.22 * t

# Partition thickness (all interior partitions 0.14m thick)
PT = 0.14

# ==============================================================================
# 2. CLEAN SCENE & MESH ACCUMULATOR (MULTI-MATERIAL BMesh WITH ZERO OVERLAPS)
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    return sc, coll, root

class MeshBuilder:
    """Clean multi-material BMesh accumulator in local (u, v, z) -> world space."""
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.mats: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        # In-plan (u,v) inset applied to every box: abutting architectural layers keep a ~1.2 mm
        # joint instead of sharing a float-noisy coincident edge (avoids coplanar-edge slivers).
        self.inset_uv = 0.0

    def _mid(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                mat: bpy.types.Material, uv_scale: float = 1.0, uv_abs: bool = False):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        e = self.inset_uv
        if e > 0.0:
            if u1 - u0 > 12 * e:
                u0 += e; u1 -= e
            if v1 - v0 > 12 * e:
                v0 += e; v1 -= e
        mid = self._mid(mat)
        pts = [
            uv(u0, v0, z0), uv(u1, v0, z0), uv(u1, v1, z0), uv(u0, v1, z0),
            uv(u0, v0, z1), uv(u1, v0, z1), uv(u1, v1, z1), uv(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),  # bottom
            (vs[4], vs[5], vs[6], vs[7]),  # top
            (vs[0], vs[1], vs[5], vs[4]),  # south (-v)
            (vs[2], vs[3], vs[7], vs[6]),  # north (+v)
            (vs[3], vs[0], vs[4], vs[7]),  # west (-u)
            (vs[1], vs[2], vs[6], vs[5]),  # east (+u)
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        f_uvs = [
            [(0, 0), (0, dv), (du, dv), (du, 0)],
            [(0, 0), (du, 0), (du, dv), (0, dv)],
            [(0, 0), (du, 0), (du, dz), (0, dz)],
            [(0, 0), (du, 0), (du, dz), (0, dz)],
            [(0, 0), (dv, 0), (dv, dz), (0, dz)],
            [(0, 0), (dv, 0), (dv, dz), (0, dz)],
        ]
        if uv_abs:
            a0, a1, b0, b1 = u0 * uv_scale, u1 * uv_scale, v0 * uv_scale, v1 * uv_scale
            f_uvs[0] = [(a0, b0), (a0, b1), (a1, b1), (a1, b0)]
            f_uvs[1] = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
        for fv, uvs in zip(faces, f_uvs):
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for loop, c in zip(f.loops, uvs):
                loop[uv_layer].uv = c

    def add_quad_prism(self, pts_bot: list[tuple[float, float, float]],
                       pts_top: list[tuple[float, float, float]],
                       mat: bpy.types.Material):
        """Arbitrary convex/quad prism with exact 4 bottom and 4 top (u,v,z) corners (CCW)."""
        mid = self._mid(mat)
        vb = [self.bm.verts.new(uv(*p)) for p in pts_bot]
        vt = [self.bm.verts.new(uv(*p)) for p in pts_top]
        n = len(vb)
        uv_layer = self.bm.loops.layers.uv.verify()
        f_bot = self.bm.faces.new(list(reversed(vb)))
        f_bot.material_index = mid
        f_top = self.bm.faces.new(vt)
        f_top.material_index = mid
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            f.material_index = mid
            for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_layer].uv = c

    def add_rotated_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, pitch: float = 0.0):
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        local = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)),  Vector((hx, -hy, hz)),  Vector((hx, hy, hz)),  Vector((-hx, hy, hz)),
        ]
        vs = []
        for p in local:
            rp = R @ p
            vs.append(self.bm.verts.new(uv(cu + rp.x, cv + rp.y, cz + rp.z)))
        faces = [
            (vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5]),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        for fv in faces:
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_layer].uv = c

    def add_cylinder(self, cu: float, cv: float, z0: float, z1: float, r0: float, r1: float,
                     segs: int, mat: bpy.types.Material, cap_bot: bool = True, cap_top: bool = True):
        mid = self._mid(mat)
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uv(cu + r0 * ca, cv + r0 * sa, z0)))
            vt.append(self.bm.verts.new(uv(cu + r1 * ca, cv + r1 * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            f.material_index = mid
            f.smooth = True
        if cap_bot and r0 > 1e-5:
            f = self.bm.faces.new(list(reversed(vb)))
            f.material_index = mid
        if cap_top and r1 > 1e-5:
            f = self.bm.faces.new(vt)
            f.material_index = mid

    def add_hollow_cylinder(self, cu: float, cv: float, z0: float, z1: float,
                            r_out: float, r_in: float, segs: int, mat: bpy.types.Material):
        mid = self._mid(mat)
        vbo, vto, vbi, vti = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vbo.append(self.bm.verts.new(uv(cu + r_out * ca, cv + r_out * sa, z0)))
            vto.append(self.bm.verts.new(uv(cu + r_out * ca, cv + r_out * sa, z1)))
            vbi.append(self.bm.verts.new(uv(cu + r_in * ca, cv + r_in * sa, z0)))
            vti.append(self.bm.verts.new(uv(cu + r_in * ca, cv + r_in * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f1 = self.bm.faces.new((vbo[i], vbo[j], vto[j], vto[i])); f1.material_index = mid; f1.smooth = True
            f2 = self.bm.faces.new((vbi[j], vbi[i], vti[i], vti[j])); f2.material_index = mid; f2.smooth = True
            f3 = self.bm.faces.new((vto[i], vto[j], vti[j], vti[i])); f3.material_index = mid
            f4 = self.bm.faces.new((vbo[j], vbo[i], vbi[i], vbi[j])); f4.material_index = mid

    def add_horiz_cyl(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                      r: float, segs: int, mat: bpy.types.Material):
        mid = self._mid(mat)
        a0 = Vector(p0); a1 = Vector(p1)
        axis = a1 - a0
        if axis.length < 1e-5:
            return
        d = axis.normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        bx = d.cross(up).normalized()
        by = d.cross(bx).normalized()
        v0s, v1s = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (bx * math.cos(ang) + by * math.sin(ang)) * r
            q0 = a0 + off; q1 = a1 + off
            v0s.append(self.bm.verts.new(uv(q0.x, q0.y, q0.z)))
            v1s.append(self.bm.verts.new(uv(q1.x, q1.y, q1.z)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((v0s[i], v0s[j], v1s[j], v1s[i]))
            f.material_index = mid
            f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mid
        self.bm.faces.new(v1s).material_index = mid

    def add_uv_panel(self, p00: tuple[float, float, float], p10: tuple[float, float, float],
                     p11: tuple[float, float, float], p01: tuple[float, float, float],
                     mat: bpy.types.Material):
        """Single-sided textured quad (for screens, signage boards, wall artwork)."""
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        vs = [self.bm.verts.new(uv(*p)) for p in (p00, p10, p11, p01)]
        f = self.bm.faces.new(vs)
        f.material_index = mid
        for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv_layer].uv = c

    def build(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj

# ==============================================================================
# 3. PACKED RGBA GRAPHICS & PROCEDURAL MATERIALS
# ==============================================================================
def make_packed_image(name: str, w: int, h: int, pixels_rgba: list[float]) -> bpy.types.Image:
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(pixels_rgba)
    img.pack()
    return img

# ---------------------------------------------------------------------------
# 5x7 bitmap font used for crisp, legible packed-RGBA signage / SCADA graphics
# ---------------------------------------------------------------------------
_G = {
 "A": "01110,10001,10001,11111,10001,10001,10001", "B": "11110,10001,10001,11110,10001,10001,11110",
 "C": "01110,10001,10000,10000,10000,10001,01110", "D": "11110,10001,10001,10001,10001,10001,11110",
 "E": "11111,10000,10000,11110,10000,10000,11111", "F": "11111,10000,10000,11110,10000,10000,10000",
 "G": "01110,10001,10000,10111,10001,10001,01111", "H": "10001,10001,10001,11111,10001,10001,10001",
 "I": "01110,00100,00100,00100,00100,00100,01110", "J": "00111,00010,00010,00010,00010,10010,01100",
 "K": "10001,10010,10100,11000,10100,10010,10001", "L": "10000,10000,10000,10000,10000,10000,11111",
 "M": "10001,11011,10101,10101,10001,10001,10001", "N": "10001,11001,10101,10011,10001,10001,10001",
 "O": "01110,10001,10001,10001,10001,10001,01110", "P": "11110,10001,10001,11110,10000,10000,10000",
 "Q": "01110,10001,10001,10001,10101,10010,01101", "R": "11110,10001,10001,11110,10100,10010,10001",
 "S": "01111,10000,10000,01110,00001,00001,11110", "T": "11111,00100,00100,00100,00100,00100,00100",
 "U": "10001,10001,10001,10001,10001,10001,01110", "V": "10001,10001,10001,10001,10001,01010,00100",
 "W": "10001,10001,10001,10101,10101,11011,10001", "X": "10001,10001,01010,00100,01010,10001,10001",
 "Y": "10001,10001,01010,00100,00100,00100,00100", "Z": "11111,00001,00010,00100,01000,10000,11111",
 "0": "01110,10001,10011,10101,11001,10001,01110", "1": "00100,01100,00100,00100,00100,00100,01110",
 "2": "01110,10001,00001,00010,00100,01000,11111", "3": "11110,00001,00001,01110,00001,00001,11110",
 "4": "00010,00110,01010,10010,11111,00010,00010", "5": "11111,10000,11110,00001,00001,10001,01110",
 "6": "00110,01000,10000,11110,10001,10001,01110", "7": "11111,00001,00010,00100,01000,01000,01000",
 "8": "01110,10001,10001,01110,10001,10001,01110", "9": "01110,10001,10001,01111,00001,00010,01100",
 ".": "00000,00000,00000,00000,00000,01100,01100", ",": "00000,00000,00000,00000,01100,00100,01000",
 "-": "00000,00000,00000,11111,00000,00000,00000", ":": "00000,01100,01100,00000,01100,01100,00000",
 "/": "00001,00001,00010,00100,01000,10000,10000", "%": "11000,11001,00010,00100,01000,10011,00011",
 "(": "00010,00100,01000,01000,01000,00100,00010", ")": "01000,00100,00010,00010,00010,00100,01000",
 "#": "01010,01010,11111,01010,11111,01010,01010", "+": "00000,00100,00100,11111,00100,00100,00000",
 "=": "00000,00000,11111,00000,11111,00000,00000", "_": "00000,00000,00000,00000,00000,00000,11111",
 "&": "01100,10010,10100,01000,10101,10010,01101", "!": "00100,00100,00100,00100,00100,00000,00100",
 ">": "10000,01000,00100,00010,00100,01000,10000", "<": "00001,00010,00100,01000,00100,00010,00001",
 "'": "00100,00100,01000,00000,00000,00000,00000", " ": "00000,00000,00000,00000,00000,00000,00000",
}
_FONT = {k: np.array([[int(c) for c in row] for row in v.split(",")], dtype=bool) for k, v in _G.items()}


class Canvas:
    """Top-down RGBA float canvas (origin top-left) with rect/line/text/polyline primitives."""
    def __init__(self, w, h, bg=(0, 0, 0, 1)):
        self.w, self.h = w, h
        self.a = np.empty((h, w, 4), dtype=np.float32)
        self.a[:, :] = bg

    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(round(x0))), min(self.w, int(round(x1)))
        y0, y1 = max(0, int(round(y0))), min(self.h, int(round(y1)))
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = col

    def frame(self, x0, y0, x1, y1, col, t=2):
        self.rect(x0, y0, x1, y0 + t, col); self.rect(x0, y1 - t, x1, y1, col)
        self.rect(x0, y0, x0 + t, y1, col); self.rect(x1 - t, y0, x1, y1, col)

    def line(self, x0, y0, x1, y1, col, t=2):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            f = i / n
            x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f
            self.rect(x - t / 2, y - t / 2, x + t / 2 + 0.5, y + t / 2 + 0.5, col)

    def poly(self, pts, col, t=2):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col, t)

    def text_w(self, s, sc):
        return len(s) * 6 * sc - sc

    def text(self, x, y, s, sc, col, align="l"):
        s = s.upper()
        if align == "c":
            x = x - self.text_w(s, sc) / 2
        elif align == "r":
            x = x - self.text_w(s, sc)
        for ch in s:
            g = _FONT.get(ch, _FONT[" "])
            ys, xs = np.nonzero(g)
            for gy, gx in zip(ys, xs):
                self.rect(x + gx * sc, y + gy * sc, x + (gx + 1) * sc, y + (gy + 1) * sc, col)
            x += 6 * sc

    def vgrad(self, x0, y0, x1, y1, c0, c1):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        n = max(1, y1 - y0)
        for i in range(y1 - y0):
            f = i / max(1, n - 1)
            self.a[y0 + i, x0:x1] = tuple(c0[k] * (1 - f) + c1[k] * f for k in range(4))

    def disc(self, cx, cy, r, col, alpha=1.0):
        x0, x1 = max(0, int(cx - r)), min(self.w, int(cx + r) + 1)
        y0, y1 = max(0, int(cy - r)), min(self.h, int(cy + r) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        m = (gx - cx) ** 2 + (gy - cy) ** 2 <= r * r
        reg = self.a[y0:y1, x0:x1]
        reg[m] = reg[m] * (1 - alpha) + np.array(col, dtype=np.float32) * alpha

    def fill_poly(self, pts, col):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1 = max(0, int(min(xs))), min(self.w, int(max(xs)) + 1)
        y0, y1 = max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        inside = np.zeros(gx.shape, dtype=bool)
        n = len(pts)
        for i in range(n):
            xa, ya = pts[i]; xb, yb = pts[(i + 1) % n]
            if ya == yb:
                continue
            cond = ((ya <= gy) & (gy < yb)) | ((yb <= gy) & (gy < ya))
            xint = xa + (gy - ya) * (xb - xa) / (yb - ya)
            inside ^= cond & (gx < xint)
        self.a[y0:y1, x0:x1][inside] = col

    def to_image(self, name):
        flat = np.flipud(self.a).reshape(-1)
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True)
        img.pixels.foreach_set(flat)
        img.pack()
        return img


C_BG = (0.035, 0.055, 0.085, 1)
C_PANEL = (0.075, 0.105, 0.150, 1)
C_GRID = (0.095, 0.135, 0.190, 1)
C_TXT = (0.82, 0.90, 0.96, 1)
C_DIM = (0.48, 0.58, 0.68, 1)
C_GOLD = (0.86, 0.70, 0.27, 1)
C_RED = (0.92, 0.28, 0.20, 1)
C_ORG = (0.95, 0.52, 0.18, 1)
C_GRN = (0.20, 0.82, 0.45, 1)
C_BLU = (0.20, 0.66, 0.96, 1)
C_YEL = (0.96, 0.85, 0.25, 1)


def _header(c, title, sub, right):
    c.rect(0, 0, c.w, 54, (0.10, 0.14, 0.20, 1))
    c.rect(0, 54, c.w, 58, C_GOLD)
    c.rect(14, 10, 62, 44, C_GOLD)
    c.text(38, 18, "P", 3, (0.08, 0.06, 0.03, 1), "c")
    c.text(78, 8, title, 3, C_TXT)
    c.text(78, 32, sub, 2, C_DIM)
    c.text(c.w - 14, 20, right, 3, C_GRN, "r")


def tex_scada_map(name):
    """Campus steam / chilled-water distribution P&ID-style overview with labelled equipment."""
    c = Canvas(1024, 576, C_BG)
    _header(c, "PURDUE DISTRICT ENERGY - WADE UTILITY PLANT", "BAS/SCADA  STEAM + CHILLED WATER DISTRIBUTION", "ONLINE")
    for gx in range(0, 1024, 64):
        c.rect(gx, 62, gx + 1, 576, C_GRID)
    for gy in range(62, 576, 64):
        c.rect(0, gy, 1024, gy + 1, C_GRID)
    # steam header (orange) + CHW loop (blue)
    c.line(70, 250, 960, 250, C_ORG, 10)
    c.line(70, 430, 960, 430, C_BLU, 10)
    c.text(76, 224, "MAIN STEAM HDR  185 PSIG  412 F", 2, C_ORG)
    c.text(76, 444, "CHW SUPPLY 42 F   RETURN 56 F", 2, C_BLU)
    boilers = [("BLR 1", 110, C_GRN, "52 KPPH"), ("BLR 2", 290, C_GRN, "48 KPPH"), ("BLR 3", 470, C_DIM, "STBY"),
               ("TG 1", 650, C_GRN, "3.2 MW"), ("PRV 4", 830, C_YEL, "AUTO")]
    for lab, x, st, val in boilers:
        c.line(x + 60, 250, x + 60, 160, C_ORG, 6)
        c.rect(x, 96, x + 120, 160, C_PANEL); c.frame(x, 96, x + 120, 160, st, 3)
        c.text(x + 60, 106, lab, 3, C_TXT, "c"); c.text(x + 60, 134, val, 2, st, "c")
    chillers = [("CH 1", 130, C_GRN, "1350 TON"), ("CH 2", 330, C_GRN, "1350 TON"), ("CH 3", 530, C_DIM, "STBY"),
                ("TES", 730, C_BLU, "78% FULL")]
    for lab, x, st, val in chillers:
        c.line(x + 60, 430, x + 60, 470, C_BLU, 6)
        c.rect(x, 470, x + 130, 540, C_PANEL); c.frame(x, 470, x + 130, 540, st, 3)
        c.text(x + 65, 480, lab, 3, C_TXT, "c"); c.text(x + 65, 512, val, 2, st, "c")
    # campus tie-ins (UPOF highlighted)
    c.line(640, 250, 640, 430, C_ORG, 6)
    c.line(900, 250, 900, 430, C_BLU, 6)
    c.rect(560, 318, 720, 362, C_PANEL); c.frame(560, 318, 720, 362, C_GOLD, 3)
    c.text(640, 332, "UPOF  OPS BLDG", 2, C_GOLD, "c")
    c.rect(838, 318, 962, 362, C_PANEL); c.frame(838, 318, 962, 362, C_BLU, 2)
    c.text(900, 332, "CAMPUS LOOP", 2, C_TXT, "c")
    return c.to_image(name)


def tex_scada_trend(name):
    """Load-trend dashboard with KPI cards, axes and legible labels."""
    c = Canvas(1024, 576, C_BG)
    _header(c, "CAMPUS LOAD TRENDS - 24 HR", "STEAM MLB/HR  CHILLED WATER TON  ELECTRIC MW", "LIVE")
    kpis = [("STEAM", "428", "KLB/HR", C_ORG), ("CHW", "9,860", "TON", C_BLU), ("ELEC", "31.4", "MW", C_YEL), ("CO2 INT", "0.62", "T/MWH", C_GRN)]
    for i, (lab, val, unit, col) in enumerate(kpis):
        x = 16 + i * 250
        c.rect(x, 74, x + 236, 170, C_PANEL); c.rect(x, 74, x + 6, 170, col)
        c.text(x + 18, 82, lab, 2, C_DIM); c.text(x + 18, 108, val, 5, col); c.text(x + 18, 150, unit, 2, C_DIM)
    c.rect(16, 184, 1008, 560, C_PANEL)
    for k in range(6):
        gy = 200 + k * 60
        c.rect(70, gy, 996, gy + 1, C_GRID)
        c.text(60, gy - 6, str(100 - k * 20), 2, C_DIM, "r")
    for k in range(9):
        gx = 70 + k * 116
        c.rect(gx, 200, gx + 1, 500, C_GRID)
        c.text(gx, 512, "%02d:00" % (k * 3), 2, C_DIM, "c")
    xs = np.linspace(70, 996, 70)
    s1 = [500 - (40 + 38 * math.sin(i * 0.18 + 0.4) + 12 * math.sin(i * 0.7)) * 3.0 for i in range(70)]
    s2 = [500 - (52 + 24 * math.cos(i * 0.14) + 8 * math.sin(i * 0.5)) * 3.0 for i in range(70)]
    s3 = [500 - (28 + 14 * math.sin(i * 0.09 + 2.0)) * 3.0 for i in range(70)]
    c.poly(list(zip(xs, s1)), C_ORG, 4); c.poly(list(zip(xs, s2)), C_BLU, 4); c.poly(list(zip(xs, s3)), C_YEL, 3)
    c.text(80, 192, "STEAM", 2, C_ORG); c.text(180, 192, "CHW", 2, C_BLU); c.text(250, 192, "ELEC", 2, C_YEL)
    return c.to_image(name)


def tex_scada_electric(name):
    """Electrical one-line / switchgear status screen."""
    c = Canvas(1024, 576, C_BG)
    _header(c, "ELECTRICAL DISTRIBUTION 12.47 KV", "ONE-LINE  FEEDER STATUS", "NORMAL")
    c.line(512, 100, 512, 190, C_YEL, 8)
    c.rect(400, 76, 624, 112, C_PANEL); c.frame(400, 76, 624, 112, C_YEL, 2)
    c.text(512, 88, "UTILITY TIE  12.47 KV", 2, C_YEL, "c")
    c.line(120, 190, 904, 190, C_YEL, 8)
    for i, (lab, st, amps) in enumerate([("FDR A", C_GRN, "412 A"), ("FDR B", C_GRN, "388 A"), ("FDR C", C_GRN, "301 A"),
                                         ("FDR D", C_DIM, "OPEN"), ("FDR E", C_GRN, "276 A"), ("FDR F", C_YEL, "498 A")]):
        x = 120 + i * 156
        c.line(x, 190, x, 290, C_YEL, 6)
        c.rect(x - 44, 290, x + 44, 380, C_PANEL); c.frame(x - 44, 290, x + 44, 380, st, 3)
        c.text(x, 300, lab, 2, C_TXT, "c"); c.text(x, 330, amps, 2, st, "c")
        c.rect(x - 12, 352, x + 12, 372, st)
    c.rect(16, 410, 1008, 560, C_PANEL)
    c.text(32, 422, "BUS A  12.51 KV   BUS B  12.49 KV   PF 0.97   TOTAL 31.4 MW", 2, C_TXT)
    c.text(32, 454, "GEN 1  ONLINE   GEN 2  STBY   UPS  100%   ATS  NORMAL", 2, C_GRN)
    c.text(32, 486, "LAST SWITCHING EVENT 03:12  FDR D  OPENED  MAINTENANCE", 2, C_DIM)
    return c.to_image(name)


def tex_scada_alarms(name):
    """Alarm summary table."""
    c = Canvas(1024, 576, C_BG)
    _header(c, "ALARM SUMMARY", "ACTIVE + UNACKNOWLEDGED  PRIORITY SORT", "3 ACTIVE")
    c.rect(16, 74, 1008, 108, (0.12, 0.17, 0.24, 1))
    for x, lab in [(28, "TIME"), (150, "PRI"), (230, "POINT"), (610, "DESCRIPTION"), (900, "ACK")]:
        c.text(x, 84, lab, 2, C_GOLD)
    rows = [("14:52", "1", C_RED, "WADE.BLR2.DRUMLVL", "DRUM LEVEL LOW-LOW", "NO"),
            ("14:31", "2", C_ORG, "CHW.CH3.VIBR", "CH3 VIBRATION HIGH", "NO"),
            ("13:58", "3", C_YEL, "UPOF.RTU1.FILT", "RTU-1 FILTER DP HIGH", "YES"),
            ("12:20", "3", C_YEL, "NORTH.PMP2.SEAL", "SEAL TEMP HIGH", "YES"),
            ("11:07", "4", C_GRN, "TES.TANK.TEMP", "TES TEMP DEVIATION", "YES"),
            ("09:44", "4", C_GRN, "MCC4.COMM", "COMM RESTORED", "YES"),
            ("08:15", "4", C_GRN, "UPOF.HVAC.SAT", "SUPPLY AIR TEMP OK", "YES")]
    for i, (t, p, col, pt, ds, ack) in enumerate(rows):
        y = 118 + i * 58
        c.rect(16, y, 1008, y + 50, C_PANEL if i % 2 == 0 else (0.06, 0.09, 0.13, 1))
        c.rect(150, y + 6, 190, y + 44, col)
        c.text(28, y + 16, t, 2, C_TXT); c.text(170, y + 12, p, 3, (0.05, 0.05, 0.05, 1), "c")
        c.text(230, y + 16, pt, 2, C_TXT); c.text(610, y + 16, ds, 2, C_TXT)
        c.text(900, y + 16, ack, 2, C_GRN if ack == "YES" else C_RED)
    return c.to_image(name)


def tex_floorplan(name):
    """Building directory + floor plan poster (light, high contrast, large legible type)."""
    c = Canvas(1024, 768, (0.93, 0.92, 0.89, 1))
    c.rect(0, 0, 1024, 96, (0.10, 0.09, 0.08, 1))
    c.rect(0, 96, 1024, 104, C_GOLD)
    c.text(28, 14, "UTILITY PLANT OFFICE FACILITY", 5, C_GOLD)
    c.text(28, 60, "419 S. GRANT ST.   PURDUE BLDG 1384   BUILDING DIRECTORY", 3, (0.92, 0.9, 0.85, 1))
    ink = (0.12, 0.13, 0.16, 1)
    c.text(28, 126, "FIRST FLOOR", 4, (0.55, 0.40, 0.10, 1))
    first = ["100 RECEPTION / LOBBY", "100.07 DEPUTY OFFICE", "102 CONFERENCE ROOM", "104 BREAKROOM",
             "106 WOMEN", "107 MEN", "110 OPERATIONS BULLPEN", "STAIR A  >> 2ND FLOOR"]
    for i, s in enumerate(first):
        c.text(36, 176 + i * 40, s, 3, ink)
    c.text(28, 520, "SECOND FLOOR", 4, (0.55, 0.40, 0.10, 1))
    second = ["200 BAS/SCADA CONTROL", "202 SR PROJECT ENGINEER", "204 DIRECTOR OF UTILITIES", "206 ENGINEERING STUDIO",
              "208 PLAN ARCHIVE / PLOTTER", "210 MECH/ELEC/IT"]
    for i, s in enumerate(second):
        c.text(36, 570 + i * 28, s, 2, ink)
    # floor plan sketch at right
    c.rect(560, 150, 980, 470, (0.99, 0.98, 0.96, 1)); c.frame(560, 150, 980, 470, ink, 4)
    for (x0, y0, x1, y1) in [(560, 150, 700, 280), (700, 150, 860, 280), (860, 150, 980, 260),
                             (560, 280, 700, 470), (700, 330, 860, 470), (860, 260, 980, 470)]:
        c.frame(x0, y0, x1, y1, ink, 2)
    c.rect(700, 280, 860, 330, (0.80, 0.62, 0.22, 1)); c.text(780, 296, "LOBBY", 2, ink, "c")
    c.rect(870, 296, 972, 322, (0.80, 0.62, 0.22, 1)); c.text(921, 304, "STAIR", 2, ink, "c")
    c.text(770, 482, "YOU ARE HERE  >", 2, (0.75, 0.15, 0.10, 1), "c")
    c.rect(980, 296, 1010, 322, (0.75, 0.15, 0.10, 1))
    c.text(560, 530, "EMERGENCY: DIAL 911   PUPD 494-8221", 2, (0.75, 0.15, 0.10, 1))
    return c.to_image(name)


def tex_blueprint(name):
    """Printed plan-set sheet: cyanotype blueprint with legible title block."""
    c = Canvas(1024, 768, (0.07, 0.19, 0.42, 1))
    wl = (0.78, 0.88, 0.98, 1)
    c.frame(24, 24, 1000, 744, wl, 4)
    for gx in range(24, 1000, 48):
        c.rect(gx, 24, gx + 1, 640, (0.13, 0.28, 0.52, 1))
    for gy in range(24, 640, 48):
        c.rect(24, gy, 1000, gy + 1, (0.13, 0.28, 0.52, 1))
    # plan linework
    c.frame(120, 100, 720, 560, wl, 5); c.frame(120, 100, 330, 330, wl, 3); c.frame(330, 100, 720, 330, wl, 3)
    c.frame(120, 330, 480, 560, wl, 3)
    c.line(480, 330, 480, 560, wl, 3); c.line(480, 330, 720, 330, wl, 3)
    c.rect(620, 330, 720, 360, (0.07, 0.19, 0.42, 1))
    c.line(760, 120, 960, 120, wl, 3); c.line(760, 120, 760, 540, wl, 3)
    c.text(860, 150, "ELEV", 3, wl, "c")
    c.rect(24, 640, 1000, 644, wl)
    c.text(40, 656, "PURDUE UNIVERSITY  PHYSICAL FACILITIES", 3, wl)
    c.text(40, 692, "UTILITY PLANT OFFICE FACILITY  A-201", 3, wl)
    c.text(40, 724, "SECOND FLOOR PLAN  SCALE 1/8 IN = 1 FT", 2, wl)
    c.text(980, 692, "SHEET 4 OF 22", 3, wl, "r")
    return c.to_image(name)


def tex_exit(name):
    c = Canvas(512, 192, (0.97, 0.97, 0.95, 1))
    c.frame(0, 0, 512, 192, (0.55, 0.05, 0.04, 1), 12)
    c.text(256, 40, "EXIT", 14, (0.78, 0.06, 0.05, 1), "c")
    return c.to_image(name)


def tex_wall_art(name, kind=0):
    """Framed diploma / campus photo / safety poster graphics with real text."""
    c = Canvas(512, 384, (0.95, 0.93, 0.88, 1))
    if kind == 0:
        c.frame(0, 0, 512, 384, (0.72, 0.58, 0.22, 1), 14)
        c.text(256, 70, "PURDUE UNIVERSITY", 5, (0.15, 0.12, 0.08, 1), "c")
        c.text(256, 140, "CERTIFICATE OF", 4, (0.35, 0.28, 0.12, 1), "c")
        c.text(256, 190, "UTILITY EXCELLENCE", 4, (0.35, 0.28, 0.12, 1), "c")
        c.rect(120, 270, 392, 274, (0.15, 0.12, 0.08, 1))
    elif kind == 1:
        c.rect(0, 0, 512, 384, (0.55, 0.78, 0.92, 1))
        c.rect(0, 240, 512, 384, (0.35, 0.55, 0.30, 1))
        c.rect(120, 120, 400, 250, (0.60, 0.38, 0.22, 1))
        c.rect(150, 70, 370, 120, (0.88, 0.88, 0.90, 1))
        c.text(256, 330, "WADE UTILITY PLANT", 3, (1, 1, 1, 1), "c")
    elif kind == 2:
        c.rect(0, 0, 512, 384, (0.96, 0.78, 0.10, 1)); c.frame(0, 0, 512, 384, (0.1, 0.1, 0.1, 1), 12)
        c.text(256, 50, "SAFETY FIRST", 6, (0.1, 0.1, 0.1, 1), "c")
        c.text(256, 150, "WEAR PPE IN PLANT AREAS", 3, (0.1, 0.1, 0.1, 1), "c")
        c.text(256, 230, "REPORT ALL INCIDENTS", 3, (0.1, 0.1, 0.1, 1), "c")
        c.text(256, 310, "DAYS WITHOUT INCIDENT 412", 2, (0.1, 0.1, 0.1, 1), "c")
    elif kind == 3:
        # Dusk photograph-style print: cooling towers + steaming stack over the plant yard
        c.vgrad(0, 0, 512, 250, (0.22, 0.30, 0.55, 1), (0.98, 0.64, 0.34, 1))
        c.rect(0, 250, 512, 384, (0.17, 0.20, 0.16, 1))
        for cx, wd in ((140, 62), (300, 70)):
            top = 120
            pts = [(cx - wd * 0.78, top), (cx + wd * 0.78, top), (cx + wd * 0.60, 175), (cx + wd, 262), (cx - wd, 262), (cx - wd * 0.60, 175)]
            c.fill_poly(pts, (0.30, 0.31, 0.36, 1))
            c.fill_poly([(cx - wd * 0.78, top), (cx - wd * 0.2, top), (cx - wd * 0.2, 262), (cx - wd, 262), (cx - wd * 0.60, 175)], (0.24, 0.25, 0.30, 1))
            for k in range(5):
                c.disc(cx + (k - 2) * 16, top - 18 - k * 9, 24 + k * 4, (0.97, 0.93, 0.90, 1), 0.55)
        c.rect(410, 60, 430, 262, (0.62, 0.62, 0.64, 1))
        for k in range(4):
            c.rect(410, 70 + k * 36, 430, 88 + k * 36, (0.78, 0.12, 0.10, 1))
        for k in range(4):
            c.disc(418 + k * 12, 50 - k * 14, 18 + k * 5, (0.95, 0.9, 0.88, 1), 0.5)
        c.rect(0, 340, 512, 384, (0.08, 0.09, 0.10, 1))
        c.text(256, 352, "WADE UTILITY PLANT  DUSK", 3, (0.92, 0.88, 0.78, 1), "c")
    elif kind == 4:
        # Memorial-Mall-style campus scene with clock tower at dusk
        c.vgrad(0, 0, 512, 260, (0.12, 0.17, 0.38, 1), (0.95, 0.60, 0.35, 1))
        c.rect(0, 260, 512, 384, (0.20, 0.32, 0.18, 1))
        c.fill_poly([(230, 384), (282, 384), (270, 262), (242, 262)], (0.78, 0.70, 0.56, 1))
        c.rect(226, 120, 286, 262, (0.50, 0.30, 0.22, 1))
        c.fill_poly([(220, 120), (292, 120), (256, 40)], (0.18, 0.20, 0.24, 1))
        c.disc(256, 160, 20, (0.96, 0.94, 0.86, 1))
        c.line(256, 160, 256, 148, (0.1, 0.1, 0.1, 1), 2); c.line(256, 160, 264, 164, (0.1, 0.1, 0.1, 1), 2)
        for tx in (60, 120, 400, 455):
            c.rect(tx - 4, 220, tx + 4, 275, (0.25, 0.16, 0.10, 1))
            c.disc(tx, 205, 38, (0.10, 0.25, 0.12, 1))
        for wx in (240, 256, 272):
            c.rect(wx - 4, 180, wx + 4, 204, (0.95, 0.80, 0.40, 1))
        c.rect(0, 340, 512, 384, (0.07, 0.07, 0.09, 1))
        c.text(256, 352, "PURDUE MEMORIAL MALL", 3, (0.90, 0.78, 0.40, 1), "c")
    elif kind == 5:
        # Engineering line drawing: steam header with valves, flanges and boiler drum
        c.rect(0, 0, 512, 384, (0.90, 0.86, 0.74, 1))
        ink = (0.20, 0.15, 0.10, 1)
        c.frame(10, 10, 502, 374, ink, 3)
        c.frame(60, 60, 200, 150, ink, 3)
        c.disc(130, 105, 32, (0.78, 0.72, 0.60, 1))
        c.frame(100, 85, 160, 125, ink, 2)
        for y in (190, 215):
            c.rect(20, y, 492, y + 10, ink)
        for x in (90, 180, 270, 360, 440):
            c.rect(x, 178, x + 8, 234, ink)
            c.disc(x + 4, 205, 16, (0.78, 0.72, 0.60, 1)); c.frame(x - 12, 193, x + 20, 217, ink, 2)
        for x in (135, 315):
            c.line(x, 150, x, 190, ink, 4)
            c.fill_poly([(x - 14, 226), (x + 14, 226), (x, 262)], ink)
            c.line(x, 234, x, 300, ink, 4)
        c.frame(280, 80, 480, 160, ink, 3)
        c.text(380, 112, "BOILER NO. 3", 2, ink, "c")
        c.text(256, 308, "STEAM HEADER NO. 3", 4, ink, "c")
        c.text(256, 338, "WADE UTILITY PLANT  SCALE 1:50", 2, ink, "c")
    else:
        # Brass award plaque on dark walnut board
        c.rect(0, 0, 512, 384, (0.26, 0.16, 0.09, 1))
        c.frame(14, 14, 498, 370, (0.08, 0.05, 0.03, 1), 6)
        c.rect(46, 52, 466, 332, (0.76, 0.60, 0.26, 1)); c.frame(46, 52, 466, 332, (0.50, 0.38, 0.14, 1), 5)
        c.disc(256, 100, 28, (0.88, 0.72, 0.34, 1)); c.disc(256, 100, 20, (0.62, 0.46, 0.18, 1))
        c.text(256, 92, "P", 3, (0.95, 0.85, 0.50, 1), "c")
        ink = (0.20, 0.13, 0.05, 1)
        c.text(256, 150, "ENERGY STEWARDSHIP", 4, ink, "c")
        c.text(256, 190, "AWARD", 4, ink, "c")
        c.rect(120, 226, 392, 229, ink)
        c.text(256, 246, "PURDUE UTILITIES", 3, ink, "c")
        c.text(256, 276, "DISTRICT ENERGY OPERATIONS", 2, ink, "c")
        c.text(256, 300, "PHYSICAL FACILITIES", 2, ink, "c")
    return c.to_image(name)


PLATE_DEFS = [("102", "CONFERENCE"), ("104", "BREAKROOM"), ("106", "WOMEN"), ("107", "MEN"), ("110", "BULLPEN"),
              ("100.07", "DEPUTY"), ("STAIR A", "EXIT STAIR"), ("200", "BAS / SCADA"), ("202", "SR ENGINEER"),
              ("204", "DIRECTOR"), ("206", "ENG STUDIO"), ("208", "PLAN ARCHIVE"), ("210", "MECH / ELEC / IT")]


def plate_key(num: str) -> str:
    return "Tex_Plate_" + num.replace(".", "_").replace(" ", "_")


def tex_room_plate(name, num, label):
    """ADA-style room identification plate: contrast numerals, label, grade-2 braille dot row."""
    c = Canvas(256, 160, (0.08, 0.20, 0.26, 1))
    c.frame(0, 0, 256, 160, (0.78, 0.80, 0.82, 1), 6)
    sc_n = 8 if len(num) <= 3 else (5 if len(num) <= 6 else 4)
    c.text(128, 26, num, sc_n, (0.97, 0.97, 0.95, 1), "c")
    sc_l = 3 if c.text_w(label, 3) <= 232 else 2
    c.text(128, 92, label, sc_l, (0.97, 0.97, 0.95, 1), "c")
    for i in range(14):
        bx = 40 + i * 13 + (i // 2) * 4
        for by in (132, 142):
            if (i * 5 + by) % 3 != 0:
                c.disc(bx, by, 2.6, (0.90, 0.90, 0.90, 1))
    return c.to_image(name)



def make_materials() -> dict[str, bpy.types.Material]:
    M: dict[str, bpy.types.Material] = {}

    def pbr(name, col, rough=0.6, metal=0.0, noise_scale=35.0, bump_str=0.08, bump_dist=0.015,
            coat=0.0, var=0.08):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 6.0
        n.inputs["Roughness"].default_value = 0.55
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (max(0, col[0]*(1-var)), max(0, col[1]*(1-var)), max(0, col[2]*(1-var)), 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (min(1, col[0]*(1+var)), min(1, col[1]*(1+var)), min(1, col[2]*(1+var)), 1.0)
        nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        # Roughness modulation
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.04, rough - 0.08)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.08)
        nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if bump_str > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = bump_dist
            nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    # Brick with procedural running-bond mortar & tonal variation
    def brick_mat(name):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = 2.6
        brk.inputs["Mortar Size"].default_value = 0.018
        brk.inputs["Mortar Smooth"].default_value = 0.15
        brk.inputs["Brick Width"].default_value = 0.50
        brk.inputs["Row Height"].default_value = 0.17
        brk.inputs["Color1"].default_value = (0.34, 0.13, 0.09, 1.0)
        brk.inputs["Color2"].default_value = (0.24, 0.09, 0.07, 1.0)
        brk.inputs["Mortar"].default_value = (0.52, 0.49, 0.44, 1.0)
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.78
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.28
        bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    # Ceramic subway tile / floor tile with grout grid
    def tile_mat(name, col1, col2, grout, scale=4.0, rough=0.28, bump_str=0.14, bw=0.50, rh=0.25, mortar=0.016):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = mortar
        brk.inputs["Brick Width"].default_value = bw
        brk.inputs["Row Height"].default_value = rh
        brk.inputs["Color1"].default_value = (*col1, 1.0)
        brk.inputs["Color2"].default_value = (*col2, 1.0)
        brk.inputs["Mortar"].default_value = (*grout, 1.0)
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    # Exterior palette
    brick_mat("Ext_Purdue_Brick")
    pbr("Ext_Limestone_Plinth", (0.64, 0.61, 0.55), rough=0.76, noise_scale=18.0, bump_str=0.18, var=0.07)
    pbr("Ext_Metal_Cladding", (0.62, 0.64, 0.66), rough=0.38, metal=0.55, noise_scale=12.0, bump_str=0.05, var=0.05)
    pbr("Ext_Metal_Rib", (0.56, 0.58, 0.61), rough=0.36, metal=0.60, noise_scale=16.0, bump_str=0.04, var=0.04)
    pbr("Ext_Dark_Bronze", (0.14, 0.12, 0.10), rough=0.32, metal=0.78, noise_scale=22.0, bump_str=0.03, var=0.05)
    pbr("Ext_Louver_Plenum", (0.025, 0.028, 0.032), rough=0.92, metal=0.10, noise_scale=30.0, bump_str=0.05, var=0.02)
    pbr("Ext_Roof_StandingSeam", (0.76, 0.78, 0.80), rough=0.34, metal=0.45, noise_scale=10.0, bump_str=0.04, var=0.04)
    pbr("Ext_Concrete_Walk", (0.58, 0.57, 0.54), rough=0.84, noise_scale=24.0, bump_str=0.16, var=0.08)
    pbr("Ext_RTU_Galv", (0.50, 0.52, 0.54), rough=0.42, metal=0.65, noise_scale=20.0, bump_str=0.06, var=0.07)
    pbr("Ext_Sign_Gold", (0.76, 0.60, 0.24), rough=0.26, metal=0.88, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Ext_Soffit_Alum", (0.74, 0.74, 0.72), rough=0.42, metal=0.35, noise_scale=18.0, bump_str=0.03, var=0.04)

    # Glazing (clear architectural insulated glass + frosted restroom privacy glass)
    def glass_mat(name, tint, rough=0.04, alpha=0.22):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["IOR"].default_value = 1.52
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88 if rough < 0.15 else 0.72
        bsdf.inputs["Alpha"].default_value = alpha
        M[name] = mat
        return mat

    glass_mat("Glazing_Clear", (0.72, 0.82, 0.88), rough=0.03, alpha=0.24)
    glass_mat("Glazing_Frosted", (0.84, 0.88, 0.90), rough=0.42, alpha=0.72)

    # Interior architectural finishes
    pbr("Int_Drywall", (0.86, 0.85, 0.82), rough=0.78, noise_scale=45.0, bump_str=0.04, var=0.03)
    pbr("Int_Accent_Wall", (0.28, 0.34, 0.40), rough=0.72, noise_scale=40.0, bump_str=0.04, var=0.04)
    pbr("Int_Ceiling_Grid", (0.78, 0.78, 0.78), rough=0.40, metal=0.20, noise_scale=30.0, bump_str=0.01, var=0.02)
    pbr("Int_Floor_Carpet", (0.24, 0.27, 0.31), rough=0.92, noise_scale=120.0, bump_str=0.14, var=0.08)
    pbr("Int_Floor_LobbyTile", (0.64, 0.62, 0.58), rough=0.36, noise_scale=18.0, bump_str=0.05, var=0.06)
    pbr("Int_Floor_Epoxy", (0.36, 0.38, 0.40), rough=0.30, noise_scale=28.0, bump_str=0.03, var=0.05)
    pbr("Int_Floor_WalkMat", (0.14, 0.15, 0.16), rough=0.95, noise_scale=140.0, bump_str=0.20, var=0.06)
    tile_mat("Int_Tile_RestroomFloor", (0.48, 0.50, 0.52), (0.44, 0.46, 0.48), (0.32, 0.33, 0.35), scale=3.6, rough=0.38)
    tile_mat("Int_Tile_Subway", (0.88, 0.89, 0.90), (0.85, 0.86, 0.88), (0.68, 0.69, 0.70), scale=4.5, rough=0.22)
    pbr("Int_Baseboard", (0.20, 0.21, 0.23), rough=0.45, noise_scale=30.0, bump_str=0.02, var=0.03)
    pbr("Int_Trim_White", (0.88, 0.88, 0.86), rough=0.42, noise_scale=30.0, bump_str=0.02, var=0.03)
    pbr("Int_Wood_Walnut", (0.28, 0.16, 0.09), rough=0.34, noise_scale=18.0, bump_str=0.06, coat=0.25, var=0.12)
    pbr("Int_Wood_Maple", (0.62, 0.46, 0.28), rough=0.36, noise_scale=22.0, bump_str=0.05, coat=0.20, var=0.10)
    pbr("Int_Door_Oak", (0.44, 0.28, 0.15), rough=0.38, noise_scale=20.0, bump_str=0.06, var=0.10)
    pbr("Int_Counter_Granite", (0.24, 0.25, 0.26), rough=0.18, noise_scale=65.0, bump_str=0.03, coat=0.45, var=0.18)
    pbr("Int_Steel_Painted", (0.22, 0.24, 0.27), rough=0.38, metal=0.65, noise_scale=25.0, bump_str=0.03, var=0.05)
    pbr("Int_Stainless", (0.76, 0.78, 0.80), rough=0.22, metal=0.92, noise_scale=40.0, bump_str=0.02, var=0.04)
    pbr("Int_Chrome", (0.88, 0.90, 0.92), rough=0.08, metal=0.98, noise_scale=30.0, bump_str=0.0, var=0.02)
    pbr("Int_Mirror", (0.94, 0.96, 0.97), rough=0.02, metal=1.00, noise_scale=20.0, bump_str=0.0, var=0.0)
    pbr("Int_Porcelain", (0.94, 0.94, 0.93), rough=0.12, coat=0.65, noise_scale=20.0, bump_str=0.01, var=0.02)
    pbr("Int_Stall_Partition", (0.36, 0.40, 0.45), rough=0.36, metal=0.25, noise_scale=30.0, bump_str=0.03, var=0.04)
    pbr("Int_Fabric_Blue", (0.18, 0.26, 0.36), rough=0.88, noise_scale=95.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Panel", (0.46, 0.48, 0.50), rough=0.88, noise_scale=110.0, bump_str=0.12, var=0.05)
    pbr("Int_Leather_Black", (0.09, 0.09, 0.10), rough=0.44, noise_scale=55.0, bump_str=0.06, var=0.06)
    pbr("Int_Plastic_Dark", (0.11, 0.11, 0.12), rough=0.42, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Int_Whiteboard", (0.95, 0.96, 0.97), rough=0.10, coat=0.50, noise_scale=20.0, bump_str=0.0, var=0.01)
    pbr("Int_Plant_Leaf", (0.16, 0.36, 0.14), rough=0.46, noise_scale=35.0, bump_str=0.06, var=0.12)
    pbr("Int_Plant_Soil", (0.16, 0.11, 0.07), rough=0.94, noise_scale=80.0, bump_str=0.18, var=0.10)
    pbr("Int_Safety_Red", (0.72, 0.10, 0.08), rough=0.30, metal=0.15, noise_scale=20.0, bump_str=0.02, var=0.04)
    pbr("Int_Safety_Yellow", (0.85, 0.66, 0.10), rough=0.34, noise_scale=20.0, bump_str=0.02, var=0.04)
    pbr("Int_Book_Navy", (0.12, 0.18, 0.32), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Gold", (0.68, 0.52, 0.18), rough=0.60, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Burgundy", (0.42, 0.11, 0.12), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Paper_White", (0.92, 0.91, 0.88), rough=0.80, noise_scale=40.0, bump_str=0.02, var=0.03)
    pbr("Int_Stair_Concrete", (0.50, 0.50, 0.49), rough=0.78, noise_scale=28.0, bump_str=0.12, var=0.06)
    # r03/r04 finish palette: varied carpets, LVT wood corridors, break-room tile, teal wainscot, cork, books, upholstery
    tile_mat("Int_Floor_CarpetCharcoal", (0.145, 0.142, 0.140), (0.125, 0.122, 0.120), (0.100, 0.098, 0.096),
             scale=2.0, rough=0.93, bump_str=0.16, bw=0.50, rh=0.50, mortar=0.008)
    pbr("Int_Floor_CarpetSage", (0.38, 0.45, 0.36), rough=0.92, noise_scale=120.0, bump_str=0.14, var=0.08)
    pbr("Int_Floor_CarpetTaupe", (0.42, 0.37, 0.32), rough=0.92, noise_scale=120.0, bump_str=0.14, var=0.08)
    pbr("Int_Floor_CarpetNavy", (0.09, 0.13, 0.25), rough=0.92, noise_scale=120.0, bump_str=0.14, var=0.08)
    tile_mat("Int_Floor_LVT_Wood", (0.50, 0.35, 0.21), (0.46, 0.31, 0.18), (0.25, 0.17, 0.10), scale=1.0, rough=0.38,
             bump_str=0.06, bw=1.20, rh=0.18, mortar=0.006)
    tile_mat("Int_Tile_BreakFloor", (0.62, 0.40, 0.28), (0.56, 0.35, 0.24), (0.42, 0.38, 0.34), scale=2.0, rough=0.32)
    pbr("Int_Paint_Teal", (0.13, 0.34, 0.36), rough=0.52, noise_scale=40.0, bump_str=0.03, var=0.04)
    pbr("Int_Corkboard", (0.62, 0.46, 0.28), rough=0.92, noise_scale=150.0, bump_str=0.30, var=0.22)
    pbr("Int_Book_Green", (0.10, 0.28, 0.17), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Teal", (0.09, 0.34, 0.36), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Grey", (0.38, 0.40, 0.42), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Black", (0.07, 0.07, 0.08), rough=0.55, noise_scale=40.0, bump_str=0.04, var=0.05)
    pbr("Int_Book_Orange", (0.78, 0.36, 0.09), rough=0.62, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Tan", (0.62, 0.52, 0.36), rough=0.70, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Red", (0.62, 0.11, 0.09), rough=0.62, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Mesh_Chair", (0.07, 0.07, 0.08), rough=0.86, noise_scale=220.0, bump_str=0.35, var=0.20)
    pbr("Int_Fabric_Rust", (0.58, 0.27, 0.13), rough=0.90, noise_scale=100.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Teal", (0.11, 0.37, 0.39), rough=0.90, noise_scale=100.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Oat", (0.72, 0.66, 0.54), rough=0.92, noise_scale=100.0, bump_str=0.10, var=0.05)
    pbr("Int_Fabric_Grey", (0.30, 0.31, 0.33), rough=0.90, noise_scale=100.0, bump_str=0.10, var=0.05)
    pbr("Int_Wood_Ash", (0.70, 0.58, 0.42), rough=0.40, noise_scale=22.0, bump_str=0.05, coat=0.2, var=0.10)

    # Physical luminaire diffuser (soft warm-white emission on physical lens only; actual lighting via native invisible Cycles lights!)
    lum = bpy.data.materials.new("Int_Luminaire_Lens")
    lum.use_nodes = True
    bsdf = lum.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.97, 0.91, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.4
    M["Int_Luminaire_Lens"] = lum

    # Packed RGBA graphic display materials (distinct 1024-px screens, directory, blueprint, exit sign, wall art)
    def img_mat(mname, img, emit=0.0, rough=0.35):
        mat = bpy.data.materials.new(mname)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Linear"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        M[mname] = mat
        return mat

    img_mat("Tex_SCADA_Map", tex_scada_map("UPOF_SCADA_Map.png"), 0.85, 0.14)
    img_mat("Tex_SCADA_Trend", tex_scada_trend("UPOF_SCADA_Trend.png"), 0.85, 0.14)
    img_mat("Tex_SCADA_Electric", tex_scada_electric("UPOF_SCADA_Electric.png"), 0.85, 0.14)
    img_mat("Tex_SCADA_Alarms", tex_scada_alarms("UPOF_SCADA_Alarms.png"), 0.85, 0.14)
    img_mat("Tex_Directory_Map", tex_floorplan("UPOF_Directory_Floorplan.png"), 0.0, 0.35)
    img_mat("Tex_Blueprint", tex_blueprint("UPOF_Blueprint_Sheet.png"), 0.0, 0.55)
    img_mat("Int_Exit_Sign", tex_exit("UPOF_Exit_Sign.png"), 1.6, 0.30)
    for k in range(7):
        img_mat(f"Tex_WallArt{k}", tex_wall_art(f"UPOF_WallArt{k}.png", k), 0.0, 0.30)
    for pnum, plabel in PLATE_DEFS:
        img_mat(plate_key(pnum), tex_room_plate(f"UPOF_{plate_key(pnum)}.png", pnum, plabel), 0.0, 0.40)

    def emissive(name, col, strength):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.3
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = strength
        M[name] = mat
    emissive("Int_LED_Green", (0.10, 0.95, 0.25), 3.0)
    emissive("Int_LED_Amber", (1.0, 0.62, 0.08), 3.0)
    emissive("Int_LED_Blue", (0.15, 0.45, 1.0), 3.0)
    emissive("Ext_Downlight_Lens", (1.0, 0.92, 0.75), 6.0)

    pbr("Int_Duct_Galv", (0.66, 0.68, 0.70), rough=0.40, metal=0.70, noise_scale=20.0, bump_str=0.04, var=0.05)
    pbr("Int_Rack_Black", (0.05, 0.05, 0.06), rough=0.36, metal=0.5, noise_scale=30.0, bump_str=0.02, var=0.03)
    pbr("Int_Roll_Paper", (0.93, 0.92, 0.90), rough=0.70, noise_scale=60.0, bump_str=0.02, var=0.02)
    pbr("Ext_Splash_Block", (0.60, 0.59, 0.56), rough=0.86, noise_scale=26.0, bump_str=0.18, var=0.07)

    # T-bar suspended ceiling (2x4 lay-in tiles on a white tee grid, UV in absolute metres)
    act = bpy.data.materials.new("Int_Ceiling_ACT")
    act.use_nodes = True
    nt = act.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.squash = 1.0
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.0
    brk.inputs["Brick Width"].default_value = 1.20
    brk.inputs["Row Height"].default_value = 0.60
    brk.inputs["Color1"].default_value = (0.90, 0.90, 0.88, 1.0)
    brk.inputs["Color2"].default_value = (0.86, 0.86, 0.85, 1.0)
    brk.inputs["Mortar"].default_value = (0.97, 0.97, 0.97, 1.0)
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 140.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["Int_Ceiling_ACT"] = act

    return M

# ==============================================================================
# 4. 3D BEVELED SIGNAGE CONVERTER (ZERO FONT OBJECTS / ZERO FONT DATABLOCKS!)
# ==============================================================================
TEXT_BBOX: dict = {}

def add_3d_sign_text(text: str, u: float, v: float, z: float, size: float,
                     facing: str, mat: bpy.types.Material, coll: bpy.types.Collection,
                     root: bpy.types.Object, name: str):
    """Create crisp beveled 3D signage mesh from Blender built-in font, then purge font & curve datablocks."""
    font_curve = bpy.data.curves.new(name=f"_tmp_{name}", type="FONT")
    font_curve.body = text
    font_curve.size = size
    font_curve.extrude = 0.016
    font_curve.bevel_depth = 0.000
    font_curve.bevel_resolution = 0
    font_curve.align_x = "CENTER"
    font_curve.align_y = "CENTER"
    font_curve.resolution_u = 4
    tmp_obj = bpy.data.objects.new(name, font_curve)
    coll.objects.link(tmp_obj)
    tmp_obj.location = uv(u, v, z)
    if facing == "east":
        tmp_obj.rotation_euler = (math.pi * 0.5, 0.0, math.pi * 0.5 + THETA)
    elif facing == "north":
        tmp_obj.rotation_euler = (math.pi * 0.5, 0.0, math.pi + THETA)
    elif facing == "south":
        tmp_obj.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = tmp_obj.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(eval_obj)
    me.name = name
    me.materials.clear()
    me.materials.append(mat)
    # Re-centre glyph geometry on its true bounding box so plates can be sized from measured extents
    xs = [vv.co.x for vv in me.vertices]
    ys = [vv.co.y for vv in me.vertices]
    if xs:
        cx, cy = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5
        me.transform(Matrix.Translation((-cx, -cy, 0.0)))
        TEXT_BBOX[name] = (max(xs) - min(xs), max(ys) - min(ys))
    # Remove temp font object and curve datablock immediately
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.curves.remove(font_curve, do_unlink=True)
    # Apply transform into world vertices and merge close vertices cleanly
    mesh_obj = bpy.data.objects.new(name, me)
    mesh_obj.location = uv(u, v, z)
    if facing == "east":
        mesh_obj.rotation_euler = (math.pi * 0.5, 0.0, math.pi * 0.5 + THETA)
    elif facing == "north":
        mesh_obj.rotation_euler = (math.pi * 0.5, 0.0, math.pi + THETA)
    elif facing == "south":
        mesh_obj.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    coll.objects.link(mesh_obj)
    mesh_obj.parent = root
    return mesh_obj

# ==============================================================================
# 5. NATIVE INVISIBLE CYCLES LIGHT HELPER
# ==============================================================================
def add_native_light(name: str, ltype: str, u: float, v: float, z: float,
                     energy: float, color=(1.0, 0.96, 0.90),
                     sx: float = 1.10, sy: float = 0.55,
                     coll=None, root=None):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        if hasattr(ld, "spread"):
            ld.spread = math.radians(135.0)
    else:
        ld.shadow_soft_size = 0.18
    lo = bpy.data.objects.new(name, ld)
    lo.location = uv(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    # MANDATORY: 100% invisible to camera, glossy, transmission
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo

# ==============================================================================
# 6. ZERO-OVERLAP WALL-WITH-OPENINGS ENGINE (EXTERIOR SHELL + INTERIOR LINER)
# ==============================================================================
def split_rectangles_2d(a0: float, a1: float, z0: float, z1: float,
                        holes: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    """Decompose rectangle [a0,a1]x[z0,z1] minus axis-aligned holes into strictly non-overlapping rectangles."""
    # Clip holes to rect
    clipped = []
    for ha0, ha1, hz0, hz1 in holes:
        ca0, ca1 = max(a0, ha0), min(a1, ha1)
        cz0, cz1 = max(z0, hz0), min(z1, hz1)
        if ca1 > ca0 + 1e-4 and cz1 > cz0 + 1e-4:
            clipped.append((ca0, ca1, cz0, cz1))
    if not clipped:
        return [(a0, a1, z0, z1)]
    # Collect sorted unique Z cuts
    zs = sorted({z0, z1} | {h[2] for h in clipped} | {h[3] for h in clipped})
    out = []
    for i in range(len(zs) - 1):
        bz0, bz1 = zs[i], zs[i + 1]
        if bz1 <= bz0 + 1e-4:
            continue
        zm = 0.5 * (bz0 + bz1)
        # Active holes spanning this Z band
        band_holes = sorted([(h[0], h[1]) for h in clipped if h[2] < zm < h[3]])
        cur = a0
        for ha0, ha1 in band_holes:
            if ha0 > cur + 1e-4:
                out.append((cur, ha0, bz0, bz1))
            cur = max(cur, ha1)
        if a1 > cur + 1e-4:
            out.append((cur, a1, bz0, bz1))
    return out

def mat_has_ribs(is_pavilion):
    return not is_pavilion

def emit_layered_ext_wall(mb_ext: MeshBuilder, mb_int: MeshBuilder, mb_trim: MeshBuilder,
                          axis: str, pos_out: float, inward_sign: int,
                          a0: float, a1: float, z_bot: float, z_top_fn,
                          holes: list[tuple[float, float, float, float]],
                          M: dict, is_pavilion: bool = False,
                          rib_cuts: list[tuple[float, float, float, float]] | None = None):
    """Build exterior layered cladding (limestone plinth, brick wainscot, metal cladding + vertical ribs)
    and separate interior drywall liner with ZERO coplanar overlaps and ZERO exposed exterior indoors."""
    # Exterior layer occupies [pos_out .. pos_out + inward*EXT_T]
    # Interior drywall liner occupies [pos_out + inward*EXT_T .. pos_out + inward*(EXT_T+INT_T)]
    e_lo = min(pos_out, pos_out + inward_sign * EXT_T)
    e_hi = max(pos_out, pos_out + inward_sign * EXT_T)
    i_lo = min(pos_out + inward_sign * EXT_T, pos_out + inward_sign * (EXT_T + INT_T))
    i_hi = max(pos_out + inward_sign * EXT_T, pos_out + inward_sign * (EXT_T + INT_T))

    def put_box(mb, lo_t, hi_t, ca0, ca1, cz0, cz1, mat, uv_s=1.0):
        if axis == "v":  # wall runs along u (south/north facade), thickness in v
            mb.add_box(ca0, lo_t, cz0, ca1, hi_t, cz1, mat, uv_s)
        else:            # wall runs along v (west/east facade), thickness in u
            mb.add_box(lo_t, ca0, cz0, hi_t, ca1, cz1, mat, uv_s)

    # Vertical architectural material bands on exterior
    if is_pavilion:
        bands = [
            (0.00, 0.42, M["Ext_Limestone_Plinth"], 0.8),
            (0.42, 1.10, M["Ext_Purdue_Brick"], 1.0),
            (1.10, 3.82, M["Ext_Metal_Cladding"], 0.6),
        ]
        z_rect_top = 3.82
    else:
        z_rect_top = Z_ROOF_WEST - ROOF_THK  # 8.03m rectangular wall zone below monoslope gable/rake
        bands = [
            (0.00, 0.42, M["Ext_Limestone_Plinth"], 0.8),
            (0.42, 1.10, M["Ext_Purdue_Brick"], 1.0),
            (1.10, 3.84, M["Ext_Metal_Cladding"], 0.6),
            (3.84, 4.14, M["Ext_Dark_Bronze"], 0.6),
            (4.14, z_rect_top, M["Ext_Metal_Cladding"], 0.6),
        ]

    for bz0, bz1, mat, uvs in bands:
        if bz1 <= z_bot or bz0 >= z_rect_top:
            continue
        cz0, cz1 = max(z_bot, bz0), min(z_rect_top, bz1)
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, cz0, cz1, holes):
            put_box(mb_ext, e_lo, e_hi, ra0, ra1, rz0, rz1, mat, uvs)

    # Upper monoslope rake triangle/trapezoid above z_rect_top up to roof soffit (main building only!)
    if not is_pavilion:
        if axis == "v":  # south or north wall: roof slopes linearly along u!
            zt0 = z_top_fn(a0)
            zt1 = z_top_fn(a1)
            if zt0 > z_rect_top + 1e-4 or zt1 > z_rect_top + 1e-4:
                # Single clean quad prism along thickness [e_lo, e_hi]
                pts_bot = [(a0, e_lo, z_rect_top), (a1, e_lo, z_rect_top), (a1, e_hi, z_rect_top), (a0, e_hi, z_rect_top)]
                pts_top = [(a0, e_lo, zt0), (a1, e_lo, zt1), (a1, e_hi, zt1), (a0, e_hi, zt0)]
                mb_ext.add_quad_prism(pts_bot, pts_top, M["Ext_Metal_Cladding"])
        else:
            # East wall (constant high Z) or West wall (constant low Z)
            zt = z_top_fn(pos_out)
            if zt > z_rect_top + 1e-4:
                for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z_rect_top, zt, holes):
                    put_box(mb_ext, e_lo, e_hi, ra0, ra1, rz0, rz1, M["Ext_Metal_Cladding"], 0.6)

    # Continuous vertical standing-seam ribs (one rib per position, only clipped around real openings / hoods)
    if mat_has_ribs(is_pavilion):
        rib_step = 0.60
        r_cur = math.ceil((a0 + 0.14) / rib_step) * rib_step
        while r_cur < a1 - 0.14:
            r_here = r_cur
            r_cur += rib_step
            if axis == "u" and (r_here < WALL_V0 + 0.72 or r_here > WALL_V1 - 0.72):
                continue
            in_pav = axis == "u" and abs(pos_out - WALL_U1) < 0.05 and (6.65 < r_here < 13.35)
            ztop_here = z_top_fn(r_here) - 0.10
            ivals = [(1.12, 3.82), (4.40 if in_pav else 4.16, ztop_here)]
            if in_pav:
                ivals = [ivals[1]]
            for ha0, ha1, hz0, hz1 in holes:
                if ha0 - 0.12 < r_here < ha1 + 0.12:
                    cut0, cut1 = hz0 - 0.11, hz1 + (0.24 if hz0 < 0.5 else 0.08)
                    nv = []
                    for iz0, iz1 in ivals:
                        if iz1 <= cut0 or iz0 >= cut1:
                            nv.append((iz0, iz1))
                        else:
                            if cut0 > iz0:
                                nv.append((iz0, cut0))
                            if cut1 < iz1:
                                nv.append((cut1, iz1))
                    ivals = nv
            for ca0, ca1, cz0, cz1 in (rib_cuts or []):
                if ca0 <= r_here <= ca1:
                    nv = []
                    for iz0, iz1 in ivals:
                        if iz1 <= cz0 or iz0 >= cz1:
                            nv.append((iz0, iz1))
                        else:
                            if cz0 > iz0:
                                nv.append((iz0, cz0))
                            if cz1 < iz1:
                                nv.append((cz1, iz1))
                    ivals = nv
            rlo, rhi = (pos_out - 0.026, pos_out) if inward_sign > 0 else (pos_out, pos_out + 0.026)
            for iz0, iz1 in ivals:
                if iz1 - iz0 >= 0.35:
                    put_box(mb_trim, rlo, rhi, r_here - 0.022, r_here + 0.022, iz0, iz1, M["Ext_Metal_Rib"])

    # Interior drywall liner (strictly on interior face, split around exact same holes, floor-to-ceiling!)
    # Floor 1 interior drywall: Z_F1 .. Z_C1, plus plenum backing Z_C1 .. Z_F2 (if main)
    # Inset a0/a1 on N/S walls so interior drywall liners NEVER overlap at interior corners!
    ia0 = a0 + (EXT_T + INT_T if axis == "v" else 0.0)
    ia1 = a1 - (EXT_T + INT_T if axis == "v" else 0.0)
    if is_pavilion:
        # N/S pavilion liners start at the west vestibule liner (covers NW/SW corner strip, no exposed cladding indoors)
        ia0 = (WALL_U1 + 0.004) if axis == "v" else a0
        ia1 = a1 - (EXT_T + INT_T if axis == "v" else 0.0)
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, Z_F1, Z_C1, holes):
            put_box(mb_int, i_lo, i_hi, ra0, ra1, rz0, rz1, M["Int_Drywall"], 0.5)
    else:
        for z_lo, z_hi in [(Z_F1, Z_C1), (Z_F2, Z_C2)]:
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, z_lo, z_hi, holes):
                put_box(mb_int, i_lo, i_hi, ra0, ra1, rz0, rz1, M["Int_Drywall"], 0.5)
        # Also line the stairwell east/interior vertical span between F1 ceiling and F2 floor (Z_C1..Z_F2)
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, Z_C1, Z_F2, holes):
            put_box(mb_int, i_lo, i_hi, ra0, ra1, rz0, rz1, M["Int_Drywall"], 0.5)


def add_window_unit(mb_frame: MeshBuilder, mb_glass: MeshBuilder, mb_int_trim: MeshBuilder,
                    axis: str, pos_out: float, inward_sign: int,
                    a0: float, a1: float, z0: float, z1: float,
                    M: dict, frosted: bool = False, mullions: int = 1, transom_z: float | None = None):
    """Complete zero-overlap through-wall window: bronze frame, mullions, glass, limestone sill,
    bronze drip header, and 4-sided interior painted casing + deep interior sill."""
    ft = 0.055  # outer frame bar width
    wall_t = EXT_T + INT_T  # 0.28m
    pos_in = pos_out + inward_sign * wall_t
    # Frame sits inside opening depth [pos_out + 0.04*inw .. pos_out + 0.16*inw]
    f0 = pos_out + inward_sign * 0.04
    f1 = pos_out + inward_sign * 0.16
    flo, fhi = min(f0, f1), max(f0, f1)
    # Glass pane centered cleanly inside frame
    gc = 0.5 * (flo + fhi)
    glo, ghi = gc - 0.012, gc + 0.012

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat)

    # 4 non-overlapping exterior bronze frame bars
    box(mb_frame, flo, fhi, a0, a1, z0, z0 + ft, M["Ext_Dark_Bronze"])
    box(mb_frame, flo, fhi, a0, a1, z1 - ft, z1, M["Ext_Dark_Bronze"])
    box(mb_frame, flo, fhi, a0, a0 + ft, z0 + ft, z1 - ft, M["Ext_Dark_Bronze"])
    box(mb_frame, flo, fhi, a1 - ft, a1, z0 + ft, z1 - ft, M["Ext_Dark_Bronze"])

    # Interior window jamb liners (cleanly bridging from frame back to interior wall face!)
    j0 = pos_out + inward_sign * 0.16
    j1 = pos_in
    jlo, jhi = min(j0, j1), max(j0, j1)
    jt = 0.022
    box(mb_int_trim, jlo, jhi, a0, a1, z0, z0 + jt, M["Int_Trim_White"])
    box(mb_int_trim, jlo, jhi, a0, a1, z1 - jt, z1, M["Int_Trim_White"])
    box(mb_int_trim, jlo, jhi, a0, a0 + jt, z0 + jt, z1 - jt, M["Int_Trim_White"])
    box(mb_int_trim, jlo, jhi, a1 - jt, a1, z0 + jt, z1 - jt, M["Int_Trim_White"])

    # 4-sided interior casing proud of drywall (+0.018m into room, ZERO overlap with jambs!)
    c0 = pos_in
    c1 = pos_in + inward_sign * 0.020
    clo, chi = min(c0, c1), max(c0, c1)
    cw = 0.075
    # Deep interior sill proud by 0.045m
    s_in0 = pos_in
    s_in1 = pos_in + inward_sign * 0.045
    silo, sihi = min(s_in0, s_in1), max(s_in0, s_in1)
    box(mb_int_trim, silo, sihi, a0 - cw - 0.02, a1 + cw + 0.02, z0 - 0.032, z0 + 0.002, M["Int_Trim_White"])
    box(mb_int_trim, clo, chi, a0 - cw, a1 + cw, z1, z1 + cw, M["Int_Trim_White"])
    box(mb_int_trim, clo, chi, a0 - cw, a0, z0 + 0.002, z1, M["Int_Trim_White"])
    box(mb_int_trim, clo, chi, a1, a1 + cw, z0 + 0.002, z1, M["Int_Trim_White"])

    # Exterior limestone sloped sill (strictly proud of pos_out, offset 9mm below z0!) & dark-bronze drip header (+9mm above z1!)
    es0 = pos_out - inward_sign * 0.060
    es1 = pos_out
    eslo, eshi = min(es0, es1), max(es0, es1)
    box(mb_frame, eslo, eshi, a0 - 0.04, a1 + 0.04, z0 - 0.090, z0 - 0.009, M["Ext_Limestone_Plinth"])
    eh0 = pos_out - inward_sign * 0.050
    eh1 = pos_out
    ehlo, ehhi = min(eh0, eh1), max(eh0, eh1)
    box(mb_frame, ehlo, ehhi, a0 - 0.03, a1 + 0.03, z1 + 0.009, z1 + 0.060, M["Ext_Dark_Bronze"])

    # Vertical mullions & horizontal transoms (split glass cleanly into panes -> ZERO glass/mullion overlap!)
    mt = 0.038
    xs = [a0 + ft]
    for k in range(1, mullions + 1):
        xm = a0 + (a1 - a0) * (k / (mullions + 1))
        xs.extend([xm - mt * 0.5, xm + mt * 0.5])
        box(mb_frame, flo + 0.01, fhi - 0.01, xm - mt * 0.5, xm + mt * 0.5, z0 + ft, z1 - ft, M["Ext_Dark_Bronze"])
    xs.append(a1 - ft)

    zs_pane = [(z0 + ft, z1 - ft)]
    if transom_z is not None and (z0 + ft + 0.12) < transom_z < (z1 - ft - 0.12):
        # Horizontal transom bars cleanly split between mullions (zero mullion crossing overlap!)
        for bi in range(0, len(xs), 2):
            pa0, pa1 = xs[bi], xs[bi + 1]
            box(mb_frame, flo + 0.01, fhi - 0.01, pa0, pa1, transom_z - mt * 0.5, transom_z + mt * 0.5, M["Ext_Dark_Bronze"])
        zs_pane = [(z0 + ft, transom_z - mt * 0.5), (transom_z + mt * 0.5, z1 - ft)]

    gmat = M["Glazing_Frosted"] if frosted else M["Glazing_Clear"]
    for bi in range(0, len(xs), 2):
        pa0, pa1 = xs[bi], xs[bi + 1]
        for pz0, pz1 in zs_pane:
            box(mb_glass, glo, ghi, pa0 + 0.002, pa1 - 0.002, pz0 + 0.002, pz1 - 0.002, gmat)


def add_ext_door(mb_frame: MeshBuilder, mb_glass: MeshBuilder, mb_int_trim: MeshBuilder,
                 axis: str, pos_out: float, inward_sign: int,
                 a0: float, a1: float, z0: float, z1: float, M: dict,
                 double: bool = False, full_lite: bool = True, canopy: bool = True, tie_z: float | None = None):
    """Exterior commercial glazed/metal entrance door with frame, kickplate, vision glazing,
    dual-side lever/pull hardware, interior casing, and optional cantilevered bronze canopy."""
    wall_t = EXT_T + INT_T
    pos_in = pos_out + inward_sign * wall_t
    f0 = pos_out + inward_sign * 0.04
    f1 = pos_out + inward_sign * 0.22
    flo, fhi = min(f0, f1), max(f0, f1)
    ft = 0.055

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat)

    # Threshold & perimeter frame (3 bars: head + 2 jambs)
    box(mb_frame, flo, fhi, a0, a1, z0, z0 + 0.025, M["Int_Stainless"])
    box(mb_frame, flo, fhi, a0, a1, z1 - ft, z1, M["Ext_Dark_Bronze"])
    box(mb_frame, flo, fhi, a0, a0 + ft, z0 + 0.025, z1 - ft, M["Ext_Dark_Bronze"])
    box(mb_frame, flo, fhi, a1 - ft, a1, z0 + 0.025, z1 - ft, M["Ext_Dark_Bronze"])

    # Interior 3-sided casing proud of drywall
    c0 = pos_in
    c1 = pos_in + inward_sign * 0.020
    clo, chi = min(c0, c1), max(c0, c1)
    cw = 0.08
    box(mb_int_trim, clo, chi, a0 - cw, a1 + cw, z1, z1 + cw, M["Int_Trim_White"])
    box(mb_int_trim, clo, chi, a0 - cw, a0, z0, z1, M["Int_Trim_White"])
    box(mb_int_trim, clo, chi, a1, a1 + cw, z0, z1, M["Int_Trim_White"])

    # Door leaves (single or double) with recessed vision glazing + push/pull stainless hardware
    dm = 0.5 * (flo + fhi)
    dlo, dhi = dm - 0.026, dm + 0.026
    glo, ghi = dm - 0.010, dm + 0.010
    leaves = [(a0 + ft + 0.008, 0.5*(a0+a1) - 0.006), (0.5*(a0+a1) + 0.006, a1 - ft - 0.008)] if double else [(a0 + ft + 0.008, a1 - ft - 0.008)]
    for idx, (la0, la1) in enumerate(leaves):
        dz0, dz1 = z0 + 0.030, z1 - ft - 0.008
        if full_lite:
            stile = 0.11
            kick = 0.30
            top_r = 0.12
            box(mb_frame, dlo, dhi, la0, la1, dz0, dz0 + kick, M["Ext_Dark_Bronze"])
            box(mb_frame, dlo, dhi, la0, la1, dz1 - top_r, dz1, M["Ext_Dark_Bronze"])
            box(mb_frame, dlo, dhi, la0, la0 + stile, dz0 + kick, dz1 - top_r, M["Ext_Dark_Bronze"])
            box(mb_frame, dlo, dhi, la1 - stile, la1, dz0 + kick, dz1 - top_r, M["Ext_Dark_Bronze"])
            # Stainless kickplate proud 9mm off lower rail
            kp_o0, kp_o1 = (dlo - 0.009, dlo) if inward_sign > 0 else (dhi, dhi + 0.009)
            box(mb_frame, kp_o0, kp_o1, la0 + 0.02, la1 - 0.02, dz0 + 0.02, dz0 + kick - 0.02, M["Int_Stainless"])
            # Vision glass
            box(mb_glass, glo, ghi, la0 + stile + 0.002, la1 - stile - 0.002, dz0 + kick + 0.002, dz1 - top_r - 0.002, M["Glazing_Clear"])
            # Vertical stainless pull handles on BOTH sides
            ha = (la1 - 0.06) if (not double or idx == 0) else (la0 + 0.06)
            for sgn in (-1, 1):
                ht0 = (dlo - 0.055) if sgn < 0 else (dhi + 0.035)
                ht1 = ht0 + 0.020
                box(mb_frame, ht0, ht1, ha - 0.012, ha + 0.012, dz0 + 0.90, dz0 + 1.32, M["Int_Stainless"])
                # Standoffs
                st0, st1 = (ht1, dlo) if sgn < 0 else (dhi, ht0)
                box(mb_frame, st0, st1, ha - 0.010, ha + 0.010, dz0 + 0.93, dz0 + 0.96, M["Int_Stainless"])
                box(mb_frame, st0, st1, ha - 0.010, ha + 0.010, dz0 + 1.26, dz0 + 1.29, M["Int_Stainless"])
        else:
            # Flush steel service door with upper vision lite
            vz0, vz1 = dz0 + 1.20, dz1 - 0.18
            va0, va1 = la0 + 0.18, la1 - 0.18
            box(mb_frame, dlo, dhi, la0, la1, dz0, vz0, M["Int_Steel_Painted"])
            box(mb_frame, dlo, dhi, la0, la1, vz1, dz1, M["Int_Steel_Painted"])
            box(mb_frame, dlo, dhi, la0, va0, vz0, vz1, M["Int_Steel_Painted"])
            box(mb_frame, dlo, dhi, va1, la1, vz0, vz1, M["Int_Steel_Painted"])
            box(mb_glass, glo, ghi, va0 + 0.002, va1 - 0.002, vz0 + 0.002, vz1 - 0.002, M["Glazing_Clear"])
            # Lever handles both sides
            ha = la1 - 0.10
            for sgn in (-1, 1):
                ht0 = (dlo - 0.055) if sgn < 0 else (dhi + 0.015)
                box(mb_frame, ht0, ht0 + 0.040, ha - 0.11, ha + 0.02, dz0 + 0.96, dz0 + 0.99, M["Int_Stainless"])

    # Exterior cantilevered bronze rain canopy (only when projecting into non-bounds-breaking space or tucked cleanly)
    if canopy:
        proj = 0.85
        c_out0 = pos_out - inward_sign * proj
        c_out1 = pos_out
        clo_c, chi_c = min(c_out0, c_out1), max(c_out0, c_out1)
        box(mb_frame, clo_c, chi_c, a0 - 0.25, a1 + 0.25, z1 + 0.08, z1 + 0.20, M["Ext_Dark_Bronze"])
        # Tie-rods back to wall
        for ta in (a0 - 0.10, a1 + 0.10):
            if axis == "v":
                p_wall = (ta, pos_out, tie_z if tie_z is not None else z1 + 0.72)
                p_tip = (ta, pos_out - inward_sign * (proj - 0.12), z1 + 0.20)
            else:
                p_wall = (pos_out, ta, tie_z if tie_z is not None else z1 + 0.72)
                p_tip = (pos_out - inward_sign * (proj - 0.12), ta, z1 + 0.20)
            mb_frame.add_horiz_cyl(p_wall, p_tip, 0.014, 10, M["Ext_Dark_Bronze"])


def build_exterior_shell_and_roof(M: dict, coll, root):
    mb_ext = MeshBuilder("UPOF_Exterior_Walls")
    mb_int_liner = MeshBuilder("UPOF_Interior_Perimeter_Drywall")
    mb_trim = MeshBuilder("UPOF_Exterior_Trim_Frames")
    mb_glass = MeshBuilder("UPOF_Glazing")
    mb_int_trim = MeshBuilder("UPOF_Interior_Window_Casings")
    mb_roof = MeshBuilder("UPOF_Roofs_And_HVAC")
    for _mb in (mb_ext, mb_int_liner, mb_int_trim):
        _mb.inset_uv = 0.0006

    # ==========================================================================
    # A. MAIN 2-STORY FACADES WITH EXACT OPENINGS (ZERO BLOCKED GLAZING!)
    # ==========================================================================
    # Floor 1 window Z=[1.10, 2.65], Floor 2 window Z=[4.95, 6.50]
    # 1. NORTH FACADE (v = WALL_V1 = 23.90, inward = -1)
    n_wins_f1 = [(1.60, 4.00), (5.00, 7.40), (8.40, 10.60), (11.60, 13.80), (14.60, 16.80)]
    n_wins_f2 = [(1.60, 4.00), (5.00, 7.40), (8.40, 10.60), (11.60, 13.80), (14.60, 16.80)]
    # Make sure no F1/F2 partition hits these windows!
    # Check F1 North rooms: NW Bullpen u=0.42..12.80, NE Deputy Office u=12.94..17.72 -> partition at u=12.80..12.94!
    # Wait! (11.60, 13.80) would straddle u=12.87!! GREAT CATCH!! Adjust bay 4 to (10.80, 12.40) and bay 5 to (14.00, 16.60)!!
    # Check F2 North rooms: NW Eng Studio u=0.42..7.64, Corridor u=7.78..10.04, NE Director Office u=10.18..17.72!
    # Wait: partition at u=7.64..7.78 and u=10.04..10.18!
    # So align ALL North windows cleanly inside rooms on BOTH floors:
    #   Bay 1: (1.40, 3.80) -> inside F1 Bullpen & F2 Studio
    #   Bay 2: (4.80, 7.20) -> inside F1 Bullpen & F2 Studio
    #   Bay 3: (8.15, 9.70) -> inside F1 Bullpen & F2 Corridor end!
    #   Bay 4: (10.60, 12.40) -> inside F1 Bullpen & F2 Director Office!
    #   Bay 5: (13.80, 16.60) -> inside F1 Deputy Office & F2 Director Office!
    n_bays = [(1.40, 3.80), (4.80, 7.20), (8.15, 9.70), (10.60, 12.40), (13.80, 16.60)]
    n_holes = [(a0, a1, 1.10, 2.65) for a0, a1 in n_bays] + [(a0, a1, 4.95, 6.50) for a0, a1 in n_bays]
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", WALL_V1, -1,
                          WALL_U0, WALL_U1, 0.0, lambda u: z_roof_top(u) - ROOF_THK, n_holes, M)
    for a0, a1 in n_bays:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", WALL_V1, -1, a0, a1, 1.10, 2.65, M, mullions=1, transom_z=2.12)
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", WALL_V1, -1, a0, a1, 4.95, 6.50, M, mullions=1, transom_z=5.97)

    # 2. SOUTH FACADE (v = WALL_V0 = 0.14, inward = +1)
    # Check F1 South rooms: Women's RR (0.42..3.95), Men's RR (4.09..7.64), Corridor+South Door (7.78..10.04), Room 102 Conf (10.18..17.72)
    # Check F2 South rooms: Mech/Server (0.42..7.64), BAS/SCADA Control (7.78..17.72) -> wait, let's check F2 corridor!
    # On F2, N-S corridor runs u=7.78..10.04 from v=7.34..23.62, and BAS/SCADA Control runs u=7.78..17.72, v=0.42..7.20!
    # So South windows are 100% clear of EVERY partition on BOTH floors:
    #   F1: Women's RR frosted (1.30, 3.10), Men's RR frosted (4.90, 6.70), South Exit Door (8.30, 9.52, Z=0.20..2.45),
    #       Room 102 Conf clear (11.10, 13.70) & (14.50, 16.90)
    #   F2: Mech/IT high clerestory-clear (1.40, 3.60) & (4.60, 6.80), BAS/SCADA Control (8.40, 10.60), (11.40, 13.80), (14.60, 16.90)
    s_f1_wins = [(1.30, 3.10, True), (4.90, 6.70, True), (11.10, 13.70, False), (14.50, 16.90, False)]
    s_f2_wins = [(1.40, 3.60, False), (4.60, 6.80, False), (8.40, 10.60, False), (11.40, 13.80, False), (14.60, 16.90, False)]
    s_door = (8.30, 9.52, Z_F1, 2.45)
    s_holes = [(a0, a1, 1.10, 2.65) for a0, a1, _ in s_f1_wins] + [s_door] + [(a0, a1, 4.95, 6.50) for a0, a1, _ in s_f2_wins]
    s_rib_cuts = [
        (7.00, 7.62, 5.15, 6.25),   # South F2 relief-air louver
        (8.68, 9.14, 2.45, 3.12),   # South door wall-pack (no orphaned rib stub below fixture)
        (10.10, 10.96, 1.10, 1.98), # South electric meter & disconnect enclosure
        (7.82, 8.12, 1.28, 1.60),   # Knox box
    ]
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", WALL_V0, +1,
                          WALL_U0, WALL_U1, 0.0, lambda u: z_roof_top(u) - ROOF_THK, s_holes, M,
                          rib_cuts=s_rib_cuts)
    for a0, a1, fr in s_f1_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", WALL_V0, +1, a0, a1, 1.10, 2.65, M, frosted=fr, mullions=1, transom_z=2.12)
    for a0, a1, fr in s_f2_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", WALL_V0, +1, a0, a1, 4.95, 6.50, M, frosted=fr, mullions=1, transom_z=5.97)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "v", WALL_V0, +1, s_door[0], s_door[1], s_door[2], s_door[3], M,
                 double=False, full_lite=True, canopy=False)
    # Flush south wall drip hood (stays strictly within v >= 0.00!)
    mb_trim.add_box(s_door[0] - 0.16, 0.01, s_door[3] + 0.06, s_door[1] + 0.16, WALL_V0, s_door[3] + 0.18, M["Ext_Dark_Bronze"])
    # South concrete entry threshold landing strictly within v=[0.01, WALL_V0]
    mb_ext.add_box(s_door[0] - 0.25, 0.01, 0.00, s_door[1] + 0.25, WALL_V0, Z_F1 - 0.01, M["Ext_Concrete_Walk"])

    # 3. WEST FACADE (u = WALL_U0 = 0.14, inward = +1)
    # Check F1 West rooms: Women's RR (0.42..5.40), Breakroom (5.54..10.64), E-W Corridor + West Door (10.78..13.20), NW Bullpen (13.34..23.62)
    # Check F2 West rooms: Mech/Server (0.42..5.24), Plan Archive (5.38..11.44), NW Eng Studio (11.58..23.62)
    w_f1_wins = [(1.60, 3.80, True), (6.50, 9.60, False), (14.40, 16.90, False), (17.70, 20.10, False), (20.80, 22.80, False)]
    w_f2_wins = [(1.60, 4.00, False), (6.30, 8.50, False), (9.10, 11.00, False), (12.80, 15.20, False), (16.40, 18.80, False), (20.00, 22.60, False)]
    w_door = (11.42, 12.56, Z_F1, 2.45)
    w_holes = [(a0, a1, 1.10, 2.65) for a0, a1, _ in w_f1_wins] + [w_door] + [(a0, a1, 4.95, 6.50) for a0, a1, _ in w_f2_wins]
    w_rib_cuts = [
        (4.35, 5.15, 5.05, 6.35),   # West F2 mechanical-room louver
        (11.75, 12.25, 2.45, 3.12), # West door wall-pack (no orphaned rib stub below fixture)
        (9.90, 10.30, 1.00, 1.38),  # West service junction box
    ]
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "u", WALL_U0, +1,
                          WALL_V0 + EXT_T, WALL_V1 - EXT_T, 0.0, lambda u: z_roof_top(WALL_U0) - ROOF_THK, w_holes, M,
                          rib_cuts=w_rib_cuts)
    for a0, a1, fr in w_f1_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", WALL_U0, +1, a0, a1, 1.10, 2.65, M, frosted=fr, mullions=1, transom_z=2.12)
    for a0, a1, fr in w_f2_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", WALL_U0, +1, a0, a1, 4.95, 6.50, M, frosted=fr, mullions=1, transom_z=5.97)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "u", WALL_U0, +1, w_door[0], w_door[1], w_door[2], w_door[3], M,
                 double=False, full_lite=False, canopy=False)
    mb_trim.add_box(0.01, w_door[0] - 0.14, w_door[3] + 0.06, WALL_U0, w_door[1] + 0.14, w_door[3] + 0.18, M["Ext_Dark_Bronze"])
    mb_ext.add_box(0.01, w_door[0] - 0.22, 0.00, WALL_U0, w_door[1] + 0.22, Z_F1 - 0.01, M["Ext_Concrete_Walk"])

    # 4. EAST FACADE OF MAIN BLOCK (u = WALL_U1 = 18.00, inward = -1)
    # Check F1 East rooms:
    #   Room 102 Conf (0.42..6.64), Lobby opening into East Pavilion (v=7.08..12.94, wide cased opening v=8.30..11.70, Z=0.20..2.75),
    #   Enclosed Stairwell (13.34..17.64 -> tall stairwell daylight window v=14.10..16.80, Z=1.10..6.50!),
    #   Building Deputy Office 100.07 (17.78..23.62 -> F1 window v=19.20..22.20)
    # Check F2 East rooms:
    #   BAS/SCADA Control (0.42..7.20 -> F2 windows v=1.60..4.00, 4.60..6.60),
    #   Senior Project Engineer Office (7.34..13.20 -> F2 windows v=8.30..10.40, 11.00..12.70),
    #   Stairwell (13.34..17.64 -> shares tall window v=14.10..16.80!),
    #   Director of Utilities Office (17.78..23.62 -> F2 window v=19.20..22.20)
    e_f1_wins = [(1.60, 4.00), (4.60, 6.20), (19.20, 22.20)]
    e_f2_wins = [(1.60, 4.00), (4.60, 6.60), (8.30, 10.40), (11.00, 12.70), (19.20, 22.20)]
    e_stair_win = (14.10, 16.80, 2.45, 6.50)
    e_pav_open = (8.30, 11.70, 0.00, 2.75)
    # Note: where East Pavilion meets main East wall (v=6.80..13.22, Z=0..3.85), interior of pavilion touches main wall!
    # So cover the pavilion-facing side of u=18.00 (v=7.08..12.94, Z=Z_F1..Z_C1) with interior drywall on the PAVILION side (done in pavilion interior)!
    e_holes = (
        [(a0, a1, 1.10, 2.65) for a0, a1 in e_f1_wins]
        + [(a0, a1, 4.95, 6.50) for a0, a1 in e_f2_wins]
        + [e_stair_win, e_pav_open]
    )
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "u", WALL_U1, -1,
                          WALL_V0 + EXT_T, WALL_V1 - EXT_T, 0.0, lambda u: z_roof_top(WALL_U1) - ROOF_THK, e_holes, M)
    for a0, a1 in e_f1_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", WALL_U1, -1, a0, a1, 1.10, 2.65, M, mullions=1, transom_z=2.12)
    for a0, a1 in e_f2_wins:
        add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", WALL_U1, -1, a0, a1, 4.95, 6.50, M, mullions=1, transom_z=5.97)
    # Tall East Stairwell Curtain-Wall Window (two transom bars at Z=3.35 & Z=4.85, zero overlap!)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", WALL_U1, -1, e_stair_win[0], e_stair_win[1],
                    e_stair_win[2], e_stair_win[3], M, mullions=2, transom_z=3.95)

    # Cased interior opening between East Entry Vestibule and F1 Reception Lobby (e_pav_open)
    mb_int_trim.add_box(WALL_U1 - EXT_T - INT_T, e_pav_open[0], e_pav_open[3] - 0.04, WALL_U1 + 0.02, e_pav_open[1], e_pav_open[3], M["Int_Wood_Maple"])
    mb_int_trim.add_box(WALL_U1 - EXT_T - INT_T, e_pav_open[0], Z_F1, WALL_U1 + 0.02, e_pav_open[0] + 0.04, e_pav_open[3] - 0.04, M["Int_Wood_Maple"])
    mb_int_trim.add_box(WALL_U1 - EXT_T - INT_T, e_pav_open[1] - 0.04, Z_F1, WALL_U1 + 0.02, e_pav_open[1], e_pav_open[3] - 0.04, M["Int_Wood_Maple"])

    # --------------------------------------------------------------------------
    # F07: ground-level service/utility details (all attached to the wall faces, inside manifest bounds)
    # --------------------------------------------------------------------------
    def _lvr(side, a0, a1, z0, z1):
        """Louver: bronze frame + dark matte recessed plenum shadow box + sloped bronze blades."""
        D = 0.075
        fw = 0.045
        bron, dark = M["Ext_Dark_Bronze"], M["Ext_Louver_Plenum"]
        def bx(p0, p1, q0, q1, y0, y1):
            if side == "s":
                mb_trim.add_box(p0, WALL_V0 - y1, q0, p1, WALL_V0 - y0, q1, bron)
            else:
                mb_trim.add_box(WALL_U0 - y1, p0, q0, WALL_U0 - y0, p1, q1, bron)
        def bk(p0, p1, q0, q1, y0, y1):
            if side == "s":
                mb_trim.add_box(p0, WALL_V0 - y1, q0, p1, WALL_V0 - y0, q1, dark)
            else:
                mb_trim.add_box(WALL_U0 - y1, p0, q0, WALL_U0 - y0, p1, q1, dark)
        bk(a0 + fw, a1 - fw, z0 + fw, z1 - fw, 0.0, 0.022)
        bx(a0, a0 + fw, z0, z1, 0.0, D)
        bx(a1 - fw, a1, z0, z1, 0.0, D)
        bx(a0 + fw, a1 - fw, z0, z0 + fw, 0.0, D)
        bx(a0 + fw, a1 - fw, z1 - fw, z1, 0.0, D)
        n = int((z1 - z0 - 2 * fw) / 0.085)
        pitch_step = (z1 - z0 - 2 * fw) / n
        yaw = -math.pi / 2 if side == "s" else math.pi
        for i in range(n):
            zc = z0 + fw + pitch_step * (i + 0.5)
            cu_ = 0.5 * (a0 + a1)
            if side == "s":
                mb_trim.add_rotated_box(cu_, WALL_V0 - 0.046, zc, 0.068, a1 - a0 - 2 * fw, 0.010, yaw, bron, 0.62)
            else:
                mb_trim.add_rotated_box(WALL_U0 - 0.046, cu_, zc, 0.068, a1 - a0 - 2 * fw, 0.010, yaw, bron, 0.62)
    _lvr("w", 4.40, 5.10, 5.10, 6.30)          # west F2 mechanical-room louver
    _lvr("s", 7.05, 7.56, 5.20, 6.20)          # south F2 relief-air louver

    # South wall: electric meter, disconnect, conduit riser terminating cleanly via LB body below F2 belt band (F06)
    gal, bron = M["Ext_RTU_Galv"], M["Ext_Dark_Bronze"]
    mb_trim.add_box(10.15, WALL_V0 - 0.095, 1.25, 10.47, WALL_V0, 1.80, gal)                     # meter socket
    mb_trim.add_horiz_cyl((10.31, WALL_V0 - 0.095, 1.525), (10.31, WALL_V0 - 0.150, 1.525), 0.095, 20, M["Ext_Soffit_Alum"])   # meter ring
    mb_trim.add_horiz_cyl((10.31, WALL_V0 - 0.150, 1.525), (10.31, WALL_V0 - 0.165, 1.525), 0.075, 20, M["Ext_Sign_Gold"])      # dial face
    mb_trim.add_box(10.58, WALL_V0 - 0.100, 1.15, 10.92, WALL_V0, 1.95, gal)                     # fused disconnect
    mb_trim.add_box(10.72, WALL_V0 - 0.125, 1.55, 10.78, WALL_V0 - 0.100, 1.82, bron)           # handle
    mb_trim.add_horiz_cyl((10.47, WALL_V0 - 0.030, 1.52), (10.58, WALL_V0 - 0.030, 1.52), 0.016, 10, gal)  # meter-to-disconnect nipple
    mb_trim.add_horiz_cyl((10.31, WALL_V0 - 0.035, 1.80), (10.31, WALL_V0 - 0.035, 3.10), 0.020, 12, gal)  # F1 riser conduit
    for zs in (2.15, 2.75):
        mb_trim.add_box(10.285, WALL_V0 - 0.050, zs, 10.335, WALL_V0, zs + 0.035, bron)         # conduit straps
    # Cast-aluminum LB conduit body + cover plate + wall-penetration collar below F2 belt band
    mb_trim.add_box(10.275, WALL_V0 - 0.072, 3.10, 10.345, WALL_V0 - 0.010, 3.24, gal)           # LB body
    mb_trim.add_box(10.281, WALL_V0 - 0.081, 3.115, 10.339, WALL_V0 - 0.072, 3.225, M["Ext_Soffit_Alum"])  # LB cover plate
    mb_trim.add_box(10.265, WALL_V0 - 0.010, 3.12, 10.355, WALL_V0, 3.22, bron)                  # wall-penetration collar
    mb_trim.add_horiz_cyl((10.75, WALL_V0 - 0.035, 0.45), (10.75, WALL_V0 - 0.035, 1.15), 0.018, 12, gal)  # feeder down to slab
    # Knox box and door-side wall pack
    mb_trim.add_box(7.86, WALL_V0 - 0.075, 1.32, 8.08, WALL_V0, 1.56, bron)
    mb_trim.add_box(7.93, WALL_V0 - 0.090, 1.41, 8.01, WALL_V0 - 0.075, 1.47, M["Ext_Sign_Gold"])
    def _wallpack(side, c, z):
        if side == "s":
            mb_trim.add_box(c - 0.19, WALL_V0 - 0.130, z, c + 0.19, WALL_V0, z + 0.24, bron)
            mb_trim.add_box(c - 0.15, WALL_V0 - 0.130, z - 0.030, c + 0.15, WALL_V0 - 0.020, z, M["Ext_Downlight_Lens"])
        else:
            mb_trim.add_box(WALL_U0 - 0.130, c - 0.19, z, WALL_U0, c + 0.19, z + 0.24, bron)
            mb_trim.add_box(WALL_U0 - 0.130, c - 0.15, z - 0.030, WALL_U0 - 0.020, c + 0.15, z, M["Ext_Downlight_Lens"])
    _wallpack("s", 0.5 * (s_door[0] + s_door[1]), 2.86)
    _wallpack("w", 0.5 * (w_door[0] + w_door[1]), 2.86)
    # West wall: hose bib + junction box + conduit stub
    mb_trim.add_box(WALL_U0 - 0.075, 9.95, 1.05, WALL_U0, 10.25, 1.35, gal)
    mb_trim.add_horiz_cyl((WALL_U0 - 0.030, 10.10, 0.45), (WALL_U0 - 0.030, 10.10, 1.05), 0.016, 10, gal)
    mb_trim.add_horiz_cyl((WALL_U0, 13.40, 0.62), (WALL_U0 - 0.075, 13.40, 0.62), 0.014, 10, M["Ext_Soffit_Alum"])
    mb_trim.add_horiz_cyl((WALL_U0 - 0.075, 13.40, 0.62), (WALL_U0 - 0.075, 13.40, 0.72), 0.026, 12, bron)

    # Corner brick architectural piers (proud by 0.025m on corners from Z=1.10..3.84 to ground facade massing)
    for cu0, cu1, cv0, cv1 in [
        (WALL_U0 - 0.025, WALL_U0, WALL_V0, WALL_V0 + 0.65),
        (WALL_U0 - 0.025, WALL_U0, WALL_V1 - 0.65, WALL_V1),
        (WALL_U1, WALL_U1 + 0.025, WALL_V0, WALL_V0 + 0.65),
        (WALL_U1, WALL_U1 + 0.025, WALL_V1 - 0.65, WALL_V1),
    ]:
        mb_trim.add_box(cu0, cv0, 0.42, cu1, cv1, 3.84, M["Ext_Purdue_Brick"])

    # ==========================================================================
    # B. EAST 1-STORY ENTRY PAVILION (u=18.00..20.80, v=6.80..13.22)
    # ==========================================================================
    # Signs are measured first so plates are sized from the true glyph extents
    sx_face = PAV_U1 + 0.05                       # front face of east sign plate
    sg_u = sx_face + 0.019
    add_3d_sign_text("UTILITY PLANT OFFICE FACILITY", sg_u, 10.01, 3.385, 0.20, "east", M["Ext_Sign_Gold"], coll, root, "UPOF_Sign_East_Main")
    add_3d_sign_text("419 S. GRANT ST. - UPOF", sg_u, 10.01, 3.165, 0.105, "east", M["Ext_Soffit_Alum"], coll, root, "UPOF_Sign_East_Sub")
    wE = max(TEXT_BBOX["UPOF_Sign_East_Main"][0], TEXT_BBOX["UPOF_Sign_East_Sub"][0]) + 0.50
    nsg_u = PAV_V1 + 0.04 + 0.019
    add_3d_sign_text("ACCESSIBLE ENTRANCE", 19.50, nsg_u, 3.36, 0.14, "north", M["Ext_Sign_Gold"], coll, root, "UPOF_Sign_North")
    wN = TEXT_BBOX["UPOF_Sign_North"][0] + 0.44

    pav_e_door = (9.10, 10.92, Z_F1, 2.55)
    pav_e_w1 = (7.45, 8.85, 0.70, 2.95)
    pav_e_w2 = (11.17, 12.57, 0.70, 2.95)
    pav_e_holes = [pav_e_door, pav_e_w1, pav_e_w2]
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "u", PAV_U1, -1,
                          PAV_V0 + EXT_T, PAV_V1 - EXT_T, 0.0, lambda u: 3.82, pav_e_holes, M, is_pavilion=True)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_door, M, double=True, full_lite=True, canopy=False)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_w1, M, mullions=0, transom_z=2.45)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_w2, M, mullions=0, transom_z=2.45)
    # Dark-bronze sign plate: sized from measured glyph bbox, sits above sidelight headers (z>=3.05) and below the soffit
    mb_trim.add_box(PAV_U1, 10.01 - wE * 0.5, 3.05, sx_face, 10.01 + wE * 0.5, 3.55, M["Ext_Dark_Bronze"])

    # North wall of pavilion (v=13.22, inward=-1): accessible side entry door onto the NE terrace/ramp
    pav_n_door = (18.90, 20.10, Z_F1, 2.55)
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", PAV_V1, -1,
                          PAV_U0, PAV_U1, 0.0, lambda u: 3.82, [pav_n_door], M, is_pavilion=True)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "v", PAV_V1, -1, *pav_n_door, M, double=False, full_lite=True,
                 canopy=True, tie_z=2.98)
    # North sign plaque above canopy (tie rods anchor below the plate, not through it)
    mb_trim.add_box(19.50 - wN * 0.5, PAV_V1, 3.15, 19.50 + wN * 0.5, PAV_V1 + 0.04, 3.57, M["Ext_Dark_Bronze"])

    # South wall of pavilion (v=6.80, inward=+1): wide glazed storefront window
    pav_s_win = (18.60, 20.38, 0.90, 2.75)
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", PAV_V0, +1,
                          PAV_U0, PAV_U1, 0.0, lambda u: 3.82, [pav_s_win], M, is_pavilion=True)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", PAV_V0, +1, *pav_s_win, M, mullions=1, transom_z=2.25)

    # Interior drywall lining on west face of East Vestibule (covers exterior cladding of main wall inside vestibule)
    for ra0, ra1, rz0, rz1 in split_rectangles_2d(PAV_IV0, PAV_IV1, Z_F1, Z_C1, [e_pav_open]):
        mb_int_liner.add_box(WALL_U1 + 0.004, ra0, rz0, WALL_U1 + 0.064, ra1, rz1, M["Int_Drywall"], 0.5)

    # ==========================================================================
    # C. NORTHEAST ACCESSIBLE CONCRETE TERRACE & ADA RAMP (INSIDE bounds_world_m)
    # ==========================================================================
    T_TOP, RAMP_END_Z = 0.19, 0.02
    mb_ext.add_box(18.06, 13.28, 0.00, 20.96, 16.20, T_TOP, M["Ext_Concrete_Walk"])
    mb_ext.add_quad_prism(
        [(18.40, 16.20, 0.00), (20.20, 16.20, 0.00), (20.20, 19.80, 0.00), (18.40, 19.80, 0.00)],
        [(18.40, 16.20, T_TOP), (20.20, 16.20, T_TOP), (20.20, 19.80, RAMP_END_Z), (18.40, 19.80, RAMP_END_Z)],
        M["Ext_Concrete_Walk"],
    )
    # Lower arrival pad: top flush with the ramp foot (z=0.02)
    mb_ext.add_box(18.40, 19.80, 0.00, 20.80, 22.60, RAMP_END_Z, M["Ext_Concrete_Walk"])
    # 4-inch ADA ramp edge curbs (sloped prisms, 12 mm embedded in ramp surface)
    for cu0, cu1 in ((18.40, 18.50), (20.10, 20.20)):
        mb_trim.add_quad_prism(
            [(cu0, 16.20, T_TOP - 0.012), (cu1, 16.20, T_TOP - 0.012), (cu1, 19.80, RAMP_END_Z - 0.012), (cu0, 19.80, RAMP_END_Z - 0.012)],
            [(cu0, 16.20, T_TOP + 0.10), (cu1, 16.20, T_TOP + 0.10), (cu1, 19.80, RAMP_END_Z + 0.10), (cu0, 19.80, RAMP_END_Z + 0.10)],
            M["Ext_Concrete_Walk"],
        )

    def rail_pt(mb, p0, p1, z_a, z_b, top=0.92, mid=0.46):
        mb.add_horiz_cyl((p0[0], p0[1], z_a + top), (p1[0], p1[1], z_b + top), 0.022, 12, M["Int_Stainless"])
        mb.add_horiz_cyl((p0[0], p0[1], z_a + mid), (p1[0], p1[1], z_b + mid), 0.015, 10, M["Int_Stainless"])

    def rail_post(mb, pu, pv, z, top=0.92):
        mb.add_cylinder(pu, pv, z, z + top, 0.020, 0.020, 10, M["Int_Stainless"])

    # Ramp handrails: posts every <=1.2 m, 12" level extensions at both ends, rails terminate on posts (closed returns)
    for ru in (18.62, 19.98):
        chain = [(15.90, T_TOP), (16.15, T_TOP), (16.20, T_TOP), (17.40, 0.19 - 0.17 * 1.2 / 3.6),
                 (18.60, 0.19 - 0.17 * 2.4 / 3.6), (19.80, RAMP_END_Z), (20.10, RAMP_END_Z)]
        for (va, za), (vb, zb) in zip(chain[:-1], chain[1:]):
            rail_pt(mb_trim, (ru, va), (ru, vb), za, zb)
        for vv, zz in chain:
            if vv != 16.20:
                rail_post(mb_trim, ru, vv, zz)
        # rounded return caps on rail ends (rail turns down into the end posts)
        for vv, zz in (chain[0], chain[-1]):
            mb_trim.add_cylinder(ru, vv, zz + 0.92 - 0.12, zz + 0.92, 0.024, 0.024, 10, M["Int_Stainless"])
    # Terrace guardrails: east edge and both flanks of the ramp entry
    for pa, pb in (((20.90, 13.45), (20.90, 16.15)), ((20.90, 16.15), (19.98, 16.15)), ((18.62, 16.15), (18.12, 16.15))):
        rail_pt(mb_trim, pa, pb, T_TOP, T_TOP)
        n = max(1, int(math.ceil(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / 1.15)))
        for k in range(n + 1):
            t = k / n
            pu_, pv_ = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t
            if not (abs(pu_ - 19.98) < 0.02 and abs(pv_ - 16.15) < 0.02):
                rail_post(mb_trim, pu_, pv_, T_TOP)
    # East entry threshold landing
    mb_ext.add_box(PAV_U1, 8.80, 0.00, 21.12, 11.22, 0.18, M["Ext_Concrete_Walk"])

    # ==========================================================================
    # D. MONOSLOPE STANDING-SEAM METAL ROOF + EAST PAVILION ROOF + RTUs
    # ==========================================================================
    zt_ = z_roof_top

    def sloped_slab(u0, v0, u1, v1, off_b, off_t, mat, mb=mb_roof):
        mb.add_quad_prism(
            [(u0, v0, zt_(u0) + off_b), (u1, v0, zt_(u1) + off_b), (u1, v1, zt_(u1) + off_b), (u0, v1, zt_(u0) + off_b)],
            [(u0, v0, zt_(u0) + off_t), (u1, v0, zt_(u1) + off_t), (u1, v1, zt_(u1) + off_t), (u0, v1, zt_(u0) + off_t)],
            mat)

    du0, du1 = ROOF_U0 + 0.04, ROOF_U1 - 0.04          # 0.07 .. 18.11
    dv0, dv1 = ROOF_V0 + 0.04, ROOF_V1 - 0.04          # 0.07 .. 23.97
    sloped_slab(du0, dv0, du1, dv1, -ROOF_THK, 0.0, M["Ext_Roof_StandingSeam"])
    # Continuous East-West standing-seam ribs every 0.60 m
    v_rib = dv0 + 0.30
    while v_rib < dv1 - 0.15:
        mb_roof.add_quad_prism(
            [(du0 + 0.08, v_rib - 0.018, zt_(du0 + 0.08)), (du1 - 0.08, v_rib - 0.018, zt_(du1 - 0.08)),
             (du1 - 0.08, v_rib + 0.018, zt_(du1 - 0.08)), (du0 + 0.08, v_rib + 0.018, zt_(du0 + 0.08))],
            [(du0 + 0.08, v_rib - 0.014, zt_(du0 + 0.08) + 0.048), (du1 - 0.08, v_rib - 0.014, zt_(du1 - 0.08) + 0.048),
             (du1 - 0.08, v_rib + 0.014, zt_(du1 - 0.08) + 0.048), (du0 + 0.08, v_rib + 0.014, zt_(du0 + 0.08) + 0.048)],
            M["Ext_Roof_StandingSeam"],
        )
        v_rib += 0.60

    # Perimeter dark-bronze fascia ring fully inside the manifest footprint (S, N, W, E)
    fb, ft_ = -ROOF_THK - 0.04, 0.08
    sloped_slab(ROOF_U0, ROOF_V0, ROOF_U1, dv0, fb, ft_, M["Ext_Dark_Bronze"])
    sloped_slab(ROOF_U0, dv1, ROOF_U1, ROOF_V1, fb, ft_, M["Ext_Dark_Bronze"])
    # 1.2 mm joints at the fascia corners (no coincident touching edge between the sloped strips)
    sloped_slab(ROOF_U0, dv0 + 0.0012, du0, dv1 - 0.0012, fb, ft_, M["Ext_Dark_Bronze"])
    sloped_slab(du1, dv0 + 0.0012, ROOF_U1, dv1 - 0.0012, fb, ft_, M["Ext_Dark_Bronze"])
    # West box gutter hanging off the fascia (>=10 mm clear of fascia faces) + 3 round downspouts
    zf = zt_(0.05) + fb
    mb_roof.add_box(0.04, dv0, zf - 0.14, 0.125, dv1, zf + 0.04, M["Ext_Dark_Bronze"])
    z_gut = zf - 0.14
    for dv, dirv in ((1.05, +1), (5.15, +1), (23.00, -1)):
        us = 0.085
        mb_roof.add_cylinder(us, dv, 0.32, z_gut + 0.02, 0.040, 0.040, 12, M["Ext_Dark_Bronze"], cap_bot=False)
        for zs in (1.2, 3.4, 5.6, 7.4):
            if zs < z_gut - 0.1:
                mb_roof.add_hollow_cylinder(us, dv, zs, zs + 0.035, 0.050, 0.039, 12, M["Int_Stainless"])
        # bottom 45-degree turnout elbow + horizontal outlet + splash block at grade
        mb_roof.add_horiz_cyl((us, dv, 0.32), (us, dv + dirv * 0.11, 0.21), 0.040, 12, M["Ext_Dark_Bronze"])
        mb_roof.add_horiz_cyl((us, dv + dirv * 0.11, 0.21), (us, dv + dirv * 0.42, 0.21), 0.040, 12, M["Ext_Dark_Bronze"])
        va, vb = sorted((dv + dirv * 0.05, dv + dirv * 0.62))
        mb_ext.add_box(0.035, va, 0.00, 0.135, vb, 0.06, M["Ext_Splash_Block"])

    # 2. East Entry Pavilion 1-Story Standing-Seam Roof (Z=4.08 west -> 3.86 east)
    pzw_t, pze_t = 4.08, 3.86
    pzw_b, pze_b = pzw_t - 0.24, pze_t - 0.24
    PR_E = PAV_ROOF_U1 - 0.04   # 21.08

    def pav_bot(u):
        return pzw_b + (pze_b - pzw_b) * (u - PAV_U0) / (PR_E - PAV_U0)

    mb_roof.add_quad_prism(
        [(PAV_U0, PAV_ROOF_V0, pzw_b), (PR_E, PAV_ROOF_V0, pze_b), (PR_E, PAV_ROOF_V1, pze_b), (PAV_U0, PAV_ROOF_V1, pzw_b)],
        [(PAV_U0, PAV_ROOF_V0, pzw_t), (PR_E, PAV_ROOF_V0, pze_t), (PR_E, PAV_ROOF_V1, pze_t), (PAV_U0, PAV_ROOF_V1, pzw_t)],
        M["Ext_Roof_StandingSeam"],
    )
    v_rib = PAV_ROOF_V0 + 0.35
    while v_rib < PAV_ROOF_V1 - 0.20:
        mb_roof.add_quad_prism(
            [(PAV_U0 + 0.07, v_rib - 0.016, pzw_t), (PAV_ROOF_U1 - 0.06, v_rib - 0.016, pze_t),
             (PAV_ROOF_U1 - 0.06, v_rib + 0.016, pze_t), (PAV_U0 + 0.07, v_rib + 0.016, pzw_t)],
            [(PAV_U0 + 0.07, v_rib - 0.012, pzw_t + 0.042), (PAV_ROOF_U1 - 0.06, v_rib - 0.012, pze_t + 0.042),
             (PAV_ROOF_U1 - 0.06, v_rib + 0.012, pze_t + 0.042), (PAV_U0 + 0.07, v_rib + 0.012, pzw_t + 0.042)],
            M["Ext_Roof_StandingSeam"],
        )
        v_rib += 0.60
    mb_roof.add_box(PAV_U0 + 0.01, PAV_ROOF_V0, pzw_t + 0.008, PAV_U0 + 0.06, PAV_ROOF_V1, pzw_t + 0.22, M["Ext_Dark_Bronze"])
    mb_roof.add_box(PR_E, PAV_ROOF_V0, pze_b - 0.04, PAV_ROOF_U1, PAV_ROOF_V1, pze_t + 0.06, M["Ext_Dark_Bronze"])
    # Closed aluminium soffit (follows the roof slope) over the entry; recessed downlights live in it
    SOF_U0, SOF_U1 = PAV_U1 + 0.055, PR_E - 0.005
    mb_roof.add_quad_prism(
        [(SOF_U0, PAV_V0, pav_bot(SOF_U0) - 0.02), (SOF_U1, PAV_V0, pav_bot(SOF_U1) - 0.02),
         (SOF_U1, PAV_V1, pav_bot(SOF_U1) - 0.02), (SOF_U0, PAV_V1, pav_bot(SOF_U0) - 0.02)],
        [(SOF_U0, PAV_V0, pav_bot(SOF_U0)), (SOF_U1, PAV_V0, pav_bot(SOF_U1)),
         (SOF_U1, PAV_V1, pav_bot(SOF_U1)), (SOF_U0, PAV_V1, pav_bot(SOF_U0))],
        M["Ext_Soffit_Alum"],
    )
    DL_U = 0.5 * (SOF_U0 + SOF_U1)
    z_dl = pav_bot(DL_U) - 0.02
    for lv in (8.40, 10.01, 11.60):
        mb_roof.add_hollow_cylinder(DL_U, lv, z_dl - 0.030, z_dl + 0.015, 0.075, 0.055, 16, M["Ext_Dark_Bronze"])
        mb_roof.add_cylinder(DL_U, lv, z_dl - 0.012, z_dl - 0.002, 0.055, 0.055, 16, M["Ext_Downlight_Lens"], cap_bot=True, cap_top=False)
        add_native_light(f"Light_Ext_Entry_{lv:.1f}", "AREA", DL_U, lv, z_dl - 0.06, 16.0, (1.0, 0.95, 0.86), 0.12, 0.12, coll, root)
    # Pavilion grounded downspout on south corner (connects up into the roof edge)
    mb_roof.add_box(PAV_U1 - 0.08, PAV_V0 - 0.09, 0.12, PAV_U1, PAV_V0 - 0.01, pze_b + 0.02, M["Ext_Dark_Bronze"])
    mb_ext.add_box(PAV_U1 - 0.14, PAV_V0 - 0.12, 0.00, PAV_U1 + 0.06, PAV_V0 - 0.01, 0.06, M["Ext_Splash_Block"])

    # 3. TWO COMMERCIAL RTUs: cabinet footprint == curb footprint, sloped base flashing, louvered east plenum
    for rtu_u, rtu_v in [(7.2, 7.6), (7.2, 16.4)]:
        ru0, ru1 = rtu_u - 1.35, rtu_u + 1.35
        rv0, rv1 = rtu_v - 0.95, rtu_v + 0.95
        z_base_w = z_roof_top(ru0) - 0.02
        z_base_e = z_roof_top(ru1) - 0.02
        z_curb_top = max(z_base_w, z_base_e) + 0.34
        mb_roof.add_quad_prism(
            [(ru0, rv0, z_base_w), (ru1, rv0, z_base_e), (ru1, rv1, z_base_e), (ru0, rv1, z_base_w)],
            [(ru0, rv0, z_curb_top), (ru1, rv0, z_curb_top), (ru1, rv1, z_curb_top), (ru0, rv1, z_curb_top)],
            M["Ext_Dark_Bronze"],
        )
        # sloped base flashing apron around the curb (embedded 10 mm in the deck so it never floats)
        fw = 0.07
        for (a0_, b0_, a1_, b1_) in ((ru0 - fw, rv0 - fw, ru1 + fw, rv0), (ru0 - fw, rv1, ru1 + fw, rv1 + fw),
                                     (ru0 - fw, rv0, ru0, rv1), (ru1, rv0, ru1 + fw, rv1)):
            mb_roof.add_quad_prism(
                [(a0_, b0_, zt_(a0_) - 0.01), (a1_, b0_, zt_(a1_) - 0.01), (a1_, b1_, zt_(a1_) - 0.01), (a0_, b1_, zt_(a0_) - 0.01)],
                [(a0_, b0_, zt_(a0_) + 0.030), (a1_, b0_, zt_(a1_) + 0.030), (a1_, b1_, zt_(a1_) + 0.030), (a0_, b1_, zt_(a0_) + 0.030)],
                M["Ext_RTU_Galv"],
            )
        z_cab_top = z_curb_top + 1.05
        # cabinet with recessed east louver pocket: body, skin pieces around the pocket, dark plenum plate, angled blades
        pk_v0, pk_v1, pk_z0, pk_z1 = rv0 + 0.20, rv1 - 0.20, z_curb_top + 0.16, z_curb_top + 0.90
        mb_roof.add_box(ru0, rv0, z_curb_top, ru1 - 0.05, rv1, z_cab_top, M["Ext_RTU_Galv"])
        for ra, rb, rz0, rz1 in split_rectangles_2d(rv0, rv1, z_curb_top, z_cab_top, [(pk_v0, pk_v1, pk_z0, pk_z1)]):
            mb_roof.add_box(ru1 - 0.05, ra, rz0, ru1, rb, rz1, M["Ext_RTU_Galv"])
        mb_roof.add_box(ru1 - 0.05, pk_v0, pk_z0, ru1 - 0.035, pk_v1, pk_z1, M["Int_Plastic_Dark"])
        zb_ = pk_z0 + 0.035
        while zb_ < pk_z1 - 0.03:
            mb_roof.add_rotated_box(ru1 - 0.020, 0.5 * (pk_v0 + pk_v1), zb_, 0.040, (pk_v1 - pk_v0) - 0.01, 0.010,
                                    0.0, M["Ext_Dark_Bronze"], pitch=0.62)
            zb_ += 0.062
        mb_roof.add_box(ru0 - 0.04, rv0 - 0.04, z_cab_top, ru1 + 0.04, rv1 + 0.04, z_cab_top + 0.05, M["Ext_RTU_Galv"])
        # Service access door & disconnect switch on south face
        mb_roof.add_box(ru0 + 0.18, rv0 - 0.025, z_curb_top + 0.10, ru0 + 0.95, rv0, z_cab_top - 0.10, M["Int_Steel_Painted"])
        mb_roof.add_box(ru1 - 0.45, rv0 - 0.08, z_curb_top + 0.35, ru1 - 0.20, rv0, z_curb_top + 0.72, M["Ext_Dark_Bronze"])
        for fu in (rtu_u - 0.58, rtu_u + 0.58):
            fz0 = z_cab_top + 0.05
            fz1 = fz0 + 0.24
            mb_roof.add_hollow_cylinder(fu, rtu_v, fz0, fz1, 0.40, 0.35, 24, M["Ext_Dark_Bronze"])
            mb_roof.add_cylinder(fu, rtu_v, fz0 + 0.02, fz0 + 0.15, 0.09, 0.08, 16, M["Int_Steel_Painted"])
            for bi in range(4):
                ang = bi * math.pi * 0.5 + 0.3
                bx = fu + 0.19 * math.cos(ang)
                by = rtu_v + 0.19 * math.sin(ang)
                mb_roof.add_rotated_box(bx, by, fz0 + 0.11, 0.24, 0.09, 0.016, ang, M["Ext_RTU_Galv"], pitch=0.32)
            for gr in (0.14, 0.24, 0.33):
                mb_roof.add_hollow_cylinder(fu, rtu_v, fz1 - 0.018, fz1 - 0.004, gr + 0.008, gr - 0.008, 20, M["Int_Stainless"])
            mb_roof.add_horiz_cyl((fu - 0.34, rtu_v, fz1 - 0.012), (fu + 0.34, rtu_v, fz1 - 0.012), 0.007, 8, M["Int_Stainless"])
            mb_roof.add_horiz_cyl((fu, rtu_v - 0.34, fz1 - 0.012), (fu, rtu_v + 0.34, fz1 - 0.012), 0.007, 8, M["Int_Stainless"])

    # Roof Access Hatch
    hu0, hu1, hv0, hv1 = 3.10, 4.10, 10.50, 11.50
    zh_w, zh_e = z_roof_top(hu0) - 0.02, z_roof_top(hu1) - 0.02
    zh_top = max(zh_w, zh_e) + 0.36
    mb_roof.add_quad_prism(
        [(hu0, hv0, zh_w), (hu1, hv0, zh_e), (hu1, hv1, zh_e), (hu0, hv1, zh_w)],
        [(hu0, hv0, zh_top), (hu1, hv0, zh_top), (hu1, hv1, zh_top), (hu0, hv1, zh_top)],
        M["Ext_RTU_Galv"],
    )
    mb_roof.add_box(hu0 - 0.05, hv0 - 0.05, zh_top, hu1 + 0.05, hv1 + 0.05, zh_top + 0.07, M["Ext_Dark_Bronze"])

    for vu, vv in [(2.6, 2.8), (5.8, 2.8), (3.8, 8.2)]:
        zv = z_roof_top(vu) - 0.02
        mb_roof.add_cylinder(vu, vv, zv, zv + 0.42, 0.16, 0.16, 16, M["Ext_RTU_Galv"])
        mb_roof.add_cylinder(vu, vv, zv + 0.42, zv + 0.56, 0.32, 0.12, 16, M["Ext_RTU_Galv"])
    for pu, pv in [(2.0, 4.4), (6.2, 4.4)]:
        zp = z_roof_top(pu) - 0.02
        mb_roof.add_cylinder(pu, pv, zp, zp + 0.55, 0.055, 0.055, 12, M["Ext_Dark_Bronze"])

    # Build exterior meshes
    objs = []
    for mb in (mb_ext, mb_int_liner, mb_trim, mb_glass, mb_int_trim, mb_roof):
        objs.append(mb.build(coll, root))

    add_native_light("Light_Ext_NorthCanopy", "AREA", 19.50, PAV_V1 + 0.45, 2.58, 28.0, (1.0, 0.95, 0.86), 0.35, 0.35, coll, root)
    return objs

# ==============================================================================
# 7. INTERIOR PARTITIONS, CASED DOORS, BASEBOARDS & STAIRWELL
# ==============================================================================
def add_partition_wall(mb_wall: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder,
                       axis: str, pos_center: float, a0: float, a1: float,
                       z0: float, z1: float, M: dict,
                       doors: list[tuple[float, float, float, str]] | None = None,
                       baseboard_sides: tuple[bool, bool] = (True, True),
                       tile_sides: tuple[bool, bool] = (False, False),
                       skip_neg: list[tuple[float, float]] | None = None,
                       skip_pos: list[tuple[float, float]] | None = None,
                       wain: list[tuple[int, str, float, float]] | None = None):
    """Full-height enclosed interior partition wall with cased doorways, paneled/vision doors,
    dual-side stainless lever handles, baseboards, and optional ceramic subway-tile wainscot."""
    half = PT * 0.5
    wlo, whi = pos_center - half, pos_center + half
    doors = doors or []
    holes = [(d0, d1, z0, dz1) for d0, d1, dz1, _ in doors]

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat, uvs=0.5):
        if axis == "v":  # runs along u, thickness in v
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat, uvs)
        else:            # runs along v, thickness in u
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat, uvs)

    # Solid drywall wall sections (zero overlap!)
    for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z0, z1, holes):
        box(mb_wall, wlo, whi, ra0, ra1, rz0, rz1, M["Int_Drywall"], 0.5)

    # Baseboards & optional subway tile wainscot along non-door & non-T-junction segments on each side (-1, +1)
    base_skips = [(d0 - 0.095, d1 + 0.095) for d0, d1, _, _ in doors]
    side_skips = [sorted(base_skips + list(skip_neg or [])), sorted(base_skips + list(skip_pos or []))]

    for side_idx, sgn in enumerate((-1, +1)):
        segs = []
        cur = a0 + 0.022
        for ds0, ds1 in side_skips[side_idx]:
            if ds0 > cur + 0.01:
                segs.append((cur, min(ds0, a1 - 0.022)))
            cur = max(cur, ds1)
        if a1 - 0.022 > cur + 0.01:
            segs.append((cur, a1 - 0.022))
        t0 = (wlo - 0.014) if sgn < 0 else whi
        t1 = wlo if sgn < 0 else (whi + 0.014)
        if tile_sides[side_idx]:
            for sa0, sa1 in segs:
                box(mb_trim, t0, t1, sa0, sa1, z0 + 0.008, z0 + 0.12, M["Int_Tile_RestroomFloor"], 1.0)
                box(mb_trim, t0, t1, sa0, sa1, z0 + 0.12, z0 + 1.38, M["Int_Tile_Subway"], 1.0)
                box(mb_trim, t0, t1, sa0, sa1, z0 + 1.38, z0 + 1.42, M["Int_Trim_White"], 0.5)
        elif baseboard_sides[side_idx]:
            for sa0, sa1 in segs:
                box(mb_trim, t0, t1, sa0, sa1, z0 + 0.008, z0 + 0.11, M["Int_Baseboard"], 0.5)
        # Painted teal corridor wainscot (z0+0.11..1.05) with white chair-rail cap (1.05..1.08) on selected sides
        for w_side, w_mat, w_lo, w_hi in (wain or []):
            if w_side != side_idx:
                continue
            c0 = (wlo - 0.022) if sgn < 0 else whi
            c1 = wlo if sgn < 0 else (whi + 0.022)
            for sa0, sa1 in segs:
                la, lb = max(sa0, w_lo), min(sa1, w_hi)
                if lb - la < 0.05:
                    continue
                box(mb_trim, t0, t1, la, lb, z0 + 0.11, z0 + 1.05, M[w_mat], 1.0)
                box(mb_trim, c0, c1, la, lb, z0 + 1.05, z0 + 1.08, M["Int_Trim_White"], 0.5)

    # Cased doorways + doors + dual-side stainless levers
    for d0, d1, dz1, dtype in doors:
        jt = 0.036
        # Door jambs (3 non-overlapping bars inside opening)
        box(mb_trim, wlo, whi, d0, d1, dz1 - jt, dz1, M["Int_Wood_Maple"])
        box(mb_trim, wlo, whi, d0, d0 + jt, z0, dz1 - jt, M["Int_Wood_Maple"])
        box(mb_trim, wlo, whi, d1 - jt, d1, z0, dz1 - jt, M["Int_Wood_Maple"])
        # Casings on BOTH sides (proud 0.016m)
        cw = 0.075
        for sgn in (-1, +1):
            c0 = (wlo - 0.016) if sgn < 0 else whi
            c1 = wlo if sgn < 0 else (whi + 0.016)
            box(mb_trim, c0, c1, d0 - cw, d1 + cw, dz1, dz1 + cw, M["Int_Wood_Maple"])
            box(mb_trim, c0, c1, d0 - cw, d0, z0, dz1, M["Int_Wood_Maple"])
            box(mb_trim, c0, c1, d1, d1 + cw, z0, dz1, M["Int_Wood_Maple"])

        if dtype == "open":
            continue
        # Solid oak/steel door leaf (closed or slightly ajar? Keep cleanly closed inside jambs -> zero collision!)
        dl0, dl1 = d0 + jt + 0.006, d1 - jt - 0.006
        dz_lo, dz_hi = z0 + 0.012, dz1 - jt - 0.006
        leaf_lo, leaf_hi = pos_center - 0.022, pos_center + 0.022
        dmat = M["Int_Steel_Painted"] if dtype == "steel" else M["Int_Door_Oak"]
        if dtype in ("vision", "steel"):
            # Door with vertical vision lite window
            va0, va1 = dl1 - 0.34, dl1 - 0.12
            vz0, vz1 = dz_lo + 1.05, dz_hi - 0.18
            box(mb_trim, leaf_lo, leaf_hi, dl0, dl1, dz_lo, vz0, dmat)
            box(mb_trim, leaf_lo, leaf_hi, dl0, dl1, vz1, dz_hi, dmat)
            box(mb_trim, leaf_lo, leaf_hi, dl0, va0, vz0, vz1, dmat)
            box(mb_trim, leaf_lo, leaf_hi, va1, dl1, vz0, vz1, dmat)
            box(mb_glass, pos_center - 0.008, pos_center + 0.008, va0 + 0.002, va1 - 0.002, vz0 + 0.002, vz1 - 0.002, M["Glazing_Clear"])
        else:
            box(mb_trim, leaf_lo, leaf_hi, dl0, dl1, dz_lo, dz_hi, dmat)
            # Subtle recessed trim molding accents
            for sgn in (-1, +1):
                m0 = (leaf_lo - 0.008) if sgn < 0 else leaf_hi
                m1 = leaf_lo if sgn < 0 else (leaf_hi + 0.008)
                box(mb_trim, m0, m1, dl0 + 0.12, dl1 - 0.12, dz_lo + 0.20, dz_lo + 0.90, M["Int_Wood_Maple"])
                box(mb_trim, m0, m1, dl0 + 0.12, dl1 - 0.12, dz_lo + 1.05, dz_hi - 0.20, M["Int_Wood_Maple"])
        # Dual-side stainless lever handles + rosettes
        ha = dl1 - 0.085
        hz = dz_lo + 0.96
        for sgn in (-1, +1):
            r0 = (leaf_lo - 0.012) if sgn < 0 else leaf_hi
            r1 = leaf_lo if sgn < 0 else (leaf_hi + 0.012)
            box(mb_trim, r0, r1, ha - 0.032, ha + 0.032, hz - 0.032, hz + 0.032, M["Int_Stainless"])
            l0 = (leaf_lo - 0.055) if sgn < 0 else (leaf_hi + 0.012)
            l1 = (leaf_lo - 0.012) if sgn < 0 else (leaf_hi + 0.055)
            box(mb_trim, l0, l1, ha - 0.115, ha + 0.015, hz - 0.012, hz + 0.012, M["Int_Stainless"])


def add_perimeter_baseboard(mb_trim: MeshBuilder, axis: str, pos_in: float, inward_sign: int,
                            a0: float, a1: float, z0: float, M: dict,
                            skip_spans: list[tuple[float, float]] | None = None,
                            is_tile: bool = False):
    """Add continuous baseboard or ceramic tile wainscot along interior face of exterior walls."""
    skip_spans = sorted(skip_spans or [])
    segs = []
    cur = a0 + 0.022
    for s0, s1 in skip_spans:
        if s0 > cur + 0.01:
            segs.append((cur, min(s0, a1 - 0.022)))
        cur = max(cur, s1)
    if a1 - 0.022 > cur + 0.01:
        segs.append((cur, a1 - 0.022))
    t0 = min(pos_in, pos_in + inward_sign * 0.014)
    t1 = max(pos_in, pos_in + inward_sign * 0.014)
    for sa0, sa1 in segs:
        if axis == "v":
            if is_tile:
                mb_trim.add_box(sa0, t0, z0 + 0.008, sa1, t1, z0 + 0.12, M["Int_Tile_RestroomFloor"], 1.0)
                mb_trim.add_box(sa0, t0, z0 + 0.12, sa1, t1, z0 + 0.85, M["Int_Tile_Subway"], 1.0)
            else:
                mb_trim.add_box(sa0, t0, z0 + 0.008, sa1, t1, z0 + 0.11, M["Int_Baseboard"], 0.5)
        else:
            if is_tile:
                mb_trim.add_box(t0, sa0, z0 + 0.008, t1, sa1, z0 + 0.12, M["Int_Tile_RestroomFloor"], 1.0)
                mb_trim.add_box(t0, sa0, z0 + 0.12, t1, sa1, z0 + 0.85, M["Int_Tile_Subway"], 1.0)
            else:
                mb_trim.add_box(t0, sa0, z0 + 0.008, t1, sa1, z0 + 0.11, M["Int_Baseboard"], 0.5)


def build_stairwell(mb_stair: MeshBuilder, M: dict):
    """Enclosed 2-story switchback steel-and-concrete stairwell (u=12.96..17.72, v=13.36..17.64).
    Flight 1 (south run v=13.42..15.35): ascends East from u=13.45 (Z=0.20) to u=16.45 (Z=2.125).
    Mid-landing (east u=16.45..17.68, v=13.40..17.60): Z=2.125.
    Flight 2 (north run v=15.65..17.58): ascends West from u=16.45 (Z=2.125) to u=13.45 (Z=4.05).
    Upper landing (west u=12.96..13.45, v=15.55..17.60): connects flush to F2 Z=4.05!"""
    n_steps = 11
    u_start, u_end = 13.45, 16.45
    tread_d = (u_end - u_start) / n_steps  # 0.273m
    z_mid = 0.5 * (Z_F1 + Z_F2)            # 2.125m
    rise = (z_mid - Z_F1) / n_steps        # 0.175m

    # Flight 1 (South run, ascending +u)
    fv0, fv1 = 13.42, 15.32
    for i in range(n_steps):
        su0 = u_start + i * tread_d
        su1 = su0 + tread_d
        sz_top = Z_F1 + (i + 1) * rise
        sz_bot = max(Z_F1, sz_top - 0.24)
        mb_stair.add_box(su0, fv0, sz_bot, su1, fv1, sz_top, M["Int_Stair_Concrete"])
        # Non-slip dark safety nosing strip
        mb_stair.add_box(su0, fv0 + 0.02, sz_top, su0 + 0.045, fv1 - 0.02, sz_top + 0.012, M["Ext_Dark_Bronze"])
    # Flight 1 painted steel side stringers
    for sv0, sv1 in [(fv0 - 0.04, fv0), (fv1, fv1 + 0.04)]:
        mb_stair.add_quad_prism(
            [(u_start, sv0, Z_F1), (u_end, sv0, z_mid - 0.26), (u_end, sv1, z_mid - 0.26), (u_start, sv1, Z_F1)],
            [(u_start, sv0, Z_F1 + 0.26), (u_end, sv0, z_mid + 0.04), (u_end, sv1, z_mid + 0.04), (u_start, sv1, Z_F1 + 0.26)],
            M["Int_Steel_Painted"],
        )

    # Mid-landing at Z=2.125 (u=16.45..17.68, v=13.40..17.60)
    mb_stair.add_box(u_end, 13.40, z_mid - 0.20, 17.68, 17.60, z_mid, M["Int_Stair_Concrete"])

    # Flight 2 (North run, ascending -u from u_end -> u_start)
    fv2_0, fv2_1 = 15.68, 17.58
    for i in range(n_steps):
        su1 = u_end - i * tread_d
        su0 = su1 - tread_d
        sz_top = z_mid + (i + 1) * rise
        sz_bot = sz_top - 0.24
        mb_stair.add_box(su0, fv2_0, sz_bot, su1, fv2_1, sz_top, M["Int_Stair_Concrete"])
        mb_stair.add_box(su1 - 0.045, fv2_0 + 0.02, sz_top, su1, fv2_1 - 0.02, sz_top + 0.012, M["Ext_Dark_Bronze"])
    # Flight 2 steel stringers
    for sv0, sv1 in [(fv2_0 - 0.04, fv2_0), (fv2_1, fv2_1 + 0.04)]:
        mb_stair.add_quad_prism(
            [(u_start, sv0, Z_F2 - 0.24), (u_end, sv0, z_mid - 0.20), (u_end, sv1, z_mid - 0.20), (u_start, sv1, Z_F2 - 0.24)],
            [(u_start, sv0, Z_F2 + 0.04), (u_end, sv0, z_mid + 0.10), (u_end, sv1, z_mid + 0.10), (u_start, sv1, Z_F2 + 0.04)],
            M["Int_Steel_Painted"],
        )

    # Upper F2 stairwell landing strip connecting Flight 2 cleanly to F2 corridor door (u=12.96..13.45, v=13.40..17.60)
    mb_stair.add_box(12.96, 13.40, Z_F2 - 0.20, u_start, 17.60, Z_F2, M["Int_Stair_Concrete"])

    # Continuous Steel Handrails & Vertical Picket Guardrails (1.07m guard height!)
    # Flight 1 inner guardrail along v = fv1 + 0.02
    for i in range(0, n_steps + 1):
        pu = u_start + i * tread_d
        pz = Z_F1 + i * rise
        mb_stair.add_cylinder(pu, fv1 + 0.02, pz, pz + 1.05, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    mb_stair.add_horiz_cyl((u_start, fv1 + 0.02, Z_F1 + 1.05), (u_end, fv1 + 0.02, z_mid + 1.05), 0.022, 10, M["Int_Stainless"])
    # Flight 1 south wall handrail
    mb_stair.add_horiz_cyl((u_start, fv0 + 0.05, Z_F1 + 0.92), (u_end, fv0 + 0.05, z_mid + 0.92), 0.020, 10, M["Int_Stainless"])

    # Flight 2 inner guardrail along v = fv2_0 - 0.02
    for i in range(0, n_steps + 1):
        pu = u_end - i * tread_d
        pz = z_mid + i * rise
        mb_stair.add_cylinder(pu, fv2_0 - 0.02, pz, pz + 1.05, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    mb_stair.add_horiz_cyl((u_end, fv2_0 - 0.02, z_mid + 1.05), (u_start, fv2_0 - 0.02, Z_F2 + 1.05), 0.022, 10, M["Int_Stainless"])
    # Flight 2 north wall handrail
    mb_stair.add_horiz_cyl((u_end, fv2_1 - 0.05, z_mid + 0.92), (u_start, fv2_1 - 0.05, Z_F2 + 0.92), 0.020, 10, M["Int_Stainless"])

    # Upper F2 safety guardrail along open edge of upper landing above Flight 1 (u=13.45, v=13.45..15.65)
    for k in range(12):
        pv = 13.48 + k * 0.19
        mb_stair.add_cylinder(u_start - 0.04, pv, Z_F2, Z_F2 + 1.07, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    mb_stair.add_horiz_cyl((u_start - 0.04, 13.46, Z_F2 + 1.07), (u_start - 0.04, 15.66, Z_F2 + 1.07), 0.022, 10, M["Int_Stainless"])

    # Newel posts (square steel) at flight-1 start and the open mid-landing corner, with a cross-rail
    mb_stair.add_box(u_end + 0.03, 15.305, z_mid, u_end + 0.10, 15.375, z_mid + 1.12, M["Int_Steel_Painted"])
    mb_stair.add_box(u_end + 0.03, 15.625, z_mid, u_end + 0.10, 15.695, z_mid + 1.12, M["Int_Steel_Painted"])
    mb_stair.add_horiz_cyl((u_end + 0.065, 15.375, z_mid + 1.05), (u_end + 0.065, 15.625, z_mid + 1.05), 0.022, 10, M["Int_Stainless"])
    mb_stair.add_horiz_cyl((u_end + 0.065, 15.375, z_mid + 0.55), (u_end + 0.065, 15.625, z_mid + 0.55), 0.012, 8, M["Int_Stainless"])
    # Wall handrail landing returns along the mid-landing walls with wall brackets
    mb_stair.add_horiz_cyl((u_end, fv0 + 0.05, z_mid + 0.92), (17.66, fv0 + 0.05, z_mid + 0.92), 0.020, 10, M["Int_Stainless"])
    mb_stair.add_horiz_cyl((17.66, fv0 + 0.05, z_mid + 0.92), (17.66, fv2_1 - 0.05, z_mid + 0.92), 0.020, 10, M["Int_Stainless"])
    mb_stair.add_horiz_cyl((17.66, fv2_1 - 0.05, z_mid + 0.92), (u_end, fv2_1 - 0.05, z_mid + 0.92), 0.020, 10, M["Int_Stainless"])
    for bu_, bv_ in [(17.0, fv0 + 0.05), (17.66, 14.4), (17.66, 16.6), (17.0, fv2_1 - 0.05)]:
        mb_stair.add_box(bu_ - 0.015, bv_ - 0.015, z_mid + 0.84, bu_ + 0.015, bv_ + 0.015, z_mid + 0.90, M["Int_Chrome"])


# ==============================================================================
# 8. MUSEUM-GRADE SCULPTED FURNISHINGS & FIXTURES LIBRARY (ZERO BOX PLACEHOLDERS!)
# ==============================================================================
def add_ergonomic_chair(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict,
                        seat_mat=None):
    """5-star caster task chair: gas lift, seat pan + stepped upholstered cushion with waterfall edge,
    framed mesh back (uprights, top/bottom bars, mesh panel, lumbar pad) and T-arms. Front = local +x."""
    seat_mat = seat_mat or M["Int_Leather_Black"]
    dk = M["Int_Plastic_Dark"]
    # Central 5-star hub + non-overlapping spokes starting outside hub radius!
    mb.add_cylinder(cu, cv, z0 + 0.068, z0 + 0.112, 0.042, 0.042, 12, dk)
    for i in range(5):
        ang = yaw + i * (2.0 * math.pi / 5.0)
        sx = cu + 0.044 * math.cos(ang)
        sy = cv + 0.044 * math.sin(ang)
        ex = cu + 0.255 * math.cos(ang)
        ey = cv + 0.255 * math.sin(ang)
        mb.add_horiz_cyl((sx, sy, z0 + 0.088), (ex, ey, z0 + 0.062), 0.013, 8, dk)
        cx = cu + 0.270 * math.cos(ang)
        cy = cv + 0.270 * math.sin(ang)
        mb.add_cylinder(cx, cy, z0 + 0.004, z0 + 0.052, 0.022, 0.022, 10, dk)
    # Pneumatic cylinder + tilt hub
    mb.add_cylinder(cu, cv, z0 + 0.112, z0 + 0.415, 0.024, 0.020, 12, M["Int_Chrome"])
    mb.add_box(cu - 0.07, cv - 0.07, z0 + 0.415, cu + 0.07, cv + 0.07, z0 + 0.452, dk)
    loc = _loc(cu, cv, z0, yaw)
    # Seat pan, foam skirt and stepped upholstered cushion with rolled front edge
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.466, 0.44, 0.42, 0.028, dk)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.502, 0.46, 0.44, 0.044, dk)
    _rbox(mb, loc, yaw, 0.005, 0.0, 0.546, 0.42, 0.40, 0.044, seat_mat)
    mb.add_horiz_cyl(loc(0.222, -0.19, 0.552), loc(0.222, 0.19, 0.552), 0.026, 8, seat_mat)
    # Lumbar spine bracket, then back frame: two uprights, top & bottom bars (offset 10 mm), mesh panel, lumbar pad
    _rbox(mb, loc, yaw, -0.262, 0.0, 0.545, 0.056, 0.12, 0.17, dk)
    for s_ in (-1, 1):
        _rbox(mb, loc, yaw, -0.262, s_ * 0.215, 0.83, 0.040, 0.030, 0.50, dk)
    _rbox(mb, loc, yaw, -0.262, 0.0, 0.605, 0.024, 0.43, 0.030, dk)
    _rbox(mb, loc, yaw, -0.262, 0.0, 1.055, 0.024, 0.43, 0.030, dk)
    _rbox(mb, loc, yaw, -0.262, 0.0, 0.83, 0.004, 0.40, 0.44, M["Int_Mesh_Chair"])
    _rbox(mb, loc, yaw, -0.238, 0.0, 0.80, 0.0415, 0.30, 0.15, seat_mat)
    # T-armrests cleanly clear of seat sides
    dx_b, dy_b = -math.cos(yaw), -math.sin(yaw)
    rx, ry = -math.sin(yaw), math.cos(yaw)
    for side in (-1.0, 1.0):
        ax = cu + rx * 0.260 * side
        ay = cv + ry * 0.260 * side
        mb.add_horiz_cyl((cu + rx * 0.10 * side, cv + ry * 0.10 * side, z0 + 0.435), (ax, ay, z0 + 0.435), 0.012, 8, dk)
        mb.add_cylinder(ax, ay, z0 + 0.448, z0 + 0.660, 0.013, 0.013, 8, dk)
        mb.add_rotated_box(ax + dx_b * (-0.02), ay + dy_b * (-0.02), z0 + 0.676, 0.26, 0.056, 0.026, yaw, dk)


def add_lounge_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                     fab_mat=None, cush_mat=None, pillow_mat=None):
    """Mid-century lounge armchair: tapered wood legs, upholstered base, loose seat cushion, rolled arms,
    tilted back with back cushion and a throw pillow. Front = local +x."""
    fab_mat = fab_mat or M["Int_Fabric_Blue"]
    cush_mat = cush_mat or M["Int_Fabric_Oat"]
    wood = M["Int_Wood_Ash"]
    loc = _loc(cu, cv, z0, yaw)
    for lx in (-0.30, 0.30):
        for ly in (-0.31, 0.31):
            mb.add_cylinder(*loc(lx, ly, 0)[:2], z0, z0 + 0.20, 0.014, 0.024, 8, wood)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.26, 0.74, 0.80, 0.12, fab_mat)                       # base frame z .20..0.32
    _rbox(mb, loc, yaw, 0.04, 0.0, 0.372, 0.58, 0.52, 0.10, cush_mat)                    # loose seat cushion
    for s in (-1, 1):                                                                    # arms + rolled tops
        _rbox(mb, loc, yaw, -0.02, s * 0.33, 0.43, 0.62, 0.12, 0.22, fab_mat)
        mb.add_horiz_cyl(loc(-0.34, s * 0.33, 0.55), loc(0.30, s * 0.33, 0.55), 0.068, 10, fab_mat)
    _rbox(mb, loc, yaw, -0.31, 0.0, 0.64, 0.13, 0.80, 0.64, fab_mat, pitch=-0.20)         # tilted back
    _rbox(mb, loc, yaw, -0.21, 0.0, 0.62, 0.10, 0.50, 0.36, cush_mat, pitch=-0.20)        # back cushion
    if pillow_mat is not None:
        _rbox(mb, loc, yaw, -0.12, 0.17, 0.56, 0.11, 0.30, 0.30, pillow_mat, pitch=-0.35)


def add_cafe_chair(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict,
                   shell_mat=None, pad_mat=None):
    """Modern institutional 4-leg tubular-steel cafe/breakroom chair (no casters, no arms). Front = local +x."""
    shell_mat = shell_mat or M["Int_Wood_Ash"]
    pad_mat = pad_mat or M["Int_Fabric_Teal"]
    chr_m, dk = M["Int_Chrome"], M["Int_Plastic_Dark"]
    loc = _loc(cu, cv, z0, yaw)
    # 4 splayed tubular steel legs from rubber floor glides up to under-seat apron (z=0.43)
    leg_specs = [
        ((-0.20, -0.20, 0.016), (-0.16, -0.16, 0.43)),
        ((-0.20,  0.20, 0.016), (-0.16,  0.16, 0.43)),
        (( 0.20, -0.20, 0.016), ( 0.16, -0.16, 0.43)),
        (( 0.20,  0.20, 0.016), ( 0.16,  0.16, 0.43)),
    ]
    for p_bot, p_top in leg_specs:
        bx, by = loc(p_bot[0], p_bot[1], 0.0)[:2]
        mb.add_cylinder(bx, by, z0, z0 + 0.018, 0.015, 0.013, 10, dk)
        mb.add_horiz_cyl(loc(*p_bot), loc(*p_top), 0.012, 10, chr_m)
    # Under-seat tubular steel cross-frame apron (cleanly staggered Z to avoid coplanar cylinder caps)
    mb.add_horiz_cyl(loc(-0.155, -0.16, 0.422), loc(0.155, -0.16, 0.422), 0.010, 8, chr_m)
    mb.add_horiz_cyl(loc(-0.155,  0.16, 0.422), loc(0.155,  0.16, 0.422), 0.010, 8, chr_m)
    mb.add_horiz_cyl(loc(-0.16, -0.155, 0.402), loc(-0.16, 0.155, 0.402), 0.010, 8, chr_m)
    mb.add_horiz_cyl(loc( 0.16, -0.155, 0.402), loc( 0.16, 0.155, 0.402), 0.010, 8, chr_m)
    # Molded curved wood seat shell + soft upholstered cafe seat cushion + front waterfall roll
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.448, 0.42, 0.44, 0.024, shell_mat)
    mb.add_horiz_cyl(loc(0.21, -0.205, 0.448), loc(0.21, 0.205, 0.448), 0.013, 10, shell_mat)
    _rbox(mb, loc, yaw, 0.005, 0.0, 0.472, 0.37, 0.38, 0.024, pad_mat)
    # Two curved tubular steel backrest uprights rising from rear frame to tilted molded wood backrest
    for s in (-1, 1):
        mb.add_horiz_cyl(loc(-0.16, s * 0.145, 0.436), loc(-0.215, s * 0.145, 0.62), 0.011, 8, chr_m)
        mb.add_horiz_cyl(loc(-0.215, s * 0.145, 0.62), loc(-0.240, s * 0.145, 0.78), 0.010, 8, chr_m)
    _rbox(mb, loc, yaw, -0.225, 0.0, 0.77, 0.022, 0.43, 0.21, shell_mat, pitch=-0.14)


def add_grab_bar(mb: MeshBuilder, M: dict, u0: float, v0: float, u1: float, v1: float,
                 z: float, wall_u_off: float, wall_v_off: float):
    """ADA stainless grab bar with 2 return standoffs and circular wall flanges flush against wall/partition.
    (wall_u_off, wall_v_off) points FROM the grab bar rail centerline TO the wall/partition surface."""
    st = M["Int_Stainless"]
    mb.add_horiz_cyl((u0, v0, z), (u1, v1, z), 0.018, 12, st)
    L = math.hypot(wall_u_off, wall_v_off)
    if L < 1e-4:
        return
    nu, nv = wall_u_off / L, wall_v_off / L
    # Two 90-degree return arms + round mounting flanges flush on wall face (18mm proud > 6mm SAT tol)
    for eu, ev in ((u0, v0), (u1, v1)):
        wu, wv = eu + wall_u_off, ev + wall_v_off
        mb.add_horiz_cyl((eu, ev, z), (wu - nu * 0.018, wv - nv * 0.018, z), 0.016, 10, st)
        mb.add_horiz_cyl((wu, wv, z), (wu - nu * 0.018, wv - nv * 0.018, z), 0.036, 14, st)


def add_workstation(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict,
                    screen_mat_l=None, screen_mat_r=None, wood_mat=None, chair_mat=None):
    """Detailed engineering/operations desk: tabletop, steel legs, 3-drawer pedestal,
    dual widescreen monitors with packed RGBA displays, keyboard, mouse, and ergonomic chair."""
    wood_mat = wood_mat or M["Int_Wood_Maple"]
    screen_mat_l = screen_mat_l or M["Tex_SCADA_Map"]
    screen_mat_r = screen_mat_r or M["Tex_SCADA_Trend"]
    # Local coords: +x = forward (monitor side), -x = user/chair side, y = left/right (-0.80..+0.80)
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    # Desktop (1.60m wide x 0.78m deep at Z=0.72..0.755)
    mb.add_rotated_box(*loc(0.0, 0.0, 0.738), 0.78, 1.60, 0.036, yaw, wood_mat)
    # Steel C-legs on left (-y) & right (+y)
    for ly in (-0.74, 0.74):
        mb.add_rotated_box(*loc(0.0, ly, 0.025), 0.66, 0.05, 0.05, yaw, M["Int_Steel_Painted"])
        mb.add_rotated_box(*loc(0.24, ly, 0.385), 0.05, 0.05, 0.67, yaw, M["Int_Steel_Painted"])
        mb.add_rotated_box(*loc(-0.24, ly, 0.385), 0.05, 0.05, 0.67, yaw, M["Int_Steel_Painted"])
    # Modesty panel at +x
    mb.add_rotated_box(*loc(0.32, 0.0, 0.50), 0.025, 1.40, 0.42, yaw, M["Int_Steel_Painted"])
    # Under-desk 3-drawer rolling pedestal on right (+y = 0.46)
    mb.add_rotated_box(*loc(-0.04, 0.46, 0.34), 0.54, 0.42, 0.64, yaw, M["Int_Steel_Painted"])
    for dz in (0.14, 0.35, 0.55):
        mb.add_rotated_box(*loc(-0.32, 0.46, dz), 0.015, 0.14, 0.018, yaw, M["Int_Stainless"])

    # Dual 27" Widescreen Monitors angled subtly toward user (stand stops cleanly at bottom of bezel; screen 10mm proud!)
    for ly, myaw, smat in [(-0.32, yaw + 0.14, screen_mat_l), (0.32, yaw - 0.14, screen_mat_r)]:
        mcx, mcy, _ = loc(0.22, ly, 0.756)
        mb.add_rotated_box(mcx, mcy, z0 + 0.766, 0.18, 0.22, 0.018, myaw, M["Int_Plastic_Dark"])
        mb.add_cylinder(mcx, mcy, z0 + 0.775, z0 + 0.870, 0.016, 0.016, 10, M["Int_Steel_Painted"])
        mb.add_rotated_box(mcx, mcy, z0 + 1.04, 0.028, 0.58, 0.34, myaw, M["Int_Plastic_Dark"])
        # Active textured screen panel offset cleanly 0.024m from center (= 10mm in front of bezel front face!)
        mca, msa = math.cos(myaw), math.sin(myaw)
        def mpt(ml_y, ml_z):
            return (mcx - 0.024 * mca - ml_y * msa, mcy - 0.024 * msa + ml_y * mca, z0 + 1.04 + ml_z)
        mb.add_uv_panel(mpt(0.27, -0.15), mpt(-0.27, -0.15), mpt(-0.27, 0.15), mpt(0.27, 0.15), smat)

    # Keyboard & Mouse
    mb.add_rotated_box(*loc(-0.16, -0.06, 0.766), 0.15, 0.44, 0.018, yaw, M["Int_Plastic_Dark"])
    mb.add_rotated_box(*loc(-0.16, 0.26, 0.764), 0.10, 0.065, 0.020, yaw, M["Int_Plastic_Dark"])
    # Ergonomic task chair tucked neatly at user side (-x = -0.62)
    chx, chy, _ = loc(-0.62, -0.04, 0.0)
    add_ergonomic_chair(mb, chx, chy, z0, yaw, M, seat_mat=chair_mat)


def add_hollow_bookcase(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict,
                        width: float = 1.10, depth: float = 0.36, height: float = 1.85,
                        wood_mat=None):
    """True hollow open-front bookcase stocked with varied manuals, binders, flat stacks and a few gaps."""
    wood_mat = wood_mat or M["Int_Wood_Walnut"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    t = 0.028
    # Back panel (-x), top, bottom, and left/right sides (strictly non-overlapping!)
    mb.add_rotated_box(*loc(-depth * 0.5 + t * 0.5, 0.0, height * 0.5), t, width, height, yaw, wood_mat)
    mb.add_rotated_box(*loc(t * 0.5, -width * 0.5 + t * 0.5, height * 0.5), depth - t, t, height, yaw, wood_mat)
    mb.add_rotated_box(*loc(t * 0.5, width * 0.5 - t * 0.5, height * 0.5), depth - t, t, height, yaw, wood_mat)
    shelf_zs = [0.06, 0.48, 0.90, 1.32, height - t * 0.5]
    book_names = ["Int_Book_Navy", "Int_Book_Gold", "Int_Book_Burgundy", "Int_Steel_Painted", "Int_Paper_White",
                  "Int_Book_Green", "Int_Book_Teal", "Int_Book_Grey", "Int_Book_Black", "Int_Book_Orange",
                  "Int_Book_Tan", "Int_Book_Red"]
    book_mats = [M[n] for n in book_names]
    seed = int(abs(cu * 131.0 + cv * 71.0)) % 997 + 7
    def rnd():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) % 2147483648
        return ((seed >> 8) % 1000) / 1000.0
    for si, sz in enumerate(shelf_zs):
        mb.add_rotated_box(*loc(t * 0.5, 0.0, sz), depth - t - 0.004, width - 2 * t - 0.004, t, yaw, wood_mat)
        if si >= 4:
            continue
        by = -width * 0.5 + t + 0.05 + rnd() * 0.05
        y_end = width * 0.5 - t - 0.06
        stack_side = 1 if rnd() > 0.5 else -1
        if si % 2 == 1:   # every other shelf leaves room for a flat stack + a gap
            y_end -= 0.22
        while by < y_end - 0.05:
            r = rnd()
            bw = 0.026 + r * 0.050
            bh = 0.19 + rnd() * 0.15
            bd = 0.16 + rnd() * 0.08
            bm = book_mats[int(rnd() * len(book_mats)) % len(book_mats)]
            if by + bw > y_end:
                break
            mb.add_rotated_box(*loc(0.02 - (0.24 - bd) * 0.3, by + bw * 0.5, sz + t * 0.5 + bh * 0.5 + 0.002), bd, bw - 0.004, bh, yaw, bm)
            by += bw + 0.003 + (0.06 if rnd() > 0.93 else 0.0)
        if si % 2 == 1:
            zb = sz + t * 0.5 + 0.002
            yc = width * 0.5 - t - 0.16 if stack_side > 0 else by + 0.12
            for k in range(3):
                bm = book_mats[int(rnd() * len(book_mats)) % len(book_mats)]
                hh = 0.030 + rnd() * 0.022
                mb.add_rotated_box(*loc(0.02 + (rnd() - 0.5) * 0.02, yc + (rnd() - 0.5) * 0.02, zb + hh * 0.5), 0.20 - k * 0.012, 0.15 - k * 0.010, hh, yaw + (rnd() - 0.5) * 0.25, bm)
                zb += hh + 0.002


def add_sculpted_toilet(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict):
    """Sculpted 2-piece porcelain toilet: tapered pedestal, elliptical bowl, seat/lid & beveled tank + chrome lever."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    # Foot pedestal & neck
    mb.add_cylinder(*loc(0.05, 0.0, 0.0)[:2], z0, z0 + 0.18, 0.15, 0.11, 18, M["Int_Porcelain"])
    # Sculpted tapered bowl (hollow rim!)
    mb.add_cylinder(*loc(0.08, 0.0, 0.0)[:2], z0 + 0.18, z0 + 0.39, 0.13, 0.20, 20, M["Int_Porcelain"])
    mb.add_hollow_cylinder(*loc(0.08, 0.0, 0.0)[:2], z0 + 0.39, z0 + 0.43, 0.20, 0.145, 20, M["Int_Porcelain"])
    # Raised seat ring (14mm clear of bowl rim outer/inner walls -> ZERO coplanar overlap!)
    mb.add_hollow_cylinder(*loc(0.08, 0.0, 0.0)[:2], z0 + 0.432, z0 + 0.458, 0.184, 0.130, 20, M["Int_Trim_White"])
    # Rear bridge & contoured tank (strictly clear of seat ring both in X and Z!)
    mb.add_rotated_box(*loc(-0.18, 0.0, 0.34), 0.14, 0.26, 0.16, yaw, M["Int_Porcelain"])
    mb.add_rotated_box(*loc(-0.23, 0.0, 0.65), 0.19, 0.42, 0.40, yaw, M["Int_Porcelain"])
    mb.add_rotated_box(*loc(-0.23, 0.0, 0.866), 0.21, 0.44, 0.032, yaw, M["Int_Porcelain"])
    # Chrome flush lever on side of tank
    mb.add_rotated_box(*loc(-0.12, -0.17, 0.77), 0.03, 0.08, 0.018, yaw, M["Int_Chrome"])


def add_restroom_vanity(mb: MeshBuilder, u0: float, u1: float, v_wall: float, face_sign: int,
                        z0: float, n_sinks: int, M: dict):
    """Granite countertop split cleanly around TRUE HOLLOW RECESSED PORCELAIN BASINS + gooseneck faucets + silvered mirror."""
    depth = 0.56
    vlo = v_wall if face_sign > 0 else (v_wall - depth)
    vhi = (v_wall + depth) if face_sign > 0 else v_wall
    z_top = z0 + 0.86
    z_cbot = z_top - 0.05
    # Recessed lower apron & ADA knee-clearance fascia
    mb.add_box(u0, vlo + (0.04 if face_sign > 0 else 0.0), z_cbot - 0.16,
               u1, vhi - (0.0 if face_sign > 0 else 0.04), z_cbot, M["Int_Wood_Maple"])
    # Build granite slab split around each oval/rect sink cutout (zero coplanar overlap!)
    sink_w, sink_d = 0.44, 0.34
    vc = 0.5 * (vlo + vhi)
    sv0, sv1 = vc - sink_d * 0.5, vc + sink_d * 0.5
    # Front & back granite strips along full length
    mb.add_box(u0, vlo, z_cbot, u1, sv0, z_top, M["Int_Counter_Granite"])
    mb.add_box(u0, sv1, z_cbot, u1, vhi, z_top, M["Int_Counter_Granite"])
    # Granite strips between sinks + recessed hollow porcelain basins!
    cur_u = u0
    for i in range(n_sinks):
        sc_u = u0 + (u1 - u0) * ((i + 0.5) / n_sinks)
        su0, su1 = sc_u - sink_w * 0.5, sc_u + sink_w * 0.5
        if su0 > cur_u + 0.005:
            mb.add_box(cur_u, sv0, z_cbot, su0, sv1, z_top, M["Int_Counter_Granite"])
        # Hollow recessed porcelain basin (4 side walls + bottom + chrome drain!)
        bt = 0.025
        bz0 = z_top - 0.16
        mb.add_box(su0, sv0, bz0, su1, sv1, bz0 + bt, M["Int_Porcelain"])
        mb.add_box(su0, sv0, bz0 + bt, su1, sv0 + bt, z_top, M["Int_Porcelain"])
        mb.add_box(su0, sv1 - bt, bz0 + bt, su1, sv1, z_top, M["Int_Porcelain"])
        mb.add_box(su0, sv0 + bt, bz0 + bt, su0 + bt, sv1 - bt, z_top, M["Int_Porcelain"])
        mb.add_box(su1 - bt, sv0 + bt, bz0 + bt, su1, sv1 - bt, z_top, M["Int_Porcelain"])
        mb.add_cylinder(sc_u, vc, bz0 + bt, bz0 + bt + 0.008, 0.028, 0.028, 12, M["Int_Chrome"])
        # Curved chrome gooseneck faucet behind sink
        fv_f = v_wall + face_sign * 0.075
        mb.add_cylinder(sc_u, fv_f, z_top, z_top + 0.15, 0.015, 0.013, 10, M["Int_Chrome"])
        mb.add_horiz_cyl((sc_u, fv_f, z_top + 0.145), (sc_u, fv_f + face_sign * 0.12, z_top + 0.175), 0.012, 10, M["Int_Chrome"])
        mb.add_cylinder(sc_u, fv_f + face_sign * 0.12, z_top + 0.12, z_top + 0.175, 0.011, 0.011, 10, M["Int_Chrome"])
        cur_u = su1
    if u1 > cur_u + 0.005:
        mb.add_box(cur_u, sv0, z_cbot, u1, sv1, z_top, M["Int_Counter_Granite"])

    # Backsplash & full-width Reflective Silvered Mirror with stainless frame above vanity!
    bs0 = v_wall if face_sign > 0 else (v_wall - 0.024)
    bs1 = (v_wall + 0.024) if face_sign > 0 else v_wall
    mb.add_box(u0, bs0, z_top, u1, bs1, z_top + 0.12, M["Int_Counter_Granite"])
    m0 = (v_wall + 0.018) if face_sign > 0 else (v_wall - 0.038)
    m1 = (v_wall + 0.038) if face_sign > 0 else (v_wall - 0.018)
    mz0, mz1 = z_top + 0.24, z_top + 1.18
    # Stainless mirror frame (4 non-overlapping bars)
    mb.add_box(u0 + 0.04, m0, mz0, u1 - 0.04, m1, mz0 + 0.03, M["Int_Stainless"])
    mb.add_box(u0 + 0.04, m0, mz1 - 0.03, u1 - 0.04, m1, mz1, M["Int_Stainless"])
    mb.add_box(u0 + 0.04, m0, mz0 + 0.03, u0 + 0.07, m1, mz1 - 0.03, M["Int_Stainless"])
    mb.add_box(u1 - 0.07, m0, mz0 + 0.03, u1 - 0.04, m1, mz1 - 0.03, M["Int_Stainless"])
    # Reflective silvered glass inside frame
    mb.add_box(u0 + 0.072, m0 + 0.004, mz0 + 0.032, u1 - 0.072, m1 - 0.004, mz1 - 0.032, M["Int_Mirror"])


def add_sculpted_planter(mb: MeshBuilder, cu: float, cv: float, z0: float, M: dict):
    """Architectural ceramic planter with soil bed & layered curved snake-plant blades (ZERO spheres!)."""
    mb.add_cylinder(cu, cv, z0, z0 + 0.42, 0.17, 0.22, 18, M["Ext_Limestone_Plinth"])
    mb.add_hollow_cylinder(cu, cv, z0 + 0.42, z0 + 0.46, 0.22, 0.19, 18, M["Ext_Limestone_Plinth"])
    mb.add_cylinder(cu, cv, z0 + 0.36, z0 + 0.43, 0.185, 0.185, 16, M["Int_Plant_Soil"])
    # 13 curved sword-leaf blades: 3 progressively tilted segments each, tapering to the tip
    for i in range(13):
        ang = i * (2.0 * math.pi / 13.0) + 0.2
        r_off = 0.035 + (i % 3) * 0.045
        bh = 0.40 + (i % 4) * 0.11
        px, py, pz = cu + r_off * math.cos(ang), cv + r_off * math.sin(ang), z0 + 0.43
        base_p = 0.06 + (i % 3) * 0.05
        for sg in range(3):
            pitch = base_p + sg * 0.20
            seg_len = bh / 3.0
            wid = 0.058 * (1.0 - 0.28 * sg)
            dx = math.sin(pitch) * math.cos(ang)
            dy = math.sin(pitch) * math.sin(ang)
            dz = math.cos(pitch)
            L = seg_len - 0.003
            mb.add_rotated_box(px + dx * L * 0.5, py + dy * L * 0.5, pz + dz * L * 0.5,
                               0.010, wid, L, ang, M["Int_Plant_Leaf"], pitch=pitch)
            px, py, pz = px + dx * seg_len, py + dy * seg_len, pz + dz * seg_len


def add_ceiling_troffer(mb_ceil: MeshBuilder, cu: float, cv: float, z_ceil: float, M: dict,
                        lu: float = 1.18, lv: float = 0.58, coll=None, root=None,
                        energy: float = 75.0, lname: str = ""):
    """Recessed 2x4 LED ceiling luminaire (frame + emissive lens + native invisible Cycles AREA light)."""
    # Housing bezel protruding cleanly 0.018m below ceiling
    mb_ceil.add_box(cu - lu * 0.5, cv - lv * 0.5, z_ceil - 0.018, cu + lu * 0.5, cv + lv * 0.5, z_ceil, M["Int_Trim_White"])
    mb_ceil.add_box(cu - lu * 0.46, cv - lv * 0.44, z_ceil - 0.026, cu + lu * 0.46, cv + lv * 0.44, z_ceil - 0.018, M["Int_Luminaire_Lens"])
    if coll is not None and energy > 0:
        add_native_light(lname or f"Light_{cu:.1f}_{cv:.1f}_{z_ceil:.1f}", "AREA",
                         cu, cv, z_ceil - 0.06, energy, (1.0, 0.97, 0.92), lu * 0.85, lv * 0.85, coll, root)


# ==============================================================================
# 8b. R02 DETAILED FIXTURE & EQUIPMENT LIBRARY (racks, switchgear, plotter, flat files,
#     hollow urinals, exit signs, framed art, drafting table, copier, monitors)
# ==============================================================================
def _loc(cu: float, cv: float, z0: float, yaw: float):
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    return loc


def _rbox(mb: MeshBuilder, loc, yaw: float, lx, ly, lz, sx, sy, sz, mat, pitch: float = 0.0):
    mb.add_rotated_box(*loc(lx, ly, lz), sx, sy, sz, yaw, mat, pitch)


def _front_panel(mb: MeshBuilder, loc, lx, y0, y1, z0, z1, mat):
    """Textured quad on the local +x face (viewer at +x sees texture left->right along +y)."""
    mb.add_uv_panel(loc(lx, y0, z0), loc(lx, y1, z0), loc(lx, y1, z1), loc(lx, y0, z1), mat)


def add_exit_sign(mb: MeshBuilder, M: dict, cu: float, cv: float, z: float, nu: float, nv: float):
    """Wall-mounted LED exit sign: white housing with textured emissive legend, facing (nu, nv)."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, z, yaw)
    _rbox(mb, loc, yaw, 0.030, 0.0, 0.10, 0.060, 0.34, 0.20, M["Int_Trim_White"])
    _front_panel(mb, loc, 0.070, -0.15, 0.15, 0.02, 0.18, M["Int_Exit_Sign"])


def add_wall_art(mb: MeshBuilder, M: dict, cu: float, cv: float, zc: float, nu: float, nv: float,
                 w: float, h: float, kind: int, tex_mat=None):
    """Framed print: walnut frame, white mat board, textured artwork (10 mm proud of the mat)."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, 0.0, yaw)
    fw = 0.04
    fr = M["Int_Wood_Walnut"]
    _rbox(mb, loc, yaw, 0.020, 0.0, zc + h * 0.5 - fw * 0.5, 0.040, w, fw, fr)
    _rbox(mb, loc, yaw, 0.020, 0.0, zc - h * 0.5 + fw * 0.5, 0.040, w, fw, fr)
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.020, s * (w * 0.5 - fw * 0.5), zc, 0.040, fw, h - 2 * fw, fr)
    _rbox(mb, loc, yaw, 0.006, 0.0, zc, 0.012, w - 2 * fw, h - 2 * fw, M["Int_Paper_White"])
    _front_panel(mb, loc, 0.022, -(w * 0.5 - fw - 0.03), (w * 0.5 - fw - 0.03),
                 zc - (h * 0.5 - fw - 0.03), zc + (h * 0.5 - fw - 0.03), tex_mat or M[f"Tex_WallArt{kind % 7}"])


def add_room_plate(mb: MeshBuilder, M: dict, cu: float, cv: float, zc: float, nu: float, nv: float, num: str):
    """ADA room-identification plate on the wall (cu,cv = wall-face point), facing (nu,nv); 10 mm proud graphic."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, 0.0, yaw)
    _rbox(mb, loc, yaw, 0.006, 0.0, zc, 0.012, 0.22, 0.15, M["Int_Plastic_Dark"])
    _front_panel(mb, loc, 0.022, -0.10, 0.10, zc - 0.068, zc + 0.068, M[plate_key(num)])


def add_extinguisher(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, nu: float, nv: float):
    """ABC extinguisher on wall hook with hose/valve plus red projecting sign. (cu,cv) = mounting-plane point."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, z0, yaw)
    red, dk, chm = M["Int_Safety_Red"], M["Int_Plastic_Dark"], M["Int_Chrome"]
    _rbox(mb, loc, yaw, 0.008, 0.0, 0.78, 0.016, 0.10, 0.20, M["Int_Steel_Painted"])         # wall bracket
    bx, by = loc(0.085, 0.0, 0)[:2]
    mb.add_cylinder(bx, by, z0 + 0.46, z0 + 0.98, 0.066, 0.066, 14, red)
    mb.add_cylinder(bx, by, z0 + 0.98, z0 + 1.04, 0.066, 0.026, 12, red)
    mb.add_cylinder(bx, by, z0 + 1.04, z0 + 1.075, 0.022, 0.022, 10, chm)
    _rbox(mb, loc, yaw, 0.085, 0.0, 1.095, 0.10, 0.026, 0.026, dk)                          # pull handle
    mb.add_horiz_cyl(loc(0.115, 0.03, 1.02), loc(0.150, 0.075, 0.76), 0.008, 6, dk)         # hose
    mb.add_cylinder(bx, by, z0 + 0.88, z0 + 0.94, 0.0685, 0.0685, 14, M["Int_Safety_Yellow"])  # label band
    # projecting red/white sign
    _rbox(mb, loc, yaw, 0.020, 0.0, 1.62, 0.040, 0.22, 0.26, red)
    _rbox(mb, loc, yaw, 0.046, 0.0, 1.62, 0.012, 0.15, 0.17, M["Int_Paper_White"])         # white pictogram field
    _rbox(mb, loc, yaw, 0.056, 0.0, 1.62, 0.008, 0.05, 0.12, red)


def add_hydration_station(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, nu: float, nv: float):
    """Single-piece wall-mounted Elkay EZH2O-style stainless hydration station (cooler + recessed bottle-filler alcove),
    flush against wall plane (cu, cv) with zero air gaps and zero floating parts."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, z0, yaw)
    st, dk, chm = M["Int_Stainless"], M["Int_Plastic_Dark"], M["Int_Chrome"]
    # Lower refrigerated stainless cabinet (flush to wall x=0..0.34, z=0.64..0.96, clears chair rail cleanly)
    _rbox(mb, loc, yaw, 0.170, 0.0, 0.800, 0.340, 0.480, 0.320, st)
    _rbox(mb, loc, yaw, 0.3445, 0.0, 0.745, 0.009, 0.360, 0.110, dk)                         # lower vent grille
    _rbox(mb, loc, yaw, 0.347, 0.0, 0.880, 0.014, 0.320, 0.056, chm)                         # ADA front push bar
    # Overhanging stainless basin deck sitting directly on cabinet top (z=0.960..0.995, zero gap!)
    _rbox(mb, loc, yaw, 0.180, 0.0, 0.9775, 0.360, 0.500, 0.035, st)
    _rbox(mb, loc, yaw, 0.220, 0.0, 1.000, 0.160, 0.280, 0.010, dk)                          # dark drain grate
    # Chrome drinking bubbler on front-right of basin deck
    bx, by = loc(0.280, 0.145, 0.0)[:2]
    mb.add_cylinder(bx, by, z0 + 0.995, z0 + 1.045, 0.014, 0.011, 10, chm)
    mb.add_horiz_cyl(loc(0.280, 0.145, 1.040), loc(0.245, 0.095, 1.062), 0.009, 8, chm)
    # Continuous wall-flush bottle-filler backplate + left/right stainless side shrouds (z=0.995..1.365)
    _rbox(mb, loc, yaw, 0.0275, 0.0, 1.180, 0.055, 0.440, 0.370, st)                         # backplate x=0..0.055
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.1075, s * 0.1975, 1.180, 0.105, 0.045, 0.370, st)              # side shrouds x=0.055..0.160
    _rbox(mb, loc, yaw, 0.0605, 0.0, 1.185, 0.011, 0.330, 0.340, dk)                         # recessed dark alcove liner
    # Full-depth upper bottle-filler dispenser hood resting directly on backplate & shrouds (z=1.365..1.500)
    _rbox(mb, loc, yaw, 0.110, 0.0, 1.4325, 0.220, 0.440, 0.135, st)
    _rbox(mb, loc, yaw, 0.227, 0.0, 1.432, 0.014, 0.340, 0.068, dk)                          # flush sensor bezel
    _rbox(mb, loc, yaw, 0.2385, 0.105, 1.432, 0.009, 0.052, 0.026, M["Int_LED_Green"])       # green counter LED
    # Chrome bottle-filler dispenser spout emerging cleanly downward from upper hood underside
    fx, fy = loc(0.145, 0.0, 0.0)[:2]
    mb.add_cylinder(fx, fy, z0 + 1.310, z0 + 1.365, 0.014, 0.016, 10, chm)


def add_monitor(mb: MeshBuilder, M: dict, cu: float, cv: float, zb: float, yaw: float, smat):
    """27-inch monitor on stand; local -x is the screen side (screen faces -x), zb = desk surface."""
    loc = _loc(cu, cv, zb, yaw)
    dk = M["Int_Plastic_Dark"]
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.009, 0.18, 0.22, 0.018, dk)
    mb.add_cylinder(*loc(0, 0, 0.018)[:2], zb + 0.018, zb + 0.12, 0.016, 0.016, 10, M["Int_Steel_Painted"])
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.29, 0.028, 0.60, 0.34, dk)
    mb.add_uv_panel(loc(-0.024, 0.27, 0.14), loc(-0.024, -0.27, 0.14), loc(-0.024, -0.27, 0.44), loc(-0.024, 0.27, 0.44), smat)


def _cable(mb, loc, lx0, ly, lz0, drop, mat, out=0.07):
    p0 = loc(lx0, ly, lz0)
    p1 = loc(lx0 + out, ly, lz0 - 0.015)
    mb.add_horiz_cyl(p0, p1, 0.005, 6, mat)
    p2 = loc(lx0 + out, ly, lz0 - 0.015 - drop)
    mb.add_horiz_cyl(p1, p2, 0.005, 6, mat)


def add_server_rack(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, variant: int = 0):
    """42U network/BAS rack (0.60 w x 0.90 d x 2.04 h): posts, side panels, rear door, populated 1U/2U gear, LEDs, patch cables.
    Front faces local +x."""
    loc = _loc(cu, cv, z0, yaw)
    blk, dk, st = M["Int_Rack_Black"], M["Int_Plastic_Dark"], M["Int_Steel_Painted"]
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.04, 0.88, 0.60, 0.08, blk)
    _rbox(mb, loc, yaw, 0.0, 0.0, 2.02, 0.88, 0.60, 0.04, blk)
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.0, s * 0.29, 1.04, 0.88, 0.02, 1.92, blk)
        for px in (-0.40, 0.40):
            _rbox(mb, loc, yaw, px, s * 0.255, 1.04, 0.04, 0.04, 1.92, st)
    # rear perforated door (dark panel with louvre strips); every raised detail protrudes >= 7.5 mm
    PR = 0.0075
    _rbox(mb, loc, yaw, -0.42, 0.0, 1.04, 0.02, 0.54, 1.92, blk)
    for k in range(24):
        _rbox(mb, loc, yaw, -0.43 - PR * 0.5, 0.0, 0.18 + k * 0.074, PR, 0.46, 0.012, dk)
    U = 0.0445
    pats = [
        ["pdu", "ups3", "srv2", "srv1", "srv1", "blank", "sw", "pp", "sw", "srv2", "srv1", "blank", "srv1", "sw", "pp", "srv2", "srv2", "blank", "srv1", "sw", "srv1", "srv1", "pdu"],
        ["ups3", "ups3", "srv1", "srv1", "blank", "sw", "sw", "pp", "srv2", "srv2", "blank", "srv1", "srv1", "srv1", "sw", "pp", "srv1", "blank", "srv2", "srv1", "sw", "pdu"],
        ["srv2", "srv2", "srv1", "blank", "sw", "pp", "sw", "pp", "srv1", "srv1", "srv1", "srv2", "blank", "srv1", "sw", "srv2", "srv1", "blank", "ups3", "pdu"],
        ["pdu", "srv1", "srv1", "srv2", "blank", "sw", "pp", "sw", "srv2", "srv1", "blank", "srv1", "srv1", "sw", "pp", "srv1", "srv2", "blank", "srv1", "sw", "pdu"],
    ][variant % 4]
    zc = 0.13
    leds = [M["Int_LED_Green"], M["Int_LED_Green"], M["Int_LED_Amber"], M["Int_LED_Blue"]]
    cabs = [M["Int_Safety_Yellow"], M["Int_Fabric_Blue"], M["Int_Safety_Red"], M["Int_LED_Green"]]
    FX = 0.385                      # front plane of the faceplates
    for ui, kind in enumerate(pats):
        h = {"srv1": 1, "srv2": 2, "ups3": 3, "sw": 1, "pp": 1, "blank": 1, "pdu": 1}[kind] * U
        if zc + h > 1.93:
            break
        zm = zc + h * 0.5
        hh = h - 0.008
        face_mat = {"srv1": st, "srv2": st, "ups3": blk, "sw": blk, "pp": blk, "blank": blk, "pdu": M["Int_Safety_Red"]}[kind]
        if kind != "blank":
            _rbox(mb, loc, yaw, 0.0025, 0.0, zm, 0.705, 0.40, hh - 0.012, dk)       # chassis flush to faceplate back
        _rbox(mb, loc, yaw, 0.37, 0.0, zm, 0.030, 0.45, hh, face_mat)
        if kind in ("srv1", "srv2"):
            for k in range(9):
                _rbox(mb, loc, yaw, FX + PR * 0.5, -0.19 + k * 0.024, zm, PR, 0.012, hh * 0.62, dk)
            nb = 2 if kind == "srv2" else 1
            for b in range(nb):
                zz = zm + (b - (nb - 1) * 0.5) * 0.040
                _rbox(mb, loc, yaw, FX + PR * 0.5, 0.085, zz, PR, 0.07, 0.030, dk)
            _rbox(mb, loc, yaw, FX + PR * 0.5, 0.185, zm + 0.0095, PR, 0.014, 0.010, leds[(ui + variant) % 3])
            _rbox(mb, loc, yaw, FX + PR * 0.5, 0.185, zm - 0.0095, PR, 0.014, 0.010, M["Int_LED_Green"])
        elif kind == "sw":
            for k in range(12):
                _rbox(mb, loc, yaw, FX + PR * 0.5, -0.175 + k * 0.0295, zm - 0.004, PR, 0.016, 0.016, M["Int_Chrome"])
                if (k + ui) % 3 != 2:
                    _rbox(mb, loc, yaw, FX + PR * 0.5, -0.175 + k * 0.0295, zm + 0.0125, PR, 0.008, 0.006,
                          M["Int_LED_Green"] if (k + variant) % 4 else M["Int_LED_Amber"])
            for k in (1, 4, 7, 10):
                if (k + ui + variant) % 2 == 0:
                    _cable(mb, loc, FX + PR, -0.175 + k * 0.0295, zm - 0.004, 0.012 + 0.004 * (k % 3), cabs[(k + ui) % 3])
        elif kind == "pp":
            for k in range(24):
                _rbox(mb, loc, yaw, FX + PR * 0.5, -0.205 + k * 0.0172, zm, PR, 0.011, 0.020, M["Int_Chrome"])
        elif kind == "ups3":
            _rbox(mb, loc, yaw, FX + PR * 0.5, -0.04, zm, PR, 0.20, 0.06, dk)
            _rbox(mb, loc, yaw, FX + PR * 1.5, -0.04, zm, PR, 0.15, 0.030, M["Int_LED_Green"])
            _rbox(mb, loc, yaw, FX + PR * 0.5, 0.18, zm + 0.04, PR, 0.016, 0.016, M["Int_LED_Green"])
        elif kind == "pdu":
            for k in range(8):
                _rbox(mb, loc, yaw, FX + PR * 0.5, -0.17 + k * 0.045, zm, PR, 0.026, 0.026, dk)
        zc += h


def add_switchgear(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, w: float = 0.75,
                   ceil_h: float = 3.15):
    """Floor-standing electrical switchgear section: enclosure, hinged meter/breaker doors with louvres,
    handle, caution label, pilot LEDs, electric-panel meter graphic and conduit to the ceiling. Front +x."""
    loc = _loc(cu, cv, z0, yaw)
    st, dk = M["Int_Steel_Painted"], M["Int_Plastic_Dark"]
    _rbox(mb, loc, yaw, 0.0, 0.0, 1.05, 0.50, w, 2.10, st)
    hw = w * 0.5 - 0.035
    _rbox(mb, loc, yaw, 0.256, 0.0, 1.61, 0.012, 2 * hw, 0.82, M["Int_Duct_Galv"])       # upper door z1.20..2.02
    _rbox(mb, loc, yaw, 0.256, 0.0, 0.675, 0.012, 2 * hw, 0.95, M["Int_Duct_Galv"])      # lower door z0.20..1.15
    for k in range(6):                                                                   # louvres
        _rbox(mb, loc, yaw, 0.265, 0.0, 0.30 + k * 0.026, 0.006, 2 * hw - 0.20, 0.012, dk)
    _front_panel(mb, loc, 0.270, -hw + 0.10, hw - 0.10, 1.52, 1.94, M["Tex_SCADA_Electric"])
    for k, lm in enumerate((M["Int_LED_Green"], M["Int_LED_Amber"], M["Int_LED_Blue"])):
        _rbox(mb, loc, yaw, 0.265, -hw + 0.14 + k * 0.07, 1.34, 0.006, 0.026, 0.026, lm)
    _rbox(mb, loc, yaw, 0.275, hw - 0.07, 0.66, 0.026, 0.026, 0.20, M["Int_Chrome"])    # handle
    _rbox(mb, loc, yaw, 0.264, -hw + 0.10, 1.00, 0.004, 0.16, 0.10, M["Int_Safety_Yellow"])
    mb.add_cylinder(*loc(-0.10, 0.0, 2.10)[:2], z0 + 2.10, z0 + ceil_h - 0.012, 0.035, 0.035, 12, M["Int_Duct_Galv"])


def add_roll_plotter(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """36-inch large-format roll plotter on a floor stand: spindle roll with end caps, catch basket, output slot, control panel."""
    loc = _loc(cu, cv, z0, yaw)
    wht, dk, st = M["Int_Trim_White"], M["Int_Plastic_Dark"], M["Int_Steel_Painted"]
    for s in (-1, 1):
        y = s * 0.54
        _rbox(mb, loc, yaw, 0.0, y, 0.025, 0.62, 0.06, 0.05, st)
        _rbox(mb, loc, yaw, -0.05, y, 0.50, 0.05, 0.05, 0.90, st)
    _rbox(mb, loc, yaw, -0.05, 0.0, 0.62, 0.04, 1.03, 0.03, st)
    _rbox(mb, loc, yaw, 0.0, 0.0, 1.085, 0.56, 1.24, 0.27, wht)                       # body z0.95..1.22
    _rbox(mb, loc, yaw, -0.06, 0.0, 1.235, 0.44, 1.24, 0.03, dk)                      # lid
    _rbox(mb, loc, yaw, 0.2825, 0.0, 1.02, 0.005, 0.90, 0.036, dk)                    # output slot
    _rbox(mb, loc, yaw, 0.29, 0.40, 1.14, 0.020, 0.24, 0.10, dk)                      # control panel
    _rbox(mb, loc, yaw, 0.302, 0.34, 1.14, 0.004, 0.10, 0.04, M["Int_LED_Blue"])
    for k in range(3):
        _rbox(mb, loc, yaw, 0.302, 0.44 + k * 0.025, 1.14, 0.004, 0.012, 0.012, M["Int_LED_Green"])
    for s in (-1, 1):
        _rbox(mb, loc, yaw, -0.10, s * 0.5875, 1.43, 0.06, 0.025, 0.36, dk)           # roll brackets
    mb.add_horiz_cyl(loc(-0.10, -0.55, 1.42), loc(-0.10, 0.55, 1.42), 0.09, 20, M["Int_Roll_Paper"])
    for s in (-1, 1):
        mb.add_horiz_cyl(loc(-0.10, s * 0.55, 1.42), loc(-0.10, s * 0.575, 1.42), 0.105, 20, dk)
    # tubular steel catch-basket side arms, braces & crossbars attached directly to plotter legs (F02)
    for s in (-1, 1):
        y = s * 0.54
        mb.add_horiz_cyl(loc(-0.05, y, 0.56), loc(0.14, y, 0.56), 0.012, 8, st)
        mb.add_horiz_cyl(loc(0.14, y, 0.56), loc(0.54, y, 0.68), 0.012, 8, st)
        mb.add_horiz_cyl(loc(-0.05, y, 0.30), loc(0.32, y, 0.614), 0.010, 8, st)
    mb.add_horiz_cyl(loc(0.14, -0.54, 0.56), loc(0.14, 0.54, 0.56), 0.012, 8, st)    # rear basket rail
    mb.add_horiz_cyl(loc(0.54, -0.54, 0.68), loc(0.54, 0.54, 0.68), 0.012, 8, st)    # front basket rail
    # paper coming out of the slot into the supported sloped catch basket
    _rbox(mb, loc, yaw, 0.38, 0.0, 0.87, 0.38, 0.88, 0.004, M["Int_Paper_White"], pitch=0.45)
    _rbox(mb, loc, yaw, 0.34, 0.0, 0.62, 0.42, 1.04, 0.012, M["Int_Fabric_Panel"], pitch=-math.atan2(0.12, 0.40))


def add_flat_file(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                  width: float = 1.25, depth: float = 0.85, n: int = 5, open_idx: int = -1):
    """5-drawer steel plan chest: carcass, dividers, recessed drawer fronts with seams, stainless pulls, label holders;
    optionally one drawer pulled out as a hollow tray holding a blueprint set. Front faces local +x."""
    loc = _loc(cu, cv, z0, yaw)
    st, gal, dk = M["Int_Steel_Painted"], M["Int_Duct_Galv"], M["Int_Plastic_Dark"]
    hz, t = 0.92, 0.02
    _rbox(mb, loc, yaw, -depth / 2 + t / 2, 0.0, hz / 2, t, width, hz, st)
    for s in (-1, 1):
        _rbox(mb, loc, yaw, t / 2, s * (width / 2 - t / 2), hz / 2, depth - t, t, hz, st)
    _rbox(mb, loc, yaw, t / 2, 0.0, hz - t / 2, depth - t, width - 2 * t, t, st)
    _rbox(mb, loc, yaw, t / 2 - 0.02, 0.0, 0.04, depth - t - 0.04, width - 2 * t, 0.08, st)   # toe-kick base (recessed)
    zlo0, zhi0 = 0.08, hz - t
    pitch = (zhi0 - zlo0) / n
    dv = 0.012
    for i in range(n - 1):
        zb = zlo0 + (i + 1) * pitch
        _rbox(mb, loc, yaw, t / 2, 0.0, zb, depth - t, width - 2 * t, dv, st)
    iy = width / 2 - t
    for i in range(n):
        zl = zlo0 + i * pitch + (dv * 0.5 if i > 0 else 0.0) + 0.003
        zh = zlo0 + (i + 1) * pitch - (dv * 0.5 if i < n - 1 else 0.0) - 0.003
        zm = 0.5 * (zl + zh)
        off = 0.38 if i == open_idx else 0.0
        fx1 = depth / 2 - 0.012 + off
        _rbox(mb, loc, yaw, fx1 - 0.011, 0.0, zm, 0.022, 2 * iy - 0.008, zh - zl, gal)
        _rbox(mb, loc, yaw, fx1 + 0.012, 0.0, zm - 0.012, 0.024, 0.20, 0.014, M["Int_Stainless"])
        _rbox(mb, loc, yaw, fx1 + 0.002, 0.0, zm + 0.036, 0.004, 0.10, 0.040, M["Int_Paper_White"])
        if i == open_idx:
            x0 = fx1 - 0.022
            xb = x0 - 0.74
            wd = 2 * iy - 0.04
            _rbox(mb, loc, yaw, 0.5 * (x0 + xb), 0.0, zl + 0.012, x0 - xb, wd, 0.012, dk)
            for s in (-1, 1):
                _rbox(mb, loc, yaw, 0.5 * (x0 + xb), s * (wd * 0.5 - 0.006), zl + 0.012 + 0.04, x0 - xb, 0.012, 0.068, dk)
            _rbox(mb, loc, yaw, xb + 0.006, 0.0, zl + 0.012 + 0.04, 0.012, wd - 0.024, 0.068, dk)
            _rbox(mb, loc, yaw, 0.5 * (x0 + xb) + 0.01, 0.0, zl + 0.024 + 0.014, x0 - xb - 0.06, wd - 0.04, 0.028, M["Int_Paper_White"])
            ptx0, ptx1 = xb + 0.04, x0 - 0.06
            zt = zl + 0.024 + 0.028 + 0.002
            mb.add_uv_panel(loc(ptx0, -(wd * 0.5 - 0.04), zt), loc(ptx1, -(wd * 0.5 - 0.04), zt),
                            loc(ptx1, (wd * 0.5 - 0.04), zt), loc(ptx0, (wd * 0.5 - 0.04), zt), M["Tex_Blueprint"])
        else:
            bx0, bx1 = -depth / 2 + t + 0.01, fx1 - 0.022
            _rbox(mb, loc, yaw, 0.5 * (bx0 + bx1), 0.0, zm, bx1 - bx0, 2 * iy - 0.02, zh - zl - 0.012, dk)


def add_urinal(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Sculpted wall-hung vitreous china commercial urinal (Kohler/American Standard style):
    flush rear housing, integral hooded top-spud crown, recessed splash well with cheek shields,
    projecting hollow catch basin + bullnose front lip, tapered trapway underbelly, chrome strainer,
    compact wall P-trap, and Sloan top-spud flushometer valve entering the top spud (no front pipe).
    Wall face at local x=0, bowl projects toward +x."""
    loc = _loc(cu, cv, z0, yaw)
    por, chm = M["Int_Porcelain"], M["Int_Chrome"]
    # Rear wall-mount porcelain back housing (flush to wall x=0..0.085, z=0.54..1.04)
    _rbox(mb, loc, yaw, 0.0425, 0.0, 0.790, 0.085, 0.370, 0.500, por)
    # Integral overhanging top-spud porcelain hood/crown (x=0..0.195, z=1.04..1.12)
    _rbox(mb, loc, yaw, 0.0975, 0.0, 1.080, 0.195, 0.370, 0.080, por)
    # Integral left & right vitreous china cheek shields (upper z=0.68..1.04; lower projecting bowl sides z=0.54..0.68)
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.150, s * 0.1625, 0.860, 0.130, 0.045, 0.360, por)              # upper cheek x=0.085..0.215
        _rbox(mb, loc, yaw, 0.1975, s * 0.1625, 0.610, 0.225, 0.045, 0.140, por)             # lower bowl cheek x=0.085..0.310
    # Projecting hollow catch basin floor & front rim wall (z=0.54..0.68) + smooth rounded front bullnose lip
    _rbox(mb, loc, yaw, 0.1975, 0.0, 0.562, 0.225, 0.280, 0.044, por)                        # basin floor x=0.085..0.310, z=0.54..0.584
    _rbox(mb, loc, yaw, 0.290, 0.0, 0.632, 0.040, 0.280, 0.096, por)                         # front rim wall x=0.270..0.310, z=0.584..0.680
    mb.add_horiz_cyl(loc(0.290, -0.175, 0.680), loc(0.290, 0.175, 0.680), 0.022, 12, por)    # rounded front lip
    # Tapered vitreous-china lower trapway underbelly (z=0.40..0.54)
    pts_bot = [loc(0.000, -0.105, 0.400), loc(0.180, -0.105, 0.400), loc(0.180, 0.105, 0.400), loc(0.000, 0.105, 0.400)]
    pts_top = [loc(0.000, -0.185, 0.540), loc(0.310, -0.185, 0.540), loc(0.310, 0.185, 0.540), loc(0.000, 0.185, 0.540)]
    mb.add_quad_prism(pts_bot, pts_top, por)
    # Chrome beehive strainer inside basin floor
    sx, sy = loc(0.185, 0.0, 0.0)[:2]
    mb.add_cylinder(sx, sy, z0 + 0.584, z0 + 0.598, 0.042, 0.032, 14, chm)
    # Compact chrome wall-outlet P-trap beneath underbelly + wall escutcheon flush at x=0
    tx, ty = loc(0.105, 0.0, 0.0)[:2]
    mb.add_cylinder(tx, ty, z0 + 0.305, z0 + 0.400, 0.020, 0.020, 12, chm)
    mb.add_horiz_cyl(loc(0.105, 0.0, 0.315), loc(0.012, 0.0, 0.315), 0.020, 12, chm)
    mb.add_horiz_cyl(loc(0.000, 0.0, 0.315), loc(0.014, 0.0, 0.315), 0.042, 14, chm)
    # Sloan-style top-spud chrome flushometer valve (enters top spud at z=1.12; zero front drop pipe!)
    fx, fy = loc(0.115, 0.0, 0.0)[:2]
    mb.add_cylinder(fx, fy, z0 + 1.120, z0 + 1.155, 0.026, 0.024, 14, chm)                   # top spud coupling nut
    mb.add_cylinder(fx, fy, z0 + 1.155, z0 + 1.325, 0.015, 0.015, 12, chm)                   # vacuum breaker tailpiece
    mb.add_cylinder(fx, fy, z0 + 1.325, z0 + 1.415, 0.032, 0.032, 14, chm)                   # diaphragm valve body
    mb.add_cylinder(fx, fy, z0 + 1.415, z0 + 1.430, 0.028, 0.024, 14, chm)                   # top cap
    mb.add_horiz_cyl(loc(0.115, 0.0, 1.370), loc(0.014, 0.0, 1.370), 0.016, 12, chm)         # horizontal wall stop
    mb.add_horiz_cyl(loc(0.000, 0.0, 1.370), loc(0.016, 0.0, 1.370), 0.036, 14, chm)         # wall escutcheon flange
    mb.add_horiz_cyl(loc(0.115, -0.028, 1.370), loc(0.115, -0.095, 1.370), 0.009, 10, chm)   # flush handle


def add_drafting_table(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Tilting drafting table with plan sheet on the board, pencil ledge, cross-braced steel frame and a drafting stool (stool/drafter at +x)."""
    loc = _loc(cu, cv, z0, yaw)
    st, wd = M["Int_Steel_Painted"], M["Int_Wood_Maple"]
    th = 0.35
    cz = 0.95
    _rbox(mb, loc, yaw, 0.0, 0.0, cz, 0.90, 1.50, 0.04, wd, pitch=th)
    c, s = math.cos(th), math.sin(th)

    def bp(lx, ly, lz):
        return loc(lx * c + lz * s, ly, cz - lx * s + lz * c)
    mb.add_uv_panel(bp(0.38, -0.68, 0.024), bp(0.38, 0.68, 0.024), bp(-0.38, 0.68, 0.024), bp(-0.38, -0.68, 0.024), M["Tex_Blueprint"])
    _rbox(mb, loc, yaw, 0.46 * c + 0.03 * s, 0.0, cz - 0.46 * s + 0.03 * c - 0.02, 0.03, 1.50, 0.03, M["Int_Stainless"], pitch=th)
    for sy in (-0.68, 0.68):
        _rbox(mb, loc, yaw, -0.36, sy, 0.52, 0.05, 0.05, 1.04, st)
        _rbox(mb, loc, yaw, 0.36, sy, 0.3975, 0.05, 0.05, 0.795, st)
        _rbox(mb, loc, yaw, 0.0, sy, 0.25, 0.72 - 0.05, 0.04, 0.03, st)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.25, 0.04, 1.36 - 0.05, 0.03, st)
    # drafting stool
    sx = 0.78
    mb.add_cylinder(*loc(sx, 0, 0)[:2], z0 + 0.02, z0 + 0.04, 0.26, 0.26, 16, M["Int_Chrome"])
    mb.add_cylinder(*loc(sx, 0, 0)[:2], z0 + 0.04, z0 + 0.60, 0.022, 0.022, 10, M["Int_Chrome"])
    mb.add_cylinder(*loc(sx, 0, 0)[:2], z0 + 0.60, z0 + 0.65, 0.19, 0.17, 16, M["Int_Leather_Black"])


def add_copier(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Floor-standing multifunction copier with document feeder, output tray, paper drawers and touch panel (front +x)."""
    loc = _loc(cu, cv, z0, yaw)
    wht, dk, gal = M["Int_Trim_White"], M["Int_Plastic_Dark"], M["Int_Duct_Galv"]
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.40, 0.64, 0.74, 0.80, wht)
    for k in range(3):
        _rbox(mb, loc, yaw, 0.325, 0.0, 0.14 + k * 0.23, 0.010, 0.66, 0.20, gal)
        _rbox(mb, loc, yaw, 0.340, 0.0, 0.14 + k * 0.23 + 0.06, 0.020, 0.16, 0.014, M["Int_Stainless"])
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.84, 0.64, 0.74, 0.08, dk)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.91, 0.64, 0.74, 0.06, wht)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.975, 0.60, 0.70, 0.07, M["Int_Plastic_Dark"])
    _rbox(mb, loc, yaw, 0.20, 0.22, 0.90, 0.20, 0.26, 0.012, dk, pitch=-0.35)
    _rbox(mb, loc, yaw, 0.2965, 0.22, 0.915, 0.004, 0.20, 0.12, M["Int_LED_Blue"])


def add_desk_props(mb: MeshBuilder, M: dict, cu: float, cv: float, zt: float, yaw: float, k: int = 0):
    """Small desk clutter: paper stack, mug, desk phone, binder (local x forward of the user)."""
    loc = _loc(cu, cv, zt, yaw)
    _rbox(mb, loc, yaw, 0.10, -0.60, 0.007, 0.21, 0.30, 0.014, M["Int_Paper_White"])
    mb.add_cylinder(*loc(0.06, 0.52, 0)[:2], zt, zt + 0.095, 0.036, 0.036, 12,
                    M["Int_Fabric_Blue"] if k % 2 else M["Int_Safety_Red"])
    _rbox(mb, loc, yaw, -0.02, 0.58, 0.015, 0.20, 0.07, 0.03, M["Int_Book_Navy"])


def add_brewer_props(mb: MeshBuilder, M: dict, cu: float, cv: float, zt: float):
    mb.add_cylinder(cu, cv, zt, zt + 0.12, 0.05, 0.05, 12, M["Int_Stainless"])


# ==============================================================================
# 9. COMPLETE INTERIOR BUILDER (FLOOR 1, FLOOR 2, CEILINGS, LIGHTING & FURNITURE)
# ==============================================================================
def build_slabs_ceilings_and_interiors(M: dict, coll, root):
    mb_slab = MeshBuilder("UPOF_Structural_Slabs_And_Floors")
    mb_wall = MeshBuilder("UPOF_Interior_Partitions")
    mb_trim = MeshBuilder("UPOF_Interior_Doors_And_Trim")
    mb_glass = MeshBuilder("UPOF_Interior_Glazing")
    mb_stair = MeshBuilder("UPOF_Stairwell")
    mb_c1 = MeshBuilder("UPOF_Ceiling_F1")
    mb_c2 = MeshBuilder("UPOF_Ceiling_F2")
    mb_f1 = MeshBuilder("UPOF_Furniture_F1")
    mb_f2 = MeshBuilder("UPOF_Furniture_F2")
    for _mb in (mb_slab, mb_wall, mb_trim, mb_c1, mb_c2):
        _mb.inset_uv = 0.0006

    # ==========================================================================
    # A. STRUCTURAL SLABS & NON-OVERLAPPING FINISHED ROOM FLOORINGS
    # ==========================================================================
    # Ground structural slab (strictly inside interior clear perimeter U0..U1, V0..V1 -> ZERO overlap with ext plinth!)
    mb_slab.add_box(U0, V0, 0.00, U1, V1, 0.18, M["Ext_Concrete_Walk"])
    mb_slab.add_box(WALL_U1 + 0.064, PAV_IV0, 0.00, PAV_IU1, PAV_IV1, 0.18, M["Ext_Concrete_Walk"])

    # Floor 1 Finished Flooring (Z=0.182..0.200m, strictly partitioned into non-overlapping room zones!)
    f1_floors = [
        # SW Women's & Men's Restrooms (tile)
        (U0, 7.64, V0, 4.60, M["Int_Tile_RestroomFloor"], 2.0),
        # Restroom hall (lobby tile) & staff breakroom (warm terracotta resilient tile)
        (U0, 7.64, 4.60, 6.07, M["Int_Floor_LobbyTile"], 1.0),
        (U0, 7.64, 6.07, 10.64, M["Int_Tile_BreakFloor"], 1.0),
        # E-W & N-S corridors (luxury-vinyl wood plank) + reception lobby (terrazzo/lobby tile)
        (U0, 7.64, 10.64, 13.20, M["Int_Floor_LVT_Wood"], 1.0),
        (7.64, 10.04, V0, 13.20, M["Int_Floor_LVT_Wood"], 1.0),
        (10.04, U1, 6.78, 13.20, M["Int_Floor_LobbyTile"], 1.0),
        # East Entry Vestibule (plus seamless terrazzo threshold bridging wide cased lobby opening u=17.72..18.064!)
        (U1, WALL_U1 + 0.064, 8.34, 11.66, M["Int_Floor_LobbyTile"], 1.0),
        (WALL_U1 + 0.064, 19.15, PAV_IV0, PAV_IV1, M["Int_Floor_LobbyTile"], 1.0),
        (19.15, PAV_IU1, PAV_IV0, 8.70, M["Int_Floor_LobbyTile"], 1.0),
        (19.15, PAV_IU1, 8.70, 11.30, M["Int_Floor_WalkMat"], 1.5),
        (19.15, PAV_IU1, 11.30, PAV_IV1, M["Int_Floor_LobbyTile"], 1.0),
        # Room 102 Conference Room (navy carpet)
        (10.04, U1, V0, 6.78, M["Int_Floor_CarpetNavy"], 1.0),
        # NW Operations Bullpen (taupe carpet)
        (U0, 12.80, 13.20, V1, M["Int_Floor_CarpetTaupe"], 1.0),
        # Enclosed Stairwell F1 floor (concrete)
        (12.80, U1, 13.20, 17.64, M["Int_Stair_Concrete"], 1.0),
        # Building Deputy Office 100.07 (institutional charcoal commercial carpet tile)
        (12.80, U1, 17.64, V1, M["Int_Floor_CarpetCharcoal"], 1.0),
    ]
    for fu0, fu1, fv0, fv1, fmat, uvs in f1_floors:
        mb_slab.add_box(fu0, fv0, 0.182, fu1, fv1, Z_F1, fmat, uvs)

    # Floor 2 Structural Slab (Z=3.85..4.03m) stops strictly at u=12.80 (west face of stairwell wall!) and v=13.20 / v=17.78!
    mb_slab.add_box(U0, V0, 3.85, 12.80, V1, 4.03, M["Ext_Concrete_Walk"])
    mb_slab.add_box(12.80, V0, 3.85, U1, 13.20, 4.03, M["Ext_Concrete_Walk"])
    mb_slab.add_box(12.80, 17.78, 3.85, U1, V1, 4.03, M["Ext_Concrete_Walk"])

    # Floor 2 Finished Flooring (Z=4.032..4.050m, stops strictly at stairwell wall outer faces!)
    f2_floors = [
        (U0, 7.64, V0, 5.24, M["Int_Floor_Epoxy"], 1.0),           # Mech/Electrical/IT Server
        (U0, 7.64, 5.24, 11.44, M["Int_Floor_LobbyTile"], 1.0),    # Plan Archive & Plotter
        (U0, 7.64, 11.44, V1, M["Int_Floor_CarpetSage"], 1.0),     # NW Utilities Eng Studio
        (7.64, U1, V0, 7.20, M["Int_Floor_Epoxy"], 1.0),           # BAS/SCADA Control Room
        (7.64, 10.04, 7.20, V1, M["Int_Floor_LVT_Wood"], 1.0),     # F2 Central N-S Corridor
        (10.04, U1, 7.20, 13.20, M["Int_Floor_Carpet"], 1.0),      # Senior Project Engineer Office
        (10.04, 12.80, 13.20, 17.78, M["Int_Floor_LVT_Wood"], 1.0),  # F2 Stairwell Lobby Alcove
        (10.04, U1, 17.78, V1, M["Int_Floor_CarpetCharcoal"], 1.0),  # Director of Utilities Office
    ]
    for fu0, fu1, fv0, fv1, fmat, uvs in f2_floors:
        mb_slab.add_box(fu0, fv0, 4.032, fu1, fv1, Z_F2, fmat, uvs)

    # ==========================================================================
    # B. ACOUSTIC DROP CEILINGS + RECESSED LED TROFFERS + NATIVE INVISIBLE LIGHTS
    # ==========================================================================
    # Floor 1 Ceiling (Z=3.30..3.34m) — stops strictly at stairwell wall outer faces u=12.80, v=13.20, v=17.78!
    mb_c1.add_box(U0, V0, Z_C1, 12.80, V1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)
    mb_c1.add_box(12.80, V0, Z_C1, U1, 13.20, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)
    mb_c1.add_box(12.80, 17.78, Z_C1, U1, V1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)
    # East Entry Pavilion Ceiling (Z=3.30..3.34m)
    mb_c1.add_box(WALL_U1 + 0.064, PAV_IV0, Z_C1, PAV_IU1, PAV_IV1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)

    # Floor 2 Ceiling (Z=7.20..7.24m) — full ceiling across F2 including top of stairwell!
    mb_c2.add_box(U0, V0, Z_C2, U1, V1, Z_C2 + 0.04, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)

    # F1 Luminaires + Native Invisible Cycles AREA Lights
    f1_lights = [
        (19.35, 10.01, 95.0, "L_F1_Vestibule"),
        (14.10, 1.35, 60.0, "L_F1_Conf102_S"),
        (14.10, 5.70, 60.0, "L_F1_Conf102_N"),
        (14.80, 10.01, 120.0, "L_F1_Lobby"),
        (11.80, 10.01, 85.0, "L_F1_LobbyW"),
        (12.60, 3.55, 115.0, "L_F1_Conf102_W"),
        (15.60, 3.55, 115.0, "L_F1_Conf102_E"),
        (8.90, 2.60, 75.0, "L_F1_CorrS"),
        (8.90, 7.60, 75.0, "L_F1_CorrM"),
        (8.90, 12.00, 75.0, "L_F1_CorrN"),
        (3.80, 12.00, 75.0, "L_F1_CorrW"),
        (2.20, 2.55, 85.0, "L_F1_WomensRR"),
        (5.85, 2.55, 85.0, "L_F1_MensRR"),
        (4.00, 5.38, 55.0, "L_F1_RRHall"),
        (2.40, 8.40, 95.0, "L_F1_BreakW"),
        (5.60, 8.40, 95.0, "L_F1_BreakE"),
        (3.20, 16.50, 120.0, "L_F1_BullpenSW"),
        (3.20, 20.80, 120.0, "L_F1_BullpenNW"),
        (9.20, 16.50, 120.0, "L_F1_BullpenSE"),
        (9.20, 20.80, 120.0, "L_F1_BullpenNE"),
        (15.30, 20.70, 115.0, "L_F1_Deputy10007"),
    ]
    for lu, lv, en, ln in f1_lights:
        add_ceiling_troffer(mb_c1, lu, lv, Z_C1, M, coll=coll, root=root, energy=en, lname=ln)

    # F2 Luminaires + Native Invisible Cycles AREA Lights (including bright Stairwell top + mid-landing!)
    f2_lights = [
        (15.30, 15.50, 130.0, "L_Stair_Top"),
        (10.80, 3.80, 120.0, "L_F2_SCADA_W"),
        (14.80, 3.80, 120.0, "L_F2_SCADA_E"),
        (3.90, 2.85, 110.0, "L_F2_MechServer"),
        (3.90, 8.40, 110.0, "L_F2_PlanArchive"),
        (2.60, 15.20, 115.0, "L_F2_StudioSW"),
        (2.60, 20.40, 115.0, "L_F2_StudioNW"),
        (5.60, 15.20, 115.0, "L_F2_StudioSE"),
        (5.60, 20.40, 115.0, "L_F2_StudioNE"),
        (8.90, 10.50, 80.0, "L_F2_CorrS"),
        (8.90, 15.50, 85.0, "L_F2_CorrM"),
        (8.90, 20.50, 80.0, "L_F2_CorrN"),
        (11.40, 15.50, 75.0, "L_F2_StairLobby"),
        (14.10, 10.25, 110.0, "L_F2_SrEng"),
        (14.10, 20.70, 120.0, "L_F2_Director"),
    ]
    for lu, lv, en, ln in f2_lights:
        add_ceiling_troffer(mb_c2, lu, lv, Z_C2, M, coll=coll, root=root, energy=en, lname=ln)
    # Extra mid-height native invisible light inside stairwell for crisp stair-tread clarity!
    add_native_light("L_Stair_Mid", "AREA", 15.60, 15.50, 4.10, 90.0, (1.0, 0.97, 0.92), 1.0, 1.0, coll, root)

    # ==========================================================================
    # C. FLOOR 1 PARTITIONS & PERIMETER BASEBOARDS (100% ENCLOSED, ZERO SHORT WALLS)
    # ==========================================================================
    # N-S Partitions F1
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 4.02, V0, 4.60, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(False, False), tile_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 7.71, V0, 4.60, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(False, True), tile_sides=(True, False),
                       wain=[(1, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 7.71, 6.07 + 0.07, 10.64, Z_F1, Z_C1, M,
                       doors=[(7.80, 8.76, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True),
                       wain=[(1, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, V0, 6.64, Z_F1, Z_C1, M,
                       doors=[(4.90, 5.90, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True),
                       wain=[(0, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, V1, Z_F1, Z_C1, M,
                       doors=[(13.75, 14.72, Z_F1 + 2.14, "steel"), (18.40, 19.34, Z_F1 + 2.14, "vision")],
                       baseboard_sides=(True, True), skip_pos=[(17.60, 17.82)])

    # E-W Partitions F1 (butt-jointed cleanly against N-S walls with zero T-junction or L-corner notches!)
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 4.67, U0, 7.78, Z_F1, Z_C1, M,
                       doors=[(2.60, 3.52, Z_F1 + 2.14, "solid"), (4.55, 5.47, Z_F1 + 2.14, "solid")],
                       baseboard_sides=(False, True), tile_sides=(True, False), skip_neg=[(3.92, 4.12), (7.62, 7.80)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 6.07, U0, 7.78, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True), skip_pos=[(7.62, 7.80)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 10.71, U0, 7.78, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True), skip_neg=[(7.62, 7.80)],
                       wain=[(1, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 6.71, 10.04, U1, Z_F1, Z_C1, M,
                       doors=[(11.20, 12.16, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True),
                       skip_neg=[(10.02, 10.20)])
    # Continuous F1 Reception / Corridor North Wall across u=U0..U1 (closes F03 14.2 cm T-junction gap + continuous baseboard!)
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, U0, U1, Z_F1, Z_C1, M,
                       doors=[(8.15, 9.75, Z_F1 + 2.25, "open")], baseboard_sides=(True, True),
                       skip_pos=[(12.76, 12.98)],
                       wain=[(0, "Int_Paint_Teal", 0.0, 10.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 12.94, U1, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True))
    # Stairwell enclosure walls between F1 ceiling & F2 floor (Z_C1..Z_F2) so stair shaft is 100% seamless!
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, 17.64, Z_C1, Z_F2, M, baseboard_sides=(False, False))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, 12.80, U1, Z_C1, Z_F2, M, baseboard_sides=(False, False))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 12.80, U1, Z_C1, Z_F2, M, baseboard_sides=(False, False))

    # Perimeter baseboards F1 (tile wainscot in SW Restrooms, standard dark baseboard everywhere else)
    add_perimeter_baseboard(mb_trim, "v", V0, +1, U0, 7.64, Z_F1, M, skip_spans=[(3.92, 4.12)], is_tile=True)
    add_perimeter_baseboard(mb_trim, "v", V0, +1, 7.78, U1, Z_F1, M, skip_spans=[(8.20, 9.62), (10.02, 10.20)])
    add_perimeter_baseboard(mb_trim, "v", V1, -1, U0, U1, Z_F1, M, skip_spans=[(12.78, 12.96)])
    add_perimeter_baseboard(mb_trim, "u", U0, +1, V0, 4.60, Z_F1, M, is_tile=True)
    add_perimeter_baseboard(mb_trim, "u", U0, +1, 4.74, V1, Z_F1, M, skip_spans=[(5.98, 6.16), (10.62, 10.80), (11.32, 12.66), (13.18, 13.36)])
    add_perimeter_baseboard(mb_trim, "u", U1, -1, V0, V1, Z_F1, M, skip_spans=[(6.62, 6.80), (8.20, 11.80), (13.18, 13.36), (17.62, 17.80)])
    # Pavilion interior baseboards
    add_perimeter_baseboard(mb_trim, "v", PAV_IV0, +1, WALL_U1 + 0.064, PAV_IU1, Z_F1, M)
    add_perimeter_baseboard(mb_trim, "u", WALL_U1 + 0.064, +1, PAV_IV0, PAV_IV1, Z_F1, M, skip_spans=[(8.30, 11.70)])
    add_perimeter_baseboard(mb_trim, "v", PAV_IV1, -1, WALL_U1 + 0.064, PAV_IU1, Z_F1, M, skip_spans=[(18.80, 20.20)])
    add_perimeter_baseboard(mb_trim, "u", PAV_IU1, -1, PAV_IV0, PAV_IV1, Z_F1, M, skip_spans=[(9.00, 11.02)])

    # ==========================================================================
    # D. FLOOR 2 PARTITIONS & PERIMETER BASEBOARDS (100% ENCLOSED)
    # ==========================================================================
    # N-S Partitions F2
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 7.71, V0, V1, Z_F2, Z_C2, M,
                       doors=[(3.85, 4.80, Z_F2 + 2.14, "steel"),
                              (8.80, 9.75, Z_F2 + 2.14, "vision"),
                              (14.30, 15.70, Z_F2 + 2.25, "open")],
                       baseboard_sides=(True, True),
                       skip_neg=[(5.20, 5.42), (11.40, 11.62)],
                       skip_pos=[(7.16, 7.38)],
                       wain=[(1, "Int_Paint_Teal", 7.40, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, 7.34, 13.20, Z_F2, Z_C2, M,
                       doors=[(9.80, 10.75, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True),
                       wain=[(0, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, 17.78, V1, Z_F2, Z_C2, M,
                       doors=[(19.10, 20.06, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True),
                       wain=[(0, "Int_Paint_Teal", 0.0, 99.0)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, 17.64, Z_F2, Z_C2, M,
                       doors=[(15.80, 16.78, Z_F2 + 2.14, "steel")], baseboard_sides=(True, True))
    # E-W Partitions F2
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 5.31, U0, 7.64, Z_F2, Z_C2, M, baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 11.51, U0, 7.64, Z_F2, Z_C2, M, baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 7.27, 7.78, U1, Z_F2, Z_C2, M,
                       doors=[(8.35, 9.45, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True),
                       skip_pos=[(10.00, 10.22)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, 10.04, U1, Z_F2, Z_C2, M, baseboard_sides=(True, True),
                       skip_neg=[(10.02, 10.20)], skip_pos=[(12.76, 12.98)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 10.04, U1, Z_F2, Z_C2, M, baseboard_sides=(True, True),
                       skip_neg=[(12.76, 12.98)], skip_pos=[(10.02, 10.20)])

    # Perimeter baseboards F2
    add_perimeter_baseboard(mb_trim, "v", V0, +1, U0, U1, Z_F2, M, skip_spans=[(7.62, 7.80)])
    add_perimeter_baseboard(mb_trim, "v", V1, -1, U0, U1, Z_F2, M, skip_spans=[(7.62, 7.80), (10.02, 10.20)])
    add_perimeter_baseboard(mb_trim, "u", U0, +1, V0, V1, Z_F2, M, skip_spans=[(5.22, 5.40), (11.42, 11.60)])
    add_perimeter_baseboard(mb_trim, "u", U1, -1, V0, V1, Z_F2, M, skip_spans=[(7.18, 7.36), (13.18, 17.80)])

    # Build Stairwell
    build_stairwell(mb_stair, M)

    # ADA room-identification plates beside every door (latch side, 1.50 m AFF), faces point into the viewing space
    for (pu, pv, pnu, pnv, pnum) in [
            (10.04, 6.13, -1.0, 0.0, "102"), (7.78, 8.96, 1.0, 0.0, "104"), (2.40, 4.74, 0.0, 1.0, "106"),
            (4.355, 4.74, 0.0, 1.0, "107"), (9.945, 13.20, 0.0, -1.0, "110"), (12.80, 19.535, -1.0, 0.0, "100.07"),
            (12.80, 14.915, -1.0, 0.0, "STAIR A")]:
        add_room_plate(mb_f1, M, pu, pv, Z_F1 + 1.50, pnu, pnv, pnum)
    for (pu, pv, pnu, pnv, pnum) in [
            (9.645, 7.34, 0.0, 1.0, "200"), (10.04, 10.945, -1.0, 0.0, "202"), (10.04, 20.265, -1.0, 0.0, "204"),
            (7.78, 15.895, 1.0, 0.0, "206"), (7.78, 9.945, 1.0, 0.0, "208"), (7.78, 4.995, 1.0, 0.0, "210"),
            (12.80, 16.975, -1.0, 0.0, "STAIR A")]:
        add_room_plate(mb_f2, M, pu, pv, Z_F2 + 1.50, pnu, pnv, pnum)

    # Corridor furnishings: hydration stations (flush to wall u=7.780!), extinguishers, evacuation maps and rotated framed prints (F1)
    add_hydration_station(mb_f1, M, 7.780, 9.95, Z_F1, 1.0, 0.0)
    add_extinguisher(mb_f1, M, 6.30, 13.185, Z_F1, 0.0, -1.0)
    add_wall_art(mb_f1, M, 10.04, 2.55, Z_F1 + 1.55, -1.0, 0.0, 0.80, 0.62, 0, tex_mat=M["Tex_Directory_Map"])
    add_wall_art(mb_f1, M, 10.04, 3.85, Z_F1 + 1.55, -1.0, 0.0, 0.55, 0.42, 3)
    add_wall_art(mb_f1, M, 7.78, 2.40, Z_F1 + 1.55, 1.0, 0.0, 0.70, 0.52, 4)
    add_wall_art(mb_f1, M, 4.00, 10.78, Z_F1 + 1.55, 0.0, 1.0, 0.70, 0.52, 5)
    add_wall_art(mb_f1, M, 2.60, 13.20, Z_F1 + 1.55, 0.0, -1.0, 0.55, 0.42, 6)
    # Corridor furnishings (F2)
    add_hydration_station(mb_f2, M, 7.780, 21.60, Z_F2, 1.0, 0.0)
    add_extinguisher(mb_f2, M, 7.795, 13.40, Z_F2, 1.0, 0.0)
    add_wall_art(mb_f2, M, 10.04, 12.20, Z_F2 + 1.55, -1.0, 0.0, 0.80, 0.62, 0, tex_mat=M["Tex_Directory_Map"])
    add_wall_art(mb_f2, M, 7.78, 11.90, Z_F2 + 1.55, 1.0, 0.0, 0.62, 0.46, 3)
    add_wall_art(mb_f2, M, 7.78, 18.50, Z_F2 + 1.55, 1.0, 0.0, 0.70, 0.52, 4)
    add_wall_art(mb_f2, M, 10.04, 22.20, Z_F2 + 1.55, -1.0, 0.0, 0.62, 0.46, 5)

    # Illuminated LED EXIT signs above corridor exit doors (F1 & F2): housing + textured emissive legend
    for eu, ev, ez, enu, env in [(8.91, V0, 2.72, 0.0, 1.0), (U0, 12.00, 2.72, 1.0, 0.0),
                                 (12.80, 14.235, 2.72, -1.0, 0.0), (12.80, 16.29, 6.55, -1.0, 0.0)]:
        add_exit_sign(mb_trim, M, eu, ev, ez, enu, env)

    # ==========================================================================
    # E. FLOOR 1 ROOM FURNISHINGS
    # ==========================================================================
    scr = [M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"], M["Tex_SCADA_Electric"], M["Tex_SCADA_Alarms"]]
    # 1. East Entry Vestibule (u=18.064..20.52, v=7.08..12.94)
    # Wall-mounted Purdue UPOF Building Directory & Emergency Map
    mb_f1.add_box(WALL_U1 + 0.064, 11.75, 1.25, WALL_U1 + 0.10, 12.75, 1.95, M["Ext_Dark_Bronze"])
    mb_f1.add_uv_panel((WALL_U1 + 0.110, 11.79, 1.29), (WALL_U1 + 0.110, 12.71, 1.29),
                       (WALL_U1 + 0.110, 12.71, 1.91), (WALL_U1 + 0.110, 11.79, 1.91), M["Tex_Directory_Map"])
    # Visitor sign-in console on the lobby-opening wall south of the opening (u=18.30, v=7.65) with tablet kiosk
    mb_f1.add_box(18.12, 7.25, Z_F1, 18.60, 8.10, Z_F1 + 0.88, M["Int_Wood_Maple"])
    mb_f1.add_box(18.10, 7.22, Z_F1 + 0.88, 18.63, 8.13, Z_F1 + 0.92, M["Int_Counter_Granite"])
    mb_f1.add_rotated_box(18.36, 7.68, Z_F1 + 0.92 + 0.10, 0.03, 0.26, 0.20, math.radians(-14), M["Int_Plastic_Dark"], pitch=0.25)
    mb_f1.add_box(18.30, 7.80, Z_F1 + 0.92, 18.46, 7.96, Z_F1 + 0.945, M["Int_Steel_Painted"])
    # Sculpted planters flanking entry vestibule (clear of the 20.52 east liner)
    add_sculpted_planter(mb_f1, 19.90, 7.55, Z_F1, M)
    add_sculpted_planter(mb_f1, 19.90, 12.45, Z_F1, M)

    # 2. Reception Lobby (u=10.20..17.72, v=6.78..13.20)
    # Reception desk facing the east vestibule: walnut transaction ledge, maple work surface, knee well, drawer pedestal
    rd0, rd1 = 8.70, 11.30
    mb_f1.add_box(14.16, rd0, Z_F1, 14.34, rd1, Z_F1 + 1.08, M["Int_Wood_Walnut"])                    # visitor-side front panel
    mb_f1.add_box(14.08, rd0 - 0.04, Z_F1 + 1.08, 14.46, rd1 + 0.04, Z_F1 + 1.12, M["Int_Counter_Granite"])
    mb_f1.add_box(13.40, rd0, Z_F1 + 0.70, 14.16, rd1, Z_F1 + 0.74, M["Int_Wood_Maple"])              # work surface
    mb_f1.add_box(13.40, rd0, Z_F1, 14.16, rd0 + 0.04, Z_F1 + 0.70, M["Int_Wood_Walnut"])             # south end panel
    mb_f1.add_box(13.40, rd1 - 0.04, Z_F1, 14.16, rd1, Z_F1 + 0.70, M["Int_Wood_Walnut"])             # north end panel
    mb_f1.add_box(13.46, rd0 + 0.04, Z_F1, 14.16, rd0 + 0.54, Z_F1 + 0.70, M["Int_Wood_Maple"])       # drawer pedestal
    for k in range(3):
        zb = Z_F1 + 0.04 + k * 0.205
        mb_f1.add_box(13.446, rd0 + 0.06, zb, 13.46, rd0 + 0.52, zb + 0.185, M["Int_Wood_Walnut"])
        mb_f1.add_box(13.418, rd0 + 0.20, zb + 0.08, 13.446, rd0 + 0.38, zb + 0.10, M["Int_Stainless"])
    # visitor-side LED reveal strip beneath the ledge
    mb_f1.add_box(14.34, rd0 + 0.10, Z_F1 + 0.96, 14.352, rd1 - 0.10, Z_F1 + 0.98, M["Int_LED_Blue"])
    # dual monitors (screens face the receptionist), keyboard, mouse, desk phone, nameplate
    add_monitor(mb_f1, M, 13.96, 9.78, Z_F1 + 0.74, 0.0, M["Tex_SCADA_Map"])
    add_monitor(mb_f1, M, 13.96, 10.38, Z_F1 + 0.74, 0.0, M["Tex_SCADA_Alarms"])
    mb_f1.add_box(13.56, 9.70, Z_F1 + 0.74, 13.72, 10.12, Z_F1 + 0.756, M["Int_Plastic_Dark"])
    mb_f1.add_box(13.60, 10.22, Z_F1 + 0.74, 13.66, 10.29, Z_F1 + 0.762, M["Int_Plastic_Dark"])
    mb_f1.add_box(13.58, 10.80, Z_F1 + 0.74, 13.84, 11.02, Z_F1 + 0.775, M["Int_Plastic_Dark"])         # phone base
    mb_f1.add_rotated_box(13.62, 10.91, Z_F1 + 0.795, 0.05, 0.19, 0.03, 0.0, M["Int_Plastic_Dark"])     # handset
    mb_f1.add_box(14.20, 10.00, Z_F1 + 1.12, 14.26, 10.40, Z_F1 + 1.15, M["Int_Stainless"])           # nameplate on ledge
    add_ergonomic_chair(mb_f1, 13.15, 10.05, Z_F1, 0.0, M, seat_mat=M["Int_Fabric_Blue"])
    # Visitor waiting sofas along the north lobby wall
    for vu, fab, cush, pil in ((14.45, "Int_Fabric_Teal", "Int_Fabric_Oat", "Int_Fabric_Rust"),
                               (15.55, "Int_Fabric_Blue", "Int_Fabric_Oat", "Int_Fabric_Rust"),
                               (16.65, "Int_Fabric_Rust", "Int_Fabric_Oat", "Int_Fabric_Teal")):
        add_lounge_chair(mb_f1, M, vu, 12.52, Z_F1, -math.pi * 0.5, M[fab], M[cush], M[pil])
    # Coffee table in front of visitor seating (with magazines)
    mb_f1.add_box(14.85, 11.20, Z_F1 + 0.42, 16.25, 11.82, Z_F1 + 0.46, M["Int_Wood_Walnut"])
    for lx in (14.94, 16.16):
        for ly in (11.28, 11.74):
            mb_f1.add_cylinder(lx, ly, Z_F1, Z_F1 + 0.42, 0.020, 0.020, 8, M["Int_Chrome"])
    mb_f1.add_rotated_box(15.30, 11.50, Z_F1 + 0.466, 0.22, 0.30, 0.012, 0.3, M["Int_Book_Burgundy"])
    mb_f1.add_rotated_box(15.85, 11.55, Z_F1 + 0.466, 0.21, 0.28, 0.012, -0.2, M["Int_Book_Navy"])
    # Wall-mounted Purdue District Energy Dashboard Display on lobby north wall
    mb_f1.add_box(14.65, 13.14, 1.48, 16.45, 13.19, 2.52, M["Int_Plastic_Dark"])
    mb_f1.add_uv_panel((14.70, 13.130, 1.53), (16.40, 13.130, 1.53),
                       (16.40, 13.130, 2.47), (14.70, 13.130, 2.47), M["Tex_SCADA_Electric"])

    # 3. Room 102 — Main Conference & Contractor Pre-Bid Room (u=10.18..17.72, v=0.42..6.64)
    mb_f1.add_box(12.15, 2.75, Z_F1 + 0.72, 16.05, 4.25, Z_F1 + 0.77, M["Int_Wood_Walnut"])
    for pu in (13.05, 15.15):
        mb_f1.add_box(pu - 0.14, 3.05, Z_F1 + 0.04, pu + 0.14, 3.95, Z_F1 + 0.72, M["Int_Steel_Painted"])
        mb_f1.add_box(pu - 0.24, 2.95, Z_F1, pu + 0.24, 4.05, Z_F1 + 0.04, M["Int_Steel_Painted"])
    for cu in (12.65, 13.60, 14.55, 15.50):
        add_ergonomic_chair(mb_f1, cu, 2.22, Z_F1, math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
        add_ergonomic_chair(mb_f1, cu, 4.78, Z_F1, -math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
        # notepads, pens and water glasses at every seat
        for sv, sgn in ((2.98, 1), (4.02, -1)):
            mb_f1.add_rotated_box(cu, sv, Z_F1 + 0.773, 0.20, 0.27, 0.006, 0.05 * sgn, M["Int_Paper_White"])
            mb_f1.add_horiz_cyl((cu - 0.05, sv + 0.03 * sgn, Z_F1 + 0.782), (cu + 0.07, sv + 0.02 * sgn, Z_F1 + 0.782), 0.004, 6, M["Int_Plastic_Dark"])
            mb_f1.add_cylinder(cu + 0.22, sv + 0.12 * sgn, Z_F1 + 0.77, Z_F1 + 0.86, 0.030, 0.034, 10, M["Glazing_Clear"])
    add_ergonomic_chair(mb_f1, 11.62, 3.50, Z_F1, 0.0, M, seat_mat=M["Int_Leather_Black"])
    add_ergonomic_chair(mb_f1, 16.58, 3.50, Z_F1, math.pi, M, seat_mat=M["Int_Leather_Black"])
    # central speakerphone puck with LED ring + table power/AV cubby
    mb_f1.add_cylinder(14.10, 3.50, Z_F1 + 0.77, Z_F1 + 0.80, 0.115, 0.105, 18, M["Int_Plastic_Dark"])
    mb_f1.add_hollow_cylinder(14.10, 3.50, Z_F1 + 0.80, Z_F1 + 0.806, 0.090, 0.070, 18, M["Int_LED_Blue"])
    mb_f1.add_box(14.70, 3.30, Z_F1 + 0.77, 15.00, 3.70, Z_F1 + 0.785, M["Int_Stainless"])
    # Credenza with stocked beverage service, 100" presentation display + soundbar
    mb_f1.add_box(13.00, 6.08, Z_F1, 16.20, 6.58, Z_F1 + 0.78, M["Int_Wood_Walnut"])
    mb_f1.add_box(12.96, 6.04, Z_F1 + 0.78, 16.24, 6.60, Z_F1 + 0.82, M["Int_Counter_Granite"])
    for k in range(4):
        mb_f1.add_box(13.04 + k * 0.78 + 0.01, 6.04 - 0.012, Z_F1 + 0.06, 13.04 + (k + 1) * 0.78 - 0.01, 6.08 - 0.0, Z_F1 + 0.74, M["Int_Wood_Maple"])
        mb_f1.add_box(13.04 + k * 0.78 + 0.34, 6.04 - 0.032, Z_F1 + 0.42, 13.04 + k * 0.78 + 0.44, 6.04 - 0.012, Z_F1 + 0.44, M["Int_Stainless"])
    zt = Z_F1 + 0.82
    mb_f1.add_cylinder(13.40, 6.33, zt, zt + 0.30, 0.090, 0.085, 14, M["Int_Stainless"])                # coffee urn
    mb_f1.add_cylinder(13.40, 6.33, zt + 0.30, zt + 0.33, 0.07, 0.04, 14, M["Int_Stainless"])
    mb_f1.add_horiz_cyl((13.40, 6.24, zt + 0.10), (13.40, 6.185, zt + 0.10), 0.011, 8, M["Int_Chrome"])
    mb_f1.add_cylinder(13.80, 6.33, zt, zt + 0.085, 0.034, 0.040, 10, M["Int_Trim_White"])
    mb_f1.add_cylinder(13.94, 6.33, zt, zt + 0.085, 0.034, 0.040, 10, M["Int_Trim_White"])
    mb_f1.add_cylinder(14.30, 6.33, zt, zt + 0.22, 0.060, 0.050, 12, M["Glazing_Clear"])             # water pitcher
    mb_f1.add_cylinder(14.60, 6.33, zt, zt + 0.22, 0.060, 0.050, 12, M["Glazing_Clear"])
    mb_f1.add_box(14.95, 6.14, zt, 15.55, 6.48, zt + 0.02, M["Int_Stainless"])                         # pastry tray
    for k in range(4):
        mb_f1.add_cylinder(15.07 + k * 0.14, 6.31, zt + 0.02, zt + 0.05, 0.045, 0.045, 10, M["Ext_Dark_Bronze"])
    mb_f1.add_box(13.50, 6.56, 1.32, 15.70, 6.62, 2.56, M["Int_Plastic_Dark"])
    mb_f1.add_box(14.10, 6.62, 1.65, 15.10, 6.64, 2.25, M["Int_Steel_Painted"])                         # TV wall-mount bracket flush to v=6.64
    mb_f1.add_uv_panel((13.55, 6.550, 1.37), (15.65, 6.550, 1.37),
                       (15.65, 6.550, 2.51), (13.55, 6.550, 2.51), M["Tex_SCADA_Map"])
    # Flush wall-mounted conference soundbar (v=6.54..6.64 flush to north drywall v=6.640) + grille & status LED (F02)
    mb_f1.add_box(13.90, 6.54, 1.14, 15.30, 6.64, 1.22, M["Int_Plastic_Dark"])
    mb_f1.add_box(13.95, 6.531, 1.152, 15.25, 6.54, 1.208, M["Int_Mesh_Chair"])
    mb_f1.add_box(14.56, 6.522, 1.174, 14.64, 6.531, 1.186, M["Int_LED_Blue"])
    for sx in (10.90, 17.45):                                                                          # wall speakers
        mb_f1.add_box(sx, 6.50, 2.62, sx + 0.15, 6.64, 2.86, M["Int_Plastic_Dark"])
    # Glass whiteboard on west wall + marker tray
    mb_f1.add_box(10.20, 1.60, 1.25, 10.235, 4.20, 2.45, M["Int_Whiteboard"])
    mb_f1.add_box(10.20, 1.60, 1.21, 10.28, 4.20, 1.25, M["Int_Stainless"])
    add_sculpted_planter(mb_f1, 17.25, 6.15, Z_F1, M)

    # 4. SW ADA Restrooms — Women's (u=0.42..3.95, v=0.42..4.60) & Men's (u=4.09..7.64, v=0.42..4.60)
    add_restroom_vanity(mb_f1, 0.55, 2.35, 4.58, -1, Z_F1, 2, M)
    for sv0, sv1 in [(0.55, 2.05), (2.05, 3.30)]:
        add_sculpted_toilet(mb_f1, 3.56, 0.5 * (sv0 + sv1), Z_F1, math.pi, M)
    # Women's ADA grab bars with wall flanges flush against south tile wall (v=0.434, clear of window casing u<=3.18) & stall #2 partition (v=2.068) (F02)
    add_grab_bar(mb_f1, M, 3.22, 0.494, 3.88, 0.494, Z_F1 + 0.80, 0.0, -0.060)
    add_grab_bar(mb_f1, M, 3.04, 2.128, 3.86, 2.128, Z_F1 + 0.86, 0.0, -0.060)
    for pv in (2.05, 3.30):
        mb_f1.add_box(2.42, pv - 0.018, Z_F1 + 0.28, 3.92, pv + 0.018, Z_F1 + 1.98, M["Int_Stall_Partition"])
        mb_f1.add_cylinder(2.48, pv, Z_F1, Z_F1 + 0.28, 0.022, 0.022, 10, M["Int_Stainless"])
    # toilet-paper dispensers on the stall partitions
    mb_f1.add_box(3.00, 2.014, Z_F1 + 0.55, 3.34, 2.032, Z_F1 + 0.70, M["Int_Stainless"])
    mb_f1.add_box(3.00, 3.264, Z_F1 + 0.55, 3.34, 3.282, Z_F1 + 0.70, M["Int_Stainless"])
    mb_f1.add_box(2.39, 0.50, Z_F1, 2.45, 0.72, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(2.39, 1.95, Z_F1, 2.45, 2.15, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(2.39, 3.22, Z_F1, 2.45, 3.40, Z_F1 + 2.04, M["Int_Stall_Partition"])
    # Women's stall #1 open door properly hinged to pilaster #1 (2.435, 0.735) swinging inward 42 deg + 3 chrome hinges (F02)
    _w1_ang = math.radians(42.0)
    _w1_du, _w1_dv = math.sin(_w1_ang), math.cos(_w1_ang)
    _w1_uh, _w1_vh = 2.435, 0.735
    _w1_w = 0.94
    mb_f1.add_rotated_box(_w1_uh + (_w1_w * 0.5 + 0.014) * _w1_du,
                          _w1_vh + (_w1_w * 0.5 + 0.014) * _w1_dv,
                          Z_F1 + 1.13, 0.036, _w1_w, 1.70, -_w1_ang, M["Int_Stall_Partition"])
    for hz in (Z_F1 + 0.42, Z_F1 + 1.13, Z_F1 + 1.84):
        mb_f1.add_box(2.398, 0.720, hz - 0.042, 2.446, 0.736, hz + 0.042, M["Int_Chrome"])
        mb_f1.add_cylinder(_w1_uh, _w1_vh, hz - 0.044, hz + 0.044, 0.014, 0.014, 10, M["Int_Chrome"])
        mb_f1.add_rotated_box(_w1_uh + 0.024 * _w1_du, _w1_vh + 0.024 * _w1_dv,
                              hz, 0.044, 0.052, 0.072, -_w1_ang, M["Int_Chrome"])
    # Women's stall #2 closed door + chrome hinges connecting to pilaster #2
    mb_f1.add_box(2.40, 2.19, Z_F1 + 0.28, 2.44, 3.18, Z_F1 + 1.98, M["Int_Stall_Partition"])
    for hz in (Z_F1 + 0.45, Z_F1 + 1.78):
        mb_f1.add_box(2.398, 2.150, hz - 0.040, 2.444, 2.190, hz + 0.040, M["Int_Chrome"])
    mb_f1.add_box(2.36, 3.08, Z_F1 + 1.05, 2.40, 3.14, Z_F1 + 1.15, M["Int_Chrome"])
    # Women's paper-towel dispenser flush on west drywall (u=0.420) & stainless waste bin south of frosted window (F02)
    mb_f1.add_box(0.420, 0.62, Z_F1 + 1.05, 0.540, 0.97, Z_F1 + 1.45, M["Int_Stainless"])
    mb_f1.add_box(0.450, 0.66, Z_F1 + 1.040, 0.520, 0.93, Z_F1 + 1.05, M["Int_Plastic_Dark"])
    mb_f1.add_box(0.44, 0.60, Z_F1, 0.72, 1.00, Z_F1 + 0.62, M["Int_Stainless"])
    mb_f1.add_box(0.44, 0.60, Z_F1 + 0.62, 0.72, 1.00, Z_F1 + 0.64, M["Int_Plastic_Dark"])

    # Men's: vanity, ADA stall, two sculpted wall-hung porcelain urinals with top-spud flushometers + bracketed divider (F02, F04)
    add_restroom_vanity(mb_f1, 5.70, 7.50, 4.58, -1, Z_F1, 2, M)
    add_sculpted_toilet(mb_f1, 7.25, 1.30, Z_F1, math.pi, M)
    mb_f1.add_box(6.05, 2.08, Z_F1 + 0.28, 7.62, 2.12, Z_F1 + 1.98, M["Int_Stall_Partition"])
    mb_f1.add_box(6.02, 0.50, Z_F1, 6.08, 0.72, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(6.02, 2.00, Z_F1, 6.08, 2.20, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(6.03, 0.76, Z_F1 + 0.28, 6.07, 1.96, Z_F1 + 1.98, M["Int_Stall_Partition"])
    for hz in (Z_F1 + 0.45, Z_F1 + 1.78):
        mb_f1.add_box(6.026, 0.720, hz - 0.040, 6.074, 0.760, hz + 0.040, M["Int_Chrome"])
    mb_f1.add_box(5.99, 1.84, Z_F1 + 1.05, 6.03, 1.90, Z_F1 + 1.15, M["Int_Chrome"])
    # Men's ADA grab bar with wall flanges flush against south tile wall (v=0.434, clear of window casing u<=6.78) (F02)
    add_grab_bar(mb_f1, M, 6.82, 0.494, 7.56, 0.494, Z_F1 + 0.80, 0.0, -0.060)
    # Sculpted wall-hung vitreous china urinals flush to Men's subway tile wall (u=4.104) (F04)
    for uv_p in (2.55, 3.35):
        add_urinal(mb_f1, M, 4.104, uv_p, Z_F1, 0.0)
    # Urinal privacy divider flush to subway tile wall (u=4.104) with 2 stainless U-brackets (F04)
    mb_f1.add_box(4.104, 2.935, Z_F1 + 0.52, 4.624, 2.965, Z_F1 + 1.65, M["Int_Stall_Partition"])
    for bz in (Z_F1 + 0.66, Z_F1 + 1.48):
        # Wall flange ears on both sides of panel (flush against tile u=4.104) + clamping side arms
        mb_f1.add_box(4.104, 2.900, bz - 0.042, 4.116, 2.935, bz + 0.042, M["Int_Stainless"])
        mb_f1.add_box(4.104, 2.965, bz - 0.042, 4.116, 3.000, bz + 0.042, M["Int_Stainless"])
        mb_f1.add_box(4.116, 2.925, bz - 0.030, 4.185, 2.935, bz + 0.030, M["Int_Stainless"])
        mb_f1.add_box(4.116, 2.965, bz - 0.030, 4.185, 2.975, bz + 0.030, M["Int_Stainless"])
    # Men's paper-towel dispenser flush on east subway tile wall (u=4.104, z=Z_F1+0.96..1.35) + bottom dispensing slot (F02)
    mb_f1.add_box(4.104, 3.95, Z_F1 + 0.96, 4.224, 4.30, Z_F1 + 1.35, M["Int_Stainless"])
    mb_f1.add_box(4.134, 3.99, Z_F1 + 0.950, 4.204, 4.26, Z_F1 + 0.96, M["Int_Plastic_Dark"])

    # 5. Staff Breakroom & Kitchenette (u=0.42..7.64, v=6.14..10.64)
    # Base cabinet carcass, toe kick, separate door/drawer fronts (with seams) and stainless pulls
    mb_f1.add_box(1.40, 6.16, Z_F1 + 0.10, 5.80, 6.78, Z_F1 + 0.86, M["Int_Wood_Maple"])
    mb_f1.add_box(1.40, 6.16, Z_F1, 5.80, 6.70, Z_F1 + 0.10, M["Int_Plastic_Dark"])
    base_edges = [1.40, 2.60, 3.20, 4.40, 5.80]
    mb_f1.add_box(1.38, 6.16, Z_F1 + 0.86, 3.10, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.90, 6.16, Z_F1 + 0.86, 5.82, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.10, 6.16, Z_F1 + 0.86, 3.90, 6.28, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.10, 6.70, Z_F1 + 0.86, 3.90, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    st_t = 0.022
    sz_b = Z_F1 + 0.70
    mb_f1.add_box(3.10, 6.28, sz_b, 3.90, 6.70, sz_b + st_t, M["Int_Stainless"])
    mb_f1.add_box(3.10, 6.28, sz_b + st_t, 3.90, 6.28 + st_t, Z_F1 + 0.90, M["Int_Stainless"])
    mb_f1.add_box(3.10, 6.70 - st_t, sz_b + st_t, 3.90, 6.70, Z_F1 + 0.90, M["Int_Stainless"])
    mb_f1.add_box(3.10, 6.28 + st_t, sz_b + st_t, 3.10 + st_t, 6.70 - st_t, Z_F1 + 0.90, M["Int_Stainless"])
    mb_f1.add_box(3.90 - st_t, 6.28 + st_t, sz_b + st_t, 3.90, 6.70 - st_t, Z_F1 + 0.90, M["Int_Stainless"])
    mb_f1.add_cylinder(3.50, 6.22, Z_F1 + 0.90, Z_F1 + 1.18, 0.016, 0.014, 10, M["Int_Chrome"])
    mb_f1.add_horiz_cyl((3.50, 6.22, Z_F1 + 1.17), (3.50, 6.44, Z_F1 + 1.21), 0.013, 10, M["Int_Chrome"])
    mb_f1.add_cylinder(3.50, 6.44, Z_F1 + 1.12, Z_F1 + 1.21, 0.012, 0.012, 10, M["Int_Chrome"])
    for a, b in zip(base_edges[:-1], base_edges[1:]):
        mb_f1.add_box(a + 0.008, 6.78, Z_F1 + 0.12, b - 0.008, 6.795, Z_F1 + 0.84, M["Int_Wood_Walnut"])
        pc = 0.5 * (a + b)
        mb_f1.add_box(pc - 0.10, 6.795, Z_F1 + 0.70, pc + 0.10, 6.825, Z_F1 + 0.73, M["Int_Stainless"])
    # Subway tile backsplash, upper cabinet carcass + separate doors + pulls
    mb_f1.add_box(1.40, 6.16, Z_F1 + 0.90, 5.80, 6.185, Z_F1 + 1.48, M["Int_Tile_Subway"], 1.5)
    mb_f1.add_box(1.40, 6.16, Z_F1 + 1.48, 5.80, 6.52, Z_F1 + 2.24, M["Int_Wood_Maple"])
    up_edges = [1.40, 2.60, 3.80, 5.00, 5.80]
    for a, b in zip(up_edges[:-1], up_edges[1:]):
        mb_f1.add_box(a + 0.008, 6.52, Z_F1 + 1.50, b - 0.008, 6.535, Z_F1 + 2.22, M["Int_Wood_Walnut"])
        pc = 0.5 * (a + b)
        mb_f1.add_box(pc - 0.012, 6.535, Z_F1 + 1.52, pc + 0.012, 6.565, Z_F1 + 1.70, M["Int_Stainless"])
    # Stainless side-by-side refrigerator: gasket frame, two recessed-seam doors, bar handles, display
    mb_f1.add_box(5.90, 6.16, Z_F1, 6.78, 6.86, Z_F1 + 1.88, M["Int_Stainless"])
    mb_f1.add_box(5.90, 6.86, Z_F1, 6.78, 6.875, Z_F1 + 1.88, M["Int_Plastic_Dark"])
    mb_f1.add_box(5.915, 6.875, Z_F1 + 0.04, 6.325, 6.905, Z_F1 + 1.86, M["Int_Stainless"])
    mb_f1.add_box(6.355, 6.875, Z_F1 + 0.04, 6.765, 6.905, Z_F1 + 1.86, M["Int_Stainless"])
    mb_f1.add_box(6.255, 6.905, Z_F1 + 0.95, 6.275, 6.925, Z_F1 + 1.55, M["Int_Chrome"])
    mb_f1.add_box(6.375, 6.905, Z_F1 + 0.95, 6.395, 6.925, Z_F1 + 1.55, M["Int_Chrome"])
    mb_f1.add_box(6.45, 6.905, Z_F1 + 1.35, 6.62, 6.915, Z_F1 + 1.50, M["Int_Plastic_Dark"])
    mb_f1.add_box(6.47, 6.915, Z_F1 + 1.42, 6.60, 6.918, Z_F1 + 1.48, M["Int_LED_Blue"])
    # Microwave: stainless shell, dark door window, handle, keypad with display
    mb_f1.add_box(1.65, 6.24, Z_F1 + 0.90, 2.25, 6.64, Z_F1 + 1.24, M["Int_Stainless"])
    mb_f1.add_box(1.70, 6.64, Z_F1 + 0.95, 2.05, 6.655, Z_F1 + 1.19, M["Int_Plastic_Dark"])
    mb_f1.add_box(2.07, 6.64, Z_F1 + 0.95, 2.09, 6.67, Z_F1 + 1.19, M["Int_Chrome"])
    mb_f1.add_box(2.11, 6.64, Z_F1 + 0.95, 2.22, 6.65, Z_F1 + 1.19, M["Int_Plastic_Dark"])
    mb_f1.add_box(2.13, 6.65, Z_F1 + 1.14, 2.20, 6.653, Z_F1 + 1.17, M["Int_LED_Green"])
    for r_ in range(4):
        for c_ in range(3):
            mb_f1.add_box(2.125 + c_ * 0.027, 6.65, Z_F1 + 0.97 + r_ * 0.034, 2.145 + c_ * 0.027, 6.656, Z_F1 + 0.99 + r_ * 0.034, M["Int_Stainless"])
    # Commercial coffee brewer
    mb_f1.add_box(4.42, 6.24, Z_F1 + 0.90, 4.78, 6.38, Z_F1 + 1.30, M["Int_Plastic_Dark"])
    mb_f1.add_box(4.42, 6.38, Z_F1 + 0.90, 4.78, 6.60, Z_F1 + 0.94, M["Int_Plastic_Dark"])
    mb_f1.add_box(4.42, 6.38, Z_F1 + 1.18, 4.78, 6.60, Z_F1 + 1.30, M["Int_Stainless"])
    mb_f1.add_cylinder(4.60, 6.49, Z_F1 + 0.942, Z_F1 + 1.13, 0.085, 0.072, 16, M["Glazing_Clear"])
    mb_f1.add_cylinder(4.60, 6.49, Z_F1 + 0.954, Z_F1 + 1.04, 0.068, 0.064, 16, M["Ext_Dark_Bronze"])
    # trash / recycling bins + bulletin board
    mb_f1.add_cylinder(7.25, 6.55, Z_F1, Z_F1 + 0.70, 0.17, 0.19, 14, M["Int_Stainless"])
    mb_f1.add_cylinder(7.25, 6.55, Z_F1 + 0.70, Z_F1 + 0.73, 0.19, 0.19, 14, M["Int_Plastic_Dark"])
    mb_f1.add_box(2.20, 10.60, 1.20, 4.00, 10.64, 2.10, M["Int_Wood_Walnut"])
    mb_f1.add_box(2.26, 10.58, 1.26, 3.94, 10.60, 2.04, M["Int_Corkboard"])
    for k in range(5):
        mb_f1.add_box(2.40 + k * 0.30, 10.565, 1.45 + 0.18 * (k % 2), 2.62 + k * 0.30, 10.58, 1.70 + 0.18 * (k % 2), M["Int_Paper_White"])
    for tu in (2.30, 5.20):
        mb_f1.add_cylinder(tu, 8.95, Z_F1, Z_F1 + 0.03, 0.28, 0.28, 16, M["Int_Steel_Painted"])
        mb_f1.add_cylinder(tu, 8.95, Z_F1 + 0.03, Z_F1 + 0.72, 0.04, 0.04, 12, M["Int_Chrome"])
        mb_f1.add_cylinder(tu, 8.95, Z_F1 + 0.72, Z_F1 + 0.76, 0.56, 0.56, 24, M["Int_Wood_Maple"])
        for ci in range(4):
            ang = ci * math.pi * 0.5 + 0.4
            cx = tu + 0.78 * math.cos(ang)
            cy = 8.95 + 0.78 * math.sin(ang)
            add_cafe_chair(mb_f1, cx, cy, Z_F1, ang + math.pi, M, shell_mat=M["Int_Wood_Ash"], pad_mat=M["Int_Fabric_Teal"])
        mb_f1.add_cylinder(tu, 8.95, Z_F1 + 0.76, Z_F1 + 0.78, 0.07, 0.07, 10, M["Int_Plastic_Dark"])

    # 6. Floor 1 NW Operations & Maintenance Bullpen (u=0.42..12.80, v=13.34..23.62)
    k_ws = 0
    for pod_u in (3.10, 8.80):
        mb_f1.add_box(pod_u - 0.03, 15.20, Z_F1, pod_u + 0.03, 21.80, Z_F1 + 1.38, M["Int_Fabric_Panel"])
        mb_f1.add_box(pod_u - 0.036, 15.20, Z_F1 + 1.38, pod_u + 0.036, 21.80, Z_F1 + 1.42, M["Int_Steel_Painted"])
        for row_v in (16.30, 18.50, 20.70):
            mb_f1.add_box(pod_u - 1.40, row_v - 1.10, Z_F1, pod_u - 0.04, row_v - 1.04, Z_F1 + 1.38, M["Int_Fabric_Panel"])
            mb_f1.add_box(pod_u + 0.04, row_v - 1.10, Z_F1, pod_u + 1.40, row_v - 1.04, Z_F1 + 1.38, M["Int_Fabric_Panel"])
            add_workstation(mb_f1, pod_u - 0.55, row_v, Z_F1, 0.0, M, scr[k_ws % 4], scr[(k_ws + 1) % 4],
                            wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Leather_Black"])
            add_desk_props(mb_f1, M, pod_u - 0.55, row_v, Z_F1 + 0.756, 0.0, k_ws)
            k_ws += 1
            add_workstation(mb_f1, pod_u + 0.55, row_v, Z_F1, math.pi, M, scr[(k_ws + 2) % 4], scr[(k_ws + 3) % 4],
                            wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Leather_Black"])
            add_desk_props(mb_f1, M, pod_u + 0.55, row_v, Z_F1 + 0.756, math.pi, k_ws)
            k_ws += 1
    add_hollow_bookcase(mb_f1, 2.20, 13.56, Z_F1, math.pi * 0.5, M, width=1.40, wood_mat=M["Int_Steel_Painted"])
    add_hollow_bookcase(mb_f1, 4.10, 13.56, Z_F1, math.pi * 0.5, M, width=1.40, wood_mat=M["Int_Steel_Painted"])
    # copier / print station against the east partition (north of the pods, clear of both doors)
    add_copier(mb_f1, M, 12.43, 21.00, Z_F1, math.pi)
    add_wall_art(mb_f1, M, 12.80, 22.60, Z_F1 + 1.60, -1.0, 0.0, 1.05, 0.70, 3)

    # 7. Building Deputy Office 100.07 (u=12.94..17.72, v=17.78..23.62)
    # Desk faces north: user at the south side, GUEST chairs on the far (north) side facing the desk
    add_workstation(mb_f1, 15.60, 21.30, Z_F1, math.pi * 0.5, M, M["Tex_SCADA_Alarms"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Wood_Walnut"], chair_mat=M["Int_Leather_Black"])
    add_desk_props(mb_f1, M, 15.60, 21.30, Z_F1 + 0.756, math.pi * 0.5, 1)
    add_ergonomic_chair(mb_f1, 15.10, 22.40, Z_F1, -math.pi * 0.5, M, seat_mat=M["Int_Fabric_Blue"])
    add_ergonomic_chair(mb_f1, 16.10, 22.40, Z_F1, -math.pi * 0.5, M, seat_mat=M["Int_Fabric_Blue"])
    add_hollow_bookcase(mb_f1, 13.18, 21.60, Z_F1, 0.0, M, width=1.50, wood_mat=M["Int_Wood_Walnut"])
    add_sculpted_planter(mb_f1, 17.22, 18.25, Z_F1, M)
    add_wall_art(mb_f1, M, 15.30, 17.78, Z_F1 + 1.60, 0.0, 1.0, 1.10, 0.72, 0)

    # ==========================================================================
    # F. FLOOR 2 ROOM FURNISHINGS
    # ==========================================================================
    # 1. BAS / SCADA Campus Utility Control & Monitoring Room (u=7.78..17.72, v=0.42..7.20)
    # 5-panel video wall on the north wall, each with a DIFFERENT telemetry graphic
    wall_mats = [M["Tex_SCADA_Alarms"], M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"], M["Tex_SCADA_Electric"], M["Tex_SCADA_Trend"]]
    for k, smat in enumerate(wall_mats):
        vu0 = 10.30 + k * 1.28
        vu1 = vu0 + 1.22
        mb_f2.add_box(vu0, 7.14, Z_F2 + 1.20, vu1, 7.20, Z_F2 + 2.32, M["Int_Plastic_Dark"])
        mb_f2.add_uv_panel((vu0 + 0.04, 7.130, Z_F2 + 1.24), (vu1 - 0.04, 7.130, Z_F2 + 1.24),
                           (vu1 - 0.04, 7.130, Z_F2 + 2.28), (vu0 + 0.04, 7.130, Z_F2 + 2.28), smat)
    # Dual-operator angled SCADA consoles facing the video wall, each with distinct screens
    add_workstation(mb_f2, 11.75, 4.10, Z_F2, math.pi * 0.5 - 0.12, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Alarms"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    add_workstation(mb_f2, 13.70, 3.90, Z_F2, math.pi * 0.5, M, M["Tex_SCADA_Electric"], M["Tex_SCADA_Map"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    add_workstation(mb_f2, 15.65, 4.10, Z_F2, math.pi * 0.5 + 0.12, M, M["Tex_SCADA_Alarms"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    # Engineering binder bookcase relocated clear of the server-room door (door spans v=3.85..4.80)
    add_hollow_bookcase(mb_f2, 8.05, 6.45, Z_F2, 0.0, M, width=1.20, wood_mat=M["Int_Steel_Painted"])
    # Wall clock + shift-handover whiteboard on the west partition
    mb_f2.add_box(7.80, 1.20, Z_F2 + 1.30, 7.835, 3.20, Z_F2 + 2.30, M["Int_Whiteboard"])
    mb_f2.add_box(7.80, 1.20, Z_F2 + 1.26, 7.86, 3.20, Z_F2 + 1.30, M["Int_Stainless"])

    # 2. Utilities Engineering Open Workstation Studio (u=0.42..7.64, v=11.58..23.62): 4 west + 4 east CAD desks
    k_cad = 0
    for rv in (13.40, 16.40, 19.40, 22.10):
        add_workstation(mb_f2, 1.85, rv, Z_F2, math.pi, M, scr[k_cad % 4], scr[(k_cad + 1) % 4],
                        wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
        add_desk_props(mb_f2, M, 1.85, rv, Z_F2 + 0.756, math.pi, k_cad)
        k_cad += 1
    for rv in (12.75, 17.00, 19.20, 21.40):
        add_workstation(mb_f2, 6.15, rv, Z_F2, 0.0, M, scr[(k_cad + 2) % 4], scr[(k_cad + 3) % 4],
                        wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
        add_desk_props(mb_f2, M, 6.15, rv, Z_F2 + 0.756, 0.0, k_cad)
        k_cad += 1
    # acoustic dividers between neighbouring desks
    for dv in (14.90, 17.90, 20.75):
        mb_f2.add_box(1.05, dv - 0.02, Z_F2, 2.55, dv + 0.02, Z_F2 + 1.30, M["Int_Fabric_Panel"])
        mb_f2.add_box(1.05, dv - 0.026, Z_F2 + 1.30, 2.55, dv + 0.026, Z_F2 + 1.34, M["Int_Steel_Painted"])
    for dv in (14.88, 18.10, 20.30):
        mb_f2.add_box(5.60, dv - 0.02, Z_F2, 6.80, dv + 0.02, Z_F2 + 1.30, M["Int_Fabric_Panel"])
        mb_f2.add_box(5.60, dv - 0.026, Z_F2 + 1.30, 6.80, dv + 0.026, Z_F2 + 1.34, M["Int_Steel_Painted"])
    # Central layout / blueprint review table with a printed plan set (textured) and rolled tubes
    mb_f2.add_box(3.55, 14.80, Z_F2 + 0.88, 4.65, 18.20, Z_F2 + 0.93, M["Int_Wood_Maple"])
    for lu in (3.64, 4.56):
        for lv in (14.90, 16.50, 18.10):
            mb_f2.add_cylinder(lu, lv, Z_F2, Z_F2 + 0.88, 0.024, 0.024, 10, M["Int_Steel_Painted"])
    mb_f2.add_box(3.68, 15.55, Z_F2 + 0.93, 4.52, 17.45, Z_F2 + 0.942, M["Int_Paper_White"])
    mb_f2.add_uv_panel((3.70, 15.57, Z_F2 + 0.952), (4.50, 15.57, Z_F2 + 0.952), (4.50, 17.43, Z_F2 + 0.952), (3.70, 17.43, Z_F2 + 0.952), M["Tex_Blueprint"])
    mb_f2.add_horiz_cyl((3.78, 15.05, Z_F2 + 0.96), (4.42, 15.05, Z_F2 + 0.96), 0.028, 12, M["Int_Paper_White"])
    mb_f2.add_horiz_cyl((3.78, 18.00, Z_F2 + 0.96), (4.42, 18.00, Z_F2 + 0.96), 0.024, 12, M["Int_Roll_Paper"])
    add_wall_art(mb_f2, M, 7.64, 22.90, Z_F2 + 1.70, -1.0, 0.0, 1.05, 0.70, 5)

    # 3. Plan / Blueprint Archive & Large-Format Plotter Room (u=0.42..7.64, v=5.38..11.44)
    # Three steel flat-file plan chests on the south wall (centre one has a drawer pulled out)
    for fu, op in ((1.20, -1), (2.50, 1), (3.80, -1)):
        add_flat_file(mb_f2, M, fu, 5.81, Z_F2, math.pi * 0.5, width=1.25, depth=0.85, open_idx=op)
    # roll plotter on the EAST wall, >1.0 m clear of every flat file and clear of both windows
    add_roll_plotter(mb_f2, M, 7.32, 7.20, Z_F2, math.pi)
    # drafting table + stool facing the west daylight
    add_drafting_table(mb_f2, M, 3.00, 8.80, Z_F2, 0.0)
    # Tall open archive bookcases along the north wall
    add_hollow_bookcase(mb_f2, 2.40, 11.18, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Steel_Painted"])
    add_hollow_bookcase(mb_f2, 4.60, 11.18, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Steel_Painted"])
    # plan-tube rack beside the door
    for k in range(6):
        mb_f2.add_cylinder(6.30 + (k % 3) * 0.14, 10.90 - (k // 3) * 0.14, Z_F2, Z_F2 + 0.90, 0.045, 0.045, 10, M["Int_Roll_Paper"])

    # 4. Mechanical / Electrical / BAS Server Room (u=0.42..7.64, v=0.42..5.24)
    # Row of four 42U racks along the north wall (front faces south), clear of all windows
    for k, ru in enumerate((1.00, 1.65, 2.30, 2.95)):
        add_server_rack(mb_f2, M, ru, 4.79, Z_F2, -math.pi * 0.5, variant=k)
    # Three switchgear sections on the east wall (fronts face west), clear of the door (v=3.85..4.80)
    for sv in (1.00, 1.80, 2.60):
        add_switchgear(mb_f2, M, 7.39, sv, Z_F2, math.pi)
    # HVAC supply duct: floor-to-ceiling riser in the north-east corner + horizontal run over the racks (galvanized, banded)
    mb_f2.add_box(5.40, 4.50, Z_F2, 6.20, 5.22, Z_C2 - 0.015, M["Int_Duct_Galv"])
    mb_f2.add_box(0.60, 4.62, Z_F2 + 2.45, 5.40, 5.22, Z_C2 - 0.015, M["Int_Duct_Galv"])
    for bu in (1.5, 2.9, 4.3):
        mb_f2.add_box(bu, 4.60, Z_F2 + 2.43, bu + 0.05, 5.23, Z_C2 - 0.008, M["Int_Steel_Painted"])
    # Fire extinguisher on a wall bracket beside the door + sign
    mb_f2.add_box(7.585, 3.32, Z_F2 + 0.90, 7.64, 3.48, Z_F2 + 0.96, M["Int_Steel_Painted"])
    mb_f2.add_cylinder(7.50, 3.40, Z_F2 + 0.70, Z_F2 + 1.25, 0.075, 0.075, 14, M["Int_Safety_Red"])
    mb_f2.add_box(7.62, 3.20, Z_F2 + 1.62, 7.64, 3.60, Z_F2 + 1.92, M["Int_Safety_Red"])

    # 5. Director of Utilities Engineering Office (u=10.18..17.72, v=17.78..23.62)
    add_workstation(mb_f2, 15.20, 21.30, Z_F2, math.pi * 0.5, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"],
                    wood_mat=M["Int_Wood_Walnut"], chair_mat=M["Int_Leather_Black"])
    add_desk_props(mb_f2, M, 15.20, 21.30, Z_F2 + 0.756, math.pi * 0.5, 0)
    add_ergonomic_chair(mb_f2, 14.50, 22.35, Z_F2, -math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
    add_ergonomic_chair(mb_f2, 15.90, 22.35, Z_F2, -math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
    mb_f2.add_cylinder(12.20, 20.80, Z_F2, Z_F2 + 0.03, 0.30, 0.30, 16, M["Int_Steel_Painted"])
    mb_f2.add_cylinder(12.20, 20.80, Z_F2 + 0.03, Z_F2 + 0.72, 0.045, 0.045, 12, M["Int_Chrome"])
    mb_f2.add_cylinder(12.20, 20.80, Z_F2 + 0.72, Z_F2 + 0.76, 0.62, 0.62, 24, M["Int_Wood_Walnut"])
    for ci in range(4):
        ang = ci * math.pi * 0.5 + 0.35
        add_ergonomic_chair(mb_f2, 12.20 + 0.88 * math.cos(ang), 20.80 + 0.88 * math.sin(ang),
                            Z_F2, ang + math.pi, M, seat_mat=M["Int_Leather_Black"])
    add_hollow_bookcase(mb_f2, 13.80, 18.04, Z_F2, math.pi * 0.5, M, width=1.80, wood_mat=M["Int_Wood_Walnut"])
    add_hollow_bookcase(mb_f2, 15.80, 18.04, Z_F2, math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Wood_Walnut"])
    add_sculpted_planter(mb_f2, 17.20, 18.30, Z_F2, M)
    # credenza along the west wall with lamp and framed prints above
    mb_f2.add_box(10.22, 21.30, Z_F2 + 0.10, 10.72, 22.90, Z_F2 + 0.75, M["Int_Wood_Walnut"])
    mb_f2.add_box(10.22, 21.30, Z_F2, 10.66, 22.90, Z_F2 + 0.10, M["Int_Plastic_Dark"])
    mb_f2.add_box(10.20, 21.28, Z_F2 + 0.75, 10.74, 22.92, Z_F2 + 0.79, M["Int_Counter_Granite"])
    for k in range(3):
        v0 = 21.31 + k * 0.53
        mb_f2.add_box(10.72, v0, Z_F2 + 0.12, 10.735, v0 + 0.51, Z_F2 + 0.73, M["Int_Wood_Maple"])
        mb_f2.add_box(10.735, v0 + 0.20, Z_F2 + 0.62, 10.765, v0 + 0.31, Z_F2 + 0.65, M["Int_Stainless"])
    mb_f2.add_cylinder(10.45, 22.60, Z_F2 + 0.79, Z_F2 + 0.81, 0.08, 0.08, 14, M["Int_Chrome"])
    mb_f2.add_cylinder(10.45, 22.60, Z_F2 + 0.81, Z_F2 + 1.20, 0.012, 0.012, 8, M["Int_Chrome"])
    mb_f2.add_cylinder(10.45, 22.60, Z_F2 + 1.20, Z_F2 + 1.38, 0.05, 0.11, 14, M["Int_Trim_White"])
    mb_f2.add_box(10.40, 21.55, Z_F2 + 0.79, 10.46, 21.80, Z_F2 + 1.00, M["Int_Wood_Walnut"])
    add_wall_art(mb_f2, M, 10.18, 22.10, Z_F2 + 1.75, 1.0, 0.0, 1.30, 0.85, 6)

    # 6. Senior Project Engineer Office (u=10.18..17.72, v=7.34..13.20)
    # Desk: user west side, two GUEST chairs on the east (far) side facing the desk
    add_workstation(mb_f2, 15.10, 10.20, Z_F2, 0.0, M, M["Tex_SCADA_Electric"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
    add_desk_props(mb_f2, M, 15.10, 10.20, Z_F2 + 0.756, 0.0, 1)
    add_ergonomic_chair(mb_f2, 16.12, 9.65, Z_F2, math.pi, M, seat_mat=M["Int_Fabric_Blue"])
    add_ergonomic_chair(mb_f2, 16.12, 10.75, Z_F2, math.pi, M, seat_mat=M["Int_Fabric_Blue"])
    add_hollow_bookcase(mb_f2, 13.80, 12.96, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Wood_Maple"])
    mb_f2.add_box(12.20, 7.40, Z_F2 + 1.15, 15.20, 7.44, Z_F2 + 2.35, M["Int_Whiteboard"])
    mb_f2.add_box(12.20, 7.40, Z_F2 + 1.11, 15.20, 7.48, Z_F2 + 1.15, M["Int_Stainless"])
    add_sculpted_planter(mb_f2, 17.20, 7.80, Z_F2, M)
    # small round project-review table with 3 chairs in the south-west corner
    mb_f2.add_cylinder(11.90, 8.60, Z_F2, Z_F2 + 0.03, 0.28, 0.28, 16, M["Int_Steel_Painted"])
    mb_f2.add_cylinder(11.90, 8.60, Z_F2 + 0.03, Z_F2 + 0.72, 0.04, 0.04, 12, M["Int_Chrome"])
    mb_f2.add_cylinder(11.90, 8.60, Z_F2 + 0.72, Z_F2 + 0.76, 0.55, 0.55, 24, M["Int_Wood_Maple"])
    for ci in range(3):
        ang = ci * 2.0 * math.pi / 3.0 + 0.9
        add_ergonomic_chair(mb_f2, 11.90 + 0.80 * math.cos(ang), 8.60 + 0.80 * math.sin(ang),
                            Z_F2, ang + math.pi, M, seat_mat=M["Int_Fabric_Blue"])
    add_wall_art(mb_f2, M, 10.18, 11.95, Z_F2 + 1.70, 1.0, 0.0, 1.00, 0.70, 4)

    # Build all interior meshes
    for mb in (mb_slab, mb_wall, mb_trim, mb_glass, mb_stair, mb_c1, mb_c2, mb_f1, mb_f2):
        mb.build(coll, root)


# ==============================================================================
# 10. MAIN ENTRYPOINT — PURGE ALL FONTS/CURVES/CAMERAS/ORPHANS & SAVE .BLEND
# ==============================================================================
# ==============================================================================
# 10. Z-FIGHT / COPLANAR-OVERLAP RESOLUTION PASS
#     Any two same-facing, near-parallel faces that overlap in projection and lie within 6 mm of each other
#     z-fight in renders.  After all meshes are built, the outer (or, if exactly coplanar, the smaller) face
#     of each such pair is pushed outward along its normal until the pair is separated by >= 7.2 mm.
# ==============================================================================
def _cr_poly_area(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def _cr_ccw(t):
    (x1, y1), (x2, y2), (x3, y3) = t
    return [t[0], t[2], t[1]] if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) < 0 else list(t)


def _cr_clip(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]; bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        inp = out; out = []
        sx, sy = inp[-1]
        s_in = (ex * (sy - ay) - ey * (sx - ax)) >= -1e-9
        for px, py in inp:
            p_in = (ex * (py - ay) - ey * (px - ax)) >= -1e-9
            dx, dy = px - sx, py - sy
            denom = ex * dy - ey * dx
            if p_in:
                if not s_in and abs(denom) > 1e-12:
                    t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                    out.append((ax + t * ex, ay + t * ey))
                out.append((px, py))
            elif s_in and abs(denom) > 1e-12:
                t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                out.append((ax + t * ex, ay + t * ey))
            sx, sy, s_in = px, py, p_in
    return out


def _cr_overlap(t1, t2):
    if max(p[0] for p in t1) <= min(p[0] for p in t2) + 1e-6 or max(p[0] for p in t2) <= min(p[0] for p in t1) + 1e-6:
        return 0.0
    if max(p[1] for p in t1) <= min(p[1] for p in t2) + 1e-6 or max(p[1] for p in t2) <= min(p[1] for p in t1) + 1e-6:
        return 0.0
    return _cr_poly_area(_cr_clip(_cr_ccw(t1), _cr_ccw(t2)))


def _cr_basis(n):
    if abs(n.z) < 0.9:
        u = Vector((-n.y, n.x, 0.0)).normalized()
    else:
        u = Vector((1.0, 0.0, 0.0)); u = (u - n * u.dot(n)).normalized()
    return u, n.cross(u).normalized()


_SNAP_AXES = None
def _snap_normal(n):
    """Snap a unit normal to the exact building-frame axis direction (rotated by THETA) when within ~1.8 deg;
    makes plane-distance bucketing exact for axis-aligned faces (rep-normal tilt would otherwise hide pairs)."""
    global _SNAP_AXES
    if _SNAP_AXES is None:
        _SNAP_AXES = []
        import math as _m
        from mathutils import Vector as _V
        c, s = _m.cos(_m.radians(0.3147)), _m.sin(_m.radians(0.3147))
        for ax, ay, az in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            _SNAP_AXES.append(_V((c * ax - s * ay, s * ax + c * ay, az)))
    for a in _SNAP_AXES:
        if a.dot(n) > 0.9995:
            return a
    return n


def _cr_find_pairs(thresh: float):
    tris = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me = o.data
        mw = o.matrix_world
        wv = [mw @ v.co for v in me.vertices]
        me.calc_loop_triangles()
        mats = [m.name if m else "" for m in me.materials]
        for lt in me.loop_triangles:
            a, b, c = (wv[i] for i in lt.vertices)
            cr = (b - a).cross(c - a)
            if cr.length < 2e-7:
                continue
            tris.append((o.name, lt.polygon_index, mats[lt.material_index] if lt.material_index < len(mats) else "",
                         cr.normalized(), a, b, c, (a + b + c) / 3.0))
    clusters = []
    for idx, tr in enumerate(tris):
        for cl in clusters:
            if cl[0].dot(tr[3]) > 0.9995:
                cl[1].append(idx); break
        else:
            clusters.append([_snap_normal(tr[3]), [idx]])
    pairs = []
    for rep_n, idxs in clusters:
        if len(idxs) < 2:
            continue
        tu, tv = _cr_basis(rep_n)
        items = []
        for idx in idxs:
            tr = tris[idx]
            p = [(tu.dot(q), tv.dot(q)) for q in (tr[4], tr[5], tr[6])]
            items.append((rep_n.dot(tr[7]), idx, p, min(x for x, _ in p), max(x for x, _ in p),
                          min(y for _, y in p), max(y for _, y in p)))
        items.sort(key=lambda x: x[0])
        for i in range(len(items)):
            di, ii, ti, ax0, ax1, ay0, ay1 = items[i]
            for j in range(i + 1, len(items)):
                dj, jj, tj, bx0, bx1, by0, by1 = items[j]
                if dj - di > thresh:
                    break
                if ax1 <= bx0 + 1e-5 or bx1 <= ax0 + 1e-5 or ay1 <= by0 + 1e-5 or by1 <= ay0 + 1e-5:
                    continue
                trI, trJ = tris[ii], tris[jj]
                if trI[0] == trJ[0] and trI[1] == trJ[1]:
                    continue
                nI, cI = trI[3], trI[7]
                if max(abs(nI.dot(trJ[k] - cI)) for k in (4, 5, 6)) > thresh + 0.0005:
                    continue
                if _cr_overlap(ti, tj) > 1e-5:
                    pairs.append((trI[0], trI[1], trJ[0], trJ[1], dj - di, rep_n))
    return pairs


def _cr_movable(name: str) -> bool:
    return any(k in name for k in ("Furniture", "Stairwell", "Exterior_Trim_Frames", "Roofs_And_HVAC"))


def resolve_coplanar_overlaps(max_rounds: int = 14, thresh: float = 0.006, new_sep: float = 0.0072):
    for rnd in range(max_rounds):
        pairs = _cr_find_pairs(thresh)
        if not pairs:
            print(f"COPLANAR RESOLVE: clean after {rnd} round(s)")
            return
        if rnd == 0 or rnd == max_rounds - 1:
            import collections
            cnt = collections.Counter((p[0], p[2]) for p in pairs)
            print("COPLANAR DIAG round", rnd, dict(cnt))
            for p in pairs[:400:20]:
                c = bpy.data.objects[p[0]].data.polygons[p[1]].center
                print("   DIAG", p[0], p[2], round(p[4], 4), [round(x, 2) for x in c])
        moved_verts = set()
        n_moved = 0
        for oi, pi, oj, pj, sep, n_w in sorted(pairs, key=lambda p: -p[4]):
            Oi, Oj = bpy.data.objects[oi], bpy.data.objects[oj]
            pol_i, pol_j = Oi.data.polygons[pi], Oj.data.polygons[pj]
            mov_i, mov_j = _cr_movable(oi), _cr_movable(oj)
            if not (mov_i or mov_j):
                continue
            if sep < 1e-4:
                if mov_i and mov_j:
                    tgt_o, tgt_p = (Oj, pol_j) if pol_j.area <= pol_i.area else (Oi, pol_i)
                else:
                    tgt_o, tgt_p = (Oi, pol_i) if mov_i else (Oj, pol_j)
                shift = new_sep
            elif mov_j:
                tgt_o, tgt_p = Oj, pol_j
                shift = new_sep - sep
            else:
                tgt_o, tgt_p = Oi, pol_i       # inner face of a fixed architectural outer face: pull it back
                shift = -(new_sep - sep)
            keys = [(tgt_o.name, v) for v in tgt_p.vertices]
            if any(k in moved_verts for k in keys):
                continue
            rot = tgt_o.matrix_world.to_3x3()
            d_loc = rot.inverted() @ (n_w * shift)
            for v in tgt_p.vertices:
                tgt_o.data.vertices[v].co += d_loc
            moved_verts.update(keys)
            n_moved += 1
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.data.update()
        print(f"COPLANAR RESOLVE round {rnd}: {len(pairs)} tri pairs, moved {n_moved} faces")
    print("COPLANAR RESOLVE: max rounds reached; remaining pairs:", len(_cr_find_pairs(thresh)))
    for p in _cr_find_pairs(thresh):
        c = bpy.data.objects[p[0]].data.polygons[p[1]].center
        print("   REMAIN", p[0], p[2], round(p[4], 4), [round(x, 2) for x in c])


def main():
    sc, coll, root = reset_scene()
    M = make_materials()
    build_exterior_shell_and_roof(M, coll, root)
    build_slabs_ceilings_and_interiors(M, coll, root)
    resolve_coplanar_overlaps()

    # Strictly purge any leftover font/curve/camera/world/orphan datablocks
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt, do_unlink=True)
    for crv in list(bpy.data.curves):
        bpy.data.curves.remove(crv, do_unlink=True)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # Verify asset world bounds & print summary
    xs, ys, zs = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"BUILT {ASSET_ID}: objs={len(bpy.data.objects)}, meshes={sum(1 for o in bpy.data.objects if o.type=='MESH')}, "
          f"lights={sum(1 for o in bpy.data.objects if o.type=='LIGHT')}, fonts={len(bpy.data.fonts)}")
    print(f"WORLD BOUNDS: X=[{min(xs):.4f}, {max(xs):.4f}], Y=[{min(ys):.4f}, {max(ys):.4f}], Z=[{min(zs):.4f}, {max(zs):.4f}]")

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"SAVED: {BLEND_OUT}")

if __name__ == "__main__":
    main()
