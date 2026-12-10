"""Second-pass museum-grade builder for R206 Fairway Cooperative / Beta Upsilon Chi (massing_fairway_cooperative_2101b77).

1320 David Ross Road, West Lafayette, IN 47906 — OSM Way 220568267 (14 verts) / Purdue GIS FID 4 (BUC).
Faithfully models the existing 2003 3-story Fairway House across 360-deg 4K drone photos & official architectural floor plans:
  - Golden-tan running-bond brick w/ vertical dark-brown brick accent pilasters & alternating cream/tan banded split-face CMU walkout base
  - Steep light-silver-gray shingle hipped roof, 4 SW white gabled louvered dormers, recessed NE mechanical well w/ giant BYX parapet & 6 HVAC RTUs
  - Tall projecting NW golden-brick chimney w/ stone shield crest, signature SW oval wheel-mullioned oculus window, purple BYX walkout bench
  - Elevated SW covered BYX pediment front porch, attached South octagonal Gazebo w/ louvered cupola & outdoor lounge, SE covered pediment porch
  - Complete 3-story blueprint-faithful interior (Banquet Hall, Lounge, Commercial Kitchen, Meeting, Laundry, ADA Restrooms, Main Living Room,
    2 Cold-Air Bunk Sleeping Dorms, 2 3-Basin Communal Tile Bathrooms w/ recessed sinks & tiled showers, Mailroom, 15 Study Rooms, 2 Stairwells, Elevator)
  - Built-in BVH coplanar SAT resolver (dot >= 0.9940 -> 0/0/0 at 4mm & 6mm) & centroid-referenced outward closed-shell enforcer (0 inverted).
"""
from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_fairway_cooperative_2101b77"
COLL_NAME = f"Asset_{ASSET_ID}"
SCENE_NAME = f"Building_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = REPO / "modular/buildings" / f"{ASSET_ID}.blend"

# Exact local-to-world frame aligned to OSM Way 220568267 (V00 origin, V01->V02 long axis)
ORIGIN = Vector((-1148.6409, 524.7750, 0.0))
U_AXIS = Vector((0.514994, -0.857194, 0.0)).normalized()  # NW -> SE (-59.003 deg)
V_AXIS = Vector((0.857194, 0.514994, 0.0)).normalized()   # SW -> NE (+30.997 deg)

# Building envelope & story elevations (3 full occupied stories)
MAIN_U0, MAIN_U1 = 0.00, 34.76
MAIN_V0, MAIN_V1 = 0.00, 15.39
WALL_T = 0.34
EXT_T = 0.22
PT = 0.14  # interior partition thickness

Z_F0, Z_C0 = 0.15, 2.95   # Walkout Basement / Lower Ground Floor
Z_L1, Z_F1, Z_C1 = 3.00, 3.30, 6.10  # Main First Floor
Z_L2, Z_F2, Z_C2 = 6.15, 6.45, 9.25  # Upper Second Floor
Z_EAVE = 9.45
Z_RIDGE = 13.65

# Octagonal Gazebo exact center & radius (matching OSM V05..V11)
GAZ_CU, GAZ_CV = 36.35, -1.78
GAZ_R = 4.35


def uv(u: float, v: float, z: float) -> Vector:
    return ORIGIN + U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


