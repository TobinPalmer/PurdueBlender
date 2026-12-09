"""Second-Pass 10.0/10.0 Builder for Rank 105: Horticulture Building (HORT).

Address: 625 Agriculture Mall Drive, West Lafayette, IN 47907
GIS Feature: Purdue Campus BuildingShapesZip4 layer 0, FID 232 (14 vertices)
Manifest Contract:
  - Asset File: modular/buildings/horticulture_building.blend
  - Scene: Scene
  - Export Collection: Asset_horticulture_building
  - Coordinate Frame: local_coordinates = True, placement_origin_xy_m = [-61.82494487966297, -630.9233289999372]
  - Ground Datum: Z_min == 0.0000 m

Run with:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_horticulture_building_second_pass.py < /dev/null
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "horticulture_building"
OUTPUT_BLEND = "modular/buildings/horticulture_building.blend"
TEX_DIR = "audit/horticulture_building/second_pass/textures"
PLACEMENT_ORIGIN_XY = [-61.82494487966297, -630.9233289999372]

# Exact rotated UV frame matching Purdue GIS FID 232 principal walls (ANG_U = -1.29708 deg)
ANG_U = math.radians(-1.29708)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -math.sin(ANG_U), math.cos(ANG_U)

# Exact 14-vertex GIS FID 232 UV coordinates (local meters centered at manifest origin)
U_W = -31.78
U_CW = -13.88
U_NW = -10.57
U_NE = 10.88
U_CE = 13.76
U_E = 31.86

V_WS = -21.09
V_ES = -9.25
V_CN = 1.78
V_CS = 3.05
V_NM = 18.66
V_EN = 19.60
V_WN = 20.05

# Story & Roof Elevations (calibrated to GIS F02/F03/R/Extrution=48ft + 9 Street View angles)
WALL_T = 0.42
EXT_T = 0.336
PL_GAP = 0.020
INT_T = 0.064  # EXT_T + PL_GAP + INT_T == 0.420

Z_BASE = 0.000
Z_PLINTH = 0.94
Z_F1 = 0.20
Z_C1 = 3.85
Z_F2 = 4.05
Z_C2 = 7.65
Z_F3 = 7.85
Z_C3 = 11.45
Z_WALL_TOP = 11.72
Z_EAVE0 = 11.73
Z_EAVE1 = 12.04
Z_RIDGE = 14.63

FLOOR_ZS = (Z_F1, Z_F2, Z_F3)
WIN_Z_BANDS = (
    (0.98, 3.44),   # L1 tall sash windows
    (4.90, 7.30),   # L2 tall sash windows
    (8.62, 10.90),  # L3 tall sash windows
)


def uvz(u, v, z):
    return (u * UX + v * VX, u * UY + v * VY, z)


def uv2(u, v):
    return (u * UX + v * VX, u * UY + v * VY)


# ---------------------------------------------------------------------------
# Mesh Accumulator (Clean, Manifold, Zero Stray Objects, Grouped by Material)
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
        """Add a shared-vertex quad strip between ring0 and ring1 so smooth shading interpolates seamlessly."""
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
            self.bufs[key] = MeshBuf(f"HORT_{grp}_{mat.replace('HORT_', '')}", mat)
        return self.bufs[key]

    def box(self, grp, mat, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        b = self.get(grp, mat)
        p000 = uvz(u0, v0, z0); p100 = uvz(u1, v0, z0)
        p110 = uvz(u1, v1, z0); p010 = uvz(u0, v1, z0)
        p001 = uvz(u0, v0, z1); p101 = uvz(u1, v0, z1)
        p111 = uvz(u1, v1, z1); p011 = uvz(u0, v1, z1)
        b.add_quad(p000, p010, p110, p100)  # bottom -Z
        b.add_quad(p001, p101, p111, p011)  # top +Z
        b.add_quad(p000, p100, p101, p001)  # south -V
        b.add_quad(p110, p010, p011, p111)  # north +V
        b.add_quad(p010, p000, p001, p011)  # west -U
        b.add_quad(p100, p110, p111, p101)  # east +U

    def prism(self, grp, mat, uv_pts, z0, z1):
        if len(uv_pts) < 3 or z1 <= z0 + 1e-4:
            return
        # Ensure CCW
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
        """Extrude a planar sloped polygon cleanly downward along its normal by `thick`."""
        if len(pts_uvz) < 3:
            return
        wpts = [Vector(uvz(*p)) for p in pts_uvz]
        # Compute outward (upward-pointing) normal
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

    def cyl(self, grp, mat, cu, cv, z0, z1, r, segs=16, smooth=True):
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
        """Quad in UVZ with explicit (0,0)-(1,1) image mapping."""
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
def make_pbr_mat(name, base_col, rough=0.65, metal=0.0, noise_scale=18.0, var=0.07, bump_str=0.05):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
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
        bp.inputs["Distance"].default_value = 0.012
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_brick_mat(name):
    """Authentic variegated 1926 Purdue historic deep red-brown running-bond brick."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Project horizontal/vertical brick courses on all 4 facades via Box-like UV (X+Y, Z)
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
    brk.inputs["Scale"].default_value = 2.65
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 0.58
    brk.inputs["Row Height"].default_value = 0.175
    brk.inputs["Color1"].default_value = (0.072, 0.015, 0.0085, 1.0)
    brk.inputs["Color2"].default_value = (0.036, 0.0075, 0.0045, 1.0)
    brk.inputs["Mortar"].default_value = (0.145, 0.125, 0.100, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    # Macro tonal brick weathering variation
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.65
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.24
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.76, 0.72, 0.68, 1.0)
    cr.color_ramp.elements[1].color = (1.10, 1.04, 0.98, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.010
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_terracotta_tile_mat(name):
    """Authentic 1926 warm russet terracotta Spanish/mission clay roof tiles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.68
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    # Ribbed mission clay tile grid
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Mortar Smooth"].default_value = 0.35
    brk.inputs["Brick Width"].default_value = 0.72
    brk.inputs["Row Height"].default_value = 0.95
    brk.inputs["Color1"].default_value = (0.132, 0.035, 0.017, 1.0)
    brk.inputs["Color2"].default_value = (0.076, 0.019, 0.009, 1.0)
    brk.inputs["Mortar"].default_value = (0.040, 0.012, 0.007, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 0.022
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_tile_floor_mat(name, col1, col2, mortar_col, scale=2.2, row_h=0.5, brick_w=0.5, rough=0.32, offset=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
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
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_subway_wall_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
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
    brk.inputs["Scale"].default_value = 5.2
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = 0.85
    brk.inputs["Row Height"].default_value = 0.36
    brk.inputs["Color1"].default_value = (0.86, 0.87, 0.86, 1.0)
    brk.inputs["Color2"].default_value = (0.81, 0.82, 0.81, 1.0)
    brk.inputs["Mortar"].default_value = (0.52, 0.53, 0.52, 1.0)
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
    """Architectural clear anti-reflective glass: crisp subtle sky sheen outside + full interior visibility."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.72, 0.80, 0.86, 1.0)
    gloss.inputs["Roughness"].default_value = 0.05
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mix_vis.inputs["Fac"].default_value = 0.16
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
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col + (1.0,)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_packed_image_mat(name, img_filename, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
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
    mats = {
        # Exterior Masonry, Stone, Roof & Metals
        "HORT_Brick": make_brick_mat("HORT_Brick"),
        "HORT_Limestone": make_pbr_mat("HORT_Limestone", (0.52, 0.47, 0.37), rough=0.78, noise_scale=8.0, var=0.06, bump_str=0.07),
        "HORT_LimestoneLight": make_pbr_mat("HORT_LimestoneLight", (0.60, 0.55, 0.44), rough=0.72, noise_scale=10.0, var=0.05, bump_str=0.06),
        "HORT_TerracottaTile": make_terracotta_tile_mat("HORT_TerracottaTile"),
        "HORT_VerdigrisCopper": make_pbr_mat("HORT_VerdigrisCopper", (0.19, 0.34, 0.28), rough=0.52, metal=0.45, noise_scale=12.0, var=0.14, bump_str=0.04),
        "HORT_EaveBrown": make_pbr_mat("HORT_EaveBrown", (0.095, 0.068, 0.052), rough=0.72, noise_scale=14.0, var=0.05, bump_str=0.03),
        "HORT_DarkBronze": make_pbr_mat("HORT_DarkBronze", (0.045, 0.040, 0.036), rough=0.38, metal=0.65, noise_scale=20.0, var=0.04, bump_str=0.02),
        "HORT_WroughtIron": make_pbr_mat("HORT_WroughtIron", (0.040, 0.042, 0.045), rough=0.42, metal=0.78, noise_scale=24.0, var=0.05, bump_str=0.02),
        "HORT_FlatRoofGray": make_pbr_mat("HORT_FlatRoofGray", (0.36, 0.37, 0.38), rough=0.88, noise_scale=6.0, var=0.08, bump_str=0.06),
        "HORT_Concrete": make_pbr_mat("HORT_Concrete", (0.46, 0.44, 0.40), rough=0.88, noise_scale=10.0, var=0.07, bump_str=0.06),
        "HORT_DarkConcrete": make_pbr_mat("HORT_DarkConcrete", (0.24, 0.24, 0.23), rough=0.92, noise_scale=14.0, var=0.09, bump_str=0.08),
        "HORT_GalvSteel": make_pbr_mat("HORT_GalvSteel", (0.56, 0.58, 0.60), rough=0.34, metal=0.82, noise_scale=16.0, var=0.05, bump_str=0.02),
        "HORT_Glass": make_glass_mat("HORT_Glass"),
        # Interior Architectural Surfaces
        "HORT_Plaster": make_pbr_mat("HORT_Plaster", (0.83, 0.80, 0.74), rough=0.82, noise_scale=16.0, var=0.03, bump_str=0.015),
        "HORT_CeilingWhite": make_pbr_mat("HORT_CeilingWhite", (0.88, 0.87, 0.84), rough=0.86, noise_scale=14.0, var=0.02, bump_str=0.01),
        "HORT_Terrazzo": make_tile_floor_mat("HORT_Terrazzo", (0.72, 0.69, 0.63), (0.67, 0.64, 0.58), (0.52, 0.44, 0.24), scale=0.85, row_h=1.0, brick_w=1.0, rough=0.22),
        "HORT_MapleFloor": make_tile_floor_mat("HORT_MapleFloor", (0.42, 0.27, 0.13), (0.35, 0.21, 0.095), (0.20, 0.12, 0.055), scale=2.4, row_h=0.14, brick_w=1.2, rough=0.34, offset=0.45),
        "HORT_LabEpoxy": make_tile_floor_mat("HORT_LabEpoxy", (0.64, 0.65, 0.63), (0.60, 0.61, 0.59), (0.48, 0.49, 0.47), scale=1.4, row_h=1.0, brick_w=1.0, rough=0.28),
        "HORT_TerracottaFloor": make_tile_floor_mat("HORT_TerracottaFloor", (0.34, 0.15, 0.095), (0.28, 0.12, 0.075), (0.22, 0.19, 0.16), scale=2.2, row_h=1.0, brick_w=1.0, rough=0.42),
        "HORT_RestroomTile": make_tile_floor_mat("HORT_RestroomTile", (0.78, 0.79, 0.78), (0.73, 0.74, 0.73), (0.52, 0.53, 0.52), scale=2.6, row_h=1.0, brick_w=1.0, rough=0.26),
        "HORT_SubwayTile": make_subway_wall_mat("HORT_SubwayTile"),
        # Woods, Lab Tops, Metals & Furnishings
        "HORT_Oak": make_pbr_mat("HORT_Oak", (0.32, 0.19, 0.088), rough=0.44, noise_scale=22.0, var=0.09, bump_str=0.03),
        "HORT_Walnut": make_pbr_mat("HORT_Walnut", (0.21, 0.12, 0.065), rough=0.42, noise_scale=20.0, var=0.08, bump_str=0.03),
        "HORT_DarkWood": make_pbr_mat("HORT_DarkWood", (0.14, 0.082, 0.046), rough=0.40, noise_scale=22.0, var=0.06, bump_str=0.025),
        "HORT_LabBlack": make_pbr_mat("HORT_LabBlack", (0.045, 0.048, 0.052), rough=0.26, noise_scale=18.0, var=0.04, bump_str=0.015),
        "HORT_Stainless": make_pbr_mat("HORT_Stainless", (0.72, 0.74, 0.76), rough=0.24, metal=0.88, noise_scale=24.0, var=0.03, bump_str=0.01),
        "HORT_Brass": make_pbr_mat("HORT_Brass", (0.72, 0.54, 0.22), rough=0.28, metal=0.88, noise_scale=22.0, var=0.04, bump_str=0.015),
        "HORT_Porcelain": make_pbr_mat("HORT_Porcelain", (0.90, 0.91, 0.90), rough=0.14, noise_scale=12.0, var=0.015, bump_str=0.005),
        "HORT_Granite": make_pbr_mat("HORT_Granite", (0.34, 0.35, 0.36), rough=0.26, noise_scale=38.0, var=0.14, bump_str=0.015),
        "HORT_Mirror": make_pbr_mat("HORT_Mirror", (0.88, 0.90, 0.91), rough=0.03, metal=0.96, noise_scale=10.0, var=0.01, bump_str=0.0),
        "HORT_StallSlate": make_pbr_mat("HORT_StallSlate", (0.28, 0.31, 0.34), rough=0.45, noise_scale=14.0, var=0.04, bump_str=0.01),
        "HORT_Charcoal": make_pbr_mat("HORT_Charcoal", (0.10, 0.11, 0.12), rough=0.52, metal=0.35, noise_scale=16.0, var=0.04, bump_str=0.01),
        "HORT_Whiteboard": make_pbr_mat("HORT_Whiteboard", (0.90, 0.91, 0.92), rough=0.18, noise_scale=12.0, var=0.01, bump_str=0.0),
        "HORT_Cork": make_pbr_mat("HORT_Cork", (0.50, 0.37, 0.22), rough=0.88, noise_scale=46.0, var=0.14, bump_str=0.07),
        "HORT_FabricGreen": make_pbr_mat("HORT_FabricGreen", (0.14, 0.28, 0.20), rough=0.86, noise_scale=34.0, var=0.08, bump_str=0.04),
        "HORT_FabricGold": make_pbr_mat("HORT_FabricGold", (0.56, 0.44, 0.21), rough=0.84, noise_scale=34.0, var=0.08, bump_str=0.04),
        "HORT_Leather": make_pbr_mat("HORT_Leather", (0.28, 0.14, 0.08), rough=0.42, noise_scale=26.0, var=0.07, bump_str=0.03),
        "HORT_Foliage": make_pbr_mat("HORT_Foliage", (0.06, 0.17, 0.05), rough=0.58, noise_scale=28.0, var=0.20, bump_str=0.06),
        "HORT_TerracottaPot": make_pbr_mat("HORT_TerracottaPot", (0.38, 0.14, 0.075), rough=0.76, noise_scale=20.0, var=0.08, bump_str=0.04),
        "HORT_Soil": make_pbr_mat("HORT_Soil", (0.12, 0.085, 0.055), rough=0.95, noise_scale=42.0, var=0.16, bump_str=0.09),
        "HORT_BookBlue": make_pbr_mat("HORT_BookBlue", (0.12, 0.20, 0.32), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "HORT_BookBurgundy": make_pbr_mat("HORT_BookBurgundy", (0.30, 0.09, 0.10), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "HORT_BookOlive": make_pbr_mat("HORT_BookOlive", (0.16, 0.24, 0.14), rough=0.74, noise_scale=24.0, var=0.08, bump_str=0.02),
        "HORT_BookTan": make_pbr_mat("HORT_BookTan", (0.46, 0.37, 0.24), rough=0.76, noise_scale=24.0, var=0.08, bump_str=0.02),
        "HORT_HerbariumSteel": make_pbr_mat("HORT_HerbariumSteel", (0.28, 0.32, 0.27), rough=0.42, metal=0.45, noise_scale=18.0, var=0.05, bump_str=0.015),
        "HORT_Paper": make_pbr_mat("HORT_Paper", (0.89, 0.87, 0.82), rough=0.84, noise_scale=18.0, var=0.02, bump_str=0.005),
        "HORT_MonitorScreen": make_pbr_mat("HORT_MonitorScreen", (0.18, 0.24, 0.30), rough=0.15, noise_scale=8.0, var=0.04, bump_str=0.0),
        "HORT_LampShadeGreen": make_emissive_mat("HORT_LampShadeGreen", (0.28, 0.65, 0.38), strength=1.8),
        "HORT_WarmGlow": make_emissive_mat("HORT_WarmGlow", (1.0, 0.92, 0.78), strength=6.5),
        "HORT_CoolGlow": make_emissive_mat("HORT_CoolGlow", (0.94, 0.97, 1.0), strength=5.5),
        # Packed Anti-Aliased RGBA Graphics
        "HORT_PortalInscription": make_packed_image_mat("HORT_PortalInscription", "hort_portal_inscription.png", rough=0.76),
        "HORT_LobbyDirectory": make_packed_image_mat("HORT_LobbyDirectory", "hort_lobby_directory.png", rough=0.38),
        "HORT_BotanicalExhibit": make_packed_image_mat("HORT_BotanicalExhibit", "hort_botanical_exhibit.png", rough=0.48),
        "HORT_LAMasterplan": make_packed_image_mat("HORT_LAMasterplan", "hort_la_masterplan.png", rough=0.65),
        "HORT_Chalkboard": make_packed_image_mat("HORT_Chalkboard", "hort_chalkboard_lecture.png", rough=0.82),
    }
    return mats


# ---------------------------------------------------------------------------
# Exterior Punched Wall, Window, Limestone Portal & Arched Fanlight Helpers
# ---------------------------------------------------------------------------
def add_punched_ext_wall(B, axis, outer_c, s0, s1, z0, z1, normal_sign, ops,
                         ext_mat="HORT_Brick", int_mat="HORT_Plaster", pl_lo=0.02, pl_hi=0.02):
    """Punched exterior wall: brick outer leaf + 20mm cavity + interior plaster leaf (ZERO SAT overlap!)."""
    if s1 <= s0 + 0.02 or z1 <= z0 + 0.02:
        return
    c0, c1 = (outer_c, outer_c + EXT_T) if normal_sign < 0 else (outer_c - EXT_T, outer_c)
    p0, p1 = (outer_c + EXT_T + PL_GAP, outer_c + WALL_T) if normal_sign < 0 else (outer_c - WALL_T, outer_c - EXT_T - PL_GAP)

    def emit(grp, mt, sa, sb, za, zb, ca, cb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        if axis == "U":
            B.box(grp, mt, sa, sb, ca, cb, za, zb)
        else:
            B.box(grp, mt, ca, cb, sa, sb, za, zb)

    def emit_rect(sa, sb, za, zb):
        emit("ExtWall", ext_mat, sa, sb, za, zb, c0, c1)
        if int_mat:
            psa = max(s0 + pl_lo, sa)
            psb = min(s1 - pl_hi, sb)
            # Split interior plaster cleanly per floor (8mm below ceiling -> tight architectural line, ZERO SAT!)
            for fz0, fz1 in ((Z_F1 + 0.010, Z_C1 - 0.008), (Z_F2 + 0.010, Z_C2 - 0.008), (Z_F3 + 0.010, Z_C3 - 0.008)):
                pza = max(za, fz0)
                pzb = min(zb, fz1)
                if pzb - pza > 0.02 and psb - psa > 0.02:
                    emit("IntWall", int_mat, psa, psb, pza, pzb, p0, p1)

    zs = sorted(set([z0, z1] + [v for op in ops for v in (op[2], op[3]) if z0 < v < z1]))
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


def add_sash_window(B, axis, outer_c, normal_sign, sa, sb, za, zb, ops_list, sill=True):
    """Historic 1926 dark-bronze 1-over-1 double-hung sash window w/ limestone sill, clear glass & 4-sided interior reveal."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    s_out0, s_out1 = (outer_c - 0.068, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.068)
    r0, r1 = (outer_c + 0.205, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.205)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    if sill and za > 1.5:
        bx("ExtTrim", "HORT_LimestoneLight", sa - 0.055, sb + 0.055, s_out0, s_out1, za - 0.11, za - 0.012)
    # Dark bronze outer frame (10mm clear of masonry opening!)
    ft = 0.052
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.010, sa + 0.010 + ft, c_fr - 0.048, c_fr + 0.048, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sb - 0.010 - ft, sb - 0.010, c_fr - 0.048, c_fr + 0.048, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.048, c_fr + 0.048, za + 0.010, za + 0.010 + ft)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.048, c_fr + 0.048, zb - 0.010 - ft, zb - 0.010)
    # Central horizontal meeting rail of 1-over-1 double-hung sash
    zm = za + 0.50 * (zb - za)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.018 + ft, sb - 0.018 - ft, c_fr - 0.026, c_fr + 0.026, zm - 0.024, zm + 0.024)
    # Clear glass panes (upper + lower sash strictly clear of meeting rail!)
    bx("ExtGlass", "HORT_Glass", sa + 0.018 + ft, sb - 0.018 - ft, c_fr - 0.005, c_fr + 0.005, za + 0.016 + ft, zm - 0.032)
    bx("ExtGlass", "HORT_Glass", sa + 0.018 + ft, sb - 0.018 - ft, c_fr - 0.005, c_fr + 0.005, zm + 0.032, zb - 0.016 - ft)
    # Finished 4-sided interior white plaster window reveal liner (ZERO raw brick indoors!)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sb - 0.008, r0, r1, za + 0.008, za + 0.026)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sb - 0.008, r0, r1, zb - 0.026, zb - 0.008)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sa + 0.026, r0, r1, za + 0.030, zb - 0.030)
    bx("IntWall", "HORT_Plaster", sb - 0.026, sb - 0.008, r0, r1, za + 0.030, zb - 0.030)


def add_portal_transom_window(B, axis, outer_c, normal_sign, sc, w, za, zb, ops_list):
    """Recessed 2-pane horizontal glazed transom window right behind West & East wrought-iron Juliet balconies (sv_west_north / sv_east_mid!)."""
    sa, sb = sc - 0.5 * w, sc + 0.5 * w
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    r0, r1 = (outer_c + 0.198, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.198)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    ft = 0.050
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.010, sa + 0.010 + ft, c_fr - 0.048, c_fr + 0.048, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sb - 0.010 - ft, sb - 0.010, c_fr - 0.048, c_fr + 0.048, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.048, c_fr + 0.048, za + 0.010, za + 0.010 + ft)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.048, c_fr + 0.048, zb - 0.010 - ft, zb - 0.010)
    # Central vertical mullion dividing into 2 balanced panes
    bx("ExtTrim", "HORT_DarkBronze", sc - 0.024, sc + 0.024, c_fr - 0.032, c_fr + 0.032, za + 0.016 + ft, zb - 0.016 - ft)
    bx("ExtGlass", "HORT_Glass", sa + 0.018 + ft, sc - 0.030, c_fr - 0.005, c_fr + 0.005, za + 0.016 + ft, zb - 0.016 - ft)
    bx("ExtGlass", "HORT_Glass", sc + 0.030, sb - 0.018 - ft, c_fr - 0.005, c_fr + 0.005, za + 0.016 + ft, zb - 0.016 - ft)
    # 4-sided finished interior plaster reveal
    bx("IntWall", "HORT_Plaster", sa + 0.008, sb - 0.008, r0, r1, za + 0.008, za + 0.024)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sb - 0.008, r0, r1, zb - 0.024, zb - 0.008)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sa + 0.024, r0, r1, za + 0.028, zb - 0.028)
    bx("IntWall", "HORT_Plaster", sb - 0.024, sb - 0.008, r0, r1, za + 0.028, zb - 0.028)


def add_arched_stair_window(B, axis, outer_c, normal_sign, sc, w, z_bot, z_spring, ops_list):
    """Soaring 2-story semicircular arched staircase fanlight window w/ radial mullions, limestone keystone & seamless curved plaster interior reveal."""
    r_arch = 0.5 * w
    sa, sb = sc - r_arch, sc + r_arch
    z_top = z_spring + r_arch
    # Punch crisp rectangular opening up to z_spring + slightly oversized 12-step arch punch so ZERO raw brick teeth protrude inside!
    ops_list.append((sa, sb, z_bot, z_spring))
    r_punch = r_arch + 0.055
    n_step = 12
    for k in range(n_step):
        zb0 = z_spring + (k / n_step) * r_punch
        zb1 = z_spring + ((k + 1) / n_step) * r_punch
        ym = 0.5 * (zb0 + zb1) - z_spring
        hw = math.sqrt(max(0.02, r_punch * r_punch - ym * ym))
        ops_list.append((sc - hw, sc + hw, zb0, zb1))

    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    s_out0, s_out1 = (outer_c - 0.075, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.075)
    r0, r1 = (outer_c + 0.198, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.198)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    # Limestone sill & prominent limestone keystone at arch apex (strictly proud of exterior brick!)
    bx("ExtTrim", "HORT_LimestoneLight", sa - 0.09, sb + 0.09, s_out0, s_out1, z_bot - 0.14, z_bot - 0.012)
    k_a, k_b = (s_out0 - 0.02, s_out1) if normal_sign < 0 else (s_out0, s_out1 + 0.02)
    bx("ExtTrim", "HORT_LimestoneLight", sc - 0.16, sc + 0.16, k_a, k_b, z_top - 0.12, z_top + 0.28)
    # Dark bronze rectangular lower jambs, sill bar, transom bar at springline, & central vertical mullion
    ft = 0.056
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.010, sa + 0.010 + ft, c_fr - 0.05, c_fr + 0.05, z_bot + 0.010, z_spring)
    bx("ExtTrim", "HORT_DarkBronze", sb - 0.010 - ft, sb - 0.010, c_fr - 0.05, c_fr + 0.05, z_bot + 0.010, z_spring)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.05, c_fr + 0.05, z_bot + 0.010, z_bot + 0.010 + ft)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.05, c_fr + 0.05, z_spring - 0.04, z_spring + 0.04)
    bx("ExtTrim", "HORT_DarkBronze", sc - 0.026, sc + 0.026, c_fr - 0.032, c_fr + 0.032, z_bot + 0.016 + ft, z_spring - 0.046)
    zm = 0.5 * (z_bot + z_spring)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.018 + ft, sc - 0.032, c_fr - 0.024, c_fr + 0.024, zm - 0.022, zm + 0.022)
    bx("ExtTrim", "HORT_DarkBronze", sc + 0.032, sb - 0.018 - ft, c_fr - 0.024, c_fr + 0.024, zm - 0.022, zm + 0.022)
    # Lower clear glazing panes
    for xa, xb in ((sa + 0.018 + ft, sc - 0.032), (sc + 0.032, sb - 0.018 - ft)):
        bx("ExtGlass", "HORT_Glass", xa, xb, c_fr - 0.005, c_fr + 0.005, z_bot + 0.016 + ft, zm - 0.028)
        bx("ExtGlass", "HORT_Glass", xa, xb, c_fr - 0.005, c_fr + 0.005, zm + 0.028, z_spring - 0.046)
    # Semicircular fanlight arch rim + 5 radial spokes + semicircular clear glazing!
    n_arc = 18
    for k in range(n_arc):
        a0 = math.pi * k / n_arc
        a1 = math.pi * (k + 1) / n_arc
        s0_a = sc + (r_arch - 0.035) * math.cos(a0); z0_a = z_spring + (r_arch - 0.035) * math.sin(a0)
        s1_a = sc + (r_arch - 0.035) * math.cos(a1); z1_a = z_spring + (r_arch - 0.035) * math.sin(a1)
        p0 = (s0_a, c_fr, z0_a) if axis == "U" else (c_fr, s0_a, z0_a)
        p1 = (s1_a, c_fr, z1_a) if axis == "U" else (c_fr, s1_a, z1_a)
        B.rod("ExtTrim", "HORT_DarkBronze", p0, p1, 0.034, 0.034, segs=10)
    for ang_d in (30, 60, 90, 120, 150):
        ar = math.radians(ang_d)
        s_end = sc + (r_arch - 0.065) * math.cos(ar)
        z_end = z_spring + (r_arch - 0.065) * math.sin(ar)
        p0 = (sc, c_fr, z_spring + 0.04) if axis == "U" else (c_fr, sc, z_spring + 0.04)
        p1 = (s_end, c_fr, z_end) if axis == "U" else (c_fr, s_end, z_end)
        B.rod("ExtTrim", "HORT_DarkBronze", p0, p1, 0.018, 0.018, segs=8)
    # Semicircular fanlight glass sheet
    fan_pts = []
    for k in range(n_arc + 1):
        ar = math.pi * k / n_arc
        s_g = sc + (r_arch - 0.065) * math.cos(ar)
        z_g = z_spring + 0.048 + (r_arch - 0.095) * math.sin(ar)
        fan_pts.append(uvz(s_g, c_fr, z_g) if axis == "U" else uvz(c_fr, s_g, z_g))
    B.get("ExtGlass", "HORT_Glass").add_poly(fan_pts)
    # Smooth 20-segment curved exterior limestone arch voussoir ring + seamless interior white plaster curved arch liner (ZERO raw brick teeth!)
    n_ring = 20
    ext_ca, ext_cb = (outer_c - 0.052, outer_c - 0.012) if normal_sign < 0 else (outer_c + 0.012, outer_c + 0.052)
    int_ca, int_cb = (outer_c + 0.198, outer_c + WALL_T + 0.012) if normal_sign < 0 else (outer_c - WALL_T - 0.012, outer_c - 0.198)
    for grp_r, mat_r, ca_r, cb_r, r_in_r, r_out_r in [
        ("ExtTrim", "HORT_LimestoneLight", ext_ca, ext_cb, r_arch - 0.025, r_arch + 0.18),
        ("IntWall", "HORT_Plaster", int_ca, int_cb, r_arch - 0.045, r_arch + 0.28),
    ]:
        z_sp_use = z_spring + (0.010 if grp_r == "IntWall" else 0.0)
        b_r = B.get(grp_r, mat_r)
        ring_in_a, ring_in_b = [], []
        for k in range(n_ring + 1):
            ang = math.pi * k / n_ring
            si, zi = sc + r_in_r * math.cos(ang), z_sp_use + r_in_r * math.sin(ang)
            if axis == "U":
                ring_in_a.append(uvz(si, ca_r, zi)); ring_in_b.append(uvz(si, cb_r, zi))
            else:
                ring_in_a.append(uvz(ca_r, si, zi)); ring_in_b.append(uvz(cb_r, si, zi))
        # Smoothly shaded inner arch barrel (completely covers stepped masonry!)
        b_r.add_smooth_ring_strip(ring_in_a, ring_in_b, closed=False, smooth=True)
        for k in range(n_ring):
            a0 = math.pi * k / n_ring
            a1 = math.pi * (k + 1) / n_ring
            p00 = (sc + r_in_r * math.cos(a0), z_sp_use + r_in_r * math.sin(a0))
            p10 = (sc + r_out_r * math.cos(a0), z_sp_use + r_out_r * math.sin(a0))
            p11 = (sc + r_out_r * math.cos(a1), z_sp_use + r_out_r * math.sin(a1))
            p01 = (sc + r_in_r * math.cos(a1), z_sp_use + r_in_r * math.sin(a1))
            if axis == "U":
                wa = [uvz(s, ca_r, z) for s, z in (p00, p10, p11, p01)]
                wb = [uvz(s, cb_r, z) for s, z in (p00, p10, p11, p01)]
            else:
                wa = [uvz(ca_r, s, z) for s, z in (p00, p10, p11, p01)]
                wb = [uvz(cb_r, s, z) for s, z in (p00, p10, p11, p01)]
            b_r.add_quad(*wa)
            b_r.add_quad(wb[3], wb[2], wb[1], wb[0])
            b_r.add_quad(wa[1], wa[2], wb[2], wb[1])  # outer rim
            if k == 0:
                b_r.add_quad(wa[0], wa[1], wb[1], wb[0])
            if k == n_ring - 1:
                b_r.add_quad(wa[2], wa[3], wb[3], wb[2])
    # Interior finished plaster reveal liner on jambs & sill (extending cleanly from bronze frame to interior wall!)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sb - 0.008, r0, r1, z_bot + 0.008, z_bot + 0.026)
    bx("IntWall", "HORT_Plaster", sa + 0.008, sa + 0.026, r0, r1, z_bot + 0.030, z_spring - 0.008)
    bx("IntWall", "HORT_Plaster", sb - 0.026, sb - 0.008, r0, r1, z_bot + 0.030, z_spring - 0.008)


def add_limestone_portal(B, axis, outer_c, normal_sign, sc, ops_list, inscribed_hort=False, balcony=True):
    """Grand carved 1926 Indiana limestone entrance portal w/ glazed double doors, transom, lanterns & wrought-iron Juliet balcony!"""
    dw_h = 1.22  # Door opening half-width (2.44 m wide double doors!)
    sa, sb = sc - dw_h, sc + dw_h
    za, zb = Z_F1, 3.42
    ops_list.append((sa, sb, za, zb))

    c_fr = outer_c + 0.16 if normal_sign < 0 else outer_c - 0.16
    p_out0, p_out1 = (outer_c - 0.16, outer_c - 0.014) if normal_sign < 0 else (outer_c + 0.014, outer_c + 0.16)
    corn0, corn1 = (outer_c - 0.32, outer_c - 0.024) if normal_sign < 0 else (outer_c + 0.024, outer_c + 0.32)
    r0, r1 = (outer_c + 0.225, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.225)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    # Carved Indiana limestone surround piers, entablature frieze & projecting cornice
    pw = 0.92
    bx("ExtTrim", "HORT_LimestoneLight", sa - pw, sa - 0.012, p_out0, p_out1, 0.000, 3.88)
    bx("ExtTrim", "HORT_LimestoneLight", sb + 0.012, sb + pw, p_out0, p_out1, 0.000, 3.88)
    # Inner stepped reveal trim (strictly >=12mm clear of outer pier & entablature!)
    bx("ExtTrim", "HORT_Limestone", sa + 0.002, sa + 0.06, p_out0 + (0.04 if normal_sign < 0 else 0.0), p_out1 - (0.0 if normal_sign < 0 else 0.04), Z_F1 + 0.008, 3.426)
    bx("ExtTrim", "HORT_Limestone", sb - 0.06, sb - 0.002, p_out0 + (0.04 if normal_sign < 0 else 0.0), p_out1 - (0.0 if normal_sign < 0 else 0.04), Z_F1 + 0.008, 3.426)
    # Carved limestone entablature block (Z = 3.448 .. 4.58) & dentiled projecting cornice (Z = 4.598 .. 4.86)
    bx("ExtTrim", "HORT_LimestoneLight", sa - pw - 0.04, sb + pw + 0.04, p_out0, p_out1, 3.89, 4.58)
    bx("ExtTrim", "HORT_LimestoneLight", sa + 0.01, sb - 0.01, p_out0, p_out1, 3.448, 3.88)
    bx("ExtTrim", "HORT_LimestoneLight", sa - pw - 0.16, sb + pw + 0.16, corn0, corn1, 4.598, 4.86)
    # Classical dentil blocks beneath portal cornice (strictly clear of cornice & entablature!)
    for du in [sa - pw + 0.12 + k * 0.24 for k in range(18)]:
        if du + 0.11 < sb + pw:
            d0, d1 = (p_out0 - 0.08, p_out0 - 0.014) if normal_sign < 0 else (p_out1 + 0.014, p_out1 + 0.08)
            bx("ExtTrim", "HORT_Limestone", du, du + 0.10, d0, d1, 4.46, 4.572)

    # Crisp packed anti-aliased carved "HORTICULTURE" frieze plaque on North Principal Portal!
    if inscribed_hort:
        f_face = p_out0 - 0.016 if normal_sign < 0 else p_out1 + 0.016
        xa, xb = sc - 1.88, sc + 1.88
        z_ia, z_ib = 3.82, 4.44
        if axis == "U":
            if normal_sign > 0:  # North-facing (+V): reading left-to-right when facing South (-V) means U goes xb -> xa!
                B.uv_panel("ExtSign", "HORT_PortalInscription", (xb, f_face, z_ia), (xa, f_face, z_ia), (xa, f_face, z_ib), (xb, f_face, z_ib))
            else:
                B.uv_panel("ExtSign", "HORT_PortalInscription", (xa, f_face, z_ia), (xb, f_face, z_ia), (xb, f_face, z_ib), (xa, f_face, z_ib))

    # Recessed dark-bronze glazed double doors + multi-pane upper transom + brass pulls!
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.070, sa + 0.130, c_fr - 0.055, c_fr + 0.055, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sb - 0.130, sb - 0.070, c_fr - 0.055, c_fr + 0.055, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.134, sb - 0.134, c_fr - 0.055, c_fr + 0.055, zb - 0.068, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.134, sb - 0.134, c_fr - 0.055, c_fr + 0.055, 2.54, 2.62)  # Transom bar!
    # Transom glass
    bx("ExtGlass", "HORT_Glass", sa + 0.138, sb - 0.138, c_fr - 0.005, c_fr + 0.005, 2.63, zb - 0.076)
    # Left & Right glazed double door leaves
    for la, lb in ((sa + 0.140, sc - 0.014), (sc + 0.014, sb - 0.140)):
        bx("ExtTrim", "HORT_DarkBronze", la, lb, c_fr - 0.032, c_fr + 0.032, za + 0.012, 1.02)
        bx("ExtTrim", "HORT_DarkBronze", la, lb, c_fr - 0.032, c_fr + 0.032, 2.38, 2.53)
        bx("ExtTrim", "HORT_DarkBronze", la, la + 0.11, c_fr - 0.032, c_fr + 0.032, 1.028, 2.372)
        bx("ExtTrim", "HORT_DarkBronze", lb - 0.11, lb, c_fr - 0.032, c_fr + 0.032, 1.028, 2.372)
        bx("ExtGlass", "HORT_Glass", la + 0.116, lb - 0.116, c_fr - 0.005, c_fr + 0.005, 1.036, 2.364)
        # Exterior & interior brass pull handles
        hu = lb - 0.065 if la < sc else la + 0.065
        for h_off in (-0.065, 0.065):
            p0 = (hu, c_fr + h_off, 1.08) if axis == "U" else (c_fr + h_off, hu, 1.08)
            p1 = (hu, c_fr + h_off, 1.46) if axis == "U" else (c_fr + h_off, hu, 1.46)
            B.rod("ExtTrim", "HORT_Brass", p0, p1, 0.014, 0.014, segs=8)

    # Interior dark-oak doorway jamb casing & threshold plate (ZERO raw brick indoors!)
    bx("IntTrim", "HORT_DarkWood", sa + 0.008, sa + 0.056, r0, r1, za + 0.014, zb - 0.010)
    bx("IntTrim", "HORT_DarkWood", sb - 0.056, sb - 0.008, r0, r1, za + 0.014, zb - 0.010)
    bx("IntTrim", "HORT_DarkWood", sa + 0.062, sb - 0.062, r0, r1, zb - 0.058, zb - 0.010)
    # Exterior granite entry threshold & wide welcoming steps (strictly clear of portal piers!)
    st0, st1 = (outer_c - 1.25, outer_c - 0.18) if normal_sign < 0 else (outer_c + 0.18, outer_c + 1.25)
    bx("ExtTrim", "HORT_Concrete", sa - 0.60, sb + 0.60, st0, st1, 0.000, 0.19)
    # Flanking vintage wall lanterns mounted on limestone jambs!
    l_c = p_out0 - 0.09 if normal_sign < 0 else p_out1 + 0.09
    for ls in (sa - 0.46, sb + 0.46):
        bx("ExtTrim", "HORT_DarkBronze", ls - 0.07, ls + 0.07, l_c - 0.07, l_c + 0.07, 2.52, 2.60)
        bx("ExtTrim", "HORT_WarmGlow", ls - 0.055, ls + 0.055, l_c - 0.055, l_c + 0.055, 2.26, 2.51)
        bx("ExtTrim", "HORT_DarkBronze", ls - 0.065, ls + 0.065, l_c - 0.065, l_c + 0.065, 2.20, 2.25)

    # Ornate wrought-iron Juliet balcony balustrade atop portal cornice!
    if balcony:
        bal_c = corn0 + 0.06 if normal_sign < 0 else corn1 - 0.06
        bx("ExtTrim", "HORT_WroughtIron", sa - pw, sb + pw, bal_c - 0.022, bal_c + 0.022, 5.64, 5.69)
        bx("ExtTrim", "HORT_WroughtIron", sa - pw, sb + pw, bal_c - 0.018, bal_c + 0.018, 4.92, 4.96)
        n_bal = 19
        for k in range(n_bal):
            bs = (sa - pw + 0.05) + k * ((sb + pw - (sa - pw) - 0.10) / (n_bal - 1))
            bx("ExtTrim", "HORT_WroughtIron", bs - 0.012, bs + 0.012, bal_c - 0.012, bal_c + 0.012, 4.968, 5.632)
        # Side return bars connecting railing back to brick facade
        for side_s in (sa - pw, sb + pw):
            ra, rb = (bal_c + 0.028, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, bal_c - 0.028)
            bx("ExtTrim", "HORT_WroughtIron", side_s - 0.018, side_s + 0.018, ra, rb, 5.64, 5.69)
            bx("ExtTrim", "HORT_WroughtIron", side_s - 0.015, side_s + 0.015, ra, rb, 4.92, 4.96)


def add_service_door(B, axis, outer_c, normal_sign, sa, sb, za, zb, ops_list, door_mat="HORT_DarkBronze"):
    """Articulated hollow-metal exterior service door w/ panel relief, kickplate, lever & drip cap."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    r0, r1 = (outer_c + 0.205, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.205)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    bx("ExtTrim", "HORT_DarkBronze", sa + 0.012, sa + 0.068, c_fr - 0.055, c_fr + 0.055, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sb - 0.068, sb - 0.012, c_fr - 0.055, c_fr + 0.055, za + 0.010, zb - 0.010)
    bx("ExtTrim", "HORT_DarkBronze", sa + 0.072, sb - 0.072, c_fr - 0.055, c_fr + 0.055, zb - 0.068, zb - 0.010)
    bx("ExtTrim", door_mat, sa + 0.074, sb - 0.074, c_fr - 0.028, c_fr + 0.028, za + 0.012, zb - 0.074)
    # Recessed panel relief stiles/rails + stainless kickplate + overhead drip cap
    po_a, po_b = (c_fr - 0.044, c_fr - 0.034) if normal_sign < 0 else (c_fr + 0.034, c_fr + 0.044)
    bx("ExtTrim", door_mat, sa + 0.084, sa + 0.19, po_a, po_b, za + 0.24, zb - 0.14)
    bx("ExtTrim", door_mat, sb - 0.19, sb - 0.084, po_a, po_b, za + 0.24, zb - 0.14)
    bx("ExtTrim", door_mat, sa + 0.196, sb - 0.196, po_a, po_b, za + 0.24, za + 0.36)
    bx("ExtTrim", door_mat, sa + 0.196, sb - 0.196, po_a, po_b, za + 1.02, za + 1.16)
    bx("ExtTrim", door_mat, sa + 0.196, sb - 0.196, po_a, po_b, zb - 0.24, zb - 0.14)
    bx("ExtTrim", "HORT_Stainless", sa + 0.09, sb - 0.09, po_a, po_b, za + 0.024, za + 0.22)
    dp_a, dp_b = (outer_c - 0.06, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.06)
    bx("ExtTrim", "HORT_LimestoneLight", sa - 0.05, sb + 0.05, dp_a, dp_b, zb + 0.012, zb + 0.16)
    bx("IntTrim", "HORT_DarkWood", sa + 0.008, sa + 0.050, r0, r1, za + 0.012, zb - 0.010)
    bx("IntTrim", "HORT_DarkWood", sb - 0.050, sb - 0.008, r0, r1, za + 0.012, zb - 0.010)
    bx("IntTrim", "HORT_DarkWood", sa + 0.056, sb - 0.056, r0, r1, zb - 0.052, zb - 0.010)


def add_facade_bands(B, axis, outer_c, normal_sign, s0, s1, gap_intervals=(), pilasters=(), vents=()):
    """Add raised pale limestone plinth, continuous L1/L2 belt course, brick pilasters w/ limestone capitals, downspouts & attic vents!"""
    p_a, p_b = (outer_c - 0.050, outer_c - 0.014) if normal_sign < 0 else (outer_c + 0.014, outer_c + 0.050)
    b_a, b_b = (outer_c - 0.062, outer_c - 0.014) if normal_sign < 0 else (outer_c + 0.014, outer_c + 0.062)
    pil_a, pil_b = (outer_c - 0.092, outer_c - 0.014) if normal_sign < 0 else (outer_c + 0.014, outer_c + 0.092)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if xb <= xa + 0.02:
            return
        if axis == "U":
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    # Split horizontal bands cleanly around portal gaps
    segs = []
    cur = s0
    for ga, gb in sorted(gap_intervals):
        if ga > cur + 0.05:
            segs.append((cur, min(s1, ga)))
        cur = max(cur, gb)
    if s1 > cur + 0.05:
        segs.append((cur, s1))

    for xa, xb in segs:
        # Pale Indiana limestone foundation plinth (Z=0.000..0.93)
        bx("ExtTrim", "HORT_Limestone", xa, xb, p_a, p_b, 0.000, Z_PLINTH - 0.01)
        # Continuous Indiana limestone L1/L2 belt course (Z=3.88..4.08)
        bx("ExtTrim", "HORT_LimestoneLight", xa, xb, b_a, b_b, 3.88, 4.08)
    # Continuous attic stone trim line & verdigris copper gutter frieze at top of brick wall (Z=11.08..11.71)
    bx("ExtTrim", "HORT_LimestoneLight", s0, s1, b_a, b_b, 11.06, 11.16)
    bx("ExtTrim", "HORT_VerdigrisCopper", s0, s1, b_a, b_b, 11.58, 11.71)

    # Shallow brick pilasters w/ carved limestone capitals & optional dark-bronze downspout (strictly >=10mm clear of frieze band!)
    cap_a, cap_b = (outer_c - 0.128, outer_c - 0.072) if normal_sign < 0 else (outer_c + 0.072, outer_c + 0.128)
    for ps, has_ds in pilasters:
        bx("ExtWall", "HORT_Brick", ps - 0.24, ps + 0.24, pil_a, pil_b, Z_PLINTH + 0.01, 3.86)
        bx("ExtWall", "HORT_Brick", ps - 0.24, ps + 0.24, pil_a, pil_b, 4.10, 11.024)
        bx("ExtTrim", "HORT_LimestoneLight", ps - 0.28, ps + 0.28, cap_a, cap_b, 11.032, 11.24)
        if has_ds:
            ds_c = outer_c - 0.155 if normal_sign < 0 else outer_c + 0.155
            bx("ExtTrim", "HORT_DarkBronze", ps - 0.045, ps + 0.045, ds_c - 0.045, ds_c + 0.045, 0.08, 11.56)

    # Dark recessed rectangular attic frieze vents right below copper frieze!
    v_a, v_b = (outer_c - 0.042, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.042)
    for vs, vw in vents:
        bx("ExtTrim", "HORT_LimestoneLight", vs - 0.5 * vw - 0.04, vs + 0.5 * vw + 0.04, v_a, v_b, 11.22, 11.50)
        v_in_a, v_in_b = (v_a - 0.014, v_a - 0.006) if normal_sign < 0 else (v_b + 0.006, v_b + 0.014)
        bx("ExtTrim", "HORT_DarkBronze", vs - 0.5 * vw, vs + 0.5 * vw, v_in_a, v_in_b, 11.26, 11.46)


# ---------------------------------------------------------------------------
# Build Complete Photo-Faithful Exterior Shell & Terracotta Clay-Tile Roof
# ---------------------------------------------------------------------------
def build_exterior(B):
    # =========================================================================
    # 1. NORTH PRINCIPAL FACADE — 625 AGRICULTURE MALL DR (V_NM = 18.66, V_WN = 20.05, V_EN = 19.60)
    # =========================================================================
    # 1a. Central Recessed Main Bar (V = 18.66, U = -10.57 .. +10.88)
    nm_ops = []
    add_limestone_portal(B, "U", V_NM, +1, 0.15, nm_ops, inscribed_hort=True, balcony=True)
    # Central triple sash above portal on L2 & L3 (single - wider center - single, official_north_portal_purdue_events.jpg!)
    for fl_idx, (za, zb) in enumerate(WIN_Z_BANDS[1:], start=1):
        za_use = 5.30 if fl_idx == 1 else za
        for wa, wb in ((-1.72, -0.82), (-0.54, 0.84), (1.12, 2.02)):
            add_sash_window(B, "U", V_NM, +1, wa, wb, za_use, zb, nm_ops)
    # Flanking Left & Right 1-2-1 window bays on ALL 3 floors!
    nm_wins = [
        (-9.45, -8.35), (-7.50, -6.42), (-6.28, -5.20), (-4.35, -3.25),
        (3.55, 4.65), (5.50, 6.58), (6.72, 7.80), (8.65, 9.75),
    ]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in nm_wins:
            add_sash_window(B, "U", V_NM, +1, wa, wb, za, zb, nm_ops)
    add_punched_ext_wall(B, "U", V_NM, U_NW + 0.01, U_NE - 0.01, 0.00, Z_WALL_TOP, +1, nm_ops)
    add_facade_bands(B, "U", V_NM, +1, U_NW + 0.08, U_NE - 0.08,
                     gap_intervals=[(-2.22, 2.52)],
                     pilasters=[(-2.55, True), (2.85, True)],
                     vents=[(-6.35, 1.35), (-1.25, 0.72), (0.15, 0.90), (1.55, 0.72), (6.65, 1.35)])

    # 1b. NW Projecting North Pavilion (V = 20.05, U = -31.78 .. -10.57, sv_nw_ag_mall.jpg!)
    wn_ops = []
    wn_wins = [
        (-29.75, -28.60), (-27.75, -26.60),
        (-24.20, -23.08), (-22.35, -21.23), (-20.50, -19.38),
        (-16.95, -15.83), (-15.10, -13.98), (-13.25, -12.13),
    ]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in wn_wins:
            add_sash_window(B, "U", V_WN, +1, wa, wb, za, zb, wn_ops)
    add_punched_ext_wall(B, "U", V_WN, U_W + WALL_T + 0.01, U_NW - WALL_T - 0.01, 0.00, Z_WALL_TOP, +1, wn_ops)
    add_facade_bands(B, "U", V_WN, +1, U_W + 0.02, U_NW - 0.02,
                     pilasters=[(-31.20, True), (-25.45, False), (-18.18, True), (-11.15, False)],
                     vents=[(-28.18, 1.25), (-21.80, 1.35), (-14.55, 1.35)])
    # Short NW East-facing step-back return wall (U = -10.57, V = 18.66 .. 20.05)
    add_punched_ext_wall(B, "V", U_NW, V_NM, V_WN, 0.00, Z_WALL_TOP, +1, [], pl_lo=0.45, pl_hi=0.45)
    add_facade_bands(B, "V", U_NW, +1, V_NM + 0.08, V_WN - 0.08)

    # 1c. NE Projecting North Pavilion (V = 19.60, U = +10.88 .. +31.86, sv_ne_ag_mall.jpg!)
    en_ops = []
    en_wins = [
        (12.25, 13.37), (14.10, 15.22), (15.95, 17.07),
        (19.50, 20.62), (21.35, 22.47), (23.20, 24.32),
        (26.75, 27.90), (28.75, 29.90),
    ]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in en_wins:
            add_sash_window(B, "U", V_EN, +1, wa, wb, za, zb, en_ops)
    add_punched_ext_wall(B, "U", V_EN, U_NE + WALL_T + 0.01, U_E - WALL_T - 0.01, 0.00, Z_WALL_TOP, +1, en_ops)
    add_facade_bands(B, "U", V_EN, +1, U_NE + 0.08, U_E - 0.02,
                     pilasters=[(11.45, False), (18.28, True), (25.55, False), (31.28, True)],
                     vents=[(14.66, 1.35), (21.90, 1.35), (28.32, 1.25)])
    # Short NE West-facing step-back return wall (U = +10.88, V = 18.66 .. 19.60)
    add_punched_ext_wall(B, "V", U_NE, V_NM, V_EN, 0.00, Z_WALL_TOP, -1, [], pl_lo=0.45, pl_hi=0.45)
    add_facade_bands(B, "V", U_NE, -1, V_NM + 0.08, V_EN - 0.08)

    # =========================================================================
    # 2. WEST FACADE — HORT DRIVE (U_W = -31.78, V = -21.09 .. +20.05, sv_west_north / sv_west_south!)
    # =========================================================================
    w_ops = []
    # Grand West Limestone Portal + Juliet-Balcony Recessed 2-Pane Transom + Soaring 2-Story Arched Staircase Window (V = +2.80!)
    add_limestone_portal(B, "V", U_W, -1, 2.80, w_ops, inscribed_hort=False, balcony=True)
    add_portal_transom_window(B, "V", U_W, -1, 2.80, 2.36, 4.94, 5.54, w_ops)
    # Carved limestone spandrel cleanly above transom & below arched window sill (Z = 5.64 .. 6.26)
    B.box("ExtTrim", "HORT_LimestoneLight", U_W - 0.06, U_W - 0.014, 1.48, 4.12, 5.64, 6.26)
    add_arched_stair_window(B, "V", U_W, -1, 2.80, 2.46, 6.42, 9.42, w_ops)
    # North of West Portal (3 + 3 + 1 bays) & South of West Portal (1 + 3 + 3 bays, 1938 extension!)
    w_wins_all = [
        (17.10, 18.22), (15.30, 16.42), (13.50, 14.62),
        (10.80, 11.92), (9.00, 10.12), (7.20, 8.32),
        (5.45, 6.45),  # Single bay immediately north of West Stairwell!
        (-4.50, -3.38), (-6.30, -5.18), (-8.10, -6.98),
        (-11.20, -10.08), (-13.00, -11.88), (-14.80, -13.68),
        (-17.40, -16.28), (-19.20, -18.08),
    ]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in w_wins_all:
            add_sash_window(B, "V", U_W, -1, wa, wb, za, zb, w_ops)
    # Single window immediately south of West Stairwell (V = -1.75..-0.75) on L2 & L3 (sv_west_north.jpg!)
    for za, zb in WIN_Z_BANDS[1:]:
        add_sash_window(B, "V", U_W, -1, -1.75, -0.75, za, zb, w_ops)
    add_punched_ext_wall(B, "V", U_W, V_WS, V_WN, 0.00, Z_WALL_TOP, -1, w_ops, pl_lo=0.44, pl_hi=0.44)
    add_facade_bands(B, "V", U_W, -1, V_WS + 0.02, V_WN - 0.02,
                     gap_intervals=[(0.52, 5.08)],
                     pilasters=[(19.45, False), (12.68, True), (6.78, False), (-2.55, True), (-9.65, False), (-15.95, True), (-20.48, False)],
                     vents=[(15.86, 1.35), (9.56, 1.35), (-5.74, 1.35), (-12.44, 1.35), (-17.74, 1.20)])

    # =========================================================================
    # 3. EAST FACADE — MARSTELLER ST (U_E = +31.86, V = -9.25 .. +19.60, sv_east_north / sv_east_mid!)
    # =========================================================================
    e_ops = []
    # Grand Symmetric East Limestone Portal + Juliet-Balcony Recessed 2-Pane Transom + Soaring 2-Story Arched Staircase Window (V = +5.20!)
    add_limestone_portal(B, "V", U_E, +1, 5.20, e_ops, inscribed_hort=False, balcony=True)
    add_portal_transom_window(B, "V", U_E, +1, 5.20, 2.36, 4.94, 5.54, e_ops)
    B.box("ExtTrim", "HORT_LimestoneLight", U_E + 0.014, U_E + 0.06, 3.88, 6.52, 5.64, 6.26)
    add_arched_stair_window(B, "V", U_E, +1, 5.20, 2.46, 6.42, 9.42, e_ops)
    # Symmetric 1 + (1-2-1) bays North AND South of East Portal!
    e_wins = [
        (8.10, 9.18), (11.55, 12.63), (13.38, 14.42), (14.56, 15.60), (16.35, 17.43),
        (1.15, 2.23), (-1.45, -0.37), (-3.25, -2.21), (-4.43, -3.39), (-6.25, -5.17),
    ]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in e_wins:
            add_sash_window(B, "V", U_E, +1, wa, wb, za, zb, e_ops)
    add_punched_ext_wall(B, "V", U_E, V_ES, V_EN, 0.00, Z_WALL_TOP, +1, e_ops, pl_lo=0.44, pl_hi=0.44)
    add_facade_bands(B, "V", U_E, +1, V_ES + 0.02, V_EN - 0.02,
                     gap_intervals=[(2.92, 7.48)],
                     pilasters=[(19.00, False), (10.35, True), (0.20, True), (-8.65, False)],
                     vents=[(14.49, 1.40), (-3.32, 1.40)])

    # =========================================================================
    # 4. SOUTH WING ENDS & U-SHAPED SOUTH COURTYARD (sv_sw_oblique, sv_se_garden_oblique, esri_z20!)
    # =========================================================================
    # 4a. South End of West Wing (V_WS = -21.09, U = -31.78 .. -13.88, sv_sw_oblique.jpg!)
    ws_ops = []
    add_service_door(B, "U", V_WS, -1, -21.45, -20.25, Z_F1, 2.48, ws_ops)
    for wa, wb in ((-29.75, -28.60), (-27.70, -26.55), (-18.90, -17.75), (-16.85, -15.70)):
        add_sash_window(B, "U", V_WS, -1, wa, wb, WIN_Z_BANDS[0][0], WIN_Z_BANDS[0][1], ws_ops)
    for za, zb in WIN_Z_BANDS[1:]:
        for wa, wb in ((-29.75, -28.60), (-27.70, -26.55), (-18.90, -17.75), (-16.85, -15.70)):
            add_sash_window(B, "U", V_WS, -1, wa, wb, za, zb, ws_ops)
    add_punched_ext_wall(B, "U", V_WS, U_W + WALL_T + 0.01, U_CW - WALL_T - 0.01, 0.00, Z_WALL_TOP, -1, ws_ops)
    add_facade_bands(B, "U", V_WS, -1, U_W + 0.02, U_CW - 0.02,
                     gap_intervals=[(-21.60, -20.10)],
                     pilasters=[(-31.18, True), (-14.48, True)],
                     vents=[(-28.15, 1.20), (-17.30, 1.20)])
    # Concrete entry stoop strictly in front of South service door (U = -21.65 .. -20.05)
    B.box("ExtTrim", "HORT_Concrete", -21.65, -20.05, V_WS - 1.15, V_WS - 0.068, 0.000, 0.18)
    # Recessed dark-concrete sunken basement egress stairwell pit & 3-sided guardrail strictly clear of door jamb (U = -19.65 .. -14.20!)
    B.box("ExtTrim", "HORT_Concrete", -19.65, -19.45, V_WS - 1.65, V_WS - 0.068, 0.000, 0.38)  # West curb
    B.box("ExtTrim", "HORT_Concrete", -14.40, -14.20, V_WS - 1.65, V_WS - 0.068, 0.000, 0.38)  # East curb
    B.box("ExtTrim", "HORT_Concrete", -19.43, -14.42, V_WS - 1.65, V_WS - 1.45, 0.000, 0.38)   # South curb
    B.box("ExtTrim", "HORT_DarkConcrete", -19.43, -14.42, V_WS - 1.43, V_WS - 0.072, 0.000, 0.06)  # Dark pit floor
    # 4 descending dark concrete egress steps + bottom slatted iron drain grate inside stairwell pit
    for sk in range(4):
        su0 = -19.42 + sk * 0.44
        B.box("ExtTrim", "HORT_DarkConcrete", su0, su0 + 0.42, V_WS - 1.41, V_WS - 0.10, 0.068, 0.30 - sk * 0.06)
    for gk in range(6):
        gv = V_WS - 1.32 + gk * 0.21
        B.box("ExtTrim", "HORT_WroughtIron", -17.30, -14.60, gv, gv + 0.07, 0.068, 0.095)
    # 3-sided wrought-iron safety guardrail atop West, South, and East pit curbs (stopping cleanly at U = -19.55, 0.70m clear of South door!)
    B.box("ExtTrim", "HORT_WroughtIron", -19.58, -14.27, V_WS - 1.58, V_WS - 1.52, 1.24, 1.29)  # South top rail
    B.box("ExtTrim", "HORT_WroughtIron", -19.58, -14.27, V_WS - 1.57, V_WS - 1.53, 0.80, 0.84)  # South mid rail
    for ru in (-19.55, -18.50, -17.45, -16.40, -15.35, -14.30):
        B.box("ExtTrim", "HORT_WroughtIron", ru - 0.020, ru + 0.020, V_WS - 1.57, V_WS - 1.53, 0.388, 1.232)
    for su_side in (-19.55, -14.30):
        B.box("ExtTrim", "HORT_WroughtIron", su_side - 0.022, su_side + 0.022, V_WS - 1.51, V_WS - 0.08, 1.24, 1.29)
        B.box("ExtTrim", "HORT_WroughtIron", su_side - 0.018, su_side + 0.018, V_WS - 1.51, V_WS - 0.08, 0.80, 0.84)
        for rv_p in (V_WS - 0.85, V_WS - 0.12):
            B.box("ExtTrim", "HORT_WroughtIron", su_side - 0.020, su_side + 0.020, rv_p - 0.020, rv_p + 0.020, 0.388, 1.232)

    # 4b. South End of East Wing (V_ES = -9.25, U = +13.76 .. +31.86, sv_se_garden_oblique.jpg!)
    es_ops = []
    es_wins = [(15.65, 16.75), (17.75, 18.85), (22.25, 23.35), (25.65, 26.75), (27.85, 28.95)]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in es_wins:
            add_sash_window(B, "U", V_ES, -1, wa, wb, za, zb, es_ops)
    add_punched_ext_wall(B, "U", V_ES, U_CE + WALL_T + 0.01, U_E - WALL_T - 0.01, 0.00, Z_WALL_TOP, -1, es_ops)
    add_facade_bands(B, "U", V_ES, -1, U_CE + 0.02, U_E - 0.02,
                     pilasters=[(14.36, True), (31.26, True)],
                     vents=[(17.25, 1.20), (22.80, 1.20), (27.30, 1.20)])

    # 4c. Central South Courtyard Wall (V_CS = +3.05, U = -13.88 .. +10.88) w/ South Garden Double Entrance!
    cs_ops = []
    add_limestone_portal(B, "U", V_CS, -1, -1.50, cs_ops, inscribed_hort=False, balcony=False)
    for za, zb in WIN_Z_BANDS[1:]:
        add_sash_window(B, "U", V_CS, -1, -2.55, -1.65, za, zb, cs_ops)
        add_sash_window(B, "U", V_CS, -1, -1.35, -0.45, za, zb, cs_ops)
    cs_wins = [(-11.80, -10.68), (-9.40, -8.28), (-6.80, -5.68), (2.40, 3.52), (5.00, 6.12), (7.60, 8.72)]
    for za, zb in WIN_Z_BANDS:
        for wa, wb in cs_wins:
            add_sash_window(B, "U", V_CS, -1, wa, wb, za, zb, cs_ops)
    add_punched_ext_wall(B, "U", V_CS, U_CW + 0.01, U_NE - 0.01, 0.00, Z_WALL_TOP, -1, cs_ops)
    add_facade_bands(B, "U", V_CS, -1, U_CW + 0.08, U_NE - 0.08,
                     gap_intervals=[(-3.88, 0.88)],
                     vents=[(-8.80, 1.30), (-1.50, 1.20), (5.56, 1.30)])

    # 4d. West Wing East Courtyard Wall (U_CW = -13.88, V = -21.09 .. +3.05) + 1-Story Courtyard Annex!
    cw_ops = []
    cw_wins_all = [(-19.00, -17.88), (-16.20, -15.08), (-13.40, -12.28), (-10.20, -9.08), (-7.00, -5.88), (-3.20, -2.08), (-0.40, 0.72)]
    # L1 windows strictly north of 1-story annex (V > -3.8); L2 & L3 windows run full courtyard length!
    for wa, wb in cw_wins_all:
        if wa > -3.8:
            add_sash_window(B, "V", U_CW, +1, wa, wb, WIN_Z_BANDS[0][0], WIN_Z_BANDS[0][1], cw_ops)
    for za, zb in WIN_Z_BANDS[1:]:
        for wa, wb in cw_wins_all:
            add_sash_window(B, "V", U_CW, +1, wa, wb, za, zb, cw_ops)
    add_punched_ext_wall(B, "V", U_CW, V_WS, V_CS, 0.00, Z_WALL_TOP, +1, cw_ops, pl_lo=0.44, pl_hi=0.44)
    add_facade_bands(B, "V", U_CW, +1, V_WS + 0.02, V_CS - 0.08,
                     gap_intervals=[(-19.96, -3.84)],
                     vents=[(-15.60, 1.30), (-8.60, 1.30), (-1.20, 1.20)])
    # 1-Story Brick Courtyard Loading/Service Annex hugging U_CW (V = -19.80 .. -4.00, brick starts cleanly above limestone plinth!)
    anx_u0, anx_u1 = U_CW + 0.016, U_CW + 1.88
    B.box("ExtTrim", "HORT_Limestone", anx_u0, anx_u1 + 0.03, -19.82, -3.98, 0.000, 0.72)
    B.box("ExtWall", "HORT_Brick", anx_u0, anx_u1, -19.80, -4.00, 0.732, 3.68)
    B.box("ExtTrim", "HORT_LimestoneLight", anx_u0, anx_u1 + 0.06, -19.85, -3.95, 3.692, 3.86)
    B.box("ExtRoof", "HORT_FlatRoofGray", anx_u0 + 0.08, anx_u1 - 0.08, -19.72, -4.08, 3.872, 3.92)
    # 4 recessed dark horizontal service ribbon windows on East face of 1-story annex (sv_se_garden_oblique.jpg!)
    for av in (-17.4, -13.6, -9.8, -6.2):
        B.box("ExtTrim", "HORT_DarkBronze", anx_u1 + 0.008, anx_u1 + 0.05, av - 0.85, av + 0.85, 2.15, 2.78)
        B.box("ExtTrim", "HORT_LimestoneLight", anx_u1 + 0.008, anx_u1 + 0.065, av - 0.90, av + 0.90, 2.04, 2.14)

    # 4e. East Wing West Courtyard Wall (U_CE = +13.76, V = -9.25 .. +1.78) & NE Courtyard Corner Jog!
    ce_ops = []
    for za, zb in WIN_Z_BANDS:
        for wa, wb in ((-7.40, -6.28), (-4.60, -3.48), (-1.80, -0.68)):
            add_sash_window(B, "V", U_CE, -1, wa, wb, za, zb, ce_ops)
    add_punched_ext_wall(B, "V", U_CE, V_ES, V_CN, 0.00, Z_WALL_TOP, -1, ce_ops, pl_lo=0.44, pl_hi=0.44)
    add_facade_bands(B, "V", U_CE, -1, V_ES + 0.02, V_CN - 0.02, vents=[(-4.04, 1.30)])
    # NE Courtyard corner jog walls (V_CN starts strictly east of U_NE brick thickness so ZERO brick SAT overlap!)
    add_punched_ext_wall(B, "U", V_CN, U_NE + EXT_T + 0.012, U_CE - 0.012, 0.00, Z_WALL_TOP, -1, [], pl_lo=0.10, pl_hi=0.02)
    add_facade_bands(B, "U", V_CN, -1, U_NE + 0.08, U_CE - 0.08)
    add_punched_ext_wall(B, "V", U_NE, V_CN, V_CS, 0.00, Z_WALL_TOP, -1, [], pl_lo=0.45, pl_hi=0.45)
    add_facade_bands(B, "V", U_NE, -1, V_CN + 0.08, V_CS - 0.08)

    # =========================================================================
    # 5. DEEP OVERHANGING BOXED EAVES & TERRACOTTA CLAY-TILE HIPPED ROOF COMPLEX (esri_z20_aerial_hort.jpg!)
    # =========================================================================
    ov = 0.96
    # U-shaped perimeter deep dark-brown overhanging boxed eaves (strictly Z=11.73..12.04, disjoint from walls!)
    eave_poly = [
        (U_W - ov, V_WS - ov),
        (U_CW + ov, V_WS - ov),
        (U_CW + ov, V_CS - ov),
        (U_NE - ov, V_CS - ov),
        (U_NE - ov, V_CN - ov),
        (U_CE - ov, V_CN - ov),
        (U_CE - ov, V_ES - ov),
        (U_E + ov, V_ES - ov),
        (U_E + ov, V_EN + ov),
        (U_NE + ov, V_EN + ov),
        (U_NE + ov, V_NM + ov),
        (U_NW - ov, V_NM + ov),
        (U_NW - ov, V_WN + ov),
        (U_W - ov, V_WN + ov),
    ]
    # Emit U-shaped eave soffit as 3 clean non-overlapping rectangles (strictly disjoint along U = U_CW + ov & U = U_CE - ov!)
    B.box("ExtRoof", "HORT_EaveBrown", U_W - ov, U_CW + ov, V_WS - ov, V_WN + ov, Z_EAVE0, Z_EAVE1)
    B.box("ExtRoof", "HORT_EaveBrown", U_CW + ov + 0.01, U_NW - ov, V_CS - ov, V_WN + ov, Z_EAVE0, Z_EAVE1)
    B.box("ExtRoof", "HORT_EaveBrown", U_NW - ov + 0.01, U_NE + ov - 0.01, V_CS - ov, V_NM + ov, Z_EAVE0, Z_EAVE1)
    B.box("ExtRoof", "HORT_EaveBrown", U_NE + ov, U_CE - ov - 0.01, V_CN - ov, V_EN + ov, Z_EAVE0, Z_EAVE1)
    B.box("ExtRoof", "HORT_EaveBrown", U_CE - ov, U_E + ov, V_ES - ov, V_EN + ov, Z_EAVE0, Z_EAVE1)

    # Interlocking Terracotta Clay-Tile Hipped Roof Slopes (Z = 12.05 -> 14.63 m, ZERO overlapping planes!)
    # Exact ridge skeleton matching esri_z20_aerial_hort.jpg 1:1:
    ze = Z_EAVE1 + 0.015
    zr = Z_RIDGE
    # West Wing ridge centerline U_RW = -22.83 (flat HVAC well U=-24.15..-21.50, V=-12.8..+11.4!)
    u_rw0, u_rw1 = -24.15, -21.50
    v_rws, v_rwn = -12.80, 11.40
    # East Wing ridge centerline U_RE = +22.81 (flat NE deck U=+21.55..+24.15, V=+1.5..+11.4!)
    u_re0, u_re1 = 21.55, 24.15
    v_res, v_ren = -1.20, 11.40
    # Central Main Bar ridge line at V_RC = +11.40 spanning between West well & East deck!
    # Outer eave corners
    xw_out, xw_in = U_W - ov, U_CW + ov        # -32.74, -12.92
    xe_in, xe_out = U_CE - ov, U_E + ov        # +12.80, +32.82
    yws_out, ywn_out = V_WS - ov, V_WN + ov    # -22.05, +21.01
    yes_out, yen_out = V_ES - ov, V_EN + ov    # -10.21, +20.56
    ycs_out, ynm_out = V_CS - ov, V_NM + ov    # +2.09, +19.62

    # 1. West Wing 4 hipped slopes wrapping the recessed flat HVAC well!
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xw_out, yws_out, ze), (xw_out, ywn_out, ze), (u_rw0, v_rwn, zr), (u_rw0, v_rws, zr)
    ])  # West outer slope
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xw_out, yws_out, ze), (xw_in, yws_out, ze), (u_rw1, v_rws, zr), (u_rw0, v_rws, zr)
    ])  # West-South hip end
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xw_in, yws_out, ze), (xw_in, ycs_out, ze), (u_rw1, v_rwn, zr), (u_rw1, v_rws, zr)
    ])  # West-East courtyard slope (cleanly meets valley at (xw_in, ycs_out) -> (u_rw1, v_rwn)!)
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xw_out, ywn_out, ze), (U_NW + 0.10, ywn_out, ze), (u_rw1, v_rwn, zr), (u_rw0, v_rwn, zr)
    ])  # NW North hip slope

    # 2. Central North Main Bar slopes (North & South courtyard slopes cleanly meeting valleys!)
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (U_NW + 0.10, ynm_out, ze), (U_NE - 0.10, ynm_out, ze), (u_re0, v_ren, zr), (u_rw1, v_rwn, zr)
    ])  # Central North slope
    # Small NW & NE step-back gable cheeks sealing the 1.4m / 0.9m North recess cleanly!
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (U_NW + 0.10, ywn_out, ze), (U_NW + 0.10, ynm_out, ze), (u_rw1, v_rwn, zr)
    ])
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (U_NE - 0.10, ynm_out, ze), (U_NE - 0.10, yen_out, ze), (u_re0, v_ren, zr)
    ])
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xw_in, ycs_out, ze), (xe_in, ycs_out, ze), (u_re0, v_ren, zr), (u_rw1, v_rwn, zr)
    ])  # Central South courtyard slope!

    # 3. East Wing 4 hipped slopes wrapping the NE flat deck!
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (U_NE - 0.10, yen_out, ze), (xe_out, yen_out, ze), (u_re1, v_ren, zr), (u_re0, v_ren, zr)
    ])  # NE North hip slope
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xe_out, yen_out, ze), (xe_out, yes_out, ze), (u_re1, v_res, zr), (u_re1, v_ren, zr)
    ])  # East outer slope
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xe_out, yes_out, ze), (xe_in, yes_out, ze), (u_re0, v_res, zr), (u_re1, v_res, zr)
    ])  # East-South hip end
    B.sloped_poly("ExtRoof", "HORT_TerracottaTile", [
        (xe_in, yes_out, ze), (xe_in, ycs_out, ze), (u_re0, v_ren, zr), (u_re0, v_res, zr)
    ])  # East-West courtyard slope!

    # 4. Recessed Flat Gray Rooftop Mechanical Wells + 7 West HVAC Units (esri_z20_aerial_hort.jpg!)
    B.box("ExtRoof", "HORT_FlatRoofGray", u_rw0 + 0.04, u_rw1 - 0.04, v_rws + 0.04, v_rwn - 0.04, zr - 0.36, zr - 0.18)
    for k in range(7):
        hv_v = -10.8 + k * 3.35
        B.box("ExtTrim", "HORT_GalvSteel", -23.55, -22.10, hv_v - 0.85, hv_v + 0.85, zr - 0.17, zr + 0.58)
        B.box("ExtTrim", "HORT_DarkBronze", -23.30, -22.35, hv_v - 0.55, hv_v + 0.55, zr + 0.588, zr + 0.68)
    # East Wing NE flat rooftop deck + twin vertical stainless exhaust stacks (sv_east_north.jpg!)
    B.box("ExtRoof", "HORT_FlatRoofGray", u_re0 + 0.04, u_re1 - 0.04, v_res + 0.04, v_ren - 0.04, zr - 0.36, zr - 0.18)
    for sv_s in (4.20, 6.20):
        B.cyl("ExtTrim", "HORT_Stainless", 23.0, sv_s, zr - 0.17, zr + 1.35, 0.14, segs=12)
        B.cyl("ExtTrim", "HORT_GalvSteel", 23.0, sv_s, zr + 1.36, zr + 1.48, 0.22, segs=12)

    # 5. Three Pitched Terracotta Courtyard Roof Dormers (2 on West Wing East slope, 1 on East Wing West slope!)
    for du, dv, sgn in ((-17.6, -10.5, +1), (-17.6, -4.0, +1), (17.6, -1.8, -1)):
        B.box("ExtRoof", "HORT_EaveBrown", du - 1.10, du + 1.10, dv - 1.05, dv + 1.05, 12.60, 13.75)
        B.box("ExtRoof", "HORT_TerracottaTile", du - 1.25, du + 1.25, dv - 1.20, dv + 1.20, 13.76, 13.98)
        # Recessed dark louver vent facing courtyard
        l0, l1 = (du + 1.11, du + 1.16) if sgn > 0 else (du - 1.16, du - 1.11)
        B.box("ExtTrim", "HORT_DarkBronze", l0, l1, dv - 0.72, dv + 0.72, 12.88, 13.56)

    # 6. Four Dark Skylight / Louver Monitors on Central Main Bar South Slope (esri_z20_aerial_hort.jpg!)
    for su in (-6.2, -1.6, 2.8, 6.8):
        B.box("ExtRoof", "HORT_DarkBronze", su - 0.85, su + 0.85, 6.20, 7.90, 12.95, 13.72)
        B.box("ExtRoof", "HORT_FlatRoofGray", su - 0.92, su + 0.92, 6.12, 7.98, 13.73, 13.86)

    # 7. Tall Historic Red-Brick Courtyard Chimney on East Wing (sv_se_garden_oblique.jpg -> Z = 17.50 m!)
    B.box("ExtWall", "HORT_Brick", 15.10, 16.45, -5.80, -4.45, 12.15, 17.28)
    B.box("ExtTrim", "HORT_LimestoneLight", 14.98, 16.57, -5.92, -4.33, 17.29, 17.50)


