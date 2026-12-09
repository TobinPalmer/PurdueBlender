"""Second-Pass Architectural 3D Builder (revision_r01) for Rank 184:
Utility Plant Office Facility (UPOF) — massing_utility_plant_office_facility_e219ef5
419 S. Grant St., West Lafayette, IN 47907 (Purdue Bldg #1384, Built 2000, Occupied 2001)

Coordinate Space:
  TRUE PURDUE CAMPUS WORLD SPACE (identity root at 0,0,0), matching manifest.json
  bounds_world_m: X=[95.5476, 116.7672], Y=[-1064.2407, -1040.1006], Z=[0.0, ~11.1]
  and OSM Way 301832277 / Purdue BuildingShapes GIS FID 296 to sub-10cm precision.
"""
from __future__ import annotations

import math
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
ROOF_U0, ROOF_U1 = 0.00, 18.14
ROOF_V0, ROOF_V1 = 0.00, 24.04
WALL_U0, WALL_U1 = 0.14, 18.00
WALL_V0, WALL_V1 = 0.14, 23.90
EXT_T = 0.18
INT_T = 0.10
U0, U1 = WALL_U0 + EXT_T + INT_T, WALL_U1 - EXT_T - INT_T  # 0.42, 17.72
V0, V1 = WALL_V0 + EXT_T + INT_T, WALL_V1 - EXT_T - INT_T  # 0.42, 23.62

# East 1-story entry pavilion coordinates
PAV_ROOF_U0, PAV_ROOF_U1 = 18.14, 21.13
PAV_ROOF_V0, PAV_ROOF_V1 = 6.68, 13.34
PAV_U0, PAV_U1 = 18.00, 20.99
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

    def _mid(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                mat: bpy.types.Material, uv_scale: float = 1.0):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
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

def _draw_rect(buf, w, h, x0, y0, x1, y1, col):
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    r, g, b, a = col
    for y in range(y0, y1):
        row = y * w * 4
        for x in range(x0, x1):
            idx = row + x * 4
            buf[idx] = r; buf[idx+1] = g; buf[idx+2] = b; buf[idx+3] = a

def _draw_line(buf, w, h, x0, y0, x1, y1, col, thick=2):
    steps = max(abs(int(x1 - x0)), abs(int(y1 - y0)), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        _draw_rect(buf, w, h, x - thick // 2, y - thick // 2, x + (thick + 1) // 2, y + (thick + 1) // 2, col)

def create_scada_texture(name: str, variant: int = 0) -> bpy.types.Image:
    """Crisp packed RGBA Purdue District Energy / BAS SCADA telemetry display."""
    w, h = 256, 144
    buf = [0.0] * (w * h * 4)
    _draw_rect(buf, w, h, 0, 0, w, h, (0.04, 0.07, 0.11, 1.0))
    # Header bar (Purdue Gold accent)
    _draw_rect(buf, w, h, 0, h - 22, w, h, (0.10, 0.14, 0.20, 1.0))
    _draw_rect(buf, w, h, 6, h - 18, 48, h - 6, (0.80, 0.65, 0.25, 1.0))
    _draw_rect(buf, w, h, 56, h - 15, 165, h - 9, (0.75, 0.84, 0.92, 1.0))
    _draw_rect(buf, w, h, 212, h - 17, 248, h - 7, (0.12, 0.72, 0.36, 1.0))
    # Schematic pipes & nodes
    if variant == 0:
        # Steam / Chilled Water distribution schematic
        for gx in range(16, 240, 28):
            _draw_line(buf, w, h, gx, 14, gx, h - 28, (0.09, 0.14, 0.20, 1.0), 1)
        for gy in range(20, h - 26, 20):
            _draw_line(buf, w, h, 10, gy, 246, gy, (0.09, 0.14, 0.20, 1.0), 1)
        # Main steam header (warm orange-red) & chilled water loop (cyan-blue)
        _draw_line(buf, w, h, 20, 92, 232, 92, (0.95, 0.42, 0.18, 1.0), 4)
        _draw_line(buf, w, h, 68, 92, 68, 46, (0.95, 0.42, 0.18, 1.0), 3)
        _draw_line(buf, w, h, 152, 92, 152, 46, (0.95, 0.42, 0.18, 1.0), 3)
        _draw_line(buf, w, h, 24, 58, 232, 58, (0.18, 0.74, 0.96, 1.0), 4)
        _draw_line(buf, w, h, 110, 58, 110, 26, (0.18, 0.74, 0.96, 1.0), 3)
        # Boiler / Chiller blocks
        for bx, by, col in [(24, 78, (0.85, 0.30, 0.15, 1.0)), (100, 78, (0.85, 0.65, 0.18, 1.0)),
                            (184, 78, (0.18, 0.72, 0.42, 1.0)), (44, 24, (0.14, 0.56, 0.85, 1.0)),
                            (138, 24, (0.14, 0.56, 0.85, 1.0)), (196, 24, (0.18, 0.72, 0.42, 1.0))]:
            _draw_rect(buf, w, h, bx, by, bx + 34, by + 24, col)
            _draw_rect(buf, w, h, bx + 3, by + 3, bx + 31, by + 21, (0.08, 0.12, 0.18, 1.0))
            _draw_rect(buf, w, h, bx + 6, by + 8, bx + 28, by + 16, col)
    elif variant == 1:
        # Load Trend Graphs & KPI cards
        for i, col in enumerate([(0.20, 0.78, 0.45, 1.0), (0.22, 0.68, 0.95, 1.0), (0.95, 0.65, 0.18, 1.0), (0.88, 0.35, 0.25, 1.0)]):
            x0 = 10 + i * 60
            _draw_rect(buf, w, h, x0, 82, x0 + 54, 114, (0.10, 0.15, 0.22, 1.0))
            _draw_rect(buf, w, h, x0 + 6, 98, x0 + 48, 108, col)
            _draw_rect(buf, w, h, x0 + 6, 88, x0 + 34, 94, (0.65, 0.72, 0.80, 1.0))
        _draw_rect(buf, w, h, 10, 12, 246, 74, (0.08, 0.12, 0.18, 1.0))
        pts = [(16 + k * 14, 24 + int(22 * math.sin(k * 0.45) + 18)) for k in range(16)]
        for i in range(len(pts) - 1):
            _draw_line(buf, w, h, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], (0.22, 0.84, 0.55, 1.0), 3)
        pts2 = [(16 + k * 14, 20 + int(16 * math.cos(k * 0.35) + 20)) for k in range(16)]
        for i in range(len(pts2) - 1):
            _draw_line(buf, w, h, pts2[i][0], pts2[i][1], pts2[i+1][0], pts2[i+1][1], (0.28, 0.72, 0.98, 1.0), 2)
    else:
        # Building Directory / Floorplan / Campus Map Poster (warm light cream/gold aesthetic)
        _draw_rect(buf, w, h, 0, 0, w, h, (0.92, 0.91, 0.88, 1.0))
        _draw_rect(buf, w, h, 0, h - 26, w, h, (0.12, 0.11, 0.10, 1.0))
        _draw_rect(buf, w, h, 10, h - 20, 92, h - 6, (0.78, 0.62, 0.22, 1.0))
        _draw_rect(buf, w, h, 102, h - 17, 240, h - 9, (0.94, 0.93, 0.90, 1.0))
        # Campus utility zone blocks
        _draw_rect(buf, w, h, 16, 16, 134, 108, (0.82, 0.85, 0.88, 1.0))
        _draw_rect(buf, w, h, 30, 30, 118, 62, (0.58, 0.24, 0.18, 1.0))  # Wade Plant
        _draw_rect(buf, w, h, 56, 72, 92, 98, (0.78, 0.62, 0.22, 1.0))   # UPOF highlighted
        # Directory lines on right
        for row in range(6):
            yy = 94 - row * 14
            _draw_rect(buf, w, h, 148, yy, 164, yy + 8, (0.78, 0.62, 0.22, 1.0))
            _draw_rect(buf, w, h, 170, yy + 1, 240, yy + 7, (0.22, 0.24, 0.28, 1.0))
    return make_packed_image(name, w, h, buf)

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
    def tile_mat(name, col1, col2, grout, scale=4.0, rough=0.28, bump_str=0.14):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = 0.016
        brk.inputs["Brick Width"].default_value = 0.50
        brk.inputs["Row Height"].default_value = 0.25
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
    pbr("Int_Ceiling_ACT", (0.90, 0.90, 0.89), rough=0.86, noise_scale=90.0, bump_str=0.10, var=0.03)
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

    # Exit sign green/red glow
    ex = bpy.data.materials.new("Int_Exit_Sign")
    ex.use_nodes = True
    bsdf = ex.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.85, 0.10, 0.08, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.95, 0.14, 0.10, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.0
    M["Int_Exit_Sign"] = ex

    # Packed RGBA graphic display materials (SCADA, Trend Dashboard, UPOF Directory/Map)
    for mname, img_name, var_i, emit in [
        ("Tex_SCADA_Map", "UPOF_SCADA_Map.png", 0, 0.85),
        ("Tex_SCADA_Trend", "UPOF_SCADA_Trend.png", 1, 0.85),
        ("Tex_Directory_Map", "UPOF_Directory_Map.png", 2, 0.0),
    ]:
        img = create_scada_texture(img_name, var_i)
        mat = bpy.data.materials.new(mname)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.14 if emit > 0 else 0.35
        if emit > 0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        M[mname] = mat

    return M

# ==============================================================================
# 4. 3D BEVELED SIGNAGE CONVERTER (ZERO FONT OBJECTS / ZERO FONT DATABLOCKS!)
# ==============================================================================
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

def emit_layered_ext_wall(mb_ext: MeshBuilder, mb_int: MeshBuilder, mb_trim: MeshBuilder,
                          axis: str, pos_out: float, inward_sign: int,
                          a0: float, a1: float, z_bot: float, z_top_fn,
                          holes: list[tuple[float, float, float, float]],
                          M: dict, is_pavilion: bool = False):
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
            # Add vertical metal standing ribs proud of exterior metal cladding face (cleanly clear of corners, pavilion, headers/sills)
            if mat is M["Ext_Metal_Cladding"] and not is_pavilion:
                rib_step = 0.60
                r_start = math.ceil((ra0 + 0.14) / rib_step) * rib_step
                r_cur = r_start
                while r_cur < ra1 - 0.14:
                    # Skip behind corner brick piers (0.72m from wall ends) and behind East Entry Pavilion
                    skip_rib = False
                    if axis == "u" and (r_cur < WALL_V0 + 0.72 or r_cur > WALL_V1 - 0.72):
                        skip_rib = True
                    if axis == "u" and abs(pos_out - WALL_U1) < 0.05 and (6.65 < r_cur < 13.35) and rz0 < 4.20:
                        skip_rib = True
                    # Skip directly above South/West door drip hoods
                    if axis == "v" and abs(pos_out - WALL_V0) < 0.05 and (8.10 < r_cur < 9.72) and rz0 < 2.75:
                        skip_rib = True
                    if axis == "u" and abs(pos_out - WALL_U0) < 0.05 and (11.22 < r_cur < 12.76) and rz0 < 2.75:
                        skip_rib = True
                    if not skip_rib and (rz1 - rz0) > 0.24:
                        if inward_sign > 0:
                            rlo, rhi = pos_out - 0.026, pos_out
                        else:
                            rlo, rhi = pos_out, pos_out + 0.026
                        put_box(mb_trim, rlo, rhi, r_cur - 0.022, r_cur + 0.022, rz0 + 0.09, rz1 - 0.09, M["Ext_Metal_Rib"])
                    r_cur += rib_step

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
                # Continue vertical standing ribs cleanly up into the sloped rake zone!
                r_cur = math.ceil((a0 + 0.14) / 0.60) * 0.60
                while r_cur < a1 - 0.14:
                    z_rib_hi = z_top_fn(r_cur) - 0.12
                    if z_rib_hi > z_rect_top + 0.12:
                        rlo, rhi = (pos_out - 0.026, pos_out) if inward_sign > 0 else (pos_out, pos_out + 0.026)
                        put_box(mb_trim, rlo, rhi, r_cur - 0.022, r_cur + 0.022, z_rect_top + 0.05, z_rib_hi, M["Ext_Metal_Rib"])
                    r_cur += 0.60
        else:
            # East wall (constant high Z) or West wall (constant low Z)
            zt = z_top_fn(pos_out)
            if zt > z_rect_top + 1e-4:
                for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z_rect_top, zt, holes):
                    put_box(mb_ext, e_lo, e_hi, ra0, ra1, rz0, rz1, M["Ext_Metal_Cladding"], 0.6)
                    r_cur = math.ceil((ra0 + 0.14) / 0.60) * 0.60
                    while r_cur < ra1 - 0.14:
                        if not (r_cur < WALL_V0 + 0.72 or r_cur > WALL_V1 - 0.72):
                            rlo, rhi = (pos_out - 0.026, pos_out) if inward_sign > 0 else (pos_out, pos_out + 0.026)
                            put_box(mb_trim, rlo, rhi, r_cur - 0.022, r_cur + 0.022, rz0 + 0.05, rz1 - 0.12, M["Ext_Metal_Rib"])
                        r_cur += 0.60

    # Interior drywall liner (strictly on interior face, split around exact same holes, floor-to-ceiling!)
    # Floor 1 interior drywall: Z_F1 .. Z_C1, plus plenum backing Z_C1 .. Z_F2 (if main)
    # Inset a0/a1 on N/S walls so interior drywall liners NEVER overlap at interior corners!
    ia0 = a0 + (EXT_T + INT_T if axis == "v" else 0.0)
    ia1 = a1 - (EXT_T + INT_T if axis == "v" else 0.0)
    if is_pavilion:
        ia0 = a0 + (EXT_T + INT_T if axis == "v" else 0.0)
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
                 double: bool = False, full_lite: bool = True, canopy: bool = True):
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
                p_wall = (ta, pos_out, z1 + 0.72)
                p_tip = (ta, pos_out - inward_sign * (proj - 0.12), z1 + 0.20)
            else:
                p_wall = (pos_out, ta, z1 + 0.72)
                p_tip = (pos_out - inward_sign * (proj - 0.12), ta, z1 + 0.20)
            mb_frame.add_horiz_cyl(p_wall, p_tip, 0.014, 10, M["Ext_Dark_Bronze"])


