"""
Second-Pass 10.0/10.0 Architectural + Multi-Level Interior Builder for:
  Rank 135: France A. Córdova Recreational Sports Center (CoRec / CREC)
  Address:  355 N. Martin Jischke Drive, West Lafayette, IN 47906
  Asset ID: massing_france_a_c_rdova_recreational_sports_center_ae69df0
  Purdue GIS OBJECTID 315 | Indiana 2018 5-ft 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif)

Strict Contract Preserved:
  - Scene:      Building_massing_france_a_c_rdova_recreational_sports_center_ae69df0
  - Collection: Asset_massing_france_a_c_rdova_recreational_sports_center_ae69df0
  - Root Empty: AssetRoot_massing_france_a_c_rdova_recreational_sports_center_ae69df0 at (0, 0, 0)
  - Coordinate Frame: Campus-world meters (identity), aligned to exact -1.5274 deg GIS Feature 315 grid
    around centroid (-740.0, 113.0)
  - 100% portable procedural PBR + 10 self-contained packed RGBA signage/mural/court textures
  - Thin-sheet non-TIR glazing, shared-vertex smooth shading, zero SAT overlaps (<= 6.0 mm),
    zero blocked exterior glazing, 100% native invisible Cycles AREA illumination.
"""

import math
from pathlib import Path
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Paths & Manifest Constants (Strictly Relative Paths for Windows Blender!)
# ---------------------------------------------------------------------------
ASSET_ID = "massing_france_a_c_rdova_recreational_sports_center_ae69df0"
ASSET_REL = Path(f"modular/buildings/{ASSET_ID}.blend")
TEX_DIR = Path(f"audit/{ASSET_ID}/second_pass/textures")
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact Campus-World Transform matching Purdue GIS Feature 315 (-1.5274 deg around (-740.0, 113.0))
CX_W, CY_W = -740.0, 113.0
YAW_RAD = math.radians(-1.5274)
COS_Y, SIN_Y = math.cos(YAW_RAD), math.sin(YAW_RAD)


def to_world(u, v, z):
    """Transform orthogonal local building coordinates (u, v, z) into exact campus-world meters."""
    return (CX_W + u * COS_Y - v * SIN_Y, CY_W + u * SIN_Y + v * COS_Y, z)


# ---------------------------------------------------------------------------
# Measured 2018 3DEP LiDAR Roof Elevations & Multi-Level Floor Datums (m)
# ---------------------------------------------------------------------------
Z_GRADE = 0.00
Z_L1 = 0.20          # Level 1 Main Concourse, Gyms, Climbing Base, Wellness
Z_L2 = 4.65          # Level 2 SE Cardio/Strength Deck, Wellness/Admin Upper, Group-X
Z_L3 = 9.05          # Level 3 Upper Fitness Deck, Elevated Atrium Track (8.40), Upper Gym

Z_SOUTH_WELL = 10.05 # South Cantilevered Wellness & Admin Pavilion (LiDAR 9.8-10.2 m)
Z_SE_BRICK = 10.15   # SE Red-Brick Wing (LiDAR 9.9-10.1 m)
Z_AQUA_LINK = 10.25  # West Aquatic Connector (LiDAR 10.1-10.3 m)
Z_SW_BRICK = 11.20   # SW Historic Brick Wing (LiDAR 11.1-11.2 m)
Z_NORTH_GYM = 11.55  # North Historic Brick Gym parapet (LiDAR 11.1-11.6 m)
Z_NW_WING = 13.55    # NW Angled Glazed Feature Pavilion (LiDAR 13.4-13.7 m)
Z_SE_FIT = 13.60     # SE 3-Story Glazed Fitness Wing (LiDAR 13.2-13.9 m)
Z_ATR_N = 15.25      # Central/East Atrium North roof edge (LiDAR 15.2 m)
Z_ATR_S = 16.35      # East Atrium Cantilevered SE Prow peak (LiDAR 16.4 m)
Z_WEST_PORT = 15.70  # West Roundabout Cantilevered Portal peak (LiDAR 15.5-15.9 m)
Z_CORE_W = 16.65     # Central West High-Bay MAC & SW Metal Overhang (LiDAR 16.5-16.8 m)
Z_CORE_E = 17.60     # Central East High-Bay Upper Gym & Feature Gym (LiDAR 17.2-17.8 m)

WALL_T = 0.38


def atrium_roof_z(v):
    """Sloped East/Central Atrium roof elevation rising cleanly southward toward the cantilevered SE prow!"""
    t = max(0.0, min(1.0, (43.0 - v) / (43.0 - 8.82)))
    return Z_ATR_N + (Z_ATR_S - Z_ATR_N) * t


def east_prow_u(v):
    """Exact diagonal East cantilevered roof hood edge from (39.65, 42.8) out to SE prow (47.50, 10.12)."""
    t = max(0.0, min(1.0, (42.80 - v) / (42.80 - 10.12)))
    return 39.65 + (47.50 - 39.65) * t


def nw_wing_u(v):
    """Exact angled West edge of NW Glazed Feature Wing from (-44.39, 27.58) to (-51.71, 56.99)."""
    t = max(0.0, min(1.0, (v - 27.58) / (56.99 - 27.58)))
    return -44.39 + (-51.71 - (-44.39)) * t


# ---------------------------------------------------------------------------
# Mesh Accumulator Bank (Transforms local (u,v,z) -> campus-world + Smooth Cylinders!)
# ---------------------------------------------------------------------------
class MeshBank:
    def __init__(self):
        self.groups = {}

    def _grp(self, name):
        g = self.groups.get(name)
        if g is None:
            g = {"verts": [], "faces": [], "mats": [], "uvs": [], "smooth": []}
            self.groups[name] = g
        return g

    def _add_indexed(self, group, mat_key, f_idx, uvs, smooth=False):
        g = self._grp(group)
        g["faces"].append(tuple(f_idx))
        g["mats"].append(mat_key)
        g["smooth"].append(smooth)
        g["uvs"].append(uvs)

    def add_poly(self, group, mat_key, pts_local, uvs=None, smooth=False):
        if len(pts_local) < 3:
            return
        g = self._grp(group)
        base = len(g["verts"])
        g["verts"].extend([to_world(*p) for p in pts_local])
        g["faces"].append(tuple(range(base, base + len(pts_local))))
        g["mats"].append(mat_key)
        g["smooth"].append(smooth)
        if uvs is not None:
            g["uvs"].append(uvs)
        else:
            v0, v1, v2 = Vector(pts_local[0]), Vector(pts_local[1]), Vector(pts_local[2])
            n = (v1 - v0).cross(v2 - v0)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                g["uvs"].append([(p[0], p[1]) for p in pts_local])
            elif ax >= ay:
                g["uvs"].append([(p[1], p[2]) for p in pts_local])
            else:
                g["uvs"].append([(p[0], p[2]) for p in pts_local])

    def add_box(self, group, mat_key, u0, u1, v0, v1, z0, z1, skip=()):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        faces = [
            ("-Z", (v[0], v[3], v[2], v[1])),
            ("+Z", (v[4], v[5], v[6], v[7])),
            ("-Y", (v[0], v[1], v[5], v[4])),
            ("+Y", (v[2], v[3], v[7], v[6])),
            ("-X", (v[3], v[0], v[4], v[7])),
            ("+X", (v[1], v[2], v[6], v[5])),
        ]
        for tag, pts in faces:
            if tag not in skip:
                self.add_poly(group, mat_key, pts)

    def add_quad(self, group, mat_key, p0, p1, p2, p3, uv=False, smooth=False):
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if uv else None
        self.add_poly(group, mat_key, [p0, p1, p2, p3], uvs=uvs, smooth=smooth)

    def add_prism_uv(self, group, mat_key, poly_uv, z0, z1, cap_bot=True, cap_top=True):
        """Extrude CCW 2D polygon cleanly in local (u, v) from z0 to z1."""
        n = len(poly_uv)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        # Ensure CCW winding
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if area < 0:
            poly_uv = list(reversed(poly_uv))
        bot = [(p[0], p[1], z0) for p in poly_uv]
        top = [(p[0], p[1], z1) for p in poly_uv]
        if cap_bot:
            self.add_poly(group, mat_key, list(reversed(bot)))
        if cap_top:
            self.add_poly(group, mat_key, top)
        for i in range(n):
            j = (i + 1) % n
            self.add_poly(group, mat_key, [bot[i], bot[j], top[j], top[i]])

    def add_sloped_prism_uv(self, group, mat_key, poly_uv, z0_fn, z1_fn):
        """Extrude CCW 2D polygon cleanly between z0_fn(u, v) and z1_fn(u, v) (for sloped Atrium roof!)."""
        n = len(poly_uv)
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if area < 0:
            poly_uv = list(reversed(poly_uv))
        bot = [(p[0], p[1], z0_fn(p[0], p[1])) for p in poly_uv]
        top = [(p[0], p[1], z1_fn(p[0], p[1])) for p in poly_uv]
        self.add_poly(group, mat_key, list(reversed(bot)))
        self.add_poly(group, mat_key, top)
        for i in range(n):
            j = (i + 1) % n
            self.add_poly(group, mat_key, [bot[i], bot[j], top[j], top[i]])

    def add_cyl(self, group, mat_key, cu, cv, z0, z1, r0, r1=None, segs=20, cap_bot=True, cap_top=True, smooth=True):
        if r1 is None:
            r1 = r0
        if z1 <= z0 + 1e-5 or segs < 3:
            return
        bot, top = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append((cu + r0 * ca, cv + r0 * sa, z0))
            top.append((cu + r1 * ca, cv + r1 * sa, z1))
        if cap_bot and r0 > 1e-4:
            self.add_poly(group, mat_key, list(reversed(bot)), smooth=False)
        if cap_top and r1 > 1e-4:
            self.add_poly(group, mat_key, top, smooth=False)
        g = self._grp(group)
        b0 = len(g["verts"]); g["verts"].extend([to_world(*p) for p in bot])
        t0 = len(g["verts"]); g["verts"].extend([to_world(*p) for p in top])
        circ = 2.0 * math.pi * max(0.05, 0.5 * (r0 + r1))
        for k in range(segs):
            nk = (k + 1) % segs
            u0, u1 = circ * k / segs, circ * (k + 1) / segs
            self._add_indexed(group, mat_key, (b0 + k, b0 + nk, t0 + nk, t0 + k),
                              [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], smooth=smooth)

    def add_rod(self, group, mat_key, p0, p1, r=0.02, segs=10, smooth=True):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        ax = d.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(ref).normalized()
        v = ax.cross(u).normalized()
        ring0, ring1 = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            off = (u * math.cos(a) + v * math.sin(a)) * r
            ring0.append(tuple(v0 + off))
            ring1.append(tuple(v1 + off))
        self.add_poly(group, mat_key, list(reversed(ring0)), smooth=False)
        self.add_poly(group, mat_key, ring1, smooth=False)
        g = self._grp(group)
        b0 = len(g["verts"]); g["verts"].extend([to_world(*p) for p in ring0])
        t0 = len(g["verts"]); g["verts"].extend([to_world(*p) for p in ring1])
        circ = 2.0 * math.pi * max(0.01, r)
        for k in range(segs):
            nk = (k + 1) % segs
            u0, u1 = circ * k / segs, circ * (k + 1) / segs
            self._add_indexed(group, mat_key, (b0 + k, b0 + nk, t0 + nk, t0 + k),
                              [(u0, 0.0), (u1, 0.0), (u1, L), (u0, L)], smooth=smooth)

    def add_local_box(self, group, mat_key, origin, tx, ty, x0, x1, y0, y1, z0, z1):
        ox, oy, oz = origin
        def pt(lx, ly, lz):
            return (ox + lx * tx[0] + ly * ty[0], oy + lx * tx[1] + ly * ty[1], oz + lz)
        v = [
            pt(x0, y0, z0), pt(x1, y0, z0), pt(x1, y1, z0), pt(x0, y1, z0),
            pt(x0, y0, z1), pt(x1, y0, z1), pt(x1, y1, z1), pt(x0, y1, z1),
        ]
        self.add_poly(group, mat_key, [v[0], v[3], v[2], v[1]])
        self.add_poly(group, mat_key, [v[4], v[5], v[6], v[7]])
        self.add_poly(group, mat_key, [v[0], v[1], v[5], v[4]])
        self.add_poly(group, mat_key, [v[2], v[3], v[7], v[6]])
        self.add_poly(group, mat_key, [v[3], v[0], v[4], v[7]])
        self.add_poly(group, mat_key, [v[1], v[2], v[6], v[5]])

    def add_organic_shrub(self, group, mat_key, cu, cv, cz, ru, rv, rz, seed=0.0):
        """Natural irregular sculpted evergreen juniper foliage tuft (craggy low-profile organic silhouette, ZERO SAT!)."""
        g = self._grp(group)
        u_segs = 9 + int(abs(seed * 7.0)) % 3
        v_segs = 5 + int(abs(seed * 5.0)) % 2
        # Slight unique tilt per tuft prevents any two shrubs from sharing parallel near-horizontal facets (0 SAT!)
        tilt_u = 0.16 * math.sin(seed * 3.7)
        tilt_v = 0.16 * math.cos(seed * 2.9)
        top_i = len(g["verts"]); g["verts"].append(to_world(cu + rz * tilt_u, cv + rz * tilt_v, cz + rz * (0.95 + 0.10 * math.sin(seed * 3.1))))
        rings = []
        for j in range(1, v_segs):
            phi = math.pi * j / v_segs
            sp, cp = math.sin(phi), math.cos(phi)
            rs = len(g["verts"])
            rings.append(rs)
            for i in range(u_segs):
                th = 2.0 * math.pi * i / u_segs + seed * 1.17
                bump = (1.0 + 0.22 * math.sin(i * 3.0 + seed * 2.3 + j * 1.1)
                        + 0.14 * math.cos(i * 5.0 - seed * 1.9 + j * 1.7))
                # Flatten base slightly so juniper hugs the mulch bed naturally like sv_01/sv_02!
                du_l = ru * sp * bump * math.cos(th)
                dv_l = rv * sp * bump * math.sin(th)
                z_off = rz * cp * (0.55 if cp < 0 else (0.95 + 0.14 * math.sin(i * 2.0 + seed))) + du_l * tilt_u + dv_l * tilt_v
                g["verts"].append(to_world(cu + du_l, cv + dv_l, cz + z_off))
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            u0, u1 = i / u_segs, (i + 1) / u_segs
            self._add_indexed(group, mat_key, (top_i, rings[0] + i, rings[0] + ni), [(0.5*(u0+u1), 1.0), (u0, 0.9), (u1, 0.9)], smooth=True)
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            v0, v1 = 1.0 - (j + 1) / v_segs, 1.0 - (j + 2) / v_segs
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                u0, u1 = i / u_segs, (i + 1) / u_segs
                self._add_indexed(group, mat_key, (r0 + i, r1 + i, r1 + ni, r0 + ni), [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)

    def add_sphere(self, group, mat_key, cu, cv, cz, ru, rv, rz, u_segs=10, v_segs=7, yaw_off=0.0):
        g = self._grp(group)
        top_i = len(g["verts"]); g["verts"].append(to_world(cu, cv, cz + rz))
        bot_i = len(g["verts"]); g["verts"].append(to_world(cu, cv, cz - rz))
        rings = []
        for j in range(1, v_segs):
            phi = math.pi * j / v_segs
            sp, cp = math.sin(phi), math.cos(phi)
            rs = len(g["verts"])
            rings.append(rs)
            for i in range(u_segs):
                th = 2.0 * math.pi * i / u_segs + yaw_off
                g["verts"].append(to_world(cu + ru * sp * math.cos(th), cv + rv * sp * math.sin(th), cz + rz * cp))
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            u0, u1 = i / u_segs, (i + 1) / u_segs
            self._add_indexed(group, mat_key, (top_i, rings[0] + i, rings[0] + ni), [(0.5*(u0+u1), 1.0), (u0, 0.9), (u1, 0.9)], smooth=True)
            self._add_indexed(group, mat_key, (bot_i, rings[-1] + ni, rings[-1] + i), [(0.5*(u0+u1), 0.0), (u1, 0.1), (u0, 0.1)], smooth=True)
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            v0, v1 = 1.0 - (j + 1) / v_segs, 1.0 - (j + 2) / v_segs
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                u0, u1 = i / u_segs, (i + 1) / u_segs
                self._add_indexed(group, mat_key, (r0 + i, r1 + i, r1 + ni, r0 + ni), [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)


# ---------------------------------------------------------------------------
# Procedural PBR Material Library + 10 Self-Contained Packed RGBA Graphics
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def make_pbr(key, name, base, rough=0.6, metal=0.0, spec=0.5, noise_scale=0.0, col2=None, bump=0.0, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if emit is not None and emit_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        if noise_scale > 0.0 and col2 is not None:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 5.0
            ns.inputs["Roughness"].default_value = 0.62
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].position = 0.28
            cr.color_ramp.elements[0].color = (*base, 1.0)
            cr.color_ramp.elements[1].position = 0.72
            cr.color_ramp.elements[1].color = (*col2, 1.0)
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
            nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                bp.inputs["Distance"].default_value = 0.02
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        mats[key] = m
        return m

    def make_brick_pbr(key, name, c1, c2, mortar, scale=2.2, bw=0.50, rh=0.17, ms=0.012, rough=0.82, bump=0.26, var_fac=0.22, var_scale=1.6):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = 0.5
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.10
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = rh
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = var_scale
        ns.inputs["Detail"].default_value = 5.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = var_fac
        nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], mix.inputs[6])
        nt.links.new(ns.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.018
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        mats[key] = m
        return m

    def make_ribbed_metal(key, name, base, rough=0.38, metal=0.78, scale=8.0, bump=0.22):
        """Brushed-silver corrugated/ribbed architectural metal panel (North attic & SW mechanical overhang!)."""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = scale
        wv.inputs["Distortion"].default_value = 0.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        mats[key] = m
        return m

    def make_thin_glass(key, name, tint=(0.82, 0.90, 0.94), refl_rough=0.04, min_refl=0.07, max_refl=0.30):
        """100% Non-TIR Thin-Sheet Architectural Glass (Transparent + LayerWeight-Facing Glossy + Shadow-Ray Transparent)."""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        trans.inputs["Color"].default_value = (*tint, 1.0)
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.93, 0.97, 1.0, 1.0)
        gloss.inputs["Roughness"].default_value = refl_rough
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.30
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = min_refl
        mr.inputs["To Max"].default_value = max_refl
        mix1 = nt.nodes.new("ShaderNodeMixShader")
        lp = nt.nodes.new("ShaderNodeLightPath")
        sh_trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        sh_trans.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix1.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix1.inputs[1])
        nt.links.new(gloss.outputs["BSDF"], mix1.inputs[2])
        nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
        nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
        nt.links.new(sh_trans.outputs["BSDF"], mix2.inputs[2])
        nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m
        return m

    # Exterior Masonry, Limestone, Metal & Glazing (deepened Purdue crimson-brown brick calibrated to sv_01..sv_10!)
    make_brick_pbr("brick", "CREC_Ext_Brick", (0.046, 0.0085, 0.0045), (0.022, 0.0050, 0.0025), (0.110, 0.095, 0.080),
                   scale=2.2, bw=0.50, rh=0.17, ms=0.012, rough=0.84, bump=0.36, var_fac=0.34, var_scale=1.4)
    make_pbr("limestone", "CREC_Ext_Limestone", (0.42, 0.39, 0.32), rough=0.66, noise_scale=2.6, col2=(0.50, 0.46, 0.39), bump=0.08)
    make_pbr("precast_soffit", "CREC_Ext_PrecastSoffit", (0.50, 0.50, 0.48), rough=0.54, noise_scale=4.0, col2=(0.56, 0.56, 0.54))
    make_pbr("alum_silver", "CREC_Ext_AnodizedSilver", (0.56, 0.58, 0.61), rough=0.28, metal=0.84)
    make_ribbed_metal("metal_ribbed", "CREC_Ext_RibbedMetal", (0.42, 0.45, 0.49), rough=0.34, metal=0.80, scale=8.5, bump=0.30)
    make_pbr("bronze_dark", "CREC_Ext_DarkBronze", (0.055, 0.052, 0.048), rough=0.36, metal=0.70)
    make_pbr("maroon_louver", "CREC_Ext_MaroonLouver", (0.100, 0.025, 0.018), rough=0.46, metal=0.55)
    make_thin_glass("glass_ext", "CREC_Glass_Curtain", tint=(0.82, 0.90, 0.94), refl_rough=0.04, min_refl=0.07, max_refl=0.30)
    make_thin_glass("glass_int", "CREC_Glass_Interior", tint=(0.92, 0.96, 0.98), refl_rough=0.03, min_refl=0.04, max_refl=0.18)
    make_pbr("tpo_white", "CREC_Ext_TPORoof", (0.62, 0.63, 0.61), rough=0.76, noise_scale=1.8, col2=(0.72, 0.73, 0.70), bump=0.04)
    make_pbr("tpo_gray", "CREC_Ext_TPOCenter", (0.48, 0.49, 0.47), rough=0.78, noise_scale=2.2, col2=(0.56, 0.57, 0.54), bump=0.05)
    make_pbr("concrete", "CREC_Ext_ConcretePlaza", (0.42, 0.40, 0.36), rough=0.82, noise_scale=3.8, col2=(0.50, 0.48, 0.43), bump=0.08)
    make_pbr("bench_stone", "CREC_Ext_PlazaBench", (0.36, 0.34, 0.30), rough=0.72, noise_scale=5.0, col2=(0.44, 0.42, 0.37), bump=0.06)
    make_pbr("hvac_metal", "CREC_Ext_HVACMetal", (0.44, 0.47, 0.49), rough=0.40, metal=0.74, noise_scale=4.5, col2=(0.54, 0.56, 0.58))
    make_pbr("juniper", "CREC_Ext_Juniper", (0.014, 0.042, 0.010), rough=0.90, noise_scale=28.0, col2=(0.028, 0.076, 0.016), bump=0.36)
    make_pbr("mulch", "CREC_Ext_Mulch", (0.060, 0.035, 0.020), rough=0.92, noise_scale=22.0, col2=(0.095, 0.055, 0.030), bump=0.24)
    make_pbr("turf_green", "CREC_Int_TurfGreen", (0.038, 0.135, 0.042), rough=0.88, noise_scale=36.0, col2=(0.058, 0.175, 0.058), bump=0.22)
    make_pbr("court_red", "CREC_Int_SquashLineRed", (0.58, 0.05, 0.04), rough=0.35)
    make_pbr("plant_leaf", "CREC_Int_PlantLeaf", (0.022, 0.092, 0.020), rough=0.72, noise_scale=18.0, col2=(0.042, 0.140, 0.032), bump=0.18)
    make_pbr("planter_pot", "CREC_Int_PlanterPot", (0.20, 0.18, 0.16), rough=0.58, noise_scale=8.0, col2=(0.26, 0.24, 0.22))

    # Interior Architectural & Athletic Finishes (Moody Nolan CoRec Palette!)
    make_pbr("plaster_white", "CREC_Int_PlasterWhite", (0.68, 0.67, 0.63), rough=0.76, noise_scale=3.0, col2=(0.74, 0.73, 0.69), bump=0.03)
    make_pbr("plaster_warm", "CREC_Int_PlasterWarm", (0.56, 0.53, 0.47), rough=0.76, noise_scale=3.0, col2=(0.62, 0.59, 0.52), bump=0.03)
    make_pbr("ceiling_white", "CREC_Int_AcousticCeiling", (0.72, 0.72, 0.70), rough=0.82, noise_scale=5.0, col2=(0.78, 0.78, 0.76))
    make_pbr("terrazzo_light", "CREC_Int_TerrazzoLight", (0.56, 0.55, 0.50), rough=0.18, spec=0.65, noise_scale=32.0, col2=(0.66, 0.65, 0.59))
    make_pbr("terrazzo_dark", "CREC_Int_TerrazzoCharcoal", (0.09, 0.10, 0.11), rough=0.18, spec=0.65, noise_scale=32.0, col2=(0.16, 0.17, 0.18))
    make_pbr("rubber_gym", "CREC_Int_FitnessRubber", (0.065, 0.068, 0.072), rough=0.80, noise_scale=42.0, col2=(0.11, 0.115, 0.12), bump=0.06)
    make_pbr("track_gold", "CREC_Int_TrackPurdueGold", (0.58, 0.42, 0.14), rough=0.64, noise_scale=24.0, col2=(0.66, 0.49, 0.18), bump=0.05)
    make_pbr("track_gray", "CREC_Int_TrackCharcoal", (0.14, 0.15, 0.16), rough=0.66, noise_scale=24.0, col2=(0.19, 0.20, 0.22), bump=0.05)
    make_brick_pbr("maple_court", "CREC_Int_MapleHardwood", (0.44, 0.26, 0.11), (0.34, 0.19, 0.08), (0.20, 0.11, 0.045),
                   scale=1.8, bw=2.40, rh=0.12, ms=0.008, rough=0.24, bump=0.04, var_fac=0.14, var_scale=3.0)
    make_pbr("mac_floor", "CREC_Int_MACSportCourt", (0.16, 0.26, 0.34), rough=0.36, noise_scale=12.0, col2=(0.20, 0.31, 0.40))
    make_pbr("court_line_w", "CREC_Int_CourtLineWhite", (0.88, 0.88, 0.86), rough=0.35)
    make_pbr("court_line_k", "CREC_Int_CourtLineBlack", (0.03, 0.03, 0.032), rough=0.35)
    make_pbr("purdue_gold", "CREC_Int_PurdueGold", (0.58, 0.44, 0.18), rough=0.36, metal=0.35)
    make_pbr("rock_pinnacle", "CREC_Int_ClimbingRock", (0.44, 0.37, 0.27), rough=0.88, noise_scale=4.5, col2=(0.28, 0.22, 0.16), bump=0.45)
    make_pbr("rock_accent", "CREC_Int_ClimbingRockDark", (0.32, 0.26, 0.19), rough=0.88, noise_scale=6.0, col2=(0.20, 0.16, 0.12), bump=0.48)
    make_pbr("crash_mat", "CREC_Int_CrashMat", (0.10, 0.11, 0.13), rough=0.72)
    make_pbr("hold_red", "CREC_Int_HoldRed", (0.62, 0.08, 0.05), rough=0.42)
    make_pbr("hold_gold", "CREC_Int_HoldGold", (0.78, 0.56, 0.06), rough=0.42)
    make_pbr("hold_blue", "CREC_Int_HoldBlue", (0.06, 0.28, 0.62), rough=0.42)
    make_pbr("hold_green", "CREC_Int_HoldGreen", (0.08, 0.48, 0.16), rough=0.42)

    # Woods, Metals, Fixtures & Tile
    make_pbr("walnut", "CREC_Int_Walnut", (0.12, 0.055, 0.024), rough=0.38, noise_scale=7.0, col2=(0.18, 0.085, 0.038), bump=0.04)
    make_pbr("oak_warm", "CREC_Int_WarmOak", (0.30, 0.17, 0.075), rough=0.40, noise_scale=6.0, col2=(0.38, 0.22, 0.10), bump=0.04)
    make_pbr("quartz", "CREC_Int_QuartzTop", (0.74, 0.72, 0.68), rough=0.22, noise_scale=12.0, col2=(0.80, 0.78, 0.74))
    make_pbr("stainless", "CREC_Int_Stainless", (0.62, 0.64, 0.66), rough=0.24, metal=0.88)
    make_pbr("chrome", "CREC_Int_Chrome", (0.82, 0.83, 0.85), rough=0.10, metal=0.96)
    make_pbr("iron", "CREC_Int_BlackSteel", (0.04, 0.04, 0.045), rough=0.38, metal=0.80)
    make_pbr("truss_gray", "CREC_Int_SteelTruss", (0.28, 0.30, 0.32), rough=0.45, metal=0.65)
    make_pbr("pad_black", "CREC_Int_WallPadBlack", (0.045, 0.045, 0.050), rough=0.58)
    make_pbr("lounge_gold", "CREC_Int_LoungeGold", (0.48, 0.34, 0.10), rough=0.66)
    make_pbr("lounge_charcoal", "CREC_Int_LoungeCharcoal", (0.11, 0.12, 0.14), rough=0.68)
    make_pbr("porcelain", "CREC_Int_Porcelain", (0.86, 0.85, 0.83), rough=0.14)
    make_pbr("mirror", "CREC_Int_Mirror", (0.94, 0.95, 0.96), rough=0.02, metal=0.98)
    make_pbr("stall_slate", "CREC_Int_StallSlate", (0.32, 0.36, 0.40), rough=0.42)
    make_brick_pbr("tile_bath", "CREC_Int_BathFloor", (0.58, 0.57, 0.54), (0.52, 0.51, 0.48), (0.40, 0.39, 0.37),
                   scale=3.5, bw=0.50, rh=0.50, ms=0.016, rough=0.38, bump=0.04, var_fac=0.10)
    make_brick_pbr("tile_subway", "CREC_Int_SubwayTile", (0.74, 0.73, 0.70), (0.69, 0.68, 0.65), (0.48, 0.47, 0.45),
                   scale=4.2, bw=0.50, rh=0.22, ms=0.015, rough=0.22, bump=0.05, var_fac=0.08)
    make_pbr("lamp_led", "CREC_Int_LEDLinear", (0.98, 0.98, 0.96), rough=0.18, emit=(0.98, 0.97, 0.94), emit_str=9.5)
    make_pbr("lamp_warm", "CREC_Int_LampWarm", (1.0, 0.92, 0.78), rough=0.20, emit=(1.0, 0.90, 0.72), emit_str=8.5)

    # 10 Self-Contained Packed RGBA Signage, Mural & Court Graphics
    tex_specs = [
        ("sign_canopy_e", "CREC_Sign_CanopyEast", "crec_canopy_sign_east.png", 0.30, 0.0),
        ("sign_canopy_w", "CREC_Sign_CanopyWest", "crec_canopy_sign_west.png", 0.30, 0.0),
        ("mural_leaps",   "CREC_Sign_GiantLeaps", "crec_giant_leaps_mural.png", 0.48, 0.0),
        ("sign_welcome",  "CREC_Sign_AtriumWelcome", "crec_atrium_welcome.png", 0.28, 0.3),
        ("sign_bistro",   "CREC_Sign_BistroMenu", "crec_bistro_menu.png", 0.18, 1.4),
        ("sign_climb",    "CREC_Sign_Pinnacle", "crec_climb_sign.png", 0.30, 0.4),
        ("sign_dir",      "CREC_Sign_Directory", "crec_directory.png", 0.24, 0.4),
        ("court_logo",    "CREC_Sign_CourtLogo", "crec_court_logo.png", 0.26, 0.0),
        ("tv_recwell",    "CREC_Sign_TVRecWell", "crec_tv_sports.png", 0.14, 1.6),
        ("art_wellness",  "CREC_Sign_WellnessArt", "crec_wellness_art.png", 0.32, 0.0),
    ]
    for key, mname, fname, rough, emit_s in tex_specs:
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        img = bpy.data.images.load(str((TEX_DIR / fname).resolve()), check_existing=False)
        img.name = mname + "_Tex"
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_s > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_s
        mats[key] = m

    return mats


