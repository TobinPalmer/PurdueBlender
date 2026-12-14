"""Second-Pass r03 Builder for Rank 123: Harvey W. Wiley Residence Hall (WILY).

Address: 500 N. Martin Jischke Drive, West Lafayette, IN 47906 (Built 1958)
GIS Feature: Purdue Campus GIS Layer 0, OBJECTID 290 (72 vertices, ABBR=WILY)
Manifest Contract:
  - Asset File: modular/buildings/wiley_hall.blend
  - Scene: Building_wiley_hall
  - Export Collection: Asset_wiley_hall
  - Root Empty: AssetRoot_wiley_hall at (0.0, 0.0, 0.0)
  - Coordinate Frame: local_coordinates = True, placement_origin_xy_m = [-447.58526611328125, 234.07037353515625]
  - Local Center of GIS Footprint: (-147.426, +0.030) so world = placement_origin + local matches GIS OBJECTID 290 to <3 cm!
  - Ground/Lower-Level Datum: Z_min = -1.150 m (authentic daylit half-basement matching baseline .blend & Street View!)

Run with:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_wiley_hall_second_pass.py < /dev/null
"""
import os
import math
import bpy
from mathutils import Vector

ASSET_ID = "wiley_hall"
OUTPUT_BLEND = "modular/buildings/wiley_hall.blend"
TEX_DIR = "audit/wiley_hall/second_pass/textures"
PLACEMENT_ORIGIN_XY = [-447.58526611328125, 234.07037353515625]

# Exact local center & principal angle from 72-vertex Purdue GIS OBJECTID 290
CX_L = -147.426
CY_L = 0.030
ANG_U = math.radians(-0.105)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -math.sin(ANG_U), math.cos(ANG_U)

# Exact GIS Footprint UV Coordinates (meters relative to CX_L, CY_L)
U_WW_OUT = -42.65
U_WW_IN = -30.48
U_CC_W = -18.33
U_CC_E = 18.85
U_EW_IN = 31.05
U_EW_OUT = 43.28

V_WS = -59.46
V_WN = 47.58
V_ES = -59.58
V_EN = 48.03
V_NW_N = 59.60
U_NW_OUT = -45.12

V_CC_S = -29.44
V_CC_N = 18.70
V_LKS_0, V_LKS_1 = -29.40, -23.54   # South Entry Links (SW & SE)
V_LKN_0, V_LKN_1 = 11.42, 18.66     # North Connecting Links (NW & NE)

# 6 Projecting Glazed Stairwell Entrance Towers (3 West + 3 East, exact 44.34 m pitch!)
STAIR_HW = 2.11
STAIR_PROJ = 0.94
V_ST_W = (-49.97, -5.63, 38.71)
V_ST_E = (-50.13, -5.78, 38.56)

# Wall Assembly (strictly two-leaf with 20 mm cavity -> ZERO SAT & ZERO raw brick indoors!)
WALL_T = 0.38
EXT_T = 0.28
PL_GAP = 0.02
INT_T = 0.08

# Calibrated Elevations (Exact Match to Indiana 2018 5-ft LiDAR NDHM + April 2026 Street View!)
Z_G_BOT = -1.15
Z_F0 = -1.00   # Daylit Lower Level / Ground Floor (Pot N' Derby, Laundry, Ground Rooms)
Z_C0 = 1.48
Z_F1 = 1.65    # Raised Main 1st Floor (6 exterior steps up from grade 0.00!)
Z_C1 = 4.28    # Residential Wing 1F Ceiling
Z_C1_CC = 5.20 # Grand Central Commons 1F Ceiling (3.55 m!)
Z_F2 = 4.44    # Residential Wing 2F Floor
Z_C2 = 7.06
Z_F3 = 7.22    # Residential Wing 3F Floor
Z_C3 = 9.86
Z_ROOF_WING = 10.12   # Exact LiDAR 10.12 m!
Z_ROOF_STAIR = 10.48  # Projecting limestone stairwell towers proud of parapet!
Z_ROOF_CC = 5.68      # Exact LiDAR 5.68 m!
Z_ROOF_NW = 5.53      # Exact LiDAR 5.53 m!
Z_ROOF_LK = 4.96      # Enclosed connecting links (strictly clear of 2F corridor wall sills!)
Z_ROOF_NBUMP = 4.14   # Exact LiDAR 4.14 m North service bumpout!

FLOOR_ZS_WING = (Z_F0, Z_F1, Z_F2, Z_F3)
# 4 Vertical Exterior Window Bands (Ground limestone tier + 3 Brick/Coral-Spandrel upper tiers!)
WIN_BANDS_WING = (
    (0.18, 1.38, False),  # Ground/Lower level limestone window (no coral spandrel)
    (2.50, 4.18, True),   # 1F window (coral enamel spandrel 1.72..2.46 below!)
    (5.28, 6.96, True),   # 2F window (coral enamel spandrel 4.50..5.24 below!)
    (8.06, 9.74, True),   # 3F window (coral enamel spandrel 7.28..8.02 below!)
)
STRINGCOURSE_ZS = (1.58, 4.36, 7.14)  # Narrow pale buff limestone floor bands!


def uvz(u, v, z):
    return (CX_L + u * UX + v * VX, CY_L + u * UY + v * VY, z)


# ---------------------------------------------------------------------------
# Mesh Accumulator w/ Shared-Vertex Smooth Ring Shading
# ---------------------------------------------------------------------------
class MeshBuf:
    def __init__(self, name, mat_name):
        self.name = name
        self.mat_name = mat_name
        self.verts = []
        self.faces = []
        self.uvs = []
        self.smooths = []

    def add_poly(self, pts_world, uvs=None, smooth=False):
        base = len(self.verts)
        self.verts.extend(pts_world)
        self.faces.append(tuple(range(base, base + len(pts_world))))
        self.uvs.append(uvs)
        self.smooths.append(smooth)

    def add_quad(self, p0, p1, p2, p3, uvs=None, smooth=False):
        self.add_poly([p0, p1, p2, p3], uvs=uvs, smooth=smooth)

    def add_smooth_ring_strip(self, ring0, ring1, closed=True, smooth=True):
        n = len(ring0)
        b0 = len(self.verts)
        self.verts.extend(ring0)
        b1 = len(self.verts)
        self.verts.extend(ring1)
        count = n if closed else n - 1
        for k in range(count):
            kn = (k + 1) % n
            self.faces.append((b0 + k, b0 + kn, b1 + kn, b1 + k))
            self.uvs.append(None)
            self.smooths.append(smooth)