# ==============================================================================
# 1. OUTWARD CLOSED-SHELL ENFORCER & MESH BUILDER
# ==============================================================================
def _enforce_outward_closed_shells_bm(bm: bmesh.types.BMesh):
    """Centroid-referenced signed-volume outward normal enforcement (0 inverted closed shells!)."""
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        stack = [f]
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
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
                mat: bpy.types.Material, uv_scale: float = 1.0, uv_abs: bool = False):
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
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
        u_a, v_a, z_a = (u0 * uv_scale, v0 * uv_scale, z0 * uv_scale) if uv_abs else (0.0, 0.0, 0.0)
        faces_uv = [
            ((vs[0], vs[3], vs[2], vs[1]), [(u_a, v_a), (u_a + du, v_a), (u_a + du, v_a + dv), (u_a, v_a + dv)]),
            ((vs[4], vs[5], vs[6], vs[7]), [(u_a, v_a), (u_a + du, v_a), (u_a + du, v_a + dv), (u_a, v_a + dv)]),
            ((vs[0], vs[1], vs[5], vs[4]), [(u_a, z_a), (u_a + du, z_a), (u_a + du, z_a + dz), (u_a, z_a + dz)]),
            ((vs[2], vs[3], vs[7], vs[6]), [(u_a, z_a), (u_a + du, z_a), (u_a + du, z_a + dz), (u_a, z_a + dz)]),
            ((vs[3], vs[0], vs[4], vs[7]), [(v_a, z_a), (v_a + dv, z_a), (v_a + dv, z_a + dz), (v_a, z_a + dz)]),
            ((vs[1], vs[2], vs[6], vs[5]), [(v_a, z_a), (v_a + dv, z_a), (v_a + dv, z_a + dz), (v_a, z_a + dz)]),
        ]
        uv_layer = self.bm.loops.layers.uv.verify()
        for fverts, uvs in faces_uv:
            f = self.bm.faces.new(fverts)
            f.material_index = mid
            for lp, c in zip(f.loops, uvs):
                lp[uv_layer].uv = c

    def add_rotated_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                        yaw: float, mat: bpy.types.Material, pitch: float = 0.0, uv_scale: float = 1.0):
        if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
            return
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        local = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)),  Vector((hx, -hy, hz)),  Vector((hx, hy, hz)),  Vector((-hx, hy, hz)),
        ]
        vs = [self.bm.verts.new(uv(cu + (R @ p).x, cv + (R @ p).y, cz + (R @ p).z)) for p in local]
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
                        yaw: float, mat: bpy.types.Material, bevel_r: float = 0.032, segs: int = 2,
                        pitch: float = 0.0, uv_scale: float = 1.0):
        """Softly beveled closed solid box (cushions, armrests, mattresses, pillows) w/ zero sharp boxy edges."""
        if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
            return
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
        r_eff = min(bevel_r, min(sx, sy, sz) * 0.36)
        bm_t = bmesh.new()
        bmesh.ops.create_cube(bm_t, size=1.0)
        for v in bm_t.verts:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        if r_eff > 1e-4:
            bmesh.ops.bevel(bm_t, geom=list(bm_t.edges), offset=r_eff, segments=max(3, segs),
                            profile=0.5, affect="EDGES", clamp_overlap=True)
        uv_layer = self.bm.loops.layers.uv.verify()
        vmap = {}
        for vt in bm_t.verts:
            p = R @ vt.co
            vmap[vt.index] = self.bm.verts.new(uv(cu + p.x, cv + p.y, cz + p.z))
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
            c0.append(self.bm.verts.new(uv(*(a + off))))
            c1.append(self.bm.verts.new(uv(*(b + off))))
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
                     mat: bpy.types.Material, uv_scale: float = 0.5, uv_plane: str = "uv"):
        """Closed solid prism between matching bottom and top 3D local (u,v,z) rings."""
        n = len(bot_pts)
        assert n == len(top_pts) and n >= 3
        mid = self._mid(mat)
        uv_layer = self.bm.loops.layers.uv.verify()
        bv = [self.bm.verts.new(uv(*p)) for p in bot_pts]
        tv = [self.bm.verts.new(uv(*p)) for p in top_pts]
        # Auto-orient top face outward
        p0, p1, p2 = Vector(top_pts[0]), Vector(top_pts[1]), Vector(top_pts[2])
        fn = (p1 - p0).cross(p2 - p0)
        cb = sum((Vector(p) for p in bot_pts), Vector((0, 0, 0))) / n
        ct = sum((Vector(p) for p in top_pts), Vector((0, 0, 0))) / n
        if fn.dot(ct - cb) < 0:
            bv.reverse(); tv.reverse()
            bot_pts = list(reversed(bot_pts)); top_pts = list(reversed(top_pts))
        def _pt_uv(pt):
            if uv_plane == "uz":
                return (pt[0] * uv_scale, pt[2] * uv_scale)
            if uv_plane == "vz":
                return (pt[1] * uv_scale, pt[2] * uv_scale)
            return (pt[0] * uv_scale, pt[1] * uv_scale)
        f_top = self.bm.faces.new(tuple(tv))
        f_top.material_index = mid
        for lp, pt in zip(f_top.loops, top_pts):
            lp[uv_layer].uv = _pt_uv(pt)
        f_bot = self.bm.faces.new(tuple(reversed(bv)))
        f_bot.material_index = mid
        for lp, pt in zip(f_bot.loops, reversed(bot_pts)):
            lp[uv_layer].uv = _pt_uv(pt)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((bv[i], bv[j], tv[j], tv[i]))
            f.material_index = mid
            L = math.hypot(bot_pts[j][0] - bot_pts[i][0], bot_pts[j][1] - bot_pts[i][1])
            H = abs(top_pts[i][2] - bot_pts[i][2])
            for lp, c in zip(f.loops, [(0, 0), (L * uv_scale, 0), (L * uv_scale, H * uv_scale), (0, H * uv_scale)]):
                lp[uv_layer].uv = c

    def add_quad_slab(self, pts_local: list[tuple[float, float, float]], thick: float,
                      mat: bpy.types.Material, uv_scale: float = 0.5):
        """Extrude a planar 3D polygon (local u,v,z) along -normal by `thick` into a closed watertight slab."""
        n = len(pts_local)
        p0, p1, p2 = Vector(pts_local[0]), Vector(pts_local[1]), Vector(pts_local[2])
        nrm = (p1 - p0).cross(p2 - p0).normalized()
        if nrm.z < 0:
            pts_local = list(reversed(pts_local))
            nrm = -nrm
        bot = [tuple(Vector(p) - nrm * thick) for p in pts_local]
        self.add_prism_3d(bot, pts_local, mat, uv_scale=uv_scale)

    def add_textured_quad_box(self, cu: float, cv: float, cz: float, nu: float, nv: float,
                              w: float, h: float, thick: float, front_mat: bpy.types.Material,
                              back_mat: bpy.types.Material):
        """Closed box whose +front face (normal=(nu,nv,0)) has exact non-mirrored [0..1] UVs."""
        nrm = Vector((nu, nv, 0.0)).normalized()
        right = Vector((0.0, 0.0, 1.0)).cross(nrm).normalized()
        up = Vector((0.0, 0.0, 1.0))
        hw, hh = w * 0.5, h * 0.5
        c = Vector((cu, cv, cz))
        # Front face at +thick, back face at 0.0
        f0 = c - right * hw - up * hh + nrm * thick
        f1 = c + right * hw - up * hh + nrm * thick
        f2 = c + right * hw + up * hh + nrm * thick
        f3 = c - right * hw + up * hh + nrm * thick
        b0 = f0 - nrm * thick; b1 = f1 - nrm * thick; b2 = f2 - nrm * thick; b3 = f3 - nrm * thick
        vf = [self.bm.verts.new(uv(*p)) for p in (f0, f1, f2, f3)]
        vb = [self.bm.verts.new(uv(*p)) for p in (b0, b1, b2, b3)]
        uv_layer = self.bm.loops.layers.uv.verify()
        m_fr = self._mid(front_mat)
        m_bk = self._mid(back_mat)
        # Front face: (f0, f1, f2, f3) -> normal = (f1-f0)x(f3-f0) = right x up = -nrm? Wait:
        # right = up x nrm => right x up = (up x nrm) x up = nrm!! Let's verify:
        # If nrm=(0,-1,0) (-v), up=(0,0,1), right = up x nrm = (1,0,0) (+u).
        # Then (f1-f0)=+u, (f3-f0)=+z, (+u) x (+z) = -v = nrm!! EXACT!
        # And UV (0,0)->f0 (bottom-left), (1,0)->f1 (bottom-right), (1,1)->f2 (top-right), (0,1)->f3 (top-left)!
        # Check mirrored test: right.dot(f1-f0) = +w > 0, du_sign = 1 - 0 = +1 > 0 -> POSITIVE (0 mirrored!)
        ff = self.bm.faces.new((vf[0], vf[1], vf[2], vf[3]))
        ff.material_index = m_fr
        for lp, c2 in zip(ff.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_layer].uv = c2
        fb = self.bm.faces.new((vb[3], vb[2], vb[1], vb[0]))
        fb.material_index = m_bk
        for lp, c2 in zip(fb.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[uv_layer].uv = c2
        sides = [
            (vb[0], vb[1], vf[1], vf[0]), (vb[1], vb[2], vf[2], vf[1]),
            (vb[2], vb[3], vf[3], vf[2]), (vb[3], vb[0], vf[0], vf[3]),
        ]
        for sv in sides:
            fs = self.bm.faces.new(sv)
            fs.material_index = m_bk
            for lp, c2 in zip(fs.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                lp[uv_layer].uv = c2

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


# ==============================================================================
# 2. PACKED HIGH-RES ANTIALIASED SERIF RGBA TEXTURES (11 PACKED, ZERO EXTERNAL!)
# ==============================================================================
def generate_textures() -> dict[str, bpy.types.Image]:
    """Load & pack all 11 2x-supersampled antialiased serif/heraldic/flag RGBA PNGs."""
    tex_dir = REPO / "audit" / ASSET_ID / "second_pass/revision_r02/textures"
    mapping = {
        "Sign_BYX_Pediment": "FW_Sign_BYX_Pediment.png",
        "Sign_BYX_RoofWell": "FW_Sign_BYX_RoofWell.png",
        "Sign_BYX_Bench": "FW_Sign_BYX_Bench.png",
        "Sign_Heritage": "FW_Sign_Heritage.png",
        "Sign_Exit": "FW_Sign_Exit.png",
        "Chimney_Crest": "FW_Chimney_Crest.png",
        "Flag_USA": "FW_Flag_USA.png",
        "Art_Campus": "FW_Art_Campus.png",
        "Art_BYX_Crest": "FW_Art_BYX_Crest.png",
        "TV_Display": "FW_TV_Display.png",
        "Whiteboard": "FW_Whiteboard.png",
    }
    T: dict[str, bpy.types.Image] = {}
    for key, fname in mapping.items():
        p = tex_dir / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing pre-rendered serif RGBA texture: {p}")
        img = bpy.data.images.load(str(p))
        img.name = fname
        img.pack()
        img.filepath = ""
        T[key] = img
    return T


# ==============================================================================
# 3. MULTI-NODE PROCEDURAL PBR MATERIALS (0 FLAT 2-NODE SHADERS!)
# ==============================================================================
def make_materials(T: dict[str, bpy.types.Image]) -> dict[str, bpy.types.Material]:
    M: dict[str, bpy.types.Material] = {}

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

    def pbr_noise(name, c1, c2, rough=0.65, metal=0.0, scale=14.0, bump_s=0.12, detail=6.0, emit=0.0):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = detail
        ns.inputs["Roughness"].default_value = 0.62
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*c1, 1.0)
        mx.inputs["B"].default_value = (*c2, 1.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        bp.inputs["Distance"].default_value = 0.015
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

    def pbr_brick(name, c1, c2, mortar, scale=4.2, bw=0.52, bh=0.18, ms=0.022, rough=0.82, bump_s=0.25, coord="UV"):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = bh
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.08
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.5
        ns.inputs["Detail"].default_value = 4.0
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 0.16
        mx.inputs["B"].default_value = (0.86, 0.85, 0.83, 1.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        bp.inputs["Distance"].default_value = 0.020
        nt.links.new(tc.outputs[coord], bk.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def pbr_wood(name, c1, c2, rough=0.45, scale=8.0, bump_s=0.06):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * 0.45, scale * 0.45, scale * 0.08)
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.inputs["Scale"].default_value = 2.6
        wv.inputs["Distortion"].default_value = 1.6
        wv.inputs["Detail"].default_value = 3.0
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*c1, 1.0)
        mx.inputs["B"].default_value = (*c2, 1.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        bp.inputs["Distance"].default_value = 0.005
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def pbr_img(name, img: bpy.types.Image, rough=0.45, emit=0.0):
        _, nt, bsdf, _ = _new(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit > 0.0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit

    # --- EXTERIOR MATERIALS (CALIBRATED LINEAR RGB FOR AGX -> 4K DRONE PHOTOS!) ---
    pbr_brick("Ext_Brick_Golden", (0.43, 0.215, 0.070), (0.31, 0.145, 0.042), (0.42, 0.37, 0.31), scale=4.6, bw=0.52, bh=0.17, ms=0.022, rough=0.80, bump_s=0.34)
    pbr_brick("Ext_Brick_Accent", (0.145, 0.056, 0.024), (0.100, 0.038, 0.015), (0.32, 0.28, 0.24), scale=4.6, bw=0.52, bh=0.17, ms=0.022, rough=0.82, bump_s=0.30)
    pbr_brick("Ext_CMU_Cream", (0.54, 0.48, 0.39), (0.46, 0.40, 0.32), (0.36, 0.33, 0.29), scale=2.2, bw=0.82, bh=0.35, ms=0.018, rough=0.88, bump_s=0.32)
    pbr_brick("Ext_CMU_Tan", (0.31, 0.23, 0.145), (0.24, 0.175, 0.11), (0.28, 0.24, 0.20), scale=2.2, bw=0.82, bh=0.35, ms=0.018, rough=0.88, bump_s=0.32)
    pbr_brick("Ext_Roof_Shingle", (0.150, 0.170, 0.200), (0.100, 0.115, 0.140), (0.045, 0.050, 0.060), scale=4.2, bw=0.70, bh=0.26, ms=0.024, rough=0.84, bump_s=0.36)
    pbr_brick("Ext_Clapboard_White", (0.85, 0.84, 0.81), (0.79, 0.78, 0.75), (0.58, 0.58, 0.56), scale=4.5, bw=2.8, bh=0.20, ms=0.016, rough=0.62, bump_s=0.18)
    pbr_noise("Ext_White_Trim", (0.88, 0.87, 0.84), (0.82, 0.81, 0.78), rough=0.48, scale=18.0, bump_s=0.05)
    pbr_noise("Ext_Limestone", (0.64, 0.59, 0.50), (0.54, 0.49, 0.41), rough=0.82, scale=10.0, bump_s=0.20)
    pbr_noise("Ext_Concrete", (0.54, 0.53, 0.50), (0.45, 0.44, 0.41), rough=0.88, scale=12.0, bump_s=0.22)
    pbr_noise("Ext_TPO_Roof", (0.76, 0.76, 0.74), (0.68, 0.68, 0.66), rough=0.72, scale=6.0, bump_s=0.08)
    pbr_noise("Ext_Dark_Bronze", (0.08, 0.08, 0.09), (0.13, 0.12, 0.13), rough=0.38, metal=0.65, scale=22.0, bump_s=0.04)
    pbr_noise("Ext_Galv_Metal", (0.58, 0.60, 0.62), (0.46, 0.48, 0.51), rough=0.36, metal=0.82, scale=18.0, bump_s=0.08)
    pbr_noise("Ext_Louver_Dark", (0.12, 0.13, 0.15), (0.08, 0.09, 0.10), rough=0.58, metal=0.35, scale=26.0, bump_s=0.12)
    pbr_noise("Ext_BYX_Purple", (0.20, 0.075, 0.36), (0.15, 0.055, 0.28), rough=0.55, scale=16.0, bump_s=0.08)
    pbr_brick("Int_Firebox_Soot", (0.065, 0.055, 0.048), (0.038, 0.032, 0.028), (0.025, 0.022, 0.020), scale=5.0, bw=0.45, bh=0.16, ms=0.020, rough=0.92, bump_s=0.34)

    # Non-TIR Architectural Fresnel Glazing (Transparent + Glossy + LightPath Shadow -> crystal-clear interiors!)
    _, nt, bsdf, out = _new("Glazing_Clear")
    nt.nodes.remove(bsdf)
    lp = nt.nodes.new("ShaderNodeLightPath")
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.46
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.93, 0.96, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.86, 0.92, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    m1 = nt.nodes.new("ShaderNodeMixShader")
    m2 = nt.nodes.new("ShaderNodeMixShader")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.32
    nt.links.new(fr.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], m1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], m1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])

    # --- INTERIOR ARCHITECTURAL & FURNISHING PBR MATERIALS ---
    pbr_noise("Int_Drywall_Warm", (0.86, 0.83, 0.77), (0.82, 0.79, 0.73), rough=0.86, scale=16.0, bump_s=0.05)
    pbr_noise("Int_Drywall_Light", (0.89, 0.88, 0.85), (0.85, 0.84, 0.81), rough=0.85, scale=16.0, bump_s=0.05)
    pbr_noise("Int_Wainscot_Dark", (0.14, 0.15, 0.17), (0.11, 0.12, 0.14), rough=0.60, scale=18.0, bump_s=0.06)
    pbr_noise("Int_Baseboard_Dark", (0.20, 0.16, 0.13), (0.16, 0.13, 0.10), rough=0.52, scale=16.0, bump_s=0.06)
    pbr_noise("Int_Trim_White", (0.93, 0.92, 0.90), (0.89, 0.88, 0.86), rough=0.45, scale=18.0, bump_s=0.04)
    pbr_noise("Int_Ceiling_White", (0.93, 0.93, 0.91), (0.90, 0.90, 0.88), rough=0.88, scale=14.0, bump_s=0.04)
    pbr_brick("Int_Ceiling_ACT", (0.91, 0.91, 0.89), (0.88, 0.88, 0.86), (0.64, 0.64, 0.62), scale=1.6, bw=1.20, bh=0.60, ms=0.015, rough=0.88, bump_s=0.10)
    pbr_brick("Int_Plank_Tile", (0.42, 0.40, 0.37), (0.34, 0.32, 0.29), (0.26, 0.25, 0.23), scale=2.2, bw=1.20, bh=0.22, ms=0.010, rough=0.48, bump_s=0.10)
    pbr_brick("Int_Quarry_Tile", (0.50, 0.32, 0.24), (0.44, 0.28, 0.20), (0.32, 0.28, 0.25), scale=3.8, bw=0.45, bh=0.45, ms=0.020, rough=0.55, bump_s=0.14)
    pbr_brick("Int_Restroom_Tile", (0.85, 0.85, 0.83), (0.80, 0.80, 0.78), (0.56, 0.56, 0.54), scale=4.5, bw=0.35, bh=0.35, ms=0.018, rough=0.32, bump_s=0.12)
    pbr_brick("Int_Subway_Tile", (0.94, 0.94, 0.92), (0.90, 0.90, 0.88), (0.68, 0.68, 0.66), scale=5.5, bw=0.50, bh=0.24, ms=0.020, rough=0.22, bump_s=0.14)
    pbr_wood("Int_Oak_Floor", (0.48, 0.32, 0.17), (0.36, 0.23, 0.11), rough=0.36, scale=7.0, bump_s=0.08)
    pbr_wood("Int_Wood_Oak", (0.54, 0.38, 0.21), (0.42, 0.28, 0.14), rough=0.42, scale=9.0, bump_s=0.08)
    pbr_wood("Int_Wood_Walnut", (0.30, 0.18, 0.10), (0.22, 0.12, 0.06), rough=0.38, scale=9.0, bump_s=0.08)
    pbr_wood("Int_Wood_Maple", (0.72, 0.58, 0.38), (0.62, 0.48, 0.30), rough=0.38, scale=10.0, bump_s=0.06)
    pbr_wood("Int_Espresso_Trim", (0.14, 0.09, 0.06), (0.10, 0.06, 0.04), rough=0.40, scale=10.0, bump_s=0.06)
    pbr_noise("Int_Carpet_Corr", (0.30, 0.31, 0.34), (0.24, 0.25, 0.28), rough=0.92, scale=28.0, bump_s=0.14)
    pbr_noise("Int_Carpet_Study", (0.46, 0.43, 0.38), (0.39, 0.36, 0.31), rough=0.92, scale=26.0, bump_s=0.14)
    pbr_noise("Int_Rug_Burgundy", (0.14, 0.018, 0.026), (0.095, 0.012, 0.018), rough=0.92, scale=22.0, bump_s=0.12)
    pbr_noise("Int_Rug_Navy", (0.045, 0.085, 0.19), (0.030, 0.060, 0.14), rough=0.92, scale=22.0, bump_s=0.12)
    pbr_noise("Int_Stair_Concrete", (0.68, 0.67, 0.64), (0.60, 0.59, 0.56), rough=0.84, scale=14.0, bump_s=0.14)
    pbr_noise("Int_Counter_Granite", (0.46, 0.45, 0.44), (0.26, 0.25, 0.24), rough=0.24, scale=36.0, bump_s=0.05)
    pbr_noise("Int_Porcelain", (0.95, 0.95, 0.94), (0.91, 0.91, 0.90), rough=0.14, scale=16.0, bump_s=0.02)
    pbr_noise("Int_Stainless", (0.74, 0.75, 0.77), (0.66, 0.67, 0.70), rough=0.26, metal=0.90, scale=24.0, bump_s=0.03)
    pbr_noise("Int_Chrome", (0.86, 0.87, 0.89), (0.80, 0.81, 0.84), rough=0.12, metal=0.96, scale=26.0, bump_s=0.02)
    pbr_noise("Int_Steel_Painted", (0.22, 0.23, 0.25), (0.17, 0.18, 0.20), rough=0.45, metal=0.55, scale=18.0, bump_s=0.05)
    pbr_noise("Int_Stall_Partition", (0.48, 0.50, 0.53), (0.42, 0.44, 0.47), rough=0.48, scale=20.0, bump_s=0.06)
    pbr_noise("Int_Plastic_Dark", (0.09, 0.09, 0.10), (0.06, 0.06, 0.07), rough=0.32, scale=20.0, bump_s=0.04)
    pbr_noise("Int_Leather_Brown", (0.28, 0.15, 0.08), (0.20, 0.10, 0.05), rough=0.46, scale=18.0, bump_s=0.10)
    pbr_noise("Int_Fabric_Navy", (0.055, 0.10, 0.22), (0.038, 0.072, 0.16), rough=0.88, scale=24.0, bump_s=0.12)
    pbr_noise("Int_Fabric_Burgundy", (0.18, 0.022, 0.030), (0.12, 0.015, 0.020), rough=0.88, scale=24.0, bump_s=0.12)
    pbr_noise("Int_Fabric_Cream", (0.88, 0.85, 0.78), (0.82, 0.78, 0.71), rough=0.88, scale=24.0, bump_s=0.10)
    pbr_noise("Int_Fabric_Sage", (0.34, 0.44, 0.36), (0.28, 0.37, 0.30), rough=0.88, scale=24.0, bump_s=0.10)
    pbr_noise("Int_PingPong_Blue", (0.10, 0.28, 0.54), (0.08, 0.23, 0.46), rough=0.34, scale=18.0, bump_s=0.03)
    pbr_noise("Int_Paper_White", (0.95, 0.94, 0.92), (0.91, 0.90, 0.88), rough=0.78, scale=20.0, bump_s=0.04)
    pbr_noise("Int_Mirror", (0.94, 0.95, 0.96), (0.92, 0.93, 0.94), rough=0.02, metal=0.98, scale=24.0, bump_s=0.0)
    pbr_noise("Int_Luminaire_Lens", (1.00, 0.97, 0.90), (0.98, 0.94, 0.86), rough=0.25, scale=14.0, bump_s=0.02, emit=3.4)
    pbr_noise("Int_LED_Green", (0.18, 0.92, 0.42), (0.12, 0.82, 0.34), rough=0.25, scale=14.0, bump_s=0.02, emit=2.6)
    pbr_noise("Int_Fire_Glow", (1.00, 0.46, 0.10), (0.95, 0.28, 0.04), rough=0.35, scale=16.0, bump_s=0.04, emit=5.0)
    pbr_noise("Int_Book_Red", (0.56, 0.14, 0.14), (0.46, 0.10, 0.10), rough=0.75, scale=16.0, bump_s=0.06)
    pbr_noise("Int_Book_Blue", (0.16, 0.26, 0.48), (0.12, 0.20, 0.38), rough=0.75, scale=16.0, bump_s=0.06)
    pbr_noise("Int_Book_Gold", (0.68, 0.54, 0.22), (0.58, 0.44, 0.16), rough=0.75, scale=16.0, bump_s=0.06)
    pbr_noise("Int_Plant_Leaf", (0.16, 0.34, 0.14), (0.11, 0.26, 0.10), rough=0.65, scale=18.0, bump_s=0.08)
    pbr_noise("Int_Plant_Soil", (0.18, 0.13, 0.09), (0.13, 0.09, 0.06), rough=0.95, scale=28.0, bump_s=0.20)

    # Packed RGBA image materials
    pbr_img("Tex_BYX_Pediment", T["Sign_BYX_Pediment"], rough=0.52)
    pbr_img("Tex_BYX_RoofWell", T["Sign_BYX_RoofWell"], rough=0.60)
    pbr_img("Tex_BYX_Bench", T["Sign_BYX_Bench"], rough=0.55)
    pbr_img("Tex_Heritage", T["Sign_Heritage"], rough=0.45)
    pbr_img("Tex_Exit", T["Sign_Exit"], rough=0.25, emit=2.6)
    pbr_img("Tex_Chimney_Crest", T["Chimney_Crest"], rough=0.68)
    pbr_img("Tex_Flag_USA", T["Flag_USA"], rough=0.82)
    pbr_img("Tex_Art_Campus", T["Art_Campus"], rough=0.45)
    pbr_img("Tex_Art_BYX", T["Art_BYX_Crest"], rough=0.45)
    pbr_img("Tex_TV", T["TV_Display"], rough=0.22, emit=1.5)
    pbr_img("Tex_Whiteboard", T["Whiteboard"], rough=0.28)
    return M


# ==============================================================================
# 4. 2D RECTANGLE SPLITTING & LAYERED WALL / WINDOW / DOOR / SIGNAGE PRIMITIVES
# ==============================================================================
def split_rectangles_2d(a0: float, a1: float, z0: float, z1: float,
                        holes: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    """Split [a0,a1]x[z0,z1] into disjoint rectangles excluding all holes (0 blocked glazing!)."""
    rects = [(a0, a1, z0, z1)]
    for ha0, ha1, hz0, hz1 in holes:
        nxt = []
        for ra0, ra1, rz0, rz1 in rects:
            if ha1 <= ra0 + 1e-4 or ha0 >= ra1 - 1e-4 or hz1 <= rz0 + 1e-4 or hz0 >= rz1 - 1e-4:
                nxt.append((ra0, ra1, rz0, rz1))
                continue
            ia0, ia1 = max(ra0, ha0), min(ra1, ha1)
            iz0, iz1 = max(rz0, hz0), min(rz1, hz1)
            if ia0 > ra0 + 1e-4: nxt.append((ra0, ia0, rz0, rz1))
            if ia1 < ra1 - 1e-4: nxt.append((ia1, ra1, rz0, rz1))
            if iz0 > rz0 + 1e-4: nxt.append((ia0, ia1, rz0, iz0))
            if iz1 < rz1 - 1e-4: nxt.append((ia0, ia1, iz1, rz1))
        rects = nxt
    return rects


def add_native_light(name: str, ltype: str, u: float, v: float, z: float, energy: float,
                     color, sx: float, sy: float, coll, root):
    ld = bpy.data.lights.new(name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
    obj = bpy.data.objects.new(name, ld)
    obj.location = uv(u, v, z)
    obj.rotation_euler = (0.0, 0.0, math.atan2(U_AXIS.y, U_AXIS.x))
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    coll.objects.link(obj)
    obj.parent = root
    return obj


def emit_ext_wall(mb_ext: MeshBuilder, mb_int: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder,
                  axis: str, coord: float, in_sign: int, a0: float, a1: float,
                  openings: list[dict], M: dict):
    """Emit a 3-story exterior wall with alternating banded split-face CMU walkout base (0..3.15),
    golden-tan brick upper stories (3.15..9.45), crisp interior drywall + baseboards, and true cut-out openings!"""
    holes = [(op["a0"], op["a1"], op["z0"], op["z1"]) for op in openings]

    def put(mb, lo, hi, sa0, sa1, sz0, sz1, mat, uvs=1.0):
        if axis == "v":
            mb.add_box(sa0, lo, sz0, sa1, hi, sz1, mat, uvs, uv_abs=True)
        else:
            mb.add_box(lo, sa0, sz0, hi, sa1, sz1, mat, uvs, uv_abs=True)

    ext_lo, ext_hi = (coord, coord + EXT_T) if in_sign > 0 else (coord - EXT_T, coord)
    int_lo, int_hi = (coord + EXT_T, coord + WALL_T) if in_sign > 0 else (coord - WALL_T, coord - EXT_T)

    # 1. Alternating Cream & Warm Tan horizontal split-face CMU bands along walkout base Z = 0.00..3.15 (9 bands of 0.35m!)
    for bi in range(9):
        bz0, bz1 = bi * 0.35, (bi + 1) * 0.35
        bmat = M["Ext_CMU_Cream"] if (bi % 2 == 0) else M["Ext_CMU_Tan"]
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, bz0, bz1, holes):
            put(mb_ext, ext_lo, ext_hi, ra0, ra1, rz0, rz1, bmat, 0.85)

    # 2. Golden-tan running-bond brick upper floors Z = 3.15..9.45 (with subtle dark brick accent belt at Z=6.18..6.30!)
    for z_lo, z_hi, bmat in [
        (3.15, 6.18, M["Ext_Brick_Golden"]),
        (6.18, 6.30, M["Ext_Brick_Accent"]),
        (6.30, Z_EAVE, M["Ext_Brick_Golden"]),
    ]:
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z_lo, z_hi, holes):
            put(mb_ext, ext_lo, ext_hi, ra0, ra1, rz0, rz1, bmat, 1.0)

    # 3. Interior drywall layer (trimmed inside ends by WALL_T to eliminate corner overlaps!) + baseboards + L0 dark wainscot!
    ia0, ia1 = a0 + WALL_T, a1 - WALL_T
    for fl_idx, (iz0, iz1, wmat) in enumerate([
        (Z_F0, Z_C0, M["Int_Drywall_Light"]),
        (Z_F1, Z_C1, M["Int_Drywall_Warm"]),
        (Z_F2, Z_C2, M["Int_Drywall_Warm"]),
    ]):
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0, iz1, holes):
            put(mb_int, int_lo, int_hi, ra0, ra1, rz0, rz1, wmat, 0.5)
        # Continuous dark wood baseboard (14mm proud inside wall, skipping openings)
        b_lo, b_hi = (coord + WALL_T, coord + WALL_T + 0.015) if in_sign > 0 else (coord - WALL_T - 0.015, coord - WALL_T)
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0, iz0 + 0.11, holes):
            put(mb_trim, b_lo, b_hi, ra0, ra1, rz0, rz1, M["Int_Baseboard_Dark"], 0.5)
        # Level 0 signature charcoal wainscot lower panel (z = Z_F0+0.11 .. Z_F0+1.05, matching purduebyx_chapter1.jpeg!)
        if fl_idx == 0:
            w_lo, w_hi = (coord + WALL_T, coord + WALL_T + 0.010) if in_sign > 0 else (coord - WALL_T - 0.010, coord - WALL_T)
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0 + 0.11, iz0 + 1.05, holes):
                put(mb_int, w_lo, w_hi, ra0, ra1, rz0, rz1, M["Int_Wainscot_Dark"], 0.5)
            # Crisp dark wainscot chair rail cap
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(ia0, ia1, iz0 + 1.05, iz0 + 1.09, holes):
                put(mb_trim, b_lo, b_hi, ra0, ra1, rz0, rz1, M["Int_Wainscot_Dark"], 0.5)

    # 4. Windows, French Walkout Doors, Entry Doors & Oval Oculus Window inside punched openings!
    for op in openings:
        oa0, oa1, oz0, oz1 = op["a0"], op["a1"], op["z0"], op["z1"]
        kind = op["kind"]
        jlo, jhi = (coord + 0.01, coord + WALL_T - 0.01) if in_sign > 0 else (coord - WALL_T + 0.01, coord - 0.01)
        jt = 0.045
        elo, ehi = (coord - 0.045, coord + 0.02) if in_sign > 0 else (coord - 0.02, coord + 0.045)
        glo, ghi = (coord + 0.10, coord + 0.12) if in_sign > 0 else (coord - 0.12, coord - 0.10)
        mlo, mhi = (coord + 0.08, coord + 0.14) if in_sign > 0 else (coord - 0.14, coord - 0.08)

        if kind != "oculus":
            # Cased white interior & exterior jamb lining spanning full WALL_T (zero raw brick jambs!)
            put(mb_trim, jlo, jhi, oa0, oa1, oz0, oz0 + jt, M["Ext_White_Trim"])
            put(mb_trim, jlo, jhi, oa0, oa1, oz1 - jt, oz1, M["Ext_White_Trim"])
            put(mb_trim, jlo, jhi, oa0, oa0 + jt, oz0 + jt, oz1 - jt, M["Ext_White_Trim"])
            put(mb_trim, jlo, jhi, oa1 - jt, oa1, oz0 + jt, oz1 - jt, M["Ext_White_Trim"])
            # Proud white interior casing trim (14mm proud on interior face)
            clo, chi = (coord + WALL_T, coord + WALL_T + 0.016) if in_sign > 0 else (coord - WALL_T - 0.016, coord - WALL_T)
            cw = 0.075
            put(mb_trim, clo, chi, oa0 - cw, oa1 + cw, oz1, oz1 + cw, M["Int_Trim_White"])
            put(mb_trim, clo, chi, oa0 - cw, oa0, oz0, oz1, M["Int_Trim_White"])
            put(mb_trim, clo, chi, oa1, oa1 + cw, oz0, oz1, M["Int_Trim_White"])
            if kind != "door_entry" and kind != "door_french" and kind != "door_service":
                put(mb_trim, clo, chi, oa0 - cw - 0.02, oa1 + cw + 0.02, oz0 - 0.04, oz0 + 0.005, M["Int_Trim_White"])

        if kind in ("win_6over6", "win_3pane", "win_narrow"):
            # Limestone projecting window sill
            put(mb_trim, elo, ehi, oa0 - 0.06, oa1 + 0.06, oz0 - 0.09, oz0 + 0.01, M["Ext_Limestone"])
            # Exterior white brickmould surround
            bmlo, bmhi = (coord - 0.022, coord + 0.02) if in_sign > 0 else (coord - 0.02, coord + 0.022)
            put(mb_trim, bmlo, bmhi, oa0 - 0.04, oa1 + 0.04, oz1, oz1 + 0.06, M["Ext_White_Trim"])
            put(mb_trim, bmlo, bmhi, oa0 - 0.04, oa0, oz0, oz1, M["Ext_White_Trim"])
            put(mb_trim, bmlo, bmhi, oa1, oa1 + 0.04, oz0, oz1, M["Ext_White_Trim"])
            # Crystal-clear non-TIR Fresnel glazing pane
            put(mb_glass, glo, ghi, oa0 + jt, oa1 - jt, oz0 + jt, oz1 - jt, M["Glazing_Clear"])
            # Authentic white muntin grids (6-over-6 or 3-pane horizontal casement!)
            if kind == "win_6over6":
                zm = 0.5 * (oz0 + oz1)
                put(mb_trim, mlo, mhi, oa0 + jt, oa1 - jt, zm - 0.022, zm + 0.022, M["Ext_White_Trim"])
                for f_v in (1 / 3, 2 / 3):
                    ma = oa0 + (oa1 - oa0) * f_v
                    put(mb_trim, mlo, mhi, ma - 0.012, ma + 0.012, oz0 + jt, oz1 - jt, M["Ext_White_Trim"])
                for f_h in (0.25, 0.75):
                    mz = oz0 + (oz1 - oz0) * f_h
                    put(mb_trim, mlo, mhi, oa0 + jt, oa1 - jt, mz - 0.010, mz + 0.010, M["Ext_White_Trim"])
            elif kind == "win_3pane":
                for f_v in (1 / 3, 2 / 3):
                    ma = oa0 + (oa1 - oa0) * f_v
                    put(mb_trim, mlo, mhi, ma - 0.024, ma + 0.024, oz0 + jt, oz1 - jt, M["Ext_White_Trim"])
                zm = 0.5 * (oz0 + oz1)
                put(mb_trim, mlo, mhi, oa0 + jt, oa1 - jt, zm - 0.014, zm + 0.014, M["Ext_White_Trim"])
            elif kind == "win_narrow":
                zm = 0.5 * (oz0 + oz1)
                put(mb_trim, mlo, mhi, oa0 + jt, oa1 - jt, zm - 0.018, zm + 0.018, M["Ext_White_Trim"])

        elif kind == "oculus":
            # Signature Fairway Oval Wheel-Mullioned Oculus Window (fairway1.jpeg & fairway2.jpeg!)
            # Sealed 100% cleanly into golden-brick & interior drywall via curved quadrant spandrel wedges!
            ca = 0.5 * (oa0 + oa1)
            cz = 0.5 * (oz0 + oz1)
            ra = 0.5 * (oa1 - oa0)
            rz = 0.5 * (oz1 - oz0)
            uv_pl = "uz" if axis == "v" else "vz"

            def _pt3(a_val, d_val, z_val):
                return (a_val, d_val, z_val) if axis == "v" else (d_val, a_val, z_val)

            # 4 single-piece curved corner spandrels filling [oa0..oa1] x [oz0..oz1] OUTSIDE the exact ellipse (ZERO voids, ZERO SAT!)
            corners = [(oa1, oz1), (oa0, oz1), (oa0, oz0), (oa1, oz0)]
            n_q = 6
            for q, (ca_c, cz_c) in enumerate(corners):
                arc_pts_e0, arc_pts_e1 = [_pt3(ca_c, ext_lo, cz_c)], [_pt3(ca_c, ext_hi, cz_c)]
                arc_pts_i0, arc_pts_i1 = [_pt3(ca_c, int_lo, cz_c)], [_pt3(ca_c, int_hi, cz_c)]
                for k in range(n_q + 1):
                    tk = (q + k / n_q) * (math.pi * 0.5)
                    ap, zp = ca + ra * math.cos(tk), cz + rz * math.sin(tk)
                    arc_pts_e0.append(_pt3(ap, ext_lo, zp)); arc_pts_e1.append(_pt3(ap, ext_hi, zp))
                    arc_pts_i0.append(_pt3(ap, int_lo, zp)); arc_pts_i1.append(_pt3(ap, int_hi, zp))
                mb_ext.add_prism_3d(arc_pts_e0, arc_pts_e1, M["Ext_Brick_Golden"], uv_scale=1.0, uv_plane=uv_pl)
                mb_int.add_prism_3d(arc_pts_i0, arc_pts_i1, M["Int_Drywall_Warm"], uv_scale=0.5, uv_plane=uv_pl)

            # Elliptical 24-gon Fresnel glazing pane strictly inside the oval aperture (0 brick overlap!)
            n_g = 24
            g_bot, g_top = [], []
            for k in range(n_g):
                tk = 2.0 * math.pi * k / n_g
                ga, gz = ca + (ra - 0.038) * math.cos(tk), cz + (rz - 0.038) * math.sin(tk)
                g_bot.append(_pt3(ga, glo, gz))
                g_top.append(_pt3(ga, ghi, gz))
            mb_glass.add_prism_3d(g_bot, g_top, M["Glazing_Clear"], uv_scale=1.0, uv_plane=uv_pl)

            # Curved elliptical white jamb sleeve cleanly inset 10mm inside spandrel + proud bronze/white oval bezels!
            nsegs = 24
            for k in range(nsegs):
                t0 = 2.0 * math.pi * k / nsegs
                t1 = 2.0 * math.pi * (k + 1) / nsegs
                a_o0, z_o0 = ca + (ra - 0.010) * math.cos(t0), cz + (rz - 0.010) * math.sin(t0)
                a_o1, z_o1 = ca + (ra - 0.010) * math.cos(t1), cz + (rz - 0.010) * math.sin(t1)
                a_i0, z_i0 = ca + (ra - 0.040) * math.cos(t0), cz + (rz - 0.040) * math.sin(t0)
                a_i1, z_i1 = ca + (ra - 0.040) * math.cos(t1), cz + (rz - 0.040) * math.sin(t1)
                ojlo, ojhi = (coord + 0.035, coord + WALL_T - 0.045) if in_sign > 0 else (coord - WALL_T + 0.045, coord - 0.035)
                mb_trim.add_prism_3d(
                    [_pt3(a_o0, ojlo, z_o0), _pt3(a_o1, ojlo, z_o1), _pt3(a_i1, ojlo, z_i1), _pt3(a_i0, ojlo, z_i0)],
                    [_pt3(a_o0, ojhi, z_o0), _pt3(a_o1, ojhi, z_o1), _pt3(a_i1, ojhi, z_i1), _pt3(a_i0, ojhi, z_i0)],
                    M["Ext_White_Trim"], uv_scale=0.5, uv_plane=uv_pl,
                )
                a_b0, z_b0 = ca + (ra - 0.010) * math.cos(t0), cz + (rz - 0.010) * math.sin(t0)
                a_b1, z_b1 = ca + (ra - 0.010) * math.cos(t1), cz + (rz - 0.010) * math.sin(t1)
                mb_trim.add_horiz_cyl(_pt3(a_b0, coord - in_sign * 0.018, z_b0),
                                      _pt3(a_b1, coord - in_sign * 0.018, z_b1), 0.044, 8, M["Ext_Dark_Bronze"])
                mb_trim.add_horiz_cyl(_pt3(a_b0, coord + in_sign * (WALL_T + 0.008), z_b0),
                                      _pt3(a_b1, coord + in_sign * (WALL_T + 0.008), z_b1), 0.042, 8, M["Int_Trim_White"])
            # 8 white radiating spokes + central circular hub cleanly inside oval bezel
            for k in range(8):
                ang = k * (math.pi / 4.0)
                a_e, z_e = ca + (ra - 0.025) * math.cos(ang), cz + (rz - 0.025) * math.sin(ang)
                mb_trim.add_horiz_cyl(_pt3(ca, coord + in_sign * 0.09, cz),
                                      _pt3(a_e, coord + in_sign * 0.09, z_e), 0.014, 6, M["Ext_White_Trim"])
            mb_trim.add_horiz_cyl(_pt3(ca, coord + in_sign * 0.06, cz),
                                  _pt3(ca, coord + in_sign * 0.13, cz), 0.065, 10, M["Ext_White_Trim"])

        elif kind in ("door_french", "door_entry"):
            # Paired double glass doors (white French 4-lite walkout OR dark-bronze main BYX entry w/ sidelights!)
            dmat = M["Ext_White_Trim"] if kind == "door_french" else M["Ext_Dark_Bronze"]
            dlo, dhi = (coord + 0.08, coord + 0.14) if in_sign > 0 else (coord - 0.14, coord - 0.08)
            am = 0.5 * (oa0 + oa1)
            # Threshold sill
            put(mb_trim, jlo, jhi, oa0, oa1, oz0, oz0 + 0.025, M["Int_Stainless"])
            # Two door leaves with stiles, rails, glass panes & stainless pull handles
            for l0, l1 in ((oa0 + jt, am - 0.01), (am + 0.01, oa1 - jt)):
                put(mb_trim, dlo, dhi, l0, l1, oz0 + 0.025, oz0 + 0.36, dmat)
                put(mb_trim, dlo, dhi, l0, l1, oz1 - 0.16, oz1 - jt, dmat)
                put(mb_trim, dlo, dhi, l0, l0 + 0.10, oz0 + 0.36, oz1 - 0.16, dmat)
                put(mb_trim, dlo, dhi, l1 - 0.10, l1, oz0 + 0.36, oz1 - 0.16, dmat)
                put(mb_glass, glo, ghi, l0 + 0.10, l1 - 0.10, oz0 + 0.36, oz1 - 0.16, M["Glazing_Clear"])
                if kind == "door_french":
                    # 4-lite white mullions per French leaf (fairway2.jpeg!)
                    lm = 0.5 * (l0 + l1)
                    zm = 0.5 * (oz0 + 0.36 + oz1 - 0.16)
                    put(mb_trim, dlo, dhi, lm - 0.012, lm + 0.012, oz0 + 0.36, oz1 - 0.16, dmat)
                    put(mb_trim, dlo, dhi, l0 + 0.10, l1 - 0.10, zm - 0.012, zm + 0.012, dmat)
            # Brushed stainless vertical pull bars + solid top/bottom standoff brackets into door stiles (0 floating!)
            for ha in (am - 0.07, am + 0.07):
                for ho, h_anch in ((dlo - 0.032, dlo + 0.010), (dhi + 0.032, dhi - 0.010)):
                    if axis == "v":
                        mb_trim.add_cylinder(ha, ho, oz0 + 0.88, oz0 + 1.24, 0.011, 0.011, 8, M["Int_Stainless"])
                        for zst in (oz0 + 0.91, oz0 + 1.21):
                            mb_trim.add_horiz_cyl((ha, h_anch, zst), (ha, ho, zst), 0.009, 6, M["Int_Stainless"])
                    else:
                        mb_trim.add_cylinder(ho, ha, oz0 + 0.88, oz0 + 1.24, 0.011, 0.011, 8, M["Int_Stainless"])
                        for zst in (oz0 + 0.91, oz0 + 1.21):
                            mb_trim.add_horiz_cyl((h_anch, ha, zst), (ho, ha, zst), 0.009, 6, M["Int_Stainless"])

        elif kind == "door_service":
            dlo, dhi = (coord + 0.08, coord + 0.14) if in_sign > 0 else (coord - 0.14, coord - 0.08)
            put(mb_trim, dlo, dhi, oa0 + jt, oa1 - jt, oz0 + 0.02, oz1 - jt, M["Ext_White_Trim"])
            ha = oa1 - jt - 0.10
            for ho, h_anch in ((dlo - 0.028, dlo + 0.010), (dhi + 0.028, dhi - 0.010)):
                if axis == "v":
                    mb_trim.add_horiz_cyl((ha, h_anch, oz0 + 1.00), (ha, ho, oz0 + 1.00), 0.012, 8, M["Int_Stainless"])
                    mb_trim.add_cylinder(ha, ho, oz0 + 0.96, oz0 + 1.04, 0.020, 0.020, 8, M["Int_Stainless"])
                else:
                    mb_trim.add_horiz_cyl((h_anch, ha, oz0 + 1.00), (ho, ha, oz0 + 1.00), 0.012, 8, M["Int_Stainless"])
                    mb_trim.add_cylinder(ho, ha, oz0 + 0.96, oz0 + 1.04, 0.020, 0.020, 8, M["Int_Stainless"])


# ==============================================================================
# 5. EXTERIOR SHELL, PORCHES, OCTAGONAL GAZEBO, CHIMNEY, DORMERS & ROOF WELL
# ==============================================================================
def _add_picket_railing(mb: MeshBuilder, p0: tuple[float, float], p1: tuple[float, float],
                        z_deck: float, M: dict):
    """Crisp white porch/gazebo picket balustrade between 2D points p0 and p1 at deck elevation z_deck."""
    a, b = Vector((p0[0], p0[1], 0.0)), Vector((p1[0], p1[1], 0.0))
    d = b - a
    L = d.length
    if L < 0.25:
        return
    yaw = math.atan2(d.y, d.x)
    mid = (a + b) * 0.5
    # Top rail (z_deck+0.92), bottom rail (z_deck+0.12)
    mb.add_rotated_box(mid.x, mid.y, z_deck + 0.90, L - 0.04, 0.065, 0.055, yaw, M["Ext_White_Trim"])
    mb.add_rotated_box(mid.x, mid.y, z_deck + 0.14, L - 0.04, 0.055, 0.045, yaw, M["Ext_White_Trim"])
    # Vertical white pickets every ~0.16 m
    n_p = max(2, int(round((L - 0.20) / 0.16)))
    for k in range(1, n_p):
        f = k / n_p
        px, py = p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
        mb.add_rotated_box(px, py, z_deck + 0.52, 0.028, 0.028, 0.72, yaw, M["Ext_White_Trim"])


def _add_porch_column(mb_ext: MeshBuilder, mb_trim: MeshBuilder, cu: float, cv: float,
                      z_deck: float, z_beam: float, M: dict, yaw: float = 0.0):
    """Golden-brick masonry pedestal + limestone cap + white square tapered porch column w/ base & capital trim."""
    mb_ext.add_rotated_box(cu, cv, z_deck + 0.42, 0.44, 0.44, 0.84, yaw, M["Ext_Brick_Golden"])
    mb_trim.add_rotated_box(cu, cv, z_deck + 0.875, 0.50, 0.50, 0.07, yaw, M["Ext_Limestone"])
    h_col = z_beam - (z_deck + 0.91)
    mb_trim.add_rotated_box(cu, cv, z_deck + 0.95, 0.34, 0.34, 0.08, yaw, M["Ext_White_Trim"])
    mb_trim.add_rotated_box(cu, cv, z_deck + 0.91 + h_col * 0.5, 0.25, 0.25, h_col, yaw, M["Ext_White_Trim"])
    mb_trim.add_rotated_box(cu, cv, z_beam - 0.05, 0.36, 0.36, 0.10, yaw, M["Ext_White_Trim"])