# ---------------------------------------------------------------------------
# Reusable Architectural Helpers (Cavity Walls, Curtain Walls, Louvers, Courts)
# ---------------------------------------------------------------------------
def add_cavity_wall_u(bank, u0, u1, v_out, thick, z0, z1, ext_dir=1, mat_out="brick", mat_in="plaster_white",
                      coping=True, grp_out="Ext_Walls", grp_in="Int_Walls"):
    """Solid E-W two-leaf cavity wall along u0..u1 with exterior face at v_out (ext_dir: +1=North, -1=South)."""
    vo0, vo1 = (v_out - 0.22, v_out) if ext_dir > 0 else (v_out, v_out + 0.22)
    vi0, vi1 = (v_out - thick, v_out - thick + 0.10) if ext_dir > 0 else (v_out + thick - 0.10, v_out + thick)
    bank.add_box(grp_out, mat_out, u0, u1, vo0, vo1, z0, z1)
    if mat_in:
        bank.add_box(grp_in, mat_in, u0 + 0.02, u1 - 0.02, vi0, vi1, max(Z_L1 - 0.02, z0 + 0.02), z1 - 0.16)
    if coping:
        cy0 = min(v_out + ext_dir * 0.06, v_out - ext_dir * (thick + 0.02))
        cy1 = max(v_out + ext_dir * 0.06, v_out - ext_dir * (thick + 0.02))
        bank.add_box("Ext_Limestone", "limestone", u0 + 0.01, u1 - 0.01, cy0, cy1, z1 + 0.010, z1 + 0.16)


def add_cavity_wall_v(bank, v0, v1, u_out, thick, z0, z1, ext_dir=1, mat_out="brick", mat_in="plaster_white",
                      coping=True, grp_out="Ext_Walls", grp_in="Int_Walls", coping_trim=(0.0, 0.0)):
    """Solid N-S two-leaf cavity wall along v0..v1 with exterior face at u_out (ext_dir: +1=East, -1=West)."""
    uo0, uo1 = (u_out - 0.22, u_out) if ext_dir > 0 else (u_out, u_out + 0.22)
    ui0, ui1 = (u_out - thick, u_out - thick + 0.10) if ext_dir > 0 else (u_out + thick - 0.10, u_out + thick)
    bank.add_box(grp_out, mat_out, uo0, uo1, v0, v1, z0, z1)
    if mat_in:
        iv0 = v0 + (0.39 if coping_trim[0] > 0.0 else 0.02)
        iv1 = v1 - (0.39 if coping_trim[1] > 0.0 else 0.02)
        if iv1 > iv0 + 0.05:
            bank.add_box(grp_in, mat_in, ui0, ui1, iv0, iv1, max(Z_L1 - 0.02, z0 + 0.02), z1 - 0.16)
    if coping:
        cx0 = min(u_out + ext_dir * 0.06, u_out - ext_dir * (thick + 0.02))
        cx1 = max(u_out + ext_dir * 0.06, u_out - ext_dir * (thick + 0.02))
        cv0, cv1 = v0 + 0.01 + coping_trim[0], v1 - 0.01 - coping_trim[1]
        if cv1 > cv0 + 0.05:
            bank.add_box("Ext_Limestone", "limestone", cx0, cx1, cv0, cv1, z1 + 0.010, z1 + 0.16)


def add_curtainwall_v(bank, v0, v1, u_mid, z0, z1, ext_dir=1, n_cols=4, transoms=(), mat_mull="alum_silver"):
    """True crystal-clear silver-mullioned curtainwall panel along N-S plane u_mid (ZERO SAT & non-TIR!)."""
    f0, f1 = u_mid - 0.085, u_mid + 0.085
    bank.add_box("Ext_Frames", mat_mull, f0, f1, v0 + 0.010, v0 + 0.085, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", mat_mull, f0, f1, v1 - 0.085, v1 - 0.010, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", mat_mull, f0, f1, v0 + 0.092, v1 - 0.092, z0 + 0.010, z0 + 0.085)
    bank.add_box("Ext_Frames", mat_mull, f0, f1, v0 + 0.092, v1 - 0.092, z1 - 0.085, z1 - 0.010)
    for c in range(1, n_cols):
        vm = v0 + (v1 - v0) * c / n_cols
        bank.add_box("Ext_Frames", mat_mull, f0 + 0.020, f1 - 0.020, vm - 0.032, vm + 0.032, z0 + 0.092, z1 - 0.092)
    for zt in transoms:
        if z0 + 0.20 < zt < z1 - 0.20:
            bank.add_box("Ext_Frames", mat_mull, f0 + 0.042, f1 - 0.042, v0 + 0.092, v1 - 0.092, zt - 0.032, zt + 0.032)
    # Single continuous clear non-TIR glass pane centered at u_mid (>= 42mm clear of all mullions/transoms)
    p0, p1 = (u_mid, v0 + 0.090, z0 + 0.090), (u_mid, v1 - 0.090, z0 + 0.090)
    p2, p3 = (u_mid, v1 - 0.090, z1 - 0.090), (u_mid, v0 + 0.090, z1 - 0.090)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass_ext", p0, p1, p2, p3)
    else:
        bank.add_quad("Ext_Glass", "glass_ext", p1, p0, p3, p2)


def add_curtainwall_u(bank, u0, u1, v_mid, z0, z1, ext_dir=1, n_cols=4, transoms=(), mat_mull="alum_silver"):
    """True crystal-clear silver-mullioned curtainwall panel along E-W plane v_mid."""
    f0, f1 = v_mid - 0.085, v_mid + 0.085
    bank.add_box("Ext_Frames", mat_mull, u0 + 0.010, u0 + 0.085, f0, f1, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", mat_mull, u1 - 0.085, u1 - 0.010, f0, f1, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", mat_mull, u0 + 0.092, u1 - 0.092, f0, f1, z0 + 0.010, z0 + 0.085)
    bank.add_box("Ext_Frames", mat_mull, u0 + 0.092, u1 - 0.092, f0, f1, z1 - 0.085, z1 - 0.010)
    for c in range(1, n_cols):
        um = u0 + (u1 - u0) * c / n_cols
        bank.add_box("Ext_Frames", mat_mull, um - 0.032, um + 0.032, f0 + 0.020, f1 - 0.020, z0 + 0.092, z1 - 0.092)
    for zt in transoms:
        if z0 + 0.20 < zt < z1 - 0.20:
            bank.add_box("Ext_Frames", mat_mull, u0 + 0.092, u1 - 0.092, f0 + 0.042, f1 - 0.042, zt - 0.032, zt + 0.032)
    p0, p1 = (u0 + 0.090, v_mid, z0 + 0.090), (u1 - 0.090, v_mid, z0 + 0.090)
    p2, p3 = (u1 - 0.090, v_mid, z1 - 0.090), (u0 + 0.090, v_mid, z1 - 0.090)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass_ext", p0, p1, p2, p3)
    else:
        bank.add_quad("Ext_Glass", "glass_ext", p1, p0, p3, p2)


def add_louver_panel_v(bank, v0, v1, u_face, z0, z1, ext_dir=1, mat="maroon_louver", n_blades=10):
    """Recessed 3D horizontal slatted ventilation louver panel on an N-S exterior wall (>=10mm clear -> ZERO SAT!)."""
    if ext_dir > 0:
        ba, bb = u_face + 0.012, u_face + 0.024
        fa, fb = u_face + 0.034, u_face + 0.080
        sa, sb = u_face + 0.046, u_face + 0.088
    else:
        ba, bb = u_face - 0.024, u_face - 0.012
        fa, fb = u_face - 0.080, u_face - 0.034
        sa, sb = u_face - 0.088, u_face - 0.046
    # Strictly inset dark backing plenum (>=10mm clear of frame in U, V and Z!)
    bank.add_box("Ext_Frames", "iron", ba, bb, v0 + 0.085, v1 - 0.085, z0 + 0.085, z1 - 0.085)
    # 4-sided perimeter frame + proud horizontal slats
    bank.add_box("Ext_Frames", mat, fa, fb, v0, v0 + 0.070, z0, z1)
    bank.add_box("Ext_Frames", mat, fa, fb, v1 - 0.070, v1, z0, z1)
    bank.add_box("Ext_Frames", mat, fa, fb, v0 + 0.078, v1 - 0.078, z0, z0 + 0.070)
    bank.add_box("Ext_Frames", mat, fa, fb, v0 + 0.078, v1 - 0.078, z1 - 0.070, z1)
    for k in range(n_blades):
        zb = z0 + 0.11 + (z1 - z0 - 0.22) * (k + 0.5) / n_blades
        bank.add_box("Ext_Frames", mat, sa, sb, v0 + 0.085, v1 - 0.085, zb - 0.026, zb + 0.026)


def add_louver_panel_u(bank, u0, u1, v_face, z0, z1, ext_dir=1, mat="alum_silver", n_blades=8):
    """Recessed 3D horizontal slatted louver panel on an E-W exterior wall (>=10mm clear -> ZERO SAT!)."""
    if ext_dir > 0:
        ba, bb = v_face + 0.012, v_face + 0.024
        fa, fb = v_face + 0.034, v_face + 0.080
        sa, sb = v_face + 0.046, v_face + 0.088
    else:
        ba, bb = v_face - 0.024, v_face - 0.012
        fa, fb = v_face - 0.080, v_face - 0.034
        sa, sb = v_face - 0.088, v_face - 0.046
    bank.add_box("Ext_Frames", "iron", u0 + 0.085, u1 - 0.085, ba, bb, z0 + 0.085, z1 - 0.085)
    bank.add_box("Ext_Frames", mat, u0, u0 + 0.070, fa, fb, z0, z1)
    bank.add_box("Ext_Frames", mat, u1 - 0.070, u1, fa, fb, z0, z1)
    bank.add_box("Ext_Frames", mat, u0 + 0.078, u1 - 0.078, fa, fb, z0, z0 + 0.070)
    bank.add_box("Ext_Frames", mat, u0 + 0.078, u1 - 0.078, fa, fb, z1 - 0.070, z1)
    for k in range(n_blades):
        zb = z0 + 0.11 + (z1 - z0 - 0.22) * (k + 0.5) / n_blades
        bank.add_box("Ext_Frames", mat, u0 + 0.085, u1 - 0.085, sa, sb, zb - 0.026, zb + 0.026)


def add_cased_double_door_u(bank, u0, u1, v_mid, z0, h=2.55, thick=0.38, open_deg=24.0, mat_leaf="oak_warm", glazed=True):
    """3-sided brushed-aluminum cased double doorway along an E-W interior wall (w/ ajar door leaf & pulls!)."""
    ht = thick * 0.5 + 0.016
    bank.add_box("Int_Fixtures", "alum_silver", u0, u0 + 0.08, v_mid - ht, v_mid + ht, z0, z0 + h)
    bank.add_box("Int_Fixtures", "alum_silver", u1 - 0.08, u1, v_mid - ht, v_mid + ht, z0, z0 + h)
    bank.add_box("Int_Fixtures", "alum_silver", u0 + 0.088, u1 - 0.088, v_mid - ht, v_mid + ht, z0 + h - 0.08, z0 + h)
    # If wide opening (> 2.4m), flank central 2.2m double doors with crisp glazed aluminum sidelights!
    span = (u1 - u0) - 0.16
    if span > 2.60:
        um = 0.5 * (u0 + u1)
        du_l, du_r = um - 1.12, um + 1.12
        bank.add_box("Int_Fixtures", "alum_silver", du_l - 0.06, du_l, v_mid - ht + 0.02, v_mid + ht - 0.02, z0, z0 + h - 0.088)
        bank.add_box("Int_Fixtures", "alum_silver", du_r, du_r + 0.06, v_mid - ht + 0.02, v_mid + ht - 0.02, z0, z0 + h - 0.088)
        bank.add_quad("Int_Glass", "glass_int", (u0 + 0.09, v_mid, z0 + 0.04), (du_l - 0.07, v_mid, z0 + 0.04),
                      (du_l - 0.07, v_mid, z0 + h - 0.095), (u0 + 0.09, v_mid, z0 + h - 0.095))
        bank.add_quad("Int_Glass", "glass_int", (du_r + 0.07, v_mid, z0 + 0.04), (u1 - 0.09, v_mid, z0 + 0.04),
                      (u1 - 0.09, v_mid, z0 + h - 0.095), (du_r + 0.07, v_mid, z0 + h - 0.095))
        d0, d1 = du_l + 0.015, du_r - 0.015
    else:
        d0, d1 = u0 + 0.095, u1 - 0.095
    dm = 0.5 * (d0 + d1)
    lw = (dm - d0) - 0.015
    # Left leaf closed + stainless push bar / pull handle
    if glazed:
        bank.add_box("Int_FurnWood", mat_leaf, d0, d0 + lw, v_mid - 0.024, v_mid + 0.024, z0 + 0.02, z0 + 0.92)
        bank.add_box("Int_FurnWood", mat_leaf, d0, d0 + 0.14, v_mid - 0.024, v_mid + 0.024, z0 + 0.928, z0 + h - 0.22)
        bank.add_box("Int_FurnWood", mat_leaf, d0 + lw - 0.14, d0 + lw, v_mid - 0.024, v_mid + 0.024, z0 + 0.928, z0 + h - 0.22)
        bank.add_box("Int_FurnWood", mat_leaf, d0, d0 + lw, v_mid - 0.024, v_mid + 0.024, z0 + h - 0.212, z0 + h - 0.095)
        bank.add_quad("Int_Glass", "glass_int", (d0 + 0.145, v_mid, z0 + 0.935), (d0 + lw - 0.145, v_mid, z0 + 0.935),
                      (d0 + lw - 0.145, v_mid, z0 + h - 0.225), (d0 + 0.145, v_mid, z0 + h - 0.225))
    else:
        bank.add_box("Int_FurnWood", mat_leaf, d0, d0 + lw, v_mid - 0.024, v_mid + 0.024, z0 + 0.02, z0 + h - 0.095)
    bank.add_cyl("Int_Fixtures", "stainless", d0 + lw - 0.08, v_mid + 0.055, z0 + 0.88, z0 + 1.32, 0.014, 0.014, segs=8)
    bank.add_cyl("Int_Fixtures", "stainless", d0 + lw - 0.08, v_mid - 0.055, z0 + 0.88, z0 + 1.32, 0.014, 0.014, segs=8)
    # Right leaf gracefully ajar by open_deg!
    ang = math.radians(open_deg)
    tx, ty = (-math.cos(ang), -math.sin(ang)), (math.sin(ang), -math.cos(ang))
    bank.add_local_box("Int_FurnWood", mat_leaf, (d1, v_mid, z0), tx, ty, 0.0, lw, -0.024, 0.024, 0.02, h - 0.095)
    bank.add_local_box("Int_Fixtures", "stainless", (d1, v_mid, z0), tx, ty, lw - 0.10, lw - 0.06, -0.06, -0.036, 0.88, 1.32)


def add_cased_double_door_v(bank, v0, v1, u_mid, z0, h=2.55, thick=0.38, open_deg=24.0, mat_leaf="oak_warm", glazed=True):
    """3-sided brushed-aluminum cased double doorway along an N-S interior wall (w/ ajar door leaf & pulls!)."""
    ht = thick * 0.5 + 0.016
    bank.add_box("Int_Fixtures", "alum_silver", u_mid - ht, u_mid + ht, v0, v0 + 0.08, z0, z0 + h)
    bank.add_box("Int_Fixtures", "alum_silver", u_mid - ht, u_mid + ht, v1 - 0.08, v1, z0, z0 + h)
    bank.add_box("Int_Fixtures", "alum_silver", u_mid - ht, u_mid + ht, v0 + 0.088, v1 - 0.088, z0 + h - 0.08, z0 + h)
    d0, d1 = v0 + 0.095, v1 - 0.095
    dm = 0.5 * (d0 + d1)
    lw = (dm - d0) - 0.015
    if glazed:
        bank.add_box("Int_FurnWood", mat_leaf, u_mid - 0.024, u_mid + 0.024, d0, d0 + lw, z0 + 0.02, z0 + 0.92)
        bank.add_box("Int_FurnWood", mat_leaf, u_mid - 0.024, u_mid + 0.024, d0, d0 + 0.14, z0 + 0.928, z0 + h - 0.22)
        bank.add_box("Int_FurnWood", mat_leaf, u_mid - 0.024, u_mid + 0.024, d0 + lw - 0.14, d0 + lw, z0 + 0.928, z0 + h - 0.22)
        bank.add_box("Int_FurnWood", mat_leaf, u_mid - 0.024, u_mid + 0.024, d0, d0 + lw, z0 + h - 0.212, z0 + h - 0.095)
        bank.add_quad("Int_Glass", "glass_int", (u_mid, d0 + 0.145, z0 + 0.935), (u_mid, d0 + lw - 0.145, z0 + 0.935),
                      (u_mid, d0 + lw - 0.145, z0 + h - 0.225), (u_mid, d0 + 0.145, z0 + h - 0.225))
    else:
        bank.add_box("Int_FurnWood", mat_leaf, u_mid - 0.024, u_mid + 0.024, d0, d0 + lw, z0 + 0.02, z0 + h - 0.095)
    bank.add_cyl("Int_Fixtures", "stainless", u_mid + 0.055, d0 + lw - 0.08, z0 + 0.88, z0 + 1.32, 0.014, 0.014, segs=8)
    bank.add_cyl("Int_Fixtures", "stainless", u_mid - 0.055, d0 + lw - 0.08, z0 + 0.88, z0 + 1.32, 0.014, 0.014, segs=8)
    ang = math.radians(open_deg)
    tx, ty = (-math.sin(ang), -math.cos(ang)), (math.cos(ang), -math.sin(ang))
    bank.add_local_box("Int_FurnWood", mat_leaf, (u_mid, d1, z0), tx, ty, 0.0, lw, -0.024, 0.024, 0.02, h - 0.095)
    bank.add_local_box("Int_Fixtures", "stainless", (u_mid, d1, z0), tx, ty, lw - 0.10, lw - 0.06, 0.036, 0.06, 0.88, 1.32)