def build_exterior_shell_and_roof(M: dict, coll, root):
    mb_ext = MeshBuilder("UPOF_Exterior_Walls")
    mb_int_liner = MeshBuilder("UPOF_Interior_Perimeter_Drywall")
    mb_trim = MeshBuilder("UPOF_Exterior_Trim_Frames")
    mb_glass = MeshBuilder("UPOF_Glazing")
    mb_int_trim = MeshBuilder("UPOF_Interior_Window_Casings")
    mb_roof = MeshBuilder("UPOF_Roofs_And_HVAC")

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
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", WALL_V0, +1,
                          WALL_U0, WALL_U1, 0.0, lambda u: z_roof_top(u) - ROOF_THK, s_holes, M)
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
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "u", WALL_U0, +1,
                          WALL_V0 + EXT_T, WALL_V1 - EXT_T, 0.0, lambda u: z_roof_top(WALL_U0) - ROOF_THK, w_holes, M)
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

    # Corner brick architectural piers (proud by 0.025m on corners from Z=1.10..3.84 to ground facade massing)
    for cu0, cu1, cv0, cv1 in [
        (WALL_U0 - 0.025, WALL_U0, WALL_V0, WALL_V0 + 0.65),
        (WALL_U0 - 0.025, WALL_U0, WALL_V1 - 0.65, WALL_V1),
        (WALL_U1, WALL_U1 + 0.025, WALL_V0, WALL_V0 + 0.65),
        (WALL_U1, WALL_U1 + 0.025, WALL_V1 - 0.65, WALL_V1),
    ]:
        mb_trim.add_box(cu0, cv0, 0.42, cu1, cv1, 3.84, M["Ext_Purdue_Brick"])

    # ==========================================================================
    # B. EAST 1-STORY ENTRY PAVILION (u=18.00..20.99, v=6.80..13.22)
    # ==========================================================================
    # East wall of pavilion (u=20.99, inward=-1): full double glazed entry doors + flanking storefront sidelights!
    pav_e_door = (9.10, 10.92, Z_F1, 2.55)
    pav_e_w1 = (7.45, 8.85, 0.70, 2.95)
    pav_e_w2 = (11.17, 12.57, 0.70, 2.95)
    pav_e_holes = [pav_e_door, pav_e_w1, pav_e_w2]
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "u", PAV_U1, -1,
                          PAV_V0 + EXT_T, PAV_V1 - EXT_T, 0.0, lambda u: 3.82, pav_e_holes, M, is_pavilion=True)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_door, M, double=True, full_lite=True, canopy=False)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_w1, M, mullions=0, transom_z=2.45)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "u", PAV_U1, -1, *pav_e_w2, M, mullions=0, transom_z=2.45)
    # Dark-bronze sign fascia header bar above East Entry Pavilion doors (proud +0.04m, holds 3D beveled signage!)
    mb_trim.add_box(PAV_U1, PAV_V0 + 0.10, 3.12, PAV_U1 + 0.05, PAV_V1 - 0.10, 3.74, M["Ext_Dark_Bronze"])

    # North wall of pavilion (v=13.22, inward=-1): Accessible side entry door opening onto NE Terrace/Ramp!
    pav_n_door = (18.90, 20.10, Z_F1, 2.55)
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", PAV_V1, -1,
                          PAV_U0, PAV_U1, 0.0, lambda u: 3.82, [pav_n_door], M, is_pavilion=True)
    add_ext_door(mb_trim, mb_glass, mb_int_trim, "v", PAV_V1, -1, *pav_n_door, M, double=False, full_lite=True, canopy=True)
    # North sign plaque above canopy
    mb_trim.add_box(PAV_U0 + 0.25, PAV_V1, 3.18, PAV_U1 - 0.25, PAV_V1 + 0.04, 3.68, M["Ext_Dark_Bronze"])

    # South wall of pavilion (v=6.80, inward=+1): wide glazed storefront window
    pav_s_win = (18.60, 20.38, 0.90, 2.75)
    emit_layered_ext_wall(mb_ext, mb_int_liner, mb_trim, "v", PAV_V0, +1,
                          PAV_U0, PAV_U1, 0.0, lambda u: 3.82, [pav_s_win], M, is_pavilion=True)
    add_window_unit(mb_trim, mb_glass, mb_int_trim, "v", PAV_V0, +1, *pav_s_win, M, mullions=1, transom_z=2.25)

    # Interior drywall lining on west face of East Vestibule (covering exterior cladding of main wall inside vestibule!)
    # Runs at u=18.00..18.06, v=PAV_IV0..PAV_IV1, Z=Z_F1..Z_C1 minus e_pav_open!
    for ra0, ra1, rz0, rz1 in split_rectangles_2d(PAV_IV0, PAV_IV1, Z_F1, Z_C1, [e_pav_open]):
        mb_int_liner.add_box(WALL_U1 + 0.004, ra0, rz0, WALL_U1 + 0.064, ra1, rz1, M["Int_Drywall"], 0.5)

    # ==========================================================================
    # C. NORTHEAST ACCESSIBLE CONCRETE TERRACE & ADA RAMP (INSIDE bounds_world_m!)
    # ==========================================================================
    # Positioned neatly at u=18.06..20.98, v=13.28..22.60 (well inside X<=116.767, Y<=-1040.10!)
    # Upper terrace deck outside pavilion north door (v=13.28..16.20, Z=0.00..0.19m)
    mb_ext.add_box(18.06, 13.28, 0.00, 20.98, 16.20, 0.19, M["Ext_Concrete_Walk"])
    # Gentle ADA ramp descending north from v=16.20 (Z=0.19) to v=19.80 (Z=0.02)
    mb_ext.add_quad_prism(
        [(18.40, 16.20, 0.00), (20.20, 16.20, 0.00), (20.20, 19.80, 0.00), (18.40, 19.80, 0.00)],
        [(18.40, 16.20, 0.19), (20.20, 16.20, 0.19), (20.20, 19.80, 0.02), (18.40, 19.80, 0.02)],
        M["Ext_Concrete_Walk"],
    )
    # Lower arrival pad at NE corner (v=19.80..22.60, Z=0.00..0.04m)
    mb_ext.add_box(18.40, 19.80, 0.00, 20.80, 22.60, 0.04, M["Ext_Concrete_Walk"])
    # Stainless steel ADA ramp handrails (both sides of ramp, posts + continuous top rail)
    for ru in (18.48, 20.12):
        for rv in (16.35, 17.50, 18.65, 19.70):
            rz = 0.19 - 0.17 * ((rv - 16.20) / 3.60)
            mb_trim.add_cylinder(ru, rv, rz, rz + 0.90, 0.020, 0.020, 10, M["Int_Stainless"])
        mb_trim.add_horiz_cyl((ru, 16.30, 0.19 + 0.90), (ru, 19.75, 0.02 + 0.90), 0.022, 12, M["Int_Stainless"])
        mb_trim.add_horiz_cyl((ru, 16.30, 0.19 + 0.45), (ru, 19.75, 0.02 + 0.45), 0.015, 10, M["Int_Stainless"])
    # East entry threshold step landing at u=20.99..21.12
    mb_ext.add_box(PAV_U1, 8.80, 0.00, 21.12, 11.22, 0.18, M["Ext_Concrete_Walk"])

    # ==========================================================================
    # D. MONOSLOPE STANDING-SEAM METAL ROOF + EAST PAVILION ROOF + RTUs
    # ==========================================================================
    # 1. Main roof deck prism: slopes West (Z=8.25) -> East (Z=9.85), thickness 0.22m
    zw_t, ze_t = Z_ROOF_WEST, Z_ROOF_EAST
    zw_b, ze_b = zw_t - ROOF_THK, ze_t - ROOF_THK
    mb_roof.add_quad_prism(
        [(ROOF_U0, ROOF_V0, zw_b), (ROOF_U1, ROOF_V0, ze_b), (ROOF_U1, ROOF_V1, ze_b), (ROOF_U0, ROOF_V1, zw_b)],
        [(ROOF_U0, ROOF_V0, zw_t), (ROOF_U1, ROOF_V0, ze_t), (ROOF_U1, ROOF_V1, ze_t), (ROOF_U0, ROOF_V1, zw_t)],
        M["Ext_Roof_StandingSeam"],
    )
    # Continuous East-West Standing-Seam Ribs every 0.60m (exact aerial photo match!)
    v_rib = ROOF_V0 + 0.30
    while v_rib < ROOF_V1 - 0.15:
        mb_roof.add_quad_prism(
            [(ROOF_U0 + 0.08, v_rib - 0.018, zw_t), (ROOF_U1 - 0.08, v_rib - 0.018, ze_t),
             (ROOF_U1 - 0.08, v_rib + 0.018, ze_t), (ROOF_U0 + 0.08, v_rib + 0.018, zw_t)],
            [(ROOF_U0 + 0.08, v_rib - 0.014, zw_t + 0.048), (ROOF_U1 - 0.08, v_rib - 0.014, ze_t + 0.048),
             (ROOF_U1 - 0.08, v_rib + 0.014, ze_t + 0.048), (ROOF_U0 + 0.08, v_rib + 0.014, zw_t + 0.048)],
            M["Ext_Roof_StandingSeam"],
        )
        v_rib += 0.60

    # Perimeter dark-bronze metal fascia & parapet coping around main roof (cleanly offset proud of deck edges!)
    fh = 0.28
    # South & North sloped fascia caps
    for fv0, fv1 in [(ROOF_V0 - 0.04, ROOF_V0), (ROOF_V1, ROOF_V1 + 0.04)]:
        mb_roof.add_quad_prism(
            [(ROOF_U0, fv0, zw_b - 0.04), (ROOF_U1, fv0, ze_b - 0.04), (ROOF_U1, fv1, ze_b - 0.04), (ROOF_U0, fv1, zw_b - 0.04)],
            [(ROOF_U0, fv0, zw_t + 0.08), (ROOF_U1, fv0, ze_t + 0.08), (ROOF_U1, fv1, ze_t + 0.08), (ROOF_U0, fv1, zw_t + 0.08)],
            M["Ext_Dark_Bronze"],
        )
    # East high fascia & coping cap
    mb_roof.add_box(ROOF_U1, ROOF_V0 - 0.04, ze_b - 0.04, ROOF_U1 + 0.04, ROOF_V1 + 0.04, ze_t + 0.08, M["Ext_Dark_Bronze"])
    # West low fascia & full-length aluminum box gutter (u = -0.10..0.00? Wait: keep gutter inside u >= 0.00! Put wall at 0.14, roof edge at 0.06, gutter at 0.00..0.06!)
    # Wait: ROOF_U0 is 0.00, so put west gutter cleanly tucked right beneath west eave at u=[0.00, 0.11], Z=[zw_b - 0.14, zw_b]!
    mb_roof.add_box(0.01, ROOF_V0, zw_b - 0.14, 0.12, ROOF_V1, zw_b - 0.01, M["Ext_Dark_Bronze"])
    # 4 grounded downspouts on West facade draining into concrete splash blocks at grade Z=0.00!
    for dv in (0.95, 6.00, 14.00, 23.10):
        # Elbow from gutter back to wall + vertical square downspout + bottom elbow + concrete splash block
        mb_roof.add_box(0.04, dv - 0.045, 0.14, 0.12, dv + 0.045, zw_b - 0.14, M["Ext_Dark_Bronze"])
        mb_roof.add_box(0.01, dv - 0.14, 0.00, 0.13, dv + 0.14, 0.08, M["Ext_Concrete_Walk"])

    # 2. East Entry Pavilion 1-Story Standing-Seam Roof (Z=4.08 west -> 3.86 east)
    pzw_t, pze_t = 4.08, 3.86
    pzw_b, pze_b = pzw_t - 0.24, pze_t - 0.24
    mb_roof.add_quad_prism(
        [(PAV_U0, PAV_ROOF_V0, pzw_b), (PAV_ROOF_U1 - 0.04, PAV_ROOF_V0, pze_b),
         (PAV_ROOF_U1 - 0.04, PAV_ROOF_V1, pze_b), (PAV_U0, PAV_ROOF_V1, pzw_b)],
        [(PAV_U0, PAV_ROOF_V0, pzw_t), (PAV_ROOF_U1 - 0.04, PAV_ROOF_V0, pze_t),
         (PAV_ROOF_U1 - 0.04, PAV_ROOF_V1, pze_t), (PAV_U0, PAV_ROOF_V1, pzw_t)],
        M["Ext_Roof_StandingSeam"],
    )
    # Pavilion roof standing-seam ribs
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
    # Pavilion bronze fascia & counterflashing against main east wall (strictly non-overlapping!)
    mb_roof.add_box(PAV_U0 + 0.01, PAV_ROOF_V0, pzw_t + 0.008, PAV_U0 + 0.06, PAV_ROOF_V1, pzw_t + 0.22, M["Ext_Dark_Bronze"])
    mb_roof.add_box(PAV_ROOF_U1 - 0.04, PAV_ROOF_V0, pze_b - 0.04, PAV_ROOF_U1, PAV_ROOF_V1, pze_t + 0.06, M["Ext_Dark_Bronze"])
    # Pavilion closed aluminum soffit underside (starts cleanly past sign fascia!)
    mb_roof.add_box(PAV_U1 + 0.055, PAV_V0, pze_b - 0.02, PAV_ROOF_U1 - 0.045, PAV_V1, pze_b, M["Ext_Soffit_Alum"])
    # Pavilion grounded downspout on south corner
    mb_roof.add_box(PAV_U1 - 0.08, PAV_V0 - 0.09, 0.12, PAV_U1, PAV_V0 - 0.01, pze_b - 0.04, M["Ext_Dark_Bronze"])
    mb_roof.add_box(PAV_U1 - 0.14, PAV_V0 - 0.12, 0.00, PAV_U1 + 0.06, PAV_V0 - 0.01, 0.06, M["Ext_Concrete_Walk"])

    # 3. TWO COMMERCIAL ROOFTOP PACKAGED HVAC UNITS (RTUs) WITH HOLLOW FAN SHROUDS & BLADES
    for rtu_u, rtu_v in [(7.2, 7.6), (7.2, 16.4)]:
        ru0, ru1 = rtu_u - 1.35, rtu_u + 1.35
        rv0, rv1 = rtu_v - 0.95, rtu_v + 0.95
        z_base_w = z_roof_top(ru0) - 0.02
        z_base_e = z_roof_top(ru1) - 0.02
        z_curb_top = max(z_base_w, z_base_e) + 0.34
        # Sloped-bottom leveled steel roof curb
        mb_roof.add_quad_prism(
            [(ru0 + 0.12, rv0 + 0.10, z_base_w), (ru1 - 0.12, rv0 + 0.10, z_base_e),
             (ru1 - 0.12, rv1 - 0.10, z_base_e), (ru0 + 0.12, rv1 - 0.10, z_base_w)],
            [(ru0 + 0.12, rv0 + 0.10, z_curb_top), (ru1 - 0.12, rv0 + 0.10, z_curb_top),
             (ru1 - 0.12, rv1 - 0.10, z_curb_top), (ru0 + 0.12, rv1 - 0.10, z_curb_top)],
            M["Ext_Dark_Bronze"],
        )
        # Main galvanized RTU cabinet
        z_cab_top = z_curb_top + 1.05
        mb_roof.add_box(ru0, rv0, z_curb_top, ru1, rv1, z_cab_top, M["Ext_RTU_Galv"])
        # Top overhanging rain cap
        mb_roof.add_box(ru0 - 0.04, rv0 - 0.04, z_cab_top, ru1 + 0.04, rv1 + 0.04, z_cab_top + 0.05, M["Ext_RTU_Galv"])
        # Louvered intake blades on east face
        for li in range(6):
            lz = z_curb_top + 0.18 + li * 0.12
            mb_roof.add_box(ru1, rv0 + 0.18, lz, ru1 + 0.04, rv1 - 0.18, lz + 0.05, M["Ext_Dark_Bronze"])
        # Service access door & disconnect switch on south face
        mb_roof.add_box(ru0 + 0.18, rv0 - 0.025, z_curb_top + 0.10, ru0 + 0.95, rv0, z_cab_top - 0.10, M["Int_Steel_Painted"])
        mb_roof.add_box(ru1 - 0.45, rv0 - 0.08, z_curb_top + 0.35, ru1 - 0.20, rv0, z_curb_top + 0.72, M["Ext_Dark_Bronze"])
        # Two TRUE HOLLOW CYLINDRICAL CONDENSER FAN SHROUDS + MOTOR HUB + 4 PITCHED BLADES + WIRE GRILLE!
        for fu in (rtu_u - 0.58, rtu_u + 0.58):
            fz0 = z_cab_top + 0.05
            fz1 = fz0 + 0.24
            mb_roof.add_hollow_cylinder(fu, rtu_v, fz0, fz1, 0.40, 0.35, 24, M["Ext_Dark_Bronze"])
            # Motor hub inside hollow shroud
            mb_roof.add_cylinder(fu, rtu_v, fz0 + 0.02, fz0 + 0.15, 0.09, 0.08, 16, M["Int_Steel_Painted"])
            # 4 pitched fan blades
            for bi in range(4):
                ang = bi * math.pi * 0.5 + 0.3
                bx = fu + 0.19 * math.cos(ang)
                by = rtu_v + 0.19 * math.sin(ang)
                mb_roof.add_rotated_box(bx, by, fz0 + 0.11, 0.24, 0.09, 0.016, ang, M["Ext_RTU_Galv"], pitch=0.32)
            # Concentric wire safety grille rings at top of shroud
            for gr in (0.14, 0.24, 0.33):
                mb_roof.add_hollow_cylinder(fu, rtu_v, fz1 - 0.018, fz1 - 0.004, gr + 0.008, gr - 0.008, 20, M["Int_Stainless"])
            # Cross wires
            mb_roof.add_horiz_cyl((fu - 0.34, rtu_v, fz1 - 0.012), (fu + 0.34, rtu_v, fz1 - 0.012), 0.007, 8, M["Int_Stainless"])
            mb_roof.add_horiz_cyl((fu, rtu_v - 0.34, fz1 - 0.012), (fu, rtu_v + 0.34, fz1 - 0.012), 0.007, 8, M["Int_Stainless"])

    # Roof Access Hatch (above Floor 2 electrical/corridor zone u=3.6, v=11.0)
    hu0, hu1, hv0, hv1 = 3.10, 4.10, 10.50, 11.50
    zh_w, zh_e = z_roof_top(hu0) - 0.02, z_roof_top(hu1) - 0.02
    zh_top = max(zh_w, zh_e) + 0.36
    mb_roof.add_quad_prism(
        [(hu0, hv0, zh_w), (hu1, hv0, zh_e), (hu1, hv1, zh_e), (hu0, hv1, zh_w)],
        [(hu0, hv0, zh_top), (hu1, hv0, zh_top), (hu1, hv1, zh_top), (hu0, hv1, zh_top)],
        M["Ext_RTU_Galv"],
    )
    mb_roof.add_box(hu0 - 0.05, hv0 - 0.05, zh_top, hu1 + 0.05, hv1 + 0.05, zh_top + 0.07, M["Ext_Dark_Bronze"])

    # Exhaust Mushroom Vents & Plumbing Vent Stacks (above SW restrooms & breakroom)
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

    # Crisp 3D Beveled Architectural Metal Signage (converted to mesh, ZERO font datablocks!)
    add_3d_sign_text("UTILITY PLANT OFFICE FACILITY", PAV_U1 + 0.072, 10.01, 3.50, 0.24, "east", M["Ext_Sign_Gold"], coll, root, "UPOF_Sign_East_Main")
    add_3d_sign_text("419 S. GRANT ST. - UPOF", PAV_U1 + 0.072, 10.01, 3.24, 0.15, "east", M["Ext_Soffit_Alum"], coll, root, "UPOF_Sign_East_Sub")
    add_3d_sign_text("UPOF - MAIN ENTRY", 19.50, PAV_V1 + 0.062, 3.44, 0.19, "north", M["Ext_Sign_Gold"], coll, root, "UPOF_Sign_North")

    # Recessed Exterior Entry Soffit Downlights (soft warm wash cleanly below sign bar — ZERO sign hotspots!)
    for lv in (8.40, 10.01, 11.60):
        add_native_light(f"Light_Ext_Entry_{lv:.1f}", "AREA", PAV_U1 + 0.42, lv, 3.06, 20.0, (1.0, 0.95, 0.86), 0.30, 0.30, coll, root)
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
                       skip_pos: list[tuple[float, float]] | None = None):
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


