"""Second-pass reproducible builder for Stanley Coulter Hall (stanley_coulter_hall).

Rebuilds BOTH the complete exterior AND complete walkable 3-floor interior
(Basement G, First Floor 1, Second Floor 2) inside modular/buildings/stanley_coulter_hall.blend
under exported collection Asset_stanley_coulter_hall.

Grounded in:
- Purdue GIS BuildingShapesZip4 FID 56 (12-vertex footprint, +0.890453 deg CCW)
- Indiana 2018 LiDAR tile in2018_29951885_12 (p50=12.48m, p90=14.78m, p99=16.33m)
- Esri World Imagery overhead (U-shaped 1917 terracotta hipped roof, 1994 north
  U-rim + flat gray roof, central open courtyard with circular rotunda feature,
  4 south-slope rooftop mechanical penthouses)
- Purdue CLA South Entrance photo, Purdue Archives PPBUC01117, 2019 South Street View,
  7 September 2017 North/NE/NW Street View views, 4 2004 Interaction Garden East views
- 2022 Purdue Board of Trustees Exhibit C Floor Plans (PDF pages 12-14: Basement,
  First Floor, Second Floor) and Purdue ITaP/CLA room records

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_stanley_coulter_hall_second_pass.py < /dev/null
"""
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Constants & Verified Coordinate System
# ---------------------------------------------------------------------------
BLEND_REL = "modular/buildings/stanley_coulter_hall.blend"
FOOTPRINT_REL = "research/second_pass/buildings/stanley_coulter_hall/sources/purdue_footprint.json"
COLLECTION_NAME = "Asset_stanley_coulter_hall"
ROOT_NAME = "AssetRoot_stanley_coulter_hall"

ORIGIN_X = -57.55689525604248
ORIGIN_Y = -99.14793586730957
ROT_DEG = 0.8904531075037848
ROT_RAD = math.radians(ROT_DEG)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)

# Building-aligned (u=East, v=North) envelope coordinates (meters)
U_W17 = -27.876
U_E17 = 27.849
U_W94 = -25.530
U_E94 = 25.638

V_S_PAV = -24.400   # SW & SE projecting pavilions south face
V_S_REC = -21.773   # South recessed central facade
U_PAV_W = -14.030   # Inner return of SW pavilion
U_PAV_E = 14.133    # Inner return of SE pavilion
V_JUNC = 15.375     # Step-in junction between 1917 main wings & 1994 north addition
V_N94 = 28.943      # North outer wall of 1994 addition

# Courtyard inner walls (verified from 2022 BOT Exhibit C plans + aerial)
U_CY_W = -16.06
U_CY_E = 16.06
V_CY_S = -1.78
V_CY_N = 13.75

# Interior primary structural grid lines (u, v)
U_CORR_WO = -21.55  # West wing outer/corridor wall
U_CORR_WI = -19.30  # West wing corridor/inner-office wall
U_CORR_EI = 19.30   # East wing inner-office/corridor wall
U_CORR_EO = 21.55   # East wing corridor/outer wall

V_SCORR_S = -13.34  # Main South E-W corridor (1H01 / GH01) south wall
V_SCORR_N = -9.84   # Main South E-W corridor north wall
V_NCORR_S = 23.43   # North wing E-W corridor (1H05 / 2H02) south wall
V_NCORR_N = 25.51   # North wing E-W corridor north wall

# Vertical Datum (meters, Z=0 = exterior grade & Ground/Basement floor slab!)
Z_B_FLR = 0.00
Z_B_CLG = 2.38
Z_1_FLR = 2.55
Z_1_CLG = 6.18
Z_2_FLR = 6.36
Z_2_CLG = 10.12
Z_17_EAVE = 11.15
Z_94_EAVE = 10.55

WALL_T_17 = 0.42
WALL_T_94 = 0.40
PART_T = 0.16


def uv_to_xy(u, v):
    """Transform building-aligned (u, v) into asset-local (x, y)."""
    return (u * COS_R - v * SIN_R, u * SIN_R + v * COS_R)


def uvz(u, v, z):
    x, y = uv_to_xy(u, v)
    return Vector((x, y, z))


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% Portable, Zero External Files)
# ---------------------------------------------------------------------------
def _bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return nt, bsdf


def make_brick_mat(name, base_rgb=(0.255, 0.088, 0.062), mortar_rgb=(0.48, 0.44, 0.39),
                   var=0.18, rough=0.84, brick_w=0.22, row_h=0.072):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = brick_w
    bt.inputs["Row Height"].default_value = row_h
    bt.inputs["Mortar Size"].default_value = 0.009
    bt.inputs["Mortar Smooth"].default_value = 0.15
    c1 = tuple(min(1.0, c * (1.0 + var)) for c in base_rgb)
    c2 = tuple(max(0.0, c * (1.0 - var)) for c in base_rgb)
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar_rgb, 1.0)

    # Subtle macro weathering noise mixed in
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.25
    noise.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.14
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.78, 0.75, 0.72, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base_rgb, 1.0)
    return m


