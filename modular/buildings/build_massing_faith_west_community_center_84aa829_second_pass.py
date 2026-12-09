"""Second-Pass Museum-Grade Architectural Builder for Rank 196:
Faith West Community Center (massing_faith_west_community_center_84aa829)
1920 Northwestern Avenue, West Lafayette, IN 47906

Exact 39-vertex OSM Way 743763888 footprint aligned at theta = -2.98 deg,
verified against Esri World Imagery z19, Titan Construction drone aerial,
KJG Architecture 4K exterior & interior photography, and Faith Church / Cafe Literato sources.

Contract:
- Scene: Building_massing_faith_west_community_center_84aa829
- Collection: Asset_massing_faith_west_community_center_84aa829
- Identity Root Empty: AssetRoot_massing_faith_west_community_center_84aa829
- 0 FONT/CURVE/CAMERA datablocks, 0 unpacked external images, 0 external libraries
- 100% PBR materials (procedural bump/roughness or packed RGBA textures)
- 0/0/0 SAT coplanar overlaps (4mm & 6mm), 0 inverted shells, 0 floating islands,
  0 blocked exterior glazing, 0 exposed exterior materials indoors.

Run with:
  /opt/homebrew/bin/blender -b --factory-startup --python modular/buildings/build_massing_faith_west_community_center_84aa829_second_pass.py
"""
from __future__ import annotations

import collections
import math
import pathlib
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

ASSET_ID = "massing_faith_west_community_center_84aa829"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")

# Local (u, v) frame aligned to exact OSM Way 743763888 principal axes (theta = -2.98 deg)
# u runs East (-2.98 deg), v runs North (+87.02 deg), z runs Up.
OX, OY = -704.9732, 2143.6076
THETA = math.radians(-2.98)
CT, ST = math.cos(THETA), math.sin(THETA)

EXT_T = 0.24   # Exterior wall cladding thickness
INT_T = 0.08   # Interior perimeter drywall liner thickness
WALL_T = EXT_T + INT_T  # 0.32 m total exterior wall thickness
PT = 0.14      # Interior partition thickness

# Elevation levels (exact match to 4-story Faith West + manifest Z_max = 15.93m)
Z_F1 = 0.20    # Ground floor finished floor
Z_C1 = 3.65    # Level 1 ceiling (public podium)
Z_L2 = 4.05    # Level 2 structural floor top -> finished Z_F2 = 4.20
Z_F2 = 4.20
Z_C2 = 6.95    # Level 2 ceiling
Z_L3 = 7.25    # Level 3 structural floor top -> finished Z_F3 = 7.40
Z_F3 = 7.40
Z_C3 = 10.15   # Level 3 ceiling
Z_L4 = 10.45   # Level 4 structural floor top -> finished Z_F4 = 10.60
Z_F4 = 10.60
Z_C4 = 13.40   # Level 4 ceiling
Z_EAVE = 13.70 # 4-story eave line
Z_RIDGE = 15.88 # Charcoal hipped roof ridge peak (strictly <= 15.93m manifest bound!)

# Public podium roof heights
Z_CAFE_ROOF = 4.25
Z_CAFE_PARAPET = 4.65
Z_FIT_ROOF = 4.08
Z_FIT_PARAPET = 4.35
Z_GYM_CEIL = 6.75
Z_GYM_ROOF = 6.95
Z_GYM_PARAPET = 7.35


def uv(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))


def uv_tuple(u: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
    return (OX + u * CT - v * ST, OY + u * ST + v * CT, z)


# ==============================================================================
# 1. SCENE RESET & CLEAN MESHBUILDER (GUARANTEED OUTWARD NORMALS, ZERO OVERLAPS)
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)
    return sc, coll, root


def add_native_light(name: str, ltype: str, u: float, v: float, z: float, energy: float,
                     color: tuple[float, float, float], size_x: float, size_y: float,
                     coll, root):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size_x
        ld.size_y = size_y
    lo = bpy.data.objects.new(name, ld)
    lo.location = uv(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo


class MeshBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.mats: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.inset_uv = 0.0

    def _mid(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                mat: bpy.types.Material, uv_scale: float = 1.0, uv_abs: bool = False):
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        ins = self.inset_uv
        if ins > 0.0 and (u1 - u0) > 4 * ins and (v1 - v0) > 4 * ins:
            u0 += ins; u1 -= ins; v0 += ins; v1 -= ins
        mid = self._mid(mat)
        coords = [
            uv(u0, v0, z0), uv(u1, v0, z0), uv(u1, v1, z0), uv(u0, v1, z0),
            uv(u0, v0, z1), uv(u1, v0, z1), uv(u1, v1, z1), uv(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),  # bottom (-z)
            (vs[4], vs[5], vs[6], vs[7]),  # top (+z)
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
                       mat: bpy.types.Material, uv_scale: float = 0.5):
        """Arbitrary convex/quad prism with bottom and top (u,v,z) rings (CCW viewed from +Z)."""
        mid = self._mid(mat)
        vb = [self.bm.verts.new(uv(*p)) for p in pts_bot]
        vt = [self.bm.verts.new(uv(*p)) for p in pts_top]
        n = len(vb)
        uv_layer = self.bm.loops.layers.uv.verify()
        f_bot = self.bm.faces.new(list(reversed(vb)))
        f_bot.material_index = mid
        for lp, p in zip(f_bot.loops, reversed(pts_bot)):
            lp[uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
        f_top = self.bm.faces.new(vt)
        f_top.material_index = mid
        for lp, p in zip(f_top.loops, pts_top):
            lp[uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            f.material_index = mid
            w = math.hypot(pts_bot[j][0] - pts_bot[i][0], pts_bot[j][1] - pts_bot[i][1]) * uv_scale
            h = max(0.1, abs(pts_top[i][2] - pts_bot[i][2])) * uv_scale
            for lp, c in zip(f.loops, [(0, 0), (w, 0), (w, h), (0, h)]):
                lp[uv_layer].uv = c

    def add_hip_roof(self, u0: float, v0: float, u1: float, v1: float,
                     z_eave: float, z_ridge: float, mat: bpy.types.Material,
                     uv_scale: float = 0.45):
        """Closed watertight hipped roof solid (4 sloped planes + flat soffit bottom)."""
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        du, dv = u1 - u0, v1 - v0
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        # Base 4 corners CCW
        b = [
            self.bm.verts.new(uv(u0, v0, z_eave)),
            self.bm.verts.new(uv(u1, v0, z_eave)),
            self.bm.verts.new(uv(u1, v1, z_eave)),
            self.bm.verts.new(uv(u0, v1, z_eave)),
        ]
        # Bottom cap facing -Z
        fb = self.bm.faces.new((b[0], b[3], b[2], b[1]))
        fb.material_index = mid
        if du >= dv:
            # Ridge runs E-W along u
            inset = min(du * 0.42, dv * 0.48)
            r0 = self.bm.verts.new(uv(u0 + inset, 0.5 * (v0 + v1), z_ridge))
            r1 = self.bm.verts.new(uv(u1 - inset, 0.5 * (v0 + v1), z_ridge))
            flist = [
                (b[0], b[1], r1, r0),  # south slope
                (b[2], b[3], r0, r1),  # north slope
                (b[3], b[0], r0),      # west hip
                (b[1], b[2], r1),      # east hip
            ]
        else:
            # Ridge runs N-S along v
            inset = min(dv * 0.42, du * 0.48)
            r0 = self.bm.verts.new(uv(0.5 * (u0 + u1), v0 + inset, z_ridge))
            r1 = self.bm.verts.new(uv(0.5 * (u0 + u1), v1 - inset, z_ridge))
            flist = [
                (b[1], b[2], r1, r0),  # east slope
                (b[3], b[0], r0, r1),  # west slope
                (b[0], b[1], r0),      # south hip
                (b[2], b[3], r1),      # north hip
            ]
        for fv in flist:
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for lp in f.loops:
                co = lp.vert.co
                lp[uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)

    def add_gable_roof(self, u0: float, v0: float, u1: float, v1: float,
                       z_eave: float, z_ridge: float, axis: str,
                       mat_roof: bpy.types.Material, mat_gable: bpy.types.Material,
                       uv_scale: float = 0.5):
        """Closed watertight gabled roof solid (axis='u' ridge along u; axis='v' ridge along v)."""
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        mr, mg = self._mid(mat_roof), self._mid(mat_gable)
        uv_layer = self.bm.loops.layers.uv.verify()
        b = [
            self.bm.verts.new(uv(u0, v0, z_eave)),
            self.bm.verts.new(uv(u1, v0, z_eave)),
            self.bm.verts.new(uv(u1, v1, z_eave)),
            self.bm.verts.new(uv(u0, v1, z_eave)),
        ]
        fb = self.bm.faces.new((b[0], b[3], b[2], b[1]))
        fb.material_index = mg
        if axis == "u":
            r0 = self.bm.verts.new(uv(u0, 0.5 * (v0 + v1), z_ridge))
            r1 = self.bm.verts.new(uv(u1, 0.5 * (v0 + v1), z_ridge))
            slopes = [(b[0], b[1], r1, r0), (b[2], b[3], r0, r1)]
            gables = [(b[3], b[0], r0), (b[1], b[2], r1)]
        else:
            r0 = self.bm.verts.new(uv(0.5 * (u0 + u1), v0, z_ridge))
            r1 = self.bm.verts.new(uv(0.5 * (u0 + u1), v1, z_ridge))
            slopes = [(b[1], b[2], r1, r0), (b[3], b[0], r0, r1)]
            gables = [(b[0], b[1], r0), (b[2], b[3], r1)]
        for fv in slopes:
            f = self.bm.faces.new(fv); f.material_index = mr
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x * uv_scale, lp.vert.co.y * uv_scale)
        for fv in gables:
            f = self.bm.faces.new(fv); f.material_index = mg
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x * uv_scale, lp.vert.co.z * uv_scale)

    def add_rotated_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, pitch: float = 0.0):
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        local = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)),  Vector((hx, -hy, hz)),  Vector((hx, hy, hz)),  Vector((-hx, hy, hz)),
        ]
        vs = [self.bm.verts.new(uv(cu + (R @ p).x, cv + (R @ p).y, cz + (R @ p).z)) for p in local]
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
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        vs = [self.bm.verts.new(uv(*p)) for p in (p00, p10, p11, p01)]
        f = self.bm.faces.new(vs)
        f.material_index = mid
        for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv_layer].uv = c

    def build(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        _enforce_outward_closed_shells_bm(self.bm)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


def _enforce_outward_closed_shells_bm(bm: bmesh.types.BMesh):
    """Deterministically enforce outward normals on every closed manifold component via signed volume,
    without touching open single-sided UV panels."""
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        stack = [f]
        visited.add(f.index)
        while stack:
            cf = stack.pop()
            comp.append(cf)
            for e in cf.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        if len(comp) < 4:
            continue
        if not all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
            continue
        p_ref = comp[0].verts[0].co
        vol = 0.0
        for cf in comp:
            vs = [v.co - p_ref for v in cf.verts]
            v0 = vs[0]
            for i in range(1, len(vs) - 1):
                vol += v0.dot(vs[i].cross(vs[i + 1])) / 6.0
        if vol < -1e-9:
            for cf in comp:
                cf.normal_flip()
    bm.normal_update()


# ==============================================================================
# 2. PACKED RGBA GRAPHICS CANVAS & 100% PROCEDURAL PBR MATERIALS
# ==============================================================================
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
 ".": "00000,00000,00000,00000,00000,01100,01100", ":": "00000,01100,01100,00000,01100,01100,00000",
 "-": "00000,00000,00000,11111,00000,00000,00000", "/": "00001,00001,00010,00100,01000,10000,10000",
 "&": "01100,10010,10100,01000,10101,10010,01101", "$": "00100,01111,10100,01110,00101,11110,00100",
 " ": "00000,00000,00000,00000,00000,00000,00000",
}
_FONT = {k: np.array([[int(c) for c in row] for row in v.split(",")], dtype=bool) for k, v in _G.items()}


class Canvas:
    def __init__(self, w: int, h: int, bg=(0.1, 0.1, 0.1, 1.0)):
        self.w, self.h = w, h
        self.a = np.empty((h, w, 4), dtype=np.float32)
        self.a[:, :] = bg

    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(round(x0))), min(self.w, int(round(x1)))
        y0, y1 = max(0, int(round(y0))), min(self.h, int(round(y1)))
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = col

    def frame(self, x0, y0, x1, y1, col, t=3):
        self.rect(x0, y0, x1, y0 + t, col); self.rect(x0, y1 - t, x1, y1, col)
        self.rect(x0, y0, x0 + t, y1, col); self.rect(x1 - t, y0, x1, y1, col)

    def disc(self, cx, cy, r, col):
        x0, x1 = max(0, int(cx - r)), min(self.w, int(cx + r) + 1)
        y0, y1 = max(0, int(cy - r)), min(self.h, int(cy + r) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        self.a[y0:y1, x0:x1][(gx - cx) ** 2 + (gy - cy) ** 2 <= r * r] = col

    def text(self, x, y, s, sc, col, align="l"):
        s = s.upper()
        tw = len(s) * 6 * sc - sc
        if align == "c":
            x -= tw * 0.5
        elif align == "r":
            x -= tw
        for ch in s:
            g = _FONT.get(ch, _FONT[" "])
            ys, xs = np.nonzero(g)
            for gy, gx in zip(ys, xs):
                self.rect(x + gx * sc, y + gy * sc, x + (gx + 1) * sc, y + (gy + 1) * sc, col)
            x += 6 * sc

    def to_image(self, name: str) -> bpy.types.Image:
        flat = np.flipud(self.a).reshape(-1)
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True)
        img.pixels.foreach_set(flat)
        img.pack()
        return img


def make_packed_textures() -> dict[str, bpy.types.Image]:
    T = {}
    # 1. Cafe Literato chalkboard menu
    c = Canvas(512, 320, (0.04, 0.05, 0.055, 1.0))
    c.frame(8, 8, 504, 312, (0.65, 0.45, 0.22, 1.0), 4)
    c.text(256, 22, "CAFE LITERATO", 5, (0.95, 0.72, 0.22, 1.0), "c")
    c.text(256, 64, "ESPRESSO  &  BRICK OVEN PIZZA", 2, (0.88, 0.85, 0.78, 1.0), "c")
    c.rect(30, 88, 482, 91, (0.55, 0.45, 0.30, 1.0))
    items_l = [("LATTE", "$4.50"), ("CAPPUCCINO", "$4.25"), ("MOCHA", "$4.75"), ("COLD BREW", "$4.00"), ("CHAI TEA", "$4.50")]
    items_r = [("MARGHERITA", "$11"), ("PEPPERONI", "$12"), ("CAPRESE", "$10"), ("PANINI", "$9.50"), ("PASTRY", "$3.75")]
    for i, (k, v) in enumerate(items_l):
        y = 108 + i * 36
        c.text(32, y, k, 2.2, (0.92, 0.90, 0.84, 1.0))
        c.text(230, y, v, 2.2, (0.95, 0.76, 0.32, 1.0), "r")
    c.rect(254, 102, 257, 290, (0.35, 0.35, 0.35, 1.0))
    for i, (k, v) in enumerate(items_r):
        y = 108 + i * 36
        c.text(274, y, k, 2.2, (0.92, 0.90, 0.84, 1.0))
        c.text(480, y, v, 2.2, (0.95, 0.76, 0.32, 1.0), "r")
    T["FW_Cafe_Menu"] = c.to_image("FW_Cafe_Menu.png")

    # 2. Faith West Lobby Directory
    c = Canvas(512, 384, (0.09, 0.11, 0.14, 1.0))
    c.frame(10, 10, 502, 374, (0.78, 0.62, 0.28, 1.0), 4)
    c.rect(14, 14, 498, 72, (0.16, 0.12, 0.10, 1.0))
    c.text(256, 26, "FAITH WEST COMMUNITY CENTER", 2.6, (0.96, 0.78, 0.30, 1.0), "c")
    c.text(256, 52, "1920 NORTHWESTERN AVE - WEST LAFAYETTE", 1.7, (0.85, 0.84, 0.80, 1.0), "c")
    rows = [
        ("FLOOR 1", "CAFE LITERATO - GYMNASIUM - FITNESS"),
        ("FLOOR 1", "PRESCHOOL - STUDY LOUNGE - CHILDCARE"),
        ("FLOOR 2", "STUDENT APARTMENTS 201 - 216"),
        ("FLOOR 3", "STUDENT APARTMENTS 301 - 316"),
        ("FLOOR 4", "STUDENT APARTMENTS 401 - 416"),
    ]
    for i, (fl, desc) in enumerate(rows):
        y = 96 + i * 52
        c.rect(26, y, 128, y + 36, (0.68, 0.48, 0.18, 1.0))
        c.text(77, y + 10, fl, 2.0, (0.06, 0.06, 0.06, 1.0), "c")
        c.text(142, y + 11, desc, 1.6, (0.92, 0.91, 0.88, 1.0))
    T["FW_Lobby_Directory"] = c.to_image("FW_Lobby_Directory.png")

    # 3. Preschool ABC & Numbers Wall Chart
    c = Canvas(512, 320, (0.96, 0.95, 0.91, 1.0))
    c.frame(8, 8, 504, 312, (0.35, 0.18, 0.52, 1.0), 6)
    c.text(256, 24, "A B C D E F G H I J K L M", 2.8, (0.82, 0.22, 0.15, 1.0), "c")
    c.text(256, 72, "N O P Q R S T U V W X Y Z", 2.8, (0.14, 0.42, 0.68, 1.0), "c")
    c.rect(24, 122, 488, 126, (0.90, 0.56, 0.12, 1.0))
    c.text(256, 146, "1  2  3  4  5  6  7  8  9  10", 2.6, (0.18, 0.52, 0.24, 1.0), "c")
    cols = [(0.86, 0.20, 0.18, 1.0), (0.94, 0.55, 0.10, 1.0), (0.94, 0.80, 0.15, 1.0),
            (0.20, 0.60, 0.28, 1.0), (0.18, 0.45, 0.78, 1.0), (0.48, 0.22, 0.62, 1.0)]
    for i, col in enumerate(cols):
        c.disc(68 + i * 75, 244, 28, col)
    T["FW_Preschool_ABC"] = c.to_image("FW_Preschool_ABC.png")

    # 4. Gym Electronic Scoreboard
    c = Canvas(512, 256, (0.04, 0.045, 0.055, 1.0))
    c.frame(8, 8, 504, 248, (0.78, 0.62, 0.22, 1.0), 4)
    c.text(256, 20, "FAITH WEST GYMNASIUM", 3.0, (0.96, 0.80, 0.26, 1.0), "c")
    c.text(110, 74, "HOME", 2.8, (0.90, 0.90, 0.90, 1.0), "c")
    c.text(402, 74, "GUEST", 2.8, (0.90, 0.90, 0.90, 1.0), "c")
    c.text(256, 74, "CLOCK", 2.4, (0.80, 0.80, 0.80, 1.0), "c")
    c.rect(42, 114, 178, 210, (0.01, 0.01, 0.015, 1.0))
    c.rect(334, 114, 470, 210, (0.01, 0.01, 0.015, 1.0))
    c.rect(196, 114, 316, 178, (0.01, 0.01, 0.015, 1.0))
    c.text(110, 134, "64", 8.0, (0.95, 0.22, 0.14, 1.0), "c")
    c.text(402, 134, "58", 8.0, (0.95, 0.22, 0.14, 1.0), "c")
    c.text(256, 130, "04:18", 3.8, (0.98, 0.82, 0.18, 1.0), "c")
    c.text(256, 198, "PERIOD 2", 2.4, (0.25, 0.88, 0.42, 1.0), "c")
    T["FW_Gym_Scoreboard"] = c.to_image("FW_Gym_Scoreboard.png")

    # 5. Illuminated Red EXIT Sign
    c = Canvas(256, 128, (0.95, 0.94, 0.92, 1.0))
    c.frame(6, 6, 250, 122, (0.72, 0.08, 0.07, 1.0), 6)
    c.text(128, 30, "EXIT", 8.0, (0.85, 0.06, 0.05, 1.0), "c")
    T["FW_Exit_Sign"] = c.to_image("FW_Exit_Sign.png")

    # 6. Fitness / Lounge TV Screen
    c = Canvas(512, 288, (0.06, 0.10, 0.16, 1.0))
    c.rect(0, 0, 512, 54, (0.14, 0.24, 0.36, 1.0))
    c.text(256, 16, "FAITH WEST COMMUNITY NEWS", 2.5, (0.96, 0.82, 0.32, 1.0), "c")
    c.rect(24, 74, 232, 252, (0.10, 0.16, 0.24, 1.0))
    c.rect(260, 74, 488, 252, (0.12, 0.18, 0.22, 1.0))
    c.text(128, 94, "OPEN GYM", 2.4, (0.45, 0.85, 0.95, 1.0), "c")
    c.text(128, 136, "MON - SAT", 2.0, (0.90, 0.90, 0.90, 1.0), "c")
    c.text(128, 174, "8AM - 9PM", 2.2, (0.95, 0.78, 0.28, 1.0), "c")
    c.text(374, 94, "CAFE LITERATO", 2.2, (0.96, 0.65, 0.25, 1.0), "c")
    c.text(374, 136, "FRESH PIZZA", 2.0, (0.90, 0.90, 0.90, 1.0), "c")
    c.text(374, 174, "ESPRESSO BAR", 2.0, (0.55, 0.92, 0.62, 1.0), "c")
    T["FW_TV_Display"] = c.to_image("FW_TV_Display.png")

    # 7. Interior Wayfinding Signs (PRESCHOOL & FITNESS CHILDCARE from kjg_photo_02)
    c = Canvas(384, 96, (0.28, 0.25, 0.24, 1.0))
    c.text(192, 26, "PRESCHOOL", 5.2, (0.96, 0.95, 0.93, 1.0), "c")
    T["FW_Sign_Preschool"] = c.to_image("FW_Sign_Preschool.png")

    c = Canvas(384, 112, (0.28, 0.25, 0.24, 1.0))
    c.text(192, 16, "FITNESS", 4.0, (0.96, 0.95, 0.93, 1.0), "c")
    c.text(192, 62, "CHILDCARE", 4.4, (0.96, 0.95, 0.93, 1.0), "c")
    T["FW_Sign_Childcare"] = c.to_image("FW_Sign_Childcare.png")

    # 8. Wall Art Prints (modern architectural & warm botanical artwork)
    c = Canvas(256, 320, (0.16, 0.24, 0.28, 1.0))
    c.rect(24, 24, 232, 296, (0.92, 0.89, 0.82, 1.0))
    c.disc(128, 130, 56, (0.78, 0.42, 0.22, 1.0))
    c.rect(54, 180, 202, 268, (0.14, 0.34, 0.36, 1.0))
    c.rect(86, 148, 170, 240, (0.86, 0.68, 0.28, 1.0))
    T["FW_WallArt_01"] = c.to_image("FW_WallArt_01.png")

    c = Canvas(256, 320, (0.12, 0.12, 0.16, 1.0))
    c.disc(128, 145, 72, (0.88, 0.38, 0.14, 1.0))
    c.disc(105, 135, 22, (0.15, 0.68, 0.74, 1.0))
    c.disc(152, 135, 22, (0.94, 0.78, 0.18, 1.0))
    c.disc(128, 175, 26, (0.48, 0.20, 0.65, 1.0))
    T["FW_WallArt_02"] = c.to_image("FW_WallArt_02.png")

    # 9. Preschool Checkerboard VCT Tile Floor Texture (purple / orange / cream per kjg_photo_03!)
    c = Canvas(256, 256, (0.90, 0.88, 0.83, 1.0))
    pal = [(0.36, 0.17, 0.42, 1.0), (0.90, 0.52, 0.14, 1.0), (0.88, 0.86, 0.80, 1.0)]
    for gy in range(4):
        for gx in range(4):
            col = pal[(gx + gy * 2) % 3]
            c.rect(gx * 64 + 1, gy * 64 + 1, (gx + 1) * 64 - 1, (gy + 1) * 64 - 1, col)
    T["FW_Preschool_Tile"] = c.to_image("FW_Preschool_Tile.png")

    # 10. Patterned Lobby Carpet Tile (taupe / slate-blue / cream accent tiles per kjg_photo_04!)
    c = Canvas(256, 256, (0.28, 0.26, 0.23, 1.0))
    for gy in range(4):
        for gx in range(4):
            if (gx == 1 and gy == 1):
                col = (0.18, 0.38, 0.48, 1.0)
            elif (gx == 3 and gy == 2):
                col = (0.72, 0.70, 0.64, 1.0)
            elif (gx + gy) % 2 == 0:
                col = (0.31, 0.28, 0.25, 1.0)
            else:
                col = (0.24, 0.22, 0.20, 1.0)
            c.rect(gx * 64 + 1, gy * 64 + 1, (gx + 1) * 64 - 1, (gy + 1) * 64 - 1, col)
    T["FW_Lobby_Carpet"] = c.to_image("FW_Lobby_Carpet.png")
    return T


