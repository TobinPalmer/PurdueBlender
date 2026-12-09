"""Shared geometry, coordinate, material, and furniture helpers for DMNT second pass."""
import math
import pathlib
import bpy
import bmesh
from mathutils import Vector

# Exact principal axis rotation aligning all 14 Purdue GIS FID 211 vertices to orthogonal (u, v)
THETA_RAD = -0.020862  # -1.1953 deg
CT = math.cos(THETA_RAD)
ST = math.sin(THETA_RAD)

GAP = 0.004  # 4 mm strict clearance to guarantee 0/0 SAT overlaps

# Exact GIS FID 211 (u, v) architectural grid lines (meters, local asset frame)
U_W_EXT   = -15.781
U_W_REAR  = -10.994
U_BAY_W   =  -9.788
U_BAY_E   =   2.944
U_EN_W    =   4.677
U_E_MAIN  =  14.683
U_E_BUMP  =  16.153

V_ADMIN_S = -15.751
V_BAY_S   = -12.519
V_WEST_S  = -11.548
V_BUMP_N  =  -6.221
V_WEST_N  =   1.537
V_BAY_N   =   9.177
V_EN_N    =  16.984

# 2018 Indiana 3DEP LiDAR NDHM surveyed roof heights (m)
Z_HALL_TOP  = 4.80
Z_HALL_CEIL = 4.30
Z_EN_TOP    = 3.90
Z_EN_CEIL   = 3.40
Z_WEST_TOP  = 3.70
Z_WEST_CEIL = 3.20
Z_ADM_TOP   = 3.30
Z_ADM_CEIL  = 2.84

# 3 Equal Drive-Through Apparatus Bays (3.60 m W x 3.65 m H each)
BAY_SPANS = [
    (-9.28, -5.68),  # Bay 1 (West): Engine 11
    (-5.28, -1.68),  # Bay 2 (Center): Truck 11
    (-1.28,  2.32),  # Bay 3 (East): Medic 11
]
BAY_CENTERS = [(a + b) * 0.5 for a, b in BAY_SPANS]
BAY_DOOR_H = 3.65

REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
TEX_DIR = REPO_ROOT / "audit" / "massing_purdue_fire_department_520430b" / "second_pass" / "textures"


def uvz(u: float, v: float, z: float) -> Vector:
    """Transform orthogonal building (u, v, z) into exact GIS-aligned local (x, y, z)."""
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


