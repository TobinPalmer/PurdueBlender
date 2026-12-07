"""
Second-Pass Modular Asset Builder — Rank 65:
Arthur G. Hansen Life Sciences Research Building (HANS)
Building ID: hansen_life_sciences (Purdue GIS FID 237, 201 S. University St.)
Architect: Scholer Corporation (1983-1984)

Authoritative constraints reconciled from:
  - Official Purdue GIS FID 237 26-vertex footprint (IoU ~ 1.000)
  - 2018 Indiana 3DEP COPC LiDAR (main roof 18.75 m, 6 towers 21.05 m, SW penthouse 22.43 m,
    East canopy 4.00 m, West mechanical wing 5.05 m, SW loading dock 5.25 m)
  - 2023 Indiana 6-in orthophoto (all 6 towers, SW penthouse, 7 rooftop fume-hood exhaust arrays,
    L-shaped NW insulated duct, twin west blowers, SW loading dock)
  - Purdue eArchives item 1116 & Purdue Events 2022 East facade photos (warm terracotta-red brick,
    NO white limestone beltcourses, 6 dark-bronze horizontal-paneled towers, stepped-drop inverted-L
    horizontal ribbon windows on F2-F4, recessed dark ground floor, twin East vestibules + fascia)

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_hansen_life_sciences_second_pass.py < /dev/null
"""

import json
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Constants & Coordinate Frame (exact match to manifest + GIS FID 237)
# ---------------------------------------------------------------------------
BUILDING_ID = "hansen_life_sciences"
SCENE_NAME = "Building_hansen_life_sciences"
COLLECTION_NAME = "Asset_hansen_life_sciences"
ROOT_NAME = "AssetRoot_hansen_life_sciences"
OUT_BLEND = "modular/buildings/hansen_life_sciences.blend"
BASE_SLAB_JSON = "audit/hansen_life_sciences/base_slab_vertices.json"

# Dominant rotated local building grid (u = local East, v = local North)
GRID_CX = 9.0
GRID_CY = 2.0
GRID_THETA = math.radians(-1.2814)
COS_T = math.cos(GRID_THETA)
SIN_T = math.sin(GRID_THETA)


def uv_to_xy(u, v):
    """Transform orthogonal building-grid (u, v) to exact local campus (x, y)."""
    x = GRID_CX + u * COS_T - v * SIN_T
    y = GRID_CY + u * SIN_T + v * COS_T
    return x, y


def uv_to_vec(u, v, z):
    x, y = uv_to_xy(u, v)
    return Vector((x, y, z))


# Exact LiDAR + GIS vertical datums (meters, local Z = 0 at finished F1 / grade)
Z_BSMT_BOT = -4.262
Z_BSMT = -3.962
Z_F1 = 0.000
Z_F2 = 4.572
Z_F3 = 9.144
Z_F4 = 13.716
Z_ROOF_DECK = 18.288
Z_PARAPET = 18.750
Z_TOWER_WELL = 18.750
Z_TOWER_TOP = 21.050
Z_PENTHOUSE_TOP = 22.430
Z_EAST_CANOPY_TOP = 4.000
Z_WEST_WING_TOP = 5.050
Z_DOCK_TOP = 5.250

# Core brick envelope bounds in (u, v)
U_MIN = -22.42
U_MAX = 22.25
V_MIN = -20.05
V_MAX = 20.10
WALL_T = 0.34
DW_GAP = 0.028  # 28 mm clearance between exterior masonry inner face & interior drywall