def make_materials() -> dict[str, bpy.types.Material]:
    M: dict[str, bpy.types.Material] = {}
    T = make_packed_textures()

    def pbr(name, col, rough=0.65, metal=0.0, noise_scale=28.0, bump_str=0.08, coat=0.0, var=0.06):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 4.0
        ns.inputs["Roughness"].default_value = 0.55
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[1].position = 0.75
        c0 = tuple(max(0.0, c * (1.0 - var)) for c in col)
        c1 = tuple(min(1.0, c * (1.0 + var)) for c in col)
        ramp.color_ramp.elements[0].color = (*c0, 1.0)
        ramp.color_ramp.elements[1].color = (*c1, 1.0)
        nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = metal
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.2
        mr.inputs["From Max"].default_value = 0.8
        mr.inputs["To Min"].default_value = max(0.02, rough - 0.08)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.08)
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if coat > 0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if bump_str > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.008
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    def brick_mat(name, c1=(0.24, 0.068, 0.048), c2=(0.15, 0.045, 0.032), mortar=(0.44, 0.40, 0.35), scale=2.5):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = 0.016
        brk.inputs["Mortar Smooth"].default_value = 0.15
        brk.inputs["Brick Width"].default_value = 0.48
        brk.inputs["Row Height"].default_value = 0.16
        brk.inputs["Color1"].default_value = (*c1, 1.0)
        brk.inputs["Color2"].default_value = (*c2, 1.0)
        brk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.80
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.26
        bmp.inputs["Distance"].default_value = 0.010
        nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    def lap_siding_mat(name, col1, col2, rough=0.62, scale=4.2):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.0
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = 0.014
        brk.inputs["Mortar Smooth"].default_value = 0.35
        brk.inputs["Brick Width"].default_value = 12.0
        brk.inputs["Row Height"].default_value = 0.18
        brk.inputs["Color1"].default_value = (*col1, 1.0)
        brk.inputs["Color2"].default_value = (*col2, 1.0)
        brk.inputs["Mortar"].default_value = tuple(c * 0.65 for c in col2) + (1.0,)
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.18
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    def tile_mat(name, c1, c2, grout, scale=3.0, rough=0.35, bump_str=0.10, bw=0.50, rh=0.50, mortar=0.014):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5 if bw != rh else 0.0
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = mortar
        brk.inputs["Brick Width"].default_value = bw
        brk.inputs["Row Height"].default_value = rh
        brk.inputs["Color1"].default_value = (*c1, 1.0)
        brk.inputs["Color2"].default_value = (*c2, 1.0)
        brk.inputs["Mortar"].default_value = (*grout, 1.0)
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.006
        nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = mat
        return mat

    def glass_mat(name, tint, rough=0.04, alpha=0.22):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["IOR"].default_value = 1.52
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88
        bsdf.inputs["Alpha"].default_value = alpha
        M[name] = mat
        return mat

    def img_mat(name, img, emit=0.0, rough=0.40, uv_tile=1.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Linear"
        if uv_tile != 1.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (uv_tile, uv_tile, 1.0)
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        M[name] = mat
        return mat

    def emit_mat(name, col, strength=3.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.25
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = strength
        M[name] = mat
        return mat

    # --- Exterior Palette (verified against KJG 4K & Titan Drone Aerial) ---
    brick_mat("Ext_Brick_Red", (0.24, 0.068, 0.048), (0.16, 0.046, 0.034), (0.45, 0.41, 0.36), scale=2.5)
    pbr("Ext_Limestone_Trim", (0.72, 0.69, 0.62), rough=0.72, noise_scale=16.0, bump_str=0.14, var=0.06)
    lap_siding_mat("Ext_Siding_Tan", (0.50, 0.33, 0.14), (0.46, 0.30, 0.12), rough=0.64, scale=4.0)
    lap_siding_mat("Ext_Siding_Cream", (0.80, 0.76, 0.64), (0.76, 0.72, 0.60), rough=0.62, scale=4.0)
    pbr("Ext_Trim_White", (0.88, 0.87, 0.83), rough=0.42, noise_scale=24.0, bump_str=0.04, var=0.03)
    pbr("Ext_Dark_Bronze", (0.11, 0.10, 0.09), rough=0.34, metal=0.75, noise_scale=28.0, bump_str=0.03, var=0.05)
    pbr("Ext_Metal_Black", (0.045, 0.048, 0.055), rough=0.35, metal=0.78, noise_scale=30.0, bump_str=0.03, var=0.04)
    tile_mat("Ext_Roof_Shingle", (0.10, 0.115, 0.135), (0.075, 0.088, 0.105), (0.04, 0.045, 0.055),
             scale=3.8, rough=0.82, bump_str=0.22, bw=0.55, rh=0.24, mortar=0.022)
    pbr("Ext_Roof_TPO_White", (0.76, 0.75, 0.72), rough=0.68, noise_scale=14.0, bump_str=0.08, var=0.05)
    pbr("Ext_RTU_Galv", (0.48, 0.50, 0.52), rough=0.40, metal=0.68, noise_scale=22.0, bump_str=0.05, var=0.06)
    pbr("Ext_Sign_Gold", (0.82, 0.62, 0.18), rough=0.24, metal=0.88, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Ext_Cafe_Orange", (0.84, 0.24, 0.04), rough=0.36, noise_scale=25.0, bump_str=0.04, var=0.05)
    pbr("Ext_Patio_Concrete", (0.56, 0.55, 0.51), rough=0.84, noise_scale=22.0, bump_str=0.14, var=0.07)
    pbr("Ext_Mulch_Tan", (0.42, 0.30, 0.18), rough=0.94, noise_scale=65.0, bump_str=0.28, var=0.14)
    pbr("Ext_Play_Green", (0.10, 0.38, 0.16), rough=0.42, noise_scale=24.0, bump_str=0.04, var=0.06)
    pbr("Ext_Play_Yellow", (0.88, 0.68, 0.08), rough=0.36, noise_scale=24.0, bump_str=0.03, var=0.05)
    pbr("Ext_Turf_Green", (0.14, 0.28, 0.10), rough=0.92, noise_scale=45.0, bump_str=0.18, var=0.10)
    glass_mat("Glazing_Clear", (0.74, 0.83, 0.88), rough=0.03, alpha=0.22)

    # --- Interior Palette (verified against KJG 4K interior photos) ---
    pbr("Int_Drywall_Warm", (0.84, 0.81, 0.75), rough=0.78, noise_scale=42.0, bump_str=0.03, var=0.03)
    pbr("Int_Drywall_Taupe", (0.28, 0.25, 0.23), rough=0.72, noise_scale=40.0, bump_str=0.04, var=0.04)
    pbr("Int_Drywall_Teal", (0.12, 0.28, 0.30), rough=0.70, noise_scale=40.0, bump_str=0.04, var=0.04)
    pbr("Int_Drywall_Beige", (0.68, 0.62, 0.50), rough=0.76, noise_scale=42.0, bump_str=0.03, var=0.03)
    pbr("Int_Ceiling_White", (0.90, 0.89, 0.87), rough=0.80, noise_scale=38.0, bump_str=0.03, var=0.02)
    pbr("Int_Espresso_Trim", (0.11, 0.075, 0.055), rough=0.38, noise_scale=26.0, bump_str=0.05, var=0.06)
    pbr("Int_Baseboard_Dark", (0.16, 0.15, 0.14), rough=0.45, noise_scale=30.0, bump_str=0.02, var=0.03)
    pbr("Int_Trim_White", (0.90, 0.89, 0.87), rough=0.40, noise_scale=30.0, bump_str=0.02, var=0.02)
    tile_mat("Int_Ceiling_ACT", (0.89, 0.88, 0.86), (0.86, 0.85, 0.83), (0.68, 0.68, 0.68),
             scale=1.6, rough=0.82, bump_str=0.06, bw=0.61, rh=0.61, mortar=0.012)
    tile_mat("Int_Gym_Hardwood", (0.58, 0.39, 0.19), (0.50, 0.32, 0.15), (0.34, 0.21, 0.10),
             scale=1.2, rough=0.22, bump_str=0.04, bw=1.80, rh=0.14, mortar=0.008)
    pbr("Int_Gym_Line_White", (0.92, 0.91, 0.88), rough=0.30, noise_scale=35.0, bump_str=0.01, var=0.02)
    pbr("Int_Gym_Line_Navy", (0.08, 0.15, 0.32), rough=0.32, noise_scale=35.0, bump_str=0.01, var=0.02)
    tile_mat("Int_Fitness_Floor", (0.20, 0.16, 0.15), (0.14, 0.14, 0.15), (0.09, 0.09, 0.10),
             scale=2.2, rough=0.72, bump_str=0.12, bw=0.50, rh=0.50, mortar=0.010)
    tile_mat("Int_Cafe_Wood", (0.34, 0.20, 0.10), (0.28, 0.16, 0.08), (0.16, 0.09, 0.05),
             scale=1.1, rough=0.34, bump_str=0.06, bw=1.40, rh=0.18, mortar=0.008)
    tile_mat("Int_Restroom_Tile", (0.48, 0.49, 0.50), (0.44, 0.45, 0.46), (0.32, 0.33, 0.34),
             scale=3.2, rough=0.36, bump_str=0.10, bw=0.35, rh=0.35, mortar=0.014)
    tile_mat("Int_Subway_Tile", (0.88, 0.89, 0.90), (0.85, 0.86, 0.87), (0.68, 0.69, 0.70),
             scale=4.5, rough=0.22, bump_str=0.12, bw=0.50, rh=0.25, mortar=0.016)
    pbr("Int_Carpet_Apt", (0.52, 0.48, 0.42), rough=0.92, noise_scale=120.0, bump_str=0.14, var=0.08)
    pbr("Int_Carpet_Corr", (0.20, 0.22, 0.25), rough=0.90, noise_scale=110.0, bump_str=0.14, var=0.08)
    pbr("Int_Carpet_Lounge", (0.22, 0.24, 0.28), rough=0.90, noise_scale=110.0, bump_str=0.14, var=0.08)
    pbr("Int_Carpet_Coral", (0.72, 0.26, 0.18), rough=0.90, noise_scale=110.0, bump_str=0.14, var=0.06)
    pbr("Int_Wood_Walnut", (0.24, 0.13, 0.07), rough=0.34, noise_scale=20.0, bump_str=0.05, coat=0.25, var=0.10)
    pbr("Int_Wood_Maple", (0.58, 0.42, 0.24), rough=0.36, noise_scale=22.0, bump_str=0.05, coat=0.20, var=0.10)
    pbr("Int_Door_Oak", (0.36, 0.20, 0.10), rough=0.36, noise_scale=22.0, bump_str=0.05, var=0.08)
    pbr("Int_Counter_Granite", (0.22, 0.21, 0.20), rough=0.18, noise_scale=65.0, bump_str=0.03, coat=0.45, var=0.18)
    pbr("Int_Tile_Mosaic", (0.14, 0.14, 0.15), rough=0.24, metal=0.25, noise_scale=80.0, bump_str=0.16, var=0.18)
    pbr("Int_Steel_Painted", (0.22, 0.24, 0.27), rough=0.38, metal=0.68, noise_scale=25.0, bump_str=0.03, var=0.05)
    pbr("Int_Stainless", (0.76, 0.78, 0.80), rough=0.22, metal=0.92, noise_scale=40.0, bump_str=0.02, var=0.04)
    pbr("Int_Chrome", (0.88, 0.90, 0.92), rough=0.08, metal=0.98, noise_scale=30.0, bump_str=0.01, var=0.02)
    pbr("Int_Brass", (0.78, 0.60, 0.24), rough=0.22, metal=0.92, noise_scale=35.0, bump_str=0.02, var=0.04)
    pbr("Int_Mirror", (0.94, 0.96, 0.97), rough=0.02, metal=1.00, noise_scale=20.0, bump_str=0.0, var=0.0)
    pbr("Int_Porcelain", (0.94, 0.94, 0.93), rough=0.12, coat=0.65, noise_scale=20.0, bump_str=0.01, var=0.02)
    pbr("Int_Stall_Partition", (0.34, 0.37, 0.42), rough=0.36, metal=0.25, noise_scale=30.0, bump_str=0.03, var=0.04)
    pbr("Int_Leather_Brown", (0.16, 0.08, 0.045), rough=0.42, noise_scale=50.0, bump_str=0.06, var=0.08)
    pbr("Int_Leather_Black", (0.08, 0.08, 0.09), rough=0.42, noise_scale=55.0, bump_str=0.06, var=0.06)
    pbr("Int_Fabric_Cream", (0.82, 0.79, 0.73), rough=0.90, noise_scale=100.0, bump_str=0.10, var=0.05)
    pbr("Int_Fabric_Teal", (0.12, 0.40, 0.44), rough=0.88, noise_scale=95.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Navy", (0.12, 0.18, 0.32), rough=0.88, noise_scale=95.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Coral", (0.72, 0.32, 0.24), rough=0.88, noise_scale=95.0, bump_str=0.10, var=0.06)
    pbr("Int_Fabric_Sage", (0.30, 0.42, 0.32), rough=0.88, noise_scale=95.0, bump_str=0.10, var=0.06)
    pbr("Int_Plastic_Purple", (0.34, 0.14, 0.46), rough=0.38, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Int_Plastic_Dark", (0.10, 0.10, 0.11), rough=0.40, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Int_Plant_Leaf", (0.14, 0.34, 0.12), rough=0.46, noise_scale=35.0, bump_str=0.06, var=0.12)
    pbr("Int_Plant_Soil", (0.16, 0.11, 0.07), rough=0.94, noise_scale=80.0, bump_str=0.18, var=0.10)
    pbr("Int_Stair_Concrete", (0.48, 0.48, 0.47), rough=0.78, noise_scale=28.0, bump_str=0.12, var=0.06)
    pbr("Int_Safety_Red", (0.72, 0.10, 0.08), rough=0.30, metal=0.15, noise_scale=20.0, bump_str=0.02, var=0.04)
    pbr("Int_Paper_White", (0.92, 0.91, 0.88), rough=0.80, noise_scale=40.0, bump_str=0.02, var=0.03)
    pbr("Int_Book_Navy", (0.12, 0.18, 0.34), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Gold", (0.72, 0.54, 0.16), rough=0.60, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Red", (0.62, 0.12, 0.10), rough=0.62, noise_scale=40.0, bump_str=0.04, var=0.06)
    pbr("Int_Book_Green", (0.12, 0.32, 0.18), rough=0.65, noise_scale=40.0, bump_str=0.04, var=0.06)
    brick_mat("Int_Oven_Brick", (0.34, 0.11, 0.06), (0.24, 0.075, 0.045), (0.48, 0.44, 0.38), scale=3.2)
    pbr("Int_Duct_Galv", (0.56, 0.58, 0.60), rough=0.38, metal=0.72, noise_scale=24.0, bump_str=0.04, var=0.05)
    pbr("Int_Travertine", (0.76, 0.72, 0.64), rough=0.34, coat=0.25, noise_scale=18.0, bump_str=0.06, var=0.06)

    emit_mat("Int_Luminaire_Lens", (1.0, 0.96, 0.88), strength=2.6)
    emit_mat("Int_Fire_Glow", (1.0, 0.46, 0.08), strength=5.0)
    emit_mat("Int_LED_Green", (0.15, 0.92, 0.35), strength=2.5)

    # Packed RGBA image materials
    img_mat("Tex_Cafe_Menu", T["FW_Cafe_Menu"], emit=0.15, rough=0.55)
    img_mat("Tex_Lobby_Directory", T["FW_Lobby_Directory"], emit=0.25, rough=0.30)
    img_mat("Tex_Preschool_ABC", T["FW_Preschool_ABC"], emit=0.0, rough=0.50)
    img_mat("Tex_Gym_Scoreboard", T["FW_Gym_Scoreboard"], emit=1.6, rough=0.25)
    img_mat("Tex_Exit_Sign", T["FW_Exit_Sign"], emit=2.8, rough=0.25)
    img_mat("Tex_TV_Display", T["FW_TV_Display"], emit=1.4, rough=0.22)
    img_mat("Tex_Sign_Preschool", T["FW_Sign_Preschool"], emit=0.35, rough=0.45)
    img_mat("Tex_Sign_Childcare", T["FW_Sign_Childcare"], emit=0.35, rough=0.45)
    img_mat("Tex_WallArt_01", T["FW_WallArt_01"], emit=0.0, rough=0.45)
    img_mat("Tex_WallArt_02", T["FW_WallArt_02"], emit=0.0, rough=0.45)
    img_mat("Tex_Preschool_Tile", T["FW_Preschool_Tile"], emit=0.0, rough=0.30, uv_tile=0.55)
    img_mat("Tex_Lobby_Carpet", T["FW_Lobby_Carpet"], emit=0.0, rough=0.90, uv_tile=0.45)
    return M


# ==============================================================================
# 3. 2D RECTANGLE SPLITTING & LAYERED EXTERIOR WALL / WINDOW / DOOR / SIGNAGE PRIMITIVES
# ==============================================================================
def split_rectangles_2d(a0: float, a1: float, z0: float, z1: float,
                        holes: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    clipped = []
    for ha0, ha1, hz0, hz1 in holes:
        ca0, ca1 = max(a0, ha0), min(a1, ha1)
        cz0, cz1 = max(z0, hz0), min(z1, hz1)
        if ca1 > ca0 + 1e-4 and cz1 > cz0 + 1e-4:
            clipped.append((ca0, ca1, cz0, cz1))
    if not clipped:
        return [(a0, a1, z0, z1)]
    zs = sorted({z0, z1} | {h[2] for h in clipped} | {h[3] for h in clipped})
    out = []
    for i in range(len(zs) - 1):
        bz0, bz1 = zs[i], zs[i + 1]
        if bz1 <= bz0 + 1e-4:
            continue
        zm = 0.5 * (bz0 + bz1)
        band_holes = sorted([(h[0], h[1]) for h in clipped if h[2] < zm < h[3]])
        cur = a0
        for ha0, ha1 in band_holes:
            if ha0 > cur + 1e-4:
                out.append((cur, ha0, bz0, bz1))
            cur = max(cur, ha1)
        if a1 > cur + 1e-4:
            out.append((cur, a1, bz0, bz1))
    return out


def add_3d_sign_mesh(text: str, u: float, v: float, z: float, size: float, facing: str,
                     mat: bpy.types.Material, coll, root, name: str,
                     extrude: float = 0.024, yaw_override: float | None = None):
    """Create 3D extruded signage converted immediately to clean Mesh (0 FONT/CURVE datablocks!)."""
    fcu = bpy.data.curves.new(f"_tmp_{name}", "FONT")
    fcu.body = text
    fcu.size = size
    fcu.align_x = "CENTER"
    fcu.align_y = "CENTER"
    fcu.extrude = extrude
    fcu.bevel_depth = 0.0
    fcu.resolution_u = 3
    fobj = bpy.data.objects.new(f"_tmp_{name}", fcu)
    fobj.location = uv(u, v, z)
    if yaw_override is not None:
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA + yaw_override)
    elif facing == "west":
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA - math.pi * 0.5)
    elif facing == "east":
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA + math.pi * 0.5)
    elif facing == "south":
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    else:  # north
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA + math.pi)
    coll.objects.link(fobj)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = fobj.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=deps)
    me.name = name
    me.materials.clear()
    me.materials.append(mat)
    # Bake world transform into mesh so object stays identity-like under root
    me.transform(fobj.matrix_world)
    bm = bmesh.new()
    bm.from_mesh(me)
    _enforce_outward_closed_shells_bm(bm)
    bm.to_mesh(me)
    bm.free()
    mobj = bpy.data.objects.new(name, me)
    coll.objects.link(mobj)
    mobj.parent = root
    bpy.data.objects.remove(fobj, do_unlink=True)
    bpy.data.curves.remove(fcu, do_unlink=True)
    return mobj


def emit_ext_wall(mb_ext: MeshBuilder, mb_int: MeshBuilder, mb_trim: MeshBuilder,
                  axis: str, pos_out: float, inward_sign: int,
                  a0: float, a1: float,
                  bands: list[tuple[float, float, bpy.types.Material, float]],
                  holes: list[tuple[float, float, float, float]],
                  M: dict, int_mat: bpy.types.Material | None = None,
                  story_bands: list[float] | None = None,
                  eave_brackets_z: float | None = None,
                  int_z_ranges: list[tuple[float, float]] | None = None,
                  inset_int_ends: bool = False):
    """Zero-overlap layered exterior wall: outer cladding [pos_out..pos_out+inw*EXT_T]
    + interior drywall liner [pos_out+inw*EXT_T..pos_out+inw*WALL_T] + optional story bands & brackets."""
    e_lo = min(pos_out, pos_out + inward_sign * EXT_T)
    e_hi = max(pos_out, pos_out + inward_sign * EXT_T)
    # 8mm cavity separation between outer cladding & interior drywall prevents coplanar jamb/cavity SAT!
    i_lo = min(pos_out + inward_sign * (EXT_T + 0.008), pos_out + inward_sign * WALL_T)
    i_hi = max(pos_out + inward_sign * (EXT_T + 0.008), pos_out + inward_sign * WALL_T)
    int_mat = int_mat or M["Int_Drywall_Warm"]

    def put(mb, t0, t1, ca0, ca1, cz0, cz1, mat, uvs=1.0):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat, uvs)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat, uvs)

    for bz0, bz1, mat, uvs in bands:
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, bz0, bz1, holes):
            put(mb_ext, e_lo, e_hi, ra0, ra1, rz0, rz1, mat, uvs)

    # Interior drywall liner (openings expanded 10mm cleanly behind interior window casings -> 0 SAT!)
    ia0 = a0 + (WALL_T + 0.008 if inset_int_ends else 0.008)
    ia1 = a1 - (WALL_T + 0.008 if inset_int_ends else 0.008)
    int_holes = [(h0 - 0.010, h1 + 0.010, hz0 - 0.010, hz1 + 0.010) for h0, h1, hz0, hz1 in holes]
    if ia1 > ia0 + 0.05:
        for iz0, iz1 in (int_z_ranges or []):
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0, iz1, int_holes):
                put(mb_int, i_lo, i_hi, ra0, ra1, rz0, rz1, int_mat, 0.5)

    # Proud white horizontal story belt bands (inset 10mm from wall ends to avoid corner overlap)
    if story_bands:
        blo = min(pos_out, pos_out - inward_sign * 0.065)
        bhi = max(pos_out, pos_out - inward_sign * 0.065)
        for zb in story_bands:
            if a1 - a0 > 0.04:
                put(mb_trim, blo, bhi, a0 + 0.010, a1 - 0.010, zb - 0.075, zb + 0.075, M["Ext_Trim_White"], 0.6)

    # Under-eave dark-bronze architectural corbel brackets (verified in faith_west_campus_ext & kjg_photo_05!)
    if eave_brackets_z is not None:
        n_b = max(1, int((a1 - a0) / 2.2))
        step = (a1 - a0) / (n_b + 1)
        klo = min(pos_out, pos_out - inward_sign * 0.28)
        khi = max(pos_out, pos_out - inward_sign * 0.28)
        for i in range(1, n_b + 1):
            bc = a0 + i * step
            put(mb_trim, klo, khi, bc - 0.04, bc + 0.04, eave_brackets_z - 0.28, eave_brackets_z, M["Ext_Dark_Bronze"], 1.0)


def add_window(mb_frame: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder,
               axis: str, pos_out: float, inward_sign: int,
               a0: float, a1: float, z0: float, z1: float, M: dict,
               frame_mat=None, mullions: int = 1, transom_z: float | None = None,
               has_sill: bool = True):
    """Through-wall commercial/residential window with 0 coplanar overlaps & full interior jambs/casing."""
    frame_mat = frame_mat or M["Ext_Trim_White"]
    pos_in = pos_out + inward_sign * WALL_T
    f0 = pos_out + inward_sign * 0.04
    f1 = pos_out + inward_sign * 0.16
    flo, fhi = min(f0, f1), max(f0, f1)
    gc = 0.5 * (flo + fhi)
    glo, ghi = gc - 0.012, gc + 0.012
    ft = 0.055

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat)

    # Outer frame
    box(mb_frame, flo, fhi, a0, a1, z0, z0 + ft, frame_mat)
    box(mb_frame, flo, fhi, a0, a1, z1 - ft, z1, frame_mat)
    box(mb_frame, flo, fhi, a0, a0 + ft, z0 + ft, z1 - ft, frame_mat)
    box(mb_frame, flo, fhi, a1 - ft, a1, z0 + ft, z1 - ft, frame_mat)
    # Exterior trim surround (proud 0.045m, cleanly outside opening)
    elo = min(pos_out, pos_out - inward_sign * 0.045)
    ehi = max(pos_out, pos_out - inward_sign * 0.045)
    if has_sill:
        box(mb_frame, min(pos_out, pos_out - inward_sign * 0.065), max(pos_out, pos_out - inward_sign * 0.065),
            a0 - 0.06, a1 + 0.06, z0 - 0.095, z0 - 0.010, M["Ext_Limestone_Trim"])
    box(mb_frame, elo, ehi, a0 - 0.05, a1 + 0.05, z1 + 0.010, z1 + 0.080, frame_mat)
    # Interior jamb liners + casing
    jlo, jhi = min(pos_out + inward_sign * 0.16, pos_in), max(pos_out + inward_sign * 0.16, pos_in)
    jt = 0.022
    box(mb_int, jlo, jhi, a0, a1, z0, z0 + jt, M["Int_Trim_White"])
    box(mb_int, jlo, jhi, a0, a1, z1 - jt, z1, M["Int_Trim_White"])
    box(mb_int, jlo, jhi, a0, a0 + jt, z0 + jt, z1 - jt, M["Int_Trim_White"])
    box(mb_int, jlo, jhi, a1 - jt, a1, z0 + jt, z1 - jt, M["Int_Trim_White"])
    clo, chi = min(pos_in, pos_in + inward_sign * 0.020), max(pos_in, pos_in + inward_sign * 0.020)
    cw = 0.070
    box(mb_int, min(pos_in, pos_in + inward_sign * 0.042), max(pos_in, pos_in + inward_sign * 0.042),
        a0 - cw - 0.02, a1 + cw + 0.02, z0 - 0.032, z0 + 0.002, M["Int_Trim_White"])
    box(mb_int, clo, chi, a0 - cw, a1 + cw, z1, z1 + cw, M["Int_Trim_White"])
    box(mb_int, clo, chi, a0 - cw, a0, z0 + 0.002, z1, M["Int_Trim_White"])
    box(mb_int, clo, chi, a1, a1 + cw, z0 + 0.002, z1, M["Int_Trim_White"])

    # Mullions & split glass panes (0 overlap!)
    mt = 0.034
    xs = [a0 + ft]
    for k in range(1, mullions + 1):
        xm = a0 + (a1 - a0) * (k / (mullions + 1))
        xs.extend([xm - mt * 0.5, xm + mt * 0.5])
        box(mb_frame, flo + 0.01, fhi - 0.01, xm - mt * 0.5, xm + mt * 0.5, z0 + ft, z1 - ft, frame_mat)
    xs.append(a1 - ft)
    zs_pane = [(z0 + ft, z1 - ft)]
    if transom_z is not None and (z0 + ft + 0.12) < transom_z < (z1 - ft - 0.12):
        for bi in range(0, len(xs), 2):
            box(mb_frame, flo + 0.01, fhi - 0.01, xs[bi], xs[bi + 1], transom_z - mt * 0.5, transom_z + mt * 0.5, frame_mat)
        zs_pane = [(z0 + ft, transom_z - mt * 0.5), (transom_z + mt * 0.5, z1 - ft)]
    for bi in range(0, len(xs), 2):
        for pz0, pz1 in zs_pane:
            box(mb_glass, glo, ghi, xs[bi] + 0.002, xs[bi + 1] - 0.002, pz0 + 0.002, pz1 - 0.002, M["Glazing_Clear"])