class MeshBuilder:
    """Zero-overlap procedural bmesh builder in (u, v, z) coordinates."""

    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self._mat_map = {}

    def mat_idx(self, mat) -> int:
        if mat.name not in self._mat_map:
            self._mat_map[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self._mat_map[mat.name]

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=1.0):
        """Axis-aligned box in (u, v, z) with world-scaled box UVs."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.mat_idx(mat)
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces_spec = [
            ((0, 3, 2, 1), [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]),  # -Z
            ((4, 5, 6, 7), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]),  # +Z
            ((0, 1, 5, 4), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]),  # -V (South)
            ((2, 3, 7, 6), [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]),  # +V (North)
            ((3, 0, 4, 7), [(v1, z0), (v0, z0), (v0, z1), (v1, z1)]),  # -U (West)
            ((1, 2, 6, 5), [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]),  # +U (East)
        ]
        for idxs, uvs in faces_spec:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, (su, sv) in zip(f.loops, uvs):
                loop[self.uv_layer].uv = (su * uv_scale, sv * uv_scale)

    def add_rot_box(self, cu, cv, cz, du, dv, dz, yaw_deg, mat, uv_scale=1.0):
        """Box centered at (cu, cv, cz) rotated in the (u, v) plane by yaw_deg."""
        mi = self.mat_idx(mat)
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = du * 0.5, dv * 0.5, dz * 0.5
        corners = [
            (-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
            (-hu, -hv,  hz), (hu, -hv,  hz), (hu, hv,  hz), (-hu, hv,  hz),
        ]
        vs = []
        for lu, lv, lz in corners:
            gu = cu + lu * ca - lv * sa
            gv = cv + lu * sa + lv * ca
            vs.append(self.bm.verts.new(uvz(gu, gv, cz + lz)))
        for idxs in [
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
            (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (uv_scale, 0), (uv_scale, uv_scale), (0, uv_scale)]):
                loop[self.uv_layer].uv = uv

    def add_quad_uv(self, p0, p1, p2, p3, mat, uvs=None):
        """Single oriented quad in (u, v, z) with explicit UV mapping (0..1 default)."""
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uvs is None:
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def add_cyl_z(self, cu, cv, z0, z1, r, mat, segs=16, r_top=None):
        """Vertical cylinder (or frustum) in (u, v, z)."""
        if r_top is None:
            r_top = r
        mi = self.mat_idx(mat)
        bot = [self.bm.verts.new(uvz(cu + r * math.cos(2 * math.pi * i / segs),
                                     cv + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new(uvz(cu + r_top * math.cos(2 * math.pi * i / segs),
                                     cv + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = True
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

    def add_cyl_u(self, u0, u1, cv, cz, r, mat, segs=18):
        """Horizontal cylinder along U axis (ideal for vehicle wheels, hoses, axles)."""
        mi = self.mat_idx(mat)
        left = [self.bm.verts.new(uvz(u0, cv + r * math.cos(2 * math.pi * i / segs),
                                      cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        right = [self.bm.verts.new(uvz(u1, cv + r * math.cos(2 * math.pi * i / segs),
                                       cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([left[i], right[i], right[j], left[j]])
            f.material_index = mi
            f.smooth = True
        fl = self.bm.faces.new(list(reversed(left)))
        fl.material_index = mi
        fr = self.bm.faces.new(right)
        fr.material_index = mi

    def add_cyl_v(self, cu, v0, v1, cz, r, mat, segs=16):
        """Horizontal cylinder along V axis."""
        mi = self.mat_idx(mat)
        s0 = [self.bm.verts.new(uvz(cu + r * math.cos(2 * math.pi * i / segs), v0,
                                    cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        s1 = [self.bm.verts.new(uvz(cu + r * math.cos(2 * math.pi * i / segs), v1,
                                    cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([s0[i], s0[j], s1[j], s1[i]])
            f.material_index = mi
            f.smooth = True
        f0 = self.bm.faces.new(list(reversed(s0)))
        f0.material_index = mi
        f1 = self.bm.faces.new(s1)
        f1.material_index = mi

    def add_bevel_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.025):
        """Clean plush/beveled box via stepped top+side profile (zero overlap)."""
        b = min(bevel, (u1 - u0) * 0.25, (v1 - v0) * 0.25, (z1 - z0) * 0.25)
        mi = self.mat_idx(mat)
        # 8 outer mid vertices + 4 inset bottom + 4 inset top -> smooth plush cushion
        rings = [
            (z0, b),
            (z0 + b, 0.0),
            (z1 - b, 0.0),
            (z1, b),
        ]
        rverts = []
        for zr, ins in rings:
            rverts.append([
                self.bm.verts.new(uvz(u0 + ins, v0 + ins, zr)),
                self.bm.verts.new(uvz(u1 - ins, v0 + ins, zr)),
                self.bm.verts.new(uvz(u1 - ins, v1 - ins, zr)),
                self.bm.verts.new(uvz(u0 + ins, v1 - ins, zr)),
            ])
        for k in range(3):
            a, c = rverts[k], rverts[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([a[i], a[j], c[j], c[i]])
                f.material_index = mi
                f.smooth = True
        fb = self.bm.faces.new(list(reversed(rverts[0])))
        fb.material_index = mi
        ft = self.bm.faces.new(rverts[3])
        ft.material_index = mi

    def finish(self, coll, root_obj):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root_obj
        return obj


def add_wall_u(mb: MeshBuilder, v0: float, v1: float, u0: float, u1: float,
               z0: float, z1: float, mat, openings=None, uv_scale=0.5, gap=0.0005):
    """Build a solid wall along U with exact punched openings [(ou0, ou1, oz0, oz1), ...] and seamless micro-gap."""
    ops = sorted(openings or [], key=lambda o: o[0])
    cur = u0
    for ou0, ou1, oz0, oz1 in ops:
        ou0 = max(u0, ou0)
        ou1 = min(u1, ou1)
        if ou0 > cur + gap * 2:
            mb.add_box(cur, ou0 - gap, v0, v1, z0, z1, mat, uv_scale)
        if oz0 > z0 + gap * 2:
            mb.add_box(ou0, ou1, v0, v1, z0, oz0 - gap, mat, uv_scale)
        if z1 > oz1 + gap * 2:
            mb.add_box(ou0, ou1, v0, v1, oz1 + gap, z1, mat, uv_scale)
        cur = ou1 + gap
    if u1 > cur + gap:
        mb.add_box(cur, u1, v0, v1, z0, z1, mat, uv_scale)


def add_wall_v(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float,
               z0: float, z1: float, mat, openings=None, uv_scale=0.5, gap=0.0005):
    """Build a solid wall along V with exact punched openings [(ov0, ov1, oz0, oz1), ...] and seamless micro-gap."""
    ops = sorted(openings or [], key=lambda o: o[0])
    cur = v0
    for ov0, ov1, oz0, oz1 in ops:
        ov0 = max(v0, ov0)
        ov1 = min(v1, ov1)
        if ov0 > cur + gap * 2:
            mb.add_box(u0, u1, cur, ov0 - gap, z0, z1, mat, uv_scale)
        if oz0 > z0 + gap * 2:
            mb.add_box(u0, u1, ov0, ov1, z0, oz0 - gap, mat, uv_scale)
        if z1 > oz1 + gap * 2:
            mb.add_box(u0, u1, ov0, ov1, oz1 + gap, z1, mat, uv_scale)
        cur = ov1 + gap
    if v1 > cur + gap:
        mb.add_box(u0, u1, cur, v1, z0, z1, mat, uv_scale)


def add_window_u(mb_frame: MeshBuilder, mb_glass: MeshBuilder,
                 u0, u1, v_ext, v_int, z0, z1, facing_south: bool,
                 mat_frame, mat_sill, mat_glass, mullions=1, add_sill=True):
    """Add crisp bronze window frame + concrete sill + single-sheet outward-normal glass along U."""
    ft = 0.042
    vm0, vm1 = min(v_ext, v_int), max(v_ext, v_int)
    vc = (vm0 + vm1) * 0.5
    # Frame perimeter strictly inside opening with GAP
    mb_frame.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z0 + GAP, z0 + ft, mat_frame)
    mb_frame.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z1 - ft, z1 - GAP, mat_frame)
    mb_frame.add_box(u0 + GAP, u0 + ft, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
    mb_frame.add_box(u1 - ft, u1 - GAP, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
    # Exterior sill projecting outward
    if add_sill:
        if facing_south:
            mb_frame.add_box(u0 - 0.03, u1 + 0.03, vm0 - 0.045, vm0 - GAP, z0 - 0.055, z0 - GAP, mat_sill)
        else:
            mb_frame.add_box(u0 - 0.03, u1 + 0.03, vm1 + GAP, vm1 + 0.045, z0 - 0.055, z0 - GAP, mat_sill)
    # Optional vertical mullions + single-sheet outward glass panes
    panes = max(1, mullions)
    inner_u0, inner_u1 = u0 + ft + GAP, u1 - ft - GAP
    span = (inner_u1 - inner_u0) / panes
    mw = 0.032
    for i in range(panes):
        pu0 = inner_u0 + i * span + (mw * 0.5 + GAP if i > 0 else 0.0)
        pu1 = inner_u0 + (i + 1) * span - (mw * 0.5 + GAP if i < panes - 1 else 0.0)
        if i > 0:
            mu = inner_u0 + i * span
            mb_frame.add_box(mu - mw * 0.5, mu + mw * 0.5, vm0 + 0.01, vm1 - 0.01, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
        gz0, gz1 = z0 + ft + GAP, z1 - ft - GAP
        if facing_south:
            # Outward normal = -V
            mb_glass.add_quad_uv((pu0, vc, gz0), (pu1, vc, gz0), (pu1, vc, gz1), (pu0, vc, gz1), mat_glass)
        else:
            # Outward normal = +V
            mb_glass.add_quad_uv((pu1, vc, gz0), (pu0, vc, gz0), (pu0, vc, gz1), (pu1, vc, gz1), mat_glass)


def add_window_v(mb_frame: MeshBuilder, mb_glass: MeshBuilder,
                 v0, v1, u_ext, u_int, z0, z1, facing_east: bool,
                 mat_frame, mat_sill, mat_glass, mullions=1, add_sill=True):
    """Add crisp bronze window frame + concrete sill + single-sheet outward-normal glass along V."""
    ft = 0.042
    um0, um1 = min(u_ext, u_int), max(u_ext, u_int)
    uc = (um0 + um1) * 0.5
    mb_frame.add_box(um0, um1, v0 + GAP, v1 - GAP, z0 + GAP, z0 + ft, mat_frame)
    mb_frame.add_box(um0, um1, v0 + GAP, v1 - GAP, z1 - ft, z1 - GAP, mat_frame)
    mb_frame.add_box(um0, um1, v0 + GAP, v0 + ft, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
    mb_frame.add_box(um0, um1, v1 - ft, v1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
    if add_sill:
        if facing_east:
            mb_frame.add_box(um1 + GAP, um1 + 0.045, v0 - 0.03, v1 + 0.03, z0 - 0.055, z0 - GAP, mat_sill)
        else:
            mb_frame.add_box(um0 - 0.045, um0 - GAP, v0 - 0.03, v1 + 0.03, z0 - 0.055, z0 - GAP, mat_sill)
    panes = max(1, mullions)
    inner_v0, inner_v1 = v0 + ft + GAP, v1 - ft - GAP
    span = (inner_v1 - inner_v0) / panes
    mw = 0.032
    for i in range(panes):
        pv0 = inner_v0 + i * span + (mw * 0.5 + GAP if i > 0 else 0.0)
        pv1 = inner_v0 + (i + 1) * span - (mw * 0.5 + GAP if i < panes - 1 else 0.0)
        if i > 0:
            mv = inner_v0 + i * span
            mb_frame.add_box(um0 + 0.01, um1 - 0.01, mv - mw * 0.5, mv + mw * 0.5, z0 + ft + GAP, z1 - ft - GAP, mat_frame)
        gz0, gz1 = z0 + ft + GAP, z1 - ft - GAP
        if facing_east:
            # Outward normal = +U
            mb_glass.add_quad_uv((uc, pv0, gz0), (uc, pv1, gz0), (uc, pv1, gz1), (uc, pv0, gz1), mat_glass)
        else:
            # Outward normal = -U
            mb_glass.add_quad_uv((uc, pv1, gz0), (uc, pv0, gz0), (uc, pv0, gz1), (uc, pv1, gz1), mat_glass)


def add_shrub_cluster(mb: MeshBuilder, cu, cv, z0, radius, height, mat_leaf_a, mat_leaf_b, mat_stem, seed=1):
    """Lush dense multi-frond fine-leaved evergreen/barberry hedge cluster (strict 0/0 SAT, zero bare sticks!)."""
    # Hidden low woody root stems strictly near base
    for k in range(4):
        ang = k * (math.pi * 0.5) + seed * 0.4
        mb.add_cyl_z(cu + radius * 0.25 * math.cos(ang), cv + radius * 0.25 * math.sin(ang),
                     z0 + GAP, z0 + height * 0.28, 0.016, mat_stem, segs=5)
    # 4 concentric rings x 5 stacked height tiers of dense outward-fanned leaf tufts (no bare gaps!)
    for r_idx in range(4):
        frac_r = 0.14 + 0.27 * r_idx
        ring_r = radius * frac_r
        n_sprigs = 5 + r_idx * 4
        # Dome envelope: taller in center, softly rounded at outer rim
        dome_h = height * (1.02 - 0.16 * (r_idx * r_idx / 9.0))
        for k in range(n_sprigs):
            ang = (2 * math.pi * k / n_sprigs) + r_idx * 0.48 + seed * 0.37
            su = cu + ring_r * math.cos(ang)
            sv = cv + ring_r * math.sin(ang)
            sh = dome_h * (0.92 + 0.10 * math.sin(k * 2.3 + seed))
            for tier in range(5):
                tz = z0 + 0.08 + (sh - 0.10) * (tier / 4.4)
                ls = 0.11 + 0.025 * (1.0 - tier * 0.14)
                mat_l = mat_leaf_a if (k + tier + r_idx) % 2 == 0 else mat_leaf_b
                # 4 fanned leaf blades per tier at varied pitch angles -> lush full evergreen volume!
                for l_idx in range(4):
                    la = ang + l_idx * (math.pi * 0.5) + tier * 0.38
                    ca, sa = math.cos(la), math.sin(la)
                    pu, pv = -sa, ca
                    r_in = 0.014
                    pitch = 0.45 + 0.18 * (tier / 4.0)
                    p_base = (su + r_in * ca, sv + r_in * sa, tz)
                    p_tip  = (su + (r_in + ls * 1.45) * ca, sv + (r_in + ls * 1.45) * sa, tz + ls * pitch)
                    p_l    = (su + (r_in + ls * 0.72) * ca + ls * 0.52 * pu,
                              sv + (r_in + ls * 0.72) * sa + ls * 0.52 * pv, tz + ls * (pitch * 0.65))
                    p_r    = (su + (r_in + ls * 0.72) * ca - ls * 0.52 * pu,
                              sv + (r_in + ls * 0.72) * sa - ls * 0.52 * pv, tz + ls * (pitch * 0.45))
                    mb.add_quad_uv(p_base, p_l, p_tip, p_r, mat_l)


def add_indoor_plant(mb: MeshBuilder, cu, cv, z0, mat_pot, mat_soil, mat_stem, mat_leaf, scale=1.0):
    """Organic multi-branch potted indoor ficus plant w/ natural asymmetric canopy foliage (0/0 SAT)."""
    pr = 0.19 * scale
    ph = 0.36 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + ph, pr * 0.76, mat_pot, segs=16, r_top=pr)
    mb.add_cyl_z(cu, cv, z0 + ph + GAP, z0 + ph + 0.015, pr * 0.88, mat_soil, segs=14)
    # Grounded multi-stem potted ficus trunk cluster rising cleanly from soil (0 floating sticks, 0/0 SAT!)
    mb.add_cyl_z(cu, cv, z0 + ph + 0.02, z0 + ph + 0.86 * scale, 0.020 * scale, mat_stem, segs=8, r_top=0.008 * scale)
    branch_specs = [
        (0.055, 0.030, 0.02, 0.72, 0.0),
        (-0.050, 0.040, 0.02, 0.80, 1.7),
        (0.025, -0.055, 0.02, 0.68, 3.2),
        (-0.040, -0.035, 0.02, 0.88, 4.9),
    ]
    for b_idx, (du, dv, zb, zt, ph0) in enumerate(branch_specs):
        bu, bv = cu + du * scale, cv + dv * scale
        mb.add_cyl_z(bu, bv, z0 + ph + zb * scale, z0 + ph + zt * scale, 0.011 * scale, mat_stem, segs=6, r_top=0.005 * scale)
        # 18 natural drooping organic leaf sprays around upper half of each grounded stem (72 leaves total!)
        for k in range(18):
            frac = k / 17.0
            la = ph0 + k * 2.39996  # golden-angle phyllotaxis -> zero geometric ring banding!
            lc, ls = math.cos(la), math.sin(la)
            pu, pv = -ls, lc
            lz = z0 + ph + (0.28 + (zt - 0.24) * frac) * scale
            L = (0.14 + 0.06 * math.sin(k * 1.9 + b_idx)) * scale
            W = (0.052 + 0.016 * math.cos(k * 1.3)) * scale
            r0 = (0.014 + 0.024 * (1.0 - frac * 0.4)) * scale
            lift = (0.045 - 0.035 * frac + 0.02 * math.sin(k * 2.7)) * scale
            droop = -0.034 * scale
            p0 = (bu + r0 * lc, bv + r0 * ls, lz)
            p1 = (bu + (r0 + L * 0.48) * lc + W * pu, bv + (r0 + L * 0.48) * ls + W * pv, lz + lift)
            p2 = (bu + (r0 + L) * lc, bv + (r0 + L) * ls, lz + lift + droop)
            p3 = (bu + (r0 + L * 0.48) * lc - W * pu, bv + (r0 + L * 0.48) * ls - W * pv, lz + lift * 0.85)
            mb.add_quad_uv(p0, p1, p2, p3, mat_leaf)


def add_swivel_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_frame):
    """5-star wheeled executive/dispatch ergonomic swivel chair w/ smooth curved backrest shell (0/0 SAT!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)

    def loc(lu, lv, lz):
        return uvz(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)

    # 5-star chrome rolling caster base + center gas-lift column (disjoint Z -> 0/0 SAT!)
    mb.add_cyl_z(cu, cv, z0 + 0.084, z0 + 0.425, 0.026, mat_frame, segs=12)
    for k in range(5):
        ang = math.radians(yaw_deg + k * 72.0)
        rc, rs = math.cos(ang), math.sin(ang)
        # Spoke arm & wheel caster strictly clear of column & floor
        mb.add_rot_box(cu + 0.145 * rc, cv + 0.145 * rs, z0 + 0.068, 0.21, 0.028, 0.024, yaw_deg + k * 72.0, mat_frame)
        mb.add_cyl_z(cu + 0.24 * rc, cv + 0.24 * rs, z0 + 0.005, z0 + 0.052, 0.022, mat_seat, segs=8)
    # Contoured seat cushion
    su = cu + (-0.01) * (-sa)
    sv = cv + (0.01) * ca
    mb.add_rot_box(su, sv, z0 + 0.455, 0.46, 0.42, 0.052, yaw_deg, mat_seat)
    # Two chrome armrest loops
    for sx in (-0.25, 0.25):
        au = cu + sx * ca
        av = cv + sx * sa
        mb.add_cyl_z(au, av, z0 + 0.485, z0 + 0.64, 0.012, mat_frame, segs=8)
        mb.add_rot_box(au, av, z0 + 0.655, 0.042, 0.26, 0.024, yaw_deg, mat_seat)
    # Rear spine post + smooth 8-segment curved ergonomic backrest shell
    gx = cu - (-0.215) * sa
    gy = cv + (-0.215) * ca
    mb.add_cyl_z(gx, gy, z0 + 0.485, z0 + 0.585, 0.018, mat_frame, segs=10)
    mi = mb.mat_idx(mat_seat)
    n_seg = 8
    z_lo, z_hi, thick = 0.59, 0.90, 0.030
    front_lo, front_hi, back_lo, back_hi = [], [], [], []
    for i in range(n_seg + 1):
        t = -1.0 + 2.0 * (i / n_seg)
        lu = t * 0.23
        lv = -0.22 + 0.068 * (t * t)
        front_lo.append(mb.bm.verts.new(loc(lu, lv + thick * 0.5, z_lo)))
        front_hi.append(mb.bm.verts.new(loc(lu, lv + thick * 0.5, z_hi)))
        back_lo.append(mb.bm.verts.new(loc(lu, lv - thick * 0.5, z_lo)))
        back_hi.append(mb.bm.verts.new(loc(lu, lv - thick * 0.5, z_hi)))
    for i in range(n_seg):
        for quad in [
            (front_lo[i], front_lo[i + 1], front_hi[i + 1], front_hi[i]),
            (back_lo[i + 1], back_lo[i], back_hi[i], back_hi[i + 1]),
            (front_hi[i], front_hi[i + 1], back_hi[i + 1], back_hi[i]),
            (back_lo[i], back_lo[i + 1], front_lo[i + 1], front_lo[i]),
        ]:
            f = mb.bm.faces.new(quad); f.material_index = mi; f.smooth = True
    for end_q in [
        (back_lo[0], front_lo[0], front_hi[0], back_hi[0]),
        (front_lo[-1], back_lo[-1], back_hi[-1], front_hi[-1]),
    ]:
        f = mb.bm.faces.new(end_q); f.material_index = mi