# ---------------------------------------------------------------------------
# Interior Architectural Components (Partitions, Stairs, Restrooms, Labs, Studios!)
# ---------------------------------------------------------------------------
def add_int_wall_u(B, uc, v0, v1, z0, z1, doors=(), thick=0.15):
    """Interior plaster partition along constant U with dark-oak cased doors & dual-side brass lever handles."""
    if v1 - v0 < 0.05:
        return
    u0, u1 = uc - thick * 0.5, uc + thick * 0.5
    za, zb = z0 + 0.014, z1 - 0.016
    ds = sorted((max(v0 + 0.08, da), min(v1 - 0.08, db), min(zb - 0.14, z0 + dh)) for da, db, dh in doors if db > da + 0.30)
    cur = v0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box("IntWall", "HORT_Plaster", u0, u1, cur, da, za, zb)
            B.box("IntTrim", "HORT_DarkWood", u0 - 0.016, u0 - 0.008, cur + 0.01, da - 0.01, za, za + 0.13)
            B.box("IntTrim", "HORT_DarkWood", u1 + 0.008, u1 + 0.016, cur + 0.01, da - 0.01, za, za + 0.13)
        if zb - dh > 0.04:
            B.box("IntWall", "HORT_Plaster", u0, u1, da, db, dh, zb)
        B.box("IntTrim", "HORT_DarkWood", u0 - 0.014, u1 + 0.014, da + 0.008, da + 0.056, za, dh - 0.008)
        B.box("IntTrim", "HORT_DarkWood", u0 - 0.014, u1 + 0.014, db - 0.056, db - 0.008, za, dh - 0.008)
        B.box("IntTrim", "HORT_DarkWood", u0 - 0.014, u1 + 0.014, da + 0.062, db - 0.062, dh - 0.056, dh - 0.008)
        # Open ajar solid-oak academic door leaf + dual-side brass levers for single doors!
        if db - da < 1.35:
            B.box("IntTrim", "HORT_Oak", u1 + 0.020, u1 + 0.062, da + 0.070, da + 0.72, za + 0.008, dh - 0.068)
            for su_h in (u1 + 0.008, u1 + 0.074):
                B.cyl("IntTrim", "HORT_Brass", su_h, da + 0.62, za + 0.94, za + 1.04, 0.014, segs=8)
                B.rod("IntTrim", "HORT_Brass", (su_h, da + 0.62, za + 0.99), (su_h, da + 0.50, za + 0.99), 0.010, 0.009, segs=8)
        cur = db
    if v1 > cur + 0.02:
        B.box("IntWall", "HORT_Plaster", u0, u1, cur, v1, za, zb)
        B.box("IntTrim", "HORT_DarkWood", u0 - 0.016, u0 - 0.008, cur + 0.01, v1 - 0.01, za, za + 0.13)
        B.box("IntTrim", "HORT_DarkWood", u1 + 0.008, u1 + 0.016, cur + 0.01, v1 - 0.01, za, za + 0.13)