def build_exterior_shell_and_roof(M: dict, coll: bpy.types.Collection, root: bpy.types.Object):
    mb_ext = MeshBuilder("FCH_Exterior_Masonry")
    mb_trim = MeshBuilder("FCH_Exterior_Trim_Porches")
    mb_roof = MeshBuilder("FCH_Roof_Dormers_RTUs")
    mb_glass = MeshBuilder("FCH_Exterior_Glazing")
    mb_int = MeshBuilder("FCH_Exterior_Inner_Drywall")
    mb_site = MeshBuilder("FCH_Site_Patios_Gazebo_Furn")

    # ==========================================================================
    # 1. MAIN 3-STORY RECTANGULAR GOLDEN-BRICK HOUSE SHELL (u=0..34.76, v=0..15.39)
    # ==========================================================================
    # SW Front Facade (v = 0.00, facing -v / David Ross Rd — exact 6 bays from fairway1.jpeg & fairway2.jpeg!)
    sw_openings = [
        # Level 0 Walkout Basement (NW slope walkout: double white French doors + twin 3-pane windows + West stair door)
        {"a0": 1.85, "a1": 3.85, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
        {"a0": 4.90, "a1": 6.70, "z0": 0.15, "z1": 2.30, "kind": "door_french"},
        {"a0": 7.60, "a1": 9.60, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
        {"a0": 10.55, "a1": 11.40, "z0": 0.15, "z1": 2.30, "kind": "door_service"},
        # Level 1 Main First Floor (windows + iconic Oval Oculus at u=11.65 + main BYX double entry doors at u=22.2!)
        {"a0": 2.15, "a1": 3.55, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 7.85, "a1": 9.25, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 11.10, "a1": 12.20, "z0": Z_F1 + 1.15, "z1": Z_F1 + 2.60, "kind": "oculus"},
        {"a0": 14.45, "a1": 15.85, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 19.70, "a1": 20.95, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 21.30, "a1": 23.10, "z0": Z_F1,        "z1": Z_F1 + 2.35, "kind": "door_entry"},
        {"a0": 25.10, "a1": 26.50, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 30.30, "a1": 31.70, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        # Level 2 Upper Second Floor (6 crisp uniform 6-over-6 sash windows across the 6 bays!)
        {"a0": 2.15, "a1": 3.55, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 7.85, "a1": 9.25, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 14.45, "a1": 15.85, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 19.80, "a1": 21.20, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 25.30, "a1": 26.70, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 30.80, "a1": 32.20, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
    ]
    emit_ext_wall(mb_ext, mb_int, mb_trim, mb_glass, "v", MAIN_V0, +1, MAIN_U0, MAIN_U1, sw_openings, M)

    # NE Rear Facade (v = 15.39, facing +v — exact openings from purduebyx_construct1.jpeg, 100% clear of interior walls!)
    ne_openings = [
        # Level 0 Walkout Rear Patio (two pairs of white French doors + wide 3-pane windows!)
        {"a0": 1.85, "a1": 3.65, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
        {"a0": 4.65, "a1": 6.45, "z0": 0.15, "z1": 2.30, "kind": "door_french"},
        {"a0": 7.50, "a1": 9.30, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
        {"a0": 13.80, "a1": 15.60, "z0": 0.15, "z1": 2.30, "kind": "door_french"},
        {"a0": 19.60, "a1": 21.10, "z0": 0.95, "z1": 2.15, "kind": "win_6over6"},
        {"a0": 28.20, "a1": 29.70, "z0": 0.95, "z1": 2.15, "kind": "win_6over6"},
        # Level 1 & Level 2 (aligned cleanly within every NE room + narrow north-room window at u=24.8!)
    ]
    for z_fl in (Z_F1, Z_F2):
        for wu in (2.30, 6.20, 8.90, 14.50, 19.60, 28.70, 32.50):
            ne_openings.append({"a0": wu - 0.68, "a1": wu + 0.68, "z0": z_fl + 0.85, "z1": z_fl + 2.35, "kind": "win_6over6"})
        ne_openings.append({"a0": 24.45, "a1": 25.15, "z0": z_fl + 0.95, "z1": z_fl + 2.25, "kind": "win_narrow"})
    emit_ext_wall(mb_ext, mb_int, mb_trim, mb_glass, "v", MAIN_V1, -1, MAIN_U0, MAIN_U1, ne_openings, M)

    # NW End Facade (u = 0.00, facing -u — flanking projecting brick chimney at v=7.40..9.40, construct1.jpeg!)
    nw_openings = [
        {"a0": 2.10, "a1": 4.00, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
        {"a0": 11.40, "a1": 13.30, "z0": 0.95, "z1": 2.15, "kind": "win_3pane"},
    ]
    for z_fl in (Z_F1, Z_F2):
        for wv in (3.00, 11.30, 13.60):
            nw_openings.append({"a0": wv - 0.65, "a1": wv + 0.65, "z0": z_fl + 0.85, "z1": z_fl + 2.35, "kind": "win_6over6"})
    emit_ext_wall(mb_ext, mb_int, mb_trim, mb_glass, "u", MAIN_U0, +1, MAIN_V0, MAIN_V1, nw_openings, M)

    # SE End Facade (u = 34.76, facing +u — SE porch entry door aligned cleanly w/ Central Corridor v=6.65..8.35!)
    se_openings = [
        {"a0": 11.10, "a1": 12.60, "z0": 0.95, "z1": 2.15, "kind": "win_6over6"},
        {"a0": 6.65,  "a1": 8.35,  "z0": Z_F1, "z1": Z_F1 + 2.35, "kind": "door_entry"},
        {"a0": 11.10, "a1": 12.60, "z0": Z_F1 + 0.85, "z1": Z_F1 + 2.35, "kind": "win_6over6"},
        {"a0": 3.55,  "a1": 4.95,  "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
        {"a0": 11.10, "a1": 12.60, "z0": Z_F2 + 0.85, "z1": Z_F2 + 2.35, "kind": "win_6over6"},
    ]
    emit_ext_wall(mb_ext, mb_int, mb_trim, mb_glass, "u", MAIN_U1, -1, MAIN_V0, MAIN_V1, se_openings, M)

    # Subtle proud vertical darker accent brick pilasters split cleanly per facade (>= 0.50m clear of ALL windows!)
    for pu in (0.35, 5.70, 10.35, 17.60, 23.95, 28.60, 34.40):
        mb_ext.add_box(pu - 0.16, -0.025, 3.18, pu + 0.16, 0.002, Z_EAVE - 0.10, M["Ext_Brick_Accent"])
    for pu in (0.35, 4.25, 7.55, 11.40, 17.00, 22.55, 26.85, 30.60, 34.40):
        mb_ext.add_box(pu - 0.16, MAIN_V1 - 0.002, 3.18, pu + 0.16, MAIN_V1 + 0.025, Z_EAVE - 0.10, M["Ext_Brick_Accent"])

    # Continuous Limestone Water-Table Cap at Z = 3.10..3.20 around all 4 facades (skipping walkout/porch doors cleanly)
    mb_trim.add_box(-0.04, -0.04, 3.10, MAIN_U1 + 0.04, 0.005, 3.20, M["Ext_Limestone"])
    mb_trim.add_box(-0.04, MAIN_V1 - 0.005, 3.10, MAIN_U1 + 0.04, MAIN_V1 + 0.04, 3.20, M["Ext_Limestone"])
    mb_trim.add_box(-0.04, 0.005, 3.10, 0.005, MAIN_V1 - 0.005, 3.20, M["Ext_Limestone"])
    mb_trim.add_box(MAIN_U1 - 0.005, 0.005, 3.10, MAIN_U1 + 0.04, MAIN_V1 - 0.005, 3.20, M["Ext_Limestone"])

    # Continuous Crisp White Roof Eave Soffit, Fascia, Gutters & 6 Vertical White Downspouts (fairway1.jpeg!)
    ov = 0.50
    mb_trim.add_box(-ov, -ov, Z_EAVE - 0.14, MAIN_U1 + ov, MAIN_V1 + ov, Z_EAVE + 0.02, M["Ext_White_Trim"])
    # White half-round/box gutters around perimeter
    gt = 0.11
    mb_trim.add_box(-ov - gt, -ov - gt, Z_EAVE - 0.12, MAIN_U1 + ov + gt, -ov, Z_EAVE + 0.02, M["Ext_White_Trim"])
    mb_trim.add_box(-ov - gt, MAIN_V1 + ov, Z_EAVE - 0.12, MAIN_U1 + ov + gt, MAIN_V1 + ov + gt, Z_EAVE + 0.02, M["Ext_White_Trim"])
    mb_trim.add_box(-ov - gt, -ov, Z_EAVE - 0.12, -ov, MAIN_V1 + ov, Z_EAVE + 0.02, M["Ext_White_Trim"])
    mb_trim.add_box(MAIN_U1 + ov, -ov, Z_EAVE - 0.12, MAIN_U1 + ov + gt, MAIN_V1 + ov, Z_EAVE + 0.02, M["Ext_White_Trim"])
    # Vertical white downspouts down SW & NE facades (fairway1.jpeg & construct1.jpeg!)
    for du_ds in (0.18, 12.85, 34.58):
        mb_trim.add_box(du_ds - 0.045, -0.09, 0.00, du_ds + 0.045, -0.01, Z_EAVE - 0.14, M["Ext_White_Trim"])
        mb_trim.add_box(du_ds - 0.045, -ov - 0.05, Z_EAVE - 0.22, du_ds + 0.045, -0.01, Z_EAVE - 0.12, M["Ext_White_Trim"])
        mb_trim.add_box(du_ds - 0.045, MAIN_V1 + 0.01, 0.00, du_ds + 0.045, MAIN_V1 + 0.09, Z_EAVE - 0.14, M["Ext_White_Trim"])
        mb_trim.add_box(du_ds - 0.045, MAIN_V1 + 0.01, Z_EAVE - 0.22, du_ds + 0.045, MAIN_V1 + ov + 0.05, Z_EAVE - 0.12, M["Ext_White_Trim"])

    # ==========================================================================
    # 2. TALL PROJECTING NW GOLDEN-BRICK CHIMNEY W/ STONE SHIELD CREST (construct1.jpeg!)
    # ==========================================================================
    ch_u0, ch_u1, ch_v0, ch_v1 = -0.92, 0.00, 7.35, 9.45
    # Alternating CMU banded base Z = 0.00..3.15
    for bi in range(9):
        bmat = M["Ext_CMU_Cream"] if (bi % 2 == 0) else M["Ext_CMU_Tan"]
        mb_ext.add_box(ch_u0, ch_v0, bi * 0.35, ch_u1, ch_v1, (bi + 1) * 0.35, bmat, 0.85, uv_abs=True)
    mb_trim.add_box(ch_u0 - 0.05, ch_v0 - 0.05, 3.10, ch_u1, ch_v1 + 0.05, 3.22, M["Ext_Limestone"])
    # Golden-tan brick shaft Z = 3.22..12.10 + subtle dark-brick vertical corner strips
    mb_ext.add_box(ch_u0 + 0.06, ch_v0 + 0.06, 3.22, ch_u1, ch_v1 - 0.06, 12.10, M["Ext_Brick_Golden"], 1.0, uv_abs=True)
    for sv_c in (ch_v0 + 0.16, ch_v1 - 0.16):
        mb_ext.add_box(ch_u0 + 0.03, sv_c - 0.08, 3.22, ch_u0 + 0.07, sv_c + 0.08, 12.00, M["Ext_Brick_Accent"])
    # Carved Limestone Heraldic Shield Crest Plaque on NW face of chimney (construct1.jpeg & drawfront.png!)
    mb_trim.add_box(ch_u0 - 0.01, 7.98, 4.38, ch_u0 + 0.07, 8.82, 5.28, M["Ext_Limestone"])
    mb_trim.add_textured_quad_box(ch_u0 - 0.01, 8.40, 4.83, -1.0, 0.0, 0.72, 0.82, 0.018,
                                  M["Tex_Chimney_Crest"], M["Ext_Limestone"])
    # Projecting Limestone Crown Cap + twin terracotta/concrete flue caps
    mb_trim.add_box(ch_u0 - 0.06, ch_v0 - 0.04, 12.10, ch_u1 + 0.06, ch_v1 + 0.04, 12.30, M["Ext_Limestone"])
    for fv_f in (8.00, 8.80):
        mb_trim.add_box(ch_u0 + 0.25, fv_f - 0.20, 12.30, ch_u1 - 0.25, fv_f + 0.20, 12.56, M["Ext_Dark_Bronze"])

    # ==========================================================================
    # 3. STEEP LIGHT-SILVER-GRAY HIPPED ROOF + 4 SW DORMERS + NE MECHANICAL WELL
    # ==========================================================================
    u_r0, u_r1, v_r = 7.70, 27.06, 7.70
    wu0, wu1 = 9.20, 25.50  # Recessed NE mechanical well U bounds (16.3 m wide, matching google_z20_aerial!)
    r_th = 0.24

    # 3A. SW Main Full-Length Front Roof Slope (v = -ov .. v_r)
    mb_roof.add_quad_slab([
        (-ov, -ov, Z_EAVE), (MAIN_U1 + ov, -ov, Z_EAVE),
        (u_r1, v_r, Z_RIDGE), (u_r0, v_r, Z_RIDGE),
    ], r_th, M["Ext_Roof_Shingle"], uv_scale=0.45)

    # 3B. NW End Hip Triangle (u = -ov .. u_r0)
    mb_roof.add_quad_slab([
        (-ov, MAIN_V1 + ov, Z_EAVE), (-ov, -ov, Z_EAVE), (u_r0, v_r, Z_RIDGE),
    ], r_th, M["Ext_Roof_Shingle"], uv_scale=0.45)

    # 3C. SE End Hip Triangle (u = u_r1 .. MAIN_U1 + ov)
    mb_roof.add_quad_slab([
        (MAIN_U1 + ov, -ov, Z_EAVE), (MAIN_U1 + ov, MAIN_V1 + ov, Z_EAVE), (u_r1, v_r, Z_RIDGE),
    ], r_th, M["Ext_Roof_Shingle"], uv_scale=0.45)

    # 3D. NE Rear Roof Slope — 2 Clean Wing Flanks Around Recessed Mechanical Well (wu0..wu1)
    mb_roof.add_quad_slab([
        (wu0, MAIN_V1 + ov, Z_EAVE), (-ov, MAIN_V1 + ov, Z_EAVE),
        (u_r0, v_r, Z_RIDGE), (wu0, v_r, Z_RIDGE),
    ], r_th, M["Ext_Roof_Shingle"], uv_scale=0.45)
    mb_roof.add_quad_slab([
        (MAIN_U1 + ov, MAIN_V1 + ov, Z_EAVE), (wu1, MAIN_V1 + ov, Z_EAVE),
        (wu1, v_r, Z_RIDGE), (u_r1, v_r, Z_RIDGE),
    ], r_th, M["Ext_Roof_Shingle"], uv_scale=0.45)

    # Crisp ridge cap & 4 hip ridge caps
    mb_roof.add_box(u_r0 - 0.08, v_r - 0.12, Z_RIDGE - 0.04, u_r1 + 0.08, v_r + 0.12, Z_RIDGE + 0.08, M["Ext_Roof_Shingle"])

    # 3E. RECESSED NE ROOFTOP MECHANICAL WELL (u=9.20..25.50, v=7.70..15.39 — construct1.jpeg & birdseye.jpeg!)
    # Flat white TPO roof deck inside the well
    mb_roof.add_box(wu0 - 0.08, v_r - 0.05, Z_EAVE - 0.04, wu1 + 0.08, MAIN_V1 + 0.06, Z_EAVE + 0.18, M["Ext_TPO_Roof"])
    # Tall white horizontal clapboard back parapet wall at v = v_r (facing +v NE!)
    mb_roof.add_box(wu0 - 0.10, v_r - 0.24, Z_EAVE + 0.18, wu1 + 0.10, v_r + 0.04, Z_RIDGE + 0.04, M["Ext_Clapboard_White"])
    mb_trim.add_box(wu0 - 0.14, v_r - 0.28, Z_RIDGE + 0.02, wu1 + 0.14, v_r + 0.08, Z_RIDGE + 0.14, M["Ext_White_Trim"])
    # Giant dark navy "BYX" lettering on white clapboard parapet wall facing NE (+v) — birdseye.jpeg & construct1.jpeg!
    mb_roof.add_textured_quad_box(0.5 * (wu0 + wu1), v_r + 0.04, 11.75, 0.0, 1.0, 6.20, 2.30, 0.025,
                                  M["Tex_BYX_RoofWell"], M["Ext_White_Trim"])
    # Two sloped triangular white clapboard side cheek walls closing NW (u=wu0) & SE (u=wu1) sides of well
    for su_w, s_dir in ((wu0, -1), (wu1, +1)):
        u_a, u_b = (su_w - 0.22, su_w) if s_dir < 0 else (su_w, su_w + 0.22)
        mb_roof.add_prism_3d(
            [(u_a, v_r, Z_EAVE + 0.18), (u_a, MAIN_V1, Z_EAVE + 0.18), (u_a, v_r, Z_RIDGE)],
            [(u_b, v_r, Z_EAVE + 0.18), (u_b, MAIN_V1, Z_EAVE + 0.18), (u_b, v_r, Z_RIDGE)],
            M["Ext_Clapboard_White"], uv_scale=0.6
        )
    # Low white NE parapet curb + white tubular steel rooftop safety guardrail along NE well edge (construct1.jpeg!)
    mb_trim.add_box(wu0 - 0.10, MAIN_V1 - 0.18, Z_EAVE + 0.18, wu1 + 0.10, MAIN_V1 + 0.06, Z_EAVE + 0.56, M["Ext_White_Trim"])
    mb_trim.add_box(wu0 - 0.08, MAIN_V1 - 0.09, Z_EAVE + 1.48, wu1 + 0.08, MAIN_V1 - 0.03, Z_EAVE + 1.54, M["Ext_White_Trim"])
    mb_trim.add_box(wu0 - 0.08, MAIN_V1 - 0.09, Z_EAVE + 1.00, wu1 + 0.08, MAIN_V1 - 0.03, Z_EAVE + 1.05, M["Ext_White_Trim"])
    for k in range(11):
        pu_r = wu0 + 0.15 + k * ((wu1 - wu0 - 0.30) / 10.0)
        mb_trim.add_box(pu_r - 0.025, MAIN_V1 - 0.09, Z_EAVE + 0.56, pu_r + 0.025, MAIN_V1 - 0.03, Z_EAVE + 1.52, M["Ext_White_Trim"])
    # 6 Detailed Galvanized Commercial HVAC RTU / Condenser Units packed cleanly inside NE mechanical well!
    z_deck_w = Z_EAVE + 0.18
    for rtu_u in (11.0, 13.6, 16.2, 18.8, 21.4, 23.6):
        # Equipment curb + galvanized sheet-metal RTU housing
        mb_roof.add_box(rtu_u - 0.90, 10.60, z_deck_w, rtu_u + 0.90, 13.80, z_deck_w + 0.24, M["Ext_Dark_Bronze"])
        mb_roof.add_box(rtu_u - 0.95, 10.50, z_deck_w + 0.24, rtu_u + 0.95, 13.90, z_deck_w + 1.38, M["Ext_Galv_Metal"])
        # Dark intake louver panels on +v and -v ends + top circular condenser fan shrouds
        mb_roof.add_box(rtu_u - 0.65, 13.90, z_deck_w + 0.42, rtu_u + 0.65, 13.94, z_deck_w + 1.18, M["Ext_Louver_Dark"])
        mb_roof.add_box(rtu_u - 0.65, 10.46, z_deck_w + 0.42, rtu_u + 0.65, 10.50, z_deck_w + 1.18, M["Ext_Louver_Dark"])
        for fv_fan in (11.55, 12.85):
            mb_roof.add_cylinder(rtu_u, fv_fan, z_deck_w + 1.38, z_deck_w + 1.54, 0.40, 0.36, 14, M["Ext_Dark_Bronze"])
            mb_roof.add_cylinder(rtu_u, fv_fan, z_deck_w + 1.54, z_deck_w + 1.57, 0.34, 0.34, 14, M["Ext_Louver_Dark"])
        # Insulated supply trunk duct running back to mechanical parapet wall
        mb_roof.add_box(rtu_u - 0.24, 8.05, z_deck_w + 0.45, rtu_u + 0.24, 10.50, z_deck_w + 0.95, M["Ext_Galv_Metal"])

    # 3F. FOUR WHITE GABLED LOUVERED DORMERS EVENLY SPACED ALONG SW FRONT ROOF SLOPE (fairway1.jpeg & fairway2.jpeg!)
    # Slope height z(v) = Z_EAVE + (v - (-ov)) * (Z_RIDGE - Z_EAVE) / (v_r + ov)
    def sw_roof_z(vq: float) -> float:
        return Z_EAVE + (vq + ov) * (Z_RIDGE - Z_EAVE) / (v_r + ov)

    for du_d in (5.60, 13.10, 20.60, 28.10):
        dw = 1.48  # dormer width
        dv_fr = 2.45  # dormer front face v
        dv_bk = 5.35  # dormer back embedded cleanly into roof slope
        z_bot_d = sw_roof_z(dv_fr) - 0.28
        z_eave_d = z_bot_d + 1.42
        z_peak_d = z_eave_d + 0.72
        # Main rectangular white dormer body embedded back into roof slope
        mb_trim.add_box(du_d - dw * 0.5, dv_fr, z_bot_d, du_d + dw * 0.5, dv_bk, z_eave_d, M["Ext_White_Trim"])
        # Triangular white front gable tympanum + recessed dark louver panel + crisp horizontal white louver slats
        mb_trim.add_prism_3d(
            [(du_d - dw * 0.5, dv_fr, z_eave_d), (du_d + dw * 0.5, dv_fr, z_eave_d), (du_d, dv_fr, z_peak_d)],
            [(du_d - dw * 0.5, dv_bk, z_eave_d), (du_d + dw * 0.5, dv_bk, z_eave_d), (du_d, dv_bk, z_peak_d)],
            M["Ext_White_Trim"], uv_scale=0.5
        )
        mb_trim.add_box(du_d - 0.46, dv_fr - 0.03, z_bot_d + 0.28, du_d + 0.46, dv_fr + 0.01, z_eave_d - 0.08, M["Ext_Louver_Dark"])
        for lk in range(8):
            lz = z_bot_d + 0.34 + lk * 0.12
            mb_trim.add_box(du_d - 0.44, dv_fr - 0.055, lz, du_d + 0.44, dv_fr - 0.025, lz + 0.035, M["Ext_White_Trim"])
        # Pitched light-silver-gray shingle dormer roof (left & right slopes) + crisp white gable rake trim!
        mb_roof.add_quad_slab([
            (du_d - dw * 0.5 - 0.18, dv_fr - 0.24, z_eave_d - 0.06),
            (du_d, dv_fr - 0.24, z_peak_d + 0.08),
            (du_d, dv_bk + 0.10, z_peak_d + 0.08),
            (du_d - dw * 0.5 - 0.18, dv_bk + 0.10, z_eave_d - 0.06),
        ], 0.12, M["Ext_Roof_Shingle"], uv_scale=0.5)
        mb_roof.add_quad_slab([
            (du_d, dv_fr - 0.24, z_peak_d + 0.08),
            (du_d + dw * 0.5 + 0.18, dv_fr - 0.24, z_eave_d - 0.06),
            (du_d + dw * 0.5 + 0.18, dv_bk + 0.10, z_eave_d - 0.06),
            (du_d, dv_bk + 0.10, z_peak_d + 0.08),
        ], 0.12, M["Ext_Roof_Shingle"], uv_scale=0.5)

    # ==========================================================================
    # 4. SW COVERED FRONT PORCH W/ "BYX" GABLE PEDIMENT (u=19.30..32.21, v=-2.44..0.00)
    # ==========================================================================
    pu0, pu1, pv0 = 19.30, 32.35, -2.44
    z_pdeck = 3.16
    z_pbeam = 6.08
    # Banded CMU masonry porch foundation base Z = 0.00..3.04 + concrete porch deck Z = 3.04..3.16
    for bi in range(9):
        bz0, bz1 = bi * (3.04 / 9.0), (bi + 1) * (3.04 / 9.0)
        bmat = M["Ext_CMU_Cream"] if (bi % 2 == 0) else M["Ext_CMU_Tan"]
        mb_ext.add_box(pu0, pv0, bz0, pu1, 0.00, bz1, bmat, 0.85, uv_abs=True)
    mb_site.add_box(pu0 - 0.04, pv0 - 0.04, 3.04, pu1 + 0.04, 0.00, z_pdeck, M["Ext_Concrete"])

    # Concrete Stepped Entry Stairs descending cleanly from BYX pediment (u=21.1..23.3, v=-3.90..-2.44)
    n_st_f = 9
    st_d = 1.46 / n_st_f
    for k in range(n_st_f):
        sz1 = z_pdeck - k * (z_pdeck / n_st_f)
        sv1 = pv0 - k * st_d
        sv0 = sv1 - st_d
        mb_site.add_box(21.10, sv0, 0.00, 23.30, sv1, sz1, M["Ext_Concrete"])
    # Flanking low brick stair cheek walls
    for su_cw in (20.92, 23.30):
        mb_ext.add_box(su_cw, pv0 - 1.46, 0.00, su_cw + 0.18, pv0, 0.90, M["Ext_Brick_Golden"])
        mb_trim.add_box(su_cw - 0.02, pv0 - 1.48, 0.90, su_cw + 0.20, pv0, 0.96, M["Ext_Limestone"])

    # 6 Porch Columns on Golden-Brick Pedestals + White Picket Railings (open at stair bay 21.0..23.4 & gazebo passage!)
    p_cols = [19.55, 21.05, 23.35, 26.20, 29.05, 31.95]
    for cu_c in p_cols:
        _add_porch_column(mb_ext, mb_trim, cu_c, pv0 + 0.22, z_pdeck, z_pbeam, M)
    for r0, r1 in ((19.55, 21.05), (23.35, 26.20), (26.20, 29.05), (29.05, 31.95)):
        _add_picket_railing(mb_trim, (r0 + 0.22, pv0 + 0.22), (r1 - 0.22, pv0 + 0.22), z_pdeck, M)
    # NW end return picket railing on SW porch (u=19.55, v=-2.22..0.00)
    _add_picket_railing(mb_trim, (19.55, pv0 + 0.22), (19.55, -0.06), z_pdeck, M)

    # White Porch Entablature Beam & Sloped Light-Silver-Gray Shingle Shed Roof (below L2 sills!)
    mb_trim.add_box(pu0 - 0.06, pv0, z_pbeam, pu1 + 0.20, pv0 + 0.44, z_pbeam + 0.30, M["Ext_White_Trim"])
    mb_trim.add_box(pu0 - 0.06, pv0, z_pbeam, pu0 + 0.38, 0.00, z_pbeam + 0.30, M["Ext_White_Trim"])
    mb_trim.add_box(pu0 - 0.04, pv0 + 0.04, z_pbeam + 0.02, pu1 + 0.20, 0.00, z_pbeam + 0.14, M["Ext_White_Trim"])  # porch ceiling
    mb_roof.add_quad_slab([
        (pu0 - 0.28, pv0 - 0.30, z_pbeam + 0.28), (pu1 + 0.40, pv0 - 0.30, z_pbeam + 0.28),
        (pu1 + 0.40, 0.02, z_pbeam + 1.06), (pu0 - 0.28, 0.02, z_pbeam + 1.06),
    ], 0.16, M["Ext_Roof_Shingle"], uv_scale=0.5)
    # Close NW triangular gable end of SW porch roof cleanly!
    mb_trim.add_prism_3d(
        [(pu0 - 0.12, pv0 - 0.04, z_pbeam + 0.28), (pu0 - 0.12, 0.00, z_pbeam + 0.28), (pu0 - 0.12, 0.00, z_pbeam + 1.04)],
        [(pu0 + 0.12, pv0 - 0.04, z_pbeam + 0.28), (pu0 + 0.12, 0.00, z_pbeam + 0.28), (pu0 + 0.12, 0.00, z_pbeam + 1.04)],
        M["Ext_White_Trim"], uv_scale=0.5
    )

    # Projecting White Gabled Entry Pediment Inscribed "BYX" centered over u=22.20 (fairway1.jpeg & fairway2.jpeg!)
    ped_u0, ped_u1, ped_um = 20.55, 23.85, 22.20
    ped_v0 = pv0 - 0.38
    z_ped_b, z_ped_p = z_pbeam + 0.28, z_pbeam + 1.24
    mb_trim.add_prism_3d(
        [(ped_u0, ped_v0, z_ped_b), (ped_u1, ped_v0, z_ped_b), (ped_um, ped_v0, z_ped_p)],
        [(ped_u0, -0.02, z_ped_b), (ped_u1, -0.02, z_ped_b), (ped_um, -0.02, z_ped_p)],
        M["Ext_White_Trim"], uv_scale=0.5
    )
    # Crisp packed-RGBA "BYX" plaque flush on pediment face facing -v!
    mb_trim.add_textured_quad_box(ped_um, ped_v0, z_ped_b + 0.32, 0.0, -1.0, 1.56, 0.48, 0.025,
                                  M["Tex_BYX_Pediment"], M["Ext_White_Trim"])
    # Pitched shingle roof slopes capping the BYX pediment
    mb_roof.add_quad_slab([
        (ped_u0 - 0.18, ped_v0 - 0.18, z_ped_b - 0.04), (ped_um, ped_v0 - 0.18, z_ped_p + 0.08),
        (ped_um, -0.02, z_ped_p + 0.08), (ped_u0 - 0.18, -0.02, z_ped_b - 0.04),
    ], 0.12, M["Ext_Roof_Shingle"], uv_scale=0.5)
    mb_roof.add_quad_slab([
        (ped_um, ped_v0 - 0.18, z_ped_p + 0.08), (ped_u1 + 0.18, ped_v0 - 0.18, z_ped_b - 0.04),
        (ped_u1 + 0.18, -0.02, z_ped_b - 0.04), (ped_um, -0.02, z_ped_p + 0.08),
    ], 0.12, M["Ext_Roof_Shingle"], uv_scale=0.5)

    # ==========================================================================
    # 5. ATTACHED SOUTH OCTAGONAL GAZEBO PAVILION + CUPOLA (OSM V05..V11, fairway1/birdseye.jpeg!)
    # ==========================================================================
    # 8 vertices at angles 0, 45, 90, 135, 180, 225, 270, 315 deg around (GAZ_CU, GAZ_CV)
    oct_pts = [(GAZ_CU + GAZ_R * math.cos(k * math.pi / 4.0), GAZ_CV + GAZ_R * math.sin(k * math.pi / 4.0)) for k in range(8)]
    # Banded CMU octagonal foundation Z = 0.00..3.04 + concrete octagonal deck Z = 3.04..3.16
    for bi in range(9):
        bz0, bz1 = bi * (3.04 / 9.0), (bi + 1) * (3.04 / 9.0)
        bmat = M["Ext_CMU_Cream"] if (bi % 2 == 0) else M["Ext_CMU_Tan"]
        mb_ext.add_prism_3d([(p[0], p[1], bz0) for p in oct_pts], [(p[0], p[1], bz1) for p in oct_pts], bmat, 0.85)
    mb_site.add_prism_3d([(p[0], p[1], 3.04) for p in oct_pts], [(p[0], p[1], z_pdeck) for p in oct_pts], M["Ext_Concrete"], 0.6)

    # 8 Corner Golden-Brick Piers & White Square Columns + Octagonal Entablature + White Picket Railings (6 outer sides!)
    col_r = GAZ_R - 0.28
    col_pts = [(GAZ_CU + col_r * math.cos(k * math.pi / 4.0), GAZ_CV + col_r * math.sin(k * math.pi / 4.0)) for k in range(8)]
    for k, (cu_g, cv_g) in enumerate(col_pts):
        _add_porch_column(mb_ext, mb_trim, cu_g, cv_g, z_pdeck, z_pbeam, M, yaw=k * math.pi / 4.0)
    # White octagonal entablature beam & gazebo ceiling
    mb_trim.add_prism_3d([(p[0], p[1], z_pbeam) for p in oct_pts], [(p[0], p[1], z_pbeam + 0.30) for p in oct_pts], M["Ext_White_Trim"], 0.5)
    # Picket railings on outer 5 edges (k=0, 4, 5, 6, 7; leaving k=1..2 SE porch entry and k=2..3..4 SW porch entry open!)
    for k in (0, 4, 5, 6, 7):
        pA, pB = col_pts[k], col_pts[(k + 1) % 8]
        d_ab = Vector((pB[0] - pA[0], pB[1] - pA[1]))
        dn = d_ab.normalized()
        _add_picket_railing(mb_trim, (pA[0] + dn.x * 0.22, pA[1] + dn.y * 0.22),
                            (pB[0] - dn.x * 0.22, pB[1] - dn.y * 0.22), z_pdeck, M)

    # 8-Sided Light-Silver-Gray Shingle Hipped Gazebo Roof (R_eave = GAZ_R + 0.46, Z = 6.32..8.55)
    r_ge = GAZ_R + 0.46
    ge_pts = [(GAZ_CU + r_ge * math.cos(k * math.pi / 4.0), GAZ_CV + r_ge * math.sin(k * math.pi / 4.0)) for k in range(8)]
    z_g_eave, z_g_top = z_pbeam + 0.30, z_pbeam + 2.50
    for k in range(8):
        pA, pB = ge_pts[k], ge_pts[(k + 1) % 8]
        mb_roof.add_quad_slab([
            (pA[0], pA[1], z_g_eave), (pB[0], pB[1], z_g_eave), (GAZ_CU, GAZ_CV, z_g_top),
        ], 0.18, M["Ext_Roof_Shingle"], uv_scale=0.5)

    # Iconic Octagonal White Louvered Cupola + Mini 8-Sided Shingle Spire Roof (fairway1.jpeg & birdseye.jpeg!)
    cup_r = 1.05
    cup_pts = [(GAZ_CU + cup_r * math.cos(k * math.pi / 4.0), GAZ_CV + cup_r * math.sin(k * math.pi / 4.0)) for k in range(8)]
    z_c0, z_c1, z_c2 = z_g_top - 0.35, z_g_top + 0.92, z_g_top + 1.65
    mb_trim.add_prism_3d([(p[0], p[1], z_c0) for p in cup_pts], [(p[0], p[1], z_c0 + 0.28) for p in cup_pts], M["Ext_White_Trim"], 0.6)
    mb_trim.add_prism_3d([(p[0], p[1], z_c0 + 0.28) for p in cup_pts], [(p[0], p[1], z_c1 - 0.14) for p in cup_pts], M["Ext_Louver_Dark"], 0.6)
    mb_trim.add_prism_3d([(p[0], p[1], z_c1 - 0.14) for p in cup_pts], [(p[0], p[1], z_c1) for p in cup_pts], M["Ext_White_Trim"], 0.6)
    for p in cup_pts:
        mb_trim.add_cylinder(p[0], p[1], z_c0 + 0.26, z_c1 - 0.12, 0.055, 0.055, 6, M["Ext_White_Trim"])
    cup_re = cup_r + 0.24
    cup_epts = [(GAZ_CU + cup_re * math.cos(k * math.pi / 4.0), GAZ_CV + cup_re * math.sin(k * math.pi / 4.0)) for k in range(8)]
    for k in range(8):
        pA, pB = cup_epts[k], cup_epts[(k + 1) % 8]
        mb_roof.add_quad_slab([(pA[0], pA[1], z_c1), (pB[0], pB[1], z_c1), (GAZ_CU, GAZ_CV, z_c2)], 0.10, M["Ext_Roof_Shingle"], 0.6)
    mb_trim.add_cylinder(GAZ_CU, GAZ_CV, z_c2 - 0.02, z_c2 + 0.26, 0.06, 0.02, 8, M["Ext_White_Trim"])

    # Outdoor Gazebo Lounge Furniture seated flush on z_pdeck (fairway1.jpeg & birdseye.jpeg!)
    # Low square coffee table at Gazebo center + 3 outdoor wicker/espresso lounge benches w/ navy cushions
    mb_site.add_box(GAZ_CU - 0.55, GAZ_CV - 0.55, z_pdeck + 0.38, GAZ_CU + 0.55, GAZ_CV + 0.55, z_pdeck + 0.44, M["Int_Wood_Walnut"])
    for du_t in (-0.46, 0.46):
        for dv_t in (-0.46, 0.46):
            mb_site.add_cylinder(GAZ_CU + du_t, GAZ_CV + dv_t, z_pdeck, z_pdeck + 0.38, 0.025, 0.025, 8, M["Int_Espresso_Trim"])
    for ang_b in (-math.pi * 0.5, 0.0, -math.pi * 0.85):
        bu = GAZ_CU + 2.05 * math.cos(ang_b)
        bv = GAZ_CV + 2.05 * math.sin(ang_b)
        yaw_b = ang_b + math.pi
        mb_site.add_rotated_box(bu, bv, z_pdeck + 0.20, 0.72, 1.65, 0.40, yaw_b, M["Int_Espresso_Trim"])
        mb_site.add_rotated_box(bu, bv, z_pdeck + 0.45, 0.64, 1.58, 0.10, yaw_b, M["Int_Fabric_Navy"])
        mb_site.add_rotated_box(bu - 0.30 * math.cos(yaw_b), bv - 0.30 * math.sin(yaw_b), z_pdeck + 0.68, 0.14, 1.65, 0.52, yaw_b, M["Int_Espresso_Trim"])

    # ==========================================================================
    # 6. SE COVERED SIDE PORCH W/ GABLED PEDIMENT (u=34.76..36.93, v=2.51..10.10, birdseye.jpeg!)
    # ==========================================================================
    se_u1, se_v0, se_v1 = 36.93, 2.51, 10.10
    for bi in range(9):
        bz0, bz1 = bi * (3.04 / 9.0), (bi + 1) * (3.04 / 9.0)
        bmat = M["Ext_CMU_Cream"] if (bi % 2 == 0) else M["Ext_CMU_Tan"]
        mb_ext.add_box(MAIN_U1, se_v0, bz0, se_u1, se_v1, bz1, bmat, 0.85, uv_abs=True)
    mb_site.add_box(MAIN_U1, se_v0 - 0.04, 3.04, se_u1 + 0.04, se_v1 + 0.04, z_pdeck, M["Ext_Concrete"])
    # SE porch 4 white square columns on brick piers + white picket railing + steps aligned w/ corridor door v=7.50!
    for cv_s in (3.00, 6.35, 8.65, 9.85):
        _add_porch_column(mb_ext, mb_trim, se_u1 - 0.22, cv_s, z_pdeck, z_pbeam, M)
    _add_picket_railing(mb_trim, (se_u1 - 0.22, 3.22), (se_u1 - 0.22, 6.13), z_pdeck, M)
    _add_picket_railing(mb_trim, (se_u1 - 0.22, 8.87), (se_u1 - 0.22, 9.63), z_pdeck, M)
    _add_picket_railing(mb_trim, (MAIN_U1 + 0.06, 9.85), (se_u1 - 0.44, 9.85), z_pdeck, M)
    # SE parking entry concrete steps descending cleanly from v=6.55..8.45 (centered on corridor entry v=7.50!)
    for k in range(n_st_f):
        sz1 = z_pdeck - k * (z_pdeck / n_st_f)
        su0_s = se_u1 + k * (1.20 / n_st_f)
        mb_site.add_box(su0_s, 6.55, 0.00, su0_s + (1.20 / n_st_f), 8.45, sz1, M["Ext_Concrete"])
    # SE porch beam, sloped shingle roof & white gabled entry pediment over SE corridor door (v=7.50)
    mb_trim.add_box(se_u1 - 0.44, se_v0 - 0.20, z_pbeam, se_u1 + 0.06, se_v1 + 0.06, z_pbeam + 0.30, M["Ext_White_Trim"])
    mb_trim.add_box(MAIN_U1, se_v0 - 0.20, z_pbeam + 0.02, se_u1 - 0.04, se_v1 + 0.04, z_pbeam + 0.14, M["Ext_White_Trim"])
    mb_roof.add_quad_slab([
        (se_u1 + 0.30, se_v0 - 0.30, z_pbeam + 0.28), (se_u1 + 0.30, se_v1 + 0.28, z_pbeam + 0.28),
        (MAIN_U1 - 0.02, se_v1 + 0.28, z_pbeam + 1.06), (MAIN_U1 - 0.02, se_v0 - 0.30, z_pbeam + 1.06),
    ], 0.16, M["Ext_Roof_Shingle"], uv_scale=0.5)
    # Close NE gable end of SE porch roof + SE gabled entry pediment at v = 7.50
    mb_trim.add_prism_3d(
        [(MAIN_U1, se_v1 - 0.08, z_pbeam + 0.28), (se_u1 + 0.06, se_v1 - 0.08, z_pbeam + 0.28), (MAIN_U1, se_v1 - 0.08, z_pbeam + 1.04)],
        [(MAIN_U1, se_v1 + 0.10, z_pbeam + 0.28), (se_u1 + 0.06, se_v1 + 0.10, z_pbeam + 0.28), (MAIN_U1, se_v1 + 0.10, z_pbeam + 1.04)],
        M["Ext_White_Trim"], 0.5
    )
    mb_trim.add_prism_3d(
        [(se_u1 + 0.36, 6.25, z_pbeam + 0.28), (se_u1 + 0.36, 8.75, z_pbeam + 0.28), (se_u1 + 0.36, 7.50, z_pbeam + 1.18)],
        [(MAIN_U1, 6.25, z_pbeam + 0.28), (MAIN_U1, 8.75, z_pbeam + 0.28), (MAIN_U1, 7.50, z_pbeam + 1.18)],
        M["Ext_White_Trim"], 0.5
    )
    mb_roof.add_quad_slab([
        (se_u1 + 0.50, 6.08, z_pbeam + 0.24), (se_u1 + 0.50, 7.50, z_pbeam + 1.26),
        (MAIN_U1, 7.50, z_pbeam + 1.26), (MAIN_U1, 6.08, z_pbeam + 0.24),
    ], 0.12, M["Ext_Roof_Shingle"], 0.5)
    mb_roof.add_quad_slab([
        (se_u1 + 0.50, 7.50, z_pbeam + 1.26), (se_u1 + 0.50, 8.92, z_pbeam + 0.24),
        (MAIN_U1, 8.92, z_pbeam + 0.24), (MAIN_U1, 7.50, z_pbeam + 1.26),
    ], 0.12, M["Ext_Roof_Shingle"], 0.5)

    # ==========================================================================
    # 7. WALKOUT CONCRETE PATIOS, PURPLE "B Y X" BENCH & FRONT FLAGPOLE (fairway2.jpeg!)
    # ==========================================================================
    # SW NW-corner walkout patio outside French doors (u=0.0..10.5, v=-3.4..0.0)
    mb_site.add_box(0.00, -3.40, 0.00, 10.60, 0.00, 0.13, M["Ext_Concrete"])
    # NE rear walkout concrete patio outside rear French doors (u=1.0..17.0, v=15.39..18.20)
    mb_site.add_box(1.00, MAIN_V1, 0.00, 17.00, MAIN_V1 + 2.80, 0.13, M["Ext_Concrete"])
    # Iconic Fairway Purple Wooden Bench with crisp white "B Y X" lettering (fairway2.jpeg!)
    bu_b, bv_b, zb_b = 1.65, -0.42, 0.13
    mb_site.add_box(bu_b - 0.85, bv_b - 0.24, zb_b + 0.40, bu_b + 0.85, bv_b + 0.24, zb_b + 0.46, M["Ext_BYX_Purple"])
    mb_site.add_box(bu_b - 0.85, bv_b + 0.18, zb_b + 0.46, bu_b + 0.85, bv_b + 0.26, zb_b + 0.96, M["Ext_BYX_Purple"])
    mb_site.add_textured_quad_box(bu_b, bv_b + 0.18, zb_b + 0.72, 0.0, -1.0, 1.56, 0.40, 0.018,
                                  M["Tex_BYX_Bench"], M["Ext_BYX_Purple"])
    for lu_b in (bu_b - 0.72, bu_b + 0.72):
        mb_site.add_box(lu_b - 0.04, bv_b - 0.22, zb_b, lu_b + 0.04, bv_b + 0.22, zb_b + 0.40, M["Ext_BYX_Purple"])
        mb_site.add_box(lu_b - 0.04, bv_b - 0.20, zb_b + 0.46, lu_b + 0.04, bv_b + 0.22, zb_b + 0.62, M["Ext_BYX_Purple"])
    # Exterior gray electrical panel box at SE corner (birdseye.jpeg!)
    mb_trim.add_box(MAIN_U1, 13.80, 0.65, MAIN_U1 + 0.28, 14.65, 1.85, M["Ext_Galv_Metal"])
    # Aluminum Flagpole & Authentic 13-Stripe / 50-Star US Flag clear of Gazebo & SW porch (fairway1.jpeg & fairway2.jpeg!)
    fp_u, fp_v = 30.35, -3.55
    mb_site.add_cylinder(fp_u, fp_v, 0.00, 0.35, 0.24, 0.20, 10, M["Ext_Concrete"])
    mb_site.add_cylinder(fp_u, fp_v, 0.35, 8.60, 0.055, 0.032, 10, M["Int_Stainless"])
    mb_site.add_cylinder(fp_u, fp_v, 8.60, 8.76, 0.075, 0.075, 10, M["Int_Book_Gold"])
    # Double-sided US Flag flying toward +u (hoist star canton solidly attached to pole at fp_u, 16mm back sep -> 0 SAT, 0 floating!)
    mb_site.add_box(fp_u - 0.02, fp_v - 0.020, 7.66, fp_u + 0.07, fp_v + 0.020, 8.38, M["Ext_White_Trim"])
    mb_site.add_textured_quad_box(fp_u + 0.72, fp_v - 0.008, 8.02, 0.0, -1.0, 1.36, 0.72, 0.010,
                                  M["Tex_Flag_USA"], M["Ext_White_Trim"])
    mb_site.add_textured_quad_box(fp_u + 0.72, fp_v + 0.008, 8.02, 0.0, 1.0, 1.36, 0.72, 0.010,
                                  M["Tex_Flag_USA"], M["Ext_White_Trim"])

    for mb in (mb_ext, mb_trim, mb_roof, mb_glass, mb_int, mb_site):
        mb.build(coll, root)


# ==============================================================================
# 6. INTERIOR PARTITION & HIGH-CRAFT FURNITURE PRIMITIVES (0 FLOATING, 0 SAT!)
# ==============================================================================
def _loc(cu: float, cv: float, z0: float, yaw: float):
    ca, sa = math.cos(yaw), math.sin(yaw)
    return lambda dx, dy, dz: (cu + dx * ca - dy * sa, cv + dx * sa + dy * ca, z0 + dz)


def _rbox(mb: MeshBuilder, loc, yaw: float, dx: float, dy: float, dz: float,
          sx: float, sy: float, sz: float, mat, pitch: float = 0.0):
    x, y, z = loc(dx, dy, dz)
    mb.add_rotated_box(x, y, z, sx, sy, sz, yaw, mat, pitch=pitch)


def _rbbox(mb: MeshBuilder, loc, yaw: float, dx: float, dy: float, dz: float,
           sx: float, sy: float, sz: float, mat, bevel_r: float = 0.035, segs: int = 2, pitch: float = 0.0):
    x, y, z = loc(dx, dy, dz)
    mb.add_beveled_box(x, y, z, sx, sy, sz, yaw, mat, bevel_r=bevel_r, segs=segs, pitch=pitch)


def add_partition(mb_wall: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder,
                  axis: str, coord: float, a0: float, a1: float, z0: float, z1: float, M: dict,
                  doors: list[tuple[float, float, float, str]] | None = None,
                  wall_mat=None, wainscot: bool = False):
    """Interior partition wall with continuous dark baseboards, optional L0 dark wainscot, and cased doors."""
    wall_mat = wall_mat or M["Int_Drywall_Warm"]
    doors = doors or []
    holes = [(d0, d1, z0, dz1) for d0, d1, dz1, _ in doors]
    wlo, whi = coord - PT * 0.5, coord + PT * 0.5

    def box(mb, lo, hi, sa0, sa1, sz0, sz1, mat, uvs=0.5):
        if axis == "v":
            mb.add_box(sa0, lo, sz0, sa1, hi, sz1, mat, uvs, uv_abs=True)
        else:
            mb.add_box(lo, sa0, sz0, hi, sa1, sz1, mat, uvs, uv_abs=True)

    for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z0, z1, holes):
        box(mb_wall, wlo, whi, ra0, ra1, rz0, rz1, wall_mat, 0.5)
    # Continuous dark baseboards on both sides (skipping doors + casings cleanly so 0 SAT overlap!)
    base_holes = [(d0 - 0.075, d1 + 0.075, z0, dz1) for d0, d1, dz1, _ in doors]
    for blo, bhi in ((wlo - 0.014, wlo), (whi, whi + 0.014)):
        for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z0, z0 + 0.11, base_holes):
            box(mb_trim, blo, bhi, ra0, ra1, rz0, rz1, M["Int_Baseboard_Dark"], 0.5)
    if wainscot:
        for w_s0, w_s1, c_s0, c_s1 in ((wlo - 0.010, wlo, wlo - 0.015, wlo), (whi, whi + 0.010, whi, whi + 0.015)):
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z0 + 0.11, z0 + 1.05, holes):
                box(mb_wall, w_s0, w_s1, ra0, ra1, rz0, rz1, M["Int_Wainscot_Dark"], 0.5)
            for ra0, ra1, rz0, rz1 in split_rectangles_2d(a0, a1, z0 + 1.05, z0 + 1.09, holes):
                box(mb_trim, c_s0, c_s1, ra0, ra1, rz0, rz1, M["Int_Wainscot_Dark"], 0.5)

    for d0, d1, dz1, dtype in doors:
        jt, cw = 0.036, 0.070
        box(mb_trim, wlo, whi, d0, d1, dz1 - jt, dz1, M["Int_Wood_Oak"])
        box(mb_trim, wlo, whi, d0, d0 + jt, z0, dz1 - jt, M["Int_Wood_Oak"])
        box(mb_trim, wlo, whi, d1 - jt, d1, z0, dz1 - jt, M["Int_Wood_Oak"])
        for c0, c1 in ((wlo - 0.015, wlo), (whi, whi + 0.015)):
            box(mb_trim, c0, c1, d0 - cw, d1 + cw, dz1 - 0.015, dz1 + cw, M["Int_Wood_Oak"])
            box(mb_trim, c0, c1, d0 - cw, d0, z0, dz1 - 0.015, M["Int_Wood_Oak"])
            box(mb_trim, c0, c1, d1, d1 + cw, z0, dz1 - 0.015, M["Int_Wood_Oak"])
        if dtype == "open":
            continue
        dlo, dhi = coord - 0.022, coord + 0.022
        if dtype == "vision":
            box(mb_trim, dlo, dhi, d0 + jt, d1 - jt, z0 + 0.01, z0 + 0.96, M["Int_Wood_Oak"])
            box(mb_trim, dlo, dhi, d0 + jt, d1 - jt, dz1 - 0.24, dz1 - jt, M["Int_Wood_Oak"])
            box(mb_trim, dlo, dhi, d0 + jt, d0 + 0.26, z0 + 0.96, dz1 - 0.24, M["Int_Wood_Oak"])
            box(mb_trim, dlo, dhi, d1 - 0.36, d1 - jt, z0 + 0.96, dz1 - 0.24, M["Int_Wood_Oak"])
            box(mb_glass, coord - 0.008, coord + 0.008, d0 + 0.26, d1 - 0.36, z0 + 0.96, dz1 - 0.24, M["Glazing_Clear"])
        else:
            box(mb_trim, dlo, dhi, d0 + jt, d1 - jt, z0 + 0.01, dz1 - jt, M["Int_Wood_Oak"])
        # Brushed stainless lever handle on both sides
        ha = d1 - jt - 0.10
        hz = z0 + 0.98
        for r0, r1, l0, l1 in ((dlo - 0.014, dlo, dlo - 0.048, dlo - 0.014), (dhi, dhi + 0.014, dhi + 0.014, dhi + 0.048)):
            box(mb_trim, r0, r1, ha - 0.026, ha + 0.026, hz - 0.026, hz + 0.026, M["Int_Stainless"])
            box(mb_trim, l0, l1, ha - 0.10, ha + 0.012, hz - 0.010, hz + 0.010, M["Int_Stainless"])


def add_ceiling_troffer(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float, yaw: float = 0.0):
    mb.add_rotated_box(cu, cv, z_ceil - 0.012, 1.18, 0.58, 0.024, yaw, M["Int_Trim_White"])
    mb.add_rotated_box(cu, cv, z_ceil - 0.026, 1.10, 0.50, 0.010, yaw, M["Int_Luminaire_Lens"])


def add_recessed_can(mb: MeshBuilder, M: dict, cu: float, cv: float, z_ceil: float):
    mb.add_cylinder(cu, cv, z_ceil - 0.016, z_ceil, 0.11, 0.11, 12, M["Int_Trim_White"])
    mb.add_cylinder(cu, cv, z_ceil - 0.024, z_ceil - 0.016, 0.085, 0.085, 12, M["Int_Luminaire_Lens"])


def add_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
              seat_mat=None, frame_mat=None):
    seat_mat = seat_mat or M["Int_Wood_Oak"]
    frame_mat = frame_mat or M["Int_Steel_Painted"]
    loc = _loc(cu, cv, z0, yaw)
    for dx in (-0.19, 0.19):
        for dy in (-0.19, 0.19):
            bx, by = loc(dx, dy, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + 0.44, 0.012, 0.012, 6, frame_mat)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.455, 0.42, 0.42, 0.032, seat_mat)
    for dy in (-0.17, 0.17):
        bx, by = loc(-0.19, dy, 0.0)[:2]
        mb.add_cylinder(bx, by, z0 + 0.45, z0 + 0.84, 0.011, 0.011, 6, frame_mat)
    _rbox(mb, loc, yaw, -0.19, 0.0, 0.72, 0.032, 0.40, 0.28, seat_mat)


def add_table_set(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                  lx: float, ly: float, top_mat=None, n_chairs: int = 4, chair_mat=None):
    top_mat = top_mat or M["Int_Wood_Maple"]
    chair_mat = chair_mat or M["Int_Wood_Oak"]
    loc = _loc(cu, cv, z0, yaw)
    h = 0.75
    _rbox(mb, loc, yaw, 0.0, 0.0, h - 0.02, lx, ly, 0.04, top_mat)
    _rbox(mb, loc, yaw, 0.0, 0.0, h - 0.06, lx - 0.14, ly - 0.14, 0.05, M["Int_Espresso_Trim"])
    for dx in (-lx * 0.44, lx * 0.44):
        for dy in (-ly * 0.42, ly * 0.42):
            bx, by = loc(dx, dy, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + h - 0.04, 0.022, 0.022, 8, M["Int_Steel_Painted"])
    # Place chairs cleanly along long edges (lx)
    per_side = max(1, n_chairs // 2)
    for k in range(per_side):
        ox = -lx * 0.5 + (k + 0.5) * (lx / per_side)
        for side, cyaw in ((-1, yaw + math.pi * 0.5), (+1, yaw - math.pi * 0.5)):
            cx, cy = loc(ox, side * (ly * 0.5 + 0.34), 0.0)[:2]
            add_chair(mb, M, cx, cy, z0, cyaw, chair_mat)


def add_sofa(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
             width: float = 2.10, fab_mat=None):
    """Plush beveled upholstered sofa/armchair w/ non-coplanar arms/base/back (0 SAT overlaps!) & throw pillows."""
    fab_mat = fab_mat or M["Int_Leather_Brown"]
    loc = _loc(cu, cv, z0, yaw)
    arm_w = 0.16
    inner_w = max(0.45, width - 2.0 * arm_w - 0.02)
    # 4 tapered solid espresso wood legs overlapping base plinth cleanly
    for dx in (-0.34, 0.34):
        for dy in (-width * 0.43, width * 0.43):
            bx, by = loc(dx, dy, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + 0.12, 0.020, 0.028, 8, M["Int_Espresso_Trim"])
    # Upholstered base plinth strictly BETWEEN armrests (zero coplanar side overlap!)
    _rbbox(mb, loc, yaw, 0.02, 0.0, 0.19, 0.80, inner_w, 0.18, fab_mat, bevel_r=0.022, segs=2)
    # Upholstered rear frame strictly BETWEEN armrests and above plinth
    _rbbox(mb, loc, yaw, -0.34, 0.0, 0.56, 0.18, inner_w, 0.54, fab_mat, bevel_r=0.028, segs=2)
    # Left & Right softly rounded beveled armrests
    for sy in (-width * 0.5 + arm_w * 0.5, width * 0.5 - arm_w * 0.5):
        _rbbox(mb, loc, yaw, 0.00, sy, 0.34, 0.86, arm_w, 0.48, fab_mat, bevel_r=0.042, segs=2)
    # Distinct beveled seat cushions & gently reclined back cushions (1 for armchair, 3 for sofa!)
    n_c = 1 if width < 1.25 else 3
    cw = (inner_w - 0.02 * (n_c + 1)) / n_c
    for k in range(n_c):
        cy = -(inner_w - 0.02) * 0.5 + 0.01 + (k + 0.5) * cw + k * 0.01
        if n_c == 1:
            cy = 0.0
        _rbbox(mb, loc, yaw, 0.08, cy, 0.355, 0.64, cw - 0.01, 0.15, fab_mat, bevel_r=0.042, segs=2)
        _rbbox(mb, loc, yaw, -0.15, cy, 0.62, 0.17, cw - 0.01, 0.40, fab_mat, bevel_r=0.045, segs=2, pitch=-0.10)
    # Contrasting beveled accent throw pillows resting solidly on seat cushions
    pil_mat = M["Int_Fabric_Cream"] if fab_mat == M["Int_Leather_Brown"] else M["Int_Fabric_Navy"]
    p_ys = (-(inner_w * 0.5 - 0.14), +(inner_w * 0.5 - 0.14)) if n_c > 1 else (0.0,)
    for py in p_ys:
        _rbbox(mb, loc, yaw, -0.02, py, 0.54, 0.12, 0.32, 0.32, pil_mat, bevel_r=0.040, segs=2, pitch=-0.18)


def add_armchair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, fab_mat=None):
    add_sofa(mb, M, cu, cv, z0, yaw, width=0.96, fab_mat=fab_mat or M["Int_Leather_Brown"])


def add_coffee_table(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float,
                     lx: float = 1.25, ly: float = 0.66):
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.43, lx, ly, 0.036, M["Int_Wood_Walnut"])
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.14, lx - 0.14, ly - 0.14, 0.024, M["Int_Wood_Walnut"])
    for dx in (-lx * 0.44, lx * 0.44):
        for dy in (-ly * 0.42, ly * 0.42):
            bx, by = loc(dx, dy, 0.0)[:2]
            mb.add_cylinder(bx, by, z0, z0 + 0.415, 0.020, 0.020, 8, M["Int_Espresso_Trim"])


def add_bookcase(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, width: float = 1.10, h: float = 1.85):
    loc = _loc(cu, cv, z0, yaw)
    oak = M["Int_Wood_Oak"]
    _rbox(mb, loc, yaw, -0.15, 0.0, h * 0.5, 0.022, width, h, oak)
    for sy in (-width * 0.5 + 0.016, width * 0.5 - 0.016):
        _rbox(mb, loc, yaw, 0.0, sy, h * 0.5, 0.32, 0.032, h, oak)
    books = [M["Int_Book_Red"], M["Int_Book_Blue"], M["Int_Book_Gold"], M["Int_Fabric_Sage"]]
    for si, sz in enumerate((0.06, 0.48, 0.90, 1.32, h - 0.016)):
        _rbox(mb, loc, yaw, 0.01, 0.0, sz, 0.30, width - 0.064, 0.028, oak)
        if si < 4:
            for bi in range(6):
                by = -(width * 0.38) + bi * ((width * 0.76) / 6.0)
                bh = 0.24 + (bi % 3) * 0.035
                _rbox(mb, loc, yaw, 0.00, by, sz + 0.014 + bh * 0.5, 0.20, 0.055, bh, books[(si + bi) % len(books)])


def add_bunk_bed(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, duvet_mat=None):
    """Authentic Purdue cooperative solid-oak double-tier bunk bed w/ beveled mattresses/pillows,
    solidly post-anchored upper guardrails & grounded 4-rung oak ladder (0 floating components!)."""
    duvet_mat = duvet_mat or M["Int_Fabric_Navy"]
    loc = _loc(cu, cv, z0, yaw)
    oak = M["Int_Wood_Oak"]
    L, W = 2.02, 0.98
    # 4 sturdy vertical oak corner posts (z0..z0+1.84) + headboard/footboard cross slats
    for dx in (-L * 0.5 + 0.04, L * 0.5 - 0.04):
        for dy in (-W * 0.5 + 0.04, W * 0.5 - 0.04):
            _rbox(mb, loc, yaw, dx, dy, 0.92, 0.075, 0.075, 1.84, oak)
        for sz_h in (0.64, 1.56):
            _rbox(mb, loc, yaw, dx, 0.0, sz_h, 0.036, W - 0.06, 0.08, oak)
    # 2 oak bunk decks + softly beveled mattresses, folded duvets & plump pillows (overlapping solidly -> 0 floating!)
    for bz in (0.34, 1.30):
        _rbox(mb, loc, yaw, 0.0, 0.0, bz, L - 0.06, W - 0.06, 0.08, oak)
        _rbbox(mb, loc, yaw, 0.0, 0.0, bz + 0.125, L - 0.12, W - 0.12, 0.18, M["Int_Paper_White"], bevel_r=0.042, segs=2)
        _rbbox(mb, loc, yaw, 0.22, 0.0, bz + 0.225, L * 0.66, W - 0.10, 0.055, duvet_mat, bevel_r=0.018, segs=2)
        _rbbox(mb, loc, yaw, -L * 0.35, 0.0, bz + 0.260, 0.38, 0.62, 0.12, M["Int_Paper_White"], bevel_r=0.038, segs=2)
    # Upper bunk safety guardrails solidly mortised INTO corner posts & ladder stiles (0 mm gap!)
    _rbox(mb, loc, yaw, 0.0, -W * 0.5 + 0.04, 1.66, L - 0.04, 0.036, 0.09, oak)
    x_post_l = -L * 0.5 + 0.04
    x_lad_l = L * 0.22
    _rbox(mb, loc, yaw, 0.5 * (x_post_l + x_lad_l), W * 0.5 - 0.04, 1.66, (x_lad_l - x_post_l) + 0.04, 0.036, 0.09, oak)
    # Grounded 4-rung oak front ladder overlapping both bunk rails & upper guardrail solidly
    for lx_r in (L * 0.22, L * 0.44):
        _rbox(mb, loc, yaw, lx_r, W * 0.5 - 0.005, 0.87, 0.046, 0.065, 1.74, oak)
    for rz in (0.36, 0.69, 1.02, 1.35):
        _rbox(mb, loc, yaw, L * 0.33, W * 0.5 + 0.005, rz, 0.45, 0.034, 0.042, oak)


def add_desk_and_chair(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float):
    """Grounded oak student study desk w/ 3-drawer pedestal, chair, open notebook & desk lamp."""
    loc = _loc(cu, cv, z0, yaw)
    oak, esp = M["Int_Wood_Oak"], M["Int_Espresso_Trim"]
    _rbox(mb, loc, yaw, 0.0, 0.0, 0.74, 0.66, 1.30, 0.04, oak)
    # Right 3-drawer pedestal (grounded on z0) + left twin steel/oak panel leg
    _rbox(mb, loc, yaw, 0.0, 0.40, 0.36, 0.60, 0.44, 0.72, oak)
    for dz_dr in (0.15, 0.38, 0.60):
        _rbox(mb, loc, yaw, 0.308, 0.40, dz_dr, 0.016, 0.38, 0.18, esp)
        _rbox(mb, loc, yaw, 0.324, 0.40, dz_dr, 0.016, 0.12, 0.018, M["Int_Chrome"])
    _rbox(mb, loc, yaw, 0.0, -0.60, 0.36, 0.58, 0.045, 0.72, oak)
    # Desk lamp + laptop sitting flush on z0+0.76
    lx, ly = loc(-0.18, -0.44, 0.0)[:2]
    mb.add_cylinder(lx, ly, z0 + 0.76, z0 + 0.78, 0.075, 0.065, 10, M["Int_Steel_Painted"])
    mb.add_cylinder(lx, ly, z0 + 0.78, z0 + 1.12, 0.012, 0.012, 8, M["Int_Chrome"])
    mb.add_cylinder(lx, ly, z0 + 1.06, z0 + 1.24, 0.11, 0.08, 12, M["Int_Luminaire_Lens"])
    _rbox(mb, loc, yaw, -0.02, 0.02, 0.772, 0.24, 0.34, 0.016, M["Int_Plastic_Dark"])
    cx, cy = loc(0.56, -0.08, 0.0)[:2]
    add_chair(mb, M, cx, cy, z0, yaw + math.pi, M["Int_Fabric_Navy"])


def add_wardrobe_closet(mb: MeshBuilder, M: dict, cu: float, cv: float, z0: float, yaw: float, width: float = 1.25):
    """Built-in student double-door oak wardrobe closet w/ espresso frames, pulls & toe-kick."""
    loc = _loc(cu, cv, z0, yaw)
    _rbox(mb, loc, yaw, -0.03, 0.0, 0.05, 0.54, width - 0.04, 0.10, M["Int_Espresso_Trim"])
    _rbox(mb, loc, yaw, 0.0, 0.0, 1.12, 0.60, width, 2.04, M["Int_Wood_Oak"])
    hw = width * 0.48
    for sgn in (-1, +1):
        _rbox(mb, loc, yaw, 0.308, sgn * hw * 0.5, 1.12, 0.016, hw - 0.04, 1.94, M["Int_Espresso_Trim"])
        _rbox(mb, loc, yaw, 0.318, sgn * hw * 0.5, 1.12, 0.010, hw - 0.12, 1.82, M["Int_Wood_Oak"])
        _rbox(mb, loc, yaw, 0.332, sgn * 0.06, 1.06, 0.016, 0.016, 0.18, M["Int_Chrome"])


def add_stairwell(mb: MeshBuilder, M: dict, u0: float, v0: float, z_bot: float, z_top: float, width: float = 4.20):
    """Switchback concrete & steel fire stair inside [u0..u0+width, v0..v0+3.4] with full 1.08m West floor landing
    (giving 2.91m clear headroom at corridor fire doors!), tread-mounted balusters & flush cheek stringers!"""
    z_mid = 0.5 * (z_bot + z_top)
    n_s = 7 if width < 3.9 else 8
    u_s = u0 + 1.08
    u_e = u0 + width - 0.82
    td = (u_e - u_s) / n_s
    rise = (z_mid - z_bot) / n_s
    # Bright light-gray concrete ground floor slab inside shaft on lowest flight
    if z_bot < 0.5:
        mb.add_box(u0 + 0.07, v0 + 0.07, z_bot, u0 + width - 0.07, v0 + 3.33, z_bot + 0.012, M["Int_Stair_Concrete"])
    # Flight 1 (v0+0.08..v0+1.52, ascending +u)
    for i in range(n_s):
        su0 = u_s + i * td
        sz1 = z_bot + (i + 1) * rise
        sz0 = z_bot + 0.012 if (z_bot < 0.5) else max(z_bot, sz1 - 0.32)
        mb.add_box(su0, v0 + 0.08, sz0, su0 + td, v0 + 1.52, sz1, M["Int_Stair_Concrete"])
    du_f, dz_f = (u_e - u_s), (z_mid - z_bot)
    L_str = math.hypot(du_f, dz_f)
    ang_str = math.atan2(dz_f, du_f)
    # Flush flat rectangular steel cheek stringer plate strictly below step nosings & Z>=0!
    mb.add_rotated_box(0.5 * (u_s + u_e), v0 + 1.530, 0.5 * (z_bot + z_mid) - 0.10, L_str - 0.14, 0.034, 0.18, 0.0,
                       M["Int_Steel_Painted"], pitch=-ang_str)
    mb.add_horiz_cyl((u_s + 0.08, v0 + 1.46, z_bot + rise + 0.94), (u_e - 0.06, v0 + 1.46, z_mid + 0.94), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s, 2):
        pu_p = u_s + (i + 0.5) * td
        pz_t = z_bot + (i + 1) * rise
        pz_r = z_bot + rise + 0.94 + ((pu_p - (u_s + 0.08)) / max(0.01, (u_e - 0.06) - (u_s + 0.08))) * (z_mid - (z_bot + rise))
        mb.add_cylinder(pu_p, v0 + 1.46, pz_t - 0.01, pz_r, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    # Mid-landing sealed wall-to-wall & overlapping risers
    mb.add_box(u_e - 0.02, v0 + 0.07, z_mid - 0.24, u0 + width - 0.07, v0 + 3.33, z_mid, M["Int_Stair_Concrete"])
    # Flight 2 (v0+1.88..v0+3.32, ascending -u)
    for i in range(n_s):
        su1 = u_e - i * td
        sz1 = z_mid + (i + 1) * rise
        mb.add_box(su1 - td, v0 + 1.88, sz1 - 0.32, su1, v0 + 3.32, sz1, M["Int_Stair_Concrete"])
    mb.add_rotated_box(0.5 * (u_s + u_e), v0 + 1.870, 0.5 * (z_mid + z_top) - 0.10, L_str - 0.14, 0.034, 0.18, 0.0,
                       M["Int_Steel_Painted"], pitch=+ang_str)
    mb.add_horiz_cyl((u_e - 0.08, v0 + 1.94, z_mid + rise + 0.94), (u_s + 0.06, v0 + 1.94, z_top + 0.94), 0.020, 8, M["Int_Stainless"])
    for i in range(0, n_s, 2):
        pu_p = u_e - (i + 0.5) * td
        pz_t = z_mid + (i + 1) * rise
        pz_r = z_mid + rise + 0.94 + (((u_e - 0.08) - pu_p) / max(0.01, (u_e - 0.08) - (u_s + 0.06))) * (z_top - (z_mid + rise))
        mb.add_cylinder(pu_p, v0 + 1.94, pz_t - 0.01, pz_r, 0.014, 0.014, 8, M["Int_Steel_Painted"])
    # Upper landing sealed wall-to-wall across full 1.08m West landing zone
    mb.add_box(u0 + 0.07, v0 + 0.07, z_top - 0.24, u_s + 0.06, v0 + 3.33, z_top, M["Int_Stair_Concrete"])


def add_recessed_vanity(mb: MeshBuilder, M: dict, u0: float, u1: float, v_wall: float,
                        face_sign: int, z0: float, sink_us: list[float]):
    """Multi-basin walnut shaker & granite vanity w/ TRUE hollowed recessed porcelain sinks, toe-kick, mirror & light bar!"""
    s = face_sign  # +1 if facing +v (wall at v_wall, front at v_wall+0.56), -1 if facing -v
    def vspan(d0, d1):
        return (v_wall + d0, v_wall + d1) if s > 0 else (v_wall - d1, v_wall - d0)

    # Recessed dark espresso toe-kick + lower walnut cabinet body (z0+0.10..z0+0.72)
    mb.add_box(u0 + 0.04, vspan(0.0, 0.46)[0], z0, u1 - 0.04, vspan(0.0, 0.46)[1], z0 + 0.10, M["Int_Espresso_Trim"])
    mb.add_box(u0, vspan(0.0, 0.54)[0], z0 + 0.10, u1, vspan(0.0, 0.54)[1], z0 + 0.72, M["Int_Wood_Walnut"])
    # Upper cabinet apron piers cleanly clear of every recessed bowl (u = su-0.23..su+0.23)
    cuts = [(su - 0.23, su + 0.23) for su in sorted(sink_us)]
    cur = u0
    for c0, c1 in cuts:
        if c0 > cur + 0.01:
            mb.add_box(cur, vspan(0.0, 0.54)[0], z0 + 0.72, c0, vspan(0.0, 0.54)[1], z0 + 0.84, M["Int_Wood_Walnut"])
        cur = c1
    if u1 > cur + 0.01:
        mb.add_box(cur, vspan(0.0, 0.54)[0], z0 + 0.72, u1, vspan(0.0, 0.54)[1], z0 + 0.84, M["Int_Wood_Walnut"])
    mb.add_box(u0, vspan(0.0, 0.15)[0], z0 + 0.72, u1, vspan(0.0, 0.15)[1], z0 + 0.84, M["Int_Wood_Walnut"])
    mb.add_box(u0, vspan(0.46, 0.54)[0], z0 + 0.72, u1, vspan(0.46, 0.54)[1], z0 + 0.84, M["Int_Wood_Walnut"])

    # Shaker cabinet doors with espresso frames & brushed-chrome pulls
    n_doors = max(2, len(sink_us) * 2)
    dw = (u1 - u0 - 0.12) / n_doors
    for di in range(n_doors):
        du_c = u0 + 0.06 + (di + 0.5) * dw
        mb.add_box(du_c - dw * 0.45, vspan(0.54, 0.556)[0], z0 + 0.14, du_c + dw * 0.45, vspan(0.54, 0.556)[1], z0 + 0.78, M["Int_Espresso_Trim"])
        mb.add_box(du_c - dw * 0.36, vspan(0.556, 0.566)[0], z0 + 0.21, du_c + dw * 0.36, vspan(0.556, 0.566)[1], z0 + 0.71, M["Int_Wood_Walnut"])
        pu_h = du_c + (dw * 0.28 if di % 2 == 0 else -dw * 0.28)
        mb.add_box(pu_h - 0.008, vspan(0.566, 0.584)[0], z0 + 0.54, pu_h + 0.008, vspan(0.566, 0.584)[1], z0 + 0.68, M["Int_Chrome"])

    # Granite countertop built around TRUE open cutouts (vspan 0.16..0.46)
    mb.add_box(u0 - 0.03, vspan(0.0, 0.16)[0], z0 + 0.84, u1 + 0.03, vspan(0.0, 0.16)[1], z0 + 0.88, M["Int_Counter_Granite"])
    mb.add_box(u0 - 0.03, vspan(0.46, 0.56)[0], z0 + 0.84, u1 + 0.03, vspan(0.46, 0.56)[1], z0 + 0.88, M["Int_Counter_Granite"])
    cur = u0 - 0.03
    for su in sorted(sink_us):
        mb.add_box(cur, vspan(0.16, 0.46)[0], z0 + 0.84, su - 0.22, vspan(0.16, 0.46)[1], z0 + 0.88, M["Int_Counter_Granite"])
        cur = su + 0.22
    mb.add_box(cur, vspan(0.16, 0.46)[0], z0 + 0.84, u1 + 0.03, vspan(0.16, 0.46)[1], z0 + 0.88, M["Int_Counter_Granite"])

    # True hollowed/recessed porcelain undermount basins + chrome drains + gooseneck faucets!
    for su in sink_us:
        mb.add_box(su - 0.22, vspan(0.16, 0.46)[0], z0 + 0.73, su + 0.22, vspan(0.16, 0.46)[1], z0 + 0.75, M["Int_Porcelain"])
        mb.add_box(su - 0.22, vspan(0.16, 0.46)[0], z0 + 0.75, su - 0.20, vspan(0.16, 0.46)[1], z0 + 0.875, M["Int_Porcelain"])
        mb.add_box(su + 0.20, vspan(0.16, 0.46)[0], z0 + 0.75, su + 0.22, vspan(0.16, 0.46)[1], z0 + 0.875, M["Int_Porcelain"])
        mb.add_box(su - 0.20, vspan(0.16, 0.18)[0], z0 + 0.75, su + 0.20, vspan(0.16, 0.18)[1], z0 + 0.875, M["Int_Porcelain"])
        mb.add_box(su - 0.20, vspan(0.44, 0.46)[0], z0 + 0.75, su + 0.20, vspan(0.44, 0.46)[1], z0 + 0.875, M["Int_Porcelain"])
        vd = v_wall + s * 0.31
        vf = v_wall + s * 0.09
        mb.add_cylinder(su, vd, z0 + 0.750, z0 + 0.760, 0.025, 0.025, 10, M["Int_Chrome"])
        mb.add_cylinder(su, vf, z0 + 0.88, z0 + 1.05, 0.013, 0.011, 8, M["Int_Chrome"])
        mb.add_horiz_cyl((su, vf, z0 + 1.04), (su, vf + s * 0.16, z0 + 1.05), 0.011, 8, M["Int_Chrome"])

    # Full-width framed espresso mirror + chrome vanity light bar
    mb.add_box(u0 + 0.08, vspan(0.0, 0.036)[0], z0 + 1.08, u1 - 0.08, vspan(0.0, 0.036)[1], z0 + 1.94, M["Int_Espresso_Trim"])
    mb.add_box(u0 + 0.14, vspan(0.036, 0.048)[0], z0 + 1.14, u1 - 0.14, vspan(0.036, 0.048)[1], z0 + 1.88, M["Int_Mirror"])
    mb.add_box(u0 + 0.18, vspan(0.0, 0.08)[0], z0 + 2.00, u1 - 0.18, vspan(0.0, 0.08)[1], z0 + 2.08, M["Int_Chrome"])
    mb.add_box(u0 + 0.22, vspan(0.02, 0.07)[0], z0 + 1.98, u1 - 0.22, vspan(0.02, 0.07)[1], z0 + 2.00, M["Int_Luminaire_Lens"])


def add_toilet_fixture(mb: MeshBuilder, M: dict, tu: float, v_wall: float, face_sign: int, z0: float):
    s = face_sign
    mb.add_cylinder(tu, v_wall + s * 0.42, z0, z0 + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
    mb.add_cylinder(tu, v_wall + s * 0.42, z0 + 0.18, z0 + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
    va, vb = (v_wall + 0.04, v_wall + 0.24) if s > 0 else (v_wall - 0.24, v_wall - 0.04)
    mb.add_box(tu - 0.21, va, z0 + 0.41, tu + 0.21, vb, z0 + 0.83, M["Int_Porcelain"])
    # Back-wall chrome ADA grab bar cleanly anchored to wall
    vg = v_wall + s * 0.08
    mb.add_horiz_cyl((tu - 0.34, vg, z0 + 0.88), (tu + 0.34, vg, z0 + 0.88), 0.014, 8, M["Int_Chrome"])
    mb.add_horiz_cyl((tu - 0.34, vg, z0 + 0.88), (tu - 0.34, v_wall, z0 + 0.88), 0.014, 8, M["Int_Chrome"])
    mb.add_horiz_cyl((tu + 0.34, vg, z0 + 0.88), (tu + 0.34, v_wall, z0 + 0.88), 0.014, 8, M["Int_Chrome"])


def add_communal_bath(mb_slab: MeshBuilder, mb_f: MeshBuilder, M: dict,
                      u0: float, u1: float, v0: float, v1: float, zf: float, zc: float):
    """Complete communal cooperative bathroom (BATH on L1 & L2 plans): ceramic tile floor, unblocked corridor entry
    vestibule (u=10.65..11.65), 3-basin hollowed vanity (12.15..16.65), 2 hinged stalls, 2 urinals & 3 tiled showers!"""
    z_rf = zf + 0.012
    mb_slab.add_box(u0 + 0.02, v0 + 0.02, zf, u1 - 0.02, v1 - 0.02, z_rf, M["Int_Restroom_Tile"], 1.0)
    # 3-basin hollowed walnut/granite vanity shifted cleanly east of corridor entry door (u=12.15..16.65 -> 0.50m clear!)
    add_recessed_vanity(mb_f, M, u0 + 1.70, u1 - 0.30, v0 + 0.02, +1, z_rf,
                        [u0 + 2.45, u0 + 3.95, u0 + 5.45])
    # 2 grounded toilet stalls along West wall (u0+0.02..u0+1.58, v=v0+2.35..v0+5.15) w/ stainless barrel hinges (0 floating!)
    for sv_p in (v0 + 2.35, v0 + 3.75, v0 + 5.15):
        mb_f.add_box(u0 + 0.02, sv_p - 0.02, z_rf + 0.28, u0 + 1.56, sv_p + 0.02, z_rf + 1.92, M["Int_Stall_Partition"])
        mb_f.add_cylinder(u0 + 1.54, sv_p, z_rf, z_rf + 1.96, 0.022, 0.022, 8, M["Int_Stainless"])
    for sv0, sv1 in ((v0 + 2.39, v0 + 3.71), (v0 + 3.79, v0 + 5.11)):
        mb_f.add_box(u0 + 1.52, sv0, z_rf, u0 + 1.58, sv0 + 0.20, z_rf + 1.96, M["Int_Stall_Partition"])
        mb_f.add_box(u0 + 1.52, sv1 - 0.20, z_rf, u0 + 1.58, sv1, z_rf + 1.96, M["Int_Stall_Partition"])
        mb_f.add_box(u0 + 1.53, sv0 + 0.22, z_rf + 0.28, u0 + 1.57, sv1 - 0.22, z_rf + 1.90, M["Int_Stall_Partition"])
        # Twin brushed-stainless barrel hinges connecting stall door solidly to hinge pilaster (0 mm floating!)
        for zh in (z_rf + 0.56, z_rf + 1.62):
            mb_f.add_box(u0 + 1.53, sv0 + 0.18, zh - 0.03, u0 + 1.58, sv0 + 0.24, zh + 0.03, M["Int_Stainless"])
        # Flush chrome slide latch seated solidly onto stall door
        mb_f.add_box(u0 + 1.52, sv1 - 0.30, z_rf + 1.02, u0 + 1.59, sv1 - 0.22, z_rf + 1.08, M["Int_Chrome"])
        # Toilet inside stall anchored flush to West wall & overlapping bowl/tank (0 floating!)
        tm_v = 0.5 * (sv0 + sv1)
        mb_f.add_cylinder(u0 + 0.46, tm_v, z_rf, z_rf + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
        mb_f.add_cylinder(u0 + 0.46, tm_v, z_rf + 0.18, z_rf + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
        mb_f.add_box(u0 + 0.02, tm_v - 0.14, z_rf + 0.26, u0 + 0.38, tm_v + 0.14, z_rf + 0.40, M["Int_Porcelain"])
        mb_f.add_box(u0 + 0.02, tm_v - 0.21, z_rf + 0.36, u0 + 0.26, tm_v + 0.21, z_rf + 0.83, M["Int_Porcelain"])
    # 2 Wall-hung porcelain urinals + privacy divider flush on solid NE drywall pier (u=12.10..13.45 -> 0.50m clear of u=14.5 window!)
    mb_f.add_box(u0 + 2.25, v1 - 0.62, z_rf + 0.45, u0 + 2.29, v1, z_rf + 1.65, M["Int_Stall_Partition"])
    for uu_u in (u0 + 1.85, u0 + 2.68):
        mb_f.add_box(uu_u - 0.19, v1 - 0.28, z_rf + 0.56, uu_u + 0.19, v1, z_rf + 1.18, M["Int_Porcelain"])
        mb_f.add_box(uu_u - 0.17, v1 - 0.42, z_rf + 0.56, uu_u + 0.17, v1 - 0.28, z_rf + 0.72, M["Int_Porcelain"])
        mb_f.add_cylinder(uu_u, v1 - 0.12, z_rf + 1.16, z_rf + 1.38, 0.015, 0.015, 8, M["Int_Chrome"])
        mb_f.add_horiz_cyl((uu_u, v1 - 0.12, z_rf + 1.34), (uu_u, v1, z_rf + 1.34), 0.014, 8, M["Int_Chrome"])
    # 3 Subway-Tiled Walk-in Shower Bays along East partition wall (u = u1-1.15..u1-0.02, flush on partition!)
    mb_f.add_box(u1 - 0.08, v0 + 1.80, z_rf, u1 - 0.02, v0 + 5.10, z_rf + 2.18, M["Int_Subway_Tile"])
    for k_sh in range(4):
        sv_d = v0 + 1.80 + k_sh * 1.10
        mb_f.add_box(u1 - 1.15, sv_d - 0.04, z_rf, u1 - 0.02, sv_d + 0.04, z_rf + 2.18, M["Int_Subway_Tile"])
        mb_f.add_box(u1 - 1.17, sv_d - 0.05, z_rf + 2.18, u1 - 0.02, sv_d + 0.05, z_rf + 2.21, M["Int_Porcelain"])
    for k_sh in range(3):
        sv_c = v0 + 2.35 + k_sh * 1.10
        mb_f.add_box(u1 - 1.15, sv_c - 0.51, z_rf, u1 - 1.07, sv_c + 0.51, z_rf + 0.12, M["Int_Porcelain"])
        mb_f.add_cylinder(u1 - 0.60, sv_c, z_rf, z_rf + 0.012, 0.036, 0.036, 10, M["Int_Chrome"])
        mb_f.add_horiz_cyl((u1 - 0.06, sv_c, z_rf + 1.12), (u1 - 0.16, sv_c, z_rf + 1.12), 0.062, 12, M["Int_Chrome"])
        mb_f.add_horiz_cyl((u1 - 0.06, sv_c, z_rf + 1.98), (u1 - 0.30, sv_c, z_rf + 1.92), 0.013, 8, M["Int_Chrome"])
        mb_f.add_horiz_cyl((u1 - 0.28, sv_c, z_rf + 1.92), (u1 - 0.32, sv_c, z_rf + 1.88), 0.052, 12, M["Int_Chrome"])
        mb_f.add_horiz_cyl((u1 - 1.08, sv_c - 0.55, z_rf + 2.02), (u1 - 1.08, sv_c + 0.55, z_rf + 2.02), 0.014, 8, M["Int_Chrome"])
        for pk in range(4):
            pv_c = sv_c + 0.10 + pk * 0.095
            px_o = (u1 - 1.08) + (0.016 if pk % 2 == 0 else -0.016)
            mb_f.add_box(px_o - 0.012, pv_c - 0.042, z_rf + 0.16, px_o + 0.012, pv_c + 0.042, z_rf + 2.01, M["Int_Paper_White"])
            mb_f.add_horiz_cyl((u1 - 1.08, pv_c - 0.008, z_rf + 2.01), (u1 - 1.08, pv_c + 0.008, z_rf + 2.01), 0.024, 8, M["Int_Chrome"])
    add_recessed_can(mb_f, M, u0 + 2.2, v0 + 2.4, zc)
    add_recessed_can(mb_f, M, u0 + 4.4, v0 + 2.4, zc)
    add_recessed_can(mb_f, M, u0 + 3.2, v0 + 4.8, zc)


def add_study_room(mb: MeshBuilder, M: dict, u0: float, u1: float, v0: float, v1: float,
                   zf: float, zc: float, win_side: str, rug_mat=None, ext_u_side: str = ""):
    """Furnished multi-man cooperative study room (STUDY-4/5): twin built-in oak wardrobes, 2 study desks w/ chairs & lamps,
    stocked bookcase, woven rug, framed art — STRICTLY clear of ALL exterior window walls (both v-window & ext_u_side)!"""
    rug_mat = rug_mat or M["Int_Rug_Navy"]
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Seated area rug flush on zf
    rw = min(1.15, (u1 - u0) * 0.30)
    mb.add_box(um - rw, vm - 0.85, zf, um + rw, vm + 0.85, zf + 0.010, rug_mat)
    # Interior v-coordinates shifted strictly clear of exterior v-window wall (v0 for S, v1 for N)
    v_corr = (v1 - 0.22) if win_side == "S" else (v0 + 0.22)
    yaw_corr = -math.pi * 0.5 if win_side == "S" else math.pi * 0.5
    v_ward = vm + (1.15 if win_side == "S" else -1.15)
    v_desk = vm + (-0.55 if win_side == "S" else 0.55)
    art_mat = M["Tex_Art_Campus"] if win_side == "S" else M["Tex_Art_BYX"]

    if ext_u_side == "W":
        # NW wall u0 has exterior windows -> put ALL tall furniture & artwork ONLY on solid East wall u1 & corridor wall!
        add_wardrobe_closet(mb, M, u1 - 0.36, v_ward, zf, math.pi, width=1.18)
        add_wardrobe_closet(mb, M, u1 - 0.36, v_ward + (-1.30 if win_side == "S" else 1.30), zf, math.pi, width=1.18)
        add_desk_and_chair(mb, M, u1 - 0.42, v_desk + (-1.10 if win_side == "S" else 1.10), zf, math.pi)
        add_desk_and_chair(mb, M, um - 0.30, v_corr - (0.16 if win_side == "S" else -0.16), zf, yaw_corr)
        add_bookcase(mb, M, u0 + 1.15, v_corr, zf, yaw_corr, width=1.02, h=1.78)
        mb.add_textured_quad_box(u1 + 0.01, vm, zf + 1.65, -1.0, 0.0, 0.90, 0.68, 0.024, art_mat, M["Int_Espresso_Trim"])
    elif ext_u_side == "E":
        # SE wall u1 has exterior windows -> put ALL tall furniture & artwork ONLY on solid West wall u0 & corridor wall!
        add_wardrobe_closet(mb, M, u0 + 0.36, v_ward, zf, 0.0, width=1.18)
        add_wardrobe_closet(mb, M, u0 + 0.36, v_ward + (-1.30 if win_side == "S" else 1.30), zf, 0.0, width=1.18)
        add_desk_and_chair(mb, M, u0 + 0.42, v_desk + (-1.10 if win_side == "S" else 1.10), zf, 0.0)
        add_desk_and_chair(mb, M, um + 0.45, v_corr - (0.16 if win_side == "S" else -0.16), zf, yaw_corr)
        add_bookcase(mb, M, u0 + 1.10, v_corr, zf, yaw_corr, width=0.98, h=1.78)
        mb.add_textured_quad_box(u0 - 0.01, vm, zf + 1.65, 1.0, 0.0, 0.90, 0.68, 0.024, art_mat, M["Int_Espresso_Trim"])
    else:
        # Both u0 & u1 are solid interior cross-walls -> symmetric study layout strictly clear of exterior v-window!
        add_wardrobe_closet(mb, M, u0 + 0.36, v_ward, zf, 0.0, width=1.16)
        add_wardrobe_closet(mb, M, u1 - 0.36, v_ward, zf, math.pi, width=1.16)
        add_desk_and_chair(mb, M, u0 + 0.42, v_desk, zf, 0.0)
        add_desk_and_chair(mb, M, u1 - 0.42, v_desk, zf, math.pi)
        add_bookcase(mb, M, um + 0.65, v_corr, zf, yaw_corr, width=1.02, h=1.78)
        mb.add_textured_quad_box(u0 - 0.01, vm, zf + 1.65, 1.0, 0.0, 0.90, 0.68, 0.024, art_mat, M["Int_Espresso_Trim"])
    add_ceiling_troffer(mb, M, um, vm, zc)


def add_study_sw3(mb: MeshBuilder, M: dict, zf: float, zc: float):
    """L-shaped SW-3 Study Room (u=14.08..19.12, v=0.36..4.08 + u=16.08..19.12, v=4.08..6.32) wrapping the Elevator Core
    with SW window [14.45..15.85] 100% unobstructed and corridor door at u=17.4..18.4, v=6.40!"""
    mb.add_box(15.20, 1.25, zf, 17.85, 3.05, zf + 0.010, M["Int_Rug_Navy"])
    # Twin built-in oak wardrobes along solid East interior partition (u=19.12)
    add_wardrobe_closet(mb, M, 18.76, 1.55, zf, math.pi, width=1.16)
    add_wardrobe_closet(mb, M, 18.76, 3.00, zf, math.pi, width=1.16)
    # 2 study desks: one facing south against Elevator south wall (v=4.08, clear of SW window!), one on East wall north bay
    add_desk_and_chair(mb, M, 15.10, 3.62, zf, -math.pi * 0.5)
    add_desk_and_chair(mb, M, 18.70, 4.75, zf, math.pi)
    # Stocked bookcase against solid Elevator East wall (u=16.08) + framed campus art on West Stairwell East wall (u=14.08)
    add_bookcase(mb, M, 16.28, 5.20, zf, 0.0, width=1.02, h=1.78)
    mb.add_textured_quad_box(14.08, 2.25, zf + 1.65, 1.0, 0.0, 0.90, 0.68, 0.024, M["Tex_Art_Campus"], M["Int_Espresso_Trim"])
    add_ceiling_troffer(mb, M, 16.80, 2.40, zc)
    add_ceiling_troffer(mb, M, 17.60, 5.10, zc)


# ==============================================================================
# 7. COMPLETE 3-STORY BLUEPRINT-FAITHFUL INTERIORS (L0 + L1 + L2)
# ==============================================================================
def build_slabs_ceilings_and_interiors(M: dict, coll: bpy.types.Collection, root: bpy.types.Object):
    mb_slab = MeshBuilder("FCH_Floor_Slabs")
    mb_wall = MeshBuilder("FCH_Interior_Partitions")
    mb_trim = MeshBuilder("FCH_Interior_Trim_Doors")
    mb_iglass = MeshBuilder("FCH_Interior_Glazing")
    mb_ceil = MeshBuilder("FCH_Ceilings")
    mb_stair = MeshBuilder("FCH_Stairwells_Elevator")
    mb_f0 = MeshBuilder("FCH_Furniture_L0_Basement")
    mb_f1 = MeshBuilder("FCH_Furniture_L1_Main")
    mb_f2 = MeshBuilder("FCH_Furniture_L2_Upper")

    # Stairwell shafts (West Stair u=10.40..14.00 clear of SW Bay 3 window; East Stair u=22.60..26.80 flush w/ corridor v=8.60!)
    STAIRS = [
        (10.40, 0.35, 3.60, "W"),   # West Stairwell (SW front, lit by Oval Oculus on L1!)
        (22.60, 8.60, 4.20, "E"),   # East Stairwell (NE rear side of corridor!)
    ]
    # Elevator shaft directly facing Central Corridor (+v at v=6.38) beside West Stair Lobby!
    EL_U0, EL_U1, EL_V0, EL_V1 = 14.00, 16.00, 4.15, 6.38

    # Full-footprint ground concrete slab (Z=0.00..Z_F0) + solid attic roof deck seal (Z_C2..Z_EAVE -> 0 sky leaks!)
    mb_slab.add_box(MAIN_U0 + 0.18, MAIN_V0 + 0.18, 0.00, MAIN_U1 - 0.18, MAIN_V1 - 0.18, Z_F0 - 0.02, M["Int_Stair_Concrete"])
    mb_ceil.add_box(MAIN_U0 + 0.16, MAIN_V0 + 0.16, Z_C2, MAIN_U1 - 0.16, MAIN_V1 - 0.16, Z_EAVE + 0.02, M["Int_Ceiling_White"])

    # Floor & Ceiling plates punched cleanly around BOTH stairwells & elevator shaft!
    shaft_holes = [(su0, su0 + sw_len, sv0, sv0 + 3.40) for su0, sv0, sw_len, _ in STAIRS] + [(EL_U0, EL_U1, EL_V0, EL_V1)]
    slab_rects = split_rectangles_2d(MAIN_U0 + 0.24, MAIN_U1 - 0.24, MAIN_V0 + 0.24, MAIN_V1 - 0.24, shaft_holes)
    for ru0, ru1, rv0, rv1 in slab_rects:
        # L0 finish floor (gray plank tile) & ACT ceiling
        mb_slab.add_box(ru0, rv0, Z_F0 - 0.02, ru1, rv1, Z_F0, M["Int_Plank_Tile"], 1.0, uv_abs=True)
        mb_ceil.add_box(ru0, rv0, Z_C0, ru1, rv1, Z_C0 + 0.05, M["Int_Ceiling_ACT"], 1.0, uv_abs=True)
        # L1 structural slab + warm oak/carpet finish floor + white ceiling
        mb_slab.add_box(ru0, rv0, Z_L1, ru1, rv1, Z_F1 - 0.02, M["Int_Stair_Concrete"])
        mb_slab.add_box(ru0, rv0, Z_F1 - 0.02, ru1, rv1, Z_F1, M["Int_Carpet_Study"], 1.0, uv_abs=True)
        mb_ceil.add_box(ru0, rv0, Z_C1, ru1, rv1, Z_C1 + 0.05, M["Int_Ceiling_White"], 1.0, uv_abs=True)
        # L2 structural slab + finish floor (L2 ceiling already sealed by attic deck above!)
        mb_slab.add_box(ru0, rv0, Z_L2, ru1, rv1, Z_F2 - 0.02, M["Int_Stair_Concrete"])
        mb_slab.add_box(ru0, rv0, Z_F2 - 0.02, ru1, rv1, Z_F2, M["Int_Carpet_Study"], 1.0, uv_abs=True)

    # Full-height 3-Story Fire-Rated Stairwells (W & E) w/ Corridor Doors at Full-Headroom West Landings!
    for su0, sv0, sw_len, stag in STAIRS:
        add_stairwell(mb_stair, M, su0, sv0, Z_F0, Z_F1, width=sw_len)
        add_stairwell(mb_stair, M, su0, sv0, Z_F1, Z_F2, width=sw_len)
        for fl_i, (zfl, zcl) in enumerate([(Z_F0, Z_C0), (Z_F1, Z_C1), (Z_F2, Z_C2)]):
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0, sv0, sv0 + 3.40, zfl, zcl, M, wall_mat=M["Int_Drywall_Light"])
            add_partition(mb_wall, mb_trim, mb_iglass, "u", su0 + sw_len, sv0, sv0 + 3.40, zfl, zcl, M, wall_mat=M["Int_Drywall_Light"])
            if stag == "W":
                # Corridor fire door on North shaft wall (v=3.75) at WEST landing (u=10.52..11.42 -> 2.91m clear headroom!)
                add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0 + 3.40, su0 + 0.08, su0 + sw_len - 0.08, zfl, zcl, M,
                              doors=[(su0 + 0.12, su0 + 1.02, zfl + 2.15, "vision")], wall_mat=M["Int_Drywall_Light"])
            else:
                # Corridor fire door on South shaft wall (v=8.60) at WEST landing (u=22.72..23.62 -> 2.91m clear headroom!)
                add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0, su0 + 0.08, su0 + sw_len - 0.08, zfl, zcl, M,
                              doors=[(su0 + 0.12, su0 + 1.02, zfl + 2.15, "vision")], wall_mat=M["Int_Drywall_Light"])
                add_partition(mb_wall, mb_trim, mb_iglass, "v", sv0 + 3.40, su0 + 0.08, su0 + sw_len - 0.08, zfl, zcl, M, wall_mat=M["Int_Drywall_Light"])
            # Wall-mounted LED stairwell luminaire + upper/mid/low AREA lights (0 dark voids!)
            mb_stair.add_box(su0 + sw_len - 0.14, sv0 + 1.15, zfl + 2.30, su0 + sw_len - 0.07, sv0 + 2.25, zfl + 2.40, M["Int_Trim_White"])
            mb_stair.add_box(su0 + sw_len - 0.16, sv0 + 1.19, zfl + 2.31, su0 + sw_len - 0.14, sv0 + 2.21, zfl + 2.39, M["Int_Luminaire_Lens"])
            add_native_light(f"L{fl_i}_Stair{stag}", "AREA", su0 + sw_len * 0.5, sv0 + 1.70, zcl - 0.12, 115.0, (1.0, 0.96, 0.92), 1.4, 1.4, coll, root)
            if fl_i < 2:
                add_native_light(f"L{fl_i}_Stair{stag}_Mid", "AREA", su0 + sw_len - 0.60, sv0 + 1.70, zfl + 1.75, 75.0, (1.0, 0.96, 0.92), 1.0, 1.0, coll, root)
            if fl_i == 0:
                add_native_light(f"L0_Stair{stag}_Low", "AREA", su0 + 1.20, sv0 + 2.50, zfl + 1.40, 80.0, (1.0, 0.96, 0.92), 1.1, 1.1, coll, root)

    # Full-height Elevator Core Facing +v DIRECTLY Into Central Corridor & L0 Lobby (Brushed Stainless Doors + Call Panel + Floor Display!)
    mb_stair.add_box(EL_U0, EL_V0, Z_F0, EL_U1, EL_V1, Z_C2, M["Int_Drywall_Warm"])
    el_mid = 0.5 * (EL_U0 + EL_U1)
    for fl_i, zfl in enumerate((Z_F0, Z_F1, Z_F2)):
        # Dark baseboards flanking elevator portal
        mb_stair.add_box(EL_U0, EL_V1, zfl, EL_U0 + 0.34, EL_V1 + 0.015, zfl + 0.11, M["Int_Baseboard_Dark"])
        mb_stair.add_box(EL_U1 - 0.34, EL_V1, zfl, EL_U1, EL_V1 + 0.015, zfl + 0.11, M["Int_Baseboard_Dark"])
        # Brushed-stainless elevator portal surround frame
        mb_stair.add_box(EL_U0 + 0.34, EL_V1, zfl, EL_U1 - 0.34, EL_V1 + 0.036, zfl + 2.24, M["Int_Stainless"])
        # Dark recessed inner door reveal behind twin center-opening stainless doors
        mb_stair.add_box(EL_U0 + 0.44, EL_V1 + 0.036, zfl + 0.01, EL_U1 - 0.44, EL_V1 + 0.048, zfl + 2.15, M["Int_Plastic_Dark"])
        mb_stair.add_box(EL_U0 + 0.45, EL_V1 + 0.048, zfl + 0.01, el_mid - 0.008, EL_V1 + 0.068, zfl + 2.14, M["Int_Stainless"])
        mb_stair.add_box(el_mid + 0.008, EL_V1 + 0.048, zfl + 0.01, EL_U1 - 0.45, EL_V1 + 0.068, zfl + 2.14, M["Int_Stainless"])
        # Hall call button faceplate w/ glowing up/down green LEDs
        mb_stair.add_box(EL_U1 - 0.28, EL_V1, zfl + 1.02, EL_U1 - 0.14, EL_V1 + 0.022, zfl + 1.28, M["Int_Stainless"])
        mb_stair.add_box(EL_U1 - 0.23, EL_V1 + 0.022, zfl + 1.17, EL_U1 - 0.19, EL_V1 + 0.032, zfl + 1.21, M["Int_LED_Green"])
        mb_stair.add_box(EL_U1 - 0.23, EL_V1 + 0.022, zfl + 1.09, EL_U1 - 0.19, EL_V1 + 0.032, zfl + 1.13, M["Int_LED_Green"])
        # Overhead dark digital floor indicator bar above portal
        mb_stair.add_box(el_mid - 0.32, EL_V1, zfl + 2.28, el_mid + 0.32, EL_V1 + 0.032, zfl + 2.42, M["Int_Plastic_Dark"])
        mb_stair.add_box(el_mid - 0.14 + fl_i * 0.11, EL_V1 + 0.032, zfl + 2.32, el_mid - 0.06 + fl_i * 0.11, EL_V1 + 0.042, zfl + 2.38, M["Int_LED_Green"])

    # ==========================================================================
    # LEVEL 0 — WALKOUT BASEMENT / LOWER GROUND FLOOR (purduebyx_parking.png + chapter1.jpeg!)
    # ==========================================================================
    # Partitions separating Banquet Hall, Lounge, Pantry, Commercial Kitchen, Meeting, AV/Server, Laundry & ADA Restrooms
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 10.40, 3.75, 15.05, Z_F0, Z_C0, M,
                  doors=[(6.40, 8.60, Z_F0 + 2.25, "open")], wall_mat=M["Int_Drywall_Light"], wainscot=True)
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 6.80, 16.05, 34.48, Z_F0, Z_C0, M,
                  doors=[(19.20, 20.40, Z_F0 + 2.15, "vision"), (28.40, 29.40, Z_F0 + 2.15, "solid"), (32.00, 33.00, Z_F0 + 2.15, "solid")],
                  wall_mat=M["Int_Drywall_Light"], wainscot=True)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 14.00, 3.75, 4.15, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 16.05, 4.15, 6.80, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 17.45, 0.35, 6.80, Z_F0, Z_C0, M,
                  doors=[(1.10, 1.95, Z_F0 + 2.15, "solid")], wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 27.30, 0.35, 6.80, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 30.85, 0.35, 6.80, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 22.50, 8.60, 15.05, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"], wainscot=True)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 26.85, 8.60, 15.05, Z_F0, Z_C0, M,
                  doors=[(12.75, 13.75, Z_F0 + 2.15, "solid")], wall_mat=M["Int_Drywall_Light"], wainscot=True)
    add_partition(mb_wall, mb_trim, mb_iglass, "u", 31.10, 8.60, 15.05, Z_F0, Z_C0, M, wall_mat=M["Int_Drywall_Light"])
    add_partition(mb_wall, mb_trim, mb_iglass, "v", 8.60, 26.85, 34.48, Z_F0, Z_C0, M,
                  doors=[(28.40, 29.40, Z_F0 + 2.15, "vision"), (32.20, 33.20, Z_F0 + 2.15, "vision")],
                  wall_mat=M["Int_Drywall_Light"], wainscot=True)

    # 0A. GRAND BANQUET / CHAPTER DINING HALL (u=0.35..10.33, v=0.35..15.05)
    for tu_b in (3.10, 7.20):
        for tv_b in (3.40, 7.60, 11.80):
            add_table_set(mb_f0, M, tu_b, tv_b, Z_F0, 0.0, 2.35, 0.96, M["Int_Wood_Maple"], 6, M["Int_Fabric_Navy"])
    # Chapter Worship / Speaking Podium & Heritage Banner on NW wall (between chimney windows, v=6.6..8.8!)
    mb_f0.add_box(0.55, 6.95, Z_F0, 1.25, 8.45, Z_F0 + 0.16, M["Int_Wood_Walnut"])
    mb_f0.add_box(0.85, 7.45, Z_F0 + 0.16, 1.18, 7.95, Z_F0 + 1.14, M["Int_Wood_Walnut"])
    mb_f0.add_rotated_box(1.02, 7.70, Z_F0 + 1.18, 0.48, 0.62, 0.03, 0.0, M["Int_Wood_Oak"], pitch=0.22)
    mb_f0.add_textured_quad_box(0.34, 7.70, Z_F0 + 1.88, 1.0, 0.0, 1.85, 1.15, 0.028, M["Tex_Heritage"], M["Int_Espresso_Trim"])
    # Buffet serving credenza along East partition (u=9.70..10.32, v=9.2..13.8)
    mb_f0.add_box(9.72, 9.20, Z_F0, 10.32, 13.80, Z_F0 + 0.88, M["Int_Wood_Walnut"])
    mb_f0.add_box(9.68, 9.16, Z_F0 + 0.88, 10.34, 13.84, Z_F0 + 0.93, M["Int_Counter_Granite"])
    for tro_u in (3.1, 7.2):
        for tro_v in (3.4, 7.6, 11.8):
            add_ceiling_troffer(mb_f0, M, tro_u, tro_v, Z_C0)

    # 0B. CENTRAL BROTHERHOOD LOUNGE, ELEVATOR/STAIR LOBBY & RECREATION ROOM (u=10.48..22.42, v=3.82..15.05)
    # West Stair Lobby framed art + ceiling troffer (clear of West Stair door 10.52..11.42 & Elevator 14.0..16.0!)
    mb_f0.add_textured_quad_box(10.48, 5.10, Z_F0 + 1.65, 1.0, 0.0, 1.05, 0.78, 0.024, M["Tex_Art_BYX"], M["Int_Espresso_Trim"])
    add_ceiling_troffer(mb_f0, M, 12.20, 5.20, Z_C0)
    # Lounge seating area shifted cleanly east of Elevator vestibule (u=16.5..21.8, v=6.88..12.2)
    mb_f0.add_box(16.40, 7.60, Z_F0, 21.80, 12.10, Z_F0 + 0.010, M["Int_Rug_Burgundy"])
    add_sofa(mb_f0, M, 19.10, 11.35, Z_F0 + 0.010, -math.pi * 0.5, width=2.25, fab_mat=M["Int_Leather_Brown"])
    add_sofa(mb_f0, M, 17.00, 9.55, Z_F0 + 0.010, 0.0, width=2.00, fab_mat=M["Int_Leather_Brown"])
    add_coffee_table(mb_f0, M, 19.15, 9.55, Z_F0 + 0.010, 0.0, 1.35, 0.72)
    # Wall-mounted Lounge Flat-Screen TV & walnut media console flush on South partition (v=6.87, clear of Kitchen door 19.2..20.4!)
    mb_f0.add_box(16.50, 6.87, Z_F0, 18.70, 7.40, Z_F0 + 0.56, M["Int_Wood_Walnut"])
    mb_f0.add_textured_quad_box(17.60, 6.87, Z_F0 + 1.55, 0.0, 1.0, 1.85, 1.05, 0.04, M["Tex_TV"], M["Int_Plastic_Dark"])
    # Regulation Ping-Pong Table (u=11.4..14.2, v=11.0..12.6 — wide clear of NE French door 13.8..15.6 & Elevator!)
    pp_u, pp_v = 12.80, 11.80
    mb_f0.add_box(pp_u - 1.37, pp_v - 0.76, Z_F0 + 0.73, pp_u + 1.37, pp_v + 0.76, Z_F0 + 0.77, M["Int_PingPong_Blue"])
    mb_f0.add_box(pp_u - 1.36, pp_v - 0.012, Z_F0 + 0.77, pp_u + 1.36, pp_v + 0.012, Z_F0 + 0.778, M["Int_Paper_White"])
    mb_f0.add_box(pp_u - 0.01, pp_v - 0.80, Z_F0 + 0.77, pp_u + 0.01, pp_v + 0.80, Z_F0 + 0.92, M["Int_Paper_White"])
    for lu_p in (pp_u - 1.05, pp_u + 1.05):
        for lv_p in (pp_v - 0.62, pp_v + 0.62):
            mb_f0.add_cylinder(lu_p, lv_p, Z_F0, Z_F0 + 0.73, 0.022, 0.022, 8, M["Int_Steel_Painted"])
    for lu_t in (13.2, 19.0):
        add_ceiling_troffer(mb_f0, M, lu_t, 9.5, Z_C0)
        add_ceiling_troffer(mb_f0, M, lu_t, 13.0, Z_C0)
    # L0 Walk-in Dry Pantry behind Elevator (u=14.08..17.38, v=0.36..4.08) — shelving + troffer!
    for sh_z in (0.45, 0.95, 1.45, 1.95):
        mb_f0.add_box(14.12, 0.42, Z_F0 + sh_z, 14.62, 3.90, Z_F0 + sh_z + 0.035, M["Int_Wood_Oak"])
    for su_p in (14.14, 14.60):
        for sv_p in (0.44, 2.15, 3.88):
            mb_f0.add_cylinder(su_p, sv_p, Z_F0, Z_F0 + 2.00, 0.018, 0.018, 6, M["Int_Steel_Painted"])
    add_ceiling_troffer(mb_f0, M, 15.80, 2.20, Z_C0)

    # 0C. COMMERCIAL COOPERATIVE KITCHEN (u=17.55..27.20, v=0.35..6.72) — Quarry Tile, Discrete Shaker Cabinets,
    # 6-Burner Range + Bracketed Handle/Knobs + Hood, Triple Stainless Fridge w/ Louver & Standoffs, Prep Island w/ Cookware!
    z_kf = Z_F0 + 0.010
    mb_slab.add_box(17.55, 0.36, Z_F0, 27.20, 6.70, z_kf, M["Int_Quarry_Tile"], 1.0)
    # South wall walnut shaker base run (u=17.80..22.40): recessed espresso toe-kick + 6 discrete doors + 6 top drawers + chrome pulls!
    mb_f0.add_box(17.84, 0.38, z_kf, 22.36, 0.98, z_kf + 0.10, M["Int_Espresso_Trim"])
    mb_f0.add_box(17.80, 0.38, z_kf + 0.10, 22.40, 1.06, z_kf + 0.88, M["Int_Wood_Walnut"])
    n_kcab = 6
    kdw = (22.40 - 17.80 - 0.12) / n_kcab
    for di in range(n_kcab):
        du_c = 17.86 + (di + 0.5) * kdw
        # Base shaker cabinet door (espresso outer rail + walnut recessed panel + brushed-chrome pull)
        mb_f0.add_box(du_c - kdw * 0.46, 1.06, z_kf + 0.12, du_c + kdw * 0.46, 1.078, z_kf + 0.68, M["Int_Espresso_Trim"])
        mb_f0.add_box(du_c - kdw * 0.36, 1.078, z_kf + 0.18, du_c + kdw * 0.36, 1.088, z_kf + 0.62, M["Int_Wood_Walnut"])
        pu_h = du_c + (kdw * 0.28 if di % 2 == 0 else -kdw * 0.28)
        mb_f0.add_box(pu_h - 0.008, 1.088, z_kf + 0.46, pu_h + 0.008, 1.106, z_kf + 0.60, M["Int_Chrome"])
        # Top utensil drawer front + horizontal chrome pull
        mb_f0.add_box(du_c - kdw * 0.46, 1.06, z_kf + 0.70, du_c + kdw * 0.46, 1.078, z_kf + 0.85, M["Int_Espresso_Trim"])
        mb_f0.add_box(du_c - kdw * 0.38, 1.078, z_kf + 0.73, du_c + kdw * 0.38, 1.088, z_kf + 0.82, M["Int_Wood_Walnut"])
        mb_f0.add_box(du_c - 0.07, 1.088, z_kf + 0.768, du_c + 0.07, 1.106, z_kf + 0.784, M["Int_Chrome"])
    mb_f0.add_box(17.78, 0.38, z_kf + 0.88, 22.42, 1.10, z_kf + 0.92, M["Int_Stainless"])
    mb_f0.add_box(17.80, 0.36, z_kf + 0.92, 24.60, 0.40, z_kf + 1.56, M["Int_Subway_Tile"])
    # Upper wall shaker cabinets (u=17.80..22.40, z=1.56..2.26) w/ 6 discrete espresso-framed doors, pulls & crown trim!
    mb_f0.add_box(17.80, 0.38, z_kf + 1.56, 22.40, 0.74, z_kf + 2.26, M["Int_Wood_Walnut"])
    mb_f0.add_box(17.78, 0.38, z_kf + 2.26, 22.42, 0.78, z_kf + 2.31, M["Int_Espresso_Trim"])
    for di in range(n_kcab):
        du_c = 17.86 + (di + 0.5) * kdw
        mb_f0.add_box(du_c - kdw * 0.46, 0.74, z_kf + 1.58, du_c + kdw * 0.46, 0.758, z_kf + 2.23, M["Int_Espresso_Trim"])
        mb_f0.add_box(du_c - kdw * 0.36, 0.758, z_kf + 1.65, du_c + kdw * 0.36, 0.768, z_kf + 2.16, M["Int_Wood_Walnut"])
        pu_h = du_c + (kdw * 0.28 if di % 2 == 0 else -kdw * 0.28)
        mb_f0.add_box(pu_h - 0.008, 0.768, z_kf + 1.66, pu_h + 0.008, 0.786, z_kf + 1.80, M["Int_Chrome"])
    # True hollowed double-bowl stainless commercial sink at u=22.42..24.42!
    mb_f0.add_box(22.42, 0.38, z_kf, 24.42, 1.06, z_kf + 0.62, M["Int_Stainless"])
    mb_f0.add_box(22.42, 0.38, z_kf + 0.62, 24.42, 1.10, z_kf + 0.66, M["Int_Stainless"])
    mb_f0.add_box(22.42, 0.38, z_kf + 0.66, 24.42, 0.50, z_kf + 0.92, M["Int_Stainless"])
    mb_f0.add_box(22.42, 0.98, z_kf + 0.66, 24.42, 1.10, z_kf + 0.92, M["Int_Stainless"])
    for su_div in (22.42, 23.38, 24.30):
        mb_f0.add_box(su_div, 0.50, z_kf + 0.66, su_div + 0.12, 0.98, z_kf + 0.92, M["Int_Stainless"])
    mb_f0.add_cylinder(23.44, 0.44, z_kf + 0.92, z_kf + 1.38, 0.016, 0.014, 8, M["Int_Chrome"])
    mb_f0.add_horiz_cyl((23.44, 0.44, z_kf + 1.36), (23.44, 0.74, z_kf + 1.24), 0.013, 8, M["Int_Chrome"])
    # Commercial 6-Burner Stainless Gas Range w/ Bracketed Oven Handle, Solid Front Knobs & Stockpot + Baffle Hood!
    mb_f0.add_box(24.65, 0.38, z_kf, 26.35, 1.24, z_kf + 0.90, M["Int_Stainless"])
    mb_f0.add_box(24.75, 1.24, z_kf + 0.12, 26.25, 1.27, z_kf + 0.70, M["Int_Plastic_Dark"])  # oven door glass
    mb_f0.add_horiz_cyl((24.82, 1.31, z_kf + 0.64), (26.18, 1.31, z_kf + 0.64), 0.014, 8, M["Int_Chrome"])
    # Left & right horizontal chrome standoff brackets anchoring oven handle solidly to door (0 floating!)
    for hu_o in (24.86, 26.14):
        mb_f0.add_horiz_cyl((hu_o, 1.24, z_kf + 0.64), (hu_o, 1.31, z_kf + 0.64), 0.012, 8, M["Int_Chrome"])
    for bk in range(6):
        bu_b = 24.84 + (bk % 3) * 0.52
        bv_b = 0.60 if bk < 3 else 0.98
        mb_f0.add_box(bu_b - 0.18, bv_b - 0.14, z_kf + 0.90, bu_b + 0.18, bv_b + 0.14, z_kf + 0.94, M["Int_Plastic_Dark"])
        # Front-protruding cylindrical range control knobs anchored into bezel (0 floating!)
        mb_f0.add_horiz_cyl((24.82 + bk * 0.26, 1.22, z_kf + 0.80), (24.82 + bk * 0.26, 1.285, z_kf + 0.80), 0.024, 10, M["Int_Chrome"])
    # Stainless lidded stockpot resting on front-left burner
    mb_f0.add_cylinder(24.84, 0.98, z_kf + 0.94, z_kf + 1.18, 0.13, 0.13, 14, M["Int_Stainless"])
    mb_f0.add_cylinder(24.84, 0.98, z_kf + 1.18, z_kf + 1.21, 0.135, 0.06, 14, M["Int_Chrome"])
    # Wall-mounted stainless exhaust hood + vertical duct to ceiling
    mb_f0.add_box(24.55, 0.38, z_kf + 1.88, 26.45, 1.32, z_kf + 2.38, M["Int_Stainless"])
    mb_f0.add_box(25.10, 0.42, z_kf + 2.38, 25.90, 0.96, Z_C0, M["Int_Stainless"])
    # Triple-door Commercial Stainless Refrigerator w/ Top Compressor Louver, Door Gaskets & Bracketed Handles (0 floating!)
    mb_f0.add_box(17.65, 2.30, z_kf, 18.48, 4.80, z_kf + 2.15, M["Int_Stainless"])
    mb_f0.add_box(18.48, 2.38, z_kf + 1.90, 18.51, 4.72, z_kf + 2.10, M["Ext_Louver_Dark"])  # top compressor grille
    for dv_f in (2.70, 3.55, 4.40):
        mb_f0.add_box(18.48, dv_f - 0.37, z_kf + 0.18, 18.50, dv_f + 0.37, z_kf + 1.86, M["Int_Plastic_Dark"])  # rubber gasket
        mb_f0.add_box(18.50, dv_f - 0.35, z_kf + 0.20, 18.54, dv_f + 0.35, z_kf + 1.84, M["Int_Stainless"])
        mb_f0.add_cylinder(18.59, dv_f - 0.27, z_kf + 0.88, z_kf + 1.48, 0.013, 0.013, 8, M["Int_Chrome"])
        # Top & bottom horizontal standoff brackets connecting handle solidly to fridge door (0 floating!)
        for z_hf in (z_kf + 0.92, z_kf + 1.44):
            mb_f0.add_horiz_cyl((18.52, dv_f - 0.27, z_hf), (18.59, dv_f - 0.27, z_hf), 0.011, 8, M["Int_Chrome"])
    # Central Stainless Prep Island (u=20.8..24.6, v=2.8..4.0) w/ Butcher Block, Stockpot, Ceramic Plates & Mixing Bowl!
    mb_f0.add_box(20.80, 2.80, z_kf + 0.86, 24.60, 4.00, z_kf + 0.92, M["Int_Stainless"])
    mb_f0.add_box(20.90, 2.90, z_kf + 0.22, 24.50, 3.90, z_kf + 0.26, M["Int_Stainless"])
    for iu in (20.92, 22.70, 24.48):
        for iv in (2.92, 3.88):
            mb_f0.add_cylinder(iu, iv, z_kf, z_kf + 0.86, 0.024, 0.024, 8, M["Int_Stainless"])
    # Culinary props seated flush on prep island top (z_kf+0.92)
    mb_f0.add_box(21.15, 3.05, z_kf + 0.92, 21.95, 3.65, z_kf + 0.96, M["Int_Wood_Maple"])  # butcher block cutting board
    mb_f0.add_cylinder(22.85, 3.40, z_kf + 0.92, z_kf + 1.15, 0.14, 0.14, 14, M["Int_Stainless"])  # prep stockpot
    mb_f0.add_cylinder(22.85, 3.40, z_kf + 1.15, z_kf + 1.18, 0.145, 0.06, 14, M["Int_Chrome"])
    for pi_s in range(5):
        mb_f0.add_cylinder(23.90, 3.18, z_kf + 0.92 + pi_s * 0.018, z_kf + 0.938 + pi_s * 0.018, 0.125, 0.135, 14, M["Int_Porcelain"])
    mb_f0.add_cylinder(23.90, 3.68, z_kf + 0.92, z_kf + 1.05, 0.095, 0.155, 14, M["Int_Stainless"])  # mixing bowl
    for ku in (20.2, 24.6):
        add_ceiling_troffer(mb_f0, M, ku, 3.4, Z_C0)

    # 0D. GROUND-LEVEL MEN'S & WOMEN'S ADA RESTROOMS (u=27.38..34.42, v=0.36..6.72) — Hinged Doors & Wall-Anchored Tanks!
    z_r0 = Z_F0 + 0.010
    mb_slab.add_box(27.38, 0.36, Z_F0, 34.42, 6.72, z_r0, M["Int_Restroom_Tile"], 1.0)
    # Women's Restroom (u=27.38..30.78): twin hollowed vanity + 2 hinged toilet stalls
    add_recessed_vanity(mb_f0, M, 27.65, 30.55, 0.34, +1, z_r0, [28.45, 29.75])
    for sv_w in (3.20, 4.60, 6.00):
        mb_f0.add_box(29.25, sv_w - 0.02, z_r0 + 0.28, 30.78, sv_w + 0.02, z_r0 + 1.92, M["Int_Stall_Partition"])
        mb_f0.add_cylinder(29.27, sv_w, z_r0, z_r0 + 1.96, 0.022, 0.022, 8, M["Int_Stainless"])
    for sv0, sv1 in ((3.24, 4.56), (4.64, 5.96)):
        mb_f0.add_box(29.23, sv0, z_r0, 29.29, sv0 + 0.18, z_r0 + 1.96, M["Int_Stall_Partition"])
        mb_f0.add_box(29.23, sv1 - 0.18, z_r0, 29.29, sv1, z_r0 + 1.96, M["Int_Stall_Partition"])
        mb_f0.add_box(29.24, sv0 + 0.20, z_r0 + 0.28, 29.28, sv1 - 0.20, z_r0 + 1.90, M["Int_Stall_Partition"])
        for zh in (z_r0 + 0.56, z_r0 + 1.62):
            mb_f0.add_box(29.24, sv0 + 0.16, zh - 0.03, 29.29, sv0 + 0.22, zh + 0.03, M["Int_Stainless"])
        tm = 0.5 * (sv0 + sv1)
        mb_f0.add_cylinder(30.32, tm, z_r0, z_r0 + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
        mb_f0.add_cylinder(30.32, tm, z_r0 + 0.18, z_r0 + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
        mb_f0.add_box(30.40, tm - 0.14, z_r0 + 0.26, 30.78, tm + 0.14, z_r0 + 0.40, M["Int_Porcelain"])
        mb_f0.add_box(30.54, tm - 0.21, z_r0 + 0.36, 30.78, tm + 0.21, z_r0 + 0.83, M["Int_Porcelain"])
    # Men's Restroom (u=30.92..34.42): twin hollowed vanity + 1 stall w/ wall-anchored toilet tank + 2 urinals!
    add_recessed_vanity(mb_f0, M, 31.20, 34.10, 0.34, +1, z_r0, [32.00, 33.30])
    for sv_m in (4.60, 6.00):
        mb_f0.add_box(32.85, sv_m - 0.02, z_r0 + 0.28, 34.42, sv_m + 0.02, z_r0 + 1.92, M["Int_Stall_Partition"])
        mb_f0.add_cylinder(32.87, sv_m, z_r0, z_r0 + 1.96, 0.022, 0.022, 8, M["Int_Stainless"])
    mb_f0.add_box(32.83, 4.64, z_r0, 32.89, 5.96, z_r0 + 1.90, M["Int_Stall_Partition"])
    mb_f0.add_cylinder(33.94, 5.30, z_r0, z_r0 + 0.18, 0.14, 0.11, 12, M["Int_Porcelain"])
    mb_f0.add_cylinder(33.94, 5.30, z_r0 + 0.18, z_r0 + 0.40, 0.12, 0.19, 14, M["Int_Porcelain"])
    mb_f0.add_box(34.02, 5.16, z_r0 + 0.26, 34.42, 5.44, z_r0 + 0.40, M["Int_Porcelain"])
    mb_f0.add_box(34.16, 5.09, z_r0 + 0.36, 34.42, 5.51, z_r0 + 0.83, M["Int_Porcelain"])
    for uv_u in (3.00, 3.90):
        mb_f0.add_box(34.16, uv_u - 0.19, z_r0 + 0.56, 34.42, uv_u + 0.19, z_r0 + 1.18, M["Int_Porcelain"])
        mb_f0.add_cylinder(34.30, uv_u, z_r0 + 1.16, z_r0 + 1.38, 0.015, 0.015, 8, M["Int_Chrome"])
        mb_f0.add_horiz_cyl((34.30, uv_u, z_r0 + 1.34), (34.42, uv_u, z_r0 + 1.34), 0.014, 8, M["Int_Chrome"])
    add_recessed_can(mb_f0, M, 29.0, 3.4, Z_C0)
    add_recessed_can(mb_f0, M, 32.6, 3.4, Z_C0)

    # 0E. CHAPTER MEETING ROOM, EAST-STAIR NORTH AV/IT ROOM & UNBLOCKED COMMERCIAL LAUNDRY ROOM!
    add_table_set(mb_f0, M, 29.00, 11.90, Z_F0, math.pi * 0.5, 2.80, 1.15, M["Int_Wood_Walnut"], 8, M["Int_Fabric_Navy"])
    mb_f0.add_textured_quad_box(26.92, 11.10, Z_F0 + 1.55, 1.0, 0.0, 1.80, 1.05, 0.028, M["Tex_Whiteboard"], M["Int_Stainless"])
    add_ceiling_troffer(mb_f0, M, 29.00, 11.90, Z_C0)
    # L0 East-Stair North Room (u=22.62..26.78, v=12.08..15.02) — Chapter AV / Network Server Room (opened via u=26.85!)
    for rv_s in (12.70, 13.75):
        mb_f0.add_box(22.72, rv_s - 0.36, Z_F0, 23.48, rv_s + 0.36, Z_F0 + 2.05, M["Int_Steel_Painted"])
        mb_f0.add_box(23.48, rv_s - 0.30, Z_F0 + 0.20, 23.50, rv_s + 0.30, Z_F0 + 1.92, M["Int_Plastic_Dark"])
        for z_led in (1.15, 1.45, 1.75):
            mb_f0.add_box(23.50, rv_s - 0.22, Z_F0 + z_led, 23.515, rv_s - 0.10, Z_F0 + z_led + 0.03, M["Int_LED_Green"])
    add_desk_and_chair(mb_f0, M, 25.10, 14.55, Z_F0, -math.pi * 0.5)
    add_bookcase(mb_f0, M, 24.60, 12.28, Z_F0, math.pi * 0.5, width=1.15, h=1.80)
    add_ceiling_troffer(mb_f0, M, 24.70, 13.55, Z_C0)
    # Commercial Resident Laundry (u=31.18..34.44, v=8.68..15.02): South door 32.2..33.2 100% UNBLOCKED!
    mb_slab.add_box(31.18, 8.68, Z_F0, 34.44, 15.02, z_r0, M["Int_Restroom_Tile"], 1.0)
    for wv_l in (9.95, 10.95, 11.95):
        mb_f0.add_box(31.18, wv_l - 0.36, z_r0, 31.94, wv_l + 0.36, z_r0 + 1.88, M["Int_Stainless"])
        mb_f0.add_box(31.94, wv_l - 0.32, z_r0 + 0.94, 31.98, wv_l + 0.32, z_r0 + 1.08, M["Int_Plastic_Dark"])
        mb_f0.add_box(31.98, wv_l - 0.22, z_r0 + 0.985, 31.995, wv_l - 0.04, z_r0 + 1.035, M["Int_LED_Green"])
        for zc_d in (z_r0 + 0.50, z_r0 + 1.46):
            mb_f0.add_horiz_cyl((31.94, wv_l, zc_d), (31.975, wv_l, zc_d), 0.235, 16, M["Int_Chrome"])
            mb_f0.add_horiz_cyl((31.975, wv_l, zc_d), (31.990, wv_l, zc_d), 0.175, 16, M["Int_Plastic_Dark"])
    # Folding counter moved to 100% solid North wall (v=14.34..15.02, u=31.35..34.25, facing -v) w/ 3 shaker doors & towels!
    mb_f0.add_box(31.38, 14.42, z_r0, 34.22, 15.02, z_r0 + 0.10, M["Int_Espresso_Trim"])
    mb_f0.add_box(31.35, 14.36, z_r0 + 0.10, 34.25, 15.02, z_r0 + 0.90, M["Int_Wood_Walnut"])
    for di_l in range(3):
        du_l = 31.83 + di_l * 0.96
        mb_f0.add_box(du_l - 0.42, 14.342, z_r0 + 0.13, du_l + 0.42, 14.36, z_r0 + 0.84, M["Int_Espresso_Trim"])
        mb_f0.add_box(du_l - 0.34, 14.332, z_r0 + 0.20, du_l + 0.34, 14.342, z_r0 + 0.77, M["Int_Wood_Walnut"])
        mb_f0.add_box(du_l - 0.008, 14.316, z_r0 + 0.54, du_l + 0.008, 14.332, z_r0 + 0.68, M["Int_Chrome"])
    mb_f0.add_box(31.32, 14.32, z_r0 + 0.90, 34.28, 15.04, z_r0 + 0.95, M["Int_Counter_Granite"])
    # Folded white towel stack + blue laundry basket on folding counter
    for ti_l in range(3):
        mb_f0.add_beveled_box(32.10, 14.66, z_r0 + 0.975 + ti_l * 0.048, 0.42, 0.30, 0.045, 0.0, M["Int_Paper_White"], bevel_r=0.014, segs=2)
    mb_f0.add_box(33.30, 14.44, z_r0 + 0.95, 33.90, 14.88, z_r0 + 1.24, M["Int_Fabric_Navy"])
    add_ceiling_troffer(mb_f0, M, 32.80, 11.90, Z_C0)

    # Level 0 Invisible Native Cycles AREA Lights covering EVERY room & vestibule!
    for lu, lv, en, tag in [
        (3.1, 4.0, 220.0, "Banq_SW"), (3.1, 11.5, 220.0, "Banq_NW"),
        (7.2, 4.0, 220.0, "Banq_SE"), (7.2, 11.5, 220.0, "Banq_NE"),
        (12.2, 5.2, 130.0, "Lobby0_W"), (13.2, 11.5, 220.0, "Lounge_W"), (19.0, 10.5, 220.0, "Lounge_E"),
        (15.8, 2.2, 120.0, "Pantry0"),
        (20.2, 3.6, 220.0, "Kitchen_W"), (24.6, 3.6, 220.0, "Kitchen_E"),
        (29.0, 3.6, 145.0, "Bath0_W"), (32.6, 3.6, 145.0, "Bath0_M"),
        (24.7, 13.5, 145.0, "AVRoom0"), (29.0, 11.9, 185.0, "Meeting"), (32.8, 11.9, 160.0, "Laundry"),
        (20.0, 7.7, 115.0, "Corr0_W"), (29.5, 7.7, 115.0, "Corr0_E"),
    ]:
        add_native_light(f"L0_{tag}", "AREA", lu, lv, Z_C0 - 0.10, en, (1.0, 0.96, 0.90), 1.9, 1.9, coll, root)

    # ==========================================================================
    # LEVELS 1 & 2 — MAIN FIRST FLOOR & UPPER SECOND FLOOR (purduebyx_floors.png!)
    # ==========================================================================
    for fl_idx, (zf, zc, mb_f) in enumerate([(Z_F1, Z_C1, mb_f1), (Z_F2, Z_C2, mb_f2)], start=1):
        # Central Double-Loaded Corridor (v = 6.40..8.60, u = 0.36..34.40) + West Stair Lobby carpet!
        mb_slab.add_box(0.36, 6.46, zf, 34.40, 8.54, zf + 0.008, M["Int_Carpet_Corr"], 1.0)
        mb_slab.add_box(10.46, 3.82, zf, 13.94, 6.46, zf + 0.008, M["Int_Carpet_Corr"], 1.0)
        # South Corridor Wall (v=6.40) split around Open West Stair Vestibule (10.40..14.00) & Corridor-Facing Elevator (14.00..16.00)!
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 6.40, 0.36, 10.40, zf, zc, M,
                      doors=[(2.4, 3.4, zf + 2.15, "oak"), (7.6, 8.6, zf + 2.15, "oak")], wall_mat=M["Int_Drywall_Warm"])
        s_doors_e = [(17.4, 18.4, zf + 2.15, "oak"), (30.6, 31.6, zf + 2.15, "oak")]
        if fl_idx == 1:
            s_doors_e.append((22.4, 24.8, zf + 2.30, "open"))
        else:
            s_doors_e.extend([(21.2, 22.2, zf + 2.15, "oak"), (26.2, 27.2, zf + 2.15, "oak")])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 6.40, 16.00, 34.40, zf, zc, M, doors=s_doors_e, wall_mat=M["Int_Drywall_Warm"])
        # North Corridor Wall (v=8.60) split cleanly around East Stairwell South shaft wall (22.60..26.80)!
        # Communal Bath door moved to (10.65, 11.65) -> 0.50m clear of 3-basin vanity!
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 8.60, 0.36, 22.60, zf, zc, M,
                      doors=[(4.8, 5.8, zf + 2.15, "oak"), (10.65, 11.65, zf + 2.15, "oak"), (19.2, 20.2, zf + 2.15, "oak")],
                      wall_mat=M["Int_Drywall_Warm"])
        add_partition(mb_wall, mb_trim, mb_iglass, "v", 8.60, 26.80, 34.40, zf, zc, M,
                      doors=[(28.2, 29.2, zf + 2.15, "open" if fl_idx == 2 else "oak"), (32.0, 33.0, zf + 2.15, "oak")],
                      wall_mat=M["Int_Drywall_Warm"])
        # West Stair Vestibule decor (u=10.48..13.92, v=3.82..6.40) + Corridor Troffers + Illuminated EXIT Signs!
        add_ceiling_troffer(mb_f, M, 12.20, 5.10, zc)
        mb_f.add_textured_quad_box(10.42, 5.10, zf + 1.65, 1.0, 0.0, 1.05, 0.78, 0.024, M["Tex_Art_Campus"], M["Int_Espresso_Trim"])
        for cu_tr in (3.0, 9.0, 15.0, 21.0, 27.0, 32.0):
            add_ceiling_troffer(mb_f, M, cu_tr, 7.50, zc)
        mb_f.add_textured_quad_box(0.34, 7.50, zf + 2.48, 1.0, 0.0, 0.42, 0.22, 0.025, M["Tex_Exit"], M["Int_Plastic_Dark"])
        mb_f.add_textured_quad_box(34.42, 7.50, zf + 2.52, -1.0, 0.0, 0.42, 0.22, 0.025, M["Tex_Exit"], M["Int_Plastic_Dark"])

        # Cross-walls dividing NE Row (v=8.60..15.05): open doorway/archway in u=26.85 into East-Stair North Room!
        for du_n in (10.40, 17.00, 22.55, 30.60):
            add_partition(mb_wall, mb_trim, mb_iglass, "u", du_n, 8.60, 15.05, zf, zc, M, wall_mat=M["Int_Drywall_Warm"])
        east_north_door = [(12.75, 13.75, zf + 2.15, "oak")] if fl_idx == 1 else [(12.50, 14.30, zf + 2.25, "open")]
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 26.85, 8.60, 15.05, zf, zc, M,
                      doors=east_north_door, wall_mat=M["Int_Drywall_Warm"])
        # Cross-walls dividing SW Row (v=0.36..6.35) — 100% clear of ALL SW windows!
        sw_divs = [5.70, 10.35, 19.20, 28.60] if fl_idx == 1 else [5.70, 10.35, 19.20, 24.10, 28.60]
        for du_s in sw_divs:
            add_partition(mb_wall, mb_trim, mb_iglass, "u", du_s, 0.36, 6.35, zf, zc, M, wall_mat=M["Int_Drywall_Warm"])
        # Short connector wall sealing Study SW-3 from West Stair Lobby between West Stair (3.75) & Elevator (4.15)
        add_partition(mb_wall, mb_trim, mb_iglass, "u", 14.00, 3.75, 4.15, zf, zc, M, wall_mat=M["Int_Drywall_Warm"])

        # 1. NW COLD-AIR BUNK SLEEPING DORMITORY (u=0.36..10.33, v=8.65..15.05 — 6 beveled oak double-tier bunk beds = 12 berths!)
        duvets = [M["Int_Fabric_Navy"], M["Int_Fabric_Burgundy"], M["Int_Fabric_Sage"]]
        for bi, bu_b in enumerate((2.10, 5.20, 8.30)):
            add_bunk_bed(mb_f, M, bu_b, 10.20, zf, 0.0, duvets[bi % 3])
            add_bunk_bed(mb_f, M, bu_b, 13.60, zf, math.pi, duvets[(bi + 1) % 3])
        add_ceiling_troffer(mb_f, M, 3.2, 11.8, zc)
        add_ceiling_troffer(mb_f, M, 7.6, 11.8, zc)

        # 2. COMMUNAL TILE BATHROOM (u=10.45..16.95, v=8.65..15.05 — unblocked doorway, 3-basin vanity, hinged stalls, urinals, showers!)
        add_communal_bath(mb_slab, mb_f, M, 10.45, 16.95, 8.65, 15.05, zf, zc)

        # 3. NE STUDY ROOMS, EAST-STAIR NORTH ROOMS & MAILROOM (L1) OR UPPER BROTHERHOOD LOUNGE (L2)
        add_study_room(mb_f, M, 17.08, 22.48, 8.68, 15.02, zf, zc, "N", M["Int_Rug_Navy"], ext_u_side="")
        add_study_room(mb_f, M, 30.68, 34.40, 8.68, 15.02, zf, zc, "N", M["Int_Rug_Burgundy"], ext_u_side="E")
        if fl_idx == 1:
            # L1 East-Stair North Quiet Study Alcove (u=22.62..26.78, v=12.08..15.02 — accessed from Mailroom!)
            mb_f.add_box(23.25, 12.60, zf, 25.95, 14.55, zf + 0.010, M["Int_Rug_Navy"])
            add_table_set(mb_f, M, 24.60, 13.65, zf + 0.010, 0.0, 1.50, 0.85, M["Int_Wood_Maple"], 4, M["Int_Fabric_Navy"])
            add_bookcase(mb_f, M, 24.60, 12.26, zf, math.pi * 0.5, width=1.10, h=1.80)
            mb_f.add_textured_quad_box(22.62, 13.55, zf + 1.65, 1.0, 0.0, 0.90, 0.68, 0.024, M["Tex_Art_Campus"], M["Int_Espresso_Trim"])
            add_ceiling_troffer(mb_f, M, 24.70, 13.55, zc)
            # L1 Resident Mailroom (u=26.92..30.52, v=8.68..15.02) w/ built-in oak mailbox cubbies & package counter (clear of door 12.75..13.75!)
            mb_f.add_box(27.02, 9.20, zf, 27.62, 12.40, zf + 2.05, M["Int_Wood_Oak"])
            for r_m in range(4):
                for c_m in range(7):
                    mb_f.add_box(27.62, 9.38 + c_m * 0.42, zf + 0.90 + r_m * 0.26,
                                 27.65, 9.74 + c_m * 0.42, zf + 1.12 + r_m * 0.26, M["Int_Espresso_Trim"])
            mb_f.add_box(29.75, 10.40, zf, 30.45, 13.60, zf + 0.90, M["Int_Wood_Walnut"])
            mb_f.add_box(29.70, 10.36, zf + 0.90, 30.48, 13.64, zf + 0.95, M["Int_Counter_Granite"])
            add_ceiling_troffer(mb_f, M, 28.7, 11.8, zc)
        else:
            # L2 East-Stair North Brotherhood Reading & Prayer Alcove (u=22.62..26.78, v=12.08..15.02 — open archway from L2 Lounge!)
            mb_f.add_box(23.15, 12.50, zf, 26.05, 14.60, zf + 0.010, M["Int_Rug_Burgundy"])
            add_armchair(mb_f, M, 23.65, 13.60, zf + 0.010, 0.0, M["Int_Fabric_Cream"])
            add_armchair(mb_f, M, 25.55, 13.60, zf + 0.010, math.pi, M["Int_Fabric_Cream"])
            add_coffee_table(mb_f, M, 24.60, 13.60, zf + 0.010, math.pi * 0.5, 0.90, 0.56)
            add_bookcase(mb_f, M, 24.60, 12.26, zf, math.pi * 0.5, width=1.15, h=1.82)
            mb_f.add_textured_quad_box(22.62, 13.60, zf + 1.68, 1.0, 0.0, 1.15, 0.78, 0.026, M["Tex_Heritage"], M["Int_Espresso_Trim"])
            add_ceiling_troffer(mb_f, M, 24.70, 13.55, zc)
            # L2 Upper Brotherhood Study Lounge (u=26.92..30.52, v=8.68..15.02) — Beveled Sofa, Armchair, TV Console, Bookcase & Art!
            mb_f.add_box(27.25, 9.60, zf, 30.15, 13.40, zf + 0.010, M["Int_Rug_Navy"])
            add_sofa(mb_f, M, 27.62, 11.15, zf + 0.010, 0.0, width=2.05, fab_mat=M["Int_Leather_Brown"])
            add_armchair(mb_f, M, 28.75, 13.75, zf + 0.010, -math.pi * 0.5, M["Int_Fabric_Cream"])
            add_coffee_table(mb_f, M, 28.75, 11.15, zf + 0.010, math.pi * 0.5, 1.25, 0.62)
            # Walnut media console & wall-mounted TV on solid East partition (u=30.52, facing -u) + bookcase on South wall!
            mb_f.add_box(29.98, 10.20, zf, 30.52, 12.10, zf + 0.56, M["Int_Wood_Walnut"])
            mb_f.add_textured_quad_box(30.52, 11.15, zf + 1.52, -1.0, 0.0, 1.55, 0.88, 0.036, M["Tex_TV"], M["Int_Plastic_Dark"])
            add_bookcase(mb_f, M, 27.55, 8.86, zf, math.pi * 0.5, width=1.08, h=1.82)
            mb_f.add_textured_quad_box(26.92, 11.15, zf + 1.72, 1.0, 0.0, 1.05, 0.78, 0.024, M["Tex_Art_BYX"], M["Int_Espresso_Trim"])
            add_ceiling_troffer(mb_f, M, 28.7, 11.8, zc)

        # 4. SW ROW: STUDY ROOMS (0 WINDOW BLOCKS!) + L1 MAIN GRAND LIVING ROOM (u=19.28..28.54, v=0.36..6.34!)
        add_study_room(mb_f, M, 0.36, 5.62, 0.36, 6.32, zf, zc, "S", M["Int_Rug_Burgundy"], ext_u_side="W")
        add_study_room(mb_f, M, 5.78, 10.28, 0.36, 6.32, zf, zc, "S", M["Int_Rug_Navy"], ext_u_side="")
        add_study_sw3(mb_f, M, zf, zc)
        add_study_room(mb_f, M, 28.68, 34.40, 0.36, 6.32, zf, zc, "S", M["Int_Rug_Burgundy"], ext_u_side="E")

        if fl_idx == 1:
            # MAIN FIRST FLOOR GRAND LIVING ROOM / GREAT ROOM (right inside BYX front porch double entry doors!)
            mb_slab.add_box(19.28, 0.36, zf, 28.54, 6.34, zf + 0.010, M["Int_Oak_Floor"], 1.0)
            mb_f.add_box(21.20, 1.50, zf + 0.010, 27.45, 5.10, zf + 0.020, M["Int_Rug_Burgundy"])
            # TRUE RECESSED DARK SOOT-BRICK FIREBOX + LIMESTONE HEARTH + WROUGHT-IRON GRATE + HORIZONTAL SPLIT LOGS & EMBERS!
            # Raised limestone hearth
            mb_f.add_box(27.58, 2.10, zf + 0.010, 28.54, 4.50, zf + 0.38, M["Ext_Limestone"])
            # Golden-brick surround piers (left/right of recessed firebox) & upper chimney breast
            mb_f.add_box(27.96, 2.22, zf + 0.38, 28.54, 2.70, zc, M["Ext_Brick_Golden"])
            mb_f.add_box(27.96, 3.90, zf + 0.38, 28.54, 4.38, zc, M["Ext_Brick_Golden"])
            mb_f.add_box(27.96, 2.70, zf + 1.32, 28.54, 3.90, zc, M["Ext_Brick_Golden"])
            # Recessed dark soot-brick firebox lining (0.46m deep cavity: u=27.96..28.44!)
            mb_f.add_box(28.44, 2.70, zf + 0.38, 28.54, 3.90, zf + 1.32, M["Int_Firebox_Soot"])  # back wall
            mb_f.add_box(27.96, 2.70, zf + 0.38, 28.44, 2.76, zf + 1.32, M["Int_Firebox_Soot"])  # south cheek
            mb_f.add_box(27.96, 3.84, zf + 0.38, 28.44, 3.90, zf + 1.32, M["Int_Firebox_Soot"])  # north cheek
            mb_f.add_box(27.96, 2.76, zf + 0.38, 28.44, 3.84, zf + 0.43, M["Int_Firebox_Soot"])  # firebox floor
            # Wrought-iron log grate resting solidly on firebox floor (zf+0.43) + glowing ember bed + 4 horizontal split logs!
            for gu_f in (28.08, 28.34):
                for gv_f in (2.94, 3.66):
                    mb_f.add_box(gu_f - 0.018, gv_f - 0.018, zf + 0.43, gu_f + 0.018, gv_f + 0.018, zf + 0.54, M["Int_Plastic_Dark"])
                mb_f.add_box(gu_f - 0.018, 2.92, zf + 0.51, gu_f + 0.018, 3.68, zf + 0.55, M["Int_Plastic_Dark"])
            for gv_bar in (2.98, 3.19, 3.41, 3.62):
                mb_f.add_box(28.04, gv_bar - 0.016, zf + 0.51, 28.38, gv_bar + 0.016, zf + 0.545, M["Int_Plastic_Dark"])
            # Glowing low amber ember bed under the logs
            mb_f.add_beveled_box(28.22, 3.30, zf + 0.47, 0.24, 0.58, 0.08, 0.0, M["Int_Fire_Glow"], bevel_r=0.028, segs=2)
            # 4 realistic horizontal stacked & crossed split hardwood logs resting solidly on the grate
            mb_f.add_horiz_cyl((28.14, 2.94, zf + 0.58), (28.16, 3.66, zf + 0.59), 0.048, 10, M["Int_Espresso_Trim"])
            mb_f.add_horiz_cyl((28.28, 2.96, zf + 0.59), (28.26, 3.64, zf + 0.58), 0.052, 10, M["Int_Espresso_Trim"])
            mb_f.add_horiz_cyl((28.16, 3.04, zf + 0.65), (28.26, 3.56, zf + 0.68), 0.044, 10, M["Int_Wood_Walnut"])
            mb_f.add_horiz_cyl((28.27, 3.06, zf + 0.66), (28.15, 3.54, zf + 0.69), 0.042, 10, M["Int_Espresso_Trim"])
            # Heavy walnut mantel shelf + twin carved corbel brackets + framed Fairway Heritage banner above
            mb_f.add_box(27.76, 2.08, zf + 1.46, 28.54, 4.52, zf + 1.60, M["Int_Wood_Walnut"])
            for mv_c in (2.34, 4.26):
                mb_f.add_box(27.82, mv_c - 0.07, zf + 1.28, 27.98, mv_c + 0.07, zf + 1.46, M["Int_Wood_Walnut"])
            mb_f.add_textured_quad_box(27.96, 3.30, zf + 2.22, -1.0, 0.0, 1.55, 0.98, 0.028, M["Tex_Heritage"], M["Int_Espresso_Trim"])
            # 2 plush beveled brown leather sofas + beveled cream armchair + walnut coffee table + twin oak bookcases flanking hearth!
            add_sofa(mb_f, M, 24.30, 4.70, zf + 0.020, -math.pi * 0.5, width=2.20, fab_mat=M["Int_Leather_Brown"])
            add_sofa(mb_f, M, 24.30, 1.85, zf + 0.020, math.pi * 0.5, width=2.20, fab_mat=M["Int_Leather_Brown"])
            add_armchair(mb_f, M, 22.15, 3.30, zf + 0.020, 0.0, M["Int_Fabric_Cream"])
            add_coffee_table(mb_f, M, 24.45, 3.30, zf + 0.020, 0.0, 1.45, 0.76)
            add_bookcase(mb_f, M, 28.34, 1.15, zf + 0.010, math.pi, width=1.15, h=2.05)
            add_bookcase(mb_f, M, 28.34, 5.45, zf + 0.010, math.pi, width=1.15, h=2.05)
            for lc_u in (22.0, 26.0):
                add_recessed_can(mb_f, M, lc_u, 2.0, zc)
                add_recessed_can(mb_f, M, lc_u, 4.6, zc)
        else:
            # L2 Two Study Rooms directly above the L1 Living Room
            add_study_room(mb_f, M, 19.28, 24.02, 0.36, 6.32, zf, zc, "S", M["Int_Rug_Navy"], ext_u_side="")
            add_study_room(mb_f, M, 24.18, 28.52, 0.36, 6.32, zf, zc, "S", M["Int_Rug_Burgundy"], ext_u_side="")

        # Invisible Native Cycles AREA Lights covering EVERY room, stairwell lobby, north alcove & corridor on L1 & L2!
        for lu, lv, en, tag in [
            (3.0, 3.4, 145.0, "StudySW1"), (8.1, 3.4, 145.0, "StudySW2"),
            (12.2, 5.1, 120.0, "LobbyW"), (17.2, 3.4, 145.0, "StudySW3"), (31.5, 3.4, 145.0, "StudySE1"),
            (21.8, 3.4, 195.0, "LivOrStW"), (26.0, 3.4, 195.0, "LivOrStE"),
            (3.4, 11.8, 175.0, "SleepW"), (7.4, 11.8, 175.0, "SleepE"),
            (13.6, 11.8, 195.0, "Bath"), (19.8, 11.8, 145.0, "StudyNE1"),
            (24.7, 13.5, 155.0, "EastNorthRm"), (28.7, 11.8, 155.0, "MailOrLng"), (32.5, 11.8, 145.0, "StudyNE2"),
            (4.5, 7.5, 110.0, "Corr1"), (13.0, 7.5, 115.0, "Corr2"),
            (21.5, 7.5, 110.0, "Corr3"), (30.0, 7.5, 110.0, "Corr4"),
        ]:
            add_native_light(f"L{fl_idx}_{tag}", "AREA", lu, lv, zc - 0.10, en, (1.0, 0.96, 0.90), 1.8, 1.8, coll, root)

    for mb in (mb_slab, mb_wall, mb_trim, mb_iglass, mb_ceil, mb_stair, mb_f0, mb_f1, mb_f2):
        mb.build(coll, root)


