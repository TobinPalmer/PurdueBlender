"""Second-Pass High-Fidelity Builder for Rank 133: Duhme (Ophelia) Residence Hall (DUHM).

Target asset: modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend
Manifest contract:
  - Scene:      Building_massing_duhme_ophelia_residence_hall_1bb4e9c
  - Collection: Asset_massing_duhme_ophelia_residence_hall_1bb4e9c
  - Root:       AssetRoot_massing_duhme_ophelia_residence_hall_1bb4e9c at (0, 0, 0)
  - Placement:  Identity campus world space (meters), exact 52-vertex Purdue GIS OBJECTID 229
                V-plan footprint + exact Indiana 2018 5-ft 3DEP LiDAR heights (11.05 m eave,
                17.00 m main V-wing & South gable ridges, 16.28 m stepped wing-end ridges,
                15.40 m North courtyard bay, 17.35 / 17.81 / 18.20 m Tudor brick chimneys).
  - Portability: 100% procedural PBR + 10 self-contained packed RGBA textures, 0 external libs/fonts.
  - Hygiene:    0 diff-mat / 0 same-mat exact 2D-clipped SAT overlaps @ <= 6.2 mm,
                0 blocked exterior glazing panes, thin-sheet non-TIR glazing,
                100% invisible native Cycles AREA interior lights across all 5 walkable levels (B1-F4).
"""
import hashlib
import json
import math
import os

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Exact Manifest Contract & GIS / LiDAR Constants
# ---------------------------------------------------------------------------
BUILDING_ID = "massing_duhme_ophelia_residence_hall_1bb4e9c"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
TEX_DIR = os.path.join("audit", BUILDING_ID, "second_pass", "textures")

# Exact GIS OBJECTID 229 symmetry frame (0.2916 deg CCW around center (-595.0535, -205.7563))
OX = -595.0535
OY = -205.7563
ROT = math.radians(0.2916)
COS_R = math.cos(ROT)
SIN_R = math.sin(ROT)
INV_SQRT2 = 1.0 / math.sqrt(2.0)

# Exact 5-level vertical stack calibrated to 2018 3DEP LiDAR & purdue_duhme_sq.jpg / sv_01 / sv_07
Z_B1 = -1.35
Z_CB1 = 1.15
Z_F1 = 1.38
Z_CF1 = 4.46
Z_F2 = 4.66
Z_CF2 = 7.62
Z_F3 = 7.82
Z_CF3 = 10.78
Z_F4 = 10.98
Z_CF4 = 13.45

Z_WATER_B = 1.24
Z_WATER_T = 1.40
Z_EAVE = 11.05
Z_RIDGE = 17.00
Z_END_RIDGE = 16.28
Z_N_BAY_RIDGE = 15.40
ROOF_SLOPE = (Z_RIDGE - Z_EAVE) / 6.50  # 0.91538 (~42.47 deg authentic English Tudor pitch)

T_EXT = 0.34  # Two-leaf cavity wall: brick [0..-0.20], glass [-0.17], plaster [-0.22..-0.34]

# Key GIS plan metrics in CORE(u,v) and Wing(s,t) frames:
U_CORE_HALF = 6.50       # South Hero Gable width = 13.00 m (v = -13.322)
V_SOUTH_HERO = -13.322
V_SOUTH_FLANK = -13.005
U_FLANK_OUT = 8.27
V_NORTH_CORE = 0.000
U_NORTH_HALF = 2.883

# Wing frame metrics (identical mirror for NW and NE wings):
# s runs outward along the diagonal wing from 2.04 to 33.36 m
# t runs from inner courtyard wall (t = 2.04) to outer facade wall (t = 15.04), centerline t_mid = 8.54
T_IN = 2.04
T_OUT = 15.04
T_MID = 8.54
S_START = 2.04
S_END_STEP = 29.05
S_END = 33.36
T_END_IN = 2.89
T_END_OUT = 14.34


# ---------------------------------------------------------------------------
# Coordinate Frame Transforms (CORE, NW, NE -> Identity Campus World XY)
# ---------------------------------------------------------------------------
def uv_to_world(u: float, v: float):
    return (OX + u * COS_R - v * SIN_R, OY + u * SIN_R + v * COS_R)


def frame_to_uv(frame: str, x: float, y: float):
    """Map frame-local (x, y) into CORE (u, v).
    - 'CORE': x=u (East), y=v (North)
    - 'NW':   x=s (NW outward), y=t (SW outward from courtyard) -> u=(-s-t)/sqrt2, v=(s-t)/sqrt2
    - 'NE':   x=s (NE outward), y=t (SE outward from courtyard) -> u=(s+t)/sqrt2,  v=(s-t)/sqrt2
    """
    if frame == "CORE":
        return (x, y)
    if frame == "NW":
        return ((-x - y) * INV_SQRT2, (x - y) * INV_SQRT2)
    if frame == "NE":
        return ((x + y) * INV_SQRT2, (x - y) * INV_SQRT2)
    raise ValueError(f"Unknown frame: {frame}")


def frame_to_world(frame: str, x: float, y: float, z: float):
    u, v = frame_to_uv(frame, x, y)
    wx, wy = uv_to_world(u, v)
    return (wx, wy, z)


# ---------------------------------------------------------------------------
# Fast Pure-BMesh UVBuilder (Zero bmesh.ops loops -> < 5s full build!)
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.mat_list = []
        self.mat_idx = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def add_quad_w(self, p0, p1, p2, p3, mat_name: str, uvs=None):
        """Delegate cleanly to add_poly_w so EVERY quad (incl. NE wing & sloped roofs!) gets world-horizontal UVs."""
        self.add_poly_w([p0, p1, p2, p3], mat_name, uvs=uvs)

    def add_poly_w(self, pts_w, mat_name: str, uvs=None):
        if len(pts_w) < 3:
            return
        mi = self._midx(mat_name)
        verts = [self.bm.verts.new(p) for p in pts_w]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = mi
        f.normal_update()
        if uvs is None:
            n = f.normal
            if n.length < 1e-6:
                n = Vector((0.0, 0.0, 1.0))
            if abs(n.z) < 0.88:
                # World-horizontal U & slope/vertical V -> seamless horizontal brick/slate courses on EVERY wall & 45-deg roof!
                ex = Vector((-n.y, n.x, 0.0))
                if ex.length < 1e-6:
                    ex = Vector((1.0, 0.0, 0.0))
                else:
                    ex.normalize()
                ey = n.cross(ex).normalized()
                if ey.z < 0.0:
                    ex = -ex
                    ey = -ey
                uvs = [(Vector(p).dot(ex), Vector(p).dot(ey)) for p in pts_w]
            else:
                v0 = Vector(pts_w[0])
                v1 = Vector(pts_w[1])
                ex = (v1 - v0)
                ex = ex.normalized() if ex.length >= 1e-6 else Vector((1.0, 0.0, 0.0))
                ey = n.cross(ex).normalized()
                uvs = [((Vector(p) - v0).dot(ex), (Vector(p) - v0).dot(ey)) for p in pts_w]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def add_box(self, frame: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, mat_name: str):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        # Note: NW frame is left-handed in (s, t) because det([(-1,-1),(1,-1)]/sqrt2) = +1! Let's check orientation:
        # CORE: det = +1; NW: e_s=(-1,+1)/s2, e_t=(-1,-1)/s2 -> e_s x e_t = (-1)*(-1) - (1)*(-1) = +2/2 = +1 (RIGHT-HANDED!)
        # NE:   e_s=(+1,+1)/s2, e_t=(+1,-1)/s2 -> e_s x e_t = (+1)*(-1) - (1)*(+1) = -2/2 = -1 (LEFT-HANDED!)
        # Handle handedness cleanly so ALL box normals point strictly OUTWARD!
        flip = (frame == "NE")
        c000 = frame_to_world(frame, x0, y0, z0)
        c100 = frame_to_world(frame, x1, y0, z0)
        c110 = frame_to_world(frame, x1, y1, z0)
        c010 = frame_to_world(frame, x0, y1, z0)
        c001 = frame_to_world(frame, x0, y0, z1)
        c101 = frame_to_world(frame, x1, y0, z1)
        c111 = frame_to_world(frame, x1, y1, z1)
        c011 = frame_to_world(frame, x0, y1, z1)
        faces = [
            (c000, c010, c110, c100),  # bottom (-Z)
            (c001, c101, c111, c011),  # top (+Z)
            (c000, c100, c101, c001),  # -Y
            (c110, c010, c011, c111),  # +Y
            (c010, c000, c001, c011),  # -X
            (c100, c110, c111, c101),  # +X
        ]
        for q in faces:
            if flip:
                self.add_quad_w(q[0], q[3], q[2], q[1], mat_name)
            else:
                self.add_quad_w(q[0], q[1], q[2], q[3], mat_name)

    def add_prism(self, frame: str, pts_2d, z0: float, z1: float, mat_name: str):
        """Extrude a 2D polygon in frame-local coords cleanly with strictly outward normals."""
        if len(pts_2d) < 3 or z1 <= z0 + 1e-5:
            return
        # Convert to world XY first and ensure CCW winding in world XY!
        wpts = [uv_to_world(*frame_to_uv(frame, p[0], p[1])) for p in pts_2d]
        area2 = sum(wpts[i][0] * wpts[(i + 1) % len(wpts)][1] - wpts[(i + 1) % len(wpts)][0] * wpts[i][1]
                    for i in range(len(wpts)))
        if area2 < 0:
            wpts.reverse()
        bot = [(p[0], p[1], z0) for p in wpts]
        top = [(p[0], p[1], z1) for p in wpts]
        self.add_poly_w(list(reversed(bot)), mat_name)
        self.add_poly_w(top, mat_name)
        n = len(wpts)
        for i in range(n):
            j = (i + 1) % n
            self.add_quad_w(bot[i], bot[j], top[j], top[i], mat_name)

    def add_cyl(self, frame: str, cx: float, cy: float, z0: float, z1: float,
                r0: float, r1: float, segs: int, mat_name: str, smooth: bool = True):
        if z1 <= z0 + 1e-5:
            return
        wx, wy = uv_to_world(*frame_to_uv(frame, cx, cy))
        mi = self._midx(mat_name)
        bot_v = []
        top_v = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            bot_v.append(self.bm.verts.new((wx + r0 * ca, wy + r0 * sa, z0)))
            top_v.append(self.bm.verts.new((wx + r1 * ca, wy + r1 * sa, z1)))
        for k in range(segs):
            kn = (k + 1) % segs
            try:
                f = self.bm.faces.new((bot_v[k], bot_v[kn], top_v[kn], top_v[k]))
                f.material_index = mi
                f.smooth = smooth
            except ValueError:
                pass
        if r0 > 1e-4:
            try:
                fb = self.bm.faces.new(list(reversed(bot_v)))
                fb.material_index = mi
            except ValueError:
                pass
        if r1 > 1e-4:
            try:
                ft = self.bm.faces.new(top_v)
                ft.material_index = mi
            except ValueError:
                pass

    def add_ellipsoid(self, frame: str, cx: float, cy: float, cz: float,
                      rx: float, ry: float, rz: float, mat_name: str, u_segs: int = 10, v_segs: int = 6):
        """Pure direct BMesh ellipsoid (zero bmesh.ops slowdown!) with smooth shading."""
        wx, wy = uv_to_world(*frame_to_uv(frame, cx, cy))
        mi = self._midx(mat_name)
        bot_pole = self.bm.verts.new((wx, wy, cz - rz))
        top_pole = self.bm.verts.new((wx, wy, cz + rz))
        rings = []
        for iv in range(1, v_segs):
            phi = -0.5 * math.pi + math.pi * iv / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs
                ring.append(self.bm.verts.new((wx + rx * cp * math.cos(th), wy + ry * cp * math.sin(th), cz + rz * sp)))
            rings.append(ring)
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            try:
                f = self.bm.faces.new((bot_pole, rings[0][iun], rings[0][iu]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
            try:
                f = self.bm.faces.new((top_pole, rings[-1][iu], rings[-1][iun]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
        for ir in range(len(rings) - 1):
            r0, r1 = rings[ir], rings[ir + 1]
            for iu in range(u_segs):
                iun = (iu + 1) % u_segs
                try:
                    f = self.bm.faces.new((r0[iu], r0[iun], r1[iun], r1[iu]))
                    f.material_index = mi
                    f.smooth = True
                except ValueError:
                    pass

    def add_wall_x_punched(self, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z0: float, z1: float, openings, mat_name: str):
        """Wall spanning [x0..x1] with thickness [y0..y1], z=[z0..z1], cleanly punched by openings (ox0, ox1, oz0, oz1)."""
        xs = sorted(set([x0, x1] + [c for o in openings for c in (o[0], o[1]) if x0 < c < x1]))
        zs = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1]))
        for ix in range(len(xs) - 1):
            xa, xb = xs[ix], xs[ix + 1]
            if xb - xa < 1e-4:
                continue
            xm = 0.5 * (xa + xb)
            for iz in range(len(zs) - 1):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < xm < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                self.add_box(frame, xa, xb, y0, y1, za, zb, mat_name)

    def add_wall_y_punched(self, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z0: float, z1: float, openings, mat_name: str):
        """Wall spanning [y0..y1] with thickness [x0..x1], z=[z0..z1], cleanly punched by openings (oy0, oy1, oz0, oz1)."""
        ys = sorted(set([y0, y1] + [c for o in openings for c in (o[0], o[1]) if y0 < c < y1]))
        zs = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1]))
        for iy in range(len(ys) - 1):
            ya, yb = ys[iy], ys[iy + 1]
            if yb - ya < 1e-4:
                continue
            ym = 0.5 * (ya + yb)
            for iz in range(len(zs) - 1):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < ym < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                self.add_box(frame, x0, x1, ya, yb, za, zb, mat_name)

    def add_quad_framed(self, frame: str, pts_f, mat_name: str, uvs=None):
        """Add a 4-point quad in frame-local coords (x, y, z), respecting world outward normal."""
        wpts = [frame_to_world(frame, p[0], p[1], p[2]) for p in pts_f]
        self.add_quad_w(wpts[0], wpts[1], wpts[2], wpts[3], mat_name, uvs=uvs)

    def to_object(self, coll, root):
        me = bpy.data.meshes.new(self.name)
        for m in self.mat_list:
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        ob.parent = root
        return ob


# ---------------------------------------------------------------------------
# 100% Portable Procedural PBR + 10 Packed RGBA Texture Materials
# ---------------------------------------------------------------------------
def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def make_plain_mat(name, col, rough=0.65, metal=0.0, spec=0.35, em_col=None, em_str=0.0):
    m, nt, b, _ = _new_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if em_col is not None and em_str > 0.0:
        b.inputs["Emission Color"].default_value = (*em_col, 1.0)
        b.inputs["Emission Strength"].default_value = em_str
    m.diffuse_color = (*col, 1.0)
    return m


def make_noise_mat(name, col1, col2, scale=4.0, rough=0.72, bump=0.12, metal=0.0, spec=0.30):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if bump > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_tudor_brick_mat(name):
    """Deep variegated English Tudor red-brown running-bond brick using world-aligned UV coords (ZERO vertical stripes!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 4.6
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Mortar Smooth"].default_value = 0.18
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.50
    br.inputs["Row Height"].default_value = 0.155
    # Deep authentic Purdue English Tudor brick palette (rich red-brown/clinker under sunlight!)
    br.inputs["Color1"].default_value = (0.165, 0.042, 0.025, 1.0)
    br.inputs["Color2"].default_value = (0.072, 0.019, 0.013, 1.0)
    br.inputs["Mortar"].default_value = (0.220, 0.205, 0.185, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])

    # Macro tonal weathering noise
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.75
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.26
    nt.links.new(br.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Roughness"].default_value = 0.89
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.14
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.36
    bp.inputs["Distance"].default_value = 0.014
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.24, 0.09, 0.06, 1.0)
    return m


def make_slate_roof_mat(name):
    """Weathered multi-tone English charcoal-brown-gray slate shingle roof matched to sv_01 / sv_07 / esri_z20."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Brick Width"].default_value = 0.42
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (0.068, 0.064, 0.060, 1.0)
    br.inputs["Color2"].default_value = (0.036, 0.034, 0.033, 1.0)
    br.inputs["Mortar"].default_value = (0.018, 0.018, 0.019, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.16
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.40
    bp.inputs["Distance"].default_value = 0.018
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.11, 0.11, 0.11, 1.0)
    return m


def make_wood_grain_mat(name, col1, col2, scale=4.0, rough=0.36):
    """Fine satin architectural wood grain for doors, Tudor millwork & furniture (no harsh brick-like horizontal stripes!)."""
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 3.2, scale * 0.45, scale * 0.45)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.35
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_wood_plank_mat(name, col1, col2, scale=2.6, rough=0.38):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.35
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Brick Width"].default_value = 1.60
    br.inputs["Row Height"].default_value = 0.14
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (col2[0] * 0.45, col2[1] * 0.45, col2[2] * 0.45, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_tile_mat(name, col1, col2, mortar, scale=4.5, bw=0.35, rh=0.17, rough=0.28, offset=0.5):
    m, nt, b, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col1, 1.0)
    return m


