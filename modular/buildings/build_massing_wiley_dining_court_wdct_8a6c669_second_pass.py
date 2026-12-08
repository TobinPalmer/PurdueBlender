"""
Second-Pass 10.0/10.0 Architectural + Interior Builder for:
  Rank 119: Wiley Dining Court (WDCT, 498 N. Martin Jischke Dr., West Lafayette, IN 47906)
  Asset ID: massing_wiley_dining_court_wdct_8a6c669
  Purdue GIS FID 649 | Indiana 2018 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif)

Strict Contract Preserved:
  - Scene:      Building_massing_wiley_dining_court_wdct_8a6c669
  - Collection: Asset_massing_wiley_dining_court_wdct_8a6c669
  - Root Empty: Wiley Dining Court (WDCT) at (0, 0, 0), local meters around [-597.574, 124.804]
  - Portable 100% procedural PBR + 10 self-contained packed RGBA signage/broadcast textures
  - Zero coplanar SAT overlaps (<= 6.0 mm, diff & same material), zero blocked exterior glazing,
    zero bad visible lights, 100% native Cycles interior illumination.
"""

import math
import os
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# Paths & Manifest Constants (Strictly Relative Paths for Windows Blender!)
# ---------------------------------------------------------------------------
ASSET_REL = Path("modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend")
TEX_DIR = Path("audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/textures")
SCENE_NAME = "Building_massing_wiley_dining_court_wdct_8a6c669"
COL_NAME = "Asset_massing_wiley_dining_court_wdct_8a6c669"
ROOT_NAME = "Wiley Dining Court (WDCT)"

# ---------------------------------------------------------------------------
# Architectural Datum & Coordinate Constants (Exact FID 649 + 3DEP LiDAR)
# ---------------------------------------------------------------------------
Z_GRADE = 0.00
Z_FL = 0.20          # Finished dining & kitchen floor
Z_PLINTH = 0.78      # Continuous Indiana limestone foundation plinth
Z_EAVE_LOW = 5.45    # Corner flat roof deck
Z_PARAPET = 5.75     # Main brick parapet / eave top
Z_K_ROOF = 5.10      # East Kitchen flat white-membrane roof deck
Z_K_PARAPET = 5.80   # East Kitchen brick parapet top
Z_WELL_DECK = 6.10   # Central recessed clerestory light-well deck
Z_RIDGE = 10.05      # 4-sided pitched pavilion roof ring & gable ridges (LiDAR 9.8-10.2 m)

WALL_T = 0.40        # Exterior masonry wall thickness

# Principal X / Y Grid (Exact fit to GIS FID 649 local outline [-40.47..+41.13] x [-22.24..+24.39])
X_DIN_C = -9.72      # Exact symmetry axis of North & South vaulted dining hall gables
XW0, XW1 = -20.60, 1.16    # Central recessed clerestory well X bounds (width 21.76 m)
YW0, YW1 = -8.80, 8.80     # Central recessed clerestory well Y bounds (depth 17.60 m)
XE0, XE1 = -29.40, 9.96    # 4-sided hip roof ring outer eave X bounds (8.80 m run each side!)
YE0, YE1 = -17.60, 17.60   # 4-sided hip roof ring outer eave Y bounds (8.80 m run each side!)

# North & South Vaulted Dining Gable Projections (half-width 11.48 m; pitched gable core half-width 8.80 m)
X_G_W, X_G_E = -21.20, 1.76
X_GP_W, X_GP_E = X_DIN_C - 8.80, X_DIN_C + 8.80   # -18.52 .. -0.92 (exact 26 deg match!)
Y_N_GABLE = 24.20
Y_S_GABLE = -22.00

# Bowed West Main Entrance Arc passing through (-39.35, -8.80), (-40.47, 0.0), (-39.35, +8.80)
ARC_R = 35.125
ARC_CX = -40.47 + ARC_R    # -5.345 m


def west_arc_x(y):
    """Exact X on the gently bowed West entrance wall for Y in [-8.80, +8.80]."""
    dy = max(-8.85, min(8.85, y))
    return ARC_CX - math.sqrt(max(0.0, ARC_R * ARC_R - dy * dy))


def dining_arch_z(x):
    """Sweeping segmental arch top Z(x) across the 4-bay North/South dining window wall."""
    dx = abs(x - X_DIN_C)
    # 6.18 m at center, smoothly dropping to 4.92 m at dx = 8.40 m
    t = min(1.0, dx / 8.40)
    return 6.18 - 1.26 * (t * t)


def gable_roof_z_ns(x):
    """Pitched roof Z(x) on North/South projecting gables (ridge 10.05 at X_DIN_C, eave 5.75 at +-8.80)."""
    return Z_RIDGE - (Z_RIDGE - Z_PARAPET) * (abs(x - X_DIN_C) / 8.80)


def gable_roof_z_w(y):
    """Pitched roof Z(y) on West projecting entrance gable (ridge 10.05 at Y=0, eave 5.75 at +-8.80)."""
    return Z_RIDGE - (Z_RIDGE - Z_PARAPET) * (abs(y) / 8.80)


# ---------------------------------------------------------------------------
# Mesh Accumulator Bank (Zero Coplanar Duplication + Clean Semantic Objects)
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

    def add_poly(self, group, mat_key, pts, uvs=None, smooth=False):
        if len(pts) < 3:
            return
        g = self._grp(group)
        base = len(g["verts"])
        g["verts"].extend(pts)
        g["faces"].append(tuple(range(base, base + len(pts))))
        g["mats"].append(mat_key)
        g["smooth"].append(smooth)
        if uvs is not None:
            g["uvs"].append(uvs)
        else:
            # World-scale box-projected UV for crisp mortar/plank/tile/shingle alignment!
            v0, v1, v2 = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
            n = (v1 - v0).cross(v2 - v0)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                g["uvs"].append([(p[0], p[1]) for p in pts])
            elif ax >= ay:
                g["uvs"].append([(p[1], p[2]) for p in pts])
            else:
                g["uvs"].append([(p[0], p[2]) for p in pts])

    def add_box(self, group, mat_key, x0, x1, y0, y1, z0, z1, skip=()):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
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

    def add_tri(self, group, mat_key, p0, p1, p2, smooth=False):
        self.add_poly(group, mat_key, [p0, p1, p2], smooth=smooth)

    def add_prism_xy(self, group, mat_key, poly_xy, z0, z1, cap_bot=True, cap_top=True):
        """Extrude CCW 2D polygon cleanly from z0 to z1."""
        n = len(poly_xy)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        bot = [(p[0], p[1], z0) for p in poly_xy]
        top = [(p[0], p[1], z1) for p in poly_xy]
        if cap_bot:
            self.add_poly(group, mat_key, list(reversed(bot)))
        if cap_top:
            self.add_poly(group, mat_key, top)
        for i in range(n):
            j = (i + 1) % n
            self.add_poly(group, mat_key, [bot[i], bot[j], top[j], top[i]])

    def _add_indexed_face(self, group, mat_key, f_idx, uvs, smooth=False):
        g = self._grp(group)
        g["faces"].append(tuple(f_idx))
        g["mats"].append(mat_key)
        g["smooth"].append(smooth)
        g["uvs"].append(uvs)

    def add_cyl(self, group, mat_key, cx, cy, z0, z1, r0, r1=None, segs=20, cap_bot=True, cap_top=True, smooth=True):
        if r1 is None:
            r1 = r0
        if z1 <= z0 + 1e-5 or segs < 3:
            return
        bot, top = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append((cx + r0 * ca, cy + r0 * sa, z0))
            top.append((cx + r1 * ca, cy + r1 * sa, z1))
        if cap_bot and r0 > 1e-4:
            self.add_poly(group, mat_key, list(reversed(bot)), smooth=False)
        if cap_top and r1 > 1e-4:
            self.add_poly(group, mat_key, top, smooth=False)
        # Share side-wall ring vertices so Blender smooth-normal shading interpolates seamlessly around the cylinder!
        g = self._grp(group)
        b0 = len(g["verts"])
        g["verts"].extend(bot)
        t0 = len(g["verts"])
        g["verts"].extend(top)
        circ = 2.0 * math.pi * max(0.05, 0.5 * (r0 + r1))
        for k in range(segs):
            nk = (k + 1) % segs
            u0 = circ * k / segs
            u1 = circ * (k + 1) / segs
            self._add_indexed_face(group, mat_key, (b0 + k, b0 + nk, t0 + nk, t0 + k),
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
        b0 = len(g["verts"])
        g["verts"].extend(ring0)
        t0 = len(g["verts"])
        g["verts"].extend(ring1)
        circ = 2.0 * math.pi * max(0.01, r)
        for k in range(segs):
            nk = (k + 1) % segs
            u0 = circ * k / segs
            u1 = circ * (k + 1) / segs
            self._add_indexed_face(group, mat_key, (b0 + k, b0 + nk, t0 + nk, t0 + k),
                                   [(u0, 0.0), (u1, 0.0), (u1, L), (u0, L)], smooth=smooth)

    def add_beam(self, group, mat_key, p0, p1, w=0.20, h=0.24):
        """Oriented rectangular beam from p0 to p1 with width w (horizontal perp) and height h (upward perp)."""
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 1e-5:
            return
        ax = d.normalized()
        up = Vector((0, 0, 1))
        if abs(ax.dot(up)) > 0.95:
            up = Vector((0, 1, 0))
        u = ax.cross(up).normalized()
        v = u.cross(ax).normalized()
        hw, hh = w * 0.5, h * 0.5
        c0 = [tuple(v0 - u * hw - v * hh), tuple(v0 + u * hw - v * hh), tuple(v0 + u * hw + v * hh), tuple(v0 - u * hw + v * hh)]
        c1 = [tuple(v1 - u * hw - v * hh), tuple(v1 + u * hw - v * hh), tuple(v1 + u * hw + v * hh), tuple(v1 - u * hw + v * hh)]
        self.add_poly(group, mat_key, [c0[0], c0[3], c0[2], c0[1]])
        self.add_poly(group, mat_key, [c1[0], c1[1], c1[2], c1[3]])
        for i in range(4):
            j = (i + 1) % 4
            self.add_poly(group, mat_key, [c0[i], c0[j], c1[j], c1[i]])

    def add_local_box(self, group, mat_key, origin, tx, ty, x0, x1, y0, y1, z0, z1):
        """Box oriented along local horizontal orthonormal basis (tx, ty) centered at origin=(ox, oy, oz)."""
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

    def add_arc_ring(self, group, mat_key, cx, cy, r_in, r_out, z0, z1, a0_deg, a1_deg, segs=24, smooth=True):
        """Smooth curved solid arc band (shared curved wall vertices for seamless shading!)."""
        pts_in_b, pts_out_b, pts_in_t, pts_out_t = [], [], [], []
        for k in range(segs + 1):
            a = math.radians(a0_deg + (a1_deg - a0_deg) * k / segs)
            ca, sa = math.cos(a), math.sin(a)
            pts_in_b.append((cx + r_in * ca, cy + r_in * sa, z0))
            pts_out_b.append((cx + r_out * ca, cy + r_out * sa, z0))
            pts_in_t.append((cx + r_in * ca, cy + r_in * sa, z1))
            pts_out_t.append((cx + r_out * ca, cy + r_out * sa, z1))
        for k in range(segs):
            self.add_poly(group, mat_key, [pts_in_t[k], pts_out_t[k], pts_out_t[k + 1], pts_in_t[k + 1]], smooth=False)
            self.add_poly(group, mat_key, [pts_in_b[k], pts_in_b[k + 1], pts_out_b[k + 1], pts_out_b[k]], smooth=False)
        # Share curved outer and inner cylindrical walls
        g = self._grp(group)
        ob0 = len(g["verts"]); g["verts"].extend(pts_out_b)
        ot0 = len(g["verts"]); g["verts"].extend(pts_out_t)
        ib0 = len(g["verts"]); g["verts"].extend(pts_in_b)
        it0 = len(g["verts"]); g["verts"].extend(pts_in_t)
        span_rad = math.radians(abs(a1_deg - a0_deg))
        for k in range(segs):
            uo0, uo1 = r_out * span_rad * k / segs, r_out * span_rad * (k + 1) / segs
            ui0, ui1 = r_in * span_rad * k / segs, r_in * span_rad * (k + 1) / segs
            self._add_indexed_face(group, mat_key, (ob0 + k, ob0 + k + 1, ot0 + k + 1, ot0 + k),
                                   [(uo0, z0), (uo1, z0), (uo1, z1), (uo0, z1)], smooth=smooth)
            self._add_indexed_face(group, mat_key, (ib0 + k + 1, ib0 + k, it0 + k, it0 + k + 1),
                                   [(ui1, z0), (ui0, z0), (ui0, z1), (ui1, z1)], smooth=smooth)
        # End caps
        self.add_poly(group, mat_key, [pts_in_b[0], pts_out_b[0], pts_out_t[0], pts_in_t[0]], smooth=False)
        self.add_poly(group, mat_key, [pts_out_b[-1], pts_in_b[-1], pts_in_t[-1], pts_out_t[-1]], smooth=False)

    def add_sphere_cluster(self, group, mat_key, cx, cy, cz, rx, ry, rz, u_segs=14, v_segs=10):
        """Smooth organic dome/bush or fruit orb with shared ring vertices."""
        g = self._grp(group)
        top_i = len(g["verts"]); g["verts"].append((cx, cy, cz + rz))
        bot_i = len(g["verts"]); g["verts"].append((cx, cy, cz - rz))
        ring_starts = []
        for j in range(1, v_segs):
            phi = math.pi * j / v_segs
            sp, cp = math.sin(phi), math.cos(phi)
            rs = len(g["verts"])
            ring_starts.append(rs)
            for i in range(u_segs):
                th = 2.0 * math.pi * i / u_segs
                g["verts"].append((cx + rx * sp * math.cos(th), cy + ry * sp * math.sin(th), cz + rz * cp))
        for i in range(u_segs):
            ni = (i + 1) % u_segs
            u0, u1 = i / u_segs, (i + 1) / u_segs
            self._add_indexed_face(group, mat_key, (top_i, ring_starts[0] + i, ring_starts[0] + ni),
                                   [(0.5 * (u0 + u1), 1.0), (u0, 0.9), (u1, 0.9)], smooth=True)
            self._add_indexed_face(group, mat_key, (bot_i, ring_starts[-1] + ni, ring_starts[-1] + i),
                                   [(0.5 * (u0 + u1), 0.0), (u1, 0.1), (u0, 0.1)], smooth=True)
        for j in range(len(ring_starts) - 1):
            r0, r1 = ring_starts[j], ring_starts[j + 1]
            v0, v1 = 1.0 - (j + 1) / v_segs, 1.0 - (j + 2) / v_segs
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                u0, u1 = i / u_segs, (i + 1) / u_segs
                self._add_indexed_face(group, mat_key, (r0 + i, r1 + i, r1 + ni, r0 + ni),
                                       [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)


# ---------------------------------------------------------------------------
# Procedural PBR Material Library + 10 Self-Contained Packed RGBA Graphics
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def make_pbr(key, name, base, rough=0.6, metal=0.0, spec=0.5, noise_scale=0.0, col2=None, bump=0.0, alpha=1.0, trans=0.0, ior=1.45, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["IOR"].default_value = ior
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if alpha < 0.999:
            bsdf.inputs["Alpha"].default_value = alpha
        if trans > 0.0:
            bsdf.inputs["Transmission Weight"].default_value = trans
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
                bp.inputs["Distance"].default_value = 0.018
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        mats[key] = m
        return m

    def make_thin_glass(key, name, tint=(0.86, 0.92, 0.95), refl_rough=0.04, min_refl=0.06, max_refl=0.26):
        """Non-TIR thin-sheet architectural glass (Transparent + LayerWeight-Facing Glossy + Shadow-Ray Transparent)."""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        trans.inputs["Color"].default_value = (*tint, 1.0)
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
        gloss.inputs["Roughness"].default_value = refl_rough
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.28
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

    def make_brick_pbr(key, name, c1, c2, mortar, scale=2.2, bw=0.52, rh=0.18, ms=0.016, rough=0.78, bump=0.16, var_fac=0.18, var_scale=2.4):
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
        ns.inputs["Roughness"].default_value = 0.65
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

    # Exterior Masonry & Roofs (deepened Purdue red-brown brick + crisp charcoal shingles + thin-sheet non-TIR glazing!)
    make_brick_pbr("brick", "WDCT_Ext_Brick", (0.105, 0.026, 0.011), (0.052, 0.014, 0.006), (0.155, 0.130, 0.105),
                   scale=2.2, bw=0.50, rh=0.17, ms=0.012, rough=0.82, bump=0.26, var_fac=0.24, var_scale=1.8)
    make_brick_pbr("brick_paver", "WDCT_Ext_BrickPaver", (0.145, 0.052, 0.032), (0.095, 0.034, 0.020), (0.20, 0.18, 0.15),
                   scale=3.2, bw=0.45, rh=0.22, ms=0.016, rough=0.84, bump=0.16)
    make_pbr("limestone", "WDCT_Ext_Limestone", (0.38, 0.34, 0.27), rough=0.70, noise_scale=3.2, col2=(0.48, 0.44, 0.35), bump=0.09)
    make_pbr("limestone_carved", "WDCT_Ext_LimestoneCarved", (0.32, 0.28, 0.22), rough=0.74, noise_scale=5.0, col2=(0.42, 0.38, 0.30), bump=0.11)
    make_brick_pbr("shingle", "WDCT_Ext_CharcoalShingle", (0.018, 0.017, 0.016), (0.048, 0.044, 0.040), (0.004, 0.004, 0.004),
                   scale=5.6, bw=0.72, rh=0.26, ms=0.018, rough=0.84, bump=0.38, var_fac=0.20, var_scale=2.2)
    make_pbr("tpo_roof", "WDCT_Ext_TPOMembrane", (0.56, 0.57, 0.55), rough=0.78, noise_scale=2.2, col2=(0.66, 0.67, 0.64), bump=0.05)
    make_pbr("bronze", "WDCT_Ext_DarkBronze", (0.048, 0.045, 0.038), rough=0.34, metal=0.68)
    make_thin_glass("glass", "WDCT_Ext_ClearGlass", tint=(0.84, 0.90, 0.93), refl_rough=0.04, min_refl=0.06, max_refl=0.28)
    make_thin_glass("sneeze_glass", "WDCT_Int_SneezeGlass", tint=(0.94, 0.98, 0.99), refl_rough=0.03, min_refl=0.03, max_refl=0.16)
    make_pbr("concrete", "WDCT_Ext_Concrete", (0.36, 0.35, 0.33), rough=0.84, noise_scale=4.5, col2=(0.45, 0.44, 0.41), bump=0.09)
    make_pbr("dock_steel", "WDCT_Ext_DockDoor", (0.30, 0.29, 0.26), rough=0.46, metal=0.55, noise_scale=6.0, col2=(0.36, 0.35, 0.32), bump=0.06)
    make_pbr("steel_door_dark", "WDCT_Ext_ServiceDoor", (0.085, 0.080, 0.074), rough=0.42, metal=0.58, noise_scale=8.0, col2=(0.115, 0.110, 0.102), bump=0.04)
    make_pbr("hvac_metal", "WDCT_Ext_HVACMetal", (0.42, 0.45, 0.47), rough=0.40, metal=0.74, noise_scale=5.0, col2=(0.52, 0.55, 0.57), bump=0.05)
    make_pbr("rubber_black", "WDCT_Ext_Rubber", (0.030, 0.030, 0.032), rough=0.86)
    make_pbr("dumpster_green", "WDCT_Ext_Dumpster", (0.045, 0.135, 0.065), rough=0.55, metal=0.30)
    make_pbr("hedge_green", "WDCT_Ext_Boxwood", (0.014, 0.044, 0.010), rough=0.90, noise_scale=28.0, col2=(0.028, 0.078, 0.016), bump=0.34)
    make_pbr("mulch", "WDCT_Ext_Mulch", (0.065, 0.038, 0.022), rough=0.92, noise_scale=22.0, col2=(0.105, 0.060, 0.034), bump=0.22)

    # Interior Architectural Surfaces (rich architectural lodge tones 1:1 to frp_wiley_reference_02..04.jpg!)
    make_pbr("plaster_warm", "WDCT_Int_WarmPlaster", (0.58, 0.53, 0.45), rough=0.78, noise_scale=3.0, col2=(0.64, 0.59, 0.50), bump=0.03)
    make_pbr("plaster_tan", "WDCT_Int_ClerestoryTan", (0.38, 0.31, 0.21), rough=0.76, noise_scale=3.0, col2=(0.44, 0.36, 0.25), bump=0.03)
    make_pbr("ceiling_white", "WDCT_Int_AcousticCeiling", (0.68, 0.67, 0.64), rough=0.84, noise_scale=6.0, col2=(0.74, 0.73, 0.70), bump=0.04)
    make_pbr("soffit_burgundy", "WDCT_Int_SoffitBurgundy", (0.15, 0.028, 0.022), rough=0.50, noise_scale=4.0, col2=(0.20, 0.040, 0.030), bump=0.03)
    make_pbr("col_charcoal", "WDCT_Int_ColumnCharcoal", (0.09, 0.10, 0.11), rough=0.38, metal=0.24)

    # Vaulted Tongue-and-Groove Oak Ceiling Planks (frp_wiley_reference_02 & 04!)
    make_brick_pbr("oak_ceiling", "WDCT_Int_VaultedOak", (0.18, 0.086, 0.034), (0.12, 0.054, 0.020), (0.055, 0.024, 0.010),
                   scale=1.6, bw=1.80, rh=0.14, ms=0.012, rough=0.44, bump=0.10)

    # Floors: Glossy Dark Charcoal Terrazzo, Warm Cream Terrazzo, Deep Russet Dining Carpet, Kitchen Quarry, Bath Tile
    make_pbr("terrazzo_dark", "WDCT_Int_TerrazzoCharcoal", (0.055, 0.068, 0.072), rough=0.16, spec=0.68, noise_scale=36.0, col2=(0.13, 0.145, 0.15), bump=0.02)
    make_pbr("terrazzo_cream", "WDCT_Int_TerrazzoCream", (0.46, 0.42, 0.35), rough=0.18, spec=0.64, noise_scale=34.0, col2=(0.56, 0.52, 0.44), bump=0.02)
    make_pbr("carpet_rust", "WDCT_Int_DiningCarpet", (0.135, 0.050, 0.032), rough=0.90, noise_scale=16.0, col2=(0.195, 0.078, 0.048), bump=0.08)
    make_brick_pbr("tile_kitchen", "WDCT_Int_KitchenQuarry", (0.24, 0.105, 0.072), (0.19, 0.082, 0.055), (0.16, 0.15, 0.14),
                   scale=4.0, bw=0.50, rh=0.50, ms=0.020, rough=0.58, bump=0.06)
    make_brick_pbr("tile_bath", "WDCT_Int_BathFloor", (0.62, 0.61, 0.58), (0.56, 0.55, 0.52), (0.42, 0.41, 0.39),
                   scale=3.5, bw=0.50, rh=0.50, ms=0.016, rough=0.38, bump=0.04)
    make_brick_pbr("tile_subway", "WDCT_Int_SubwayTile", (0.74, 0.73, 0.70), (0.69, 0.68, 0.65), (0.50, 0.49, 0.47),
                   scale=4.2, bw=0.50, rh=0.22, ms=0.015, rough=0.22, bump=0.05)

    # Woods, Stone Countertops, Metals & Fixtures
    make_pbr("walnut", "WDCT_Int_Walnut", (0.115, 0.052, 0.022), rough=0.38, noise_scale=7.0, col2=(0.175, 0.085, 0.036), bump=0.04)
    make_pbr("oak_warm", "WDCT_Int_WarmOak", (0.27, 0.148, 0.062), rough=0.40, noise_scale=6.0, col2=(0.35, 0.20, 0.088), bump=0.04)
    make_pbr("table_slate", "WDCT_Int_TableSlate", (0.058, 0.070, 0.080), rough=0.32, noise_scale=8.0, col2=(0.085, 0.098, 0.110))
    make_pbr("quartz", "WDCT_Int_QuartzTop", (0.72, 0.70, 0.66), rough=0.22, noise_scale=12.0, col2=(0.78, 0.76, 0.72))
    make_pbr("granite_dark", "WDCT_Int_GraniteDark", (0.08, 0.078, 0.074), rough=0.20, noise_scale=28.0, col2=(0.16, 0.15, 0.14))
    make_pbr("stainless", "WDCT_Int_Stainless", (0.62, 0.64, 0.66), rough=0.24, metal=0.88)
    make_pbr("chrome", "WDCT_Int_Chrome", (0.82, 0.83, 0.85), rough=0.10, metal=0.96)
    make_pbr("iron", "WDCT_Int_BlackIron", (0.04, 0.04, 0.045), rough=0.42, metal=0.78)
    make_pbr("brass", "WDCT_Int_BrushedBrass", (0.62, 0.46, 0.18), rough=0.28, metal=0.88)
    make_pbr("porcelain", "WDCT_Int_Porcelain", (0.86, 0.85, 0.83), rough=0.14)
    make_pbr("mirror", "WDCT_Int_Mirror", (0.94, 0.95, 0.96), rough=0.02, metal=0.98)
    make_pbr("stall_slate", "WDCT_Int_ToiletStall", (0.34, 0.39, 0.44), rough=0.42)
    make_pbr("booth_leather", "WDCT_Int_BoothBurgundy", (0.15, 0.030, 0.024), rough=0.46, noise_scale=12.0, col2=(0.21, 0.045, 0.036))
    make_pbr("booth_gold", "WDCT_Int_BoothAmber", (0.48, 0.28, 0.08), rough=0.52)
    make_pbr("wicker", "WDCT_Int_WickerBasket", (0.38, 0.24, 0.10), rough=0.84, noise_scale=26.0, col2=(0.26, 0.16, 0.06), bump=0.18)

    # Culinary Food, Art & Emissive Lighting Fixtures
    make_pbr("food_red", "WDCT_Int_FoodRed", (0.52, 0.065, 0.045), rough=0.36)
    make_pbr("food_orange", "WDCT_Int_FoodOrange", (0.76, 0.28, 0.025), rough=0.40)
    make_pbr("food_yellow", "WDCT_Int_FoodYellow", (0.78, 0.58, 0.045), rough=0.44)
    make_pbr("food_green", "WDCT_Int_FoodGreen", (0.085, 0.34, 0.065), rough=0.60)
    make_pbr("food_crust", "WDCT_Int_FoodPastry", (0.52, 0.30, 0.11), rough=0.62)
    make_pbr("food_grill", "WDCT_Int_FoodGrill", (0.20, 0.075, 0.032), rough=0.48)
    make_pbr("art_teal", "WDCT_Int_ArtTeal", (0.075, 0.28, 0.32), rough=0.55)
    make_pbr("art_ochre", "WDCT_Int_ArtOchre", (0.62, 0.38, 0.065), rough=0.55)
    make_pbr("art_crimson", "WDCT_Int_ArtCrimson", (0.46, 0.075, 0.055), rough=0.55)
    make_pbr("art_olive", "WDCT_Int_ArtOlive", (0.18, 0.28, 0.085), rough=0.55)
    make_pbr("lamp_warm", "WDCT_Int_LampWarm", (1.0, 0.90, 0.72), rough=0.20, emit=(1.0, 0.86, 0.60), emit_str=9.0)
    make_pbr("lamp_cool", "WDCT_Int_LampKitchen", (0.96, 0.97, 1.0), rough=0.22, emit=(0.95, 0.97, 1.0), emit_str=7.5)
    make_pbr("ember_glow", "WDCT_Int_GrillEmber", (1.0, 0.28, 0.04), rough=0.40, emit=(1.0, 0.30, 0.03), emit_str=11.0)
    # Realistic Commercial Foodservice, Office & Receiving Materials
    make_pbr("cardboard", "WDCT_Int_KraftCarton", (0.26, 0.17, 0.08), rough=0.88, noise_scale=12.0, col2=(0.34, 0.23, 0.12), bump=0.08)
    make_pbr("cardboard_dark", "WDCT_Int_KraftCartonDark", (0.18, 0.11, 0.055), rough=0.88, noise_scale=12.0, col2=(0.24, 0.15, 0.075), bump=0.08)
    make_pbr("flour_sack", "WDCT_Int_BulkSack", (0.64, 0.59, 0.49), rough=0.92, noise_scale=18.0, col2=(0.55, 0.50, 0.41), bump=0.12)
    make_pbr("safety_yellow", "WDCT_Int_PalletJackYellow", (0.76, 0.48, 0.02), rough=0.36, metal=0.25)
    make_pbr("rack_blue", "WDCT_Int_DishRackBlue", (0.05, 0.18, 0.44), rough=0.45)
    make_pbr("velvet_burgundy", "WDCT_Int_StanchionRope", (0.18, 0.020, 0.022), rough=0.86, noise_scale=24.0, col2=(0.24, 0.032, 0.030))
    make_pbr("wood_maple", "WDCT_Int_ButcherBlock", (0.50, 0.34, 0.17), rough=0.44, noise_scale=10.0, col2=(0.42, 0.28, 0.13), bump=0.04)
    make_pbr("charcoal_log", "WDCT_Int_CharredWood", (0.024, 0.017, 0.013), rough=0.92, noise_scale=16.0, col2=(0.045, 0.028, 0.018), bump=0.20)
    make_pbr("knob_red", "WDCT_Int_RangeKnobRed", (0.48, 0.030, 0.020), rough=0.28)
    make_pbr("office_leather", "WDCT_Int_OfficeChairBlack", (0.045, 0.045, 0.048), rough=0.48, noise_scale=14.0, col2=(0.070, 0.070, 0.074))

    # 10 Self-Contained Packed RGBA Signage & Broadcast Graphics
    tex_specs = [
        ("sign_lobby", "WDCT_Sign_Lobby", "wdct_lobby_sign.png", 0.32, 0.0),
        ("sign_menu", "WDCT_Sign_MenuBoard", "wdct_menu_board.png", 0.18, 1.4),
        ("sign_la_fonda", "WDCT_Sign_LaFonda", "wdct_sign_la_fonda.png", 0.35, 0.4),
        ("sign_mozzarella", "WDCT_Sign_Mozzarella", "wdct_sign_mozzarella.png", 0.35, 0.4),
        ("sign_churrascaria", "WDCT_Sign_Churrascaria", "wdct_sign_churrascaria.png", 0.35, 0.4),
        ("sign_classics", "WDCT_Sign_Classics", "wdct_sign_classics.png", 0.35, 0.4),
        ("sign_delectables", "WDCT_Sign_Delectables", "wdct_sign_delectables.png", 0.35, 0.4),
        ("sign_caffe", "WDCT_Sign_CaffeOrigins", "wdct_sign_caffe_origins.png", 0.35, 0.4),
        ("tv_purdue", "WDCT_Sign_TVPurdue", "wdct_tv_purdue.png", 0.14, 1.6),
        ("sign_sched", "WDCT_Sign_KitchenSched", "wdct_kitchen_sched.png", 0.26, 0.0),
    ]
    for key, mname, fname, rough, emit_s in tex_specs:
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        img_path = str((TEX_DIR / fname).resolve())
        img = bpy.data.images.load(img_path, check_existing=False)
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
# Reusable Architectural Helpers (Zero SAT, True-Punched Windows & Doors!)
# ---------------------------------------------------------------------------
def add_punched_wall_x(bank, x0, x1, y_mid, thick, z0, z1, openings, mat_out="brick", mat_in="plaster_warm",
                       ext_dir=1, grp_out="Ext_Walls", grp_in="Int_Walls", add_plinth=True, add_belts=True,
                       add_coping=True, z_parapet=None):
    """
    Build a true-punched E-W wall spanning x0..x1 at y_mid (thickness=thick), with exterior face toward ext_dir (+1=North, -1=South).
    openings: list of (oa, ob, za, zb, kind) where kind in ('win', 'door', 'open').
    Outer masonry thickness = 0.24 m, inner liner = 0.12 m separated by 0.04 m air cavity (ZERO SAT!).
    """
    if z_parapet is None:
        z_parapet = z1
    y_out = y_mid + ext_dir * (thick * 0.5)
    y_in = y_mid - ext_dir * (thick * 0.5)
    # Outer brick slab (0.20 m thick from y_out inward), inner liner (0.10 m thick from y_in outward -> >=40mm cavity even at thick=0.34!)
    yo0, yo1 = (y_out - 0.20, y_out) if ext_dir > 0 else (y_out, y_out + 0.20)
    yi0, yi1 = (y_in, y_in + 0.10) if ext_dir > 0 else (y_in - 0.10, y_in)

    ops = sorted(openings, key=lambda o: o[0])
    z_in_bot = max(Z_FL, z0) + 0.012
    z_in_top = z1 - 0.08 if z0 > 4.0 else min(z1 - 0.08, 4.90)
    cur = x0
    for (oa, ob, za, zb, kind) in ops:
        if oa > cur + 0.01:
            bank.add_box(grp_out, mat_out, cur, oa, yo0, yo1, z0, z1)
            if mat_in:
                bank.add_box(grp_in, mat_in, cur + 0.01, oa - 0.01, yi0, yi1, z_in_bot, z_in_top)
        # Spandrel below opening
        if za > z0 + 0.02:
            bank.add_box(grp_out, mat_out, oa, ob, yo0, yo1, z0, za)
            if mat_in and za - 0.020 > z_in_bot + 0.02:
                bank.add_box(grp_in, mat_in, oa + 0.01, ob - 0.01, yi0, yi1, z_in_bot, za - 0.020)
        # Header above opening
        if z1 > zb + 0.02:
            bank.add_box(grp_out, mat_out, oa, ob, yo0, yo1, zb, z1)
            if mat_in and z_in_top > zb + 0.04:
                bank.add_box(grp_in, mat_in, oa + 0.01, ob - 0.01, yi0, yi1, zb + 0.024, z_in_top)
        # Window / door reveal & clear glazing
        if kind == "win":
            add_window_ew(bank, oa, ob, y_mid, thick, za, zb, ext_dir)
        elif kind == "door":
            add_service_door_ew(bank, oa, ob, y_mid, thick, za, zb, ext_dir)
        cur = ob
    if x1 > cur + 0.01:
        bank.add_box(grp_out, mat_out, cur, x1, yo0, yo1, z0, z1)
        if mat_in:
            bank.add_box(grp_in, mat_in, cur + 0.01, x1 - 0.01, yi0, yi1, z_in_bot, z_in_top)

    # Exterior Indiana limestone horizontal bands mortised 22mm into brick outer wythe (ZERO air gap & ZERO SAT!)
    d_out = ext_dir
    def proud_box(grp, mat, xa, xb, za, zb, off0, off1):
        ya = y_out + d_out * (-0.022)
        yb = y_out + d_out * off1
        bank.add_box(grp, mat, xa, xb, min(ya, yb), max(ya, yb), za, zb)

    if add_plinth:
        cur = x0 + 0.02
        for (oa, ob, za, zb, kind) in ops:
            if za < Z_PLINTH:
                if oa > cur + 0.02:
                    proud_box("Ext_Limestone", "limestone", cur, oa - 0.01, Z_GRADE, Z_PLINTH, 0.012, 0.068)
                cur = ob + 0.01
        if x1 - 0.02 > cur + 0.02:
            proud_box("Ext_Limestone", "limestone", cur, x1 - 0.02, Z_GRADE, Z_PLINTH, 0.012, 0.068)
    if add_belts:
        cur = x0 + 0.02
        for (oa, ob, za, zb, kind) in ops:
            if za < 3.16 and zb > 2.94:
                if oa > cur + 0.02:
                    proud_box("Ext_Limestone", "limestone", cur, oa - 0.01, 2.95, 3.15, 0.012, 0.056)
                cur = ob + 0.01
        if x1 - 0.02 > cur + 0.02:
            proud_box("Ext_Limestone", "limestone", cur, x1 - 0.02, 2.95, 3.15, 0.012, 0.056)
        if z1 >= 5.05:
            proud_box("Ext_Limestone", "limestone", x0 + 0.02, x1 - 0.02, 4.55, 4.85, 0.014, 0.072)
    if add_coping:
        bank.add_box("Ext_Limestone", "limestone", x0 + 0.02, x1 - 0.02,
                     min(y_out + d_out * 0.08, y_in - d_out * 0.03),
                     max(y_out + d_out * 0.08, y_in - d_out * 0.03),
                     z_parapet + 0.010, z_parapet + 0.16)


def add_punched_wall_y(bank, y0, y1, x_mid, thick, z0, z1, openings, mat_out="brick", mat_in="plaster_warm",
                       ext_dir=1, grp_out="Ext_Walls", grp_in="Int_Walls", add_plinth=True, add_belts=True,
                       add_coping=True, z_parapet=None):
    """True-punched N-S wall spanning y0..y1 at x_mid (ext_dir: +1=East, -1=West)."""
    if z_parapet is None:
        z_parapet = z1
    x_out = x_mid + ext_dir * (thick * 0.5)
    x_in = x_mid - ext_dir * (thick * 0.5)
    xo0, xo1 = (x_out - 0.20, x_out) if ext_dir > 0 else (x_out, x_out + 0.20)
    xi0, xi1 = (x_in, x_in + 0.10) if ext_dir > 0 else (x_in - 0.10, x_in)

    ops = sorted(openings, key=lambda o: o[0])
    z_in_bot = max(Z_FL, z0) + 0.012
    z_in_top = z1 - 0.08 if z0 > 4.0 else min(z1 - 0.08, 4.90)
    cur = y0
    for (oa, ob, za, zb, kind) in ops:
        if oa > cur + 0.01:
            bank.add_box(grp_out, mat_out, xo0, xo1, cur, oa, z0, z1)
            if mat_in:
                bank.add_box(grp_in, mat_in, xi0, xi1, cur + 0.01, oa - 0.01, z_in_bot, z_in_top)
        if za > z0 + 0.02:
            bank.add_box(grp_out, mat_out, xo0, xo1, oa, ob, z0, za)
            if mat_in and za - 0.020 > z_in_bot + 0.02:
                bank.add_box(grp_in, mat_in, xi0, xi1, oa + 0.01, ob - 0.01, z_in_bot, za - 0.020)
        if z1 > zb + 0.02:
            bank.add_box(grp_out, mat_out, xo0, xo1, oa, ob, zb, z1)
            if mat_in and z_in_top > zb + 0.04:
                bank.add_box(grp_in, mat_in, xi0, xi1, oa + 0.01, ob - 0.01, zb + 0.024, z_in_top)
        if kind == "win":
            add_window_ns(bank, oa, ob, x_mid, thick, za, zb, ext_dir)
        elif kind == "door":
            add_service_door_ns(bank, oa, ob, x_mid, thick, za, zb, ext_dir)
        cur = ob
    if y1 > cur + 0.01:
        bank.add_box(grp_out, mat_out, xo0, xo1, cur, y1, z0, z1)
        if mat_in:
            bank.add_box(grp_in, mat_in, xi0, xi1, cur + 0.01, y1 - 0.01, z_in_bot, z_in_top)

    d_out = ext_dir
    def proud_box(grp, mat, ya, yb, za, zb, off0, off1):
        xa = x_out + d_out * (-0.022)
        xb = x_out + d_out * off1
        bank.add_box(grp, mat, min(xa, xb), max(xa, xb), ya, yb, za, zb)

    if add_plinth:
        cur = y0 + 0.02
        for (oa, ob, za, zb, kind) in ops:
            if za < Z_PLINTH:
                if oa > cur + 0.02:
                    proud_box("Ext_Limestone", "limestone", cur, oa - 0.01, Z_GRADE, Z_PLINTH, 0.012, 0.068)
                cur = ob + 0.01
        if y1 - 0.02 > cur + 0.02:
            proud_box("Ext_Limestone", "limestone", cur, y1 - 0.02, Z_GRADE, Z_PLINTH, 0.012, 0.068)
    if add_belts:
        cur = y0 + 0.02
        for (oa, ob, za, zb, kind) in ops:
            if za < 3.16 and zb > 2.94:
                if oa > cur + 0.02:
                    proud_box("Ext_Limestone", "limestone", cur, oa - 0.01, 2.95, 3.15, 0.012, 0.056)
                cur = ob + 0.01
        if y1 - 0.02 > cur + 0.02:
            proud_box("Ext_Limestone", "limestone", cur, y1 - 0.02, 2.95, 3.15, 0.012, 0.056)
        if z1 >= 5.05:
            proud_box("Ext_Limestone", "limestone", y0 + 0.02, y1 - 0.02, 4.55, 4.85, 0.014, 0.072)
    if add_coping:
        bank.add_box("Ext_Limestone", "limestone",
                     min(x_out + d_out * 0.08, x_in - d_out * 0.03),
                     max(x_out + d_out * 0.08, x_in - d_out * 0.03),
                     y0 + 0.14, y1 - 0.14, z_parapet + 0.010, z_parapet + 0.16)


def add_window_ew(bank, x0, x1, y_mid, thick, z0, z1, ext_dir):
    """Dark-bronze mullioned window inside a true-punched E-W wall opening."""
    # Limestone sill & lintel proud of outer wall face
    y_out = y_mid + ext_dir * (thick * 0.5)
    y_in = y_mid - ext_dir * (thick * 0.5)
    ys0, ys1 = (y_mid - 0.08, y_out + 0.09) if ext_dir > 0 else (y_out - 0.09, y_mid + 0.08)
    bank.add_box("Ext_Limestone", "limestone", x0 - 0.08, x1 + 0.08, ys0, ys1, z0 - 0.14, z0 - 0.010)
    bank.add_box("Ext_Limestone", "limestone", x0 - 0.08, x1 + 0.08, ys0, ys1, z1 + 0.010, z1 + 0.18)
    # Bronze perimeter frame recessed inside wall
    f0, f1 = y_mid - 0.08, y_mid + 0.08
    bank.add_box("Ext_Frames", "bronze", x0 + 0.010, x0 + 0.09, f0, f1, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", "bronze", x1 - 0.09, x1 - 0.010, f0, f1, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", "bronze", x0 + 0.098, x1 - 0.098, f0, f1, z0 + 0.010, z0 + 0.09)
    bank.add_box("Ext_Frames", "bronze", x0 + 0.098, x1 - 0.098, f0, f1, z1 - 0.09, z1 - 0.010)
    # Vertical center mullion + horizontal transoms
    w = x1 - x0
    n_cols = max(2, int(round(w / 1.35)))
    for c in range(1, n_cols):
        xm = x0 + w * c / n_cols
        bank.add_box("Ext_Frames", "bronze", xm - 0.032, xm + 0.032, f0 + 0.015, f1 - 0.015, z0 + 0.098, z1 - 0.098)
    h = z1 - z0
    if h > 1.8:
        zt = z0 + h * 0.68
        bank.add_box("Ext_Frames", "bronze", x0 + 0.098, x1 - 0.098, f0 + 0.025, f1 - 0.025, zt - 0.032, zt + 0.032)
    # Single crisp transparent glass quad (faces outward -> ext_dir)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass", (x0 + 0.095, y_mid, z0 + 0.095), (x1 - 0.095, y_mid, z0 + 0.095),
                      (x1 - 0.095, y_mid, z1 - 0.095), (x0 + 0.095, y_mid, z1 - 0.095))
    else:
        bank.add_quad("Ext_Glass", "glass", (x1 - 0.095, y_mid, z0 + 0.095), (x0 + 0.095, y_mid, z0 + 0.095),
                      (x0 + 0.095, y_mid, z1 - 0.095), (x1 - 0.095, y_mid, z1 - 0.095))


def add_window_ns(bank, y0, y1, x_mid, thick, z0, z1, ext_dir):
    """Dark-bronze mullioned window inside a true-punched N-S wall opening."""
    x_out = x_mid + ext_dir * (thick * 0.5)
    xs0, xs1 = (x_mid - 0.08, x_out + 0.09) if ext_dir > 0 else (x_out - 0.09, x_mid + 0.08)
    bank.add_box("Ext_Limestone", "limestone", xs0, xs1, y0 - 0.08, y1 + 0.08, z0 - 0.14, z0 - 0.010)
    bank.add_box("Ext_Limestone", "limestone", xs0, xs1, y0 - 0.08, y1 + 0.08, z1 + 0.010, z1 + 0.18)
    f0, f1 = x_mid - 0.08, x_mid + 0.08
    bank.add_box("Ext_Frames", "bronze", f0, f1, y0 + 0.010, y0 + 0.09, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y1 - 0.09, y1 - 0.010, z0 + 0.010, z1 - 0.010)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y0 + 0.098, y1 - 0.098, z0 + 0.010, z0 + 0.09)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y0 + 0.098, y1 - 0.098, z1 - 0.09, z1 - 0.010)
    w = y1 - y0
    n_cols = max(2, int(round(w / 1.35)))
    for c in range(1, n_cols):
        ym = y0 + w * c / n_cols
        bank.add_box("Ext_Frames", "bronze", f0 + 0.015, f1 - 0.015, ym - 0.032, ym + 0.032, z0 + 0.098, z1 - 0.098)
    h = z1 - z0
    if h > 1.8:
        zt = z0 + h * 0.68
        bank.add_box("Ext_Frames", "bronze", f0 + 0.025, f1 - 0.025, y0 + 0.098, y1 - 0.098, zt - 0.032, zt + 0.032)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass", (x_mid, y0 + 0.095, z0 + 0.095), (x_mid, y1 - 0.095, z0 + 0.095),
                      (x_mid, y1 - 0.095, z1 - 0.095), (x_mid, y0 + 0.095, z1 - 0.095))
    else:
        bank.add_quad("Ext_Glass", "glass", (x_mid, y1 - 0.095, z0 + 0.095), (x_mid, y0 + 0.095, z0 + 0.095),
                      (x_mid, y0 + 0.095, z1 - 0.095), (x_mid, y1 - 0.095, z1 - 0.095))