def make_limestone_mat(name, base_rgb=(0.68, 0.63, 0.54), rough=0.72):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (base_rgb[0] * 0.87, base_rgb[1] * 0.86, base_rgb[2] * 0.85, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (min(1, base_rgb[0] * 1.08), min(1, base_rgb[1] * 1.07), min(1, base_rgb[2] * 1.05), 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base_rgb, 1.0)
    return m


def make_roof_tile_mat(name, base_rgb=(0.35, 0.16, 0.115), rough=0.72):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.28
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Color1"].default_value = (base_rgb[0] * 1.14, base_rgb[1] * 1.12, base_rgb[2] * 1.10, 1.0)
    bt.inputs["Color2"].default_value = (base_rgb[0] * 0.84, base_rgb[1] * 0.84, base_rgb[2] * 0.85, 1.0)
    bt.inputs["Mortar"].default_value = (base_rgb[0] * 0.45, base_rgb[1] * 0.42, base_rgb[2] * 0.40, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base_rgb, 1.0)
    return m


def make_plain_mat(name, rgb, rough=0.55, metal=0.0, emission=0.0, emit_rgb=None):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emission > 0:
        p.inputs["Emission Color"].default_value = (*(emit_rgb or rgb), 1.0)
        p.inputs["Emission Strength"].default_value = emission
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_arch_glass_mat(name, tint=(0.90, 0.94, 0.97), rough=0.02, fresnel_blend=0.14):
    """Crystal-clear, sky-reflective architectural glass (zero milky diffuse haze!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (*tint, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = fresnel_blend
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.45, 0.56, 0.64, 0.25)
    return m


def make_frosted_glass_mat(name, tint=(0.82, 0.86, 0.88)):
    """Privacy frosted glass for restrooms only."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*tint, 1.0)
    p.inputs["Roughness"].default_value = 0.38
    p.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in p.inputs:
        p.inputs["Transmission Weight"].default_value = 0.55
    p.inputs["Alpha"].default_value = 0.72
    m.diffuse_color = (*tint, 0.72)
    return m


def make_turf_mat(name):
    """Textured natural turf / ornamental groundcover for courtyard planters."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 18.0
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.72
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 2.5
    n2.inputs["Detail"].default_value = 4.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.06, 0.14, 0.045, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.55)
    e_mid.color = (0.11, 0.23, 0.075, 1.0)
    ramp.color_ramp.elements[2].position = 0.82
    ramp.color_ramp.elements[2].color = (0.17, 0.30, 0.095, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.25
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].color = (0.72, 0.76, 0.68, 1.0)
    r2.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(r2.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (0.11, 0.22, 0.08, 1.0)
    return m


def make_terrazzo_mat(name, base_rgb=(0.74, 0.71, 0.65), rough=0.28):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 42.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (base_rgb[0] * 0.72, base_rgb[1] * 0.70, base_rgb[2] * 0.67, 1.0)
    ramp.color_ramp.elements[1].position = 0.35
    ramp.color_ramp.elements[1].color = (*base_rgb, 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base_rgb, 1.0)
    return m


def make_wood_mat(name, c1=(0.34, 0.21, 0.11), c2=(0.24, 0.14, 0.072), rough=0.38):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.inputs["Scale"].default_value = 14.0
    wave.inputs["Distortion"].default_value = 1.6
    wave.inputs["Detail"].default_value = 3.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*c1, 1.0)
    mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    m.diffuse_color = (*c1, 1.0)
    return m


def make_carpet_mat(name, rgb=(0.24, 0.26, 0.30), rough=0.92):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.85, rgb[1] * 0.85, rgb[2] * 0.85, 1.0)
    ramp.color_ramp.elements[1].color = (min(1, rgb[0] * 1.15), min(1, rgb[1] * 1.15), min(1, rgb[2] * 1.15), 1.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_acoustic_tile_mat(name):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.82
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 1.2
    bt.inputs["Row Height"].default_value = 0.6
    bt.inputs["Mortar Size"].default_value = 0.02
    bt.inputs["Color1"].default_value = (0.86, 0.85, 0.82, 1.0)
    bt.inputs["Color2"].default_value = (0.84, 0.83, 0.80, 1.0)
    bt.inputs["Mortar"].default_value = (0.68, 0.68, 0.66, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (0.85, 0.84, 0.81, 1.0)
    return m


# ---------------------------------------------------------------------------
# BMesh Geometry Helpers (Building-Aligned UV -> Rotated Asset-Local XYZ)
# ---------------------------------------------------------------------------
class MeshBuilder:
    """Accumulates clean quad/box/prism geometry into a single named Blender object."""

    def __init__(self, name, col, root, mats):
        self.name = name
        self.col = col
        self.root = root
        self.mats = list(mats)
        self.mat_idx = {m.name: i for i, m in enumerate(self.mats)}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, mat):
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_quad_uvz(self, p0, p1, p2, p3, mat, uv_coords=None):
        """Add a single quad given 4 (u, v, z) tuples in CCW outward order."""
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        if uv_coords is None:
            # Compute metric planar UVs along edge 0->1 and edge 0->3
            v0, v1, v3 = Vector(p0), Vector(p1), Vector(p3)
            e1 = v1 - v0
            l1 = e1.length
            e1n = e1 / l1 if l1 > 1e-6 else Vector((1, 0, 0))
            n = e1.cross(v3 - v0)
            if n.length > 1e-6:
                n.normalize()
                e2n = n.cross(e1n)
            else:
                e2n = Vector((0, 0, 1))
            uv_coords = [((Vector(p) - v0).dot(e1n), (Vector(p) - v0).dot(e2n)) for p in (p0, p1, p2, p3)]
        for loop, uv in zip(f.loops, uv_coords):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None):
        """Add an axis-aligned box in building (u, v, z) space with metric UVs.
        face_mats optional dict: keys in {'-v','+v','-u','+u','-z','+z'}.
        """
        if u1 <= u0 or v1 <= v0 or z1 <= z0:
            return
        fm = face_mats or {}
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        # Outward CCW faces
        faces = [
            ('-v', (pts[0], pts[1], pts[5], pts[4]), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]),
            ('+v', (pts[2], pts[3], pts[7], pts[6]), [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]),
            ('-u', (pts[3], pts[0], pts[4], pts[7]), [(v1, z0), (v0, z0), (v0, z1), (v1, z1)]),
            ('+u', (pts[1], pts[2], pts[6], pts[5]), [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]),
            ('-z', (pts[3], pts[2], pts[1], pts[0]), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]),
            ('+z', (pts[4], pts[5], pts[6], pts[7]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]),
        ]
        for key, quad, uvs in faces:
            self.add_quad_uvz(*quad, fm.get(key, mat), uvs)

    def add_cylinder(self, uc, vc, z0, z1, r_bot, r_top, mat, segs=24):
        """Add a smooth vertical cylinder/column in building UVZ space."""
        for i in range(segs):
            a0 = 2.0 * math.pi * i / segs
            a1 = 2.0 * math.pi * (i + 1) / segs
            p0 = (uc + r_bot * math.cos(a0), vc + r_bot * math.sin(a0), z0)
            p1 = (uc + r_bot * math.cos(a1), vc + r_bot * math.sin(a1), z0)
            p2 = (uc + r_top * math.cos(a1), vc + r_top * math.sin(a1), z1)
            p3 = (uc + r_top * math.cos(a0), vc + r_top * math.sin(a0), z1)
            f = self.add_quad_uvz(p0, p1, p2, p3, mat)
            if f:
                f.smooth = True
        # Caps
        top_vs = [self.bm.verts.new(uvz(uc + r_top * math.cos(2 * math.pi * i / segs),
                                        vc + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        bot_vs = [self.bm.verts.new(uvz(uc + r_bot * math.cos(2 * math.pi * i / segs),
                                        vc + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)][::-1]
        for vs in (top_vs, bot_vs):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_tube_segment(self, p0, p1, radius, mat, segs=12):
        """Add a smooth cylindrical handrail/pipe segment between two (u,v,z) points."""
        v0 = Vector(p0)
        v1 = Vector(p1)
        axis = v1 - v0
        if axis.length < 1e-5:
            return
        axis.normalize()
        up = Vector((0, 0, 1)) if abs(axis.z) < 0.95 else Vector((1, 0, 0))
        x_ax = axis.cross(up).normalized()
        y_ax = axis.cross(x_ax).normalized()
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = x_ax * (radius * math.cos(a)) + y_ax * (radius * math.sin(a))
            ring0.append(tuple(v0 + off))
            ring1.append(tuple(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.add_quad_uvz(ring0[i], ring0[j], ring1[j], ring1[i], mat)
            if f:
                f.smooth = True

    def add_poly_extrude_local(self, xy_pts, z0, z1, mat):
        """Extrude an exact local-XY polygon (CCW) from z0 to z1 (used for exact GIS plinth)."""
        n = len(xy_pts)
        b_vs = [self.bm.verts.new(Vector((x, y, z0))) for x, y in xy_pts]
        t_vs = [self.bm.verts.new(Vector((x, y, z1))) for x, y in xy_pts]
        mi = self._mi(mat)
        for i in range(n):
            j = (i + 1) % n
            try:
                f = self.bm.faces.new([b_vs[i], b_vs[j], t_vs[j], t_vs[i]])
                f.material_index = mi
            except ValueError:
                pass
        try:
            ft = self.bm.faces.new(t_vs)
            ft.material_index = mi
            fb = self.bm.faces.new(list(reversed(b_vs)))
            fb.material_index = mi
        except ValueError:
            pass

    def add_wall_with_openings(self, axis, coord_ext, t, s0, s1, z0, z1, openings,
                               ext_mat, int_mat, reveal_mat=None):
        """Build a 3D punched wall along `axis` ('u' means wall runs along u at fixed v=coord_ext;
        'v' means wall runs along v at fixed u=coord_ext).
        `t` is signed thickness from exterior face to interior face:
          e.g., South wall at v=-21.77 has exterior facing -v, interior at +t -> t = +0.42.
          North wall at v=+28.94 has exterior facing +v, interior at -t -> t = -0.42.
          West wall at u=-27.88 has exterior facing -u, interior at +t -> t = +0.42.
          East wall at u=+27.85 has exterior facing +u, interior at -t -> t = -0.42.
        `openings` is a list of (oa, ob, za, zb) intervals strictly inside [s0, s1] x [z0, z1].
        Uses exact grid decomposition so there is ZERO z-fighting and 100% clean punched holes!
        """
        if reveal_mat is None:
            reveal_mat = ext_mat
        s_cuts = sorted(set([s0, s1] + [x for o in openings for x in (max(s0, o[0]), min(s1, o[1]))]))
        z_cuts = sorted(set([z0, z1] + [z for o in openings for z in (max(z0, o[2]), min(z1, o[3]))]))

        def is_hole(sa, sb, za, zb):
            sm = 0.5 * (sa + sb)
            zm = 0.5 * (za + zb)
            for oa, ob, oza, ozb in openings:
                if oa + 1e-4 < sm < ob - 1e-4 and oza + 1e-4 < zm < ozb - 1e-4:
                    return True
            return False

        # Determine exterior/interior face keys for box
        c0 = min(coord_ext, coord_ext + t)
        c1 = max(coord_ext, coord_ext + t)
        if axis == 'u':
            ext_key = '-v' if t > 0 else '+v'
            int_key = '+v' if t > 0 else '-v'
        else:
            ext_key = '-u' if t > 0 else '+u'
            int_key = '+u' if t > 0 else '-u'
        fm = {ext_key: ext_mat, int_key: int_mat}

        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4:
                    continue
                if is_hole(sa, sb, za, zb):
                    continue
                if axis == 'u':
                    self.add_box(sa, sb, c0, c1, za, zb, reveal_mat, fm)
                else:
                    self.add_box(c0, c1, sa, sb, za, zb, reveal_mat, fm)

    def add_window_assembly(self, axis, coord_ext, t, s0, s1, z0, z1,
                            frame_mat, glass_mat, stone_mat,
                            cols=2, transom_frac=0.72, sill=True, lintel=False,
                            stone_surround=False, opaque_transom=False, spandrel_mat=None,
                            arched_transom=False, int_plaster_mat=None, int_stool_mat=None):
        """Add a recessed 3D window with exterior sill/surround, frame, mullions,
        smooth segmental arch head (if arched_transom), clear glass, AND painted
        plaster interior reveal liners + finished window stool (ZERO exposed red brick inside!).
        """
        sgn = 1.0 if t > 0 else -1.0
        cf_out = coord_ext + sgn * 0.14
        cf_in = coord_ext + sgn * 0.27
        ca, cb = min(cf_out, cf_in), max(cf_out, cf_in)
        cg = coord_ext + sgn * 0.205
        ga, gb = cg - 0.008, cg + 0.008

        def box_uv(sa, sb, pa, pb, za, zb, mat):
            if axis == 'u':
                self.add_box(sa, sb, min(pa, pb), max(pa, pb), za, zb, mat)
            else:
                self.add_box(min(pa, pb), max(pa, pb), sa, sb, za, zb, mat)

        fw = 0.062
        mw = 0.044
        # Outer perimeter frame
        box_uv(s0, s1, ca, cb, z0, z0 + fw, frame_mat)
        box_uv(s0, s1, ca, cb, z1 - fw, z1, frame_mat)
        box_uv(s0, s0 + fw, ca, cb, z0 + fw, z1 - fw, frame_mat)
        box_uv(s1 - fw, s1, ca, cb, z0 + fw, z1 - fw, frame_mat)

        # Horizontal transom / meeting rail
        zt = z0 + (z1 - z0) * transom_frac if transom_frac else None
        if zt:
            box_uv(s0 + fw, s1 - fw, ca, cb, zt - mw * 0.65, zt + mw * 0.65, frame_mat)

        # Vertical mullions
        span = s1 - s0
        for c in range(1, cols):
            sm = s0 + span * c / cols
            box_uv(sm - mw * 0.5, sm + mw * 0.5, ca, cb, z0 + fw, z1 - fw, frame_mat)

        # Smooth 16-segment curved segmental-arch transom head for the 5 monumental South 2F gallery windows!
        if arched_transom:
            n_seg = 16
            smid = 0.5 * (s0 + s1)
            half_s = max(0.01, 0.5 * (s1 - s0) - fw)
            arch_rise = 0.24
            for k in range(n_seg):
                ta = s0 + fw + (s1 - s0 - 2 * fw) * k / n_seg
                tb = s0 + fw + (s1 - s0 - 2 * fw) * (k + 1) / n_seg
                fa = (ta - smid) / half_s
                fb = (tb - smid) / half_s
                za_a = z1 - fw - arch_rise * (fa * fa)
                zb_a = z1 - fw - arch_rise * (fb * fb)
                # Smooth curved spandrel corner fill above the arch curve + crisp curved bronze arch rib
                if axis == 'u':
                    self.add_quad_uvz((ta, ca, za_a), (tb, ca, zb_a), (tb, ca, z1 - fw), (ta, ca, z1 - fw), frame_mat)
                    self.add_quad_uvz((tb, cb, zb_a), (ta, cb, za_a), (ta, cb, z1 - fw), (tb, cb, z1 - fw), frame_mat)
                    self.add_quad_uvz((ta, ca, za_a), (tb, ca, zb_a), (tb, cb, zb_a), (ta, cb, za_a), frame_mat)
                    self.add_tube_segment((ta, 0.5 * (ca + cb), za_a - 0.02), (tb, 0.5 * (ca + cb), zb_a - 0.02), 0.032, frame_mat, segs=8)
                else:
                    self.add_quad_uvz((ca, ta, za_a), (ca, tb, zb_a), (ca, tb, z1 - fw), (ca, ta, z1 - fw), frame_mat)
                    self.add_quad_uvz((cb, tb, zb_a), (cb, ta, za_a), (cb, ta, z1 - fw), (cb, tb, z1 - fw), frame_mat)
                    self.add_quad_uvz((ca, ta, za_a), (ca, tb, zb_a), (cb, tb, zb_a), (cb, ta, za_a), frame_mat)
                    self.add_tube_segment((0.5 * (ca + cb), ta, za_a - 0.02), (0.5 * (ca + cb), tb, zb_a - 0.02), 0.032, frame_mat, segs=8)

        # Glass pane(s)
        if opaque_transom and zt and spandrel_mat:
            box_uv(s0 + fw, s1 - fw, ga, gb, z0 + fw, zt - mw * 0.5, glass_mat)
            box_uv(s0 + fw, s1 - fw, ga, gb, zt + mw * 0.5, z1 - fw, spandrel_mat)
        else:
            box_uv(s0 + fw, s1 - fw, ga, gb, z0 + fw, z1 - fw, glass_mat)

        # Finished interior painted-plaster reveal liners + interior window stool (ZERO raw exterior brick inside!)
        if int_plaster_mat is not None:
            c_int = coord_ext + t
            r_in0 = cf_in
            r_in1 = c_int + sgn * 0.008  # slightly flush with interior plaster face
            lt = 0.022
            # Left & right interior plaster jamb liners + head liner
            box_uv(s0 - 0.002, s0 + lt, r_in0, r_in1, z0, z1, int_plaster_mat)
            box_uv(s1 - lt, s1 + 0.002, r_in0, r_in1, z0, z1, int_plaster_mat)
            box_uv(s0, s1, r_in0, r_in1, z1 - lt, z1 + 0.002, int_plaster_mat)
            # Finished interior window stool (limestone/oak) projecting cleanly 3cm into the room
            st_mat = int_stool_mat or stone_mat
            box_uv(s0 - 0.04, s1 + 0.04, r_in0, c_int + sgn * 0.035, z0 - 0.015, z0 + 0.028, st_mat)

        # Projecting exterior limestone sill
        if sill:
            sill_out = coord_ext - sgn * 0.075
            sill_in = coord_ext + sgn * 0.22
            box_uv(s0 - 0.06, s1 + 0.06, sill_out, sill_in, z0 - 0.11, z0 + 0.01, stone_mat)

        if lintel and not stone_surround:
            lin_out = coord_ext - sgn * 0.04
            lin_in = coord_ext + sgn * 0.18
            box_uv(s0 - 0.06, s1 + 0.06, lin_out, lin_in, z1, z1 + 0.18, stone_mat)

        if stone_surround:
            sr_out = coord_ext - sgn * 0.055
            sr_in = coord_ext + sgn * 0.20
            bw = 0.22
            box_uv(s0 - bw, s1 + bw, sr_out, sr_in, z1, z1 + bw * 1.15, stone_mat)
            box_uv(s0 - bw, s0 + 0.01, sr_out, sr_in, z0 - 0.12, z1, stone_mat)
            box_uv(s1 - 0.01, s1 + bw, sr_out, sr_in, z0 - 0.12, z1, stone_mat)
            box_uv(s0 - bw, s1 + bw, sr_out, sr_in, z0 - 0.14, z0 + 0.01, stone_mat)

    def add_louver_grille(self, axis, coord_ext, t, s0, s1, z0, z1, frame_mat, stone_mat):
        """Basement dark horizontal ventilation grille with limestone surround."""
        sgn = 1.0 if t > 0 else -1.0
        def box_uv(sa, sb, pa, pb, za, zb, mat):
            if axis == 'u':
                self.add_box(sa, sb, min(pa, pb), max(pa, pb), za, zb, mat)
            else:
                self.add_box(min(pa, pb), max(pa, pb), sa, sb, za, zb, mat)
        # Limestone surround
        box_uv(s0 - 0.18, s1 + 0.18, coord_ext - sgn * 0.05, coord_ext + sgn * 0.18, z1, z1 + 0.18, stone_mat)
        box_uv(s0 - 0.18, s0, coord_ext - sgn * 0.05, coord_ext + sgn * 0.18, z0, z1, stone_mat)
        box_uv(s1, s1 + 0.18, coord_ext - sgn * 0.05, coord_ext + sgn * 0.18, z0, z1, stone_mat)
        # Backing & louvers
        box_uv(s0, s1, coord_ext + sgn * 0.22, coord_ext + sgn * 0.30, z0, z1, frame_mat)
        n_blades = max(6, int((z1 - z0) / 0.11))
        for k in range(n_blades):
            zk = z0 + (z1 - z0) * (k + 0.5) / n_blades
            box_uv(s0 + 0.04, s1 - 0.04, coord_ext + sgn * 0.10, coord_ext + sgn * 0.22, zk - 0.025, zk + 0.025, frame_mat)

    def build(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        self.col.objects.link(ob)
        if self.root is not None:
            ob.parent = self.root
        for m in self.mats:
            me.materials.append(m)
        return ob


# ---------------------------------------------------------------------------
# Furniture & Interior Component Helpers
# ---------------------------------------------------------------------------
def add_ergo_chair(mb, cu, cv, z, facing, metal_mat, seat_mat):
    """Realistic 5-caster ergonomic swivel chair with armrests & contoured lumbar backrest."""
    # 5-star wheel base
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0 + 0.2
        ex, ey = cu + 0.25 * math.cos(ang), cv + 0.25 * math.sin(ang)
        mb.add_tube_segment((cu, cv, z + 0.08), (ex, ey, z + 0.05), 0.018, metal_mat, segs=6)
        mb.add_cylinder(ex, ey, z, z + 0.05, 0.026, 0.026, metal_mat, segs=8)
    # Pneumatic gas lift cylinder
    mb.add_cylinder(cu, cv, z + 0.07, z + 0.43, 0.028, 0.024, metal_mat, segs=10)
    # Sculpted seat cushion (beveled lower + padded upper)
    mb.add_box(cu - 0.23, cu + 0.23, cv - 0.22, cv + 0.22, z + 0.42, z + 0.45, metal_mat)
    mb.add_box(cu - 0.24, cu + 0.24, cv - 0.23, cv + 0.23, z + 0.45, z + 0.50, seat_mat)
    # Curved lumbar spine + armrests oriented to facing direction
    if facing in ('N', 'S'):
        sgn = -1.0 if facing == 'N' else 1.0  # backrest is behind sitter
        bv = cv + sgn * 0.21
        mb.add_tube_segment((cu, cv + sgn * 0.14, z + 0.44), (cu, bv + sgn * 0.03, z + 0.68), 0.020, metal_mat, segs=8)
        mb.add_box(cu - 0.22, cu + 0.22, bv - 0.035, bv + 0.035, z + 0.54, z + 0.94, seat_mat)
        # Armrests
        for su in (-0.23, 0.23):
            mb.add_box(cu + su - 0.018, cu + su + 0.018, cv - 0.04, cv + 0.04, z + 0.45, z + 0.66, metal_mat)
            mb.add_box(cu + su - 0.03, cu + su + 0.03, cv - 0.16, cv + 0.16, z + 0.65, z + 0.68, seat_mat)
    else:
        sgn = -1.0 if facing == 'E' else 1.0
        bu = cu + sgn * 0.21
        mb.add_tube_segment((cu + sgn * 0.14, cv, z + 0.44), (bu + sgn * 0.03, cv, z + 0.68), 0.020, metal_mat, segs=8)
        mb.add_box(bu - 0.035, bu + 0.035, cv - 0.22, cv + 0.22, z + 0.54, z + 0.94, seat_mat)
        for sv in (-0.23, 0.23):
            mb.add_box(cu - 0.04, cu + 0.04, cv + sv - 0.018, cv + sv + 0.018, z + 0.45, z + 0.66, metal_mat)
            mb.add_box(cu - 0.16, cu + 0.16, cv + sv - 0.03, cv + sv + 0.03, z + 0.65, z + 0.68, seat_mat)


def add_desk_chair_set(mb, u, v, z, rot_dir, wood_mat, metal_mat, seat_mat, monitor_mat=None, width=1.4, depth=0.7):
    """Add an office or computer-lab desk + 5-caster ergonomic chair + sleek PC monitor, keyboard & mouse."""
    if rot_dir in ('N', 'S'):
        u0, u1 = u - width * 0.5, u + width * 0.5
        v0, v1 = v - depth * 0.5, v + depth * 0.5
        mb.add_box(u0, u1, v0, v1, z + 0.72, z + 0.76, wood_mat)
        mb.add_box(u0 + 0.04, u0 + 0.42, v0 + 0.05, v1 - 0.05, z, z + 0.72, wood_mat)
        mb.add_box(u1 - 0.08, u1 - 0.03, v0 + 0.06, v1 - 0.06, z, z + 0.72, metal_mat)
        cv = v - depth * 0.5 - 0.34 if rot_dir == 'N' else v + depth * 0.5 + 0.34
        add_ergo_chair(mb, u, cv, z, rot_dir, metal_mat, seat_mat)
        if monitor_mat:
            sgn = 1.0 if rot_dir == 'N' else -1.0
            mv = v + sgn * depth * 0.22
            # Sleek thin monitor base plate, slender neck & thin bezel
            mb.add_box(u - 0.14, u + 0.14, mv - 0.09, mv + 0.09, z + 0.76, z + 0.778, metal_mat)
            mb.add_box(u - 0.025, u + 0.025, mv - 0.018, mv + 0.018, z + 0.778, z + 0.90, metal_mat)
            mb.add_box(u - 0.27, u + 0.27, mv - 0.016, mv + 0.016, z + 0.88, z + 1.21, metal_mat)
            mb.add_box(u - 0.25, u + 0.25, mv - 0.020, mv + 0.020, z + 0.90, z + 1.19, monitor_mat)
            # Keyboard & mouse in front of monitor
            kv = v - sgn * depth * 0.16
            mb.add_box(u - 0.22, u + 0.16, kv - 0.075, kv + 0.075, z + 0.76, z + 0.782, metal_mat)
            mb.add_box(u + 0.24, u + 0.31, kv - 0.05, kv + 0.05, z + 0.76, z + 0.785, metal_mat)
    else:
        u0, u1 = u - depth * 0.5, u + depth * 0.5
        v0, v1 = v - width * 0.5, v + width * 0.5
        mb.add_box(u0, u1, v0, v1, z + 0.72, z + 0.76, wood_mat)
        mb.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.04, v0 + 0.42, z, z + 0.72, wood_mat)
        mb.add_box(u0 + 0.06, u1 - 0.06, v1 - 0.08, v1 - 0.03, z, z + 0.72, metal_mat)
        cu = u - depth * 0.5 - 0.34 if rot_dir == 'E' else u + depth * 0.5 + 0.34
        add_ergo_chair(mb, cu, v, z, rot_dir, metal_mat, seat_mat)
        if monitor_mat:
            sgn = 1.0 if rot_dir == 'E' else -1.0
            mu = u + sgn * depth * 0.22
            mb.add_box(mu - 0.09, mu + 0.09, v - 0.14, v + 0.14, z + 0.76, z + 0.778, metal_mat)
            mb.add_box(mu - 0.018, mu + 0.018, v - 0.025, v + 0.025, z + 0.778, z + 0.90, metal_mat)
            mb.add_box(mu - 0.016, mu + 0.016, v - 0.27, v + 0.27, z + 0.88, z + 1.21, metal_mat)
            mb.add_box(mu - 0.020, mu + 0.020, v - 0.25, v + 0.25, z + 0.90, z + 1.19, monitor_mat)
            ku = u - sgn * depth * 0.16
            mb.add_box(ku - 0.075, ku + 0.075, v - 0.22, v + 0.16, z + 0.76, z + 0.782, metal_mat)
            mb.add_box(ku - 0.05, ku + 0.05, v + 0.24, v + 0.31, z + 0.76, z + 0.785, metal_mat)


def add_bookcase(mb, u0, u1, v0, v1, z, wood_mat, book_mats, face_dir='-u'):
    """Add an open-front 5-shelf academic bookcase with varied organic book widths, heights & breaks."""
    t_b = 0.035
    if face_dir == '-u':
        mb.add_box(u1 - t_b, u1, v0, v1, z, z + 1.95, wood_mat)
        mb.add_box(u0, u1, v0, v0 + t_b, z, z + 1.95, wood_mat)
        mb.add_box(u0, u1, v1 - t_b, v1, z, z + 1.95, wood_mat)
    elif face_dir == '+u':
        mb.add_box(u0, u0 + t_b, v0, v1, z, z + 1.95, wood_mat)
        mb.add_box(u0, u1, v0, v0 + t_b, z, z + 1.95, wood_mat)
        mb.add_box(u0, u1, v1 - t_b, v1, z, z + 1.95, wood_mat)
    else:
        mb.add_box(u0, u1, v0, v0 + t_b, z, z + 1.95, wood_mat)
        mb.add_box(u0, u0 + t_b, v0, v1, z, z + 1.95, wood_mat)
        mb.add_box(u1 - t_b, u1, v0, v1, z, z + 1.95, wood_mat)
    mb.add_box(u0, u1, v0, v1, z + 1.92, z + 1.96, wood_mat)
    along_u = (u1 - u0) >= (v1 - v0)
    widths = [0.042, 0.058, 0.035, 0.068, 0.048, 0.032, 0.055, 0.044]
    heights = [0.22, 0.27, 0.19, 0.29, 0.24, 0.26, 0.21, 0.28]
    for k in range(5):
        zs = z + 0.10 + k * 0.36
        mb.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, zs, zs + 0.03, wood_mat)
        s_start = (u0 if along_u else v0) + 0.06
        s_end = (u1 if along_u else v1) - 0.06
        cur = s_start
        b = 0
        while cur + 0.07 < s_end:
            idx = (k * 7 + b * 3) % len(widths)
            # Occasional organic bookend gap
            if (k * 5 + b) % 9 == 4:
                cur += 0.11
                b += 1
                continue
            bw = widths[idx]
            bh = heights[(k * 3 + b * 5) % len(heights)]
            bd_off = 0.02 + ((k + b) % 3) * 0.018
            if along_u:
                mb.add_box(cur, cur + bw, v0 + 0.04, v1 - bd_off, zs + 0.03, zs + 0.03 + bh, book_mats[(k * 2 + b) % len(book_mats)])
            else:
                ua_b = u0 + bd_off if face_dir == '-u' else u0 + 0.04
                ub_b = u1 - 0.04 if face_dir == '-u' else u1 - bd_off
                mb.add_box(ua_b, ub_b, cur, cur + bw, zs + 0.03, zs + 0.03 + bh, book_mats[(k * 2 + b) % len(book_mats)])
            cur += bw + 0.008
            b += 1


def add_sculpted_sofa(mb, u0, u1, v0, v1, z, fabric_mat, wood_mat):
    """3-cushion academic lounge sofa with armrests, base rail, cushions & tapered walnut legs."""
    # 4 tapered walnut legs
    for lu in (u0 + 0.10, u1 - 0.10):
        for lv in (v0 + 0.10, v1 - 0.10):
            mb.add_cylinder(lu, lv, z, z + 0.14, 0.022, 0.032, wood_mat, segs=10)
    # Wood base rail + seat deck
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z + 0.14, z + 0.22, wood_mat)
    mb.add_box(u0, u1, v0, v1, z + 0.22, z + 0.34, fabric_mat)
    # Padded left & right armrests
    mb.add_box(u0, u0 + 0.18, v0, v1, z + 0.22, z + 0.66, fabric_mat)
    mb.add_box(u1 - 0.18, u1, v0, v1, z + 0.22, z + 0.66, fabric_mat)
    # Rear backrest frame (at south side v0..v0+0.18 facing north +v)
    mb.add_box(u0, u1, v0, v0 + 0.16, z + 0.22, z + 0.84, fabric_mat)
    # 3 distinct seat cushions & 3 plush back cushions with crisp seams!
    inner_w = (u1 - u0) - 0.38
    cw = inner_w / 3.0
    for c in range(3):
        ca = u0 + 0.19 + c * cw + 0.015
        cb = u0 + 0.19 + (c + 1) * cw - 0.015
        mb.add_box(ca, cb, v0 + 0.17, v1 + 0.02, z + 0.34, z + 0.47, fabric_mat)
        mb.add_box(ca, cb, v0 + 0.16, v0 + 0.33, z + 0.47, z + 0.89, fabric_mat)


def add_restroom_suite(mb, u0, u1, v0, v1, z_flr, z_clg, tile_mat, stone_mat, alum_mat, stall_mat, porcelain_mat):
    """Populate a restroom with tile floor, 3 stalls w/ doors, toilets, granite vanity, sinks & mirror."""
    mb.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, z_flr, z_flr + 0.018, tile_mat)
    # Vanity counter, sinks & wall mirror along West wall (u0..u0+0.62)
    mb.add_box(u0 + 0.06, u0 + 0.66, v0 + 0.8, v1 - 0.8, z_flr + 0.78, z_flr + 0.86, stone_mat)
    mb.add_box(u0 + 0.06, u0 + 0.60, v0 + 0.85, v1 - 0.85, z_flr + 0.66, z_flr + 0.78, alum_mat)
    mb.add_box(u0 + 0.06, u0 + 0.10, v0 + 0.9, v1 - 0.9, z_flr + 1.08, z_flr + 2.08, alum_mat)
    # 3 Toilet stalls along East wall (u1-1.35..u1-0.06)
    n_st = max(2, min(3, int((v1 - v0 - 1.0) / 1.15)))
    sv_step = (v1 - v0 - 0.8) / n_st
    for k in range(n_st):
        sva = v0 + 0.4 + k * sv_step
        svb = sva + sv_step
        # Divider panels & front stall door
        if k > 0:
            mb.add_box(u1 - 1.35, u1 - 0.06, sva - 0.02, sva + 0.02, z_flr + 0.28, z_flr + 1.85, stall_mat)
        mb.add_box(u1 - 1.38, u1 - 1.34, sva + 0.05, svb - 0.05, z_flr + 0.28, z_flr + 1.85, stall_mat)
        # Toilet fixture
        tvm = 0.5 * (sva + svb)
        mb.add_box(u1 - 0.34, u1 - 0.08, tvm - 0.20, tvm + 0.20, z_flr + 0.40, z_flr + 0.80, porcelain_mat)
        mb.add_cylinder(u1 - 0.44, tvm, z_flr, z_flr + 0.42, 0.16, 0.20, porcelain_mat, segs=12)


def add_conference_table(mb, uc, vc, z, w_u, w_v, wood_mat, metal_mat, seat_mat):
    """Conference / collaboration table with surrounding chairs."""
    mb.add_box(uc - w_u * 0.5, uc + w_u * 0.5, vc - w_v * 0.5, vc + w_v * 0.5, z + 0.73, z + 0.78, wood_mat)
    for su in (-0.32, 0.32):
        mb.add_box(uc + su * w_u - 0.08, uc + su * w_u + 0.08, vc - w_v * 0.3, vc + w_v * 0.3, z, z + 0.73, metal_mat)
    # Chairs on long sides
    if w_u >= w_v:
        n_c = max(2, int(w_u / 0.9))
        for i in range(n_c):
            cu = uc - w_u * 0.42 + (w_u * 0.84) * (i / max(1, n_c - 1)) if n_c > 1 else uc
            for sgn in (-1, 1):
                cv = vc + sgn * (w_v * 0.5 + 0.28)
                mb.add_box(cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, z + 0.43, z + 0.48, seat_mat)
                mb.add_cylinder(cu, cv, z, z + 0.43, 0.025, 0.025, metal_mat, segs=8)
                bv = cv + sgn * 0.18
                mb.add_box(cu - 0.20, cu + 0.20, bv - 0.025, bv + 0.025, z + 0.48, z + 0.88, seat_mat)
    else:
        n_c = max(2, int(w_v / 0.9))
        for i in range(n_c):
            cv = vc - w_v * 0.42 + (w_v * 0.84) * (i / max(1, n_c - 1)) if n_c > 1 else vc
            for sgn in (-1, 1):
                cu = uc + sgn * (w_u * 0.5 + 0.28)
                mb.add_box(cu - 0.20, cu + 0.20, cv - 0.21, cv + 0.21, z + 0.43, z + 0.48, seat_mat)
                mb.add_cylinder(cu, cv, z, z + 0.43, 0.025, 0.025, metal_mat, segs=8)
                bu = cu + sgn * 0.18
                mb.add_box(bu - 0.025, bu + 0.025, cv - 0.20, cv + 0.20, z + 0.48, z + 0.88, seat_mat)


def add_bench(mb, u0, u1, v0, v1, z, wood_mat, metal_mat):
    mb.add_box(u0, u1, v0, v1, z + 0.44, z + 0.50, wood_mat)
    if (u1 - u0) >= (v1 - v0):
        mb.add_box(u0 + 0.12, u0 + 0.20, v0 + 0.04, v1 - 0.04, z, z + 0.44, metal_mat)
        mb.add_box(u1 - 0.20, u1 - 0.12, v0 + 0.04, v1 - 0.04, z, z + 0.44, metal_mat)
    else:
        mb.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.12, v0 + 0.20, z, z + 0.44, metal_mat)
        mb.add_box(u0 + 0.04, u1 - 0.04, v1 - 0.20, v1 - 0.12, z, z + 0.44, metal_mat)


def add_interior_door(mb, axis, coord, s_center, z_flr, wood_mat, frame_mat, glass_mat, width=1.02, height=2.22):
    """Detailed oak interior door with frame, glass vision panel, and brass lever."""
    s0, s1 = s_center - width * 0.5, s_center + width * 0.5
    def bx(sa, sb, pa, pb, za, zb, mat):
        if axis == 'u':
            mb.add_box(sa, sb, pa, pb, za, zb, mat)
        else:
            mb.add_box(pa, pb, sa, sb, za, zb, mat)
    # Frame
    bx(s0 - 0.05, s0, coord - 0.10, coord + 0.10, z_flr, z_flr + height + 0.05, frame_mat)
    bx(s1, s1 + 0.05, coord - 0.10, coord + 0.10, z_flr, z_flr + height + 0.05, frame_mat)
    bx(s0 - 0.05, s1 + 0.05, coord - 0.10, coord + 0.10, z_flr + height, z_flr + height + 0.06, frame_mat)
    # Slightly ajar or closed door leaf with upper glass lite
    bx(s0 + 0.01, s1 - 0.01, coord - 0.025, coord + 0.025, z_flr + 0.01, z_flr + 1.15, wood_mat)
    bx(s0 + 0.01, s0 + 0.18, coord - 0.025, coord + 0.025, z_flr + 1.15, z_flr + height - 0.02, wood_mat)
    bx(s1 - 0.18, s1 - 0.01, coord - 0.025, coord + 0.025, z_flr + 1.15, z_flr + height - 0.02, wood_mat)
    bx(s0 + 0.18, s1 - 0.18, coord - 0.025, coord + 0.025, z_flr + height - 0.18, z_flr + height - 0.02, wood_mat)
    bx(s0 + 0.18, s1 - 0.18, coord - 0.008, coord + 0.008, z_flr + 1.15, z_flr + height - 0.18, glass_mat)
    # Handle
    bx(s1 - 0.15, s1 - 0.04, coord - 0.06, coord + 0.06, z_flr + 1.00, z_flr + 1.05, frame_mat)


def add_partition(mb, axis, coord, s0, s1, z0, z1, wall_mat, trim_mat, door_centers=None, door_w=1.05, door_h=2.22,
                  wood_mat=None, glass_mat=None):
    """Interior partition wall with clean punched doorways, baseboards, and door leaves."""
    doors = sorted(door_centers or [])
    openings = [(d - door_w * 0.5, d + door_w * 0.5, z0, z0 + door_h) for d in doors]
    mb.add_wall_with_openings(axis, coord - PART_T * 0.5, PART_T, s0, s1, z0, z1, openings,
                              wall_mat, wall_mat, wall_mat)
    # Baseboards on both sides (skip door openings)
    segs = []
    cur = s0
    for d in doors:
        da, db = d - door_w * 0.5, d + door_w * 0.5
        if da > cur:
            segs.append((cur, da))
        cur = db
    if cur < s1:
        segs.append((cur, s1))
    for sa, sb in segs:
        if axis == 'u':
            mb.add_box(sa, sb, coord - PART_T * 0.5 - 0.015, coord + PART_T * 0.5 + 0.015, z0, z0 + 0.13, trim_mat)
        else:
            mb.add_box(coord - PART_T * 0.5 - 0.015, coord + PART_T * 0.5 + 0.015, sa, sb, z0, z0 + 0.13, trim_mat)
    if wood_mat and glass_mat:
        for d in doors:
            add_interior_door(mb, axis, coord, d, z0, wood_mat, trim_mat, glass_mat, door_w - 0.04, door_h - 0.02)


def add_switchback_stair(mb, u0, u1, v0, v1, z_bot, z_top, orient, tread_mat, rail_mat):
    """Build a realistic walkable switchback staircase with treads, mid-landing, stringers & rails.
    orient='EW' -> runs along u (east-west); orient='NS' -> runs along v (north-south).
    """
    z_mid = 0.5 * (z_bot + z_top)
    n_steps = 11
    if orient == 'EW':
        vm = 0.5 * (v0 + v1)
        land_w = 1.25
        u_run0 = u0 + land_w
        u_run1 = u1 - 0.25
        # Mid landing at u0..u_run0
        mb.add_box(u0, u_run0, v0, v1, z_mid - 0.16, z_mid, tread_mat)
        # Lower flight (south half v0..vm-0.08): rises from u_run1 -> u_run0
        du = (u_run1 - u_run0) / n_steps
        dz = (z_mid - z_bot) / n_steps
        for k in range(n_steps):
            ua = u_run1 - (k + 1) * du
            ub = u_run1 - k * du
            zk = z_bot + (k + 1) * dz
            mb.add_box(ua, ub, v0 + 0.05, vm - 0.06, zk - dz - 0.08, zk, tread_mat)
        # Upper flight (north half vm+0.08..v1): rises from u_run0 -> u_run1
        for k in range(n_steps):
            ua = u_run0 + k * du
            ub = u_run0 + (k + 1) * du
            zk = z_mid + (k + 1) * dz
            mb.add_box(ua, ub, vm + 0.06, v1 - 0.05, zk - dz - 0.08, zk, tread_mat)
        # Center handrail & landing rail
        mb.add_box(u_run0, u_run1, vm - 0.03, vm + 0.03, z_bot + 0.85, z_top + 0.92, rail_mat)
        mb.add_box(u0, u_run0, vm - 0.03, vm + 0.03, z_mid, z_mid + 0.95, rail_mat)
    else:
        um = 0.5 * (u0 + u1)
        land_d = 1.35
        v_run0 = v0 + 0.25
        v_run1 = v1 - land_d
        # Mid landing at north end (right against the tall 2-story NE stairwell windows!)
        mb.add_box(u0, u1, v_run1, v1, z_mid - 0.16, z_mid, tread_mat)
        dv = (v_run1 - v_run0) / n_steps
        dz = (z_mid - z_bot) / n_steps
        # Lower flight (west half): rises south -> north
        for k in range(n_steps):
            va = v_run0 + k * dv
            vb = v_run0 + (k + 1) * dv
            zk = z_bot + (k + 1) * dz
            mb.add_box(u0 + 0.05, um - 0.06, va, vb, zk - dz - 0.08, zk, tread_mat)
        # Upper flight (east half): rises north -> south
        for k in range(n_steps):
            va = v_run1 - (k + 1) * dv
            vb = v_run1 - k * dv
            zk = z_mid + (k + 1) * dz
            mb.add_box(um + 0.06, u1 - 0.05, va, vb, zk - dz - 0.08, zk, tread_mat)
        # Handrails
        for k in range(0, n_steps, 3):
            va = v_run0 + k * dv
            zk = z_bot + k * dz
            mb.add_box(um - 0.03, um + 0.03, va, va + 0.05, zk, zk + 0.92, rail_mat)
        mb.add_box(um - 0.03, um + 0.03, v_run0, v_run1, z_mid + 0.85, z_mid + 0.92, rail_mat)


# ---------------------------------------------------------------------------
# Main Build Procedure
# ---------------------------------------------------------------------------
def build_stanley_coulter():
    blend_abs = os.path.abspath(BLEND_REL)
    fp_abs = os.path.abspath(FOOTPRINT_REL)
    with open(fp_abs, "r") as f:
        fp_data = json.load(f)
    ring_ll = fp_data["features"][0]["geometry"]["rings"][0][:-1]
    gis_local_xy = [
        (
            (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ORIGIN_X,
            (lat - 40.4274) * 111040.0 - ORIGIN_Y,
        )
        for lon, lat in ring_ll
    ]
    # Ensure CCW winding for GIS polygon
    area2 = sum(gis_local_xy[i][0] * gis_local_xy[(i + 1) % len(gis_local_xy)][1] -
                gis_local_xy[(i + 1) % len(gis_local_xy)][0] * gis_local_xy[i][1]
                for i in range(len(gis_local_xy)))
    if area2 < 0:
        gis_local_xy.reverse()

    # Open existing blend to preserve scene structure & AssetRoot, clean out stale objects
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    sc = bpy.context.scene

    # Remove all old objects and stray archive collections
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images,
                bpy.data.cameras, bpy.data.lights, bpy.data.fonts):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    # Create clean exported collection hierarchy
    asset_col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(asset_col)

    sub_cols = {}
    for cname in ("SC_Exterior", "SC_Roof", "SC_Interior_Basement",
                  "SC_Interior_Floor1", "SC_Interior_Floor2",
                  "SC_Interior_Circulation", "SC_Interior_Lighting"):
        c = bpy.data.collections.new(cname)
        asset_col.children.link(c)
        sub_cols[cname] = c

    # Create identity AssetRoot empty
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    asset_col.objects.link(root)

    # -----------------------------------------------------------------------
    # Create All PBR Materials
    # -----------------------------------------------------------------------
    M = {
        "brick_17": make_brick_mat("SC_Brick_1917", (0.175, 0.045, 0.028), (0.31, 0.28, 0.24), var=0.18),
        "brick_94": make_brick_mat("SC_Brick_1994", (0.165, 0.042, 0.026), (0.30, 0.27, 0.24), var=0.14),
        "limestone": make_limestone_mat("SC_Indiana_Limestone", (0.69, 0.64, 0.54), rough=0.70),
        "limestone_dark": make_limestone_mat("SC_Limestone_Carved", (0.54, 0.49, 0.41), rough=0.78),
        "cmu": make_limestone_mat("SC_CMU_Block", (0.64, 0.63, 0.60), rough=0.85),
        "concrete": make_limestone_mat("SC_Concrete", (0.56, 0.55, 0.52), rough=0.82),
        "frame_dark": make_plain_mat("SC_Frame_DarkBronze", (0.055, 0.050, 0.046), rough=0.35, metal=0.55),
        "frame_north": make_plain_mat("SC_Frame_NorthBronzeSage", (0.31, 0.32, 0.24), rough=0.40, metal=0.45),
        "alum": make_plain_mat("SC_Brushed_Aluminum", (0.70, 0.72, 0.74), rough=0.28, metal=0.85),
        "black_iron": make_plain_mat("SC_Black_Iron", (0.045, 0.045, 0.048), rough=0.42, metal=0.75),
        "brass": make_plain_mat("SC_Brass", (0.72, 0.56, 0.24), rough=0.25, metal=0.88),
        "yellow_bollard": make_plain_mat("SC_Safety_Yellow", (0.85, 0.65, 0.05), rough=0.40, metal=0.2),
        "eave_dark": make_plain_mat("SC_Eave_DarkBrown", (0.075, 0.054, 0.040), rough=0.72, metal=0.05),
        "glass": make_arch_glass_mat("SC_Architectural_Glass", (0.90, 0.94, 0.97), rough=0.02, fresnel_blend=0.14),
        "glass_frost": make_frosted_glass_mat("SC_Frosted_Glass", (0.82, 0.86, 0.88)),
        "spandrel": make_plain_mat("SC_Spandrel_Dark", (0.09, 0.10, 0.11), rough=0.18, metal=0.2),
        "roof_tile": make_roof_tile_mat("SC_Terracotta_RoofTile", (0.26, 0.105, 0.068), rough=0.72),
        "roof_flat": make_limestone_mat("SC_Flat_Roof_Membrane", (0.43, 0.43, 0.42), rough=0.86),
        "penthouse": make_plain_mat("SC_Penthouse_WhiteMetal", (0.82, 0.83, 0.82), rough=0.45, metal=0.22),
        "courtyard_pave": make_limestone_mat("SC_Courtyard_Paving", (0.50, 0.49, 0.46), rough=0.80),
        "greenery": make_turf_mat("SC_Courtyard_Planting"),
        "shrub": make_carpet_mat("SC_Courtyard_Shrub", (0.07, 0.16, 0.055), rough=0.94),
        "mulch": make_carpet_mat("SC_Courtyard_Mulch", (0.13, 0.085, 0.055), rough=0.95),
        "porcelain": make_plain_mat("SC_Int_Porcelain", (0.94, 0.94, 0.93), rough=0.14),
        "stall_div": make_plain_mat("SC_Int_Stall_Partition", (0.46, 0.48, 0.50), rough=0.42, metal=0.25),
        # Interior finishes
        "plaster": make_plain_mat("SC_Int_Plaster_Cream", (0.86, 0.83, 0.77), rough=0.78),
        "plaster_cool": make_plain_mat("SC_Int_Plaster_LightGray", (0.82, 0.83, 0.82), rough=0.78),
        "terrazzo": make_terrazzo_mat("SC_Int_Terrazzo", (0.73, 0.70, 0.64), rough=0.26),
        "terrazzo_border": make_terrazzo_mat("SC_Int_Terrazzo_Border", (0.36, 0.34, 0.31), rough=0.30),
        "oak": make_wood_mat("SC_Int_Oak_Wood", (0.38, 0.23, 0.115), (0.26, 0.15, 0.072), rough=0.36),
        "walnut": make_wood_mat("SC_Int_Walnut_Wood", (0.20, 0.12, 0.07), (0.13, 0.075, 0.04), rough=0.38),
        "carpet_blue": make_carpet_mat("SC_Int_Carpet_Slate", (0.21, 0.25, 0.31), rough=0.92),
        "carpet_warm": make_carpet_mat("SC_Int_Carpet_WarmGray", (0.35, 0.33, 0.30), rough=0.92),
        "tile_restroom": make_terrazzo_mat("SC_Int_Restroom_Tile", (0.78, 0.79, 0.80), rough=0.22),
        "ceiling": make_acoustic_tile_mat("SC_Int_Acoustic_Ceiling"),
        "led_emit": make_plain_mat("SC_Int_LED_Troffer", (1.0, 0.96, 0.88), rough=0.2, emission=1.8, emit_rgb=(1.0, 0.95, 0.86)),
        "pendant_emit": make_plain_mat("SC_Int_Pendant_Globe", (1.0, 0.92, 0.76), rough=0.25, emission=2.4, emit_rgb=(1.0, 0.90, 0.72)),
        "seat_fabric": make_carpet_mat("SC_Int_Seat_Charcoal", (0.14, 0.15, 0.18), rough=0.88),
        "seat_gold": make_carpet_mat("SC_Int_Seat_PurdueGold", (0.58, 0.44, 0.18), rough=0.82),
        "seat_burgundy": make_carpet_mat("SC_Int_Seat_Burgundy", (0.34, 0.11, 0.12), rough=0.85),
        "whiteboard": make_plain_mat("SC_Int_Whiteboard", (0.93, 0.94, 0.94), rough=0.12),
        "chalkboard": make_plain_mat("SC_Int_Chalkboard", (0.10, 0.19, 0.14), rough=0.72),
        "screen_pc": make_plain_mat("SC_Int_Monitor_Screen", (0.14, 0.22, 0.34), rough=0.15, emission=0.45, emit_rgb=(0.35, 0.55, 0.85)),
        "book_1": make_plain_mat("SC_Book_Navy", (0.10, 0.16, 0.32), rough=0.75),
        "book_2": make_plain_mat("SC_Book_Crimson", (0.42, 0.10, 0.10), rough=0.75),
        "book_3": make_plain_mat("SC_Book_Forest", (0.12, 0.28, 0.16), rough=0.75),
        "book_4": make_plain_mat("SC_Book_Ochre", (0.58, 0.42, 0.14), rough=0.75),
        "hvac_metal": make_plain_mat("SC_HVAC_Steel", (0.55, 0.57, 0.59), rough=0.45, metal=0.65),
    }
    BOOK_MATS = [M["book_1"], M["book_2"], M["book_3"], M["book_4"]]

    # =======================================================================
    # 1. EXACT GIS FOUNDATION PLINTH (IoU ~ 1.0000 against Purdue GIS FID 56)
    # =======================================================================
    mb_plinth = MeshBuilder("SC_Foundation_Limestone_Plinth", sub_cols["SC_Exterior"], root, [M["limestone"]])
    mb_plinth.add_poly_extrude_local(gis_local_xy, -0.20, 0.12, M["limestone"])
    mb_plinth.build()

    # =======================================================================
    # 2. EXTERIOR ENVELOPE — ALL 4 OUTER FACADES + COURTYARD WALLS (PUNCHED!)
    # =======================================================================
    mb_ext = MeshBuilder("SC_Exterior_Masonry_Walls", sub_cols["SC_Exterior"], root,
                         [M["brick_17"], M["brick_94"], M["plaster"], M["limestone"]])
    mb_trim = MeshBuilder("SC_Exterior_Limestone_Trim", sub_cols["SC_Exterior"], root,
                          [M["limestone"], M["limestone_dark"], M["eave_dark"], M["cmu"], M["concrete"]])
    mb_win = MeshBuilder("SC_Exterior_Windows_And_Doors", sub_cols["SC_Exterior"], root,
                         [M["frame_dark"], M["frame_north"], M["glass"], M["glass_frost"],
                          M["spandrel"], M["alum"], M["black_iron"], M["limestone"], M["brass"],
                          M["plaster"], M["oak"]])

    def add_win(*args, **kwargs):
        kwargs.setdefault("int_plaster_mat", M["plaster"])
        kwargs.setdefault("int_stool_mat", M["limestone"])
        mb_win.add_window_assembly(*args, **kwargs)

    # Helper to add continuous twin limestone water-table bands & frieze corbels (mitered eaves built separately!)
    def add_wall_bands(axis, coord_ext, sgn, s0, s1, z_eave, is_1917=True, skip_s_ranges=None):
        """sgn = +1 if wall interior is +coord (South/West walls); -1 if interior is -coord (North/East)."""
        skips = sorted(skip_s_ranges or [])
        segs = []
        cur = s0
        for a, b in skips:
            if a > cur:
                segs.append((cur, a))
            cur = max(cur, b)
        if cur < s1:
            segs.append((cur, s1))

        def bx(sa, sb, out_d, in_d, za, zb, mat):
            p0 = coord_ext - sgn * out_d
            p1 = coord_ext + sgn * in_d
            if axis == 'u':
                mb_trim.add_box(sa, sb, min(p0, p1), max(p0, p1), za, zb, mat)
            else:
                mb_trim.add_box(min(p0, p1), max(p0, p1), sa, sb, za, zb, mat)

        for sa, sb in segs:
            bx(sa, sb, 0.065, 0.04, -0.18, 0.58, M["limestone"])
            bx(sa, sb, 0.055, 0.02, 1.82, 1.98, M["limestone"])
            bx(sa, sb, 0.055, 0.02, 2.22, 2.38, M["limestone"])

        if is_1917:
            bx(s0, s1, 0.065, 0.02, 6.40, 6.58, M["limestone"])

        z_frieze = z_eave - 0.90 if is_1917 else z_eave - 0.65
        bx(s0, s1, 0.045, 0.02, z_frieze, z_frieze + 0.14, M["limestone"])
        n_blk = max(2, int((s1 - s0) / 2.2))
        for k in range(n_blk):
            sc = s0 + (s1 - s0) * (k + 0.5) / n_blk
            bx(sc - 0.18, sc + 0.18, 0.075, 0.02, z_frieze + 0.18, z_frieze + 0.52, M["limestone"])

        # Exposed dark rafter corbels tucked cleanly inside corners (no corner overlap!)
        ovh = 1.05 if is_1917 else 0.78
        if (s1 - s0) > 1.0:
            n_corb = max(2, int((s1 - s0 - 0.8) / 1.15))
            for k in range(n_corb):
                sc = (s0 + 0.45) + (s1 - s0 - 0.90) * (k + 0.5) / n_corb
                bx(sc - 0.055, sc + 0.055, ovh * 0.82, 0.02, z_eave - 0.28, z_eave - 0.12, M["eave_dark"])

    def add_mitered_eave_loop(inner_pts, outer_pts, z_eave, closed=True):
        """Build a 100% cleanly mitered eave soffit & fascia along ordered (u,v) inner/outer polylines.
        ZERO overlapping boxes, ZERO diagonal corner bumps, ZERO z-fighting!
        """
        n = len(inner_pts)
        m = n if closed else n - 1
        z_sof0, z_sof1, z_fas1 = z_eave - 0.12, z_eave, z_eave + 0.28
        for i in range(m):
            j = (i + 1) % n
            i0, i1 = inner_pts[i], inner_pts[j]
            o0, o1 = outer_pts[i], outer_pts[j]
            # Soffit bottom & top
            mb_trim.add_quad_uvz((*o0, z_sof0), (*i0, z_sof0), (*i1, z_sof0), (*o1, z_sof0), M["eave_dark"])
            mb_trim.add_quad_uvz((*i0, z_sof1), (*o0, z_sof1), (*o1, z_sof1), (*i1, z_sof1), M["eave_dark"])
            # Outer fascia vertical face & top cap
            mb_trim.add_quad_uvz((*o0, z_sof0), (*o1, z_sof0), (*o1, z_fas1), (*o0, z_fas1), M["eave_dark"])
            # Slight inner back of fascia lip
            # Compute small inward offset along segment normal
            du, dv = o1[0] - o0[0], o1[1] - o0[1]
            L = math.hypot(du, dv)
            if L > 1e-4:
                # Top fascia rim connecting back to roof eave
                mb_trim.add_quad_uvz((*i0, z_fas1), (*o0, z_fas1), (*o1, z_fas1), (*i1, z_fas1), M["eave_dark"])

    # Clean mitered eave loops (1917 outer U, 1994 north U, and Courtyard inner rectangle!)
    ov17 = 1.05
    e17_in = [
        (U_W94, V_JUNC), (U_W17, V_JUNC), (U_W17, V_S_PAV), (U_PAV_W, V_S_PAV),
        (U_PAV_W, V_S_REC), (U_PAV_E, V_S_REC), (U_PAV_E, V_S_PAV), (U_E17, V_S_PAV),
        (U_E17, V_JUNC), (U_E94, V_JUNC),
    ]
    e17_out = [
        (U_W94, V_JUNC + ov17), (U_W17 - ov17, V_JUNC + ov17), (U_W17 - ov17, V_S_PAV - ov17),
        (U_PAV_W + ov17, V_S_PAV - ov17), (U_PAV_W + ov17, V_S_REC - ov17),
        (U_PAV_E - ov17, V_S_REC - ov17), (U_PAV_E - ov17, V_S_PAV - ov17),
        (U_E17 + ov17, V_S_PAV - ov17), (U_E17 + ov17, V_JUNC + ov17), (U_E94, V_JUNC + ov17),
    ]
    add_mitered_eave_loop(e17_in, e17_out, Z_17_EAVE, closed=False)

    ov94 = 0.78
    e94_in = [(U_E94, V_JUNC), (U_E94, V_N94), (U_W94, V_N94), (U_W94, V_JUNC)]
    e94_out = [(U_E94 + ov94, V_JUNC), (U_E94 + ov94, V_N94 + ov94),
               (U_W94 - ov94, V_N94 + ov94), (U_W94 - ov94, V_JUNC)]
    add_mitered_eave_loop(e94_in, e94_out, Z_94_EAVE, closed=False)

    ovc = 0.65
    cy_in = [(U_CY_W, V_CY_S), (U_CY_E, V_CY_S), (U_CY_E, V_CY_N), (U_CY_W, V_CY_N)]
    cy_out = [(U_CY_W + ovc, V_CY_S + ovc), (U_CY_E - ovc, V_CY_S + ovc),
              (U_CY_E - ovc, V_CY_N - ovc), (U_CY_W + ovc, V_CY_N - ovc)]
    add_mitered_eave_loop(cy_in, cy_out, Z_94_EAVE, closed=True)

    # -----------------------------------------------------------------------
    # 2A. SOUTH FACADE (FRONT — Facing Oval Drive, -Y)
    # -----------------------------------------------------------------------
    # (i) Central Recessed Wall (v = V_S_REC = -21.773, u in [U_PAV_W, U_PAV_E])
    # 5 bays: u = -10.8, -5.6, 0.0 (Portico), +5.6, +10.8
    south_rec_openings = []
    # Portico entry opening (center u = 0.0, width 3.30 m, z = 1.15 .. 4.75 m)
    south_rec_openings.append((-1.65, 1.65, 1.15, 4.75))
    # 2nd floor monumental 3-light gallery windows (all 5 bays!)
    s2_bays = [(-12.95, -8.75), (-7.75, -3.55), (-2.15, 2.15), (3.55, 7.75), (8.75, 12.95)]
    for sa, sb in s2_bays:
        south_rec_openings.append((sa, sb, 6.58, 9.68))
        add_win('u', V_S_REC, WALL_T_17, sa, sb, 6.58, 9.68,
                                   M["frame_dark"], M["glass"], M["limestone"],
                                   cols=3, transom_frac=0.73, sill=False, lintel=True,
                                   arched_transom=True)
    # 1st floor & Ground-level 3-light windows on the 4 flanking bays
    for sa, sb in [(-12.45, -9.25), (-7.25, -4.05), (4.05, 7.25), (9.25, 12.45)]:
        # 1st floor
        south_rec_openings.append((sa, sb, 3.25, 5.78))
        add_win('u', V_S_REC, WALL_T_17, sa, sb, 3.25, 5.78,
                                   M["frame_dark"], M["glass"], M["limestone"],
                                   cols=3, transom_frac=0.64, sill=True, lintel=False)
        # Ground-level (G) low 3-light window in bold limestone surround
        south_rec_openings.append((sa, sb, 0.58, 1.82))
        add_win('u', V_S_REC, WALL_T_17, sa, sb, 0.58, 1.82,
                                   M["frame_dark"], M["glass"], M["limestone"],
                                   cols=3, transom_frac=None, sill=False, stone_surround=True)

    mb_ext.add_wall_with_openings('u', V_S_REC, WALL_T_17, U_PAV_W, U_PAV_E,
                                  Z_B_FLR, Z_17_EAVE, south_rec_openings,
                                  M["brick_17"], M["plaster"], M["brick_17"])
    add_wall_bands('u', V_S_REC, +1, U_PAV_W, U_PAV_E, Z_17_EAVE, is_1917=True,
                   skip_s_ranges=[(-3.1, 3.1)])

    # --- HERO SOUTH PORTICO (Matching purdue_english_front.jpg!) ---
    mb_port = MeshBuilder("SC_South_Main_Portico", sub_cols["SC_Exterior"], root,
                          [M["limestone"], M["limestone_dark"], M["alum"], M["frame_dark"],
                           M["glass"], M["brass"], M["black_iron"], M["led_emit"], M["plaster"]])
    # Outer rectangular limestone border frame + upper square corner blocks meeting 2F sill band!
    vp_out = V_S_REC - 0.36
    vp_mid = V_S_REC - 0.18
    mb_port.add_box(-3.08, -2.74, vp_mid - 0.05, V_S_REC + 0.05, -0.18, 6.40, M["limestone"])
    mb_port.add_box(2.74, 3.08, vp_mid - 0.05, V_S_REC + 0.05, -0.18, 6.40, M["limestone"])
    mb_port.add_box(-3.08, 3.08, vp_mid - 0.05, V_S_REC + 0.05, 6.10, 6.40, M["limestone"])
    # Square upper corner limestone blocks + flush brick-framed central frieze panel (ZERO dark vertical slits!)
    mb_port.add_box(-3.00, -2.25, vp_out + 0.10, V_S_REC + 0.02, 5.66, 6.32, M["limestone"])
    mb_port.add_box(2.25, 3.00, vp_out + 0.10, V_S_REC + 0.02, 5.66, 6.32, M["limestone"])
    mb_port.add_box(-2.26, 2.26, vp_out + 0.11, V_S_REC + 0.02, 5.66, 6.32, M["limestone"])
    mb_port.add_box(-2.12, 2.12, vp_out + 0.09, vp_out + 0.12, 5.74, 6.24, M["limestone_dark"])

    # Main projecting limestone portal piers & entablature lintel
    mb_port.add_box(-2.74, -2.18, vp_out, V_S_REC + 0.42, -0.18, 5.64, M["limestone"])
    mb_port.add_box(2.18, 2.74, vp_out, V_S_REC + 0.42, -0.18, 5.64, M["limestone"])
    mb_port.add_box(-2.82, 2.82, vp_out - 0.08, V_S_REC + 0.42, 5.10, 5.68, M["limestone"])
    mb_port.add_box(-2.90, 2.90, vp_out - 0.14, V_S_REC + 0.10, 5.56, 5.70, M["limestone"])
    # Inner recessed limestone alcove soffit & side linings
    mb_port.add_box(-2.22, -1.65, V_S_REC - 0.10, V_S_REC + 1.05, 1.15, 5.10, M["limestone"])
    mb_port.add_box(1.65, 2.22, V_S_REC - 0.10, V_S_REC + 1.05, 1.15, 5.10, M["limestone"])
    mb_port.add_box(-2.22, 2.22, V_S_REC - 0.10, V_S_REC + 1.05, 4.96, 5.12, M["limestone"])

    # Two smooth round tapering limestone columns in antis (Tuscan/Ionic bases & ornamental capitals!)
    for cx in (-1.78, 1.78):
        cy = V_S_REC - 0.12
        mb_port.add_box(cx - 0.28, cx + 0.28, cy - 0.28, cy + 0.28, 1.15, 1.36, M["limestone"])
        mb_port.add_cylinder(cx, cy, 1.36, 1.52, 0.25, 0.22, M["limestone"], segs=24)
        mb_port.add_cylinder(cx, cy, 1.52, 4.78, 0.215, 0.185, M["limestone"], segs=28)
        mb_port.add_cylinder(cx, cy, 4.78, 4.94, 0.19, 0.26, M["limestone_dark"], segs=24)
        mb_port.add_box(cx - 0.29, cx + 0.29, cy - 0.29, cy + 0.29, 4.94, 5.10, M["limestone"])

    # Stepped/corbeled masonry arch surround around the recessed arched glass transom!
    n_arch = 11
    arch_r = 1.65
    arch_zc = 3.85
    for k in range(n_arch):
        ang0 = math.pi * (0.12 + 0.76 * k / n_arch)
        ang1 = math.pi * (0.12 + 0.76 * (k + 1) / n_arch)
        am = 0.5 * (ang0 + ang1)
        ua = -arch_r * math.cos(ang0)
        ub = -arch_r * math.cos(ang1)
        za = arch_zc + 0.80 * math.sin(am)
        mb_port.add_box(min(ua, ub) - 0.02, max(ua, ub) + 0.02, V_S_REC + 0.25, V_S_REC + 0.65,
                        za, 4.98, M["limestone_dark"] if k % 2 == 0 else M["limestone"])
    # Glazed double doors + dark bronze frame + segmental arched transom recessed at V_S_REC + 0.78
    vd = V_S_REC + 0.78
    mb_port.add_box(-1.65, 1.65, vd - 0.06, vd + 0.06, 1.15, 1.22, M["frame_dark"])
    mb_port.add_box(-1.65, -1.52, vd - 0.06, vd + 0.06, 1.15, 4.65, M["frame_dark"])
    mb_port.add_box(1.52, 1.65, vd - 0.06, vd + 0.06, 1.15, 4.65, M["frame_dark"])
    mb_port.add_box(-1.65, 1.65, vd - 0.06, vd + 0.06, 3.45, 3.58, M["frame_dark"])
    for du0, du1 in ((-1.10, -0.02), (0.02, 1.10)):
        mb_port.add_box(du0, du1, vd - 0.04, vd + 0.04, 1.18, 1.44, M["alum"])
        mb_port.add_box(du0, du1, vd - 0.04, vd + 0.04, 3.32, 3.45, M["alum"])
        mb_port.add_box(du0, du0 + 0.10, vd - 0.04, vd + 0.04, 1.18, 3.45, M["alum"])
        mb_port.add_box(du1 - 0.10, du1, vd - 0.04, vd + 0.04, 1.18, 3.45, M["alum"])
        mb_port.add_box(du0 + 0.10, du1 - 0.10, vd - 0.04, vd + 0.04, 2.22, 2.32, M["alum"])
        mb_port.add_box(du0 + 0.10, du1 - 0.10, vd - 0.012, vd + 0.012, 1.44, 3.32, M["glass"])
    mb_port.add_box(-1.52, -1.10, vd - 0.012, vd + 0.012, 1.22, 3.45, M["glass"])
    mb_port.add_box(1.10, 1.52, vd - 0.012, vd + 0.012, 1.22, 3.45, M["glass"])
    mb_port.add_box(-1.52, 1.52, vd - 0.012, vd + 0.012, 3.58, 4.65, M["glass"])

    # 6 wide pale limestone entry steps + landing + stepped cheek walls grounded to Z=-0.18!
    mb_port.add_box(-2.65, 2.65, V_S_REC - 0.65, V_S_REC + 0.90, -0.18, 1.15, M["limestone"])
    n_s = 6
    step_d = 0.35
    for k in range(n_s):
        zk = 1.15 * (n_s - k) / n_s
        va = V_S_REC - 0.65 - (k + 1) * step_d
        vb = V_S_REC - 0.65 - k * step_d + 0.02
        mb_port.add_box(-2.55, 2.55, va, vb, -0.18, zk, M["limestone"])
    for sgn_c in (-1, 1):
        ca = sgn_c * 2.55
        cb = sgn_c * 3.05
        mb_port.add_box(min(ca, cb), max(ca, cb), V_S_REC - 1.65, V_S_REC - 0.10, -0.18, 1.22, M["limestone"])
        mb_port.add_box(min(ca, cb), max(ca, cb), V_S_REC - 2.75, V_S_REC - 1.65, -0.18, 0.72, M["limestone"])
    # 3 smooth angled cylindrical steel handrails (left, center, right — exact match to purdue_english_front.jpg!)
    for rx in (-2.40, 0.0, 2.40):
        mb_port.add_cylinder(rx, V_S_REC - 0.55, 1.15, 2.08, 0.022, 0.022, M["alum"], segs=12)
        mb_port.add_cylinder(rx, V_S_REC - 1.65, 0.58, 1.54, 0.022, 0.022, M["alum"], segs=12)
        mb_port.add_cylinder(rx, V_S_REC - 2.75, -0.02, 0.98, 0.022, 0.022, M["alum"], segs=12)
        mb_port.add_tube_segment((rx, V_S_REC - 0.55, 2.08), (rx, V_S_REC - 2.75, 0.98), 0.024, M["alum"])
        mb_port.add_tube_segment((rx, V_S_REC - 0.55, 1.68), (rx, V_S_REC - 2.75, 0.58), 0.016, M["alum"])
    # Flanking modern rectangular wall sconces
    for sx in (-3.35, 3.35):
        mb_port.add_box(sx - 0.14, sx + 0.14, V_S_REC - 0.18, V_S_REC, 3.95, 4.22, M["alum"])
        mb_port.add_box(sx - 0.10, sx + 0.10, V_S_REC - 0.19, V_S_REC - 0.04, 4.00, 4.16, M["led_emit"])

    # Clean interior painted-plaster upper vestibule bulkhead header flush with limestone lintel (ZERO dark step!)
    mb_port.add_box(-3.02, 3.02, V_S_REC + 0.35, V_S_REC + 1.04, 5.12, Z_1_CLG, M["plaster"])
    mb_port.add_box(-1.65, 1.65, vd - 0.04, V_S_REC + 1.04, 4.65, 4.98, M["plaster"])
    mb_port.build()

    # Engraved 3D "STANLEY COULTER HALL" inscription on South Portico entablature!
    font_curve = bpy.data.curves.new(type="FONT", name="SC_Signage_Curve")
    font_curve.body = "STANLEY COULTER HALL"
    font_curve.align_x = 'CENTER'
    font_curve.align_y = 'CENTER'
    font_curve.size = 0.27
    font_curve.extrude = 0.015
    font_curve.space_character = 1.12
    sign_ob = bpy.data.objects.new("SC_Portico_Inscription", font_curve)
    sub_cols["SC_Exterior"].objects.link(sign_ob)
    sign_ob.parent = root
    sign_ob.location = uvz(0.0, V_S_REC - 0.45, 5.36)
    sign_ob.rotation_euler = (math.radians(90), 0.0, ROT_RAD)
    sign_ob.data.materials.append(M["limestone_dark"])

    # (ii) SW & SE Projecting Pavilions South Faces (v = V_S_PAV = -24.400)
    for (pu0, pu1) in ((U_W17, U_PAV_W), (U_PAV_E, U_E17)):
        pav_openings = []
        span = pu1 - pu0
        for b in range(3):
            bc = pu0 + span * (0.19 + 0.31 * b)
            bw = 2.05
            sa, sb = bc - bw * 0.5, bc + bw * 0.5
            pav_openings.append((sa, sb, 0.58, 1.82))
            add_win('u', V_S_PAV, WALL_T_17, sa, sb, 0.58, 1.82,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=None, sill=False, stone_surround=True)
            pav_openings.append((sa, sb, 3.25, 5.78))
            add_win('u', V_S_PAV, WALL_T_17, sa, sb, 3.25, 5.78,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.62, sill=True)
            pav_openings.append((sa, sb, 6.58, 9.52))
            add_win('u', V_S_PAV, WALL_T_17, sa, sb, 6.58, 9.52,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.68, sill=False, lintel=True)
        mb_ext.add_wall_with_openings('u', V_S_PAV, WALL_T_17, pu0, pu1,
                                      Z_B_FLR, Z_17_EAVE, pav_openings,
                                      M["brick_17"], M["plaster"], M["brick_17"])
        add_wall_bands('u', V_S_PAV, +1, pu0, pu1, Z_17_EAVE, is_1917=True)

    # (iii) Pavilion Inner Return Walls (u = U_PAV_W facing +u, u = U_PAV_E facing -u)
    mb_ext.add_wall_with_openings('v', U_PAV_W, -WALL_T_17, V_S_PAV, V_S_REC,
                                  Z_B_FLR, Z_17_EAVE, [], M["brick_17"], M["plaster"])
    add_wall_bands('v', U_PAV_W, -1, V_S_PAV, V_S_REC, Z_17_EAVE, is_1917=True)
    mb_ext.add_wall_with_openings('v', U_PAV_E, WALL_T_17, V_S_PAV, V_S_REC,
                                  Z_B_FLR, Z_17_EAVE, [], M["brick_17"], M["plaster"])
    add_wall_bands('v', U_PAV_E, +1, V_S_PAV, V_S_REC, Z_17_EAVE, is_1917=True)

    # -----------------------------------------------------------------------
    # 2B. EAST & WEST 1917 WINGS (u = U_E17 = +27.849 & u = U_W17 = -27.876)
    # -----------------------------------------------------------------------
    # Verified by 2017 NE Corner photo, 2004 Interaction Garden photos, & Plans p12-14:
    # - South pavilion return (v in [-24.40, -13.34]): 3 paired bays
    # - SE/SW Stairwell side entrance bay (v = -11.60): limestone portal + tall stairwell windows
    # - Main wing run (v in [-9.6, +15.375]): 7 bays aligned with rooms 150-164 / 202-216!
    ew_pav_centers = [-22.1, -18.8, -15.5]
    ew_main_centers = [-7.8, -4.3, -0.8, 2.7, 6.2, 9.7, 13.3]  # 7 bays!
    for side, u_ext, t_wall, sgn in (('E', U_E17, -WALL_T_17, -1), ('W', U_W17, WALL_T_17, +1)):
        opens = []
        # Side stairwell entrance at v = -11.60
        ev0, ev1 = -12.70, -10.50
        opens.append((ev0, ev1, 0.45, 3.25))  # doorway opening
        opens.append((ev0 + 0.15, ev1 - 0.15, 4.10, 9.50))  # tall stairwell window above
        p_out = u_ext - sgn * 0.25
        p_in = u_ext + sgn * 0.25
        mb_trim.add_box(min(p_out, p_in), max(p_out, p_in), ev0 - 0.32, ev0, -0.18, 3.65, M["limestone"])
        mb_trim.add_box(min(p_out, p_in), max(p_out, p_in), ev1, ev1 + 0.32, -0.18, 3.65, M["limestone"])
        mb_trim.add_box(min(p_out, p_in), max(p_out, p_in), ev0 - 0.38, ev1 + 0.38, 3.25, 3.70, M["limestone"])
        for k in range(3):
            so0 = u_ext - sgn * (0.20 + k * 0.32)
            so1 = u_ext - sgn * (0.20 + (k + 1) * 0.32)
            mb_trim.add_box(min(so0, so1), max(so0, so1), ev0 - 0.25, ev1 + 0.25, -0.18, 0.45 * (3 - k) / 3.0, M["limestone"])
        add_win('v', u_ext, t_wall, ev0, ev1, 0.45, 3.25,
                                   M["frame_dark"], M["glass"], M["limestone"],
                                   cols=2, transom_frac=0.76, sill=False)
        add_win('v', u_ext, t_wall, ev0 + 0.15, ev1 - 0.15, 4.10, 9.50,
                                   M["frame_dark"], M["glass"], M["limestone"],
                                   cols=2, transom_frac=0.50, sill=True, lintel=True)

        # 3 Pavilion return bays + 7 Main wing bays
        all_bays = [(vc, 2.00, 2) for vc in ew_pav_centers] + [(vc, 2.05 if idx < 6 else 1.15, 2 if idx < 6 else 1)
                                                               for idx, vc in enumerate(ew_main_centers)]
        for vc, bw, ncols in all_bays:
            sa, sb = vc - bw * 0.5, vc + bw * 0.5
            opens.append((sa, sb, 0.58, 1.82))
            add_win('v', u_ext, t_wall, sa, sb, 0.58, 1.82,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=ncols, transom_frac=None, sill=False, stone_surround=True)
            opens.append((sa, sb, 3.25, 5.78))
            add_win('v', u_ext, t_wall, sa, sb, 3.25, 5.78,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=ncols, transom_frac=0.62, sill=True)
            opens.append((sa, sb, 6.58, 9.52))
            add_win('v', u_ext, t_wall, sa, sb, 6.58, 9.52,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=ncols, transom_frac=0.66, sill=False, lintel=True)

        mb_ext.add_wall_with_openings('v', u_ext, t_wall, V_S_PAV, V_JUNC,
                                      Z_B_FLR, Z_17_EAVE, opens,
                                      M["brick_17"], M["plaster"], M["brick_17"])
        add_wall_bands('v', u_ext, sgn, V_S_PAV, V_JUNC, Z_17_EAVE, is_1917=True,
                       skip_s_ranges=[(ev0 - 0.35, ev1 + 0.35)])

    # Step-in return walls connecting 1917 East/West wings to 1994 North Addition (at v = V_JUNC)
    mb_ext.add_wall_with_openings('u', V_JUNC, -WALL_T_17, U_E94, U_E17,
                                  Z_B_FLR, Z_17_EAVE, [], M["brick_17"], M["plaster"])
    add_wall_bands('u', V_JUNC, -1, U_E94, U_E17, Z_17_EAVE, is_1917=True)
    mb_ext.add_wall_with_openings('u', V_JUNC, -WALL_T_17, U_W17, U_W94,
                                  Z_B_FLR, Z_17_EAVE, [], M["brick_17"], M["plaster"])
    add_wall_bands('u', V_JUNC, -1, U_W17, U_W94, Z_17_EAVE, is_1917=True)

    # -----------------------------------------------------------------------
    # 2C. 1994 NORTH ADDITION — EAST, NORTH, AND WEST WALLS
    # -----------------------------------------------------------------------
    # (i) East wall of 1994 North Addition (u = U_E94 = +25.638, v in [V_JUNC, V_N94])
    # Verified by streetview_north_east_corner_detail_2017.png & garden_westward/northwest_2004.jpg!
    e94_opens = []
    # South half (v = 18.6): paired windows on 1st & 2nd floor + paired ground-level windows
    for v_pair in (17.75, 19.35):
        sa, sb = v_pair - 0.62, v_pair + 0.62
        e94_opens.append((sa, sb, 0.58, 1.82))
        add_win('v', U_E94, -WALL_T_94, sa, sb, 0.58, 1.82,
                                   M["frame_north"], M["glass"], M["limestone"],
                                   cols=1, transom_frac=None, sill=False, stone_surround=True)
        e94_opens.append((sa, sb, 3.25, 5.70))
        add_win('v', U_E94, -WALL_T_94, sa, sb, 3.25, 5.70,
                                   M["frame_north"], M["glass"], M["limestone"],
                                   cols=1, transom_frac=0.68, sill=True)
        e94_opens.append((sa, sb, 6.80, 9.45))
        add_win('v', U_E94, -WALL_T_94, sa, sb, 6.80, 9.45,
                                   M["frame_north"], M["glass"], M["limestone"],
                                   cols=1, transom_frac=0.68, sill=True, lintel=True)
    # North half (NE Stairwell 1S04, v = 25.0): iconic stone-framed lower window + tall 2-story glass!
    st_v0, st_v1 = 23.75, 26.25
    e94_opens.append((st_v0, st_v1, 0.72, 3.35))
    mb_win.add_window_assembly('v', U_E94, -WALL_T_94, st_v0, st_v1, 0.72, 3.35,
                               M["frame_dark"], M["glass"], M["limestone"],
                               cols=2, transom_frac=0.62, sill=False, stone_surround=True)
    e94_opens.append((st_v0, st_v1, 4.30, 9.52))
    mb_win.add_window_assembly('v', U_E94, -WALL_T_94, st_v0, st_v1, 4.30, 9.52,
                               M["frame_dark"], M["glass"], M["limestone"],
                               cols=2, transom_frac=0.66, sill=True, lintel=True)
    mb_win.add_box(U_E94 - 0.28, U_E94 - 0.14, st_v0, st_v1, 6.08, 6.15, M["frame_dark"])

    mb_ext.add_wall_with_openings('v', U_E94, -WALL_T_94, V_JUNC, V_N94,
                                  Z_B_FLR, Z_94_EAVE, e94_opens,
                                  M["brick_94"], M["plaster"], M["brick_94"])
    add_wall_bands('v', U_E94, -1, V_JUNC, V_N94, Z_94_EAVE, is_1917=False,
                   skip_s_ranges=[(st_v0 - 0.25, st_v1 + 0.25)])

    # (ii) NORTH FACADE (1994 Addition, v = V_N94 = +28.943, u in [U_W94, U_E94])
    n94_opens = []
    np0, np1 = 22.15, 24.75
    n94_opens.append((np0, np1, 0.05, 3.35))
    n94_opens.append((np0, np1, 4.30, 9.52))
    mb_trim.add_box(np0 - 0.36, np0 + 0.04, V_N94 - 0.35, V_N94 + 0.14, -0.18, 3.72, M["limestone"])
    mb_trim.add_box(np1 - 0.04, np1 + 0.36, V_N94 - 0.35, V_N94 + 0.14, -0.18, 3.72, M["limestone"])
    mb_trim.add_box(np0 - 0.36, np1 + 0.36, V_N94 - 0.35, V_N94 + 0.14, 3.35, 3.80, M["limestone"])
    mb_trim.add_box(np0 - 0.30, np1 + 0.80, V_N94, V_N94 + 1.45, -0.18, 0.10, M["concrete"])
    # Open black iron handrail on east side of NE entrance (posts + top/mid rails, NOT solid panel!)
    mb_win.add_cylinder(np1 + 0.68, V_N94 + 0.12, 0.10, 1.05, 0.022, 0.022, M["black_iron"], segs=10)
    mb_win.add_cylinder(np1 + 0.68, V_N94 + 0.76, 0.10, 1.05, 0.022, 0.022, M["black_iron"], segs=10)
    mb_win.add_cylinder(np1 + 0.68, V_N94 + 1.38, 0.10, 1.05, 0.022, 0.022, M["black_iron"], segs=10)
    mb_win.add_tube_segment((np1 + 0.68, V_N94 + 0.10, 1.05), (np1 + 0.68, V_N94 + 1.40, 1.05), 0.024, M["black_iron"])
    mb_win.add_tube_segment((np1 + 0.68, V_N94 + 0.10, 0.58), (np1 + 0.68, V_N94 + 1.40, 0.58), 0.018, M["black_iron"])
    mb_win.add_window_assembly('u', V_N94, -WALL_T_94, np0, np1, 0.05, 3.35,
                               M["frame_dark"], M["glass"], M["limestone"],
                               cols=2, transom_frac=0.72, sill=False)
    mb_win.add_window_assembly('u', V_N94, -WALL_T_94, np0, np1, 4.30, 9.52,
                               M["frame_dark"], M["glass"], M["limestone"],
                               cols=2, transom_frac=0.66, sill=True, lintel=True)
    mb_win.add_box(np0, np1, V_N94 - 0.28, V_N94 - 0.14, 6.08, 6.15, M["frame_dark"])

    # 6 Pairs of tall windows along North Facade (with individual pale limestone sills — NO middle belt!)
    pair_centers = [17.4, 10.2, 3.0, -4.2, -11.4, -18.6]
    for p_idx, pc in enumerate(pair_centers):
        for off in (-1.08, 1.08):
            wc = pc + off
            sa, sb = wc - 0.68, wc + 0.68
            n94_opens.append((sa, sb, 3.25, 5.70))
            add_win('u', V_N94, -WALL_T_94, sa, sb, 3.25, 5.70,
                                       M["frame_north"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.68, sill=True,
                                       opaque_transom=(p_idx % 2 == 1), spandrel_mat=M["spandrel"])
            n94_opens.append((sa, sb, 6.80, 9.45))
            add_win('u', V_N94, -WALL_T_94, sa, sb, 6.80, 9.45,
                                       M["frame_north"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.68, sill=True, lintel=True,
                                       opaque_transom=(p_idx == 2), spandrel_mat=M["spandrel"])
            if p_idx < 3:
                n94_opens.append((sa, sb, 0.58, 1.82))
                add_win('u', V_N94, -WALL_T_94, sa, sb, 0.58, 1.82,
                                           M["frame_north"], M["glass"], M["limestone"],
                                           cols=2, transom_frac=None, sill=False, stone_surround=True)

    # Single narrow NW corner window
    for (za, zb) in ((3.25, 5.70), (6.80, 9.45)):
        n94_opens.append((-24.25, -23.05, za, zb))
        add_win('u', V_N94, -WALL_T_94, -24.25, -23.05, za, zb,
                                   M["frame_north"], M["glass"], M["limestone"],
                                   cols=1, transom_frac=0.68, sill=True, lintel=(za > 5.0))

    # 2 Large dark horizontal basement intake louvers west of service enclosure!
    for gl_u in (-11.4, -18.6):
        ga, gb = gl_u - 1.55, gl_u + 1.55
        n94_opens.append((ga, gb, 0.58, 1.80))
        mb_win.add_louver_grille('u', V_N94, -WALL_T_94, ga, gb, 0.58, 1.80, M["frame_dark"], M["limestone"])

    mb_ext.add_wall_with_openings('u', V_N94, -WALL_T_94, U_W94, U_E94,
                                  Z_B_FLR, Z_94_EAVE, n94_opens,
                                  M["brick_94"], M["plaster"], M["brick_94"])
    add_wall_bands('u', V_N94, -1, U_W94, U_E94, Z_94_EAVE, is_1917=False,
                   skip_s_ranges=[(np0 - 0.36, np1 + 0.36)])

    # North Sunken Brick/CMU Service Enclosure (grounded to -0.18!)
    mb_srv = MeshBuilder("SC_North_Service_Enclosure", sub_cols["SC_Exterior"], root,
                         [M["brick_94"], M["cmu"], M["limestone"], M["black_iron"], M["concrete"], M["yellow_bollard"]])
    mb_srv.add_box(-2.05, -1.65, V_N94, V_N94 + 2.55, -0.18, 2.28, M["brick_94"], {'-u': M["cmu"]})
    mb_srv.add_box(-8.20, -1.65, V_N94 + 2.15, V_N94 + 2.55, -0.18, 2.28, M["brick_94"], {'-v': M["cmu"]})
    mb_srv.add_box(-8.20, -7.80, V_N94, V_N94 + 0.80, -0.18, 2.28, M["brick_94"], {'+u': M["cmu"]})
    mb_srv.add_box(-2.12, -1.58, V_N94, V_N94 + 2.62, 2.28, 2.40, M["limestone"])
    mb_srv.add_box(-8.26, -1.58, V_N94 + 2.08, V_N94 + 2.62, 2.28, 2.40, M["limestone"])
    for k in range(10):
        gv = V_N94 + 0.85 + k * 0.13
        mb_srv.add_box(-8.02, -7.98, gv, gv + 0.025, 0.02, 2.15, M["black_iron"])
    mb_srv.add_box(-8.04, -7.96, V_N94 + 0.80, V_N94 + 2.15, 0.15, 0.21, M["black_iron"])
    mb_srv.add_box(-8.04, -7.96, V_N94 + 0.80, V_N94 + 2.15, 2.08, 2.14, M["black_iron"])
    mb_srv.add_box(-25.5, -21.8, V_N94, V_N94 + 2.45, -0.18, 1.05, M["concrete"])
    mb_srv.add_box(-25.3, -22.0, V_N94 + 0.25, V_N94 + 2.25, 0.02, 1.06, M["cmu"])
    for bu in (-25.6, -24.2, -22.2):
        mb_srv.add_cylinder(bu, V_N94 + 2.75, -0.18, 1.05, 0.08, 0.08, M["yellow_bollard"], segs=12)
    mb_srv.build()

    # (iii) West wall of 1994 North Addition (u = U_W94 = -25.530, v in [V_JUNC, V_N94])
    w94_opens = []
    for idx, vc in enumerate((17.8, 22.0, 26.2)):
        bw = 1.65 if idx != 1 else 1.15
        sa, sb = vc - bw * 0.5, vc + bw * 0.5
        gm = M["glass_frost"] if idx == 1 else M["glass"]
        w94_opens.append((sa, sb, 3.25, 5.70))
        add_win('v', U_W94, WALL_T_94, sa, sb, 3.25, 5.70,
                                   M["frame_north"], gm, M["limestone"],
                                   cols=2 if idx != 1 else 1, transom_frac=0.68, sill=True)
        w94_opens.append((sa, sb, 6.80, 9.45))
        add_win('v', U_W94, WALL_T_94, sa, sb, 6.80, 9.45,
                                   M["frame_north"], gm, M["limestone"],
                                   cols=2 if idx != 1 else 1, transom_frac=0.68, sill=True, lintel=True)
        if idx != 1:
            w94_opens.append((sa, sb, 0.58, 1.82))
            add_win('v', U_W94, WALL_T_94, sa, sb, 0.58, 1.82,
                                       M["frame_north"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=None, sill=False, stone_surround=True)
    mb_ext.add_wall_with_openings('v', U_W94, WALL_T_94, V_JUNC, V_N94,
                                  Z_B_FLR, Z_94_EAVE, w94_opens,
                                  M["brick_94"], M["plaster"], M["brick_94"])
    add_wall_bands('v', U_W94, +1, V_JUNC, V_N94, Z_94_EAVE, is_1917=False)

    # -----------------------------------------------------------------------
    # 2D. CENTRAL COURTYARD INNER FACADES (4 walls around 32.1m x 15.5m lightwell!)
    # -----------------------------------------------------------------------
    # North Courtyard Wall (v = V_CY_N = +13.75)
    cy_n_opens = []
    for uc in (-13.5, -9.8, -6.1, -3.3, 0.0, 3.3, 6.1, 9.8, 13.5):
        sa, sb = uc - 1.05, uc + 1.05
        for za, zb in ((3.25, 5.70), (6.80, 9.45)):
            cy_n_opens.append((sa, sb, za, zb))
            add_win('u', V_CY_N, WALL_T_94, sa, sb, za, zb,
                                       M["frame_north"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.68, sill=True)
    mb_ext.add_wall_with_openings('u', V_CY_N, WALL_T_94, U_CY_W, U_CY_E,
                                  Z_1_FLR, Z_94_EAVE, cy_n_opens,
                                  M["brick_94"], M["plaster"], M["brick_94"])
    add_wall_bands('u', V_CY_N, +1, U_CY_W, U_CY_E, Z_94_EAVE, is_1917=False)

    # South Courtyard Wall (v = V_CY_S = -1.78)
    cy_s_opens = []
    for uc in (-12.5, -8.2, -4.0, 0.0, 4.0, 8.2, 12.5):
        sa, sb = uc - 1.05, uc + 1.05
        if uc == 0.0:
            cy_s_opens.append((-1.0, 1.0, Z_1_FLR, Z_1_FLR + 2.55))
            add_win('u', V_CY_S, -WALL_T_17, -1.0, 1.0, Z_1_FLR, Z_1_FLR + 2.55,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.76, sill=False)
        else:
            cy_s_opens.append((sa, sb, 3.25, 5.70))
            add_win('u', V_CY_S, -WALL_T_17, sa, sb, 3.25, 5.70,
                                       M["frame_dark"], M["glass"], M["limestone"],
                                       cols=2, transom_frac=0.65, sill=True)
        # 2nd floor courtyard windows: SC 231 (west, uc in {-8.2,-4.0}) & restrooms (±12.5) have windows;
        # SC 239 (east, uc in {0.0, 4.0, 8.2}) is the windowless film screening wall behind the projection screen!
        if uc <= -2.0 or abs(uc) > 11.0:
            gm = M["glass_frost"] if abs(uc) > 11.0 else M["glass"]
            cy_s_opens.append((sa, sb, 6.80, 9.52))
            add_win('u', V_CY_S, -WALL_T_17, sa, sb, 6.80, 9.52,
                                       M["frame_dark"], gm, M["limestone"],
                                       cols=2, transom_frac=0.66, sill=True)
    mb_ext.add_wall_with_openings('u', V_CY_S, -WALL_T_17, U_CY_W, U_CY_E,
                                  Z_1_FLR, Z_17_EAVE, cy_s_opens,
                                  M["brick_17"], M["plaster"], M["brick_17"])
    add_wall_bands('u', V_CY_S, -1, U_CY_W, U_CY_E, Z_17_EAVE, is_1917=True)

    # East & West Courtyard Inner Walls
    for u_c, t_c, sgn_c in ((U_CY_W, -WALL_T_17, -1), (U_CY_E, WALL_T_17, +1)):
        cy_ew_opens = []
        for vc in (0.6, 4.1, 7.6, 11.1):
            sa, sb = vc - 0.90, vc + 0.90
            for za, zb in ((3.25, 5.70), (6.80, 9.52)):
                cy_ew_opens.append((sa, sb, za, zb))
                add_win('v', u_c, t_c, sa, sb, za, zb,
                                           M["frame_dark"], M["glass"], M["limestone"],
                                           cols=2, transom_frac=0.66, sill=True)
        mb_ext.add_wall_with_openings('v', u_c, t_c, V_CY_S, V_CY_N,
                                      Z_1_FLR, Z_17_EAVE, cy_ew_opens,
                                      M["brick_17"], M["plaster"], M["brick_17"])
        add_wall_bands('v', u_c, sgn_c, V_CY_S, V_CY_N, Z_17_EAVE, is_1917=True)

    # Exterior Downspouts at inner corners & junctions
    for du, dv in ((U_PAV_W - 0.10, V_S_REC - 0.10), (U_PAV_E + 0.10, V_S_REC - 0.10),
                   (U_E94 + 0.10, V_JUNC + 0.10), (U_W94 - 0.10, V_JUNC + 0.10)):
        mb_win.add_cylinder(du, dv, 0.0, Z_17_EAVE - 0.10, 0.055, 0.055, M["frame_dark"], segs=10)

    mb_ext.build()
    mb_trim.build()
    mb_win.build()

    # =======================================================================
    # 3. COURTYARD TERRACE DECK & SEALED 48-SEG CIRCULAR SKYLIGHT DRUM
    # =======================================================================
    mb_cy = MeshBuilder("SC_Courtyard_Terrace_And_Skylight", sub_cols["SC_Exterior"], root,
                        [M["courtyard_pave"], M["limestone"], M["brick_17"], M["greenery"],
                         M["shrub"], M["mulch"], M["frame_dark"], M["glass"], M["oak"], M["ceiling"]])
    # Courtyard terrace slab over basement with SEALED CIRCULAR skylight opening (ZERO triangular light-leak corners!)
    rc_u, rc_v, rc_r = 0.0, 6.2, 3.15
    # Four outer strips around the square bounding box [rc_u-3.4, rc_u+3.4] x [rc_v-3.4, rc_v+3.4]
    sq = 3.55
    mb_cy.add_box(U_CY_W, rc_u - sq, V_CY_S, V_CY_N, Z_B_CLG, Z_1_FLR, M["courtyard_pave"], {'-z': M["ceiling"]})
    mb_cy.add_box(rc_u + sq, U_CY_E, V_CY_S, V_CY_N, Z_B_CLG, Z_1_FLR, M["courtyard_pave"], {'-z': M["ceiling"]})
    mb_cy.add_box(rc_u - sq, rc_u + sq, V_CY_S, rc_v - sq, Z_B_CLG, Z_1_FLR, M["courtyard_pave"], {'-z': M["ceiling"]})
    mb_cy.add_box(rc_u - sq, rc_u + sq, rc_v + sq, V_CY_N, Z_B_CLG, Z_1_FLR, M["courtyard_pave"], {'-z': M["ceiling"]})
    # Circular collar sealing square [rc_u±sq, rc_v±sq] tightly onto circular skylight drum (r = rc_r)!
    segs_drum = 48
    for k in range(segs_drum):
        a0 = 2 * math.pi * k / segs_drum
        a1 = 2 * math.pi * (k + 1) / segs_drum
        # Project ray onto square boundary max(|cos|, |sin|)
        def sq_pt(ang):
            ca, sa = math.cos(ang), math.sin(ang)
            m = max(abs(ca), abs(sa))
            return (rc_u + sq * ca / m, rc_v + sq * sa / m)
        s0p, s1p = sq_pt(a0), sq_pt(a1)
        ri = rc_r - 0.04
        ro = rc_r + 0.22
        c0 = (rc_u + ri * math.cos(a0), rc_v + ri * math.sin(a0))
        c1 = (rc_u + ri * math.cos(a1), rc_v + ri * math.sin(a1))
        # Top & bottom sealed collar quads (zero light leak outside drum!)
        mb_cy.add_quad_uvz((*c0, Z_1_FLR), (*s0p, Z_1_FLR), (*s1p, Z_1_FLR), (*c1, Z_1_FLR), M["courtyard_pave"])
        mb_cy.add_quad_uvz((*c1, Z_B_CLG), (*s1p, Z_B_CLG), (*s0p, Z_B_CLG), (*c0, Z_B_CLG), M["ceiling"])
        # Smooth 48-seg limestone skylight curb & hollow conical glass dome
        p0o = (rc_u + ro * math.cos(a0), rc_v + ro * math.sin(a0))
        p1o = (rc_u + ro * math.cos(a1), rc_v + ro * math.sin(a1))
        f1 = mb_cy.add_quad_uvz((*p0o, Z_1_FLR), (*p1o, Z_1_FLR), (*p1o, Z_1_FLR + 0.72), (*p0o, Z_1_FLR + 0.72), M["limestone"])
        f2 = mb_cy.add_quad_uvz((*c1, Z_B_CLG), (*c0, Z_B_CLG), (*c0, Z_1_FLR + 0.72), (*c1, Z_1_FLR + 0.72), M["limestone"])
        if f1: f1.smooth = True
        if f2: f2.smooth = True
        mb_cy.add_quad_uvz((*p0o, Z_1_FLR + 0.72), (*p1o, Z_1_FLR + 0.72), (*c1, Z_1_FLR + 0.72), (*c0, Z_1_FLR + 0.72), M["limestone"])
        g0 = (rc_u + rc_r * math.cos(a0), rc_v + rc_r * math.sin(a0), Z_1_FLR + 0.72)
        g1 = (rc_u + rc_r * math.cos(a1), rc_v + rc_r * math.sin(a1), Z_1_FLR + 0.72)
        g2 = (rc_u + 0.35 * math.cos(a1), rc_v + 0.35 * math.sin(a1), Z_1_FLR + 1.48)
        g3 = (rc_u + 0.35 * math.cos(a0), rc_v + 0.35 * math.sin(a0), Z_1_FLR + 1.48)
        mb_cy.add_quad_uvz(g0, g1, g2, g3, M["glass"])
    # Central north-south walkway + textured turf planters with mulch edge & sculpted ornamental boxwood hedges!
    mb_cy.add_box(-1.6, 1.6, V_CY_S, rc_v - rc_r - 0.22, Z_1_FLR, Z_1_FLR + 0.05, M["limestone"])
    mb_cy.add_box(-1.6, 1.6, rc_v + rc_r + 0.22, V_CY_N, Z_1_FLR, Z_1_FLR + 0.05, M["limestone"])
    for (pu0, pu1) in ((-13.8, -5.2), (5.2, 13.8)):
        mb_cy.add_box(pu0, pu1, 1.2, 10.6, Z_1_FLR, Z_1_FLR + 0.42, M["brick_17"])
        mb_cy.add_box(pu0 - 0.06, pu1 + 0.06, 1.14, 10.66, Z_1_FLR + 0.42, Z_1_FLR + 0.50, M["limestone"])
        mb_cy.add_box(pu0 + 0.22, pu1 - 0.22, 1.42, 10.38, Z_1_FLR + 0.43, Z_1_FLR + 0.48, M["mulch"])
        mb_cy.add_box(pu0 + 0.65, pu1 - 0.65, 1.85, 9.95, Z_1_FLR + 0.48, Z_1_FLR + 0.53, M["greenery"])
        # Organic clustered ornamental boxwood shrubs inside corners & perimeter of planters
        for su in (pu0 + 1.1, 0.5 * (pu0 + pu1), pu1 - 1.1):
            for sv in (2.3, 9.5):
                mb_cy.add_cylinder(su, sv, Z_1_FLR + 0.48, Z_1_FLR + 1.05, 0.48, 0.36, M["shrub"], segs=12)
                mb_cy.add_cylinder(su + 0.28, sv + 0.15, Z_1_FLR + 0.48, Z_1_FLR + 0.92, 0.34, 0.24, M["shrub"], segs=10)
    # Clean radial glazing ribs on the circular rotunda skylight cone
    for k in range(8):
        ang = 2 * math.pi * k / 8
        p0 = (rc_u + rc_r * math.cos(ang), rc_v + rc_r * math.sin(ang), Z_1_FLR + 0.74)
        p1 = (rc_u + 0.35 * math.cos(ang), rc_v + 0.35 * math.sin(ang), Z_1_FLR + 1.48)
        mb_cy.add_tube_segment(p0, p1, 0.038, M["frame_dark"], segs=8)
    mb_cy.add_cylinder(rc_u, rc_v, Z_1_FLR + 1.44, Z_1_FLR + 1.54, 0.40, 0.36, M["frame_dark"], segs=16)
    # Courtyard benches
    add_bench(mb_cy, -4.6, -2.4, 3.0, 3.55, Z_1_FLR, M["oak"], M["frame_dark"])
    add_bench(mb_cy, 2.4, 4.6, 3.0, 3.55, Z_1_FLR, M["oak"], M["frame_dark"])
    mb_cy.build()

    # =======================================================================
    # 4. ACCURATE MULTI-ZONE ROOF SYSTEM (Aerial + 2018 LiDAR Matched!)
    # =======================================================================
    mb_roof = MeshBuilder("SC_Roof_Assembly", sub_cols["SC_Roof"], root,
                          [M["roof_tile"], M["roof_flat"], M["limestone"], M["penthouse"],
                           M["frame_dark"], M["eave_dark"]])

    def add_hipped_prism(u0, u1, v0, v1, z_eave, r_u0, r_u1, r_v0, r_v1, z_ridge, mat):
        """Build a clean watertight 4-slope hipped roof volume (eave rect -> ridge rect/line)."""
        b = [(u0, v0, z_eave), (u1, v0, z_eave), (u1, v1, z_eave), (u0, v1, z_eave)]
        t = [(r_u0, r_v0, z_ridge), (r_u1, r_v0, z_ridge), (r_u1, r_v1, z_ridge), (r_u0, r_v1, z_ridge)]
        # South, East, North, West slopes
        mb_roof.add_quad_uvz(b[0], b[1], t[1], t[0], mat)
        mb_roof.add_quad_uvz(b[1], b[2], t[2], t[1], mat)
        mb_roof.add_quad_uvz(b[2], b[3], t[3], t[2], mat)
        mb_roof.add_quad_uvz(b[3], b[0], t[0], t[3], mat)
        # Top cap if non-degenerate
        if (r_u1 - r_u0) > 0.05 and (r_v1 - r_v0) > 0.05:
            mb_roof.add_quad_uvz(t[0], t[1], t[2], t[3], mat)
        # Bottom soffit cap
        mb_roof.add_quad_uvz(b[3], b[2], b[1], b[0], M["eave_dark"])

    ov = 1.05
    z_re17 = Z_17_EAVE + 0.25  # 11.30m eave top
    # (A) 1917 Main South Wing Hipped Roof (ridge Z = 15.65m along v = -11.6m)
    add_hipped_prism(U_W17 - ov, U_E17 + ov, V_S_REC - ov, V_CY_S + ov * 0.65, z_re17,
                     -18.8, 18.8, -11.8, -11.4, 15.65, M["roof_tile"])
    # (B) SW & SE Projecting Front Pavilion Hips (projecting south to V_S_PAV - ov!)
    add_hipped_prism(U_W17 - ov, U_PAV_W + ov, V_S_PAV - ov, -11.4, z_re17,
                     -21.1, -20.8, -19.2, -11.5, 14.85, M["roof_tile"])
    add_hipped_prism(U_PAV_E - ov, U_E17 + ov, V_S_PAV - ov, -11.4, z_re17,
                     20.8, 21.1, -19.2, -11.5, 14.85, M["roof_tile"])
    # (C) 1917 West Wing & East Wing Hipped Roofs (running north along courtyard to V_JUNC + ov)
    add_hipped_prism(U_W17 - ov, U_CY_W + ov * 0.65, -11.6, V_JUNC + ov, z_re17,
                     -22.2, -21.9, -11.4, 10.6, 14.55, M["roof_tile"])
    add_hipped_prism(U_CY_E - ov * 0.65, U_E17 + ov, -11.6, V_JUNC + ov, z_re17,
                     21.9, 22.2, -11.4, 10.6, 14.55, M["roof_tile"])

    # (D) South-Roof Inner Mechanical Flat Deck & 4 White Penthouses/Vents (tucked seamlessly into slope!)
    mb_roof.add_box(-9.6, 9.6, -5.1, -1.78, 11.40, 12.42, M["roof_flat"])
    mb_roof.add_box(-9.75, 9.75, -5.20, -1.72, 12.42, 12.64, M["penthouse"])
    # 4 white louvered mechanical penthouses with pale metal tops along ridge (Z up to 16.20m -> LiDAR p99=16.33m!)
    for (pu0, pu1, pv0, pv1, zh) in (
        (-8.6, -4.4, -10.5, -7.0, 16.15),
        (-2.6, -0.7, -10.3, -7.2, 15.95),
        (1.0, 2.7, -10.3, -7.2, 15.95),
        (4.4, 8.6, -10.5, -7.0, 16.15),
    ):
        mb_roof.add_box(pu0, pu1, pv0, pv1, 13.00, zh, M["penthouse"])
        mb_roof.add_box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv1 + 0.06, zh, zh + 0.10, M["penthouse"])
        for lz in (zh - 0.55, zh - 1.05):
            mb_roof.add_box(pu0 + 0.20, pu1 - 0.20, pv0 - 0.04, pv1 + 0.04, lz, lz + 0.24, M["frame_dark"])
    # Small white roof vent on East wing (visible in aerial_sc_zoom.png)
    mb_roof.add_box(21.4, 22.5, -3.5, -2.5, 13.8, 15.1, M["penthouse"])

    # (E) 1994 North Addition Roof — U-shaped terracotta sloped rim around recessed flat gray membrane roof!
    ov94 = 0.78
    z_re94 = Z_94_EAVE + 0.22  # 10.77m
    z_r94 = 12.60              # Top of sloped terracotta rim
    # Recessed flat gray membrane roof tucked cleanly inside the terracotta U-rim
    mb_roof.add_box(-21.9, 22.0, V_CY_N + 0.15, 25.15, 10.45, 11.82, M["roof_flat"])
    # Pale inner parapet walls tucked strictly inside terracotta ridge line
    mb_roof.add_box(-21.95, 22.05, 25.00, 25.25, 11.82, z_r94 - 0.02, M["limestone"])
    mb_roof.add_box(-22.00, -21.75, V_JUNC, 25.25, 11.82, z_r94 - 0.02, M["limestone"])
    mb_roof.add_box(21.85, 22.10, V_JUNC, 25.25, 11.82, z_r94 - 0.02, M["limestone"])
    mb_roof.add_box(U_CY_W, U_CY_E, V_CY_N - 0.15, V_CY_N + 0.22, 10.45, 12.02, M["limestone"])
    # North sloped terracotta hip skirt
    mb_roof.add_quad_uvz((U_W94 - ov94, V_N94 + ov94, z_re94), (U_E94 + ov94, V_N94 + ov94, z_re94),
                         (22.1, 25.25, z_r94), (-22.0, 25.25, z_r94), M["roof_tile"])
    # West sloped terracotta skirt
    mb_roof.add_quad_uvz((U_W94 - ov94, V_JUNC, z_re94), (U_W94 - ov94, V_N94 + ov94, z_re94),
                         (-22.0, 25.25, z_r94), (-22.0, V_JUNC, z_r94), M["roof_tile"])
    # East sloped terracotta skirt
    mb_roof.add_quad_uvz((U_E94 + ov94, V_N94 + ov94, z_re94), (U_E94 + ov94, V_JUNC, z_re94),
                         (22.1, V_JUNC, z_r94), (22.1, 25.25, z_r94), M["roof_tile"])
    # Courtyard-facing north wing sloped eave strip (trimmed cleanly to [U_CY_W, U_CY_E])
    mb_roof.add_quad_uvz((U_CY_W, V_CY_N - 0.65, z_re94), (U_CY_E, V_CY_N - 0.65, z_re94),
                         (U_CY_E, V_CY_N + 0.20, 12.02), (U_CY_W, V_CY_N + 0.20, 12.02), M["roof_tile"])
    # Subtle low roof drains/exhaust caps on North flat roof (no oversized cubes!)
    for du in (-14.0, 0.0, 14.0):
        mb_roof.add_cylinder(du, 23.8, 11.82, 12.18, 0.22, 0.26, M["penthouse"], segs=12)
    mb_roof.build()

    # =======================================================================
    # 5. COMPLETE WALKABLE MULTI-FLOOR INTERIOR (G, 1st, 2nd + STAIRS/ELEV)
    # =======================================================================
    # Floor Slab & Ceiling Helper (cuts clean courtyard & stairwell openings!)
    def add_wing_slab(mb, z0, z1, mat_top, mat_bot, include_courtyard=False, cutout_south_vestibule=False, cutout_stairs=True):
        """Build 100% DISJOINT non-overlapping slab rectangles (ZERO coplanar z-fighting!)
        with clean architectural cutouts for Courtyard, S02, S03, S04, Elevator E01, and 1H02 vestibule.
        """
        fm = {'+z': mat_top, '-z': mat_bot}
        # 1. SW & SE Projecting Pavilions (v in [V_S_PAV+0.35, V_S_REC+0.35])
        mb.add_box(U_W17 + 0.35, U_PAV_W, V_S_PAV + 0.35, V_S_REC + 0.35, z0, z1, mat_top, fm)
        mb.add_box(U_PAV_E, U_E17 - 0.35, V_S_PAV + 0.35, V_S_REC + 0.35, z0, z1, mat_top, fm)
        # 2. South Band south of main E-W corridor (v in [V_S_REC+0.35, V_SCORR_S = -13.34])
        if cutout_south_vestibule:
            mb.add_box(U_W17 + 0.35, -3.05, V_S_REC + 0.35, -16.15, z0, z1, mat_top, fm)
            mb.add_box(3.05, U_E17 - 0.35, V_S_REC + 0.35, -16.15, z0, z1, mat_top, fm)
            mb.add_box(U_W17 + 0.35, U_E17 - 0.35, -16.15, V_SCORR_S, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W17 + 0.35, U_E17 - 0.35, V_S_REC + 0.35, V_SCORR_S, z0, z1, mat_top, fm)
        # 3. Main E-W Corridor Band (v in [V_SCORR_S = -13.34, V_SCORR_N = -9.84])
        #    Cut out SW Stairwell S02 (u < -22.2) and SE Stairwell S03 (u > +22.2) cleanly!
        if cutout_stairs:
            mb.add_box(-22.20, 22.20, V_SCORR_S, V_SCORR_N, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W17 + 0.35, U_E17 - 0.35, V_SCORR_S, V_SCORR_N, z0, z1, mat_top, fm)
        # 4. Middle Block Band (v in [V_SCORR_N = -9.84, V_CY_S = -1.78])
        #    Cut out East Elevator Shaft E01 (u in [22.4, 25.2], v in [-8.4, -5.8]) if cutout_stairs!
        if cutout_stairs:
            mb.add_box(U_W17 + 0.35, 22.40, V_SCORR_N, V_CY_S, z0, z1, mat_top, fm)
            mb.add_box(22.40, U_E17 - 0.35, V_SCORR_N, -8.40, z0, z1, mat_top, fm)
            mb.add_box(25.20, U_E17 - 0.35, -8.40, -5.80, z0, z1, mat_top, fm)
            mb.add_box(22.40, U_E17 - 0.35, -5.80, V_CY_S, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W17 + 0.35, U_E17 - 0.35, V_SCORR_N, V_CY_S, z0, z1, mat_top, fm)
        # 5. West & East Courtyard Flank Wings (strictly v in [V_CY_S = -1.78, V_CY_N = +13.75] — ZERO overlap!)
        mb.add_box(U_W17 + 0.35, U_CY_W, V_CY_S, V_CY_N, z0, z1, mat_top, fm)
        mb.add_box(U_CY_E, U_E17 - 0.35, V_CY_S, V_CY_N, z0, z1, mat_top, fm)
        # 6. Transition Strip (v in [V_CY_N = +13.75, V_JUNC = +15.375]) spanning full 1917 outer width
        mb.add_box(U_W17 + 0.35, U_E17 - 0.35, V_CY_N, V_JUNC - 0.20, z0, z1, mat_top, fm)
        # 7. North 1994 Addition (strictly v in [V_JUNC - 0.20, V_N94 - 0.35]) with NE Stairwell S04 cutout!
        if cutout_stairs:
            mb.add_box(U_W94 + 0.35, 21.55, V_JUNC - 0.20, V_N94 - 0.35, z0, z1, mat_top, fm)
            mb.add_box(21.55, U_E94 - 0.35, V_JUNC - 0.20, 22.85, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W94 + 0.35, U_E94 - 0.35, V_JUNC - 0.20, V_N94 - 0.35, z0, z1, mat_top, fm)
        if include_courtyard:
            mb.add_box(U_CY_W, U_CY_E, V_CY_S, V_CY_N, z0, z1, mat_top, fm)

    # -----------------------------------------------------------------------
    # 5A. CIRCULATION CORE — 3 WALKABLE STAIRWELLS (S02, S03, S04) + ELEVATOR
    # -----------------------------------------------------------------------
    mb_circ = MeshBuilder("SC_Interior_Stairs_And_Elevator", sub_cols["SC_Interior_Circulation"], root,
                          [M["terrazzo"], M["terrazzo_border"], M["black_iron"], M["alum"],
                           M["oak"], M["plaster"], M["glass"], M["brass"]])
    # SW Stairwell (S02: u in [-27.4, -22.2], v in [-13.2, -10.0]) -> Basement to 1st to 2nd!
    add_switchback_stair(mb_circ, -27.2, -22.3, -13.1, -10.1, Z_B_FLR, Z_1_FLR, 'EW', M["terrazzo"], M["black_iron"])
    add_switchback_stair(mb_circ, -27.2, -22.3, -13.1, -10.1, Z_1_FLR, Z_2_FLR, 'EW', M["terrazzo"], M["black_iron"])
    # SE Stairwell (S03: u in [22.2, 27.4], v in [-13.2, -10.0]) -> Basement to 1st to 2nd!
    add_switchback_stair(mb_circ, 22.3, 27.2, -13.1, -10.1, Z_B_FLR, Z_1_FLR, 'EW', M["terrazzo"], M["black_iron"])
    add_switchback_stair(mb_circ, 22.3, 27.2, -13.1, -10.1, Z_1_FLR, Z_2_FLR, 'EW', M["terrazzo"], M["black_iron"])
    # NE Stairwell (S04: u in [21.7, 25.2], v in [23.0, 28.5]) — visible through 2-story NE corner windows!
    add_switchback_stair(mb_circ, 21.8, 25.1, 23.1, 28.4, Z_B_FLR, Z_1_FLR, 'NS', M["terrazzo"], M["black_iron"])
    add_switchback_stair(mb_circ, 21.8, 25.1, 23.1, 28.4, Z_1_FLR, Z_2_FLR, 'NS', M["terrazzo"], M["black_iron"])
    # Guardrails around NE stairwell opening on 2nd floor
    mb_circ.add_box(21.7, 25.2, 22.95, 23.02, Z_2_FLR, Z_2_FLR + 1.05, M["black_iron"])

    # East Passenger Elevator Shaft & Doors (E01: u in [22.4, 25.2], v in [-8.4, -5.8])
    mb_circ.add_box(22.4, 25.2, -8.4, -8.25, Z_B_FLR, Z_2_CLG, M["plaster"])
    mb_circ.add_box(22.4, 25.2, -5.95, -5.8, Z_B_FLR, Z_2_CLG, M["plaster"])
    mb_circ.add_box(25.05, 25.2, -8.4, -5.8, Z_B_FLR, Z_2_CLG, M["plaster"])
    for zf in (Z_B_FLR, Z_1_FLR, Z_2_FLR):
        # Elevator wall facing corridor (-u) with brushed steel sliding doors
        mb_circ.add_box(22.4, 22.58, -8.25, -7.65, zf, zf + 3.5, M["plaster"])
        mb_circ.add_box(22.4, 22.58, -6.55, -5.95, zf, zf + 3.5, M["plaster"])
        mb_circ.add_box(22.4, 22.58, -7.65, -6.55, zf + 2.25, zf + 3.5, M["plaster"])
        mb_circ.add_box(22.42, 22.50, -7.64, -7.11, zf, zf + 2.24, M["alum"])
        mb_circ.add_box(22.42, 22.50, -7.09, -6.56, zf, zf + 2.24, M["alum"])
        mb_circ.add_box(22.36, 22.42, -6.45, -6.30, zf + 1.05, zf + 1.30, M["brass"])  # call panel
    mb_circ.build()

    # -----------------------------------------------------------------------
    # 5B. BASEMENT / GROUND LEVEL INTERIOR (Z = -1.20 .. +1.68 m)
    # -----------------------------------------------------------------------
    mb_b = MeshBuilder("SC_Interior_Basement_Level", sub_cols["SC_Interior_Basement"], root,
                       [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_cool"],
                        M["oak"], M["walnut"], M["carpet_warm"], M["carpet_blue"], M["limestone"],
                        M["ceiling"], M["led_emit"], M["seat_fabric"], M["seat_gold"],
                        M["whiteboard"], M["screen_pc"], M["alum"], M["black_iron"], M["glass"],
                        M["hvac_metal"]] + BOOK_MATS)
    # Full Basement floor slab (solid everywhere including under stairs & courtyard)
    add_wing_slab(mb_b, Z_B_FLR - 0.15, Z_B_FLR, M["terrazzo"], M["concrete"], include_courtyard=True, cutout_stairs=False)
    # Corridor terrazzo border accents (GH01 south, east/west loops, GH03 north)
    mb_b.add_box(U_CORR_WO, U_CORR_EO, V_SCORR_S, V_SCORR_N, Z_B_FLR, Z_B_FLR + 0.015, M["terrazzo_border"])
    mb_b.add_box(U_CORR_WO, U_CORR_WI, V_SCORR_N, V_NCORR_S, Z_B_FLR, Z_B_FLR + 0.015, M["terrazzo_border"])
    mb_b.add_box(U_CORR_EI, U_CORR_EO, V_SCORR_N, V_NCORR_S, Z_B_FLR, Z_B_FLR + 0.015, M["terrazzo_border"])

    # Smooth 48-Segment Curved Central Basement Circular Rotunda Hub (sealed to skylight collar!)
    rc_u, rc_v = 0.0, 6.2
    segs_rot = 48
    for k in range(segs_rot):
        ang0 = 2 * math.pi * k / segs_rot
        ang1 = 2 * math.pi * (k + 1) / segs_rot
        # Wide open portals on South (k in 34..37) and North (k in 10..13)
        if k in (10, 11, 12, 13, 34, 35, 36, 37):
            continue
        ri, ro = 3.12, 3.42
        p0i = (rc_u + ri * math.cos(ang0), rc_v + ri * math.sin(ang0))
        p1i = (rc_u + ri * math.cos(ang1), rc_v + ri * math.sin(ang1))
        p0o = (rc_u + ro * math.cos(ang0), rc_v + ro * math.sin(ang0))
        p1o = (rc_u + ro * math.cos(ang1), rc_v + ro * math.sin(ang1))
        fo = mb_b.add_quad_uvz((*p0o, Z_B_FLR), (*p1o, Z_B_FLR), (*p1o, Z_B_CLG), (*p0o, Z_B_CLG), M["limestone"])
        fi = mb_b.add_quad_uvz((*p1i, Z_B_FLR), (*p0i, Z_B_FLR), (*p0i, Z_B_CLG), (*p1i, Z_B_CLG), M["limestone"])
        if fo: fo.smooth = True
        if fi: fi.smooth = True
        mb_b.add_quad_uvz((*p0o, Z_B_CLG), (*p1o, Z_B_CLG), (*p1i, Z_B_CLG), (*p0i, Z_B_CLG), M["limestone"])
    # Central circular oak study table + 6 realistic 4-legged footed stools with brass footrest rings!
    mb_b.add_cylinder(rc_u, rc_v, Z_B_FLR, Z_B_FLR + 0.06, 0.65, 0.55, M["walnut"], segs=24)
    mb_b.add_cylinder(rc_u, rc_v, Z_B_FLR + 0.06, Z_B_FLR + 0.72, 0.36, 0.36, M["walnut"], segs=24)
    mb_b.add_cylinder(rc_u, rc_v, Z_B_FLR + 0.72, Z_B_FLR + 0.78, 1.38, 1.38, M["oak"], segs=36)
    for k in range(6):
        ang = 2 * math.pi * k / 6 + 0.3
        cu, cv = rc_u + 1.88 * math.cos(ang), rc_v + 1.88 * math.sin(ang)
        # 4 splayed tubular steel legs + circular footrest ring + smooth upholstered 24-seg cushion!
        for l_i in range(4):
            la = 2 * math.pi * l_i / 4 + 0.4
            mb_b.add_tube_segment((cu + 0.14 * math.cos(la), cv + 0.14 * math.sin(la), Z_B_FLR + 0.43),
                                  (cu + 0.21 * math.cos(la), cv + 0.21 * math.sin(la), Z_B_FLR), 0.015, M["black_iron"], segs=6)
        mb_b.add_cylinder(cu, cv, Z_B_FLR + 0.16, Z_B_FLR + 0.185, 0.19, 0.19, M["alum"], segs=16)
        mb_b.add_cylinder(cu, cv, Z_B_FLR + 0.42, Z_B_FLR + 0.49, 0.24, 0.23, M["seat_gold"], segs=24)

    # COMPLETE BASEMENT ROOM LAYOUT (Per BOT Exhibit C p.12 — ZERO empty unpartitioned voids!)
    # Corridor Walls (GH01 south, East/West double-loaded corridors, GH03 north, GH05 central to Rotunda!)
    add_partition(mb_b, 'u', V_SCORR_S, U_CORR_WO, U_CORR_EO, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-17.5, -10.8, -5.6, 0.0, 5.6, 10.8, 17.5], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'u', V_SCORR_N, U_CORR_WI, U_CORR_EI, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-12.5, -5.8, 0.0, 5.8, 12.5], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', U_CORR_WO, V_SCORR_N, V_JUNC, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-4.3, 2.7, 9.7], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', U_CORR_WI, V_SCORR_N, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.5, 0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', U_CORR_EO, V_SCORR_N, -8.40, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'v', U_CORR_EO, -5.80, V_JUNC, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-3.8, 2.7, 9.7], wood_mat=M["oak"], glass_mat=M["glass"])
    # Clean East Elevator alcove return walls connecting corridor to elevator shaft (v=-8.40 & v=-5.80)
    add_partition(mb_b, 'u', -8.40, U_CORR_EO, 22.45, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'u', -5.80, U_CORR_EO, 22.45, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'v', U_CORR_EI, V_SCORR_N, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.5, 0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])

    # Basement West & East Outer Wings (G002, G008, G014 West; G054, G060, G064 East) + Inner Rooms (G003-G015, G051-G063)
    for pv in (-2.55, 4.45, 11.50):
        add_partition(mb_b, 'u', pv, U_W17 + 0.42, U_CORR_WO, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
        add_partition(mb_b, 'u', pv, U_CORR_EO, U_E17 - 0.42, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    # Close East wall behind elevator shaft cleanly to exterior wall
    add_partition(mb_b, 'u', -5.80, 25.15, U_E17 - 0.42, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    for vc in (-5.8, 1.0, 8.0):
        mb_b.add_box(U_W17 + 0.45, U_CORR_WO - 0.1, vc - 3.0, vc + 3.0, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
        add_conference_table(mb_b, -24.6, vc, Z_B_FLR, 2.2, 3.2, M["oak"], M["black_iron"], M["seat_fabric"])
    # East-wing conference rooms G060 & G064 (v=1.0, 8.0) + office G054 cleanly NORTH of Elevator E01 (v in [-5.70, -2.65])
    for vc in (1.0, 8.0):
        mb_b.add_box(U_CORR_EO + 0.1, U_E17 - 0.45, vc - 3.0, vc + 3.0, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
        add_conference_table(mb_b, 24.6, vc, Z_B_FLR, 2.2, 3.2, M["oak"], M["black_iron"], M["seat_fabric"])
    mb_b.add_box(U_CORR_EO + 0.1, U_E17 - 0.45, -5.68, -2.68, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
    add_desk_chair_set(mb_b, 25.0, -4.2, Z_B_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
    # Basement Inner Courtyard Ring Rooms (G003-G015 West, G051-G063 East)
    add_partition(mb_b, 'v', U_CY_W, V_SCORR_N, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'v', U_CY_E, V_SCORR_N, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    for pv in (2.35, 5.85, 9.35):
        add_partition(mb_b, 'u', pv, U_CORR_WI, U_CY_W, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
        add_partition(mb_b, 'u', pv, U_CY_E, U_CORR_EI, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    for vc in (0.6, 4.1, 7.6, 11.1):
        add_desk_chair_set(mb_b, -17.7, vc, Z_B_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)
        add_desk_chair_set(mb_b, 17.7, vc, Z_B_FLR, 'E', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)

    # Basement Inner South Courtyard Rooms (G029, G035, G039, G041) & Central Hallway GH05 -> Rotunda!
    add_partition(mb_b, 'u', V_CY_S, U_CY_W, -1.75, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'u', V_CY_S, 1.75, U_CY_E, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    # Enclose spaces flanking Rotunda (u < -3.45 and u > +3.45) into clean bright study/archive bays (ZERO dark cavern!)
    add_partition(mb_b, 'v', -1.75, V_SCORR_N, 3.1, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', 1.75, V_SCORR_N, 3.1, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', -8.8, V_SCORR_N, V_CY_S, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'v', 8.8, V_SCORR_N, V_CY_S, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'v', -3.6, V_CY_S, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[6.2], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', 3.6, V_CY_S, V_CY_N, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[6.2], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'u', V_CY_N, U_CY_W, -1.75, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    add_partition(mb_b, 'u', V_CY_N, 1.75, U_CY_E, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    for mu in (-12.5, -5.3, 5.3, 12.5):
        mb_b.add_box(mu - 3.2, mu + 3.2, V_SCORR_N + 0.1, V_CY_S - 0.1, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
        add_conference_table(mb_b, mu, -5.8, Z_B_FLR, 2.4, 1.3, M["oak"], M["black_iron"], M["seat_fabric"])
    # Archive / Language Lab study bays flanking Rotunda (u=-9.8 & u=+9.8, v=6.2)
    for su in (-9.8, 9.8):
        mb_b.add_box(su - 5.5, su + 5.5, V_CY_S + 0.1, V_CY_N - 0.1, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_blue"])
        add_conference_table(mb_b, su, 3.0, Z_B_FLR, 3.2, 1.4, M["oak"], M["black_iron"], M["seat_gold"])
        add_conference_table(mb_b, su, 9.0, Z_B_FLR, 3.2, 1.4, M["oak"], M["black_iron"], M["seat_gold"])

    # Basement SW Suite (G020-G025 + GH02 hall: u in [-27.4, -14.0], v in [-23.9, -13.4])
    mb_b.add_box(U_W17 + 0.45, -14.1, V_S_PAV + 0.45, V_SCORR_S - 0.1, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
    add_partition(mb_b, 'u', -18.8, U_W17 + 0.42, -14.0, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-24.0, -17.5], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_b, 'v', -21.0, V_S_PAV + 0.42, V_SCORR_S, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"],
                  door_centers=[-16.2], wood_mat=M["oak"], glass_mat=M["glass"])
    add_desk_chair_set(mb_b, -24.2, -21.6, Z_B_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
    add_desk_chair_set(mb_b, -17.5, -21.6, Z_B_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
    add_conference_table(mb_b, -17.5, -16.0, Z_B_FLR, 2.6, 1.3, M["oak"], M["black_iron"], M["seat_fabric"])
    add_desk_chair_set(mb_b, -24.2, -16.0, Z_B_FLR, 'S', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])

    # South Basement Classrooms (G030, G032, G036, G038, G040 — ±3.05 aligned plumb with 1F Lobby 1H02!)
    for du in (-14.0, -8.2, -3.05, 3.05, 8.2, 14.1):
        add_partition(mb_b, 'v', du, V_S_REC + 0.4, V_SCORR_S, Z_B_FLR, Z_B_CLG, M["plaster"], M["oak"])
    for cu in (-11.0, -5.6, 5.6, 11.0):
        add_conference_table(mb_b, cu, -17.5, Z_B_FLR, 2.4, 1.2, M["oak"], M["black_iron"], M["seat_fabric"])
    # G046 Computer Lab (u in [14.3, 27.3], v in [-23.9, -13.5])
    mb_b.add_box(14.3, 27.3, -23.9, -13.5, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_blue"])
    for row_v in (-21.8, -19.2, -16.6):
        for col_u in (16.5, 19.0, 21.5, 24.0, 25.8):
            add_desk_chair_set(mb_b, col_u, row_v, Z_B_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"],
                               M["screen_pc"], width=1.35, depth=0.68)
    mb_b.add_box(18.0, 23.0, -13.6, -13.48, Z_B_FLR + 1.0, Z_B_FLR + 2.35, M["whiteboard"])

    # Basement Grad Hub (G063, G073 — u in [0.5, 18.8], v in [14.0, 23.2])
    mb_b.add_box(0.5, 18.8, 14.0, 23.2, Z_B_FLR, Z_B_FLR + 0.015, M["carpet_warm"])
    add_partition(mb_b, 'u', 23.3, 0.5, 18.8, Z_B_FLR, Z_B_CLG, M["plaster_cool"], M["oak"],
                  door_centers=[5.0, 14.5], wood_mat=M["oak"], glass_mat=M["glass"])
    add_conference_table(mb_b, 5.5, 18.5, Z_B_FLR, 3.6, 1.4, M["oak"], M["black_iron"], M["seat_gold"])
    add_conference_table(mb_b, 13.5, 18.5, Z_B_FLR, 3.6, 1.4, M["oak"], M["black_iron"], M["seat_gold"])

    # Basement Mechanical Room G097 (u in [-17.5, -0.5], v in [15.5, 28.3]) — Realistic AHU & ducts!
    add_partition(mb_b, 'v', -0.5, 15.0, 28.4, Z_B_FLR, Z_B_CLG, M["plaster_cool"], M["black_iron"])
    add_partition(mb_b, 'u', 15.0, -17.5, -0.5, Z_B_FLR, Z_B_CLG, M["plaster_cool"], M["black_iron"],
                  door_centers=[-9.0], wood_mat=M["walnut"], glass_mat=M["glass"])
    mb_b.add_box(-15.5, -9.5, 20.0, 25.0, Z_B_FLR, Z_B_FLR + 2.15, M["hvac_metal"])
    mb_b.add_box(-7.5, -2.5, 21.0, 26.0, Z_B_FLR, Z_B_FLR + 1.95, M["hvac_metal"])
    mb_b.add_box(-16.0, -2.0, 17.5, 18.6, Z_B_FLR + 2.0, Z_B_FLR + 2.55, M["hvac_metal"])

    # Basement Ceiling Troffer Panels
    for tu in (-20.4, -10.0, 0.0, 10.0, 20.4):
        for tv in (-11.6, 0.0, 18.5):
            mb_b.add_box(tu - 0.6, tu + 0.6, tv - 0.25, tv + 0.25, Z_B_CLG - 0.04, Z_B_CLG, M["led_emit"])
    mb_b.build()

    # -----------------------------------------------------------------------
    # 5C. FIRST FLOOR INTERIOR (Z = +1.85 .. +5.70 m — HERO LEVEL!)
    # -----------------------------------------------------------------------
    mb_f1 = MeshBuilder("SC_Interior_Floor1_Level", sub_cols["SC_Interior_Floor1"], root,
                        [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_cool"],
                         M["oak"], M["walnut"], M["carpet_warm"], M["carpet_blue"], M["limestone"],
                         M["tile_restroom"], M["ceiling"], M["led_emit"], M["pendant_emit"],
                         M["seat_fabric"], M["seat_gold"], M["seat_burgundy"], M["whiteboard"],
                         M["chalkboard"], M["screen_pc"], M["alum"], M["black_iron"], M["glass"],
                         M["brass"], M["porcelain"], M["stall_div"]] + BOOK_MATS)

    # First Floor Slab (with clean south entry vestibule stair cutout!)
    add_wing_slab(mb_f1, Z_B_CLG, Z_1_FLR, M["terrazzo"], M["ceiling"], include_courtyard=False, cutout_south_vestibule=True)
    # Separate First-Floor Ceiling / Second-Floor Structural Slab object so Floor-1 Cutaway renders bright & crisp!
    mb_c1 = MeshBuilder("SC_Slab_Floor2_Base", sub_cols["SC_Interior_Floor2"], root, [M["terrazzo"], M["ceiling"]])
    add_wing_slab(mb_c1, Z_1_CLG, Z_2_FLR, M["terrazzo"], M["ceiling"], include_courtyard=False, cutout_south_vestibule=False)
    mb_c1.build()

    # Historic Terrazzo Border Flooring in Main Corridors (1H01, 1H02, 1H05)
    mb_f1.add_box(-21.4, 21.4, V_SCORR_S + 0.2, V_SCORR_N - 0.2, Z_1_FLR, Z_1_FLR + 0.012, M["terrazzo_border"])
    mb_f1.add_box(-21.2, 21.2, V_SCORR_S + 0.45, V_SCORR_N - 0.45, Z_1_FLR, Z_1_FLR + 0.018, M["terrazzo"])
    # Grand South Entry Vestibule & Interior Steps (1H02: u in [-3.05, 3.05], v in [-21.35, -16.15])
    # Steps rise cleanly from portico landing Z=1.15 up 8 wide limestone steps to First Floor Z=2.55!
    mb_f1.add_box(-3.02, 3.02, -21.35, -18.75, 1.00, 1.16, M["limestone"])
    for k in range(8):
        zk = 1.15 + (Z_1_FLR - 1.15) * (k + 1) / 8.0
        va = -18.75 + k * 0.325
        mb_f1.add_box(-2.98, 2.98, va, va + 0.34, 1.10, zk, M["limestone"])
    # Open tubular brass handrails with vertical posts (left, center, right — NO solid brass wall!)
    for rx in (-2.75, 0.0, 2.75):
        mb_f1.add_cylinder(rx, -18.70, 1.15, 2.08, 0.022, 0.022, M["brass"], segs=10)
        mb_f1.add_cylinder(rx, -17.45, 1.85, 2.78, 0.022, 0.022, M["brass"], segs=10)
        mb_f1.add_cylinder(rx, -16.20, 2.55, 3.48, 0.022, 0.022, M["brass"], segs=10)
        mb_f1.add_tube_segment((rx, -18.70, 2.08), (rx, -16.20, 3.48), 0.026, M["brass"])
        mb_f1.add_tube_segment((rx, -18.70, 1.68), (rx, -16.20, 3.08), 0.016, M["brass"])
    # Continuous SMOOTH SLOPED oak wainscoting along South Lobby 1H02 walls following exact stair pitch!
    # Uses exact watertight skewed prism quads (ZERO sawtooth steps, ZERO plaster bleed!)
    def add_sloped_prism_u(mb, u0, u1, v0, v1, zb0, zt0, zb1, zt1, mat):
        p000 = (u0, v0, zb0); p100 = (u1, v0, zb0); p110 = (u1, v1, zb1); p010 = (u0, v1, zb1)
        p001 = (u0, v0, zt0); p101 = (u1, v0, zt0); p111 = (u1, v1, zt1); p011 = (u0, v1, zt1)
        mb.add_quad_uvz(p000, p100, p101, p001, mat)  # -v
        mb.add_quad_uvz(p110, p010, p011, p111, mat)  # +v
        mb.add_quad_uvz(p010, p000, p001, p011, mat)  # -u
        mb.add_quad_uvz(p100, p110, p111, p101, mat)  # +u
        mb.add_quad_uvz(p010, p110, p100, p000, mat)  # -z
        mb.add_quad_uvz(p001, p101, p111, p011, mat)  # +z

    for su in (-3.05, 3.05):
        # Clean flush plaster wall from Z_B_CLG..Z_1_CLG (zero stray baseboard on lobby side; baseboard ONLY on outer room side!)
        mb_f1.add_wall_with_openings('v', su - PART_T * 0.5, PART_T, -21.3, V_SCORR_S, Z_B_CLG, Z_1_CLG, [],
                                     M["plaster"], M["plaster"], M["plaster"])
        sgn_w = 1.0 if su < 0 else -1.0  # inward toward lobby center
        # Oak baseboard ONLY on outer room side (SC 134 West / SC 136 East) at Z_1_FLR..Z_1_FLR+0.13
        u_out0 = su - sgn_w * (PART_T * 0.5)
        u_out1 = su - sgn_w * (PART_T * 0.5 + 0.016)
        mb_f1.add_box(min(u_out0, u_out1), max(u_out0, u_out1), -21.3, V_SCORR_S, Z_1_FLR, Z_1_FLR + 0.13, M["oak"])
        u_wall = su + sgn_w * 0.082       # 2 mm proud of plaster wall (0.080) — zero z-fighting!
        u_panel = su + sgn_w * 0.118      # 3.8 cm proud of plaster wall (clean oak wainscoting face)
        u_cap = su + sgn_w * 0.145        # 2.7 cm proud top cap rail molding
        ua, ub = min(u_wall, u_panel), max(u_wall, u_panel)
        ca, cb = min(u_wall, u_cap), max(u_wall, u_cap)
        # 1. Lower landing wainscoting & cap rail (v = -21.25 .. -18.75, z = 1.15 .. 2.40)
        mb_f1.add_box(ua, ub, -21.25, -18.75, 1.12, 2.38, M["oak"])
        mb_f1.add_box(ca, cb, -21.25, -18.75, 2.36, 2.44, M["walnut"])
        # 2. Smooth diagonal sloped ramp wainscoting & cap rail (v = -18.75 .. -16.15, z: 1.12..2.38 -> 2.52..3.78)
        add_sloped_prism_u(mb_f1, ua, ub, -18.75, -16.15, 1.12, 2.38, Z_1_FLR - 0.04, Z_1_FLR + 1.23, M["oak"])
        add_sloped_prism_u(mb_f1, ca, cb, -18.75, -16.15, 2.36, 2.44, Z_1_FLR + 1.21, Z_1_FLR + 1.29, M["walnut"])
        # 3. Upper lobby wainscoting & cap rail (v = -16.15 .. V_SCORR_S - 0.08, z = 2.55 .. 3.80)
        mb_f1.add_box(ua, ub, -16.15, V_SCORR_S - 0.08, Z_1_FLR, Z_1_FLR + 1.23, M["oak"])
        mb_f1.add_box(ca, cb, -16.15, V_SCORR_S - 0.08, Z_1_FLR + 1.21, Z_1_FLR + 1.29, M["walnut"])
    # Purdue Lobby Directory Board on West wall of 1H02 (mounted cleanly above wainscoting cap rail!) + Hanging Globes
    mb_f1.add_box(-2.97, -2.89, -15.9, -14.2, Z_1_FLR + 1.35, Z_1_FLR + 2.45, M["walnut"])
    mb_f1.add_box(-2.89, -2.86, -15.75, -14.35, Z_1_FLR + 1.48, Z_1_FLR + 2.32, M["whiteboard"])
    for pv in (-19.2, -15.4, -11.6):
        mb_f1.add_cylinder(0.0, pv, Z_1_CLG - 0.95, Z_1_CLG, 0.02, 0.02, M["brass"], segs=8)
        mb_f1.add_cylinder(0.0, pv, Z_1_CLG - 1.25, Z_1_CLG - 0.95, 0.22, 0.22, M["pendant_emit"], segs=16)

    # First Floor Main Corridor Walls (1H01 South, West, East + 1H05 North)
    add_partition(mb_f1, 'u', V_SCORR_S, U_CORR_WO, -3.05, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-18.0, -11.5, -5.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'u', V_SCORR_S, 3.05, U_CORR_EO, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[5.8, 11.5, 18.0], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'u', V_SCORR_N, U_CORR_WI, U_CORR_EI, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-13.5, -8.5, -3.5, 3.0, 9.5, 14.5], wood_mat=M["oak"], glass_mat=M["glass"])
    # West corridor walls (1H01)
    add_partition(mb_f1, 'v', U_CORR_WO, V_SCORR_N, V_JUNC, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-6.0, 2.5, 10.5], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'v', U_CORR_WI, V_SCORR_N, V_CY_N, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.5, 0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])
    # East corridor walls (1H01 — open cleanly across East Elevator E01 alcove v in [-8.40, -5.80]!)
    add_partition(mb_f1, 'v', U_CORR_EO, V_SCORR_N, -8.40, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', U_CORR_EO, -5.80, V_JUNC, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-3.8, 0.8, 4.3, 7.8, 11.3], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'u', -8.40, U_CORR_EO, 22.45, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', -5.80, U_CORR_EO, 22.45, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', U_CORR_EI, V_SCORR_N, V_CY_N, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.5, 0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])
    # North Wing Corridor Walls (1H05: v = V_NCORR_S..V_NCORR_N)
    add_partition(mb_f1, 'u', V_NCORR_N, U_W94 + 3.5, 21.6, Z_1_FLR, Z_1_CLG, M["plaster_cool"], M["oak"],
                  door_centers=[-19.7, -17.5, -12.5, -10.3, -5.3, -3.1, 1.9, 4.1, 9.1, 11.3, 16.3, 18.5],
                  wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'u', V_NCORR_S, -19.2, 19.2, Z_1_FLR, Z_1_CLG, M["plaster_cool"], M["oak"],
                  door_centers=[-14.5, -1.5, 8.5], wood_mat=M["oak"], glass_mat=M["glass"])

    # Oak Chair Rail running along all 1st Floor Historic Corridors
    mb_f1.add_box(U_CORR_WO, -3.1, V_SCORR_S - 0.03, V_SCORR_S + 0.12, Z_1_FLR + 0.95, Z_1_FLR + 1.05, M["oak"])
    mb_f1.add_box(3.1, U_CORR_EO, V_SCORR_S - 0.03, V_SCORR_S + 0.12, Z_1_FLR + 0.95, Z_1_FLR + 1.05, M["oak"])
    mb_f1.add_box(U_CORR_WI, U_CORR_EI, V_SCORR_N - 0.12, V_SCORR_N + 0.03, Z_1_FLR + 0.95, Z_1_FLR + 1.05, M["oak"])

    # --- SOUTH WING SHOWCASE ROOMS (134, 136, 120-128, 146) ---
    # Partitions placed STRICTLY on solid brick piers between the 5 recessed south windows!
    for du in (-14.03, -8.25, 8.25, 14.13):
        add_partition(mb_f1, 'v', du, V_S_REC + 0.42, V_SCORR_S, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    # SC 134 (West of Lobby: Active Seminar / Collaboration Room, u in [-8.25, -3.05])
    mb_f1.add_box(-8.15, -3.15, -21.25, V_SCORR_S - 0.10, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
    add_conference_table(mb_f1, -5.65, -17.3, Z_1_FLR, 2.2, 4.2, M["oak"], M["black_iron"], M["seat_burgundy"])
    mb_f1.add_box(-8.15, -8.06, -19.2, -15.4, Z_1_FLR + 1.05, Z_1_FLR + 2.35, M["whiteboard"])
    add_bookcase(mb_f1, -3.55, -3.18, -19.6, -15.8, Z_1_FLR, M["oak"], BOOK_MATS)

    # SC 136 (East of Lobby: English Dept Reception & Reading Lounge, u in [3.05, 8.25])
    mb_f1.add_box(3.15, 8.15, -21.25, V_SCORR_S - 0.10, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
    # Reception desk
    mb_f1.add_box(4.2, 7.0, -15.6, -14.7, Z_1_FLR, Z_1_FLR + 1.08, M["walnut"])
    mb_f1.add_box(4.15, 7.05, -15.7, -14.65, Z_1_FLR + 1.08, Z_1_FLR + 1.14, M["limestone"])
    # Sculpted 3-cushion Purdue-gold sofa, coffee table WITH 4 REAL LEGS, & open-front varied bookcase!
    add_sculpted_sofa(mb_f1, 4.0, 7.2, -19.85, -18.95, Z_1_FLR, M["seat_gold"], M["walnut"])
    mb_f1.add_box(4.6, 6.6, -18.35, -17.45, Z_1_FLR + 0.42, Z_1_FLR + 0.48, M["oak"])
    for lx in (4.70, 6.50):
        for ly in (-18.25, -17.55):
            mb_f1.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_1_FLR, Z_1_FLR + 0.42, M["black_iron"])
    add_bookcase(mb_f1, 7.75, 8.12, -20.2, -15.4, Z_1_FLR, M["oak"], BOOK_MATS, face_dir='-u')

    # SW Pavilion Suite (120-128) & SE Pavilion Suite (146)
    mb_f1.add_box(U_W17 + 0.45, -14.15, V_S_PAV + 0.45, V_SCORR_S - 0.1, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_blue"])
    mb_f1.add_box(14.25, U_E17 - 0.45, V_S_PAV + 0.45, V_SCORR_S - 0.1, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_blue"])
    add_conference_table(mb_f1, -21.0, -18.8, Z_1_FLR, 4.4, 1.8, M["oak"], M["black_iron"], M["seat_fabric"])
    add_conference_table(mb_f1, 21.0, -18.8, Z_1_FLR, 4.4, 1.8, M["oak"], M["black_iron"], M["seat_fabric"])
    add_desk_chair_set(mb_f1, -11.2, -17.5, Z_1_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
    add_desk_chair_set(mb_f1, 11.2, -17.5, Z_1_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])

    # --- NORTH WING 1ST FLOOR COMPUTER LABS (189, 183, 179 — 36 & 29 stations!) ---
    # Spanning u in [-19.2, +19.2], v in [14.15, 23.35], partitioned at u = -6.4 and u = +6.4!
    for du in (-19.2, -6.4, 6.4, 19.2):
        add_partition(mb_f1, 'v', du, V_CY_N + 0.42, V_NCORR_S, Z_1_FLR, Z_1_CLG, M["plaster_cool"], M["oak"])
    for lab_i, (lu0, lu1) in enumerate(((-19.0, -6.5), (-6.3, 6.3), (6.5, 19.0))):
        mb_f1.add_box(lu0, lu1, 14.2, 23.25, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_blue"])
        # 3 rows of computer workstations facing north whiteboard
        for rv in (16.0, 18.4, 20.8):
            for ci in range(4):
                cu = lu0 + 1.8 + ci * ((lu1 - lu0 - 3.6) / 3.0)
                add_desk_chair_set(mb_f1, cu, rv, Z_1_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"],
                                   M["screen_pc"], width=1.6, depth=0.72)
        # Instructor podium & projection screen on north wall
        mb_f1.add_box(0.5 * (lu0 + lu1) - 2.2, 0.5 * (lu0 + lu1) + 2.2, 23.20, 23.32, Z_1_FLR + 1.05, Z_1_FLR + 2.65, M["whiteboard"])

    # --- NORTH ROW OF 12 FACULTY OFFICES (170-192) ---
    # Partitions strictly on solid brick piers between the 12 north windows!
    north_pier_us = [-21.8, -18.6, -15.0, -11.4, -7.8, -4.2, -0.6, 3.0, 6.6, 10.2, 13.8, 17.4, 21.0]
    for idx in range(len(north_pier_us)):
        add_partition(mb_f1, 'v', north_pier_us[idx], V_NCORR_N, V_N94 - 0.42, Z_1_FLR, Z_1_CLG, M["plaster_cool"], M["oak"])
        if idx < len(north_pier_us) - 1:
            ou = 0.5 * (north_pier_us[idx] + north_pier_us[idx + 1])
            mb_f1.add_box(north_pier_us[idx] + 0.1, north_pier_us[idx + 1] - 0.1, V_NCORR_N + 0.1, V_N94 - 0.45,
                          Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
            add_desk_chair_set(mb_f1, ou, 27.2, Z_1_FLR, 'S', M["oak"], M["black_iron"], M["seat_fabric"],
                               M["screen_pc"], width=1.35, depth=0.68)

    # --- EAST & WEST WING OFFICES (aligned strictly to pier midpoints between ew_main_centers!) ---
    ew_pier_vs = [-6.05, -2.55, 0.95, 4.45, 7.95, 11.50]
    for pv in ew_pier_vs:
        add_partition(mb_f1, 'u', pv, U_W17 + 0.42, U_CORR_WO, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
        if pv > -5.80:
            add_partition(mb_f1, 'u', pv, U_CORR_EO, U_E17 - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', -5.80, 25.15, U_E17 - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    for vc in ew_main_centers[1:6]:
        # East office desk + bookcase (clear of Elevator E01 north wall v=-5.80!)
        mb_f1.add_box(U_CORR_EO + 0.1, U_E17 - 0.45, max(-5.68, vc - 1.65), vc + 1.65, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
        add_desk_chair_set(mb_f1, 24.8, vc, Z_1_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
        add_bookcase(mb_f1, 22.0, 22.4, max(-5.62, vc - 1.2), vc + 1.2, Z_1_FLR, M["oak"], BOOK_MATS)
        # West classroom / office desk
        mb_f1.add_box(U_W17 + 0.45, U_CORR_WO - 0.1, vc - 1.65, vc + 1.65, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
        add_desk_chair_set(mb_f1, -24.8, vc, Z_1_FLR, 'E', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])

    # Inner Courtyard Offices (103-111 West & 155-163 East — partitioned AND furnished!)
    for pv in (2.35, 5.85, 9.35):
        add_partition(mb_f1, 'u', pv, U_CORR_WI, U_CY_W - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
        add_partition(mb_f1, 'u', pv, U_CY_E + 0.42, U_CORR_EI, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    for vc in (0.6, 4.1, 7.6, 11.1):
        add_desk_chair_set(mb_f1, -17.7, vc, Z_1_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)
        add_desk_chair_set(mb_f1, 17.7, vc, Z_1_FLR, 'E', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)

    # Middle Block Restrooms (127A Women's & 129A Men's — COMPLETE with stalls, toilets, vanities & mirrors!)
    add_partition(mb_f1, 'v', -10.5, -9.8, -2.2, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', -13.15, -9.8, -2.2, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', -15.85, -9.8, -2.2, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_restroom_suite(mb_f1, -15.80, -13.20, -9.75, -2.25, Z_1_FLR, Z_1_CLG,
                       M["tile_restroom"], M["limestone"], M["alum"], M["stall_div"], M["porcelain"])
    add_restroom_suite(mb_f1, -13.10, -10.55, -9.75, -2.25, Z_1_FLR, Z_1_CLG,
                       M["tile_restroom"], M["limestone"], M["alum"], M["stall_div"], M["porcelain"])
    for du in (-4.5, 1.5, 7.5, 13.0):
        add_partition(mb_f1, 'v', du, -9.8, -2.2, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    # Furnish 1st-floor middle rooms (131, 135, 139, 141, 143) so cutaway_floor1 is richly populated!
    for mu in (-7.5, -1.5, 4.5, 10.2):
        mb_f1.add_box(mu - 2.6, mu + 2.6, -9.6, -2.3, Z_1_FLR, Z_1_FLR + 0.015, M["carpet_warm"])
        add_conference_table(mb_f1, mu, -6.0, Z_1_FLR, 2.2, 1.2, M["oak"], M["black_iron"], M["seat_fabric"])

    # First Floor Ceiling Troffers
    for tu in (-20.4, -12.0, -5.6, 5.6, 12.0, 20.4):
        for tv in (-17.5, -11.6, 2.0, 18.5, 24.4):
            if abs(tu) < 15.5 and -1.5 < tv < 13.5:
                continue
            mb_f1.add_box(tu - 0.65, tu + 0.65, tv - 0.25, tv + 0.25, Z_1_CLG - 0.04, Z_1_CLG, M["led_emit"])
    mb_f1.build()

    # -----------------------------------------------------------------------
    # 5D. SECOND FLOOR INTERIOR (Z = +5.90 .. +9.85 m — GALLERY + SC 239 + SC 231!)
    # -----------------------------------------------------------------------
    mb_f2 = MeshBuilder("SC_Interior_Floor2_Level", sub_cols["SC_Interior_Floor2"], root,
                        [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_cool"],
                         M["oak"], M["walnut"], M["carpet_warm"], M["carpet_blue"], M["limestone"],
                         M["tile_restroom"], M["ceiling"], M["led_emit"], M["pendant_emit"],
                         M["seat_fabric"], M["seat_gold"], M["seat_burgundy"], M["whiteboard"],
                         M["chalkboard"], M["screen_pc"], M["alum"], M["black_iron"], M["glass"],
                         M["brass"], M["porcelain"], M["stall_div"]] + BOOK_MATS)

    # Separate Second Floor Ceiling object (solid over stairs/rooms, open courtyard)
    mb_c2 = MeshBuilder("SC_Ceiling_Floor2", sub_cols["SC_Interior_Floor2"], root, [M["concrete"], M["ceiling"]])
    add_wing_slab(mb_c2, Z_2_CLG, Z_2_CLG + 0.18, M["concrete"], M["ceiling"], include_courtyard=False, cutout_stairs=False)
    mb_c2.build()

    # --- SIGNATURE SUNLIT SOUTH GALLERY CORRIDOR (2H01: u in [-14.0, +14.1], v in [-21.35, -18.2]) ---
    # Runs directly behind the 5 monumental 2nd-floor South arched-transom windows!
    mb_f2.add_box(-14.0, 14.1, -21.30, -18.25, Z_2_FLR, Z_2_FLR + 0.012, M["terrazzo_border"])
    mb_f2.add_box(-13.8, 13.9, -20.95, -18.60, Z_2_FLR, Z_2_FLR + 0.018, M["terrazzo"])
    # Architectural plaster pilasters on brick piers between the 5 giant south windows + oak benches!
    for pu in (-8.25, -2.85, 2.85, 8.25):
        mb_f2.add_box(pu - 0.22, pu + 0.22, -21.35, -21.12, Z_2_FLR, Z_2_CLG, M["plaster"])
        mb_f2.add_box(pu - 0.26, pu + 0.26, -21.35, -21.08, Z_2_CLG - 0.30, Z_2_CLG, M["limestone"])
    for bu in (-10.8, -5.6, 0.0, 5.6, 10.8):
        add_bench(mb_f2, bu - 1.15, bu + 1.15, -20.85, -20.30, Z_2_FLR, M["oak"], M["black_iron"])
        # Warm historic pendant globes down the South Gallery
        mb_f2.add_cylinder(bu, -19.7, Z_2_CLG - 0.90, Z_2_CLG, 0.02, 0.02, M["brass"], segs=8)
        mb_f2.add_cylinder(bu, -19.7, Z_2_CLG - 1.22, Z_2_CLG - 0.90, 0.22, 0.22, M["pendant_emit"], segs=16)

    # South Gallery North Wall separating 2H01 from SC 231 & SC 239 (with double doors!)
    add_partition(mb_f2, 'u', -18.20, -11.0, 11.0, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-9.0, 9.0], door_w=1.60, wood_mat=M["oak"], glass_mat=M["glass"])

    # --- SIGNATURE ROOM SC 239: LECTURE HALL & FILM SCREENING AUDITORIUM ---
    # Exact location from plan_p14_img1_Im1.png: u in [0.0, +10.2], v in [-18.1, -2.2] (10.2m x 15.9m!)
    add_partition(mb_f2, 'v', 0.0, -18.20, -2.20, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', 10.2, -18.20, -2.20, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-14.5, -4.0], door_w=1.40, wood_mat=M["oak"], glass_mat=M["glass"])
    # Carpeted auditorium floor + 5 tiered lecture risers sloping up toward south rear!
    mb_f2.add_box(0.10, 10.10, -18.05, -2.25, Z_2_FLR, Z_2_FLR + 0.015, M["carpet_warm"])
    for r_idx in range(6):
        rv0 = -15.6 + r_idx * 1.65
        rv1 = rv0 + 1.65
        rz = Z_2_FLR + (5 - r_idx) * 0.16
        if rz > Z_2_FLR:
            mb_f2.add_box(0.15, 10.05, rv0, rv1, Z_2_FLR, rz, M["carpet_warm"])
        # Continuous dark-walnut lecture desk table w/ enclosed walnut end-panels + sculpted contoured seats!
        for seg_u0, seg_u1 in ((0.65, 4.45), (5.55, 9.35)):
            mb_f2.add_box(seg_u0, seg_u1, rv0 + 0.95, rv0 + 1.42, rz + 0.72, rz + 0.77, M["walnut"])
            mb_f2.add_box(seg_u0 + 0.05, seg_u1 - 0.05, rv0 + 1.34, rv0 + 1.40, rz, rz + 0.72, M["oak"])
            mb_f2.add_box(seg_u0, seg_u0 + 0.05, rv0 + 0.96, rv0 + 1.40, rz, rz + 0.72, M["walnut"])
            mb_f2.add_box(seg_u1 - 0.05, seg_u1, rv0 + 0.96, rv0 + 1.40, rz, rz + 0.72, M["walnut"])
            for s_i in range(4):
                su = seg_u0 + 0.45 + s_i * 0.96
                # Sculpted contoured theater/lecture seat: grounded flanged base, rounded seat pan, lumbar back & armrests
                mb_f2.add_cylinder(su, rv0 + 0.56, rz, rz + 0.04, 0.14, 0.12, M["black_iron"], segs=10)
                mb_f2.add_cylinder(su, rv0 + 0.56, rz + 0.04, rz + 0.40, 0.032, 0.028, M["black_iron"], segs=10)
                mb_f2.add_box(su - 0.24, su + 0.24, rv0 + 0.36, rv0 + 0.78, rz + 0.40, rz + 0.47, M["seat_burgundy"])
                mb_f2.add_box(su - 0.22, su + 0.22, rv0 + 0.30, rv0 + 0.38, rz + 0.47, rz + 0.88, M["seat_burgundy"])
                mb_f2.add_box(su - 0.20, su + 0.20, rv0 + 0.29, rv0 + 0.36, rz + 0.88, rz + 0.94, M["seat_burgundy"])
                for au in (-0.25, 0.25):
                    mb_f2.add_box(su + au - 0.02, su + au + 0.02, rv0 + 0.38, rv0 + 0.68, rz + 0.62, rz + 0.66, M["walnut"])
    # Raised North Front Teaching Dais, Sculpted Slanted Oak/Walnut Lectern w/ Gooseneck Mic, Chalkboard & Screen!
    mb_f2.add_box(0.4, 9.8, -5.0, -2.35, Z_2_FLR, Z_2_FLR + 0.22, M["oak"])
    # Sculpted Lectern (base plinth, tapered column, walnut modesty panel, sloped oak top + reading lip + mic)
    mb_f2.add_box(4.52, 5.68, -4.46, -3.66, Z_2_FLR + 0.22, Z_2_FLR + 0.32, M["walnut"])
    mb_f2.add_box(4.64, 5.56, -4.38, -3.74, Z_2_FLR + 0.32, Z_2_FLR + 1.24, M["oak"])
    mb_f2.add_box(4.74, 5.46, -4.40, -4.34, Z_2_FLR + 0.44, Z_2_FLR + 1.14, M["walnut"])
    mb_f2.add_box(4.56, 5.64, -4.44, -3.68, Z_2_FLR + 1.24, Z_2_FLR + 1.32, M["walnut"])
    mb_f2.add_box(4.58, 5.62, -4.44, -4.38, Z_2_FLR + 1.32, Z_2_FLR + 1.36, M["brass"])  # reading lip
    mb_f2.add_tube_segment((5.28, -4.18, Z_2_FLR + 1.32), (5.20, -4.02, Z_2_FLR + 1.56), 0.008, M["black_iron"], segs=6)
    mb_f2.add_box(1.4, 8.8, -2.36, -2.25, Z_2_FLR + 1.05, Z_2_FLR + 2.65, M["chalkboard"])
    mb_f2.add_box(2.2, 8.0, -2.44, -2.38, Z_2_FLR + 1.35, Z_2_FLR + 3.45, M["whiteboard"])
    # Floor 2 Restrooms (227A West & 243A East flanking SC 231 & SC 239 per BOT Exhibit C p.14!)
    add_partition(mb_f2, 'v', -15.85, -9.8, -2.2, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', -9.8, -15.85, -10.2, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-13.0], wood_mat=M["oak"], glass_mat=M["glass"])
    add_restroom_suite(mb_f2, -15.80, -10.30, -9.72, -2.28, Z_2_FLR, Z_2_CLG,
                       M["tile_restroom"], M["limestone"], M["alum"], M["stall_div"], M["porcelain"])
    add_partition(mb_f2, 'v', 15.85, -9.8, -2.2, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', -9.8, 10.2, 15.85, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[13.0], wood_mat=M["oak"], glass_mat=M["glass"])
    add_restroom_suite(mb_f2, 10.30, 15.80, -9.72, -2.28, Z_2_FLR, Z_2_CLG,
                       M["tile_restroom"], M["limestone"], M["alum"], M["stall_div"], M["porcelain"])
    # Acoustic oak wall slats on East & West auditorium walls
    for sv in range(-15, -4, 1):
        mb_f2.add_box(0.08, 0.15, sv - 0.18, sv + 0.18, Z_2_FLR + 1.10, Z_2_CLG - 0.55, M["oak"])
        mb_f2.add_box(10.05, 10.12, sv - 0.18, sv + 0.18, Z_2_FLR + 1.10, Z_2_CLG - 0.55, M["oak"])
    # Hollow Rear Projection Booth (239C/D at south-west corner of 239) with console desk & glass window!
    add_partition(mb_f2, 'u', -16.10, 0.10, 4.80, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', 4.80, -18.10, -16.10, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-17.1], door_w=0.90, wood_mat=M["oak"], glass_mat=M["glass"])
    mb_f2.add_box(1.5, 3.5, -16.18, -16.02, Z_2_FLR + 1.85, Z_2_FLR + 2.45, M["glass"])
    mb_f2.add_box(1.2, 3.6, -17.2, -16.3, Z_2_FLR + 0.75, Z_2_FLR + 0.82, M["walnut"])

    # --- SIGNATURE ROOM SC 231: 60-STATION INSTRUCTIONAL COMPUTER LAB ---
    # Exact location from plan_p14_img1_Im1.png: u in [-10.2, 0.0], v in [-18.1, -2.2]
    # Whiteboard mounted cleanly on SOLID EAST PARTITION WALL (u = -0.14) — ZERO window clipping!
    add_partition(mb_f2, 'v', -10.2, -18.20, -2.20, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-14.5, -4.0], door_w=1.40, wood_mat=M["oak"], glass_mat=M["glass"])
    mb_f2.add_box(-10.10, -0.10, -18.05, -2.25, Z_2_FLR, Z_2_FLR + 0.015, M["carpet_blue"])
    for rv in (-15.8, -13.4, -11.0, -8.6, -6.2):
        for cu in (-8.8, -6.8, -3.4, -1.4):
            add_desk_chair_set(mb_f2, cu, rv, Z_2_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"],
                               M["screen_pc"], width=1.65, depth=0.72)
    mb_f2.add_box(-0.22, -0.10, -14.0, -6.4, Z_2_FLR + 1.05, Z_2_FLR + 2.65, M["whiteboard"])

    # --- SW SUITE (220) & SE WRITING LAB / CLASSROOM (246) ---
    mb_f2.add_box(U_W17 + 0.45, -14.15, V_S_PAV + 0.45, V_SCORR_S - 0.1, Z_2_FLR, Z_2_FLR + 0.015, M["carpet_warm"])
    mb_f2.add_box(14.25, U_E17 - 0.45, V_S_PAV + 0.45, V_SCORR_S - 0.1, Z_2_FLR, Z_2_FLR + 0.015, M["carpet_warm"])
    add_partition(mb_f2, 'u', V_SCORR_S, U_W17 + 0.42, -14.0, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-18.0], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', V_SCORR_S, 14.0, U_E17 - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[18.0], wood_mat=M["oak"], glass_mat=M["glass"])
    add_conference_table(mb_f2, -21.0, -19.0, Z_2_FLR, 4.6, 1.8, M["oak"], M["black_iron"], M["seat_gold"])
    add_conference_table(mb_f2, 21.0, -19.0, Z_2_FLR, 4.6, 1.8, M["oak"], M["black_iron"], M["seat_gold"])

    # --- 2ND FLOOR EAST, WEST & NORTH CORRIDORS + OFFICES + COMPUTER LABS (289, 283, 277) ---
    add_partition(mb_f2, 'v', U_CORR_WO, V_SCORR_N, V_JUNC, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-6.0, -0.8, 2.7, 6.2, 9.7, 13.3], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'v', U_CORR_WI, V_SCORR_N, V_CY_N, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'v', U_CORR_EO, V_SCORR_N, -8.40, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', U_CORR_EO, -5.80, V_JUNC, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-3.8, 0.8, 4.3, 7.8, 11.3], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', -8.40, U_CORR_EO, 22.45, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', -5.80, U_CORR_EO, 22.45, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', U_CORR_EI, V_SCORR_N, V_CY_N, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[0.6, 4.1, 7.6, 11.1], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', V_NCORR_N, U_W94 + 3.5, 21.6, Z_2_FLR, Z_2_CLG, M["plaster_cool"], M["oak"],
                  door_centers=[-19.7, -17.5, -12.5, -10.3, -5.3, -3.1, 1.9, 4.1, 9.1, 11.3, 16.3, 18.5],
                  wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', V_NCORR_S, -19.2, 19.2, Z_2_FLR, Z_2_CLG, M["plaster_cool"], M["oak"],
                  door_centers=[-14.5, -1.5, 8.5], wood_mat=M["oak"], glass_mat=M["glass"])

    # North 2nd Floor Computer Labs (289, 283, 277)
    for du in (-19.2, -6.4, 6.4, 19.2):
        add_partition(mb_f2, 'v', du, V_CY_N + 0.42, V_NCORR_S, Z_2_FLR, Z_2_CLG, M["plaster_cool"], M["oak"])
    for lu0, lu1 in ((-19.0, -6.5), (-6.3, 6.3), (6.5, 19.0)):
        mb_f2.add_box(lu0, lu1, 14.2, 23.25, Z_2_FLR, Z_2_FLR + 0.015, M["carpet_blue"])
        for rv in (16.0, 18.4, 20.8):
            for ci in range(4):
                cu = lu0 + 1.8 + ci * ((lu1 - lu0 - 3.6) / 3.0)
                add_desk_chair_set(mb_f2, cu, rv, Z_2_FLR, 'N', M["oak"], M["black_iron"], M["seat_fabric"],
                                   M["screen_pc"], width=1.6, depth=0.72)

    # North 2nd Floor 12 Offices (270-292) & East/West Wing Offices (202-216, 250-264)
    for idx in range(len(north_pier_us)):
        add_partition(mb_f2, 'v', north_pier_us[idx], V_NCORR_N, V_N94 - 0.42, Z_2_FLR, Z_2_CLG, M["plaster_cool"], M["oak"])
        if idx < len(north_pier_us) - 1:
            ou = 0.5 * (north_pier_us[idx] + north_pier_us[idx + 1])
            add_desk_chair_set(mb_f2, ou, 27.2, Z_2_FLR, 'S', M["oak"], M["black_iron"], M["seat_fabric"],
                               M["screen_pc"], width=1.35, depth=0.68)
    for pv in ew_pier_vs:
        add_partition(mb_f2, 'u', pv, U_W17 + 0.42, U_CORR_WO, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
        if pv > -5.80:
            add_partition(mb_f2, 'u', pv, U_CORR_EO, U_E17 - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', -5.80, 25.15, U_E17 - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    for vc in ew_main_centers[1:6]:
        add_desk_chair_set(mb_f2, 24.8, vc, Z_2_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
        add_desk_chair_set(mb_f2, -24.8, vc, Z_2_FLR, 'E', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"])
    # 2nd Floor Inner Courtyard Offices (203-211 West & 255-263 East — partitioned AND furnished!)
    for pv in (2.35, 5.85, 9.35):
        add_partition(mb_f2, 'u', pv, U_CORR_WI, U_CY_W - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
        add_partition(mb_f2, 'u', pv, U_CY_E + 0.42, U_CORR_EI, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    for vc in (0.6, 4.1, 7.6, 11.1):
        add_desk_chair_set(mb_f2, -17.7, vc, Z_2_FLR, 'W', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)
        add_desk_chair_set(mb_f2, 17.7, vc, Z_2_FLR, 'E', M["oak"], M["black_iron"], M["seat_fabric"], M["screen_pc"], width=1.25, depth=0.62)

    # 2nd Floor Ceiling Troffers
    for tu in (-20.4, -12.0, -5.0, 5.0, 12.0, 20.4):
        for tv in (-19.8, -11.5, -6.5, 2.0, 18.5, 24.4):
            if abs(tu) < 15.5 and -1.5 < tv < 13.5:
                continue
            mb_f2.add_box(tu - 0.65, tu + 0.65, tv - 0.25, tv + 0.25, Z_2_CLG - 0.04, Z_2_CLG, M["led_emit"])
    mb_f2.build()

    # -----------------------------------------------------------------------
    # 5E. INVISIBLE-TO-CAMERA BALANCED ARCHITECTURAL INTERIOR LIGHTS
    # -----------------------------------------------------------------------
    def add_int_light(name, u, v, z, energy, size=1.4, color=(1.0, 0.95, 0.86)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        sub_cols["SC_Interior_Lighting"].objects.link(lo)
        lo.parent = root
        lo.location = uvz(u, v, z)
        # Critical: NEVER appear as floating white rectangles on ceilings or in glass reflections!
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        return lo

    # Basement lights (Rotunda, flanking study bays, East/West wings, SW suite, Grad Hub, G046 Lab, corridors)
    add_int_light("SC_Light_B_Rotunda", 0.0, 6.2, Z_B_CLG - 0.12, 90, 2.2)
    add_int_light("SC_Light_B_StudyW", -9.8, 6.2, Z_B_CLG - 0.12, 85, 2.2)
    add_int_light("SC_Light_B_StudyE", 9.8, 6.2, Z_B_CLG - 0.12, 85, 2.2)
    add_int_light("SC_Light_B_GradHub_W", 5.5, 18.5, Z_B_CLG - 0.12, 85, 2.0)
    add_int_light("SC_Light_B_GradHub_E", 13.5, 18.5, Z_B_CLG - 0.12, 85, 2.0)
    add_int_light("SC_Light_B_LabG046", 21.0, -18.8, Z_B_CLG - 0.12, 95, 2.4)
    add_int_light("SC_Light_B_SW", -21.0, -18.8, Z_B_CLG - 0.12, 85, 2.2)
    add_int_light("SC_Light_B_WingW", -24.5, 1.0, Z_B_CLG - 0.12, 85, 2.2)
    add_int_light("SC_Light_B_WingE", 24.5, 1.0, Z_B_CLG - 0.12, 85, 2.2)
    add_int_light("SC_Light_B_CorrS", 0.0, -11.6, Z_B_CLG - 0.12, 75, 1.8)
    add_int_light("SC_Light_B_CorrW", -20.4, 2.0, Z_B_CLG - 0.12, 75, 1.6)
    add_int_light("SC_Light_B_CorrE", 20.4, 2.0, Z_B_CLG - 0.12, 75, 1.6)

    # First Floor lights (Lobby, Corridors, SC 134, SC 136, SW/SE, Restrooms, Bright North Labs!)
    add_int_light("SC_Light_1F_Lobby", 0.0, -16.8, Z_1_CLG - 0.18, 125, 2.4)
    add_int_light("SC_Light_1F_CorrS_W", -10.5, -11.6, Z_1_CLG - 0.18, 95, 2.0)
    add_int_light("SC_Light_1F_CorrS_E", 10.5, -11.6, Z_1_CLG - 0.18, 95, 2.0)
    add_int_light("SC_Light_1F_CorrW", -20.4, 2.0, Z_1_CLG - 0.18, 95, 2.0)
    add_int_light("SC_Light_1F_CorrE", 20.4, 2.0, Z_1_CLG - 0.18, 95, 2.0)
    add_int_light("SC_Light_1F_CorrN", 0.0, 24.4, Z_1_CLG - 0.18, 95, 2.2)
    add_int_light("SC_Light_1F_SC134", -5.65, -17.3, Z_1_CLG - 0.18, 110, 2.2)
    add_int_light("SC_Light_1F_SC136", 5.65, -17.3, Z_1_CLG - 0.18, 110, 2.2)
    add_int_light("SC_Light_1F_SW", -21.0, -18.8, Z_1_CLG - 0.18, 100, 2.4)
    add_int_light("SC_Light_1F_SE", 21.0, -18.8, Z_1_CLG - 0.18, 100, 2.4)
    add_int_light("SC_Light_1F_Mid", 0.0, -6.0, Z_1_CLG - 0.18, 100, 2.4)
    add_int_light("SC_Light_1F_Restroom", -13.2, -6.0, Z_1_CLG - 0.18, 90, 1.8)
    for lu_i, lu in enumerate((-12.8, 0.0, 12.8)):
        add_int_light(f"SC_Light_1F_Lab_{lu_i}_A", lu - 2.6, 18.5, Z_1_CLG - 0.18, 135, 2.4)
        add_int_light(f"SC_Light_1F_Lab_{lu_i}_B", lu + 2.6, 18.5, Z_1_CLG - 0.18, 135, 2.4)
    add_int_light("SC_Light_1F_NEStair", 23.5, 25.8, Z_1_CLG - 0.18, 95, 1.8)

    # Second Floor lights (South Gallery, SC 239, SC 231, Side Corridors flanking 231/239, Restrooms, North Labs!)
    for gu in (-9.5, 0.0, 9.5):
        add_int_light(f"SC_Light_2F_Gallery_{gu}", gu, -19.7, Z_2_CLG - 0.22, 95, 2.2)
    add_int_light("SC_Light_2F_CorrW_S", -15.5, -14.0, Z_2_CLG - 0.22, 110, 2.0)
    add_int_light("SC_Light_2F_CorrE_S", 15.5, -14.0, Z_2_CLG - 0.22, 110, 2.0)
    add_int_light("SC_Light_2F_CorrW", -20.4, 2.0, Z_2_CLG - 0.22, 100, 2.0)
    add_int_light("SC_Light_2F_CorrE", 20.4, 2.0, Z_2_CLG - 0.22, 100, 2.0)
    add_int_light("SC_Light_2F_CorrN", 0.0, 24.4, Z_2_CLG - 0.22, 100, 2.2)
    add_int_light("SC_Light_2F_SC239_Front", 5.1, -5.0, Z_2_CLG - 0.22, 165, 2.8)
    add_int_light("SC_Light_2F_SC239_Back", 5.1, -12.5, Z_2_CLG - 0.22, 150, 2.8)
    add_int_light("SC_Light_2F_SC231_Front", -5.1, -6.5, Z_2_CLG - 0.22, 140, 2.6)
    add_int_light("SC_Light_2F_SC231_Back", -5.1, -13.5, Z_2_CLG - 0.22, 140, 2.6)
    for lu_i, lu in enumerate((-12.8, 0.0, 12.8)):
        add_int_light(f"SC_Light_2F_Lab_{lu_i}_A", lu - 2.6, 18.5, Z_2_CLG - 0.22, 130, 2.4)
        add_int_light(f"SC_Light_2F_Lab_{lu_i}_B", lu + 2.6, 18.5, Z_2_CLG - 0.22, 130, 2.4)
    add_int_light("SC_Light_2F_SW", -21.0, -19.0, Z_2_CLG - 0.22, 100, 2.4)
    add_int_light("SC_Light_2F_SE", 21.0, -19.0, Z_2_CLG - 0.22, 100, 2.4)
    add_int_light("SC_Light_2F_RestW", -13.0, -6.0, Z_2_CLG - 0.22, 95, 1.8)
    add_int_light("SC_Light_2F_RestE", 13.0, -6.0, Z_2_CLG - 0.22, 95, 1.8)

    # Purge unused datablocks, pack all, save!
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=blend_abs, compress=True)
    print(f"SAVED {blend_abs} with {len(asset_col.all_objects)} objects in {COLLECTION_NAME}")


if __name__ == "__main__":
    build_stanley_coulter()