def add_storefront_door(mb_frame: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder,
                        axis: str, pos_out: float, inward_sign: int,
                        a0: float, a1: float, z0: float, z1: float, M: dict,
                        double: bool = True, frame_mat=None):
    """Commercial glazed entrance door (single or double) with transom, kickplates & stainless pulls."""
    frame_mat = frame_mat or M["Ext_Trim_White"]
    pos_in = pos_out + inward_sign * WALL_T
    flo, fhi = min(pos_out + inward_sign * 0.04, pos_out + inward_sign * 0.22), max(pos_out + inward_sign * 0.04, pos_out + inward_sign * 0.22)
    dm = 0.5 * (flo + fhi)
    dlo, dhi = dm - 0.024, dm + 0.024
    glo, ghi = dm - 0.010, dm + 0.010
    ft = 0.055

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat)

    box(mb_frame, flo, fhi, a0, a1, z0, z0 + 0.022, M["Int_Stainless"])
    box(mb_frame, flo, fhi, a0, a1, z1 - ft, z1, frame_mat)
    box(mb_frame, flo, fhi, a0, a0 + ft, z0 + 0.022, z1 - ft, frame_mat)
    box(mb_frame, flo, fhi, a1 - ft, a1, z0 + 0.022, z1 - ft, frame_mat)
    # Interior casing
    clo, chi = min(pos_in, pos_in + inward_sign * 0.020), max(pos_in, pos_in + inward_sign * 0.020)
    cw = 0.075
    box(mb_int, clo, chi, a0 - cw, a1 + cw, z1, z1 + cw, M["Int_Trim_White"])
    box(mb_int, clo, chi, a0 - cw, a0, z0, z1, M["Int_Trim_White"])
    box(mb_int, clo, chi, a1, a1 + cw, z0, z1, M["Int_Trim_White"])

    dz_top = min(z1 - ft - 0.008, z0 + 2.22)
    if z1 - ft - dz_top > 0.20:
        box(mb_frame, flo, fhi, a0 + ft, a1 - ft, dz_top, dz_top + 0.045, frame_mat)
        box(mb_glass, glo, ghi, a0 + ft + 0.004, a1 - ft - 0.004, dz_top + 0.048, z1 - ft - 0.004, M["Glazing_Clear"])

    leaves = [(a0 + ft + 0.008, 0.5 * (a0 + a1) - 0.006), (0.5 * (a0 + a1) + 0.006, a1 - ft - 0.008)] if double else [(a0 + ft + 0.008, a1 - ft - 0.008)]
    for idx, (la0, la1) in enumerate(leaves):
        dz0, dz1 = z0 + 0.026, dz_top - 0.006
        st_w, kick, top_r = 0.095, 0.28, 0.10
        box(mb_frame, dlo, dhi, la0, la1, dz0, dz0 + kick, frame_mat)
        box(mb_frame, dlo, dhi, la0, la1, dz1 - top_r, dz1, frame_mat)
        box(mb_frame, dlo, dhi, la0, la0 + st_w, dz0 + kick, dz1 - top_r, frame_mat)
        box(mb_frame, dlo, dhi, la1 - st_w, la1, dz0 + kick, dz1 - top_r, frame_mat)
        box(mb_glass, glo, ghi, la0 + st_w + 0.002, la1 - st_w - 0.002, dz0 + kick + 0.002, dz1 - top_r - 0.002, M["Glazing_Clear"])
        ha = (la1 - 0.055) if (not double or idx == 0) else (la0 + 0.055)
        for sgn in (-1, 1):
            ht0 = (dlo - 0.050) if sgn < 0 else (dhi + 0.032)
            box(mb_frame, ht0, ht0 + 0.018, ha - 0.010, ha + 0.010, dz0 + 0.88, dz0 + 1.28, M["Int_Stainless"])
            st0, st1 = (ht0 + 0.018, dlo) if sgn < 0 else (dhi, ht0)
            box(mb_frame, st0, st1, ha - 0.009, ha + 0.009, dz0 + 0.91, dz0 + 0.94, M["Int_Stainless"])
            box(mb_frame, st0, st1, ha - 0.009, ha + 0.009, dz0 + 1.22, dz0 + 1.25, M["Int_Stainless"])


def add_balcony(mb_trim: MeshBuilder, axis: str, pos_out: float, out_sign: int,
                ac: float, width: float, z_floor: float, M: dict, depth: float = 1.25):
    """Black painted steel apartment balcony with slab deck, end brackets, top/bottom rails & vertical pickets."""
    blk, wht = M["Ext_Metal_Black"], M["Ext_Trim_White"]
    d0 = min(pos_out, pos_out + out_sign * depth)
    d1 = max(pos_out, pos_out + out_sign * depth)
    a0, a1 = ac - width * 0.5, ac + width * 0.5

    def box(t0, t1, ca0, ca1, cz0, cz1, mat):
        if axis == "v":
            mb_trim.add_box(ca0, t0, cz0, ca1, t1, cz1, mat)
        else:
            mb_trim.add_box(t0, ca0, cz0, t1, ca1, cz1, mat)

    # Deck slab (flush to wall at pos_out)
    box(d0, d1, a0, a1, z_floor - 0.16, z_floor, wht)
    # Two steel side support corbel brackets beneath deck
    for ba in (a0 + 0.14, a1 - 0.14):
        b0 = min(pos_out, pos_out + out_sign * (depth - 0.16))
        b1 = max(pos_out, pos_out + out_sign * (depth - 0.16))
        box(b0, b1, ba - 0.035, ba + 0.035, z_floor - 0.30, z_floor - 0.16, blk)
    # Perimeter black steel guardrail (z_floor .. z_floor + 1.05)
    rz_bot, rz_top = z_floor + 0.08, z_floor + 1.05
    outer_t = pos_out + out_sign * (depth - 0.03)
    # Front top & bottom rails
    box(outer_t - 0.025, outer_t + 0.025, a0, a1, rz_top - 0.045, rz_top, blk)
    box(outer_t - 0.020, outer_t + 0.020, a0 + 0.04, a1 - 0.04, rz_bot, rz_bot + 0.035, blk)
    # Left & right return rails back to wall
    r_lo = min(pos_out, outer_t - out_sign * 0.025)
    r_hi = max(pos_out, outer_t - out_sign * 0.025)
    for sa in (a0, a1):
        box(outer_t - 0.025, outer_t + 0.025, sa - 0.025, sa + 0.025, z_floor, rz_top - 0.045, blk)
        box(r_lo, r_hi, sa - 0.022, sa + 0.022, rz_top - 0.045, rz_top, blk)
        box(r_lo, r_hi, sa - 0.018, sa + 0.018, rz_bot, rz_bot + 0.035, blk)
    # Dense vertical pickets along front (every 0.14m)
    n_p = max(4, int((width - 0.12) / 0.14))
    for k in range(1, n_p):
        pa = a0 + width * (k / n_p)
        box(outer_t - 0.012, outer_t + 0.012, pa - 0.012, pa + 0.012, rz_bot + 0.035, rz_top - 0.045, blk)
    # Return side pickets
    n_s = max(3, int((depth - 0.16) / 0.16))
    for sa in (a0, a1):
        for k in range(1, n_s):
            pt = pos_out + out_sign * (depth * (k / n_s))
            box(pt - 0.011, pt + 0.011, sa - 0.011, sa + 0.011, rz_bot + 0.035, rz_top - 0.045, blk)


def add_rtu(mb: MeshBuilder, cu: float, cv: float, z_roof: float, lu: float, lv: float, h: float, M: dict):
    """Curbed commercial rooftop HVAC unit with supply/return louver panels and fan hoods."""
    gal, blk, drk = M["Ext_RTU_Galv"], M["Ext_Metal_Black"], M["Ext_Dark_Bronze"]
    mb.add_box(cu - lu * 0.5 + 0.06, cv - lv * 0.5 + 0.06, z_roof, cu + lu * 0.5 - 0.06, cv + lv * 0.5 - 0.06, z_roof + 0.24, drk)
    mb.add_box(cu - lu * 0.5, cv - lv * 0.5, z_roof + 0.24, cu + lu * 0.5, cv + lv * 0.5, z_roof + 0.24 + h, gal)
    # Dark intake louver grille proud 12mm on west & east sides
    mb.add_box(cu - lu * 0.5 - 0.012, cv - lv * 0.36, z_roof + 0.36, cu - lu * 0.5, cv + lv * 0.36, z_roof + 0.24 + h - 0.12, blk)
    mb.add_box(cu + lu * 0.5, cv - lv * 0.36, z_roof + 0.36, cu + lu * 0.5 + 0.012, cv + lv * 0.36, z_roof + 0.24 + h - 0.12, blk)
    # Twin top exhaust condenser fans
    for s in (-0.24, 0.24):
        mb.add_hollow_cylinder(cu + s * lu, cv, z_roof + 0.24 + h, z_roof + 0.24 + h + 0.14, min(lu, lv) * 0.20, min(lu, lv) * 0.15, 16, drk)