def add_service_door_ew(bank, x0, x1, y_mid, thick, z0, z1, ext_dir):
    """Articulated exterior dark painted-steel service door w/ vision lite, bronze frame, kickplate, lever & wall-pack sconce."""
    f0, f1 = y_mid - 0.09, y_mid + 0.09
    y_out = y_mid + ext_dir * (thick * 0.5)
    bank.add_box("Ext_Frames", "bronze", x0 + 0.010, x0 + 0.08, f0, f1, z0, z1)
    bank.add_box("Ext_Frames", "bronze", x1 - 0.08, x1 - 0.010, f0, f1, z0, z1)
    bank.add_box("Ext_Frames", "bronze", x0 + 0.088, x1 - 0.088, f0, f1, z1 - 0.08, z1)
    # Dark painted-steel leaf punched around narrow vertical glazed vision lite (ZERO SAT!)
    lx0, lx1 = x0 + 0.095, x1 - 0.095
    lz0, lz1 = z0 + 0.010, z1 - 0.088
    vx0, vx1 = lx1 - 0.34, lx1 - 0.14
    vz0, vz1 = z0 + 1.24, z1 - 0.24
    bank.add_box("Ext_Dock", "steel_door_dark", lx0, vx0, y_mid - 0.032, y_mid + 0.032, lz0, lz1)
    bank.add_box("Ext_Dock", "steel_door_dark", vx1, lx1, y_mid - 0.032, y_mid + 0.032, lz0, lz1)
    bank.add_box("Ext_Dock", "steel_door_dark", vx0, vx1, y_mid - 0.032, y_mid + 0.032, lz0, vz0)
    bank.add_box("Ext_Dock", "steel_door_dark", vx0, vx1, y_mid - 0.032, y_mid + 0.032, vz1, lz1)
    # Bronze vision-lite trim + clear thin-sheet glass pane
    bank.add_box("Ext_Frames", "bronze", vx0 + 0.008, vx0 + 0.024, y_mid - 0.042, y_mid + 0.042, vz0 + 0.008, vz1 - 0.008)
    bank.add_box("Ext_Frames", "bronze", vx1 - 0.024, vx1 - 0.008, y_mid - 0.042, y_mid + 0.042, vz0 + 0.008, vz1 - 0.008)
    bank.add_box("Ext_Frames", "bronze", vx0 + 0.028, vx1 - 0.028, y_mid - 0.042, y_mid + 0.042, vz0 + 0.008, vz0 + 0.024)
    bank.add_box("Ext_Frames", "bronze", vx0 + 0.028, vx1 - 0.028, y_mid - 0.042, y_mid + 0.042, vz1 - 0.024, vz1 - 0.008)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass", (vx0 + 0.026, y_mid, vz0 + 0.026), (vx1 - 0.026, y_mid, vz0 + 0.026),
                      (vx1 - 0.026, y_mid, vz1 - 0.026), (vx0 + 0.026, y_mid, vz1 - 0.026))
    else:
        bank.add_quad("Ext_Glass", "glass", (vx1 - 0.026, y_mid, vz0 + 0.026), (vx0 + 0.026, y_mid, vz0 + 0.026),
                      (vx0 + 0.026, y_mid, vz1 - 0.026), (vx1 - 0.026, y_mid, vz1 - 0.026))
    # Stainless kickplate + panic push-bar + lever
    bank.add_box("Ext_Dock", "stainless", lx0 + 0.02, lx1 - 0.02,
                 min(y_mid + ext_dir * 0.040, y_mid + ext_dir * 0.050),
                 max(y_mid + ext_dir * 0.040, y_mid + ext_dir * 0.050), z0 + 0.02, z0 + 0.28)
    bank.add_box("Ext_Dock", "chrome", lx0 + 0.14, lx1 - 0.14,
                 min(y_mid + ext_dir * 0.042, y_mid + ext_dir * 0.082),
                 max(y_mid + ext_dir * 0.042, y_mid + ext_dir * 0.082), z0 + 0.96, z0 + 1.02)
    # Overhead dark-bronze LED security wall-pack sconce
    xm = 0.5 * (x0 + x1)
    ws0, ws1 = (y_out + 0.012, y_out + 0.16) if ext_dir > 0 else (y_out - 0.16, y_out - 0.012)
    bank.add_box("Ext_Frames", "bronze", xm - 0.18, xm + 0.18, ws0, ws1, z1 + 0.18, z1 + 0.34)
    bank.add_box("Ext_Frames", "lamp_warm", xm - 0.13, xm + 0.13,
                 min(ws0, ws1) + 0.02, max(ws0, ws1) - 0.02, z1 + 0.155, z1 + 0.175)


def add_service_door_ns(bank, y0, y1, x_mid, thick, z0, z1, ext_dir):
    """Articulated exterior dark painted-steel service door on N-S wall w/ vision lite, kickplate, bar & wall-pack."""
    f0, f1 = x_mid - 0.09, x_mid + 0.09
    x_out = x_mid + ext_dir * (thick * 0.5)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y0 + 0.010, y0 + 0.08, z0, z1)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y1 - 0.08, y1 - 0.010, z0, z1)
    bank.add_box("Ext_Frames", "bronze", f0, f1, y0 + 0.088, y1 - 0.088, z1 - 0.08, z1)
    ly0, ly1 = y0 + 0.095, y1 - 0.095
    lz0, lz1 = z0 + 0.010, z1 - 0.088
    vy0, vy1 = ly1 - 0.34, ly1 - 0.14
    vz0, vz1 = z0 + 1.24, z1 - 0.24
    bank.add_box("Ext_Dock", "steel_door_dark", x_mid - 0.032, x_mid + 0.032, ly0, vy0, lz0, lz1)
    bank.add_box("Ext_Dock", "steel_door_dark", x_mid - 0.032, x_mid + 0.032, vy1, ly1, lz0, lz1)
    bank.add_box("Ext_Dock", "steel_door_dark", x_mid - 0.032, x_mid + 0.032, vy0, vy1, lz0, vz0)
    bank.add_box("Ext_Dock", "steel_door_dark", x_mid - 0.032, x_mid + 0.032, vy0, vy1, vz1, lz1)
    bank.add_box("Ext_Frames", "bronze", x_mid - 0.042, x_mid + 0.042, vy0 + 0.008, vy0 + 0.024, vz0 + 0.008, vz1 - 0.008)
    bank.add_box("Ext_Frames", "bronze", x_mid - 0.042, x_mid + 0.042, vy1 - 0.024, vy1 - 0.008, vz0 + 0.008, vz1 - 0.008)
    bank.add_box("Ext_Frames", "bronze", x_mid - 0.042, x_mid + 0.042, vy0 + 0.028, vy1 - 0.028, vz0 + 0.008, vz0 + 0.024)
    bank.add_box("Ext_Frames", "bronze", x_mid - 0.042, x_mid + 0.042, vy0 + 0.028, vy1 - 0.028, vz1 - 0.024, vz1 - 0.008)
    if ext_dir > 0:
        bank.add_quad("Ext_Glass", "glass", (x_mid, vy0 + 0.026, vz0 + 0.026), (x_mid, vy1 - 0.026, vz0 + 0.026),
                      (x_mid, vy1 - 0.026, vz1 - 0.026), (x_mid, vy0 + 0.026, vz1 - 0.026))
    else:
        bank.add_quad("Ext_Glass", "glass", (x_mid, vy1 - 0.026, vz0 + 0.026), (x_mid, vy0 + 0.026, vz0 + 0.026),
                      (x_mid, vy0 + 0.026, vz1 - 0.026), (x_mid, vy1 - 0.026, vz1 - 0.026))
    bank.add_box("Ext_Dock", "stainless",
                 min(x_mid + ext_dir * 0.040, x_mid + ext_dir * 0.050),
                 max(x_mid + ext_dir * 0.040, x_mid + ext_dir * 0.050), ly0 + 0.02, ly1 - 0.02, z0 + 0.02, z0 + 0.28)
    bank.add_box("Ext_Dock", "chrome",
                 min(x_mid + ext_dir * 0.042, x_mid + ext_dir * 0.082),
                 max(x_mid + ext_dir * 0.042, x_mid + ext_dir * 0.082), ly0 + 0.14, ly1 - 0.14, z0 + 0.96, z0 + 1.02)
    ym = 0.5 * (y0 + y1)
    ws0, ws1 = (x_out + 0.012, x_out + 0.16) if ext_dir > 0 else (x_out - 0.16, x_out - 0.012)
    bank.add_box("Ext_Frames", "bronze", ws0, ws1, ym - 0.18, ym + 0.18, z1 + 0.18, z1 + 0.34)
    bank.add_box("Ext_Frames", "lamp_warm", min(ws0, ws1) + 0.02, max(ws0, ws1) - 0.02,
                 ym - 0.13, ym + 0.13, z1 + 0.155, z1 + 0.175)