def add_int_wall_v(B, vc, u0, u1, z0, z1, doors=(), thick=0.15):
    """Interior plaster partition along constant V with dark-oak cased doors & dual-side brass lever handles."""
    if u1 - u0 < 0.05:
        return
    v0, v1 = vc - thick * 0.5, vc + thick * 0.5
    za, zb = z0 + 0.014, z1 - 0.016
    ds = sorted((max(u0 + 0.08, da), min(u1 - 0.08, db), min(zb - 0.14, z0 + dh)) for da, db, dh in doors if db > da + 0.30)
    cur = u0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box("IntWall", "HORT_Plaster", cur, da, v0, v1, za, zb)
            B.box("IntTrim", "HORT_DarkWood", cur + 0.01, da - 0.01, v0 - 0.016, v0 - 0.008, za, za + 0.13)
            B.box("IntTrim", "HORT_DarkWood", cur + 0.01, da - 0.01, v1 + 0.008, v1 + 0.016, za, za + 0.13)
        if zb - dh > 0.04:
            B.box("IntWall", "HORT_Plaster", da, db, v0, v1, dh, zb)
        B.box("IntTrim", "HORT_DarkWood", da + 0.008, da + 0.056, v0 - 0.014, v1 + 0.014, za, dh - 0.008)
        B.box("IntTrim", "HORT_DarkWood", db - 0.056, db - 0.008, v0 - 0.014, v1 + 0.014, za, dh - 0.008)
        B.box("IntTrim", "HORT_DarkWood", da + 0.062, db - 0.062, v0 - 0.014, v1 + 0.014, dh - 0.056, dh - 0.008)
        if db - da < 1.35:
            B.box("IntTrim", "HORT_Oak", da + 0.070, da + 0.72, v1 + 0.020, v1 + 0.062, za + 0.008, dh - 0.068)
            for sv_h in (v1 + 0.008, v1 + 0.074):
                B.cyl("IntTrim", "HORT_Brass", da + 0.62, sv_h, za + 0.94, za + 1.04, 0.014, segs=8)
                B.rod("IntTrim", "HORT_Brass", (da + 0.62, sv_h, za + 0.99), (da + 0.50, sv_h, za + 0.99), 0.010, 0.009, segs=8)
        cur = db
    if u1 > cur + 0.02:
        B.box("IntWall", "HORT_Plaster", cur, u1, v0, v1, za, zb)
        B.box("IntTrim", "HORT_DarkWood", cur + 0.01, u1 - 0.01, v0 - 0.016, v0 - 0.008, za, za + 0.13)
        B.box("IntTrim", "HORT_DarkWood", cur + 0.01, u1 - 0.01, v1 + 0.008, v1 + 0.016, za, za + 0.13)