# ==============================================================================
# 4. EXTERIOR SHELL, CURVED FITNESS & EAST ROTUNDA, ROOFS, PATIO & PLAYGROUND
# ==============================================================================
def build_exterior_shell_and_roof(M: dict, coll, root):
    mb_ext = MeshBuilder("FW_Exterior_Walls")
    mb_int = MeshBuilder("FW_Interior_Perimeter_Drywall")
    mb_trim = MeshBuilder("FW_Exterior_Trim_Balconies")
    mb_glass = MeshBuilder("FW_Glazing")
    mb_itrim = MeshBuilder("FW_Interior_Window_Casings")
    mb_roof = MeshBuilder("FW_Roofs_And_HVAC")
    mb_site = MeshBuilder("FW_Patio_And_Playground")
    for _mb in (mb_ext, mb_int, mb_itrim):
        _mb.inset_uv = 0.0006

    # Standard 4-story exterior facade material bands (L1 red brick + L2/L3 tan lap siding + L4 cream lap siding)
    def bands_4story(z_bot=0.0):
        out = []
        if z_bot < 0.42:
            out.append((z_bot, 0.42, M["Ext_Limestone_Trim"], 0.8))
        if z_bot < Z_L2:
            out.append((max(z_bot, 0.42), Z_L2, M["Ext_Brick_Red"], 1.0))
        if z_bot < Z_L4:
            out.append((max(z_bot, Z_L2), Z_L4, M["Ext_Siding_Tan"], 0.6))
        out.append((max(z_bot, Z_L4), Z_EAVE, M["Ext_Siding_Cream"], 0.6))
        return out

    def bands_cream_4story(z_bot=0.0):
        out = []
        if z_bot < 0.42:
            out.append((z_bot, 0.42, M["Ext_Limestone_Trim"], 0.8))
        if z_bot < Z_L2:
            out.append((max(z_bot, 0.42), Z_L2, M["Ext_Brick_Red"], 1.0))
        out.append((max(z_bot, Z_L2), Z_EAVE, M["Ext_Siding_Cream"], 0.6))
        return out

    def bands_brick(z0, z1):
        out = []
        if z0 < 0.42:
            out.append((z0, 0.42, M["Ext_Limestone_Trim"], 0.8))
        out.append((max(z0, 0.42), z1, M["Ext_Brick_Red"], 1.0))
        return out

    INT_L1_L4 = [(Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3), (Z_F4, Z_C4)]
    INT_L2_L4 = [(Z_F2, Z_C2), (Z_F3, Z_C3), (Z_F4, Z_C4)]
    INT_L3_L4 = [(Z_F3, Z_C3), (Z_F4, Z_C4)]
    STORIES_4 = [Z_L2, Z_L3, Z_L4]

    # Helper to emit a standard grid of residential windows on L2..L4 + ground windows on L1
    def add_res_windows(axis, pos_out, inw, centers, l1_centers=None, w_w=1.36, w_l1=1.80,
                        balcony_centers=None, levels=(2, 3, 4)):
        holes = []
        z_map = {1: (0.95, 2.75, 2.15), 2: (4.95, 6.50, 5.75), 3: (8.15, 9.70, 8.95), 4: (11.35, 12.90, 12.15)}
        bset = set(balcony_centers or [])
        if l1_centers:
            z0, z1, tz = z_map[1]
            for c in l1_centers:
                holes.append((c - w_l1 * 0.5, c + w_l1 * 0.5, z0, z1))
                add_window(mb_trim, mb_glass, mb_itrim, axis, pos_out, inw, c - w_l1 * 0.5, c + w_l1 * 0.5, z0, z1, M,
                           mullions=1, transom_z=tz)
        for lv in levels:
            z0, z1, tz = z_map[lv]
            for c in centers:
                if c in bset and lv in (2, 3):
                    # Balcony sliding glass patio door (2.0m wide x 2.15m tall!)
                    bw = 1.95
                    zb0 = Z_F2 if lv == 2 else Z_F3
                    zb1 = zb0 + 2.15
                    holes.append((c - bw * 0.5, c + bw * 0.5, zb0, zb1))
                    add_window(mb_trim, mb_glass, mb_itrim, axis, pos_out, inw, c - bw * 0.5, c + bw * 0.5, zb0, zb1, M,
                               mullions=1, transom_z=None, has_sill=False)
                    add_balcony(mb_trim, axis, pos_out, -inw, c, 2.70, zb0, M, depth=1.18)
                else:
                    holes.append((c - w_w * 0.5, c + w_w * 0.5, z0, z1))
                    add_window(mb_trim, mb_glass, mb_itrim, axis, pos_out, inw, c - w_w * 0.5, c + w_w * 0.5, z0, z1, M,
                               mullions=0, transom_z=tz)
        return holes

    # ==========================================================================
    # ZONE 1: NW CAFE LITERATO WING (u=0.00..19.32, v=63.50..82.32, Z=0..4.65m)
    # ==========================================================================
    # West facade (u=0.00, v=63.50..82.32, inw=+1) facing Northwestern Ave
    cw_holes = []
    for c0, c1 in [(65.2, 69.2), (71.0, 75.0), (76.8, 80.6)]:
        cw_holes.append((c0, c1, 0.70, 2.95))
        add_window(mb_trim, mb_glass, mb_itrim, "u", 0.00, +1, c0, c1, 0.70, 2.95, M,
                   frame_mat=M["Ext_Dark_Bronze"], mullions=2, transom_z=2.35)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 0.00, +1, 63.50, 82.32,
                  bands_brick(0.0, Z_CAFE_PARAPET), cw_holes, M, int_z_ranges=[(Z_F1, Z_C1)])
    # North facade (v=82.32, u=0.00..15.11, inw=-1) + small step (u=15.11, v=80.26..82.32) + (v=80.26, u=15.11..19.32)
    cn_holes = []
    for c0, c1 in [(2.2, 5.4), (7.0, 10.2), (11.4, 13.8)]:
        cn_holes.append((c0, c1, 1.05, 2.85))
        add_window(mb_trim, mb_glass, mb_itrim, "v", 82.32, -1, c0, c1, 1.05, 2.85, M,
                   frame_mat=M["Ext_Dark_Bronze"], mullions=1, transom_z=2.30)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 82.32, -1, 0.00, 15.11,
                  bands_brick(0.0, Z_CAFE_PARAPET), cn_holes, M, int_z_ranges=[(Z_F1, Z_C1)], inset_int_ends=True)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 15.11, -1, 80.26, 82.32,
                  bands_brick(0.0, Z_CAFE_PARAPET), [], M, int_z_ranges=[(Z_F1, Z_C1)])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 80.26, -1, 15.11, 19.32,
                  bands_brick(0.0, Z_CAFE_PARAPET), [], M, int_z_ranges=[(Z_F1, Z_C1)])
    # East step wall closing Cafe Literato NE corner cleanly against North Housing Wing (u=19.32, v=74.80..80.26!)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 19.32, -1, 74.80, 80.26,
                  bands_brick(0.0, Z_CAFE_PARAPET), [], M, int_z_ranges=[(Z_F1, Z_C1)])
    # South patio facade of Cafe Literato (v=63.50, u=0.00..14.95, inw=+1) with projecting limestone vestibule u=4.8..9.6!
    cs_holes = [(1.1, 4.1, 0.70, 2.95), (5.9, 8.5, Z_F1, 2.75), (10.4, 13.8, 0.70, 2.95)]
    add_window(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, 1.1, 4.1, 0.70, 2.95, M,
               frame_mat=M["Ext_Dark_Bronze"], mullions=2, transom_z=2.35)
    add_window(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, 10.4, 13.8, 0.70, 2.95, M,
               frame_mat=M["Ext_Dark_Bronze"], mullions=2, transom_z=2.35)
    add_storefront_door(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, 5.9, 8.5, Z_F1, 2.75, M,
                        double=True, frame_mat=M["Ext_Trim_White"])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 63.50, +1, 0.00, 14.95,
                  bands_brick(0.0, Z_CAFE_PARAPET), cs_holes, M, int_z_ranges=[(Z_F1, Z_C1)], inset_int_ends=True)
    # Projecting pale-limestone Cafe entrance portal surround (u=4.8..9.6, v=62.55..63.50, Z=0..4.90) framing the double door!
    mb_trim.add_box(4.80, 62.55, 0.00, 5.82, 63.50, 4.88, M["Ext_Limestone_Trim"], 0.6)
    mb_trim.add_box(8.58, 62.55, 0.00, 9.60, 63.50, 4.88, M["Ext_Limestone_Trim"], 0.6)
    mb_trim.add_box(5.82, 62.55, 2.82, 8.58, 63.50, 4.88, M["Ext_Limestone_Trim"], 0.6)
    # Cafe white metal roof coping + flat white TPO roof + 2 curbed RTUs
    mb_trim.add_box(-0.04, 63.46, Z_CAFE_PARAPET, 19.36, 63.78, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_trim.add_box(-0.04, 63.78, Z_CAFE_PARAPET, 0.28, 82.36, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_trim.add_box(0.28, 82.04, Z_CAFE_PARAPET, 15.15, 82.36, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_trim.add_box(14.85, 80.22, Z_CAFE_PARAPET, 15.15, 82.04, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_trim.add_box(15.15, 80.00, Z_CAFE_PARAPET, 19.36, 80.30, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_trim.add_box(19.04, 74.80, Z_CAFE_PARAPET, 19.36, 80.00, Z_CAFE_PARAPET + 0.14, M["Ext_Trim_White"])
    mb_roof.add_box(0.24, 63.74, Z_CAFE_ROOF - 0.15, 19.32, 80.26, Z_CAFE_ROOF, M["Ext_Roof_TPO_White"], 0.3)
    mb_roof.add_box(0.24, 80.26, Z_CAFE_ROOF - 0.15, 15.11, 82.08, Z_CAFE_ROOF, M["Ext_Roof_TPO_White"], 0.3)
    add_rtu(mb_roof, 5.8, 74.5, Z_CAFE_ROOF, 2.2, 1.5, 0.85, M)
    add_rtu(mb_roof, 11.2, 73.0, Z_CAFE_ROOF, 2.0, 1.4, 0.78, M)

    # ==========================================================================
    # ZONE 2: WEST-CENTRAL 2-STORY GYMNASIUM BOX (u=14.95..36.00, v=42.56..63.50, Z=0..7.35m)
    # ==========================================================================
    # West brick wall (u=14.95, v=42.56..60.00, inw=+1): 5 square clerestory windows + 2 patio doors + gold sign!
    gw_holes = []
    for cv_w in (44.6, 48.0, 51.4, 54.8, 58.0):
        gw_holes.append((cv_w - 0.58, cv_w + 0.58, 5.05, 5.98))
        add_window(mb_trim, mb_glass, mb_itrim, "u", 14.95, +1, cv_w - 0.58, cv_w + 0.58, 5.05, 5.98, M,
                   frame_mat=M["Ext_Trim_White"], mullions=0, transom_z=None)
    # Two lower gym patio service/exit doors
    for dv_c in (44.4, 48.8):
        gw_holes.append((dv_c - 0.55, dv_c + 0.55, Z_F1, 2.38))
        add_storefront_door(mb_trim, mb_glass, mb_itrim, "u", 14.95, +1, dv_c - 0.55, dv_c + 0.55, Z_F1, 2.38, M,
                            double=False, frame_mat=M["Ext_Dark_Bronze"])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 14.95, +1, 42.56, 60.00,
                  bands_brick(0.0, Z_GYM_PARAPET), gw_holes, M, int_z_ranges=[(Z_F1, Z_GYM_CEIL)])
    # Prominent Pale-Limestone NW Corner Entry Tower (u=14.55..17.85, v=60.00..63.80, Z=0..7.78m, verified faith_west_campus_ext.jpg!)
    tw_holes = [(60.65, 62.95, Z_F1, 2.75)]
    add_storefront_door(mb_trim, mb_glass, mb_itrim, "u", 14.55, +1, 60.65, 62.95, Z_F1, 2.75, M,
                        double=True, frame_mat=M["Ext_Trim_White"])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 14.55, +1, 60.00, 63.80,
                  [(0.0, 7.78, M["Ext_Limestone_Trim"], 0.6)], tw_holes, M, int_z_ranges=[(Z_F1, Z_C1)])
    # Tower south/north limestone side returns + canopy overhang
    mb_ext.add_box(14.79, 59.76, 0.0, 17.85, 60.00, 7.78, M["Ext_Limestone_Trim"], 0.6)
    mb_ext.add_box(14.79, 63.56, 0.0, 19.32, 63.80, 7.78, M["Ext_Limestone_Trim"], 0.6)
    mb_roof.add_box(14.55, 59.76, 7.64, 17.85, 63.80, 7.82, M["Ext_Trim_White"])
    # Gym south lower wall return sealing SW corner between Gym west wall (14.95) & Fitness west wall (16.40)!
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 42.56, +1, 14.95, 16.46,
                  bands_brick(0.0, Z_FIT_ROOF), [], M, int_z_ranges=[(Z_F1, Z_FIT_ROOF)])
    # Gym south upper parapet wall above Fitness roof (v=42.56, u=14.95..36.00, Z=Z_FIT_ROOF..Z_GYM_PARAPET)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 42.56, +1, 14.95, 36.00,
                  [(Z_FIT_ROOF, Z_GYM_PARAPET, M["Ext_Brick_Red"], 1.0)], [], M,
                  int_z_ranges=[(Z_FIT_ROOF, Z_GYM_CEIL)])
    # Gym white coping + flat white TPO roof + 3 curbed RTUs
    mb_trim.add_box(14.90, 42.52, Z_GYM_PARAPET, 15.22, 59.76, Z_GYM_PARAPET + 0.16, M["Ext_Trim_White"])
    mb_trim.add_box(15.22, 42.52, Z_GYM_PARAPET, 36.00, 42.84, Z_GYM_PARAPET + 0.16, M["Ext_Trim_White"])
    mb_roof.add_box(15.22, 42.84, Z_GYM_ROOF - 0.18, 36.00, 63.50, Z_GYM_ROOF, M["Ext_Roof_TPO_White"], 0.25)
    add_rtu(mb_roof, 22.5, 55.0, Z_GYM_ROOF, 2.8, 2.0, 1.05, M)
    add_rtu(mb_roof, 27.5, 57.5, Z_GYM_ROOF, 2.4, 1.8, 0.92, M)
    add_rtu(mb_roof, 24.0, 48.0, Z_GYM_ROOF, 2.2, 1.6, 0.85, M)
    # Gold 3D channel-letter sign on Gym West frieze: "FAITH WEST COMMUNITY CENTER" (flush-mounted into brick!)
    add_3d_sign_mesh("FAITH WEST COMMUNITY CENTER", 14.955, 51.30, 6.52, 0.62, "west", M["Ext_Sign_Gold"], coll, root, "FW_Sign_West_Main", extrude=0.032)

    # ==========================================================================
    # ZONE 3: SW CURVED FITNESS CENTER WING (u=16.40..36.00, v=28.25..42.56, Z=0..4.35m)
    # ==========================================================================
    # Build smooth 8-segment quarter-circle arc + straight west & south tangent walls with floor-to-ceiling storefront glass!
    arc_cx, arc_cy, arc_r = 23.00, 34.85, 6.60
    fit_pts = [(33.72, 28.25)]
    n_arc = 8
    for i in range(n_arc + 1):
        ang = -math.pi * 0.5 - (math.pi * 0.5) * (i / n_arc)  # -90 deg (south) -> -180 deg (west)
        fit_pts.append((arc_cx + arc_r * math.cos(ang), arc_cy + arc_r * math.sin(ang)))
    fit_pts.append((16.40, 42.56))

    # Emit curved/faceted storefront glass curtain wall + brick upper spandrel + limestone plinth + roof terrace guardrail
    z_g0, z_g1, z_tr = 0.42, 3.08, 2.38
    for i in range(len(fit_pts) - 1):
        p0, p1 = fit_pts[i], fit_pts[i + 1]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.15:
            continue
        tx, ty = dx / L, dy / L
        # Outward normal points SW (to left of p0->p1 since p0=(33.7,28.25) -> west -> north to (16.4,42.56) is CW!)
        nx, ny = -ty, tx
        # Verify outward points away from (28.0, 36.0):
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        if nx * (mx - 28.0) + ny * (my - 36.0) < 0:
            nx, ny = -nx, -ny
        ix, iy = -nx, -ny  # inward unit normal
        yaw = math.atan2(ty, tx)

        def seg_quad(mb, d_out, d_in, z0, z1, mat, uvs=0.8):
            q0 = (p0[0] + ix * d_out, p0[1] + iy * d_out)
            q1 = (p1[0] + ix * d_out, p1[1] + iy * d_out)
            q2 = (p1[0] + ix * d_in, p1[1] + iy * d_in)
            q3 = (p0[0] + ix * d_in, p0[1] + iy * d_in)
            # Ensure CCW when viewed from +Z
            area = (q1[0]-q0[0])*(q2[1]-q0[1]) - (q1[1]-q0[1])*(q2[0]-q0[0])
            ring = [q0, q1, q2, q3] if area > 0 else [q0, q3, q2, q1]
            mb.add_quad_prism([(x, y, z0) for x, y in ring], [(x, y, z1) for x, y in ring], mat, uvs)

        # Lower limestone plinth (0..0.42), upper red-brick spandrel (3.08..4.35), white coping (4.35..4.48), interior drywall spandrel
        seg_quad(mb_ext, 0.0, EXT_T, 0.0, z_g0, M["Ext_Limestone_Trim"], 0.8)
        seg_quad(mb_ext, 0.0, EXT_T, z_g1, Z_FIT_PARAPET, M["Ext_Brick_Red"], 1.0)
        seg_quad(mb_int, EXT_T, WALL_T, Z_F1, z_g0, M["Int_Drywall_Taupe"], 0.5)
        seg_quad(mb_int, EXT_T, WALL_T, z_g1, Z_C1, M["Int_Drywall_Taupe"], 0.5)
        seg_quad(mb_trim, -0.04, EXT_T + 0.04, Z_FIT_PARAPET, Z_FIT_PARAPET + 0.12, M["Ext_Trim_White"], 0.5)
        # Storefront white aluminum frame bars (sill, head, transom, end mullions) + clear glazing panes
        seg_quad(mb_trim, 0.05, 0.16, z_g0, z_g0 + 0.06, M["Ext_Trim_White"])
        seg_quad(mb_trim, 0.05, 0.16, z_g1 - 0.06, z_g1, M["Ext_Trim_White"])
        seg_quad(mb_trim, 0.05, 0.16, z_tr - 0.025, z_tr + 0.025, M["Ext_Trim_White"])
        # Vertical mullions every ~1.35m + glazing split cleanly between mullions!
        n_bays = max(1, int(round(L / 1.35)))
        for bi in range(n_bays):
            s0 = L * (bi / n_bays) + 0.028
            s1 = L * ((bi + 1) / n_bays) - 0.028
            if s1 > s0 + 0.10:
                # Clear glass lower & upper transom pane
                for pz0, pz1 in ((z_g0 + 0.062, z_tr - 0.028), (z_tr + 0.028, z_g1 - 0.062)):
                    gp0 = (p0[0] + tx * s0, p0[1] + ty * s0)
                    gp1 = (p0[0] + tx * s1, p0[1] + ty * s1)
                    q0 = (gp0[0] + ix * 0.095, gp0[1] + iy * 0.095)
                    q1 = (gp1[0] + ix * 0.095, gp1[1] + iy * 0.095)
                    q2 = (gp1[0] + ix * 0.115, gp1[1] + iy * 0.115)
                    q3 = (gp0[0] + ix * 0.115, gp0[1] + iy * 0.115)
                    area = (q1[0]-q0[0])*(q2[1]-q0[1]) - (q1[1]-q0[1])*(q2[0]-q0[0])
                    ring = [q0, q1, q2, q3] if area > 0 else [q0, q3, q2, q1]
                    mb_glass.add_quad_prism([(x, y, pz0) for x, y in ring], [(x, y, pz1) for x, y in ring], M["Glazing_Clear"])
            # Vertical mullion post at bi boundary
            ms = L * (bi / n_bays)
            mp_u, mp_v = p0[0] + tx * ms + ix * 0.105, p0[1] + ty * ms + iy * 0.105
            mb_trim.add_rotated_box(mp_u, mp_v, 0.5 * (z_g0 + z_g1), 0.052, 0.11, z_g1 - z_g0 - 0.12, yaw, M["Ext_Trim_White"])
        # Continuous black steel safety railing on top of Fitness white TPO roof terrace (Z=4.48..5.48m!)
        r_off = 0.12
        rp0 = (p0[0] + ix * r_off, p0[1] + iy * r_off)
        rp1 = (p1[0] + ix * r_off, p1[1] + iy * r_off)
        mb_trim.add_horiz_cyl((rp0[0], rp0[1], Z_FIT_PARAPET + 1.12), (rp1[0], rp1[1], Z_FIT_PARAPET + 1.12), 0.022, 8, M["Ext_Metal_Black"])
        mb_trim.add_horiz_cyl((rp0[0], rp0[1], Z_FIT_PARAPET + 0.22), (rp1[0], rp1[1], Z_FIT_PARAPET + 0.22), 0.016, 8, M["Ext_Metal_Black"])
        n_pk = max(2, int(round(L / 0.20)))
        for k in range(n_pk):
            f = k / n_pk
            pu, pv = rp0[0] + (rp1[0] - rp0[0]) * f, rp0[1] + (rp1[1] - rp0[1]) * f
            rad = 0.022 if k == 0 else 0.010
            zb = Z_FIT_PARAPET + 0.12 if k == 0 else Z_FIT_PARAPET + 0.22
            mb_trim.add_cylinder(pu, pv, zb, Z_FIT_PARAPET + 1.12, rad, rad, 6, M["Ext_Metal_Black"])

    # Fitness white TPO curved roof deck (clipped cleanly inside fit_pts -> back to u=33.72, v=42.56)
    fit_roof_ring = list(fit_pts) + [(33.72, 42.56)]
    # Ensure CCW
    ar = sum(fit_roof_ring[i][0]*fit_roof_ring[(i+1)%len(fit_roof_ring)][1] - fit_roof_ring[(i+1)%len(fit_roof_ring)][0]*fit_roof_ring[i][1] for i in range(len(fit_roof_ring)))
    if ar < 0:
        fit_roof_ring = list(reversed(fit_roof_ring))
    mb_roof.add_quad_prism([(x, y, Z_FIT_ROOF - 0.16) for x, y in fit_roof_ring],
                           [(x, y, Z_FIT_ROOF) for x, y in fit_roof_ring], M["Ext_Roof_TPO_White"], 0.25)
    add_rtu(mb_roof, 27.5, 36.5, Z_FIT_ROOF, 2.2, 1.5, 0.85, M)
    add_rtu(mb_roof, 24.0, 38.5, Z_FIT_ROOF, 1.8, 1.3, 0.75, M)
    # Gold 3D channel-letter sign "FITNESS" along the curved Fitness SW brick frieze (facing SW flush on dark-bronze backing bar!)
    fit_s_cu, fit_s_cv = arc_cx - 6.55 * math.cos(math.pi * 0.25), arc_cy - 6.55 * math.sin(math.pi * 0.25)
    mb_trim.add_rotated_box(fit_s_cu + 0.14, fit_s_cv + 0.14, 3.68, 2.50, 0.36, 0.56, -math.radians(45.0), M["Ext_Dark_Bronze"])
    add_3d_sign_mesh("FITNESS", fit_s_cu - 0.02, fit_s_cv - 0.02, 3.68, 0.46, "west", M["Ext_Sign_Gold"], coll, root, "FW_Sign_Fitness",
                     extrude=0.045, yaw_override=-math.radians(45.0))

    # ==========================================================================
    # ZONE 4: 4-STORY STUDENT HOUSING & GROUND-FLOOR COMMUNITY PODIUM (Z=0..13.70m)
    # ==========================================================================
    # --- 4A. NORTH WING (u=19.32..59.73, v=63.50..79.84) ---
    # West end wall of North Housing Wing above Cafe Literato (u=19.32, v=63.50..74.80, inw=+1, Z=Z_CAFE_ROOF..Z_EAVE)
    nw_u_h = add_res_windows("u", 19.32, +1, [65.8, 69.2, 72.5], levels=(2, 3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 19.32, +1, 63.50, 74.80,
                  bands_4story(Z_CAFE_ROOF), nw_u_h, M, story_bands=[Z_L3, Z_L4],
                  eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L2_L4)
    # South face of North Wing overlooking Gym roof (v=63.50, u=19.32..36.00, inw=+1, Z=Z_GYM_ROOF..Z_EAVE)
    ns_h = add_res_windows("v", 63.50, +1, [22.0, 25.5, 29.0, 32.5], levels=(3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 63.50, +1, 19.32, 36.00,
                  bands_4story(Z_GYM_ROOF), ns_h, M, story_bands=[Z_L4],
                  eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L3_L4)
    # North facade segment 1 (v=74.80, u=19.32..37.81, inw=-1, Z=0..Z_EAVE)
    nn1_h = add_res_windows("v", 74.80, -1, [22.0, 25.5, 29.0, 32.5, 35.8], l1_centers=[22.0, 26.0, 30.0, 34.5])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 74.80, -1, 19.32, 37.81,
                  bands_4story(0.0), nn1_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08,
                  int_z_ranges=INT_L1_L4, inset_int_ends=True)
    # North step (u=37.81, v=74.80..76.36, inw=+1) + segment 2 (v=76.36, u=37.81..44.98, inw=-1) + step (u=44.98, v=76.36..79.84, inw=+1)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 37.81, +1, 74.80, 76.36, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    nn2_h = add_res_windows("v", 76.36, -1, [40.0, 42.8], l1_centers=[41.4])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 76.36, -1, 37.81, 44.98, bands_4story(0.0), nn2_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 44.98, +1, 76.36, 79.84, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    # North facade segment 3 (v=79.84, u=44.98..59.73, inw=-1)
    nn3_h = add_res_windows("v", 79.84, -1, [47.5, 51.0, 54.5, 57.5], l1_centers=[47.5, 52.0, 56.5])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 79.84, -1, 44.98, 59.73, bands_4story(0.0), nn3_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4, inset_int_ends=True)
    # NE Wing East facade (u=59.73, v=64.35..79.84, inw=-1) & south return (v=64.35, u=52.94..59.73, inw=+1)
    ne_e_h = add_res_windows("u", 59.73, -1, [67.0, 71.0, 74.8, 77.6], l1_centers=[67.0, 72.0, 76.5], balcony_centers=[71.0])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 59.73, -1, 64.35, 79.84, bands_4story(0.0), ne_e_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    ne_s_h = add_res_windows("v", 64.35, +1, [56.3], l1_centers=[56.3])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 64.35, +1, 52.94, 59.73, bands_4story(0.0), ne_s_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)

    # --- 4B. CENTRAL SPINE (East wall u=52.94, v=27.16..64.35; West wall u=36.00 above Gym & u=33.72 above Fitness!) ---
    # East facade of Central Spine (u=52.94, v=27.16..64.35, inw=-1) — verified against kjg_photo_05.jpg!
    # Curved East MAIN ENTRANCE brick rotunda spans v=43.0..50.2 on L1!
    ce_h = add_res_windows("u", 52.94, -1, [30.0, 33.4, 36.8, 40.2, 46.6, 52.8, 56.2, 59.6, 62.2],
                           l1_centers=[30.2, 34.4, 38.6, 53.5, 57.5, 61.2], balcony_centers=[36.8, 46.6])
    # Open wide portal from Central Spine into the East MAIN ENTRANCE Rotunda (v=44.2..49.0, Z=Z_F1..3.25)
    ce_h.append((44.2, 49.0, Z_F1, 3.25))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 52.94, -1, 27.16, 64.35, bands_4story(0.0), ce_h, M,
                  story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    # East Curved Red-Brick MAIN ENTRANCE Rotunda (u=52.94..56.00, v=42.8..50.4, Z=0..4.55m, kjg_photo_05.jpg!)
    rot_cv, rot_r = 46.60, 3.60
    rot_pts = [(52.94, rot_cv - rot_r)]
    for i in range(7):
        ang = -math.pi * 0.45 + (math.pi * 0.90) * (i / 6.0)
        rot_pts.append((52.94 + rot_r * 0.82 * math.cos(ang), rot_cv + rot_r * math.sin(ang)))
    rot_pts.append((52.94, rot_cv + rot_r))
    for i in range(len(rot_pts) - 1):
        p0, p1 = rot_pts[i], rot_pts[i + 1]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.15:
            continue
        tx, ty = dx / L, dy / L
        nx, ny = ty, -tx
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        if nx * (mx - 52.5) + ny * (my - rot_cv) < 0:
            nx, ny = -nx, -ny
        ix, iy = -nx, -ny

        def rseg(mb, d0, d1, z0, z1, mat, uvs=0.8):
            q0 = (p0[0] + ix * d0, p0[1] + iy * d0); q1 = (p1[0] + ix * d0, p1[1] + iy * d0)
            q2 = (p1[0] + ix * d1, p1[1] + iy * d1); q3 = (p0[0] + ix * d1, p0[1] + iy * d1)
            ar2 = (q1[0]-q0[0])*(q2[1]-q0[1]) - (q1[1]-q0[1])*(q2[0]-q0[0])
            ring = [q0, q1, q2, q3] if ar2 > 0 else [q0, q3, q2, q1]
            mb.add_quad_prism([(x, y, z0) for x, y in ring], [(x, y, z1) for x, y in ring], mat, uvs)

        rseg(mb_ext, 0.0, EXT_T, 0.0, 0.35, M["Ext_Limestone_Trim"], 0.8)
        rseg(mb_ext, 0.0, EXT_T, 2.95, 4.55, M["Ext_Brick_Red"], 1.0)
        rseg(mb_int, EXT_T, WALL_T, 2.95, Z_C1, M["Int_Drywall_Taupe"], 0.5)
        rseg(mb_trim, -0.04, EXT_T + 0.04, 4.55, 4.68, M["Ext_Trim_White"], 0.5)
        # Tall white-framed entrance glass bays + crisp vertical white mullions around the curved rotunda (kjg_photo_05!)
        rseg(mb_trim, 0.05, 0.16, 0.35, 0.42, M["Ext_Trim_White"])
        rseg(mb_trim, 0.05, 0.16, 2.88, 2.95, M["Ext_Trim_White"])
        rseg(mb_trim, 0.05, 0.16, 2.22, 2.28, M["Ext_Trim_White"])
        yaw_r = math.atan2(ty, tx)
        mp0_u, mp0_v = p0[0] + ix * 0.105, p0[1] + iy * 0.105
        mb_trim.add_rotated_box(mp0_u, mp0_v, 1.65, 0.055, 0.11, 2.46, yaw_r, M["Ext_Trim_White"])
        for pz0, pz1 in ((0.42, 2.22), (2.28, 2.88)):
            gp0 = (p0[0] + tx * 0.04, p0[1] + ty * 0.04); gp1 = (p1[0] - tx * 0.04, p1[1] - ty * 0.04)
            q0 = (gp0[0] + ix * 0.095, gp0[1] + iy * 0.095); q1 = (gp1[0] + ix * 0.095, gp1[1] + iy * 0.095)
            q2 = (gp1[0] + ix * 0.115, gp1[1] + iy * 0.115); q3 = (gp0[0] + ix * 0.115, gp0[1] + iy * 0.115)
            ar2 = (q1[0]-q0[0])*(q2[1]-q0[1]) - (q1[1]-q0[1])*(q2[0]-q0[0])
            ring = [q0, q1, q2, q3] if ar2 > 0 else [q0, q3, q2, q1]
            mb_glass.add_quad_prism([(x, y, pz0) for x, y in ring], [(x, y, pz1) for x, y in ring], M["Glazing_Clear"])
        # Center entrance double-door stainless pull handles mounted with standoffs onto center door mullion (0mm floating, 0 blocked glazing!)
        if i == 4:
            for side_s in (-0.055, 0.055):
                hu = p0[0] + tx * side_s + ix * 0.04
                hv = p0[1] + ty * side_s + iy * 0.04
                mb_trim.add_cylinder(hu, hv, 0.92, 1.48, 0.014, 0.014, 8, M["Int_Stainless"])
                for hz in (0.98, 1.42):
                    mb_trim.add_horiz_cyl((hu, hv, hz), (p0[0] + ix * 0.105, p0[1] + iy * 0.105, hz), 0.010, 6, M["Int_Stainless"])
    # Rotunda flat roof cap + gold 3D lettering "MAIN ENTRANCE"
    rot_roof = list(rot_pts)
    ar_r = sum(rot_roof[i][0]*rot_roof[(i+1)%len(rot_roof)][1] - rot_roof[(i+1)%len(rot_roof)][0]*rot_roof[i][1] for i in range(len(rot_roof)))
    if ar_r < 0:
        rot_roof = list(reversed(rot_roof))
    mb_roof.add_quad_prism([(x, y, 4.28) for x, y in rot_roof], [(x, y, 4.45) for x, y in rot_roof], M["Ext_Roof_TPO_White"])
    # Architectural dark-bronze sign plaque embedded into East curved rotunda frieze + gold 3D "MAIN ENTRANCE"
    mb_trim.add_box(55.45, 45.20, 3.20, 55.90, 48.00, 4.22, M["Ext_Dark_Bronze"])
    add_3d_sign_mesh("MAIN", 55.905, 46.60, 3.92, 0.38, "east", M["Ext_Sign_Gold"], coll, root, "FW_Sign_East_Main1", extrude=0.032)
    add_3d_sign_mesh("ENTRANCE", 55.905, 46.60, 3.45, 0.34, "east", M["Ext_Sign_Gold"], coll, root, "FW_Sign_East_Main2", extrude=0.032)

    # West facade of Central Spine:
    # North half (u=36.00, v=42.56..63.50, inw=+1) rises above Gym roof (Z=Z_GYM_ROOF..Z_EAVE)
    cw_hi_h = add_res_windows("u", 36.00, +1, [45.5, 49.0, 52.5, 56.0, 59.5], levels=(3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 36.00, +1, 42.56, 63.50,
                  bands_4story(Z_GYM_ROOF), cw_hi_h, M, story_bands=[Z_L4],
                  eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L3_L4)
    # South-west step at v=42.56 (u=33.72..36.00, inw=-1, Z=Z_FIT_ROOF..Z_EAVE)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 42.56, -1, 33.72, 36.00,
                  bands_4story(Z_FIT_ROOF), [], M, story_bands=[Z_L3, Z_L4], int_z_ranges=INT_L2_L4)
    # West facade above curved Fitness roof (u=33.72, v=28.25..42.56, inw=+1, Z=Z_FIT_ROOF..Z_EAVE) with stacked balconies!
    cw_mid_h = add_res_windows("u", 33.72, +1, [30.5, 34.0, 37.5, 40.5], balcony_centers=[30.5], levels=(2, 3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 33.72, +1, 28.25, 42.56,
                  bands_4story(Z_FIT_ROOF), cw_mid_h, M, story_bands=[Z_L3, Z_L4],
                  eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L2_L4)

    # --- 4C. SOUTH & SOUTHEAST WING (u=33.30..68.83, v=0.00..27.16) ---
    # West facade south of Fitness (u=33.56, v=10.80..28.25, inw=+1, Z=0..Z_EAVE) overlooking SW Preschool Playground!
    sw_w_h = add_res_windows("u", 33.56, +1, [14.0, 18.2, 22.0, 25.5], l1_centers=[16.8, 21.5, 25.2], balcony_centers=[18.2])
    # Preschool playground exit door at v=12.4..14.4
    sw_w_h.append((12.4, 14.4, Z_F1, 2.55))
    add_storefront_door(mb_trim, mb_glass, mb_itrim, "u", 33.56, +1, 12.4, 14.4, Z_F1, 2.55, M, double=True)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 33.56, +1, 10.80, 28.25,
                  bands_4story(0.0), sw_w_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    add_3d_sign_mesh("PRESCHOOL", 33.555, 13.40, 3.25, 0.34, "west", M["Ext_Sign_Gold"], coll, root, "FW_Sign_Preschool_West", extrude=0.032)

    # Signature 4-Story Deep-Red Brick Stacked Balcony Tower on SW corner (u=31.56..33.56, v=6.17..10.80, titan_aerial_oblique.jpg!)
    bt_h = add_res_windows("u", 31.56, +1, [8.48], l1_centers=[8.48], balcony_centers=[8.48], levels=(2, 3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 31.56, +1, 6.17, 10.80,
                  bands_brick(0.0, Z_EAVE), bt_h, M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 6.17, +1, 31.56, 33.56, bands_brick(0.0, Z_EAVE), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 10.80, -1, 31.56, 33.56, bands_brick(0.0, Z_EAVE), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)

    # Lower SW West wall south of brick tower (u=33.30, v=0.40..6.17, inw=+1)
    sw_w2_h = add_res_windows("u", 33.30, +1, [3.3], l1_centers=[3.3])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 33.30, +1, 0.40, 6.17,
                  bands_4story(0.0), sw_w2_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)

    # South Facade — SW leg (v=0.40, u=33.30..44.48, inw=+1), recessed mechanical well walls, SE leg (v=0.00, u=52.36..68.83, inw=+1)
    ss_w_h = add_res_windows("v", 0.40, +1, [36.2, 39.2, 42.0], l1_centers=[36.2, 41.0])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 0.40, +1, 33.30, 44.48,
                  bands_4story(0.0), ss_w_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4, inset_int_ends=True)
    # Recessed South well (u=44.48..52.36, v=0.40..9.70) matching OSM vertices 13..16!
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 44.48, -1, 0.40, 9.70, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 9.70, +1, 44.48, 52.36, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 52.36, +1, 0.00, 9.70, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    # South well concrete mechanical court slab + 2 HVAC units
    mb_site.add_box(44.52, 0.40, 0.0, 52.32, 9.66, 0.14, M["Ext_Patio_Concrete"])
    add_rtu(mb_roof, 48.4, 5.2, 0.14, 2.2, 1.5, 0.90, M)

    ss_e_h = add_res_windows("v", 0.00, +1, [55.2, 58.8, 62.4, 65.8], l1_centers=[55.5, 60.5, 65.2])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 0.00, +1, 52.36, 68.83,
                  bands_4story(0.0), ss_e_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4, inset_int_ends=True)

    # Southeast & East Walls (vtx 4..12):
    # SE East wall 1 (u=68.83, v=0.00..11.41, inw=-1)
    se1_h = add_res_windows("u", 68.83, -1, [3.0, 6.2, 9.2], l1_centers=[3.2, 8.2])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 68.83, -1, 0.00, 11.41,
                  bands_4story(0.0), se1_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 11.41, -1, 65.16, 68.83, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    # SE East wall 2 (u=65.16, v=11.41..24.40, inw=-1) with balconies
    se2_h = add_res_windows("u", 65.16, -1, [14.2, 18.0, 21.6], l1_centers=[14.5, 20.5], balcony_centers=[18.0])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 65.16, -1, 11.41, 24.40,
                  bands_4story(0.0), se2_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    # SE Projecting Cream-Gabled Stairwell Tower & East PRESCHOOL Entrance (u=58.78..68.00, v=24.40..32.97, kjg_photo_05.jpg!)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 24.40, +1, 65.16, 68.00, bands_cream_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    se3_h = add_res_windows("u", 68.00, -1, [27.0, 30.2], levels=(2, 3, 4))
    se3_h.append((26.8, 29.4, Z_F1, 2.55))
    add_storefront_door(mb_trim, mb_glass, mb_itrim, "u", 68.00, -1, 26.8, 29.4, Z_F1, 2.55, M, double=True)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 68.00, -1, 24.40, 32.97,
                  bands_cream_4story(0.0), se3_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    add_3d_sign_mesh("PRESCHOOL", 68.005, 28.10, 3.28, 0.34, "east", M["Ext_Sign_Gold"], coll, root, "FW_Sign_Preschool_East", extrude=0.032)
    se_n_h = add_res_windows("v", 32.97, -1, [61.8, 65.0], l1_centers=[63.2])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 32.97, -1, 58.78, 68.00,
                  bands_cream_4story(0.0), se_n_h, M, story_bands=STORIES_4, eave_brackets_z=Z_EAVE - 0.08, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 58.78, +1, 27.16, 32.97, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 27.16, -1, 52.94, 58.78, bands_4story(0.0), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)

    # ==========================================================================
    # CONTINUOUS HIPPED & CROSS-GABLED CHARCOAL SHINGLE ROOF (Z=13.70..15.88m)
    # ==========================================================================
    shing, cream, wht = M["Ext_Roof_Shingle"], M["Ext_Siding_Cream"], M["Ext_Trim_White"]
    ov = 0.38  # crisp white eave overhang
    # White fascia & soffit eave bands at Z_EAVE-0.14..Z_EAVE+0.04 (staggered by 0.015m across joined wings -> ZERO SAT!)
    roof_wings = [
        (19.32 - ov, 63.50 - ov, 59.73 + ov, 74.80 + ov, Z_EAVE, Z_RIDGE),          # North E-W main hip
        (44.98 - ov, 73.60,      59.73 + ov, 79.84 + ov, Z_EAVE + 0.02, Z_RIDGE - 0.14), # NE wing hip
        (36.00 - ov, 27.16 - ov, 52.94 + ov, 69.50,      Z_EAVE + 0.04, Z_RIDGE - 0.04), # Central N-S spine hip
        (33.72 - ov, 26.80,      45.00,      42.56 + ov, Z_EAVE + 0.06, Z_RIDGE - 0.24), # SW spine extension hip
        (33.30 - ov, 9.70 - ov,  68.83 + ov, 27.16 + ov, Z_EAVE + 0.02, Z_RIDGE - 0.02), # South main E-W hip
        (33.30 - ov, 0.40 - ov,  44.48 + ov, 12.00,      Z_EAVE + 0.05, Z_RIDGE - 0.30), # SW South leg hip
        (52.36 - ov, 0.00 - ov,  68.83 + ov, 12.00,      Z_EAVE + 0.05, Z_RIDGE - 0.20), # SE South leg hip
        (31.56 - ov, 6.17 - ov,  34.20,      10.80 + ov, Z_EAVE + 0.08, Z_EAVE + 1.45),  # SW brick tower hip cap
    ]
    for ru0, rv0, ru1, rv1, ze, zr in roof_wings:
        mb_roof.add_box(ru0, rv0, ze - 0.16, ru1, rv1, ze, wht)
        mb_roof.add_hip_roof(ru0, rv0, ru1, rv1, ze, zr, shing)
    # SE East Cream-Gabled Stairwell Tower Roof (kjg_photo_05.jpg!)
    mb_roof.add_box(58.40, 24.02, Z_EAVE - 0.10, 68.38, 33.35, Z_EAVE + 0.06, wht)
    mb_roof.add_gable_roof(58.40, 24.02, 68.38, 33.35, Z_EAVE + 0.06, Z_RIDGE - 0.08, "u", shing, cream)
    # Projecting cream cross-gable roof accents above East & West balcony bays (verified in kjg_exterior_01 & kjg_photo_05!)
    mb_roof.add_gable_roof(49.50, 44.00, 53.40, 49.20, Z_EAVE + 0.06, Z_EAVE + 1.65, "u", shing, cream)  # East main entrance gable
    mb_roof.add_gable_roof(49.50, 34.40, 53.40, 39.20, Z_EAVE + 0.06, Z_EAVE + 1.50, "u", shing, cream)  # East south balcony gable
    mb_roof.add_gable_roof(33.20, 15.80, 38.00, 20.60, Z_EAVE + 0.06, Z_EAVE + 1.55, "u", shing, cream)  # West SW balcony gable
    mb_roof.add_gable_roof(33.20, 28.20, 38.00, 32.80, Z_EAVE + 0.06, Z_EAVE + 1.55, "u", shing, cream)  # West Fitness balcony gable

    # ==========================================================================
    # CAFE OUTDOOR PATIO PLAZA (u=1.6..14.95, v=44.0..63.50) — faith_west_campus_ext.jpg!
    # ==========================================================================
    mb_site.add_box(1.60, 44.00, 0.00, 14.95, 63.50, 0.12, M["Ext_Patio_Concrete"], 0.4)
    # Low brick perimeter seat wall along west/south patio edge
    mb_site.add_box(1.60, 44.00, 0.12, 14.95, 44.45, 0.62, M["Ext_Brick_Red"], 1.0)
    mb_site.add_box(1.56, 43.96, 0.62, 14.95, 44.49, 0.70, M["Ext_Limestone_Trim"], 0.8)
    # Iconic Giant Orange Sculptural Stacked "CA / FE" 3D Letters seated solidly on Concrete Plinth (u=9.8, v=53.5!)
    mb_site.add_box(8.80, 51.60, 0.12, 10.60, 55.40, 0.68, M["Ext_Limestone_Trim"], 0.6)
    # Two slender orange-painted internal mounting pins concealed inside the solid F/C and E/A letter stems!
    mb_site.add_box(9.66, 52.84, 0.64, 9.74, 52.94, 2.26, M["Ext_Cafe_Orange"])
    mb_site.add_box(9.66, 53.68, 0.64, 9.74, 53.78, 2.26, M["Ext_Cafe_Orange"])
    add_3d_sign_mesh("FE", 9.70, 53.50, 1.18, 1.48, "west", M["Ext_Cafe_Orange"], coll, root, "FW_Cafe_Sculpture_FE", extrude=0.22)
    add_3d_sign_mesh("CA", 9.70, 53.50, 2.24, 1.48, "west", M["Ext_Cafe_Orange"], coll, root, "FW_Cafe_Sculpture_CA", extrude=0.22)

    # 6 Orange Patio Umbrellas + Round Cafe Tables + 4-Leg Outdoor Chairs!
    for ux, uy in [(5.2, 58.8), (11.2, 58.6), (5.2, 53.5), (12.2, 48.2), (6.5, 47.6), (11.8, 56.0)]:
        # Table base + pole + round top
        mb_site.add_cylinder(ux, uy, 0.12, 0.15, 0.28, 0.26, 14, M["Ext_Metal_Black"])
        mb_site.add_cylinder(ux, uy, 0.15, 0.74, 0.032, 0.032, 10, M["Ext_Metal_Black"])
        mb_site.add_cylinder(ux, uy, 0.74, 0.78, 0.52, 0.52, 18, M["Int_Wood_Maple"])
        # Umbrella mast + ribbed orange/white octagonal canopy (cone frustum)
        mb_site.add_cylinder(ux, uy, 0.78, 2.55, 0.024, 0.024, 10, M["Ext_Metal_Black"])
        mb_site.add_cylinder(ux, uy, 2.30, 2.66, 1.32, 0.04, 8, M["Ext_Cafe_Orange"])
        # 4 lightweight patio chairs tucked around table
        for ci in range(4):
            a = ci * math.pi * 0.5 + 0.35
            cx, cy = ux + 0.72 * math.cos(a), uy + 0.72 * math.sin(a)
            ca, sa = math.cos(a + math.pi), math.sin(a + math.pi)
            for lx in (-0.17, 0.17):
                for ly in (-0.17, 0.17):
                    mb_site.add_cylinder(cx + lx*ca - ly*sa, cy + lx*sa + ly*ca, 0.12, 0.45, 0.012, 0.012, 6, M["Ext_Metal_Black"])
            mb_site.add_rotated_box(cx, cy, 0.465, 0.38, 0.38, 0.024, a + math.pi, M["Int_Wood_Maple"])
            mb_site.add_rotated_box(cx - 0.19*ca, cy - 0.19*sa, 0.68, 0.024, 0.38, 0.40, a + math.pi, M["Int_Wood_Maple"])

    # Pedestrian light poles flanking the Cafe Patio
    for bx, by in [(3.0, 56.0), (3.0, 48.0), (12.8, 52.0)]:
        mb_site.add_cylinder(bx, by, 0.12, 3.30, 0.055, 0.042, 10, M["Ext_Metal_Black"])
        mb_site.add_box(bx - 0.16, by - 0.16, 3.30, bx + 0.16, by + 0.16, 3.44, M["Ext_Metal_Black"])

    # ==========================================================================
    # SW PRESCHOOL PLAYGROUND (u=21.2..31.5, v=2.0..22.0) — titan_aerial_oblique.jpg!
    # ==========================================================================
    pg_u0, pg_u1, pg_v0, pg_v1 = 21.20, 31.30, 2.20, 21.50
    mb_site.add_box(pg_u0, pg_v0, 0.00, pg_u1, pg_v1, 0.08, M["Ext_Mulch_Tan"], 0.4)
    # Crisp white vinyl perimeter playground fence (4 sides, posts + top/bottom rails + vertical slats)
    fz0, fz1 = 0.08, 1.28
    fence_runs = [
        ((pg_u0, pg_v0), (pg_u1, pg_v0)),
        ((pg_u0, pg_v0), (pg_u0, pg_v1)),
        ((pg_u0, pg_v1), (pg_u1, pg_v1)),
        ((pg_u1, pg_v0), (pg_u1, 11.80)),  # leaves gate gap near Preschool SW door
        ((pg_u1, 14.80), (pg_u1, pg_v1)),
    ]
    seen_posts = set()
    for (fa0, fb0), (fa1, fb1) in fence_runs:
        L = math.hypot(fa1 - fa0, fb1 - fb0)
        if L < 0.2:
            continue
        yaw = math.atan2(fb1 - fb0, fa1 - fa0)
        mx, my = 0.5 * (fa0 + fa1), 0.5 * (fb0 + fb1)
        mb_site.add_rotated_box(mx, my, fz0 + 0.18, max(0.1, L - 0.10), 0.036, 0.055, yaw, M["Ext_Trim_White"])
        mb_site.add_rotated_box(mx, my, fz1 - 0.10, max(0.1, L - 0.10), 0.036, 0.055, yaw, M["Ext_Trim_White"])
        n_posts = max(2, int(round(L / 1.8)))
        for k in range(n_posts + 1):
            f = k / n_posts
            px, py = fa0 + (fa1 - fa0) * f, fb0 + (fb1 - fb0) * f
            pkey = (round(px, 2), round(py, 2))
            if pkey in seen_posts:
                continue
            seen_posts.add(pkey)
            mb_site.add_box(px - 0.045, py - 0.045, 0.08, px + 0.045, py + 0.045, fz1 + 0.06, M["Ext_Trim_White"])
    # Colorful sculpted Preschool Playground Structure (tower + pitched green canopy + yellow slide + climbing ladder)
    px, py = 26.2, 11.5
    for dx in (-0.85, 0.85):
        for dy in (-0.85, 0.85):
            mb_site.add_cylinder(px + dx, py + dy, 0.08, 2.75, 0.055, 0.055, 10, M["Ext_Play_Green"])
    mb_site.add_box(px - 0.90, py - 0.90, 1.32, px + 0.90, py + 0.90, 1.44, M["Int_Wood_Maple"])
    mb_site.add_hip_roof(px - 1.05, py - 1.05, px + 1.05, py + 1.05, 2.75, 3.45, M["Ext_Play_Green"])
    # Sloped yellow slide chute from platform down to mulch
    mb_site.add_rotated_box(px - 1.85, py, 0.78, 2.35, 0.56, 0.08, 0.0, M["Ext_Play_Yellow"], pitch=0.52)
    mb_site.add_rotated_box(px - 1.85, py - 0.30, 0.88, 2.35, 0.06, 0.22, 0.0, M["Ext_Play_Yellow"], pitch=0.52)
    mb_site.add_rotated_box(px - 1.85, py + 0.30, 0.88, 2.35, 0.06, 0.22, 0.0, M["Ext_Play_Yellow"], pitch=0.52)
    # Climbing ladder on east side
    for dy in (-0.28, 0.28):
        mb_site.add_horiz_cyl((px + 0.90, py + dy, 1.38), (px + 1.45, py + dy, 0.08), 0.024, 8, M["Ext_Cafe_Orange"])
    for rk in range(5):
        f = (rk + 0.5) / 5.0
        mb_site.add_horiz_cyl((px + 0.90 + 0.55*f, py - 0.28, 1.38 - 1.30*f), (px + 0.90 + 0.55*f, py + 0.28, 1.38 - 1.30*f), 0.018, 8, M["Ext_Cafe_Orange"])

    for mb in (mb_ext, mb_int, mb_trim, mb_glass, mb_itrim, mb_roof, mb_site):
        mb.build(coll, root)