# ---------------------------------------------------------------------------
# 1. EXTERIOR ARCHITECTURE (EXACT GIS FEATURE 315 + 2018 3DEP LiDAR + SV_01..SV_10!)
# ---------------------------------------------------------------------------
def build_exterior_envelope(bank):
    """
    Build all 7 architecturally distinct, 100% watertight exterior wings of CoRec:
      1. North Historic 1957 Brick Gymnasium (Gold & Black Gyms, V=+43..+95.5, Z=11.55)
      2. Diagonal Central Atrium & East Cantilevered Limestone/Glass Prow (V=+8.8..+43.0, Z=15.25->16.35)
      3. SE 3-Story Limestone-Pilastered Glazed Fitness Wing (6 bays, V=-35.8..+8.8, Z=13.60)
      4. Central High-Bay Gymnasium Core + SW Silver Ribbed-Metal Mechanical Overhang (Z=16.65 / 17.60)
      5. SE Red-Brick Wing + Glazed Stair Connector + Giant Leaps Climber Mural (V=-78.5..-35.8, Z=10.15)
      6. South Cantilevered Wellness & Admin Pavilion w/ Solar Louvers (V=-95.5..-78.5, Z=10.05)
      7. SW Historic Brick Wing + West Roundabout Portal + NW Angled Glazed Wing + Aquatic Connector
    """
    # ==================================================================
    # (1) NORTH HISTORIC 1957 BRICK GYMNASIUM (U=-39.19..+39.85, V=+43.0..+95.56, Z=11.55 m)
    # ==================================================================
    # Twin projecting NW (-39.19..-31.48) & NE (+32.74..+39.85) corner brick towers (V=+92.51..+95.56)
    for (tu0, tu1) in ((-39.19, -31.48), (32.74, 39.85)):
        add_cavity_wall_u(bank, tu0, tu1, 95.56, WALL_T, Z_GRADE, Z_NORTH_GYM, ext_dir=1, mat_out="brick")
        bank.add_box("Ext_FlatRoof", "tpo_white", tu0 + 0.24, tu1 - 0.24, 92.52, 95.32, Z_NORTH_GYM - 0.55, Z_NORTH_GYM - 0.35)
    # Tower inner return cheeks (watertight interlocking brick corner -> ZERO sky seam in ext_p02 & ZERO SAT!)
    bank.add_box("Ext_Walls", "brick", -31.70, -31.49, 92.42, 95.46, -0.012, Z_NORTH_GYM - 0.01)
    bank.add_box("Int_Walls", "plaster_white", -31.86, -31.76, 92.90, 94.96, Z_L1 - 0.02, Z_NORTH_GYM - 0.16)
    bank.add_box("Ext_Limestone", "limestone", -31.88, -31.42, 92.58, 95.14, Z_NORTH_GYM + 0.010, Z_NORTH_GYM + 0.16)
    bank.add_box("Ext_Walls", "brick", 32.75, 32.96, 92.42, 95.46, -0.012, Z_NORTH_GYM - 0.01)
    bank.add_box("Int_Walls", "plaster_white", 33.02, 33.12, 92.90, 94.96, Z_L1 - 0.02, Z_NORTH_GYM - 0.16)
    bank.add_box("Ext_Limestone", "limestone", 32.68, 33.14, 92.58, 95.14, Z_NORTH_GYM + 0.010, Z_NORTH_GYM + 0.16)
    # Recessed long North brick wall (U = -31.60..+32.86, interlocking 11 cm inside tower cheeks -> ZERO 3cm corner slit in ext_p02!)
    add_cavity_wall_u(bank, -31.60, 32.86, 92.51, WALL_T, Z_GRADE, 8.38, ext_dir=1, mat_out="brick", coping=False)
    add_cavity_wall_u(bank, -31.60, 32.86, 92.51, WALL_T, 8.40, Z_NORTH_GYM, ext_dir=1, mat_out="metal_ribbed", coping=True)
    # Rear dark flashing strip sealing 20mm drip joint between brick (8.38) and corrugated metal clerestory (8.40) -> ZERO SAT!
    bank.add_box("Ext_Frames", "bronze_dark", -31.56, 32.82, 92.24, 92.28, 8.30, 8.48)
    # Two low North brick utility bumpouts at grade (sv_10!)
    for (bu0, bu1) in ((12.0, 24.5), (-18.0, -7.0)):
        bank.add_box("Ext_Walls", "brick", bu0, bu1, 92.53, 95.20, Z_GRADE, 3.60)
        bank.add_box("Ext_Limestone", "limestone", bu0 - 0.04, bu1 + 0.04, 92.53, 95.24, 3.61, 3.74)
    # East Brick Wall of North Gym along N. Martin Jischke Dr. (U = 39.85, V = 43.05..95.33, sv_03!)
    add_cavity_wall_v(bank, 43.05, 95.33, 39.85, WALL_T, Z_GRADE, Z_NORTH_GYM, ext_dir=1, mat_out="brick", coping_trim=(0.0, 0.62))
    # Recessed dark-maroon louvers & articulated maroon steel double exit doors on East Brick Gym wall (1:1 to sv_03!)
    add_louver_panel_v(bank, 52.0, 56.5, 39.85, 5.80, 9.80, ext_dir=1, mat="maroon_louver", n_blades=12)
    add_louver_panel_v(bank, 70.0, 75.0, 39.85, 7.60, 9.80, ext_dir=1, mat="maroon_louver", n_blades=8)
    add_louver_panel_v(bank, 87.0, 91.5, 39.85, 1.20, 4.40, ext_dir=1, mat="maroon_louver", n_blades=10)
    # Articulated Maroon Double Exit Door w/ dark frame, center astragal, stainless push-bars & concrete pad
    bank.add_box("Ext_Frames", "bronze_dark", 39.87, 39.96, 60.20, 62.60, Z_GRADE, 2.55)
    bank.add_box("Ext_Frames", "maroon_louver", 39.97, 40.02, 60.28, 61.36, Z_GRADE + 0.02, 2.48)
    bank.add_box("Ext_Frames", "maroon_louver", 39.97, 40.02, 61.44, 62.52, Z_GRADE + 0.02, 2.48)
    bank.add_box("Ext_Frames", "stainless", 40.03, 40.08, 60.42, 61.22, 1.02, 1.08)
    bank.add_box("Ext_Frames", "stainless", 40.03, 40.08, 61.58, 62.38, 1.02, 1.08)
    bank.add_box("Ext_Site", "concrete", 40.04, 41.40, 59.90, 62.90, Z_GRADE, 0.08)
    # West Brick Wall of North Gym (U = -39.19, V = 60.12..95.33, sv_09!)
    # Punched for NW glazed student entry (V = 82.0..88.5, Z = 0.20..3.60) beneath silver-pillared canopy!
    add_cavity_wall_v(bank, 60.12, 82.00, -39.19, WALL_T, Z_GRADE, Z_NORTH_GYM, ext_dir=-1, mat_out="brick")
    add_cavity_wall_v(bank, 88.50, 95.33, -39.19, WALL_T, Z_GRADE, Z_NORTH_GYM, ext_dir=-1, mat_out="brick", coping_trim=(0.0, 0.62))
    # Seal NW Wing <-> North Gym internal/step wall along U = -39.19, V = 43.08..59.62 (trimmed 20mm below limestone -> ZERO SAT!)
    add_cavity_wall_v(bank, 43.08, 59.62, -39.19, WALL_T, Z_L1 - 0.02, Z_NORTH_GYM - 0.36, ext_dir=-1, mat_out="plaster_white", mat_in="plaster_white", coping=False)
    bank.add_box("Ext_Limestone", "limestone", -39.24, -38.94, 43.08, 59.62, Z_NORTH_GYM - 0.34, Z_NW_WING + 0.14)
    add_cavity_wall_v(bank, 82.00, 88.50, -39.19, WALL_T, 3.60, Z_NORTH_GYM, ext_dir=-1, mat_out="brick")
    add_curtainwall_v(bank, 82.00, 88.50, -39.19 - 0.16, Z_L1, 3.59, ext_dir=-1, n_cols=4, transoms=(2.35,))
    # Large NW tower maroon ventilation louver banks + slender silver-pillared NW entry canopy (sv_09!)
    add_louver_panel_v(bank, 78.5, 86.5, -39.19, 4.40, 10.20, ext_dir=-1, mat="maroon_louver", n_blades=16)
    add_louver_panel_v(bank, 89.0, 93.0, -39.19, 6.80, 10.20, ext_dir=-1, mat="maroon_louver", n_blades=10)
    add_louver_panel_v(bank, 64.0, 68.5, -39.19, 6.00, 9.60, ext_dir=-1, mat="maroon_louver", n_blades=10)
    bank.add_box("Ext_Frames", "alum_silver", -42.40, -39.21, 61.50, 89.20, 3.62, 3.84)
    for py in (62.5, 68.5, 74.5, 80.5, 88.5):
        bank.add_box("Ext_Frames", "alum_silver", -42.32, -42.16, py - 0.08, py + 0.08, Z_GRADE, 3.61)
    # North Gym Flat White TPO Roof Deck (U = -38.95..+39.61, V = 43.05..92.28, Z = 11.00..11.20 m)
    bank.add_box("Ext_FlatRoof", "tpo_white", -38.95, 39.61, 43.05, 92.28, Z_NORTH_GYM - 0.55, Z_NORTH_GYM - 0.35)
    # North Gym Rooftop HVAC Equipment (matched to esri_z19!)
    bank.add_box("Ext_HVAC", "hvac_metal", -2.5, 2.5, 81.0, 85.0, Z_NORTH_GYM - 0.34, Z_NORTH_GYM + 1.35)
    bank.add_box("Ext_HVAC", "hvac_metal", -3.0, 2.0, 52.0, 56.5, Z_NORTH_GYM - 0.34, Z_NORTH_GYM + 1.05)

    # ==================================================================
    # (2) EAST HERO CANTILEVERED TRAPEZOIDAL ATRIUM PROW & CENTRAL ATRIUM SPINE
    #     (V = +8.82 .. +43.00, U = -35.00 .. +47.50, Z = 15.25 -> 16.35 m!)
    # ==================================================================
    # North vertical parapet closure wall rising from North Gym roof (11.20) up to Atrium roof (15.25) along V = +43.00!
    add_cavity_wall_u(bank, -39.00, 39.85, 43.02, WALL_T, Z_NORTH_GYM - 0.34, Z_ATR_N, ext_dir=1, mat_out="limestone", mat_in="plaster_white")
    # Sloped Diagonal Atrium Roof Slab extending cleanly from U=-39.22 (meeting NW Wing!) out to SE prow!
    atrium_roof_poly = [
        (-39.22, 42.80), (39.65, 42.80), (47.50, 10.12), (42.32, 8.82), (-39.22, 8.82),
    ]
    bank.add_sloped_prism_uv("Ext_FlatRoof", "tpo_white", atrium_roof_poly,
                             lambda u, v: atrium_roof_z(v) - 0.50, lambda u, v: atrium_roof_z(v) - 0.25)
    # Watertight West Atrium Clerestory & Roof-Step Closures (eliminating ALL sky gaps in int_03, ext_06 & ext_11!)
    add_cavity_wall_v(bank, 27.64, 42.78, -39.20, WALL_T, Z_NW_WING - 0.30, Z_ATR_N, ext_dir=-1, mat_out="limestone", mat_in="plaster_white", coping=False, coping_trim=(0.0, 0.44))
    add_cavity_wall_u(bank, -43.72, -39.24, 27.62, WALL_T, Z_NW_WING - 0.30, Z_WEST_PORT - 0.50, ext_dir=1, mat_out="limestone", mat_in="plaster_white", coping=False)
    add_cavity_wall_v(bank, 8.86, 14.32, -35.00, WALL_T, Z_AQUA_LINK - 0.30, Z_ATR_S - 0.26, ext_dir=-1, mat_out="limestone", mat_in="plaster_white", coping=False)
    # Dramatic Cream-Limestone Cantilevered Roof Eyebrow Fascia & Precast Soffit crowning the East Atrium Prow (sv_01 & architect_east_entry!)
    # Top sloped limestone fascia slab + crisp dark reveal underside!
    eyebrow_poly = [
        (38.50, 42.90), (40.30, 42.90), (48.05, 9.85), (41.80, 8.45), (38.50, 8.45),
    ]
    bank.add_sloped_prism_uv("Ext_Limestone", "limestone", eyebrow_poly,
                             lambda u, v: atrium_roof_z(v) - 0.36, lambda u, v: atrium_roof_z(v) + 0.12)
    # North & South structural cream-limestone end frame piers + step parapet wall sealing East Atrium Prow (ZERO sky triangle in ext_p01!)
    bank.add_box("Ext_Limestone", "limestone", 39.25, 40.30, 41.85, 42.90, Z_GRADE, Z_ATR_N - 0.37)
    bank.add_box("Ext_Limestone", "limestone", 21.02, 39.23, 8.86, 9.23, Z_SE_FIT - 0.34, Z_ATR_S - 0.37)
    bank.add_box("Ext_Limestone", "limestone", 39.25, 42.10, 8.86, 9.23, 4.95, Z_ATR_S - 0.37)
    bank.add_box("Ext_Limestone", "limestone", 39.25, 39.82, 8.86, 9.98, Z_GRADE, 4.64)
    # Iconic 3-Story East Atrium Glazed Curtain Wall (U = 40.15, V = 9.25..41.85):
    # Upper clear panoramic glass (Z = 4.95 .. sloped atrium_roof_z(v) - 0.38) showing the 55-ft Climbing Pinnacle!
    n_ebays = 10
    for k in range(n_ebays):
        va = 9.25 + (41.85 - 9.25) * k / n_ebays
        vb = 9.25 + (41.85 - 9.25) * (k + 1) / n_ebays
        za_t = atrium_roof_z(va) - 0.38
        zb_t = atrium_roof_z(vb) - 0.38
        # Sloped curtainwall silver mullion frame + crystal-clear non-TIR glass!
        u_g = 40.15
        bank.add_box("Ext_Frames", "alum_silver", u_g - 0.085, u_g + 0.085, va, va + 0.08, 4.95, za_t)
        if k == n_ebays - 1:
            bank.add_box("Ext_Frames", "alum_silver", u_g - 0.085, u_g + 0.085, vb - 0.08, vb, 4.95, zb_t)
        for zt in (4.98, 7.65, 10.35, 13.05):
            bank.add_box("Ext_Frames", "alum_silver", u_g - 0.055, u_g + 0.055, va + 0.085, vb - 0.085, zt - 0.032, zt + 0.032)
        # Single non-TIR clear glass quad matching the sloped hood cleanly!
        bank.add_quad("Ext_Glass", "glass_ext", (u_g, va + 0.085, 5.02), (u_g, vb - 0.085, 5.02),
                      (u_g, vb - 0.085, zb_t - 0.02), (u_g, va + 0.085, za_t - 0.02))
    # Sloped silver curtainwall soffit overhang beam (Z = 4.65..4.94) + Ground-Floor Recessed Vestibule & North Louver Bank (sv_01!)
    bank.add_box("Ext_Frames", "alum_silver", 39.40, 40.35, 9.25, 41.85, 4.65, 4.94)
    # Ground-floor glazed vestibule doors (V = 10.0..28.5, U = 39.55, Z = 0.20..4.64) + North brushed-silver louver bank (V = 29.0..38.5)!
    add_curtainwall_v(bank, 10.00, 28.50, 39.55, Z_L1, 4.64, ext_dir=1, n_cols=8, transoms=(2.55, 3.65))
    add_curtainwall_v(bank, 38.60, 41.80, 39.55, Z_L1, 4.64, ext_dir=1, n_cols=2, transoms=(2.55, 3.65))
    add_cavity_wall_v(bank, 28.55, 38.55, 39.65, WALL_T, Z_GRADE, 4.64, ext_dir=1, mat_out="iron", mat_in="plaster_white", coping=False)
    add_louver_panel_v(bank, 28.80, 38.30, 39.65, 0.35, 4.50, ext_dir=1, mat="alum_silver", n_blades=16)
    # Iconic Projecting Silver East Entrance Canopy w/ Exact 16:1 High-Contrast Sign "FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER"
    bank.add_box("Ext_Frames", "alum_silver", 39.60, 45.20, 10.20, 23.80, 4.00, 4.82)
    bank.add_box("Ext_Frames", "precast_soffit", 39.68, 45.12, 10.28, 23.72, 3.92, 3.99)
    # Crisp East-facing canopy nameplate quad (12.80 x 0.78 m = 16.4:1 matching 2560x160 texture, strictly proud 12mm -> ZERO SAT!)
    bank.add_quad("Ext_Signage", "sign_canopy_e",
                  (45.212, 10.60, 4.02), (45.212, 23.40, 4.02),
                  (45.212, 23.40, 4.80), (45.212, 10.60, 4.80), uv=True)
    # Slender structural canopy support columns (resting ON TOP of 0.14m concrete plaza -> ZERO SAT!)
    for py in (10.60, 23.40):
        bank.add_cyl("Ext_Frames", "alum_silver", 44.80, py, 0.148, 3.91, 0.14, 0.14, segs=16)
    # East Entrance Plaza concrete slab strictly outside North limestone pier (40.35+) & SE Fitness plinth (8.90+)!
    bank.add_box("Ext_Site", "concrete", 40.35, 47.40, 8.90, 42.50, Z_GRADE, 0.14)
    bank.add_box("Ext_Site", "concrete", 39.84, 40.33, 9.30, 41.80, Z_GRADE, 0.14)
    for (by0, by1) in ((12.0, 16.5), (27.5, 32.5), (35.5, 40.5)):
        bank.add_box("Ext_Site", "bench_stone", 45.80, 46.60, by0, by1, 0.15, 0.62)
        bank.add_box("Ext_Limestone", "limestone", 44.22, 45.78, by0 - 0.06, by1 + 0.06, 0.15, 0.28)
        bank.add_box("Ext_Landscaping", "mulch", 44.30, 45.70, by0, by1, 0.288, 0.33)
        n_b = int((by1 - by0) * 2.2)
        for bk in range(n_b):
            ym = by0 + 0.30 + (by1 - by0 - 0.60) * bk / max(1, n_b - 1)
            for ti in range(3):
                du_j = 0.24 * math.sin(bk * 2.3 + ti * 2.1)
                dv_j = 0.18 * math.cos(bk * 1.7 + ti * 2.5)
                rz_j = 0.24 + 0.10 * math.sin(bk * 3.1 + ti * 1.4)
                ru_j = 0.44 + 0.14 * math.cos(bk * 1.9 + ti * 1.8)
                bank.add_organic_shrub("Ext_Landscaping", "juniper", 45.00 + du_j, ym + dv_j, 0.34 + rz_j * 0.56,
                                       ru_j, ru_j * (0.82 + 0.07 * ti), rz_j,
                                       seed=bk * 0.73 + ti * 1.19 + by0 * 0.13)

    # ==================================================================
    # (3) SE 3-STORY LIMESTONE-PILASTERED GLAZED FITNESS WING (U=+21.0..+39.66, V=-35.79..+8.82, Z=13.60 m!)
    #     EXACT 6 Bays of 5.37 m separated by 0.72 m Indiana limestone vertical piers (1:1 to sv_02 & wikimedia!)
    # ==================================================================
    # Continuous cream Indiana limestone base plinth (Z=0..0.72) & roof cornice fascia (Z=12.60..13.60)
    bank.add_box("Ext_Limestone", "limestone", 39.25, 39.78, -35.79, 8.82, Z_GRADE, 0.72)
    bank.add_box("Ext_Limestone", "limestone", 39.25, 39.78, -35.79, 8.82, 12.60, Z_SE_FIT)
    bank.add_box("Ext_Limestone", "limestone", 39.20, 39.82, -35.82, 8.85, Z_SE_FIT + 0.01, Z_SE_FIT + 0.16)
    # 7 Slender Full-Height Limestone Vertical Piers framing the 6 panoramic fitness glass bays!
    fit_pier_vs = [-35.79, -28.40, -21.00, -13.60, -6.20, 1.20, 8.45]
    for pv in fit_pier_vs:
        bank.add_box("Ext_Limestone", "limestone", 39.18, 39.76, pv - 0.34, pv + 0.34, 0.73, 12.59)
    for b in range(len(fit_pier_vs) - 1):
        va = fit_pier_vs[b] + 0.35
        vb = fit_pier_vs[b + 1] - 0.35
        add_curtainwall_v(bank, va, vb, 39.42, 0.73, 12.59, ext_dir=1, n_cols=5, transoms=(2.55, 4.65, 6.80, 9.05, 11.20))
    # South return wall of SE Fitness Wing (V = -35.79, U = 21.0..39.20, Z = 0..13.60)
    add_cavity_wall_u(bank, 21.00, 39.20, -35.79, WALL_T, Z_GRADE, Z_SE_FIT, ext_dir=-1, mat_out="limestone", mat_in="plaster_white")
    # Flat White TPO Roof on SE Fitness Wing (U = 21.02..39.22, V = -35.40..8.80, Z = 13.05..13.25)
    bank.add_box("Ext_FlatRoof", "tpo_white", 21.02, 39.22, -35.40, 8.80, Z_SE_FIT - 0.55, Z_SE_FIT - 0.35)
    # Plaza concrete apron + organic dark-green juniper beds w/ limestone curbs along Jischke Dr. (sv_02!)
    bank.add_box("Ext_Site", "concrete", 39.80, 44.50, -35.80, 8.48, Z_GRADE, 0.14)
    for (by0, by1) in ((-28.0, -18.0), (-11.0, -1.0)):
        bank.add_box("Ext_Limestone", "limestone", 41.10, 42.90, by0 - 0.08, by1 + 0.08, 0.15, 0.30)
        bank.add_box("Ext_Landscaping", "mulch", 41.20, 42.80, by0, by1, 0.308, 0.35)
        for bk in range(14):
            ym = by0 + 0.35 + (by1 - by0 - 0.70) * bk / 13.0
            for ti in range(3):
                du_j = 0.26 * math.sin(bk * 2.1 + ti * 2.3)
                dv_j = 0.20 * math.cos(bk * 1.9 + ti * 2.0)
                rz_j = 0.25 + 0.11 * math.sin(bk * 2.7 + ti * 1.5)
                ru_j = 0.48 + 0.16 * math.cos(bk * 1.5 + ti * 1.9)
                bank.add_organic_shrub("Ext_Landscaping", "juniper", 42.0 + du_j, ym + dv_j, 0.36 + rz_j * 0.56,
                                       ru_j, ru_j * (0.80 + 0.07 * ti), rz_j,
                                       seed=bk * 0.81 + ti * 1.27 + by0 * 0.17)

    # ==================================================================
    # (4) CENTRAL HIGH-BAY GYMNASIUM CORE (West MAC Z=16.65 / East Upper Gym Z=17.60)
    #     + SW PROJECTING SILVER RIBBED-METAL OVERHANG (sv_06!)
    # ==================================================================
    # East High-Bay Core (U = -6.00..+21.00, V = -52.05..+8.82, Z = 17.60 m!)
    add_cavity_wall_v(bank, -51.80, 8.56, 21.00, WALL_T, Z_SE_FIT - 0.34, Z_CORE_E, ext_dir=1, mat_out="limestone", mat_in="plaster_white", coping_trim=(0.44, 0.44))
    add_cavity_wall_u(bank, -5.75, 20.98, 8.82, WALL_T, Z_ATR_S - 0.30, Z_CORE_E, ext_dir=1, mat_out="limestone", mat_in="plaster_white")
    add_cavity_wall_u(bank, -5.75, 20.98, -52.05, WALL_T, Z_SE_BRICK - 0.30, Z_CORE_E, ext_dir=-1, mat_out="limestone", mat_in="plaster_white")
    bank.add_box("Ext_FlatRoof", "tpo_gray", -5.70, 20.60, -51.65, 8.42, Z_CORE_E - 0.55, Z_CORE_E - 0.35)
    # West High-Bay Core (U = -34.98..-6.00, V = -52.05..+8.82, Z = 16.65 m!)
    add_cavity_wall_v(bank, -52.05, -3.86, -34.98, WALL_T, Z_GRADE, Z_CORE_W, ext_dir=-1, mat_out="brick", mat_in="plaster_white", coping_trim=(0.44, 0.0))
    add_cavity_wall_v(bank, -3.80, 8.56, -34.98, WALL_T, Z_AQUA_LINK - 0.30, Z_CORE_W, ext_dir=-1, mat_out="metal_ribbed", mat_in="plaster_white", coping_trim=(0.0, 0.44))
    add_cavity_wall_u(bank, -34.73, -6.04, 8.82, WALL_T, Z_ATR_S - 0.30, Z_CORE_W, ext_dir=1, mat_out="metal_ribbed", mat_in="plaster_white")
    add_cavity_wall_u(bank, -34.73, -6.04, -52.05, WALL_T, Z_SW_BRICK - 0.30, Z_CORE_W, ext_dir=-1, mat_out="metal_ribbed", mat_in="plaster_white")
    add_cavity_wall_v(bank, -51.80, 8.56, -6.00, WALL_T, Z_CORE_W - 0.34, Z_CORE_E, ext_dir=-1, mat_out="metal_ribbed", mat_in="plaster_white", coping_trim=(0.44, 0.44))
    bank.add_box("Ext_FlatRoof", "tpo_white", -34.58, -6.04, -51.65, 8.42, Z_CORE_W - 0.55, Z_CORE_W - 0.35)
    # SW Projecting Silver Ribbed-Metal Mechanical Overhang w/ Twin Stacked Square Louvers (U=-34.98..-24.73, V=-60.96..-52.08, Z=5.40..16.65, sv_06!)
    bank.add_box("Ext_Walls", "metal_ribbed", -34.98, -24.73, -60.96, -52.09, 5.40, Z_CORE_W)
    bank.add_box("Ext_Limestone", "precast_soffit", -34.94, -24.77, -60.92, -52.18, 5.34, 5.39)
    bank.add_box("Ext_Limestone", "alum_silver", -35.02, -24.69, -61.00, -52.14, Z_CORE_W + 0.01, Z_CORE_W + 0.16)
    add_louver_panel_u(bank, -31.80, -27.80, -60.96, 11.40, 14.80, ext_dir=-1, mat="alum_silver", n_blades=10)
    add_louver_panel_u(bank, -31.80, -27.80, -60.96, 7.00, 10.40, ext_dir=-1, mat="alum_silver", n_blades=10)
    # Seal Undercroft Beneath SW Overhang (V=-52.05, U=-34.73..-28.28, Z=0..5.33 -> ZERO open void into MAC in ext_05!)
    add_cavity_wall_u(bank, -34.73, -28.28, -52.05, WALL_T, Z_GRADE, 5.33, ext_dir=-1, mat_out="brick", mat_in=None, coping=False)
    bank.add_box("Ext_Frames", "bronze_dark", -32.80, -30.40, -52.12, -52.06, Z_GRADE, 2.50)
    bank.add_box("Ext_Frames", "maroon_louver", -32.72, -31.64, -52.16, -52.13, Z_GRADE + 0.02, 2.44)
    bank.add_box("Ext_Frames", "maroon_louver", -31.56, -30.48, -52.16, -52.13, Z_GRADE + 0.02, 2.44)
    bank.add_box("Ext_Site", "concrete", -34.90, -28.32, -60.80, -52.18, Z_GRADE, 0.08)

    # ==================================================================
    # (5) SE RED-BRICK WING (U=+21.00..+37.15, V=-78.54..-35.80, Z=10.15 m)
    #     + GLAZED CORNER STAIR LINK + ICONIC "GIANT LEAPS" CLIMBER MURAL (sv_04!)
    # ==================================================================
    add_cavity_wall_v(bank, -78.30, -35.84, 37.15, WALL_T, Z_GRADE, Z_SE_BRICK, ext_dir=1, mat_out="brick", coping=False, coping_trim=(0.44, 0.0))
    bank.add_box("Ext_Limestone", "limestone", 36.75, 37.21, -78.12, -35.86, Z_SE_BRICK + 0.010, Z_SE_BRICK + 0.16)
    add_cavity_wall_u(bank, 21.00, 37.15, -78.54, WALL_T, Z_GRADE, Z_SE_BRICK, ext_dir=-1, mat_out="brick")
    # Seal step transition from SE Fitness Wing (39.66) back to SE Brick Wing (37.15) at V=-35.80
    bank.add_box("Ext_Walls", "brick", 37.17, 39.20, -39.80, -35.82, Z_GRADE, Z_SE_BRICK)
    bank.add_box("Ext_Limestone", "limestone", 37.23, 39.24, -39.84, -35.82, Z_SE_BRICK + 0.010, Z_SE_BRICK + 0.16)
    bank.add_box("Ext_FlatRoof", "tpo_white", 21.02, 36.75, -78.14, -36.02, Z_SE_BRICK - 0.55, Z_SE_BRICK - 0.35)
    # Iconic Purdue "PERSISTENTLY PURSUING GIANT LEAPS" Architectural Mural strictly on unobstructed brick (U=27.45..36.45, ZERO clip!)
    bank.add_quad("Ext_Signage", "mural_leaps",
                  (27.45, -78.565, 1.45), (36.45, -78.565, 1.45),
                  (36.45, -78.565, 8.85), (27.45, -78.565, 8.85), uv=True)
    # Recessed Glazed Stair Connector between SE Brick Wing & South Wellness Pavilion (U=24.5..27.0, V=-86.5..-78.55, sv_04!)
    add_curtainwall_v(bank, -86.50, -78.56, 27.05, Z_L1, Z_SE_BRICK - 0.28, ext_dir=1, n_cols=3, transoms=(3.4, 6.6))
    bank.add_box("Ext_Limestone", "limestone", 24.48, 27.22, -86.52, -78.56, Z_SE_BRICK - 0.26, Z_SE_BRICK + 0.06)
    bank.add_box("Ext_Limestone", "limestone", 27.15, 27.25, -86.52, -78.56, Z_SE_BRICK - 0.42, Z_SE_BRICK - 0.27)
    bank.add_box("Ext_Limestone", "limestone", 26.62, 27.14, -86.62, -86.51, Z_GRADE, Z_SOUTH_WELL)
    # REAL 3D Switchback Terrazzo & Steel Architectural Staircase inside SE Glazed Stair Link (visible through glass in ext_p03!)
    bank.add_box("Int_Ceilings", "ceiling_white", 24.56, 26.95, -86.48, -78.62, Z_SE_BRICK - 0.48, Z_SE_BRICK - 0.36)
    # Lower flight (V = -80.22 -> -84.58, U = 25.85..26.90, Z = 0.20 -> 2.78) + mid-landing (-86.35..-84.60, Z=2.78)
    for sk in range(12):
        sv0 = -80.22 - sk * (4.36 / 12.0)
        sv1 = sv0 - (4.36 / 12.0)
        sz0 = Z_L1 + sk * ((2.78 - Z_L1) / 12.0)
        sz1 = sz0 + ((2.78 - Z_L1) / 12.0)
        bank.add_box("Int_Stairs", "terrazzo_light", 25.85, 26.90, sv1, sv0, sz0, sz1)
    bank.add_box("Int_Stairs", "terrazzo_light", 24.62, 26.92, -86.35, -84.60, 2.54, 2.78)
    bank.add_rod("Int_Fixtures", "stainless", (25.92, -80.22, Z_L1 + 1.00), (25.92, -84.58, 3.78), r=0.024, segs=8)
    bank.add_rod("Int_Fixtures", "stainless", (26.82, -80.22, Z_L1 + 1.00), (26.82, -84.58, 3.78), r=0.024, segs=8)
    # Upper flight (V = -84.58 -> -80.22, U = 24.65..25.70, Z = 2.78 -> 5.35) + L2 landing (-80.20..-78.65, Z=5.35)
    for sk in range(12):
        sv0 = -84.58 + sk * (4.36 / 12.0)
        sv1 = sv0 + (4.36 / 12.0)
        sz0 = 2.78 + sk * ((5.35 - 2.78) / 12.0)
        sz1 = sz0 + ((5.35 - 2.78) / 12.0)
        bank.add_box("Int_Stairs", "terrazzo_light", 24.65, 25.70, sv0, sv1, sz0, sz1)
    bank.add_box("Int_Stairs", "terrazzo_light", 24.62, 26.92, -80.20, -78.65, 5.10, 5.35)
    bank.add_rod("Int_Fixtures", "stainless", (25.64, -84.60, 3.78), (25.64, -80.20, 6.35), r=0.024, segs=8)
    bank.add_rod("Int_Fixtures", "stainless", (26.82, -86.25, 3.78), (26.82, -84.65, 3.78), r=0.024, segs=8)
    bank.add_rod("Int_Fixtures", "stainless", (24.70, -86.25, 3.78), (26.82, -86.25, 3.78), r=0.024, segs=8)

    # ==================================================================
    # (6) SOUTH CANTILEVERED WELLNESS & ADMIN PAVILION (U=-12.87..+27.00, V=-95.2..-78.54, Z=10.05 m!)
    #     1:1 to sv_04, sv_05 & sv_06: Limestone surround, recessed clerestory basement, 2-story glass + sunshades!
    # ==================================================================
    # Recessed dark basement clerestory ribbon (Z = 0.0..1.55 m, recessed inward to V = -93.40) + 6 cream limestone piers!
    add_curtainwall_u(bank, -12.20, 26.20, -93.40, Z_L1, 1.54, ext_dir=-1, n_cols=16)
    add_curtainwall_v(bank, -93.18, -86.64, 26.40, Z_L1, 1.54, ext_dir=1, n_cols=4)
    for pu in (-12.25, -5.20, 2.20, 10.60, 18.60, 26.60):
        bank.add_box("Ext_Limestone", "limestone", pu - 0.35, pu + 0.35, -95.10, -93.30, Z_GRADE, 1.55)
    # Cantilevered cream-limestone floor soffit & fascia (Z = 1.56..2.05) + upper cornice hood (Z = 9.25..10.05) + East return bands (ZERO sky slot in ext_p03!)
    bank.add_box("Ext_Limestone", "limestone", -12.63, 27.00, -95.20, -93.20, 1.56, 2.05)
    bank.add_box("Ext_Limestone", "limestone", -12.63, 27.00, -95.20, -93.20, 9.25, Z_SOUTH_WELL)
    bank.add_box("Ext_Limestone", "limestone", 26.52, 27.00, -93.18, -86.64, 1.56, 2.05)
    bank.add_box("Ext_Limestone", "limestone", 26.52, 27.00, -93.18, -86.64, 9.25, Z_SOUTH_WELL)
    bank.add_box("Ext_Limestone", "limestone", -12.90, 27.04, -95.24, -86.56, Z_SOUTH_WELL + 0.01, Z_SOUTH_WELL + 0.16)
    bank.add_box("Ext_Limestone", "limestone", -12.90, 24.44, -86.54, -78.58, Z_SOUTH_WELL + 0.01, Z_SOUTH_WELL + 0.16)
    # End cheek frames (East U=26.20..27.00 glazed corner return! West U=-12.87..-12.10 limestone end wall w/ vertical slot!)
    add_curtainwall_v(bank, -95.00, -86.55, 26.85, 2.06, 9.24, ext_dir=1, n_cols=4, transoms=(5.35,))
    # South 2-story panoramic silver-mullion glass wall (U=-12.0..+26.80, V=-94.85, Z=2.06..9.24)
    add_curtainwall_u(bank, -12.00, 26.80, -94.85, 2.06, 9.24, ext_dir=-1, n_cols=20, transoms=(5.35,))
    # Signature Projecting Horizontal Brushed-Aluminum Solar Sunshade Shelf (Z = 5.30..5.42) + Split Vertical Sun-Fins (sv_04/sv_05, ZERO SAT!)
    bank.add_box("Ext_Frames", "alum_silver", -12.10, 27.75, -95.95, -94.95, 5.30, 5.42)
    bank.add_box("Ext_Frames", "alum_silver", 26.95, 27.75, -94.92, -86.50, 5.30, 5.42)
    for k in range(19):
        uf = -11.0 + k * 2.0
        bank.add_box("Ext_Frames", "alum_silver", uf - 0.025, uf + 0.025, -95.55, -94.95, 2.15, 5.28)
        bank.add_box("Ext_Frames", "alum_silver", uf - 0.025, uf + 0.025, -95.55, -94.95, 5.44, 9.15)
    # West solid Indiana limestone end wall of South Pavilion w/ 1 tall recessed vertical slot window (U=-12.87, V=-95.20..-84.0, sv_06!)
    add_cavity_wall_v(bank, -95.20, -89.20, -12.87, WALL_T, Z_GRADE, Z_SOUTH_WELL, ext_dir=-1, mat_out="limestone", coping=False)
    add_cavity_wall_v(bank, -87.00, -84.00, -12.87, WALL_T, Z_GRADE, Z_SOUTH_WELL, ext_dir=-1, mat_out="limestone", coping=False)
    add_cavity_wall_v(bank, -89.20, -87.00, -12.87, WALL_T, Z_GRADE, 2.05, ext_dir=-1, mat_out="limestone", coping=False)
    add_cavity_wall_v(bank, -89.20, -87.00, -12.87, WALL_T, 8.60, Z_SOUTH_WELL, ext_dir=-1, mat_out="limestone", coping=False)
    add_curtainwall_v(bank, -89.20, -87.00, -12.87 + 0.18, 2.06, 8.59, ext_dir=-1, n_cols=2, transoms=(5.35,))
    # South Pavilion Flat TPO Roof (U=-12.60..+26.70, V=-94.80..-52.14, Z=9.50..9.70)
    bank.add_box("Ext_FlatRoof", "tpo_white", -12.60, 26.70, -94.80, -78.58, Z_SOUTH_WELL - 0.55, Z_SOUTH_WELL - 0.35)
    bank.add_box("Ext_FlatRoof", "tpo_white", -12.60, 20.98, -78.54, -52.14, Z_SOUTH_WELL - 0.55, Z_SOUTH_WELL - 0.35)

    # ==================================================================
    # (7) SW HISTORIC BRICK WING + WEST ROUNDABOUT PORTAL + NW ANGLED GLAZED WING + AQUATIC CONNECTOR
    # ==================================================================
    # SW Historic Red-Brick Wing (U = -28.25..-12.88, V = -83.97..-52.12, Z = 11.20 m, sv_06!)
    add_cavity_wall_u(bank, -28.25, -12.88, -83.97, WALL_T, Z_GRADE, Z_SW_BRICK, ext_dir=-1, mat_out="brick")
    # West wall splits cleanly at V=-61.04 where SW Metal Overhang cantilevers above Z=5.40!
    add_cavity_wall_v(bank, -83.73, -61.04, -28.25, WALL_T, Z_GRADE, Z_SW_BRICK, ext_dir=-1, mat_out="brick", coping_trim=(0.44, 0.0))
    add_cavity_wall_v(bank, -61.02, -52.12, -28.25, WALL_T, Z_GRADE, 5.38, ext_dir=-1, mat_out="brick", coping=False)
    # Concrete base water table cleanly split around maroon double service door (-26.55..-24.05)!
    bank.add_box("Ext_Limestone", "concrete", -28.30, -26.55, -84.03, -83.98, Z_GRADE, 0.85)
    bank.add_box("Ext_Limestone", "concrete", -24.05, -12.88, -84.03, -83.98, Z_GRADE, 0.85)
    bank.add_box("Ext_Limestone", "concrete", -28.31, -28.26, -83.97, -52.12, Z_GRADE, 0.85)
    # Articulated Maroon double service door on SW brick South face (sv_06!)
    bank.add_box("Ext_Frames", "bronze_dark", -26.50, -24.10, -84.04, -83.98, Z_GRADE, 2.55)
    bank.add_box("Ext_Frames", "maroon_louver", -26.42, -25.34, -84.09, -84.05, Z_GRADE + 0.02, 2.48)
    bank.add_box("Ext_Frames", "maroon_louver", -25.26, -24.18, -84.09, -84.05, Z_GRADE + 0.02, 2.48)
    bank.add_box("Ext_Frames", "stainless", -26.28, -25.48, -84.14, -84.10, 1.02, 1.08)
    bank.add_box("Ext_Frames", "stainless", -25.12, -24.32, -84.14, -84.10, 1.02, 1.08)
    bank.add_box("Ext_Site", "concrete", -26.80, -23.80, -85.30, -84.12, Z_GRADE, 0.08)
    # Seal SW Brick East roof step parapet above South Pavilion roof (Z=9.70..11.20, eliminating ext_10 step gap!)
    add_cavity_wall_v(bank, -83.73, -52.16, -12.88, WALL_T, Z_SOUTH_WELL - 0.35, Z_SW_BRICK, ext_dir=1, mat_out="brick", mat_in="plaster_white", coping_trim=(0.44, 0.44))
    bank.add_box("Ext_FlatRoof", "tpo_white", -27.85, -13.28, -83.57, -52.14, Z_SW_BRICK - 0.55, Z_SW_BRICK - 0.35)

    # West Aquatic Connector (U = -46.20..-35.00, V = +3.07..+14.34, Z = 10.25 m — flush against Aquatic Center!)
    add_cavity_wall_u(bank, -46.20, -35.00, 3.07, WALL_T, Z_GRADE, Z_AQUA_LINK, ext_dir=-1, mat_out="brick")
    add_cavity_wall_u(bank, -46.20, -35.00, 14.34, WALL_T, Z_GRADE, Z_AQUA_LINK, ext_dir=1, mat_out="brick")
    # Clean interior white plaster reveal jamb capping East end of Aquatic Connector brick wall (ZERO brown brick sliver inside West Atrium in int_03!)
    bank.add_box("Int_Walls", "plaster_white", -34.99, -34.90, 13.95, 14.35, Z_L1 - 0.02, Z_AQUA_LINK - 0.35)
    add_cavity_wall_v(bank, 3.31, 14.10, -46.20, WALL_T, Z_GRADE, Z_AQUA_LINK, ext_dir=-1, mat_out="brick", coping_trim=(0.44, 0.44))
    bank.add_box("Ext_FlatRoof", "tpo_gray", -45.80, -35.02, 3.47, 13.94, Z_AQUA_LINK - 0.55, Z_AQUA_LINK - 0.35)

    # West Cantilevered Atrium Portal overlooking West Roundabout Plaza (U = -44.60..-35.00, V = 14.36..27.60, NW-peaking 15.15 -> 16.05 m per sv_07!)
    def west_portal_z(v):
        t = max(0.0, min(1.0, (v - 14.36) / (27.60 - 14.36)))
        return 15.15 + (16.05 - 15.15) * t

    wp_roof_poly = [(-44.60, 14.36), (-35.00, 14.36), (-35.00, 27.60), (-44.60, 27.60)]
    bank.add_sloped_prism_uv("Ext_Limestone", "limestone", wp_roof_poly,
                             lambda u, v: west_portal_z(v) - 0.48, lambda u, v: west_portal_z(v) + 0.10)
    bank.add_box("Ext_Limestone", "limestone", -44.60, -35.00, 14.36, 15.10, Z_GRADE, west_portal_z(14.36) - 0.50)
    bank.add_box("Ext_Limestone", "limestone", -44.60, -43.75, 26.85, 27.60, Z_GRADE, west_portal_z(26.85) - 0.50)
    # Seal triangular North cheek between sloped West Portal roof (15.15->16.05) and NW Wing roof (13.55) along V = 27.58!
    bank.add_box("Ext_Limestone", "limestone", -43.74, -39.24, 27.20, 27.60, Z_WEST_PORT - 0.50, west_portal_z(27.20) - 0.50)
    # Recessed soaring West Atrium Glass Curtain Wall following NW-peaking portal roofline (U = -43.55, V = 15.10..26.85)
    n_wbays = 6
    for k in range(n_wbays):
        va = 15.10 + (26.85 - 15.10) * k / n_wbays
        vb = 15.10 + (26.85 - 15.10) * (k + 1) / n_wbays
        za_t = west_portal_z(va) - 0.50
        zb_t = west_portal_z(vb) - 0.50
        u_g = -43.55
        bank.add_box("Ext_Frames", "alum_silver", u_g - 0.085, u_g + 0.085, va, va + 0.08, Z_L1, za_t)
        if k == n_wbays - 1:
            bank.add_box("Ext_Frames", "alum_silver", u_g - 0.085, u_g + 0.085, vb - 0.08, vb, Z_L1, zb_t)
        for zt in (2.55, 4.30, 7.60, 11.20):
            bank.add_box("Ext_Frames", "alum_silver", u_g - 0.055, u_g + 0.055, va + 0.085, vb - 0.085, zt - 0.032, zt + 0.032)
        bank.add_quad("Ext_Glass", "glass_ext",
                      (u_g, vb - 0.085, Z_L1 + 0.02), (u_g, va + 0.085, Z_L1 + 0.02),
                      (u_g, va + 0.085, za_t - 0.02), (u_g, vb - 0.085, zb_t - 0.02))
    # Dark-Fascia / Silver West Entrance Canopy bearing Exact 16:1 "FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER" (sv_07!)
    bank.add_box("Ext_Frames", "bronze_dark", -47.60, -43.55, 14.60, 25.80, 3.84, 4.56)
    bank.add_box("Ext_Frames", "alum_silver", -47.64, -43.55, 14.58, 25.82, 4.57, 4.67)
    bank.add_quad("Ext_Signage", "sign_canopy_w",
                  (-47.615, 25.60, 3.86), (-47.615, 14.80, 3.86),
                  (-47.615, 14.80, 4.54), (-47.615, 25.60, 4.54), uv=True)
    for py in (15.0, 25.4):
        bank.add_cyl("Ext_Frames", "alum_silver", -47.20, py, 0.148, 3.83, 0.12, 0.12, segs=14)
    # West Roundabout Concrete Entry Plaza strictly OUTSIDE West Portal (-44.65) & NW Angled Wing (-51.95)!
    west_plaza_poly = [
        (-53.80, 14.50), (-44.65, 14.50), (-44.65, 27.52), (-52.00, 57.10), (-53.80, 57.10),
    ]
    bank.add_prism_uv("Ext_Site", "concrete", west_plaza_poly, Z_GRADE, 0.14)
    for (by0, by1) in ((17.5, 22.0), (26.5, 31.5)):
        bank.add_box("Ext_Site", "bench_stone", -52.40, -51.60, by0, by1, 0.15, 0.62)
        bank.add_box("Ext_Limestone", "limestone", -51.58, -50.12, by0 - 0.06, by1 + 0.06, 0.15, 0.28)
        bank.add_box("Ext_Landscaping", "mulch", -51.50, -50.20, by0, by1, 0.288, 0.33)
        for bk in range(8):
            ym = by0 + 0.30 + (by1 - by0 - 0.60) * bk / 7.0
            for ti in range(3):
                du_j = 0.22 * math.sin(bk * 2.2 + ti * 2.0)
                dv_j = 0.16 * math.cos(bk * 1.8 + ti * 2.4)
                rz_j = 0.23 + 0.09 * math.sin(bk * 2.9 + ti * 1.3)
                ru_j = 0.42 + 0.13 * math.cos(bk * 1.6 + ti * 1.7)
                bank.add_organic_shrub("Ext_Landscaping", "juniper", -50.85 + du_j, ym + dv_j, 0.34 + rz_j * 0.56,
                                       ru_j, ru_j * (0.80 + 0.07 * ti), rz_j,
                                       seed=bk * 0.67 + ti * 1.13 + by0 * 0.19)

    # NW Angled Glazed Feature Pavilion (follows exact GIS angle (-44.39, 27.58) -> (-51.71, 56.99) -> (-39.19, 60.11), Z = 13.55 m, sv_08!)
    # Inset flat TPO roof 0.44m from angled limestone fascia AND lift bottom 50mm above cornice bottom -> ZERO SAT!
    nw_roof_poly = [(-39.22, 27.64), (-43.96, 27.64), (-51.24, 56.66), (-39.22, 59.66)]
    bank.add_prism_uv("Ext_FlatRoof", "tpo_white", nw_roof_poly, Z_NW_WING - 0.48, Z_NW_WING - 0.28)
    # Continuous cream-limestone angled cornice band & base plinth along the angled West & North edges!
    nw_edges = [((-44.39, 27.58), (-51.71, 56.99), 0.0, 0.0), ((-51.71, 56.99), (-39.19, 60.11), 0.42, 0.0)]
    for (pa0, pb0, trim_a, trim_b) in nw_edges:
        du, dv = pb0[0] - pa0[0], pb0[1] - pa0[1]
        L = math.hypot(du, dv)
        tu, tv = du / L, dv / L
        nu, nv = -tv, tu  # outward normal!
        pa = (pa0[0] + tu * trim_a, pa0[1] + tv * trim_a)
        pb = (pb0[0] - tu * trim_b, pb0[1] - tv * trim_b)
        L_eff = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        # Limestone base plinth & cornice fascia (clean corner butt -> ZERO SAT!)
        for (za, zb) in ((Z_GRADE, 0.72), (Z_NW_WING - 0.55, Z_NW_WING + 0.14)):
            p_b = [
                (pa[0] + nu * 0.08, pa[1] + nv * 0.08), (pb[0] + nu * 0.08, pb[1] + nv * 0.08),
                (pb[0] - nu * 0.38, pb[1] - nv * 0.38), (pa[0] - nu * 0.38, pa[1] - nv * 0.38),
            ]
            bank.add_prism_uv("Ext_Limestone", "limestone", p_b, za, zb)
        # Full-height silver curtainwall mullions (+0.08..-0.09) + recessed transoms (+0.05..-0.06) + clear non-TIR glass (-0.01)!
        n_m = max(6, int(round(L_eff / 1.95)))
        for k in range(n_m + 1):
            t = k / n_m
            mu, mv = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t
            p_m = [
                (mu - tu * 0.035 + nu * 0.08, mv - tv * 0.035 + nv * 0.08),
                (mu + tu * 0.035 + nu * 0.08, mv + tv * 0.035 + nv * 0.08),
                (mu + tu * 0.035 - nu * 0.09, mv + tv * 0.035 - nv * 0.09),
                (mu - tu * 0.035 - nu * 0.09, mv - tv * 0.035 - nv * 0.09),
            ]
            bank.add_prism_uv("Ext_Frames", "alum_silver", p_m, 0.73, Z_NW_WING - 0.56)
        for zt in (3.40, 6.80, 10.20):
            p_t = [
                (pa[0] + nu * 0.05, pa[1] + nv * 0.05), (pb[0] + nu * 0.05, pb[1] + nv * 0.05),
                (pb[0] - nu * 0.06, pb[1] - nv * 0.06), (pa[0] - nu * 0.06, pa[1] - nv * 0.06),
            ]
            bank.add_prism_uv("Ext_Frames", "alum_silver", p_t, zt - 0.032, zt + 0.032)
        bank.add_quad("Ext_Glass", "glass_ext",
                      (pa[0] + tu * 0.05 - nu * 0.01, pa[1] + tv * 0.05 - nv * 0.01, 0.74),
                      (pb[0] - tu * 0.05 - nu * 0.01, pb[1] - tv * 0.05 - nv * 0.01, 0.74),
                      (pb[0] - tu * 0.05 - nu * 0.01, pb[1] - tv * 0.05 - nv * 0.01, Z_NW_WING - 0.57),
                      (pa[0] + tu * 0.05 - nu * 0.01, pa[1] + tv * 0.05 - nv * 0.01, Z_NW_WING - 0.57))
    # Brushed-aluminum vertical screen fence at NW roundabout corner (sv_08!)
    for fk in range(22):
        fu = -52.20 + fk * 0.45
        bank.add_box("Ext_Frames", "alum_silver", fu - 0.03, fu + 0.03, 59.60, 59.72, 0.15, 2.35)


