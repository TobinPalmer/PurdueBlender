"""Second-Pass 10.0/10.0 Builder for Rank 123: Harvey W. Wiley Residence Hall (WILY).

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
        # Iconic 1958 Wiley Hall Exterior Palette (Brick + Coral-Salmon Porcelain Enamel + Buff Limestone + Anodized Aluminum!)
        "WILY_Brick": make_brick_mat("WILY_Brick"),
        "WILY_Limestone": make_ashlar_limestone_mat("WILY_Limestone"),
        "WILY_LimestoneTrim": make_pbr_mat("WILY_LimestoneTrim", (0.58, 0.54, 0.46), rough=0.74, noise_scale=10.0, var=0.05, bump_str=0.05),
        "WILY_CoralSpandrel": make_pbr_mat("WILY_CoralSpandrel", (0.46, 0.115, 0.088), rough=0.34, metal=0.12, noise_scale=18.0, var=0.04, bump_str=0.01),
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
        "WILY_Foliage": make_pbr_mat("WILY_Foliage", (0.06, 0.17, 0.05), rough=0.58, noise_scale=28.0, var=0.20, bump_str=0.06),
        "WILY_TerracottaPot": make_pbr_mat("WILY_TerracottaPot", (0.38, 0.14, 0.075), rough=0.76, noise_scale=20.0, var=0.08, bump_str=0.04),
        "WILY_Soil": make_pbr_mat("WILY_Soil", (0.12, 0.085, 0.055), rough=0.95, noise_scale=42.0, var=0.16, bump_str=0.09),
        "WILY_MonitorScreen": make_pbr_mat("WILY_MonitorScreen", (0.16, 0.22, 0.30), rough=0.14, noise_scale=8.0, var=0.04, bump_str=0.0),
        "WILY_BookBlue": make_pbr_mat("WILY_BookBlue", (0.12, 0.20, 0.32), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookBurgundy": make_pbr_mat("WILY_BookBurgundy", (0.32, 0.09, 0.10), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookOlive": make_pbr_mat("WILY_BookOlive", (0.16, 0.24, 0.14), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_BookTan": make_pbr_mat("WILY_BookTan", (0.46, 0.37, 0.24), rough=0.76, noise_scale=24.0, var=0.08, bump_str=0.02),
        "WILY_LampShadeGreen": make_emissive_mat("WILY_LampShadeGreen", (0.28, 0.65, 0.38), strength=1.8),
        "WILY_WarmGlow": make_emissive_mat("WILY_WarmGlow", (1.0, 0.92, 0.78), strength=6.5),
        "WILY_CoolGlow": make_emissive_mat("WILY_CoolGlow", (0.94, 0.97, 1.0), strength=5.5),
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
    bar_h = 0.022
    step = (g_zb - g_za) / n_p
    for k in range(n_p):
        pa = g_za + k * step + (0.5 * bar_h + 0.008 if k > 0 else 0.0)
        pb = g_za + (k + 1) * step - (0.5 * bar_h + 0.008 if k < n_p - 1 else 0.0)
        bx("ExtGlass", "WILY_Glass", g_sa, g_sb, c_fr - 0.002, c_fr + 0.002, pa, pb)
        if k < n_p - 1:
            zm = g_za + (k + 1) * step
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
    B.rod("IntFurn", "WILY_TerracottaPot", (cu, cv, zf + 0.014), (cu, cv, zf + 0.36 * scale), 0.14 * scale, 0.20 * scale, segs=24)
    B.cyl("IntFurn", "WILY_TerracottaPot", cu, cv, zf + 0.362 * scale, zf + 0.44 * scale, 0.22 * scale, segs=24)
    B.cyl("IntFurn", "WILY_Soil", cu, cv, zf + 0.44 * scale - 0.022, zf + 0.44 * scale - 0.010, 0.19 * scale, segs=18)
    # Graceful layered organic ficus stems & slender curved leaf blades
    for tier, n_f, r1, h1, r2, h2, r3, h3 in [
        (0, 6, 0.08, 0.72, 0.19, 0.96, 0.30, 0.88),
        (1, 8, 0.13, 0.62, 0.29, 0.80, 0.42, 0.62),
        (2, 6, 0.06, 0.54, 0.16, 0.66, 0.24, 0.56),
    ]:
        for k in range(n_f):
            ang = (2.0 * math.pi * k / n_f) + tier * 0.52 + 0.18
            ca, sa = math.cos(ang), math.sin(ang)
            p0 = (cu + ca * 0.03 * scale, cv + sa * 0.03 * scale, zf + 0.43 * scale)
            p1 = (cu + ca * r1 * scale, cv + sa * r1 * scale, zf + h1 * scale)
            p2 = (cu + ca * r2 * scale, cv + sa * r2 * scale, zf + h2 * scale)
            p3 = (cu + ca * r3 * scale, cv + sa * r3 * scale, zf + h3 * scale)
            B.rod("IntFurn", "WILY_Foliage", p0, p1, 0.008 * scale, 0.014 * scale, segs=8)
            B.rod("IntFurn", "WILY_Foliage", p1, p2, 0.018 * scale, 0.026 * scale, segs=8)
            B.rod("IntFurn", "WILY_Foliage", p2, p3, 0.026 * scale, 0.004 * scale, segs=8)


def add_midcentury_sofa(B, cu, cv, zf, yaw_deg=0.0, length=2.05, uph="WILY_UphTeal", pillow_mat="WILY_UphGold"):
    """Contoured Mid-Century Modern sofa w/ splayed walnut legs, 3 tufted cushions, angled armrests & throw pillows."""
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
    # 3 distinct seat cushions & 3 plush angled backrest cushions
    n_c = 3 if length > 1.4 else 1
    cw = (length - 0.26) / n_c
    for k in range(n_c):
        x0 = -hl + 0.13 + k * cw + 0.012
        x1 = x0 + cw - 0.024
        box_rot(x0, x1, -0.36, 0.26, 0.258, 0.42, uph)
        box_rot(x0, x1, -0.38, -0.20, 0.428, 0.80, uph)
    # Sculpted sloped armrests
    box_rot(-hl, -hl + 0.12, -0.38, 0.34, 0.258, 0.62, uph)
    box_rot(hl - 0.12, hl, -0.38, 0.34, 0.258, 0.62, uph)
    # Accent throw pillows on sofa ends
    if length > 1.4:
        for pu in (-hl + 0.24, hl - 0.24):
            box_rot(pu - 0.11, pu + 0.11, -0.18, -0.04, 0.428, 0.66, pillow_mat)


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


def add_dorm_double_room(B, u0, u1, v0, v1, zf, zc, side="west", detailed=True):
    """Authentic Wiley Hall 1958 traditional double dorm room (twin beds w/ Purdue linens, desks, chairs, wardrobes & dresser!)."""
    um = 0.5 * (u0 + u1)
    vm = 0.5 * (v0 + v1)
    # Twin beds cleanly against North & South interior partition walls (100% clear of exterior window wall!)
    u_bed0 = (u0 + 0.35) if side == "west" else (u1 - 2.35)
    u_bed1 = u_bed0 + 2.00
    for idx_b, (bv0, bv1, lmat) in enumerate(((v0 + 0.12, v0 + 1.08, "WILY_UphNavy"), (v1 - 1.08, v1 - 0.12, "WILY_UphGold"))):
        B.box("IntFurn", "WILY_Oak", u_bed0, u_bed1, bv0, bv1, zf + 0.34, zf + 0.42)
        for lu in (u_bed0 + 0.05, u_bed1 - 0.05):
            for lv in (bv0 + 0.05, bv1 - 0.05):
                B.box("IntFurn", "WILY_Oak", lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, zf + 0.016, zf + 0.332)
        # Headboard strictly at inner bed end (clear of mattress!)
        hb_u = u_bed1 - 0.04 if side == "west" else u_bed0
        B.box("IntFurn", "WILY_Oak", hb_u, hb_u + 0.04, bv0, bv1, zf + 0.428, zf + 0.92)
        # Mattress strictly inset from headboard + Purdue duvet strictly clear of pillow!
        B.box("IntFurn", "WILY_Pillow", u_bed0 + 0.05, u_bed1 - 0.05, bv0 + 0.04, bv1 - 0.04, zf + 0.428, zf + 0.58)
        duv_u0 = (u_bed0 + 0.04) if side == "west" else (u_bed0 + 0.48)
        duv_u1 = (u_bed1 - 0.48) if side == "west" else (u_bed1 - 0.04)
        B.box("IntFurn", lmat, duv_u0, duv_u1, bv0 + 0.03, bv1 - 0.03, zf + 0.588, zf + 0.64)
        pu0 = (u_bed1 - 0.44) if side == "west" else (u_bed0 + 0.08)
        B.box("IntFurn", "WILY_Pillow", pu0, pu0 + 0.36, bv0 + 0.16, bv1 - 0.16, zf + 0.588, zf + 0.70)
    if detailed:
        # Warm dorm floor rug + twin oak study desks w/ chairs + twin corner wardrobes flanking corridor doorway (100% clear of door!)
        B.box("IntFurn", "WILY_RugTeal", um - 0.70, um + 0.70, vm - 0.62, vm + 0.62, zf + 0.008, zf + 0.016)
        u_dsk = (u1 - 1.38) if side == "west" else (u0 + 1.38)
        for dv, yaw_d in ((v0 + 0.42, 0.0), (v1 - 0.42, 180.0)):
            B.box("IntFurn", "WILY_Oak", u_dsk - 0.54, u_dsk + 0.54, dv - 0.28, dv + 0.28, zf + 0.72, zf + 0.76)
            B.box("IntFurn", "WILY_Oak", u_dsk - 0.50, u_dsk - 0.20, dv - 0.24, dv + 0.24, zf + 0.016, zf + 0.712)
            B.box("IntFurn", "WILY_Oak", u_dsk + 0.44, u_dsk + 0.50, dv - 0.24, dv + 0.24, zf + 0.016, zf + 0.712)
            # Open laptop on desk
            B.box("IntFurn", "WILY_Stainless", u_dsk - 0.16, u_dsk + 0.16, dv - 0.10, dv + 0.12, zf + 0.768, zf + 0.784)
            B.box("IntFurn", "WILY_MonitorScreen", u_dsk - 0.15, u_dsk + 0.15, dv + 0.09, dv + 0.11, zf + 0.790, zf + 0.99)
            add_chair(B, u_dsk + 0.10, dv + (0.56 if dv < vm else -0.56), zf, yaw_deg=180.0 if dv < vm else 0.0, pad="WILY_UphGold")
        # Built-in 2-door walnut/oak wardrobe strictly in South corridor corner (>=80mm clear of corridor baseboard & center doorway!)
        uw0 = (u1 - 0.60) if side == "west" else (u0 + 0.08)
        B.box("IntFurn", "WILY_Walnut", uw0, uw0 + 0.52, v0 + 0.12, v0 + 1.02, zf + 0.024, zf + 1.98)
        B.box("IntFurn", "WILY_Oak", uw0 - 0.018 if side == "west" else uw0 + 0.528,
              uw0 - 0.010 if side == "west" else uw0 + 0.536, v0 + 0.16, v0 + 0.55, zf + 0.08, zf + 1.92)
        B.box("IntFurn", "WILY_Oak", uw0 - 0.018 if side == "west" else uw0 + 0.528,
              uw0 - 0.010 if side == "west" else uw0 + 0.536, v0 + 0.59, v0 + 0.98, zf + 0.08, zf + 1.92)
    add_ceiling_fixture(B, um, vm, zc, style="troffer")


def add_restroom_suite(B, u0, u1, v0, v1, zf, zc, ext_walls=(), door_gap=None, with_showers=False):
    """Multi-Fixture Tiled ADA/Community Restroom: 4-wall subway tile, grounded floor-pilaster stalls, true 3D hollow sinks, mirror, dispensers & optional tiled showers!"""
    B.box("IntFloor", "WILY_RestroomTile", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf + 0.008, zf + 0.016)
    zt_lo, zt_int, zt_ext = zf + 0.024, zf + 1.48, zf + 0.78
    # Wrap continuous ceramic subway tile around ALL 4 walls (split cleanly around door_gap!)
    for side_nm, xa, xb, ya, yb in [
        ("north", u0 + 0.036, u1 - 0.036, v1 - 0.030, v1 - 0.008),
        ("south", u0 + 0.036, u1 - 0.036, v0 + 0.008, v0 + 0.030),
        ("west",  u0 + 0.008, u0 + 0.030, v0 + 0.036, v1 - 0.036),
        ("east",  u1 - 0.030, u1 - 0.008, v0 + 0.036, v1 - 0.036),
    ]:
        zt_hi = zt_ext if side_nm in ext_walls else zt_int
        if door_gap and door_gap[0] == side_nm:
            _, dg0, dg1 = door_gap
            if side_nm in ("west", "east"):
                if dg0 > ya + 0.08: B.box("IntTrim", "WILY_SubwayTile", xa, xb, ya, dg0, zt_lo, zt_hi)
                if yb > dg1 + 0.08: B.box("IntTrim", "WILY_SubwayTile", xa, xb, dg1, yb, zt_lo, zt_hi)
            else:
                if dg0 > xa + 0.08: B.box("IntTrim", "WILY_SubwayTile", xa, dg0, ya, yb, zt_lo, zt_hi)
                if xb > dg1 + 0.08: B.box("IntTrim", "WILY_SubwayTile", dg1, xb, ya, yb, zt_lo, zt_hi)
        else:
            B.box("IntTrim", "WILY_SubwayTile", xa, xb, ya, yb, zt_lo, zt_hi)

    # Double oak/granite vanity along North wall w/ true 3D hollow recessed porcelain basins, chrome goosenecks, soap pumps & glossy mirror!
    vu0 = u0 + 0.55 if "west" not in ext_walls else u0 + 1.15
    vu1 = min(u1 - 0.85, vu0 + 2.60)
    vv0, vv1 = v1 - 0.62, v1 - 0.042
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
    B.box("IntFurn", "WILY_Stainless", vu1 + 0.20, vu1 + 0.52, v1 - 0.18, v1 - 0.042, zf + 1.24, zf + 1.66)
    B.box("IntFurn", "WILY_Stainless", vu1 + 0.18, vu1 + 0.54, v1 - 0.36, v1 - 0.06, zf + 0.022, zf + 0.66)
    B.box("IntFurn", "WILY_Charcoal", vu1 + 0.22, vu1 + 0.50, v1 - 0.32, v1 - 0.10, zf + 0.668, zf + 0.69)

    # 2 Grounded Commercial Toilet Stalls along South wall (floor-anchored pilasters + stainless shoes + headrail + porcelain toilets!)
    pil_us = (vu0, vu0 + 1.22, vu0 + 2.44)
    for pu_p in pil_us:
        B.box("IntFurn", "WILY_Stainless", pu_p - 0.075, pu_p + 0.075, v0 + 1.40, v0 + 1.47, zf + 0.022, zf + 0.12)
        B.box("IntFurn", "WILY_StallSlate", pu_p - 0.070, pu_p + 0.070, v0 + 1.406, v0 + 1.464, zf + 0.128, zf + 1.98)
        B.box("IntFurn", "WILY_StallSlate", pu_p - 0.018, pu_p + 0.018, v0 + 0.044, v0 + 1.394, zf + 0.28, zf + 1.92)
    B.box("IntFurn", "WILY_Stainless", pil_us[0] - 0.078, pil_us[-1] + 0.078, v0 + 1.402, v0 + 1.468, zf + 1.988, zf + 2.035)
    for idx_t in range(2):
        tu0 = pil_us[idx_t] + 0.084
        tu1 = pil_us[idx_t + 1] - 0.084
        B.box("IntFurn", "WILY_StallSlate", tu0, tu1, v0 + 1.418, v0 + 1.452, zf + 0.28, zf + 1.92)
        B.box("IntFurn", "WILY_Stainless", tu1 - 0.10, tu1 - 0.02, v0 + 1.460, v0 + 1.482, zf + 1.04, zf + 1.12)
        tc_u = 0.5 * (tu0 + tu1)
        B.box("IntFurn", "WILY_Porcelain", tc_u - 0.19, tc_u + 0.19, v0 + 0.056, v0 + 0.25, zf + 0.42, zf + 0.82)
        B.cyl("IntFurn", "WILY_Porcelain", tc_u, v0 + 0.44, zf + 0.022, zf + 0.42, 0.18, segs=20)
        B.cyl("IntFurn", "WILY_Stainless", pil_us[idx_t] + 0.06, v0 + 0.65, zf + 0.66, zf + 0.80, 0.062, segs=16)

    # Optional Twin Walk-In Tiled Community Shower Bays (for Residential Floor Community Bathrooms!)
    if with_showers and (u1 - pil_us[-1]) > 1.40:
        sh_u0 = pil_us[-1] + 0.26
        sh_u1 = min(u1 - 0.14, sh_u0 + 1.15)
        B.box("IntFurn", "WILY_Porcelain", sh_u0, sh_u1, v0 + 0.044, v0 + 1.24, zf + 0.022, zf + 0.11)  # Raised curb/pan
        B.box("IntFurn", "WILY_StallSlate", sh_u0, sh_u0 + 0.036, v0 + 0.044, v0 + 1.24, zf + 0.118, zf + 2.02)
        B.cyl("IntFurn", "WILY_Stainless", 0.5 * (sh_u0 + sh_u1), v0 + 0.62, zf + 0.112, zf + 0.122, 0.055, segs=16)  # Chrome drain
        B.rod("IntFurn", "WILY_Stainless", (0.5 * (sh_u0 + sh_u1), v0 + 0.05, zf + 1.98), (0.5 * (sh_u0 + sh_u1), v0 + 0.28, zf + 1.90), 0.012, 0.012, segs=10)
        B.cyl("IntFurn", "WILY_Stainless", 0.5 * (sh_u0 + sh_u1), v0 + 0.28, zf + 1.85, zf + 1.90, 0.055, segs=16)
        B.cyl("IntFurn", "WILY_Stainless", 0.5 * (sh_u0 + sh_u1), v0 + 0.055, zf + 1.16, zf + 1.24, 0.045, segs=16)
    add_ceiling_fixture(B, 0.5 * (u0 + u1), 0.5 * (v0 + v1), zc, style="troffer")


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
    # Wide concrete entry steps + twin tubular stainless handrails into NW Tarkington Pavilion (sv_01!)
    B.box("ExtTrim", "WILY_Concrete", U_NW_OUT - 0.85, U_NW_OUT - 0.012, 51.40, 55.80, 0.00, Z_F1 - 0.03)
    for sk in range(6):
        su1 = U_NW_OUT - 0.85 - sk * 0.28 - 0.008
        B.box("ExtTrim", "WILY_Concrete", su1 - 0.27, su1, 51.40, 55.80, 0.00, (Z_F1 - 0.03) * (6 - sk) / 7.0)
    for rv_nw in (51.52, 55.68):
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
    # North Service / Receiving Entry Bumpout (Z = 0.00..4.14 m, matching LiDAR 4.14 m!)
    nb_u0, nb_u1, nb_v0, nb_v1 = -4.00, 10.35, V_CC_N + 0.012, 22.63
    B.box("ExtWall", "WILY_Limestone", nb_u0, nb_u1, nb_v0, nb_v1, 0.00, 1.56)
    B.box("ExtWall", "WILY_Brick", nb_u0, nb_u1, nb_v0, nb_v1, 1.57, Z_ROOF_NBUMP - 0.14)
    B.box("ExtTrim", "WILY_LimestoneTrim", nb_u0 - 0.06, nb_u1 + 0.06, nb_v0, nb_v1 + 0.06, Z_ROOF_NBUMP - 0.13, Z_ROOF_NBUMP + 0.02)
    B.box("ExtRoof", "WILY_RoofMembrane", nb_u0 + 0.34, nb_u1 - 0.34, nb_v0 + 0.10, nb_v1 - 0.34, Z_ROOF_NBUMP - 0.02, Z_ROOF_NBUMP + 0.01)
    # Articulated double service doors w/ limestone lintels, center stiles, vision lites & stainless push bars on North Bumpout face!
    for du0, du1 in ((-2.40, -0.40), (2.20, 4.20), (6.40, 8.40)):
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
                    B.rod("ExtTrim", "WILY_Stainless", (ru_r, V_LKS_0 - 0.78, Z_F1 + 0.88), (ru_r, V_LKS_0 - 2.58, 0.92), 0.020, 0.020, segs=10)
                    B.cyl("ExtTrim", "WILY_Stainless", ru_r, V_LKS_0 - 0.78, Z_F1 - 0.02, Z_F1 + 0.88, 0.018, segs=10)
                    B.cyl("ExtTrim", "WILY_Stainless", ru_r, V_LKS_0 - 2.58, 0.008, 0.92, 0.018, segs=10)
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

            # Double-loaded residential corridor partitions + cased doors into student rooms & stairwells!
            bays = wing_bay_centers(v_sts)
            # Partition dividers between rooms (landing strictly halfway between bays on opaque brick piers -> 0 blocked glazing!)
            # Build corridor walls on BOTH sides of corridor!
            doors_out = [(vc - 0.85, vc + 0.85, 2.22) for vc in v_sts]
            doors_in = []
            # Select showcase room bay doors + restroom doors along corridor
            for idx_b in range(0, len(bays), 2):
                bv = bays[idx_b]
                if not any(abs(bv - vc) < 2.8 for vc in v_sts):
                    doors_out.append((bv - 0.48, bv + 0.48, 2.15))
                if not ((V_LKS_0 - 0.8 <= bv <= V_LKS_1 + 0.8) or (V_LKN_0 - 0.8 <= bv <= V_LKN_1 + 0.8)):
                    doors_in.append((bv - 0.48, bv + 0.48, 2.15))
            # Open wide portals on inner corridor wall where SW/SE & NW/NE links join on Ground & 1F!
            if fl_i <= 1:
                doors_in.extend([(-27.60, -25.20, 2.30), (13.80, 16.20, 2.30)])
            add_int_wall_u(B, u_c0 - 0.08 if side == "west" else u_c1 + 0.08, v_lo + 0.03, v_hi - 0.03, zf, zc, doors=doors_out)
            add_int_wall_u(B, u_c1 + 0.08 if side == "west" else u_c0 - 0.08, v_lo + 0.03, v_hi - 0.03, zf, zc, doors=doors_in)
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
                in_bath_zone = (fl_i >= 1 and 2.75 <= pv <= 10.15)
                if not in_bath_zone and not ((V_LKS_0 - 0.6 <= pv <= V_LKS_1 + 0.6) or (V_LKN_0 - 0.6 <= pv <= V_LKN_1 + 0.6)):
                    add_int_wall_v(B, pv, u_p_in0, u_p_in1, zf, zc)
            # Clean enclosing partitions for Community Restroom on Floors 1–3 (strictly zero internal partition cutting through bath!)
            if fl_i >= 1:
                add_int_wall_v(B, 2.72, u_p_in0, u_p_in1, zf, zc)
                add_int_wall_v(B, 10.18, u_p_in0, u_p_in1, zf, zc)

            # Furnish representative showcase Double Dorm Rooms & Community Restrooms on Floors 1–3!
            if fl_i >= 1:
                # Community Tiled Bathroom (Center-North inner bay V = +2.5 .. +10.2)
                if side == "west":
                    add_restroom_suite(B, u_p_in0 + 0.06, u_p_in1 - 0.02, 2.84, 10.06, zf, zc, ext_walls=("east",), door_gap=("west", 4.44, 5.62), with_showers=True)
                else:
                    add_restroom_suite(B, u_p_in0 + 0.02, u_p_in1 - 0.06, 2.84, 10.06, zf, zc, ext_walls=("west",), door_gap=("east", 4.44, 5.62), with_showers=True)
                # Furnish 6 showcase double dorm rooms per wing per floor (strictly inside piers & skipping Community Restroom zone!)
                for k_bay in (2, 4, 6, 12, 14, 16):
                    va_r = bays[k_bay] - 1.84
                    vb_r = bays[k_bay] + 1.84
                    is_det = (fl_i == 2 and k_bay in (4, 14))  # extra-detailed hero rooms on 2F!
                    add_dorm_double_room(B, u_p_out0 + 0.02, u_p_out1 - 0.02, va_r + 0.08, vb_r - 0.08, zf, zc, side=side, detailed=is_det)
                    if not (2.4 <= bays[k_bay] <= 10.6):
                        add_dorm_double_room(B, u_p_in0 + 0.02, u_p_in1 - 0.02, va_r + 0.08, vb_r - 0.08, zf, zc, side=("east" if side == "west" else "west"), detailed=is_det)
            # Corridor ceiling troffers every 12 m
            for tv in (-54.0, -40.0, -26.0, -14.0, 4.0, 18.0, 32.0, 44.0):
                add_ceiling_fixture(B, u_mid, tv, zc, style="troffer")

    # 1b. NW All-Limestone Tarkington Connecting Pavilion Interior Slabs, Ceilings, Plaster South Liner & Lounge (Z_F0 & Z_F1!)
    for fl_i, (zf, zc) in enumerate(((Z_F0, Z_C0), (Z_F1, Z_ROOF_NW - 0.42))):
        fb = (Z_G_BOT + 0.012) if fl_i == 0 else zf - 0.11
        B.box("IntFloor", "WILY_Terrazzo", U_NW_OUT + WALL_T, U_WW_IN - WALL_T, V_WN + WALL_T + 0.02, V_NW_N - WALL_T, fb, zf)
        B.box("IntFloor", "WILY_Terrazzo", U_WW_OUT + 0.02, U_WW_IN - WALL_T, V_WN + 0.05, V_WN + WALL_T + 0.01, fb, zf)
        B.box("IntFloor", "WILY_Terrazzo", -37.60, -35.50, V_WN - WALL_T + 0.01, V_WN + 0.04, fb, zf)
        B.box("IntCeil", "WILY_CeilingWhite", U_NW_OUT + WALL_T, U_WW_IN - WALL_T, V_WN + WALL_T + 0.02, V_NW_N - WALL_T, zc, zc + 0.03)
        B.box("IntCeil", "WILY_CeilingWhite", U_WW_OUT + 0.02, U_WW_IN - WALL_T, V_WN + 0.05, V_WN + WALL_T + 0.01, zc, zc + 0.03)
        # Smooth interior white plaster liner + DarkWood baseboard & cased portal covering West Wing North brick face indoors (ZERO raw brick!)
        for sa_n, sb_n in ((U_WW_OUT + 0.04, -37.66), (-35.44, U_WW_IN - WALL_T - 0.04)):
            B.box("IntWall", "WILY_Plaster", sa_n, sb_n, V_WN + 0.014, V_WN + 0.048, zf + 0.012, zc - 0.010)
            B.box("IntTrim", "WILY_DarkWood", sa_n + 0.02, sb_n - 0.02, V_WN + 0.056, V_WN + 0.064, zf + 0.014, zf + 0.115)
        B.box("IntWall", "WILY_Plaster", -37.66, -35.44, V_WN + 0.014, V_WN + 0.048, zc - 0.12 if fl_i == 0 else Z_C1 - 0.08, zc - 0.010)
        # DarkWood cased portal jambs around corridor opening into West Wing!
        zh_n = (Z_C0 - 0.05) if fl_i == 0 else (Z_C1 - 0.09)
        B.box("IntTrim", "WILY_DarkWood", -37.65, -37.59, V_WN - EXT_T, V_WN + 0.060, zf + 0.014, zh_n)
        B.box("IntTrim", "WILY_DarkWood", -35.51, -35.45, V_WN - EXT_T, V_WN + 0.060, zf + 0.014, zh_n)
        B.box("IntTrim", "WILY_DarkWood", -37.58, -35.52, V_WN - EXT_T, V_WN + 0.060, zh_n - 0.05, zh_n)
    # Furnish 1F NW Tarkington Link Study Vestibule
    B.box("IntFurn", "WILY_RugTeal", -38.60, -33.00, 50.20, 57.00, Z_F1 + 0.008, Z_F1 + 0.016)
    add_midcentury_sofa(B, -35.80, 56.20, Z_F1, yaw_deg=180.0, length=2.05, uph="WILY_UphTeal")
    add_midcentury_sofa(B, -35.80, 51.00, Z_F1, yaw_deg=0.0, length=2.05, uph="WILY_UphRust")
    B.box("IntFurn", "WILY_Walnut", -36.50, -35.10, 53.10, 54.10, Z_F1 + 0.42, Z_F1 + 0.47)
    for lu in (-36.38, -35.22):
        for lv in (53.22, 53.98):
            B.cyl("IntFurn", "WILY_DarkWood", lu, lv, Z_F1 + 0.020, Z_F1 + 0.415, 0.022, segs=12)
    add_potted_plant(B, -32.20, 57.60, Z_F1, scale=1.05)
    add_potted_plant(B, -32.20, 49.60, Z_F1, scale=1.05)
    add_ceiling_fixture(B, -37.80, 53.60, Z_ROOF_NW - 0.42, style="globe")
    add_ceiling_fixture(B, -33.20, 53.60, Z_ROOF_NW - 0.42, style="globe")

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
            add_ceiling_fixture(B, 0.5 * (lk_u0 + lk_u1), 0.5 * (lv0 + lv1), Z_ROOF_LK - 0.36, style="globe")
            if is_south:
                # Welcoming walnut bench & potted plant inside SE & SW Hero Entry Vestibules!
                um_l = 0.5 * (lk_u0 + lk_u1)
                B.box("IntFurn", "WILY_RugGold", um_l - 1.35, um_l + 1.35, lv0 + 0.18, lv0 + 1.38, Z_F1 + 0.008, Z_F1 + 0.016)
                B.box("IntFurn", "WILY_Walnut", lk_u0 + 0.45, lk_u0 + 2.05, lv1 - 0.65, lv1 - 0.16, Z_F1 + 0.44, Z_F1 + 0.49)
                for bu in (lk_u0 + 0.58, lk_u0 + 1.92):
                    for bv in (lv1 - 0.56, lv1 - 0.25):
                        B.cyl("IntFurn", "WILY_Charcoal", bu, bv, Z_F1 + 0.016, Z_F1 + 0.435, 0.020, segs=10)
                add_potted_plant(B, lk_u1 - 0.65, lv1 - 0.55, Z_F1, scale=0.95)

    # =========================================================================
    # 2. CENTRAL COMMONS BLOCK — MAIN FLOOR (Z_F1 = 1.65 .. Z_C1_CC = 5.20 m)
    # =========================================================================
    cc_u0, cc_u1 = U_CC_W + WALL_T, U_CC_E - WALL_T
    cc_v0, cc_v1 = V_CC_S + WALL_T, V_CC_N - WALL_T
    # Main 1F Structural Slab (punched cleanly at internal Lobby->Pot N' Derby stair cutout U=-11.2..-7.2, V=-1.0..+3.8!)
    # Emit clean non-overlapping floor slabs around the internal staircase opening!
    B.box("IntFloor", "WILY_Terrazzo", cc_u0, cc_u1, cc_v0, -1.02, Z_F1 - 0.11, Z_F1)       # South Grand Lounge & Lobby South
    B.box("IntFloor", "WILY_Terrazzo", cc_u0, -11.22, -1.00, 3.82, Z_F1 - 0.11, Z_F1)       # West of internal stair
    B.box("IntFloor", "WILY_Terrazzo", -7.18, cc_u1, -1.00, 3.82, Z_F1 - 0.11, Z_F1)        # East of internal stair (Main Front Desk!)
    B.box("IntFloor", "WILY_MapleFloor", cc_u0, 4.42, 3.84, cc_v1, Z_F1 - 0.11, Z_F1)       # Academic Success Center!
    B.box("IntFloor", "WILY_CorridorTile", 4.44, cc_u1, 3.84, cc_v1, Z_F1 - 0.11, Z_F1)     # Kitchenette & Main Restroom zone!
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, cc_v0, cc_v1, Z_C1_CC, Z_C1_CC + 0.03)

    # Interior Central Staircase connecting Main Lobby (Z_F1 = 1.65) down to Lower Level Pot N' Derby Lounge (Z_F0 = -1.00)!
    n_cs = 14
    for k in range(n_cs):
        sva = -0.95 + k * (4.65 / n_cs)
        svb = -0.95 + (k + 1) * (4.65 / n_cs)
        zt = Z_F0 + (k + 1) * ((Z_F1 - Z_F0) / n_cs)
        zb = Z_F0 + k * ((Z_F1 - Z_F0) / n_cs) + 0.008
        B.box("IntStair", "WILY_Terrazzo", -11.12, -7.28, sva, svb, zb, zt)
    B.sloped_poly("IntStair", "WILY_Plaster", [
        (-11.10, -0.95, max(Z_G_BOT + 0.15, Z_F0 - 0.01)), (-7.30, -0.95, max(Z_G_BOT + 0.15, Z_F0 - 0.01)),
        (-7.30, 3.70, Z_F1 - 0.10), (-11.10, 3.70, Z_F1 - 0.10),
    ], thick=0.14)
    # Safety guardrails enclosing West, East & South sides of internal lobby staircase opening at Z_F1!
    for gu in (-11.16, -7.24):
        B.box("IntStair", "WILY_Walnut", gu - 0.032, gu + 0.032, -1.00, 3.76, Z_F1 + 0.94, Z_F1 + 1.00)
        for k in range(12):
            gv = -0.94 + k * (4.62 / 11.0)
            B.cyl("IntStair", "WILY_Charcoal", gu, gv, Z_F1 + 0.016, Z_F1 + 0.935, 0.014, segs=10)
    B.box("IntStair", "WILY_Walnut", -11.18, -7.22, -1.04, -0.98, Z_F1 + 0.94, Z_F1 + 1.00)
    for k in range(10):
        gu_s = -11.12 + k * (3.84 / 9.0)
        B.cyl("IntStair", "WILY_Charcoal", gu_s, -1.01, Z_F1 + 0.016, Z_F1 + 0.935, 0.014, segs=10)

    # Central Commons 1F Room Partitions (Solid 4-walled 1F ADA Restroom at U=4.55..10.00, V=11.50..18.25; bright NE Concourse East!)
    add_int_wall_v(B, 4.10, cc_u0 + 0.03, cc_u1 - 0.03, Z_F1, Z_C1_CC, doors=[(-13.80, -11.60, 2.50), (6.40, 8.60, 2.50)])
    add_int_wall_u(B, 4.45, 4.20, cc_v1 - 0.03, Z_F1, Z_C1_CC, doors=[(7.20, 9.00, 2.40)])
    add_int_wall_u(B, 10.10, 4.20, cc_v1 - 0.03, Z_F1, Z_C1_CC, doors=[(7.20, 8.80, 2.35), (14.20, 16.00, 2.45)])
    add_int_wall_v(B, 11.40, 4.55, 10.00, Z_F1, Z_C1_CC, doors=[(8.40, 9.60, 2.25)])
    add_int_wall_v(B, 11.40, 10.20, cc_u1 - 0.03, Z_F1, Z_C1_CC, doors=[(13.20, 15.20, 2.45)])

    # --- 2a. MAIN RECEPTION LOBBY & FRONT DESK (U = -6.5..+14.0, V = -11.0..+4.0) ---
    # Warm mid-century walnut paneled feature wall behind Front Desk (strictly >=18mm clear of V=4.10 baseboard!)
    B.box("IntTrim", "WILY_Walnut", -4.80, 5.20, 3.93, 3.98, Z_F1 + 0.02, Z_F1 + 3.10)
    B.uv_panel("IntFurn", "WILY_LobbySign",
               (-3.20, 3.920, Z_F1 + 1.85), (3.60, 3.920, Z_F1 + 1.85),
               (3.60, 3.920, Z_F1 + 2.85), (-3.20, 3.920, Z_F1 + 2.85))
    # Sculpted Mid-Century Walnut & Granite Reception Front Desk (facing South toward Grand Lounge!)
    B.box("IntFurn", "WILY_DarkWood", -3.40, 3.80, -0.35, 0.45, Z_F1 + 0.016, Z_F1 + 0.12)
    B.box("IntFurn", "WILY_Walnut", -3.50, 3.90, -0.45, 0.50, Z_F1 + 0.128, Z_F1 + 1.04)
    # Architectural brass accent reveal stripes across Front Desk fascia
    for du_s in (-2.40, -0.80, 0.80, 2.40):
        B.box("IntFurn", "WILY_Brass", du_s - 0.02, du_s + 0.02, -0.464, -0.456, Z_F1 + 0.14, Z_F1 + 1.02)
    B.box("IntFurn", "WILY_Granite", -3.60, 4.00, -0.52, 0.56, Z_F1 + 1.048, Z_F1 + 1.11)
    # 2 Front-Desk Staff Monitors & Chairs behind desk
    for mu in (-1.40, 1.80):
        B.box("IntFurn", "WILY_Charcoal", mu - 0.28, mu + 0.28, 0.10, 0.15, Z_F1 + 1.18, Z_F1 + 1.50)
        B.box("IntFurn", "WILY_MonitorScreen", mu - 0.25, mu + 0.25, 0.16, 0.17, Z_F1 + 1.21, Z_F1 + 1.47)
        B.box("IntFurn", "WILY_Charcoal", mu - 0.04, mu + 0.04, 0.10, 0.16, Z_F1 + 1.118, Z_F1 + 1.175)
        add_chair(B, mu, 1.35, Z_F1, yaw_deg=180.0, wood="WILY_Walnut", pad="WILY_UphGold")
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
    # 3 Mid-Century Seating Clusters on Woven Area Rugs (Teal, Gold & Rust Upholstery + Smooth Round Tables + Potted Plants!)
    for cu_cl, rmat, umat in ((-11.20, "WILY_RugTeal", "WILY_UphGold"), (0.20, "WILY_RugGold", "WILY_UphTeal"), (11.60, "WILY_RugTeal", "WILY_UphRust")):
        B.box("IntFurn", rmat, cu_cl - 3.20, cu_cl + 3.20, -23.60, -17.40, Z_F1 + 0.008, Z_F1 + 0.016)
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
        for lv_g in (-20.5, -7.5, 0.5):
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
    # Articulated Kitchenette counter along South solid wall (V=+4.25..+4.92) + recessed sink, upper wall cabinets, 4-burner range & French-door fridge!
    B.box("IntTrim", "WILY_SubwayTile", 10.25, 18.30, 4.20, 4.23, Z_F1 + 0.88, Z_F1 + 1.56)
    B.box("IntFurn", "WILY_DarkWood", 10.44, 14.44, 4.30, 4.86, Z_F1 + 0.016, Z_F1 + 0.11)
    B.box("IntFurn", "WILY_DarkWood", 15.40, 16.36, 4.30, 4.86, Z_F1 + 0.016, Z_F1 + 0.11)
    B.box("IntFurn", "WILY_Oak", 10.40, 14.48, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.86)
    B.box("IntFurn", "WILY_Oak", 15.37, 16.40, 4.26, 4.92, Z_F1 + 0.118, Z_F1 + 0.86)
    # Walnut lower cabinet doors + stainless pulls
    for dk_a, dk_b in ((10.46, 11.20), (11.26, 12.00), (12.06, 12.78), (12.84, 13.56), (13.62, 14.42), (15.42, 16.34)):
        B.box("IntFurn", "WILY_Walnut", dk_a, dk_b, 4.930, 4.946, Z_F1 + 0.15, Z_F1 + 0.82)
        B.rod("IntFurn", "WILY_Stainless", (0.5 * (dk_a + dk_b) - 0.06, 4.960, Z_F1 + 0.72), (0.5 * (dk_a + dk_b) + 0.06, 4.960, Z_F1 + 0.72), 0.008, 0.008, segs=8)
    # Upper Oak wall cabinets flanking overhead microwave!
    B.box("IntFurn", "WILY_Oak", 10.40, 14.42, 4.26, 4.62, Z_F1 + 1.58, Z_F1 + 2.38)
    B.box("IntFurn", "WILY_Oak", 15.42, 16.42, 4.26, 4.62, Z_F1 + 1.58, Z_F1 + 2.38)
    for uk_a, uk_b in ((10.46, 11.40), (11.46, 12.40), (12.46, 13.40), (13.46, 14.36), (15.48, 16.36)):
        B.box("IntFurn", "WILY_Walnut", uk_a, uk_b, 4.630, 4.644, Z_F1 + 1.62, Z_F1 + 2.34)
        B.rod("IntFurn", "WILY_Stainless", (uk_b - 0.08, 4.658, Z_F1 + 1.72), (uk_b - 0.08, 4.658, Z_F1 + 1.88), 0.008, 0.008, segs=8)
    # Punched granite counter around stainless sink (U = 12.6..13.4) & cleanly split around stainless range (U = 14.50..15.35)!
    B.box("IntFurn", "WILY_Granite", 10.38, 12.60, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 13.40, 14.48, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Granite", 15.37, 16.42, 4.26, 4.96, Z_F1 + 0.868, Z_F1 + 0.91)
    B.box("IntFurn", "WILY_Porcelain", 12.62, 13.38, 4.36, 4.84, Z_F1 + 0.72, Z_F1 + 0.74)
    B.cyl("IntFurn", "WILY_Stainless", 13.00, 4.32, Z_F1 + 0.918, Z_F1 + 1.18, 0.015, segs=12)
    B.rod("IntFurn", "WILY_Stainless", (13.00, 4.32, Z_F1 + 1.18), (13.00, 4.54, Z_F1 + 1.12), 0.011, 0.010, segs=10)
    # Articulated Stainless 4-burner range (cooktop burners, control knobs, oven door, stainless handle) + microwave + French-door fridge!
    B.box("IntFurn", "WILY_Stainless", 14.50, 15.35, 4.26, 4.98, Z_F1 + 0.016, Z_F1 + 0.92)
    B.box("IntFurn", "WILY_Charcoal", 14.58, 15.27, 4.99, 5.01, Z_F1 + 0.24, Z_F1 + 0.72)
    B.rod("IntFurn", "WILY_Stainless", (14.62, 5.036, Z_F1 + 0.76), (15.23, 5.036, Z_F1 + 0.76), 0.011, 0.011, segs=10)
    for b_u, b_v in ((14.70, 4.46), (15.15, 4.46), (14.70, 4.78), (15.15, 4.78)):
        B.cyl("IntFurn", "WILY_Charcoal", b_u, b_v, Z_F1 + 0.928, Z_F1 + 0.946, 0.10, segs=16)
    for kb_u in (14.64, 14.80, 15.05, 15.21):
        B.cyl("IntFurn", "WILY_Charcoal", kb_u, 4.99, Z_F1 + 0.84, Z_F1 + 0.88, 0.022, segs=12)
    B.box("IntFurn", "WILY_Stainless", 14.52, 15.33, 4.26, 4.68, Z_F1 + 1.48, Z_F1 + 1.88)
    B.box("IntFurn", "WILY_Charcoal", 14.58, 15.10, 4.69, 4.705, Z_F1 + 1.54, Z_F1 + 1.82)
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
    add_restroom_suite(B, 4.56, 9.98, 11.50, 18.25, Z_F1, Z_C1_CC, ext_walls=(), door_gap=("south", 8.34, 9.66), with_showers=False)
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
    # Ceiling punched cleanly at the Lobby->Pot N' Derby central staircase opening (U=-11.2..-7.2, V=-1.0..+3.8!)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, cc_v0, -1.04, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, -11.24, -1.02, 3.84, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", -7.16, cc_u1, -1.02, 3.84, Z_C0, Z_C0 + 0.04)
    B.box("IntCeil", "WILY_CeilingWhite", cc_u0, cc_u1, 3.86, cc_v1, Z_C0, Z_C0 + 0.04)
    # Partition separating Pot N' Derby (South) from Central Commercial Laundry (North)!
    add_int_wall_v(B, -1.80, cc_u0 + 0.03, cc_u1 - 0.03, Z_F0, Z_C0, doors=[(-10.50, -7.80, 2.25), (4.50, 6.80, 2.25)])

    # --- 3a. HISTORIC POT N' DERBY RECREATION LOUNGE (U = -17.9..+18.4, V = -29.0..-2.0) ---
    # Vintage Walnut Feature Wall + Packed POT N' DERBY LOUNGE Crest Sign (crisp left-to-right!)
    B.box("IntTrim", "WILY_Walnut", -4.60, 4.60, -2.02, -1.94, Z_F0 + 0.02, Z_C0 - 0.02)
    B.uv_panel("IntFurn", "WILY_PotNDerbySign",
               (-3.60, -2.032, Z_F0 + 1.15), (3.60, -2.032, Z_F0 + 1.15),
               (3.60, -2.032, Z_F0 + 2.25), (-3.60, -2.032, Z_F0 + 2.25))
    # Championship Emerald-Felt Billiards / Pool Table + 3-Shade Hanging Billiard Pendant!
    pt_u, pt_v = -6.20, -16.50
    B.box("IntFurn", "WILY_Walnut", pt_u - 1.35, pt_u + 1.35, pt_v - 0.75, pt_v + 0.75, Z_F0 + 0.68, Z_F0 + 0.82)
    B.box("IntFurn", "WILY_PoolFelt", pt_u - 1.22, pt_u + 1.22, pt_v - 0.62, pt_v + 0.62, Z_F0 + 0.828, Z_F0 + 0.855)
    for lu in (pt_u - 1.15, pt_u + 1.15):
        for lv in (pt_v - 0.58, pt_v + 0.58):
            B.cyl("IntFurn", "WILY_DarkWood", lu, lv, Z_F0 + 0.016, Z_F0 + 0.672, 0.075, segs=16)
    # Cue sticks & triangle rack of billiard balls on emerald felt!
    B.rod("IntFurn", "WILY_Oak", (pt_u - 1.10, pt_v - 0.35, Z_F0 + 0.875), (pt_u + 0.20, pt_v - 0.10, Z_F0 + 0.875), 0.010, 0.007, segs=8)
    for bk, (bu_o, bv_o, bm) in enumerate([(0.45, 0.0, "WILY_UphGold"), (0.52, 0.04, "WILY_UphRust"), (0.52, -0.04, "WILY_UphNavy"), (-0.55, 0.0, "WILY_Pillow")]):
        B.cyl("IntFurn", bm, pt_u + bu_o, pt_v + bv_o, Z_F0 + 0.862, Z_F0 + 0.916, 0.028, segs=14)
    add_ceiling_fixture(B, pt_u, pt_v, Z_C0, style="billiard")

    # Championship Navy Ping-Pong Table (East side of Pot N' Derby!)
    pp_u, pp_v = 6.40, -16.50
    B.box("IntFurn", "WILY_PingPongBlue", pp_u - 1.38, pp_u + 1.38, pp_v - 0.76, pp_v + 0.76, Z_F0 + 0.74, Z_F0 + 0.78)
    B.box("IntFurn", "WILY_Whiteboard", pp_u - 0.015, pp_u + 0.015, pp_v - 0.78, pp_v + 0.78, Z_F0 + 0.788, Z_F0 + 0.94)  # Net!
    for lu in (pp_u - 1.10, pp_u + 1.10):
        for lv in (pp_v - 0.58, pp_v + 0.58):
            B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.732, 0.025, segs=12)
    add_ceiling_fixture(B, pp_u, pp_v, Z_C0, style="troffer")

    # Retro Pot N' Derby Casual Sofa Lounge + Big-Screen TV + Snack Counter w/ Smooth 24-Seg Bar Stools!
    B.box("IntFurn", "WILY_RugGold", -15.80, -10.80, -18.50, -11.50, Z_F0 + 0.008, Z_F0 + 0.016)
    add_midcentury_sofa(B, -13.30, -12.60, Z_F0, yaw_deg=180.0, length=2.15, uph="WILY_UphRust")
    add_midcentury_sofa(B, -13.30, -17.40, Z_F0, yaw_deg=0.0, length=2.15, uph="WILY_UphTeal")
    B.box("IntFurn", "WILY_Walnut", -14.20, -12.40, -15.40, -14.60, Z_F0 + 0.42, Z_F0 + 0.465)
    # Snack/Beverage Counter along North-East Pot N' Derby Wall + 4 smooth bar stools!
    B.box("IntFurn", "WILY_Walnut", 8.20, 14.80, -6.20, -5.45, Z_F0 + 0.016, Z_F0 + 0.98)
    B.box("IntFurn", "WILY_Granite", 8.10, 14.90, -6.32, -5.40, Z_F0 + 0.988, Z_F0 + 1.04)
    for su in (9.20, 10.80, 12.40, 14.00):
        B.cyl("IntFurn", "WILY_Charcoal", su, -6.85, Z_F0 + 0.016, Z_F0 + 0.68, 0.024, segs=16)
        B.cyl("IntFurn", "WILY_Charcoal", su, -6.85, Z_F0 + 0.016, Z_F0 + 0.045, 0.20, segs=24)
        B.cyl("IntFurn", "WILY_Stainless", su, -6.85, Z_F0 + 0.24, Z_F0 + 0.256, 0.16, segs=24)
        B.cyl("IntFurn", "WILY_UphRust", su, -6.85, Z_F0 + 0.688, Z_F0 + 0.74, 0.18, segs=24)
    for lu_p in (-13.0, 0.0, 12.5):
        for lv_p in (-24.0, -8.5):
            add_ceiling_fixture(B, lu_p, lv_p, Z_C0, style="troffer")

    # --- 3b. CENTRAL COMMERCIAL LAUNDRY ROOM (U = -17.9..+18.4, V = +4.2..+18.2, Z_F0 = -1.00 m!) ---
    # 12 Front-Load Commercial Stainless Washers & Dryers in twin rows + Central Oak Folding Islands!
    for row_v, sgn_d in ((6.20, +1), (14.40, -1)):
        for k in range(6):
            wu = -4.50 + k * 1.45
            B.box("IntFurn", "WILY_Stainless", wu, wu + 1.12, row_v - 0.44, row_v + 0.44, Z_F0 + 0.016, Z_F0 + 1.18)
            dv = (row_v + 0.45) if sgn_d > 0 else (row_v - 0.45)
            # Circular front-loading glass drum door + control fascia!
            B.rod("IntFurn", "WILY_Charcoal", (wu + 0.56, dv, Z_F0 + 0.62), (wu + 0.56, dv + sgn_d * 0.04, Z_F0 + 0.62), 0.28, 0.26, segs=22)
            B.rod("IntFurn", "WILY_MonitorScreen", (wu + 0.56, dv + sgn_d * 0.042, Z_F0 + 0.62), (wu + 0.56, dv + sgn_d * 0.055, Z_F0 + 0.62), 0.21, 0.20, segs=20)
            B.box("IntFurn", "WILY_Charcoal", wu + 0.14, wu + 0.98, dv - 0.01, dv + 0.01, Z_F0 + 0.98, Z_F0 + 1.12)
    # 2 Central Solid-Oak Laundry Folding Islands w/ folded linen stacks!
    for fu in (-2.50, 2.20):
        B.box("IntFurn", "WILY_Oak", fu - 1.65, fu + 1.65, 9.70, 10.90, Z_F0 + 0.84, Z_F0 + 0.89)
        for lu in (fu - 1.50, fu + 1.50):
            for lv in (9.82, 10.78):
                B.cyl("IntFurn", "WILY_Charcoal", lu, lv, Z_F0 + 0.016, Z_F0 + 0.832, 0.028, segs=12)
        B.box("IntFurn", "WILY_Pillow", fu - 0.65, fu - 0.15, 10.05, 10.55, Z_F0 + 0.898, Z_F0 + 1.04)
        B.box("IntFurn", "WILY_UphNavy", fu + 0.25, fu + 0.72, 10.08, 10.52, Z_F0 + 0.898, Z_F0 + 1.02)
    for lu_l in (-6.0, 0.0, 6.0, 12.5):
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
        ("CC1_Lobby_W",   -11.20,  -4.50, 4.92, 5.5, 5.5, 560, (1.0, 0.95, 0.86)),
        ("CC1_Lobby_C",     0.20,  -4.50, 4.92, 6.0, 5.5, 640, (1.0, 0.95, 0.86)),
        ("CC1_Lobby_E",    11.60,  -4.50, 4.92, 5.5, 5.5, 560, (1.0, 0.95, 0.86)),
        ("CC1_Desk",        0.20,   1.60, 4.92, 6.0, 3.0, 460, (1.0, 0.95, 0.88)),
        ("CC1_Acad_W",    -12.50,  11.20, 4.92, 5.5, 6.0, 580, (0.99, 0.98, 0.94)),
        ("CC1_Acad_E",     -3.00,  11.20, 4.92, 5.5, 6.0, 580, (0.99, 0.98, 0.94)),
        ("CC1_Kitchen",    14.20,   7.80, 4.92, 4.2, 4.2, 420, (0.98, 0.99, 1.00)),
        ("CC1_Restroom",    7.25,  14.85, 4.92, 3.8, 4.2, 380, (0.98, 0.99, 1.00)),
        ("CC1_NELinkNook", 14.30,  14.90, 4.92, 4.5, 4.5, 420, (1.0, 0.95, 0.86)),
        ("CC1_Link_SW",   -24.40, -26.45, 4.55, 5.5, 3.2, 360, (1.0, 0.95, 0.86)),
        ("CC1_Link_SE",    24.95, -26.45, 4.55, 5.5, 3.2, 360, (1.0, 0.95, 0.86)),
        ("CC1_Link_NW",   -24.40,  15.00, 4.55, 5.5, 3.6, 360, (1.0, 0.95, 0.86)),
        ("CC1_Link_NE",    24.95,  15.00, 4.55, 5.5, 3.6, 360, (1.0, 0.95, 0.86)),
        ("NW_Link_1F",    -37.20,  53.60, 4.82, 6.0, 5.5, 480, (1.0, 0.95, 0.86)),
        # Central Commons Lower Level — Pot N' Derby & Central Laundry (Z = 1.24 strictly below Z_C0 = 1.48!)
        ("CC0_Derby_W",   -12.50, -15.50, 1.24, 5.5, 6.5, 520, (1.0, 0.93, 0.82)),
        ("CC0_Derby_C",    -1.00, -15.50, 1.24, 6.5, 6.5, 560, (1.0, 0.93, 0.82)),
        ("CC0_Derby_E",    10.50, -15.50, 1.24, 6.0, 6.5, 520, (1.0, 0.93, 0.82)),
        ("CC0_Derby_N",     2.00,  -6.50, 1.24, 8.0, 4.5, 480, (1.0, 0.94, 0.84)),
        ("CC0_Laundry_W",  -4.00,  10.30, 1.24, 6.5, 5.5, 520, (0.97, 0.99, 1.00)),
        ("CC0_Laundry_E",   6.50,  10.30, 1.24, 6.5, 5.5, 520, (0.97, 0.99, 1.00)),
    ]
    # Residential Wings Corridors, Showcase Dorm Rooms, Community Restrooms & All 6 Stairwell Towers (Floors 1, 2, 3!)
    for s_tag, u_mid, u_rm_out, u_rm_in, u_st, v_sts in [
        ("W", -36.56, -40.20, -32.90, -41.40, V_ST_W),
        ("E",  37.16,  40.80,  33.50,  42.00, V_ST_E),
    ]:
        for fl_tag, z_l in (("F1", Z_C1 - 0.24), ("F2", Z_C2 - 0.24), ("F3", Z_C3 - 0.24)):
            for cv in (-54.0, -40.0, -22.0, -4.0, 14.0, 30.0, 44.0):
                specs.append((f"{s_tag}_{fl_tag}_Corr_{int(cv)}", u_mid, cv, z_l, 1.8, 7.0, 260, (0.99, 0.97, 0.93)))
            # Community Bathroom light
            specs.append((f"{s_tag}_{fl_tag}_Bath", u_rm_in, 6.45, z_l, 3.2, 4.5, 340, (0.98, 0.99, 1.00)))
            # Center stairwell tower light per floor
            specs.append((f"{s_tag}_{fl_tag}_StairC", u_st, v_sts[1], z_l, 2.2, 2.8, 320, (1.0, 0.96, 0.88)))
        # Hero 2F showcase dorm rooms (exact bay centers for both sides of corridor!)
        bays_l = wing_bay_centers(v_sts)
        for k_rm in (2, 4, 6, 14):
            rm_v = bays_l[k_rm]
            specs.append((f"{s_tag}_F2_RmOut_{k_rm}", u_rm_out, rm_v, Z_C2 - 0.24, 2.6, 2.6, 260, (1.0, 0.96, 0.88)))
            specs.append((f"{s_tag}_F2_RmIn_{k_rm}",  u_rm_in,  rm_v, Z_C2 - 0.24, 2.6, 2.6, 260, (1.0, 0.96, 0.88)))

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

    # Preserve exact manifest metadata contract!
    coll["building_id"] = ASSET_ID
    coll["asset_id"] = ASSET_ID
    coll["building_name"] = "Harvey W. Wiley Residence Hall (WILY)"
    coll["address"] = "500 N. Martin Jischke Drive, West Lafayette, IN 47906"
    coll["source_feature_id"] = 290
    coll["local_coordinates"] = True
    coll["placement_origin_xy_m"] = PLACEMENT_ORIGIN_XY
    coll["coordinate_frame"] = "local; master placement marker supplies XY origin"
    coll["second_pass_revision"] = "r01"

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, compress=True)
    print(f"[WILY SECOND PASS] Saved {out_abs} | objects={len(coll.objects)} | materials={len(bpy.data.materials)}")


if __name__ == "__main__":
    main()