def add_switchback_stairwell(B, u_ext, u_in, v0, v1, dir_u, z_floors):
    """Monumental 3-story historic terrazzo/oak switchback staircase w/ smooth sloped plaster soffits, under-landing columns & grounded guardrails!
    dir_u = +1 for West stairwell (outer window at u_ext, corridor at u_in > u_ext)
    dir_u = -1 for East stairwell (outer window at u_ext, corridor at u_in < u_ext)
    """
    vm = 0.5 * (v0 + v1)
    u_a, u_b = min(u_ext, u_in), max(u_ext, u_in)
    # Landing sits against exterior arched-window side (1.66 m deep!), flights run flush to the L2/L3 floor slab edge u_in!
    if dir_u > 0:
        u_land0, u_land1 = u_a + 0.04, u_a + 1.70
        u_flt0, u_flt1 = u_land1 + 0.02, u_b - 0.01
    else:
        u_land0, u_land1 = u_b - 1.70, u_b - 0.04
        u_flt0, u_flt1 = u_a + 0.01, u_land0 - 0.02

    # Structural plaster columns strictly UNDERNEATH each mid-landing slab (never piercing flights, rails, or L3 arched window!)
    col_u = u_land1 - 0.14 if dir_u > 0 else u_land0 + 0.14
    zm1 = 0.5 * (z_floors[0] + z_floors[1])
    zm2 = 0.5 * (z_floors[1] + z_floors[2])
    for cv_c in (v0 + 0.24, v1 - 0.24):
        B.box("IntStair", "HORT_Plaster", col_u - 0.08, col_u + 0.08, cv_c - 0.08, cv_c + 0.08, z_floors[0] + 0.016, zm1 - 0.188)
        B.box("IntStair", "HORT_Plaster", col_u - 0.08, col_u + 0.08, cv_c - 0.08, cv_c + 0.08, zm1 + 0.008, zm2 - 0.188)

    for fl in range(len(z_floors) - 1):
        za, zb = z_floors[fl], z_floors[fl + 1]
        zm = 0.5 * (za + zb)
        # Solid terrazzo mid-landing slab (strictly clear of stairwell walls/baseboards!)
        B.box("IntStair", "HORT_Terrazzo", u_land0, u_land1, v0 + 0.12, v1 - 0.12, zm - 0.18, zm)
        # Flight 1 (South half v0+0.13..vm-0.12) & Flight 2 (North half vm+0.12..v1-0.13)
        for flt_idx, (fv0, fv1, z_lo, z_hi, go_to_win) in enumerate([
            (v0 + 0.13, vm - 0.12, za, zm, True),
            (vm + 0.12, v1 - 0.13, zm, zb, False),
        ]):
            n_st = 10
            u_start = (u_flt1 if dir_u > 0 else u_flt0) if go_to_win else (u_flt0 if dir_u > 0 else u_flt1)
            u_end = (u_flt0 if dir_u > 0 else u_flt1) if go_to_win else (u_flt1 if dir_u > 0 else u_flt0)
            du = (u_end - u_start) / n_st
            dz = (z_hi - z_lo) / n_st
            # Smooth monolithic sloped white plaster stair waist soffit completely concealing step undersides (ZERO sawtooth!)
            z_bot_lo = max(0.016, z_lo - 0.01)
            z_bot_hi = z_hi - 0.09
            p_lo0 = (u_start, fv0 + 0.010, z_bot_lo)
            p_lo1 = (u_start, fv1 - 0.010, z_bot_lo)
            p_hi1 = (u_end, fv1 - 0.010, z_bot_hi)
            p_hi0 = (u_end, fv0 + 0.010, z_bot_hi)
            B.sloped_poly("IntStair", "HORT_Plaster", [p_lo0, p_lo1, p_hi1, p_hi0], thick=0.22 if fl > 0 or flt_idx > 0 else 0.14)
            # Individual solid terrazzo treads & risers seated strictly ABOVE sloped plaster waist slab!
            for k in range(n_st):
                ua_s = min(u_start + k * du, u_start + (k + 1) * du)
                ub_s = max(u_start + k * du, u_start + (k + 1) * du)
                zt_top = z_lo + (k + 1) * dz
                zt_bot = z_lo + k * dz + 0.008
                B.box("IntStair", "HORT_Terrazzo", ua_s, ub_s, fv0, fv1, zt_bot, zt_top)
            # Sloped oak handrail + wrought-iron balusters & grounded end newel posts on inner open edge!
            rv = fv1 - 0.04 if flt_idx == 0 else fv0 + 0.04
            B.rod("IntStair", "HORT_Oak", (u_start, rv, z_lo + 0.94), (u_end, rv, z_hi + 0.94), 0.032, 0.032, segs=12)
            B.rod("IntStair", "HORT_WroughtIron", (u_start, rv, z_lo + 0.10), (u_end, rv, z_hi + 0.10), 0.020, 0.020, segs=10)
            for k in range(n_st + 1):
                frac = k / n_st
                bu = u_start + frac * (u_end - u_start)
                bz = z_lo + frac * (z_hi - z_lo)
                rad = 0.022 if k in (0, n_st) else 0.012
                B.cyl("IntStair", "HORT_WroughtIron", bu, rv, bz + 0.08, bz + 0.92, rad, segs=10)
        # Mid-landing inner oak rail bridge connecting Flight 1 top to Flight 2 start (strictly on mid-landing!)
        gv_edge = u_land1 - 0.05 if dir_u > 0 else u_land0 + 0.05
        B.box("IntStair", "HORT_Oak", gv_edge - 0.03, gv_edge + 0.03, vm - 0.15, vm + 0.15, zm + 0.92, zm + 0.98)
        for bv_m in (vm - 0.11, vm, vm + 0.11):
            B.cyl("IntStair", "HORT_WroughtIron", gv_edge, bv_m, zm + 0.014, zm + 0.92, 0.014, segs=10)

    # Code-compliant safety guardrail seated solidly ON the L2 & L3 floor slab edge (ZERO floating bar across arched window!)
    u_guard = u_in + 0.06 if dir_u > 0 else u_in - 0.06
    for zl in (Z_F2, Z_F3):
        B.box("IntStair", "HORT_Oak", u_guard - 0.035, u_guard + 0.035, v0 + 0.11, vm + 0.06, zl + 0.95, zl + 1.01)
        B.box("IntStair", "HORT_WroughtIron", u_guard - 0.024, u_guard + 0.024, v0 + 0.11, vm + 0.06, zl + 0.016, zl + 0.056)
        for k in range(14):
            bv = v0 + 0.14 + k * ((vm + 0.03 - (v0 + 0.14)) / 13.0)
            rad = 0.024 if k in (0, 13) else 0.012
            B.cyl("IntStair", "HORT_WroughtIron", u_guard, bv, zl + 0.056, zl + 0.946, rad, segs=10)


def add_ceiling_fixture(B, cu, cv, z_ceil, style="globe"):
    if style == "chandelier":
        B.cyl("IntLight", "HORT_Brass", cu, cv, z_ceil - 0.06, z_ceil - 0.02, 0.12, segs=14)
        B.cyl("IntLight", "HORT_Brass", cu, cv, z_ceil - 0.65, z_ceil - 0.06, 0.018, segs=8)
        for k in range(6):
            a0 = 2.0 * math.pi * k / 6.0
            a1 = 2.0 * math.pi * (k + 1) / 6.0
            r = 0.44
            B.rod("IntLight", "HORT_Brass", (cu + r * math.cos(a0), cv + r * math.sin(a0), z_ceil - 0.56),
                  (cu + r * math.cos(a1), cv + r * math.sin(a1), z_ceil - 0.56), 0.014, 0.014, segs=8)
            B.cyl("IntLight", "HORT_WarmGlow", cu + r * math.cos(a0), cv + r * math.sin(a0), z_ceil - 0.54, z_ceil - 0.40, 0.045, segs=10)
    elif style == "troffer":
        B.box("IntLight", "HORT_Stainless", cu - 0.62, cu + 0.62, cv - 0.22, cv + 0.22, z_ceil - 0.048, z_ceil - 0.018)
        B.box("IntLight", "HORT_CoolGlow", cu - 0.56, cu + 0.56, cv - 0.17, cv + 0.17, z_ceil - 0.072, z_ceil - 0.058)
    else:  # classic 1926 schoolhouse brass globe pendant!
        B.cyl("IntLight", "HORT_Brass", cu, cv, z_ceil - 0.055, z_ceil - 0.020, 0.09, segs=12)
        B.cyl("IntLight", "HORT_Brass", cu, cv, z_ceil - 0.36, z_ceil - 0.055, 0.014, segs=8)
        B.cyl("IntLight", "HORT_WarmGlow", cu, cv, z_ceil - 0.56, z_ceil - 0.36, 0.14, segs=14)