def add_ceiling_troffer(mb: MeshBuilder, cu, cv, z_ceil, du, dv, mats):
    """Recessed brushed-aluminum ceiling LED troffer panel flush below acoustic ceiling (0/0 SAT!)."""
    mb.add_box(cu - du * 0.5, cu + du * 0.5, cv - dv * 0.5, cv + dv * 0.5, z_ceil - 0.022, z_ceil - GAP, mats["stainless"])
    mb.add_box(cu - du * 0.45, cu + du * 0.45, cv - dv * 0.45, cv + dv * 0.45, z_ceil - 0.028, z_ceil - 0.023, mats["led_fixture"])


def add_curved_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_frame):
    """Smooth continuous 8-segment curved ergonomic chair shell w/ tubular chrome legs (strict 0/0 SAT!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)

    def loc(lu, lv, lz):
        return uvz(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)

    # 4 sleek chrome tubular legs strictly below seat
    for lu in (-0.18, 0.18):
        for lv in (-0.16, 0.16):
            gx = cu + lu * ca - lv * sa
            gy = cv + lu * sa + lv * ca
            mb.add_cyl_z(gx, gy, z0 + GAP, z0 + 0.43, 0.015, mat_frame, segs=8)
    # Contoured beveled seat cushion
    su = cu + (-0.01) * (-sa)
    sv = cv + (0.01) * ca
    mb.add_rot_box(su, sv, z0 + 0.46, 0.44, 0.40, 0.046, yaw_deg, mat_seat)
    # Two clean chrome backrest support uprights strictly behind seat & below shell
    for lu in (-0.13, 0.13):
        gx = cu + lu * ca - (-0.215) * sa
        gy = cv + lu * sa + (-0.215) * ca
        mb.add_cyl_z(gx, gy, z0 + 0.49, z0 + 0.585, 0.013, mat_frame, segs=8)
    # Single continuous smooth 8-segment curved ergonomic backrest shell (ZERO gaps between segments!)
    mi = mb.mat_idx(mat_seat)
    n_seg = 8
    z_lo, z_hi = 0.59, 0.85
    thick = 0.028
    front_lo, front_hi, back_lo, back_hi = [], [], [], []
    for i in range(n_seg + 1):
        t = -1.0 + 2.0 * (i / n_seg)  # -1..+1 across width
        lu = t * 0.22
        lv = -0.22 + 0.065 * (t * t)  # smooth wrap-around lumbar curve!
        # Outward normal of curve points roughly -lv
        front_lo.append(mb.bm.verts.new(loc(lu, lv + thick * 0.5, z_lo)))
        front_hi.append(mb.bm.verts.new(loc(lu, lv + thick * 0.5, z_hi)))
        back_lo.append(mb.bm.verts.new(loc(lu, lv - thick * 0.5, z_lo)))
        back_hi.append(mb.bm.verts.new(loc(lu, lv - thick * 0.5, z_hi)))
    for i in range(n_seg):
        for quad in [
            (front_lo[i], front_lo[i + 1], front_hi[i + 1], front_hi[i]),
            (back_lo[i + 1], back_lo[i], back_hi[i], back_hi[i + 1]),
            (front_hi[i], front_hi[i + 1], back_hi[i + 1], back_hi[i]),
            (back_lo[i], back_lo[i + 1], front_lo[i + 1], front_lo[i]),
        ]:
            f = mb.bm.faces.new(quad)
            f.material_index = mi
            f.smooth = True
    for end_q in [
        (back_lo[0], front_lo[0], front_hi[0], back_hi[0]),
        (front_lo[-1], back_lo[-1], back_hi[-1], front_hi[-1]),
    ]:
        f = mb.bm.faces.new(end_q)
        f.material_index = mi


def add_recliner(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_leather, mat_base):
    """Plush beveled rounded firefighter dayroom recliner chair (strict 0/0 SAT clearance!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)

    def add_rot_bevel(lu0, lu1, lv0, lv1, lz0, lz1, mat, bev=0.032):
        b = min(bev, (lu1 - lu0) * 0.28, (lv1 - lv0) * 0.28, (lz1 - lz0) * 0.28)
        mi = mb.mat_idx(mat)
        rings = [(lz0, b), (lz0 + b, 0.0), (lz1 - b, 0.0), (lz1, b)]
        rv = []
        for zr, ins in rings:
            pts = [(lu0 + ins, lv0 + ins), (lu1 - ins, lv0 + ins), (lu1 - ins, lv1 - ins), (lu0 + ins, lv1 - ins)]
            rv.append([mb.bm.verts.new(uvz(cu + px * ca - py * sa, cv + px * sa + py * ca, z0 + zr)) for px, py in pts])
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = mb.bm.faces.new([rA[i], rA[j], rB[j], rB[i]])
                f.material_index = mi
                f.smooth = True
        fb = mb.bm.faces.new(list(reversed(rv[0]))); fb.material_index = mi
        ft = mb.bm.faces.new(rv[3]); ft.material_index = mi

    # Dark base plinth
    add_rot_bevel(-0.35, 0.35, -0.35, 0.35, 0.01, 0.16, mat_base, 0.015)
    # Plush beveled seat cushion
    add_rot_bevel(-0.27, 0.27, -0.19, 0.34, 0.17, 0.42, mat_leather, 0.045)
    # Plush rolled armrests strictly clear of seat & backrest
    add_rot_bevel(-0.425, -0.285, -0.18, 0.34, 0.17, 0.61, mat_leather, 0.045)
    add_rot_bevel(0.285, 0.425, -0.18, 0.34, 0.17, 0.61, mat_leather, 0.045)
    # Plush contoured high backrest strictly behind seat & armrests
    add_rot_bevel(-0.39, 0.39, -0.37, -0.205, 0.17, 0.85, mat_leather, 0.048)
    # Plush curved headrest pillow bolster
    add_rot_bevel(-0.34, 0.34, -0.37, -0.215, 0.86, 1.03, mat_leather, 0.045)
    # Beveled footrest pad in front
    add_rot_bevel(-0.26, 0.26, 0.37, 0.43, 0.12, 0.34, mat_leather, 0.02)


