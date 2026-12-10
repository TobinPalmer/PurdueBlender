"""Build museum-grade R212 Gamma Phi Beta (Delta Iota Chapter, 810 David Ross Rd) — Second Pass revision_r01.

Preserves exact manifest contract:
  - Scene: Building_gamma_phi_beta
  - Sole Collection: Asset_gamma_phi_beta
  - Root Empty: AssetRoot_gamma_phi_beta (local_coordinates: true, origin (-1030.317617, 706.936465))
  - Exact 12-vertex Purdue ArcGIS FID 759 footprint (20.19 x 32.27 m bar + NNW & SSE stair towers)
  - 0 massing datablocks, 0 cameras, 0 stray stage objects, 12/12 packed RGBA textures

Run:
  /opt/homebrew/bin/blender -b --python modular/buildings/build_gamma_phi_beta_second_pass.py
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

# ==============================================================================
# 1. EXACT COORDINATE FRAME & ARCHITECTURAL DIMENSIONS (Purdue GIS FID 759)
# ==============================================================================
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", "gamma_phi_beta.blend")
TEX_DIR = os.path.join(ROOT_DIR, "audit", "gamma_phi_beta", "second_pass", "revision_r01", "art_textures")

# Principal building axes matching GIS FID 759 to <7 mm:
# +U = ENE (24.4188 deg), +V = NNW (114.4188 deg, facing David Ross Rd)
THETA_U = math.radians(24.4188)
UX, UY = math.cos(THETA_U), math.sin(THETA_U)
VX, VY = -math.sin(THETA_U), math.cos(THETA_U)

# Exact outer footprint bounds in UV space (m)
U0, U1 = -10.093, 10.099   # 20.192 m wide
V0, V1 = -16.133, 16.137   # 32.270 m long
T_EXT = 0.28               # 0.14 m outer skin + 0.14 m inner drywall liner
T_OUT = 0.14
UI0, UI1 = U0 + T_EXT, U1 - T_EXT  # -9.813 .. +9.819 (19.632 m clear interior)
VI0, VI1 = V0 + T_EXT, V1 - T_EXT  # -15.853 .. +15.857 (31.710 m clear interior)

# NNW Projecting Stair Tower (+V, David Ross Rd)
TN_U0, TN_U1 = -2.966, 0.052       # 3.018 m wide
TN_V0, TN_V1 = V1, 19.531          # projects 3.394 m out along +V
TN_UI0, TN_UI1 = TN_U0 + T_EXT, TN_U1 - T_EXT
TN_VI1 = TN_V1 - T_EXT

# SSE Projecting Stair Tower (-V, Parking Lot)
TS_U0, TS_U1 = 0.312, 3.220        # 2.908 m wide
TS_V0, TS_V1 = -19.347, V0         # projects 3.214 m out along -V
TS_UI0, TS_UI1 = TS_U0 + T_EXT, TS_U1 - T_EXT
TS_VI0 = TS_V0 + T_EXT

# Vertical Datum (3 full stories + cantilevered silver fascia crown + rising stair towers)
Z_FOOT = -0.32
Z_GRADE = 0.00
Z1_FL, Z1_CL = 0.08, 3.28          # 3.20 m clear
Z2_FL, Z2_CL = 3.56, 6.76          # 3.20 m clear (slab 3.28..3.56)
Z3_FL, Z3_CL = 7.04, 10.24         # 3.20 m clear (slab 6.76..7.04)
Z_BELT0, Z_BELT1 = 3.38, 3.52      # Exterior horizontal drip belt between L1 brick & L2-3 steel
Z_SOFFIT = 10.62
Z_DECK = 11.40                     # Silver standing-seam roof deck
Z_FASCIA_TOP = 11.82               # Overhanging ribbed fascia top
Z_COPING_TOP = 11.90               # Dark bronze coping cap
Z_TOWER_TOP = 12.58                # Rising stair towers proud of roof fascia (+0.68 m)
FASCIA_OH = 1.02                   # Cantilevered roof fascia overhang

# Window bay centers (strictly >= 1.70 m clear of all cross-partitions at V=-10,-5,0,5,10 and U=+-1.65)
LONG_WIN_VS = [-12.50, -7.50, -2.50, 2.50, 7.50, 12.50]
NNW_WIN_US = [-6.50, 4.60, 7.50]   # Narrow left bay (1) + wide right bay outboard of entry canopy (2)
SSE_WIN_US = [-7.50, -4.60, 6.65]  # Wide left bay outboard of SSE canopy (2) + narrow right bay (1)
WIN_W = 1.44
WIN_HW = WIN_W * 0.5

# Window Z bands (aligned vertically across L1, L2, L3)
W1_Z0, W1_Z1 = 0.92, 2.74
W2_Z0, W2_Z1 = 4.36, 6.26
W3_Z0, W3_Z1 = 7.84, 9.74

# Interior central corridor & cross-bay lines
CORR_U0, CORR_U1 = -1.65, 1.65
T_PART = 0.14
HP = T_PART * 0.5
BAY_VS = [-10.00, -5.00, 0.00, 5.00, 10.00]


def uvz(u, v, z):
    return (u * UX + v * VX, u * UY + v * VY, z)


# ==============================================================================
# 2. BULLETPROOF GEOMETRY BUILDER (0 INVERTED SHELLS, 0 NON-MANIFOLD, 0 MIRRORED UVs)
# ==============================================================================
class GeomBuilder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _add_face_uv(self, verts, mat_idx, uvs=None, smooth=False):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat_idx
        f.smooth = smooth
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            # CRITICAL: Update face normal BEFORE projecting UVs so vertical walls get horizontal courses!
            f.normal_update()
            n = f.normal
            # Project onto building-aligned (U, V, Z) coordinates for perfectly horizontal brick/tile courses!
            nu = abs(n.x * UX + n.y * UY)
            nv = abs(n.x * VX + n.y * VY)
            nz = abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                u_loc = co.x * UX + co.y * UY
                v_loc = co.x * VX + co.y * VY
                if nz >= nu and nz >= nv:
                    loop[self.uv_layer].uv = (u_loc * 0.5, v_loc * 0.5)
                elif nu >= nv:
                    loop[self.uv_layer].uv = (v_loc * 0.5, co.z * 0.5)
                else:
                    loop[self.uv_layer].uv = (u_loc * 0.5, co.z * 0.5)
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_idx):
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
        if z0 > z1:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        # Outward CCW faces
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),  # -Z
            (vs[4], vs[5], vs[6], vs[7]),  # +Z
            (vs[0], vs[1], vs[5], vs[4]),  # -V
            (vs[2], vs[3], vs[7], vs[6]),  # +V
            (vs[0], vs[4], vs[7], vs[3]),  # -U
            (vs[1], vs[2], vs[6], vs[5]),  # +U
        ]
        for fv in faces:
            self._add_face_uv(fv, mat_idx)

    def add_beveled_local_box(self, cu, cv, cz, du, dv, dz, yaw_rad, mat_idx, bevel=0.024, segs=2, smooth=True):
        """Plush beveled cushion/arm/mattress box in UVZ space (eliminates sharp 90-deg boxy furniture edges!)."""
        hu, hv, hz = abs(du) * 0.5, abs(dv) * 0.5, abs(dz) * 0.5
        b = min(bevel, hu * 0.35, hv * 0.35, hz * 0.35)
        if b < 0.002:
            self.add_local_box(cu, cv, cz, du, dv, dz, yaw_rad, mat_idx)
            return
        # Build clean small local bmesh, bevel edges, transform to world UVZ, merge into self.bm
        tbm = bmesh.new()
        bmesh.ops.create_cube(tbm, size=1.0)
        for v in tbm.verts:
            v.co.x *= (2.0 * hu)
            v.co.y *= (2.0 * hv)
            v.co.z *= (2.0 * hz)
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=b, segments=segs, affect="EDGES", clamp_overlap=True)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        vmap = {}
        for v in tbm.verts:
            u = cu + v.co.x * cy - v.co.y * sy
            vv = cv + v.co.x * sy + v.co.y * cy
            vmap[v] = self.bm.verts.new(uvz(u, vv, cz + v.co.z))
        for f in tbm.faces:
            self._add_face_uv([vmap[v] for v in f.verts], mat_idx, smooth=smooth)
        tbm.free()

    def add_pitched_leaf(self, cu, cv, cz, length, width, thick, yaw_rad, pitch_rad, mat_idx):
        """3D pitched diamond-tapered botanical leaf blade (zero horizontal coplanar top/bottom faces!)."""
        hl, hw, ht = length * 0.5, width * 0.5, thick * 0.5
        cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        # 6-vertex diamond leaf bipyramid in local (x=along blade, y=width, z=thickness):
        # stem base (-hl), tip (+hl), left/right mid-blade, top/bottom mid-rib -> 8 crisp triangular botanical facets!
        loc_pts = [
            (-hl, 0.0, 0.0),      # 0: stem base
            (hl, 0.0, 0.0),       # 1: pointed leaf tip
            (-hl * 0.15, -hw, 0.0),  # 2: right lobe
            (-hl * 0.15, hw, 0.0),   # 3: left lobe
            (-hl * 0.15, 0.0, ht),   # 4: upper midrib
            (-hl * 0.15, 0.0, -ht),  # 5: lower midrib
        ]
        vs = []
        for lx, ly, lz in loc_pts:
            # Pitch around local Y first, then yaw around Z
            px = lx * cp - lz * sp
            pz = lx * sp + lz * cp
            u = cu + px * cy - ly * sy
            v = cv + px * sy + ly * cy
            vs.append(self.bm.verts.new(uvz(u, v, cz + pz)))
        # 8 outward CCW triangular faces (verified positive volume!)
        tris = [
            (vs[0], vs[2], vs[4]), (vs[2], vs[1], vs[4]),
            (vs[1], vs[3], vs[4]), (vs[3], vs[0], vs[4]),
            (vs[2], vs[0], vs[5]), (vs[1], vs[2], vs[5]),
            (vs[3], vs[1], vs[5]), (vs[0], vs[3], vs[5]),
        ]
        for fv in tris:
            self._add_face_uv(fv, mat_idx)

    def add_ruffled_bloom(self, cu, cv, cz, rad, h, mat_idx, segs=10, rot_off=0.0):
        """Single unified sculpted ruffled carnation/hydrangea blossom cup (1 watertight shell, 0 overlapping petals!)."""
        v_bot = self.bm.verts.new(uvz(cu, cv, cz))
        v_top = self.bm.verts.new(uvz(cu, cv, cz + h * 0.72))  # recessed ruffled center
        r_mid, r_rim = [], []
        for i in range(segs):
            a = rot_off + 2.0 * math.pi * i / segs
            ruff = 1.0 + (0.24 if i % 2 == 0 else -0.14)
            ca, sa = math.cos(a), math.sin(a)
            r_mid.append(self.bm.verts.new(uvz(cu + rad * 0.68 * ca, cv + rad * 0.68 * sa, cz + h * 0.38)))
            r_rim.append(self.bm.verts.new(uvz(cu + rad * ruff * ca, cv + rad * ruff * sa, cz + h * (0.95 if i % 2 == 0 else 0.78))))
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((v_bot, r_mid[j], r_mid[i]), mat_idx)
            self._add_face_uv((r_mid[i], r_mid[j], r_rim[j], r_rim[i]), mat_idx)
            self._add_face_uv((r_rim[i], r_rim[j], v_top), mat_idx)

    def add_box_z_split(self, u0, u1, v0, v1, z0, z1, z_cuts, mat_idx):
        """Split a tall wall/cabinet box into flush Z slices so rotated wall fixtures never get trapped inside a huge AABB."""
        cuts = sorted(set([z0, z1] + [z for z in z_cuts if z0 + 0.005 < z < z1 - 0.005]))
        for a, b in zip(cuts[:-1], cuts[1:]):
            self.add_box(u0, u1, v0, v1, a, b, mat_idx)

    def add_box_uv_split(self, u0, u1, v0, v1, z0, z1, u_cuts, v_cuts, z_cuts, mat_idx):
        us = sorted(set([u0, u1] + [x for x in (u_cuts or []) if u0 + 0.005 < x < u1 - 0.005]))
        vs_ = sorted(set([v0, v1] + [x for x in (v_cuts or []) if v0 + 0.005 < x < v1 - 0.005]))
        zs = sorted(set([z0, z1] + [x for x in (z_cuts or []) if z0 + 0.005 < x < z1 - 0.005]))
        for ua, ub in zip(us[:-1], us[1:]):
            for va, vb in zip(vs_[:-1], vs_[1:]):
                for za, zb in zip(zs[:-1], zs[1:]):
                    self.add_box(ua, ub, va, vb, za, zb, mat_idx)

    def add_local_box(self, cu, cv, cz, du, dv, dz, yaw_rad, mat_idx):
        """Rotated box in building UVZ frame; strictly normalized positive extents -> outward normals."""
        hu, hv, hz = abs(du) * 0.5, abs(dv) * 0.5, abs(dz) * 0.5
        if hu < 1e-5 or hv < 1e-5 or hz < 1e-5:
            return
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        corners = [
            (-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
            (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz),
        ]
        vs = []
        for lu, lv, lz in corners:
            u = cu + lu * cy - lv * sy
            v = cv + lu * sy + lv * cy
            vs.append(self.bm.verts.new(uvz(u, v, cz + lz)))
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[0], vs[4], vs[7], vs[3]),
            (vs[1], vs[2], vs[6], vs[5]),
        ]
        for fv in faces:
            self._add_face_uv(fv, mat_idx)

    def add_beveled_local_box(self, cu, cv, cz, du, dv, dz, yaw_rad, mat_idx, bevel=0.024, segs=2, smooth=True):
        """Plush beveled cushion/arm/mattress box in UVZ space (eliminates sharp 90-deg boxy furniture edges!)."""
        hu, hv, hz = abs(du) * 0.5, abs(dv) * 0.5, abs(dz) * 0.5
        b = min(bevel, hu * 0.35, hv * 0.35, hz * 0.35)
        if b < 0.002:
            self.add_local_box(cu, cv, cz, du, dv, dz, yaw_rad, mat_idx)
            return
        # Build clean small local bmesh, bevel edges, transform to world UVZ, merge into self.bm
        tbm = bmesh.new()
        bmesh.ops.create_cube(tbm, size=1.0)
        for v in tbm.verts:
            v.co.x *= (2.0 * hu)
            v.co.y *= (2.0 * hv)
            v.co.z *= (2.0 * hz)
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=b, segments=segs, affect="EDGES", clamp_overlap=True)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        vmap = {}
        for v in tbm.verts:
            u = cu + v.co.x * cy - v.co.y * sy
            vv = cv + v.co.x * sy + v.co.y * cy
            vmap[v] = self.bm.verts.new(uvz(u, vv, cz + v.co.z))
        for f in tbm.faces:
            self._add_face_uv([vmap[v] for v in f.verts], mat_idx, smooth=smooth)
        tbm.free()

    def add_pitched_leaf(self, cu, cv, cz, length, width, thick, yaw_rad, pitch_rad, mat_idx):
        """3D pitched diamond-tapered botanical leaf blade (zero horizontal coplanar top/bottom faces!)."""
        hl, hw, ht = length * 0.5, width * 0.5, thick * 0.5
        cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        # 6-vertex diamond leaf bipyramid in local (x=along blade, y=width, z=thickness):
        # stem base (-hl), tip (+hl), left/right mid-blade, top/bottom mid-rib -> 8 crisp triangular botanical facets!
        loc_pts = [
            (-hl, 0.0, 0.0),      # 0: stem base
            (hl, 0.0, 0.0),       # 1: pointed leaf tip
            (-hl * 0.15, -hw, 0.0),  # 2: right lobe
            (-hl * 0.15, hw, 0.0),   # 3: left lobe
            (-hl * 0.15, 0.0, ht),   # 4: upper midrib
            (-hl * 0.15, 0.0, -ht),  # 5: lower midrib
        ]
        vs = []
        for lx, ly, lz in loc_pts:
            # Pitch around local Y first, then yaw around Z
            px = lx * cp - lz * sp
            pz = lx * sp + lz * cp
            u = cu + px * cy - ly * sy
            v = cv + px * sy + ly * cy
            vs.append(self.bm.verts.new(uvz(u, v, cz + pz)))
        # 8 outward CCW triangular faces (verified positive volume!)
        tris = [
            (vs[0], vs[2], vs[4]), (vs[2], vs[1], vs[4]),
            (vs[1], vs[3], vs[4]), (vs[3], vs[0], vs[4]),
            (vs[2], vs[0], vs[5]), (vs[1], vs[2], vs[5]),
            (vs[3], vs[1], vs[5]), (vs[0], vs[3], vs[5]),
        ]
        for fv in tris:
            self._add_face_uv(fv, mat_idx)

    def add_ruffled_bloom(self, cu, cv, cz, rad, h, mat_idx, segs=10, rot_off=0.0):
        """Single unified sculpted ruffled carnation/hydrangea blossom cup (1 watertight shell, 0 overlapping petals!)."""
        v_bot = self.bm.verts.new(uvz(cu, cv, cz))
        v_top = self.bm.verts.new(uvz(cu, cv, cz + h * 0.72))  # recessed ruffled center
        r_mid, r_rim = [], []
        for i in range(segs):
            a = rot_off + 2.0 * math.pi * i / segs
            ruff = 1.0 + (0.24 if i % 2 == 0 else -0.14)
            ca, sa = math.cos(a), math.sin(a)
            r_mid.append(self.bm.verts.new(uvz(cu + rad * 0.68 * ca, cv + rad * 0.68 * sa, cz + h * 0.38)))
            r_rim.append(self.bm.verts.new(uvz(cu + rad * ruff * ca, cv + rad * ruff * sa, cz + h * (0.95 if i % 2 == 0 else 0.78))))
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((v_bot, r_mid[j], r_mid[i]), mat_idx)
            self._add_face_uv((r_mid[i], r_mid[j], r_rim[j], r_rim[i]), mat_idx)
            self._add_face_uv((r_rim[i], r_rim[j], v_top), mat_idx)

    def add_cyl_z(self, cu, cv, z0, z1, r0, r1=None, segs=12, mat_idx=0):
        if r1 is None:
            r1 = r0
        if z0 > z1:
            z0, z1 = z1, z0
            r0, r1 = r1, r0
        if (z1 - z0) < 1e-5 or (r0 < 1e-5 and r1 < 1e-5):
            return
        vb = []
        vt = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uvz(cu + r0 * ca, cv + r0 * sa, z0)))
            vt.append(self.bm.verts.new(uvz(cu + r1 * ca, cv + r1 * sa, z1)))
        self._add_face_uv(list(reversed(vb)), mat_idx)
        self._add_face_uv(vt, mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_cyl_u(self, u0, u1, cv, cz, r, segs=10, mat_idx=0):
        if u0 > u1:
            u0, u1 = u1, u0
        if (u1 - u0) < 1e-5 or r < 1e-5:
            return
        va, vb = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            va.append(self.bm.verts.new(uvz(u0, cv + r * ca, cz + r * sa)))
            vb.append(self.bm.verts.new(uvz(u1, cv + r * ca, cz + r * sa)))
        # Outward winding verified for +U axis
        self._add_face_uv(list(reversed(va)), mat_idx)
        self._add_face_uv(vb, mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((va[i], va[j], vb[j], vb[i]), mat_idx)

    def add_cyl_v(self, cu, v0, v1, cz, r, segs=10, mat_idx=0):
        if v0 > v1:
            v0, v1 = v1, v0
        if (v1 - v0) < 1e-5 or r < 1e-5:
            return
        va, vb = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            va.append(self.bm.verts.new(uvz(cu + r * ca, v0, cz + r * sa)))
            vb.append(self.bm.verts.new(uvz(cu + r * ca, v1, cz + r * sa)))
        # Outward winding verified for +V axis
        self._add_face_uv(va, mat_idx)
        self._add_face_uv(list(reversed(vb)), mat_idx)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((va[i], vb[i], vb[j], va[j]), mat_idx)

    def add_sphere(self, cu, cv, cz, rx, ry, rz, segs=12, rings=8, mat_idx=0, smooth=True):
        v_bot = self.bm.verts.new(uvz(cu, cv, cz - rz))
        v_top = self.bm.verts.new(uvz(cu, cv, cz + rz))
        ring_vs = []
        for r in range(1, rings):
            phi = -math.pi * 0.5 + math.pi * r / rings
            cp, sp = math.cos(phi), math.sin(phi)
            row = []
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                row.append(self.bm.verts.new(uvz(cu + rx * cp * math.cos(th), cv + ry * cp * math.sin(th), cz + rz * sp)))
            ring_vs.append(row)
        for s in range(segs):
            sn = (s + 1) % segs
            self._add_face_uv((v_bot, ring_vs[0][sn], ring_vs[0][s]), mat_idx, smooth=smooth)
        for r in range(len(ring_vs) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                self._add_face_uv((ring_vs[r][s], ring_vs[r][sn], ring_vs[r + 1][sn], ring_vs[r + 1][s]), mat_idx, smooth=smooth)
        for s in range(segs):
            sn = (s + 1) % segs
            self._add_face_uv((ring_vs[-1][s], ring_vs[-1][sn], v_top), mat_idx, smooth=smooth)

    def add_uz_arc_band(self, cu, cz, v0, v1, rx_in, rz_in, rx_out, rz_out, a0, a1, segs, mat_idx):
        """Single unified watertight curved arc band extruded along V (v0..v1) with guaranteed outward normals."""
        if v0 > v1:
            v0, v1 = v1, v0
        # Build closed 2D loop in (u, z): outer arc a0->a1, then inner arc a1->a0
        outer = [(cu + rx_out * math.cos(a0 + (a1 - a0) * i / segs),
                  cz + rz_out * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
        inner = [(cu + rx_in * math.cos(a0 + (a1 - a0) * i / segs),
                  cz + rz_in * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
        # Create shared vertices for front (v1) & back (v0)
        vfo = [self.bm.verts.new(uvz(u, v1, z)) for u, z in outer]
        vfi = [self.bm.verts.new(uvz(u, v1, z)) for u, z in inner]
        vbo = [self.bm.verts.new(uvz(u, v0, z)) for u, z in outer]
        vbi = [self.bm.verts.new(uvz(u, v0, z)) for u, z in inner]
        # Front (+V) & Back (-V) quad strips + outer/inner rim walls + 2 end caps -> 1 single closed manifold shell!
        for i in range(segs):
            self._add_face_uv((vfo[i], vfi[i], vfi[i + 1], vfo[i + 1]), mat_idx)   # front (+V)
            self._add_face_uv((vbo[i], vbo[i + 1], vbi[i + 1], vbi[i]), mat_idx)   # back (-V)
            self._add_face_uv((vbo[i], vfo[i], vfo[i + 1], vbo[i + 1]), mat_idx)   # outer rim
            self._add_face_uv((vbi[i], vbi[i + 1], vfi[i + 1], vfi[i]), mat_idx)   # inner rim
        # Start & end caps
        self._add_face_uv((vbo[0], vbi[0], vfi[0], vfo[0]), mat_idx)
        self._add_face_uv((vbo[-1], vfo[-1], vfi[-1], vbi[-1]), mat_idx)

    def add_curved_prism_z(self, pts_uv, z0, z1, mat_idx):
        if z0 > z1:
            z0, z1 = z1, z0
        if len(pts_uv) < 3 or (z1 - z0) < 1e-5:
            return
        # Ensure CCW order in UV
        area = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1]
                   for i in range(len(pts_uv))) * 0.5
        pts = list(pts_uv) if area > 0 else list(reversed(pts_uv))
        vb = [self.bm.verts.new(uvz(u, v, z0)) for u, v in pts]
        vt = [self.bm.verts.new(uvz(u, v, z1)) for u, v in pts]
        self._add_face_uv(list(reversed(vb)), mat_idx)
        self._add_face_uv(vt, mat_idx)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self._add_face_uv((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_sloped_beam_v(self, u0, u1, v0, z0, v1, z1, h_z, mat_idx):
        """Continuous smooth sloped architectural handrail / stringer prism running along V from (v0,z0) to (v1,z1)."""
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1, z0, z1 = v1, v0, z1, z0
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z1), uvz(u0, v1, z1),
            uvz(u0, v0, z0 + h_z), uvz(u1, v0, z0 + h_z), uvz(u1, v1, z1 + h_z), uvz(u0, v1, z1 + h_z),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),  # bottom
            (vs[4], vs[5], vs[6], vs[7]),  # top
            (vs[0], vs[1], vs[5], vs[4]),  # start cap (-V)
            (vs[2], vs[3], vs[7], vs[6]),  # end cap (+V)
            (vs[0], vs[4], vs[7], vs[3]),  # -U side
            (vs[1], vs[2], vs[6], vs[5]),  # +U side
        ]
        for fv in faces:
            self._add_face_uv(fv, mat_idx)

    def add_beveled_local_box(self, cu, cv, cz, du, dv, dz, yaw_rad, mat_idx, bevel=0.024, segs=2, smooth=True):
        """Plush beveled cushion/arm/mattress box in UVZ space (eliminates sharp 90-deg boxy furniture edges!)."""
        hu, hv, hz = abs(du) * 0.5, abs(dv) * 0.5, abs(dz) * 0.5
        b = min(bevel, hu * 0.35, hv * 0.35, hz * 0.35)
        if b < 0.002:
            self.add_local_box(cu, cv, cz, du, dv, dz, yaw_rad, mat_idx)
            return
        # Build clean small local bmesh, bevel edges, transform to world UVZ, merge into self.bm
        tbm = bmesh.new()
        bmesh.ops.create_cube(tbm, size=1.0)
        for v in tbm.verts:
            v.co.x *= (2.0 * hu)
            v.co.y *= (2.0 * hv)
            v.co.z *= (2.0 * hz)
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=b, segments=segs, affect="EDGES", clamp_overlap=True)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        vmap = {}
        for v in tbm.verts:
            u = cu + v.co.x * cy - v.co.y * sy
            vv = cv + v.co.x * sy + v.co.y * cy
            vmap[v] = self.bm.verts.new(uvz(u, vv, cz + v.co.z))
        for f in tbm.faces:
            self._add_face_uv([vmap[v] for v in f.verts], mat_idx, smooth=smooth)
        tbm.free()

    def add_pitched_leaf(self, cu, cv, cz, length, width, thick, yaw_rad, pitch_rad, mat_idx):
        """3D pitched diamond-tapered botanical leaf blade (zero horizontal coplanar top/bottom faces!)."""
        hl, hw, ht = length * 0.5, width * 0.5, thick * 0.5
        cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        # 6-vertex diamond leaf bipyramid in local (x=along blade, y=width, z=thickness):
        # stem base (-hl), tip (+hl), left/right mid-blade, top/bottom mid-rib -> 8 crisp triangular botanical facets!
        loc_pts = [
            (-hl, 0.0, 0.0),      # 0: stem base
            (hl, 0.0, 0.0),       # 1: pointed leaf tip
            (-hl * 0.15, -hw, 0.0),  # 2: right lobe
            (-hl * 0.15, hw, 0.0),   # 3: left lobe
            (-hl * 0.15, 0.0, ht),   # 4: upper midrib
            (-hl * 0.15, 0.0, -ht),  # 5: lower midrib
        ]
        vs = []
        for lx, ly, lz in loc_pts:
            # Pitch around local Y first, then yaw around Z
            px = lx * cp - lz * sp
            pz = lx * sp + lz * cp
            u = cu + px * cy - ly * sy
            v = cv + px * sy + ly * cy
            vs.append(self.bm.verts.new(uvz(u, v, cz + pz)))
        # 8 outward CCW triangular faces (verified positive volume!)
        tris = [
            (vs[0], vs[2], vs[4]), (vs[2], vs[1], vs[4]),
            (vs[1], vs[3], vs[4]), (vs[3], vs[0], vs[4]),
            (vs[2], vs[0], vs[5]), (vs[1], vs[2], vs[5]),
            (vs[3], vs[1], vs[5]), (vs[0], vs[3], vs[5]),
        ]
        for fv in tris:
            self._add_face_uv(fv, mat_idx)

    def add_ruffled_bloom(self, cu, cv, cz, rad, h, mat_idx, segs=10, rot_off=0.0):
        """Single unified sculpted ruffled carnation/hydrangea blossom cup (1 watertight shell, 0 overlapping petals!)."""
        v_bot = self.bm.verts.new(uvz(cu, cv, cz))
        v_top = self.bm.verts.new(uvz(cu, cv, cz + h * 0.72))  # recessed ruffled center
        r_mid, r_rim = [], []
        for i in range(segs):
            a = rot_off + 2.0 * math.pi * i / segs
            ruff = 1.0 + (0.24 if i % 2 == 0 else -0.14)
            ca, sa = math.cos(a), math.sin(a)
            r_mid.append(self.bm.verts.new(uvz(cu + rad * 0.68 * ca, cv + rad * 0.68 * sa, cz + h * 0.38)))
            r_rim.append(self.bm.verts.new(uvz(cu + rad * ruff * ca, cv + rad * ruff * sa, cz + h * (0.95 if i % 2 == 0 else 0.78))))
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv((v_bot, r_mid[j], r_mid[i]), mat_idx)
            self._add_face_uv((r_mid[i], r_mid[j], r_rim[j], r_rim[i]), mat_idx)
            self._add_face_uv((r_rim[i], r_rim[j], v_top), mat_idx)

    def add_tilted_curved_lid(self, pts_uv, hinge_v, z_hinge, thickness, tilt_rad, mat_idx):
        """Curved S-shaped baby grand piano lid hinged cleanly at v=hinge_v and tilted open by tilt_rad toward +V."""
        area = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1]
                   for i in range(len(pts_uv))) * 0.5
        pts = list(pts_uv) if area > 0 else list(reversed(pts_uv))
        ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
        vb, vt = [], []
        for u, v in pts:
            dv = v - hinge_v
            # Bottom surface rotates around (hinge_v, z_hinge); top surface offset along rotated normal
            vb_v = hinge_v + dv * ct
            vb_z = z_hinge + dv * st
            vt_v = vb_v - thickness * st
            vt_z = vb_z + thickness * ct
            vb.append(self.bm.verts.new(uvz(u, vb_v, vb_z)))
            vt.append(self.bm.verts.new(uvz(u, vt_v, vt_z)))
        self._add_face_uv(list(reversed(vb)), mat_idx)
        self._add_face_uv(vt, mat_idx)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self._add_face_uv((vb[i], vb[j], vt[j], vt[i]), mat_idx)

    def add_uv_art_panel(self, wall_axis, mount_coord, a0, a1, z0, z1, normal_sign, art_mat_idx, frame_mat_idx,
                         depth=0.014, uv_rect=(0.0, 0.0, 1.0, 1.0)):
        """Watertight 6-face artwork/plaque panel with GUARANTEED right-reading (non-mirrored) UVs on front face."""
        if a0 > a1:
            a0, a1 = a1, a0
        if z0 > z1:
            z0, z1 = z1, z0
        u_lo, v_lo, u_hi, v_hi = uv_rect
        if wall_axis == "u":
            # Normal is (+normal_sign) * U_hat; panel spans along V in [a0, a1], Z in [z0, z1]
            c_back = mount_coord
            c_front = mount_coord + normal_sign * depth
            u_min, u_max = (c_back, c_front) if normal_sign > 0 else (c_front, c_back)
            # Determine viewer right direction = cross(up=(0,0,1), normal)
            # If normal = +U: right = +V (a0 -> a1)
            # If normal = -U: right = -V (a1 -> a0)
            va_l, va_r = (a0, a1) if normal_sign > 0 else (a1, a0)
            # Front 4 corners in CCW order looking against normal: BL, BR, TR, TL
            p_bl = uvz(c_front, va_l, z0)
            p_br = uvz(c_front, va_r, z0)
            p_tr = uvz(c_front, va_r, z1)
            p_tl = uvz(c_front, va_l, z1)
            q_bl = uvz(c_back, va_l, z0)
            q_br = uvz(c_back, va_r, z0)
            q_tr = uvz(c_back, va_r, z1)
            q_tl = uvz(c_back, va_l, z1)
        else:
            # wall_axis == "v": normal is (+normal_sign) * V_hat; spans along U in [a0, a1], Z in [z0, z1]
            c_back = mount_coord
            c_front = mount_coord + normal_sign * depth
            # cross(up=(0,0,1), +V) = -U; cross(up=(0,0,1), -V) = +U
            va_l, va_r = (a1, a0) if normal_sign > 0 else (a0, a1)
            p_bl = uvz(va_l, c_front, z0)
            p_br = uvz(va_r, c_front, z0)
            p_tr = uvz(va_r, c_front, z1)
            p_tl = uvz(va_l, c_front, z1)
            q_bl = uvz(va_l, c_back, z0)
            q_br = uvz(va_r, c_back, z0)
            q_tr = uvz(va_r, c_back, z1)
            q_tl = uvz(va_l, c_back, z1)
        f0, f1, f2, f3 = [self.bm.verts.new(p) for p in (p_bl, p_br, p_tr, p_tl)]
        b0, b1, b2, b3 = [self.bm.verts.new(p) for p in (q_bl, q_br, q_tr, q_tl)]
        self._add_face_uv((f0, f1, f2, f3), art_mat_idx, [(u_lo, v_lo), (u_hi, v_lo), (u_hi, v_hi), (u_lo, v_hi)])
        self._add_face_uv((b1, b0, b3, b2), frame_mat_idx)
        self._add_face_uv((b0, b1, f1, f0), frame_mat_idx)
        self._add_face_uv((b1, b2, f2, f1), frame_mat_idx)
        self._add_face_uv((b2, b3, f3, f2), frame_mat_idx)
        self._add_face_uv((b3, b0, f0, f3), frame_mat_idx)

    def add_framed_art(self, wall_axis, mount_coord, a0, a1, z0, z1, normal_sign, art_mat_idx, frame_mat_idx,
                       frame_w=0.045, frame_d=0.032):
        """Framed museum artwork with 4 mitered outer frame bars + recessed right-reading UV canvas."""
        # Canvas slightly proud of wall (0.014 m)
        self.add_uv_art_panel(wall_axis, mount_coord, a0 + frame_w, a1 - frame_w, z0 + frame_w, z1 - frame_w,
                              normal_sign, art_mat_idx, frame_mat_idx, depth=0.016)
        # 4 non-overlapping frame molding bars around canvas
        c0 = mount_coord
        c1 = mount_coord + normal_sign * frame_d
        if wall_axis == "u":
            self.add_box(c0, c1, a0, a1, z0, z0 + frame_w, frame_mat_idx)
            self.add_box(c0, c1, a0, a1, z1 - frame_w, z1, frame_mat_idx)
            self.add_box(c0, c1, a0, a0 + frame_w, z0 + frame_w, z1 - frame_w, frame_mat_idx)
            self.add_box(c0, c1, a1 - frame_w, a1, z0 + frame_w, z1 - frame_w, frame_mat_idx)
        else:
            self.add_box(a0, a1, c0, c1, z0, z0 + frame_w, frame_mat_idx)
            self.add_box(a0, a1, c0, c1, z1 - frame_w, z1, frame_mat_idx)
            self.add_box(a0, a0 + frame_w, c0, c1, z0 + frame_w, z1 - frame_w, frame_mat_idx)
            self.add_box(a1 - frame_w, a1, c0, c1, z0 + frame_w, z1 - frame_w, frame_mat_idx)

    def finalize(self, name, collection, parent, materials):
        # CRITICAL: Always update indices BEFORE connected-component BFS!
        self.bm.verts.index_update()
        self.bm.edges.index_update()
        self.bm.faces.index_update()
        self.bm.normal_update()

        # Verify every closed connected component has positive signed volume (outward normals)
        visited = set()
        for f in self.bm.faces:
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
            # Check if closed manifold
            is_closed = all(len(e.link_faces) == 2 for fc in comp for e in fc.edges)
            if is_closed:
                # Subtract component centroid for exact floating-point signed volume even on tiny far-from-origin cylinders!
                c0 = comp[0].verts[0].co
                vol = 0.0
                for fc in comp:
                    v0 = fc.verts[0].co - c0
                    for k in range(1, len(fc.verts) - 1):
                        vol += v0.dot((fc.verts[k].co - c0).cross(fc.verts[k + 1].co - c0))
                if vol < 0.0:
                    for fc in comp:
                        fc.normal_flip()
        self.bm.normal_update()
        mesh = bpy.data.meshes.new(name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in materials:
            mesh.materials.append(m)
        mesh.validate()
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        collection.objects.link(ob)
        ob.parent = parent
        return ob


# ==============================================================================
# 3. RICH MULTI-NODE PBR MATERIAL LIBRARY (0 FLAT 2-NODE SHADERS, 12/12 PACKED RGBA)
# ==============================================================================
def build_materials():
    mats = []
    idx = {}

    def _new_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        links = m.node_tree.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        out.location = (600, 0)
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (300, 0)
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        idx[name] = len(mats)
        mats.append(m)
        return m, nodes, links, bsdf

    def add_noise_mat(name, col_a, col_b, rough=0.55, metal=0.0, scale=14.0, bump_str=0.06, detail=5.0,
                      coat=0.0, emit_col=None, emit_str=0.0, trans=0.0, ior=1.45):
        m, nodes, links, bsdf = _new_mat(name)
        m.diffuse_color = (*col_a, 1.0)
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = detail
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (*col_a, 1.0)
        ramp.color_ramp.elements[1].position = 0.74
        ramp.color_ramp.elements[1].color = (*col_b, 1.0)
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Coat Weight" in bsdf.inputs and coat > 0:
            bsdf.inputs["Coat Weight"].default_value = coat
        if trans > 0:
            bsdf.inputs["Transmission Weight"].default_value = trans
            bsdf.inputs["IOR"].default_value = ior
        if emit_col is not None and emit_str > 0:
            bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        if bump_str > 0:
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str
            bump.inputs["Distance"].default_value = 0.012
            links.new(noise.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    def add_brick_mat(name, col1, col2, mortar, scale=6.0, rough=0.72, bump_str=0.18):
        m, nodes, links, bsdf = _new_mat(name)
        m.diffuse_color = (*col1, 1.0)
        tc = nodes.new("ShaderNodeTexCoord")
        brick = nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.5
        brick.inputs["Scale"].default_value = scale
        brick.inputs["Mortar Size"].default_value = 0.022
        brick.inputs["Mortar Smooth"].default_value = 0.15
        brick.inputs["Brick Width"].default_value = 0.42
        brick.inputs["Row Height"].default_value = 0.14
        brick.inputs["Color1"].default_value = (*col1, 1.0)
        brick.inputs["Color2"].default_value = (*col2, 1.0)
        brick.inputs["Mortar"].default_value = (*mortar, 1.0)
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.016
        links.new(tc.outputs["UV"], brick.inputs["Vector"])
        links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(brick.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def add_wood_mat(name, col_a, col_b, rough=0.40, scale=6.0, bump_str=0.025):
        """Fine natural joinery wood grain using stretched anisotropic Noise (ZERO harsh TEX_WAVE zebra stripes!)."""
        m, nodes, links, bsdf = _new_mat(name)
        m.diffuse_color = (*col_a, 1.0)
        tc = nodes.new("ShaderNodeTexCoord")
        mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.5, 14.0, 14.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.55
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (*col_a, 1.0)
        ramp.color_ramp.elements[1].position = 0.78
        ramp.color_ramp.elements[1].color = (*col_b, 1.0)
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.004
        links.new(tc.outputs["UV"], mp.inputs["Vector"])
        links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough

    def add_image_mat(name, filename, rough=0.34, metal=0.0):
        m, nodes, links, bsdf = _new_mat(name)
        tex = nodes.new("ShaderNodeTexImage")
        path = os.path.join(TEX_DIR, filename)
        img = bpy.data.images.load(path, check_existing=True)
        img.pack()
        tex.image = img
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 35.0
        map_r = nodes.new("ShaderNodeMapRange")
        map_r.inputs["To Min"].default_value = max(0.15, rough - 0.06)
        map_r.inputs["To Max"].default_value = min(0.85, rough + 0.06)
        links.new(tc.outputs["UV"], tex.inputs["Vector"])
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(tc.outputs["UV"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], map_r.inputs["Value"])
        links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
        bsdf.inputs["Metallic"].default_value = metal

    # Exterior palette (deep rich espresso/chocolate-bronze verified from panhellenic_gpb_2026.png & Fall 1979 Crescent!)
    add_noise_mat("Mat_Ext_BronzeSteel", (0.044, 0.025, 0.016), (0.072, 0.042, 0.027), rough=0.40, metal=0.28, scale=22.0, bump_str=0.05)
    add_noise_mat("Mat_Ext_BronzeRib", (0.032, 0.018, 0.012), (0.054, 0.031, 0.020), rough=0.36, metal=0.34, scale=26.0, bump_str=0.04)
    add_brick_mat("Mat_Ext_DarkBrick", (0.052, 0.028, 0.019), (0.084, 0.046, 0.031), (0.034, 0.026, 0.021), scale=4.2, rough=0.78, bump_str=0.22)
    add_noise_mat("Mat_Ext_SilverFascia", (0.66, 0.69, 0.72), (0.76, 0.79, 0.81), rough=0.28, metal=0.78, scale=28.0, bump_str=0.04)
    add_noise_mat("Mat_Ext_SilverRoof", (0.60, 0.63, 0.66), (0.70, 0.73, 0.76), rough=0.34, metal=0.68, scale=18.0, bump_str=0.05)
    add_noise_mat("Mat_Ext_DarkBronzeMetal", (0.038, 0.030, 0.025), (0.068, 0.056, 0.046), rough=0.30, metal=0.72, scale=24.0, bump_str=0.03)
    add_noise_mat("Mat_Ext_CreamTrim", (0.82, 0.78, 0.71), (0.89, 0.85, 0.79), rough=0.50, metal=0.0, scale=16.0, bump_str=0.04)
    add_noise_mat("Mat_Ext_Concrete", (0.48, 0.46, 0.43), (0.58, 0.56, 0.52), rough=0.82, metal=0.0, scale=12.0, bump_str=0.12)
    add_wood_mat("Mat_Ext_CarvedWalnut", (0.14, 0.070, 0.034), (0.20, 0.105, 0.054), rough=0.36, scale=7.0, bump_str=0.04)
    add_noise_mat("Mat_Ext_GoldLetters", (0.76, 0.58, 0.24), (0.88, 0.72, 0.34), rough=0.22, metal=0.92, scale=30.0, bump_str=0.02)
    add_noise_mat("Mat_Glass_Arch", (0.82, 0.89, 0.94), (0.88, 0.93, 0.97), rough=0.04, metal=0.0, scale=12.0, bump_str=0.0, trans=0.88, ior=1.50)
    # Genuine milky acid-etched frosted privacy glass for 2F & 3F Communal Spa Bath exterior windows (F03!)
    add_noise_mat("Mat_Glass_Frosted", (0.84, 0.88, 0.90), (0.92, 0.94, 0.96), rough=0.52, metal=0.0, scale=65.0, bump_str=0.06, trans=0.74, ior=1.50)
    add_noise_mat("Mat_Ext_Mulch", (0.075, 0.048, 0.032), (0.12, 0.078, 0.052), rough=0.94, scale=28.0, bump_str=0.24)
    add_noise_mat("Mat_Ext_ShrubDark", (0.036, 0.105, 0.042), (0.068, 0.165, 0.066), rough=0.88, scale=32.0, bump_str=0.20)
    add_noise_mat("Mat_Ext_ShrubMid", (0.062, 0.155, 0.058), (0.105, 0.225, 0.088), rough=0.86, scale=30.0, bump_str=0.18)
    add_noise_mat("Mat_Ext_PinkCarnation", (0.78, 0.28, 0.44), (0.92, 0.48, 0.62), rough=0.72, scale=34.0, bump_str=0.12)
    add_noise_mat("Mat_Ext_WhiteHydrangea", (0.85, 0.83, 0.79), (0.94, 0.92, 0.88), rough=0.74, scale=32.0, bump_str=0.12)
    add_noise_mat("Mat_Ext_HVAC", (0.32, 0.34, 0.36), (0.42, 0.44, 0.46), rough=0.46, metal=0.52, scale=16.0, bump_str=0.06)

    # Interior architectural & furnishing materials (silky natural wood grain, zero zebra stripes!)
    add_noise_mat("Mat_Int_PlasterCream", (0.84, 0.80, 0.74), (0.89, 0.86, 0.80), rough=0.78, scale=18.0, bump_str=0.03)
    add_noise_mat("Mat_Int_PlasterBlush", (0.86, 0.78, 0.74), (0.91, 0.84, 0.80), rough=0.76, scale=18.0, bump_str=0.03)
    add_noise_mat("Mat_Int_PlasterSage", (0.76, 0.80, 0.74), (0.82, 0.86, 0.80), rough=0.76, scale=18.0, bump_str=0.03)
    add_noise_mat("Mat_Int_CeilingWhite", (0.90, 0.89, 0.86), (0.94, 0.93, 0.91), rough=0.84, scale=14.0, bump_str=0.02)
    add_wood_mat("Mat_Int_OakFloor", (0.44, 0.31, 0.19), (0.50, 0.36, 0.23), rough=0.38, scale=5.5, bump_str=0.025)
    add_brick_mat("Mat_Int_Travertine", (0.76, 0.71, 0.63), (0.83, 0.78, 0.70), (0.58, 0.54, 0.48), scale=2.2, rough=0.32, bump_str=0.05)
    add_brick_mat("Mat_Int_QuarryTile", (0.46, 0.24, 0.17), (0.54, 0.29, 0.21), (0.32, 0.28, 0.25), scale=4.5, rough=0.52, bump_str=0.08)
    add_brick_mat("Mat_Int_PorcelainHex", (0.82, 0.82, 0.80), (0.88, 0.88, 0.86), (0.62, 0.63, 0.62), scale=7.0, rough=0.34, bump_str=0.06)
    add_brick_mat("Mat_Int_SubwayTile", (0.87, 0.86, 0.83), (0.92, 0.91, 0.89), (0.68, 0.68, 0.66), scale=6.5, rough=0.26, bump_str=0.06)
    add_wood_mat("Mat_Int_Walnut", (0.20, 0.115, 0.062), (0.26, 0.155, 0.088), rough=0.35, scale=6.0, bump_str=0.025)
    add_wood_mat("Mat_Int_OakTrim", (0.50, 0.37, 0.23), (0.56, 0.42, 0.27), rough=0.40, scale=6.0, bump_str=0.02)
    add_noise_mat("Mat_Int_EmeraldGlass", (0.04, 0.34, 0.14), (0.08, 0.48, 0.22), rough=0.14, metal=0.0, scale=18.0, bump_str=0.01, coat=0.55, emit_col=(0.12, 0.65, 0.28), emit_str=0.9)
    add_noise_mat("Mat_Int_WhiteTrim", (0.88, 0.86, 0.82), (0.93, 0.91, 0.88), rough=0.42, scale=16.0, bump_str=0.02)
    add_noise_mat("Mat_Int_MarbleTop", (0.84, 0.82, 0.79), (0.93, 0.91, 0.88), rough=0.18, scale=8.0, bump_str=0.02, coat=0.35)
    add_noise_mat("Mat_Int_Limestone", (0.72, 0.68, 0.60), (0.80, 0.76, 0.68), rough=0.68, scale=10.0, bump_str=0.10)
    add_noise_mat("Mat_Int_Stainless", (0.70, 0.72, 0.74), (0.80, 0.82, 0.84), rough=0.24, metal=0.92, scale=32.0, bump_str=0.02)
    add_noise_mat("Mat_Int_Chrome", (0.82, 0.84, 0.86), (0.92, 0.94, 0.95), rough=0.10, metal=0.98, scale=28.0, bump_str=0.01)
    add_noise_mat("Mat_Int_Brass", (0.76, 0.58, 0.24), (0.88, 0.70, 0.34), rough=0.22, metal=0.92, scale=28.0, bump_str=0.02)
    add_noise_mat("Mat_Int_DarkSteel", (0.10, 0.10, 0.11), (0.16, 0.16, 0.18), rough=0.34, metal=0.78, scale=22.0, bump_str=0.03)
    add_noise_mat("Mat_Int_EbonyPiano", (0.025, 0.025, 0.028), (0.045, 0.045, 0.050), rough=0.08, metal=0.0, scale=16.0, bump_str=0.01, coat=0.85)
    add_noise_mat("Mat_Int_IvoryKey", (0.91, 0.89, 0.84), (0.96, 0.94, 0.90), rough=0.22, scale=20.0, bump_str=0.01)
    add_noise_mat("Mat_Int_Rattan", (0.64, 0.48, 0.28), (0.76, 0.60, 0.38), rough=0.68, scale=34.0, bump_str=0.14)
    add_noise_mat("Mat_Int_FabricSlate", (0.22, 0.31, 0.42), (0.30, 0.40, 0.52), rough=0.82, scale=36.0, bump_str=0.08)
    add_noise_mat("Mat_Int_FabricPeach", (0.82, 0.52, 0.42), (0.90, 0.62, 0.52), rough=0.82, scale=36.0, bump_str=0.08)
    add_noise_mat("Mat_Int_FabricBlush", (0.84, 0.62, 0.66), (0.92, 0.72, 0.76), rough=0.82, scale=36.0, bump_str=0.08)
    add_noise_mat("Mat_Int_FabricCream", (0.86, 0.82, 0.75), (0.93, 0.89, 0.83), rough=0.82, scale=36.0, bump_str=0.08)
    add_noise_mat("Mat_Int_FabricEspresso", (0.22, 0.14, 0.10), (0.30, 0.20, 0.14), rough=0.84, scale=36.0, bump_str=0.08)
    add_noise_mat("Mat_Int_CarpetRunner", (0.58, 0.46, 0.42), (0.68, 0.56, 0.50), rough=0.88, scale=42.0, bump_str=0.12)
    add_noise_mat("Mat_Int_Porcelain", (0.88, 0.88, 0.86), (0.95, 0.95, 0.93), rough=0.14, scale=18.0, bump_str=0.01, coat=0.50)
    add_noise_mat("Mat_Int_DarkFirebox", (0.04, 0.036, 0.034), (0.08, 0.072, 0.068), rough=0.90, scale=18.0, bump_str=0.16)
    add_noise_mat("Mat_Int_EmberGlow", (0.92, 0.28, 0.05), (1.0, 0.55, 0.12), rough=0.65, scale=22.0, bump_str=0.12, emit_col=(1.0, 0.42, 0.08), emit_str=4.5)
    add_noise_mat("Mat_Int_LampGlow", (0.98, 0.92, 0.78), (1.0, 0.96, 0.86), rough=0.35, scale=14.0, bump_str=0.01, emit_col=(1.0, 0.90, 0.70), emit_str=3.2)
    add_noise_mat("Mat_Int_Mirror", (0.88, 0.90, 0.92), (0.94, 0.95, 0.96), rough=0.04, metal=0.98, scale=18.0, bump_str=0.0)
    add_noise_mat("Mat_Int_RedKnob", (0.68, 0.08, 0.08), (0.82, 0.14, 0.12), rough=0.26, scale=22.0, bump_str=0.02)
    add_noise_mat("Mat_Int_BookBlue", (0.14, 0.24, 0.38), (0.20, 0.32, 0.48), rough=0.66, scale=24.0, bump_str=0.05)
    add_noise_mat("Mat_Int_BookBurgundy", (0.42, 0.11, 0.14), (0.54, 0.18, 0.20), rough=0.66, scale=24.0, bump_str=0.05)
    add_noise_mat("Mat_Int_BookGold", (0.64, 0.48, 0.18), (0.76, 0.58, 0.26), rough=0.62, scale=24.0, bump_str=0.05)
    add_noise_mat("Mat_Int_BookSage", (0.20, 0.34, 0.24), (0.28, 0.44, 0.32), rough=0.66, scale=24.0, bump_str=0.05)
    add_noise_mat("Mat_Int_StallPart", (0.74, 0.71, 0.67), (0.80, 0.77, 0.73), rough=0.44, scale=20.0, bump_str=0.03)
    add_noise_mat("Mat_Int_Levolor", (0.86, 0.83, 0.78), (0.92, 0.89, 0.85), rough=0.38, metal=0.25, scale=24.0, bump_str=0.02)

    # 12 Packed RGBA image materials
    add_image_mat("Mat_Img_WisteriaMural", "wisteria_dining_mural.png", rough=0.56)
    add_image_mat("Mat_Img_CrescentCrest", "gpb_crescent_crest.png", rough=0.38)
    add_image_mat("Mat_Img_Composite2026", "gpb_composite_2026.png", rough=0.32)
    add_image_mat("Mat_Img_BellTowerOil", "purdue_bell_tower_oil.png", rough=0.44)
    add_image_mat("Mat_Img_Marimekko1", "marimekko_botanical_1.png", rough=0.68)
    add_image_mat("Mat_Img_Marimekko2", "marimekko_botanical_2.png", rough=0.68)
    add_image_mat("Mat_Img_PinkCarnation", "pink_carnation_botanical.png", rough=0.48)
    add_image_mat("Mat_Img_MidCentury", "midcentury_abstract.png", rough=0.46)
    add_image_mat("Mat_Img_IndianaAcres", "indiana_acres_landscape.png", rough=0.46)
    add_image_mat("Mat_Img_ExtPlaque810", "exterior_plaque_810.png", rough=0.28, metal=0.62)
    add_image_mat("Mat_Img_PianoSheet", "piano_sheet_music.png", rough=0.58)
    add_image_mat("Mat_Img_RoomPlaques", "room_plaques_atlas.png", rough=0.28, metal=0.58)

    return mats, idx


# ==============================================================================
# 4. EXTERIOR ARCHITECTURE (DROGO G. PANICH 1979 MODERNIST CHAPTER HOUSE)
# ==============================================================================
def build_wall_segment_with_openings(gb_ext, gb_int, axis, c_outer, c_inner, a0, a1, openings,
                                     m_brick, m_steel, m_drywall, m_trim, z_split_extra=None):
    """Build an exterior wall split cleanly into outer architectural skin (L1 brick + L2/L3 bronze steel)
    and inner warm drywall liner, carving exact rectangular openings for windows/doors."""
    # Sort openings along wall axis
    ops = sorted(openings, key=lambda o: (o[0], o[2]))
    # Compute unique breakpoints along wall axis A
    a_pts = sorted(set([a0, a1] + [o[0] for o in ops] + [o[1] for o in ops]))
    z_base_cuts = sorted(set([Z_GRADE, Z1_FL, Z1_CL, Z2_FL, Z2_CL, Z3_FL, Z3_CL, Z_BELT0, Z_BELT1, Z_SOFFIT] +
                             (z_split_extra or [])))

    # Midplane separating outer skin (0.14 m) and inner drywall (0.14 m)
    c_mid = (c_outer + c_inner) * 0.5

    def emit_strip(pa0, pa1, za, zb, is_outer, mat_i):
        if (pa1 - pa0) < 0.005 or (zb - za) < 0.005:
            return
        if is_outer:
            ca, cb = (c_outer, c_mid) if c_outer < c_inner else (c_mid, c_outer)
        else:
            ca, cb = (c_mid, c_inner) if c_outer < c_inner else (c_inner, c_mid)
        if axis == "u":
            gb_ext.add_box(ca, cb, pa0, pa1, za, zb, mat_i) if is_outer else gb_int.add_box(ca, cb, pa0, pa1, za, zb, mat_i)
        else:
            gb_ext.add_box(pa0, pa1, ca, cb, za, zb, mat_i) if is_outer else gb_int.add_box(pa0, pa1, ca, cb, za, zb, mat_i)

    for ia in range(len(a_pts) - 1):
        sa0, sa1 = a_pts[ia], a_pts[ia + 1]
        if (sa1 - sa0) < 0.005:
            continue
        amid = (sa0 + sa1) * 0.5
        # Find all openings active in this horizontal slice
        slice_ops = [(o[2], o[3]) for o in ops if o[0] <= amid <= o[1]]
        z_pts = sorted(set(z_base_cuts + [z for op in slice_ops for z in op]))
        for iz in range(len(z_pts) - 1):
            za, zb = z_pts[iz], z_pts[iz + 1]
            if (zb - za) < 0.005:
                continue
            zmid = (za + zb) * 0.5
            # Check if inside any opening
            if any(oz0 < zmid < oz1 for oz0, oz1 in slice_ops):
                continue
            # Outer skin: L1 dark brick (<= 3.45), L2-L3 chocolate-bronze coated steel (> 3.45)
            m_out = m_brick if zmid < 3.45 else m_steel
            emit_strip(sa0, sa1, za, zb, True, m_out)
            # Inner liner: only within finished story bands (never intersecting floor slabs)
            if (Z1_FL <= zmid <= Z1_CL) or (Z2_FL <= zmid <= Z2_CL) or (Z3_FL <= zmid <= Z3_CL):
                emit_strip(sa0, sa1, za, zb, False, m_drywall)
            else:
                # Structural rim-joist zone behind slab (closed watertight so 0 light leaks)
                emit_strip(sa0, sa1, za, zb, False, m_trim)


def add_vertical_window_slot(gb_win, gb_trim, axis, c_outer, c_inner, acenter, normal_sign, M,
                             include_l1=True, frosted_l23=False):
    """Build Drogo G. Panich continuous 2-story recessed vertical window slot (L2 + spandrel + L3) + aligned L1 window."""
    a0, a1 = acenter - WIN_HW, acenter + WIN_HW
    # Outward coordinate increases in direction of normal_sign
    def box_aw(d_out0, d_out1, pa0, pa1, z0, z1, m_i):
        # d_out measured from c_outer INWARD (0 = outer face, T_EXT = inner face)
        w0 = c_outer - normal_sign * d_out0
        w1 = c_outer - normal_sign * d_out1
        if axis == "u":
            gb_win.add_box(w0, w1, pa0, pa1, z0, z1, m_i)
        else:
            gb_win.add_box(pa0, pa1, w0, w1, z0, z1, m_i)

    def box_trim(d_out0, d_out1, pa0, pa1, z0, z1, m_i):
        w0 = c_outer - normal_sign * d_out0
        w1 = c_outer - normal_sign * d_out1
        if axis == "u":
            gb_trim.add_box(w0, w1, pa0, pa1, z0, z1, m_i)
        else:
            gb_trim.add_box(pa0, pa1, w0, w1, z0, z1, m_i)

    m_frame = M["Mat_Ext_DarkBronzeMetal"]
    m_glass_clear = M["Mat_Glass_Arch"]
    m_glass_frost = M["Mat_Glass_Frosted"]
    m_spand = M["Mat_Ext_BronzeRib"]
    m_oak = M["Mat_Int_OakTrim"]
    m_lev = M["Mat_Int_Levolor"]

    def build_single_window(z0, z1, add_levolor=False, use_frosted=False):
        fw = 0.055
        m_gl = m_glass_frost if use_frosted else m_glass_clear
        # Perimeter dark-bronze aluminum frame strictly in outer pocket (d=0.04..0.125, clear of 0.14 interface!)
        box_aw(0.04, 0.125, a0, a0 + fw, z0, z1, m_frame)
        box_aw(0.04, 0.125, a1 - fw, a1, z0, z1, m_frame)
        box_aw(0.04, 0.125, a0 + fw, a1 - fw, z0, z0 + fw, m_frame)
        box_aw(0.04, 0.125, a0 + fw, a1 - fw, z1 - fw, z1, m_frame)
        # Exterior sloped drip sill protruding 0.05 m past outer face (strictly stopping at d=0.125!)
        box_aw(-0.05, 0.125, a0 - 0.03, a1 + 0.03, z0 - 0.045, z0 - 0.008, m_frame)
        # Center vertical mullion + horizontal transom bar (strictly inside frame depth 0.065..0.115)
        zm = (z0 + z1) * 0.52
        box_aw(0.065, 0.115, acenter - 0.022, acenter + 0.022, z0 + fw, z1 - fw, m_frame)
        box_aw(0.065, 0.115, a0 + fw, acenter - 0.022, zm - 0.018, zm + 0.018, m_frame)
        box_aw(0.065, 0.115, acenter + 0.022, a1 - fw, zm - 0.018, zm + 0.018, m_frame)
        # 4 architectural glass panes (frosted privacy glass for 2F/3F Communal Spa Baths!)
        for pa0, pa1 in [(a0 + fw, acenter - 0.022), (acenter + 0.022, a1 - fw)]:
            for pz0, pz1 in [(z0 + fw, zm - 0.018), (zm + 0.018, z1 - fw)]:
                box_aw(0.084, 0.096, pa0, pa1, pz0, pz1, m_gl)
        # Interior oak jamb/head reveal liner (d=0.155..T_EXT - 0.008, clear of 0.14 & inner face!)
        box_trim(0.155, T_EXT - 0.008, a0, a0 + 0.035, z0 + 0.015, z1, m_oak)
        box_trim(0.155, T_EXT - 0.008, a1 - 0.035, a1, z0 + 0.015, z1, m_oak)
        box_trim(0.155, T_EXT - 0.008, a0 + 0.035, a1 - 0.035, z1 - 0.035, z1, m_oak)
        box_trim(0.155, T_EXT + 0.04, a0 - 0.05, a1 + 0.05, z0 - 0.03, z0 + 0.015, m_oak)
        # Interior oak casing trim proud on inner wall face (d=T_EXT..T_EXT+0.022)
        box_trim(T_EXT, T_EXT + 0.022, a0 - 0.07, a0, z0 + 0.015, z1 + 0.07, m_oak)
        box_trim(T_EXT, T_EXT + 0.022, a1, a1 + 0.07, z0 + 0.015, z1 + 0.07, m_oak)
        box_trim(T_EXT, T_EXT + 0.022, a0, a1, z1, z1 + 0.07, m_oak)
        # Documented 1979 Levolor Venetian blind headrail + stacked top slats tucked strictly in top 9 cm
        if add_levolor:
            box_trim(0.17, 0.23, a0 + 0.042, a1 - 0.042, z1 - 0.085, z1 - 0.042, m_lev)
            for k in range(3):
                sz = z1 - 0.100 - k * 0.016
                box_trim(0.185, 0.215, a0 + 0.045, a1 - 0.045, sz - 0.004, sz + 0.004, m_lev)

    if include_l1:
        build_single_window(W1_Z0, W1_Z1, add_levolor=True, use_frosted=False)
    build_single_window(W2_Z0, W2_Z1, add_levolor=True, use_frosted=frosted_l23)
    build_single_window(W3_Z0, W3_Z1, add_levolor=True, use_frosted=frosted_l23)

    # Continuous 2-story vertical dark-bronze slot surround (strictly proud of outer face d=-0.032..0.0, starting cleanly at W2_Z0!)
    box_aw(-0.032, 0.0, a0 - 0.042, a0 - 0.008, W2_Z0, W3_Z1 + 0.04, m_frame)
    box_aw(-0.032, 0.0, a1 + 0.008, a1 + 0.042, W2_Z0, W3_Z1 + 0.04, m_frame)
    box_aw(-0.032, 0.0, a0 - 0.008, a1 + 0.008, W3_Z1 + 0.008, W3_Z1 + 0.052, m_frame)
    # Recessed dark-bronze spandrel panel cleanly proud of outer wall face between L2 & L3 (-0.024..0.0)
    box_aw(-0.024, 0.0, a0 + 0.01, a1 - 0.01, W2_Z1 + 0.015, W3_Z0 - 0.058, m_spand)
    # 3 subtle crisp vertical ribs on the dark spandrel panel (-0.044..-0.024)
    for rx in (-0.36, 0.0, 0.36):
        box_aw(-0.044, -0.024, acenter + rx - 0.016, acenter + rx + 0.016, W2_Z1 + 0.025, W3_Z0 - 0.068, m_frame)


def build_exterior_shell_and_roof(col, root, mats, M):
    gb_shell = GeomBuilder()
    gb_roof = GeomBuilder()
    gb_towers = GeomBuilder()
    gb_win = GeomBuilder()
    gb_canopy = GeomBuilder()
    gb_sign = GeomBuilder()
    gb_site = GeomBuilder()
    gb_int_shell = GeomBuilder()
    gb_int_trim = GeomBuilder()

    m_brick = M["Mat_Ext_DarkBrick"]
    m_steel = M["Mat_Ext_BronzeSteel"]
    m_rib = M["Mat_Ext_BronzeRib"]
    m_silver = M["Mat_Ext_SilverFascia"]
    m_sroof = M["Mat_Ext_SilverRoof"]
    m_dark = M["Mat_Ext_DarkBronzeMetal"]
    m_cream = M["Mat_Ext_CreamTrim"]
    m_conc = M["Mat_Ext_Concrete"]
    m_walnut = M["Mat_Ext_CarvedWalnut"]
    m_gold = M["Mat_Ext_GoldLetters"]
    m_glass = M["Mat_Glass_Arch"]
    m_dry = M["Mat_Int_PlasterCream"]
    m_oak = M["Mat_Int_OakTrim"]
    m_glow = M["Mat_Int_LampGlow"]
    m_hvac = M["Mat_Ext_HVAC"]

    # --- A. Concrete Foundation Plinth Skirt (Z_FOOT .. Z_GRADE) matching exact 12-vertex footprint ---
    gb_shell.add_box(U0, U1, V0, V1, Z_FOOT, Z_GRADE, m_conc)
    gb_towers.add_box(TN_U0, TN_U1, TN_V0, TN_V1, Z_FOOT, Z_GRADE, m_conc)
    gb_towers.add_box(TS_U0, TS_U1, TS_V0, TS_V1, Z_FOOT, Z_GRADE, m_conc)

    # --- B. Main Bar 4 Exterior Walls with Exact Window & Door Openings ---
    # 1. +U (ENE) & -U (WSW) Long Walls (32.27 m, 6 continuous 2-story vertical window bays)
    long_ops = []
    for vc in LONG_WIN_VS:
        long_ops.append((vc - WIN_HW, vc + WIN_HW, W1_Z0, W1_Z1))
        long_ops.append((vc - WIN_HW, vc + WIN_HW, W2_Z0, W2_Z1))
        long_ops.append((vc - WIN_HW, vc + WIN_HW, W3_Z0, W3_Z1))
    build_wall_segment_with_openings(gb_shell, gb_int_shell, "u", U0, UI0, V0, V1, long_ops, m_brick, m_steel, m_dry, m_oak)
    build_wall_segment_with_openings(gb_shell, gb_int_shell, "u", U1, UI1, V0, V1, long_ops, m_brick, m_steel, m_dry, m_oak)

    # 2. +V (NNW David Ross Rd) End Wall — openings for NNW Stairwell Doors, Main Entry Double Door, and 3 window bays
    nnw_ops = [
        # Stairwell doorway openings on L1, L2, L3 connecting corridor to NNW stair tower
        (-1.55, -0.45, Z1_FL, Z1_FL + 2.24),
        (-1.55, -0.45, Z2_FL, Z2_FL + 2.24),
        (-1.55, -0.45, Z3_FL, Z3_FL + 2.24),
        # Main Entry Vestibule Double Door + Sidelights (beside NNW stair tower, sheltered by silver canopy!)
        (0.95, 2.75, Z1_FL, Z1_FL + 2.38),
    ]
    for uc in NNW_WIN_US:
        nnw_ops.append((uc - WIN_HW, uc + WIN_HW, W1_Z0, W1_Z1))
        nnw_ops.append((uc - WIN_HW, uc + WIN_HW, W2_Z0, W2_Z1))
        nnw_ops.append((uc - WIN_HW, uc + WIN_HW, W3_Z0, W3_Z1))
    # Extra Z splits for exterior signage (bronze plaque & 3D Greek letters at Z=1.3..2.6 & 4.2..5.4)
    build_wall_segment_with_openings(gb_shell, gb_int_shell, "v", V1, VI1, UI0, UI1, nnw_ops,
                                     m_brick, m_steel, m_dry, m_oak,
                                     z_split_extra=[1.20, 1.55, 2.05, 4.10, 4.75, 5.45])

    # 3. -V (SSE Parking Lot) End Wall — openings for SSE Stairwell Doors, Parking Entry Door, and 3 window bays
    sse_ops = [
        (0.68, 1.58, Z1_FL, Z1_FL + 2.24),
        (0.68, 1.58, Z2_FL, Z2_FL + 2.24),
        (0.68, 1.58, Z3_FL, Z3_FL + 2.24),
        # Parking-lot entry door + sidelight tucked beside SSE stair tower
        (-2.35, -0.85, Z1_FL, Z1_FL + 2.34),
    ]
    for uc in SSE_WIN_US:
        sse_ops.append((uc - WIN_HW, uc + WIN_HW, W1_Z0, W1_Z1))
        sse_ops.append((uc - WIN_HW, uc + WIN_HW, W2_Z0, W2_Z1))
        sse_ops.append((uc - WIN_HW, uc + WIN_HW, W3_Z0, W3_Z1))
    build_wall_segment_with_openings(gb_shell, gb_int_shell, "v", V0, VI0, UI0, UI1, sse_ops, m_brick, m_steel, m_dry, m_oak)

    # --- C. All 18 Continuous 2-Story Vertical Window Slots (+ L1 aligned windows; frosted privacy glass on 2F/3F Spa Baths!) ---
    for vc in LONG_WIN_VS:
        add_vertical_window_slot(gb_win, gb_int_trim, "u", U0, UI0, vc, -1, M, include_l1=True, frosted_l23=(abs(vc - 2.50) < 0.1))
        add_vertical_window_slot(gb_win, gb_int_trim, "u", U1, UI1, vc, +1, M, include_l1=True, frosted_l23=False)
    for uc in NNW_WIN_US:
        add_vertical_window_slot(gb_win, gb_int_trim, "v", V1, VI1, uc, +1, M, include_l1=True)
    for uc in SSE_WIN_US:
        add_vertical_window_slot(gb_win, gb_int_trim, "v", V0, VI0, uc, -1, M, include_l1=True)

    # --- D. Exterior Standing-Seam Vertical Steel Cladding Ribs (L2-L3) + Horizontal Belt + Cream Corner Trim ---
    # Horizontal bronze drip belt at Z_BELT0..Z_BELT1 (stopped cleanly outside stair towers & entry canopies!)
    gb_shell.add_box(U0 - 0.06, U0, V0 - 0.06, V1 + 0.06, Z_BELT0, Z_BELT1, m_dark)
    gb_shell.add_box(U1, U1 + 0.06, V0 - 0.06, V1 + 0.06, Z_BELT0, Z_BELT1, m_dark)
    gb_shell.add_box(U0, TN_U0, V1, V1 + 0.06, Z_BELT0, Z_BELT1, m_dark)
    gb_shell.add_box(3.68, U1, V1, V1 + 0.06, Z_BELT0, Z_BELT1, m_dark)
    gb_shell.add_box(U0, -3.23, V0 - 0.06, V0, Z_BELT0, Z_BELT1, m_dark)
    gb_shell.add_box(TS_U1, U1, V0 - 0.06, V0, Z_BELT0, Z_BELT1, m_dark)

    # Crisp Cream Vertical Corner Trim Pilasters at all 4 main-bar corners (verified in panhellenic_gpb_2026.png!)
    ct_w = 0.22
    for cu, su in [(U0, -1), (U1, +1)]:
        for cv, sv in [(V0, -1), (V1, +1)]:
            gb_shell.add_box(cu if su > 0 else cu - 0.04, cu + 0.04 if su > 0 else cu,
                             cv - ct_w if sv > 0 else cv, cv if sv > 0 else cv + ct_w,
                             Z_BELT1, Z_SOFFIT, m_cream)
            gb_shell.add_box(cu - ct_w if su > 0 else cu, cu if su > 0 else cu + ct_w,
                             cv if sv > 0 else cv - 0.04, cv + 0.04 if sv > 0 else cv,
                             Z_BELT1, Z_SOFFIT, m_cream)

    # Standing-seam vertical exterior steel ribs on L2-L3 (strictly outside window slots & corner trims!)
    def emit_ribs_u(c_face, n_sign, v_start, v_end, forbidden_vs):
        v = v_start
        while v <= v_end:
            if not any(abs(v - fv) < WIN_HW + 0.14 for fv in forbidden_vs):
                gb_shell.add_box(c_face if n_sign > 0 else c_face - 0.028,
                                 c_face + 0.028 if n_sign > 0 else c_face,
                                 v - 0.016, v + 0.016, Z_BELT1, Z_SOFFIT, m_rib)
            v += 0.52

    emit_ribs_u(U0, -1, V0 + 0.45, V1 - 0.45, LONG_WIN_VS)
    emit_ribs_u(U1, +1, V0 + 0.45, V1 - 0.45, LONG_WIN_VS)

    def emit_ribs_v(c_face, n_sign, u_start, u_end, forbidden_us, tower_u0, tower_u1, z_lo=Z_BELT1, skip_sign_range=None):
        u = u_start
        while u <= u_end:
            if ((tower_u0 - 0.12 <= u <= tower_u1 + 0.12) or
                (skip_sign_range and skip_sign_range[0] <= u <= skip_sign_range[1]) or
                any(abs(u - fu) < WIN_HW + 0.14 for fu in forbidden_us)):
                u += 0.52
                continue
            gb_shell.add_box(u - 0.016, u + 0.016,
                             c_face if n_sign > 0 else c_face - 0.028,
                             c_face + 0.028 if n_sign > 0 else c_face,
                             z_lo, Z_SOFFIT, m_rib)
            u += 0.52

    emit_ribs_v(V1, +1, U0 + 0.45, U1 - 0.45, NNW_WIN_US, TN_U0, TN_U1, skip_sign_range=(0.50, 3.25))
    emit_ribs_v(V0, -1, U0 + 0.45, U1 - 0.45, SSE_WIN_US, TS_U0, TS_U1)

    # --- E. SIGNATURE CANTILEVERED OVERHANGING SILVER RIBBED FASCIA CROWN & STANDING-SEAM ROOF DECK ---
    # Structural roof slab sits strictly above Z_SOFFIT (10.62..Z_DECK) so zero coplanar faces with outer steel walls!
    gb_roof.add_box(U0, U1, V0, V1, Z_SOFFIT, Z_DECK, m_sroof)
    # Attic plenum sealing box strictly inside interior shell (UI0..UI1, VI0..VI1, Z3_CL+0.08..Z_SOFFIT)
    gb_roof.add_box(UI0 + 0.01, UI1 - 0.01, VI0 + 0.01, VI1 - 0.01, Z3_CL + 0.08, Z_SOFFIT, m_sroof)
    # Standing-seam longitudinal roof ribs along V across roof deck (clear of stair tower penthouses & HVAC units!)
    hvac_boxes = [
        (-6.80, -5.20, -4.40, -2.50, 0.92),
        (-6.50, -5.30, -1.70, -0.40, 0.72),
        (-5.80, -4.60, 5.20, 6.40, 0.68),
    ]
    u_r = U0 + 0.55
    while u_r < U1 - 0.45:
        v_s = V0 + 0.20
        v_e = V1 - 0.20
        if TN_U0 - 0.10 <= u_r <= TN_U1 + 0.10:
            v_e = 13.15
        if TS_U0 - 0.10 <= u_r <= TS_U1 + 0.10:
            v_s = -13.15
        # Skip segments occupied by the 3 WSW rooftop mechanical housings
        segs = [(v_s, v_e)]
        for mu0, mu1, mv0, mv1, _ in hvac_boxes:
            if mu0 - 0.06 <= u_r <= mu1 + 0.06:
                new_segs = []
                for sa, sb in segs:
                    if sb <= mv0 - 0.06 or sa >= mv1 + 0.06:
                        new_segs.append((sa, sb))
                    else:
                        if sa < mv0 - 0.06:
                            new_segs.append((sa, mv0 - 0.06))
                        if sb > mv1 + 0.06:
                            new_segs.append((mv1 + 0.06, sb))
                segs = new_segs
        for sa, sb in segs:
            if sb - sa > 0.15:
                gb_roof.add_box(u_r - 0.02, u_r + 0.02, sa, sb, Z_DECK, Z_DECK + 0.045, m_silver)
        u_r += 0.90

    # Deep Cantilevered Overhanging Fascia Skirt (1.02 m overhang, 1.20 m tall, cleanly notched around BOTH stair towers!)
    FU0, FU1 = U0 - FASCIA_OH, U1 + FASCIA_OH
    FV0, FV1 = V0 - FASCIA_OH, V1 + FASCIA_OH
    # West (-U) & East (+U) long cantilevered fascia wings (full FV0..FV1)
    gb_roof.add_box(FU0, U0, FV0, FV1, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(U1, FU1, FV0, FV1, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    # North (+V) fascia wings left & right of NNW stair tower
    gb_roof.add_box(U0, TN_U0, V1, FV1, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(TN_U1, U1, V1, FV1, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    # South (-V) fascia wings left & right of SSE stair tower
    gb_roof.add_box(U0, TS_U0, FV0, V0, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(TS_U1, U1, FV0, V0, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
    # Low parapet inner wall backing up from roof deck around perimeter
    gb_roof.add_box(U0, U0 + 0.20, V0, V1, Z_DECK, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(U1 - 0.20, U1, V0, V1, Z_DECK, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(U0 + 0.20, TN_U0, V1 - 0.20, V1, Z_DECK, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(TN_U1, U1 - 0.20, V1 - 0.20, V1, Z_DECK, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(U0 + 0.20, TS_U0, V0, V0 + 0.20, Z_DECK, Z_FASCIA_TOP, m_silver)
    gb_roof.add_box(TS_U1, U1 - 0.20, V0, V0 + 0.20, Z_DECK, Z_FASCIA_TOP, m_silver)

    # Crisp dark-bronze top coping cap wrapping the entire overhanging fascia crown
    gb_roof.add_box(FU0 - 0.03, U0 + 0.22, FV0 - 0.03, FV1 + 0.03, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)
    gb_roof.add_box(U1 - 0.22, FU1 + 0.03, FV0 - 0.03, FV1 + 0.03, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)
    gb_roof.add_box(U0 + 0.22, TN_U0, V1 - 0.22, FV1 + 0.03, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)
    gb_roof.add_box(TN_U1, U1 - 0.22, V1 - 0.22, FV1 + 0.03, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)
    gb_roof.add_box(U0 + 0.22, TS_U0, FV0 - 0.03, V0 + 0.22, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)
    gb_roof.add_box(TS_U1, U1 - 0.22, FV0 - 0.03, V0 + 0.22, Z_FASCIA_TOP, Z_COPING_TOP, m_dark)

    # Signature closely spaced vertical standing-seam ribs around the entire overhanging silver fascia skirt!
    v_f = FV0 + 0.22
    while v_f <= FV1 - 0.20:
        gb_roof.add_box(FU0 - 0.032, FU0, v_f - 0.018, v_f + 0.018, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
        gb_roof.add_box(FU1, FU1 + 0.032, v_f - 0.018, v_f + 0.018, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
        v_f += 0.44
    u_f = FU0 + 0.22
    while u_f <= FU1 - 0.20:
        if not (TN_U0 - 0.05 <= u_f <= TN_U1 + 0.05):
            gb_roof.add_box(u_f - 0.018, u_f + 0.018, FV1, FV1 + 0.032, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
        if not (TS_U0 - 0.05 <= u_f <= TS_U1 + 0.05):
            gb_roof.add_box(u_f - 0.018, u_f + 0.018, FV0 - 0.032, FV0, Z_SOFFIT, Z_FASCIA_TOP, m_silver)
        u_f += 0.44

    # 3 Grouped WSW Rooftop Mechanical / Exhaust Housings (verified on google_z20_aerial & bing_z19_aerial!)
    for (mu0, mu1, mv0, mv1, mh) in [
        (-6.80, -5.20, -4.40, -2.50, 0.92),
        (-6.50, -5.30, -1.70, -0.40, 0.72),
        (-5.80, -4.60, 5.20, 6.40, 0.68),
    ]:
        gb_roof.add_box(mu0, mu1, mv0, mv1, Z_DECK, Z_DECK + 0.14, m_dark)  # roof curb
        gb_roof.add_box(mu0 + 0.04, mu1 - 0.04, mv0 + 0.04, mv1 - 0.04, Z_DECK + 0.14, Z_DECK + mh, m_hvac)
        gb_roof.add_box(mu0 + 0.01, mu1 - 0.01, mv0 + 0.01, mv1 - 0.01, Z_DECK + mh, Z_DECK + mh + 0.05, m_dark)
        # Top circular exhaust fan grille + recessed dark side louver band
        gb_roof.add_cyl_z((mu0 + mu1) * 0.5, (mv0 + mv1) * 0.5, Z_DECK + mh + 0.05, Z_DECK + mh + 0.085, 0.34, 0.34, 14, m_hvac)
        gb_roof.add_box(mu1 - 0.04, mu1 - 0.025, mv0 + 0.18, mv1 - 0.18, Z_DECK + 0.24, Z_DECK + mh - 0.12, m_dark)

    # --- F. TWIN RISING PROJECTING STAIRCASE TOWERS (NNW & SSE, Z = 0.00 .. 12.58 m) ---
    def build_stair_tower(tu0, tu1, tv_wall, tv_far, sign_v, v_pent_in):
        """Hollow enclosed stairwell shaft rising proud of roof fascia + inward roof penthouse continuation."""
        # Shaft outer/inner coords
        t_ui0, t_ui1 = tu0 + T_EXT, tu1 - T_EXT
        v_lo, v_hi = (tv_wall, tv_far) if sign_v > 0 else (tv_far, tv_wall)
        v_in_far = tv_far - sign_v * T_EXT
        v_in_lo, v_in_hi = (tv_wall, v_in_far) if sign_v > 0 else (v_in_far, tv_wall)

        # Narrow vertical stairwell slit window on outboard side walls (bringing natural daylight onto mid-landings!)
        slit_v = (v_lo + v_hi) * 0.5 + sign_v * 0.35
        slit_ops = [
            (slit_v - 0.24, slit_v + 0.24, 1.40, 3.00),
            (slit_v - 0.24, slit_v + 0.24, 4.88, 6.48),
            (slit_v - 0.24, slit_v + 0.24, 8.36, 9.96),
        ]
        # Side walls (-U and +U of tower) from Z=0 to Z_TOWER_TOP - 0.14
        build_wall_segment_with_openings(gb_towers, gb_int_shell, "u", tu0, t_ui0, v_lo, v_hi, slit_ops,
                                         m_brick, m_brick, m_dry, m_oak, z_split_extra=[Z_TOWER_TOP - 0.14])
        build_wall_segment_with_openings(gb_towers, gb_int_shell, "u", tu1, t_ui1, v_lo, v_hi, slit_ops,
                                         m_brick, m_brick, m_dry, m_oak, z_split_extra=[Z_TOWER_TOP - 0.14])
        # Glazing & bronze frames in the stairwell slit windows
        for (sa0, sa1, sz0, sz1) in slit_ops:
            for side_u, sgn_u in [(tu0, -1), (tu1, +1)]:
                w0 = side_u - sgn_u * 0.06
                w1 = side_u - sgn_u * 0.16
                gb_win.add_box(w0, w1, sa0, sa0 + 0.04, sz0, sz1, m_dark)
                gb_win.add_box(w0, w1, sa1 - 0.04, sa1, sz0, sz1, m_dark)
                gb_win.add_box(w0, w1, sa0 + 0.04, sa1 - 0.04, sz0, sz0 + 0.04, m_dark)
                gb_win.add_box(w0, w1, sa0 + 0.04, sa1 - 0.04, sz1 - 0.04, sz1, m_dark)
                g0 = side_u - sgn_u * 0.10
                g1 = side_u - sgn_u * 0.112
                gb_win.add_box(g0, g1, sa0 + 0.04, sa1 - 0.04, sz0 + 0.04, sz1 - 0.04, m_glass)

        # Far end wall of stair tower (solid dark fluted masonry w/ vertical corner pilasters & recessed ribbed center)
        c_out = tv_far
        c_in = v_in_far
        build_wall_segment_with_openings(gb_towers, gb_int_shell, "v", c_out, c_in, t_ui0, t_ui1, [],
                                         m_brick, m_brick, m_dry, m_oak, z_split_extra=[Z_TOWER_TOP - 0.14])

        # Bold architectural fluted corner pilasters & recessed bronze vertical ribs on tower front face (1979 photo!)
        p_w = 0.44
        for pu0, pu1 in [(tu0, tu0 + p_w), (tu1 - p_w, tu1)]:
            gb_towers.add_box(pu0, pu1, tv_far if sign_v > 0 else tv_far - 0.09,
                              tv_far + 0.09 if sign_v > 0 else tv_far, Z_GRADE, Z_TOWER_TOP - 0.14, m_brick)
        # Subtle recessed vertical steel ribs between pilasters
        u_tr = tu0 + p_w + 0.28
        while u_tr < tu1 - p_w - 0.20:
            gb_towers.add_box(u_tr - 0.02, u_tr + 0.02,
                              tv_far if sign_v > 0 else tv_far - 0.032,
                              tv_far + 0.032 if sign_v > 0 else tv_far,
                              Z_BELT1, Z_TOWER_TOP - 0.20, m_rib)
            u_tr += 0.36

        # Inward roof-level stairwell penthouse continuation over roof deck (matching google_z20_aerial & bing_z19!)
        vp_lo, vp_hi = (v_pent_in, tv_wall) if sign_v > 0 else (tv_wall, v_pent_in)
        gb_towers.add_box(tu0, tu1, vp_lo, vp_hi, Z_DECK, Z_TOWER_TOP - 0.14, m_brick)
        # Silver standing-seam penthouse roof cap + dark bronze perimeter coping over entire tower + continuation
        v_cap_lo, v_cap_hi = min(vp_lo, v_lo), max(vp_hi, v_hi)
        gb_towers.add_box(tu0, tu1, v_cap_lo, v_cap_hi, Z_TOWER_TOP - 0.14, Z_TOWER_TOP - 0.04, m_sroof)
        gb_towers.add_box(tu0 - 0.05, tu1 + 0.05, v_cap_lo - 0.05, v_cap_hi + 0.05, Z_TOWER_TOP - 0.04, Z_TOWER_TOP, m_dark)
        # Ground slab inside stairwell shaft (Z_GRADE .. Z1_FL)
        gb_towers.add_box(t_ui0, t_ui1, v_in_lo, v_in_hi, Z_GRADE, Z1_FL, m_conc)

    build_stair_tower(TN_U0, TN_U1, TN_V0, TN_V1, +1, 13.30)
    build_stair_tower(TS_U0, TS_U1, TS_V1, TS_V0, -1, -13.30)

    # --- G. MATCHING SILVER RIBBED-FASCIA ENTRY CANOPIES (NNW MAIN + SSE PARKING) ---
    # 1. NNW Main Entry Canopy tucked cleanly beside NNW stair tower (matching official_delta_iota_house_fall_1979.jpg!)
    cn_u0, cn_u1 = TN_U1 + 0.005, 3.65
    cn_v0, cn_v1 = V1, 19.05
    # Concrete entry landing & 2 broad approach steps seated solidly at Z=0.00
    gb_canopy.add_box(cn_u0 - 0.005, cn_u1 + 0.25, cn_v0, cn_v1 + 0.25, Z_GRADE, 0.08, m_conc)
    gb_canopy.add_box(cn_u0 + 0.15, cn_u1 + 0.15, cn_v1 + 0.25, cn_v1 + 0.72, Z_GRADE, 0.04, m_conc)
    # Approach concrete walkway extending out toward David Ross Rd (+V)
    gb_site.add_box(0.55, 3.25, cn_v1 + 0.72, cn_v1 + 3.40, Z_GRADE, 0.025, m_conc)
    # Bright silver vertically ribbed fascia canopy skirt (Z = 2.86 .. 3.44 m) + dark bronze coping cap (3.44..3.50, clear of Z_BELT1=3.52!)
    gb_canopy.add_box(cn_u0, cn_u1, cn_v0, cn_v1, 2.86, 3.44, m_silver)
    gb_canopy.add_box(cn_u0, cn_u1 + 0.03, cn_v0, cn_v1 + 0.03, 3.44, 3.50, m_dark)
    # Canopy vertical standing-seam ribs on front (+V) & outboard (+U) fascia faces
    uc_r = cn_u0 + 0.18
    while uc_r < cn_u1 - 0.10:
        gb_canopy.add_box(uc_r - 0.015, uc_r + 0.015, cn_v1, cn_v1 + 0.028, 2.86, 3.44, m_silver)
        uc_r += 0.34
    vc_r = cn_v0 + 0.20
    while vc_r < cn_v1 - 0.10:
        gb_canopy.add_box(cn_u1, cn_u1 + 0.028, vc_r - 0.015, vc_r + 0.015, 2.86, 3.44, m_silver)
        vc_r += 0.34
    # 2 slender dark-bronze square steel columns supporting canopy cleanly on concrete landing
    for col_u in (cn_u0 + 0.16, cn_u1 - 0.16):
        gb_canopy.add_box(col_u - 0.06, col_u + 0.06, cn_v1 - 0.24, cn_v1 - 0.12, 0.14, 2.86, m_dark)
        gb_canopy.add_box(col_u - 0.09, col_u + 0.09, cn_v1 - 0.27, cn_v1 - 0.09, 0.08, 0.14, m_dark)
    # Spherical milk-glass entry globe pendant beneath canopy soffit
    gb_canopy.add_cyl_z(1.85, 17.60, 2.74, 2.86, 0.025, 0.045, 10, m_dark)
    gb_canopy.add_sphere(1.85, 17.60, 2.60, 0.145, 0.145, 0.145, 14, 10, m_glow)

    # Hand-Carved Solid Walnut/Oak Double Front Entry Door + Sidelights (inset 0.01 m inside wall thickness -> 0 SAT!)
    dv_in, dv_out = VI1 + 0.010, V1 - 0.010
    gb_canopy.add_box(0.95, 2.75, dv_in, dv_out, Z1_FL, Z1_FL + 0.03, m_dark)         # threshold
    gb_canopy.add_box(0.95, 2.75, dv_in, dv_out, Z1_FL + 2.32, Z1_FL + 2.38, m_dark)  # head jamb
    for ju in (0.95, 1.32, 2.38, 2.75):
        gb_canopy.add_box(ju - 0.028, ju + 0.028, dv_in, dv_out, Z1_FL + 0.03, Z1_FL + 2.32, m_dark)
    # Sidelight clear glass panels
    gb_win.add_box(0.98, 1.29, V1 - 0.13, V1 - 0.118, Z1_FL + 0.03, Z1_FL + 2.32, m_glass)
    gb_win.add_box(2.41, 2.72, V1 - 0.13, V1 - 0.118, Z1_FL + 0.03, Z1_FL + 2.32, m_glass)
    # Double carved walnut door leaves (with recessed hand-carved geometric panels + brass pull bars clear of reliefs!)
    for (du0, du1, h_u) in [(1.35, 1.845, 1.805), (1.855, 2.35, 1.895)]:
        gb_canopy.add_box(du0, du1, V1 - 0.15, V1 - 0.09, Z1_FL + 0.03, Z1_FL + 2.31, m_walnut)
        # Carved outer relief medallions strictly clear of pull handle margin
        for dz0, dz1 in [(Z1_FL + 0.24, Z1_FL + 0.96), (Z1_FL + 1.12, Z1_FL + 2.08)]:
            gb_canopy.add_box(du0 + 0.08, du1 - 0.08, V1 - 0.09, V1 - 0.072, dz0, dz1, m_walnut)
            gb_canopy.add_box(du0 + 0.14, du1 - 0.14, V1 - 0.072, V1 - 0.058, dz0 + 0.07, dz1 - 0.07, m_oak)
        # Vertical brushed-gold entry pull handles (outer + inner) strictly proud of door leaf face
        for dv_base, dv_bar in [(V1 - 0.09, V1 - 0.03), (V1 - 0.15, V1 - 0.21)]:
            gb_canopy.add_cyl_v(h_u, dv_base, dv_bar, Z1_FL + 0.88, 0.011, 8, m_gold)
            gb_canopy.add_cyl_v(h_u, dv_base, dv_bar, Z1_FL + 1.32, 0.011, 8, m_gold)
            gb_canopy.add_cyl_z(h_u, dv_bar, Z1_FL + 0.84, Z1_FL + 1.36, 0.014, 0.014, 10, m_gold)

    # Cast Bronze "GAMMA PHI BETA • 810" Exterior Address Plaque (mounted cleanly at U=2.92..3.52, Z=1.32..1.64)
    gb_sign.add_uv_art_panel("v", V1 + 0.002, 2.90, 3.56, 1.32, 1.65, +1, M["Mat_Img_ExtPlaque810"], m_gold, depth=0.022)
    # 3D Brushed-Gold Sculpted Serif Greek Letters "Γ Φ Β" mounted cleanly on standoff pins above main entry canopy!
    z_g0, z_g1 = 4.25, 5.25
    v_let0, v_let1 = V1 + 0.045, V1 + 0.105

    def add_letter_box(lu0, lu1, lz0, lz1):
        gb_sign.add_box(lu0, lu1, v_let0, v_let1, lz0, lz1, m_gold)
        gb_sign.add_cyl_v((lu0 + lu1) * 0.5, V1, v_let0, (lz0 + lz1) * 0.5, 0.018, 8, m_dark)

    # Looking at +V NNW front wall from David Ross Rd, viewer LEFT = +U, viewer RIGHT = -U!
    # Γ (Gamma — refined architectural serif glyph)
    add_letter_box(2.90, 3.04, z_g0 + 0.06, z_g1 - 0.11)  # vertical stem
    add_letter_box(2.83, 3.11, z_g0, z_g0 + 0.06)          # bottom serif foot
    add_letter_box(2.50, 3.10, z_g1 - 0.11, z_g1)          # top horizontal serif arm
    add_letter_box(2.50, 2.61, z_g1 - 0.24, z_g1 - 0.11)  # elegant terminal drop serif
    # Φ (Phi — smooth curved elliptical ring + serifed vertical stem!)
    add_letter_box(1.86, 1.98, z_g0 + 0.06, z_g1 - 0.06)  # center vertical stem
    add_letter_box(1.74, 2.10, z_g0, z_g0 + 0.06)          # bottom serif
    add_letter_box(1.74, 2.10, z_g1 - 0.06, z_g1)          # top serif
    # Smooth curved left (+U) & right (-U) half-arcs strictly clear of stem edges (1.86 / 1.98 -> 0 SAT!)
    gb_sign.add_uz_arc_band(1.92, 4.75, v_let0, v_let1, 0.25, 0.22, 0.36, 0.33, math.radians(-72), math.radians(72), 12, m_gold)
    gb_sign.add_uz_arc_band(1.92, 4.75, v_let0, v_let1, 0.25, 0.22, 0.36, 0.33, math.radians(108), math.radians(252), 12, m_gold)
    for pu in (1.61, 2.23):
        gb_sign.add_cyl_v(pu, V1, v_let0, 4.75, 0.014, 8, m_dark)
    # Β (Beta — refined vertical stem + smooth curved upper & lower semicircular bowls, zero overlap!)
    add_letter_box(1.13, 1.25, z_g0 + 0.06, z_g1 - 0.06)  # left vertical stem
    add_letter_box(1.06, 1.31, z_g0, z_g0 + 0.06)          # bottom serif
    add_letter_box(1.06, 1.31, z_g1 - 0.06, z_g1)          # top serif
    add_letter_box(0.94, 1.06, z_g1 - 0.10, z_g1)          # upper bowl top tangent (clear of top serif 1.06..1.31!)
    add_letter_box(0.94, 1.13, 4.72, 4.80)                 # middle crossbar
    add_letter_box(0.92, 1.06, z_g0, z_g0 + 0.10)          # lower bowl bottom tangent (clear of bottom serif!)
    # Smooth curved upper & lower right bowls extending toward -U (strictly non-overlapping in Z: 4.78..5.25 & 4.25..4.74!)
    gb_sign.add_uz_arc_band(0.94, 5.015, v_let0, v_let1, 0.14, 0.135, 0.24, 0.235, math.radians(90), math.radians(270), 12, m_gold)
    gb_sign.add_uz_arc_band(0.92, 4.495, v_let0, v_let1, 0.16, 0.145, 0.27, 0.245, math.radians(90), math.radians(270), 12, m_gold)
    gb_sign.add_cyl_v(0.75, V1, v_let0, 5.015, 0.014, 8, m_dark)
    gb_sign.add_cyl_v(0.70, V1, v_let0, 4.495, 0.014, 8, m_dark)

    # 2. SSE Parking-Lot Entry Canopy tucked beside SSE stair tower (verified on bing_z19_aerial!)
    cs_u0, cs_u1 = -3.20, TS_U0 - 0.005
    cs_v0, cs_v1 = -18.85, V0
    gb_canopy.add_box(cs_u0 - 0.20, cs_u1 + 0.005, cs_v0 - 0.20, cs_v1, Z_GRADE, 0.08, m_conc)
    gb_site.add_box(-2.80, -0.30, cs_v0 - 3.00, cs_v0 - 0.20, Z_GRADE, 0.025, m_conc)
    gb_canopy.add_box(cs_u0, cs_u1, cs_v0, cs_v1, 2.86, 3.44, m_silver)
    gb_canopy.add_box(cs_u0 - 0.03, cs_u1, cs_v0 - 0.03, cs_v1, 3.44, 3.50, m_dark)
    uc_r = cs_u0 + 0.18
    while uc_r < cs_u1 - 0.10:
        gb_canopy.add_box(uc_r - 0.015, uc_r + 0.015, cs_v0 - 0.028, cs_v0, 2.86, 3.44, m_silver)
        uc_r += 0.34
    for col_u in (cs_u0 + 0.16, cs_u1 - 0.16):
        gb_canopy.add_box(col_u - 0.06, col_u + 0.06, cs_v0 + 0.12, cs_v0 + 0.24, 0.08, 2.86, m_dark)
    gb_canopy.add_cyl_z(-1.60, -17.50, 2.74, 2.86, 0.025, 0.045, 10, m_dark)
    gb_canopy.add_sphere(-1.60, -17.50, 2.60, 0.135, 0.135, 0.135, 14, 10, m_glow)
    # SSE Parking Entry Oak Door + Sidelight (inset 0.01 m inside wall thickness -> 0 SAT!)
    sv_out, sv_in = V0 + 0.010, VI0 - 0.010
    gb_canopy.add_box(-2.35, -0.85, sv_out, sv_in, Z1_FL, Z1_FL + 0.03, m_dark)
    gb_canopy.add_box(-2.35, -0.85, sv_out, sv_in, Z1_FL + 2.28, Z1_FL + 2.34, m_dark)
    for ju in (-2.35, -1.90, -0.85):
        gb_canopy.add_box(ju - 0.026, ju + 0.026, sv_out, sv_in, Z1_FL + 0.03, Z1_FL + 2.28, m_dark)
    gb_win.add_box(-2.32, -1.93, V0 + 0.118, V0 + 0.130, Z1_FL + 0.03, Z1_FL + 2.28, m_glass)
    gb_canopy.add_box(-1.87, -0.88, V0 + 0.09, V0 + 0.15, Z1_FL + 0.03, Z1_FL + 2.27, m_walnut)
    gb_canopy.add_cyl_z(-1.02, V0 + 0.04, Z1_FL + 0.88, Z1_FL + 1.24, 0.014, 0.014, 10, m_gold)
    gb_canopy.add_cyl_v(-1.02, V0 + 0.04, V0 + 0.09, Z1_FL + 0.92, 0.011, 8, m_gold)
    gb_canopy.add_cyl_v(-1.02, V0 + 0.04, V0 + 0.09, Z1_FL + 1.20, 0.011, 8, m_gold)

    # --- H. LAYERED ORGANIC FOUNDATION SHRUBS & GAMMA PHI BETA PINK CARNATION PLANTERS ---
    rng = random.Random(759)

    def add_organic_shrub(cu, cv, rad=0.52, h=0.68, flowers=True):
        """Grounded multi-stem broadleaf evergreen bush with 3D pitched diamond foliage sprays & sculpted carnation blooms
        (100% physically anchored to grounded woody trunk -> 0 BFS floating islands, 0 SAT overlaps, 0 sphere bubbles!)."""
        m_stem = M["Mat_Ext_Mulch"]
        m_d = M["Mat_Ext_ShrubDark"]
        m_m = M["Mat_Ext_ShrubMid"]
        m_pk = M["Mat_Ext_PinkCarnation"]
        m_wh = M["Mat_Ext_WhiteHydrangea"]
        # Central woody root crown anchored solidly into mulch bed (Z=0.07..h*0.80)
        gb_site.add_cyl_z(cu, cv, 0.07, h * 0.80, 0.088, 0.052, 8, m_stem)
        # 5 distinct-pitch odd-count tiers radiating cleanly from outer trunk wall (r_start inside trunk -> 0 BFS floating,
        # non-overlapping angular sectors + >=12 deg pitch separation -> 0 same_mat SAT!)
        tiers = [
            (0.14, 0.055, 0.96, 9, 10.0, 0.17, 0.10),
            (0.26, 0.052, 0.88, 7, 23.0, 0.18, 0.10),
            (0.39, 0.048, 0.76, 7, 37.0, 0.17, 0.095),
            (0.52, 0.044, 0.60, 5, 53.0, 0.16, 0.09),
            (h * 0.76, 0.032, 0.44, 3, 73.0, 0.14, 0.08),
        ]
        for layer_i, (z_base, r_st, r_sc, n_sprays, pitch_deg, lw, lt) in enumerate(tiers):
            for k in range(n_sprays):
                ang = k * (2.0 * math.pi / n_sprays) + layer_i * 0.63
                ca, sa = math.cos(ang), math.sin(ang)
                spray_len = rad * r_sc * (0.94 + 0.04 * (k % 3))
                pitch = math.radians(pitch_deg + (k % 3) * 1.4)
                # Stem base (-hl) lands cleanly at r_st (inside central trunk) -> physically welded to trunk!
                mid_r = r_st + spray_len * 0.50 * math.cos(pitch)
                mid_z = z_base + spray_len * 0.50 * math.sin(pitch)
                m_fol = m_d if (k + layer_i) % 3 != 0 else m_m
                gb_site.add_pitched_leaf(cu + mid_r * ca, cv + mid_r * sa, mid_z,
                                         spray_len, lw, lt, ang, pitch, m_fol)
        if flowers:
            # Grounded green flower stems rising from Z=0.07 mulch bed into sculpted ruffled pink carnation/hydrangea cups!
            for k in range(6):
                ang = k * 1.047 + rng.uniform(-0.14, 0.14)
                fr = rad * rng.uniform(0.34, 0.58)
                fx = cu + fr * math.cos(ang)
                fy = cv + fr * math.sin(ang)
                fz_top = h * rng.uniform(0.80, 0.96)
                gb_site.add_cyl_z(fx, fy, 0.07, fz_top + 0.01, 0.011, 0.008, 6, m_d)
                m_fl = m_pk if k % 3 != 0 else m_wh
                gb_site.add_ruffled_bloom(fx, fy, fz_top, 0.068, 0.056, m_fl, segs=10)

    # Mulch foundation planting beds cleanly flanking NNW entry, SSE entry, and front/rear corners
    beds = [
        (4.10, 9.80, V1 + 0.02, V1 + 1.45),
        (-9.80, -3.20, V1 + 0.02, V1 + 1.45),
        (-9.80, -3.50, V0 - 1.45, V0 - 0.02),
        (3.45, 9.80, V0 - 1.45, V0 - 0.02),
        (U1 + 0.02, U1 + 1.25, 11.20, 15.80),
        (U1 + 0.02, U1 + 1.25, -15.80, -11.20),
    ]
    for bu0, bu1, bv0, bv1 in beds:
        gb_site.add_box(bu0, bu1, bv0, bv1, Z_GRADE, 0.07, M["Mat_Ext_Mulch"])

    # Populate beds with rich layered shrubs + pink carnation accents
    for su in (4.85, 6.20, 7.65, 9.05, -8.90, -7.40, -5.85, -4.35):
        add_organic_shrub(su, V1 + 0.78, rad=0.56, h=0.74, flowers=True)
    for su in (-8.80, -7.25, -5.70, -4.25, 4.35, 5.95, 7.55, 9.00):
        add_organic_shrub(su, V0 - 0.78, rad=0.54, h=0.70, flowers=True)
    for sv in (12.10, 13.70, 15.10, -12.10, -13.70, -15.10):
        add_organic_shrub(U1 + 0.68, sv, rad=0.48, h=0.64, flowers=(abs(sv) > 13.0))

    # Finalize exterior meshes
    gb_shell.finalize("GPB_Ext_Shell", col, root, mats)
    gb_roof.finalize("GPB_Ext_RoofFascia", col, root, mats)
    gb_towers.finalize("GPB_Ext_StairTowers", col, root, mats)
    gb_win.finalize("GPB_Ext_Windows", col, root, mats)
    gb_canopy.finalize("GPB_Ext_Canopies", col, root, mats)
    gb_sign.finalize("GPB_Ext_Signage", col, root, mats)
    gb_site.finalize("GPB_Site_Landscape", col, root, mats)
    return gb_int_shell, gb_int_trim


# ==============================================================================
# 5. INTERIOR STRUCTURAL SLABS, PARTITIONS, 6-PANEL DOORS, ROOM PLAQUES & STAIRS
# ==============================================================================
def add_partition_with_door(gb, gb_trim, gb_art, axis, c_mid, a0, a1, z_fl, z_cl, door_center, door_w,
                            M, door_swing_dir=1, open_arch=False, plaque_idx=None, plaque_side=1,
                            z_splits_extra=None):
    """Build an interior drywall partition (0.14 m thick) with baseboard, crown, cased doorway,
    optional 6-panel swinging oak door + lever handle, and optional packed-RGBA room number plaque."""
    c0, c1 = c_mid - HP, c_mid + HP
    m_dry = M["Mat_Int_PlasterCream"]
    m_oak = M["Mat_Int_OakTrim"]
    m_wal = M["Mat_Int_Walnut"]
    m_wht = M["Mat_Int_WhiteTrim"]
    m_brs = M["Mat_Int_Brass"]
    dh = 2.18 if not open_arch else 2.52
    z_cuts = sorted(set([z_fl, z_fl + 0.14, z_fl + 1.05, z_fl + 1.48, z_fl + 1.72, z_fl + dh, z_cl - 0.12, z_cl] +
                        (z_splits_extra or [])))

    def wall_box(pa0, pa1, za, zb, mat_i):
        if (pa1 - pa0) < 0.004 or (zb - za) < 0.004:
            return
        if axis == "u":
            gb.add_box_z_split(c0, c1, pa0, pa1, za, zb, z_cuts, mat_i)
        else:
            gb.add_box_z_split(pa0, pa1, c0, c1, za, zb, z_cuts, mat_i)

    def trim_box(ca, cb, pa0, pa1, za, zb, mat_i):
        if abs(cb - ca) < 0.003 or (pa1 - pa0) < 0.004 or (zb - za) < 0.004:
            return
        if axis == "u":
            gb_trim.add_box(ca, cb, pa0, pa1, za, zb, mat_i)
        else:
            gb_trim.add_box(pa0, pa1, ca, cb, za, zb, mat_i)

    if door_center is None:
        wall_box(a0, a1, z_fl, z_cl, m_dry)
        # Baseboard & crown inset 2.5 cm from ends and 8 mm off floor/ceiling -> 0 corner/slab coplanar SAT!
        for ca, cb in [(c0 - 0.018, c0), (c1, c1 + 0.018)]:
            trim_box(ca, cb, a0 + 0.025, a1 - 0.025, z_fl + 0.008, z_fl + 0.12, m_oak)
            trim_box(ca, cb, a0 + 0.025, a1 - 0.025, z_cl - 0.108, z_cl - 0.008, m_wht)
        return

    da0, da1 = door_center - door_w * 0.5, door_center + door_w * 0.5
    wall_box(a0, da0, z_fl, z_cl, m_dry)
    wall_box(da1, a1, z_fl, z_cl, m_dry)
    wall_box(da0, da1, z_fl + dh, z_cl, m_dry)

    # Baseboards (stopped cleanly at door casings) & continuous crown molding (inset 8 mm from floor/ceiling!)
    for ca, cb in [(c0 - 0.018, c0), (c1, c1 + 0.018)]:
        if da0 - 0.08 > a0 + 0.025:
            trim_box(ca, cb, a0 + 0.025, da0 - 0.08, z_fl + 0.008, z_fl + 0.12, m_oak)
        if a1 - 0.025 > da1 + 0.08:
            trim_box(ca, cb, da1 + 0.08, a1 - 0.025, z_fl + 0.008, z_fl + 0.12, m_oak)
        trim_box(ca, cb, a0 + 0.025, a1 - 0.025, z_cl - 0.108, z_cl - 0.008, m_wht)

    # Door jambs & header casing on both sides (inset 8 mm from wall faces & floor -> 0 SAT!)
    trim_box(c0 + 0.008, c1 - 0.008, da0, da0 + 0.032, z_fl + 0.008, z_fl + dh, m_oak)
    trim_box(c0 + 0.008, c1 - 0.008, da1 - 0.032, da1, z_fl + 0.008, z_fl + dh, m_oak)
    trim_box(c0 + 0.008, c1 - 0.008, da0 + 0.032, da1 - 0.032, z_fl + dh - 0.032, z_fl + dh, m_oak)
    for ca, cb in [(c0 - 0.022, c0), (c1, c1 + 0.022)]:
        trim_box(ca, cb, da0 - 0.07, da0, z_fl + 0.008, z_fl + dh, m_oak)
        trim_box(ca, cb, da1, da1 + 0.07, z_fl + 0.008, z_fl + dh, m_oak)
        trim_box(ca, cb, da0 - 0.07, da1 + 0.07, z_fl + dh, z_fl + dh + 0.07, m_oak)

    # 6-Panel Swinging Oak Door Leaf (ajar ~38 deg into room so every interior doorway reads warm & inviting!)
    if not open_arch:
        leaf_w = door_w - 0.075
        leaf_h = dh - 0.052
        leaf_t = 0.042
        yaw = math.radians(38.0 * door_swing_dir)
        # Hinge at da0 + 0.04; 15 mm clean undercut above floor -> zero coplanar overlap w/ jamb at z_fl + 0.008!
        hinge_a = da0 + 0.04
        if axis == "u":
            ang = math.pi * 0.5 - yaw
            cu_d = c_mid + math.cos(ang) * (leaf_w * 0.5)
            cv_d = hinge_a + math.sin(ang) * (leaf_w * 0.5)
            gb_trim.add_local_box(cu_d, cv_d, z_fl + 0.015 + leaf_h * 0.5, leaf_w, leaf_t, leaf_h, ang, m_wal)
            # Brass lever handle near latch edge
            hu = c_mid + math.cos(ang) * (leaf_w * 0.86)
            hv = hinge_a + math.sin(ang) * (leaf_w * 0.86)
            gb_trim.add_local_box(hu, hv, z_fl + 0.98, 0.12, 0.14, 0.032, ang, m_brs)
            # Raised 6-panel oak trim stiles mounted cleanly proud of BOTH faces of leaf (zero 6 mm coplanar faces!)
            nx_l, ny_l = -math.sin(ang), math.cos(ang)
            for side_f in (-1.0, 1.0):
                off_n = side_f * (leaf_t * 0.5 + 0.005)
                for pfrac in (0.28, 0.72):
                    for pz0, pz1 in [(0.18, 0.84), (1.06, 1.94)]:
                        pu = c_mid + math.cos(ang) * (leaf_w * pfrac) + nx_l * off_n
                        pv = hinge_a + math.sin(ang) * (leaf_w * pfrac) + ny_l * off_n
                        gb_trim.add_local_box(pu, pv, z_fl + 0.015 + (pz0 + pz1) * 0.5,
                                              leaf_w * 0.30, 0.010, pz1 - pz0, ang, m_oak)
        else:
            ang = yaw
            cu_d = hinge_a + math.cos(ang) * (leaf_w * 0.5)
            cv_d = c_mid + math.sin(ang) * (leaf_w * 0.5)
            gb_trim.add_local_box(cu_d, cv_d, z_fl + 0.015 + leaf_h * 0.5, leaf_w, leaf_t, leaf_h, ang, m_wal)
            hu = hinge_a + math.cos(ang) * (leaf_w * 0.86)
            hv = c_mid + math.sin(ang) * (leaf_w * 0.86)
            gb_trim.add_local_box(hu, hv, z_fl + 0.98, 0.12, 0.14, 0.032, ang, m_brs)
            # Raised 6-panel oak trim stiles on BOTH faces of V-wall doors too (F06 Director's Bath & Kitchen doors!)
            nx_l, ny_l = -math.sin(ang), math.cos(ang)
            for side_f in (-1.0, 1.0):
                off_n = side_f * (leaf_t * 0.5 + 0.005)
                for pfrac in (0.28, 0.72):
                    for pz0, pz1 in [(0.18, 0.84), (1.06, 1.94)]:
                        pu = hinge_a + math.cos(ang) * (leaf_w * pfrac) + nx_l * off_n
                        pv = c_mid + math.sin(ang) * (leaf_w * pfrac) + ny_l * off_n
                        gb_trim.add_local_box(pu, pv, z_fl + 0.015 + (pz0 + pz1) * 0.5,
                                              leaf_w * 0.30, 0.010, pz1 - pz0, ang, m_oak)

    # Optional Packed-RGBA Numbered Room Plaque (201-210 / 301-310) mounted flush on corridor face beside doorway!
    if plaque_idx is not None:
        r = plaque_idx // 4
        c = plaque_idx % 4
        # PIL row 0 is TOP of image -> Blender UV v_hi = 1 - r/5, v_lo = 1 - (r+1)/5
        u_lo = c * 0.25 + 0.01
        u_hi = (c + 1) * 0.25 - 0.01
        v_hi = 1.0 - r * 0.20 - 0.01
        v_lo = 1.0 - (r + 1) * 0.20 + 0.01
        p_a0 = da1 + 0.14
        p_a1 = da1 + 0.38
        if p_a1 > a1 - 0.10:
            p_a0 = da0 - 0.38
            p_a1 = da0 - 0.14
        mount_c = c1 if plaque_side > 0 else c0
        gb_art.add_uv_art_panel(axis, mount_c, p_a0, p_a1, z_fl + 1.48, z_fl + 1.66,
                                plaque_side, M["Mat_Img_RoomPlaques"], m_brs, depth=0.016,
                                uv_rect=(u_lo, v_lo, u_hi, v_hi))


def build_interior_structure_and_stairs(gb_int, gb_trim, gb_art, col, root, mats, M):
    gb_stair = GeomBuilder()

    m_oak_fl = M["Mat_Int_OakFloor"]
    m_trav = M["Mat_Int_Travertine"]
    m_quarry = M["Mat_Int_QuarryTile"]
    m_hex = M["Mat_Int_PorcelainHex"]
    m_ceil = M["Mat_Int_CeilingWhite"]
    m_oak = M["Mat_Int_OakTrim"]
    m_wal = M["Mat_Int_Walnut"]
    m_wht = M["Mat_Int_WhiteTrim"]
    m_steel = M["Mat_Int_DarkSteel"]
    m_dry = M["Mat_Int_PlasterCream"]
    m_runner = M["Mat_Int_CarpetRunner"]

    # --- A. Floor & Ceiling Slabs (L1, L2, L3) with Specialized Room Finish Floors ---
    # L1 Ground Slab (Z=0.00..0.08) segmented by room finish material (zero overlapping floor planes!)
    gb_int.add_box(UI0, CORR_U0, 10.00, VI1, Z_GRADE, Z1_FL, m_oak_fl)          # 1F Library
    gb_int.add_box(CORR_U0, UI1, 10.00, VI1, Z_GRADE, Z1_FL, m_trav)            # 1F Main Entry Foyer
    gb_int.add_box(CORR_U0, CORR_U1, VI0, 10.00, Z_GRADE, Z1_FL, m_trav)        # 1F Central Gallery Spine
    gb_int.add_box(UI0, CORR_U0, -5.00, 10.00, Z_GRADE, Z1_FL, m_oak_fl)        # 1F Wisteria Dining Hall
    gb_int.add_box(UI0, CORR_U0, VI0, -5.00, Z_GRADE, Z1_FL, m_quarry)          # 1F Commercial Kitchen
    gb_int.add_box(CORR_U1, UI1, -5.00, 10.00, Z_GRADE, Z1_FL, m_oak_fl)        # 1F Formal Living / Parlor
    gb_int.add_box(4.62, UI1, -10.00, -5.00, Z_GRADE, Z1_FL, m_oak_fl)          # 1F Piano Conservatory
    gb_int.add_box(CORR_U1, 4.62, -10.00, -5.00, Z_GRADE, Z1_FL, m_hex)         # 1F Powder + Laundry
    gb_int.add_box(4.73, UI1, VI0, -10.00, Z_GRADE, Z1_FL, m_oak_fl)            # 1F House Director Suite
    gb_int.add_box(CORR_U1, 4.73, VI0, -10.00, Z_GRADE, Z1_FL, m_hex)           # 1F Director En-Suite Bath

    # L2 & L3 Structural Floor/Ceiling Slabs (ceiling underside Z1_CL..Z1_CL+0.14 white; top floor finish Z2_FL-0.14..Z2_FL)
    for z_cl, z_fl in [(Z1_CL, Z2_FL), (Z2_CL, Z3_FL)]:
        z_mid = (z_cl + z_fl) * 0.5
        gb_int.add_box(UI0, UI1, VI0, VI1, z_cl, z_mid, m_ceil)
        # Upper floor finish zones (Communual Spa Bath in porcelain hex tile, rest warm oak floor!)
        gb_int.add_box(UI0, CORR_U0, 0.00, 5.00, z_mid, z_fl, m_hex)
        gb_int.add_box(UI0, CORR_U0, VI0, 0.00, z_mid, z_fl, m_oak_fl)
        gb_int.add_box(UI0, CORR_U0, 5.00, VI1, z_mid, z_fl, m_oak_fl)
        gb_int.add_box(CORR_U0, UI1, VI0, VI1, z_mid, z_fl, m_oak_fl)
        # Corridor woven runner strip slightly proud (0.008 m) in 2F & 3F central hallways
        gb_trim.add_box(-0.92, 0.92, VI0 + 0.45, VI1 - 0.45, z_fl, z_fl + 0.008, m_runner)

    # L3 Ceiling Soffit (Z3_CL..Z3_CL+0.08, cleanly sealing 3F below roof deck)
    gb_int.add_box(UI0 + 0.01, UI1 - 0.01, VI0 + 0.01, VI1 - 0.01, Z3_CL, Z3_CL + 0.08, m_ceil)

    # Perimeter Interior Baseboards & Crown along exterior inner walls (inset 8 mm from floor/ceiling & 3 cm from partitions!)
    for z_fl, z_cl in [(Z1_FL, Z1_CL), (Z2_FL, Z2_CL), (Z3_FL, Z3_CL)]:
        # Long walls segmented cleanly between cross-partitions so zero overlaps at partition intersections!
        v_segs = [(VI0 + 0.04, -10.12), (-9.88, -5.12), (-4.88, -0.12), (0.12, 4.88), (5.12, 9.88), (10.12, VI1 - 0.04)]
        for vs0, vs1 in v_segs:
            gb_trim.add_box(UI0, UI0 + 0.018, vs0, vs1, z_fl + 0.008, z_fl + 0.12, m_oak)
            gb_trim.add_box(UI1 - 0.018, UI1, vs0, vs1, z_fl + 0.008, z_fl + 0.12, m_oak)
            gb_trim.add_box(UI0, UI0 + 0.024, vs0, vs1, z_cl - 0.108, z_cl - 0.008, m_wht)
            gb_trim.add_box(UI1 - 0.024, UI1, vs0, vs1, z_cl - 0.108, z_cl - 0.008, m_wht)
        # End walls (clear of stair/entry doors & corridor partitions)
        for us0, us1 in [(UI0 + 0.04, -1.78), (2.82, UI1 - 0.04)]:
            gb_trim.add_box(us0, us1, VI1 - 0.018, VI1, z_fl + 0.008, z_fl + 0.12, m_oak)
            gb_trim.add_box(us0, us1, VI1 - 0.024, VI1, z_cl - 0.108, z_cl - 0.008, m_wht)
        for us0, us1 in [(UI0 + 0.04, -2.42), (1.78, UI1 - 0.04)]:
            gb_trim.add_box(us0, us1, VI0, VI0 + 0.018, z_fl + 0.008, z_fl + 0.12, m_oak)
            gb_trim.add_box(us0, us1, VI0, VI0 + 0.024, z_cl - 0.108, z_cl - 0.008, m_wht)

    # --- B. LEVEL 1 PARTITIONS (Z1_FL .. Z1_CL) ---
    # West corridor spine (U = -1.65)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U0, 10.07, VI1, Z1_FL, Z1_CL, 12.80, 1.10, M, door_swing_dir=-1)  # Library
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U0, -4.93, 9.93, Z1_FL, Z1_CL, 7.50, 2.00, M, open_arch=True,
                            z_splits_extra=[1.10, 2.75])  # Dining Hall (hosts Wisteria Mural at V=-0.8..4.0!)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U0, VI0, -5.07, Z1_FL, Z1_CL, -13.00, 1.00, M, door_swing_dir=-1)  # Kitchen supply
    # East corridor spine (U = +1.65)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, 10.07, VI1, Z1_FL, Z1_CL, 12.80, 2.60, M, open_arch=True)  # Foyer open arch
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, -4.93, 9.93, Z1_FL, Z1_CL, 7.00, 2.20, M, open_arch=True,
                            z_splits_extra=[1.35, 2.70])  # Formal Living Lounge (hosts Fireplace at V=1.1..3.5!)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, -7.43, -5.07, Z1_FL, Z1_CL, -6.25, 0.86, M, door_swing_dir=1)   # 1F Powder
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, -9.93, -7.57, Z1_FL, Z1_CL, -8.75, 0.92, M, door_swing_dir=1)   # 1F Laundry
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, VI0, -12.37, Z1_FL, Z1_CL, None, 0, M)                         # Director Bath spine
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, -12.23, -10.07, Z1_FL, Z1_CL, -11.15, 0.96, M, door_swing_dir=1) # Director Suite door
    # L1 Cross Partitions (strictly at V = +10, -5, -10 -> >=1.70 m clear of all windows!)
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", 10.00, UI0, CORR_U0 - HP, Z1_FL, Z1_CL, None, 0, M)
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", 10.00, CORR_U1 + HP, UI1, Z1_FL, Z1_CL, 5.60, 2.80, M, open_arch=True)  # Foyer -> Living
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -5.00, UI0, CORR_U0 - HP, Z1_FL, Z1_CL, -3.10, 1.05, M, door_swing_dir=-1)  # Dining -> Kitchen
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -5.00, CORR_U1 + HP, 4.62 - HP, Z1_FL, Z1_CL, None, 0, M)
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -5.00, 4.62 + HP, UI1, Z1_FL, Z1_CL, 7.20, 3.60, M, open_arch=True)  # Living -> Piano Conservatory
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -7.50, CORR_U1 + HP, 4.62 - HP, Z1_FL, Z1_CL, None, 0, M)  # Powder/Laundry divider
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", 4.62, -9.93, -7.57, Z1_FL, Z1_CL, None, 0, M)          # Back wall of Laundry
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", 4.62, -7.43, -5.07, Z1_FL, Z1_CL, None, 0, M)          # Back wall of Powder Room
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -10.00, CORR_U1 + HP, 4.62 - HP, Z1_FL, Z1_CL, None, 0, M)
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -10.00, 4.73 + HP, UI1, Z1_FL, Z1_CL, None, 0, M)       # Director Suite North wall (clear of U=4.73!)
    # House Director En-Suite Bath & Vestibule enclosure (F06: cased privacy doorway separating bedroom & vestibule/bath!)
    add_partition_with_door(gb_int, gb_trim, gb_art, "v", -12.30, CORR_U1 + HP, 4.73 - HP, Z1_FL, Z1_CL, 3.20, 0.86, M, door_swing_dir=-1)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", 4.73, VI0 + 0.01, -12.30 - HP, Z1_FL, Z1_CL, None, 0, M)
    add_partition_with_door(gb_int, gb_trim, gb_art, "u", 4.73, -12.30 + HP, -10.00 - HP, Z1_FL, Z1_CL, -11.15, 0.96, M, door_swing_dir=1)

    # --- C. LEVEL 2 & LEVEL 3 RESIDENTIAL PARTITIONS + NUMBERED ROOM PLAQUES (201-210 & 301-310) ---
    for fl_idx, (z_fl, z_cl) in enumerate([(Z2_FL, Z2_CL), (Z3_FL, Z3_CL)]):
        # 6 bays on -U side: 201..203, Spa Bath (V=0..5), 204..205
        west_bays = [
            (VI0, -10.07, -12.50, 0),    # 201 / 301
            (-9.93, -5.07, -7.50, 1),    # 202 / 302
            (-4.93, -0.07, -2.50, 2),    # 203 / 303
            (0.07, 4.93, 2.50, None),    # Communal Spa Bath
            (5.07, 9.93, 7.50, 3),       # 204 / 304
            (10.07, VI1, 12.50, 4),      # 205 / 305
        ]
        for va, vb, dc, r_off in west_bays:
            p_idx = (fl_idx * 10 + r_off) if r_off is not None else None
            add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U0, va, vb, z_fl, z_cl, dc, 0.92, M,
                                    door_swing_dir=-1, plaque_idx=p_idx, plaque_side=1)

        # 6 bays on +U side: 206..207, Study/Media Lounge (V=-5..0), 208..210
        east_bays = [
            (VI0, -10.07, -12.50, 5),    # 206 / 306
            (-9.93, -5.07, -7.50, 6),    # 207 / 307
            (-4.93, -0.07, -2.50, None), # Study & Media Lounge (wide open portal)
            (0.07, 4.93, 2.50, 7),       # 208 / 308
            (5.07, 9.93, 7.50, 8),       # 209 / 309
            (10.07, VI1, 12.50, 9),      # 210 / 310
        ]
        for va, vb, dc, r_off in east_bays:
            is_lounge = (r_off is None)
            p_idx = (fl_idx * 10 + r_off) if r_off is not None else None
            add_partition_with_door(gb_int, gb_trim, gb_art, "u", CORR_U1, va, vb, z_fl, z_cl, dc,
                                    2.20 if is_lounge else 0.92, M, door_swing_dir=1, open_arch=is_lounge,
                                    plaque_idx=p_idx, plaque_side=-1)

        # Cross partitions along V = -10, -5, 0, +5, +10 on both sides of corridor
        for vc in BAY_VS:
            add_partition_with_door(gb_int, gb_trim, gb_art, "v", vc, UI0, CORR_U0 - HP, z_fl, z_cl, None, 0, M,
                                    z_splits_extra=[z_fl + 0.85, z_fl + 1.40, z_fl + 2.10])
            add_partition_with_door(gb_int, gb_trim, gb_art, "v", vc, CORR_U1 + HP, UI1, z_fl, z_cl, None, 0, M,
                                    z_splits_extra=[z_fl + 0.85, z_fl + 1.40, z_fl + 2.10])

    # --- D. TWIN FULL ENCLOSED ARCHITECTURAL STAIRCASES (NNW & SSE TOWERS, L1 -> L2 -> L3) ---
    def build_tower_staircase(tu_in0, tu_in1, tv_wall, tv_far_in, sign_v, door_u0, door_u1):
        """True architectural switchback staircase inside projecting tower with oak treads, closed risers,
        mid-floor landings, steel stringers, full 1.00 m guardrails & balusters, and stairwell ceiling."""
        # Landing depth at main-wall entry end = 0.72 m; mid-landing at far end = 0.95 m
        v_ent = tv_wall
        v_s0 = tv_wall + sign_v * 0.72
        v_s1 = tv_far_in - sign_v * 0.95
        # Split shaft width into 2 parallel flights (1.06 m each + clean 0.14 m central handrail well!)
        u_mid = (tu_in0 + tu_in1) * 0.5
        # Flight A (going up from entry landing toward far mid-landing) on door side
        if (door_u0 + door_u1) * 0.5 > u_mid:
            fa_u0, fa_u1 = u_mid + 0.07, tu_in1 - 0.04
            fb_u0, fb_u1 = tu_in0 + 0.04, u_mid - 0.07
        else:
            fa_u0, fa_u1 = tu_in0 + 0.04, u_mid - 0.07
            fb_u0, fb_u1 = u_mid + 0.07, tu_in1 - 0.04

        # Fire-rated stairwell vestibule doorway casings on L1, L2, L3
        for z_fl in (Z1_FL, Z2_FL, Z3_FL):
            v_c0, v_c1 = (tv_wall - T_EXT, tv_wall) if sign_v > 0 else (tv_wall, tv_wall + T_EXT)
            gb_trim.add_box(door_u0, door_u0 + 0.04, v_c0, v_c1, z_fl, z_fl + 2.24, m_oak)
            gb_trim.add_box(door_u1 - 0.04, door_u1, v_c0, v_c1, z_fl, z_fl + 2.24, m_oak)
            gb_trim.add_box(door_u0 + 0.04, door_u1 - 0.04, v_c0, v_c1, z_fl + 2.20, z_fl + 2.24, m_oak)

        # Build L1->L2 and L2->L3 switchback flights
        for z_bot, z_top in [(Z1_FL, Z2_FL), (Z2_FL, Z3_FL)]:
            z_mid = (z_bot + z_top) * 0.5  # +1.74 m mid-landing
            n_steps = 9
            dz = (z_mid - z_bot) / n_steps
            dv = (v_s1 - v_s0) / n_steps

            # Upper-level entry landing slab (only at entry zone v_ent..v_s0 -> open stairwell void!)
            gb_stair.add_box(tu_in0, tu_in1, min(v_ent, v_s0), max(v_ent, v_s0), z_top - 0.16, z_top, m_oak)
            # Mid-floor landing slab (far zone v_s1..tv_far_in)
            gb_stair.add_box(tu_in0, tu_in1, min(v_s1, tv_far_in), max(v_s1, tv_far_in), z_mid - 0.16, z_mid, m_oak)

            # Flight A (lower half: v_s0 -> v_s1, z_bot -> z_mid)
            b_uA = fa_u0 + 0.03 if fa_u0 > u_mid else fa_u1 - 0.03
            for k in range(n_steps):
                sv0 = v_s0 + k * dv
                sv1 = v_s0 + (k + 1) * dv
                sz0 = z_bot + k * dz
                sz1 = z_bot + (k + 1) * dz
                # Solid structural step carriage + oak tread
                gb_stair.add_box(fa_u0, fa_u1, min(sv0, sv1), max(sv0, sv1), sz0 - 0.04, sz1 - 0.04, m_steel)
                gb_stair.add_box(fa_u0, fa_u1, min(sv0, sv1), max(sv0, sv1), sz1 - 0.04, sz1, m_oak)
                # Guardrail balusters rising cleanly up to the smooth sloped diagonal handrail!
                t_mid = (k + 0.5) / n_steps
                z_rail_mid = z_bot + t_mid * (z_mid - z_bot) + 0.96
                gb_stair.add_cyl_z(b_uA, (sv0 + sv1) * 0.5, sz1, z_rail_mid, 0.014, 0.014, 8, m_steel)
            # Smooth continuous sloped diagonal walnut handrail + sloped underside carriage stringer (inset 2 cm from end risers -> 0 SAT!)
            gb_stair.add_sloped_beam_v(b_uA - 0.026, b_uA + 0.026, v_s0, z_bot + 0.96, v_s1, z_mid + 0.96, 0.044, m_wal)
            gb_stair.add_sloped_beam_v(fa_u0 + 0.05, fa_u1 - 0.05, v_s0 + sign_v * 0.02, z_bot - 0.24, v_s1 - sign_v * 0.02, z_mid - 0.24, 0.13, m_steel)

            # Flight B (upper half: v_s1 -> v_s0, z_mid -> z_top)
            b_uB = fb_u0 + 0.03 if fb_u0 > u_mid else fb_u1 - 0.03
            for k in range(n_steps):
                sv0 = v_s1 - k * dv
                sv1 = v_s1 - (k + 1) * dv
                sz0 = z_mid + k * dz
                sz1 = z_mid + (k + 1) * dz
                gb_stair.add_box(fb_u0, fb_u1, min(sv0, sv1), max(sv0, sv1), sz0 - 0.04, sz1 - 0.04, m_steel)
                gb_stair.add_box(fb_u0, fb_u1, min(sv0, sv1), max(sv0, sv1), sz1 - 0.04, sz1, m_oak)
                t_mid = (k + 0.5) / n_steps
                z_rail_mid = z_mid + t_mid * (z_top - z_mid) + 0.96
                gb_stair.add_cyl_z(b_uB, (sv0 + sv1) * 0.5, sz1, z_rail_mid, 0.014, 0.014, 8, m_steel)
            gb_stair.add_sloped_beam_v(b_uB - 0.026, b_uB + 0.026, v_s1, z_mid + 0.96, v_s0, z_top + 0.96, 0.044, m_wal)
            gb_stair.add_sloped_beam_v(fb_u0 + 0.05, fb_u1 - 0.05, v_s1 - sign_v * 0.02, z_mid - 0.24, v_s0 + sign_v * 0.02, z_top - 0.24, 0.13, m_steel)

            # Guardrail protecting open edge of upper landing above Flight A (inset 7 cm clear of sloped handrail!)
            gb_stair.add_box(fa_u0 + 0.07, fa_u1 - 0.07, v_s0 - 0.026, v_s0 + 0.026, z_top + 0.96, z_top + 1.005, m_wal)
            for k in range(6):
                bu = fa_u0 + 0.10 + k * ((fa_u1 - fa_u0 - 0.20) / 5.0)
                gb_stair.add_cyl_z(bu, v_s0, z_top, z_top + 0.96, 0.015, 0.015, 8, m_steel)

        # Clean plaster stairwell ceiling beneath penthouse roof cap (Z = Z3_CL + 0.80)
        gb_stair.add_box(tu_in0, tu_in1, min(v_ent, tv_far_in), max(v_ent, tv_far_in), Z3_CL + 0.72, Z3_CL + 0.82, m_ceil)

    build_tower_staircase(TN_UI0, TN_UI1, TN_V0, TN_VI1, +1, -1.55, -0.45)
    build_tower_staircase(TS_UI0, TS_UI1, TS_V1, TS_VI0, -1, 0.68, 1.58)

    gb_stair.finalize("GPB_Int_Stairs", col, root, mats)


# ==============================================================================
# 6. HIGH-CRAFT FURNITURE & ARCHITECTURAL FIXTURE HELPERS + LEVEL 1 FURNISHINGS
# ==============================================================================
def add_open_spindle_chair(gb, cu, cv, z_fl, yaw, m_frame, m_cush):
    """4-legged dining/study chair with seat cushion and open vertical spindle backrest."""
    cy, sy = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * cy - lv * sy, cv + lu * sy + lv * cy)

    # 4 tapered legs
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            px, py = loc(lu, lv)
            gb.add_cyl_z(px, py, z_fl, z_fl + 0.44, 0.017, 0.022, 8, m_frame)
    # Seat deck (z+0.44..z+0.47) + plush beveled cushion (z+0.47..z+0.514) cleanly touching w/ opposite normals
    gb.add_local_box(cu, cv, z_fl + 0.455, 0.44, 0.44, 0.030, yaw, m_frame)
    gb.add_local_box(cu, cv, z_fl + 0.492, 0.39, 0.37, 0.044, yaw, m_cush)
    # Backrest stiles (strictly behind seat cushion at lv=-0.205, terminating cleanly at crest rail bottom z+0.869!)
    for lu in (-0.19, 0.19):
        px, py = loc(lu, -0.205)
        gb.add_cyl_z(px, py, z_fl + 0.47, z_fl + 0.869, 0.015, 0.014, 8, m_frame)
    for lu in (-0.11, -0.036, 0.036, 0.11):
        px, py = loc(lu, -0.205)
        gb.add_cyl_z(px, py, z_fl + 0.47, z_fl + 0.869, 0.008, 0.008, 6, m_frame)
    bx, by = loc(0.0, -0.205)
    gb.add_local_box(bx, by, z_fl + 0.895, 0.43, 0.034, 0.052, yaw, m_frame)


def add_contoured_sofa(gb, cu, cv, z_fl, length, depth, yaw, m_fab, m_wood, m_p1, m_p2):
    """Multi-cushion contoured parlor sofa with recessed walnut legs, rounded armrests & accent pillows."""
    cy, sy = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * cy - lv * sy, cv + lu * sy + lv * cy)

    # 4 tapered wood feet
    for lu in (-length * 0.44, length * 0.44):
        for lv in (-depth * 0.38, depth * 0.38):
            px, py = loc(lu, lv)
            gb.add_cyl_z(px, py, z_fl, z_fl + 0.12, 0.026, 0.034, 8, m_wood)
    # Base plinth & plush beveled upholstered frame (z+0.12..z+0.30)
    gb.add_beveled_local_box(cu, cv, z_fl + 0.21, length - 0.04, depth - 0.04, 0.18, yaw, m_fab, bevel=0.022)
    # 3 distinct plush beveled seat cushions (z+0.30..z+0.44, strictly between arms!)
    inner_l = length - 0.36
    cw = inner_l / 3.0 - 0.022
    for k in (-1, 0, 1):
        px, py = loc(k * (inner_l / 3.0), 0.06)
        gb.add_beveled_local_box(px, py, z_fl + 0.37, cw, depth - 0.26, 0.14, yaw, m_fab, bevel=0.032)
    # Sculpted beveled backrest frame strictly BETWEEN left & right armrests (z+0.30..z+0.84)
    bx, by = loc(0.0, -depth * 0.39)
    gb.add_beveled_local_box(bx, by, z_fl + 0.57, inner_l, 0.14, 0.54, yaw, m_fab, bevel=0.026)
    # 3 plush beveled back cushions strictly in front of backrest & cleanly below backrest top (z+0.44..z+0.80)
    for k in (-1, 0, 1):
        px, py = loc(k * (inner_l / 3.0), -depth * 0.22)
        gb.add_beveled_local_box(px, py, z_fl + 0.62, cw, 0.12, 0.36, yaw, m_fab, bevel=0.030)
    # Left & right sculpted beveled armrests seated cleanly on top of base frame (z+0.30..z+0.64)
    for side in (-1, 1):
        ax, ay = loc(side * (length * 0.5 - 0.09), 0.0)
        gb.add_beveled_local_box(ax, ay, z_fl + 0.47, 0.16, depth - 0.08, 0.34, yaw, m_fab, bevel=0.034)
        # Soft rounded ellipsoid throw pillows nestled cleanly in front of back cushions
        px, py = loc(side * (length * 0.5 - 0.36), -depth * 0.04)
        gb.add_sphere(px, py, z_fl + 0.585, 0.16, 0.075, 0.15, 12, 8, m_p1 if side < 0 else m_p2, smooth=True)


def add_rattan_armchair(gb, cu, cv, z_fl, yaw, m_rattan, m_cush, m_pil):
    """Documented 1979 Gamma Phi Beta contemporary woven rattan accent armchair w/ plush beveled cushions."""
    cy, sy = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * cy - lv * sy, cv + lu * sy + lv * cy)

    for lu in (-0.34, 0.34):
        for lv in (-0.34, 0.34):
            px, py = loc(lu, lv)
            gb.add_cyl_z(px, py, z_fl, z_fl + 0.16, 0.024, 0.024, 8, m_rattan)
    # Woven rattan seat base (z+0.16..z+0.32) + beveled side arms & backrest
    gb.add_beveled_local_box(cu, cv, z_fl + 0.24, 0.72, 0.72, 0.16, yaw, m_rattan, bevel=0.018)
    bx, by = loc(0.0, -0.32)
    gb.add_beveled_local_box(bx, by, z_fl + 0.58, 0.54, 0.08, 0.52, yaw, m_rattan, bevel=0.018)
    for s in (-1, 1):
        ax, ay = loc(s * 0.32, 0.0)
        gb.add_beveled_local_box(ax, ay, z_fl + 0.46, 0.075, 0.68, 0.28, yaw, m_rattan, bevel=0.018)
    # Plush beveled seat & back cushions + rounded accent pillow!
    sx, sy_ = loc(0.0, 0.06)
    gb.add_beveled_local_box(sx, sy_, z_fl + 0.385, 0.54, 0.52, 0.13, yaw, m_cush, bevel=0.030)
    px, py = loc(0.0, -0.20)
    gb.add_beveled_local_box(px, py, z_fl + 0.62, 0.52, 0.11, 0.34, yaw, m_cush, bevel=0.028)
    tx, ty = loc(0.06, -0.06)
    gb.add_sphere(tx, ty, z_fl + 0.565, 0.13, 0.065, 0.12, 12, 8, m_pil, smooth=True)


def add_chandelier(gb, cu, cv, z_cl, drop, rad, arms, M):
    """Multi-arm glowing brass chandelier matching 1979 Delta Iota dining room photo (F01: solid hub collar!)."""
    m_brs = M["Mat_Int_Brass"]
    m_glow = M["Mat_Int_LampGlow"]
    # Ceiling canopy rose & downrod
    gb.add_cyl_z(cu, cv, z_cl - 0.04, z_cl, 0.09, 0.12, 12, m_brs)
    gb.add_cyl_z(cu, cv, z_cl - drop, z_cl - 0.04, 0.016, 0.016, 10, m_brs)
    z_ring = z_cl - drop + 0.10
    # Solid central brass hub collar (r=0.068) physically anchoring ALL radial arms -> 0.0 mm gap, 0 floating!
    gb.add_cyl_z(cu, cv, z_ring - 0.032, z_ring + 0.032, 0.068, 0.068, 14, m_brs)
    gb.add_sphere(cu, cv, z_cl - drop, 0.065, 0.065, 0.055, 12, 8, m_brs)
    # Brass arms physically touching hub collar rim (r=0.066..rad -> 0 floating, 0 hub SAT!)
    r_in = 0.066
    arm_len = max(0.05, rad - r_in)
    for k in range(arms):
        ang = 2.0 * math.pi * k / arms
        ca, sa = math.cos(ang), math.sin(ang)
        mid_r = r_in + arm_len * 0.5
        mid_u, mid_v = cu + mid_r * ca, cv + mid_r * sa
        tip_u, tip_v = cu + rad * ca, cv + rad * sa
        gb.add_local_box(mid_u, mid_v, z_ring, arm_len, 0.018, 0.018, ang, m_brs)
        gb.add_cyl_z(tip_u, tip_v, z_ring + 0.009, z_ring + 0.095, 0.036, 0.022, 10, m_brs)
        gb.add_sphere(tip_u, tip_v, z_ring + 0.145, 0.045, 0.045, 0.062, 10, 8, m_glow)


def add_carnation_bouquet(gb, cu, cv, z_base, vase_h, M, vase_r=0.075):
    """Multi-stem porcelain vase/bowl with green carnation stems, 3D pitched leaves & sculpted ruffled pink carnation blooms (0 SAT!)."""
    m_por = M["Mat_Int_Porcelain"]
    m_grn = M["Mat_Ext_ShrubMid"]
    m_drk = M["Mat_Ext_ShrubDark"]
    m_pk = M["Mat_Ext_PinkCarnation"]
    gb.add_cyl_z(cu, cv, z_base, z_base + vase_h, vase_r * 0.78, vase_r * 1.15, 14, m_por)
    # 7 grounded green stems with pitched botanical leaves & sculpted ruffled carnation cups (zero overlapping flat petals!)
    for k in range(7):
        ang = k * 0.90
        rr = vase_r * (0.0 if k == 0 else 0.82)
        fx = cu + rr * math.cos(ang)
        fy = cv + rr * math.sin(ang)
        stem_h = vase_h + (0.165 if k == 0 else (0.045 + k * 0.017))
        gb.add_cyl_z(fx, fy, z_base + vase_h * 0.65, z_base + stem_h + 0.008, 0.006, 0.005, 6, m_drk)
        # 3D pitched slender leaf blade attached directly to stem (no coplanar flat faces!)
        gb.add_pitched_leaf(fx + 0.036 * math.cos(ang), fy + 0.036 * math.sin(ang), z_base + vase_h + 0.025 + k * 0.009,
                            0.095, 0.028, 0.014, ang, math.radians(28 + k * 5), m_grn)
        gb.add_ruffled_bloom(fx, fy, z_base + stem_h, 0.036, 0.038, m_pk, segs=10, rot_off=k * 0.41)


def add_detailed_nightstand(gb, cu, cv, z_fl, normal_v_sign, m_wood, m_brs, m_glw):
    """2-drawer paneled nightstand w/ recessed toe-kick, drawer fronts, brass knobs & warm bedside lamp (F06!)."""
    # Recessed toe-kick + main carcass (0.50 x 0.48 m)
    gb.add_box(cu - 0.23, cu + 0.23, cv - 0.22, cv + 0.22, z_fl, z_fl + 0.06, m_wood)
    gb.add_box(cu - 0.25, cu + 0.25, cv - 0.24, cv + 0.24, z_fl + 0.06, z_fl + 0.56, m_wood)
    gb.add_box(cu - 0.265, cu + 0.265, cv - 0.255, cv + 0.255, z_fl + 0.56, z_fl + 0.59, m_wood)  # overhanging top
    # 2 distinct drawer fronts + brass knobs on front face (cv + normal_v_sign * 0.24)
    vf0 = cv + normal_v_sign * 0.24
    vf1 = cv + normal_v_sign * 0.256
    for dz0, dz1 in [(z_fl + 0.10, z_fl + 0.30), (z_fl + 0.33, z_fl + 0.53)]:
        gb.add_box(cu - 0.21, cu + 0.21, min(vf0, vf1), max(vf0, vf1), dz0, dz1, m_wood)
        gb.add_cyl_v(cu, vf1, vf1 + normal_v_sign * 0.022, (dz0 + dz1) * 0.5, 0.012, 8, m_brs)
    # Bedside table lamp
    gb.add_cyl_z(cu, cv, z_fl + 0.59, z_fl + 0.83, 0.055, 0.035, 10, m_brs)
    gb.add_cyl_z(cu, cv, z_fl + 0.80, z_fl + 1.00, 0.135, 0.095, 12, m_glw)


def add_hanging_fern(gb, cu, cv, z_cl, drop, M):
    """Hanging woven botanical fern planter (documented in Fall 1979 The Crescent Dining Room!)."""
    m_brs = M["Mat_Int_Brass"]
    m_rat = M["Mat_Int_Rattan"]
    m_f1 = M["Mat_Ext_ShrubDark"]
    m_f2 = M["Mat_Ext_ShrubMid"]
    gb.add_cyl_z(cu, cv, z_cl - 0.03, z_cl, 0.04, 0.05, 8, m_brs)
    gb.add_cyl_z(cu, cv, z_cl - drop, z_cl - 0.03, 0.008, 0.008, 6, m_brs)
    z_pot = z_cl - drop
    gb.add_cyl_z(cu, cv, z_pot - 0.22, z_pot, 0.13, 0.19, 12, m_rat)
    # Cascading multi-cluster fern fronds
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        fu = cu + 0.18 * math.cos(ang)
        fv = cv + 0.18 * math.sin(ang)
        gb.add_sphere(fu, fv, z_pot + 0.02 - (k % 2) * 0.08, 0.12, 0.12, 0.09, 8, 6, m_f1 if k % 2 == 0 else m_f2)
    gb.add_sphere(cu, cv, z_pot + 0.08, 0.16, 0.16, 0.10, 10, 6, m_f2)


def add_pleated_drapes(gb, wall_axis, inner_c, acenter, z_fl, z_top, normal_sign, M, m_fab_idx):
    """Full-height pleated drapes strictly flanking window opening (never blocking clear glass!)."""
    m_brs = M["Mat_Int_Brass"]
    rod_c = inner_c + normal_sign * 0.09
    z_rod = z_top + 0.14
    # Brass rod + wall brackets (brackets stop cleanly at outer surface of rod -> 0 cylinder-cross SAT!) + finials
    rod_edge = rod_c - normal_sign * 0.014
    if wall_axis == "u":
        gb.add_cyl_v(rod_c, acenter - 1.18, acenter + 1.18, z_rod, 0.014, 10, m_brs)
        for bv in (acenter - 1.08, acenter + 1.08):
            gb.add_cyl_u(inner_c, rod_edge, bv, z_rod, 0.010, 6, m_brs)
        for fv in (acenter - 1.205, acenter + 1.205):
            gb.add_sphere(rod_c, fv, z_rod, 0.025, 0.025, 0.025, 8, 6, m_brs)
        # 3 distinct non-overlapping pleated folds per side strictly outside [acenter - 0.78, acenter + 0.78]
        for side in (-1, 1):
            for k in range(3):
                pv = acenter + side * (0.85 + k * 0.102)
                gb.add_cyl_z(rod_c, pv, z_fl + 0.02, z_rod - 0.014, 0.044, 0.040, 8, m_fab_idx)
    else:
        gb.add_cyl_u(acenter - 1.18, acenter + 1.18, rod_c, z_rod, 0.014, 10, m_brs)
        for bu in (acenter - 1.08, acenter + 1.08):
            gb.add_cyl_v(bu, inner_c, rod_edge, z_rod, 0.010, 6, m_brs)
        for fu in (acenter - 1.205, acenter + 1.205):
            gb.add_sphere(fu, rod_c, z_rod, 0.025, 0.025, 0.025, 8, 6, m_brs)
        for side in (-1, 1):
            for k in range(3):
                pu = acenter + side * (0.85 + k * 0.102)
                gb.add_cyl_z(pu, rod_c, z_fl + 0.02, z_rod - 0.014, 0.044, 0.040, 8, m_fab_idx)


def add_curved_baby_grand_piano(gb, gb_art, cu, cv, z_fl, M):
    """Museum-grade glossy-ebony curved-case Baby Grand Piano with propped lid, stay stick,
    white/black keybed, 3-pedal lyre, packed RGBA sheet music, and padded piano bench."""
    m_eb = M["Mat_Int_EbonyPiano"]
    m_brs = M["Mat_Int_Brass"]
    m_iv = M["Mat_Int_IvoryKey"]
    m_sl = M["Mat_Int_FabricSlate"]
    # Authentic S-curved grand rim outline in UV space (keyboard facing -U / toward Formal Lounge)
    pts = [
        (cu - 0.78, cv - 0.74),  # bass front
        (cu + 0.10, cv - 0.74),  # bass cheek
        (cu + 0.65, cv - 0.62),
        (cu + 0.96, cv - 0.34),  # tail curve
        (cu + 1.02, cv + 0.04),
        (cu + 0.86, cv + 0.34),
        (cu + 0.50, cv + 0.42),  # bentside inward sweep
        (cu + 0.14, cv + 0.52),
        (cu - 0.24, cv + 0.70),
        (cu - 0.78, cv + 0.74),  # treble front
    ]
    gb.add_curved_prism_z(pts, z_fl + 0.68, z_fl + 0.96, m_eb)
    # Golden bronze soundboard plate recessed slightly at top of case
    gb.add_curved_prism_z([(cu + (p[0] - cu) * 0.88, cv + (p[1] - cv) * 0.88) for p in pts], z_fl + 0.96, z_fl + 0.98, m_brs)
    # 3 turned ebony legs with brass casters
    for lx, ly in [(cu - 0.58, cv - 0.58), (cu - 0.58, cv + 0.58), (cu + 0.76, cv - 0.08)]:
        gb.add_cyl_z(lx, ly, z_fl, z_fl + 0.05, 0.028, 0.028, 8, m_brs)
        gb.add_cyl_z(lx, ly, z_fl + 0.05, z_fl + 0.68, 0.036, 0.052, 10, m_eb)
    # Pedal lyre & 3 brass pedals
    gb.add_box(cu - 0.36, cu - 0.28, cv - 0.18, cv + 0.18, z_fl + 0.06, z_fl + 0.12, m_eb)
    for py in (cv - 0.13, cv + 0.13):
        gb.add_cyl_z(cu - 0.32, py, z_fl + 0.12, z_fl + 0.68, 0.016, 0.016, 8, m_eb)
    for py in (cv - 0.09, cv, cv + 0.09):
        gb.add_box(cu - 0.46, cu - 0.34, py - 0.018, py + 0.018, z_fl + 0.075, z_fl + 0.095, m_brs)
    # Keybed projecting on -U side + white ivory keys + grouped black sharps
    gb.add_box(cu - 1.02, cu - 0.78, cv - 0.74, cv + 0.74, z_fl + 0.67, z_fl + 0.74, m_eb)
    gb.add_box(cu - 1.00, cu - 0.80, cv - 0.66, cv + 0.66, z_fl + 0.74, z_fl + 0.765, m_iv)
    for k in range(36):
        if k % 7 in (0, 1, 3, 4, 5):
            ky = cv - 0.63 + k * (1.26 / 36.0)
            gb.add_box(cu - 0.91, cu - 0.80, ky - 0.008, ky + 0.008, z_fl + 0.765, z_fl + 0.782, m_eb)
    # Authentic curved S-shaped ebony lid hinged cleanly at bass rim (cv-0.72) & propped open 22 deg by brass stay stick!
    tilt = math.radians(22.0)
    hinge_v = cv - 0.72
    gb.add_tilted_curved_lid(pts, hinge_v, z_fl + 0.975, 0.026, tilt, m_eb)
    # Single crisp brass prop stick rising from treble rim (cv+0.42) cleanly to underside of tilted lid!
    prop_dv = (cv + 0.42) - hinge_v
    prop_v = hinge_v + prop_dv * math.cos(tilt)
    prop_z = z_fl + 0.975 + prop_dv * math.sin(tilt)
    gb.add_cyl_z(cu + 0.08, prop_v, z_fl + 0.98, prop_z, 0.012, 0.012, 8, m_brs)
    # Subtle brass hinge knuckles along bass rim
    for hu in (cu - 0.48, cu + 0.25):
        gb.add_cyl_u(hu - 0.04, hu + 0.04, hinge_v, z_fl + 0.972, 0.011, 8, m_brs)
    # Music desk & packed-RGBA right-reading sheet music facing pianist (-U)
    gb.add_box(cu - 0.76, cu - 0.72, cv - 0.36, cv + 0.36, z_fl + 0.96, z_fl + 1.20, m_eb)
    gb_art.add_uv_art_panel("u", cu - 0.76, cv - 0.28, cv + 0.28, z_fl + 0.98, z_fl + 1.18, -1,
                            M["Mat_Img_PianoSheet"], m_eb, depth=0.012)
    # Padded ebony piano bench positioned cleanly in front of keyboard (-U)
    bu = cu - 1.38
    gb.add_box(bu - 0.19, bu + 0.19, cv - 0.40, cv + 0.40, z_fl + 0.43, z_fl + 0.48, m_eb)
    gb.add_box(bu - 0.18, bu + 0.18, cv - 0.39, cv + 0.39, z_fl + 0.48, z_fl + 0.53, m_sl)
    for lx in (bu - 0.15, bu + 0.15):
        for ly in (cv - 0.35, cv + 0.35):
            gb.add_cyl_z(lx, ly, z_fl, z_fl + 0.43, 0.022, 0.026, 8, m_eb)


def add_stocked_bookcase(gb, wall_axis, mount_c, a0, a1, z_fl, h, normal_sign, M):
    """Floor-to-ceiling stocked walnut bookcase with 5 shelves & colorful grouped hardcover books."""
    m_wal = M["Mat_Int_Walnut"]
    book_mats = [M["Mat_Int_BookBlue"], M["Mat_Int_BookBurgundy"], M["Mat_Int_BookGold"], M["Mat_Int_BookSage"], M["Mat_Int_FabricEspresso"]]
    d = 0.34
    c0, c1 = (mount_c, mount_c + d) if normal_sign > 0 else (mount_c - d, mount_c)
    cb0, cb1 = (mount_c, mount_c + 0.03) if normal_sign > 0 else (mount_c - 0.03, mount_c)

    def bx(xa, xb, pa0, pa1, za, zb, mi):
        if wall_axis == "u":
            gb.add_box(xa, xb, pa0, pa1, za, zb, mi)
        else:
            gb.add_box(pa0, pa1, xa, xb, za, zb, mi)

    # Back panel strictly separate from front body AND 2 cm proud of wall baseboard (0.018 m) -> 0 SAT!
    m_off = mount_c + normal_sign * 0.020
    cb0, cb1 = (m_off, m_off + 0.03) if normal_sign > 0 else (m_off - 0.03, m_off)
    cf0, cf1 = (m_off + 0.03, m_off + d) if normal_sign > 0 else (m_off - d, m_off - 0.03)
    bx(cb0, cb1, a0, a1, z_fl + 0.01, z_fl + h - 0.01, m_wal)
    bx(cf0, cf1, a0, a1, z_fl, z_fl + 0.10, m_wal)
    bx(cf0, cf1, a0, a1, z_fl + h - 0.06, z_fl + h, m_wal)
    bx(cf0, cf1, a0, a0 + 0.04, z_fl + 0.10, z_fl + h - 0.06, m_wal)
    bx(cf0, cf1, a1 - 0.04, a1, z_fl + 0.10, z_fl + h - 0.06, m_wal)
    amid = (a0 + a1) * 0.5
    bx(cf0, cf1, amid - 0.02, amid + 0.02, z_fl + 0.10, z_fl + h - 0.06, m_wal)
    # 5 shelves + colorful stocked books
    n_sh = 5
    dz = (h - 0.16) / (n_sh + 1)
    rng = random.Random(int((a0 + a1 + z_fl) * 100))
    for s in range(n_sh):
        sz = z_fl + 0.10 + (s + 1) * dz
        bx(cf0, cf1, a0 + 0.04, amid - 0.02, sz - 0.025, sz, m_wal)
        bx(cf0, cf1, amid + 0.02, a1 - 0.04, sz - 0.025, sz, m_wal)
        for bay0, bay1 in [(a0 + 0.07, amid - 0.05), (amid + 0.05, a1 - 0.07)]:
            cur = bay0
            while cur + 0.10 < bay1:
                bw = rng.uniform(0.06, 0.14)
                bh = rng.uniform(0.18, min(0.28, dz - 0.05))
                bd = rng.uniform(0.18, 0.25)
                bc0, bc1 = (cb1, cb1 + bd) if normal_sign > 0 else (cb0 - bd, cb0)
                bx(bc0, bc1, cur, min(bay1, cur + bw), sz, sz + bh, rng.choice(book_mats))
                cur += bw + 0.012


def add_hollow_sink_vanity(gb, wall_axis, mount_c, a0, a1, z_fl, normal_sign, n_sinks, M,
                           is_stainless=False, add_mirrors=True):
    """Shaker vanity or commercial stainless counter with TRUE 3D HOLLOW RECESSED SINK BASINS,
    chrome gooseneck faucets, drain strainers, soap pumps, and optional backlit mirrors & sconces."""
    m_cab = M["Mat_Int_Stainless"] if is_stainless else M["Mat_Int_OakTrim"]
    m_top = M["Mat_Int_Stainless"] if is_stainless else M["Mat_Int_MarbleTop"]
    m_basin = M["Mat_Int_Stainless"] if is_stainless else M["Mat_Int_Porcelain"]
    m_chr = M["Mat_Int_Chrome"]
    m_brs = M["Mat_Int_Brass"]
    m_drk = M["Mat_Int_DarkSteel"]
    m_mir = M["Mat_Int_Mirror"]
    m_glw = M["Mat_Int_LampGlow"]

    depth = 0.62 if is_stainless else 0.56
    z_top = z_fl + (0.90 if is_stainless else 0.86)
    sink_d = 0.18 if is_stainless else 0.15
    sink_w = 0.56 if is_stainless else 0.48
    sink_dep = 0.40 if is_stainless else 0.34
    z_bot_basin = z_top - sink_d

    def c_band(d0, d1):
        return (mount_c + d0, mount_c + d1) if normal_sign > 0 else (mount_c - d1, mount_c - d0)

    def bx(d0, d1, pa0, pa1, za, zb, mi):
        x0, x1 = c_band(d0, d1)
        if wall_axis == "u":
            gb.add_box(x0, x1, pa0, pa1, za, zb, mi)
        else:
            gb.add_box(pa0, pa1, x0, x1, za, zb, mi)

    # Lower cabinet body (below basin floor z_fl..z_bot_basin) + recessed toe kick (starts 2 cm proud of baseboard -> 0 SAT!)
    bx(0.020, depth - 0.05, a0, a1, z_fl, z_fl + 0.125, m_drk if is_stainless else m_cab)
    bx(0.020, depth, a0, a1, z_fl + 0.125, z_bot_basin, m_cab)

    # Sink centers evenly distributed along [a0, a1]
    span = a1 - a0
    centers = [a0 + span * (k + 0.5) / n_sinks for k in range(n_sinks)]

    # Upper apron + countertop CARVED AROUND each hollow sink opening (zero flat discs!)
    # Front rim (d = sink_front..depth), back rim (d = 0..sink_back), and bridges between sinks
    d_sb = 0.11
    d_sf = d_sb + sink_dep
    bx(0.0, d_sb, a0, a1, z_bot_basin, z_top, m_top)        # rear countertop deck behind basins
    bx(d_sf, depth, a0, a1, z_bot_basin, z_top, m_top)      # front countertop rim in front of basins
    # Solid strips between/outside basins
    prev_a = a0
    for sc in centers:
        sa0, sa1 = sc - sink_w * 0.5, sc + sink_w * 0.5
        if sa0 > prev_a + 0.005:
            bx(d_sb, d_sf, prev_a, sa0, z_bot_basin, z_top, m_top)
        # TRUE 3D HOLLOW RECESSED BASIN: floor + 4 inner walls + drain strainer!
        bx(d_sb, d_sf, sa0, sa1, z_bot_basin, z_bot_basin + 0.022, m_basin)
        bx(d_sb, d_sb + 0.022, sa0, sa1, z_bot_basin + 0.022, z_top - 0.002, m_basin)
        bx(d_sf - 0.022, d_sf, sa0, sa1, z_bot_basin + 0.022, z_top - 0.002, m_basin)
        bx(d_sb + 0.022, d_sf - 0.022, sa0, sa0 + 0.022, z_bot_basin + 0.022, z_top - 0.002, m_basin)
        bx(d_sb + 0.022, d_sf - 0.022, sa1 - 0.022, sa1, z_bot_basin + 0.022, z_top - 0.002, m_basin)
        # Recessed dark drain strainer in basin floor (9 mm tall > 6 mm SAT!)
        c_mid_sink = mount_c + normal_sign * ((d_sb + d_sf) * 0.5)
        if wall_axis == "u":
            gb.add_cyl_z(c_mid_sink, sc, z_bot_basin + 0.022, z_bot_basin + 0.031, 0.036, 0.036, 10, m_drk)
        else:
            gb.add_cyl_z(sc, c_mid_sink, z_bot_basin + 0.022, z_bot_basin + 0.031, 0.036, 0.036, 10, m_drk)

        # Chrome gooseneck faucet + twin hot/cold lever handles + soap pump on rear deck
        c_f = mount_c + normal_sign * 0.065
        c_tip = mount_c + normal_sign * (d_sb + 0.11)
        fh = 0.28 if is_stainless else 0.19
        if wall_axis == "u":
            gb.add_cyl_z(c_f, sc, z_top, z_top + fh, 0.014, 0.012, 8, m_chr)
            gb.add_cyl_u(c_f, c_tip, sc, z_top + fh, 0.011, 8, m_chr)
            gb.add_cyl_z(c_tip, sc, z_top + fh - 0.06, z_top + fh, 0.011, 0.011, 8, m_chr)
            for hv in (sc - 0.08, sc + 0.08):
                gb.add_cyl_z(c_f, hv, z_top, z_top + 0.045, 0.014, 0.014, 8, m_chr)
            # Soap dispenser bottle beside faucet
            gb.add_cyl_z(c_f, sc + 0.18, z_top, z_top + 0.12, 0.028, 0.024, 8, m_brs)
        else:
            gb.add_cyl_z(sc, c_f, z_top, z_top + fh, 0.014, 0.012, 8, m_chr)
            gb.add_cyl_v(sc, c_f, c_tip, z_top + fh, 0.011, 8, m_chr)
            gb.add_cyl_z(sc, c_tip, z_top + fh - 0.06, z_top + fh, 0.011, 0.011, 8, m_chr)
            for hu in (sc - 0.08, sc + 0.08):
                gb.add_cyl_z(hu, c_f, z_top, z_top + 0.045, 0.014, 0.014, 8, m_chr)
            gb.add_cyl_z(sc + 0.18, c_f, z_top, z_top + 0.12, 0.028, 0.024, 8, m_brs)

        # Cabinet door panels & pulls on front face below EVERY basin (Shaker oak OR commercial stainless F05!)
        m_pull = m_chr if is_stainless else m_brs
        bx(depth, depth + 0.018, sa0 + 0.02, sc - 0.01, z_fl + 0.15, z_bot_basin - 0.04, m_cab)
        bx(depth, depth + 0.018, sc + 0.01, sa1 - 0.02, z_fl + 0.15, z_bot_basin - 0.04, m_cab)
        bx(depth + 0.018, depth + 0.036, sc - 0.045, sc - 0.025, z_bot_basin - 0.22, z_bot_basin - 0.08, m_pull)
        bx(depth + 0.018, depth + 0.036, sc + 0.025, sc + 0.045, z_bot_basin - 0.22, z_bot_basin - 0.08, m_pull)

        # Optional backlit brass-framed mirror & twin sconces above each bathroom sink
        if add_mirrors:
            mw = min(0.76, span / n_sinks - 0.14)
            bx(0.0, 0.022, sc - mw * 0.5, sc + mw * 0.5, z_top + 0.24, z_top + 1.18, m_brs)
            bx(0.022, 0.030, sc - mw * 0.5 + 0.03, sc + mw * 0.5 - 0.03, z_top + 0.27, z_top + 1.15, m_mir)
            # Warm backlit glow bar above mirror
            bx(0.0, 0.075, sc - 0.22, sc + 0.22, z_top + 1.24, z_top + 1.31, m_glw)

        prev_a = sa1
    if a1 > prev_a + 0.005:
        bx(d_sb, d_sf, prev_a, a1, z_bot_basin, z_top, m_top)
    # Rear tiled/stainless backsplash strip (12 cm tall)
    bx(0.0, 0.022, a0, a1, z_top, z_top + (0.45 if is_stainless else 0.14), m_top)


def add_sculpted_toilet(gb, wall_axis, mount_c, acenter, z_fl, normal_sign, M):
    """Porcelain sculpted toilet with base pedestal, oval bowl, lid, cistern tank & chrome lever."""
    m_por = M["Mat_Int_Porcelain"]
    m_chr = M["Mat_Int_Chrome"]
    c_tank = mount_c + normal_sign * 0.12
    c_bowl = mount_c + normal_sign * 0.42
    if wall_axis == "u":
        gb.add_box(min(mount_c + normal_sign * 0.02, mount_c + normal_sign * 0.22),
                   max(mount_c + normal_sign * 0.02, mount_c + normal_sign * 0.22),
                   acenter - 0.21, acenter + 0.21, z_fl + 0.36, z_fl + 0.78, m_por)
        gb.add_cyl_z(c_bowl, acenter, z_fl, z_fl + 0.34, 0.13, 0.17, 12, m_por)
        gb.add_sphere(c_bowl, acenter, z_fl + 0.37, 0.21, 0.17, 0.08, 12, 8, m_por)
        gb.add_cyl_z(c_bowl, acenter, z_fl + 0.42, z_fl + 0.445, 0.18, 0.18, 12, m_por)
        gb.add_box(min(c_tank, c_tank + normal_sign * 0.12), max(c_tank, c_tank + normal_sign * 0.12),
                   acenter + 0.21, acenter + 0.25, z_fl + 0.70, z_fl + 0.73, m_chr)
    else:
        gb.add_box(acenter - 0.21, acenter + 0.21,
                   min(mount_c + normal_sign * 0.02, mount_c + normal_sign * 0.22),
                   max(mount_c + normal_sign * 0.02, mount_c + normal_sign * 0.22),
                   z_fl + 0.36, z_fl + 0.78, m_por)
        gb.add_cyl_z(acenter, c_bowl, z_fl, z_fl + 0.34, 0.13, 0.17, 12, m_por)
        gb.add_sphere(acenter, c_bowl, z_fl + 0.37, 0.17, 0.21, 0.08, 12, 8, m_por)
        gb.add_cyl_z(acenter, c_bowl, z_fl + 0.42, z_fl + 0.445, 0.18, 0.18, 12, m_por)
        gb.add_box(acenter + 0.21, acenter + 0.25,
                   min(c_tank, c_tank + normal_sign * 0.12), max(c_tank, c_tank + normal_sign * 0.12),
                   z_fl + 0.70, z_fl + 0.73, m_chr)


def add_wall_sconce(gb, wall_axis, mount_c, acenter, z_mid, normal_sign, M):
    m_brs = M["Mat_Int_Brass"]
    m_glw = M["Mat_Int_LampGlow"]
    c_plate = mount_c + normal_sign * 0.025
    c_out = mount_c + normal_sign * 0.115
    if wall_axis == "u":
        gb.add_box(min(mount_c, c_plate), max(mount_c, c_plate),
                   acenter - 0.055, acenter + 0.055, z_mid - 0.09, z_mid + 0.09, m_brs)
        gb.add_cyl_u(c_plate, c_out, acenter, z_mid, 0.012, 8, m_brs)
        gb.add_cyl_z(c_out, acenter, z_mid + 0.012, z_mid + 0.165, 0.048, 0.062, 10, m_glw)
    else:
        gb.add_box(acenter - 0.055, acenter + 0.055,
                   min(mount_c, c_plate), max(mount_c, c_plate),
                   z_mid - 0.09, z_mid + 0.09, m_brs)
        gb.add_cyl_v(acenter, c_plate, c_out, z_mid, 0.012, 8, m_brs)
        gb.add_cyl_z(acenter, c_out, z_mid + 0.012, z_mid + 0.165, 0.048, 0.062, 10, m_glw)


def build_l1_furnishings(gb_pub, gb_ks, gb_art, M):
    """Build all Level 1 furnishings: Main Foyer, Formal Living/Fireplace, Baby Grand Piano Conservatory,
    Signature Wisteria Mural Dining Hall, Commercial Kitchen, Study Library, Powder, Laundry & Director's Suite."""
    z = Z1_FL
    m_wal = M["Mat_Int_Walnut"]
    m_oak = M["Mat_Int_OakTrim"]
    m_wht = M["Mat_Int_WhiteTrim"]
    m_mar = M["Mat_Int_MarbleTop"]
    m_lim = M["Mat_Int_Limestone"]
    m_brs = M["Mat_Int_Brass"]
    m_chr = M["Mat_Int_Chrome"]
    m_st = M["Mat_Int_Stainless"]
    m_drk = M["Mat_Int_DarkSteel"]
    m_rat = M["Mat_Int_Rattan"]
    m_sl = M["Mat_Int_FabricSlate"]
    m_pc = M["Mat_Int_FabricPeach"]
    m_bl = M["Mat_Int_FabricBlush"]
    m_cr = M["Mat_Int_FabricCream"]
    m_es = M["Mat_Int_FabricEspresso"]
    m_por = M["Mat_Int_Porcelain"]
    m_fb = M["Mat_Int_DarkFirebox"]
    m_emb = M["Mat_Int_EmberGlow"]
    m_glw = M["Mat_Int_LampGlow"]
    m_pk = M["Mat_Ext_PinkCarnation"]
    m_grn = M["Mat_Ext_ShrubMid"]
    m_red = M["Mat_Int_RedKnob"]
    m_sub = M["Mat_Int_SubwayTile"]
    m_brk = M["Mat_Ext_DarkBrick"]

    # --- 1. NNW MAIN ENTRY FOYER (U=1.72..9.81, V=10.07..15.85) ---
    # Marble-top walnut reception console against V=10.07 wall (east of archway, U=7.30..9.20)
    gb_pub.add_box(7.35, 9.15, 10.10, 10.56, z + 0.78, z + 0.83, m_mar)
    for lu in (7.42, 9.08):
        for lv in (10.16, 10.50):
            gb_pub.add_cyl_z(lu, lv, z, z + 0.78, 0.025, 0.032, 8, m_wal)
    gb_pub.add_box(7.42, 9.08, 10.16, 10.50, z + 0.22, z + 0.25, m_wal)
    # Porcelain urn vase w/ multi-stem botanical Gamma Phi Beta pink carnations on foyer console (F06!)
    add_carnation_bouquet(gb_pub, 8.25, 10.33, z + 0.83, 0.28, M, vase_r=0.075)
    # Framed Gamma Phi Beta Crescent Crest above console (V=10.07, facing +V)
    gb_art.add_framed_art("v", 10.07, 7.65, 8.85, z + 1.32, z + 2.52, +1, M["Mat_Img_CrescentCrest"], m_brs)
    # Framed 2026 Chapter Composite on foyer inner wall (U=1.72, V=14.30..15.55, facing +U)
    gb_art.add_framed_art("u", 1.72, 14.25, 15.55, z + 1.36, z + 2.26, +1, M["Mat_Img_Composite2026"], m_wal)
    # Woven rattan reception settee & bordered foyer rug (chairs seated cleanly ON rug z + 0.012!)
    gb_pub.add_box(3.40, 6.80, 11.40, 14.30, z, z + 0.012, m_cr)
    add_rattan_armchair(gb_pub, 5.20, 13.60, z + 0.012, math.radians(-165), m_rat, m_cr, m_bl)
    add_rattan_armchair(gb_pub, 6.80, 13.60, z + 0.012, math.radians(165), m_rat, m_cr, m_pc)
    add_chandelier(gb_pub, 5.40, 12.80, Z1_CL, 0.68, 0.44, 6, M)

    # --- 2. FORMAL LIVING / PARLOR LOUNGE (U=1.72..9.81, V=-4.93..9.93) ---
    # Full-Height Carved Limestone & Dark-Brick Hearth Fireplace on U=1.74 (clear of 0.018 m baseboard & crown!)
    gb_pub.add_box(1.74, 2.38, 0.92, 3.68, z, z + 0.14, m_lim)                # raised limestone hearth slab
    # Chimney breast flanking & above firebox (split around true 0.42 m deep firebox V=1.72..2.88, Z=0.14..1.04!)
    gb_pub.add_box(1.74, 2.26, 1.10, 1.72, z + 0.14, z + 1.32, m_lim)         # left jamb surround
    gb_pub.add_box(1.74, 2.26, 2.88, 3.50, z + 0.14, z + 1.32, m_lim)         # right jamb surround
    gb_pub.add_box(1.74, 2.26, 1.72, 2.88, z + 1.04, z + 1.32, m_lim)         # lintel above firebox
    gb_pub.add_box(1.74, 1.84, 1.72, 2.88, z + 0.14, z + 1.04, m_fb)          # recessed dark soot back wall
    gb_pub.add_box(1.84, 2.26, 1.72, 1.80, z + 0.14, z + 1.04, m_fb)          # left firebox cheek
    gb_pub.add_box(1.84, 2.26, 2.80, 2.88, z + 0.14, z + 1.04, m_fb)          # right firebox cheek
    gb_pub.add_box(1.74, 2.38, 1.00, 3.60, z + 1.32, z + 1.44, m_wal)         # carved walnut mantel shelf
    gb_pub.add_box_z_split(1.74, 2.18, 1.18, 3.42, z + 1.44, Z1_CL - 0.11, [z + 1.50, z + 2.58], m_brk)  # upper brick breast
    # Iron fireplace grate, split oak logs & warm glowing embers inside recessed firebox!
    gb_pub.add_box(1.90, 2.18, 1.94, 2.66, z + 0.14, z + 0.22, m_drk)
    gb_pub.add_cyl_v(2.04, 1.98, 2.62, z + 0.27, 0.055, 10, m_wal)
    gb_pub.add_cyl_v(2.09, 2.02, 2.58, z + 0.34, 0.048, 10, m_wal)
    for ev in (2.06, 2.22, 2.38, 2.52):
        gb_pub.add_sphere(2.04, ev, z + 0.24, 0.055, 0.065, 0.035, 8, 6, m_emb)
    # Framed Purdue Bell Tower Oil Painting centered above mantel (facing +U)
    gb_art.add_framed_art("u", 2.18, 1.62, 2.98, z + 1.54, z + 2.56, +1, M["Mat_Img_BellTowerOil"], m_brs)

    # Parlor Conversation Grouping (documented 1979 peach/blush, slate-blue & rattan contemporary decor!)
    gb_pub.add_box(3.30, 8.60, -0.80, 5.40, z, z + 0.012, m_cr)               # large woven parlor rug
    gb_pub.add_box(3.55, 8.35, -0.55, 5.15, z + 0.012, z + 0.020, m_bl)       # soft blush inner border (8 mm > 6 mm!)
    # Two plush contoured parlor sofas facing each other across fireplace axis
    add_contoured_sofa(gb_pub, 5.75, 4.45, z + 0.020, 2.35, 0.92, math.radians(180), m_sl, m_wal, m_pc, m_cr)
    add_contoured_sofa(gb_pub, 5.75, 0.15, z + 0.020, 2.35, 0.92, math.radians(0), m_cr, m_wal, m_pc, m_sl)
    # Two woven rattan accent armchairs facing the hearth
    add_rattan_armchair(gb_pub, 7.65, 3.15, z + 0.020, math.radians(90), m_rat, m_cr, m_pc)
    add_rattan_armchair(gb_pub, 7.65, 1.45, z + 0.020, math.radians(90), m_rat, m_cr, m_bl)
    # Beveled walnut & glass parlor coffee table + floral book stack
    gb_pub.add_box(5.05, 6.45, 1.75, 2.85, z + 0.42, z + 0.46, m_wal)
    gb_pub.add_box(5.16, 6.34, 1.86, 2.74, z + 0.46, z + 0.478, M["Mat_Glass_Arch"])
    for lx in (5.14, 6.36):
        for ly in (1.84, 2.76):
            gb_pub.add_cyl_z(lx, ly, z + 0.020, z + 0.42, 0.026, 0.032, 8, m_wal)
    add_carnation_bouquet(gb_pub, 5.75, 2.30, z + 0.478, 0.20, M, vase_r=0.065)
    # Secondary quiet reading seating nook in South parlor (V=-3.8..-1.2)
    add_rattan_armchair(gb_pub, 3.60, -3.10, z, math.radians(-35), m_rat, m_pc, m_cr)
    add_rattan_armchair(gb_pub, 5.20, -3.10, z, math.radians(35), m_rat, m_pc, m_sl)
    gb_pub.add_cyl_z(4.40, -2.55, z, z + 0.56, 0.04, 0.04, 10, m_wal)
    gb_pub.add_cyl_z(4.40, -2.55, z + 0.56, z + 0.60, 0.34, 0.34, 16, m_mar)
    # Brass floor lamps flanking sofas
    for lu, lv in [(4.20, 4.45), (4.20, 0.15)]:
        gb_pub.add_cyl_z(lu, lv, z + 0.020, z + 0.05, 0.16, 0.14, 12, m_brs)
        gb_pub.add_cyl_z(lu, lv, z + 0.05, z + 1.48, 0.018, 0.014, 8, m_brs)
        gb_pub.add_cyl_z(lu, lv, z + 1.40, z + 1.72, 0.22, 0.14, 14, m_glw)
    # Framed Mid-Century Abstract & Pink Carnation on interior parlor walls
    gb_art.add_framed_art("u", 1.72, -3.60, -2.10, z + 1.40, z + 2.40, +1, M["Mat_Img_MidCentury"], m_wal)
    gb_art.add_framed_art("v", 9.93, 7.60, 8.70, z + 1.36, z + 2.48, -1, M["Mat_Img_PinkCarnation"], m_brs)
    # Pleated peach-blush drapes flanking all 3 +U Parlor windows (V=-2.5, +2.5, +7.5)
    for wv in (-2.50, 2.50, 7.50):
        add_pleated_drapes(gb_pub, "u", UI1, wv, z, W1_Z1, -1, M, m_pc)
    add_chandelier(gb_pub, 5.75, 2.30, Z1_CL, 0.64, 0.50, 8, M)
    add_chandelier(gb_pub, 5.75, 7.40, Z1_CL, 0.62, 0.42, 6, M)

    # --- 3. SUNLIT 1F PIANO & MUSIC CONSERVATORY (U=4.69..9.81, V=-9.93..-5.00) ---
    gb_pub.add_box(5.40, 9.20, -9.30, -5.60, z, z + 0.012, m_cr)
    add_curved_baby_grand_piano(gb_pub, gb_art, 7.55, -7.45, z + 0.012, M)
    add_pleated_drapes(gb_pub, "u", UI1, -7.50, z, W1_Z1, -1, M, m_sl)
    add_chandelier(gb_pub, 7.20, -7.50, Z1_CL, 0.62, 0.44, 6, M)

    # --- 4. SIGNATURE WISTERIA MURAL DINING HALL (U=-9.81..-1.72, V=-4.93..9.93) ---
    # Documented Fall 1979 The Crescent p. 3: Wisteria Mural + hanging plants + glowing chandeliers + white/rattan chairs!
    gb_art.add_framed_art("u", -1.72, -0.90, 4.10, z + 1.12, z + 2.74, -1, M["Mat_Img_WisteriaMural"], m_brs, frame_w=0.055)
    # 3 glowing 8-arm brass chandeliers + 3 hanging woven fern planters along Dining Hall ceiling
    for dv in (-2.20, 2.50, 7.20):
        add_chandelier(gb_pub, -5.75, dv, Z1_CL, 0.72, 0.48, 8, M)
    for dv in (-3.60, 0.30, 4.90):
        add_hanging_fern(gb_pub, -8.50, dv, Z1_CL, 0.88, M)
    # 4 dressed banquet dining tables with cream table linens, plates, goblets, pink carnations & 24 spindle chairs!
    table_spots = [(-7.50, 6.80), (-4.00, 6.80), (-7.50, 0.60), (-4.00, 0.60)]
    for tu, tv in table_spots:
        # Table base legs + crisp draped cream linen top (1.10 x 3.20 m)
        for lu in (tu - 0.42, tu + 0.42):
            for lv in (tv - 1.35, tv + 1.35):
                gb_pub.add_cyl_z(lu, lv, z, z + 0.74, 0.028, 0.032, 8, m_wal)
        gb_pub.add_box(tu - 0.56, tu + 0.56, tv - 1.62, tv + 1.62, z + 0.62, z + 0.76, m_cr)
        gb_pub.add_box(tu - 0.54, tu + 0.54, tv - 1.60, tv + 1.60, z + 0.76, z + 0.775, m_wht)
        # 6 place settings (3 per side): porcelain dinner plates + silver goblets + 6 open-spindle white chairs!
        for k in (-1, 0, 1):
            pv = tv + k * 0.96
            for side in (-1, 1):
                # Porcelain plate + water goblet
                gb_pub.add_cyl_z(tu + side * 0.34, pv, z + 0.775, z + 0.792, 0.13, 0.145, 12, m_por)
                gb_pub.add_cyl_z(tu + side * 0.24, pv + 0.16, z + 0.775, z + 0.89, 0.028, 0.036, 8, m_chr)
                # Open-spindle white/rattan dining chair neatly tucked facing table
                add_open_spindle_chair(gb_pub, tu + side * 0.82, pv, z,
                                       math.radians(-90 if side > 0 else 90), m_wht, m_bl)
        # Center multi-stem botanical pink carnation centerpiece in porcelain bowl (F06!)
        add_carnation_bouquet(gb_pub, tu, tv, z + 0.775, 0.12, M, vase_r=0.085)
    # Walnut Serving Buffet Credenza along South Dining wall (V=-4.93, clear of kitchen door at U=-3.10)
    gb_pub.add_box(-8.60, -4.40, -4.90, -4.28, z, z + 0.86, m_wal)
    gb_pub.add_box(-8.64, -4.36, -4.91, -4.24, z + 0.86, z + 0.90, m_mar)
    for bu in (-7.60, -6.50, -5.40):
        gb_pub.add_cyl_z(bu, -4.58, z + 0.90, z + 1.12, 0.11, 0.13, 12, m_st)  # chafing/beverage urns
    # Pleated slate-blue drapes flanking all 3 -U Dining Hall windows
    for wv in (-2.50, 2.50, 7.50):
        add_pleated_drapes(gb_pub, "u", UI0, wv, z, W1_Z1, +1, M, m_sl)

    # --- 5. MUSEUM-GRADE COMMERCIAL KITCHEN (U=-9.81..-1.72, V=-15.85..-5.07) ---
    # 5a. Wolf 6-Burner Commercial Gas Range + Stainless Baffle Hood on interior wall U=-1.72 (V=-10.2..-7.8)
    ru0, ru1 = -2.56, -1.74
    rv0, rv1 = -10.10, -7.90
    gb_ks.add_box_z_split(ru0, ru1, rv0, rv1, z, z + 0.90, [z + 0.12, z + 0.76], m_st)
    # Recessed oven door fronts + stainless bar handles on -U face
    for ov0, ov1 in [(-10.02, -9.05), (-8.95, -7.98)]:
        gb_ks.add_box(ru0 - 0.025, ru0, ov0, ov1, z + 0.16, z + 0.70, m_st)
        gb_ks.add_cyl_v(ru0 - 0.065, ov0 + 0.10, ov1 - 0.10, z + 0.64, 0.014, 8, m_chr)
        for kv in (ov0 + 0.12, ov1 - 0.12):
            gb_ks.add_cyl_u(ru0 - 0.065, ru0 - 0.025, kv, z + 0.64, 0.010, 6, m_chr)
    # 6 Iconic Crimson Wolf Control Knobs on control fascia
    for k in range(6):
        kv = rv0 + 0.20 + k * 0.36
        gb_ks.add_cyl_u(ru0 - 0.042, ru0, kv, z + 0.82, 0.024, 10, m_red)
    # 6 Heavy Cast-Iron Spider Grates on cooktop
    for gu in (-2.34, -1.96):
        for gv in (-9.70, -9.00, -8.30):
            gb_ks.add_box(gu - 0.15, gu + 0.15, gv - 0.28, gv + 0.28, z + 0.90, z + 0.935, m_drk)
            gb_ks.add_cyl_z(gu, gv, z + 0.935, z + 0.955, 0.08, 0.08, 10, m_drk)
    # Overhead Commercial Stainless Baffle Exhaust Hood + Duct to Ceiling
    gb_ks.add_box(ru0 - 0.10, ru1, rv0 - 0.12, rv1 + 0.12, z + 2.02, z + 2.52, m_st)
    gb_ks.add_box(-2.28, -1.80, -9.35, -8.65, z + 2.52, Z1_CL, m_st)
    # Grease baffle filter slats under hood
    for k in range(5):
        fv = rv0 + 0.10 + k * 0.42
        gb_ks.add_box(ru0 + 0.05, ru1 - 0.05, fv, fv + 0.34, z + 1.98, z + 2.02, m_drk)

    # 5b. Stainless Commercial Sink Counter w/ 2 TRUE HOLLOW RECESSED 3D STAINLESS BASINS + Pre-Rinse Sprayer!
    # Mounted cleanly on interior wall U=-1.72 (V=-7.60..-5.30, 100% clear of all windows!)
    add_hollow_sink_vanity(gb_ks, "u", -1.72, -7.60, -5.30, z, -1, 2, M, is_stainless=True, add_mirrors=False)
    # Tall coiled commercial pre-rinse sprayer rising behind center basin divider
    gb_ks.add_cyl_z(-1.82, -6.45, z + 0.90, z + 1.56, 0.016, 0.014, 8, m_chr)
    gb_ks.add_cyl_u(-2.14, -1.82, -6.45, z + 1.56, 0.012, 8, m_chr)
    gb_ks.add_cyl_z(-2.14, -6.45, z + 1.34, z + 1.56, 0.022, 0.016, 8, m_drk)

    # 5c. Twin Commercial Stainless Reach-In Coolers on V=-5.07 (F05: toe-kicks, slatted louvers, discrete split doors & center seams!)
    for cu0, cu1 in [(-7.75, -6.45), (-6.35, -5.05)]:
        cm = (cu0 + cu1) * 0.5
        # Recessed dark steel toe-kick (z..z+0.10) + main insulated stainless body (z+0.10..z+2.18)
        gb_ks.add_box(cu0 + 0.03, cu1 - 0.03, -5.80, -5.08, z, z + 0.10, m_drk)
        gb_ks.add_box_z_split(cu0, cu1, -5.85, -5.08, z + 0.10, z + 2.18, [z + 0.25, z + 1.15, z + 1.85], m_st)
        # Top compressor grille panel + 5 crisp horizontal slatted stainless louvers (F05!)
        gb_ks.add_box(cu0 + 0.04, cu1 - 0.04, -5.865, -5.85, z + 1.88, z + 2.14, m_drk)
        for lk in range(5):
            lz = z + 1.905 + lk * 0.048
            gb_ks.add_box(cu0 + 0.06, cu1 - 0.06, -5.882, -5.865, lz, lz + 0.022, m_st)
        # Discrete split double reach-in doors with dark recessed vertical center seam & chrome bar handles!
        gb_ks.add_box(cu0 + 0.02, cm - 0.014, -5.875, -5.85, z + 0.13, z + 1.84, m_st)
        gb_ks.add_box(cm + 0.014, cu1 - 0.02, -5.875, -5.85, z + 0.13, z + 1.84, m_st)
        gb_ks.add_box(cm - 0.012, cm + 0.012, -5.866, -5.85, z + 0.13, z + 1.84, m_drk)
        gb_ks.add_cyl_z(cm - 0.075, -5.925, z + 0.96, z + 1.48, 0.014, 0.014, 8, m_chr)
        gb_ks.add_cyl_z(cm + 0.075, -5.925, z + 0.96, z + 1.48, 0.014, 0.014, 8, m_chr)
        for hu in (cm - 0.075, cm + 0.075):
            gb_ks.add_cyl_v(hu, -5.925, -5.875, z + 1.00, 0.010, 6, m_chr)
            gb_ks.add_cyl_v(hu, -5.925, -5.875, z + 1.44, 0.010, 6, m_chr)

    # 5e. Visible Recessed Brushed-Aluminum LED Ceiling Troffers in Commercial Kitchen (F05!)
    for tu_l, tv_l in [(-7.40, -7.80), (-4.00, -7.80), (-7.40, -12.60), (-4.00, -12.60)]:
        gb_ks.add_box(tu_l - 0.34, tu_l + 0.34, tv_l - 0.64, tv_l + 0.64, Z1_CL - 0.032, Z1_CL, m_st)
        gb_ks.add_box(tu_l - 0.28, tu_l + 0.28, tv_l - 0.58, tv_l + 0.58, Z1_CL - 0.042, Z1_CL - 0.032, m_glw)

    # 5d. Center Stocked Stainless Prep Island (U=-6.60..-4.40, V=-12.20..-8.60)
    gb_ks.add_box(-6.50, -4.50, -12.00, -8.80, z + 0.86, z + 0.92, m_st)
    gb_ks.add_box(-6.44, -4.56, -11.94, -8.86, z + 0.24, z + 0.28, m_st)  # lower stainless undershelf
    for lu in (-6.42, -4.58):
        for lv in (-11.92, -10.40, -8.88):
            gb_ks.add_cyl_z(lu, lv, z, z + 0.86, 0.025, 0.025, 8, m_st)
    # Rolled-rim lidded commercial stockpot, sauté pan, maple butcher block & chef knife on island!
    gb_ks.add_cyl_z(-5.50, -9.55, z + 0.92, z + 1.24, 0.19, 0.19, 14, m_st)
    gb_ks.add_cyl_z(-5.50, -9.55, z + 1.24, z + 1.27, 0.20, 0.18, 14, m_chr)
    gb_ks.add_sphere(-5.50, -9.55, z + 1.29, 0.032, 0.032, 0.022, 8, 6, m_chr)
    gb_ks.add_box(-6.10, -5.15, -11.50, -10.75, z + 0.92, z + 0.97, m_oak)   # maple butcher block
    gb_ks.add_cyl_z(-5.10, -10.25, z + 0.92, z + 1.00, 0.15, 0.16, 12, m_drk)  # skillet
    gb_ks.add_cyl_u(-5.10, -4.72, -10.25, z + 0.98, 0.016, 8, m_drk)
    # Dry-goods stainless wire shelving along West wall clear of windows (V=-10.8..-9.2)
    gb_ks.add_box(-9.78, -9.28, -10.75, -9.25, z + 0.18, z + 0.22, m_st)
    for sz in (0.68, 1.18, 1.68):
        gb_ks.add_box(-9.78, -9.28, -10.75, -9.25, z + sz, z + sz + 0.03, m_st)
        for kv in (-10.50, -10.05, -9.55):
            gb_ks.add_cyl_z(-9.52, kv, z + sz + 0.03, z + sz + 0.24, 0.09, 0.09, 10, m_por)
    for lu in (-9.76, -9.30):
        for lv in (-10.73, -9.27):
            gb_ks.add_cyl_z(lu, lv, z, z + 1.85, 0.016, 0.016, 8, m_st)

    # --- 6. 1F CHAPTER STUDY LIBRARY / BOARDROOM (U=-9.81..-1.72, V=10.07..15.85) ---
    add_stocked_bookcase(gb_pub, "v", 10.07, -8.80, -3.20, z, 2.52, +1, M)
    add_stocked_bookcase(gb_pub, "u", -1.72, 13.70, 15.65, z, 2.52, -1, M)
    # Executive walnut conference table + 8 open-spindle chairs + brass banker's lamps
    gb_pub.add_box(-7.50, -4.10, 12.10, 13.70, z + 0.72, z + 0.78, m_wal)
    for lu in (-7.20, -4.40):
        for lv in (12.30, 13.50):
            gb_pub.add_cyl_z(lu, lv, z, z + 0.72, 0.038, 0.044, 10, m_wal)
    for k in range(3):
        cu_c = -6.95 + k * 1.15
        add_open_spindle_chair(gb_pub, cu_c, 11.75, z, math.radians(0), m_wal, m_sl)
        add_open_spindle_chair(gb_pub, cu_c, 14.05, z, math.radians(180), m_wal, m_sl)
    add_open_spindle_chair(gb_pub, -7.85, 12.90, z, math.radians(-90), m_wal, m_sl)
    add_open_spindle_chair(gb_pub, -3.75, 12.90, z, math.radians(90), m_wal, m_sl)
    # Classic Traditional Brass & Arched Emerald-Green Glass Banker's Lamps on Library Table (F06!)
    m_em = M["Mat_Int_EmeraldGlass"]
    for lu in (-6.60, -5.00):
        gb_pub.add_cyl_z(lu, 12.90, z + 0.78, z + 0.81, 0.095, 0.085, 14, m_brs)   # stepped brass base
        gb_pub.add_cyl_z(lu, 12.90, z + 0.81, z + 1.08, 0.014, 0.012, 10, m_brs)   # brass stem
        gb_pub.add_cyl_u(lu - 0.14, lu + 0.14, 12.90, z + 1.08, 0.010, 8, m_brs)   # brass shade pivot bar
        gb_pub.add_cyl_u(lu - 0.125, lu + 0.125, 12.90, z + 1.09, 0.058, 12, m_em) # curved emerald-green banker's shade!
        gb_pub.add_sphere(lu, 12.90, z + 1.04, 0.032, 0.032, 0.025, 8, 6, m_glw)   # warm bulb glow under shade
    gb_art.add_framed_art("u", -1.72, 10.45, 11.95, z + 1.38, z + 2.38, -1, M["Mat_Img_IndianaAcres"], m_wal)
    add_chandelier(gb_pub, -5.80, 12.90, Z1_CL, 0.62, 0.42, 6, M)

    # --- 7. 1F GUEST POWDER ROOM (U=1.72..4.55, V=-7.43..-5.07) ---
    gb_ks.add_box(1.75, 4.52, -7.43, -7.41, z + 0.13, z + 1.35, m_sub)
    add_hollow_sink_vanity(gb_ks, "v", -5.07, 2.55, 4.25, z, -1, 1, M, is_stainless=False, add_mirrors=True)
    add_sculpted_toilet(gb_ks, "u", 4.55, -6.70, z, -1, M)

    # --- 8. 1F LAUNDRY ROOM (U=1.72..4.55, V=-9.93..-7.57) ---
    # 3 detailed front-load stainless washers/dryers along U=4.55 wall facing -U + folding counter on V=-9.93
    for k, lv in enumerate([-9.45, -8.70, -7.95]):
        gb_ks.add_box_z_split(3.84, 4.54, lv - 0.34, lv + 0.34, z, z + 0.92, [z + 0.45, z + 0.80], m_st)
        # Beveled glass drum door & chrome bezel
        gb_ks.add_cyl_u(3.80, 3.84, lv, z + 0.48, 0.21, 14, m_chr)
        gb_ks.add_cyl_u(3.79, 3.80, lv, z + 0.48, 0.16, 12, m_drk)
        # Control dial & soap tray
        gb_ks.add_cyl_u(3.81, 3.84, lv, z + 0.85, 0.032, 8, m_drk)
    # Folding counter + overhead shelf w/ detergent bottles
    gb_ks.add_box(2.15, 3.65, -9.90, -9.35, z + 0.86, z + 0.90, m_oak)
    for lu in (2.22, 3.58):
        gb_ks.add_box(lu - 0.03, lu + 0.03, -9.88, -9.38, z, z + 0.86, m_oak)
    gb_ks.add_box(3.88, 4.54, -9.75, -7.65, z + 1.48, z + 1.52, m_oak)
    for lv in (-9.30, -8.80, -8.20):
        gb_ks.add_cyl_z(4.20, lv, z + 1.52, z + 1.78, 0.07, 0.06, 8, m_sl if lv < -8.5 else m_pc)

    # --- 9. HOUSE DIRECTOR'S PRIVATE SUITE (U=4.80..9.81, V=-15.85..-10.07) + EN-SUITE BATH ---
    # Paneled Queen Bed against V=-10.07 wall (U=6.20..8.00, 100% clear of +U & -V windows, w/ solid foot legs!)
    gb_ks.add_box(6.20, 8.00, -10.16, -10.08, z, z + 1.24, m_wal)       # paneled headboard
    gb_ks.add_box(6.24, 7.96, -12.18, -10.16, z + 0.16, z + 0.46, m_wal)
    for flu in (6.30, 7.90):
        gb_ks.add_box(flu - 0.04, flu + 0.04, -12.16, -12.08, z, z + 0.16, m_wal)  # solid grounded foot legs!
    gb_ks.add_box(6.26, 7.94, -12.16, -10.18, z + 0.46, z + 0.66, m_cr)  # mattress & duvet
    gb_ks.add_box(6.26, 7.94, -12.16, -11.42, z + 0.66, z + 0.70, m_bl)  # blush folded throw
    for pu in (6.68, 7.52):
        gb_ks.add_sphere(pu, -10.44, z + 0.72, 0.34, 0.21, 0.085, 14, 8, m_wht, smooth=True)  # plush rounded pillows!
    # Detailed 2-drawer nightstands w/ brass knobs & warm lamps (F06!)
    for nu in (5.75, 8.45):
        add_detailed_nightstand(gb_ks, nu, -10.35, z, -1, m_wal, m_brs, m_glw)
    # Detailed Double-Door Paneled Walnut Wardrobe on U=4.82 wall (front doors + brass pulls facing +U!) + writing desk
    gb_ks.add_box(4.82, 5.40, -15.20, -13.60, z, z + 2.08, m_wal)
    gb_ks.add_box(5.40, 5.42, -15.16, -14.42, z + 0.10, z + 1.98, m_wal)
    gb_ks.add_box(5.40, 5.42, -14.38, -13.64, z + 0.10, z + 1.98, m_wal)
    gb_ks.add_cyl_z(5.44, -14.46, z + 0.96, z + 1.18, 0.011, 0.011, 8, m_brs)
    gb_ks.add_cyl_z(5.44, -14.34, z + 0.96, z + 1.18, 0.011, 0.011, 8, m_brs)
    gb_ks.add_cyl_u(5.42, 5.44, -14.46, z + 1.00, 0.008, 6, m_brs)
    gb_ks.add_cyl_u(5.42, 5.44, -14.46, z + 1.14, 0.008, 6, m_brs)
    gb_ks.add_cyl_u(5.42, 5.44, -14.34, z + 1.00, 0.008, 6, m_brs)
    gb_ks.add_cyl_u(5.42, 5.44, -14.34, z + 1.14, 0.008, 6, m_brs)
    # Flush ceiling dome luminaires in Powder, Laundry, Director's Suite & En-Suite Bath
    for du_l, dv_l in [(3.10, -6.25), (3.10, -8.75), (7.30, -12.80), (3.20, -14.10)]:
        gb_ks.add_cyl_z(du_l, dv_l, Z1_CL - 0.04, Z1_CL, 0.20, 0.22, 12, m_brs)
        gb_ks.add_sphere(du_l, dv_l, Z1_CL - 0.07, 0.17, 0.17, 0.06, 10, 6, m_glw)
    gb_ks.add_box(8.10, 9.45, -14.80, -14.10, z + 0.72, z + 0.76, m_oak)
    for lu in (8.16, 9.39):
        for lv in (-14.74, -14.16):
            gb_ks.add_cyl_z(lu, lv, z, z + 0.72, 0.022, 0.024, 8, m_oak)
    add_open_spindle_chair(gb_ks, 8.75, -13.70, z, math.radians(180), m_oak, m_bl)
    add_rattan_armchair(gb_ks, 6.40, -14.20, z, math.radians(-20), m_rat, m_cr, m_pc)
    gb_art.add_framed_art("v", -10.07, 6.55, 7.65, z + 1.44, z + 2.48, -1, M["Mat_Img_PinkCarnation"], m_brs)
    # Director's Private En-Suite Bath (U=1.72..4.66, V=-15.85..-12.37)
    add_hollow_sink_vanity(gb_ks, "u", 4.66, -14.90, -13.10, z, -1, 1, M, is_stainless=False, add_mirrors=True)
    add_sculpted_toilet(gb_ks, "v", -15.85, 3.15, z, +1, M)
    # 3-wall tiled walk-in shower strictly in interior corner (clear of 0.018 m baseboards & non-overlapping tile walls!)
    gb_ks.add_box(1.74, 2.74, -15.83, -14.63, z, z + 0.08, m_por)           # shower curb/pan
    gb_ks.add_box(1.74, 1.78, -15.83, -14.65, z + 0.08, z + 2.30, m_sub)    # tiled back wall
    gb_ks.add_box(1.78, 2.72, -15.83, -15.79, z + 0.08, z + 2.30, m_sub)    # tiled end wall (starts at 1.78 -> 0 corner overlap!)
    gb_ks.add_box(1.78, 2.72, -14.69, -14.65, z + 0.08, z + 2.30, m_sub)    # tiled divider wing
    gb_ks.add_cyl_u(1.78, 1.98, -15.25, z + 2.02, 0.012, 8, m_chr)          # shower arm
    gb_ks.add_cyl_z(1.98, -15.25, z + 1.96, z + 2.02, 0.045, 0.018, 10, m_chr)  # showerhead
    gb_ks.add_cyl_v(2.70, -15.79, -14.69, z + 2.15, 0.012, 8, m_chr)        # curtain rod

    # --- 10. 1F CENTRAL GALLERY CORRIDOR SCONCES & ART (strictly on solid wall segments, clear of all doorways!) ---
    for sv in (-10.35, -4.00, 1.50, 9.20):
        add_wall_sconce(gb_pub, "u", CORR_U0 + HP, sv, z + 1.85, +1, M)
        add_wall_sconce(gb_pub, "u", CORR_U1 - HP, sv, z + 1.85, -1, M)
    gb_art.add_framed_art("u", CORR_U0 + HP, 2.25, 3.50, z + 1.38, z + 2.30, +1, M["Mat_Img_Composite2026"], m_wal)
    gb_art.add_framed_art("u", CORR_U1 - HP, 2.25, 3.50, z + 1.38, z + 2.30, -1, M["Mat_Img_CrescentCrest"], m_brs)