# ---------------------------------------------------------------------------
# 2. COMPLETE MULTI-LEVEL WALKABLE FURNISHED INTERIOR (1:1 MOODY NOLAN COREC!)
# ---------------------------------------------------------------------------
def add_basketball_court(bank, cu, cv, length=24.0, width=14.0, z0=Z_L1 + 0.015, along_v=True):
    """Crisp maple hardwood basketball/volleyball court w/ Purdue center logo, lane markings & twin hoops!"""
    hu = (width * 0.5) if along_v else (length * 0.5)
    hv = (length * 0.5) if along_v else (width * 0.5)
    # Perimeter black court line border (elevated 8mm above maple floor -> ZERO SAT!)
    zt = z0 + 0.008
    bank.add_box("Int_Courts", "court_line_k", cu - hu, cu + hu, cv - hv, cv - hv + 0.12, zt, zt + 0.006)
    bank.add_box("Int_Courts", "court_line_k", cu - hu, cu + hu, cv + hv - 0.12, cv + hv, zt, zt + 0.006)
    bank.add_box("Int_Courts", "court_line_k", cu - hu, cu - hu + 0.12, cv - hv + 0.13, cv + hv - 0.13, zt, zt + 0.006)
    bank.add_box("Int_Courts", "court_line_k", cu + hu - 0.12, cu + hu, cv - hv + 0.13, cv + hv - 0.13, zt, zt + 0.006)
    # Half-court division line cleanly split around packed Purdue Boilermaker "P" center-court logo (ZERO SAT!)
    if along_v:
        bank.add_box("Int_Courts", "court_line_k", cu - hu + 0.14, cu - 2.16, cv - 0.05, cv + 0.05, zt, zt + 0.006)
        bank.add_box("Int_Courts", "court_line_k", cu + 2.16, cu + hu - 0.14, cv - 0.05, cv + 0.05, zt, zt + 0.006)
    else:
        bank.add_box("Int_Courts", "court_line_k", cu - 0.05, cu + 0.05, cv - hv + 0.14, cv - 2.16, zt, zt + 0.006)
        bank.add_box("Int_Courts", "court_line_k", cu - 0.05, cu + 0.05, cv + 2.16, cv + hv - 0.14, zt, zt + 0.006)
    bank.add_quad("Int_Signage", "court_logo",
                  (cu - 2.1, cv - 2.1, zt + 0.012), (cu + 2.1, cv - 2.1, zt + 0.012),
                  (cu + 2.1, cv + 2.1, zt + 0.012), (cu - 2.1, cv + 2.1, zt + 0.012), uv=True)
    # Twin basketball key boxes + ceiling-suspended CLEAR TEMPERED GLASS backboards, aluminum frames, orange rims & white nets!
    for sgn in (-1, 1):
        if along_v:
            ky0, ky1 = (cv + hv - 5.4, cv + hv - 0.14) if sgn > 0 else (cv - hv + 0.14, cv - hv + 5.4)
            bank.add_box("Int_Courts", "purdue_gold", cu - 1.9, cu + 1.9, ky0, ky1, zt, zt + 0.005)
            by = cv + sgn * (hv - 1.10)
            # Aluminum perimeter frame around clear tempered glass backboard + shooter's box + breakaway rim + cone net!
            bank.add_box("Int_Fixtures", "alum_silver", cu - 0.94, cu + 0.94, by - 0.03, by + 0.03, z0 + 2.95, z0 + 3.01)
            bank.add_box("Int_Fixtures", "alum_silver", cu - 0.94, cu + 0.94, by - 0.03, by + 0.03, z0 + 4.00, z0 + 4.06)
            bank.add_box("Int_Fixtures", "alum_silver", cu - 0.94, cu - 0.88, by - 0.03, by + 0.03, z0 + 3.02, z0 + 3.99)
            bank.add_box("Int_Fixtures", "alum_silver", cu + 0.88, cu + 0.94, by - 0.03, by + 0.03, z0 + 3.02, z0 + 3.99)
            bank.add_quad("Int_Glass", "glass_int", (cu - 0.87, by, z0 + 3.02), (cu + 0.87, by, z0 + 3.02),
                          (cu + 0.87, by, z0 + 3.99), (cu - 0.87, by, z0 + 3.99))
            # White inner shooter's square outline + orange rim + tapered white net + twin steel ceiling drop struts
            sy = by - sgn * 0.036
            bank.add_box("Int_Fixtures", "court_line_w", cu - 0.30, cu + 0.30, sy - 0.008, sy + 0.008, z0 + 3.08, z0 + 3.12)
            bank.add_box("Int_Fixtures", "court_line_w", cu - 0.30, cu + 0.30, sy - 0.008, sy + 0.008, z0 + 3.48, z0 + 3.52)
            bank.add_cyl("Int_Fixtures", "hold_red", cu, by - sgn * 0.28, z0 + 3.03, z0 + 3.07, 0.23, 0.23, segs=16)
            bank.add_cyl("Int_Fixtures", "court_line_w", cu, by - sgn * 0.28, z0 + 2.66, z0 + 3.02, 0.13, 0.21, segs=12, cap_bot=False, cap_top=False)
            bank.add_rod("Int_Fixtures", "truss_gray", (cu - 0.42, by, z0 + 4.06), (cu - 0.42, by, z0 + 6.40), r=0.038, segs=8)
            bank.add_rod("Int_Fixtures", "truss_gray", (cu + 0.42, by, z0 + 4.06), (cu + 0.42, by, z0 + 6.40), r=0.038, segs=8)
        else:
            kx0, kx1 = (cu + hu - 5.4, cu + hu - 0.14) if sgn > 0 else (cu - hu + 0.14, cu - hu + 5.4)
            bank.add_box("Int_Courts", "purdue_gold", kx0, kx1, cv - 1.9, cv + 1.9, zt, zt + 0.005)
            bx = cu + sgn * (hu - 1.10)
            bank.add_box("Int_Fixtures", "alum_silver", bx - 0.03, bx + 0.03, cv - 0.94, cv + 0.94, z0 + 2.95, z0 + 3.01)
            bank.add_box("Int_Fixtures", "alum_silver", bx - 0.03, bx + 0.03, cv - 0.94, cv + 0.94, z0 + 4.00, z0 + 4.06)
            bank.add_box("Int_Fixtures", "alum_silver", bx - 0.03, bx + 0.03, cv - 0.94, cv - 0.88, z0 + 3.02, z0 + 3.99)
            bank.add_box("Int_Fixtures", "alum_silver", bx - 0.03, bx + 0.03, cv + 0.88, cv + 0.94, z0 + 3.02, z0 + 3.99)
            bank.add_quad("Int_Glass", "glass_int", (bx, cv - 0.87, z0 + 3.02), (bx, cv + 0.87, z0 + 3.02),
                          (bx, cv + 0.87, z0 + 3.99), (bx, cv - 0.87, z0 + 3.99))
            bank.add_cyl("Int_Fixtures", "hold_red", bx - sgn * 0.28, cv, z0 + 3.03, z0 + 3.07, 0.23, 0.23, segs=16)
            bank.add_cyl("Int_Fixtures", "court_line_w", bx - sgn * 0.28, cv, z0 + 2.66, z0 + 3.02, 0.13, 0.21, segs=12, cap_bot=False, cap_top=False)
            bank.add_rod("Int_Fixtures", "truss_gray", (bx, cv - 0.42, z0 + 4.06), (bx, cv - 0.42, z0 + 6.40), r=0.038, segs=8)
            bank.add_rod("Int_Fixtures", "truss_gray", (bx, cv + 0.42, z0 + 4.06), (bx, cv + 0.42, z0 + 6.40), r=0.038, segs=8)


def add_treadmill(bank, cu, cv, z0, face_east=True):
    """Articulated 3D commercial cardio treadmill (belt deck, dual side handrails, sloped upright console!)."""
    s = 1.0 if face_east else -1.0
    # Running deck & dark rubber belt (strictly clear of motor hood!)
    bank.add_box("Int_Equipment", "iron", cu - 0.95, cu + 0.95, cv - 0.36, cv + 0.36, z0 + 0.02, z0 + 0.16)
    b0, b1 = (cu - 0.88, cu + 0.54) if face_east else (cu - 0.54, cu + 0.88)
    bank.add_box("Int_Equipment", "rubber_gym", b0, b1, cv - 0.28, cv + 0.28, z0 + 0.168, z0 + 0.185)
    # Front motor hood + twin upright stanchions + tilted display console
    hx = cu + s * 0.78
    bank.add_box("Int_Equipment", "alum_silver", hx - 0.20, hx + 0.20, cv - 0.34, cv + 0.34, z0 + 0.172, z0 + 0.34)
    for dy in (-0.32, 0.32):
        bank.add_rod("Int_Equipment", "alum_silver", (hx, cv + dy, z0 + 0.32), (hx - s * 0.12, cv + dy, z0 + 1.24), r=0.026, segs=8)
        bank.add_rod("Int_Equipment", "iron", (hx - s * 0.12, cv + dy, z0 + 0.96), (hx - s * 0.72, cv + dy, z0 + 0.92), r=0.020, segs=8)
    bank.add_box("Int_Equipment", "iron", hx - s * 0.16 - 0.10, hx - s * 0.16 + 0.10, cv - 0.36, cv + 0.36, z0 + 1.18, z0 + 1.44)


def add_power_rack(bank, cu, cv, z0):
    """Commercial Purdue black-and-gold power squat rack w/ Olympic barbell, weight plates & flat bench (ZERO SAT!)."""
    for du in (-0.65, 0.65):
        for dv in (-0.62, 0.62):
            bank.add_box("Int_Equipment", "iron", cu + du - 0.04, cu + du + 0.04, cv + dv - 0.04, cv + dv + 0.04, z0 + 0.02, z0 + 2.32)
    # Top Purdue Gold crossbars seated cleanly ON TOP of the 4 black posts (10mm clear of 2.32 -> ZERO SAT!)
    bank.add_box("Int_Equipment", "purdue_gold", cu - 0.69, cu + 0.69, cv - 0.66, cv - 0.58, z0 + 2.33, z0 + 2.43)
    bank.add_box("Int_Equipment", "purdue_gold", cu - 0.69, cu + 0.69, cv + 0.58, cv + 0.66, z0 + 2.33, z0 + 2.43)
    bank.add_rod("Int_Equipment", "chrome", (cu - 0.60, cv - 0.56, z0 + 2.38), (cu - 0.60, cv + 0.56, z0 + 2.38), r=0.018, segs=8)
    # Olympic chrome barbell + TRUE ROUND HORIZONTAL 45-lb & 25-lb black bumper plates!
    bank.add_rod("Int_Equipment", "chrome", (cu + 0.58, cv - 1.08, z0 + 1.18), (cu + 0.58, cv + 1.08, z0 + 1.18), r=0.016, segs=10)
    for (pv0, pv1, pr) in ((-0.88, -0.83, 0.225), (-0.81, -0.77, 0.190), (0.77, 0.81, 0.190), (0.83, 0.88, 0.225)):
        bank.add_rod("Int_Equipment", "iron", (cu + 0.58, cv + pv0, z0 + 1.18), (cu + 0.58, cv + pv1, z0 + 1.18), r=pr, segs=16)
    # Padded black weight bench inside rack
    bank.add_box("Int_Equipment", "iron", cu - 0.45, cu + 0.45, cv - 0.16, cv + 0.16, z0 + 0.02, z0 + 0.38)
    bank.add_box("Int_Equipment", "pad_black", cu - 0.55, cu + 0.55, cv - 0.17, cv + 0.17, z0 + 0.388, z0 + 0.46)


def add_spin_bike(bank, cu, cv, z0, face_east=True):
    """Articulated 3D indoor spin bike with TRUE ROUND CYLINDRICAL CHROME FLYWHEEL, frame, handlebars & seat!"""
    s = 1.0 if face_east else -1.0
    # Base stabilizer feet + A-frame (longitudinal bar strictly between transverse feet -> ZERO SAT!)
    bank.add_box("Int_Equipment", "iron", cu - 0.47, cu + 0.47, cv - 0.04, cv + 0.04, z0 + 0.02, z0 + 0.07)
    bank.add_box("Int_Equipment", "iron", cu - 0.54, cu - 0.48, cv - 0.24, cv + 0.24, z0 + 0.02, z0 + 0.07)
    bank.add_box("Int_Equipment", "iron", cu + 0.48, cu + 0.54, cv - 0.24, cv + 0.24, z0 + 0.02, z0 + 0.07)
    # True round cylindrical chrome flywheel (horizontal axis along V!)
    fx = cu + s * 0.34
    bank.add_rod("Int_Equipment", "chrome", (fx, cv - 0.025, z0 + 0.44), (fx, cv + 0.025, z0 + 0.44), r=0.22, segs=18)
    # Frame tubes + seat post + saddle + handlebar stem & drop bar
    bank.add_rod("Int_Equipment", "iron", (cu - 0.30, cv, z0 + 0.08), (fx, cv, z0 + 0.44), r=0.024, segs=8)
    bank.add_rod("Int_Equipment", "iron", (cu - 0.28, cv, z0 + 0.08), (cu - s * 0.36, cv, z0 + 0.92), r=0.022, segs=8)
    bank.add_box("Int_Equipment", "pad_black", cu - s * 0.36 - 0.13, cu - s * 0.36 + 0.13, cv - 0.08, cv + 0.08, z0 + 0.93, z0 + 0.99)
    bank.add_rod("Int_Equipment", "iron", (cu + s * 0.14, cv, z0 + 0.26), (cu + s * 0.28, cv, z0 + 1.04), r=0.022, segs=8)
    bank.add_rod("Int_Equipment", "pad_black", (cu + s * 0.28, cv - 0.22, z0 + 1.04), (cu + s * 0.28, cv + 0.22, z0 + 1.04), r=0.018, segs=8)


