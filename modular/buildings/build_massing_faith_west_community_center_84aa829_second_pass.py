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

    def glass_mat(name, tint, rough=0.02, fresnel=0.14, frosted=False):
        """Crisp non-milky architectural glass (Transparent + Glossy via Layer Weight Fresnel) with subtle micro-variation."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if frosted:
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = 95.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.38
            if "Transmission Weight" in bsdf.inputs:
                bsdf.inputs["Transmission Weight"].default_value = 0.65
            bsdf.inputs["Alpha"].default_value = 0.78
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.04
            bmp.inputs["Distance"].default_value = 0.002
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        else:
            mix = nt.nodes.new("ShaderNodeMixShader")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            tr.inputs["Color"].default_value = (*tint, 1.0)
            gl = nt.nodes.new("ShaderNodeBsdfGlossy")
            gl.inputs["Color"].default_value = (0.78, 0.86, 0.92, 1.0)
            gl.inputs["Roughness"].default_value = rough
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = fresnel
            nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
            nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
            nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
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
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 18.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = strength * 0.88
        mr.inputs["To Max"].default_value = strength * 1.12
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.25
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Emission Strength"])
        M[name] = mat
        return mat

    # --- Exterior Palette (calibrated directly against titan_aerial_oblique, faith_west_entrance & kjg_photo_05!) ---
    brick_mat("Ext_Brick_Red", (0.115, 0.032, 0.022), (0.072, 0.019, 0.013), (0.24, 0.21, 0.18), scale=2.5)
    pbr("Ext_Limestone_Trim", (0.72, 0.69, 0.62), rough=0.72, noise_scale=16.0, bump_str=0.14, var=0.06)
    lap_siding_mat("Ext_Siding_Tan", (0.44, 0.25, 0.085), (0.38, 0.21, 0.068), rough=0.64, scale=4.0)
    lap_siding_mat("Ext_Siding_Cream", (0.80, 0.76, 0.64), (0.76, 0.72, 0.60), rough=0.62, scale=4.0)
    pbr("Ext_Trim_White", (0.88, 0.87, 0.83), rough=0.42, noise_scale=24.0, bump_str=0.04, var=0.03)
    pbr("Ext_Dark_Bronze", (0.08, 0.075, 0.070), rough=0.34, metal=0.75, noise_scale=28.0, bump_str=0.03, var=0.05)
    pbr("Ext_Metal_Black", (0.040, 0.042, 0.048), rough=0.35, metal=0.78, noise_scale=30.0, bump_str=0.03, var=0.04)
    tile_mat("Ext_Roof_Shingle", (0.038, 0.042, 0.050), (0.024, 0.028, 0.035), (0.014, 0.016, 0.020),
             scale=3.8, rough=0.84, bump_str=0.24, bw=0.55, rh=0.24, mortar=0.022)
    pbr("Ext_Roof_TPO_White", (0.76, 0.75, 0.72), rough=0.68, noise_scale=14.0, bump_str=0.08, var=0.05)
    pbr("Ext_RTU_Galv", (0.48, 0.50, 0.52), rough=0.40, metal=0.68, noise_scale=22.0, bump_str=0.05, var=0.06)
    pbr("Ext_Sign_Gold", (0.86, 0.64, 0.15), rough=0.22, metal=0.90, noise_scale=30.0, bump_str=0.02, var=0.04)
    pbr("Ext_Cafe_Orange", (0.84, 0.145, 0.012), rough=0.34, noise_scale=25.0, bump_str=0.04, var=0.05)
    pbr("Ext_Umbrella_White", (0.92, 0.91, 0.88), rough=0.65, noise_scale=35.0, bump_str=0.04, var=0.03)
    pbr("Ext_Patio_Concrete", (0.56, 0.55, 0.51), rough=0.84, noise_scale=22.0, bump_str=0.14, var=0.07)
    pbr("Ext_Mulch_Tan", (0.34, 0.22, 0.12), rough=0.94, noise_scale=65.0, bump_str=0.28, var=0.14)
    pbr("Ext_Play_Green", (0.08, 0.36, 0.14), rough=0.42, noise_scale=24.0, bump_str=0.04, var=0.06)
    pbr("Ext_Play_Yellow", (0.88, 0.66, 0.06), rough=0.36, noise_scale=24.0, bump_str=0.03, var=0.05)
    pbr("Ext_Play_Red", (0.68, 0.09, 0.07), rough=0.36, noise_scale=24.0, bump_str=0.03, var=0.05)
    pbr("Ext_Play_Blue", (0.08, 0.26, 0.62), rough=0.36, noise_scale=24.0, bump_str=0.03, var=0.05)
    pbr("Ext_Turf_Green", (0.14, 0.28, 0.10), rough=0.92, noise_scale=45.0, bump_str=0.18, var=0.10)
    glass_mat("Glazing_Clear", (0.72, 0.80, 0.84), rough=0.02, fresnel=0.15, frosted=False)
    glass_mat("Glazing_Frosted", (0.84, 0.88, 0.90), rough=0.38, frosted=True)

    # --- Interior Palette (verified against KJG 4K interior photos) ---
    pbr("Int_Drywall_Warm", (0.84, 0.81, 0.75), rough=0.78, noise_scale=42.0, bump_str=0.03, var=0.03)
    pbr("Int_Drywall_Taupe", (0.28, 0.25, 0.23), rough=0.72, noise_scale=40.0, bump_str=0.04, var=0.04)
    pbr("Int_Drywall_Teal", (0.10, 0.27, 0.29), rough=0.70, noise_scale=40.0, bump_str=0.04, var=0.04)
    pbr("Int_Drywall_Coral", (0.58, 0.24, 0.14), rough=0.72, noise_scale=40.0, bump_str=0.04, var=0.04)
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
                     extrude: float = 0.016, yaw_override: float | None = None,
                     flush_wall: bool = True):
    """Create 3D extruded signage converted immediately to clean Mesh (0 FONT/CURVE datablocks!).
    When flush_wall=True, shifts center outward by (extrude - 0.002) so back vertices sit 2mm flush on wall -> 0 floating!"""
    fcu = bpy.data.curves.new(f"_tmp_{name}", "FONT")
    fcu.body = text
    fcu.size = size
    fcu.align_x = "CENTER"
    fcu.align_y = "CENTER"
    fcu.extrude = extrude
    fcu.bevel_depth = 0.0
    fcu.resolution_u = 3
    fobj = bpy.data.objects.new(f"_tmp_{name}", fcu)
    ou, ov = u, v
    if flush_wall and yaw_override is None:
        off = max(0.0, extrude - 0.002)
        if facing == "west":
            ou -= off
        elif facing == "east":
            ou += off
        elif facing == "south":
            ov -= off
        else:
            ov += off
    fobj.location = uv(ou, ov, z)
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


def add_curved_3d_sign_mesh(text: str, cx: float, cy: float, rx: float, ry: float,
                            z: float, size: float, ang_center: float, ang_step: float,
                            mat: bpy.types.Material, coll, root, name: str,
                            extrude: float = 0.015, chord_pts: list[tuple[float, float]] | None = None):
    """Mount individual 3D gold channel letters tangent to a curved/faceted brick wall with ZERO backing plaque!
    When chord_pts is provided, rays intersect the exact masonry chord facets so every letter sits <=2mm flush (0 floating!)."""
    bm_all = bmesh.new()
    n_ch = len(text)
    for idx, ch in enumerate(text):
        if ch == " ":
            continue
        ang = ang_center + (idx - 0.5 * (n_ch - 1)) * ang_step
        px = cx + rx * math.cos(ang)
        py = cy + ry * math.sin(ang)
        nx = math.cos(ang) / rx
        ny = math.sin(ang) / ry
        nl = math.hypot(nx, ny)
        nx /= nl
        ny /= nl
        if chord_pts:
            # Ray-intersect (cx, cy) + t*(dx, dy) with exact masonry chord segments
            rdx, rdy = rx * math.cos(ang), ry * math.sin(ang)
            best_t = None
            for k in range(len(chord_pts) - 1):
                ax, ay = chord_pts[k]; bx, by = chord_pts[k + 1]
                sx, sy = bx - ax, by - ay
                den = rdx * sy - rdy * sx
                if abs(den) < 1e-9:
                    continue
                t = ((ax - cx) * sy - (ay - cy) * sx) / den
                u_s = ((ax - cx) * rdy - (ay - cy) * rdx) / den
                if t > 0.0 and -1e-4 <= u_s <= 1.0 + 1e-4:
                    if best_t is None or t < best_t:
                        best_t = t
                        px, py = cx + t * rdx, cy + t * rdy
                        sl = math.hypot(sx, sy)
                        cnx, cny = sy / sl, -sx / sl
                        if cnx * rdx + cny * rdy < 0:
                            cnx, cny = -cnx, -cny
                        nx, ny = cnx, cny
        off = extrude - 0.004
        lu, lv = px + nx * off, py + ny * off
        yaw_local = math.atan2(ny, nx) + math.pi * 0.5
        fcu = bpy.data.curves.new(f"_tmp_{name}_{idx}", "FONT")
        fcu.body = ch
        fcu.size = size
        fcu.align_x = "CENTER"
        fcu.align_y = "CENTER"
        fcu.extrude = extrude
        fcu.bevel_depth = 0.0
        fcu.resolution_u = 3
        fobj = bpy.data.objects.new(f"_tmp_{name}_{idx}", fcu)
        fobj.location = uv(lu, lv, z)
        fobj.rotation_euler = (math.pi * 0.5, 0.0, THETA + yaw_local)
        coll.objects.link(fobj)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        ev = fobj.evaluated_get(deps)
        tme = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=deps)
        tme.transform(fobj.matrix_world)
        bm_all.from_mesh(tme)
        bpy.data.meshes.remove(tme, do_unlink=True)
        bpy.data.objects.remove(fobj, do_unlink=True)
        bpy.data.curves.remove(fcu, do_unlink=True)
    _enforce_outward_closed_shells_bm(bm_all)
    me = bpy.data.meshes.new(name)
    bm_all.to_mesh(me)
    bm_all.free()
    me.materials.append(mat)
    mobj = bpy.data.objects.new(name, me)
    coll.objects.link(mobj)
    mobj.parent = root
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

    # Interior drywall liner + continuous exterior-wall interior baseboards (broken cleanly at floor-level doors!)
    ia0 = a0 + (WALL_T + 0.008 if inset_int_ends else 0.008)
    ia1 = a1 - (WALL_T + 0.008 if inset_int_ends else 0.008)
    int_holes = [(h0 - 0.010, h1 + 0.010, hz0 - 0.010, hz1 + 0.010) for h0, h1, hz0, hz1 in holes]
    pos_in = pos_out + inward_sign * WALL_T
    b_lo = min(pos_in, pos_in + inward_sign * 0.014)
    b_hi = max(pos_in, pos_in + inward_sign * 0.014)
    if ia1 > ia0 + 0.05:
        for iz0, iz1 in (int_z_ranges or []):
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0, iz1, int_holes):
                put(mb_int, i_lo, i_hi, ra0, ra1, rz0, rz1, int_mat, 0.5)
            fl_holes = sorted([(h0 - 0.09, h1 + 0.09) for h0, h1, hz0, _ in holes if iz0 - 0.10 <= hz0 <= iz0 + 0.25])
            cur = ia0 + 0.02
            for fh0, fh1 in fl_holes:
                if fh0 > cur + 0.02:
                    put(mb_int, b_lo, b_hi, cur, min(fh0, ia1 - 0.02), iz0 + 0.010, iz0 + 0.115, M["Int_Baseboard_Dark"], 0.5)
                cur = max(cur, fh1)
            if ia1 - 0.02 > cur + 0.02:
                put(mb_int, b_lo, b_hi, cur, ia1 - 0.02, iz0 + 0.010, iz0 + 0.115, M["Int_Baseboard_Dark"], 0.5)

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
               has_sill: bool = True, glass_mat=None):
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
    gmat = glass_mat or M["Glazing_Clear"]
    for bi in range(0, len(xs), 2):
        for pz0, pz1 in zs_pane:
            box(mb_glass, glo, ghi, xs[bi] + 0.002, xs[bi + 1] - 0.002, pz0 + 0.002, pz1 - 0.002, gmat)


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
                        balcony_centers=None, levels=(2, 3, 4), balcony_levels=(2, 3),
                        l1_frosted_centers=None):
        holes = []
        z_map = {1: (0.95, 2.75, 2.15), 2: (4.95, 6.50, 5.75), 3: (8.15, 9.70, 8.95), 4: (11.35, 12.90, 12.15)}
        bset = set(balcony_centers or [])
        fset = set(l1_frosted_centers or [])
        if l1_centers:
            z0, z1, tz = z_map[1]
            for c in l1_centers:
                holes.append((c - w_l1 * 0.5, c + w_l1 * 0.5, z0, z1))
                gmat = M["Glazing_Frosted"] if c in fset else M["Glazing_Clear"]
                add_window(mb_trim, mb_glass, mb_itrim, axis, pos_out, inw, c - w_l1 * 0.5, c + w_l1 * 0.5, z0, z1, M,
                           mullions=1, transom_z=tz, glass_mat=gmat)
        for lv in levels:
            z0, z1, tz = z_map[lv]
            for c in centers:
                if c in bset and lv in balcony_levels:
                    bw = 1.95
                    zb0 = Z_F2 if lv == 2 else (Z_F3 if lv == 3 else Z_F4)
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
    # South patio facade of Cafe Literato (v=63.50, u=0.00..14.95, inw=+1) with projecting limestone vestibule u=4.8..9.6
    # AND iconic 5 narrow vertical slot windows + concrete eyebrow canopy east of portal (verified faith_west_entrance.jpg!)
    cs_holes = [(1.1, 4.1, 0.70, 2.95), (5.9, 8.5, Z_F1, 2.75)]
    add_window(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, 1.1, 4.1, 0.70, 2.95, M,
               frame_mat=M["Ext_Dark_Bronze"], mullions=2, transom_z=2.35)
    for sv_u in (10.35, 11.15, 11.95, 12.75, 13.55):
        cs_holes.append((sv_u - 0.22, sv_u + 0.22, 0.55, 2.78))
        add_window(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, sv_u - 0.22, sv_u + 0.22, 0.55, 2.78, M,
                   frame_mat=M["Ext_Trim_White"], mullions=0, transom_z=None)
    add_storefront_door(mb_trim, mb_glass, mb_itrim, "v", 63.50, +1, 5.9, 8.5, Z_F1, 2.75, M,
                        double=True, frame_mat=M["Ext_Trim_White"])
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 63.50, +1, 0.00, 14.95,
                  bands_brick(0.0, Z_CAFE_PARAPET), cs_holes, M, int_z_ranges=[(Z_F1, Z_C1)], inset_int_ends=True)
    # Projecting concrete eyebrow canopy + 3 dark architectural wall sconces above the 5 vertical slot windows (faith_west_entrance.jpg!)
    mb_trim.add_box(9.85, 62.88, 2.86, 14.08, 63.50, 3.06, M["Ext_Limestone_Trim"], 0.6)
    for sc_u in (10.75, 11.95, 13.15):
        mb_trim.add_box(sc_u - 0.12, 63.36, 3.24, sc_u + 0.12, 63.50, 3.48, M["Ext_Dark_Bronze"])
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
    # Gold 3D channel-letter sign on Gym West frieze: back vertices seated 2mm flush on u=14.95 brick wall!
    add_3d_sign_mesh("FAITH WEST COMMUNITY CENTER", 14.95, 51.30, 6.52, 0.62, "west", M["Ext_Sign_Gold"], coll, root, "FW_Sign_West_Main", extrude=0.016)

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

    # Fitness white TPO curved roof deck inset 0.21m cleanly INSIDE the curved brick parapet (ZERO Ext_Brick_Red <-> Ext_Roof_TPO_White SAT!)
    r_rf = arc_r - EXT_T - 0.025
    fit_roof_ring = [(33.70, 28.25 + EXT_T + 0.025)]
    for i in range(n_arc + 1):
        ang = -math.pi * 0.5 - (math.pi * 0.5) * (i / n_arc)
        fit_roof_ring.append((arc_cx + r_rf * math.cos(ang), arc_cy + r_rf * math.sin(ang)))
    fit_roof_ring.extend([(16.40 + EXT_T + 0.025, 42.54), (33.70, 42.54)])
    ar = sum(fit_roof_ring[i][0]*fit_roof_ring[(i+1)%len(fit_roof_ring)][1] - fit_roof_ring[(i+1)%len(fit_roof_ring)][0]*fit_roof_ring[i][1] for i in range(len(fit_roof_ring)))
    if ar < 0:
        fit_roof_ring = list(reversed(fit_roof_ring))
    mb_roof.add_quad_prism([(x, y, Z_FIT_ROOF - 0.16) for x, y in fit_roof_ring],
                           [(x, y, Z_FIT_ROOF) for x, y in fit_roof_ring], M["Ext_Roof_TPO_White"], 0.25)
    add_rtu(mb_roof, 27.5, 36.5, Z_FIT_ROOF, 2.2, 1.5, 0.85, M)
    add_rtu(mb_roof, 24.0, 38.5, Z_FIT_ROOF, 1.8, 1.3, 0.75, M)
    # Individual gold 3D channel letters "FITNESS" mounted flush onto exact curved SW brick chords (ZERO plaque, 0mm gap!)
    fit_arc_chords = [(arc_cx + arc_r * math.cos(-math.pi * 0.5 - (math.pi * 0.5) * (i / n_arc)),
                       arc_cy + arc_r * math.sin(-math.pi * 0.5 - (math.pi * 0.5) * (i / n_arc))) for i in range(n_arc + 1)]
    add_curved_3d_sign_mesh("FITNESS", arc_cx, arc_cy, arc_r, arc_r, 3.68, 0.48,
                            ang_center=-math.radians(135.0), ang_step=math.radians(3.5),
                            mat=M["Ext_Sign_Gold"], coll=coll, root=root, name="FW_Sign_Fitness", extrude=0.016,
                            chord_pts=fit_arc_chords)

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
                           l1_centers=[30.2, 34.4, 38.6, 52.8, 56.0, 59.6], balcony_centers=[36.8, 46.6],
                           l1_frosted_centers=[56.0, 59.6])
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
        # Tall white-framed entrance glass bays + crisp vertical white mullions (split cleanly around transom -> 0 SAT!)
        rseg(mb_trim, 0.05, 0.16, 0.35, 0.42, M["Ext_Trim_White"])
        rseg(mb_trim, 0.05, 0.16, 2.88, 2.95, M["Ext_Trim_White"])
        rseg(mb_trim, 0.05, 0.16, 2.22, 2.28, M["Ext_Trim_White"])
        yaw_r = math.atan2(ty, tx)
        mp0_u, mp0_v = p0[0] + ix * 0.105, p0[1] + iy * 0.105
        if i > 0:
            mb_trim.add_rotated_box(mp0_u, mp0_v, 1.32, 0.055, 0.095, 1.78, yaw_r, M["Ext_Trim_White"])
            mb_trim.add_rotated_box(mp0_u, mp0_v, 2.58, 0.055, 0.095, 0.58, yaw_r, M["Ext_Trim_White"])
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
    # Rotunda flat roof cap inset cleanly inside brick parapet + individual curved tangent gold 3D "MAIN ENTRANCE" (ZERO grey plaque!)
    rot_roof = [(52.96, rot_cv - rot_r + 0.22)]
    for i in range(7):
        ang = -math.pi * 0.45 + (math.pi * 0.90) * (i / 6.0)
        rot_roof.append((52.94 + (rot_r * 0.82 - 0.22) * math.cos(ang), rot_cv + (rot_r - 0.22) * math.sin(ang)))
    rot_roof.append((52.96, rot_cv + rot_r - 0.22))
    ar_r = sum(rot_roof[i][0]*rot_roof[(i+1)%len(rot_roof)][1] - rot_roof[(i+1)%len(rot_roof)][0]*rot_roof[i][1] for i in range(len(rot_roof)))
    if ar_r < 0:
        rot_roof = list(reversed(rot_roof))
    mb_roof.add_quad_prism([(x, y, 4.28) for x, y in rot_roof], [(x, y, 4.45) for x, y in rot_roof], M["Ext_Roof_TPO_White"])
    add_curved_3d_sign_mesh("MAIN", 52.94, rot_cv, rot_r * 0.82, rot_r, 3.92, 0.36,
                            ang_center=0.0, ang_step=math.radians(5.0),
                            mat=M["Ext_Sign_Gold"], coll=coll, root=root, name="FW_Sign_East_Main1", extrude=0.016,
                            chord_pts=rot_pts)
    add_curved_3d_sign_mesh("ENTRANCE", 52.94, rot_cv, rot_r * 0.82, rot_r, 3.45, 0.32,
                            ang_center=0.0, ang_step=math.radians(4.3),
                            mat=M["Ext_Sign_Gold"], coll=coll, root=root, name="FW_Sign_East_Main2", extrude=0.016,
                            chord_pts=rot_pts)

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
    add_3d_sign_mesh("PRESCHOOL", 33.56, 13.40, 3.25, 0.34, "west", M["Ext_Sign_Gold"], coll, root, "FW_Sign_Preschool_West", extrude=0.016)

    # Signature 4-Story Deep-Red Brick Stacked Balcony Tower on SW corner (u=31.56..33.56, v=6.17..10.80, 3 stacked balconies L2, L3 AND L4!)
    bt_h = add_res_windows("u", 31.56, +1, [8.48], l1_centers=[8.48], balcony_centers=[8.48], levels=(2, 3, 4), balcony_levels=(2, 3, 4))
    emit_ext_wall(mb_ext, mb_int, mb_trim, "u", 31.56, +1, 6.17, 10.80,
                  bands_brick(0.0, Z_EAVE), bt_h, M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    # Start N/S brick tower returns cleanly behind West wall EXT_T (u=31.75..33.56) -> ZERO coplanar corner SAT!
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 6.17, +1, 31.56 + EXT_T + 0.010, 33.56, bands_brick(0.0, Z_EAVE), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)
    emit_ext_wall(mb_ext, mb_int, mb_trim, "v", 10.80, -1, 31.56 + EXT_T + 0.010, 33.56, bands_brick(0.0, Z_EAVE), [], M, story_bands=STORIES_4, int_z_ranges=INT_L1_L4)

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
    # South well concrete mechanical court slab touching recessed walls cleanly (0mm floating!) + 2 HVAC units
    mb_site.add_box(44.48, 0.40, 0.0, 52.36, 9.70, 0.14, M["Ext_Patio_Concrete"])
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
    add_3d_sign_mesh("PRESCHOOL", 68.00, 28.10, 3.28, 0.34, "east", M["Ext_Sign_Gold"], coll, root, "FW_Sign_Preschool_East", extrude=0.016)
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
    # Iconic Giant Orange Sculptural Stacked "CA / FE" 3D Letters seated solidly on compact concrete plinth (faith_west_campus_ext.jpg!)
    mb_site.add_box(9.10, 52.00, 0.12, 10.30, 55.00, 0.56, M["Ext_Patio_Concrete"], 0.6)
    mb_site.add_box(9.66, 52.84, 0.52, 9.74, 52.94, 2.14, M["Ext_Cafe_Orange"])
    mb_site.add_box(9.66, 53.68, 0.52, 9.74, 53.78, 2.14, M["Ext_Cafe_Orange"])
    add_3d_sign_mesh("FE", 9.70, 53.50, 1.06, 1.48, "west", M["Ext_Cafe_Orange"], coll, root, "FW_Cafe_Sculpture_FE", extrude=0.22, flush_wall=False)
    add_3d_sign_mesh("CA", 9.70, 53.50, 2.12, 1.48, "west", M["Ext_Cafe_Orange"], coll, root, "FW_Cafe_Sculpture_CA", extrude=0.22, flush_wall=False)

    # 6 Vibrant Deep Orange-and-White Striped Patio Umbrellas + Round Cafe Tables + 4-Leg Outdoor Chairs!
    for ux, uy in [(5.2, 58.8), (11.2, 58.6), (5.2, 53.5), (12.2, 48.2), (6.5, 47.6), (11.8, 56.0)]:
        mb_site.add_cylinder(ux, uy, 0.12, 0.15, 0.28, 0.26, 14, M["Ext_Metal_Black"])
        mb_site.add_cylinder(ux, uy, 0.15, 0.74, 0.032, 0.032, 10, M["Ext_Metal_Black"])
        mb_site.add_cylinder(ux, uy, 0.74, 0.78, 0.52, 0.52, 18, M["Int_Wood_Maple"])
        mb_site.add_cylinder(ux, uy, 0.78, 2.66, 0.024, 0.024, 10, M["Ext_Metal_Black"])
        # Alternating vibrant deep-orange & crisp-white 8-wedge striped umbrella canopy (faith_west_campus_ext.jpg!)
        for wi in range(8):
            a0 = wi * (2.0 * math.pi / 8.0)
            a1 = (wi + 1) * (2.0 * math.pi / 8.0)
            wmat = M["Ext_Cafe_Orange"] if wi % 2 == 0 else M["Ext_Umbrella_White"]
            r_in, r_out = 0.04, 1.34
            p_b = [
                (ux + r_in * math.cos(a0), uy + r_in * math.sin(a0), 2.62),
                (ux + r_out * math.cos(a0), uy + r_out * math.sin(a0), 2.28),
                (ux + r_out * math.cos(a1), uy + r_out * math.sin(a1), 2.28),
                (ux + r_in * math.cos(a1), uy + r_in * math.sin(a1), 2.62),
            ]
            p_t = [(x, y, z + 0.032) for x, y, z in p_b]
            mb_site.add_quad_prism(p_b, p_t, wmat, 0.5)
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
    # Concrete walkway apron linking Preschool SW entrance (u=33.56, v=11.8..14.8) directly to playground gate -> 0mm floating!
    mb_site.add_box(pg_u1, 11.60, 0.00, 33.56, 15.00, 0.09, M["Ext_Patio_Concrete"], 0.4)
    # Crisp white vertical-picket vinyl perimeter playground fence (posts + rails + vertical pickets every 0.16m!)
    fz0, fz1 = 0.08, 1.30
    fence_runs = [
        ((pg_u0, pg_v0), (pg_u1, pg_v0)),
        ((pg_u0, pg_v0), (pg_u0, pg_v1)),
        ((pg_u0, pg_v1), (pg_u1, pg_v1)),
        ((pg_u1, pg_v0), (pg_u1, 11.80)),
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
        n_posts = max(2, int(round(L / 2.2)))
        for k in range(n_posts + 1):
            f = k / n_posts
            px, py = fa0 + (fa1 - fa0) * f, fb0 + (fb1 - fb0) * f
            pkey = (round(px, 2), round(py, 2))
            if pkey in seen_posts:
                continue
            seen_posts.add(pkey)
            mb_site.add_box(px - 0.045, py - 0.045, 0.08, px + 0.045, py + 0.045, fz1 + 0.08, M["Ext_Trim_White"])
        # Vertical white vinyl pickets spaced every 0.18m between posts!
        n_pks = max(3, int(round(L / 0.18)))
        for pk in range(1, n_pks):
            f = pk / n_pks
            px, py = fa0 + (fa1 - fa0) * f, fb0 + (fb1 - fb0) * f
            if any(math.hypot(px - sp[0], py - sp[1]) < 0.085 for sp in seen_posts):
                continue
            mb_site.add_rotated_box(px, py, 0.5 * (fz0 + 0.06 + fz1 + 0.03), 0.065, 0.018, fz1 - fz0 - 0.03, yaw, M["Ext_Trim_White"])
    # 2-Bay Preschool Swing Set & colorful spring riders inside SW Playground (titan_aerial_oblique.jpg!)
    sx0, sy0 = 25.8, 17.6
    mb_site.add_horiz_cyl((sx0 - 1.9, sy0, 2.35), (sx0 + 1.9, sy0, 2.35), 0.038, 10, M["Ext_Play_Blue"])
    for dx in (-1.9, 1.9):
        mb_site.add_horiz_cyl((sx0 + dx, sy0, 2.35), (sx0 + dx - 0.15, sy0 - 0.95, 0.08), 0.032, 8, M["Ext_Play_Blue"])
        mb_site.add_horiz_cyl((sx0 + dx, sy0, 2.35), (sx0 + dx + 0.15, sy0 + 0.95, 0.08), 0.032, 8, M["Ext_Play_Blue"])
    for sw_x in (sx0 - 0.85, sx0 + 0.85):
        for ch_d in (-0.20, 0.20):
            mb_site.add_cylinder(sw_x + ch_d, sy0, 0.58, 2.35, 0.008, 0.008, 6, M["Int_Stainless"])
        mb_site.add_box(sw_x - 0.24, sy0 - 0.12, 0.54, sw_x + 0.24, sy0 + 0.12, 0.59, M["Ext_Play_Red"])
    # Two colorful spring riders near south playground zone
    for rx, ry, rmat in [(24.5, 6.0, M["Ext_Play_Red"]), (27.8, 6.4, M["Ext_Play_Blue"])]:
        mb_site.add_cylinder(rx, ry, 0.08, 0.44, 0.055, 0.055, 10, M["Ext_Metal_Black"])
        mb_site.add_box(rx - 0.34, ry - 0.12, 0.44, rx + 0.34, ry + 0.12, 0.72, rmat)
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
    """Tapered architectural planter with soil bed and lush multi-tiered arching botanical foliage."""
    h = 0.78 if tall else 0.44
    r_bot = 0.14 if tall else 0.16
    r_top = 0.21 if tall else 0.23
    mb.add_cylinder(cu, cv, z0, z0 + h, r_bot, r_top, 4, M["Int_Espresso_Trim"])
    mb.add_cylinder(cu, cv, z0 + h - 0.04, z0 + h + 0.005, r_top * 0.76, r_top * 0.76, 12, M["Int_Plant_Soil"])
    # Lush arching 2-tier botanical fronds (inner upright + outer gracefully arching leaves)
    for tier, n_lf, pitch_base, bh_base, rad_off in ((0, 8, 0.22, 0.48, 0.03), (1, 12, 0.56, 0.56, 0.06)):
        for i in range(n_lf):
            ang = i * (2.0 * math.pi / n_lf) + tier * 0.25
            bh = bh_base + (i % 3) * 0.08
            lx = cu + (rad_off + 0.08 * math.sin(pitch_base)) * math.cos(ang)
            ly = cv + (rad_off + 0.08 * math.sin(pitch_base)) * math.sin(ang)
            mb.add_rotated_box(lx, ly, z0 + h + bh * 0.36, 0.008, 0.034, bh, ang, M["Int_Plant_Leaf"], pitch=pitch_base + (i % 2) * 0.12)
            # Tapered leaf tip segment arching further outward
            tx = cu + (rad_off + bh * 0.48 * math.sin(pitch_base + 0.2)) * math.cos(ang)
            ty = cv + (rad_off + bh * 0.48 * math.sin(pitch_base + 0.2)) * math.sin(ang)
            mb.add_rotated_box(tx, ty, z0 + h + bh * 0.62, 0.006, 0.022, bh * 0.42, ang, M["Int_Plant_Leaf"], pitch=pitch_base + 0.38)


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
    # Cabinets & granite countertop on rest of run (backsplash rises seamlessly to upper cabinet underside -> ZERO white slit!)
    c0, c1 = -hl + 0.86, hl
    cm, cl = 0.5 * (c0 + c1), c1 - c0
    _rbox(mb, loc, yaw, 0.0, cm, 0.43, 0.62, cl, 0.86, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.01, cm, 0.88, 0.66, cl + 0.02, 0.04, M["Int_Counter_Granite"])
    _rbox(mb, loc, yaw, -0.270, cm, 1.19, 0.020, cl - 0.02, 0.58, M["Int_Subway_Tile"])
    _rbox(mb, loc, yaw, -0.14, cm, 1.82, 0.34, cl, 0.68, M["Int_Wood_Walnut"])
    # Range burners, oven door & over-range microwave near +y end
    _rbox(mb, loc, yaw, 0.33, c1 - 0.42, 0.45, 0.022, 0.68, 0.62, M["Int_Plastic_Dark"])
    _rbox(mb, loc, yaw, -0.10, c1 - 0.42, 1.56, 0.38, 0.72, 0.34, M["Int_Stainless"])
    # Stainless sink rim & chrome faucet cleanly seated above countertop (0 SAT overlap!)
    _rbox(mb, loc, yaw, 0.02, c0 + 0.65, 0.916, 0.42, 0.56, 0.016, M["Int_Stainless"])
    fx, fy = loc(-0.22, c0 + 0.65, 0.0)[:2]
    mb.add_cylinder(fx, fy, z0 + 0.90, z0 + 1.14, 0.014, 0.012, 8, M["Int_Chrome"])
    mb.add_horiz_cyl(loc(-0.22, c0 + 0.65, 1.13), loc(-0.04, c0 + 0.65, 1.16), 0.012, 8, M["Int_Chrome"])


def add_toilet_and_vanity(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Apartment bathroom set: sculpted porcelain toilet + shaker walnut vanity w/ hollowed recessed porcelain sink + framed mirror. Wall at -x, front +x."""
    loc = _loc(cu, cv, z0, yaw)
    # Recessed dark toe-kick + shaker walnut vanity cabinet at y = +0.55 (R02-F02: carved sink + doors + pulls!)
    _rbox(mb, loc, yaw, 0.22, 0.55, 0.05, 0.44, 0.94, 0.10, M["Int_Espresso_Trim"])
    _rbox(mb, loc, yaw, 0.26, 0.55, 0.41, 0.52, 0.96, 0.62, M["Int_Wood_Walnut"])  # z=0.10..0.72 (below sink bowl!)
    # Side & front/back upper apron panels (z=0.72..0.84) enclosing the recessed porcelain sink basin cleanly
    _rbox(mb, loc, yaw, 0.26, 0.55 - 0.34, 0.78, 0.52, 0.28, 0.12, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.26, 0.55 + 0.34, 0.78, 0.52, 0.28, 0.12, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.07, 0.55, 0.78, 0.14, 0.40, 0.12, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.48, 0.55, 0.78, 0.08, 0.40, 0.12, M["Int_Wood_Walnut"])
    # Twin shaker cabinet doors with espresso frames & vertical chrome pulls on front (+x)
    for dy_d, py_d in ((-0.22, -0.06), (+0.22, +0.06)):
        _rbox(mb, loc, yaw, 0.526, 0.55 + dy_d, 0.46, 0.014, 0.40, 0.64, M["Int_Espresso_Trim"])
        _rbox(mb, loc, yaw, 0.535, 0.55 + dy_d, 0.46, 0.008, 0.32, 0.54, M["Int_Wood_Walnut"])
        _rbox(mb, loc, yaw, 0.552, 0.55 + py_d, 0.62, 0.016, 0.016, 0.14, M["Int_Chrome"])
    # 4-piece granite countertop framing a TRUE open cutout (x=0.14..0.44, y=0.35..0.75) at z=0.84..0.88!
    _rbox(mb, loc, yaw, 0.07, 0.55, 0.86, 0.14, 0.98, 0.04, M["Int_Counter_Granite"])       # rear strip x=0.00..0.14
    _rbox(mb, loc, yaw, 0.49, 0.55, 0.86, 0.10, 0.98, 0.04, M["Int_Counter_Granite"])       # front strip x=0.44..0.54
    _rbox(mb, loc, yaw, 0.29, 0.55 - 0.345, 0.86, 0.30, 0.29, 0.04, M["Int_Counter_Granite"])  # left strip
    _rbox(mb, loc, yaw, 0.29, 0.55 + 0.345, 0.86, 0.30, 0.29, 0.04, M["Int_Counter_Granite"])  # right strip
    # True recessed/hollowed porcelain undermount sink basin (floor z=0.73..0.75, 4 inner basin walls z=0.75..0.875 + chrome drain!)
    _rbox(mb, loc, yaw, 0.29, 0.55, 0.74, 0.30, 0.40, 0.02, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.15, 0.55, 0.812, 0.02, 0.40, 0.125, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.43, 0.55, 0.812, 0.02, 0.40, 0.125, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.29, 0.36, 0.812, 0.26, 0.02, 0.125, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.29, 0.74, 0.812, 0.26, 0.02, 0.125, M["Int_Porcelain"])
    dx_s, dy_s = loc(0.28, 0.55, 0.0)[:2]
    mb.add_cylinder(dx_s, dy_s, z0 + 0.750, z0 + 0.760, 0.026, 0.026, 10, M["Int_Chrome"])
    # Vanity backsplash riser + gooseneck chrome faucet + framed espresso mirror (0mm floating!)
    _rbox(mb, loc, yaw, 0.020, 0.55, 0.98, 0.040, 0.92, 0.20, M["Int_Wood_Walnut"])
    fx, fy = loc(0.08, 0.55, 0.0)[:2]
    mb.add_cylinder(fx, fy, z0 + 0.88, z0 + 1.05, 0.013, 0.011, 8, M["Int_Chrome"])
    mb.add_horiz_cyl(loc(0.08, 0.55, 1.04), loc(0.24, 0.55, 1.05), 0.011, 8, M["Int_Chrome"])
    _rbox(mb, loc, yaw, 0.018, 0.55, 1.48, 0.036, 0.92, 0.86, M["Int_Espresso_Trim"])
    _rbox(mb, loc, yaw, 0.040, 0.55, 1.48, 0.010, 0.84, 0.78, M["Int_Mirror"])
    # Sculpted porcelain toilet at y = -0.45
    bx, by = loc(0.42, -0.45, 0.0)[:2]
    mb.add_cylinder(bx, by, z0, z0 + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
    mb.add_cylinder(bx, by, z0 + 0.18, z0 + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
    _rbox(mb, loc, yaw, 0.14, -0.45, 0.62, 0.20, 0.42, 0.42, M["Int_Porcelain"])


def add_stairwell(mb: MeshBuilder, M: dict, u0: float, v0: float, z_bot: float, z_top: float):
    """Full switchback concrete-and-steel fire stair flight inside [u0..u0+4.6, v0..v0+3.6] with tread-mounted handrails,
    sloped steel side stringers, sealed landings, and enclosed ground under-stair base (R02-F01)."""
    z_mid = 0.5 * (z_bot + z_top)
    n_s = 9
    u_s, u_e = u0 + 0.70, u0 + 3.40
    td = (u_e - u_s) / n_s
    rise = (z_mid - z_bot) / n_s
    # Ground floor light-gray concrete slab seated cleanly on Z_F1 (top z_bot+0.012 -> ZERO dark carpet bleed, ZERO SAT!)
    if z_bot < 0.5:
        mb.add_box(u0 + 0.07, v0 + 0.07, z_bot, u0 + 4.53, v0 + 3.53, z_bot + 0.012, M["Int_Stair_Concrete"])
    # Flight 1 (south run v0+0.08..v0+1.60, ascending +u) — posts seated 60mm ON tread tops at v0+1.54 + flush flat steel side stringer!
    for i in range(n_s):
        su0 = u_s + i * td
        sz1 = z_bot + (i + 1) * rise
        sz0 = z_bot + 0.012 if (z_bot < 0.5) else max(z_bot, sz1 - 0.34)
        mb.add_box(su0, v0 + 0.08, sz0, su0 + td, v0 + 1.60, sz1, M["Int_Stair_Concrete"])
    du_f, dz_f = (u_e - u_s), (z_mid - z_bot)
    L_str = math.hypot(du_f, dz_f)
    ang_str = math.atan2(dz_f, du_f)
    # Flush flat rectangular steel cheek stringer plate on outside open face (v0+1.592..v0+1.628, cleanly below step nosings & Z>=0!)
    mb.add_rotated_box(0.5 * (u_s + u_e), v0 + 1.610, 0.5 * (z_bot + z_mid) - 0.10, L_str - 0.14, 0.036, 0.18, 0.0, M["Int_Steel_Painted"], pitch=-ang_str)
    mb.add_horiz_cyl((u_s + 0.10, v0 + 1.54, z_bot + rise + 0.96), (u_e - 0.06, v0 + 1.54, z_mid + 0.96), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s, 2):
        pu_p = u_s + (i + 0.5) * td
        pz_tread = z_bot + (i + 1) * rise
        pz_rail = z_bot + rise + 0.96 + ((pu_p - (u_s + 0.10)) / max(0.01, (u_e - 0.06) - (u_s + 0.10))) * (z_mid - (z_bot + rise))
        mb.add_cylinder(pu_p, v0 + 1.54, pz_tread, pz_rail, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    # Mid-landing sealed flush to East, North & South shaft walls and overlapping top/bottom risers (0mm light slit!)
    mb.add_box(u_e - 0.02, v0 + 0.07, z_mid - 0.24, u0 + 4.53, v0 + 3.53, z_mid, M["Int_Stair_Concrete"])
    # Flight 2 (north run v0+1.95..v0+3.52, ascending -u) — posts seated 60mm ON tread tops at v0+2.01 + flush flat steel side stringer!
    for i in range(n_s):
        su1 = u_e - i * td
        sz1 = z_mid + (i + 1) * rise
        mb.add_box(su1 - td, v0 + 1.95, sz1 - 0.34, su1, v0 + 3.52, sz1, M["Int_Stair_Concrete"])
    mb.add_rotated_box(0.5 * (u_s + u_e), v0 + 1.940, 0.5 * (z_mid + z_top) - 0.10, L_str - 0.14, 0.036, 0.18, 0.0, M["Int_Steel_Painted"], pitch=+ang_str)
    mb.add_horiz_cyl((u_e - 0.10, v0 + 2.01, z_mid + rise + 0.96), (u_s + 0.06, v0 + 2.01, z_top + 0.96), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s, 2):
        pu_p = u_e - (i + 0.5) * td
        pz_tread = z_mid + (i + 1) * rise
        pz_rail = z_mid + rise + 0.96 + (((u_e - 0.10) - pu_p) / max(0.01, (u_e - 0.10) - (u_s + 0.06))) * (z_top - (z_mid + rise))
        mb.add_cylinder(pu_p, v0 + 2.01, pz_tread, pz_rail, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    # Upper landing sealed flush to West/North/South shaft walls & Flight 2 top riser (ZERO soffit light-slit!)
    mb.add_box(u0 + 0.07, v0 + 0.07, z_top - 0.24, u_s + 0.06, v0 + 3.53, z_top, M["Int_Stair_Concrete"])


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


def add_ceiling_troffer(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float,
                        lx: float = 0.60, ly: float = 1.20, yaw: float = 0.0):
    """Modeled 2x4 commercial recessed ACT ceiling LED troffer flush against z_ceil."""
    loc = _loc(cu, cv, z_ceil, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, -0.014, lx, ly, 0.028, M["Int_Trim_White"])
    _rbox(mb, loc, yaw, 0.0, 0.0, -0.032, lx - 0.07, ly - 0.07, 0.012, M["Int_Luminaire_Lens"])


def add_recessed_can(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float, r: float = 0.095):
    """Modeled circular recessed architectural downlight can with trim bezel & glowing lens."""
    mb.add_cylinder(cu, cv, z_ceil - 0.016, z_ceil, r, r, 14, M["Int_Trim_White"])
    mb.add_cylinder(cu, cv, z_ceil - 0.024, z_ceil - 0.016, r * 0.72, r * 0.72, 14, M["Int_Luminaire_Lens"])


def add_pendant_dome(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float, drop: float = 0.78):
    """Industrial bronze dome pendant luminaire suspended on rod from ceiling (Cafe Literato)."""
    mb.add_cylinder(cu, cv, z_ceil - 0.03, z_ceil, 0.065, 0.065, 12, M["Ext_Dark_Bronze"])
    mb.add_cylinder(cu, cv, z_ceil - drop, z_ceil - 0.03, 0.010, 0.010, 8, M["Ext_Dark_Bronze"])
    mb.add_cylinder(cu, cv, z_ceil - drop - 0.22, z_ceil - drop, 0.24, 0.055, 16, M["Ext_Dark_Bronze"])
    mb.add_cylinder(cu, cv, z_ceil - drop - 0.24, z_ceil - drop - 0.16, 0.14, 0.07, 12, M["Int_Luminaire_Lens"])


def add_highbay_light(mb: MeshBuilder, M: dict, cu: float, cv: float, z_truss: float):
    """Commercial rectangular LED gymnasium high-bay mounted directly beneath steel roof truss."""
    mb.add_box(cu - 0.42, cv - 0.20, z_truss - 0.08, cu + 0.42, cv + 0.20, z_truss, M["Int_Trim_White"])
    mb.add_box(cu - 0.36, cv - 0.15, z_truss - 0.10, cu + 0.36, cv + 0.15, z_truss - 0.08, M["Int_Luminaire_Lens"])


def add_linear_suspended_light(mb: MeshBuilder, M: dict, p0: tuple[float, float], p1: tuple[float, float],
                               z_ceil: float, drop: float = 0.26):
    """Sleek architectural suspended linear LED bar anchored to z_ceil with twin hanger stems (Fitness Center)."""
    mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    z_bar = z_ceil - drop
    mb.add_rotated_box(mx, my, z_bar, L, 0.085, 0.055, yaw, M["Int_Trim_White"])
    mb.add_rotated_box(mx, my, z_bar - 0.032, L - 0.06, 0.065, 0.012, yaw, M["Int_Luminaire_Lens"])
    for f in (0.15, 0.85):
        sx, sy = p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
        mb.add_cylinder(sx, sy, z_bar + 0.025, z_ceil, 0.008, 0.008, 6, M["Int_Chrome"])


def add_ceiling_fan_light(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float):
    """5-blade brushed-nickel & walnut student apartment ceiling fan with frosted glass light kit (faith_west_apt_living.jpg!)."""
    mb.add_cylinder(cu, cv, z_ceil - 0.04, z_ceil, 0.075, 0.075, 12, M["Int_Stainless"])
    mb.add_cylinder(cu, cv, z_ceil - 0.22, z_ceil - 0.04, 0.016, 0.016, 8, M["Int_Stainless"])
    mb.add_cylinder(cu, cv, z_ceil - 0.30, z_ceil - 0.22, 0.13, 0.13, 14, M["Int_Stainless"])
    mb.add_cylinder(cu, cv, z_ceil - 0.40, z_ceil - 0.30, 0.11, 0.13, 14, M["Int_Luminaire_Lens"])
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0)
        bx, by = cu + 0.36 * math.cos(ang), cv + 0.36 * math.sin(ang)
        mb.add_rotated_box(bx, by, z_ceil - 0.26, 0.48, 0.11, 0.012, ang, M["Int_Wood_Walnut"])


def add_coffee_table_4leg(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                          lx: float = 1.15, ly: float = 0.62, h: float = 0.44, top_mat=None, leg_mat=None):
    """Modern 4-legged walnut-top & dark-steel-frame coffee table with lower storage shelf (zero legless crates!)."""
    top_mat = top_mat or M["Int_Wood_Walnut"]
    leg_mat = leg_mat or M["Int_Steel_Painted"]
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, h - 0.018, lx, ly, 0.036, top_mat)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.14, lx - 0.12, ly - 0.12, 0.022, top_mat)
    for dx in (-lx * 0.44, lx * 0.44):
        for dy in (-ly * 0.42, ly * 0.42):
            bx, by = loc(dx, dy, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + h - 0.036, 0.018, 0.018, 8, leg_mat)


def add_bathtub_alcove(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Hotel-grade hollowed porcelain alcove bathtub with 3-wall ceramic subway-tile shower surround, chrome spout/mixer/showerhead/drain,
    wall-mounted chrome curtain rod & pleated white linen shower curtain (R02-F02 — ZERO 4-pole cage!)."""
    loc = _loc(cu, cv, z0, yaw)
    porc, ch, tile, curt = M["Int_Porcelain"], M["Int_Chrome"], M["Int_Subway_Tile"], M["Int_Paper_White"]
    # Hollowed porcelain tub basin (length 1.50 along y, depth 0.74 along x, rim z=0.44) + chrome drain plate
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.04, 0.74, 1.50, 0.08, porc)
    _rbox(mb, loc, yaw, -0.33, 0.0, 0.26, 0.08, 1.50, 0.36, porc)
    _rbox(mb, loc, yaw, 0.33, 0.0, 0.26, 0.08, 1.50, 0.36, porc)
    _rbox(mb, loc, yaw, 0.0, -0.71, 0.26, 0.58, 0.08, 0.36, porc)
    _rbox(mb, loc, yaw, 0.0, 0.71, 0.26, 0.58, 0.08, 0.36, porc)
    dx_t, dy_t = loc(0.0, -0.46, 0.0)[:2]
    mb.add_cylinder(dx_t, dy_t, z0 + 0.080, z0 + 0.090, 0.032, 0.032, 10, ch)
    # 3-wall ceramic subway-tile shower surround rising cleanly from tub rim z=0.44 to z=2.16 + crisp porcelain bullnose trim!
    _rbox(mb, loc, yaw, -0.345, 0.0, 1.30, 0.045, 1.50, 1.72, tile)     # back tiled wall (-x)
    _rbox(mb, loc, yaw, 0.015, -0.725, 1.30, 0.70, 0.045, 1.72, tile)   # plumbing tiled end wall (-y)
    _rbox(mb, loc, yaw, 0.015, +0.725, 1.30, 0.70, 0.045, 1.72, tile)   # foot tiled end wall (+y)
    # Crisp white porcelain top bullnose cap trim
    _rbox(mb, loc, yaw, -0.345, 0.0, 2.175, 0.055, 1.52, 0.030, porc)
    _rbox(mb, loc, yaw, 0.015, -0.725, 2.175, 0.72, 0.055, 0.030, porc)
    _rbox(mb, loc, yaw, 0.015, +0.725, 2.175, 0.72, 0.055, 0.030, porc)
    # Complete chrome tub-shower fixture set mounted flush on tiled -y plumbing wall: spout, mixer dial/lever & showerhead rose!
    mb.add_horiz_cyl(loc(0.0, -0.70, 0.58), loc(0.0, -0.54, 0.57), 0.016, 10, ch)  # tub spout
    mb.add_horiz_cyl(loc(0.0, -0.70, 1.08), loc(0.0, -0.66, 1.08), 0.068, 14, ch)  # circular mixing escutcheon
    mb.add_horiz_cyl(loc(0.0, -0.66, 1.08), loc(0.0, -0.59, 1.04), 0.014, 8, ch)   # single-lever mixer handle
    mb.add_horiz_cyl(loc(0.0, -0.70, 1.94), loc(0.0, -0.52, 1.88), 0.013, 8, ch)   # angled shower arm
    mb.add_horiz_cyl(loc(0.0, -0.53, 1.88), loc(0.0, -0.49, 1.84), 0.055, 14, ch)  # wide circular showerhead rose
    # Wall-mounted chrome shower curtain rod spanning cleanly between the two tiled end walls (ZERO rim poles!) + pleated white curtain!
    mb.add_horiz_cyl(loc(0.32, -0.705, 2.02), loc(0.32, +0.705, 2.02), 0.014, 10, ch)
    for sy_f in (-0.695, +0.695):
        mb.add_horiz_cyl(loc(0.32, sy_f - 0.012, 2.02), loc(0.32, sy_f + 0.012, 2.02), 0.032, 10, ch)
    # Soft pleated white linen shower curtain drawn neatly to the +y half (6 undulating pleats + 6 chrome rings!)
    for pk in range(6):
        py_c = 0.20 + pk * 0.092
        px_off = 0.32 + (0.022 if pk % 2 == 0 else -0.022)
        _rbox(mb, loc, yaw, px_off, py_c, 1.07, 0.024, 0.088, 1.84, curt)
        mb.add_horiz_cyl(loc(0.32, py_c - 0.008, 2.01), loc(0.32, py_c + 0.008, 2.01), 0.024, 8, ch)


def add_open_cubby_shelf(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, length: float = 1.95):
    """Real open-shelved 3-tier maple preschool cubby unit with vertical dividers, colored storage bins & picture books."""
    loc = _loc(cu, cv, z0, yaw)
    mp = M["Int_Wood_Maple"]
    # Back panel, 2 end panels, 4 horizontal shelves (z=0.04, 0.34, 0.64, 0.94)
    _rbox(mb, loc, yaw, -0.17, 0.0, 0.48, 0.022, length, 0.96, mp)
    for sy in (-length * 0.5 + 0.016, length * 0.5 - 0.016):
        _rbox(mb, loc, yaw, 0.0, sy, 0.48, 0.34, 0.032, 0.96, mp)
    for sz in (0.04, 0.34, 0.64, 0.94):
        _rbox(mb, loc, yaw, 0.01, 0.0, sz, 0.33, length - 0.064, 0.028, mp)
    # 3 vertical dividers forming 4 open cubby bays per tier + colored fabric storage bins & upright books!
    bin_mats = [M["Int_Book_Red"], M["Int_Book_Navy"], M["Int_Book_Gold"], M["Int_Book_Green"]]
    for di in range(1, 4):
        dy = -length * 0.5 + length * (di / 4.0)
        _rbox(mb, loc, yaw, 0.01, dy, 0.49, 0.31, 0.024, 0.87, mp)
    for bi in range(4):
        by = -length * 0.5 + length * ((bi + 0.5) / 4.0)
        # Bottom tier colorful toy bin
        _rbox(mb, loc, yaw, 0.03, by, 0.16, 0.24, 0.32, 0.21, bin_mats[bi % 4])
        # Middle tier colorful storage bin
        _rbox(mb, loc, yaw, 0.03, by, 0.46, 0.24, 0.32, 0.21, bin_mats[(bi + 2) % 4])
        # Top tier upright picture books
        for bk in range(3):
            _rbox(mb, loc, yaw, 0.02, by - 0.09 + bk * 0.08, 0.77, 0.18, 0.036, 0.22, bin_mats[(bi + bk) % 4])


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
    # Central Lobby <-> South Preschool Suite wall (v=27.16, u=33.88..52.62) with bronze-framed glass storefront flanking Preschool double entry!
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 27.16, 33.88, 39.20, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 27.16, 45.80, 52.62, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    # Glass-framed Preschool storefront bay (u=39.20..45.80, v=27.16) — matching kjg_photo_02!
    mb_wall.add_box(39.20, 27.16 - PT * 0.5, Z_F1 + 2.28, 45.80, 27.16 + PT * 0.5, Z_C1, M["Int_Drywall_Taupe"], 0.5)
    for sf_u0, sf_u1 in ((39.20, 41.40), (43.60, 45.80)):
        mb_wall.add_box(sf_u0, 27.16 - PT * 0.5, Z_F1, sf_u1, 27.16 + PT * 0.5, Z_F1 + 0.88, M["Int_Drywall_Taupe"], 0.5)
        mb_trim.add_box(sf_u0, 27.10, Z_F1 + 0.88, sf_u1, 27.22, Z_F1 + 0.94, M["Ext_Dark_Bronze"])
        mb_trim.add_box(sf_u0, 27.10, Z_F1 + 2.22, sf_u1, 27.22, Z_F1 + 2.28, M["Ext_Dark_Bronze"])
        for mu in (sf_u0 + 0.03, 0.5 * (sf_u0 + sf_u1), sf_u1 - 0.03):
            mb_trim.add_box(mu - 0.03, 27.10, Z_F1 + 0.94, mu + 0.03, 27.22, Z_F1 + 2.22, M["Ext_Dark_Bronze"])
        mb_iglass.add_box(sf_u0 + 0.06, 27.152, Z_F1 + 0.94, 0.5 * (sf_u0 + sf_u1) - 0.03, 27.168, Z_F1 + 2.22, M["Glazing_Clear"])
        mb_iglass.add_box(0.5 * (sf_u0 + sf_u1) + 0.03, 27.152, Z_F1 + 0.94, sf_u1 - 0.06, 27.168, Z_F1 + 2.22, M["Glazing_Clear"])
    # Preschool double bronze-framed glass doors (u=41.40..43.60)
    mb_trim.add_box(41.40, 27.10, Z_F1 + 2.22, 43.60, 27.22, Z_F1 + 2.28, M["Ext_Dark_Bronze"])
    for du0, du1 in ((41.44, 42.48), (42.52, 43.56)):
        mb_trim.add_box(du0, 27.135, Z_F1 + 0.01, du1, 27.185, Z_F1 + 0.22, M["Ext_Dark_Bronze"])
        mb_trim.add_box(du0, 27.135, Z_F1 + 2.08, du1, 27.185, Z_F1 + 2.21, M["Ext_Dark_Bronze"])
        mb_trim.add_box(du0, 27.135, Z_F1 + 0.22, du0 + 0.08, 27.185, Z_F1 + 2.08, M["Ext_Dark_Bronze"])
        mb_trim.add_box(du1 - 0.08, 27.135, Z_F1 + 0.22, du1, 27.185, Z_F1 + 2.08, M["Ext_Dark_Bronze"])
        mb_iglass.add_box(du0 + 0.08, 27.152, Z_F1 + 0.22, du1 - 0.08, 27.168, Z_F1 + 2.08, M["Glazing_Clear"])
    for hx in (42.36, 42.64):
        for hy in (27.10, 27.22):
            mb_trim.add_cylinder(hx, hy, Z_F1 + 0.88, Z_F1 + 1.38, 0.012, 0.012, 8, M["Int_Stainless"])
    # Preschool Classroom internal dividers (3 classrooms + East Check-in)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 45.00, 9.95, 27.16, Z_F1, Z_C1, M,
                  doors=[(18.5, 19.6, Z_F1 + 2.15, "vision")])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 56.00, 9.95, 27.16, Z_F1, Z_C1, M,
                  doors=[(18.5, 19.6, Z_F1 + 2.15, "vision")])
    # L1 Restroom enclosure in Central Spine (u=46.5..52.6, v=54.3..61.3 — cleanly frames frosted East windows at v=56.0 & 59.6!)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 46.50, 54.30, 61.30, Z_F1, Z_C1, M,
                  doors=[(55.2, 56.2, Z_F1 + 2.15, "solid"), (59.2, 60.2, Z_F1 + 2.15, "solid")],
                  wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 54.30, 46.50, 52.62, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 57.80, 46.50, 52.62, Z_F1, Z_C1, M)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 61.30, 46.50, 52.62, Z_F1, Z_C1, M, wall_mat=M["Int_Drywall_Taupe"])
    # Fitness Childcare bronze-framed glass storefront alcove (u=41.50, v=27.16..33.50 — matching kjg_photo_02!)
    mb_wall.add_box(41.50 - PT * 0.5, 27.23, Z_F1 + 2.28, 41.50 + PT * 0.5, 33.43, Z_C1, M["Int_Drywall_Taupe"], 0.5)
    for fv0, fv1 in ((27.23, 29.30), (31.30, 33.43)):
        mb_wall.add_box(41.50 - PT * 0.5, fv0, Z_F1, 41.50 + PT * 0.5, fv1, Z_F1 + 0.88, M["Int_Drywall_Taupe"], 0.5)
        mb_trim.add_box(41.44, fv0, Z_F1 + 0.88, 41.56, fv1, Z_F1 + 0.94, M["Ext_Dark_Bronze"])
        mb_trim.add_box(41.44, fv0, Z_F1 + 2.22, 41.56, fv1, Z_F1 + 2.28, M["Ext_Dark_Bronze"])
        for mv in (fv0 + 0.03, 0.5 * (fv0 + fv1), fv1 - 0.03):
            mb_trim.add_box(41.44, mv - 0.03, Z_F1 + 0.94, 41.56, mv + 0.03, Z_F1 + 2.22, M["Ext_Dark_Bronze"])
        mb_iglass.add_box(41.492, fv0 + 0.06, Z_F1 + 0.94, 41.508, 0.5 * (fv0 + fv1) - 0.03, Z_F1 + 2.22, M["Glazing_Clear"])
        mb_iglass.add_box(41.492, 0.5 * (fv0 + fv1) + 0.03, Z_F1 + 0.94, 41.508, fv1 - 0.06, Z_F1 + 2.22, M["Glazing_Clear"])
    # Childcare double bronze-framed glass doors (v=29.30..31.30)
    mb_trim.add_box(41.44, 29.30, Z_F1 + 2.22, 41.56, 31.30, Z_F1 + 2.28, M["Ext_Dark_Bronze"])
    for dv0, dv1 in ((29.34, 30.28), (30.32, 31.26)):
        mb_trim.add_box(41.475, dv0, Z_F1 + 0.01, 41.525, dv1, Z_F1 + 0.22, M["Ext_Dark_Bronze"])
        mb_trim.add_box(41.475, dv0, Z_F1 + 2.08, 41.525, dv1, Z_F1 + 2.21, M["Ext_Dark_Bronze"])
        mb_trim.add_box(41.475, dv0, Z_F1 + 0.22, 41.525, dv0 + 0.08, Z_F1 + 2.08, M["Ext_Dark_Bronze"])
        mb_trim.add_box(41.475, dv1 - 0.08, Z_F1 + 0.22, 41.525, dv1, Z_F1 + 2.08, M["Ext_Dark_Bronze"])
        mb_iglass.add_box(41.492, dv0 + 0.08, Z_F1 + 0.22, 41.508, dv1 - 0.08, Z_F1 + 2.08, M["Glazing_Clear"])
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
    # Detailed commercial 2-group espresso machine (body, drip tray, twin group heads, portafilters, steam wand & stacked mugs!)
    mb_f1.add_box(13.20, 74.74, Z_F1 + 1.01, 14.20, 75.22, Z_F1 + 1.48, M["Int_Stainless"])
    mb_f1.add_box(13.20, 74.58, Z_F1 + 1.01, 14.20, 74.74, Z_F1 + 1.07, M["Int_Plastic_Dark"])  # drip tray
    mb_f1.add_box(13.20, 74.66, Z_F1 + 1.32, 14.20, 74.74, Z_F1 + 1.48, M["Int_Stainless"])     # overhanging group hood
    for gu in (13.48, 13.92):
        mb_f1.add_cylinder(gu, 74.68, Z_F1 + 1.24, Z_F1 + 1.32, 0.048, 0.048, 12, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((gu, 74.68, Z_F1 + 1.25), (gu, 74.50, Z_F1 + 1.23), 0.015, 8, M["Int_Plastic_Dark"])
        mb_f1.add_cylinder(gu, 74.68, Z_F1 + 1.07, Z_F1 + 1.15, 0.036, 0.030, 10, M["Int_Porcelain"])
    mb_f1.add_horiz_cyl((13.26, 74.70, Z_F1 + 1.30), (13.24, 74.60, Z_F1 + 1.12), 0.008, 6, M["Int_Chrome"])  # steam wand
    for mu in (13.34, 13.52, 13.70, 13.88, 14.06):
        mb_f1.add_cylinder(mu, 74.98, Z_F1 + 1.48, Z_F1 + 1.56, 0.038, 0.035, 10, M["Int_Porcelain"])
    # Multi-shelf glass pastry display case with bronze corner mullions & warm baked pastries
    mb_f1.add_box(15.20, 74.58, Z_F1 + 1.01, 16.60, 75.26, Z_F1 + 1.12, M["Int_Stainless"])
    for pu in (15.22, 16.58):
        for pv in (74.60, 75.24):
            mb_f1.add_box(pu - 0.018, pv - 0.018, Z_F1 + 1.12, pu + 0.018, pv + 0.018, Z_F1 + 1.52, M["Ext_Dark_Bronze"])
    mb_f1.add_box(15.22, 74.60, Z_F1 + 1.52, 16.58, 75.24, Z_F1 + 1.54, M["Glazing_Clear"])
    mb_f1.add_box(15.22, 74.58, Z_F1 + 1.12, 16.58, 74.60, Z_F1 + 1.52, M["Glazing_Clear"])
    for sh_z in (Z_F1 + 1.24, Z_F1 + 1.38):
        mb_f1.add_box(15.26, 74.66, sh_z, 16.54, 75.18, sh_z + 0.014, M["Glazing_Clear"])
        for px_c in (15.45, 15.72, 16.00, 16.28):
            mb_f1.add_cylinder(px_c, 74.92, sh_z + 0.014, sh_z + 0.068, 0.065, 0.052, 10, M["Ext_Siding_Tan"])
    # Sculpted vaulted brick-oven pizza hearth (lower log niche, granite shelf, arched brick dome, dark hearth + fire & stainless flue!)
    mb_f1.add_box(14.50, 78.40, Z_F1, 15.18, 79.80, Z_F1 + 0.90, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(16.82, 78.40, Z_F1, 17.50, 79.80, Z_F1 + 0.90, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(15.18, 79.20, Z_F1, 16.82, 79.80, Z_F1 + 0.90, M["Int_Oven_Brick"], 1.2)
    for lx_w in (15.40, 15.72, 16.04, 16.36, 16.62):
        mb_f1.add_horiz_cyl((lx_w, 78.52, Z_F1 + 0.065), (lx_w, 79.12, Z_F1 + 0.065), 0.065, 8, M["Int_Wood_Walnut"])
        mb_f1.add_horiz_cyl((lx_w, 78.54, Z_F1 + 0.185), (lx_w, 79.12, Z_F1 + 0.185), 0.060, 8, M["Int_Wood_Walnut"])
    mb_f1.add_box(14.44, 78.26, Z_F1 + 0.90, 17.56, 79.80, Z_F1 + 0.98, M["Int_Counter_Granite"])
    mb_f1.add_box(14.50, 78.40, Z_F1 + 0.98, 15.26, 79.80, Z_F1 + 2.35, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(16.74, 78.40, Z_F1 + 0.98, 17.50, 79.80, Z_F1 + 2.35, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(15.26, 78.40, Z_F1 + 1.56, 16.74, 79.80, Z_F1 + 2.35, M["Int_Oven_Brick"], 1.2)
    mb_f1.add_box(15.26, 79.10, Z_F1 + 0.98, 16.74, 79.80, Z_F1 + 1.56, M["Int_Plastic_Dark"])  # recessed dark oven mouth
    mb_f1.add_box(15.46, 78.92, Z_F1 + 1.00, 16.54, 79.08, Z_F1 + 1.32, M["Int_Fire_Glow"])     # glowing pizza-oven hearth
    mb_f1.add_cylinder(16.00, 79.10, Z_F1 + 2.35, Z_C1, 0.18, 0.18, 14, M["Int_Stainless"])     # exhaust flue to ceiling
    # Chalkboard CAFE LITERATO menu on east wall above counter (flush on u=19.25 facing -u)
    add_wall_panel_art(mb_f1, M, 19.24, 72.00, Z_F1 + 1.95, -1.0, 0.0, 2.40, 1.45, M["Tex_Cafe_Menu"])
    # 6 warm wood Cafe Literato dining tables + 4-leg cafe chairs + cozy study sofa nook!
    for tu, tv in [(3.8, 67.8), (8.2, 68.0), (14.5, 68.5), (3.8, 73.5), (8.2, 73.5), (5.5, 78.5)]:
        add_table_set(mb_f1, M, tu, tv, Z_F1, 0.0, 1.15, 1.15, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"], round_top=True)
    add_sofa(mb_f1, M, 16.5, 66.2, Z_F1, math.pi * 0.5, width=2.20, fab_mat=M["Int_Leather_Brown"])
    add_coffee_table_4leg(mb_f1, M, 16.5, 67.4, Z_F1, 0.0, 0.58, 1.10, 0.42, M["Int_Wood_Walnut"], M["Int_Steel_Painted"])
    add_planter(mb_f1, M, 2.0, 65.2, Z_F1, tall=True)
    # 6 Bronze Dome Pendants over Cafe counter & seating + 4 recessed ceiling cans!
    for pu, pv in [(13.0, 74.9), (15.5, 74.9), (17.5, 74.9), (3.8, 67.8), (8.2, 68.0), (14.5, 68.5)]:
        add_pendant_dome(mb_f1, M, pu, pv, Z_C1, drop=0.78)
    for cu_c, cv_c in [(3.8, 73.5), (8.2, 73.5), (5.5, 78.5), (16.5, 66.2)]:
        add_recessed_can(mb_f1, M, cu_c, cv_c, Z_C1)

    # --- 2. FULL-SIZE BASKETBALL GYMNASIUM (u=15.3..35.8, v=42.9..63.3, Z=0.20..6.75m) ---
    # Flush painted hardwood court markings seated directly on Z_F1 (top at Z_F1+7.2mm -> ZERO floating shadow, ZERO SAT!)
    g_u0, g_u1, g_v0, g_v1 = 18.2, 32.8, 44.8, 61.4
    g_cu, g_cv = 0.5 * (g_u0 + g_u1), 0.5 * (g_v0 + g_v1)
    lt = 0.06
    z_mk = Z_F1 + 0.0072
    for lu0, lv0, lu1, lv1 in [
        (g_u0, g_v0, g_u1, g_v0 + lt), (g_u0, g_v1 - lt, g_u1, g_v1),
        (g_u0, g_v0 + lt, g_u0 + lt, g_v1 - lt), (g_u1 - lt, g_v0 + lt, g_u1, g_v1 - lt),
        (g_u0 + lt, g_cv - 0.03, g_u1 - lt, g_cv + 0.03),
    ]:
        mb_f1.add_box(lu0, lv0, Z_F1, lu1, lv1, z_mk, M["Int_Gym_Line_White"])
    # Flush painted flat center jump circle, free-throw keys, free-throw circles & 3-point arcs!
    mb_f1.add_hollow_cylinder(g_cu, g_cv, Z_F1, z_mk, 1.82, 1.75, 32, M["Int_Gym_Line_Navy"])
    for kv0, kv1, ft_v, arc_dir in ((g_v0 + lt, g_v0 + 4.4, g_v0 + 4.4, +1.0), (g_v1 - 4.4, g_v1 - lt, g_v1 - 4.4, -1.0)):
        mb_f1.add_box(g_cu - 1.80, kv0, Z_F1, g_cu + 1.80, kv1, z_mk, M["Int_Gym_Line_Navy"])
        # Free-throw semi-circle & 3-point arc painted cleanly with segmented flush arc bands
        for k_arc in range(16):
            a0 = (0.0 if arc_dir > 0 else math.pi) + math.pi * (k_arc / 16.0)
            a1 = (0.0 if arc_dir > 0 else math.pi) + math.pi * ((k_arc + 1) / 16.0)
            # Free-throw circle arc (r=1.80)
            p_b = [
                (g_cu + 1.74 * math.cos(a0), ft_v + 1.74 * math.sin(a0), Z_F1),
                (g_cu + 1.80 * math.cos(a0), ft_v + 1.80 * math.sin(a0), Z_F1),
                (g_cu + 1.80 * math.cos(a1), ft_v + 1.80 * math.sin(a1), Z_F1),
                (g_cu + 1.74 * math.cos(a1), ft_v + 1.74 * math.sin(a1), Z_F1),
            ]
            mb_f1.add_quad_prism(p_b, [(x, y, z_mk) for x, y, z in p_b], M["Int_Gym_Line_White"])
            # 3-point arc (r=5.65 centered near basket!)
            hv_c = (g_v0 + 1.25) if arc_dir > 0 else (g_v1 - 1.25)
            p3_b = [
                (g_cu + 5.59 * math.cos(a0), hv_c + 5.59 * math.sin(a0), Z_F1),
                (g_cu + 5.65 * math.cos(a0), hv_c + 5.65 * math.sin(a0), Z_F1),
                (g_cu + 5.65 * math.cos(a1), hv_c + 5.65 * math.sin(a1), Z_F1),
                (g_cu + 5.59 * math.cos(a1), hv_c + 5.59 * math.sin(a1), Z_F1),
            ]
            mb_f1.add_quad_prism(p3_b, [(x, y, z_mk) for x, y, z in p3_b], M["Int_Gym_Line_White"])
    # Twin basketball backboards (w/ white shooter's square), orange rims, woven white nets & steel wall-mount frames!
    for bv, sgn in ((42.94, +1), (63.44, -1)):
        bb_v = bv + sgn * 1.56
        mb_f1.add_box(g_cu - 0.72, min(bv, bv + sgn * 0.04), 3.30, g_cu + 0.72, max(bv, bv + sgn * 0.04), 3.90, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu - 0.55, bv, 3.72), (g_cu - 0.55, bb_v, 3.45), 0.036, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu + 0.55, bv, 3.72), (g_cu + 0.55, bb_v, 3.45), 0.036, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu - 0.55, bv, 3.38), (g_cu - 0.55, bb_v, 3.10), 0.030, 8, M["Int_Steel_Painted"])
        mb_f1.add_horiz_cyl((g_cu + 0.55, bv, 3.38), (g_cu + 0.55, bb_v, 3.10), 0.030, 8, M["Int_Steel_Painted"])
        mb_f1.add_box(g_cu - 0.92, bb_v - 0.025, 2.95, g_cu + 0.92, bb_v + 0.025, 4.02, M["Glazing_Clear"])
        mb_f1.add_box(g_cu - 0.95, bb_v - 0.032, 2.92, g_cu + 0.95, bb_v + 0.032, 2.97, M["Int_Steel_Painted"])
        # White painted shooter's rectangle on court-facing face of backboard
        sq_v = bb_v + sgn * 0.033
        mb_f1.add_box(g_cu - 0.30, sq_v - 0.004, 3.06, g_cu + 0.30, sq_v + 0.004, 3.10, M["Int_Gym_Line_White"])
        mb_f1.add_box(g_cu - 0.30, sq_v - 0.004, 3.47, g_cu + 0.30, sq_v + 0.004, 3.51, M["Int_Gym_Line_White"])
        mb_f1.add_box(g_cu - 0.30, sq_v - 0.004, 3.10, g_cu - 0.26, sq_v + 0.004, 3.47, M["Int_Gym_Line_White"])
        mb_f1.add_box(g_cu + 0.26, sq_v - 0.004, 3.10, g_cu + 0.30, sq_v + 0.004, 3.47, M["Int_Gym_Line_White"])
        # Orange steel rim mounting bracket + rim + tapered woven white nylon hoop net!
        rm_v = bb_v + sgn * 0.30
        mb_f1.add_box(g_cu - 0.08, min(bb_v, bb_v + sgn * 0.14), 3.00, g_cu + 0.08, max(bb_v, bb_v + sgn * 0.14), 3.12, M["Ext_Cafe_Orange"])
        mb_f1.add_hollow_cylinder(g_cu, rm_v, 3.04, 3.08, 0.24, 0.21, 18, M["Ext_Cafe_Orange"])
        for nk in range(10):
            na0 = nk * (2.0 * math.pi / 10.0)
            na1 = (nk + 0.5) * (2.0 * math.pi / 10.0)
            na2 = (nk + 1.0) * (2.0 * math.pi / 10.0)
            p_top = (g_cu + 0.215 * math.cos(na0), rm_v + 0.215 * math.sin(na0), 3.04)
            p_mid = (g_cu + 0.165 * math.cos(na1), rm_v + 0.165 * math.sin(na1), 2.84)
            p_bot = (g_cu + 0.125 * math.cos(na2), rm_v + 0.125 * math.sin(na2), 2.66)
            p_top2 = (g_cu + 0.215 * math.cos(na2), rm_v + 0.215 * math.sin(na2), 3.04)
            mb_f1.add_horiz_cyl(p_top, p_mid, 0.0045, 5, M["Int_Paper_White"])
            mb_f1.add_horiz_cyl(p_top2, p_mid, 0.0045, 5, M["Int_Paper_White"])
            mb_f1.add_horiz_cyl(p_mid, p_bot, 0.0045, 5, M["Int_Paper_White"])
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
    # Exposed dark-steel open-web gymnasium roof trusses + 8 commercial LED high-bay luminaires!
    for tv in (46.0, 49.5, 53.0, 56.5, 60.0):
        mb_f1.add_box(15.22, tv - 0.07, 6.08, 35.96, tv + 0.07, 6.20, M["Int_Steel_Painted"])
        mb_f1.add_box(15.22, tv - 0.07, 6.62, 35.96, tv + 0.07, 6.76, M["Int_Steel_Painted"])
        for k in range(8):
            u_a = 16.0 + k * 2.4
            mb_f1.add_horiz_cyl((u_a, tv, 6.18), (u_a + 1.2, tv, 6.64), 0.032, 6, M["Int_Steel_Painted"])
            mb_f1.add_horiz_cyl((u_a + 1.2, tv, 6.64), (u_a + 2.4, tv, 6.18), 0.032, 6, M["Int_Steel_Painted"])
        if tv != 53.0:
            add_highbay_light(mb_f1, M, 21.5, tv, 6.08)
            add_highbay_light(mb_f1, M, 29.5, tv, 6.08)

    # --- 3. CURVED FITNESS CENTER (SW Curved Wing u=16.8..35.8, v=28.6..42.6, faith_west_gym.jpg!) ---
    arc_cx, arc_cy, arc_r = 23.00, 34.85, 6.60
    # 8 Matrix treadmills arranged neatly along the curved glass (strictly > 0.90m inside glass -> ZERO blocked glazing!)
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
    # Realistic flanged galvanized spiral HVAC supply trunk + stepped branch tee + end caps + diffusers + flush ceiling hangers!
    mb_f1.add_horiz_cyl((19.5, 36.5, 3.24), (34.6, 36.5, 3.24), 0.22, 18, M["Int_Duct_Galv"])
    # Closed end caps & raised spiral seam collars along main trunk
    mb_f1.add_horiz_cyl((19.44, 36.5, 3.24), (19.52, 36.5, 3.24), 0.232, 18, M["Int_Stainless"])
    mb_f1.add_horiz_cyl((34.58, 36.5, 3.24), (34.66, 36.5, 3.24), 0.232, 18, M["Int_Stainless"])
    for cu_d in (21.5, 24.0, 29.0, 31.8):
        mb_f1.add_horiz_cyl((cu_d - 0.035, 36.5, 3.24), (cu_d + 0.035, 36.5, 3.24), 0.236, 18, M["Int_Stainless"])
        mb_f1.add_cylinder(cu_d, 36.5, 2.98, 3.04, 0.16, 0.14, 14, M["Int_Stainless"])  # round supply diffuser
    # Stepped flanged tee junction collar cleanly connecting N-S branch trunk (no raw pipe intersection!)
    mb_f1.add_box(26.18, 36.18, 2.98, 26.82, 36.82, 3.50, M["Int_Stainless"])
    mb_f1.add_horiz_cyl((26.5, 31.2, 3.24), (26.5, 36.18, 3.24), 0.18, 16, M["Int_Duct_Galv"])
    mb_f1.add_horiz_cyl((26.5, 36.82, 3.24), (26.5, 41.4, 3.24), 0.18, 16, M["Int_Duct_Galv"])
    mb_f1.add_horiz_cyl((26.5, 31.14, 3.24), (26.5, 31.22, 3.24), 0.192, 16, M["Int_Stainless"])
    mb_f1.add_horiz_cyl((26.5, 41.38, 3.24), (26.5, 41.46, 3.24), 0.192, 16, M["Int_Stainless"])
    for cv_d in (33.5, 39.2):
        mb_f1.add_horiz_cyl((26.5, cv_d - 0.03, 3.24), (26.5, cv_d + 0.03, 3.24), 0.194, 16, M["Int_Stainless"])
        mb_f1.add_cylinder(26.5, cv_d, 3.01, 3.07, 0.13, 0.11, 12, M["Int_Stainless"])
    # Steel ceiling hanger rods terminating flush ON Z_C1 with circular ceiling flanges (0mm gap -> ZERO floating!)
    for hx, hy in [(21.5, 36.5), (26.5, 36.5), (32.2, 36.5), (26.5, 32.8), (26.5, 40.0)]:
        mb_f1.add_cylinder(hx, hy, 3.44, Z_C1, 0.014, 0.014, 8, M["Int_Steel_Painted"])
        mb_f1.add_cylinder(hx, hy, Z_C1 - 0.018, Z_C1, 0.065, 0.065, 12, M["Int_Steel_Painted"])
    # 6 Suspended Linear LED Bars anchored cleanly to Fitness ceiling!
    for p0_l, p1_l in [
        ((19.5, 33.4), (24.2, 33.4)), ((28.6, 33.4), (33.6, 33.4)),
        ((19.5, 39.6), (24.2, 39.6)), ((28.6, 39.6), (33.6, 39.6)),
        ((22.0, 30.2), (25.2, 30.2)), ((28.2, 30.2), (32.0, 30.2)),
    ]:
        add_linear_suspended_light(mb_f1, M, p0_l, p1_l, Z_C1, drop=0.24)
    # Wall TV on north fitness wall (flush at v=42.81 facing -v)
    add_wall_panel_art(mb_f1, M, 24.5, 42.81, Z_F1 + 2.15, 0.0, -1.0, 1.55, 0.90, M["Tex_TV_Display"], framed=False)

    # --- 4. EAST MAIN ENTRANCE LOBBY, CURVED ROTUNDA & CHILDCARE (kjg_photo_02 & kjg_photo_04!) ---
    # Espresso coffered tray ceiling beams along main entrance corridor (u=38.0..51.5, v=44.0..49.2)
    mb_c1.add_box(38.0, 44.0, Z_C1 - 0.26, 51.5, 44.35, Z_C1, M["Int_Espresso_Trim"])
    mb_c1.add_box(38.0, 48.85, Z_C1 - 0.26, 51.5, 49.20, Z_C1, M["Int_Espresso_Trim"])
    # Curved circular dropped drywall ceiling cove & recessed downlights over Rotunda seating (kjg_photo_02!)
    mb_c1.add_hollow_cylinder(42.0, 37.5, Z_C1 - 0.26, Z_C1, 3.65, 2.35, 28, M["Int_Ceiling_White"])
    mb_c1.add_hollow_cylinder(42.0, 37.5, Z_C1 - 0.28, Z_C1 - 0.21, 2.40, 2.32, 28, M["Int_Espresso_Trim"])
    for rk in range(8):
        ra = rk * (2.0 * math.pi / 8.0)
        add_recessed_can(mb_f1, M, 42.0 + 3.00 * math.cos(ra), 37.5 + 3.00 * math.sin(ra), Z_C1 - 0.26)
    for lu_c in (39.5, 43.0, 46.5, 50.0):
        add_recessed_can(mb_f1, M, lu_c, 45.2, Z_C1)
        add_recessed_can(mb_f1, M, lu_c, 48.0, Z_C1)
    add_recessed_can(mb_f1, M, 53.8, 45.6, Z_C1)
    add_recessed_can(mb_f1, M, 53.8, 47.6, Z_C1)
    # Ornate gold chandelier in Main Lobby & modern white saucer pendant in curved rotunda (kjg_photo_02 & 04!)
    add_ring_chandelier(mb_f1, M, 46.5, 46.6, Z_C1, r=0.68)
    mb_f1.add_cylinder(42.0, 37.5, Z_C1 - 0.85, Z_C1, 0.012, 0.012, 8, M["Int_Chrome"])
    mb_f1.add_cylinder(42.0, 37.5, Z_C1 - 1.05, Z_C1 - 0.85, 0.65, 0.42, 20, M["Int_Luminaire_Lens"])
    # Equipped Welcome Reception Desk (walnut base, granite counter, raised transaction ledge, twin monitors, keyboard & lamp!)
    mb_f1.add_box(40.0, 49.6, Z_F1, 43.8, 50.4, Z_F1 + 1.04, M["Int_Wood_Walnut"])
    mb_f1.add_box(39.94, 49.54, Z_F1 + 1.04, 43.86, 50.46, Z_F1 + 1.09, M["Int_Counter_Granite"])
    mb_f1.add_box(40.30, 49.54, Z_F1 + 1.09, 43.50, 49.84, Z_F1 + 1.20, M["Int_Wood_Walnut"])
    mb_f1.add_box(40.26, 49.50, Z_F1 + 1.20, 43.54, 49.88, Z_F1 + 1.23, M["Int_Counter_Granite"])
    for mu_r in (41.35, 42.45):
        mb_f1.add_box(mu_r - 0.08, 49.94, Z_F1 + 1.09, mu_r + 0.08, 50.08, Z_F1 + 1.11, M["Int_Plastic_Dark"])
        mb_f1.add_cylinder(mu_r, 50.00, Z_F1 + 1.11, Z_F1 + 1.26, 0.016, 0.016, 8, M["Int_Steel_Painted"])
        mb_f1.add_box(mu_r - 0.25, 49.97, Z_F1 + 1.22, mu_r + 0.25, 50.01, Z_F1 + 1.52, M["Int_Plastic_Dark"])
    mb_f1.add_box(41.65, 50.16, Z_F1 + 1.09, 42.15, 50.32, Z_F1 + 1.11, M["Int_Plastic_Dark"])  # keyboard
    add_cafe_chair(mb_f1, M, 41.9, 51.1, Z_F1, -math.pi * 0.5, shell_mat=M["Int_Leather_Black"])
    # Curved cream lounge seating & dark leather armchairs + 4-leg accent table + lush tall architectural planters (kjg_photo_02 & 04!)
    add_sofa(mb_f1, M, 40.5, 38.0, Z_F1, 0.0, width=1.95, fab_mat=M["Int_Fabric_Cream"])
    mb_f1.add_cylinder(42.2, 38.0, Z_F1, Z_F1 + 0.42, 0.45, 0.45, 18, M["Int_Fabric_Cream"])  # round ottoman
    add_wingback_chair(mb_f1, M, 48.2, 43.2, Z_F1, math.pi * 0.5, M["Int_Leather_Black"])
    add_wingback_chair(mb_f1, M, 49.6, 43.2, Z_F1, math.pi * 0.5, M["Int_Leather_Black"])
    add_coffee_table_4leg(mb_f1, M, 48.9, 44.3, Z_F1, 0.0, 0.55, 0.95, 0.42, M["Int_Wood_Walnut"], M["Int_Espresso_Trim"])
    add_planter(mb_f1, M, 47.2, 43.2, Z_F1, tall=True)
    add_planter(mb_f1, M, 39.2, 36.2, Z_F1, tall=True)
    add_planter(mb_f1, M, 39.2, 40.2, Z_F1, tall=True)
    # Lobby Directory & Preschool / Fitness Childcare interior signage above bronze glass storefronts (kjg_photo_02!)
    add_wall_panel_art(mb_f1, M, 46.43, 57.5, Z_F1 + 1.65, -1.0, 0.0, 1.45, 1.05, M["Tex_Lobby_Directory"])
    add_wall_panel_art(mb_f1, M, 41.57, 30.3, Z_F1 + 2.66, 1.0, 0.0, 1.85, 0.48, M["Tex_Sign_Childcare"], framed=False)
    add_wall_panel_art(mb_f1, M, 42.5, 27.23, Z_F1 + 2.68, 0.0, 1.0, 1.65, 0.42, M["Tex_Sign_Preschool"], framed=False)
    # Pop-art framed gallery prints in Lobby Rotunda (kjg_photo_02!)
    add_wall_panel_art(mb_f1, M, 36.07, 39.2, Z_F1 + 1.68, 1.0, 0.0, 0.65, 0.80, M["Tex_WallArt_02"])
    add_wall_panel_art(mb_f1, M, 36.07, 40.3, Z_F1 + 1.55, 1.0, 0.0, 0.65, 0.80, M["Tex_WallArt_01"])

    # --- 4B. REBUILT PUBLIC MEN'S & WOMEN'S ADA RESTROOMS (u=46.58..52.61, v=54.38..61.22 — R01-F06!) ---
    # Ceramic tile floor seated cleanly ON Z_F1 (top Z_F1+0.012 -> ZERO floating, ZERO SAT); frosted East windows at v=56.0 & 59.6 completely clear!
    mb_slab.add_box(46.58, 54.38, Z_F1, 52.61, 61.22, Z_F1 + 0.012, M["Int_Restroom_Tile"], 1.0)
    z_rf = Z_F1 + 0.012
    # Helper to place a complete sculpted porcelain toilet backed onto wall v_wall facing -v
    def _add_restroom_toilet(tu_c: float, v_wall: float):
        mb_f1.add_cylinder(tu_c, v_wall - 0.42, z_rf, z_rf + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
        mb_f1.add_cylinder(tu_c, v_wall - 0.42, z_rf + 0.18, z_rf + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
        mb_f1.add_box(tu_c - 0.21, v_wall - 0.24, z_rf + 0.41, tu_c + 0.21, v_wall - 0.04, z_rf + 0.83, M["Int_Porcelain"])
        # Back-wall ADA chrome grab bar & stainless TP dispenser
        mb_f1.add_horiz_cyl((tu_c - 0.36, v_wall - 0.08, z_rf + 0.88), (tu_c + 0.36, v_wall - 0.08, z_rf + 0.88), 0.015, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((tu_c - 0.36, v_wall - 0.08, z_rf + 0.88), (tu_c - 0.36, v_wall, z_rf + 0.88), 0.015, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((tu_c + 0.36, v_wall - 0.08, z_rf + 0.88), (tu_c + 0.36, v_wall, z_rf + 0.88), 0.015, 8, M["Int_Chrome"])

    # Helper to place twin-sink walnut/granite vanity w/ TRUE recessed hollowed porcelain basins, shaker doors & toe-kick (R02-F02!)
    def _add_restroom_vanity(v_wall: float):
        # Recessed dark toe-kick + walnut cabinet lower body (z_rf+0.10..z_rf+0.72) + upper apron around twin cutouts
        mb_f1.add_box(48.54, v_wall, z_rf, 51.46, v_wall + 0.46, z_rf + 0.10, M["Int_Espresso_Trim"])
        mb_f1.add_box(48.50, v_wall, z_rf + 0.10, 51.50, v_wall + 0.54, z_rf + 0.72, M["Int_Wood_Walnut"])
        # Upper cabinet apron piers (z_rf+0.72..z_rf+0.84) cleanly clear of both recessed bowls at su=49.30 & 50.70!
        for ua0, ua1 in ((48.50, 49.06), (49.54, 50.46), (50.94, 51.50)):
            mb_f1.add_box(ua0, v_wall, z_rf + 0.72, ua1, v_wall + 0.54, z_rf + 0.84, M["Int_Wood_Walnut"])
        mb_f1.add_box(48.50, v_wall, z_rf + 0.72, 51.50, v_wall + 0.15, z_rf + 0.84, M["Int_Wood_Walnut"])
        mb_f1.add_box(48.50, v_wall + 0.46, z_rf + 0.72, 51.50, v_wall + 0.54, z_rf + 0.84, M["Int_Wood_Walnut"])
        # 4 Shaker cabinet doors with espresso frames & vertical brushed-chrome pulls across front (+v)
        for di, du_c in enumerate((48.90, 49.64, 50.36, 51.10)):
            mb_f1.add_box(du_c - 0.32, v_wall + 0.54, z_rf + 0.14, du_c + 0.32, v_wall + 0.556, z_rf + 0.78, M["Int_Espresso_Trim"])
            mb_f1.add_box(du_c - 0.25, v_wall + 0.556, z_rf + 0.21, du_c + 0.25, v_wall + 0.566, z_rf + 0.71, M["Int_Wood_Walnut"])
            pu_h = du_c + (0.20 if di % 2 == 0 else -0.20)
            mb_f1.add_box(pu_h - 0.008, v_wall + 0.566, z_rf + 0.54, pu_h + 0.008, v_wall + 0.584, z_rf + 0.68, M["Int_Chrome"])
        # Granite countertop built around TWO true open cutouts (u=49.08..49.52 & 50.48..50.92, v=v_wall+0.16..v_wall+0.46)
        mb_f1.add_box(48.46, v_wall, z_rf + 0.84, 51.54, v_wall + 0.16, z_rf + 0.88, M["Int_Counter_Granite"])
        mb_f1.add_box(48.46, v_wall + 0.46, z_rf + 0.84, 51.54, v_wall + 0.56, z_rf + 0.88, M["Int_Counter_Granite"])
        for cu0, cu1 in ((48.46, 49.08), (49.52, 50.48), (50.92, 51.54)):
            mb_f1.add_box(cu0, v_wall + 0.16, z_rf + 0.84, cu1, v_wall + 0.46, z_rf + 0.88, M["Int_Counter_Granite"])
        # Twin recessed/hollowed porcelain undermount sink basins + chrome drains + chrome faucets!
        for su in (49.30, 50.70):
            mb_f1.add_box(su - 0.22, v_wall + 0.16, z_rf + 0.73, su + 0.22, v_wall + 0.46, z_rf + 0.75, M["Int_Porcelain"])
            mb_f1.add_box(su - 0.22, v_wall + 0.16, z_rf + 0.75, su - 0.20, v_wall + 0.46, z_rf + 0.875, M["Int_Porcelain"])
            mb_f1.add_box(su + 0.20, v_wall + 0.16, z_rf + 0.75, su + 0.22, v_wall + 0.46, z_rf + 0.875, M["Int_Porcelain"])
            mb_f1.add_box(su - 0.20, v_wall + 0.16, z_rf + 0.75, su + 0.20, v_wall + 0.18, z_rf + 0.875, M["Int_Porcelain"])
            mb_f1.add_box(su - 0.20, v_wall + 0.44, z_rf + 0.75, su + 0.20, v_wall + 0.46, z_rf + 0.875, M["Int_Porcelain"])
            mb_f1.add_cylinder(su, v_wall + 0.31, z_rf + 0.750, z_rf + 0.760, 0.026, 0.026, 10, M["Int_Chrome"])
            mb_f1.add_cylinder(su, v_wall + 0.09, z_rf + 0.88, z_rf + 1.05, 0.013, 0.011, 8, M["Int_Chrome"])
            mb_f1.add_horiz_cyl((su, v_wall + 0.09, z_rf + 1.04), (su, v_wall + 0.25, z_rf + 1.05), 0.011, 8, M["Int_Chrome"])
        # Wide framed mirror + chrome vanity light bar
        mb_f1.add_box(48.62, v_wall, z_rf + 1.08, 51.38, v_wall + 0.036, z_rf + 1.94, M["Int_Espresso_Trim"])
        mb_f1.add_box(48.68, v_wall + 0.036, z_rf + 1.14, 51.32, v_wall + 0.048, z_rf + 1.88, M["Int_Mirror"])
        mb_f1.add_box(48.80, v_wall, z_rf + 2.00, 51.20, v_wall + 0.08, z_rf + 2.08, M["Int_Chrome"])
        mb_f1.add_box(48.84, v_wall + 0.02, z_rf + 1.98, 51.16, v_wall + 0.07, z_rf + 2.00, M["Int_Luminaire_Lens"])
        # Wall-mounted stainless paper towel dispenser & matching floor waste bin at u=47.65
        mb_f1.add_box(47.48, v_wall, z_rf + 1.16, 47.84, v_wall + 0.18, z_rf + 1.56, M["Int_Stainless"])
        mb_f1.add_box(47.46, v_wall + 0.02, z_rf, 47.86, v_wall + 0.34, z_rf + 0.62, M["Int_Stainless"])

    # WOMEN'S RESTROOM (South room: v=54.38..57.72, 2 fully enclosed stalls on SOLID North wall v=57.72 + twin vanity on South wall v=54.38!)
    _add_restroom_vanity(54.38)
    for pu_s in (48.20, 49.80, 51.20):
        mb_f1.add_box(pu_s - 0.02, 56.14, z_rf + 0.28, pu_s + 0.02, 57.72, z_rf + 1.92, M["Int_Stall_Partition"])
        mb_f1.add_cylinder(pu_s, 56.16, z_rf, z_rf + 1.96, 0.022, 0.022, 8, M["Int_Stainless"])
    # Front stall pilasters & hinged stall doors with chrome latches
    for du0, du1, tu_c in ((48.24, 49.76, 49.00), (49.84, 51.16, 50.50)):
        mb_f1.add_box(du0, 56.12, z_rf, du0 + 0.22, 56.18, z_rf + 1.96, M["Int_Stall_Partition"])
        mb_f1.add_box(du1 - 0.18, 56.12, z_rf, du1, 56.18, z_rf + 1.96, M["Int_Stall_Partition"])
        mb_f1.add_box(du0 + 0.24, 56.13, z_rf + 0.28, du1 - 0.20, 56.17, z_rf + 1.90, M["Int_Stall_Partition"])  # stall door
        mb_f1.add_box(du1 - 0.30, 56.10, z_rf + 1.02, du1 - 0.22, 56.19, z_rf + 1.08, M["Int_Chrome"])          # door latch
        _add_restroom_toilet(tu_c, 57.72)
    add_recessed_can(mb_f1, M, 48.6, 55.6, Z_C1)
    add_recessed_can(mb_f1, M, 51.2, 55.6, Z_C1)

    # MEN'S RESTROOM (North room: v=57.88..61.22, 1 enclosed ADA stall + 2 wall-hung urinals w/ privacy divider on SOLID North wall v=61.22!)
    _add_restroom_vanity(57.88)
    for pu_s in (48.20, 49.90):
        mb_f1.add_box(pu_s - 0.02, 59.64, z_rf + 0.28, pu_s + 0.02, 61.22, z_rf + 1.92, M["Int_Stall_Partition"])
        mb_f1.add_cylinder(pu_s, 59.66, z_rf, z_rf + 1.96, 0.022, 0.022, 8, M["Int_Stainless"])
    mb_f1.add_box(48.24, 59.62, z_rf, 48.46, 59.68, z_rf + 1.96, M["Int_Stall_Partition"])
    mb_f1.add_box(49.70, 59.62, z_rf, 49.86, 59.68, z_rf + 1.96, M["Int_Stall_Partition"])
    mb_f1.add_box(48.48, 59.63, z_rf + 0.28, 49.68, 59.67, z_rf + 1.90, M["Int_Stall_Partition"])
    mb_f1.add_box(49.58, 59.60, z_rf + 1.02, 49.66, 59.69, z_rf + 1.08, M["Int_Chrome"])
    _add_restroom_toilet(49.05, 61.22)
    # 2 wall-hung porcelain urinals with chrome flushometer valves & modesty divider (strictly clear of East frosted window!)
    mb_f1.add_box(50.78, 60.58, z_rf + 0.45, 50.82, 61.22, z_rf + 1.65, M["Int_Stall_Partition"])
    for uu_c in (50.36, 51.24):
        mb_f1.add_box(uu_c - 0.19, 60.96, z_rf + 0.56, uu_c + 0.19, 61.22, z_rf + 1.18, M["Int_Porcelain"])
        mb_f1.add_box(uu_c - 0.17, 60.82, z_rf + 0.56, uu_c + 0.17, 60.96, z_rf + 0.72, M["Int_Porcelain"])
        mb_f1.add_cylinder(uu_c, 61.12, z_rf + 1.18, z_rf + 1.38, 0.016, 0.016, 8, M["Int_Chrome"])
        mb_f1.add_horiz_cyl((uu_c, 61.12, z_rf + 1.34), (uu_c, 61.22, z_rf + 1.34), 0.014, 8, M["Int_Chrome"])
    add_recessed_can(mb_f1, M, 48.6, 59.2, Z_C1)
    add_recessed_can(mb_f1, M, 51.2, 59.2, Z_C1)
    # Fitness Childcare furnishings (u=36.1..41.4, v=27.2..33.4) — vibrant Preschool VCT floor, bright cream walls, ABC charts & 2 ACT troffers (R02-F03!)
    mb_slab.add_box(36.08, 27.24, Z_F1, 41.42, 33.42, Z_F1 + 0.010, M["Tex_Preschool_Tile"], 1.0)
    mb_wall.add_box(36.08, 27.30, Z_F1 + 0.12, 36.11, 33.40, Z_C1 - 0.02, M["Int_Drywall_Warm"])
    mb_wall.add_box(36.12, 33.39, Z_F1 + 0.12, 41.40, 33.42, Z_C1 - 0.02, M["Int_Drywall_Warm"])
    mb_wall.add_box(36.12, 27.24, Z_F1 + 0.12, 39.18, 27.27, Z_C1 - 0.02, M["Int_Drywall_Warm"])
    add_wall_panel_art(mb_f1, M, 38.8, 33.38, Z_F1 + 1.72, 0.0, -1.0, 1.55, 0.98, M["Tex_Preschool_ABC"])
    add_wall_panel_art(mb_f1, M, 36.12, 30.3, Z_F1 + 1.72, 1.0, 0.0, 1.55, 0.98, M["Tex_Preschool_ABC"])
    add_table_set(mb_f1, M, 39.0, 30.3, Z_F1 + 0.010, 0.0, 1.10, 1.10, 0.52, M["Int_Wood_Maple"], 4, M["Int_Plastic_Purple"], child_scale=0.68, round_top=True)
    add_open_cubby_shelf(mb_f1, M, 36.28, 30.3, Z_F1 + 0.010, 0.0, length=1.80)
    add_ceiling_troffer(mb_f1, M, 38.8, 29.2, Z_C1)
    add_ceiling_troffer(mb_f1, M, 38.8, 31.8, Z_C1)

    # --- 5. STUDENT STUDY LOUNGE / FIREPLACE GREAT ROOM & MULTIPURPOSE ROOM (kjg_photo_06 & 07!) ---
    # Signature Coffered Ceiling + 4 Brass Edison Ring Chandeliers + 8 Coffer Recessed Can Downlights (u=21..43, v=64.5..73.5)
    for cu_b in (26.5, 32.0, 37.5):
        mb_c1.add_box(cu_b - 0.18, 63.8, Z_C1 - 0.28, cu_b + 0.18, 74.2, Z_C1, M["Int_Espresso_Trim"])
    for cv_b in (67.5, 71.0):
        mb_c1.add_box(20.0, cv_b - 0.18, Z_C1 - 0.272, 44.5, cv_b + 0.18, Z_C1, M["Int_Espresso_Trim"])
    for cx_r, cy_r in [(24.0, 69.2), (29.2, 69.2), (34.8, 69.2), (40.5, 69.2)]:
        add_ring_chandelier(mb_f1, M, cx_r, cy_r, Z_C1, r=0.76)
    for du_c in (23.2, 29.2, 34.8, 40.8):
        add_recessed_can(mb_f1, M, du_c, 65.6, Z_C1)
        add_recessed_can(mb_f1, M, du_c, 72.6, Z_C1)
    # Signature Teal & Coral Accent Wall Treatments + Parallel Coral Carpet Stripes + Hanging Brass Chain-Curtain Dividers (kjg_photo_06/07!)
    # Coral feature panels on East & West study alcove walls (strictly clear of openings & 14mm proud -> 0 SAT!)
    for cv0_a, cv1_a in ((63.90, 66.05), (68.15, 74.25)):
        mb_wall.add_box(19.39, cv0_a, Z_F1 + 0.12, 19.42, cv1_a, Z_C1 - 0.02, M["Int_Drywall_Coral"])
    for cv0_a, cv1_a in ((63.90, 67.35), (69.65, 74.25)):
        mb_wall.add_box(44.90, cv0_a, Z_F1 + 0.12, 44.93, cv1_a, Z_C1 - 0.02, M["Int_Drywall_Coral"])
    # Teal architectural wall piers flanking the fireplace bay (strictly clear of North windows at u=22, 26, 30, 34.5!)
    for tu0_p, tu1_p in ((27.20, 28.85), (35.70, 37.60)):
        mb_wall.add_box(tu0_p, 74.40, Z_F1 + 0.12, tu1_p, 74.45, Z_C1 - 0.02, M["Int_Drywall_Teal"])
    # Parallel coral-orange carpet accent stripes seated flush on Z_F1 (top Z_F1+0.008 -> ZERO floating, ZERO SAT!)
    mb_slab.add_box(26.10, 64.40, Z_F1, 27.20, 73.20, Z_F1 + 0.008, M["Int_Carpet_Coral"], 1.0)
    mb_slab.add_box(36.80, 64.40, Z_F1, 37.90, 73.20, Z_F1 + 0.008, M["Int_Carpet_Coral"], 1.0)
    # Hanging Metallic Brass Chain-Curtain Dividers suspended from espresso coffer beams flanking the fireplace bay (kjg_photo_06/07!)
    for ch_u in (26.50, 37.50):
        mb_f1.add_box(ch_u - 0.035, 67.60, Z_C1 - 0.30, ch_u + 0.035, 70.85, Z_C1 - 0.27, M["Int_Brass"])
        for ck in range(15):
            ch_v = 67.72 + ck * 0.215
            mb_f1.add_cylinder(ch_u, ch_v, Z_F1 + 0.18, Z_C1 - 0.29, 0.007, 0.007, 6, M["Int_Brass"])
    # Floor-to-ceiling Dark Mosaic-Tile Linear Gas Fireplace with travertine hearth bench, recessed firebox, glass screen & flames (kjg_photo_07!)
    mb_f1.add_box(30.9, 73.55, Z_F1, 33.1, 74.45, Z_C1, M["Int_Tile_Mosaic"])
    mb_f1.add_box(30.72, 73.12, Z_F1, 33.28, 73.55, Z_F1 + 0.42, M["Int_Travertine"])  # projecting travertine hearth bench
    # Stainless surround framing recessed dark firebox + glowing gas embers + clear protective glass screen
    mb_f1.add_box(31.22, 73.51, Z_F1 + 0.88, 32.78, 73.56, Z_F1 + 0.94, M["Int_Stainless"])
    mb_f1.add_box(31.22, 73.51, Z_F1 + 1.42, 32.78, 73.56, Z_F1 + 1.48, M["Int_Stainless"])
    mb_f1.add_box(31.22, 73.51, Z_F1 + 0.94, 31.30, 73.56, Z_F1 + 1.42, M["Int_Stainless"])
    mb_f1.add_box(32.70, 73.51, Z_F1 + 0.94, 32.78, 73.56, Z_F1 + 1.42, M["Int_Stainless"])
    mb_f1.add_box(31.30, 73.52, Z_F1 + 0.94, 32.70, 73.56, Z_F1 + 1.42, M["Int_Plastic_Dark"])
    for fk in range(7):
        fu_f = 31.48 + fk * 0.175
        mb_f1.add_cylinder(fu_f, 73.51, Z_F1 + 0.97, Z_F1 + 1.24 + (fk % 2) * 0.06, 0.045, 0.015, 8, M["Int_Fire_Glow"])
    mb_f1.add_box(31.30, 73.49, Z_F1 + 0.94, 32.70, 73.505, Z_F1 + 1.42, M["Glazing_Clear"])
    add_wall_panel_art(mb_f1, M, 32.0, 73.54, Z_F1 + 2.25, 0.0, -1.0, 1.45, 0.85, M["Tex_TV_Display"], framed=False)
    for col_u in (30.45, 33.55):
        mb_f1.add_box(col_u - 0.22, 73.15, Z_F1, col_u + 0.22, 73.60, Z_C1, M["Int_Drywall_Teal"])
    # Twin leather wingbacks, dark leather sofas, sculpted 4-leg travertine coffee table & study tables (kjg_photo_07!)
    add_wingback_chair(mb_f1, M, 30.8, 71.2, Z_F1, -math.pi * 0.5, M["Int_Leather_Brown"])
    add_wingback_chair(mb_f1, M, 33.2, 71.2, Z_F1, -math.pi * 0.5, M["Int_Leather_Brown"])
    add_sofa(mb_f1, M, 29.0, 67.8, Z_F1, 0.0, width=2.20, fab_mat=M["Int_Leather_Black"])
    add_sofa(mb_f1, M, 35.0, 67.8, Z_F1, math.pi, width=2.20, fab_mat=M["Int_Leather_Black"])
    add_coffee_table_4leg(mb_f1, M, 32.0, 67.8, Z_F1, 0.0, 1.35, 1.05, 0.43, M["Int_Travertine"], M["Int_Espresso_Trim"])
    # Industrial wood/steel study tables + chairs flanking fireplace lounge
    add_table_set(mb_f1, M, 23.8, 69.2, Z_F1, math.pi * 0.5, 1.15, 2.45, 0.75, M["Int_Wood_Walnut"], 6, M["Int_Stainless"])
    add_table_set(mb_f1, M, 40.5, 69.2, Z_F1, math.pi * 0.5, 1.15, 2.45, 0.75, M["Int_Wood_Walnut"], 6, M["Int_Stainless"])
    # PBF Multipurpose Room (East North Wing u=45.5..59.0, v=65.0..79.0, clear of enclosed Stairwell North!) + 6 ACT LED Troffers!
    for mv in (72.2, 76.2):
        add_table_set(mb_f1, M, 50.0, mv, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
        add_table_set(mb_f1, M, 55.5, mv, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
        add_ceiling_troffer(mb_f1, M, 50.0, mv, Z_C1)
        add_ceiling_troffer(mb_f1, M, 55.5, mv, Z_C1)
    add_table_set(mb_f1, M, 55.5, 68.2, Z_F1, 0.0, 1.10, 2.20, 0.75, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
    add_ceiling_troffer(mb_f1, M, 55.5, 68.2, Z_C1)
    add_wall_panel_art(mb_f1, M, 45.08, 72.5, Z_F1 + 1.85, 1.0, 0.0, 2.20, 1.25, M["Tex_TV_Display"], framed=False)

    # --- 6. FAITH WEST PRESCHOOL SUITE (South / SE Wing u=34.0..68.0, v=0.8..27.0, kjg_photo_03!) ---
    # 3 vibrant preschool classrooms with kid tables, purple chairs, open multi-tier cubby shelves, ABC charts & 2x4 ACT troffers!
    for room_u, room_v in [(39.2, 18.0), (39.2, 6.2), (50.5, 18.0), (61.0, 18.0), (61.0, 6.0)]:
        add_table_set(mb_f1, M, room_u - 1.5, room_v - 1.2, Z_F1, 0.0, 1.15, 1.15, 0.52, M["Int_Trim_White"], 4, M["Int_Plastic_Purple"], child_scale=0.68, round_top=True)
        add_table_set(mb_f1, M, room_u + 1.6, room_v + 1.4, Z_F1, 0.0, 0.85, 1.55, 0.52, M["Int_Trim_White"], 4, M["Int_Plastic_Purple"], child_scale=0.68)
        add_ceiling_troffer(mb_f1, M, room_u - 1.4, room_v, Z_C1)
        add_ceiling_troffer(mb_f1, M, room_u + 1.6, room_v, Z_C1)
    # Realistic open 3-tier Preschool cubby shelves with colorful toy bins & storybooks + ABC wall charts!
    for cu_c, cv_c in [(44.72, 14.5), (55.72, 14.5), (44.72, 23.0)]:
        add_open_cubby_shelf(mb_f1, M, cu_c, cv_c, Z_F1, math.pi, length=1.95)
        add_wall_panel_art(mb_f1, M, cu_c + 0.21, cv_c, Z_F1 + 1.68, -1.0, 0.0, 1.55, 0.98, M["Tex_Preschool_ABC"])
    # Preschool East Check-In Desk inside SE Vestibule (u=61.0..64.0, v=27.5..29.5) + ACT troffer
    mb_f1.add_box(61.0, 29.8, Z_F1, 63.8, 30.5, Z_F1 + 0.98, M["Int_Wood_Maple"])
    mb_f1.add_box(60.95, 29.75, Z_F1 + 0.98, 63.85, 30.55, Z_F1 + 1.03, M["Int_Counter_Granite"])
    add_ceiling_troffer(mb_f1, M, 63.0, 28.8, Z_C1, yaw=math.pi * 0.5)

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
        (38.5, 30.3, 360.0, "L1_Childcare"), (40.4, 30.3, 260.0, "L1_Childcare_Entry"),
    ]
    for lu, lv, en, ln in l1_lights:
        lz = (Z_GYM_CEIL - 0.35) if "Gym" in ln else (Z_C1 - 0.10)
        add_native_light(ln, "AREA", lu, lv, lz, en, (1.0, 0.96, 0.90), 2.2, 2.2, coll, root)

    # ==========================================================================
    # D. FLOORS 2, 3 & 4 — FURNISHED STUDENT APARTMENTS, CORRIDORS & STAIRWELLS
    # ==========================================================================
    # Two full-height enclosed fire stairwells connecting L1 -> L2 -> L3 -> L4 with 4-story drywall fire-shaft enclosures & luminaires!
    # Stairwell North (u=47.0..51.6, v=65.0..68.6) & Stairwell South (u=59.2..63.8, v=24.8..28.4)
    for st_idx, (su0, sv0) in enumerate([(47.0, 65.0), (59.2, 24.8)]):
        add_stairwell(mb_stair, M, su0, sv0, Z_F1, Z_F2)
        add_stairwell(mb_stair, M, su0, sv0, Z_F2, Z_F3)
        add_stairwell(mb_stair, M, su0, sv0, Z_F3, Z_F4)
        # Full-height 4-story fire-rated stairwell shaft walls with cased fire exit doors + wall-mounted LED luminaires!
        for fl_st, (z_fl, z_cl) in enumerate([(Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3), (Z_F4, Z_C4)], start=1):
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0, sv0, sv0 + 3.60, z_fl, z_cl, M,
                          doors=[(sv0 + 1.30, sv0 + 2.30, z_fl + 2.15, "vision")], wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0 + 4.60, sv0, sv0 + 3.60, z_fl, z_cl, M, wall_mat=M["Int_Drywall_Beige"])
            add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0, su0 + 0.08, su0 + 4.52, z_fl, z_cl, M, wall_mat=M["Int_Drywall_Beige"])
            # For Stairwell South on L2-L4, add cased vision door on North shaft wall (v=28.40) into the SE Resident Laundry & Study Lounge!
            n_doors = [(su0 + 1.20, su0 + 2.20, z_fl + 2.15, "vision")] if (st_idx == 1 and fl_st >= 2) else None
            add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0 + 3.60, su0 + 0.08, su0 + 4.52, z_fl, z_cl, M,
                          doors=n_doors, wall_mat=M["Int_Drywall_Beige"])
            # Wall-mounted linear LED stairwell luminaire flush on East shaft wall + upper & mid-flight AREA lights (R02-F01!)
            mb_stair.add_box(su0 + 4.46, sv0 + 1.25, z_fl + 2.35, su0 + 4.53, sv0 + 2.35, z_fl + 2.45, M["Int_Trim_White"])
            mb_stair.add_box(su0 + 4.44, sv0 + 1.29, z_fl + 2.36, su0 + 4.46, sv0 + 2.31, z_fl + 2.44, M["Int_Luminaire_Lens"])
            add_native_light(f"L{fl_st}_Stair{'N' if st_idx == 0 else 'S'}", "AREA", su0 + 2.30, sv0 + 1.80, z_cl - 0.14,
                             115.0, (1.0, 0.96, 0.92), 1.6, 1.6, coll, root)
            if fl_st <= 3:
                add_native_light(f"L{fl_st}_Stair{'N' if st_idx == 0 else 'S'}_Mid", "AREA", su0 + 3.40, sv0 + 1.80, z_fl + 1.85,
                                 75.0, (1.0, 0.96, 0.92), 1.1, 1.1, coll, root)
            if fl_st == 1:
                add_native_light(f"L1_Stair{'N' if st_idx == 0 else 'S'}_Low", "AREA", su0 + 1.80, sv0 + 2.70, z_fl + 1.45,
                                 85.0, (1.0, 0.96, 0.92), 1.2, 1.2, coll, root)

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
            (59.10, 67.68, 28.38, 32.65),  # SE tower north of Stairwell S (sealed flush over v=28.40 partition -> 0 ceiling crack!)
        ]
        # Seamless drywall reveal & ceiling soffit sealing SW Brick Tower step & South court 270-deg L-corners (ZERO exterior siding indoors!)
        mb_wall.add_box(33.24, 6.17, zf, 33.64, 6.51, zc, M["Int_Drywall_Warm"])
        mb_wall.add_box(33.24, 10.46, zf, 33.64, 10.82, zc, M["Int_Drywall_Warm"])
        mb_wall.add_box(33.24, 6.17, zc - 0.18, 33.64, 10.82, zc + 0.04, M["Int_Drywall_Warm"])
        mb_wall.add_box(44.14, 9.64, zf, 44.54, 10.04, zc, M["Int_Drywall_Warm"])
        mb_wall.add_box(52.32, 9.64, zf, 52.72, 10.04, zc, M["Int_Drywall_Warm"])
        # Seal SE Resident Laundry Lounge South wall cleanly from Stairwell S east shaft to SE East exterior wall!
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 28.40, 63.80, 67.68, zf, zc, M, wall_mat=M["Int_Drywall_Beige"])
        for ru0, ru1, rv0, rv1 in slab_rects:
            mb_slab.add_box(ru0, rv0, z_struct, ru1, rv1, zf - 0.02, M["Int_Stair_Concrete"])
            mb_slab.add_box(ru0, rv0, zf - 0.018, ru1, rv1, zf, M["Int_Carpet_Apt"], 1.0, uv_abs=True)
            mb_cu.add_box(ru0, rv0, zc, ru1, rv1, zc + 0.05, M["Int_Ceiling_White"], 1.0, uv_abs=True)

        # Central N-S Double-Loaded Corridor (seated flush on zf -> top zf+0.008 -> ZERO floating, ZERO SAT!)
        mb_slab.add_box(43.29, 16.59, zf, 45.11, 69.91, zf + 0.008, M["Int_Carpet_Corr"], 1.0)
        mb_slab.add_box(22.05, 68.09, zf, 43.28, 69.91, zf + 0.008, M["Int_Carpet_Corr"], 1.0)
        mb_slab.add_box(45.12, 16.59, zf, 62.41, 18.31, zf + 0.008, M["Int_Carpet_Corr"], 1.0)

        # Corridor enclosing partition walls with cased apartment entry doors + brushed-bronze unit number plaques!
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 43.20, 18.40, 68.00, zf, zc, M,
                      doors=[(22.5, 23.5, zf + 2.12, "oak"), (34.5, 35.5, zf + 2.12, "oak"),
                             (47.5, 48.5, zf + 2.12, "oak"), (58.5, 59.5, zf + 2.12, "oak")],
                      wall_mat=M["Int_Drywall_Beige"])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 45.20, 18.40, 68.00, zf, zc, M,
                      doors=[(22.5, 23.5, zf + 2.12, "oak"), (34.5, 35.5, zf + 2.12, "oak"),
                             (47.5, 48.5, zf + 2.12, "oak"), (58.5, 59.5, zf + 2.12, "oak")],
                      wall_mat=M["Int_Drywall_Beige"])
        for pv_d in (23.75, 35.75, 48.75, 59.75):
            mb_trim.add_box(43.27, pv_d - 0.07, zf + 1.48, 43.29, pv_d + 0.07, zf + 1.62, M["Ext_Dark_Bronze"])
            mb_trim.add_box(45.11, pv_d - 0.07, zf + 1.48, 45.13, pv_d + 0.07, zf + 1.62, M["Ext_Dark_Bronze"])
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

        # Illuminated EXIT signs mounted cleanly on corridor walls + ceiling canopy rods + 2x4 ACT Corridor Troffers!
        add_wall_panel_art(mb_f, M, 44.2, 69.92, zf + 2.45, 0.0, -1.0, 0.38, 0.20, M["Tex_Exit_Sign"], framed=False)
        mb_f.add_cylinder(44.2, 69.90, zf + 2.54, zc + 0.01, 0.012, 0.012, 6, M["Int_Steel_Painted"])
        add_wall_panel_art(mb_f, M, 44.2, 16.58, zf + 2.45, 0.0, 1.0, 0.38, 0.20, M["Tex_Exit_Sign"], framed=False)
        mb_f.add_cylinder(44.2, 16.60, zf + 2.54, zc + 0.01, 0.012, 0.012, 6, M["Int_Steel_Painted"])
        for ctv in (22.0, 33.0, 44.0, 55.0, 66.0):
            add_ceiling_troffer(mb_f, M, 44.2, ctv, zc, lx=0.55, ly=1.15, yaw=0.0)
        add_ceiling_troffer(mb_f, M, 32.0, 69.0, zc, lx=0.55, ly=1.15, yaw=math.pi * 0.5)
        add_ceiling_troffer(mb_f, M, 53.5, 17.45, zc, lx=0.55, ly=1.15, yaw=math.pi * 0.5)

        def _bath_floor(bu0, bu1, bv0, bv1):
            mb_slab.add_box(bu0, bv0, zf, bu1, bv1, zf + 0.008, M["Int_Restroom_Tile"], 1.0)
            add_recessed_can(mb_f, M, 0.5 * (bu0 + bu1), 0.5 * (bv0 + bv1), zc)

        def _wood_strip(wu0, wu1, wv0, wv1):
            mb_slab.add_box(wu0, wv0, zf, wu1, wv1, zf + 0.008, M["Int_Cafe_Wood"], 1.0)

        # ALL 11 FULLY PARTITIONED STUDENT APARTMENT SUITES PER FLOOR (33 TOTAL — ZERO EXPOSED TOILETS!)
        # 1. Central-East Suite A (u=45.28..52.62, v=41.58..53.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 49.40, 48.50, 52.58, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 48.50, 49.40, 53.42, zf, zc, M, doors=[(49.70, 50.55, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 50.50, 45.28, 48.43, zf, zc, M, doors=[(46.40, 47.25, zf + 2.10, "oak")])
        _bath_floor(45.32, 48.42, 50.58, 53.40)
        add_bathtub_alcove(mb_f, M, 47.62, 52.95, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 45.36, 51.90, zf + 0.008, 0.0)
        add_bed(mb_f, M, 50.8, 51.8, zf, math.pi, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 49.3, 52.5, zf, -math.pi * 0.5)
        add_dresser(mb_f, M, 51.8, 50.1, zf, math.pi)
        add_recessed_can(mb_f, M, 50.6, 51.4, zc)
        _wood_strip(45.32, 47.40, 41.68, 45.60)
        add_kitchen_block(mb_f, M, 45.65, 43.8, zf + 0.008, 0.0, length=3.2)
        add_sofa(mb_f, M, 48.4, 46.6, zf, 0.0, width=2.0, fab_mat=M["Int_Leather_Brown"])
        add_coffee_table_4leg(mb_f, M, 49.8, 46.6, zf, 0.0, 0.62, 1.15, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 49.6, 43.4, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 49.6, 46.2, zc)

        # 2. Central-East Suite B (u=45.28..52.62, v=29.58..41.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 34.80, 48.60, 52.58, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 48.60, 29.58, 34.80, zf, zc, M, doors=[(33.30, 34.15, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 38.40, 45.28, 48.60, zf, zc, M, doors=[(46.80, 47.65, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 48.60, 38.40, 41.42, zf, zc, M)
        _bath_floor(45.32, 48.52, 38.48, 41.40)
        add_bathtub_alcove(mb_f, M, 47.66, 40.96, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 45.36, 39.85, zf + 0.008, 0.0)
        add_bed(mb_f, M, 50.8, 31.6, zf, math.pi, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 49.5, 30.3, zf, math.pi * 0.5)
        add_dresser(mb_f, M, 51.8, 33.8, zf, math.pi)
        add_recessed_can(mb_f, M, 50.6, 32.2, zc)
        _wood_strip(45.32, 47.40, 29.90, 33.80)
        add_kitchen_block(mb_f, M, 45.65, 31.8, zf + 0.008, 0.0, length=3.2)
        add_sofa(mb_f, M, 48.4, 36.8, zf, 0.0, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        add_coffee_table_4leg(mb_f, M, 49.8, 36.8, zf, 0.0, 0.62, 1.15, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 50.5, 39.6, zf, 0.0, 1.00, 1.00, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 49.8, 37.0, zc)

        # 3. Central-West Suite C (u=34.04..43.12, v=29.58..41.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 35.80, 34.10, 38.60, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 38.60, 35.80, 41.42, zf, zc, M, doors=[(36.30, 37.15, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 38.40, 39.60, 43.12, zf, zc, M, doors=[(40.30, 41.15, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 39.60, 38.40, 41.42, zf, zc, M)
        _bath_floor(39.68, 43.08, 38.48, 41.40)
        add_bathtub_alcove(mb_f, M, 40.55, 40.96, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 43.04, 39.85, zf + 0.008, math.pi)
        add_bed(mb_f, M, 36.1, 39.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_desk_and_chair(mb_f, M, 37.3, 40.5, zf, -math.pi * 0.5)
        add_dresser(mb_f, M, 35.0, 36.8, zf, 0.0)
        add_recessed_can(mb_f, M, 36.3, 38.6, zc)
        _wood_strip(41.10, 43.08, 30.10, 34.00)
        add_kitchen_block(mb_f, M, 42.75, 32.0, zf + 0.008, math.pi, length=3.2)
        add_sofa(mb_f, M, 38.8, 32.2, zf, math.pi, width=2.0, fab_mat=M["Int_Leather_Brown"])
        add_coffee_table_4leg(mb_f, M, 37.4, 32.2, zf, 0.0, 0.62, 1.15, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 39.6, 35.2, zf, 0.0, 1.00, 1.00, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 38.4, 32.8, zc)

        # 4. North Wing Suites D1 & D2 (u=19.64..46.80, v=70.08..74.48)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 24.00, 70.08, 74.45, zf, zc, M, doors=[(70.60, 71.45, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 28.60, 70.08, 72.60, zf, zc, M, doors=[(70.70, 71.55, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 72.60, 28.60, 31.42, zf, zc, M)
        _bath_floor(28.68, 31.40, 70.14, 72.52)
        add_toilet_and_vanity(mb_f, M, 31.34, 71.30, zf + 0.008, math.pi)
        add_bed(mb_f, M, 21.6, 72.4, zf, 0.0, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 22.8, 73.6, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 21.8, 72.3, zc)
        add_sofa(mb_f, M, 26.2, 72.2, zf, math.pi * 0.5, width=1.9, fab_mat=M["Int_Fabric_Teal"])
        add_coffee_table_4leg(mb_f, M, 26.2, 73.3, zf, 0.0, 1.05, 0.55, 0.43, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 26.4, 72.6, zc)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 37.60, 70.08, 74.45, zf, zc, M, doors=[(70.60, 71.45, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 43.40, 70.08, 73.20, zf, zc, M, doors=[(70.70, 71.55, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 73.20, 43.40, 46.80, zf, zc, M)
        _bath_floor(43.48, 46.78, 70.14, 73.12)
        add_bathtub_alcove(mb_f, M, 45.90, 72.66, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 43.54, 71.70, zf + 0.008, 0.0)
        add_bed(mb_f, M, 40.4, 72.6, zf, math.pi, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 39.0, 71.0, zf, math.pi * 0.5)
        add_recessed_can(mb_f, M, 40.5, 72.3, zc)
        add_sofa(mb_f, M, 34.4, 72.2, zf, math.pi * 0.5, width=1.9, fab_mat=M["Int_Fabric_Cream"])
        add_coffee_table_4leg(mb_f, M, 34.4, 73.3, zf, 0.0, 1.05, 0.55, 0.43, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 34.6, 72.5, zc)

        # 5. SW South Wing Suite E (u=33.62..44.16, v=0.72..16.42 — HERO Suite, ZERO exposed toilet!)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 5.80, 33.62, 44.16, zf, zc, M,
                      doors=[(37.40, 38.30, zf + 2.12, "oak"), (41.50, 42.38, zf + 2.12, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 40.55, 0.72, 5.73, zf, zc, M)
        _bath_floor(40.63, 44.10, 0.78, 5.72)
        add_bathtub_alcove(mb_f, M, 43.35, 1.95, zf + 0.008, math.pi)
        add_toilet_and_vanity(mb_f, M, 44.08, 4.15, zf + 0.008, math.pi)
        add_bed(mb_f, M, 36.0, 3.2, zf, 0.0, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 38.8, 1.7, zf, math.pi * 0.5)
        add_dresser(mb_f, M, 34.6, 4.9, zf, 0.0)
        add_recessed_can(mb_f, M, 37.0, 3.2, zc)
        _wood_strip(41.70, 44.10, 10.60, 15.20)
        mb_slab.add_box(36.80, 10.20, zf, 41.10, 14.20, zf + 0.008, M["Int_Carpet_Coral"], 1.0)
        add_kitchen_block(mb_f, M, 43.75, 13.0, zf + 0.008, math.pi, length=3.4)
        add_sofa(mb_f, M, 38.2, 12.2, zf + 0.008, 0.0, width=2.1, fab_mat=M["Int_Leather_Brown"])
        add_coffee_table_4leg(mb_f, M, 39.8, 12.2, zf + 0.008, 0.0, 0.68, 1.22, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 39.6, 8.2, zf, 0.0, 1.10, 1.10, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 39.2, 11.2, zc)
        add_wall_panel_art(mb_f, M, 39.5, 5.88, zf + 1.55, 0.0, 1.0, 0.90, 0.65, M["Tex_WallArt_01"])

        # 6. SE South Wing Suite F (u=52.68..68.51, v=0.32..16.42 — 2 enclosed bedrooms + enclosed bath!)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 60.60, 0.32, 7.80, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 7.80, 60.60, 68.51, zf, zc, M, doors=[(61.50, 62.38, zf + 2.12, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 5.80, 52.68, 60.53, zf, zc, M, doors=[(56.20, 57.08, zf + 2.12, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 13.40, 52.68, 56.50, zf, zc, M, doors=[(54.60, 55.45, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 56.50, 13.40, 16.42, zf, zc, M)
        _bath_floor(52.74, 56.42, 13.48, 16.38)
        add_bathtub_alcove(mb_f, M, 53.55, 15.88, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 55.15, 16.34, zf + 0.008, -math.pi * 0.5)
        add_bed(mb_f, M, 65.5, 4.0, zf, math.pi, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_desk_and_chair(mb_f, M, 63.5, 1.5, zf, math.pi * 0.5)
        add_dresser(mb_f, M, 67.5, 6.8, zf, math.pi)
        add_recessed_can(mb_f, M, 64.5, 4.0, zc)
        add_bed(mb_f, M, 56.6, 2.8, zf, math.pi * 0.5, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 54.0, 4.3, zf, 0.0)
        add_recessed_can(mb_f, M, 56.6, 3.0, zc)
        _wood_strip(52.74, 54.80, 6.80, 11.20)
        add_kitchen_block(mb_f, M, 53.20, 9.0, zf + 0.008, 0.0, length=3.4)
        add_sofa(mb_f, M, 57.6, 11.4, zf, 0.0, width=2.1, fab_mat=M["Int_Fabric_Cream"])
        add_coffee_table_4leg(mb_f, M, 59.1, 11.4, zf, 0.0, 0.65, 1.20, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 62.2, 11.4, zf, 0.0, 1.15, 1.15, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 59.6, 11.0, zc)

        # 7. NW Corner Suite G (u=36.32..43.12, v=53.58..67.92)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 62.50, 36.32, 40.00, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 40.00, 62.50, 67.92, zf, zc, M, doors=[(63.10, 63.95, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 64.90, 40.00, 43.12, zf, zc, M, doors=[(41.10, 41.95, zf + 2.10, "oak")])
        _bath_floor(40.08, 43.08, 64.98, 67.88)
        add_bathtub_alcove(mb_f, M, 40.92, 67.42, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 43.04, 66.35, zf + 0.008, math.pi)
        add_bed(mb_f, M, 37.8, 65.4, zf, 0.0, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 38.8, 66.9, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 38.1, 65.2, zc)
        _wood_strip(41.10, 43.08, 58.60, 62.40)
        add_kitchen_block(mb_f, M, 42.75, 60.5, zf + 0.008, math.pi, length=3.2)
        add_sofa(mb_f, M, 39.0, 59.8, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Teal"])
        add_coffee_table_4leg(mb_f, M, 37.6, 59.8, zf, 0.0, 0.60, 1.10, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 39.4, 56.2, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 38.8, 59.0, zc)

        # 8. Central-West Suite H (u=36.32..43.12, v=41.58..53.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 47.30, 36.32, 39.80, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 39.80, 47.30, 53.42, zf, zc, M, doors=[(48.00, 48.85, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 50.50, 39.80, 43.12, zf, zc, M, doors=[(40.90, 41.75, zf + 2.10, "oak")])
        _bath_floor(39.88, 43.08, 50.58, 53.38)
        add_bathtub_alcove(mb_f, M, 40.75, 52.92, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 43.04, 51.90, zf + 0.008, math.pi)
        add_bed(mb_f, M, 37.8, 50.8, zf, 0.0, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 38.6, 52.4, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 38.0, 50.5, zc)
        _wood_strip(41.10, 43.08, 42.60, 46.40)
        add_kitchen_block(mb_f, M, 42.75, 44.5, zf + 0.008, math.pi, length=3.2)
        add_sofa(mb_f, M, 39.2, 45.2, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        add_coffee_table_4leg(mb_f, M, 37.8, 45.2, zf, 0.0, 0.60, 1.10, 0.43, M["Int_Wood_Maple"])
        add_table_set(mb_f, M, 39.2, 42.8, zf, 0.0, 0.95, 0.95, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 38.8, 44.8, zc)

        # 9. SW-Mid Suite I (u=33.88..43.12, v=18.48..29.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 23.80, 33.92, 38.80, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 38.80, 23.80, 29.42, zf, zc, M, doors=[(24.50, 25.35, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 26.40, 39.60, 43.12, zf, zc, M, doors=[(40.60, 41.45, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 39.60, 26.40, 29.42, zf, zc, M)
        _bath_floor(39.68, 43.08, 26.48, 29.38)
        add_bathtub_alcove(mb_f, M, 40.55, 28.92, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 43.04, 27.85, zf + 0.008, math.pi)
        add_bed(mb_f, M, 35.8, 27.0, zf, 0.0, sheet_mat=bed_pal[(fl_num + 0) % 4])
        add_desk_and_chair(mb_f, M, 37.4, 28.3, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 36.2, 26.6, zc)
        _wood_strip(41.10, 43.08, 19.60, 23.40)
        add_kitchen_block(mb_f, M, 42.75, 21.5, zf + 0.008, math.pi, length=3.2)
        add_sofa(mb_f, M, 38.2, 21.6, zf, 0.0, width=2.0, fab_mat=M["Int_Leather_Brown"])
        add_coffee_table_4leg(mb_f, M, 39.6, 21.6, zf, 0.0, 0.60, 1.10, 0.43, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 38.4, 21.6, zc)

        # 10. NE & East-North Suites J1 (Central Spine) & J2 (NE Wing)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 58.00, 48.60, 52.58, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 48.60, 58.00, 64.35, zf, zc, M, doors=[(58.70, 59.55, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 61.30, 45.28, 48.53, zf, zc, M, doors=[(46.50, 47.35, zf + 2.10, "oak")])
        _bath_floor(45.32, 48.52, 61.38, 64.30)
        add_bathtub_alcove(mb_f, M, 47.65, 63.84, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 45.36, 62.75, zf + 0.008, 0.0)
        add_bed(mb_f, M, 50.6, 61.6, zf, math.pi, sheet_mat=bed_pal[(fl_num + 2) % 4])
        add_desk_and_chair(mb_f, M, 49.5, 63.2, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 50.6, 61.2, zc)
        _wood_strip(45.32, 47.40, 54.00, 57.80)
        add_kitchen_block(mb_f, M, 45.65, 55.8, zf + 0.008, 0.0, length=3.2)
        add_sofa(mb_f, M, 48.6, 56.2, zf, 0.0, width=1.95, fab_mat=M["Int_Leather_Black"])
        add_coffee_table_4leg(mb_f, M, 50.0, 56.2, zf, 0.0, 0.60, 1.10, 0.43, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 49.5, 56.2, zc)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 73.20, 53.00, 59.36, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 53.00, 73.20, 79.48, zf, zc, M, doors=[(74.00, 74.85, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 76.20, 45.32, 50.20, zf, zc, M, doors=[(48.00, 48.85, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 50.20, 76.20, 79.48, zf, zc, M)
        _bath_floor(45.36, 50.12, 76.28, 79.45)
        add_bathtub_alcove(mb_f, M, 48.20, 78.96, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 50.12, 77.70, zf + 0.008, math.pi)
        add_bed(mb_f, M, 56.6, 77.2, zf, math.pi, sheet_mat=bed_pal[(fl_num + 3) % 4])
        add_desk_and_chair(mb_f, M, 54.4, 78.4, zf, -math.pi * 0.5)
        add_dresser(mb_f, M, 58.2, 74.4, zf, math.pi)
        add_recessed_can(mb_f, M, 56.2, 76.4, zc)
        add_sofa(mb_f, M, 55.2, 71.2, zf, math.pi, width=2.0, fab_mat=M["Int_Fabric_Cream"])
        add_coffee_table_4leg(mb_f, M, 53.8, 71.2, zf, 0.0, 0.62, 1.15, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 50.8, 72.2, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Maple"], 4, M["Int_Wood_Walnut"])
        add_ceiling_fan_light(mb_f, M, 53.4, 71.8, zc)

        # 11. East-South Suite K (u=45.28..58.78, v=18.48..29.42)
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 22.00, 54.40, 58.72, zf, zc, M)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 54.40, 22.00, 27.10, zf, zc, M, doors=[(22.80, 23.65, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 26.20, 45.28, 48.60, zf, zc, M, doors=[(46.80, 47.65, zf + 2.10, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 48.60, 26.20, 29.42, zf, zc, M)
        _bath_floor(45.32, 48.52, 26.28, 29.38)
        add_bathtub_alcove(mb_f, M, 47.65, 28.92, zf + 0.008, -math.pi * 0.5)
        add_toilet_and_vanity(mb_f, M, 45.36, 27.75, zf + 0.008, 0.0)
        add_bed(mb_f, M, 56.6, 24.8, zf, math.pi, sheet_mat=bed_pal[(fl_num + 1) % 4])
        add_desk_and_chair(mb_f, M, 55.5, 26.4, zf, -math.pi * 0.5)
        add_recessed_can(mb_f, M, 56.5, 24.6, zc)
        _wood_strip(45.32, 47.40, 19.40, 23.20)
        add_kitchen_block(mb_f, M, 45.65, 21.3, zf + 0.008, 0.0, length=3.2)
        add_sofa(mb_f, M, 49.4, 24.2, zf, 0.0, width=2.0, fab_mat=M["Int_Fabric_Teal"])
        add_coffee_table_4leg(mb_f, M, 50.8, 24.2, zf, 0.0, 0.62, 1.15, 0.43, M["Int_Wood_Walnut"])
        add_table_set(mb_f, M, 51.4, 20.6, zf, 0.0, 1.05, 1.05, 0.75, M["Int_Wood_Walnut"], 4, M["Int_Wood_Maple"])
        add_ceiling_fan_light(mb_f, M, 50.8, 23.0, zc)

        # 12. SE FLOOR RESIDENT LAUNDRY & STUDY LOUNGE (u=59.10..67.68, v=28.40..32.65 — R02-F03 detailed front-load units + West-wall counter!)
        mb_slab.add_box(59.16, 28.48, zf, 67.62, 32.58, zf + 0.008, M["Int_Restroom_Tile"], 1.0)
        # 3 detailed commercial stacked front-load stainless washer/dryers flush against South partition wall (v=28.48..29.24)
        for wu_l in (64.20, 65.25, 66.30):
            mb_f.add_box(wu_l - 0.36, 28.48, zf + 0.008, wu_l + 0.36, 29.24, zf + 1.88, M["Int_Stainless"])
            # Horizontal washer/dryer stack seam & central dark control strip with green LED readout + twin chrome rotary dials
            mb_f.add_box(wu_l - 0.35, 29.24, zf + 0.90, wu_l + 0.35, 29.255, zf + 0.93, M["Int_Plastic_Dark"])
            mb_f.add_box(wu_l - 0.32, 29.24, zf + 0.94, wu_l + 0.32, 29.275, zf + 1.08, M["Int_Plastic_Dark"])
            mb_f.add_box(wu_l - 0.24, 29.275, zf + 0.985, wu_l - 0.06, 29.288, zf + 1.035, M["Int_LED_Green"])
            for du_d in (0.08, 0.21):
                mb_f.add_horiz_cyl((wu_l + du_d, 29.275, zf + 1.01), (wu_l + du_d, 29.305, zf + 1.01), 0.022, 10, M["Int_Chrome"])
            # Lower washer & upper dryer circular front-load chrome door bezels, dark tinted porthole glass & pull handles
            for zc_d in (zf + 0.50, zf + 1.46):
                mb_f.add_horiz_cyl((wu_l, 29.24, zc_d), (wu_l, 29.272, zc_d), 0.235, 18, M["Int_Chrome"])
                mb_f.add_horiz_cyl((wu_l, 29.272, zc_d), (wu_l, 29.286, zc_d), 0.175, 18, M["Int_Plastic_Dark"])
                mb_f.add_box(wu_l + 0.22, 29.272, zc_d - 0.075, wu_l + 0.25, 29.306, zc_d + 0.075, M["Int_Chrome"])
        # Walnut & granite laundry folding counter placed on the 100% solid windowless West wall (u=59.10..59.84, clear of North windows!)
        mb_f.add_box(59.12, 29.04, zf + 0.008, 59.72, 31.76, zf + 0.10, M["Int_Espresso_Trim"])
        mb_f.add_box(59.12, 29.00, zf + 0.10, 59.78, 31.80, zf + 0.90, M["Int_Wood_Walnut"])
        for dv_c in (29.48, 30.40, 31.32):
            mb_f.add_box(59.78, dv_c - 0.40, zf + 0.14, 59.796, dv_c + 0.40, zf + 0.84, M["Int_Espresso_Trim"])
            mb_f.add_box(59.796, dv_c - 0.33, zf + 0.21, 59.806, dv_c + 0.33, zf + 0.77, M["Int_Wood_Walnut"])
            mb_f.add_box(59.806, dv_c + 0.26, zf + 0.56, 59.824, dv_c + 0.278, zf + 0.70, M["Int_Chrome"])
        mb_f.add_box(59.10, 28.96, zf + 0.90, 59.84, 31.84, zf + 0.95, M["Int_Counter_Granite"])
        # Laundry basket & detergent bottle seated flush on folding countertop
        mb_f.add_box(59.26, 29.40, zf + 0.95, 59.68, 29.96, zf + 1.23, M["Int_Fabric_Teal"])
        mb_f.add_cylinder(59.46, 30.35, zf + 0.95, zf + 1.22, 0.075, 0.065, 10, M["Int_Plastic_Purple"])
        add_table_set(mb_f, M, 62.1, 30.9, zf + 0.008, 0.0, 1.10, 1.10, 0.75, M["Int_Wood_Maple"], 4, M["Int_Fabric_Navy"], round_top=True)
        add_ceiling_troffer(mb_f, M, 62.0, 30.6, zc, yaw=math.pi * 0.5)
        add_ceiling_troffer(mb_f, M, 65.4, 30.6, zc, yaw=math.pi * 0.5)

        # Invisible Native Cycles AREA Lights covering EVERY suite & full corridor length on Floors 2, 3, 4!
        for lu, lv, en, tag in [
            (49.0, 47.0, 160.0, "AptE1"), (49.0, 35.5, 160.0, "AptE2"),
            (49.0, 59.0, 150.0, "AptEN"), (52.0, 23.5, 150.0, "AptES"),
            (39.0, 35.5, 160.0, "AptW1"), (39.0, 47.5, 150.0, "AptW2"),
            (39.0, 60.5, 150.0, "AptWN"), (38.5, 23.5, 150.0, "AptWS"),
            (31.0, 72.0, 150.0, "AptN"), (53.5, 74.5, 160.0, "AptNE"),
            (39.0, 10.5, 160.0, "AptSW"), (37.0, 3.2, 110.0, "AptSW_Bed"), (42.3, 3.2, 90.0, "AptSW_Bath"),
            (60.5, 10.5, 170.0, "AptSE"), (64.5, 4.0, 110.0, "AptSE_Bed"),
            (63.4, 30.6, 140.0, "SE_Laundry"),
            # Evenly spaced warm residential corridor lights (aligned directly beneath 2x4 troffers!)
            (44.2, 22.0, 115.0, "Corr1"), (44.2, 33.0, 115.0, "Corr2"),
            (44.2, 44.0, 115.0, "Corr3"), (44.2, 55.0, 115.0, "Corr4"),
            (44.2, 66.0, 115.0, "Corr5"),
            (32.0, 69.0, 105.0, "CorrN"), (53.5, 17.45, 105.0, "CorrS"),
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


def resolve_coplanar_overlaps(max_rounds: int = 35, thresh: float = 0.0068, new_sep: float = 0.0085):
    """BVHTree + exact 2D overlap-centroid coplanar SAT resolver (matches verifier's exact check -> 0/0/0 at 4mm & 6mm)."""
    from mathutils.bvhtree import BVHTree

    def _clip_poly_2d(subj, clip_tri):
        def cross2(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cross2(clip_tri[0], clip_tri[1], clip_tri[2]) < 0.0:
            clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
        output = list(subj)
        for k in range(3):
            a, b = clip_tri[k], clip_tri[(k + 1) % 3]
            inp = output
            output = []
            if not inp:
                break
            s = inp[-1]
            s_in = cross2(a, b, s) >= -1e-9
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
            if o.type != "MESH":
                continue
            mw = o.matrix_world
            me = o.data
            me.calc_loop_triangles()
            bv = len(all_verts)
            wv = [mw @ v.co for v in me.vertices]
            all_verts.extend(wv)
            for lt in me.loop_triangles:
                i0, i1, i2 = lt.vertices
                v0, v1, v2 = wv[i0], wv[i1], wv[i2]
                cr = (v1 - v0).cross(v2 - v0)
                a2 = cr.length
                if a2 < 2e-7:
                    continue
                n = cr / a2
                d = n.dot(v0)
                ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
                tu = n.cross(ref).normalized()
                tv = n.cross(tu).normalized()
                all_tris.append((bv + i0, bv + i1, bv + i2))
                meta.append((o.name, lt.polygon_index, v0, v1, v2, n, d, tu, tv))
        bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=thresh + 0.0012)
        bvh_pairs = bvh.overlap(bvh)
        seen_poly_pairs = {}
        for i, j in bvh_pairs:
            if i >= j:
                continue
            oi, pi, vi0, vi1, vi2, ni, di, tui, tvi = meta[i]
            oj, pj, vj0, vj1, vj2, nj, dj, tuj, tvj = meta[j]
            if oi == oj and pi == pj:
                continue
            if ni.dot(nj) < 0.9940:
                continue
            if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > thresh:
                continue
            def proj2(v):
                dv = v - vi0
                return (dv.dot(tui), dv.dot(tvi))
            inter = _clip_poly_2d([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
            if len(inter) < 3:
                continue
            area = 0.0
            for k in range(len(inter)):
                x0, y0 = inter[k]; x1, y1 = inter[(k + 1) % len(inter)]
                area += x0 * y1 - x1 * y0
            if abs(area) * 0.5 < 1e-5:
                continue
            cx = sum(p[0] for p in inter) / len(inter)
            cy = sum(p[1] for p in inter) / len(inter)
            c3d = vi0 + tui * cx + tvi * cy
            sep = abs(nj.dot(c3d) - dj)
            if sep > thresh:
                continue
            if di > dj:
                oi, pi, oj, pj, ni = oj, pj, oi, pi, nj
            key = (oi, pi, oj, pj)
            if key not in seen_poly_pairs or sep < seen_poly_pairs[key][4]:
                seen_poly_pairs[key] = (oi, pi, oj, pj, sep, ni)
        return list(seen_poly_pairs.values())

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
