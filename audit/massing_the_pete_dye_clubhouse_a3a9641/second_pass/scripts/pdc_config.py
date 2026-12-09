"""Exact OSM way/1319175917 world coordinate frame, vertical datum & BMBuilder for The Pete Dye Clubhouse (R217)."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_the_pete_dye_clubhouse_a3a9641"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_DIR = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap")
BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
BASE_DIR = ROOT_DIR / "audit" / ASSET_ID / "second_pass"
TEX_DIR = BASE_DIR / "textures"

# Exact 4 CCW world vertices from OSM way/1319175917 (verified <= 0.0001 m!)
OSM_RING_CCW = [
    (-1028.956174, 1241.838048),  # V0: SE corner (cart ramp / parking)
    (-1019.940807, 1256.761824),  # V1: NE corner (parking lot)
    (-1054.653787, 1277.570720),  # V2: NW corner (roundabout / flagpoles)
    (-1063.660673, 1262.658048),  # V3: SW corner (putting green / service court)
]

# Orthogonal architectural local frame centered on building centroid:
#   +u = V3 -> V0 (NW to SE long ridge axis, L = 40.471 m -> u in [-20.235, +20.235])
#   +v = V0 -> V1 (SW Course to NE Parking/Entry axis, W = 17.429 m -> v in [-8.714, +8.714])
OX = sum(p[0] for p in OSM_RING_CCW) / 4.0
OY = sum(p[1] for p in OSM_RING_CCW) / 4.0
_u_raw = Vector((OSM_RING_CCW[0][0] - OSM_RING_CCW[3][0], OSM_RING_CCW[0][1] - OSM_RING_CCW[3][1], 0.0))
U_DIR = _u_raw.normalized()
V_DIR = Vector((-U_DIR.y, U_DIR.x, 0.0))  # Strictly orthonormal right-handed: U x V = +Z!
HALF_U = 20.2355   # Total length = 40.471 m
HALF_V = 8.7143    # Total width  = 17.429 m

# Verified vertical architectural datum matching manifest [0.0, 15.65] & 2025 photos
Z_F1 = 0.00
Z_F2 = 4.35
Z_EAVE = 8.65
Z_RIDGE = 15.65
Z_CROSS_RIDGE = 14.95
WALL_T = 0.36


def uvz(u: float, v: float, z: float) -> Vector:
    """Convert architectural local (u, v, z) to exact campus world coordinates."""
    return Vector((OX + U_DIR.x * u + V_DIR.x * v, OY + U_DIR.y * u + V_DIR.y * v, z))


def roof_z_at_v(v: float) -> float:
    """Height of main continuous gable roof at cross-section coordinate v (ridge at v=0, eave at |v|=HALF_V)."""
    slope = (Z_RIDGE - Z_EAVE) / HALF_V
    return Z_RIDGE - abs(v) * slope


def cross_gable_z_at_u(u: float, half_span=5.20) -> float:
    """Height of projecting central stone cross-gable roof at u (ridge at u=0)."""
    slope = (Z_CROSS_RIDGE - Z_EAVE) / half_span
    return Z_CROSS_RIDGE - abs(u) * slope


class BMBuilder:
    """Right-handed local-(u,v,z)-to-world BMesh builder with smooth-shaded organic helpers & zero-overlap discipline."""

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

    def quad_w(self, p0, p1, p2, p3, mat: str, uvs=None, smooth=False):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mid(mat)
        f.smooth = smooth
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def quad_uvz(self, q0, q1, q2, q3, mat: str, uvs=None, smooth=False):
        return self.quad_w(uvz(*q0), uvz(*q1), uvz(*q2), uvz(*q3), mat, uvs=uvs, smooth=smooth)

    def sign_uvz(self, q0, q1, q2, q3, mat: str, flip_u=False):
        uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip_u else [(0, 0), (1, 0), (1, 1), (0, 1)]
        return self.quad_uvz(q0, q1, q2, q3, mat, uvs=uvs)

    def box_uvz(self, u0, u1, v0, v1, z0, z1, mat: str,
                mat_top=None, mat_bot=None, mat_pos_v=None, mat_neg_v=None, mat_pos_u=None, mat_neg_u=None):
        """Strictly outward-normal right-handed box in building (u, v, z) space."""
        if abs(u1 - u0) < 1e-5 or abs(v1 - v0) < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces = [
            ((0, 3, 2, 1), mat_bot or mat),     # -Z
            ((4, 5, 6, 7), mat_top or mat),     # +Z
            ((0, 1, 5, 4), mat_neg_v or mat),   # -v (Course facing)
            ((2, 3, 7, 6), mat_pos_v or mat),   # +v (Entry/Parking facing)
            ((1, 2, 6, 5), mat_pos_u or mat),   # +u (SE gable facing)
            ((3, 0, 4, 7), mat_neg_u or mat),   # -u (NW gable facing)
        ]
        for idxs, m in faces:
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mid(m)
            except ValueError:
                pass

    def rot_box_uvz(self, cu, cv, z0, z1, lu, lv, yaw_deg, mat: str, mat_top=None):
        """Rotated box in local (u, v) horizontal plane (yaw_deg CCW from +u)."""
        r = math.radians(yaw_deg)
        ca, sa = math.cos(r), math.sin(r)
        du, dv = lu * 0.5, lv * 0.5
        corners = [(-du, -dv), (du, -dv), (du, dv), (-du, dv)]
        pts = []
        for z in (z0, z1):
            for x, y in corners:
                pts.append(uvz(cu + x * ca - y * sa, cv + x * sa + y * ca, z))
        vs = [self.bm.verts.new(p) for p in pts]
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

    def prism_uvz(self, poly_uv, z0: float, z1: float, mat: str, mat_top=None, mat_bot=None):
        """Extrude CCW 2D polygon in (u, v) into watertight prism."""
        from mathutils.geometry import tessellate_polygon
        n = len(poly_uv)
        b_vs = [self.bm.verts.new(uvz(u, v, z0)) for u, v in poly_uv]
        t_vs = [self.bm.verts.new(uvz(u, v, z1)) for u, v in poly_uv]
        mid = self._mid(mat)
        for i in range(n):
            j = (i + 1) % n
            try:
                f = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
                f.material_index = mid
            except ValueError:
                pass
        tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in poly_uv]])
        mt, mb = self._mid(mat_top or mat), self._mid(mat_bot or mat)
        for a, b, c in tris:
            for tri, m in (([t_vs[a], t_vs[b], t_vs[c]], mt), ([b_vs[c], b_vs[b], b_vs[a]], mb)):
                try:
                    f = self.bm.faces.new(tri)
                    f.material_index = m
                except ValueError:
                    pass

    def cyl_uvz(self, cu, cv, z0, z1, r, mat: str, segs=14, r_top=None, smooth=False):
        rt = r if r_top is None else r_top
        b_vs, t_vs = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            b_vs.append(self.bm.verts.new(uvz(cu + r * ca, cv + r * sa, z0)))
            t_vs.append(self.bm.verts.new(uvz(cu + rt * ca, cv + rt * sa, z1)))
        mid = self._mid(mat)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
            f.material_index = mid
            f.smooth = smooth
        for ring in (t_vs, list(reversed(b_vs))):
            try:
                fc = self.bm.faces.new(ring)
                fc.material_index = mid
            except ValueError:
                pass

    def cyl_axis_uvz(self, q0, q1, r, mat: str, segs=10, smooth=False):
        v0, v1 = uvz(*q0), uvz(*q1)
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
            f.smooth = smooth
        for ring in (r1, list(reversed(r0))):
            try:
                fc = self.bm.faces.new(ring)
                fc.material_index = mid
            except ValueError:
                pass

    def sphere_uvz(self, cu, cv, cz, ru, rv, rz, mat: str, subdivs=2, smooth=True, yaw_deg=0.0):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivs, radius=1.0)
        verts = res["verts"]
        r = math.radians(yaw_deg)
        ca, sa = math.cos(r), math.sin(r)
        for v in verts:
            lu, lv, lz = v.co.x * ru, v.co.y * rv, v.co.z * rz
            v.co = uvz(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, cz + lz)
        mid = self._mid(mat)
        seen = set()
        for v in verts:
            for f in v.link_faces:
                if f not in seen:
                    seen.add(f)
                    f.material_index = mid
                    f.smooth = smooth

    def slab_slope_uvz(self, pts4_top, thickness, mat_top, mat_bot=None, mat_edge=None):
        """Extrude a 4-corner tilted roof/gable slab downward by `thickness` strictly along -Z (watertight, outward normals)."""
        # pts4_top must be CCW when viewed from +Z!
        t_vs = [self.bm.verts.new(uvz(*p)) for p in pts4_top]
        b_vs = [self.bm.verts.new(uvz(p[0], p[1], p[2] - thickness)) for p in pts4_top]
        mt = self._mid(mat_top)
        mb = self._mid(mat_bot or mat_top)
        me = self._mid(mat_edge or mat_top)
        ft = self.bm.faces.new(t_vs)
        ft.material_index = mt
        fb = self.bm.faces.new(list(reversed(b_vs)))
        fb.material_index = mb
        for i in range(4):
            j = (i + 1) % 4
            fe = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
            fe.material_index = me

    def finalize(self, coll):
        me = bpy.data.meshes.new(self.name)
        for k in self.mat_order:
            me.materials.append(self.mats[k])
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def add_invisible_area_light_uvz(coll, name, u, v, z, su, sv, energy, color=(1.0, 0.94, 0.84)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = su
    ld.size_y = sv
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = uvz(u, v, z)
    ob.rotation_euler = (0.0, 0.0, math.atan2(U_DIR.y, U_DIR.x))
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    coll.objects.link(ob)
    return ob