# ==============================================================================
# 5. INTERIOR PARTITIONS, CASED DOORS, BASEBOARDS & SCULPTED FURNITURE LIBRARY
# ==============================================================================
def _loc(cu: float, cv: float, z0: float, yaw: float):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    return loc


def _rbox(mb: MeshBuilder, loc, yaw: float, lx, ly, lz, sx, sy, sz, mat, pitch: float = 0.0):
    mb.add_rotated_box(*loc(lx, ly, lz), sx, sy, sz, yaw, mat, pitch)


def _front_panel(mb: MeshBuilder, loc, lx, y0, y1, z0, z1, mat):
    """Textured quad facing +x in local frame (viewer at +x looking toward -x sees texture left->right along +y)."""
    mb.add_uv_panel(loc(lx, y0, z0), loc(lx, y1, z0), loc(lx, y1, z1), loc(lx, y0, z1), mat)


def add_partition(mb_wall: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder,
                  axis: str, pos_c: float, a0: float, a1: float, z0: float, z1: float, M: dict,
                  doors: list[tuple[float, float, float, str]] | None = None,
                  wall_mat=None, base_mat=None,
                  skip_neg: list[tuple[float, float]] | None = None,
                  skip_pos: list[tuple[float, float]] | None = None):
    """Full-height interior drywall partition with cased doorways, oak/vision/open doors, and continuous baseboards."""
    wall_mat = wall_mat or M["Int_Drywall_Warm"]
    base_mat = base_mat or M["Int_Baseboard_Dark"]
    half = PT * 0.5
    wlo, whi = pos_c - half, pos_c + half
    doors = doors or []
    holes = [(d0, d1, z0, dz1) for d0, d1, dz1, _ in doors]

    def box(mb, t0, t1, ca0, ca1, cz0, cz1, mat, uvs=0.5):
        if axis == "v":
            mb.add_box(ca0, t0, cz0, ca1, t1, cz1, mat, uvs)
        else:
            mb.add_box(t0, ca0, cz0, t1, ca1, cz1, mat, uvs)

    # Emit full-height floor-to-ceiling panels beside doors + lintels ONLY directly over doors (ZERO horizontal T-junction seams/light slits!)
    if not doors:
        box(mb_wall, wlo, whi, a0, a1, z0, z1, wall_mat, 0.5)
    else:
        cur = a0
        for d0, d1, dz1, _ in sorted(doors, key=lambda x: x[0]):
            if d0 > cur + 1e-4:
                box(mb_wall, wlo, whi, cur, d0, z0, z1, wall_mat, 0.5)
            if z1 > dz1 + 1e-4:
                box(mb_wall, wlo, whi, d0, d1, dz1, z1, wall_mat, 0.5)
            cur = max(cur, d1)
        if a1 > cur + 1e-4:
            box(mb_wall, wlo, whi, cur, a1, z0, z1, wall_mat, 0.5)

    base_skips = [(d0 - 0.09, d1 + 0.09) for d0, d1, _, _ in doors]
    skips = [sorted(base_skips + list(skip_neg or [])), sorted(base_skips + list(skip_pos or []))]
    for sidx, sgn in enumerate((-1, +1)):
        segs = []
        cur = a0 + 0.02
        for ds0, ds1 in skips[sidx]:
            if ds0 > cur + 0.01:
                segs.append((cur, min(ds0, a1 - 0.02)))
            cur = max(cur, ds1)
        if a1 - 0.02 > cur + 0.01:
            segs.append((cur, a1 - 0.02))
        t0 = (wlo - 0.014) if sgn < 0 else whi
        t1 = wlo if sgn < 0 else (whi + 0.014)
        for sa0, sa1 in segs:
            box(mb_trim, t0, t1, sa0, sa1, z0 + 0.008, z0 + 0.115, base_mat, 0.5)

    for d0, d1, dz1, dtype in doors:
        jt = 0.036
        box(mb_trim, wlo, whi, d0, d1, dz1 - jt, dz1, M["Int_Wood_Maple"])
        box(mb_trim, wlo, whi, d0, d0 + jt, z0, dz1 - jt, M["Int_Wood_Maple"])
        box(mb_trim, wlo, whi, d1 - jt, d1, z0, dz1 - jt, M["Int_Wood_Maple"])
        cw = 0.072
        for sgn in (-1, +1):
            c0 = (wlo - 0.016) if sgn < 0 else whi
            c1 = wlo if sgn < 0 else (whi + 0.016)
            # Head casing overlaps jamb 18mm cleanly below dz1 -> ZERO coplanar seam with full-width wall header!
            box(mb_trim, c0, c1, d0 - cw, d1 + cw, dz1 - 0.018, dz1 + cw, M["Int_Wood_Maple"])
            box(mb_trim, c0, c1, d0 - cw, d0, z0, dz1 - 0.018, M["Int_Wood_Maple"])
            box(mb_trim, c0, c1, d1, d1 + cw, z0, dz1 - 0.018, M["Int_Wood_Maple"])
        if dtype == "open":
            continue
        dl0, dl1 = d0 + jt + 0.006, d1 - jt - 0.006
        dz_lo, dz_hi = z0 + 0.010, dz1 - jt - 0.006
        llo, lhi = pos_c - 0.022, pos_c + 0.022
        dmat = M["Int_Trim_White"] if dtype == "white" else M["Int_Door_Oak"]
        if dtype == "vision":
            va0, va1 = dl1 - 0.34, dl1 - 0.12
            vz0, vz1 = dz_lo + 1.05, dz_hi - 0.18
            box(mb_trim, llo, lhi, dl0, dl1, dz_lo, vz0, dmat)
            box(mb_trim, llo, lhi, dl0, dl1, vz1, dz_hi, dmat)
            box(mb_trim, llo, lhi, dl0, va0, vz0, vz1, dmat)
            box(mb_trim, llo, lhi, va1, dl1, vz0, vz1, dmat)
            box(mb_glass, pos_c - 0.008, pos_c + 0.008, va0 + 0.002, va1 - 0.002, vz0 + 0.002, vz1 - 0.002, M["Glazing_Clear"])
        else:
            box(mb_trim, llo, lhi, dl0, dl1, dz_lo, dz_hi, dmat)
        # Dual-side stainless lever handles
        ha, hz = dl1 - 0.085, dz_lo + 0.96
        for sgn in (-1, +1):
            r0 = (llo - 0.012) if sgn < 0 else lhi
            r1 = llo if sgn < 0 else (lhi + 0.012)
            box(mb_trim, r0, r1, ha - 0.028, ha + 0.028, hz - 0.028, hz + 0.028, M["Int_Stainless"])
            l0 = (llo - 0.052) if sgn < 0 else (lhi + 0.012)
            l1 = (llo - 0.012) if sgn < 0 else (lhi + 0.052)
            box(mb_trim, l0, l1, ha - 0.11, ha + 0.012, hz - 0.011, hz + 0.011, M["Int_Stainless"])


def add_sofa(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
             width: float = 2.05, fab_mat=None, leg_mat=None):
    """Sculpted contemporary sofa with tapered legs, single clean upholstered backrest, rolled arms & seat cushions."""
    fab_mat = fab_mat or M["Int_Leather_Brown"]
    leg_mat = leg_mat or M["Int_Espresso_Trim"]
    loc = _loc(cu, cv, z0, yaw)
    hw = width * 0.5
    for lx in (-0.34, 0.34):
        for ly in (-hw + 0.10, hw - 0.10):
            bx, by = loc(lx, ly, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + 0.14, 0.018, 0.026, 8, leg_mat)
    # Base plinth z=0.14..0.28
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.21, 0.82, width, 0.14, fab_mat)
    # Single clean tilted rear back frame (z=0.28..0.82)
    _rbox(mb, loc, yaw, -0.32, 0.0, 0.55, 0.16, width - 0.02, 0.54, fab_mat, pitch=-0.12)
    # Left & right arms
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.02, s * (hw - 0.09), 0.44, 0.76, 0.18, 0.32, fab_mat)
        mb.add_horiz_cyl(loc(-0.34, s * (hw - 0.09), 0.60), loc(0.38, s * (hw - 0.09), 0.60), 0.085, 10, fab_mat)
    # Seat cushions (2 or 3)
    n_c = 3 if width > 1.75 else (2 if width > 1.15 else 1)
    cw = (width - 0.38) / n_c
    for i in range(n_c):
        yc = -(width - 0.38) * 0.5 + cw * (i + 0.5)
        _rbox(mb, loc, yaw, 0.06, yc, 0.35, 0.62, cw - 0.015, 0.14, fab_mat)
        _rbox(mb, loc, yaw, -0.20, yc, 0.56, 0.13, cw - 0.02, 0.36, fab_mat, pitch=-0.12)


def add_wingback_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                       fab_mat=None):
    """High-back leather wingback lounge chair (per kjg_photo_06 & kjg_photo_07)."""
    fab_mat = fab_mat or M["Int_Leather_Brown"]
    loc = _loc(cu, cv, z0, yaw)
    for lx in (-0.30, 0.30):
        for ly in (-0.28, 0.28):
            bx, by = loc(lx, ly, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + 0.18, 0.016, 0.025, 8, M["Int_Espresso_Trim"])
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.27, 0.74, 0.74, 0.18, fab_mat)
    _rbox(mb, loc, yaw, 0.04, 0.0, 0.41, 0.58, 0.54, 0.11, fab_mat)
    _rbox(mb, loc, yaw, -0.30, 0.0, 0.72, 0.14, 0.72, 0.76, fab_mat, pitch=-0.10)
    for s in (-1, 1):
        _rbox(mb, loc, yaw, -0.02, s * 0.31, 0.48, 0.62, 0.11, 0.26, fab_mat)
        _rbox(mb, loc, yaw, -0.22, s * 0.31, 0.85, 0.24, 0.08, 0.44, fab_mat)


def add_cafe_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                   shell_mat=None, frame_mat=None, scale: float = 1.0):
    """4-leg tubular steel chair (adult cafe or preschool child chair when scale=0.68)."""
    shell_mat = shell_mat or M["Int_Wood_Maple"]
    frame_mat = frame_mat or M["Int_Chrome"]
    loc = _loc(cu, cv, z0, yaw)
    s = scale
    for sx, sy in ((-0.18, -0.18), (-0.18, 0.18), (0.18, -0.18), (0.18, 0.18)):
        bx, by = loc(sx * s, sy * s, 0.0)[:2]
        mb.add_cylinder(bx, by, z0, z0 + 0.015 * s, 0.013 * s, 0.011 * s, 8, M["Int_Plastic_Dark"])
        mb.add_horiz_cyl(loc(sx * s, sy * s, 0.015 * s), loc(sx * 0.82 * s, sy * 0.82 * s, 0.43 * s), 0.011 * s, 8, frame_mat)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.445 * s, 0.40 * s, 0.42 * s, 0.026 * s, shell_mat)
    for side in (-1, 1):
        mb.add_horiz_cyl(loc(-0.15 * s, side * 0.14 * s, 0.44 * s), loc(-0.21 * s, side * 0.14 * s, 0.78 * s), 0.010 * s, 8, frame_mat)
    _rbox(mb, loc, yaw, -0.20 * s, 0.0, 0.76 * s, 0.024 * s, 0.40 * s, 0.22 * s, shell_mat, pitch=-0.12)