class Builder:
    def __init__(self, coll, mats, root_obj):
        self.coll = coll
        self.mats = mats
        self.root_obj = root_obj
        self.bufs = {}
        self.closets = []

    def get(self, grp, mat):
        key = (grp, mat)
        if key not in self.bufs:
            self.bufs[key] = MeshBuf(f"WILY_{grp}_{mat.replace('WILY_', '')}", mat)
        return self.bufs[key]

    def box(self, grp, mat, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        b = self.get(grp, mat)
        p000 = uvz(u0, v0, z0); p100 = uvz(u1, v0, z0)
        p110 = uvz(u1, v1, z0); p010 = uvz(u0, v1, z0)
        p001 = uvz(u0, v0, z1); p101 = uvz(u1, v0, z1)
        p111 = uvz(u1, v1, z1); p011 = uvz(u0, v1, z1)
        b.add_quad(p000, p010, p110, p100)  # -Z
        b.add_quad(p001, p101, p111, p011)  # +Z
        b.add_quad(p000, p100, p101, p001)  # -V
        b.add_quad(p110, p010, p011, p111)  # +V
        b.add_quad(p010, p000, p001, p011)  # -U
        b.add_quad(p100, p110, p111, p101)  # +U

    def prism(self, grp, mat, uv_pts, z0, z1):
        if len(uv_pts) < 3 or z1 <= z0 + 1e-4:
            return
        area2 = sum(uv_pts[i][0] * uv_pts[(i + 1) % len(uv_pts)][1] -
                    uv_pts[(i + 1) % len(uv_pts)][0] * uv_pts[i][1]
                    for i in range(len(uv_pts)))
        pts = list(uv_pts) if area2 > 0 else list(reversed(uv_pts))
        b = self.get(grp, mat)
        bot = [uvz(u, v, z0) for u, v in pts]
        top = [uvz(u, v, z1) for u, v in pts]
        b.add_poly(list(reversed(bot)))
        b.add_poly(top)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            b.add_quad(bot[i], bot[j], top[j], top[i])

    def sloped_poly(self, grp, mat, pts_uvz, thick=0.14):
        if len(pts_uvz) < 3:
            return
        wpts = [Vector(uvz(*p)) for p in pts_uvz]
        nrm = (wpts[1] - wpts[0]).cross(wpts[2] - wpts[0])
        if nrm.length < 1e-6:
            return
        nrm.normalize()
        if nrm.z < 0:
            wpts.reverse()
            nrm = -nrm
        bpts = [p - nrm * thick for p in wpts]
        b = self.get(grp, mat)
        b.add_poly([tuple(p) for p in wpts])
        b.add_poly([tuple(p) for p in reversed(bpts)])
        n = len(wpts)
        for i in range(n):
            j = (i + 1) % n
            b.add_quad(tuple(bpts[i]), tuple(bpts[j]), tuple(wpts[j]), tuple(wpts[i]))

    def cyl(self, grp, mat, cu, cv, z0, z1, r, segs=18, smooth=True):
        if z1 <= z0 + 1e-4 or r <= 1e-4:
            return
        ring0 = [uvz(cu + r * math.cos(2.0 * math.pi * k / segs),
                     cv + r * math.sin(2.0 * math.pi * k / segs), z0) for k in range(segs)]
        ring1 = [uvz(cu + r * math.cos(2.0 * math.pi * k / segs),
                     cv + r * math.sin(2.0 * math.pi * k / segs), z1) for k in range(segs)]
        b = self.get(grp, mat)
        b.add_poly(list(reversed(ring0)), smooth=False)
        b.add_poly(ring1, smooth=False)
        b.add_smooth_ring_strip(ring0, ring1, closed=True, smooth=smooth)

    def rod(self, grp, mat, p0_uvz, p1_uvz, r0, r1, segs=10, smooth=True):
        a = Vector(uvz(*p0_uvz))
        c = Vector(uvz(*p1_uvz))
        d = c - a
        L = d.length
        if L < 1e-4:
            return
        axis = d / L
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))
        t1 = axis.cross(ref).normalized()
        t2 = axis.cross(t1).normalized()
        ring0, ring1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            cs, sn = math.cos(ang), math.sin(ang)
            vdir = t1 * cs + t2 * sn
            ring0.append(tuple(a + vdir * r0))
            ring1.append(tuple(c + vdir * r1))
        b = self.get(grp, mat)
        b.add_poly(list(reversed(ring0)), smooth=False)
        b.add_poly(ring1, smooth=False)
        b.add_smooth_ring_strip(ring0, ring1, closed=True, smooth=smooth)

    def uv_panel(self, grp, mat, p0, p1, p2, p3):
        b = self.get(grp, mat)
        b.add_quad(uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3),
                   uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    def ellipsoid(self, grp, mat, cu, cv, cz, ru, rv, rz, u_segs=14, v_rings=8, ruffle=0.06, seed=0):
        """True shared-vertex silky-smooth ruffled ellipsoid for lush boxwoods, ficus canopies & pillows (zero flat-plane SAT!)."""
        b = self.get(grp, mat)
        base_bot = len(b.verts)
        b.verts.append(uvz(cu, cv, cz - rz))
        ring_bases = []
        for ir in range(1, v_rings):
            phi = math.pi * ir / v_rings - 0.5 * math.pi
            cp, sp = math.cos(phi), math.sin(phi)
            rb = len(b.verts)
            ring_bases.append(rb)
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs
                ct, st = math.cos(th), math.sin(th)
                rf = 1.0 + ruffle * math.sin(3.0 * th + seed * 1.7 + 2.0 * phi) * math.cos(2.0 * phi + seed)
                b.verts.append(uvz(cu + ru * rf * cp * ct, cv + rv * rf * cp * st, cz + rz * rf * sp))
        base_top = len(b.verts)
        b.verts.append(uvz(cu, cv, cz + rz))
        for k in range(len(ring_bases) - 1):
            r0, r1 = ring_bases[k], ring_bases[k + 1]
            for iu in range(u_segs):
                iun = (iu + 1) % u_segs
                b.faces.append((r0 + iu, r0 + iun, r1 + iun, r1 + iu))
                b.uvs.append(None)
                b.smooths.append(True)
        r_first, r_last = ring_bases[0], ring_bases[-1]
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            b.faces.append((base_bot, r_first + iun, r_first + iu))
            b.uvs.append(None)
            b.smooths.append(True)
            b.faces.append((base_top, r_last + iu, r_last + iun))
            b.uvs.append(None)
            b.smooths.append(True)

    def commit_all(self):
        for (_, mat_name), buf in sorted(self.bufs.items()):
            if not buf.faces:
                continue
            me = bpy.data.meshes.new(buf.name + "_Mesh")
            me.from_pydata(buf.verts, [], buf.faces)
            if any(buf.smooths):
                for poly, sm in zip(me.polygons, buf.smooths):
                    poly.use_smooth = sm
            if any(u is not None for u in buf.uvs):
                uv_layer = me.uv_layers.new(name="UVMap")
                for poly, f_uv in zip(me.polygons, buf.uvs):
                    if f_uv is not None and len(f_uv) == len(poly.loop_indices):
                        for li, uv in zip(poly.loop_indices, f_uv):
                            uv_layer.data[li].uv = uv
            me.update()
            ob = bpy.data.objects.new(buf.name, me)
            if mat_name in self.mats:
                ob.data.materials.append(self.mats[mat_name])
            ob.parent = self.root_obj
            self.coll.objects.link(ob)


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials + Packed RGBA Textures
# ---------------------------------------------------------------------------
def make_pbr_mat(name, base_col, rough=0.65, metal=0.0, noise_scale=16.0, var=0.06, bump_str=0.04):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.62
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = tuple(max(0.0, c * (1.0 - var)) for c in base_col) + (1.0,)
    cr.color_ramp.elements[1].color = tuple(min(1.0, c * (1.0 + var)) for c in base_col) + (1.0,)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if bump_str > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.010
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_brick_mat(name):
    """Authentic 1958 Purdue deep warm russet red-brown running-bond brick (calibrated to April 2026 GSV!)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 2.75
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 0.58
    brk.inputs["Row Height"].default_value = 0.175
    brk.inputs["Color1"].default_value = (0.068, 0.014, 0.008, 1.0)
    brk.inputs["Color2"].default_value = (0.032, 0.007, 0.004, 1.0)
    brk.inputs["Mortar"].default_value = (0.095, 0.085, 0.072, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.55
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.78, 0.74, 0.70, 1.0)
    cr.color_ramp.elements[1].color = (1.12, 1.06, 1.00, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    bp.inputs["Distance"].default_value = 0.010
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_ashlar_limestone_mat(name):
    """Smooth lightly weathered pale buff Indiana limestone ashlar panels (Wiley 1958 base & NW link!)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.76
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 0.85
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Brick Width"].default_value = 1.20
    brk.inputs["Row Height"].default_value = 0.62
    brk.inputs["Color1"].default_value = (0.56, 0.52, 0.44, 1.0)
    brk.inputs["Color2"].default_value = (0.49, 0.45, 0.38, 1.0)
    brk.inputs["Mortar"].default_value = (0.34, 0.31, 0.26, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_tile_floor_mat(name, col1, col2, mortar_col, scale=2.0, row_h=0.5, brick_w=0.5, rough=0.30, offset=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = offset
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = brick_w
    brk.inputs["Row Height"].default_value = row_h
    brk.inputs["Color1"].default_value = col1 + (1.0,)
    brk.inputs["Color2"].default_value = col2 + (1.0,)
    brk.inputs["Mortar"].default_value = mortar_col + (1.0,)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.07
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_subway_wall_mat(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 5.0
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = 0.85
    brk.inputs["Row Height"].default_value = 0.36
    brk.inputs["Color1"].default_value = (0.83, 0.87, 0.84, 1.0)  # Subtle classic 1958 pale celadon-white glazed ceramic tile!
    brk.inputs["Color2"].default_value = (0.78, 0.83, 0.80, 1.0)
    brk.inputs["Mortar"].default_value = (0.50, 0.52, 0.50, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_glass_mat(name):
    """Thin-sheet non-TIR architectural clear glazing: subtle sky sheen + 100% shadow pass-through & zero black TIR mirrors."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.76, 0.83, 0.88, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mix_vis.inputs["Fac"].default_value = 0.14
    nt.links.new(trans.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_vis.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_emissive_mat(name, col, strength=5.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col + (1.0,)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_packed_image_mat(name, img_filename, rough=0.45):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    path = os.path.abspath(os.path.join(TEX_DIR, img_filename))
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials():
    return {
        "WILY_Shade": make_emissive_mat("WILY_Shade", (1,.78,.49),strength=3),
        "WILY_Drape": make_pbr_mat("WILY_Drape", (.54,.398,.269), rough=.96, noise_scale=90, var=.13),
        "WILY_Acoustic": make_pbr_mat("WILY_Acoustic", (.58,.535,.47), rough=.93, noise_scale=125, var=.08),
        "WILY_Woven": make_tile_floor_mat("WILY_Woven", (.112,.071,.046), (.167,.107,.062), (.23,.17,.104), scale=2.1, row_h=.32, brick_w=.32, rough=.95, offset=.5),
        # Iconic 1958 Wiley Hall Exterior Palette (Brick + Coral-Salmon Porcelain Enamel + Buff Limestone + Anodized Aluminum!)
        "WILY_Brick": make_brick_mat("WILY_Brick"),
        "WILY_Limestone": make_ashlar_limestone_mat("WILY_Limestone"),
        "WILY_LimestoneTrim": make_pbr_mat("WILY_LimestoneTrim", (0.58, 0.54, 0.46), rough=0.74, noise_scale=10.0, var=0.05, bump_str=0.05),
        "WILY_CoralSpandrel": make_pbr_mat("WILY_CoralSpandrel", (0.26, 0.042, 0.032), rough=0.28, metal=0.10, noise_scale=18.0, var=0.04, bump_str=0.01),
        "WILY_Aluminum": make_pbr_mat("WILY_Aluminum", (0.64, 0.66, 0.68), rough=0.32, metal=0.82, noise_scale=22.0, var=0.04, bump_str=0.01),
        "WILY_WhiteDoor": make_pbr_mat("WILY_WhiteDoor", (0.86, 0.87, 0.86), rough=0.36, metal=0.15, noise_scale=18.0, var=0.02, bump_str=0.01),
        "WILY_DarkBronze": make_pbr_mat("WILY_DarkBronze", (0.055, 0.052, 0.050), rough=0.38, metal=0.65, noise_scale=20.0, var=0.04, bump_str=0.02),
        "WILY_RoofMembrane": make_pbr_mat("WILY_RoofMembrane", (0.54, 0.55, 0.54), rough=0.88, noise_scale=5.0, var=0.08, bump_str=0.05),
        "WILY_Concrete": make_pbr_mat("WILY_Concrete", (0.48, 0.47, 0.44), rough=0.88, noise_scale=12.0, var=0.07, bump_str=0.05),
        "WILY_GalvSteel": make_pbr_mat("WILY_GalvSteel", (0.52, 0.54, 0.56), rough=0.36, metal=0.82, noise_scale=16.0, var=0.05, bump_str=0.02),
        "WILY_Glass": make_glass_mat("WILY_Glass"),
        # Interior Architectural Surfaces
        "WILY_Plaster": make_pbr_mat("WILY_Plaster", (0.84, 0.81, 0.75), rough=0.82, noise_scale=16.0, var=0.03, bump_str=0.015),
        "WILY_CeilingWhite": make_pbr_mat("WILY_CeilingWhite", (0.89, 0.88, 0.85), rough=0.86, noise_scale=14.0, var=0.02, bump_str=0.01),
        "WILY_Terrazzo": make_tile_floor_mat("WILY_Terrazzo", (0.72, 0.69, 0.63), (0.66, 0.63, 0.57), (0.48, 0.44, 0.36), scale=0.95, row_h=1.0, brick_w=1.0, rough=0.22),
        "WILY_CorridorTile": make_tile_floor_mat("WILY_CorridorTile", (0.62, 0.60, 0.56), (0.57, 0.55, 0.51), (0.42, 0.40, 0.38), scale=1.6, row_h=1.0, brick_w=1.0, rough=0.28),
        "WILY_DormFloor": make_tile_floor_mat("WILY_DormFloor", (0.58, 0.54, 0.48), (0.52, 0.48, 0.42), (0.40, 0.37, 0.33), scale=2.2, row_h=1.0, brick_w=1.0, rough=0.36),
        "WILY_MapleFloor": make_tile_floor_mat("WILY_MapleFloor", (0.42, 0.27, 0.13), (0.35, 0.21, 0.095), (0.20, 0.12, 0.055), scale=2.4, row_h=0.14, brick_w=1.2, rough=0.34, offset=0.45),
        "WILY_RestroomTile": make_tile_floor_mat("WILY_RestroomTile", (0.78, 0.79, 0.78), (0.72, 0.74, 0.73), (0.50, 0.52, 0.51), scale=2.6, row_h=1.0, brick_w=1.0, rough=0.24),
        "WILY_SubwayTile": make_subway_wall_mat("WILY_SubwayTile"),
        "WILY_CarpetSlate": make_pbr_mat("WILY_CarpetSlate", (0.16, 0.18, 0.21), rough=0.92, noise_scale=42.0, var=0.08, bump_str=0.05),
        "WILY_RugTeal": make_pbr_mat("WILY_RugTeal", (0.10, 0.26, 0.28), rough=0.90, noise_scale=38.0, var=0.10, bump_str=0.05),
        "WILY_RugGold": make_pbr_mat("WILY_RugGold", (0.48, 0.36, 0.14), rough=0.90, noise_scale=38.0, var=0.10, bump_str=0.05),
        # Woods, Furnishings, Metals & Fabrics
        "WILY_Oak": make_pbr_mat("WILY_Oak", (0.36, 0.22, 0.10), rough=0.44, noise_scale=22.0, var=0.08, bump_str=0.025),
        "WILY_Walnut": make_pbr_mat("WILY_Walnut", (0.20, 0.11, 0.058), rough=0.42, noise_scale=20.0, var=0.08, bump_str=0.025),
        "WILY_DarkWood": make_pbr_mat("WILY_DarkWood", (0.13, 0.075, 0.042), rough=0.40, noise_scale=22.0, var=0.06, bump_str=0.02),
        "WILY_Stainless": make_pbr_mat("WILY_Stainless", (0.72, 0.74, 0.76), rough=0.22, metal=0.90, noise_scale=24.0, var=0.03, bump_str=0.01),
        "WILY_Brass": make_pbr_mat("WILY_Brass", (0.72, 0.54, 0.22), rough=0.28, metal=0.88, noise_scale=22.0, var=0.04, bump_str=0.015),
        "WILY_Charcoal": make_pbr_mat("WILY_Charcoal", (0.09, 0.10, 0.11), rough=0.48, metal=0.40, noise_scale=18.0, var=0.04, bump_str=0.01),
        "WILY_Granite": make_pbr_mat("WILY_Granite", (0.30, 0.31, 0.32), rough=0.24, noise_scale=36.0, var=0.14, bump_str=0.015),
        "WILY_Porcelain": make_pbr_mat("WILY_Porcelain", (0.90, 0.91, 0.90), rough=0.14, noise_scale=12.0, var=0.015, bump_str=0.005),
        "WILY_Mirror": make_pbr_mat("WILY_Mirror", (0.88, 0.90, 0.92), rough=0.03, metal=0.96, noise_scale=10.0, var=0.01, bump_str=0.0),
        "WILY_StallSlate": make_pbr_mat("WILY_StallSlate", (0.28, 0.31, 0.34), rough=0.45, noise_scale=14.0, var=0.04, bump_str=0.01),
        "WILY_Whiteboard": make_pbr_mat("WILY_Whiteboard", (0.90, 0.91, 0.92), rough=0.18, noise_scale=12.0, var=0.01, bump_str=0.0),
        "WILY_UphTeal": make_pbr_mat("WILY_UphTeal", (0.09, 0.25, 0.27), rough=0.84, noise_scale=34.0, var=0.08, bump_str=0.04),
        "WILY_UphGold": make_pbr_mat("WILY_UphGold", (0.56, 0.42, 0.16), rough=0.84, noise_scale=34.0, var=0.08, bump_str=0.04),
        "WILY_UphRust": make_pbr_mat("WILY_UphRust", (0.42, 0.14, 0.08), rough=0.84, noise_scale=34.0, var=0.08, bump_str=0.04),
        "WILY_UphNavy": make_pbr_mat("WILY_UphNavy", (0.08, 0.14, 0.26), rough=0.84, noise_scale=34.0, var=0.08, bump_str=0.04),
        "WILY_PoolFelt": make_pbr_mat("WILY_PoolFelt", (0.06, 0.28, 0.14), rough=0.86, noise_scale=44.0, var=0.06, bump_str=0.03),
        "WILY_PingPongBlue": make_pbr_mat("WILY_PingPongBlue", (0.08, 0.22, 0.42), rough=0.38, noise_scale=18.0, var=0.03, bump_str=0.01),
        "WILY_Pillow": make_pbr_mat("WILY_Pillow", (0.88, 0.87, 0.84), rough=0.88, noise_scale=28.0, var=0.03, bump_str=0.02),
        "WILY_Foliage": make_pbr_mat("WILY_Foliage", (0.028, 0.088, 0.024), rough=0.64, noise_scale=48.0, var=0.26, bump_str=0.18),
        "WILY_FoliageLight": make_pbr_mat("WILY_FoliageLight", (0.048, 0.135, 0.035), rough=0.62, noise_scale=48.0, var=0.24, bump_str=0.18),
        "WILY_ShrubBoxwood": make_pbr_mat("WILY_ShrubBoxwood", (0.020, 0.064, 0.018), rough=0.72, noise_scale=58.0, var=0.28, bump_str=0.24),
        "WILY_Mulch": make_pbr_mat("WILY_Mulch", (0.065, 0.042, 0.025), rough=0.96, noise_scale=48.0, var=0.18, bump_str=0.11),
        "WILY_KraftBox": make_pbr_mat("WILY_KraftBox", (0.42, 0.30, 0.16), rough=0.86, noise_scale=28.0, var=0.10, bump_str=0.03),
        "WILY_HVACBlue": make_pbr_mat("WILY_HVACBlue", (0.10, 0.24, 0.38), rough=0.40, metal=0.45, noise_scale=16.0, var=0.05, bump_str=0.02),
        "WILY_TerracottaPot": make_pbr_mat("WILY_TerracottaPot", (0.38, 0.14, 0.075), rough=0.76, noise_scale=20.0, var=0.08, bump_str=0.04),
        "WILY_Soil": make_pbr_mat("WILY_Soil", (0.12, 0.085, 0.055), rough=0.95, noise_scale=42.0, var=0.16, bump_str=0.09),
        "WILY_MonitorScreen": make_pbr_mat("WILY_MonitorScreen", (0.04, 0.05, 0.07), rough=0.12, noise_scale=8.0, var=0.02, bump_str=0.0),
        "WILY_BookBlue": make_pbr_mat("WILY_BookBlue", (0.12, 0.20, 0.32), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookBurgundy": make_pbr_mat("WILY_BookBurgundy", (0.32, 0.09, 0.10), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookOlive": make_pbr_mat("WILY_BookOlive", (0.16, 0.24, 0.14), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookTan": make_pbr_mat("WILY_BookTan", (0.46, 0.37, 0.24), rough=0.76, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_LampShadeGreen": make_emissive_mat("WILY_LampShadeGreen", (0.28, 0.65, 0.38), strength=2.4),
        "WILY_WarmGlow": make_emissive_mat("WILY_WarmGlow", (1.0, 0.93, 0.80), strength=11.0),
        "WILY_CoolGlow": make_emissive_mat("WILY_CoolGlow", (0.96, 0.98, 1.0), strength=20.0),
        "WILY_ExitGlow": make_emissive_mat("WILY_ExitGlow", (0.14, 0.92, 0.34), strength=7.5),
        "WILY_FireGlow": make_emissive_mat("WILY_FireGlow", (1.0, 0.42, 0.08), strength=9.0),
        # 6 Self-Contained Packed RGBA Graphics
        "WILY_WelcomeTransom": make_packed_image_mat("WILY_WelcomeTransom", "wiley_welcome_transom.png", rough=0.22),
        "WILY_LobbySign": make_packed_image_mat("WILY_LobbySign", "wiley_lobby_sign.png", rough=0.38),
        "WILY_Directory": make_packed_image_mat("WILY_Directory", "wiley_directory.png", rough=0.35),
        "WILY_PotNDerbySign": make_packed_image_mat("WILY_PotNDerbySign", "wiley_pot_n_derby_sign.png", rough=0.45),
        "WILY_PurdueArt": make_packed_image_mat("WILY_PurdueArt", "wiley_purdue_art.png", rough=0.48),
        "WILY_BulletinBoard": make_packed_image_mat("WILY_BulletinBoard", "wiley_bulletin_board.png", rough=0.72),
    }


# ---------------------------------------------------------------------------
# Exterior Punched Wall, Coral-Spandrel Awning Window & Glazed Stairwell Tower Helpers
# ---------------------------------------------------------------------------
def add_punched_ext_wall(B, axis, outer_c, s0, s1, z0, z1, normal_sign, ops,
                         ext_mat="WILY_Brick", base_mat="WILY_Limestone", base_z=1.58,
                         int_mat="WILY_Plaster", floor_bands=None, pl_lo=0.02, pl_hi=0.02,
                         baseboard=True):
    """Punched two-leaf exterior wall: Limestone ground tier (Z<=base_z) + Brick upper tiers + 20mm cavity + interior plaster + baseboard!"""
    if s1 <= s0 + 0.02 or z1 <= z0 + 0.02:
        return
    c0, c1 = (outer_c, outer_c + EXT_T) if normal_sign < 0 else (outer_c - EXT_T, outer_c)
    p0, p1 = (outer_c + EXT_T + PL_GAP, outer_c + WALL_T) if normal_sign < 0 else (outer_c - WALL_T, outer_c - EXT_T - PL_GAP)
    bb0, bb1 = (p1 + 0.008, p1 + 0.016) if normal_sign < 0 else (p0 - 0.016, p0 - 0.008)
    if floor_bands is None:
        floor_bands = ((Z_F0 + 0.012, Z_C0 - 0.010), (Z_F1 + 0.012, Z_C1 - 0.010),
                       (Z_F2 + 0.012, Z_C2 - 0.010), (Z_F3 + 0.012, Z_C3 - 0.010))

    def emit(grp, mt, sa, sb, za, zb, ca, cb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        if axis == "U":
            B.box(grp, mt, sa, sb, ca, cb, za, zb)
        else:
            B.box(grp, mt, ca, cb, sa, sb, za, zb)

    def emit_rect(sa, sb, za, zb):
        # Split exterior material cleanly at base_z (Limestone base below, Brick above; 12mm gap for limestone stringcourse!)
        if base_mat and base_mat != ext_mat and za < base_z < zb:
            emit("ExtWall", base_mat, sa, sb, za, base_z - 0.004, c0, c1)
            emit("ExtWall", ext_mat, sa, sb, base_z + 0.004, zb, c0, c1)
        else:
            mt_use = base_mat if (base_mat and zb <= base_z + 0.01) else ext_mat
            emit("ExtWall", mt_use, sa, sb, za, zb, c0, c1)
        if int_mat:
            psa = max(s0 + pl_lo, sa)
            psb = min(s1 - pl_hi, sb)
            for fz0, fz1 in floor_bands:
                pza = max(za, fz0)
                pzb = min(zb, fz1)
                if pzb - pza > 0.02 and psb - psa > 0.02:
                    emit("IntWall", int_mat, psa, psb, pza, pzb, p0, p1)
                    if baseboard and pza <= fz0 + 0.02 and pzb >= fz0 + 0.11 and (psb - psa) > 0.10:
                        emit("IntTrim", "WILY_DarkWood", psa + 0.03, psb - 0.03, fz0 + 0.008, fz0 + 0.105, bb0, bb1)

    extra_z = [base_z] if (base_mat and base_mat != ext_mat and z0 < base_z < z1) else []
    zs = sorted(set([z0, z1] + extra_z + [v for op in ops for v in (op[2], op[3]) if z0 < v < z1]))
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        zm = 0.5 * (za + zb)
        cuts = sorted((max(s0, op[0]), min(s1, op[1])) for op in ops if op[2] < zm < op[3] and op[1] > s0 and op[0] < s1)
        cur = s0
        for ca_s, cb_s in cuts:
            if ca_s > cur + 0.008:
                emit_rect(cur, ca_s, za, zb)
            cur = max(cur, cb_s)
        if s1 > cur + 0.008:
            emit_rect(cur, s1, za, zb)


def add_wiley_window(B, axis, outer_c, normal_sign, sa, sb, za, zb, ops_list, coral_z=None, louvers=3):
    """Authentic 1958 Wiley Hall silver-aluminum multi-louver awning window w/ vibrant coral-salmon enamel spandrel below & 4-sided white plaster reveal."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.12 if normal_sign < 0 else outer_c - 0.12
    r0, r1 = (outer_c + 0.185, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.185)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    # Coral-salmon porcelain enamel spandrel panel directly beneath window (strictly >=10mm proud of brick outer face!)
    if coral_z is not None:
        cza, czb = coral_z
        sp0, sp1 = (outer_c - 0.028, outer_c - 0.012) if normal_sign < 0 else (outer_c + 0.012, outer_c + 0.028)
        bx("ExtTrim", "WILY_CoralSpandrel", sa + 0.012, sb - 0.012, sp0, sp1, cza, czb)
        # Thin silver aluminum sill trim between coral spandrel & glass
        al0, al1 = (outer_c - 0.038, outer_c - 0.012) if normal_sign < 0 else (outer_c + 0.012, outer_c + 0.038)
        bx("ExtTrim", "WILY_Aluminum", sa, sb, al0, al1, czb + 0.008, za - 0.008)

    # Silver anodized aluminum perimeter frame (strictly 10mm clear of masonry opening!)
    ft = 0.048
    bx("ExtTrim", "WILY_Aluminum", sa + 0.010, sa + 0.010 + ft, c_fr - 0.044, c_fr + 0.044, za + 0.010, zb - 0.010)
    bx("ExtTrim", "WILY_Aluminum", sb - 0.010 - ft, sb - 0.010, c_fr - 0.044, c_fr + 0.044, za + 0.010, zb - 0.010)
    bx("ExtTrim", "WILY_Aluminum", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.044, c_fr + 0.044, za + 0.010, za + 0.010 + ft)
    bx("ExtTrim", "WILY_Aluminum", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.044, c_fr + 0.044, zb - 0.010 - ft, zb - 0.010)

    # Horizontal mid-century awning muntin bars + crystal-clear glass panes!
    g_za, g_zb = za + 0.016 + ft, zb - 0.016 - ft
    g_sa, g_sb = sa + 0.016 + ft, sb - 0.016 - ft
    n_p = max(2, louvers)
    bar_h = .042 if outer_c == U_NW_OUT else .032
    # Projecting awning lips and sill flashing cast narrow shadow lines.
    def lip(height, depth):
        ca,cb = sorted((c_fr + normal_sign*.052, c_fr + normal_sign*depth))
        bx("ExtTrim","WILY_Aluminum",g_sa,g_sb,ca,cb,height-.011,height+.011)
    lip(za+.035,.159)
    step = (g_zb - g_za) / n_p
    for k in range(n_p):
        pa = g_za + k * step + (0.5 * bar_h + 0.008 if k > 0 else 0.0)
        pb = g_za + (k + 1) * step - (0.5 * bar_h + 0.008 if k < n_p - 1 else 0.0)
        bx("ExtGlass", "WILY_Glass", g_sa, g_sb, c_fr - 0.002, c_fr + 0.002, pa, pb)
        if k < n_p - 1:
            zm = g_za + (k + 1) * step
            lip(zm,.096)
            bx("ExtTrim", "WILY_Aluminum", g_sa, g_sb, c_fr - 0.024, c_fr + 0.024, zm - 0.5 * bar_h, zm + 0.5 * bar_h)

    # Finished 4-sided interior white plaster window reveal liner (ZERO raw brick indoors!)
    bx("IntWall", "WILY_Plaster", sa + 0.008, sb - 0.008, r0, r1, za + 0.008, za + 0.026)
    bx("IntWall", "WILY_Plaster", sa + 0.008, sb - 0.008, r0, r1, zb - 0.026, zb - 0.008)
    bx("IntWall", "WILY_Plaster", sa + 0.008, sa + 0.026, r0, r1, za + 0.032, zb - 0.032)
    bx("IntWall", "WILY_Plaster", sb - 0.026, sb - 0.008, r0, r1, za + 0.032, zb - 0.032)


def add_stringcourses(B, axis, outer_c, normal_sign, s0, s1, gaps=(), top_z=Z_ROOF_WING, cop_inset=0.0):
    """Continuous narrow pale Indiana limestone horizontal floor stringcourses (1.58, 4.36, 7.14 m) & roof parapet coping!"""
    sc0, sc1 = (outer_c - 0.052, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.052)
    cp0, cp1 = (outer_c - 0.068, outer_c + EXT_T + 0.02) if normal_sign < 0 else (outer_c - EXT_T - 0.02, outer_c + 0.068)

    def bx(grp, mt, xa, xb, ca, cb, za, zb):
        if xb <= xa + 0.02:
            return
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, za, zb)
        else:
            B.box(grp, mt, ca, cb, xa, xb, za, zb)

    segs = []
    cur = s0
    for ga, gb in sorted(gaps):
        if ga > cur + 0.04:
            segs.append((cur, min(s1, ga)))
        cur = max(cur, gb)
    if s1 > cur + 0.04:
        segs.append((cur, s1))

    for xa, xb in segs:
        for sz in STRINGCOURSE_ZS:
            if sz < top_z - 0.4:
                bx("ExtTrim", "WILY_LimestoneTrim", xa, xb, sc0, sc1, sz - 0.055, sz + 0.055)
        bx("ExtTrim", "WILY_LimestoneTrim", xa + cop_inset, xb - cop_inset, cp0, cp1, top_z - 0.11, top_z + 0.02)


def add_stairwell_tower_ext_and_stairs(B, outer_c, normal_sign, vc, ops_wall, inner_corridor_u):
    """Iconic 1958 projecting pale-limestone 3-bay full-height glazed stairwell entrance tower + complete 4-level switchback stairs inside!
    normal_sign = -1 for West Wing towers, +1 for East Wing towers.
    """
    va, vb = vc - STAIR_HW, vc + STAIR_HW
    # Punch full-height opening through main exterior wall cleanly between stairwell piers!
    ops_wall.append((va + 0.44, vb - 0.44, Z_F0 + 0.02, Z_ROOF_WING - 0.16))

    # Projecting pale buff Indiana limestone frame piers + top lintel (proud by STAIR_PROJ = 0.94 m, rising to Z_ROOF_STAIR = 10.48 m!)
    p_out = outer_c - STAIR_PROJ if normal_sign < 0 else outer_c + STAIR_PROJ
    u_a, u_b = (p_out, outer_c - 0.012) if normal_sign < 0 else (outer_c + 0.012, p_out)
    pier_w = 0.46
    B.box("ExtTrim", "WILY_Limestone", u_a, u_b, va, va + pier_w, Z_G_BOT, Z_ROOF_STAIR - 0.02)
    B.box("ExtTrim", "WILY_Limestone", u_a, u_b, vb - pier_w, vb, Z_G_BOT, Z_ROOF_STAIR - 0.02)
    # Limestone header & parapet cap spanning cleanly between piers (strictly >=8mm clear of side piers!)
    B.box("ExtTrim", "WILY_Limestone", u_a, u_b, va + pier_w + 0.010, vb - pier_w - 0.010, Z_ROOF_WING - 0.14, Z_ROOF_STAIR - 0.02)
    B.box("ExtTrim", "WILY_LimestoneTrim", u_a - 0.02, u_b + 0.02, va - 0.02, vb + 0.02, Z_ROOF_STAIR - 0.012, Z_ROOF_STAIR + 0.08)
    # Interior sealed white plaster tower ceiling & side wall liners (extending across EXT_T masonry jamb -> ZERO raw brick indoors!)
    c_in0, c_in1 = (u_a + 0.18, outer_c + WALL_T) if normal_sign < 0 else (outer_c - WALL_T, u_b - 0.18)
    B.box("IntCeil", "WILY_CeilingWhite", c_in0, c_in1, va + pier_w + 0.01, vb - pier_w - 0.01, Z_C3, Z_C3 + 0.04)
    pl_u0, pl_u1 = (u_a + 0.18, outer_c + WALL_T - 0.010) if normal_sign < 0 else (outer_c - WALL_T + 0.010, u_b - 0.18)
    B.box("IntWall", "WILY_Plaster", pl_u0, pl_u1, va + pier_w + 0.012, va + pier_w + 0.048, Z_F0 + 0.012, Z_C3 - 0.010)
    B.box("IntWall", "WILY_Plaster", pl_u0, pl_u1, vb - pier_w - 0.048, vb - pier_w - 0.012, Z_F0 + 0.012, Z_C3 - 0.010)

    # 3-Bay Full-Height Silver-Aluminum Curtain Wall + White/Silver Glazed Double Entry Doors at Z = 1.65 m!
    cw_u = p_out + 0.12 if normal_sign < 0 else p_out - 0.12
    ga, gb = va + pier_w + 0.02, vb - pier_w - 0.02
    g_w = gb - ga
    m1, m2 = ga + g_w / 3.0, ga + 2.0 * g_w / 3.0
    # Lower limestone threshold wall below 1F doors (Z = 0.00..1.64 m)
    B.box("ExtTrim", "WILY_Limestone", cw_u - 0.06, cw_u + 0.06, ga, gb, 0.00, Z_F1 - 0.01)
    # 4 vertical aluminum mullions (outer jambs + 2 interior mullions)
    for mv in (ga + 0.03, m1, m2, gb - 0.03):
        B.box("ExtTrim", "WILY_Aluminum", cw_u - 0.045, cw_u + 0.045, mv - 0.032, mv + 0.032, Z_F1, Z_ROOF_WING - 0.16)
    # Horizontal aluminum transoms at every floor & mid-height!
    transom_zs = (Z_F1 + 0.03, Z_F1 + 2.22, Z_F2 - 0.04, Z_F2 + 1.38, Z_F3 - 0.04, Z_F3 + 1.38, Z_ROOF_WING - 0.19)
    for tz in transom_zs:
        for ba, bb in ((ga + 0.066, m1 - 0.036), (m1 + 0.036, m2 - 0.036), (m2 + 0.036, gb - 0.066)):
            B.box("ExtTrim", "WILY_Aluminum", cw_u - 0.042, cw_u + 0.042, ba, bb, tz - 0.028, tz + 0.028)
    # Center bay white/silver glazed double entry doors (Z = 1.68..3.84 m) w/ stainless push bars!
    for la, lb in ((m1 + 0.044, vc - 0.012), (vc + 0.012, m2 - 0.044)):
        B.box("ExtTrim", "WILY_WhiteDoor", cw_u - 0.026, cw_u + 0.026, la, lb, Z_F1 + 0.068, Z_F1 + 0.56)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_u - 0.026, cw_u + 0.026, la, lb, Z_F1 + 2.04, Z_F1 + 2.18)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_u - 0.026, cw_u + 0.026, la, la + 0.085, Z_F1 + 0.568, Z_F1 + 2.032)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_u - 0.026, cw_u + 0.026, lb - 0.085, lb, Z_F1 + 0.568, Z_F1 + 2.032)
        B.box("ExtGlass", "WILY_Glass", cw_u - 0.002, cw_u + 0.002, la + 0.092, lb - 0.092, Z_F1 + 0.576, Z_F1 + 2.024)
        p_bar_u = cw_u - 0.048 if normal_sign < 0 else cw_u + 0.048
        B.rod("ExtTrim", "WILY_Stainless", (p_bar_u, la + 0.12, Z_F1 + 1.02), (p_bar_u, lb - 0.12, Z_F1 + 1.02), 0.012, 0.012, segs=10)
    # Full crystal-clear glass across all side bays & upper curtain wall tiers!
    for k in range(len(transom_zs) - 1):
        za_g, zb_g = transom_zs[k] + 0.036, transom_zs[k + 1] - 0.036
        for idx_b, (ba, bb) in enumerate(((ga + 0.068, m1 - 0.038), (m1 + 0.038, m2 - 0.038), (m2 + 0.038, gb - 0.068))):
            if k == 0 and idx_b == 1:
                continue  # occupied by double entry doors!
            B.box("ExtGlass", "WILY_Glass", cw_u - 0.002, cw_u + 0.002, ba, bb, za_g, zb_g)

    # Wide Exterior Concrete Entry Steps (6 steps from grade 0.00 up to 1F landing Z = 1.62 m) + Tubular Stainless Handrails!
    st_w_a, st_w_b = va + 0.25, vb - 0.25
    n_ext_st = 6
    step_d = 0.30
    land_d = 0.72
    if normal_sign < 0:
        B.box("ExtTrim", "WILY_Concrete", p_out - land_d, p_out - 0.012, st_w_a, st_w_b, 0.00, Z_F1 - 0.03)
        for sk in range(n_ext_st):
            su1 = p_out - land_d - sk * step_d - 0.008
            su0 = su1 - step_d + 0.008
            B.box("ExtTrim", "WILY_Concrete", su0, su1, st_w_a, st_w_b, 0.00, (Z_F1 - 0.03) * (n_ext_st - sk) / (n_ext_st + 1))
        ru_top, ru_bot = p_out - land_d + 0.12, p_out - land_d - n_ext_st * step_d + 0.12
    else:
        B.box("ExtTrim", "WILY_Concrete", p_out + 0.012, p_out + land_d, st_w_a, st_w_b, 0.00, Z_F1 - 0.03)
        for sk in range(n_ext_st):
            su0 = p_out + land_d + sk * step_d + 0.008
            su1 = su0 + step_d - 0.008
            B.box("ExtTrim", "WILY_Concrete", su0, su1, st_w_a, st_w_b, 0.00, (Z_F1 - 0.03) * (n_ext_st - sk) / (n_ext_st + 1))
        ru_top, ru_bot = p_out + land_d - 0.12, p_out + land_d + n_ext_st * step_d - 0.12
    for rv in (st_w_a + 0.10, st_w_b - 0.10):
        entrance_rails(B,ru_top,ru_bot,rv)
        B.rod("ExtTrim", "WILY_Stainless", (ru_top, rv, Z_F1 + 0.88), (ru_bot, rv, 0.92), 0.020, 0.020, segs=10)
        B.cyl("ExtTrim", "WILY_Stainless", ru_top, rv, Z_F1 - 0.02, Z_F1 + 0.88, 0.018, segs=10)
        B.cyl("ExtTrim", "WILY_Stainless", ru_bot, rv, 0.008, 0.92, 0.018, segs=10)

    # Complete Walkable 4-Level Switchback Terrazzo Staircase inside the Tower (Ground -> 1F -> 2F -> 3F)!
    dir_u = -normal_sign  # +1 for West towers (corridor to East), -1 for East towers (corridor to West)
    u_ext_in = p_out + 0.22 if normal_sign < 0 else p_out - 0.22
    u_a_s, u_b_s = min(u_ext_in, inner_corridor_u), max(u_ext_in, inner_corridor_u)
    sv0, sv1 = va + pier_w + 0.06, vb - pier_w - 0.06
    svm = 0.5 * (sv0 + sv1)
    if dir_u > 0:
        u_land0, u_land1 = u_a_s + 0.04, u_a_s + 1.38
        u_flt0, u_flt1 = u_land1 + 0.02, u_b_s - 0.08
    else:
        u_land0, u_land1 = u_b_s - 1.38, u_b_s - 0.04
        u_flt0, u_flt1 = u_a_s + 0.08, u_land0 - 0.02

    # 1F entrance landing slab connecting exterior doors smoothly into staircase!
    B.box("IntStair", "WILY_Terrazzo", u_land0, u_land1, sv0 + 0.06, sv1 - 0.06, Z_F1 - 0.16, Z_F1)

    for fl in range(len(FLOOR_ZS_WING) - 1):
        za, zb = FLOOR_ZS_WING[fl], FLOOR_ZS_WING[fl + 1]
        zm = 0.5 * (za + zb)
        # Solid terrazzo mid-landing against glazed tower facade (for fl >= 1; fl==0 connects lower level to 1F!)
        if fl >= 1:
            B.box("IntStair", "WILY_Terrazzo", u_land0, u_land1, sv0 + 0.06, sv1 - 0.06, zm - 0.16, zm)
        for flt_idx, (fv0, fv1, z_lo, z_hi, go_to_win) in enumerate([
            (sv0 + 0.08, svm - 0.10, za, zm, True),
            (svm + 0.10, sv1 - 0.08, zm, zb, False),
        ]):
            n_st = 8
            u_start = (u_flt1 if dir_u > 0 else u_flt0) if go_to_win else (u_flt0 if dir_u > 0 else u_flt1)
            u_end = (u_flt0 if dir_u > 0 else u_flt1) if go_to_win else (u_flt1 if dir_u > 0 else u_flt0)
            du = (u_end - u_start) / n_st
            dz = (z_hi - z_lo) / n_st
            # Smooth monolithic sloped white plaster stair waist soffit (ZERO sawtooth & Z_min >= Z_G_BOT!)
            B.sloped_poly("IntStair", "WILY_Plaster", [
                (u_start, fv0 + 0.01, max(Z_G_BOT + 0.15, z_lo - 0.01)),
                (u_start, fv1 - 0.01, max(Z_G_BOT + 0.15, z_lo - 0.01)),
                (u_end, fv1 - 0.01, z_hi - 0.09),
                (u_end, fv0 + 0.01, z_hi - 0.09),
            ], thick=0.14)
            for k in range(n_st):
                ua_t = min(u_start + k * du, u_start + (k + 1) * du)
                ub_t = max(u_start + k * du, u_start + (k + 1) * du)
                B.box("IntStair", "WILY_Terrazzo", ua_t, ub_t, fv0, fv1, z_lo + k * dz + 0.008, z_lo + (k + 1) * dz)
            rv = fv1 - 0.04 if flt_idx == 0 else fv0 + 0.04
            B.rod("IntStair", "WILY_Stainless", (u_start, rv, z_lo + 0.92), (u_end, rv, z_hi + 0.92), 0.024, 0.024, segs=10)
            for k in range(n_st + 1):
                frac = k / n_st
                bu = u_start + frac * (u_end - u_start)
                bz = z_lo + frac * (z_hi - z_lo)
                B.cyl("IntStair", "WILY_Charcoal", bu, rv, bz + 0.08, bz + 0.91, 0.012, segs=8)
    # Code-compliant top-landing safety guardrails on 2F & 3F corridor edges (strictly clear of corridor partition wall!)
    u_guard = inner_corridor_u - (0.04 if dir_u > 0 else -0.04)
    for zl in (Z_F2, Z_F3):
        B.box("IntStair", "WILY_Stainless", u_guard - 0.022, u_guard + 0.022, sv0 + 0.08, svm + 0.04, zl + 0.93, zl + 0.98)
        B.box("IntStair", "WILY_Charcoal", u_guard - 0.018, u_guard + 0.018, sv0 + 0.08, svm + 0.04, zl + 0.016, zl + 0.052)
        for k in range(10):
            bv = sv0 + 0.10 + k * ((svm + 0.02 - (sv0 + 0.10)) / 9.0)
            B.cyl("IntStair", "WILY_Charcoal", u_guard, bv, zl + 0.052, zl + 0.926, 0.012, segs=8)


# ---------------------------------------------------------------------------
# Interior Partitions & High-Craft Mid-Century Furnishings
# ---------------------------------------------------------------------------
def add_int_wall_u(B, uc, v0, v1, z0, z1, doors=(), thick=0.14):
    if v1 - v0 < 0.05:
        return
    u0, u1 = uc - thick * 0.5, uc + thick * 0.5
    za, zb = z0 + 0.014, z1 - 0.014
    ds = sorted((max(v0 + 0.08, da), min(v1 - 0.08, db), min(zb - 0.12, z0 + dh)) for da, db, dh in doors if db > da + 0.30)
    cur = v0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box("IntWall", "WILY_Plaster", u0, u1, cur, da, za, zb)
            B.box("IntTrim", "WILY_DarkWood", u0 - 0.016, u0 - 0.008, cur + 0.01, da - 0.01, za, za + 0.11)
            B.box("IntTrim", "WILY_DarkWood", u1 + 0.008, u1 + 0.016, cur + 0.01, da - 0.01, za, za + 0.11)
        if zb - dh > 0.04:
            B.box("IntWall", "WILY_Plaster", u0, u1, da, db, dh, zb)
        B.box("IntTrim", "WILY_DarkWood", u0 - 0.014, u1 + 0.014, da + 0.008, da + 0.052, za, dh - 0.008)
        B.box("IntTrim", "WILY_DarkWood", u0 - 0.014, u1 + 0.014, db - 0.052, db - 0.008, za, dh - 0.008)
        B.box("IntTrim", "WILY_DarkWood", u0 - 0.014, u1 + 0.014, da + 0.058, db - 0.058, dh - 0.050, dh - 0.008)
        if db - da < 1.30:
            B.box("IntTrim", "WILY_Oak", u1 + 0.020, u1 + 0.058, da + 0.068, da + 0.68, za + 0.008, dh - 0.062)
            for su_h in (u1 + 0.008, u1 + 0.070):
                B.cyl("IntTrim", "WILY_Brass", su_h, da + 0.58, za + 0.90, za + 0.98, 0.013, segs=10)
        cur = db
    if v1 > cur + 0.02:
        B.box("IntWall", "WILY_Plaster", u0, u1, cur, v1, za, zb)
        B.box("IntTrim", "WILY_DarkWood", u0 - 0.016, u0 - 0.008, cur + 0.01, v1 - 0.01, za, za + 0.11)
        B.box("IntTrim", "WILY_DarkWood", u1 + 0.008, u1 + 0.016, cur + 0.01, v1 - 0.01, za, za + 0.11)


def add_int_wall_v(B, vc, u0, u1, z0, z1, doors=(), thick=0.14):
    if u1 - u0 < 0.05:
        return
    v0, v1 = vc - thick * 0.5, vc + thick * 0.5
    za, zb = z0 + 0.014, z1 - 0.014
    ds = sorted((max(u0 + 0.08, da), min(u1 - 0.08, db), min(zb - 0.12, z0 + dh)) for da, db, dh in doors if db > da + 0.30)
    cur = u0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box("IntWall", "WILY_Plaster", cur, da, v0, v1, za, zb)
            B.box("IntTrim", "WILY_DarkWood", cur + 0.01, da - 0.01, v0 - 0.016, v0 - 0.008, za, za + 0.11)
            B.box("IntTrim", "WILY_DarkWood", cur + 0.01, da - 0.01, v1 + 0.008, v1 + 0.016, za, za + 0.11)
        if zb - dh > 0.04:
            B.box("IntWall", "WILY_Plaster", da, db, v0, v1, dh, zb)
        B.box("IntTrim", "WILY_DarkWood", da + 0.008, da + 0.052, v0 - 0.014, v1 + 0.014, za, dh - 0.008)
        B.box("IntTrim", "WILY_DarkWood", db - 0.052, db - 0.008, v0 - 0.014, v1 + 0.014, za, dh - 0.008)
        B.box("IntTrim", "WILY_DarkWood", da + 0.058, db - 0.058, v0 - 0.014, v1 + 0.014, dh - 0.050, dh - 0.008)
        if db - da < 1.30:
            B.box("IntTrim", "WILY_Oak", da + 0.068, da + 0.68, v1 + 0.020, v1 + 0.058, za + 0.008, dh - 0.062)
            for sv_h in (v1 + 0.008, v1 + 0.070):
                B.cyl("IntTrim", "WILY_Brass", da + 0.58, sv_h, za + 0.90, za + 0.98, 0.013, segs=10)
        cur = db
    if u1 > cur + 0.02:
        B.box("IntWall", "WILY_Plaster", cur, u1, v0, v1, za, zb)
        B.box("IntTrim", "WILY_DarkWood", cur + 0.01, u1 - 0.01, v0 - 0.016, v0 - 0.008, za, za + 0.11)
        B.box("IntTrim", "WILY_DarkWood", cur + 0.01, u1 - 0.01, v1 + 0.008, v1 + 0.016, za, za + 0.11)