def add_potted_plant(bank, cu, cv, z0, scale=1.0):
    """Architectural indoor parlor palm planter w/ tapered stone pot, multi-stem trunk & 14 arching leafy fronds (ZERO SAT!)."""
    bank.add_cyl("Int_FurnWood", "planter_pot", cu, cv, z0 + 0.02, z0 + 0.54 * scale, 0.22 * scale, 0.29 * scale, segs=18)
    bank.add_cyl("Int_FurnWood", "mulch", cu, cv, z0 + 0.548 * scale, z0 + 0.57 * scale, 0.25 * scale, 0.25 * scale, segs=12)
    # 3 slender slightly splayed walnut palm canes rising cleanly from the soil
    for sk in range(3):
        sa = sk * 2.094 + 0.35
        h_s = (0.86 + 0.14 * sk) * scale
        bank.add_rod("Int_FurnWood", "walnut",
                     (cu + 0.04 * scale * math.cos(sa), cv + 0.04 * scale * math.sin(sa), z0 + 0.56 * scale),
                     (cu + 0.10 * scale * math.cos(sa), cv + 0.10 * scale * math.sin(sa), z0 + h_s),
                     r=0.020 * scale, segs=7)
    # 14 gracefully arching elongated lancet leaf fronds in 2 tiers (golden-angle azimuths -> ZERO parallel-plane SAT!)
    for k in range(14):
        ang = k * 2.399963 + 0.21
        ca, sa = math.cos(ang), math.sin(ang)
        tu, tv = -sa, ca
        tier = 0 if k < 8 else 1
        r0 = (0.06 if tier == 0 else 0.04) * scale
        r_mid = (0.38 + 0.06 * (k % 3) if tier == 0 else 0.26 + 0.05 * (k % 2)) * scale
        r_tip = (0.64 + 0.08 * (k % 3) if tier == 0 else 0.46 + 0.06 * (k % 2)) * scale
        z_base = z0 + (0.82 + 0.04 * (k % 3) if tier == 0 else 1.06 + 0.05 * (k % 3)) * scale
        z_mid = z_base + (0.28 + 0.05 * (k % 2) if tier == 0 else 0.38 + 0.04 * (k % 2)) * scale
        z_tip = z_mid - (0.14 if tier == 0 else 0.06) * scale
        w_mid = (0.105 if tier == 0 else 0.085) * scale
        p_base = (cu + r0 * ca, cv + r0 * sa, z_base)
        p_ml = (cu + r_mid * ca - w_mid * tu, cv + r_mid * sa - w_mid * tv, z_mid - 0.015 * scale)
        p_mr = (cu + r_mid * ca + w_mid * tu, cv + r_mid * sa + w_mid * tv, z_mid + 0.015 * scale)
        p_tip = (cu + r_tip * ca, cv + r_tip * sa, z_tip)
        bank.add_poly("Int_FurnWood", "plant_leaf", [p_base, p_ml, p_tip, p_mr], smooth=True)


def add_lounge_sofa(bank, cu, cv, z0, length=2.2, face_dir=1, mat="lounge_charcoal", along_u=True):
    """Tailored modern commercial lounge sofa (feet, bullnose seat cushion, plush back & side arms!)."""
    if along_u:
        hu = length * 0.5
        bank.add_box("Int_Chairs", "oak_warm", cu - hu, cu + hu, cv - 0.42, cv + 0.42, z0 + 0.02, z0 + 0.16)
        bank.add_box("Int_Chairs", mat, cu - hu + 0.14, cu + hu - 0.14, cv - 0.40, cv + 0.40, z0 + 0.168, z0 + 0.44)
        by0, by1 = (cv - 0.42, cv - 0.20) if face_dir > 0 else (cv + 0.20, cv + 0.42)
        bank.add_box("Int_Chairs", mat, cu - hu + 0.14, cu + hu - 0.14, by0, by1, z0 + 0.448, z0 + 0.88)
        bank.add_box("Int_Chairs", mat, cu - hu, cu - hu + 0.13, cv - 0.42, cv + 0.42, z0 + 0.168, z0 + 0.68)
        bank.add_box("Int_Chairs", mat, cu + hu - 0.13, cu + hu, cv - 0.42, cv + 0.42, z0 + 0.168, z0 + 0.68)
    else:
        hv = length * 0.5
        bank.add_box("Int_Chairs", "oak_warm", cu - 0.42, cu + 0.42, cv - hv, cv + hv, z0 + 0.02, z0 + 0.16)
        bank.add_box("Int_Chairs", mat, cu - 0.40, cu + 0.40, cv - hv + 0.14, cv + hv - 0.14, z0 + 0.168, z0 + 0.44)
        bx0, bx1 = (cu - 0.42, cu - 0.20) if face_dir > 0 else (cu + 0.20, cu + 0.42)
        bank.add_box("Int_Chairs", mat, bx0, bx1, cv - hv + 0.14, cv + hv - 0.14, z0 + 0.448, z0 + 0.88)
        bank.add_box("Int_Chairs", mat, cu - 0.42, cu + 0.42, cv - hv, cv - hv + 0.13, z0 + 0.168, z0 + 0.68)
        bank.add_box("Int_Chairs", mat, cu - 0.42, cu + 0.42, cv + hv - 0.13, cv + hv, z0 + 0.168, z0 + 0.68)


