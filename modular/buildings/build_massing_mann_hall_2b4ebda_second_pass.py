#!/usr/bin/env python3
"""Second-pass museum-grade exterior + walkable 2-story interior builder for
R156 Gerald D. and Edna E. Mann Hall (MANN, massing_mann_hall_2b4ebda).

203 S. Martin Jischke Drive, Discovery Park, West Lafayette, IN 47907
Purdue GIS FID 635 / SMAS FID 687 / 2018 3DEP QL2 LiDAR (Z0 = 191.52 m NAVD88)
Architect & Interior Designer: Brenner Design Incorporated (2007).

CRITICAL COORDINATE CONTRACT:
- Scene:      Building_massing_mann_hall_2b4ebda
- Collection: Asset_massing_mann_hall_2b4ebda (sole top-level collection)
- Root Empty: AssetRoot_massing_mann_hall_2b4ebda at (0, 0, 0) identity
- Frame:      Campus World XY directly (X in [-779.712, -746.266], Y in [-517.957, -457.557]), Z >= 0.000 m.
"""
from __future__ import annotations

import json
import math
from bisect import bisect_left
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = Path(__file__).resolve().parents[2]
ASSET_ID = "massing_mann_hall_2b4ebda"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
GIS_SRC = REPO / "audit" / ASSET_ID / "sources/purdue_building_gis_fid_635.json"
TEX_DIR = REPO / "audit" / ASSET_ID / "second_pass/revision_r01/textures"
R02_TEX_DIR = REPO / "audit" / ASSET_ID / "second_pass/revision_r02/textures"
BLEND_OUT = REPO / "modular/buildings" / f"{ASSET_ID}.blend"

ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137

# Authoritative Vertical Datums (Z = 0.000 m = 191.52 m NAVD88, 2018 3DEP QL2 LiDAR + P01 brick ruler)
Z_PLINTH = 0.86     # 2-course buff Indiana limestone plinth (2 x 0.43 m)
Z_F1 = 0.08         # Floor 1 finished floor
Z_F1_CEIL = 4.24    # Floor 1 ceiling under 2-story decks
Z_F1_CEIL1 = 4.46   # Floor 1 ceiling under 1-story wings
Z_F2 = 4.57         # 15.0 ft exact GIS F02 (Floor 2 slab top & 1-story brick top)
Z_R1_NE = 5.02      # NE 1-story white TPO roof deck
Z_R1_E = 5.16       # East Mid-N / Mid-S 1-story white TPO roof decks
Z_R1_S = 5.17       # South & SE 1-story white TPO roof deck
Z_P1 = 5.89         # 1-story brushed-silver parapet fascia top (NE adds +6.25m white pipe rail)
Z_F2_CEIL = 8.68    # Floor 2 flat ceiling
Z_R2 = 9.46         # 2-story main white TPO roof deck
Z_P2 = 10.00        # 2-story brushed-silver parapet top (North brick tower rises to 10.08 m)

# Signature 14.33 m Cylindrical Glass Rotunda Drum (D1, D2, L1, P01, P02, P05)
DRUM_CX = -764.480
DRUM_CY = -473.480
DRUM_R = 7.163      # 47.0 ft diameter = 14.326 m

# North-rising sloped clerestory monitor height function (+1.8 deg pitch, S=+10.52m -> N=+11.88m, median=+11.28m=37ft GIS R!)
def z_clerestory_top(y: float) -> float:
    t = max(0.0, min(1.0, (y - (-513.50)) / (-460.90 - (-513.50))))
    return 10.52 + t * (11.88 - 10.52)


def z_drum_top(x: float, y: float) -> float:
    # Exact 7.28 deg SSE-rising inclined top rim plane (North rim +13.62m -> South rim +15.43m)
    return 14.521 + 0.0135 * (x - DRUM_CX) - 0.1264 * (y - DRUM_CY)


# West splayed facade line equation (exact V20 -> V33)
W_X0, W_Y0 = -772.7433, -517.9575
W_X1, W_Y1 = -779.7119, -460.5048
W_LEN = math.hypot(W_X1 - W_X0, W_Y1 - W_Y0)
# Unit tangent along West spine pointing North (V20 -> V33) & outward West normal
TW_X, TW_Y = (W_X1 - W_X0) / W_LEN, (W_Y1 - W_Y0) / W_LEN      # (-0.1204, +0.9927)
NW_X, NW_Y = -TW_Y, TW_X                                       # (-0.9927, -0.1204)
W_YAW = math.atan2(TW_Y, TW_X) - math.pi * 0.5                 # +6.9 deg CCW rotation from due North!


def west_x_at_y(y: float) -> float:
    """Exact outer West wall X coordinate at campus world Y along V20..V33."""
    t = (y - W_Y0) / (W_Y1 - W_Y0)
    return W_X0 + t * (W_X1 - W_X0)


def north_y_at_x(x: float) -> float:
    """Exact North curtain-wall outer line Y coordinate along V33 -> V34."""
    x0, y0 = -779.7119, -460.5048
    x1, y1 = -765.5215, -458.7526
    return y0 + (y1 - y0) * ((x - x0) / (x1 - x0))


def load_gis_footprint() -> list[tuple[float, float]]:
    """Load and deduplicate the authoritative 40-vertex Purdue GIS FID 635 footprint in Campus World XY."""
    feat = json.loads(GIS_SRC.read_text(encoding="utf-8"))["features"][0]
    attrs = feat["attributes"]
    assert attrs["FID"] == 635 and attrs["BLDG_ABBR"] == "MANN", "GIS FID 635 mismatch!"
    ring_ll = feat["geometry"]["rings"][0]
    raw = [
        ((lon - ORIGIN_LON) * 111412.84 * math.cos(math.radians(ORIGIN_LAT)),
         (lat - ORIGIN_LAT) * 111040.0)
        for lon, lat in ring_ll
    ]
    if len(raw) > 1 and math.dist(raw[0], raw[-1]) < 0.02:
        raw.pop()
    clean = []
    for p in raw:
        if not clean or math.dist(clean[-1], p) > 0.12:
            clean.append(p)
    if len(clean) > 2 and math.dist(clean[0], clean[-1]) < 0.12:
        clean.pop()
    return clean