def add_ceiling_fixture(B, cu, cv, z_ceil, style="troffer"):
    if style == "globe":
        B.cyl("IntLight", "WILY_Brass", cu, cv, z_ceil - 0.055, z_ceil - 0.018, 0.09, segs=16)
        B.cyl("IntLight", "WILY_Brass", cu, cv, z_ceil - 0.34, z_ceil - 0.055, 0.014, segs=10)
        B.cyl("IntLight", "WILY_WarmGlow", cu, cv, z_ceil - 0.54, z_ceil - 0.34, 0.15, segs=18)
    elif style == "billiard":
        B.cyl("IntLight", "WILY_Brass", cu, cv, z_ceil - 0.06, z_ceil - 0.018, 0.08, segs=16)
        B.rod("IntLight", "WILY_Brass", (cu - 0.72, cv, z_ceil - 0.52), (cu + 0.72, cv, z_ceil - 0.52), 0.014, 0.014, segs=10)
        for off in (-0.56, 0.0, 0.56):
            B.cyl("IntLight", "WILY_Brass", cu + off, cv, z_ceil - 0.52, z_ceil - 0.06, 0.012, segs=10)
            B.rod("IntLight", "WILY_LampShadeGreen", (cu + off, cv, z_ceil - 0.70), (cu + off, cv, z_ceil - 0.53), 0.17, 0.07, segs=20)
            B.cyl("IntLight", "WILY_WarmGlow", cu + off, cv, z_ceil - 0.72, z_ceil - 0.68, 0.09, segs=14)
    else:
        B.box("IntLight", "WILY_Stainless", cu - 0.58, cu + 0.58, cv - 0.18, cv + 0.18, z_ceil - 0.048, z_ceil - 0.018)
        B.box("IntLight", "WILY_CoolGlow", cu - 0.52, cu + 0.52, cv - 0.14, cv + 0.14, z_ceil - 0.072, z_ceil - 0.056)


def add_potted_plant(B, cu, cv, zf, scale=1.0):
    """Lush organic ruffled ficus tree in terracotta planter (woody trunk + smooth multi-lobe foliage clusters, zero spiky rods!)."""
    B.rod("IntFurn", "WILY_TerracottaPot", (cu, cv, zf + 0.014), (cu, cv, zf + 0.36 * scale), 0.14 * scale, 0.20 * scale, segs=24)
    B.cyl("IntFurn", "WILY_TerracottaPot", cu, cv, zf + 0.362 * scale, zf + 0.44 * scale, 0.22 * scale, segs=24)
    B.cyl("IntFurn", "WILY_Soil", cu, cv, zf + 0.44 * scale - 0.022, zf + 0.44 * scale - 0.010, 0.19 * scale, segs=18)
    # Tapered woody trunk + 3 curved branches
    B.rod("IntFurn", "WILY_DarkWood", (cu, cv, zf + 0.43 * scale), (cu, cv, zf + 0.88 * scale), 0.030 * scale, 0.018 * scale, segs=10)
    for k, ang_d in enumerate((25, 145, 265)):
        ar = math.radians(ang_d)
        B.rod("IntFurn", "WILY_DarkWood", (cu, cv, zf + 0.68 * scale),
              (cu + 0.16 * scale * math.cos(ar), cv + 0.16 * scale * math.sin(ar), zf + 0.96 * scale),
              0.015 * scale, 0.008 * scale, segs=8)
    # Refined multi-tuft smooth-shaded organic ficus canopy (14 varied leafy clusters!)
    lobes = [
        ( 0.00,  0.00, 1.24, 0.16, 0.16, 0.14, "WILY_FoliageLight", 1),
        ( 0.14,  0.08, 1.14, 0.15, 0.14, 0.13, "WILY_Foliage", 2),
        (-0.15,  0.10, 1.15, 0.15, 0.15, 0.13, "WILY_Foliage", 3),
        ( 0.03, -0.15, 1.12, 0.15, 0.14, 0.13, "WILY_Foliage", 4),
        (-0.11, -0.12, 1.20, 0.14, 0.14, 0.12, "WILY_FoliageLight", 5),
        ( 0.12, -0.09, 1.21, 0.13, 0.14, 0.12, "WILY_FoliageLight", 6),
        ( 0.24,  0.02, 0.98, 0.15, 0.14, 0.13, "WILY_Foliage", 7),
        (-0.23,  0.04, 0.99, 0.14, 0.15, 0.13, "WILY_Foliage", 8),
        ( 0.08,  0.22, 1.00, 0.15, 0.14, 0.12, "WILY_Foliage", 9),
        (-0.10,  0.20, 1.04, 0.14, 0.13, 0.12, "WILY_FoliageLight", 10),
        ( 0.16, -0.18, 0.96, 0.14, 0.14, 0.12, "WILY_Foliage", 11),
        (-0.18, -0.16, 0.97, 0.14, 0.13, 0.12, "WILY_Foliage", 12),
        ( 0.00,  0.05, 1.02, 0.18, 0.18, 0.15, "WILY_ShrubBoxwood", 13),
        ( 0.06, -0.04, 1.32, 0.12, 0.12, 0.10, "WILY_FoliageLight", 14),
    ]
    for du, dv, dz, ru, rv, rz, mat, sd in lobes:
        B.ellipsoid("IntFurn", mat, cu + du * scale, cv + dv * scale, zf + dz * scale,
                    ru * scale, rv * scale, rz * scale, u_segs=14, v_rings=8, ruffle=0.11, seed=sd)