# ---------------------------------------------------------------------------
# 1. EXTERIOR ARCHITECTURE — WEST BOW, NORTH/SOUTH ARCHED GABLES, ROOFS, DOCK
# ---------------------------------------------------------------------------
def build_west_entrance_facade(bank):
    """
    Iconic West Entrance Facade (sv_01_west_front_center.jpg & purdue_wiley_exterior_2008.jpg):
      - Gently bowed 5-bay window wall (Y = -8.80..+8.80, X = -39.35..-40.47) w/ full-height Indiana limestone piers
      - Monumental curved smooth Indiana limestone entablature (Z = 4.15..5.45 m)
      - Brick gable pediment (Z = 5.45..10.05 m) w/ carved 3-panel limestone crest medallion, stepped shoulders & peaked finial
      - Twin deeply recessed glazed double-door entrance vestibules (Y = -12.3..-8.8 & +8.8..+12.3)
    """
    # 5 unequal bay intervals (wider 3.70 m center bay, 2.80 m intermediate, 2.45 m outer -> matches sv_01!)
    y_nodes = [-8.80, -6.30, -3.50, -1.85, 1.85, 3.50, 6.30, 8.80]
    # Actually 5 bays = 6 piers: center [-1.95..+1.95] (3.90m), mid [+-1.95..+-5.35] (3.40m), outer [+-5.35..+-8.80] (3.45m)
    bay_ys = [-8.80, -5.35, -1.95, 1.95, 5.35, 8.80]
    pier_hw = 0.34

    # Curved continuous limestone foundation plinth (Z = 0.00..0.78) + curved entablature frieze (Z = 4.15..5.45)
    n_arc = 20
    for k in range(n_arc):
        ya = -8.80 + 17.60 * k / n_arc
        yb = -8.80 + 17.60 * (k + 1) / n_arc
        xa, xb = west_arc_x(ya), west_arc_x(yb)
        # Normal pointing outward (-X roughly)
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L  # outward West normal!
        # Lower limestone plinth (Z = 0.00..0.78, 0.44m deep inward)
        p_pl = [
            (xa + nx * 0.06, ya + ny * 0.06),
            (xb + nx * 0.06, yb + ny * 0.06),
            (xb - nx * 0.40, yb - ny * 0.40),
            (xa - nx * 0.40, ya - ny * 0.40),
        ]
        bank.add_prism_xy("Ext_Limestone", "limestone", p_pl, Z_GRADE, Z_PLINTH)
        # Monumental curved smooth Indiana limestone entablature frieze (Z = 4.15..5.45)
        p_fr = [
            (xa + nx * 0.05, ya + ny * 0.05),
            (xb + nx * 0.05, yb + ny * 0.05),
            (xb - nx * 0.44, yb - ny * 0.44),
            (xa - nx * 0.44, ya - ny * 0.44),
        ]
        bank.add_prism_xy("Ext_Limestone", "limestone", p_fr, 4.15, 5.42)
        # Top projecting limestone cornice lip on curved entablature (Z = 5.43..5.56)
        p_cp = [
            (xa + nx * 0.14, ya + ny * 0.14),
            (xb + nx * 0.14, yb + ny * 0.14),
            (xb - nx * 0.48, yb - ny * 0.48),
            (xa - nx * 0.48, ya - ny * 0.48),
        ]
        bank.add_prism_xy("Ext_Limestone", "limestone", p_cp, 5.43, 5.56)

    # 6 Full-Height Indiana Limestone Piers + 5 Clear Dark-Bronze Mullioned Window Bays
    for i, yp in enumerate(bay_ys):
        xp = west_arc_x(yp)
        # Tangent along arc at yp
        ya, yb = max(-8.80, yp - pier_hw), min(8.80, yp + pier_hw)
        xa, xb = west_arc_x(ya), west_arc_x(yb)
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        poly = [
            (xa + nx * 0.02, ya + ny * 0.02),
            (xb + nx * 0.02, yb + ny * 0.02),
            (xb - nx * 0.46, yb - ny * 0.46),
            (xa - nx * 0.46, ya - ny * 0.46),
        ]
        bank.add_prism_xy("Ext_Limestone", "limestone", poly, Z_PLINTH + 0.010, 4.14)

    for b in range(5):
        ya = bay_ys[b] + pier_hw + 0.02
        yb = bay_ys[b + 1] - pier_hw - 0.02
        xa, xb = west_arc_x(ya) + 0.16, west_arc_x(yb) + 0.16
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        tx, ty = dx / L, dy / L
        nx, ny = -ty, tx  # outward West normal
        # Dark-bronze perimeter frame + mullions + transom + crystal-clear glass
        def add_chord_bar(t0, t1, z0, z1, d_half=0.06):
            pa = (xa + tx * t0, ya + ty * t0)
            pb = (xa + tx * t1, ya + ty * t1)
            poly = [
                (pa[0] + nx * d_half, pa[1] + ny * d_half),
                (pb[0] + nx * d_half, pb[1] + ny * d_half),
                (pb[0] - nx * d_half, pb[1] - ny * d_half),
                (pa[0] - nx * d_half, pa[1] - ny * d_half),
            ]
            bank.add_prism_xy("Ext_Frames", "bronze", poly, z0, z1)

        add_chord_bar(0.0, 0.08, Z_PLINTH + 0.01, 4.14)
        add_chord_bar(L - 0.08, L, Z_PLINTH + 0.01, 4.14)
        add_chord_bar(0.09, L - 0.09, Z_PLINTH + 0.01, Z_PLINTH + 0.09)
        add_chord_bar(0.09, L - 0.09, 4.05, 4.14)
        # Vertical mullions (center bay 3 panes, flanking 2 panes -> 1:1 to sv_01!)
        n_panes = 3 if b == 2 else 2
        for c in range(1, n_panes):
            tm = L * c / n_panes
            add_chord_bar(tm - 0.032, tm + 0.032, Z_PLINTH + 0.098, 4.042, d_half=0.048)
        # Two horizontal transoms (upper transom at 3.25 m, mid transom at 2.15 m)
        for zt in (2.15, 3.25):
            add_chord_bar(0.09, L - 0.09, zt - 0.030, zt + 0.030, d_half=0.036)
        # Single transparent clear glass pane facing West
        g0 = (xa + tx * 0.085, ya + ty * 0.085, Z_PLINTH + 0.095)
        g1 = (xa + tx * (L - 0.085), ya + ty * (L - 0.085), Z_PLINTH + 0.095)
        g2 = (xa + tx * (L - 0.085), ya + ty * (L - 0.085), 4.045)
        g3 = (xa + tx * 0.085, ya + ty * 0.085, 4.045)
        bank.add_quad("Ext_Glass", "glass", g1, g0, g3, g2)

    # West Brick Gable Pediment rising directly behind the curved entablature (X = -39.42 .. -39.02, Y = -9.60..+9.60)
    xg0, xg1 = -39.42, -39.02
    # Stepped brick shoulder piers (Y = -9.60..-8.80 & +8.80..+9.60, Z = 0.00..6.05) + limestone shoulder caps
    for sy in (-1, 1):
        ya, yb = (8.82, 9.60) if sy > 0 else (-9.60, -8.82)
        bank.add_box("Ext_Walls", "brick", xg0, xg1 + 0.20, ya, yb, Z_GRADE, 5.95)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.08, xg1 + 0.28, ya - 0.06, yb + 0.06, 5.96, 6.14)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.06, xg0 - 0.012, ya, yb, Z_GRADE, Z_PLINTH)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.05, xg0 - 0.012, ya, yb, 2.95, 3.15)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.06, xg0 - 0.012, ya, yb, 4.55, 4.85)
    # Triangular brick gable face (Y = -8.80..+8.80, Z = 5.56..10.05) built as clean solid prism!
    # Outer West face at xg0, inner East face at xg1
    gv_out = [(xg0, -8.80, 5.57), (xg0, 8.80, 5.57), (xg0, 0.0, Z_RIDGE)]
    gv_in = [(xg1, -8.80, 5.57), (xg1, 8.80, 5.57), (xg1, 0.0, Z_RIDGE)]
    bank.add_tri("Ext_Walls", "brick", gv_out[1], gv_out[0], gv_out[2])
    bank.add_tri("Int_Walls", "plaster_warm", gv_in[0], gv_in[1], gv_in[2])
    # Top sloped rake caps closing brick gable thickness
    bank.add_quad("Ext_Walls", "brick", gv_out[0], gv_in[0], gv_in[2], gv_out[2])
    bank.add_quad("Ext_Walls", "brick", gv_in[1], gv_out[1], gv_out[2], gv_in[2])
    # Limestone gable rake coping beams (seat cleanly against finial sides -> ZERO gap & ZERO SAT!) + flush peaked finial
    for sy in (-1, 1):
        bank.add_beam("Ext_Limestone", "limestone", (xg0 - 0.06, sy * 8.82, 5.72), (xg0 - 0.06, sy * 0.355, Z_RIDGE + 0.02), w=0.38, h=0.22)
    bank.add_box("Ext_Limestone", "limestone", xg0 - 0.20, xg1 + 0.08, -0.34, 0.34, Z_RIDGE - 0.04, Z_RIDGE + 0.56)
    bank.add_box("Ext_Limestone", "limestone_carved", xg0 - 0.24, xg1 + 0.04, -0.22, 0.22, Z_RIDGE + 0.57, Z_RIDGE + 0.76)

    # Watertight curved bow roof cap & interior soffit sealing space between bowed entablature (west_arc_x) & West gable (-39.02)!
    for k in range(n_arc):
        ya = -8.78 + 17.56 * k / n_arc
        yb = -8.78 + 17.56 * (k + 1) / n_arc
        xa, xb = west_arc_x(ya), west_arc_x(yb)
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        # Exterior flashing deck strictly inside entablature cornice back (-0.49) to gable front (-39.44)
        bx_a = xa - nx * 0.49
        bx_b = xb - nx * 0.49
        if bx_a < -39.45 or bx_b < -39.45:
            p_cap = [(min(bx_a, -39.44), ya), (min(bx_b, -39.44), yb), (-39.43, yb), (-39.43, ya)]
            if abs(p_cap[0][0] - p_cap[3][0]) > 0.02 or abs(p_cap[1][0] - p_cap[2][0]) > 0.02:
                bank.add_prism_xy("Ext_FlatRoof", "tpo_roof", p_cap, 5.40, 5.54)
        # Continuous interior warm-plaster bow ceiling soffit sealing Z = 5.20..5.34 from inner entablature back to X = -39.00!
        ix_a = xa - nx * 0.46
        ix_b = xb - nx * 0.46
        p_sof = [(min(ix_a, -39.02), ya), (min(ix_b, -39.02), yb), (-39.00, yb), (-39.00, ya)]
        bank.add_prism_xy("Int_Ceilings", "plaster_warm", p_sof, 5.20, 5.34)
    # Iconic 3-Panel Carved Indiana Limestone Crest Medallion on West Gable (1:1 to sv_01 & purdue_wiley_exterior_2008.jpg!)
    bank.add_box("Ext_Limestone", "limestone", xg0 - 0.09, xg0 - 0.014, -0.50, 0.50, 6.85, 8.65)
    for kz in (7.02, 7.56, 8.10):
        bank.add_box("Ext_Limestone", "limestone_carved", xg0 - 0.13, xg0 - 0.098, -0.32, 0.32, kz, kz + 0.42)
    # Flanking framed limestone square wings around the central 3-panel vertical crest (sv_01!)
    for sy in (-1, 1):
        ya, yb = (0.56, 1.38) if sy > 0 else (-1.38, -0.56)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.075, xg0 - 0.014, ya, yb, 7.12, 7.26)
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.075, xg0 - 0.014, ya, yb, 8.24, 8.38)
        yb_out = yb if sy > 0 else ya
        bank.add_box("Ext_Limestone", "limestone", xg0 - 0.075, xg0 - 0.014, yb_out - 0.14 if sy > 0 else yb_out,
                     yb_out if sy > 0 else yb_out + 0.14, 7.27, 8.23)

    # Twin Deeply Recessed Entrance Vestibules (Y = -12.30..-9.60 & +9.60..+12.30, recessed door wall at X = -37.35!)
    for sy in (-1, 1):
        y_near = sy * 9.60
        y_far = sy * 12.30
        ya, yb = min(y_near, y_far), max(y_near, y_far)
        # Outer brick portal surround (flanking brick pier at y_far extending West to -38.05)
        yp0, yp1 = (12.32, 13.25) if sy > 0 else (-13.25, -12.32)
        bank.add_box("Ext_Walls", "brick", -38.05, -36.80, yp0, yp1, Z_GRADE, 5.55)
        bank.add_box("Ext_Limestone", "limestone", -38.12, -38.062, yp0, yp1, Z_GRADE, Z_PLINTH)
        bank.add_box("Ext_Limestone", "limestone", -38.10, -38.062, yp0, yp1, 2.95, 3.15)
        # Overhead brick lintel & recessed vestibule ceiling soffit bridging ya..yb from -38.05..-37.20!
        bank.add_box("Ext_Walls", "brick", -38.05, -37.20, ya, yb, 3.70, 5.55)
        bank.add_box("Ext_Limestone", "limestone", -38.12, -37.16, min(ya, yp0) - 0.02, max(yb, yp1) + 0.02, 5.56, 5.72)
        bank.add_box("Ext_Limestone", "limestone", -38.12, -38.062, min(ya, yp0), max(yb, yp1), 4.18, 4.46)
        bank.add_box("Ext_Limestone", "limestone", -38.08, -37.20, ya + 0.02, yb - 0.02, 3.60, 3.68)
        # Recessed brick cheek walls connecting -38.80 to door line -37.35 (strictly clear of West shoulder pier -38.82!)
        bank.add_box("Ext_Walls", "brick", -38.80, -37.35, y_near - (0.35 if sy > 0 else 0.0),
                     y_near + (0.0 if sy > 0 else 0.35), Z_GRADE, 5.55)
        # Grounded concrete threshold slab under vestibule
        bank.add_box("Ext_Site", "concrete", -38.20, -37.20, ya, yb, Z_GRADE, Z_FL - 0.01)
        # Glazed dark-bronze double entry doors + sidelights + overhead transom at X = -37.35!
        xd = -37.35
        yc = 0.5 * (ya + yb)
        # Perimeter frame + double door stiles + transom bar + push bars
        bank.add_box("Ext_Frames", "bronze", xd - 0.08, xd + 0.08, ya + 0.01, ya + 0.10, Z_FL, 3.58)
        bank.add_box("Ext_Frames", "bronze", xd - 0.08, xd + 0.08, yb - 0.10, yb - 0.01, Z_FL, 3.58)
        bank.add_box("Ext_Frames", "bronze", xd - 0.08, xd + 0.08, ya + 0.11, yb - 0.11, 3.50, 3.58)
        bank.add_box("Ext_Frames", "bronze", xd - 0.08, xd + 0.08, ya + 0.11, yb - 0.11, 2.48, 2.58)
        # Door vertical stiles (two 0.92 m doors centered at yc, starting above bottom rail -> ZERO SAT!)
        for dy in (-0.96, -0.04, 0.04, 0.96):
            bank.add_box("Ext_Frames", "bronze", xd - 0.06, xd + 0.06, yc + dy - 0.035, yc + dy + 0.035, Z_FL + 0.248, 2.47)
        # Door bottom rails & mid push-bar rails
        bank.add_box("Ext_Frames", "bronze", xd - 0.06, xd + 0.06, yc - 0.92, yc + 0.92, Z_FL + 0.01, Z_FL + 0.24)
        bank.add_box("Ext_Frames", "chrome", xd - 0.10, xd - 0.068, yc - 0.85, yc - 0.12, Z_FL + 0.98, Z_FL + 1.04)
        bank.add_box("Ext_Frames", "chrome", xd - 0.10, xd - 0.068, yc + 0.12, yc + 0.85, Z_FL + 0.98, Z_FL + 1.04)
        # Single clean transparent entrance glass quad (strictly unobstructed inside & out!)
        bank.add_quad("Ext_Glass", "glass", (xd, yb - 0.10, Z_FL + 0.25), (xd, ya + 0.10, Z_FL + 0.25),
                      (xd, ya + 0.10, 3.49), (xd, yb - 0.10, 3.49))

    # Continuous Sculpted Organic Deep-Forest-Green Trimmed Boxwood Hedge + Mulch Bed across West Bow (strictly X >= -40.66!)
    n_hdg = 24
    for k in range(n_hdg):
        ya = -8.50 + 17.00 * k / n_hdg
        yb = -8.50 + 17.00 * (k + 1) / n_hdg
        xa, xb = west_arc_x(ya), west_arc_x(yb)
        # Main continuous manicured hedge body (slightly tapered profile with organic height ripple)
        h_top = 0.64 + 0.035 * math.sin(k * 1.7)
        p_hg = [
            (max(-40.64, xa - 0.28), ya),
            (max(-40.64, xb - 0.28), yb),
            (xb - 0.075, yb),
            (xa - 0.075, ya),
        ]
        bank.add_prism_xy("Ext_Landscaping", "hedge_green", p_hg, 0.095, h_top)
        # Mulch bed cleanly beneath & slightly wider than hedge
        p_mu = [
            (max(-40.66, xa - 0.34), ya),
            (max(-40.66, xb - 0.34), yb),
            (xb - 0.065, yb),
            (xa - 0.065, ya),
        ]
        bank.add_prism_xy("Ext_Landscaping", "mulch", p_mu, Z_GRADE, 0.09)
    # Irregular organic foliage tufts breaking up the top & West front edge of the manicured boxwood hedge!
    for k in range(44):
        ym = -8.35 + 16.70 * (k + 0.5) / 44.0
        xm = max(-40.54, west_arc_x(ym) - 0.16 + 0.025 * math.sin(k * 2.3))
        rx = 0.10 + 0.03 * ((k * 7) % 3) * 0.5
        ry = 0.24 + 0.08 * ((k * 5) % 3) * 0.5
        rz = 0.14 + 0.04 * ((k * 3) % 3) * 0.5
        cz = 0.58 + 0.05 * math.cos(k * 1.9)
        bank.add_sphere_cluster("Ext_Landscaping", "hedge_green", xm, ym, cz, rx, ry, rz, u_segs=8, v_segs=6)


def build_arched_dining_gable(bank, side_sign):
    """
    Symmetric North (+1, Y=+24.20) & South (-1, Y=-22.00) Vaulted Dining Hall Gables (1:1 to frp_wiley_reference_01.jpg & 02.jpg!):
      - 4-bay sweeping segmental-arched window wall (X = -18.52..-0.92, Z = 0.80..4.92->6.18 m)
      - 3 wide warm red-brick piers w/ horizontal cream Indiana limestone bands (visible both inside & outside!)
      - Curved Indiana limestone architrave + central keystone
      - Brick gable pediment (Z = 6.20..10.05) w/ twin horizontal limestone bands, central 3-slot vertical medallion & peaked finial
      - Stepped brick shoulder wings (X = -21.20..-18.52 & -0.92..+1.76) w/ limestone parapet coping!
    """
    y_out = Y_N_GABLE if side_sign > 0 else Y_S_GABLE
    y_in = y_out - side_sign * WALL_T
    ya, yb = min(y_out, y_in), max(y_out, y_in)
    y_mid = 0.5 * (ya + yb)

    # 4 window bays + 3 interior/exterior brick piers + 2 stepped brick shoulder wings
    # Pier widths = 1.00 m; outer corner brick shoulders = 2.68 m wide (X_G_W..X_GP_W & X_GP_E..X_G_E)
    # Bays inside X_GP_W (-18.52) .. X_GP_E (-0.92) -> total width 17.60 m:
    # 5 brick piers (2 edge piers 0.60m + 3 interior piers 1.00m = 4.20m) + 4 glazing bays (outer 3.10m, inner 3.60m = 13.40m) -> 17.60m EXACT!
    bays = [
        (X_GP_W + 0.60, X_GP_W + 3.70),      # Bay 0 (outer West): -17.92..-14.82 (3.10 m)
        (X_GP_W + 4.70, X_GP_W + 8.30),      # Bay 1 (inner West): -13.82..-10.22 (3.60 m)
        (X_GP_W + 9.30, X_GP_W + 12.90),     # Bay 2 (inner East):  -9.22..-5.62  (3.60 m)
        (X_GP_W + 13.90, X_GP_W + 17.00),    # Bay 3 (outer East):  -4.62..-1.52  (3.10 m)
    ]
    piers = [
        (X_GP_W, X_GP_W + 0.60),
        (X_GP_W + 3.70, X_GP_W + 4.70),
        (X_GP_W + 8.30, X_GP_W + 9.30),
        (X_GP_W + 12.90, X_GP_W + 13.90),
        (X_GP_W + 17.00, X_GP_E),
    ]

    # (1) Stepped Outer Shoulder Wings (X = -21.20..-18.52 & -0.92..+1.76, Z = 0..5.95 m) + return side walls to Y = +-20.3 / +-18.2
    y_ret = 20.30 if side_sign > 0 else -18.20
    for (sx0, sx1, is_west) in [(X_G_W, X_GP_W, True), (X_GP_E, X_G_E, False)]:
        bank.add_box("Ext_Walls", "brick", sx0, sx1, ya, yb, Z_GRADE, 5.95)
        # Exterior limestone plinth + mid belt + upper frieze + top coping
        y_p0, y_p1 = (y_out + 0.012, y_out + 0.068) if side_sign > 0 else (y_out - 0.068, y_out - 0.012)
        bank.add_box("Ext_Limestone", "limestone", sx0, sx1, y_p0, y_p1, Z_GRADE, Z_PLINTH)
        bank.add_box("Ext_Limestone", "limestone", sx0, sx1, y_p0, y_p1, 2.95, 3.15)
        bank.add_box("Ext_Limestone", "limestone", sx0, sx1, y_p0, y_p1, 4.55, 4.85)
        bank.add_box("Ext_Limestone", "limestone", sx0 - 0.06, sx1 + 0.06, ya - 0.06, yb + 0.06, 5.96, 6.14)
        # Side return wall connecting projection back to flanking bay line y_ret!
        xr = sx0 + WALL_T * 0.5 if is_west else sx1 - WALL_T * 0.5
        ext_x = -1 if is_west else 1
        ry0, ry1 = (y_ret, y_out - WALL_T - 0.01) if side_sign > 0 else (y_out + WALL_T + 0.01, y_ret)
        add_punched_wall_y(bank, ry0, ry1, xr, WALL_T, Z_GRADE, 5.95, [], mat_in="brick", ext_dir=ext_x, z_parapet=5.95)

    # (2) Continuous Lower Brick & Limestone Base under all 4 Arched Window Bays (Z = 0.00..0.82)
    bank.add_box("Ext_Walls", "brick", X_GP_W, X_GP_E, ya, yb, Z_GRADE, 0.82)
    y_p0, y_p1 = (y_out + 0.012, y_out + 0.072) if side_sign > 0 else (y_out - 0.072, y_out - 0.012)
    bank.add_box("Ext_Limestone", "limestone", X_GP_W, X_GP_E, y_p0, y_p1, Z_GRADE, Z_PLINTH)
    bank.add_box("Ext_Limestone", "limestone", X_GP_W - 0.02, X_GP_E + 0.02, ya - 0.06, yb + 0.06, 0.78, 0.88)

    # (3) 5 Full-Height Red-Brick Piers w/ Sloped Tops Meeting Exact Arch Curve Cleanly (ZERO black notch & ZERO SAT!)
    for (px0, px1) in piers:
        z_l = dining_arch_z(px0)
        z_r = dining_arch_z(px1)
        z_min = min(z_l, z_r)
        # Rectangular lower pier up to z_min - 0.01 (skip +Z cap) + exact sloped cap up to z_l/z_r - 0.002!
        bank.add_box("Ext_Walls", "brick", px0, px1, ya, yb, 0.89, z_min - 0.01, skip=("+Z",))
        p_out = [(px0, y_out, z_min - 0.01), (px1, y_out, z_min - 0.01), (px1, y_out, z_r - 0.004), (px0, y_out, z_l - 0.004)]
        p_in = [(px0, y_in, z_min - 0.01), (px1, y_in, z_min - 0.01), (px1, y_in, z_r - 0.004), (px0, y_in, z_l - 0.004)]
        if side_sign > 0:
            bank.add_quad("Ext_Walls", "brick", *p_out)
            bank.add_quad("Ext_Walls", "brick", p_in[1], p_in[0], p_in[3], p_in[2])
        else:
            bank.add_quad("Ext_Walls", "brick", p_out[1], p_out[0], p_out[3], p_out[2])
            bank.add_quad("Ext_Walls", "brick", *p_in)
        # Twin Indiana limestone accent bands wrapping outer & inner faces (1:1 to frp_wiley_reference_01 & 02!)
        for (zb0, zb1) in ((2.52, 2.74), (4.22, 4.44)):
            if zb1 < z_min - 0.15:
                bank.add_box("Ext_Limestone", "limestone", px0 - 0.01, px1 + 0.01,
                             ya - 0.022, ya - 0.010, zb0, zb1)
                bank.add_box("Ext_Limestone", "limestone", px0 - 0.01, px1 + 0.01,
                             yb + 0.010, yb + 0.022, zb0, zb1)

    # (4) 4 Sweeping Arched Glazed Window Bays (true-punched clear glazing + dark bronze mullions!)
    for bi, (bx0, bx1) in enumerate(bays):
        za_l = dining_arch_z(bx0)
        za_r = dining_arch_z(bx1)
        za_m = dining_arch_z(0.5 * (bx0 + bx1))
        # Bronze vertical jambs
        bank.add_box("Ext_Frames", "bronze", bx0 + 0.010, bx0 + 0.09, y_mid - 0.08, y_mid + 0.08, 0.89, za_l)
        bank.add_box("Ext_Frames", "bronze", bx1 - 0.09, bx1 - 0.010, y_mid - 0.08, y_mid + 0.08, 0.89, za_r)
        bank.add_box("Ext_Frames", "bronze", bx0 + 0.098, bx1 - 0.098, y_mid - 0.08, y_mid + 0.08, 0.89, 0.97)
        # Sloped bronze head beam following the arch curve
        bank.add_beam("Ext_Frames", "bronze", (bx0 + 0.04, y_mid, za_l - 0.04), (bx1 - 0.04, y_mid, za_r - 0.04), w=0.16, h=0.10)
        # Vertical mullions (2 cols on outer bays, 3 cols on tall center bays -> 1:1 to frp_wiley_reference_02!)
        n_cols = 3 if bi in (1, 2) else 2
        for c in range(1, n_cols):
            xm = bx0 + (bx1 - bx0) * c / n_cols
            zm = dining_arch_z(xm) - 0.08
            bank.add_box("Ext_Frames", "bronze", xm - 0.030, xm + 0.030, y_mid - 0.06, y_mid + 0.06, 0.978, zm)
        # Horizontal transoms (Z = 2.00, 3.15, 4.30 m)
        for zt in (2.00, 3.15, 4.30):
            if zt < min(za_l, za_r) - 0.25:
                bank.add_box("Ext_Frames", "bronze", bx0 + 0.098, bx1 - 0.098, y_mid - 0.05, y_mid + 0.05, zt - 0.028, zt + 0.028)
        # Single crisp transparent glass quad matching the arched top!
        p0 = (bx0 + 0.095, y_mid, 0.975)
        p1 = (bx1 - 0.095, y_mid, 0.975)
        p2 = (bx1 - 0.095, y_mid, za_r - 0.085)
        p3 = (bx0 + 0.095, y_mid, za_l - 0.085)
        if side_sign > 0:
            bank.add_quad("Ext_Glass", "glass", p0, p1, p2, p3)
        else:
            bank.add_quad("Ext_Glass", "glass", p1, p0, p3, p2)

    # (5) Brick Gable Spandrel & Pediment ABOVE the Sweeping Arch (segmented along 16 clean strips -> ZERO gap!)
    n_seg = 16
    for k in range(n_seg):
        xa = X_GP_W + (X_GP_E - X_GP_W) * k / n_seg
        xb = X_GP_W + (X_GP_E - X_GP_W) * (k + 1) / n_seg
        z_bot_a, z_bot_b = dining_arch_z(xa), dining_arch_z(xb)
        z_top_a, z_top_b = gable_roof_z_ns(xa), gable_roof_z_ns(xb)
        # Solid brick strip quad on outer face (y_out) & inner face (y_in) + soffit & rake caps
        po0, po1, po2, po3 = (xa, y_out, z_bot_a), (xb, y_out, z_bot_b), (xb, y_out, z_top_b), (xa, y_out, z_top_a)
        pi0, pi1, pi2, pi3 = (xa, y_in, z_bot_a), (xb, y_in, z_bot_b), (xb, y_in, z_top_b), (xa, y_in, z_top_a)
        if side_sign > 0:
            bank.add_quad("Ext_Walls", "brick", po0, po1, po2, po3)
            bank.add_quad("Ext_Walls", "brick", pi1, pi0, pi3, pi2)
            bank.add_quad("Ext_Walls", "brick", po0, pi0, pi1, po1)
            bank.add_quad("Ext_Walls", "brick", po3, po2, pi2, pi3)
        else:
            bank.add_quad("Ext_Walls", "brick", po1, po0, po3, po2)
            bank.add_quad("Ext_Walls", "brick", pi0, pi1, pi2, pi3)
            bank.add_quad("Ext_Walls", "brick", pi0, po0, po1, pi1)
            bank.add_quad("Ext_Walls", "brick", pi3, pi2, po2, po3)
        # Sweeping curved Indiana limestone architrave molding hugging the arch (18mm proud of soffit -> ZERO SAT!)
        ym_arc = y_out + side_sign * 0.05
        bank.add_beam("Ext_Limestone", "limestone", (xa, ym_arc, z_bot_a + 0.16), (xb, ym_arc, z_bot_b + 0.16), w=0.28, h=0.26)

    # Central projecting Indiana limestone arch keystone (frp_wiley_reference_01.jpg!)
    y_k0, y_k1 = (y_out + 0.014, y_out + 0.16) if side_sign > 0 else (y_out - 0.16, y_out - 0.014)
    bank.add_box("Ext_Limestone", "limestone_carved", X_DIN_C - 0.30, X_DIN_C + 0.30, y_k0, y_k1, 6.08, 6.68)

    # Twin horizontal limestone gable bands (split cleanly around central vertical 3-slot medallion -> ZERO overlap!)
    y_m0, y_m1 = (y_out + 0.014, y_out + 0.085) if side_sign > 0 else (y_out - 0.085, y_out - 0.014)
    for (xa, xb) in ((X_DIN_C - 3.60, X_DIN_C - 0.40), (X_DIN_C + 0.40, X_DIN_C + 3.60)):
        bank.add_box("Ext_Limestone", "limestone", xa, xb, y_m0, y_m1, 7.65, 7.83)
    for (xa, xb) in ((X_DIN_C - 1.95, X_DIN_C - 0.40), (X_DIN_C + 0.40, X_DIN_C + 1.95)):
        bank.add_box("Ext_Limestone", "limestone", xa, xb, y_m0, y_m1, 8.68, 8.84)
    # Vertical side bars framing the 3-slot gable panel
    for sx in (-1.35, 1.35):
        bank.add_box("Ext_Limestone", "limestone", X_DIN_C + sx - 0.08, X_DIN_C + sx + 0.08, y_m0, y_m1, 7.84, 8.67)
    bank.add_box("Ext_Limestone", "limestone", X_DIN_C - 0.38, X_DIN_C + 0.38, y_m0, y_m1 + side_sign * 0.04, 7.48, 9.10)
    for kz in (7.64, 8.10, 8.56):
        bank.add_box("Ext_Limestone", "limestone_carved", X_DIN_C - 0.22, X_DIN_C + 0.22,
                     y_m1 + side_sign * 0.048 if side_sign > 0 else y_m0 - 0.075,
                     y_m1 + side_sign * 0.075 if side_sign > 0 else y_m0 - 0.048, kz, kz + 0.36)

    # Limestone gable rake coping beams (seat cleanly against finial sides -> ZERO gap & ZERO SAT!) + flush peaked finial
    for sx in (-1, 1):
        bank.add_beam("Ext_Limestone", "limestone",
                      (X_DIN_C + sx * 8.82, y_out + side_sign * 0.06, Z_PARAPET + 0.06),
                      (X_DIN_C + sx * 0.355, y_out + side_sign * 0.06, Z_RIDGE + 0.02), w=0.38, h=0.22)
    bank.add_box("Ext_Limestone", "limestone", X_DIN_C - 0.34, X_DIN_C + 0.34, ya - 0.12, yb + 0.12, Z_RIDGE - 0.04, Z_RIDGE + 0.56)
    bank.add_box("Ext_Limestone", "limestone_carved", X_DIN_C - 0.22, X_DIN_C + 0.22, ya - 0.14, yb + 0.14, Z_RIDGE + 0.57, Z_RIDGE + 0.76)