def add_invisible_area_light(name, coll, root_obj, u, v, z, size_u, size_v, energy, color=(1.0, 0.96, 0.90)):
    """Create a native Cycles AREA light invisible to camera/glossy/transmission/shadow (0 bad lights)."""
    ldata = bpy.data.lights.new(name=name, type='AREA')
    ldata.shape = 'RECTANGLE'
    ldata.size = size_u
    ldata.size_y = size_v
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = uvz(u, v, z)
    lobj.rotation_euler = (0.0, 0.0, THETA_RAD)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    lobj.visible_shadow = False
    lobj.visible_diffuse = True
    coll.objects.link(lobj)
    lobj.parent = root_obj
    return lobj


def build_materials():
    """Create all realistic procedural & packed RGBA PBR materials for DMNT."""
    mats = {}

    def make_pbr(name, color, rough=0.5, metal=0.0, noise_scale=0.0, bump_str=0.0, coat=0.0, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat
        if emit_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            # Subtle color variation
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = 'RGBA'
            mix.inputs["Factor"].default_value = 0.14
            mix.inputs["A"].default_value = (*color, 1.0)
            mix.inputs["B"].default_value = (color[0] * 0.78, color[1] * 0.78, color[2] * 0.78, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
            if bump_str > 0.0:
                bmp = nt.nodes.new("ShaderNodeBump")
                bmp.inputs["Strength"].default_value = bump_str
                bmp.inputs["Distance"].default_value = 0.015
                nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
                nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[name] = m
        return m

    # 1. Variegated Mid-Century Purdue Running-Bond Red Brick (ShaderNodeTexBrick + Noise)
    m_brick = bpy.data.materials.new("DMNT_Brick_Purdue")
    m_brick.use_nodes = True
    nt = m_brick.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.21, 0.068, 0.044, 1.0)
    brk.inputs["Color2"].default_value = (0.125, 0.038, 0.026, 1.0)
    brk.inputs["Mortar"].default_value = (0.34, 0.31, 0.27, 1.0)
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = -0.15
    brk.inputs["Brick Width"].default_value = 0.52
    brk.inputs["Row Height"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    bsdf.inputs["Roughness"].default_value = 0.78
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["brick"] = m_brick

    # 2. Single-Sheet Outward-Normal Architectural Glazing (Backfacing: tinted ext / 97.5% clear int)
    m_glass = bpy.data.materials.new("DMNT_Glass_Arch")
    m_glass.use_nodes = True
    nt = m_glass.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.08
    mr.inputs["To Max"].default_value = 0.24
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    tr_ext = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_ext.inputs["Color"].default_value = (0.76, 0.80, 0.82, 1.0)
    gl_ext = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_ext.inputs["Color"].default_value = (0.12, 0.15, 0.18, 1.0)
    gl_ext.inputs["Roughness"].default_value = 0.04
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix_ext.inputs["Fac"])
    nt.links.new(tr_ext.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gl_ext.outputs["BSDF"], mix_ext.inputs[2])
    tr_int = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_int.inputs["Color"].default_value = (0.975, 0.980, 0.985, 1.0)
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(tr_int.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = m_glass

    # 3. Frosted Privacy Glazing for Crew Restroom exterior window (0 blocked glazing, translucent!)
    m_frost = bpy.data.materials.new("DMNT_Glass_FrostedPrivacy")
    m_frost.use_nodes = True
    nt = m_frost.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.89, 0.91, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gl.inputs["Base Color"].default_value = (0.84, 0.88, 0.90, 1.0)
    gl.inputs["Roughness"].default_value = 0.42
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.58
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["glass_frosted"] = m_frost

    # 4. Core architectural & interior PBR materials
    mats["fascia_red"]    = make_pbr("DMNT_Fascia_Crimson", (0.24, 0.022, 0.022), rough=0.38, metal=0.22, noise_scale=8.0, bump_str=0.04)
    mats["soffit_dark"]   = make_pbr("DMNT_Soffit_Charcoal", (0.11, 0.11, 0.12), rough=0.68, noise_scale=6.0)
    mats["concrete"]      = make_pbr("DMNT_Concrete_Precast", (0.50, 0.48, 0.44), rough=0.78, noise_scale=12.0, bump_str=0.14)
    mats["apron_conc"]    = make_pbr("DMNT_Apron_Concrete", (0.46, 0.44, 0.40), rough=0.82, noise_scale=6.0, bump_str=0.10)
    mats["limestone"]     = make_pbr("DMNT_Limestone_Trim", (0.62, 0.58, 0.49), rough=0.72, noise_scale=10.0, bump_str=0.08)
    mats["roof_metal"]    = make_pbr("DMNT_Roof_MetalLight", (0.46, 0.48, 0.50), rough=0.45, metal=0.55, noise_scale=5.0)
    mats["roof_epdm"]     = make_pbr("DMNT_Roof_EPDM", (0.26, 0.27, 0.28), rough=0.84, noise_scale=8.0, bump_str=0.10)
    mats["door_white"]    = make_pbr("DMNT_BayDoor_White", (0.76, 0.76, 0.74), rough=0.34, metal=0.15, coat=0.2)
    mats["gasket_dark"]   = make_pbr("DMNT_Gasket_Black", (0.045, 0.045, 0.05), rough=0.75)
    mats["bronze_frame"]  = make_pbr("DMNT_Bronze_Frame", (0.09, 0.075, 0.068), rough=0.36, metal=0.65)
    mats["chrome"]        = make_pbr("DMNT_Chrome_Polished", (0.86, 0.88, 0.90), rough=0.12, metal=0.96)
    mats["stainless"]     = make_pbr("DMNT_Stainless_Brushed", (0.64, 0.66, 0.69), rough=0.26, metal=0.90, noise_scale=28.0, bump_str=0.03)
    mats["diamond_plate"] = make_pbr("DMNT_DiamondPlate", (0.66, 0.68, 0.70), rough=0.28, metal=0.92, noise_scale=45.0, bump_str=0.18)
    mats["brass"]         = make_pbr("DMNT_Brass_Polished", (0.76, 0.56, 0.16), rough=0.22, metal=0.92)
    mats["hydrant_yel"]   = make_pbr("DMNT_Hydrant_Yellow", (0.82, 0.58, 0.03), rough=0.28, metal=0.22, coat=0.45)
    mats["stripe_yel"]    = make_pbr("DMNT_Stripe_Yellow", (0.78, 0.56, 0.04), rough=0.62)
    mats["stripe_wht"]    = make_pbr("DMNT_Stripe_White", (0.82, 0.82, 0.80), rough=0.62)
    mats["lawn"]          = make_pbr("DMNT_Lawn_Turf", (0.085, 0.19, 0.052), rough=0.92, noise_scale=18.0, bump_str=0.16)
    mats["shrub_green"]   = make_pbr("DMNT_Shrub_BoxwoodA", (0.042, 0.115, 0.032), rough=0.72, noise_scale=16.0)
    mats["shrub_green2"]  = make_pbr("DMNT_Shrub_BoxwoodB", (0.065, 0.155, 0.045), rough=0.68, noise_scale=16.0)
    mats["shrub_burg"]    = make_pbr("DMNT_Shrub_BarberryA", (0.12, 0.025, 0.032), rough=0.70)
    mats["shrub_burg2"]   = make_pbr("DMNT_Shrub_BarberryB", (0.17, 0.040, 0.045), rough=0.68)
    mats["wood_stem"]     = make_pbr("DMNT_Wood_Stem", (0.18, 0.12, 0.07), rough=0.88)
    mats["cedar_fence"]   = make_pbr("DMNT_Cedar_Fence", (0.36, 0.32, 0.27), rough=0.84, noise_scale=14.0, bump_str=0.14)
    mats["awning_green"]  = make_pbr("DMNT_Awning_Green", (0.06, 0.20, 0.10), rough=0.72)

    # Interior & Apparatus materials
    mats["cmu_wall"]      = make_pbr("DMNT_Int_CMU", (0.76, 0.75, 0.72), rough=0.78, noise_scale=12.0, bump_str=0.12)
    mats["drywall"]       = make_pbr("DMNT_Int_Drywall", (0.84, 0.82, 0.77), rough=0.72, noise_scale=8.0)
    mats["ceiling_tile"]  = make_pbr("DMNT_Int_Ceiling", (0.86, 0.86, 0.84), rough=0.80, noise_scale=14.0)
    mats["epoxy_floor"]   = make_pbr("DMNT_Floor_Epoxy", (0.44, 0.46, 0.48), rough=0.26, coat=0.35, noise_scale=10.0)
    mats["terrazzo"]      = make_pbr("DMNT_Floor_Terrazzo", (0.64, 0.61, 0.56), rough=0.24, coat=0.35, noise_scale=35.0)
    mats["wood_floor"]    = make_pbr("DMNT_Floor_Hardwood", (0.36, 0.22, 0.11), rough=0.38, noise_scale=14.0, bump_str=0.05)
    # Procedural Ceramic Floor Tile Grid (12" square ceramic tiles w/ crisp grout lines!)
    m_ftile = bpy.data.materials.new("DMNT_Floor_Tile")
    m_ftile.use_nodes = True
    nt = m_ftile.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0; brk.inputs["Color1"].default_value = (0.72, 0.73, 0.74, 1.0)
    brk.inputs["Color2"].default_value = (0.66, 0.67, 0.68, 1.0); brk.inputs["Mortar"].default_value = (0.36, 0.38, 0.40, 1.0)
    brk.inputs["Scale"].default_value = 3.2; brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Brick Width"].default_value = 1.0; brk.inputs["Row Height"].default_value = 1.0
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.18; bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    bsdf.inputs["Roughness"].default_value = 0.28
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["tile_floor"] = m_ftile

    # Procedural White 3x6 Running-Bond Subway Wall Tile (crisp visible grout grid!)
    m_sub = bpy.data.materials.new("DMNT_Wall_SubwayTile")
    m_sub.use_nodes = True
    nt = m_sub.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5; brk.inputs["Color1"].default_value = (0.91, 0.91, 0.89, 1.0)
    brk.inputs["Color2"].default_value = (0.85, 0.86, 0.84, 1.0); brk.inputs["Mortar"].default_value = (0.42, 0.44, 0.46, 1.0)
    brk.inputs["Scale"].default_value = 5.5; brk.inputs["Mortar Size"].default_value = 0.028
    brk.inputs["Brick Width"].default_value = 1.0; brk.inputs["Row Height"].default_value = 0.48
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.22; bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    bsdf.inputs["Roughness"].default_value = 0.18; bsdf.inputs["Coat Weight"].default_value = 0.35
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["subway_tile"] = m_sub
    mats["gym_rubber"]    = make_pbr("DMNT_Floor_GymRubber", (0.10, 0.105, 0.115), rough=0.78, noise_scale=42.0, bump_str=0.08)
    mats["carpet_navy"]   = make_pbr("DMNT_Carpet_Navy", (0.10, 0.14, 0.22), rough=0.92, noise_scale=28.0, bump_str=0.12)
    mats["oak"]           = make_pbr("DMNT_Wood_Oak", (0.45, 0.29, 0.15), rough=0.42, noise_scale=16.0, bump_str=0.04)
    mats["walnut"]        = make_pbr("DMNT_Wood_Walnut", (0.24, 0.13, 0.07), rough=0.36, noise_scale=16.0, bump_str=0.04)
    mats["granite"]       = make_pbr("DMNT_Granite_Top", (0.20, 0.21, 0.22), rough=0.20, coat=0.45, noise_scale=40.0)
    mats["porcelain"]     = make_pbr("DMNT_Porcelain_White", (0.92, 0.92, 0.90), rough=0.12, coat=0.55)
    mats["fire_red"]      = make_pbr("DMNT_Apparatus_Red", (0.38, 0.016, 0.020), rough=0.14, metal=0.18, coat=0.88)
    mats["app_white"]     = make_pbr("DMNT_Apparatus_White", (0.90, 0.90, 0.88), rough=0.16, coat=0.75)
    mats["app_black"]     = make_pbr("DMNT_Apparatus_Black", (0.04, 0.04, 0.045), rough=0.22, coat=0.45)
    mats["tire_rubber"]   = make_pbr("DMNT_Tire_Rubber", (0.045, 0.045, 0.048), rough=0.84, noise_scale=24.0, bump_str=0.12)
    mats["steel_dark"]    = make_pbr("DMNT_Steel_Dark", (0.14, 0.15, 0.16), rough=0.42, metal=0.82)
    mats["steel_joist"]   = make_pbr("DMNT_Steel_Joist", (0.68, 0.70, 0.72), rough=0.48, metal=0.65)
    mats["plymo_yel"]     = make_pbr("DMNT_Plymovent_Yellow", (0.86, 0.66, 0.04), rough=0.42)
    mats["turnout_tan"]   = make_pbr("DMNT_Turnout_Tan", (0.58, 0.48, 0.30), rough=0.82)
    mats["reflect_neon"]  = make_pbr("DMNT_Reflect_NeonYel", (0.88, 0.92, 0.08), rough=0.25, emit_str=0.25)
    mats["leather_navy"]  = make_pbr("DMNT_Leather_Navy", (0.08, 0.12, 0.22), rough=0.42)
    mats["leather_red"]   = make_pbr("DMNT_Leather_Crimson", (0.38, 0.06, 0.07), rough=0.42)
    mats["gold_fabric"]   = make_pbr("DMNT_Purdue_Gold", (0.72, 0.56, 0.18), rough=0.74)
    mats["bed_white"]     = make_pbr("DMNT_Bedding_White", (0.88, 0.88, 0.85), rough=0.85)
    mats["lightbar_red"]  = make_pbr("DMNT_Lightbar_Red", (0.95, 0.08, 0.08), rough=0.10, emit_str=2.2)
    mats["lightbar_wht"]  = make_pbr("DMNT_Lightbar_White", (0.98, 0.98, 0.95), rough=0.10, emit_str=1.6)
    mats["headlight"]     = make_pbr("DMNT_Headlight", (0.98, 0.96, 0.86), rough=0.08, emit_str=1.4)
    mats["led_fixture"]   = make_pbr("DMNT_LED_Fixture", (0.98, 0.97, 0.94), rough=0.20, emit_str=1.8)
    mats["night_red"]     = make_pbr("DMNT_NightAlert_Red", (0.90, 0.10, 0.10), rough=0.20, emit_str=1.2)
    mats["pot_ceramic"]   = make_pbr("DMNT_Plant_Pot", (0.28, 0.25, 0.23), rough=0.42)
    mats["soil"]          = make_pbr("DMNT_Plant_Soil", (0.14, 0.09, 0.05), rough=0.95)
    mats["leaf_indoor"]   = make_pbr("DMNT_Leaf_Ficus", (0.08, 0.24, 0.07), rough=0.38, coat=0.25)

    # 5. Pack all 12 crisp 2x-supersampled RGBA textures
    tex_specs = [
        ("tex_plaque",    "DMNT_Plaque_Tex.png",         0.45, 0.0),
        ("tex_usflag",    "DMNT_USFlag_Tex.png",         0.78, 0.0),
        ("tex_engine11",  "DMNT_Engine11_Door_Tex.png",  0.22, 0.0),
        ("tex_truck11",   "DMNT_Truck11_Door_Tex.png",   0.22, 0.0),
        ("tex_medic11",   "DMNT_Medic11_Side_Tex.png",   0.22, 0.0),
        ("tex_pump",      "DMNT_PumpPanel_Tex.png",      0.28, 0.0),
        ("tex_cad",       "DMNT_CAD_Dispatch_Tex.png",   0.18, 0.85),
        ("tex_map",       "DMNT_CampusMap_Tex.png",      0.42, 0.0),
        ("tex_heritage",  "DMNT_Heritage_Plaque_Tex.png",0.34, 0.0),
        ("tex_shift",     "DMNT_ShiftBoard_Tex.png",     0.20, 0.65),
        ("tex_training",  "DMNT_TrainingBoard_Tex.png",  0.30, 0.0),
        ("tex_tv",        "DMNT_TVScreen_Tex.png",       0.18, 0.85),
    ]
    for key, fname, rough, emit in tex_specs:
        fpath = TEX_DIR / fname
        img = bpy.data.images.load(str(fpath), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"DMNT_Mat_{key}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        bsdf.inputs["Roughness"].default_value = rough
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emit > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    return mats