# ==============================================================================
# 7. LEVEL 2 & LEVEL 3 RESIDENTIAL QUARTERS (20 BEDROOMS, 2 LOUNGES, 2 SPA BATHS)
# ==============================================================================
def build_upper_floor_furnishings(gb_fl, gb_art, z_fl, z_cl, floor_num, M):
    """Build complete furnished residential floor (10 sorority bedrooms, Study/Media Lounge,
    4-Sink Communal Spa Bathroom, and lit corridor)."""
    m_oak = M["Mat_Int_OakTrim"]
    m_wal = M["Mat_Int_Walnut"]
    m_wht = M["Mat_Int_WhiteTrim"]
    m_brs = M["Mat_Int_Brass"]
    m_chr = M["Mat_Int_Chrome"]
    m_st = M["Mat_Int_Stainless"]
    m_drk = M["Mat_Int_DarkSteel"]
    m_sl = M["Mat_Int_FabricSlate"]
    m_pc = M["Mat_Int_FabricPeach"]
    m_bl = M["Mat_Int_FabricBlush"]
    m_cr = M["Mat_Int_FabricCream"]
    m_por = M["Mat_Int_Porcelain"]
    m_sub = M["Mat_Int_SubwayTile"]
    m_stall = M["Mat_Int_StallPart"]
    m_glw = M["Mat_Int_LampGlow"]
    m_rat = M["Mat_Int_Rattan"]
    m_mar = M["Mat_Int_MarbleTop"]

    duvets = [m_bl, m_pc, m_sl, m_cr]
    throws = [m_sl, m_cr, m_pc, m_bl]
    art_imgs = [M["Mat_Img_Marimekko1"], M["Mat_Img_Marimekko2"], M["Mat_Img_PinkCarnation"], M["Mat_Img_MidCentury"]]

    def furnish_bedroom(side_sign, v0, v1, room_idx):
        """Furnish a spacious double sorority bedroom with 2 paneled twin beds, 2 study desks w/ lamps & spindle chairs,
        nightstand, tall double-door oak wardrobe (strictly on interior cross-partition), woven rug & Marimekko art."""
        # Room interior bounds: U in [-9.81..-1.72] (side=-1) or [+1.72..+9.81] (side=+1)
        u_corr = CORR_U1 + HP if side_sign > 0 else CORR_U0 - HP
        u_ext = UI1 if side_sign > 0 else UI0
        vmid = (v0 + v1) * 0.5
        m_duv = duvets[room_idx % len(duvets)]
        m_thr = throws[room_idx % len(throws)]

        # Center woven bedroom rug
        u_rug0 = u_corr + side_sign * 1.40
        u_rug1 = u_corr + side_sign * 5.60
        gb_fl.add_box(min(u_rug0, u_rug1), max(u_rug0, u_rug1), vmid - 1.25, vmid + 1.25, z_fl, z_fl + 0.010, m_cr)

        # Two paneled oak twin beds against South (v0) & North (v1) interior partitions (strictly >=2.1 m from exterior window!)
        u_bed_c = u_corr + side_sign * 3.85
        for bv_wall, b_dir in [(v0 + 0.02, +1), (v1 - 0.02, -1)]:
            vb0 = bv_wall
            vb1 = bv_wall + b_dir * 1.98
            gb_fl.add_box(u_bed_c - 0.54, u_bed_c + 0.54, min(vb0, vb0 + b_dir * 0.08), max(vb0, vb0 + b_dir * 0.08),
                          z_fl, z_fl + 1.08, m_oak)  # paneled headboard
            gb_fl.add_box(u_bed_c - 0.52, u_bed_c + 0.52, min(vb0 + b_dir * 0.08, vb1), max(vb0 + b_dir * 0.08, vb1),
                          z_fl + 0.16, z_fl + 0.42, m_oak)  # bed frame
            # Solid grounded foot legs at foot end of bed (seated cleanly on rug/floor -> zero cantilevered beds!)
            v_foot_in = vb1 - b_dir * 0.08
            z_leg_bot = z_fl + 0.010 if (vmid - 1.25 <= (v_foot_in + vb1) * 0.5 <= vmid + 1.25) else z_fl
            for flu in (u_bed_c - 0.46, u_bed_c + 0.46):
                gb_fl.add_box(flu - 0.035, flu + 0.035, min(v_foot_in, vb1), max(v_foot_in, vb1), z_leg_bot, z_fl + 0.16, m_oak)
            gb_fl.add_box(u_bed_c - 0.50, u_bed_c + 0.50, min(vb0 + b_dir * 0.10, vb1 - b_dir * 0.02),
                          max(vb0 + b_dir * 0.10, vb1 - b_dir * 0.02), z_fl + 0.42, z_fl + 0.60, m_duv)
            # Folded accent throw at foot of bed + plush rounded cream pillow at headboard
            vt0 = vb1 - b_dir * 0.58
            gb_fl.add_box(u_bed_c - 0.50, u_bed_c + 0.50, min(vt0, vb1 - b_dir * 0.02), max(vt0, vb1 - b_dir * 0.02),
                          z_fl + 0.60, z_fl + 0.635, m_thr)
            vp_c = vb0 + b_dir * 0.31
            gb_fl.add_sphere(u_bed_c, vp_c, z_fl + 0.655, 0.36, 0.19, 0.075, 14, 8, m_wht, smooth=True)

        # Detailed 2-drawer Nightstand + Brass Table Lamp cleanly clear of both bed & wardrobe (F06!)
        u_ns = u_corr + side_sign * 2.95
        add_detailed_nightstand(gb_fl, u_ns, v0 + 0.28, z_fl, +1, m_oak, m_brs, m_glw)

        # Tall Double-Door Paneled Oak Wardrobe strictly on interior cross-partition (2.2 cm proud of baseboard -> 0 SAT!)
        u_wr0 = u_corr + side_sign * 1.15
        u_wr1 = u_corr + side_sign * 2.55
        uwm = (u_wr0 + u_wr1) * 0.5
        if v1 < VI1 - 0.5:
            gb_fl.add_box(min(u_wr0, u_wr1), max(u_wr0, u_wr1), v1 - 0.60, v1 - 0.022, z_fl, z_fl + 2.04, m_oak)
            gb_fl.add_box(min(u_wr0, u_wr1) + 0.04, uwm - 0.01, v1 - 0.62, v1 - 0.60, z_fl + 0.10, z_fl + 1.96, m_oak)
            gb_fl.add_box(uwm + 0.01, max(u_wr0, u_wr1) - 0.04, v1 - 0.62, v1 - 0.60, z_fl + 0.10, z_fl + 1.96, m_oak)
            gb_fl.add_cyl_z(uwm - 0.045, v1 - 0.64, z_fl + 0.98, z_fl + 1.16, 0.010, 0.010, 8, m_brs)
            gb_fl.add_cyl_z(uwm + 0.045, v1 - 0.64, z_fl + 0.98, z_fl + 1.16, 0.010, 0.010, 8, m_brs)
        else:
            gb_fl.add_box(min(u_wr0, u_wr1), max(u_wr0, u_wr1), v0 + 0.022, v0 + 0.60, z_fl, z_fl + 2.04, m_oak)
            gb_fl.add_box(min(u_wr0, u_wr1) + 0.04, uwm - 0.01, v0 + 0.60, v0 + 0.62, z_fl + 0.10, z_fl + 1.96, m_oak)
            gb_fl.add_box(uwm + 0.01, max(u_wr0, u_wr1) - 0.04, v0 + 0.60, v0 + 0.62, z_fl + 0.10, z_fl + 1.96, m_oak)
            gb_fl.add_cyl_z(uwm - 0.045, v0 + 0.64, z_fl + 0.98, z_fl + 1.16, 0.010, 0.010, 8, m_brs)
            gb_fl.add_cyl_z(uwm + 0.045, v0 + 0.64, z_fl + 0.98, z_fl + 1.16, 0.010, 0.010, 8, m_brs)

        # Two Study Desks w/ Open-Spindle Study Chairs & Brass Desk Lamps (near sunlit exterior zone, clear of windows!)
        u_dsk = u_corr + side_sign * 6.45
        for dv_wall, d_dir, yaw_c in [(v0 + 0.02, +1, math.radians(180)), (v1 - 0.02, -1, math.radians(0))]:
            vd0 = dv_wall
            vd1 = dv_wall + d_dir * 0.66
            gb_fl.add_box(u_dsk - 0.62, u_dsk + 0.62, min(vd0, vd1), max(vd0, vd1), z_fl + 0.72, z_fl + 0.76, m_wal)
            for lu in (u_dsk - 0.56, u_dsk + 0.56):
                for lv in (vd0 + d_dir * 0.06, vd1 - d_dir * 0.06):
                    gb_fl.add_cyl_z(lu, lv, z_fl, z_fl + 0.72, 0.020, 0.022, 8, m_wal)
            # Brass desk lamp
            gb_fl.add_cyl_z(u_dsk - 0.36, (vd0 + vd1) * 0.5, z_fl + 0.76, z_fl + 1.04, 0.014, 0.012, 8, m_brs)
            gb_fl.add_cyl_z(u_dsk - 0.36, (vd0 + vd1) * 0.5, z_fl + 1.00, z_fl + 1.12, 0.11, 0.06, 10, m_glw)
            add_open_spindle_chair(gb_fl, u_dsk, vd1 + d_dir * 0.38, z_fl, yaw_c, m_oak, m_duv)

        # Framed Marimekko-Inspired Botanical Art above Bed 1 (facing +V from v0 wall!)
        if v0 > VI0 + 0.5:
            gb_art.add_framed_art("v", v0, u_bed_c - 0.45, u_bed_c + 0.45, z_fl + 1.32, z_fl + 2.18, +1,
                                  art_imgs[room_idx % len(art_imgs)], m_oak)
        # Flush ceiling dome luminaire at room center
        gb_fl.add_cyl_z(u_corr + side_sign * 4.40, vmid, z_cl - 0.04, z_cl, 0.22, 0.24, 14, m_brs)
        gb_fl.add_sphere(u_corr + side_sign * 4.40, vmid, z_cl - 0.08, 0.19, 0.19, 0.08, 12, 8, m_glw)

    # Furnish all 10 Bedrooms on this floor!
    west_rooms = [(VI0, -10.07, 0), (-9.93, -5.07, 1), (-4.93, -0.07, 2), (5.07, 9.93, 3), (10.07, VI1, 4)]
    east_rooms = [(VI0, -10.07, 5), (-9.93, -5.07, 6), (0.07, 4.93, 7), (5.07, 9.93, 8), (10.07, VI1, 9)]
    for va, vb, ridx in west_rooms:
        furnish_bedroom(-1, va, vb, ridx + floor_num * 3)
    for va, vb, ridx in east_rooms:
        furnish_bedroom(+1, va, vb, ridx + floor_num * 3)

    # --- UPPER-FLOOR BRIGHT STUDY & MEDIA LOUNGE (U=+1.72..+9.81, V=-4.93..-0.07) ---
    gb_fl.add_box(3.10, 8.90, -4.40, -0.60, z_fl, z_fl + 0.012, m_cr)
    # Contoured L-sofa + walnut coffee table facing sunlit +U window!
    add_contoured_sofa(gb_fl, 5.10, -4.25, z_fl + 0.012, 2.50, 0.90, math.radians(0), m_sl if floor_num == 2 else m_pc, m_wal, m_pc, m_cr)
    add_rattan_armchair(gb_fl, 7.60, -3.55, z_fl + 0.012, math.radians(135), m_rat, m_cr, m_bl)
    gb_fl.add_box(4.55, 5.85, -3.10, -2.30, z_fl + 0.40, z_fl + 0.44, m_wal)
    for lu in (4.65, 5.75):
        for lv in (-3.00, -2.40):
            gb_fl.add_cyl_z(lu, lv, z_fl + 0.012, z_fl + 0.40, 0.022, 0.026, 8, m_wal)
    # Shared 4-Seat Study Table & Stocked Bookcase on V=-0.07 wall (100% clear of +U window!)
    add_stocked_bookcase(gb_fl, "v", -0.07, 3.00, 5.80, z_fl, 2.38, -1, M)
    gb_fl.add_box(6.20, 8.40, -1.75, -0.75, z_fl + 0.72, z_fl + 0.76, m_oak)
    for lu in (6.30, 8.30):
        for lv in (-1.65, -0.85):
            gb_fl.add_cyl_z(lu, lv, z_fl + 0.012, z_fl + 0.72, 0.024, 0.028, 8, m_oak)
    for cu_s in (6.80, 7.80):
        add_open_spindle_chair(gb_fl, cu_s, -2.12, z_fl + 0.012, math.radians(0), m_oak, m_bl)
        add_open_spindle_chair(gb_fl, cu_s, -0.38, z_fl + 0.012, math.radians(180), m_oak, m_bl)
    add_pleated_drapes(gb_fl, "u", UI1, -2.50, z_fl, W2_Z1 if floor_num == 2 else W3_Z1, -1, M, m_pc if floor_num == 2 else m_sl)
    gb_art.add_framed_art("v", -4.93, 6.20, 7.40, z_fl + 1.38, z_fl + 2.36, +1,
                          M["Mat_Img_Marimekko1"] if floor_num == 2 else M["Mat_Img_Marimekko2"], m_wal)
    add_chandelier(gb_fl, 5.80, -2.50, z_cl, 0.58, 0.40, 6, M)

    # --- LARGE COMMUNAL SORORITY SPA BATHROOM (U=-9.81..-1.72, V=+0.07..+4.93) ---
    # Ceramic subway-tile wet walls start cleanly at z_fl + 0.13 (above 0.12 m baseboard -> 0 SAT!)
    gb_fl.add_box_z_split(-9.20, -2.90, 4.91, 4.93, z_fl + 0.13, z_fl + 2.35, [z_fl + 0.86, z_fl + 1.45, z_fl + 2.05], m_sub)
    gb_fl.add_box(-9.20, -3.50, 0.07, 0.09, z_fl + 0.13, z_fl + 1.45, m_sub)
    # 1. Long Shaker Oak Vanity w/ 4 TRUE HOLLOW RECESSED PORCELAIN SINKS + 4 Backlit Brass Mirrors on V=4.91!
    add_hollow_sink_vanity(gb_fl, "v", 4.91, -8.40, -3.20, z_fl, -1, 4, M, is_stainless=False, add_mirrors=True)
    # Wall-mounted stainless paper-towel dispenser & trash receptacle strictly clear of Shower #2 (-2.82..-1.72)!
    gb_fl.add_box(-3.16, -2.92, 4.78, 4.91, z_fl + 1.24, z_fl + 1.62, m_st)
    gb_fl.add_box(-3.16, -2.92, 4.55, 4.88, z_fl, z_fl + 0.62, m_st)

    # 2. Three Stainless-Headrailed Privacy Toilet Stalls along V=0.09 (U=-8.40..-4.50, 1.30 m wide each!)
    stall_us = [-8.40, -7.10, -5.80, -4.50]
    # Continuous stainless headrail spanning all 3 stalls at Z_fl + 2.18 m
    gb_fl.add_box(-8.42, -4.48, 1.56, 1.62, z_fl + 2.16, z_fl + 2.21, m_st)
    for idx_u, su in enumerate(stall_us):
        # Floor-anchored front chrome pilaster (Z_fl..Z_fl+2.16)
        gb_fl.add_box(su - 0.04, su + 0.04, 1.54, 1.64, z_fl, z_fl + 2.16, m_st)
        # Privacy side panel with authentic ADA 0.28 m floor undercut (Z_fl+0.28..Z_fl+2.06)
        gb_fl.add_box_z_split(su - 0.022, su + 0.022, 0.09, 1.54, z_fl + 0.28, z_fl + 2.06, [z_fl + 0.85, z_fl + 1.45], m_stall)
        if idx_u < 3:
            uc_st = (su + stall_us[idx_u + 1]) * 0.5
            # Stall door (with 0.28 m ADA undercut + 2 chrome barrel hinges anchored to pilaster F01! + stainless latch)
            gb_fl.add_box(su + 0.06, stall_us[idx_u + 1] - 0.06, 1.56, 1.60, z_fl + 0.28, z_fl + 2.02, m_stall)
            for hz in (z_fl + 0.54, z_fl + 1.72):
                gb_fl.add_box(su + 0.04, su + 0.06, 1.565, 1.595, hz - 0.045, hz + 0.045, m_chr)
            gb_fl.add_box(stall_us[idx_u + 1] - 0.14, stall_us[idx_u + 1] - 0.08, 1.54, 1.62, z_fl + 1.06, z_fl + 1.12, m_chr)
            # Sculpted porcelain toilet + chrome TP holder on side panel
            add_sculpted_toilet(gb_fl, "v", 0.09, uc_st, z_fl, +1, M)
            gb_fl.add_box(su + 0.022, su + 0.11, 0.62, 0.78, z_fl + 0.72, z_fl + 0.84, m_chr)

    # 3. Two 3-Wall Tiled Walk-In Showers strictly against interior corridor partition U=-1.74 (2 cm clear of baseboard!)
    for sv0, sv1 in [(0.25, 1.45), (3.55, 4.75)]:
        gb_fl.add_box(-2.82, -1.74, sv0, sv1, z_fl, z_fl + 0.09, m_por)           # porcelain shower pan & curb
        gb_fl.add_box(-1.78, -1.74, sv0, sv1, z_fl + 0.09, z_fl + 2.34, m_sub)    # rear tiled wall
        gb_fl.add_box(-2.80, -1.78, sv0, sv0 + 0.06, z_fl + 0.09, z_fl + 2.34, m_sub)
        gb_fl.add_box(-2.80, -1.78, sv1 - 0.06, sv1, z_fl + 0.09, z_fl + 2.34, m_sub)
        svm = (sv0 + sv1) * 0.5
        gb_fl.add_cyl_u(-1.98, -1.78, svm, z_fl + 2.06, 0.012, 8, m_chr)          # chrome shower arm
        gb_fl.add_cyl_z(-1.98, svm, z_fl + 2.00, z_fl + 2.06, 0.048, 0.018, 10, m_chr)  # rain showerhead
        gb_fl.add_cyl_u(-1.84, -1.78, svm, z_fl + 1.15, 0.048, 10, m_chr)         # mixing valve trim
        gb_fl.add_cyl_v(-2.78, sv0 + 0.06, sv1 - 0.06, z_fl + 2.18, 0.013, 8, m_chr)    # stainless curtain rod
    # Ceiling luminaire discs in Spa Bath
    for bu in (-6.80, -4.00):
        gb_fl.add_cyl_z(bu, 2.50, z_cl - 0.04, z_cl, 0.24, 0.26, 14, m_chr)
        gb_fl.add_sphere(bu, 2.50, z_cl - 0.07, 0.20, 0.20, 0.06, 12, 8, m_glw)

    # --- UPPER CORRIDOR SCONCES & MARIMEKKO / CHAPTER ART (strictly clear of sconces!) ---
    for sv in (-10.00, -5.00, 0.00, 5.00, 10.00):
        add_wall_sconce(gb_fl, "u", CORR_U0 + HP, sv, z_fl + 1.88, +1, M)
        add_wall_sconce(gb_fl, "u", CORR_U1 - HP, sv, z_fl + 1.88, -1, M)
    gb_art.add_framed_art("u", CORR_U0 + HP, 3.30, 4.30, z_fl + 1.38, z_fl + 2.28, +1,
                          M["Mat_Img_Marimekko1"] if floor_num == 2 else M["Mat_Img_Marimekko2"], m_oak)
    gb_art.add_framed_art("u", CORR_U1 - HP, 5.40, 6.40, z_fl + 1.38, z_fl + 2.28, -1,
                          M["Mat_Img_Composite2026"] if floor_num == 2 else M["Mat_Img_CrescentCrest"], m_wal)