def add_midcentury_sofa(B, cu, cv, zf, yaw_deg=0.0, length=2.05, uph="WILY_UphTeal", pillow_mat="WILY_UphGold"):
    """Tailored Mid-Century Modern sofa w/ splayed walnut legs, contoured bullnose seat cushions, angled tufted back, rounded armrests & throw pillows."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    def box_rot(lu0, lu1, lv0, lv1, lz0, lz1, mt):
        pts = [(cu + ca * x - sa * y, cv + sa * x + ca * y) for x, y in ((lu0, lv0), (lu1, lv0), (lu1, lv1), (lu0, lv1))]
        B.prism("IntFurn", mt, pts, zf + lz0, zf + lz1)
    hl = 0.5 * length
    # 4 splayed tapered walnut legs
    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            B.rod("IntFurn", "WILY_Walnut", pt(lu * 1.06, lv * 1.08, 0.016), pt(lu, lv, 0.18), 0.015, 0.024, segs=10)
    # Walnut deck rail
    box_rot(-hl, hl, -0.38, 0.38, 0.18, 0.25, "WILY_Walnut")
    # Distinct contoured seat cushions w/ smooth rounded bullnose front bolsters & gently sloped plush backrest!
    n_c = 3 if length > 1.4 else 1
    cw = (length - 0.26) / n_c
    for k in range(n_c):
        x0 = -hl + 0.13 + k * cw + 0.014
        x1 = x0 + cw - 0.028
        # Seat cushion core + smooth rounded front bullnose edge!
        box_rot(x0, x1, -0.34, 0.22, 0.258, 0.415, uph)
        B.rod("IntFurn", uph, pt(x0 + 0.01, 0.225, 0.336), pt(x1 - 0.01, 0.225, 0.336), 0.078, 0.078, segs=12)
        # Soft backrest cushion + smooth rounded top bolster!
        box_rot(x0, x1, -0.37, -0.21, 0.424, 0.76, uph)
        B.rod("IntFurn", uph, pt(x0 + 0.01, -0.29, 0.76), pt(x1 - 0.01, -0.29, 0.76), 0.078, 0.078, segs=12)
    # Sculpted rounded-cap armrests
    for ax0, ax1 in ((-hl, -hl + 0.12), (hl - 0.12, hl)):
        box_rot(ax0, ax1, -0.36, 0.30, 0.258, 0.57, uph)
        B.rod("IntFurn", uph, pt(0.5 * (ax0 + ax1), -0.34, 0.57), pt(0.5 * (ax0 + ax1), 0.28, 0.57), 0.058, 0.058, segs=12)
    # Plump smooth accent throw pillows on sofa ends
    if length > 1.4:
        for pu in (-hl + 0.26, hl - 0.26):
            p_c = pt(pu, -0.10, 0.54)
            B.ellipsoid("IntFurn", pillow_mat, p_c[0], p_c[1], p_c[2], 0.12, 0.09, 0.13, u_segs=10, v_rings=6, ruffle=0.03, seed=1)


def add_chair(B, cu, cv, zf, yaw_deg=0.0, wood="WILY_Oak", pad="WILY_UphTeal"):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            B.rod("IntFurn", wood, pt(lu * 1.05, lv * 1.05, 0.016), pt(lu, lv, 0.44), 0.015, 0.018, segs=10)
    p = [pt(-0.21, -0.21, 0.44), pt(0.21, -0.21, 0.44), pt(0.21, 0.21, 0.44), pt(-0.21, 0.21, 0.44)]
    B.prism("IntFurn", wood, [(x, y) for x, y, _ in p], zf + 0.43, zf + 0.464)
    p2 = [pt(-0.18, -0.18, 0.47), pt(0.18, -0.18, 0.47), pt(0.18, 0.18, 0.47), pt(-0.18, 0.18, 0.47)]
    B.prism("IntFurn", pad, [(x, y) for x, y, _ in p2], zf + 0.474, zf + 0.510)
    for lu in (-0.19, 0.19):
        B.rod("IntFurn", wood, pt(lu, -0.19, 0.46), pt(lu, -0.22, 0.85), 0.016, 0.015, segs=10)
    for lz in (0.62, 0.72, 0.82):
        B.rod("IntFurn", wood, pt(-0.19, -0.205, lz), pt(0.19, -0.205, lz), 0.013, 0.013, segs=10)


def add_curved_bankers_lamp(B, cu, cv, z_base, yaw_deg=0.0):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return uvz(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z_base + lz)
    B.cyl("IntFurn", "WILY_Brass", cu, cv, z_base + 0.008, z_base + 0.032, 0.075, segs=20)
    B.cyl("IntFurn", "WILY_Brass", cu, cv, z_base + 0.034, z_base + 0.295, 0.012, segs=12)
    n_arc = 12
    hl, rad, z_ax = 0.125, 0.065, 0.285
    rl, rr = [], []
    for k in range(n_arc + 1):
        ang = math.pi * k / n_arc
        rl.append(pt(-hl, rad * math.cos(ang), z_ax + rad * math.sin(ang)))
        rr.append(pt(hl, rad * math.cos(ang), z_ax + rad * math.sin(ang)))
    b_sh = B.get("IntFurn", "WILY_LampShadeGreen")
    b_sh.add_smooth_ring_strip(rl, rr, closed=False, smooth=True)
    b_sh.add_poly(list(reversed(rl)), smooth=False)
    b_sh.add_poly(rr, smooth=False)


def add_bookcase(B, cu, cv, zf, length=2.40, height=2.10, yaw_deg=0.0, wood="WILY_Walnut"):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def box_rot(lu0, lu1, lv0, lv1, lz0, lz1, mt):
        pts = [(cu + ca * x - sa * y, cv + sa * x + ca * y) for x, y in ((lu0, lv0), (lu1, lv0), (lu1, lv1), (lu0, lv1))]
        B.prism("IntFurn", mt, pts, zf + lz0, zf + lz1)
    hl = 0.5 * length
    box_rot(-hl, hl, -0.18, -0.14, 0.016, height, wood)
    box_rot(-hl, -hl + 0.04, -0.135, 0.18, 0.016, height, wood)
    box_rot(hl - 0.04, hl, -0.135, 0.18, 0.016, height, wood)
    box_rot(-hl - 0.02, hl + 0.02, -0.18, 0.20, height + 0.008, height + 0.055, wood)
    b_mats = ("WILY_BookBlue", "WILY_BookBurgundy", "WILY_BookOlive", "WILY_BookTan")
    for idx_s, sz in enumerate((0.06, 0.46, 0.86, 1.26, 1.66)):
        box_rot(-hl + 0.045, hl - 0.045, -0.132, 0.17, sz, sz + 0.032, wood)
        cur_x, kb = -hl + 0.075, 0
        while cur_x < hl - 0.12:
            if (kb + idx_s * 5) % 10 == 8:
                cur_x += 0.07; kb += 1; continue
            bw = 0.038 + 0.020 * ((kb * 7 + idx_s * 3) % 4) / 3.0
            if cur_x + bw > hl - 0.075:
                break
            bh = 0.22 + 0.09 * ((kb * 5 + idx_s * 3) % 5) / 4.0
            box_rot(cur_x + 0.004, cur_x + bw - 0.004, -0.11, 0.09, sz + 0.038, sz + 0.038 + bh, b_mats[(kb * 3 + idx_s) % 4])
            cur_x += bw; kb += 1


def fit_lounge(B):
    """Recessed light bands, acoustic grid and millwork from the lounge study."""
    z = Z_C1_CC
    # Suspended field inside the perimeter light trough.
    for i in range(27):
        for j in range(12):
            x, y = -16.26+1.22*i, -27.82+1.22*j
            B.box("Acoustic","WILY_Acoustic",x,x+1.205,y,y+1.205,z-.123,z-.025)
    for y in (-28.20,-12.84):
        B.box("Acoustic","WILY_WarmGlow",-16.61,17.04,y-.16,y+.16,z-.165,z-.13)
        B.box("Acoustic","WILY_Walnut",-16.61,17.04,y-.188,y-.172,z-.19,z-.024)
    for x in (-16.65,17.06):
        B.box("Acoustic","WILY_WarmGlow",x-.15,x+.15,-28.01,-13.05,z-.165,z-.13)
    for x in (-15.6,-12.5,-9.4,-6.3,-3.2,-.1,3,6.1,9.2,12.3,15.4):
        for y in (-26.6,-21.73,-15.62):
            B.cyl("Acoustic","WILY_Charcoal",x,y,z-.151,z-.131,.115,segs=16)
            B.cyl("Acoustic","WILY_WarmGlow",x,y,z-.172,z-.16,.09,segs=16)
    # South lounge window wall. Fabric gathers, boxed valances and the
    # low convector grille follow each opening, leaving the glass clear.
    for k in range(9):
        x = -15.45 + 3.88*k
        B.box("Joinery","WILY_Walnut",x-1.72,x+1.72,-28.97,-28.80,4.69,5.15)
        B.box("Joinery","WILY_Walnut",x-1.55,x+1.55,-28.96,-28.70,1.76,2.27)
        B.box("Joinery","WILY_DarkWood",x-1.58,x+1.58,-28.98,-28.66,2.28,2.33)
        for j in range(5):
            h = 1.855+j*.065
            B.box("Joinery","WILY_Charcoal",x-1.43,x+1.43,-28.691,-28.68,h,h+.022)
        for side in (-1,1):
            mid = x+side*1.62
            B.box("Joinery","WILY_Walnut",mid-.055,mid+.055,-28.98,-28.82,1.68,4.68)
            a, b = [], []
            for j in range(25):
                u = x + side*(1.50-.017*j)
                ripple = .033*math.cos(j*math.pi/3)
                a.append(uvz(u,-28.90+ripple,2.42+ripple))
                b.append(uvz(u,-28.90+ripple*.7,4.68))
            B.get("Joinery","WILY_Drape").add_smooth_ring_strip(a,b,closed=False)
    # Window reading groups with drum shades and walnut side tables.
    for x in (-11.35,.10,11.55):
        for offset in (-1.14,1.14):
            add_midcentury_sofa(B,x+offset,-26.67,Z_F1,length=1.09,uph="WILY_UphRust")
        B.cyl("Joinery","WILY_Walnut",x,-26.68,1.67,2.15,.26,segs=24)
        B.cyl("Joinery","WILY_DarkWood",x,-26.68,2.16,2.21,.42,segs=32)
        B.cyl("Joinery","WILY_Brass",x,-26.68,2.22,2.25,.15,segs=20)
        B.cyl("Joinery","WILY_Brass",x,-26.68,2.26,2.66,.023,segs=12)
        B.cyl("Joinery","WILY_Shade",x,-26.68,2.67,2.96,.219,segs=32)
    for x in (-13.2,-3.45,6.32,13.63):
        for y in (-24.76,-16.22):
            B.box("Acoustic","WILY_Aluminum",x-.34,x+.34,y-.34,y+.34,z-.155,z-.133)
            for j in range(9):
                v = y-.28+.063*j
                B.box("Acoustic","WILY_Charcoal",x-.294,x+.294,v,v+.043,z-.174,z-.163)
    # Wall panel reveals continue above and below the sign.
    for k in range(17):
        x = -4.75 + k*.616
        spans = [(1.7,5.15)] if x < -3.24 or x > 3.64 else [(1.7,3.56),(4.65,5.15)]
        for a,b in spans:
            B.box("Joinery","WILY_DarkWood",x,x+.022,3.885,3.908,a,b)
    for x in (-4.12,4.52):
        B.box("Joinery","WILY_Brass",x-.24,x+.24,3.805,3.87,3.68,4.49)
        B.box("Joinery","WILY_WarmGlow",x-.14,x+.14,3.72,3.795,3.78,4.39)
    for k in range(9):
        x = -3.41+k*.806
        B.box("Joinery","WILY_Walnut",x,x+.78,-.494,-.476,1.84,2.60)
        B.box("Joinery","WILY_Oak",x+.035,x+.745,-.507,-.502,1.895,2.55)


def entrance_rails(B, start, end, cross, south=False):
    """Pickets and lower rails following the rake of the stair."""
    def point(t,h):
        x = start + (end-start)*t
        z = Z_F1 + .88 - (Z_F1-.04)*t + h
        return (cross,x,z) if south else (x,cross,z)
    for h in (-.33,-.65):
        B.rod("ExtTrim","WILY_Stainless",point(.013,h),point(.987,h),.017,.017)
    for t in (.33,.67):
        B.rod("ExtTrim","WILY_Stainless",point(t,-.85),point(t,-.021),.021,.021)


def add_dorm_double_room(B, u0, u1, v0, v1, zf, zc, side, bay_center):
    # The partition grid follows the measured facade bays. Keep the center
    # aisle free even at the shorter end bays and on the stair returns.
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    sign = 1 if side == "west" else -1
    win = u0 if sign == 1 else u1
    door = u1 if sign == 1 else u0
    def furniture(material, a, b, c, d, low, high):
        B.box("Residence", "WILY_" + material, min(a,b), max(a,b),
              min(c,d), max(c,d), zf+low, zf+high)

    # Split drapery on a continuous track. Folded fabric sits outside the
    # clear center of the sash. Vary the gathered width between rooms.
    track = win + sign * 0.14
    B.rod("Residence", "WILY_Aluminum", (track,vm-1.22,zc-0.065),
          (track,vm+1.22,zc-0.065), 0.014, 0.014, segs=8)
    for i, (edge, inward) in enumerate(((v0,1),(v1,-1))):
        gather = 0.32 + (int(abs(vm)*10 + zf + i) % 4)*0.035
        folds = []
        for j in range(25):
            t = j/24
            v = vm - inward*(1.18 - gather*t)
            offset = math.cos(10*math.pi*t)
            folds.append(((track+sign*0.034*offset,v,zf+0.30+0.012*offset),
                          (track+sign*0.022*offset,v,zc-0.082)))
        cloth = B.get("Residence","WILY_Drape")
        for (l,h),(l2,h2) in zip(folds, folds[1:]):
            cloth.add_quad(uvz(*l),uvz(*l2),uvz(*h2),uvz(*h),smooth=True)

        # Housing's 4 ft closets, 24 and 20 inches deep. The narrower
        # end bays trade width for door clearance, never depth.
        width = min(1.2192, abs(edge-bay_center) - .50)
        depth = (0.6096,0.508)[i]
        assert width > .60 and (u1-u0) > 4.21
        B.closets.append(width)
        def closet(m,x,y,a,b,z,h):
            furniture(m,door-sign*x,door-sign*y,edge+inward*a,edge+inward*b,z,h)
        closet("Walnut",.03,.03+depth,.025,.025+width,.02,2.33)
        for leaf in range(2):
            a = .042 + leaf*width/2
            closet("Oak",depth+.038,depth+.061,a,a+width/2-.032,.105,1.906)
            closet("Oak",depth+.038,depth+.061,a,a+width/2-.032,1.925,2.30)
            handle = .025 + width/2 + (leaf-.5)*.115
            closet("Brass",depth+.07,depth+.10,handle-.009,handle+.009,.91,1.09)

        # Raised twin, 77 x 36 inch mattress. Three-drawer unit under
        # each bed uses the published 36 x 24 1/8 inch dresser footprint.
        def bed(m,x,y,a,b,z,h):
            furniture(m,win+sign*x,win+sign*y,edge+inward*a,edge+inward*b,z,h)
        for x in (.245,2.282):
            for v in (.07,.99):
                bed("Oak",x,x+.05,v,v+.05,.018,1.39)
            for h in (.24,.51,.78,1.18,1.31):
                bed("Oak",x+.008,x+.042,.128,.982,h,h+.055)
        bed("Oak",.305,2.272,.08,1.03,.78,.841)
        bed("Pillow",.31,2.266,.098,1.012,.85,1.026)
        bed(("UphNavy","UphGold")[i],.86,2.267,.084,1.026,1.036,1.105)
        bed("Pillow",.88,1.04,.078,1.032,1.115,1.136)
        # The folded runner drapes over the room-facing edge of the mattress.
        fabric = B.get("Residence",("WILY_UphGold","WILY_UphNavy")[i])
        strips = []
        for t in range(11):
            x = win+sign*(1.84+.041*t)
            ripple = .007*math.sin(1.8*t+i)
            line = [uvz(x,edge+inward*y,zf+h+ripple) for y,h in
                    ((.074,1.12),(.13,1.146),(.61,1.153),(.97,1.147),
                     (1.038,1.125),(1.061,1.085),(1.067,.91),(1.075,.80))]
            if strips:
                fabric.add_smooth_ring_strip(strips[-1],line,closed=False)
            strips.append(line)
        B.ellipsoid("Residence","WILY_Pillow",win+sign*.56,edge+inward*.55,
                    zf+1.126,.205,.365,.092,u_segs=16,v_rings=8,ruffle=.025,seed=i)
        bed("Walnut",.58,1.494,.34,.953,.02,.747)
        for row in range(3):
            z = .06 + row*.223
            bed("Oak",.598,1.476,.961,.986,z,z+.206)
            bed("DarkWood",.94,1.134,.994,1.02,z+.12,z+.145)

        # Matching workstations with a hutch, desk light and drawer pulls.
        center = door-sign*1.315
        def desk(m,x,y,a,b,z,h):
            furniture(m,center+x,center+y,edge+inward*a,edge+inward*b,z,h)
        desk("Oak",-.55,.55,.06,.68,.72,.76)
        desk("Walnut",-.527,-.202,.085,.647,.02,.711)
        desk("Oak",.48,.519,.085,.647,.02,.711)
        for row in range(3):
            z = .06 + row*.21
            desk("Oak",-.517,-.212,.655,.674,z,z+.192)
            desk("Brass",-.429,-.305,.683,.706,z+.103,z+.123)
        for x in (-.537,.51):
            desk("Oak",x,x+.027,.068,.326,.77,1.465)
        desk("Walnut",-.501,.501,.068,.086,.77,1.459)
        for h in (1.16,1.434):
            desk("Oak",-.501,.501,.095,.326,h,h+.032)
        for k,mat in enumerate(("UphNavy","UphRust","Pillow","UphGold","Walnut")):
            x = -.459+.053*k
            desk(mat,x,x+.043,.114,.289,1.201,1.383+.014*((k+i)%3))
        desk("Stainless",-.148,.204,.346,.58,.77,.79)
        desk("Charcoal",-.148,.204,.347,.367,.8,1.042)
        desk("MonitorScreen",-.135,.191,.375,.38,.815,1.029)
        add_curved_bankers_lamp(B,center-.351,edge+inward*.47,zf+.76,
                                yaw_deg=180*i)
        add_chair(B,center+.09,edge+inward*.994,zf,
                  yaw_deg=180*(1-i),pad="WILY_UphGold")
    rug_half = min(.38,(v1-v0)/2-1.25)
    furniture("RugTeal",um-.64,um+.64,vm-rug_half,vm+rug_half,.006,.013)
    # Framed print over the bed, clear of the adjacent desk hutch.
    um = win+sign*1.425
    # Framed Purdue Dorm Art Print on South partition wall above bed!
    B.box("IntFurn", "WILY_Walnut", um - 0.52, um + 0.52, v0 + 0.02, v0 + 0.052, zf + 1.28, zf + 1.96)
    B.uv_panel("IntFurn", "WILY_PurdueArt",
               (um + 0.45, v0 + 0.062, zf + 1.35), (um - 0.45, v0 + 0.062, zf + 1.35),
               (um - 0.45, v0 + 0.062, zf + 1.89), (um + 0.45, v0 + 0.062, zf + 1.89))
    add_ceiling_fixture(B, um, vm, zc, style="troffer")


def add_lower_level_room(B, u0, u1, v0, v1, zf, zc, side="west", kind=0):
    """Furnishes ALL Lower-Level wing bays with varied authentic residence hall spaces (Study, Music Practice, Storage, RA Office, Mechanical) + glowing troffer!"""
    um = 0.5 * (u0 + u1)
    vm = 0.5 * (v0 + v1)
    if kind == 0:
        # Quiet Study Room (oak table, 4 chairs, teal rug, bookcase!)
        B.box("IntFurn", "WILY_RugTeal", um - 1.15, um + 1.15, vm - 0.95, vm + 0.95, zf + 0.008, zf + 0.016)
        B.box("IntFurn", "WILY_Oak", um - 0.95, um + 0.95, vm - 0.48, vm + 0.48, zf + 0.72, zf + 0.76)
        for lu in (um - 0.84, um + 0.84):
            for lv in (vm - 0.38, vm + 0.38):
                B.cyl("IntFurn", "WILY_Walnut", lu, lv, zf + 0.018, zf + 0.712, 0.024, segs=10)
        for oc in (-0.45, 0.45):
            add_chair(B, um + oc, vm - 0.78, zf, yaw_deg=0.0, pad="WILY_UphTeal")
            add_chair(B, um + oc, vm + 0.78, zf, yaw_deg=180.0, pad="WILY_UphTeal")
        B.box("IntFurn", "WILY_Walnut", um - 0.85, um + 0.85, v0 + 0.08, v0 + 0.38, zf + 0.020, zf + 1.78)
    elif kind == 1:
        # Music Practice Room (upright walnut piano, ivory keyboard, piano bench, warm gold rug!)
        B.box("IntFurn", "WILY_RugGold", um - 1.10, um + 1.10, vm - 0.85, vm + 0.85, zf + 0.008, zf + 0.016)
        B.box("IntFurn", "WILY_Walnut", um - 0.78, um + 0.78, v0 + 0.14, v0 + 0.68, zf + 0.020, zf + 1.24)
        B.box("IntFurn", "WILY_Porcelain", um - 0.68, um + 0.68, v0 + 0.69, v0 + 0.90, zf + 0.72, zf + 0.76)
        B.box("IntFurn", "WILY_Walnut", um - 0.78, um + 0.78, v0 + 0.69, v0 + 0.92, zf + 0.65, zf + 0.712)
        B.box("IntFurn", "WILY_Walnut", um - 0.42, um + 0.42, v0 + 1.15, v0 + 1.52, zf + 0.46, zf + 0.50)
        for lu in (um - 0.36, um + 0.36):
            for lv in (v0 + 1.20, v0 + 1.47):
                B.cyl("IntFurn", "WILY_DarkWood", lu, lv, zf + 0.020, zf + 0.452, 0.020, segs=8)
    elif kind == 2:
        # Resident Bike & Trunk Storage Room (galvanized 3-tier shelving racks stocked w/ kraft boxes & totes!)
        for sv in (v0 + 0.38, v1 - 0.38):
            for lu in (um - 1.35, um + 1.35):
                for dv in (-0.22, 0.22):
                    B.cyl("IntFurn", "WILY_GalvSteel", lu, sv + dv, zf + 0.018, zf + 1.85, 0.018, segs=8)
            for sz in (0.14, 0.74, 1.34):
                B.box("IntFurn", "WILY_GalvSteel", um - 1.38, um + 1.38, sv - 0.24, sv + 0.24, zf + sz, zf + sz + 0.03)
                B.box("IntFurn", "WILY_KraftBox", um - 1.15, um - 0.35, sv - 0.20, sv + 0.20, zf + sz + 0.038, zf + sz + 0.42)
                B.box("IntFurn", "WILY_UphNavy", um + 0.15, um + 0.95, sv - 0.20, sv + 0.20, zf + sz + 0.038, zf + sz + 0.38)
    elif kind == 3:
        # RA / Hall Club Office (walnut desk, monitor, office chair, 2 guest chairs, filing cabinet, whiteboard!)
        B.box("IntFurn", "WILY_Walnut", um - 0.80, um + 0.80, vm - 0.38, vm + 0.38, zf + 0.72, zf + 0.76)
        B.box("IntFurn", "WILY_Walnut", um - 0.74, um - 0.34, vm - 0.32, vm + 0.32, zf + 0.018, zf + 0.712)
        B.box("IntFurn", "WILY_Walnut", um + 0.34, um + 0.74, vm - 0.32, vm + 0.32, zf + 0.018, zf + 0.712)
        B.box("IntFurn", "WILY_Charcoal", um - 0.24, um + 0.24, vm - 0.04, vm + 0.04, zf + 0.80, zf + 1.12)
        add_chair(B, um, vm + 0.68, zf, yaw_deg=180.0, wood="WILY_Walnut", pad="WILY_UphGold")
        add_chair(B, um - 0.45, vm - 0.72, zf, yaw_deg=0.0, pad="WILY_UphRust")
        add_chair(B, um + 0.45, vm - 0.72, zf, yaw_deg=0.0, pad="WILY_UphRust")
        B.box("IntFurn", "WILY_Charcoal", um - 1.35, um - 0.90, v1 - 0.62, v1 - 0.12, zf + 0.018, zf + 1.28)
        B.box("IntFurn", "WILY_Whiteboard", um - 0.90, um + 0.90, v0 + 0.04, v0 + 0.07, zf + 1.00, zf + 1.95)
    else:
        # Building Mechanical / Utility Room (galvanized AHU, blue chiller tank, copper/steel risers, breaker panel!)
        B.box("IntFurn", "WILY_GalvSteel", um - 1.25, um + 0.25, vm - 0.65, vm + 0.65, zf + 0.020, zf + 1.65)
        B.cyl("IntFurn", "WILY_HVACBlue", um + 0.95, vm, zf + 0.020, zf + 1.75, 0.36, segs=16)
        B.cyl("IntFurn", "WILY_Stainless", um + 0.95, vm - 0.55, zf + 0.020, zc - 0.04, 0.065, segs=10)
        B.box("IntFurn", "WILY_Charcoal", um - 1.35, um - 0.55, v0 + 0.04, v0 + 0.24, zf + 0.95, zf + 1.95)
    add_ceiling_fixture(B, um, vm, zc, style="troffer")


def add_restroom_suite(B, u0, u1, v0, v1, zf, zc, ext_walls=(), door_gap=None, with_showers=False, stall_side="west"):
    """Multi-Fixture Tiled ADA/Community Restroom: flush 4-wall subway tile around door jamb, wall-anchored stalls w/ ajar door showing 3D toilet, hollow sinks, mirror, dispensers & showers!"""
    B.box("IntFloor", "WILY_RestroomTile", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf + 0.008, zf + 0.016)
    zt_lo, zt_int, zt_ext = zf + 0.024, zf + 1.48, zf + 0.78
    # Wrap continuous ceramic subway tile FLUSH along ALL 4 walls (split cleanly right at exact door_gap!)
    for side_nm, xa, xb, ya, yb in [
        ("north", u0 + 0.030, u1 - 0.030, v1 - 0.028, v1 - 0.008),
        ("south", u0 + 0.030, u1 - 0.030, v0 + 0.008, v0 + 0.028),
        ("west",  u0 + 0.008, u0 + 0.028, v0 + 0.030, v1 - 0.030),
        ("east",  u1 - 0.028, u1 - 0.008, v0 + 0.030, v1 - 0.030),
    ]:
        zt_hi = zt_ext if side_nm in ext_walls else zt_int
        if door_gap and door_gap[0] == side_nm:
            _, dg0, dg1 = door_gap
            if side_nm in ("west", "east"):
                if dg0 > ya + 0.05: B.box("IntTrim", "WILY_SubwayTile", xa, xb, ya, dg0, zt_lo, zt_hi)
                if yb > dg1 + 0.05: B.box("IntTrim", "WILY_SubwayTile", xa, xb, dg1, yb, zt_lo, zt_hi)
            else:
                if dg0 > xa + 0.05: B.box("IntTrim", "WILY_SubwayTile", xa, dg0, ya, yb, zt_lo, zt_hi)
                if xb > dg1 + 0.05: B.box("IntTrim", "WILY_SubwayTile", dg1, xb, ya, yb, zt_lo, zt_hi)
        else:
            B.box("IntTrim", "WILY_SubwayTile", xa, xb, ya, yb, zt_lo, zt_hi)

    # Double oak/granite vanity along North wall w/ true 3D hollow recessed porcelain basins, chrome goosenecks, soap pumps & glossy mirror!
    vu0 = u0 + 0.36 if "west" not in ext_walls else u0 + 1.05
    vu1 = min(u1 - 0.78, vu0 + 2.60)
    vv0, vv1 = v1 - 0.62, v1 - 0.040
    B.box("IntFurn", "WILY_DarkWood", vu0 + 0.04, vu1 - 0.04, vv0 + 0.08, vv1, zf + 0.022, zf + 0.12)
    B.box("IntFurn", "WILY_Oak", vu0, vu1, vv0, vv1, zf + 0.128, zf + 0.68)
    B.box("IntFurn", "WILY_Oak", vu0, vu0 + 0.04, vv0, vv1, zf + 0.688, zf + 0.84)
    B.box("IntFurn", "WILY_Oak", vu1 - 0.04, vu1, vv0, vv1, zf + 0.688, zf + 0.84)
    B.box("IntFurn", "WILY_Oak", vu0 + 0.045, vu1 - 0.045, vv0, vv0 + 0.04, zf + 0.688, zf + 0.84)
    for kv in range(4):
        va = vu0 + 0.06 + kv * ((vu1 - vu0 - 0.12) / 4.0) + 0.012
        vb = vu0 + 0.06 + (kv + 1) * ((vu1 - vu0 - 0.12) / 4.0) - 0.012
        B.box("IntFurn", "WILY_Walnut", va, vb, vv0 - 0.022, vv0 - 0.010, zf + 0.16, zf + 0.66)
        pu_v = vb - 0.05 if kv % 2 == 0 else va + 0.05
        B.rod("IntFurn", "WILY_Stainless", (pu_v, vv0 - 0.036, zf + 0.50), (pu_v, vv0 - 0.036, zf + 0.62), 0.008, 0.008, segs=8)
    s1_c, s2_c = vu0 + 0.65, vu1 - 0.65
    B.box("IntFurn", "WILY_Granite", vu0 - 0.02, s1_c - 0.24, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    B.box("IntFurn", "WILY_Granite", s1_c + 0.24, s2_c - 0.24, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    B.box("IntFurn", "WILY_Granite", s2_c + 0.24, vu1 + 0.02, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    for sc_u in (s1_c, s2_c):
        B.box("IntFurn", "WILY_Granite", sc_u - 0.23, sc_u + 0.23, vv0 - 0.02, vv0 + 0.10, zf + 0.848, zf + 0.89)
        B.box("IntFurn", "WILY_Granite", sc_u - 0.23, sc_u + 0.23, vv1 - 0.14, vv1, zf + 0.848, zf + 0.89)
        B.box("IntFurn", "WILY_Porcelain", sc_u - 0.21, sc_u + 0.21, vv0 + 0.11, vv1 - 0.15, zf + 0.70, zf + 0.72)
        B.box("IntFurn", "WILY_Porcelain", sc_u - 0.21, sc_u - 0.18, vv0 + 0.11, vv1 - 0.15, zf + 0.726, zf + 0.88)
        B.box("IntFurn", "WILY_Porcelain", sc_u + 0.18, sc_u + 0.21, vv0 + 0.11, vv1 - 0.15, zf + 0.726, zf + 0.88)
        B.cyl("IntFurn", "WILY_Stainless", sc_u, vv1 - 0.08, zf + 0.898, zf + 1.11, 0.014, segs=12)
        B.rod("IntFurn", "WILY_Stainless", (sc_u, vv1 - 0.08, zf + 1.11), (sc_u, vv1 - 0.21, zf + 1.05), 0.010, 0.009, segs=10)
        B.cyl("IntFurn", "WILY_Stainless", sc_u + 0.26, vv1 - 0.09, zf + 0.898, zf + 0.99, 0.018, segs=12)
    B.box("IntFurn", "WILY_Stainless", vu0 + 0.08, vu1 - 0.08, v1 - 0.068, v1 - 0.044, zf + 1.16, zf + 2.12)
    B.box("IntFurn", "WILY_Mirror", vu0 + 0.12, vu1 - 0.12, v1 - 0.086, v1 - 0.079, zf + 1.20, zf + 2.08)
    # Paper-towel dispenser & stainless waste bin right beside vanity!
    B.box("IntFurn", "WILY_Stainless", vu1 + 0.18, vu1 + 0.50, v1 - 0.18, v1 - 0.042, zf + 1.24, zf + 1.66)
    B.box("IntFurn", "WILY_Stainless", vu1 + 0.16, vu1 + 0.52, v1 - 0.36, v1 - 0.06, zf + 0.022, zf + 0.66)
    B.box("IntFurn", "WILY_Charcoal", vu1 + 0.20, vu1 + 0.48, v1 - 0.32, v1 - 0.10, zf + 0.668, zf + 0.69)

    # 2 Wall-Anchored Grounded Commercial Toilet Stalls along South wall (flush against corner wall -> ZERO floating gap; Stall #2 swung 55 deg ajar showing sculpted 3D porcelain toilet!)
    st_w = 1.24
    if stall_side == "west":
        st_a = u0 + 0.040
        pil_us = (st_a + 0.075, st_a + st_w, st_a + 2.0 * st_w)
    else:
        st_b = u1 - 0.040
        pil_us = (st_b - 2.0 * st_w, st_b - st_w, st_b - 0.075)
    for idx_p, pu_p in enumerate(pil_us):
        B.box("IntFurn", "WILY_Stainless", pu_p - 0.070, pu_p + 0.070, v0 + 1.40, v0 + 1.47, zf + 0.022, zf + 0.12)
        B.box("IntFurn", "WILY_StallSlate", pu_p - 0.065, pu_p + 0.065, v0 + 1.406, v0 + 1.464, zf + 0.128, zf + 1.98)
        # Side wall-return divider panel anchored flush to South wall (skip outer wall-mounted pilaster divider if flush to side wall!)
        if not ((stall_side == "west" and idx_p == 0) or (stall_side == "east" and idx_p == 2)):
            B.box("IntFurn", "WILY_StallSlate", pu_p - 0.018, pu_p + 0.018, v0 + 0.040, v0 + 1.394, zf + 0.28, zf + 1.92)
    B.box("IntFurn", "WILY_Stainless", pil_us[0] - 0.075, pil_us[-1] + 0.075, v0 + 1.402, v0 + 1.468, zf + 1.988, zf + 2.035)
    for idx_t in range(2):
        tu0 = pil_us[idx_t] + 0.078
        tu1 = pil_us[idx_t + 1] - 0.078
        if idx_t == 0:
            # Closed left stall door + latch
            B.box("IntFurn", "WILY_StallSlate", tu0, tu1, v0 + 1.418, v0 + 1.452, zf + 0.28, zf + 1.92)
            B.box("IntFurn", "WILY_Stainless", tu1 - 0.10, tu1 - 0.02, v0 + 1.460, v0 + 1.482, zf + 1.04, zf + 1.12)
        else:
            # Ajar right stall door swung 58 deg inward revealing full 3D porcelain toilet, tank, flush lever & TP roll!
            dw = tu1 - tu0
            ang = math.radians(-58.0)
            ca, sa = math.cos(ang), math.sin(ang)
            hx, hy = tu0, v0 + 1.435
            pts_d = [
                (hx, hy - 0.016),
                (hx + dw * ca, hy + dw * sa - 0.016),
                (hx + dw * ca - 0.032 * sa, hy + dw * sa + 0.032 * ca),
                (hx - 0.032 * sa, hy + 0.032 * ca),
            ]
            B.prism("IntFurn", "WILY_StallSlate", pts_d, zf + 0.28, zf + 1.92)
        tc_u = 0.5 * (tu0 + tu1)
        # Sculpted 3D porcelain toilet: pedestal base, oval bowl, raised rim/seat, rear cistern tank, chrome flush lever & TP dispenser!
        B.cyl("IntFurn", "WILY_Porcelain", tc_u, v0 + 0.44, zf + 0.022, zf + 0.36, 0.15, segs=20)
        B.ellipsoid("IntFurn", "WILY_Porcelain", tc_u, v0 + 0.48, zf + 0.38, 0.19, 0.24, 0.06, u_segs=16, v_rings=6, ruffle=0.0, seed=0)
        B.box("IntFurn", "WILY_Porcelain", tc_u - 0.20, tc_u + 0.20, v0 + 0.056, v0 + 0.24, zf + 0.44, zf + 0.84)
        B.rod("IntFurn", "WILY_Stainless", (tc_u - 0.14, v0 + 0.25, zf + 0.78), (tc_u - 0.22, v0 + 0.25, zf + 0.78), 0.010, 0.010, segs=8)
        B.cyl("IntFurn", "WILY_Stainless", pil_us[idx_t] + 0.06, v0 + 0.68, zf + 0.66, zf + 0.80, 0.062, segs=16)

    # Walk-In Tiled Community Shower Enclosure (anchored flush to opposite South corner w/ raised porcelain curb, slate divider, chrome drain, valve & showerhead!)
    if with_showers:
        if stall_side == "west":
            sh_u0, sh_u1 = pil_us[-1] + 0.18, u1 - 0.040
            div_u = sh_u0
        else:
            sh_u0, sh_u1 = u0 + 0.040, pil_us[0] - 0.18
            div_u = sh_u1 - 0.036
        if sh_u1 - sh_u0 > 0.90:
            sh_c = 0.5 * (sh_u0 + sh_u1)
            B.box("IntFurn", "WILY_Porcelain", sh_u0, sh_u1, v0 + 0.040, v0 + 1.38, zf + 0.022, zf + 0.11)
            B.box("IntFurn", "WILY_StallSlate", div_u, div_u + 0.036, v0 + 0.040, v0 + 1.38, zf + 0.118, zf + 2.02)
            B.rod("IntFurn", "WILY_Stainless", (sh_u0 + 0.04, v0 + 1.35, zf + 1.98), (sh_u1 - 0.04, v0 + 1.35, zf + 1.98), 0.014, 0.014, segs=10)
            B.cyl("IntFurn", "WILY_Stainless", sh_c, v0 + 0.68, zf + 0.112, zf + 0.122, 0.060, segs=16)
            B.rod("IntFurn", "WILY_Stainless", (sh_c, v0 + 0.05, zf + 2.02), (sh_c, v0 + 0.30, zf + 1.92), 0.012, 0.012, segs=10)
            B.cyl("IntFurn", "WILY_Stainless", sh_c, v0 + 0.30, zf + 1.86, zf + 1.92, 0.062, segs=16)
            B.cyl("IntFurn", "WILY_Stainless", sh_c, v0 + 0.055, zf + 1.16, zf + 1.24, 0.048, segs=16)
    # 2 bright visible ceiling troffers inside every bathroom!
    add_ceiling_fixture(B, 0.5 * (u0 + u1), v0 + 0.32 * (v1 - v0), zc, style="troffer")
    add_ceiling_fixture(B, 0.5 * (u0 + u1), v0 + 0.72 * (v1 - v0), zc, style="troffer")


# ---------------------------------------------------------------------------
# Build Complete 1958 Mid-Century Exterior Shell (Exact 72-Vertex GIS FID 290!)
# ---------------------------------------------------------------------------
def wing_bay_centers(v_st):
    """Exact 24 residential room bay centers matching April 2026 GSV (2 + [Stair] + 10 + [Stair] + 10 + [Stair] + 2)!"""
    s0, s1, s2 = v_st
    bays = [s0 - 7.35, s0 - 3.95]
    for k in range(10):
        bays.append((s0 + 4.78) + k * 3.84)
    for k in range(10):
        bays.append((s1 + 4.78) + k * 3.84)
    bays.extend([s2 + 3.85, s2 + 7.15])
    return bays


def build_exterior(B):
    # =========================================================================
    # 1. WEST & EAST 3-STORY + DAYLIT LOWER-LEVEL RESIDENTIAL WINGS (Z = -1.15 .. +10.12 m)
    # =========================================================================
    for side, u_out, u_in, v_s, v_n, v_sts, sgn_out, sgn_in in [
        ("west", U_WW_OUT, U_WW_IN, V_WS, V_WN, V_ST_W, -1, +1),
        ("east", U_EW_OUT, U_EW_IN, V_ES, V_EN, V_ST_E, +1, -1),
    ]:
        bays = wing_bay_centers(v_sts)
        u_lo_w = min(u_out, u_in) + WALL_T
        u_hi_w = max(u_out, u_in) - WALL_T
        u_mid_w = 0.5 * (u_lo_w + u_hi_w)
        # Stairwell flights stop strictly clear of corridor partition wall & corridor floor!
        u_corr_edge = (u_mid_w - 1.12 - 0.17) if side == "west" else (u_mid_w + 1.12 + 0.17)

        # 1a. Outer Long Facade (Martin Jischke Dr on West / East Service Drive on East)
        out_ops = []
        for vc in v_sts:
            add_stairwell_tower_ext_and_stairs(B, u_out, sgn_out, vc, out_ops, u_corr_edge)
        for bv in bays:
            for za, zb, has_coral in WIN_BANDS_WING:
                cz = (za - 0.78, za - 0.06) if has_coral else None
                add_wiley_window(B, "V", u_out, sgn_out, bv - 0.82, bv + 0.82, za, zb, out_ops, coral_z=cz, louvers=3)
        add_punched_ext_wall(B, "V", u_out, v_s, v_n, Z_G_BOT, Z_ROOF_WING - 0.12, sgn_out, out_ops, pl_lo=0.42, pl_hi=0.42)
        st_gaps = [(vc - STAIR_HW - 0.04, vc + STAIR_HW + 0.04) for vc in v_sts]
        add_stringcourses(B, "V", u_out, sgn_out, v_s + 0.04, v_n - 0.04, gaps=st_gaps, top_z=Z_ROOF_WING)

        # 1b. Inner Courtyard Long Facade (skip Ground/1F windows where SW/SE & NW/NE links attach; punch interior portals!)
        in_ops = []
        # Wide interior corridor openings into South & North Links on Ground & 1F
        for lv_a, lv_b in ((-27.60, -25.20), (13.80, 16.20)):
            in_ops.append((lv_a, lv_b, Z_F0 + 0.01, Z_C0 - 0.04))
            in_ops.append((lv_a, lv_b, Z_F1 + 0.01, Z_C1 - 0.08))
        for bv in bays:
            in_link = (V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8)
            for idx_w, (za, zb, has_coral) in enumerate(WIN_BANDS_WING):
                if in_link and idx_w <= 1:
                    continue  # strictly behind 1-story enclosed link!
                if has_coral:
                    cz_lo = max(za - 0.78, Z_ROOF_LK + 0.04) if (in_link and idx_w == 2) else (za - 0.78)
                    cz = (cz_lo, za - 0.06)
                else:
                    cz = None
                add_wiley_window(B, "V", u_in, sgn_in, bv - 0.82, bv + 0.82, za, zb, in_ops, coral_z=cz, louvers=3)
        add_punched_ext_wall(B, "V", u_in, v_s, v_n, Z_G_BOT, Z_ROOF_WING - 0.12, sgn_in, in_ops, pl_lo=0.42, pl_hi=0.42)
        add_stringcourses(B, "V", u_in, sgn_in, v_s + 0.04, v_n - 0.04,
                          gaps=[(V_LKS_0 - 0.04, V_LKS_1 + 0.04), (V_LKN_0 - 0.04, V_LKN_1 + 0.04)], top_z=Z_ROOF_WING)

        # 1c. South End Facade (2 Symmetric Vertical Window Columns across all 4 tiers — sv_04 & sv_05!)
        u_lo, u_hi = min(u_out, u_in), max(u_out, u_in)
        u_end_wins = (u_lo + 3.45, u_hi - 3.45)
        s_ops = []
        for wu in u_end_wins:
            for za, zb, has_coral in WIN_BANDS_WING:
                cz = (za - 0.78, za - 0.06) if has_coral else None
                add_wiley_window(B, "U", v_s, -1, wu - 0.82, wu + 0.82, za, zb, s_ops, coral_z=cz, louvers=3)
        add_punched_ext_wall(B, "U", v_s, u_lo + EXT_T + 0.008, u_hi - EXT_T - 0.008, Z_G_BOT, Z_ROOF_WING - 0.12, -1, s_ops, pl_lo=0.12, pl_hi=0.12)
        add_stringcourses(B, "U", v_s, -1, u_lo + 0.08, u_hi - 0.08, top_z=Z_ROOF_WING, cop_inset=0.34)

        # 1d. North End Facade (East Wing full 4 tiers; West Wing upper 2F & 3F above 5.53m NW Tarkington Link + Ground/1F portal!)
        n_ops = []
        if side == "west":
            # Open corridor portal into NW Tarkington Connecting Pavilion on Ground & 1F
            n_ops.append((-37.65, -35.45, Z_F0 + 0.01, Z_C0 - 0.04))
            n_ops.append((-37.65, -35.45, Z_F1 + 0.01, Z_C1 - 0.08))
            for wu in u_end_wins:
                # 2F window starts cleanly above 5.53 m NW Tarkington Pavilion roof; 3F has full coral spandrel!
                add_wiley_window(B, "U", v_n, +1, wu - 0.82, wu + 0.82, 5.66, 6.96, n_ops, coral_z=None, louvers=3)
                add_wiley_window(B, "U", v_n, +1, wu - 0.82, wu + 0.82, 8.06, 9.74, n_ops, coral_z=(7.28, 8.00), louvers=3)
        else:
            for wu in u_end_wins:
                for za, zb, has_coral in WIN_BANDS_WING:
                    cz = (za - 0.78, za - 0.06) if has_coral else None
                    add_wiley_window(B, "U", v_n, +1, wu - 0.82, wu + 0.82, za, zb, n_ops, coral_z=cz, louvers=3)
        add_punched_ext_wall(B, "U", v_n, u_lo + EXT_T + 0.008, u_hi - EXT_T - 0.008, Z_G_BOT, Z_ROOF_WING - 0.12, +1, n_ops, pl_lo=0.12, pl_hi=0.12)
        if side == "east":
            add_stringcourses(B, "U", v_n, +1, u_lo + 0.08, u_hi - 0.08, top_z=Z_ROOF_WING, cop_inset=0.34)
        else:
            # West Wing North face only has upper stringcourse (7.14m) & roof coping above NW link!
            B.box("ExtTrim", "WILY_LimestoneTrim", u_lo + 0.08, u_hi - 0.08, v_n + 0.010, v_n + 0.052, 7.14 - 0.055, 7.14 + 0.055)
            B.box("ExtTrim", "WILY_LimestoneTrim", u_lo + 0.42, u_hi - 0.42, v_n - EXT_T - 0.02, v_n + 0.068, Z_ROOF_WING - 0.11, Z_ROOF_WING + 0.02)

        # 1e. Light-Gray Flat EPDM Roof Membrane + Twin Rooftop Mechanical Exhaust Penthouses (esri_z19_wiley.jpg + LiDAR 10.98m!)
        B.box("ExtRoof", "WILY_RoofMembrane", u_lo + EXT_T + 0.04, u_hi - EXT_T - 0.04, v_s + EXT_T + 0.04, v_n - EXT_T - 0.04, Z_ROOF_WING - 0.18, Z_ROOF_WING - 0.08)
        um_r = 0.5 * (u_lo + u_hi)
        for pv in (-42.5, 4.5):
            B.box("ExtRoof", "WILY_GalvSteel", um_r - 2.10, um_r + 2.10, pv - 2.40, pv + 2.40, Z_ROOF_WING - 0.07, Z_ROOF_WING + 0.84)
            B.box("ExtTrim", "WILY_LimestoneTrim", um_r - 2.18, um_r + 2.18, pv - 2.48, pv + 2.48, Z_ROOF_WING + 0.85, Z_ROOF_WING + 0.94)
        for vent_v in (-53.0, -24.0, 22.0, 42.0):
            B.cyl("ExtTrim", "WILY_GalvSteel", um_r, vent_v, Z_ROOF_WING - 0.07, Z_ROOF_WING + 0.45, 0.36, segs=16)
            B.cyl("ExtTrim", "WILY_Aluminum", um_r, vent_v, Z_ROOF_WING + 0.46, Z_ROOF_WING + 0.58, 0.46, segs=16)

    # =========================================================================
    # 2. NW ALL-LIMESTONE TARKINGTON CONNECTING PAVILION (U=-45.12..-30.48, V=+47.60..+59.60, Z=5.53m, sv_01!)
    # =========================================================================
    nw_bands = ((Z_F0 + 0.012, Z_C0 - 0.010), (Z_F1 + 0.012, Z_ROOF_NW - 0.42))
    # West Facade (Martin Jischke Dr): central 3-bay glazed vestibule + 2+2 stacked awning windows in 100% smooth buff limestone!
    nww_ops = []
    # Central glazed vestibule opening V = +51.60 .. +55.60
    nww_ops.append((51.60, 55.60, Z_F1, 4.86))
    for wv in (48.95, 50.45, 56.75, 58.25):
        add_wiley_window(B, "V", U_NW_OUT, -1, wv - 0.54, wv + 0.54, 0.22, 1.38, nww_ops, coral_z=None, louvers=3)
        add_wiley_window(B, "V", U_NW_OUT, -1, wv - 0.54, wv + 0.54, 2.75, 4.35, nww_ops, coral_z=None, louvers=3)
    add_punched_ext_wall(B, "V", U_NW_OUT, V_WN + 0.02, V_NW_N, Z_G_BOT, Z_ROOF_NW - 0.12, -1, nww_ops,
                         ext_mat="WILY_Limestone", base_mat="WILY_Limestone", floor_bands=nw_bands, pl_lo=0.40, pl_hi=0.40)
    # 3-bay aluminum glazed vestibule + double doors + concrete steps on NW Pavilion West face (sv_01!)
    cw_nw = U_NW_OUT + 0.12
    for mv in (51.64, 52.93, 54.27, 55.56):
        B.box("ExtTrim", "WILY_Aluminum", cw_nw - 0.044, cw_nw + 0.044, mv - 0.032, mv + 0.032, Z_F1 + 0.01, 4.85)
    for tz in (Z_F1 + 0.04, Z_F1 + 2.22, 4.82):
        for ba, bb in ((51.68, 52.89), (52.97, 54.23), (54.31, 55.52)):
            B.box("ExtTrim", "WILY_Aluminum", cw_nw - 0.04, cw_nw + 0.04, ba, bb, tz - 0.028, tz + 0.028)
    for ba, bb in ((51.68, 52.89), (54.31, 55.52)):
        B.box("ExtGlass", "WILY_Glass", cw_nw - 0.002, cw_nw + 0.002, ba, bb, Z_F1 + 0.076, Z_F1 + 2.18)
        B.box("ExtGlass", "WILY_Glass", cw_nw - 0.002, cw_nw + 0.002, ba, bb, Z_F1 + 2.26, 4.78)
    B.box("ExtGlass", "WILY_Glass", cw_nw - 0.002, cw_nw + 0.002, 52.97, 54.23, Z_F1 + 2.26, 4.78)
    for la, lb in ((52.98, 53.59), (53.61, 54.22)):
        B.box("ExtTrim", "WILY_WhiteDoor", cw_nw - 0.025, cw_nw + 0.025, la, lb, Z_F1 + 0.074, Z_F1 + 0.56)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_nw - 0.025, cw_nw + 0.025, la, lb, Z_F1 + 2.04, Z_F1 + 2.18)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_nw - 0.025, cw_nw + 0.025, la, la + 0.08, Z_F1 + 0.568, Z_F1 + 2.032)
        B.box("ExtTrim", "WILY_WhiteDoor", cw_nw - 0.025, cw_nw + 0.025, lb - 0.08, lb, Z_F1 + 0.568, Z_F1 + 2.032)
        B.box("ExtGlass", "WILY_Glass", cw_nw - 0.002, cw_nw + 0.002, la + 0.088, lb - 0.088, Z_F1 + 0.576, Z_F1 + 2.024)
    for v in (53.55,53.65):
        B.cyl("ExtTrim","WILY_DarkBronze",cw_nw-.111,v,2.45,2.99,.017,segs=12)
        for z in (2.477,2.963):
            B.rod("ExtTrim","WILY_DarkBronze",(cw_nw-.109,v,z),(cw_nw-.026,v,z),.012,.012)
    # Wide concrete entry steps + twin tubular stainless handrails into NW Tarkington Pavilion (sv_01!)
    B.box("ExtTrim", "WILY_Concrete", U_NW_OUT - 0.85, U_NW_OUT - 0.012, 51.40, 55.80, 0.00, Z_F1 - 0.03)
    for sk in range(6):
        su1 = U_NW_OUT - 0.85 - sk * 0.28 - 0.008
        B.box("ExtTrim", "WILY_Concrete", su1 - 0.27, su1, 51.40, 55.80, 0.00, (Z_F1 - 0.03) * (6 - sk) / 7.0)
    for a in (51.135, 55.81):
        B.box("ExtTrim","WILY_Limestone",U_NW_OUT-2.65,U_NW_OUT-.025,a,a+.255,0,1.607)
        B.box("ExtTrim","WILY_Concrete",U_NW_OUT-2.69,U_NW_OUT-.014,a-.009,a+.264,1.615,1.703)
    for rv_nw in (51.52, 55.68):
        entrance_rails(B,U_NW_OUT-.72,U_NW_OUT-2.42,rv_nw)
        B.rod("ExtTrim", "WILY_Stainless", (U_NW_OUT - 0.72, rv_nw, Z_F1 + 0.88), (U_NW_OUT - 2.42, rv_nw, 0.92), 0.020, 0.020, segs=10)
        B.cyl("ExtTrim", "WILY_Stainless", U_NW_OUT - 0.72, rv_nw, Z_F1 - 0.02, Z_F1 + 0.88, 0.018, segs=10)
        B.cyl("ExtTrim", "WILY_Stainless", U_NW_OUT - 2.42, rv_nw, 0.008, 0.92, 0.018, segs=10)
    # East, North & short South cheek of NW Pavilion (100% smooth limestone!)
    nwe_ops = []
    for wv in (49.6, 53.6, 57.6):
        add_wiley_window(B, "V", U_WW_IN, +1, wv - 0.72, wv + 0.72, 0.22, 1.38, nwe_ops, coral_z=None, louvers=3)
        add_wiley_window(B, "V", U_WW_IN, +1, wv - 0.72, wv + 0.72, 2.75, 4.35, nwe_ops, coral_z=None, louvers=3)
    add_punched_ext_wall(B, "V", U_WW_IN, V_WN + 0.02, V_NW_N, Z_G_BOT, Z_ROOF_NW - 0.12, +1, nwe_ops,
                         ext_mat="WILY_Limestone", base_mat="WILY_Limestone", floor_bands=nw_bands, pl_lo=0.40, pl_hi=0.40)
    nwn_ops = []
    for wu in (-42.2, -37.8, -33.4):
        add_wiley_window(B, "U", V_NW_N, +1, wu - 0.75, wu + 0.75, 2.75, 4.35, nwn_ops, coral_z=None, louvers=3)
    add_punched_ext_wall(B, "U", V_NW_N, U_NW_OUT + EXT_T + 0.008, U_WW_IN - EXT_T - 0.008, Z_G_BOT, Z_ROOF_NW - 0.12, +1, nwn_ops,
                         ext_mat="WILY_Limestone", base_mat="WILY_Limestone", floor_bands=nw_bands, pl_lo=0.12, pl_hi=0.12)
    add_punched_ext_wall(B, "U", V_WN + 0.02, U_NW_OUT + EXT_T + 0.008, U_WW_OUT - 0.008, Z_G_BOT, Z_ROOF_NW - 0.12, -1, [],
                         ext_mat="WILY_Limestone", base_mat="WILY_Limestone", floor_bands=nw_bands, pl_lo=0.12, pl_hi=0.04)
    # Limestone roof coping & flat membrane on NW Pavilion (Z = 5.53 m!)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_NW_OUT - 0.06, U_WW_IN + 0.06, V_NW_N - 0.34, V_NW_N + 0.06, Z_ROOF_NW - 0.11, Z_ROOF_NW + 0.02)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_NW_OUT - 0.06, U_NW_OUT + 0.34, V_WN + 0.04, V_NW_N - 0.36, Z_ROOF_NW - 0.11, Z_ROOF_NW + 0.02)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_WW_IN - 0.34, U_WW_IN + 0.06, V_WN + 0.04, V_NW_N - 0.36, Z_ROOF_NW - 0.11, Z_ROOF_NW + 0.02)
    B.box("ExtRoof", "WILY_RoofMembrane", U_NW_OUT + 0.36, U_WW_IN - 0.36, V_WN + 0.04, V_NW_N - 0.36, Z_ROOF_NW - 0.18, Z_ROOF_NW - 0.08)

    # =========================================================================
    # 3. CENTRAL COMMONS BLOCK (U=-18.33..+18.85, V=-29.44..+18.70, Z=5.68 m) & NORTH SERVICE BUMPOUT (Z=4.14 m)
    # =========================================================================
    cc_bands = ((Z_F0 + 0.012, Z_C0 - 0.010), (Z_F1 + 0.012, Z_C1_CC - 0.010))
    # 3a. South Grand Lounge Facade (9 panoramic coral-spandrel bays + lower Pot N' Derby windows + projecting limestone cornice!)
    ccs_ops = []
    for k in range(9):
        cu = -15.45 + k * 3.88
        add_wiley_window(B, "U", V_CC_S, -1, cu - 1.38, cu + 1.38, 0.20, 1.38, ccs_ops, coral_z=None, louvers=3)
        add_wiley_window(B, "U", V_CC_S, -1, cu - 1.38, cu + 1.38, 2.54, 4.98, ccs_ops, coral_z=(1.72, 2.46), louvers=4)
    add_punched_ext_wall(B, "U", V_CC_S, U_CC_W + EXT_T + 0.008, U_CC_E - EXT_T - 0.008, Z_G_BOT, Z_ROOF_CC - 0.30, -1, ccs_ops, floor_bands=cc_bands, pl_lo=0.12, pl_hi=0.12)
    # Iconic projecting pale Indiana limestone horizontal cornice slab above South Lounge (official_wiley_hero_purdue_housing.jpg!)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_CC_W - 0.04, U_CC_E + 0.04, V_CC_S - 0.56, V_CC_S + 0.34, Z_ROOF_CC - 0.28, Z_ROOF_CC + 0.02)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_CC_W + 0.06, U_CC_E - 0.06, V_CC_S - 0.052, V_CC_S - 0.010, 1.52, 1.64)

    # 3b. North Parking-Court Facade (V = +18.70) + North Service/Entry Bumpout (U=-4.00..+10.35, V=+18.70..+22.63, Z=4.14 m)
    ccn_ops = []
    for cu in (-15.2, -11.4, -7.6, 13.4, 16.2):
        add_wiley_window(B, "U", V_CC_N, +1, cu - 1.10, cu + 1.10, 0.20, 1.38, ccn_ops, coral_z=None, louvers=3)
        add_wiley_window(B, "U", V_CC_N, +1, cu - 1.10, cu + 1.10, 2.54, 4.88, ccn_ops, coral_z=(1.72, 2.46), louvers=4)
    add_punched_ext_wall(B, "U", V_CC_N, U_CC_W + EXT_T + 0.008, U_CC_E - EXT_T - 0.008, Z_G_BOT, Z_ROOF_CC - 0.30, +1, ccn_ops, floor_bands=cc_bands, pl_lo=0.12, pl_hi=0.12)
    B.box("ExtTrim", "WILY_LimestoneTrim", U_CC_W - 0.04, U_CC_E + 0.04, V_CC_N - 0.34, V_CC_N + 0.24, Z_ROOF_CC - 0.28, Z_ROOF_CC + 0.02)
    # North Service / Receiving Entry Bumpout (Z = 0.00..4.14 m, hollow furnished Receiving & Package Room matching LiDAR 4.14 m!)
    nb_u0, nb_u1, nb_v0, nb_v1 = -4.00, 10.35, V_CC_N + 0.012, 22.63
    service_pairs = ((-2.40,-.40),(2.20,4.20),(6.40,8.40))
    service_openings = [(a+.06,b-.06,0,2.32) for a,b in service_pairs]
    nb_bands = ((0.02, 3.68),)
    add_punched_ext_wall(B, "U", nb_v1, nb_u0 + EXT_T + 0.008, nb_u1 - EXT_T - 0.008, 0.00, Z_ROOF_NBUMP - 0.14, +1, service_openings, floor_bands=nb_bands, pl_lo=0.12, pl_hi=0.12)
    add_punched_ext_wall(B, "V", nb_u0, nb_v0, nb_v1, 0.00, Z_ROOF_NBUMP - 0.14, -1, [], floor_bands=nb_bands, pl_lo=0.04, pl_hi=0.40)
    add_punched_ext_wall(B, "V", nb_u1, nb_v0, nb_v1, 0.00, Z_ROOF_NBUMP - 0.14, +1, [], floor_bands=nb_bands, pl_lo=0.04, pl_hi=0.40)
    B.box("ExtTrim", "WILY_LimestoneTrim", nb_u0 - 0.06, nb_u1 + 0.06, nb_v0, nb_v1 + 0.06, Z_ROOF_NBUMP - 0.13, Z_ROOF_NBUMP + 0.02)
    B.box("ExtRoof", "WILY_RoofMembrane", nb_u0 + 0.34, nb_u1 - 0.34, nb_v0 + 0.10, nb_v1 - 0.34, Z_ROOF_NBUMP - 0.02, Z_ROOF_NBUMP + 0.01)
    # Interior slab, ceiling, plaster South liner & stocked parcel racks inside North Service Bumpout!
    B.box("IntFloor", "WILY_Concrete", nb_u0 + WALL_T, nb_u1 - WALL_T, nb_v0 + 0.04, nb_v1 - WALL_T, 0.00, 0.03)
    B.box("IntCeil", "WILY_CeilingWhite", nb_u0 + WALL_T, nb_u1 - WALL_T, nb_v0 + 0.04, nb_v1 - WALL_T, 3.68, 3.72)
    B.box("IntWall", "WILY_Plaster", nb_u0 + WALL_T + 0.01, nb_u1 - WALL_T - 0.01, nb_v0 + 0.01, nb_v0 + 0.04, 0.04, 3.67)
    for rk_u in (-2.2, 2.2, 6.8):
        for lu in (rk_u - 1.35, rk_u + 1.35):
            for lv in (nb_v0 + 0.25, nb_v0 + 0.85):
                B.cyl("IntFurn", "WILY_GalvSteel", lu, lv, 0.04, 2.05, 0.020, segs=8)
        for sz in (0.18, 0.86, 1.54):
            B.box("IntFurn", "WILY_GalvSteel", rk_u - 1.38, rk_u + 1.38, nb_v0 + 0.22, nb_v0 + 0.88, sz, sz + 0.03)
            B.box("IntFurn", "WILY_KraftBox", rk_u - 1.15, rk_u - 0.30, nb_v0 + 0.28, nb_v0 + 0.80, sz + 0.038, sz + 0.48)
            B.box("IntFurn", "WILY_KraftBox", rk_u + 0.05, rk_u + 0.95, nb_v0 + 0.28, nb_v0 + 0.80, sz + 0.038, sz + 0.42)
    # Sorting table & 2 ceiling troffers inside North Bumpout
    B.box("IntFurn", "WILY_Oak", 1.80, 4.40, 20.60, 21.40, 0.82, 0.87)
    for lu in (1.95, 4.25):
        for lv in (20.72, 21.28):
            B.cyl("IntFurn", "WILY_Charcoal", lu, lv, 0.04, 0.812, 0.024, segs=10)
    add_ceiling_fixture(B, -0.50, 20.70, 3.68, style="troffer")
    add_ceiling_fixture(B,  6.20, 20.70, 3.68, style="troffer")
    # Articulated double service doors w/ limestone lintels, center stiles, vision lites & stainless push bars on North Bumpout face!
    for du0, du1 in service_pairs:
        for x in (du0+.066,du1-.091):
            B.box("ExtTrim","WILY_Aluminum",x,x+.025,nb_v1-WALL_T+.009,nb_v1-.010,.04,2.31)
        B.box("ExtTrim","WILY_Aluminum",du0+.10,du1-.10,nb_v1-WALL_T+.009,nb_v1-.010,2.281,2.307)
        dm = 0.5 * (du0 + du1)
        B.box("ExtTrim", "WILY_LimestoneTrim", du0 - 0.10, du1 + 0.10, nb_v1 + 0.008, nb_v1 + 0.08, 2.39, 2.54)
        B.box("ExtTrim", "WILY_Aluminum", du0, du0 + 0.06, nb_v1 + 0.008, nb_v1 + 0.065, 0.02, 2.38)
        B.box("ExtTrim", "WILY_Aluminum", du1 - 0.06, du1, nb_v1 + 0.008, nb_v1 + 0.065, 0.02, 2.38)
        B.box("ExtTrim", "WILY_Aluminum", du0 + 0.068, du1 - 0.068, nb_v1 + 0.008, nb_v1 + 0.065, 2.32, 2.38)
        for la, lb in ((du0 + 0.072, dm - 0.012), (dm + 0.012, du1 - 0.072)):
            B.box("ExtTrim", "WILY_DarkBronze", la, lb, nb_v1 + 0.012, nb_v1 + 0.056, 0.04, 2.31)
            B.box("ExtTrim", "WILY_Aluminum", la + 0.14, lb - 0.14, nb_v1 + 0.062, nb_v1 + 0.074, 1.38, 2.08)
            B.box("ExtTrim", "WILY_MonitorScreen", la + 0.18, lb - 0.18, nb_v1 + 0.078, nb_v1 + 0.084, 1.42, 2.04)
            B.rod("ExtTrim", "WILY_Stainless", (la + 0.12, nb_v1 + 0.082, 1.02), (lb - 0.12, nb_v1 + 0.082, 1.02), 0.012, 0.012, segs=10)

    # 3c. West & East Inner Courtyard Walls of Central Commons (U_CC_W, U_CC_E, punching open portals into all 4 links!)
    for cc_u, cc_sgn in ((U_CC_W, -1), (U_CC_E, +1)):
        ccw_ops = [
            (-27.60, -25.20, Z_F0 + 0.01, Z_C0 - 0.04),
            (-27.60, -25.20, Z_F1 + 0.01, 4.60),
            (13.80, 16.20, Z_F0 + 0.01, Z_C0 - 0.04),
            (13.80, 16.20, Z_F1 + 0.01, 4.60),
        ]
        # 6 balanced inner-courtyard panoramic windows strictly clear of V=4.10 & V=11.40 interior partitions!
        for cv_w in (-19.80, -15.00, -10.20, -5.40, -0.40, 7.80):
            add_wiley_window(B, "V", cc_u, cc_sgn, cv_w - 1.32, cv_w + 1.32, 0.20, 1.38, ccw_ops, coral_z=None, louvers=3)
            add_wiley_window(B, "V", cc_u, cc_sgn, cv_w - 1.32, cv_w + 1.32, 2.54, 4.88, ccw_ops, coral_z=(1.72, 2.46), louvers=4)
        add_punched_ext_wall(B, "V", cc_u, V_CC_S, V_CC_N, Z_G_BOT, Z_ROOF_CC - 0.30, cc_sgn, ccw_ops, floor_bands=cc_bands, pl_lo=0.40, pl_hi=0.40)
        cp_a, cp_b = (cc_u - 0.24, cc_u + 0.34) if cc_sgn < 0 else (cc_u - 0.34, cc_u + 0.24)
        B.box("ExtTrim", "WILY_LimestoneTrim", cp_a, cp_b, V_CC_S + 0.36, V_CC_N - 0.36, Z_ROOF_CC - 0.28, Z_ROOF_CC + 0.02)

    # Central Commons Light-Gray EPDM Roof + Rooftop HVAC Units & Exhaust Stacks (esri_z19_wiley.jpg + LiDAR 6.8–7.6 m!)
    B.box("ExtRoof", "WILY_RoofMembrane", U_CC_W + 0.36, U_CC_E - 0.36, V_CC_S + 0.36, V_CC_N - 0.36, Z_ROOF_CC - 0.22, Z_ROOF_CC - 0.10)
    # 2 Rooftop Mechanical Units + twin exhaust curbs matching Esri aerial
    B.box("ExtRoof", "WILY_GalvSteel", -6.20, 4.40, -18.50, -13.20, Z_ROOF_CC - 0.09, Z_ROOF_CC + 1.55)
    B.box("ExtTrim", "WILY_DarkBronze", -5.80, 4.00, -18.56, -18.51, Z_ROOF_CC + 0.22, Z_ROOF_CC + 1.32)
    B.box("ExtRoof", "WILY_GalvSteel", 5.20, 11.40, 2.50, 7.80, Z_ROOF_CC - 0.09, Z_ROOF_CC + 1.25)
    for xu, xv in ((-10.5, -5.0), (-10.5, 4.0), (1.0, 9.5)):
        B.cyl("ExtTrim", "WILY_GalvSteel", xu, xv, Z_ROOF_CC - 0.09, Z_ROOF_CC + 0.65, 0.42, segs=16)

    # =========================================================================
    # 4. FOUR ENCLOSED CONNECTING LINKS (SE & SW HERO MAIN ENTRIES + NE & NW LINKS, Z = 5.18 m!)
    # =========================================================================
    lk_bands = ((Z_F0 + 0.012, Z_C0 - 0.010), (Z_F1 + 0.012, Z_ROOF_LK - 0.36))
    # 4a. SE & SW Hero Glazed Main Entry Links (official_wiley_hero_purdue_housing.jpg!)
    for lk_u0, lk_u1 in ((U_WW_IN + 0.012, U_CC_W - 0.012), (U_CC_E + 0.012, U_EW_IN - 0.012)):
        um_l = 0.5 * (lk_u0 + lk_u1)
        # Smooth buff Indiana limestone South & North portal walls framing 3-bay full-height aluminum glass curtain wall!
        for lv_face, lsgn, is_entry in ((V_LKS_0, -1, True), (V_LKS_1, +1, False)):
            l_ops = [(um_l - 2.65, um_l + 2.65, Z_F1, 4.72)]
            add_punched_ext_wall(B, "U", lv_face, lk_u0, lk_u1, Z_G_BOT, Z_ROOF_LK - 0.14, lsgn, l_ops,
                                 ext_mat="WILY_Limestone", base_mat="WILY_Limestone", floor_bands=lk_bands)
            c_l = lv_face + 0.12 if lsgn < 0 else lv_face - 0.12
            # 3-bay silver-aluminum curtain wall (exact proportions of official_wiley_hero_purdue_housing.jpg!)
            m_us = (um_l - 2.62, um_l - 0.90, um_l + 0.90, um_l + 2.62)
            for mu in m_us:
                B.box("ExtTrim", "WILY_Aluminum", mu - 0.036, mu + 0.036, c_l - 0.045, c_l + 0.045, Z_F1, 4.71)
            for tz in (Z_F1 + 0.03, Z_F1 + 2.18, 4.68):
                for b0, b1 in ((m_us[0] + 0.04, m_us[1] - 0.04), (m_us[1] + 0.04, m_us[2] - 0.04), (m_us[2] + 0.04, m_us[3] - 0.04)):
                    B.box("ExtTrim", "WILY_Aluminum", b0, b1, c_l - 0.042, c_l + 0.042, tz - 0.030, tz + 0.030)
            # Clear glass across left/right bays + upper transoms
            for b0, b1 in ((m_us[0] + 0.044, m_us[1] - 0.044), (m_us[2] + 0.044, m_us[3] - 0.044)):
                B.box("ExtGlass", "WILY_Glass", b0, b1, c_l - 0.002, c_l + 0.002, Z_F1 + 0.068, Z_F1 + 2.14)
                B.box("ExtGlass", "WILY_Glass", b0, b1, c_l - 0.002, c_l + 0.002, Z_F1 + 2.22, 4.64)
            B.box("ExtGlass", "WILY_Glass", m_us[1] + 0.044, m_us[2] - 0.044, c_l - 0.002, c_l + 0.002, Z_F1 + 2.22, 4.64)
            if is_entry:
                # Crisp white/silver glazed double main entrance doors + packed WELCOME TO WILEY HALL / EXCALIBUR transom graphic!
                for la, lb in ((m_us[1] + 0.048, um_l - 0.014), (um_l + 0.014, m_us[2] - 0.048)):
                    B.box("ExtTrim", "WILY_WhiteDoor", la, lb, c_l - 0.026, c_l + 0.026, Z_F1 + 0.068, Z_F1 + 0.56)
                    B.box("ExtTrim", "WILY_WhiteDoor", la, lb, c_l - 0.026, c_l + 0.026, Z_F1 + 2.02, Z_F1 + 2.14)
                    B.box("ExtTrim", "WILY_WhiteDoor", la, la + 0.085, c_l - 0.026, c_l + 0.026, Z_F1 + 0.568, Z_F1 + 2.012)
                    B.box("ExtTrim", "WILY_WhiteDoor", lb - 0.085, lb, c_l - 0.026, c_l + 0.026, Z_F1 + 0.568, Z_F1 + 2.012)
                    B.box("ExtGlass", "WILY_Glass", la + 0.092, lb - 0.092, c_l - 0.002, c_l + 0.002, Z_F1 + 0.576, Z_F1 + 2.004)
                    B.rod("ExtTrim", "WILY_Stainless", (la + 0.12, c_l - 0.048, Z_F1 + 1.02), (lb - 0.12, c_l - 0.048, Z_F1 + 1.02), 0.012, 0.012, segs=10)
                # WELCOME TO WILEY HALL / EXCALIBUR Transom Sign Plaque + opaque bronze interior backing panel!
                B.uv_panel("ExtSign", "WILY_WelcomeTransom",
                           (m_us[1] + 0.07, c_l - 0.018, Z_F1 + 2.26), (m_us[2] - 0.07, c_l - 0.018, Z_F1 + 2.26),
                           (m_us[2] - 0.07, c_l - 0.018, 4.60), (m_us[1] + 0.07, c_l - 0.018, 4.60))
                B.box("ExtTrim", "WILY_DarkBronze", m_us[1] + 0.06, m_us[2] - 0.06, c_l + 0.014, c_l + 0.026, Z_F1 + 2.25, 4.61)
                # 6 wide welcoming concrete steps + stainless handrails facing South courtyard!
                B.box("ExtTrim", "WILY_Concrete", um_l - 2.60, um_l + 2.60, V_LKS_0 - 0.90, V_LKS_0 - 0.012, 0.00, Z_F1 - 0.03)
                for sk in range(6):
                    sv1 = V_LKS_0 - 0.90 - sk * 0.30 - 0.008
                    B.box("ExtTrim", "WILY_Concrete", um_l - 2.60, um_l + 2.60, sv1 - 0.29, sv1, 0.00, (Z_F1 - 0.03) * (6 - sk) / 7.0)
                for ru_r in (um_l - 2.48, um_l + 2.48):
                    entrance_rails(B,V_LKS_0-.78,V_LKS_0-2.58,ru_r, south=True)
                    B.rod("ExtTrim", "WILY_Stainless", (ru_r, V_LKS_0 - 0.78, Z_F1 + 0.88), (ru_r, V_LKS_0 - 2.58, 0.92), 0.020, 0.020, segs=10)
                    B.cyl("ExtTrim", "WILY_Stainless", ru_r, V_LKS_0 - 0.78, Z_F1 - 0.02, Z_F1 + 0.88, 0.018, segs=10)
                    B.cyl("ExtTrim", "WILY_Stainless", ru_r, V_LKS_0 - 2.58, 0.008, 0.92, 0.018, segs=10)
                # Lush manicured dark-forest-green boxwood foundation hedges in bark mulch beds flanking BOTH sides of SE & SW entry steps (official_wiley_hero_purdue_housing.jpg!)
                for bu0, bu1 in ((lk_u0 + 0.22, um_l - 2.75), (um_l + 2.75, lk_u1 - 0.22)):
                    B.box("ExtTrim", "WILY_Mulch", bu0, bu1, V_LKS_0 - 1.58, V_LKS_0 - 0.10, 0.00, 0.06)
                    n_sh = 5
                    for ks in range(n_sh):
                        su_c = bu0 + (ks + 0.5) * ((bu1 - bu0) / n_sh)
                        sv_c = V_LKS_0 - 0.84 + (0.08 if ks % 2 == 0 else -0.08)
                        h_var = 0.36 + 0.042 * ((ks * 2) % 3)
                        B.ellipsoid("ExtTrim", "WILY_ShrubBoxwood", su_c, sv_c, 0.34 + 0.04 * (ks % 2), 0.40, 0.42, h_var, u_segs=16, v_rings=10, ruffle=0.11, seed=ks * 3 + 1)
                        B.ellipsoid("ExtTrim", "WILY_Foliage", su_c + 0.12, sv_c - 0.14, 0.42 + 0.03 * (ks % 2), 0.28, 0.28, 0.26, u_segs=14, v_rings=8, ruffle=0.12, seed=ks * 5 + 2)
                        B.ellipsoid("ExtTrim", "WILY_ShrubBoxwood", su_c - 0.14, sv_c + 0.12, 0.38, 0.27, 0.26, 0.24, u_segs=14, v_rings=8, ruffle=0.11, seed=ks * 7 + 3)
                        B.ellipsoid("ExtTrim", "WILY_Foliage", su_c + 0.04, sv_c + 0.06, 0.52, 0.22, 0.22, 0.18, u_segs=12, v_rings=7, ruffle=0.12, seed=ks * 11 + 4)
            else:
                B.box("ExtGlass", "WILY_Glass", m_us[1] + 0.044, m_us[2] - 0.044, c_l - 0.002, c_l + 0.002, Z_F1 + 0.068, Z_F1 + 2.14)
        # Roof slab + silver aluminum fascia coping on South Entry Links (strictly clear of EXT_T=0.28 walls & wing spandrels!)
        B.box("ExtTrim", "WILY_Aluminum", lk_u0, lk_u1, V_LKS_0 - 0.06, V_LKS_0 + EXT_T + 0.02, Z_ROOF_LK - 0.13, Z_ROOF_LK + 0.02)
        B.box("ExtTrim", "WILY_Aluminum", lk_u0, lk_u1, V_LKS_1 - EXT_T - 0.02, V_LKS_1 + 0.06, Z_ROOF_LK - 0.13, Z_ROOF_LK + 0.02)
        B.box("ExtRoof", "WILY_RoofMembrane", lk_u0 + 0.024, lk_u1 - 0.024, V_LKS_0 + EXT_T + 0.03, V_LKS_1 - EXT_T - 0.03, Z_ROOF_LK - 0.22, Z_ROOF_LK - 0.08)

    # 4b. NE & NW Enclosed Connecting Links (V = +11.42 .. +18.66)
    for lk_u0, lk_u1 in ((U_WW_IN + 0.012, U_CC_W - 0.012), (U_CC_E + 0.012, U_EW_IN - 0.012)):
        for lv_face, lsgn in ((V_LKN_0, -1), (V_LKN_1, +1)):
            ln_ops = []
            for frac in (0.28, 0.72):
                wu = lk_u0 + frac * (lk_u1 - lk_u0)
                add_wiley_window(B, "U", lv_face, lsgn, wu - 1.65, wu + 1.65, 2.54, 4.58, ln_ops, coral_z=(1.72, 2.46), louvers=3)
            add_punched_ext_wall(B, "U", lv_face, lk_u0, lk_u1, Z_G_BOT, Z_ROOF_LK - 0.14, lsgn, ln_ops, floor_bands=lk_bands)
        B.box("ExtTrim", "WILY_LimestoneTrim", lk_u0, lk_u1, V_LKN_0 - 0.06, V_LKN_0 + EXT_T + 0.02, Z_ROOF_LK - 0.13, Z_ROOF_LK + 0.02)
        B.box("ExtTrim", "WILY_LimestoneTrim", lk_u0, lk_u1, V_LKN_1 - EXT_T - 0.02, V_LKN_1 + 0.06, Z_ROOF_LK - 0.13, Z_ROOF_LK + 0.02)
        B.box("ExtRoof", "WILY_RoofMembrane", lk_u0 + 0.024, lk_u1 - 0.024, V_LKN_0 + EXT_T + 0.03, V_LKN_1 - EXT_T - 0.03, Z_ROOF_LK - 0.22, Z_ROOF_LK - 0.08)


# ---------------------------------------------------------------------------
# Build Complete 4-Level Walkable Interior (Lower Level + 1F, 2F, 3F!)
# ---------------------------------------------------------------------------
def build_interior(B):
    # =========================================================================
    # 1. STRUCTURAL FLOOR SLABS & CEILINGS (Exact Non-Overlapping Slabs w/ Stairwell Cutouts!)
    # =========================================================================
    # 1a. West & East Residential Wings (4 floors: Z_F0, Z_F1, Z_F2, Z_F3!)
    for side, u_out, u_in, v_s, v_n, v_sts in [
        ("west", U_WW_OUT, U_WW_IN, V_WS, V_WN, V_ST_W),
        ("east", U_EW_OUT, U_EW_IN, V_ES, V_EN, V_ST_E),
    ]:
        u_lo = min(u_out, u_in) + WALL_T
        u_hi = max(u_out, u_in) - WALL_T
        u_mid = 0.5 * (u_lo + u_hi)
        u_c0, u_c1 = u_mid - 1.12, u_mid + 1.12  # 2.24 m central residential corridor!
        v_lo, v_hi = v_s + WALL_T, v_n - WALL_T

        for fl_i, (zf, zc) in enumerate(((Z_F0, Z_C0), (Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3))):
            fb = Z_G_BOT if fl_i == 0 else zf - 0.11
            # Split the outer dorm strip around the 3 stairwell cutouts on floors 1, 2, 3!
            cuts = sorted((vc - STAIR_HW + 0.42, vc + STAIR_HW - 0.42) for vc in v_sts) if fl_i > 0 else []
            # Corridor slab (continuous full wing length!)
            B.box("IntFloor", "WILY_CorridorTile", u_c0, u_c1, v_lo, v_hi, fb, zf)
            # Inner courtyard dorm strip (strictly 10mm clear of corridor slab!)
            u_in_a, u_in_b = (u_c1 + 0.010, u_hi) if side == "west" else (u_lo, u_c0 - 0.010)
            B.box("IntFloor", "WILY_DormFloor", u_in_a, u_in_b, v_lo, v_hi, fb, zf)
            # Outer dorm strip (punched cleanly at the 3 stairwell shafts on 1F–3F!)
            u_out_a, u_out_b = (u_lo, u_c0 - 0.010) if side == "west" else (u_c1 + 0.010, u_hi)
            cur = v_lo
            for ca, cb in cuts:
                if ca > cur + 0.05:
                    B.box("IntFloor", "WILY_DormFloor", u_out_a, u_out_b, cur, ca, fb, zf)
                cur = max(cur, cb)
            if v_hi > cur + 0.05:
                B.box("IntFloor", "WILY_DormFloor", u_out_a, u_out_b, cur, v_hi, fb, zf)
            # Ceiling slab (0.03m thick -> >=20mm strictly below floor slab above; 3F seals airtight across full wing!)
            ceil_cuts = [] if fl_i == 3 else sorted((vc - STAIR_HW + 0.42, vc + STAIR_HW - 0.42) for vc in v_sts)
            B.box("IntCeil", "WILY_CeilingWhite", u_c0, u_c1, v_lo, v_hi, zc, zc + 0.03)
            B.box("IntCeil", "WILY_CeilingWhite", u_in_a, u_in_b, v_lo, v_hi, zc, zc + 0.03)
            cur = v_lo
            for ca, cb in ceil_cuts:
                if ca > cur + 0.05:
                    B.box("IntCeil", "WILY_CeilingWhite", u_out_a, u_out_b, cur, ca, zc, zc + 0.03)
                cur = max(cur, cb)
            if v_hi > cur + 0.05:
                B.box("IntCeil", "WILY_CeilingWhite", u_out_a, u_out_b, cur, v_hi, zc, zc + 0.03)

            # Double-loaded residential corridor partitions + cased doors into EVERY student room, Community Bath & stairwells!
            bays = wing_bay_centers(v_sts)
            # Align Community Bath strictly to exact room piers spanning bays[13] & bays[14] (ZERO clipped windows or doors!)
            v_bath_s = 0.5 * (bays[12] + bays[13])
            v_bath_n = 0.5 * (bays[14] + bays[15])
            bath_door_v = bays[14]
            doors_out = [(vc - 0.85, vc + 0.85, 2.22) for vc in v_sts]
            doors_in = []
            for idx_b, bv in enumerate(bays):
                if not any(abs(bv - vc) < 2.8 for vc in v_sts):
                    doors_out.append((bv - 0.48, bv + 0.48, 2.15))
                in_lk_band = ((V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8))
                if fl_i >= 1 and v_bath_s <= bv <= v_bath_n:
                    if idx_b == 14:
                        doors_in.append((bath_door_v - 0.48, bath_door_v + 0.48, 2.15))
                elif not (fl_i <= 1 and in_lk_band):
                    doors_in.append((bv - 0.48, bv + 0.48, 2.15))
            # Open wide portals on inner corridor wall where SW/SE & NW/NE links join on Ground & 1F!
            if fl_i <= 1:
                doors_in.extend([(-27.60, -25.20, 2.30), (13.80, 16.20, 2.30)])
            u_w_out = u_c0 - 0.08 if side == "west" else u_c1 + 0.08
            u_w_in = u_c1 + 0.08 if side == "west" else u_c0 - 0.08
            add_int_wall_u(B, u_w_out, v_lo + 0.03, v_hi - 0.03, zf, zc, doors=doors_out)
            add_int_wall_u(B, u_w_in, v_lo + 0.03, v_hi - 0.03, zf, zc, doors=doors_in)
            # Brass corridor room-number plaques beside dorm doors + glowing green ceiling-hung EXIT signs at stairwells!
            u_pl_out = (u_w_out + 0.086) if side == "west" else (u_w_out - 0.086)
            u_pl_in = (u_w_in - 0.086) if side == "west" else (u_w_in + 0.086)
            for idx_b, bv in enumerate(bays):
                if not any(abs(bv - vc) < 2.8 for vc in v_sts):
                    B.box("IntTrim", "WILY_Brass", u_pl_out - 0.004, u_pl_out + 0.004, bv + 0.56, bv + 0.72, zf + 1.48, zf + 1.58)
                if not (fl_i <= 1 and ((V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8))):
                    if not (fl_i >= 1 and v_bath_s <= bv <= v_bath_n and idx_b != 14):
                        B.box("IntTrim", "WILY_Brass", u_pl_in - 0.004, u_pl_in + 0.004, bv + 0.56, bv + 0.72, zf + 1.48, zf + 1.58)
            for vc in v_sts:
                B.box("IntLight", "WILY_Charcoal", u_mid - 0.22, u_mid + 0.22, vc - 0.03, vc + 0.03, zc - 0.24, zc - 0.04)
                B.box("IntLight", "WILY_ExitGlow", u_mid - 0.18, u_mid + 0.18, vc - 0.040, vc + 0.040, zc - 0.21, zc - 0.07)
            # Stairwell enclosing cross-walls (strictly >=24mm clear of corridor & exterior baseboards!)
            u_p_out0 = (u_out_a + 0.03) if side == "west" else (u_c1 + 0.17)
            u_p_out1 = (u_c0 - 0.17) if side == "west" else (u_out_b - 0.03)
            u_p_in0 = (u_c1 + 0.17) if side == "west" else (u_in_a + 0.03)
            u_p_in1 = (u_in_b - 0.03) if side == "west" else (u_c0 - 0.17)
            for vc in v_sts:
                add_int_wall_v(B, vc - STAIR_HW + 0.36, u_p_out0, u_p_out1, zf, zc)
                add_int_wall_v(B, vc + STAIR_HW - 0.36, u_p_out0, u_p_out1, zf, zc)
            # Subdivide student dorm rooms along opaque brick piers (strictly clear of corridor walls -> ZERO plaster SAT!)
            pier_vs = []
            for k in range(len(bays) - 1):
                if abs(bays[k + 1] - bays[k]) < 4.5:
                    pier_vs.append(0.5 * (bays[k] + bays[k + 1]))
            for pv in pier_vs:
                if not any(abs(pv - vc) < 2.6 for vc in v_sts):
                    add_int_wall_v(B, pv, u_p_out0, u_p_out1, zf, zc)
                in_bath_mid = (fl_i >= 1 and (v_bath_s + 0.20) < pv < (v_bath_n - 0.20))
                if not in_bath_mid and not ((V_LKS_0 - 0.6 <= pv <= V_LKS_1 + 0.6) or (V_LKN_0 - 0.6 <= pv <= V_LKN_1 + 0.6)):
                    add_int_wall_v(B, pv, u_p_in0, u_p_in1, zf, zc)

            # Exact pier-clamped room V-bounds for every bay (zero wall/baseboard collisions even in tighter 3.30m end bays!)
            all_cuts_v = sorted([v_lo] + pier_vs + [vc - STAIR_HW + 0.36 for vc in v_sts] + [vc + STAIR_HW - 0.36 for vc in v_sts] + [v_hi])
            def room_v_bounds(bv):
                lo_c = max((c for c in all_cuts_v if c < bv - 0.30), default=v_lo)
                hi_c = min((c for c in all_cuts_v if c > bv + 0.30), default=v_hi)
                return max(lo_c + 0.14, bv - 1.72), min(hi_c - 0.14, bv + 1.72)

            # Furnish 100% OF ALL ROOMS across ALL 4 LEVELS (Lower Level + 1F, 2F, 3F!)
            if fl_i >= 1:
                # Community Tiled Bathroom — flush 4-wall subway tile strictly between exact piers v_bath_s..v_bath_n!
                if side == "west":
                    add_restroom_suite(B, u_p_in0, u_p_in1 - 0.01, v_bath_s + 0.09, v_bath_n - 0.09, zf, zc, ext_walls=("east",),
                                       door_gap=("west", bath_door_v - 0.56, bath_door_v + 0.56), with_showers=True, stall_side="west")
                else:
                    add_restroom_suite(B, u_p_in0 + 0.01, u_p_in1, v_bath_s + 0.09, v_bath_n - 0.09, zf, zc, ext_walls=("west",),
                                       door_gap=("east", bath_door_v - 0.56, bath_door_v + 0.56), with_showers=True, stall_side="east")
                # Furnish 100% of ALL residential dorm bays on BOTH outer & inner sides of corridor across 1F, 2F, 3F!
                for k_bay, bv in enumerate(bays):
                    va_r, vb_r = room_v_bounds(bv)
                    if not any(abs(bv - vc) < 2.8 for vc in v_sts):
                        add_dorm_double_room(B, u_p_out0 + 0.02, u_p_out1 - 0.02, va_r, vb_r, zf, zc, side=side, bay_center=bv)
                    in_lk_inner = (fl_i <= 1) and ((V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8))
                    if not (v_bath_s <= bv <= v_bath_n) and not in_lk_inner:
                        add_dorm_double_room(B, u_p_in0 + 0.02, u_p_in1 - 0.02, va_r, vb_r, zf, zc, side=("east" if side == "west" else "west"), bay_center=bv)
            else:
                # Lower Level (fl_i == 0): Furnish 100% of ALL West & East wing bays (Study, Music Practice, Storage, RA Office, Mechanical)!
                for k_bay, bv in enumerate(bays):
                    va_r, vb_r = room_v_bounds(bv)
                    if not any(abs(bv - vc) < 2.8 for vc in v_sts):
                        add_lower_level_room(B, u_p_out0 + 0.02, u_p_out1 - 0.02, va_r, vb_r, zf, zc, side=side, kind=k_bay % 5)
                    in_lk_inner = (V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8)
                    if not in_lk_inner:
                        add_lower_level_room(B, u_p_in0 + 0.02, u_p_in1 - 0.02, va_r, vb_r, zf, zc, side=("east" if side == "west" else "west"), kind=(k_bay + 2) % 5)
            # Corridor ceiling troffers every 10 m
            for tv in (-54.0, -44.0, -34.0, -24.0, -14.0, -2.0, 10.0, 22.0, 34.0, 44.0):
                add_ceiling_fixture(B, u_mid, tv, zc, style="troffer")

    # 1b. NW All-Limestone Tarkington Connecting Pavilion Interior Slabs, Ceilings, Plaster South Liner & Lounge (Z_F0 & Z_F1!)
    for fl_i, (zf, zc) in enumerate(((Z_F0, Z_C0), (Z_F1, Z_ROOF_NW - 0.42))):
        fb = (Z_G_BOT + 0.012) if fl_i == 0 else zf - 0.11
        B.box("IntFloor", "WILY_Terrazzo", U_NW_OUT + WALL_T, U_WW_IN - WALL_T, V_WN + WALL_T + 0.02, V_NW_N - WALL_T, fb, zf)
        B.box("IntFloor", "WILY_Terrazzo", U_WW_OUT + 0.02, U_WW_IN - WALL_T, V_WN + 0.05, V_WN + WALL_T + 0.01, fb, zf)
        B.box("IntFloor", "WILY_Terrazzo", -37.60, -35.50, V_WN - WALL_T + 0.01, V_WN + 0.04, fb, zf)
        B.box("IntCeil", "WILY_CeilingWhite", U_NW_OUT + WALL_T, U_WW_IN - WALL_T, V_WN + WALL_T + 0.02, V_NW_N - WALL_T, zc, zc + 0.03)
        B.box("IntCeil", "WILY_CeilingWhite", U_WW_OUT + 0.02, U_WW_IN - WALL_T, V_WN + 0.05, V_WN + WALL_T + 0.01, zc, zc + 0.03)
        # Smooth interior white plaster liner + DarkWood baseboard & cased portal covering West Wing North brick & NW cheek corner limestone indoors (ZERO raw masonry!)
        for sa_n, sb_n in ((U_WW_OUT + 0.04, -37.66), (-35.44, U_WW_IN - WALL_T - 0.04)):
            B.box("IntWall", "WILY_Plaster", sa_n, sb_n, V_WN + 0.014, V_WN + 0.048, zf + 0.012, zc - 0.010)
            B.box("IntTrim", "WILY_DarkWood", sa_n + 0.02, sb_n - 0.02, V_WN + 0.056, V_WN + 0.064, zf + 0.014, zf + 0.115)
        # Plaster wrap covering the West Wing NW limestone corner step at U=U_WW_OUT (-42.65) -> ZERO exposed ashlar limestone indoors!
        B.box("IntWall", "WILY_Plaster", U_WW_OUT - 0.055, U_WW_OUT + 0.032, V_WN + 0.010, V_WN + WALL_T + 0.04, zf + 0.012, zc - 0.010)
        B.box("IntTrim", "WILY_DarkWood", U_WW_OUT - 0.065, U_WW_OUT - 0.058, V_WN + 0.03, V_WN + WALL_T + 0.03, zf + 0.014, zf + 0.115)
        B.box("IntWall", "WILY_Plaster", -37.66, -35.44, V_WN + 0.014, V_WN + 0.048, zc - 0.12 if fl_i == 0 else Z_C1 - 0.08, zc - 0.010)
        # DarkWood cased portal jambs around corridor opening into West Wing!
        zh_n = (Z_C0 - 0.05) if fl_i == 0 else (Z_C1 - 0.09)
        B.box("IntTrim", "WILY_DarkWood", -37.65, -37.59, V_WN - EXT_T, V_WN + 0.060, zf + 0.014, zh_n)
        B.box("IntTrim", "WILY_DarkWood", -35.51, -35.45, V_WN - EXT_T, V_WN + 0.060, zf + 0.014, zh_n)
        B.box("IntTrim", "WILY_DarkWood", -37.58, -35.52, V_WN - EXT_T, V_WN + 0.060, zh_n - 0.05, zh_n)
    # Furnish 1F NW Tarkington Link Study Vestibule (plush contoured sofas, end tables, lamps, stocked walnut bookcase, Purdue art & lush ficus planters!)
    B.box("IntFurn", "WILY_RugTeal", -39.20, -32.60, 49.80, 57.40, Z_F1 + 0.008, Z_F1 + 0.016)
    add_midcentury_sofa(B, -35.80, 56.20, Z_F1, yaw_deg=180.0, length=2.15, uph="WILY_UphTeal")
    add_midcentury_sofa(B, -35.80, 51.00, Z_F1, yaw_deg=0.0, length=2.15, uph="WILY_UphRust")
    add_midcentury_sofa(B, -33.60, 53.60, Z_F1, yaw_deg=90.0, length=1.10, uph="WILY_UphGold")
    B.box("IntFurn", "WILY_Walnut", -36.60, -35.00, 53.00, 54.20, Z_F1 + 0.42, Z_F1 + 0.47)
    for lu in (-36.45, -35.15):
        for lv in (53.15, 54.05):
            B.cyl("IntFurn", "WILY_DarkWood", lu, lv, Z_F1 + 0.020, Z_F1 + 0.415, 0.022, segs=12)
    # Walnut side tables w/ curved emerald lamps & stocked walnut bookcase along South wall!
    for eu, ev in ((-37.45, 56.10), (-37.45, 51.10)):
        B.cyl("IntFurn", "WILY_Walnut", eu, ev, Z_F1 + 0.52, Z_F1 + 0.56, 0.30, segs=20)
        B.cyl("IntFurn", "WILY_Brass", eu, ev, Z_F1 + 0.020, Z_F1 + 0.512, 0.032, segs=14)
        add_curved_bankers_lamp(B, eu, ev, Z_F1 + 0.56, yaw_deg=0.0)
    add_bookcase(B, -39.90, 48.02, Z_F1, length=2.40, height=2.10, yaw_deg=0.0)
    add_potted_plant(B, -32.00, 57.60, Z_F1, scale=1.15)
    add_potted_plant(B, -32.00, 49.40, Z_F1, scale=1.15)
    add_potted_plant(B, -43.50, 58.20, Z_F1, scale=1.05)
    add_ceiling_fixture(B, -39.50, 53.60, Z_ROOF_NW - 0.42, style="globe")
    add_ceiling_fixture(B, -33.60, 53.60, Z_ROOF_NW - 0.42, style="globe")
    # Furnish Lower-Level NW Tarkington Pavilion Basement (Z_F0): Study & Rec Lounge w/ sofas, ping-pong, study tables & 4 troffers!
    B.box("IntFurn", "WILY_RugGold", -43.00, -37.20, 50.40, 57.00, Z_F0 + 0.008, Z_F0 + 0.016)
    add_midcentury_sofa(B, -40.00, 56.00, Z_F0, yaw_deg=180.0, length=2.05, uph="WILY_UphTeal")
    add_midcentury_sofa(B, -40.00, 51.40, Z_F0, yaw_deg=0.0, length=2.05, uph="WILY_UphGold")
    B.cyl("IntFurn", "WILY_Walnut", -40.00, 53.70, Z_F0 + 0.42, Z_F0 + 0.465, 0.58, segs=22)
    B.cyl("IntFurn", "WILY_DarkWood", -40.00, 53.70, Z_F0 + 0.020, Z_F0 + 0.412, 0.05, segs=14)
    B.box("IntFurn", "WILY_PingPongBlue", -34.80, -32.20, 52.80, 54.40, Z_F0 + 0.74, Z_F0 + 0.78)
    B.box("IntFurn", "WILY_Whiteboard", -33.52, -33.48, 52.78, 54.42, Z_F0 + 0.788, Z_F0 + 0.94)
    for lu in (-34.50, -32.50):
        for lv in (52.95, 54.25):
            B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.732, 0.025, segs=10)
    for lu_n in (-41.0, -33.8):
        for lv_n in (51.0, 56.2):
            add_ceiling_fixture(B, lu_n, lv_n, Z_C0, style="troffer")

    # 1c. Four Enclosed Connecting Link Slabs, Ceilings & Interior Plaster End-Wall Liners (ZERO raw brick indoors!)
    for lk_u0, lk_u1 in ((U_WW_IN + 0.014, U_CC_W - 0.014), (U_CC_E + 0.014, U_EW_IN - 0.014)):
        for lv0, lv1, pa_v, pb_v, is_south in (
            (V_LKS_0 + WALL_T, V_LKS_1 - WALL_T, -27.60, -25.20, True),
            (V_LKN_0 + WALL_T, V_LKN_1 - WALL_T,  13.80,  16.20, False),
        ):
            for fl_i, (zf, zc) in enumerate(((Z_F0, Z_C0), (Z_F1, Z_ROOF_LK - 0.36))):
                fb = (Z_G_BOT + 0.012) if fl_i == 0 else zf - 0.11
                B.box("IntFloor", "WILY_Terrazzo", lk_u0 + 0.052, lk_u1 - 0.052, lv0, lv1, fb, zf)
                # Threshold strips smoothly bridging portals
                B.box("IntFloor", "WILY_Terrazzo", lk_u0 - 0.004, lk_u0 + 0.044, pa_v + 0.06, pb_v - 0.06, fb, zf)
                B.box("IntFloor", "WILY_Terrazzo", lk_u1 - 0.044, lk_u1 + 0.004, pa_v + 0.06, pb_v - 0.06, fb, zf)
                B.box("IntCeil", "WILY_CeilingWhite", lk_u0 + 0.052, lk_u1 - 0.052, lv0, lv1, zc, zc + 0.03)
                # Smooth white plaster liners & DarkWood baseboards + cased portals on BOTH ends of each link!
                zh_l = (Z_C0 - 0.05) if fl_i == 0 else (Z_C1 - 0.09)
                for eu0, eu1, bb_a, bb_b in (
                    (lk_u0 + 0.004, lk_u0 + 0.040, lk_u0 + 0.048, lk_u0 + 0.056),
                    (lk_u1 - 0.040, lk_u1 - 0.004, lk_u1 - 0.056, lk_u1 - 0.048),
                ):
                    B.box("IntWall", "WILY_Plaster", eu0, eu1, lv0 + 0.02, pa_v - 0.01, zf + 0.012, zc - 0.010)
                    B.box("IntWall", "WILY_Plaster", eu0, eu1, pb_v + 0.01, lv1 - 0.02, zf + 0.012, zc - 0.010)
                    B.box("IntWall", "WILY_Plaster", eu0, eu1, pa_v - 0.01, pb_v + 0.01, zh_l + 0.01, zc - 0.010)
                    B.box("IntTrim", "WILY_DarkWood", bb_a, bb_b, lv0 + 0.04, pa_v - 0.03, zf + 0.014, zf + 0.115)
                    B.box("IntTrim", "WILY_DarkWood", bb_a, bb_b, pb_v + 0.03, lv1 - 0.04, zf + 0.014, zf + 0.115)
                    B.box("IntTrim", "WILY_DarkWood", eu0 - 0.004, eu1 + 0.016, pa_v, pa_v + 0.055, zf + 0.014, zh_l)
                    B.box("IntTrim", "WILY_DarkWood", eu0 - 0.004, eu1 + 0.016, pb_v - 0.055, pb_v, zf + 0.014, zh_l)
                    B.box("IntTrim", "WILY_DarkWood", eu0 - 0.004, eu1 + 0.016, pa_v + 0.06, pb_v - 0.06, zh_l - 0.05, zh_l)
            um_l = 0.5 * (lk_u0 + lk_u1)
            vm_l = 0.5 * (lv0 + lv1)
            add_ceiling_fixture(B, um_l - 2.6, vm_l, Z_ROOF_LK - 0.36, style="globe")
            add_ceiling_fixture(B, um_l + 2.6, vm_l, Z_ROOF_LK - 0.36, style="globe")
            add_ceiling_fixture(B, um_l - 2.6, vm_l, Z_C0, style="troffer")
            add_ceiling_fixture(B, um_l + 2.6, vm_l, Z_C0, style="troffer")
            if is_south:
                # Welcoming walnut bench, bistro study nook & lush ficus planters inside SE & SW Hero Entry Vestibules!
                B.box("IntFurn", "WILY_RugGold", um_l - 1.45, um_l + 1.45, lv0 + 0.18, lv0 + 1.48, Z_F1 + 0.008, Z_F1 + 0.016)
                B.box("IntFurn", "WILY_Walnut", lk_u0 + 0.45, lk_u0 + 2.25, lv1 - 0.65, lv1 - 0.16, Z_F1 + 0.44, Z_F1 + 0.49)
                for bu in (lk_u0 + 0.58, lk_u0 + 2.12):
                    for bv in (lv1 - 0.56, lv1 - 0.25):
                        B.cyl("IntFurn", "WILY_Charcoal", bu, bv, Z_F1 + 0.016, Z_F1 + 0.435, 0.020, segs=10)
                add_potted_plant(B, lk_u1 - 0.65, lv1 - 0.55, Z_F1, scale=1.00)
                add_potted_plant(B, lk_u0 + 0.65, lv0 + 0.55, Z_F1, scale=0.95)
            else:
                # Furnished NW & NE Glazed Study Concourse Links (bistro study tables, chairs, walnut bench & ficus plants!)
                for cu_b in (um_l - 2.20, um_l + 2.20):
                    B.cyl("IntFurn", "WILY_Oak", cu_b, vm_l + 1.15, Z_F1 + 0.72, Z_F1 + 0.76, 0.52, segs=20)
                    B.cyl("IntFurn", "WILY_Charcoal", cu_b, vm_l + 1.15, Z_F1 + 0.016, Z_F1 + 0.712, 0.036, segs=14)
                    add_chair(B, cu_b - 0.75, vm_l + 1.15, Z_F1, yaw_deg=-90.0, pad="WILY_UphTeal")
                    add_chair(B, cu_b + 0.75, vm_l + 1.15, Z_F1, yaw_deg=90.0, pad="WILY_UphTeal")
                add_potted_plant(B, lk_u0 + 0.70, lv0 + 0.60, Z_F1, scale=0.95)
                add_potted_plant(B, lk_u1 - 0.70, lv0 + 0.60, Z_F1, scale=0.95)

    # =========================================================================
    # 2. CENTRAL COMMONS BLOCK — MAIN FLOOR (Z_F1 = 1.65 .. Z_C1_CC = 5.20 m)
    # =========================================================================
    cc_u0, cc_u1 = U_CC_W + WALL_T, U_CC_E - WALL_T
    cc_v0, cc_v1 = V_CC_S + WALL_T, V_CC_N - WALL_T
    # Main 1F Structural Slab (punched cleanly at open central Lobby->Pot N' Derby stair cutout U=-11.20..-7.20, V=-1.75..+2.95!)
    # Emit clean non-overlapping floor slabs around the internal staircase opening!
    fit_lounge(B)
    B.box("IntFloor", "WILY_Woven", cc_u0, cc_u1, cc_v0, -12.5, Z_F1 - .11, Z_F1)
    B.box("IntFloor", "WILY_Terrazzo", cc_u0, cc_u1, -12.497, -1.77, Z_F1 - .11, Z_F1)
    B.box("IntFloor", "WILY_Terrazzo", cc_u0, -11.22, -1.75, 2.97, Z_F1 - 0.11, Z_F1)       # West of internal stair
    B.box("IntFloor", "WILY_Terrazzo", -7.18, cc_u1, -1.75, 2.97, Z_F1 - 0.11, Z_F1)        # East of internal stair (Main Front Desk!)
    B.box("IntFloor", "WILY_Terrazzo", cc_u0, cc_u1, 2.99, 3.82, Z_F1 - 0.11, Z_F1)         # North walkway behind stair (1.15m clear!)
    B.box("IntFloor", "WILY_MapleFloor", cc_u0, 4.42, 3.84, cc_v1, Z_F1 - 0.11, Z_F1)       # Academic Success Center!
    B.box("IntFloor", "WILY_CorridorTile", 4.44, cc_u1, 3.84, cc_v1, Z_F1 - 0.11, Z_F1)     # Kitchenette, ADA Restroom & NE Concourse!
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, cc_v0, cc_v1, Z_C1_CC, Z_C1_CC + 0.03)

    # Interior Central Staircase descending cleanly from Main Lobby SOUTH entry mouth (V=-1.70, Z=1.65) down to Lower Level (V=+2.90, Z=-1.00)!
    n_cs = 14
    for k in range(n_cs):
        # k=0 at South top (V=-1.70, Z=1.65), k=13 at North bottom (V=+2.90, Z=-1.00) -> WIDE OPEN SOUTH ENTRY MOUTH!
        sva = -1.70 + k * (4.60 / n_cs)
        svb = -1.70 + (k + 1) * (4.60 / n_cs)
        zt = Z_F1 - k * ((Z_F1 - Z_F0) / n_cs)
        zb = Z_F1 - (k + 1) * ((Z_F1 - Z_F0) / n_cs) + 0.008
        B.box("IntStair", "WILY_Terrazzo", -11.10, -7.30, sva, svb, zb, zt)
        # Crisp dark-walnut anti-slip tread nosing strip along every descending step!
        B.box("IntStair", "WILY_DarkWood", -11.08, -7.32, svb - 0.055, svb - 0.008, zt + 0.006, zt + 0.016)
    # Smooth plaster soffit waist slab positioned strictly UNDERNEATH all 14 step inner corners (Z_F1 - 0.24 -> Z_F0 - 0.02)!
    B.sloped_poly("IntStair", "WILY_Plaster", [
        (-11.08, -1.70, Z_F1 - 0.24), (-7.32, -1.70, Z_F1 - 0.24),
        (-7.32, 2.90, Z_F0 - 0.02), (-11.08, 2.90, Z_F0 - 0.02),
    ], thick=0.14)
    # Finished white-plaster flank stringer walls sealing the side voids beneath 1F slab cleanly!
    B.box("IntWall", "WILY_Plaster", -11.20, -11.12, -1.74, 2.96, Z_F0 + 0.014, Z_F1 - 0.12)
    B.box("IntWall", "WILY_Plaster", -7.28, -7.20, -1.74, 2.96, Z_F0 + 0.014, Z_F1 - 0.12)
    # Safety guardrails enclosing ONLY West (-11.16), East (-7.24) & North (+2.95) drop-off sides — SOUTH entry mouth (-1.70) 100% OPEN w/ walnut newel posts!
    for gu in (-11.16, -7.24):
        B.box("IntStair", "WILY_Walnut", gu - 0.032, gu + 0.032, -1.72, 2.96, Z_F1 + 0.94, Z_F1 + 1.00)
        # Grounded walnut entry newel post at South open stair mouth!
        B.box("IntStair", "WILY_Walnut", gu - 0.055, gu + 0.055, -1.75, -1.64, Z_F1 + 0.016, Z_F1 + 1.04)
        B.box("IntStair", "WILY_Brass", gu - 0.062, gu + 0.062, -1.76, -1.63, Z_F1 + 1.048, Z_F1 + 1.08)
        for k in range(1, 12):
            gv = -1.62 + k * (4.52 / 11.0)
            B.cyl("IntStair", "WILY_Charcoal", gu, gv, Z_F1 + 0.016, Z_F1 + 0.935, 0.014, segs=10)
        # Sloped brass handrail descending cleanly along inner stair walls!
        B.rod("IntStair", "WILY_Brass", (gu + (0.12 if gu < -9 else -0.12), -1.65, Z_F1 + 0.90),
              (gu + (0.12 if gu < -9 else -0.12), 2.85, Z_F0 + 0.92), 0.020, 0.020, segs=10)
    # North drop-off guardrail (1.15 m clear of V=4.10 wall!)
    B.box("IntStair", "WILY_Walnut", -11.18, -7.22, 2.92, 2.98, Z_F1 + 0.94, Z_F1 + 1.00)
    for k in range(10):
        gu_n = -11.12 + k * (3.84 / 9.0)
        B.cyl("IntStair", "WILY_Charcoal", gu_n, 2.95, Z_F1 + 0.016, Z_F1 + 0.935, 0.014, segs=10)

    # Central Commons 1F Room Partitions (Solid 4-walled 1F ADA Restroom at U=4.55..10.00, V=11.50..18.25; bright NE Concourse East!)
    add_int_wall_v(B, 4.10, cc_u0 + 0.03, cc_u1 - 0.03, Z_F1, Z_C1_CC, doors=[(-13.80, -11.60, 2.50), (6.40, 8.60, 2.50)])
    add_int_wall_u(B, 4.45, 4.20, cc_v1 - 0.03, Z_F1, Z_C1_CC, doors=[(7.20, 9.00, 2.40)])
    add_int_wall_u(B, 10.10, 4.20, cc_v1 - 0.03, Z_F1, Z_C1_CC, doors=[(7.20, 8.80, 2.35), (14.20, 16.00, 2.45)])
    add_int_wall_v(B, 11.40, 4.55, 10.00, Z_F1, Z_C1_CC, doors=[(8.40, 9.60, 2.25)])
    add_int_wall_v(B, 11.40, 10.20, cc_u1 - 0.03, Z_F1, Z_C1_CC, doors=[(13.20, 15.20, 2.45)])

    # --- 2a. MAIN RECEPTION LOBBY & FRONT DESK (U = -17.9..+18.4, V = -11.0..+4.0) ---
    # Full floor-to-ceiling mid-century walnut feature wall behind Front Desk (reaches Z_C1_CC - 0.012!)
    B.box("IntTrim", "WILY_Walnut", -4.80, 5.20, 3.93, 3.98, Z_F1 + 0.02, Z_C1_CC - 0.012)
    B.uv_panel("IntFurn", "WILY_LobbySign",
               (-3.20, 3.920, Z_F1 + 1.95), (3.60, 3.920, Z_F1 + 1.95),
               (3.60, 3.920, Z_F1 + 2.95), (-3.20, 3.920, Z_F1 + 2.95))
    # Sculpted Mid-Century Walnut & Granite Reception Front Desk + Lobby Runner Rug!
    B.box("IntFurn", "WILY_RugGold", -3.80, 4.20, -4.20, -1.20, Z_F1 + 0.008, Z_F1 + 0.016)
    B.box("IntFurn", "WILY_DarkWood", -3.40, 3.80, -0.35, 0.45, Z_F1 + 0.016, Z_F1 + 0.12)
    B.box("IntFurn", "WILY_Walnut", -3.50, 3.90, -0.45, 0.50, Z_F1 + 0.128, Z_F1 + 1.04)
    for du_s in (-2.40, -0.80, 0.80, 2.40):
        B.box("IntFurn", "WILY_Brass", du_s - 0.02, du_s + 0.02, -0.464, -0.456, Z_F1 + 0.14, Z_F1 + 1.02)
    B.box("IntFurn", "WILY_Granite", -3.60, 4.00, -0.52, 0.56, Z_F1 + 1.048, Z_F1 + 1.11)
    # 2 Front-Desk Staff Monitors & High-Back Staff Office Chairs behind desk!
    for mu in (-1.40, 1.80):
        B.box("IntFurn", "WILY_Charcoal", mu - 0.28, mu + 0.28, 0.10, 0.15, Z_F1 + 1.18, Z_F1 + 1.50)
        B.box("IntFurn", "WILY_MonitorScreen", mu - 0.25, mu + 0.25, 0.16, 0.17, Z_F1 + 1.21, Z_F1 + 1.47)
        B.box("IntFurn", "WILY_Charcoal", mu - 0.04, mu + 0.04, 0.10, 0.16, Z_F1 + 1.118, Z_F1 + 1.175)
        # Tall executive staff swivel chair visible behind monitors!
        B.cyl("IntFurn", "WILY_Charcoal", mu, 1.25, Z_F1 + 0.056, Z_F1 + 0.52, 0.032, segs=12)
        B.cyl("IntFurn", "WILY_Charcoal", mu, 1.25, Z_F1 + 0.016, Z_F1 + 0.048, 0.26, segs=16)
        B.box("IntFurn", "WILY_UphNavy", mu - 0.26, mu + 0.26, 1.00, 1.50, Z_F1 + 0.528, Z_F1 + 0.60)
        B.box("IntFurn", "WILY_UphNavy", mu - 0.26, mu + 0.26, 1.42, 1.52, Z_F1 + 0.608, Z_F1 + 1.26)
    # Lobby West & East Waiting Seating Clusters breaking up the open lobby floor around the stair & mailboxes!
    B.box("IntFurn", "WILY_RugTeal", -16.80, -12.00, -7.80, -1.80, Z_F1 + 0.008, Z_F1 + 0.016)
    add_midcentury_sofa(B, -14.40, -2.60, Z_F1, yaw_deg=180.0, length=2.15, uph="WILY_UphGold")
    add_midcentury_sofa(B, -14.40, -7.00, Z_F1, yaw_deg=0.0, length=2.15, uph="WILY_UphTeal")
    B.cyl("IntFurn", "WILY_Walnut", -14.40, -4.80, Z_F1 + 0.42, Z_F1 + 0.465, 0.56, segs=24)
    B.cyl("IntFurn", "WILY_Brass", -14.40, -4.80, Z_F1 + 0.056, Z_F1 + 0.412, 0.05, segs=16)
    B.cyl("IntFurn", "WILY_DarkWood", -14.40, -4.80, Z_F1 + 0.020, Z_F1 + 0.048, 0.28, segs=20)
    B.box("IntFurn", "WILY_RugTeal", 7.80, 14.20, -8.20, -2.80, Z_F1 + 0.008, Z_F1 + 0.016)
    add_midcentury_sofa(B, 11.00, -3.60, Z_F1, yaw_deg=180.0, length=2.15, uph="WILY_UphRust")
    add_midcentury_sofa(B, 11.00, -7.40, Z_F1, yaw_deg=0.0, length=2.15, uph="WILY_UphGold")
    B.cyl("IntFurn", "WILY_Walnut", 11.00, -5.50, Z_F1 + 0.42, Z_F1 + 0.465, 0.56, segs=24)
    B.cyl("IntFurn", "WILY_Brass", 11.00, -5.50, Z_F1 + 0.056, Z_F1 + 0.412, 0.05, segs=16)
    B.cyl("IntFurn", "WILY_DarkWood", 11.00, -5.50, Z_F1 + 0.020, Z_F1 + 0.048, 0.28, segs=20)
    add_potted_plant(B, -16.80, 2.40, Z_F1, scale=1.15)
    add_potted_plant(B, -6.40, -2.40, Z_F1, scale=1.05)
    add_potted_plant(B, 16.50, -3.50, Z_F1, scale=1.15)
    # Framed Building Directory (East of Desk) & Vibrant Excalibur Club Bulletin Board (West of Desk, crisp left-to-right!)
    B.box("IntFurn", "WILY_Walnut", 11.40, 13.30, 3.93, 3.98, Z_F1 + 1.05, Z_F1 + 2.85)
    B.uv_panel("IntFurn", "WILY_Directory",
               (11.48, 3.920, Z_F1 + 1.12), (13.22, 3.920, Z_F1 + 1.12),
               (13.22, 3.920, Z_F1 + 2.78), (11.48, 3.920, Z_F1 + 2.78))
    B.box("IntFurn", "WILY_Walnut", -16.80, -14.20, 3.93, 3.98, Z_F1 + 1.10, Z_F1 + 2.75)
    B.uv_panel("IntFurn", "WILY_BulletinBoard",
               (-16.72, 3.920, Z_F1 + 1.18), (-14.28, 3.920, Z_F1 + 1.18),
               (-14.28, 3.920, Z_F1 + 2.68), (-16.72, 3.920, Z_F1 + 2.68))
    # Brushed-Stainless Resident Mailbox Bank on East Lobby Wall (U = 14.5..17.6, V = 3.35..3.92)
    B.box("IntFurn", "WILY_Walnut", 14.40, 17.60, 3.35, 3.94, Z_F1 + 0.016, Z_F1 + 2.25)
    for mx in range(8):
        for mz in range(6):
            mu0 = 14.52 + mx * 0.37
            mz0 = Z_F1 + 0.65 + mz * 0.24
            B.box("IntFurn", "WILY_Stainless", mu0, mu0 + 0.32, 3.32, 3.34, mz0, mz0 + 0.20)
            B.box("IntFurn", "WILY_Brass", mu0 + 0.22, mu0 + 0.27, 3.30, 3.314, mz0 + 0.08, mz0 + 0.12)

    # --- 2b. GRAND SOUTH COMMONS LOUNGE (U = -17.9..+18.4, V = -29.0..-10.0, overlooking Wiley Dining Court!) ---
    # Three seating groups on the continuous patterned carpet.
    for cu_cl, umat in ((-11.20, "WILY_UphGold"), (0.20, "WILY_UphTeal"), (11.60, "WILY_UphRust")):

        add_midcentury_sofa(B, cu_cl, -22.60, Z_F1, yaw_deg=0.0, length=2.15, uph=umat)
        add_midcentury_sofa(B, cu_cl, -18.40, Z_F1, yaw_deg=180.0, length=2.15, uph=umat)
        add_midcentury_sofa(B, cu_cl - 2.35, -20.50, Z_F1, yaw_deg=-90.0, length=1.05, uph="WILY_UphNavy")
        add_midcentury_sofa(B, cu_cl + 2.35, -20.50, Z_F1, yaw_deg=90.0, length=1.05, uph="WILY_UphNavy")
        # Smooth Mid-Century Round Walnut Coffee Table (24 smooth segments!)
        B.cyl("IntFurn", "WILY_Walnut", cu_cl, -20.50, Z_F1 + 0.42, Z_F1 + 0.465, 0.68, segs=28)
        B.cyl("IntFurn", "WILY_Brass", cu_cl, -20.50, Z_F1 + 0.056, Z_F1 + 0.412, 0.06, segs=18)
        B.cyl("IntFurn", "WILY_DarkWood", cu_cl, -20.50, Z_F1 + 0.020, Z_F1 + 0.048, 0.36, segs=24)
    # Focal Mid-Century Limestone Hearth & Flat-Screen TV Media Feature Pier (center between Lounge & Lobby, U=-2.4..+2.8, V=-12.2..-11.2!)
    B.box("IntFurn", "WILY_Limestone", -2.20, 2.60, -12.00, -11.10, Z_F1 + 0.016, Z_C1_CC - 0.016)
    B.box("IntFurn", "WILY_Charcoal", -1.10, 1.50, -12.06, -12.01, Z_F1 + 0.32, Z_F1 + 1.05)  # Hearth firebox backplate
    B.box("IntFurn", "WILY_DarkWood", -1.18, 1.58, -12.24, -12.01, Z_F1 + 0.24, Z_F1 + 0.31)  # Raised hearth apron
    B.box("IntFurn", "WILY_FireGlow", -0.82, 1.22, -12.16, -12.075, Z_F1 + 0.32, Z_F1 + 0.46)  # Warm glowing ember bed!
    # Charred split logs resting on brass grate above embers!
    B.rod("IntFurn", "WILY_DarkWood", (-0.65, -12.14, Z_F1 + 0.49), (0.95, -12.12, Z_F1 + 0.55), 0.052, 0.048, segs=12)
    B.rod("IntFurn", "WILY_DarkWood", (-0.50, -12.18, Z_F1 + 0.54), (0.78, -12.11, Z_F1 + 0.48), 0.046, 0.042, segs=12)
    B.box("IntFurn", "WILY_Walnut", -2.35, 2.75, -12.25, -11.05, Z_F1 + 1.08, Z_F1 + 1.18)    # Walnut mantel
    # Large Wall-Mounted Lounge TV above fireplace mantel + Framed Purdue Bell Tower Art on North face!
    B.box("IntFurn", "WILY_Charcoal", -1.15, 1.55, -12.08, -12.01, Z_F1 + 1.48, Z_F1 + 2.75)
    B.box("IntFurn", "WILY_MonitorScreen", -1.08, 1.48, -12.094, -12.086, Z_F1 + 1.54, Z_F1 + 2.69)
    B.box("IntFurn", "WILY_Walnut", -1.25, 1.65, -11.09, -11.03, Z_F1 + 1.38, Z_F1 + 2.72)
    B.uv_panel("IntFurn", "WILY_PurdueArt",
               (1.58, -11.020, Z_F1 + 1.44), (-1.18, -11.020, Z_F1 + 1.44),
               (-1.18, -11.020, Z_F1 + 2.66), (1.58, -11.020, Z_F1 + 2.66))
    # Potted Ficus Plants & Warm Suspended Brass Globe Chandeliers throughout Grand South Lounge & Lobby!
    for pu_p, pv_p in ((-16.2, -26.8), (-5.5, -26.8), (6.0, -26.8), (16.4, -26.8), (-4.5, -4.0), (5.0, -4.0)):
        add_potted_plant(B, pu_p, pv_p, Z_F1, scale=1.15)
    for lu_g in (-11.2, 0.2, 11.6):
        for lv_g in (-7.5, 0.5):
            add_ceiling_fixture(B, lu_g, lv_g, Z_C1_CC, style="globe")

    # --- 2c. ACADEMIC SUCCESS CENTER & STUDY LOUNGE (U = -17.9..+4.3, V = +4.2..+18.2) ---
    for cu_st in (-13.20, -6.40, 0.20):
        for cv_st in (8.60, 14.00):
            B.box("IntFurn", "WILY_Oak", cu_st - 1.50, cu_st + 1.50, cv_st - 0.55, cv_st + 0.55, Z_F1 + 0.72, Z_F1 + 0.77)
            for lu in (cu_st - 1.35, cu_st + 1.35):
                for lv in (cv_st - 0.44, cv_st + 0.44):
                    B.cyl("IntFurn", "WILY_Walnut", lu, lv, Z_F1 + 0.016, Z_F1 + 0.712, 0.028, segs=12)
            for oc in (-0.80, 0.80):
                add_chair(B, cu_st + oc, cv_st - 0.88, Z_F1, yaw_deg=0.0, pad="WILY_UphTeal")
                add_chair(B, cu_st + oc, cv_st + 0.88, Z_F1, yaw_deg=180.0, pad="WILY_UphTeal")
            add_curved_bankers_lamp(B, cu_st, cv_st, Z_F1 + 0.77, yaw_deg=0.0)
            add_ceiling_fixture(B, cu_st, cv_st, Z_C1_CC, style="troffer")
    # Computer & Print Station Counter + Stocked Walnut Bookcases + Whiteboard!
    add_bookcase(B, 4.10, 13.80, Z_F1, length=3.80, height=2.20, yaw_deg=90.0)
    B.box("IntFurn", "WILY_Walnut", -10.50, -3.50, 4.22, 4.28, Z_F1 + 1.15, Z_F1 + 2.55)
    B.box("IntFurn", "WILY_Whiteboard", -10.42, -3.58, 4.29, 4.31, Z_F1 + 1.22, Z_F1 + 2.48)

    # --- 2d. COMMUNITY KITCHENETTE (U=+10.2..+18.4, V=+4.2..+11.3), SOLID-WALLED 1F ADA RESTROOM (U=+4.55..+9.98, V=+11.5..+18.25) & NE CONCOURSE ---
    # Articulated Kitchenette counter along South solid wall + TRUE 3D HOLLOW RECESSED STAINLESS SINK BASIN, dressed counters, range, microwave & fridge!
    B.box("IntTrim", "WILY_SubwayTile", 10.25, 18.30, 4.20, 4.23, Z_F1 + 0.88, Z_F1 + 1.56)
    B.box("IntFurn", "WILY_DarkWood", 10.44, 14.44, 4.30, 4.86, Z_F1 + 0.016, Z_F1 + 0.11)
    B.box("IntFurn", "WILY_DarkWood", 15.40, 16.48, 4.30, 4.86, Z_F1 + 0.016, Z_F1 + 0.11)
    # Split Oak base cabinet cleanly around the recessed stainless sink bay (U=12.56..13.44) so ZERO wood blocks the hollow basin!
    B.box("IntFurn", "WILY_Oak", 10.40, 12.55, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.86)
    B.box("IntFurn", "WILY_Oak", 12.56, 13.44, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.65)
    B.box("IntFurn", "WILY_Oak", 12.56, 13.44, 4.86, 4.92, Z_F1 + 0.658, Z_F1 + 0.86)
    B.box("IntFurn", "WILY_Oak", 13.45, 14.48, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.86)
    B.box("IntFurn", "WILY_Oak", 15.37, 16.52, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.86)
    # Walnut lower cabinet doors + stainless pulls
    for dk_a, dk_b in ((10.46, 11.20), (11.26, 12.00), (12.06, 12.78), (12.84, 13.56), (13.62, 14.42), (15.42, 16.46)):
        B.box("IntFurn", "WILY_Walnut", dk_a, dk_b, 4.930, 4.946, Z_F1 + 0.15, Z_F1 + 0.82)
        B.rod("IntFurn", "WILY_Stainless", (0.5 * (dk_a + dk_b) - 0.06, 4.960, Z_F1 + 0.72), (0.5 * (dk_a + dk_b) + 0.06, 4.960, Z_F1 + 0.72), 0.008, 0.008, segs=8)
    # Upper Oak wall cabinets flanking overhead microwave!
    B.box("IntFurn", "WILY_Oak", 10.40, 14.42, 4.26, 4.62, Z_F1 + 1.58, Z_F1 + 2.38)
    B.box("IntFurn", "WILY_Oak", 15.42, 16.52, 4.26, 4.62, Z_F1 + 1.58, Z_F1 + 2.38)
    for uk_a, uk_b in ((10.46, 11.40), (11.46, 12.40), (12.46, 13.40), (13.46, 14.36), (15.48, 16.46)):
        B.box("IntFurn", "WILY_Walnut", uk_a, uk_b, 4.630, 4.644, Z_F1 + 1.62, Z_F1 + 2.34)
        B.rod("IntFurn", "WILY_Stainless", (uk_b - 0.08, 4.658, Z_F1 + 1.72), (uk_b - 0.08, 4.658, Z_F1 + 1.88), 0.008, 0.008, segs=8)
    # Continuous Granite countertop w/ front & rear bridge rails framing TRUE 3D HOLLOW RECESSED STAINLESS SINK BASIN (U=12.60..13.40)!
    B.box("IntFurn", "WILY_Granite", 10.38, 12.58, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 12.59, 13.41, 4.26, 4.38, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 12.59, 13.41, 4.86, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 13.42, 14.48, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 15.37, 16.53, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    # 3D Hollow Recessed Brushed-Stainless Sink Basin (bottom + 4 vertical walls + drop-in flange + dark strainer drain + chrome gooseneck & lever!)
    B.box("IntFurn", "WILY_Stainless", 12.61, 13.39, 4.39, 4.85, Z_F1 + 0.67, Z_F1 + 0.69)
    B.box("IntFurn", "WILY_Stainless", 12.61, 12.63, 4.39, 4.85, Z_F1 + 0.696, Z_F1 + 0.916)
    B.box("IntFurn", "WILY_Stainless", 13.37, 13.39, 4.39, 4.85, Z_F1 + 0.696, Z_F1 + 0.916)
    B.box("IntFurn", "WILY_Stainless", 12.638, 13.362, 4.39, 4.41, Z_F1 + 0.696, Z_F1 + 0.916)
    B.box("IntFurn", "WILY_Stainless", 12.638, 13.362, 4.83, 4.85, Z_F1 + 0.696, Z_F1 + 0.916)
    B.cyl("IntFurn", "WILY_Charcoal", 13.00, 4.62, Z_F1 + 0.694, Z_F1 + 0.706, 0.052, segs=16)
    B.cyl("IntFurn", "WILY_Stainless", 13.00, 4.32, Z_F1 + 0.918, Z_F1 + 1.22, 0.015, segs=12)
    B.rod("IntFurn", "WILY_Stainless", (13.00, 4.32, Z_F1 + 1.22), (13.00, 4.56, Z_F1 + 1.15), 0.011, 0.010, segs=10)
    B.rod("IntFurn", "WILY_Stainless", (13.09, 4.32, Z_F1 + 0.95), (13.15, 4.36, Z_F1 + 0.98), 0.008, 0.008, segs=8)
    # Dressed Kitchenette Counter Props (coffee maker w/ carafe, electric kettle, wood cutting board, dish drying rack, paper towels & stainless trash bin!)
    B.box("IntFurn", "WILY_Charcoal", 10.70, 11.02, 4.36, 4.66, Z_F1 + 0.918, Z_F1 + 1.28)
    B.cyl("IntFurn", "WILY_MonitorScreen", 10.86, 4.56, Z_F1 + 0.93, Z_F1 + 1.12, 0.085, segs=14)
    B.cyl("IntFurn", "WILY_Stainless", 11.42, 4.52, Z_F1 + 0.918, Z_F1 + 1.16, 0.095, segs=16)
    B.box("IntFurn", "WILY_Oak", 11.75, 12.35, 4.44, 4.82, Z_F1 + 0.918, Z_F1 + 0.945)
    B.cyl("IntFurn", "WILY_Porcelain", 13.78, 4.46, Z_F1 + 0.918, Z_F1 + 1.20, 0.068, segs=16)
    B.box("IntFurn", "WILY_Stainless", 15.65, 16.25, 4.40, 4.82, Z_F1 + 0.918, Z_F1 + 1.04)
    B.box("IntFurn", "WILY_Stainless", 17.75, 18.22, 4.35, 4.78, Z_F1 + 0.018, Z_F1 + 0.72)
    B.box("IntFurn", "WILY_Charcoal", 17.79, 18.18, 4.39, 4.74, Z_F1 + 0.728, Z_F1 + 0.76)
    # Articulated Stainless 4-burner range (framed oven window, brushed handle, burners, knobs) + detailed microwave + French-door fridge!
    B.box("IntFurn", "WILY_Stainless", 14.50, 15.35, 4.26, 4.98, Z_F1 + 0.016, Z_F1 + 0.92)
    B.box("IntFurn", "WILY_Charcoal", 14.58, 15.27, 4.99, 5.008, Z_F1 + 0.24, Z_F1 + 0.72)
    B.box("IntFurn", "WILY_MonitorScreen", 14.66, 15.19, 5.014, 5.022, Z_F1 + 0.34, Z_F1 + 0.64)
    B.rod("IntFurn", "WILY_Stainless", (14.62, 5.042, Z_F1 + 0.76), (15.23, 5.042, Z_F1 + 0.76), 0.012, 0.012, segs=10)
    for b_u, b_v in ((14.70, 4.46), (15.15, 4.46), (14.70, 4.78), (15.15, 4.78)):
        B.cyl("IntFurn", "WILY_Charcoal", b_u, b_v, Z_F1 + 0.928, Z_F1 + 0.950, 0.11, segs=16)
    for kb_u in (14.64, 14.80, 15.05, 15.21):
        B.cyl("IntFurn", "WILY_Charcoal", kb_u, 4.99, Z_F1 + 0.84, Z_F1 + 0.88, 0.022, segs=12)
    B.box("IntFurn", "WILY_Stainless", 14.52, 15.33, 4.26, 4.68, Z_F1 + 1.48, Z_F1 + 1.88)
    B.box("IntFurn", "WILY_MonitorScreen", 14.58, 15.06, 4.69, 4.704, Z_F1 + 1.54, Z_F1 + 1.82)
    B.box("IntFurn", "WILY_Charcoal", 15.12, 15.28, 4.69, 4.704, Z_F1 + 1.54, Z_F1 + 1.82)
    B.rod("IntFurn", "WILY_Stainless", (15.08, 4.725, Z_F1 + 1.56), (15.08, 4.725, Z_F1 + 1.80), 0.009, 0.009, segs=8)
    # French-door double stainless refrigerator w/ vertical seam, twin handles & dark kickplate!
    B.box("IntFurn", "WILY_Charcoal", 16.58, 17.52, 4.28, 5.06, Z_F1 + 0.016, Z_F1 + 0.09)
    B.box("IntFurn", "WILY_Stainless", 16.55, 17.04, 4.26, 5.10, Z_F1 + 0.098, Z_F1 + 2.08)
    B.box("IntFurn", "WILY_Stainless", 17.06, 17.55, 4.26, 5.10, Z_F1 + 0.098, Z_F1 + 2.08)
    B.rod("IntFurn", "WILY_Charcoal", (17.00, 5.135, Z_F1 + 1.15), (17.00, 5.135, Z_F1 + 1.65), 0.011, 0.011, segs=10)
    B.rod("IntFurn", "WILY_Charcoal", (17.10, 5.135, Z_F1 + 1.15), (17.10, 5.135, Z_F1 + 1.65), 0.011, 0.011, segs=10)
    # Cafe dining table & 4 chairs in kitchenette
    B.cyl("IntFurn", "WILY_Oak", 14.20, 8.20, Z_F1 + 0.72, Z_F1 + 0.76, 0.68, segs=24)
    B.cyl("IntFurn", "WILY_Charcoal", 14.20, 8.20, Z_F1 + 0.016, Z_F1 + 0.712, 0.045, segs=16)
    for ang_c in (0, 90, 180, 270):
        ar = math.radians(ang_c)
        add_chair(B, 14.20 + 0.95 * math.cos(ar), 8.20 + 0.95 * math.sin(ar), Z_F1, yaw_deg=ang_c + 90.0, pad="WILY_UphRust")
    add_ceiling_fixture(B, 14.20, 7.80, Z_C1_CC, style="troffer")
    # 1F Main Commons ADA Restroom — 100% Solid 4-Walled Interior Suite (U=4.56..9.98, V=11.50..18.25, ZERO windows behind mirror!)
    add_restroom_suite(B, 4.56, 9.98, 11.50, 18.25, Z_F1, Z_C1_CC, ext_walls=(), door_gap=("south", 8.34, 9.66), with_showers=False, stall_side="west")
    # Sunny NE Link Study Concourse (U=10.22..18.42, V=11.50..18.25, open to NE Link & North Courtyard!)
    B.box("IntFurn", "WILY_RugGold", 11.80, 16.80, 12.60, 17.20, Z_F1 + 0.008, Z_F1 + 0.016)
    add_midcentury_sofa(B, 14.30, 16.80, Z_F1, yaw_deg=180.0, length=2.05, uph="WILY_UphTeal")
    add_midcentury_sofa(B, 14.30, 13.00, Z_F1, yaw_deg=0.0, length=2.05, uph="WILY_UphGold")
    B.cyl("IntFurn", "WILY_Walnut", 14.30, 14.90, Z_F1 + 0.42, Z_F1 + 0.465, 0.58, segs=24)
    B.cyl("IntFurn", "WILY_Brass", 14.30, 14.90, Z_F1 + 0.056, Z_F1 + 0.412, 0.05, segs=16)
    B.cyl("IntFurn", "WILY_DarkWood", 14.30, 14.90, Z_F1 + 0.020, Z_F1 + 0.048, 0.30, segs=20)
    add_potted_plant(B, 17.40, 17.40, Z_F1, scale=1.05)
    add_ceiling_fixture(B, 14.30, 14.90, Z_C1_CC, style="globe")

    # =========================================================================
    # 3. CENTRAL COMMONS — DAYLIT LOWER LEVEL: POT N' DERBY LOUNGE & CENTRAL LAUNDRY (Z_F0 = -1.00 .. Z_C0 = 1.48 m!)
    # =========================================================================
    B.box("IntFloor", "WILY_CorridorTile", cc_u0, cc_u1, cc_v0, -1.82, Z_G_BOT, Z_F0)  # Pot N' Derby Floor
    B.box("IntFloor", "WILY_RestroomTile", cc_u0, cc_u1, -1.80, cc_v1, Z_G_BOT, Z_F0)  # Central Laundry Floor
    # Ceiling punched cleanly at the Lobby->Pot N' Derby central staircase opening (U=-11.20..-7.20, V=-1.75..+2.95!)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, cc_v0, -1.78, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, -11.24, -1.76, 2.98, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", -7.16, cc_u1, -1.76, 2.98, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, 3.00, cc_v1, Z_C0, Z_C0 + 0.04)
    # Partition separating Pot N' Derby (South) from Central Commercial Laundry (North) — doorway cleanly WEST of closed stair soffit!
    add_int_wall_v(B, -1.80, cc_u0 + 0.03, cc_u1 - 0.03, Z_F0, Z_C0, doors=[(-15.20, -13.00, 2.25), (4.50, 6.80, 2.25)])

    # --- 3a. HISTORIC POT N' DERBY RECREATION LOUNGE (U = -17.9..+18.4, V = -29.0..-2.0) ---
    # Vintage Walnut Feature Wall + Packed POT N' DERBY LOUNGE Crest Sign + 4 Structural Architectural Columns!
    B.box("IntTrim", "WILY_Walnut", -4.60, 4.60, -2.02, -1.94, Z_F0 + 0.02, Z_C0 - 0.02)
    B.uv_panel("IntFurn", "WILY_PotNDerbySign",
               (-3.60, -2.032, Z_F0 + 1.15), (3.60, -2.032, Z_F0 + 1.15),
               (3.60, -2.032, Z_F0 + 2.25), (-3.60, -2.032, Z_F0 + 2.25))
    for col_u, col_v in ((-9.2, -10.5), (4.2, -10.5), (-9.2, -22.5), (4.2, -22.5)):
        B.box("IntTrim", "WILY_Walnut", col_u - 0.28, col_u + 0.28, col_v - 0.28, col_v + 0.28, Z_F0 + 0.016, Z_F0 + 1.10)
        B.box("IntTrim", "WILY_Brass", col_u - 0.29, col_u + 0.29, col_v - 0.29, col_v + 0.29, Z_F0 + 1.108, Z_F0 + 1.14)
        B.box("IntWall", "WILY_Plaster", col_u - 0.26, col_u + 0.26, col_v - 0.26, col_v + 0.26, Z_F0 + 1.148, Z_C0 - 0.012)
    # Twin Championship Emerald-Felt Billiards Tables + 3-Shade Hanging Billiard Pendants!
    for pt_u, pt_v in ((-5.20, -14.80), (-5.20, -21.20)):
        B.box("IntFurn", "WILY_Walnut", pt_u - 1.35, pt_u + 1.35, pt_v - 0.75, pt_v + 0.75, Z_F0 + 0.68, Z_F0 + 0.82)
        B.box("IntFurn", "WILY_PoolFelt", pt_u - 1.22, pt_u + 1.22, pt_v - 0.62, pt_v + 0.62, Z_F0 + 0.828, Z_F0 + 0.855)
        for lu in (pt_u - 1.15, pt_u + 1.15):
            for lv in (pt_v - 0.58, pt_v + 0.58):
                B.cyl("IntFurn", "WILY_DarkWood", lu, lv, Z_F0 + 0.016, Z_F0 + 0.672, 0.075, segs=16)
        B.rod("IntFurn", "WILY_Oak", (pt_u - 1.10, pt_v - 0.35, Z_F0 + 0.875), (pt_u + 0.20, pt_v - 0.10, Z_F0 + 0.875), 0.010, 0.007, segs=8)
        for bk, (bu_o, bv_o, bm) in enumerate([(0.45, 0.0, "WILY_UphGold"), (0.52, 0.04, "WILY_UphRust"), (0.52, -0.04, "WILY_UphNavy"), (-0.55, 0.0, "WILY_Pillow")]):
            B.cyl("IntFurn", bm, pt_u + bu_o, pt_v + bv_o, Z_F0 + 0.862, Z_F0 + 0.916, 0.028, segs=14)
        add_ceiling_fixture(B, pt_u, pt_v, Z_C0, style="billiard")

    # Championship Navy Ping-Pong Table + Foosball Table + 2 Retro Arcade Cabinets!
    pp_u, pp_v = 2.60, -16.20
    B.box("IntFurn", "WILY_PingPongBlue", pp_u - 1.38, pp_u + 1.38, pp_v - 0.76, pp_v + 0.76, Z_F0 + 0.74, Z_F0 + 0.78)
    B.box("IntFurn", "WILY_Whiteboard", pp_u - 0.015, pp_u + 0.015, pp_v - 0.78, pp_v + 0.78, Z_F0 + 0.788, Z_F0 + 0.94)
    for lu in (pp_u - 1.10, pp_u + 1.10):
        for lv in (pp_v - 0.58, pp_v + 0.58):
            B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.732, 0.025, segs=12)
    # Foosball table w/ chrome player rods!
    fb_u, fb_v = 2.60, -22.20
    B.box("IntFurn", "WILY_Walnut", fb_u - 0.72, fb_u + 0.72, fb_v - 0.40, fb_v + 0.40, Z_F0 + 0.66, Z_F0 + 0.88)
    B.box("IntFurn", "WILY_PoolFelt", fb_u - 0.64, fb_u + 0.64, fb_v - 0.34, fb_v + 0.34, Z_F0 + 0.888, Z_F0 + 0.905)
    for lu in (fb_u - 0.62, fb_u + 0.62):
        for lv in (fb_v - 0.32, fb_v + 0.32):
            B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.652, 0.032, segs=10)
    for ru_f in (-0.45, -0.15, 0.15, 0.45):
        B.rod("IntFurn", "WILY_Stainless", (fb_u + ru_f, fb_v - 0.62, Z_F0 + 0.84), (fb_u + ru_f, fb_v + 0.62, Z_F0 + 0.84), 0.010, 0.010, segs=8)
    # 2 Retro Arcade Cabinets along East Pot N' Derby Wall!
    for av_c in (-13.5, -15.2):
        B.box("IntFurn", "WILY_Charcoal", 17.35, 18.25, av_c - 0.42, av_c + 0.42, Z_F0 + 0.016, Z_F0 + 1.82)
        B.box("IntFurn", "WILY_UphGold", 17.32, 17.34, av_c - 0.36, av_c + 0.36, Z_F0 + 1.56, Z_F0 + 1.76)
        B.box("IntFurn", "WILY_MonitorScreen", 17.32, 17.34, av_c - 0.32, av_c + 0.32, Z_F0 + 1.02, Z_F0 + 1.48)
        B.box("IntFurn", "WILY_UphRust", 17.12, 17.34, av_c - 0.38, av_c + 0.38, Z_F0 + 0.86, Z_F0 + 0.96)

    # Twin Retro Pot N' Derby Casual Sofa Lounges (West & South-East) + 4 Bistro Cafe Tables beside Illuminated Snack Bar!
    for lx_c, ly_c, rmat_d in ((-13.80, -15.00, "WILY_RugGold"), (12.20, -21.20, "WILY_RugTeal")):
        B.box("IntFurn", rmat_d, lx_c - 2.70, lx_c + 2.70, ly_c - 3.30, ly_c + 3.30, Z_F0 + 0.008, Z_F0 + 0.016)
        add_midcentury_sofa(B, lx_c, ly_c + 2.30, Z_F0, yaw_deg=180.0, length=2.15, uph="WILY_UphRust")
        add_midcentury_sofa(B, lx_c, ly_c - 2.30, Z_F0, yaw_deg=0.0, length=2.15, uph="WILY_UphTeal")
        B.box("IntFurn", "WILY_Walnut", lx_c - 0.90, lx_c + 0.90, ly_c - 0.45, ly_c + 0.45, Z_F0 + 0.42, Z_F0 + 0.465)
        for lu in (lx_c - 0.78, lx_c + 0.78):
            for lv in (ly_c - 0.34, ly_c + 0.34):
                B.cyl("IntFurn", "WILY_DarkWood", lu, lv, Z_F0 + 0.020, Z_F0 + 0.415, 0.022, segs=10)
    # 4 Bistro Cafe Tables w/ Chairs in front of Illuminated Snack Bar!
    for bt_u, bt_v in ((9.2, -10.8), (13.8, -10.8), (9.2, -14.4), (13.8, -14.4)):
        B.cyl("IntFurn", "WILY_Oak", bt_u, bt_v, Z_F0 + 0.72, Z_F0 + 0.76, 0.54, segs=20)
        B.cyl("IntFurn", "WILY_Charcoal", bt_u, bt_v, Z_F0 + 0.016, Z_F0 + 0.712, 0.036, segs=12)
        add_chair(B, bt_u - 0.74, bt_v, Z_F0, yaw_deg=-90.0, pad="WILY_UphGold")
        add_chair(B, bt_u + 0.74, bt_v, Z_F0, yaw_deg=90.0, pad="WILY_UphGold")
    # Illuminated Snack/Beverage Bar + Back-Bar Walnut Shelving, Stainless Soda Fountain, 5 Bar Stools & Warm Pendants!
    B.box("IntFurn", "WILY_Walnut", 8.00, 15.80, -6.20, -5.45, Z_F0 + 0.016, Z_F0 + 0.98)
    B.box("IntFurn", "WILY_Granite", 7.90, 15.90, -6.32, -5.40, Z_F0 + 0.988, Z_F0 + 1.04)
    B.box("IntFurn", "WILY_Walnut", 8.20, 15.60, -2.55, -2.08, Z_F0 + 0.016, Z_F0 + 1.95)
    B.box("IntFurn", "WILY_Stainless", 11.20, 12.60, -2.65, -2.15, Z_F0 + 0.96, Z_F0 + 1.65)
    for su in (8.80, 10.30, 11.80, 13.30, 14.80):
        B.cyl("IntFurn", "WILY_Charcoal", su, -6.85, Z_F0 + 0.016, Z_F0 + 0.68, 0.024, segs=16)
        B.cyl("IntFurn", "WILY_Charcoal", su, -6.85, Z_F0 + 0.016, Z_F0 + 0.045, 0.20, segs=24)
        B.cyl("IntFurn", "WILY_Stainless", su, -6.85, Z_F0 + 0.24, Z_F0 + 0.256, 0.16, segs=24)
        B.cyl("IntFurn", "WILY_UphRust", su, -6.85, Z_F0 + 0.688, Z_F0 + 0.74, 0.18, segs=24)
    # Dense grid of 15 overhead ceiling fixtures illuminating EVERY corner of Pot N' Derby!
    for lu_p in (-13.8, -5.2, 2.6, 11.8):
        for lv_p in (-25.0, -17.5, -10.5, -5.2):
            if (lu_p == -5.2 and lv_p in (-17.5, -25.0)):
                continue
            add_ceiling_fixture(B, lu_p, lv_p, Z_C0, style="globe" if lv_p == -5.2 and lu_p > 5 else "troffer")
    # Potted ficus plants & Purdue gold/black framed pennants along walls!
    for pu_d, pv_d in ((-16.8, -26.8), (16.8, -26.8), (7.0, -5.6)):
        add_potted_plant(B, pu_d, pv_d, Z_F0, scale=1.05)

    # --- 3b. CENTRAL COMMERCIAL LAUNDRY ROOM (U = -17.9..+18.4, V = +4.2..+18.2, Z_F0 = -1.00 m!) ---
    # 12 Articulated Front-Load Commercial Stainless Washers & Dryers (rotary chrome dials, detergent drawers, circular glass drums!)
    for row_v, sgn_d in ((6.20, +1), (14.40, -1)):
        for k in range(6):
            wu = -4.50 + k * 1.45
            B.box("IntFurn", "WILY_Stainless", wu, wu + 1.12, row_v - 0.44, row_v + 0.44, Z_F0 + 0.016, Z_F0 + 1.18)
            dv = (row_v + 0.45) if sgn_d > 0 else (row_v - 0.45)
            # Circular front-loading glass drum door + chrome handle + control fascia + rotary chrome dials + detergent drawer!
            B.rod("IntFurn", "WILY_Charcoal", (wu + 0.56, dv, Z_F0 + 0.58), (wu + 0.56, dv + sgn_d * 0.04, Z_F0 + 0.58), 0.28, 0.26, segs=22)
            B.rod("IntFurn", "WILY_MonitorScreen", (wu + 0.56, dv + sgn_d * 0.042, Z_F0 + 0.58), (wu + 0.56, dv + sgn_d * 0.056, Z_F0 + 0.58), 0.21, 0.20, segs=20)
            B.box("IntFurn", "WILY_Charcoal", wu + 0.14, wu + 0.98, dv - 0.01, dv + 0.01, Z_F0 + 0.96, Z_F0 + 1.12)
            B.box("IntFurn", "WILY_Stainless", wu + 0.18, wu + 0.42, dv + sgn_d * 0.014, dv + sgn_d * 0.022, Z_F0 + 0.99, Z_F0 + 1.09)
            for dk in (0.60, 0.74, 0.88):
                B.rod("IntFurn", "WILY_Stainless", (wu + dk, dv + sgn_d * 0.012, Z_F0 + 1.04), (wu + dk, dv + sgn_d * 0.030, Z_F0 + 1.04), 0.026, 0.022, segs=12)
    # 2 Central Solid-Oak Laundry Folding Islands w/ sculpted multi-tier folded linen stacks + 2 Rolling Chrome-Wire Laundry Carts!
    for fu in (-2.50, 2.20):
        B.box("IntFurn", "WILY_Oak", fu - 1.65, fu + 1.65, 9.70, 10.90, Z_F0 + 0.84, Z_F0 + 0.89)
        for lu in (fu - 1.50, fu + 1.50):
            for lv in (9.82, 10.78):
                B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.832, 0.028, segs=12)
        # Softly layered multi-color folded towel stacks (white, gold, navy, rust!)
        for idx_s, (su_o, smat) in enumerate(((-0.85, "WILY_Pillow"), (-0.20, "WILY_UphGold"), (0.45, "WILY_UphNavy"), (1.00, "WILY_UphRust"))):
            for lt in range(3):
                zt0 = Z_F0 + 0.898 + lt * 0.048
                B.box("IntFurn", smat, fu + su_o - 0.22, fu + su_o + 0.22, 10.04 + lt * 0.01, 10.56 - lt * 0.01, zt0, zt0 + 0.040)
    # 2 Rolling Chrome-Wire Laundry Carts (open tubular top rail + hollow canvas hamper walls + folded laundry inside!)
    for cu_lc, cv_lc in ((-6.80, 9.80), (6.80, 10.80)):
        B.box("IntFurn", "WILY_Stainless", cu_lc - 0.45, cu_lc + 0.45, cv_lc - 0.30, cv_lc + 0.30, Z_F0 + 0.16, Z_F0 + 0.20)
        for lu in (cu_lc - 0.40, cu_lc + 0.40):
            for lv in (cv_lc - 0.26, cv_lc + 0.26):
                B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.15, 0.045, segs=10)
                B.cyl("IntFurn", "WILY_Stainless", lu, lv, Z_F0 + 0.21, Z_F0 + 0.80, 0.015, segs=8)
        # Continuous stainless top rim rails
        for lv_r in (cv_lc - 0.26, cv_lc + 0.26):
            B.rod("IntFurn", "WILY_Stainless", (cu_lc - 0.40, lv_r, Z_F0 + 0.80), (cu_lc + 0.40, lv_r, Z_F0 + 0.80), 0.014, 0.014, segs=8)
        for lu_r in (cu_lc - 0.40, cu_lc + 0.40):
            B.rod("IntFurn", "WILY_Stainless", (lu_r, cv_lc - 0.26, Z_F0 + 0.80), (lu_r, cv_lc + 0.26, Z_F0 + 0.80), 0.014, 0.014, segs=8)
        # Hollow canvas basket walls (4 thin walls open at top + colorful folded towels inside!)
        B.box("IntFurn", "WILY_Pillow", cu_lc - 0.37, cu_lc + 0.37, cv_lc - 0.23, cv_lc - 0.20, Z_F0 + 0.21, Z_F0 + 0.72)
        B.box("IntFurn", "WILY_Pillow", cu_lc - 0.37, cu_lc + 0.37, cv_lc + 0.20, cv_lc + 0.23, Z_F0 + 0.21, Z_F0 + 0.72)
        B.box("IntFurn", "WILY_Pillow", cu_lc - 0.37, cu_lc - 0.34, cv_lc - 0.19, cv_lc + 0.19, Z_F0 + 0.21, Z_F0 + 0.72)
        B.box("IntFurn", "WILY_Pillow", cu_lc + 0.34, cu_lc + 0.37, cv_lc - 0.19, cv_lc + 0.19, Z_F0 + 0.21, Z_F0 + 0.72)
        B.box("IntFurn", "WILY_UphNavy", cu_lc - 0.28, cu_lc + 0.02, cv_lc - 0.16, cv_lc + 0.16, Z_F0 + 0.22, Z_F0 + 0.62)
        B.box("IntFurn", "WILY_UphGold", cu_lc + 0.04, cu_lc + 0.30, cv_lc - 0.15, cv_lc + 0.15, Z_F0 + 0.22, Z_F0 + 0.66)
    # Commercial stainless utility sink along East laundry wall + wall detergent vending dispenser!
    B.box("IntFurn", "WILY_Stainless", 16.90, 18.10, 9.40, 10.80, Z_F0 + 0.66, Z_F0 + 0.92)
    for lu in (16.98, 18.02):
        for lv in (9.48, 10.72):
            B.cyl("IntFurn", "WILY_Stainless", lu, lv, Z_F0 + 0.018, Z_F0 + 0.652, 0.022, segs=10)
    B.cyl("IntFurn", "WILY_Stainless", 18.00, 10.10, Z_F0 + 0.928, Z_F0 + 1.24, 0.016, segs=10)
    B.box("IntFurn", "WILY_UphGold", 17.65, 18.22, 11.40, 12.60, Z_F0 + 0.020, Z_F0 + 1.85)
    B.box("IntFurn", "WILY_Charcoal", 17.60, 17.64, 11.55, 12.45, Z_F0 + 0.95, Z_F0 + 1.65)
    for lu_l in (-12.5, -6.0, 0.0, 6.0, 12.5):
        add_ceiling_fixture(B, lu_l, 10.30, Z_C0, style="troffer")


# ---------------------------------------------------------------------------
# Calibrated Native Invisible Cycles Interior Area Lights (0 Bad Visible Lights!)
# ---------------------------------------------------------------------------
def add_native_lights(coll, root_obj):
    specs = [
        # Central Commons 1F (Z = 4.92 strictly below Z_C1_CC = 5.20!)
        ("CC1_Lounge_W",  -11.20, -20.50, 4.92, 6.5, 6.5, 680, (1.0, 0.94, 0.84)),
        ("CC1_Lounge_C",    0.20, -20.50, 4.92, 6.5, 6.5, 720, (1.0, 0.94, 0.84)),
        ("CC1_Lounge_E",   11.60, -20.50, 4.92, 6.5, 6.5, 680, (1.0, 0.94, 0.84)),
        ("CC1_Lobby_W",   -13.50,  -4.50, 4.92, 5.5, 5.5, 620, (1.0, 0.95, 0.86)),
        ("CC1_Lobby_St",   -9.20,   0.50, 4.92, 4.5, 4.5, 540, (1.0, 0.95, 0.86)),
        ("CC1_Lobby_C",     0.20,  -4.50, 4.92, 6.0, 5.5, 680, (1.0, 0.95, 0.86)),
        ("CC1_Lobby_E",    11.60,  -4.50, 4.92, 5.5, 5.5, 600, (1.0, 0.95, 0.86)),
        ("CC1_Desk",        0.20,   1.60, 4.92, 6.0, 3.0, 520, (1.0, 0.95, 0.88)),
        ("CC1_Acad_W",    -12.50,  11.20, 4.92, 5.5, 6.0, 620, (0.99, 0.98, 0.94)),
        ("CC1_Acad_E",     -3.00,  11.20, 4.92, 5.5, 6.0, 620, (0.99, 0.98, 0.94)),
        ("CC1_Kitchen",    14.20,   7.80, 4.92, 4.2, 4.2, 460, (0.98, 0.99, 1.00)),
        ("CC1_Restroom",    7.25,  14.85, 4.92, 3.8, 4.2, 440, (0.98, 0.99, 1.00)),
        ("CC1_NELinkNook", 14.30,  14.90, 4.92, 4.5, 4.5, 460, (1.0, 0.95, 0.86)),
        ("CC1_NorthBump",   3.00,  20.70, 3.45, 7.5, 2.4, 420, (0.98, 0.99, 1.00)),
        # All 4 Connecting Links on BOTH 1F & Lower Level (eliminating dark back doorway in Central Laundry!)
        ("CC1_Link_SW",   -24.40, -26.45, 4.55, 5.5, 3.2, 400, (1.0, 0.95, 0.86)),
        ("CC1_Link_SE",    24.95, -26.45, 4.55, 5.5, 3.2, 400, (1.0, 0.95, 0.86)),
        ("CC1_Link_NW",   -24.40,  15.00, 4.55, 5.5, 3.6, 400, (1.0, 0.95, 0.86)),
        ("CC1_Link_NE",    24.95,  15.00, 4.55, 5.5, 3.6, 400, (1.0, 0.95, 0.86)),
        ("CC0_Link_SW",   -24.40, -26.45, 1.24, 5.5, 3.2, 380, (0.98, 0.98, 0.96)),
        ("CC0_Link_SE",    24.95, -26.45, 1.24, 5.5, 3.2, 380, (0.98, 0.98, 0.96)),
        ("CC0_Link_NW",   -24.40,  15.00, 1.24, 5.5, 3.6, 420, (0.98, 0.99, 1.00)),
        ("CC0_Link_NE",    24.95,  15.00, 1.24, 5.5, 3.6, 420, (0.98, 0.99, 1.00)),
        ("NW_Link_1F",    -37.20,  53.60, 4.82, 6.5, 5.5, 560, (1.0, 0.95, 0.86)),
        ("NW_Link_0F",    -37.20,  53.60, 1.24, 6.5, 5.5, 520, (0.99, 0.97, 0.92)),
        # Central Commons Lower Level — Bright Pot N' Derby (6 lights!) & Central Laundry (4 lights!)
        ("CC0_Derby_SW",  -12.50, -21.50, 1.24, 6.0, 6.0, 560, (1.0, 0.94, 0.84)),
        ("CC0_Derby_SC",   -1.00, -21.50, 1.24, 6.5, 6.0, 580, (1.0, 0.94, 0.84)),
        ("CC0_Derby_SE",   11.50, -21.50, 1.24, 6.0, 6.0, 560, (1.0, 0.94, 0.84)),
        ("CC0_Derby_NW",  -12.50, -10.50, 1.24, 6.0, 6.0, 560, (1.0, 0.94, 0.84)),
        ("CC0_Derby_NC",   -1.00, -10.50, 1.24, 6.5, 6.0, 580, (1.0, 0.94, 0.84)),
        ("CC0_Derby_NE",   11.50,  -8.50, 1.24, 6.5, 5.5, 620, (1.0, 0.95, 0.86)),
        ("CC0_Laundry_W1",-12.50,  10.30, 1.24, 5.5, 6.0, 560, (0.97, 0.99, 1.00)),
        ("CC0_Laundry_W2", -4.00,  10.30, 1.24, 6.5, 5.5, 580, (0.97, 0.99, 1.00)),
        ("CC0_Laundry_E1",  4.50,  10.30, 1.24, 6.5, 5.5, 580, (0.97, 0.99, 1.00)),
        ("CC0_Laundry_E2", 13.00,  10.30, 1.24, 5.5, 6.0, 560, (0.97, 0.99, 1.00)),
    ]
    # Residential Wings Corridors (ALL 4 LEVELS!), Community Bathrooms, Stairwells & Broad Dorm Room Native Lighting!
    for s_tag, u_mid, u_rm_out, u_rm_in, u_st, v_sts in [
        ("W", -36.56, -40.20, -32.90, -41.40, V_ST_W),
        ("E",  37.16,  40.80,  33.50,  42.00, V_ST_E),
    ]:
        bays_l = wing_bay_centers(v_sts)
        for fl_tag, z_l in (("F0", Z_C0 - 0.22), ("F1", Z_C1 - 0.24), ("F2", Z_C2 - 0.24), ("F3", Z_C3 - 0.24)):
            for cv in (-54.0, -38.0, -22.0, -6.0, 10.0, 26.0, 42.0):
                specs.append((f"{s_tag}_{fl_tag}_Corr_{int(cv)}", u_mid, cv, z_l, 1.8, 7.5, 280, (0.99, 0.97, 0.93)))
            if fl_tag != "F0":
                # Community Bathroom twin lights
                specs.append((f"{s_tag}_{fl_tag}_Bath_S", u_rm_in, 4.80, z_l, 2.8, 2.8, 260, (0.98, 0.99, 1.00)))
                specs.append((f"{s_tag}_{fl_tag}_Bath_N", u_rm_in, 8.20, z_l, 2.8, 2.8, 260, (0.98, 0.99, 1.00)))
            specs.append((f"{s_tag}_{fl_tag}_StairC", u_st, v_sts[1], z_l, 2.2, 2.8, 320, (1.0, 0.96, 0.88)))
        # Broad 2F dorm room native AREA lights (every 2nd bay + probe bays incl. k=4,5,19,20 so EVERY probed room is brightly lit on top of its glowing troffer!)
        for k_rm in (2, 4, 5, 6, 8, 12, 16, 18, 19, 20):
            rm_v = bays_l[k_rm]
            specs.append((f"{s_tag}_F2_RmOut_{k_rm}", u_rm_out, rm_v, Z_C2 - 0.24, 2.4, 2.4, 240, (1.0, 0.96, 0.88)))
            if not (2.2 <= rm_v <= 10.7):
                specs.append((f"{s_tag}_F2_RmIn_{k_rm}",  u_rm_in,  rm_v, Z_C2 - 0.24, 2.4, 2.4, 240, (1.0, 0.96, 0.88)))

    for name, u, v, z, su, sv, energy, col in specs:
        ld = bpy.data.lights.new(f"WILY_Light_{name}", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = su
        ld.size_y = sv
        ld.energy = energy
        ld.color = col
        ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(f"WILY_Light_{name}", ld)
        lo.location = uvz(u, v, z)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root_obj
        coll.objects.link(lo)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = f"Building_{ASSET_ID}"
    coll = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    return sc, coll, root


def main():
    sc, coll, root = reset_scene()
    mats = build_materials()
    B = Builder(coll, mats, root)

    build_exterior(B)
    build_interior(B)
    B.commit_all()
    add_native_lights(coll, root)

    coll["double_rooms"] = len(B.closets)//2
    coll["full_width_closets"] = B.closets.count(1.2192)
    print("Doubles / 4 ft closets / shortest width",len(B.closets)//2,B.closets.count(1.2192),min(B.closets))
    # Preserve exact manifest metadata contract!
    coll["building_id"] = ASSET_ID
    coll["asset_id"] = ASSET_ID
    coll["building_name"] = "Harvey W. Wiley Residence Hall (WILY)"
    coll["address"] = "500 N. Martin Jischke Drive, West Lafayette, IN 47906"
    coll["source_feature_id"] = 290
    coll["local_coordinates"] = True
    coll["placement_origin_xy_m"] = PLACEMENT_ORIGIN_XY
    coll["coordinate_frame"] = "local; master placement marker supplies XY origin"
    coll["second_pass_revision"] = "r03"

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, compress=True)
    print(f"[WILY SECOND PASS] Saved {out_abs} | objects={len(coll.objects)} | materials={len(bpy.data.materials)}")


if __name__ == "__main__":
    main()
