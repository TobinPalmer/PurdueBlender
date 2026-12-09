"""Core constants, exact FID 524 world transform, and clean BMBuilder for R189 PVAB."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_purdue_village_administration_building_3faae6c"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"

ROOT = Path(__file__).resolve().parents[4]
BLEND_PATH = ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
BASE_DIR = ROOT / "audit" / ASSET_ID / "second_pass"
TEX_DIR = BASE_DIR / "textures"

# Exact Purdue GIS FID 524 principal orthonormal frame (verified to <=0.05m against all 14 vertices!)
CX = -869.692330
CY = -797.562046
THETA_DEG = 45.292851
_RAD = math.radians(THETA_DEG)
_CT = math.cos(_RAD)
_ST = math.sin(_RAD)

# Authoritative Building Envelope Dimensions (Local UV meters, verified via FID 524 + 2018 3DEP LiDAR)
# Main Warehouse & Shops Hall: u in [-33.84, +33.84] (67.68 m), v in [-15.56, +15.58] (31.14 m)
U_WH0, U_WH1 = -33.84, 33.84
U_NE_WALL = 29.84      # NE recessed loading dock wall (4.0m covered overhang to U_WH1!)
V_WH0, V_WH1 = -15.56, 15.58
Z_EAVE = 5.25          # 2018 3DEP LiDAR eaves (5.22-5.42 m)
Z_RIDGE = 6.35         # 2018 3DEP LiDAR ridge (6.23-6.47 m)

# NW Administrative Office Wing: u in [-3.70, +18.43] (22.13 m), v in [+15.58, +32.22] (16.64 m)
U_OF0, U_OF1 = -3.70, 18.43
V_OF0, V_OF1 = 15.58, 32.22
U_NOTCH = 16.30        # Recessed NE entrance vestibule wall (V4-V5)
V_NOTCH_N = 22.34      # V3 north edge of entrance notch
V_NOTCH_S = 20.33      # V4 chamfer vertex
Z_OF_ROOF = 4.02       # 2018 3DEP LiDAR office flat roof median = 4.02 m
Z_OF_PAR = 4.15        # Low horizontal office parapet
Z_OF_CEIL = 2.95       # Interior office acoustic grid ceiling (also bottom of pale ribbed fascia!)

# SW Raised Loading Dock Projection (V9-V10-V11-V12)
U_DK0, U_DK1 = -36.35, -33.84
V_DK0, V_DK1 = -3.95, 3.85
Z_DOCK = 1.05


def roof_z_wh(v: float) -> float:
    """Exact low-slope gable roof elevation for the Main Warehouse & Shops Hall at cross-coordinate v."""
    half_w = 0.5 * (V_WH1 - V_WH0)
    return Z_RIDGE - (Z_RIDGE - Z_EAVE) * min(1.0, abs(v) / half_w)


def W(u: float, v: float, z: float) -> Vector:
    """Transform local PVAB (u=SW->NE, v=SE->NW, z) into WORLD Purdue campus coordinates."""
    return Vector((CX + u * _CT - v * _ST, CY + u * _ST + v * _CT, z))


class BMBuilder:
    """Fast multi-material bmesh builder with exact outward CCW winding and true face-normal box UVs."""

    def __init__(self, name: str, mats: dict):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = mats
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mkey: str) -> int:
        if mkey not in self.mat_idx:
            self.mat_idx[mkey] = len(self.mat_list)
            self.mat_list.append(self.mats[mkey])
        return self.mat_idx[mkey]

    def quad(self, p0, p1, p2, p3, mkey: str, uv_scale: float = 1.0, explicit_uv=None):
        verts = [self.bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._mi(mkey)
        if explicit_uv is not None:
            for lp, uv in zip(f.loops, explicit_uv):
                lp[self.uv_layer].uv = uv
        else:
            # Compute local face normal directly (never rely on un-updated f.normal!)
            a = Vector(p1) - Vector(p0)
            b = Vector(p2) - Vector(p0)
            n = a.cross(b)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp, p in zip(f.loops, (p0, p1, p2, p3)):
                if az >= ax and az >= ay:
                    lp[self.uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
                elif ax >= ay:
                    lp[self.uv_layer].uv = (p[1] * uv_scale, p[2] * uv_scale)
                else:
                    lp[self.uv_layer].uv = (p[0] * uv_scale, p[2] * uv_scale)
        return f

    def tri(self, p0, p1, p2, mkey: str, uv_scale: float = 1.0):
        verts = [self.bm.verts.new(W(*p)) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._mi(mkey)
        a = Vector(p1) - Vector(p0)
        b = Vector(p2) - Vector(p0)
        n = a.cross(b)
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp, p in zip(f.loops, (p0, p1, p2)):
            if az >= ax and az >= ay:
                lp[self.uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
            elif ax >= ay:
                lp[self.uv_layer].uv = (p[1] * uv_scale, p[2] * uv_scale)
            else:
                lp[self.uv_layer].uv = (p[0] * uv_scale, p[2] * uv_scale)
        return f

    def sign_quad(self, p0, p1, p2, p3, mkey: str):
        return self.quad(p0, p1, p2, p3, mkey, explicit_uv=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    def box(self, u0, u1, v0, v1, z0, z1, mkey: str, uv_scale: float = 1.0, skip=()):
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        if "z-" not in skip:
            self.quad((u0, v0, z0), (u0, v1, z0), (u1, v1, z0), (u1, v0, z0), mkey, uv_scale)
        if "z+" not in skip:
            self.quad((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1), mkey, uv_scale)
        if "v-" not in skip:
            self.quad((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1), mkey, uv_scale)
        if "v+" not in skip:
            self.quad((u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1), mkey, uv_scale)
        if "u-" not in skip:
            self.quad((u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1), mkey, uv_scale)
        if "u+" not in skip:
            self.quad((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1), mkey, uv_scale)

    def rot_box(self, cu, cv, z0, z1, lu, lv, yaw_deg, mkey: str, uv_scale: float = 1.0):
        r = math.radians(yaw_deg)
        c, s = math.cos(r), math.sin(r)
        hu, hv = 0.5 * lu, 0.5 * lv
        pts = []
        for su, sv in ((-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)):
            pts.append((cu + su * c - sv * s, cv + su * s + sv * c))
        p0, p1, p2, p3 = pts
        self.quad((*p0, z0), (*p3, z0), (*p2, z0), (*p1, z0), mkey, uv_scale)
        self.quad((*p0, z1), (*p1, z1), (*p2, z1), (*p3, z1), mkey, uv_scale)
        self.quad((*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1), mkey, uv_scale)
        self.quad((*p1, z0), (*p2, z0), (*p2, z1), (*p1, z1), mkey, uv_scale)
        self.quad((*p2, z0), (*p3, z0), (*p3, z1), (*p2, z1), mkey, uv_scale)
        self.quad((*p3, z0), (*p0, z0), (*p0, z1), (*p3, z1), mkey, uv_scale)

    def cyl_z(self, cu, cv, z0, z1, rad, mkey: str, segs: int = 12, cap_top=True, cap_bot=True):
        ring0 = []
        ring1 = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            u = cu + rad * math.cos(a)
            v = cv + rad * math.sin(a)
            ring0.append(self.bm.verts.new(W(u, v, z0)))
            ring1.append(self.bm.verts.new(W(u, v, z1)))
        mi = self._mi(mkey)
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = self.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
        if cap_top:
            try:
                f = self.bm.faces.new(tuple(ring1))
                f.material_index = mi
            except ValueError:
                pass
        if cap_bot:
            try:
                f = self.bm.faces.new(tuple(reversed(ring0)))
                f.material_index = mi
            except ValueError:
                pass

    def cyl_axis(self, p_a, p_b, rad, mkey: str, segs: int = 12):
        """Arbitrary-axis cylinder from local (u,v,z) p_a to p_b."""
        va, vb = Vector(p_a), Vector(p_b)
        d = vb - va
        if d.length < 1e-5:
            return
        zax = d.normalized()
        up = Vector((0, 0, 1)) if abs(zax.z) < 0.9 else Vector((1, 0, 0))
        xax = up.cross(zax).normalized()
        yax = zax.cross(xax).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = xax * (rad * math.cos(a)) + yax * (rad * math.sin(a))
            r0.append(self.bm.verts.new(W(*(va + off))))
            r1.append(self.bm.verts.new(W(*(vb + off))))
        mi = self._mi(mkey)
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
        try:
            self.bm.faces.new(tuple(r1)).material_index = mi
            self.bm.faces.new(tuple(reversed(r0))).material_index = mi
        except ValueError:
            pass

    def finalize(self, coll):
        self.bm.normal_update()
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def add_invisible_area_light(coll, name, u, v, z, energy=160.0, sx=1.2, sy=0.6, color=(1.0, 0.97, 0.92)):
    """Native Cycles AREA light strictly invisible to camera/glossy/transmission/scatter."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    lo = bpy.data.objects.new(name, ld)
    lo.location = W(u, v, z)
    lo.rotation_euler = (0.0, 0.0, _RAD)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    coll.objects.link(lo)
    return lo