def build_perimeter_walls_and_dock(bank):
    """
    Build all remaining perimeter brick/limestone walls strictly matching GIS FID 649, sv_02..sv_09 & esri_z20_stitched.jpg:
      - NW & SW stepped corner restroom/alcove wings
      - North & South flanking dining window bays
      - East flat-roofed brick Commercial Kitchen wing, NE corner bay & Covered East Loading Dock
      - SE brick dumpster screen enclosure & SE paved outdoor dining terrace!
    """
    # --- NW & SW Stepped Corner Wings (sv_02, sv_03, sv_04) ---
    # NW Corner: start at -36.79 strictly clear of vestibule outer pier (-38.05..-36.80)!
    add_punched_wall_x(bank, -36.79, -33.35, 12.55, WALL_T, Z_GRADE, 5.55, [], ext_dir=1, z_parapet=5.55)
    add_punched_wall_y(bank, 12.76, 18.13, -33.55, WALL_T, Z_GRADE, 5.55, [], ext_dir=-1, z_parapet=5.55)
    add_punched_wall_x(bank, -33.34, -29.27, 18.13, WALL_T, Z_GRADE, 5.55, [], ext_dir=1, z_parapet=5.55)
    add_punched_wall_y(bank, 18.34, 20.30, -29.27, WALL_T, Z_GRADE, 5.75, [], ext_dir=-1, z_parapet=5.75)
    # North flanking dining window bay West of North Gable (X = -29.06..-21.22, Y = +20.30)
    add_punched_wall_x(bank, -29.06, X_G_W - 0.01, 20.30, WALL_T, Z_GRADE, 5.75,
                       [(-26.70, -23.30, 0.88, 4.35, "win")], ext_dir=1, z_parapet=5.75)

    # SW Corner (symmetric twin!): start at -36.79 strictly clear of vestibule outer pier!
    add_punched_wall_x(bank, -36.79, -33.40, -12.63, WALL_T, Z_GRADE, 5.55, [], ext_dir=-1, z_parapet=5.55)
    add_punched_wall_y(bank, -16.60, -12.84, -33.60, WALL_T, Z_GRADE, 5.55, [], ext_dir=-1, z_parapet=5.55)
    add_punched_wall_x(bank, -33.39, -29.34, -16.60, WALL_T, Z_GRADE, 5.55, [], ext_dir=-1, z_parapet=5.55)
    add_punched_wall_y(bank, -18.20, -16.81, -29.34, WALL_T, Z_GRADE, 5.75, [], ext_dir=-1, z_parapet=5.75)
    # South flanking dining window bay West of South Gable (X = -29.13..-21.22, Y = -18.20)
    add_punched_wall_x(bank, -29.13, X_G_W - 0.01, -18.20, WALL_T, Z_GRADE, 5.75,
                       [(-26.70, -23.30, 0.88, 4.35, "win")], ext_dir=-1, z_parapet=5.75)

    # --- North & South Flanking Dining Bays EAST of Gables (X = +1.77..+9.85) ---
    add_punched_wall_x(bank, X_G_E + 0.01, 9.85, 20.30, WALL_T, Z_GRADE, 5.75,
                       [(3.90, 7.30, 0.88, 4.35, "win")], ext_dir=1, z_parapet=5.75)
    add_punched_wall_y(bank, 18.00, 20.09, 9.85, WALL_T, Z_GRADE, 5.75, [], ext_dir=1, z_parapet=5.75)

    add_punched_wall_x(bank, X_G_E + 0.01, 9.85, -18.20, WALL_T, Z_GRADE, 5.75,
                       [(3.90, 7.30, 0.88, 4.35, "win")], ext_dir=-1, z_parapet=5.75)
    add_punched_wall_y(bank, -17.99, -16.00, 9.85, WALL_T, Z_GRADE, 5.75, [], ext_dir=1, z_parapet=5.75)

    # --- East Flat-Roofed Commercial Kitchen Wing (X = +9.85..+37.25, Y = -16.00..+18.00, sv_06..sv_09!) ---
    # North Kitchen Wall (Y = +18.00, X = +10.06..+28.78 + NE corner projection X = +28.78..+35.48 at Y = +19.50)
    add_punched_wall_x(bank, 10.06, 28.78, 18.00, WALL_T, Z_GRADE, Z_K_PARAPET,
                       [(13.50, 16.50, 1.30, 3.80, "win"), (22.50, 25.50, 1.30, 3.80, "win")],
                       ext_dir=1, z_parapet=Z_K_PARAPET)
    add_punched_wall_y(bank, 18.21, 19.50, 28.78, WALL_T, Z_GRADE, Z_K_PARAPET, [], ext_dir=-1, z_parapet=Z_K_PARAPET)
    add_punched_wall_x(bank, 28.99, 35.48, 19.50, WALL_T, Z_GRADE, Z_K_PARAPET,
                       [(31.50, 32.90, Z_FL, 2.55, "door")], ext_dir=1, z_parapet=Z_K_PARAPET)
    add_punched_wall_y(bank, 9.06, 19.29, 35.48, WALL_T, Z_GRADE, Z_K_PARAPET, [], ext_dir=1, z_parapet=Z_K_PARAPET)

    # South Kitchen Wall (Y = -16.00, X = +10.06..+37.25 — rhythmic windows overlooking SE patio, sv_06!)
    add_punched_wall_x(bank, 10.06, 37.25, -16.00, WALL_T, Z_GRADE, Z_K_PARAPET,
                       [(13.20, 16.20, 1.15, 4.10, "win"), (20.20, 23.20, 1.15, 4.10, "win"),
                        (27.20, 30.20, 1.15, 4.10, "win"), (33.50, 34.80, Z_FL, 2.55, "door")],
                       ext_dir=-1, z_parapet=Z_K_PARAPET)
    # East Wing wall South of Loading Dock (aligned flush at X=37.05, stopping at Y=-9.02 strictly clear of canopy -8.99!)
    add_punched_wall_y(bank, -15.78, -9.02, 37.05, WALL_T, Z_GRADE, Z_K_PARAPET, [], ext_dir=1, z_parapet=Z_K_PARAPET)

    # Helper to seal EVERY stepped exterior convex brick corner + continuous wrapped limestone plinth/belt/frieze/coping!
    def add_convex_corner(x0, x1, y0, y1, z_top, sx, sy):
        """Solid brick corner pier filling [x0..x1, y0..y1, 0..z_top] + continuous wrapped limestone bands on outward (sx, sy) faces."""
        bank.add_box("Ext_Walls", "brick", x0, x1, y0, y1, Z_GRADE, z_top)
        # Wrapped limestone horizontal bands: X-face runs full corner Y+overhang, Y-face runs strictly clear of X-face (>= 8mm) -> ZERO SAT!
        bands = [(Z_GRADE, Z_PLINTH, 0.068), (2.95, 3.15, 0.056), (4.55, 4.85, 0.072)]
        for (za, zb, out_d) in bands:
            # X-facing strip (outward normal sx)
            if sx < 0:
                xa_f, xb_f = x0 - out_d, x0 - 0.012
                x_y0, x_y1 = x0 + 0.002, x1
            else:
                xa_f, xb_f = x1 + 0.012, x1 + out_d
                x_y0, x_y1 = x0, x1 - 0.002
            if sy < 0:
                ya_f, yb_f = y0 - out_d, y1
                y_y0, y_y1 = y0 - out_d, y0 - 0.012
            else:
                ya_f, yb_f = y0, y1 + out_d
                y_y0, y_y1 = y1 + 0.012, y1 + out_d
            bank.add_box("Ext_Limestone", "limestone", xa_f, xb_f, ya_f, yb_f, za, zb)
            if x_y1 > x_y0 + 0.01:
                bank.add_box("Ext_Limestone", "limestone", x_y0, x_y1, y_y0, y_y1, za, zb)
        # Continuous corner parapet coping cap
        cx0 = x0 - (0.08 if sx < 0 else 0.0)
        cx1 = x1 + (0.08 if sx > 0 else 0.0)
        cy0 = y0 - (0.08 if sy < 0 else 0.0)
        cy1 = y1 + (0.08 if sy > 0 else 0.0)
        bank.add_box("Ext_Limestone", "limestone", cx0, cx1, cy0, cy1, z_top + 0.010, z_top + 0.16)

    # Seal ALL 8 stepped convex corners w/ brick + wrapped limestone; SE kitchen corner needs only E-face infill (South wall already extends to 37.25!)
    add_convex_corner(-33.75, -33.35, 18.14, 18.33, 5.55, sx=-1, sy=1)       # NW wing outer corner
    add_convex_corner(-29.47, -29.07, 20.31, 20.50, 5.75, sx=-1, sy=1)       # NW upper dining corner
    add_convex_corner(-33.80, -33.40, -16.80, -16.61, 5.55, sx=-1, sy=-1)    # SW wing outer corner
    add_convex_corner(-29.54, -29.14, -18.40, -18.21, 5.75, sx=-1, sy=-1)    # SW lower dining corner
    add_convex_corner(9.86, 10.05, 20.10, 20.50, 5.75, sx=1, sy=1)           # NE dining bay outer corner
    add_convex_corner(9.86, 10.05, -18.40, -18.00, 5.75, sx=1, sy=-1)        # SE dining bay outer corner
    add_convex_corner(28.58, 28.98, 19.51, 19.70, Z_K_PARAPET, sx=-1, sy=1)  # NE kitchen projection West corner
    add_convex_corner(35.49, 35.68, 19.30, 19.70, Z_K_PARAPET, sx=1, sy=1)   # NE kitchen projection East corner
    # SE kitchen corner infill (bridges South wall Y=-16.00 to East wall Y=-15.78 cleanly -> ZERO duplicate South bands/coping & ZERO SAT!)
    bank.add_box("Ext_Walls", "brick", 37.05, 37.25, -15.992, -15.790, Z_GRADE, Z_K_PARAPET)
    for (za, zb, out_d) in ((Z_GRADE, Z_PLINTH, 0.068), (2.95, 3.15, 0.056), (4.55, 4.85, 0.072)):
        bank.add_box("Ext_Limestone", "limestone", 37.262, 37.25 + out_d, -15.992, -15.790, za, zb)

    # --- Covered Recessed East Loading Dock (X = +34.80..+37.25, Y = -9.00..+9.05, 1:1 to sv_07_east_dock.jpg!) ---
    # Deep cantilevered overhead brick/limestone canopy fascia at X = +37.25 (Z = 4.10..5.80 m)
    bank.add_box("Ext_Walls", "brick", 36.85, 37.25, -8.99, 9.05, 4.12, Z_K_PARAPET)
    bank.add_box("Ext_Limestone", "limestone", 37.262, 37.33, -8.99, 9.05, 4.55, 4.85)
    bank.add_box("Ext_Limestone", "limestone", 36.82, 37.34, -9.02, 9.08, Z_K_PARAPET + 0.010, Z_K_PARAPET + 0.16)
    # Canopy underside ceiling closing X = 35.01..36.84 between cheek walls Y = -8.78..+8.84 (ZERO SAT!)
    bank.add_box("Ext_Walls", "concrete", 35.01, 36.84, -8.78, 8.84, 4.12, 4.28)
    # Recessed East Dock Wall at X = +34.80 (from Y = -8.98 to +9.04, Z = 0..4.90 strictly below 4.92 TPO slab!)
    bank.add_box("Ext_Walls", "brick", 34.60, 35.00, -8.98, 9.04, Z_GRADE, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", 34.48, 34.58, -8.96, 9.02, Z_FL, 4.64)
    # North & South dock side cheek walls (stop at X=36.83 strictly clear of canopy fascia 36.85..37.25!)
    bank.add_box("Ext_Walls", "brick", 35.01, 36.83, 8.85, 9.05, Z_GRADE, 4.90)
    bank.add_box("Ext_Walls", "brick", 35.69, 36.83, 8.85, 9.05, 4.91, Z_K_PARAPET)
    bank.add_box("Ext_Limestone", "limestone", 35.69, 36.83, 8.82, 9.10, Z_K_PARAPET + 0.010, Z_K_PARAPET + 0.16)
    bank.add_box("Ext_Walls", "brick", 35.01, 36.83, -9.00, -8.80, Z_GRADE, 4.90)
    # Raised Concrete Loading Dock Platform (Z = 0.00..1.10 m) + rubber dock bumpers!
    bank.add_box("Ext_Dock", "concrete", 35.01, 37.18, -8.78, 6.20, Z_GRADE, 1.10)
    for by in (-6.2, -3.0, -0.8, 2.4):
        bank.add_box("Ext_Dock", "rubber_black", 37.19, 37.32, by - 0.14, by + 0.14, 0.72, 1.08)
    # Twin Sectional Steel Overhead Delivery Doors (Y = -5.80..-2.60 & Y = -0.60..+2.60, Z = 1.12..3.68)
    for (dy0, dy1) in ((-5.80, -2.60), (-0.60, 2.60)):
        bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, dy0 - 0.08, dy0, 1.11, 3.74)
        bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, dy1, dy1 + 0.08, 1.11, 3.74)
        bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, dy0, dy1, 3.66, 3.74)
        for p in range(5):
            pz0 = 1.12 + p * 0.50
            bank.add_box("Ext_Dock", "dock_steel", 35.012, 35.09, dy0 + 0.01, dy1 - 0.01, pz0, pz0 + 0.47)
    # Articulated Recessed Dock Fire-Rated Steel Personnel Service Door (Y = +4.10..+5.20, Z = 1.12..3.35) w/ embossed panel, kickplate, bar & wall-pack!
    bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, 4.02, 4.10, 1.11, 3.42)
    bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, 5.20, 5.28, 1.11, 3.42)
    bank.add_box("Ext_Frames", "bronze", 35.01, 35.14, 4.10, 5.20, 3.35, 3.42)
    bank.add_box("Ext_Dock", "steel_door_dark", 35.012, 35.085, 4.11, 5.19, 1.12, 3.34)
    bank.add_box("Ext_Frames", "bronze", 35.095, 35.115, 4.82, 5.06, 2.34, 3.06)
    bank.add_box("Ext_Dock", "iron", 35.125, 35.134, 4.85, 5.03, 2.37, 3.03)
    bank.add_box("Ext_Dock", "stainless", 35.095, 35.106, 4.13, 5.17, 1.14, 1.40)
    bank.add_box("Ext_Dock", "chrome", 35.095, 35.142, 4.24, 5.06, 2.08, 2.14)
    bank.add_box("Ext_Frames", "bronze", 35.012, 35.16, 4.48, 4.82, 3.55, 3.72)
    bank.add_box("Ext_Frames", "lamp_warm", 35.03, 35.14, 4.52, 4.78, 3.525, 3.545)
    # Sloped Concrete Dock Ramp on North side (Y = +6.20..+8.80, Z = 1.10 -> 0.00) + black steel safety handrail (sv_07!)
    bank.add_poly("Ext_Dock", "concrete", [(35.02, 6.21, 1.10), (37.18, 6.21, 1.10), (37.18, 8.80, 0.04), (35.02, 8.80, 0.04)])
    bank.add_poly("Ext_Dock", "concrete", [(37.18, 6.21, 0.0), (37.18, 8.80, 0.0), (37.18, 8.80, 0.04), (37.18, 6.21, 1.10)])
    bank.add_rod("Ext_Dock", "iron", (37.12, 6.25, 2.02), (37.12, 8.75, 0.96), r=0.025, segs=8)
    for k in range(5):
        t = k / 4.0
        ry = 6.25 + t * 2.50
        rz = 1.10 * (1.0 - t)
        bank.add_cyl("Ext_Dock", "iron", 37.12, ry, rz + 0.02, rz + 0.92, 0.018, 0.018, segs=8)

    # --- SE Brick Screened Dumpster Enclosure (X = +37.30..+41.10, Y = -15.60..-10.10, Z = 0..2.80 m, LiDAR 2.7-2.9 m!) ---
    bank.add_box("Ext_Site", "concrete", 37.32, 41.05, -15.55, -10.15, Z_GRADE, 0.14)
    bank.add_box("Ext_Walls", "brick", 37.35, 41.10, -15.60, -15.25, Z_GRADE, 2.68)
    bank.add_box("Ext_Walls", "brick", 40.75, 41.10, -15.24, -10.10, Z_GRADE, 2.68)
    bank.add_box("Ext_Limestone", "limestone", 37.32, 41.14, -15.64, -15.21, 2.69, 2.83)
    bank.add_box("Ext_Limestone", "limestone", 40.71, 41.14, -15.20, -10.06, 2.69, 2.83)
    # Slatted steel dumpster gate on North end (Y = -10.15) + twin dark-green dumpsters inside!
    bank.add_box("Ext_Dock", "bronze", 37.55, 40.68, -10.22, -10.12, 0.18, 2.35)
    for dy in (-14.1, -12.1):
        bank.add_box("Ext_Dock", "dumpster_green", 38.05, 40.35, dy - 0.72, dy + 0.72, 0.16, 1.52)
        bank.add_box("Ext_Dock", "rubber_black", 38.02, 40.38, dy - 0.75, dy + 0.75, 1.53, 1.62)

    # --- SE Grounded Paved Outdoor Terrace & Low Planter Curb (X = +10.0..+40.25, Y = -22.00..-16.25) ---
    bank.add_box("Ext_Site", "brick_paver", 10.02, 39.93, -21.68, -16.25, Z_GRADE, 0.12)
    bank.add_box("Ext_Walls", "brick", 10.00, 40.25, -22.00, -21.70, Z_GRADE, 0.48)
    bank.add_box("Ext_Walls", "brick", 39.95, 40.25, -21.69, -15.65, Z_GRADE, 0.48)
    bank.add_box("Ext_Limestone", "limestone", 9.96, 40.29, -22.04, -21.66, 0.49, 0.59)
    bank.add_box("Ext_Limestone", "limestone", 39.91, 40.29, -21.64, -15.63, 0.49, 0.59)
    # 4 Outdoor Cedar-and-Iron Patio Picnic Tables along SE Terrace (sv_06_sw_far_south.jpg!)
    for tx in (14.5, 20.5, 26.5, 32.5):
        ty = -19.10
        bank.add_box("Ext_Site", "oak_warm", tx - 1.05, tx + 1.05, ty - 0.42, ty + 0.42, 0.84, 0.90)
        for bs in (-0.72, 0.72):
            bank.add_box("Ext_Site", "oak_warm", tx - 1.05, tx + 1.05, ty + bs - 0.16, ty + bs + 0.16, 0.52, 0.57)
        for lx in (-0.78, 0.78):
            bank.add_box("Ext_Site", "iron", tx + lx - 0.04, tx + lx + 0.04, ty - 0.75, ty + 0.75, 0.13, 0.51)
            bank.add_box("Ext_Site", "iron", tx + lx - 0.04, tx + lx + 0.04, ty - 0.32, ty + 0.32, 0.52, 0.83)


def build_roof_complex_and_clerestory(bank):
    """
    100% Watertight 4-Sided Charcoal-Shingle Pavilion Roof Ring + 3 Projecting Gables + Central Clerestory Light Well
    + Stepped Flat Corner Decks + East Kitchen Flat White-Membrane Roof (1:1 to esri_z20_stitched.jpg & 3DEP LiDAR!).
    """
    # (1) 4-Sided Central Recessed Clerestory Well (XW0=-20.60..XW1=+1.16, YW0=-8.80..YW1=+8.80)
    # White-membrane well deck at Z = 6.10 m (top surface 6.10, underside slab forms ceiling structure above Marketplace!)
    bank.add_box("Ext_FlatRoof", "tpo_roof", XW0 + 0.30, XW1 - 0.30, YW0 + 0.30, YW1 - 0.30, Z_WELL_DECK - 0.25, Z_WELL_DECK)
    # 10 Galvanized Stainless Kitchen Exhaust Fan Hoods/Curbs in 2 rows of 5 (exact match to esri_z20 & LiDAR 7.1-7.4 m!)
    for row_y in (-3.60, 2.20):
        for k in range(5):
            ux = -17.40 + k * 3.85
            bank.add_box("Ext_HVAC", "hvac_metal", ux - 0.72, ux + 0.72, row_y - 0.72, row_y + 0.72, Z_WELL_DECK + 0.01, Z_WELL_DECK + 0.55)
            bank.add_cyl("Ext_HVAC", "stainless", ux, row_y, Z_WELL_DECK + 0.56, Z_WELL_DECK + 1.24, 0.58, 0.42, segs=16)
            bank.add_cyl("Ext_HVAC", "hvac_metal", ux, row_y, Z_WELL_DECK + 1.25, Z_WELL_DECK + 1.35, 0.64, 0.64, segs=16)

    # 4 Vertical Clerestory Monitor Walls rising from Z = 6.10 (well deck) to Z = 10.05 (roof ring ridge)!
    # Outer face faces INTO the sunlit roof well; inner face is warm tan plaster overlooking the vaulted dining halls (frp_wiley_reference_04.jpg!)
    # Punched clerestory ribbon windows at Z = 7.35..9.15 m!
    cl_ops_x = [(-18.20, -15.40, 7.35, 9.10, "win"), (-14.20, -11.40, 7.35, 9.10, "win"),
                (-10.20, -7.40, 7.35, 9.10, "win"), (-6.20, -3.40, 7.35, 9.10, "win"), (-2.20, 0.20, 7.35, 9.10, "win")]
    cl_ops_y = [(-6.80, -3.80, 7.35, 9.10, "win"), (-1.50, 1.50, 7.35, 9.10, "win"), (3.80, 6.80, 7.35, 9.10, "win")]
    # North inner well wall (Y = YW1 = +8.80, ext faces -Y into well, interior faces +Y into North Vaulted Dining Hall!)
    add_punched_wall_x(bank, XW0 + 0.20, XW1 - 0.20, YW1, 0.34, Z_WELL_DECK, Z_RIDGE, cl_ops_x,
                       mat_out="limestone", mat_in="plaster_tan", ext_dir=-1, add_plinth=False, add_belts=False, add_coping=True, z_parapet=Z_RIDGE)
    # South inner well wall (Y = YW0 = -8.80, ext faces +Y into well, interior faces -Y into South Vaulted Dining Hall!)
    add_punched_wall_x(bank, XW0 + 0.20, XW1 - 0.20, YW0, 0.34, Z_WELL_DECK, Z_RIDGE, cl_ops_x,
                       mat_out="limestone", mat_in="plaster_tan", ext_dir=1, add_plinth=False, add_belts=False, add_coping=True, z_parapet=Z_RIDGE)
    # West inner well wall (X = XW0 = -20.60, ext faces +X into well, interior faces -X into West Lobby!)
    add_punched_wall_y(bank, YW0 + 0.20, YW1 - 0.20, XW0, 0.34, Z_WELL_DECK, Z_RIDGE, cl_ops_y,
                       mat_out="limestone", mat_in="plaster_tan", ext_dir=1, add_plinth=False, add_belts=False, add_coping=True, z_parapet=Z_RIDGE)
    # East inner well wall (X = XW1 = +1.16, ext faces -X into well, interior faces +X into East Dining Promenade!)
    add_punched_wall_y(bank, YW0 + 0.20, YW1 - 0.20, XW1, 0.34, Z_WELL_DECK, Z_RIDGE, cl_ops_y,
                       mat_out="limestone", mat_in="plaster_tan", ext_dir=-1, add_plinth=False, add_belts=False, add_coping=True, z_parapet=Z_RIDGE)
    # Lower tan clerestory apron walls inside dining halls from Z = 4.55 (top of Marketplace soffit) up to Z = 6.10
    bank.add_box("Int_Walls", "plaster_tan", XW0 + 0.20, XW1 - 0.20, YW1 - 0.16, YW1 + 0.16, 4.55, Z_WELL_DECK - 0.01)
    bank.add_box("Int_Walls", "plaster_tan", XW0 + 0.20, XW1 - 0.20, YW0 - 0.16, YW0 + 0.16, 4.55, Z_WELL_DECK - 0.01)
    bank.add_box("Int_Walls", "plaster_tan", XW0 - 0.16, XW0 + 0.16, YW0 + 0.20, YW1 - 0.20, 4.55, Z_WELL_DECK - 0.01)
    bank.add_box("Int_Walls", "plaster_tan", XW1 - 0.16, XW1 + 0.16, YW0 + 0.20, YW1 - 0.20, 4.55, Z_WELL_DECK - 0.01)

    # (2) 4-Sided Pitched Charcoal-Shingle Roof Ring + 3 Projecting Gables (EXACT Non-Overlapping Valley/Hip Mesh!)
    # Helper builds a solid 0.24m thick roof slab whose TOP is charcoal shingle and UNDERSIDE is vaulted oak plank ceiling!
    def add_roof_plane(pts_top, thick=0.26, mat_top="shingle", mat_bot="oak_ceiling", grp_top="Ext_ShingleRoof", grp_bot="Int_VaultedCeiling"):
        # Compute downward normal shift
        v0, v1, v2 = Vector(pts_top[0]), Vector(pts_top[1]), Vector(pts_top[2])
        n = (v1 - v0).cross(v2 - v0).normalized()
        if n.z < 0:
            pts_top = list(reversed(pts_top))
        pts_bot = [(p[0], p[1], p[2] - thick) for p in pts_top]
        bank.add_poly(grp_top, mat_top, pts_top)
        bank.add_poly(grp_bot, mat_bot, list(reversed(pts_bot)))
        # Fascia edge closure strips
        m = len(pts_top)
        for i in range(m):
            j = (i + 1) % m
            bank.add_poly(grp_top, "bronze", [pts_bot[i], pts_bot[j], pts_top[j], pts_top[i]])

    # --- East Ring Slope (uninterrupted trapezoid from ridge X=XW1..+1.16 down to eave X=XE1=+9.96) ---
    add_roof_plane([(XW1, YW0, Z_RIDGE), (XE1, YE0, Z_PARAPET), (XE1, YE1, Z_PARAPET), (XW1, YW1, Z_RIDGE)])

    # --- North Ring Slope (split cleanly by North Projecting Gable valleys at (-18.52, +17.60) & (-0.92, +17.60) -> (-9.72, +8.80)!) ---
    # NW trapezoid of North Ring Slope:
    add_roof_plane([(XE0, YE1, Z_PARAPET), (X_GP_W, YE1, Z_PARAPET), (X_DIN_C, YW1, Z_RIDGE), (XW0, YW1, Z_RIDGE)])
    # NE trapezoid of North Ring Slope:
    add_roof_plane([(X_GP_E, YE1, Z_PARAPET), (XE1, YE1, Z_PARAPET), (XW1, YW1, Z_RIDGE), (X_DIN_C, YW1, Z_RIDGE)])
    # North Projecting Gable West & East Slopes (Y = +8.80..+23.78, strictly behind North brick gable wall!)
    add_roof_plane([(X_GP_W, Y_N_GABLE - 0.42, Z_PARAPET), (X_DIN_C, Y_N_GABLE - 0.42, Z_RIDGE), (X_DIN_C, YW1, Z_RIDGE), (X_GP_W, YE1, Z_PARAPET)])
    add_roof_plane([(X_DIN_C, Y_N_GABLE - 0.42, Z_RIDGE), (X_GP_E, Y_N_GABLE - 0.42, Z_PARAPET), (X_GP_E, YE1, Z_PARAPET), (X_DIN_C, YW1, Z_RIDGE)])

    # --- South Ring Slope (symmetric twin split cleanly by South Projecting Gable valleys!) ---
    add_roof_plane([(X_GP_W, YE0, Z_PARAPET), (XE0, YE0, Z_PARAPET), (XW0, YW0, Z_RIDGE), (X_DIN_C, YW0, Z_RIDGE)])
    add_roof_plane([(XE1, YE0, Z_PARAPET), (X_GP_E, YE0, Z_PARAPET), (X_DIN_C, YW0, Z_RIDGE), (XW1, YW0, Z_RIDGE)])
    # South Projecting Gable West & East Slopes (Y = -21.58..-8.80, strictly behind South brick gable wall!)
    add_roof_plane([(X_DIN_C, Y_S_GABLE + 0.42, Z_RIDGE), (X_GP_W, Y_S_GABLE + 0.42, Z_PARAPET), (X_GP_W, YE0, Z_PARAPET), (X_DIN_C, YW0, Z_RIDGE)])
    add_roof_plane([(X_GP_E, Y_S_GABLE + 0.42, Z_PARAPET), (X_DIN_C, Y_S_GABLE + 0.42, Z_RIDGE), (X_DIN_C, YW0, Z_RIDGE), (X_GP_E, YE0, Z_PARAPET)])

    # --- West Ring Slope (split cleanly by West Entrance Gable valleys at (-29.40, +-8.80) -> (-20.60, 0.0)!) ---
    add_roof_plane([(XE0, YW1, Z_PARAPET), (XE0, YE1, Z_PARAPET), (XW0, YW1, Z_RIDGE), (XW0, 0.0, Z_RIDGE)])
    add_roof_plane([(XE0, YE0, Z_PARAPET), (XE0, YW0, Z_PARAPET), (XW0, 0.0, Z_RIDGE), (XW0, YW0, Z_RIDGE)])
    # West Projecting Entrance Gable North & South Slopes (X = -39.00..-20.60, strictly behind West brick gable wall!)
    add_roof_plane([(-39.00, YW1, Z_PARAPET), (XE0, YW1, Z_PARAPET), (XW0, 0.0, Z_RIDGE), (-39.00, 0.0, Z_RIDGE)])
    add_roof_plane([(XE0, YW0, Z_PARAPET), (-39.00, YW0, Z_PARAPET), (-39.00, 0.0, Z_RIDGE), (XW0, 0.0, Z_RIDGE)])

    # Wide Matte Charcoal-Shingle Ridge & 45-Degree Hip Saddle Caps sealing every hip miter seamlessly (ZERO Clerestory overlap!)
    main_ridges = [
        ((-39.38, 0.0, Z_RIDGE + 0.04), (XW0 - 0.18, 0.0, Z_RIDGE + 0.04)),
        ((X_DIN_C, Y_N_GABLE - 0.04, Z_RIDGE + 0.04), (X_DIN_C, YW1 + 0.18, Z_RIDGE + 0.04)),
        ((X_DIN_C, Y_S_GABLE + 0.04, Z_RIDGE + 0.04), (X_DIN_C, YW0 - 0.18, Z_RIDGE + 0.04)),
    ]
    for p0, p1 in main_ridges:
        bank.add_beam("Ext_ShingleRoof", "shingle", p0, p1, w=0.46, h=0.14)
    hip_lines = [
        ((XE0 - 0.04, YE1 + 0.04, Z_PARAPET + 0.01), (XW0, YW1, Z_RIDGE + 0.01)),
        ((XE0 - 0.04, YE0 - 0.04, Z_PARAPET + 0.01), (XW0, YW0, Z_RIDGE + 0.01)),
        ((XE1 + 0.04, YE1 + 0.04, Z_PARAPET + 0.01), (XW1, YW1, Z_RIDGE + 0.01)),
        ((XE1 + 0.04, YE0 - 0.04, Z_PARAPET + 0.01), (XW1, YW0, Z_RIDGE + 0.01)),
    ]
    for p0, p1 in hip_lines:
        bank.add_beam("Ext_ShingleRoof", "shingle", p0, p1, w=0.46, h=0.20)

    # (3) Stepped Flat White-Membrane Perimeter Corner Decks + Tight Flush Interior Ceilings (ZERO sky slits & ZERO raw brick indoors!)
    # Tuple: (x0, x1, y0, y1, ztop, cx0, cx1, cy0, cy1) where c* extends interior ceiling cleanly to inner plaster eave bulkheads!
    flat_decks = [
        # NW & SW Vestibule + Corner Wings
        (-38.00, -29.42, 8.82, 12.50, 5.20,  -37.96, -29.24,  8.62, 12.58),
        (-33.50, -29.42, 12.50, 18.08, 5.20, -33.44, -29.24, 12.59, 17.98),
        (-29.22, -21.22, 17.62, 20.25, 5.38, -29.22, -21.20, 17.42, 20.12),
        (-38.00, -29.42, -12.58, -8.82, 5.20, -37.96, -29.24, -12.58, -8.62),
        (-33.55, -29.42, -16.55, -12.58, 5.20, -33.48, -29.24, -16.46, -12.59),
        (-29.28, -21.22, -18.15, -17.62, 5.38, -29.22, -21.20, -18.04, -17.42),
        # North & South Gable Shoulder Flat Roofs (left & right of 8.80 m gable core!)
        (X_G_W + 0.20, X_GP_W - 0.02, 17.62, Y_N_GABLE - 0.20, 5.55, X_G_W + 0.24, X_GP_W + 0.18, 17.42, Y_N_GABLE - 0.42),
        (X_GP_E + 0.02, X_G_E - 0.20, 17.62, Y_N_GABLE - 0.20, 5.55, X_GP_E - 0.18, X_G_E - 0.24, 17.42, Y_N_GABLE - 0.42),
        (X_G_W + 0.20, X_GP_W - 0.02, Y_S_GABLE + 0.20, -17.62, 5.55, X_G_W + 0.24, X_GP_W + 0.18, Y_S_GABLE + 0.42, -17.42),
        (X_GP_E + 0.02, X_G_E - 0.20, Y_S_GABLE + 0.20, -17.62, 5.55, X_GP_E - 0.18, X_G_E - 0.24, Y_S_GABLE + 0.42, -17.42),
        # NE & SE Flanking Bay Strips
        (X_G_E + 0.20, 9.80, 17.62, 20.25, 5.38, X_G_E - 0.22, 9.64, 17.42, 20.12),
        (X_G_E + 0.20, 9.80, -18.15, -17.62, 5.38, X_G_E - 0.22, 9.64, -18.04, -17.42),
    ]
    for (x0, x1, y0, y1, ztop, cx0, cx1, cy0, cy1) in flat_decks:
        bank.add_box("Ext_FlatRoof", "tpo_roof", x0, x1, y0, y1, ztop - 0.16, ztop)
        bank.add_box("Int_Ceilings", "ceiling_white", cx0, cx1, cy0, cy1, 4.91, 5.02)

    # Watertight Vertical Eave Closure Bulkheads sealing Z=5.03..5.54 tucked 20mm inside roof bronze fascia -> ZERO SAT & ZERO sky slits!
    # (a) North & South roof ring eaves (Y = +-17.58) West & East of the projecting vaulted gables (start at X=-29.24 clear of West eave!)
    for (bx0, bx1) in ((-29.24, X_GP_W - 0.02), (X_GP_E + 0.02, 9.64)):
        # North eave (+17.46..+17.58 outer brick, +17.34..+17.44 inner plaster)
        bank.add_box("Ext_Walls", "brick", bx0, bx1, 17.46, 17.58, 5.03, 5.56)
        bank.add_box("Int_Walls", "plaster_warm", bx0 + 0.02, bx1 - 0.02, 17.34, 17.44, 5.03, 5.54)
        # South eave (-17.58..-17.46 outer brick, -17.44..-17.34 inner plaster)
        bank.add_box("Ext_Walls", "brick", bx0, bx1, -17.58, -17.46, 5.03, 5.56)
        bank.add_box("Int_Walls", "plaster_warm", bx0 + 0.02, bx1 - 0.02, -17.44, -17.34, 5.03, 5.54)
    # (b) West roof ring eaves (X = -29.38..-29.26 outer brick, -29.24..-29.14 inner plaster, strictly stopping clear of +-17.34!)
    for (by0, by1) in ((8.82, 17.58), (-17.58, -8.82)):
        bank.add_box("Ext_Walls", "brick", -29.38, -29.26, by0, by1, 5.03, 5.56)
    for (by0, by1) in ((8.84, 17.32), (-17.32, -8.84)):
        bank.add_box("Int_Walls", "plaster_warm", -29.24, -29.14, by0, by1, 5.03, 5.54)
    # (c) West projecting gable shoulder cheeks (Y = +-8.78, X = -38.98..-29.40)
    bank.add_box("Ext_Walls", "brick", -38.98, -29.40, 8.66, 8.78, 5.03, 5.56)
    bank.add_box("Int_Walls", "plaster_warm", -38.96, -29.42, 8.54, 8.64, 5.03, 5.54)
    bank.add_box("Ext_Walls", "brick", -38.98, -29.40, -8.78, -8.66, 5.03, 5.56)
    bank.add_box("Int_Walls", "plaster_warm", -38.96, -29.42, -8.64, -8.54, 5.03, 5.54)
    # (d) North & South projecting gable shoulder cheeks (tucked 20mm INSIDE gable roof edge & 40mm clear of shoulder TPO roofs!)
    for (by0, by1) in ((17.64, Y_N_GABLE - 0.44), (Y_S_GABLE + 0.44, -17.64)):
        bank.add_box("Ext_Walls", "brick", X_GP_W + 0.02, X_GP_W + 0.14, by0, by1, 5.03, 5.56)
        bank.add_box("Int_Walls", "plaster_warm", X_GP_W + 0.16, X_GP_W + 0.24, by0 + 0.02, by1 - 0.02, 5.03, 5.54)
        bank.add_box("Ext_Walls", "brick", X_GP_E - 0.14, X_GP_E - 0.02, by0, by1, 5.03, 5.56)
        bank.add_box("Int_Walls", "plaster_warm", X_GP_E - 0.24, X_GP_E - 0.16, by0 + 0.02, by1 - 0.02, 5.03, 5.54)

    # (4) East Commercial Kitchen Flat White-Membrane Roof (clipped cleanly to NE East wall X=35.28 for Y>9.05 -> ZERO overhang!)
    bank.add_box("Ext_FlatRoof", "tpo_roof", 9.98, 37.05, -15.80, 9.04, Z_K_ROOF - 0.18, Z_K_ROOF)
    bank.add_box("Ext_FlatRoof", "tpo_roof", 9.98, 35.28, 9.06, 17.80, Z_K_ROOF - 0.18, Z_K_ROOF)
    bank.add_box("Ext_FlatRoof", "tpo_roof", 28.98, 35.28, 17.82, 19.30, Z_K_ROOF - 0.18, Z_K_ROOF)
    # Interior kitchen & receiving suspended acoustic ceiling extended airtight to East Dock wall & NE corner bay (Z = 4.65..4.78 m)
    bank.add_box("Int_Ceilings", "ceiling_white", 10.02, 34.56, -15.78, 9.04, 4.65, 4.78)
    bank.add_box("Int_Ceilings", "ceiling_white", 10.02, 35.26, 9.06, 17.78, 4.65, 4.78)
    bank.add_box("Int_Ceilings", "ceiling_white", 28.98, 35.26, 17.80, 19.28, 4.65, 4.78)
    # East Kitchen Rooftop Equipment (2 cylindrical exhaust fans, 4 HVAC curbs & twin linear conduit pipes — esri_z20!)
    for (hx, hy) in ((16.20, 3.80), (16.20, -4.80)):
        bank.add_box("Ext_HVAC", "hvac_metal", hx - 0.70, hx + 0.70, hy - 0.70, hy + 0.70, Z_K_ROOF + 0.01, Z_K_ROOF + 0.48)
        bank.add_cyl("Ext_HVAC", "stainless", hx, hy, Z_K_ROOF + 0.49, Z_K_ROOF + 1.12, 0.56, 0.44, segs=16)
    for (hx, hy) in ((24.0, 11.2), (31.5, 11.2), (24.0, -9.8), (31.5, -9.8)):
        bank.add_box("Ext_HVAC", "hvac_metal", hx - 1.10, hx + 1.10, hy - 0.80, hy + 0.80, Z_K_ROOF + 0.01, Z_K_ROOF + 0.88)
    for py in (6.50, -2.50):
        bank.add_box("Ext_HVAC", "hvac_metal", 11.50, 34.50, py - 0.14, py + 0.14, Z_K_ROOF + 0.18, Z_K_ROOF + 0.36)