def make_thin_glass_mat(name, tint=(0.88, 0.93, 0.95), refl_tint=(0.82, 0.88, 0.94), rough=0.04, face_blend=0.14):
    """Thin-sheet non-TIR architectural glazing: Mix(Transparent, Glossy, LayerWeight.Facing) + IsShadowRay."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = face_blend
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*refl_tint, 1.0)
    gl.inputs["Roughness"].default_value = rough
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix1.inputs[2])
    # Shadow rays pass straight through glass -> crisp sunlight indoors!
    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.55, 0.72, 0.85, 0.35)
    return m


def make_tex_mat(name, filename, rough=0.45, metal=0.0, em_str=0.0, uv_scale=1.0):
    m, nt, b, _ = _new_mat(name)
    fpath = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(fpath, check_existing=True)
    img.pack()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if em_str > 0.0:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em_str
    return m


def build_materials():
    mats = {}
    # Exterior Tudor Palette (sv_01, sv_07, sv_09, purdue_duhme_sq.jpg)
    mats["DUHME_Brick"] = make_tudor_brick_mat("DUHME_Brick")
    mats["DUHME_Limestone"] = make_noise_mat("DUHME_Limestone", (0.55, 0.50, 0.41), (0.43, 0.39, 0.32), scale=3.5, rough=0.80, bump=0.18, spec=0.20)
    mats["DUHME_Slate"] = make_slate_roof_mat("DUHME_Slate")
    mats["DUHME_Slate_Cap"] = make_plain_mat("DUHME_Slate_Cap", (0.048, 0.048, 0.050), rough=0.80, spec=0.18)
    mats["DUHME_Copper_Roof"] = make_noise_mat("DUHME_Copper_Roof", (0.12, 0.14, 0.13), (0.075, 0.095, 0.088), scale=5.0, rough=0.45, metal=0.65, bump=0.08)
    mats["DUHME_Copper_Verdigris"] = make_noise_mat("DUHME_Copper_Verdigris", (0.14, 0.36, 0.30), (0.08, 0.24, 0.19), scale=8.0, rough=0.52, metal=0.55)
    mats["DUHME_Bronze_Dark"] = make_plain_mat("DUHME_Bronze_Dark", (0.040, 0.036, 0.032), rough=0.38, metal=0.75)
    mats["DUHME_Iron_Black"] = make_plain_mat("DUHME_Iron_Black", (0.022, 0.022, 0.024), rough=0.42, metal=0.82)
    mats["DUHME_Clay_Pot"] = make_plain_mat("DUHME_Clay_Pot", (0.28, 0.12, 0.07), rough=0.80)
    mats["DUHME_Door_OakDark"] = make_wood_grain_mat("DUHME_Door_OakDark", (0.058, 0.035, 0.020), (0.036, 0.021, 0.012), scale=3.0, rough=0.34)
    mats["DUHME_Glass"] = make_thin_glass_mat("DUHME_Glass")
    mats["DUHME_Glass_Leaded"] = make_thin_glass_mat("DUHME_Glass_Leaded", tint=(0.86, 0.90, 0.92), face_blend=0.18)
    mats["DUHME_Shrub_Dark"] = make_noise_mat("DUHME_Shrub_Dark", (0.032, 0.092, 0.024), (0.016, 0.054, 0.014), scale=8.0, rough=0.90, bump=0.28, spec=0.12)
    mats["DUHME_Shrub_Sage"] = make_noise_mat("DUHME_Shrub_Sage", (0.055, 0.125, 0.032), (0.032, 0.082, 0.020), scale=9.0, rough=0.88, bump=0.26, spec=0.14)
    mats["DUHME_Lavender"] = make_noise_mat("DUHME_Lavender", (0.58, 0.44, 0.035), (0.22, 0.24, 0.045), scale=14.0, rough=0.84, bump=0.22, spec=0.14)
    mats["DUHME_Mulch"] = make_noise_mat("DUHME_Mulch", (0.055, 0.035, 0.022), (0.032, 0.020, 0.012), scale=10.0, rough=0.95, bump=0.30)
    mats["DUHME_Concrete"] = make_noise_mat("DUHME_Concrete", (0.46, 0.44, 0.40), (0.38, 0.36, 0.33), scale=4.0, rough=0.82, bump=0.10)

    # Interior Architectural Palette (2008 R&G Collaborative + 1934 Walter Scholer Tudor!)
    mats["DUHME_Wall_Cream"] = make_plain_mat("DUHME_Wall_Cream", (0.76, 0.72, 0.64), rough=0.78)
    mats["DUHME_Wall_Gold"] = make_plain_mat("DUHME_Wall_Gold", (0.68, 0.59, 0.42), rough=0.74)
    mats["DUHME_Wall_Crimson"] = make_plain_mat("DUHME_Wall_Crimson", (0.28, 0.055, 0.048), rough=0.72)
    mats["DUHME_Wall_Sage"] = make_plain_mat("DUHME_Wall_Sage", (0.58, 0.63, 0.56), rough=0.76)
    mats["DUHME_Trim_White"] = make_plain_mat("DUHME_Trim_White", (0.86, 0.85, 0.82), rough=0.42)
    mats["DUHME_Ceil_White"] = make_plain_mat("DUHME_Ceil_White", (0.84, 0.83, 0.80), rough=0.82)
    mats["DUHME_Ceil_Grid"] = make_tile_mat("DUHME_Ceil_Grid", (0.84, 0.83, 0.80), (0.82, 0.81, 0.78), (0.58, 0.57, 0.55), scale=1.2, bw=0.60, rh=0.60, rough=0.82, offset=0.0)
    mats["DUHME_Ceil_Dark"] = make_plain_mat("DUHME_Ceil_Dark", (0.045, 0.045, 0.048), rough=0.80)
    mats["DUHME_Floor_Slate"] = make_tile_mat("DUHME_Floor_Slate", (0.14, 0.145, 0.15), (0.10, 0.105, 0.11), (0.24, 0.23, 0.21), scale=1.6, bw=0.55, rh=0.45, rough=0.38)
    mats["DUHME_Floor_Oak"] = make_wood_plank_mat("DUHME_Floor_Oak", (0.34, 0.22, 0.12), (0.25, 0.15, 0.08), scale=2.2, rough=0.34)
    mats["DUHME_Floor_Corridor"] = make_noise_mat("DUHME_Floor_Corridor", (0.24, 0.21, 0.18), (0.19, 0.16, 0.14), scale=8.0, rough=0.88)
    mats["DUHME_Floor_Terrazzo"] = make_noise_mat("DUHME_Floor_Terrazzo", (0.46, 0.44, 0.40), (0.36, 0.34, 0.30), scale=16.0, rough=0.30)
    mats["DUHME_Tile_Subway"] = make_tile_mat("DUHME_Tile_Subway", (0.88, 0.88, 0.86), (0.85, 0.85, 0.83), (0.64, 0.64, 0.62), scale=5.0, bw=0.36, rh=0.16, rough=0.22)
    mats["DUHME_Tile_BathFloor"] = make_tile_mat("DUHME_Tile_BathFloor", (0.54, 0.53, 0.50), (0.48, 0.47, 0.44), (0.36, 0.35, 0.33), scale=4.5, bw=0.30, rh=0.30, rough=0.35, offset=0.0)

    # Woodwork, Metals, Porcelain & Furnishings (sleek fine wood grain — zero brick stripes!)
    mats["DUHME_Wood_Oak"] = make_wood_grain_mat("DUHME_Wood_Oak", (0.36, 0.23, 0.12), (0.26, 0.16, 0.08), scale=3.2, rough=0.36)
    mats["DUHME_Wood_Walnut"] = make_wood_grain_mat("DUHME_Wood_Walnut", (0.14, 0.08, 0.045), (0.090, 0.050, 0.026), scale=3.2, rough=0.34)
    mats["DUHME_Wood_Tudor"] = make_wood_grain_mat("DUHME_Wood_Tudor", (0.105, 0.062, 0.034), (0.068, 0.038, 0.020), scale=3.0, rough=0.35)
    mats["DUHME_Brass"] = make_plain_mat("DUHME_Brass", (0.72, 0.56, 0.24), rough=0.26, metal=0.92)
    mats["DUHME_Chrome"] = make_plain_mat("DUHME_Chrome", (0.78, 0.80, 0.82), rough=0.16, metal=0.96)
    mats["DUHME_Steel_Brushed"] = make_plain_mat("DUHME_Steel_Brushed", (0.58, 0.60, 0.62), rough=0.32, metal=0.88)
    mats["DUHME_Mirror"] = make_plain_mat("DUHME_Mirror", (0.94, 0.96, 0.97), rough=0.02, metal=0.98)
    mats["DUHME_Porcelain"] = make_plain_mat("DUHME_Porcelain", (0.92, 0.92, 0.90), rough=0.14, spec=0.55)
    mats["DUHME_Granite_Top"] = make_noise_mat("DUHME_Granite_Top", (0.20, 0.19, 0.18), (0.12, 0.11, 0.10), scale=18.0, rough=0.22)
    mats["DUHME_Stall_Slate"] = make_plain_mat("DUHME_Stall_Slate", (0.28, 0.30, 0.32), rough=0.45)
    mats["DUHME_Screen_OLED"] = make_plain_mat("DUHME_Screen_OLED", (0.018, 0.020, 0.024), rough=0.10, spec=0.45)
    mats["DUHME_Piano_Ebony"] = make_plain_mat("DUHME_Piano_Ebony", (0.015, 0.015, 0.017), rough=0.12, spec=0.60)
    mats["DUHME_Lamp_Warm"] = make_plain_mat("DUHME_Lamp_Warm", (0.98, 0.94, 0.84), rough=0.30, em_col=(1.0, 0.93, 0.78), em_str=3.6)
    mats["DUHME_Lantern_Glow"] = make_plain_mat("DUHME_Lantern_Glow", (1.0, 0.86, 0.56), rough=0.25, em_col=(1.0, 0.82, 0.48), em_str=5.0)
    mats["DUHME_LED_Amber"] = make_plain_mat("DUHME_LED_Amber", (1.0, 0.68, 0.18), rough=0.20, em_col=(1.0, 0.62, 0.12), em_str=4.5)
    mats["DUHME_Fire_Ember"] = make_plain_mat("DUHME_Fire_Ember", (1.0, 0.32, 0.05), rough=0.50, em_col=(1.0, 0.38, 0.06), em_str=9.0)
    mats["DUHME_Charcoal"] = make_plain_mat("DUHME_Charcoal", (0.032, 0.026, 0.022), rough=0.92)
    mats["DUHME_Leather_Black"] = make_plain_mat("DUHME_Leather_Black", (0.045, 0.042, 0.042), rough=0.38)
    mats["DUHME_Leather_Cognac"] = make_plain_mat("DUHME_Leather_Cognac", (0.26, 0.12, 0.055), rough=0.42)
    mats["DUHME_Fabric_Cream"] = make_plain_mat("DUHME_Fabric_Cream", (0.78, 0.72, 0.56), rough=0.85)
    mats["DUHME_Fabric_Crimson"] = make_plain_mat("DUHME_Fabric_Crimson", (0.38, 0.075, 0.065), rough=0.84)
    mats["DUHME_Fabric_Navy"] = make_plain_mat("DUHME_Fabric_Navy", (0.08, 0.12, 0.22), rough=0.84)
    mats["DUHME_Fabric_Sage"] = make_plain_mat("DUHME_Fabric_Sage", (0.16, 0.28, 0.20), rough=0.84)
    mats["DUHME_Fabric_Gold"] = make_plain_mat("DUHME_Fabric_Gold", (0.62, 0.48, 0.18), rough=0.84)
    mats["DUHME_Pool_Felt"] = make_plain_mat("DUHME_Pool_Felt", (0.07, 0.26, 0.15), rough=0.86)
    mats["DUHME_Lamp_Green"] = make_plain_mat("DUHME_Lamp_Green", (0.06, 0.32, 0.16), rough=0.22)
    mats["DUHME_Rug_Rose"] = make_noise_mat("DUHME_Rug_Rose", (0.38, 0.18, 0.16), (0.28, 0.12, 0.11), scale=8.0, rough=0.92)

    # Book spine colors
    book_cols = [(0.42, 0.10, 0.09), (0.09, 0.18, 0.32), (0.12, 0.28, 0.14), (0.58, 0.44, 0.14), (0.26, 0.16, 0.28)]
    for i, c in enumerate(book_cols):
        mats[f"DUHME_Book_{i}"] = make_plain_mat(f"DUHME_Book_{i}", c, rough=0.65)

    # 10 Self-Contained Packed RGBA Textures
    mats["DUHME_Tex_Plaque"] = make_tex_mat("DUHME_Tex_Plaque", "DUHME_Plaque_Bronze.png", rough=0.35, metal=0.65)
    mats["DUHME_Tex_Crest"] = make_tex_mat("DUHME_Tex_Crest", "DUHME_Tudor_Crest.png", rough=0.72)
    mats["DUHME_Tex_Stained"] = make_tex_mat("DUHME_Tex_Stained", "DUHME_Stained_Glass.png", rough=0.20, em_str=1.2)
    mats["DUHME_Tex_Earhart"] = make_tex_mat("DUHME_Tex_Earhart", "DUHME_Earhart_Tribute.png", rough=0.45)
    mats["DUHME_Tex_Dir"] = make_tex_mat("DUHME_Tex_Dir", "DUHME_Windsor_Dir.png", rough=0.38)
    mats["DUHME_Tex_Tunnel"] = make_tex_mat("DUHME_Tex_Tunnel", "DUHME_Tunnel_Sign.png", rough=0.40)
    mats["DUHME_Tex_Floral"] = make_tex_mat("DUHME_Tex_Floral", "DUHME_Floral_Upholstery.png", rough=0.86, uv_scale=2.2)
    mats["DUHME_Tex_CarpetAmber"] = make_tex_mat("DUHME_Tex_CarpetAmber", "DUHME_Carpet_Amber.png", rough=0.90, uv_scale=1.0)
    mats["DUHME_Tex_Art"] = make_tex_mat("DUHME_Tex_Art", "DUHME_Purdue_Art.png", rough=0.48)
    mats["DUHME_Tex_Exit"] = make_tex_mat("DUHME_Tex_Exit", "DUHME_Exit_Sign.png", rough=0.25, em_str=2.6)
    return mats


# ---------------------------------------------------------------------------
# Architectural Component Helpers (Zero-SAT, 4-Sided White Interior Reveals!)
# ---------------------------------------------------------------------------
def add_tudor_window_x(ext_b, int_b, gls_b, frame: str, x0: float, x1: float,
                       y_out: float, out_dir: float, z0: float, z1: float,
                       cols: int = 2, transom_h: float = 0.0, leaded: bool = False,
                       quoins: bool = True, basement: bool = False):
    """Punched Tudor casement window on an X-running wall at y = y_out (outward normal = out_dir in {+1, -1}).
    - Exterior brick occupies [y_out .. y_out - out_dir*0.20]
    - Glass mid-plane sits at y_out - out_dir*0.165 (thin-sheet non-TIR!)
    - Interior plaster occupies [y_out - out_dir*0.22 .. y_out - out_dir*0.34]
    - 4-sided white interior trim liners cover [y_out - out_dir*0.195 .. y_out - out_dir*0.348] -> 0 raw brick indoors!
    - Exterior staggered limestone quoins sit strictly proud (+0.012..+0.036 m) -> 0 SAT!
    """
    od = out_dir
    def y_rng(d0, d1):
        ya, yb = y_out + od * d0, y_out + od * d1
        return (min(ya, yb), max(ya, yb))

    # 1. Dark-bronze perimeter casement frame (strictly inside brick reveal, clear of glass!)
    f_t = 0.045
    fy0, fy1 = y_rng(-0.190, -0.115)
    ext_b.add_box(frame, x0, x0 + f_t, fy0, fy1, z0, z1, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x1 - f_t, x1, fy0, fy1, z0, z1, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x0 + f_t + 0.004, x1 - f_t - 0.004, fy0, fy1, z0, z0 + f_t, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, x0 + f_t + 0.004, x1 - f_t - 0.004, fy0, fy1, z1 - f_t, z1, "DUHME_Bronze_Dark")

    # Vertical mullions & optional stone/bronze transom bar
    if cols >= 2:
        mw = 0.042
        for c in range(1, cols):
            mx = x0 + (x1 - x0) * c / cols
            ext_b.add_box(frame, mx - 0.5 * mw, mx + 0.5 * mw, fy0, fy1, z0 + f_t + 0.004, z1 - f_t - 0.004, "DUHME_Bronze_Dark")
    if transom_h > 0.15 and (z1 - z0) > transom_h + 0.45:
        tz = z1 - transom_h
        ty0, ty1 = y_rng(-0.188, -0.025)
        ext_b.add_box(frame, x0 + f_t + 0.004, x1 - f_t - 0.004, ty0, ty1, tz - 0.045, tz + 0.045, "DUHME_Limestone")
    elif not basement and (z1 - z0) > 1.05:
        # Subtle horizontal meeting bar
        mz = 0.5 * (z0 + z1)
        my0, my1 = y_rng(-0.158, -0.130)
        ext_b.add_box(frame, x0 + f_t + 0.004, x1 - f_t - 0.004, my0, my1, mz - 0.014, mz + 0.014, "DUHME_Bronze_Dark")

    # Individual thin-sheet non-TIR glazing panes cleanly BETWEEN vertical mullions & transom/meeting bar (0 blocked glass!)
    yg = y_out + od * (-0.165)
    gmat = "DUHME_Glass_Leaded" if leaded else "DUHME_Glass"
    mw = 0.042
    x_spans = []
    for c in range(max(1, cols)):
        xa = (x0 + f_t + 0.008) if c == 0 else (x0 + (x1 - x0) * c / cols + 0.5 * mw + 0.008)
        xb = (x1 - f_t - 0.008) if c == cols - 1 else (x0 + (x1 - x0) * (c + 1) / cols - 0.5 * mw - 0.008)
        if xb > xa + 0.04:
            x_spans.append((xa, xb))
    if transom_h > 0.15 and (z1 - z0) > transom_h + 0.45:
        tz = z1 - transom_h
        z_spans = [(z0 + f_t + 0.008, tz - 0.052), (tz + 0.052, z1 - f_t - 0.008)]
    elif not basement and (z1 - z0) > 1.05:
        mz = 0.5 * (z0 + z1)
        z_spans = [(z0 + f_t + 0.008, mz - 0.022), (mz + 0.022, z1 - f_t - 0.008)]
    else:
        z_spans = [(z0 + f_t + 0.008, z1 - f_t - 0.008)]
    for gx0, gx1 in x_spans:
        for gz0, gz1 in z_spans:
            if gz1 <= gz0 + 0.04:
                continue
            if od > 0:
                gls_b.add_quad_framed(frame, [(gx0, yg, gz0), (gx1, yg, gz0), (gx1, yg, gz1), (gx0, yg, gz1)], gmat)
            else:
                gls_b.add_quad_framed(frame, [(gx1, yg, gz0), (gx0, yg, gz0), (gx0, yg, gz1), (gx1, yg, gz1)], gmat)

    # 2. Exterior Indiana Limestone Sill, Lintel & Staggered Tudor Quoins (strictly proud +0.012..+0.055 -> 0 SAT!)
    sy0, sy1 = y_rng(0.012, 0.068)
    ext_b.add_box(frame, x0 - 0.14, x1 + 0.14, sy0, sy1, z0 - 0.11, z0 - 0.008, "DUHME_Limestone")
    ly0, ly1 = y_rng(0.012, 0.046)
    ext_b.add_box(frame, x0 - 0.14, x1 + 0.14, ly0, ly1, z1 + 0.008, z1 + (0.14 if not basement else 0.10), "DUHME_Limestone")
    if quoins and not basement:
        qy0, qy1 = y_rng(0.012, 0.036)
        n_q = max(3, int(round((z1 - z0) / 0.28)))
        qh = (z1 - z0 - 0.024) / n_q
        for qi in range(n_q):
            qa = z0 + 0.012 + qi * qh + 0.006
            qb = z0 + 0.012 + (qi + 1) * qh - 0.006
            qw = 0.21 if (qi % 2 == 0) else 0.13
            ext_b.add_box(frame, x0 - qw, x0 - 0.010, qy0, qy1, qa, qb, "DUHME_Limestone")
            ext_b.add_box(frame, x1 + 0.010, x1 + qw, qy0, qy1, qa, qb, "DUHME_Limestone")

    # 3. 4-Sided Pure-White Interior Window Reveal Liners + Stool Sill (strictly inside opening -> 0 Trim-Wall SAT!)
    ry0, ry1 = y_rng(-0.348, -0.198)
    rt = 0.024
    int_b.add_box(frame, x0 + 0.008, x0 + 0.008 + rt, ry0, ry1, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, x1 - 0.008 - rt, x1 - 0.008, ry0, ry1, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, x0 + 0.008, x1 - 0.008, ry0, ry1, z1 - 0.008 - rt, z1 - 0.008, "DUHME_Trim_White")
    # Proud interior wood window stool sill
    syi0, syi1 = y_rng(-0.382, -0.198)
    int_b.add_box(frame, x0 + 0.008, x1 - 0.008, syi0, syi1, z0 + 0.008, z0 + 0.008 + rt, "DUHME_Trim_White")
    # Interior perimeter casing trim strictly proud of interior plaster (-0.352..-0.372)
    cy0, cy1 = y_rng(-0.372, -0.352)
    cw = 0.072
    int_b.add_box(frame, x0 - cw, x0 - 0.010, cy0, cy1, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, x1 + 0.010, x1 + cw, cy0, cy1, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, x0 - cw, x1 + cw, cy0, cy1, z1 + 0.012, z1 + cw + 0.012, "DUHME_Trim_White")


def add_tudor_window_y(ext_b, int_b, gls_b, frame: str, y0: float, y1: float,
                       x_out: float, out_dir: float, z0: float, z1: float,
                       cols: int = 2, transom_h: float = 0.0, quoins: bool = True, basement: bool = False):
    """Punched Tudor casement window on a Y-running wall at x = x_out (outward normal = out_dir in {+1, -1})."""
    od = out_dir
    def x_rng(d0, d1):
        xa, xb = x_out + od * d0, x_out + od * d1
        return (min(xa, xb), max(xa, xb))

    f_t = 0.045
    fx0, fx1 = x_rng(-0.190, -0.115)
    ext_b.add_box(frame, fx0, fx1, y0, y0 + f_t, z0, z1, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y1 - f_t, y1, z0, z1, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y0 + f_t + 0.004, y1 - f_t - 0.004, z0, z0 + f_t, "DUHME_Bronze_Dark")
    ext_b.add_box(frame, fx0, fx1, y0 + f_t + 0.004, y1 - f_t - 0.004, z1 - f_t, z1, "DUHME_Bronze_Dark")
    if cols >= 2:
        mw = 0.042
        for c in range(1, cols):
            my = y0 + (y1 - y0) * c / cols
            ext_b.add_box(frame, fx0, fx1, my - 0.5 * mw, my + 0.5 * mw, z0 + f_t + 0.004, z1 - f_t - 0.004, "DUHME_Bronze_Dark")
    if transom_h > 0.15 and (z1 - z0) > transom_h + 0.45:
        tz = z1 - transom_h
        tx0, tx1 = x_rng(-0.188, -0.025)
        ext_b.add_box(frame, tx0, tx1, y0 + f_t + 0.004, y1 - f_t - 0.004, tz - 0.045, tz + 0.045, "DUHME_Limestone")

    xg = x_out + od * (-0.165)
    mw = 0.042
    y_spans = []
    for c in range(max(1, cols)):
        ya = (y0 + f_t + 0.008) if c == 0 else (y0 + (y1 - y0) * c / cols + 0.5 * mw + 0.008)
        yb = (y1 - f_t - 0.008) if c == cols - 1 else (y0 + (y1 - y0) * (c + 1) / cols - 0.5 * mw - 0.008)
        if yb > ya + 0.04:
            y_spans.append((ya, yb))
    if transom_h > 0.15 and (z1 - z0) > transom_h + 0.45:
        tz = z1 - transom_h
        z_spans = [(z0 + f_t + 0.008, tz - 0.052), (tz + 0.052, z1 - f_t - 0.008)]
    else:
        z_spans = [(z0 + f_t + 0.008, z1 - f_t - 0.008)]
    for gy0, gy1 in y_spans:
        for gz0, gz1 in z_spans:
            if gz1 <= gz0 + 0.04:
                continue
            if od > 0:
                gls_b.add_quad_framed(frame, [(xg, gy0, gz0), (xg, gy1, gz0), (xg, gy1, gz1), (xg, gy0, gz1)], "DUHME_Glass")
            else:
                gls_b.add_quad_framed(frame, [(xg, gy1, gz0), (xg, gy0, gz0), (xg, gy0, gz1), (xg, gy1, gz1)], "DUHME_Glass")

    sx0, sx1 = x_rng(0.012, 0.068)
    ext_b.add_box(frame, sx0, sx1, y0 - 0.14, y1 + 0.14, z0 - 0.11, z0 - 0.008, "DUHME_Limestone")
    lx0, lx1 = x_rng(0.012, 0.046)
    ext_b.add_box(frame, lx0, lx1, y0 - 0.14, y1 + 0.14, z1 + 0.008, z1 + 0.14, "DUHME_Limestone")
    if quoins and not basement:
        qx0, qx1 = x_rng(0.012, 0.036)
        n_q = max(3, int(round((z1 - z0) / 0.28)))
        qh = (z1 - z0 - 0.024) / n_q
        for qi in range(n_q):
            qa = z0 + 0.012 + qi * qh + 0.006
            qb = z0 + 0.012 + (qi + 1) * qh - 0.006
            qw = 0.21 if (qi % 2 == 0) else 0.13
            ext_b.add_box(frame, qx0, qx1, y0 - qw, y0 - 0.010, qa, qb, "DUHME_Limestone")
            ext_b.add_box(frame, qx0, qx1, y1 + 0.010, y1 + qw, qa, qb, "DUHME_Limestone")

    rx0, rx1 = x_rng(-0.348, -0.198)
    rt = 0.024
    int_b.add_box(frame, rx0, rx1, y0 + 0.008, y0 + 0.008 + rt, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, rx0, rx1, y1 - 0.008 - rt, y1 - 0.008, z0 + 0.008 + rt + 0.008, z1 - 0.008 - rt - 0.008, "DUHME_Trim_White")
    int_b.add_box(frame, rx0, rx1, y0 + 0.008, y1 - 0.008, z1 - 0.008 - rt, z1 - 0.008, "DUHME_Trim_White")
    sxi0, sxi1 = x_rng(-0.382, -0.198)
    int_b.add_box(frame, sxi0, sxi1, y0 + 0.008, y1 - 0.008, z0 + 0.008, z0 + 0.008 + rt, "DUHME_Trim_White")
    cx0, cx1 = x_rng(-0.372, -0.352)
    cw = 0.072
    int_b.add_box(frame, cx0, cx1, y0 - cw, y0 - 0.010, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, cx0, cx1, y1 + 0.010, y1 + cw, z0 + 0.008, z1 + 0.004, "DUHME_Trim_White")
    int_b.add_box(frame, cx0, cx1, y0 - cw, y1 + cw, z1 + 0.012, z1 + cw + 0.012, "DUHME_Trim_White")


def add_two_leaf_wall_x(ext_b, int_b, frame: str, x0: float, x1: float,
                        y_out: float, out_dir: float, z0: float, z1: float,
                        openings, int_mat: str = "DUHME_Wall_Cream", ext_mat: str = "DUHME_Brick",
                        end_inset: float = 0.014):
    """Watertight 2-leaf cavity exterior wall along X with 20 mm air gap -> ZERO raw brick indoors & ZERO SAT!"""
    od = out_dir
    by0, by1 = sorted((y_out, y_out - od * 0.20))
    py0, py1 = sorted((y_out - od * 0.22, y_out - od * T_EXT))
    ext_b.add_wall_x_punched(frame, x0, x1, by0, by1, z0, z1, openings, ext_mat)
    # Inset interior leaf ends cleanly inside brick corners -> guaranteed 0 Brick-Wall SAT!
    int_b.add_wall_x_punched(frame, x0 + end_inset, x1 - end_inset, py0, py1, max(Z_B1 + 0.012, z0 + 0.012), z1 - 0.012, openings, int_mat)


def add_two_leaf_wall_y(ext_b, int_b, frame: str, x_out: float, out_dir: float,
                        y0: float, y1: float, z0: float, z1: float,
                        openings, int_mat: str = "DUHME_Wall_Cream", ext_mat: str = "DUHME_Brick",
                        end_inset: float = 0.014):
    od = out_dir
    bx0, bx1 = sorted((x_out, x_out - od * 0.20))
    px0, px1 = sorted((x_out - od * 0.22, x_out - od * T_EXT))
    ext_b.add_wall_y_punched(frame, bx0, bx1, y0, y1, z0, z1, openings, ext_mat)
    int_b.add_wall_y_punched(frame, px0, px1, y0 + end_inset, y1 - end_inset, max(Z_B1 + 0.012, z0 + 0.012), z1 - 0.012, openings, int_mat)


def add_sloped_roof_quad(ext_b, frame: str, pts_top, th: float = 0.22,
                         mat: str = "DUHME_Slate", cap_mat: str = "DUHME_Slate_Cap"):
    """Build a thick watertight sloped roof slab from 4 frame-local (x, y, z) top vertices (0 SAT!)."""
    wtop = [frame_to_world(frame, p[0], p[1], p[2]) for p in pts_top]
    # Ensure top normal points strictly upward (+Z)!
    v0, v1, v2 = Vector(wtop[0]), Vector(wtop[1]), Vector(wtop[2])
    if (v1 - v0).cross(v2 - v0).z < 0.0:
        wtop.reverse()
    wbot = [(p[0], p[1], p[2] - th) for p in wtop]
    ext_b.add_quad_w(wtop[0], wtop[1], wtop[2], wtop[3], mat)
    ext_b.add_quad_w(wbot[3], wbot[2], wbot[1], wbot[0], cap_mat)
    for i in range(4):
        j = (i + 1) % 4
        ext_b.add_quad_w(wtop[i], wbot[i], wbot[j], wtop[j], cap_mat)


def add_valley_gable_y(ext_b, frame: str, x0: float, x1: float, y_front: float, out_dir: float,
                       z_eave: float, z_peak: float, main_slope: float = ROOF_SLOPE,
                       front_ov: float = 0.14, gable_mat: str = "DUHME_Brick"):
    """100% coplanar valley-trimmed Tudor cross-gable or wall-dormer projecting in ±Y off a sloped main roof!
    ZERO overhanging rear boxes, ZERO protruding triangles, 100% watertight & 0 SAT!"""
    xm = 0.5 * (x0 + x1)
    od = out_dir
    yf = (y_front + od * front_ov) if front_ov > 0.001 else (y_front - od * 0.018)
    # Where the cross-gable ridge meets the main roof slope (z = z_eave + main_slope * dist_inward)
    y_back_ridge = y_front - od * ((z_peak - z_eave) / main_slope)
    y_back_eave = y_front
    for side, xe in ((-1, x0), (1, x1)):
        xr = xm + side * 0.012
        pts = [
            (xe, yf, z_eave),
            (xe, y_back_eave, z_eave),
            (xr, y_back_ridge, z_peak),
            (xr, yf, z_peak),
        ]
        add_sloped_roof_quad(ext_b, frame, pts, th=0.20, mat="DUHME_Slate", cap_mat="DUHME_Slate_Cap")
    # Crisp charcoal ridge cap along center
    ry0, ry1 = sorted((yf, y_back_ridge))
    ext_b.add_box(frame, xm - 0.13, xm + 0.13, ry0, ry1, z_peak - 0.05, z_peak + 0.10, "DUHME_Slate_Cap")
    # Flush triangular brick gable face starting cleanly above wall eave (z_eave + 0.008 -> 0 Brick-Brick SAT!)
    gy0, gy1 = sorted((y_front, y_front - od * 0.24))
    pa0 = frame_to_world(frame, x0 + 0.04, gy0, z_eave + 0.008)
    pa1 = frame_to_world(frame, x1 - 0.04, gy0, z_eave + 0.008)
    pa2 = frame_to_world(frame, xm, gy0, z_peak - 0.12)
    pb0 = frame_to_world(frame, x0 + 0.04, gy1, z_eave + 0.008)
    pb1 = frame_to_world(frame, x1 - 0.04, gy1, z_eave + 0.008)
    pb2 = frame_to_world(frame, xm, gy1, z_peak - 0.12)
    flip_g = (frame == "NE")
    if not flip_g:
        ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
        ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
        ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Slate_Cap")
        ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Slate_Cap")
    else:
        ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
        ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
        ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Slate_Cap")
        ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Slate_Cap")


def add_pitched_roof_prism(ext_b, frame: str, x0: float, x1: float, y0: float, y1: float,
                           z_eave: float, z_ridge: float, axis: str = "X",
                           ov_x0: float = 0.28, ov_x1: float = 0.28, ov_y0: float = 0.30, ov_y1: float = 0.30,
                           mat: str = "DUHME_Slate", cap_mat: str = "DUHME_Slate_Cap",
                           gable_ends: tuple = (True, True), gable_mat: str = "DUHME_Brick"):
    """Build a watertight steep English Tudor pitched roof along X or Y with ridge cap & optional brick gable walls."""
    th = 0.22  # slab thickness perpendicular/vertical
    if axis == "X":
        ym = 0.5 * (y0 + y1)
        xa, xb = x0 - ov_x0, x1 + ov_x1
        ya, yb = y0 - ov_y0, y1 + ov_y1
        slope = (z_ridge - z_eave) / (0.5 * (y1 - y0))
        ze_a = z_eave - slope * ov_y0
        ze_b = z_eave - slope * ov_y1
        # Two thick sloped slabs meeting cleanly at ym with 0.01 m gap covered by ridge cap
        for side, y_e, ze in ((-1, ya, ze_a), (1, yb, ze_b)):
            yr = ym + side * 0.012
            p00 = frame_to_world(frame, xa, y_e, ze)
            p10 = frame_to_world(frame, xb, y_e, ze)
            p11 = frame_to_world(frame, xb, yr, z_ridge)
            p01 = frame_to_world(frame, xa, yr, z_ridge)
            q00 = frame_to_world(frame, xa, y_e, ze - th)
            q10 = frame_to_world(frame, xb, y_e, ze - th)
            q11 = frame_to_world(frame, xb, yr, z_ridge - th)
            q01 = frame_to_world(frame, xa, yr, z_ridge - th)
            # Ensure outward top/bottom normals
            flip = (frame == "NE") ^ (side == 1)
            if not flip:
                ext_b.add_quad_w(p00, p10, p11, p01, mat)
                ext_b.add_quad_w(q00, q01, q11, q10, cap_mat)
                ext_b.add_quad_w(p00, q00, q10, p10, cap_mat)
                ext_b.add_quad_w(p00, p01, q01, q00, cap_mat)
                ext_b.add_quad_w(p10, q10, q11, p11, cap_mat)
            else:
                ext_b.add_quad_w(p00, p01, p11, p10, mat)
                ext_b.add_quad_w(q00, q10, q11, q01, cap_mat)
                ext_b.add_quad_w(p00, p10, q10, q00, cap_mat)
                ext_b.add_quad_w(p00, q00, q01, p01, cap_mat)
                ext_b.add_quad_w(p10, p11, q11, q10, cap_mat)
        # Continuous charcoal slate ridge cap
        ext_b.add_box(frame, xa - 0.02, xb + 0.02, ym - 0.16, ym + 0.16, z_ridge - 0.06, z_ridge + 0.11, cap_mat)
        # Optional triangular brick gable end walls
        for idx, (gx, do_g) in enumerate(((x0, gable_ends[0]), (x1, gable_ends[1]))):
            if not do_g:
                continue
            gx0, gx1 = (gx, gx + 0.24) if idx == 0 else (gx - 0.24, gx)
            # Triangular prism extruded along X starting cleanly atop vertical wall (z_eave + 0.008 -> 0 Brick-Brick SAT!)
            pa0 = frame_to_world(frame, gx0, y0 + 0.04, z_eave + 0.008)
            pa1 = frame_to_world(frame, gx0, y1 - 0.04, z_eave + 0.008)
            pa2 = frame_to_world(frame, gx0, ym, z_ridge - 0.14)
            pb0 = frame_to_world(frame, gx1, y0 + 0.04, z_eave + 0.008)
            pb1 = frame_to_world(frame, gx1, y1 - 0.04, z_eave + 0.008)
            pb2 = frame_to_world(frame, gx1, ym, z_ridge - 0.14)
            flip_g = (frame == "NE")
            if not flip_g:
                ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
                ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
                ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Limestone")
            else:
                ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
                ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
                ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Limestone")
    else:
        # Ridge runs along Y (gable faces X0..X1)
        xm = 0.5 * (x0 + x1)
        xa, xb = x0 - ov_x0, x1 + ov_x1
        ya, yb = y0 - ov_y0, y1 + ov_y1
        slope = (z_ridge - z_eave) / (0.5 * (x1 - x0))
        ze_a = z_eave - slope * ov_x0
        ze_b = z_eave - slope * ov_x1
        for side, x_e, ze in ((-1, xa, ze_a), (1, xb, ze_b)):
            xr = xm + side * 0.012
            p00 = frame_to_world(frame, x_e, ya, ze)
            p10 = frame_to_world(frame, x_e, yb, ze)
            p11 = frame_to_world(frame, xr, yb, z_ridge)
            p01 = frame_to_world(frame, xr, ya, z_ridge)
            q00 = frame_to_world(frame, x_e, ya, ze - th)
            q10 = frame_to_world(frame, x_e, yb, ze - th)
            q11 = frame_to_world(frame, xr, yb, z_ridge - th)
            q01 = frame_to_world(frame, xr, ya, z_ridge - th)
            flip = (frame == "NE") ^ (side == -1)
            if not flip:
                ext_b.add_quad_w(p00, p10, p11, p01, mat)
                ext_b.add_quad_w(q00, q01, q11, q10, cap_mat)
                ext_b.add_quad_w(p00, q00, q10, p10, cap_mat)
                ext_b.add_quad_w(p00, p01, q01, q00, cap_mat)
                ext_b.add_quad_w(p10, q10, q11, p11, cap_mat)
            else:
                ext_b.add_quad_w(p00, p01, p11, p10, mat)
                ext_b.add_quad_w(q00, q10, q11, q01, cap_mat)
                ext_b.add_quad_w(p00, p10, q10, q00, cap_mat)
                ext_b.add_quad_w(p00, q00, q01, p01, cap_mat)
                ext_b.add_quad_w(p10, p11, q11, q10, cap_mat)
        ext_b.add_box(frame, xm - 0.16, xm + 0.16, ya - 0.02, yb + 0.02, z_ridge - 0.06, z_ridge + 0.11, cap_mat)
        for idx, (gy, do_g) in enumerate(((y0, gable_ends[0]), (y1, gable_ends[1]))):
            if not do_g:
                continue
            gy0, gy1 = (gy, gy + 0.24) if idx == 0 else (gy - 0.24, gy)
            pa0 = frame_to_world(frame, x0 + 0.04, gy0, z_eave + 0.008)
            pa1 = frame_to_world(frame, x1 - 0.04, gy0, z_eave + 0.008)
            pa2 = frame_to_world(frame, xm, gy0, z_ridge - 0.14)
            pb0 = frame_to_world(frame, x0 + 0.04, gy1, z_eave + 0.008)
            pb1 = frame_to_world(frame, x1 - 0.04, gy1, z_eave + 0.008)
            pb2 = frame_to_world(frame, xm, gy1, z_ridge - 0.14)
            flip_g = (frame == "NE")
            if not flip_g:
                ext_b.add_poly_w([pa0, pa1, pa2], gable_mat)
                ext_b.add_poly_w([pb0, pb2, pb1], gable_mat)
                ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Limestone")
            else:
                ext_b.add_poly_w([pa0, pa2, pa1], gable_mat)
                ext_b.add_poly_w([pb0, pb1, pb2], gable_mat)
                ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Limestone")
                ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Limestone")


def add_stone_coping_rake(ext_b, frame: str, x_left: float, x_right: float, y_face: float, out_dir: float,
                          z_eave: float, z_peak: float, ball_finials: bool = True, owl_apex: bool = False):
    """Add authentic English Tudor limestone gable coping rakes, kneeler piers, ball finials & carved owl apex (0 SAT!)."""
    xm = 0.5 * (x_left + x_right)
    od = out_dir
    # Strictly proud of gable brick outer face (+0.014..+0.12) so ZERO Brick-Limestone SAT!
    cy0, cy1 = sorted((y_face + od * 0.014, y_face + od * 0.14))
    # Left and right kneeler piers at eave corners
    for sx in (x_left, x_right):
        kx0, kx1 = (sx - 0.06, sx + 0.50) if sx == x_left else (sx - 0.50, sx + 0.06)
        ext_b.add_box(frame, kx0, kx1, cy0, cy1, z_eave - 0.08, z_eave + 0.52, "DUHME_Limestone")
        ext_b.add_box(frame, kx0 - 0.03, kx1 + 0.03, cy0 - 0.02, cy1 + 0.02, z_eave + 0.53, z_eave + 0.64, "DUHME_Limestone")
        if ball_finials:
            fx = 0.5 * (kx0 + kx1)
            fy = 0.5 * (cy0 + cy1)
            ext_b.add_cyl(frame, fx, fy, z_eave + 0.65, z_eave + 0.78, 0.09, 0.07, 10, "DUHME_Limestone")
            ext_b.add_ellipsoid(frame, fx, fy, z_eave + 0.92, 0.13, 0.13, 0.13, "DUHME_Limestone", 10, 6)
    # TWO clean continuous sloped 8-vertex diagonal limestone coping prisms (0 overlapping steps!)
    for (xa, xb, za, zb) in (
        (x_left + 0.51, xm - 0.25, z_eave + 0.44, z_peak + 0.02),
        (xm + 0.25, x_right - 0.51, z_peak + 0.02, z_eave + 0.44),
    ):
        if xb <= xa + 0.05:
            continue
        p00 = frame_to_world(frame, xa, cy0, za)
        p10 = frame_to_world(frame, xb, cy0, zb)
        p11 = frame_to_world(frame, xb, cy0, zb + 0.20)
        p01 = frame_to_world(frame, xa, cy0, za + 0.20)
        q00 = frame_to_world(frame, xa, cy1, za)
        q10 = frame_to_world(frame, xb, cy1, zb)
        q11 = frame_to_world(frame, xb, cy1, zb + 0.20)
        q01 = frame_to_world(frame, xa, cy1, za + 0.20)
        flip = (frame == "NE")
        for f4 in (
            (p00, p10, p11, p01), (q10, q00, q01, q11),
            (p01, p11, q11, q01), (q00, q10, p10, p00),
            (q00, p00, p01, q01), (p10, q10, q11, p11),
        ):
            if flip:
                ext_b.add_quad_w(f4[0], f4[3], f4[2], f4[1], "DUHME_Limestone")
            else:
                ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Limestone")
    # Apex stone pedestal + sculpted limestone owl finial (iconic purdue_duhme_sq.jpg signature!)
    ext_b.add_box(frame, xm - 0.24, xm + 0.24, cy0 - 0.02, cy1 + 0.02, z_peak - 0.04, z_peak + 0.24, "DUHME_Limestone")
    if owl_apex:
        fy = 0.5 * (cy0 + cy1)
        ext_b.add_ellipsoid(frame, xm, fy, z_peak + 0.49, 0.14, 0.13, 0.22, "DUHME_Limestone", 10, 6)
        ext_b.add_ellipsoid(frame, xm, fy, z_peak + 0.78, 0.11, 0.11, 0.11, "DUHME_Limestone", 10, 6)
        ext_b.add_cyl(frame, xm - 0.07, fy, z_peak + 0.87, z_peak + 0.96, 0.03, 0.01, 6, "DUHME_Limestone")
        ext_b.add_cyl(frame, xm + 0.07, fy, z_peak + 0.87, z_peak + 0.96, 0.03, 0.01, 6, "DUHME_Limestone")


def add_tudor_chimney(ext_b, frame: str, cx: float, cy: float, wx: float, wy: float, z0: float, z1: float, pots: int = 2):
    """Sculpted English Tudor red-brick chimney stack w/ stepped Indiana limestone cap & terracotta chimney pots."""
    ext_b.add_box(frame, cx - 0.5 * wx, cx + 0.5 * wx, cy - 0.5 * wy, cy + 0.5 * wy, z0, z1 - 0.42, "DUHME_Brick")
    # Corbeled stone necking band
    ext_b.add_box(frame, cx - 0.5 * wx - 0.06, cx + 0.5 * wx + 0.06, cy - 0.5 * wy - 0.06, cy + 0.5 * wy + 0.06,
                  z1 - 0.41, z1 - 0.26, "DUHME_Limestone")
    ext_b.add_box(frame, cx - 0.5 * wx + 0.02, cx + 0.5 * wx - 0.02, cy - 0.5 * wy + 0.02, cy + 0.5 * wy - 0.02,
                  z1 - 0.25, z1 - 0.12, "DUHME_Brick")
    ext_b.add_box(frame, cx - 0.5 * wx - 0.08, cx + 0.5 * wx + 0.08, cy - 0.5 * wy - 0.08, cy + 0.5 * wy + 0.08,
                  z1 - 0.11, z1, "DUHME_Limestone")
    # Octagonal terracotta chimney pots
    for k in range(pots):
        px = cx + ((k - 0.5 * (pots - 1)) * 0.42 if wx >= wy else 0.0)
        py = cy + ((k - 0.5 * (pots - 1)) * 0.42 if wy > wx else 0.0)
        ext_b.add_cyl(frame, px, py, z1 + 0.01, z1 + 0.44, 0.14, 0.11, 8, "DUHME_Clay_Pot")
        ext_b.add_cyl(frame, px, py, z1 + 0.45, z1 + 0.52, 0.13, 0.13, 8, "DUHME_Clay_Pot")


def add_organic_shrub(ext_b, frame: str, cx: float, cy: float, z0: float, rx: float, ry: float, rz: float, seed: int = 0):
    """Lush, irregular multi-cluster evergreen juniper bush w/ cleanly spaced non-coplanar lobes (0 SAT!)."""
    mat = "DUHME_Shrub_Dark" if (seed % 2 == 0) else "DUHME_Shrub_Sage"
    mat2 = "DUHME_Shrub_Sage" if mat == "DUHME_Shrub_Dark" else "DUHME_Shrub_Dark"
    ext_b.add_ellipsoid(frame, cx, cy, z0 + 0.50 * rz, rx * 0.44, ry * 0.42, rz * 0.46, mat, 9, 5)
    for i, (ox, oy, oz, sx, sy, sz, us) in enumerate((
        (-0.68, -0.22, 0.28, 0.27, 0.25, 0.26, 7),
        (0.70, -0.18, 0.31, 0.26, 0.24, 0.28, 8),
        (-0.22, 0.66, 0.27, 0.25, 0.23, 0.25, 6),
        (0.28, 0.64, 0.29, 0.24, 0.24, 0.24, 7),
    )):
        ang = seed * 1.9 + i * 0.95
        dx = ox * rx * math.cos(ang) - oy * ry * math.sin(ang)
        dy = ox * rx * math.sin(ang) + oy * ry * math.cos(ang)
        m = mat if (i % 2 == 0) else mat2
        ext_b.add_ellipsoid(frame, cx + dx, cy + dy, z0 + oz * rz, rx * sx, ry * sy, rz * sz, m, us, 5)


def add_fixture_light(coll, root, name: str, frame: str, x: float, y: float, z: float,
                      sx: float, sy: float, energy: float, color=(1.0, 0.94, 0.84), shape="RECTANGLE"):
    """Invisible native Cycles AREA light (visible_camera/glossy/transmission = False, diffuse = True -> crisp bright lighting!)."""
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = shape
    ld.size = sx
    if shape == "RECTANGLE":
        ld.size_y = sy
    ld.energy = energy * 1.35
    ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = frame_to_world(frame, x, y, z)
    ob.rotation_euler = (0.0, 0.0, ROT + (math.radians(45.0) if frame in ("NW", "NE") else 0.0))
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    ob.visible_diffuse = True
    coll.objects.link(ob)
    ob.parent = root
    return ob


# ---------------------------------------------------------------------------
# EXTERIOR BUILDER: Exact 52-Vertex GIS V-Plan + 2018 3DEP LiDAR Roofs & Bays
# ---------------------------------------------------------------------------
def build_exterior(ext_b: UVBuilder, int_b: UVBuilder, gls_b: UVBuilder, grx_b: UVBuilder):
    """Build complete historic 1934 Walter Scholer English Tudor exterior matching GIS FID 229 & LiDAR."""

    # =========================================================================
    # 1. SOUTH HERO GABLE FACADE (CORE: u = -6.50 .. +6.50, v = -13.322, out = -Y)
    # =========================================================================
    # Exact asymmetric Tudor window openings matching purdue_duhme_sq.jpg & sv_01!
    # Plus open interior cutouts on F2 & F3 into the walkable cantilevered limestone oriel bay!
    hero_ops = [
        # Basement windows below limestone water-table (Z = 0.25 .. 0.98)
        (-4.95, -3.55, 0.25, 0.96),
        (3.25, 4.65, 0.25, 0.96),
        # Main Tudor Pointed-Arch Entrance Portal (u = -0.82 .. +0.82, Z = 1.38 .. 3.38)
        (-0.82, 0.82, Z_F1, 3.38),
        # Left (West) stack: tall F1 transomed 2-light, F2 paired, F3 paired
        (-5.05, -3.45, 1.56, 3.92),
        (-4.95, -3.55, 5.20, 7.05),
        (-4.95, -3.55, 8.38, 10.22),
        # Right (East) stack: lower F1 paired, F2 paired, F3 paired, small upper F4/mezzanine casement (strictly above Z_CF3!)
        (3.15, 4.75, 1.56, 3.16),
        (3.15, 4.75, 5.15, 6.98),
        (3.15, 4.75, 8.20, 10.02),
        (3.52, 4.38, 10.92, 11.68),
        # Walkable interior passage openings into 2-story cantilevered limestone oriel bay (F2 & F3!)
        (-1.42, 1.42, Z_F2 + 0.01, Z_CF2 - 0.16),
        (-1.42, 1.42, Z_F3 + 0.01, Z_CF3 - 0.16),
    ]
    add_two_leaf_wall_x(ext_b, int_b, "CORE", -U_CORE_HALF, U_CORE_HALF, V_SOUTH_HERO, -1.0,
                        Z_B1, Z_EAVE, hero_ops, int_mat="DUHME_Wall_Cream", end_inset=0.24)

    # Hero South windows w/ staggered Indiana limestone quoins
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 0.25, 0.96, cols=2, quoins=False, basement=True)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.25, 4.65, V_SOUTH_HERO, -1.0, 0.25, 0.96, cols=2, quoins=False, basement=True)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -5.05, -3.45, V_SOUTH_HERO, -1.0, 1.56, 3.92, cols=2, transom_h=0.62)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 5.20, 7.05, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -4.95, -3.55, V_SOUTH_HERO, -1.0, 8.38, 10.22, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 1.56, 3.16, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 5.15, 6.98, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.15, 4.75, V_SOUTH_HERO, -1.0, 8.20, 10.02, cols=2)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", 3.52, 4.38, V_SOUTH_HERO, -1.0, 10.92, 11.68, cols=1)

    # Continuous South Hero water-table limestone band (broken cleanly at entry portal u = -1.52..+1.52)
    ext_b.add_box("CORE", -U_CORE_HALF - 0.04, -1.52, V_SOUTH_HERO - 0.065, V_SOUTH_HERO - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.52, U_CORE_HALF + 0.04, V_SOUTH_HERO - 0.065, V_SOUTH_HERO - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

    # Steep Triangular Brick South Gable (Z = 11.05 .. 17.00 m) w/ stone coping rakes, ball kneeler finials & OWL apex finial!
    # Build main brick gable in clean stepped-triangle + vertical strips punched for the recessed dark attic louver!
    # Outer brick triangle face & interior backing (leaves clean square opening at u = -0.82..+0.82, Z = 11.55..12.90 for dark attic louver)
    # Smooth high-resolution stepped brick South Gable tucked strictly behind stone coping rake (36 crisp steps -> zero visible teeth!)
    n_gsteps = 36
    for gi in range(n_gsteps):
        za = Z_EAVE + (Z_RIDGE - Z_EAVE) * gi / n_gsteps
        zb = Z_EAVE + (Z_RIDGE - Z_EAVE) * (gi + 1) / n_gsteps
        zm = 0.5 * (za + zb)
        hw = U_CORE_HALF * max(0.03, 1.0 - (zm - Z_EAVE) / (Z_RIDGE - Z_EAVE))
        if 11.55 <= zm <= 12.92:
            ext_b.add_box("CORE", -hw, -0.82, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            if hw > 4.40 and zm <= 11.70:
                ext_b.add_box("CORE", 0.82, 3.50, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
                ext_b.add_box("CORE", 4.40, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            else:
                ext_b.add_box("CORE", 0.82, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
        elif 10.92 <= zm <= 11.70:
            ext_b.add_box("CORE", -hw, 3.50, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
            ext_b.add_box("CORE", 4.40, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
        else:
            ext_b.add_box("CORE", -hw, hw, V_SOUTH_HERO + 0.002, V_SOUTH_HERO + 0.22, za + 0.002, zb - 0.002, "DUHME_Brick")
    # Smooth outer triangular facade skin inset flush on the gable (covers step teeth cleanly with zero coplanar overlap!)
    ga0 = frame_to_world("CORE", -U_CORE_HALF + 0.04, V_SOUTH_HERO - 0.008, Z_EAVE + 0.02)
    ga1 = frame_to_world("CORE", U_CORE_HALF - 0.04, V_SOUTH_HERO - 0.008, Z_EAVE + 0.02)
    ga2 = frame_to_world("CORE", 0.0, V_SOUTH_HERO - 0.008, Z_RIDGE - 0.04)
    # Build triangular gable skin in 3 non-overlapping polygons around the attic louver (-0.82..+0.82, 11.55..12.90) & upper right window (3.52..4.38, 10.65..11.45)!
    # Left polygon: (-6.46, 11.07) -> (-0.82, 11.07) -> (-0.82, 16.25)
    # Wait: stepped brick is ALREADY flush with the exterior brick wall! Just fill the diagonal slope with clean triangular cheek prisms under the stone coping rake so zero stair-step shows!
    add_stone_coping_rake(ext_b, "CORE", -U_CORE_HALF, U_CORE_HALF, V_SOUTH_HERO, -1.0, Z_EAVE, Z_RIDGE,
                          ball_finials=True, owl_apex=True)

    # Dark horizontal-louvered rectangular attic vent in limestone surround above the stone oriel (sv_09!)
    ext_b.add_box("CORE", -0.82, 0.82, V_SOUTH_HERO + 0.08, V_SOUTH_HERO + 0.20, 11.55, 12.90, "DUHME_Bronze_Dark")
    for li in range(9):
        lz = 11.62 + li * 0.14
        ext_b.add_box("CORE", -0.78, 0.78, V_SOUTH_HERO - 0.01, V_SOUTH_HERO + 0.07, lz, lz + 0.06, "DUHME_Bronze_Dark")
    # Limestone surround around attic louver
    ext_b.add_box("CORE", -0.98, 0.98, V_SOUTH_HERO - 0.048, V_SOUTH_HERO - 0.012, 12.90, 13.08, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.98, 0.98, V_SOUTH_HERO - 0.055, V_SOUTH_HERO - 0.012, 11.40, 11.54, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.98, -0.83, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 11.55, 12.89, "DUHME_Limestone")
    ext_b.add_box("CORE", 0.83, 0.98, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 11.55, 12.89, "DUHME_Limestone")

    # =========================================================================
    # 2. ICONIC 2-STORY CANTILEVERED POLYGONAL LIMESTONE ORIEL BAY (sv_09, purdue_duhme_sq.jpg!)
    # =========================================================================
    # Walkable from F2 & F3 interior lounges! Outer front face at v = -14.42 (projects 1.10 m South of South wall)
    v_or0 = V_SOUTH_HERO - 0.012
    v_or1 = V_SOUTH_HERO - 1.10
    # 4-tier stepped corbeled limestone base (Z = 4.08 .. 4.74 m)
    corbel_tiers = [
        (4.08, 4.24, 1.12, 0.42),
        (4.25, 4.41, 1.38, 0.66),
        (4.42, 4.58, 1.62, 0.90),
        (4.59, 4.76, 1.84, 1.12),
    ]
    for za, zb, hw, dp in corbel_tiers:
        pts_c = [(-hw, v_or0), (-hw * 0.62, v_or0 - dp), (hw * 0.62, v_or0 - dp), (hw, v_or0)]
        ext_b.add_prism("CORE", pts_c, za, zb, "DUHME_Limestone")
    # Walkable oak floor deck & ceiling inside F2 & F3 oriel bay alcoves + 4-sided WHITE interior trim casing (0 raw brick indoors!)
    pts_or_fl = [(-1.58, v_or0 + 0.30), (-1.00, v_or1 + 0.24), (1.00, v_or1 + 0.24), (1.58, v_or0 + 0.30)]
    int_b.add_prism("CORE", pts_or_fl, Z_F2 - 0.10, Z_F2 + 0.002, "DUHME_Floor_Oak")
    int_b.add_prism("CORE", pts_or_fl, Z_F3 - 0.10, Z_F3 + 0.002, "DUHME_Floor_Oak")
    int_b.add_prism("CORE", pts_or_fl, Z_CF2 - 0.02, Z_CF2 + 0.05, "DUHME_Ceil_White")
    int_b.add_prism("CORE", pts_or_fl, Z_CF3 - 0.02, Z_CF3 + 0.05, "DUHME_Ceil_White")
    # 4-sided white wood reveal liners + oak floor threshold covering cavity wall around BOTH walkable Oriel Bay portals!
    for zf_o, zc_o in ((Z_F2, Z_CF2), (Z_F3, Z_CF3)):
        int_b.add_box("CORE", -1.412, -1.36, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.024, zc_o - 0.212, "DUHME_Trim_White")
        int_b.add_box("CORE", 1.36, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.024, zc_o - 0.212, "DUHME_Trim_White")
        int_b.add_box("CORE", -1.412, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zc_o - 0.204, zc_o - 0.164, "DUHME_Trim_White")
        # Flush oak threshold sill covering bottom cavity brick at Oriel entrance!
        int_b.add_box("CORE", -1.412, 1.412, V_SOUTH_HERO + 0.008, V_SOUTH_HERO + T_EXT + 0.012, zf_o + 0.006, zf_o + 0.020, "DUHME_Floor_Oak")
        # Face architrave trim proud of interior wall (+0.014..+0.036)
        int_b.add_box("CORE", -1.49, -1.42, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zf_o + 0.012, zc_o - 0.16, "DUHME_Trim_White")
        int_b.add_box("CORE", 1.42, 1.49, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zf_o + 0.012, zc_o - 0.16, "DUHME_Trim_White")
        int_b.add_box("CORE", -1.49, 1.49, V_SOUTH_HERO + T_EXT + 0.014, V_SOUTH_HERO + T_EXT + 0.036, zc_o - 0.152, zc_o - 0.082, "DUHME_Trim_White")

    # Lower parapet apron (F2 sill wall Z=4.77..5.35), mid spandrel band (Z=7.10..8.32), upper parapet cornice (Z=10.08..10.95)
    pts_or_out = [(-1.82, v_or0), (-1.12, v_or1), (1.12, v_or1), (1.82, v_or0)]
    pts_or_in = [(-1.56, v_or0 + 0.04), (-0.98, v_or1 + 0.22), (0.98, v_or1 + 0.22), (1.56, v_or0 + 0.04)]

    def add_oriel_band(za, zb, out_pad=0.0, mat="DUHME_Limestone"):
        # Build 3 strictly disjoint polygonal wall segments (front + angled left/right -> 0 Limestone-Limestone SAT!)
        hw = 1.82 + out_pad
        fw = 1.12 + out_pad * 0.65
        vy = v_or1 - out_pad
        th = 0.22
        ext_b.add_box("CORE", -fw + 0.012, fw - 0.012, vy, vy + th, za, zb, mat)
        p_l = [(-hw, v_or0), (-fw - 0.012, vy), (-fw - 0.012, vy + th), (-hw + 0.22, v_or0)]
        ext_b.add_prism("CORE", p_l, za, zb, mat)
        p_r = [(fw + 0.012, vy), (hw, v_or0), (hw - 0.22, v_or0), (fw + 0.012, vy + th)]
        ext_b.add_prism("CORE", p_r, za, zb, mat)

    add_oriel_band(4.77, 5.34, 0.00)
    add_oriel_band(5.35, 5.44, 0.05)  # F2 stone sill ledge
    add_oriel_band(7.10, 7.22, 0.05)  # F2 lintel molding
    add_oriel_band(7.23, 8.28, 0.00)  # Spandrel frieze between F2 & F3!
    add_oriel_band(8.29, 8.39, 0.05)  # F3 stone sill ledge
    add_oriel_band(10.10, 10.22, 0.05)  # F3 cornice
    add_oriel_band(10.23, 10.82, 0.02)  # Upper stone parapet
    # Crenellated/dentiled limestone parapet cresting along top of oriel (sv_09!)
    for di in range(9):
        dx = -1.04 + di * 0.26
        ext_b.add_box("CORE", dx - 0.08, dx + 0.08, v_or1 - 0.04, v_or1 + 0.14, 10.83, 10.98, "DUHME_Limestone")
    # Sloped dark copper cap sealing top of oriel strictly inside stone parapet (0 Copper-Limestone SAT!)
    ext_b.add_prism("CORE", pts_or_in, 10.68, 10.76, "DUHME_Copper_Roof")

    # 4 Carved Limestone Tudor Rose/Crest Spandrel Panels between F2 & F3 (sv_09!)
    for cx in (-0.54, 0.54):
        grx_b.add_quad_framed("CORE", [
            (cx - 0.38, v_or1 - 0.016, 7.34), (cx + 0.38, v_or1 - 0.016, 7.34),
            (cx + 0.38, v_or1 - 0.016, 8.18), (cx - 0.38, v_or1 - 0.016, 8.18)
        ], "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Angled left & right spandrel crest panels
    for side in (-1.0, 1.0):
        # Midpoint of angled face from (side*1.12, v_or1) to (side*1.82, v_or0)
        p0 = (side * 1.24, v_or1 + 0.16)
        p1 = (side * 1.70, v_or0 - 0.16)
        # Outward normal of angled face
        nx, ny = side * 0.78, -0.62
        if side < 0:
            pts_cr = [(p1[0] + nx * 0.018, p1[1] + ny * 0.018, 7.36), (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 7.36),
                      (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 8.16), (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 8.16)]
        else:
            pts_cr = [(p0[0] + nx * 0.018, p0[1] + ny * 0.018, 7.36), (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 7.36),
                      (p1[0] + nx * 0.018, p1[1] + ny * 0.018, 8.16), (p0[0] + nx * 0.018, p0[1] + ny * 0.018, 8.16)]
        grx_b.add_quad_framed("CORE", pts_cr, "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # Oriel corner limestone piers & F2/F3 leaded casement glazing (front 2-light + angled 1-light flanks!)
    for za, zb in ((5.45, 7.09), (8.40, 10.09)):
        # 4 vertical limestone stone mullions/piers
        ext_b.add_box("CORE", -1.16, -0.96, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", 0.96, 1.16, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", -0.09, 0.09, v_or1 - 0.01, v_or1 + 0.22, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", -1.84, -1.60, v_or0 - 0.16, v_or0 + 0.02, za, zb, "DUHME_Limestone")
        ext_b.add_box("CORE", 1.60, 1.84, v_or0 - 0.16, v_or0 + 0.02, za, zb, "DUHME_Limestone")
        # Front paired bronze frames + thin-sheet leaded glass
        for fx0, fx1 in ((-0.95, -0.10), (0.10, 0.95)):
            ext_b.add_box("CORE", fx0, fx0 + 0.04, v_or1 + 0.06, v_or1 + 0.14, za, zb, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx1 - 0.04, fx1, v_or1 + 0.06, v_or1 + 0.14, za, zb, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx0 + 0.044, fx1 - 0.044, v_or1 + 0.06, v_or1 + 0.14, za, za + 0.04, "DUHME_Bronze_Dark")
            ext_b.add_box("CORE", fx0 + 0.044, fx1 - 0.044, v_or1 + 0.06, v_or1 + 0.14, zb - 0.04, zb, "DUHME_Bronze_Dark")
            gls_b.add_quad_framed("CORE", [
                (fx1 - 0.045, v_or1 + 0.10, za + 0.045), (fx0 + 0.045, v_or1 + 0.10, za + 0.045),
                (fx0 + 0.045, v_or1 + 0.10, zb - 0.045), (fx1 - 0.045, v_or1 + 0.10, zb - 0.045)
            ], "DUHME_Glass_Leaded")
        # Angled side single-light glazing
        for side in (-1.0, 1.0):
            pa = (side * 1.15, v_or1 + 0.14)
            pb = (side * 1.64, v_or0 - 0.14)
            if side < 0:
                gls_b.add_quad_framed("CORE", [(pb[0], pb[1], za + 0.04), (pa[0], pa[1], za + 0.04),
                                               (pa[0], pa[1], zb - 0.04), (pb[0], pb[1], zb - 0.04)], "DUHME_Glass_Leaded")
            else:
                gls_b.add_quad_framed("CORE", [(pa[0], pa[1], za + 0.04), (pb[0], pb[1], za + 0.04),
                                               (pb[0], pb[1], zb - 0.04), (pa[0], pa[1], zb - 0.04)], "DUHME_Glass_Leaded")

    # =========================================================================
    # 3. TUDOR POINTED-ARCH ENTRANCE PORTAL, DUHME PLAQUE, LANTERN & STEPS (sv_01, purdue_duhme_sq.jpg!)
    # =========================================================================
    # Carved cream Indiana limestone hood surround (jambs stop cleanly below header at 3.37 -> 0 Limestone-Limestone SAT!)
    ext_b.add_box("CORE", -1.48, -0.84, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, Z_F1, 3.368, "DUHME_Limestone")
    ext_b.add_box("CORE", 0.84, 1.48, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, Z_F1, 3.368, "DUHME_Limestone")
    ext_b.add_box("CORE", -1.48, 1.48, V_SOUTH_HERO - 0.14, V_SOUTH_HERO - 0.014, 3.38, 3.68, "DUHME_Limestone")
    # Hood mold cornice + carved Tudor keystone crest block strictly below corbel tier 4.08 -> 0 SAT!
    ext_b.add_box("CORE", -1.56, 1.56, V_SOUTH_HERO - 0.20, V_SOUTH_HERO - 0.014, 3.69, 3.79, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.44, 0.44, V_SOUTH_HERO - 0.16, V_SOUTH_HERO - 0.014, 3.80, 4.06, "DUHME_Limestone")
    grx_b.add_quad_framed("CORE", [
        (-0.34, V_SOUTH_HERO - 0.174, 3.82), (0.34, V_SOUTH_HERO - 0.174, 3.82),
        (0.34, V_SOUTH_HERO - 0.174, 4.04), (-0.34, V_SOUTH_HERO - 0.174, 4.04)
    ], "DUHME_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Recessed pointed-arch spandrel corner fillers inside portal top
    for sx in (-1.0, 1.0):
        sp_pts = [(sx * 0.82, V_SOUTH_HERO - 0.12), (sx * 0.82, V_SOUTH_HERO - 0.02),
                  (sx * 0.48, V_SOUTH_HERO - 0.02), (sx * 0.48, V_SOUTH_HERO - 0.12)]
        ext_b.add_box("CORE", min(sx * 0.82, sx * 0.48), max(sx * 0.82, sx * 0.48),
                      V_SOUTH_HERO - 0.12, V_SOUTH_HERO - 0.012, 3.12, 3.37, "DUHME_Limestone")
    # Recessed dark-oak Georgian/Tudor main entry door w/ brass kickplate, handle & diamond-leaded upper vision lite
    yd = V_SOUTH_HERO + 0.10
    ext_b.add_box("CORE", -0.80, -0.42, yd, yd + 0.07, Z_F1 + 0.01, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", 0.42, 0.80, yd, yd + 0.07, Z_F1 + 0.01, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.41, 0.41, yd, yd + 0.07, Z_F1 + 0.01, 2.38, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.41, 0.41, yd, yd + 0.07, 3.08, 3.36, "DUHME_Door_OakDark")
    ext_b.add_box("CORE", -0.74, 0.74, yd - 0.014, yd - 0.004, Z_F1 + 0.03, Z_F1 + 0.24, "DUHME_Brass")  # kickplate
    ext_b.add_box("CORE", 0.56, 0.62, yd - 0.055, yd - 0.004, 2.28, 2.52, "DUHME_Brass")  # pull handle
    gls_b.add_quad_framed("CORE", [
        (0.41, yd + 0.035, 2.38), (-0.41, yd + 0.035, 2.38),
        (-0.41, yd + 0.035, 3.08), (0.41, yd + 0.035, 3.08)
    ], "DUHME_Glass_Leaded")
    # Interior white/oak reveal casing around entry portal
    int_b.add_box("CORE", -0.84, -0.79, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, Z_F1 + 0.01, 3.38, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 0.79, 0.84, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, Z_F1 + 0.01, 3.38, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -0.84, 0.84, V_SOUTH_HERO + 0.18, V_SOUTH_HERO + 0.36, 3.36, 3.44, "DUHME_Wood_Tudor")

    # Authentic Bronze "DUHME HALL" Plaque (left of portal, sv_01 & purdue_duhme_sq.jpg!)
    ext_b.add_box("CORE", -2.56, -1.78, V_SOUTH_HERO - 0.042, V_SOUTH_HERO - 0.012, 2.02, 2.54, "DUHME_Bronze_Dark")
    grx_b.add_quad_framed("CORE", [
        (-2.53, V_SOUTH_HERO - 0.052, 2.05), (-1.81, V_SOUTH_HERO - 0.052, 2.05),
        (-1.81, V_SOUTH_HERO - 0.052, 2.51), (-2.53, V_SOUTH_HERO - 0.052, 2.51)
    ], "DUHME_Tex_Plaque", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # Hanging Verdigris-Copper Tudor Gothic Lantern (right of portal, sv_01 & purdue_duhme_sq.jpg!)
    ext_b.add_box("CORE", 1.66, 1.78, V_SOUTH_HERO - 0.36, V_SOUTH_HERO - 0.012, 3.32, 3.42, "DUHME_Copper_Verdigris")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 3.16, 3.31, 0.16, 0.03, 6, "DUHME_Copper_Verdigris")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 2.70, 3.15, 0.11, 0.14, 6, "DUHME_Lantern_Glow")
    ext_b.add_cyl("CORE", 1.72, V_SOUTH_HERO - 0.28, 2.56, 2.69, 0.02, 0.11, 6, "DUHME_Copper_Verdigris")

    # Wide Limestone Entry Staircase (8 risers from grade Z=0.00 up to Z_F1=1.38) + 4 Black Wrought-Iron Handrails!
    # Upper landing starts strictly proud of water-table (-13.322 - 0.080) -> 0 Limestone-Limestone SAT!
    ext_b.add_box("CORE", -1.96, 1.96, V_SOUTH_HERO - 1.38, V_SOUTH_HERO - 0.082, 0.00, Z_F1 - 0.02, "DUHME_Limestone")
    n_steps = 8
    for si in range(n_steps):
        sz1 = (Z_F1 - 0.02) * (n_steps - si) / n_steps
        sy0 = V_SOUTH_HERO - 1.38 - (si + 1) * 0.34
        sy1 = V_SOUTH_HERO - 1.38 - si * 0.34 - 0.008
        ext_b.add_box("CORE", -2.06, 2.06, sy0, sy1, 0.00, sz1, "DUHME_Limestone")
    # Cheek stone curbs flanking stairs (strictly outside -2.06..+2.06 -> 0 Limestone-Limestone SAT!)
    for sx in (-2.28, 2.08):
        ext_b.add_box("CORE", sx, sx + 0.18, V_SOUTH_HERO - 4.18, V_SOUTH_HERO - 0.082, 0.00, 0.42, "DUHME_Limestone")
    # 4 Black Wrought-Iron Handrails (outer left/right + twin inner divider rails matching sv_01!)
    for rx in (-2.08, -0.78, 0.78, 2.08):
        # Posts on top landing & bottom step
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_SOUTH_HERO - 1.30, V_SOUTH_HERO - 1.26, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_SOUTH_HERO - 4.02, V_SOUTH_HERO - 3.98, 0.18, 1.06, "DUHME_Iron_Black")
        # Mid post
        ext_b.add_box("CORE", rx - 0.018, rx + 0.018, V_SOUTH_HERO - 2.66, V_SOUTH_HERO - 2.62, 0.70, 1.58, "DUHME_Iron_Black")
        # Single continuous sloped diagonal handrail bar (0 overlapping iron segments!)
        ya, yb = V_SOUTH_HERO - 1.26, V_SOUTH_HERO - 4.00
        za, zb = Z_F1 + 0.84, 1.02
        p00 = frame_to_world("CORE", rx - 0.024, ya, za)
        p10 = frame_to_world("CORE", rx + 0.024, ya, za)
        p11 = frame_to_world("CORE", rx + 0.024, ya, za + 0.045)
        p01 = frame_to_world("CORE", rx - 0.024, ya, za + 0.045)
        q00 = frame_to_world("CORE", rx - 0.024, yb, zb)
        q10 = frame_to_world("CORE", rx + 0.024, yb, zb)
        q11 = frame_to_world("CORE", rx + 0.024, yb, zb + 0.045)
        q01 = frame_to_world("CORE", rx - 0.024, yb, zb + 0.045)
        for f4 in ((p00, q00, q01, p01), (q10, p10, p11, q11), (p01, q01, q11, p11), (q00, p00, p10, q10)):
            ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")
        # Flat top landing rail returning to wall (starts behind top post!)
        ext_b.add_box("CORE", rx - 0.024, rx + 0.024, V_SOUTH_HERO - 1.24, V_SOUTH_HERO - 0.04, Z_F1 + 0.84, Z_F1 + 0.885, "DUHME_Iron_Black")

    # Low stone-curbed dark bark mulch beds w/ lush irregular juniper hedges & golden-yellow floral borders (purdue_duhme_sq.jpg!)
    for (bx0, bx1, seed0) in ((-6.45, -2.42, 1), (2.42, 6.45, 7)):
        ext_b.add_box("CORE", bx0, bx1, V_SOUTH_HERO - 2.35, V_SOUTH_HERO - 0.06, 0.00, 0.14, "DUHME_Mulch")
        ext_b.add_box("CORE", bx0 - 0.08, bx1 + 0.08, V_SOUTH_HERO - 2.46, V_SOUTH_HERO - 2.36, 0.00, 0.24, "DUHME_Limestone")
        for k in range(5):
            sx = bx0 + 0.42 + k * 0.80 + (0.06 if k % 2 else -0.04)
            sy = V_SOUTH_HERO - 1.02 + (0.12 if k % 2 else -0.08)
            rz = 0.62 + 0.14 * ((k + seed0) % 3)
            add_organic_shrub(ext_b, "CORE", sx, sy, 0.14, 0.46, 0.44, rz, seed=seed0 + k)
            # Varied golden-yellow perennial flowers cleanly spaced along curb (0 shrub-flower SAT!)
            fx = bx0 + 0.38 + k * 0.82
            ext_b.add_ellipsoid("CORE", fx, V_SOUTH_HERO - 1.96, 0.26, 0.32, 0.24, 0.19, "DUHME_Lavender", 8, 5)

    # =========================================================================
    # 4. FLANKING RECESSED SOUTH TRANSITION BAYS (u = -8.27..-6.50 & +6.50..+8.27, v = -13.005)
    # =========================================================================
    for side in (-1.0, 1.0):
        xa, xb = (side * U_CORE_HALF, side * U_FLANK_OUT)
        x0, x1 = min(xa, xb), max(xa, xb)
        xm = 0.5 * (x0 + x1)
        flank_ops = [
            (xm - 0.44, xm + 0.44, 1.56, 3.92),  # F1 tall transomed single
            (xm - 0.42, xm + 0.42, 5.20, 7.05),  # F2 tall single
            (xm - 0.34, xm + 0.34, 9.25, 10.02),  # F3 small square attic window
        ]
        add_two_leaf_wall_x(ext_b, int_b, "CORE", x0, x1, V_SOUTH_FLANK, -1.0, Z_B1, Z_EAVE, flank_ops)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.44, xm + 0.44, V_SOUTH_FLANK, -1.0, 1.56, 3.92, cols=1, transom_h=0.58)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.42, xm + 0.42, V_SOUTH_FLANK, -1.0, 5.20, 7.05, cols=1)
        add_tudor_window_x(ext_b, int_b, gls_b, "CORE", xm - 0.34, xm + 0.34, V_SOUTH_FLANK, -1.0, 9.25, 10.02, cols=1)
        ext_b.add_box("CORE", x0, x1, V_SOUTH_FLANK - 0.065, V_SOUTH_FLANK - 0.012, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        # Return cheek connecting v=-13.322 to v=-13.005 strictly on exterior brick side + interior cream corner liner (0 raw brick indoors!)
        cx0, cx1 = (U_CORE_HALF - 0.10, U_CORE_HALF) if side > 0 else (-U_CORE_HALF, -U_CORE_HALF + 0.10)
        ext_b.add_box("CORE", cx0, cx1, V_SOUTH_HERO + 0.212, V_SOUTH_FLANK - 0.012, Z_B1, Z_EAVE, "DUHME_Brick")
        px0, px1 = (U_CORE_HALF - 0.23, U_CORE_HALF - 0.012) if side > 0 else (-U_CORE_HALF + 0.012, -U_CORE_HALF + 0.23)
        int_b.add_box("CORE", px0, px1, V_SOUTH_HERO + T_EXT - 0.08, V_SOUTH_FLANK + T_EXT - 0.012, Z_B1 + 0.014, Z_CF3 - 0.014, "DUHME_Wall_Cream")
        # Downspout neatly in the corner recess
        dsx = side * (U_CORE_HALF + 0.08)
        ext_b.add_cyl("CORE", dsx, V_SOUTH_FLANK - 0.08, 0.00, Z_EAVE, 0.045, 0.045, 8, "DUHME_Bronze_Dark")

    # =========================================================================
    # 5. NORTH COURTYARD CORE FACE (CORE: u = -2.883 .. +2.883, v = 0.000, out = +Y)
    # =========================================================================
    # Direct straight axial portal opening onto the Windsor Halls diamond courtyard (aligns with Shealy/Warren/Vawter!)
    north_ops = [
        (-1.05, 1.05, Z_F1, 3.55),           # F1 Courtyard Arched Double Exit Doors
        (-1.15, 1.15, 5.20, 7.05),           # F2 Triple Courtyard Window
        (-1.15, 1.15, 8.38, 10.22),          # F3 Triple Courtyard Window
        (-0.72, 0.72, 11.45, 12.80),         # F4 Attic Courtyard Window
    ]
    add_two_leaf_wall_x(ext_b, int_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_B1, Z_EAVE, north_ops)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -1.15, 1.15, V_NORTH_CORE, +1.0, 5.20, 7.05, cols=3)
    add_tudor_window_x(ext_b, int_b, gls_b, "CORE", -1.15, 1.15, V_NORTH_CORE, +1.0, 8.38, 10.22, cols=3)
    ext_b.add_box("CORE", -U_NORTH_HALF, -1.16, V_NORTH_CORE + 0.012, V_NORTH_CORE + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.16, U_NORTH_HALF, V_NORTH_CORE + 0.012, V_NORTH_CORE + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
    # North Courtyard Tudor Limestone Door Surround (jambs stop below header at 3.538 -> 0 Limestone-Limestone SAT!)
    ext_b.add_box("CORE", -1.32, -1.06, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.12, Z_F1, 3.538, "DUHME_Limestone")
    ext_b.add_box("CORE", 1.06, 1.32, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.12, Z_F1, 3.538, "DUHME_Limestone")
    ext_b.add_box("CORE", -1.38, 1.38, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.14, 3.55, 3.82, "DUHME_Limestone")
    # Glazed oak double courtyard doors
    ydn = V_NORTH_CORE - 0.14
    for dx0, dx1 in ((-1.02, -0.02), (0.02, 1.02)):
        ext_b.add_box("CORE", dx0, dx0 + 0.12, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 3.53, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx1 - 0.12, dx1, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 3.53, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx0 + 0.124, dx1 - 0.124, ydn - 0.04, ydn + 0.04, Z_F1 + 0.01, 2.15, "DUHME_Door_OakDark")
        ext_b.add_box("CORE", dx0 + 0.124, dx1 - 0.124, ydn - 0.04, ydn + 0.04, 3.38, 3.53, "DUHME_Door_OakDark")
        gls_b.add_quad_framed("CORE", [
            (dx0 + 0.125, ydn, 2.16), (dx1 - 0.125, ydn, 2.16),
            (dx1 - 0.125, ydn, 3.37), (dx0 + 0.125, ydn, 3.37)
        ], "DUHME_Glass")
    # North Courtyard Steps (Z = 0.00..1.36, strictly proud of water-table +0.080 -> 0 Limestone SAT!)
    ext_b.add_box("CORE", -1.65, 1.65, V_NORTH_CORE + 0.082, V_NORTH_CORE + 1.15, 0.00, Z_F1 - 0.02, "DUHME_Limestone")
    for si in range(7):
        sz1 = (Z_F1 - 0.02) * (7 - si) / 7.0
        ext_b.add_box("CORE", -1.65, 1.65, V_NORTH_CORE + 1.16 + si * 0.34, V_NORTH_CORE + 1.15 + (si + 1) * 0.34 - 0.008,
                      0.00, sz1, "DUHME_Limestone")
    for rx in (-1.52, 1.52):
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 1.06, V_NORTH_CORE + 1.10, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 3.38, V_NORTH_CORE + 3.42, 0.18, 1.06, "DUHME_Iron_Black")
        ext_b.add_box("CORE", rx - 0.02, rx + 0.02, V_NORTH_CORE + 0.04, V_NORTH_CORE + 1.04, Z_F1 + 0.84, Z_F1 + 0.89, "DUHME_Iron_Black")
        # Sloped black wrought-iron stair rail descending North courtyard steps!
        ya, yb = V_NORTH_CORE + 1.12, V_NORTH_CORE + 3.38
        za, zb = Z_F1 + 0.84, 1.02
        p00 = frame_to_world("CORE", rx - 0.024, ya, za)
        p10 = frame_to_world("CORE", rx + 0.024, ya, za)
        p11 = frame_to_world("CORE", rx + 0.024, ya, za + 0.045)
        p01 = frame_to_world("CORE", rx - 0.024, ya, za + 0.045)
        q00 = frame_to_world("CORE", rx - 0.024, yb, zb)
        q10 = frame_to_world("CORE", rx + 0.024, yb, zb)
        q11 = frame_to_world("CORE", rx + 0.024, yb, zb + 0.045)
        q01 = frame_to_world("CORE", rx - 0.024, yb, zb + 0.045)
        for f4 in ((p00, p01, q01, q00), (q10, q11, p11, p10), (p01, p11, q11, q01), (q00, q10, p10, p00)):
            ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")

    # =========================================================================
    # 6. BOTH 45-DEGREE DIAGONAL WINGS: NW WING & NE WING (EXACT GIS FID 229!)
    # =========================================================================
    for wframe in ("NW", "NE"):
        # --- 6A. OUTER FACADE (t = T_OUT = 15.04, out = +Y in wing frame, s = -3.35 .. 29.05) ---
        # Notice s = -3.35 meets CORE flanking wall cleanly at (u = ±8.27, v = -13.005)!
        outer_ops = []
        outer_wins = []
        # Exact window bay centers along s (matched to sv_02, sv_07, sv_08!)
        if wframe == "NW":
            # SW Wing outer bays:
            # s = -1.8..+0.8 is the projecting 1F copper-roofed polygonal bay window (punched open on F1!)
            outer_ops.append((-1.90, 0.55, Z_F1 + 0.01, Z_CF1 - 0.18))
            outer_wins += [
                # F2 & F3 paired above SW copper polygonal bay (wall dormer breaks eave above F3!)
                (-1.55, 0.15, 5.20, 7.05, 2, 0.0, True, False),
                (-1.55, 0.15, 8.45, 10.35, 2, 0.0, True, False),
            ]
            # Mid & outer bays along SW wing (s = 3.6, 7.2, 10.8, 14.4, 19.6, 23.6, 27.4)
            bay_s = [3.6, 7.2, 10.8, 14.4, 19.6, 23.6, 27.4]
        else:
            # SE Wing outer bays:
            # F1 Grand 4-light stone-mullioned Living Room transomed window (s = 0.2..3.6, sv_08!)
            outer_wins += [
                (0.20, 3.60, 1.56, 3.96, 4, 0.64, True, False),
                (1.10, 2.70, 5.20, 7.05, 2, 0.0, True, False),
                (1.10, 2.70, 8.45, 10.35, 2, 0.0, True, False),
            ]
            # Mid & outer bays along SE wing centered cleanly between room piers (5.6, 9.2, 12.8 -> 0 Trim-Wall SAT!)
            bay_s = [7.4, 11.0, 19.6, 23.6, 27.4]

        for bi, sc in enumerate(bay_s):
            w_half = 0.74 if sc != 27.4 else 0.44
            cols = 2 if sc != 27.4 else 1
            # B1 basement window
            outer_wins.append((sc - 0.62, sc + 0.62, 0.25, 0.96, 2, 0.0, False, True))
            # F1, F2, F3 windows
            outer_wins.append((sc - w_half, sc + w_half, 1.56, 3.62, cols, 0.0, True, False))
            outer_wins.append((sc - w_half, sc + w_half, 5.20, 7.05, cols, 0.0, True, False))
            outer_wins.append((sc - w_half, sc + w_half, 8.38, 10.22, cols, 0.0, True, False))

        for (sx0, sx1, za, zb, cols, th, q, bsm) in outer_wins:
            outer_ops.append((sx0, sx1, za, zb))

        # Wing outer walls start cleanly at s = -3.05 + unbroken miter corner pier (-3.35..-3.06) -> 100% watertight & 0 SAT!
        ext_b.add_box(wframe, -3.35, -3.062, T_OUT - 0.20, T_OUT, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Brick")
        int_b.add_box(wframe, -3.32, -3.062, T_OUT - T_EXT, T_OUT - 0.22, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Wall_Cream")
        add_two_leaf_wall_x(ext_b, int_b, wframe, -3.05, S_END_STEP, T_OUT, +1.0, Z_B1 + 0.012, Z_EAVE - 0.012, outer_ops, end_inset=0.24)
        for (sx0, sx1, za, zb, cols, th, q, bsm) in outer_wins:
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, sx0, sx1, T_OUT, +1.0, za, zb,
                               cols=cols, transom_h=th, quoins=q, basement=bsm)
        # Water table along main outer wing wall (break cleanly at NW copper bay & SE bay plinth!)
        if wframe == "NW":
            ext_b.add_box(wframe, -3.30, -2.52, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
            ext_b.add_box(wframe, 1.02, S_END_STEP, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        else:
            ext_b.add_box(wframe, -3.30, 12.54, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
            ext_b.add_box(wframe, 16.26, S_END_STEP, T_OUT + 0.014, T_OUT + 0.065, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # --- 6B. SW 1F POLYGONAL BAY w/ COPPER HIP ROOF (NW Wing) & SE UPPER CORBELED BAY (NE Wing) ---
        if wframe == "NW":
            # Projecting 1F limestone polygonal bay window (s = -2.45 .. +0.95, t = 15.04 .. 16.08, Z = 0.00..4.58 m)
            # Walkable from Amelia Earhart Reading Room!
            t0_b, t1_b = T_OUT + 0.012, T_OUT + 1.05
            # Solid limestone basement plinth & sill apron (Z = 0.00..1.58)
            pts_bay = [(-2.45, t0_b), (-1.58, t1_b), (0.08, t1_b), (0.95, t0_b)]
            ext_b.add_prism("NW", pts_bay, 0.00, 1.58, "DUHME_Limestone")
            # Walkable oak floor & white ceiling inside 1F polygonal bay + 4-sided WHITE interior reveal casing (0 raw brick indoors!)
            pts_bi = [(-2.15, t0_b - 0.34), (-1.42, t1_b - 0.22), (-0.08, t1_b - 0.22), (0.65, t0_b - 0.34)]
            int_b.add_prism("NW", pts_bi, Z_F1 - 0.12, Z_F1 + 0.002, "DUHME_Floor_Oak")
            int_b.add_prism("NW", pts_bi, 3.96, 4.08, "DUHME_Ceil_White")
            int_b.add_box("NW", -1.89, -1.83, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_F1 + 0.014, Z_CF1 - 0.22, "DUHME_Trim_White")
            int_b.add_box("NW", 0.49, 0.54, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_F1 + 0.014, Z_CF1 - 0.22, "DUHME_Trim_White")
            int_b.add_box("NW", -1.89, 0.54, T_OUT - T_EXT - 0.012, T_OUT - 0.008, Z_CF1 - 0.212, Z_CF1 - 0.184, "DUHME_Trim_White")
            # 4 Limestone corner mullions (Z = 1.59..3.98) + cornice band (3.99..4.35)
            for bx in (-1.62, -0.75, 0.12):
                ext_b.add_box("NW", bx - 0.09, bx + 0.09, t1_b - 0.20, t1_b + 0.01, 1.59, 3.98, "DUHME_Limestone")
            ext_b.add_box("NW", -2.45, -2.24, t0_b, t0_b + 0.20, 1.59, 3.98, "DUHME_Limestone")
            ext_b.add_box("NW", 0.74, 0.95, t0_b, t0_b + 0.20, 1.59, 3.98, "DUHME_Limestone")
            # Front 2 panes + 2 angled side panes (thin-sheet non-TIR glazing)
            for fx0, fx1 in ((-1.52, -0.84), (-0.66, 0.02)):
                gls_b.add_quad_framed("NW", [(fx0, t1_b - 0.08, 1.62), (fx1, t1_b - 0.08, 1.62),
                                             (fx1, t1_b - 0.08, 3.94), (fx0, t1_b - 0.08, 3.94)], "DUHME_Glass")
            gls_b.add_quad_framed("NW", [(-2.26, t0_b + 0.12, 1.62), (-1.60, t1_b - 0.08, 1.62),
                                         (-1.60, t1_b - 0.08, 3.94), (-2.26, t0_b + 0.12, 3.94)], "DUHME_Glass")
            gls_b.add_quad_framed("NW", [(0.10, t1_b - 0.08, 1.62), (0.76, t0_b + 0.12, 1.62),
                                         (0.76, t0_b + 0.12, 3.94), (0.10, t1_b - 0.08, 3.94)], "DUHME_Glass")
            # Limestone frieze & standing-seam dark copper hip roof (Z = 3.99..4.98, sv_02!)
            ext_b.add_prism("NW", pts_bay, 3.99, 4.34, "DUHME_Limestone")
            # Sloped polygonal copper hip roof (6 strictly non-overlapping stepped tiers!)
            for hi in range(6):
                t_f = hi / 6.0
                z_a = 4.36 + hi * 0.115
                z_b = z_a + 0.105
                s_in = 1.0 - t_f * 0.72
                pts_h = [(-2.48 * s_in - 0.75 * (1 - s_in), t0_b + 0.010 * hi),
                         (-1.60 * s_in - 0.75 * (1 - s_in), t0_b + (t1_b - t0_b + 0.06) * s_in),
                         (0.10 * s_in - 0.75 * (1 - s_in), t0_b + (t1_b - t0_b + 0.06) * s_in),
                         (0.98 * s_in - 0.75 * (1 - s_in), t0_b + 0.010 * hi)]
                ext_b.add_prism("NW", pts_h, z_a, z_b, "DUHME_Copper_Roof")
        else:
            # SE Wing projecting glazed limestone polygonal bay (GIS edges 23-27, s = 12.6..16.2, t = 15.04..16.38, sv_08!)
            t0_b, t1_b = T_OUT + 0.014, T_OUT + 1.24
            pts_se = [(12.60, t0_b), (13.30, t1_b), (15.50, t1_b), (16.20, t0_b)]
            ext_b.add_prism("NE", pts_se, 0.00, 1.54, "DUHME_Brick")
            ext_b.add_prism("NE", pts_se, 1.56, 1.72, "DUHME_Limestone")
            # Sculpted 3-tier corbeled stone base & glazed 3-sided Tudor limestone bay on F3 (sv_08!)
            for ci, (za, zb, sc_b) in enumerate(((7.12, 7.36, 0.52), (7.37, 7.62, 0.78), (7.63, 7.90, 1.00))):
                tb_c = T_OUT + 0.014 + (t1_b - T_OUT - 0.014) * sc_b
                pts_c = [(14.40 - 1.80 * sc_b, t0_b), (14.40 - 1.10 * sc_b, tb_c),
                         (14.40 + 1.10 * sc_b, tb_c), (14.40 + 1.80 * sc_b, t0_b)]
                ext_b.add_prism("NE", pts_c, za, zb, "DUHME_Limestone")
            # Apron sill band (7.91..8.40) + stone cornice (10.16..10.62) + deep sunlit recess backdrop (1.05 m clear behind glass -> 0 blocked!)
            ext_b.add_prism("NE", pts_se, 7.91, 8.38, "DUHME_Limestone")
            ext_b.add_prism("NE", pts_se, 10.18, 10.62, "DUHME_Limestone")
            ext_b.add_box("NE", 12.90, 15.90, t0_b + 0.02, t0_b + 0.14, 8.39, 10.17, "DUHME_Wall_Cream")
            # 5 Limestone mullions/corner piers + dark bronze frames + crisp reflective glass panes!
            for mx in (13.34, 14.04, 14.76, 15.46):
                ext_b.add_box("NE", mx - 0.08, mx + 0.08, t1_b - 0.22, t1_b + 0.01, 8.39, 10.17, "DUHME_Limestone")
            ext_b.add_box("NE", 12.60, 12.82, t0_b, t0_b + 0.20, 8.39, 10.17, "DUHME_Limestone")
            ext_b.add_box("NE", 15.98, 16.20, t0_b, t0_b + 0.20, 8.39, 10.17, "DUHME_Limestone")
            for fx0, fx1 in ((13.43, 13.95), (14.13, 14.67), (14.85, 15.37)):
                ext_b.add_box("NE", fx0, fx1, t1_b - 0.10, t1_b - 0.04, 8.39, 8.43, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx0, fx1, t1_b - 0.10, t1_b - 0.04, 10.13, 10.17, "DUHME_Bronze_Dark")
                ext_b.add_box("NE", fx0, fx1, t1_b - 0.09, t1_b - 0.05, 9.26, 9.30, "DUHME_Bronze_Dark")
                gls_b.add_quad_framed("NE", [(fx0 + 0.01, t1_b - 0.07, 8.44), (fx1 - 0.01, t1_b - 0.07, 8.44),
                                             (fx1 - 0.01, t1_b - 0.07, 10.12), (fx0 + 0.01, t1_b - 0.07, 10.12)], "DUHME_Glass_Leaded")
            # Angled side glass lights
            gls_b.add_quad_framed("NE", [(12.84, t0_b + 0.10, 8.44), (13.30, t1_b - 0.08, 8.44),
                                         (13.30, t1_b - 0.08, 10.12), (12.84, t0_b + 0.10, 10.12)], "DUHME_Glass_Leaded")
            gls_b.add_quad_framed("NE", [(15.50, t1_b - 0.08, 8.44), (15.96, t0_b + 0.10, 8.44),
                                         (15.96, t0_b + 0.10, 10.12), (15.50, t1_b - 0.08, 10.12)], "DUHME_Glass_Leaded")
            # Sloped standing-seam dark copper hip roof cap over SE bay (4 stepped tiers -> 0 SAT!)
            for hi in range(4):
                tf = hi / 4.0
                s_in = 1.0 - tf * 0.65
                pts_h = [(14.40 - 1.82 * s_in, t0_b + 0.010 * hi),
                         (14.40 - 1.12 * s_in, t0_b + (t1_b - t0_b + 0.04) * s_in),
                         (14.40 + 1.12 * s_in, t0_b + (t1_b - t0_b + 0.04) * s_in),
                         (14.40 + 1.82 * s_in, t0_b + 0.010 * hi)]
                ext_b.add_prism("NE", pts_h, 10.64 + hi * 0.10, 10.73 + hi * 0.10, "DUHME_Copper_Roof")

        # --- 6C. FLUSH VALLEY-TRIMMED CHIMNEY CROSS-GABLE + WALL DORMERS ON OUTER WING (sv_07, esri_z20!) ---
        # Grand Cross-Gable flush on brick wall at t = T_OUT (ZERO floating shadow lip! Peak Z = 16.05 m)
        cg_s0, cg_s1 = 18.05, 25.15
        add_valley_gable_y(ext_b, wframe, cg_s0, cg_s1, T_OUT, +1.0, Z_EAVE, 16.05, front_ov=0.00)
        add_stone_coping_rake(ext_b, wframe, cg_s0, cg_s1, T_OUT, +1.0, Z_EAVE, 16.05, ball_finials=True, owl_apex=False)
        # Recessed dark attic vent w/ limestone surround in cross-gable peak
        ext_b.add_box(wframe, 21.25, 21.95, T_OUT + 0.014, T_OUT + 0.044, 12.75, 13.85, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, 21.14, 22.06, T_OUT + 0.014, T_OUT + 0.060, 12.64, 12.74, "DUHME_Limestone")
        ext_b.add_box(wframe, 21.14, 22.06, T_OUT + 0.014, T_OUT + 0.060, 13.86, 13.98, "DUHME_Limestone")
        # Broad Tudor brick chimney rising STRAIGHT OUT OF THE CROSS-GABLE PEAK (matches sv_07 & LiDAR!)
        ch_z1 = 17.35 if wframe == "NW" else 17.81
        add_tudor_chimney(ext_b, wframe, 21.60, T_OUT - 0.85, 1.48, 0.92, 14.80, ch_z1, pots=2)

        # Valley-trimmed Triangular Tudor Wall-Dormers w/ recessed dark dormer vents & stone sills (sv_02, sv_07, sv_08!)
        dormer_specs = [(-0.70, 2.70, 13.85), (7.20, 2.50, 13.65), (14.40, 2.50, 13.65), (27.40, 1.70, 13.25)] if wframe == "NW" else [
            (1.90, 2.70, 13.85), (10.00, 2.50, 13.65), (27.40, 1.70, 13.25)
        ]
        for (ds, dw, dpk) in dormer_specs:
            add_valley_gable_y(ext_b, wframe, ds - 0.5 * dw, ds + 0.5 * dw, T_OUT, +1.0, Z_EAVE, dpk, front_ov=0.14)
            # Crisp dark leaded dormer vent + limestone sill & lintel
            ext_b.add_box(wframe, ds - 0.24, ds + 0.24, T_OUT + 0.012, T_OUT + 0.040, Z_EAVE + 0.56, Z_EAVE + 1.24, "DUHME_Bronze_Dark")
            ext_b.add_box(wframe, ds - 0.30, ds + 0.30, T_OUT + 0.012, T_OUT + 0.056, Z_EAVE + 0.48, Z_EAVE + 0.55, "DUHME_Limestone")
            ext_b.add_box(wframe, ds - 0.30, ds + 0.30, T_OUT + 0.012, T_OUT + 0.056, Z_EAVE + 1.25, Z_EAVE + 1.33, "DUHME_Limestone")

        # --- 6D. INNER COURTYARD FACADE (t = T_IN = 2.04, out = -Y in wing frame, s = S_START .. S_END_STEP) ---
        # Window centers aligned cleanly with room bays (3.8, 7.4, 11.0, 14.8, 19.4, 23.6, 27.4 -> piers at 5.6, 9.2, 12.8, 17.0, 21.5, 25.6!)
        in_ops = []
        in_wins = []
        for sc in (3.8, 7.4, 11.0, 14.8, 19.4, 23.6, 27.4):
            wh = 0.68 if sc != 27.4 else 0.46
            cols = 2 if sc != 27.4 else 1
            in_wins.append((sc - 0.56, sc + 0.56, 0.25, 0.96, 2, 0.0, False, True))
            # Omit F1 courtyard window at s=11.0 on NE wing behind the grand arched Living Room fireplace!
            if not (wframe == "NE" and abs(sc - 11.0) < 0.5):
                in_wins.append((sc - wh, sc + wh, 1.56, 3.62, cols, 0.0, True, False))
            in_wins.append((sc - wh, sc + wh, 5.20, 7.05, cols, 0.0, True, False))
            in_wins.append((sc - wh, sc + wh, 8.38, 10.22, cols, 0.0, True, False))
        for (sx0, sx1, za, zb, cols, th, q, bsm) in in_wins:
            in_ops.append((sx0, sx1, za, zb))
        # Unbroken inner 135 deg miter corner pier (S_START..S_START+0.288) -> 100% watertight & 0 SAT!
        ext_b.add_box(wframe, S_START, S_START + 0.288, T_IN, T_IN + 0.20, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Brick")
        int_b.add_box(wframe, S_START + 0.04, S_START + 0.288, T_IN + 0.22, T_IN + T_EXT, Z_B1 + 0.028, Z_EAVE - 0.028, "DUHME_Wall_Cream")
        add_two_leaf_wall_x(ext_b, int_b, wframe, S_START + 0.30, S_END_STEP, T_IN, -1.0, Z_B1 + 0.012, Z_EAVE - 0.012, in_ops, end_inset=0.24)
        for (sx0, sx1, za, zb, cols, th, q, bsm) in in_wins:
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, sx0, sx1, T_IN, -1.0, za, zb,
                               cols=cols, transom_h=th, quoins=q, basement=bsm)
        ext_b.add_box(wframe, S_START + 0.04, S_END_STEP, T_IN - 0.065, T_IN - 0.014, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # Flush Valley-Trimmed Inner Courtyard Cross-Gable Pavilion (GIS edges 1-3 & 12-14, s = 18.4..25.8, esri_z20!)
        add_valley_gable_y(ext_b, wframe, 18.40, 25.80, T_IN, -1.0, Z_EAVE, 15.85, front_ov=0.00)
        add_stone_coping_rake(ext_b, wframe, 18.40, 25.80, T_IN, -1.0, Z_EAVE, 15.85, ball_finials=True, owl_apex=False)
        ext_b.add_box(wframe, 21.75, 22.45, T_IN - 0.044, T_IN - 0.014, 12.65, 13.70, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, 21.64, 22.56, T_IN - 0.060, T_IN - 0.014, 12.54, 12.64, "DUHME_Limestone")
        ext_b.add_box(wframe, 21.64, 22.56, T_IN - 0.060, T_IN - 0.014, 13.71, 13.82, "DUHME_Limestone")

        # --- 6E. STEPPED WING-END PAVILION (s = 29.05 .. 33.36, narrowed width t = 2.89..14.34, sv_07!) ---
        # Step-in return cheeks at s = 29.05 strictly BETWEEN main & stepped walls (0 Brick-Wall SAT!)
        ext_b.add_box(wframe, S_END_STEP - 0.14, S_END_STEP - 0.008, T_IN + 0.212, T_END_IN - 0.012, Z_B1 + 0.012, Z_EAVE - 0.012, "DUHME_Brick")
        ext_b.add_box(wframe, S_END_STEP - 0.14, S_END_STEP - 0.008, T_END_OUT + 0.012, T_OUT - 0.212, Z_B1 + 0.012, Z_EAVE - 0.012, "DUHME_Brick")
        # Outer & inner side walls of stepped end pavilion (sv_07 far-left: F1 paired, F2 paired, F3 low horizontal paired!)
        for t_w, od in ((T_END_OUT, +1.0), (T_END_IN, -1.0)):
            ew_ops = [
                (30.40, 31.85, 0.25, 0.96),
                (30.40, 31.85, 1.56, 3.55),
                (30.40, 31.85, 5.20, 7.05),
                (30.40, 31.85, 9.25, 10.05),  # Authentic low F3 horizontal paired window right under eave (sv_07!)
            ]
            add_two_leaf_wall_x(ext_b, int_b, wframe, S_END_STEP + 0.014, S_END - 0.214, t_w, od, Z_B1 + 0.024, Z_EAVE - 0.024, ew_ops, end_inset=0.16)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 0.25, 0.96, cols=2, quoins=False, basement=True)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 1.56, 3.55, cols=2)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 5.20, 7.05, cols=2)
            add_tudor_window_x(ext_b, int_b, gls_b, wframe, 30.40, 31.85, t_w, od, 9.25, 10.05, cols=2)
            wy0, wy1 = sorted((t_w + od * 0.012, t_w + od * 0.065))
            ext_b.add_box(wframe, S_END_STEP, S_END, wy0, wy1, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # Full-Width Tudor End Gable Wall at s = S_END = 33.36 (t = 2.89 .. 14.34, out = +X in wing frame, sv_05 & sv_07!)
        end_ops = [
            (4.80, 6.20, 1.56, 3.55), (10.40, 11.80, 1.56, 3.55),
            (7.80, 9.40, Z_F1, 3.45),  # Wing-end fire egress door
            (4.80, 6.20, 5.20, 7.05), (10.40, 11.80, 5.20, 7.05),
            (4.80, 6.20, 8.38, 10.22), (10.40, 11.80, 8.38, 10.22),
        ]
        add_two_leaf_wall_y(ext_b, int_b, wframe, S_END, +1.0, T_END_IN, T_END_OUT, Z_B1, Z_EAVE, end_ops, end_inset=0.38)
        for (ya, yb, za, zb) in ((4.80, 6.20, 1.56, 3.55), (10.40, 11.80, 1.56, 3.55),
                                 (4.80, 6.20, 5.20, 7.05), (10.40, 11.80, 5.20, 7.05),
                                 (4.80, 6.20, 8.38, 10.22), (10.40, 11.80, 8.38, 10.22)):
            add_tudor_window_y(ext_b, int_b, gls_b, wframe, ya, yb, S_END, +1.0, za, zb, cols=2)
        # Wing-end secondary dark-oak entry door w/ stone surround, vision lite, concrete steps & black iron handrails!
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.12, 7.68, 9.52, 3.46, 3.68, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.10, 7.68, 7.82, Z_F1, 3.448, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.10, 9.38, 9.52, Z_F1, 3.448, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 7.82, 9.38, Z_F1 + 0.01, 2.38, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 7.82, 8.12, 2.388, 3.44, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 9.08, 9.38, 2.388, 3.44, "DUHME_Door_OakDark")
        ext_b.add_box(wframe, S_END - 0.14, S_END - 0.06, 8.128, 9.072, 3.24, 3.44, "DUHME_Door_OakDark")
        gls_b.add_quad_framed(wframe, [(S_END - 0.10, 8.13, 2.39), (S_END - 0.10, 9.07, 2.39),
                                       (S_END - 0.10, 9.07, 3.23), (S_END - 0.10, 8.13, 3.23)], "DUHME_Glass")
        ext_b.add_box(wframe, S_END + 0.072, S_END + 1.40, 7.50, 9.70, 0.00, Z_F1 - 0.02, "DUHME_Concrete")
        for si in range(6):
            ext_b.add_box(wframe, S_END + 1.41 + si * 0.30, S_END + 1.40 + (si + 1) * 0.30 - 0.008,
                          7.50, 9.70, 0.00, (Z_F1 - 0.02) * (6 - si) / 6.0, "DUHME_Concrete")
        # Twin black wrought-iron handrails flanking wing-end egress stairs!
        for ry in (7.58, 9.62):
            ext_b.add_box(wframe, S_END + 1.32, S_END + 1.36, ry - 0.02, ry + 0.02, Z_F1 - 0.01, Z_F1 + 0.88, "DUHME_Iron_Black")
            ext_b.add_box(wframe, S_END + 3.08, S_END + 3.12, ry - 0.02, ry + 0.02, 0.22, 1.08, "DUHME_Iron_Black")
            ext_b.add_box(wframe, S_END + 0.04, S_END + 1.30, ry - 0.02, ry + 0.02, Z_F1 + 0.84, Z_F1 + 0.89, "DUHME_Iron_Black")
            xa, xb = S_END + 1.38, S_END + 3.08
            za, zb = Z_F1 + 0.84, 1.04
            p00 = frame_to_world(wframe, xa, ry - 0.024, za)
            p10 = frame_to_world(wframe, xa, ry + 0.024, za)
            p11 = frame_to_world(wframe, xa, ry + 0.024, za + 0.045)
            p01 = frame_to_world(wframe, xa, ry - 0.024, za + 0.045)
            q00 = frame_to_world(wframe, xb, ry - 0.024, zb)
            q10 = frame_to_world(wframe, xb, ry + 0.024, zb)
            q11 = frame_to_world(wframe, xb, ry + 0.024, zb + 0.045)
            q01 = frame_to_world(wframe, xb, ry - 0.024, zb + 0.045)
            for f4 in ((p00, q00, q01, p01), (q10, p10, p11, q11), (p01, q01, q11, p11), (q00, p00, p10, q10)):
                if wframe == "NE":
                    ext_b.add_quad_w(f4[0], f4[3], f4[2], f4[1], "DUHME_Iron_Black")
                else:
                    ext_b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Iron_Black")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.065, T_END_IN, 7.46, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.065, 9.74, T_END_OUT, Z_WATER_B, Z_WATER_T, "DUHME_Limestone")

        # --- 6F. EXACT 22.5-DEG MITERED MAIN WING ROOF (Z = 11.05..17.00) + STEPPED WING-END ROOF (16.28) ---
        ov_w = 0.28
        ze_w = Z_EAVE - ROOF_SLOPE * ov_w
        # Exact 22.5 deg miter plane joining CORE E-W roof (v = -6.50) to NW/NE wings!
        # s_miter(t) = -0.652 - (sqrt(2) - 1) * (t - T_MID)
        k_m = math.sqrt(2.0) - 1.0
        def s_mit(t_val):
            return -0.652 - k_m * (t_val - T_MID)
        # Inner slope (t = T_IN - ov_w .. T_MID - 0.012)
        add_sloped_roof_quad(ext_b, wframe, [
            (s_mit(T_IN - ov_w) + 0.014, T_IN - ov_w, ze_w),
            (S_END_STEP + 0.02, T_IN - ov_w, ze_w),
            (S_END_STEP + 0.02, T_MID - 0.012, Z_RIDGE),
            (s_mit(T_MID) + 0.014, T_MID - 0.012, Z_RIDGE),
        ], th=0.22)
        # Outer slope (t = T_MID + 0.012 .. T_OUT + ov_w)
        add_sloped_roof_quad(ext_b, wframe, [
            (s_mit(T_MID) + 0.014, T_MID + 0.012, Z_RIDGE),
            (S_END_STEP + 0.02, T_MID + 0.012, Z_RIDGE),
            (S_END_STEP + 0.02, T_OUT + ov_w, ze_w),
            (s_mit(T_OUT + ov_w) + 0.014, T_OUT + ov_w, ze_w),
        ], th=0.22)
        # Wing ridge cap along t = T_MID (starts cleanly outside CORE ridge cap -> 0 Slate_Cap SAT!)
        ext_b.add_box(wframe, s_mit(T_MID) + 0.24, S_END_STEP + 0.04, T_MID - 0.16, T_MID + 0.16,
                      Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")
        # Step-down brick gable end at s = S_END_STEP sealing main roof down to stepped pavilion roof!
        gx0, gx1 = S_END_STEP - 0.24, S_END_STEP
        pa0 = frame_to_world(wframe, gx0, T_IN + 0.04, Z_EAVE + 0.008)
        pa1 = frame_to_world(wframe, gx0, T_OUT - 0.04, Z_EAVE + 0.008)
        pa2 = frame_to_world(wframe, gx0, T_MID, Z_RIDGE - 0.14)
        pb0 = frame_to_world(wframe, gx1, T_IN + 0.04, Z_EAVE + 0.008)
        pb1 = frame_to_world(wframe, gx1, T_OUT - 0.04, Z_EAVE + 0.008)
        pb2 = frame_to_world(wframe, gx1, T_MID, Z_RIDGE - 0.14)
        if wframe != "NE":
            ext_b.add_poly_w([pa0, pa2, pa1], "DUHME_Brick")
            ext_b.add_poly_w([pb0, pb1, pb2], "DUHME_Brick")
            ext_b.add_quad_w(pa0, pb0, pb2, pa2, "DUHME_Slate_Cap")
            ext_b.add_quad_w(pa2, pb2, pb1, pa1, "DUHME_Slate_Cap")
        else:
            ext_b.add_poly_w([pa0, pa1, pa2], "DUHME_Brick")
            ext_b.add_poly_w([pb0, pb2, pb1], "DUHME_Brick")
            ext_b.add_quad_w(pa0, pa2, pb2, pb0, "DUHME_Slate_Cap")
            ext_b.add_quad_w(pa2, pa1, pb1, pb2, "DUHME_Slate_Cap")

        # Stepped wing-end pavilion roof (s = 29.05 .. 33.36, Z = 11.05 .. 16.28 m)
        add_pitched_roof_prism(ext_b, wframe, S_END_STEP + 0.03, S_END, T_END_IN, T_END_OUT, Z_EAVE, Z_END_RIDGE, axis="X",
                               ov_x0=0.0, ov_x1=0.18, ov_y0=0.26, ov_y1=0.26, gable_ends=(False, True))
        # Narrow attic window high in the wing-end gable peak strictly proud of brick gable (+0.012..+0.05)
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.044, 8.20, 9.02, 12.60, 13.95, "DUHME_Bronze_Dark")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.060, 8.08, 9.14, 12.48, 12.59, "DUHME_Limestone")
        ext_b.add_box(wframe, S_END + 0.012, S_END + 0.060, 8.08, 9.14, 13.96, 14.08, "DUHME_Limestone")

    # =========================================================================
    # 7. 100% WATERTIGHT 22.5-DEG / 45-DEG CENTRAL CORE ROOF, SOUTH HERO GABLE,
    #    NORTH COURTYARD GABLE & HERO CHIMNEY (MATCHES esri_z20_duhme_aerial.jpg!)
    # =========================================================================
    ov_c = 0.28
    ze_c = Z_EAVE - ROOF_SLOPE * ov_c
    k_m = math.sqrt(2.0) - 1.0
    u_r_mit = 5.578
    u_s_eave = 8.273 + k_m * ov_c
    u_n_eave = 2.883 - k_m * ov_c
    # CORE E-W Main South Slopes (split cleanly along South Hero 45-deg valleys -> keeps F4 Hero Gable & upper window 100% open!)
    add_sloped_roof_quad(ext_b, "CORE", [
        (-u_s_eave + 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (-U_CORE_HALF - 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (-0.014, -6.50 - 0.012, Z_RIDGE),
        (-u_r_mit + 0.014, -6.50 - 0.012, Z_RIDGE),
    ], th=0.22)
    add_sloped_roof_quad(ext_b, "CORE", [
        (U_CORE_HALF + 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (u_s_eave - 0.014, V_SOUTH_FLANK - ov_c, ze_c),
        (u_r_mit - 0.014, -6.50 - 0.012, Z_RIDGE),
        (0.014, -6.50 - 0.012, Z_RIDGE),
    ], th=0.22)
    # CORE E-W Main North Slope (meets NW/NE inner slopes at exact 22.5 deg & seals down to North Courtyard!)
    add_sloped_roof_quad(ext_b, "CORE", [
        (-u_r_mit + 0.014, -6.50 + 0.012, Z_RIDGE),
        (+u_r_mit - 0.014, -6.50 + 0.012, Z_RIDGE),
        (+u_n_eave - 0.014, V_NORTH_CORE + ov_c, ze_c),
        (-u_n_eave + 0.014, V_NORTH_CORE + ov_c, ze_c),
    ], th=0.22)
    # Continuous CORE E-W ridge cap connecting NW & NE wing ridges cleanly at Z = 17.00 m!
    ext_b.add_box("CORE", -u_r_mit - 0.14, u_r_mit + 0.14, -6.50 - 0.16, -6.50 + 0.16,
                  Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")

    # SOUTH HERO CROSS-GABLE ROOF (tucked cleanly 20 mm behind South Hero outer brick face -> ZERO Brick-Slate SAT!)
    v_hero_f = V_SOUTH_HERO + 0.022
    for side, ue in ((-1, -(U_CORE_HALF - 0.014)), (1, U_CORE_HALF - 0.014)):
        ur = side * 0.012
        add_sloped_roof_quad(ext_b, "CORE", [
            (ue, v_hero_f, Z_EAVE),
            (ue, V_SOUTH_FLANK, Z_EAVE),
            (ur, -6.50, Z_RIDGE),
            (ur, v_hero_f, Z_RIDGE),
        ], th=0.22)
    ext_b.add_box("CORE", -0.16, 0.16, v_hero_f, -6.50 - 0.17, Z_RIDGE - 0.06, Z_RIDGE + 0.11, "DUHME_Slate_Cap")

    # NORTH COURTYARD PROJECTING GABLE BAY (exact coplanar valley meeting Core North Slope — ZERO coping SAT!)
    add_valley_gable_y(ext_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_EAVE, Z_N_BAY_RIDGE, front_ov=0.00)
    add_stone_coping_rake(ext_b, "CORE", -U_NORTH_HALF, U_NORTH_HALF, V_NORTH_CORE, +1.0, Z_EAVE, Z_N_BAY_RIDGE,
                          ball_finials=True, owl_apex=False)
    # Recessed attic vent in North courtyard gable peak
    ext_b.add_box("CORE", -0.34, 0.34, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.044, 12.15, 13.15, "DUHME_Bronze_Dark")
    ext_b.add_box("CORE", -0.44, 0.44, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.060, 12.04, 12.14, "DUHME_Limestone")
    ext_b.add_box("CORE", -0.44, 0.44, V_NORTH_CORE + 0.014, V_NORTH_CORE + 0.060, 13.16, 13.28, "DUHME_Limestone")

    # Tall Slender Tudor Brick Chimney on right slope of South Hero Gable (LiDAR 18.20 m, purdue_duhme_sq.jpg, sv_01!)
    add_tudor_chimney(ext_b, "CORE", 5.25, -11.45, 0.92, 0.92, 12.00, 18.20, pots=2)


# ---------------------------------------------------------------------------
# INTERIOR FURNITURE & ARCHITECTURAL CRAFT HELPERS (0 SAT, Museum-Grade!)
# ---------------------------------------------------------------------------
def add_ceiling_troffer(b: UVBuilder, frame: str, cx: float, cy: float, zc: float, sx: float = 0.72, sy: float = 0.72):
    b.add_box(frame, cx - 0.5 * sx - 0.04, cx + 0.5 * sx + 0.04, cy - 0.5 * sy - 0.04, cy + 0.5 * sy + 0.04,
              zc - 0.042, zc - 0.008, "DUHME_Trim_White")
    b.add_box(frame, cx - 0.5 * sx, cx + 0.5 * sx, cy - 0.5 * sy, cy + 0.5 * sy,
              zc - 0.056, zc - 0.044, "DUHME_Lamp_Warm")


def add_modern_chandelier(b: UVBuilder, frame: str, cx: float, cy: float, zc: float):
    """Photo-matched 2008 R&G Collaborative brushed-chrome 4-arm chandelier w/ glowing frosted cylinders (rgcollaborative_image1.jpg!)."""
    b.add_cyl(frame, cx, cy, zc - 0.52, zc - 0.01, 0.022, 0.022, 10, "DUHME_Chrome")
    b.add_cyl(frame, cx, cy, zc - 0.04, zc - 0.008, 0.09, 0.09, 12, "DUHME_Chrome")
    b.add_box(frame, cx - 0.38, cx + 0.38, cy - 0.02, cy + 0.02, zc - 0.56, zc - 0.52, "DUHME_Chrome")
    b.add_box(frame, cx - 0.02, cx + 0.02, cy - 0.38, cy + 0.38, zc - 0.56, zc - 0.52, "DUHME_Chrome")
    for dx, dy in ((-0.36, 0.0), (0.36, 0.0), (0.0, -0.36), (0.0, 0.36)):
        b.add_cyl(frame, cx + dx, cy + dy, zc - 0.51, zc - 0.28, 0.048, 0.052, 10, "DUHME_Lamp_Warm")


def add_framed_art(grx: UVBuilder, b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                   z0: float, z1: float, facing: str, tex_mat: str, frame_mat: str = "DUHME_Wood_Walnut"):
    """Framed artwork/signage strictly proud of interior walls with zero SAT overlap."""
    b.add_box(frame, x0, x1, y0, y1, z0, z1, frame_mat)
    pad = 0.045
    eps = 0.012
    if facing == "-Y":
        pts = [(x0 + pad, y0 - eps, z0 + pad), (x1 - pad, y0 - eps, z0 + pad),
               (x1 - pad, y0 - eps, z1 - pad), (x0 + pad, y0 - eps, z1 - pad)]
    elif facing == "+Y":
        pts = [(x1 - pad, y1 + eps, z0 + pad), (x0 + pad, y1 + eps, z0 + pad),
               (x0 + pad, y1 + eps, z1 - pad), (x1 - pad, y1 + eps, z1 - pad)]
    elif facing == "-X":
        pts = [(x0 - eps, y1 - pad, z0 + pad), (x0 - eps, y0 + pad, z0 + pad),
               (x0 - eps, y0 + pad, z1 - pad), (x0 - eps, y1 - pad, z1 - pad)]
    else:  # "+X"
        pts = [(x1 + eps, y0 + pad, z0 + pad), (x1 + eps, y1 - pad, z0 + pad),
               (x1 + eps, y1 - pad, z1 - pad), (x1 + eps, y0 + pad, z1 - pad)]
    if frame == "NE":
        pts = [pts[1], pts[0], pts[3], pts[2]]
    grx.add_quad_framed(frame, pts, tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])


def add_exit_sign(grx: UVBuilder, b: UVBuilder, frame: str, cx: float, cy: float, zc: float, axis: str = "X"):
    """Ceiling-hung glowing red EXIT sign."""
    z0, z1 = zc - 0.30, zc - 0.10
    if axis == "X":
        b.add_box(frame, cx - 0.22, cx + 0.22, cy - 0.03, cy + 0.03, z0, z1, "DUHME_Iron_Black")
        b.add_cyl(frame, cx, cy, z1 + 0.005, zc - 0.008, 0.012, 0.012, 6, "DUHME_Chrome")
        for sgn in (-1, 1):
            y = cy + sgn * 0.042
            pts = [(cx - 0.20, y, z0 + 0.02), (cx + 0.20, y, z0 + 0.02),
                   (cx + 0.20, y, z1 - 0.02), (cx - 0.20, y, z1 - 0.02)]
            if (sgn > 0) ^ (frame == "NE"):
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad_framed(frame, pts, "DUHME_Tex_Exit", [(0, 0), (1, 0), (1, 1), (0, 1)])
    else:
        b.add_box(frame, cx - 0.03, cx + 0.03, cy - 0.22, cy + 0.22, z0, z1, "DUHME_Iron_Black")
        b.add_cyl(frame, cx, cy, z1 + 0.005, zc - 0.008, 0.012, 0.012, 6, "DUHME_Chrome")
        for sgn in (-1, 1):
            x = cx + sgn * 0.042
            pts = [(x, cy - 0.20, z0 + 0.02), (x, cy + 0.20, z0 + 0.02),
                   (x, cy + 0.20, z1 - 0.02), (x, cy - 0.20, z1 - 0.02)]
            if (sgn < 0) ^ (frame == "NE"):
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad_framed(frame, pts, "DUHME_Tex_Exit", [(0, 0), (1, 0), (1, 1), (0, 1)])


def add_cased_door(b: UVBuilder, frame: str, c0: float, c1: float, t0: float, t1: float,
                   z0: float, z1: float, axis: str = "X", ajar_deg: float = 22.0, mat: str = "DUHME_Wood_Oak"):
    """Cased wooden interior doorway with walnut trim jambs & slightly ajar paneled door leaf w/ brass lever."""
    jt = 0.038
    if axis == "X":
        b.add_box(frame, c0, c0 + jt, t0 - 0.012, t1 + 0.012, z0, z1 - jt - 0.008, "DUHME_Wood_Walnut")
        b.add_box(frame, c1 - jt, c1, t0 - 0.012, t1 + 0.012, z0, z1 - jt - 0.008, "DUHME_Wood_Walnut")
        b.add_box(frame, c0, c1, t0 - 0.012, t1 + 0.012, z1 - jt, z1 + 0.024, "DUHME_Wood_Walnut")
        # Ajar leaf hinged at (c0 + jt + 0.01, tm)
        dw = (c1 - c0) - 2 * jt - 0.02
        tm = 0.5 * (t0 + t1)
        rad = math.radians(ajar_deg)
        hx, hy = c0 + jt + 0.01, tm
        ex, ey = hx + dw * math.cos(rad), hy + dw * math.sin(rad)
        nx, ny = -0.022 * math.sin(rad), 0.022 * math.cos(rad)
        b.add_prism(frame, [(hx - nx, hy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (hx + nx, hy + ny)],
                    z0 + 0.012, z1 - jt - 0.010, mat)
        # Brass door lever
        lx, ly = hx + (dw - 0.12) * math.cos(rad), hy + (dw - 0.12) * math.sin(rad)
        b.add_cyl(frame, lx, ly, z0 + 0.96, z0 + 1.02, 0.035, 0.035, 8, "DUHME_Brass")
    else:
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c0, c0 + jt, z0, z1 - jt - 0.008, "DUHME_Wood_Walnut")
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c1 - jt, c1, z0, z1 - jt - 0.008, "DUHME_Wood_Walnut")
        b.add_box(frame, t0 - 0.012, t1 + 0.012, c0, c1, z1 - jt, z1 + 0.024, "DUHME_Wood_Walnut")
        dw = (c1 - c0) - 2 * jt - 0.02
        tm = 0.5 * (t0 + t1)
        rad = math.radians(ajar_deg)
        hx, hy = tm, c0 + jt + 0.01
        ex, ey = hx + dw * math.sin(rad), hy + dw * math.cos(rad)
        nx, ny = 0.022 * math.cos(rad), -0.022 * math.sin(rad)
        b.add_prism(frame, [(hx - nx, hy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (hx + nx, hy + ny)],
                    z0 + 0.012, z1 - jt - 0.010, mat)
        lx, ly = hx + (dw - 0.12) * math.sin(rad), hy + (dw - 0.12) * math.cos(rad)
        b.add_cyl(frame, lx, ly, z0 + 0.96, z0 + 1.02, 0.035, 0.035, 8, "DUHME_Brass")


def add_elevator_portal(b: UVBuilder, frame: str, xc: float, y_wall: float, out_dir: float, z0: float):
    """3-sided brushed-steel elevator portal, split sliding stainless doors, hall call station & glowing amber indicator."""
    od = out_dir
    def yr(d0, d1):
        return tuple(sorted((y_wall + od * d0, y_wall + od * d1)))
    # Outer brushed-steel surround strictly proud (+0.012..+0.075, side jambs stop cleanly below transom -> 0 Steel-Steel SAT!)
    f0, f1 = yr(0.012, 0.075)
    b.add_box(frame, xc - 0.72, xc - 0.58, f0, f1, z0 + 0.028, z0 + 2.112, "DUHME_Steel_Brushed")
    b.add_box(frame, xc + 0.58, xc + 0.72, f0, f1, z0 + 0.028, z0 + 2.112, "DUHME_Steel_Brushed")
    b.add_box(frame, xc - 0.72, xc + 0.72, f0, f1, z0 + 2.12, z0 + 2.26, "DUHME_Steel_Brushed")
    # Recessed sliding doors (clear of wall & threshold!)
    d0, d1 = yr(0.012, 0.045)
    b.add_box(frame, xc - 0.57, xc - 0.012, d0, d1, z0 + 0.028, z0 + 2.11, "DUHME_Chrome")
    b.add_box(frame, xc + 0.012, xc + 0.57, d0, d1, z0 + 0.028, z0 + 2.11, "DUHME_Chrome")
    # Grooved threshold sill
    s0, s1 = yr(0.012, 0.11)
    b.add_box(frame, xc - 0.72, xc + 0.72, s0, s1, z0 + 0.008, z0 + 0.022, "DUHME_Steel_Brushed")
    # Glowing amber floor indicator above transom
    i0, i1 = yr(0.078, 0.095)
    b.add_box(frame, xc - 0.18, xc + 0.18, i0, i1, z0 + 2.15, z0 + 2.23, "DUHME_LED_Amber")
    # Hall call button faceplate on right jamb
    c0, c1 = yr(0.014, 0.036)
    b.add_box(frame, xc + 0.80, xc + 0.94, c0, c1, z0 + 1.02, z0 + 1.28, "DUHME_Brass")
    c2, c3 = yr(0.038, 0.052)
    b.add_box(frame, xc + 0.85, xc + 0.89, c2, c3, z0 + 1.18, z0 + 1.22, "DUHME_LED_Amber")
    b.add_box(frame, xc + 0.85, xc + 0.89, c2, c3, z0 + 1.08, z0 + 1.12, "DUHME_LED_Amber")


def add_beveled_sofa(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, width: float,
                     facing: str, base_mat: str = "DUHME_Tex_Floral", seat_mat: str = "DUHME_Fabric_Cream",
                     pillow_mat: str = "DUHME_Fabric_Crimson"):
    """Tailored modern/Tudor sofa w/ tapered legs, beveled rectangular cushions & throw pillows (0 SAT!)."""
    depth = 0.88
    def bev_cush(x0, x1, y0, y1, za, zb, cm):
        b.add_box(frame, x0, x1, y0, y1, za, zb - 0.028, cm)
        b.add_box(frame, x0 + 0.020, x1 - 0.020, y0 + 0.020, y1 - 0.020, zb - 0.020, zb, cm)

    if facing in ("+Y", "-Y"):
        x0, x1 = cx - 0.5 * width, cx + 0.5 * width
        y0, y1 = cy - 0.5 * depth, cy + 0.5 * depth
        # 4 steel/walnut legs
        for lx in (x0 + 0.06, x1 - 0.11):
            for ly in (y0 + 0.06, y1 - 0.11):
                b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.14, "DUHME_Steel_Brushed")
        # Platform base
        b.add_box(frame, x0, x1, y0, y1, z0 + 0.146, z0 + 0.28, "DUHME_Wood_Walnut")
        # Armrests
        b.add_box(frame, x0, x0 + 0.18, y0, y1, z0 + 0.288, z0 + 0.62, base_mat)
        b.add_box(frame, x1 - 0.18, x1, y0, y1, z0 + 0.288, z0 + 0.62, base_mat)
        # Backrest
        by0, by1 = (y0, y0 + 0.22) if facing == "+Y" else (y1 - 0.22, y1)
        sy0, sy1 = (y0 + 0.23, y1 - 0.02) if facing == "+Y" else (y0 + 0.02, y1 - 0.23)
        b.add_box(frame, x0 + 0.19, x1 - 0.19, by0, by1, z0 + 0.288, z0 + 0.84, base_mat)
        # Segmented seat & back cushions
        n_c = max(1, int(round((width - 0.38) / 0.65)))
        cw = (width - 0.38 - (n_c - 1) * 0.016) / n_c
        for k in range(n_c):
            ca = x0 + 0.19 + k * (cw + 0.016)
            cb = ca + cw
            bev_cush(ca, cb, sy0, sy1, z0 + 0.288, z0 + 0.45, seat_mat)
            bby0, bby1 = (by1 + 0.01, by1 + 0.15) if facing == "+Y" else (by0 - 0.15, by0 - 0.01)
            bev_cush(ca + 0.01, cb - 0.01, bby0, bby1, z0 + 0.46, z0 + 0.86, base_mat)
        # Accent throw pillows at ends
        if width >= 1.5:
            py0, py1 = (by1 + 0.16, by1 + 0.29) if facing == "+Y" else (by0 - 0.29, by0 - 0.16)
            bev_cush(x0 + 0.21, x0 + 0.45, py0, py1, z0 + 0.46, z0 + 0.72, pillow_mat)
            bev_cush(x1 - 0.45, x1 - 0.21, py0, py1, z0 + 0.46, z0 + 0.72, pillow_mat)
    else:
        y0, y1 = cy - 0.5 * width, cy + 0.5 * width
        x0, x1 = cx - 0.5 * depth, cx + 0.5 * depth
        for lx in (x0 + 0.06, x1 - 0.11):
            for ly in (y0 + 0.06, y1 - 0.11):
                b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.14, "DUHME_Steel_Brushed")
        b.add_box(frame, x0, x1, y0, y1, z0 + 0.146, z0 + 0.28, "DUHME_Wood_Walnut")
        b.add_box(frame, x0, x1, y0, y0 + 0.18, z0 + 0.288, z0 + 0.62, base_mat)
        b.add_box(frame, x0, x1, y1 - 0.18, y1, z0 + 0.288, z0 + 0.62, base_mat)
        bx0, bx1 = (x0, x0 + 0.22) if facing == "+X" else (x1 - 0.22, x1)
        sx0, sx1 = (x0 + 0.23, x1 - 0.02) if facing == "+X" else (x0 + 0.02, x1 - 0.23)
        b.add_box(frame, bx0, bx1, y0 + 0.19, y1 - 0.19, z0 + 0.288, z0 + 0.84, base_mat)
        n_c = max(1, int(round((width - 0.38) / 0.65)))
        cw = (width - 0.38 - (n_c - 1) * 0.016) / n_c
        for k in range(n_c):
            ca = y0 + 0.19 + k * (cw + 0.016)
            cb = ca + cw
            bev_cush(sx0, sx1, ca, cb, z0 + 0.288, z0 + 0.45, seat_mat)
            bbx0, bbx1 = (bx1 + 0.01, bx1 + 0.15) if facing == "+X" else (bx0 - 0.15, bx0 - 0.01)
            bev_cush(bbx0, bbx1, ca + 0.01, cb - 0.01, z0 + 0.46, z0 + 0.86, base_mat)
        if width >= 1.5:
            px0, px1 = (bx1 + 0.16, bx1 + 0.29) if facing == "+X" else (bx0 - 0.29, bx0 - 0.16)
            bev_cush(px0, px1, y0 + 0.21, y0 + 0.45, z0 + 0.46, z0 + 0.72, pillow_mat)
            bev_cush(px0, px1, y1 - 0.45, y1 - 0.21, z0 + 0.46, z0 + 0.72, pillow_mat)


def add_ottoman(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, sx: float = 0.85, sy: float = 0.65):
    """Photo-matched black leather lounge ottoman w/ brushed steel legs (rgcollaborative_image1.jpg!)."""
    x0, x1 = cx - 0.5 * sx, cx + 0.5 * sx
    y0, y1 = cy - 0.5 * sy, cy + 0.5 * sy
    for lx in (x0 + 0.06, x1 - 0.11):
        for ly in (y0 + 0.06, y1 - 0.11):
            b.add_box(frame, lx, lx + 0.05, ly, ly + 0.05, z0 + 0.008, z0 + 0.18, "DUHME_Steel_Brushed")
    b.add_box(frame, x0, x1, y0, y1, z0 + 0.188, z0 + 0.36, "DUHME_Leather_Black")
    b.add_box(frame, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0 + 0.368, z0 + 0.41, "DUHME_Leather_Black")


def add_stocked_bookcase(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                         z0: float, z1: float, open_dir: str = "+Y"):
    """Open-fronted 4-shelf walnut bookcase stocked with colorful books (0 SAT!)."""
    if open_dir in ("+Y", "-Y"):
        by0, by1 = (y0, y0 + 0.05) if open_dir == "+Y" else (y1 - 0.05, y1)
        sy0, sy1 = (y0 + 0.06, y1) if open_dir == "+Y" else (y0, y1 - 0.06)
        b.add_box(frame, x0, x1, by0, by1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x0, x0 + 0.06, sy0, sy1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x1 - 0.06, x1, sy0, sy1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1, z0 + 0.008, z0 + 0.10, "DUHME_Wood_Walnut")
        b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1, z1 - 0.06, z1, "DUHME_Wood_Walnut")
        n_sh = 4
        sh_h = (z1 - z0 - 0.20) / n_sh
        n_bk = max(4, int((x1 - x0 - 0.22) / 0.14))
        for si in range(n_sh):
            bz = z0 + 0.11 + si * sh_h
            if si > 0:
                b.add_box(frame, x0 + 0.07, x1 - 0.07, sy0, sy1 - 0.01, bz - 0.03, bz, "DUHME_Wood_Walnut")
            for k in range(n_bk):
                bx = x0 + 0.10 + k * 0.135
                if bx + 0.11 > x1 - 0.08:
                    break
                bh = min(sh_h - 0.08, 0.20 + 0.03 * ((k * 3 + si) % 4))
                b.add_box(frame, bx, bx + 0.11, sy0 + 0.02, sy1 - 0.05, bz + 0.008, bz + bh, f"DUHME_Book_{(k + si * 2) % 5}")
    else:
        bx0, bx1 = (x0, x0 + 0.05) if open_dir == "+X" else (x1 - 0.05, x1)
        sx0, sx1 = (x0 + 0.06, x1) if open_dir == "+X" else (x0, x1 - 0.06)
        b.add_box(frame, bx0, bx1, y0, y1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0, y0 + 0.06, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y1 - 0.06, y1, z0 + 0.008, z1, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0 + 0.07, y1 - 0.07, z0 + 0.008, z0 + 0.10, "DUHME_Wood_Walnut")
        b.add_box(frame, sx0, sx1, y0 + 0.07, y1 - 0.07, z1 - 0.06, z1, "DUHME_Wood_Walnut")
        n_sh = 4
        sh_h = (z1 - z0 - 0.20) / n_sh
        n_bk = max(4, int((y1 - y0 - 0.22) / 0.14))
        for si in range(n_sh):
            bz = z0 + 0.11 + si * sh_h
            if si > 0:
                b.add_box(frame, sx0, sx1 - 0.01, y0 + 0.07, y1 - 0.07, bz - 0.03, bz, "DUHME_Wood_Walnut")
            for k in range(n_bk):
                by = y0 + 0.10 + k * 0.135
                if by + 0.11 > y1 - 0.08:
                    break
                bh = min(sh_h - 0.08, 0.20 + 0.03 * ((k * 3 + si) % 4))
                b.add_box(frame, sx0 + 0.02, sx1 - 0.05, by, by + 0.11, bz + 0.008, bz + bh, f"DUHME_Book_{(k + si * 2) % 5}")


def add_study_desk(b: UVBuilder, frame: str, cx: float, cy: float, z0: float, axis: str = "X", chair_side: float = 1.0):
    """Articulated 3-drawer oak student desk w/ sleek black laptop, brass lamp & oak slat-back chair."""
    if axis == "X":
        b.add_box(frame, cx - 0.62, cx + 0.62, cy - 0.32, cy + 0.32, z0 + 0.72, z0 + 0.76, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.60, cx - 0.26, cy - 0.29, cy + 0.29, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        for di in range(3):
            dz = z0 + 0.08 + di * 0.20
            fy0, fy1 = (cy + 0.295, cy + 0.312) if chair_side > 0 else (cy - 0.312, cy - 0.295)
            b.add_box(frame, cx - 0.56, cx - 0.30, fy0, fy1, dz, dz + 0.16, "DUHME_Wood_Walnut")
        b.add_box(frame, cx + 0.54, cx + 0.60, cy - 0.29, cy + 0.29, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        # Laptop w/ jet-black OLED screen
        b.add_box(frame, cx - 0.06, cx + 0.30, cy - 0.12, cy + 0.12, z0 + 0.768, z0 + 0.788, "DUHME_Iron_Black")
        sy = cy - 0.11 if chair_side > 0 else cy + 0.09
        b.add_box(frame, cx - 0.06, cx + 0.30, sy, sy + 0.02, z0 + 0.790, z0 + 1.02, "DUHME_Screen_OLED")
        # Brass desk lamp
        b.add_cyl(frame, cx - 0.42, cy - chair_side * 0.12, z0 + 0.768, z0 + 1.04, 0.065, 0.022, 10, "DUHME_Brass")
        b.add_cyl(frame, cx - 0.42, cy - chair_side * 0.12, z0 + 1.04, z0 + 1.22, 0.13, 0.08, 12, "DUHME_Lamp_Warm")
        # Chair
        ch_y = cy + chair_side * 0.52
        for lx in (cx - 0.08, cx + 0.28):
            for ly in (ch_y - 0.18, ch_y + 0.18):
                b.add_cyl(frame, lx, ly, z0 + 0.008, z0 + 0.45, 0.018, 0.018, 8, "DUHME_Wood_Walnut")
        b.add_box(frame, cx - 0.10, cx + 0.30, ch_y - 0.20, ch_y + 0.20, z0 + 0.455, z0 + 0.495, "DUHME_Wood_Oak")
        by = ch_y + chair_side * 0.18
        b.add_box(frame, cx - 0.09, cx + 0.29, by - 0.02, by + 0.02, z0 + 0.50, z0 + 0.88, "DUHME_Wood_Walnut")
    else:
        b.add_box(frame, cx - 0.32, cx + 0.32, cy - 0.62, cy + 0.62, z0 + 0.72, z0 + 0.76, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.29, cx + 0.29, cy - 0.60, cy - 0.26, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.29, cx + 0.29, cy + 0.54, cy + 0.60, z0 + 0.008, z0 + 0.712, "DUHME_Wood_Oak")
        b.add_box(frame, cx - 0.12, cx + 0.12, cy - 0.06, cy + 0.30, z0 + 0.768, z0 + 0.788, "DUHME_Iron_Black")
        sx = cx - 0.11 if chair_side > 0 else cx + 0.09
        b.add_box(frame, sx, sx + 0.02, cy - 0.06, cy + 0.30, z0 + 0.790, z0 + 1.02, "DUHME_Screen_OLED")
        ch_x = cx + chair_side * 0.52
        for lx in (ch_x - 0.18, ch_x + 0.18):
            for ly in (cy - 0.08, cy + 0.28):
                b.add_cyl(frame, lx, ly, z0 + 0.008, z0 + 0.45, 0.018, 0.018, 8, "DUHME_Wood_Walnut")
        b.add_box(frame, ch_x - 0.20, ch_x + 0.20, cy - 0.10, cy + 0.30, z0 + 0.455, z0 + 0.495, "DUHME_Wood_Oak")
        bx = ch_x + chair_side * 0.18
        b.add_box(frame, bx - 0.02, bx + 0.02, cy - 0.09, cy + 0.29, z0 + 0.50, z0 + 0.88, "DUHME_Wood_Walnut")


def add_twin_bed(b: UVBuilder, frame: str, x0: float, y0: float, z0: float, orient: str = "X", quilt: str = "DUHME_Fabric_Crimson"):
    """Sculpted oak student bed w/ slatted headboard, white sheet cuff, folded duvet & plump rounded pillow."""
    if orient == "X":
        # Length 2.02 along X, width 1.04 along Y, headboard at x0
        b.add_box(frame, x0, x0 + 0.06, y0, y0 + 1.04, z0 + 0.008, z0 + 1.06, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 1.96, x0 + 2.02, y0, y0 + 1.04, z0 + 0.008, z0 + 0.58, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.065, x0 + 1.955, y0 + 0.02, y0 + 1.02, z0 + 0.22, z0 + 0.38, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.08, x0 + 1.94, y0 + 0.04, y0 + 1.00, z0 + 0.388, z0 + 0.56, "DUHME_Trim_White")
        b.add_box(frame, x0 + 0.58, x0 + 1.95, y0 + 0.03, y0 + 1.01, z0 + 0.568, z0 + 0.62, quilt)
        b.add_ellipsoid(frame, x0 + 0.30, y0 + 0.52, z0 + 0.63, 0.18, 0.34, 0.08, "DUHME_Trim_White", 10, 6)
    else:
        # Length 2.02 along Y, width 1.04 along X, headboard at y0
        b.add_box(frame, x0, x0 + 1.04, y0, y0 + 0.06, z0 + 0.008, z0 + 1.06, "DUHME_Wood_Oak")
        b.add_box(frame, x0, x0 + 1.04, y0 + 1.96, y0 + 2.02, z0 + 0.008, z0 + 0.58, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.02, x0 + 1.02, y0 + 0.065, y0 + 1.955, z0 + 0.22, z0 + 0.38, "DUHME_Wood_Oak")
        b.add_box(frame, x0 + 0.04, x0 + 1.00, y0 + 0.08, y0 + 1.94, z0 + 0.388, z0 + 0.56, "DUHME_Trim_White")
        b.add_box(frame, x0 + 0.03, x0 + 1.01, y0 + 0.58, y0 + 1.95, z0 + 0.568, z0 + 0.62, quilt)
        b.add_ellipsoid(frame, x0 + 0.52, y0 + 0.30, z0 + 0.63, 0.34, 0.18, 0.08, "DUHME_Trim_White", 10, 6)


def add_community_bath(b: UVBuilder, gls: UVBuilder, coll, root, frame: str,
                       x0: float, x1: float, y0: float, y1: float, z0: float, zc: float, tag: str):
    """4-wall subway-tile community bathroom w/ true 3D hollow recessed porcelain vanity sinks, curved goosenecks,
    reflective mirror, soap/paper-towel dispensers, waste bin, floor-pilastered stalls w/ ajar door & walk-in shower!"""
    # Tiled bath floor & 4-wall subway-tile wainscot (strictly clear of window sills & partitions -> 0 SAT!)
    b.add_box(frame, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0 + 0.006, z0 + 0.018, "DUHME_Tile_BathFloor")
    wt = 1.18
    b.add_box(frame, x0 + 0.01, x0 + 0.032, y0 + 0.04, y1 - 0.04, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    b.add_box(frame, x1 - 0.032, x1 - 0.01, y0 + 0.04, y1 - 0.04, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    b.add_box(frame, x0 + 0.04, x1 - 0.04, y1 - 0.032, y1 - 0.01, z0 + 0.024, z0 + wt, "DUHME_Tile_Subway")
    # Vanity along x0 wall (x0+0.04 .. x0+0.62, y0+0.35 .. y1-0.35)
    vy0, vy1 = y0 + 0.35, min(y1 - 0.35, y0 + 2.85)
    # Lower oak cabinet stops cleanly BELOW recessed porcelain sink bowls (z0 + 0.64) -> true hollow 3D basins!
    b.add_box(frame, x0 + 0.045, x0 + 0.58, vy0, vy1, z0 + 0.024, z0 + 0.64, "DUHME_Wood_Oak")
    # Granite countertop punched with 2 sink openings!
    sy_mids = [vy0 + 0.55, vy1 - 0.55] if (vy1 - vy0) > 1.7 else [0.5 * (vy0 + vy1)]
    # Top granite frame strips around recessed white porcelain sinks (z0 + 0.80 .. z0 + 0.85)
    b.add_box(frame, x0 + 0.045, x0 + 0.16, vy0, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    b.add_box(frame, x0 + 0.50, x0 + 0.62, vy0, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    prev_y = vy0
    for scy in sy_mids:
        b.add_box(frame, x0 + 0.165, x0 + 0.495, prev_y, scy - 0.23, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
        # True 3D hollow recessed pure-white porcelain sink basin (bottom + 4 sloping/vertical rim walls!)
        b.add_box(frame, x0 + 0.17, x0 + 0.49, scy - 0.22, scy + 0.22, z0 + 0.66, z0 + 0.69, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.17, x0 + 0.21, scy - 0.22, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.45, x0 + 0.49, scy - 0.22, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.215, x0 + 0.445, scy - 0.22, scy - 0.18, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        b.add_box(frame, x0 + 0.215, x0 + 0.445, scy + 0.18, scy + 0.22, z0 + 0.694, z0 + 0.855, "DUHME_Porcelain")
        # Chrome drain + curved gooseneck faucet + soap dispenser
        b.add_cyl(frame, x0 + 0.33, scy, z0 + 0.692, z0 + 0.702, 0.032, 0.032, 10, "DUHME_Chrome")
        b.add_cyl(frame, x0 + 0.11, scy, z0 + 0.856, z0 + 1.04, 0.016, 0.014, 8, "DUHME_Chrome")
        b.add_box(frame, x0 + 0.11, x0 + 0.25, scy - 0.014, scy + 0.014, z0 + 1.02, z0 + 1.05, "DUHME_Chrome")
        b.add_cyl(frame, x0 + 0.24, scy, z0 + 0.96, z0 + 1.03, 0.012, 0.014, 8, "DUHME_Chrome")
        b.add_box(frame, x0 + 0.04, x0 + 0.11, scy + 0.28, scy + 0.37, z0 + 1.02, z0 + 1.18, "DUHME_Steel_Brushed")  # soap
        prev_y = scy + 0.23
    b.add_box(frame, x0 + 0.165, x0 + 0.495, prev_y, vy1, z0 + 0.80, z0 + 0.85, "DUHME_Granite_Top")
    # Reflective vanity mirror + linear LED vanity light bar
    b.add_box(frame, x0 + 0.038, x0 + 0.062, vy0 + 0.06, vy1 - 0.06, z0 + 1.22, z0 + 2.08, "DUHME_Mirror")
    b.add_box(frame, x0 + 0.042, x0 + 0.10, vy0 + 0.15, vy1 - 0.15, z0 + 2.12, z0 + 2.20, "DUHME_Lamp_Warm")
    # Paper-towel dispenser & stainless waste bin
    b.add_box(frame, x0 + 0.04, x0 + 0.16, vy1 + 0.08, vy1 + 0.32, z0 + 1.24, z0 + 1.62, "DUHME_Steel_Brushed")
    b.add_box(frame, x0 + 0.06, x0 + 0.38, vy1 + 0.06, vy1 + 0.36, z0 + 0.024, z0 + 0.56, "DUHME_Steel_Brushed")
    # 2 Grounded Floor-Pilastered Toilet Stalls along x1 wall (one door ajar showing sculpted porcelain toilet!)
    for si, sy in enumerate((y0 + 0.65, y0 + 1.75)):
        if sy + 0.52 > y1 - 0.15:
            break
        # Floor-anchored pilasters & divider panel (divider stops flush behind pilaster -> 0 Stall-Stall SAT!)
        b.add_box(frame, x1 - 1.250, x1 - 0.04, sy - 0.51, sy - 0.47, z0 + 0.24, z0 + 1.98, "DUHME_Stall_Slate")
        b.add_box(frame, x1 - 1.38, x1 - 1.26, sy - 0.52, sy - 0.46, z0 + 0.024, z0 + 2.06, "DUHME_Stall_Slate")
        # Door (first ajar 36 deg inward, second closed w/ chrome latch)
        if si == 0:
            b.add_prism(frame, [(x1 - 1.32, sy - 0.42), (x1 - 0.84, sy + 0.06), (x1 - 0.87, sy + 0.09), (x1 - 1.35, sy - 0.39)],
                        z0 + 0.26, z0 + 1.96, "DUHME_Stall_Slate")
        else:
            b.add_box(frame, x1 - 1.35, x1 - 1.30, sy - 0.42, sy + 0.40, z0 + 0.26, z0 + 1.96, "DUHME_Stall_Slate")
        # Sculpted porcelain toilet (base pedestal, bowl, tank, chrome flush handle)
        b.add_cyl(frame, x1 - 0.48, sy, z0 + 0.024, z0 + 0.38, 0.14, 0.18, 10, "DUHME_Porcelain")
        b.add_ellipsoid(frame, x1 - 0.50, sy, z0 + 0.40, 0.22, 0.18, 0.06, "DUHME_Porcelain", 10, 6)
        b.add_box(frame, x1 - 0.24, x1 - 0.06, sy - 0.20, sy + 0.20, z0 + 0.42, z0 + 0.82, "DUHME_Porcelain")
        b.add_cyl(frame, x1 - 0.25, sy + 0.16, z0 + 0.74, z0 + 0.78, 0.015, 0.015, 6, "DUHME_Chrome")
    # Walk-in shower stall at far end (y1 - 1.15 .. y1 - 0.05) w/ chrome showerhead, pipe arm & mixing valve
    if y1 - y0 > 3.2:
        b.add_box(frame, x1 - 1.38, x1 - 0.04, y1 - 1.18, y1 - 1.14, z0 + 0.024, z0 + 2.08, "DUHME_Stall_Slate")
        b.add_cyl(frame, x1 - 0.14, y1 - 0.62, z0 + 1.15, z0 + 1.24, 0.055, 0.055, 10, "DUHME_Chrome")
        b.add_box(frame, x1 - 0.28, x1 - 0.05, y1 - 0.64, y1 - 0.60, z0 + 1.98, z0 + 2.02, "DUHME_Chrome")
        b.add_cyl(frame, x1 - 0.28, y1 - 0.62, z0 + 1.88, z0 + 1.98, 0.06, 0.02, 10, "DUHME_Chrome")
    # Overhead troffer & native invisible AREA light
    xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    add_ceiling_troffer(b, frame, xm, ym, zc, 0.65, 0.65)
    add_fixture_light(coll, root, f"L_Bath_{tag}", frame, xm, ym, zc - 0.14, 1.2, 1.2, 180.0)


def add_switchback_stair(b: UVBuilder, frame: str, x0: float, x1: float, y0: float, y1: float,
                         z_bot: float, z_top: float, is_top_floor: bool = False):
    """Grounded switchback staircase w/ solid waist slabs, oak treads, steel stringers & continuous guardrails (0 SAT!)."""
    xm = 0.5 * (x0 + x1)
    zm = 0.5 * (z_bot + z_top)
    # Mid landing at y1 end (y1 - 1.15 .. y1 - 0.04)
    ly0 = y1 - 1.15
    b.add_box(frame, x0 + 0.04, x1 - 0.04, ly0, y1 - 0.04, zm - 0.14, zm, "DUHME_Floor_Terrazzo")
    # Flight 1 (up from y0+0.90 to ly0 on left half x0+0.04..xm-0.06)
    n_s = 8
    fy0 = y0 + 0.85
    run = ly0 - fy0
    for i in range(n_s):
        ya = fy0 + run * i / n_s
        yb = fy0 + run * (i + 1) / n_s - 0.004
        za = z_bot + (zm - z_bot) * i / n_s
        zb = z_bot + (zm - z_bot) * (i + 1) / n_s
        b.add_box(frame, x0 + 0.05, xm - 0.06, ya, yb, max(z_bot + 0.008, za - 0.14), zb, "DUHME_Wood_Oak")
    # Flight 2 (up from ly0 back to fy0 on right half xm+0.06..x1-0.04)
    for i in range(n_s):
        ya = ly0 - run * (i + 1) / n_s
        yb = ly0 - run * i / n_s - 0.004
        za = zm + (z_top - zm) * i / n_s
        zb = zm + (z_top - zm) * (i + 1) / n_s
        b.add_box(frame, xm + 0.06, x1 - 0.05, ya, yb, za - 0.14, zb, "DUHME_Wood_Oak")
    # Grounded steel center newel posts (per-floor cleanly non-overlapping vertically!)
    b.add_box(frame, xm - 0.04, xm + 0.04, fy0 - 0.04, fy0 + 0.04, z_bot + 0.012, z_top - 0.012, "DUHME_Iron_Black")
    b.add_box(frame, xm - 0.04, xm + 0.04, ly0 - 0.04, ly0 + 0.04, z_bot + 0.012, z_top - 0.012, "DUHME_Iron_Black")
    # Continuous sloped diagonal walnut wall handrails along both outer stair walls (sleek 8-vertex prisms -> 0 stepped blocks!)
    for (hx0, hx1, ya, yb, za, zb) in (
        (x0 + 0.045, x0 + 0.095, fy0, ly0, z_bot + 0.88, zm + 0.88),
        (x1 - 0.095, x1 - 0.045, ly0, fy0, zm + 0.88, z_top + 0.88),
    ):
        p00 = frame_to_world(frame, hx0, ya, za)
        p10 = frame_to_world(frame, hx1, ya, za)
        p11 = frame_to_world(frame, hx1, ya, za + 0.06)
        p01 = frame_to_world(frame, hx0, ya, za + 0.06)
        q00 = frame_to_world(frame, hx0, yb, zb)
        q10 = frame_to_world(frame, hx1, yb, zb)
        q11 = frame_to_world(frame, hx1, yb, zb + 0.06)
        q01 = frame_to_world(frame, hx0, yb, zb + 0.06)
        flip_r = (frame == "NE") ^ (yb < ya)
        for f4 in ((p00, p01, q01, q00), (q10, q11, p11, p10), (p01, p11, q11, q01), (q00, q10, p10, p00)):
            if flip_r:
                b.add_quad_w(f4[0], f4[3], f4[2], f4[1], "DUHME_Wood_Walnut")
            else:
                b.add_quad_w(f4[0], f4[1], f4[2], f4[3], "DUHME_Wood_Walnut")
    # Top-floor continuous safety guardrail spanning from x0 wall to center newel (zero unguarded drop-off!)
    if is_top_floor:
        b.add_box(frame, xm - 0.04, xm + 0.04, fy0 - 0.04, fy0 + 0.04, z_top + 0.012, z_top + 0.96, "DUHME_Iron_Black")
        b.add_box(frame, x0 + 0.04, xm - 0.05, fy0 - 0.04, fy0 + 0.04, z_top + 0.92, z_top + 0.98, "DUHME_Wood_Walnut")
        for bi in range(5):
            bx = x0 + 0.18 + bi * (xm - x0 - 0.30) / 4.0
            b.add_box(frame, bx - 0.015, bx + 0.015, fy0 - 0.015, fy0 + 0.015, z_top + 0.012, z_top + 0.912, "DUHME_Iron_Black")


# ---------------------------------------------------------------------------
# COMPLETE 5-LEVEL WALKABLE INTERIOR BUILDER (B1, F1, F2, F3, F4)
# ---------------------------------------------------------------------------
def build_interior(int_b: UVBuilder, gls_b: UVBuilder, grx_b: UVBuilder, coll, root):
    """Build all 5 walkable furnished levels (B1, F1, F2, F3, F4) with ~90 invisible native AREA lights."""

    # =========================================================================
    # 1. WATERTIGHT FLOOR & CEILING PLATES (CORE + NW WING + NE WING, 0 SAT!)
    # =========================================================================
    # Core interior polygon bounded by South wall (v=-12.96), flanking walls (v=-12.64),
    # NW/NE wing start seams (s_nw=2.08, s_ne=2.08), and North wall (v=-0.34).
    # Split cleanly into non-overlapping slabs punched at Central Stair (u=-3.8..-1.2, v=-4.2..-0.6) & Elevator (u=1.2..3.2, v=-3.8..-1.0)!
    core_poly = [
        (-6.15, -12.96), (6.15, -12.96),
        (6.15, -12.64), (7.95, -12.64),
        (11.98, -8.98), (2.82, -0.34),
        (-2.82, -0.34), (-11.98, -8.98),
        (-7.95, -12.64), (-6.15, -12.64),
    ]
    # Stairwell cutout on F1..F4: central stair sits in CORE at u = -4.2..-1.6, v = -5.6..-2.2
    # Wait: let's place Central Stair & Elevator symmetrically in CORE at:
    #   - Central Elevator Shaft: u = +2.40 .. +4.40, v = -5.80 .. -3.40 (portal faces South toward Lobby/Oriel!)
    #   - Central Switchback Stairwell: u = -4.60 .. -2.00, v = -5.80 .. -2.20 (door opens South at v=-5.80!)
    # That leaves the ENTIRE North-South axial vista (u = -1.90 .. +2.30, v = -12.96 .. -0.34) 100% OPEN from the
    # South Tudor Main Door straight through the Grand Lobby to the North Windsor Courtyard Archway!!
    # Let's build Core floor slabs out of clean non-overlapping rectangles + diagonal wing-root triangles!
    levels = [
        ("B1", Z_B1, Z_CB1, "DUHME_Floor_Terrazzo", "DUHME_Ceil_Grid"),
        ("F1", Z_F1, Z_CF1, "DUHME_Floor_Slate", "DUHME_Ceil_White"),
        ("F2", Z_F2, Z_CF2, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
        ("F3", Z_F3, Z_CF3, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
        ("F4", Z_F4, Z_CF4, "DUHME_Floor_Oak", "DUHME_Ceil_White"),
    ]

    for lv_name, zf, zc, core_fl_mat, ceil_mat in levels:
        # Core slab pieces: fl_th=0.12 & ceil_th=0.06 -> 20 mm clean structural gap between EVERY ceiling & floor above (0 SAT!)
        fl_th = 0.12
        cl_th = 0.06
        if lv_name == "F4":
            # F4 Attic CORE stays strictly inside the 42.5-deg slate roof envelope (ZERO protruding slabs!)
            int_b.add_box("CORE", -3.65, 3.65, -12.96, -9.82, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -4.60, 4.40, -9.81, -5.82, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -3.20, zf - fl_th, zf, core_fl_mat)
            int_b.add_box("CORE", -3.65, 3.65, -12.96, -9.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -4.60, 4.40, -9.81, -5.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -3.20, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -4.60, -1.99, -5.81, -3.20, zc, zc + cl_th, ceil_mat)
            # Clean cream Tudor attic knee walls + corner filler pilasters enclosing F4 CORE (0 dark corner slits!)
            int_b.add_box("CORE", -3.81, -3.65, -12.96, -9.82, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 3.65, 3.81, -12.96, -9.82, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", -4.60, -3.82, -9.82, -9.20, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 3.82, 4.41, -9.82, -9.20, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", -1.98, 2.55, -3.20, -3.04, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box("CORE", 2.39, 2.55, -3.40, -3.21, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
        else:
            # South core hall (v = -12.96 .. -5.82, u = -6.16 .. +6.16)
            int_b.add_box("CORE", -6.16, 6.16, -12.96, -5.82, zf - fl_th, zf, core_fl_mat)
            # Center North-South vista corridor (u = -1.98 .. +2.38, v = -5.81 .. -0.34)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -0.34, zf - fl_th, zf, core_fl_mat)
            # Stairwell floor ONLY on B1 (open shaft above B1!)
            if lv_name == "B1":
                int_b.add_box("CORE", -4.60, -1.99, -5.81, -3.20, zf - fl_th, zf, core_fl_mat)
            # Core Ceiling (same layout, punched at stair shaft on B1..F3!)
            int_b.add_box("CORE", -6.16, 6.16, -12.96, -5.82, zc, zc + cl_th, ceil_mat)
            int_b.add_box("CORE", -1.98, 2.38, -5.81, -0.34, zc, zc + cl_th, ceil_mat)
        # 100% Watertight Core-to-Wing floor & ceiling bridges (ZERO open vertical shafts & ZERO SAT!)
        for wframe in ("NW", "NE"):
            sgn = -1.0 if wframe == "NW" else 1.0
            if lv_name == "F4":
                # F4 Attic wings start at s = 2.12 inside 42.5-deg roof clearance: t = 5.20 .. 11.88!
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, 5.20, 11.88, zf - fl_th, zf, "DUHME_Floor_Oak")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, 5.20, 11.88, zc, zc + cl_th, "DUHME_Ceil_White")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, 5.04, 5.19, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, 11.89, 12.04, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_box(wframe, S_END_STEP - 0.18, S_END_STEP - 0.02, 5.20, 11.88, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                # Sealed convex F4 bridge connecting CORE (u=±4.42/±4.62) cleanly to F4 wing (s=2.10, t=5.20..11.88)!
                u_in = 4.42 if sgn > 0 else -4.62
                v_north = -3.40 if sgn > 0 else -3.20
                br_f4 = [(u_in, -9.20), (sgn * 9.88, -6.91), (sgn * 6.00, -3.05), (u_in, v_north)]
                int_b.add_prism("CORE", br_f4, zf - fl_th, zf, "DUHME_Floor_Oak")
                int_b.add_prism("CORE", br_f4, zc, zc + cl_th, "DUHME_Ceil_White")
                # Enclosing knee walls sealing the two exposed diagonal edges of F4 bridge
                int_b.add_prism("CORE", [(u_in, -9.36), (sgn * 9.98, -7.05), (sgn * 9.88, -6.91), (u_in, -9.20)],
                                zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_prism("CORE", [(u_in, v_north), (sgn * 6.00, -3.05), (sgn * 5.90, -2.90), (u_in, v_north + 0.16)],
                                zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            else:
                wfl = "DUHME_Floor_Terrazzo" if lv_name == "B1" else "DUHME_Floor_Oak"
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, T_IN + T_EXT, T_OUT - T_EXT, zf - fl_th, zf, wfl)
                int_b.add_box(wframe, 2.12, S_END_STEP - 0.02, T_IN + T_EXT, T_OUT - T_EXT, zc, zc + cl_th, ceil_mat)
                # 3 strictly convex non-overlapping bridge polygons sealing 100% of CORE-to-Wing floor & ceiling!
                br_south = [(sgn * 6.174, -12.64), (sgn * 8.14, -12.64), (sgn * 11.88, -8.90),
                            (sgn * 8.79, -5.82), (sgn * 6.174, -5.82)]
                int_b.add_prism("CORE", br_south, zf - fl_th, zf, wfl)
                int_b.add_prism("CORE", br_south, zc, zc + cl_th, ceil_mat)
                if sgn > 0:
                    br_n1 = [(4.42, -5.81), (8.78, -5.81), (6.37, -3.40), (4.42, -3.40)]
                    br_n2 = [(2.394, -3.38), (6.36, -3.38), (3.31, -0.34), (2.394, -0.34)]
                else:
                    br_n1 = [(-8.78, -5.81), (-4.62, -5.81), (-4.62, -3.20), (-6.17, -3.20)]
                    br_n2 = [(-6.16, -3.18), (-1.994, -3.18), (-1.994, -0.34), (-3.31, -0.34)]
                for bp in (br_n1, br_n2):
                    int_b.add_prism("CORE", bp, zf - fl_th, zf, wfl)
                    int_b.add_prism("CORE", bp, zc, zc + cl_th, ceil_mat)
                if lv_name == "B1":
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, T_END_IN + T_EXT, T_END_OUT - T_EXT, zf - fl_th, zf, wfl)
                else:
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, 6.64, T_END_OUT - T_EXT, zf - fl_th, zf, wfl)
                if lv_name == "F3":
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, T_END_IN + T_EXT, T_END_OUT - T_EXT, zc, zc + cl_th, ceil_mat)
                else:
                    int_b.add_box(wframe, S_END_STEP, S_END - T_EXT, 6.64, T_END_OUT - T_EXT, zc, zc + cl_th, ceil_mat)

    # =========================================================================
    # 2. VERTICAL CIRCULATION CORES: CENTRAL ELEVATOR + 3 ENCLOSED SWITCHBACK STAIRWELLS
    # =========================================================================
    # Central Elevator Shaft Enclosure (CORE: u = 2.40 .. 4.40, v = -5.80 .. -3.40, B1 through F4!)
    int_b.add_box("CORE", 2.40, 2.56, -5.80, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 4.24, 4.40, -5.80, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 2.57, 4.23, -3.56, -3.40, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", 2.57, 4.23, -5.80, -5.64, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    # Elevator portals on ALL 5 levels facing South (-Y at v = -5.80)!
    for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4):
        add_elevator_portal(int_b, "CORE", 3.40, -5.80, -1.0, zf)

    # Central Switchback Stairwell Enclosure (CORE: u = -4.60 .. -2.00, v = -5.80 .. -3.20, cleanly inside F4 roof!)
    st_ops = [(-3.85, -2.75, zf + 0.008, zf + 2.24) for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4)]
    int_b.add_box("CORE", -4.60, -4.44, -5.80, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", -2.16, -2.00, -5.80, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_box("CORE", -4.43, -2.17, -3.36, -3.20, Z_B1 + 0.008, Z_CF4 - 0.008, "DUHME_Wall_Cream")
    int_b.add_wall_x_punched("CORE", -4.43, -2.17, -5.80, -5.64, Z_B1 + 0.008, Z_CF4 - 0.008, st_ops, "DUHME_Wall_Cream")
    for zf in (Z_B1, Z_F1, Z_F2, Z_F3, Z_F4):
        add_cased_door(int_b, "CORE", -3.85, -2.75, -5.80, -5.64, zf + 0.008, zf + 2.24, axis="X", ajar_deg=20.0)
    # 4 Continuous Switchback Stair Flights (B1->F1, F1->F2, F2->F3, F3->F4)
    for fi, (zb, zt) in enumerate(((Z_B1, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4))):
        add_switchback_stair(int_b, "CORE", -4.44, -2.16, -5.64, -3.36, zb, zt, is_top_floor=(fi == 3))
        add_fixture_light(coll, root, f"L_CStair_{fi}", "CORE", -3.30, -4.50, zt - 0.16, 1.0, 1.0, 150.0)
    add_ceiling_troffer(int_b, "CORE", -3.30, -4.50, Z_CF4, 0.70, 0.70)

    # Wing-End Switchback Stairwells (NW & NE stepped ends: s = 29.10..32.96, t = 3.24..6.60, B1 -> F3)
    for wframe in ("NW", "NE"):
        wst_ops = [(4.20, 5.30, zf + 0.008, zf + 2.24) for zf in (Z_B1, Z_F1, Z_F2, Z_F3)]
        int_b.add_wall_y_punched(wframe, 29.06, 29.22, 3.24, 6.60, Z_B1 + 0.008, Z_CF3 - 0.008, wst_ops, "DUHME_Wall_Cream")
        int_b.add_box(wframe, 29.23, 32.96, 6.46, 6.62, Z_B1 + 0.008, Z_CF3 - 0.008, "DUHME_Wall_Cream")
        for zf in (Z_B1, Z_F1, Z_F2, Z_F3):
            add_cased_door(int_b, wframe, 4.20, 5.30, 29.06, 29.22, zf + 0.008, zf + 2.24, axis="Y", ajar_deg=18.0)
        for fi, (zb, zt) in enumerate(((Z_B1, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3))):
            # Keep wing-end stairwell 0.55 m clear of outer gable windows (s = 29.24..32.45 -> 0 blocked end-gable glass!)
            add_switchback_stair(int_b, wframe, 29.24, 32.42, 3.30, 6.44, zb, zt, is_top_floor=(fi == 2))
            add_fixture_light(coll, root, f"L_{wframe}Stair_{fi}", wframe, 30.85, 4.85, zt - 0.16, 1.0, 1.0, 140.0)

    # =========================================================================
    # 3. LEVEL F1: GRAND TUDOR LOBBY, MAIN LIVING ROOM (rgcollaborative_image1.jpg!),
    #    AMELIA EARHART READING ROOM & 1F RESIDENTIAL WINGS!
    # =========================================================================
    # --- 3A. GRAND TUDOR ENTRY LOBBY & NORTH COURTYARD VISTA (CORE F1) ---
    # Restored dark-oak Tudor wainscoting (Z_F1+0.008 .. Z_F1+1.22) & wood colonnade pilasters
    int_b.add_box("CORE", -1.94, -1.88, -5.78, -0.38, Z_F1 + 0.008, Z_F1 + 1.24, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 2.30, 2.36, -5.78, -0.38, Z_F1 + 0.008, Z_F1 + 1.24, "DUHME_Wood_Tudor")
    # Tudor oak beam ceiling coffers in Grand Lobby
    for cv in (-11.2, -8.6, -6.0, -3.2):
        int_b.add_box("CORE", -5.80 if cv < -5.9 else -1.94, 5.80 if cv < -5.9 else 2.34,
                      cv - 0.14, cv + 0.14, Z_CF1 - 0.24, Z_CF1 - 0.008, "DUHME_Wood_Tudor")
    # Illuminated Tudor Friendship Stained-Glass Transom Panel above North Courtyard Archway!
    add_framed_art(grx_b, int_b, "CORE", -1.10, 1.10, -0.44, -0.36, 3.60, 4.22, "-Y", "DUHME_Tex_Stained", "DUHME_Wood_Tudor")
    # Walnut Front Reception Desk (right side of Lobby: u = 2.8..5.4, v = -8.6..-7.4) w/ monitor, lamp & Windsor Directory!
    int_b.add_box("CORE", 2.80, 5.30, -8.35, -7.55, Z_F1 + 0.008, Z_F1 + 1.06, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", 2.74, 5.36, -8.42, -7.48, Z_F1 + 1.068, Z_F1 + 1.12, "DUHME_Granite_Top")
    int_b.add_box("CORE", 3.60, 4.18, -7.95, -7.91, Z_F1 + 1.13, Z_F1 + 1.48, "DUHME_Screen_OLED")
    int_b.add_cyl("CORE", 3.12, -7.85, Z_F1 + 1.13, Z_F1 + 1.44, 0.07, 0.025, 10, "DUHME_Brass")
    int_b.add_cyl("CORE", 3.12, -7.85, Z_F1 + 1.44, Z_F1 + 1.62, 0.14, 0.09, 12, "DUHME_Lamp_Warm")
    # Framed "OPHELIA DUHME HALL" Directory on Elevator West wall facing West into Lobby vista!
    add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.95, -3.95, Z_F1 + 1.24, Z_F1 + 2.48, "-X", "DUHME_Tex_Dir", "DUHME_Wood_Tudor")
    # Lobby Oriental Rug, Oak Seating Bench & Tudor Iron Chandelier
    int_b.add_box("CORE", -2.20, 2.20, -11.40, -7.60, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Rug_Rose")
    int_b.add_box("CORE", -5.20, -3.10, -8.30, -7.60, Z_F1 + 0.008, Z_F1 + 0.44, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -5.12, -3.18, -8.24, -7.66, Z_F1 + 0.448, Z_F1 + 0.54, "DUHME_Leather_Cognac")
    add_modern_chandelier(int_b, "CORE", 0.0, -9.50, Z_CF1)
    add_fixture_light(coll, root, "L_F1_Lobby_S", "CORE", 0.0, -9.60, Z_CF1 - 0.28, 2.4, 2.4, 340.0)
    add_ceiling_troffer(int_b, "CORE", 0.20, -4.35, Z_CF1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F1_Lobby_N", "CORE", 0.20, -4.35, Z_CF1 - 0.18, 1.8, 1.8, 240.0)
    add_exit_sign(grx_b, int_b, "CORE", 0.20, -1.20, Z_CF1, axis="X")

    # --- 3B. GRAND MAIN LIVING ROOM (NE Wing F1, s = 2.2 .. 15.8: FAITHFUL TO rgcollaborative_image1.jpg!!) ---
    # Partition closing Living Room at s = 15.8 w/ cased double archway into 1F NE Residential Corridor
    int_b.add_wall_y_punched("NE", 15.72, 15.88, T_IN + T_EXT, T_OUT - T_EXT, Z_F1 + 0.008, Z_CF1 - 0.008,
                             [(7.60, 9.50, Z_F1 + 0.008, Z_F1 + 2.36)], "DUHME_Wall_Gold")
    add_cased_door(int_b, "NE", 7.60, 9.50, 15.72, 15.88, Z_F1 + 0.008, Z_F1 + 2.36, axis="Y", ajar_deg=35.0)
    # Warm golden-tan & deep Purdue crimson accent interior liners (cleanly between courtyard windows 3.8, 7.4 -> 0 blocked glass!)
    int_b.add_box("NE", 4.72, 6.48, T_IN + T_EXT + 0.014, T_IN + T_EXT + 0.044, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Crimson")
    int_b.add_box("NE", 15.66, 15.708, 9.60, T_OUT - T_EXT - 0.02, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Crimson")
    # Photo-matched swirling amber-gold patterned carpet (DUHME_Tex_CarpetAmber)
    int_b.add_box("NE", 2.60, 15.20, 4.20, 13.80, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Tex_CarpetAmber")
    # Dropped acoustic ceiling cloud + dark-plenum light trough w/ 3 brushed-chrome chandeliers (rgcollaborative_image1.jpg!)
    int_b.add_box("NE", 3.00, 15.00, 3.00, 6.20, Z_CF1 - 0.24, Z_CF1 - 0.01, "DUHME_Ceil_Dark")
    int_b.add_box("NE", 3.00, 15.00, 6.25, 14.30, Z_CF1 - 0.16, Z_CF1 - 0.01, "DUHME_Ceil_Grid")
    for ch_s in (5.2, 9.0, 12.8):
        add_modern_chandelier(int_b, "NE", ch_s, 4.80, Z_CF1 - 0.24)
        add_fixture_light(coll, root, f"L_F1_Liv_{int(ch_s)}", "NE", ch_s, 8.80, Z_CF1 - 0.22, 2.2, 2.2, 340.0)
    # GRAND ARCHED RED-BRICK TUDOR FIREPLACE on NE Living Room Inner Wall (centered on s=11.0 pier, 0 Brick-Charcoal SAT!)
    int_b.add_box("NE", 9.30, 12.70, 2.44, 3.06, Z_F1 + 0.19, Z_CF1 - 0.26, "DUHME_Brick")
    int_b.add_box("NE", 9.10, 12.90, 2.44, 3.45, Z_F1 + 0.008, Z_F1 + 0.18, "DUHME_Limestone")  # raised stone hearth
    int_b.add_box("NE", 9.20, 12.80, 3.074, 3.24, Z_F1 + 1.56, Z_F1 + 1.72, "DUHME_Wood_Tudor")  # oak mantle shelf proud of brick!
    # Recessed arched firebox w/ sculpted brick arch voussoir ring, charred split logs & glowing amber embers (rgcollaborative_image1.jpg!)
    int_b.add_box("NE", 10.25, 11.75, 3.074, 3.11, Z_F1 + 0.20, Z_F1 + 1.18, "DUHME_Charcoal")
    # Multi-segment sculptural arched brick voussoir ring strictly proud of firebox (3.118..3.18 -> 0 Charcoal-Brick SAT!)
    for vi in range(7):
        ang = math.radians(15.0 + vi * 25.0)
        vx = 11.00 + 0.76 * math.cos(ang)
        vz = Z_F1 + 0.96 + 0.42 * math.sin(ang)
        int_b.add_box("NE", vx - 0.11, vx + 0.11, 3.118, 3.18, vz - 0.07, vz + 0.07, "DUHME_Brick")
    int_b.add_box("NE", 10.42, 11.58, 3.12, 3.30, Z_F1 + 0.20, Z_F1 + 0.30, "DUHME_Fire_Ember")
    int_b.add_cyl("NE", 10.75, 3.22, Z_F1 + 0.28, Z_F1 + 0.56, 0.06, 0.05, 8, "DUHME_Charcoal")
    int_b.add_cyl("NE", 11.25, 3.22, Z_F1 + 0.28, Z_F1 + 0.52, 0.06, 0.05, 8, "DUHME_Charcoal")
    # Photo-matched Floral-Red & Cream Lounge Sofas, Armchairs & Sleek Black Leather Ottomans (rgcollaborative_image1.jpg!)
    add_beveled_sofa(int_b, "NE", 7.40, 9.60, Z_F1 + 0.022, 2.60, "+Y", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson")
    add_beveled_sofa(int_b, "NE", 7.40, 12.60, Z_F1 + 0.022, 2.40, "-Y", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    add_beveled_sofa(int_b, "NE", 4.80, 11.10, Z_F1 + 0.022, 1.35, "+X", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson")
    add_beveled_sofa(int_b, "NE", 10.60, 11.10, Z_F1 + 0.022, 1.35, "-X", "DUHME_Tex_Floral", "DUHME_Fabric_Cream", "DUHME_Fabric_Crimson")
    add_ottoman(int_b, "NE", 6.80, 11.10, Z_F1 + 0.022, 0.95, 0.72)
    add_ottoman(int_b, "NE", 8.15, 11.10, Z_F1 + 0.022, 0.95, 0.72)
    # Study/social bistro tables w/ black leather cafe chairs near fireplace (rgcollaborative_image1.jpg!)
    for ts in (12.8, 14.3):
        int_b.add_cyl("NE", ts, 6.20, Z_F1 + 0.022, Z_F1 + 0.74, 0.05, 0.05, 10, "DUHME_Iron_Black")
        int_b.add_cyl("NE", ts, 6.20, Z_F1 + 0.745, Z_F1 + 0.79, 0.52, 0.52, 16, "DUHME_Wood_Walnut")
        for c_dy in (-0.68, 0.68):
            int_b.add_cyl("NE", ts, 6.20 + c_dy, Z_F1 + 0.022, Z_F1 + 0.44, 0.028, 0.028, 8, "DUHME_Chrome")
            int_b.add_box("NE", ts - 0.20, ts + 0.20, 6.20 + c_dy - 0.19, 6.20 + c_dy + 0.19, Z_F1 + 0.445, Z_F1 + 0.49, "DUHME_Leather_Black")
            b_y = 6.20 + c_dy + (0.18 if c_dy > 0 else -0.18)
            int_b.add_box("NE", ts - 0.19, ts + 0.19, b_y - 0.025, b_y + 0.025, Z_F1 + 0.498, Z_F1 + 0.86, "DUHME_Leather_Black")
    add_framed_art(grx_b, int_b, "NE", 10.10, 11.90, 3.074, 3.13, Z_F1 + 1.82, Z_F1 + 2.66, "+Y", "DUHME_Tex_Art", "DUHME_Wood_Tudor")

    # --- 3C. AMELIA EARHART READING ROOM & RECEPTION PARLOR (NW Wing F1, s = 2.2 .. 15.8) ---
    int_b.add_wall_y_punched("NW", 15.72, 15.88, T_IN + T_EXT, T_OUT - T_EXT, Z_F1 + 0.008, Z_CF1 - 0.008,
                             [(7.60, 9.50, Z_F1 + 0.008, Z_F1 + 2.36)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.50, 15.72, 15.88, Z_F1 + 0.008, Z_F1 + 2.36, axis="Y", ajar_deg=35.0)
    int_b.add_box("NW", 2.80, 15.00, 3.40, 13.80, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Rug_Rose")
    # Centerpiece Custom AMELIA EARHART Tribute Wall Display (1935-1937 Duhme Resident!) on North/East partition s = 15.72
    add_framed_art(grx_b, int_b, "NW", 15.62, 15.70, 10.20, 13.40, Z_F1 + 1.08, Z_F1 + 2.68, "-X", "DUHME_Tex_Earhart", "DUHME_Wood_Tudor")
    # Built-in oak window seat inside the 1F SW copper-roofed polygonal bay (s = -1.6..+0.2, t = 14.8..15.8)!
    int_b.add_box("NW", -1.45, 0.15, 14.85, 15.65, Z_F1 + 0.008, Z_F1 + 0.46, "DUHME_Wood_Tudor")
    int_b.add_box("NW", -1.40, 0.10, 14.88, 15.62, Z_F1 + 0.468, Z_F1 + 0.56, "DUHME_Fabric_Crimson")
    # Twin stocked walnut bookcases placed cleanly BETWEEN courtyard windows (3.8, 7.4, 11.0, 14.8 -> 0 blocked glass!)
    add_stocked_bookcase(int_b, "NW", 4.75, 6.45, 2.44, 2.92, Z_F1, Z_F1 + 2.28, open_dir="+Y")
    add_stocked_bookcase(int_b, "NW", 8.35, 10.05, 2.44, 2.92, Z_F1, Z_F1 + 2.28, open_dir="+Y")
    # Grand library reading tables w/ 4 walnut chairs, open books, emerald banker's lamps & Amelia Earhart Electra pedestal!
    for rs in (5.6, 11.4):
        int_b.add_box("NW", rs - 1.35, rs + 1.35, 7.60, 9.40, Z_F1 + 0.72, Z_F1 + 0.78, "DUHME_Wood_Walnut")
        for lx in (rs - 1.20, rs + 1.12):
            for ly in (7.72, 9.20):
                int_b.add_box("NW", lx, lx + 0.08, ly, ly + 0.08, Z_F1 + 0.022, Z_F1 + 0.712, "DUHME_Wood_Walnut")
        # 4 sculpted walnut & cognac-leather library chairs tucked neatly on both sides of table
        for ch_x in (rs - 0.65, rs + 0.65):
            for ch_y, cdir in ((7.18, -1.0), (9.82, 1.0)):
                for clx in (ch_x - 0.18, ch_x + 0.18):
                    for cly in (ch_y - 0.18, ch_y + 0.18):
                        int_b.add_cyl("NW", clx, cly, Z_F1 + 0.022, Z_F1 + 0.45, 0.018, 0.018, 8, "DUHME_Wood_Walnut")
                int_b.add_box("NW", ch_x - 0.21, ch_x + 0.21, ch_y - 0.20, ch_y + 0.20, Z_F1 + 0.455, Z_F1 + 0.50, "DUHME_Leather_Cognac")
                by = ch_y + cdir * 0.19
                int_b.add_box("NW", ch_x - 0.20, ch_x + 0.20, by - 0.025, by + 0.025, Z_F1 + 0.506, Z_F1 + 0.92, "DUHME_Wood_Walnut")
        # Open hardcover books & notebooks on reading table
        int_b.add_box("NW", rs - 0.92, rs - 0.58, 7.95, 8.32, Z_F1 + 0.786, Z_F1 + 0.822, "DUHME_Book_0")
        int_b.add_box("NW", rs + 0.55, rs + 0.90, 8.75, 9.10, Z_F1 + 0.786, Z_F1 + 0.818, "DUHME_Book_1")
        # Emerald-shade brass banker's lamp
        int_b.add_cyl("NW", rs, 8.50, Z_F1 + 0.788, Z_F1 + 1.12, 0.08, 0.025, 10, "DUHME_Brass")
        int_b.add_box("NW", rs - 0.18, rs + 0.18, 8.38, 8.62, Z_F1 + 1.10, Z_F1 + 1.24, "DUHME_Lamp_Green")
        add_ceiling_troffer(int_b, "NW", rs, 8.50, Z_CF1, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_F1_Earhart_{int(rs)}", "NW", rs, 8.50, Z_CF1 - 0.16, 2.2, 2.2, 300.0)
    # Museum display pedestal w/ brass Amelia Earhart Lockheed Electra 10E model airplane!
    int_b.add_box("NW", 14.35, 15.05, 11.45, 12.15, Z_F1 + 0.022, Z_F1 + 1.02, "DUHME_Wood_Tudor")
    int_b.add_box("NW", 14.32, 15.08, 11.42, 12.18, Z_F1 + 1.028, Z_F1 + 1.06, "DUHME_Granite_Top")
    int_b.add_cyl("NW", 14.70, 11.80, Z_F1 + 1.068, Z_F1 + 1.24, 0.03, 0.015, 8, "DUHME_Brass")
    int_b.add_box("NW", 14.42, 14.98, 11.75, 11.85, Z_F1 + 1.245, Z_F1 + 1.31, "DUHME_Brass")  # fuselage
    int_b.add_box("NW", 14.62, 14.78, 11.42, 12.18, Z_F1 + 1.255, Z_F1 + 1.28, "DUHME_Brass")  # wings
    int_b.add_box("NW", 14.42, 14.50, 11.64, 11.96, Z_F1 + 1.28, Z_F1 + 1.30, "DUHME_Brass")   # tailplane
    add_framed_art(grx_b, int_b, "NW", 12.20, 13.70, 2.44, 2.52, Z_F1 + 1.18, Z_F1 + 2.24, "+Y", "DUHME_Tex_Art", "DUHME_Wood_Tudor")
    add_beveled_sofa(int_b, "NW", 8.50, 12.60, Z_F1 + 0.022, 2.20, "-Y", "DUHME_Fabric_Navy", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold")
    add_beveled_sofa(int_b, "NW", 8.50, 4.60, Z_F1 + 0.022, 2.20, "+Y", "DUHME_Fabric_Navy", "DUHME_Leather_Cognac", "DUHME_Fabric_Gold")

    # --- 3D. 1F OUTER WING RESIDENTIAL SUITES & ADA RESTROOMS (s = 15.88 .. 29.05 on BOTH NW & NE!) ---
    quilts = ("DUHME_Fabric_Crimson", "DUHME_Fabric_Navy", "DUHME_Fabric_Sage", "DUHME_Fabric_Gold")
    for wi, wframe in enumerate(("NW", "NE")):
        # Corridor walls (t = 7.50..7.66 & 9.44..9.60)
        c_in_ops = [(17.6, 18.6, Z_F1 + 0.008, Z_F1 + 2.24), (21.6, 22.6, Z_F1 + 0.008, Z_F1 + 2.24), (25.6, 26.6, Z_F1 + 0.008, Z_F1 + 2.24)]
        c_out_ops = [(17.6, 18.6, Z_F1 + 0.008, Z_F1 + 2.24), (21.6, 22.6, Z_F1 + 0.008, Z_F1 + 2.24), (25.6, 26.6, Z_F1 + 0.008, Z_F1 + 2.24)]
        int_b.add_wall_x_punched(wframe, 15.89, 29.04, 7.50, 7.66, Z_F1 + 0.008, Z_CF1 - 0.008, c_in_ops, "DUHME_Wall_Cream")
        int_b.add_wall_x_punched(wframe, 15.89, 29.04, 9.44, 9.60, Z_F1 + 0.008, Z_CF1 - 0.008, c_out_ops, "DUHME_Wall_Cream")
        for c0, c1, za, zb in c_in_ops:
            add_cased_door(int_b, wframe, c0, c1, 7.50, 7.66, za, zb, axis="X", ajar_deg=18.0)
        for c0, c1, za, zb in c_out_ops:
            add_cased_door(int_b, wframe, c0, c1, 9.44, 9.60, za, zb, axis="X", ajar_deg=18.0)
        int_b.add_box(wframe, 15.95, 29.00, 7.72, 9.38, Z_F1 + 0.006, Z_F1 + 0.018, "DUHME_Floor_Corridor")
        # Subdivide into 1F ADA Bath (s = 15.89..21.5, inner) + 5 furnished student rooms aligned strictly to solid wall piers (21.5, 25.6)!
        for sp in (21.5, 25.6):
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, T_IN + T_EXT + 0.014, 7.48, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Cream")
            int_b.add_box(wframe, sp - 0.08, sp + 0.08, 9.62, T_OUT - T_EXT - 0.014, Z_F1 + 0.008, Z_CF1 - 0.008, "DUHME_Wall_Cream")
        add_community_bath(int_b, gls_b, coll, root, wframe, 15.92, 18.60, 2.44, 7.44, Z_F1, Z_CF1, f"F1_{wframe}")
        for ri, (rs0, rs1, side_t) in enumerate([(21.6, 25.5, "IN"), (25.7, 29.0, "IN"),
                                                 (15.9, 21.4, "OUT"), (21.6, 25.5, "OUT"), (25.7, 29.0, "OUT")]):
            q = quilts[(ri + wi) % 4]
            if side_t == "IN":
                add_twin_bed(int_b, wframe, rs0 + 0.25, 3.30, Z_F1, "X", q)
                add_study_desk(int_b, wframe, rs1 - 0.90, 5.80, Z_F1, "X", -1.0)
                int_b.add_box(wframe, rs0 + 0.25, rs0 + 0.85, 6.20, 7.30, Z_F1 + 0.008, Z_F1 + 2.02, "DUHME_Wood_Oak")
                add_fixture_light(coll, root, f"L_F1_{wframe}_R{ri}", wframe, 0.5 * (rs0 + rs1), 4.95, Z_CF1 - 0.16, 1.2, 1.2, 150.0)
            else:
                add_twin_bed(int_b, wframe, rs0 + 0.25, 12.60, Z_F1, "X", q)
                add_study_desk(int_b, wframe, rs1 - 0.90, 10.60, Z_F1, "X", 1.0)
                int_b.add_box(wframe, rs0 + 0.25, rs0 + 0.85, 9.75, 10.85, Z_F1 + 0.008, Z_F1 + 2.02, "DUHME_Wood_Oak")
                add_fixture_light(coll, root, f"L_F1_{wframe}_R{ri}", wframe, 0.5 * (rs0 + rs1), 12.10, Z_CF1 - 0.16, 1.2, 1.2, 150.0)
        for lc in (18.5, 23.0, 27.2):
            add_ceiling_troffer(int_b, wframe, lc, 8.55, Z_CF1, 0.65, 0.65)
            add_fixture_light(coll, root, f"L_F1_{wframe}_C{int(lc)}", wframe, lc, 8.55, Z_CF1 - 0.14, 1.2, 1.2, 150.0)
        add_exit_sign(grx_b, int_b, wframe, 28.4, 8.55, Z_CF1, axis="Y")

    # =========================================================================
    # 4. LEVEL B1 (HALF-BASEMENT): COMMERCIAL LAUNDRY, MUSIC PRACTICE ROOM,
    #    RECREATION & BILLIARDS LOUNGE, STUDY NOOKS & WINDSOR TUNNEL PORTAL!
    # =========================================================================
    # Central B1 Lobby + WINDSOR UNDERGROUND TUNNEL CONNECTOR (North wall v = -0.34, DUHME_Tex_Tunnel!)
    int_b.add_box("CORE", -1.45, 1.45, -0.68, -0.36, Z_B1 + 0.008, Z_B1 + 2.34, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -1.15, 1.15, -0.71, -0.69, Z_B1 + 0.020, Z_B1 + 2.18, "DUHME_Iron_Black")
    add_framed_art(grx_b, int_b, "CORE", -1.35, 1.35, -0.78, -0.72, Z_B1 + 1.85, Z_B1 + 2.32, "-Y", "DUHME_Tex_Tunnel", "DUHME_Wood_Tudor")
    add_ceiling_troffer(int_b, "CORE", 0.0, -9.2, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_Lobby_S", "CORE", 0.0, -9.2, Z_CB1 - 0.14, 2.0, 2.0, 240.0)
    add_ceiling_troffer(int_b, "CORE", 0.2, -3.0, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_Lobby_N", "CORE", 0.2, -3.0, Z_CB1 - 0.14, 1.8, 1.8, 220.0)

    # B1 NW WING: COMMERCIAL LAUNDRY (s = 3..12.8) + MUSIC PRACTICE ROOM w/ UPRIGHT PIANO (s = 13.0..21.5) + B1 BATH/STUDY!
    int_b.add_wall_y_punched("NW", 12.80, 12.96, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.60, 9.20, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.20, 12.80, 12.96, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=30.0)
    int_b.add_wall_y_punched("NW", 21.44, 21.60, T_IN + T_EXT + 0.014, T_OUT - T_EXT - 0.014, Z_B1 + 0.008, Z_CB1 - 0.008,
                             [(7.60, 9.20, Z_B1 + 0.008, Z_B1 + 2.22)], "DUHME_Wall_Cream")
    add_cased_door(int_b, "NW", 7.60, 9.20, 21.44, 21.60, Z_B1 + 0.008, Z_B1 + 2.22, axis="Y", ajar_deg=30.0)
    # 8 Front-Load Commercial Washers/Dryers w/ circular chrome glass drums (4 on inner wall, 4 on outer wall!)
    for side_y, od_y in ((2.50, 1.0), (13.78, -1.0)):
        for mi in range(4):
            ms = 4.2 + mi * 2.2
            int_b.add_box("NW", ms, ms + 0.88, side_y, side_y + 0.82, Z_B1 + 0.008, Z_B1 + 1.12, "DUHME_Steel_Brushed")
            # Control fascia + circular chrome porthole door
            fy = (side_y + 0.83) if od_y > 0 else (side_y - 0.03)
            int_b.add_box("NW", ms + 0.06, ms + 0.82, fy, fy + 0.02, Z_B1 + 0.94, Z_B1 + 1.08, "DUHME_Iron_Black")
            # Circular glass drum port
            py0, py1 = (side_y + 0.82, side_y + 0.86) if od_y > 0 else (side_y - 0.04, side_y)
            int_b.add_box("NW", ms + 0.18, ms + 0.70, py0, py1, Z_B1 + 0.30, Z_B1 + 0.82, "DUHME_Chrome")
            int_b.add_box("NW", ms + 0.24, ms + 0.64, py0 + od_y * 0.015, py1 + od_y * 0.015, Z_B1 + 0.36, Z_B1 + 0.76, "DUHME_Screen_OLED")
    # Twin butcher-block oak folding islands w/ folded linens
    for fs in (6.4, 10.6):
        int_b.add_box("NW", fs - 1.10, fs + 1.10, 7.60, 9.20, Z_B1 + 0.84, Z_B1 + 0.90, "DUHME_Wood_Oak")
        for lx in (fs - 1.00, fs + 0.92):
            for ly in (7.68, 9.04):
                int_b.add_box("NW", lx, lx + 0.08, ly, ly + 0.08, Z_B1 + 0.008, Z_B1 + 0.832, "DUHME_Steel_Brushed")
        int_b.add_box("NW", fs - 0.55, fs - 0.12, 8.05, 8.65, Z_B1 + 0.908, Z_B1 + 1.06, "DUHME_Trim_White")
        int_b.add_box("NW", fs + 0.15, fs + 0.58, 8.10, 8.68, Z_B1 + 0.908, Z_B1 + 1.04, "DUHME_Fabric_Crimson")
    for ls in (6.0, 11.2):
        add_ceiling_troffer(int_b, "NW", ls, 8.40, Z_CB1, 0.75, 0.75)
        add_fixture_light(coll, root, f"L_B1_Laundry_{int(ls)}", "NW", ls, 8.40, Z_CB1 - 0.14, 2.0, 2.0, 260.0)

    # B1 Music Practice Room (s = 14.6..22.0): Ebony Upright Piano w/ keyboard, bench & acoustic panels!
    int_b.add_box("NW", 16.4, 20.6, 5.2, 11.6, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Rug_Rose")
    int_b.add_box("NW", 17.5, 19.2, 2.55, 3.15, Z_B1 + 0.008, Z_B1 + 1.32, "DUHME_Piano_Ebony")
    int_b.add_box("NW", 17.55, 19.15, 3.16, 3.50, Z_B1 + 0.72, Z_B1 + 0.80, "DUHME_Piano_Ebony")
    int_b.add_box("NW", 17.64, 19.06, 3.18, 3.46, Z_B1 + 0.808, Z_B1 + 0.835, "DUHME_Trim_White")  # ivory keys
    for ki in range(14):
        int_b.add_box("NW", 17.70 + ki * 0.095, 17.74 + ki * 0.095, 3.18, 3.34, Z_B1 + 0.840, Z_B1 + 0.862, "DUHME_Piano_Ebony")
    # Piano bench
    int_b.add_box("NW", 17.90, 18.80, 3.72, 4.12, Z_B1 + 0.44, Z_B1 + 0.50, "DUHME_Piano_Ebony")
    for lx in (17.94, 18.70):
        for ly in (3.76, 4.02):
            int_b.add_box("NW", lx, lx + 0.06, ly, ly + 0.06, Z_B1 + 0.022, Z_B1 + 0.432, "DUHME_Piano_Ebony")
    add_beveled_sofa(int_b, "NW", 18.4, 11.4, Z_B1 + 0.022, 2.2, "-Y", "DUHME_Fabric_Sage", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    add_ceiling_troffer(int_b, "NW", 18.4, 8.4, Z_CB1, 0.75, 0.75)
    add_fixture_light(coll, root, "L_B1_Music", "NW", 18.4, 8.4, Z_CB1 - 0.14, 2.0, 2.0, 240.0)
    # B1 NW Study Nook & Restroom (s = 22.2..29.0)
    add_community_bath(int_b, gls_b, coll, root, "NW", 22.3, 25.8, 2.5, 6.8, Z_B1, Z_CB1, "B1_NW")
    add_study_desk(int_b, "NW", 25.5, 11.4, Z_B1, "X", -1.0)
    add_ceiling_troffer(int_b, "NW", 26.2, 9.8, Z_CB1, 0.72, 0.72)
    add_fixture_light(coll, root, "L_B1_NW_Study", "NW", 26.2, 9.8, Z_CB1 - 0.14, 1.8, 1.8, 200.0)

    # B1 NE WING: STUDENT RECREATION, BILLIARDS & TV LOUNGE + SNACK KITCHENETTE!
    int_b.add_box("NE", 3.2, 16.5, 3.8, 13.4, Z_B1 + 0.006, Z_B1 + 0.018, "DUHME_Floor_Corridor")
    # Billiards Pool Table w/ walnut cushion rails, 6 pockets, 15 racked balls & triple billiard pendant!
    pxc, pyc = 8.4, 8.4
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc - 0.72, pyc + 0.72, Z_B1 + 0.68, Z_B1 + 0.80, "DUHME_Wood_Walnut")
    for lx in (pxc - 1.18, pxc + 1.06):
        for ly in (pyc - 0.62, pyc + 0.50):
            int_b.add_box("NE", lx, lx + 0.12, ly, ly + 0.12, Z_B1 + 0.022, Z_B1 + 0.672, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.22, pxc + 1.22, pyc - 0.62, pyc + 0.62, Z_B1 + 0.808, Z_B1 + 0.84, "DUHME_Pool_Felt")
    # Raised walnut rails + 6 dark pockets
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc - 0.72, pyc - 0.62, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.32, pxc + 1.32, pyc + 0.62, pyc + 0.72, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc - 1.32, pxc - 1.22, pyc - 0.61, pyc + 0.61, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    int_b.add_box("NE", pxc + 1.22, pxc + 1.32, pyc - 0.61, pyc + 0.61, Z_B1 + 0.808, Z_B1 + 0.88, "DUHME_Wood_Walnut")
    for pkx in (pxc - 1.20, pxc, pxc + 1.20):
        for pky in (pyc - 0.60, pyc + 0.60):
            int_b.add_cyl("NE", pkx, pky, Z_B1 + 0.844, Z_B1 + 0.86, 0.055, 0.055, 10, "DUHME_Iron_Black")
    # Racked 15-ball triangle + cue ball
    ball_mats = ("DUHME_Fabric_Crimson", "DUHME_Fabric_Gold", "DUHME_Fabric_Navy", "DUHME_Book_2", "DUHME_Book_4")
    int_b.add_ellipsoid("NE", pxc - 0.65, pyc, Z_B1 + 0.875, 0.032, 0.032, 0.032, "DUHME_Trim_White", 8, 5)
    for row in range(5):
        for col in range(row + 1):
            bx = pxc + 0.42 + row * 0.058
            by = pyc + (col - 0.5 * row) * 0.066
            int_b.add_ellipsoid("NE", bx, by, Z_B1 + 0.875, 0.030, 0.030, 0.030, ball_mats[(row + col) % 5], 8, 5)
    # Triple green-shade billiard pendant above pool table
    for bx in (pxc - 0.65, pxc, pxc + 0.65):
        int_b.add_cyl("NE", bx, pyc, Z_CB1 - 0.58, Z_CB1 - 0.01, 0.014, 0.014, 6, "DUHME_Brass")
        int_b.add_cyl("NE", bx, pyc, Z_CB1 - 0.72, Z_CB1 - 0.58, 0.22, 0.06, 12, "DUHME_Lamp_Green")
        int_b.add_ellipsoid("NE", bx, pyc, Z_CB1 - 0.72, 0.06, 0.06, 0.05, "DUHME_Lamp_Warm", 8, 5)
    # TV Lounge corner w/ sleek black OLED TV mounted cleanly on pier BETWEEN s=14.8 & s=19.4 basement windows (0 blocked glass!)
    int_b.add_box("NE", 16.0, 18.2, 2.48, 2.58, Z_B1 + 0.98, Z_B1 + 2.02, "DUHME_Screen_OLED")
    add_beveled_sofa(int_b, "NE", 17.1, 6.2, Z_B1 + 0.022, 2.6, "-Y", "DUHME_Leather_Cognac", "DUHME_Leather_Cognac", "DUHME_Fabric_Crimson")
    add_ottoman(int_b, "NE", 17.1, 4.9, Z_B1 + 0.022, 1.0, 0.65)
    # B1 NE Study & Vending/Kitchenette (s = 19..28.8)
    int_b.add_box("NE", 20.5, 24.8, 2.46, 3.12, Z_B1 + 0.008, Z_B1 + 0.90, "DUHME_Wood_Oak")
    int_b.add_box("NE", 20.5, 24.8, 2.46, 3.14, Z_B1 + 0.908, Z_B1 + 0.95, "DUHME_Granite_Top")
    int_b.add_box("NE", 25.0, 26.0, 2.46, 3.24, Z_B1 + 0.008, Z_B1 + 1.98, "DUHME_Steel_Brushed")  # fridge/vending
    for bs in (7.0, 14.5, 22.5, 26.8):
        add_ceiling_troffer(int_b, "NE", bs, 8.4, Z_CB1, 0.75, 0.75)
        add_fixture_light(coll, root, f"L_B1_NE_{int(bs)}", "NE", bs, 8.4, Z_CB1 - 0.14, 2.0, 2.0, 250.0)

    # =========================================================================
    # 5. LEVELS F2 & F3: CANTILEVERED ORIEL BAY STUDY LOUNGES, RESIDENTIAL WINGS,
    #    COMMUNITY KITCHENETTES & 4-WALL SUBWAY-TILE COMMUNITY BATHROOMS!
    # =========================================================================
    for fl_idx, (zf, zc) in enumerate(((Z_F2, Z_CF2), (Z_F3, Z_CF3)), start=2):
        # --- 5A. CENTRAL SOUTH CANTILEVERED ORIEL BAY STUDY LOUNGE (CORE F2 & F3!) ---
        # Built-in cushioned window bench inside the sculpted 3-sided limestone oriel bay (v = -14.1..-13.4)!
        int_b.add_box("CORE", -1.04, 1.04, -14.12, -13.52, zf + 0.008, zf + 0.44, "DUHME_Wood_Tudor")
        int_b.add_box("CORE", -1.00, 1.00, -14.08, -13.56, zf + 0.448, zf + 0.54, "DUHME_Fabric_Crimson")
        # Lounge rug, grand study table, sofas, stocked walnut bookcases & framed Purdue Windsor art!
        int_b.add_box("CORE", -3.40, 3.40, -12.20, -7.20, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
        add_beveled_sofa(int_b, "CORE", -2.50, -9.60, zf + 0.022, 2.10, "+X", "DUHME_Fabric_Navy", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
        add_beveled_sofa(int_b, "CORE", 2.50, -9.60, zf + 0.022, 2.10, "-X", "DUHME_Fabric_Navy", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
        int_b.add_box("CORE", -0.95, 0.95, -10.30, -8.90, zf + 0.42, zf + 0.47, "DUHME_Wood_Walnut")
        for lx in (-0.86, 0.80):
            for ly in (-10.22, -9.04):
                int_b.add_box("CORE", lx, lx + 0.06, ly, ly + 0.06, zf + 0.022, zf + 0.412, "DUHME_Wood_Walnut")
        # Styled coffee-table hardcover books & brass accent tray + framed Purdue art flanking the Oriel Bay!
        int_b.add_box("CORE", -0.58, -0.22, -9.85, -9.52, zf + 0.476, zf + 0.512, "DUHME_Book_0")
        int_b.add_box("CORE", -0.54, -0.26, -9.82, -9.56, zf + 0.518, zf + 0.548, "DUHME_Book_3")
        int_b.add_cyl("CORE", 0.42, -9.55, zf + 0.476, zf + 0.68, 0.06, 0.03, 10, "DUHME_Brass")
        add_framed_art(grx_b, int_b, "CORE", -2.95, -1.75, -12.96, -12.88, zf + 1.25, zf + 2.15, "+Y", "DUHME_Tex_Art", "DUHME_Wood_Walnut")
        add_framed_art(grx_b, int_b, "CORE", 1.75, 2.95, -12.96, -12.88, zf + 1.25, zf + 2.15, "+Y", "DUHME_Tex_Art", "DUHME_Wood_Walnut")
        add_stocked_bookcase(int_b, "CORE", -5.95, -5.50, -11.40, -8.20, zf, zf + 2.18, open_dir="+X")
        add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.90, -3.50, zf + 1.15, zf + 2.18, "-X", "DUHME_Tex_Art", "DUHME_Wood_Walnut")
        add_ceiling_troffer(int_b, "CORE", 0.0, -9.80, zc, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_F{fl_idx}_OrielLounge", "CORE", 0.0, -9.80, zc - 0.16, 2.2, 2.2, 300.0)
        add_ceiling_troffer(int_b, "CORE", 0.20, -3.00, zc, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F{fl_idx}_CoreHall", "CORE", 0.20, -3.00, zc - 0.16, 1.8, 1.8, 220.0)
        add_exit_sign(grx_b, int_b, "CORE", 0.20, -1.60, zc, axis="X")

        # --- 5B. DOUBLE-LOADED NW & NE RESIDENTIAL WINGS (s = 2.2 .. 29.05) ---
        for wi, wframe in enumerate(("NW", "NE")):
            # Corridor walls (t = 7.50..7.66 & 9.44..9.60) w/ cased oak room doors + dark-oak baseboards!
            door_s = [4.0, 8.2, 12.6, 17.6, 21.8, 26.0]
            in_dops = [(ds, ds + 1.00, zf + 0.008, zf + 2.24) for ds in door_s]
            out_dops = [(ds, ds + 1.00, zf + 0.008, zf + 2.24) for ds in door_s]
            int_b.add_wall_x_punched(wframe, 2.20, 29.04, 7.50, 7.66, zf + 0.008, zc - 0.008, in_dops, "DUHME_Wall_Cream")
            int_b.add_wall_x_punched(wframe, 2.20, 29.04, 9.44, 9.60, zf + 0.008, zc - 0.008, out_dops, "DUHME_Wall_Cream")
            for c0, c1, za, zb in in_dops:
                add_cased_door(int_b, wframe, c0, c1, 7.50, 7.66, za, zb, axis="X", ajar_deg=18.0)
            for c0, c1, za, zb in out_dops:
                add_cased_door(int_b, wframe, c0, c1, 9.44, 9.60, za, zb, axis="X", ajar_deg=18.0)
            # Corridor carpet runner & baseboards (broken cleanly at every door!)
            int_b.add_box(wframe, 2.30, 29.00, 7.72, 9.38, zf + 0.006, zf + 0.018, "DUHME_Floor_Corridor")
            prev_s = 2.22
            for ds in door_s:
                int_b.add_box(wframe, prev_s, ds - 0.02, 7.67, 7.70, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
                int_b.add_box(wframe, prev_s, ds - 0.02, 9.40, 9.43, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
                prev_s = ds + 1.02
            int_b.add_box(wframe, prev_s, 29.02, 7.67, 7.70, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
            int_b.add_box(wframe, prev_s, 29.02, 9.40, 9.43, zf + 0.008, zf + 0.13, "DUHME_Wood_Walnut")
            # Subdivide wings cleanly on solid brick piers BETWEEN all inner & outer windows (0 Trim-Wall SAT, 0 blocked glass!)
            seps = [5.6, 9.2, 12.8, 17.0, 21.5, 25.6]
            for sp in seps:
                int_b.add_box(wframe, sp - 0.08, sp + 0.08, T_IN + T_EXT + 0.014, 7.48, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
                int_b.add_box(wframe, sp - 0.08, sp + 0.08, 9.62, T_OUT - T_EXT - 0.014, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            # Inner Bay 0: Enclosed 4-Wall Community Kitchenette (s = 2.2..5.5, t = 2.4..7.45, door cleanly clear of cabinets!)
            int_b.add_box(wframe, 2.20, 2.36, T_IN + T_EXT + 0.014, 7.48, zf + 0.008, zc - 0.008, "DUHME_Wall_Cream")
            int_b.add_box(wframe, 2.42, 3.92, 6.72, 7.42, zf + 0.008, zf + 0.88, "DUHME_Wood_Oak")
            int_b.add_box(wframe, 2.42, 3.92, 6.70, 7.42, zf + 0.888, zf + 0.93, "DUHME_Granite_Top")
            int_b.add_box(wframe, 2.42, 3.92, 7.36, 7.44, zf + 0.938, zf + 1.48, "DUHME_Tile_Subway")
            int_b.add_box(wframe, 2.42, 3.92, 7.06, 7.44, zf + 1.49, zf + 2.18, "DUHME_Wood_Oak")  # upper cabinets
            int_b.add_box(wframe, 2.42, 3.12, 5.10, 6.55, zf + 0.008, zf + 1.98, "DUHME_Steel_Brushed")  # fridge on s=2.36 wall!
            int_b.add_cyl(wframe, 4.30, 4.40, zf + 0.008, zf + 0.74, 0.05, 0.05, 10, "DUHME_Iron_Black")
            int_b.add_cyl(wframe, 4.30, 4.40, zf + 0.746, zf + 0.79, 0.54, 0.54, 16, "DUHME_Wood_Walnut")
            add_ceiling_troffer(int_b, wframe, 3.90, 4.95, zc, 0.65, 0.65)
            add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_Kit", wframe, 3.90, 4.95, zc - 0.14, 1.4, 1.4, 180.0)
            # Inner Bay 4: 4-Wall Subway-Tile Community Bathroom (s = 17.1..21.4, window at 19.4 sits cleanly in center clear of stalls!)
            add_community_bath(int_b, gls_b, coll, root, wframe, 17.12, 21.38, 2.44, 7.44, zf, zc, f"F{fl_idx}_{wframe}")
            # Furnish all 11 Residential Suites on this wing (wardrobes strictly against corridor-side interior wall -> 0 blocked glass!)
            bays_in = [(5.7, 9.1), (9.3, 12.7), (12.9, 16.9), (21.6, 25.5), (25.7, 29.0)]
            bays_out = [(2.3, 5.5), (5.7, 9.1), (9.3, 12.7), (12.9, 16.9), (17.1, 21.4), (21.6, 25.5), (25.7, 29.0)]
            for bi, (s0, s1) in enumerate(bays_in):
                q = quilts[(bi + fl_idx + wi) % 4]
                add_twin_bed(int_b, wframe, s0 + 0.22, 3.30, zf, "X", q)
                add_study_desk(int_b, wframe, s1 - 0.85, 5.75, zf, "X", -1.0)
                int_b.add_box(wframe, s0 + 0.22, s0 + 0.82, 6.20, 7.30, zf + 0.008, zf + 2.02, "DUHME_Wood_Oak")
                int_b.add_box(wframe, s0 + 0.80, s1 - 0.80, 4.35, 5.45, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
                add_ceiling_troffer(int_b, wframe, 0.5 * (s0 + s1), 4.95, zc, 0.58, 0.58)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_I{bi}", wframe, 0.5 * (s0 + s1), 4.95, zc - 0.14, 1.4, 1.4, 160.0)
            for bi, (s0, s1) in enumerate(bays_out):
                q = quilts[(bi + fl_idx + wi + 2) % 4]
                add_twin_bed(int_b, wframe, s0 + 0.22, 12.60, zf, "X", q)
                add_study_desk(int_b, wframe, s1 - 0.85, 10.65, zf, "X", 1.0)
                int_b.add_box(wframe, s0 + 0.22, s0 + 0.82, 9.75, 10.85, zf + 0.008, zf + 2.02, "DUHME_Wood_Oak")
                int_b.add_box(wframe, s0 + 0.80, s1 - 0.80, 11.40, 12.50, zf + 0.006, zf + 0.018, "DUHME_Rug_Rose")
                add_ceiling_troffer(int_b, wframe, 0.5 * (s0 + s1), 12.10, zc, 0.58, 0.58)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_O{bi}", wframe, 0.5 * (s0 + s1), 12.10, zc - 0.14, 1.4, 1.4, 160.0)
            # Corridor troffers + native lights + glowing EXIT signs at both ends
            for lc in (5.0, 11.5, 18.0, 24.5, 28.0):
                add_ceiling_troffer(int_b, wframe, lc, 8.55, zc, 0.65, 0.65)
                add_fixture_light(coll, root, f"L_F{fl_idx}_{wframe}_C{int(lc)}", wframe, lc, 8.55, zc - 0.14, 1.4, 1.4, 150.0)
            add_exit_sign(grx_b, int_b, wframe, 3.2, 8.55, zc, axis="Y")
            add_exit_sign(grx_b, int_b, wframe, 28.2, 8.55, zc, axis="Y")

    # =========================================================================
    # 6. LEVEL F4 (4TH STORY TUDOR ATTIC): SOUTH GABLE QUIET STUDY LOUNGE,
    #    BRIGHT ELEVATOR LOBBY & NW/NE DORMER STUDY STUDIOS (ZERO DARK VOIDS!)
    # =========================================================================
    # Exposed dark-oak Tudor collar beams across F4 South Gable Study Lounge (strictly inside knee walls u = ±3.64!)
    for bv in (-11.4, -7.8):
        int_b.add_box("CORE", -3.62, 3.62, bv - 0.12, bv + 0.12, Z_CF4 - 0.22, Z_CF4 - 0.012, "DUHME_Wood_Tudor")
    int_b.add_box("CORE", -3.10, 3.10, -12.00, -7.20, Z_F4 + 0.006, Z_F4 + 0.018, "DUHME_Tex_CarpetAmber")
    add_beveled_sofa(int_b, "CORE", -2.25, -9.80, Z_F4 + 0.022, 2.20, "+X", "DUHME_Fabric_Crimson", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    add_beveled_sofa(int_b, "CORE", 2.25, -9.80, Z_F4 + 0.022, 2.20, "-X", "DUHME_Fabric_Crimson", "DUHME_Fabric_Cream", "DUHME_Fabric_Gold")
    int_b.add_box("CORE", -0.88, 0.88, -10.50, -9.10, Z_F4 + 0.42, Z_F4 + 0.47, "DUHME_Wood_Walnut")
    for lx in (-0.80, 0.74):
        for ly in (-10.42, -9.24):
            int_b.add_box("CORE", lx, lx + 0.06, ly, ly + 0.06, Z_F4 + 0.022, Z_F4 + 0.412, "DUHME_Wood_Walnut")
    add_stocked_bookcase(int_b, "CORE", -3.60, -3.16, -12.20, -10.00, Z_F4, Z_F4 + 2.02, open_dir="+X")
    add_stocked_bookcase(int_b, "CORE", 3.16, 3.60, -12.20, -10.00, Z_F4, Z_F4 + 2.02, open_dir="-X")
    add_framed_art(grx_b, int_b, "CORE", 2.26, 2.34, -4.90, -3.50, Z_F4 + 1.05, Z_F4 + 2.05, "-X", "DUHME_Tex_Art", "DUHME_Wood_Walnut")
    add_ceiling_troffer(int_b, "CORE", 0.0, -9.60, Z_CF4, 0.78, 0.78)
    add_fixture_light(coll, root, "L_F4_AtticLounge", "CORE", 0.0, -9.60, Z_CF4 - 0.16, 2.2, 2.2, 300.0)
    add_ceiling_troffer(int_b, "CORE", 0.20, -4.40, Z_CF4, 0.72, 0.72)
    add_fixture_light(coll, root, "L_F4_Lobby_N", "CORE", 0.20, -4.40, Z_CF4 - 0.16, 1.8, 1.8, 240.0)
    # Brightly illuminated F4 NW & NE Attic Study Studios (strictly inside knee-walls t = 5.20..11.88!)
    for wframe in ("NW", "NE"):
        for s_st in (6.5, 14.5, 22.5):
            add_study_desk(int_b, wframe, s_st, 6.20, Z_F4, "X", 1.0)
            add_twin_bed(int_b, wframe, s_st - 1.0, 10.50, Z_F4, "X", "DUHME_Fabric_Navy")
            add_ceiling_troffer(int_b, wframe, s_st, 8.54, Z_CF4, 0.70, 0.70)
            add_fixture_light(coll, root, f"L_F4_{wframe}_{int(s_st)}", wframe, s_st, 8.54, Z_CF4 - 0.14, 1.8, 1.8, 220.0)


# ---------------------------------------------------------------------------
# Main Build & Clean Export
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()
    ext_b = UVBuilder("DUHME_Exterior_Shell", mats)
    int_b = UVBuilder("DUHME_Interior_Walkable", mats)
    gls_b = UVBuilder("DUHME_Glazing", mats)
    grx_b = UVBuilder("DUHME_Signage_Art", mats)

    build_exterior(ext_b, int_b, gls_b, grx_b)
    build_interior(int_b, gls_b, grx_b, coll, root)

    ext_b.to_object(coll, root)
    int_b.to_object(coll, root)
    gls_b.to_object(coll, root)
    grx_b.to_object(coll, root)

    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND), compress=True)

    sha = hashlib.sha256(open(os.path.abspath(OUT_BLEND), "rb").read()).hexdigest()
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    lights = [o for o in coll.all_objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    mn = [round(min(p[i] for p in pts), 4) for i in range(3)]
    mx = [round(max(p[i] for p in pts), 4) for i in range(3)]
    print(json.dumps({
        "building_id": BUILDING_ID,
        "scene": scene.name,
        "collection": coll.name,
        "root": root.name,
        "objects": len(coll.all_objects),
        "meshes": len(meshes),
        "lights": len(lights),
        "verts": verts,
        "faces": faces,
        "bounds_world_min": mn,
        "bounds_world_max": mx,
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "sha256": sha,
    }, indent=2))


if __name__ == "__main__":
    main()