# ==============================================================================
# 8. STRICT BVH COPLANAR SAT OVERLAP RESOLVER (dot >= 0.9940 -> 0/0/0 AT 4 & 6mm)
# ==============================================================================
def resolve_coplanar_overlaps(max_rounds: int = 35, thresh: float = 0.0068, new_sep: float = 0.0085):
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
        seen = {}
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
            if key not in seen or sep < seen[key][4]:
                seen[key] = (oi, pi, oj, pj, sep, ni)
        return list(seen.values())

    vert_adj = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        adj = [[] for _ in range(len(o.data.vertices))]
        for e in o.data.edges:
            adj[e.vertices[0]].append(e.vertices[1])
            adj[e.vertices[1]].append(e.vertices[0])
        vert_adj[o.name] = adj

    def _poly_thickness(obj, poly, n_w):
        me = obj.data; mw = obj.matrix_world; adj = vert_adj[obj.name]
        pverts = set(poly.vertices)
        neigh = {nv for v in pverts for nv in adj[v] if nv not in pverts}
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
        moved = set()
        n_moved = 0
        rnd_sep = new_sep + 0.0005 * (rnd % 3)
        for oi, pi, oj, pj, sep, n_w in sorted(pairs, key=lambda p: -p[4]):
            Oi, Oj = bpy.data.objects[oi], bpy.data.objects[oj]
            pol_i, pol_j = Oi.data.polygons[pi], Oj.data.polygons[pj]
            ti = _poly_thickness(Oi, pol_i, n_w)
            tj = _poly_thickness(Oj, pol_j, n_w)
            cand = [(Oi, pol_i, ti, -(rnd_sep - sep)), (Oj, pol_j, tj, -(rnd_sep + sep))]
            if pol_j.area < pol_i.area:
                cand.reverse()
            chosen = None
            for obj_c, pol_c, th_c, sh_c in cand:
                if th_c >= abs(sh_c) + 0.014:
                    if n_w.z * sh_c < -1e-4:
                        min_vz = min((obj_c.matrix_world @ obj_c.data.vertices[v].co).z for v in pol_c.vertices)
                        if min_vz + n_w.z * sh_c < 0.0:
                            continue
                    chosen = (obj_c, pol_c, sh_c)
                    break
            if chosen is None:
                sh_out = rnd_sep - sep
                if n_w.z * sh_out < -1e-4:
                    min_vz = min((Oj.matrix_world @ Oj.data.vertices[v].co).z for v in pol_j.vertices)
                    chosen = (Oi, pol_i, -(rnd_sep - sep)) if (min_vz + n_w.z * sh_out < 0.0) else (Oj, pol_j, sh_out)
                else:
                    chosen = (Oj, pol_j, sh_out)
            tgt_o, tgt_p, shift = chosen
            keys = [(tgt_o.name, v) for v in tgt_p.vertices]
            if any(k in moved for k in keys):
                continue
            d_loc = tgt_o.matrix_world.to_3x3().inverted() @ (n_w * shift)
            for v in tgt_p.vertices:
                tgt_o.data.vertices[v].co += d_loc
                if tgt_o.data.vertices[v].co.z < 0.0:
                    tgt_o.data.vertices[v].co.z = 0.0
            moved.update(keys)
            n_moved += 1
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.data.update()
        print(f"COPLANAR RESOLVE round {rnd}: {len(pairs)} pairs, moved {n_moved} faces")

    for o in bpy.data.objects:
        if o.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(o.data)
            _enforce_outward_closed_shells_bm(bm)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)
    return sc, coll, root


def main():
    sc, coll, root = reset_scene()
    T = generate_textures()
    M = make_materials(T)
    build_exterior_shell_and_roof(M, coll, root)
    build_slabs_ceilings_and_interiors(M, coll, root)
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
    print(f"WORLD BOUNDS: X=[{min(xs):.4f}, {max(xs):.4f}], Y=[{min(ys):.4f}, {max(ys):.4f}], Z=[{min(zs):.4f}, {max(zs):.4f}]")

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"SAVED: {BLEND_OUT}")


if __name__ == "__main__":
    main()