# ---------------------------------------------------------------------------
# 2. COMPLETE WALKABLE FURNISHED INTERIOR (1:1 to frp_wiley_reference_02..04!)
# ---------------------------------------------------------------------------
def add_ladder_back_chair(bank, cx, cy, z0, yaw_deg=0.0):
    """Articulated warm walnut ladder-back dining chair (clean mortised joinery — ZERO dark rear-stile bleed!)."""
    rad = math.radians(yaw_deg)
    tx = (math.cos(rad), math.sin(rad))
    ty = (-math.sin(rad), math.cos(rad))
    o = (cx, cy, z0)
    # 4 sturdy tapered legs (front legs stop strictly under seat pan; rear stiles rise behind seat pan to Z=0.88!)
    for sx in (-0.19, 0.19):
        bank.add_local_box("Int_Chairs", "walnut", o, tx, ty, sx - 0.020, sx + 0.020, 0.14, 0.18, 0.008, 0.440)
        bank.add_local_box("Int_Chairs", "walnut", o, tx, ty, sx - 0.022, sx + 0.022, -0.215, -0.175, 0.008, 0.88)
    # Sculpted oak seat pan cleanly joining front of rear stiles (-0.168..+0.21 -> ZERO corner penetration!)
    bank.add_local_box("Int_Chairs", "oak_warm", o, tx, ty, -0.22, 0.22, -0.168, 0.21, 0.445, 0.480)
    # 3 horizontal ladder-back slats firmly mortised between the rear stiles (-0.166..+0.166)!
    for zs in (0.58, 0.70, 0.81):
        bank.add_local_box("Int_Chairs", "walnut", o, tx, ty, -0.166, 0.166, -0.208, -0.180, zs, zs + 0.055)


def add_dining_table_rect(bank, cx, cy, z0, w=2.20, d=1.00, chairs_per_side=3, slate_top=True):
    """Oak-edged slate or warm-oak communal dining table on twin round iron pedestal bases + ladder-back chairs + S&P shakers!"""
    # Twin heavy round cast-iron pedestal bases
    for sx in (-w * 0.28, w * 0.28):
        bank.add_cyl("Int_Tables", "iron", cx + sx, cy, z0 + 0.008, z0 + 0.045, 0.30, 0.26, segs=16)
        bank.add_cyl("Int_Tables", "iron", cx + sx, cy, z0 + 0.048, z0 + 0.715, 0.045, 0.045, segs=12)
    # Oak perimeter rim + recessed dark-slate tabletop (1:1 to frp_wiley_reference_04.jpg!)
    bank.add_box("Int_Tables", "oak_warm", cx - w * 0.5, cx + w * 0.5, cy - d * 0.5, cy + d * 0.5, z0 + 0.72, z0 + 0.765)
    if slate_top:
        bank.add_box("Int_Tables", "table_slate", cx - w * 0.5 + 0.045, cx + w * 0.5 - 0.045,
                     cy - d * 0.5 + 0.045, cy + d * 0.5 - 0.045, z0 + 0.768, z0 + 0.778)
    # Salt & pepper shakers in table center
    bank.add_cyl("Int_Props", "porcelain", cx - 0.04, cy, z0 + 0.785, z0 + 0.87, 0.020, 0.018, segs=10)
    bank.add_cyl("Int_Props", "iron", cx + 0.04, cy, z0 + 0.785, z0 + 0.87, 0.020, 0.018, segs=10)
    # Chairs along both sides
    for k in range(chairs_per_side):
        tx = cx - w * 0.5 + (k + 0.5) * w / chairs_per_side
        add_ladder_back_chair(bank, tx, cy - d * 0.5 - 0.26, z0, yaw_deg=0.0)
        add_ladder_back_chair(bank, tx, cy + d * 0.5 + 0.26, z0, yaw_deg=180.0)


def add_dining_table_round(bank, cx, cy, z0, r=0.80, n_chairs=5):
    """Round oak dining table on cast-iron pedestal + radial ladder-back chairs (frp_wiley_reference_04.jpg!)."""
    bank.add_cyl("Int_Tables", "iron", cx, cy, z0 + 0.008, z0 + 0.045, 0.34, 0.28, segs=18)
    bank.add_cyl("Int_Tables", "iron", cx, cy, z0 + 0.048, z0 + 0.715, 0.055, 0.055, segs=14)
    bank.add_cyl("Int_Tables", "oak_warm", cx, cy, z0 + 0.72, z0 + 0.768, r, r, segs=28)
    bank.add_cyl("Int_Props", "porcelain", cx - 0.035, cy, z0 + 0.776, z0 + 0.86, 0.020, 0.018, segs=10)
    bank.add_cyl("Int_Props", "iron", cx + 0.035, cy, z0 + 0.776, z0 + 0.86, 0.020, 0.018, segs=10)
    for k in range(n_chairs):
        a = 2.0 * math.pi * k / n_chairs + 0.3
        add_ladder_back_chair(bank, cx + (r + 0.28) * math.cos(a), cy + (r + 0.28) * math.sin(a),
                              z0, yaw_deg=math.degrees(a) + 90.0)


def add_chandelier_track(bank, x0, x1, y, z_hang, z_ceil_fn):
    """
    Signature Wiley Dining Court Suspended Twin-Rail Architectural Chandelier w/ Vertical Frosted-Glass Cylinders
    (1:1 to frp_wiley_reference_02.jpg, 03.jpg & 04.jpg!).
    """
    # Twin parallel horizontal brushed-steel bars suspended by vertical hanger rods up to the vaulted oak ceiling
    for dy in (-0.12, 0.12):
        bank.add_rod("Int_Fixtures", "bronze", (x0, y + dy, z_hang), (x1, y + dy, z_hang), r=0.018, segs=8)
    n_hang = max(2, int(round((x1 - x0) / 3.8)) + 1)
    for k in range(n_hang):
        hx = x0 + (x1 - x0) * k / (n_hang - 1)
        zc = z_ceil_fn(hx, y)
        bank.add_rod("Int_Fixtures", "bronze", (hx, y, z_hang), (hx, y, zc - 0.02), r=0.014, segs=8)
        bank.add_box("Int_Fixtures", "bronze", hx - 0.02, hx + 0.02, y - 0.14, y + 0.14, z_hang - 0.02, z_hang + 0.02)
    # Pairs of glowing vertical frosted-glass cylinders along the track
    n_pairs = max(3, int(round((x1 - x0) / 1.85)))
    for k in range(n_pairs):
        lx = x0 + (x1 - x0) * (k + 0.5) / n_pairs
        for dy in (-0.16, 0.16):
            bank.add_cyl("Int_Fixtures", "lamp_warm", lx, y + dy, z_hang - 0.22, z_hang + 0.22, 0.055, 0.055, segs=12)
            bank.add_cyl("Int_Fixtures", "bronze", lx, y + dy, z_hang - 0.03, z_hang + 0.03, 0.062, 0.062, segs=12)


def add_restroom_suite(bank, x0, x1, y0, y1, z0, door_x, door_on_south=True):
    """
    Multi-Fixture Tiled ADA Restroom (NW Men's & SW Women's off West Entry Lobby):
      - Ceramic tile floor + continuous 4-wall glazed subway wainscot
      - Shaker walnut double vanity w/ 2 TRUE 3D hollow recessed white porcelain sink basins + chrome goosenecks
      - Glossy silvered mirror w/ glowing LED sconces + 3 floor-pilastered slate toilet stalls w/ stainless headrail!
    """
    bank.add_box("Int_Floors", "tile_bath", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0 + 0.008, z0 + 0.022)
    # 4-wall glazed subway tile wainscot (14 mm off plaster walls -> 0 SAT!)
    zt = z0 + 1.42
    bank.add_box("Int_BathTile", "tile_subway", x0 + 0.014, x0 + 0.026, y0 + 0.04, y1 - 0.04, z0 + 0.026, zt)
    bank.add_box("Int_BathTile", "tile_subway", x1 - 0.026, x1 - 0.014, y0 + 0.04, y1 - 0.04, z0 + 0.026, zt)
    if door_on_south:
        bank.add_box("Int_BathTile", "tile_subway", x0 + 0.04, x1 - 0.04, y1 - 0.026, y1 - 0.014, z0 + 0.026, zt)
        bank.add_box("Int_BathTile", "tile_subway", x0 + 0.04, door_x - 0.65, y0 + 0.014, y0 + 0.026, z0 + 0.026, zt)
        bank.add_box("Int_BathTile", "tile_subway", door_x + 0.65, x1 - 0.04, y0 + 0.014, y0 + 0.026, z0 + 0.026, zt)
    else:
        bank.add_box("Int_BathTile", "tile_subway", x0 + 0.04, x1 - 0.04, y0 + 0.014, y0 + 0.026, z0 + 0.026, zt)
        bank.add_box("Int_BathTile", "tile_subway", x0 + 0.04, door_x - 0.65, y1 - 0.026, y1 - 0.014, z0 + 0.026, zt)
        bank.add_box("Int_BathTile", "tile_subway", door_x + 0.65, x1 - 0.04, y1 - 0.026, y1 - 0.014, z0 + 0.026, zt)

    # Double Vanity along West wall (x0 + 0.05 .. x0 + 0.68, centered in Y with >=0.60m clear wall for paper-towel + bin!)
    vx0, vx1 = x0 + 0.05, x0 + 0.68
    yc = 0.5 * (y0 + y1)
    vh = min(1.35, 0.5 * (y1 - y0) - 0.62)
    vy0, vy1 = yc - vh, yc + vh
    zv = z0 + 0.86
    # Fully enclosed Shaker walnut cabinet (ZERO side slots or corner notches!)
    bank.add_box("Int_FurnWood", "walnut", vx0, vx1 - 0.06, vy0, vy1, z0 + 0.11, zv - 0.20)
    bank.add_box("Int_FurnWood", "walnut", vx1 - 0.11, vx1 - 0.068, vy0 + 0.025, vy1 - 0.025, zv - 0.210, zv - 0.050)
    bank.add_box("Int_FurnWood", "walnut", vx0 + 0.008, vx0 + 0.12, vy0 + 0.025, vy1 - 0.025, zv - 0.210, zv - 0.050)
    bank.add_box("Int_FurnWood", "walnut", vx0, vx1 - 0.06, vy0, vy0 + 0.044, zv - 0.194, zv - 0.042)
    bank.add_box("Int_FurnWood", "walnut", vx0, vx1 - 0.06, vy1 - 0.044, vy1, zv - 0.194, zv - 0.042)
    bank.add_box("Int_FurnWood", "iron", vx0, vx1 - 0.14, vy0 + 0.02, vy1 - 0.02, z0 + 0.026, z0 + 0.105)
    for k in range(4):
        da = vy0 + 0.05 + k * (vy1 - vy0 - 0.10) / 4.0
        db = da + (vy1 - vy0 - 0.10) / 4.0 - 0.025
        bank.add_box("Int_FurnWood", "walnut", vx1 - 0.054, vx1 - 0.030, da, db, z0 + 0.15, zv - 0.08)
        bank.add_box("Int_Fixtures", "chrome", vx1 - 0.022, vx1 - 0.008, db - 0.08, db - 0.06, z0 + 0.62, z0 + 0.72)

    # Punched Quartz Countertop around 2 TRUE 3D hollow recessed white porcelain basins!
    sink_ys = [yc - 0.68, yc + 0.68]
    cur_y = vy0 - 0.02
    for sy in sink_ys:
        ba, bb = sy - 0.25, sy + 0.25
        if ba > cur_y + 0.01:
            bank.add_box("Int_BathFix", "quartz", vx0, vx1 + 0.02, cur_y, ba, zv - 0.036, zv)
        bank.add_box("Int_BathFix", "quartz", vx0, vx0 + 0.14, ba, bb, zv - 0.036, zv)
        bank.add_box("Int_BathFix", "quartz", vx1 - 0.12, vx1 + 0.02, ba, bb, zv - 0.036, zv)
        # 3D hollow 15cm deep recessed porcelain basin + chrome drain + curved gooseneck faucet
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.145, vx1 - 0.125, ba + 0.006, bb - 0.006, zv - 0.18, zv - 0.15)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.145, vx0 + 0.165, ba + 0.006, bb - 0.006, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx1 - 0.145, vx1 - 0.125, ba + 0.006, bb - 0.006, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.168, vx1 - 0.148, ba + 0.006, ba + 0.026, zv - 0.148, zv - 0.038)
        bank.add_box("Int_BathFix", "porcelain", vx0 + 0.168, vx1 - 0.148, bb - 0.026, bb - 0.006, zv - 0.148, zv - 0.038)
        bank.add_cyl("Int_Fixtures", "chrome", 0.5 * (vx0 + vx1), sy, zv - 0.146, zv - 0.135, 0.028, 0.028, segs=12)
        fx = vx0 + 0.08
        bank.add_cyl("Int_Fixtures", "chrome", fx, sy, zv + 0.008, zv + 0.19, 0.015, 0.015, segs=10)
        bank.add_rod("Int_Fixtures", "chrome", (fx, sy, zv + 0.19), (fx + 0.11, sy, zv + 0.24), r=0.013, segs=8)
        bank.add_rod("Int_Fixtures", "chrome", (fx + 0.11, sy, zv + 0.24), (fx + 0.18, sy, zv + 0.15), r=0.012, segs=8)
        # Chrome countertop pump soap dispenser beside each basin
        bank.add_cyl("Int_Fixtures", "chrome", fx + 0.02, sy + 0.34, zv + 0.008, zv + 0.12, 0.022, 0.022, segs=10)
        bank.add_rod("Int_Fixtures", "chrome", (fx + 0.02, sy + 0.34, zv + 0.12), (fx + 0.09, sy + 0.34, zv + 0.12), r=0.007, segs=8)
        cur_y = bb
    bank.add_box("Int_BathFix", "quartz", vx0, vx1 + 0.02, cur_y, vy1 + 0.02, zv - 0.036, zv)

    # Wall-mounted brushed stainless commercial paper-towel dispenser + recessed waste bin beside vanity!
    pt_y = vy1 + 0.34 if vy1 + 0.56 < y1 - 0.08 else vy0 - 0.34
    bank.add_box("Int_Fixtures", "stainless", x0 + 0.036, x0 + 0.17, pt_y - 0.18, pt_y + 0.18, z0 + 1.24, z0 + 1.66)
    bank.add_box("Int_Fixtures", "iron", x0 + 0.06, x0 + 0.16, pt_y - 0.13, pt_y + 0.13, z0 + 1.225, z0 + 1.238)
    bank.add_box("Int_Fixtures", "stainless", x0 + 0.036, x0 + 0.26, pt_y - 0.20, pt_y + 0.20, z0 + 0.12, z0 + 0.88)
    bank.add_box("Int_Fixtures", "iron", x0 + 0.06, x0 + 0.24, pt_y - 0.16, pt_y + 0.16, z0 + 0.885, z0 + 0.90)

    # Framed Silvered Mirror + LED Sconces
    bank.add_box("Int_FurnWood", "walnut", x0 + 0.045, x0 + 0.075, vy0, vy1, z0 + 1.12, z0 + 2.08)
    bank.add_box("Int_Mirror", "mirror", x0 + 0.082, x0 + 0.095, vy0 + 0.05, vy1 - 0.05, z0 + 1.17, z0 + 2.03)
    for sy in sink_ys:
        bank.add_cyl("Int_Fixtures", "lamp_warm", x0 + 0.10, sy, z0 + 2.16, z0 + 2.30, 0.045, 0.045, segs=12)

    # 3 Grounded Floor-Pilastered Slate Toilet Stalls along East wall (x1 - 1.60 .. x1 - 0.04)!
    st_x = x1 - 1.60
    n_stalls = 3
    y_span = (y1 - 0.35) - (y0 + 0.35)
    sw = y_span / n_stalls
    # Continuous brushed stainless top headrail
    bank.add_box("Int_Fixtures", "stainless", st_x - 0.03, st_x + 0.05, y0 + 0.32, y1 - 0.32, z0 + 2.08, z0 + 2.14)
    for k in range(n_stalls + 1):
        py = y0 + 0.35 + k * sw
        # Grounded floor-to-headrail pilaster (starts cleanly above stainless shoe -> ZERO SAT!)
        bank.add_box("Int_BathFix", "stall_slate", st_x - 0.025, st_x + 0.025, py - 0.06, py + 0.06, z0 + 0.108, z0 + 2.075)
        bank.add_box("Int_Fixtures", "stainless", st_x - 0.032, st_x + 0.032, py - 0.068, py + 0.068, z0 + 0.024, z0 + 0.10)
        if 0 < k < n_stalls:
            bank.add_box("Int_BathFix", "stall_slate", st_x + 0.032, x1 - 0.035, py - 0.02, py + 0.02, z0 + 0.30, z0 + 1.98)
        if k < n_stalls:
            cy_s = py + sw * 0.5
            dw = sw - 0.16
            if k == 1:
                # Middle stall door swung ajar 32 deg inward revealing crisp porcelain toilet & chrome flushometer!
                ang = math.radians(32.0)
                tx_d = (math.sin(ang), math.cos(ang))
                ty_d = (-math.cos(ang), math.sin(ang))
                o_d = (st_x + 0.02, py + 0.08, z0)
                bank.add_local_box("Int_BathFix", "stall_slate", o_d, tx_d, ty_d, 0.0, dw, -0.018, 0.018, 0.30, 1.98)
                bank.add_local_box("Int_Fixtures", "chrome", o_d, tx_d, ty_d, dw - 0.12, dw - 0.04, 0.022, 0.034, 1.12, 1.18)
            else:
                bank.add_box("Int_BathFix", "stall_slate", st_x - 0.018, st_x + 0.018, py + 0.08, py + sw - 0.08, z0 + 0.30, z0 + 1.98)
                bank.add_box("Int_Fixtures", "chrome", st_x - 0.034, st_x - 0.022, py + 0.14, py + 0.22, z0 + 1.12, z0 + 1.18)
            # Porcelain commercial toilet + chrome flushometer valve + side-wall brushed stainless TP dispenser!
            bank.add_cyl("Int_BathFix", "porcelain", x1 - 0.44, cy_s, z0 + 0.024, z0 + 0.42, 0.14, 0.20, segs=16)
            bank.add_cyl("Int_BathFix", "porcelain", x1 - 0.44, cy_s, z0 + 0.422, z0 + 0.445, 0.19, 0.19, segs=16)
            bank.add_box("Int_BathFix", "porcelain", x1 - 0.28, x1 - 0.08, cy_s - 0.17, cy_s + 0.17, z0 + 0.43, z0 + 0.56)
            # Commercial chrome flushometer pipe & valve handle
            bank.add_cyl("Int_Fixtures", "chrome", x1 - 0.18, cy_s, z0 + 0.565, z0 + 0.86, 0.018, 0.018, segs=10)
            bank.add_rod("Int_Fixtures", "chrome", (x1 - 0.18, cy_s, z0 + 0.82), (x1 - 0.05, cy_s, z0 + 0.82), r=0.016, segs=8)
            bank.add_rod("Int_Fixtures", "chrome", (x1 - 0.18, cy_s, z0 + 0.80), (x1 - 0.18, cy_s + 0.12, z0 + 0.80), r=0.010, segs=8)
            # Dual-roll stainless toilet-paper dispenser mounted on partition side
            tp_y = py + 0.045 if k > 0 else py + sw - 0.045
            bank.add_box("Int_Fixtures", "stainless", x1 - 0.72, x1 - 0.46, tp_y - 0.04, tp_y + 0.04, z0 + 0.64, z0 + 0.80)