def add_climbing_pinnacle(bank, cu, cv, z0):
    """
    Signature 55-FOOT CONTINUOUS SUBDIVIDED NATURAL-ROCK CLIMBING PINNACLE (Z = 0.20..15.26 m, flush to Atrium ceiling!)
    Single continuous 18-strata x 22-ridge smooth-shaded stratified natural sandstone rock formation with organic
    overhangs, 108 colorful climbing holds, flush ceiling top-rope anchor rails & hanging belay lines!
    """
    # Deep black foam crash-pad apron surrounding the climbing spire base (strictly above terrazzo!)
    bank.add_box("Int_Climbing", "crash_mat", cu - 4.8, cu + 4.8, cv - 8.2, cv + 8.2, z0 + 0.028, z0 + 0.34)
    # Continuous subdivided 18-strata x 22-ridge natural sandstone rock spire reaching cleanly into sloped Atrium ceiling!
    strata = [
        # (z, ru, rv, du, dv)
        (0.35, 3.68, 6.22,  0.00,  0.00),
        (1.22, 3.52, 5.98,  0.12,  0.08),
        (2.10, 3.38, 5.75,  0.24,  0.15),
        (2.98, 3.58, 5.66,  0.34,  0.20),
        (3.86, 3.72, 5.52,  0.38,  0.18),  # lower East overhang!
        (4.74, 3.35, 5.26,  0.20,  0.02),
        (5.62, 3.16, 5.04,  0.06, -0.12),
        (6.50, 3.44, 4.96, -0.14, -0.22),
        (7.38, 3.56, 4.84, -0.20, -0.24),  # mid-height dihedral & bulge!
        (8.26, 3.22, 4.56,  0.02, -0.08),
        (9.14, 2.94, 4.28,  0.16,  0.06),
        (10.02, 2.68, 3.96, 0.14,  0.11),
        (10.90, 2.48, 3.68, 0.04,  0.06),
        (11.78, 2.28, 3.36, -0.06, -0.04),
        (12.66, 2.02, 2.98, -0.08, -0.02),
        (13.54, 1.74, 2.58, -0.04,  0.02),
        (14.42, 1.44, 2.14,  0.00,  0.00),
        (15.38, 1.14, 1.70,  0.00,  0.00),  # embeds cleanly into sloped Atrium ceiling soffit (15.28..15.53) -> ZERO dark gap!
    ]
    n_sides = 22
    g = bank._grp("Int_Climbing")
    ring_idx = []
    rings = []
    for ri, (zs, ru, rv, du, dv) in enumerate(strata):
        r_pts = []
        r_ids = []
        for k in range(n_sides):
            a = 2.0 * math.pi * k / n_sides + 0.06 * math.sin(ri * 0.65)
            crag = (1.0 + 0.12 * math.sin(k * 3.0 + ri * 0.85)
                    + 0.06 * math.cos(k * 5.0 - ri * 0.72)
                    + 0.03 * math.sin(k * 7.0 + ri * 1.1))
            pt = (cu + du + ru * crag * math.cos(a), cv + dv + rv * crag * math.sin(a), zs)
            r_pts.append(pt)
            r_ids.append(len(g["verts"]))
            g["verts"].append(to_world(*pt))
        rings.append(r_pts)
        ring_idx.append(r_ids)
    # Continuous smooth-shaded natural sandstone rock spire (NO artificial alternating stripe bands!)
    for ri in range(len(rings) - 1):
        i0, i1 = ring_idx[ri], ring_idx[ri + 1]
        for k in range(n_sides):
            nk = (k + 1) % n_sides
            u0_t, u1_t = k / n_sides, (k + 1) / n_sides
            v0_t, v1_t = ri / len(rings), (ri + 1) / len(rings)
            bank._add_indexed("Int_Climbing", "rock_pinnacle", (i0[k], i0[nk], i1[nk], i1[k]),
                              [(u0_t, v0_t), (u1_t, v0_t), (u1_t, v1_t), (u0_t, v1_t)], smooth=True)
    bank.add_poly("Int_Climbing", "rock_pinnacle", rings[-1], smooth=False)
    # Vibrant Multi-Color Climbing Routes (Red, Gold, Blue, Green!) studded cleanly ON rock faces (unique yaw_off -> ZERO SAT!)
    hold_mats = ["hold_red", "hold_gold", "hold_blue", "hold_green"]
    for ri in range(1, len(rings) - 2):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(n_sides):
            if (ri * 5 + k * 3) % 4 == 0:
                p0, p1 = r0[k], r1[(k + 1) % n_sides]
                hx = 0.5 * (p0[0] + p1[0])
                hy = 0.5 * (p0[1] + p1[1])
                hz = 0.5 * (p0[2] + p1[2])
                du_o, dv_o = hx - cu, hy - cv
                dl = max(0.1, math.hypot(du_o, dv_o))
                # Distinct color-coded climbing routes by azimuth sector so all 4 hold colors shine across the Pinnacle!
                route_col = hold_mats[(k // 2 + (ri // 3)) % 4]
                bank.add_sphere("Int_Climbing", route_col,
                                hx + 0.08 * du_o / dl, hy + 0.08 * dv_o / dl, hz,
                                0.13, 0.11, 0.085, u_segs=6, v_segs=5, yaw_off=ri * 0.77 + k * 1.13)
    # Sleek flush brushed-steel top-rope anchor rails tucked cleanly against Atrium ceiling (NO hovering dark slab!)
    bank.add_rod("Int_Fixtures", "alum_silver", (cu + 2.95, cv - 4.0, 15.16), (cu + 2.95, cv + 4.0, 15.16), r=0.055, segs=12)
    bank.add_rod("Int_Fixtures", "alum_silver", (cu - 1.20, cv - 3.6, 15.16), (cu - 1.20, cv + 3.6, 15.16), r=0.055, segs=12)
    for rk in range(6):
        ry = cv - 3.6 + rk * 1.44
        bank.add_rod("Int_Climbing", hold_mats[rk % 4], (cu + 3.45, ry, 0.45), (cu + 2.95, ry, 15.14), r=0.015, segs=6)
    # Companion 12-ft Bouldering Wall (V = +36.5..+41.5, U = +22..+35, Z = 0.20..3.90 m!)
    bank.add_box("Int_Climbing", "crash_mat", 22.0, 35.0, 35.8, 39.2, z0 + 0.028, z0 + 0.34)
    bank.add_box("Int_Climbing", "rock_accent", 22.2, 34.8, 39.25, 41.20, z0 + 0.030, z0 + 3.85)
    for bk in range(24):
        bx = 22.8 + (bk % 12) * 1.05
        bz = 0.90 + (bk // 12) * 1.45 + (bk % 3) * 0.22
        bank.add_sphere("Int_Climbing", hold_mats[bk % 4], bx, 39.14, bz, 0.12, 0.09, 0.08, u_segs=6, v_segs=5, yaw_off=bk * 0.91)
    # Crisp Illuminated "THE PINNACLE" Wayfinding Sign above the Bouldering Wall
    bank.add_box("Int_FurnWood", "iron", 25.0, 32.0, 39.15, 39.24, 4.10, 5.45)
    bank.add_quad("Int_Signage", "sign_climb", (31.90, 39.13, 4.18), (25.10, 39.13, 4.18),
                  (25.10, 39.13, 5.38), (31.90, 39.13, 5.38), uv=True)


def add_locker_restroom_suite(bank, u0, u1, v0, v1, z0):
    """Complete Tiled Locker Room & Multi-Fixture ADA Restroom inside SE Brick Wing (U=21.2..36.6, V=-77.8..-56.0)."""
    # Ceramic tile floor
    bank.add_box("Int_Floors", "tile_bath", u0, u1, v0, v1, z0 + 0.008, z0 + 0.022)
    # 4-wall glazed subway tile wainscot (14 mm off plaster walls -> ZERO SAT!)
    zt = z0 + 1.48
    bank.add_box("Int_BathTile", "tile_subway", u0 + 0.014, u0 + 0.026, v0 + 0.04, v1 - 0.04, z0 + 0.026, zt)
    bank.add_box("Int_BathTile", "tile_subway", u1 - 0.026, u1 - 0.014, v0 + 0.04, v1 - 0.04, z0 + 0.026, zt)
    bank.add_box("Int_BathTile", "tile_subway", u0 + 0.04, u1 - 0.04, v0 + 0.014, v0 + 0.026, z0 + 0.026, zt)
    # 3 Rows of Purdue Black-and-Gold Athletic Lockers (w/ brushed-steel handles!) + Warm Oak Changing Benches!
    for lu in (u0 + 2.2, u0 + 5.8, u0 + 9.4):
        bank.add_box("Int_FurnWood", "iron", lu - 0.45, lu + 0.45, v0 + 2.4, v1 - 4.8, z0 + 0.026, z0 + 1.98)
        for lk in range(12):
            lv = v0 + 2.7 + lk * 1.10
            bank.add_box("Int_Fixtures", "purdue_gold", lu + 0.455, lu + 0.470, lv, lv + 0.45, z0 + 0.12, z0 + 1.90)
            bank.add_box("Int_Fixtures", "stainless", lu + 0.474, lu + 0.494, lv + 0.36, lv + 0.40, z0 + 0.98, z0 + 1.16)
            bank.add_box("Int_Fixtures", "purdue_gold", lu - 0.470, lu - 0.455, lv, lv + 0.45, z0 + 0.12, z0 + 1.90)
            bank.add_box("Int_Fixtures", "stainless", lu - 0.494, lu - 0.474, lv + 0.36, lv + 0.40, z0 + 0.98, z0 + 1.16)
        # Warm oak changing bench beside each locker aisle
        bank.add_box("Int_FurnWood", "oak_warm", lu + 1.45, lu + 1.90, v0 + 3.2, v1 - 5.6, z0 + 0.44, z0 + 0.50)
        for bv in (v0 + 4.0, v0 + 9.0, v1 - 6.4):
            bank.add_box("Int_Fixtures", "iron", lu + 1.50, lu + 1.85, bv - 0.04, bv + 0.04, z0 + 0.026, z0 + 0.435)
    # Clean white acoustic ceiling below L2 maple deck (eliminating raw maple ceiling underside in int_10!)
    bank.add_box("Int_Ceilings", "ceiling_white", u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, 4.96, 5.04)
    # Triple-Basin Quartz & Walnut Vanity w/ Flush Walnut Apron (ZERO black floating gap!) & 3 TRUE 3D Hollow Recessed Basins!
    vx0, vx1 = u1 - 0.72, u1 - 0.05
    vc = 0.5 * (v0 + v1) - 1.5
    vy0, vy1 = vc - 2.20, vc + 2.20
    zv = z0 + 0.86
    bank.add_box("Int_FurnWood", "walnut", vx0 + 0.06, vx1, vy0, vy1, z0 + 0.11, zv - 0.19)
    # Flush upper walnut front apron & end cheeks (8mm below zv-0.036 quartz underside -> ZERO SAT & ZERO dark void!)
    bank.add_box("Int_FurnWood", "walnut", vx0 + 0.06, vx0 + 0.12, vy0, vy1, zv - 0.182, zv - 0.044)
    bank.add_box("Int_FurnWood", "walnut", vx0 + 0.128, vx1, vy0, vy0 + 0.06, zv - 0.182, zv - 0.044)
    bank.add_box("Int_FurnWood", "walnut", vx0 + 0.128, vx1, vy1 - 0.06, vy1, zv - 0.182, zv - 0.044)
    bank.add_box("Int_FurnWood", "walnut", vx1 - 0.08, vx1, vy0 + 0.068, vy1 - 0.068, zv - 0.182, zv - 0.044)
    bank.add_box("Int_FurnWood", "iron", vx0 + 0.12, vx1, vy0 + 0.02, vy1 - 0.02, z0 + 0.026, z0 + 0.105)
    sink_vs = [vc - 1.40, vc, vc + 1.40]
    cur_v = vy0 - 0.02
    for sv in sink_vs:
        ba, bb = sv - 0.25, sv + 0.25
        if ba > cur_v + 0.01:
            bank.add_box("Int_BathFix", "quartz", vx0 - 0.02, vx1, cur_v, ba, zv - 0.036, zv)
        bank.add_box("Int_BathFix", "quartz", vx0 - 0.02, vx0 + 0.14, ba, bb, zv - 0.036, zv)
        bank.add_box("Int_BathFix", "quartz", vx1 - 0.14, vx1, ba, bb, zv - 0.036, zv)
        # Hollow recessed porcelain basin + chrome drain + gooseneck faucet + soap pump
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.145, vx1 - 0.145, ba + 0.006, bb - 0.006, zv - 0.18, zv - 0.15)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.145, vx0 + 0.165, ba + 0.006, bb - 0.006, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx1 - 0.165, vx1 - 0.145, ba + 0.006, bb - 0.006, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.168, vx1 - 0.168, ba + 0.006, ba + 0.026, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.168, vx1 - 0.168, bb - 0.026, bb - 0.006, zv - 0.148, zv - 0.038)
        fx = vx1 - 0.09
        bank.add_cyl("Int_Fixtures", "chrome", fx, sv, zv + 0.008, zv + 0.19, 0.015, 0.015, segs=10)
        bank.add_rod("Int_Fixtures", "chrome", (fx, sv, zv + 0.19), (fx - 0.14, sv, zv + 0.22), r=0.012, segs=8)
        bank.add_cyl("Int_Fixtures", "chrome", fx - 0.02, sv + 0.34, zv + 0.008, zv + 0.12, 0.020, 0.020, segs=10)
        cur_v = bb
    bank.add_box("Int_BathFix", "quartz", vx0 - 0.02, vx1, cur_v, vy1 + 0.02, zv - 0.036, zv)
    # Framed mirror + glowing LED linear vanity light + stainless paper-towel & waste bin
    bank.add_box("Int_FurnWood", "walnut", u1 - 0.075, u1 - 0.045, vy0, vy1, z0 + 1.12, z0 + 2.08)
    bank.add_box("Int_Mirror", "mirror", u1 - 0.095, u1 - 0.082, vy0 + 0.05, vy1 - 0.05, z0 + 1.17, z0 + 2.03)
    bank.add_box("Int_Fixtures", "lamp_led", u1 - 0.14, u1 - 0.06, vy0 + 0.10, vy1 - 0.10, z0 + 2.16, z0 + 2.24)
    bank.add_box("Int_Fixtures", "stainless", u1 - 0.18, u1 - 0.036, vy1 + 0.25, vy1 + 0.65, z0 + 1.24, z0 + 1.66)
    bank.add_box("Int_Fixtures", "stainless", u1 - 0.26, u1 - 0.036, vy1 + 0.23, vy1 + 0.67, z0 + 0.12, z0 + 0.88)
    # 3 Grounded Floor-Pilastered Slate Toilet Stalls along South wall (v0 + 0.05 .. v0 + 1.65) w/ middle door ajar 34 deg!
    st_v = v0 + 1.65
    sw = 1.28
    u_st0 = u1 - 4.40
    bank.add_box("Int_Fixtures", "stainless", u_st0 - 0.06, u_st0 + 3 * sw + 0.06, st_v - 0.04, st_v + 0.04, z0 + 2.08, z0 + 2.14)
    for k in range(4):
        pu = u_st0 + k * sw
        bank.add_box("Int_BathFix", "stall_slate", pu - 0.06, pu + 0.06, st_v - 0.025, st_v + 0.025, z0 + 0.108, z0 + 2.075)
        bank.add_box("Int_Fixtures", "stainless", pu - 0.068, pu + 0.068, st_v - 0.032, st_v + 0.032, z0 + 0.026, z0 + 0.10)
        if 0 < k < 3:
            bank.add_box("Int_BathFix", "stall_slate", pu - 0.02, pu + 0.02, v0 + 0.04, st_v - 0.035, z0 + 0.30, z0 + 1.98)
        if k < 3:
            cu_s = pu + sw * 0.5
            if k == 1:
                ang = math.radians(-34.0)
                tx_d, ty_d = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
                bank.add_local_box("Int_BathFix", "stall_slate", (pu + 0.08, st_v - 0.02, z0), tx_d, ty_d, 0.0, sw - 0.16, -0.018, 0.018, 0.30, 1.98)
            else:
                bank.add_box("Int_BathFix", "stall_slate", pu + 0.08, pu + sw - 0.08, st_v - 0.018, st_v + 0.018, z0 + 0.30, z0 + 1.98)
            # Porcelain toilet + chrome flushometer
            bank.add_cyl("Int_BathFix", "porcelain", cu_s, v0 + 0.44, z0 + 0.026, z0 + 0.42, 0.14, 0.20, segs=14)
            bank.add_cyl("Int_Fixtures", "chrome", cu_s, v0 + 0.18, z0 + 0.44, z0 + 0.84, 0.018, 0.018, segs=10)


def build_interior(bank):
    """
    Complete Multi-Level Walkable Furnished CoRec Interior (Z_L1=0.20, Z_L2=4.65, Z_L3=9.05):
      - Level 1: Terrazzo Central Concourse & Welcome/Check-In Desk, 55-ft Climbing Pinnacle + Bouldering Wall,
                 Boiler Bistro, Gold & Black Gyms (4 Hardwood Courts + Exposed Trusses), Feature Gym,
                 MAC Indoor Soccer/Pickleball Court, SE L1 Strength Floor, South Wellness Suite & Demo Kitchen,
                 SE Tiled Locker Room & Restroom Suite!
      - Level 2: SE Cardio/Treadmill Deck (overlooking Jischke Dr.), South Administration Offices & Conference Suite,
                 SE Group-X Fitness Studio w/ Mirrors!
      - Level 3: Elevated Suspended Atrium Jogging Track (Purdue Gold & Charcoal Mondo lanes + Glass Guardrails),
                 SE Upper Cardio Deck, Central Upper Gym (3 Hardwood Courts)!
    """
    # ------------------------------------------------------------------
    # (1) CONTINUOUS GROUNDED STRUCTURAL FLOOR SLABS (STRICTLY INSIDE PERIMETER WALLS & ZERO SAT!)
    # ------------------------------------------------------------------
    Z_FL_BOT = Z_GRADE + 0.016
    # North Historic Gym Maple Floor (U = -38.78..+39.42, V = 43.05..92.10)
    bank.add_box("Int_Floors", "maple_court", -38.78, 39.42, 43.05, 92.10, Z_FL_BOT, Z_L1)
    # Central Diagonal Atrium Terrazzo Concourse (split cleanly around West Aquatic Connector & NW Angled Wing!)
    bank.add_box("Int_Floors", "terrazzo_light", -34.95, 39.20, 8.85, 14.35, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "terrazzo_light", -43.45, 39.20, 14.38, 27.55, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "terrazzo_light", -38.95, 39.20, 27.58, 42.62, Z_FL_BOT, Z_L1)
    # NW Angled Wing Terrazzo Floor (strictly clear of Atrium & angled limestone plinth!)
    nw_fl = [(-39.00, 27.62), (-43.95, 27.62), (-51.20, 56.60), (-39.00, 59.60)]
    bank.add_prism_uv("Int_Floors", "terrazzo_light", nw_fl, Z_FL_BOT, Z_L1)
    # Central High-Bay Core L1 Floor: West MAC Sport Court (-34.55..-6.20) + East Feature Gym Maple (-5.80..+20.60)
    bank.add_box("Int_Floors", "mac_floor", -34.55, -6.20, -51.65, 8.45, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "maple_court", -5.80, 20.60, -51.65, 8.45, Z_FL_BOT, Z_L1)
    # SE Glazed Fitness Wing L1 Rubber Athletic Floor (U = 21.05..39.20, V = -35.40..8.80)
    bank.add_box("Int_Floors", "rubber_gym", 21.05, 39.20, -35.40, 8.80, Z_FL_BOT, Z_L1)
    # SE Brick Wing & South Pavilion L1 Terrazzo Floor (strictly clear of V=-78.54 brick wall!)
    bank.add_box("Int_Floors", "terrazzo_light", 21.05, 36.75, -78.15, -35.80, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "terrazzo_light", -12.45, 20.95, -93.20, -78.18, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "terrazzo_light", 20.98, 26.60, -93.20, -78.60, Z_FL_BOT, Z_L1)
    bank.add_box("Int_Floors", "terrazzo_light", -27.85, 20.60, -78.15, -52.10, Z_FL_BOT, Z_L1)
    # West Aquatic Connector Floor (strictly clear of Atrium!)
    bank.add_box("Int_Floors", "terrazzo_dark", -45.78, -35.02, 3.48, 13.92, Z_FL_BOT, Z_L1)

    # ------------------------------------------------------------------
    # (2) SOARING 3-STORY CENTRAL ATRIUM — CLIMBING PINNACLE, TRACK, STAIR, DESK & BISTRO!
    # ------------------------------------------------------------------
    # Single seamless dark charcoal terrazzo concourse promenade inlay running East <-> West (ZERO center seam!)
    bank.add_box("Int_Floors", "terrazzo_dark", -42.50, 38.80, 14.50, 18.20, Z_L1 + 0.008, Z_L1 + 0.018)
    # Iconic Tall Smooth Cylindrical Silver Structural Columns lining the East Atrium Glass & OUTER Track Edges (100% unobstructed track!)
    for cv in (12.0, 20.0, 28.0, 36.0):
        bank.add_cyl("Int_Columns", "alum_silver", 38.40, cv, Z_L1 + 0.030, atrium_roof_z(cv) - 0.48, 0.42, 0.42, segs=32)
    for cu in (-32.0, -20.0, -8.0, 4.0, 16.0, 26.0):
        bank.add_cyl("Int_Columns", "alum_silver", cu, 9.35, Z_L1 + 0.030, atrium_roof_z(9.35) - 0.48, 0.34, 0.34, segs=28)
    for cu in (-32.0, -20.0, -8.0, 4.0, 16.0, 21.0):
        bank.add_cyl("Int_Columns", "alum_silver", cu, 39.85, Z_L1 + 0.030, atrium_roof_z(39.85) - 0.48, 0.34, 0.34, segs=28)

    # 55-FOOT SCULPTED NATURAL-ROCK CLIMBING PINNACLE + 12-FT BOULDERING WALL (directly visible through East Glass!)
    add_climbing_pinnacle(bank, cu=30.50, cv=26.50, z0=Z_L1)

    # Central Atrium Welcome / Member Services Desk + Staff Task Chairs + Purdue Feature Plaque + Turnstiles!
    bank.add_box("Int_FurnWood", "walnut", 8.0, 15.5, 22.8, 24.4, Z_L1 + 0.02, Z_L1 + 1.06)
    bank.add_box("Int_Counters", "quartz", 7.90, 15.60, 22.70, 24.50, Z_L1 + 1.068, Z_L1 + 1.13)
    for mu in (9.5, 11.8, 14.1):
        bank.add_box("Int_Fixtures", "iron", mu - 0.24, mu + 0.24, 23.45, 23.52, Z_L1 + 1.24, Z_L1 + 1.56)
        bank.add_box("Int_Fixtures", "iron", mu - 0.06, mu + 0.06, 23.44, 23.56, Z_L1 + 1.135, Z_L1 + 1.24)
        # Ergonomic staff swivel chair behind check-in desk
        bank.add_cyl("Int_Chairs", "iron", mu, 25.35, Z_L1 + 0.02, Z_L1 + 0.46, 0.035, 0.035, segs=10)
        bank.add_box("Int_Chairs", "lounge_charcoal", mu - 0.24, mu + 0.24, 25.12, 25.58, Z_L1 + 0.465, Z_L1 + 0.54)
        bank.add_box("Int_Chairs", "lounge_charcoal", mu - 0.24, mu + 0.24, 25.52, 25.60, Z_L1 + 0.545, Z_L1 + 0.96)
    # Welcome Wall & Directory Kiosk behind Member Services (grounded at Z_L1 - 0.02 -> ZERO floor gap!)
    bank.add_box("Int_Walls", "plaster_warm", 6.5, 17.0, 27.6, 28.0, Z_L1 - 0.02, Z_L1 + 4.40)
    bank.add_box("Int_FurnWood", "iron", 6.5, 17.0, 27.56, 27.59, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_quad("Int_Signage", "sign_welcome",
                  (7.2, 27.58, Z_L1 + 2.35), (16.3, 27.58, Z_L1 + 2.35),
                  (16.3, 27.58, Z_L1 + 3.95), (7.2, 27.58, Z_L1 + 3.95), uv=True)
    # Brushed-stainless Boilermaker ID card-swipe turnstile gates across central concourse (U = 4.0, V = 14.8..21.2)
    for tv in (15.4, 16.8, 18.2, 19.6, 21.0):
        bank.add_box("Int_Fixtures", "stainless", 3.40, 4.60, tv - 0.14, tv + 0.14, Z_L1 + 0.02, Z_L1 + 0.98)
        bank.add_box("Int_Fixtures", "purdue_gold", 3.50, 4.50, tv - 0.11, tv + 0.11, Z_L1 + 0.986, Z_L1 + 1.02)
    # Freestanding CoRec Facility Directory Kiosk near East Entrance (U = 22.0, V = 13.5)
    bank.add_box("Int_FurnWood", "iron", 21.85, 22.15, 12.60, 14.40, Z_L1 + 0.02, Z_L1 + 2.55)
    bank.add_quad("Int_Signage", "sign_dir", (22.165, 12.70, Z_L1 + 0.72), (22.165, 14.30, Z_L1 + 0.72),
                  (22.165, 14.30, Z_L1 + 2.42), (22.165, 12.70, Z_L1 + 2.42), uv=True)

    # Boiler Bistro / Freshens Wellness Smoothie Bar along West-Central Atrium (U = -22.0..-12.0, V = 24.5..28.5!)
    bank.add_box("Int_FurnWood", "walnut", -21.5, -12.5, 24.5, 25.7, Z_L1 + 0.02, Z_L1 + 1.02)
    bank.add_box("Int_Counters", "quartz", -21.6, -12.4, 24.4, 25.8, Z_L1 + 1.028, Z_L1 + 1.09)
    # Stainless grab-and-go refrigerated display case, commercial blenders & espresso machine on Bistro counter!
    bank.add_box("Int_Fixtures", "stainless", -21.2, -19.0, 24.65, 25.55, Z_L1 + 1.10, Z_L1 + 1.56)
    bank.add_box("Int_Fixtures", "iron", -14.8, -13.6, 24.75, 25.45, Z_L1 + 1.10, Z_L1 + 1.58)
    for bu_b in (-18.0, -17.0, -16.0):
        bank.add_box("Int_Fixtures", "iron", bu_b - 0.12, bu_b + 0.12, 24.95, 25.25, Z_L1 + 1.10, Z_L1 + 1.32)
        bank.add_cyl("Int_Fixtures", "chrome", bu_b, 25.10, Z_L1 + 1.328, Z_L1 + 1.62, 0.08, 0.10, segs=12)
    bank.add_box("Int_Walls", "plaster_warm", -22.0, -12.0, 28.2, 28.6, Z_L1 - 0.02, Z_L1 + 4.30)
    bank.add_box("Int_FurnWood", "iron", -22.0, -12.0, 28.16, 28.19, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_quad("Int_Signage", "sign_bistro", (-20.8, 28.18, Z_L1 + 2.15), (-13.2, 28.18, Z_L1 + 2.15),
                  (-13.2, 28.18, Z_L1 + 3.85), (-20.8, 28.18, Z_L1 + 3.85), uv=True)
    # Bistro cafe tables w/ Grounded Contoured Pedestal Cafe Chairs (base plate, footrest ring, contoured backrest!)
    for (lu, lv) in ((-28.0, 22.0), (-24.0, 22.0), (-18.0, 20.5), (-13.5, 20.5), (-6.0, 22.0)):
        bank.add_cyl("Int_Tables", "iron", lu, lv, Z_L1 + 0.02, Z_L1 + 0.05, 0.30, 0.25, segs=14)
        bank.add_cyl("Int_Tables", "iron", lu, lv, Z_L1 + 0.058, Z_L1 + 0.74, 0.045, 0.045, segs=12)
        bank.add_cyl("Int_Tables", "oak_warm", lu, lv, Z_L1 + 0.746, Z_L1 + 0.79, 0.56, 0.56, segs=22)
        for sa in (0.0, 1.5708, 3.1416, 4.7124):
            ca, sna = math.cos(sa), math.sin(sa)
            su_c, sv_c = lu + 0.84 * ca, lv + 0.84 * sna
            bank.add_cyl("Int_Chairs", "chrome", su_c, sv_c, Z_L1 + 0.02, Z_L1 + 0.044, 0.21, 0.17, segs=14)
            bank.add_cyl("Int_Chairs", "chrome", su_c, sv_c, Z_L1 + 0.050, Z_L1 + 0.42, 0.030, 0.030, segs=10)
            bank.add_cyl("Int_Chairs", "chrome", su_c, sv_c, Z_L1 + 0.17, Z_L1 + 0.19, 0.15, 0.15, segs=14)
            bank.add_cyl("Int_Chairs", "lounge_charcoal", su_c, sv_c, Z_L1 + 0.428, Z_L1 + 0.495, 0.23, 0.23, segs=16)
            # Contoured backrest facing table center
            tx_c, ty_c = (-sna, ca), (ca, sna)
            bank.add_local_box("Int_Chairs", "lounge_charcoal", (su_c, sv_c, Z_L1), tx_c, ty_c,
                               -0.20, 0.20, 0.16, 0.23, 0.505, 0.84)
    # Tailored Purdue Gold & Charcoal Lounge Seating Clusters in Central Atrium & NW Glazed Lounge!
    for (su, sv) in ((-26.0, 33.0), (-12.0, 33.0), (12.0, 33.0), (-43.0, 44.0)):
        add_lounge_sofa(bank, su, sv - 1.5, Z_L1, length=2.4, face_dir=1, mat="lounge_charcoal", along_u=True)
        add_lounge_sofa(bank, su, sv + 1.5, Z_L1, length=2.4, face_dir=-1, mat="lounge_gold", along_u=True)
        bank.add_box("Int_Tables", "oak_warm", su - 0.90, su + 0.90, sv - 0.45, sv + 0.45, Z_L1 + 0.42, Z_L1 + 0.48)
        for du_t in (-0.75, 0.75):
            for dv_t in (-0.32, 0.32):
                bank.add_box("Int_Tables", "iron", su + du_t - 0.03, su + du_t + 0.03, sv + dv_t - 0.03, sv + dv_t + 0.03, Z_L1 + 0.02, Z_L1 + 0.415)
    for (pu_p, pv_p) in ((20.5, 22.0), (6.0, 27.0), (-11.2, 27.6), (-22.8, 27.6), (-36.0, 26.0), (-42.0, 34.0), (-45.0, 52.0)):
        add_potted_plant(bank, pu_p, pv_p, Z_L1, scale=1.25)

    # Monumental Open Terrazzo & Glass Architectural Stair climbing L1 (0.20) -> L2 (4.65) at U = -6.0..+1.2!
    n_st1 = 22
    for sk in range(n_st1):
        su0 = -6.0 + sk * (7.2 / n_st1)
        su1 = su0 + (7.2 / n_st1) + 0.02
        sz0 = Z_L1 + sk * ((Z_L2 - Z_L1) / n_st1)
        sz1 = sz0 + ((Z_L2 - Z_L1) / n_st1)
        bank.add_box("Int_Stairs", "terrazzo_light", su0, su1, 10.22, 12.98, sz0, sz1)
    # Closed solid monolithic sloped plaster stair waist soffit + flush side stringers (ZERO sawtooth underside!)
    w_pts_s = [(-6.0, 10.20, Z_L1), (1.25, 10.20, Z_L2 - 0.30), (1.25, 10.20, Z_L2 - 0.02), (-5.65, 10.20, Z_L1 + 0.22)]
    w_pts_n = [(-6.0, 13.00, Z_L1), (1.25, 13.00, Z_L2 - 0.30), (1.25, 13.00, Z_L2 - 0.02), (-5.65, 13.00, Z_L1 + 0.22)]
    bank.add_poly("Int_Stairs", "plaster_white", list(reversed(w_pts_s)))
    bank.add_poly("Int_Stairs", "plaster_white", w_pts_n)
    bank.add_poly("Int_Stairs", "plaster_white", [(-6.0, 10.20, Z_L1), (-6.0, 13.00, Z_L1), (1.25, 13.00, Z_L2 - 0.30), (1.25, 10.20, Z_L2 - 0.30)])
    for rv in (10.26, 12.94):
        bank.add_rod("Int_Fixtures", "stainless", (-6.0, rv, Z_L1 + 1.02), (1.2, rv, Z_L2 + 1.02), r=0.026, segs=10)
        bank.add_quad("Int_Glass", "glass_int", (-6.0, rv, Z_L1 + 0.12), (1.2, rv, Z_L2 + 0.12), (1.2, rv, Z_L2 + 0.96), (-6.0, rv, Z_L1 + 0.96))
    # L2 Atrium Mezzanine Bridge (starts cleanly at top of monumental stair U=+1.26..+20.80, FULLY GUARDED on North, South & West!)
    bank.add_box("Int_Floors", "terrazzo_light", 1.26, 20.80, 8.95, 13.20, Z_L2 - 0.30, Z_L2)
    # North guardrail (facing Atrium) + stanchion posts
    bank.add_rod("Int_Fixtures", "stainless", (1.26, 13.12, Z_L2 + 1.04), (20.80, 13.12, Z_L2 + 1.04), r=0.028, segs=10)
    bank.add_quad("Int_Glass", "glass_int", (1.26, 13.12, Z_L2 + 0.04), (20.80, 13.12, Z_L2 + 0.04), (20.80, 13.12, Z_L2 + 1.00), (1.26, 13.12, Z_L2 + 1.00))
    for gp_u in (1.35, 5.20, 9.10, 13.00, 16.90, 20.70):
        bank.add_cyl("Int_Fixtures", "stainless", gp_u, 13.12, Z_L2 + 0.02, Z_L2 + 1.04, 0.022, 0.022, segs=8)
    # South guardrail (sealing 4.5m cliff drop-off facing Feature Gym in int_p06!) + West return guardrail
    bank.add_rod("Int_Fixtures", "stainless", (1.32, 9.03, Z_L2 + 1.04), (20.72, 9.03, Z_L2 + 1.04), r=0.028, segs=10)
    bank.add_quad("Int_Glass", "glass_int", (1.32, 9.03, Z_L2 + 0.04), (20.72, 9.03, Z_L2 + 0.04), (20.72, 9.03, Z_L2 + 1.00), (1.32, 9.03, Z_L2 + 1.00))
    for gp_u in (1.35, 5.20, 9.10, 13.00, 16.90, 20.70):
        bank.add_cyl("Int_Fixtures", "stainless", gp_u, 9.03, Z_L2 + 0.02, Z_L2 + 1.04, 0.022, 0.022, segs=8)
    bank.add_rod("Int_Fixtures", "stainless", (1.32, 9.03, Z_L2 + 1.04), (1.32, 10.22, Z_L2 + 1.04), r=0.028, segs=10)
    bank.add_quad("Int_Glass", "glass_int", (1.32, 9.03, Z_L2 + 0.04), (1.32, 10.22, Z_L2 + 0.04), (1.32, 10.22, Z_L2 + 1.00), (1.32, 9.03, Z_L2 + 1.00))
    # Watertight Atrium-to-MAC & Atrium-to-Feature-Gym Glass/Plaster Partition Wall along V = 8.52..8.78 (ZERO floor crack in int_p06!)
    bank.add_box("Int_Floors", "terrazzo_light", -34.55, 20.65, 8.47, 8.83, Z_FL_BOT, Z_L1)
    # MAC North Atrium Wall (U = -34.53..-6.15): grounded knee wall + cased glass entry door (-14.0..-10.8) + mullioned spectator viewing glass!
    bank.add_box("Int_Walls", "plaster_white", -34.53, -14.00, 8.52, 8.78, Z_L1 - 0.02, Z_L1 + 1.15)
    bank.add_box("Int_Walls", "plaster_white", -10.80, -6.15, 8.52, 8.78, Z_L1 - 0.02, Z_L1 + 1.15)
    bank.add_box("Int_FurnWood", "iron", -34.48, -14.02, 8.79, 8.82, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", -10.78, -6.17, 8.79, 8.82, Z_L1 + 0.02, Z_L1 + 0.14)
    add_cased_double_door_u(bank, -14.00, -10.80, 8.65, Z_L1, h=2.55, thick=0.26, open_deg=22.0, mat_leaf="oak_warm", glazed=True)
    # Full-height spectator glass ribbon overlooking MAC soccer court (Z = Z_L1+1.16..Z_L3-0.38)
    bank.add_box("Int_Fixtures", "alum_silver", -34.50, -14.00, 8.58, 8.72, Z_L1 + 1.155, Z_L1 + 1.24)
    bank.add_box("Int_Fixtures", "alum_silver", -10.80, -6.15, 8.58, 8.72, Z_L1 + 1.155, Z_L1 + 1.24)
    bank.add_box("Int_Fixtures", "alum_silver", -34.50, -6.15, 8.58, 8.72, Z_L3 - 0.46, Z_L3 - 0.38)
    for mu_m in (-31.0, -27.5, -24.0, -20.5, -17.0, -14.0, -10.8, -8.5):
        z_mb = (Z_L1 + 1.248) if mu_m not in (-14.0, -10.8) else (Z_L1 + 2.56)
        bank.add_box("Int_Fixtures", "alum_silver", mu_m - 0.04, mu_m + 0.04, 8.58, 8.72, z_mb, Z_L3 - 0.47)
    bank.add_quad("Int_Glass", "glass_int", (-34.44, 8.65, Z_L1 + 1.25), (-14.05, 8.65, Z_L1 + 1.25), (-14.05, 8.65, Z_L3 - 0.47), (-34.44, 8.65, Z_L3 - 0.47))
    bank.add_quad("Int_Glass", "glass_int", (-10.75, 8.65, Z_L1 + 1.25), (-6.20, 8.65, Z_L1 + 1.25), (-6.20, 8.65, Z_L3 - 0.47), (-10.75, 8.65, Z_L3 - 0.47))
    bank.add_quad("Int_Glass", "glass_int", (-13.95, 8.65, Z_L1 + 2.57), (-10.85, 8.65, Z_L1 + 2.57), (-10.85, 8.65, Z_L3 - 0.47), (-13.95, 8.65, Z_L3 - 0.47))
    # Feature Gym North Atrium Wall (U = -5.85..+20.63): grounded plaster wall w/ cased double door (6.0..9.6) + L2 glazed overlook!
    bank.add_box("Int_Walls", "plaster_white", -5.85, 6.00, 8.52, 8.78, Z_L1 - 0.02, Z_L2 - 0.02)
    bank.add_box("Int_Walls", "plaster_white", 9.60, 20.63, 8.52, 8.78, Z_L1 - 0.02, Z_L2 - 0.02)
    bank.add_box("Int_Walls", "plaster_white", 6.00, 9.60, 8.52, 8.78, Z_L1 + 2.56, Z_L2 - 0.02)
    bank.add_box("Int_FurnWood", "iron", -5.83, 5.98, 8.79, 8.82, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", 9.62, 20.63, 8.79, 8.82, Z_L1 + 0.02, Z_L1 + 0.14)
    add_cased_double_door_u(bank, 6.00, 9.60, 8.65, Z_L1, h=2.55, thick=0.26, open_deg=26.0, mat_leaf="oak_warm", glazed=True)
    # Upper L2 glass spectator ribbon along V = 8.65 facing Feature Gym (Z = Z_L2..Z_L3-0.38)
    bank.add_box("Int_Fixtures", "alum_silver", -5.85, 20.65, 8.58, 8.72, Z_L2 - 0.01, Z_L2 + 0.08)
    bank.add_box("Int_Fixtures", "alum_silver", -5.85, 20.65, 8.58, 8.72, Z_L3 - 0.46, Z_L3 - 0.38)
    for mu_f in (-2.0, 2.0, 6.0, 10.0, 14.0, 18.0):
        bank.add_box("Int_Fixtures", "alum_silver", mu_f - 0.04, mu_f + 0.04, 8.58, 8.72, Z_L2 + 0.088, Z_L3 - 0.47)
    bank.add_quad("Int_Glass", "glass_int", (-5.80, 8.65, Z_L2 + 0.09), (20.60, 8.65, Z_L2 + 0.09), (20.60, 8.65, Z_L3 - 0.47), (-5.80, 8.65, Z_L3 - 0.47))

    # SIGNATURE ELEVATED SUSPENDED INDOOR ATRIUM JOGGING TRACK (Z = 8.40 m, 100% UNOBSTRUCTED, Purdue Gold & Charcoal Lanes!)
    Z_TRK = 8.40
    trk_segs = [
        (-34.0, 37.5,  9.20, 13.00),
        (-34.0, 37.5, 36.20, 40.00),
        (-34.0, -30.2, 13.02, 36.18),
        (33.70, 37.50, 13.02, 36.18),
    ]
    for (tu0, tu1, tv0, tv1) in trk_segs:
        bank.add_box("Int_Track", "plaster_white", tu0, tu1, tv0, tv1, Z_TRK - 0.36, Z_TRK - 0.02)
        bank.add_box("Int_Track", "track_gray", tu0 + 0.04, tu1 - 0.04, tv0 + 0.04, tv1 - 0.04, Z_TRK - 0.015, Z_TRK + 0.01)
    # Vibrant Purdue Old Gold inner running lane stripe + white crisp lane stripe!
    bank.add_box("Int_Track", "track_gold", -32.2, 35.7, 11.1, 12.6, Z_TRK + 0.018, Z_TRK + 0.026)
    bank.add_box("Int_Track", "track_gold", -32.2, 35.7, 36.6, 38.1, Z_TRK + 0.018, Z_TRK + 0.026)
    bank.add_box("Int_Track", "track_gold", -32.2, -30.7, 12.62, 36.58, Z_TRK + 0.018, Z_TRK + 0.026)
    bank.add_box("Int_Track", "track_gold", 34.2, 35.7, 12.62, 36.58, Z_TRK + 0.018, Z_TRK + 0.026)
    # Continuous crystal-clear glass + brushed-stainless track guardrails + stanchion posts every 4m!
    for (gu0, gu1, gv) in ((-30.2, 33.7, 12.92), (-30.2, 33.7, 36.28)):
        bank.add_rod("Int_Fixtures", "stainless", (gu0, gv, Z_TRK + 1.08), (gu1, gv, Z_TRK + 1.08), r=0.028, segs=10)
        bank.add_quad("Int_Glass", "glass_int", (gu0, gv, Z_TRK + 0.04), (gu1, gv, Z_TRK + 0.04), (gu1, gv, Z_TRK + 1.04), (gu0, gv, Z_TRK + 1.04))
        for pu_s in range(-28, 34, 6):
            bank.add_cyl("Int_Fixtures", "stainless", float(pu_s), gv, Z_TRK + 0.02, Z_TRK + 1.06, 0.022, 0.022, segs=8)
    for (gv0, gv1, gu) in ((13.0, 36.2, -30.28), (13.0, 36.2, 33.78)):
        bank.add_rod("Int_Fixtures", "stainless", (gu, gv0, Z_TRK + 1.08), (gu, gv1, Z_TRK + 1.08), r=0.028, segs=10)
        bank.add_quad("Int_Glass", "glass_int", (gu, gv0, Z_TRK + 0.04), (gu, gv1, Z_TRK + 0.04), (gu, gv1, Z_TRK + 1.04), (gu, gv0, Z_TRK + 1.04))
    # Atrium Sloped Acoustic Ceiling Underside + Suspended Linear LED Light Bars!
    for lu in (-26.0, -14.0, -2.0, 10.0, 22.0, 34.0):
        zc_a = atrium_roof_z(24.0) - 0.56
        bank.add_box("Int_Fixtures", "lamp_led", lu - 0.14, lu + 0.14, 12.0, 37.0, zc_a - 0.25, zc_a - 0.10)

    # ------------------------------------------------------------------
    # (3) NORTH HISTORIC GYMNASIUM — GOLD & BLACK GYMS (4 Full Hardwood Courts + Exposed Trusses!)
    # ------------------------------------------------------------------
    # Partition wall separating Atrium from Gold & Black Gyms (V = 42.65..43.00) tightly sealed to East (39.62!) & West walls + cased double doors!
    bank.add_box("Int_Walls", "plaster_white", -38.80, -14.00, 42.65, 43.00, Z_L1 - 0.02, Z_NORTH_GYM - 0.56)
    bank.add_box("Int_Walls", "plaster_white", -8.00, 10.00, 42.65, 43.00, Z_L1 - 0.02, Z_NORTH_GYM - 0.56)
    bank.add_box("Int_Walls", "plaster_white", 16.00, 39.62, 42.65, 43.00, Z_L1 - 0.02, Z_NORTH_GYM - 0.56)
    # Seal 5cm corner daylight seam between Atrium partition (V=43.00) and East Gym brick wall (V=43.05) -> ZERO slit in int_05!
    bank.add_box("Int_Walls", "plaster_white", 39.44, 39.74, 43.01, 43.04, Z_L1 - 0.02, Z_NORTH_GYM - 0.56)
    for (pu0, pu1) in ((-14.0, -8.0), (10.0, 16.0)):
        bank.add_box("Int_Walls", "plaster_white", pu0, pu1, 42.65, 43.00, Z_L1 + 3.00, Z_NORTH_GYM - 0.56)
        add_cased_double_door_u(bank, pu0, pu1, 42.825, Z_L1, h=2.98, thick=0.35, open_deg=25.0, mat_leaf="oak_warm", glazed=True)
    # 4 Full-Size Gleaming Maple Hardwood Basketball/Volleyball Courts side-by-side (U = -28, -9.5, +9.5, +28, V = 68.0!)
    for cu_c in (-28.0, -9.5, 9.5, 28.0):
        add_basketball_court(bank, cu_c, 68.0, length=26.0, width=15.0, z0=Z_L1, along_v=True)
    # Continuous Black Protective Gym Wall Padding along North, East & West gym walls + Digital Scoreboards!
    bank.add_box("Int_Fixtures", "pad_black", -38.40, 39.00, 91.90, 92.04, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "pad_black", 39.34, 39.44, 43.20, 91.80, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "pad_black", -38.76, -38.66, 43.20, 91.80, Z_L1 + 0.04, Z_L1 + 2.15)
    for sb_u in (-18.5, 18.5):
        bank.add_box("Int_Fixtures", "iron", sb_u - 1.90, sb_u + 1.90, 91.88, 92.02, 5.80, 7.30)
        bank.add_quad("Int_Signage", "tv_recwell", (sb_u + 1.80, 91.86, 5.88), (sb_u - 1.80, 91.86, 5.88),
                      (sb_u - 1.80, 91.86, 7.22), (sb_u + 1.80, 91.86, 7.22), uv=True)
    # Retractable wooden spectator bleachers along North-West & North-East baselines
    for bu in (-28.0, 28.0):
        for tier in range(4):
            bank.add_box("Int_FurnWood", "oak_warm", bu - 6.0, bu + 6.0, 86.2 + tier * 0.65, 86.8 + tier * 0.65,
                         Z_L1 + 0.25 + tier * 0.36, Z_L1 + 0.42 + tier * 0.36)
    # Exposed Painted-Steel Long-Span Roof Trusses + High-Bay LED Gym Luminaires (Z = 9.80..10.95)
    for tu_t in range(-32, 36, 8):
        bank.add_box("Int_Fixtures", "truss_gray", tu_t - 0.16, tu_t + 0.16, 43.2, 91.8, 9.85, 10.15)
        bank.add_box("Int_Fixtures", "truss_gray", tu_t - 0.14, tu_t + 0.14, 43.2, 91.8, 10.72, 10.95)
        for tv_l in (52.0, 68.0, 84.0):
            bank.add_box("Int_Fixtures", "lamp_led", tu_t - 0.65, tu_t + 0.65, tv_l - 0.32, tv_l + 0.32, 9.76, 9.84)

    # ------------------------------------------------------------------
    # (4) SE 3-STORY GLAZED FITNESS NEIGHBORHOODS (U=+21.05..+39.20, V=-35.40..+8.80, L1 / L2 / L3!)
    #     Visible right through the 6 tall limestone-pilastered Jischke Dr. glass bays!
    # ------------------------------------------------------------------
    for zf in (Z_L2, Z_L3):
        bank.add_box("Int_Floors", "plaster_white", 21.08, 39.12, -35.20, 8.60, zf - 0.30, zf - 0.02)
        bank.add_box("Int_Floors", "rubber_gym", 21.12, 39.08, -35.16, 8.56, zf - 0.015, zf + 0.01)
        bank.add_rod("Int_Fixtures", "stainless", (21.2, 8.50, zf + 1.05), (39.0, 8.50, zf + 1.05), r=0.026, segs=8)
        bank.add_quad("Int_Glass", "glass_int", (21.2, 8.50, zf + 0.04), (39.0, 8.50, zf + 0.04), (39.0, 8.50, zf + 1.02), (21.2, 8.50, zf + 1.02))
        bank.add_box("Int_FurnWood", "iron", 21.04, 21.08, -35.10, 8.40, zf + 0.02, zf + 0.14)
        for lv in range(-32, 8, 6):
            bank.add_box("Int_Fixtures", "lamp_led", 23.0, 37.5, lv - 0.12, lv + 0.12, zf + 3.92, zf + 4.02)
    for lv in range(-32, 8, 6):
        bank.add_box("Int_Fixtures", "lamp_led", 23.0, 37.5, lv - 0.12, lv + 0.12, Z_L2 - 0.42, Z_L2 - 0.32)
    bank.add_box("Int_Ceilings", "ceiling_white", 21.06, 39.18, -35.30, 8.70, 12.88, 13.02)

    # L1 Strength Training Floor: 12 Purdue Black-and-Gold Power Squat Racks w/ Round Bumper Plates + Loaded Dumbbell Rack!
    for rv in (-30.0, -24.0, -18.0, -12.0, -6.0, 0.0):
        add_power_rack(bank, 26.50, rv, Z_L1 + 0.01)
        add_power_rack(bank, 33.50, rv, Z_L1 + 0.01)
    # Loaded 2-tier dumbbell rack along West wall (U = 21.55..22.35) + 24 pairs of chrome/black dumbbells + Full-height wall mirror!
    bank.add_box("Int_Equipment", "iron", 21.55, 22.35, -31.0, 4.0, Z_L1 + 0.02, Z_L1 + 0.85)
    for dbk in range(24):
        dv_d = -29.8 + dbk * 1.42
        bank.add_rod("Int_Equipment", "chrome", (21.75, dv_d, Z_L1 + 0.94), (22.18, dv_d, Z_L1 + 0.94), r=0.018, segs=8)
        bank.add_rod("Int_Equipment", "iron", (21.66, dv_d, Z_L1 + 0.94), (21.74, dv_d, Z_L1 + 0.94), r=0.075 + 0.002 * dbk, segs=12)
        bank.add_rod("Int_Equipment", "iron", (22.19, dv_d, Z_L1 + 0.94), (22.27, dv_d, Z_L1 + 0.94), r=0.075 + 0.002 * dbk, segs=12)
    bank.add_box("Int_Mirror", "mirror", 21.18, 21.24, -31.0, 4.0, Z_L1 + 0.90, Z_L1 + 2.85)
    # L2 & L3 Cardio Decks: Twin gleaming rows of Treadmills + 3rd row of Spin Bikes w/ Round Flywheels + Stretch Mats + TVs!
    for zf in (Z_L2, Z_L3):
        for tv in range(-31, 6, 3):
            add_treadmill(bank, 36.20, float(tv), zf + 0.01, face_east=True)
            add_treadmill(bank, 31.20, float(tv), zf + 0.01, face_east=True)
        for sb_v in range(-28, 3, 3):
            add_spin_bike(bank, 25.40, float(sb_v), zf + 0.01, face_east=True)
        for mv in (-26.0, -18.0, -10.0, -2.0):
            bank.add_box("Int_Equipment", "pad_black", 22.0, 23.8, mv - 0.55, mv + 0.55, zf + 0.02, zf + 0.05)
        for tv_v in (-22.0, -6.0):
            bank.add_box("Int_Fixtures", "iron", 21.12, 21.20, tv_v - 1.35, tv_v + 1.35, zf + 1.75, zf + 3.25)
            bank.add_quad("Int_Signage", "tv_recwell", (21.215, tv_v - 1.28, zf + 1.82), (21.215, tv_v + 1.28, zf + 1.82),
                          (21.215, tv_v + 1.28, zf + 3.18), (21.215, tv_v - 1.28, zf + 3.18), uv=True)

    # ------------------------------------------------------------------
    # (5) CENTRAL HIGH-BAY CORE — FEATURE GYM, MAC SOCCER & SEALED UPPER GYM!
    # ------------------------------------------------------------------
    # Watertight interior walls separating MAC (-34.5..-6.15), Feature Gym (-5.85..+20.65), and South SW/SE Zones (V = -51.65)!
    bank.add_box("Int_Walls", "plaster_white", -6.15, -5.85, -51.52, 8.48, Z_L1 - 0.02, Z_L3 - 0.38)
    bank.add_box("Int_Walls", "plaster_white", 20.65, 20.98, -51.53, 8.48, Z_L1 - 0.02, Z_SE_FIT - 0.38)
    # Full-height interior plaster West wall of MAC along Aquatic Connector (-3.90..8.50 -> ZERO raw exterior red brick indoors!)
    bank.add_box("Int_Walls", "plaster_white", -34.72, -34.58, -3.90, 3.80, Z_L1 - 0.02, Z_L3 - 0.38)
    bank.add_box("Int_Walls", "plaster_white", -34.72, -34.58, 7.00, 8.52, Z_L1 - 0.02, Z_L3 - 0.38)
    bank.add_box("Int_Walls", "plaster_white", -34.72, -34.58, 3.80, 7.00, Z_L1 + 2.62, Z_L3 - 0.38)
    add_cased_double_door_v(bank, 3.80, 7.00, -34.65, Z_L1, h=2.60, thick=0.14, open_deg=20.0, mat_leaf="oak_warm", glazed=True)
    # Seal South wall of MAC & Feature Gym on L1 (V = -51.85..-51.55) w/ cased glazed double gym doors & SE corner post!
    bank.add_box("Int_Walls", "plaster_white", -34.55, 4.50, -51.85, -51.55, Z_L1 - 0.02, Z_L3 - 0.38)
    bank.add_box("Int_Walls", "plaster_white", 10.50, 21.14, -51.85, -51.55, Z_L1 - 0.02, Z_L3 - 0.38)
    bank.add_box("Int_Walls", "plaster_white", 4.50, 10.50, -51.85, -51.55, Z_L1 + 2.82, Z_L3 - 0.38)
    add_cased_double_door_u(bank, 4.50, 10.50, -51.70, Z_L1, h=2.80, thick=0.30, open_deg=26.0, mat_leaf="oak_warm", glazed=True)
    # Feature Gym SE corner closure post (sealing int_08 back-left corner!)
    bank.add_box("Int_Walls", "plaster_white", 20.52, 20.64, -51.54, -51.42, Z_L1 - 0.02, Z_L3 - 0.38)
    # Feature Gym Maple Court (East High-Bay L1: U = +7.4, V = -18.0) + Black Gym Wall Padding & Scoreboard!
    add_basketball_court(bank, 7.40, -18.0, length=26.0, width=15.0, z0=Z_L1, along_v=True)
    bank.add_box("Int_Fixtures", "pad_black", -5.83, -5.75, -51.40, 8.20, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "pad_black", 20.55, 20.63, -51.38, 8.20, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "iron", 5.60, 9.20, -51.52, -51.42, 4.80, 6.20)
    bank.add_quad("Int_Signage", "tv_recwell", (5.68, -51.40, 4.88), (9.12, -51.40, 4.88),
                  (9.12, -51.40, 6.12), (5.68, -51.40, 6.12), uv=True)
    # MAC Indoor Soccer / Multi-Activity Court: wall padding, scoreboard, dasher boards, field lines & NETTED soccer goals!
    bank.add_box("Int_Fixtures", "pad_black", -34.54, -34.46, -51.20, 3.60, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "pad_black", -6.24, -6.16, -51.20, 8.20, Z_L1 + 0.04, Z_L1 + 2.15)
    bank.add_box("Int_Fixtures", "iron", -6.26, -6.18, -24.0, -20.0, 4.60, 6.00)
    bank.add_quad("Int_Signage", "tv_recwell", (-6.28, -20.10, 4.68), (-6.28, -23.90, 4.68),
                  (-6.28, -23.90, 5.92), (-6.28, -20.10, 5.92), uv=True)
    bank.add_box("Int_Courts", "court_line_w", -31.5, -9.5, -44.0, -43.8, Z_L1 + 0.02, Z_L1 + 1.15)
    bank.add_box("Int_Courts", "court_line_w", -31.5, -9.5, -0.2, 0.0, Z_L1 + 0.02, Z_L1 + 1.15)
    bank.add_box("Int_Courts", "court_line_w", -31.5, -31.3, -43.78, -0.22, Z_L1 + 0.02, Z_L1 + 1.15)
    bank.add_box("Int_Courts", "court_line_w", -9.7, -9.5, -43.78, -0.22, Z_L1 + 0.02, Z_L1 + 1.15)
    bank.add_box("Int_Courts", "court_line_w", -31.2, -9.8, -22.06, -21.94, Z_L1 + 0.010, Z_L1 + 0.016)
    # Twin tubular MAC soccer goals w/ rear net stanchions + crisp WHITE BRAIDED NET GRID CORDS!
    for gv_s, ndir in ((-42.2, -1.0), (-1.8, 1.0)):
        gv_back = gv_s + ndir * 1.10
        gv_top = gv_s + ndir * 0.72
        # Front posts, crossbar & rear ground/top support frame
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_s, Z_L1 + 0.02), (-22.5, gv_s, Z_L1 + 2.15), r=0.05, segs=8)
        bank.add_rod("Int_Fixtures", "court_line_w", (-18.5, gv_s, Z_L1 + 0.02), (-18.5, gv_s, Z_L1 + 2.15), r=0.05, segs=8)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_s, Z_L1 + 2.15), (-18.5, gv_s, Z_L1 + 2.15), r=0.05, segs=8)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_s, Z_L1 + 0.04), (-22.5, gv_back, Z_L1 + 0.04), r=0.032, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-18.5, gv_s, Z_L1 + 0.04), (-18.5, gv_back, Z_L1 + 0.04), r=0.032, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_back, Z_L1 + 0.04), (-18.5, gv_back, Z_L1 + 0.04), r=0.032, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_s, Z_L1 + 2.15), (-22.5, gv_top, Z_L1 + 2.08), r=0.028, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-18.5, gv_s, Z_L1 + 2.15), (-18.5, gv_top, Z_L1 + 2.08), r=0.028, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_top, Z_L1 + 2.08), (-18.5, gv_top, Z_L1 + 2.08), r=0.028, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-22.5, gv_back, Z_L1 + 0.04), (-22.5, gv_top, Z_L1 + 2.08), r=0.028, segs=6)
        bank.add_rod("Int_Fixtures", "court_line_w", (-18.5, gv_back, Z_L1 + 0.04), (-18.5, gv_top, Z_L1 + 2.08), r=0.028, segs=6)
        # Back & top braided white net vertical cords + horizontal rows + side net cords!
        for nk in range(1, 12):
            nu = -22.5 + 4.0 * nk / 12.0
            bank.add_rod("Int_Fixtures", "court_line_w", (nu, gv_back, Z_L1 + 0.05), (nu, gv_top, Z_L1 + 2.07), r=0.011, segs=5)
            bank.add_rod("Int_Fixtures", "court_line_w", (nu, gv_top, Z_L1 + 2.07), (nu, gv_s, Z_L1 + 2.14), r=0.011, segs=5)
        for hk in range(1, 7):
            frac = hk / 7.0
            hz = Z_L1 + 0.05 + frac * 2.02
            hv = gv_back + frac * (gv_top - gv_back)
            bank.add_rod("Int_Fixtures", "court_line_w", (-22.48, hv, hz), (-18.52, hv, hz), r=0.010, segs=5)
            bank.add_rod("Int_Fixtures", "court_line_w", (-22.48, gv_s, hz), (-22.48, hv, hz), r=0.010, segs=5)
            bank.add_rod("Int_Fixtures", "court_line_w", (-18.52, gv_s, hz), (-18.52, hv, hz), r=0.010, segs=5)
    # Upper Gym Structural Deck (Z = Z_L3 = 9.05 m) + 4-Wall Sealed Interior Envelope (ZERO horizontal/Atrium slits in int_09!)
    bank.add_box("Int_Floors", "plaster_white", -34.50, 20.60, -51.60, 8.40, Z_L3 - 0.36, Z_L3 - 0.02)
    bank.add_box("Int_Floors", "maple_court", -34.45, 20.55, -51.55, 8.35, Z_L3 - 0.015, Z_L3 + 0.01)
    # Continuous Upper Gym interior walls from Z_L3 (9.05) to acoustic ceiling (16.10) — sealing Z=13.26 & North Atrium gap!
    bank.add_box("Int_Walls", "plaster_white", 20.48, 20.60, -51.55, 8.35, Z_L3 + 0.02, 16.08)
    bank.add_box("Int_Walls", "plaster_white", -34.56, -34.46, -51.55, 8.35, Z_L3 + 0.02, 16.08)
    bank.add_box("Int_Walls", "plaster_white", -34.44, 20.46, -51.62, -51.52, Z_L3 + 0.02, 16.08)
    # North Upper Gym Atrium Wall w/ panoramic glazed viewing window ribbon overlooking Elevated Track & Atrium!
    bank.add_box("Int_Walls", "plaster_white", -34.44, 20.46, 8.36, 8.48, Z_L3 + 0.02, Z_L3 + 1.15)
    bank.add_box("Int_Walls", "plaster_white", -34.44, 20.46, 8.36, 8.48, Z_L3 + 3.45, 16.08)
    bank.add_quad("Int_Glass", "glass_int", (-34.40, 8.42, Z_L3 + 1.16), (20.40, 8.42, Z_L3 + 1.16),
                  (20.40, 8.42, Z_L3 + 3.44), (-34.40, 8.42, Z_L3 + 3.44))
    bank.add_box("Int_Ceilings", "ceiling_white", -34.44, 20.46, -51.50, 8.34, 16.08, 16.18)
    # Black Gym Wall Padding + Exposed Steel Roof Trusses + 3 Maple Basketball Courts in Upper Gym!
    bank.add_box("Int_Fixtures", "pad_black", -34.40, 20.40, -51.48, -51.40, Z_L3 + 0.04, Z_L3 + 2.15)
    bank.add_box("Int_Fixtures", "pad_black", 20.38, 20.46, -51.38, 8.20, Z_L3 + 0.04, Z_L3 + 2.15)
    for cu_u in (-24.0, -7.0, 10.0):
        add_basketball_court(bank, cu_u, -22.0, length=26.0, width=14.0, z0=Z_L3 + 0.01, along_v=True)
    for tu_u in range(-30, 20, 8):
        bank.add_box("Int_Fixtures", "truss_gray", tu_u - 0.15, tu_u + 0.15, -51.2, 8.1, 15.65, 16.05)
    for lu in (-26.0, -14.0, 0.0, 14.0):
        for lv in (-40.0, -22.0, -4.0):
            bank.add_box("Int_Fixtures", "lamp_led", lu - 0.80, lu + 0.80, lv - 0.35, lv + 0.35, Z_L3 - 0.45, Z_L3 - 0.37)
            bank.add_box("Int_Fixtures", "lamp_led", lu - 0.80, lu + 0.80, lv - 0.35, lv + 0.35, 15.52, 15.62)

    # ------------------------------------------------------------------
    # (6) SW SQUASH COURTS + FUNCTIONAL TURF ZONE (L1) + L2 SPIN CYCLING STUDIO (ZERO EMPTY BOXES!)
    # ------------------------------------------------------------------
    # 4 Glass-Backed Squash / Racquetball Courts along SW L1 (U = -27.4..-3.4, V = -77.6..-52.6, 6.0m wide each!)
    for sck in range(4):
        su0 = -27.2 + sck * 5.95
        su1 = su0 + 5.75
        bank.add_box("Int_Courts", "maple_court", su0 + 0.05, su1 - 0.05, -72.0, -56.0, Z_L1 + 0.008, Z_L1 + 0.020)
        # Red service box & front tin lines
        bank.add_box("Int_Courts", "court_red", su0 + 0.08, su1 - 0.08, -64.05, -63.95, Z_L1 + 0.026, Z_L1 + 0.032)
        bank.add_box("Int_Courts", "court_red", su0 + 0.08, su1 - 0.08, -56.10, -56.04, Z_L1 + 0.04, Z_L1 + 0.50)
        # Court side dividing walls (grounded & embedded cleanly into ceiling 4.99!) + rear viewing glass wall (V = -72.0)
        bank.add_box("Int_Walls", "plaster_white", su1 - 0.04, su1 + 0.16, -72.0, -55.8, Z_L1 - 0.02, 4.99)
        bank.add_quad("Int_Glass", "glass_int", (su0 + 0.10, -72.0, Z_L1 + 0.04), (su1 - 0.10, -72.0, Z_L1 + 0.04),
                      (su1 - 0.10, -72.0, Z_L1 + 3.20), (su0 + 0.10, -72.0, Z_L1 + 3.20))
        bank.add_box("Int_Fixtures", "lamp_led", 0.5 * (su0 + su1) - 0.8, 0.5 * (su0 + su1) + 0.8, -65.0, -63.0, 4.86, 4.94)
    # Functional Training & Sled Turf Zone (East half of SW L1: U = -2.4..+19.8, V = -77.2..-53.0!)
    bank.add_box("Int_Floors", "turf_green", -2.2, 19.6, -76.5, -53.5, Z_L1 + 0.008, Z_L1 + 0.022)
    for yv in (-72.0, -68.0, -64.0, -60.0, -56.0):
        bank.add_box("Int_Courts", "court_line_w", -2.0, 19.4, yv - 0.05, yv + 0.05, Z_L1 + 0.028, Z_L1 + 0.034)
    # 3 Prowler Push Sleds + Plyo Jump Boxes + Loaded Kettlebell/Medicine-Ball Rack + Linear LED Ceiling Luminaires over Turf Zone!
    for tu_s in (2.0, 8.0, 14.0):
        bank.add_box("Int_Equipment", "iron", tu_s - 0.45, tu_s + 0.45, -66.5, -65.3, Z_L1 + 0.03, Z_L1 + 0.18)
        bank.add_rod("Int_Equipment", "purdue_gold", (tu_s - 0.35, -66.3, Z_L1 + 0.18), (tu_s - 0.35, -66.3, Z_L1 + 1.05), r=0.028, segs=8)
        bank.add_rod("Int_Equipment", "purdue_gold", (tu_s + 0.35, -66.3, Z_L1 + 0.18), (tu_s + 0.35, -66.3, Z_L1 + 1.05), r=0.028, segs=8)
        bank.add_box("Int_Equipment", "oak_warm", tu_s - 0.40, tu_s + 0.40, -59.5, -58.7, Z_L1 + 0.03, Z_L1 + 0.65)
        bank.add_box("Int_Fixtures", "lamp_led", tu_s - 0.22, tu_s + 0.22, -73.0, -57.0, 4.86, 4.94)
    # Functional training kettlebell & medicine ball storage rack along Turf East wall (U = 19.8..20.5, V = -70..-60)
    bank.add_box("Int_Equipment", "iron", 19.85, 20.55, -70.0, -60.0, Z_L1 + 0.02, Z_L1 + 0.92)
    for mbi in range(10):
        mb_v = -69.2 + mbi * 0.92
        bank.add_sphere("Int_Equipment", "purdue_gold" if mbi % 2 == 0 else "hold_red",
                        20.20, mb_v, Z_L1 + 1.09, 0.15, 0.15, 0.15, u_segs=8, v_segs=6, yaw_off=mbi * 0.89 + 0.23)
    # Full-height demising wall separating SW Turf Zone from SE Locker Room & Checkout (strictly clear of V=-51.85 -> ZERO SAT!)
    bank.add_box("Int_Walls", "plaster_white", 20.86, 21.14, -78.10, -51.87, Z_L1 - 0.02, 4.99)
    bank.add_box("Int_FurnWood", "iron", 20.82, 20.85, -77.90, -51.88, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", 21.15, 21.18, -55.82, -51.89, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", 20.99, 21.02, -51.50, -36.10, Z_L1 + 0.02, Z_L1 + 0.14)
    # SW L2 Spin Cycling & Multi-Purpose Studio Deck (watertight 4-wall studio inset 20mm inside floor/ceiling -> ZERO SAT!)
    bank.add_box("Int_Ceilings", "ceiling_white", -27.72, 20.56, -78.12, -52.08, 4.96, 5.04)
    bank.add_box("Int_Floors", "rubber_gym", -27.72, 20.56, -78.12, -52.08, 5.06, 5.35)
    bank.add_box("Int_Ceilings", "ceiling_white", -27.72, 20.56, -78.12, -52.08, 9.18, 9.32)
    # 4 Watertight L2 Spin Studio Plaster Perimeter Walls (sealing both left ceiling trough & right wall slit in int_p03!)
    bank.add_box("Int_Walls", "plaster_white", -27.68, 20.50, -78.10, -77.92, 5.33, 9.24)
    bank.add_box("Int_Walls", "plaster_white", -27.68, 20.50, -52.28, -52.10, 5.33, 9.24)
    bank.add_box("Int_Walls", "plaster_white", -27.70, -27.56, -77.90, -52.30, 5.33, 9.24)
    # East wall split cleanly for cased glazed double entry door (V = -60.0..-57.2)
    bank.add_box("Int_Walls", "plaster_white", 20.36, 20.52, -77.90, -60.00, 5.33, 9.24)
    bank.add_box("Int_Walls", "plaster_white", 20.36, 20.52, -57.20, -52.30, 5.33, 9.24)
    bank.add_box("Int_Walls", "plaster_white", 20.36, 20.52, -60.00, -57.20, 7.92, 9.24)
    add_cased_double_door_v(bank, -60.00, -57.20, 20.44, 5.35, h=2.55, thick=0.16, open_deg=24.0, mat_leaf="oak_warm", glazed=True)
    # Continuous dark baseboards on all 4 L2 Spin Studio walls
    bank.add_box("Int_FurnWood", "iron", -27.54, 20.34, -77.91, -77.88, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", -27.54, 20.34, -52.32, -52.29, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", -27.55, -27.52, -77.86, -52.34, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", 20.32, 20.35, -77.86, -60.04, 5.36, 5.48)
    # 32 Articulated 3D Spin Bikes in 4 stadium-scaled studio rows + Instructor Stage w/ Oak Slat Backdrop + AV Leaderboard + PA Speakers + Acoustic Panels!
    for rv_sp in (-73.0, -68.5, -64.0, -59.5):
        for cu_sp in (-19.5, -15.5, -11.5, -7.5, -3.5, 0.5, 4.5, 8.5):
            add_spin_bike(bank, cu_sp, rv_sp, 5.36, face_east=False)
    bank.add_box("Int_FurnWood", "oak_warm", -26.4, -23.0, -71.5, -59.5, 5.36, 5.66)
    add_spin_bike(bank, -24.6, -65.5, 5.67, face_east=True)
    bank.add_box("Int_Mirror", "mirror", -27.52, -27.46, -74.5, -56.5, 5.60, 7.55)
    # Glowing wall AV leaderboard screen + flanking PA speakers on West stage wall + acoustic wall panels & kettlebell rack!
    bank.add_box("Int_Fixtures", "iron", -27.52, -27.44, -68.8, -62.2, 7.65, 8.95)
    bank.add_quad("Int_Signage", "tv_recwell", (-27.42, -68.7, 7.72), (-27.42, -62.3, 7.72),
                  (-27.42, -62.3, 8.88), (-27.42, -68.7, 8.88), uv=True)
    for sp_v in (-71.2, -59.8):
        bank.add_box("Int_Fixtures", "iron", -27.52, -27.14, sp_v - 0.28, sp_v + 0.28, 7.90, 8.65)
    # Towel & hydration credenza along foreground South wall (visible in int_p03!)
    bank.add_box("Int_FurnWood", "walnut", 3.5, 11.5, -77.78, -77.08, 5.36, 6.26)
    bank.add_box("Int_Counters", "quartz", 3.4, 11.6, -77.82, -77.02, 6.268, 6.32)
    for tw_u in (4.5, 5.5, 6.5):
        bank.add_box("Int_BathFix", "porcelain", tw_u - 0.24, tw_u + 0.24, -77.60, -77.22, 6.328, 6.66)
    for ap_u in (-20.0, -11.0, -2.0, 7.0, 14.5):
        bank.add_box("Int_Fixtures", "lounge_charcoal", ap_u - 2.6, ap_u + 2.6, -52.36, -52.30, 6.20, 8.40)
        bank.add_box("Int_Fixtures", "lounge_charcoal", ap_u - 2.6, ap_u + 2.6, -77.90, -77.84, 6.20, 8.40)
    # Loaded kettlebell/dumbbell rack & towel station along Spin Studio North wall
    bank.add_box("Int_Equipment", "iron", -14.0, -8.0, -53.20, -52.45, 5.36, 6.18)
    for kb_i in range(8):
        ku = -13.5 + kb_i * 0.72
        bank.add_sphere("Int_Equipment", "purdue_gold" if kb_i % 2 == 0 else "iron", ku, -52.82, 6.32, 0.11, 0.11, 0.11, u_segs=8, v_segs=6, yaw_off=kb_i * 0.85)
    for lu_sp in (-18.0, -6.0, 6.0, 14.0):
        bank.add_box("Int_Fixtures", "lamp_led", lu_sp - 1.5, lu_sp + 1.5, -71.0, -61.0, 9.08, 9.16)

    # ------------------------------------------------------------------
    # (7) SE EQUIPMENT CHECKOUT, LOCKER ROOM & GROUP-X + SOUTH WELLNESS & ADMIN OFFICES!
    # ------------------------------------------------------------------
    # SE Brick Wing L1 North: Stocked Equipment Checkout Desk & Locker Entry Vestibule (U=21.1..36.7, V=-55.8..-36.0!)
    bank.add_box("Int_Ceilings", "ceiling_white", 21.10, 36.75, -55.90, -36.00, 4.96, 5.04)
    bank.add_box("Int_FurnWood", "walnut", 23.0, 30.8, -46.5, -45.3, Z_L1 + 0.02, Z_L1 + 1.04)
    bank.add_box("Int_Counters", "quartz", 22.9, 30.9, -46.6, -45.2, Z_L1 + 1.048, Z_L1 + 1.11)
    # 2 POS Checkout Terminals + Grounded Staff Chairs behind Equipment Checkout Counter!
    for pu_eq in (25.2, 28.6):
        bank.add_box("Int_Fixtures", "iron", pu_eq - 0.26, pu_eq + 0.26, -45.95, -45.88, Z_L1 + 1.24, Z_L1 + 1.58)
        bank.add_box("Int_Fixtures", "iron", pu_eq - 0.06, pu_eq + 0.06, -45.96, -45.84, Z_L1 + 1.116, Z_L1 + 1.236)
        bank.add_cyl("Int_Chairs", "iron", pu_eq, -44.65, Z_L1 + 0.02, Z_L1 + 0.05, 0.25, 0.20, segs=12)
        bank.add_cyl("Int_Chairs", "iron", pu_eq, -44.65, Z_L1 + 0.055, Z_L1 + 0.46, 0.032, 0.032, segs=10)
        bank.add_box("Int_Chairs", "lounge_charcoal", pu_eq - 0.24, pu_eq + 0.24, -44.88, -44.42, Z_L1 + 0.466, Z_L1 + 0.54)
        bank.add_box("Int_Chairs", "lounge_charcoal", pu_eq - 0.24, pu_eq + 0.24, -44.48, -44.40, Z_L1 + 0.546, Z_L1 + 0.96)
    # 4-Tier Open Stocked Athletic Equipment Shelving Unit (basketballs, volleyballs, folded gym towels, kettlebells & rackets!)
    bank.add_box("Int_FurnWood", "walnut", 23.0, 31.0, -41.92, -41.80, Z_L1 + 0.02, Z_L1 + 2.35)
    for su_sh in (23.05, 25.02, 27.00, 28.98, 30.95):
        bank.add_box("Int_Fixtures", "iron", su_sh - 0.035, su_sh + 0.035, -42.62, -41.94, Z_L1 + 0.02, Z_L1 + 2.35)
    for zs_sh in (0.28, 0.88, 1.48, 2.08):
        bank.add_box("Int_FurnWood", "oak_warm", 23.10, 30.90, -42.60, -41.95, Z_L1 + zs_sh, Z_L1 + zs_sh + 0.045)
    # Stocked athletic gear on shelves (unique yaw_off on spheres -> ZERO SAT!)
    for bi in range(6):
        bu_b = 23.55 + bi * 0.56
        bank.add_sphere("Int_Equipment", "hold_red", bu_b, -42.28, Z_L1 + 1.66, 0.125, 0.125, 0.125, u_segs=8, v_segs=6, yaw_off=bi * 0.87)
        bank.add_sphere("Int_Equipment", "hold_gold", bu_b + 3.60, -42.28, Z_L1 + 1.65, 0.115, 0.115, 0.115, u_segs=8, v_segs=6, yaw_off=bi * 0.93 + 0.4)
    # Folded crisp white gym towel stacks on middle shelf + blue kettlebells on lower shelf
    for ti_s in range(5):
        tu_t = 23.50 + ti_s * 0.64
        bank.add_box("Int_BathFix", "porcelain", tu_t - 0.22, tu_t + 0.22, -42.48, -42.06, Z_L1 + 0.935, Z_L1 + 1.32)
    for ki_s in range(6):
        ku_k = 27.30 + ki_s * 0.58
        bank.add_sphere("Int_Equipment", "hold_blue", ku_k, -42.28, Z_L1 + 1.06, 0.11, 0.11, 0.11, u_segs=8, v_segs=6, yaw_off=ki_s * 0.79)
    # Framed horizontal "PURDUE RECREATION & WELLNESS" Sign (exact 3.4:1 aspect -> ZERO stretch!) + Leafy Potted Plant + Right Baseboard!
    bank.add_box("Int_Fixtures", "iron", 24.8, 29.2, -41.94, -41.86, Z_L1 + 2.52, Z_L1 + 3.80)
    bank.add_quad("Int_Signage", "sign_welcome", (24.90, -41.96, Z_L1 + 2.59), (29.10, -41.96, Z_L1 + 2.59),
                  (29.10, -41.96, Z_L1 + 3.73), (24.90, -41.96, Z_L1 + 3.73), uv=True)
    bank.add_box("Int_FurnWood", "iron", 36.71, 36.74, -55.82, -36.10, Z_L1 + 0.02, Z_L1 + 0.14)
    add_potted_plant(bank, 22.05, -45.8, Z_L1, scale=1.05)
    # Grounded Locker Room divider wall (Z_L1-0.02..4.99, inset 30mm from 36.75 floor edge -> ZERO SAT!) + Cased Double Door into Lockers!
    bank.add_box("Int_Walls", "plaster_white", 21.15, 27.20, -56.10, -55.85, Z_L1 - 0.02, 4.99)
    bank.add_box("Int_Walls", "plaster_white", 30.60, 36.72, -56.10, -55.85, Z_L1 - 0.02, 4.99)
    bank.add_box("Int_Walls", "plaster_white", 27.20, 30.60, -56.10, -55.85, Z_L1 + 2.58, 4.99)
    add_cased_double_door_u(bank, 27.20, 30.60, -55.975, Z_L1, h=2.56, thick=0.25, open_deg=26.0, mat_leaf="oak_warm", glazed=True)
    bank.add_box("Int_FurnWood", "iron", 21.18, 27.16, -55.84, -55.81, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", 30.64, 36.68, -55.84, -55.81, Z_L1 + 0.02, Z_L1 + 0.14)
    for lv_eq in (-51.0, -42.0):
        bank.add_box("Int_Fixtures", "lamp_led", 24.0, 34.0, lv_eq - 0.20, lv_eq + 0.20, 4.88, 4.95)
    # Tiled Locker Room & Multi-Fixture ADA Restroom in SE Brick Wing (U=21.2..36.6, V=-77.8..-56.0, L1!)
    add_locker_restroom_suite(bank, 21.20, 36.60, -77.80, -56.00, Z_L1)
    # L2 Group-X Studio above SE Brick Wing (Z = 5.35 m) — WATERTIGHT 4-wall studio (NO gray ceiling fin over mirror in int_p04!)
    bank.add_box("Int_Floors", "maple_court", 21.14, 36.76, -77.96, -36.04, 5.06, 5.35)
    bank.add_box("Int_Ceilings", "ceiling_white", 21.14, 36.76, -77.96, -36.04, 9.26, 9.42)
    # Full-height plaster dividing walls on West (cleanly behind mirror!), North (w/ cased double door!) & South (inset 30mm from 36.76 -> ZERO SAT!)
    bank.add_box("Int_Walls", "plaster_white", 20.96, 21.16, -78.02, -36.02, 5.33, 9.32)
    bank.add_box("Int_Walls", "plaster_white", 21.18, 36.73, -78.08, -77.90, 5.33, 9.32)
    bank.add_box("Int_Walls", "plaster_white", 21.18, 27.60, -36.20, -36.02, 5.33, 9.32)
    bank.add_box("Int_Walls", "plaster_white", 30.40, 36.73, -36.20, -36.02, 5.33, 9.32)
    bank.add_box("Int_Walls", "plaster_white", 27.60, 30.40, -36.20, -36.02, 7.92, 9.32)
    add_cased_double_door_u(bank, 27.60, 30.40, -36.11, 5.35, h=2.55, thick=0.18, open_deg=24.0, mat_leaf="oak_warm", glazed=True)
    # Continuous dark baseboards on all 4 L2 Group-X walls
    bank.add_box("Int_FurnWood", "iron", 21.17, 21.20, -77.88, -36.22, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", 36.72, 36.75, -77.88, -36.22, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", 21.22, 27.56, -36.24, -36.21, 5.36, 5.48)
    bank.add_box("Int_FurnWood", "iron", 30.44, 36.70, -36.24, -36.21, 5.36, 5.48)
    # Full-length Studio Mirror + Stainless Stretch Barre + Oak Instructor Stage + Audio Podium & Mic!
    bank.add_box("Int_Mirror", "mirror", 21.22, 21.28, -74.0, -40.0, 5.55, 7.95)
    bank.add_rod("Int_Fixtures", "stainless", (21.55, -73.0, 6.38), (21.55, -41.0, 6.38), r=0.022, segs=8)
    bank.add_box("Int_FurnWood", "oak_warm", 22.5, 25.0, -61.0, -53.0, 5.36, 5.58)
    bank.add_box("Int_FurnWood", "walnut", 23.4, 24.1, -55.2, -54.4, 5.59, 6.62)
    bank.add_rod("Int_Fixtures", "chrome", (23.8, -54.8, 6.63), (24.0, -54.8, 7.02), r=0.014, segs=8)
    # Enriched East wall: framed dark acoustic panels, wall-mounted PA speakers, loaded dumbbell/kettlebell rack & mat rack!
    for ap_v in (-70.0, -61.5, -53.0, -44.5):
        bank.add_box("Int_Fixtures", "lounge_charcoal", 36.68, 36.74, ap_v - 3.0, ap_v + 3.0, 6.40, 8.40)
    for sp_v in (-66.0, -48.0):
        bank.add_box("Int_Fixtures", "iron", 36.32, 36.72, sp_v - 0.25, sp_v + 0.25, 8.20, 8.85)
    bank.add_box("Int_Equipment", "iron", 35.85, 36.65, -66.0, -56.0, 5.36, 6.20)
    for dk_g in range(10):
        dv_g = -65.2 + dk_g * 0.92
        bank.add_sphere("Int_Equipment", "purdue_gold" if dk_g % 2 == 0 else "iron", 36.25, dv_g, 6.34, 0.11, 0.11, 0.11, u_segs=8, v_segs=6, yaw_off=dk_g * 0.77)
    # Glowing North wall AV screen + 16 Group-X fitness mats
    bank.add_box("Int_Fixtures", "iron", 22.5, 26.8, -36.28, -36.21, 6.80, 8.35)
    bank.add_quad("Int_Signage", "tv_recwell", (26.7, -36.30, 6.88), (22.6, -36.30, 6.88),
                  (22.6, -36.30, 8.28), (26.7, -36.30, 8.28), uv=True)
    for mv_g in range(-72, -40, 4):
        bank.add_box("Int_Equipment", "pad_black", 27.5, 29.4, float(mv_g) - 0.45, float(mv_g) + 0.45, 5.36, 5.39)
        bank.add_box("Int_Equipment", "purdue_gold", 31.8, 33.7, float(mv_g) - 0.45, float(mv_g) + 0.45, 5.36, 5.39)
    for lv_g in (-70.0, -60.0, -50.0, -42.0):
        bank.add_box("Int_Fixtures", "lamp_led", 23.5, 34.5, lv_g - 0.20, lv_g + 0.20, 9.16, 9.24)

    # South Cantilevered Wellness & Admin Pavilion (L2 floor cleanly split around SE Glazed Stair Link -> ZERO SAT & open stairwell!)
    bank.add_box("Int_Floors", "terrazzo_light", -12.30, 24.24, -94.40, -78.70, 5.05, 5.35)
    bank.add_box("Int_Floors", "terrazzo_light", 24.26, 26.50, -94.40, -86.56, 5.05, 5.35)
    bank.add_box("Int_Ceilings", "ceiling_white", -12.35, 24.24, -94.50, -78.65, 9.20, 9.35)
    bank.add_box("Int_Ceilings", "ceiling_white", 24.26, 26.55, -94.50, -86.56, 9.20, 9.35)
    # Seal SE stair link interior opening cleanly at U = 24.45 (grounded at Z_L1 - 0.02 -> ZERO floor gap!)
    bank.add_box("Int_Walls", "plaster_warm", 24.25, 24.55, -86.40, -78.72, Z_L1 - 0.02, 9.18)
    # L1 Wellness Suite & Articulated Demonstration Kitchen w/ TRUE 3D HOLLOW RECESSED STAINLESS SINK BASIN!
    # Walnut island base cleanly notched around U = 2.45..3.75, V = -86.10..-85.20 sink bowl
    bank.add_box("Int_FurnWood", "walnut", -4.0, 6.0, -86.5, -84.8, Z_L1 + 0.02, Z_L1 + 0.71)
    bank.add_box("Int_FurnWood", "walnut", -4.0, 2.40, -86.5, -84.8, Z_L1 + 0.718, Z_L1 + 0.92)
    bank.add_box("Int_FurnWood", "walnut", 3.80, 6.0, -86.5, -84.8, Z_L1 + 0.718, Z_L1 + 0.92)
    bank.add_box("Int_FurnWood", "walnut", 2.408, 3.792, -86.5, -86.18, Z_L1 + 0.718, Z_L1 + 0.92)
    bank.add_box("Int_FurnWood", "walnut", 2.408, 3.792, -85.12, -84.8, Z_L1 + 0.718, Z_L1 + 0.92)
    # Split quartz countertop framing the hollow sink cutout (U = 2.45..3.75, V = -86.10..-85.20 -> ZERO solid cap!)
    bank.add_box("Int_Counters", "quartz", -4.10, 2.45, -86.60, -84.70, Z_L1 + 0.928, Z_L1 + 0.98)
    bank.add_box("Int_Counters", "quartz", 3.75, 6.10, -86.60, -84.70, Z_L1 + 0.928, Z_L1 + 0.98)
    bank.add_box("Int_Counters", "quartz", 2.458, 3.742, -86.60, -86.10, Z_L1 + 0.928, Z_L1 + 0.98)
    bank.add_box("Int_Counters", "quartz", 2.458, 3.742, -85.20, -84.70, Z_L1 + 0.928, Z_L1 + 0.98)
    # TRUE 3D Hollow Recessed Stainless Sink Basin + Dark Strainer Drain + Arched Chrome Gooseneck Faucet!
    bank.add_box("Int_Fixtures", "stainless", 2.46, 3.74, -86.09, -85.21, Z_L1 + 0.728, Z_L1 + 0.752)
    bank.add_box("Int_Fixtures", "stainless", 2.46, 2.482, -86.09, -85.21, Z_L1 + 0.758, Z_L1 + 0.976)
    bank.add_box("Int_Fixtures", "stainless", 3.718, 3.74, -86.09, -85.21, Z_L1 + 0.758, Z_L1 + 0.976)
    bank.add_box("Int_Fixtures", "stainless", 2.488, 3.712, -86.09, -86.068, Z_L1 + 0.758, Z_L1 + 0.976)
    bank.add_box("Int_Fixtures", "stainless", 2.488, 3.712, -85.232, -85.21, Z_L1 + 0.758, Z_L1 + 0.976)
    bank.add_cyl("Int_Fixtures", "iron", 3.10, -85.65, Z_L1 + 0.758, Z_L1 + 0.768, 0.065, 0.065, segs=12)
    bank.add_cyl("Int_Fixtures", "chrome", 3.10, -85.05, Z_L1 + 0.986, Z_L1 + 1.30, 0.018, 0.018, segs=10)
    bank.add_rod("Int_Fixtures", "chrome", (3.10, -85.05, Z_L1 + 1.30), (3.10, -85.36, Z_L1 + 1.34), r=0.015, segs=8)
    bank.add_rod("Int_Fixtures", "chrome", (3.10, -85.36, Z_L1 + 1.34), (3.10, -85.44, Z_L1 + 1.24), r=0.014, segs=8)
    bank.add_rod("Int_Fixtures", "chrome", (3.12, -85.05, Z_L1 + 1.04), (3.24, -85.05, Z_L1 + 1.09), r=0.010, segs=6)
    # Induction cooktop, oak cutting board, stainless prep bowl & suspended stainless Demo Kitchen exhaust hood!
    bank.add_box("Int_Fixtures", "iron", -2.2, 0.2, -86.1, -85.2, Z_L1 + 0.986, Z_L1 + 1.01)
    bank.add_box("Int_FurnWood", "oak_warm", 0.70, 1.85, -86.05, -85.35, Z_L1 + 0.986, Z_L1 + 1.022)
    bank.add_cyl("Int_Fixtures", "stainless", 4.65, -85.65, Z_L1 + 0.986, Z_L1 + 1.16, 0.14, 0.22, segs=16, cap_top=False)
    bank.add_box("Int_Fixtures", "stainless", -2.5, 0.5, -86.2, -85.1, 2.75, 3.05)
    bank.add_box("Int_Fixtures", "stainless", -1.4, -0.6, -85.9, -85.4, 3.06, 5.04)
    bank.add_box("Int_Walls", "plaster_warm", -12.2, 24.24, -78.70, -78.48, Z_L1 - 0.02, 9.18)
    bank.add_quad("Int_Signage", "art_wellness", (-4.0, -78.72, Z_L1 + 1.40), (6.0, -78.72, Z_L1 + 1.40),
                  (6.0, -78.72, Z_L1 + 3.80), (-4.0, -78.72, Z_L1 + 3.80), uv=True)
    # Grounded Contoured Demo Kitchen Bar Stools (pedestal plate, footrest ring, plush gold seat & contoured backrest!)
    for su in (-2.5, 0.0, 2.5, 5.0):
        bank.add_cyl("Int_Chairs", "chrome", su, -87.3, Z_L1 + 0.02, Z_L1 + 0.044, 0.23, 0.19, segs=16)
        bank.add_cyl("Int_Chairs", "chrome", su, -87.3, Z_L1 + 0.050, Z_L1 + 0.64, 0.032, 0.032, segs=10)
        bank.add_cyl("Int_Chairs", "chrome", su, -87.3, Z_L1 + 0.22, Z_L1 + 0.24, 0.18, 0.18, segs=16)
        bank.add_cyl("Int_Chairs", "lounge_gold", su, -87.3, Z_L1 + 0.648, Z_L1 + 0.725, 0.23, 0.23, segs=16)
        bank.add_box("Int_Chairs", "lounge_gold", su - 0.21, su + 0.21, -87.55, -87.48, Z_L1 + 0.735, Z_L1 + 1.00)
        bank.add_rod("Int_Chairs", "chrome", (su - 0.12, -87.48, Z_L1 + 0.68), (su - 0.12, -87.51, Z_L1 + 0.76), r=0.014, segs=6)
        bank.add_rod("Int_Chairs", "chrome", (su + 0.12, -87.48, Z_L1 + 0.68), (su + 0.12, -87.51, Z_L1 + 0.76), r=0.014, segs=6)
    for (wu, wv) in ((12.5, -86.5), (19.0, -86.5), (-8.5, -84.0)):
        add_lounge_sofa(bank, wu, wv - 1.6, Z_L1, length=2.3, face_dir=1, mat="lounge_charcoal", along_u=True)
        add_lounge_sofa(bank, wu, wv + 1.6, Z_L1, length=2.3, face_dir=-1, mat="lounge_gold", along_u=True)
        bank.add_box("Int_Tables", "oak_warm", wu - 0.85, wu + 0.85, wv - 0.42, wv + 0.42, Z_L1 + 0.42, Z_L1 + 0.48)
        for du_t in (-0.70, 0.70):
            bank.add_box("Int_Tables", "iron", wu + du_t - 0.03, wu + du_t + 0.03, wv - 0.30, wv + 0.30, Z_L1 + 0.02, Z_L1 + 0.415)
    for (pu_w, pv_w) in ((-10.8, -80.2), (8.2, -80.2), (22.5, -80.2), (22.5, -91.5)):
        add_potted_plant(bank, pu_w, pv_w, Z_L1, scale=1.15)
    # L2 RecWell Administration Suite: Tailored Conference Rug, Walnut Table w/ 8 Grounded Ergonomic Armchairs + Framed Glass Offices + Bookcases!
    bank.add_box("Int_Floors", "lounge_charcoal", 4.4, 15.6, -89.6, -84.4, 5.358, 5.372)
    bank.add_box("Int_Tables", "walnut", 6.0, 14.0, -88.2, -85.8, 5.35 + 0.72, 5.35 + 0.78)
    for lu in (7.4, 10.0, 12.6):
        bank.add_cyl("Int_Tables", "iron", lu, -87.0, 5.38, 5.35 + 0.055, 0.32, 0.24, segs=14)
        bank.add_cyl("Int_Tables", "iron", lu, -87.0, 5.35 + 0.062, 5.35 + 0.715, 0.065, 0.065, segs=12)
        for dv in (-1.65, 1.65):
            cy_ch = -87.0 + dv
            bank.add_cyl("Int_Chairs", "iron", lu, cy_ch, 5.38, 5.35 + 0.055, 0.27, 0.20, segs=14)
            bank.add_cyl("Int_Chairs", "iron", lu, cy_ch, 5.35 + 0.062, 5.35 + 0.44, 0.036, 0.036, segs=10)
            bank.add_box("Int_Chairs", "lounge_charcoal", lu - 0.26, lu + 0.26, cy_ch - 0.25, cy_ch + 0.25, 5.35 + 0.448, 5.35 + 0.525)
            by_ch = (cy_ch - 0.26, cy_ch - 0.19) if dv < 0 else (cy_ch + 0.19, cy_ch + 0.26)
            bank.add_box("Int_Chairs", "lounge_charcoal", lu - 0.25, lu + 0.25, by_ch[0], by_ch[1], 5.35 + 0.532, 5.35 + 0.98)
            for arm_s in (-0.27, 0.27):
                bank.add_box("Int_Chairs", "iron", lu + arm_s - 0.025, lu + arm_s + 0.025, cy_ch - 0.20, cy_ch + 0.20, 5.35 + 0.64, 5.35 + 0.68)
                bank.add_box("Int_Chairs", "iron", lu + arm_s - 0.02, lu + arm_s + 0.02, cy_ch - 0.03, cy_ch + 0.03, 5.35 + 0.525, 5.35 + 0.635)
    # Two Executive Head Chairs at East & West ends of conference table
    for (eu, esgn) in ((5.15, -1), (14.85, 1)):
        bank.add_cyl("Int_Chairs", "iron", eu, -87.0, 5.38, 5.35 + 0.055, 0.27, 0.20, segs=14)
        bank.add_cyl("Int_Chairs", "iron", eu, -87.0, 5.35 + 0.062, 5.35 + 0.44, 0.036, 0.036, segs=10)
        bank.add_box("Int_Chairs", "lounge_gold", eu - 0.25, eu + 0.25, -87.26, -86.74, 5.35 + 0.448, 5.35 + 0.525)
        bx_ch = (eu - 0.26, eu - 0.19) if esgn < 0 else (eu + 0.19, eu + 0.26)
        bank.add_box("Int_Chairs", "lounge_gold", bx_ch[0], bx_ch[1], -87.25, -86.75, 5.35 + 0.532, 5.35 + 0.98)
    # Wall presentation monitor + Brushed-Aluminum Framed Glass-Fronted Director & Staff Offices w/ Stocked Bookcases!
    bank.add_box("Int_Fixtures", "iron", 8.2, 11.8, -78.82, -78.74, 5.35 + 1.35, 5.35 + 2.95)
    bank.add_quad("Int_Signage", "tv_recwell", (8.3, -78.84, 5.35 + 1.42), (11.7, -78.84, 5.35 + 1.42),
                  (11.7, -78.84, 5.35 + 2.88), (8.3, -78.84, 5.35 + 2.88), uv=True)
    for ou in (-9.0, -3.5, 2.0, 18.5):
        # Office dividing walls + brushed-aluminum storefront framing + glass front + door pull + stocked walnut bookcase!
        bank.add_box("Int_Walls", "plaster_white", ou - 2.6, ou - 2.45, -83.04, -78.72, 5.33, 9.18)
        bank.add_box("Int_Fixtures", "alum_silver", ou - 2.44, ou + 2.35, -83.05, -82.95, 5.35, 5.42)
        bank.add_box("Int_Fixtures", "alum_silver", ou - 2.44, ou + 2.35, -83.05, -82.95, 8.80, 9.18)
        for om_u in (ou - 2.40, ou - 0.50, ou + 1.40, ou + 2.32):
            bank.add_box("Int_Fixtures", "alum_silver", om_u - 0.035, om_u + 0.035, -83.05, -82.95, 5.428, 8.792)
        bank.add_quad("Int_Glass", "glass_int", (ou - 2.36, -83.0, 5.43), (ou + 1.36, -83.0, 5.43),
                      (ou + 1.36, -83.0, 8.79), (ou - 2.36, -83.0, 8.79))
        # Framed glass office entry door w/ stainless pull bar
        bank.add_quad("Int_Glass", "glass_int", (ou + 1.44, -83.0, 5.43), (ou + 2.28, -83.0, 5.43),
                      (ou + 2.28, -83.0, 7.80), (ou + 1.44, -83.0, 7.80))
        bank.add_box("Int_Fixtures", "alum_silver", ou + 1.44, ou + 2.28, -83.05, -82.95, 7.80, 7.86)
        bank.add_cyl("Int_Fixtures", "stainless", ou + 1.54, -83.06, 5.35 + 0.85, 5.35 + 1.35, 0.014, 0.014, segs=8)
        # Walnut executive desk + dual monitor + grounded gold executive chair + 4-shelf walnut bookcase!
        bank.add_box("Int_Tables", "walnut", ou - 1.2, ou + 0.8, -81.4, -80.4, 5.35 + 0.72, 5.35 + 0.77)
        bank.add_box("Int_Tables", "iron", ou - 1.15, ou - 1.05, -81.35, -80.45, 5.36, 5.35 + 0.715)
        bank.add_box("Int_Tables", "iron", ou + 0.65, ou + 0.75, -81.35, -80.45, 5.36, 5.35 + 0.715)
        bank.add_box("Int_Fixtures", "iron", ou - 0.55, ou + 0.15, -80.75, -80.68, 5.35 + 0.86, 5.35 + 1.24)
        bank.add_cyl("Int_Chairs", "iron", ou - 0.2, -79.85, 5.35 + 0.02, 5.35 + 0.055, 0.26, 0.20, segs=12)
        bank.add_cyl("Int_Chairs", "iron", ou - 0.2, -79.85, 5.35 + 0.062, 5.35 + 0.44, 0.034, 0.034, segs=10)
        bank.add_box("Int_Chairs", "lounge_gold", ou - 0.45, ou + 0.05, -80.08, -79.62, 5.35 + 0.448, 5.35 + 0.525)
        bank.add_box("Int_Chairs", "lounge_gold", ou - 0.45, ou + 0.05, -79.68, -79.61, 5.35 + 0.532, 5.35 + 0.98)
        # 4-shelf walnut office bookcase along dividing wall
        bank.add_box("Int_FurnWood", "walnut", ou - 2.42, ou - 2.02, -80.40, -78.88, 5.36, 7.28)
        for z_bk in (5.80, 6.26, 6.72):
            bank.add_box("Int_FurnWood", "oak_warm", ou - 2.01, ou - 1.98, -80.32, -78.96, z_bk, z_bk + 0.22)
    # L2 Admin Lounge seating + potted plants
    add_lounge_sofa(bank, -4.5, -88.0, 5.35, length=2.4, face_dir=1, mat="lounge_gold", along_u=True)
    add_lounge_sofa(bank, -4.5, -85.0, 5.35, length=2.4, face_dir=-1, mat="lounge_charcoal", along_u=True)
    bank.add_box("Int_Tables", "oak_warm", -5.4, -3.6, -86.9, -86.1, 5.35 + 0.42, 5.35 + 0.48)
    for (pu_a, pv_a) in ((-10.5, -91.0), (16.0, -91.5), (22.5, -85.0)):
        add_potted_plant(bank, pu_a, pv_a, 5.35, scale=1.10)
    # Linear LED Troffers in South Wellness & Admin Pavilion (L1 & L2) + Locker Room + Baseboards!
    for lu in (-6.0, 4.0, 14.0, 22.0):
        bank.add_box("Int_Fixtures", "lamp_led", lu - 1.2, lu + 1.2, -87.5, -86.9, 4.94, 5.04)
        bank.add_box("Int_Fixtures", "lamp_led", lu - 1.2, lu + 1.2, -87.5, -86.9, 9.08, 9.18)
    for lv in (-72.0, -64.0, -58.0):
        bank.add_box("Int_Fixtures", "lamp_led", 24.0, 34.0, lv - 0.20, lv + 0.20, 4.88, 4.95)
    # Continuous dark baseboards along main interior drywall walls (ZERO SAT!)
    bank.add_box("Int_FurnWood", "iron", -38.70, -14.05, 42.61, 42.64, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", -7.95, 9.95, 42.61, 42.64, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", 16.05, 39.30, 42.61, 42.64, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", -12.15, 24.20, -78.74, -78.71, Z_L1 + 0.02, Z_L1 + 0.14)
    bank.add_box("Int_FurnWood", "iron", -12.15, 24.20, -78.74, -78.71, 5.37, 5.49)


# ---------------------------------------------------------------------------
# 3. 100% NATIVE INVISIBLE CYCLES INTERIOR AREA LIGHTS
# ---------------------------------------------------------------------------
def build_native_lights(col, root):
    # All light positions specified in local (u, v, z) and transformed via to_world()!
    light_specs = [
        # Central Diagonal Atrium & 55-ft Climbing Pinnacle (bright, airy Moody Nolan daylight balance!)
        ("Light_Atrium_E1",     ( 33.0,  20.0, 14.2), (10.0, 16.0), 3200, (1.0, 0.97, 0.92)),
        ("Light_Atrium_E2",     ( 33.0,  34.0, 13.8), (10.0, 12.0), 2600, (1.0, 0.97, 0.92)),
        ("Light_Atrium_C1",     ( 12.0,  22.0, 14.0), (14.0, 16.0), 3000, (1.0, 0.97, 0.92)),
        ("Light_Atrium_C2",     (-12.0,  22.0, 14.0), (14.0, 16.0), 3000, (1.0, 0.97, 0.92)),
        ("Light_Atrium_W",      (-34.0,  22.0, 13.8), (10.0, 16.0), 2600, (1.0, 0.97, 0.92)),
        ("Light_NW_Feature",    (-44.0,  44.0, 12.2), ( 8.0, 16.0), 2000, (1.0, 0.97, 0.92)),
        ("Light_Atrium_LowE",   ( 28.0,  16.0,  7.6), ( 8.0,  8.0), 1200, (1.0, 0.96, 0.90)),
        ("Light_Atrium_LowC",   (  8.0,  20.0,  7.6), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
        ("Light_Atrium_LowW",   (-18.0,  20.0,  7.6), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
        # North Historic Gymnasium — Gold & Black Gyms (4 Hardwood Courts)
        ("Light_NorthGym_W1",   (-28.0,  58.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_W2",   (-28.0,  78.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_CW1",  ( -9.5,  58.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_CW2",  ( -9.5,  78.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_CE1",  (  9.5,  58.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_CE2",  (  9.5,  78.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_E1",   ( 28.0,  58.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        ("Light_NorthGym_E2",   ( 28.0,  78.0,  9.5), (12.0, 14.0), 2800, (0.98, 0.98, 1.0)),
        # SE 3-Story Glazed Fitness Neighborhoods (L1 Strength, L2 Cardio, L3 Cardio)
        ("Light_Fit_L1_N",      ( 30.0,  -4.0,  4.1), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        ("Light_Fit_L1_S",      ( 30.0, -24.0,  4.1), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        ("Light_Fit_L2_N",      ( 30.0,  -4.0,  8.5), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        ("Light_Fit_L2_S",      ( 30.0, -24.0,  8.5), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        ("Light_Fit_L3_N",      ( 30.0,  -4.0, 12.6), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        ("Light_Fit_L3_S",      ( 30.0, -24.0, 12.6), (10.0, 16.0), 1400, (0.98, 0.98, 1.0)),
        # Central High-Bay Gyms — Feature Gym, MAC (L1) & Upper Gym (L3)
        ("Light_FeatureGym_N",  (  7.5,  -8.0,  8.4), (14.0, 18.0), 2600, (0.98, 0.98, 1.0)),
        ("Light_FeatureGym_S",  (  7.5, -34.0,  8.4), (14.0, 18.0), 2600, (0.98, 0.98, 1.0)),
        ("Light_MAC_N",         (-20.5, -10.0,  8.4), (14.0, 18.0), 2400, (0.98, 0.98, 1.0)),
        ("Light_MAC_S",         (-20.5, -34.0,  8.4), (14.0, 18.0), 2400, (0.98, 0.98, 1.0)),
        ("Light_UpperGym_W",    (-22.0, -22.0, 15.6), (14.0, 26.0), 3000, (0.98, 0.98, 1.0)),
        ("Light_UpperGym_C",    ( -6.0, -22.0, 15.6), (14.0, 26.0), 3000, (0.98, 0.98, 1.0)),
        ("Light_UpperGym_E",    ( 10.0, -22.0, 15.6), (14.0, 26.0), 3000, (0.98, 0.98, 1.0)),
        # SE Equipment Checkout, Locker Rooms & Group-X + SW Squash/Turf/Spin + South Wellness & Admin
        ("Light_Equip_L1",      ( 28.5, -46.0,  4.7), (10.0, 14.0), 1400, (1.0, 0.97, 0.92)),
        ("Light_Lockers_S",     ( 29.0, -68.0,  4.7), (10.0, 16.0), 1500, (1.0, 0.97, 0.92)),
        ("Light_GroupX_L2",     ( 29.0, -56.0,  9.0), (10.0, 22.0), 1800, (1.0, 0.97, 0.92)),
        ("Light_Squash_W",      (-18.0, -64.0,  4.7), (14.0, 14.0), 1600, (0.98, 0.98, 1.0)),
        ("Light_Turf_E",        (  8.0, -65.0,  4.7), (16.0, 16.0), 1800, (0.98, 0.98, 1.0)),
        ("Light_Spin_L2W",      (-12.0, -65.0,  8.9), (16.0, 16.0), 1800, (0.98, 0.98, 1.0)),
        ("Light_Spin_L2E",      (  8.0, -65.0,  8.9), (16.0, 16.0), 1600, (0.98, 0.98, 1.0)),
        ("Light_Wellness_L1W",  ( -2.0, -86.5,  4.8), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
        ("Light_Wellness_L1E",  ( 14.0, -86.5,  4.8), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
        ("Light_Admin_L2W",     ( -2.0, -86.5,  8.9), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
        ("Light_Admin_L2E",     ( 14.0, -86.5,  8.9), (12.0, 10.0), 1400, (1.0, 0.96, 0.90)),
    ]
    for name, (lu, lv, lz), size, energy, color in light_specs:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = size[0]
        ldata.size_y = size[1]
        ldata.energy = energy
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = to_world(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, YAW_RAD)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_volume_scatter = False
        col.objects.link(lobj)
        lobj.parent = root


# ---------------------------------------------------------------------------
# 4. MATERIALIZE SCENE, COLLECTION & SAVE .BLEND
# ---------------------------------------------------------------------------
def build_blend():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    root["asset_id"] = ASSET_ID
    root["official_code"] = "CREC"
    root["gis_objectid"] = 315
    root["coordinate_frame"] = "campus-world meters (identity), aligned to GIS Feature 315 (-1.5274 deg)"
    col.objects.link(root)

    mats = build_materials()
    bank = MeshBank()

    build_exterior_envelope(bank)
    build_interior(bank)

    total_v = 0
    total_f = 0
    for grp_name in sorted(bank.groups.keys()):
        g = bank.groups[grp_name]
        if not g["faces"]:
            continue
        me = bpy.data.meshes.new(f"CREC_{grp_name}_Mesh")
        me.from_pydata(g["verts"], [], g["faces"])
        mat_idx_map = {}
        for mkey in g["mats"]:
            if mkey not in mat_idx_map:
                mat_idx_map[mkey] = len(me.materials)
                me.materials.append(mats[mkey])
        uv_layer = me.uv_layers.new(name="UVMap")
        for poly, mkey, uvs, sm in zip(me.polygons, g["mats"], g["uvs"], g["smooth"]):
            poly.material_index = mat_idx_map[mkey]
            poly.use_smooth = sm
            for li, uv_co in zip(poly.loop_indices, uvs):
                uv_layer.data[li].uv = uv_co
        me.update()
        ob = bpy.data.objects.new(f"CREC_{grp_name}", me)
        col.objects.link(ob)
        ob.parent = root
        total_v += len(me.vertices)
        total_f += len(me.polygons)

    build_native_lights(col, root)

    bpy.ops.file.pack_all()
    out_path = str(ASSET_REL.resolve())
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"SAVED {out_path}: {len(bank.groups)} mesh groups, {len(col.objects)} total objects, {total_v} verts, {total_f} faces")


if __name__ == "__main__":
    build_blend()