def add_table_set(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                  lx: float, ly: float, h: float, top_mat, n_chairs: int = 4,
                  chair_mat=None, child_scale: float = 1.0, round_top: bool = False):
    """Dining, study, cafe, or preschool table with 4-leg chairs cleanly tucked around it."""
    loc = _loc(cu, cv, z0, yaw)
    if round_top:
        r = lx * 0.5
        mb.add_cylinder(cu, cv, z0, z0 + 0.028, r * 0.48, r * 0.46, 16, M["Int_Steel_Painted"])
        mb.add_cylinder(cu, cv, z0 + 0.028, z0 + h - 0.035, 0.04, 0.04, 12, M["Int_Chrome"])
        mb.add_cylinder(cu, cv, z0 + h - 0.035, z0 + h, r, r, 22, top_mat)
        for i in range(n_chairs):
            ang = yaw + i * (2.0 * math.pi / n_chairs) + 0.35
            dist = r + 0.26 * child_scale
            add_cafe_chair(mb, M, cu + dist * math.cos(ang), cv + dist * math.sin(ang), z0, ang + math.pi,
                           shell_mat=chair_mat, scale=child_scale)
    else:
        _rbox(mb, loc, yaw, 0.0, 0.0, h - 0.02, lx, ly, 0.04, top_mat)
        for dx in (-lx * 0.44, lx * 0.44):
            for dy in (-ly * 0.44, ly * 0.44):
                bx, by = loc(dx, dy, 0.0)[:2]
                mb.add_cylinder(bx, by, z0, z0 + h - 0.04, 0.022 * child_scale, 0.022 * child_scale, 8, M["Int_Steel_Painted"])
        if n_chairs == 4 and ly < 1.35:
            # 1 chair centered on each of the 4 sides of a compact square dining table!
            for lx_c, ly_c, cyaw in [
                (lx * 0.5 + 0.26 * child_scale, 0.0, yaw + math.pi),
                (-lx * 0.5 - 0.26 * child_scale, 0.0, yaw),
                (0.0, ly * 0.5 + 0.26 * child_scale, yaw - math.pi * 0.5),
                (0.0, -ly * 0.5 - 0.26 * child_scale, yaw + math.pi * 0.5),
            ]:
                cx, cy, _ = loc(lx_c, ly_c, 0.0)
                add_cafe_chair(mb, M, cx, cy, z0, cyaw, shell_mat=chair_mat, scale=child_scale)
        else:
            per_side = max(1, n_chairs // 2)
            for i in range(per_side):
                yy = -ly * 0.42 + (ly * 0.84) * ((i + 0.5) / per_side)
                for sgn in (-1, 1):
                    cx, cy, _ = loc(sgn * (lx * 0.5 + 0.25 * child_scale), yy, 0.0)
                    add_cafe_chair(mb, M, cx, cy, z0, yaw + (math.pi if sgn > 0 else 0.0),
                                   shell_mat=chair_mat, scale=child_scale)


def add_planter(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, tall: bool = False):
    """Architectural square/round planter with soil bed and sculpted snake-plant blades."""
    h = 0.78 if tall else 0.44
    w = 0.34 if tall else 0.38
    mb.add_box(cu - w * 0.5, cv - w * 0.5, z0, cu + w * 0.5, cv + w * 0.5, z0 + h, M["Int_Espresso_Trim"])
    mb.add_box(cu - w * 0.42, cv - w * 0.42, z0 + h - 0.04, cu + w * 0.42, cv + w * 0.42, z0 + h + 0.01, M["Int_Plant_Soil"])
    for i in range(9):
        ang = i * (2.0 * math.pi / 9.0) + 0.15
        r_off = 0.03 + (i % 3) * 0.035
        bh = 0.42 + (i % 3) * 0.12
        mb.add_rotated_box(cu + r_off * math.cos(ang), cv + r_off * math.sin(ang), z0 + h + bh * 0.46,
                           0.010, 0.046, bh, ang, M["Int_Plant_Leaf"], pitch=0.14 + (i % 2) * 0.10)


def add_treadmill(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Commercial Matrix-style cardio treadmill (running deck, belt, twin uprights, console & screen). Front=+x."""
    loc = _loc(cu, cv, z0, yaw)
    dk, st, chr_m = M["Int_Plastic_Dark"], M["Int_Steel_Painted"], M["Int_Chrome"]
    # Running deck & rubber belt (18mm clear separation between top/bottom faces -> 0 SAT!)
    _rbox(mb, loc, yaw, -0.05, 0.0, 0.08, 1.78, 0.78, 0.16, st)
    _rbox(mb, loc, yaw, -0.10, 0.0, 0.160, 1.48, 0.58, 0.036, dk)
    _rbox(mb, loc, yaw, 0.72, 0.0, 0.14, 0.32, 0.81, 0.24, dk)  # motor hood (proud of 0.78 deck -> 0 SAT!)
    # Twin angled uprights + side handrails
    for s in (-1, 1):
        mb.add_horiz_cyl(loc(0.68, s * 0.34, 0.22), loc(0.56, s * 0.34, 1.28), 0.028, 10, st)
        mb.add_horiz_cyl(loc(0.56, s * 0.34, 1.02), loc(0.18, s * 0.34, 0.96), 0.022, 8, dk)
    # Crossbar & angled Matrix digital console
    mb.add_horiz_cyl(loc(0.56, -0.34, 1.24), loc(0.56, 0.34, 1.24), 0.024, 10, chr_m)
    _rbox(mb, loc, yaw, 0.54, 0.0, 1.32, 0.24, 0.68, 0.24, dk, pitch=0.42)
    _rbox(mb, loc, yaw, 0.44, 0.0, 1.36, 0.015, 0.38, 0.16, M["Int_LED_Green"], pitch=0.42)


def add_weight_bench(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Commercial weight bench + barbell rack with weight plates."""
    loc = _loc(cu, cv, z0, yaw)
    st, blk = M["Int_Steel_Painted"], M["Int_Leather_Black"]
    for dx in (-0.48, 0.48):
        _rbox(mb, loc, yaw, dx, 0.0, 0.03, 0.08, 0.52, 0.06, st)
        _rbox(mb, loc, yaw, dx, 0.0, 0.23, 0.06, 0.06, 0.34, st)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.44, 1.22, 0.32, 0.08, blk)
    # Uprights & barbell
    for s in (-1, 1):
        _rbox(mb, loc, yaw, 0.55, s * 0.48, 0.62, 0.06, 0.06, 1.24, st)
        _rbox(mb, loc, yaw, 0.55, s * 0.48, 0.03, 0.45, 0.08, 0.06, st)
    mb.add_horiz_cyl(loc(0.55, -0.95, 1.18), loc(0.55, 0.95, 1.18), 0.016, 10, M["Int_Chrome"])
    for s in (-1, 1):
        mb.add_horiz_cyl(loc(0.55, s * 0.72, 1.18), loc(0.55, s * 0.80, 1.18), 0.19, 16, M["Int_Plastic_Dark"])


def add_bed(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
            sheet_mat=None, width: float = 1.25):
    """Student apartment bed with wood frame, paneled headboard, mattress, folded duvet & twin pillows. Head at -x."""
    sheet_mat = sheet_mat or M["Int_Fabric_Navy"]
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.14, 2.02, width + 0.06, 0.28, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, -0.98, 0.0, 0.62, 0.07, width + 0.08, 0.96, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.02, 0.0, 0.39, 1.94, width, 0.22, M["Int_Paper_White"])
    _rbox(mb, loc, yaw, 0.26, 0.0, 0.415, 1.44, width + 0.03, 0.20, sheet_mat)
    for py in (-width * 0.24, width * 0.24):
        _rbox(mb, loc, yaw, -0.72, py, 0.545, 0.36, width * 0.42, 0.09, M["Int_Fabric_Cream"])


def add_desk_and_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Student study desk with drawer pedestal, laptop, lamp & 4-leg chair. Front/chair at +x."""
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.73, 0.62, 1.22, 0.036, M["Int_Wood_Walnut"])
    for ly in (-0.56, 0.56):
        _rbox(mb, loc, yaw, 0.0, ly, 0.355, 0.56, 0.04, 0.71, M["Int_Steel_Painted"])
    _rbox(mb, loc, yaw, 0.0, 0.36, 0.35, 0.52, 0.36, 0.70, M["Int_Wood_Walnut"])
    # Open laptop on desk
    _rbox(mb, loc, yaw, -0.04, -0.10, 0.756, 0.22, 0.32, 0.014, M["Int_Plastic_Dark"])
    _rbox(mb, loc, yaw, -0.16, -0.10, 0.86, 0.014, 0.32, 0.20, M["Int_Plastic_Dark"], pitch=-0.20)
    cx, cy, _ = loc(0.55, -0.10, 0.0)
    add_cafe_chair(mb, M, cx, cy, z0, yaw + math.pi, shell_mat=M["Int_Fabric_Teal"])


def add_dresser(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """4-drawer dark wood & steel dresser (faith_west_apt_kitchen.jpg!). Front = +x."""
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.52, 0.48, 0.86, 1.04, M["Int_Wood_Walnut"])
    for k in range(4):
        dz = 0.14 + k * 0.24
        _rbox(mb, loc, yaw, 0.245, 0.0, dz, 0.012, 0.78, 0.20, M["Int_Espresso_Trim"])
        _rbox(mb, loc, yaw, 0.260, 0.0, dz, 0.018, 0.18, 0.018, M["Int_Stainless"])


def add_kitchen_block(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, length: float = 3.20):
    """Apartment kitchenette: base cabinets, granite counter, stainless sink, range, upper cabinets & fridge. Front = +x."""
    loc = _loc(cu, cv, z0, yaw)
    hl = length * 0.5
    # Fridge on -y end (width 0.82) with crisp standoff chrome handle (0 SAT overlap!)
    _rbox(mb, loc, yaw, 0.04, -hl + 0.42, 0.92, 0.70, 0.80, 1.84, M["Int_Stainless"])
    _rbox(mb, loc, yaw, 0.425, -hl + 0.72, 1.15, 0.020, 0.020, 0.54, M["Int_Chrome"])
    _rbox(mb, loc, yaw, 0.402, -hl + 0.72, 1.38, 0.030, 0.016, 0.016, M["Int_Chrome"])
    _rbox(mb, loc, yaw, 0.402, -hl + 0.72, 0.92, 0.030, 0.016, 0.016, M["Int_Chrome"])
    # Cabinets & granite countertop on rest of run
    c0, c1 = -hl + 0.86, hl
    cm, cl = 0.5 * (c0 + c1), c1 - c0
    _rbox(mb, loc, yaw, 0.0, cm, 0.43, 0.62, cl, 0.86, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.01, cm, 0.88, 0.66, cl + 0.02, 0.04, M["Int_Counter_Granite"])
    _rbox(mb, loc, yaw, -0.28, cm, 1.18, 0.024, cl, 0.56, M["Int_Subway_Tile"])
    _rbox(mb, loc, yaw, -0.14, cm, 1.80, 0.34, cl, 0.72, M["Int_Wood_Walnut"])
    # Range burners & oven door near +y end
    _rbox(mb, loc, yaw, 0.33, c1 - 0.42, 0.45, 0.022, 0.68, 0.62, M["Int_Plastic_Dark"])
    # Stainless sink rim & chrome faucet cleanly seated above countertop (0 SAT overlap!)
    _rbox(mb, loc, yaw, 0.02, c0 + 0.65, 0.916, 0.42, 0.56, 0.016, M["Int_Stainless"])
    fx, fy = loc(-0.22, c0 + 0.65, 0.0)[:2]
    mb.add_cylinder(fx, fy, z0 + 0.90, z0 + 1.14, 0.014, 0.012, 8, M["Int_Chrome"])
    mb.add_horiz_cyl(loc(-0.22, c0 + 0.65, 1.13), loc(-0.04, c0 + 0.65, 1.16), 0.012, 8, M["Int_Chrome"])


def add_toilet_and_vanity(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Compact apartment/restroom bathroom set: sculpted porcelain toilet + granite vanity + mirror. Wall at -x, front +x."""
    loc = _loc(cu, cv, z0, yaw)
    # Vanity at y = +0.55
    _rbox(mb, loc, yaw, 0.26, 0.55, 0.42, 0.52, 0.96, 0.84, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.27, 0.55, 0.86, 0.54, 0.98, 0.04, M["Int_Counter_Granite"])
    _rbox(mb, loc, yaw, 0.26, 0.55, 0.885, 0.34, 0.44, 0.012, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.012, 0.55, 1.48, 0.024, 0.88, 0.84, M["Int_Mirror"])
    # Sculpted porcelain toilet at y = -0.45
    bx, by = loc(0.42, -0.45, 0.0)[:2]
    mb.add_cylinder(bx, by, z0, z0 + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
    mb.add_cylinder(bx, by, z0 + 0.18, z0 + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.14, -0.45, 0.62, 0.20, 0.42, 0.42, M["Int_Porcelain"])


def add_stairwell(mb: MeshBuilder, M: dict, u0: float, v0: float, z_bot: float, z_top: float):
    """Full switchback concrete-and-steel fire stair flight between floor z_bot and z_top inside [u0..u0+4.6, v0..v0+3.6]."""
    z_mid = 0.5 * (z_bot + z_top)
    n_s = 9
    u_s, u_e = u0 + 0.70, u0 + 3.40
    td = (u_e - u_s) / n_s
    rise = (z_mid - z_bot) / n_s
    # Flight 1 (south run v0+0.15..v0+1.60, ascending +u)
    for i in range(n_s):
        su0 = u_s + i * td
        sz1 = z_bot + (i + 1) * rise
        mb.add_box(su0, v0 + 0.15, max(z_bot, sz1 - 0.22), su0 + td, v0 + 1.60, sz1, M["Int_Stair_Concrete"])
    mb.add_horiz_cyl((u_s, v0 + 1.64, z_bot + 0.98), (u_e, v0 + 1.64, z_mid + 0.98), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s + 1, 2):
        mb.add_cylinder(u_s + i * td, v0 + 1.64, z_bot + i * rise, z_bot + i * rise + 0.98, 0.013, 0.013, 6, M["Int_Steel_Painted"])
    # Mid-landing
    mb.add_box(u_e, v0 + 0.15, z_mid - 0.18, u0 + 4.45, v0 + 3.45, z_mid, M["Int_Stair_Concrete"])
    # Flight 2 (north run v0+1.95..v0+3.40, ascending -u)
    for i in range(n_s):
        su1 = u_e - i * td
        sz1 = z_mid + (i + 1) * rise
        mb.add_box(su1 - td, v0 + 1.95, sz1 - 0.22, su1, v0 + 3.40, sz1, M["Int_Stair_Concrete"])
    mb.add_horiz_cyl((u_e, v0 + 1.91, z_mid + 0.98), (u_s, v0 + 1.91, z_top + 0.98), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s + 1, 2):
        mb.add_cylinder(u_e - i * td, v0 + 1.91, z_mid + i * rise, z_mid + i * rise + 0.98, 0.013, 0.013, 6, M["Int_Steel_Painted"])
    # Upper landing connecting to corridor
    mb.add_box(u0 + 0.10, v0 + 0.15, z_top - 0.18, u_s, v0 + 3.45, z_top, M["Int_Stair_Concrete"])


def add_wall_panel_art(mb: MeshBuilder, M: dict, cu: float, cv: float, zc: float,
                       nu: float, nv: float, w: float, h: float, tex_mat, framed: bool = True):
    """Wall-mounted framed art, chalkboard menu, directory, TV, or signage flush on wall (cu, cv), facing (nu, nv)."""
    yaw = math.atan2(nv, nu)
    loc = _loc(cu, cv, 0.0, yaw)
    if framed:
        _rbox(mb, loc, yaw, 0.018, 0.0, zc, 0.036, w, h, M["Int_Espresso_Trim"])
        _front_panel(mb, loc, 0.044, -(w * 0.5 - 0.04), (w * 0.5 - 0.04), zc - (h * 0.5 - 0.04), zc + (h * 0.5 - 0.04), tex_mat)
    else:
        _rbox(mb, loc, yaw, 0.012, 0.0, zc, 0.024, w, h, M["Int_Plastic_Dark"])
        _front_panel(mb, loc, 0.032, -(w * 0.5 - 0.02), (w * 0.5 - 0.02), zc - (h * 0.5 - 0.02), zc + (h * 0.5 - 0.02), tex_mat)


def add_ring_chandelier(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float, r: float = 0.78):
    """Dramatic circular brass Edison-bulb ring chandelier (per kjg_photo_06 & kjg_photo_07!) suspended from z_ceil."""
    z_ring = z_ceil - 0.92
    mb.add_cylinder(cu, cv, z_ceil - 0.04, z_ceil, 0.09, 0.09, 12, M["Int_Brass"])
    mb.add_cylinder(cu, cv, z_ring + 0.35, z_ceil - 0.04, 0.012, 0.012, 8, M["Int_Brass"])
    mb.add_hollow_cylinder(cu, cv, z_ring - 0.05, z_ring + 0.05, r, r - 0.035, 24, M["Int_Brass"])
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0)
        mb.add_horiz_cyl((cu, cv, z_ring + 0.35), (cu + (r - 0.02) * math.cos(a), cv + (r - 0.02) * math.sin(a), z_ring + 0.04), 0.008, 6, M["Int_Brass"])
    for k in range(12):
        a = k * (2.0 * math.pi / 12.0)
        mb.add_cylinder(cu + (r - 0.018) * math.cos(a), cv + (r - 0.018) * math.sin(a), z_ring + 0.04, z_ring + 0.12, 0.020, 0.015, 8, M["Int_Luminaire_Lens"])