# ==============================================================================
# 1. WATERTIGHT OUTWARD-WOUND MESH BUILDER & PRIMITIVE LIBRARY
# ==============================================================================
def _enforce_outward_closed_shells_bm(bm: bmesh.types.BMesh) -> None:
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    visited = set()
    for f0 in bm.faces:
        if f0.index in visited:
            continue
        comp = []
        q = deque([f0])
        visited.add(f0.index)
        while q:
            fc = q.popleft()
            comp.append(fc)
            for e in fc.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        q.append(nf)
        if len(comp) < 4:
            continue
        if not all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
            continue
        vs = {v for fc in comp for v in fc.verts}
        ref = sum((v.co for v in vs), Vector((0.0, 0.0, 0.0))) / len(vs)
        vol6 = 0.0
        for fc in comp:
            fv = [v.co - ref for v in fc.verts]
            for k in range(1, len(fv) - 1):
                vol6 += fv[0].dot(fv[k].cross(fv[k + 1]))
        if vol6 < -1e-7:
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

    def add_box(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float,
                mat: bpy.types.Material, uv_scale: float = 0.5, uv_abs: bool = False):
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if z0 > z1: z0, z1 = z1, z0
        z0 = max(0.0, z0); z1 = max(0.0, z1)
        if (x1 - x0) < 1e-4 or (y1 - y0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        mid = self._mid(mat)
        vs = [
            self.bm.verts.new((x0, y0, z0)), self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)), self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)), self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)), self.bm.verts.new((x0, y1, z1)),
        ]
        dx, dy, dz = (x1 - x0) * uv_scale, (y1 - y0) * uv_scale, (z1 - z0) * uv_scale
        xa, ya, za = (x0 * uv_scale, y0 * uv_scale, z0 * uv_scale) if uv_abs else (0.0, 0.0, 0.0)
        # Note: exact 1:1 non-swapped UVs on BOTH bottom (ceiling!) and top faces -> crisp 2x2 ACT tile grid!
        faces_uv = [
            ((vs[0], vs[3], vs[2], vs[1]), [(xa, ya), (xa, ya + dy), (xa + dx, ya + dy), (xa + dx, ya)]),
            ((vs[4], vs[5], vs[6], vs[7]), [(xa, ya), (xa + dx, ya), (xa + dx, ya + dy), (xa, ya + dy)]),
            ((vs[0], vs[1], vs[5], vs[4]), [(xa, za), (xa + dx, za), (xa + dx, za + dz), (xa, za + dz)]),
            ((vs[2], vs[3], vs[7], vs[6]), [(xa, za), (xa + dx, za), (xa + dx, za + dz), (xa, za + dz)]),
            ((vs[3], vs[0], vs[4], vs[7]), [(ya, za), (ya + dy, za), (ya + dy, za + dz), (ya, za + dz)]),
            ((vs[1], vs[2], vs[6], vs[5]), [(ya, za), (ya + dy, za), (ya + dy, za + dz), (ya, za + dz)]),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        for fv, uvs in faces_uv:
            f = self.bm.faces.new(fv)
            f.material_index = mid
            for lp, c in zip(f.loops, uvs):
                lp[uv_layer].uv = c

    def add_rotated_box(self, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float,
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
        vs = [self.bm.verts.new((cx + (R @ p).x, cy + (R @ p).y, max(0.0, cz + (R @ p).z))) for p in local]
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

    def add_beveled_box(self, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, bevel_w: float = 0.025, segs: int = 2):
        """Convex smooth beveled box (explicit profile=0.5 for Blender 5.3!)."""
        mid = self._mid(mat)
        sub = bmesh.new()
        bmesh.ops.create_cube(sub, size=1.0)
        bmesh.ops.scale(sub, vec=(sx, sy, sz), verts=sub.verts)
        bw = min(bevel_w, sx * 0.22, sy * 0.22, sz * 0.22)
        if bw > 1e-4:
            bmesh.ops.bevel(sub, geom=list(sub.edges), offset=bw, offset_type="OFFSET",
                            segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        R = Matrix.Rotation(yaw, 4, "Z")
        uv_layer = self.bm.loops.layers.uv.verify()
        vmap = {}
        for v in sub.verts:
            p = R @ v.co
            vmap[v.index] = self.bm.verts.new((cx + p.x, cy + p.y, max(0.0, cz + p.z)))
        for f in sub.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mid
            nf.smooth = False
            for lp in nf.loops:
                co = lp.vert.co
                lp[uv_layer].uv = (co.x * 0.6, co.y * 0.6 + co.z * 0.6)
        sub.free()

    def add_prism_3d(self, pts_bot: list[tuple[float, float, float]], pts_top: list[tuple[float, float, float]],
                     mat: bpy.types.Material, uv_scale: float = 0.5):
        n = len(pts_bot)
        if n < 3 or len(pts_top) != n:
            return
        mid = self._mid(mat)
        vb = [self.bm.verts.new((p[0], p[1], max(0.0, p[2]))) for p in pts_bot]
        vt = [self.bm.verts.new((p[0], p[1], max(0.0, p[2]))) for p in pts_top]
        uv_layer = self.bm.loops.layers.uv.verify()
        # Check winding via 2D signed area of pts_bot so top faces +Z and bottom faces -Z!
        area2 = sum(pts_bot[i][0] * pts_bot[(i + 1) % n][1] - pts_bot[(i + 1) % n][0] * pts_bot[i][1] for i in range(n))
        if area2 < 0.0:
            vb.reverse(); vt.reverse()
            pts_bot = list(reversed(pts_bot)); pts_top = list(reversed(pts_top))
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mid
        for lp in fb.loops:
            lp[uv_layer].uv = (lp.vert.co.x * uv_scale, lp.vert.co.y * uv_scale)
        ft = self.bm.faces.new(vt)
        ft.material_index = mid
        for lp in ft.loops:
            lp[uv_layer].uv = (lp.vert.co.x * uv_scale, lp.vert.co.y * uv_scale)
        acc = 0.0
        for i in range(n):
            j = (i + 1) % n
            elen = math.hypot(pts_bot[j][0] - pts_bot[i][0], pts_bot[j][1] - pts_bot[i][1])
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = mid
            uvs = [
                (acc * uv_scale, pts_bot[i][2] * uv_scale),
                ((acc + elen) * uv_scale, pts_bot[j][2] * uv_scale),
                ((acc + elen) * uv_scale, pts_top[j][2] * uv_scale),
                (acc * uv_scale, pts_top[i][2] * uv_scale),
            ]
            for lp, c in zip(fs.loops, uvs):
                lp[uv_layer].uv = c
            acc += elen

    def add_edge_wall(self, p0: tuple[float, float], p1: tuple[float, float],
                      n_out: tuple[float, float], thick: float, z0: float, z1: float,
                      mat: bpy.types.Material, uv_scale: float = 0.5, d_out: float = 0.0):
        """Extrude a watertight wall prism along campus edge p0->p1 inward by `thick` (offset outward by `d_out`)."""
        z0 = max(0.0, z0); z1 = max(0.0, z1)
        if z1 - z0 < 1e-4 or math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1e-4:
            return
        nx, ny = n_out
        o0 = (p0[0] + nx * d_out, p0[1] + ny * d_out)
        o1 = (p1[0] + nx * d_out, p1[1] + ny * d_out)
        i1 = (o1[0] - nx * thick, o1[1] - ny * thick)
        i0 = (o0[0] - nx * thick, o0[1] - ny * thick)
        pb = [(o0[0], o0[1], z0), (o1[0], o1[1], z0), (i1[0], i1[1], z0), (i0[0], i0[1], z0)]
        pt = [(p[0], p[1], z1) for p in pb]
        self.add_prism_3d(pb, pt, mat, uv_scale=uv_scale)

    def add_cylinder(self, cx: float, cy: float, z0: float, z1: float,
                     r_bot: float, r_top: float, segs: int, mat: bpy.types.Material):
        z0 = max(0.0, z0); z1 = max(0.0, z1)
        if z1 - z0 < 1e-4 or max(r_bot, r_top) < 1e-4:
            return
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        vb, vt = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new((cx + r_bot * ca, cy + r_bot * sa, z0)))
            vt.append(self.bm.verts.new((cx + r_top * ca, cy + r_top * sa, z1)))
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mid
        ft = self.bm.faces.new(vt)
        ft.material_index = mid
        for k in range(segs):
            k2 = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[k2], vt[k2], vt[k]))
            f.material_index = mid
            f.smooth = (segs >= 12)
            u0, u1 = k / segs, (k + 1) / segs
            for lp, c in zip(f.loops, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]):
                lp[uv_layer].uv = c

    def add_horiz_cyl(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                      radius: float, segs: int, mat: bpy.types.Material):
        a = Vector((p0[0], p0[1], max(0.0, p0[2])))
        b = Vector((p1[0], p1[1], max(0.0, p1[2])))
        axis = b - a
        ln = axis.length
        if ln < 1e-4:
            return
        az = axis / ln
        ref = Vector((0.0, 0.0, 1.0)) if abs(az.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        ax = az.cross(ref).normalized()
        ay = az.cross(ax).normalized()
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        va, vb = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = (ax * math.cos(ang) + ay * math.sin(ang)) * radius
            pa, pb = a + off, b + off
            va.append(self.bm.verts.new((pa.x, pa.y, max(0.0, pa.z))))
            vb.append(self.bm.verts.new((pb.x, pb.y, max(0.0, pb.z))))
        fa = self.bm.faces.new(list(reversed(va)))
        fa.material_index = mid
        fb = self.bm.faces.new(vb)
        fb.material_index = mid
        for k in range(segs):
            k2 = (k + 1) % segs
            f = self.bm.faces.new((va[k], va[k2], vb[k2], vb[k]))
            f.material_index = mid
            f.smooth = (segs >= 12)
            for lp in f.loops:
                lp[uv_layer].uv = (k / segs, 0.5)

    def add_uv_sphere(self, cx: float, cy: float, cz: float, rx: float, ry: float, rz: float,
                      mat: bpy.types.Material, segs: int = 12, rings: int = 8):
        mid = self._mid(mat)
        sub = bmesh.new()
        bmesh.ops.create_uvsphere(sub, u_segments=segs, v_segments=rings, radius=1.0)
        bmesh.ops.scale(sub, vec=(rx, ry, rz), verts=sub.verts)
        uv_layer = self.bm.loops.layers.uv.verify()
        vmap = {}
        for v in sub.verts:
            vmap[v.index] = self.bm.verts.new((cx + v.co.x, cy + v.co.y, max(0.0, cz + v.co.z)))
        for f in sub.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mid
            nf.smooth = (segs >= 14 and rings >= 10)
            for lp in nf.loops:
                lp[uv_layer].uv = (0.5 + (lp.vert.co.x - cx) * 0.5, 0.5 + (lp.vert.co.z - cz) * 0.5)
        sub.free()

    def add_textured_quad_box(self, cx: float, cy: float, cz: float, nx: float, ny: float,
                              w: float, h: float, depth: float,
                              front_mat: bpy.types.Material, back_mat: bpy.types.Material):
        """Watertight wall-mounted textured sign/TV/plaque box; back face at (cx, cy), front at +depth*(nx, ny).
        Guaranteed right-reading positive UV area on front face!"""
        n_v = Vector((nx, ny, 0.0)).normalized()
        right = Vector((-n_v.y, n_v.x, 0.0))  # right-hand horizontal axis when facing outward normal
        hw, hh = w * 0.5, h * 0.5
        c_b = Vector((cx, cy, cz))
        c_f = c_b + n_v * depth
        # Front face corners (looking at front face: BL, BR, TR, TL -> right-handed outward normal = +n_v!)
        # Wait: when looking AT front face (facing -n_v), viewer's RIGHT is -right (since right = (-ny, nx) points LEFT when looking at +n_v)!
        # Let's verify cross product: (-right) x (+Z) = (ny, -nx, 0) x (0, 0, 1) = (-nx, -ny, 0) = -n_v (WRONG!)
        # Verify (+right) x (+Z) = (-ny, nx, 0) x (0, 0, 1) = (nx, ny, 0) = +n_v (OUTWARD!!).
        # Wait: for a viewer standing at +n_v looking toward -n_v, which way is viewer's RIGHT?
        # Viewer forward = -n_v = (-nx, -ny, 0), up = (0, 0, 1) -> viewer right = forward x up = (-ny, nx, 0) = +right!!
        # YES!! +right IS viewer's RIGHT AND (+right) x (+Z) = +n_v (outward)!!
        fl = c_f - right * hw + Vector((0, 0, -hh))
        fr = c_f + right * hw + Vector((0, 0, -hh))
        ftr = c_f + right * hw + Vector((0, 0, hh))
        ftl = c_f - right * hw + Vector((0, 0, hh))
        bl = c_b - right * hw + Vector((0, 0, -hh))
        br = c_b + right * hw + Vector((0, 0, -hh))
        btr = c_b + right * hw + Vector((0, 0, hh))
        btl = c_b - right * hw + Vector((0, 0, hh))
        vs = [self.bm.verts.new((p.x, p.y, max(0.0, p.z))) for p in (fl, fr, ftr, ftl, bl, br, btr, btl)]
        mf = self._mid(front_mat)
        mb = self._mid(back_mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        f_front = self.bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        f_front.material_index = mf
        for lp, c in zip(f_front.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_layer].uv = c
        for fv in (
            (vs[5], vs[4], vs[7], vs[6]),  # back (-n_v)
            (vs[4], vs[5], vs[1], vs[0]),  # bottom (-Z)
            (vs[3], vs[2], vs[6], vs[7]),  # top (+Z)
            (vs[4], vs[0], vs[3], vs[7]),  # left (-right)
            (vs[1], vs[5], vs[6], vs[2]),  # right (+right)
        ):
            fc = self.bm.faces.new(fv)
            fc.material_index = mb
            for lp in fc.loops:
                lp[uv_layer].uv = (0.0, 0.0)

    def build(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        _enforce_outward_closed_shells_bm(self.bm)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.validate(clean_customdata=True)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


def add_area_light(name: str, x: float, y: float, z: float, energy: float,
                   color: tuple[float, float, float], sx: float, sy: float,
                   coll: bpy.types.Collection, root: bpy.types.Object, yaw: float = 0.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = (x, y, z)
    lo.rotation_euler = (0.0, 0.0, yaw)
    # 100% camera/glossy/transmission invisible!
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo


# ==============================================================================
# 2. PORTABLE PACKED RGBA TEXTURES & CALIBRATED PBR MATERIALS (0 TEX_WAVE!)
# ==============================================================================
def load_packed_textures() -> dict[str, bpy.types.Image]:
    mapping = {
        "F2_Geo_Carpet": "MANN_F2_Geo_Carpet.png",
        "F1_Blue_Carpet": "MANN_F1_Blue_Carpet.png",
        "Lobby_Plaque": "MANN_Lobby_Plaque.png",
        "PARI_Screen": "MANN_PARI_Screen.png",
        "Telemetry_Screen": "MANN_Telemetry_Screen.png",
        "Whiteboard": "MANN_Whiteboard.png",
        "Exit_Sign": "MANN_Exit_Sign.png",
        "Elev_Directory": "MANN_Elev_Directory.png",
    }
    T = {}
    for k, fn in mapping.items():
        p = (R02_TEX_DIR if k == "F2_Geo_Carpet" else TEX_DIR) / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing Mann Hall texture: {p}")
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


def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def make_materials(T: dict[str, bpy.types.Image]) -> dict[str, bpy.types.Material]:
    M = {}

    def make_noise_pbr(name: str, c1, c2, rough=0.6, metal=0.0, scale=12.0, bump=0.04,
                       rough_var=0.08, uv_stretch=(1.0, 1.0, 1.0), use_uv=True):
        m, nt, bsdf = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = uv_stretch
        nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.55
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.28
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.72
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = metal
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.02, rough - rough_var)
        mr.inputs["To Max"].default_value = min(0.98, rough + rough_var)
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if bump > 0:
            bm = nt.nodes.new("ShaderNodeBump")
            bm.inputs["Strength"].default_value = bump
            bm.inputs["Distance"].default_value = 0.015
            nt.links.new(ns.outputs["Fac"], bm.inputs["Height"])
            nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = m

    def make_brick_uv(name: str, c1, c2, mortar, scale=4.2, bw=0.5, bh=0.167, mortar_sz=0.02,
                      rough=0.82, bump=0.14):
        """Strict UV-coordinate ShaderNodeTexBrick (0 Object-coord TexBrick!)."""
        m, nt, bsdf = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = 0.5
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Mortar Size"].default_value = mortar_sz
        bk.inputs["Mortar Smooth"].default_value = 0.15
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = bh
        nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = bump
        bm.inputs["Distance"].default_value = 0.012
        nt.links.new(bk.outputs["Fac"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
        M[name] = m

    def make_image_mat(name: str, img: bpy.types.Image, rough=0.35, emit=0.0, scale=(1.0, 1.0, 1.0)):
        m, nt, bsdf = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        M[name] = m

    def make_emissive(name: str, col, strength=3.0):
        m, nt, bsdf = _new_mat(name)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 10.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*col, 1.0)
        cr.color_ramp.elements[1].color = (min(1.0, col[0] * 1.08), min(1.0, col[1] * 1.08), min(1.0, col[2] * 1.08), 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = strength
        bsdf.inputs["Roughness"].default_value = 0.2
        M[name] = m

    # --- EXTERIOR CALIBRATED PBR MATERIALS (README §6, P01..P04, A01, D3, D4) ---
    # 1. Warm Red-Orange Running-Bond Face Brick (sRGB #A44B37 w/ ~15% darker flashed headers, P01)
    make_brick_uv("MANN_Brick_Red", (0.37, 0.072, 0.038), (0.21, 0.036, 0.018), (0.44, 0.41, 0.37),
                  scale=3.8, bw=0.50, bh=0.168, mortar_sz=0.018, rough=0.82, bump=0.14)
    # 2. Buff Indiana Limestone 2-Course Ashlar Plinth (sRGB #DDD0B8, 0.81 x 0.43m courses)
    make_brick_uv("MANN_Limestone_Plinth", (0.70, 0.61, 0.47), (0.64, 0.55, 0.42), (0.48, 0.42, 0.33),
                  scale=1.18, bw=0.95, bh=0.50, mortar_sz=0.014, rough=0.72, bump=0.08)
    # 3. West Silver-Grey Composite Metal Panels & All Parapet Fascias (sRGB #9BA09E)
    make_noise_pbr("MANN_Metal_Panel", (0.339, 0.349, 0.349), (0.345, 0.355, 0.355),
                   rough=0.37, metal=0.43, scale=6.0, bump=0.0, rough_var=0.008)
    # 4. Dark Reveal Joint Backing behind West 5x4 Metal Panel seams
    make_noise_pbr("MANN_Metal_Reveal", (0.04, 0.045, 0.048), (0.06, 0.065, 0.07), rough=0.45, metal=0.45, scale=8.0, bump=0.02)
    # 5. Clear-Anodized Satin Silver Aluminum Mullions & Doors (sRGB #C4C9CC — NEVER charcoal!)
    make_noise_pbr("MANN_Alum_Silver", (0.54, 0.57, 0.59), (0.62, 0.65, 0.67), rough=0.25, metal=0.78, scale=14.0, bump=0.01)
    # 6. Green/Blue-Green Low-E Architectural Vision Glazing (translucent, reflective at grazing angles, P01..P07)
    m_gl, nt_gl, bsdf_gl = _new_mat("MANN_Glass_Vision")
    ns_gl = nt_gl.nodes.new("ShaderNodeTexNoise")
    ns_gl.inputs["Scale"].default_value = 4.0
    mr_gl = nt_gl.nodes.new("ShaderNodeMapRange")
    mr_gl.inputs["To Min"].default_value = 0.04
    mr_gl.inputs["To Max"].default_value = 0.08
    nt_gl.links.new(ns_gl.outputs["Fac"], mr_gl.inputs["Value"])
    bsdf_gl.inputs["Base Color"].default_value = (0.105, 0.265, 0.232, 1.0)
    bsdf_gl.inputs["IOR"].default_value = 1.52
    bsdf_gl.inputs["Transmission Weight"].default_value = 0.78
    bsdf_gl.inputs["Alpha"].default_value = 0.88
    nt_gl.links.new(mr_gl.outputs["Result"], bsdf_gl.inputs["Roughness"])
    M["MANN_Glass_Vision"] = m_gl
    # 7. Interior Clear Glass (conference rooms, balustrade panels, whiteboards)
    m_ic, nt_ic, bsdf_ic = _new_mat("MANN_Glass_Clear")
    ns_ic = nt_ic.nodes.new("ShaderNodeTexNoise")
    ns_ic.inputs["Scale"].default_value = 5.0
    mr_ic = nt_ic.nodes.new("ShaderNodeMapRange")
    mr_ic.inputs["To Min"].default_value = 0.02
    mr_ic.inputs["To Max"].default_value = 0.05
    nt_ic.links.new(ns_ic.outputs["Fac"], mr_ic.inputs["Value"])
    bsdf_ic.inputs["Base Color"].default_value = (0.82, 0.90, 0.90, 1.0)
    bsdf_ic.inputs["IOR"].default_value = 1.50
    bsdf_ic.inputs["Transmission Weight"].default_value = 0.85
    bsdf_ic.inputs["Alpha"].default_value = 0.24
    nt_ic.links.new(mr_ic.outputs["Result"], bsdf_ic.inputs["Roughness"])
    M["MANN_Glass_Clear"] = m_ic
    # 8. Opaque Deep Teal-Green Spandrel Glass (upper curtain-wall & drum top band, sRGB #1E4B4C)
    make_noise_pbr("MANN_Glass_Spandrel", (0.018, 0.072, 0.076), (0.028, 0.095, 0.098), rough=0.08, metal=0.14, scale=5.0, bump=0.005)
    # 9. Post-2007 Dark Charcoal-Slate North Canopy (sRGB #384044)
    make_noise_pbr("MANN_Canopy_Dark", (0.042, 0.052, 0.058), (0.058, 0.070, 0.078), rough=0.44, metal=0.45, scale=8.0, bump=0.02)
    # 10. Bright White Single-Ply TPO Roof Membrane (sRGB #EAECE8 — NEVER dark grey!)
    make_noise_pbr("MANN_Roof_TPO", (0.76, 0.78, 0.76), (0.84, 0.86, 0.83), rough=0.78, metal=0.0, scale=4.0, bump=0.03)
    # 11. Light-Grey Rotunda Drum Roof Cap (sRGB #B8BCBE)
    make_noise_pbr("MANN_Roof_Drum_Cap", (0.46, 0.48, 0.50), (0.54, 0.56, 0.58), rough=0.72, metal=0.0, scale=5.0, bump=0.02)
    # 12. White Painted Steel Pipe Railings (NE 1-story terrace +6.25m, P01)
    make_noise_pbr("MANN_White_Steel", (0.82, 0.84, 0.84), (0.88, 0.90, 0.90), rough=0.32, metal=0.25, scale=12.0, bump=0.01)
    # 13. Concrete Steps / Entry Aprons (W6 steps, walkways)
    make_noise_pbr("MANN_Concrete", (0.48, 0.47, 0.45), (0.56, 0.55, 0.52), rough=0.80, metal=0.0, scale=8.0, bump=0.05)

    # --- INTERIOR CALIBRATED PBR MATERIALS (P05..P08, 0 TEX_WAVE WOOD!) ---
    # Anisotropic stretched UV Noise wood shaders (silky real wood grain, 0 zebra stripes!)
    make_noise_pbr("MANN_Int_Cherry", (0.24, 0.082, 0.027), (0.35, 0.124, 0.045), rough=0.34, metal=0.0,
                   scale=18.0, bump=0.02, uv_stretch=(1.0, 9.0, 1.0))
    make_noise_pbr("MANN_Int_Walnut", (0.11, 0.062, 0.034), (0.19, 0.11, 0.062), rough=0.38, metal=0.0,
                   scale=16.0, bump=0.025, uv_stretch=(1.0, 8.0, 1.0))
    make_noise_pbr("MANN_Int_Maple", (0.56, 0.40, 0.22), (0.68, 0.50, 0.30), rough=0.36, metal=0.0,
                   scale=16.0, bump=0.02, uv_stretch=(1.0, 8.0, 1.0))
    # Architectural Interior Walls & Ceilings
    make_noise_pbr("MANN_Int_Plaster", (0.76, 0.74, 0.68), (0.82, 0.80, 0.74), rough=0.76, metal=0.0, scale=14.0, bump=0.015)
    make_noise_pbr("MANN_Int_Sage_Fascia", (0.68, 0.70, 0.62), (0.74, 0.75, 0.67), rough=0.72, metal=0.0, scale=10.0, bump=0.015)  # P05 curved mezzanine fascia!
    make_noise_pbr("MANN_Int_Slate_Teal", (0.048, 0.108, 0.132), (0.068, 0.138, 0.165), rough=0.68, metal=0.0, scale=10.0, bump=0.015)  # P07 teal accent wall!
    # P05 Monumental Dark Charcoal Slate-Tile Feature Wall (large-format rectangular tiles!)
    make_brick_uv("MANN_Int_Slate_Wall", (0.027, 0.030, 0.035), (0.017, 0.020, 0.023), (0.011, 0.014, 0.017),
                  scale=1.4, bw=1.2, bh=0.55, mortar_sz=0.008, rough=0.30, bump=0.08)
    # 2x2 ft Crisp Acoustic Ceiling Tile Grid (strict UV Brick 1:1 square tiles!)
    make_brick_uv("MANN_Int_ACT_Ceil", (0.82, 0.81, 0.78), (0.79, 0.78, 0.75), (0.50, 0.50, 0.49),
                  scale=1.64, bw=0.50, bh=0.50, mortar_sz=0.015, rough=0.84, bump=0.03)
    # Cream Terrazzo Floor Inlay (P08 rotunda ring & NW lobby apron)
    make_brick_uv("MANN_Int_Terrazzo", (0.78, 0.73, 0.63), (0.74, 0.69, 0.59), (0.58, 0.54, 0.46),
                  scale=1.0, bw=1.0, bh=1.0, mortar_sz=0.008, rough=0.26, bump=0.015)
    # Glossy White 3x6 Subway Tile & Ceramic Mosaic Restroom Floor
    make_brick_uv("MANN_Int_Subway_Tile", (0.86, 0.87, 0.86), (0.82, 0.83, 0.82), (0.56, 0.58, 0.58),
                  scale=4.2, bw=0.50, bh=0.25, mortar_sz=0.014, rough=0.18, bump=0.06)
    make_brick_uv("MANN_Int_Restroom_Tile", (0.72, 0.73, 0.71), (0.67, 0.68, 0.66), (0.44, 0.45, 0.44),
                  scale=3.2, bw=0.50, bh=0.50, mortar_sz=0.018, rough=0.38, bump=0.04)
    # Metals, Wire-Mesh Balustrades, Stone, Porcelain & Upholstery
    make_noise_pbr("MANN_Int_Stainless", (0.58, 0.60, 0.62), (0.68, 0.70, 0.72), rough=0.22, metal=0.88, scale=22.0, bump=0.01, uv_stretch=(1.0, 8.0, 1.0))
    make_noise_pbr("MANN_Int_Chrome", (0.78, 0.80, 0.82), (0.86, 0.88, 0.90), rough=0.10, metal=0.96, scale=18.0, bump=0.005)
    make_noise_pbr("MANN_Int_Steel_Dark", (0.045, 0.048, 0.052), (0.068, 0.072, 0.078), rough=0.38, metal=0.72, scale=12.0, bump=0.02)
    make_noise_pbr("MANN_Int_Granite", (0.14, 0.145, 0.15), (0.24, 0.25, 0.26), rough=0.22, metal=0.04, scale=24.0, bump=0.02)
    make_noise_pbr("MANN_Int_Epoxy_Lab", (0.05, 0.055, 0.06), (0.075, 0.08, 0.085), rough=0.28, metal=0.05, scale=16.0, bump=0.01)
    make_noise_pbr("MANN_Int_Porcelain", (0.88, 0.89, 0.90), (0.94, 0.95, 0.96), rough=0.12, metal=0.0, scale=8.0, bump=0.005)
    make_noise_pbr("MANN_Int_Mirror", (0.88, 0.90, 0.92), (0.94, 0.96, 0.98), rough=0.02, metal=0.98, scale=8.0, bump=0.0)
    make_noise_pbr("MANN_Int_Stall_Gray", (0.34, 0.37, 0.39), (0.39, 0.42, 0.44), rough=0.40, metal=0.15, scale=10.0, bump=0.015)
    make_noise_pbr("MANN_Int_Fabric_Olive", (0.14, 0.16, 0.12), (0.19, 0.21, 0.16), rough=0.84, metal=0.0, scale=24.0, bump=0.05)  # P07 club chairs!
    make_noise_pbr("MANN_Int_Leather_Dark", (0.05, 0.052, 0.056), (0.08, 0.084, 0.09), rough=0.44, metal=0.0, scale=18.0, bump=0.03)
    make_noise_pbr("MANN_Int_Seat_White", (0.80, 0.81, 0.80), (0.86, 0.87, 0.86), rough=0.38, metal=0.0, scale=16.0, bump=0.02)  # P07 white barstools!
    make_noise_pbr("MANN_Int_Foliage", (0.028, 0.105, 0.026), (0.058, 0.165, 0.042), rough=0.58, metal=0.0, scale=18.0, bump=0.04)  # P07/P08 potted plants!
    make_noise_pbr("MANN_Int_Gold_Accent", (0.58, 0.45, 0.22), (0.68, 0.54, 0.28), rough=0.28, metal=0.82, scale=12.0, bump=0.01)
    # Brushed Stainless Perforated Wire-Mesh Balustrade Infill (P05, P06, P07 — crisp grid with real transparency!)
    m_wm, nt_wm, bsdf_wm = _new_mat("MANN_Int_Wire_Mesh")
    tc_wm = nt_wm.nodes.new("ShaderNodeTexCoord")
    bk_wm = nt_wm.nodes.new("ShaderNodeTexBrick")
    bk_wm.offset = 0.0
    bk_wm.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1.0)
    bk_wm.inputs["Color2"].default_value = (0.0, 0.0, 0.0, 1.0)
    bk_wm.inputs["Mortar"].default_value = (1.0, 1.0, 1.0, 1.0)
    bk_wm.inputs["Scale"].default_value = 26.0
    bk_wm.inputs["Mortar Size"].default_value = 0.029
    bk_wm.inputs["Brick Width"].default_value = 0.5
    bk_wm.inputs["Row Height"].default_value = 0.5
    nt_wm.links.new(tc_wm.outputs["UV"], bk_wm.inputs["Vector"])
    bsdf_wm.inputs["Base Color"].default_value = (0.66, 0.69, 0.71, 1.0)
    bsdf_wm.inputs["Metallic"].default_value = 0.82
    bsdf_wm.inputs["Roughness"].default_value = 0.26
    # Map grid factor -> alpha (0.18 open cells where Fac=0, 0.94 metal wire bars where Fac=1)
    mr_wm = nt_wm.nodes.new("ShaderNodeMapRange")
    mr_wm.inputs["From Min"].default_value = 0.0
    mr_wm.inputs["From Max"].default_value = 1.0
    mr_wm.inputs["To Min"].default_value = 0.015
    mr_wm.inputs["To Max"].default_value = 0.94
    nt_wm.links.new(bk_wm.outputs["Fac"], mr_wm.inputs["Value"])
    nt_wm.links.new(mr_wm.outputs["Result"], bsdf_wm.inputs["Alpha"])
    M["MANN_Int_Wire_Mesh"] = m_wm

    # Emissive Luminaires & P05 Slate-Wall Sculptural LED Light Bars (Cyan / Amber-Orange / Emerald!)
    make_emissive("MANN_Luminaire", (1.0, 0.97, 0.91), strength=4.2)
    make_emissive("MANN_LED_Cyan", (0.005, 0.26, 0.78), strength=2.1)
    make_emissive("MANN_LED_Amber", (0.95, 0.22, 0.006), strength=2.2)
    make_emissive("MANN_LED_Emerald", (0.008, 0.66, 0.19), strength=2.0)
    make_emissive("MANN_LED_Green", (0.15, 0.95, 0.35), strength=4.5)

    # Packed RGBA Image Materials
    make_image_mat("Tex_F2_Geo_Carpet", T["F2_Geo_Carpet"], rough=0.88, emit=0.0, scale=(0.22, 0.22, 1.0))
    make_image_mat("Tex_F1_Blue_Carpet", T["F1_Blue_Carpet"], rough=0.86, emit=0.0, scale=(2.20, 2.20, 1.0))
    make_image_mat("Tex_Lobby_Plaque", T["Lobby_Plaque"], rough=0.28, emit=0.0)
    make_image_mat("Tex_PARI_Screen", T["PARI_Screen"], rough=0.22, emit=1.6)
    make_image_mat("Tex_Telemetry_Screen", T["Telemetry_Screen"], rough=0.24, emit=1.4)
    make_image_mat("Tex_Whiteboard", T["Whiteboard"], rough=0.14, emit=0.0)
    make_image_mat("Tex_Exit_Sign", T["Exit_Sign"], rough=0.25, emit=2.8)
    make_image_mat("Tex_Elev_Directory", T["Elev_Directory"], rough=0.28, emit=0.0)

    return M


# ==============================================================================
# 3. ARCHITECTURAL EXTERIOR HELPERS (P01..P04, A01, D2..D4, GIS FID 635)
# ==============================================================================
def edge_frame(p0: tuple[float, float], p1: tuple[float, float]):
    """Return (length, tx, ty, nx_out, ny_out) for clockwise GIS perimeter edge p0 -> p1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    tx, ty = dx / ln, dy / ln
    # Clockwise polygon -> outward normal is (-ty, +tx)
    return ln, tx, ty, -ty, tx


def lerp2(p0: tuple[float, float], p1: tuple[float, float], t: float) -> tuple[float, float]:
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def add_curtain_wall(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                     p0: tuple[float, float], p1: tuple[float, float],
                     z_base: float, z_top: float, n_cols: int, two_story: bool,
                     door_cols: set[int] | None = None, has_plinth: bool = True,
                     fascia_h: float = 0.72, end_inset: float = 0.045):
    """Build a crisp clear-anodized silver aluminum + green-tinted vision glazing curtain wall.
    Features: 0.86m buff limestone plinth (omitted under door_cols), silver mullions, translucent
    MANN_Glass_Vision panes, silver inter-story spandrel (if 2-st), deep-teal top spandrel,
    and brushed-silver parapet fascia."""
    door_cols = door_cols or set()
    ln, tx, ty, nx, ny = edge_frame(p0, p1)
    u0, u1 = end_inset, ln - end_inset
    span = u1 - u0
    if span < 0.2:
        return
    cw = span / n_cols
    mull_w = 0.072
    mull_d = 0.18
    glass_d = 0.026
    glass_in = 0.075  # recessed behind front of silver mullions!

    def pt_at(u: float) -> tuple[float, float]:
        return (p0[0] + tx * u, p0[1] + ty * u)

    z_fascia0 = z_top - fascia_h
    z_spandrel_top = z_fascia0 - 0.01
    z_spandrel_bot = z_fascia0 - (0.72 if two_story else 0.76)

    # 1. Brushed-silver parapet fascia band & top coping cap
    mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), 0.34, z_fascia0, z_top, M["MANN_Metal_Panel"], uv_scale=0.35, d_out=0.012)
    mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), 0.38, z_top - 0.07, z_top + 0.02, M["MANN_Alum_Silver"], uv_scale=0.5, d_out=0.028)

    # 2. Continuous horizontal silver aluminum sill, mid-transom, inter-story & head rails
    # Inter-story spandrel (2-story only: Z=4.16..4.86 hides F2 slab edge cleanly!)
    if two_story:
        z_mid0, z_mid1 = 4.14, 4.88
        mb.add_edge_wall(pt_at(u0 + 0.005), pt_at(u1 - 0.005), (nx, ny), 0.14, z_mid0, z_mid1,
                         M["MANN_Metal_Panel"], uv_scale=0.4, d_out=-0.03)
        h_rails = [z_mid0 - 0.04, z_mid1 + 0.04, 2.38, 6.95, z_spandrel_bot, z_spandrel_top - 0.04]
    else:
        h_rails = [2.38, z_spandrel_bot, z_spandrel_top - 0.04]

    # Plinth sill rail across non-door columns + door threshold across door columns
    for i in range(n_cols):
        ca = u0 + i * cw
        cb = u0 + (i + 1) * cw
        is_door = i in door_cols
        col_z0 = Z_F1 if is_door else (Z_PLINTH if has_plinth else z_base)
        # Limestone plinth (omitted on door cols!)
        if has_plinth and not is_door and z_base < Z_PLINTH - 0.05:
            mb.add_edge_wall(pt_at(ca + 0.002), pt_at(cb - 0.002), (nx, ny), 0.28, z_base, Z_PLINTH,
                             M["MANN_Limestone_Plinth"], uv_scale=0.45, d_out=0.022)
            # Silver sill mullion sitting cleanly atop plinth (recessed 12 mm from vertical mullions -> 0 SAT!)
            mb.add_edge_wall(pt_at(ca + mull_w * 0.52), pt_at(cb - mull_w * 0.52), (nx, ny), mull_d - 0.024,
                             Z_PLINTH + 0.008, Z_PLINTH + 0.075, M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.012)
        elif is_door:
            # Grounded silver door threshold + glazed aluminum entry door leaf (0.08..2.36 m)
            mb.add_edge_wall(pt_at(ca + 0.004), pt_at(cb - 0.004), (nx, ny), 0.24, max(0.0, z_base), Z_F1 + 0.015,
                             M["MANN_Alum_Silver"], uv_scale=0.5, d_out=0.005)
            # Door bottom kick-rail (0.24m), stiles & glass + brushed silver push-bar!
            da, db = ca + mull_w * 0.55, cb - mull_w * 0.55
            mb.add_edge_wall(pt_at(da), pt_at(db), (nx, ny), 0.06, Z_F1 + 0.015, Z_F1 + 0.26,
                             M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.04)
            mb.add_edge_wall(pt_at(da), pt_at(da + 0.085), (nx, ny), 0.06, Z_F1 + 0.26, 2.34,
                             M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.04)
            mb.add_edge_wall(pt_at(db - 0.085), pt_at(db), (nx, ny), 0.06, Z_F1 + 0.26, 2.34,
                             M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.04)
            mb.add_edge_wall(pt_at(da + 0.085), pt_at(db - 0.085), (nx, ny), 0.06, 2.24, 2.34,
                             M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.04)
            mb.add_edge_wall(pt_at(da + 0.088), pt_at(db - 0.088), (nx, ny), 0.022, Z_F1 + 0.265, 2.235,
                             M["MANN_Glass_Vision"], uv_scale=0.5, d_out=-0.06)
            # Exterior & interior horizontal silver push-bars (embedded 22 mm into door stiles -> 0 SAT & 0 float!)
            mb.add_edge_wall(pt_at(da + 0.05), pt_at(db - 0.05), (nx, ny), 0.056, 1.02, 1.07,
                             M["MANN_Int_Chrome"], uv_scale=0.5, d_out=-0.006)
            mb.add_edge_wall(pt_at(da + 0.05), pt_at(db - 0.05), (nx, ny), 0.056, 1.02, 1.07,
                             M["MANN_Int_Chrome"], uv_scale=0.5, d_out=-0.080)

        # Horizontal rails inside column cell (recessed 12 mm from vertical mullion front/back faces -> crisp relief & 0 SAT!)
        ga, gb = ca + mull_w * 0.52, cb - mull_w * 0.52
        for hz in h_rails:
            if hz > col_z0 + 0.08 and hz < z_fascia0 - 0.02:
                mb.add_edge_wall(pt_at(ga), pt_at(gb), (nx, ny), mull_d - 0.024, hz - 0.036, hz + 0.036,
                                 M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.012)

        # Vision glass panes per tier (NEVER drop below col_z0 on upper-level curtain walls!)
        if two_story:
            v_spans = []
            if not is_door:
                v_spans.append((col_z0 + 0.078, 2.342))
            v_spans.append((2.418, 4.098))
            v_spans.append((4.922, 6.912))
            v_spans.append((6.988, z_spandrel_bot - 0.038))
        else:
            v_spans = []
            if col_z0 < 2.20:
                if not is_door:
                    v_spans.append((col_z0 + 0.078, 2.342))
                v_spans.append((2.418, z_spandrel_bot - 0.038))
            else:
                # Upper-level 1-story curtain wall (e.g. F2 South stepback above South TPO roof!)
                v_spans.append((col_z0 + 0.078, z_spandrel_bot - 0.038))

        for vz0, vz1 in v_spans:
            if vz1 - vz0 > 0.08:
                mb.add_edge_wall(pt_at(ga + 0.004), pt_at(gb - 0.004), (nx, ny), glass_d, vz0, vz1,
                                 M["MANN_Glass_Vision"], uv_scale=0.35, d_out=-glass_in)

        # Deep teal opaque upper spandrel glass band
        if z_spandrel_top - 0.042 > z_spandrel_bot + 0.042:
            mb.add_edge_wall(pt_at(ga + 0.004), pt_at(gb - 0.004), (nx, ny), 0.042,
                             z_spandrel_bot + 0.038, z_spandrel_top - 0.042,
                             M["MANN_Glass_Spandrel"], uv_scale=0.35, d_out=-0.06)

    # 3. Continuous vertical clear-anodized silver aluminum mullions
    for i in range(n_cols + 1):
        uc = u0 + i * cw
        ma = max(u0, uc - mull_w * 0.5)
        mb_u = min(u1, uc + mull_w * 0.5)
        z_m0 = max(z_base, Z_F1 if (i in door_cols or (i - 1) in door_cols) else (Z_PLINTH if has_plinth else z_base))
        mb.add_edge_wall(pt_at(ma), pt_at(mb_u), (nx, ny), mull_d, z_m0, z_fascia0,
                         M["MANN_Alum_Silver"], uv_scale=0.5, d_out=0.0)


def add_brick_wall_with_window(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                               p0: tuple[float, float], p1: tuple[float, float],
                               z_base: float, z_top: float,
                               win_u0: float | None, win_u1: float | None,
                               win_z0: float, win_z1: float,
                               w_cols: int = 4, w_rows: int = 3,
                               has_plinth: bool = True, has_fascia: bool = True,
                               fascia_h: float = 0.72, wall_thick: float = 0.34,
                               end_inset: float = 0.006, interior_liner: bool = True,
                               body_mat: bpy.types.Material | None = None):
    """Build a crisp warm red-brick wall with buff limestone plinth, recessed multi-lite
    clear-anodized silver aluminum window, limestone sill, and sealed interior white drywall liner."""
    ln, tx, ty, nx, ny = edge_frame(p0, p1)
    u0, u1 = end_inset, ln - end_inset
    if u1 - u0 < 0.15:
        return

    def pt_at(u: float) -> tuple[float, float]:
        return (p0[0] + tx * u, p0[1] + ty * u)

    z_brick0 = Z_PLINTH if (has_plinth and z_base < Z_PLINTH) else z_base
    z_brick1 = (z_top - fascia_h) if has_fascia else z_top

    # 1. Buff Indiana limestone plinth + proud water-table cap
    if has_plinth and z_base < Z_PLINTH:
        mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), wall_thick + 0.02, z_base, Z_PLINTH - 0.05,
                         M["MANN_Limestone_Plinth"], uv_scale=0.45, d_out=0.020)
        mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), wall_thick + 0.035, Z_PLINTH - 0.05, Z_PLINTH,
                         M["MANN_Limestone_Plinth"], uv_scale=0.45, d_out=0.032)

    # 2. Top brushed-silver parapet fascia & coping
    if has_fascia:
        mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), wall_thick + 0.02, z_brick1, z_top,
                         M["MANN_Metal_Panel"], uv_scale=0.35, d_out=0.012)
        mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), wall_thick + 0.05, z_top - 0.07, z_top + 0.02,
                         M["MANN_Alum_Silver"], uv_scale=0.5, d_out=0.028)

    # 3. Solid wall body (red brick on East/North, silver metal panel on West recessed cheeks!)
    bm_wall = body_mat or M["MANN_Brick_Red"]
    if win_u0 is None or win_u1 is None:
        mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), wall_thick, z_brick0, z_brick1,
                         bm_wall, uv_scale=0.5, d_out=0.0)
        if interior_liner:
            mb.add_edge_wall(pt_at(u0 + 0.02), pt_at(u1 - 0.02), (nx, ny), 0.028, max(Z_F1, z_base), min(z_brick1 - 0.04, z_top - 0.12),
                             M["MANN_Int_Plaster"], uv_scale=0.4, d_out=-(wall_thick + 0.004))
    else:
        wu0 = max(u0 + 0.15, win_u0)
        wu1 = min(u1 - 0.15, win_u1)
        # Left brick pier
        mb.add_edge_wall(pt_at(u0), pt_at(wu0), (nx, ny), wall_thick, z_brick0, z_brick1, M["MANN_Brick_Red"], uv_scale=0.5)
        # Right brick pier
        mb.add_edge_wall(pt_at(wu1), pt_at(u1), (nx, ny), wall_thick, z_brick0, z_brick1, M["MANN_Brick_Red"], uv_scale=0.5)
        # Apron brick below window + limestone sill
        mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), wall_thick, z_brick0, win_z0 - 0.07, M["MANN_Brick_Red"], uv_scale=0.5)
        mb.add_edge_wall(pt_at(wu0 - 0.04), pt_at(wu1 + 0.04), (nx, ny), wall_thick + 0.03, win_z0 - 0.07, win_z0,
                         M["MANN_Limestone_Plinth"], uv_scale=0.5, d_out=0.028)
        # Header brick above window + recessed steel lintel angle
        mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), wall_thick, win_z1, z_brick1, M["MANN_Brick_Red"], uv_scale=0.5)
        mb.add_edge_wall(pt_at(wu0 - 0.02), pt_at(wu1 + 0.02), (nx, ny), 0.14, win_z1 - 0.02, win_z1 + 0.02,
                         M["MANN_Alum_Silver"], uv_scale=0.5, d_out=-0.02)

        # Interior painted drywall liner (around piers, apron & header — ZERO brick visible indoors!)
        if interior_liner:
            z_li0 = max(Z_F1, z_base)
            z_li1 = min(z_brick1 - 0.04, z_top - 0.12)
            d_li = -(wall_thick + 0.004)
            mb.add_edge_wall(pt_at(u0 + 0.02), pt_at(wu0), (nx, ny), 0.026, z_li0, z_li1, M["MANN_Int_Plaster"], 0.4, d_out=d_li)
            mb.add_edge_wall(pt_at(wu1), pt_at(u1 - 0.02), (nx, ny), 0.026, z_li0, z_li1, M["MANN_Int_Plaster"], 0.4, d_out=d_li)
            mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), 0.026, z_li0, win_z0, M["MANN_Int_Plaster"], 0.4, d_out=d_li)
            mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), 0.026, win_z1, z_li1, M["MANN_Int_Plaster"], 0.4, d_out=d_li)
            # Crisp interior painted windowsill stool + jamb & head reveal liners (0 raw brick indoors!)
            mb.add_edge_wall(pt_at(wu0 - 0.02), pt_at(wu1 + 0.02), (nx, ny), 0.16, win_z0 - 0.028, win_z0 + 0.005,
                             M["MANN_Int_Plaster"], 0.4, d_out=-(wall_thick - 0.13))
            mb.add_edge_wall(pt_at(wu0 - 0.02), pt_at(wu1 + 0.02), (nx, ny), 0.16, win_z1 - 0.005, win_z1 + 0.028,
                             M["MANN_Int_Plaster"], 0.4, d_out=-(wall_thick - 0.13))
            mb.add_edge_wall(pt_at(wu0 - 0.02), pt_at(wu0 + 0.012), (nx, ny), 0.16, win_z0, win_z1,
                             M["MANN_Int_Plaster"], 0.4, d_out=-(wall_thick - 0.13))
            mb.add_edge_wall(pt_at(wu1 - 0.012), pt_at(wu1 + 0.02), (nx, ny), 0.16, win_z0, win_z1,
                             M["MANN_Int_Plaster"], 0.4, d_out=-(wall_thick - 0.13))

        # Recessed silver aluminum window frame + mullions + green-tinted vision panes (0.12m reveal!)
        mw = 0.056
        md = 0.11
        wd_out = -0.115
        w_span = wu1 - wu0
        h_span = win_z1 - win_z0
        cw = w_span / w_cols
        rh = h_span / w_rows
        # Perimeter frame
        mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), md, win_z0, win_z0 + mw, M["MANN_Alum_Silver"], 0.5, d_out=wd_out)
        mb.add_edge_wall(pt_at(wu0), pt_at(wu1), (nx, ny), md, win_z1 - mw, win_z1, M["MANN_Alum_Silver"], 0.5, d_out=wd_out)
        for ic in range(w_cols + 1):
            uc = wu0 + ic * cw
            a = max(wu0, uc - mw * 0.5)
            b = min(wu1, uc + mw * 0.5)
            mb.add_edge_wall(pt_at(a), pt_at(b), (nx, ny), md, win_z0 + mw, win_z1 - mw, M["MANN_Alum_Silver"], 0.5, d_out=wd_out)
        for ir in range(1, w_rows):
            rz = win_z0 + ir * rh
            for ic in range(w_cols):
                ga = wu0 + ic * cw + mw * 0.52
                gb = wu0 + (ic + 1) * cw - mw * 0.52
                mb.add_edge_wall(pt_at(ga), pt_at(gb), (nx, ny), md, rz - mw * 0.45, rz + mw * 0.45, M["MANN_Alum_Silver"], 0.5, d_out=wd_out)
        # Vision glazing panes inside every grid cell
        for ic in range(w_cols):
            ga = wu0 + ic * cw + mw * 0.54
            gb = wu0 + (ic + 1) * cw - mw * 0.54
            for ir in range(w_rows):
                za = win_z0 + (mw if ir == 0 else ir * rh + mw * 0.48)
                zb = win_z0 + (h_span - mw if ir == w_rows - 1 else (ir + 1) * rh - mw * 0.48)
                if zb - za > 0.05:
                    mb.add_edge_wall(pt_at(ga), pt_at(gb), (nx, ny), 0.024, za, zb,
                                     M["MANN_Glass_Vision"], 0.4, d_out=wd_out - 0.042)


def add_metal_panel_bay(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                        p0: tuple[float, float], p1: tuple[float, float],
                        z_base: float, z_top: float, cols: int = 5, rows: int = 4,
                        service_door_col: int | None = None, end_inset: float = 0.008):
    """Build West W3 / W5 2-story 5x4 blank silver-grey composite metal panel bay over 0.86m limestone plinth (P02/P03)."""
    ln, tx, ty, nx, ny = edge_frame(p0, p1)
    u0, u1 = end_inset, ln - end_inset
    span = u1 - u0
    cw = span / cols

    def pt_at(u: float) -> tuple[float, float]:
        return (p0[0] + tx * u, p0[1] + ty * u)

    # Dark reveal joint substrate wall (inset 0.032 m from outer panel plane!)
    mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), 0.30, Z_PLINTH, z_top - 0.05,
                     M["MANN_Metal_Reveal"], uv_scale=0.4, d_out=-0.032)
    # Interior painted drywall liner
    mb.add_edge_wall(pt_at(u0 + 0.02), pt_at(u1 - 0.02), (nx, ny), 0.026, Z_F1, z_top - 0.58,
                     M["MANN_Int_Plaster"], uv_scale=0.4, d_out=-0.336)
    # Brushed-silver coping cap
    mb.add_edge_wall(pt_at(u0), pt_at(u1), (nx, ny), 0.38, z_top - 0.07, z_top + 0.02,
                     M["MANN_Alum_Silver"], uv_scale=0.5, d_out=0.026)

    # Plinth (omitted across service_door_col)
    for ic in range(cols):
        ca, cb = u0 + ic * cw, u0 + (ic + 1) * cw
        if ic == service_door_col:
            # Grounded concrete threshold + flush silver service door (P02 W3 Col 1!)
            mb.add_edge_wall(pt_at(ca + 0.05), pt_at(cb - 0.05), (nx, ny), 0.36, 0.0, Z_F1,
                             M["MANN_Concrete"], 0.5, d_out=0.04)
            da, db = ca + 0.45, ca + 1.55
            mb.add_edge_wall(pt_at(ca), pt_at(da), (nx, ny), 0.33, 0.0, Z_PLINTH, M["MANN_Limestone_Plinth"], 0.45, d_out=0.02)
            mb.add_edge_wall(pt_at(db), pt_at(cb), (nx, ny), 0.33, 0.0, Z_PLINTH, M["MANN_Limestone_Plinth"], 0.45, d_out=0.02)
            mb.add_edge_wall(pt_at(da), pt_at(db), (nx, ny), 0.14, Z_F1, 2.28, M["MANN_Alum_Silver"], 0.5, d_out=-0.02)
            mb.add_edge_wall(pt_at(da + 0.08), pt_at(db - 0.08), (nx, ny), 0.05, Z_F1 + 0.02, 2.20,
                             M["MANN_Metal_Panel"], 0.4, d_out=-0.005)
            # Lever handle grounded on door face
            mb.add_edge_wall(pt_at(db - 0.24), pt_at(db - 0.11), (nx, ny), 0.05, 1.00, 1.035,
                             M["MANN_Int_Chrome"], 0.5, d_out=0.03)
        else:
            mb.add_edge_wall(pt_at(ca), pt_at(cb), (nx, ny), 0.34, 0.0, Z_PLINTH,
                             M["MANN_Limestone_Plinth"], 0.45, d_out=0.02)

    # Crisp 5x4 composite metal rainscreen panels with 24 mm dark vertical/horizontal reveal joints!
    z_p0 = Z_PLINTH + 0.02
    z_p1 = z_top - 0.09
    rh = (z_p1 - z_p0) / rows
    gap = 0.014
    for ic in range(cols):
        ca = u0 + ic * cw + gap
        cb = u0 + (ic + 1) * cw - gap
        for ir in range(rows):
            za = z_p0 + ir * rh + gap
            zb = z_p0 + (ir + 1) * rh - gap
            if ic == service_door_col and ir == 0:
                # Split bottom panel cleanly above service door head (2.28m)
                if zb > 2.30:
                    mb.add_edge_wall(pt_at(ca), pt_at(cb), (nx, ny), 0.030, 2.30, zb,
                                     M["MANN_Metal_Panel"], uv_scale=0.35, d_out=0.0)
                continue
            mb.add_edge_wall(pt_at(ca), pt_at(cb), (nx, ny), 0.030, za, zb,
                             M["MANN_Metal_Panel"], uv_scale=0.35, d_out=0.0)


def build_exterior(V: list[tuple[float, float]], M: dict[str, bpy.types.Material],
                   coll: bpy.types.Collection, root: bpy.types.Object) -> list[bpy.types.Object]:
    mb_shell = MeshBuilder("Mann_Ext_Shell")
    mb_glass = MeshBuilder("Mann_Ext_CurtainWall_Glass")
    mb_roof = MeshBuilder("Mann_Ext_Roof_Rotunda_Clerestory")

    # ------------------------------------------------------------------
    # A. GROUND FLOOR STRUCTURAL SLAB (exact 40-vertex GIS polygon, inset cleanly)
    # ------------------------------------------------------------------
    # Build ground structural slab cleanly from exact GIS vertices (Z=0.00..0.08m)
    mb_shell.add_prism_3d([(x, y, 0.0) for x, y in V], [(x, y, Z_F1) for x, y in V], M["MANN_Concrete"], uv_scale=0.25)

    # ------------------------------------------------------------------
    # B. EAST 1-STORY RED-BRICK WINGS & COURTYARD NOTCHES (V37..V11)
    # ------------------------------------------------------------------
    # 1. NE 1-story wing: North face V37->V38 (6x3 ribbon window) + East face V38->V39 (4x3 window)
    add_brick_wall_with_window(mb_shell, M, V[37], V[38], 0.0, Z_P1, 2.10, 9.85, Z_PLINTH + 0.045, 3.68, w_cols=6, w_rows=3)
    add_brick_wall_with_window(mb_shell, M, V[38], V[39], 0.0, Z_P1, 2.65, 8.75, 1.40, 3.60, w_cols=4, w_rows=3)
    # Notch 1 (V39->V00->V01->V02, 1.52m shallow slot)
    add_brick_wall_with_window(mb_shell, M, V[39], V[0], 0.0, Z_P1, None, None, 0, 0)
    add_curtain_wall(mb_glass, M, V[0], V[1], 0.0, Z_P1, n_cols=2, two_story=False)
    add_brick_wall_with_window(mb_shell, M, V[1], V[2], 0.0, Z_P1, None, None, 0, 0)

    # NE White 2-Rail Painted-Steel Terrace Guardrail along V37->V38 & V38->V39 (P01!)
    for pa, pb in ((V[37], V[38]), (V[38], V[39])):
        ln, tx, ty, nx, ny = edge_frame(pa, pb)
        # Inset 0.14 m from outer coping edge, grounded solidly into top of parapet (Z=5.86..6.54 m)
        p_a = (pa[0] + tx * 0.25 - nx * 0.14, pa[1] + ty * 0.25 - ny * 0.14)
        p_b = (pb[0] - tx * 0.25 - nx * 0.14, pb[1] - ty * 0.25 - ny * 0.14)
        n_posts = max(4, int(ln / 1.8) + 1)
        for k in range(n_posts):
            pk = lerp2(p_a, p_b, k / (n_posts - 1))
            mb_roof.add_cylinder(pk[0], pk[1], Z_P1 - 0.04, Z_P1 + 0.64, 0.022, 0.022, 10, M["MANN_White_Steel"])
        for rz in (Z_P1 + 0.30, Z_P1 + 0.62):
            mb_roof.add_horiz_cyl((p_a[0], p_a[1], rz), (p_b[0], p_b[1], rz), 0.020, 10, M["MANN_White_Steel"])

    # 2. East Mid-N 1-story wing (V02->V03, 12.19m red brick + 4x3 recessed window)
    add_brick_wall_with_window(mb_shell, M, V[2], V[3], 0.0, Z_P1, 3.05, 9.15, 1.40, 3.60, w_cols=4, w_rows=3)
    # Courtyard Notch 2 (V03->V04->V05->V06): 1-st brick cheeks + 2-story 2-col CW back wall V04->V05!
    add_brick_wall_with_window(mb_shell, M, V[3], V[4], 0.0, Z_P1, None, None, 0, 0)
    add_curtain_wall(mb_glass, M, V[4], V[5], 0.0, Z_P2, n_cols=2, two_story=True)
    add_brick_wall_with_window(mb_shell, M, V[5], V[6], 0.0, Z_P1, None, None, 0, 0)

    # 3. East Mid-S 1-story wing (V06->V07, 12.19m red brick + 4x3 recessed window)
    add_brick_wall_with_window(mb_shell, M, V[6], V[7], 0.0, Z_P1, 3.05, 9.15, 1.40, 3.60, w_cols=4, w_rows=3)
    # Courtyard Notch 3 (V07->V08->V09->V10): 1-st brick cheeks + 2-story 2-col CW back wall V08->V09!
    add_brick_wall_with_window(mb_shell, M, V[7], V[8], 0.0, Z_P1, None, None, 0, 0)
    add_curtain_wall(mb_glass, M, V[8], V[9], 0.0, Z_P2, n_cols=2, two_story=True)
    add_brick_wall_with_window(mb_shell, M, V[9], V[10], 0.0, Z_P1, None, None, 0, 0)

    # 4. SE 1-story wing (V10->V11, 13.22m): North 3.35m brick shoulder + 6-col 1-st CW wrapping SE corner (P01/A01!)
    p_se_split = lerp2(V[10], V[11], 3.35 / math.dist(V[10], V[11]))
    add_brick_wall_with_window(mb_shell, M, V[10], p_se_split, 0.0, Z_P1, None, None, 0, 0)
    add_curtain_wall(mb_glass, M, p_se_split, V[11], 0.0, Z_P1, n_cols=6, two_story=False)

    # ------------------------------------------------------------------
    # C. SOUTH 1-STORY CURTAIN-WALL PAVILION (V11->V19->V20, 18 COLS, ZERO CANOPY!)
    # ------------------------------------------------------------------
    # Straight South 14-col CW (V11 -> V19, 20.89m)
    add_curtain_wall(mb_glass, M, V[11], V[19], 0.0, Z_P1, n_cols=14, two_story=False)
    # Angled SSW 4-col CW (V19 -> V20, 5.51m) containing MANN-8 South ADA doors at cols 1..2!
    add_curtain_wall(mb_glass, M, V[19], V[20], 0.0, Z_P1, n_cols=4, two_story=False, door_cols={1, 2})
    # Grounded South MANN-8 concrete entry apron flush at grade (Z=0.00..0.06m)
    ln_s, tx_s, ty_s, nx_s, ny_s = edge_frame(V[19], V[20])
    mb_shell.add_edge_wall(lerp2(V[19], V[20], 0.18), lerp2(V[19], V[20], 0.82), (nx_s, ny_s),
                           1.45, 0.0, 0.065, M["MANN_Concrete"], uv_scale=0.4, d_out=1.40)

    # ------------------------------------------------------------------
    # D. WEST 2-STORY 7-MODULE SAWTOOTH ELEVATION (V20..V33, 6.9 DEG SPLAY — P02, P03, P04)
    # ------------------------------------------------------------------
    # W7 (V20->V21, 12.15m): South 4 cols 1-story (+5.89m), North 4 cols 2-story (+10.00m)!
    p_w7_mid = lerp2(V[20], V[21], 0.50)
    add_curtain_wall(mb_glass, M, V[20], p_w7_mid, 0.0, Z_P1, n_cols=4, two_story=False)
    add_curtain_wall(mb_glass, M, p_w7_mid, V[21], 0.0, Z_P2, n_cols=4, two_story=True)

    # F2 Step-back South Glazed Cheek rising above South 1-story white TPO roof along Y = -511.93! (P03, A01)
    p_f2s_w = (p_w7_mid[0] + 0.08, p_w7_mid[1])
    p_f2s_e = (-750.92, p_w7_mid[1])
    # Clockwise interior -> outward South normal requires going East -> West (p_f2s_e -> p_f2s_w)!
    add_curtain_wall(mb_glass, M, p_f2s_e, p_f2s_w, Z_R1_S - 0.05, Z_P2, n_cols=10, two_story=False,
                     has_plinth=False, fascia_h=0.54)

    # W6 Recessed Door/Stair Slot (V21->V22->V23->V24) — SILVER METAL CHEEKS (P02/P03!) + concrete steps & stainless handrails
    add_brick_wall_with_window(mb_shell, M, V[21], V[22], 0.0, Z_P2, None, None, 0, 0, has_plinth=True, has_fascia=True, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])
    add_curtain_wall(mb_glass, M, V[22], V[23], 0.0, Z_P2, n_cols=2, two_story=True, door_cols={0})
    add_brick_wall_with_window(mb_shell, M, V[23], V[24], 0.0, Z_P2, None, None, 0, 0, has_plinth=True, has_fascia=True, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])
    # W6 concrete landing steps & brushed-stainless pipe handrails
    ln6, t6x, t6y, n6x, n6y = edge_frame(V[22], V[23])
    for step_i, (d_step, z_step) in enumerate(((1.25, 0.08), (0.85, 0.05))):
        mb_shell.add_edge_wall(lerp2(V[22], V[23], 0.05), lerp2(V[22], V[23], 0.95), (n6x, n6y),
                               d_step, 0.0, z_step, M["MANN_Concrete"], 0.4, d_out=d_step - 0.02)
    for frac in (0.12, 0.88):
        p_in = lerp2(V[22], V[23], frac)
        p_out = (p_in[0] + n6x * 1.15, p_in[1] + n6y * 1.15)
        mb_shell.add_cylinder(p_in[0] + n6x * 0.12, p_in[1] + n6y * 0.12, 0.05, 0.96, 0.02, 0.02, 10, M["MANN_Int_Stainless"])
        mb_shell.add_cylinder(p_out[0], p_out[1], 0.0, 0.94, 0.02, 0.02, 10, M["MANN_Int_Stainless"])
        mb_shell.add_horiz_cyl((p_in[0] + n6x * 0.12, p_in[1] + n6y * 0.12, 0.95),
                               (p_out[0], p_out[1], 0.93), 0.02, 10, M["MANN_Int_Stainless"])

    # W5 Blank 5x4 Silver Metal Panel Bay (V24->V25, 12.19m)
    add_metal_panel_bay(mb_shell, M, V[24], V[25], 0.0, Z_P2, cols=5, rows=4, service_door_col=None)

    # W4 Recessed 2-Col Window Slot (V25->V26->V27->V28) — SILVER METAL CHEEKS (P02/P03!)
    add_brick_wall_with_window(mb_shell, M, V[25], V[26], 0.0, Z_P2, None, None, 0, 0, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])
    add_curtain_wall(mb_glass, M, V[26], V[27], 0.0, Z_P2, n_cols=2, two_story=True)
    add_brick_wall_with_window(mb_shell, M, V[27], V[28], 0.0, Z_P2, None, None, 0, 0, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])

    # W3 Silver 5x4 Metal Panel Bay w/ Col-1 Flush Silver Service Door (V28->V29, P02!)
    add_metal_panel_bay(mb_shell, M, V[28], V[29], 0.0, Z_P2, cols=5, rows=4, service_door_col=0)

    # W2 Recessed Entry Door Slot (V29->V30->V31->V32, P02, P04!) — SILVER METAL CHEEKS!
    add_brick_wall_with_window(mb_shell, M, V[29], V[30], 0.0, Z_P2, None, None, 0, 0, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])
    add_curtain_wall(mb_glass, M, V[30], V[31], 0.0, Z_P2, n_cols=2, two_story=True, door_cols={0, 1})
    add_brick_wall_with_window(mb_shell, M, V[31], V[32], 0.0, Z_P2, None, None, 0, 0, fascia_h=0.54, body_mat=M["MANN_Metal_Panel"])

    # W1 2-Story 8-Col NW Curtain Wall (V32->V33, 12.15m, exposing NW Atrium Stair!)
    add_curtain_wall(mb_glass, M, V[32], V[33], 0.0, Z_P2, n_cols=8, two_story=True)

    # ------------------------------------------------------------------
    # E. NORTH 2-STORY CURTAIN WALL, POST-2007 CHARCOAL CANOPY & RED-BRICK TOWER (V33..V37)
    # ------------------------------------------------------------------
    # V33->V34 (14.30m): 7-bay 2-story CW with MANN-6 double doors in East bays (cols 5, 6)
    add_curtain_wall(mb_glass, M, V[33], V[34], 0.0, Z_P2, n_cols=7, two_story=True, door_cols={5, 6})
    # Return step V34->V35 (0.305m) + North Solid Windowless Brick Tower V35->V36 (7.45m, +10.08m!)
    add_brick_wall_with_window(mb_shell, M, V[34], V[35], 0.0, Z_P2 + 0.08, None, None, 0, 0, has_fascia=False)
    add_brick_wall_with_window(mb_shell, M, V[35], V[36], 0.0, Z_P2 + 0.08, None, None, 0, 0, has_fascia=False)
    # Brushed-silver coping atop North brick tower (Z=9.92..10.10m, P01, P04!)
    mb_shell.add_edge_wall(V[35], V[36], edge_frame(V[35], V[36])[3:], 0.40, Z_P2 - 0.04, Z_P2 + 0.10,
                           M["MANN_Alum_Silver"], 0.5, d_out=0.026)

    # V36->V37 (East cheek of North Tower, 3.07m): Solid brick at F1 + F2 4-lite ribbon window! (P01)
    add_brick_wall_with_window(mb_shell, M, V[36], V[37], 0.0, Z_P2 + 0.08, 0.35, 2.72, 5.95, 7.95,
                               w_cols=4, w_rows=1, has_plinth=True, has_fascia=False)
    mb_shell.add_edge_wall(V[36], V[37], edge_frame(V[36], V[37])[3:], 0.40, Z_P2 - 0.04, Z_P2 + 0.10,
                           M["MANN_Alum_Silver"], 0.5, d_out=0.026)

    # Post-2007 Dark Charcoal-Slate North Entrance Canopy over MANN-6 (P04, A01, D2!)
    ln_n, tnx, tny, nnx, nny = edge_frame(V[33], V[34])
    # Centered over East entry bays (V34) + extending slightly along brick tower cheek
    c_p0 = lerp2(V[33], V[34], 0.68)
    c_p1 = (c_p0[0] + tnx * 5.60, c_p0[1] + tny * 5.60)
    canopy_depth = 2.40
    # Flat dark charcoal canopy roof fascia (Z=4.16..4.68m, tied directly into curtain wall transom -> grounded!)
    mb_shell.add_edge_wall(c_p0, c_p1, (nnx, nny), canopy_depth + 0.12, 4.16, 4.68,
                           M["MANN_Canopy_Dark"], uv_scale=0.35, d_out=canopy_depth)
    # Thin silver drip-edge trim around canopy crown
    mb_shell.add_edge_wall(c_p0, c_p1, (nnx, nny), canopy_depth + 0.14, 4.66, 4.72,
                           M["MANN_Alum_Silver"], uv_scale=0.5, d_out=canopy_depth + 0.015)
    # 2 Grounded square dark-charcoal painted steel front support posts (Z=0.00..4.18m) + concrete footings
    for frac in (0.14, 0.86):
        pf = lerp2(c_p0, c_p1, frac)
        px = pf[0] + nnx * (canopy_depth - 0.24)
        py = pf[1] + nny * (canopy_depth - 0.24)
        mb_shell.add_rotated_box(px, py, 0.18, 0.30, 0.30, 0.36, W_YAW, M["MANN_Concrete"])
        mb_shell.add_rotated_box(px, py, 2.22, 0.16, 0.16, 3.92, W_YAW, M["MANN_Canopy_Dark"])
    # 2 Recessed glowing canopy soffit downlights (mounted flush into canopy underside Z=4.14..4.17m)
    for frac in (0.34, 0.66):
        pf = lerp2(c_p0, c_p1, frac)
        mb_shell.add_cylinder(pf[0] + nnx * 1.15, pf[1] + nny * 1.15, 4.14, 4.17, 0.14, 0.14, 14, M["MANN_Luminaire"])
    # Grounded North entry concrete apron under canopy
    mb_shell.add_edge_wall(c_p0, c_p1, (nnx, nny), canopy_depth + 0.35, 0.0, 0.065,
                           M["MANN_Concrete"], uv_scale=0.4, d_out=canopy_depth + 0.28)

    # ------------------------------------------------------------------
    # F. 2-STORY EAST-CENTRAL SETBACK WALL (X = -750.90, Z = 4.95..10.00 m — P01!)
    # ------------------------------------------------------------------
    # Rises cleanly above East 1-story white TPO roof decks, connecting V37 South to V04, V05 to V08, V09 to Y=-511.93
    # 1. North return of East-Central F2 wall from V37 (-758.17, -460.63) East to (-750.90, -460.63)
    p_ec_nw = (-758.17, -460.63)
    p_ec_ne = (-750.89, -460.63)
    add_brick_wall_with_window(mb_shell, M, p_ec_nw, p_ec_ne, Z_R1_NE - 0.08, Z_P2,
                               1.60, 5.65, 5.95, 7.95, w_cols=4, w_rows=1, has_plinth=False, fascia_h=0.54)
    # 2. East-Central Segment 1: (-750.89, -460.63) -> V04 (-750.89, -485.78) — two 4-lite F2 ribbon windows!
    p_ec_mid1 = (-750.89, -473.60)
    add_brick_wall_with_window(mb_shell, M, p_ec_ne, p_ec_mid1, Z_R1_NE - 0.08, Z_P2,
                               2.20, 10.70, 5.95, 7.95, w_cols=6, w_rows=1, has_plinth=False, fascia_h=0.54)
    add_brick_wall_with_window(mb_shell, M, p_ec_mid1, V[4], Z_R1_E - 0.08, Z_P2,
                               2.10, 10.10, 5.95, 7.95, w_cols=6, w_rows=1, has_plinth=False, fascia_h=0.54)
    # 3. East-Central Segment 2: V05 (-750.90, -488.83) -> V08 (-750.92, -501.02) — 6-lite F2 ribbon window!
    add_brick_wall_with_window(mb_shell, M, V[5], V[8], Z_R1_E - 0.08, Z_P2,
                               2.10, 10.10, 5.95, 7.95, w_cols=6, w_rows=1, has_plinth=False, fascia_h=0.54)
    # 4. East-Central Segment 3: V09 (-750.93, -504.07) -> (-750.92, -511.93) — 4-lite F2 ribbon window!
    add_brick_wall_with_window(mb_shell, M, V[9], p_f2s_e, Z_R1_S - 0.08, Z_P2,
                               1.50, 6.30, 5.95, 7.95, w_cols=4, w_rows=1, has_plinth=False, fascia_h=0.54)

    # ------------------------------------------------------------------
    # G. WHITE TPO ROOF DECKS (1-STORY + 2-STORY W/ CLEAN DRUM & CLERESTORY CUTOUTS!)
    # ------------------------------------------------------------------
    # 1-Story White TPO Decks (cleanly inset inside exact angled parapets -> 0 protrusion & 0 SAT!)
    # NE Deck (Z=4.90..5.02) — exact angled quad matching V37->V38!
    ne_p_nw = (V[37][0] + 0.15, V[37][1] - 0.35)
    ne_p_ne = (V[38][0] - 0.35, V[38][1] - 0.35)
    mb_roof.add_prism_3d(
        [(ne_p_nw[0], -470.48, Z_R1_NE - 0.14), (ne_p_ne[0], -470.48, Z_R1_NE - 0.14),
         (ne_p_ne[0], ne_p_ne[1], Z_R1_NE - 0.14), (ne_p_nw[0], ne_p_nw[1], Z_R1_NE - 0.14)],
        [(ne_p_nw[0], -470.48, Z_R1_NE), (ne_p_ne[0], -470.48, Z_R1_NE),
         (ne_p_ne[0], ne_p_ne[1], Z_R1_NE), (ne_p_nw[0], ne_p_nw[1], Z_R1_NE)],
        M["MANN_Roof_TPO"], uv_scale=0.18
    )
    # Notch 1 deck (overlaps East-Central & Notch 1 walls cleanly -> 0 floating!)
    mb_roof.add_box(-750.95, -473.60, Z_R1_NE - 0.14, -747.85, -470.50, Z_R1_NE, M["MANN_Roof_TPO"], uv_scale=0.18)
    # East Mid-N Deck (Z=5.02..5.16)
    mb_roof.add_box(-750.85, -485.46, Z_R1_E - 0.14, -746.62, -473.92, Z_R1_E, M["MANN_Roof_TPO"], uv_scale=0.18)
    # East Mid-S Deck (Z=5.02..5.16)
    mb_roof.add_box(-750.88, -500.70, Z_R1_E - 0.14, -746.65, -489.16, Z_R1_E, M["MANN_Roof_TPO"], uv_scale=0.18)
    # South + SE 1-Story Deck (Z=5.03..5.17)
    mb_roof.add_box(-750.88, -517.00, Z_R1_S - 0.14, -746.68, -504.40, Z_R1_S, M["MANN_Roof_TPO"], uv_scale=0.18)
    mb_roof.add_prism_3d(
        [(-772.45, -517.65, Z_R1_S - 0.14), (-767.25, -517.02, Z_R1_S - 0.14),
         (-750.90, -517.02, Z_R1_S - 0.14), (-750.90, -511.96, Z_R1_S - 0.14),
         (-773.25, -511.96, Z_R1_S - 0.14)],
        [(-772.45, -517.65, Z_R1_S), (-767.25, -517.02, Z_R1_S),
         (-750.90, -517.02, Z_R1_S), (-750.90, -511.96, Z_R1_S),
         (-773.25, -511.96, Z_R1_S)],
        M["MANN_Roof_TPO"], uv_scale=0.18
    )

    # 2-Story Main White TPO Roof Deck (Z=9.30..9.46 m), cleanly partitioned around:
    #   - Sloped Clerestory Spine: X in [west_x(y)+3.15, -760.50], Y in [-510.80, -461.10]
    #   - 14.33m Rotunda Drum:     Center (-764.48, -473.48), R = 7.163 m
    # Let's build the 2-story TPO roof in clean non-overlapping strips outside the clerestory & drum!
    # 1. East 2-story roof strip (X = -760.48 .. -751.20, split cleanly around drum arc X > -760.48!)
    # Note: Drum rightmost point is -764.48 + 7.163 = -757.317 m, for Y in [-479.8, -467.2]!
    # So East roof has:
    #   - Far-East strip X in [-757.20, -751.22], Y in [-511.65, -460.95] (completely clear of drum!)
    #   - Mid-East North of drum: X in [-760.48, -757.22], Y in [-466.50, -460.95]
    #   - Mid-East South of drum: X in [-760.48, -757.22], Y in [-511.65, -480.45]
    #   - North Brick Tower Roof: X in [-765.30, -758.45], Y in [-460.92, -458.15] (slightly higher +9.54 m inside brick tower)
    mb_roof.add_box(-757.20, -511.65, Z_R2 - 0.16, -751.22, -460.95, Z_R2, M["MANN_Roof_TPO"], uv_scale=0.18)
    mb_roof.add_box(-760.48, -466.45, Z_R2 - 0.16, -757.22, -460.95, Z_R2, M["MANN_Roof_TPO"], uv_scale=0.18)
    mb_roof.add_box(-760.48, -511.65, Z_R2 - 0.16, -757.22, -480.50, Z_R2, M["MANN_Roof_TPO"], uv_scale=0.18)
    mb_roof.add_box(-765.25, -460.90, Z_R2 - 0.14, -758.48, -458.15, Z_R2 + 0.04, M["MANN_Roof_TPO"], uv_scale=0.18)

    # Curved East roof infill hugging the outer perimeter of the drum cleanly to X=-757.15 & closing SE/NE tangency!
    n_arc = 20
    a_start = -1.24
    a_end = +1.24
    for k in range(n_arc):
        a0 = a_start + (a_end - a_start) * (k / n_arc)
        a1 = a_start + (a_end - a_start) * ((k + 1) / n_arc)
        p0x, p0y = DRUM_CX + (DRUM_R - 0.14) * math.cos(a0), DRUM_CY + (DRUM_R - 0.14) * math.sin(a0)
        p1x, p1y = DRUM_CX + (DRUM_R - 0.14) * math.cos(a1), DRUM_CY + (DRUM_R - 0.14) * math.sin(a1)
        x_lim = -757.14
        if max(p0x, p1x) < x_lim - 0.04:
            mb_roof.add_prism_3d(
                [(p0x, p0y, Z_R2 - 0.16), (x_lim, p0y, Z_R2 - 0.16), (x_lim, p1y, Z_R2 - 0.16), (p1x, p1y, Z_R2 - 0.16)],
                [(p0x, p0y, Z_R2), (x_lim, p0y, Z_R2), (x_lim, p1y, Z_R2), (p1x, p1y, Z_R2)],
                M["MANN_Roof_TPO"], uv_scale=0.18
            )

    # 2. West 2-story roof strip along splayed West perimeter outside clerestory West cheek (3.20m wide)
    def add_splayed_roof_strip(y0: float, y1: float, d_in0: float, d_in1: float):
        x0a, x0b = west_x_at_y(y0) + d_in0, west_x_at_y(y0) + d_in1
        x1a, x1b = west_x_at_y(y1) + d_in0, west_x_at_y(y1) + d_in1
        mb_roof.add_prism_3d(
            [(x0a, y0, Z_R2 - 0.16), (x0b, y0, Z_R2 - 0.16), (x1b, y1, Z_R2 - 0.16), (x1a, y1, Z_R2 - 0.16)],
            [(x0a, y0, Z_R2), (x0b, y0, Z_R2), (x1b, y1, Z_R2), (x1a, y1, Z_R2)],
            M["MANN_Roof_TPO"], uv_scale=0.18
        )
    # Split West roof strip neatly around the 3 recessed slots W6, W4, W2 so zero protrusion outside slots!
    add_splayed_roof_strip(-511.65, -505.80, 0.30, 3.22)
    add_splayed_roof_strip(-505.80, -502.60, 1.55, 3.22)
    add_splayed_roof_strip(-502.60, -490.70, 0.34, 3.22)
    add_splayed_roof_strip(-490.70, -487.50, 1.62, 3.22)
    add_splayed_roof_strip(-487.50, -475.55, 0.34, 3.22)
    add_splayed_roof_strip(-475.55, -472.35, 1.55, 3.22)
    add_splayed_roof_strip(-472.35, -460.85, 0.30, 3.22)
    # Narrow North & South closure strips between clerestory ends and North/South parapets
    mb_roof.add_prism_3d(
        [(west_x_at_y(-460.85) + 3.20, -460.88, Z_R2 - 0.16), (-760.46, -460.88, Z_R2 - 0.16),
         (-765.40, north_y_at_x(-765.40) - 0.25, Z_R2 - 0.16), (west_x_at_y(-460.85) + 3.20, north_y_at_x(west_x_at_y(-460.85) + 3.20) - 0.25, Z_R2 - 0.16)],
        [(west_x_at_y(-460.85) + 3.20, -460.88, Z_R2), (-760.46, -460.88, Z_R2),
         (-765.40, north_y_at_x(-765.40) - 0.25, Z_R2), (west_x_at_y(-460.85) + 3.20, north_y_at_x(west_x_at_y(-460.85) + 3.20) - 0.25, Z_R2)],
        M["MANN_Roof_TPO"], uv_scale=0.18
    )
    mb_roof.add_box(west_x_at_y(-511.65) + 3.20, -511.65, Z_R2 - 0.16, -760.48, -510.78, Z_R2, M["MANN_Roof_TPO"], uv_scale=0.18)

    # Subtle white TPO drainage crickets & 2 compact rooftop exhaust curbs on East-Central 2-story roof (A01)
    mb_roof.add_box(-755.4, -496.5, Z_R2, -753.6, -494.6, Z_R2 + 0.62, M["MANN_Metal_Panel"], uv_scale=0.5)
    mb_roof.add_box(-755.2, -496.3, Z_R2 + 0.62, -753.8, -494.8, Z_R2 + 0.72, M["MANN_Alum_Silver"], uv_scale=0.5)
    mb_roof.add_box(-755.4, -483.2, Z_R2, -753.8, -481.6, Z_R2 + 0.56, M["MANN_Metal_Panel"], uv_scale=0.5)
    mb_roof.add_box(-755.2, -483.0, Z_R2 + 0.56, -754.0, -481.8, Z_R2 + 0.66, M["MANN_Alum_Silver"], uv_scale=0.5)

    # ------------------------------------------------------------------
    # H. NORTH-RISING SLOPED CLERESTORY MONITOR SPINE (+10.52 S -> +11.88 m N, 1.8 DEG!)
    # ------------------------------------------------------------------
    # Spans Y = -510.80 (South) to Y = -460.90 (North), West edge X_w(y) = west_x(y) + 3.20, East edge X_e = -760.50
    cl_y0, cl_y1 = -510.80, -460.90
    cl_xw0, cl_xw1 = west_x_at_y(cl_y0) + 3.20, west_x_at_y(cl_y1) + 3.20
    cl_xe = -760.50

    def build_sloped_clerestory_wall(p0, p1, n_out, n_lites: int):
        ln, tx, ty, _, _ = edge_frame(p0, p1)
        nx, ny = n_out
        lw = ln / n_lites
        # Continuous bottom sill curb (Z=9.38..9.66 m)
        mb_roof.add_edge_wall(p0, p1, (nx, ny), 0.24, Z_R2 - 0.08, Z_R2 + 0.20, M["MANN_Metal_Panel"], 0.4)
        # Sloped top brushed-silver fascia (top at z_clerestory_top(y), height 0.42m)
        z_t0, z_t1 = z_clerestory_top(p0[1]), z_clerestory_top(p1[1])
        o0, o1 = p0, p1
        i1 = (o1[0] - nx * 0.26, o1[1] - ny * 0.26)
        i0 = (o0[0] - nx * 0.26, o0[1] - ny * 0.26)
        mb_roof.add_prism_3d(
            [(o0[0], o0[1], z_t0 - 0.42), (o1[0], o1[1], z_t1 - 0.42), (i1[0], i1[1], z_t1 - 0.42), (i0[0], i0[1], z_t0 - 0.42)],
            [(o0[0], o0[1], z_t0), (o1[0], o1[1], z_t1), (i1[0], i1[1], z_t1), (i0[0], i0[1], z_t0)],
            M["MANN_Metal_Panel"], uv_scale=0.35
        )
        # Mullions & translucent vision panes along the sloped ribbon
        for k in range(n_lites):
            ua, ub = k * lw, (k + 1) * lw
            pa = (p0[0] + tx * ua, p0[1] + ty * ua)
            pb = (p0[0] + tx * ub, p0[1] + ty * ub)
            za_top = z_clerestory_top(pa[1]) - 0.42
            zb_top = z_clerestory_top(pb[1]) - 0.42
            # Vertical mullion at start of bay
            pm0 = (p0[0] + tx * max(0.0, ua - 0.03), p0[1] + ty * max(0.0, ua - 0.03))
            pm1 = (p0[0] + tx * min(ln, ua + 0.03), p0[1] + ty * min(ln, ua + 0.03))
            mb_roof.add_edge_wall(pm0, pm1, (nx, ny), 0.14, Z_R2 + 0.18, za_top + 0.02, M["MANN_Alum_Silver"], 0.5, d_out=-0.02)
            # Sloped translucent clerestory vision glass pane (trimmed 32 mm inside mullions)
            ga = (p0[0] + tx * (ua + 0.034), p0[1] + ty * (ua + 0.034))
            gb = (p0[0] + tx * (ub - 0.034), p0[1] + ty * (ub - 0.034))
            gi_a = (ga[0] - nx * 0.026, ga[1] - ny * 0.026)
            gi_b = (gb[0] - nx * 0.026, gb[1] - ny * 0.026)
            go_a = (ga[0] - nx * 0.070, ga[1] - ny * 0.070)
            go_b = (gb[0] - nx * 0.070, gb[1] - ny * 0.070)
            zga = z_clerestory_top(ga[1]) - 0.42
            zgb = z_clerestory_top(gb[1]) - 0.42
            mb_glass.add_prism_3d(
                [(go_a[0], go_a[1], Z_R2 + 0.20), (go_b[0], go_b[1], Z_R2 + 0.20),
                 (gi_b[0], gi_b[1], Z_R2 + 0.20), (gi_a[0], gi_a[1], Z_R2 + 0.20)],
                [(go_a[0], go_a[1], zga), (go_b[0], go_b[1], zgb),
                 (gi_b[0], gi_b[1], zgb), (gi_a[0], gi_a[1], zga)],
                M["MANN_Glass_Vision"], uv_scale=0.35
            )
        # End mullion
        pe0 = (p1[0] - tx * 0.06, p1[1] - ty * 0.06)
        mb_roof.add_edge_wall(pe0, p1, (nx, ny), 0.14, Z_R2 + 0.18, z_t1 - 0.40, M["MANN_Alum_Silver"], 0.5, d_out=-0.02)

    # West sloped clerestory wall (34 lites, continuous from South to North!)
    build_sloped_clerestory_wall((cl_xw0, cl_y0), (cl_xw1, cl_y1), (NW_X, NW_Y), n_lites=32)
    # North sloped clerestory wall (10 lites)
    build_sloped_clerestory_wall((cl_xw1, cl_y1), (cl_xe, cl_y1), (0.0, 1.0), n_lites=10)
    # South sloped clerestory wall (6 lites)
    build_sloped_clerestory_wall((cl_xe, cl_y0), (cl_xw0, cl_y0), (0.0, -1.0), n_lites=6)
    # East sloped clerestory wall — split cleanly North & South of the 14.33 m Rotunda Drum!
    # Drum crosses X = -760.50 at Y = DRUM_CY +/- sqrt(R^2 - (3.98)^2) = -473.48 +/- 5.955 = [-479.44, -467.52]
    build_sloped_clerestory_wall((cl_xe, cl_y1), (cl_xe, -467.45), (1.0, 0.0), n_lites=4)
    build_sloped_clerestory_wall((cl_xe, -479.50), (cl_xe, cl_y0), (1.0, 0.0), n_lites=20)

    # Sloped White TPO Clerestory Shed Roof (split cleanly around the Rotunda Drum circle so drum shaft stays 100% open!)
    # 1. South segment of clerestory roof: Y in [-510.80, -480.65] (completely South of drum R=7.163m!)
    # 2. North segment of clerestory roof: Y in [-466.30, -460.90] (completely North of drum!)
    # 3. West-of-drum narrow roof crescent along Y in [-480.65, -466.30] from X_w(y) to drum West arc!
    def add_clerestory_roof_quad(ya: float, yb: float, x_ea: float, x_eb: float):
        xwa, xwb = west_x_at_y(ya) + 3.22, west_x_at_y(yb) + 3.22
        za, zb = z_clerestory_top(ya), z_clerestory_top(yb)
        mb_roof.add_prism_3d(
            [(xwa, ya, za - 0.18), (x_ea, ya, za - 0.18), (x_eb, yb, zb - 0.18), (xwb, yb, zb - 0.18)],
            [(xwa, ya, za + 0.02), (x_ea, ya, za + 0.02), (x_eb, yb, zb + 0.02), (xwb, yb, zb + 0.02)],
            M["MANN_Roof_TPO"], uv_scale=0.18
        )
        # White painted interior ceiling soffit underneath clerestory roof
        mb_roof.add_prism_3d(
            [(xwa + 0.12, ya + 0.05, za - 0.24), (x_ea - 0.10, ya + 0.05, za - 0.24),
             (x_eb - 0.10, yb - 0.05, zb - 0.24), (xwb + 0.12, yb - 0.05, zb - 0.24)],
            [(xwa + 0.12, ya + 0.05, za - 0.185), (x_ea - 0.10, ya + 0.05, za - 0.185),
             (x_eb - 0.10, yb - 0.05, zb - 0.185), (xwb + 0.12, yb - 0.05, zb - 0.185)],
            M["MANN_Int_Plaster"], uv_scale=0.35
        )
    add_clerestory_roof_quad(-510.80, -480.65, cl_xe, cl_xe)
    add_clerestory_roof_quad(-466.30, -460.90, cl_xe, cl_xe)
    # West-of-drum clerestory roof strips hugging the outer West arc of the drum cleanly (0 sky leaks!)
    n_w_seg = 12
    for k in range(n_w_seg):
        ya = -480.65 + (-466.30 - (-480.65)) * (k / n_w_seg)
        yb = -480.65 + (-466.30 - (-480.65)) * ((k + 1) / n_w_seg)
        dya = min(DRUM_R - 0.05, abs(ya - DRUM_CY))
        dyb = min(DRUM_R - 0.05, abs(yb - DRUM_CY))
        xe_a = DRUM_CX - math.sqrt(max(0.01, DRUM_R * DRUM_R - dya * dya)) + 0.08
        xe_b = DRUM_CX - math.sqrt(max(0.01, DRUM_R * DRUM_R - dyb * dyb)) + 0.08
        if xe_a > west_x_at_y(ya) + 3.40 and xe_b > west_x_at_y(yb) + 3.40:
            add_clerestory_roof_quad(ya, yb, xe_a, xe_b)

    # ------------------------------------------------------------------
    # I. SIGNATURE 14.33 m TILTED CYLINDRICAL GLASS ROTUNDA DRUM (P01, P02, P05, D2!)
    # ------------------------------------------------------------------
    # 24 facets (15 deg each), Center (-764.48, -473.48), R = 7.163 m, top rim z_drum_top(x,y) (+13.62N -> +15.43S)
    n_fac = 24
    r_out = DRUM_R
    r_in = DRUM_R - 0.22
    r_gl_out = DRUM_R - 0.07
    r_gl_in = DRUM_R - 0.10

    ring_pts_out = []
    ring_pts_in = []
    for k in range(n_fac):
        ang = 2.0 * math.pi * k / n_fac
        ca, sa = math.cos(ang), math.sin(ang)
        ox, oy = DRUM_CX + r_out * ca, DRUM_CY + r_out * sa
        ix, iy = DRUM_CX + r_in * ca, DRUM_CY + r_in * sa
        ring_pts_out.append((ox, oy, z_drum_top(ox, oy)))
        ring_pts_in.append((ix, iy, z_drum_top(ix, iy)))

    # 1. Drum base structural collar ring beam (Z = 8.92..9.56 m, grounded cleanly into 2-story roof & clerestory!)
    for k in range(n_fac):
        k2 = (k + 1) % n_fac
        o0, o1 = ring_pts_out[k], ring_pts_out[k2]
        i0, i1 = ring_pts_in[k], ring_pts_in[k2]
        # Base ring collar (sage/silver exterior + white plaster interior drum soffit ring)
        mb_roof.add_prism_3d(
            [(o0[0], o0[1], 8.98), (o1[0], o1[1], 8.98), (i1[0], i1[1], 8.98), (i0[0], i0[1], 8.98)],
            [(o0[0], o0[1], 9.56), (o1[0], o1[1], 9.56), (i1[0], i1[1], 9.56), (i0[0], i0[1], 9.56)],
            M["MANN_Metal_Panel"], uv_scale=0.35
        )
        # Tilted brushed-silver crown fascia (0.62 m tall along the exact 7.28 deg SSE-rising rim!)
        mb_roof.add_prism_3d(
            [(o0[0], o0[1], o0[2] - 0.62), (o1[0], o1[1], o1[2] - 0.62),
             (i1[0], i1[1], i1[2] - 0.62), (i0[0], i0[1], i0[2] - 0.62)],
            [(o0[0], o0[1], o0[2]), (o1[0], o1[1], o1[2]),
             (i1[0], i1[1], i1[2]), (i0[0], i0[1], i0[2])],
            M["MANN_Metal_Panel"], uv_scale=0.35
        )
        # Crisp anodized silver coping lip around tilted drum crown
        mb_roof.add_prism_3d(
            [(o0[0] + (o0[0]-DRUM_CX)*0.005, o0[1] + (o0[1]-DRUM_CY)*0.005, o0[2] - 0.06),
             (o1[0] + (o1[0]-DRUM_CX)*0.005, o1[1] + (o1[1]-DRUM_CY)*0.005, o1[2] - 0.06),
             (i1[0], i1[1], i1[2] - 0.06), (i0[0], i0[1], i0[2] - 0.06)],
            [(o0[0] + (o0[0]-DRUM_CX)*0.005, o0[1] + (o0[1]-DRUM_CY)*0.005, o0[2] + 0.03),
             (o1[0] + (o1[0]-DRUM_CX)*0.005, o1[1] + (o1[1]-DRUM_CY)*0.005, o1[2] + 0.03),
             (i1[0], i1[1], i1[2] + 0.03), (i0[0], i0[1], i0[2] + 0.03)],
            M["MANN_Alum_Silver"], uv_scale=0.5
        )

        # Vertical clear-anodized silver aluminum tubular mullion at vertex k (grounded from base ring to crown fascia!)
        ang = 2.0 * math.pi * k / n_fac
        mx = DRUM_CX + (DRUM_R - 0.08) * math.cos(ang)
        my = DRUM_CY + (DRUM_R - 0.08) * math.sin(ang)
        mb_roof.add_rotated_box(mx, my, 0.5 * (9.54 + o0[2] - 0.60), 0.14, 0.075, (o0[2] - 0.60) - 9.54,
                                ang, M["MANN_Alum_Silver"])

        # Horizontal silver aluminum ring transoms & 4-tier glazing (embedded solidly into the 24 vertical mullions!)
        ang0 = 2.0 * math.pi * (k + 0.012) / n_fac
        ang1 = 2.0 * math.pi * (k + 0.988) / n_fac
        go0 = (DRUM_CX + r_gl_out * math.cos(ang0), DRUM_CY + r_gl_out * math.sin(ang0))
        go1 = (DRUM_CX + r_gl_out * math.cos(ang1), DRUM_CY + r_gl_out * math.sin(ang1))
        gi0 = (DRUM_CX + r_gl_in * math.cos(ang0), DRUM_CY + r_gl_in * math.sin(ang0))
        gi1 = (DRUM_CX + r_gl_in * math.cos(ang1), DRUM_CY + r_gl_in * math.sin(ang1))
        mo0 = (DRUM_CX + (DRUM_R - 0.02) * math.cos(ang0), DRUM_CY + (DRUM_R - 0.02) * math.sin(ang0))
        mo1 = (DRUM_CX + (DRUM_R - 0.02) * math.cos(ang1), DRUM_CY + (DRUM_R - 0.02) * math.sin(ang1))
        mi0 = (DRUM_CX + (DRUM_R - 0.15) * math.cos(ang0), DRUM_CY + (DRUM_R - 0.15) * math.sin(ang0))
        mi1 = (DRUM_CX + (DRUM_R - 0.15) * math.cos(ang1), DRUM_CY + (DRUM_R - 0.15) * math.sin(ang1))

        z_top0 = z_drum_top(go0[0], go0[1]) - 0.62
        z_top1 = z_drum_top(go1[0], go1[1]) - 0.62
        z_sp0 = z_top0 - 0.92
        z_sp1 = z_top1 - 0.92
        z_t_mid1_0 = 9.56 + (z_sp0 - 9.56) * 0.35
        z_t_mid1_1 = 9.56 + (z_sp1 - 9.56) * 0.35
        z_t_mid2_0 = 9.56 + (z_sp0 - 9.56) * 0.68
        z_t_mid2_1 = 9.56 + (z_sp1 - 9.56) * 0.68

        # 3 horizontal transoms per facet
        for za, zb in ((z_t_mid1_0, z_t_mid1_1), (z_t_mid2_0, z_t_mid2_1), (z_sp0, z_sp1)):
            mb_roof.add_prism_3d(
                [(mo0[0], mo0[1], za - 0.036), (mo1[0], mo1[1], zb - 0.036),
                 (mi1[0], mi1[1], zb - 0.036), (mi0[0], mi0[1], za - 0.036)],
                [(mo0[0], mo0[1], za + 0.036), (mo1[0], mo1[1], zb + 0.036),
                 (mi1[0], mi1[1], zb + 0.036), (mi0[0], mi0[1], za + 0.036)],
                M["MANN_Alum_Silver"], uv_scale=0.5
            )
        # 3 translucent green-tinted vision glass rings (P05 daylight!)
        for (za0, za1), (zb0, zb1) in (
            ((9.565, 9.565), (z_t_mid1_0 - 0.038, z_t_mid1_1 - 0.038)),
            ((z_t_mid1_0 + 0.038, z_t_mid1_1 + 0.038), (z_t_mid2_0 - 0.038, z_t_mid2_1 - 0.038)),
            ((z_t_mid2_0 + 0.038, z_t_mid2_1 + 0.038), (z_sp0 - 0.038, z_sp1 - 0.038)),
        ):
            mb_glass.add_prism_3d(
                [(go0[0], go0[1], za0), (go1[0], go1[1], za1), (gi1[0], gi1[1], za1), (gi0[0], gi0[1], za0)],
                [(go0[0], go0[1], zb0), (go1[0], go1[1], zb1), (gi1[0], gi1[1], zb1), (gi0[0], gi0[1], zb0)],
                M["MANN_Glass_Vision"], uv_scale=0.35
            )
        # Top deep-teal opaque spandrel ring directly beneath tilted silver crown fascia (P01, P02!)
        mb_glass.add_prism_3d(
            [(go0[0], go0[1], z_sp0 + 0.038), (go1[0], go1[1], z_sp1 + 0.038),
             (gi1[0], gi1[1], z_sp1 + 0.038), (gi0[0], gi0[1], z_sp0 + 0.038)],
            [(go0[0], go0[1], z_top0), (go1[0], go1[1], z_top1),
             (gi1[0], gi1[1], z_top1), (gi0[0], gi0[1], z_top0)],
            M["MANN_Glass_Spandrel"], uv_scale=0.35
        )

    # 2. Tilted Light-Grey Rotunda Drum Roof Cap (MANN_Roof_Drum_Cap) + Interior White Ceiling Soffit & 12 Downlights!
    cap_bot = [(p[0], p[1], p[2] - 0.42) for p in ring_pts_in]
    cap_top = [(p[0], p[1], p[2] - 0.14) for p in ring_pts_in]
    mb_roof.add_prism_3d(cap_bot, cap_top, M["MANN_Roof_Drum_Cap"], uv_scale=0.18)
    # Interior warm white rotunda ceiling soffit directly underneath cap (Z = cap_bot - 0.08..cap_bot - 0.01)
    sof_bot = [(DRUM_CX + (DRUM_R - 0.24) * math.cos(2 * math.pi * k / n_fac),
                DRUM_CY + (DRUM_R - 0.24) * math.sin(2 * math.pi * k / n_fac),
                z_drum_top(DRUM_CX + (DRUM_R - 0.24) * math.cos(2 * math.pi * k / n_fac),
                           DRUM_CY + (DRUM_R - 0.24) * math.sin(2 * math.pi * k / n_fac)) - 0.52)
               for k in range(n_fac)]
    sof_top = [(p[0], p[1], p[2] + 0.095) for p in sof_bot]
    mb_roof.add_prism_3d(sof_bot, sof_top, M["MANN_Int_Plaster"], uv_scale=0.35)
    # 12 recessed circular architectural downlights in rotunda ceiling soffit (P05!)
    for k in range(12):
        ang = 2.0 * math.pi * k / 12
        lx = DRUM_CX + 5.10 * math.cos(ang)
        ly = DRUM_CY + 5.10 * math.sin(ang)
        lz = z_drum_top(lx, ly) - 0.525
        mb_roof.add_cylinder(lx, ly, lz - 0.025, lz + 0.04, 0.15, 0.15, 12, M["MANN_Luminaire"])

    # 3. Slender Brushed-Stainless Cylindrical Exhaust Flue on ESE Flank of Drum (P01, D2!)
    flue_x, flue_y = -757.02, -475.10
    mb_roof.add_cylinder(flue_x, flue_y, Z_R2 - 0.12, Z_R2 + 0.24, 0.22, 0.18, 14, M["MANN_Metal_Panel"])  # roof flashing collar
    mb_roof.add_cylinder(flue_x, flue_y, Z_R2 + 0.18, 13.78, 0.125, 0.125, 16, M["MANN_Int_Stainless"])
    mb_roof.add_cylinder(flue_x, flue_y, 13.76, 13.94, 0.19, 0.04, 16, M["MANN_Int_Stainless"])  # rain cap
    # 2 horizontal stainless brace struts tying flue solidly into drum rim/ring
    for bz in (11.20, 13.35):
        ang_f = math.atan2(flue_y - DRUM_CY, flue_x - DRUM_CX)
        bx = DRUM_CX + (DRUM_R - 0.08) * math.cos(ang_f)
        by = DRUM_CY + (DRUM_R - 0.08) * math.sin(ang_f)
        mb_roof.add_horiz_cyl((bx, by, bz), (flue_x, flue_y, bz), 0.024, 10, M["MANN_Int_Stainless"])

    return [mb_shell.build(coll, root), mb_glass.build(coll, root), mb_roof.build(coll, root)]


# ==============================================================================
# 4. WALKABLE 2-STORY INTERIORS (P05..P08, BEP ROOMS 120–266)
# ==============================================================================
def add_door_wall_x(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                    x: float, y0: float, y1: float, z0: float, z1: float,
                    doors: list[tuple[float, float]] | None = None,
                    mat_wall: bpy.types.Material | None = None, thick: float = 0.14,
                    has_baseboard: bool = True):
    """Interior N-S wall at X=x (from y0 to y1) with framed walnut doors, stainless levers on BOTH sides,
    and continuous dark cove baseboards (stopped cleanly before door jambs & wall junctions -> 0 SAT)."""
    doors = sorted(doors or [])
    mw = mat_wall or M["MANN_Int_Plaster"]
    hx = thick * 0.5
    cur = y0
    for d0, d1 in doors:
        if d0 > cur + 0.02:
            mb.add_box(x - hx, cur, z0, x + hx, d0, z1, mw, uv_scale=0.45)
            if has_baseboard and (d0 - cur) > 0.24:
                mb.add_box(x - hx - 0.008, cur + 0.09, z0, x - hx, d0 - 0.04, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
                mb.add_box(x + hx, cur + 0.09, z0, x + hx + 0.008, d0 - 0.04, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
        # Header above door (Z = z0+2.14 .. z1)
        mb.add_box(x - hx, d0, z0 + 2.14, x + hx, d1, z1, mw, uv_scale=0.45)
        # Anodized aluminum door frame + walnut leaf + double-sided brushed-stainless lever handles!
        mb.add_box(x - hx - 0.012, d0, z0, x + hx + 0.012, d0 + 0.045, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(x - hx - 0.012, d1 - 0.045, z0, x + hx + 0.012, d1, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(x - hx - 0.012, d0 + 0.045, z0 + 2.095, x + hx + 0.012, d1 - 0.045, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(x - 0.022, d0 + 0.048, z0 + 0.008, x + 0.022, d1 - 0.048, z0 + 2.090, M["MANN_Int_Walnut"], 0.5)
        # Rosettes + levers on BOTH West & East faces (grounded into door leaf!)
        hy = d1 - 0.14
        mb.add_box(x - 0.036, hy - 0.03, z0 + 0.94, x + 0.036, hy + 0.03, z0 + 1.00, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(x - 0.068, hy - 0.11, z0 + 0.96, x - 0.032, hy + 0.01, z0 + 0.982, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(x + 0.032, hy - 0.11, z0 + 0.96, x + 0.068, hy + 0.01, z0 + 0.982, M["MANN_Int_Stainless"], 0.5)
        cur = d1
    if y1 > cur + 0.02:
        mb.add_box(x - hx, cur, z0, x + hx, y1, z1, mw, uv_scale=0.45)
        if has_baseboard and (y1 - cur) > 0.24:
            mb.add_box(x - hx - 0.008, cur + 0.09, z0, x - hx, y1 - 0.09, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
            mb.add_box(x + hx, cur + 0.09, z0, x + hx + 0.008, y1 - 0.09, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)


def add_door_wall_y(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                    y: float, x0: float, x1: float, z0: float, z1: float,
                    doors: list[tuple[float, float]] | None = None,
                    mat_wall: bpy.types.Material | None = None, thick: float = 0.14,
                    has_baseboard: bool = True):
    """Interior E-W wall at Y=y (from x0 to x1) with framed walnut doors, stainless levers on BOTH sides,
    and continuous dark cove baseboards (stopped cleanly before door jambs & wall junctions -> 0 SAT)."""
    doors = sorted(doors or [])
    mw = mat_wall or M["MANN_Int_Plaster"]
    hy = thick * 0.5
    cur = x0
    for d0, d1 in doors:
        if d0 > cur + 0.02:
            mb.add_box(cur, y - hy, z0, d0, y + hy, z1, mw, uv_scale=0.45)
            if has_baseboard and (d0 - cur) > 0.24:
                mb.add_box(cur + 0.09, y - hy - 0.008, z0, d0 - 0.04, y - hy, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
                mb.add_box(cur + 0.09, y + hy, z0, d0 - 0.04, y + hy + 0.008, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
        mb.add_box(d0, y - hy, z0 + 2.14, d1, y + hy, z1, mw, uv_scale=0.45)
        mb.add_box(d0, y - hy - 0.012, z0, d0 + 0.045, y + hy + 0.012, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(d1 - 0.045, y - hy - 0.012, z0, d1, y + hy + 0.012, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(d0 + 0.045, y - hy - 0.012, z0 + 2.095, d1 - 0.045, y + hy + 0.012, z0 + 2.14, M["MANN_Alum_Silver"], 0.5)
        mb.add_box(d0 + 0.048, y - 0.022, z0 + 0.008, d1 - 0.048, y + 0.022, z0 + 2.090, M["MANN_Int_Walnut"], 0.5)
        hx = d1 - 0.14
        mb.add_box(hx - 0.03, y - 0.036, z0 + 0.94, hx + 0.03, y + 0.036, z0 + 1.00, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(hx - 0.11, y - 0.068, z0 + 0.96, hx + 0.01, y - 0.032, z0 + 0.982, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(hx - 0.11, y + 0.032, z0 + 0.96, hx + 0.01, y + 0.068, z0 + 0.982, M["MANN_Int_Stainless"], 0.5)
        cur = d1
    if x1 > cur + 0.02:
        mb.add_box(cur, y - hy, z0, x1, y + hy, z1, mw, uv_scale=0.45)
        if has_baseboard and (x1 - cur) > 0.24:
            mb.add_box(cur + 0.09, y - hy - 0.008, z0, x1 - 0.09, y - hy, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)
            mb.add_box(cur + 0.09, y + hy, z0, x1 - 0.09, y + hy + 0.008, z0 + 0.095, M["MANN_Int_Steel_Dark"], 0.5)


def add_guardrail_run(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                      pts_xy: list[tuple[float, float]], z_floor: float, height: float = 1.07):
    """P05/P06/P07 signature brushed-aluminum tubular + perforated stainless wire-mesh guardrail."""
    for i in range(len(pts_xy) - 1):
        p0, p1 = pts_xy[i], pts_xy[i + 1]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 0.08:
            continue
        tx, ty = (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln
        nx, ny = -ty, tx
        n_seg = max(1, int(round(ln / 1.35)))
        start_k = 0 if i == 0 else 1
        for k in range(start_k, n_seg + 1):
            pk = lerp2(p0, p1, k / n_seg)
            # Grounded vertical brushed-aluminum stanchion post + base flange (clear of carpet/slab planes by >= 10 mm!)
            mb.add_cylinder(pk[0], pk[1], z_floor - 0.06, z_floor + height, 0.022, 0.022, 10, M["MANN_Alum_Silver"])
            mb.add_cylinder(pk[0], pk[1], z_floor + 0.016, z_floor + 0.044, 0.048, 0.048, 10, M["MANN_Alum_Silver"])
        # Top tubular handrail + secondary inner rail + bottom kick bar
        mb.add_horiz_cyl((p0[0], p0[1], z_floor + height), (p1[0], p1[1], z_floor + height), 0.024, 10, M["MANN_Alum_Silver"])
        mb.add_horiz_cyl((p0[0], p0[1], z_floor + height - 0.14), (p1[0], p1[1], z_floor + height - 0.14), 0.016, 10, M["MANN_Alum_Silver"])
        mb.add_horiz_cyl((p0[0], p0[1], z_floor + 0.09), (p1[0], p1[1], z_floor + 0.09), 0.016, 10, M["MANN_Alum_Silver"])
        # Perforated stainless wire-mesh balustrade infill panel (clamped cleanly between rails!)
        mb.add_edge_wall(p0, p1, (nx, ny), 0.014, z_floor + 0.10, z_floor + height - 0.15,
                         M["MANN_Int_Wire_Mesh"], uv_scale=1.0, d_out=0.007)


def build_interior_architecture(M: dict[str, bpy.types.Material],
                                coll: bpy.types.Collection, root: bpy.types.Object) -> list[bpy.types.Object]:
    mb_arch = MeshBuilder("Mann_Int_Architecture")
    mb_hero = MeshBuilder("Mann_Int_Rotunda_Stairs_Bridge")

    # ==================================================================
    # A. FLOOR 1 FINISH FLOORS (embedded -14mm into Z_F1 concrete slab, +10..12mm proud -> 0 SAT & 100% grounded!)
    # ==================================================================
    # 1. Cream Terrazzo NW Entry Apron + Circular Rotunda Ring (P08!)
    mb_arch.add_box(-778.60, -472.20, Z_F1 - 0.015, -765.80, -459.45, Z_F1 + 0.011, M["MANN_Int_Terrazzo"], uv_scale=0.35)
    # 36-seg Circular Cream Terrazzo Rotunda Inlay (Center (-764.48, -473.48), R = 6.90 m, trimmed at X=-759.90!)
    rot_pts = []
    for k in range(36):
        a = 2.0 * math.pi * k / 36
        px = min(-759.90, DRUM_CX + 6.90 * math.cos(a))
        py = DRUM_CY + 6.90 * math.sin(a)
        rot_pts.append((px, py))
    mb_arch.add_prism_3d([(x, y, Z_F1 - 0.018) for x, y in rot_pts],
                         [(x, y, Z_F1 + 0.019) for x, y in rot_pts], M["MANN_Int_Terrazzo"], uv_scale=0.35)
    # 2. Speckled Slate-Blue Commercial Carpet (P08!) — trimmed cleanly inside angled NE V37->V38 & West slots!
    mb_arch.add_prism_3d(
        [(-759.45, -470.10, Z_F1 - 0.014), (-746.72, -470.10, Z_F1 - 0.014),
         (-746.72, -459.65, Z_F1 - 0.014), (-758.10, -461.05, Z_F1 - 0.014), (-759.45, -461.05, Z_F1 - 0.014)],
        [(-759.45, -470.10, Z_F1 + 0.010), (-746.72, -470.10, Z_F1 + 0.010),
         (-746.72, -459.65, Z_F1 + 0.010), (-758.10, -461.05, Z_F1 + 0.010), (-759.45, -461.05, Z_F1 + 0.010)],
        M["Tex_F1_Blue_Carpet"], uv_scale=0.5
    )
    mb_arch.add_box(-759.45, -485.35, Z_F1 - 0.014, -746.75, -473.98, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-759.45, -500.60, Z_F1 - 0.014, -746.78, -489.25, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-759.45, -473.96, Z_F1 - 0.014, -751.25, -470.12, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-759.45, -489.22, Z_F1 - 0.014, -751.25, -485.38, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-759.45, -504.32, Z_F1 - 0.014, -751.25, -500.62, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-767.10, -516.85, Z_F1 - 0.014, -746.80, -504.35, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-772.10, -516.85, Z_F1 - 0.014, -767.12, -506.02, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    # West Spine & Offices F1 carpet trimmed cleanly inside W4/W6 slots (never overlapping!)
    mb_arch.add_box(-774.20, -502.28, Z_F1 - 0.014, -759.90, -480.42, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-769.55, -504.32, Z_F1 - 0.014, -759.90, -502.32, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    mb_arch.add_box(-769.55, -505.98, Z_F1 - 0.014, -767.14, -504.34, Z_F1 + 0.010, M["Tex_F1_Blue_Carpet"], uv_scale=0.5)
    # 3. Restroom Ceramic Tile Floors (F1 Men's & Women's ADA Restrooms: X in [-767.6, -760.0], Y in [-496.8, -488.6])
    mb_arch.add_box(-767.55, -496.75, Z_F1 - 0.020, -760.02, -488.65, Z_F1 + 0.018, M["MANN_Int_Restroom_Tile"], uv_scale=0.5)

    # ==================================================================
    # B. FLOOR 2 STRUCTURAL SLAB & BRENNER GEOMETRIC CARPET (Z = 4.24..4.57 m)
    #    CLEANLY CUT OUT AROUND:
    #      1) NW Atrium Stair Void (X < -771.2, Y > -474.5)
    #      2) Central Rotunda Circular Well (Center (-764.48, -473.48), R = 4.15 m!)
    #      3) SW W6 Stairwell Void (X in [-773.8, -769.6], Y in [-506.0, -502.4])
    #      4) Elevator Shaft (X in [-759.7, -757.4], Y in [-474.9, -472.1])
    #    ALL perimeter edges inset >= 0.30 m inside curtain walls -> 0 blocked glazing!
    # ==================================================================
    # 1. East-Central PARI Admin & 266 Research Slab (X = -759.65..-751.25, split cleanly around elevator shaft!)
    mb_arch.add_box(-759.65, -472.05, Z_F1_CEIL, -751.25, -461.00, Z_F2, M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-757.35, -474.95, Z_F1_CEIL, -751.25, -472.06, Z_F2, M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-759.65, -511.55, Z_F1_CEIL, -751.25, -474.96, Z_F2, M["MANN_Concrete"], 0.3)
    # North Brick Tower F2 Slab (X = -765.25..-758.50, Y = -460.98..-458.25)
    mb_arch.add_box(-765.25, -460.98, Z_F1_CEIL, -758.50, -458.25, Z_F2, M["MANN_Concrete"], 0.3)

    # 2. South-West Clerestory Studio & Spine F2 Slab (Y = -511.55 .. -480.80, cleanly notched around W6 stair void!)
    # South of W6 stair (Y = -511.55 .. -506.05)
    mb_arch.add_prism_3d(
        [(west_x_at_y(-511.55) + 0.36, -511.55, Z_F1_CEIL), (-759.66, -511.55, Z_F1_CEIL),
         (-759.66, -506.05, Z_F1_CEIL), (west_x_at_y(-506.05) + 0.36, -506.05, Z_F1_CEIL)],
        [(west_x_at_y(-511.55) + 0.36, -511.55, Z_F2), (-759.66, -511.55, Z_F2),
         (-759.66, -506.05, Z_F2), (west_x_at_y(-506.05) + 0.36, -506.05, Z_F2)],
        M["MANN_Concrete"], 0.3
    )
    # East of W6 stair void (X = -769.55 .. -759.66, Y = -506.04 .. -502.35)
    mb_arch.add_box(-769.55, -506.04, Z_F1_CEIL, -759.66, -502.35, Z_F2, M["MANN_Concrete"], 0.3)
    # North of W6 stair to South of Rotunda Well (Y = -502.34 .. -480.80), trimmed cleanly inside W4 recess!
    for ya_s, yb_s, d_in_s in ((-502.34, -490.72, 0.42), (-490.72, -487.52, 1.65), (-487.52, -480.80, 0.42)):
        mb_arch.add_prism_3d(
            [(west_x_at_y(ya_s) + d_in_s, ya_s, Z_F1_CEIL), (-759.66, ya_s, Z_F1_CEIL),
             (-759.66, yb_s, Z_F1_CEIL), (west_x_at_y(yb_s) + d_in_s, yb_s, Z_F1_CEIL)],
            [(west_x_at_y(ya_s) + d_in_s, ya_s, Z_F2), (-759.66, ya_s, Z_F2),
             (-759.66, yb_s, Z_F2), (west_x_at_y(yb_s) + d_in_s, yb_s, Z_F2)],
            M["MANN_Concrete"], 0.3
        )

    # 3. ICONIC FLOOR 2 COLLABORATIVE MEZZANINE BRIDGE (P05 & P07!)
    # Sweeps gracefully between the West wall / NW atrium void AND the circular Rotunda well (R_well = 4.15 m)!
    # Outer boundary along West side: X_bridge_w(y) = -771.25 (clear of NW stair void X < -771.25!),
    # curving gently around the circular Rotunda well (Center (-764.48, -473.48), R = 4.15 m) from South (-480.80)
    # all the way around to the North landing (-464.20) connecting cleanly to the North Tower & NW Stair top!
    R_WELL = 4.15
    # Build curved mezzanine bridge deck in 16 crisp radial-chord strips from angle 238 deg (SSW) -> 92 deg (N)!
    bridge_angles = [math.radians(238.0 - k * (146.0 / 16)) for k in range(17)]
    well_arc_pts = [(DRUM_CX + R_WELL * math.cos(a), DRUM_CY + R_WELL * math.sin(a)) for a in bridge_angles]
    # Outer edge of bridge along West atrium edge (curving smoothly from (-772.8, -480.8) to (-771.2, -464.5) -> (-764.5, -464.5))
    outer_arc_pts = []
    for k, a in enumerate(bridge_angles):
        t = k / 16.0
        # Sweeping organic bridge edge (P07!) ~3.2m wide along West-Southwest arc!
        wx = DRUM_CX + (R_WELL + 3.15 + 0.35 * math.sin(t * math.pi)) * math.cos(a)
        wy = DRUM_CY + (R_WELL + 3.15 + 0.35 * math.sin(t * math.pi)) * math.sin(a)
        # Clamp cleanly clear of NW stair void (X >= -772.25) and South slab join (Y >= -480.78)
        wx = max(west_x_at_y(wy) + 1.65, min(-760.20, wx))
        wy = max(-480.78, min(-461.10, wy))
        outer_arc_pts.append((wx, wy))

    for k in range(16):
        w0, w1 = well_arc_pts[k], well_arc_pts[k + 1]
        o0, o1 = outer_arc_pts[k], outer_arc_pts[k + 1]
        # Structural bridge slab + Brenner Geometric Carpet top surface (P07!)
        mb_hero.add_prism_3d(
            [(o0[0], o0[1], Z_F1_CEIL), (w0[0], w0[1], Z_F1_CEIL), (w1[0], w1[1], Z_F1_CEIL), (o1[0], o1[1], Z_F1_CEIL)],
            [(o0[0], o0[1], Z_F2), (w0[0], w0[1], Z_F2), (w1[0], w1[1], Z_F2), (o1[0], o1[1], Z_F2)],
            M["MANN_Concrete"], 0.3
        )
        # Signature Brenner geometric carpet inlay on bridge deck (-14mm embedded, +10mm proud -> 0 SAT!)
        mb_hero.add_prism_3d(
            [(o0[0], o0[1], Z_F2 - 0.014), (w0[0], w0[1], Z_F2 - 0.014), (w1[0], w1[1], Z_F2 - 0.014), (o1[0], o1[1], Z_F2 - 0.014)],
            [(o0[0], o0[1], Z_F2 + 0.010), (w0[0], w0[1], Z_F2 + 0.010),
             (w1[0], w1[1], Z_F2 + 0.010), (o1[0], o1[1], Z_F2 + 0.010)],
            M["Tex_F2_Geo_Carpet"], uv_scale=1.0
        )
        # Curved Pale-Sage Mezzanine Fascia facing the Rotunda Well (P05!) w/ Recessed Dark Linear HVAC Slot Grille!
        ln_w, _, _, nwx, nwy = edge_frame(w0, w1)
        mb_hero.add_edge_wall(w0, w1, (-nwx, -nwy), 0.065, Z_F1_CEIL - 0.06, Z_F2 + 0.05,
                              M["MANN_Int_Sage_Fascia"], uv_scale=0.4, d_out=0.04)
        mb_hero.add_edge_wall(lerp2(w0, w1, 0.12), lerp2(w0, w1, 0.88), (-nwx, -nwy), 0.036,
                              Z_F1_CEIL + 0.09, Z_F1_CEIL + 0.17, M["MANN_Int_Steel_Dark"], 0.5, d_out=0.052)
        # Curved Pale-Sage Fascia on NW Atrium outer edge (P07!)
        ln_o, _, _, nox, noy = edge_frame(o0, o1)
        mb_hero.add_edge_wall(o0, o1, (nox, noy), 0.06, Z_F1_CEIL - 0.06, Z_F2 + 0.05,
                              M["MANN_Int_Sage_Fascia"], uv_scale=0.4, d_out=0.04)

    # Connect North end of F2 Bridge cleanly into North Brick Tower & East-Central F2 Slab
    mb_arch.add_box(-766.80, -469.20, Z_F1_CEIL, -759.66, -461.00, Z_F2, M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-766.75, -469.15, Z_F2 - 0.014, -759.68, -461.05, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    # Connect South end of F2 Bridge cleanly into South-West F2 Slab
    mb_arch.add_box(-771.20, -481.20, Z_F1_CEIL, -759.66, -477.50, Z_F2, M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-771.15, -481.15, Z_F2 - 0.014, -759.68, -477.55, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    # F2 elevator reaches the south bridge via a protected east-edge gallery.
    # P08 documents an elevator landing, but its concealed dimensions are estimated.
    mb_arch.add_box(-761.47, -477.496, Z_F1_CEIL, -759.655, -472.23, Z_F2,
                    M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-761.43, -477.491, Z_F2 - 0.014, -759.67, -472.26, Z_F2 + 0.010,
                    M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    # Connect NW Stair top landing bridge finger cleanly from NW Stair (-773.1, -465.2) onto F2 Bridge!
    mb_arch.add_box(-773.30, -467.40, Z_F1_CEIL, -769.60, -463.80, Z_F2, M["MANN_Concrete"], 0.3)
    mb_arch.add_box(-773.25, -467.35, Z_F2 - 0.014, -769.62, -463.85, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)

    # Continuous Signature Wire-Mesh + Brushed-Aluminum Guardrails along ALL open Rotunda & Atrium edges (0 duplicate posts!)
    # Stop the return before the east landing link to leave that circulation open.
    gallery_rail = [(-759.94, -472.29), (-761.43, -472.29), (-761.43, -477.55)]
    add_guardrail_run(mb_hero, M, gallery_rail + well_arc_pts, Z_F2, height=1.07)
    add_guardrail_run(mb_hero, M, outer_arc_pts[1:13], Z_F2, height=1.07)
    # Guardrail along North edge of NW Stair finger landing (clear of stair entry at West side!)
    add_guardrail_run(mb_hero, M, [(-773.20, -463.88), (-766.75, -463.88)], Z_F2, height=1.07)

    # Floor 2 Carpet Inlays covering 100% of F2 rooms (PARI Admin 225, Research 266, SW Studio + N/S of F2 Restrooms — 0 bare concrete!)
    mb_arch.add_box(-759.55, -511.45, Z_F2 - 0.014, -751.35, -475.05, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-759.55, -471.95, Z_F2 - 0.014, -751.35, -461.10, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-765.15, -460.90, Z_F2 - 0.014, -758.58, -458.35, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-774.00, -502.25, Z_F2 - 0.014, -767.62, -481.20, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-767.60, -488.55, Z_F2 - 0.014, -759.72, -481.20, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-767.60, -506.05, Z_F2 - 0.014, -759.72, -496.85, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-769.55, -506.05, Z_F2 - 0.014, -767.62, -502.28, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-773.10, -511.45, Z_F2 - 0.014, -759.75, -506.10, Z_F2 + 0.010, M["Tex_F2_Geo_Carpet"], uv_scale=1.0)
    mb_arch.add_box(-767.55, -496.75, Z_F2 - 0.020, -760.02, -488.65, Z_F2 + 0.018, M["MANN_Int_Restroom_Tile"], uv_scale=0.5)

    # ==================================================================
    # C. ACOUSTIC CEILINGS (2x2 ACT + LED TROFFERS) & P07 FLOATING CEILING CLOUDS
    # ==================================================================
    def add_act_ceiling(x0, y0, x1, y1, z_c, n_lights_x=2, n_lights_y=2):
        mb_arch.add_box(x0, y0, z_c, x1, y1, z_c + 0.038, M["MANN_Int_ACT_Ceil"], uv_scale=0.5)
        dx, dy = (x1 - x0) / (n_lights_x + 1), (y1 - y0) / (n_lights_y + 1)
        for ix in range(1, n_lights_x + 1):
            for iy in range(1, n_lights_y + 1):
                lx, ly = x0 + ix * dx, y0 + iy * dy
                mb_arch.add_box(lx - 0.58, ly - 0.28, z_c - 0.018, lx + 0.58, ly + 0.28, z_c + 0.014, M["MANN_Luminaire"], 0.5)

    # Floor 1 ACT ceilings (1-story wings Z=4.44m, under 2-story deck Z=4.20m)
    add_act_ceiling(-759.45, -470.10, -746.75, -459.70, Z_F1_CEIL1, 3, 2)  # NE Lab 153
    add_act_ceiling(-759.45, -485.30, -746.75, -474.05, Z_F1_CEIL1, 3, 2)  # East Mid-N Lab 154
    add_act_ceiling(-759.45, -500.55, -746.78, -489.30, Z_F1_CEIL1, 3, 2)  # East Mid-S Lab 166
    add_act_ceiling(-772.00, -516.70, -746.85, -504.45, Z_F1_CEIL1, 5, 2)  # South/SE Seminar & Break Commons
    add_act_ceiling(-774.20, -502.20, -759.95, -481.00, Z_F1_CEIL - 0.04, 3, 4)  # West-Central Spine & Restrooms

    # Floor 2 ACT ceilings over East-Central PARI Admin (225/225H), 266 Research & F2 Restrooms (Z=8.68m)
    add_act_ceiling(-759.55, -471.95, -751.35, -461.10, Z_F2_CEIL, 2, 2)
    add_act_ceiling(-759.55, -511.45, -751.35, -475.10, Z_F2_CEIL, 2, 6)
    add_act_ceiling(-767.55, -496.75, -760.02, -488.65, Z_F2_CEIL, 2, 2)  # F2 Restrooms
    add_act_ceiling(-765.15, -460.90, -758.58, -458.35, Z_F2_CEIL, 2, 1)  # North Brick Tower F2

    # P07 SIGNATURE FLOATING WHITE GYPSUM CEILING CLOUDS + SQUARE SUSPENDED GLOWING PENDANTS
    # Suspended by 4 thin steel tension rods straight up into the sloped clerestory ceiling soffit (100% grounded!)
    cloud_specs = [
        (-770.6, -477.5, 2.8, 3.6, 7.82),   # Above F2 Bridge Lounge (P07!)
        (-769.8, -485.5, 3.4, 4.2, 7.72),   # Above F2 South-West Spine
        (-768.8, -496.0, 4.2, 4.4, 7.62),   # Above F2 Clerestory Research Studio N
        (-767.5, -506.0, 4.4, 4.2, 7.52),   # Above F2 Clerestory Research Studio S
    ]
    for cx, cy, cw, cd, cz in cloud_specs:
        z_roof_c = z_clerestory_top(cy) - 0.22
        mb_hero.add_box(cx - cw * 0.5, cy - cd * 0.5, cz, cx + cw * 0.5, cy + cd * 0.5, cz + 0.10, M["MANN_Int_Plaster"], 0.4)
        # 4 steel suspension rods connecting cloud solidly to overhead clerestory soffit
        for sx in (-cw * 0.42, cw * 0.42):
            for sy in (-cd * 0.42, cd * 0.42):
                mb_hero.add_cylinder(cx + sx, cy + sy, cz + 0.08, z_roof_c + 0.04, 0.012, 0.012, 8, M["MANN_Alum_Silver"])
        # 2 Square suspended glowing frosted-glass pendant fixtures under each cloud (P07!)
        for py_off in (-cd * 0.26, cd * 0.26):
            mb_hero.add_cylinder(cx, cy + py_off, cz - 0.58, cz + 0.02, 0.010, 0.010, 8, M["MANN_Alum_Silver"])
            mb_hero.add_box(cx - 0.28, cy + py_off - 0.28, cz - 0.64, cx + 0.28, cy + py_off + 0.28, cz - 0.56, M["MANN_Luminaire"], 0.5)
            mb_hero.add_box(cx - 0.30, cy + py_off - 0.30, cz - 0.56, cx + 0.30, cy + py_off + 0.30, cz - 0.53, M["MANN_Alum_Silver"], 0.5)

    # ==================================================================
    # D. MONUMENTAL 2-STORY DARK CHARCOAL SLATE-TILE LED FEATURE WALL & ELEVATOR (P05, P08!)
    # ==================================================================
    # Stands continuously along East chord of Rotunda (X = -759.90..-759.56, Y = -480.4..-466.8, Z = 0.08..9.44 m)
    # Split cleanly around F1 & F2 brushed-stainless passenger elevator openings at Y = -474.18 .. -472.78!
    mb_hero.add_box(-759.90, -480.40, Z_F1, -759.56, -474.18, Z_R2 - 0.02, M["MANN_Int_Slate_Wall"], uv_scale=0.38)
    mb_hero.add_box(-759.90, -472.78, Z_F1, -759.56, -466.80, Z_R2 - 0.02, M["MANN_Int_Slate_Wall"], uv_scale=0.38)
    # Slate wall between F1 & F2 elevator openings (Z=2.34..4.57) and above F2 elevator (Z=6.83..9.44)
    mb_hero.add_box(-759.90, -474.18, Z_F1 + 2.26, -759.56, -472.78, Z_F2, M["MANN_Int_Slate_Wall"], uv_scale=0.38)
    mb_hero.add_box(-759.90, -474.18, Z_F2 + 2.26, -759.56, -472.78, Z_R2 - 0.02, M["MANN_Int_Slate_Wall"], uv_scale=0.38)
    # Enclosed elevator shaft masonry/drywall walls behind elevator (X = -759.56..-757.40, Y = -474.95..-472.05)
    mb_arch.add_box(-759.56, -474.95, Z_F1, -757.40, -474.80, Z_R2 - 0.02, M["MANN_Int_Plaster"], 0.4)
    mb_arch.add_box(-759.56, -472.20, Z_F1, -757.40, -472.05, Z_R2 - 0.02, M["MANN_Int_Plaster"], 0.4)
    mb_arch.add_box(-757.55, -474.80, Z_F1, -757.40, -472.20, Z_R2 - 0.02, M["MANN_Int_Plaster"], 0.4)

    # F1 ("1") & F2 ("2") Brushed-Stainless Passenger Elevator Entrances (P08!)
    for fl_idx, z_fl in ((1, Z_F1), (2, Z_F2)):
        # Brushed-stainless portal frame (Y = -474.18 .. -472.78, proud 25 mm on West atrium face!)
        mb_hero.add_box(-759.94, -474.22, z_fl, -759.54, -474.08, z_fl + 2.28, M["MANN_Int_Stainless"], 0.5)
        mb_hero.add_box(-759.94, -472.88, z_fl, -759.54, -472.74, z_fl + 2.28, M["MANN_Int_Stainless"], 0.5)
        mb_hero.add_box(-759.94, -474.08, z_fl + 2.16, -759.54, -472.88, z_fl + 2.28, M["MANN_Int_Stainless"], 0.5)
        # Twin center-parting brushed-stainless elevator doors with crisp 8 mm vertical center reveal!
        mb_hero.add_box(-759.84, -474.08, z_fl + 0.008, -759.76, -473.485, z_fl + 2.155, M["MANN_Int_Stainless"], 0.5)
        mb_hero.add_box(-759.84, -473.475, z_fl + 0.008, -759.76, -472.88, z_fl + 2.155, M["MANN_Int_Stainless"], 0.5)
        # Dark elevator floor badge above transom + illuminated stainless hall call panel on right jamb (P08!)
        mb_hero.add_box(-759.95, -473.62, z_fl + 2.34, -759.88, -473.34, z_fl + 2.52, M["MANN_Int_Steel_Dark"], 0.5)
        mb_hero.add_box(-759.96, -473.54, z_fl + 2.39, -759.94, -473.42, z_fl + 2.47, M["MANN_LED_Amber"], 0.5)
        # Flush hall call station (embedded 15 mm into slate wall -> 0 floating!)
        mb_hero.add_box(-759.94, -472.62, z_fl + 0.96, -759.86, -472.44, z_fl + 1.24, M["MANN_Int_Stainless"], 0.5)
        mb_hero.add_cylinder(-759.94, -472.53, z_fl + 1.12, z_fl + 1.16, 0.018, 0.018, 10, M["MANN_LED_Cyan"])
        mb_hero.add_cylinder(-759.94, -472.53, z_fl + 1.03, z_fl + 1.07, 0.018, 0.018, 10, M["MANN_LED_Amber"])

    # F1 Wall-Mounted Building Directory Plaque directly beside Elevator (facing West -X into Rotunda!)
    mb_hero.add_textured_quad_box(-759.88, -471.65, Z_F1 + 1.48, -1.0, 0.0, 0.72, 1.08, 0.045,
                                  M["Tex_Elev_Directory"], M["MANN_Int_Steel_Dark"])

    # 14 Staggered Glowing Cyan / Amber / Emerald Sculptural Horizontal LED Light Bars on Slate Feature Wall (P05!)
    # Embedded cleanly 20 mm into West face of slate wall (X = -759.96..-759.86 -> 0 floating!)
    led_bars = [
        (-478.9, 1.85, 1.45, "MANN_LED_Cyan"),
        (-476.4, 2.55, 1.80, "MANN_LED_Amber"),
        (-471.2, 2.25, 1.65, "MANN_LED_Emerald"),
        (-468.5, 3.05, 1.50, "MANN_LED_Cyan"),
        (-478.2, 3.75, 1.95, "MANN_LED_Amber"),
        (-475.5, 4.45, 1.35, "MANN_LED_Cyan"),
        (-470.4, 4.10, 1.75, "MANN_LED_Amber"),
        (-468.2, 5.15, 1.60, "MANN_LED_Emerald"),
        (-478.6, 5.65, 1.85, "MANN_LED_Cyan"),
        (-475.8, 6.35, 1.55, "MANN_LED_Emerald"),
        (-471.0, 6.05, 1.90, "MANN_LED_Cyan"),
        (-468.6, 7.15, 1.45, "MANN_LED_Amber"),
        (-477.4, 7.55, 2.10, "MANN_LED_Amber"),
        (-473.5, 8.10, 2.25, "MANN_LED_Cyan"),
    ]
    for index, (ly, lz, lw, lmat) in enumerate(led_bars):
        # Recessed brushed-silver housing embedded into slate wall + glowing colored LED bar
        mb_hero.add_box(-759.94, ly - lw * 0.5 - 0.04, lz - 0.065, -759.86, ly + lw * 0.5 + 0.04, lz + 0.065,
                        M["MANN_Alum_Silver"], 0.5)
        materials = (lmat, "MANN_LED_Amber", "MANN_LED_Emerald") if index % 3 == 0 else (lmat, "MANN_LED_Cyan")
        seg = lw / len(materials)
        for k, material in enumerate(materials):
            y0 = ly - lw * 0.5 + k * seg
            mb_hero.add_box(-759.959, y0 + 0.018, lz - 0.026, -759.922,
                            y0 + seg - 0.018, lz + 0.026, M[material], 0.5)
    # Small dark shadow frames in the raking facade, seen in the 2007 rotunda image.
    for y, z, width in ((-478.0, 1.05, 0.58), (-470.3, 1.47, 0.56),
                        (-477.9, 4.95, 0.94), (-469.8, 6.82, 0.84)):
        mb_hero.add_box(-759.927, y - width / 2, z, -759.876,
                        y + width / 2, z + 0.22, M["MANN_Int_Steel_Dark"], 0.5)
        for zz in (z - 0.008, z + 0.220):
            mb_hero.add_box(-759.947, y - width / 2, zz, -759.925,
                            y + width / 2, zz + 0.026, M["MANN_Alum_Silver"], 0.5)

    # ==================================================================
    # E. ICONIC CURVED HONEY-CHERRY WOOD ROTUNDA CONFERENCE POD (MANN 160 — P05, P08!)
    # ==================================================================
    # Sweeping curved honey-cherry wood arc along South-Southwest side of F1 Rotunda (Center (-764.48, -473.48), R = 4.65..4.85 m)
    # Spanning angle 175 deg (West) -> 305 deg (SSE) at Z = 0.08..4.20 m, with:
    #   - 11 vertical brushed-silver standoff rods along the curved exterior atrium face (P08!)
    #   - Curved horizontal brushed-silver reveal bands
    #   - 3 multi-pane clear-glass curved interior windows (Z = 1.08..2.92 m)
    #   - Double glass-and-cherry conference entrance door on East-Southeast chord facing Elevator Lobby!
    r_pod_in = 4.62
    r_pod_out = 4.82
    n_pod = 12
    a_pod0 = math.radians(178.0)
    a_pod1 = math.radians(296.0)
    for k in range(n_pod):
        a0 = a_pod0 + (a_pod1 - a_pod0) * (k / n_pod)
        a1 = a_pod0 + (a_pod1 - a_pod0) * ((k + 1) / n_pod)
        pi0 = (DRUM_CX + r_pod_in * math.cos(a0), DRUM_CY + r_pod_in * math.sin(a0))
        pi1 = (DRUM_CX + r_pod_in * math.cos(a1), DRUM_CY + r_pod_in * math.sin(a1))
        po0 = (DRUM_CX + r_pod_out * math.cos(a0), DRUM_CY + r_pod_out * math.sin(a0))
        po1 = (DRUM_CX + r_pod_out * math.cos(a1), DRUM_CY + r_pod_out * math.sin(a1))

        is_win = 2 <= k <= 9
        if not is_win:
            # Full-height curved honey-cherry wood panel
            mb_hero.add_prism_3d(
                [(po0[0], po0[1], Z_F1), (po1[0], po1[1], Z_F1), (pi1[0], pi1[1], Z_F1), (pi0[0], pi0[1], Z_F1)],
                [(po0[0], po0[1], Z_F1_CEIL), (po1[0], po1[1], Z_F1_CEIL), (pi1[0], pi1[1], Z_F1_CEIL), (pi0[0], pi0[1], Z_F1_CEIL)],
                M["MANN_Int_Cherry"], uv_scale=0.55
            )
        else:
            # Wainscot below window (Z=0.08..1.05), header above window (Z=2.95..4.24), & multi-pane silver-framed clear glass!
            mb_hero.add_prism_3d(
                [(po0[0], po0[1], Z_F1), (po1[0], po1[1], Z_F1), (pi1[0], pi1[1], Z_F1), (pi0[0], pi0[1], Z_F1)],
                [(po0[0], po0[1], 1.05), (po1[0], po1[1], 1.05), (pi1[0], pi1[1], 1.05), (pi0[0], pi0[1], 1.05)],
                M["MANN_Int_Cherry"], uv_scale=0.55
            )
            mb_hero.add_prism_3d(
                [(po0[0], po0[1], 2.95), (po1[0], po1[1], 2.95), (pi1[0], pi1[1], 2.95), (pi0[0], pi0[1], 2.95)],
                [(po0[0], po0[1], Z_F1_CEIL), (po1[0], po1[1], Z_F1_CEIL), (pi1[0], pi1[1], Z_F1_CEIL), (pi0[0], pi0[1], Z_F1_CEIL)],
                M["MANN_Int_Cherry"], uv_scale=0.55
            )
            # Silver window sill, transom (Z=2.12m) & head + clear interior glass!
            for hz in (1.07, 2.12, 2.93):
                mb_hero.add_prism_3d(
                    [(po0[0], po0[1], hz - 0.028), (po1[0], po1[1], hz - 0.028),
                     (pi1[0], pi1[1], hz - 0.028), (pi0[0], pi0[1], hz - 0.028)],
                    [(po0[0], po0[1], hz + 0.028), (po1[0], po1[1], hz + 0.028),
                     (pi1[0], pi1[1], hz + 0.028), (pi0[0], pi0[1], hz + 0.028)],
                    M["MANN_Alum_Silver"], 0.5
                )
            rm = 0.5 * (r_pod_in + r_pod_out)
            g0a = (DRUM_CX + (rm + 0.014) * math.cos(a0), DRUM_CY + (rm + 0.014) * math.sin(a0))
            g1a = (DRUM_CX + (rm + 0.014) * math.cos(a1), DRUM_CY + (rm + 0.014) * math.sin(a1))
            g1b = (DRUM_CX + (rm - 0.014) * math.cos(a1), DRUM_CY + (rm - 0.014) * math.sin(a1))
            g0b = (DRUM_CX + (rm - 0.014) * math.cos(a0), DRUM_CY + (rm - 0.014) * math.sin(a0))
            mb_hero.add_prism_3d([(g0a[0], g0a[1], 1.10), (g1a[0], g1a[1], 1.10), (g1b[0], g1b[1], 1.10), (g0b[0], g0b[1], 1.10)],
                                 [(g0a[0], g0a[1], 2.09), (g1a[0], g1a[1], 2.09), (g1b[0], g1b[1], 2.09), (g0b[0], g0b[1], 2.09)],
                                 M["MANN_Glass_Clear"], 0.4)
            mb_hero.add_prism_3d([(g0a[0], g0a[1], 2.15), (g1a[0], g1a[1], 2.15), (g1b[0], g1b[1], 2.15), (g0b[0], g0b[1], 2.15)],
                                 [(g0a[0], g0a[1], 2.90), (g1a[0], g1a[1], 2.90), (g1b[0], g1b[1], 2.90), (g0b[0], g0b[1], 2.90)],
                                 M["MANN_Glass_Clear"], 0.4)

        # Signature Vertical Brushed-Silver Standoff Rod + 3 wall brackets on atrium face of curved cherry pod (P08!)
        rx = DRUM_CX + (r_pod_in - 0.06) * math.cos(a0)
        ry = DRUM_CY + (r_pod_in - 0.06) * math.sin(a0)
        mb_hero.add_cylinder(rx, ry, Z_F1, Z_F1_CEIL - 0.04, 0.020, 0.020, 10, M["MANN_Alum_Silver"])
        for bz in (0.65, 2.12, 3.65):
            bx_w = DRUM_CX + (r_pod_in + 0.02) * math.cos(a0)
            by_w = DRUM_CY + (r_pod_in + 0.02) * math.sin(a0)
            mb_hero.add_horiz_cyl((rx, ry, bz), (bx_w, by_w, bz), 0.012, 8, M["MANN_Alum_Silver"])

    # Back enclosing walls of MANN 160 Conference Room (seamlessly meeting curved cherry arc at X=-762.45!)
    add_door_wall_x(mb_arch, M, -769.25, -482.50, -473.50, Z_F1, Z_F1_CEIL, doors=[], mat_wall=M["MANN_Int_Plaster"])
    add_door_wall_y(mb_arch, M, -482.50, -769.25, -762.45, Z_F1, Z_F1_CEIL, doors=[], mat_wall=M["MANN_Int_Plaster"])
    add_door_wall_x(mb_arch, M, -762.45, -482.50, -477.55, Z_F1, Z_F1_CEIL, doors=[(-481.20, -479.80)], mat_wall=M["MANN_Int_Cherry"])

    # ==================================================================
    # F. SCULPTURAL OPEN-RISER NW ATRIUM STAIRCASE (P06!) & SW W6 FIRE STAIRWELL
    #    BOTH verified >= 2.50 m headroom & 100% grounded stringers/columns!
    # ==================================================================
    # 1. NW Atrium Sculptural Staircase (P06!):
    #    Flight 1: rises North along X = -775.40 (width 1.56 m, X in [-776.18, -774.62]) from Y = -471.40 (Z=0.08m) -> Y = -467.80 (Z=2.32m), 11 maple treads!
    #    Mid-Landing: X in [-776.25, -772.80], Y in [-467.80, -465.95], Z = 2.16..2.32 m, supported by 2 grounded dark-steel columns down to F1 slab!
    #    Flight 2: rises East/South? Wait — let's make it rise cleanly EAST from mid-landing (-774.20 -> -770.80) OR continue NORTH?
    #    Check NW Stair void: X in [-779.2, -771.2], Y in [-474.0, -459.5], and F2 finger landing is at X = -773.30..-769.60, Y = -467.40..-463.80!
    #    AWESOME!! So:
    #      - Flight 1 rises NORTH along X = -776.00 (X in [-776.78, -775.22]) from Y = -471.80 (Z=0.08) -> Y = -468.20 (Z=2.32), 11 treads!
    #      - Mid-Landing at X in [-776.85, -774.95], Y in [-468.20, -464.70], Z = 2.16..2.32 m (grounded on 2 heavy steel columns down to Z=0.08!)
    #      - Flight 2 turns 90 deg EAST from X = -774.95 (Z=2.32) -> X = -771.65? Wait: F2 finger starts at X = -773.30!
    #        Let's put F2 finger at X = -772.10..-769.00, Y = -467.40..-463.80, and Mid-Landing at X = -777.00..-775.40, Y = -467.40..-464.50!
    #        Then Flight 2 spans X = -775.40 -> -772.10 (3.30 m run = 11 treads @ 0.30 m tread, 0.204 m rise!) landing FLUSH onto F2 finger at X=-772.10, Z=4.57 m!!
    #    Check headroom: above Flight 1, Mid-Landing, AND Flight 2 is OPEN DOUBLE-HEIGHT ATRIUM up to Z = 9.46 m -> headroom >= 4.85 m!!
    #    Let's trim F2 finger box cleanly to X = -772.10..-769.00 (already built above at -773.30 -> wait: let's match Flight 2 end to X = -773.25!
    #    Mid-Landing at X = -778.10..-776.55 -> Flight 2 runs X = -776.55 -> -773.25 (3.30 m run = 11 treads!), landing FLUSH into F2 finger X = -773.30!!)
    #    Check West wall X at Y = -466.0: west_x_at_y(-466.0) = -779.04! So X = -778.25 is 0.79 m inside the NW curtain wall — right beside the sunlit glazing just like P06!!
    st_x0, st_x1 = -778.15, -776.60   # Flight 1 X range (1.55 m wide, 0.85 m clear of NW curtain wall!)
    st_y0, st_y1 = -471.50, -468.20   # Flight 1 Y run (3.30 m = 11 steps @ 0.30 m!)
    z_mid = 2.32
    # Flight 1 twin heavy diagonal steel box stringers (grounded into F1 slab Z=0.06 & mid-landing Z=2.32!)
    for sx in (st_x0 + 0.14, st_x1 - 0.14):
        pts_b = [(sx - 0.055, st_y0 - 0.10, Z_F1), (sx + 0.055, st_y0 - 0.10, Z_F1),
                 (sx + 0.055, st_y1 + 0.10, z_mid - 0.28), (sx - 0.055, st_y1 + 0.10, z_mid - 0.28)]
        pts_t = [(sx - 0.055, st_y0 - 0.10, Z_F1 + 0.28), (sx + 0.055, st_y0 - 0.10, Z_F1 + 0.28),
                 (sx + 0.055, st_y1 + 0.10, z_mid), (sx - 0.055, st_y1 + 0.10, z_mid)]
        mb_hero.add_prism_3d(pts_b, pts_t, M["MANN_Int_Steel_Dark"], 0.4)
    # 11 thick natural maple open treads + steel riser brackets
    for k in range(11):
        ty0 = st_y0 + k * 0.30
        tz = Z_F1 + (k + 1) * ((z_mid - Z_F1) / 11.0)
        mb_hero.add_box(st_x0, ty0, tz - 0.055, st_x1, ty0 + 0.31, tz, M["MANN_Int_Maple"], 0.6)
        for sx in (st_x0 + 0.14, st_x1 - 0.14):
            mb_hero.add_box(sx - 0.04, ty0 + 0.06, tz - 0.20, sx + 0.04, ty0 + 0.24, tz - 0.05, M["MANN_Int_Steel_Dark"], 0.5)
    # Flight 1 Double Tubular Brushed-Aluminum Handrails + Wire-Mesh Balustrades (P06!)
    for sx in (st_x0 + 0.03, st_x1 - 0.03):
        for k in (0, 3, 6, 9, 10):
            py = st_y0 + k * 0.30 + 0.15
            pz = Z_F1 + (k + 1) * ((z_mid - Z_F1) / 11.0)
            mb_hero.add_cylinder(sx, py, pz - 0.02, pz + 1.05, 0.020, 0.020, 10, M["MANN_Alum_Silver"])
        for h_off in (0.90, 1.05, 0.14):
            mb_hero.add_horiz_cyl((sx, st_y0 + 0.12, Z_F1 + 0.20 + h_off),
                                  (sx, st_y1 - 0.05, z_mid + h_off), 0.022 if h_off > 0.5 else 0.015, 10, M["MANN_Alum_Silver"])
        # Sloped wire-mesh panel along Flight 1
        mb_hero.add_prism_3d(
            [(sx - 0.007, st_y0 + 0.15, Z_F1 + 0.34), (sx + 0.007, st_y0 + 0.15, Z_F1 + 0.34),
             (sx + 0.007, st_y1 - 0.05, z_mid + 0.14), (sx - 0.007, st_y1 - 0.05, z_mid + 0.14)],
            [(sx - 0.007, st_y0 + 0.15, Z_F1 + 1.08), (sx + 0.007, st_y0 + 0.15, Z_F1 + 1.08),
             (sx + 0.007, st_y1 - 0.05, z_mid + 0.88), (sx - 0.007, st_y1 - 0.05, z_mid + 0.88)],
            M["MANN_Int_Wire_Mesh"], 1.0
        )

    # Mid-Landing Platform (X in [-778.20, -776.55], Y in [-468.20, -465.20], Z = 2.14..2.32 m) + 2 Grounded Steel Columns!
    mb_hero.add_box(-778.20, -468.20, z_mid - 0.18, -776.55, -465.20, z_mid, M["MANN_Int_Steel_Dark"], 0.4)
    mb_hero.add_box(-778.18, -468.18, z_mid, -776.57, -465.22, z_mid + 0.025, M["MANN_Int_Maple"], 0.5)
    for cx, cy in ((-778.00, -468.00), (-778.00, -465.40), (-776.72, -465.40)):
        mb_hero.add_cylinder(cx, cy, Z_F1 - 0.01, z_mid - 0.16, 0.085, 0.085, 14, M["MANN_Int_Steel_Dark"])
        mb_hero.add_cylinder(cx, cy, Z_F1 - 0.005, Z_F1 + 0.03, 0.14, 0.14, 14, M["MANN_Int_Steel_Dark"])
    add_guardrail_run(mb_hero, M, [(-778.14, -468.15), (-778.14, -465.26), (-776.60, -465.26)], z_mid + 0.02, height=1.05)

    # Flight 2: rises EAST from Mid-Landing X = -776.55 (Z=2.32m) -> F2 Finger X = -773.25 (Z=4.57m), Y in [-466.90, -465.35]!
    f2_y0, f2_y1 = -466.90, -465.35
    f2_x0, f2_x1 = -776.55, -773.25
    for sy in (f2_y0 + 0.14, f2_y1 - 0.14):
        pts_b = [(f2_x0 - 0.08, sy - 0.055, z_mid - 0.26), (f2_x1 + 0.10, sy - 0.055, Z_F2 - 0.28),
                 (f2_x1 + 0.10, sy + 0.055, Z_F2 - 0.28), (f2_x0 - 0.08, sy + 0.055, z_mid - 0.26)]
        pts_t = [(f2_x0 - 0.08, sy - 0.055, z_mid + 0.02), (f2_x1 + 0.10, sy - 0.055, Z_F2),
                 (f2_x1 + 0.10, sy + 0.055, Z_F2), (f2_x0 - 0.08, sy + 0.055, z_mid + 0.02)]
        mb_hero.add_prism_3d(pts_b, pts_t, M["MANN_Int_Steel_Dark"], 0.4)
    for k in range(11):
        tx0 = f2_x0 + k * 0.30
        tz = z_mid + (k + 1) * ((Z_F2 - z_mid) / 11.0)
        mb_hero.add_box(tx0, f2_y0, tz - 0.055, tx0 + 0.31, f2_y1, tz, M["MANN_Int_Maple"], 0.6)
        for sy in (f2_y0 + 0.14, f2_y1 - 0.14):
            mb_hero.add_box(tx0 + 0.06, sy - 0.04, tz - 0.20, tx0 + 0.24, sy + 0.04, tz - 0.05, M["MANN_Int_Steel_Dark"], 0.5)
    for sy in (f2_y0 + 0.03, f2_y1 - 0.03):
        for k in (0, 3, 6, 9, 10):
            px = f2_x0 + k * 0.30 + 0.15
            pz = z_mid + (k + 1) * ((Z_F2 - z_mid) / 11.0)
            mb_hero.add_cylinder(px, sy, pz - 0.02, pz + 1.05, 0.020, 0.020, 10, M["MANN_Alum_Silver"])
        for h_off in (0.90, 1.05, 0.14):
            mb_hero.add_horiz_cyl((f2_x0 + 0.12, sy, z_mid + 0.20 + h_off),
                                  (f2_x1 - 0.05, sy, Z_F2 + h_off), 0.022 if h_off > 0.5 else 0.015, 10, M["MANN_Alum_Silver"])
        mb_hero.add_prism_3d(
            [(f2_x0 + 0.15, sy - 0.007, z_mid + 0.34), (f2_x1 - 0.05, sy - 0.007, Z_F2 + 0.14),
             (f2_x1 - 0.05, sy + 0.007, Z_F2 + 0.14), (f2_x0 + 0.15, sy + 0.007, z_mid + 0.34)],
            [(f2_x0 + 0.15, sy - 0.007, z_mid + 1.08), (f2_x1 - 0.05, sy - 0.007, Z_F2 + 0.88),
             (f2_x1 - 0.05, sy + 0.007, Z_F2 + 0.88), (f2_x0 + 0.15, sy + 0.007, z_mid + 1.08)],
            M["MANN_Int_Wire_Mesh"], 1.0
        )

    # 2. SW W6 Enclosed Fire Egress Stairwell (X in [-773.6, -769.65], Y in [-505.95, -502.45])
    #    Switchback steel pan stair rising cleanly inside the F2 cutout (headroom >= 2.85 m!)
    #    Enclosing walls on North (-502.40), South (-506.00) & East (-769.60) w/ F1 & F2 fire doors!
    add_door_wall_y(mb_arch, M, -502.40, -773.60, -769.60, Z_F1, Z_F2_CEIL, doors=[], mat_wall=M["MANN_Int_Plaster"])
    add_door_wall_y(mb_arch, M, -506.00, -773.60, -769.60, Z_F1, Z_F2_CEIL, doors=[], mat_wall=M["MANN_Int_Plaster"])
    add_door_wall_x(mb_arch, M, -769.60, -506.00, -502.40, Z_F1, Z_F1_CEIL, doors=[(-505.45, -504.40)])
    add_door_wall_x(mb_arch, M, -769.60, -506.00, -502.40, Z_F2, Z_F2_CEIL, doors=[(-503.95, -502.90)])
    # Lower flight (Y in [-505.75, -504.35], rising West from X=-770.20 Z=0.08 -> X=-772.40 Z=2.32, 10 steps)
    for k in range(10):
        tx = -770.20 - k * 0.22
        tz = Z_F1 + (k + 1) * ((2.32 - Z_F1) / 10.0)
        mb_arch.add_box(tx - 0.24, -505.75, tz - 0.23, tx, -504.35, tz, M["MANN_Concrete"], 0.5)
    # Mid-landing at West end (X in [-773.50, -772.38], Y in [-505.85, -502.55], Z=2.14..2.32) grounded on steel posts!
    mb_arch.add_box(-773.50, -505.85, 2.14, -772.38, -502.55, 2.32, M["MANN_Concrete"], 0.4)
    mb_arch.add_cylinder(-772.50, -502.75, Z_F1 - 0.01, 2.16, 0.06, 0.06, 10, M["MANN_Int_Steel_Dark"])
    mb_arch.add_cylinder(-773.35, -502.75, Z_F1 - 0.01, 2.16, 0.06, 0.06, 10, M["MANN_Int_Steel_Dark"])
    # Upper flight (Y in [-504.05, -502.65], rising East from X=-772.40 Z=2.32 -> X=-769.65 Z=4.57, 11 steps!)
    for k in range(11):
        tx = -772.40 + k * 0.25
        tz = 2.32 + (k + 1) * ((Z_F2 - 2.32) / 11.0)
        mb_arch.add_box(tx, -504.05, tz - 0.22, tx + 0.26, -502.65, tz, M["MANN_Concrete"], 0.5)
    # Center steel handrail divider with grounded vertical stanchion posts!
    mb_arch.add_horiz_cyl((-770.20, -504.25, 1.05), (-772.40, -504.25, 3.25), 0.02, 10, M["MANN_Int_Stainless"])
    mb_arch.add_cylinder(-770.30, -504.25, Z_F1, 1.12, 0.018, 0.018, 8, M["MANN_Int_Stainless"])
    mb_arch.add_cylinder(-772.30, -504.25, 2.15, 3.22, 0.018, 0.018, 8, M["MANN_Int_Stainless"])
    mb_arch.add_horiz_cyl((-772.40, -503.98, 3.25), (-769.75, -503.98, 5.50), 0.02, 10, M["MANN_Int_Stainless"])
    mb_arch.add_cylinder(-772.30, -503.98, 2.25, 3.30, 0.018, 0.018, 8, M["MANN_Int_Stainless"])
    mb_arch.add_cylinder(-769.85, -503.98, 4.35, 5.46, 0.018, 0.018, 8, M["MANN_Int_Stainless"])
    # Grounded F1 interior West wall of North Brick Tower (X = -765.50, Y = -463.4..-458.5) hosting Lobby Dedication Plaque!
    add_door_wall_x(mb_arch, M, -765.50, -463.40, -458.50, Z_F1, Z_F1_CEIL, doors=[], mat_wall=M["MANN_Int_Plaster"])

    # ==================================================================
    # G. INTERIOR PARTITION WALLS (FLOOR 1 & FLOOR 2 ROOMS — 0 GLAZING INTERSECTIONS!)
    # ==================================================================
    # --- FLOOR 1 PARTITIONS ---
    # East Corridor Divider separating East Labs (153, 154, 166) from Rotunda / Spine (X = -759.65, South of Slate Wall)
    add_door_wall_x(mb_arch, M, -759.65, -504.10, -480.42, Z_F1, Z_F1_CEIL,
                    doors=[(-498.20, -497.00), (-484.20, -483.00)], mat_wall=M["MANN_Int_Plaster"])
    # East Corridor North of Slate Wall (X = -759.65, Y = -466.78 .. -460.75) -> door to NE Lab 153
    add_door_wall_x(mb_arch, M, -759.65, -466.78, -460.75, Z_F1, Z_F1_CEIL,
                    doors=[(-465.20, -464.00)], mat_wall=M["MANN_Int_Plaster"])
    # Dividers between East 1-story Lab Wings (flush into East courtyard corners -> 0 exposed brick slivers!)
    add_door_wall_y(mb_arch, M, -470.50, -759.55, -747.85, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])
    add_door_wall_y(mb_arch, M, -473.65, -759.55, -747.85, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])
    add_door_wall_y(mb_arch, M, -485.80, -759.55, -750.95, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])
    add_door_wall_y(mb_arch, M, -488.85, -759.55, -750.95, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])
    add_door_wall_y(mb_arch, M, -501.05, -759.55, -750.95, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])
    add_door_wall_y(mb_arch, M, -504.10, -759.55, -750.95, Z_F1, Z_F1_CEIL1, doors=[(-756.40, -755.20)])

    # F1 Men's & Women's Multi-Stall ADA Restrooms (X = -767.60..-759.75, Y = -496.80..-488.60)
    # West corridor wall facing West Spine Corridor (doors into Men's N & Women's S!), tiled inside on all 4 walls!
    add_door_wall_x(mb_arch, M, -767.60, -496.80, -488.60, Z_F1, Z_F1_CEIL,
                    doors=[(-495.80, -494.75), (-490.80, -489.75)], mat_wall=M["MANN_Int_Slate_Teal"])
    add_door_wall_y(mb_arch, M, -488.60, -767.60, -759.75, Z_F1, Z_F1_CEIL, doors=[])
    add_door_wall_y(mb_arch, M, -492.70, -767.60, -759.75, Z_F1, Z_F1_CEIL, doors=[])  # Men's / Women's divider
    add_door_wall_y(mb_arch, M, -496.80, -767.60, -759.75, Z_F1, Z_F1_CEIL, doors=[])
    # 4-Wall Glossy White Subway Tile Liners inside F1 Men's (-492.62..-488.68) & Women's (-496.72..-492.78)
    # Split West wall tile cleanly around restroom doorways (-490.80..-489.75 and -495.80..-494.75)!
    for (ry0, ry1, dy0, dy1) in ((-492.60, -488.70, -490.82, -489.73), (-496.70, -492.80, -495.82, -494.73)):
        mb_arch.add_box(-767.50, ry0 + 0.02, Z_F1, -767.47, dy0, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.50, dy1, Z_F1, -767.47, ry1 - 0.02, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.50, dy0, Z_F1 + 2.15, -767.47, dy1, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-759.86, ry0 + 0.02, Z_F1, -759.83, ry1 - 0.02, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.45, ry0, Z_F1, -759.88, ry0 + 0.03, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.45, ry1 - 0.03, Z_F1, -759.88, ry1, Z_F1 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)

    # F1 West Research Offices along W5/W3 (leaving clear 2.4 m wide N-S Spine Corridor X = -770.2..-767.7!)
    add_door_wall_x(mb_arch, M, -770.20, -502.30, -483.20, Z_F1, Z_F1_CEIL,
                    doors=[(-498.50, -497.45), (-491.80, -490.75), (-486.00, -484.95)])
    add_door_wall_y(mb_arch, M, -494.50, -774.20, -770.20, Z_F1, Z_F1_CEIL, doors=[])
    add_door_wall_y(mb_arch, M, -488.20, -774.60, -770.20, Z_F1, Z_F1_CEIL, doors=[])

    # --- FLOOR 2 PARTITIONS (PARI Admin 225/225H, Research Suite 266, F2 Restrooms, P07 Slate-Teal Accent Walls!) ---
    # East-Central Corridor Wall (X = -759.65, South of Slate Wall & North of Slate Wall, clad in P07 Slate-Teal on West Bridge face!)
    add_door_wall_x(mb_arch, M, -759.65, -511.40, -480.42, Z_F2, Z_F2_CEIL,
                    doors=[(-507.60, -506.40), (-499.00, -497.80), (-485.00, -483.80)], mat_wall=M["MANN_Int_Slate_Teal"])
    add_door_wall_x(mb_arch, M, -759.65, -466.78, -461.05, Z_F2, Z_F2_CEIL,
                    doors=[(-465.20, -464.00)], mat_wall=M["MANN_Int_Slate_Teal"])
    # Dividers inside East-Central F2 Suites (225 Boardroom door moved East of 75" PARI HDTV!)
    add_door_wall_y(mb_arch, M, -486.00, -759.55, -751.30, Z_F2, Z_F2_CEIL, doors=[(-753.10, -752.00)])
    add_door_wall_y(mb_arch, M, -496.50, -759.55, -751.30, Z_F2, Z_F2_CEIL, doors=[(-756.20, -755.10)])
    add_door_wall_y(mb_arch, M, -504.20, -759.55, -751.30, Z_F2, Z_F2_CEIL, doors=[(-756.20, -755.10)])

    # Stacked F2 Men's & Women's ADA Restrooms (X = -767.60..-759.75, Y = -496.80..-488.60, Z = 4.57..8.68 m)
    add_door_wall_x(mb_arch, M, -767.60, -496.80, -488.60, Z_F2, Z_F2_CEIL,
                    doors=[(-495.80, -494.75), (-490.80, -489.75)], mat_wall=M["MANN_Int_Slate_Teal"])
    add_door_wall_y(mb_arch, M, -488.60, -767.60, -759.75, Z_F2, Z_F2_CEIL, doors=[])
    add_door_wall_y(mb_arch, M, -492.70, -767.60, -759.75, Z_F2, Z_F2_CEIL, doors=[])
    add_door_wall_y(mb_arch, M, -496.80, -767.60, -759.75, Z_F2, Z_F2_CEIL, doors=[])
    for (ry0, ry1, dy0, dy1) in ((-492.60, -488.70, -490.82, -489.73), (-496.70, -492.80, -495.82, -494.73)):
        mb_arch.add_box(-767.50, ry0 + 0.02, Z_F2, -767.47, dy0, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.50, dy1, Z_F2, -767.47, ry1 - 0.02, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.50, dy0, Z_F2 + 2.15, -767.47, dy1, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-759.86, ry0 + 0.02, Z_F2, -759.83, ry1 - 0.02, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.45, ry0, Z_F2, -759.88, ry0 + 0.03, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)
        mb_arch.add_box(-767.45, ry1 - 0.03, Z_F2, -759.88, ry1, Z_F2 + 2.45, M["MANN_Int_Subway_Tile"], 0.5)

    return [mb_arch.build(coll, root), mb_hero.build(coll, root)]


# ==============================================================================
# 5. FURNITURE, LABS, P07 LOUNGE, ADA RESTROOMS & LIGHTING
# ==============================================================================
def add_ergo_chair(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                   cx: float, cy: float, z0: float, yaw: float, seat_mat=None):
    """Grounded 5-star rolling ergonomic office/conference chair (zero floating spokes!)."""
    sm = seat_mat or M["MANN_Int_Leather_Dark"]
    # Grounded central caster hub + 5 spoke legs resting solidly on floor z0
    mb.add_cylinder(cx, cy, z0, z0 + 0.09, 0.045, 0.045, 10, M["MANN_Int_Steel_Dark"])
    for k in range(5):
        a = yaw + 2.0 * math.pi * k / 5
        ex, ey = cx + 0.27 * math.cos(a), cy + 0.27 * math.sin(a)
        mb.add_horiz_cyl((cx, cy, z0 + 0.055), (ex, ey, z0 + 0.042), 0.018, 8, M["MANN_Int_Steel_Dark"])
        mb.add_cylinder(ex, ey, z0, z0 + 0.05, 0.024, 0.024, 8, M["MANN_Int_Steel_Dark"])
    # Pneumatic chrome pedestal + beveled cushioned seat + contoured backrest + armrests
    mb.add_cylinder(cx, cy, z0 + 0.08, z0 + 0.45, 0.026, 0.026, 10, M["MANN_Int_Chrome"])
    mb.add_beveled_box(cx, cy, z0 + 0.47, 0.48, 0.46, 0.075, yaw, sm, bevel_w=0.025)
    bx, by = cx - 0.21 * math.cos(yaw), cy - 0.21 * math.sin(yaw)
    mb.add_rotated_box(bx, by, z0 + 0.56, 0.05, 0.14, 0.22, yaw, M["MANN_Int_Steel_Dark"])
    mb.add_beveled_box(bx, by, z0 + 0.76, 0.07, 0.46, 0.46, yaw, sm, bevel_w=0.022)
    # T-armrests grounded into seat underside
    for side in (-1.0, 1.0):
        ax = cx - side * 0.23 * math.sin(yaw)
        ay = cy + side * 0.23 * math.cos(yaw)
        mb.add_rotated_box(ax, ay, z0 + 0.56, 0.035, 0.035, 0.18, yaw, M["MANN_Int_Steel_Dark"])
        mb.add_beveled_box(ax, ay, z0 + 0.65, 0.24, 0.055, 0.032, yaw, M["MANN_Int_Steel_Dark"], bevel_w=0.008)


def add_4leg_chair(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                   cx: float, cy: float, z0: float, yaw: float, seat_mat=None):
    """Grounded 4-leg modern institutional café / seminar chair."""
    sm = seat_mat or M["MANN_Int_Seat_White"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    for lx in (-0.19, 0.19):
        for ly in (-0.19, 0.19):
            px = cx + lx * ca - ly * sa
            py = cy + lx * sa + ly * ca
            mb.add_cylinder(px, py, z0, z0 + 0.45, 0.015, 0.015, 8, M["MANN_Int_Chrome"])
    mb.add_beveled_box(cx, cy, z0 + 0.46, 0.44, 0.44, 0.05, yaw, sm, bevel_w=0.018)
    bx, by = cx - 0.20 * ca, cy - 0.20 * sa
    mb.add_rotated_box(bx, by, z0 + 0.62, 0.03, 0.36, 0.34, yaw, M["MANN_Int_Chrome"])
    mb.add_beveled_box(bx, by, z0 + 0.72, 0.05, 0.42, 0.32, yaw, sm, bevel_w=0.016)


def add_swivel_barstool(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                        cx: float, cy: float, z0: float, yaw: float):
    """P07 signature sculpted white swivel barstool on brushed-chrome pedestal + 4-spoke footrest ring!"""
    mb.add_cylinder(cx, cy, z0, z0 + 0.036, 0.20, 0.19, 14, M["MANN_Int_Chrome"])
    mb.add_cylinder(cx, cy, z0 + 0.008, z0 + 0.74, 0.026, 0.026, 12, M["MANN_Int_Chrome"])
    # Footrest ring connected by 4 radial spokes to pedestal (zero floating!)
    for k in range(4):
        a = k * math.pi * 0.5
        mb.add_horiz_cyl((cx, cy, z0 + 0.28), (cx + 0.18 * math.cos(a), cy + 0.18 * math.sin(a), z0 + 0.28),
                         0.011, 8, M["MANN_Int_Chrome"])
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        mb.add_horiz_cyl((cx + 0.18 * math.cos(a0), cy + 0.18 * math.sin(a0), z0 + 0.28),
                         (cx + 0.18 * math.cos(a1), cy + 0.18 * math.sin(a1), z0 + 0.28), 0.012, 8, M["MANN_Int_Chrome"])
    mb.add_beveled_box(cx, cy, z0 + 0.74, 0.40, 0.38, 0.06, yaw, M["MANN_Int_Seat_White"], bevel_w=0.022)
    bx, by = cx - 0.17 * math.cos(yaw), cy - 0.17 * math.sin(yaw)
    mb.add_beveled_box(bx, by, z0 + 0.90, 0.06, 0.38, 0.28, yaw, M["MANN_Int_Seat_White"], bevel_w=0.02)


def add_potted_plant(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                     cx: float, cy: float, z0: float, scale: float = 1.0):
    """P07/P08 modern cylindrical brushed-aluminum planter with soil & layered green foliage."""
    r = 0.22 * scale
    h = 0.48 * scale
    mb.add_cylinder(cx, cy, z0, z0 + h, r * 0.85, r, 14, M["MANN_Alum_Silver"])
    mb.add_cylinder(cx, cy, z0 + h - 0.04, z0 + h - 0.005, r * 0.92, r * 0.92, 12, M["MANN_Int_Walnut"])
    # Grounded central stem deeply anchored inside planter pot (0 SAT & 100% grounded!)
    mb.add_cylinder(cx, cy, z0 + 0.14 * scale, z0 + h + 0.58 * scale, 0.024 * scale, 0.016 * scale, 8, M["MANN_Int_Walnut"])
    for k in range(5):
        a = 2.0 * math.pi * k / 5
        fx = cx + 0.14 * scale * math.cos(a)
        fy = cy + 0.14 * scale * math.sin(a)
        mb.add_horiz_cyl((cx, cy, z0 + h + 0.30 * scale), (fx, fy, z0 + h + 0.52 * scale), 0.012 * scale, 6, M["MANN_Int_Walnut"])
        j = 1.0 + 0.04 * (k - 2)
        mb.add_uv_sphere(fx, fy, z0 + h + (0.56 + 0.014 * k) * scale, 0.16 * j * scale, 0.155 * scale, 0.148 * j * scale, M["MANN_Int_Foliage"], 16, 12)
    mb.add_uv_sphere(cx, cy, z0 + h + 0.74 * scale, 0.19 * scale, 0.185 * scale, 0.175 * scale, M["MANN_Int_Foliage"], 16, 12)


def add_desk_workstation(mb: MeshBuilder, M: dict[str, bpy.types.Material],
                         cx: float, cy: float, z0: float, yaw: float,
                         w: float = 1.60, d: float = 0.76, screen_mat=None):
    """Grounded research desk / workstation with dual monitors, keyboard & ergonomic chair."""
    sm = screen_mat or M["Tex_Telemetry_Screen"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    # 4 grounded steel legs + modesty panel + maple/walnut desktop
    for lx in (-w * 0.45, w * 0.45):
        for ly in (-d * 0.42, d * 0.42):
            px, py = cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
            mb.add_cylinder(px, py, z0, z0 + 0.73, 0.022, 0.022, 8, M["MANN_Int_Steel_Dark"])
    mb.add_beveled_box(cx, cy, z0 + 0.745, w, d, 0.036, yaw, M["MANN_Int_Maple"], bevel_w=0.008)
    # Drawer pedestal under right side (grounded!)
    px_d = cx + (w * 0.34) * ca
    py_d = cy + (w * 0.34) * sa
    mb.add_rotated_box(px_d, py_d, z0 + 0.36, 0.42, d * 0.84, 0.72, yaw, M["MANN_Int_Walnut"])
    # Dual monitors on grounded bases facing +local_Y (outward normal = (-sa, ca) -> viewer on +Y side!)
    nx, ny = -sa, ca
    for mx_off in (-0.29, 0.29):
        mx = cx + mx_off * ca - (-0.18) * sa
        my = cy + mx_off * sa + (-0.18) * ca
        mb.add_rotated_box(mx, my, z0 + 0.775, 0.18, 0.14, 0.02, yaw, M["MANN_Int_Steel_Dark"])
        mb.add_cylinder(mx, my, z0 + 0.78, z0 + 1.00, 0.018, 0.018, 8, M["MANN_Int_Steel_Dark"])
        mb.add_textured_quad_box(mx, my, z0 + 1.06, nx, ny, 0.52, 0.30, 0.032, sm, M["MANN_Int_Steel_Dark"])
    # Keyboard on desk
    kx, ky = cx + (-0.08) * sa * (-1), cy + 0.08 * ca
    mb.add_rotated_box(kx, ky, z0 + 0.77, 0.42, 0.14, 0.015, yaw, M["MANN_Int_Steel_Dark"])
    # Chair facing desk (-local_Y = yaw - pi/2)
    chx, chy = cx - 0.56 * sa, cy + 0.56 * ca
    add_ergo_chair(mb, M, chx, chy, z0, yaw - math.pi * 0.5)


def add_restroom_suite(mb: MeshBuilder, M: dict[str, bpy.types.Material], z0: float):
    """Museum-grade F1 & F2 Men's (-492.6..-488.7) & Women's (-496.7..-492.8) ADA Restrooms:
    4-wall subway tile, granite vanity w/ 5-wall hollowed porcelain sinks & chrome gooseneck faucets,
    mirrors, flush stainless dispensers & dryers, concave wall-hung porcelain urinals w/ Sloan flushometers
    & privacy screens (Men's), barrel-hinged stalls w/ smooth 24-seg porcelain toilets & wall-flanged ADA grab bars!"""
    # Men's Restroom (North: Y in [-492.60, -488.70]) & Women's Restroom (South: Y in [-496.70, -492.80])
    for is_mens, ry0, ry1 in ((True, -492.60, -488.70), (False, -496.70, -492.80)):
        # 1. Granite Vanity Counter along South wall of Men's (Y = ry0+0.03..ry0+0.63) / North wall of Women's (Y = ry1-0.63..ry1-0.03)
        vy_wall = (ry0 + 0.03) if is_mens else (ry1 - 0.03)
        v_dir = +1.0 if is_mens else -1.0  # direction into room from vanity wall
        vx0, vx1 = -766.20, -763.50
        # Vanity lower cabinet stopping below sink basins (z0..z0+0.64) + front apron skirt (0 wood poking into porcelain sinks!)
        vy_a = min(vy_wall, vy_wall + v_dir * 0.58)
        vy_b = max(vy_wall, vy_wall + v_dir * 0.58)
        mb.add_box(vx0, vy_a, z0, vx1, vy_b, z0 + 0.64, M["MANN_Int_Walnut"], 0.5)
        vy_front0 = (vy_b - 0.05) if is_mens else vy_a
        vy_front1 = vy_b if is_mens else (vy_a + 0.05)
        mb.add_box(vx0, vy_front0, z0 + 0.64, vx1, vy_front1, z0 + 0.78, M["MANN_Int_Walnut"], 0.5)
        mb.add_box(vx0, vy_a, z0 + 0.64, vx0 + 0.05, vy_b, z0 + 0.78, M["MANN_Int_Walnut"], 0.5)
        mb.add_box(vx1 - 0.05, vy_a, z0 + 0.64, vx1, vy_b, z0 + 0.78, M["MANN_Int_Walnut"], 0.5)
        # Granite countertop split around 2 hollowed oval/rect porcelain basins at sx = -765.50, -764.20
        sink_xs = (-765.50, -764.20)
        # Back & front granite strips + 3 bridge strips between/outside sinks -> 100% hollow basin cavity!
        sy_c = vy_wall + v_dir * 0.30
        mb.add_box(vx0, vy_a, z0 + 0.78, vx1, sy_c - 0.19, z0 + 0.85, M["MANN_Int_Granite"], 0.5)
        mb.add_box(vx0, sy_c + 0.19, z0 + 0.78, vx1, vy_b, z0 + 0.85, M["MANN_Int_Granite"], 0.5)
        mb.add_box(vx0, sy_c - 0.19, z0 + 0.78, sink_xs[0] - 0.24, sy_c + 0.19, z0 + 0.85, M["MANN_Int_Granite"], 0.5)
        mb.add_box(sink_xs[0] + 0.24, sy_c - 0.19, z0 + 0.78, sink_xs[1] - 0.24, sy_c + 0.19, z0 + 0.85, M["MANN_Int_Granite"], 0.5)
        mb.add_box(sink_xs[1] + 0.24, sy_c - 0.19, z0 + 0.78, vx1, sy_c + 0.19, z0 + 0.85, M["MANN_Int_Granite"], 0.5)
        # Granite backsplash embedded cleanly into vanity wall
        mb.add_box(vx0, vy_wall - 0.015 if is_mens else vy_wall - 0.025, z0 + 0.85,
                   vx1, vy_wall + 0.025 if is_mens else vy_wall + 0.015, z0 + 0.98, M["MANN_Int_Granite"], 0.5)
        for sx in sink_xs:
            # 5-wall hollowed porcelain basin (floor overlaps walls by 20 mm -> 0 SAT & 100% bonded!)
            mb.add_box(sx - 0.23, sy_c - 0.18, z0 + 0.66, sx + 0.23, sy_c + 0.18, z0 + 0.70, M["MANN_Int_Porcelain"], 0.5)
            mb.add_box(sx - 0.24, sy_c - 0.19, z0 + 0.67, sx - 0.21, sy_c + 0.19, z0 + 0.855, M["MANN_Int_Porcelain"], 0.5)
            mb.add_box(sx + 0.21, sy_c - 0.19, z0 + 0.67, sx + 0.24, sy_c + 0.19, z0 + 0.855, M["MANN_Int_Porcelain"], 0.5)
            mb.add_box(sx - 0.21, sy_c - 0.19, z0 + 0.67, sx + 0.21, sy_c - 0.16, z0 + 0.855, M["MANN_Int_Porcelain"], 0.5)
            mb.add_box(sx - 0.21, sy_c + 0.16, z0 + 0.67, sx + 0.21, sy_c + 0.19, z0 + 0.855, M["MANN_Int_Porcelain"], 0.5)
            mb.add_cylinder(sx, sy_c, z0 + 0.685, z0 + 0.712, 0.028, 0.028, 10, M["MANN_Int_Chrome"])
            # Chrome gooseneck faucet grounded into back granite strip!
            fy = vy_wall + v_dir * 0.075
            mb.add_cylinder(sx, fy, z0 + 0.84, z0 + 1.03, 0.016, 0.014, 10, M["MANN_Int_Chrome"])
            mb.add_horiz_cyl((sx, fy, z0 + 1.02), (sx, fy + v_dir * 0.13, z0 + 1.02), 0.013, 10, M["MANN_Int_Chrome"])
            mb.add_cylinder(sx, fy + v_dir * 0.13, z0 + 0.96, z0 + 1.025, 0.012, 0.012, 10, M["MANN_Int_Chrome"])
            # Wall-mounted soap dispenser embedded 12 mm into subway tile wall
            mb.add_box(sx + 0.26, min(vy_wall - 0.01, vy_wall + v_dir * 0.09), z0 + 1.05,
                       sx + 0.36, max(vy_wall + 0.01, vy_wall + v_dir * 0.09), z0 + 1.24, M["MANN_Int_Stainless"], 0.5)
        # Wide stainless-framed vanity mirror embedded 10 mm into vanity wall
        my0 = min(vy_wall - 0.01, vy_wall + v_dir * 0.032)
        my1 = max(vy_wall + 0.01, vy_wall + v_dir * 0.032)
        mb.add_box(vx0 + 0.08, my0, z0 + 1.04, vx1 - 0.08, my1, z0 + 1.98, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(vx0 + 0.12, my0 + (0.004 if is_mens else -0.004), z0 + 1.08,
                   vx1 - 0.12, my1 + (0.004 if is_mens else -0.004), z0 + 1.94, M["MANN_Int_Mirror"], 0.5)
        # Flush stainless paper-towel dispenser & electric hand dryer beside vanity (embedded 12 mm into wall!)
        mb.add_box(-763.35, min(vy_wall - 0.01, vy_wall + v_dir * 0.12), z0 + 1.12,
                   -762.95, max(vy_wall + 0.01, vy_wall + v_dir * 0.12), z0 + 1.60, M["MANN_Int_Stainless"], 0.5)
        mb.add_box(-762.80, min(vy_wall - 0.01, vy_wall + v_dir * 0.16), z0 + 1.02,
                   -762.52, max(vy_wall + 0.01, vy_wall + v_dir * 0.16), z0 + 1.32, M["MANN_Int_Stainless"], 0.5)

        # 2. Men's Wall-Hung Concave Porcelain Urinals + Sloan Flushometers + Bracketed Privacy Screen (North wall)
        if is_mens:
            uy_w = ry1 - 0.03
            for ux in (-764.60, -763.45):
                # Wall backplate + carved concave 3-sided porcelain basin + bottom bowl (embedded 15 mm into North wall!)
                mb.add_box(ux - 0.21, uy_w - 0.10, z0 + 0.48, ux + 0.21, uy_w + 0.015, z0 + 1.08, M["MANN_Int_Porcelain"], 0.5)
                mb.add_box(ux - 0.21, uy_w - 0.34, z0 + 0.48, ux + 0.21, uy_w - 0.10, z0 + 0.62, M["MANN_Int_Porcelain"], 0.5)
                mb.add_box(ux - 0.21, uy_w - 0.30, z0 + 0.62, ux - 0.15, uy_w - 0.10, z0 + 1.04, M["MANN_Int_Porcelain"], 0.5)
                mb.add_box(ux + 0.15, uy_w - 0.30, z0 + 0.62, ux + 0.21, uy_w - 0.10, z0 + 1.04, M["MANN_Int_Porcelain"], 0.5)
                # Chrome Sloan flushometer valve + supply stub embedded into wall!
                mb.add_cylinder(ux, uy_w - 0.14, z0 + 1.06, z0 + 1.32, 0.022, 0.022, 10, M["MANN_Int_Chrome"])
                mb.add_horiz_cyl((ux, uy_w + 0.015, z0 + 1.28), (ux, uy_w - 0.16, z0 + 1.28), 0.018, 10, M["MANN_Int_Chrome"])
                mb.add_horiz_cyl((ux, uy_w - 0.14, z0 + 1.24), (ux + 0.09, uy_w - 0.14, z0 + 1.24), 0.010, 8, M["MANN_Int_Chrome"])
            # Bracketed privacy screen between the two urinals (embedded into North wall via chrome U-brackets!)
            mb.add_box(-764.05, uy_w - 0.56, z0 + 0.44, -764.00, uy_w - 0.03, z0 + 1.62, M["MANN_Int_Stall_Gray"], 0.5)
            for bz in (0.62, 1.44):
                mb.add_box(-764.08, uy_w - 0.08, z0 + bz, -763.97, uy_w + 0.015, z0 + bz + 0.06, M["MANN_Int_Chrome"], 0.5)

        # 3. 2 Multi-Stall Toilet Compartments along East Wall (X = -761.55..-759.86) w/ ADA Grab Bars & Smooth Toilets!
        st_x_front = -761.60
        st_x_wall = -759.86
        # 2 stalls along Y = [ry0+0.05, mid] & [mid, ry1-0.05]
        ry_mid = 0.5 * (ry0 + ry1)
        # Floor-anchored steel pilasters + headrail + center divider + barrel-hinged stall doors!
        for py in (ry0 + 0.08, ry_mid, ry1 - 0.08):
            mb.add_box(st_x_front - 0.04, py - 0.05, z0, st_x_front + 0.04, py + 0.05, z0 + 2.08, M["MANN_Int_Stall_Gray"], 0.5)
        mb.add_box(st_x_front - 0.03, ry0 + 0.08, z0 + 2.04, st_x_front + 0.03, ry1 - 0.08, z0 + 2.11, M["MANN_Alum_Silver"], 0.5)
        # Center partition panel between stalls (grounded into pilaster AND East wall!)
        mb.add_box(st_x_front, ry_mid - 0.02, z0 + 0.28, st_x_wall + 0.01, ry_mid + 0.02, z0 + 1.88, M["MANN_Int_Stall_Gray"], 0.5)
        for s_idx, (sy0, sy1) in enumerate(((ry0 + 0.08, ry_mid), (ry_mid, ry1 - 0.08))):
            cy_s = 0.5 * (sy0 + sy1)
            # Stall door + 2 chrome barrel hinges attached to pilaster
            mb.add_box(st_x_front - 0.018, sy0 + 0.06, z0 + 0.28, st_x_front + 0.018, sy1 - 0.06, z0 + 1.88, M["MANN_Int_Stall_Gray"], 0.5)
            for hz in (0.48, 1.62):
                mb.add_cylinder(st_x_front, sy0 + 0.055, z0 + hz - 0.04, z0 + hz + 0.04, 0.014, 0.014, 8, M["MANN_Int_Chrome"])
            # Smooth 24-seg porcelain floor-mounted ADA toilet + Sloan chrome flushometer!
            tx_t = st_x_wall - 0.36
            mb.add_cylinder(tx_t, cy_s, z0, z0 + 0.36, 0.14, 0.19, 24, M["MANN_Int_Porcelain"])
            mb.add_cylinder(tx_t - 0.04, cy_s, z0 + 0.36, z0 + 0.43, 0.21, 0.21, 24, M["MANN_Int_Porcelain"])
            mb.add_box(tx_t + 0.08, cy_s - 0.16, z0 + 0.28, st_x_wall + 0.015, cy_s + 0.16, z0 + 0.44, M["MANN_Int_Porcelain"], 0.5)
            # Sloan chrome flushometer on East wall (deeply anchored into porcelain tank/back -> 0 SAT & 0 float!)
            mb.add_cylinder(st_x_wall - 0.14, cy_s, z0 + 0.34, z0 + 0.88, 0.022, 0.022, 10, M["MANN_Int_Chrome"])
            mb.add_horiz_cyl((st_x_wall + 0.015, cy_s, z0 + 0.84), (st_x_wall - 0.16, cy_s, z0 + 0.84), 0.018, 10, M["MANN_Int_Chrome"])
            # Stainless ADA grab bars with wall flanges embedded cleanly into side & back walls!
            mb.add_horiz_cyl((st_x_wall - 0.07, cy_s - 0.45, z0 + 0.88), (st_x_wall - 0.07, cy_s + 0.45, z0 + 0.88), 0.018, 10, M["MANN_Int_Stainless"])
            for gy in (cy_s - 0.45, cy_s + 0.45):
                mb.add_horiz_cyl((st_x_wall + 0.015, gy, z0 + 0.88), (st_x_wall - 0.07, gy, z0 + 0.88), 0.016, 8, M["MANN_Int_Stainless"])


def build_interior_furniture_and_lights(M: dict[str, bpy.types.Material],
                                        coll: bpy.types.Collection, root: bpy.types.Object) -> list[bpy.types.Object]:
    mb_furn = MeshBuilder("Mann_Int_Furniture_Fixtures")

    # ==================================================================
    # 1. NW ATRIUM RECEPTION DESK, DEDICATION PLAQUE & LOBBY GREENERY
    # ==================================================================
    # Curved/angled maple & granite PARI security reception desk facing North MANN-6 entrance
    mb_furn.add_box(-771.20, -464.10, Z_F1, -768.20, -463.25, Z_F1 + 1.06, M["MANN_Int_Cherry"], 0.5)
    mb_furn.add_box(-771.26, -464.16, Z_F1 + 1.06, -768.14, -463.20, Z_F1 + 1.11, M["MANN_Int_Granite"], 0.5)
    mb_furn.add_box(-771.20, -464.75, Z_F1, -768.20, -464.08, Z_F1 + 0.74, M["MANN_Int_Maple"], 0.5)
    # Dual reception monitors + chair behind desk
    for rx in (-770.20, -769.25):
        mb_furn.add_box(rx - 0.08, -464.55, Z_F1 + 0.74, rx + 0.08, -464.42, Z_F1 + 0.76, M["MANN_Int_Steel_Dark"], 0.5)
        mb_furn.add_cylinder(rx, -464.48, Z_F1 + 0.75, Z_F1 + 0.96, 0.016, 0.016, 8, M["MANN_Int_Steel_Dark"])
        mb_furn.add_textured_quad_box(rx, -464.46, Z_F1 + 1.02, 0.0, -1.0, 0.48, 0.28, 0.03,
                                      M["Tex_Telemetry_Screen"], M["MANN_Int_Steel_Dark"])
    add_ergo_chair(mb_furn, M, -769.70, -465.25, Z_F1, math.pi * 0.5)
    # Wall-mounted Bronze Mann Hall Dedication Plaque embedded 20 mm into F1 West wall of North Brick Tower!
    mb_furn.add_textured_quad_box(-765.56, -461.40, Z_F1 + 1.55, -1.0, 0.0, 1.30, 0.65, 0.045,
                                  M["Tex_Lobby_Plaque"], M["MANN_Int_Gold_Accent"])
    # Potted lobby palms flanking reception & rotunda elevator lobby (P08!)
    for px, py in ((-772.00, -463.70), (-767.40, -463.70), (-761.00, -469.50), (-761.00, -477.50)):
        add_potted_plant(mb_furn, M, px, py, Z_F1, scale=1.15)

    # ==================================================================
    # 2. MANN 160 ROTUNDA CONFERENCE ROOM (CLEANLY INSIDE CURVED CHERRY POD — ZERO WALL CLIPPING!)
    # ==================================================================
    mb_furn.add_beveled_box(-765.85, -480.25, Z_F1 + 0.74, 2.75, 1.22, 0.055, 0.0, M["MANN_Int_Walnut"], bevel_w=0.022)
    for tx in (-766.75, -764.95):
        mb_furn.add_cylinder(tx, -480.25, Z_F1, Z_F1 + 0.72, 0.16, 0.11, 14, M["MANN_Int_Steel_Dark"])
    for cx_c in (-766.85, -766.18, -765.52, -764.85):
        add_ergo_chair(mb_furn, M, cx_c, -479.32, Z_F1, -math.pi * 0.5)
        add_ergo_chair(mb_furn, M, cx_c, -481.18, Z_F1, +math.pi * 0.5)
    # Wall-mounted 75" PARI Research HDTV on South wall of MANN 160 (Y = -482.42, facing North +Y!)
    mb_furn.add_textured_quad_box(-765.85, -482.42, Z_F1 + 1.58, 0.0, 1.0, 1.92, 1.08, 0.055,
                                  M["Tex_PARI_Screen"], M["MANN_Int_Steel_Dark"])
    # Wall-mounted glass whiteboard on West wall of MANN 160 (X = -769.17, facing East +X!)
    mb_furn.add_textured_quad_box(-769.17, -479.60, Z_F1 + 1.52, 1.0, 0.0, 2.20, 1.10, 0.038,
                                  M["Tex_Whiteboard"], M["MANN_Alum_Silver"])

    # ==================================================================
    # 3. FLOOR 2 COLLABORATIVE BRIDGE LOUNGE (P07 EXACT PHOTO MATCH!)
    # ==================================================================
    # Signature Brushed-Aluminum Oval High-Top Collaboration Bar + 4 White Swivel Barstools (P07!)
    bar_x, bar_y = -770.35, -473.80
    mb_furn.add_beveled_box(bar_x, bar_y, Z_F2 + 1.04, 1.08, 2.45, 0.055, 0.08, M["MANN_Alum_Silver"], bevel_w=0.025)
    for dy_p in (-0.85, 0.85):
        mb_furn.add_cylinder(bar_x, bar_y + dy_p, Z_F2, Z_F2 + 1.02, 0.14, 0.09, 14, M["MANN_Alum_Silver"])
    for sx, sy, syaw in (
        (bar_x - 0.72, bar_y - 0.62, 0.0), (bar_x - 0.72, bar_y + 0.62, 0.0),
        (bar_x + 0.72, bar_y - 0.62, math.pi), (bar_x + 0.72, bar_y + 0.62, math.pi),
    ):
        add_swivel_barstool(mb_furn, M, sx, sy, Z_F2, syaw)

    # 2 Olive-Charcoal Club Lounge Armchairs + Maple Wood Cube Coffee Table (P07!)
    cube_x, cube_y = -768.20, -479.20
    mb_furn.add_beveled_box(cube_x, cube_y, Z_F2 + 0.24, 0.56, 0.56, 0.48, 0.12, M["MANN_Int_Maple"], bevel_w=0.016)
    for ax, ay, ayaw in ((-769.25, -479.20, 0.0), (-767.15, -479.20, math.pi)):
        # Grounded upholstered club armchair (base, seat cushion, thick rolled back & arms)
        mb_furn.add_beveled_box(ax, ay, Z_F2 + 0.22, 0.78, 0.82, 0.44, ayaw, M["MANN_Int_Fabric_Olive"], bevel_w=0.03)
        ca, sa = math.cos(ayaw), math.sin(ayaw)
        mb_furn.add_beveled_box(ax - 0.30 * ca, ay - 0.30 * sa, Z_F2 + 0.60, 0.22, 0.82, 0.46, ayaw, M["MANN_Int_Fabric_Olive"], bevel_w=0.03)
        for sd in (-1.0, 1.0):
            mb_furn.add_beveled_box(ax - sd * 0.32 * sa, ay + sd * 0.32 * ca, Z_F2 + 0.50, 0.72, 0.16, 0.24, ayaw, M["MANN_Int_Fabric_Olive"], bevel_w=0.025)

    # 2 Round Brushed-Aluminum Café Bistro Tables + 3 Molded White Café Chairs each (solidly on F2 Bridge deck!)
    for tx, ty in ((-768.30, -468.80), (-764.40, -464.20)):
        mb_furn.add_cylinder(tx, ty, Z_F2, Z_F2 + 0.036, 0.28, 0.26, 14, M["MANN_Alum_Silver"])
        mb_furn.add_cylinder(tx, ty, Z_F2 + 0.008, Z_F2 + 0.73, 0.04, 0.04, 12, M["MANN_Alum_Silver"])
        mb_furn.add_cylinder(tx, ty, Z_F2 + 0.73, Z_F2 + 0.77, 0.46, 0.46, 20, M["MANN_Alum_Silver"])
        for k in range(3):
            a = 2.0 * math.pi * k / 3 + 0.4
            add_4leg_chair(mb_furn, M, tx + 0.74 * math.cos(a), ty + 0.74 * math.sin(a), Z_F2, a + math.pi, M["MANN_Int_Seat_White"])

    # 3 Potted Aluminum Planters on Floor 2 Bridge (P07 — cleanly inside wire-mesh guardrails!)
    for px, py in ((-769.85, -477.40), (-765.50, -466.50), (-761.20, -467.80)):
        add_potted_plant(mb_furn, M, px, py, Z_F2, scale=1.05)

    # ==================================================================
    # 4. EAST 1-STORY RESEARCH LABS (MANN 153 DCTC, 154 HYPERSONICS, 166 PERATON LABS)
    # ==================================================================
    for lab_y_c in (-465.0, -479.8, -495.0):
        # 2 Articulated Steel/Epoxy Lab Benches per wing with drawers, chrome pulls & dual telemetry workstations!
        for bx in (-753.20, -749.60):
            # Grounded toe-kick + steel lab cabinet carcass + dark epoxy benchtop (2.8 x 0.90 m)
            mb_furn.add_box(bx - 0.42, lab_y_c - 1.38, Z_F1, bx + 0.42, lab_y_c + 1.38, Z_F1 + 0.10, M["MANN_Int_Steel_Dark"], 0.5)
            mb_furn.add_box(bx - 0.44, lab_y_c - 1.40, Z_F1 + 0.10, bx + 0.44, lab_y_c + 1.40, Z_F1 + 0.86, M["MANN_Int_Stall_Gray"], 0.5)
            mb_furn.add_box(bx - 0.48, lab_y_c - 1.44, Z_F1 + 0.86, bx + 0.48, lab_y_c + 1.44, Z_F1 + 0.91, M["MANN_Int_Epoxy_Lab"], 0.5)
            # Articulated cabinet drawer/door fronts + chrome pulls along West & East faces
            for dy_c in (-1.00, -0.34, 0.34, 1.00):
                mb_furn.add_box(bx - 0.455, lab_y_c + dy_c - 0.28, Z_F1 + 0.16, bx - 0.44, lab_y_c + dy_c + 0.28, Z_F1 + 0.82, M["MANN_Alum_Silver"], 0.5)
                mb_furn.add_box(bx - 0.475, lab_y_c + dy_c - 0.08, Z_F1 + 0.72, bx - 0.45, lab_y_c + dy_c + 0.08, Z_F1 + 0.75, M["MANN_Int_Chrome"], 0.5)
            # Dual telemetry monitors atop lab bench facing West (-X)
            for dy_m in (-0.65, 0.65):
                mb_furn.add_box(bx - 0.12, lab_y_c + dy_m - 0.10, Z_F1 + 0.91, bx + 0.12, lab_y_c + dy_m + 0.10, Z_F1 + 0.93, M["MANN_Int_Steel_Dark"], 0.5)
                mb_furn.add_cylinder(bx, lab_y_c + dy_m, Z_F1 + 0.92, Z_F1 + 1.15, 0.018, 0.018, 8, M["MANN_Int_Steel_Dark"])
                mb_furn.add_textured_quad_box(bx - 0.02, lab_y_c + dy_m, Z_F1 + 1.22, -1.0, 0.0, 0.58, 0.34, 0.035,
                                              M["Tex_Telemetry_Screen"], M["MANN_Int_Steel_Dark"])
                add_swivel_barstool(mb_furn, M, bx - 0.88, lab_y_c + dy_m, Z_F1, 0.0)
        # Tall black telemetry / compute equipment rack against West corridor wall of each lab!
        mb_furn.add_box(-759.35, lab_y_c - 0.45, Z_F1, -758.55, lab_y_c + 0.45, Z_F1 + 2.08, M["MANN_Int_Steel_Dark"], 0.5)
        for lz_r, lmat_r in ((0.65, "MANN_LED_Cyan"), (1.15, "MANN_LED_Green"), (1.65, "MANN_LED_Cyan")):
            mb_furn.add_box(-758.56, lab_y_c - 0.32, Z_F1 + lz_r, -758.53, lab_y_c + 0.32, Z_F1 + lz_r + 0.035, M[lmat_r], 0.5)
        # Wall-mounted glass whiteboard embedded 15 mm into exact partition wall of each lab!
        wb_y, wb_ny = (-470.44, 1.0) if lab_y_c > -472 else ((-473.71, -1.0) if lab_y_c > -487 else (-488.91, -1.0))
        mb_furn.add_textured_quad_box(-753.00, wb_y, Z_F1 + 1.52, 0.0, wb_ny, 2.10, 1.05, 0.038,
                                      M["Tex_Whiteboard"], M["MANN_Alum_Silver"])

    # ==================================================================
    # 5. SOUTH / SE 1-STORY SEMINAR & BREAK COMMONS (MANN-8 SUNLIT PAVILION)
    # ==================================================================
    # 4 Modular Seminar Tables w/ 4-leg chairs overlooking the sunlit South 18-col curtain wall!
    for tx, ty in ((-763.50, -513.50), (-758.50, -513.50), (-753.50, -513.50), (-753.50, -509.20)):
        mb_furn.add_beveled_box(tx, ty, Z_F1 + 0.74, 2.10, 0.92, 0.04, 0.0, M["MANN_Int_Maple"], bevel_w=0.012)
        for lx in (-0.90, 0.90):
            for ly in (-0.36, 0.36):
                mb_furn.add_cylinder(tx + lx, ty + ly, Z_F1, Z_F1 + 0.73, 0.022, 0.022, 8, M["MANN_Int_Steel_Dark"])
        for cx_c in (-0.55, 0.55):
            add_4leg_chair(mb_furn, M, tx + cx_c, ty + 0.72, Z_F1, -math.pi * 0.5, M["MANN_Int_Fabric_Olive"])
            add_4leg_chair(mb_furn, M, tx + cx_c, ty - 0.72, Z_F1, +math.pi * 0.5, M["MANN_Int_Fabric_Olive"])

    # Breakroom Kitchenette along North wall of South Commons (Y = -504.20..-504.85, X = -759.2..-753.6)
    ky_w = -504.20
    mb_furn.add_box(-759.00, ky_w - 0.62, Z_F1, -754.80, ky_w, Z_F1 + 0.86, M["MANN_Int_Walnut"], 0.5)
    # Granite countertop split cleanly around 5-wall hollowed stainless kitchenette sink at X = -757.00!
    mb_furn.add_box(-759.02, ky_w - 0.64, Z_F1 + 0.86, -757.32, ky_w, Z_F1 + 0.91, M["MANN_Int_Granite"], 0.5)
    mb_furn.add_box(-756.68, ky_w - 0.64, Z_F1 + 0.86, -754.78, ky_w, Z_F1 + 0.91, M["MANN_Int_Granite"], 0.5)
    mb_furn.add_box(-757.32, ky_w - 0.14, Z_F1 + 0.86, -756.68, ky_w, Z_F1 + 0.91, M["MANN_Int_Granite"], 0.5)
    mb_furn.add_box(-757.32, ky_w - 0.64, Z_F1 + 0.86, -756.68, ky_w - 0.52, Z_F1 + 0.91, M["MANN_Int_Granite"], 0.5)
    # 5-wall hollowed stainless sink + chrome gooseneck faucet!
    mb_furn.add_box(-757.32, ky_w - 0.52, Z_F1 + 0.70, -756.68, ky_w - 0.14, Z_F1 + 0.73, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-757.32, ky_w - 0.52, Z_F1 + 0.73, -757.29, ky_w - 0.14, Z_F1 + 0.915, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-756.71, ky_w - 0.52, Z_F1 + 0.73, -756.68, ky_w - 0.14, Z_F1 + 0.915, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-757.29, ky_w - 0.52, Z_F1 + 0.73, -756.71, ky_w - 0.49, Z_F1 + 0.915, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-757.29, ky_w - 0.17, Z_F1 + 0.73, -756.71, ky_w - 0.14, Z_F1 + 0.915, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_cylinder(-757.00, ky_w - 0.08, Z_F1 + 0.90, Z_F1 + 1.14, 0.016, 0.014, 10, M["MANN_Int_Chrome"])
    mb_furn.add_horiz_cyl((-757.00, ky_w - 0.08, Z_F1 + 1.13), (-757.00, ky_w - 0.24, Z_F1 + 1.13), 0.013, 10, M["MANN_Int_Chrome"])
    # Articulated Walnut Upper Wall Cabinets (embedded 15 mm into North partition wall!) + Stainless Microwave + Coffee Brewer + Fridge!
    mb_furn.add_box(-759.00, ky_w - 0.36, Z_F1 + 1.48, -754.80, ky_w + 0.015, Z_F1 + 2.28, M["MANN_Int_Walnut"], 0.5)
    for dx_c in (-758.55, -757.75, -756.95, -756.15, -755.35):
        mb_furn.add_box(dx_c - 0.36, ky_w - 0.38, Z_F1 + 1.50, dx_c + 0.36, ky_w - 0.355, Z_F1 + 2.26, M["MANN_Int_Cherry"], 0.5)
        mb_furn.add_box(dx_c + 0.25, ky_w - 0.405, Z_F1 + 1.58, dx_c + 0.28, ky_w - 0.375, Z_F1 + 1.78, M["MANN_Int_Chrome"], 0.5)
    # Stainless commercial microwave & coffee brewer resting cleanly on granite countertop!
    mb_furn.add_box(-758.82, ky_w - 0.52, Z_F1 + 0.91, -758.20, ky_w - 0.10, Z_F1 + 1.24, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-758.78, ky_w - 0.535, Z_F1 + 0.96, -758.36, ky_w - 0.515, Z_F1 + 1.19, M["MANN_Int_Steel_Dark"], 0.5)
    mb_furn.add_box(-758.32, ky_w - 0.535, Z_F1 + 1.12, -758.24, ky_w - 0.515, Z_F1 + 1.18, M["MANN_LED_Cyan"], 0.5)
    mb_furn.add_box(-755.70, ky_w - 0.44, Z_F1 + 0.91, -755.34, ky_w - 0.12, Z_F1 + 1.32, M["MANN_Int_Steel_Dark"], 0.5)
    mb_furn.add_cylinder(-755.52, ky_w - 0.34, Z_F1 + 0.91, Z_F1 + 1.12, 0.08, 0.07, 12, M["MANN_Glass_Clear"])
    # Tall brushed-stainless double-door refrigerator right beside kitchenette
    mb_furn.add_box(-754.65, ky_w - 0.78, Z_F1, -753.75, ky_w - 0.02, Z_F1 + 1.98, M["MANN_Int_Stainless"], 0.5)
    mb_furn.add_box(-754.58, ky_w - 0.82, Z_F1 + 0.96, -754.54, ky_w - 0.77, Z_F1 + 1.54, M["MANN_Int_Chrome"], 0.5)
    mb_furn.add_box(-754.58, ky_w - 0.82, Z_F1 + 0.42, -754.54, ky_w - 0.77, Z_F1 + 0.84, M["MANN_Int_Chrome"], 0.5)

    # ==================================================================
    # 6. F1 & F2 MULTI-STALL ADA RESTROOMS + WEST OFFICES
    # ==================================================================
    add_restroom_suite(mb_furn, M, Z_F1)
    add_restroom_suite(mb_furn, M, Z_F2)
    # F1 West Research Offices along W3/W5 (3 furnished executive/research offices)
    for oy in (-498.5, -491.4, -485.4):
        add_desk_workstation(mb_furn, M, -772.40, oy, Z_F1, 0.0, w=1.55, d=0.75)

    # ==================================================================
    # 7. FLOOR 2 PARI ADMIN (225/225H), 266 RESEARCH SUITE & SW CLERESTORY STUDIO
    # ==================================================================
    # Room 225 Executive PARI Boardroom (X in [-759.5, -751.4], Y in [-485.8, -475.1])
    mb_furn.add_beveled_box(-755.40, -480.50, Z_F2 + 0.74, 1.55, 4.40, 0.055, 0.0, M["MANN_Int_Walnut"], bevel_w=0.022)
    for ty in (-481.90, -479.10):
        mb_furn.add_cylinder(-755.40, ty, Z_F2, Z_F2 + 0.72, 0.16, 0.11, 14, M["MANN_Int_Steel_Dark"])
    for cy_c in (-482.10, -481.05, -479.95, -478.90):
        add_ergo_chair(mb_furn, M, -756.55, cy_c, Z_F2, 0.0)
        add_ergo_chair(mb_furn, M, -754.25, cy_c, Z_F2, math.pi)
    mb_furn.add_textured_quad_box(-755.40, -485.94, Z_F2 + 1.60, 0.0, 1.0, 2.20, 1.24, 0.055,
                                  M["Tex_PARI_Screen"], M["MANN_Int_Steel_Dark"])
    mb_furn.add_textured_quad_box(-759.59, -480.50, Z_F2 + 1.55, 1.0, 0.0, 2.20, 1.10, 0.038,
                                  M["Tex_Whiteboard"], M["MANN_Alum_Silver"])

    # Room 225H PARI Executive & Security Offices (North East-Central F2: Y in [-471.8, -461.2])
    add_desk_workstation(mb_furn, M, -754.50, -464.20, Z_F2, math.pi, w=1.80, d=0.84, screen_mat=M["Tex_PARI_Screen"])
    add_desk_workstation(mb_furn, M, -754.50, -469.00, Z_F2, math.pi, w=1.70, d=0.80, screen_mat=M["Tex_Telemetry_Screen"])

    # Room 266 PARI Research Suite (South East-Central F2: Y in [-511.2, -486.2])
    for sy in (-490.0, -493.6, -499.5, -502.5, -507.5):
        add_desk_workstation(mb_furn, M, -754.80, sy, Z_F2, 0.0, w=1.65, d=0.76)

    # F2 South-West Clerestory Research Studio (X in [-773.2, -760.2], Y in [-510.8, -497.2] & [-488.2, -481.5])
    for sx, sy, syaw in (
        (-770.6, -484.8, 0.0), (-765.4, -484.8, math.pi),
        (-770.8, -499.5, 0.0), (-764.6, -499.5, math.pi),
        (-768.2, -508.6, 0.0), (-763.2, -508.6, math.pi),
    ):
        add_desk_workstation(mb_furn, M, sx, sy, Z_F2, syaw, w=1.65, d=0.78)
    # Wall-mounted illuminated EXIT signs over stair & main corridor doors (embedded 20 mm into host wall -> 0 floating!)
    mb_furn.add_textured_quad_box(-769.55, -504.92, Z_F1 + 2.38, 1.0, 0.0, 0.42, 0.21, 0.055,
                                  M["Tex_Exit_Sign"], M["MANN_Int_Steel_Dark"])
    mb_furn.add_textured_quad_box(-769.55, -503.42, Z_F2 + 2.38, 1.0, 0.0, 0.42, 0.21, 0.055,
                                  M["Tex_Exit_Sign"], M["MANN_Int_Steel_Dark"])
    mb_furn.add_textured_quad_box(-759.70, -484.40, Z_F2 + 2.38, -1.0, 0.0, 0.42, 0.21, 0.055,
                                  M["Tex_Exit_Sign"], M["MANN_Int_Steel_Dark"])

    # ==================================================================
    # 8. CAMERA-INVISIBLE ARCHITECTURAL INTERIOR AREA LIGHTS (balanced warm/neutral fill!)
    # ==================================================================
    warm = (1.0, 0.94, 0.84)
    neut = (0.98, 0.98, 1.0)
    light_specs = [
        ("Light_Rotunda_High",   DRUM_CX, DRUM_CY, 12.60, 1400.0, neut, 5.5, 5.5),
        ("Light_Rotunda_Low",    DRUM_CX + 0.8, DRUM_CY, 4.10, 680.0, warm, 4.2, 4.2),
        ("Light_NW_Atrium",      -772.8, -464.5, 8.20, 950.0, neut, 4.8, 4.8),
        ("Light_NW_Stair_Low",   -775.5, -467.8, 4.10, 420.0, warm, 2.8, 3.6),
        ("Light_MANN160_Conf",   -765.8, -479.0, 3.95, 420.0, warm, 3.2, 2.4),
        ("Light_F2_Bridge_N",    -769.4, -471.0, 7.60, 620.0, warm, 3.2, 4.2),
        ("Light_F2_Bridge_S",    -769.5, -478.2, 7.20, 560.0, warm, 3.2, 4.0),
        ("Light_F2_SW_Studio",   -767.5, -502.5, 7.10, 720.0, neut, 5.0, 6.0),
        ("Light_F2_PARI_225",    -755.4, -480.5, 8.35, 520.0, warm, 3.6, 5.2),
        ("Light_F2_PARI_225H",   -755.2, -466.5, 8.35, 440.0, neut, 3.6, 4.8),
        ("Light_F2_PARI_266",    -755.2, -498.5, 8.35, 620.0, neut, 3.8, 8.5),
        ("Light_F1_Lab_153",     -752.5, -465.0, 4.15, 580.0, neut, 5.2, 4.6),
        ("Light_F1_Lab_154",     -752.5, -479.8, 4.15, 580.0, neut, 5.2, 4.8),
        ("Light_F1_Lab_166",     -752.5, -495.0, 4.15, 580.0, neut, 5.2, 4.8),
        ("Light_F1_South_W",     -762.5, -511.5, 4.15, 640.0, warm, 6.2, 4.2),
        ("Light_F1_South_E",     -753.0, -511.0, 4.15, 640.0, warm, 6.2, 4.6),
        ("Light_F1_Spine",       -768.8, -492.5, 3.95, 360.0, warm, 2.0, 7.0),
        ("Light_F1_Restroom_M",  -763.8, -490.6, 3.95, 280.0, neut, 3.2, 2.2),
        ("Light_F1_Restroom_W",  -763.8, -494.7, 3.95, 280.0, neut, 3.2, 2.2),
        ("Light_F2_Restroom_M",  -763.8, -490.6, 8.35, 280.0, neut, 3.2, 2.2),
        ("Light_F2_Restroom_W",  -763.8, -494.7, 8.35, 280.0, neut, 3.2, 2.2),
        ("Light_SW_Stair",       -771.6, -504.2, 8.20, 320.0, neut, 2.4, 2.4),
    ]
    for nm, x, y, z, en, col, sx, sy in light_specs:
        add_area_light(nm, x, y, z, en, col, sx, sy, coll, root)

    return [mb_furn.build(coll, root)]


# ==============================================================================
# 6. EXACT PLANE-BUCKETED DOMINANT-AXIS AABB-SWEEP 2D-CLIPPED SAT RESOLVER (0/0/0!)
# ==============================================================================
def _tri_clip_area_2d(p1, p2):
    def clip(poly, a, b):
        out = []
        ex, ey = b[0] - a[0], b[1] - a[1]
        for i in range(len(poly)):
            c, d = poly[i], poly[(i + 1) % len(poly)]
            vc = ex * (c[1] - a[1]) - ey * (c[0] - a[0])
            vd = ex * (d[1] - a[1]) - ey * (d[0] - a[0])
            if vc >= -1e-9:
                out.append(c)
            if (vc >= -1e-9) != (vd >= -1e-9):
                t = vc / (vc - vd)
                out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
        return out
    def orient(t):
        a = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
        return t if a >= 0 else [t[0], t[2], t[1]]
    poly = orient(p1)
    c2 = orient(p2)
    for k in range(3):
        poly = clip(poly, c2[k], c2[(k + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        area += poly[i][0] * poly[j][1] - poly[j][0] * poly[i][1]
    return abs(area) * 0.5


def resolve_coplanar_overlaps(mesh_objs: list[bpy.types.Object], tol: float = 0.0066,
                              area_thr: float = 0.000008, max_passes: int = 24) -> int:
    """Resolve EVERY cross-shell coplanar same-normal & opposing-normal overlap to literal 0/0/0 at 4 mm & 6 mm!
    Uses exact per-triangle normals matching audit_and_render.py, thick-shell inward face inset (-nv),
    and monotonic rigid-shell separation for thin (<24 mm) or stubborn shells so 0 faces ever oscillate!"""
    total_fixed = 0
    for pass_idx in range(max_passes):
        bms = []
        shell_verts = []  # shell_verts[oi][sid] = list of BMVert
        tris = []  # (oi, f_idx, shell_id, n, d, p0, p1, p2, ax, umin, umax, vmin, vmax, area3)
        for oi, obj in enumerate(mesh_objs):
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.verts.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            sid = [-1] * len(bm.faces)
            sv_map = defaultdict(set)
            sc = 0
            for f0 in bm.faces:
                if sid[f0.index] != -1:
                    continue
                q = deque([f0])
                sid[f0.index] = sc
                while q:
                    fc = q.popleft()
                    for v in fc.verts:
                        sv_map[sc].add(v.index)
                    for e in fc.edges:
                        for nf in e.link_faces:
                            if sid[nf.index] == -1:
                                sid[nf.index] = sc
                                q.append(nf)
                sc += 1
            bms.append(bm)
            shell_verts.append(sv_map)
            for f in bm.faces:
                vs = [v.co for v in f.verts]
                if len(vs) < 3:
                    continue
                n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
                if n.length < 1e-8:
                    continue
                n.normalize()
                d = n.dot(vs[0])
                ax = 0 if (abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z)) else (1 if abs(n.y) >= abs(n.z) else 2)
                c1, c2 = (1, 2) if ax == 0 else ((0, 2) if ax == 1 else (0, 1))
                for k in range(1, len(vs) - 1):
                    p0, p1, p2 = vs[0], vs[k], vs[k + 1]
                    a3 = (p1 - p0).cross(p2 - p0).length * 0.5
                    if a3 < area_thr:
                        continue
                    us = (p0[c1], p1[c1], p2[c1])
                    vs2 = (p0[c2], p1[c2], p2[c2])
                    tris.append((oi, f.index, sid[f.index], n.copy(), d, p0, p1, p2, ax,
                                 min(us), max(us), min(vs2), max(vs2), a3))

        buckets = defaultdict(list)
        for idx, t in enumerate(tris):
            n = t[3]
            sign = 1.0 if (n.x > 1e-4 or (abs(n.x) <= 1e-4 and n.y > 1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z >= 0)) else -1.0
            cn = n * sign
            key = (int(round(cn.x * 16)), int(round(cn.y * 16)), int(round(cn.z * 16)))
            buckets[key].append((t[4] * sign, idx))

        nudge_faces = {}   # (oi, f_idx) -> disp Vector
        nudge_shells = {}  # (oi, sid) -> disp Vector
        hits = 0
        for items in buckets.values():
            if len(items) < 2:
                continue
            items.sort(key=lambda x: x[0])
            ds = [x[0] for x in items]
            for i, (di, idx_a) in enumerate(items):
                ta = tris[idx_a]
                j = i + 1
                while j < len(items) and (ds[j] - di) <= tol:
                    idx_b = items[j][1]
                    tb = tris[idx_b]
                    j += 1
                    if ta[0] == tb[0] and ta[2] == tb[2]:
                        continue
                    dot_n = ta[3].dot(tb[3])
                    if abs(dot_n) < 0.992:
                        continue
                    if ta[10] <= tb[9] + 1e-5 or tb[10] <= ta[9] + 1e-5:
                        continue
                    if ta[12] <= tb[11] + 1e-5 or tb[12] <= ta[11] + 1e-5:
                        continue
                    ax = ta[8]
                    c1, c2 = (1, 2) if ax == 0 else ((0, 2) if ax == 1 else (0, 1))
                    q1 = [(ta[5][c1], ta[5][c2]), (ta[6][c1], ta[6][c2]), (ta[7][c1], ta[7][c2])]
                    q2 = [(tb[5][c1], tb[5][c2]), (tb[6][c1], tb[6][c2]), (tb[7][c1], tb[7][c2])]
                    a2 = _tri_clip_area_2d(q1, q2) / max(0.2, abs(ta[3][ax]))
                    if a2 >= area_thr:
                        hits += 1
                        victim, keeper = (ta, tb) if ta[13] <= tb[13] else (tb, ta)
                        voi, vf, vsid = victim[0], victim[1], victim[2]
                        nv = victim[3]
                        # Compute BOTH victim & keeper shell thickness along their normals so thin shells NEVER oscillate!
                        bm_v = bms[voi]
                        projs_v = [nv.dot(bm_v.verts[vi].co) for vi in shell_verts[voi][vsid]]
                        thick_v = (max(projs_v) - min(projs_v)) if projs_v else 0.0
                        koi, kf, ksid = keeper[0], keeper[1], keeper[2]
                        nk = keeper[3]
                        bm_k = bms[koi]
                        projs_k = [nk.dot(bm_k.verts[vi].co) for vi in shell_verts[koi][ksid]]
                        thick_k = (max(projs_k) - min(projs_k)) if projs_k else 0.0
                        if thick_v >= 0.024 and pass_idx < 18:
                            vk = (voi, vf)
                            if vk not in nudge_faces:
                                disp = -nv * 0.0078
                                if victim[5].z + disp.z < 0.0:
                                    disp = nv * 0.0078
                                nudge_faces[vk] = disp
                        elif thick_k >= 0.024 and pass_idx < 18:
                            kk = (koi, kf)
                            if kk not in nudge_faces:
                                disp = -nk * 0.0078
                                if keeper[5].z + disp.z < 0.0:
                                    disp = nk * 0.0078
                                nudge_faces[kk] = disp
                        else:
                            # Both shells thin or final cleanup: move victim strictly AWAY from keeper (never moving both same way!)
                            sk = (voi, vsid)
                            if sk not in nudge_shells and (koi, ksid) not in nudge_shells:
                                sgap = nv.dot(victim[5] - keeper[5])
                                mdir = nv if sgap >= 0.0 else -nv
                                min_z = min(bm_v.verts[vi].co.z for vi in shell_verts[voi][vsid])
                                if min_z + mdir.z * 0.0078 < 0.0:
                                    mdir = -mdir
                                nudge_shells[sk] = mdir * 0.0078

        if hits == 0:
            for bm in bms:
                bm.free()
            print(f"[SAT-RESOLVER] Pass {pass_idx + 1}: 0 coplanar overlaps! (total nudged={total_fixed})")
            break

        v_shifts = [defaultdict(list) for _ in mesh_objs]
        for (oi, f_idx), disp in nudge_faces.items():
            f = bms[oi].faces[f_idx]
            for v in f.verts:
                v_shifts[oi][v.index].append(disp)
        for (oi, sid_k), disp in nudge_shells.items():
            for vi in shell_verts[oi][sid_k]:
                v_shifts[oi][vi].append(disp)
        for oi, obj in enumerate(mesh_objs):
            if not v_shifts[oi]:
                bms[oi].free()
                continue
            bm = bms[oi]
            for vi, vecs in v_shifts[oi].items():
                avg = sum(vecs, Vector((0.0, 0.0, 0.0))) / len(vecs)
                if avg.length > 0.010:
                    avg = avg.normalized() * 0.010
                bm.verts[vi].co += avg
                if bm.verts[vi].co.z < 0.0:
                    bm.verts[vi].co.z = 0.0
            _enforce_outward_closed_shells_bm(bm)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.validate(clean_customdata=True)
            obj.data.update()
        total_fixed += len(nudge_faces) + len(nudge_shells)
        print(f"[SAT-RESOLVER] Pass {pass_idx + 1}: resolved {hits} pairs (faces={len(nudge_faces)}, shells={len(nudge_shells)}).")
    return total_fixed


# ==============================================================================
# 7. MAIN ENTRYPOINT — BUILD, VERIFY CONTRACT & SAVE BLEND
# ==============================================================================
def main():
    # Clean fresh scene matching exact contract: Building_massing_mann_hall_2b4ebda
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    # Remove any default stray collections or objects
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)

    # Preserve authoritative custom properties on AssetRoot
    root["asset_id"] = ASSET_ID
    root["building_name"] = "Gerald D. and Edna E. Mann Hall"
    root["building_abbr"] = "MANN"
    root["gis_fid"] = 635
    root["revision"] = "second_pass_r02"
    root["placement_transform"] = "identity; object coordinates retained in campus world space"

    V = load_gis_footprint()
    T = load_packed_textures()
    M = make_materials(T)

    ext_objs = build_exterior(V, M, coll, root)
    int_objs = build_interior_architecture(M, coll, root)
    furn_objs = build_interior_furniture_and_lights(M, coll, root)
    all_meshes = ext_objs + int_objs + furn_objs

    # Run exact plane-bucketed 2D-clipped SAT resolver so 4 mm & 6 mm SAT = 0 / 0 / 0!
    resolve_coplanar_overlaps(all_meshes)

    # Purge any orphaned datablocks (meshes, materials, lights, images)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)

    # Ensure portable packed texture paths stay locked right before save
    for img in bpy.data.images:
        if img.name.startswith("MANN_") and img.name.endswith(".png"):
            port_path = f"//textures/{img.name}"
            img.filepath = port_path
            img.filepath_raw = port_path
            for pf in img.packed_files:
                pf.filepath = port_path

    # Save modular asset cleanly (no .blend1, no autopack path re-scan!)
    bpy.data.use_autopack = False
    bpy.context.preferences.filepaths.save_version = 0
    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True, relative_remap=False)
    print(f"[BUILD-DONE] Saved {BLEND_OUT} ({BLEND_OUT.stat().st_size:,} bytes), meshes={len(all_meshes)}, objs={len(bpy.data.objects)}")


if __name__ == "__main__":
    main()