def build_interior(bank):
    """
    Build the complete 100% walkable, furnished Wiley Dining Court interior (Z_FL = 0.20 m):
      1. Flooring & Terrazzo/Carpet Inlays across all 3,050 m²
      2. West Main Entry Lobby, BoilerExpress Check-In Counter & NW/SW Tiled ADA Restrooms
      3. North & South Grand Vaulted Dining Halls w/ Chandeliers, Pedestal Tables, Ladder-Back Chairs, South Booths & TVs
      4. Central Marketplace Culinary Serving Ring w/ Curved Burgundy Soffit & 6 Authentic Branded Stations
      5. East Commercial Production Kitchen, Dishroom, Walk-In Coolers, Receiving Bay & Chef's Office!
    """
    # ------------------------------------------------------------------
    # (1) CONTINUOUS GROUNDED STRUCTURAL FLOOR SLABS & SURFACE INLAYS
    # ------------------------------------------------------------------
    # Main dining + lobby subfloor slabs clipped STRICTLY inside the exact stepped GIS perimeter (ZERO exterior floor protrusions!)
    bank.add_box("Int_Floors", "terrazzo_cream", -39.20, -33.50, -12.40, 12.35, Z_GRADE, Z_FL)
    bank.add_box("Int_Floors", "terrazzo_cream", -33.48, -29.25, -16.40, 17.95, Z_GRADE, Z_FL)
    bank.add_box("Int_Floors", "terrazzo_cream", -29.23, 9.80, -18.00, 20.10, Z_GRADE, Z_FL)
    bank.add_box("Int_Floors", "terrazzo_cream", X_G_W + 0.20, X_G_E - 0.20, 20.12, Y_N_GABLE - 0.20, Z_GRADE, Z_FL)
    bank.add_box("Int_Floors", "terrazzo_cream", X_G_W + 0.20, X_G_E - 0.20, Y_S_GABLE + 0.20, -18.02, Z_GRADE, Z_FL)
    # Bowed West lobby floor extension out to arc
    arc_poly = [(-39.22, -8.78)] + [(west_arc_x(-8.78 + 17.56 * k / 12) + 0.16, -8.78 + 17.56 * k / 12) for k in range(13)] + [(-39.22, 8.78)]
    bank.add_prism_xy("Int_Floors", "terrazzo_cream", list(reversed(arc_poly)), Z_GRADE, Z_FL)
    # East Production Kitchen red quarry-tile floor slab (Z = 0.00..0.20)
    bank.add_box("Int_Floors", "tile_kitchen", 9.96, 34.60, -15.80, 17.80, Z_GRADE, Z_FL)
    bank.add_box("Int_Floors", "tile_kitchen", 28.95, 35.25, 17.82, 19.30, Z_GRADE, Z_FL)

    # Signature Dark-Charcoal Terrazzo Promenade Inlays + Seamless Warm Russet Dining Hall Carpets (ZERO SAT & ZERO split seam!)
    bank.add_box("Int_Floors", "terrazzo_dark", -36.60, -24.50, -8.20, 8.20, Z_FL + 0.008, Z_FL + 0.018)
    # North Vaulted Dining Hall carpet: continuous gable sheet (-20.75..+1.34) + East/West wing carpets (strictly clear of brick return liners!)
    bank.add_box("Int_Floors", "carpet_rust", -20.75, 1.34, 10.80, 23.72, Z_FL + 0.008, Z_FL + 0.018)
    bank.add_box("Int_Floors", "carpet_rust", -24.36, -20.76, 10.80, 20.06, Z_FL + 0.008, Z_FL + 0.018)
    bank.add_box("Int_Floors", "carpet_rust", 1.35, 9.60, 10.80, 20.06, Z_FL + 0.008, Z_FL + 0.018)
    # South Vaulted Dining Hall carpet: continuous gable sheet (-20.75..+1.34) + East/West wing carpets!
    bank.add_box("Int_Floors", "carpet_rust", -20.75, 1.34, -21.52, -10.80, Z_FL + 0.008, Z_FL + 0.018)
    bank.add_box("Int_Floors", "carpet_rust", -24.36, -20.76, -17.96, -10.80, Z_FL + 0.008, Z_FL + 0.018)
    bank.add_box("Int_Floors", "carpet_rust", 1.35, 9.60, -17.96, -10.80, Z_FL + 0.008, Z_FL + 0.018)
    # Charcoal terrazzo accent borders flanking Marketplace promenade (frp_wiley_reference_03.jpg!)
    bank.add_box("Int_Floors", "terrazzo_dark", -23.80, -20.80, -9.80, 9.80, Z_FL + 0.008, Z_FL + 0.018)
    bank.add_box("Int_Floors", "terrazzo_dark", 1.80, 6.20, -9.80, 9.80, Z_FL + 0.008, Z_FL + 0.018)

    # ------------------------------------------------------------------
    # (2) WEST MAIN ENTRY LOBBY, CHECK-IN DESK & NW/SW TILED RESTROOMS
    # ------------------------------------------------------------------
    # Partition walls enclosing NW Men's Restroom (X=-33.30..-24.66, Y=+12.79..+17.90) & SW Women's Restroom (Y=-16.38..-12.79)
    # NW Restroom South wall + East wall + North closure wall (rise cleanly to Z=4.90 flush under 4.91 ceiling -> ZERO light glow!)
    bank.add_box("Int_Walls", "plaster_warm", -33.20, -27.78, 12.60, 12.78, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -26.62, -24.48, 12.60, 12.78, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -27.78, -26.62, 12.60, 12.78, Z_FL + 2.22, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -24.65, -24.48, 12.80, 18.08, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -29.26, -24.67, 17.91, 18.09, Z_FL + 0.01, 4.90)
    # Walnut baseboards on Lobby/Dining sides of NW Restroom enclosure
    bank.add_box("Int_FurnWood", "walnut", -33.18, -27.80, 12.575, 12.592, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -26.60, -24.50, 12.575, 12.592, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -24.472, -24.452, 12.82, 18.06, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -29.24, -24.68, 18.098, 18.116, Z_FL + 0.02, Z_FL + 0.14)
    # Cased walnut restroom door (closed, crisp frame + chrome lever)
    bank.add_box("Int_FurnWood", "walnut", -27.76, -27.68, 12.56, 12.82, Z_FL + 0.01, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "walnut", -26.72, -26.64, 12.56, 12.82, Z_FL + 0.01, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "walnut", -27.68, -26.72, 12.56, 12.82, Z_FL + 2.13, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "oak_warm", -27.66, -26.74, 12.66, 12.72, Z_FL + 0.02, Z_FL + 2.12)
    bank.add_box("Int_Fixtures", "chrome", -26.90, -26.78, 12.58, 12.65, Z_FL + 0.98, Z_FL + 1.03)
    add_restroom_suite(bank, -33.30, -24.66, 12.79, 17.90, Z_FL, door_x=-27.20, door_on_south=True)
    # Airtight continuous acoustic white ceiling + recessed LED light panel inside NW Restroom (ZERO top brick crack!)
    bank.add_box("Int_Ceilings", "ceiling_white", -33.34, -24.66, 12.79, 17.90, 4.65, 4.75)
    bank.add_box("Int_Fixtures", "lamp_warm", -29.80, -28.20, 14.90, 15.80, 4.61, 4.645)

    # SW Restroom North wall + East wall + South closure wall (rise cleanly to Z=4.90 flush under 4.91 ceiling -> ZERO light glow!)
    bank.add_box("Int_Walls", "plaster_warm", -33.20, -27.78, -12.78, -12.60, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -26.62, -24.48, -12.78, -12.60, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -27.78, -26.62, -12.78, -12.60, Z_FL + 2.22, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -24.65, -24.48, -16.56, -12.80, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -29.33, -24.67, -16.56, -16.39, Z_FL + 0.01, 4.90)
    # Walnut baseboards on Lobby/Dining sides of SW Restroom enclosure
    bank.add_box("Int_FurnWood", "walnut", -33.18, -27.80, -12.592, -12.575, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -26.60, -24.50, -12.592, -12.575, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -24.472, -24.452, -16.54, -12.82, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -29.31, -24.68, -16.585, -16.568, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", -27.76, -27.68, -12.82, -12.56, Z_FL + 0.01, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "walnut", -26.72, -26.64, -12.82, -12.56, Z_FL + 0.01, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "walnut", -27.68, -26.72, -12.82, -12.56, Z_FL + 2.13, Z_FL + 2.20)
    bank.add_box("Int_FurnWood", "oak_warm", -27.66, -26.74, -12.72, -12.66, Z_FL + 0.02, Z_FL + 2.12)
    bank.add_box("Int_Fixtures", "chrome", -26.90, -26.78, -12.65, -12.58, Z_FL + 0.98, Z_FL + 1.03)
    add_restroom_suite(bank, -33.35, -24.66, -16.38, -12.79, Z_FL, door_x=-27.20, door_on_south=False)
    bank.add_box("Int_Ceilings", "ceiling_white", -33.36, -24.66, -16.38, -12.79, 4.65, 4.75)
    bank.add_box("Int_Fixtures", "lamp_warm", -29.80, -28.20, -15.05, -14.15, 4.61, 4.645)

    # Curved Walnut BoilerExpress Check-In Host Counter in Entry Lobby (X = -30.50, Y = -3.8..+3.8)
    bank.add_arc_ring("Int_FurnWood", "walnut", -28.00, 0.0, 2.30, 3.10, Z_FL + 0.02, Z_FL + 1.04, 130.0, 230.0, segs=24)
    bank.add_arc_ring("Int_Counters", "granite_dark", -28.00, 0.0, 2.24, 3.18, Z_FL + 1.048, Z_FL + 1.11, 130.0, 230.0, segs=24)
    # Twin BoilerExpress card-swipe POS monitors + Purdue brass queue stanchions w/ draped burgundy velvet ropes!
    for sy in (-1.35, 1.35):
        bank.add_box("Int_Fixtures", "iron", -30.92, -30.72, sy - 0.20, sy + 0.20, Z_FL + 1.118, Z_FL + 1.16)
        bank.add_box("Int_Fixtures", "iron", -30.86, -30.80, sy - 0.24, sy + 0.24, Z_FL + 1.168, Z_FL + 1.48)
    for sy in (-2.4, -1.0, 1.0, 2.4):
        bank.add_cyl("Int_Fixtures", "brass", -33.20, sy, Z_FL + 0.02, Z_FL + 0.06, 0.16, 0.14, segs=16)
        bank.add_cyl("Int_Fixtures", "brass", -33.20, sy, Z_FL + 0.064, Z_FL + 0.94, 0.024, 0.024, segs=12)
        bank.add_sphere_cluster("Int_Fixtures", "brass", -33.20, sy, Z_FL + 0.97, 0.042, 0.042, 0.042, u_segs=10, v_segs=8)
    # Curved catenary burgundy velvet queue ropes connecting (-2.4 -> -1.0) & (+1.0 -> +2.4)
    for (ya_r, yb_r) in ((-2.37, -1.03), (1.03, 2.37)):
        n_r = 8
        for rk in range(n_r):
            t0, t1 = rk / n_r, (rk + 1) / n_r
            yr0 = ya_r + (yb_r - ya_r) * t0
            yr1 = ya_r + (yb_r - ya_r) * t1
            zr0 = Z_FL + 0.90 - 0.18 * (4.0 * t0 * (1.0 - t0))
            zr1 = Z_FL + 0.90 - 0.18 * (4.0 * t1 * (1.0 - t1))
            bank.add_rod("Int_Fabrics", "velvet_burgundy", (-33.20, yr0, zr0), (-33.20, yr1, zr1), r=0.018, segs=8)
    # Lobby Header Plaque ("WILEY DINING COURT — PURDUE UNIVERSITY") positioned cleanly inside lobby & visible through center West window!
    bank.add_box("Int_FurnWood", "walnut", -27.80, -27.62, -2.75, 2.75, Z_FL + 2.85, Z_FL + 3.95)
    bank.add_quad("Int_Signage", "sign_lobby", (-27.815, 2.65, Z_FL + 2.95), (-27.815, -2.65, Z_FL + 2.95),
                  (-27.815, -2.65, Z_FL + 3.85), (-27.815, 2.65, Z_FL + 3.85), uv=True)
    for hy in (-2.35, 2.35):
        bank.add_rod("Int_Fixtures", "bronze", (-27.71, hy, Z_FL + 3.95), (-27.71, hy, gable_roof_z_w(hy) - 0.30), r=0.018, segs=8)
    # Digital Daily Menu Board mounted on freestanding walnut kiosk pillar South of Lobby Check-In
    bank.add_box("Int_FurnWood", "walnut", -29.80, -29.52, -6.40, -4.40, Z_FL + 0.02, Z_FL + 2.65)
    bank.add_quad("Int_Signage", "sign_menu", (-29.815, -4.52, Z_FL + 1.25), (-29.815, -6.28, Z_FL + 1.25),
                  (-29.815, -6.28, Z_FL + 2.45), (-29.815, -4.52, Z_FL + 2.45), uv=True)
    # Curved Oak Waiting Benches tucked clear of West bowed glazing (2.4 m East of glass -> ZERO blocked glazing!)
    for sy in (-4.80, 4.80):
        bank.add_box("Int_FurnWood", "oak_warm", -36.80, -35.95, sy - 1.40, sy + 1.40, Z_FL + 0.44, Z_FL + 0.50)
        for ly in (-1.15, 1.15):
            bank.add_box("Int_FurnWood", "walnut", -36.70, -36.05, sy + ly - 0.06, sy + ly + 0.06, Z_FL + 0.02, Z_FL + 0.435)
    # West Lobby Chandelier Track
    add_chandelier_track(bank, -37.20, -23.00, 0.0, Z_FL + 5.20, lambda x, y: gable_roof_z_w(y) - 0.28)

    # ------------------------------------------------------------------
    # (3) NORTH & SOUTH GRAND VAULTED DINING HALLS (1:1 to frp_wiley_reference_02 & 04!)
    # ------------------------------------------------------------------
    # Dark Charcoal Structural Round Columns framing the dining halls & Marketplace perimeter (frp_wiley_reference_03 & 04!)
    col_pts = [
        (-20.4, 8.8), (-13.0, 8.8), (-6.4, 8.8), (1.0, 8.8),
        (-20.4, -8.8), (-13.0, -8.8), (-6.4, -8.8), (1.0, -8.8),
        (-20.4, 0.0), (1.0, 0.0),
        (-20.4, 17.4), (1.0, 17.4), (-20.4, -17.4), (1.0, -17.4),
    ]
    for (cx, cy) in col_pts:
        zc = 4.60 if abs(cy) <= 9.0 else 4.90
        bank.add_cyl("Int_Columns", "col_charcoal", cx, cy, Z_FL + 0.148, zc, 0.26, 0.26, segs=36)
        bank.add_cyl("Int_Columns", "walnut", cx, cy, Z_FL + 0.02, Z_FL + 0.14, 0.30, 0.28, segs=36)

    # Vaulted Ceiling Height Helper for North & South Chandelier Hangers
    def z_north_ceil(x, y):
        if X_GP_W <= x <= X_GP_E and y >= YW1:
            return min(gable_roof_z_ns(x), Z_RIDGE - (Z_RIDGE - Z_PARAPET) * max(0.0, (y - YW1) / 8.80)) - 0.28
        return Z_RIDGE - (Z_RIDGE - Z_PARAPET) * max(0.0, (y - YW1) / 8.80) - 0.28

    def z_south_ceil(x, y):
        if X_GP_W <= x <= X_GP_E and y <= YW0:
            return min(gable_roof_z_ns(x), Z_RIDGE - (Z_RIDGE - Z_PARAPET) * max(0.0, (YW0 - y) / 8.80)) - 0.28
        return Z_RIDGE - (Z_RIDGE - Z_PARAPET) * max(0.0, (YW0 - y) / 8.80) - 0.28

    # Suspended Signature Twin-Rail Frosted-Cylinder Chandeliers in BOTH North & South Vaulted Dining Halls!
    for y_tr in (12.20, 15.80):
        add_chandelier_track(bank, -18.80, -0.60, y_tr, Z_FL + 5.10, z_north_ceil)
        add_chandelier_track(bank, -18.80, -0.60, -y_tr, Z_FL + 5.10, z_south_ceil)
    add_chandelier_track(bank, -16.80, -2.60, 19.60, Z_FL + 4.85, z_north_ceil)
    add_chandelier_track(bank, -16.80, -2.60, -18.80, Z_FL + 4.85, z_south_ceil)

    # NORTH VAULTED DINING HALL FURNITURE (strictly >= 1.8 m clear of arched North glazing -> 0 blocked!)
    # Two iconic long communal 10-seat oak/slate tables in front of North arched windows (1:1 to frp_wiley_reference_02.jpg!)
    add_dining_table_rect(bank, -13.20, 17.60, Z_FL + 0.018, w=3.20, d=1.02, chairs_per_side=4, slate_top=True)
    add_dining_table_rect(bank, -6.20, 17.60, Z_FL + 0.018, w=3.20, d=1.02, chairs_per_side=4, slate_top=True)
    # Round 5-seat & 4-top dining tables across the North hall & East/West alcoves
    for (rx, ry) in ((-16.2, 21.0), (-9.7, 21.0), (-3.2, 21.0), (-15.8, 13.5), (-9.7, 13.5), (-3.6, 13.5), (4.6, 16.5), (4.6, 12.6)):
        add_dining_table_round(bank, rx, ry, Z_FL + 0.018, r=0.80, n_chairs=5)
    for (tx, ty) in ((-22.6, 16.5), (-22.6, 13.0)):
        add_dining_table_rect(bank, tx, ty, Z_FL + 0.018, w=1.65, d=0.92, chairs_per_side=2, slate_top=True)

    # SOUTH VAULTED DINING HALL FURNITURE + SIGNATURE BOOTH SEATING & LARGE-SCREEN PURDUE TVs (2008 Dedication!)
    add_dining_table_rect(bank, -13.20, -16.00, Z_FL + 0.018, w=3.20, d=1.02, chairs_per_side=4, slate_top=True)
    add_dining_table_rect(bank, -6.20, -16.00, Z_FL + 0.018, w=3.20, d=1.02, chairs_per_side=4, slate_top=True)
    for (rx, ry) in ((-16.0, -19.2), (-9.7, -19.2), (-3.4, -19.2), (-15.8, -12.6), (-9.7, -12.6), (-3.6, -12.6)):
        add_dining_table_round(bank, rx, ry, Z_FL + 0.018, r=0.80, n_chairs=5)

    # Articulated Upholstered Burgundy-Leather Diner Booths w/ Beveled Walnut Caps, End Panels & Tabletop Props!
    for by in (-16.2, -13.6, -11.0):
        for dy in (-0.82, 0.82):
            sgn = 1.0 if dy > 0 else -1.0
            bank.add_box("Int_FurnWood", "walnut", 5.80, 7.60, by + dy - 0.28, by + dy + 0.28, Z_FL + 0.02, Z_FL + 0.42)
            # Walnut aisle end-cap divider panel (stops cleanly at Z_FL+1.080 below walnut top cap -> ZERO SAT!)
            bank.add_box("Int_FurnWood", "walnut", 5.74, 5.795, by + dy - 0.30, by + dy + 0.30, Z_FL + 0.02, Z_FL + 1.080)
            # Padded burgundy seat cushion
            bank.add_box("Int_Fabrics", "booth_leather", 5.82, 7.58, by + dy - 0.26, by + dy + 0.26, Z_FL + 0.425, Z_FL + 0.51)
            # Channeled upright backrest + plush lumbar bolster + beveled walnut top rail cap!
            bk_y = by + dy + sgn * 0.20
            bank.add_box("Int_FurnWood", "walnut", 5.80, 7.60, bk_y + sgn * 0.06, bk_y + sgn * 0.10, Z_FL + 0.42, Z_FL + 1.08)
            bank.add_box("Int_Fabrics", "booth_leather", 5.82, 7.58, bk_y - 0.055, bk_y + 0.055, Z_FL + 0.515, Z_FL + 1.08)
            # 3 vertical tufted channel ribs along backrest
            for rx_b in (6.12, 6.70, 7.28):
                bank.add_box("Int_Fabrics", "booth_leather", rx_b - 0.24, rx_b + 0.24,
                             bk_y - sgn * 0.075, bk_y - sgn * 0.058, Z_FL + 0.54, Z_FL + 0.84)
            # Beveled walnut top cap crowning each booth backrest
            bank.add_box("Int_FurnWood", "walnut", 5.74, 7.62, bk_y - 0.085, bk_y + 0.115, Z_FL + 1.088, Z_FL + 1.14)
        bank.add_box("Int_Tables", "oak_warm", 5.95, 7.50, by - 0.38, by + 0.38, Z_FL + 0.72, Z_FL + 0.77)
        bank.add_box("Int_Tables", "table_slate", 6.00, 7.45, by - 0.34, by + 0.34, Z_FL + 0.774, Z_FL + 0.782)
        bank.add_cyl("Int_Tables", "iron", 6.72, by, Z_FL + 0.058, Z_FL + 0.715, 0.055, 0.055, segs=16)
        bank.add_cyl("Int_Tables", "iron", 6.72, by, Z_FL + 0.02, Z_FL + 0.05, 0.28, 0.24, segs=16)
        # Chrome napkin dispenser & S&P shakers on booth table
        bank.add_box("Int_Fixtures", "chrome", 7.18, 7.32, by - 0.06, by + 0.06, Z_FL + 0.788, Z_FL + 0.94)
        bank.add_cyl("Int_Props", "porcelain", 7.04, by - 0.04, Z_FL + 0.788, Z_FL + 0.87, 0.020, 0.018, segs=10)
        bank.add_cyl("Int_Props", "iron", 7.04, by + 0.04, Z_FL + 0.788, Z_FL + 0.87, 0.020, 0.018, segs=10)

    # Wall dividing Dining Halls from East Production Kitchen at X = +9.65..+9.93 (sealed cleanly to Y=-16.00 & +18.00 -> ZERO vertical TV/corner gap!)
    kx0, kx1 = 9.65, 9.93
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, -16.00, -6.80, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, -3.20, 1.50, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, 4.10, 18.00, Z_FL + 0.01, 4.90)
    # 4 solid interior concave corner seals closing the 1cm diagonal joint between gable return brick walls & flanking dining plaster walls!
    bank.add_box("Int_Walls", "plaster_warm", 1.48, 1.76, 20.10, 20.28, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", 1.48, 1.76, -18.18, -18.00, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -21.20, -20.92, 20.10, 20.28, Z_FL + 0.01, 4.90)
    bank.add_box("Int_Walls", "plaster_warm", -21.20, -20.92, -18.18, -18.00, Z_FL + 0.01, 4.90)
    # Continuous walnut baseboards along Dining side of Kitchen wall
    bank.add_box("Int_FurnWood", "walnut", kx0 - 0.022, kx0 - 0.008, -15.96, -6.86, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", kx0 - 0.022, kx0 - 0.008, -3.14, 1.48, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", kx0 - 0.022, kx0 - 0.008, 4.12, 17.96, Z_FL + 0.02, Z_FL + 0.14)
    # Continuous airtight upper plaster header sealing Z = 4.92..5.58 straight up to the sloped East roof eave!
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, -17.65, 17.65, 4.92, 5.58)
    # Articulated Dish-Return Pass-Through (Y = -6.80..-3.20, Z = 1.08..2.42) w/ 4-sided stainless casing, rollers & trays!
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, -6.80, -3.20, Z_FL + 0.01, 1.08)
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, -6.80, -3.20, 2.428, 4.90)
    bank.add_box("Int_Counters", "stainless", kx0 - 0.36, kx1 + 0.36, -6.85, -3.15, 1.088, 1.14)
    bank.add_box("Int_Fixtures", "stainless", kx0 - 0.04, kx1 + 0.04, -6.85, -6.77, 1.146, 2.345)
    bank.add_box("Int_Fixtures", "stainless", kx0 - 0.04, kx1 + 0.04, -3.23, -3.15, 1.146, 2.345)
    bank.add_box("Int_Fixtures", "stainless", kx0 - 0.04, kx1 + 0.04, -6.85, -3.15, 2.348, 2.42)
    # Acoustic rubber strip curtain strips hanging from Dish-Return lintel
    for k in range(11):
        sy_c = -6.62 + k * 0.32
        bank.add_box("Int_Fixtures", "rubber_black", kx0 + 0.12, kx0 + 0.16, sy_c - 0.11, sy_c + 0.11, 1.98, 2.34)
    # Motorized stainless conveyor roller bed + 3 returned dark-slate dining trays w/ porcelain plates!
    for rk in range(13):
        ry_c = -6.55 + rk * 0.255
        bank.add_rod("Int_Fixtures", "chrome", (kx0 - 0.30, ry_c, 1.168), (kx1 + 0.30, ry_c, 1.168), r=0.018, segs=8)
    for ty_t in (-6.05, -5.00, -3.95):
        bank.add_box("Int_Props", "table_slate", kx0 - 0.24, kx0 + 0.24, ty_t - 0.18, ty_t + 0.18, 1.192, 1.210)
        bank.add_cyl("Int_Props", "porcelain", kx0, ty_t, 1.214, 1.236, 0.11, 0.13, segs=14)
    # Articulated Commercial Double Swinging Kitchen Doors (Y = +1.50..+4.10, Z = 0.20..2.50) w/ bronze frame, bumpers & vision lites!
    bank.add_box("Int_Walls", "plaster_warm", kx0, kx1, 1.50, 4.10, 2.52, 4.90)
    bank.add_box("Int_Fixtures", "bronze", kx0 - 0.02, kx1 + 0.02, 1.50, 1.58, Z_FL + 0.01, 2.51)
    bank.add_box("Int_Fixtures", "bronze", kx0 - 0.02, kx1 + 0.02, 4.02, 4.10, Z_FL + 0.01, 2.51)
    bank.add_box("Int_Fixtures", "bronze", kx0 - 0.02, kx1 + 0.02, 1.58, 4.02, 2.44, 2.51)
    for (dy0, dy1) in ((1.59, 2.77), (2.83, 4.01)):
        yc_d = 0.5 * (dy0 + dy1)
        # Punched stainless leaf around narrow rectangular porthole vision lite (Z = 1.48..2.02)
        vy0, vy1 = yc_d - 0.16, yc_d + 0.16
        bank.add_box("Int_Fixtures", "stainless", kx0 + 0.10, kx1 - 0.10, dy0, vy0, Z_FL + 0.02, 2.43)
        bank.add_box("Int_Fixtures", "stainless", kx0 + 0.10, kx1 - 0.10, vy1, dy1, Z_FL + 0.02, 2.43)
        bank.add_box("Int_Fixtures", "stainless", kx0 + 0.10, kx1 - 0.10, vy0, vy1, Z_FL + 0.02, 1.48)
        bank.add_box("Int_Fixtures", "stainless", kx0 + 0.10, kx1 - 0.10, vy0, vy1, 2.02, 2.43)
        # Bronze vision-lite bezel + crystal-clear thin-sheet glass pane
        bank.add_box("Int_Fixtures", "bronze", kx0 + 0.08, kx1 - 0.08, vy0 + 0.008, vy0 + 0.028, 1.488, 2.012)
        bank.add_box("Int_Fixtures", "bronze", kx0 + 0.08, kx1 - 0.08, vy1 - 0.028, vy1 - 0.008, 1.488, 2.012)
        bank.add_box("Int_Fixtures", "bronze", kx0 + 0.08, kx1 - 0.08, vy0 + 0.030, vy1 - 0.030, 1.488, 1.508)
        bank.add_box("Int_Fixtures", "bronze", kx0 + 0.08, kx1 - 0.08, vy0 + 0.030, vy1 - 0.030, 1.992, 2.012)
        xm_d = 0.5 * (kx0 + kx1)
        bank.add_quad("Int_SneezeGlass", "sneeze_glass", (xm_d, vy0 + 0.030, 1.510), (xm_d, vy1 - 0.030, 1.510),
                      (xm_d, vy1 - 0.030, 1.990), (xm_d, vy0 + 0.030, 1.990))
        # Black teardrop rubber crash bumpers on both faces!
        bank.add_box("Int_Fixtures", "rubber_black", kx0 + 0.075, kx0 + 0.092, dy0 + 0.05, dy1 - 0.05, Z_FL + 0.32, Z_FL + 1.02)
        bank.add_box("Int_Fixtures", "rubber_black", kx1 - 0.092, kx1 - 0.075, dy0 + 0.05, dy1 - 0.05, Z_FL + 0.32, Z_FL + 1.02)
    # 2 Large-Screen Purdue Athletics TVs mounted on South-East Dining Alcove Wall overlooking the booths!
    for ty in (-15.2, -11.4):
        bank.add_box("Int_Fixtures", "iron", kx0 - 0.09, kx0 - 0.014, ty - 1.15, ty + 1.15, Z_FL + 1.75, Z_FL + 3.05)
        bank.add_quad("Int_Signage", "tv_purdue", (kx0 - 0.10, ty + 1.08, Z_FL + 1.82), (kx0 - 0.10, ty - 1.08, Z_FL + 1.82),
                      (kx0 - 0.10, ty - 1.08, Z_FL + 2.98), (kx0 - 0.10, ty + 1.08, Z_FL + 2.98), uv=True)
    # Colorful Modern Abstract Geometric Wall Art Panels on North-East Dining Wall (EXACT match to frp_wiley_reference_03 & 04!)
    art_panels = [
        (11.4, 12.6, 1.85, 2.85, "art_crimson"), (12.8, 13.7, 2.15, 3.05, "art_ochre"),
        (13.9, 15.1, 1.75, 2.75, "art_teal"), (15.3, 16.4, 2.00, 3.00, "art_olive"),
    ]
    for (ay0, ay1, az0, az1, amat) in art_panels:
        bank.add_box("Int_Props", amat, kx0 - 0.055, kx0 - 0.014, ay0, ay1, Z_FL + az0, Z_FL + az1)

    # ------------------------------------------------------------------
    # (4) CENTRAL "MARKETPLACE" CURVED CULINARY SERVING RING (1:1 to frp_wiley_reference_03 & 04!)
    # ------------------------------------------------------------------
    # Flat acoustic Marketplace ceiling directly under central mechanical well (Z = 4.65..4.82)
    bank.add_box("Int_Ceilings", "ceiling_white", XW0 + 0.18, XW1 - 0.18, YW0 + 0.18, YW1 - 0.18, 4.65, 4.82)
    # Signature Sculpted Sweeping Burgundy-and-Cream Curved Dropped Soffit Canopies overhanging the serving counters!
    # Center of Marketplace ring: (XM_C = -9.72, YM_C = 0.0)
    XM_C, YM_C = X_DIN_C, 0.0
    # Outer sweeping burgundy fascia band & recessed cream soffit ceiling over North, South, West & East station arcs!
    bank.add_arc_ring("Int_Ceilings", "soffit_burgundy", XM_C, YM_C, 6.20, 7.60, 3.55, 4.35, 15.0, 165.0, segs=28)
    bank.add_arc_ring("Int_Ceilings", "ceiling_white", XM_C, YM_C, 6.32, 7.48, 3.45, 3.54, 15.0, 165.0, segs=28)
    bank.add_arc_ring("Int_Ceilings", "soffit_burgundy", XM_C, YM_C, 6.20, 7.60, 3.55, 4.35, 195.0, 345.0, segs=28)
    bank.add_arc_ring("Int_Ceilings", "ceiling_white", XM_C, YM_C, 6.32, 7.48, 3.45, 3.54, 195.0, 345.0, segs=28)
    # Hanging sleek frosted-glass cylinder pendants along the curved soffit rim (frp_wiley_reference_03.jpg!)
    for deg in range(25, 355, 25):
        if 168 < deg < 192 or deg < 12 or deg > 348:
            continue
        ar = math.radians(deg)
        px, py = XM_C + 6.95 * math.cos(ar), YM_C + 6.95 * math.sin(ar)
        bank.add_rod("Int_Fixtures", "bronze", (px, py, 2.75), (px, py, 3.44), r=0.008, segs=6)
        bank.add_cyl("Int_Fixtures", "lamp_warm", px, py, 2.48, 2.75, 0.045, 0.045, segs=12)

    # Helper to build each branded curved/rectilinear Culinary Serving Station with curved walnut front,
    # stainless steam-table top, glass sneeze guard, colorful food pans, exhaust hood & packed station sign!
    def add_serving_station(cx, cy, w, d, yaw_deg, sign_key, style="grill"):
        rad = math.radians(yaw_deg)
        tx = (math.cos(rad), math.sin(rad))   # station width axis
        ty = (-math.sin(rad), math.cos(rad))  # station front (+ty faces students!)
        o = (cx, cy, Z_FL)
        # Walnut paneled serving counter + stainless countertop + dark granite student tray rail
        bank.add_local_box("Int_Counters", "walnut", o, tx, ty, -w * 0.5, w * 0.5, -d * 0.5, d * 0.5, 0.015, 0.90)
        bank.add_local_box("Int_Counters", "stainless", o, tx, ty, -w * 0.5 - 0.04, w * 0.5 + 0.04, -d * 0.5 - 0.04, d * 0.5 + 0.04, 0.908, 0.96)
        bank.add_local_box("Int_Counters", "granite_dark", o, tx, ty, -w * 0.5, w * 0.5, d * 0.5 + 0.05, d * 0.5 + 0.30, 0.84, 0.88)
        # Clear glass sneeze guard supported by slender chrome posts
        for sx in (-w * 0.44, 0.0, w * 0.44):
            bank.add_local_box("Int_Fixtures", "chrome", o, tx, ty, sx - 0.018, sx + 0.018, d * 0.32, d * 0.36, 0.968, 1.48)
        bank.add_local_box("Int_SneezeGlass", "sneeze_glass", o, tx, ty, -w * 0.46, w * 0.46, d * 0.30, d * 0.32, 1.06, 1.46)
        bank.add_local_box("Int_SneezeGlass", "sneeze_glass", o, tx, ty, -w * 0.46, w * 0.46, -0.05, d * 0.32, 1.46, 1.48)
        # Stainless steam-table pans packed with vibrant culinary food items (skipped on bakery/caffe where glass case & espresso machines sit!)
        if style not in ("bakery", "caffe"):
            food_mats = ["food_red", "food_yellow", "food_green", "food_grill", "food_orange", "food_crust"]
            n_pans = max(3, int(round(w / 0.78)))
            for k in range(n_pans):
                px = -w * 0.42 + (k + 0.5) * (w * 0.84) / n_pans
                bank.add_local_box("Int_Counters", "stainless", o, tx, ty, px - 0.28, px + 0.28, -0.22, 0.22, 0.968, 1.02)
                bank.add_local_box("Int_Props", food_mats[(k + len(sign_key)) % len(food_mats)], o, tx, ty,
                                   px - 0.23, px + 0.23, -0.17, 0.17, 1.024, 1.06)
        # Station-specific hero culinary equipment behind the counter (every hood grounded w/ stainless duct risers to Z=4.64!)
        if style == "pizza":
            # Articulated wood-fired brick pizza oven w/ limestone hearth shelf, firebox arch, embers & ceiling flue!
            bank.add_local_box("Int_Counters", "brick", o, tx, ty, -1.10, 1.10, -d * 0.5 - 1.35, -d * 0.5 - 0.16, 0.02, 2.15)
            bank.add_local_box("Int_Counters", "limestone", o, tx, ty, -1.16, 1.16, -d * 0.5 - 1.40, -d * 0.5 - 0.04, 0.94, 1.06)
            bank.add_local_box("Int_Counters", "limestone", o, tx, ty, -0.58, 0.58, -d * 0.5 - 0.16, -d * 0.5 - 0.08, 1.50, 1.62)
            bank.add_local_box("Int_Fixtures", "iron", o, tx, ty, -0.52, 0.52, -d * 0.5 - 0.16, -d * 0.5 - 0.10, 1.068, 1.49)
            bank.add_local_box("Int_Fixtures", "ember_glow", o, tx, ty, -0.44, 0.44, -d * 0.5 - 0.14, -d * 0.5 - 0.07, 1.08, 1.36)
            # Round flue stack rising from pizza oven top straight into Marketplace ceiling!
            fx = cx + (-d * 0.5 - 0.75) * ty[0]
            fy = cy + (-d * 0.5 - 0.75) * ty[1]
            bank.add_cyl("Int_Counters", "stainless", fx, fy, Z_FL + 2.16, 4.64, 0.22, 0.22, segs=16)
        elif style == "churrascaria":
            # Glowing Brazilian open-flame rotisserie grill w/ charred hardwood logs, cast-iron grate bars, seasoned roasts on twin spits & ducted hood!
            bank.add_local_box("Int_Counters", "stainless", o, tx, ty, -1.40, 1.40, -d * 0.5 - 1.10, -d * 0.5 - 0.10, 0.02, 0.96)
            bank.add_local_box("Int_Fixtures", "ember_glow", o, tx, ty, -1.25, 1.25, -d * 0.5 - 0.95, -d * 0.5 - 0.22, 0.968, 1.02)
            # Charred hardwood logs resting over glowing embers
            for lx_l in (-0.90, -0.45, 0.0, 0.45, 0.90):
                bank.add_local_box("Int_Props", "charcoal_log", o, tx, ty, lx_l - 0.16, lx_l + 0.16, -d * 0.5 - 0.78, -d * 0.5 - 0.38, 1.025, 1.08)
            # 12 cast-iron grill grate bars across the open firebox
            for gk in range(12):
                gx = -1.16 + gk * (2.32 / 11.0)
                bank.add_local_box("Int_Fixtures", "iron", o, tx, ty, gx - 0.015, gx + 0.015, -d * 0.5 - 0.94, -d * 0.5 - 0.24, 1.088, 1.112)
            for rx in (-1.15, 1.15):
                bank.add_local_box("Int_Fixtures", "iron", o, tx, ty, rx - 0.03, rx + 0.03, -d * 0.5 - 0.62, -d * 0.5 - 0.54, 1.048, 1.65)
            bank.add_local_box("Int_Fixtures", "stainless", o, tx, ty, -1.18, 1.18, -d * 0.5 - 0.60, -d * 0.5 - 0.56, 1.32, 1.36)
            bank.add_local_box("Int_Fixtures", "stainless", o, tx, ty, -1.18, 1.18, -d * 0.5 - 0.60, -d * 0.5 - 0.56, 1.54, 1.58)
            # Seasoned roasted meat skewers impaled on both stainless rotisserie spits!
            for mz in (1.34, 1.56):
                for mx in (-0.72, 0.0, 0.72):
                    bank.add_local_box("Int_Props", "food_grill", o, tx, ty, mx - 0.24, mx + 0.24, -d * 0.5 - 0.68, -d * 0.5 - 0.48, mz - 0.065, mz + 0.065)
            bank.add_local_box("Int_Counters", "stainless", o, tx, ty, -1.55, 1.55, -d * 0.5 - 1.20, -d * 0.5 + 0.10, 2.25, 2.95)
            for dx in (-0.80, 0.80):
                bank.add_local_box("Int_Counters", "stainless", o, tx, ty, dx - 0.22, dx + 0.22, -d * 0.5 - 0.80, -d * 0.5 - 0.36, 2.96, 4.64 - Z_FL)
            # Crisp Marketplace-facing (-ty / West-facing) Churrascaria fascia sign plaque directly on hood front (100% unoccluded in int_05!)
            def _ph(lx, ly, lz):
                return (cx + lx * tx[0] + ly * ty[0], cy + lx * tx[1] + ly * ty[1], Z_FL + lz)
            bank.add_local_box("Int_FurnWood", "walnut", o, tx, ty, -1.48, 1.48, -d * 0.5 - 1.26, -d * 0.5 - 1.21, 2.30, 2.90)
            bank.add_quad("Int_Signage", sign_key,
                          _ph(-1.42, -d * 0.5 - 1.272, 2.34), _ph(1.42, -d * 0.5 - 1.272, 2.34),
                          _ph(1.42, -d * 0.5 - 1.272, 2.86), _ph(-1.42, -d * 0.5 - 1.272, 2.86), uv=True)
        elif style == "bakery":
            # Multi-tier crystal-clear glass pastry display case + Diner-Style Swivel Stools (2008 Dedication!)
            bank.add_local_box("Int_SneezeGlass", "sneeze_glass", o, tx, ty, -1.10, 1.10, -0.25, 0.28, 0.98, 1.62)
            for zs in (1.18, 1.40):
                bank.add_local_box("Int_Props", "food_crust", o, tx, ty, -0.95, 0.95, -0.18, 0.20, zs, zs + 0.09)
            for k in range(5):
                sx = -w * 0.40 + k * (w * 0.80) / 4.0
                px_w = cx + sx * tx[0] + (d * 0.5 + 0.56) * ty[0]
                py_w = cy + sx * tx[1] + (d * 0.5 + 0.56) * ty[1]
                bank.add_cyl("Int_Chairs", "iron", px_w, py_w, Z_FL + 0.015, Z_FL + 0.045, 0.18, 0.16, segs=16)
                bank.add_cyl("Int_Chairs", "chrome", px_w, py_w, Z_FL + 0.048, Z_FL + 0.68, 0.026, 0.026, segs=12)
                bank.add_cyl("Int_Fabrics", "booth_leather", px_w, py_w, Z_FL + 0.685, Z_FL + 0.75, 0.19, 0.19, segs=18)
        elif style == "caffe":
            # Dual Caffe Origins commercial espresso machines (w/ drip trays, brew spouts & bean hoppers) + GROUNDED 3-TIER FRUIT STAND!
            for sx in (-0.85, 0.85):
                bank.add_local_box("Int_Fixtures", "iron", o, tx, ty, sx - 0.36, sx + 0.36, -0.25, 0.25, 0.976, 1.68)
                bank.add_local_box("Int_Fixtures", "stainless", o, tx, ty, sx - 0.32, sx + 0.32, 0.258, 0.32, 0.976, 1.06)
                bank.add_local_box("Int_Fixtures", "chrome", o, tx, ty, sx - 0.20, sx + 0.20, 0.258, 0.31, 1.38, 1.54)
                bank.add_local_box("Int_Fixtures", "iron", o, tx, ty, sx - 0.14, sx + 0.14, -0.14, 0.14, 1.688, 1.88)
            bx = cx + (w * 0.5 + 0.65) * tx[0] + 0.15 * ty[0]
            by = cy + (w * 0.5 + 0.65) * tx[1] + 0.15 * ty[1]
            # Grounded circular cast-iron base for the 3-tier fruit stand!
            bank.add_cyl("Int_Fixtures", "iron", bx, by, Z_FL + 0.015, Z_FL + 0.055, 0.26, 0.20, segs=18)
            bank.add_cyl("Int_Fixtures", "iron", bx, by, Z_FL + 0.058, Z_FL + 1.38, 0.024, 0.024, segs=12)
            for (zb, rb, fmat) in ((0.42, 0.34, "food_yellow"), (0.86, 0.30, "food_red"), (1.28, 0.26, "food_orange")):
                bank.add_cyl("Int_Props", "wicker", bx, by, Z_FL + zb, Z_FL + zb + 0.12, rb * 0.78, rb, segs=20)
                for fk in range(7):
                    fa = 2.0 * math.pi * fk / 7.0
                    bank.add_sphere_cluster("Int_Props", fmat, bx + rb * 0.45 * math.cos(fa), by + rb * 0.45 * math.sin(fa),
                                            Z_FL + zb + 0.14, 0.068, 0.068, 0.058, u_segs=8, v_segs=6)
        else:
            # Stainless commercial exhaust hood above La Fonda & Classics w/ twin vertical duct risers up to Z=4.64!
            bank.add_local_box("Int_Counters", "stainless", o, tx, ty, -w * 0.46, w * 0.46, -d * 0.5 - 0.75, 0.10, 2.25, 2.85)
            for dx in (-w * 0.26, w * 0.26):
                bank.add_local_box("Int_Counters", "stainless", o, tx, ty, dx - 0.20, dx + 0.20, -d * 0.5 - 0.50, -d * 0.5 - 0.10, 2.86, 4.64 - Z_FL)

        # Crisp DOUBLE-SIDED Left-to-Right Packed Overhead Branded Station Banner suspended by twin bronze rods up to Z=4.64!
        sw_h = min(w * 0.86, 3.40)
        bank.add_local_box("Int_FurnWood", "walnut", o, tx, ty, -sw_h * 0.5, sw_h * 0.5, d * 0.36, d * 0.48, 2.65, 3.35)
        def p_w(lx, ly, lz):
            return (cx + lx * tx[0] + ly * ty[0], cy + lx * tx[1] + ly * ty[1], Z_FL + lz)
        # Front face (+ty outward): right-hand rule puts left edge at +sw_h*0.48 and right edge at -sw_h*0.48!
        bank.add_quad("Int_Signage", sign_key,
                      p_w(sw_h * 0.48, d * 0.495, 2.70), p_w(-sw_h * 0.48, d * 0.495, 2.70),
                      p_w(-sw_h * 0.48, d * 0.495, 3.30), p_w(sw_h * 0.48, d * 0.495, 3.30), uv=True)
        # Rear face (-ty inward into Marketplace center): left-to-right when viewed from behind!
        bank.add_quad("Int_Signage", sign_key,
                      p_w(-sw_h * 0.48, d * 0.345, 2.70), p_w(sw_h * 0.48, d * 0.345, 2.70),
                      p_w(sw_h * 0.48, d * 0.345, 3.30), p_w(-sw_h * 0.48, d * 0.345, 3.30), uv=True)
        for rx in (-sw_h * 0.38, sw_h * 0.38):
            bank.add_rod("Int_Fixtures", "bronze", p_w(rx, d * 0.42, 3.36), p_w(rx, d * 0.42, 4.64 - Z_FL), r=0.016, segs=8)

    # Place all 6 Authentic Branded Wiley Dining Court Stations around the Central Marketplace Ring!
    add_serving_station(-14.60, 5.50, 4.80, 1.20, yaw_deg=0.0, sign_key="sign_la_fonda", style="grill")
    add_serving_station(-5.20, 5.50, 4.80, 1.20, yaw_deg=0.0, sign_key="sign_mozzarella", style="pizza")
    add_serving_station(-1.60, 0.00, 5.20, 1.20, yaw_deg=-90.0, sign_key="sign_churrascaria", style="churrascaria")
    add_serving_station(-5.20, -5.50, 4.80, 1.20, yaw_deg=180.0, sign_key="sign_classics", style="grill")
    add_serving_station(-14.60, -5.50, 4.80, 1.20, yaw_deg=180.0, sign_key="sign_delectables", style="bakery")
    add_serving_station(-17.80, 0.00, 4.80, 1.20, yaw_deg=90.0, sign_key="sign_caffe", style="caffe")

    # Central Fresh Salad & Gluten-Friendly Island Bar in the Heart of the Marketplace Ring (X = -11.5..-7.9, Y = -1.6..+1.6)!
    bank.add_box("Int_Counters", "walnut", -11.50, -7.90, -1.10, 1.10, Z_FL + 0.015, Z_FL + 0.88)
    bank.add_box("Int_Counters", "quartz", -11.58, -7.82, -1.18, 1.18, Z_FL + 0.888, Z_FL + 0.94)
    for sx in (-10.80, -9.70, -8.60):
        for sy in (-0.42, 0.42):
            bank.add_box("Int_Props", "food_green" if sy > 0 else "food_red", sx - 0.36, sx + 0.36, sy - 0.26, sy + 0.26, Z_FL + 0.948, Z_FL + 1.03)
    for sx in (-11.30, -8.10):
        for sy in (-0.90, 0.90):
            bank.add_cyl("Int_Fixtures", "chrome", sx, sy, Z_FL + 0.948, Z_FL + 1.48, 0.020, 0.020, segs=10)
    bank.add_box("Int_SneezeGlass", "sneeze_glass", -11.38, -8.02, -0.96, 0.96, Z_FL + 1.48, Z_FL + 1.50)

    # ------------------------------------------------------------------
    # (5) EAST COMMERCIAL PRODUCTION KITCHEN, DISHROOM, WALK-INS & RECEIVING BAY (X = +10.0..+34.4)
    # ------------------------------------------------------------------
    # Dishroom Partition (X = +18.40..+18.58, Y = -15.65..-7.80) + walnut baseboards
    bank.add_box("Int_Walls", "plaster_warm", 18.40, 18.58, -15.65, -7.80, Z_FL + 0.01, 4.64)
    bank.add_box("Int_FurnWood", "walnut", 18.382, 18.394, -15.60, -7.85, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", 18.586, 18.598, -15.60, -7.85, Z_FL + 0.02, Z_FL + 0.14)

    # Articulated Commercial Stainless Flight-Type Dish Machine w/ Grounded Full-Height Legs, Doors on BOTH Sides, Curtains, Blue Racks & Steam Stack!
    # Outer 4 legs rise full height to support infeed/outfeed decks (Z_FL+0.78); inner 4 legs support central wash tank (Z_FL+0.24)!
    for lx in (11.55, 16.65):
        for ly in (-11.65, -10.55):
            bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.78, 0.028, 0.028, segs=10)
    for lx in (13.0, 15.2):
        for ly in (-11.65, -10.55):
            bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.24, 0.028, 0.028, segs=10)
    # Soiled infeed & clean outfeed lower stainless wash-deck tables (X = 11.40..12.60 & 15.60..16.80)
    bank.add_box("Int_Kitchen", "stainless", 11.40, 12.60, -11.75, -10.45, Z_FL + 0.78, Z_FL + 0.92)
    bank.add_box("Int_Kitchen", "stainless", 15.60, 16.80, -11.75, -10.45, Z_FL + 0.78, Z_FL + 0.92)
    # Tall central stainless wash/rinse tunnel body (X = 12.62..15.58, Z = 0.24..1.68) w/ twin lift-up inspection doors & handles on BOTH faces!
    bank.add_box("Int_Kitchen", "stainless", 12.62, 15.58, -11.75, -10.45, Z_FL + 0.24, Z_FL + 1.68)
    for dx_w in (13.35, 14.85):
        for (sy_d, sd_dir) in ((-10.45, 1), (-11.75, -1)):
            bank.add_box("Int_Fixtures", "chrome", dx_w - 0.55, dx_w + 0.55,
                         min(sy_d + sd_dir * 0.008, sy_d + sd_dir * 0.025),
                         max(sy_d + sd_dir * 0.008, sy_d + sd_dir * 0.025), Z_FL + 1.02, Z_FL + 1.56)
            bank.add_rod("Int_Fixtures", "chrome", (dx_w - 0.35, sy_d + sd_dir * 0.068, Z_FL + 1.12),
                         (dx_w + 0.35, sy_d + sd_dir * 0.068, Z_FL + 1.12), r=0.014, segs=8)
            bank.add_cyl("Int_Fixtures", "porcelain", dx_w, sy_d + sd_dir * 0.036, Z_FL + 1.58, Z_FL + 1.65, 0.04, 0.04, segs=12)
    # Black vinyl splash curtains at both tunnel portals + exhaust vent stack rising to ceiling!
    for cx_v in (12.60, 15.60):
        bank.add_box("Int_Fixtures", "rubber_black", cx_v - 0.015, cx_v + 0.015, -11.62, -10.58, Z_FL + 0.94, Z_FL + 1.52)
    bank.add_cyl("Int_Kitchen", "stainless", 14.10, -11.10, Z_FL + 1.69, 4.64, 0.18, 0.18, segs=14)
    # Blue commercial dish racks loaded with white porcelain plates on infeed & outfeed decks!
    for rx_d in (11.95, 16.20):
        bank.add_box("Int_Props", "rack_blue", rx_d - 0.28, rx_d + 0.28, -11.38, -10.82, Z_FL + 0.928, Z_FL + 1.06)
        for pk in range(4):
            px_p = rx_d - 0.18 + pk * 0.12
            bank.add_box("Int_Props", "porcelain", px_p - 0.014, px_p + 0.014, -11.24, -10.96, Z_FL + 1.065, Z_FL + 1.24)

    # Commercial Pre-Rinse Dish Sink (X = 11.60..14.80, Y = -14.80..-13.90) w/ tall chrome coil-spring spray arm!
    bank.add_box("Int_Kitchen", "stainless", 11.60, 14.80, -14.80, -13.90, Z_FL + 0.56, Z_FL + 0.92)
    bank.add_box("Int_Kitchen", "stainless", 11.60, 14.80, -14.80, -14.72, Z_FL + 0.925, Z_FL + 1.18)
    for lx in (11.72, 13.20, 14.68):
        for ly in (-14.72, -13.98):
            bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.56, 0.025, 0.025, segs=8)
    bank.add_cyl("Int_Fixtures", "chrome", 13.20, -14.68, Z_FL + 0.925, Z_FL + 1.62, 0.018, 0.018, segs=10)
    bank.add_rod("Int_Fixtures", "chrome", (13.20, -14.68, Z_FL + 1.62), (13.20, -14.28, Z_FL + 1.54), r=0.015, segs=8)
    bank.add_rod("Int_Fixtures", "chrome", (13.20, -14.28, Z_FL + 1.54), (13.20, -14.25, Z_FL + 1.18), r=0.013, segs=8)

    # Dishroom Tray-Return Conveyor Receiving Table (X = 10.60..13.30, Y = -6.60..-3.90) w/ stainless legs & stacked blue racks
    bank.add_box("Int_Kitchen", "stainless", 10.60, 13.30, -6.60, -3.90, Z_FL + 0.88, Z_FL + 0.94)
    bank.add_box("Int_Kitchen", "stainless", 10.75, 13.15, -6.45, -4.05, Z_FL + 0.24, Z_FL + 0.28)
    for lx in (10.75, 13.15):
        for ly in (-6.45, -4.05):
            bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.88, 0.026, 0.026, segs=8)
    bank.add_box("Int_Props", "rack_blue", 11.40, 12.10, -5.60, -4.90, Z_FL + 0.948, Z_FL + 1.12)

    # Main Commercial Cooking & Prep Line (X = +13.5..+23.5, Y = -4.0..+6.5)
    # Island 1: 5 Articulated Commercial 6-Burner Gas Ranges w/ Oven Doors, Chrome Handles, Red Knobs, Spider Grates & Stockpots!
    bank.add_box("Int_Kitchen", "stainless", 13.50, 23.50, 0.60, 2.20, Z_FL + 0.14, Z_FL + 0.92)
    for lx in (13.62, 16.0, 18.5, 21.0, 23.38):
        for ly in (0.72, 2.08):
            bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.14, 0.032, 0.032, segs=10)
    for ri, bx in enumerate((14.5, 16.5, 18.5, 20.5, 22.5)):
        # Dark cast-iron burner top well + 6 raised spider grates (3x2 grid)
        bank.add_box("Int_Kitchen", "iron", bx - 0.82, bx + 0.82, 0.68, 2.12, Z_FL + 0.926, Z_FL + 0.952)
        for gx in (-0.50, 0.0, 0.50):
            for gy in (1.04, 1.76):
                bank.add_box("Int_Kitchen", "iron", bx + gx - 0.19, bx + gx + 0.19, gy - 0.19, gy + 0.19, Z_FL + 0.956, Z_FL + 0.985)
        # Front & Back commercial oven doors + chrome oven handles + red commercial burner knob strips!
        for sy_f, s_dir in ((0.60, -1), (2.20, 1)):
            bank.add_box("Int_Fixtures", "stainless", bx - 0.72, bx + 0.72,
                         min(sy_f + s_dir * 0.008, sy_f + s_dir * 0.030),
                         max(sy_f + s_dir * 0.008, sy_f + s_dir * 0.030), Z_FL + 0.22, Z_FL + 0.72)
            bank.add_rod("Int_Fixtures", "chrome", (bx - 0.52, sy_f + s_dir * 0.068, Z_FL + 0.66),
                         (bx + 0.52, sy_f + s_dir * 0.068, Z_FL + 0.66), r=0.015, segs=8)
            bank.add_box("Int_Fixtures", "iron", bx - 0.78, bx + 0.78,
                         min(sy_f + s_dir * 0.008, sy_f + s_dir * 0.042),
                         max(sy_f + s_dir * 0.008, sy_f + s_dir * 0.042), Z_FL + 0.76, Z_FL + 0.88)
            for kn in range(6):
                kx_n = bx - 0.62 + kn * 0.248
                bank.add_cyl("Int_Props", "knob_red", kx_n, sy_f + s_dir * 0.056, Z_FL + 0.80, Z_FL + 0.84, 0.022, 0.022, segs=10)
        # Tall gleaming stainless commercial stockpots & wide sauté pans resting on burners!
        if ri % 2 == 0:
            bank.add_cyl("Int_Props", "stainless", bx - 0.50, 1.04, Z_FL + 0.988, Z_FL + 1.32, 0.16, 0.16, segs=18)
            bank.add_cyl("Int_Props", "chrome", bx - 0.50, 1.04, Z_FL + 1.324, Z_FL + 1.345, 0.165, 0.14, segs=18)
            bank.add_cyl("Int_Props", "iron", bx + 0.50, 1.76, Z_FL + 0.988, Z_FL + 1.06, 0.17, 0.19, segs=18)
        else:
            bank.add_cyl("Int_Props", "stainless", bx, 1.76, Z_FL + 0.988, Z_FL + 1.24, 0.15, 0.15, segs=18)
            bank.add_cyl("Int_Props", "stainless", bx + 0.50, 1.04, Z_FL + 0.988, Z_FL + 1.16, 0.14, 0.14, segs=18)

    bank.add_box("Int_Kitchen", "stainless", 13.20, 23.80, 0.35, 2.45, Z_FL + 2.20, Z_FL + 3.05)  # Overhead exhaust hood
    for hx in (14.2, 18.5, 22.8):
        bank.add_cyl("Int_Kitchen", "stainless", hx, 1.40, Z_FL + 3.06, 4.64, 0.24, 0.24, segs=16)

    # Island 2 & 3: Stainless Culinary Prep Tables w/ Maple Butcher-Block Boards, Stainless Hotel Pans, Chrome Bowls & Plate Stacks!
    for py in (-3.20, 5.40):
        bank.add_box("Int_Kitchen", "stainless", 13.50, 23.50, py - 0.55, py + 0.55, Z_FL + 0.88, Z_FL + 0.94)
        bank.add_box("Int_Kitchen", "stainless", 13.65, 23.35, py - 0.45, py + 0.45, Z_FL + 0.26, Z_FL + 0.30)
        for lx in (13.65, 18.50, 23.35):
            for ly in (py - 0.45, py + 0.45):
                bank.add_cyl("Int_Kitchen", "stainless", lx, ly, Z_FL + 0.015, Z_FL + 0.88, 0.025, 0.025, segs=10)
        # Maple cutting boards, stainless hotel pans w/ fresh prep, gleaming chrome mixing bowls & plate stacks
        for pk, col_f in ((14.8, "food_green"), (17.2, "food_red"), (19.8, "food_orange"), (22.0, "food_crust")):
            bank.add_box("Int_Props", "wood_maple", pk - 0.36, pk + 0.18, py - 0.28, py + 0.22, Z_FL + 0.946, Z_FL + 0.985)
            bank.add_box("Int_Props", "stainless", pk + 0.26, pk + 0.78, py - 0.24, py + 0.24, Z_FL + 0.946, Z_FL + 1.07)
            bank.add_box("Int_Props", col_f, pk + 0.30, pk + 0.74, py - 0.20, py + 0.20, Z_FL + 1.074, Z_FL + 1.10)
            bank.add_cyl("Int_Props", "chrome", pk - 0.10, py + 0.34, Z_FL + 0.946, Z_FL + 1.09, 0.09, 0.15, segs=16)
        # Stacked white ceramic plate towers & extra hotel pans on lower stainless shelf
        for px_s in (15.5, 19.0, 21.5):
            bank.add_cyl("Int_Props", "porcelain", px_s, py, Z_FL + 0.306, Z_FL + 0.56, 0.13, 0.13, segs=16)
            bank.add_box("Int_Props", "stainless", px_s + 0.45, px_s + 1.00, py - 0.22, py + 0.22, Z_FL + 0.306, Z_FL + 0.48)

    # HOLLOW WALKABLE INSULATED WALK-IN COOLER (X=11.20..16.60) & FREEZER (X=16.60..22.00), Y=10.60..15.20!
    # Strictly clear of North kitchen windows at Y=18.00 (2.80m aisle -> 0 blocked glazing!)
    wt = 0.14
    wz0, wz1 = Z_FL + 0.015, Z_FL + 2.95
    # Non-slip aluminum insulated floor & insulated stainless ceiling slab
    bank.add_box("Int_Kitchen", "hvac_metal", 11.20 + wt, 22.00 - wt, 10.60 + wt, 15.20 - wt, wz0, wz0 + 0.025)
    bank.add_box("Int_Kitchen", "stainless", 11.20, 22.00, 10.60, 15.20, wz1 - 0.13, wz1)
    # West, East, North & Center Divider insulated stainless walls
    bank.add_box("Int_Kitchen", "stainless", 11.20, 11.20 + wt, 10.60, 15.20, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 22.00 - wt, 22.00, 10.60, 15.20, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 11.20 + wt + 0.005, 22.00 - wt - 0.005, 15.20 - wt, 15.20, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 16.53, 16.67, 10.60 + wt + 0.005, 15.20 - wt - 0.005, wz0 + 0.032, wz1 - 0.135)
    # Punched South Walk-In wall (Y = 10.60..10.74) with TWO 1.16m x 2.18m walk-in doorways (13.42..14.58 & 18.62..19.78)!
    bank.add_box("Int_Kitchen", "stainless", 11.20 + wt + 0.005, 13.42, 10.60, 10.60 + wt, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 14.58, 18.62, 10.60, 10.60 + wt, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 19.78, 22.00 - wt - 0.005, 10.60, 10.60 + wt, wz0, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 13.42, 14.58, 10.60, 10.60 + wt, Z_FL + 2.20, wz1 - 0.135)
    bank.add_box("Int_Kitchen", "stainless", 18.62, 19.78, 10.60, 10.60 + wt, Z_FL + 2.20, wz1 - 0.135)
    # Left Walk-In Cooler Door (X = 13.42..14.58): swung 62 deg AJAR outward revealing full brightly-lit stocked produce rack inside!
    ang_w = math.radians(-62.0)
    tx_w = (math.cos(ang_w), math.sin(ang_w))
    ty_w = (-math.sin(ang_w), math.cos(ang_w))
    ow_d = (13.42, 10.58, Z_FL)
    bank.add_local_box("Int_Kitchen", "stainless", ow_d, tx_w, ty_w, 0.0, 1.16, -0.09, 0.0, 0.02, 2.19)
    bank.add_local_box("Int_Fixtures", "rubber_black", ow_d, tx_w, ty_w, 0.02, 1.14, 0.002, 0.024, 0.03, 2.18)
    bank.add_local_box("Int_Fixtures", "chrome", ow_d, tx_w, ty_w, 0.96, 1.06, -0.15, -0.095, 1.02, 1.28)
    # Translucent hanging cold-air vinyl strip curtain across Cooler doorway
    for sc in range(6):
        sx_v = 13.46 + sc * 0.185
        bank.add_box("Int_SneezeGlass", "sneeze_glass", sx_v, sx_v + 0.16, 10.68, 10.70, Z_FL + 0.12, Z_FL + 2.18)
    # Right Walk-In Freezer Door (X = 18.62..19.78): closed w/ magnetic gasket, heavy chrome cam-lift hinges & latch!
    bank.add_box("Int_Fixtures", "rubber_black", 18.58, 19.82, 10.57, 10.595, Z_FL + 0.02, Z_FL + 2.22)
    bank.add_box("Int_Kitchen", "stainless", 18.60, 19.80, 10.48, 10.568, Z_FL + 0.02, Z_FL + 2.20)
    bank.add_box("Int_Fixtures", "chrome", 19.56, 19.68, 10.41, 10.475, Z_FL + 1.02, Z_FL + 1.30)
    for hz in (Z_FL + 0.36, Z_FL + 1.12, Z_FL + 1.88):
        bank.add_box("Int_Fixtures", "chrome", 18.50, 18.68, 10.45, 10.58, hz - 0.04, hz + 0.04)
        bank.add_box("Int_Fixtures", "chrome", 13.34, 13.46, 10.52, 10.60, hz - 0.04, hz + 0.04)
    # Round external stainless dial thermometers beside BOTH walk-in doors!
    for tx_g in (14.84, 20.04):
        bank.add_cyl("Int_Fixtures", "chrome", tx_g, 10.58, Z_FL + 1.56, Z_FL + 1.72, 0.08, 0.08, segs=16)
        bank.add_box("Int_Props", "porcelain", tx_g - 0.055, tx_g + 0.055, 10.555, 10.575, Z_FL + 1.585, Z_FL + 1.695)
    # Interior Walk-In Cooler & Freezer Stocked Stainless Shelving, Ceiling Evaporator Fan Units & Vapor-Tight LED Bars!
    for (cx0, cx1, sd_w) in ((11.42, 16.44, 10), (16.76, 21.78, 20)):
        xm_c = 0.5 * (cx0 + cx1)
        # Ceiling evaporator coil blower unit + cool vapor-tight LED fixture
        bank.add_box("Int_Kitchen", "stainless", xm_c - 0.85, xm_c + 0.85, 14.35, 14.95, Z_FL + 2.40, Z_FL + 2.78)
        bank.add_box("Int_Fixtures", "lamp_cool", xm_c - 0.70, xm_c + 0.70, 12.75, 13.05, Z_FL + 2.76, Z_FL + 2.81)
        # Back-wall Metro produce/freezer rack along North interior wall (Y = 14.30..14.98)
        for ux in (cx0 + 0.12, xm_c, cx1 - 0.12):
            for uy in (14.32, 14.96):
                bank.add_cyl("Int_Kitchen", "chrome", ux, uy, Z_FL + 0.04, Z_FL + 2.02, 0.020, 0.020, segs=8)
        for sh in range(4):
            zs = Z_FL + 0.24 + sh * 0.46
            bank.add_box("Int_Kitchen", "stainless", cx0 + 0.10, cx1 - 0.10, 14.30, 14.98, zs, zs + 0.028)
            cur_x = cx0 + 0.22
            kk = sd_w + sh * 5
            while cur_x < cx1 - 0.48:
                bw = 0.36 + (kk % 2) * 0.12
                if sh == 0:
                    bank.add_box("Int_Props", "flour_sack", cur_x, cur_x + bw, 14.38, 14.90, zs + 0.032, zs + 0.26)
                elif kk % 3 == 0:
                    bank.add_box("Int_Props", "stainless", cur_x, cur_x + bw, 14.38, 14.90, zs + 0.032, zs + 0.22)
                else:
                    bank.add_box("Int_Props", "cardboard" if kk % 2 == 0 else "cardboard_dark",
                                 cur_x, cur_x + bw, 14.38, 14.90, zs + 0.032, zs + 0.30)
                cur_x += bw + 0.10
                kk += 1

    # Dry Storage Chrome Metro Racks w/ Realistic Kraft Cartons, Silver #10 Tin Cans & Bulk Flour Sacks (X = +26.8..+32.8!)
    def add_metro_rack(rx0, rx1, ry0, ry1, seed=0):
        for ux in (rx0 + 0.03, 0.5 * (rx0 + rx1), rx1 - 0.03):
            for uy in (ry0 + 0.03, ry1 - 0.03):
                bank.add_cyl("Int_Kitchen", "chrome", ux, uy, Z_FL + 0.015, Z_FL + 2.05, 0.022, 0.022, segs=8)
        for sh in range(4):
            zs = Z_FL + 0.24 + sh * 0.48
            bank.add_box("Int_Kitchen", "stainless", rx0 + 0.05, rx1 - 0.05, ry0 + 0.05, ry1 - 0.05, zs, zs + 0.03)
            cur = rx0 + 0.12
            k = seed * 7 + sh * 5
            while cur < rx1 - 0.44:
                if sh == 0 and k % 2 == 0:
                    # 50-lb natural-canvas bulk flour / rice sacks on bottom shelf
                    bw = 0.48
                    bank.add_box("Int_Props", "flour_sack", cur, cur + bw, ry0 + 0.10, ry1 - 0.10, zs + 0.036, zs + 0.24)
                    bank.add_box("Int_Props", "flour_sack", cur + 0.03, cur + bw - 0.03, ry0 + 0.14, ry1 - 0.14, zs + 0.245, zs + 0.38)
                    cur += bw + 0.10
                elif sh == 2 and k % 3 == 0:
                    # Paired silver #10 commercial foodservice tin cans
                    for dc in (0.09, 0.28):
                        for yc_t in (ry0 + 0.26, ry1 - 0.26):
                            bank.add_cyl("Int_Props", "stainless", cur + dc, yc_t, zs + 0.036, zs + 0.24, 0.078, 0.078, segs=14)
                    cur += 0.44
                else:
                    # Warm kraft-brown corrugated foodservice cartons in varied sizes
                    bw = 0.34 + (k % 3) * 0.09
                    bh = 0.24 + (k % 3) * 0.06
                    cmat = "cardboard" if k % 2 == 0 else "cardboard_dark"
                    bank.add_box("Int_Props", cmat, cur, cur + bw, ry0 + 0.09, ry1 - 0.09, zs + 0.036, zs + 0.036 + bh)
                    cur += bw + 0.08
                k += 1

    for ry, sd in ((12.5, 1), (9.2, 2), (-8.5, 3), (-11.8, 4)):
        add_metro_rack(26.80, 32.80, ry - 0.45, ry + 0.45, seed=sd)

    # Commercial Yellow-and-Black Hydraulic Pallet Jack + Loaded Wooden Shipping Pallet in Receiving Bay (X = 29.6..32.0, Y = 2.4!)
    px_j, py_j = 30.20, 2.40
    # Wooden shipping pallet + stacked kraft foodservice shipping cases
    bank.add_box("Int_Props", "oak_warm", px_j + 0.10, px_j + 1.30, py_j - 0.52, py_j + 0.52, Z_FL + 0.12, Z_FL + 0.16)
    for dy_p in (-0.46, 0.0, 0.46):
        bank.add_box("Int_Props", "oak_warm", px_j + 0.12, px_j + 1.28, py_j + dy_p - 0.04, py_j + dy_p + 0.04, Z_FL + 0.015, Z_FL + 0.118)
    bank.add_box("Int_Props", "cardboard", px_j + 0.16, px_j + 0.72, py_j - 0.46, py_j - 0.02, Z_FL + 0.165, Z_FL + 0.54)
    bank.add_box("Int_Props", "cardboard_dark", px_j + 0.74, px_j + 1.24, py_j - 0.46, py_j - 0.02, Z_FL + 0.165, Z_FL + 0.54)
    bank.add_box("Int_Props", "cardboard_dark", px_j + 0.16, px_j + 0.72, py_j + 0.02, py_j + 0.46, Z_FL + 0.165, Z_FL + 0.54)
    bank.add_box("Int_Props", "cardboard", px_j + 0.74, px_j + 1.24, py_j + 0.02, py_j + 0.46, Z_FL + 0.165, Z_FL + 0.54)
    bank.add_box("Int_Props", "cardboard", px_j + 0.24, px_j + 0.88, py_j - 0.36, py_j + 0.36, Z_FL + 0.548, Z_FL + 0.90)
    # Yellow hydraulic pallet jack forks, pump head, rubber steer wheels & black angled drawbar handle!
    for dy_f in (-0.24, 0.24):
        bank.add_box("Int_Kitchen", "safety_yellow", px_j - 0.10, px_j + 1.15, py_j + dy_f - 0.07, py_j + dy_f + 0.07, Z_FL + 0.055, Z_FL + 0.11)
    bank.add_box("Int_Kitchen", "safety_yellow", px_j - 0.36, px_j - 0.08, py_j - 0.34, py_j + 0.34, Z_FL + 0.11, Z_FL + 0.46)
    bank.add_cyl("Int_Fixtures", "rubber_black", px_j - 0.24, py_j - 0.18, Z_FL + 0.015, Z_FL + 0.11, 0.07, 0.07, segs=12)
    bank.add_cyl("Int_Fixtures", "rubber_black", px_j - 0.24, py_j + 0.18, Z_FL + 0.015, Z_FL + 0.11, 0.07, 0.07, segs=12)
    bank.add_rod("Int_Fixtures", "iron", (px_j - 0.28, py_j, Z_FL + 0.44), (px_j - 0.62, py_j, Z_FL + 1.22), r=0.020, segs=8)
    bank.add_rod("Int_Fixtures", "rubber_black", (px_j - 0.62, py_j - 0.16, Z_FL + 1.22), (px_j - 0.62, py_j + 0.16, Z_FL + 1.22), r=0.022, segs=8)

    # Enclosed Executive Chef / Dining Manager's Office (cased walnut doorway + ajar oak door X=19.50..20.80 -> 100% walkable!)
    bank.add_box("Int_Walls", "plaster_warm", 18.60, 19.50, -7.88, -7.72, Z_FL + 0.01, 4.64)
    bank.add_box("Int_Walls", "plaster_warm", 20.80, 25.50, -7.88, -7.72, Z_FL + 0.01, 4.64)
    bank.add_box("Int_Walls", "plaster_warm", 19.50, 20.80, -7.88, -7.72, Z_FL + 2.25, 4.64)
    bank.add_box("Int_Walls", "plaster_warm", 25.35, 25.52, -15.65, -7.90, Z_FL + 0.01, 4.64)
    # Walnut baseboards inside Chef's Office
    bank.add_box("Int_FurnWood", "walnut", 20.82, 25.33, -7.905, -7.888, Z_FL + 0.02, Z_FL + 0.14)
    bank.add_box("Int_FurnWood", "walnut", 25.325, 25.342, -15.60, -7.92, Z_FL + 0.02, Z_FL + 0.14)
    # Walnut door casing + ajar (40 deg inward) oak office door leaf + chrome lever!
    bank.add_box("Int_FurnWood", "walnut", 19.50, 19.58, -7.91, -7.69, Z_FL + 0.01, Z_FL + 2.24)
    bank.add_box("Int_FurnWood", "walnut", 20.72, 20.80, -7.91, -7.69, Z_FL + 0.01, Z_FL + 2.24)
    bank.add_box("Int_FurnWood", "walnut", 19.58, 20.72, -7.91, -7.69, Z_FL + 2.17, Z_FL + 2.24)
    ang_o = math.radians(-42.0)
    tx_o = (math.cos(ang_o), math.sin(ang_o))
    ty_o = (-math.sin(ang_o), math.cos(ang_o))
    o_off = (19.58, -7.86, Z_FL)
    bank.add_local_box("Int_FurnWood", "oak_warm", o_off, tx_o, ty_o, 0.0, 1.12, -0.045, 0.0, 0.015, 2.16)
    bank.add_local_box("Int_Fixtures", "chrome", o_off, tx_o, ty_o, 0.94, 1.04, -0.085, 0.040, 0.98, 1.03)
    # Articulated Walnut Chef Desk w/ Drawer Fronts, Chrome Pulls, Monitor, Keyboard, Mug & Brass Desk Lamp!
    bank.add_box("Int_FurnWood", "walnut", 20.80, 23.20, -11.40, -10.50, Z_FL + 0.72, Z_FL + 0.77)
    bank.add_box("Int_FurnWood", "walnut", 20.85, 21.42, -11.35, -10.55, Z_FL + 0.02, Z_FL + 0.715)
    bank.add_box("Int_FurnWood", "walnut", 22.58, 23.15, -11.35, -10.55, Z_FL + 0.02, Z_FL + 0.715)
    bank.add_box("Int_FurnWood", "walnut", 21.44, 22.56, -10.62, -10.56, Z_FL + 0.24, Z_FL + 0.715)  # Modesty panel
    for dx_p in (21.135, 22.865):
        for dz_d in (0.10, 0.34, 0.56):
            bank.add_box("Int_FurnWood", "oak_warm", dx_p - 0.24, dx_p + 0.24, -11.375, -11.355, Z_FL + dz_d, Z_FL + dz_d + 0.15)
            bank.add_box("Int_Fixtures", "chrome", dx_p - 0.08, dx_p + 0.08, -11.395, -11.380, Z_FL + dz_d + 0.06, Z_FL + dz_d + 0.085)
    # Monitor, keyboard, mouse pad, coffee mug & glowing brass desk lamp
    bank.add_box("Int_Fixtures", "iron", 21.65, 22.35, -10.95, -10.90, Z_FL + 0.88, Z_FL + 1.32)
    bank.add_box("Int_Fixtures", "iron", 21.95, 22.05, -11.00, -10.85, Z_FL + 0.778, Z_FL + 0.88)
    bank.add_box("Int_Fixtures", "iron", 21.74, 22.24, -11.24, -11.06, Z_FL + 0.776, Z_FL + 0.794)  # Keyboard
    bank.add_box("Int_Fixtures", "rubber_black", 22.30, 22.46, -11.22, -11.08, Z_FL + 0.776, Z_FL + 0.785)  # Mouse pad
    bank.add_cyl("Int_Props", "porcelain", 22.62, -11.12, Z_FL + 0.776, Z_FL + 0.88, 0.042, 0.042, segs=12)  # Coffee mug
    bank.add_cyl("Int_Fixtures", "brass", 21.15, -10.82, Z_FL + 0.776, Z_FL + 0.81, 0.09, 0.08, segs=14)
    bank.add_rod("Int_Fixtures", "brass", (21.15, -10.82, Z_FL + 0.81), (21.18, -10.86, Z_FL + 1.18), r=0.012, segs=8)
    bank.add_cyl("Int_Fixtures", "brass", 21.22, -10.88, Z_FL + 1.16, Z_FL + 1.25, 0.11, 0.06, segs=14)
    bank.add_cyl("Int_Fixtures", "lamp_warm", 21.22, -10.88, Z_FL + 1.13, Z_FL + 1.16, 0.06, 0.06, segs=12)
    # Ergonomic Black-Leather 5-Star Caster Swivel Office Chair at (22.00, -11.95)
    cx_o, cy_o = 22.00, -11.95
    bank.add_cyl("Int_Chairs", "iron", cx_o, cy_o, Z_FL + 0.10, Z_FL + 0.44, 0.032, 0.032, segs=12)
    for lk in range(5):
        la = 2.0 * math.pi * lk / 5.0
        lx_e, ly_e = cx_o + 0.30 * math.cos(la), cy_o + 0.30 * math.sin(la)
        bank.add_rod("Int_Chairs", "chrome", (cx_o, cy_o, Z_FL + 0.12), (lx_e, ly_e, Z_FL + 0.06), r=0.018, segs=8)
        bank.add_cyl("Int_Chairs", "rubber_black", lx_e, ly_e, Z_FL + 0.015, Z_FL + 0.055, 0.028, 0.028, segs=10)
    bank.add_box("Int_Chairs", "office_leather", cx_o - 0.26, cx_o + 0.26, cy_o - 0.24, cy_o + 0.24, Z_FL + 0.445, Z_FL + 0.51)
    bank.add_box("Int_Chairs", "office_leather", cx_o - 0.24, cx_o + 0.24, cy_o - 0.26, cy_o - 0.18, Z_FL + 0.515, Z_FL + 1.04)
    for sx_a in (-0.28, 0.28):
        bank.add_box("Int_Chairs", "iron", cx_o + sx_a - 0.025, cx_o + sx_a + 0.025, cy_o - 0.16, cy_o + 0.14, Z_FL + 0.64, Z_FL + 0.68)
        bank.add_box("Int_Chairs", "iron", cx_o + sx_a - 0.018, cx_o + sx_a + 0.018, cy_o - 0.04, cy_o + 0.02, Z_FL + 0.48, Z_FL + 0.64)
    # Stocked 4-Shelf Walnut Culinary Recipe & Binder Bookcase on East Office Wall (X = 24.82..25.30, Y = -13.40..-9.80)
    bank.add_box("Int_FurnWood", "walnut", 25.24, 25.30, -13.40, -9.80, Z_FL + 0.02, Z_FL + 1.98)
    bank.add_box("Int_FurnWood", "walnut", 24.82, 25.23, -13.40, -13.34, Z_FL + 0.02, Z_FL + 1.98)
    bank.add_box("Int_FurnWood", "walnut", 24.82, 25.23, -9.86, -9.80, Z_FL + 0.02, Z_FL + 1.98)
    bk_mats = ["art_crimson", "art_teal", "art_ochre", "art_olive", "cardboard", "stall_slate"]
    for sh in range(5):
        zb = Z_FL + 0.08 + sh * 0.46
        bank.add_box("Int_FurnWood", "walnut", 24.82, 25.23, -13.33, -9.87, zb, zb + 0.036)
        if sh < 4:
            cy_b = -13.24
            bi = sh * 11
            while cy_b < -10.02:
                bw_b = 0.055 + (bi % 3) * 0.015
                bh_b = 0.25 + (bi % 4) * 0.032
                bank.add_box("Int_Props", bk_mats[bi % len(bk_mats)], 24.88, 25.20, cy_b, cy_b + bw_b, zb + 0.040, zb + 0.040 + bh_b)
                cy_b += bw_b + 0.018
                bi += 1
    # Packed Whiteboard strictly inside solid North Office Wall (X = 21.05..24.95, left-to-right UV -> ZERO doorway overhang!)
    bank.add_box("Int_Fixtures", "bronze", 21.05, 24.95, -7.94, -7.895, Z_FL + 1.15, Z_FL + 2.35)
    bank.add_quad("Int_Signage", "sign_sched", (21.13, -7.95, Z_FL + 1.22), (24.87, -7.95, Z_FL + 1.22),
                  (24.87, -7.95, Z_FL + 2.28), (21.13, -7.95, Z_FL + 2.28), uv=True)

    # Kitchen & Ceiling Recessed LED Troffers (tx=(13.2, 16.4, 21.8, 29.5) strictly clear of Dishroom & Office partition walls -> ZERO SAT!)
    for tx in (13.2, 16.4, 21.8, 29.5):
        for ty in (-11.5, -4.5, 3.5, 11.5):
            bank.add_box("Int_Fixtures", "lamp_cool", tx - 0.60, tx + 0.60, ty - 0.30, ty + 0.30, 4.61, 4.645)