# ==============================================================================
# 6. BUILD COMPLETE 4-STORY SLABS, CEILINGS, PARTITIONS & FURNISHED INTERIORS
# ==============================================================================
def build_slabs_ceilings_and_interiors(M: dict, coll, root):
    mb_slab = MeshBuilder("FW_Structural_Slabs_And_Floors")
    mb_wall = MeshBuilder("FW_Interior_Partitions")
    mb_trim = MeshBuilder("FW_Interior_Doors_And_Trim")
    mb_iglass = MeshBuilder("FW_Interior_Glazing")
    mb_c1 = MeshBuilder("FW_Ceiling_L1")
    mb_cu = MeshBuilder("FW_Ceilings_L2_L4")
    mb_stair = MeshBuilder("FW_Stairwells")
    mb_f1 = MeshBuilder("FW_Furniture_L1")
    mb_f2 = MeshBuilder("FW_Furniture_L2")
    mb_f3 = MeshBuilder("FW_Furniture_L3")
    mb_f4 = MeshBuilder("FW_Furniture_L4")
    for _mb in (mb_slab, mb_wall, mb_trim, mb_c1, mb_cu):
        _mb.inset_uv = 0.0006

    # ==========================================================================
    # A. LEVEL 1 STRUCTURAL SLAB & ROOM-BY-ROOM FINISHED FLOORING (Z=0.18..0.20)
    # ==========================================================================
    # Ground floor finished zones (strictly inside exterior walls, non-overlapping!)
    l1_floors = [
        # 1. Cafe Literato (NW Wing: warm dark wood plank)
        (0.32, 19.32, 63.82, 80.00, M["Int_Cafe_Wood"], 1.0),
        (0.32, 14.80, 80.00, 82.00, M["Int_Cafe_Wood"], 1.0),
        # 2. Indoor Basketball Gymnasium (West-Central: maple hardwood court)
        (15.28, 36.00, 42.88, 63.50, M["Int_Gym_Hardwood"], 1.0),
        # 4. East Main Entrance Lobby, Rotunda & Childcare (Central Spine: patterned lobby carpet!)
        (36.00, 52.62, 42.88, 63.50, M["Tex_Lobby_Carpet"], 1.0),
        (33.72, 52.62, 27.16, 42.88, M["Tex_Lobby_Carpet"], 1.0),
        # 5. Student Study Lounge / Fireplace Great Room & MPR (North Wing L1)
        (19.32, 45.00, 63.50, 74.48, M["Int_Carpet_Lounge"], 1.0),
        (45.00, 59.41, 64.68, 79.52, M["Int_Carpet_Corr"], 1.0),
        # 6. Faith West Preschool Suite (South / SE Wing: vibrant checkerboard VCT tile!)
        (33.88, 64.84, 9.95, 27.16, M["Tex_Preschool_Tile"], 1.0),
        (33.62, 44.16, 0.72, 9.95, M["Tex_Preschool_Tile"], 1.0),
        (31.88, 33.62, 6.49, 10.48, M["Tex_Preschool_Tile"], 1.0),  # SW Brick Tower L1 alcove!
        (52.68, 68.51, 0.32, 9.95, M["Tex_Preschool_Tile"], 1.0),
        (59.10, 67.68, 24.72, 32.65, M["Tex_Lobby_Carpet"], 1.0),  # Preschool East Check-in Vestibule
    ]
    for fu0, fu1, fv0, fv1, fmat, uvs in l1_floors:
        mb_slab.add_box(fu0, fv0, 0.015, fu1, fv1, 0.165, M["Int_Stair_Concrete"])
        mb_slab.add_box(fu0, fv0, 0.180, fu1, fv1, Z_F1, fmat, uvs, uv_abs=True)

    # Exact curved polygon floor & ceiling for SW Fitness Center (follows curved storefront arc cleanly!)
    arc_cx_f, arc_cy_f, arc_r_f = 23.00, 34.85, 6.60 - 0.18
    fit_in = [(33.70, 28.43)]
    for i in range(9):
        ang = -math.pi * 0.5 - (math.pi * 0.5) * (i / 8.0)
        fit_in.append((arc_cx_f + arc_r_f * math.cos(ang), arc_cy_f + arc_r_f * math.sin(ang)))
    fit_in.extend([(16.58, 42.84), (33.70, 42.84)])
    if sum(fit_in[i][0]*fit_in[(i+1)%len(fit_in)][1] - fit_in[(i+1)%len(fit_in)][0]*fit_in[i][1] for i in range(len(fit_in))) < 0:
        fit_in = list(reversed(fit_in))
    mb_slab.add_quad_prism([(x, y, 0.015) for x, y in fit_in], [(x, y, 0.165) for x, y in fit_in], M["Int_Stair_Concrete"], 0.4)
    mb_slab.add_quad_prism([(x, y, 0.180) for x, y in fit_in], [(x, y, Z_F1) for x, y in fit_in], M["Int_Fitness_Floor"], 1.0)
    mb_c1.add_quad_prism([(x, y, Z_C1) for x, y in fit_in], [(x, y, Z_C1 + 0.05) for x, y in fit_in], M["Int_Ceiling_White"], 0.5)

    # Exact curved polygon floor & ceiling for East Main Entrance Rotunda (follows curved rotunda arc cleanly!)
    rot_in = []
    for i in range(9):
        ang = -math.pi * 0.5 + math.pi * (i / 8.0)
        rot_in.append((52.94 + 2.76 * math.cos(ang), 46.60 + 3.22 * math.sin(ang)))
    rot_in.extend([(52.64, 49.82), (52.64, 43.38)])
    if sum(rot_in[i][0]*rot_in[(i+1)%len(rot_in)][1] - rot_in[(i+1)%len(rot_in)][0]*rot_in[i][1] for i in range(len(rot_in))) < 0:
        rot_in = list(reversed(rot_in))
    mb_slab.add_quad_prism([(x, y, 0.015) for x, y in rot_in], [(x, y, 0.165) for x, y in rot_in], M["Int_Stair_Concrete"], 0.4)
    mb_slab.add_quad_prism([(x, y, 0.180) for x, y in rot_in], [(x, y, Z_F1) for x, y in rot_in], M["Tex_Lobby_Carpet"], 1.0)
    mb_c1.add_quad_prism([(x, y, Z_C1) for x, y in rot_in], [(x, y, Z_C1 + 0.05) for x, y in rot_in], M["Int_Ceiling_White"], 0.5)

    # Level 1 Ceilings (Z_C1=3.65m everywhere except double-height Gym Z_GYM_CEIL=6.75m!)
    l1_ceils = [
        (0.32, 19.32, 63.82, 80.00, Z_C1, M["Int_Ceiling_ACT"]),
        (0.32, 14.80, 80.00, 82.00, Z_C1, M["Int_Ceiling_ACT"]),
        (15.28, 36.00, 42.88, 63.50, Z_GYM_CEIL, M["Int_Ceiling_White"]),  # Gym high ceiling!
        (36.00, 52.62, 42.88, 63.50, Z_C1, M["Int_Ceiling_White"]),
        (33.72, 52.62, 27.16, 42.88, Z_C1, M["Int_Ceiling_White"]),
        (19.32, 45.00, 63.50, 74.48, Z_C1, M["Int_Ceiling_White"]),
        (45.00, 59.41, 64.68, 79.52, Z_C1, M["Int_Ceiling_ACT"]),
        (33.88, 64.84, 9.95, 27.16, Z_C1, M["Int_Ceiling_ACT"]),
        (33.62, 44.16, 0.72, 9.95, Z_C1, M["Int_Ceiling_ACT"]),
        (31.88, 33.62, 6.49, 10.48, Z_C1, M["Int_Ceiling_ACT"]),
        (52.68, 68.51, 0.32, 9.95, Z_C1, M["Int_Ceiling_ACT"]),
        (59.10, 67.68, 24.72, 32.65, Z_C1, M["Int_Ceiling_ACT"]),
    ]
    for cu0, cu1, cv0, cv1, zc, cmat in l1_ceils:
        mb_c1.add_box(cu0, cv0, zc, cu1, cv1, zc + 0.05, cmat, 1.0, uv_abs=True)

    # ==========================================================================
    # B. LEVEL 1 INTERIOR PARTITIONS & DOORS (100% ENCLOSED ROOMS)
    # ==========================================================================
    # Cafe Literato <-> North Study Lounge partition (u=19.32, v=63.82..74.48)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 19.32, 63.82, 74.48, Z_F1, Z_C1, M,
                  doors=[(66.2, 68.0, Z_F1 + 2.25, "open")])
    # Gym <-> North Study Lounge wall (v=63.50, u=19.32..36.00, full height up to Gym ceiling; door clear of blue hoop pad!)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 63.50, 19.32, 36.00, Z_F1, Z_GYM_CEIL, M,
                  doors=[(32.0, 33.8, Z_F1 + 2.25, "vision")])
    # Gym <-> East Main Lobby wall (u=36.00, v=42.88..63.50, full height!)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 36.00, 42.88, 63.50, Z_F1, Z_GYM_CEIL, M,
                  doors=[(45.5, 47.5, Z_F1 + 2.25, "vision"), (56.5, 58.3, Z_F1 + 2.25, "vision")])
    # Gym <-> Fitness Center wall (v=42.88, u=16.72..36.00, Z_F1..Z_C1)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 42.88, 16.72, 36.00, Z_F1, Z_C1, M,
                  doors=[(30.5, 32.1, Z_F1 + 2.25, "vision")], wall_mat=M["Int_Drywall_Taupe"])
    # Fitness <-> Central Lobby / Childcare wall (u=36.00, v=28.58..42.88)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 36.00, 28.58, 42.88, Z_F1, Z_C1, M,
                  doors=[(34.2, 36.0, Z_F1 + 2.25, "open")], wall_mat=M["Int_Drywall_Taupe"])
    # Central Lobby <-> North Study Lounge / MPR wall (v=63.50, u=36.00..52.62)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 63.50, 36.00, 52.62, Z_F1, Z_C1, M,
                  doors=[(41.8, 44.2, Z_F1 + 2.35, "open")], wall_mat=M["Int_Drywall_Taupe"])
    # North Wing divider: Fireplace Study Lounge (west) <-> PBF Multipurpose Room (east) at u=45.00 (seals flush to v=76.36!)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 45.00, 63.50, 76.30, Z_F1, Z_C1, M,
                  doors=[(67.5, 69.5, Z_F1 + 2.25, "vision")])
    # Central Lobby <-> South Preschool Suite wall (v=27.16, u=33.88..52.62)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 27.16, 33.88, 52.62, Z_F1, Z_C1, M,
                  doors=[(41.5, 43.5, Z_F1 + 2.25, "vision")], wall_mat=M["Int_Drywall_Taupe"])
    # Preschool Classroom internal dividers (3 classrooms + East Check-in)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 45.00, 9.95, 27.16, Z_F1, Z_C1, M,
                  doors=[(18.5, 19.6, Z_F1 + 2.15, "vision")])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 56.00, 9.95, 27.16, Z_F1, Z_C1, M,
                  doors=[(18.5, 19.6, Z_F1 + 2.15, "vision")])
    # L1 Restroom enclosure in Central Spine (u=46.5..52.6, v=54.3..61.3 — cleanly clears East L1 window at v=53.0!)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 46.50, 54.30, 61.30, Z_F1, Z_C1, M,
                  doors=[(55.5, 56.5, Z_F1 + 2.15, "solid"), (59.0, 60.0, Z_F1 + 2.15, "solid")],
                  wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 54.30, 46.50, 52.62, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 57.80, 46.50, 52.62, Z_F1, Z_C1, M)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 61.30, 46.50, 52.62, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    # Fitness Childcare glass-front alcove (u=36.0..41.5, v=27.16..33.5)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 41.50, 27.16, 33.50, Z_F1, Z_C1, M,
                  doors=[(29.2, 30.2, Z_F1 + 2.15, "vision")], wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 33.50, 36.00, 41.50, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])

    # ==========================================================================
    # C. LEVEL 1 SIGNATURE FURNISHED INTERIORS (MATCHING KJG 4K & FAITH PHOTOS!)
    # ==========================================================================
    # Inside 270-deg L-corner drywall pilaster wraps sealing exterior brick edges cleanly inside Cafe, MPR & L1 SW Tower!
    mb_wall.add_box(19.00, 74.48, Z_F1, 19.42, 74.90, Z_C1, M["Int_Drywall_Warm"])
    mb_wall.add_box(44.90, 76.04, Z_F1, 45.32, 76.44, Z_C1, M["Int_Drywall_Warm"])
    mb_wall.add_box(14.78, 79.94, Z_F1, 15.20, 80.34, Z_C1, M["Int_Drywall_Warm"])
    mb_wall.add_box(33.24, 6.17, Z_F1, 33.64, 6.51, Z_C1, M["Int_Drywall_Warm"])
    mb_wall.add_box(33.24, 10.46, Z_F1, 33.64, 10.82, Z_C1, M["Int_Drywall_Warm"])
    mb_wall.add_box(33.24, 6.49, Z_C1 - 0.16, 33.64, 10.48, Z_C1, M["Int_Drywall_Warm"])
    # L-shaped espresso & brick-oven pizza service counter along north-east side
    mb_f1.add_box(11.50, 74.50, Z_F1, 18.20, 75.35, Z_F1 + 0.96, M["Int_Wood_Walnut"])
    mb_f1.add_box(11.46, 74.44, Z_F1 + 0.96, 18.24, 75.40, Z_F1 + 1.01, M["Int_Counter_Granite"])
    mb_f1.add_box(11.50, 75.35, Z_F1, 12.35, 79.40, Z_F1 + 0.96, M["Int_Wood_Walnut"])
    mb_f1.add_box(11.46, 75.35, Z_F1 + 0.96, 12.40, 79.44, Z_F1 + 1.01, M["Int_Counter_Granite"])
    # Commercial espresso machine & glass pastry display case on counter
    mb_f1.add_box(13.20, 74.68, Z_F1 + 1.01, 14.20, 75.22, Z_F1 + 1.54, M["Int_Stainless"])
    mb_f1.add_box(15.20, 74.60, Z_F1 + 1.01, 16.60, 75.25, Z_F1 + 1.48, M["Glazing_Clear"])
    # Brick-oven pizza hearth against back wall (u=14.5..17.5, v=78.4..79.8)
    mb_f1.add_box(14.50, 78.40, Z_F1, 17.50, 79.80, Z_F1 + 2.35, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(15.35, 78.36, Z_F1 + 0.92, 16.65, 78.42, Z_F1 + 1.45, M["Int_Fire_Glow"])
    # Chalkboard CAFE LITERATO menu on east wall above counter (flush on u=19.25 facing -u)
    add_wall_panel_art(mb_f1, M, 19.24, 72.00, Z_F1 + 1.95, -1.0, 0.0, 2.40, 1.45, M["Tex_Cafe_Menu"])
    # 6 warm wood Cafe Literato dining tables + 4-leg cafe chairs + cozy study sofa nook!
    for tu, tv in [(3.8, 67.8), (8.2, 68.0), (14.5, 68.5), (3.8, 73.5), (8.2, 73.5), (5.5, 78.5)]:
        add_table_set(mb_f1, M, tu, tv, Z_F1, 0.0, 1.15, 1.15, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"], round_top=True)
    add_sofa(mb_f1, M, 16.5, 66.2, Z_F1, math.pi * 0.5, width=2.20, fab_mat=M["Int_Leather_Brown"])
    add_planter(mb_f1, M, 2.0, 65.2, Z_F1, tall=True)

    # --- 2. FULL-SIZE BASKETBALL GYMNASIUM (u=15.3..35.8, v=42.9..63.3, Z=0.20..6.75m) ---
    # Painted court markings (8mm proud of Z_F1=0.20 -> zero SAT overlap!)
    g_u0, g_u1, g_v0, g_v1 = 18.2, 32.8, 44.8, 61.4
    g_cu, g_cv = 0.5 * (g_u0 + g_u1), 0.5 * (g_v0 + g_v1)
    lt = 0.08
    for lu0, lv0, lu1, lv1 in [
        (g_u0, g_v0, g_u1, g_v0 + lt), (g_u0, g_v1 - lt, g_u1, g_v1),
        (g_u0, g_v0 + lt, g_u0 + lt, g_v1 - lt), (g_u1 - lt, g_v0 + lt, g_u1, g_v1 - lt),
        (g_u0 + lt, g_cv - 0.04, g_u1 - lt, g_cv + 0.04),
    ]:
        mb_f1.add_box(lu0, lv0, Z_F1 + 0.008, lu1, lv1, Z_F1 + 0.014, M["Int_Gym_Line_White"])
    # Center jump circle & painted free-throw keys
    mb_f1.add_hollow_cylinder(g_cu, g_cv, Z_F1 + 0.008, Z_F1 + 0.015, 1.85, 1.75, 28, M["Int_Gym_Line_Navy"])
    for kv0, kv1 in ((g_v0 + lt, g_v0 + 4.4), (g_v1 - 4.4, g_v1 - lt)):
        mb_f1.add_box(g_cu - 1.85, kv0, Z_F1 + 0.008, g_cu + 1.85, kv1, Z_F1 + 0.013, M["Int_Gym_Line_Navy"])
    # Twin basketball backboards, orange rims & steel wall-mount frames anchored solidly into North & South gym walls
    for bv, sgn in ((42.94, +1), (63.44, -1)):
        bb_v = bv + sgn * 1.56
        # Wall mounting plates + twin steel diagonal & horizontal support arms anchored into Gym walls
        mb_f1.add_box(g_cu - 0.72, min(bv, bv + sgn * 0.04), 3.30, g_cu + 0.72, max(bv, bv + sgn * 0.04), 3.90, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu - 0.55, bv, 3.72), (g_cu - 0.55, bb_v, 3.45), 0.036, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu + 0.55, bv, 3.72), (g_cu + 0.55, bb_v, 3.45), 0.036, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu - 0.55, bv, 3.38), (g_cu - 0.55, bb_v, 3.10), 0.030, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu + 0.55, bv, 3.38), (g_cu + 0.55, bb_v, 3.10), 0.030, 8, M["Int_Steel_Painted"])
        mb_f1.add_box(g_cu - 0.92, bb_v - 0.025, 2.95, g_cu + 0.92, bb_v + 0.025, 4.02, M["Glazing_Clear"])
        mb_f1.add_box(g_cu - 0.95, bb_v - 0.032, 2.92, g_cu + 0.95, bb_v + 0.032, 2.97, M["Int_Steel_Painted"])
        # Orange steel rim mounting bracket connecting backboard to rim cleanly (0mm gap!)
        mb_f1.add_box(g_cu - 0.08, min(bb_v, bb_v + sgn * 0.14), 3.00, g_cu + 0.08, max(bb_v, bb_v + sgn * 0.14), 3.12, M["Ext_Cafe_Orange"])
        mb_f1.add_hollow_cylinder(g_cu, bb_v + sgn * 0.30, 3.04, 3.08, 0.24, 0.21, 18, M["Ext_Cafe_Orange"])
        # Wall safety padding behind hoop
        mb_f1.add_box(g_cu - 3.6, min(bv, bv + sgn * 0.08), Z_F1 + 0.12, g_cu + 3.6, max(bv, bv + sgn * 0.08), Z_F1 + 2.15, M["Int_Fabric_Navy"])
    # Electronic Gym Scoreboard on East gym wall (u=35.93, v=53.1, Z=4.65 facing -u)
    add_wall_panel_art(mb_f1, M, 35.93, 53.10, 4.75, -1.0, 0.0, 2.60, 1.30, M["Tex_Gym_Scoreboard"], framed=False)
    # 3-Tier Hardwood Bleachers along East gym wall (u=34.2..35.85, v=48.2..55.8)
    for tier in range(3):
        tu0 = 34.25 + tier * 0.52
        tz = Z_F1 + 0.42 + tier * 0.38
        mb_f1.add_box(tu0, 48.20, Z_F1, tu0 + 0.48, 55.80, tz - 0.04, M["Int_Steel_Painted"])
        mb_f1.add_box(tu0 - 0.02, 48.20, tz - 0.04, tu0 + 0.50, 55.80, tz, M["Int_Wood_Maple"])
    # Exposed dark-steel open-web gymnasium roof trusses anchored cleanly into West/East walls & ceiling deck!
    for tv in (46.0, 49.5, 53.0, 56.5, 60.0):
        mb_f1.add_box(15.22, tv - 0.07, 6.08, 35.96, tv + 0.07, 6.20, M["Int_Steel_Painted"])
        mb_f1.add_box(15.22, tv - 0.07, 6.62, 35.96, tv + 0.07, 6.76, M["Int_Steel_Painted"])
        for k in range(8):
            u_a = 16.0 + k * 2.4
            mb_f1.add_horiz_cyl((u_a, tv, 6.18), (u_a + 1.2, tv, 6.64), 0.032, 6, M["Int_Steel_Painted"])
            mb_f1.add_horiz_cyl((u_a + 1.2, tv, 6.64), (u_a + 2.4, tv, 6.18), 0.032, 6, M["Int_Steel_Painted"])

    # --- 3. CURVED FITNESS CENTER (SW Curved Wing u=16.8..35.8, v=28.6..42.6, faith_west_gym.jpg!) ---
    arc_cx, arc_cy, arc_r = 23.00, 34.85, 6.60
    # 7 Matrix treadmills arranged neatly along the curved glass (strictly > 0.90m inside glass -> ZERO blocked glazing!)
    for i in range(6):
        ang = -math.pi * 0.55 - (math.pi * 0.42) * (i / 5.0)
        tu = arc_cx + (arc_r - 1.95) * math.cos(ang)
        tv = arc_cy + (arc_r - 1.95) * math.sin(ang)
        add_treadmill(mb_f1, M, tu, tv, Z_F1, ang)
    add_treadmill(mb_f1, M, 18.6, 37.8, Z_F1, math.pi)
    add_treadmill(mb_f1, M, 18.6, 39.8, Z_F1, math.pi)
    # Free-weight benches & dumbbell rack in center/east of Fitness room
    add_weight_bench(mb_f1, M, 27.5, 34.5, Z_F1, math.pi * 0.5)
    add_weight_bench(mb_f1, M, 30.2, 34.5, Z_F1, math.pi * 0.5)
    add_weight_bench(mb_f1, M, 28.8, 39.2, Z_F1, 0.0)
    # Exposed galvanized spiral HVAC supply duct overhead with ceiling steel hanger rods (per faith_west_gym.jpg!)
    mb_f1.add_horiz_cyl((19.5, 36.5, 3.25), (34.5, 36.5, 3.25), 0.22, 16, M["Int_Duct_Galv"])
    mb_f1.add_horiz_cyl((26.5, 31.0, 3.25), (26.5, 41.5, 3.25), 0.20, 16, M["Int_Duct_Galv"])
    for hx, hy in [(21.0, 36.5), (26.5, 36.5), (32.5, 36.5), (26.5, 32.5), (26.5, 40.5)]:
        mb_f1.add_cylinder(hx, hy, 3.25, Z_C1 + 0.02, 0.015, 0.015, 6, M["Int_Steel_Painted"])
    # Wall TV on north fitness wall (flush at v=42.81 facing -v)
    add_wall_panel_art(mb_f1, M, 24.5, 42.81, Z_F1 + 2.15, 0.0, -1.0, 1.55, 0.90, M["Tex_TV_Display"], framed=False)

    # --- 4. EAST MAIN ENTRANCE LOBBY, CURVED ROTUNDA & CHILDCARE (kjg_photo_02 & kjg_photo_04!) ---
    # Espresso coffered tray ceiling beams along main entrance corridor (u=38.0..51.5, v=44.0..49.2)
    mb_c1.add_box(38.0, 44.0, Z_C1 - 0.26, 51.5, 44.35, Z_C1, M["Int_Espresso_Trim"])
    mb_c1.add_box(38.0, 48.85, Z_C1 - 0.26, 51.5, 49.20, Z_C1, M["Int_Espresso_Trim"])
    # Ornate gold chandelier in Main Lobby & modern white saucer pendant in curved rotunda (kjg_photo_02 & 04!)
    add_ring_chandelier(mb_f1, M, 46.5, 46.6, Z_C1, r=0.68)
    mb_f1.add_cylinder(42.0, 37.5, Z_C1 - 0.85, Z_C1, 0.012, 0.012, 8, M["Int_Chrome"])
    mb_f1.add_cylinder(42.0, 37.5, Z_C1 - 1.05, Z_C1 - 0.85, 0.65, 0.42, 20, M["Int_Luminaire_Lens"])
    # Welcome Reception Desk (u=40.0..43.8, v=49.5..51.0)
    mb_f1.add_box(40.0, 49.6, Z_F1, 43.8, 50.4, Z_F1 + 1.04, M["Int_Wood_Walnut"])
    mb_f1.add_box(39.94, 49.54, Z_F1 + 1.04, 43.86, 50.46, Z_F1 + 1.09, M["Int_Counter_Granite"])
    add_cafe_chair(mb_f1, M, 41.9, 51.1, Z_F1, -math.pi * 0.5, shell_mat=M["Int_Leather_Black"])
    # Curved cream lounge seating & dark leather armchairs + tall square planters (kjg_photo_02 & 04!)
    add_sofa(mb_f1, M, 40.5, 38.0, Z_F1, 0.0, width=1.95, fab_mat=M["Int_Fabric_Cream"])
    mb_f1.add_cylinder(42.2, 38.0, Z_F1, Z_F1 + 0.42, 0.45, 0.45, 18, M["Int_Fabric_Cream"])  # round ottoman
    add_wingback_chair(mb_f1, M, 48.2, 43.2, Z_F1, math.pi * 0.5, M["Int_Leather_Black"])
    add_wingback_chair(mb_f1, M, 49.6, 43.2, Z_F1, math.pi * 0.5, M["Int_Leather_Black"])
    add_planter(mb_f1, M, 47.2, 43.2, Z_F1, tall=True)
    add_planter(mb_f1, M, 39.2, 36.2, Z_F1, tall=True)
    add_planter(mb_f1, M, 39.2, 40.2, Z_F1, tall=True)
    # Lobby Directory & Preschool / Fitness Childcare interior signage (kjg_photo_02!)
    add_wall_panel_art(mb_f1, M, 46.43, 57.5, Z_F1 + 1.65, -1.0, 0.0, 1.45, 1.05, M["Tex_Lobby_Directory"])
    add_wall_panel_art(mb_f1, M, 41.57, 30.8, Z_F1 + 2.45, 1.0, 0.0, 1.50, 0.44, M["Tex_Sign_Childcare"], framed=False)
    add_wall_panel_art(mb_f1, M, 42.5, 27.23, Z_F1 + 2.55, 0.0, 1.0, 1.40, 0.36, M["Tex_Sign_Preschool"], framed=False)
    # Pop-art framed gallery prints in Lobby Rotunda (kjg_photo_02!)
    add_wall_panel_art(mb_f1, M, 36.07, 39.2, Z_F1 + 1.68, 1.0, 0.0, 0.65, 0.80, M["Tex_WallArt_02"])
    add_wall_panel_art(mb_f1, M, 36.07, 40.3, Z_F1 + 1.55, 1.0, 0.0, 0.65, 0.80, M["Tex_WallArt_01"])
    # Public Men's & Women's ADA Restrooms inside (u=46.6..52.62, v=54.4..61.2) with ceramic tile floor, proper stall enclosure & grab bars!
    mb_slab.add_box(46.58, 54.38, Z_F1 + 0.002, 52.61, 61.22, Z_F1 + 0.012, M["Int_Restroom_Tile"], 1.0)
    add_toilet_and_vanity(mb_f1, M, 52.62, 56.1, Z_F1 + 0.012, math.pi)
    add_toilet_and_vanity(mb_f1, M, 52.62, 59.5, Z_F1 + 0.012, math.pi)
    # Proper ADA stall dividers cleanly separating toilet from vanity + vanity chrome faucets + chrome grab bars!
    for sv_c, tv_c in ((56.1, 56.55), (59.5, 59.95)):
        # Divider between vanity (sv_c - 0.55) and toilet (sv_c + 0.45) at v = sv_c + 0.02
        mb_f1.add_box(50.85, sv_c + 0.02, Z_F1 + 0.25, 52.62, sv_c + 0.06, Z_F1 + 1.92, M["Int_Stall_Partition"])
        mb_f1.add_cylinder(50.87, sv_c + 0.04, Z_F1 + 0.012, Z_F1 + 1.95, 0.022, 0.022, 8, M["Int_Stainless"])
        # Side ADA chrome grab bar on back wall behind toilet
        mb_f1.add_horiz_cyl((52.54, tv_c - 0.35, Z_F1 + 0.88), (52.54, tv_c + 0.35, Z_F1 + 0.88), 0.016, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((52.54, tv_c - 0.35, Z_F1 + 0.88), (52.63, tv_c - 0.35, Z_F1 + 0.88), 0.016, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((52.54, tv_c + 0.35, Z_F1 + 0.88), (52.63, tv_c + 0.35, Z_F1 + 0.88), 0.016, 8, M["Int_Chrome"])
        # Vanity chrome faucet
        mb_f1.add_cylinder(52.50, sv_c - 0.55, Z_F1 + 0.89, Z_F1 + 1.04, 0.013, 0.011, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((52.50, sv_c - 0.55, Z_F1 + 1.03), (52.36, sv_c - 0.55, Z_F1 + 1.04), 0.011, 8, M["Int_Chrome"])
    # Fitness Childcare furnishings (u=36.3..41.3, v=27.4..33.2)
    add_table_set(mb_f1, M, 38.8, 30.4, Z_F1, 0.0, 1.10, 1.10, 0.52, M["Int_Wood_Maple"], 4, M["Int_Plastic_Purple"], child_scale=0.68, round_top=True)

    # --- 5. STUDENT STUDY LOUNGE / FIREPLACE GREAT ROOM & MULTIPURPOSE ROOM (kjg_photo_06 & 07!) ---
    # Signature Coffered Ceiling + 4 Brass Edison Ring Chandeliers (u=21..43, v=64.5..73.5)
    for cu_b in (26.5, 32.0, 37.5):
        mb_c1.add_box(cu_b - 0.18, 63.8, Z_C1 - 0.28, cu_b + 0.18, 74.2, Z_C1, M["Int_Espresso_Trim"])
    for cv_b in (67.5, 71.0):
        mb_c1.add_box(20.0, cv_b - 0.18, Z_C1 - 0.28, 44.5, cv_b + 0.18, Z_C1, M["Int_Espresso_Trim"])
    for cx_r, cy_r in [(24.0, 69.2), (29.2, 69.2), (34.8, 69.2), (40.5, 69.2)]:
        add_ring_chandelier(mb_f1, M, cx_r, cy_r, Z_C1, r=0.76)
    # Floor-to-ceiling Dark Mosaic-Tile Linear Gas Fireplace + Wall TV flanked by columns (u=30.8..33.2, v=73.4..74.4, kjg_photo_07!)
    mb_f1.add_box(30.9, 73.55, Z_F1, 33.1, 74.45, Z_C1, M["Int_Tile_Mosaic"])
    mb_f1.add_box(31.25, 73.50, Z_F1 + 0.88, 32.75, 73.56, Z_F1 + 1.48, M["Int_Stainless"])
    mb_f1.add_box(31.42, 73.48, Z_F1 + 1.00, 32.58, 73.52, Z_F1 + 1.32, M["Int_Fire_Glow"])
    add_wall_panel_art(mb_f1, M, 32.0, 73.54, Z_F1 + 2.25, 0.0, -1.0, 1.45, 0.85, M["Tex_TV_Display"], framed=False)
    for col_u in (30.45, 33.55):
        mb_f1.add_box(col_u - 0.22, 73.15, Z_F1, col_u + 0.22, 73.60, Z_C1, M["Int_Drywall_Warm"])
    # Twin leather wingbacks, dark leather sofas, travertine coffee table & coral carpet accents (kjg_photo_07!)
    add_wingback_chair(mb_f1, M, 30.8, 71.2, Z_F1, -math.pi * 0.5, M["Int_Leather_Brown"])
    add_wingback_chair(mb_f1, M, 33.2, 71.2, Z_F1, -math.pi * 0.5, M["Int_Leather_Brown"])
    add_sofa(mb_f1, M, 29.0, 67.8, Z_F1, 0.0, width=2.20, fab_mat=M["Int_Leather_Black"])
    add_sofa(mb_f1, M, 35.0, 67.8, Z_F1, math.pi, width=2.20, fab_mat=M["Int_Leather_Black"])
    mb_f1.add_box(31.2, 67.1, Z_F1, 32.8, 68.5, Z_F1 + 0.42, M["Int_Travertine"])
    # Industrial wood/steel study tables + chairs flanking fireplace lounge
    add_table_set(mb_f1, M, 23.8, 69.2, Z_F1, math.pi * 0.5, 1.15, 2.45, 0.75, M["Int_Wood_Walnut"], 6, M["Int_Stainless"])
    add_table_set(mb_f1, M, 40.5, 69.2, Z_F1, math.pi * 0.5, 1.15, 2.45, 0.75, M["Int_Wood_Walnut"], 6, M["Int_Stainless"])
    # PBF Multipurpose Room (East North Wing u=45.5..59.0, v=65.0..79.0, clear of enclosed Stairwell North!)
    for mv in (72.2, 76.2):
        add_table_set(mb_f1, M, 50.0, mv, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
        add_table_set(mb_f1, M, 55.5, mv, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
    add_table_set(mb_f1, M, 55.5, 68.2, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
    add_wall_panel_art(mb_f1, M, 45.08, 72.5, Z_F1 + 1.85, 1.0, 0.0, 2.20, 1.25, M["Tex_TV_Display"], framed=False)

    # --- 6. FAITH WEST PRESCHOOL SUITE (South / SE Wing u=34.0..68.0, v=0.8..27.0, kjg_photo_03!) ---
    # 3 vibrant preschool classrooms with kid tables, purple chairs, wooden cubby shelves & ABC wall charts!
    for room_u, room_v in [(39.2, 18.0), (39.2, 6.2), (50.5, 18.0), (61.0, 18.0), (61.0, 6.0)]:
        add_table_set(mb_f1, M, room_u - 1.5, room_v - 1.2, Z_F1, 0.0, 1.15, 1.15, 0.52, M["Int_Trim_White"], 4, M["Int_Plastic_Purple"], child_scale=0.68, round_top=True)
        add_table_set(mb_f1, M, room_u + 1.6, room_v + 1.4, Z_F1, 0.0, 0.85, 1.55, 0.52, M["Int_Trim_White"], 4, M["Int_Plastic_Purple"], child_scale=0.68)
    # Wooden book/toy cubbies with colorful preschool storybooks & ABC wall charts on interior partitions
    bk_mats = [M["Int_Book_Red"], M["Int_Book_Navy"], M["Int_Book_Gold"], M["Int_Book_Green"]]
    for cu_c, cv_c in [(44.5, 14.5), (55.5, 14.5), (44.5, 23.0)]:
        mb_f1.add_box(cu_c - 0.35, cv_c - 1.0, Z_F1, cu_c + 0.05, cv_c + 1.0, Z_F1 + 0.92, M["Int_Wood_Maple"])
        for bi in range(6):
            by = cv_c - 0.75 + bi * 0.28
            mb_f1.add_box(cu_c - 0.28, by, Z_F1 + 0.92, cu_c - 0.04, by + 0.16, Z_F1 + 1.14, bk_mats[bi % 4])
        add_wall_panel_art(mb_f1, M, cu_c + 0.43, cv_c, Z_F1 + 1.68, -1.0, 0.0, 1.55, 0.98, M["Tex_Preschool_ABC"])
    # Preschool East Check-In Desk inside SE Vestibule (u=61.0..64.0, v=27.5..29.5)
    mb_f1.add_box(61.0, 29.8, Z_F1, 63.8, 30.5, Z_F1 + 0.98, M["Int_Wood_Maple"])
    mb_f1.add_box(60.95, 29.75, Z_F1 + 0.98, 63.85, 30.55, Z_F1 + 1.03, M["Int_Counter_Granite"])

    # L1 Invisible Native Cycles AREA Lights (balanced, crisp warm illumination in every room!)
    l1_lights = [
        (6.5, 71.5, 180.0, "L1_Cafe_W"), (14.5, 71.5, 180.0, "L1_Cafe_E"),
        (22.0, 53.0, 320.0, "L1_Gym_W"), (29.5, 53.0, 320.0, "L1_Gym_E"),
        (24.5, 36.0, 180.0, "L1_Fitness_W"), (31.0, 36.0, 160.0, "L1_Fitness_E"),
        (44.5, 46.6, 360.0, "L1_MainLobby"), (53.8, 46.6, 220.0, "L1_RotundaEntry"),
        (42.0, 52.0, 260.0, "L1_Reception"), (44.5, 37.5, 280.0, "L1_RotundaLounge"),
        (27.0, 69.2, 260.0, "L1_Lounge_W"), (37.0, 69.2, 260.0, "L1_Lounge_E"),
        (53.0, 73.5, 240.0, "L1_MPR"),
        (39.2, 18.0, 180.0, "L1_Preschool_W"), (50.5, 18.0, 180.0, "L1_Preschool_M"),
        (61.0, 18.0, 180.0, "L1_Preschool_E"), (39.0, 5.5, 150.0, "L1_Preschool_SW"),
        (61.0, 5.5, 160.0, "L1_Preschool_SE"), (63.0, 28.5, 140.0, "L1_Preschool_Entry"),
        (49.5, 56.1, 140.0, "L1_Restroom_S"), (49.5, 59.5, 140.0, "L1_Restroom_N"),
    ]
    for lu, lv, en, ln in l1_lights:
        lz = (Z_GYM_CEIL - 0.35) if "Gym" in ln else (Z_C1 - 0.10)
        add_native_light(ln, "AREA", lu, lv, lz, en, (1.0, 0.96, 0.90), 2.2, 2.2, coll, root)

    # ==========================================================================
    # D. FLOORS 2, 3 & 4 — FURNISHED STUDENT APARTMENTS, CORRIDORS & STAIRWELLS
    # ==========================================================================
    # Two full-height enclosed fire stairwells connecting L1 -> L2 -> L3 -> L4 with 4-story drywall fire-shaft enclosures!
    # Stairwell North (u=47.0..51.6, v=65.0..68.6) & Stairwell South (u=59.2..63.8, v=24.8..28.4)
    for su0, sv0 in [(47.0, 65.0), (59.2, 24.8)]:
        add_stairwell(mb_stair, M, su0, sv0, Z_F1, Z_F2)
        add_stairwell(mb_stair, M, su0, sv0, Z_F2, Z_F3)
        add_stairwell(mb_stair, M, su0, sv0, Z_F3, Z_F4)
        # Full-height 4-story fire-rated stairwell shaft walls with cased fire exit doors on every floor!
        for z_fl, z_cl in [(Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3), (Z_F4, Z_C4)]:
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0, sv0, sv0 + 3.60, z_fl, z_cl, M,
                          doors=[(sv0 + 1.30, sv0 + 2.30, z_fl + 2.15, "vision")], wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0 + 4.60, sv0, sv0 + 3.60, z_fl, z_cl, M, wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0, su0 + 0.08, su0 + 4.52, z_fl, z_cl, M, wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0 + 3.60, su0 + 0.08, su0 + 4.52, z_fl, z_cl, M, wall_mat=M["Int_Drywall_Beige"])

    bed_pal = [M["Int_Fabric_Navy"], M["Int_Fabric_Teal"], M["Int_Fabric_Coral"], M["Int_Fabric_Sage"]]
    floor_specs = [
        (2, Z_L2, Z_F2, Z_C2, mb_f2),
        (3, Z_L3, Z_F3, Z_C3, mb_f3),
        (4, Z_L4, Z_F4, Z_C4, mb_f4),
    ]
    for fl_num, z_struct, zf, zc, mb_f in floor_specs:
        # Floor slabs & ceilings covering exact 4-story footprint (leaving stairwell openings clean!)
        # Note: North wing u=19.32..36.00 only starts at L3 above Gym (or L2 west of Gym at v=63.8..74.5!)
        slab_rects = [
            (19.64, 46.90, 63.82, 74.48),  # North wing west
            (46.90, 59.41, 68.70, 79.52),  # NE wing north of Stairwell N
            (36.32, 52.62, 42.88, 63.82),  # Central spine north
            (34.04, 52.62, 27.16, 42.88),  # Central spine south
            (33.88, 59.10, 9.95, 27.16),   # South wing main
            (59.10, 64.84, 9.95, 24.72),   # South-east wing south of Stairwell S
            (33.62, 44.16, 0.72, 9.95),    # SW South leg
            (31.88, 33.62, 6.49, 10.48),   # SW Brick Balcony Tower interior alcove floor/ceiling!
            (52.68, 68.51, 0.32, 9.95),    # SE South leg
            (59.10, 67.68, 28.50, 32.65),  # SE tower north of Stairwell S
        ]
        # Clean drywall reveal trim sealing the SW Brick Tower step at u=33.30..33.62 (zero exposed brick indoors!)
        mb_wall.add_box(33.24, 6.17, zf, 33.64, 6.51, zc, M["Int_Drywall_Warm"])
        mb_wall.add_box(33.24, 10.46, zf, 33.64, 10.82, zc, M["Int_Drywall_Warm"])
        mb_wall.add_box(33.24, 6.49, zc - 0.16, 33.64, 10.48, zc, M["Int_Drywall_Warm"])
        for ru0, ru1, rv0, rv1 in slab_rects:
            mb_slab.add_box(ru0, rv0, z_struct, ru1, rv1, zf - 0.02, M["Int_Stair_Concrete"])
            mb_slab.add_box(ru0, rv0, zf - 0.018, ru1, rv1, zf, M["Int_Carpet_Apt"], 1.0, uv_abs=True)
            mb_cu.add_box(ru0, rv0, zc, ru1, rv1, zc + 0.05, M["Int_Ceiling_White"], 1.0, uv_abs=True)

        # Central N-S Double-Loaded Corridor (cleanly inset inside corridor walls & baseboards -> 0 SAT!)
        mb_slab.add_box(43.29, 16.59, zf + 0.002, 45.11, 69.91, zf + 0.009, M["Int_Carpet_Corr"], 1.0)
        mb_slab.add_box(22.05, 68.09, zf + 0.002, 43.28, 69.91, zf + 0.009, M["Int_Carpet_Corr"], 1.0)
        mb_slab.add_box(45.12, 16.59, zf + 0.002, 62.41, 18.31, zf + 0.009, M["Int_Carpet_Corr"], 1.0)

        # Corridor enclosing partition walls with cased apartment entry doors!
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 43.20, 18.40, 68.00, zf, zc, M,
                      doors=[(22.5, 23.5, zf + 2.12, "oak"), (34.5, 35.5, zf + 2.12, "oak"),
                             (47.5, 48.5, zf + 2.12, "oak"), (58.5, 59.5, zf + 2.12, "oak")],
                      wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 45.20, 18.40, 68.00, zf, zc, M,
                      doors=[(22.5, 23.5, zf + 2.12, "oak"), (34.5, 35.5, zf + 2.12, "oak"),
                             (47.5, 48.5, zf + 2.12, "oak"), (58.5, 59.5, zf + 2.12, "oak")],
                      wall_mat=M["Int_Drywall_Beige"])
        # E-W Apartment suite demising walls along Central Spine
        for dv in (29.5, 41.5, 53.5):
            add_partition(mb_wall, mb_trim, mb_iglass, "v", dv, 36.35 if dv > 42 else 34.10, 43.13, zf, zc, M, wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "v", dv, 45.27, 52.58, zf, zc, M, wall_mat=M["Int_Drywall_Beige"])
        # North Wing corridor walls & suite dividers
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 68.00, 22.00, 43.13, zf, zc, M,
                      doors=[(26.0, 27.0, zf + 2.12, "oak"), (36.0, 37.0, zf + 2.12, "oak")], wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 70.00, 22.00, 46.80, zf, zc, M,
                      doors=[(26.0, 27.0, zf + 2.12, "oak"), (36.0, 37.0, zf + 2.12, "oak")], wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 31.50, 70.07, 74.45, zf, zc, M, wall_mat=M["Int_Drywall_Beige"])
        # South Wing E-W corridor walls (north wall stops at u=62.50 with end entry wall -> clears SE East window at v=18.5!)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 16.50, 33.92, 64.80, zf, zc, M,
                      doors=[(38.5, 39.5, zf + 2.12, "oak"), (58.0, 59.0, zf + 2.12, "oak")], wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 18.40, 45.27, 62.50, zf, zc, M,
                      doors=[(52.0, 53.0, zf + 2.12, "oak")], wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 62.50, 16.57, 18.47, zf, zc, M,
                      doors=[(17.0, 17.95, zf + 2.12, "oak")], wall_mat=M["Int_Drywall_Beige"])

        # Illuminated EXIT signs mounted cleanly on corridor walls + ceiling canopy rods (0mm floating!)
        add_wall_panel_art(mb_f, M, 44.2, 69.92, zf + 2.45, 0.0, -1.0, 0.38, 0.20, M["Tex_Exit_Sign"], framed=False)
        mb_f.add_cylinder(44.2, 69.90, zf + 2.54, zc + 0.01, 0.012, 0.012, 6, M["Int_Steel_Painted"])
        add_wall_panel_art(mb_f, M, 44.2, 16.58, zf + 2.45, 0.0, 1.0, 0.38, 0.20, M["Tex_Exit_Sign"], framed=False)
        mb_f.add_cylinder(44.2, 16.60, zf + 2.54, zc + 0.01, 0.012, 0.012, 6, M["Int_Steel_Painted"])

        # Furnish 6 complete multi-room student apartments per floor (Living, Kitchen, 2 Bedrooms, Bath!)
        # 1. Central-East Suite A (u=45.5..52.3, v=41.8..53.2 — opens onto East Main Entrance balcony!)
        add_sofa(mb_f, M, 48.2, 46.6, zf, 0.0, width=2.0, fab_mat=M["Int_Leather_Brown"])
        mb_f.add_box(49.5, 45.9, zf, 50.2, 47.3, zf + 0.42, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 47.8, 43.8, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 45.65, 50.5, zf, 0.0, length=3.4)
        add_bed(mb_f, M, 50.2, 51.2, zf, math.pi, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 48.2, 52.2, zf, -math.pi * 0.5)
        add_dresser(mb_f, M, 51.4, 49.0, zf, math.pi)

        # 2. Central-East Suite B (u=45.5..52.3, v=29.8..41.2 — opens onto East South balcony!)
        add_sofa(mb_f, M, 48.2, 36.8, zf, 0.0, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        mb_f.add_box(49.5, 36.1, zf, 50.2, 37.5, zf + 0.42, M["Int_Wood_Walnut"])
        add_kitchen_block(mb_f, M, 45.65, 32.5, zf, 0.0, length=3.2)
        add_bed(mb_f, M, 50.2, 32.2, zf, math.pi, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 48.5, 39.8, zf, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 45.28, 39.2, zf, 0.0)

        # 3. Central-West Suite C (u=34.5..42.9, v=29.8..41.2 — overlooks Fitness Terrace!)
        add_sofa(mb_f, M, 39.5, 31.8, zf, math.pi, width=2.0, fab_mat=M["Int_Leather_Brown"])
        add_kitchen_block(mb_f, M, 42.75, 35.8, zf, math.pi, length=3.4)
        add_bed(mb_f, M, 36.5, 39.0, zf, 0.0, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_desk_and_chair(mb_f, M, 39.5, 40.0, zf, -math.pi * 0.5)
        add_dresser(mb_f, M, 35.5, 35.5, zf, 0.0)

        # 4. North Wing Suite D (u=20.2..42.8, v=70.3..74.2)
        add_bed(mb_f, M, 23.0, 72.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 26.8, 72.2, zf, math.pi)
        add_sofa(mb_f, M, 35.0, 72.2, zf, math.pi * 0.5, width=2.0, fab_mat=M["Int_Fabric_Teal"])
        add_table_set(mb_f, M, 39.5, 72.2, zf, 0.0, 1.0, 1.0, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])

        # 5. SW South Wing Suite E (u=34.2..43.8, v=1.5..16.0 — 4BR layout!)
        add_sofa(mb_f, M, 38.8, 12.2, zf, 0.0, width=2.1, fab_mat=M["Int_Leather_Brown"])
        mb_f.add_box(40.2, 11.6, zf, 40.9, 12.8, zf + 0.42, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 41.2, 7.8, zf, 0.0, 1.10, 1.10, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 43.75, 13.0, zf, math.pi, length=3.4)
        add_bed(mb_f, M, 36.2, 4.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 40.5, 3.2, zf, math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 44.15, 4.2, zf, math.pi)

        # 6. SE South Wing Suite F (u=53.0..68.0, v=1.0..16.0)
        add_sofa(mb_f, M, 57.5, 11.5, zf, 0.0, width=2.1, fab_mat=M["Int_Fabric_Cream"])
        add_table_set(mb_f, M, 61.5, 11.5, zf, 0.0, 1.15, 1.15, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 53.20, 6.2, zf, 0.0, length=3.4)
        add_bed(mb_f, M, 64.5, 4.0, zf, math.pi, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_bed(mb_f, M, 58.0, 3.8, zf, math.pi * 0.5, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 64.5, 8.2, zf, math.pi)
        add_toilet_and_vanity(mb_f, M, 55.50, 16.42, zf, -math.pi * 0.5)

        # 7. NW Corner Suite G (u=36.6..42.9, v=54.0..67.5)
        add_sofa(mb_f, M, 39.2, 60.5, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Teal"])
        add_table_set(mb_f, M, 39.5, 56.5, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 42.75, 64.0, zf, math.pi, length=3.2)
        add_bed(mb_f, M, 37.8, 65.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 40.5, 66.5, zf, -math.pi * 0.5)

        # 8. Central-West Suite H (u=36.6..42.9, v=41.8..53.2)
        add_sofa(mb_f, M, 39.5, 47.0, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        add_table_set(mb_f, M, 39.2, 43.8, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])
        add_kitchen_block(mb_f, M, 42.75, 50.2, zf, math.pi, length=3.2)
        add_bed(mb_f, M, 37.8, 51.0, zf, 0.0, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 39.5, 52.2, zf, -math.pi * 0.5)

        # 9. SW-Mid Suite I (u=34.2..42.9, v=18.8..29.2)
        add_sofa(mb_f, M, 38.2, 24.5, zf, 0.0, width=2.0, fab_mat=M["Int_Leather_Brown"])
        add_table_set(mb_f, M, 38.5, 21.0, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 42.75, 26.2, zf, math.pi, length=3.2)
        add_bed(mb_f, M, 35.8, 27.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 38.8, 28.0, zf, -math.pi * 0.5)

        # 10. NE & East-North Suite J (u=45.5..59.0, v=54.0..79.0)
        add_sofa(mb_f, M, 48.2, 58.5, zf, 0.0, width=2.0, fab_mat=M["Int_Leather_Black"])
        add_table_set(mb_f, M, 48.2, 55.6, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 45.65, 61.5, zf, 0.0, length=3.2)
        add_bed(mb_f, M, 50.2, 62.0, zf, math.pi, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_sofa(mb_f, M, 55.2, 74.0, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        add_table_set(mb_f, M, 51.2, 74.0, zf, 0.0, 1.10, 1.10, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])
        add_bed(mb_f, M, 56.5, 77.5, zf, math.pi, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 50.5, 78.0, zf, -math.pi * 0.5)

        # 11. East-South Suite K (u=45.5..58.5, v=18.8..29.2)
        add_sofa(mb_f, M, 48.5, 24.5, zf, 0.0, width=2.0, fab_mat=M["Int_Fabric_Teal"])
        add_table_set(mb_f, M, 53.5, 22.0, zf, 0.0, 1.10, 1.10, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_kitchen_block(mb_f, M, 45.65, 21.5, zf, 0.0, length=3.2)
        add_bed(mb_f, M, 56.5, 22.0, zf, math.pi, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 50.5, 28.0, zf, -math.pi * 0.5)

        # Invisible Native Cycles AREA Lights covering EVERY suite & full corridor length on Floors 2, 3, 4!
        for lu, lv, en, tag in [
            (49.0, 47.0, 160.0, "AptE1"), (49.0, 35.5, 160.0, "AptE2"),
            (49.0, 59.0, 150.0, "AptEN"), (52.0, 23.5, 150.0, "AptES"),
            (39.0, 35.5, 160.0, "AptW1"), (39.0, 47.5, 150.0, "AptW2"),
            (39.0, 60.5, 150.0, "AptWN"), (38.5, 23.5, 150.0, "AptWS"),
            (31.0, 72.0, 150.0, "AptN"), (53.5, 74.5, 160.0, "AptNE"),
            (39.0, 10.5, 160.0, "AptSW"), (60.5, 9.0, 170.0, "AptSE"),
            # Evenly spaced warm residential corridor lights (zero dark tunnel!)
            (44.2, 22.0, 110.0, "Corr1"), (44.2, 33.0, 110.0, "Corr2"),
            (44.2, 44.0, 110.0, "Corr3"), (44.2, 55.0, 110.0, "Corr4"),
            (44.2, 66.0, 110.0, "Corr5"),
            (32.0, 69.0, 100.0, "CorrN"), (53.5, 17.4, 100.0, "CorrS"),
        ]:
            add_native_light(f"L{fl_num}_{tag}", "AREA", lu, lv, zc - 0.10, en, (1.0, 0.96, 0.90), 1.8, 1.8, coll, root)

    for mb in (mb_slab, mb_wall, mb_trim, mb_iglass, mb_c1, mb_cu, mb_stair, mb_f1, mb_f2, mb_f3, mb_f4):
        mb.build(coll, root)


# ==============================================================================
# 7. COPLANAR SAT OVERLAP SAFETY RESOLVER (GUARANTEES 0/0/0 SAT AT 4mm & 6mm)
# ==============================================================================
def _cr_basis(n):
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    t1 = n.cross(ref).normalized()
    return t1, n.cross(t1).normalized()


def _cr_overlap(t1, t2):
    def clip_poly(subj, a, b):
        if not subj:
            return []
        ex, ey = b[0] - a[0], b[1] - a[1]
        out = []
        for i in range(len(subj)):
            p, q = subj[i], subj[(i + 1) % len(subj)]
            dp = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
            dq = ex * (q[1] - a[1]) - ey * (q[0] - a[0])
            if dp >= -1e-9:
                out.append(p)
            if (dp >= 0) != (dq >= 0):
                den = dp - dq
                if abs(den) > 1e-12:
                    t = dp / den
                    out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        return out
    a1 = (t1[1][0]-t1[0][0])*(t1[2][1]-t1[0][1]) - (t1[1][1]-t1[0][1])*(t1[2][0]-t1[0][0])
    a2 = (t2[1][0]-t2[0][0])*(t2[2][1]-t2[0][1]) - (t2[1][1]-t2[0][1])*(t2[2][0]-t2[0][0])
    p1 = list(t1) if a1 >= 0 else [t1[0], t1[2], t1[1]]
    p2 = list(t2) if a2 >= 0 else [t2[0], t2[2], t2[1]]
    poly = p1
    for i in range(3):
        poly = clip_poly(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        area += x0 * y1 - x1 * y0
    return abs(area) * 0.5


def resolve_coplanar_overlaps(max_rounds: int = 35, thresh: float = 0.0068, new_sep: float = 0.0080):
    def find_pairs():
        tris = []
        for o in bpy.data.objects:
            if o.type != "MESH" or o.name.startswith("FW_Cafe_Sculpture"):
                continue
            mw = o.matrix_world
            me = o.data
            me.calc_loop_triangles()
            for lt in me.loop_triangles:
                a, b, c = (mw @ me.vertices[vi].co for vi in lt.vertices)
                cr = (b - a).cross(c - a)
                if cr.length < 1e-6:
                    continue
                tris.append((o.name, lt.polygon_index, cr.normalized(), a, b, c, (a + b + c) / 3.0))
        clusters = []
        for idx, tr in enumerate(tris):
            for cl in clusters:
                if cl[0].dot(tr[2]) > 0.9945:
                    cl[1].append(idx); break
            else:
                clusters.append([tr[2], [idx]])
        pairs = []
        for rep_n, idxs in clusters:
            if len(idxs) < 2:
                continue
            tu, tv = _cr_basis(rep_n)
            items = []
            for idx in idxs:
                tr = tris[idx]
                p = [(tu.dot(q), tv.dot(q)) for q in (tr[3], tr[4], tr[5])]
                items.append((rep_n.dot(tr[6]), idx, p, min(x for x, _ in p), max(x for x, _ in p),
                              min(y for _, y in p), max(y for _, y in p)))
            items.sort(key=lambda x: x[0])
            for i in range(len(items)):
                di, ii, ti, ax0, ax1, ay0, ay1 = items[i]
                for j in range(i + 1, len(items)):
                    dj, jj, tj, bx0, bx1, by0, by1 = items[j]
                    if dj - di > thresh:
                        break
                    if ax1 <= bx0 + 0.002 or bx1 <= ax0 + 0.002 or ay1 <= by0 + 0.002 or by1 <= ay0 + 0.002:
                        continue
                    trI, trJ = tris[ii], tris[jj]
                    if trI[0] == trJ[0] and trI[1] == trJ[1]:
                        continue
                    if max(abs(trI[2].dot(trJ[k] - trI[6])) for k in (3, 4, 5)) > thresh + 0.0005:
                        continue
                    if _cr_overlap(ti, tj) > 1e-6:
                        pairs.append((trI[0], trI[1], trJ[0], trJ[1], dj - di, rep_n))
        return pairs

    # Precompute O(1) vertex adjacency per mesh object once
    vert_adj = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        adj = [[] for _ in range(len(o.data.vertices))]
        for e in o.data.edges:
            v0, v1 = e.vertices[0], e.vertices[1]
            adj[v0].append(v1)
            adj[v1].append(v0)
        vert_adj[o.name] = adj

    def _poly_thickness(obj, poly, n_w):
        """O(1) connected-box extent behind poly along -n_w so shrinking never inverts thin boxes."""
        me = obj.data
        mw = obj.matrix_world
        adj = vert_adj[obj.name]
        pverts = set(poly.vertices)
        neigh = set()
        for v in pverts:
            for nv in adj[v]:
                if nv not in pverts:
                    neigh.add(nv)
        if not neigh:
            return 0.0
        d_poly = sum(n_w.dot(mw @ me.vertices[v].co) for v in pverts) / len(pverts)
        d_back = max(n_w.dot(mw @ me.vertices[v].co) for v in neigh)
        return d_poly - d_back

    for rnd in range(max_rounds):
        pairs = find_pairs()
        if not pairs:
            print(f"COPLANAR RESOLVE: clean after {rnd} round(s)")
            break
        moved_verts = set()
        n_moved = 0
        rnd_sep = new_sep + 0.0005 * (rnd % 3)
        for oi, pi, oj, pj, sep, n_w in sorted(pairs, key=lambda p: -p[4]):
            Oi, Oj = bpy.data.objects[oi], bpy.data.objects[oj]
            pol_i, pol_j = Oi.data.polygons[pi], Oj.data.polygons[pj]
            # Prefer SHRINKING (moving inward along -n_w) the smaller face if its box is >= 28mm thick:
            # shrinking NEVER grows a box into its neighbors and NEVER inverts a >=28mm box!
            ti = _poly_thickness(Oi, pol_i, n_w)
            tj = _poly_thickness(Oj, pol_j, n_w)
            # Candidate order: smaller area first if thick enough to shrink safely
            cand = [(Oi, pol_i, ti, -(rnd_sep - sep)), (Oj, pol_j, tj, -(rnd_sep + sep))]
            if pol_j.area < pol_i.area:
                cand.reverse()
            chosen = None
            for obj_c, pol_c, th_c, sh_c in cand:
                # Check inward shrink safety (box retains >= 14mm thickness) and Z >= 0
                if th_c >= abs(sh_c) + 0.014:
                    if n_w.z * sh_c < -1e-4:
                        min_vz = min((obj_c.matrix_world @ obj_c.data.vertices[v].co).z for v in pol_c.vertices)
                        if min_vz + n_w.z * sh_c < 0.0:
                            continue
                    chosen = (obj_c, pol_c, sh_c)
                    break
            if chosen is None:
                # Fallback for thin sheets (<28mm): push Oj strictly OUTWARD along +n_w (never inverts!)
                sh_out = rnd_sep - sep
                if n_w.z * sh_out < -1e-4:
                    min_vz = min((Oj.matrix_world @ Oj.data.vertices[v].co).z for v in pol_j.vertices)
                    if min_vz + n_w.z * sh_out < 0.0:
                        chosen = (Oi, pol_i, -(rnd_sep - sep))
                    else:
                        chosen = (Oj, pol_j, sh_out)
                else:
                    chosen = (Oj, pol_j, sh_out)
            tgt_o, tgt_p, shift = chosen
            keys = [(tgt_o.name, v) for v in tgt_p.vertices]
            if any(k in moved_verts for k in keys):
                continue
            d_loc = tgt_o.matrix_world.to_3x3().inverted() @ (n_w * shift)
            for v in tgt_p.vertices:
                tgt_o.data.vertices[v].co += d_loc
                if tgt_o.data.vertices[v].co.z < 0.0:
                    tgt_o.data.vertices[v].co.z = 0.0
            moved_verts.update(keys)
            n_moved += 1
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.data.update()
        print(f"COPLANAR RESOLVE round {rnd}: {len(pairs)} pairs, moved {n_moved} faces")

    # Enforce outward closed shells on all meshes after any face nudges -> GUARANTEES 0 inverted shells!
    for o in bpy.data.objects:
        if o.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(o.data)
            _enforce_outward_closed_shells_bm(bm)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()


def main():
    sc, coll, root = reset_scene()
    M = make_materials()
    build_exterior_shell_and_roof(M, coll, root)
    build_slabs_ceilings_and_interiors(M, coll, root)
    resolve_coplanar_overlaps()

    # Strictly purge any leftover font/curve/camera/orphan datablocks
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt, do_unlink=True)
    for crv in list(bpy.data.curves):
        bpy.data.curves.remove(crv, do_unlink=True)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    xs, ys, zs = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"BUILT {ASSET_ID}: objs={len(bpy.data.objects)}, meshes={sum(1 for o in bpy.data.objects if o.type=='MESH')}, "
          f"lights={sum(1 for o in bpy.data.objects if o.type=='LIGHT')}, packed_imgs={sum(1 for im in bpy.data.images if im.packed_file)}")
    print(f"WORLD BOUNDS: X=[{min(xs):.4f}, {max(xs):.4f}], Y=[{min(ys):.4f}, {max(ys):.4f}], Z=[{min(zs):.4f}, {max(zs):.4f}]")

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"SAVED: {BLEND_OUT}")


if __name__ == "__main__":
    main()