def add_chair(B, cu, cv, zf, yaw_deg=0.0, wood="HORT_Oak", pad="HORT_FabricGreen"):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            B.rod("IntFurn", wood, pt(lu * 1.04, lv * 1.04, 0.016), pt(lu, lv, 0.44), 0.016, 0.019, segs=8)
    # Seat cushion
    p = [pt(-0.21, -0.21, 0.44), pt(0.21, -0.21, 0.44), pt(0.21, 0.21, 0.44), pt(-0.21, 0.21, 0.44)]
    B.prism("IntFurn", wood, [(x, y) for x, y, _ in p], zf + 0.43, zf + 0.465)
    p2 = [pt(-0.18, -0.18, 0.47), pt(0.18, -0.18, 0.47), pt(0.18, 0.18, 0.47), pt(-0.18, 0.18, 0.47)]
    B.prism("IntFurn", pad, [(x, y) for x, y, _ in p2], zf + 0.476, zf + 0.512)
    # Slatted backrest on -lv side
    for lu in (-0.19, 0.19):
        B.rod("IntFurn", wood, pt(lu, -0.19, 0.46), pt(lu, -0.22, 0.86), 0.017, 0.016, segs=8)
    for lz in (0.62, 0.72, 0.82):
        B.rod("IntFurn", wood, pt(-0.19, -0.205, lz), pt(0.19, -0.205, lz), 0.014, 0.014, segs=8)


def add_potted_plant(B, cu, cv, zf, scale=1.0):
    """Lush multi-tiered organic botanical potted plant in smooth flared 24-segment terracotta pot w/ 12 gracefully curving fronds."""
    # Flared smooth terracotta pot body + rolled collar rim + soil disk (24 smooth segments!)
    B.rod("IntFurn", "HORT_TerracottaPot", (cu, cv, zf + 0.014), (cu, cv, zf + 0.36 * scale), 0.145 * scale, 0.205 * scale, segs=24)
    B.cyl("IntFurn", "HORT_TerracottaPot", cu, cv, zf + 0.362 * scale, zf + 0.44 * scale, 0.228 * scale, segs=24)
    B.cyl("IntFurn", "HORT_Soil", cu, cv, zf + 0.44 * scale - 0.022, zf + 0.44 * scale - 0.010, 0.195 * scale, segs=18)
    # 5 upright inner fronds + 7 gracefully arching outer fronds (3-segment organic curves!)
    for tier, n_f, r1, h1, r2, h2, r3, h3 in [
        (0, 5, 0.08, 0.68, 0.18, 0.92, 0.28, 0.84),
        (1, 7, 0.12, 0.60, 0.28, 0.78, 0.44, 0.58),
    ]:
        for k in range(n_f):
            ang = (2.0 * math.pi * k / n_f) + tier * 0.45 + 0.18
            ca, sa = math.cos(ang), math.sin(ang)
            p0 = (cu + ca * 0.04 * scale, cv + sa * 0.04 * scale, zf + 0.43 * scale)
            p1 = (cu + ca * r1 * scale, cv + sa * r1 * scale, zf + h1 * scale)
            p2 = (cu + ca * r2 * scale, cv + sa * r2 * scale, zf + h2 * scale)
            p3 = (cu + ca * r3 * scale, cv + sa * r3 * scale, zf + h3 * scale)
            B.rod("IntFurn", "HORT_Foliage", p0, p1, 0.012 * scale, 0.042 * scale, segs=8)
            B.rod("IntFurn", "HORT_Foliage", p1, p2, 0.042 * scale, 0.048 * scale, segs=8)
            B.rod("IntFurn", "HORT_Foliage", p2, p3, 0.048 * scale, 0.008 * scale, segs=8)


def add_curved_bankers_lamp(B, cu, cv, z_base, yaw_deg=0.0):
    """Authentic 1926 academic brass desk/library banker's lamp w/ smooth 12-segment arched emerald glass shade."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return uvz(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z_base + lz)
    B.cyl("IntFurn", "HORT_Brass", cu, cv, z_base + 0.008, z_base + 0.032, 0.078, segs=20)
    B.cyl("IntFurn", "HORT_Brass", cu, cv, z_base + 0.032, z_base + 0.050, 0.050, segs=18)
    B.cyl("IntFurn", "HORT_Brass", cu, cv, z_base + 0.050, z_base + 0.305, 0.012, segs=12)
    # Smooth semi-cylindrical arched emerald glass shade (axis along local U, length 0.26m, radius 0.068m!)
    n_arc = 12
    hl, rad = 0.13, 0.068
    z_ax = 0.295
    ring_l, ring_r = [], []
    for k in range(n_arc + 1):
        ang = math.pi * k / n_arc
        lv = rad * math.cos(ang)
        lz = z_ax + rad * math.sin(ang)
        ring_l.append(pt(-hl, lv, lz))
        ring_r.append(pt(hl, lv, lz))
    b_sh = B.get("IntFurn", "HORT_LampShadeGreen")
    b_sh.add_smooth_ring_strip(ring_l, ring_r, closed=False, smooth=True)
    # Close flat semicircular shade end-caps
    b_sh.add_poly(list(reversed(ring_l)), smooth=False)
    b_sh.add_poly(ring_r, smooth=False)


def add_lab_flask(B, cu, cv, z_base, scale=1.0):
    """Smooth translucent glass Erlenmeyer flask & collar rim for plant-science lab benches."""
    # Conical glass body + cylindrical neck + flared lip (20 smooth segments!)
    B.rod("IntGlass", "HORT_Glass", (cu, cv, z_base + 0.008), (cu, cv, z_base + 0.14 * scale), 0.068 * scale, 0.022 * scale, segs=20)
    B.cyl("IntGlass", "HORT_Glass", cu, cv, z_base + 0.142 * scale, z_base + 0.22 * scale, 0.022 * scale, segs=18)
    B.cyl("IntGlass", "HORT_Glass", cu, cv, z_base + 0.222 * scale, z_base + 0.236 * scale, 0.028 * scale, segs=18)
    # Subtle botanical culture liquid disk at bottom of flask
    B.rod("IntFurn", "HORT_Foliage", (cu, cv, z_base + 0.016), (cu, cv, z_base + 0.058 * scale), 0.056 * scale, 0.044 * scale, segs=18)


def add_herbarium_cabinet_bank(B, cu, v0, v1, zf, height=2.22):
    """Double-sided articulated historic Purdue Herbarium specimen cabinet bank (West & East paneled doors, chrome latches, brass label frames & archival boxes!)."""
    # Central dark-steel spine + plinth base + overhanging crown cap
    B.box("IntFurn", "HORT_DarkWood", cu - 0.44, cu + 0.44, v0 + 0.02, v1 - 0.02, zf + 0.016, zf + 0.10)
    B.box("IntFurn", "HORT_HerbariumSteel", cu - 0.42, cu + 0.42, v0, v1, zf + 0.108, zf + height)
    B.box("IntFurn", "HORT_Walnut", cu - 0.46, cu + 0.46, v0 - 0.03, v1 + 0.03, zf + height + 0.008, zf + height + 0.065)
    # 4 articulated specimen bays along V x 2 stacked tiers high on BOTH West (-U) and East (+U) faces!
    n_bays = 4
    bay_len = (v1 - v0 - 0.16) / n_bays
    for kb in range(n_bays):
        va = v0 + 0.08 + kb * bay_len + 0.025
        vb = v0 + 0.08 + (kb + 1) * bay_len - 0.025
        vm_b = 0.5 * (va + vb)
        for z_lo, z_hi in ((0.15, 1.12), (1.18, height - 0.05)):
            for sgn in (-1, 1):
                da = cu - 0.448 if sgn < 0 else cu + 0.428
                db = cu - 0.428 if sgn < 0 else cu + 0.448
                # Left & right paired cabinet doors per specimen bay
                B.box("IntFurn", "HORT_Walnut", da, db, va, vm_b - 0.012, zf + z_lo, zf + z_hi)
                B.box("IntFurn", "HORT_Walnut", da, db, vm_b + 0.012, vb, zf + z_lo, zf + z_hi)
                # Brushed stainless vertical latch handle & brass taxonomy card frame!
                hu = da - 0.016 if sgn < 0 else db + 0.016
                B.rod("IntFurn", "HORT_Stainless", (hu, vm_b - 0.04, zf + z_lo + 0.34), (hu, vm_b - 0.04, zf + z_lo + 0.62), 0.009, 0.009, segs=8)
                B.rod("IntFurn", "HORT_Stainless", (hu, vm_b + 0.04, zf + z_lo + 0.34), (hu, vm_b + 0.04, zf + z_lo + 0.62), 0.009, 0.009, segs=8)
                la0, la1 = (da - 0.014, da - 0.006) if sgn < 0 else (db + 0.006, db + 0.014)
                B.box("IntFurn", "HORT_Brass", la0, la1, vm_b - 0.16, vm_b - 0.04, zf + z_hi - 0.22, zf + z_hi - 0.12)
                B.box("IntFurn", "HORT_Brass", la0, la1, vm_b + 0.04, vm_b + 0.16, zf + z_hi - 0.22, zf + z_hi - 0.12)
        # Archival linen herbarium specimen boxes stacked neatly atop cabinet bank!
        B.box("IntFurn", "HORT_BookTan", cu - 0.34, cu + 0.34, va + 0.06, vb - 0.06, zf + height + 0.074, zf + height + 0.30)


def add_bookcase(B, cu, cv, zf, length=2.40, height=2.15, yaw_deg=0.0, wood="HORT_Walnut"):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def box_rot(lu0, lu1, lv0, lv1, lz0, lz1, mt):
        pts = [(cu + ca * x - sa * y, cv + sa * x + ca * y) for x, y in ((lu0, lv0), (lu1, lv0), (lu1, lv1), (lu0, lv1))]
        B.prism("IntFurn", mt, pts, zf + lz0, zf + lz1)
    hl = 0.5 * length
    # Solid back panel + side stiles + top crown + 5 shelves + slender varied archival academic volumes!
    box_rot(-hl, hl, -0.18, -0.14, 0.016, height, wood)
    box_rot(-hl, -hl + 0.04, -0.135, 0.18, 0.016, height, wood)
    box_rot(hl - 0.04, hl, -0.135, 0.18, 0.016, height, wood)
    box_rot(-hl - 0.02, hl + 0.02, -0.18, 0.20, height + 0.008, height + 0.055, wood)
    b_mats = ("HORT_BookBlue", "HORT_BookBurgundy", "HORT_BookOlive", "HORT_BookTan")
    for idx_s, sz in enumerate((0.06, 0.46, 0.86, 1.26, 1.66)):
        box_rot(-hl + 0.045, hl - 0.045, -0.132, 0.17, sz, sz + 0.032, wood)
        # Slender varied archival book spines (0.040-0.058 m wide) with natural height & depth variation!
        cur_x = -hl + 0.075
        kb = 0
        while cur_x < hl - 0.12:
            if (kb + idx_s * 5) % 11 == 9:
                cur_x += 0.065  # occasional natural shelf gap
                kb += 1
                continue
            bw = 0.036 + 0.022 * ((kb * 7 + idx_s * 3) % 4) / 3.0
            if cur_x + bw > hl - 0.075:
                break
            bh = 0.22 + 0.10 * ((kb * 5 + idx_s * 3) % 5) / 4.0
            bd = 0.085 + 0.045 * ((kb * 3 + idx_s) % 3) / 2.0
            box_rot(cur_x + 0.004, cur_x + bw - 0.004, -0.11, -0.11 + bd + 0.10, sz + 0.038, sz + 0.038 + bh, b_mats[(kb * 3 + idx_s) % 4])
            cur_x += bw
            kb += 1


def add_office_desk(B, cu, cv, zf, yaw_deg=0.0):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def box_rot(lu0, lu1, lv0, lv1, lz0, lz1, mt):
        pts = [(cu + ca * x - sa * y, cv + sa * x + ca * y) for x, y in ((lu0, lv0), (lu1, lv0), (lu1, lv1), (lu0, lv1))]
        B.prism("IntFurn", mt, pts, zf + lz0, zf + lz1)
    box_rot(-0.78, 0.78, -0.38, 0.38, 0.72, 0.76, "HORT_Oak")
    box_rot(-0.74, -0.32, -0.34, 0.34, 0.016, 0.712, "HORT_Oak")
    box_rot(0.68, 0.74, -0.34, 0.34, 0.016, 0.712, "HORT_Oak")
    box_rot(-0.31, 0.67, 0.28, 0.34, 0.16, 0.712, "HORT_Oak")
    # Monitor + keyboard + smooth arched emerald banker's lamp (screen strictly 10mm proud of bezel!)
    box_rot(-0.28, 0.28, 0.08, 0.12, 0.84, 1.18, "HORT_Charcoal")
    box_rot(-0.25, 0.25, 0.060, 0.069, 0.87, 1.15, "HORT_MonitorScreen")
    box_rot(-0.04, 0.04, 0.08, 0.14, 0.768, 0.835, "HORT_Charcoal")
    box_rot(-0.22, 0.22, -0.16, -0.02, 0.768, 0.786, "HORT_Charcoal")
    lx, ly = cu + ca * 0.54 - sa * 0.16, cv + sa * 0.54 + ca * 0.16
    add_curved_bankers_lamp(B, lx, ly, zf + 0.76, yaw_deg=yaw_deg)
    # Desk chair
    add_chair(B, cu + sa * 0.62, cv - ca * 0.62, zf, yaw_deg=yaw_deg)


def add_drafting_table(B, cu, cv, zf, yaw_deg=0.0):
    """Authentic Landscape Architecture tilted oak drafting table w/ parallel rule, drawing sheet & green banker's lamp!"""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    # Sturdy A-frame oak drafting legs
    for lu in (-0.64, 0.64):
        B.rod("IntFurn", "HORT_Walnut", pt(lu, -0.36, 0.016), pt(lu, -0.32, 0.78), 0.028, 0.028, segs=8)
        B.rod("IntFurn", "HORT_Walnut", pt(lu, 0.36, 0.016), pt(lu, 0.32, 0.94), 0.028, 0.028, segs=8)
        B.rod("IntFurn", "HORT_Walnut", pt(lu, -0.34, 0.22), pt(lu, 0.34, 0.22), 0.020, 0.020, segs=8)
    B.rod("IntFurn", "HORT_Walnut", pt(-0.64, 0.0, 0.22), pt(0.64, 0.0, 0.22), 0.022, 0.022, segs=8)
    # Tilted drawing board (slopes up +14 deg toward +lv!)
    B.sloped_poly("IntFurn", "HORT_Oak", [
        pt(-0.78, -0.44, 0.78), pt(0.78, -0.44, 0.78), pt(0.78, 0.44, 0.98), pt(-0.78, 0.44, 0.98)
    ], thick=0.042)
    # White architectural vellum sheet + stainless parallel straightedge (strictly >=10mm clear of sloped oak board!)
    B.sloped_poly("IntFurn", "HORT_Paper", [
        pt(-0.58, -0.30, 0.842), pt(0.58, -0.30, 0.842), pt(0.58, 0.30, 0.978), pt(-0.58, 0.30, 0.978)
    ], thick=0.008)
    B.rod("IntFurn", "HORT_Stainless", pt(-0.72, -0.08, 0.88), pt(0.72, -0.08, 0.88), 0.014, 0.014, segs=6)
    # Smooth 24-segment drafting stool w/ chrome footrest ring
    sx, sy = cu + sa * 0.62, cv - ca * 0.62
    B.cyl("IntFurn", "HORT_Charcoal", sx, sy, zf + 0.016, zf + 0.60, 0.024, segs=16)
    B.cyl("IntFurn", "HORT_Charcoal", sx, sy, zf + 0.016, zf + 0.048, 0.22, segs=24)
    B.cyl("IntFurn", "HORT_Stainless", sx, sy, zf + 0.22, zf + 0.236, 0.17, segs=24)
    B.cyl("IntFurn", "HORT_Oak", sx, sy, zf + 0.608, zf + 0.652, 0.175, segs=24)


def add_lab_bench(B, cu, cv, zf, length=4.60, width=1.40, with_sink=True):
    """Chemical-resistant black epoxy plant-science island lab bench w/ oak base cabinets, brass gas turrets, recessed stainless sink & microscopes!"""
    hl, hw = 0.5 * length, 0.5 * width
    # Recessed dark-wood toe kick + oak cabinet base w/ panelized doors & stainless pulls!
    B.box("IntFurn", "HORT_DarkWood", cu - hl + 0.05, cu + hl - 0.05, cv - hw + 0.06, cv + hw - 0.06, zf + 0.014, zf + 0.11)
    B.box("IntFurn", "HORT_Oak", cu - hl + 0.02, cu + hl - 0.02, cv - hw + 0.03, cv + hw - 0.03, zf + 0.118, zf + 0.86)
    n_doors = max(4, int(length / 0.72))
    dw_c = (length - 0.16) / n_doors
    for kd in range(n_doors):
        da = cu - hl + 0.08 + kd * dw_c + 0.015
        db = cu - hl + 0.08 + (kd + 1) * dw_c - 0.015
        for sgn_f in (-1, 1):
            yf0, yf1 = (cv - hw + 0.008, cv - hw + 0.020) if sgn_f < 0 else (cv + hw - 0.020, cv + hw - 0.008)
            B.box("IntFurn", "HORT_Walnut", da, db, yf0, yf1, zf + 0.15, zf + 0.66)
            B.box("IntFurn", "HORT_Oak", da, db, yf0, yf1, zf + 0.69, zf + 0.83)
            yp = cv - hw - 0.004 if sgn_f < 0 else cv + hw + 0.004
            B.rod("IntFurn", "HORT_Stainless", (0.5 * (da + db) - 0.06, yp, zf + 0.76), (0.5 * (da + db) + 0.06, yp, zf + 0.76), 0.008, 0.008, segs=6)
    # Punched black chemical-resistant epoxy countertop (punched around recessed stainless sink on east end!)
    if with_sink:
        su0, su1 = cu + hl - 0.82, cu + hl - 0.22
        sv0, sv1 = cv - 0.26, cv + 0.26
        B.box("IntFurn", "HORT_LabBlack", cu - hl, su0 - 0.01, cv - hw, cv + hw, zf + 0.868, zf + 0.92)
        B.box("IntFurn", "HORT_LabBlack", su1 + 0.01, cu + hl, cv - hw, cv + hw, zf + 0.868, zf + 0.92)
        B.box("IntFurn", "HORT_LabBlack", su0, su1, cv - hw, sv0 - 0.01, zf + 0.868, zf + 0.92)
        B.box("IntFurn", "HORT_LabBlack", su0, su1, sv1 + 0.01, cv + hw, zf + 0.868, zf + 0.92)
        # True 3D recessed stainless sink basin + curved gooseneck faucet!
        B.box("IntFurn", "HORT_Stainless", su0 + 0.01, su1 - 0.01, sv0 + 0.01, sv1 - 0.01, zf + 0.72, zf + 0.74)
        B.box("IntFurn", "HORT_Stainless", su0 + 0.01, su0 + 0.03, sv0 + 0.01, sv1 - 0.01, zf + 0.746, zf + 0.91)
        B.box("IntFurn", "HORT_Stainless", su1 - 0.03, su1 - 0.01, sv0 + 0.01, sv1 - 0.01, zf + 0.746, zf + 0.91)
        B.box("IntFurn", "HORT_Stainless", su0 + 0.035, su1 - 0.035, sv0 + 0.01, sv0 + 0.03, zf + 0.746, zf + 0.91)
        B.box("IntFurn", "HORT_Stainless", su0 + 0.035, su1 - 0.035, sv1 - 0.03, sv1 - 0.01, zf + 0.746, zf + 0.91)
        B.cyl("IntFurn", "HORT_Stainless", su0 - 0.08, cv, zf + 0.928, zf + 1.24, 0.014, segs=10)
        B.rod("IntFurn", "HORT_Stainless", (su0 - 0.08, cv, zf + 1.24), (su0 + 0.14, cv, zf + 1.18), 0.011, 0.010, segs=8)
    else:
        B.box("IntFurn", "HORT_LabBlack", cu - hl, cu + hl, cv - hw, cv + hw, zf + 0.868, zf + 0.92)
    # Central oak reagent shelf riser + brass gas turrets + 2 compound microscopes + potted lab specimens!
    B.box("IntFurn", "HORT_Oak", cu - hl + 0.20, cu + hl - 1.05, cv - 0.14, cv + 0.14, zf + 1.26, zf + 1.30)
    for pu in (cu - hl + 0.35, cu, cu + hl - 1.20):
        B.cyl("IntFurn", "HORT_Charcoal", pu, cv, zf + 0.928, zf + 1.255, 0.022, segs=8)
        B.cyl("IntFurn", "HORT_Brass", pu + 0.25, cv, zf + 0.928, zf + 1.04, 0.016, segs=8)
    # Compound laboratory microscopes
    for mu in (cu - hl + 0.95, cu + 0.35):
        B.box("IntFurn", "HORT_Charcoal", mu - 0.10, mu + 0.10, cv - 0.44, cv - 0.26, zf + 0.928, zf + 0.96)
        B.rod("IntFurn", "HORT_Porcelain", (mu, cv - 0.30, zf + 0.96), (mu, cv - 0.36, zf + 1.24), 0.022, 0.020, segs=8)
        B.rod("IntFurn", "HORT_Charcoal", (mu, cv - 0.36, zf + 1.24), (mu, cv - 0.46, zf + 1.32), 0.015, 0.014, segs=8)
    # Miniature organic botanical test specimen + smooth translucent glass Erlenmeyer flasks on lab bench!
    add_potted_plant(B, cu - hl + 1.65, cv + 0.36, zf + 0.92, scale=0.38)
    add_lab_flask(B, cu - 0.32, cv + 0.34, zf + 0.92, scale=1.00)
    add_lab_flask(B, cu - 0.12, cv + 0.42, zf + 0.92, scale=0.72)
    # Smooth 24-segment lab stools flanking both sides
    for su in (cu - 1.45, cu - 0.35, cu + 0.75):
        for sgn in (-1, 1):
            sv = cv + sgn * (hw + 0.36)
            B.cyl("IntFurn", "HORT_Charcoal", su, sv, zf + 0.014, zf + 0.58, 0.022, segs=16)
            B.cyl("IntFurn", "HORT_Charcoal", su, sv, zf + 0.014, zf + 0.044, 0.19, segs=24)
            B.cyl("IntFurn", "HORT_Stainless", su, sv, zf + 0.21, zf + 0.226, 0.15, segs=24)
            B.cyl("IntFurn", "HORT_Oak", su, sv, zf + 0.588, zf + 0.628, 0.165, segs=24)