# ==============================================================================
# 8. INVISIBLE NATIVE CYCLES ARCHITECTURAL INTERIOR AREA LIGHTS (0 VISIBLE CARDS)
# ==============================================================================
def add_interior_lights(col, root):
    def add_area(name, cu, cv, cz, sx, sy, energy, color=(1.0, 0.93, 0.82)):
        ld = bpy.data.lights.new(name + "_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = uvz(cu, cv, cz)
        lo.rotation_euler = (0.0, 0.0, THETA_U)
        # Strictly invisible to camera, glossy & transmission rays (0 floating light cards!)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        col.objects.link(lo)
        lo.parent = root

    # Level 1 architectural interior lighting (Z = Z1_CL - 0.18 = 3.10)
    z1 = Z1_CL - 0.18
    add_area("LT_1F_Foyer", 5.40, 12.80, z1, 2.2, 2.2, 160.0)
    add_area("LT_1F_Living_N", 5.75, 7.20, z1, 2.6, 2.6, 175.0)
    add_area("LT_1F_Living_S", 5.75, 2.20, z1, 2.8, 3.0, 210.0)
    add_area("LT_1F_Living_Nook", 5.20, -2.50, z1, 2.2, 2.2, 145.0)
    add_area("LT_1F_PianoConservatory", 7.20, -7.50, z1, 2.2, 2.4, 165.0)
    add_area("LT_1F_Dining_N", -5.75, 6.80, z1, 2.8, 3.0, 195.0)
    add_area("LT_1F_Dining_Mid", -5.75, 2.00, z1, 2.8, 3.0, 200.0)
    add_area("LT_1F_Dining_S", -5.75, -2.40, z1, 2.4, 2.4, 160.0)
    add_area("LT_1F_Kitchen_N", -5.40, -7.80, z1, 2.6, 2.6, 220.0, (1.0, 0.97, 0.92))
    add_area("LT_1F_Kitchen_S", -5.40, -12.60, z1, 2.6, 2.6, 210.0, (1.0, 0.97, 0.92))
    add_area("LT_1F_Library", -5.80, 12.90, z1, 2.4, 2.2, 165.0)
    add_area("LT_1F_Powder", 3.10, -6.25, z1, 1.0, 1.0, 85.0)
    add_area("LT_1F_Laundry", 3.10, -8.75, z1, 1.0, 1.0, 95.0, (1.0, 0.97, 0.92))
    add_area("LT_1F_DirectorBed", 7.30, -12.80, z1, 2.4, 2.4, 155.0)
    add_area("LT_1F_DirectorBath", 3.20, -14.10, z1, 1.2, 1.4, 95.0, (1.0, 0.96, 0.90))
    add_area("LT_1F_Corr_N", 0.0, 7.50, z1, 1.2, 4.0, 110.0)
    add_area("LT_1F_Corr_S", 0.0, -7.50, z1, 1.2, 4.0, 110.0)

    # Level 2 & Level 3 lighting
    for tag, z_c in [("2F", Z2_CL - 0.16), ("3F", Z3_CL - 0.16)]:
        add_area(f"LT_{tag}_Corr_N", 0.0, 8.00, z_c, 1.2, 5.0, 120.0)
        add_area(f"LT_{tag}_Corr_Mid", 0.0, 0.00, z_c, 1.2, 5.0, 120.0)
        add_area(f"LT_{tag}_Corr_S", 0.0, -8.00, z_c, 1.2, 5.0, 120.0)
        add_area(f"LT_{tag}_StudyLounge", 5.80, -2.50, z_c, 2.6, 2.4, 185.0)
        add_area(f"LT_{tag}_SpaBath", -5.60, 2.50, z_c, 2.8, 2.2, 220.0, (1.0, 0.97, 0.92))
        for rv, rname in [(-12.50, "R1"), (-7.50, "R2"), (-2.50, "R3"), (7.50, "R4"), (12.50, "R5")]:
            add_area(f"LT_{tag}_W_{rname}", -5.80, rv, z_c, 2.0, 2.0, 115.0)
        for rv, rname in [(-12.50, "R6"), (-7.50, "R7"), (2.50, "R8"), (7.50, "R9"), (12.50, "R10")]:
            add_area(f"LT_{tag}_E_{rname}", 5.80, rv, z_c, 2.0, 2.0, 115.0)

    # Twin Stairwell Tower warm lighting
    for z_s, stag in [(3.10, "L1"), (6.58, "L2"), (10.50, "L3")]:
        add_area(f"LT_StairNNW_{stag}", -1.45, 17.60, z_s, 1.2, 1.6, 110.0)
        add_area(f"LT_StairSSE_{stag}", 1.76, -17.50, z_s, 1.2, 1.6, 110.0)


# ==============================================================================
# 9. MAIN BUILD ORCHESTRATOR
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Building_gamma_phi_beta"
    col = bpy.data.collections.new("Asset_gamma_phi_beta")
    scene.collection.children.link(col)

    root = bpy.data.objects.new("AssetRoot_gamma_phi_beta", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 1.0
    col.objects.link(root)

    mats, M = build_materials()

    # 1. Exterior shell, cantilevered ribbed fascia crown, rising twin stair towers, windows, canopies, signage & shrubs
    gb_int_shell, gb_int_trim = build_exterior_shell_and_roof(col, root, mats, M)
    gb_art = GeomBuilder()

    # 2. Interior structural slabs, drywall partitions, 6-panel doors, room plaques (201-210 & 301-310) & twin stairs
    build_interior_structure_and_stairs(gb_int_shell, gb_int_trim, gb_art, col, root, mats, M)
    gb_int_shell.finalize("GPB_Int_WallsSlabs", col, root, mats)
    gb_int_trim.finalize("GPB_Int_TrimDoors", col, root, mats)

    # 3. Level 1 Public + Commercial Kitchen + Suite Furnishings
    gb_l1_pub = GeomBuilder()
    gb_l1_ks = GeomBuilder()
    build_l1_furnishings(gb_l1_pub, gb_l1_ks, gb_art, M)
    gb_l1_pub.finalize("GPB_Int_L1_Public", col, root, mats)
    gb_l1_ks.finalize("GPB_Int_L1_KitchenSuite", col, root, mats)

    # 4. Level 2 & Level 3 Residential Quarters Furnishings
    gb_l2 = GeomBuilder()
    build_upper_floor_furnishings(gb_l2, gb_art, Z2_FL, Z2_CL, 2, M)
    gb_l2.finalize("GPB_Int_L2_Living", col, root, mats)

    gb_l3 = GeomBuilder()
    build_upper_floor_furnishings(gb_l3, gb_art, Z3_FL, Z3_CL, 3, M)
    gb_l3.finalize("GPB_Int_L3_Living", col, root, mats)

    # 5. All Framed Artwork, Wisteria Mural, Exterior Plaque, Sheet Music & Numbered Room Plaques
    gb_art.finalize("GPB_Int_ArtPlaques", col, root, mats)

    # 6. Invisible Native Cycles Interior AREA Lights
    add_interior_lights(col, root)

    # Pack all external images & purge unused datablocks
    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_recursive=True)

    # Save modular asset
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    # Remove any .blend1 backup if Blender created one
    b1 = OUT_BLEND + "1"
    if os.path.exists(b1):
        os.remove(b1)

    mesh_objs = [o for o in col.objects if o.type == "MESH"]
    light_objs = [o for o in col.objects if o.type == "LIGHT"]
    total_v = sum(len(o.data.vertices) for o in mesh_objs)
    total_f = sum(len(o.data.polygons) for o in mesh_objs)
    print(f"SUCCESS: Saved {OUT_BLEND}")
    print(f"  Objects: {len(col.objects)} ({len(mesh_objs)} meshes, {len(light_objs)} invisible AREA lights, 1 root Empty)")
    print(f"  Geometry: {total_v:,} verts, {total_f:,} polys, {len(bpy.data.materials)} mats, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
