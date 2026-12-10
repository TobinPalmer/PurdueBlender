"""Shared configuration, exact theta=-45° world-coordinate transform & 0/0-SAT MeshBuilder for Rank 229: West Lafayette Intermediate School."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_west_lafayette_intermediate_school_d72f0fa"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_DIR = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if Path(r"C:\Users").exists() else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
BASE_DIR = ROOT_DIR / "audit" / ASSET_ID / "second_pass"
TEX_DIR = BASE_DIR / "textures"

# Exact orthogonal X-Hub frame calibrated directly to 45-node OSM way/772742586!
# Origin at X-Hub center (90.0, 1957.0); +u = SE (-45°), +v = NE (+45°)!
OX, OY = 90.0, 1957.0
THETA = math.radians(-45.0)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Vertical Architecture Datums (calibrated to Schmidt Associates / KJG photos & 12.2 m manifest roof envelope!)
Z_FLOOR = 0.0
Z_WING_CEIL = 3.85      # Classroom wing interior ceiling height
Z_WING_ROOF = 4.65      # Classroom wing white TPO roof deck
Z_WING_PARAPET = 5.15   # Classroom wing metal coping top
Z_SPINE_TOP = 8.45      # Central soaring red-steel open-web truss clerestory spine roof
Z_MEDIA_ROOF = 6.35     # Media center ceiling / skylight deck
Z_CAFE_ROOF = 7.95      # SE Cafeteria / Stage roof
Z_GYM_ROOF = 10.65      # Robert "Lefty" Troyer Court Gymnasium clear-span roof
WALL_T = 0.36


def uvz(u: float, v: float, z: float) -> Vector:
    """Convert local orthogonal school coordinates (u=SE, v=NE, z=up) to exact campus WORLD coordinates."""
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def commons_roof_z(u: float) -> float:
    """Sloped silver-metal shed roof right of Main Entry (`u in [50.5..75.0]`, highest at entry `9.15 m` -> `6.35 m` at `u=75.0`)."""
    t = max(0.0, min(1.0, (u - 50.5) / (75.0 - 50.5)))
    return 9.15 * (1.0 - t) + 6.35 * t


def canopy_roof_z(u: float) -> float:
    """Iconic cantilevered red-steel Main Entry canopy sloped UP from left (`u=46.0`, `Z=7.05`) to right (`u=54.6`, `Z=9.45`)!"""
    t = max(0.0, min(1.0, (u - 46.0) / (54.6 - 46.0)))
    return 7.05 * (1.0 - t) + 9.45 * t


class MeshBuilder:
    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mid(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def box_uvz(self, u0, u1, v0, v1, z0, z1, mat,
                mat_pos_u=None, mat_neg_u=None, mat_pos_v=None, mat_neg_v=None,
                mat_top=None, mat_bot=None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces = [
            ((0, 3, 2, 1), mat_bot or mat),
            ((4, 5, 6, 7), mat_top or mat),
            ((0, 1, 5, 4), mat_neg_v or mat),
            ((2, 3, 7, 6), mat_pos_v or mat),
            ((1, 2, 6, 5), mat_pos_u or mat),
            ((3, 0, 4, 7), mat_neg_u or mat),
        ]
        for idxs, mk in faces:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = self._mid(mk)

    def rot_box_uvz(self, cu, cv, z0, z1, du, dv, yaw_deg, mat, mat_top=None):
        r = math.radians(yaw_deg)
        c, s = math.cos(r), math.sin(r)
        hu, hv = du * 0.5, dv * 0.5
        corners = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        pts = []
        for zz in (z0, z1):
            for lu, lv in corners:
                pts.append(uvz(cu + lu * c - lv * s, cv + lu * s + lv * c, zz))
        vs = [self.bm.verts.new(p) for p in pts]
        mi = self._mid(mat)
        mt = self._mid(mat_top or mat)
        for idxs, m in (((0, 3, 2, 1), mi), ((4, 5, 6, 7), mt),
                        ((0, 1, 5, 4), mi), ((2, 3, 7, 6), mi),
                        ((1, 2, 6, 5), mi), ((3, 0, 4, 7), mi)):
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = m

    def quad_uvz(self, p0, p1, p2, p3, mat):
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        return f

    def sign_uvz(self, p0, p1, p2, p3, mat, flip_u=False):
        f = self.quad_uvz(p0, p1, p2, p3, mat)
        uvs = ((1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)) if flip_u else ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def prism_uvz(self, pts_uv, z0, z1, mat, mat_top=None):
        n = len(pts_uv)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        bot = [self.bm.verts.new(uvz(u, v, z0)) for u, v in pts_uv]
        top = [self.bm.verts.new(uvz(u, v, z1)) for u, v in pts_uv]
        mi = self._mid(mat)
        mt = self._mid(mat_top or mat)
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mt
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            fs.material_index = mi

    def cyl_uvz(self, cu, cv, z0, z1, rad, mat, segs=12, r_top=None, smooth=False):
        rt = rad if r_top is None else r_top
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(uvz(cu + ca * rad, cv + sa * rad, z0)))
            top.append(self.bm.verts.new(uvz(cu + ca * rt, cv + sa * rt, z1)))
        mi = self._mid(mat)
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            fs.material_index = mi
            fs.smooth = smooth

    def cyl_axis_uvz(self, p0_uvz, p1_uvz, rad, mat, segs=8):
        a, b = uvz(*p0_uvz), uvz(*p1_uvz)
        d = b - a
        if d.length < 1e-5:
            return
        z_ax = d.normalized()
        ref = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = ref.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        r0, r1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * rad
            r0.append(self.bm.verts.new(a + off))
            r1.append(self.bm.verts.new(b + off))
        mi = self._mid(mat)
        fb = self.bm.faces.new(list(reversed(r0)))
        fb.material_index = mi
        ft = self.bm.faces.new(r1)
        ft.material_index = mi
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            fs.material_index = mi
            fs.smooth = True

    def slab_slope_uvz(self, top_pts_uvz, thickness, mat_top, mat_bot=None, mat_edge=None):
        n = len(top_pts_uvz)
        top = [self.bm.verts.new(uvz(*p)) for p in top_pts_uvz]
        bot = [self.bm.verts.new(uvz(p[0], p[1], p[2] - thickness)) for p in top_pts_uvz]
        mt = self._mid(mat_top)
        mb = self._mid(mat_bot or mat_top)
        me = self._mid(mat_edge or mat_top)
        ft = self.bm.faces.new(top)
        ft.material_index = mt
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mb
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            fs.material_index = me

    def sphere_uvz(self, cu, cv, cz, rx, ry, rz, mat, subdivs=2, smooth=True, yaw_deg=0.0):
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivs, radius=1.0)
        verts = ret["verts"]
        r = math.radians(yaw_deg)
        cy, sy = math.cos(r), math.sin(r)
        for v in verts:
            lx, ly, lz = v.co.x * rx, v.co.y * ry, v.co.z * rz
            v.co = uvz(cu + lx * cy - ly * sy, cv + lx * sy + ly * cy, cz + lz)
        mi = self._mid(mat)
        vset = set(verts)
        for f in self.bm.faces:
            if f.verts[0] in vset:
                f.material_index = mi
                f.smooth = smooth

    def finalize(self, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def add_invisible_area_light_uvz(coll, name, u, v, z, size_u, size_v, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_u
    ld.size_y = size_v
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    return lo