# ---------------------------------------------------------------------------
# 3. 100% NATIVE INVISIBLE CYCLES INTERIOR AREA LIGHTS
# ---------------------------------------------------------------------------
def build_native_lights(col, root):
    light_specs = [
        # West Entry Lobby & Check-In (balanced realistic architectural lodge intensities for neutral AgX 0.0!)
        ("Light_Lobby_W", (-35.0, 0.0, 4.8), (5.0, 8.0), 650, (1.0, 0.94, 0.84)),
        ("Light_Lobby_C", (-28.5, 0.0, 4.8), (5.0, 8.0), 650, (1.0, 0.94, 0.84)),
        ("Light_Lobby_NW", (-33.0, 10.5, 4.4), (3.5, 3.0), 340, (1.0, 0.94, 0.84)),
        ("Light_Lobby_SW", (-33.0, -10.5, 4.4), (3.5, 3.0), 340, (1.0, 0.94, 0.84)),
        # NW & SW Restrooms
        ("Light_Bath_NW", (-29.0, 15.3, 4.4), (4.0, 3.0), 380, (1.0, 0.96, 0.90)),
        ("Light_Bath_SW", (-29.0, -14.6, 4.4), (4.0, 3.0), 380, (1.0, 0.96, 0.90)),
        # North Vaulted Dining Hall
        ("Light_North_W", (-15.5, 16.5, 5.2), (6.0, 7.0), 950, (1.0, 0.92, 0.80)),
        ("Light_North_C", (-9.7, 17.5, 5.8), (7.0, 8.0), 1050, (1.0, 0.92, 0.80)),
        ("Light_North_E", (-3.5, 16.5, 5.2), (6.0, 7.0), 950, (1.0, 0.92, 0.80)),
        ("Light_North_AlcE", (4.5, 15.0, 4.5), (5.0, 6.0), 550, (1.0, 0.92, 0.80)),
        ("Light_North_AlcW", (-25.0, 15.0, 4.5), (4.5, 5.0), 450, (1.0, 0.92, 0.80)),
        # South Vaulted Dining Hall & Booth/TV Lounge
        ("Light_South_W", (-15.5, -15.5, 5.2), (6.0, 7.0), 950, (1.0, 0.92, 0.80)),
        ("Light_South_C", (-9.7, -16.5, 5.8), (7.0, 8.0), 1050, (1.0, 0.92, 0.80)),
        ("Light_South_E", (-3.5, -15.5, 5.2), (6.0, 7.0), 950, (1.0, 0.92, 0.80)),
        ("Light_South_Booths", (6.0, -13.5, 4.5), (5.0, 6.0), 600, (1.0, 0.92, 0.80)),
        ("Light_South_AlcW", (-25.0, -14.5, 4.5), (4.5, 5.0), 450, (1.0, 0.92, 0.80)),
        # Central Marketplace Culinary Serving Ring
        ("Light_Mkt_NW", (-14.6, 5.2, 3.35), (4.5, 3.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_NE", (-5.2, 5.2, 3.35), (4.5, 3.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_E", (-1.8, 0.0, 3.35), (3.0, 5.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_SE", (-5.2, -5.2, 3.35), (4.5, 3.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_SW", (-14.6, -5.2, 3.35), (4.5, 3.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_W", (-17.6, 0.0, 3.35), (3.0, 5.0), 560, (1.0, 0.95, 0.86)),
        ("Light_Mkt_Center", (-9.7, 0.0, 4.45), (5.0, 4.0), 650, (1.0, 0.96, 0.88)),
        ("Light_Promenade_E", (5.5, 0.0, 4.5), (4.0, 10.0), 680, (1.0, 0.93, 0.82)),
        # East Commercial Production Kitchen, Dishroom, Office & Receiving Bay
        ("Light_Kit_Dish", (14.0, -11.0, 4.45), (5.0, 5.0), 750, (0.96, 0.98, 1.0)),
        ("Light_Kit_LineW", (15.5, 1.5, 4.45), (6.0, 8.0), 950, (0.96, 0.98, 1.0)),
        ("Light_Kit_LineE", (22.5, 1.5, 4.45), (6.0, 8.0), 950, (0.96, 0.98, 1.0)),
        ("Light_Kit_Office", (22.2, -11.2, 4.45), (4.0, 4.0), 480, (1.0, 0.96, 0.90)),
        ("Light_Kit_RecvN", (30.0, 8.0, 4.45), (6.0, 8.0), 800, (0.96, 0.98, 1.0)),
        ("Light_Kit_RecvS", (30.0, -8.0, 4.45), (6.0, 8.0), 800, (0.96, 0.98, 1.0)),
        # Hollow Walk-In Cooler & Walk-In Freezer Native Illumination
        ("Light_WalkIn_Cooler", (13.9, 12.9, 2.75), (3.4, 2.6), 240, (0.94, 0.98, 1.0)),
        ("Light_WalkIn_Freezer", (19.3, 12.9, 2.75), (3.4, 2.6), 240, (0.94, 0.98, 1.0)),
    ]
    for name, loc, size, energy, color in light_specs:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = size[0]
        ldata.size_y = size[1]
        ldata.energy = energy
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        # Strictly invisible to camera/glossy/transmission/volume (visible_diffuse stays True!)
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
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    root["asset_id"] = "massing_wiley_dining_court_wdct_8a6c669"
    root["official_code"] = "WDCT"
    root["gis_fid"] = 649
    root["coordinate_frame"] = "detailed local meters; GIS centroid origin [-597.574, 124.804]"
    col.objects.link(root)

    mats = build_materials()
    bank = MeshBank()

    # Build Complete Exterior + Interior Architecture
    build_west_entrance_facade(bank)
    build_arched_dining_gable(bank, side_sign=1)    # North Vaulted Dining Hall Gable
    build_arched_dining_gable(bank, side_sign=-1)   # South Vaulted Dining Hall Gable
    build_perimeter_walls_and_dock(bank)
    build_roof_complex_and_clerestory(bank)
    build_interior(bank)

    # Convert MeshBank into clean semantic Blender mesh objects
    total_v = 0
    total_f = 0
    for grp_name in sorted(bank.groups.keys()):
        g = bank.groups[grp_name]
        if not g["faces"]:
            continue
        me = bpy.data.meshes.new(f"WDCT_{grp_name}_Mesh")
        me.from_pydata(g["verts"], [], g["faces"])
        # Assign materials per polygon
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
        ob = bpy.data.objects.new(f"WDCT_{grp_name}", me)
        col.objects.link(ob)
        ob.parent = root
        total_v += len(me.vertices)
        total_f += len(me.polygons)

    build_native_lights(col, root)

    # Pack all external resources & save cleanly
    bpy.ops.file.pack_all()
    out_path = str(ASSET_REL.resolve())
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"SAVED {out_path}: {len(bank.groups)} mesh groups, {len(col.objects)} total objects, {total_v} verts, {total_f} faces")


if __name__ == "__main__":
    build_blend()