# ---------------------------------------------------------------------------
# Mesh Bucket Builder (grouped cleanly by architectural system for portability & speed)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mat_names = []
        self.mat_index = {}

    def _mat_idx(self, mat_name):
        if mat_name not in self.mat_index:
            self.mat_index[mat_name] = len(self.mat_names)
            self.mat_names.append(mat_name)
        return self.mat_index[mat_name]

    def add_box_uv(self, u0, u1, v0, v1, z0, z1, mat_name):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self._mat_idx(mat_name)
        corners = [
            uv_to_vec(u0, v0, z0),
            uv_to_vec(u1, v0, z0),
            uv_to_vec(u1, v1, z0),
            uv_to_vec(u0, v1, z0),
            uv_to_vec(u0, v0, z1),
            uv_to_vec(u1, v0, z1),
            uv_to_vec(u1, v1, z1),
            uv_to_vec(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in corners]
        faces_idx = [
            (0, 3, 2, 1),  # bottom
            (4, 5, 6, 7),  # top
            (0, 1, 5, 4),  # south (-v)
            (2, 3, 7, 6),  # north (+v)
            (0, 4, 7, 3),  # west (-u)
            (1, 2, 6, 5),  # east (+u)
        ]
        for fi in faces_idx:
            f = self.bm.faces.new([vs[i] for i in fi])
            f.material_index = mi

    def add_quad_u(self, u, v0, v1, z0, z1, mat_name, face_pos=True, uv_rect=None):
        """Single-sheet 1-face quad perpendicular to U (East/West plane) - zero double glazing."""
        mi = self._mat_idx(mat_name)
        pts = [
            uv_to_vec(u, v0, z0),
            uv_to_vec(u, v1, z0),
            uv_to_vec(u, v1, z1),
            uv_to_vec(u, v0, z1),
        ]
        if not face_pos:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uv_rect is not None:
            uv_layer = self.bm.loops.layers.uv.verify()
            u_a, v_a, u_b, v_b = uv_rect
            coords = [(u_a, v_a), (u_b, v_a), (u_b, v_b), (u_a, v_b)]
            for loop, tc in zip(f.loops, coords):
                loop[uv_layer].uv = tc

    def add_quad_v(self, v, u0, u1, z0, z1, mat_name, face_pos=True, uv_rect=None):
        """Single-sheet 1-face quad perpendicular to V (North/South plane)."""
        mi = self._mat_idx(mat_name)
        pts = [
            uv_to_vec(u1, v, z0),
            uv_to_vec(u0, v, z0),
            uv_to_vec(u0, v, z1),
            uv_to_vec(u1, v, z1),
        ]
        if not face_pos:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uv_rect is not None:
            uv_layer = self.bm.loops.layers.uv.verify()
            u_a, v_a, u_b, v_b = uv_rect
            coords = [(u_a, v_a), (u_b, v_a), (u_b, v_b), (u_a, v_b)]
            for loop, tc in zip(f.loops, coords):
                loop[uv_layer].uv = tc

    def add_cyl_uv(self, uc, vc, z0, z1, r, mat_name, segs=16, r_top=None):
        if r_top is None:
            r_top = r
        mi = self._mat_idx(mat_name)
        bot_vs = []
        top_vs = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot_vs.append(self.bm.verts.new(uv_to_vec(uc + r * ca, vc + r * sa, z0)))
            top_vs.append(self.bm.verts.new(uv_to_vec(uc + r_top * ca, vc + r_top * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]])
            f.material_index = mi
            f.smooth = True
        fb = self.bm.faces.new(list(reversed(bot_vs)))
        fb.material_index = mi
        ft = self.bm.faces.new(top_vs)
        ft.material_index = mi

    def add_cyl_horiz_u(self, u0, u1, vc, zc, r, mat_name, segs=12):
        mi = self._mat_idx(mat_name)
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            v0s.append(self.bm.verts.new(uv_to_vec(u0, vc + r * ca, zc + r * sa)))
            v1s.append(self.bm.verts.new(uv_to_vec(u1, vc + r * ca, zc + r * sa)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]])
            f.material_index = mi
            f.smooth = True
        f0 = self.bm.faces.new(list(reversed(v0s)))
        f0.material_index = mi
        f1 = self.bm.faces.new(v1s)
        f1.material_index = mi

    def add_bar_uv(self, p0_uvz, p1_uvz, radius, mat_name, segs=8):
        """Arbitrary 3D sloped cylindrical bar/handrail between two (u,v,z) endpoints."""
        a = uv_to_vec(*p0_uvz)
        b = uv_to_vec(*p1_uvz)
        axis = b - a
        if axis.length < 1e-5:
            return
        zdir = axis.normalized()
        up = Vector((0, 0, 1)) if abs(zdir.z) < 0.95 else Vector((1, 0, 0))
        xdir = zdir.cross(up).normalized()
        ydir = zdir.cross(xdir).normalized()
        mi = self._mat_idx(mat_name)
        ring0, ring1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (xdir * math.cos(ang) + ydir * math.sin(ang)) * radius
            ring0.append(self.bm.verts.new(a + off))
            ring1.append(self.bm.verts.new(b + off))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
            f.material_index = mi
            f.smooth = True
        self.bm.faces.new(list(reversed(ring0))).material_index = mi
        self.bm.faces.new(ring1).material_index = mi

    def add_foliage_cluster_uv(self, uc, vc, zc, rx, ry, rz, mat_name, seed=1):
        """Irregular flat-shaded faceted organic leaf tuft (zero smooth cartoon balls!)."""
        rng = random.Random(seed)
        mi = self._mat_idx(mat_name)
        u_segs, v_segs = 7, 5
        rings = []
        v_bot = self.bm.verts.new(uv_to_vec(uc, vc, zc - rz * rng.uniform(0.75, 1.15)))
        v_top = self.bm.verts.new(uv_to_vec(uc, vc, zc + rz * rng.uniform(0.75, 1.20)))
        for j in range(1, v_segs):
            phi = -math.pi / 2 + math.pi * j / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for i in range(u_segs):
                a = 2.0 * math.pi * i / u_segs + rng.uniform(-0.18, 0.18)
                jit = rng.uniform(0.68, 1.28)
                ring.append(self.bm.verts.new(uv_to_vec(
                    uc + rx * jit * cp * math.cos(a),
                    vc + ry * jit * cp * math.sin(a),
                    zc + rz * jit * sp,
                )))
            rings.append(ring)
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            f = self.bm.faces.new([v_bot, rings[0][ni], rings[0][i]])
            f.material_index = mi
            f.smooth = False
            f2 = self.bm.faces.new([rings[-1][i], rings[-1][ni], v_top])
            f2.material_index = mi
            f2.smooth = False
        for r_idx in range(len(rings) - 1):
            r0, r1 = rings[r_idx], rings[r_idx + 1]
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                f = self.bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])
                f.material_index = mi
                f.smooth = False

    def add_sphere_uv(self, uc, vc, zc, rx, ry, rz, mat_name, u_segs=10, v_segs=7):
        mi = self._mat_idx(mat_name)
        rings = []
        v_bot = self.bm.verts.new(uv_to_vec(uc, vc, zc - rz))
        v_top = self.bm.verts.new(uv_to_vec(uc, vc, zc + rz))
        for j in range(1, v_segs):
            phi = -math.pi / 2 + math.pi * j / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for i in range(u_segs):
                a = 2.0 * math.pi * i / u_segs
                ring.append(self.bm.verts.new(uv_to_vec(
                    uc + rx * cp * math.cos(a),
                    vc + ry * cp * math.sin(a),
                    zc + rz * sp,
                )))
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

    def add_polygon_prism_xy(self, xy_pts, z0, z1, mat_name):
        """Extrude an exact campus-local XY polygon (e.g. exact 26-vertex GIS FID 237 slab)."""
        mi = self._mat_idx(mat_name)
        bot = [self.bm.verts.new(Vector((x, y, z0))) for x, y in xy_pts]
        top = [self.bm.verts.new(Vector((x, y, z1))) for x, y in xy_pts]
        n = len(xy_pts)
        # Ensure CCW for outward normals
        area = sum(xy_pts[i][0] * xy_pts[(i + 1) % n][1] - xy_pts[(i + 1) % n][0] * xy_pts[i][1] for i in range(n))
        if area < 0:
            bot.reverse()
            top.reverse()
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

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
# Pure-Python Packed Procedural Canvas Textures (ZERO external deps, 100% crisp)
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
    "6": ["01110","10000","11110","10001","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00010","01100"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    ":": ["00000","01100","01100","00000","01100","01100","00000"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "&": ["01100","10010","10100","01000","10101","10010","01101"],
    "(": ["00010","00100","01000","01000","01000","00100","00010"],
    ")": ["01000","00100","00010","00010","00010","00100","01000"],
    "|": ["00100","00100","00100","00100","00100","00100","00100"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


class PixelCanvas:
    """Fast pure-Python RGBA canvas (y=0 at top, flipped for Blender on pack)."""
    def __init__(self, w, h, bg=(20, 20, 24)):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 4)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x0, y0, x1, y1, col):
        r, g, b = col[0], col[1], col[2]
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        row_bytes = bytes([r, g, b, 255]) * (x1 - x0)
        stride = self.w * 4
        for y in range(y0, y1):
            off = y * stride + x0 * 4
            self.buf[off:off + (x1 - x0) * 4] = row_bytes

    def stroke_rect(self, x0, y0, x1, y1, col, lw=2):
        self.fill_rect(x0, y0, x1, y0 + lw, col)
        self.fill_rect(x0, y1 - lw, x1, y1, col)
        self.fill_rect(x0, y0, x0 + lw, y1, col)
        self.fill_rect(x1 - lw, y0, x1, y1, col)

    def fill_circle(self, cx, cy, rad, col, ring_only=False):
        r2 = rad * rad
        ri2 = max(0, (rad - 2.5)) ** 2
        for y in range(max(0, int(cy - rad - 1)), min(self.h, int(cy + rad + 2))):
            dy2 = (y - cy) ** 2
            for x in range(max(0, int(cx - rad - 1)), min(self.w, int(cx + rad + 2))):
                d2 = (x - cx) ** 2 + dy2
                if d2 <= r2 and (not ring_only or d2 >= ri2):
                    off = (y * self.w + x) * 4
                    self.buf[off:off + 4] = bytes([col[0], col[1], col[2], 255])

    def draw_text(self, text, cx, cy, scale, col, align="center"):
        s = text.upper()
        cw = 6 * scale
        tw = len(s) * cw - scale
        x0 = int(cx - tw / 2) if align == "center" else int(cx)
        y0 = int(cy - 3.5 * scale)
        for idx, ch in enumerate(s):
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            gx = x0 + idx * cw
            for r_i, row in enumerate(glyph):
                for c_i, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(gx + c_i * scale, y0 + r_i * scale,
                                       gx + (c_i + 1) * scale, y0 + (r_i + 1) * scale, col)

    def to_packed_image(self, name):
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True)
        # Flip vertically for Blender bottom-left UV origin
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
    textures = {}

    # 1. Purdue Monument Sign (exact match to purdue_hansen_event_photo_2022.jpg!)
    c = PixelCanvas(512, 340, bg=(14, 14, 16))
    c.fill_rect(0, 0, 512, 58, (186, 152, 86))
    c.fill_rect(0, 58, 512, 66, (36, 32, 26))
    c.fill_rect(0, 298, 512, 340, (186, 152, 86))
    c.fill_rect(22, 224, 490, 232, (186, 152, 86))
    c.draw_text("PURDUE UNIVERSITY", 256, 29, 3, (16, 15, 14))
    c.draw_text("HANSEN", 256, 102, 5, (242, 238, 228))
    c.draw_text("LIFE SCIENCES", 256, 150, 3, (236, 232, 222))
    c.draw_text("RESEARCH BUILDING", 256, 190, 3, (236, 232, 222))
    c.draw_text("CENTER FOR CANCER RESEARCH", 256, 262, 2, (230, 206, 146))
    textures["HANS_MonumentSign_Tex"] = c.to_packed_image("HANS_MonumentSign_Tex")

    # 2. East Main Lobby Directory & Purdue Institute for Cancer Research Wall Plaque
    c = PixelCanvas(640, 320, bg=(20, 22, 26))
    c.stroke_rect(10, 10, 630, 310, (188, 154, 88), lw=4)
    c.fill_rect(18, 18, 622, 74, (188, 154, 88))
    c.draw_text("HANSEN LIFE SCIENCES RESEARCH BUILDING", 320, 46, 2, (16, 16, 18))
    c.draw_text("PURDUE INSTITUTE FOR CANCER RESEARCH", 320, 100, 2, (218, 190, 126))
    rows = [
        "BSMT  NMR CORE  |  BIOSCIENCE IMAGING  |  VIVARIUM",
        "FL 1  MAIN LOBBY  |  ADMIN 100A-141  |  SEMINAR 105",
        "FL 2  CANCER BIOLOGY & PHARMACOLOGY WET LABS",
        "FL 3  BIOCHEMISTRY LABS  |  RESEARCH LOUNGE",
        "FL 4  TRANSLATIONAL ONCOLOGY  |  CORE MICROSCOPY",
    ]
    for i, row in enumerate(rows):
        yy = 136 + i * 33
        c.fill_rect(28, yy - 12, 612, yy + 14, (32, 36, 44))
        c.draw_text(row, 40, yy, 1, (232, 236, 242), align="left")
    textures["HANS_LobbyDonorWall_Tex"] = c.to_packed_image("HANS_LobbyDonorWall_Tex")

    # 3. Seminar Room Projection Screen (Fluorescence Microscopy & Dose-Response Chart)
    c = PixelCanvas(640, 320, bg=(16, 22, 32))
    c.fill_rect(0, 0, 640, 44, (26, 36, 52))
    c.fill_rect(0, 44, 640, 49, (194, 158, 86))
    c.draw_text("PURDUE CANCER RESEARCH - CELLULAR IMAGING", 320, 22, 2, (238, 240, 245))
    c.fill_rect(24, 66, 304, 296, (8, 12, 18))
    c.stroke_rect(24, 66, 304, 296, (72, 98, 134), lw=2)
    rng = random.Random(65)
    for _ in range(32):
        cx, cy, rad = rng.randint(46, 282), rng.randint(88, 274), rng.randint(8, 18)
        col = rng.choice([(40, 198, 162), (68, 138, 235), (225, 82, 118)])
        c.fill_circle(cx, cy, rad, col, ring_only=True)
        c.fill_circle(cx, cy, max(3, rad // 3), col, ring_only=False)
    c.fill_rect(328, 66, 616, 296, (22, 28, 40))
    c.stroke_rect(328, 66, 616, 296, (78, 102, 134), lw=2)
    c.draw_text("KINASE INHIBITION ASSAY", 472, 84, 2, (222, 228, 238))
    c.fill_rect(356, 266, 594, 269, (186, 198, 214))
    c.fill_rect(356, 106, 359, 269, (186, 198, 214))
    for k in range(18):
        bx = 368 + k * 12
        y1 = int(124 + 126 / (1.0 + math.exp(-(k - 7.5) * 0.55)))
        y2 = int(134 + 116 / (1.0 + math.exp(-(k - 10.5) * 0.48)))
        c.fill_rect(bx, y1, bx + 9, y1 + 5, (86, 215, 174))
        c.fill_rect(bx, y2, bx + 9, y2 + 5, (235, 185, 82))
    textures["HANS_Projection_Tex"] = c.to_packed_image("HANS_Projection_Tex")

    # 4. Research Poster / Molecular Oncology Corridor Poster
    c = PixelCanvas(480, 320, bg=(236, 238, 242))
    c.fill_rect(0, 0, 480, 56, (26, 28, 34))
    c.fill_rect(0, 56, 480, 64, (188, 152, 82))
    c.draw_text("HANSEN MOLECULAR ONCOLOGY", 240, 28, 2, (242, 242, 238))
    cols = [(16, 78, 152, 304), (172, 78, 308, 304), (328, 78, 464, 304)]
    hdrs = ["NMR DATA", "IMAGING", "CLINICAL"]
    hcols = [(48, 114, 178), (40, 148, 130), (172, 82, 74)]
    for (x0, y0, x1, y1), hd, hc in zip(cols, hdrs, hcols):
        c.fill_rect(x0, y0, x1, y1, (250, 250, 252))
        c.stroke_rect(x0, y0, x1, y1, (180, 186, 196), lw=2)
        c.fill_rect(x0, y0, x1, y0 + 26, hc)
        c.draw_text(hd, (x0 + x1) // 2, y0 + 13, 1, (255, 255, 255))
        for k in range(5):
            yy = y0 + 38 + k * 14
            c.fill_rect(x0 + 10, yy, x1 - 10 - (k % 3) * 18, yy + 6, (168, 174, 186))
        c.fill_rect(x0 + 10, y0 + 122, x1 - 10, y1 - 14, (228, 234, 240))
        for b in range(5):
            bh = 22 + ((b * 29 + x0) % 58)
            bx = x0 + 18 + b * 22
            c.fill_rect(bx, y1 - 18 - bh, bx + 14, y1 - 18, hc)
    textures["HANS_SafetyPoster_Tex"] = c.to_packed_image("HANS_SafetyPoster_Tex")

    return textures


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% portable, tuned for neutral daylight)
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

    # 1. Warm Terracotta / Pinkish-Red Purdue Brick (exact match to 2000s & 2022 Hansen photos!)
    mat, nt, bsdf, _ = _new_mat("HANS_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.85, 1.85, 1.85)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Combine X+Y so vertical facades on both U and V walls show horizontal running-bond courses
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
    brick.inputs["Color1"].default_value = (0.112, 0.031, 0.019, 1.0)
    brick.inputs["Color2"].default_value = (0.060, 0.017, 0.010, 1.0)
    brick.inputs["Mortar"].default_value = (0.130, 0.114, 0.100, 1.0)
    brick.inputs["Scale"].default_value = 1.75
    brick.inputs["Mortar Size"].default_value = 0.011
    brick.inputs["Mortar Smooth"].default_value = 0.003
    brick.inputs["Bias"].default_value = -0.05
    brick.inputs["Brick Width"].default_value = 0.46
    brick.inputs["Row Height"].default_value = 0.145
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    # Subtle large-scale masonry tonal weathering
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 0.22
    nt.links.new(brick.outputs["Color"], mix_col.inputs[6])
    nt.links.new(noise.outputs["Fac"], mix_col.inputs[7])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.89
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["HANS_Brick"] = mat

    # 2. Dark Anodized Bronze-Brown Architectural Metal Panels (calibrated for neutral daylight!)
    mat, nt, bsdf, _ = _new_mat("HANS_Bronze_Panel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.4
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.015, 0.012, 0.010, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.025, 0.019, 0.016, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.62
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.03
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["HANS_Bronze_Panel"] = mat

    # 3. Deeper Bronze Trim, Window Frames, Louvers, Coping
    mat, nt, bsdf, _ = _new_mat("HANS_Bronze_Frame")
    bsdf.inputs["Base Color"].default_value = (0.014, 0.011, 0.010, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.36
    bsdf.inputs["Roughness"].default_value = 0.44
    mats["HANS_Bronze_Frame"] = mat

    # 4. Single-Sheet Architectural Dark-Tinted Exterior Glazing (zero bounce speckling!)
    mat, nt, bsdf, out = _new_mat("HANS_Glass_Ext")
    nt.nodes.remove(bsdf)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.28, 0.31, 0.33, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.58, 0.64, 0.70, 1.0)
    gloss.inputs["Roughness"].default_value = 0.06
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.32
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["HANS_Glass_Ext"] = mat

    # 5. Clear Interior Glass (fume-hood sashes, office partitions, lobby vestibule doors)
    mat, nt, bsdf, out = _new_mat("HANS_Glass_Clear")
    nt.nodes.remove(bsdf)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.90, 0.94, 0.96, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.14
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["HANS_Glass_Clear"] = mat

    # 6. Light-Grey Commercial TPO Flat Roof Membrane (exact match to 2023 ortho!)
    mat, nt, bsdf, _ = _new_mat("HANS_Roof_TPO")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.45
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.28, 0.285, 0.28, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.40, 0.405, 0.395, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["HANS_Roof_TPO"] = mat

    # Simple parameterized PBR materials
    simple_specs = {
        "HANS_Concrete":        ((0.36, 0.35, 0.33, 1.0), 0.0, 0.88),
        "HANS_Concrete_Dark":   ((0.20, 0.20, 0.19, 1.0), 0.0, 0.90),
        "HANS_Limestone":       ((0.55, 0.51, 0.44, 1.0), 0.0, 0.82),
        "HANS_Galv_Metal":      ((0.46, 0.48, 0.50, 1.0), 0.75, 0.38),
        "HANS_Stainless_Steel": ((0.64, 0.66, 0.68, 1.0), 0.88, 0.24),
        "HANS_White_Duct":      ((0.72, 0.73, 0.72, 1.0), 0.15, 0.45),
        "HANS_Dock_Door":       ((0.56, 0.54, 0.50, 1.0), 0.25, 0.52),
        "HANS_Rubber_Black":    ((0.025, 0.025, 0.027, 1.0), 0.0, 0.78),
        "HANS_Safety_Yellow":   ((0.68, 0.48, 0.03, 1.0), 0.10, 0.42),
        "HANS_Safety_Green":    ((0.05, 0.36, 0.14, 1.0), 0.10, 0.42),
        "HANS_Drywall_White":   ((0.74, 0.72, 0.68, 1.0), 0.0, 0.82),
        "HANS_Drywall_Accent":  ((0.24, 0.29, 0.36, 1.0), 0.0, 0.78),
        "HANS_CMU_Shelter":     ((0.56, 0.55, 0.52, 1.0), 0.0, 0.88),
        "HANS_Acoustic_Tile":   ((0.78, 0.77, 0.74, 1.0), 0.0, 0.90),
        "HANS_Ceiling_Grid":    ((0.62, 0.62, 0.62, 1.0), 0.35, 0.48),
        "HANS_Rubber_Cove":     ((0.06, 0.065, 0.072, 1.0), 0.0, 0.65),
        "HANS_Lab_Epoxy_Black": ((0.032, 0.034, 0.038, 1.0), 0.05, 0.28),
        "HANS_Casework_Oak":    ((0.36, 0.22, 0.11, 1.0), 0.0, 0.52),
        "HANS_Casework_Grey":   ((0.50, 0.52, 0.54, 1.0), 0.25, 0.45),
        "HANS_FumeHood_Body":   ((0.64, 0.63, 0.59, 1.0), 0.18, 0.46),
        "HANS_Wood_Walnut":     ((0.18, 0.095, 0.048, 1.0), 0.0, 0.42),
        "HANS_Wood_Slat":       ((0.40, 0.24, 0.12, 1.0), 0.0, 0.48),
        "HANS_Fabric_Charcoal": ((0.08, 0.085, 0.095, 1.0), 0.0, 0.88),
        "HANS_Fabric_Gold":     ((0.48, 0.36, 0.14, 1.0), 0.0, 0.84),
        "HANS_Fabric_Teal":     ((0.08, 0.22, 0.24, 1.0), 0.0, 0.85),
        "HANS_Tile_Restroom":   ((0.62, 0.63, 0.61, 1.0), 0.0, 0.36),
        "HANS_Bottle_Amber":    ((0.35, 0.14, 0.02, 1.0), 0.0, 0.18),
        "HANS_Bottle_Blue":     ((0.06, 0.24, 0.55, 1.0), 0.0, 0.18),
        "HANS_Bottle_Clear":    ((0.72, 0.80, 0.82, 1.0), 0.0, 0.16),
        "HANS_Monitor_Screen":  ((0.08, 0.16, 0.26, 1.0), 0.0, 0.15),
        "HANS_Monument_Black":  ((0.020, 0.020, 0.024, 1.0), 0.20, 0.32),
        "HANS_Monument_Gold":   ((0.52, 0.38, 0.15, 1.0), 0.65, 0.32),
        "HANS_Foliage_Maple":   ((0.052, 0.011, 0.011, 1.0), 0.0, 0.90),
        "HANS_Foliage_Green":   ((0.020, 0.058, 0.017, 1.0), 0.0, 0.90),
        "HANS_Mulch_Dark":      ((0.028, 0.019, 0.013, 1.0), 0.0, 0.96),
        "HANS_Wood_Bark":       ((0.052, 0.035, 0.025, 1.0), 0.0, 0.92),
        "HANS_Book_Red":        ((0.26, 0.045, 0.040, 1.0), 0.0, 0.76),
        "HANS_Book_Navy":       ((0.035, 0.068, 0.165, 1.0), 0.0, 0.76),
        "HANS_Book_Green":      ((0.035, 0.140, 0.075, 1.0), 0.0, 0.76),
        "HANS_Book_Ochre":      ((0.40, 0.27, 0.065, 1.0), 0.0, 0.76),
    }
    for name, (col, met, rough) in simple_specs.items():
        mat, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Metallic"].default_value = met
        bsdf.inputs["Roughness"].default_value = rough
        mats[name] = mat

    # 7. Terrazzo Lobby Floor (speckled stone noise)
    mat, nt, bsdf, _ = _new_mat("HANS_Terrazzo")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 32.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.36, 0.34, 0.31, 1.0)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.58, 0.56, 0.52, 1.0)
    nt.links.new(vor.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    mats["HANS_Terrazzo"] = mat

    # 8. Lab VCT Tile Floor (subtle commercial tile speckle)
    mat, nt, bsdf, _ = _new_mat("HANS_VCT_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 2.2
    chk.inputs["Color1"].default_value = (0.56, 0.57, 0.55, 1.0)
    chk.inputs["Color2"].default_value = (0.50, 0.51, 0.50, 1.0)
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    mats["HANS_VCT_Floor"] = mat

    # 9. Striated Office/Seminar Carpet Tile
    mat, nt, bsdf, _ = _new_mat("HANS_Carpet_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 16.0
    wave.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (0.12, 0.14, 0.17, 1.0)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.20, 0.22, 0.25, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    mats["HANS_Carpet_Slate"] = mat

    # 10. Emissive Frosted LED Troffer & Downlight Diffuser
    mat, nt, bsdf, _ = _new_mat("HANS_LED_Diffuser")
    bsdf.inputs["Base Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.96, 0.90, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.6
    bsdf.inputs["Roughness"].default_value = 0.35
    mats["HANS_LED_Diffuser"] = mat

    # 11. Warm Lobby Lantern / Sconce Glow
    mat, nt, bsdf, _ = _new_mat("HANS_Lantern_Glow")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.92, 0.78, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.88, 0.68, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 3.0
    mats["HANS_Lantern_Glow"] = mat

    # 12. Image-backed Packed Graphic Materials
    img_mat_defs = [
        ("HANS_MonumentSign_Mat", "HANS_MonumentSign_Tex", 0.35, 0.0),
        ("HANS_LobbyDonorWall_Mat", "HANS_LobbyDonorWall_Tex", 0.30, 0.15),
        ("HANS_Projection_Mat", "HANS_Projection_Tex", 0.45, 0.85),
        ("HANS_SafetyPoster_Mat", "HANS_SafetyPoster_Tex", 0.55, 0.0),
    ]
    for mname, tname, rough, emit in img_mat_defs:
        mat, nt, bsdf, _ = _new_mat(mname)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = textures[tname]
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        mats[mname] = mat

    return mats


# ---------------------------------------------------------------------------
# Reusable Architectural Helpers (True-Cutout Stepped-Drop Ribbons, Zero Overlap)
# ---------------------------------------------------------------------------
def add_wall_u_with_openings(mb_wall, mb_glass, u_out, u_in, v0, v1, z0, z1, openings, mat_wall="HANS_Brick",
                             mat_frame="HANS_Bronze_Frame", mat_glass="HANS_Glass_Ext", emit_glazing=True):
    """
    Build a vertical wall facing +U or -U with exact rectangular cutouts (openings = list of (ov0, ov1, oz0, oz1)).
    Supports stepped-drop inverted-L windows via adjacent rectangular openings!
    """
    u_lo, u_hi = min(u_out, u_in), max(u_out, u_in)
    face_pos = u_out > u_in

    # Collect unique V and Z split planes strictly inside [v0, v1] x [z0, z1]
    vs = sorted(set([v0, v1] + [x for o in openings for x in (o[0], o[1]) if v0 < x < v1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))

    def is_open(va, vb, za, zb):
        vm, zm = 0.5 * (va + vb), 0.5 * (za + zb)
        for ov0, ov1, oz0, oz1 in openings:
            if ov0 - 1e-4 <= vm <= ov1 + 1e-4 and oz0 - 1e-4 <= zm <= oz1 + 1e-4:
                return True
        return False

    # Emit solid wall patches (merged along V per Z strip for clean low-poly topology)
    for zi in range(len(zs) - 1):
        za, zb = zs[zi], zs[zi + 1]
        vi = 0
        while vi < len(vs) - 1:
            if is_open(vs[vi], vs[vi + 1], za, zb):
                vi += 1
                continue
            va = vs[vi]
            while vi < len(vs) - 1 and not is_open(vs[vi], vs[vi + 1], za, zb):
                vi += 1
            vb = vs[vi]
            mb_wall.add_box_uv(u_lo, u_hi, va, vb, za, zb, mat_wall)

    if not emit_glazing:
        return

    # Emit recessed bronze frames & single-sheet 1-face glass inside each opening
    u_glass = u_in + (u_out - u_in) * 0.28  # recessed deep inside masonry opening!
    ft = 0.055  # frame thickness
    fd = 0.095  # frame depth
    uf0, uf1 = u_glass - fd * 0.5, u_glass + fd * 0.5
    inset = 0.018  # 18 mm clear of masonry jambs -> ZERO coplanar overlap!

    for ov0, ov1, oz0, oz1 in openings:
        # Perimeter frame (head, sill, jambs)
        mb_wall.add_box_uv(uf0, uf1, ov0 + inset, ov1 - inset, oz1 - ft, oz1 - inset, mat_frame)
        mb_wall.add_box_uv(uf0, uf1, ov0 + inset, ov1 - inset, oz0 + inset, oz0 + ft, mat_frame)
        mb_wall.add_box_uv(uf0, uf1, ov0 + inset, ov0 + ft, oz0 + ft, oz1 - ft, mat_frame)
        mb_wall.add_box_uv(uf0, uf1, ov1 - ft, ov1 - inset, oz0 + ft, oz1 - ft, mat_frame)
        # Exterior sloped bronze sill flashing (slightly clear of brick below)
        sill_u0 = min(u_glass, u_out - (0.02 if face_pos else -0.02))
        sill_u1 = max(u_glass, u_out - (0.02 if face_pos else -0.02))
        mb_wall.add_box_uv(sill_u0, sill_u1, ov0 + inset, ov1 - inset, oz0 + 0.006, oz0 + 0.036, mat_frame)
        # Vertical mullions every ~1.6 m
        span = ov1 - ov0
        n_panes = max(1, int(round(span / 1.65)))
        for k in range(1, n_panes):
            mv = ov0 + span * k / n_panes
            mb_wall.add_box_uv(uf0 + 0.008, uf1 - 0.008, mv - 0.024, mv + 0.024, oz0 + ft, oz1 - ft, mat_frame)
        # Single-sheet 1-face architectural glass quad!
        mb_glass.add_quad_u(u_glass, ov0 + ft, ov1 - ft, oz0 + ft, oz1 - ft, mat_glass, face_pos=face_pos)


def add_wall_v_with_openings(mb_wall, mb_glass, v_out, v_in, u0, u1, z0, z1, openings, mat_wall="HANS_Brick",
                             mat_frame="HANS_Bronze_Frame", mat_glass="HANS_Glass_Ext", emit_glazing=True):
    """Vertical wall facing +V (North) or -V (South) with exact rectangular cutouts (ou0, ou1, oz0, oz1)."""
    v_lo, v_hi = min(v_out, v_in), max(v_out, v_in)
    face_pos = v_out > v_in

    us = sorted(set([u0, u1] + [x for o in openings for x in (o[0], o[1]) if u0 < x < u1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))

    def is_open(ua, ub, za, zb):
        um, zm = 0.5 * (ua + ub), 0.5 * (za + zb)
        for ou0, ou1, oz0, oz1 in openings:
            if ou0 - 1e-4 <= um <= ou1 + 1e-4 and oz0 - 1e-4 <= zm <= oz1 + 1e-4:
                return True
        return False

    for zi in range(len(zs) - 1):
        za, zb = zs[zi], zs[zi + 1]
        ui = 0
        while ui < len(us) - 1:
            if is_open(us[ui], us[ui + 1], za, zb):
                ui += 1
                continue
            ua = us[ui]
            while ui < len(us) - 1 and not is_open(us[ui], us[ui + 1], za, zb):
                ui += 1
            ub = us[ui]
            mb_wall.add_box_uv(ua, ub, v_lo, v_hi, za, zb, mat_wall)

    if not emit_glazing:
        return

    v_glass = v_in + (v_out - v_in) * 0.28
    ft = 0.055
    fd = 0.095
    vf0, vf1 = v_glass - fd * 0.5, v_glass + fd * 0.5
    inset = 0.018

    for ou0, ou1, oz0, oz1 in openings:
        mb_wall.add_box_uv(ou0 + inset, ou1 - inset, vf0, vf1, oz1 - ft, oz1 - inset, mat_frame)
        mb_wall.add_box_uv(ou0 + inset, ou1 - inset, vf0, vf1, oz0 + inset, oz0 + ft, mat_frame)
        mb_wall.add_box_uv(ou0 + inset, ou0 + ft, vf0, vf1, oz0 + ft, oz1 - ft, mat_frame)
        mb_wall.add_box_uv(ou1 - ft, ou1 - inset, vf0, vf1, oz0 + ft, oz1 - ft, mat_frame)
        sill_v0 = min(v_glass, v_out - (0.02 if face_pos else -0.02))
        sill_v1 = max(v_glass, v_out - (0.02 if face_pos else -0.02))
        mb_wall.add_box_uv(ou0 + inset, ou1 - inset, sill_v0, sill_v1, oz0 + 0.006, oz0 + 0.036, mat_frame)
        span = ou1 - ou0
        n_panes = max(1, int(round(span / 1.65)))
        for k in range(1, n_panes):
            mu = ou0 + span * k / n_panes
            mb_wall.add_box_uv(mu - 0.024, mu + 0.024, vf0 + 0.008, vf1 - 0.008, oz0 + ft, oz1 - ft, mat_frame)
        mb_glass.add_quad_v(v_glass, ou0 + ft, ou1 - ft, oz0 + ft, oz1 - ft, mat_glass, face_pos=face_pos)


def make_stepped_ribbon_openings(a0, a1, floor_zs, drop_side="low"):
    """
    Create Hansen's signature Scholer Corp. stepped-drop ('inverted-L') horizontal ribbon windows:
    high clerestory slot [floor_z+2.18, floor_z+2.86] plus a full-height dropped vision pane
    [floor_z+1.38, floor_z+2.18] at drop_side ('low' or 'high').
    """
    ops = []
    drop_w = min(1.38, (a1 - a0) * 0.25)
    for fz in floor_zs:
        # High continuous horizontal ribbon slot
        ops.append((a0, a1, fz + 2.18, fz + 2.86))
        # Dropped vision square below one end (separated cleanly at z = fz + 2.18 -> continuous frame!)
        if drop_side == "low":
            ops.append((a0, a0 + drop_w, fz + 1.38, fz + 2.18))
        elif drop_side == "high":
            ops.append((a1 - drop_w, a1, fz + 1.38, fz + 2.18))
    return ops


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (Exact GIS + LiDAR + Photos + 2023 Ortho)
# ---------------------------------------------------------------------------
def build_exterior(mb_brick, mb_bronze, mb_glass, mb_roof, mb_site):
    # 1. Exact 26-vertex GIS FID 237 Structural Basement Slab & Foundation Curb
    with open(BASE_SLAB_JSON, "r", encoding="utf-8") as f:
        slab_data = json.load(f)
    gis_xy = [(p[0], p[1]) for p in slab_data["points"][:26]]
    mb_brick.add_polygon_prism_xy(gis_xy, Z_BSMT_BOT, Z_BSMT, "HANS_Concrete")
    # Basement perimeter retaining walls (from -3.962 to -0.18, matching exact GIS footprint)
    n_g = len(gis_xy)
    for i in range(n_g):
        x0, y0 = gis_xy[i]
        x1, y1 = gis_xy[(i + 1) % n_g]
        # Inset slightly into polygon via inward normal
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-4:
            continue
        # Perimeter retaining wall band at grade (-0.28..0.00)
    mb_brick.add_polygon_prism_xy(gis_xy, -0.32, -0.02, "HANS_Concrete_Dark")

    # 2. Main 4-Story Terracotta-Red Brick Superstructure (F2-F4 overhanging wall: Z = 3.85..18.75)
    upper_floors = [Z_F2, Z_F3, Z_F4]
    z_overhang = 3.85
    z_brick_top = Z_PARAPET - 0.08  # 18.67 (capped with 80 mm dark-bronze coping to 18.75!)

    # --- EAST BRICK FACADE (u = U_MAX = 22.25) ---
    # Keep 20 mm reveal clearance from projecting dark-bronze tower side faces -> ZERO coplanar overlap!
    # SE Wing: v = [-20.05, -12.67], drop at south/low end (EXACT match to 2022 photo!)
    ops_e_se = make_stepped_ribbon_openings(-19.10, -12.82, upper_floors, drop_side="low")
    add_wall_u_with_openings(mb_brick, mb_glass, U_MAX, U_MAX - WALL_T, -20.05, -12.67, z_overhang, z_brick_top, ops_e_se)

    # Center Bay between SE & NE Towers: v = [-7.13, +6.93], TWO mirrored inverted-L ribbons separated by central brick pier!
    ops_e_mid = (
        make_stepped_ribbon_openings(-6.93, -0.75, upper_floors, drop_side="high")
        + make_stepped_ribbon_openings(0.75, 6.73, upper_floors, drop_side="low")
    )
    add_wall_u_with_openings(mb_brick, mb_glass, U_MAX, U_MAX - WALL_T, -7.13, 6.93, z_overhang, z_brick_top, ops_e_mid)

    # NE Wing: v = [12.46, 20.10], drop at north/high end (exact mirror of SE wing!)
    ops_e_ne = make_stepped_ribbon_openings(12.62, 19.15, upper_floors, drop_side="high")
    add_wall_u_with_openings(mb_brick, mb_glass, U_MAX, U_MAX - WALL_T, 12.46, 20.10, z_overhang, z_brick_top, ops_e_ne)

    # Solid brick backing strips behind the East SE & NE towers (inset cleanly clear of tower side faces!)
    mb_brick.add_box_uv(U_MAX - WALL_T, U_MAX - 0.08, -12.62, -7.18, z_overhang, z_brick_top, "HANS_Brick")
    mb_brick.add_box_uv(U_MAX - WALL_T, U_MAX - 0.08, 6.98, 12.41, z_overhang, z_brick_top, "HANS_Brick")

    # --- NORTH BRICK FACADE (v = V_MAX = 20.10) ---
    # West of North Tower: u = [-22.42, -5.36]
    ops_n_w = (
        make_stepped_ribbon_openings(-21.30, -14.10, upper_floors, drop_side="low")
        + make_stepped_ribbon_openings(-12.70, -5.65, upper_floors, drop_side="high")
    )
    add_wall_v_with_openings(mb_brick, mb_glass, V_MAX, V_MAX - WALL_T, U_MIN + WALL_T, -5.36, z_overhang, z_brick_top, ops_n_w)

    # East of North Tower: u = [+0.38, +22.25]
    ops_n_e = (
        make_stepped_ribbon_openings(0.65, 7.10, upper_floors, drop_side="low")
        + make_stepped_ribbon_openings(8.50, 14.30, upper_floors, drop_side="high")
        + make_stepped_ribbon_openings(15.60, 21.20, upper_floors, drop_side="high")
    )
    add_wall_v_with_openings(mb_brick, mb_glass, V_MAX, V_MAX - WALL_T, 0.38, U_MAX - WALL_T, z_overhang, z_brick_top, ops_n_e)
    mb_brick.add_box_uv(-5.31, 0.33, V_MAX - WALL_T, V_MAX - 0.08, z_overhang, z_brick_top, "HANS_Brick")

    # --- SOUTH BRICK FACADE (v = V_MIN = -20.05) ---
    # West of South Tower: u = [-22.42, -0.82]
    ops_s_w = (
        make_stepped_ribbon_openings(-21.25, -14.80, upper_floors, drop_side="low")
        + make_stepped_ribbon_openings(-13.40, -7.50, upper_floors, drop_side="low")
        + make_stepped_ribbon_openings(-6.10, -1.05, upper_floors, drop_side="high")
    )
    add_wall_v_with_openings(mb_brick, mb_glass, V_MIN, V_MIN + WALL_T, U_MIN + WALL_T, -0.82, z_overhang, z_brick_top, ops_s_w)

    # East of South Tower: u = [+4.84, +22.25]
    ops_s_e = (
        make_stepped_ribbon_openings(5.10, 12.60, upper_floors, drop_side="low")
        + make_stepped_ribbon_openings(14.00, 21.15, upper_floors, drop_side="high")
    )
    add_wall_v_with_openings(mb_brick, mb_glass, V_MIN, V_MIN + WALL_T, 4.84, U_MAX - WALL_T, z_overhang, z_brick_top, ops_s_e)
    mb_brick.add_box_uv(-0.77, 4.79, V_MIN + 0.08, V_MIN + WALL_T, z_overhang, z_brick_top, "HANS_Brick")

    # --- WEST BRICK FACADE (u = U_MIN = -22.42) ---
    # SW Wing above loading dock (Z = 5.25..18.67): v = [-20.05, -11.86]
    ops_w_sw = make_stepped_ribbon_openings(-19.10, -12.10, upper_floors, drop_side="low")
    add_wall_u_with_openings(mb_brick, mb_glass, U_MIN, U_MIN + WALL_T, -20.05, -11.86, z_overhang, z_brick_top, ops_w_sw)

    # West Center Bay above 1-story West mechanical wing: v = [-6.18, +7.33]
    ops_w_mid = (
        make_stepped_ribbon_openings(-5.90, -0.50, upper_floors, drop_side="high")
        + make_stepped_ribbon_openings(0.90, 7.05, upper_floors, drop_side="low")
    )
    add_wall_u_with_openings(mb_brick, mb_glass, U_MIN, U_MIN + WALL_T, -6.18, 7.33, z_overhang, z_brick_top, ops_w_mid)

    # NW Wing: v = [12.99, 20.10]
    ops_w_nw = make_stepped_ribbon_openings(13.20, 19.15, upper_floors, drop_side="high")
    add_wall_u_with_openings(mb_brick, mb_glass, U_MIN, U_MIN + WALL_T, 12.99, 20.10, z_overhang, z_brick_top, ops_w_nw)
    mb_brick.add_box_uv(U_MIN + 0.08, U_MIN + WALL_T, -11.81, -6.23, z_overhang, z_brick_top, "HANS_Brick")
    mb_brick.add_box_uv(U_MIN + 0.08, U_MIN + WALL_T, 7.38, 12.94, z_overhang, z_brick_top, "HANS_Brick")

    # Parapet dark-bronze metal coping cap running all around the main 4-story brick block (18.676..18.75)
    cap_o = 0.035
    mb_bronze.add_box_uv(U_MIN - cap_o, U_MAX + cap_o, V_MAX - WALL_T - cap_o, V_MAX + cap_o, z_brick_top + 0.006, Z_PARAPET, "HANS_Bronze_Frame")
    mb_bronze.add_box_uv(U_MIN - cap_o, U_MAX + cap_o, V_MIN - cap_o, V_MIN + WALL_T + cap_o, z_brick_top + 0.006, Z_PARAPET, "HANS_Bronze_Frame")
    mb_bronze.add_box_uv(U_MIN - cap_o, U_MIN + WALL_T + cap_o, V_MIN + WALL_T + cap_o, V_MAX - WALL_T - cap_o, z_brick_top + 0.006, Z_PARAPET, "HANS_Bronze_Frame")
    mb_bronze.add_box_uv(U_MAX - WALL_T - cap_o, U_MAX + cap_o, V_MIN + WALL_T + cap_o, V_MAX - WALL_T - cap_o, z_brick_top + 0.006, Z_PARAPET, "HANS_Bronze_Frame")

    # 3. Recessed Ground-Level Arcade, Piers & Dark Curtain Glazing (Z = 0.00..3.85)
    # Dark-bronze overhang soffit sealing the underside of F2-F4 brick cantilever (inset 12 mm below brick z=3.85)
    rec = 1.55  # 1.55 m overhang recess around East/North/South ground perimeter
    mb_bronze.add_box_uv(U_MAX - rec, U_MAX - 0.015, V_MIN + 0.015, V_MAX - 0.015, z_overhang - 0.14, z_overhang - 0.012, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(U_MIN + 0.015, U_MAX - rec - 0.005, V_MAX - rec, V_MAX - 0.015, z_overhang - 0.14, z_overhang - 0.012, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(U_MIN + 0.015, U_MAX - rec - 0.005, V_MIN + 0.015, V_MIN + rec, z_overhang - 0.14, z_overhang - 0.012, "HANS_Bronze_Panel")

    # Corner & bay structural masonry piers supporting the F2 overhang (Z = 0.006..z_overhang - 0.146)
    pier_pts = [
        (U_MAX - 0.90, V_MIN + 0.04, 0.86, 0.86),  # SE corner pier
        (U_MAX - 0.90, V_MAX - 0.90, 0.86, 0.86),  # NE corner pier
        (U_MIN + 0.04, V_MAX - 0.90, 0.86, 0.86),  # NW corner pier
        (U_MIN + 0.04, V_MIN + 0.04, 0.86, 0.86),  # SW corner pier
        (-13.5, V_MAX - 0.88, 0.80, 0.84),         # North mid pier
        (11.0, V_MAX - 0.88, 0.80, 0.84),          # North east pier
        (-11.0, V_MIN + 0.04, 0.80, 0.84),         # South mid pier
        (13.5, V_MIN + 0.04, 0.80, 0.84),          # South east pier
    ]
    for pu, pv, pw, pd in pier_pts:
        mb_brick.add_box_uv(pu, pu + pw, pv, pv + pd, 0.008, z_overhang - 0.148, "HANS_Brick")

    # Recessed Ground-Floor Exterior Walls (F1 curtain glazing + masonry infill at u = U_MAX-rec, v = V_MIN+rec, v = V_MAX-rec)
    # East Ground Floor (u = 20.70): Twin recessed glass vestibule walls + corner wing dark glazing
    e_f1_u = U_MAX - rec
    # SE ground wing dark curtain wall (v = -18.50..-12.65)
    add_wall_u_with_openings(
        mb_brick, mb_glass, e_f1_u, e_f1_u - WALL_T, V_MIN + rec, -12.65, 0.0, z_overhang - 0.145,
        [(-18.10, -13.10, 0.45, 3.30)], mat_wall="HANS_Bronze_Panel",
    )
    # NE ground wing dark curtain wall (v = 12.44..18.55)
    add_wall_u_with_openings(
        mb_brick, mb_glass, e_f1_u, e_f1_u - WALL_T, 12.44, V_MAX - rec, 0.0, z_overhang - 0.145,
        [(12.90, 18.10, 0.45, 3.30)], mat_wall="HANS_Bronze_Panel",
    )
    # East Main Lobby Glazed Curtain Wall between SE and NE towers (v = -7.15..+6.95, FULL floor-to-ceiling clear lobby doors & glass!)
    add_wall_u_with_openings(
        mb_bronze, mb_glass, U_MAX - 0.20, U_MAX - 0.50, -7.15, 6.95, 0.0, z_overhang - 0.145,
        [(-6.65, -2.55, 0.06, 3.10), (-1.95, 1.95, 0.45, 3.10), (2.55, 6.45, 0.06, 3.10)],
        mat_wall="HANS_Bronze_Panel", mat_glass="HANS_Glass_Clear",
    )
    # Double-door stainless push/pull handles on twin East lobby entrances
    for dv in (-4.60, 4.50):
        for side in (-0.12, 0.12):
            mb_bronze.add_box_uv(U_MAX - 0.18, U_MAX - 0.11, dv + side - 0.02, dv + side + 0.02, 0.90, 1.48, "HANS_Stainless_Steel")
            mb_bronze.add_box_uv(U_MAX - 0.58, U_MAX - 0.51, dv + side - 0.02, dv + side + 0.02, 0.90, 1.48, "HANS_Stainless_Steel")

    # North Ground Floor Recessed Wall (v = V_MAX - rec = 18.55)
    add_wall_v_with_openings(
        mb_brick, mb_glass, V_MAX - rec, V_MAX - rec - WALL_T, U_MIN + WALL_T, -5.34, 0.0, z_overhang - 0.145,
        [(-20.5, -14.0, 0.55, 3.05), (-11.5, -6.2, 0.06, 3.02)], mat_wall="HANS_Bronze_Panel",
    )
    add_wall_v_with_openings(
        mb_brick, mb_glass, V_MAX - rec, V_MAX - rec - WALL_T, 0.36, e_f1_u - WALL_T, 0.0, z_overhang - 0.145,
        [(1.2, 6.2, 0.06, 3.02), (8.2, 13.8, 0.55, 3.05), (15.2, 19.8, 0.55, 3.05)], mat_wall="HANS_Bronze_Panel",
    )
    # North secondary entry stoop + door pulls
    mb_site.add_box_uv(-10.8, -6.5, V_MAX - rec, V_MAX + 0.85, -0.02, 0.04, "HANS_Concrete")
    mb_site.add_box_uv(1.5, 5.8, V_MAX - rec, V_MAX + 0.85, -0.02, 0.04, "HANS_Concrete")

    # South Ground Floor Recessed Wall (v = V_MIN + rec = -18.50)
    add_wall_v_with_openings(
        mb_brick, mb_glass, V_MIN + rec, V_MIN + rec + WALL_T, U_MIN + WALL_T, -0.80, 0.0, z_overhang - 0.145,
        [(-20.0, -14.2, 0.65, 3.05), (-12.5, -7.2, 0.65, 3.05), (-5.8, -1.4, 0.06, 3.02)], mat_wall="HANS_Bronze_Panel",
    )
    add_wall_v_with_openings(
        mb_brick, mb_glass, V_MIN + rec, V_MIN + rec + WALL_T, 4.82, e_f1_u - WALL_T, 0.0, z_overhang - 0.145,
        [(5.6, 10.6, 0.06, 3.02), (12.4, 19.6, 0.55, 3.05)], mat_wall="HANS_Bronze_Panel",
    )
    mb_site.add_box_uv(5.6, 10.6, V_MIN - 0.85, V_MIN + rec, -0.02, 0.04, "HANS_Concrete")

    # West Ground Floor Wall (inside 1-story west wing & loading dock: solid brick at U_MIN)
    mb_brick.add_box_uv(U_MIN, U_MIN + WALL_T, V_MIN + rec, V_MAX - rec, 0.014, z_overhang - 0.148, "HANS_Brick")

    # 4. ALL SIX SIGNATURE DARK-BRONZE HORIZONTAL-PANELED TOWERS (Z = 0.00..21.05, sunken well at 18.75!)
    # Each tower: (name, u0, u1, v0, v1, louver_face, slit_face)
    towers = [
        ("East_SE",   22.27, 27.60, -12.65,  -7.15, "+u", "+v"),
        ("East_NE",   22.27, 27.70,   6.95,  12.44, "+u", "-v"),
        ("North_Mid", -5.34,  0.36,  17.40,  23.11, "+v", "+u"),
        ("South_Mid", -0.80,  4.82, -22.73, -17.10, "-v", "+u"),
        ("West_NW",  -28.01, -22.44,  7.35,  12.97, "-u", "-v"),
        ("West_SW",  -28.08, -22.44, -11.84,  -6.20, "-u", "+v"),
    ]
    t_wall = 0.36
    for tname, u0, u1, v0, v1, louver_f, slit_f in towers:
        # Inner structural shaft walls (full perimeter hollow box up to Z_TOWER_TOP - 0.08)
        zt_wall = Z_TOWER_TOP - 0.08
        # Build discrete horizontal metal cladding courses on outer shell (19 courses x 1.10 m, 12 mm reveal!)
        # Structural inner backing box inset by 45 mm so horizontal reveals show deep bronze shadow lines!
        mb_bronze.add_box_uv(u0 + 0.045, u1 - 0.045, v0 + 0.045, v0 + t_wall, 0.012, zt_wall - 0.006, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u0 + 0.045, u1 - 0.045, v1 - t_wall, v1 - 0.045, 0.012, zt_wall - 0.006, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u0 + 0.045, u0 + t_wall, v0 + t_wall, v1 - t_wall, 0.012, zt_wall - 0.006, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u1 - t_wall, u1 - 0.045, v0 + t_wall, v1 - t_wall, 0.012, zt_wall - 0.006, "HANS_Bronze_Frame")

        # Horizontal metal cladding panels wrapping all 4 exterior faces (19 courses!)
        n_courses = 19
        ch = (zt_wall - 0.02) / n_courses
        gap = 0.014
        p_t = 0.035  # 35 mm panel depth standing proud of 45 mm backing (10 mm clearance -> ZERO overlap!)
        for ci in range(n_courses):
            za = 0.01 + ci * ch + gap * 0.5
            zb = 0.01 + (ci + 1) * ch - gap * 0.5
            # South & North faces (avoid wrapping inside main brick footprint on North/South towers!)
            if tname == "North_Mid":
                # Projecting portion north of main brick wall (v > V_MAX + 0.02)
                mb_bronze.add_box_uv(u0, u1, v1 - p_t, v1, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u0, u0 + p_t, V_MAX + 0.01, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u1 - p_t, u1, V_MAX + 0.01, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")
                if za > Z_PARAPET + 0.02:
                    mb_bronze.add_box_uv(u0, u1, v0, v0 + p_t, za, zb, "HANS_Bronze_Panel")
                    mb_bronze.add_box_uv(u0, u0 + p_t, v0 + p_t + 0.004, V_MAX + 0.006, za, zb, "HANS_Bronze_Panel")
                    mb_bronze.add_box_uv(u1 - p_t, u1, v0 + p_t + 0.004, V_MAX + 0.006, za, zb, "HANS_Bronze_Panel")
            elif tname == "South_Mid":
                mb_bronze.add_box_uv(u0, u1, v0, v0 + p_t, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u0, u0 + p_t, v0 + p_t + 0.004, V_MIN - 0.01, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u1 - p_t, u1, v0 + p_t + 0.004, V_MIN - 0.01, za, zb, "HANS_Bronze_Panel")
                if za > Z_PARAPET + 0.02:
                    mb_bronze.add_box_uv(u0, u1, v1 - p_t, v1, za, zb, "HANS_Bronze_Panel")
                    mb_bronze.add_box_uv(u0, u0 + p_t, V_MIN - 0.006, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")
                    mb_bronze.add_box_uv(u1 - p_t, u1, V_MIN - 0.006, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")
            else:
                mb_bronze.add_box_uv(u0, u1, v0, v0 + p_t, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u0, u1, v1 - p_t, v1, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u0, u0 + p_t, v0 + p_t + 0.004, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")
                mb_bronze.add_box_uv(u1 - p_t, u1, v0 + p_t + 0.004, v1 - p_t - 0.004, za, zb, "HANS_Bronze_Panel")

        # Tower top coping rim (20.97..21.05) + sunken flat TPO roof well at Z = 18.75 (EXACT LiDAR!)
        mb_bronze.add_box_uv(u0 - 0.03, u1 + 0.03, v0 - 0.03, v0 + t_wall + 0.02, zt_wall, Z_TOWER_TOP, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u0 - 0.03, u1 + 0.03, v1 - t_wall - 0.02, v1 + 0.03, zt_wall, Z_TOWER_TOP, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u0 - 0.03, u0 + t_wall + 0.02, v0 + t_wall + 0.02, v1 - t_wall - 0.02, zt_wall, Z_TOWER_TOP, "HANS_Bronze_Frame")
        mb_bronze.add_box_uv(u1 - t_wall - 0.02, u1 + 0.03, v0 + t_wall + 0.02, v1 - t_wall - 0.02, zt_wall, Z_TOWER_TOP, "HANS_Bronze_Frame")
        mb_roof.add_box_uv(u0 + t_wall + 0.015, u1 - t_wall - 0.015, v0 + t_wall + 0.015, v1 - t_wall - 0.015, Z_TOWER_WELL - 0.25, Z_TOWER_WELL - 0.02, "HANS_Roof_TPO")

        # Lower paired intake louver grilles on outward face (raise West_SW cleanly above 5.25 m loading dock roof!)
        vc_mid = 0.5 * (v0 + v1)
        uc_mid = 0.5 * (u0 + u1)
        lz0 = 5.65 if tname == "West_SW" else 4.10
        lz1 = lz0 + 0.75
        if louver_f in ("+u", "-u"):
            lu = u1 + 0.008 if louver_f == "+u" else u0 - 0.048
            for off in (-0.95, 0.95):
                mb_bronze.add_box_uv(lu, lu + 0.04, vc_mid + off - 0.62, vc_mid + off + 0.62, lz0, lz1, "HANS_Bronze_Frame")
                for b in range(6):
                    bz = lz0 + 0.08 + b * 0.11
                    mb_bronze.add_box_uv(lu + 0.01, lu + 0.055, vc_mid + off - 0.56, vc_mid + off + 0.56, bz, bz + 0.035, "HANS_Bronze_Panel")
        else:
            lv = v1 + 0.008 if louver_f == "+v" else v0 - 0.048
            for off in (-0.95, 0.95):
                mb_bronze.add_box_uv(uc_mid + off - 0.62, uc_mid + off + 0.62, lv, lv + 0.04, lz0, lz1, "HANS_Bronze_Frame")
                for b in range(6):
                    bz = lz0 + 0.08 + b * 0.11
                    mb_bronze.add_box_uv(uc_mid + off - 0.56, uc_mid + off + 0.56, lv + 0.01, lv + 0.055, bz, bz + 0.035, "HANS_Bronze_Panel")

        # Vertical stack of 3 crisp deeply-recessed stairwell slit windows on inward face (matches 2000s eArchives photo!)
        if slit_f in ("+v", "-v"):
            sv_out = v1 + 0.008 if slit_f == "+v" else v0 - 0.008
            sv_in = sv_out + (0.052 if slit_f == "+v" else -0.052)
            va_s, vb_s = min(sv_out, sv_in), max(sv_out, sv_in)
            fpos = slit_f == "+v"
            su_c = 0.5 * (u0 + u1) + (0.65 if u0 > 0 else -0.65)
            for fz in upper_floors:
                # Deep dark shadowed interior backing + crisp perimeter bronze surround frame
                mb_bronze.add_box_uv(su_c - 0.44, su_c - 0.36, va_s, vb_s, fz + 0.65, fz + 3.05, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_c + 0.36, su_c + 0.44, va_s, vb_s, fz + 0.65, fz + 3.05, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_c - 0.36, su_c + 0.36, va_s, vb_s, fz + 0.65, fz + 0.73, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_c - 0.36, su_c + 0.36, va_s, vb_s, fz + 2.97, fz + 3.05, "HANS_Bronze_Frame")
                # Dark interior recess shadow box + exterior dark glass sheet
                b_v0, b_v1 = (va_s, va_s + 0.018) if fpos else (vb_s - 0.018, vb_s)
                mb_bronze.add_box_uv(su_c - 0.35, su_c + 0.35, b_v0, b_v1, fz + 0.74, fz + 2.96, "HANS_Rubber_Black")
                g_v = vb_s - 0.010 if fpos else va_s + 0.010
                mb_glass.add_quad_v(g_v, su_c - 0.35, su_c + 0.35, fz + 0.74, fz + 2.96, "HANS_Glass_Ext", face_pos=fpos)
        elif slit_f == "+u":
            su_out = u1 + 0.008
            su_in = su_out + 0.052
            sv_c = 0.5 * (v0 + v1) + (0.65 if v0 > 0 else -0.65)
            for fz in upper_floors:
                mb_bronze.add_box_uv(su_out, su_in, sv_c - 0.44, sv_c - 0.36, fz + 0.65, fz + 3.05, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_out, su_in, sv_c + 0.36, sv_c + 0.44, fz + 0.65, fz + 3.05, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_out, su_in, sv_c - 0.36, sv_c + 0.36, fz + 0.65, fz + 0.73, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_out, su_in, sv_c - 0.36, sv_c + 0.36, fz + 2.97, fz + 3.05, "HANS_Bronze_Frame")
                mb_bronze.add_box_uv(su_out, su_out + 0.018, sv_c - 0.35, sv_c + 0.35, fz + 0.74, fz + 2.96, "HANS_Rubber_Black")
                mb_glass.add_quad_u(su_in - 0.010, sv_c - 0.35, sv_c + 0.35, fz + 0.74, fz + 2.96, "HANS_Glass_Ext", face_pos=True)

    # 5. East Entrance Twin 1-Story Vestibule Wings & Continuous Dark-Bronze Fascia Canopy (Z = 0.00..4.00 m!)
    # Exact match to GIS V14-V15 & V16-V17 + LiDAR 4.00 m + 2022 photo!
    for va, vb in [(-7.15, -3.00), (3.05, 6.95)]:
        # Vestibule flat roof slab + dark bronze fascia trim (u = 22.25..27.62, Z = 3.08..4.00)
        mb_bronze.add_box_uv(U_MAX + 0.01, 27.62, va, vb, 3.08, Z_EAST_CANOPY_TOP, "HANS_Bronze_Panel")
        mb_roof.add_box_uv(U_MAX + 0.18, 27.45, va + 0.18, vb - 0.18, 3.82, 3.92, "HANS_Roof_TPO")
        # Bronze corner support columns under vestibule corners
        mb_bronze.add_box_uv(27.20, 27.60, va + 0.05, va + 0.45, 0.0, 3.07, "HANS_Bronze_Panel")
        mb_bronze.add_box_uv(27.20, 27.60, vb - 0.45, vb - 0.05, 0.0, 3.07, "HANS_Bronze_Panel")
        # Recessed frosted soffit downlight strips
        mb_bronze.add_box_uv(24.0, 25.8, 0.5 * (va + vb) - 0.35, 0.5 * (va + vb) + 0.35, 3.04, 3.075, "HANS_LED_Diffuser")

    # Central connecting dark-bronze fascia beam across the entrance court (v = -3.00..+3.05, Z = 3.08..4.00)
    mb_bronze.add_box_uv(U_MAX + 0.01, 25.40, -3.00, 3.05, 3.08, Z_EAST_CANOPY_TOP, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(24.98, 25.38, -2.98, -2.58, 0.0, 3.07, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(24.98, 25.38, 2.63, 3.03, 0.0, 3.07, "HANS_Bronze_Panel")

    # East Entrance Plaza Pavement, Landscaped Pocket Planter, Ornamental Red Maple, Purdue Lamp & Monument Sign
    mb_site.add_box_uv(U_MAX - 0.10, 28.40, -12.60, 12.40, -0.06, 0.00, "HANS_Concrete")
    # Central raised curved-feel landscaped planter bed right in front of central entrance bay
    mb_site.add_box_uv(24.20, 27.10, -2.35, 2.35, 0.005, 0.24, "HANS_Concrete_Dark")
    mb_site.add_box_uv(24.36, 26.94, -2.19, 2.19, 0.06, 0.28, "HANS_Mulch_Dark")
    # Natural multi-branch ornamental Japanese maple + dense faceted organic evergreen shrubs (zero smooth balls!)
    rng_f = random.Random(2026)
    mb_site.add_cyl_uv(25.70, 0.55, 0.24, 1.32, 0.065, "HANS_Wood_Bark", segs=8, r_top=0.040)
    for du, dv, dz in [(-0.42, -0.35, 1.85), (0.45, 0.32, 1.92), (-0.22, 0.44, 2.08), (0.36, -0.38, 1.75)]:
        mb_site.add_bar_uv((25.70, 0.55, 1.05), (25.70 + du, 0.55 + dv, dz), 0.026, "HANS_Wood_Bark", segs=6)
    for k in range(56):
        ang = rng_f.uniform(0, 2 * math.pi)
        rad = rng_f.uniform(0.08, 1.08)
        lz = rng_f.uniform(1.42, 2.48) - 0.34 * rad
        rx = rng_f.uniform(0.14, 0.28)
        ry = rng_f.uniform(0.14, 0.28)
        rz = rng_f.uniform(0.09, 0.18)
        mb_site.add_foliage_cluster_uv(25.70 + rad * math.cos(ang), 0.55 + rad * math.sin(ang), lz, rx, ry, rz, "HANS_Foliage_Maple", seed=500 + k)
    # Dense low-profile faceted evergreen foundation shrub mounds along planter bed
    for si, (bc_u, bc_v) in enumerate([(25.55, -1.25), (26.25, -0.75), (25.10, -0.65), (26.15, 1.55), (25.25, 1.55)]):
        for k in range(14):
            ou = bc_u + rng_f.uniform(-0.42, 0.42)
            ov = bc_v + rng_f.uniform(-0.42, 0.42)
            oz = 0.34 + rng_f.uniform(0.0, 0.34)
            rxy = rng_f.uniform(0.13, 0.24)
            mb_site.add_foliage_cluster_uv(ou, ov, oz, rxy, rxy * 0.94, rxy * 0.56, "HANS_Foliage_Green", seed=900 + si * 30 + k)
    # Classic Purdue black cast-iron entrance lamppost
    mb_site.add_cyl_uv(27.35, -0.10, 0.0, 0.35, 0.14, "HANS_Bronze_Frame", segs=10, r_top=0.09)
    mb_site.add_cyl_uv(27.35, -0.10, 0.35, 3.15, 0.055, "HANS_Bronze_Frame", segs=10, r_top=0.045)
    mb_site.add_box_uv(27.18, 27.52, -0.27, 0.07, 3.15, 3.55, "HANS_Lantern_Glow")
    mb_site.add_box_uv(27.14, 27.56, -0.31, 0.11, 3.55, 3.66, "HANS_Bronze_Frame")

    # Compact Purdue Black-and-Gold Hansen Monument Sign on SE plaza clear of entrance doors (matches 2022 photo!)
    mu0, mu1, mv0, mv1 = 28.05, 28.65, -10.80, -8.60
    mb_site.add_box_uv(mu0, mu1, mv0, mv1, 0.008, 0.58, "HANS_Brick")
    mb_site.add_box_uv(mu0 - 0.05, mu1 + 0.05, mv0 - 0.05, mv1 + 0.05, 0.586, 0.70, "HANS_Limestone")
    mb_site.add_box_uv(mu0 + 0.06, mu1 - 0.06, mv0 + 0.08, mv1 - 0.08, 0.706, 2.02, "HANS_Monument_Black")
    mb_site.add_box_uv(mu0 + 0.03, mu1 - 0.03, mv0 + 0.04, mv1 - 0.04, 2.026, 2.12, "HANS_Monument_Gold")
    mb_site.add_quad_u(mu1 - 0.052, mv0 + 0.10, mv1 - 0.10, 0.74, 1.98, "HANS_MonumentSign_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    mb_site.add_quad_u(mu0 + 0.052, mv0 + 0.10, mv1 - 0.10, 0.74, 1.98, "HANS_MonumentSign_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))

    # 6. West 1-Story Mechanical/Service Wing (Z = 0.00..5.05 m, u ∈ [-28.05, -22.44], v ∈ [-6.18, +7.33])
    add_wall_u_with_openings(
        mb_brick, mb_glass, -28.05, -27.71, -6.18, 7.33, 0.008, Z_WEST_WING_TOP - 0.085,
        [(2.60, 5.20, 0.06, 2.65)], mat_wall="HANS_Brick", mat_glass="HANS_Glass_Clear",
    )
    # West service louver bank on lower west wing
    for lv in (-4.4, -1.6):
        mb_bronze.add_box_uv(-28.09, -28.056, lv - 1.0, lv + 1.0, 1.85, 3.85, "HANS_Bronze_Frame")
        for b in range(12):
            bz = 1.94 + b * 0.155
            mb_bronze.add_box_uv(-28.115, -28.094, lv - 0.94, lv + 0.94, bz, bz + 0.045, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(-28.08, -22.45, -6.18, 7.33, Z_WEST_WING_TOP - 0.08, Z_WEST_WING_TOP, "HANS_Bronze_Frame")
    mb_roof.add_box_uv(-27.68, -22.48, -6.14, 7.29, Z_WEST_WING_TOP - 0.30, Z_WEST_WING_TOP - 0.12, "HANS_Roof_TPO")

    # 7. SW 1-Story Loading Dock & Receiving Wing (EXACT GIS V0-V1-V2-V3, Z = 0.00..5.25 m!)
    du0, du1, dv0, dv1 = -31.40, -22.44, -18.93, -11.86
    # South, North, West masonry walls (with 2 wide overhead roll-up dock doors on West face u = -31.40)
    mb_brick.add_box_uv(du0, du1, dv0, dv0 + WALL_T, 0.014, Z_DOCK_TOP - 0.085, "HANS_Brick")
    mb_brick.add_box_uv(du0, -28.10, dv1 - WALL_T, dv1, 0.014, Z_DOCK_TOP - 0.085, "HANS_Brick")
    # West loading dock wall with twin overhead door cutouts (Z = 1.15..4.15)
    dock_ops = [(-18.10, -15.65, 1.15, 4.15), (-15.05, -12.60, 1.15, 4.15)]
    add_wall_u_with_openings(
        mb_brick, mb_glass, du0, du0 + WALL_T, dv0 + WALL_T + 0.006, dv1 - WALL_T - 0.006, 0.014, Z_DOCK_TOP - 0.085,
        dock_ops, mat_wall="HANS_Brick", mat_glass="HANS_Glass_Ext",
    )
    # Sectional insulated overhead loading dock doors + concrete dock bumper curb + steel bollards + rain canopy
    for ov0, ov1, oz0, oz1 in dock_ops:
        for s in range(5):
            sz0 = oz0 + 0.06 + s * 0.58
            sz1 = sz0 + 0.54
            if s == 3:
                continue  # leave glazed vision row at s==3!
            mb_bronze.add_box_uv(du0 + 0.06, du0 + 0.16, ov0 + 0.07, ov1 - 0.07, sz0, sz1, "HANS_Dock_Door")
        # Pair of heavy black rubber dock bumpers below each bay
        for bv in (ov0 + 0.20, ov1 - 0.20):
            mb_bronze.add_box_uv(du0 - 0.14, du0 - 0.01, bv - 0.16, bv + 0.16, 0.85, 1.25, "HANS_Rubber_Black")
    # Dock apron concrete deck & protective yellow steel bollards
    mb_site.add_box_uv(du0 - 0.65, du0 - 0.015, dv0, dv1, 0.000, 1.138, "HANS_Concrete")
    for bv in (-18.65, -15.35, -12.15):
        mb_site.add_cyl_uv(du0 - 0.88, bv, 0.006, 1.10, 0.08, "HANS_Safety_Yellow", segs=10)
    # Overhanging dark-bronze loading dock metal canopy
    mb_bronze.add_box_uv(du0 - 1.95, du0 - 0.015, dv0 + 0.10, dv1 - 0.10, 4.35, 4.55, "HANS_Bronze_Panel")
    for bv in (-18.40, -15.35, -12.30):
        mb_bronze.add_box_uv(du0 - 1.85, du0 - 0.02, bv - 0.04, bv + 0.04, 4.556, 4.62, "HANS_Bronze_Frame")
    # Loading dock parapet coping + flat TPO roof
    mb_bronze.add_box_uv(du0 - 0.03, du1 - 0.01, dv0 - 0.03, dv0 + WALL_T + 0.02, Z_DOCK_TOP - 0.08, Z_DOCK_TOP, "HANS_Bronze_Frame")
    mb_bronze.add_box_uv(du0 - 0.03, -28.10, dv1 - WALL_T - 0.02, dv1 + 0.03, Z_DOCK_TOP - 0.08, Z_DOCK_TOP, "HANS_Bronze_Frame")
    mb_bronze.add_box_uv(du0 - 0.03, du0 + WALL_T + 0.02, dv0 + WALL_T + 0.02, dv1 - WALL_T - 0.02, Z_DOCK_TOP - 0.08, Z_DOCK_TOP, "HANS_Bronze_Frame")
    mb_roof.add_box_uv(du0 + WALL_T + 0.015, du1 - 0.04, dv0 + WALL_T + 0.015, dv1 - WALL_T - 0.015, Z_DOCK_TOP - 0.30, Z_DOCK_TOP - 0.12, "HANS_Roof_TPO")

    # 8. Main Light-Grey TPO Roof Deck (Z = 18.288 m) + SW Elevator/Mechanical Penthouse (Z = 22.43 m) + 7 Exhaust Arrays
    mb_roof.add_box_uv(U_MIN + WALL_T + 0.015, U_MAX - WALL_T - 0.015, V_MIN + WALL_T + 0.015, V_MAX - WALL_T - 0.015, Z_ROOF_DECK - 0.32, Z_ROOF_DECK, "HANS_Roof_TPO")

    # SW Elevator / Mechanical Penthouse (EXACT LiDAR u ∈ [-13.20, -6.68], v ∈ [-20.00, -8.89], Z = 22.43 m!)
    pu0, pu1, pv0, pv1 = -13.20, -6.68, -19.65, -8.89
    mb_bronze.add_box_uv(pu0, pu1, pv0, pv1, Z_ROOF_DECK + 0.01, Z_PENTHOUSE_TOP - 0.085, "HANS_Bronze_Panel")
    mb_bronze.add_box_uv(pu0 - 0.04, pu1 + 0.04, pv0 - 0.04, pv1 + 0.04, Z_PENTHOUSE_TOP - 0.08, Z_PENTHOUSE_TOP, "HANS_Bronze_Frame")
    mb_roof.add_box_uv(pu0 + 0.25, pu1 - 0.25, pv0 + 0.25, pv1 - 0.25, Z_PENTHOUSE_TOP + 0.006, Z_PENTHOUSE_TOP + 0.03, "HANS_Roof_TPO")
    # Penthouse intake louver bank on North face
    mb_bronze.add_box_uv(pu0 + 0.90, pu1 - 0.90, pv1 + 0.01, pv1 + 0.07, Z_ROOF_DECK + 1.0, Z_PENTHOUSE_TOP - 0.75, "HANS_Bronze_Frame")
    for b in range(10):
        bz = Z_ROOF_DECK + 1.12 + b * 0.23
        mb_bronze.add_box_uv(pu0 + 1.0, pu1 - 1.0, pv1 + 0.04, pv1 + 0.09, bz, bz + 0.05, "HANS_Bronze_Panel")

    # 7 Signature Rooftop Lab Fume-Hood Exhaust Stack & Ductwork Arrays (matching 2023 ortho!)
    def add_exhaust_rack(u0, u1, v0, v1, n_stacks_u=4, n_stacks_v=2, stack_h=3.6, orient="u"):
        zr = Z_ROOF_DECK + 0.01
        # Galvanized steel dunnage support frame
        mb_roof.add_box_uv(u0, u1, v0, v0 + 0.16, zr + 0.85, zr + 1.02, "HANS_Galv_Metal")
        mb_roof.add_box_uv(u0, u1, v1 - 0.16, v1, zr + 0.85, zr + 1.02, "HANS_Galv_Metal")
        for lu in (u0 + 0.12, 0.5 * (u0 + u1), u1 - 0.12):
            for lv in (v0 + 0.08, v1 - 0.08):
                mb_roof.add_box_uv(lu - 0.06, lu + 0.06, lv - 0.06, lv + 0.06, zr, zr + 0.85, "HANS_Galv_Metal")
        # Horizontal insulated white manifold plenum
        mb_roof.add_box_uv(u0 + 0.25, u1 - 0.25, v0 + 0.35, v1 - 0.35, zr + 1.02, zr + 1.95, "HANS_White_Duct")
        # High-plume vertical cylindrical laboratory fume-hood exhaust stacks!
        for iu in range(n_stacks_u):
            su = u0 + (u1 - u0) * (iu + 0.5) / n_stacks_u
            for iv in range(n_stacks_v):
                sv = v0 + (v1 - v0) * (iv + 0.5) / n_stacks_v
                # Fan housing base
                mb_roof.add_cyl_uv(su, sv, zr + 1.95, zr + 2.45, 0.34, "HANS_Galv_Metal", segs=12)
                # Tall white/galvanized dilution stack rising to ~22.0-23.2 m (visible above East roof!)
                sh = stack_h + ((iu + iv) % 2) * 0.45
                mb_roof.add_cyl_uv(su, sv, zr + 2.45, zr + sh, 0.22, "HANS_White_Duct", segs=12, r_top=0.19)
                mb_roof.add_cyl_uv(su, sv, zr + sh, zr + sh + 0.26, 0.26, "HANS_Galv_Metal", segs=12, r_top=0.23)

    # 6 Perimeter Tower Exhaust Arrays + 1 Central Spine Array (exact 2023 ortho positions!)
    add_exhaust_rack(14.5, 20.8, 6.6, 12.6, n_stacks_u=4, n_stacks_v=2, stack_h=3.8)    # NE array
    add_exhaust_rack(14.5, 20.8, -12.6, -6.6, n_stacks_u=4, n_stacks_v=2, stack_h=3.8)  # SE array
    add_exhaust_rack(-5.6, 0.8, 10.6, 17.0, n_stacks_u=4, n_stacks_v=2, stack_h=4.2)    # North array
    add_exhaust_rack(-1.0, 5.2, -16.8, -10.5, n_stacks_u=4, n_stacks_v=2, stack_h=4.1)  # South array
    add_exhaust_rack(-20.8, -14.8, 6.8, 12.8, n_stacks_u=3, n_stacks_v=2, stack_h=3.7)  # NW array
    add_exhaust_rack(-20.8, -14.8, -12.0, -6.2, n_stacks_u=3, n_stacks_v=2, stack_h=3.7)# SW array
    add_exhaust_rack(0.8, 6.2, -4.5, 4.8, n_stacks_u=2, n_stacks_v=4, stack_h=4.3)      # Central spine array

    # Iconic L-shaped white insulated supply duct on West roof (prominent in 2023 ortho!)
    zr = Z_ROOF_DECK + 0.01
    mb_roof.add_box_uv(-21.2, -15.0, 4.5, 5.8, zr + 0.45, zr + 1.55, "HANS_White_Duct")
    mb_roof.add_box_uv(-21.2, -19.8, 1.5, 4.5, zr + 0.45, zr + 1.55, "HANS_White_Duct")
    mb_roof.add_box_uv(-19.8, -15.6, 1.5, 2.8, zr + 0.45, zr + 1.55, "HANS_White_Duct")
    # Twin circular dark-housed roof air-handling blowers south of L-duct (exact 2023 ortho!)
    mb_roof.add_box_uv(-20.5, -15.8, -4.6, -1.6, zr + 0.15, zr + 1.65, "HANS_Galv_Metal")
    mb_roof.add_cyl_uv(-19.0, -3.1, zr + 1.65, zr + 2.20, 0.85, "HANS_Galv_Metal", segs=16)
    mb_roof.add_cyl_uv(-17.1, -3.1, zr + 1.65, zr + 2.20, 0.85, "HANS_Galv_Metal", segs=16)
    # Auxiliary rooftop condenser/exhaust units near North-East center
    mb_roof.add_box_uv(5.6, 9.8, 11.8, 15.2, zr + 0.10, zr + 1.95, "HANS_Galv_Metal")
    mb_roof.add_cyl_uv(6.8, 13.5, zr + 1.95, zr + 2.45, 0.72, "HANS_Bronze_Frame", segs=14)
    mb_roof.add_cyl_uv(8.6, 13.5, zr + 1.95, zr + 2.45, 0.72, "HANS_Bronze_Frame", segs=14)


# ---------------------------------------------------------------------------
# Reusable Interior Furniture & Scientific Laboratory Prop Helpers
# ---------------------------------------------------------------------------
def add_cove_baseboard_room(mb, u0, u1, v0, v1, z_fl, skip_sides=()):
    """Add crisp 100 mm dark rubber cove baseboards inset 8 mm clear of walls & 10 mm above wall bottom."""
    bt = 0.016
    bh = 0.105
    z0, z1 = z_fl + 0.028, z_fl + 0.028 + bh
    if "-u" not in skip_sides:
        mb.add_box_uv(u0 + 0.008, u0 + 0.008 + bt, v0 + 0.03, v1 - 0.03, z0, z1, "HANS_Rubber_Cove")
    if "+u" not in skip_sides:
        mb.add_box_uv(u1 - 0.008 - bt, u1 - 0.008, v0 + 0.03, v1 - 0.03, z0, z1, "HANS_Rubber_Cove")
    if "-v" not in skip_sides:
        mb.add_box_uv(u0 + 0.03, u1 - 0.03, v0 + 0.008, v0 + 0.008 + bt, z0, z1, "HANS_Rubber_Cove")
    if "+v" not in skip_sides:
        mb.add_box_uv(u0 + 0.03, u1 - 0.03, v1 - 0.008 - bt, v1 - 0.008, z0, z1, "HANS_Rubber_Cove")


def add_troffer_light(mb_ceil, lights_spec, uc, vc, z_ceil, length_u=1.18, length_v=0.58,
                      energy=145.0, color=(0.98, 0.99, 1.0), is_downlight=False, emit_light=True):
    """Physical recessed 2x4 LED troffer (or round downlight) + optional calibrated invisible native Cycles AREA light."""
    if is_downlight:
        mb_ceil.add_cyl_uv(uc, vc, z_ceil - 0.018, z_ceil - 0.002, 0.13, "HANS_Ceiling_Grid", segs=12)
        mb_ceil.add_cyl_uv(uc, vc, z_ceil - 0.022, z_ceil - 0.010, 0.10, "HANS_LED_Diffuser", segs=12)
        if emit_light:
            lights_spec.append((uc, vc, z_ceil - 0.055, 1.4, 1.4, energy, color))
    else:
        mb_ceil.add_box_uv(uc - length_u * 0.5, uc + length_u * 0.5, vc - length_v * 0.5, vc + length_v * 0.5,
                           z_ceil - 0.022, z_ceil - 0.003, "HANS_Ceiling_Grid")
        mb_ceil.add_box_uv(uc - length_u * 0.46, uc + length_u * 0.46, vc - length_v * 0.44, vc + length_v * 0.44,
                           z_ceil - 0.028, z_ceil - 0.016, "HANS_LED_Diffuser")
        if emit_light:
            lights_spec.append((uc, vc, z_ceil - 0.058, max(1.6, length_u), max(1.4, length_v), energy, color))


def add_lab_island_bench(mb, u0, u1, vc, z_fl, with_reagents=True):
    """Detailed wet-research laboratory island bench: oak/grey casework, black epoxy top, reagent shelf, sinks, glassware."""
    bw = 1.48  # total depth in V
    v0, v1 = vc - bw * 0.5, vc + bw * 0.5
    z_top = z_fl + 0.92
    # Toe kick recessed base
    mb.add_box_uv(u0 + 0.06, u1 - 0.06, v0 + 0.08, v1 - 0.08, z_fl + 0.018, z_fl + 0.11, "HANS_Rubber_Cove")
    # Modular base cabinets (drawers & doors on both sides)
    n_cab = max(2, int(round((u1 - u0) / 0.95)))
    cw = (u1 - u0 - 0.10) / n_cab
    for i in range(n_cab):
        ca = u0 + 0.05 + i * cw + 0.012
        cb = u0 + 0.05 + (i + 1) * cw - 0.012
        mat_cab = "HANS_Casework_Oak" if i % 2 == 0 else "HANS_Casework_Grey"
        mb.add_box_uv(ca, cb, v0 + 0.03, v1 - 0.03, z_fl + 0.11, z_top - 0.04, mat_cab)
        # Stainless drawer pulls on both sides
        for sv in (v0 + 0.01, v1 - 0.025):
            mb.add_box_uv(0.5 * (ca + cb) - 0.08, 0.5 * (ca + cb) + 0.08, sv, sv + 0.015, z_fl + 0.72, z_fl + 0.75, "HANS_Stainless_Steel")
            mb.add_box_uv(0.5 * (ca + cb) - 0.08, 0.5 * (ca + cb) + 0.08, sv, sv + 0.015, z_fl + 0.45, z_fl + 0.48, "HANS_Stainless_Steel")
    # Thick chemical-resistant matte black epoxy countertop
    mb.add_box_uv(u0, u1, v0, v1, z_top - 0.04, z_top, "HANS_Lab_Epoxy_Black")
    # Open brushed-stainless vertical uprights supporting 2 open epoxy reagent shelves (sleek & unobstructed sightlines!)
    n_posts = max(3, int(round((u1 - u0) / 1.8)))
    for pi in range(n_posts):
        pu = u0 + 0.25 + (u1 - u0 - 0.50) * pi / max(1, n_posts - 1)
        mb.add_box_uv(pu - 0.025, pu + 0.025, vc - 0.04, vc + 0.04, z_top + 0.004, z_top + 0.92, "HANS_Stainless_Steel")
    for sz in (z_top + 0.44, z_top + 0.80):
        mb.add_box_uv(u0 + 0.14, u1 - 0.14, vc - 0.22, vc + 0.22, sz, sz + 0.028, "HANS_Lab_Epoxy_Black")
    # End epoxy cup sink + stainless gooseneck lab faucet (offset 6 mm above bench top -> zero overlap)
    mb.add_box_uv(u1 - 0.56, u1 - 0.14, vc - 0.26, vc + 0.26, z_top + 0.005, z_top + 0.028, "HANS_Rubber_Black")
    mb.add_cyl_uv(u1 - 0.62, vc, z_top + 0.005, z_top + 0.34, 0.016, "HANS_Stainless_Steel", segs=8)
    mb.add_box_uv(u1 - 0.62, u1 - 0.42, vc - 0.016, vc + 0.016, z_top + 0.32, z_top + 0.35, "HANS_Stainless_Steel")
    # Reagent bottles, conical flasks, pipette racks, microcentrifuge & benchtop computer monitor
    if with_reagents:
        rng = random.Random(int((u0 * 10 + vc * 17 + z_fl * 23) * 100))
        mats_b = ["HANS_Bottle_Amber", "HANS_Bottle_Blue", "HANS_Bottle_Clear"]
        for k in range(max(5, int((u1 - u0) * 2.4))):
            bu = u0 + 0.35 + (u1 - u0 - 0.90) * k / max(1, int((u1 - u0) * 2.4))
            bv = vc + rng.choice([-0.12, 0.12])
            sz = rng.choice([z_top + 0.472, z_top + 0.832])
            bh = rng.uniform(0.11, 0.21)
            br = rng.uniform(0.032, 0.050)
            mb.add_cyl_uv(bu, bv, sz, sz + bh, br, rng.choice(mats_b), segs=8)
            mb.add_cyl_uv(bu, bv, sz + bh, sz + bh + 0.028, br * 0.55, "HANS_Rubber_Black", segs=8)
        # Benchtop analytical instrument / microcentrifuge + lab computer monitor
        iu = u0 + 0.65
        mb.add_box_uv(iu - 0.22, iu + 0.22, v0 + 0.14, v0 + 0.52, z_top + 0.005, z_top + 0.28, "HANS_White_Duct")
        mb.add_box_uv(iu - 0.18, iu + 0.18, v0 + 0.16, v0 + 0.46, z_top + 0.285, z_top + 0.32, "HANS_Casework_Grey")
        mu = 0.5 * (u0 + u1)
        mb.add_box_uv(mu - 0.26, mu + 0.26, v1 - 0.38, v1 - 0.32, z_top + 0.10, z_top + 0.44, "HANS_Rubber_Black")
        mb.add_box_uv(mu - 0.23, mu + 0.23, v1 - 0.312, v1 - 0.304, z_top + 0.13, z_top + 0.41, "HANS_Monitor_Screen")
        mb.add_box_uv(mu - 0.06, mu + 0.06, v1 - 0.40, v1 - 0.326, z_top + 0.005, z_top + 0.12, "HANS_Stainless_Steel")
    # Ergonomic lab stools with chrome foot-ring tucked along both sides of bench
    for su in (u0 + 0.95, 0.5 * (u0 + u1), u1 - 1.05):
        for sv in (v0 - 0.34, v1 + 0.34):
            mb.add_cyl_uv(su, sv, z_fl + 0.024, z_fl + 0.06, 0.22, "HANS_Stainless_Steel", segs=8)
            mb.add_cyl_uv(su, sv, z_fl + 0.06, z_fl + 0.58, 0.028, "HANS_Stainless_Steel", segs=8)
            mb.add_cyl_uv(su, sv, z_fl + 0.24, z_fl + 0.265, 0.17, "HANS_Stainless_Steel", segs=12)
            mb.add_cyl_uv(su, sv, z_fl + 0.58, z_fl + 0.64, 0.18, "HANS_Fabric_Charcoal", segs=12)


def add_fume_hood(mb, mb_glass, uc, vc, z_fl, facing="+v"):
    """Full-height chemical fume hood with glowing internal task light, epoxy deck, raised clear glass sash & exhaust collar."""
    w = 1.65
    d = 0.88
    u0, u1 = uc - w * 0.5, uc + w * 0.5
    v0, v1 = vc - d * 0.5, vc + d * 0.5
    # Base flammable/acid storage cabinet (offset 7 mm above cove bottom -> zero coplanar overlap)
    mb.add_box_uv(u0, u1, v0, v1, z_fl + 0.034, z_fl + 0.90, "HANS_Casework_Grey")
    mb.add_box_uv(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_fl + 0.905, z_fl + 0.95, "HANS_Lab_Epoxy_Black")
    # Upper hood enclosure + interior bright glowing work-zone light strip!
    mb.add_box_uv(u0, u0 + 0.14, v0, v1, z_fl + 0.955, z_fl + 2.48, "HANS_FumeHood_Body")
    mb.add_box_uv(u1 - 0.14, u1, v0, v1, z_fl + 0.955, z_fl + 2.48, "HANS_FumeHood_Body")
    mb.add_box_uv(u0, u1, v0, v1, z_fl + 2.08, z_fl + 2.52, "HANS_FumeHood_Body")
    mb.add_box_uv(u0 + 0.25, u1 - 0.25, vc - 0.12, vc + 0.12, z_fl + 2.04, z_fl + 2.075, "HANS_LED_Diffuser")
    if facing == "+v":
        mb.add_box_uv(u0 + 0.145, u1 - 0.145, v0 + 0.005, v0 + 0.12, z_fl + 0.955, z_fl + 2.075, "HANS_Drywall_White")
        mb_glass.add_quad_v(v1 - 0.06, u0 + 0.15, u1 - 0.15, z_fl + 1.38, z_fl + 2.06, "HANS_Glass_Clear", face_pos=True)
        mb.add_box_uv(u0 + 0.15, u1 - 0.15, v1 - 0.09, v1 - 0.02, z_fl + 1.35, z_fl + 1.41, "HANS_Stainless_Steel")
    else:
        mb.add_box_uv(u0 + 0.145, u1 - 0.145, v1 - 0.12, v1 - 0.005, z_fl + 0.955, z_fl + 2.075, "HANS_Drywall_White")
        mb_glass.add_quad_v(v0 + 0.06, u0 + 0.15, u1 - 0.15, z_fl + 1.38, z_fl + 2.06, "HANS_Glass_Clear", face_pos=False)
        mb.add_box_uv(u0 + 0.15, u1 - 0.15, v0 + 0.02, v0 + 0.09, z_fl + 1.35, z_fl + 1.41, "HANS_Stainless_Steel")
    # Exhaust duct collar rising to ceiling
    mb.add_cyl_uv(uc, vc, z_fl + 2.525, z_fl + 3.12, 0.16, "HANS_Galv_Metal", segs=12)
    # Interior glassware on epoxy work surface
    mb.add_cyl_uv(uc - 0.25, vc, z_fl + 0.956, z_fl + 1.18, 0.055, "HANS_Bottle_Amber", segs=8)
    mb.add_cyl_uv(uc + 0.20, vc, z_fl + 0.956, z_fl + 1.14, 0.045, "HANS_Bottle_Blue", segs=8)


def add_ultra_low_freezer(mb, uc, vc, z_fl):
    """-80C upright laboratory ultra-low temperature freezer with stainless handle & digital control panel."""
    mb.add_box_uv(uc - 0.48, uc + 0.48, vc - 0.44, vc + 0.44, z_fl + 0.018, z_fl + 1.96, "HANS_White_Duct")
    mb.add_box_uv(uc - 0.46, uc + 0.46, vc + 0.44, vc + 0.48, z_fl + 0.12, z_fl + 1.90, "HANS_Casework_Grey")
    mb.add_box_uv(uc + 0.30, uc + 0.38, vc + 0.48, vc + 0.54, z_fl + 0.95, z_fl + 1.45, "HANS_Stainless_Steel")
    mb.add_box_uv(uc - 0.25, uc + 0.15, vc + 0.48, vc + 0.50, z_fl + 1.62, z_fl + 1.78, "HANS_Monitor_Screen")


def add_office_desk_set(mb, uc, vc, z_fl, chair_dir="+v"):
    """Executive/PI desk with ergonomic 5-star swivel chair, monitor, and bookshelf."""
    # Oak desk top + pedestal legs (rest cleanly at z_fl + 0.034 -> clear of carpet/VCT floor!)
    mb.add_box_uv(uc - 0.85, uc + 0.85, vc - 0.42, vc + 0.42, z_fl + 0.72, z_fl + 0.76, "HANS_Casework_Oak")
    mb.add_box_uv(uc - 0.82, uc - 0.42, vc - 0.38, vc + 0.38, z_fl + 0.034, z_fl + 0.72, "HANS_Casework_Oak")
    mb.add_box_uv(uc + 0.42, uc + 0.82, vc - 0.38, vc + 0.38, z_fl + 0.034, z_fl + 0.72, "HANS_Casework_Oak")
    # Desktop monitor & keyboard
    mb.add_box_uv(uc - 0.28, uc + 0.28, vc - 0.14, vc - 0.10, z_fl + 0.86, z_fl + 1.18, "HANS_Rubber_Black")
    mb.add_box_uv(uc - 0.25, uc + 0.25, vc - 0.098, vc - 0.092, z_fl + 0.89, z_fl + 1.15, "HANS_Monitor_Screen")
    mb.add_box_uv(uc - 0.06, uc + 0.06, vc - 0.16, vc - 0.10, z_fl + 0.76, z_fl + 0.88, "HANS_Stainless_Steel")
    # Contoured ergonomic swivel chair
    cv = vc + (0.68 if chair_dir == "+v" else -0.68)
    mb.add_cyl_uv(uc, cv, z_fl + 0.034, z_fl + 0.08, 0.28, "HANS_Rubber_Black", segs=10)
    mb.add_cyl_uv(uc, cv, z_fl + 0.08, z_fl + 0.44, 0.032, "HANS_Stainless_Steel", segs=8)
    mb.add_box_uv(uc - 0.24, uc + 0.24, cv - 0.23, cv + 0.23, z_fl + 0.44, z_fl + 0.50, "HANS_Fabric_Charcoal")
    bv = cv + (0.20 if chair_dir == "+v" else -0.20)
    mb.add_box_uv(uc - 0.23, uc + 0.23, bv - 0.04, bv + 0.04, z_fl + 0.50, z_fl + 0.96, "HANS_Fabric_Charcoal")


def add_stairwell_flight(mb, u0, u1, v0, v1, z_lo, z_hi):
    """Code-compliant U-turn concrete fire stairwell with anti-slip nosings, mid-landing & 1.07 m stainless guardrails."""
    z_mid = 0.5 * (z_lo + z_hi)
    um = 0.5 * (u0 + u1)
    # Mid-level landing at north end (v1 - 1.35 .. v1 - 0.05)
    v_land = v1 - 1.35
    mb.add_box_uv(u0 + 0.05, u1 - 0.05, v_land, v1 - 0.05, z_mid - 0.16, z_mid, "HANS_Concrete")
    # Flight 1 (west run: going north from v0 + 1.15 to v_land, rising z_lo -> z_mid)
    n_steps = 11
    run_len = v_land - (v0 + 1.15)
    step_d = run_len / n_steps
    step_h = (z_mid - z_lo) / n_steps
    for s in range(n_steps):
        sv0 = v0 + 1.15 + s * step_d
        sv1 = sv0 + step_d + 0.02
        sz1 = z_lo + (s + 1) * step_h
        mb.add_box_uv(u0 + 0.06, um - 0.08, sv0, sv1, max(z_lo, sz1 - 0.22), sz1, "HANS_Concrete")
        # Dark anti-slip rubber stair nosing strip on every tread (inset 8 mm from tread edges)
        mb.add_box_uv(u0 + 0.09, um - 0.11, sv0 + 0.008, sv0 + 0.056, sz1 + 0.004, sz1 + 0.012, "HANS_Rubber_Black")
    # Flight 2 (east run: going south from v_land back to v0 + 1.15, rising z_mid -> z_hi)
    for s in range(n_steps):
        sv1 = v_land - s * step_d
        sv0 = sv1 - step_d - 0.02
        sz1 = z_mid + (s + 1) * step_h
        mb.add_box_uv(um + 0.08, u1 - 0.06, sv0, sv1, max(z_mid, sz1 - 0.22), sz1, "HANS_Concrete")
        if s < n_steps - 1:
            mb.add_box_uv(um + 0.11, u1 - 0.09, sv1 - 0.056, sv1 - 0.008, sz1 + 0.004, sz1 + 0.012, "HANS_Rubber_Black")
    # Continuous stainless-steel center balusters + SLOPED continuous top & mid handrails (1.07 m high!)
    v_start = v0 + 1.18
    v_end = v_land + 0.05
    for k in range(6):
        tv = v_start + (v_end - v_start) * k / 5.0
        tz1 = z_lo + (z_mid - z_lo) * k / 5.0
        tz2 = z_hi - (z_hi - z_mid) * k / 5.0
        mb.add_cyl_uv(um - 0.06, tv, tz1, tz1 + 1.07, 0.018, "HANS_Stainless_Steel", segs=8)
        mb.add_cyl_uv(um + 0.06, tv, tz2, tz2 + 1.07, 0.018, "HANS_Stainless_Steel", segs=8)
    # Sloped continuous top handrail (1.07 m) & mid safety rail (0.58 m) on BOTH flights!
    for h_off, rad in [(1.07, 0.024), (0.58, 0.014)]:
        mb.add_bar_uv((um - 0.06, v_start, z_lo + h_off), (um - 0.06, v_end, z_mid + h_off), rad, "HANS_Stainless_Steel")
        mb.add_bar_uv((um + 0.06, v_end, z_mid + h_off), (um + 0.06, v_start, z_hi + h_off), rad, "HANS_Stainless_Steel")
        # U-turn return bar connecting both flights at mid-landing
        mb.add_bar_uv((um - 0.06, v_end, z_mid + h_off), (um + 0.06, v_end, z_mid + h_off), rad, "HANS_Stainless_Steel")
        # Upper landing perimeter safety guardrail along exposed floor cutout edge (v = v0 + 0.08, u = u0..um)
        mb.add_bar_uv((u0 + 0.08, v0 + 0.08, z_hi + h_off), (um - 0.06, v0 + 0.08, z_hi + h_off), rad, "HANS_Stainless_Steel")
    # Vertical corner posts for upper landing guardrail
    for pu in (u0 + 0.08, 0.5 * (u0 + um), um - 0.06):
        mb.add_cyl_uv(pu, v0 + 0.08, z_hi, z_hi + 1.07, 0.018, "HANS_Stainless_Steel", segs=8)


def add_restroom_core(mb, u0, u1, v0, v1, z_fl, z_ceil):
    """Furnished Men's & Women's restroom pair with ceramic tile floor, partitions, and quartz vanity."""
    mb.add_box_uv(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, z_fl + 0.021, z_fl + 0.030, "HANS_Tile_Restroom")
    um = 0.5 * (u0 + u1)
    # Center dividing partition wall (clear of floor tile & outer walls)
    mb.add_box_uv(um - 0.08, um + 0.08, v0 + 0.08, v1 - 0.08, z_fl + 0.032, z_ceil - 0.015, "HANS_Drywall_White")
    for su0, su1 in [(u0 + 0.08, um - 0.10), (um + 0.10, u1 - 0.08)]:
        # Vanity counter + mirror along v0 wall
        mb.add_box_uv(su0 + 0.15, su1 - 0.15, v0 + 0.10, v0 + 0.66, z_fl + 0.78, z_fl + 0.85, "HANS_Limestone")
        mb.add_box_uv(su0 + 0.25, su1 - 0.25, v0 + 0.08, v0 + 0.11, z_fl + 1.05, z_fl + 1.98, "HANS_Stainless_Steel")
        # 2 toilet stall partitions along v1 wall (clear of v1 wall by 25 mm!)
        for px in (su0 + 0.95, su0 + 1.90):
            if px < su1 - 0.35:
                mb.add_box_uv(px - 0.02, px + 0.02, v1 - 1.55, v1 - 0.09, z_fl + 0.28, z_fl + 1.95, "HANS_Casework_Grey")


def add_partition_v(mb, vc, u0, u1, z_fl, z_ceil, door_us=(), mat="HANS_Drywall_White"):
    """Interior partition wall along U (at v=vc) with true full-height walkable doorways (door_us = [(da, db), ...])."""
    t = 0.14
    v0, v1 = vc - t * 0.5, vc + t * 0.5
    z_door = z_fl + 2.22
    splits = sorted(set([u0, u1] + [x for d in door_us for x in d if u0 < x < u1]))
    for i in range(len(splits) - 1):
        ua, ub = splits[i], splits[i + 1]
        um = 0.5 * (ua + ub)
        in_door = any(da - 1e-4 <= um <= db + 1e-4 for da, db in door_us)
        if in_door:
            # Header lintel above doorway + dark bronze door jamb frames (offset 6 mm from drywall & floor!)
            mb.add_box_uv(ua + 0.005, ub - 0.005, v0, v1, z_door + 0.006, z_ceil - 0.015, mat)
            mb.add_box_uv(ua + 0.005, ua + 0.048, v0 - 0.018, v1 + 0.018, z_fl + 0.025, z_door - 0.045, "HANS_Bronze_Frame")
            mb.add_box_uv(ub - 0.048, ub - 0.005, v0 - 0.018, v1 + 0.018, z_fl + 0.025, z_door - 0.045, "HANS_Bronze_Frame")
            mb.add_box_uv(ua + 0.005, ub - 0.005, v0 - 0.018, v1 + 0.018, z_door - 0.045, z_door, "HANS_Bronze_Frame")
        else:
            mb.add_box_uv(ua + 0.012, ub - 0.012, v0, v1, z_fl + 0.022, z_ceil - 0.015, mat)
            # Cove baseboards offset 6 mm off drywall & 5 mm above wall bottom -> ZERO coplanar overlap!
            mb.add_box_uv(ua + 0.03, ub - 0.03, v0 - 0.022, v0 - 0.006, z_fl + 0.027, z_fl + 0.125, "HANS_Rubber_Cove")
            mb.add_box_uv(ua + 0.03, ub - 0.03, v1 + 0.006, v1 + 0.022, z_fl + 0.027, z_fl + 0.125, "HANS_Rubber_Cove")


def add_partition_u(mb, uc, v0, v1, z_fl, z_ceil, door_vs=(), mat="HANS_Drywall_White"):
    """Interior partition wall along V (at u=uc) with true walkable doorways."""
    t = 0.14
    u0, u1 = uc - t * 0.5, uc + t * 0.5
    z_door = z_fl + 2.22
    splits = sorted(set([v0, v1] + [x for d in door_vs for x in d if v0 < x < v1]))
    for i in range(len(splits) - 1):
        va, vb = splits[i], splits[i + 1]
        vm = 0.5 * (va + vb)
        in_door = any(da - 1e-4 <= vm <= db + 1e-4 for da, db in door_vs)
        if in_door:
            mb.add_box_uv(u0, u1, va + 0.005, vb - 0.005, z_door + 0.006, z_ceil - 0.015, mat)
            mb.add_box_uv(u0 - 0.018, u1 + 0.018, va + 0.005, va + 0.048, z_fl + 0.025, z_door - 0.045, "HANS_Bronze_Frame")
            mb.add_box_uv(u0 - 0.018, u1 + 0.018, vb - 0.048, vb - 0.005, z_fl + 0.025, z_door - 0.045, "HANS_Bronze_Frame")
            mb.add_box_uv(u0 - 0.018, u1 + 0.018, va + 0.005, vb - 0.005, z_door - 0.045, z_door, "HANS_Bronze_Frame")
        else:
            mb.add_box_uv(u0, u1, va + 0.012, vb - 0.012, z_fl + 0.022, z_ceil - 0.015, mat)
            mb.add_box_uv(u0 - 0.022, u0 - 0.006, va + 0.03, vb - 0.03, z_fl + 0.027, z_fl + 0.125, "HANS_Rubber_Cove")
            mb.add_box_uv(u1 + 0.006, u1 + 0.022, va + 0.03, vb - 0.03, z_fl + 0.027, z_fl + 0.125, "HANS_Rubber_Cove")


# ---------------------------------------------------------------------------
# Complete 5-Level Walkable Interior Builder (Basement + Floors 1, 2, 3, 4)
# ---------------------------------------------------------------------------
def build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec):
    # Inner clear envelope of the main brick shell (inset by WALL_T + DW_GAP to guarantee ZERO coplanar overlap!)
    iu0 = U_MIN + WALL_T + DW_GAP   # -22.052
    iu1 = U_MAX - WALL_T - DW_GAP   # +21.882
    iv0 = V_MIN + WALL_T + DW_GAP   # -19.682
    iv1 = V_MAX - WALL_T - DW_GAP   # +19.732

    # Ground floor inner bounds (recessed by 1.55 m on E/N/S except lobby center)
    f1_iu0 = iu0
    f1_iu1 = U_MAX - 1.55 - WALL_T - DW_GAP  # +20.33
    f1_iv0 = V_MIN + 1.55 + WALL_T + DW_GAP  # -18.13
    f1_iv1 = V_MAX - 1.55 - WALL_T - DW_GAP  # +18.18

    # Structural floor slabs for F1, F2, F3, F4 (stop 10 mm inside brick walls -> ZERO exterior protrusion!)
    for fz in (Z_F1, Z_F2, Z_F3, Z_F4):
        if fz == Z_F1:
            mb_struct.add_box_uv(U_MIN + 0.05, U_MAX - 0.05, V_MIN + 0.05, V_MAX - 0.05, fz - 0.28, fz, "HANS_Concrete")
        else:
            # Leave open shaft holes for the 2 main stairwells & SW elevator core!
            # Main slab minus stairwell cutouts (NE stairwell u:[15.8, 19.6], v:[6.6, 11.4] and NW/W stairwell u:[-19.8, -16.0], v:[6.6, 11.4])
            # Build clean strip slabs around stairwell shafts so stairs pass cleanly floor-to-floor!
            mb_struct.add_box_uv(U_MIN + WALL_T + 0.01, U_MAX - WALL_T - 0.01, V_MIN + WALL_T + 0.01, 6.50, fz - 0.28, fz, "HANS_Concrete")
            mb_struct.add_box_uv(U_MIN + WALL_T + 0.01, U_MAX - WALL_T - 0.01, 11.50, V_MAX - WALL_T - 0.01, fz - 0.28, fz, "HANS_Concrete")
            mb_struct.add_box_uv(-15.90, 15.70, 6.50, 11.50, fz - 0.28, fz, "HANS_Concrete")
            mb_struct.add_box_uv(U_MIN + WALL_T + 0.01, -19.90, 6.50, 11.50, fz - 0.28, fz, "HANS_Concrete")
            mb_struct.add_box_uv(19.70, U_MAX - WALL_T - 0.01, 6.50, 11.50, fz - 0.28, fz, "HANS_Concrete")

    # Continuous Stairwell Shafts (NE Stairwell & NW Stairwell) running Basement -> F4 + Fire-Rated Drywall Enclosures!
    stair_boxes = [(15.85, 19.55, 6.60, 11.40), (-19.75, -16.05, 6.60, 11.40)]
    all_levels = [Z_BSMT, Z_F1, Z_F2, Z_F3, Z_F4]
    for su0, su1, sv0, sv1 in stair_boxes:
        for li in range(len(all_levels) - 1):
            add_stairwell_flight(mb_struct, su0, su1, sv0, sv1, all_levels[li], all_levels[li + 1])
        # Drywall fire-rated stairwell enclosure walls on every floor (with south doorway into lab/corridor!)
        for fz in all_levels:
            zc_st = fz + 3.15
            add_partition_u(mb_int, su0 - 0.08, sv0 - 0.08, sv1 + 0.08, fz, zc_st, door_vs=[], mat="HANS_Drywall_White")
            add_partition_u(mb_int, su1 + 0.08, sv0 - 0.08, sv1 + 0.08, fz, zc_st, door_vs=[], mat="HANS_Drywall_White")
            add_partition_v(mb_int, sv1 + 0.08, su0 - 0.08, su1 + 0.08, fz, zc_st, door_us=[], mat="HANS_Drywall_White")
            add_partition_v(mb_int, sv0 - 0.08, su0 - 0.08, su1 + 0.08, fz, zc_st, door_us=[(su0 + 0.45, su0 + 1.55)], mat="HANS_Drywall_White")

    # SW Elevator Shaft Core (aligned directly beneath SW Rooftop Penthouse u ∈ [-13.2, -6.7], v ∈ [-19.6, -8.9]!)
    ev_u0, ev_u1, ev_v0, ev_v1 = -12.60, -7.20, -14.80, -9.80
    for fz in all_levels:
        zc = fz + 3.15
        # Solid back/side elevator shaft walls (stop 10 mm clear of front accent wall & 8 mm below accent top -> ZERO overlap!)
        mb_int.add_box_uv(ev_u0 + 0.01, ev_u1 - 0.01, ev_v0, ev_v0 + 0.22, fz + 0.022, zc - 0.024, "HANS_CMU_Shelter")
        mb_int.add_box_uv(ev_u0 + 0.01, ev_u0 + 0.22, ev_v0 + 0.225, ev_v1 - 0.23, fz + 0.022, zc - 0.024, "HANS_CMU_Shelter")
        mb_int.add_box_uv(ev_u1 - 0.22, ev_u1 - 0.01, ev_v0 + 0.225, ev_v1 - 0.23, fz + 0.022, zc - 0.024, "HANS_CMU_Shelter")
        # Front elevator lobby wall facing North (+v) with twin brushed stainless bi-parting elevator doors!
        mb_int.add_box_uv(ev_u0, ev_u1, ev_v1 - 0.22, ev_v1, fz + 2.28, zc - 0.015, "HANS_Drywall_Accent")
        mb_int.add_box_uv(ev_u0, ev_u0 + 0.65, ev_v1 - 0.22, ev_v1, fz + 0.024, fz + 2.275, "HANS_Drywall_Accent")
        mb_int.add_box_uv(ev_u0 + 2.35, ev_u0 + 3.05, ev_v1 - 0.22, ev_v1, fz + 0.024, fz + 2.275, "HANS_Drywall_Accent")
        mb_int.add_box_uv(ev_u1 - 0.65, ev_u1, ev_v1 - 0.22, ev_v1, fz + 0.024, fz + 2.275, "HANS_Drywall_Accent")
        for ed_u in (ev_u0 + 1.50, ev_u1 - 1.50):
            mb_furn.add_box_uv(ed_u - 0.80, ed_u - 0.01, ev_v1 - 0.14, ev_v1 - 0.04, fz + 0.024, fz + 2.24, "HANS_Stainless_Steel")
            mb_furn.add_box_uv(ed_u + 0.01, ed_u + 0.80, ev_v1 - 0.14, ev_v1 - 0.04, fz + 0.024, fz + 2.24, "HANS_Stainless_Steel")
            mb_furn.add_box_uv(ed_u - 0.22, ed_u + 0.22, ev_v1 + 0.006, ev_v1 + 0.032, fz + 2.36, fz + 2.52, "HANS_Monument_Black")
            mb_furn.add_box_uv(ed_u - 0.12, ed_u + 0.12, ev_v1 + 0.036, ev_v1 + 0.046, fz + 2.40, fz + 2.48, "HANS_LED_Diffuser")

    # =========================================================================
    # LEVEL 0: BASEMENT (Z = -3.962 m) — NMR Core, Imaging/XRAD, Shelter Spine, Mechanical Plant
    # =========================================================================
    zb = Z_BSMT
    zbc = zb + 3.15
    # Basement VCT / epoxy floor & acoustic ceiling slab
    mb_int.add_box_uv(iu0, iu1, iv0, iv1, zb + 0.004, zb + 0.018, "HANS_VCT_Floor")
    mb_int.add_box_uv(iu0, iu1, iv0, 6.45, zbc, zbc + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(iu0, iu1, 11.55, iv1, zbc, zbc + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(-15.85, 15.65, 6.45, 11.55, zbc, zbc + 0.08, "HANS_Acoustic_Tile")
    # Basement perimeter CMU shelter walls (inset 28 mm from retaining walls)
    mb_int.add_box_uv(iu0, iu0 + 0.18, iv0, iv1, zb + 0.018, zbc - 0.01, "HANS_CMU_Shelter")
    mb_int.add_box_uv(iu1 - 0.18, iu1, iv0, iv1, zb + 0.018, zbc - 0.01, "HANS_CMU_Shelter")
    mb_int.add_box_uv(iu0 + 0.18, iu1 - 0.18, iv0, iv0 + 0.18, zb + 0.018, zbc - 0.01, "HANS_CMU_Shelter")
    mb_int.add_box_uv(iu0 + 0.18, iu1 - 0.18, iv1 - 0.18, iv1, zb + 0.018, zbc - 0.01, "HANS_CMU_Shelter")

    # Central East-West Severe-Weather Shelter Corridor (v = -2.2..+2.2)
    add_partition_v(mb_int, -2.2, iu0 + 0.20, iu1 - 0.20, zb, zbc, door_us=[(-14.5, -12.5), (-4.0, -2.0), (5.5, 7.5), (14.0, 16.0)], mat="HANS_CMU_Shelter")
    add_partition_v(mb_int,  2.2, iu0 + 0.20, iu1 - 0.20, zb, zbc, door_us=[(-14.5, -12.5), (-4.0, -2.0), (5.5, 7.5), (14.0, 16.0)], mat="HANS_CMU_Shelter")
    add_partition_u(mb_int, 2.0, iv0 + 0.20, -2.35, zb + 0.008, zbc - 0.010, door_vs=[], mat="HANS_Drywall_White")
    add_partition_u(mb_int, 2.0, 2.35, iv1 - 0.20, zb + 0.008, zbc - 0.010, door_vs=[], mat="HANS_Drywall_White")

    # --- SE Quadrant: SUPERCONDUCTING NMR CORE FACILITY (u: 2.2..21.5, v: -19.4..-2.4) ---
    # Tall brushed-stainless superconducting 800 MHz NMR cryostat magnet + aluminum sample-loading gantry + 5-Gauss hazard ring!
    nmr_u, nmr_v = 12.5, -10.8
    # Yellow 5-Gauss magnetic field exclusion floor ring around 800 MHz magnet
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 0.020, zb + 0.026, 2.35, "HANS_Safety_Yellow", segs=32)
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 0.027, zb + 0.032, 2.18, "HANS_VCT_Floor", segs=32)
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 0.033, zb + 0.28, 1.32, "HANS_Rubber_Black", segs=24)  # vibration pad
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 0.28, zb + 2.35, 0.92, "HANS_Stainless_Steel", segs=24)  # main cryostat
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 2.35, zb + 2.95, 0.36, "HANS_Stainless_Steel", segs=18)  # upper turret
    mb_furn.add_cyl_uv(nmr_u, nmr_v, zb + 2.95, zb + 3.12, 0.16, "HANS_Galv_Metal", segs=12)
    # Aluminum non-magnetic sample-loading access stairs WITH sloped side stringers & handrails beside 800 MHz magnet!
    mb_furn.add_box_uv(nmr_u - 2.05, nmr_u - 1.05, nmr_v - 0.55, nmr_v + 0.55, zb + 1.38, zb + 1.46, "HANS_Galv_Metal")
    for lu in (nmr_u - 2.00, nmr_u - 1.10):
        for lv in (nmr_v - 0.50, nmr_v + 0.50):
            mb_furn.add_cyl_uv(lu, lv, zb + 0.033, zb + 2.38, 0.022, "HANS_Stainless_Steel", segs=8)
    mb_furn.add_bar_uv((nmr_u - 2.00, nmr_v - 0.50, zb + 2.38), (nmr_u - 1.10, nmr_v - 0.50, zb + 2.38), 0.020, "HANS_Stainless_Steel")
    mb_furn.add_bar_uv((nmr_u - 2.00, nmr_v + 0.50, zb + 2.38), (nmr_u - 1.10, nmr_v + 0.50, zb + 2.38), 0.020, "HANS_Stainless_Steel")
    # Twin sloped aluminum side stringers + twin sloped stair handrails connecting floor to elevated gantry!
    for su_s in (nmr_u - 2.00, nmr_u - 1.10):
        mb_furn.add_bar_uv((su_s, nmr_v + 1.98, zb + 0.04), (su_s, nmr_v + 0.50, zb + 1.42), 0.035, "HANS_Galv_Metal")
        mb_furn.add_bar_uv((su_s, nmr_v + 1.98, zb + 1.00), (su_s, nmr_v + 0.50, zb + 2.38), 0.020, "HANS_Stainless_Steel")
        mb_furn.add_cyl_uv(su_s, nmr_v + 1.98, zb + 0.033, zb + 1.00, 0.020, "HANS_Stainless_Steel", segs=8)
    for si in range(6):
        mb_furn.add_box_uv(nmr_u - 2.00, nmr_u - 1.10, nmr_v + 0.56 + si * 0.24, nmr_v + 0.78 + si * 0.24,
                           zb + 0.08 + (5 - si) * 0.22, zb + 0.13 + (5 - si) * 0.22, "HANS_Galv_Metal")
    # Second 500 MHz NMR magnet alongside with 5-Gauss hazard ring
    nmr2_u, nmr2_v = 17.6, -10.8
    mb_furn.add_cyl_uv(nmr2_u, nmr2_v, zb + 0.020, zb + 0.026, 1.85, "HANS_Safety_Yellow", segs=28)
    mb_furn.add_cyl_uv(nmr2_u, nmr2_v, zb + 0.027, zb + 0.032, 1.70, "HANS_VCT_Floor", segs=28)
    mb_furn.add_cyl_uv(nmr2_u, nmr2_v, zb + 0.033, zb + 0.24, 1.05, "HANS_Rubber_Black", segs=20)
    mb_furn.add_cyl_uv(nmr2_u, nmr2_v, zb + 0.24, zb + 2.05, 0.72, "HANS_Stainless_Steel", segs=20)
    mb_furn.add_cyl_uv(nmr2_u, nmr2_v, zb + 2.05, zb + 2.65, 0.28, "HANS_Stainless_Steel", segs=16)
    # Cryogenic liquid-nitrogen dewars + transfer lines + wall-mounted NMR data display
    for du, dv in [(9.8, -14.8), (10.7, -14.8), (15.4, -14.8), (16.3, -14.8)]:
        mb_furn.add_cyl_uv(du, dv, zb + 0.024, zb + 1.38, 0.32, "HANS_Stainless_Steel", segs=14)
        mb_furn.add_cyl_uv(du, dv, zb + 1.38, zb + 1.62, 0.08, "HANS_Galv_Metal", segs=10)
    mb_furn.add_box_uv(11.0, 16.5, -19.28, -19.20, zb + 1.15, zb + 2.55, "HANS_Monument_Black")
    mb_furn.add_quad_v(-19.194, 11.12, 16.38, zb + 1.22, zb + 2.48, "HANS_Projection_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # NMR Operator Console Desk & Spectrometer Electronics Racks
    add_office_desk_set(mb_furn, 7.2, -7.2, zb, chair_dir="-v")
    add_office_desk_set(mb_furn, 7.2, -13.2, zb, chair_dir="+v")
    for ru in (4.0, 5.1):
        mb_furn.add_box_uv(ru - 0.38, ru + 0.38, -12.0, -10.8, zb + 0.024, zb + 2.15, "HANS_Monument_Black")
        mb_furn.add_box_uv(ru - 0.30, ru + 0.30, -10.79, -10.76, zb + 1.15, zb + 1.85, "HANS_Monitor_Screen")

    # --- NE Quadrant: BIOSCIENCE IMAGING & XRAD SUITE (u: 2.2..15.5, v: 2.4..19.4) ---
    # Optical anti-vibration microscopy tables + confocal microscopes
    for tu in (5.8, 11.4):
        for tv in (6.8, 14.2):
            mb_furn.add_box_uv(tu - 1.35, tu + 1.35, tv - 0.72, tv + 0.72, zb + 0.80, zb + 0.96, "HANS_Stainless_Steel")
            for lu in (tu - 1.15, tu + 1.15):
                for lv in (tv - 0.55, tv + 0.55):
                    mb_furn.add_cyl_uv(lu, lv, zb + 0.018, zb + 0.80, 0.08, "HANS_Rubber_Black", segs=10)
            # Inverted confocal microscope assembly
            mb_furn.add_box_uv(tu - 0.35, tu + 0.35, tv - 0.28, tv + 0.28, zb + 0.96, zb + 1.48, "HANS_White_Duct")
            mb_furn.add_cyl_uv(tu, tv, zb + 1.48, zb + 1.72, 0.06, "HANS_Rubber_Black", segs=10)
            mb_furn.add_box_uv(tu + 0.55, tu + 1.15, tv - 0.25, tv - 0.18, zb + 1.05, zb + 1.45, "HANS_Monitor_Screen")
    # Basement Mechanical Plant & Chiller Room (West half)
    for mu in (-15.5, -10.5, -5.5):
        mb_furn.add_cyl_horiz_u(mu - 1.6, mu + 1.6, 13.5, zb + 1.15, 0.65, "HANS_Drywall_Accent", segs=16)
        mb_furn.add_box_uv(mu - 1.3, mu + 1.3, 12.8, 14.2, zb + 0.018, zb + 0.52, "HANS_Concrete_Dark")
    for su in (-18.0, -14.0, -10.0):
        mb_furn.add_box_uv(su - 0.85, su + 0.85, -17.5, -16.3, zb + 0.018, zb + 2.25, "HANS_Casework_Grey")

    # Basement Troffer Fixtures + Consolidated Native Cycles Area Lights (fast & bright!)
    for lu in (-16.0, -8.0, 0.0, 7.5, 14.5):
        add_troffer_light(mb_int, lights_spec, lu, 0.0, zbc, energy=360.0, emit_light=(lu in (-8.0, 7.5)))
    for lu in (6.0, 12.5, 17.5):
        for lv in (-14.5, -7.5):
            add_troffer_light(mb_int, lights_spec, lu, lv, zbc, energy=620.0, emit_light=(lu == 12.5))
    for lu in (6.0, 11.5):
        for lv in (6.8, 14.2):
            add_troffer_light(mb_int, lights_spec, lu, lv, zbc, energy=520.0, emit_light=(lu == 11.5 and lv == 14.2))
    for lu in (-15.0, -8.0):
        add_troffer_light(mb_int, lights_spec, lu, 13.5, zbc, energy=450.0, emit_light=(lu == -15.0))

    # =========================================================================
    # LEVEL 1: GROUND FLOOR (Z = 0.000 m) — East Main Lobby, Seminar Rm 105,
    #          Cancer Research Admin (100A-141), Autoclave/Cold-Room Core, Loading Dock
    # =========================================================================
    z1 = Z_F1
    z1c = z1 + 3.15
    z1_lob_c = z1 + 3.45  # Higher 3.45 m architectural ceiling in East Main Lobby!

    # Finished Floors (strictly non-overlapping zones + distinct Z offsets >= 4 mm -> ZERO coplanar overlap!)
    mb_int.add_box_uv(7.52, U_MAX - 0.55, -7.12, 6.92, z1 + 0.008, z1 + 0.022, "HANS_Terrazzo")
    mb_int.add_box_uv(3.04, f1_iu1, 7.04, f1_iv1, z1 + 0.016, z1 + 0.030, "HANS_Carpet_Slate")
    mb_int.add_box_uv(3.04, f1_iu1, f1_iv0, -7.24, z1 + 0.016, z1 + 0.030, "HANS_Carpet_Slate")
    mb_int.add_box_uv(f1_iu0, 2.98, f1_iv0, f1_iv1, z1 + 0.004, z1 + 0.018, "HANS_VCT_Floor")
    mb_int.add_box_uv(2.98, 7.46, -7.20, 7.00, z1 + 0.004, z1 + 0.018, "HANS_VCT_Floor")
    # Loading Dock Interior Concrete Floor (u ∈ [-31.0, -22.46], v ∈ [-18.5, -12.2])
    mb_int.add_box_uv(-31.0, -22.46, -18.55, -12.20, z1 + 0.002, z1 + 0.020, "HANS_Concrete")

    # Ceilings (watertight lobby ceiling spanning full v = -7.20..+7.00, leaving NE & NW stairwell shafts open)
    mb_int.add_box_uv(7.45, U_MAX - 0.52, -7.20, 7.00, z1_lob_c, z1_lob_c + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(f1_iu0, 7.45, f1_iv0, 6.45, z1c, z1c + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(f1_iu0, f1_iu1, 11.55, f1_iv1, z1c, z1c + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(-15.85, 7.45, 6.45, 11.55, z1c, z1c + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(7.45, 15.65, 7.02, 11.55, z1c, z1c + 0.08, "HANS_Acoustic_Tile")
    mb_int.add_box_uv(7.45, f1_iu1, f1_iv0, -7.22, z1c, z1c + 0.08, "HANS_Acoustic_Tile")

    # F1 Room Partitions (Lobby boundary walls extend cleanly to z1_lob_c = 3.45 -> 100% watertight lobby ceiling!)
    add_partition_v(mb_int,  7.00, 3.0, f1_iu1, z1, z1_lob_c, door_us=[(8.5, 10.6)], mat="HANS_Drywall_White")  # North Lobby -> Seminar Rm 105
    add_partition_v(mb_int, -7.20, 3.0, f1_iu1, z1, z1_lob_c, door_us=[(8.5, 10.4)], mat="HANS_Drywall_White")  # South Lobby -> Admin Suite
    add_partition_u(mb_int,  7.50, -7.15, 6.95, z1, z1_lob_c, door_vs=[(-1.8, 1.8)], mat="HANS_Drywall_White")  # West Lobby feature wall (center passage!)
    add_partition_v(mb_int,  2.20, f1_iu0, 7.42, z1, z1c, door_us=[(-14.5, -12.5), (-4.0, -2.0), (2.2, 4.0)], mat="HANS_Drywall_White")
    add_partition_v(mb_int, -2.20, f1_iu0, 7.42, z1, z1c, door_us=[(-14.5, -12.5), (-4.0, -2.0), (2.2, 4.0)], mat="HANS_Drywall_White")
    add_partition_u(mb_int,  3.00, 7.08, f1_iv1, z1, z1c, door_vs=[], mat="HANS_Drywall_White")
    add_partition_u(mb_int,  3.00, f1_iv0, -7.28, z1, z1c, door_vs=[], mat="HANS_Drywall_White")
    # F1 Restroom core near SW elevator lobby
    add_restroom_core(mb_int, -6.8, -1.2, -14.8, -9.8, z1, z1c)

    # --- HERO ROOM 1: EAST MAIN LOBBY & CANCER RESEARCH ATRIUM (u: 7.6..21.6, v: -7.0..+6.9) ---
    # Warm vertical oak-slat accent panels flanking the West Lobby wall + Purdue Cancer Research Directory Plaque!
    for sv in [v * 0.22 for v in range(-30, -10)] + [v * 0.22 for v in range(11, 30)]:
        mb_furn.add_box_uv(7.58, 7.66, sv - 0.05, sv + 0.05, z1 + 0.14, z1_lob_c - 0.04, "HANS_Wood_Slat")
    # Large framed illuminated Purdue Institute for Cancer Research Directory Wall (north & south of corridor opening!)
    mb_furn.add_box_uv(7.64, 7.72, 2.35, 6.45, z1 + 1.05, z1 + 2.85, "HANS_Monument_Black")
    mb_furn.add_quad_u(7.728, 2.45, 6.35, z1 + 1.12, z1 + 2.78, "HANS_LobbyDonorWall_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    mb_furn.add_box_uv(7.64, 7.72, -6.45, -2.35, z1 + 1.05, z1 + 2.85, "HANS_Monument_Black")
    mb_furn.add_quad_u(7.728, -6.35, -2.45, z1 + 1.12, z1 + 2.78, "HANS_SafetyPoster_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))

    # Reception / Security Desk (center-west of lobby facing East glass entrance!)
    mb_furn.add_box_uv(11.6, 12.6, -2.1, 2.1, z1 + 0.024, z1 + 1.05, "HANS_Wood_Walnut")
    mb_furn.add_box_uv(11.55, 12.72, -2.15, 2.15, z1 + 1.055, z1 + 1.11, "HANS_Limestone")
    mb_furn.add_box_uv(11.65, 12.15, -1.9, 1.9, z1 + 0.72, z1 + 0.77, "HANS_Casework_Oak")
    mb_furn.add_box_uv(12.05, 12.12, -0.35, 0.35, z1 + 0.85, z1 + 1.24, "HANS_Rubber_Black")
    mb_furn.add_box_uv(12.04, 12.048, -0.32, 0.32, z1 + 0.88, z1 + 1.21, "HANS_Monitor_Screen")
    # Lobby Lounge Seating Clusters (refined armchairs with slender steel legs, armrests, seat cushions & angled backs!)
    for lv_c in (-4.4, 4.4):
        mb_furn.add_box_uv(13.2, 18.4, lv_c - 1.9, lv_c + 1.9, z1 + 0.024, z1 + 0.036, "HANS_Carpet_Slate")
        # Low walnut coffee table with decorative research magazine stack
        mb_furn.add_box_uv(15.0, 16.6, lv_c - 0.55, lv_c + 0.55, z1 + 0.38, z1 + 0.44, "HANS_Wood_Walnut")
        mb_furn.add_box_uv(15.4, 15.9, lv_c - 0.20, lv_c + 0.15, z1 + 0.444, z1 + 0.48, "HANS_Book_Ochre")
        for lu in (15.12, 16.48):
            for lv in (lv_c - 0.45, lv_c + 0.45):
                mb_furn.add_cyl_uv(lu, lv, z1 + 0.038, z1 + 0.38, 0.024, "HANS_Stainless_Steel", segs=8)
        # 4 modern upholstered lounge armchairs with legs, seat cushion, padded armrests & backrest!
        fmat = "HANS_Fabric_Gold" if lv_c > 0 else "HANS_Fabric_Teal"
        for au, av in [(13.9, lv_c - 0.92), (13.9, lv_c + 0.92), (17.6, lv_c - 0.92), (17.6, lv_c + 0.92)]:
            for lx in (au - 0.32, au + 0.32):
                for ly in (av - 0.32, av + 0.32):
                    mb_furn.add_cyl_uv(lx, ly, z1 + 0.038, z1 + 0.24, 0.020, "HANS_Stainless_Steel", segs=8)
            mb_furn.add_box_uv(au - 0.38, au + 0.38, av - 0.38, av + 0.38, z1 + 0.24, z1 + 0.44, fmat)
            mb_furn.add_box_uv(au - 0.38, au + 0.38, av - 0.42, av - 0.32, z1 + 0.34, z1 + 0.62, fmat)
            mb_furn.add_box_uv(au - 0.38, au + 0.38, av + 0.32, av + 0.42, z1 + 0.34, z1 + 0.62, fmat)
            back_u = au - 0.31 if au < 15.8 else au + 0.31
            mb_furn.add_box_uv(back_u - 0.08, back_u + 0.08, av - 0.36, av + 0.36, z1 + 0.44, z1 + 0.86, fmat)
    # Potted indoor faceted organic ficus trees flanking entrance (NO smooth spheres!)
    rng_in = random.Random(77)
    for fi_i, (pu, pv) in enumerate([(19.6, -2.4), (19.6, 2.4), (9.2, -6.2), (9.2, 6.2)]):
        mb_furn.add_cyl_uv(pu, pv, z1 + 0.024, z1 + 0.55, 0.28, "HANS_Concrete_Dark", segs=12, r_top=0.33)
        mb_furn.add_cyl_uv(pu, pv, z1 + 0.50, z1 + 1.25, 0.040, "HANS_Wood_Bark", segs=8)
        for k in range(16):
            ang = rng_in.uniform(0, 2 * math.pi)
            rad = rng_in.uniform(0.05, 0.38)
            fz_p = z1 + rng_in.uniform(1.18, 1.82)
            mb_furn.add_foliage_cluster_uv(pu + rad * math.cos(ang), pv + rad * math.sin(ang), fz_p,
                                           0.18, 0.18, 0.14, "HANS_Foliage_Green", seed=1200 + fi_i * 40 + k)

    # Lobby warm recessed ceiling downlights (16 physical fixtures + 4 consolidated broad native ceiling panels!)
    for lu in (9.5, 13.0, 16.5, 19.8):
        for lv in (-4.8, -1.6, 1.6, 4.8):
            add_troffer_light(mb_int, lights_spec, lu, lv, z1_lob_c, energy=660.0, color=(1.0, 0.94, 0.84),
                              is_downlight=True, emit_light=(lu in (13.0, 16.5) and lv in (-1.6, 1.6)))

    # --- HERO ROOM 2: HANSEN SEMINAR / CONFERENCE ROOM 105 (u: 3.2..15.5, v: 7.2..18.0) ---
    # Long walnut boardroom/seminar table + 12 ergonomic armchairs w/ armrests + laptops + acoustic wood slats!
    mb_furn.add_box_uv(5.6, 13.2, 11.4, 13.8, z1 + 0.72, z1 + 0.78, "HANS_Wood_Walnut")
    for tu in (6.8, 9.4, 12.0):
        mb_furn.add_box_uv(tu - 0.22, tu + 0.22, 11.9, 13.3, z1 + 0.034, z1 + 0.72, "HANS_Bronze_Frame")
    # Table laptops & research notepads
    for lu_lap in (6.4, 8.6, 10.8, 12.6):
        mb_furn.add_box_uv(lu_lap - 0.18, lu_lap + 0.18, 11.75, 12.02, z1 + 0.784, z1 + 0.802, "HANS_Stainless_Steel")
        mb_furn.add_box_uv(lu_lap - 0.18, lu_lap + 0.18, 12.00, 12.03, z1 + 0.802, z1 + 1.02, "HANS_Monument_Black")
    for cu in [6.2 + i * 1.12 for i in range(6)]:
        for cv, sgn in [(10.85, -1), (14.35, 1)]:
            mb_furn.add_cyl_uv(cu, cv, z1 + 0.034, z1 + 0.08, 0.25, "HANS_Rubber_Black", segs=8)
            mb_furn.add_cyl_uv(cu, cv, z1 + 0.08, z1 + 0.44, 0.028, "HANS_Stainless_Steel", segs=8)
            mb_furn.add_box_uv(cu - 0.24, cu + 0.24, cv - 0.22, cv + 0.22, z1 + 0.44, z1 + 0.50, "HANS_Fabric_Charcoal")
            mb_furn.add_box_uv(cu - 0.24, cu - 0.19, cv - 0.16, cv + 0.16, z1 + 0.50, z1 + 0.68, "HANS_Rubber_Black")
            mb_furn.add_box_uv(cu + 0.19, cu + 0.24, cv - 0.16, cv + 0.16, z1 + 0.50, z1 + 0.68, "HANS_Rubber_Black")
            mb_furn.add_box_uv(cu - 0.22, cu + 0.22, cv + sgn * 0.18 - 0.04, cv + sgn * 0.18 + 0.04, z1 + 0.50, z1 + 0.96, "HANS_Fabric_Charcoal")
    # Warm acoustic wood-slat accent panel on South Seminar Wall (u = 3.6..8.2, strictly clear of u = 8.5..10.6 doorway!)
    for su in [3.6 + i * 0.26 for i in range(18)]:
        mb_furn.add_box_uv(su - 0.045, su + 0.045, 7.10, 7.16, z1 + 0.20, z1c - 0.12, "HANS_Wood_Slat")
    # Large wall-mounted seminar projection screen on West wall (u = 3.12)
    mb_furn.add_box_uv(3.10, 3.18, 9.8, 15.4, z1 + 0.95, z1 + 2.85, "HANS_Monument_Black")
    mb_furn.add_quad_u(3.188, 9.95, 15.25, z1 + 1.05, z1 + 2.75, "HANS_Projection_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Credenza with stainless coffee urns along South wall
    mb_furn.add_box_uv(11.2, 14.8, 7.30, 7.95, z1 + 0.034, z1 + 0.85, "HANS_Wood_Walnut")
    mb_furn.add_box_uv(11.15, 14.85, 7.25, 8.00, z1 + 0.855, z1 + 0.90, "HANS_Limestone")
    mb_furn.add_cyl_uv(12.2, 7.60, z1 + 0.904, z1 + 1.28, 0.12, "HANS_Stainless_Steel", segs=12)
    mb_furn.add_cyl_uv(12.6, 7.60, z1 + 0.904, z1 + 1.24, 0.11, "HANS_Stainless_Steel", segs=12)
    # Acoustic oak ceiling troffers in Seminar Room (9 physical + 2 broad native ceiling panels)
    for lu in (5.6, 9.4, 13.2):
        for lv in (9.6, 12.6, 15.6):
            add_troffer_light(mb_int, lights_spec, lu, lv, z1c, energy=720.0, color=(1.0, 0.96, 0.90),
                              emit_light=(lu in (5.6, 13.2) and lv == 12.6))

    # --- SE Quadrant: Cancer Research Administration Offices (Rm 100A-141, u: 3.2..20.2, v: -18.0..-7.3) ---
    add_partition_u(mb_int, 11.5, f1_iv0, -7.25, z1, z1c, door_vs=[(-10.2, -8.8)])
    for du, dv in [(6.5, -10.5), (6.5, -15.2), (15.5, -10.5), (15.5, -15.2)]:
        add_office_desk_set(mb_furn, du, dv, z1, chair_dir="+v")
        add_troffer_light(mb_int, lights_spec, du, dv, z1c, energy=480.0, color=(1.0, 0.96, 0.90),
                          emit_light=(dv == -10.5))

    # --- West Core: Autoclave & Cold-Room Core (Rm 116-132) + Receiving Dock Bay ---
    for au in (-11.0, -7.5, -4.0):
        mb_furn.add_box_uv(au - 0.72, au + 0.72, 3.2, 4.8, z1 + 0.024, z1 + 2.10, "HANS_Stainless_Steel")
        mb_furn.add_box_uv(au - 0.55, au + 0.55, 4.80, 4.88, z1 + 0.75, z1 + 1.85, "HANS_Casework_Grey")
    # Walk-in 4C insulated cold room
    mb_furn.add_box_uv(-11.5, -4.5, 11.8, 17.5, z1 + 0.024, z1 + 2.85, "HANS_Galv_Metal")
    # SW Loading Dock Interior Pallet Racks
    for ru in (-28.8, -25.8):
        mb_furn.add_box_uv(ru - 0.95, ru + 0.95, -18.2, -17.3, z1 + 0.024, z1 + 2.45, "HANS_Galv_Metal")
        mb_furn.add_box_uv(ru - 0.80, ru + 0.80, -18.1, -17.4, z1 + 0.25, z1 + 0.95, "HANS_Casework_Oak")
        mb_furn.add_box_uv(ru - 0.80, ru + 0.80, -18.1, -17.4, z1 + 1.25, z1 + 1.95, "HANS_Safety_Yellow")
    for lu in (-15.0, -7.5, 0.0):
        add_troffer_light(mb_int, lights_spec, lu, 0.0, z1c, energy=420.0, emit_light=(lu == -7.5))
        add_troffer_light(mb_int, lights_spec, lu, 7.5, z1c, energy=460.0, emit_light=(lu == -7.5))
    add_troffer_light(mb_int, lights_spec, -26.8, -15.2, z1c, energy=380.0, emit_light=True)

    # =========================================================================
    # LEVELS 2, 3, 4 (Z = 4.572, 9.144, 13.716 m) — Modular Wet Research Labs,
    #          Fume Hoods, PI Offices, 3F Break Lounge, 4F Core Microscopy & Library
    # =========================================================================
    for lvl_idx, fz in enumerate([Z_F2, Z_F3, Z_F4], start=2):
        zc = fz + 3.15
        # Floor VCT throughout lab wings & corridors; Slate carpet in PI office/lounge strips
        mb_int.add_box_uv(iu0, iu1, iv0, 6.45, fz + 0.004, fz + 0.018, "HANS_VCT_Floor")
        mb_int.add_box_uv(iu0, iu1, 11.55, iv1, fz + 0.004, fz + 0.018, "HANS_VCT_Floor")
        mb_int.add_box_uv(-15.85, 15.65, 6.45, 11.55, fz + 0.004, fz + 0.018, "HANS_VCT_Floor")

        # Acoustic drop ceiling slab (leaving NE & NW stairwell shafts open)
        mb_int.add_box_uv(iu0, iu1, iv0, 6.45, zc, zc + 0.08, "HANS_Acoustic_Tile")
        mb_int.add_box_uv(iu0, iu1, 11.55, iv1, zc, zc + 0.08, "HANS_Acoustic_Tile")
        mb_int.add_box_uv(-15.85, 15.65, 6.45, 11.55, zc, zc + 0.08, "HANS_Acoustic_Tile")

        # Full-height TRUE-CUTOUT interior perimeter drywall linings (ZERO raw exterior brick visible inside ANY room!)
        # Pad drywall cutouts horizontally by 20 mm AND vertically by 18 mm -> ZERO coplanar sill/head/jamb overlap!
        pad = 0.020
        zpad = 0.018
        def _pad_z(ops):
            return [(a, b, z0 - zpad, z1 + zpad) for (a, b, z0, z1) in ops]
        dw_e_ops = _pad_z(
            make_stepped_ribbon_openings(-19.10 - pad, -12.82 + pad, [fz], "low")
            + make_stepped_ribbon_openings(-6.93 - pad, -0.75 + pad, [fz], "high")
            + make_stepped_ribbon_openings(0.75 - pad, 6.73 + pad, [fz], "low")
            + make_stepped_ribbon_openings(12.62 - pad, 19.15 + pad, [fz], "high")
        )
        dw_w_ops = _pad_z(
            make_stepped_ribbon_openings(-19.10 - pad, -12.10 + pad, [fz], "low")
            + make_stepped_ribbon_openings(-5.90 - pad, -0.50 + pad, [fz], "high")
            + make_stepped_ribbon_openings(0.90 - pad, 7.05 + pad, [fz], "low")
            + make_stepped_ribbon_openings(13.20 - pad, 19.15 + pad, [fz], "high")
        )
        dw_n_ops = _pad_z(
            make_stepped_ribbon_openings(-21.30 - pad, -14.10 + pad, [fz], "low")
            + make_stepped_ribbon_openings(-12.70 - pad, -5.65 + pad, [fz], "high")
            + make_stepped_ribbon_openings(0.65 - pad, 7.10 + pad, [fz], "low")
            + make_stepped_ribbon_openings(8.50 - pad, 14.30 + pad, [fz], "high")
            + make_stepped_ribbon_openings(15.60 - pad, 21.20 + pad, [fz], "high")
        )
        dw_s_ops = _pad_z(
            make_stepped_ribbon_openings(-21.25 - pad, -14.80 + pad, [fz], "low")
            + make_stepped_ribbon_openings(-13.40 - pad, -7.50 + pad, [fz], "low")
            + make_stepped_ribbon_openings(-6.10 - pad, -1.05 + pad, [fz], "high")
            + make_stepped_ribbon_openings(5.10 - pad, 12.60 + pad, [fz], "low")
            + make_stepped_ribbon_openings(14.00 - pad, 21.15 + pad, [fz], "high")
        )
        add_wall_u_with_openings(mb_int, mb_glass, iu0, iu0 + 0.06, iv0, iv1, fz + 0.022, zc - 0.015, dw_w_ops, mat_wall="HANS_Drywall_White", emit_glazing=False)
        add_wall_u_with_openings(mb_int, mb_glass, iu1, iu1 - 0.06, iv0, iv1, fz + 0.022, zc - 0.015, dw_e_ops, mat_wall="HANS_Drywall_White", emit_glazing=False)
        add_wall_v_with_openings(mb_int, mb_glass, iv0, iv0 + 0.06, iu0 + 0.065, iu1 - 0.065, fz + 0.022, zc - 0.015, dw_s_ops, mat_wall="HANS_Drywall_White", emit_glazing=False)
        add_wall_v_with_openings(mb_int, mb_glass, iv1, iv1 - 0.06, iu0 + 0.065, iu1 - 0.065, fz + 0.022, zc - 0.015, dw_n_ops, mat_wall="HANS_Drywall_White", emit_glazing=False)
        add_cove_baseboard_room(mb_int, iu0 + 0.06, iu1 - 0.06, iv0 + 0.06, iv1 - 0.06, fz)

        # Central East-West Research Corridor (v ∈ [-2.0, +2.0])
        add_partition_v(mb_int,  2.0, iu0 + 0.10, iu1 - 0.10, fz, zc, door_us=[(-14.0, -12.2), (-2.0, -0.2), (9.5, 11.3), (17.0, 18.8)])
        add_partition_v(mb_int, -2.0, iu0 + 0.10, iu1 - 0.10, fz, zc, door_us=[(-14.0, -12.2), (-2.0, -0.2), (9.5, 11.3), (17.0, 18.8)])
        # Cross dividers separating West, Center, and East Lab/Office Suites
        add_partition_u(mb_int,  1.5, 2.08, iv1 - 0.10, fz, zc, door_vs=[(4.0, 5.6)])
        add_partition_u(mb_int,  1.5, iv0 + 0.10, -2.08, fz, zc, door_vs=[(-5.6, -4.0)])
        add_partition_u(mb_int, -13.0, 2.08, iv1 - 0.10, fz, zc, door_vs=[(4.0, 5.6)])
        add_partition_u(mb_int, -13.0, iv0 + 0.10, -2.08, fz, zc, door_vs=[(-5.6, -4.0)])

        # Restroom Core on F2, F3, F4
        add_restroom_core(mb_int, -6.8, -1.2, -14.8, -9.8, fz, zc)

        # Framed Scientific Posters along the main research corridor!
        for pu in (-16.8, -7.2, 4.8, 14.0):
            mb_furn.add_box_uv(pu - 0.95, pu + 0.95, 1.90, 1.93, fz + 1.15, fz + 2.25, "HANS_Monument_Black")
            mb_furn.add_quad_v(1.894, pu - 0.88, pu + 0.88, fz + 1.21, fz + 2.19, "HANS_SafetyPoster_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))

        # --- HERO WET LABORATORY SUITES (SE & NE & NW Quadrants!) ---
        # SE Hero Wet Lab Bay (u: 2.0..21.2, v: -19.2..-2.4)
        for bv in (-15.8, -11.4, -7.0):
            add_lab_island_bench(mb_furn, 3.8, 12.2, bv, fz, with_reagents=True)
            add_lab_island_bench(mb_furn, 13.8, 19.6, bv, fz, with_reagents=True)
        # Row of 4 Chemical Fume Hoods along the North Lab Chase Wall (v = -2.55, facing South -v!)
        for fhu in (4.5, 7.2, 13.8, 16.5):
            add_fume_hood(mb_furn, mb_glass, fhu, -2.60, fz, facing="-v")
        # -80C Ultra-Low Freezers, Yellow Flammable Cabinet & Green Safety Shower/Eyewash!
        add_ultra_low_freezer(mb_furn, 2.55, -5.0, fz)
        add_ultra_low_freezer(mb_furn, 2.55, -6.2, fz)
        mb_furn.add_box_uv(2.15, 2.85, -9.2, -8.1, fz + 0.018, fz + 1.65, "HANS_Safety_Yellow")
        mb_furn.add_cyl_uv(20.6, -3.2, fz + 0.018, fz + 2.55, 0.032, "HANS_Safety_Green", segs=8)
        mb_furn.add_cyl_uv(20.6, -3.2, fz + 2.38, fz + 2.48, 0.14, "HANS_Safety_Green", segs=12, r_top=0.05)

        # NE Suite: On F2 -> Cancer Biology Wet Lab; On F3 -> Research Break Lounge & Offices; On F4 -> Core Confocal Microscopy & Research Library!
        if lvl_idx == 2:
            for bv in (14.4, 17.4):
                add_lab_island_bench(mb_furn, 3.4, 14.5, bv, fz, with_reagents=True)
            for fhu in (4.5, 7.4, 12.6):
                add_fume_hood(mb_furn, mb_glass, fhu, 2.60, fz, facing="+v")
            # PI Faculty Offices along East perimeter
            add_office_desk_set(mb_furn, 18.8, 14.6, fz, chair_dir="-v")
            add_office_desk_set(mb_furn, 18.8, 17.6, fz, chair_dir="-v")
        elif lvl_idx == 3:
            # 3F Research Break Room & Collaboration Lounge (u: 2.0..15.2, v: 2.4..19.2)
            mb_int.add_box_uv(2.04, 15.16, 2.44, 19.16, fz + 0.021, fz + 0.030, "HANS_Carpet_Slate")
            # Kitchenette along South partition wall (v = 2.45) with recessed stainless sink, microwave & espresso station!
            mb_furn.add_box_uv(3.0, 8.6, 2.25, 2.95, fz + 0.034, fz + 0.90, "HANS_Casework_Oak")
            mb_furn.add_box_uv(2.95, 8.65, 2.22, 3.00, fz + 0.905, fz + 0.95, "HANS_Limestone")
            mb_furn.add_box_uv(4.2, 4.95, 2.38, 2.84, fz + 0.954, fz + 0.97, "HANS_Stainless_Steel")  # sink rim
            mb_furn.add_cyl_uv(4.58, 2.32, fz + 0.954, fz + 1.24, 0.016, "HANS_Stainless_Steel", segs=8)
            mb_furn.add_box_uv(6.1, 6.75, 2.32, 2.74, fz + 0.954, fz + 1.28, "HANS_Monument_Black")  # microwave
            mb_furn.add_box_uv(7.2, 7.65, 2.34, 2.74, fz + 0.954, fz + 1.34, "HANS_Stainless_Steel")  # espresso machine
            mb_furn.add_box_uv(3.0, 8.6, 2.22, 2.62, fz + 1.50, fz + 2.25, "HANS_Casework_Oak")
            mb_furn.add_box_uv(8.8, 9.7, 2.25, 3.05, fz + 0.034, fz + 1.98, "HANS_Stainless_Steel")  # fridge
            mb_furn.add_box_uv(8.85, 8.91, 3.06, 3.12, fz + 0.95, fz + 1.65, "HANS_Bronze_Frame")
            # Framed scientific artwork on West Lounge Wall (u = 1.66)
            mb_furn.add_box_uv(1.62, 1.67, 8.2, 11.4, fz + 1.15, fz + 2.35, "HANS_Monument_Black")
            mb_furn.add_quad_u(1.678, 8.30, 11.30, fz + 1.22, fz + 2.28, "HANS_SafetyPoster_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
            # Café tables + real 4-legged café chairs with contoured seats & backrests (NO plain cubes!)
            for tu in (5.0, 9.2, 13.0):
                for tv in (7.5, 13.5):
                    mb_furn.add_cyl_uv(tu, tv, fz + 0.034, fz + 0.74, 0.045, "HANS_Bronze_Frame", segs=10)
                    mb_furn.add_cyl_uv(tu, tv, fz + 0.034, fz + 0.06, 0.28, "HANS_Bronze_Frame", segs=12)
                    mb_furn.add_cyl_uv(tu, tv, fz + 0.74, fz + 0.79, 0.62, "HANS_Wood_Walnut", segs=18)
                    for a_deg in (0, 90, 180, 270):
                        ar = math.radians(a_deg)
                        dx, dy = math.cos(ar), math.sin(ar)
                        cu, cv = tu + 0.86 * dx, tv + 0.86 * dy
                        # 4 slender bronze legs
                        for lx in (-0.17, 0.17):
                            for ly in (-0.17, 0.17):
                                mb_furn.add_cyl_uv(cu + lx, cv + ly, fz + 0.034, fz + 0.44, 0.015, "HANS_Bronze_Frame", segs=6)
                        # Seat pad
                        mb_furn.add_box_uv(cu - 0.21, cu + 0.21, cv - 0.21, cv + 0.21, fz + 0.44, fz + 0.49, "HANS_Fabric_Teal")
                        # Backrest on outward edge facing the table!
                        bu, bv = cu + 0.18 * dx, cv + 0.18 * dy
                        if abs(dx) > 0.5:
                            mb_furn.add_box_uv(bu - 0.03, bu + 0.03, bv - 0.20, bv + 0.20, fz + 0.49, fz + 0.86, "HANS_Fabric_Teal")
                        else:
                            mb_furn.add_box_uv(bu - 0.20, bu + 0.20, bv - 0.03, bv + 0.03, fz + 0.49, fz + 0.86, "HANS_Fabric_Teal")
            # Plush sofa cluster + low coffee table along North window wall
            mb_furn.add_box_uv(5.0, 11.0, 17.6, 18.6, fz + 0.034, fz + 0.44, "HANS_Fabric_Gold")
            mb_furn.add_box_uv(5.0, 11.0, 18.35, 18.65, fz + 0.44, fz + 0.90, "HANS_Fabric_Gold")
            mb_furn.add_box_uv(4.85, 5.15, 17.6, 18.6, fz + 0.34, fz + 0.64, "HANS_Fabric_Gold")
            mb_furn.add_box_uv(10.85, 11.15, 17.6, 18.6, fz + 0.34, fz + 0.64, "HANS_Fabric_Gold")
            mb_furn.add_box_uv(6.8, 9.2, 16.2, 17.0, fz + 0.38, fz + 0.44, "HANS_Wood_Walnut")
            for lu in (7.0, 9.0):
                for lv in (16.3, 16.9):
                    mb_furn.add_cyl_uv(lu, lv, fz + 0.034, fz + 0.38, 0.022, "HANS_Bronze_Frame", segs=8)
        else:
            # 4F Core Microscopy & Translational Oncology Research Library Lounge
            mb_int.add_box_uv(2.04, 15.16, 11.64, 19.16, fz + 0.021, fz + 0.030, "HANS_Carpet_Slate")
            # Real OPEN-FRONT walnut bookcases facing INTO room (-v!) packed with varied colorful scientific books!
            book_mats = ["HANS_Book_Red", "HANS_Book_Navy", "HANS_Book_Green", "HANS_Book_Ochre", "HANS_Drywall_Accent"]
            rng_bk = random.Random(404)
            for bi, bu in enumerate([3.6, 6.2, 8.8]):
                # Back panel (at north edge v = 19.04..19.10), side cheeks, and 5 horizontal walnut shelves
                mb_furn.add_box_uv(bu - 0.95, bu + 0.95, 19.04, 19.10, fz + 0.034, fz + 2.15, "HANS_Wood_Walnut")
                mb_furn.add_box_uv(bu - 0.95, bu - 0.89, 18.58, 19.04, fz + 0.034, fz + 2.15, "HANS_Wood_Walnut")
                mb_furn.add_box_uv(bu + 0.89, bu + 0.95, 18.58, 19.04, fz + 0.034, fz + 2.15, "HANS_Wood_Walnut")
                for sh_z in (fz + 0.05, fz + 0.44, fz + 0.84, fz + 1.24, fz + 1.64, fz + 2.10):
                    mb_furn.add_box_uv(bu - 0.89, bu + 0.89, 18.58, 19.04, sh_z, sh_z + 0.035, "HANS_Wood_Walnut")
                # Varied-height slim books along each open shelf (clearly visible from -v room side!)
                for sh_z in (fz + 0.088, fz + 0.478, fz + 0.878, fz + 1.278, fz + 1.678):
                    cur_u = bu - 0.85
                    while cur_u < bu + 0.78:
                        if rng_bk.random() < 0.14:
                            cur_u += rng_bk.uniform(0.06, 0.14)
                            continue
                        bw = rng_bk.uniform(0.035, 0.065)
                        bh = rng_bk.uniform(0.20, 0.31)
                        bd = rng_bk.uniform(0.22, 0.30)
                        mb_furn.add_box_uv(cur_u, cur_u + bw, 19.02 - bd, 19.02, sh_z, sh_z + bh, rng_bk.choice(book_mats))
                        cur_u += bw + 0.008
            # Collaborative study tables WITH ergonomic chairs, laptops & warm brass library lamps!
            for tu in (5.2, 10.6):
                mb_furn.add_box_uv(tu - 1.5, tu + 1.5, 14.0, 15.6, fz + 0.72, fz + 0.77, "HANS_Casework_Oak")
                mb_furn.add_box_uv(tu - 1.3, tu - 1.1, 14.2, 15.4, fz + 0.034, fz + 0.72, "HANS_Bronze_Frame")
                mb_furn.add_box_uv(tu + 1.1, tu + 1.3, 14.2, 15.4, fz + 0.034, fz + 0.72, "HANS_Bronze_Frame")
                # Brass desk lamp + open laptop on each study table
                mb_furn.add_cyl_uv(tu, 14.8, fz + 0.774, fz + 1.12, 0.018, "HANS_Monument_Gold", segs=8)
                mb_furn.add_box_uv(tu - 0.18, tu + 0.18, 14.70, 14.90, fz + 1.10, fz + 1.19, "HANS_Safety_Green")
                mb_furn.add_box_uv(tu - 0.95, tu - 0.60, 14.25, 14.52, fz + 0.774, fz + 0.794, "HANS_Stainless_Steel")
                mb_furn.add_box_uv(tu - 0.95, tu - 0.60, 14.50, 14.53, fz + 0.794, fz + 1.00, "HANS_Monitor_Screen")
                # 6 ergonomic study chairs per table (3 south, 3 north)
                for cu in (tu - 0.95, tu, tu + 0.95):
                    for cv, sgn in [(13.52, -1), (16.08, 1)]:
                        mb_furn.add_cyl_uv(cu, cv, fz + 0.034, fz + 0.08, 0.24, "HANS_Rubber_Black", segs=8)
                        mb_furn.add_cyl_uv(cu, cv, fz + 0.08, fz + 0.44, 0.026, "HANS_Stainless_Steel", segs=8)
                        mb_furn.add_box_uv(cu - 0.22, cu + 0.22, cv - 0.21, cv + 0.21, fz + 0.44, fz + 0.49, "HANS_Fabric_Charcoal")
                        mb_furn.add_box_uv(cu - 0.21, cu + 0.21, cv + sgn * 0.17 - 0.035, cv + sgn * 0.17 + 0.035, fz + 0.49, fz + 0.92, "HANS_Fabric_Charcoal")
            # Framed molecular oncology poster on West Library Wall (u = 1.66)
            mb_furn.add_box_uv(1.62, 1.67, 13.6, 16.8, fz + 1.15, fz + 2.35, "HANS_Monument_Black")
            mb_furn.add_quad_u(1.678, 13.70, 16.70, fz + 1.22, fz + 2.28, "HANS_Projection_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
            # Optical confocal tables in mid-north zone
            for tu in (4.8, 10.4):
                mb_furn.add_box_uv(tu - 1.25, tu + 1.25, 5.2, 6.5, fz + 0.80, fz + 0.94, "HANS_Stainless_Steel")
                mb_furn.add_box_uv(tu - 0.35, tu + 0.35, 5.5, 6.1, fz + 0.94, fz + 1.44, "HANS_White_Duct")

        # West Half Wet Labs & PI Faculty Offices on F2, F3, F4
        for bv in (14.4, 17.4):
            add_lab_island_bench(mb_furn, -11.5, -1.2, bv, fz, with_reagents=True)
        for fhu in (-10.0, -7.2, -4.4):
            add_fume_hood(mb_furn, mb_glass, fhu, 2.60, fz, facing="+v")
        for du, dv in [(-18.2, -16.2), (-18.2, -11.2), (-18.2, -6.0), (-18.2, 15.8)]:
            add_office_desk_set(mb_furn, du, dv, fz, chair_dir="+v")

        # Calibrated Native Ceiling Troffers across all F2/F3/F4 (all physical fixtures + bright clinical lab area lights!)
        for lu in (-17.0, -9.0, -1.0, 7.0, 15.0):
            add_troffer_light(mb_int, lights_spec, lu, 0.0, zc, energy=480.0, emit_light=(lu in (-9.0, 7.0)))
        for lu in (5.5, 11.0, 16.5):
            for lv in (-15.8, -11.4, -7.0):
                add_troffer_light(mb_int, lights_spec, lu, lv, zc, energy=950.0,
                                  emit_light=(lu in (5.5, 16.5) and lv in (-15.8, -7.0)))
        for lu in (5.5, 11.0):
            for lv in (6.5, 14.5):
                add_troffer_light(mb_int, lights_spec, lu, lv, zc, energy=720.0,
                                  color=(1.0, 0.96, 0.90) if lvl_idx >= 3 else (0.98, 0.99, 1.0),
                                  emit_light=(lu in (5.5, 11.0) and lv in (6.5, 14.5)))
        for lu in (-9.0, -3.5):
            add_troffer_light(mb_int, lights_spec, lu, 15.5, zc, energy=560.0, emit_light=(lu == -9.0))
        for lv in (-15.0, -7.0):
            add_troffer_light(mb_int, lights_spec, -18.0, lv, zc, energy=480.0, color=(1.0, 0.96, 0.90), emit_light=(lv == -15.0))
        # NE Stairwell native ceiling light on each landing
        if lvl_idx == 2:
            lights_spec.append((17.7, 9.0, fz + 3.05, 1.2, 1.2, 380.0, (1.0, 0.97, 0.92)))


# ---------------------------------------------------------------------------
# Native Cycles Area Light Emitter (100% invisible to camera/glossy/transmission)
# ---------------------------------------------------------------------------
def build_native_lights(lights_spec, collection, root):
    for idx, (uc, vc, z, sx, sy, energy, col) in enumerate(lights_spec):
        ldata = bpy.data.lights.new(name=f"HANS_Light_{idx:03d}", type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.color = col
        ldata.spread = 2.15  # realistic architectural troffer beam spread
        lobj = bpy.data.objects.new(name=f"HANS_Light_{idx:03d}", object_data=ldata)
        x, y = uv_to_xy(uc, vc)
        lobj.location = (x, y, z)
        lobj.rotation_euler = (0.0, 0.0, GRID_THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        collection.objects.link(lobj)
        lobj.parent = root


# ---------------------------------------------------------------------------
# Main Build & Export
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    textures = create_packed_textures()
    materials = create_materials(textures)

    mb_brick = MeshBuilder("HANS_Ext_Masonry_Shell")
    mb_bronze = MeshBuilder("HANS_Ext_Bronze_Towers_Trim")
    mb_glass = MeshBuilder("HANS_Glazing_SingleSheet")
    mb_roof = MeshBuilder("HANS_Roof_Mechanical_Arrays")
    mb_site = MeshBuilder("HANS_Entrance_Plaza_Sign")
    mb_struct = MeshBuilder("HANS_Int_Slabs_Stairs")
    mb_int = MeshBuilder("HANS_Int_Partitions_Ceilings")
    mb_furn = MeshBuilder("HANS_Int_Labs_Furnishings")

    lights_spec = []
    build_exterior(mb_brick, mb_bronze, mb_glass, mb_roof, mb_site)
    build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec)

    mesh_objs = []
    for mb in (mb_brick, mb_bronze, mb_glass, mb_roof, mb_site, mb_struct, mb_int, mb_furn):
        mesh_objs.append(mb.to_object(materials, col, root))

    build_native_lights(lights_spec, col, root)

    # Compute exact local bounding box summary
    all_pts = []
    for o in mesh_objs:
        for c in o.bound_box:
            all_pts.append(o.matrix_world @ Vector(c))
    xs = [p.x for p in all_pts]
    ys = [p.y for p in all_pts]
    zs = [p.z for p in all_pts]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"SAVED: {OUT_BLEND}")
    print(f"COLLECTION: {COLLECTION_NAME} | OBJECTS: {len(col.objects)} ({len(mesh_objs)} meshes, {len(lights_spec)} lights, 1 root)")
    print(f"TOTAL POLYS: {total_polys:,}")
    print(f"BOUNDS X: [{min(xs):.3f}, {max(xs):.3f}] ({max(xs)-min(xs):.3f} m)")
    print(f"BOUNDS Y: [{min(ys):.3f}, {max(ys):.3f}] ({max(ys)-min(ys):.3f} m)")
    print(f"BOUNDS Z: [{min(zs):.3f}, {max(zs):.3f}] ({max(zs)-min(zs):.3f} m)")
    print(f"PACKED IMAGES: {[img.name for img in bpy.data.images]} | LIBRARIES: {len(bpy.data.libraries)}")


if __name__ == "__main__":
    main()