def add_restroom_suite(B, u0, u1, v0, v1, zf, zc, ext_walls=(), door_gap=None, stall_u0=None):
    """Tiled ADA Restroom w/ 4-wall subway wainscot (strictly below exterior sills), grounded floor-pilaster stalls, 3D porcelain sinks, dispensers & waste bin!"""
    # Floor ceramic tile overlay (strictly >=8mm above structural slab!)
    B.box("IntFloor", "HORT_RestroomTile", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf + 0.008, zf + 0.016)
    # Continuous white subway-tile wainscot wrapping ALL 4 walls (split cleanly around doorway & strictly below exterior sills!)
    zt_lo = zf + 0.024
    zt_int = zf + 1.48
    zt_ext = zf + 0.88
    # North wall (v1)
    B.box("IntTrim", "HORT_SubwayTile", u0 + 0.036, u1 - 0.036, v1 - 0.030, v1 - 0.008, zt_lo, zt_ext if "north" in ext_walls else zt_int)
    # South wall (v0)
    B.box("IntTrim", "HORT_SubwayTile", u0 + 0.036, u1 - 0.036, v0 + 0.008, v0 + 0.030, zt_lo, zt_ext if "south" in ext_walls else zt_int)
    # West wall (u0)
    B.box("IntTrim", "HORT_SubwayTile", u0 + 0.008, u0 + 0.030, v0 + 0.036, v1 - 0.036, zt_lo, zt_ext if "west" in ext_walls else zt_int)
    # East wall (u1) — split around door_gap if doorway is on East wall!
    zt_e = zt_ext if "east" in ext_walls else zt_int
    if door_gap and door_gap[0] == "east":
        _, dg0, dg1 = door_gap
        if dg0 > v0 + 0.10:
            B.box("IntTrim", "HORT_SubwayTile", u1 - 0.030, u1 - 0.008, v0 + 0.036, dg0, zt_lo, zt_e)
        if v1 - 0.10 > dg1:
            B.box("IntTrim", "HORT_SubwayTile", u1 - 0.030, u1 - 0.008, dg1, v1 - 0.036, zt_lo, zt_e)
    else:
        B.box("IntTrim", "HORT_SubwayTile", u1 - 0.030, u1 - 0.008, v0 + 0.036, v1 - 0.036, zt_lo, zt_e)

    # Double oak & granite vanity along North wall (strictly clear of West window & East door!)
    st_u0 = stall_u0 if stall_u0 is not None else (u0 + 0.45)
    vu0, vu1 = st_u0, st_u0 + 2.60
    vv0, vv1 = v1 - 0.64, v1 - 0.042
    B.box("IntFurn", "HORT_DarkWood", vu0 + 0.04, vu1 - 0.04, vv0 + 0.08, vv1, zf + 0.022, zf + 0.12)
    B.box("IntFurn", "HORT_Oak", vu0, vu1, vv0, vv1, zf + 0.128, zf + 0.68)
    B.box("IntFurn", "HORT_Oak", vu0, vu0 + 0.04, vv0, vv1, zf + 0.688, zf + 0.84)
    B.box("IntFurn", "HORT_Oak", vu1 - 0.04, vu1, vv0, vv1, zf + 0.688, zf + 0.84)
    B.box("IntFurn", "HORT_Oak", vu0 + 0.045, vu1 - 0.045, vv0, vv0 + 0.04, zf + 0.688, zf + 0.84)
    # Articulated paneled oak vanity doors + stainless pulls!
    for kv in range(4):
        va = vu0 + 0.06 + kv * ((vu1 - vu0 - 0.12) / 4.0) + 0.012
        vb = vu0 + 0.06 + (kv + 1) * ((vu1 - vu0 - 0.12) / 4.0) - 0.012
        B.box("IntFurn", "HORT_Walnut", va, vb, vv0 - 0.022, vv0 - 0.010, zf + 0.16, zf + 0.66)
        pu_v = vb - 0.05 if kv % 2 == 0 else va + 0.05
        B.rod("IntFurn", "HORT_Stainless", (pu_v, vv0 - 0.036, zf + 0.50), (pu_v, vv0 - 0.036, zf + 0.62), 0.008, 0.008, segs=8)
    # Punched granite vanity top around 2 recessed porcelain basins + chrome soap dispensers!
    s1_c, s2_c = vu0 + 0.68, vu1 - 0.68
    B.box("IntFurn", "HORT_Granite", vu0 - 0.02, s1_c - 0.25, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    B.box("IntFurn", "HORT_Granite", s1_c + 0.25, s2_c - 0.25, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    B.box("IntFurn", "HORT_Granite", s2_c + 0.25, vu1 + 0.02, vv0 - 0.02, vv1, zf + 0.848, zf + 0.89)
    for sc_u in (s1_c, s2_c):
        B.box("IntFurn", "HORT_Granite", sc_u - 0.24, sc_u + 0.24, vv0 - 0.02, vv0 + 0.10, zf + 0.848, zf + 0.89)
        B.box("IntFurn", "HORT_Granite", sc_u - 0.24, sc_u + 0.24, vv1 - 0.14, vv1, zf + 0.848, zf + 0.89)
        B.box("IntFurn", "HORT_Porcelain", sc_u - 0.22, sc_u + 0.22, vv0 + 0.11, vv1 - 0.15, zf + 0.70, zf + 0.72)
        B.box("IntFurn", "HORT_Porcelain", sc_u - 0.22, sc_u - 0.19, vv0 + 0.11, vv1 - 0.15, zf + 0.726, zf + 0.88)
        B.box("IntFurn", "HORT_Porcelain", sc_u + 0.19, sc_u + 0.22, vv0 + 0.11, vv1 - 0.15, zf + 0.726, zf + 0.88)
        B.cyl("IntFurn", "HORT_Stainless", sc_u, vv1 - 0.08, zf + 0.898, zf + 1.12, 0.014, segs=12)
        B.rod("IntFurn", "HORT_Stainless", (sc_u, vv1 - 0.08, zf + 1.12), (sc_u, vv1 - 0.22, zf + 1.06), 0.010, 0.009, segs=10)
        # Countertop chrome soap pump
        B.cyl("IntFurn", "HORT_Stainless", sc_u + 0.28, vv1 - 0.09, zf + 0.898, zf + 0.99, 0.018, segs=12)
    # Framed glossy mirror above vanity (strictly 11mm proud of stainless backing!)
    B.box("IntFurn", "HORT_Stainless", vu0 + 0.08, vu1 - 0.08, v1 - 0.068, v1 - 0.044, zf + 1.18, zf + 2.18)
    B.box("IntFurn", "HORT_Mirror", vu0 + 0.12, vu1 - 0.12, v1 - 0.086, v1 - 0.079, zf + 1.22, zf + 2.14)
    # Wall-mounted stainless paper-towel dispenser & floor-mounted stainless waste bin right beside vanity!
    B.box("IntFurn", "HORT_Stainless", vu1 + 0.24, vu1 + 0.56, v1 - 0.18, v1 - 0.042, zf + 1.26, zf + 1.70)
    B.box("IntFurn", "HORT_Stainless", vu1 + 0.22, vu1 + 0.58, v1 - 0.36, v1 - 0.06, zf + 0.022, zf + 0.68)
    B.box("IntFurn", "HORT_Charcoal", vu1 + 0.26, vu1 + 0.54, v1 - 0.32, v1 - 0.10, zf + 0.688, zf + 0.71)

    # 2 Grounded Commercial Toilet Stalls along South interior wall (3 full-height floor-anchored pilasters + headrail + latches!)
    pil_us = (st_u0, st_u0 + 1.24, st_u0 + 2.48)
    for pu_p in pil_us:
        # Full-height floor-mounted vertical pilaster anchored solidly to ceramic floor tile (zf+0.022 .. zf+2.02) + stainless shoe!
        B.box("IntFurn", "HORT_Stainless", pu_p - 0.078, pu_p + 0.078, v0 + 1.43, v0 + 1.50, zf + 0.022, zf + 0.12)
        B.box("IntFurn", "HORT_StallSlate", pu_p - 0.072, pu_p + 0.072, v0 + 1.436, v0 + 1.494, zf + 0.128, zf + 2.02)
        # Side divider panel spanning from South tile wall to pilaster (strictly >=8mm clear!)
        B.box("IntFurn", "HORT_StallSlate", pu_p - 0.018, pu_p + 0.018, v0 + 0.044, v0 + 1.424, zf + 0.28, zf + 1.96)
    # Continuous brushed-stainless headrail capping all 3 grounded pilasters!
    B.box("IntFurn", "HORT_Stainless", pil_us[0] - 0.08, pil_us[-1] + 0.08, v0 + 1.432, v0 + 1.498, zf + 2.028, zf + 2.075)
    # 2 articulated stall doors inset between pilasters w/ chrome slide latches + smooth 20-seg porcelain toilets!
    for idx_t in range(2):
        tu0 = pil_us[idx_t] + 0.086
        tu1 = pil_us[idx_t + 1] - 0.086
        B.box("IntFurn", "HORT_StallSlate", tu0, tu1, v0 + 1.448, v0 + 1.482, zf + 0.28, zf + 1.96)
        B.box("IntFurn", "HORT_Stainless", tu1 - 0.10, tu1 - 0.02, v0 + 1.490, v0 + 1.512, zf + 1.06, zf + 1.14)
        # Smooth porcelain toilet tank + base + bowl + stainless wall dispenser
        tc_u = 0.5 * (tu0 + tu1)
        B.box("IntFurn", "HORT_Porcelain", tc_u - 0.20, tc_u + 0.20, v0 + 0.056, v0 + 0.25, zf + 0.42, zf + 0.84)
        B.cyl("IntFurn", "HORT_Porcelain", tc_u, v0 + 0.44, zf + 0.022, zf + 0.42, 0.185, segs=20)
        B.cyl("IntFurn", "HORT_Porcelain", tc_u, v0 + 0.44, zf + 0.428, zf + 0.452, 0.195, segs=20)
        B.cyl("IntFurn", "HORT_Stainless", pil_us[idx_t] + 0.06, v0 + 0.65, zf + 0.68, zf + 0.82, 0.065, segs=16)
    add_ceiling_fixture(B, 0.5 * (u0 + u1), 0.5 * (v0 + v1), zc, style="troffer")


# ---------------------------------------------------------------------------
# Build Complete 3-Story Walkable Interior (L1, L2, L3)
# ---------------------------------------------------------------------------
def build_interior(B):
    # =========================================================================
    # 0. STRUCTURAL FLOOR SLABS & CEILINGS (Exact U-shaped interior footprint, punched cleanly for West & East Stairwells!)
    # =========================================================================
    # West Stairwell cutout: U = -31.34 .. -25.75, V = +0.42 .. +5.18
    # East Stairwell cutout: U = +25.75 .. +31.42, V = +2.82 .. +7.58
    def emit_floor_and_ceil(zf, zc, is_l1=False):
        # Level floor slab thickness 0.14 m (strictly >=10mm gap between differing floor-material zones!)
        fb = 0.000 if is_l1 else zf - 0.15
        g = 0.006
        # West Wing South (V = -20.66 .. +0.42)
        B.box("IntFloor", "HORT_LabEpoxy" if is_l1 else "HORT_MapleFloor", U_W + WALL_T, U_CW - WALL_T - g, V_WS + WALL_T, 0.42 - g, fb, zf)
        # West Wing Corridor East of West Stairwell (U = -25.75 .. -13.88 - WALL_T, V = +0.42 .. +5.18)
        B.box("IntFloor", "HORT_Terrazzo", -25.75, U_CW - WALL_T - g, 0.42 + g, 5.18 - g, fb, zf)
        # West Stairwell bottom landing floor (L1 only!)
        if is_l1:
            B.box("IntFloor", "HORT_Terrazzo", U_W + WALL_T, -25.75 - g, 0.42 + g, 5.18 - g, fb, zf)
        # West Wing North (V = +5.18 .. +19.62)
        B.box("IntFloor", "HORT_MapleFloor", U_W + WALL_T, U_CW - WALL_T - g, 5.18 + g, V_WN - WALL_T, fb, zf)
        # NW Shoulder Strip (U = -14.30 .. -10.57 - WALL_T, V = +3.47 .. +19.62)
        B.box("IntFloor", "HORT_Terrazzo", U_CW - WALL_T + g, U_NW - WALL_T - g, V_CS + WALL_T, V_WN - WALL_T, fb, zf)
        # Central Main Bar (U = -10.57 - WALL_T .. +10.88 + WALL_T, V = +3.47 .. +18.24)
        B.box("IntFloor", "HORT_Terrazzo" if is_l1 else "HORT_MapleFloor", U_NW - WALL_T + g, U_NE + WALL_T - g, V_CS + WALL_T, V_NM - WALL_T, fb, zf)
        # NE Transition Strip (strictly >=10mm clear of East Wing slab at U_CE + WALL_T!)
        B.box("IntFloor", "HORT_Terrazzo", U_NE + WALL_T + g, U_CE + WALL_T - g, V_CN + WALL_T, V_EN - WALL_T, fb, zf)
        # East Wing South (V = -8.83 .. +2.82)
        B.box("IntFloor", "HORT_LabEpoxy" if (is_l1 or zf == Z_F3) else "HORT_MapleFloor", U_CE + WALL_T + g, U_E - WALL_T, V_ES + WALL_T, 2.82 - g, fb, zf)
        # East Wing Corridor West of East Stairwell (U = +14.18 .. +25.75, V = +2.82 .. +7.58)
        B.box("IntFloor", "HORT_Terrazzo", U_CE + WALL_T + g, 25.75 - g, 2.82 + g, 7.58 - g, fb, zf)
        if is_l1:
            B.box("IntFloor", "HORT_Terrazzo", 25.75 + g, U_E - WALL_T, 2.82 + g, 7.58 - g, fb, zf)
        # East Wing North (V = +7.58 .. +19.18)
        B.box("IntFloor", "HORT_LabEpoxy" if (is_l1 or zf == Z_F3) else "HORT_MapleFloor", U_CE + WALL_T + g, U_E - WALL_T, 7.58 + g, V_EN - WALL_T, fb, zf)

        # Ceiling planes (L3 seals AIRTIGHT right over BOTH stairwells -> ZERO roof voids!)
        is_l3 = (zf == Z_F3)
        B.box("IntCeil", "HORT_CeilingWhite", U_W + WALL_T, U_CW - WALL_T, V_WS + WALL_T, 0.42, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", -25.75 if not is_l3 else U_W + WALL_T, U_CW - WALL_T, 0.42, 5.18, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_W + WALL_T, U_CW - WALL_T, 5.18, V_WN - WALL_T, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_CW - WALL_T, U_NW - WALL_T, V_CS + WALL_T, V_WN - WALL_T, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_NW - WALL_T, U_NE + WALL_T, V_CS + WALL_T, V_NM - WALL_T, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_NE + WALL_T, U_CE + WALL_T, V_CN + WALL_T, V_EN - WALL_T, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_CE + WALL_T, U_E - WALL_T, V_ES + WALL_T, 2.82, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_CE + WALL_T, 25.75 if not is_l3 else U_E - WALL_T, 2.82, 7.58, zc, zc + 0.04)
        B.box("IntCeil", "HORT_CeilingWhite", U_CE + WALL_T, U_E - WALL_T, 7.58, V_EN - WALL_T, zc, zc + 0.04)

    emit_floor_and_ceil(Z_F1, Z_C1, is_l1=True)
    emit_floor_and_ceil(Z_F2, Z_C2, is_l1=False)
    emit_floor_and_ceil(Z_F3, Z_C3, is_l1=False)

    # =========================================================================
    # 1. MONUMENTAL WEST & EAST ARCHED-WINDOW SWITCHBACK STAIRWELLS (L1 -> L2 -> L3!)
    # =========================================================================
    add_switchback_stairwell(B, U_W + WALL_T, -25.75, 0.42, 5.18, +1, FLOOR_ZS)
    add_switchback_stairwell(B, U_E - WALL_T, 25.75, 2.82, 7.58, -1, FLOOR_ZS)
    # Stairwell enclosing partitions (East stairwell walls + continuous stairwell floor-band plaster liners; West 0.42/5.18 built unbroken per floor!)
    for zf, zc in ((Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3)):
        add_int_wall_v(B, 2.82, 25.60, U_E - WALL_T - 0.008, zf, zc)
        add_int_wall_v(B, 7.58, 25.60, U_E - WALL_T - 0.008, zf, zc)
        # Seal inner West-Courtyard corner U=-14.30, V=3.05..5.18 so zero exterior brick peeks into West Wing corridor!
        B.box("IntWall", "HORT_Plaster", U_CW - WALL_T - 0.02, U_CW - EXT_T - PL_GAP, V_CS + 0.02, 5.10, zf + 0.012, zc - 0.008)
    # Continuous white-plaster stairwell band sealing floor-slab gaps Z=3.84..4.07 & 7.64..7.87 inside BOTH stairwells (clear of arched window!)
    for z_gap0, z_gap1 in ((Z_C1 - 0.006, Z_F2 + 0.008), (Z_C2 - 0.006, Z_F3 + 0.008)):
        # West stairwell exterior wall (V = 0.50 .. 5.10; clear of arched window V = 1.55..4.05 at Z=7.64..7.87!)
        if z_gap0 < 6.0:
            B.box("IntWall", "HORT_Plaster", U_W + EXT_T + PL_GAP, U_W + WALL_T, 0.50, 5.10, z_gap0, z_gap1)
            B.box("IntWall", "HORT_Plaster", U_E - WALL_T, U_E - EXT_T - PL_GAP, 2.90, 7.50, z_gap0, z_gap1)
        else:
            B.box("IntWall", "HORT_Plaster", U_W + EXT_T + PL_GAP, U_W + WALL_T, 0.50, 1.568, z_gap0, z_gap1)
            B.box("IntWall", "HORT_Plaster", U_W + EXT_T + PL_GAP, U_W + WALL_T, 4.032, 5.10, z_gap0, z_gap1)
            B.box("IntWall", "HORT_Plaster", U_E - WALL_T, U_E - EXT_T - PL_GAP, 2.90, 3.968, z_gap0, z_gap1)
            B.box("IntWall", "HORT_Plaster", U_E - WALL_T, U_E - EXT_T - PL_GAP, 6.432, 7.50, z_gap0, z_gap1)
    add_ceiling_fixture(B, -28.40, 2.80, Z_C3, style="globe")
    add_ceiling_fixture(B, 28.40, 5.20, Z_C3, style="globe")

    # =========================================================================
    # 2. LEVEL 1 (Z = 0.20 .. 3.85 m): LOBBY, HORT 117 LECTURE HALL, PLANT SCIENCE LAB, CONSERVATORY & RESTROOMS
    # =========================================================================
    # Central Bar axial partitions separating North Entry Lobby / Central Hall / South Conservatory (flush to outer plaster, ZERO vertical seam slits!)
    add_int_wall_u(B, -10.40, 3.478, 18.232, Z_F1, Z_C1, doors=[(9.20, 11.40, 2.55)])  # Wide arched corridor portal to West Wing!
    add_int_wall_u(B, 10.70, 3.478, 18.232, Z_F1, Z_C1, doors=[(9.20, 11.40, 2.55)])   # Wide portal to East Wing!
    add_int_wall_v(B, 8.90, -10.31, 10.61, Z_F1, Z_C1, doors=[(-2.90, -0.10, 2.65)])   # Wide Lobby -> South Conservatory opening!

    # --- 2a. GRAND NORTH ENTRY LOBBY & HISTORIC 1926 CENTENNIAL EXHIBIT HALL ---
    # Oak wainscot trim along North Entry Lobby interior walls
    B.box("IntTrim", "HORT_Oak", -10.30, -10.27, 11.50, 18.15, Z_F1 + 0.018, Z_F1 + 1.15)
    B.box("IntTrim", "HORT_Oak", 10.57, 10.60, 11.50, 18.15, Z_F1 + 0.018, Z_F1 + 1.15)
    # Framed Purdue HORT Directory Plaque on East Lobby wall (facing West toward main entry!)
    B.box("IntFurn", "HORT_Walnut", 10.52, 10.56, 13.80, 15.80, Z_F1 + 1.32, Z_F1 + 2.82)
    B.uv_panel("IntFurn", "HORT_LobbyDirectory",
               (10.510, 13.86, Z_F1 + 1.38), (10.510, 15.74, Z_F1 + 1.38),
               (10.510, 15.74, Z_F1 + 2.76), (10.510, 13.86, Z_F1 + 2.76))
    # Framed 1926 Botanical Centennial Exhibit on West Lobby wall (facing East!)
    B.box("IntFurn", "HORT_Walnut", -10.26, -10.22, 13.80, 15.80, Z_F1 + 1.32, Z_F1 + 2.82)
    B.uv_panel("IntFurn", "HORT_BotanicalExhibit",
               (-10.210, 15.74, Z_F1 + 1.38), (-10.210, 13.86, Z_F1 + 1.38),
               (-10.210, 13.86, Z_F1 + 2.76), (-10.210, 15.74, Z_F1 + 2.76))
    # Historic Botanical Glass Display Vitrine + Oak Lobby Benches + Potted Indoor Palms!
    B.box("IntFurn", "HORT_Walnut", -6.20, -4.40, 12.20, 13.10, Z_F1 + 0.016, Z_F1 + 0.92)
    B.box("IntGlass", "HORT_Glass", -6.16, -4.44, 12.24, 13.06, Z_F1 + 0.928, Z_F1 + 1.72)
    B.box("IntFurn", "HORT_Walnut", -6.20, -4.40, 12.20, 13.10, Z_F1 + 1.728, Z_F1 + 1.78)
    add_potted_plant(B, -5.30, 12.65, Z_F1 + 0.93, scale=0.72)
    # Welcoming oak benches & lush corner palms flanking the North entry!
    for bu in (-6.80, 6.20):
        B.box("IntFurn", "HORT_Oak", bu - 1.10, bu + 1.10, 15.10, 15.70, Z_F1 + 0.44, Z_F1 + 0.50)
        for lu in (bu - 0.95, bu + 0.95):
            B.box("IntFurn", "HORT_Walnut", lu - 0.04, lu + 0.04, 15.14, 15.66, Z_F1 + 0.016, Z_F1 + 0.432)
        add_potted_plant(B, bu + (1.75 if bu < 0 else -1.75), 16.40, Z_F1, scale=1.15)
    # Central Circular Walnut Botanical Display Kiosk & Tufted Leather Seating Pedestal (smooth 32-seg w/ fluted oak ribs & brass accent!)
    B.cyl("IntFurn", "HORT_DarkWood", 0.15, 13.60, Z_F1 + 0.014, Z_F1 + 0.082, 1.24, segs=32)
    B.cyl("IntFurn", "HORT_Walnut", 0.15, 13.60, Z_F1 + 0.090, Z_F1 + 0.440, 1.34, segs=32)
    for rk in range(16):
        ang_r = 2.0 * math.pi * rk / 16.0
        B.cyl("IntFurn", "HORT_Oak", 0.15 + 1.345 * math.cos(ang_r), 13.60 + 1.345 * math.sin(ang_r), Z_F1 + 0.098, Z_F1 + 0.432, 0.022, segs=10)
    B.cyl("IntFurn", "HORT_Oak", 0.15, 13.60, Z_F1 + 0.448, Z_F1 + 0.496, 1.42, segs=32)
    B.cyl("IntFurn", "HORT_Leather", 0.15, 13.60, Z_F1 + 0.504, Z_F1 + 0.562, 1.36, segs=32)
    B.cyl("IntFurn", "HORT_Brass", 0.15, 13.60, Z_F1 + 0.570, Z_F1 + 0.602, 0.78, segs=28)
    B.cyl("IntFurn", "HORT_Walnut", 0.15, 13.60, Z_F1 + 0.610, Z_F1 + 1.030, 0.73, segs=28)
    B.cyl("IntFurn", "HORT_Oak", 0.15, 13.60, Z_F1 + 1.038, Z_F1 + 1.076, 0.77, segs=28)
    add_potted_plant(B, 0.15, 13.60, Z_F1 + 1.076, scale=1.22)
    # Continuous oak baseboards along North Lobby wall segments (clear of North main portal!)
    B.box("IntTrim", "HORT_DarkWood", -10.22, -1.20, V_NM - WALL_T - 0.020, V_NM - WALL_T - 0.010, Z_F1 + 0.014, Z_F1 + 0.14)
    B.box("IntTrim", "HORT_DarkWood", 1.50, 10.52, V_NM - WALL_T - 0.020, V_NM - WALL_T - 0.010, Z_F1 + 0.014, Z_F1 + 0.14)
    # Oak Reception Console on East Lobby side
    add_office_desk(B, 5.80, 12.60, Z_F1, yaw_deg=180.0)
    for cu_l in (-5.50, 0.15, 5.80):
        add_ceiling_fixture(B, cu_l, 14.50, Z_C1, style="chandelier")
    add_ceiling_fixture(B, 0.15, 10.40, Z_C1, style="globe")

    # --- 2b. SOUTH COURTYARD CONSERVATORY VESTIBULE (U = -10.30..+10.60, V = 3.55..8.82) ---
    B.box("IntFloor", "HORT_TerracottaFloor", -10.25, 10.55, 3.55, 8.80, Z_F1 + 0.008, Z_F1 + 0.016)
    # Botanical Conservatory Display Benches w/ Lush Terracotta Potted Specimens (strictly >=10mm above floor tile!)
    for cu_b in (-6.60, 5.40):
        B.box("IntFurn", "HORT_Oak", cu_b - 1.80, cu_b + 1.80, 5.70, 6.60, Z_F1 + 0.72, Z_F1 + 0.78)
        for lu in (cu_b - 1.65, cu_b + 1.65):
            for lv in (5.80, 6.50):
                B.cyl("IntFurn", "HORT_Walnut", lu, lv, Z_F1 + 0.025, Z_F1 + 0.712, 0.032, segs=10)
        for off_p in (-1.20, 0.0, 1.20):
            add_potted_plant(B, cu_b + off_p, 6.15, Z_F1 + 0.78, scale=0.82)
    add_potted_plant(B, -3.90, 4.40, Z_F1 + 0.012, scale=1.10)
    add_potted_plant(B, 1.10, 4.40, Z_F1 + 0.012, scale=1.10)
    for cu_l in (-5.80, -1.50, 4.80):
        add_ceiling_fixture(B, cu_l, 6.15, Z_C1, style="globe")

    # --- 2c. HORT 117 — HISTORIC LECTURE HALL (West Wing North, U = -31.34..-14.30, V = 5.26..19.60) ---
    add_int_wall_u(B, -14.30, 5.26, 19.622, Z_F1, Z_C1, doors=[(9.40, 11.10, 2.40)])
    # SINGLE unbroken South Lecture Hall & West Stairwell wall (U_W+WALL_T+0.012 .. -14.38, V = 5.18 — ZERO vertical seam slit!)
    add_int_wall_v(B, 5.18, U_W + WALL_T + 0.012, -14.38, Z_F1, Z_C1, doors=[(-17.80, -15.90, 2.40)])
    # Wide framed slate-green chalkboard (`hort_chalkboard_lecture.png`) mounted solidly on V = 5.18 South Lecture Hall wall!
    B.box("IntFurn", "HORT_Walnut", -25.40, -19.20, 5.28, 5.33, Z_F1 + 1.05, Z_F1 + 2.85)
    B.uv_panel("IntFurn", "HORT_Chalkboard",
               (-19.28, 5.340, Z_F1 + 1.12), (-25.32, 5.340, Z_F1 + 1.12),
               (-25.32, 5.340, Z_F1 + 2.78), (-19.28, 5.340, Z_F1 + 2.78))
    # Oak Professor's Lecture Demonstration Podium
    B.box("IntFurn", "HORT_Walnut", -23.10, -21.50, 6.60, 7.35, Z_F1 + 0.016, Z_F1 + 1.04)
    B.box("IntFurn", "HORT_Oak", -23.16, -21.44, 6.56, 7.40, Z_F1 + 1.048, Z_F1 + 1.10)
    # 5 Rows of Solid-Oak Academic Lecture Tables & 25 Chairs facing South toward chalkboard!
    for rv in (9.20, 11.20, 13.20, 15.20, 17.20):
        for tu_c in (-26.80, -22.20, -17.80):
            B.box("IntFurn", "HORT_Oak", tu_c - 1.65, tu_c + 1.65, rv - 0.34, rv + 0.34, Z_F1 + 0.72, Z_F1 + 0.77)
            for lu in (tu_c - 1.50, tu_c + 1.50):
                for lv in (rv - 0.26, rv + 0.26):
                    B.cyl("IntFurn", "HORT_Charcoal", lu, lv, Z_F1 + 0.016, Z_F1 + 0.712, 0.022, segs=8)
            for cu_ch in (tu_c - 0.95, tu_c, tu_c + 0.95):
                add_chair(B, cu_ch, rv + 0.64, Z_F1, yaw_deg=180.0, pad="HORT_FabricGreen")
    for cu_l in (-27.0, -22.2, -17.6):
        for cv_l in (8.6, 13.4, 17.6):
            add_ceiling_fixture(B, cu_l, cv_l, Z_C1, style="troffer")

    # --- 2d. WEST WING SOUTH L1: 1F TILED ADA RESTROOMS & HORTICULTURE SOIL/PROPAGATION PREP LAB ---
    # SINGLE unbroken South West-Stairwell / North 1F Restroom wall (U_W+WALL_T+0.012 .. -23.505, V = 0.42 — ZERO vertical seam slit or baseboard SAT!)
    add_int_wall_v(B, 0.42, U_W + WALL_T + 0.012, -23.505, Z_F1, Z_C1)
    add_int_wall_u(B, -23.40, -20.65, 0.48, Z_F1, Z_C1, doors=[(-5.60, -4.45, 2.25), (-14.80, -13.65, 2.25)])
    add_int_wall_v(B, -8.60, -31.34, -23.505, Z_F1, Z_C1)  # Between 1F ADA Restroom & SW Prep Lab (clear of U=-23.40 baseboard!)
    add_restroom_suite(B, -31.32, -23.51, -8.49, 0.31, Z_F1, Z_C1, ext_walls=("west",), door_gap=("east", -5.66, -4.39), stall_u0=-28.60)
    # SW Soil & Propagation Prep Lab (West of corridor V = -20.6..-8.7 + East of corridor V = -20.6..0.3)
    add_lab_bench(B, -27.40, -13.60, Z_F1, length=4.40, width=1.30, with_sink=True)
    add_lab_bench(B, -27.40, -17.40, Z_F1, length=4.40, width=1.30, with_sink=False)
    add_lab_bench(B, -18.80, -5.00, Z_F1, length=4.60, width=1.40, with_sink=True)
    add_lab_bench(B, -18.80, -11.50, Z_F1, length=4.60, width=1.40, with_sink=True)
    # Stainless Walk-In Cold Storage Chamber mounted strictly against solid interior corridor wall (100% clear of ALL South exterior windows!)
    B.box("IntFurn", "HORT_Stainless", -23.22, -22.28, -19.20, -16.80, Z_F1 + 0.016, Z_F1 + 2.55)
    B.box("IntFurn", "HORT_Charcoal", -22.27, -22.24, -18.55, -17.45, Z_F1 + 0.14, Z_F1 + 2.25)
    B.box("IntFurn", "HORT_Stainless", -22.23, -22.20, -18.48, -17.52, Z_F1 + 0.20, Z_F1 + 2.18)
    B.rod("IntFurn", "HORT_DarkBronze", (-22.18, -17.64, Z_F1 + 1.00), (-22.18, -17.64, Z_F1 + 1.48), 0.015, 0.015, segs=10)
    add_ceiling_fixture(B, -27.40, -15.20, Z_C1, style="troffer")
    add_ceiling_fixture(B, -18.80, -6.50, Z_C1, style="troffer")
    add_ceiling_fixture(B, -18.80, -14.50, Z_C1, style="troffer")

    # --- 2e. EAST WING L1: PLANT PHYSIOLOGY & FRUIT-PACKING TEACHING LABORATORY ---
    add_int_wall_u(B, 14.30, 8.08, 19.172, Z_F1, Z_C1, doors=[(9.40, 11.20, 2.45)])
    add_int_wall_v(B, 8.00, 14.38, 25.60, Z_F1, Z_C1, doors=[(18.60, 20.00, 2.40)])
    # 4 Grand Black-Epoxy Plant Science Teaching Lab Island Benches!
    add_lab_bench(B, 20.50, 11.40, Z_F1, length=4.80, width=1.40, with_sink=True)
    add_lab_bench(B, 20.50, 15.40, Z_F1, length=4.80, width=1.40, with_sink=True)
    add_lab_bench(B, 27.60, 13.40, Z_F1, length=4.20, width=1.35, with_sink=True)
    add_lab_bench(B, 22.80, -1.60, Z_F1, length=5.20, width=1.40, with_sink=True)
    add_lab_bench(B, 22.80, -5.60, Z_F1, length=5.20, width=1.40, with_sink=True)
    # Stainless Commercial Fume Hood along solid East Stairwell South wall (V = 2.68, U = 26.2..28.4)
    B.box("IntFurn", "HORT_Stainless", 26.20, 28.40, 1.75, 2.68, Z_F1 + 0.016, Z_F1 + 2.45)
    B.box("IntFurn", "HORT_LabBlack", 26.32, 28.28, 1.78, 2.58, Z_F1 + 0.88, Z_F1 + 0.94)
    B.box("IntGlass", "HORT_Glass", 26.35, 28.25, 1.69, 1.72, Z_F1 + 0.96, Z_F1 + 1.85)
    # Framed Lab Whiteboard & Specimen Bookcases
    B.box("IntFurn", "HORT_Walnut", 14.42, 14.48, 12.20, 16.20, Z_F1 + 1.10, Z_F1 + 2.40)
    B.box("IntFurn", "HORT_Whiteboard", 14.49, 14.51, 12.28, 16.12, Z_F1 + 1.18, Z_F1 + 2.32)
    add_bookcase(B, 14.70, 5.20, Z_F1, length=3.20, height=2.15, yaw_deg=-90.0, wood="HORT_Oak")
    for cu_l in (19.5, 26.5):
        for cv_l in (13.4, -3.4):
            add_ceiling_fixture(B, cu_l, cv_l, Z_C1, style="troffer")

    # =========================================================================
    # 3. LEVEL 2 (Z = 4.05 .. 7.65 m): LA DRAFTING STUDIO, HLA HEADQUARTERS, SEMINAR 222 & FACULTY OFFICES
    # =========================================================================
    add_int_wall_u(B, -10.40, 3.478, 18.232, Z_F2, Z_C2, doors=[(9.20, 11.40, 2.45)])
    add_int_wall_u(B, 10.70, 3.478, 18.232, Z_F2, Z_C2, doors=[(9.20, 11.40, 2.45)])
    add_int_wall_v(B, 11.80, -10.31, 10.61, Z_F2, Z_C2, doors=[(-0.90, 1.20, 2.40)])
    add_int_wall_v(B, 8.90, -10.31, 10.61, Z_F2, Z_C2, doors=[(-5.50, -4.40, 2.25), (4.40, 5.50, 2.25)])

    # --- 3a. HLA DEPARTMENT MAIN OFFICE & RECEPTION SUITE (Central Bar North, V = 11.88..18.20) ---
    add_office_desk(B, 0.15, 15.20, Z_F2, yaw_deg=0.0)
    # L-shaped oak reception return wing + visitor seating lounge w/ area rug, coffee table, leather chairs & 4-drawer filing cabinets!
    B.box("IntFurn", "HORT_Oak", 0.94, 1.48, 14.15, 15.58, Z_F2 + 0.72, Z_F2 + 0.76)
    B.box("IntFurn", "HORT_Oak", 0.96, 1.46, 14.17, 14.56, Z_F2 + 0.016, Z_F2 + 0.712)
    B.box("IntFurn", "HORT_Walnut", 0.94, 1.48, 15.54, 15.60, Z_F2 + 0.016, Z_F2 + 1.06)
    B.box("IntFurn", "HORT_Oak", -0.68, 1.50, 15.54, 15.72, Z_F2 + 1.068, Z_F2 + 1.11)
    # Warm woven area rug + low walnut coffee table + 2 leather visitor chairs!
    B.box("IntFurn", "HORT_FabricGold", -3.40, -0.90, 12.80, 14.70, Z_F2 + 0.008, Z_F2 + 0.015)
    B.box("IntFurn", "HORT_Walnut", -2.65, -1.55, 13.45, 14.10, Z_F2 + 0.42, Z_F2 + 0.46)
    for lu_c in (-2.55, -1.65):
        for lv_c in (13.53, 14.02):
            B.cyl("IntFurn", "HORT_DarkWood", lu_c, lv_c, Z_F2 + 0.018, Z_F2 + 0.415, 0.022, segs=12)
    add_chair(B, -2.10, 14.45, Z_F2, yaw_deg=180.0, wood="HORT_Walnut", pad="HORT_Leather")
    add_chair(B, -3.05, 13.78, Z_F2, yaw_deg=-90.0, wood="HORT_Walnut", pad="HORT_Leather")
    # 2 Charcoal 4-Drawer Steel Filing Cabinets w/ Brass Label Pulls!
    for fcu in (-9.85, 10.12):
        B.box("IntFurn", "HORT_Charcoal", fcu - 0.24, fcu + 0.24, 12.20, 12.95, Z_F2 + 0.016, Z_F2 + 1.34)
        for dr_k in range(4):
            dz0 = Z_F2 + 0.08 + dr_k * 0.31
            fa0, fa1 = (fcu + 0.248, fcu + 0.262) if fcu < 0 else (fcu - 0.262, fcu - 0.248)
            B.box("IntFurn", "HORT_Brass", fa0, fa1, 12.50, 12.65, dz0 + 0.14, dz0 + 0.20)
    # Framed Botanical Exhibition Artwork on South Main Office Wall (V = 11.92)!
    for au0, au1, am in ((-5.60, -3.20, "HORT_BotanicalExhibit"), (3.50, 5.90, "HORT_LAMasterplan")):
        B.box("IntFurn", "HORT_Walnut", au0, au1, 11.90, 11.95, Z_F2 + 1.24, Z_F2 + 2.54)
        B.uv_panel("IntFurn", am,
                   (au1 - 0.06, 11.960, Z_F2 + 1.30), (au0 + 0.06, 11.960, Z_F2 + 1.30),
                   (au0 + 0.06, 11.960, Z_F2 + 2.48), (au1 - 0.06, 11.960, Z_F2 + 2.48))
    add_office_desk(B, -5.80, 14.80, Z_F2, yaw_deg=-90.0)
    add_office_desk(B, 6.20, 14.80, Z_F2, yaw_deg=90.0)
    add_bookcase(B, -10.05, 15.20, Z_F2, length=3.20, height=2.15, yaw_deg=-90.0)
    add_bookcase(B, 10.35, 15.20, Z_F2, length=3.20, height=2.15, yaw_deg=90.0)
    add_potted_plant(B, -3.20, 17.10, Z_F2, scale=0.95)
    add_potted_plant(B, 3.50, 17.10, Z_F2, scale=0.95)
    for cu_l in (-5.50, 0.15, 5.80):
        add_ceiling_fixture(B, cu_l, 15.00, Z_C2, style="chandelier")
    # South Central Bar Faculty Offices (2 large suites, flush to South plaster & clear of V=8.90 baseboard!)
    add_int_wall_u(B, 0.0, 3.478, 8.81, Z_F2, Z_C2)
    add_office_desk(B, -5.20, 5.90, Z_F2, yaw_deg=180.0)
    add_office_desk(B, 5.20, 5.90, Z_F2, yaw_deg=180.0)
    add_bookcase(B, -0.35, 6.00, Z_F2, length=2.60, height=2.15, yaw_deg=90.0)
    add_bookcase(B, 0.35, 6.00, Z_F2, length=2.60, height=2.15, yaw_deg=-90.0)
    add_ceiling_fixture(B, -5.20, 6.20, Z_C2, style="globe")
    add_ceiling_fixture(B, 5.20, 6.20, Z_C2, style="globe")

    # --- 3b. GRAND LANDSCAPE ARCHITECTURE DRAFTING & DESIGN STUDIO (West Wing South, U = -31.34..-14.30, V = -20.66..0.36!) ---
    # SINGLE unbroken North Studio & West Stairwell wall (U_W+WALL_T+0.012 .. -14.38, V = 0.42 — ZERO vertical seam slit!)
    add_int_wall_v(B, 0.42, U_W + WALL_T + 0.012, -14.38, Z_F2, Z_C2, doors=[(-16.40, -14.80, 2.40)])
    # 12 Tilted Oak Architect Drafting Tables w/ Parallel Rules & Stools in bright studio bays!
    for rv in (-3.20, -7.20, -11.20, -15.20):
        for tu_d in (-28.00, -24.20, -18.20):
            add_drafting_table(B, tu_d, rv, Z_F2, yaw_deg=0.0)
    # Central Architectural Site-Model Critique Table (displaying miniature HORT garden model!)
    B.box("IntFurn", "HORT_Oak", -23.00, -19.20, -18.60, -17.10, Z_F2 + 0.80, Z_F2 + 0.86)
    for lu in (-22.85, -19.35):
        for lv in (-18.45, -17.25):
            B.cyl("IntFurn", "HORT_Walnut", lu, lv, Z_F2 + 0.016, Z_F2 + 0.792, 0.032, segs=8)
    B.box("IntFurn", "HORT_Foliage", -22.60, -19.60, -18.40, -17.30, Z_F2 + 0.868, Z_F2 + 0.90)
    B.box("IntFurn", "HORT_TerracottaPot", -21.90, -20.30, -17.85, -17.45, Z_F2 + 0.908, Z_F2 + 1.06)
    # Large Wall Cork Pin-Up Boards w/ Packed Landscape Architecture Masterplan Presentations (`hort_la_masterplan.png`)!
    B.box("IntFurn", "HORT_Walnut", -25.40, -16.80, 0.24, 0.32, Z_F2 + 1.05, Z_F2 + 2.75)
    B.box("IntFurn", "HORT_Cork", -25.32, -16.88, 0.20, 0.23, Z_F2 + 1.12, Z_F2 + 2.68)
    for pu_m in (-23.20, -19.00):
        B.uv_panel("IntFurn", "HORT_LAMasterplan",
                   (pu_m + 1.50, 0.190, Z_F2 + 1.24), (pu_m - 1.50, 0.190, Z_F2 + 1.24),
                   (pu_m - 1.50, 0.190, Z_F2 + 2.56), (pu_m + 1.50, 0.190, Z_F2 + 2.56))
    # Flat-File Blueprint Drawer Cabinets along solid piers
    B.box("IntFurn", "HORT_Walnut", -25.40, -23.60, -1.30, -0.25, Z_F2 + 0.016, Z_F2 + 0.96)
    for cu_l in (-27.4, -22.2, -17.8):
        for cv_l in (-3.8, -9.6, -15.6):
            add_ceiling_fixture(B, cu_l, cv_l, Z_C2, style="troffer")

    # --- 3c. HORT 222 — PLANT SCIENCE & TURFGRASS SEMINAR ROOM (West Wing North, U = -31.34..-14.30, V = 5.26..19.60) ---
    add_int_wall_u(B, -14.30, 5.26, 19.622, Z_F2, Z_C2, doors=[(9.40, 11.10, 2.40)])
    # SINGLE unbroken South Seminar Room & West Stairwell wall (U_W+WALL_T+0.012 .. -14.38, V = 5.18 — ZERO vertical seam slit!)
    add_int_wall_v(B, 5.18, U_W + WALL_T + 0.012, -14.38, Z_F2, Z_C2, doors=[(-17.80, -15.90, 2.40)])
    # Grand Walnut Seminar Conference Table + 14 Upholstered Chairs!
    B.box("IntFurn", "HORT_Walnut", -26.80, -18.20, 11.40, 13.40, Z_F2 + 0.72, Z_F2 + 0.79)
    for lu in (-25.60, -22.50, -19.40):
        B.cyl("IntFurn", "HORT_DarkWood", lu, 12.40, Z_F2 + 0.016, Z_F2 + 0.712, 0.14, segs=12)
    for cu_c in (-26.0, -24.6, -23.2, -21.8, -20.4, -19.0):
        add_chair(B, cu_c, 10.85, Z_F2, yaw_deg=0.0, wood="HORT_Walnut", pad="HORT_FabricGold")
        add_chair(B, cu_c, 13.95, Z_F2, yaw_deg=180.0, wood="HORT_Walnut", pad="HORT_FabricGold")
    add_chair(B, -27.40, 12.40, Z_F2, yaw_deg=-90.0, wood="HORT_Walnut", pad="HORT_FabricGold")
    add_chair(B, -17.60, 12.40, Z_F2, yaw_deg=90.0, wood="HORT_Walnut", pad="HORT_FabricGold")
    # Seminar Whiteboard & Stocked Bookcases
    B.box("IntFurn", "HORT_Walnut", -25.20, -19.80, 5.28, 5.34, Z_F2 + 1.05, Z_F2 + 2.45)
    B.box("IntFurn", "HORT_Whiteboard", -25.12, -19.88, 5.35, 5.37, Z_F2 + 1.12, Z_F2 + 2.38)
    add_bookcase(B, -14.70, 15.60, Z_F2, length=3.20, height=2.15, yaw_deg=90.0)
    for cu_l in (-26.2, -22.5, -18.8):
        add_ceiling_fixture(B, cu_l, 12.40, Z_C2, style="chandelier")

    # --- 3d. EAST WING L2: PUBLIC N-S CORRIDOR, 4 FACULTY OFFICES, ENCLOSED 2F ADA RESTROOM & ADVISING OFFICE ---
    # Public East-Wing N-S Corridor runs cleanly between U=19.55 and U=21.80 (2.10 m wide!), feeding Restroom, Advising & ALL 4 East Faculty Offices!
    add_int_wall_u(B, 21.80, -8.82, 19.172, Z_F2, Z_C2, doors=[
        (-6.20, -5.15, 2.25), (-1.20, -0.15, 2.25), (10.50, 11.55, 2.25), (15.50, 16.55, 2.25)
    ])
    add_int_wall_u(B, 19.55, 8.00, 19.172, Z_F2, Z_C2, doors=[
        (9.15, 10.20, 2.25), (16.10, 17.15, 2.25)
    ])
    add_int_wall_u(B, 14.30, 8.00, 19.172, Z_F2, Z_C2)
    add_int_wall_v(B, 13.40, 21.89, 31.43, Z_F2, Z_C2)
    add_int_wall_v(B, -3.20, 21.89, 31.43, Z_F2, Z_C2)
    add_int_wall_v(B, 8.00, 14.405, 19.445, Z_F2, Z_C2)
    add_int_wall_v(B, 14.80, 14.405, 19.445, Z_F2, Z_C2)
    add_ceiling_fixture(B, 20.68, 13.50, Z_C2, style="globe")
    # 4 Furnished Private Faculty Offices on East side (ALL opening onto the public corridor, ZERO restroom shortcut!)
    for ov_c in (16.20, 10.60, 0.00, -6.00):
        add_office_desk(B, 26.80, ov_c, Z_F2, yaw_deg=90.0)
        add_bookcase(B, 22.22, ov_c + (0.6 if ov_c > 5 else -0.4), Z_F2, length=2.00, height=2.15, yaw_deg=-90.0)
        add_ceiling_fixture(B, 26.60, ov_c, Z_C2, style="globe")
    # 2F Tiled ADA Restroom fully enclosed (U = 14.41..19.44, V = 8.11..14.69) opening onto public corridor U=19.55!
    add_restroom_suite(B, 14.41, 19.44, 8.11, 14.69, Z_F2, Z_C2, ext_walls=(), door_gap=("east", 9.08, 10.27), stall_u0=14.65)
    # 2F Faculty Advising Office (U = 14.41..19.44, V = 14.90..19.12) opening onto public corridor U=19.55!
    add_office_desk(B, 16.90, 17.20, Z_F2, yaw_deg=180.0)
    add_bookcase(B, 14.68, 17.00, Z_F2, length=2.40, height=2.15, yaw_deg=-90.0)
    add_ceiling_fixture(B, 16.90, 17.00, Z_C2, style="globe")
    # 2F Graduate Student Study & Collaboration Lounge (SW East Wing bay U = 14.25..21.70, V = -8.80..+2.80)!
    B.box("IntFurn", "HORT_Oak", 16.40, 19.80, -5.80, -3.80, Z_F2 + 0.72, Z_F2 + 0.78)
    for lu in (16.58, 19.62):
        for lv in (-5.65, -3.95):
            B.cyl("IntFurn", "HORT_Walnut", lu, lv, Z_F2 + 0.016, Z_F2 + 0.712, 0.032, segs=10)
    for cu_g in (17.10, 18.10, 19.10):
        add_chair(B, cu_g, -6.30, Z_F2, yaw_deg=0.0, pad="HORT_FabricGreen")
        add_chair(B, cu_g, -3.30, Z_F2, yaw_deg=180.0, pad="HORT_FabricGreen")
    add_bookcase(B, 21.35, -4.50, Z_F2, length=3.00, height=2.15, yaw_deg=90.0)
    add_potted_plant(B, 15.60, -7.40, Z_F2, scale=1.05)
    add_ceiling_fixture(B, 18.00, 1.50, Z_C2, style="globe")
    add_ceiling_fixture(B, 18.00, -4.80, Z_C2, style="globe")

    # =========================================================================
    # 4. LEVEL 3 (Z = 7.85 .. 11.45 m): HERBARIUM & BOTANICAL LIBRARY, MOLECULAR LAB & SENIOR LA STUDIO
    # =========================================================================
    add_int_wall_u(B, -10.40, 3.478, 18.232, Z_F3, Z_C3, doors=[(9.20, 11.40, 2.45)])
    add_int_wall_u(B, 10.70, 3.478, 18.232, Z_F3, Z_C3, doors=[(9.20, 11.40, 2.45)])
    add_int_wall_v(B, 9.00, -10.31, 10.61, Z_F3, Z_C3, doors=[(-1.40, 1.40, 2.55)])

    # --- 4a. HERBARIUM & HISTORIC BOTANICAL REFERENCE LIBRARY (Central Bar North & West Wing North!) ---
    for cu_t in (-5.20, 0.15, 5.50):
        B.box("IntFurn", "HORT_Oak", cu_t - 1.60, cu_t + 1.60, 13.40, 14.60, Z_F3 + 0.72, Z_F3 + 0.78)
        for lu in (cu_t - 1.45, cu_t + 1.45):
            for lv in (13.52, 14.48):
                B.cyl("IntFurn", "HORT_Walnut", lu, lv, Z_F3 + 0.016, Z_F3 + 0.712, 0.032, segs=12)
        for oc in (-0.85, 0.85):
            add_chair(B, cu_t + oc, 12.90, Z_F3, yaw_deg=0.0, pad="HORT_FabricGreen")
            add_chair(B, cu_t + oc, 15.10, Z_F3, yaw_deg=180.0, pad="HORT_FabricGreen")
        # Smooth arched emerald glass banker's reading lamp centered on table!
        add_curved_bankers_lamp(B, cu_t, 14.00, Z_F3 + 0.78, yaw_deg=0.0)
        add_ceiling_fixture(B, cu_t, 14.00, Z_C3, style="chandelier")
    # Tall Herbarium Bookstacks & Framed Botanical Lithograph Art!
    add_bookcase(B, -10.05, 14.20, Z_F3, length=3.80, height=2.45, yaw_deg=-90.0)
    add_bookcase(B, 10.35, 14.20, Z_F3, length=3.80, height=2.45, yaw_deg=90.0)
    B.box("IntFurn", "HORT_Walnut", -6.20, -3.40, 9.10, 9.16, Z_F3 + 1.18, Z_F3 + 2.68)
    B.uv_panel("IntFurn", "HORT_BotanicalExhibit",
               (-3.46, 9.170, Z_F3 + 1.24), (-6.14, 9.170, Z_F3 + 1.24),
               (-6.14, 9.170, Z_F3 + 2.62), (-3.46, 9.170, Z_F3 + 2.62))
    # West Wing North: Purdue Herbarium Specimen Vault (3 double-sided articulated cabinet banks + Specimen Examination Table!)
    add_int_wall_u(B, -14.30, 5.26, 19.622, Z_F3, Z_C3, doors=[(9.40, 11.10, 2.40)])
    for bu_s in (-27.20, -23.00, -18.80):
        add_herbarium_cabinet_bank(B, bu_s, 12.60, 17.60, Z_F3, height=2.22)
    # Herbarium Specimen Examination Table, 4 green chairs, open pressed-plant folios, dissecting microscope & arched banker's lamp!
    B.box("IntFurn", "HORT_Oak", -25.80, -20.20, 8.20, 9.50, Z_F3 + 0.74, Z_F3 + 0.80)
    for lu in (-25.62, -23.00, -20.38):
        for lv in (8.34, 9.36):
            B.cyl("IntFurn", "HORT_Walnut", lu, lv, Z_F3 + 0.016, Z_F3 + 0.732, 0.032, segs=12)
    for oc_h in (-24.60, -21.40):
        add_chair(B, oc_h, 7.68, Z_F3, yaw_deg=0.0, pad="HORT_FabricGreen")
        add_chair(B, oc_h, 10.02, Z_F3, yaw_deg=180.0, pad="HORT_FabricGreen")
        # Open archival herbarium folio sheets + pressed botanical specimen
        B.box("IntFurn", "HORT_Paper", oc_h - 0.34, oc_h + 0.34, 8.56, 9.14, Z_F3 + 0.808, Z_F3 + 0.818)
        B.box("IntFurn", "HORT_Foliage", oc_h - 0.14, oc_h + 0.14, 8.70, 9.00, Z_F3 + 0.826, Z_F3 + 0.834)
    add_curved_bankers_lamp(B, -23.00, 8.85, Z_F3 + 0.80, yaw_deg=0.0)
    # Dissecting microscope on examination table
    B.box("IntFurn", "HORT_Charcoal", -22.25, -22.05, 8.75, 8.95, Z_F3 + 0.808, Z_F3 + 0.84)
    B.rod("IntFurn", "HORT_Porcelain", (-22.15, 8.88, Z_F3 + 0.84), (-22.15, 8.82, Z_F3 + 1.12), 0.020, 0.018, segs=10)
    B.rod("IntFurn", "HORT_Charcoal", (-22.15, 8.82, Z_F3 + 1.12), (-22.15, 8.72, Z_F3 + 1.20), 0.014, 0.013, segs=10)
    # Framed Botanical Lithograph on South Herbarium wall (V = 5.30)
    B.box("IntFurn", "HORT_Walnut", -24.80, -21.20, 5.28, 5.33, Z_F3 + 1.18, Z_F3 + 2.68)
    B.uv_panel("IntFurn", "HORT_BotanicalExhibit",
               (-21.28, 5.340, Z_F3 + 1.24), (-24.72, 5.340, Z_F3 + 1.24),
               (-24.72, 5.340, Z_F3 + 2.62), (-21.28, 5.340, Z_F3 + 2.62))
    for hl_u, hl_v in ((-25.10, 15.10), (-20.90, 15.10), (-23.00, 8.85), (-16.60, 12.20)):
        add_ceiling_fixture(B, hl_u, hl_v, Z_C3, style="globe")
    # South Central Bar Graduate Seminar / Reading Lounge
    add_office_desk(B, -4.80, 6.00, Z_F3, yaw_deg=180.0)
    add_office_desk(B, 4.80, 6.00, Z_F3, yaw_deg=180.0)
    add_ceiling_fixture(B, 0.0, 6.00, Z_C3, style="globe")

    # --- 4b. SENIOR LANDSCAPE ARCHITECTURE STUDIO (West Wing South L3) ---
    # SINGLE unbroken L3 West Stairwell / Studio / Herbarium walls (ZERO vertical seam slits!)
    add_int_wall_v(B, 5.18, U_W + WALL_T + 0.012, -14.38, Z_F3, Z_C3, doors=[(-17.80, -15.90, 2.40)])
    add_int_wall_v(B, 0.42, U_W + WALL_T + 0.012, -14.38, Z_F3, Z_C3, doors=[(-16.40, -14.80, 2.40)])
    for rv in (-3.60, -8.20, -12.80, -17.00):
        for tu_d in (-27.80, -23.20, -18.20):
            add_drafting_table(B, tu_d, rv, Z_F3, yaw_deg=0.0)
    for cu_l in (-27.0, -22.2, -17.8):
        for cv_l in (-4.8, -11.6, -16.8):
            add_ceiling_fixture(B, cu_l, cv_l, Z_C3, style="troffer")

    # --- 4c. MOLECULAR HORTICULTURE & PLANT GENETICS RESEARCH LAB (East Wing L3) ---
    add_int_wall_u(B, 14.30, 8.08, 19.172, Z_F3, Z_C3, doors=[(9.40, 11.20, 2.45)])
    add_lab_bench(B, 20.50, 11.40, Z_F3, length=4.80, width=1.40, with_sink=True)
    add_lab_bench(B, 20.50, 15.40, Z_F3, length=4.80, width=1.40, with_sink=True)
    add_lab_bench(B, 27.60, 13.40, Z_F3, length=4.20, width=1.35, with_sink=True)
    add_lab_bench(B, 22.80, -1.60, Z_F3, length=5.20, width=1.40, with_sink=True)
    add_lab_bench(B, 22.80, -5.60, Z_F3, length=5.20, width=1.40, with_sink=True)
    # Twin Stainless Ultra-Low (-80C) Freezers seated strictly against solid East Stairwell North wall (V=7.58, U=25.75..27.92 — ZERO overhang!)
    for fu in (25.75, 26.92):
        B.box("IntFurn", "HORT_Stainless", fu, fu + 1.00, 7.70, 8.56, Z_F3 + 0.016, Z_F3 + 2.22)
        B.box("IntFurn", "HORT_Charcoal", fu + 0.08, fu + 0.92, 8.57, 8.60, Z_F3 + 1.78, Z_F3 + 2.04)
        B.rod("IntFurn", "HORT_DarkBronze", (fu + 0.86, 8.62, Z_F3 + 0.95), (fu + 0.86, 8.62, Z_F3 + 1.55), 0.014, 0.014, segs=10)
    # Large Genetics Lab Whiteboard strictly clear to the East of freezers (U = 28.25 .. 31.15, 33cm clear!)
    B.box("IntFurn", "HORT_Walnut", 28.25, 31.15, 7.68, 7.74, Z_F3 + 1.10, Z_F3 + 2.40)
    B.box("IntFurn", "HORT_Whiteboard", 28.33, 31.07, 7.75, 7.77, Z_F3 + 1.18, Z_F3 + 2.32)
    # Stainless Biosafety Cabinet along solid West Lab wall (U = 14.44 .. 15.32)
    B.box("IntFurn", "HORT_Stainless", 14.44, 15.32, 12.60, 14.80, Z_F3 + 0.016, Z_F3 + 2.30)
    B.box("IntFurn", "HORT_LabBlack", 14.52, 15.28, 12.72, 14.68, Z_F3 + 0.88, Z_F3 + 0.94)
    B.box("IntGlass", "HORT_Glass", 15.34, 15.37, 12.74, 14.66, Z_F3 + 0.96, Z_F3 + 1.82)
    for cu_l in (19.5, 26.5):
        for cv_l in (13.4, -3.4):
            add_ceiling_fixture(B, cu_l, cv_l, Z_C3, style="troffer")


# ---------------------------------------------------------------------------
# Calibrated Native Cycles Interior Area Lights (100% Invisible Camera/Glossy/Transmission!)
# ---------------------------------------------------------------------------
def add_native_lights(coll, root_obj):
    specs = [
        # Level 1 (Z = 3.52 strictly below ceiling Z_C1 = 3.85!)
        ("L1_Lobby_W",     -5.50, 14.50, 3.52, 3.6, 3.2, 420, (1.0, 0.94, 0.84)),
        ("L1_Lobby_C",      0.15, 14.50, 3.52, 3.8, 3.4, 460, (1.0, 0.94, 0.84)),
        ("L1_Lobby_E",      5.80, 14.50, 3.52, 3.6, 3.2, 420, (1.0, 0.94, 0.84)),
        ("L1_Conserv_W",   -5.80,  6.15, 3.52, 3.4, 2.8, 340, (1.0, 0.95, 0.86)),
        ("L1_Conserv_C",   -1.50,  6.15, 3.52, 3.4, 2.8, 340, (1.0, 0.95, 0.86)),
        ("L1_Conserv_E",    4.80,  6.15, 3.52, 3.4, 2.8, 340, (1.0, 0.95, 0.86)),
        ("L1_Lect117_NW", -26.40, 15.00, 3.52, 4.2, 4.2, 480, (0.99, 0.97, 0.92)),
        ("L1_Lect117_NE", -18.60, 15.00, 3.52, 4.2, 4.2, 480, (0.99, 0.97, 0.92)),
        ("L1_Lect117_SW", -26.40,  9.20, 3.52, 4.2, 4.2, 480, (0.99, 0.97, 0.92)),
        ("L1_Lect117_SE", -18.60,  9.20, 3.52, 4.2, 4.2, 480, (0.99, 0.97, 0.92)),
        ("L1_Restroom",   -27.40, -4.10, 3.52, 3.2, 3.2, 320, (0.98, 0.99, 1.00)),
        ("L1_Prep_W",     -27.40,-15.00, 3.52, 3.8, 4.2, 380, (0.97, 0.98, 1.00)),
        ("L1_Prep_E",     -18.80,-10.00, 3.52, 3.8, 5.2, 420, (0.97, 0.98, 1.00)),
        ("L1_Lab_N1",      20.50, 13.40, 3.52, 4.4, 4.4, 520, (0.97, 0.99, 1.00)),
        ("L1_Lab_N2",      27.60, 13.40, 3.52, 3.8, 4.0, 440, (0.97, 0.99, 1.00)),
        ("L1_Lab_S",       22.80, -3.40, 3.52, 4.8, 4.4, 520, (0.97, 0.99, 1.00)),
        ("L1_Stair_W",    -28.20,  2.80, 3.52, 2.8, 3.2, 380, (1.0, 0.95, 0.86)),
        ("L1_Stair_E",     28.20,  5.20, 3.52, 2.8, 3.2, 380, (1.0, 0.95, 0.86)),
        ("L1_Corr_NW",    -12.40, 11.20, 3.52, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L1_Corr_SW",    -19.80,  2.80, 3.52, 4.6, 2.8, 320, (1.0, 0.95, 0.86)),
        ("L1_Corr_NE",     12.40, 11.20, 3.52, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L1_Corr_SE",     19.80,  5.20, 3.52, 4.6, 2.8, 320, (1.0, 0.95, 0.86)),
        # Level 2 (Z = 7.32 strictly below ceiling Z_C2 = 7.65!)
        ("L2_HLA_W",       -5.50, 15.00, 7.32, 3.6, 3.2, 400, (1.0, 0.94, 0.84)),
        ("L2_HLA_C",        0.15, 15.00, 7.32, 3.8, 3.2, 440, (1.0, 0.94, 0.84)),
        ("L2_HLA_E",        5.80, 15.00, 7.32, 3.6, 3.2, 400, (1.0, 0.94, 0.84)),
        ("L2_Corr_C",       0.15, 10.35, 7.32, 4.8, 2.0, 300, (1.0, 0.95, 0.86)),
        ("L2_Off_SW",      -5.20,  6.20, 7.32, 3.2, 2.8, 320, (1.0, 0.94, 0.84)),
        ("L2_Off_SE",       5.20,  6.20, 7.32, 3.2, 2.8, 320, (1.0, 0.94, 0.84)),
        ("L2_Studio_N",   -23.20, -4.50, 7.32, 5.2, 4.4, 560, (0.99, 0.98, 0.95)),
        ("L2_Studio_M",   -23.20,-10.50, 7.32, 5.2, 4.4, 560, (0.99, 0.98, 0.95)),
        ("L2_Studio_S",   -23.20,-16.50, 7.32, 5.2, 4.0, 520, (0.99, 0.98, 0.95)),
        ("L2_Sem222_W",   -26.20, 12.40, 7.32, 4.2, 4.6, 480, (1.0, 0.95, 0.86)),
        ("L2_Sem222_E",   -19.20, 12.40, 7.32, 4.2, 4.6, 480, (1.0, 0.95, 0.86)),
        ("L2_EastOff_N",   26.60, 13.40, 7.32, 3.6, 4.6, 420, (1.0, 0.95, 0.86)),
        ("L2_EastOff_S",   26.60, -3.00, 7.32, 3.6, 4.6, 420, (1.0, 0.95, 0.86)),
        ("L2_Restroom",    16.90, 11.40, 7.32, 3.2, 3.4, 380, (0.98, 0.99, 1.00)),
        ("L2_Advising",    16.90, 17.00, 7.32, 3.0, 2.8, 320, (1.0, 0.95, 0.86)),
        ("L2_GradLounge",  18.00, -4.40, 7.32, 4.2, 4.4, 380, (1.0, 0.95, 0.86)),
        ("L2_Corr_NW",    -12.40, 11.20, 7.32, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L2_Corr_SW",    -19.80,  2.80, 7.32, 4.6, 2.8, 320, (1.0, 0.95, 0.86)),
        ("L2_Corr_NE",     12.40, 11.20, 7.32, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L2_Corr_SE",     19.80,  5.20, 7.32, 4.6, 2.8, 320, (1.0, 0.95, 0.86)),
        ("L2_Corr_EN",     20.68, 13.50, 7.32, 1.8, 4.8, 320, (1.0, 0.95, 0.86)),
        ("L2_Stair_W",    -28.20,  2.80, 7.32, 2.8, 3.2, 400, (1.0, 0.95, 0.86)),
        ("L2_Stair_E",     28.20,  5.20, 7.32, 2.8, 3.2, 400, (1.0, 0.95, 0.86)),
        # Level 3 (Z = 11.12 strictly below ceiling Z_C3 = 11.45!)
        ("L3_Lib_W",       -5.20, 14.00,11.12, 3.8, 3.4, 440, (1.0, 0.94, 0.84)),
        ("L3_Lib_C",        0.15, 14.00,11.12, 3.8, 3.4, 460, (1.0, 0.94, 0.84)),
        ("L3_Lib_E",        5.50, 14.00,11.12, 3.8, 3.4, 440, (1.0, 0.94, 0.84)),
        ("L3_Lib_S",        0.00,  6.00,11.12, 4.8, 3.2, 360, (1.0, 0.94, 0.84)),
        ("L3_Herb_W",     -25.10, 15.10,11.12, 3.6, 4.2, 460, (1.0, 0.95, 0.86)),
        ("L3_Herb_E",     -20.90, 15.10,11.12, 3.6, 4.2, 460, (1.0, 0.95, 0.86)),
        ("L3_Herb_Exam",  -23.00,  8.85,11.12, 5.2, 3.4, 520, (1.0, 0.95, 0.86)),
        ("L3_Studio_N",   -23.20, -5.50,11.12, 5.2, 4.6, 520, (0.99, 0.98, 0.95)),
        ("L3_Studio_S",   -23.20,-14.50,11.12, 5.2, 4.6, 520, (0.99, 0.98, 0.95)),
        ("L3_GenLab_N",    23.50, 13.40,11.12, 5.0, 4.6, 540, (0.97, 0.99, 1.00)),
        ("L3_GenLab_S",    22.80, -3.40,11.12, 4.8, 4.4, 500, (0.97, 0.99, 1.00)),
        ("L3_Corr_NW",    -12.40, 11.20,11.12, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L3_Corr_SW",    -19.80,  2.80,11.12, 4.6, 2.8, 320, (1.0, 0.95, 0.86)),
        ("L3_Corr_NE",     12.40, 11.20,11.12, 2.8, 4.2, 320, (1.0, 0.95, 0.86)),
        ("L3_Corr_SE",     19.80,  5.20,11.12, 4.6, 2.8, 340, (1.0, 0.95, 0.86)),
        ("L3_Stair_W",    -28.20,  2.80,11.12, 2.8, 3.2, 420, (1.0, 0.95, 0.86)),
        ("L3_Stair_E",     28.20,  5.20,11.12, 2.8, 3.2, 420, (1.0, 0.95, 0.86)),
    ]
    for name, u, v, z, su, sv, energy, col in specs:
        ld = bpy.data.lights.new(f"HORT_Light_{name}", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = su
        ld.size_y = sv
        ld.energy = energy
        ld.color = col
        ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(f"HORT_Light_{name}", ld)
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
    sc.name = "Scene"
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

    # Preserve exact manifest metadata contract
    coll["building_id"] = ASSET_ID
    coll["asset_id"] = ASSET_ID
    coll["building_name"] = "Horticulture Building (HORT)"
    coll["address"] = "625 Agriculture Mall Drive, West Lafayette, IN 47907"
    coll["source_feature_id"] = 232
    coll["local_coordinates"] = True
    coll["placement_origin_xy_m"] = PLACEMENT_ORIGIN_XY
    coll["second_pass_revision"] = "r02"

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, compress=True)
    print(f"[HORT SECOND PASS] Saved {out_abs} | objects={len(coll.objects)} | materials={len(bpy.data.materials)}")


if __name__ == "__main__":
    main()
