"""Core geometry config, exact 14-vertex campus world ring & BMBuilder for 3rd & West (R201)."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_3rd_and_west_ffa3d05"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_DIR = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap")
BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
BASE_DIR = ROOT_DIR / "audit" / ASSET_ID / "second_pass"
TEX_DIR = BASE_DIR / "textures"

# Exact 14-vertex CCW campus world ring locked 0.0000 m to existing .blend & OSM way/1324500897
FOOTPRINT_CCW = [
    (-1417.244507, -14.090976),   # V0:  NW corner (3rd St & McCormick Rd)
    (-1416.413452, -104.310974),  # V1:  SW corner (McCormick Rd)
    (-1308.644531, -104.055588),  # V2:  SE corner (East Dr)
    (-1309.204346, -49.357281),   # V3:  NE corner of East Wing ("3rd & West" logo + 1401 entry)
    (-1339.388428, -50.278912),   # V4:  Central Amenity Bar North bend
    (-1380.962646, -56.186241),   # V5:  Central Amenity Bar NW tip
    (-1379.749756, -69.499939),   # V6:  Central Amenity Bar SW tip
    (-1339.676758, -64.547554),   # V7:  Central Amenity Bar South bend
    (-1325.598267, -68.267395),   # V8:  East Wing inner-court North corner
    (-1325.140259, -89.165123),   # V9:  East/South inner court SE corner
    (-1402.122803, -89.864670),   # V10: South/West inner court SW corner
    (-1401.291748, -30.447168),   # V11: West/North inner court NW corner
    (-1317.558228, -28.925920),   # V12: North Wing East end South corner
    (-1317.397095, -12.836224),   # V13: North Wing NE corner (5-story glass corner study column!)
]

CX = -1362.9445
CY = -58.5736

# 5-story architectural vertical datum (matches SCB elevations & manifest 18.90 m)
FLOOR_Z = [0.00, 4.20, 7.65, 11.10, 14.55, 18.00]
ROOF_Z = 18.00
PARAPET_Z = 18.85
WALL_T = 0.34


def edge_frame(i_a: int, i_b: int):
    """Return (p0, tangent_unit, outward_normal_unit, length) for CCW edge V[i_a] -> V[i_b]."""
    p0 = Vector((FOOTPRINT_CCW[i_a][0], FOOTPRINT_CCW[i_a][1], 0.0))
    p1 = Vector((FOOTPRINT_CCW[i_b][0], FOOTPRINT_CCW[i_b][1], 0.0))
    d = p1 - p0
    L = d.length
    t = d / L
    # For CCW polygon, outward right-hand normal is (t.y, -t.x, 0)
    n_out = Vector((t.y, -t.x, 0.0))
    return p0, t, n_out, L


def pt_edge(p0: Vector, t: Vector, n_out: Vector, s: float, n: float, z: float) -> Vector:
    return Vector((p0.x + t.x * s + n_out.x * n, p0.y + t.y * s + n_out.y * n, z))


def inset_ring_ccw(pts_xy, inset: float):
    """Exact mitered inward offset of CCW 2D polygon by `inset` meters."""
    n = len(pts_xy)
    out = []
    for i in range(n):
        p_prev = Vector((pts_xy[(i - 1) % n][0], pts_xy[(i - 1) % n][1]))
        p_curr = Vector((pts_xy[i][0], pts_xy[i][1]))
        p_next = Vector((pts_xy[(i + 1) % n][0], pts_xy[(i + 1) % n][1]))
        d1 = (p_curr - p_prev).normalized()
        d2 = (p_next - p_curr).normalized()
        # Inward normals for CCW polygon: (-d.y, d.x)
        n1 = Vector((-d1.y, d1.x))
        n2 = Vector((-d2.y, d2.x))
        bis = n1 + n2
        if bis.length < 1e-6:
            off = n1 * inset
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            off = bis * (inset / denom)
        q = p_curr + off
        out.append((q.x, q.y))
    return out


class BMBuilder:
    """World-space BMesh builder with clean material slot mapping & zero-overlap helpers."""

    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_order = []
        self.mat_idx = {}

    def _mid(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_order)
            self.mat_order.append(key)
        return self.mat_idx[key]

    def quad(self, p0, p1, p2, p3, mat: str, uvs=None):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mid(mat)
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def sign_quad(self, p0, p1, p2, p3, mat: str, flip_u=False):
        uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip_u else [(0, 0), (1, 0), (1, 1), (0, 1)]
        return self.quad(p0, p1, p2, p3, mat, uvs=uvs)

    def box_aligned(self, p0: Vector, t: Vector, n_out: Vector, s0, s1, n0, n1, z0, z1, mat: str,
                    mat_top=None, mat_front=None, mat_back=None):
        """Axis-aligned box in edge frame (s along t, n along n_out, z up)."""
        if abs(s1 - s0) < 1e-5 or abs(n1 - n0) < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        if s1 < s0: s0, s1 = s1, s0
        if n1 < n0: n0, n1 = n1, n0
        if z1 < z0: z0, z1 = z1, z0
        pts = [
            pt_edge(p0, t, n_out, s0, n0, z0),  # 0
            pt_edge(p0, t, n_out, s1, n0, z0),  # 1
            pt_edge(p0, t, n_out, s1, n1, z0),  # 2
            pt_edge(p0, t, n_out, s0, n1, z0),  # 3
            pt_edge(p0, t, n_out, s0, n0, z1),  # 4
            pt_edge(p0, t, n_out, s1, n0, z1),  # 5
            pt_edge(p0, t, n_out, s1, n1, z1),  # 6
            pt_edge(p0, t, n_out, s0, n1, z1),  # 7
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        # Note: (t, n_out, Z) is LEFT-handed because t x n_out = -Z!
        # Let's ensure strictly OUTWARD normals:
        #   -n_out face (0,1,5,4): (1-0) x (4-0) = t x Z = n_out -> inward! So reverse: (0,4,5,1) -> -n_out!
        #   +n_out face (3,2,6,7): (2-3) x (7-3) = t x Z = +n_out!
        #   -t face (0,3,7,4): (3-0) x (4-0) = n_out x Z = -t!
        #   +t face (1,5,6,2): (5-1) x (2-1) = Z x n_out = +t!
        #   +Z top (4,7,6,5): (7-4) x (5-4) = n_out x t = +Z!
        #   -Z bot (0,1,2,3): (1-0) x (3-0) = t x n_out = -Z!
        faces = [
            ((0, 4, 5, 1), mat_back or mat),
            ((3, 2, 6, 7), mat_front or mat),
            ((0, 3, 7, 4), mat),
            ((1, 5, 6, 2), mat),
            ((4, 7, 6, 5), mat_top or mat),
            ((0, 1, 2, 3), mat),
        ]
        for idxs, m in faces:
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mid(m)
            except ValueError:
                pass

    def box_xy(self, x0, x1, y0, y1, z0, z1, mat: str, mat_top=None):
        """World-axis-aligned box."""
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        pts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        faces = [
            ((0, 3, 2, 1), mat),
            ((4, 5, 6, 7), mat_top or mat),
            ((0, 1, 5, 4), mat),
            ((2, 3, 7, 6), mat),
            ((1, 2, 6, 5), mat),
            ((3, 0, 4, 7), mat),
        ]
        for idxs, m in faces:
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mid(m)
            except ValueError:
                pass

    def rot_box_xy(self, cx, cy, z0, z1, lx, ly, yaw_deg, mat: str, mat_top=None):
        r = math.radians(yaw_deg)
        t = Vector((math.cos(r), math.sin(r), 0.0))
        n_out = Vector((t.y, -t.x, 0.0))
        self.box_aligned(Vector((cx, cy, 0.0)), t, n_out, -lx * 0.5, lx * 0.5, -ly * 0.5, ly * 0.5, z0, z1, mat, mat_top=mat_top)

    def sphere_cluster(self, cx, cy, cz, rx, ry, rz, mat: str, subdivs=2, smooth=True, yaw_deg=0.0):
        """Smooth-shaded organic ellipsoid/sphere (used for lush tree canopies, rounded shrubs, river cobbles & glass globes)."""
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivs, radius=1.0)
        verts = res["verts"]
        r = math.radians(yaw_deg)
        c, s = math.cos(r), math.sin(r)
        for v in verts:
            x, y, z = v.co.x * rx, v.co.y * ry, v.co.z * rz
            v.co.x = cx + x * c - y * s
            v.co.y = cy + x * s + y * c
            v.co.z = cz + z
        mid = self._mid(mat)
        seen = set()
        for v in verts:
            for f in v.link_faces:
                if f not in seen:
                    seen.add(f)
                    f.material_index = mid
                    f.smooth = smooth

    def leaf_tuft(self, cx, cy, cz, rx, ry, rz, yaw_deg, mat: str):
        """Smooth rounded organic foliage cluster (replaces faceted octahedra)."""
        self.sphere_cluster(cx, cy, cz, rx, ry, rz, mat, subdivs=2, smooth=True, yaw_deg=yaw_deg)

    def poly_prism(self, ring_xy, z0: float, z1: float, mat: str, mat_top=None, mat_bot=None):
        """Extrude CCW 2D polygon into a watertight prism (triangulates concave caps cleanly!)."""
        n = len(ring_xy)
        b_vs = [self.bm.verts.new(Vector((x, y, z0))) for x, y in ring_xy]
        t_vs = [self.bm.verts.new(Vector((x, y, z1))) for x, y in ring_xy]
        for i in range(n):
            j = (i + 1) % n
            try:
                f = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
                f.material_index = self._mid(mat)
            except ValueError:
                pass
        # Ear-clip top & bottom caps via mathutils.geometry.tessellate_polygon
        from mathutils.geometry import tessellate_polygon
        tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in ring_xy]])
        mt = self._mid(mat_top or mat)
        mb = self._mid(mat_bot or mat)
        for a, b, c in tris:
            try:
                ft = self.bm.faces.new([t_vs[a], t_vs[b], t_vs[c]])
                ft.material_index = mt
            except ValueError:
                pass
            try:
                fb = self.bm.faces.new([b_vs[c], b_vs[b], b_vs[a]])
                fb.material_index = mb
            except ValueError:
                pass

    def cyl_z(self, x, y, z0, z1, r, mat: str, segs=14, r_top=None):
        rt = r if r_top is None else r_top
        b_vs, t_vs = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            b_vs.append(self.bm.verts.new(Vector((x + r * ca, y + r * sa, z0))))
            t_vs.append(self.bm.verts.new(Vector((x + rt * ca, y + rt * sa, z1))))
        mid = self._mid(mat)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
            f.material_index = mid
        for ring in (t_vs, list(reversed(b_vs))):
            try:
                fc = self.bm.faces.new(ring)
                fc.material_index = mid
            except ValueError:
                pass

    def cyl_axis(self, p0, p1, r, mat: str, segs=10):
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        L = ax.length
        if L < 1e-5:
            return
        z_dir = ax / L
        ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.92 else Vector((1, 0, 0))
        u_dir = ref.cross(z_dir).normalized()
        v_dir = z_dir.cross(u_dir).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (u_dir * math.cos(a) + v_dir * math.sin(a)) * r
            r0.append(self.bm.verts.new(v0 + off))
            r1.append(self.bm.verts.new(v1 + off))
        mid = self._mid(mat)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = mid
        for ring in (r1, list(reversed(r0))):
            try:
                fc = self.bm.faces.new(ring)
                fc.material_index = mid
            except ValueError:
                pass

    def finalize(self, coll):
        me = bpy.data.meshes.new(self.name)
        for k in self.mat_order:
            me.materials.append(self.mats[k])
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def add_invisible_area_light(coll, name, loc, size_x, size_y, energy, color=(1.0, 0.95, 0.88), rot=(0.0, 0.0, 0.0)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = Vector(loc)
    ob.rotation_euler = rot
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    coll.objects.link(ob)
    return ob