# ==============================================================================
# 8. MUSEUM-GRADE SCULPTED FURNISHINGS & FIXTURES LIBRARY (ZERO BOX PLACEHOLDERS!)
# ==============================================================================
def add_ergonomic_chair(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw: float, M: dict,
                        seat_mat=None):
    """5-star caster task chair with wheels, gas lift, contoured seat, curved back & armrests (ZERO coplanar overlap)."""
    seat_mat = seat_mat or M["Int_Leather_Black"]
    # Central 5-star hub + non-overlapping spokes starting outside hub radius!
    mb.add_cylinder(cu, cv, z0 + 0.068, z0 + 0.112, 0.042, 0.042, 12, M["Int_Plastic_Dark"])
    for i in range(5):
        ang = yaw + i * (2.0 * math.pi / 5.0)
        sx = cu + 0.044 * math.cos(ang)
        sy = cv + 0.044 * math.sin(ang)
        ex = cu + 0.255 * math.cos(ang)
        ey = cv + 0.255 * math.sin(ang)
        mb.add_horiz_cyl((sx, sy, z0 + 0.088), (ex, ey, z0 + 0.062), 0.013, 8, M["Int_Plastic_Dark"])
        cx = cu + 0.270 * math.cos(ang)
        cy = cv + 0.270 * math.sin(ang)
        mb.add_cylinder(cx, cy, z0 + 0.004, z0 + 0.052, 0.022, 0.022, 10, M["Int_Plastic_Dark"])
    # Pneumatic cylinder + tilt hub
    mb.add_cylinder(cu, cv, z0 + 0.112, z0 + 0.415, 0.024, 0.020, 12, M["Int_Chrome"])
    mb.add_box(cu - 0.07, cv - 0.07, z0 + 0.415, cu + 0.07, cv + 0.07, z0 + 0.452, M["Int_Plastic_Dark"])
    # Contoured seat cushion (strictly above tilt hub!)
    mb.add_rotated_box(cu, cv, z0 + 0.485, 0.46, 0.44, 0.062, yaw, seat_mat)
    # Curved lumbar spine (strictly behind seat!) + backrest (strictly above spine!)
    dx_b, dy_b = -math.cos(yaw), -math.sin(yaw)
    rx, ry = -math.sin(yaw), math.cos(yaw)
    mb.add_rotated_box(cu + dx_b * 0.265, cv + dy_b * 0.265, z0 + 0.545, 0.036, 0.12, 0.17, yaw, M["Int_Plastic_Dark"])
    mb.add_rotated_box(cu + dx_b * 0.255, cv + dy_b * 0.255, z0 + 0.850, 0.052, 0.44, 0.42, yaw, seat_mat, pitch=-0.06)
    # T-armrests cleanly clear of seat sides (side * 0.260 vs seat half-width 0.220!)
    for side in (-1.0, 1.0):
        ax = cu + rx * 0.260 * side
        ay = cv + ry * 0.260 * side
        mb.add_horiz_cyl((cu + rx * 0.10 * side, cv + ry * 0.10 * side, z0 + 0.435), (ax, ay, z0 + 0.435), 0.012, 8, M["Int_Plastic_Dark"])
        mb.add_cylinder(ax, ay, z0 + 0.448, z0 + 0.660, 0.013, 0.013, 8, M["Int_Plastic_Dark"])
        mb.add_rotated_box(ax + dx_b * (-0.02), ay + dy_b * (-0.02), z0 + 0.676, 0.26, 0.056, 0.026, yaw, M["Int_Plastic_Dark"])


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
    """True hollow open-front bookcase stocked with colorful technical manuals & binders."""
    wood_mat = wood_mat or M["Int_Wood_Walnut"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    t = 0.028
    # Back panel (-x), top, bottom, and left/right sides (strictly non-overlapping!)
    mb.add_rotated_box(*loc(-depth * 0.5 + t * 0.5, 0.0, height * 0.5), t, width, height, yaw, wood_mat)
    mb.add_rotated_box(*loc(t * 0.5, -width * 0.5 + t * 0.5, height * 0.5), depth - t, t, height, yaw, wood_mat)
    mb.add_rotated_box(*loc(t * 0.5, width * 0.5 - t * 0.5, height * 0.5), depth - t, t, height, yaw, wood_mat)
    # Bottom, 3 interior shelves, top (strictly between left & right sides and forward of back!)
    shelf_zs = [0.06, 0.48, 0.90, 1.32, height - t * 0.5]
    book_mats = [M["Int_Book_Navy"], M["Int_Book_Gold"], M["Int_Book_Burgundy"], M["Int_Steel_Painted"], M["Int_Paper_White"]]
    for si, sz in enumerate(shelf_zs):
        mb.add_rotated_box(*loc(t * 0.5, 0.0, sz), depth - t - 0.004, width - 2 * t - 0.004, t, yaw, wood_mat)
        if si < 4:
            # Populate shelf with row of upright technical binders/books (varying heights & depths!)
            by = -width * 0.5 + t + 0.06
            bi = 0
            while by < width * 0.5 - t - 0.14:
                bw = 0.042 + (bi % 3) * 0.012
                bh = 0.25 + ((bi + si) % 4) * 0.028
                bm = book_mats[(bi + si * 2) % len(book_mats)]
                mb.add_rotated_box(*loc(0.02, by + bw * 0.5, sz + t * 0.5 + bh * 0.5 + 0.002), 0.22, bw - 0.005, bh, yaw, bm)
                by += bw + 0.008
                bi += 1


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
    # 11 sculpted vertical/splayed sword-leaf blades
    for i in range(11):
        ang = i * (2.0 * math.pi / 11.0) + 0.2
        r_off = 0.04 + (i % 3) * 0.042
        bh = 0.42 + (i % 4) * 0.11
        bx = cu + r_off * math.cos(ang)
        by = cv + r_off * math.sin(ang)
        mb.add_rotated_box(bx, by, z0 + 0.42 + bh * 0.5, 0.014, 0.055, bh, ang, M["Int_Plant_Leaf"], pitch=0.14 + (i % 3) * 0.07)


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
        # Restroom Hall & Breakroom (lobby/resilient tile)
        (U0, 7.64, 4.60, 10.64, M["Int_Floor_LobbyTile"], 1.0),
        # E-W & N-S Corridors + Reception Lobby (terrazzo/lobby tile)
        (U0, 7.64, 10.64, 13.20, M["Int_Floor_LobbyTile"], 1.0),
        (7.64, 10.04, V0, 13.20, M["Int_Floor_LobbyTile"], 1.0),
        (10.04, U1, 6.78, 13.20, M["Int_Floor_LobbyTile"], 1.0),
        # East Entry Vestibule (plus seamless terrazzo threshold bridging wide cased lobby opening u=17.72..18.064!)
        (U1, WALL_U1 + 0.064, 8.34, 11.66, M["Int_Floor_LobbyTile"], 1.0),
        (WALL_U1 + 0.064, 19.15, PAV_IV0, PAV_IV1, M["Int_Floor_LobbyTile"], 1.0),
        (19.15, PAV_IU1, PAV_IV0, 8.70, M["Int_Floor_LobbyTile"], 1.0),
        (19.15, PAV_IU1, 8.70, 11.30, M["Int_Floor_WalkMat"], 1.5),
        (19.15, PAV_IU1, 11.30, PAV_IV1, M["Int_Floor_LobbyTile"], 1.0),
        # Room 102 Conference Room (carpet)
        (10.04, U1, V0, 6.78, M["Int_Floor_Carpet"], 1.0),
        # NW Operations Bullpen (carpet)
        (U0, 12.80, 13.20, V1, M["Int_Floor_Carpet"], 1.0),
        # Enclosed Stairwell F1 floor (concrete)
        (12.80, U1, 13.20, 17.64, M["Int_Stair_Concrete"], 1.0),
        # Building Deputy Office 100.07 (carpet)
        (12.80, U1, 17.64, V1, M["Int_Floor_Carpet"], 1.0),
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
        (U0, 7.64, 11.44, V1, M["Int_Floor_Carpet"], 1.0),         # NW Utilities Eng Studio
        (7.64, U1, V0, 7.20, M["Int_Floor_Epoxy"], 1.0),           # BAS/SCADA Control Room
        (7.64, 10.04, 7.20, V1, M["Int_Floor_LobbyTile"], 1.0),    # F2 Central N-S Corridor
        (10.04, U1, 7.20, 13.20, M["Int_Floor_Carpet"], 1.0),      # Senior Project Engineer Office
        (10.04, 12.80, 13.20, 17.78, M["Int_Floor_LobbyTile"], 1.0), # F2 Stairwell Lobby Alcove
        (10.04, U1, 17.78, V1, M["Int_Floor_Carpet"], 1.0),        # Director of Utilities Office
    ]
    for fu0, fu1, fv0, fv1, fmat, uvs in f2_floors:
        mb_slab.add_box(fu0, fv0, 4.032, fu1, fv1, Z_F2, fmat, uvs)

    # ==========================================================================
    # B. ACOUSTIC DROP CEILINGS + RECESSED LED TROFFERS + NATIVE INVISIBLE LIGHTS
    # ==========================================================================
    # Floor 1 Ceiling (Z=3.30..3.34m) — stops strictly at stairwell wall outer faces u=12.80, v=13.20, v=17.78!
    mb_c1.add_box(U0, V0, Z_C1, 12.80, V1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 0.6)
    mb_c1.add_box(12.80, V0, Z_C1, U1, 13.20, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 0.6)
    mb_c1.add_box(12.80, 17.78, Z_C1, U1, V1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 0.6)
    # East Entry Pavilion Ceiling (Z=3.30..3.34m)
    mb_c1.add_box(WALL_U1 + 0.064, PAV_IV0, Z_C1, PAV_IU1, PAV_IV1, Z_C1 + 0.04, M["Int_Ceiling_ACT"], 0.6)

    # Floor 2 Ceiling (Z=7.20..7.24m) — full ceiling across F2 including top of stairwell!
    mb_c2.add_box(U0, V0, Z_C2, U1, V1, Z_C2 + 0.04, M["Int_Ceiling_ACT"], 0.6)

    # F1 Luminaires + Native Invisible Cycles AREA Lights
    f1_lights = [
        (19.35, 10.01, 95.0, "L_F1_Vestibule"),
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
                       doors=[], baseboard_sides=(False, True), tile_sides=(True, False))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 7.71, 6.07 + 0.07, 10.64, Z_F1, Z_C1, M,
                       doors=[(7.80, 8.76, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, V0, 6.64, Z_F1, Z_C1, M,
                       doors=[(4.90, 5.90, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, V1, Z_F1, Z_C1, M,
                       doors=[(13.75, 14.72, Z_F1 + 2.14, "steel"), (18.40, 19.34, Z_F1 + 2.14, "vision")],
                       baseboard_sides=(True, True), skip_pos=[(17.60, 17.82)])

    # E-W Partitions F1 (butt-jointed cleanly against N-S walls!)
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 4.67, U0, 7.64, Z_F1, Z_C1, M,
                       doors=[(2.60, 3.52, Z_F1 + 2.14, "solid"), (4.55, 5.47, Z_F1 + 2.14, "solid")],
                       baseboard_sides=(False, True), tile_sides=(True, False), skip_neg=[(3.92, 4.12)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 6.07, U0, 7.64, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 10.71, U0, 7.64, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 6.71, 10.18, U1, Z_F1, Z_C1, M,
                       doors=[(11.20, 12.16, Z_F1 + 2.14, "vision")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, U0, 12.80, Z_F1, Z_C1, M,
                       doors=[(8.15, 9.75, Z_F1 + 2.25, "open")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, 12.94, U1, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 12.94, U1, Z_F1, Z_C1, M,
                       doors=[], baseboard_sides=(True, True))
    # Stairwell enclosure walls between F1 ceiling & F2 floor (Z_C1..Z_F2) so stair shaft is 100% seamless!
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, 17.64, Z_C1, Z_F2, M, baseboard_sides=(False, False))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, 12.94, U1, Z_C1, Z_F2, M, baseboard_sides=(False, False))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 12.94, U1, Z_C1, Z_F2, M, baseboard_sides=(False, False))

    # Perimeter baseboards F1 (tile wainscot in SW Restrooms, standard dark baseboard everywhere else)
    add_perimeter_baseboard(mb_trim, "v", V0, +1, U0, 7.64, Z_F1, M, skip_spans=[(3.92, 4.12)], is_tile=True)
    add_perimeter_baseboard(mb_trim, "v", V0, +1, 7.78, U1, Z_F1, M, skip_spans=[(8.20, 9.62), (10.02, 10.20)])
    add_perimeter_baseboard(mb_trim, "v", V1, -1, U0, U1, Z_F1, M, skip_spans=[(12.78, 12.96)])
    add_perimeter_baseboard(mb_trim, "u", U0, +1, V0, 4.60, Z_F1, M, is_tile=True)
    add_perimeter_baseboard(mb_trim, "u", U0, +1, 4.74, V1, Z_F1, M, skip_spans=[(5.98, 6.16), (10.62, 10.80), (11.32, 12.66), (13.18, 13.36)])
    add_perimeter_baseboard(mb_trim, "u", U1, -1, V0, V1, Z_F1, M, skip_spans=[(6.62, 6.80), (8.20, 11.80), (13.18, 13.36), (17.62, 17.80)])
    # Pavilion interior baseboards
    add_perimeter_baseboard(mb_trim, "v", PAV_IV0, +1, WALL_U1 + 0.064, PAV_IU1, Z_F1, M)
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
                       skip_pos=[(7.16, 7.38)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, 7.34, 13.20, Z_F2, Z_C2, M,
                       doors=[(9.80, 10.75, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 10.11, 17.78, V1, Z_F2, Z_C2, M,
                       doors=[(19.10, 20.06, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "u", 12.87, 13.34, 17.64, Z_F2, Z_C2, M,
                       doors=[(15.80, 16.78, Z_F2 + 2.14, "steel")], baseboard_sides=(True, True))
    # E-W Partitions F2
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 5.31, U0, 7.64, Z_F2, Z_C2, M, baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 11.51, U0, 7.64, Z_F2, Z_C2, M, baseboard_sides=(True, True))
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 7.27, 7.78, U1, Z_F2, Z_C2, M,
                       doors=[(8.35, 9.45, Z_F2 + 2.14, "vision")], baseboard_sides=(True, True),
                       skip_pos=[(10.00, 10.22)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 13.27, 10.18, U1, Z_F2, Z_C2, M, baseboard_sides=(True, True),
                       skip_pos=[(12.76, 12.98)])
    add_partition_wall(mb_wall, mb_trim, mb_glass, "v", 17.71, 10.18, U1, Z_F2, Z_C2, M, baseboard_sides=(True, True),
                       skip_neg=[(12.76, 12.98)])

    # Perimeter baseboards F2
    add_perimeter_baseboard(mb_trim, "v", V0, +1, U0, U1, Z_F2, M, skip_spans=[(7.62, 7.80)])
    add_perimeter_baseboard(mb_trim, "v", V1, -1, U0, U1, Z_F2, M, skip_spans=[(7.62, 7.80), (10.02, 10.20)])
    add_perimeter_baseboard(mb_trim, "u", U0, +1, V0, V1, Z_F2, M, skip_spans=[(5.22, 5.40), (11.42, 11.60)])
    add_perimeter_baseboard(mb_trim, "u", U1, -1, V0, V1, Z_F2, M, skip_spans=[(7.18, 7.36), (13.18, 17.80)])

    # Build Stairwell
    build_stairwell(mb_stair, M)

    # Illuminated EXIT signs above corridor exit doors (F1 & F2)
    for eu, ev, ez in [(8.91, V0 + 0.04, 2.72), (U0 + 0.04, 12.00, 2.72), (12.76, 14.24, 2.72), (12.76, 16.30, 6.55)]:
        mb_trim.add_box(eu - 0.16, ev - 0.04, ez, eu + 0.16, ev + 0.04, ez + 0.18, M["Int_Exit_Sign"])

    # ==========================================================================
    # E. FLOOR 1 MUSEUM-GRADE ROOM FURNISHINGS
    # ==========================================================================
    # 1. East Entry Vestibule (u=18.06..20.71, v=7.08..12.94)
    # Wall-mounted Purdue UPOF Building Directory & Emergency Map (10mm proud of bezel!)
    mb_f1.add_box(WALL_U1 + 0.066, 11.75, 1.25, WALL_U1 + 0.10, 12.75, 1.95, M["Ext_Dark_Bronze"])
    mb_f1.add_uv_panel((WALL_U1 + 0.110, 11.79, 1.29), (WALL_U1 + 0.110, 12.71, 1.29),
                       (WALL_U1 + 0.110, 12.71, 1.91), (WALL_U1 + 0.110, 11.79, 1.91), M["Tex_Directory_Map"])
    # Visitor Sign-In Console on west wall south of opening (u=18.30, v=7.65)
    mb_f1.add_box(18.12, 7.25, Z_F1, 18.60, 8.10, Z_F1 + 0.88, M["Int_Wood_Maple"])
    mb_f1.add_box(18.10, 7.22, Z_F1 + 0.88, 18.63, 8.13, Z_F1 + 0.92, M["Int_Counter_Granite"])
    # Sculpted planters flanking entry vestibule
    add_sculpted_planter(mb_f1, 20.30, 7.50, Z_F1, M)
    add_sculpted_planter(mb_f1, 20.30, 12.50, Z_F1, M)

    # 2. Reception Lobby (u=10.20..17.72, v=6.78..13.20)
    # Reception desk facing east toward entry vestibule (u=13.5..14.3, v=8.6..11.4)
    mb_f1.add_box(13.55, 8.70, Z_F1, 14.35, 11.30, Z_F1 + 0.74, M["Int_Wood_Maple"])
    mb_f1.add_box(14.12, 8.66, Z_F1 + 0.74, 14.42, 11.34, Z_F1 + 1.08, M["Int_Wood_Walnut"])
    mb_f1.add_box(14.08, 8.64, Z_F1 + 1.08, 14.46, 11.36, Z_F1 + 1.12, M["Int_Counter_Granite"])
    # Receptionist ergonomic chair & monitor on desk (screen 10mm proud!)
    add_ergonomic_chair(mb_f1, 13.05, 10.00, Z_F1, 0.0, M, seat_mat=M["Int_Fabric_Blue"])
    mb_f1.add_box(13.86, 9.72, Z_F1 + 0.74, 13.94, 10.28, Z_F1 + 1.12, M["Int_Plastic_Dark"])
    mb_f1.add_uv_panel((13.850, 10.26, Z_F1 + 0.77), (13.850, 9.74, Z_F1 + 0.77),
                       (13.850, 9.74, Z_F1 + 1.09), (13.850, 10.26, Z_F1 + 1.09), M["Tex_SCADA_Trend"])
    # Visitor waiting sofa/chairs & coffee table along north lobby wall (v=12.60)
    for vu in (14.40, 15.55, 16.70):
        mb_f1.add_box(vu - 0.34, 12.22, Z_F1 + 0.04, vu + 0.34, 12.92, Z_F1 + 0.44, M["Int_Fabric_Blue"])
        mb_f1.add_box(vu - 0.34, 12.78, Z_F1 + 0.44, vu + 0.34, 12.96, Z_F1 + 0.86, M["Int_Fabric_Blue"])
        for lx in (-0.28, 0.28):
            for ly in (12.28, 12.88):
                mb_f1.add_cylinder(vu + lx, ly, Z_F1, Z_F1 + 0.04, 0.022, 0.022, 8, M["Int_Chrome"])
    # Coffee table in front of visitor seating
    mb_f1.add_box(14.85, 11.20, Z_F1 + 0.42, 16.25, 11.82, Z_F1 + 0.46, M["Int_Wood_Walnut"])
    for lx in (14.94, 16.16):
        for ly in (11.28, 11.74):
            mb_f1.add_cylinder(lx, ly, Z_F1, Z_F1 + 0.42, 0.020, 0.020, 8, M["Int_Chrome"])
    # Wall-mounted Purdue District Energy Dashboard Display on lobby north wall (10mm proud!)
    mb_f1.add_box(14.65, 13.14, 1.48, 16.45, 13.19, 2.52, M["Int_Plastic_Dark"])
    mb_f1.add_uv_panel((16.40, 13.130, 1.53), (14.70, 13.130, 1.53),
                       (14.70, 13.130, 2.47), (16.40, 13.130, 2.47), M["Tex_SCADA_Map"])

    # 3. Room 102 — Main Conference & Contractor Pre-Bid Room (u=10.18..17.72, v=0.42..6.64)
    # Large walnut conference table (u=12.10..16.10, v=2.70..4.30)
    mb_f1.add_box(12.15, 2.75, Z_F1 + 0.72, 16.05, 4.25, Z_F1 + 0.77, M["Int_Wood_Walnut"])
    # Sculpted dual steel pedestal bases
    for pu in (13.05, 15.15):
        mb_f1.add_box(pu - 0.14, 3.05, Z_F1 + 0.04, pu + 0.14, 3.95, Z_F1 + 0.72, M["Int_Steel_Painted"])
        mb_f1.add_box(pu - 0.24, 2.95, Z_F1, pu + 0.24, 4.05, Z_F1 + 0.04, M["Int_Steel_Painted"])
    # 10 Ergonomic Conference Chairs (4 north, 4 south, 1 west, 1 east)
    for cu in (12.65, 13.60, 14.55, 15.50):
        add_ergonomic_chair(mb_f1, cu, 2.22, Z_F1, math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
        add_ergonomic_chair(mb_f1, cu, 4.78, Z_F1, -math.pi * 0.5, M, seat_mat=M["Int_Leather_Black"])
    add_ergonomic_chair(mb_f1, 11.62, 3.50, Z_F1, 0.0, M, seat_mat=M["Int_Leather_Black"])
    add_ergonomic_chair(mb_f1, 16.58, 3.50, Z_F1, math.pi, M, seat_mat=M["Int_Leather_Black"])
    # Credenza & 85" Presentation Display on North wall (v=6.64)
    mb_f1.add_box(13.00, 6.08, Z_F1, 16.20, 6.58, Z_F1 + 0.78, M["Int_Wood_Walnut"])
    mb_f1.add_box(12.96, 6.04, Z_F1 + 0.78, 16.24, 6.60, Z_F1 + 0.82, M["Int_Counter_Granite"])
    mb_f1.add_box(13.50, 6.56, 1.32, 15.70, 6.62, 2.56, M["Int_Plastic_Dark"])
    mb_f1.add_uv_panel((15.65, 6.550, 1.37), (13.55, 6.550, 1.37),
                       (13.55, 6.550, 2.51), (15.65, 6.550, 2.51), M["Tex_SCADA_Map"])
    # Glass Whiteboard on West wall of Room 102 (u=10.22, v=1.60..4.20)
    mb_f1.add_box(10.20, 1.60, 1.25, 10.235, 4.20, 2.45, M["Int_Whiteboard"])
    mb_f1.add_box(10.20, 1.60, 1.21, 10.28, 4.20, 1.25, M["Int_Stainless"])
    add_sculpted_planter(mb_f1, 17.25, 6.15, Z_F1, M)

    # 4. SW ADA Restrooms — Women's (u=0.42..3.95, v=0.42..4.60) & Men's (u=4.09..7.64, v=0.42..4.60)
    # Women's Vanity on North wall (v=4.58 facing south, u=0.55..2.35, 2 hollow recessed basins + mirror!)
    add_restroom_vanity(mb_f1, 0.55, 2.35, 4.58, -1, Z_F1, 2, M)
    # Women's 2 Floor-Anchored Toilet Stalls on East wall (u=3.92 facing west, v=0.50..3.45)
    for sv0, sv1 in [(0.55, 2.05), (2.05, 3.30)]:
        # Toilet centered in stall facing west (yaw = pi)
        add_sculpted_toilet(mb_f1, 3.56, 0.5 * (sv0 + sv1), Z_F1, math.pi, M)
        # Side ADA stainless grab bar
        mb_f1.add_horiz_cyl((3.86, sv0 + 0.15, Z_F1 + 0.86), (3.10, sv0 + 0.15, Z_F1 + 0.86), 0.018, 8, M["Int_Stainless"])
    # Women's Stall Partition Panels + Pedestals + Hinged Doors
    for pv in (2.05, 3.30):
        mb_f1.add_box(2.42, pv - 0.018, Z_F1 + 0.28, 3.92, pv + 0.018, Z_F1 + 1.98, M["Int_Stall_Partition"])
        mb_f1.add_cylinder(2.48, pv, Z_F1, Z_F1 + 0.28, 0.022, 0.022, 10, M["Int_Stainless"])
    # Front stall pilasters & hinged doors (keep far stall closed with latch, swing near ADA stall door open 60 deg to showcase sculpted 2-piece toilet!)
    mb_f1.add_box(2.39, 0.50, Z_F1, 2.45, 0.72, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(2.39, 1.95, Z_F1, 2.45, 2.15, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(2.39, 3.22, Z_F1, 2.45, 3.40, Z_F1 + 2.04, M["Int_Stall_Partition"])
    # Stall 1 (south ADA stall) hinged door swung inward 55 deg so sculpted 2-piece porcelain toilet & grab bar are visible!
    mb_f1.add_rotated_box(2.74, 1.08, Z_F1 + 1.13, 0.04, 1.04, 1.70, math.radians(55.0), M["Int_Stall_Partition"])
    # Stall 2 (north stall) closed hinged door with chrome latch
    mb_f1.add_box(2.40, 2.19, Z_F1 + 0.28, 2.44, 3.18, Z_F1 + 1.98, M["Int_Stall_Partition"])
    mb_f1.add_box(2.36, 3.08, Z_F1 + 1.05, 2.40, 3.14, Z_F1 + 1.15, M["Int_Chrome"])
    # Paper towel dispenser & stainless waste bin in Women's RR
    mb_f1.add_box(0.45, 3.20, Z_F1 + 1.12, 0.56, 3.55, Z_F1 + 1.54, M["Int_Stainless"])
    mb_f1.add_box(0.46, 3.18, Z_F1, 0.74, 3.58, Z_F1 + 0.62, M["Int_Stainless"])

    # Men's Vanity on North wall (v=4.58 facing south, u=5.70..7.50, 2 hollow recessed basins + mirror!)
    add_restroom_vanity(mb_f1, 5.70, 7.50, 4.58, -1, Z_F1, 2, M)
    # Men's ADA Toilet Stall in SE corner (u=6.05..7.62, v=0.50..2.10)
    add_sculpted_toilet(mb_f1, 7.25, 1.30, Z_F1, math.pi, M)
    mb_f1.add_box(6.05, 2.08, Z_F1 + 0.28, 7.62, 2.12, Z_F1 + 1.98, M["Int_Stall_Partition"])
    mb_f1.add_box(6.02, 0.50, Z_F1, 6.08, 0.72, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(6.02, 2.00, Z_F1, 6.08, 2.20, Z_F1 + 2.04, M["Int_Stall_Partition"])
    mb_f1.add_box(6.03, 0.76, Z_F1 + 0.28, 6.07, 1.96, Z_F1 + 1.98, M["Int_Stall_Partition"])
    mb_f1.add_box(5.99, 1.84, Z_F1 + 1.05, 6.03, 1.90, Z_F1 + 1.15, M["Int_Chrome"])
    mb_f1.add_horiz_cyl((7.56, 0.68, Z_F1 + 0.86), (6.68, 0.68, Z_F1 + 0.86), 0.018, 8, M["Int_Stainless"])
    # Men's Sculpted Wall-Hung Porcelain Urinal + Privacy Screen on West wall (u=4.12, v=2.20..3.60)
    for uv_p in (2.55, 3.35):
        mb_f1.add_box(4.12, uv_p - 0.18, Z_F1 + 0.55, 4.42, uv_p + 0.18, Z_F1 + 1.22, M["Int_Porcelain"])
        mb_f1.add_cylinder(4.24, uv_p, Z_F1 + 1.22, Z_F1 + 1.36, 0.022, 0.022, 10, M["Int_Chrome"])
    mb_f1.add_box(4.12, 2.94, Z_F1 + 0.52, 4.62, 2.97, Z_F1 + 1.65, M["Int_Stall_Partition"])

    # 5. Staff Breakroom & Kitchenette (u=0.42..7.64, v=6.14..10.64)
    # Full Kitchenette Counter along South wall (v=6.16..6.80, u=1.40..5.80) with TRUE RECESSED STAINLESS SINK!
    mb_f1.add_box(1.40, 6.16, Z_F1, 5.80, 6.78, Z_F1 + 0.86, M["Int_Wood_Maple"])
    # Granite counter split cleanly around sink u=3.10..3.90, v=6.28..6.70!
    mb_f1.add_box(1.38, 6.16, Z_F1 + 0.86, 3.10, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.90, 6.16, Z_F1 + 0.86, 5.82, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.10, 6.16, Z_F1 + 0.86, 3.90, 6.28, Z_F1 + 0.90, M["Int_Counter_Granite"])
    mb_f1.add_box(3.10, 6.70, Z_F1 + 0.86, 3.90, 6.80, Z_F1 + 0.90, M["Int_Counter_Granite"])
    # True hollow recessed stainless steel sink basin + chrome gooseneck faucet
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
    # Subway tile backsplash & Upper wall maple cabinets + crisp stainless door/drawer bar pulls!
    mb_f1.add_box(1.40, 6.16, Z_F1 + 0.90, 5.80, 6.185, Z_F1 + 1.48, M["Int_Tile_Subway"], 1.5)
    mb_f1.add_box(1.40, 6.16, Z_F1 + 1.48, 5.80, 6.52, Z_F1 + 2.24, M["Int_Wood_Maple"])
    for pu in (1.75, 2.35, 2.95, 3.55, 4.15, 4.75, 5.35):
        # Base cabinet stainless pulls
        mb_f1.add_box(pu - 0.012, 6.78, Z_F1 + 0.58, pu + 0.012, 6.81, Z_F1 + 0.74, M["Int_Stainless"])
        # Upper cabinet stainless pulls
        mb_f1.add_box(pu - 0.012, 6.52, Z_F1 + 1.56, pu + 0.012, 6.55, Z_F1 + 1.72, M["Int_Stainless"])
    # Stainless double-door refrigerator at east end of counter (u=5.90..6.78, v=6.16..6.92)
    mb_f1.add_box(5.90, 6.16, Z_F1, 6.78, 6.88, Z_F1 + 1.88, M["Int_Stainless"])
    mb_f1.add_box(6.28, 6.89, Z_F1 + 0.92, 6.31, 6.94, Z_F1 + 1.52, M["Int_Chrome"])
    mb_f1.add_box(6.37, 6.89, Z_F1 + 0.92, 6.40, 6.94, Z_F1 + 1.52, M["Int_Chrome"])
    # Countertop microwave & sculpted C-frame commercial coffee brewer with visible glass carafe!
    mb_f1.add_box(1.65, 6.24, Z_F1 + 0.90, 2.25, 6.64, Z_F1 + 1.24, M["Int_Stainless"])
    mb_f1.add_box(1.70, 6.64, Z_F1 + 0.95, 2.08, 6.66, Z_F1 + 1.19, M["Int_Plastic_Dark"])
    mb_f1.add_box(4.42, 6.24, Z_F1 + 0.90, 4.78, 6.38, Z_F1 + 1.30, M["Int_Plastic_Dark"])
    mb_f1.add_box(4.42, 6.38, Z_F1 + 0.90, 4.78, 6.60, Z_F1 + 0.94, M["Int_Plastic_Dark"])
    mb_f1.add_box(4.42, 6.38, Z_F1 + 1.18, 4.78, 6.60, Z_F1 + 1.30, M["Int_Stainless"])
    mb_f1.add_cylinder(4.60, 6.49, Z_F1 + 0.942, Z_F1 + 1.13, 0.085, 0.072, 16, M["Glazing_Clear"])
    mb_f1.add_cylinder(4.60, 6.49, Z_F1 + 0.954, Z_F1 + 1.04, 0.068, 0.064, 16, M["Ext_Dark_Bronze"])
    # Two Breakroom Café Tables with 4 Contoured Chairs Each!
    for tu in (2.30, 5.20):
        mb_f1.add_cylinder(tu, 8.95, Z_F1, Z_F1 + 0.03, 0.28, 0.28, 16, M["Int_Steel_Painted"])
        mb_f1.add_cylinder(tu, 8.95, Z_F1 + 0.03, Z_F1 + 0.72, 0.04, 0.04, 12, M["Int_Chrome"])
        mb_f1.add_cylinder(tu, 8.95, Z_F1 + 0.72, Z_F1 + 0.76, 0.56, 0.56, 24, M["Int_Wood_Maple"])
        for ci in range(4):
            ang = ci * math.pi * 0.5 + 0.4
            cx = tu + 0.80 * math.cos(ang)
            cy = 8.95 + 0.80 * math.sin(ang)
            add_ergonomic_chair(mb_f1, cx, cy, Z_F1, ang + math.pi, M, seat_mat=M["Int_Fabric_Blue"])

    # 6. Floor 1 NW Operations & Maintenance Cubicle Bullpen (u=0.42..12.80, v=13.34..23.62)
    # Two neat pods of 3 workstations each (6 total) with acoustic fabric divider panels & trim caps!
    for pod_u in (3.10, 8.80):
        # Central N-S spine acoustic partition panel (Z=0.20..1.42)
        mb_f1.add_box(pod_u - 0.03, 15.20, Z_F1, pod_u + 0.03, 21.80, Z_F1 + 1.38, M["Int_Fabric_Panel"])
        mb_f1.add_box(pod_u - 0.036, 15.20, Z_F1 + 1.38, pod_u + 0.036, 21.80, Z_F1 + 1.42, M["Int_Steel_Painted"])
        for row_v in (16.30, 18.50, 20.70):
            # Divider wings between desks
            mb_f1.add_box(pod_u - 1.40, row_v - 1.10, Z_F1, pod_u - 0.04, row_v - 1.04, Z_F1 + 1.38, M["Int_Fabric_Panel"])
            mb_f1.add_box(pod_u + 0.04, row_v - 1.10, Z_F1, pod_u + 1.40, row_v - 1.04, Z_F1 + 1.38, M["Int_Fabric_Panel"])
            # West-side workstation facing East (+u, yaw=0)
            add_workstation(mb_f1, pod_u - 0.55, row_v, Z_F1, 0.0, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                            wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Leather_Black"])
            # East-side workstation facing West (-u, yaw=pi)
            add_workstation(mb_f1, pod_u + 0.55, row_v, Z_F1, math.pi, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"],
                            wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Leather_Black"])
    # Open-front hollow supply bookcases along south bullpen wall (v=13.60)
    add_hollow_bookcase(mb_f1, 2.20, 13.56, Z_F1, math.pi * 0.5, M, width=1.40, wood_mat=M["Int_Steel_Painted"])
    add_hollow_bookcase(mb_f1, 4.10, 13.56, Z_F1, math.pi * 0.5, M, width=1.40, wood_mat=M["Int_Steel_Painted"])

    # 7. Building Deputy Office 100.07 (u=12.94..17.72, v=17.78..23.62)
    add_workstation(mb_f1, 15.60, 21.30, Z_F1, math.pi * 0.5, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Wood_Walnut"], chair_mat=M["Int_Leather_Black"])
    add_ergonomic_chair(mb_f1, 15.05, 19.65, Z_F1, math.pi * 0.5, M, seat_mat=M["Int_Fabric_Blue"])
    add_ergonomic_chair(mb_f1, 16.15, 19.65, Z_F1, math.pi * 0.5, M, seat_mat=M["Int_Fabric_Blue"])
    add_hollow_bookcase(mb_f1, 13.18, 21.60, Z_F1, 0.0, M, width=1.50, wood_mat=M["Int_Wood_Walnut"])
    add_sculpted_planter(mb_f1, 17.22, 18.25, Z_F1, M)

    # ==========================================================================
    # F. FLOOR 2 MUSEUM-GRADE ROOM FURNISHINGS
    # ==========================================================================
    # 1. BAS / SCADA Campus Utility Control & Monitoring Room (u=7.78..17.72, v=0.42..7.20)
    # 3-Panel Giant Wall-Mounted SCADA Telemetry Video Wall on North wall (v=7.16, u=10.60..16.60)
    for k, smat in enumerate([M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"]]):
        vu0 = 10.65 + k * 2.02
        vu1 = vu0 + 1.90
        mb_f2.add_box(vu0, 7.12, Z_F2 + 1.25, vu1, 7.18, Z_F2 + 2.38, M["Int_Plastic_Dark"])
        mb_f2.add_uv_panel((vu1 - 0.04, 7.110, Z_F2 + 1.29), (vu0 + 0.04, 7.110, Z_F2 + 1.29),
                           (vu0 + 0.04, 7.110, Z_F2 + 2.34), (vu1 - 0.04, 7.110, Z_F2 + 2.34), smat)
    # Dual-Operator Curved/Angled SCADA Consoles facing North toward Video Wall!
    add_workstation(mb_f2, 11.75, 4.10, Z_F2, math.pi * 0.5 - 0.12, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    add_workstation(mb_f2, 13.70, 3.90, Z_F2, math.pi * 0.5, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    add_workstation(mb_f2, 15.65, 4.10, Z_F2, math.pi * 0.5 + 0.12, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Steel_Painted"], chair_mat=M["Int_Leather_Black"])
    # Telemetry Server Rack & Engineering Binder Bookcase along West wall of SCADA room (u=7.84)
    for rv in (1.40, 2.30):
        mb_f2.add_box(7.84, rv - 0.34, Z_F2, 8.64, rv + 0.34, Z_F2 + 2.10, M["Int_Plastic_Dark"])
        mb_f2.add_box(8.64, rv - 0.30, Z_F2 + 0.10, 8.67, rv + 0.30, Z_F2 + 2.00, M["Int_Steel_Painted"])
    add_hollow_bookcase(mb_f2, 8.05, 4.50, Z_F2, 0.0, M, width=1.60, wood_mat=M["Int_Steel_Painted"])

    # 2. Utilities Engineering Open Workstation Studio (u=0.42..7.64, v=11.58..23.62)
    # 6 Engineering CAD Workstations along West & East bays + Central Blueprint Review Table!
    for rv in (13.40, 16.40, 19.40, 22.10):
        add_workstation(mb_f2, 1.85, rv, Z_F2, math.pi, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                        wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
    for rv in (17.20, 20.60):
        add_workstation(mb_f2, 6.15, rv, Z_F2, 0.0, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"],
                        wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
    # Central Layout / Blueprint Review Table (u=3.55..4.65, v=14.80..18.20)
    mb_f2.add_box(3.55, 14.80, Z_F2 + 0.88, 4.65, 18.20, Z_F2 + 0.93, M["Int_Wood_Maple"])
    for lu in (3.64, 4.56):
        for lv in (14.90, 16.50, 18.10):
            mb_f2.add_cylinder(lu, lv, Z_F2, Z_F2 + 0.88, 0.024, 0.024, 10, M["Int_Steel_Painted"])
    # Open rolled blueprint sheet on review table
    mb_f2.add_box(3.72, 15.60, Z_F2 + 0.932, 4.48, 17.30, Z_F2 + 0.938, M["Int_Paper_White"])
    mb_f2.add_horiz_cyl((3.85, 15.10, Z_F2 + 0.96), (4.45, 15.10, Z_F2 + 0.96), 0.028, 12, M["Int_Paper_White"])

    # 3. Plan / Blueprint Archive & Large-Format Plotter Room (u=0.42..7.64, v=5.38..11.44)
    # Wide-format Architectural Roll Plotter (u=1.60..3.10, v=7.00..7.70)
    mb_f2.add_box(1.60, 7.15, Z_F2 + 0.82, 3.10, 7.62, Z_F2 + 1.12, M["Int_Steel_Painted"])
    mb_f2.add_box(1.66, 7.20, Z_F2 + 1.12, 3.04, 7.56, Z_F2 + 1.18, M["Int_Plastic_Dark"])
    for lu in (1.72, 2.98):
        mb_f2.add_box(lu - 0.03, 7.22, Z_F2 + 0.06, lu + 0.03, 7.54, Z_F2 + 0.82, M["Int_Steel_Painted"])
        mb_f2.add_box(lu - 0.04, 7.05, Z_F2, lu + 0.04, 7.72, Z_F2 + 0.06, M["Int_Steel_Painted"])
    # Hanging printed blueprint sheet emerging from plotter
    mb_f2.add_box(1.85, 7.62, Z_F2 + 0.45, 2.85, 7.64, Z_F2 + 0.92, M["Int_Paper_White"])
    # Steel Flat-File Blueprint Drawer Cabinets along South wall (v=5.44..6.34)
    for fu in (1.70, 3.40, 5.10):
        mb_f2.add_box(fu - 0.72, 5.44, Z_F2, fu + 0.72, 6.32, Z_F2 + 0.94, M["Int_Steel_Painted"])
        for di in range(5):
            dz = Z_F2 + 0.12 + di * 0.165
            mb_f2.add_box(fu - 0.25, 6.32, dz, fu + 0.25, 6.35, dz + 0.025, M["Int_Stainless"])
    # Tall Open-Front Hollow Archive Bookcases along North wall (v=11.18)
    add_hollow_bookcase(mb_f2, 2.40, 11.18, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Steel_Painted"])
    add_hollow_bookcase(mb_f2, 4.60, 11.18, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Steel_Painted"])

    # 4. Mechanical / Electrical / BAS Server Room (u=0.42..7.64, v=0.42..5.24)
    # 3 42U IT / BAS Network Server Racks with side-by-side status strips
    for ru in (1.50, 2.50, 3.50):
        mb_f2.add_box(ru - 0.36, 1.50, Z_F2, ru + 0.36, 2.45, Z_F2 + 2.15, M["Int_Plastic_Dark"])
        mb_f2.add_box(ru - 0.32, 2.45, Z_F2 + 0.08, ru + 0.32, 2.48, Z_F2 + 2.08, M["Int_Steel_Painted"])
        for sz in (0.45, 0.85, 1.25, 1.65):
            mb_f2.add_box(ru - 0.24, 2.48, Z_F2 + sz, ru + 0.24, 2.50, Z_F2 + sz + 0.025, M["Int_Safety_Yellow"])
    # Wall-mounted Siemens/Square-D Electrical Switchgear & Breaker Panels on North wall (v=5.20)
    for pu in (1.60, 2.85, 4.10):
        mb_f2.add_box(pu - 0.42, 4.92, Z_F2 + 0.72, pu + 0.42, 5.20, Z_F2 + 2.15, M["Int_Steel_Painted"])
        mb_f2.add_box(pu - 0.14, 4.90, Z_F2 + 1.55, pu + 0.14, 4.92, Z_F2 + 1.78, M["Int_Safety_Yellow"])
    # Insulated galvanized HVAC Supply/Return Duct Risers in SE corner (u=5.5..7.0, v=0.8..2.2)
    mb_f2.add_box(5.65, 0.85, Z_F2, 6.45, 1.65, Z_C2, M["Ext_RTU_Galv"])
    mb_f2.add_cylinder(6.95, 1.25, Z_F2, Z_C2, 0.26, 0.26, 16, M["Ext_RTU_Galv"])
    # Red Fire Extinguisher mounted near door
    mb_f2.add_cylinder(7.38, 3.40, Z_F2 + 0.70, Z_F2 + 1.25, 0.08, 0.08, 14, M["Int_Safety_Red"])

    # 5. Director of Utilities Engineering Office (u=10.18..17.72, v=17.78..23.62)
    add_workstation(mb_f2, 15.20, 21.30, Z_F2, math.pi * 0.5, M, M["Tex_SCADA_Map"], M["Tex_SCADA_Trend"],
                    wood_mat=M["Int_Wood_Walnut"], chair_mat=M["Int_Leather_Black"])
    # Small round executive conference table + 4 chairs in west half of Director's office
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

    # 6. Senior Project Engineer Office (u=10.18..17.72, v=7.34..13.20)
    add_workstation(mb_f2, 15.10, 10.20, Z_F2, 0.0, M, M["Tex_SCADA_Trend"], M["Tex_SCADA_Map"],
                    wood_mat=M["Int_Wood_Maple"], chair_mat=M["Int_Fabric_Blue"])
    add_ergonomic_chair(mb_f2, 12.70, 9.65, Z_F2, 0.0, M, seat_mat=M["Int_Fabric_Blue"])
    add_ergonomic_chair(mb_f2, 12.70, 10.75, Z_F2, 0.0, M, seat_mat=M["Int_Fabric_Blue"])
    add_hollow_bookcase(mb_f2, 13.80, 12.96, Z_F2, -math.pi * 0.5, M, width=1.60, wood_mat=M["Int_Wood_Maple"])
    mb_f2.add_box(12.20, 7.40, Z_F2 + 1.15, 15.20, 7.44, Z_F2 + 2.35, M["Int_Whiteboard"])
    add_sculpted_planter(mb_f2, 17.20, 7.80, Z_F2, M)

    # Build all interior meshes
    for mb in (mb_slab, mb_wall, mb_trim, mb_glass, mb_stair, mb_c1, mb_c2, mb_f1, mb_f2):
        mb.build(coll, root)


# ==============================================================================
# 10. MAIN ENTRYPOINT — PURGE ALL FONTS/CURVES/CAMERAS/ORPHANS & SAVE .BLEND
# ==============================================================================
def main():
    sc, coll, root = reset_scene()
    M = make_materials()
    build_exterior_shell_and_roof(M, coll, root)
    build_slabs_ceilings_and_interiors(M, coll, root)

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
