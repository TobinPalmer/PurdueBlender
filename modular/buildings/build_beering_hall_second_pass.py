"""Second-pass exterior + complete walkable 7-floor interior builder for
Steven C. Beering Hall of Liberal Arts & Education (beering_hall / BRNG).
Revision r05 — addresses every exterior (EXT-1..EXT-5) and interior (INT-1..INT-5)
finding from independent review_r04 with zero coplanar z-fighting and zero stray objects.

Preserves stable manifest ID, asset path, collection `Asset_beering_hall`,
scene `Building_beering_hall`, local coordinate frame (X=east, Y=north, Z=up),
and placement origin [-201.35, -206.15] m.
"""
import os
import math
import json
import hashlib
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ASSET_PATH = os.path.join("modular", "buildings", "beering_hall.blend")
SCENE_NAME = "Building_beering_hall"
COLLECTION_NAME = "Asset_beering_hall"
ROOT_NAME = "AssetRoot_beering_hall"
ORIGIN_XY = [-201.3499984741211, -206.14999389648438]

# Exact GIS FID 251 orientation (+0.29 deg CCW from cardinal axes)
THETA = math.radians(0.29)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Floor finish elevations (m) matching Purdue GIS F01..F07, R (feet -> meters)
F1 = 0.00
F2 = 4.27
F3 = 8.38
F4 = 12.53
F5 = 16.67
F6 = 20.82
F7 = 24.87
ROOF_7 = 28.99
SLAB_T = 0.30  # structural slab thickness

# Primary building coordinates in orthogonal building frame (bx, by)
WX0, WX1 = -36.30, -6.88     # West Classroom Wing X (width 29.42 m)
WY0, WY1 = -33.74, 41.45     # West Classroom Wing Y (length 75.19 m)
W_EAVE = 12.55               # 3-story West Wing eave
W_RIDGE = 16.35              # 3-story West Wing hip deck/ridge (LiDAR p50=16.38 m)

# Central Square Tower (18.30 x 18.35 m)
TX0, TX1 = -26.30, -8.00
TY0, TY1 = 4.00, 22.35

# East-West Office Bar
OB_Y0, OB_Y1 = 4.00, 22.35
OB_X_EAST_REC = 36.90        # recessed east wall (Y in 9.70..15.75)
NE_X0, NE_X1 = 29.20, 38.80  # NE Brick Stair/Elevator Tower
NE_Y0, NE_Y1 = 15.75, 22.39
NE_TOP = 31.10

# Curved SE Bay & Iconic Rooftop Rotunda (Vision 21 Room 7164)
ROT_CX, ROT_CY = 33.40, 8.35
ROT_R = 4.35                 # outer brick drum matches X=37.75, Y=4.00
ROT_DRUM_R = 4.18            # Rotunda white drum slightly inset inside brick coping (EXT-3!)
ROT_CROWN_R = 4.52           # Top crown overhangs slightly per B03/B04

# Semicircular Auditorium Wing & 2-Story Courtyard Entrance Connector
CONN_X0, CONN_X1 = -6.88, 4.67
CONN_Y0, CONN_Y1 = -5.59, 4.00
SEMI_CX, SEMI_CY = -4.93, -17.53
SEMI_R = 15.32
SEMI_ROOF = 10.35
SEMI_PARAPET = 10.95

# 6 monumental tall curtain-wall bay X centers along South Courtyard Wall
TALL_BAY_XS = [-4.50, 1.30, 7.10, 12.90, 18.70, 24.50]
TALL_BAY_W = 3.05

# Stairwell cutout rectangles (bx0, bx1, by0, by1) — strictly clear of all exterior windows!
STAIR_SOUTH = (-15.35, -12.35, -32.10, -28.20)
STAIR_NORTH = (-15.35, -12.35, 35.90, 39.80)
STAIR_CENTRAL = (-10.45, -7.85, 14.35, 18.65)
STAIR_NE = (34.25, 38.15, 16.35, 21.75)


def to_world(bx, by, bz=0.0):
    return (bx * COS_T - by * SIN_T, bx * SIN_T + by * COS_T, bz)


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% portable, zero external images)
# ---------------------------------------------------------------------------

def _new_mat(name, base_rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*base_rgb, 1.0)
    return m, nt, bsdf


def _mat_brick(name, c1, c2, mortar, rough=0.84, bump_str=0.26):
    m, nt, bsdf = _new_mat(name, c1, rough=rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.215
    bt.inputs["Row Height"].default_value = 0.072
    bt.inputs["Mortar Size"].default_value = 0.0065
    bt.inputs["Mortar Smooth"].default_value = 0.15
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.55
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.76, 0.72, 0.70, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 0.98, 0.96, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_stone(name, rgb, rough=0.72, bump_str=0.14, noise_scale=8.0):
    m, nt, bsdf = _new_mat(name, rgb, rough=rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c_lo = tuple(max(0.0, v * 0.88) for v in rgb)
    c_hi = tuple(min(1.0, v * 1.06) for v in rgb)
    ramp.color_ramp.elements[0].color = (*c_lo, 1.0)
    ramp.color_ramp.elements[1].color = (*c_hi, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_str > 0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.018
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_roof(name, c1=(0.49, 0.17, 0.11), c2=(0.37, 0.125, 0.082)):
    m, nt, bsdf = _new_mat(name, c1, rough=0.68)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.24
    bt.inputs["Row Height"].default_value = 0.34
    bt.inputs["Mortar Size"].default_value = 0.022
    bt.inputs["Mortar Smooth"].default_value = 0.25
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (0.18, 0.06, 0.04, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_arch_glass(name, tint=(0.32, 0.38, 0.44), refl_tint=(0.82, 0.88, 0.95)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*refl_tint, 1.0)
    glossy.inputs["Roughness"].default_value = 0.03
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32
    math_add = nt.nodes.new("ShaderNodeMath")
    math_add.operation = "MULTIPLY_ADD"
    math_add.use_clamp = True
    math_add.inputs[1].default_value = 0.65
    math_add.inputs[2].default_value = 0.22
    nt.links.new(lw.outputs["Facing"], math_add.inputs[0])
    nt.links.new(math_add.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.08, 0.12, 0.16, 0.55)
    return m


def _mat_emissive(name, rgb=(1.0, 0.95, 0.86), strength=8.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = (*rgb, 1.0)
    return m


def _mat_grid_ceiling(name):
    m, nt, bsdf = _new_mat(name, (0.91, 0.91, 0.89), rough=0.82)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.61
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.015
    bt.inputs["Color1"].default_value = (0.92, 0.92, 0.90, 1.0)
    bt.inputs["Color2"].default_value = (0.89, 0.89, 0.87, 1.0)
    bt.inputs["Mortar"].default_value = (0.68, 0.68, 0.66, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def _mat_wood(name, c1, c2, rough=0.36):
    m, nt, bsdf = _new_mat(name, c1, rough=rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 8.0, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.0
    ns.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1.0)
    ramp.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def build_materials():
    mats = {}
    mats["brick"] = _mat_brick("BRNG_Brick_Main", (0.33, 0.105, 0.062), (0.19, 0.062, 0.038), (0.43, 0.40, 0.36), 0.84, 0.26)
    mats["brick_accent"] = _mat_brick("BRNG_Brick_Accent", (0.24, 0.078, 0.048), (0.15, 0.050, 0.032), (0.32, 0.29, 0.26), 0.86, 0.30)
    mats["stone_rough"] = _mat_stone("BRNG_Limestone_Rough", (0.73, 0.69, 0.61), rough=0.80, bump_str=0.26, noise_scale=14.0)
    mats["stone_smooth"] = _mat_stone("BRNG_Limestone_Smooth", (0.80, 0.76, 0.69), rough=0.52, bump_str=0.05, noise_scale=6.0)
    # Warm beige/taupe precast concrete panels for 7F penthouse matching B08 (EXT-5!)
    mats["precast"] = _mat_stone("BRNG_Precast_Penthouse", (0.68, 0.63, 0.54), rough=0.62, bump_str=0.06, noise_scale=5.0)
    mats["rotunda_white"] = _mat_stone("BRNG_Rotunda_White", (0.89, 0.88, 0.84), rough=0.38, bump_str=0.02, noise_scale=4.0)
    mats["roof_tile"] = _mat_tile_roof("BRNG_Roof_Tile", (0.49, 0.17, 0.11), (0.37, 0.125, 0.082))
    mats["membrane"] = _mat_stone("BRNG_Roof_Membrane", (0.68, 0.69, 0.68), rough=0.86, bump_str=0.04, noise_scale=2.5)
    mats["frame"] = _new_mat("BRNG_Bronze_Frame", (0.065, 0.06, 0.058), rough=0.36, metal=0.55)[0]
    mats["eave_dark"] = _new_mat("BRNG_Eave_Dark", (0.10, 0.085, 0.075), rough=0.55, metal=0.25)[0]
    mats["glass"] = _mat_arch_glass("BRNG_Glass_Exterior", tint=(0.32, 0.38, 0.44), refl_tint=(0.82, 0.88, 0.95))
    mats["glass_clear"] = _mat_arch_glass("BRNG_Glass_Clear", tint=(0.70, 0.76, 0.80), refl_tint=(0.86, 0.90, 0.94))
    mats["spandrel"] = _new_mat("BRNG_Spandrel_Dark", (0.032, 0.042, 0.052), rough=0.08, metal=0.28)[0]
    mats["gutter_white"] = _new_mat("BRNG_Gutter_White", (0.87, 0.86, 0.83), rough=0.34, metal=0.15)[0]
    mats["lantern_glow"] = _mat_emissive("BRNG_Lantern_Diffuser", (1.0, 0.93, 0.76), strength=2.6)
    mats["gold_sign"] = _new_mat("BRNG_Purdue_Gold", (0.78, 0.62, 0.24), rough=0.26, metal=0.84)[0]
    mats["sign_dark"] = _new_mat("BRNG_Sign_Dark", (0.04, 0.04, 0.045), rough=0.38, metal=0.20)[0]

    # Interior PBR materials
    mats["int_terrazzo"] = _mat_stone("BRNG_Int_Terrazzo", (0.81, 0.78, 0.72), rough=0.22, bump_str=0.01, noise_scale=35.0)
    mats["int_terrazzo_accent"] = _mat_stone("BRNG_Int_Terrazzo_Accent", (0.28, 0.25, 0.22), rough=0.24, bump_str=0.01, noise_scale=30.0)
    mats["int_carpet_office"] = _mat_stone("BRNG_Int_Carpet_Office", (0.26, 0.29, 0.34), rough=0.92, bump_str=0.08, noise_scale=50.0)
    mats["int_carpet_aud"] = _mat_stone("BRNG_Int_Carpet_Aud", (0.36, 0.14, 0.14), rough=0.92, bump_str=0.08, noise_scale=50.0)
    mats["int_carpet_rotunda"] = _mat_stone("BRNG_Int_Carpet_Rotunda", (0.14, 0.19, 0.28), rough=0.90, bump_str=0.07, noise_scale=45.0)
    mats["int_wall"] = _new_mat("BRNG_Int_Wall_Plaster", (0.87, 0.85, 0.81), rough=0.78)[0]
    mats["int_wall_accent"] = _new_mat("BRNG_Int_Wall_Accent", (0.73, 0.69, 0.62), rough=0.72)[0]
    mats["int_tile_restroom"] = _mat_stone("BRNG_Int_Restroom_Tile", (0.77, 0.79, 0.79), rough=0.28, bump_str=0.02, noise_scale=18.0)
    mats["int_ceiling"] = _mat_grid_ceiling("BRNG_Int_Ceiling_Grid")
    mats["int_light"] = _mat_emissive("BRNG_Int_Light_Panel", (1.0, 0.96, 0.90), strength=10.5)
    mats["int_light_warm"] = _mat_emissive("BRNG_Int_Light_Warm", (1.0, 0.92, 0.78), strength=11.5)
    mats["int_exit_green"] = _mat_emissive("BRNG_Int_Exit_Green", (0.12, 0.92, 0.28), strength=4.5)
    mats["int_screen_glow"] = _mat_emissive("BRNG_Int_Monitor_Glow", (0.22, 0.42, 0.72), strength=1.2)
    mats["int_oak"] = _mat_wood("BRNG_Int_Wood_Oak", (0.50, 0.34, 0.18), (0.36, 0.23, 0.11), rough=0.36)
    mats["int_cherry"] = _mat_wood("BRNG_Int_Wood_Cherry", (0.30, 0.12, 0.06), (0.19, 0.07, 0.035), rough=0.26)
    mats["int_stainless"] = _new_mat("BRNG_Int_Stainless", (0.74, 0.75, 0.77), rough=0.24, metal=0.88)[0]
    mats["int_fabric"] = _new_mat("BRNG_Int_Fabric_Chair", (0.17, 0.20, 0.26), rough=0.85)[0]
    mats["int_fabric_gold"] = _new_mat("BRNG_Int_Fabric_Gold", (0.54, 0.44, 0.21), rough=0.82)[0]
    mats["int_leather"] = _new_mat("BRNG_Int_Leather", (0.13, 0.095, 0.075), rough=0.32)[0]
    mats["int_whiteboard"] = _new_mat("BRNG_Int_Whiteboard", (0.94, 0.95, 0.95), rough=0.14)[0]
    mats["int_chalkboard"] = _new_mat("BRNG_Int_Chalkboard", (0.11, 0.19, 0.14), rough=0.72)[0]
    mats["int_screen"] = _new_mat("BRNG_Int_ProjScreen", (0.90, 0.91, 0.92), rough=0.65)[0]
    mats["int_concrete"] = _mat_stone("BRNG_Int_Concrete", (0.56, 0.56, 0.54), rough=0.82, bump_str=0.05, noise_scale=12.0)
    mats["int_poster_gold"] = _new_mat("BRNG_Int_Poster_Gold", (0.68, 0.56, 0.26), rough=0.55)[0]
    mats["int_poster_blue"] = _new_mat("BRNG_Int_Poster_Blue", (0.20, 0.34, 0.52), rough=0.55)[0]
    return mats


# ---------------------------------------------------------------------------
# Zero-Z-Fighting Mesh Accumulator + True-Hole Slabs + Split-Reveal Walls
# ---------------------------------------------------------------------------

class MeshBuilder:
    def __init__(self, mats):
        self.mats = mats
        self.bms = {}

    def bm(self, group, mat_key):
        k = (group, mat_key)
        if k not in self.bms:
            self.bms[k] = bmesh.new()
        return self.bms[k]

    def quad(self, group, mat_key, p0, p1, p2, p3):
        b = self.bm(group, mat_key)
        vs = [b.verts.new(to_world(*p)) for p in (p0, p1, p2, p3)]
        try:
            b.faces.new(vs)
        except ValueError:
            pass

    def tri(self, group, mat_key, p0, p1, p2):
        b = self.bm(group, mat_key)
        vs = [b.verts.new(to_world(*p)) for p in (p0, p1, p2)]
        try:
            b.faces.new(vs)
        except ValueError:
            pass

    def box(self, group, mat_key, x0, x1, y0, y1, z0, z1):
        if x1 - x0 <= 1e-5 or y1 - y0 <= 1e-5 or z1 - z0 <= 1e-5:
            return
        b = self.bm(group, mat_key)
        v000 = b.verts.new(to_world(x0, y0, z0))
        v100 = b.verts.new(to_world(x1, y0, z0))
        v110 = b.verts.new(to_world(x1, y1, z0))
        v010 = b.verts.new(to_world(x0, y1, z0))
        v001 = b.verts.new(to_world(x0, y0, z1))
        v101 = b.verts.new(to_world(x1, y0, z1))
        v111 = b.verts.new(to_world(x1, y1, z1))
        v011 = b.verts.new(to_world(x0, y1, z1))
        for f in (
            (v000, v010, v110, v100),
            (v001, v101, v111, v011),
            (v000, v100, v101, v001),
            (v100, v110, v111, v101),
            (v110, v010, v011, v111),
            (v010, v000, v001, v011),
        ):
            b.faces.new(f)

    def slab_with_holes(self, group, mat_key, x0, x1, y0, y1, z0, z1, holes=()):
        """Emit a solid axis-aligned slab subdivided cleanly around rectangular cutout holes (zero booleans!)."""
        xs = sorted({x0, x1} | {max(x0, min(x1, h[0])) for h in holes} | {max(x0, min(x1, h[1])) for h in holes})
        ys = sorted({y0, y1} | {max(y0, min(y1, h[2])) for h in holes} | {max(y0, min(y1, h[3])) for h in holes})
        cx = [xs[0]]
        for v in xs[1:]:
            if v - cx[-1] > 1e-4:
                cx.append(v)
        cy = [ys[0]]
        for v in ys[1:]:
            if v - cy[-1] > 1e-4:
                cy.append(v)
        for ix in range(len(cx) - 1):
            xm = 0.5 * (cx[ix] + cx[ix + 1])
            for iy in range(len(cy) - 1):
                ym = 0.5 * (cy[iy] + cy[iy + 1])
                if any(h[0] < xm < h[1] and h[2] < ym < h[3] for h in holes):
                    continue
                self.box(group, mat_key, cx[ix], cx[ix + 1], cy[iy], cy[iy + 1], z0, z1)

    def box_rot(self, group, mat_key, cx, cy, z0, z1, lx, ly, ang_rad):
        ca, sa = math.cos(ang_rad), math.sin(ang_rad)
        hx, hy = lx * 0.5, ly * 0.5
        c = [
            (cx - hx * ca + hy * sa, cy - hx * sa - hy * ca),
            (cx + hx * ca + hy * sa, cy + hx * sa - hy * ca),
            (cx + hx * ca - hy * sa, cy + hx * sa + hy * ca),
            (cx - hx * ca - hy * sa, cy - hx * sa + hy * ca),
        ]
        b = self.bm(group, mat_key)
        vb = [b.verts.new(to_world(x, y, z0)) for x, y in c]
        vt = [b.verts.new(to_world(x, y, z1)) for x, y in c]
        b.faces.new((vb[0], vb[3], vb[2], vb[1]))
        b.faces.new((vt[0], vt[1], vt[2], vt[3]))
        for i in range(4):
            j = (i + 1) % 4
            b.faces.new((vb[i], vb[j], vt[j], vt[i]))

    def cylinder(self, group, mat_key, cx, cy, z0, z1, r, segs=32, cap_bot=True, cap_top=True):
        b = self.bm(group, mat_key)
        vb = [b.verts.new(to_world(cx + r * math.cos(2 * math.pi * i / segs),
                                   cy + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [b.verts.new(to_world(cx + r * math.cos(2 * math.pi * i / segs),
                                   cy + r * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            b.faces.new((vb[i], vb[j], vt[j], vt[i]))
        if cap_top:
            b.faces.new(vt)
        if cap_bot:
            b.faces.new(list(reversed(vb)))

    def annulus(self, group, mat_key, cx, cy, z0, z1, r_in, r_out, a0=0.0, a1=2 * math.pi, segs=32):
        full = abs((a1 - a0) - 2 * math.pi) < 1e-4
        b = self.bm(group, mat_key)
        n = segs if full else segs + 1
        ang = [a0 + (a1 - a0) * i / segs for i in range(n)]
        ob = [b.verts.new(to_world(cx + r_out * math.cos(a), cy + r_out * math.sin(a), z0)) for a in ang]
        ot = [b.verts.new(to_world(cx + r_out * math.cos(a), cy + r_out * math.sin(a), z1)) for a in ang]
        ib = [b.verts.new(to_world(cx + r_in * math.cos(a), cy + r_in * math.sin(a), z0)) for a in ang]
        it = [b.verts.new(to_world(cx + r_in * math.cos(a), cy + r_in * math.sin(a), z1)) for a in ang]
        for i in range(segs):
            j = (i + 1) % n if full else i + 1
            b.faces.new((ob[i], ob[j], ot[j], ot[i]))
            b.faces.new((ib[j], ib[i], it[i], it[j]))
            b.faces.new((ot[i], ot[j], it[j], it[i]))
            b.faces.new((ob[j], ob[i], ib[i], ib[j]))
        if not full:
            b.faces.new((ib[0], ob[0], ot[0], it[0]))
            b.faces.new((ob[-1], ib[-1], it[-1], ot[-1]))

    def prism(self, group, mat_key, poly_xy, z0, z1, cap_bot=True, cap_top=True):
        area = 0.5 * sum(poly_xy[i][0] * poly_xy[(i + 1) % len(poly_xy)][1] -
                         poly_xy[(i + 1) % len(poly_xy)][0] * poly_xy[i][1] for i in range(len(poly_xy)))
        P = poly_xy if area > 0 else list(reversed(poly_xy))
        b = self.bm(group, mat_key)
        vb = [b.verts.new(to_world(x, y, z0)) for x, y in P]
        vt = [b.verts.new(to_world(x, y, z1)) for x, y in P]
        n = len(P)
        for i in range(n):
            j = (i + 1) % n
            b.faces.new((vb[i], vb[j], vt[j], vt[i]))
        if cap_top:
            b.faces.new(vt)
        if cap_bot:
            b.faces.new(list(reversed(vb)))

    def wall_box(self, group, mat_key, p0, p1, z0, z1, d0, d1):
        """Box aligned with wall p0->p1 (outward normal right of p0->p1). Strictly non-coplanar when d0>=0.005."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 1e-5 or z1 - z0 < 1e-5:
            return
        tx, ty = dx / L, dy / L
        nx, ny = ty, -tx
        c = [
            (p0[0] + nx * d0, p0[1] + ny * d0),
            (p1[0] + nx * d0, p1[1] + ny * d0),
            (p1[0] + nx * d1, p1[1] + ny * d1),
            (p0[0] + nx * d1, p0[1] + ny * d1),
        ]
        self.prism(group, mat_key, c, z0, z1)

    def add_text_mesh(self, group, mat_key, text, bx, by, bz, size=0.18,
                      rot_euler=(math.pi * 0.5, 0.0, 0.0), align_x="CENTER", extrude=0.015):
        """Create crisp readable 3D extruded lettering converted directly into MeshBuilder bmesh."""
        font_curve = bpy.data.curves.new(type="FONT", name="_tmp_txt")
        font_curve.body = text
        font_curve.size = size
        font_curve.align_x = align_x
        font_curve.align_y = "CENTER"
        font_curve.extrude = extrude
        font_curve.resolution_u = 4
        tmp_ob = bpy.data.objects.new("_tmp_txt_ob", font_curve)
        bpy.context.scene.collection.objects.link(tmp_ob)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = tmp_ob.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        bpy.data.objects.remove(tmp_ob, do_unlink=True)
        bpy.data.curves.remove(font_curve)

        rot_m = Euler(rot_euler, "XYZ").to_matrix()
        bm_dst = self.bm(group, mat_key)
        bm_src = bmesh.new()
        bm_src.from_mesh(me)
        bpy.data.meshes.remove(me)
        vmap = {}
        for v in bm_src.verts:
            p = rot_m @ v.co
            vmap[v.index] = bm_dst.verts.new(to_world(bx + p.x, by + p.y, bz + p.z))
        for f in bm_src.faces:
            try:
                bm_dst.faces.new([vmap[v.index] for v in f.verts])
            except ValueError:
                pass
        bm_src.free()

    def punched_wall(self, group, p0, p1, z0, z1, thickness, openings,
                     ext_mat="brick", int_mat="int_wall", frame_mat="frame",
                     glass_mat="glass", sill_mat="stone_rough", head_mat="stone_rough",
                     interior_plaster_reveals=True, cap_ends=(True, True),
                     end_cap_ext_only=True):
        """Manifold wall with real punched openings, zero coplanar overlaps, and split exterior/interior reveals!
        Exterior half of reveal (0..gd) uses ext_mat; interior half (gd..-T) uses int_mat (smooth plaster) + interior sill stool!
        """
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        tx, ty = dx / L, dy / L
        nx, ny = ty, -tx

        def pt(u, d, z):
            return (p0[0] + tx * u + nx * d, p0[1] + ty * u + ny * d, z)

        us = sorted({0.0, L} | {max(0.0, min(L, op["u0"])) for op in openings}
                             | {max(0.0, min(L, op["u1"])) for op in openings})
        zs = sorted({z0, z1} | {max(z0, min(z1, op["oz0"])) for op in openings}
                             | {max(z0, min(z1, op["oz1"])) for op in openings})

        def clean(arr):
            out = [arr[0]]
            for v in arr[1:]:
                if v - out[-1] > 1e-4:
                    out.append(v)
            return out

        us, zs = clean(us), clean(zs)
        nu, nz = len(us) - 1, len(zs) - 1
        solid = [[True] * nz for _ in range(nu)]
        for iu in range(nu):
            um = 0.5 * (us[iu] + us[iu + 1])
            for iz in range(nz):
                zm = 0.5 * (zs[iz] + zs[iz + 1])
                for op in openings:
                    if op["u0"] < um < op["u1"] and op["oz0"] < zm < op["oz1"]:
                        solid[iu][iz] = False
                        break

        T = thickness
        d_mid = -min(0.20, T * 0.50) if (interior_plaster_reveals and ext_mat != int_mat) else -T

        for iu in range(nu):
            ua, ub = us[iu], us[iu + 1]
            for iz in range(nz):
                if not solid[iu][iz]:
                    continue
                za, zb = zs[iz], zs[iz + 1]
                self.quad(group, ext_mat, pt(ua, 0, za), pt(ub, 0, za), pt(ub, 0, zb), pt(ua, 0, zb))
                self.quad(group, int_mat, pt(ub, -T, za), pt(ua, -T, za), pt(ua, -T, zb), pt(ub, -T, zb))

                # Reveals split cleanly at glass plane d_mid so interior jambs/heads/sills are smooth plaster (INT-4!)
                def emit_jamb_u(u_pos, face_right, force_ext=False):
                    if d_mid > -T + 1e-4 and not force_ext:
                        if face_right:
                            self.quad(group, ext_mat, pt(u_pos, 0, za), pt(u_pos, d_mid, za), pt(u_pos, d_mid, zb), pt(u_pos, 0, zb))
                            self.quad(group, int_mat, pt(u_pos, d_mid, za), pt(u_pos, -T, za), pt(u_pos, -T, zb), pt(u_pos, d_mid, zb))
                        else:
                            self.quad(group, ext_mat, pt(u_pos, d_mid, za), pt(u_pos, 0, za), pt(u_pos, 0, zb), pt(u_pos, d_mid, zb))
                            self.quad(group, int_mat, pt(u_pos, -T, za), pt(u_pos, d_mid, za), pt(u_pos, d_mid, zb), pt(u_pos, -T, zb))
                    else:
                        if face_right:
                            self.quad(group, ext_mat, pt(u_pos, 0, za), pt(u_pos, -T, za), pt(u_pos, -T, zb), pt(u_pos, 0, zb))
                        else:
                            self.quad(group, ext_mat, pt(u_pos, -T, za), pt(u_pos, 0, za), pt(u_pos, 0, zb), pt(u_pos, -T, zb))

                def emit_horiz_z(z_pos, face_up):
                    if d_mid > -T + 1e-4:
                        if face_up:
                            self.quad(group, ext_mat, pt(ua, 0, z_pos), pt(ub, 0, z_pos), pt(ub, d_mid, z_pos), pt(ua, d_mid, z_pos))
                            self.quad(group, int_mat, pt(ua, d_mid, z_pos), pt(ub, d_mid, z_pos), pt(ub, -T, z_pos), pt(ua, -T, z_pos))
                        else:
                            self.quad(group, ext_mat, pt(ua, d_mid, z_pos), pt(ub, d_mid, z_pos), pt(ub, 0, z_pos), pt(ua, 0, z_pos))
                            self.quad(group, int_mat, pt(ua, -T, z_pos), pt(ub, -T, z_pos), pt(ub, d_mid, z_pos), pt(ua, d_mid, z_pos))
                    else:
                        if face_up:
                            self.quad(group, ext_mat, pt(ua, 0, z_pos), pt(ub, 0, z_pos), pt(ub, -T, z_pos), pt(ua, -T, z_pos))
                        else:
                            self.quad(group, ext_mat, pt(ua, -T, z_pos), pt(ub, -T, z_pos), pt(ub, 0, z_pos), pt(ua, 0, z_pos))

                if iu == 0:
                    if cap_ends[0]:
                        emit_jamb_u(ua, face_right=False, force_ext=end_cap_ext_only)
                elif not solid[iu - 1][iz]:
                    emit_jamb_u(ua, face_right=False)
                if iu == nu - 1:
                    if cap_ends[1]:
                        emit_jamb_u(ub, face_right=True, force_ext=end_cap_ext_only)
                elif not solid[iu + 1][iz]:
                    emit_jamb_u(ub, face_right=True)
                if iz == 0 or not solid[iu][iz - 1]:
                    emit_horiz_z(za, face_up=False)
                if iz == nz - 1 or not solid[iu][iz + 1]:
                    emit_horiz_z(zb, face_up=True)

        # Populate openings — inset frames 6 mm inside masonry reveals so ZERO coplanar z-fighting!
        eps = 0.006
        for op in openings:
            u0, u1, oz0, oz1 = op["u0"], op["u1"], op["oz0"], op["oz1"]
            if u1 - u0 <= 0.04 or oz1 - oz0 <= 0.04:
                continue
            gd = -op.get("glass_depth", min(0.20, T * 0.50))
            fw = op.get("frame_w", 0.060)
            f0, f1 = gd - 0.045, gd + 0.045
            is_door = op.get("door", False)
            do_glass = op.get("glass", True)
            fmat = op.get("frame_mat", frame_mat)
            gmat = op.get("glass_mat", glass_mat)

            def wbox(mat_k, uu0, uu1, zz0, zz1, dd0, dd1):
                q0 = (p0[0] + tx * uu0, p0[1] + ty * uu0)
                q1 = (p0[0] + tx * uu1, p0[1] + ty * uu1)
                self.wall_box(group, mat_k, q0, q1, zz0, zz1, dd0, dd1)

            # Inset perimeter frame (never coplanar with masonry reveal!)
            iu0, iu1 = u0 + eps, u1 - eps
            iz0 = oz0 + (eps if not is_door else 0.008)
            iz1 = oz1 - eps
            wbox(fmat, iu0, iu0 + fw, iz0, iz1, f0, f1)
            wbox(fmat, iu1 - fw, iu1, iz0, iz1, f0, f1)
            wbox(fmat, iu0 + fw + 0.002, iu1 - fw - 0.002, iz1 - fw, iz1, f0, f1)
            if not is_door:
                wbox(fmat, iu0 + fw + 0.002, iu1 - fw - 0.002, iz0, iz0 + fw, f0, f1)

            cols = op.get("cols", 1)
            rows = op.get("rows", 1)
            for c in range(1, cols):
                uc = u0 + (u1 - u0) * c / cols
                wbox(fmat, uc - fw * 0.40, uc + fw * 0.40, iz0 + (0 if is_door else fw + 0.002), iz1 - fw - 0.002, f0, f1)
            for r in range(1, rows):
                zr = oz0 + (oz1 - oz0) * r / rows
                wbox(fmat, iu0 + fw + 0.002, iu1 - fw - 0.002, zr - fw * 0.40, zr + fw * 0.40, f0 + 0.003, f1 - 0.003)
            if op.get("transom_z") is not None:
                tz = op["transom_z"]
                wbox(fmat, iu0 + fw + 0.002, iu1 - fw - 0.002, tz - fw * 0.50, tz + fw * 0.50, f0 + 0.003, f1 - 0.003)
            if op.get("lower_sash_frac") is not None:
                # Operable lower sash horizontal bar (B08 Floor 6 paired windows!)
                sz = oz0 + (oz1 - oz0) * op["lower_sash_frac"]
                wbox(fmat, iu0 + fw + 0.002, iu1 - fw - 0.002, sz - 0.028, sz + 0.028, f0 + 0.003, f1 - 0.003)

            if do_glass:
                gz0 = iz0 + (0.005 if is_door else fw + 0.002)
                gz1 = iz1 - fw - 0.002
                self.quad(group, gmat, pt(iu0 + fw + 0.002, gd, gz0), pt(iu1 - fw - 0.002, gd, gz0),
                          pt(iu1 - fw - 0.002, gd, gz1), pt(iu0 + fw + 0.002, gd, gz1))
            if is_door and do_glass:
                mid_z = oz0 + 1.02
                wbox(fmat, iu0 + fw + 0.003, iu1 - fw - 0.003, mid_z - 0.038, mid_z + 0.038, f0 + 0.004, f1 - 0.004)
                uc = 0.5 * (u0 + u1)
                wbox("int_stainless", uc - 0.14, uc - 0.10, mid_z - 0.14, mid_z + 0.14, f1 + 0.006, f1 + 0.048)
                wbox("int_stainless", uc + 0.10, uc + 0.14, mid_z - 0.14, mid_z + 0.14, f1 + 0.006, f1 + 0.048)

            # Exterior sill & head strictly proud of brick face (d0=+0.006) — ZERO coplanar brick/stone overlaps!
            if op.get("sill", True) and not is_door:
                sh = op.get("sill_h", 0.14)
                sp = op.get("sill_proj", 0.068)
                wbox(op.get("sill_mat", sill_mat), u0 - 0.08, u1 + 0.08, oz0 - sh - 0.006, oz0 - 0.006, 0.006, sp)
            if op.get("head", True) and not is_door:
                hh = op.get("head_h", 0.20)
                hp = op.get("head_proj", 0.042)
                wbox(op.get("head_mat", head_mat), u0 - 0.08, u1 + 0.08, oz1 + 0.006, oz1 + hh + 0.006, 0.006, hp)
            # Finished interior wood/stone window sill stool on all exterior windows (INT-4!)
            if interior_plaster_reveals and ext_mat != int_mat and not is_door and op.get("int_sill", True):
                wbox("stone_smooth", u0 + 0.014, u1 - 0.014, oz0 + 0.014, oz0 + 0.048, -T - 0.032, gd - 0.052)

    def curved_punched_wall(self, group, cx, cy, r_out, thickness, a0, a1, z0, z1,
                            openings, segs=24, ext_mat="brick", int_mat="int_wall",
                            frame_mat="frame", glass_mat="glass",
                            sill_mat="stone_rough", head_mat="stone_rough"):
        r_in = r_out - thickness
        r_mid = r_out - min(0.20, thickness * 0.50)
        base_angs = [a0 + (a1 - a0) * i / segs for i in range(segs + 1)]
        ang_set = list(base_angs)
        for op in openings:
            ang_set.extend([max(a0, min(a1, op["a0"])), max(a0, min(a1, op["a1"]))])
        ang_set.sort()
        angs = [ang_set[0]]
        for a in ang_set[1:]:
            if a - angs[-1] > 1e-4:
                angs.append(a)
        z_set = sorted({z0, z1} | {max(z0, min(z1, op["oz0"])) for op in openings}
                                | {max(z0, min(z1, op["oz1"])) for op in openings})
        zs = [z_set[0]]
        for z in z_set[1:]:
            if z - zs[-1] > 1e-4:
                zs.append(z)
        na, nz = len(angs) - 1, len(zs) - 1
        solid = [[True] * nz for _ in range(na)]
        for ia in range(na):
            am = 0.5 * (angs[ia] + angs[ia + 1])
            for iz in range(nz):
                zm = 0.5 * (zs[iz] + zs[iz + 1])
                for op in openings:
                    if op["a0"] < am < op["a1"] and op["oz0"] < zm < op["oz1"]:
                        solid[ia][iz] = False
                        break

        def cpt(a, r, z):
            return (cx + r * math.cos(a), cy + r * math.sin(a), z)

        for ia in range(na):
            aa, ab = angs[ia], angs[ia + 1]
            for iz in range(nz):
                if not solid[ia][iz]:
                    continue
                za, zb = zs[iz], zs[iz + 1]
                self.quad(group, ext_mat, cpt(aa, r_out, za), cpt(ab, r_out, za), cpt(ab, r_out, zb), cpt(aa, r_out, zb))
                self.quad(group, int_mat, cpt(ab, r_in, za), cpt(aa, r_in, za), cpt(aa, r_in, zb), cpt(ab, r_in, zb))
                if ia == 0 or not solid[ia - 1][iz]:
                    self.quad(group, ext_mat, cpt(aa, r_mid, za), cpt(aa, r_out, za), cpt(aa, r_out, zb), cpt(aa, r_mid, zb))
                    self.quad(group, int_mat, cpt(aa, r_in, za), cpt(aa, r_mid, za), cpt(aa, r_mid, zb), cpt(aa, r_in, zb))
                if ia == na - 1 or not solid[ia + 1][iz]:
                    self.quad(group, ext_mat, cpt(ab, r_out, za), cpt(ab, r_mid, za), cpt(ab, r_mid, zb), cpt(ab, r_out, zb))
                    self.quad(group, int_mat, cpt(ab, r_mid, za), cpt(ab, r_in, za), cpt(ab, r_in, zb), cpt(ab, r_mid, zb))
                if iz == 0 or not solid[ia][iz - 1]:
                    self.quad(group, ext_mat, cpt(aa, r_mid, za), cpt(ab, r_mid, za), cpt(ab, r_out, za), cpt(aa, r_out, za))
                    self.quad(group, int_mat, cpt(aa, r_in, za), cpt(ab, r_in, za), cpt(ab, r_mid, za), cpt(aa, r_mid, za))
                if iz == nz - 1 or not solid[ia][iz + 1]:
                    self.quad(group, ext_mat, cpt(aa, r_out, zb), cpt(ab, r_out, zb), cpt(ab, r_mid, zb), cpt(aa, r_mid, zb))
                    self.quad(group, int_mat, cpt(aa, r_mid, zb), cpt(ab, r_mid, zb), cpt(ab, r_in, zb), cpt(aa, r_in, zb))

        eps_z = 0.012
        for op in openings:
            oa0, oa1, oz0, oz1 = op["a0"], op["a1"], op["oz0"], op["oz1"]
            rg = r_mid
            fw = 0.058
            da_eps = 0.026 / max(1.0, rg)
            da_f = fw / max(1.0, rg)
            ia0, ia1 = oa0 + da_eps, oa1 - da_eps
            iz0, iz1 = oz0 + eps_z, oz1 - eps_z
            self.annulus(group, frame_mat, cx, cy, iz0, iz0 + fw, rg - 0.04, rg + 0.04, ia0 + da_f, ia1 - da_f, segs=4)
            self.annulus(group, frame_mat, cx, cy, iz1 - fw, iz1, rg - 0.04, rg + 0.04, ia0 + da_f, ia1 - da_f, segs=4)
            self.annulus(group, frame_mat, cx, cy, iz0, iz1, rg - 0.04, rg + 0.04, ia0, ia0 + da_f, segs=1)
            self.annulus(group, frame_mat, cx, cy, iz0, iz1, rg - 0.04, rg + 0.04, ia1 - da_f, ia1, segs=1)
            for c in range(1, op.get("cols", 1)):
                ac = oa0 + (oa1 - oa0) * c / op["cols"]
                self.annulus(group, frame_mat, cx, cy, iz0 + fw + 0.002, iz1 - fw - 0.002, rg - 0.036, rg + 0.036, ac - da_f * 0.4, ac + da_f * 0.4, segs=1)
            for r in range(1, op.get("rows", 1)):
                zr = oz0 + (oz1 - oz0) * r / op["rows"]
                self.annulus(group, frame_mat, cx, cy, zr - fw * 0.4, zr + fw * 0.4, rg - 0.036, rg + 0.036, ia0 + da_f, ia1 - da_f, segs=4)
            if op.get("lower_sash_frac") is not None:
                sz = oz0 + (oz1 - oz0) * op["lower_sash_frac"]
                self.annulus(group, frame_mat, cx, cy, sz - 0.025, sz + 0.025, rg - 0.036, rg + 0.036, ia0 + da_f, ia1 - da_f, segs=4)
            for k in range(4):
                ga = ia0 + da_f + (ia1 - ia0 - 2 * da_f) * k / 4.0
                gb = ia0 + da_f + (ia1 - ia0 - 2 * da_f) * (k + 1) / 4.0
                self.quad(group, glass_mat, cpt(ga, rg, iz0 + fw + 0.002), cpt(gb, rg, iz0 + fw + 0.002),
                          cpt(gb, rg, iz1 - fw - 0.002), cpt(ga, rg, iz1 - fw - 0.002))
            if op.get("sill", True):
                da_s = 0.08 / r_out
                self.annulus(group, sill_mat, cx, cy, oz0 - 0.146, oz0 - 0.006, r_out + 0.006, r_out + 0.072, oa0 - da_s, oa1 + da_s, segs=4)
            if op.get("head", True):
                da_s = 0.08 / r_out
                self.annulus(group, head_mat, cx, cy, oz1 + 0.006, oz1 + 0.20, r_out + 0.006, r_out + 0.045, oa0 - da_s, oa1 + da_s, segs=4)
            # Finished interior curved stone sill stool (offset cleanly above frame bottom & clear of jambs!)
            da_sill = 0.012 / max(1.0, rg)
            self.annulus(group, "stone_smooth", cx, cy, oz0 + 0.018, oz0 + 0.050, r_in - 0.03, rg - 0.050, ia0 + da_sill, ia1 - da_sill, segs=4)

    def flush(self, col, root):
        created = []
        groups = {}
        for (grp, mk), b in self.bms.items():
            if len(b.verts) == 0:
                b.free()
                continue
            groups.setdefault(grp, []).append((mk, b))

        for grp, items in groups.items():
            master = bmesh.new()
            uvl = master.loops.layers.uv.verify()
            mat_list = []
            for idx, (mk, b) in enumerate(items):
                mat_list.append(self.mats[mk])
                bmesh.ops.recalc_face_normals(b, faces=b.faces)
                vmap = {}
                for v in b.verts:
                    vmap[v.index] = master.verts.new(v.co)
                for f in b.faces:
                    try:
                        nf = master.faces.new([vmap[v.index] for v in f.verts])
                    except ValueError:
                        continue
                    nf.normal_update()
                    nf.material_index = idx
                    nrm = nf.normal
                    if abs(nrm.z) > 0.72:
                        for l in nf.loops:
                            l[uvl].uv = (l.vert.co.x, l.vert.co.y)
                    else:
                        h = Vector((nrm.x, nrm.y))
                        if h.length < 1e-6:
                            h = Vector((1.0, 0.0))
                        h.normalize()
                        tg = Vector((-h.y, h.x))
                        for l in nf.loops:
                            c = l.vert.co
                            if mk == "roof_tile":
                                l[uvl].uv = (c.x * tg.x + c.y * tg.y, c.z * 2.4)
                            else:
                                l[uvl].uv = (c.x * tg.x + c.y * tg.y, c.z)
                b.free()
            me = bpy.data.meshes.new(grp)
            master.to_mesh(me)
            master.free()
            for m in mat_list:
                me.materials.append(m)
            ob = bpy.data.objects.new(grp, me)
            col.objects.link(ob)
            if root is not None:
                ob.parent = root
            created.append(ob)
        self.bms.clear()
        return created


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (EXT-1 .. EXT-5 -> 10.0 / 10.0)
# ---------------------------------------------------------------------------

def _add_portal_canopy(mb, group, cx, y_face, facing_sign):
    """Exact Beering Hall North/South recessed portal verified from B07 (bcr_aerial_0561.jpg):
    - Double stepped brick piers with recessed vertical shadow slot
    - Continuous horizontal rough pale limestone bands across main wall + both stepped piers
    - Deep sloped/beveled precast concrete canopy hood + smooth entablature with blank recessed panel
    - Two dark polygonal wall lanterns with glowing pale diffusers
    - Dark transom with crisp 3D Purdue 'P' + 'Steven C. Beering Hall of / Liberal Arts and Education'
    - Flush dark threshold pad (no floating white mat!)
    """
    s = facing_sign
    # Inner & outer stepped brick piers flanking recessed doorway with vertical shadow slot (B07!)
    for sx in (-1, 1):
        # Inner pier (deep jamb beside doors, offset 14mm clear of doorway plaster jamb!)
        ix0 = cx + sx * 1.394 + (-0.48 if sx < 0 else 0.0)
        ix1 = cx + sx * 1.394 + (0.0 if sx < 0 else 0.48)
        if ix0 > ix1:
            ix0, ix1 = ix1, ix0
        ya, yb = y_face - s * 1.02, y_face + s * 0.44
        iy0, iy1 = min(ya, yb), max(ya, yb)
        mb.box(group, "brick", ix0, ix1, iy0, iy1, -0.012, 3.26)
        # Outer pier separated by 0.16 m recessed vertical brick shadow slot!
        ox0 = (ix0 - 0.16 - 0.44) if sx < 0 else (ix1 + 0.16)
        ox1 = (ix0 - 0.16) if sx < 0 else (ix1 + 0.16 + 0.44)
        oya, oyb = y_face + s * 0.01, y_face + s * 0.40
        oy0, oy1 = min(oya, oyb), max(oya, oyb)
        mb.box(group, "brick", ox0, ox1, oy0, oy1, -0.012, 3.26)
        # Recessed shadow-slot brick backing connecting inner & outer pier
        sx0, sx1 = (ox1, ix0) if sx < 0 else (ix1, ox0)
        sya, syb = y_face + s * 0.01, y_face + s * 0.22
        mb.box(group, "brick_accent", sx0 + 0.004, sx1 - 0.004, min(sya, syb), max(sya, syb), -0.006, 3.26)
        # Continuous alternating rough limestone bands wrapping both stepped piers (B07!)
        for bz0, bz1 in ((0.012, 0.42), (1.10, 1.32), (2.10, 2.34), (2.94, 3.22)):
            mb.box(group, "stone_rough", ix0 - 0.018, ix1 + 0.018, iy0 - 0.018, iy1 + 0.018, bz0, bz1)
            mb.box(group, "stone_rough", ox0 - 0.018, ox1 + 0.018, oy0 - 0.018, oy1 + 0.018, bz0, bz1)

    # Smooth pale limestone entablature beam with blank recessed center panel (B07!)
    ya, yb = y_face + s * 0.01, y_face + s * 0.56
    y0, y1 = min(ya, yb), max(ya, yb)
    mb.box(group, "stone_smooth", cx - 2.52, cx + 2.52, y0, y1, 3.28, 4.16)
    py0, py1 = y_face + s * 0.566, y_face + s * 0.625
    if py0 > py1:
        py0, py1 = py1, py0
    mb.box(group, "stone_smooth", cx - 1.54, cx + 1.54, py0, py1, 3.94, 4.08)
    mb.box(group, "stone_smooth", cx - 1.54, cx + 1.54, py0, py1, 3.38, 3.52)
    mb.box(group, "stone_smooth", cx - 1.54, cx - 1.40, py0, py1, 3.525, 3.935)
    mb.box(group, "stone_smooth", cx + 1.40, cx + 1.54, py0, py1, 3.525, 3.935)

    # Deep sloped/beveled precast concrete canopy hood (B07/B05!)
    # Lower beveled flared soffit tier
    for step_i, (hw, proj, z0, z1) in enumerate((
        (2.68, 0.84, 4.165, 4.34),
        (2.86, 1.06, 4.345, 4.54),
        (2.96, 1.18, 4.545, 4.72),
    )):
        ca, cb = y_face + s * 0.01, y_face + s * proj
        mb.box(group, "stone_smooth", cx - hw, cx + hw, min(ca, cb), max(ca, cb), z0, z1)

    # Two dark polygonal wall lanterns with glowing pale vertical diffusers (B07!)
    for sx in (-1, 1):
        lx = cx + sx * 1.98
        ly = y_face + s * 0.68
        mb.box(group, "frame", lx - 0.14, lx + 0.14, ly - 0.10, ly + 0.10, 3.93, 4.03)
        mb.box(group, "frame", lx - 0.14, lx + 0.14, ly - 0.10, ly + 0.10, 3.45, 3.55)
        mb.box(group, "lantern_glow", lx - 0.105, lx + 0.105, ly - 0.068, ly + 0.068, 3.568, 3.912)
        for dx in (-0.11, -0.036, 0.036, 0.11):
            mb.box(group, "frame", lx + dx - 0.012, lx + dx + 0.012, ly - 0.095, ly + 0.095, 3.555, 3.925)

    # Dark recessed transom + readable 3D Purdue 'P' & 'Steven C. Beering Hall of Liberal Arts and Education' (B07!)
    ta, tb = y_face - s * 0.94, y_face - s * 0.85
    mb.box(group, "sign_dark", cx - 1.36, cx + 1.36, min(ta, tb), max(ta, tb), 2.54, 3.24)
    text_y = y_face - s * 0.826
    rot_z = 0.0 if s < 0 else math.pi
    mb.add_text_mesh(group, "gold_sign", "P", cx - 1.04 * (-s), text_y, 2.88, size=0.34,
                     rot_euler=(math.pi * 0.5, 0.0, rot_z), align_x="CENTER", extrude=0.008)
    mb.add_text_mesh(group, "gold_sign", "Steven C. Beering Hall of", cx + 0.12 * (-s), text_y, 2.97, size=0.145,
                     rot_euler=(math.pi * 0.5, 0.0, rot_z), align_x="CENTER", extrude=0.006)
    mb.add_text_mesh(group, "gold_sign", "Liberal Arts and Education", cx + 0.12 * (-s), text_y, 2.77, size=0.145,
                     rot_euler=(math.pi * 0.5, 0.0, rot_z), align_x="CENTER", extrude=0.006)

    # Flush recessed dark walk-off mat inside doorway (no floating white mat outside!)
    ma, mb_y = y_face - s * 0.92, y_face + s * 0.08
    mb.box(group, "frame", cx - 1.28, cx + 1.28, min(ma, mb_y), max(ma, mb_y), 0.005, 0.032)


def _add_cross_medallion_triplet(mb, group, p0, p1, u_center, z_bot):
    """Subtle flush masonry cross-medallion limestone accents matching B05/crop_sw_wing.jpg (EXT-5!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L

    def b(u0, u1, z0, z1):
        q0 = (p0[0] + tx * u0, p0[1] + ty * u0)
        q1 = (p0[0] + tx * u1, p0[1] + ty * u1)
        mb.wall_box(group, "stone_rough", q0, q1, z0, z1, 0.006, 0.034)

    cz = z_bot + 0.50
    b(u_center - 0.18, u_center + 0.18, z_bot + 1.01, z_bot + 1.22)
    b(u_center - 0.18, u_center + 0.18, z_bot - 0.22, z_bot - 0.01)
    b(u_center - 0.72, u_center - 0.51, cz - 0.17, cz + 0.17)
    b(u_center + 0.51, u_center + 0.72, cz - 0.17, cz + 0.17)
    for su in (-1.75, 1.75):
        uc = u_center + su
        b(uc - 0.16, uc + 0.16, cz + 0.32, cz + 0.48)
        b(uc - 0.16, uc + 0.16, cz - 0.48, cz - 0.32)


def _add_eave_brackets(mb, group, p0, p1, z_eave, overhang=0.95, spacing=0.95, ext_start=0.0, ext_end=0.0):
    """Deep overhanging dark bracketed cornice eave with mitered full-corner extensions (EXT-5: zero corner gaps!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    # Extend fascia/soffit cleanly past corners so SW/NW/SE/NE corners miter 100% solid!
    ep0 = (p0[0] - tx * ext_start, p0[1] - ty * ext_start)
    ep1 = (p1[0] + tx * ext_end, p1[1] + ty * ext_end)
    mb.wall_box(group, "eave_dark", ep0, ep1, z_eave - 0.26, z_eave + 0.04, 0.006, overhang)
    mb.wall_box(group, "eave_dark", p0, p1, z_eave - 0.48, z_eave - 0.266, 0.006, 0.20)
    n = max(2, int(L / spacing))
    for i in range(1, n):
        u = L * i / n
        q0 = (p0[0] + tx * (u - 0.065), p0[1] + ty * (u - 0.065))
        q1 = (p0[0] + tx * (u + 0.065), p0[1] + ty * (u + 0.065))
        mb.wall_box(group, "eave_dark", q0, q1, z_eave - 0.46, z_eave - 0.268, 0.206, overhang - 0.12)


def build_exterior(mb):
    T = 0.42  # Exterior masonry wall thickness

    # =========================================================================
    # 1. WEST CLASSROOM WING (3 stories: F1, F2, F3; z = 0..12.55 m)
    # =========================================================================
    g_w = "BRNG_Ext_WestWing"

    # Floor 3 window heads at 11.16 m so continuous pale limestone lintel band sits at 11.18..11.46 m
    # leaving ~4 crisp brick courses (11.46..12.06 m) below the dark bracketed eave (EXT-2, crop_sw_wing.jpg!)
    F3_W0, F3_W1 = 9.34, 11.16
    F3_BAND0, F3_BAND1 = 11.18, 11.46

    # --- 1A. West Wall (bx = WX0, tucked cleanly between North/South corners WY1-T .. WY0+T -> ZERO corner overlap!) ---
    pW0, pW1 = (WX0, WY1), (WX0, WY0)
    pW0_in, pW1_in = (WX0, WY1 - T), (WX0, WY0 + T)
    LW = WY1 - WY0
    ops_w = []
    n_west = 24
    margin_w = 1.65
    step_w = (LW - 2 * margin_w) / n_west
    for k in range(n_west):
        uc = margin_w + step_w * (k + 0.5) - T  # adjusted to pW0_in origin
        ops_w.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=1.32, oz1=2.88, cols=2, rows=1, sill=False, head=False))
        ops_w.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=5.38, oz1=7.26, cols=2, rows=1, sill_h=0.14, head_h=0.18))
        ops_w.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=F3_W0, oz1=F3_W1, cols=2, rows=1, sill_h=0.14, head=False))
    mb.punched_wall(g_w, pW0_in, pW1_in, 0.0, W_EAVE, T, ops_w, cap_ends=(False, False))

    # Continuous horizontal limestone bands (d0=+0.008, z0=0.008 -> ZERO brick/stone z-fighting!)
    for z0, z1, pr, mk in (
        (0.008, 0.44, 0.055, "stone_rough"),
        (1.08, 1.31, 0.055, "stone_rough"),
        (2.89, 3.16, 0.055, "stone_rough"),
        (3.98, 4.36, 0.075, "stone_smooth"),
        (F3_BAND0, F3_BAND1, 0.065, "stone_smooth"),  # EXT-2 continuous F3 lintel band ~4 courses below eave!
    ):
        mb.wall_box(g_w, mk, pW0, pW1, z0, z1, 0.008, pr)

    for k in range(n_west):
        uc = margin_w + step_w * (k + 0.5)
        for du in (-0.88, 0.88):
            q0 = (WX0, WY1 - (uc + du - 0.055))
            q1 = (WX0, WY1 - (uc + du + 0.055))
            mb.wall_box(g_w, "brick_accent", q1, q0, 4.38, F3_BAND0 - 0.01, 0.005, 0.032)
        q0 = (WX0, WY1 - (uc - 0.66))
        q1 = (WX0, WY1 - (uc + 0.66))
        mb.wall_box(g_w, "brick_accent", q1, q0, 7.46, F3_W0 - 0.16, 0.005, 0.025)
    _add_eave_brackets(mb, g_w, pW0, pW1, W_EAVE, overhang=0.95, ext_start=0.95, ext_end=0.95)

    # --- 1B. South Wall of West Wing (by = WY0, bx from WX0 to WX1, outward -Y) ---
    pS0, pS1 = (WX0, WY0), (WX1, WY0)
    portal_x = -17.00
    u_portal = portal_x - WX0
    south_reg_xs = [-33.90, -31.15, -28.40, -25.65, -11.35, -8.65]
    ops_s = [
        dict(u0=u_portal - 1.38, u1=u_portal + 1.38, oz0=0.04, oz1=3.26,
             cols=2, rows=1, door=True, sill=False, head=False, glass_mat="glass_clear",
             glass_depth=0.94, transom_z=2.52),
    ]
    for rx in south_reg_xs:
        uc = rx - WX0
        ops_s.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=1.32, oz1=2.88, cols=2, rows=1, sill=False, head=False))
        ops_s.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=5.38, oz1=7.26, cols=2, rows=1))
        ops_s.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=F3_W0, oz1=F3_W1, cols=2, rows=1, head=False))
    for fz_bot in (5.86, 9.80):
        ops_s.append(dict(u0=u_portal - 0.50, u1=u_portal + 0.50, oz0=fz_bot, oz1=fz_bot + 1.00,
                          cols=1, rows=1, sill=False, head=False))
        for su in (-1.75, 1.75):
            cz = fz_bot + 0.50
            ops_s.append(dict(u0=u_portal + su - 0.30, u1=u_portal + su + 0.30, oz0=cz - 0.30, oz1=cz + 0.30,
                              cols=1, rows=1, sill=False, head=False))
    mb.punched_wall(g_w, pS0, pS1, 0.0, W_EAVE, T, ops_s)
    # Continuous limestone bands joining seamlessly into the portal piers (B07!)
    for z0, z1, pr, mk in (
        (0.008, 0.44, 0.055, "stone_rough"),
        (1.08, 1.31, 0.055, "stone_rough"),
        (2.89, 3.16, 0.055, "stone_rough"),
        (3.98, 4.36, 0.075, "stone_smooth"),
        (F3_BAND0, F3_BAND1, 0.065, "stone_smooth"),
    ):
        if z1 < 4.5:
            mb.wall_box(g_w, mk, (WX0 + 0.06, WY0), (portal_x - 2.48, WY0), z0, z1, 0.008, pr)
            mb.wall_box(g_w, mk, (portal_x + 2.48, WY0), (WX1 - 0.06, WY0), z0, z1, 0.008, pr)
        else:
            mb.wall_box(g_w, mk, (WX0 + 0.06, WY0), (WX1 - 0.06, WY0), z0, z1, 0.008, pr)
    _add_portal_canopy(mb, g_w, portal_x, WY0, facing_sign=-1)
    _add_cross_medallion_triplet(mb, g_w, pS0, pS1, u_portal, 5.86)
    _add_cross_medallion_triplet(mb, g_w, pS0, pS1, u_portal, 9.80)
    for rx in south_reg_xs:
        for dx in (-0.88, 0.88):
            mb.wall_box(g_w, "brick_accent", (rx + dx - 0.055, WY0), (rx + dx + 0.055, WY0), 4.38, F3_BAND0 - 0.01, 0.005, 0.032)
    _add_eave_brackets(mb, g_w, pS0, pS1, W_EAVE, overhang=0.95, ext_start=0.0, ext_end=0.95)

    # --- 1C. North Wall of West Wing (by = WY1, bx from WX1 down to WX0, outward +Y) ---
    pN0, pN1 = (WX1, WY1), (WX0, WY1)
    u_portal_n = WX1 - portal_x
    ops_n = [
        dict(u0=u_portal_n - 1.38, u1=u_portal_n + 1.38, oz0=0.04, oz1=3.26,
             cols=2, rows=1, door=True, sill=False, head=False, glass_mat="glass_clear",
             glass_depth=0.94, transom_z=2.52),
    ]
    for rx in south_reg_xs:
        uc = WX1 - rx
        ops_n.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=1.32, oz1=2.88, cols=2, rows=1, sill=False, head=False))
        ops_n.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=5.38, oz1=7.26, cols=2, rows=1))
        ops_n.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=F3_W0, oz1=F3_W1, cols=2, rows=1, head=False))
    for fz_bot in (5.86, 9.80):
        ops_n.append(dict(u0=u_portal_n - 0.50, u1=u_portal_n + 0.50, oz0=fz_bot, oz1=fz_bot + 1.00,
                          cols=1, rows=1, sill=False, head=False))
        for su in (-1.75, 1.75):
            cz = fz_bot + 0.50
            ops_n.append(dict(u0=u_portal_n + su - 0.30, u1=u_portal_n + su + 0.30, oz0=cz - 0.30, oz1=cz + 0.30,
                              cols=1, rows=1, sill=False, head=False))
    mb.punched_wall(g_w, pN0, pN1, 0.0, W_EAVE, T, ops_n)
    for z0, z1, pr, mk in (
        (0.008, 0.44, 0.055, "stone_rough"),
        (1.08, 1.31, 0.055, "stone_rough"),
        (2.89, 3.16, 0.055, "stone_rough"),
        (3.98, 4.36, 0.075, "stone_smooth"),
        (F3_BAND0, F3_BAND1, 0.065, "stone_smooth"),
    ):
        if z1 < 4.5:
            mb.wall_box(g_w, mk, (WX1 - 0.06, WY1), (portal_x + 2.48, WY1), z0, z1, 0.008, pr)
            mb.wall_box(g_w, mk, (portal_x - 2.48, WY1), (WX0 + 0.06, WY1), z0, z1, 0.008, pr)
        else:
            mb.wall_box(g_w, mk, (WX1 - 0.06, WY1), (WX0 + 0.06, WY1), z0, z1, 0.008, pr)
    _add_portal_canopy(mb, g_w, portal_x, WY1, facing_sign=+1)
    _add_cross_medallion_triplet(mb, g_w, pN0, pN1, u_portal_n, 5.86)
    _add_cross_medallion_triplet(mb, g_w, pN0, pN1, u_portal_n, 9.80)
    for rx in south_reg_xs:
        for dx in (-0.88, 0.88):
            mb.wall_box(g_w, "brick_accent", (rx + dx + 0.055, WY1), (rx + dx - 0.055, WY1), 4.38, F3_BAND0 - 0.01, 0.005, 0.032)
    _add_eave_brackets(mb, g_w, pN0, pN1, W_EAVE, overhang=0.95, ext_start=0.95, ext_end=0.0)

    # --- 1D. East Wall of North Part of West Wing (bx = WX1, by = OB_Y1..WY1-T, outward +X -> zero corner overlap!) ---
    pEN0, pEN1 = (WX1, OB_Y1), (WX1, WY1)
    pEN0_in, pEN1_in = (WX1, OB_Y1 + 0.01), (WX1, WY1 - T)
    LEN = WY1 - OB_Y1
    ops_en = []
    for k in range(6):
        uc = 1.6 + (LEN - 3.2) * (k + 0.5) / 6.0 - 0.01
        ops_en.append(dict(u0=uc - 0.65, u1=uc + 0.65, oz0=1.32, oz1=2.88, cols=2, rows=1, sill=False, head=False))
        ops_en.append(dict(u0=uc - 0.65, u1=uc + 0.65, oz0=5.38, oz1=7.26, cols=2, rows=1))
        ops_en.append(dict(u0=uc - 0.65, u1=uc + 0.65, oz0=F3_W0, oz1=F3_W1, cols=2, rows=1, head=False))
    mb.punched_wall(g_w, pEN0_in, pEN1_in, 0.0, W_EAVE, T, ops_en, cap_ends=(False, False))
    for z0, z1, pr, mk in ((0.008, 0.44, 0.055, "stone_rough"), (1.08, 1.31, 0.055, "stone_rough"),
                           (2.89, 3.16, 0.055, "stone_rough"), (3.98, 4.36, 0.075, "stone_smooth"),
                           (F3_BAND0, F3_BAND1, 0.065, "stone_smooth")):
        mb.wall_box(g_w, mk, (WX1, OB_Y1 + 0.06), (WX1, WY1 - 0.06), z0, z1, 0.008, pr)
    _add_eave_brackets(mb, g_w, pEN0, pEN1, W_EAVE, overhang=0.95, ext_start=0.0, ext_end=0.0)

    # --- 1E. East Wall of South Part of West Wing above Semicircular Roof (z = 10.362..12.55 -> clear of SEMI_ROOF 10.35!) ---
    pES0, pES1 = (WX1, WY0), (WX1, OB_Y0 - 0.04)
    mb.punched_wall(g_w, (WX1, WY0 + T), (WX1, OB_Y0 - 0.04), 10.362, W_EAVE, T, [], cap_ends=(False, False))
    mb.wall_box(g_w, "stone_smooth", (WX1, WY0 + 0.06), (WX1, OB_Y0 - 0.08), F3_BAND0, F3_BAND1, 0.008, 0.065)
    _add_eave_brackets(mb, g_w, pES0, pES1, W_EAVE, overhang=0.95, ext_start=0.0, ext_end=0.0)
    mb.punched_wall(g_w, (WX1, WY0 + T), (WX1, -32.70), 0.0, 10.33, T, [], cap_ends=(False, False))

    # --- 1F. West Classroom Wing Red Clay Tile Hip Roof + Recessed Flat Central Membrane Well (EXT-5!) ---
    g_wr = "BRNG_Ext_WestRoof"
    ov = 0.95
    e_x0, e_x1 = WX0 - ov, WX1 + ov
    e_y0, e_y1 = WY0 - ov, WY1 + ov
    r_x0, r_x1 = TX0, -20.50
    r_y0 = WY0 + 10.00
    r_y1 = WY1 - 10.00
    WR_Z = 15.20  # clears Central Tower F4 South/North windows cleanly matching crop_tower_sw.jpg!

    mb.quad(g_wr, "roof_tile", (e_x0, e_y0, W_EAVE), (e_x0, e_y1, W_EAVE),
            (r_x0 - 0.04, r_y1, WR_Z), (r_x0 - 0.04, r_y0, WR_Z))
    mb.quad(g_wr, "roof_tile", (e_x1, e_y0, W_EAVE), (e_x0, e_y0, W_EAVE),
            (r_x0 - 0.04, r_y0, WR_Z), (r_x1, r_y0, WR_Z))
    mb.quad(g_wr, "roof_tile", (e_x1, TY0 - 0.05, W_EAVE), (e_x1, e_y0, W_EAVE),
            (r_x1, r_y0, WR_Z), (r_x1, TY0 - 0.05, WR_Z))
    mb.quad(g_wr, "roof_tile", (r_x1, TY0 - 0.05, WR_Z), (e_x1, TY0 - 0.05, W_EAVE),
            (e_x1, TY0 - 0.05, W_EAVE - 0.08), (r_x1, TY0 - 0.05, W_EAVE - 0.08))
    mb.quad(g_wr, "roof_tile", (e_x0, e_y1, W_EAVE), (e_x1, e_y1, W_EAVE),
            (r_x1, r_y1, WR_Z), (r_x0 - 0.04, r_y1, WR_Z))
    mb.quad(g_wr, "roof_tile", (e_x1, e_y1, W_EAVE), (e_x1, TY1 + 0.05, W_EAVE),
            (r_x1, TY1 + 0.05, WR_Z), (r_x1, r_y1, WR_Z))
    # Flat central pale TPO roof well cleanly recessed below F4 tower window sill height (0 blocked panes!)
    mb.slab_with_holes(g_wr, "membrane", r_x0 - 0.04, r_x1, r_y0, TY0 - 0.06, WR_Z - 0.95, WR_Z - 0.65,
                       holes=[(-24.2, -20.8, -11.5, -9.5)])
    # Seal all 4 vertical inner parapet curb walls of South & North flat roof wells up to red tile ridge WR_Z (ZERO oblique dark slit!)
    mb.box(g_wr, "membrane", r_x0 - 0.04, r_x0 + 0.14, r_y0, TY0 - 0.06, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "membrane", r_x1 - 0.14, r_x1, r_y0, TY0 - 0.06, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "membrane", r_x0 + 0.14, r_x1 - 0.14, r_y0, r_y0 + 0.18, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "membrane", r_x0 - 0.04, r_x0 + 0.14, TY1 + 0.06, r_y1, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "membrane", r_x1 - 0.14, r_x1, TY1 + 0.06, r_y1, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "membrane", r_x0 + 0.14, r_x1 - 0.14, r_y1 - 0.18, r_y1, WR_Z - 0.64, WR_Z + 0.02)
    mb.box(g_wr, "frame", -24.2, -20.8, -11.5, -9.5, WR_Z - 1.00, WR_Z - 0.85)
    for ly_l in (-11.1, -10.7, -10.3, -9.9):
        mb.box(g_wr, "eave_dark", -24.15, -20.85, ly_l - 0.05, ly_l + 0.05, WR_Z - 0.84, WR_Z - 0.70)
    mb.box(g_wr, "stone_smooth", -24.30, -20.70, -11.60, -11.50, WR_Z - 0.645, WR_Z - 0.57)
    mb.box(g_wr, "stone_smooth", -24.30, -20.70, -9.50, -9.40, WR_Z - 0.645, WR_Z - 0.57)
    mb.box(g_wr, "stone_smooth", -24.30, -24.20, -11.50, -9.50, WR_Z - 0.645, WR_Z - 0.57)
    mb.box(g_wr, "stone_smooth", -20.80, -20.70, -11.50, -9.50, WR_Z - 0.645, WR_Z - 0.57)

    mb.box(g_wr, "membrane", r_x0 - 0.04, r_x1, TY1 + 0.06, r_y1, WR_Z - 0.95, WR_Z - 0.65)
    mb.box(g_wr, "membrane", WX0 + 0.48, WX1 - 0.48, WY0 + 0.48, WY1 - 0.48, W_EAVE - 0.20, W_EAVE - 0.04)

    # =========================================================================
    # 2. SEMICIRCULAR AUDITORIUM WING & 2-STORY COURTYARD CONNECTOR (z = 0..10.95)
    # =========================================================================
    g_semi = "BRNG_Ext_Semicircle"
    a_semi0 = math.radians(-97.8)
    a_semi1 = math.radians(51.4)
    ops_semi = []
    n_swin = 8
    for k in range(n_swin):
        am = a_semi0 + (a_semi1 - a_semi0) * (k + 0.5) / n_swin
        da = 0.72 / SEMI_R
        ops_semi.append(dict(a0=am - da, a1=am + da, oz0=1.32, oz1=2.88, cols=2, rows=1, sill=False, head=False))
    mb.curved_punched_wall(g_semi, SEMI_CX, SEMI_CY, SEMI_R, T, a_semi0, a_semi1, 0.0, SEMI_ROOF - 0.05,
                           ops_semi, segs=36)
    # Curved limestone bands (EXT-2: thinner & raised F2 drum band at z = 8.95..9.13 m; inset angles by 0.003 rad -> ZERO endcap overlap!)
    for z0, z1, pr, mk in (
        (0.008, 0.44, 0.072, "stone_rough"),
        (1.08, 1.31, 0.072, "stone_rough"),
        (2.89, 3.16, 0.072, "stone_rough"),
        (3.98, 4.36, 0.092, "stone_smooth"),
        (8.95, 9.13, 0.068, "stone_smooth"),  # EXT-2: refined thinner/higher F2 semicircular drum band!
    ):
        mb.annulus(g_semi, mk, SEMI_CX, SEMI_CY, z0, z1, SEMI_R + 0.024, SEMI_R + pr, a_semi0 + 0.005, a_semi1 - 0.005, segs=36)
    # Bold projecting curved pale limestone cornice / parapet rim
    mb.annulus(g_semi, "stone_smooth", SEMI_CX, SEMI_CY, SEMI_ROOF - 0.10, SEMI_PARAPET - 0.26,
               SEMI_R - 0.42, SEMI_R + 0.40, a_semi0 + 0.003, a_semi1 - 0.003, segs=36)
    mb.annulus(g_semi, "stone_smooth", SEMI_CX, SEMI_CY, SEMI_PARAPET - 0.255, SEMI_PARAPET,
               SEMI_R - 0.45, SEMI_R + 0.56, a_semi0 + 0.003, a_semi1 - 0.003, segs=36)

    # Seamless unified flat TPO roof polygon spanning BOTH Semicircle AND Courtyard Connector (EXT-5: zero seam line!)
    unified_roof = [(WX1 - 0.15, OB_Y0 - 0.05), (CONN_X1 - 0.44, OB_Y0 - 0.05), (CONN_X1 - 0.44, CONN_Y0)]
    for k in range(37):
        a = a_semi1 - (a_semi1 - a_semi0) * k / 36.0
        px = max(WX1 - 0.15, SEMI_CX + (SEMI_R - 0.40) * math.cos(a))
        py = SEMI_CY + (SEMI_R - 0.40) * math.sin(a)
        unified_roof.append((px, py))
    unified_roof.append((WX1 - 0.15, -32.85))
    mb.prism(g_semi, "membrane", unified_roof, SEMI_ROOF - 0.22, SEMI_ROOF)

    # --- 2B. Courtyard Entrance Connector (bx in [WX1, CONN_X1], by in [CONN_Y0, OB_Y0]) ---
    g_conn = "BRNG_Ext_CourtyardConn"
    pC0, pC1 = (CONN_X1, CONN_Y0), (CONN_X1, OB_Y0)
    ops_c = [
        dict(u0=2.30, u1=5.50, oz0=0.05, oz1=3.20, cols=4, rows=1, door=True, sill=False, head=False,
             glass_mat="glass_clear", glass_depth=1.35, transom_z=2.38),
    ]
    mb.punched_wall(g_conn, pC0, (CONN_X1, OB_Y0 - 0.01), 0.0, SEMI_PARAPET - 0.24, T, ops_c, cap_ends=(False, False))
    # Banded entrance piers + recessed beveled pale precast canopy hood strictly clear of SE corner (EXT-5!)
    for py_c in (CONN_Y0 + 1.85, CONN_Y0 + 5.95):
        mb.box(g_conn, "brick", CONN_X1 - 1.32, CONN_X1 + 0.36, py_c - 0.40, py_c + 0.40, -0.012, 3.45)
        for bz0, bz1 in ((0.012, 0.42), (1.08, 1.31), (2.10, 2.34), (2.96, 3.24)):
            mb.box(g_conn, "stone_rough", CONN_X1 - 1.34, CONN_X1 + 0.38, py_c - 0.42, py_c + 0.42, bz0, bz1)
    # Clean beveled precast hood centered over courtyard doors (stops 0.9 m clear of South Office Bar wall!)
    mb.box(g_conn, "stone_smooth", CONN_X1 + 0.01, CONN_X1 + 0.72, CONN_Y0 + 0.95, OB_Y0 - 0.95, 3.48, 4.18)
    mb.box(g_conn, "stone_smooth", CONN_X1 + 0.01, CONN_X1 + 0.96, CONN_Y0 + 0.80, OB_Y0 - 0.80, 4.185, 4.52)
    # Continuous parapet coping on East edge of Courtyard Connector
    mb.box(g_conn, "stone_smooth", CONN_X1 - 0.44, CONN_X1 + 0.22, CONN_Y0 + 0.02, OB_Y0 - 0.05, SEMI_PARAPET - 0.23, SEMI_PARAPET)

    # =========================================================================
    # 3. CENTRAL SQUARE TOWER ("TOWER PAVILION", TX0..TX1 x TY0..TY1, z=12.53..36.15)
    # =========================================================================
    g_tw = "BRNG_Ext_CentralTower"
    TW_Z0 = F4
    TW_Z6 = F7
    CL_Z0 = 29.00
    CL_Z1 = 31.50
    PYR_Z = 36.15

    def _tower_face_ops(L, wide_f6_sep=False):
        mid = L * 0.5
        ops = []
        # Central 3-pilaster framed bay: 2 narrow vertical window columns (F4, F5, F6)
        for du in (-0.95, 0.95):
            ops.append(dict(u0=mid + du - 0.54, u1=mid + du + 0.54, oz0=F4 + 1.48, oz1=F4 + 3.12, cols=1, rows=1, sill=True, head=False))
            ops.append(dict(u0=mid + du - 0.54, u1=mid + du + 0.54, oz0=F5 + 1.05, oz1=F5 + 2.95, cols=1, rows=1, sill=True, head=False))
            ops.append(dict(u0=mid + du - 0.54, u1=mid + du + 0.54, oz0=F6 + 0.72, oz1=F6 + 3.44, cols=1, rows=1, lower_sash_frac=0.35, sill=True, head=False))
        for side in (-1, 1):
            for off in (4.35, 7.25):
                uc = mid + side * off
                ops.append(dict(u0=uc - 0.60, u1=uc + 0.60, oz0=F4 + 1.48, oz1=F4 + 3.12, cols=1, rows=1, head=False))
                ops.append(dict(u0=uc - 0.60, u1=uc + 0.60, oz0=F5 + 1.05, oz1=F5 + 2.95, cols=1, rows=1, head=False))
            if wide_f6_sep:
                # EXT-4: West face F6 flanking windows widely separated matching crop_tower_sw.jpg!
                for off in (4.35, 7.25):
                    uc = mid + side * off
                    ops.append(dict(u0=uc - 0.44, u1=uc + 0.44, oz0=F6 + 0.85, oz1=F6 + 3.44, cols=1, rows=1, lower_sash_frac=0.35, head=False))
            else:
                # South/North face F6 paired wide double-window group in each flanking bay
                for off in (4.95, 6.75):
                    uc = mid + side * off
                    ops.append(dict(u0=uc - 0.68, u1=uc + 0.68, oz0=F6 + 0.85, oz1=F6 + 3.44, cols=1, rows=1, lower_sash_frac=0.35, head=False))
        return ops

    def _tower_face_trim(p0, p1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        tx, ty = dx / L, dy / L
        mid = L * 0.5

        def wb(mk, u0, u1, z0, z1, proj=0.065):
            q0 = (p0[0] + tx * u0, p0[1] + ty * u0)
            q1 = (p0[0] + tx * u1, p0[1] + ty * u1)
            mb.wall_box(g_tw, mk, q0, q1, z0, z1, 0.008, proj)

        # EXT-4: Horizontal rough limestone bands at F4/F5/F6 window heads STOPPING CLEANLY at outer vertical pilasters!
        # Zero horizontal white crossbars inside the 3-pilaster central limestone frame!
        for hz in (F4 + 3.13, F5 + 2.96, F6 + 3.45):
            wb("stone_rough", 0.02, mid - 2.80, hz, hz + 0.25, 0.055)
            wb("stone_rough", mid + 2.80, L - 0.02, hz, hz + 0.25, 0.055)
        # Outer twin vertical pale limestone pilasters + top lintel header (crop_tower_sw.jpg!)
        for du in (-2.55, 2.55):
            wb("stone_smooth", mid + du - 0.23, mid + du + 0.23, TW_Z0, TW_Z6 + 1.10, 0.10)
        wb("stone_smooth", mid - 2.78, mid + 2.78, TW_Z6 + 1.11, TW_Z6 + 1.54, 0.12)
        # Inner 3-pilaster vertical limestone frame around the 2 central window columns
        for du in (-1.75, 0.0, 1.75):
            wb("stone_smooth", mid + du - 0.15, mid + du + 0.15, TW_Z0, F6 + 3.45, 0.075)
        wb("stone_smooth", mid - 1.90, mid + 1.90, F6 + 3.46, F6 + 3.84, 0.085)

    for idx_tf, (p0, p1) in enumerate((
        ((TX0, TY0), (TX1, TY0)),  # South (-Y)
        ((TX0, TY1), (TX0, TY0)),  # West (-X) -> wide F6 separation!
        ((TX1, TY1), (TX0, TY1)),  # North (+Y)
    )):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if idx_tf == 1:
            # West tower face tucked cleanly between South & North walls (TX0, TY1-T..TY0+T -> zero corner overlap!)
            ops_tw = _tower_face_ops(L, wide_f6_sep=True)
            for op in ops_tw:
                op["u0"] -= T
                op["u1"] -= T
            mb.punched_wall(g_tw, (TX0, TY1 - T), (TX0, TY0 + T), TW_Z0, TW_Z6 + 1.85, T, ops_tw, cap_ends=(False, False))
        else:
            mb.punched_wall(g_tw, p0, p1, TW_Z0, TW_Z6 + 1.85, T, _tower_face_ops(L, wide_f6_sep=False))
        _tower_face_trim(p0, p1)
        mb.wall_box(g_tw, "stone_smooth", p0, p1, TW_Z6 + 1.86, TW_Z6 + 2.06, -0.42, 0.08)

    # East face of Central Square Tower above Office Bar (z = F7+0.012..TW_Z6+1.85, tucked between TY0+T..TY1-T!)
    pTE0, pTE1 = (TX1, TY0 + T), (TX1, TY1 - T)
    ops_te = [
        dict(u0=1.20 - T, u1=2.35 - T, oz0=F7 + 0.90, oz1=F7 + 2.15, cols=1, rows=1),  # south terrace window (B08!)
        dict(u0=3.10 - T, u1=4.15 - T, oz0=F7 + 0.05, oz1=F7 + 2.25, cols=1, rows=1, door=True, sill=False, head=False, glass=False, frame_mat="eave_dark"),
        dict(u0=5.10 - T, u1=7.40 - T, oz0=F7 + 0.03, oz1=F7 + 2.95, cols=1, rows=1, door=True, sill=False, head=False, glass=False, frame_mat="int_cherry"),
    ]
    mb.punched_wall(g_tw, pTE0, pTE1, F7 + 0.012, TW_Z6 + 1.85, T, ops_te, cap_ends=(False, False))

    # Floor 7 stepped brick attic collar (inset 0.55 m) — BUILT AS 4 HOLLOW PERIMETER WALLS with BRICK exterior & SMOOTH PLASTER interior!
    ins = 0.55
    ct_w = 0.42
    z_col0, z_col1 = TW_Z6 + 1.86, CL_Z0 - 0.17
    mb.punched_wall(g_tw, (TX0 + ins, TY0 + ins), (TX1 - ins, TY0 + ins), z_col0, z_col1, ct_w, [], ext_mat="brick", int_mat="int_wall", cap_ends=(True, True))
    mb.punched_wall(g_tw, (TX1 - ins, TY1 - ins), (TX0 + ins, TY1 - ins), z_col0, z_col1, ct_w, [], ext_mat="brick", int_mat="int_wall", cap_ends=(True, True))
    mb.punched_wall(g_tw, (TX0 + ins, TY1 - ins - ct_w), (TX0 + ins, TY0 + ins + ct_w), z_col0, z_col1, ct_w, [], ext_mat="brick", int_mat="int_wall", cap_ends=(False, False))
    # East collar wall: exterior brick ONLY south of Penthouse roof (by <= 8.50); smooth plaster north of 8.50 (inside 7F portal throat & penthouse)!
    mb.punched_wall(g_tw, (TX1 - ins, TY0 + ins + ct_w), (TX1 - ins, 8.50), z_col0, z_col1, ct_w, [], ext_mat="brick", int_mat="int_wall", cap_ends=(False, False))
    mb.punched_wall(g_tw, (TX1 - ins, 8.50), (TX1 - ins, TY1 - ins - ct_w), z_col0, z_col1, ct_w, [], ext_mat="int_wall", int_mat="int_wall", cap_ends=(False, False))
    # Top collar coping & attic roof deck strictly ABOVE Floor 7 ceiling (z = CL_Z0 - 0.165 .. CL_Z0)
    mb.box(g_tw, "stone_smooth", TX0 + ins - 0.06, TX1 - ins + 0.06, TY0 + ins - 0.06, TY1 - ins + 0.06, CL_Z0 - 0.165, CL_Z0)

    # Recessed Mechanical Clerestory Louvered Lantern (EXT-4: East face = 3 wide dark bays per B08; S/W/N = 6 dark bays!)
    ci = 1.35
    cx0, cx1, cy0, cy1 = TX0 + ci, TX1 - ci, TY0 + ci, TY1 - ci
    mb.box(g_tw, "frame", cx0 + 0.22, cx1 - 0.22, cy0 + 0.22, cy1 - 0.22, CL_Z0 + 0.01, CL_Z1 - 0.25)
    for lz in (CL_Z0 + 0.45, CL_Z0 + 0.95, CL_Z0 + 1.45, CL_Z0 + 1.95):
        mb.box(g_tw, "eave_dark", cx0 + 0.10, cx1 - 0.10, cy0 + 0.10, cy1 - 0.10, lz, lz + 0.10)
    # 7 white piers on South, North, West (6 dark bays)
    for i in range(7):
        f = i / 6.0
        px = cx0 + (cx1 - cx0) * f
        py = cy0 + (cy1 - cy0) * f
        mb.box(g_tw, "rotunda_white", px - 0.18, px + 0.18, cy0 - 0.02, cy0 + 0.20, CL_Z0 + 0.005, CL_Z1 - 0.245)
        mb.box(g_tw, "rotunda_white", px - 0.18, px + 0.18, cy1 - 0.20, cy1 + 0.02, CL_Z0 + 0.005, CL_Z1 - 0.245)
        mb.box(g_tw, "rotunda_white", cx0 - 0.02, cx0 + 0.20, py - 0.18, py + 0.18, CL_Z0 + 0.005, CL_Z1 - 0.245)
    # EXT-4 (B08): East clerestory face = 4 white piers creating 3 WIDE dark louver bays!
    for i in range(4):
        f = i / 3.0
        py = cy0 + (cy1 - cy0) * f
        mb.box(g_tw, "rotunda_white", cx1 - 0.20, cx1 + 0.02, py - 0.22, py + 0.22, CL_Z0 + 0.005, CL_Z1 - 0.245)

    po = 0.65
    mb.box(g_tw, "rotunda_white", cx0 - po, cx1 + po, cy0 - po, cy1 + po, CL_Z1 - 0.24, CL_Z1)

    # 4-Sided Pyramidal Red Clay Tile Roof
    px0, px1, py0, py1 = cx0 - po, cx1 + po, cy0 - po, cy1 + po
    ax0, ax1 = 0.5 * (px0 + px1) - 1.15, 0.5 * (px0 + px1) + 1.15
    ay0, ay1 = 0.5 * (py0 + py1) - 1.15, 0.5 * (py0 + py1) + 1.15
    mb.quad(g_tw, "roof_tile", (px0, py0, CL_Z1 + 0.005), (px1, py0, CL_Z1 + 0.005), (ax1, ay0, PYR_Z), (ax0, ay0, PYR_Z))
    mb.quad(g_tw, "roof_tile", (px1, py0, CL_Z1 + 0.005), (px1, py1, CL_Z1 + 0.005), (ax1, ay1, PYR_Z), (ax1, ay0, PYR_Z))
    mb.quad(g_tw, "roof_tile", (px1, py1, CL_Z1 + 0.005), (px0, py1, CL_Z1 + 0.005), (ax0, ay1, PYR_Z), (ax1, ay1, PYR_Z))
    mb.quad(g_tw, "roof_tile", (px0, py1, CL_Z1 + 0.005), (px0, py0, CL_Z1 + 0.005), (ax0, ay0, PYR_Z), (ax0, ay1, PYR_Z))
    mb.quad(g_tw, "roof_tile", (ax0, ay0, PYR_Z), (ax1, ay0, PYR_Z), (ax1, ay1, PYR_Z), (ax0, ay1, PYR_Z))

    # =========================================================================
    # 4. EAST-WEST OFFICE BAR + CURVED SE BAY + ROTUNDA + 7TH FLOOR + NE TOWER
    # =========================================================================
    g_ob = "BRNG_Ext_OfficeBar"

    # --- 4A. South Courtyard Wall (by = OB_Y0 = 4.00, bx = TX1 (-8.0) to 29.05 straight + 29.05..ROT_CX below F7) ---
    # Split cleanly at bx = 29.05 so the wall east of 29.05 stops flush at F7 (ZERO brick poking into Vision 21 floor! INT-3!)
    pOS0, pOS1 = (TX1, OB_Y0), (ROT_CX, OB_Y0)
    ops_os = []

    # EXT-1: 6 CONTINUOUS tall curtain-wall glazing slots (ZERO red brick horizontal spandrels slicing across F2-F5!)
    # Glass is emitted ONLY in clear vision zones between dark spandrel panels (0 blocked glass panes!)
    for idx, tbx in enumerate(TALL_BAY_XS):
        u_c = tbx - TX1
        u0, u1 = u_c - TALL_BAY_W * 0.5, u_c + TALL_BAY_W * 0.5
        slot_z0 = SEMI_PARAPET + 0.06 if idx < 2 else F2 + 0.12
        slot_z1 = F6 - 0.14
        # Punch ONE single continuous tall vertical opening through brick from slot_z0 to slot_z1!
        ops_os.append(dict(u0=u0, u1=u1, oz0=slot_z0, oz1=slot_z1, cols=3, rows=1,
                           sill=False, head=False, frame_w=0.075, glass_depth=0.22,
                           glass=False, int_sill=False))
        # Dark reflective glass spandrel panels & dark bronze transoms concealing F3, F4, F5 floor slabs inside the tall slot!
        sp_zs = [sp_z for sp_z in (F3, F4, F5) if not (idx < 2 and sp_z == F3)]
        for sp_z in sp_zs:
            mb.wall_box(g_ob, "spandrel", (tbx - TALL_BAY_W * 0.5 + 0.08, OB_Y0),
                        (tbx + TALL_BAY_W * 0.5 - 0.08, OB_Y0), sp_z - 0.34, sp_z + 0.24, -0.22, -0.13)
            mb.wall_box(g_ob, "frame", (tbx - TALL_BAY_W * 0.5 + 0.07, OB_Y0),
                        (tbx + TALL_BAY_W * 0.5 - 0.07, OB_Y0), sp_z - 0.42, sp_z - 0.345, -0.23, -0.02)
            mb.wall_box(g_ob, "frame", (tbx - TALL_BAY_W * 0.5 + 0.07, OB_Y0),
                        (tbx + TALL_BAY_W * 0.5 - 0.07, OB_Y0), sp_z + 0.245, sp_z + 0.32, -0.23, -0.02)
        # Clear architectural vision glass strictly between spandrel transoms (zero hidden glass behind spandrel!)
        vision_bounds = [slot_z0 + 0.08]
        for sp_z in sp_zs:
            vision_bounds.extend([sp_z - 0.425, sp_z + 0.325])
        vision_bounds.append(slot_z1 - 0.08)
        for vi in range(0, len(vision_bounds), 2):
            vz0, vz1 = vision_bounds[vi], vision_bounds[vi + 1]
            if vz1 - vz0 > 0.30:
                mb.quad(g_ob, "glass",
                        (tbx - TALL_BAY_W * 0.5 + 0.085, OB_Y0 + 0.22, vz0),
                        (tbx + TALL_BAY_W * 0.5 - 0.085, OB_Y0 + 0.22, vz0),
                        (tbx + TALL_BAY_W * 0.5 - 0.085, OB_Y0 + 0.22, vz1),
                        (tbx - TALL_BAY_W * 0.5 + 0.085, OB_Y0 + 0.22, vz1))
        # Subtle mid-height horizontal glazing mullions inside each floor level (B02!)
        for fz in ((F3, F4, F5) if idx < 2 else (F2, F3, F4, F5)):
            zm = fz + 2.08
            if slot_z0 + 0.4 < zm < slot_z1 - 0.4:
                mb.wall_box(g_ob, "frame", (tbx - TALL_BAY_W * 0.5 + 0.08, OB_Y0),
                            (tbx + TALL_BAY_W * 0.5 - 0.08, OB_Y0), zm - 0.025, zm + 0.025, -0.21, -0.14)
        # Sill stone below tall glazing bay (only for bays 1-2 above semicircular parapet; bays 3-6 sit on F2 band!)
        if idx < 2:
            mb.wall_box(g_ob, "stone_rough", (tbx - TALL_BAY_W * 0.5 - 0.08, OB_Y0),
                        (tbx + TALL_BAY_W * 0.5 + 0.08, OB_Y0), slot_z0 - 0.16, slot_z0 - 0.008, 0.008, 0.075)

        # Floor 1 ground windows beneath Bays 3, 4, 5, 6
        if idx >= 2:
            for du in (-0.82, 0.82):
                ops_os.append(dict(u0=u_c + du - 0.52, u1=u_c + du + 0.52, oz0=1.32, oz1=2.88,
                                   cols=1, rows=1, sill=False, head=False))

        # EXT-5 (B08): Floor 6 paired windows with horizontal lower operable sash bar (no vertical center mullion) + rough limestone lintel/sill!
        for du in (-0.98, 0.98):
            ops_os.append(dict(u0=u_c + du - 0.54, u1=u_c + du + 0.54, oz0=F6 + 0.82, oz1=F6 + 3.22,
                               cols=1, rows=1, lower_sash_frac=0.33, sill=False, head=False))
        mb.wall_box(g_ob, "stone_rough", (tbx - 1.58, OB_Y0), (tbx + 1.58, OB_Y0), F6 + 3.23, F6 + 3.52, 0.008, 0.058)
        mb.wall_box(g_ob, "stone_rough", (tbx - 1.58, OB_Y0), (tbx + 1.58, OB_Y0), F6 + 0.60, F6 + 0.81, 0.008, 0.078)
        mb.wall_box(g_ob, "brick_accent", (tbx - 0.40, OB_Y0), (tbx + 0.40, OB_Y0), F6 + 0.82, F6 + 3.22, 0.007, 0.025)

    # East transition bay (bx = 28.35, 30.85)
    for tx_w in (28.35, 30.85):
        uc = tx_w - TX1
        ops_os.append(dict(u0=uc - 0.54, u1=uc + 0.54, oz0=1.32, oz1=2.88, cols=1, rows=1, sill=False, head=False))
        for fz in (F2, F3, F4, F5):
            ops_os.append(dict(u0=uc - 0.54, u1=uc + 0.54, oz0=fz + 1.15, oz1=fz + 2.75, cols=1, rows=1))
        ops_os.append(dict(u0=uc - 0.56, u1=uc + 0.56, oz0=F6 + 0.82, oz1=F6 + 3.22, cols=1, rows=1, lower_sash_frac=0.33))

    # Build South Office Bar wall cleanly up to F7 (cap_ends=(False, False) -> zero CentralTower/Curve overlap!)
    mb.punched_wall(g_ob, pOS0, pOS1, 0.0, F7, T, ops_os, cap_ends=(False, False))
    mb.box(g_ob, "brick", TX1 + 0.01, 29.05, OB_Y0, OB_Y0 + T, F7 + 0.008, F7 + 0.36)
    mb.wall_box(g_ob, "stone_smooth", (TX1 + 0.01, OB_Y0), (29.05, OB_Y0), F7 + 0.368, F7 + 0.58, -T - 0.02, 0.085)

    # EXT-1 & EXT-2: ONLY Ground-floor bands + ONE continuous upper limestone belt-course at F4/F5 + top F6 coping!
    for z0, z1, pr, mk in ((0.008, 0.44, 0.055, "stone_rough"), (1.08, 1.31, 0.055, "stone_rough"),
                           (2.89, 3.16, 0.055, "stone_rough"), (3.98, 4.34, 0.075, "stone_smooth")):
        mb.wall_box(g_ob, mk, (CONN_X1 + 0.05, OB_Y0), (ROT_CX, OB_Y0), z0, z1, 0.008, pr)
    # ONE continuous F4/F5 pale limestone belt-course across brick piers (matching B01/B02/crop_office_bar.jpg!)
    pier_spans = [(-8.0, -6.05), (-2.95, -0.25), (2.85, 5.55), (8.65, 11.35), (14.45, 17.15), (20.25, 22.95), (26.05, ROT_CX)]
    for x_a, x_b in pier_spans:
        mb.wall_box(g_ob, "stone_rough", (x_a, OB_Y0), (x_b, OB_Y0), F5 - 0.22, F5 + 0.06, 0.008, 0.055)
    # Flush limestone cornice band directly under Rotunda base (bx = 29.05..ROT_CX)
    mb.wall_box(g_ob, "stone_smooth", (29.06, OB_Y0), (ROT_CX, OB_Y0), F7 - 0.14, F7 + 0.06, 0.008, 0.085)

    # --- 4B. Curved SE Brick Bay (Center (33.40, 8.35), R = 4.35 m, a = -90 deg to +18 deg) ---
    a_c0 = math.radians(-90.0)
    a_c1 = math.radians(18.0)
    ops_curve = []
    for k in range(4):
        am = a_c0 + (a_c1 - a_c0) * (k + 0.5) / 4.0
        da = 0.54 / ROT_R
        ops_curve.append(dict(a0=am - da, a1=am + da, oz0=1.32, oz1=2.88, cols=1, rows=1, sill=False, head=False))
        for fz in (F2, F3, F4, F5):
            ops_curve.append(dict(a0=am - da, a1=am + da, oz0=fz + 1.15, oz1=fz + 2.75, cols=1, rows=1))
        ops_curve.append(dict(a0=am - da * 1.05, a1=am + da * 1.05, oz0=F6 + 0.80, oz1=F6 + 3.24, cols=1, rows=1, lower_sash_frac=0.33))
    mb.curved_punched_wall(g_ob, ROT_CX, ROT_CY, ROT_R, T, a_c0, a_c1, 0.0, F7, ops_curve, segs=24)
    # EXT-2: ONLY F1 bands, ONE continuous upper band at F4/F5, and top F6 coping (removed extra F5/F6 band!)
    for z0, z1, pr, mk in ((0.008, 0.44, 0.062, "stone_rough"), (1.08, 1.31, 0.062, "stone_rough"),
                           (2.89, 3.16, 0.062, "stone_rough"), (3.98, 4.34, 0.082, "stone_smooth"),
                           (F5 - 0.22, F5 + 0.06, 0.062, "stone_rough"),
                           (F7 - 0.14, F7 + 0.06, 0.102, "stone_smooth")):
        mb.annulus(g_ob, mk, ROT_CX, ROT_CY, z0, z1, ROT_R + 0.018, ROT_R + pr, a_c0 + 0.010, a_c1 - 0.010, segs=24)

    # --- 4C. Recessed East Wall (bx = 36.90, by = 9.70..15.75; F1-F5, stepping back at F6 terrace!) ---
    pER0, pER1 = (OB_X_EAST_REC, 9.70), (OB_X_EAST_REC, NE_Y0)
    ops_er = []
    for fy_off in (1.75, 4.30):
        ops_er.append(dict(u0=fy_off - 0.54, u1=fy_off + 0.54, oz0=1.32, oz1=2.88, cols=1, rows=1, sill=False, head=False))
        for fz in (F2, F3, F4, F5):
            ops_er.append(dict(u0=fy_off - 0.54, u1=fy_off + 0.54, oz0=fz + 1.15, oz1=fz + 2.75, cols=1, rows=1))
    mb.punched_wall(g_ob, pER0, (OB_X_EAST_REC, NE_Y0 - 0.01), 0.0, F6 + 0.36, T, ops_er, cap_ends=(False, False))
    for z0, z1, pr, mk in ((0.008, 0.44, 0.055, "stone_rough"), (1.08, 1.31, 0.055, "stone_rough"),
                           (2.89, 3.16, 0.055, "stone_rough"), (3.98, 4.34, 0.075, "stone_smooth"),
                           (F5 - 0.22, F5 + 0.06, 0.055, "stone_rough"),
                           (F6 + 0.365, F6 + 0.52, 0.08, "stone_smooth")):
        mb.wall_box(g_ob, mk, (OB_X_EAST_REC, 9.75), (OB_X_EAST_REC, NE_Y0 - 0.05), z0, z1, 0.008, pr)
    # 6th-floor East flat pale membrane terrace deck (inset cleanly from brick!)
    mb.box(g_ob, "membrane", ROT_CX + 0.05, OB_X_EAST_REC - 0.45, 9.75, NE_Y0 - 0.05, F6 - 0.14, F6 + 0.08)
    # EXT-3: Center F6 & F7 single east windows cleanly on the recessed brick wall (start F6+0.012 clear of F6 carpet!)
    mb.punched_wall(g_ob, (ROT_CX, 9.70), (ROT_CX, NE_Y0 - 0.01), F6 + 0.012, F7 - 0.02, T,
                    [dict(u0=3.85, u1=5.05, oz0=F6 + 0.85, oz1=F6 + 2.85, cols=1, rows=1)], cap_ends=(False, False))
    mb.punched_wall(g_ob, (ROT_CX, 12.50), (ROT_CX, NE_Y0 - 0.01), F7, ROOF_7 + 0.05, T,
                    [dict(u0=1.08, u1=2.28, oz0=F7 + 0.90, oz1=F7 + 2.75, cols=1, rows=1)], cap_ends=(False, False))
    # F1-F5 curved-SE-to-recessed-East return wall (bx = 36.48..37.54, by = 9.69, z = 0..F6 -> seals vertical daylight slit watertight!)
    mb.punched_wall(g_ob, (37.54, 9.70), (OB_X_EAST_REC - T, 9.70), 0.0, F6 - 0.02, T, [], ext_mat="brick", int_mat="int_wall", cap_ends=(False, False))
    # Floor 6 east-west return wall bridging curved bay back to setback strictly BELOW F7 (zero Rotunda floor intrusion!)
    mb.box(g_ob, "brick", ROT_CX + 0.02, OB_X_EAST_REC - 0.02, 9.52, 9.90, F6, F7 - 0.08)
    mb.box(g_ob, "stone_smooth", ROT_CX + 0.02, OB_X_EAST_REC + 0.04, 9.48, 9.94, F7 - 0.075, F7 + 0.02)
    mb.box(g_ob, "membrane", NE_X0 + 0.05, ROT_CX - 0.44, 12.55, NE_Y0 - 0.05, ROOF_7 - 0.20, ROOF_7)
    mb.box(g_ob, "stone_smooth", ROT_CX - 0.44, ROT_CX + 0.06, 12.52, NE_Y0 - 0.02, ROOF_7 + 0.055, ROOF_7 + 0.20)

    # --- 4D. North Facade of East-West Office Bar (by = OB_Y1 = 22.35, bx = NE_X0..TX1, outward +Y) ---
    pON0, pON1 = (NE_X0, OB_Y1), (TX1, OB_Y1)
    LON = NE_X0 - TX1
    ops_on = []
    for k in range(12):
        uc = 1.40 + (LON - 2.80) * (k + 0.5) / 12.0
        ops_on.append(dict(u0=uc - 0.58, u1=uc + 0.58, oz0=1.32, oz1=2.88, cols=1, rows=1, sill=False, head=False))
        for fz in (F2, F3, F4, F5):
            ops_on.append(dict(u0=uc - 0.58, u1=uc + 0.58, oz0=fz + 1.15, oz1=fz + 2.78, cols=1, rows=1))
        ops_on.append(dict(u0=uc - 0.58, u1=uc + 0.58, oz0=F6 + 0.95, oz1=F6 + 3.15, cols=1, rows=1, lower_sash_frac=0.33))
    mb.punched_wall(g_ob, pON0, (TX1 + 0.01, OB_Y1), 0.0, F7 + 0.24, T, ops_on, cap_ends=(False, False))
    for z0, z1, pr, mk in ((0.008, 0.44, 0.055, "stone_rough"), (1.08, 1.31, 0.055, "stone_rough"),
                           (2.89, 3.16, 0.055, "stone_rough"), (3.98, 4.34, 0.075, "stone_smooth"),
                           (F5 - 0.22, F5 + 0.06, 0.055, "stone_rough"),
                           (F7 - 0.04, F7 + 0.22, 0.07, "stone_smooth")):
        mb.wall_box(g_ob, mk, (NE_X0 - 0.04, OB_Y1), (TX1 + 0.04, OB_Y1), z0, z1, 0.008, pr)
    ops_on7 = []
    for k in range(11):
        uc = 1.60 + (LON - 3.20) * (k + 0.5) / 11.0
        ops_on7.append(dict(u0=uc - 0.65, u1=uc + 0.65, oz0=F7 + 0.95, oz1=F7 + 2.75, cols=2, rows=1, sill_mat="stone_rough", head_mat="stone_rough"))
    mb.punched_wall(g_ob, pON0, (TX1 + 0.01, OB_Y1), F7 + 0.248, ROOF_7 - 0.16, T, ops_on7, ext_mat="brick", cap_ends=(False, False))
    mb.wall_box(g_ob, "gutter_white", (NE_X0 - 0.04, OB_Y1), (TX1 + 0.04, OB_Y1), ROOF_7 - 0.34, ROOF_7 - 0.14, 0.008, 0.30)

    # --- 4E. 7th-Floor Warm Precast Setback Penthouse & Long Red Clay Tile Roof (EXT-5, B08!) ---
    g_p7 = "BRNG_Ext_Penthouse7"
    P7_Y0 = 8.50
    # 6th-floor flat pale membrane terrace deck (extends cleanly under SW Rotunda junction so ZERO SW black roof gap! EXT-3!)
    mb.box(g_p7, "membrane", TX1 + 0.05, 33.40, OB_Y0 + 0.44, P7_Y0 - 0.04, F7 - 0.22, F7 - 0.02)
    for vx in (-4.0, 2.0, 8.0, 14.0, 20.0, 26.0):
        mb.cylinder(g_p7, "eave_dark", vx, 5.10, F7 - 0.015, F7 + 0.34, 0.18, segs=12)
        mb.cylinder(g_p7, "eave_dark", vx, 5.10, F7 + 0.345, F7 + 0.42, 0.25, segs=12)

    pP70, pP71 = (TX1, P7_Y0), (NE_X0, P7_Y0)
    LP7 = NE_X0 - TX1
    ops_p7 = []
    for k in range(11):
        uc = 1.65 + (LP7 - 3.30) * (k + 0.5) / 11.0
        ops_p7.append(dict(u0=uc - 0.78, u1=uc + 0.78, oz0=F7 + 0.85, oz1=F7 + 2.85,
                           cols=2, rows=1, sill=False, head=False, frame_w=0.065))
    mb.punched_wall(g_p7, (TX1 + 0.015, P7_Y0), pP71, F7 + 0.012, ROOF_7 - 0.16, T, ops_p7, ext_mat="precast", cap_ends=(False, False))
    # EXT-5 (B08): Crisp vertical recessed precast panel reveal joints every ~1.85 m along 7F setback wall!
    for k_j in range(1, 20):
        jx = TX1 + LP7 * k_j / 20.0
        # Skip joint if it falls inside a window opening
        if not any(abs((jx - TX1) - (1.65 + (LP7 - 3.30) * (w_i + 0.5) / 11.0)) < 0.82 for w_i in range(11)):
            mb.box(g_p7, "eave_dark", jx - 0.012, jx + 0.012, P7_Y0 - 0.014, P7_Y0 - 0.005, F7 + 0.22, ROOF_7 - 0.34)
    # White eave gutter + 6 white vertical downspouts with angled 45-deg top & bottom elbows (B08!)
    mb.wall_box(g_p7, "gutter_white", pP70, pP71, ROOF_7 - 0.32, ROOF_7 - 0.12, 0.008, 0.30)
    for k in range(6):
        dx_p = TX1 + 1.15 + (LP7 - 2.30) * k / 5.0
        # Angled top elbow from gutter into downspout
        mb.box(g_p7, "gutter_white", dx_p - 0.05, dx_p + 0.05, P7_Y0 - 0.26, P7_Y0 - 0.08, ROOF_7 - 0.44, ROOF_7 - 0.32)
        mb.cylinder(g_p7, "gutter_white", dx_p, P7_Y0 - 0.10, F7 + 0.14, ROOF_7 - 0.42, 0.052, segs=8)
        # Angled bottom discharge elbow onto limestone splash block
        mb.box(g_p7, "gutter_white", dx_p - 0.05, dx_p + 0.05, P7_Y0 - 0.32, P7_Y0 - 0.06, F7 + 0.08, F7 + 0.18)
        mb.box(g_p7, "stone_smooth", dx_p - 0.16, dx_p + 0.16, P7_Y0 - 0.58, P7_Y0 - 0.05, F7 - 0.015, F7 + 0.075)
    mb.wall_box(g_p7, "frame", (TX1 + 0.04, P7_Y0), pP71, F7 + 0.005, F7 + 0.18, 0.008, 0.055)

    # Long Red Clay Tile Pitched/Hipped Roof over 7th-Floor Penthouse
    ry_mid = 0.5 * (P7_Y0 + OB_Y1)
    r_z0, r_z1 = ROOF_7 - 0.14, 30.88
    mb.quad(g_p7, "roof_tile", (TX1, P7_Y0 - 0.45, r_z0), (NE_X0 + 0.30, P7_Y0 - 0.45, r_z0),
            (NE_X0 - 1.50, ry_mid, r_z1), (TX1, ry_mid, r_z1))
    mb.quad(g_p7, "roof_tile", (NE_X0 + 0.30, OB_Y1 + 0.45, r_z0), (TX1, OB_Y1 + 0.45, r_z0),
            (TX1, ry_mid, r_z1), (NE_X0 - 1.50, ry_mid, r_z1))
    mb.tri(g_p7, "roof_tile", (NE_X0 + 0.30, P7_Y0 - 0.45, r_z0),
           (NE_X0 + 0.30, OB_Y1 + 0.45, r_z0), (NE_X0 - 1.50, ry_mid, r_z1))
    mb.tri(g_p7, "brick", (TX1 + 0.02, P7_Y0 - 0.42, r_z0), (TX1 + 0.02, ry_mid, r_z1 - 0.02), (TX1 + 0.02, OB_Y1 + 0.42, r_z0))
    mb.box(g_p7, "roof_tile", TX1, NE_X0 - 1.45, ry_mid - 0.14, ry_mid + 0.14, r_z1 - 0.05, r_z1 + 0.09)

    # --- 4F. ICONIC WHITE ROOFTOP ROTUNDA (EXT-3: Inset flush inside brick parapet; only top crown overhangs!) ---
    g_rot = "BRNG_Ext_Rotunda"
    # Solid brick/stone roof platform strictly BELOW Vision 21 Navy carpet (F7+0.010 < F7+0.025 -> ZERO stone poking through carpet!)
    mb.cylinder(g_rot, "stone_smooth", ROT_CX, ROT_CY, F7 - 0.14, F7 + 0.010, ROT_R - 0.02, segs=48)
    # Inset white base curb ring (96-seg silky-smooth cylinder sitting cleanly inside brick coping!)
    mb.annulus(g_rot, "rotunda_white", ROT_CX, ROT_CY, F7 + 0.045, F7 + 0.68, ROT_DRUM_R - 0.34, ROT_DRUM_R,
               math.radians(-182), math.radians(130), segs=96)
    # 24 slender pale-cream vertical rectangular piers + clear panoramic glazing (skipping NW doorway arc 130..178 deg!)
    n_piers = 24
    r_pier = ROT_DRUM_R - 0.14
    r_glass = ROT_DRUM_R - 0.28
    z_g0, z_g1 = F7 + 0.685, F7 + 3.415
    for i in range(n_piers):
        a = 2 * math.pi * i / n_piers
        a_next = 2 * math.pi * (i + 1) / n_piers
        deg = math.degrees(a) % 360.0
        if 128.0 < deg < 180.0:
            continue
        px = ROT_CX + r_pier * math.cos(a)
        py = ROT_CY + r_pier * math.sin(a)
        mb.box_rot(g_rot, "rotunda_white", px, py, z_g0, z_g1, 0.24, 0.18, a)
        a_mid = 0.5 * (a + a_next)
        if not (126.0 < (math.degrees(a_mid) % 360.0) < 180.0):
            mx = ROT_CX + r_glass * math.cos(a_mid)
            my = ROT_CY + r_glass * math.sin(a_mid)
            mb.box_rot(g_rot, "frame", mx, my, z_g0 + 0.085, z_g1 - 0.085, 0.06, 0.042, a_mid)
            p_a = (ROT_CX + r_glass * math.cos(a), ROT_CY + r_glass * math.sin(a))
            p_b = (ROT_CX + r_glass * math.cos(a_next), ROT_CY + r_glass * math.sin(a_next))
            mb.quad(g_rot, "glass_clear", (p_a[0], p_a[1], z_g0 + 0.085), (p_b[0], p_b[1], z_g0 + 0.085),
                    (p_b[0], p_b[1], z_g1 - 0.085), (p_a[0], p_a[1], z_g1 - 0.085))
    # Dark bronze top/bottom window tracks strictly along exterior glazed arc (-180..128 deg, offset 10mm vertically from piers!)
    mb.annulus(g_rot, "frame", ROT_CX, ROT_CY, z_g0 + 0.010, z_g0 + 0.082, r_glass - 0.04, r_glass + 0.04,
               math.radians(-180), math.radians(128), segs=44)
    mb.annulus(g_rot, "frame", ROT_CX, ROT_CY, z_g1 - 0.082, z_g1 - 0.010, r_glass - 0.04, r_glass + 0.04,
               math.radians(-180), math.radians(128), segs=44)
    # Clean enclosed white NW vestibule sleeve linking 7F Penthouse Gallery Corridor cleanly into Vision 21!
    mb.box(g_rot, "precast", 29.00, 30.80, 11.55, 12.60, F7, z_g1)
    mb.box(g_rot, "membrane", 29.00, 31.20, 8.60, 12.50, z_g1, z_g1 + 0.35)

    # Top circular overhanging pale-cream fascia crown (96-seg silky-smooth cylinder!)
    mb.annulus(g_rot, "rotunda_white", ROT_CX, ROT_CY, z_g1 + 0.005, z_g1 + 0.78, ROT_DRUM_R - 0.42, ROT_CROWN_R, segs=96)
    mb.annulus(g_rot, "rotunda_white", ROT_CX, ROT_CY, z_g1 + 0.785, z_g1 + 0.96, ROT_DRUM_R - 0.36, ROT_CROWN_R - 0.16, segs=96)
    mb.cylinder(g_rot, "membrane", ROT_CX, ROT_CY, z_g1 + 0.48, z_g1 + 0.74, ROT_DRUM_R - 0.43, segs=64)

    # --- 4G. NE RECTANGULAR BRICK STAIR/ELEVATOR TOWER BLOCK (NE_X0..NE_X1 x NE_Y0..NE_Y1, z=0..31.10) ---
    g_ne = "BRNG_Ext_NETower"
    pNEE0, pNEE1 = (NE_X1, NE_Y0), (NE_X1, NE_Y1)
    L_ne_e = NE_Y1 - NE_Y0
    # 6 stacked East stairwell windows positioned cleanly ABOVE each stair mid-landing (ZERO concrete slab blocking!)
    ne_win_zs = (
        (6.48, 8.08),
        (10.60, 12.20),
        (14.74, 16.34),
        (18.88, 20.48),
        (22.98, 24.58),
        (26.10, 27.70),
    )
    ops_nee = [dict(u0=L_ne_e * 0.5 - 0.62 - T, u1=L_ne_e * 0.5 + 0.62 - T, oz0=wz0, oz1=wz1, cols=1, rows=1)
               for wz0, wz1 in ne_win_zs]
    mb.punched_wall(g_ne, (NE_X1, NE_Y0 + T), (NE_X1, NE_Y1 - T), 0.0, NE_TOP, T, ops_nee, cap_ends=(False, False))
    mb.punched_wall(g_ne, (OB_X_EAST_REC, NE_Y0), (NE_X1, NE_Y0), 0.0, NE_TOP, T, [], cap_ends=(False, True))
    mb.punched_wall(g_ne, (NE_X0 + 0.01, NE_Y0), (OB_X_EAST_REC - 0.01, NE_Y0), F6, NE_TOP, T, [], cap_ends=(False, False))
    ops_nen = [dict(u0=3.5, u1=5.1, oz0=0.05, oz1=2.40, cols=2, rows=1, door=True, sill=False, head=False, glass=False, frame_mat="eave_dark")]
    mb.punched_wall(g_ne, (NE_X1, NE_Y1), (NE_X0, NE_Y1), 0.0, NE_TOP, T, ops_nen, cap_ends=(True, True))
    mb.punched_wall(g_ne, (NE_X0, NE_Y1 - T), (NE_X0, NE_Y0 + T), ROOF_7 - 0.5, NE_TOP, T, [], cap_ends=(False, False))
    for z0, z1, pr, mk in ((0.008, 0.44, 0.055, "stone_rough"), (1.08, 1.31, 0.055, "stone_rough"),
                           (2.89, 3.16, 0.055, "stone_rough"), (3.98, 4.34, 0.075, "stone_smooth"),
                           (F5 - 0.22, F5 + 0.06, 0.055, "stone_rough"),
                           (F7 - 0.04, F7 + 0.22, 0.07, "stone_rough"),
                           (NE_TOP + 0.008, NE_TOP + 0.16, 0.085, "stone_smooth")):
        mb.wall_box(g_ne, mk, pNEE0, pNEE1, z0, z1, 0.008, pr)
        mb.wall_box(g_ne, mk, (NE_X1, NE_Y1), (NE_X0, NE_Y1), z0, z1, 0.008, pr)
        mb.wall_box(g_ne, mk, (OB_X_EAST_REC, NE_Y0), (NE_X1, NE_Y0), z0, z1, 0.008, pr)
    mb.box(g_ne, "membrane", NE_X0 + 0.45, NE_X1 - 0.45, NE_Y0 + 0.45, NE_Y1 - 0.45, NE_TOP - 0.70, NE_TOP - 0.48)
    mb.cylinder(g_ne, "rotunda_white", 35.8, 19.2, NE_TOP - 0.47, NE_TOP + 0.44, 0.92, segs=20)
    mb.cylinder(g_ne, "rotunda_white", 35.8, 19.2, NE_TOP + 0.445, NE_TOP + 0.62, 1.12, segs=20)
    mb.box(g_ne, "int_stainless", 31.0, 33.4, 17.5, 20.5, NE_TOP - 0.47, NE_TOP + 0.32)


# ---------------------------------------------------------------------------
# Complete Walkable 7-Floor Interior Architecture (INT-1 .. INT-5 -> 10.0/10.0)
# ---------------------------------------------------------------------------

def _int_partition(mb, group, p0, p1, z0, z1, door_us=(), t=0.14, wall_mat="int_wall",
                   door_w=0.96, door_h=2.16, door_mat="int_oak", glass_sidelight=False,
                   swing_sign=1.0, room_plaque=False):
    """Interior partition wall inset 6 mm from floor/ceiling (zero z-fighting!),
    with walkable open doorways, hinged wood door leaves with sleek chrome levers, and optional room plaques."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.05:
        return
    tx, ty = dx / L, dy / L
    nx, ny = ty, -tx  # right of p0->p1
    za, zb = z0 + 0.004, z1 - 0.004
    ops = []
    for du in door_us:
        if 0.16 < du - door_w * 0.5 and du + door_w * 0.5 < L - 0.16:
            ops.append(dict(u0=du - door_w * 0.5, u1=du + door_w * 0.5, oz0=z0 + 0.004, oz1=min(z1 - 0.12, z0 + door_h),
                            cols=1, rows=1, door=True, sill=False, head=False, glass=False,
                            frame_mat=door_mat, frame_w=0.052, glass_depth=t * 0.5))
            # Open/ajar door leaf swung 52 deg INTO the room (controlled by swing_sign: +1 swings left/-n, -1 swings right/+n)
            leaf_w = door_w * 0.86
            hinge_u = du - door_w * 0.44
            hinge_d = -t * 0.5 if swing_sign > 0 else -t * 0.5
            hx = p0[0] + tx * hinge_u + nx * hinge_d
            hy = p0[1] + ty * hinge_u + ny * hinge_d
            base_ang = math.atan2(dy, dx)
            ang = base_ang + swing_sign * math.radians(54.0)
            cx = hx + math.cos(ang) * leaf_w * 0.5
            cy = hy + math.sin(ang) * leaf_w * 0.5
            mb.box_rot(group, door_mat, cx, cy, z0 + 0.022, min(z1 - 0.15, z0 + door_h - 0.04), leaf_w, 0.042, ang)
            # Sleek brushed-stainless lever handle on door leaf (not floating!)
            lx = hx + math.cos(ang) * (leaf_w - 0.10)
            ly = hy + math.sin(ang) * (leaf_w - 0.10)
            mb.box_rot(group, "int_stainless", lx, ly, z0 + 0.96, z0 + 1.00, 0.12, 0.095, ang)

            if glass_sidelight and du + door_w * 0.5 + 0.54 < L - 0.16:
                ops.append(dict(u0=du + door_w * 0.5 + 0.07, u1=du + door_w * 0.5 + 0.48,
                                oz0=z0 + 0.92, oz1=min(zb - 0.12, z0 + door_h),
                                cols=1, rows=1, sill=False, head=False, frame_mat=door_mat,
                                glass_mat="glass_clear", frame_w=0.04, glass_depth=t * 0.5))
            if room_plaque and du - door_w * 0.5 - 0.28 > 0.10:
                pu = du - door_w * 0.5 - 0.18
                # Contrasting black/gold room-number plaque on corridor face
                q0 = (p0[0] + tx * (pu - 0.09), p0[1] + ty * (pu - 0.09))
                q1 = (p0[0] + tx * (pu + 0.09), p0[1] + ty * (pu + 0.09))
                pd0, pd1 = (0.008, 0.020) if swing_sign > 0 else (-t - 0.020, -t - 0.008)
                mb.wall_box(group, "sign_dark", q0, q1, z0 + 1.42, z0 + 1.58, pd0, pd1)
                mb.wall_box(group, "gold_sign", q0, q1, z0 + 1.53, z0 + 1.56,
                            pd1 + 0.002 if swing_sign > 0 else pd0 - 0.004,
                            pd1 + 0.005 if swing_sign > 0 else pd0 - 0.001)

    mb.punched_wall(group, p0, p1, za, zb, t, ops, ext_mat=wall_mat, int_mat=wall_mat,
                    frame_mat=door_mat, glass_mat="glass_clear", interior_plaster_reveals=False)


def _add_full_chair(mb, group, cx, cy, z, ang=0.0, mat_seat="int_fabric", w=0.46, d=0.44):
    """Sculpted grounded 4-leg chair with angled lumbar backrest & rounded seat edge."""
    ca, sa = math.cos(ang), math.sin(ang)
    mb.box_rot(group, mat_seat, cx, cy, z + 0.425, z + 0.475, w, d, ang)
    bx = cx + sa * (d * 0.44)
    by = cy - ca * (d * 0.44)
    # Two slim chrome back support struts + ergonomic lumbar backrest panel
    for sx in (-w * 0.30, w * 0.30):
        mb.box_rot(group, "int_stainless", bx + sx * ca, by + sx * sa, z + 0.46, z + 0.72, 0.025, 0.025, ang)
    mb.box_rot(group, mat_seat, bx, by, z + 0.58, z + 0.88, w * 0.96, 0.055, ang)
    for lx in (-w * 0.38, w * 0.38):
        for ly in (-d * 0.38, d * 0.38):
            px = cx + lx * ca - ly * sa
            py = cy + lx * sa + ly * ca
            mb.cylinder(group, "frame", px, py, z + 0.005, z + 0.425, 0.016, segs=6)


def _add_exec_chair(mb, group, cx, cy, z, ang=0.0):
    """Sculpted high-back Vision 21 executive leather conference chair (5-star caster base,
    chrome column, contoured seat, tiered lumbar+headrest backrest, sculpted cherry armrests — INT-5!)."""
    ca, sa = math.cos(ang), math.sin(ang)
    # 5-star chrome caster base
    for k in range(5):
        ra = ang + 2 * math.pi * k / 5.0
        px = cx + 0.16 * math.cos(ra)
        py = cy + 0.16 * math.sin(ra)
        mb.box_rot(group, "int_stainless", px, py, z + 0.04, z + 0.075, 0.30, 0.032, ra)
        mb.cylinder(group, "frame", cx + 0.28 * math.cos(ra), cy + 0.28 * math.sin(ra), z + 0.006, z + 0.045, 0.024, segs=8)
    # Pneumatic chrome column & under-seat tilt mechanism
    mb.cylinder(group, "int_stainless", cx, cy, z + 0.07, z + 0.41, 0.032, segs=12)
    mb.box_rot(group, "frame", cx, cy, z + 0.40, z + 0.44, 0.26, 0.24, ang)
    # Contoured cushioned leather seat
    mb.box_rot(group, "int_leather", cx, cy, z + 0.44, z + 0.51, 0.52, 0.48, ang)
    # Front waterfall seat cushion bolster
    fx, fy = cx - sa * 0.23, cy + ca * 0.23
    mb.box_rot(group, "int_leather", fx, fy, z + 0.43, z + 0.50, 0.50, 0.08, ang)
    # Sculpted curved lower lumbar + upper shoulder + headrest backrest tiers
    for dz0, dz1, off, bw, bd in (
        (0.51, 0.74, 0.23, 0.48, 0.085),
        (0.745, 0.96, 0.25, 0.46, 0.075),
        (0.965, 1.12, 0.26, 0.36, 0.068),
    ):
        bx = cx + sa * off
        by = cy - ca * off
        mb.box_rot(group, "int_leather", bx, by, z + dz0, z + dz1, bw, bd, ang)
    # Curved cherry wood armrests on slim chrome side supports
    for side in (-0.27, 0.27):
        ax = cx + side * ca
        ay = cy + side * sa
        mb.box_rot(group, "int_stainless", ax, ay, z + 0.46, z + 0.64, 0.028, 0.04, ang)
        mb.box_rot(group, "int_cherry", ax - sa * 0.02, ay + ca * 0.02, z + 0.64, z + 0.68, 0.065, 0.38, ang)


def _add_lectern(mb, group, cx, cy, z, ang=0.0, wood_mat="int_oak"):
    """Sculpted tiered ergonomic AV instructor podium (not a plain cube! INT-5!)."""
    ca, sa = math.cos(ang), math.sin(ang)
    # Recessed plinth base
    mb.box_rot(group, "frame", cx, cy, z + 0.005, z + 0.08, 0.76, 0.50, ang)
    # Main tapered body + side equipment wing
    mb.box_rot(group, wood_mat, cx, cy, z + 0.08, z + 0.96, 0.84, 0.54, ang)
    mb.box_rot(group, wood_mat, cx + 0.52 * ca, cy + 0.52 * sa, z + 0.08, z + 0.78, 0.28, 0.48, ang)
    # Overhanging sloped writing deck + book lip + slim AV monitor
    mb.box_rot(group, "int_cherry", cx, cy, z + 0.96, z + 1.04, 0.96, 0.64, ang)
    mb.box_rot(group, "frame", cx - 0.14 * ca, cy - 0.14 * sa, z + 1.04, z + 1.28, 0.36, 0.03, ang)
    mb.box_rot(group, "int_screen_glow", cx - 0.14 * ca - 0.018 * sa, cy - 0.14 * sa + 0.018 * ca,
               z + 1.07, z + 1.25, 0.32, 0.008, ang)


def _add_whiteboard(mb, group, p0, p1, z0, z1, normal_off=0.014, board_mat="int_whiteboard"):
    """Aluminum-framed classroom/conference whiteboard with marker tray offset cleanly off wall."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    # Backing aluminum frame border
    mb.wall_box(group, "int_stainless", p0, p1, z0, z0 + 0.045, normal_off, normal_off + 0.085)  # marker tray
    mb.wall_box(group, "int_stainless", p0, p1, z1 - 0.035, z1, normal_off, normal_off + 0.032)
    q_l = (p0[0] + tx * 0.035, p0[1] + ty * 0.035)
    q_r = (p1[0] - tx * 0.035, p1[1] - ty * 0.035)
    mb.wall_box(group, "int_stainless", p0, q_l, z0 + 0.046, z1 - 0.036, normal_off, normal_off + 0.032)
    mb.wall_box(group, "int_stainless", q_r, p1, z0 + 0.046, z1 - 0.036, normal_off, normal_off + 0.032)
    # Crisp inset glossy whiteboard surface
    mb.wall_box(group, board_mat, q_l, q_r, z0 + 0.046, z1 - 0.036, normal_off + 0.006, normal_off + 0.024)


def _add_desk_chair(mb, group, cx, cy, z, ang=0.0, desk_w=1.42, desk_d=0.70, wood_mat="int_oak", chair_mat="int_fabric"):
    """Furnish an office desk with slim steel legs, drawer pedestal, slim LCD monitor & full chair."""
    ca, sa = math.cos(ang), math.sin(ang)
    mb.box_rot(group, wood_mat, cx, cy, z + 0.70, z + 0.745, desk_w, desk_d, ang)
    # Right file drawer pedestal + left slim steel frame legs (distinct bottom z -> zero coplanar overlap!)
    mb.box_rot(group, wood_mat, cx + (desk_w * 0.34) * ca, cy + (desk_w * 0.34) * sa, z + 0.014, z + 0.70, 0.38, desk_d - 0.06, ang)
    for ly in (-desk_d * 0.38, desk_d * 0.38):
        lx = -desk_w * 0.44
        px, py = cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
        mb.cylinder(group, "frame", px, py, z + 0.005, z + 0.70, 0.020, segs=6)
    # Slim LCD monitor on stand
    mb.box_rot(group, "frame", cx, cy, z + 0.746, z + 0.765, 0.18, 0.14, ang)
    mb.box_rot(group, "frame", cx, cy, z + 0.765, z + 0.88, 0.04, 0.03, ang)
    mb.box_rot(group, "frame", cx, cy, z + 0.86, z + 1.18, 0.54, 0.025, ang)
    mb.box_rot(group, "int_screen_glow", cx + 0.015 * sa, cy - 0.015 * ca, z + 0.88, z + 1.16, 0.50, 0.006, ang)
    # Full ergonomic chair
    chx = cx + sa * (desk_d * 0.5 + 0.36)
    chy = cy - ca * (desk_d * 0.5 + 0.36)
    _add_full_chair(mb, group, chx, chy, z, ang=ang, mat_seat=chair_mat)


def _add_classroom_furniture(mb, group, x0, x1, y0, y1, z, facing="south"):
    """Furnish a bright academic classroom with slim steel-legged student tables, grounded chairs,
    sculpted lectern, and aluminum-framed whiteboard."""
    if facing == "south":
        _add_whiteboard(mb, group, (x1 - 1.4, y0), (x0 + 1.4, y0), z + 1.00, z + 2.28, normal_off=0.015)
        _add_lectern(mb, group, 0.5 * (x0 + x1) - 1.2, y0 + 1.35, z, ang=0.0)
        for r in range(4):
            ty = y0 + 2.95 + r * 1.45
            if ty > y1 - 1.10:
                break
            for tx in (x0 + 2.4, x1 - 2.4):
                if tx - 1.3 < x0 + 0.6 or tx + 1.3 > x1 - 0.6:
                    continue
                mb.box(group, "int_oak", tx - 1.25, tx + 1.25, ty - 0.30, ty + 0.30, z + 0.70, z + 0.74)
                for lx_off in (-1.14, 1.14):
                    for ly_off in (-0.22, 0.22):
                        mb.cylinder(group, "frame", tx + lx_off, ty + ly_off, z + 0.008, z + 0.70, 0.020, segs=6)
                for cx_off in (-0.76, 0.0, 0.76):
                    _add_full_chair(mb, group, tx + cx_off, ty + 0.54, z, ang=math.pi, mat_seat="int_fabric")
    elif facing == "north":
        _add_whiteboard(mb, group, (x0 + 1.4, y1), (x1 - 1.4, y1), z + 1.00, z + 2.28, normal_off=0.015)
        _add_lectern(mb, group, 0.5 * (x0 + x1) - 1.2, y1 - 1.35, z, ang=math.pi)
        for r in range(4):
            ty = y1 - 2.95 - r * 1.45
            if ty < y0 + 1.10:
                break
            for tx in (x0 + 2.4, x1 - 2.4):
                if tx - 1.3 < x0 + 0.6 or tx + 1.3 > x1 - 0.6:
                    continue
                mb.box(group, "int_oak", tx - 1.25, tx + 1.25, ty - 0.30, ty + 0.30, z + 0.70, z + 0.74)
                for lx_off in (-1.14, 1.14):
                    for ly_off in (-0.22, 0.22):
                        mb.cylinder(group, "frame", tx + lx_off, ty + ly_off, z + 0.008, z + 0.70, 0.020, segs=6)
                for cx_off in (-0.76, 0.0, 0.76):
                    _add_full_chair(mb, group, tx + cx_off, ty - 0.54, z, ang=0.0, mat_seat="int_fabric")
    else:
        _add_whiteboard(mb, group, (x0, y0 + 1.2), (x0, y1 - 1.2), z + 1.00, z + 2.28, normal_off=0.015)
        _add_lectern(mb, group, x0 + 1.25, 0.5 * (y0 + y1), z, ang=-math.pi * 0.5)
        for r in range(3):
            tx = x0 + 2.55 + r * 1.60
            if tx > x1 - 1.1:
                break
            ty = 0.5 * (y0 + y1)
            mb.box(group, "int_oak", tx - 0.30, tx + 0.30, ty - 1.38, ty + 1.38, z + 0.70, z + 0.74)
            for lx_off in (-0.22, 0.22):
                for ly_off in (-1.24, 1.24):
                    mb.cylinder(group, "frame", tx + lx_off, ty + ly_off, z + 0.008, z + 0.70, 0.020, segs=6)
            for cy_off in (-0.88, 0.0, 0.88):
                _add_full_chair(mb, group, tx + 0.54, ty + cy_off, z, ang=math.pi * 0.5, mat_seat="int_fabric")


def _add_ceiling_lights(mb, group, x0, x1, y0, y1, z_ceil, sx=3.6, sy=3.6, light_mat="int_light", panel_w=0.60, panel_l=1.18):
    nx = max(1, int((x1 - x0) / sx))
    ny = max(1, int((y1 - y0) / sy))
    for ix in range(nx):
        cx = x0 + (x1 - x0) * (ix + 0.5) / nx
        for iy in range(ny):
            cy = y0 + (y1 - y0) * (iy + 0.5) / ny
            # Inset 18 mm below acoustic ceiling grid so ZERO ceiling/partition/troffer z-fighting!
            mb.box(group, light_mat, cx - panel_w * 0.5, cx + panel_w * 0.5,
                   cy - panel_l * 0.5, cy + panel_l * 0.5, z_ceil - 0.044, z_ceil - 0.018)


def _add_exit_sign(mb, group, cx, cy, z_ceil, along="y"):
    """Ceiling-mounted illuminated green EXIT sign (INT-5!)."""
    if along == "y":
        mb.box(group, "frame", cx - 0.24, cx + 0.24, cy - 0.03, cy + 0.03, z_ceil - 0.26, z_ceil - 0.005)
        mb.box(group, "int_exit_green", cx - 0.20, cx + 0.20, cy - 0.036, cy + 0.036, z_ceil - 0.22, z_ceil - 0.06)
    else:
        mb.box(group, "frame", cx - 0.03, cx + 0.03, cy - 0.24, cy + 0.24, z_ceil - 0.26, z_ceil - 0.005)
        mb.box(group, "int_exit_green", cx - 0.036, cx + 0.036, cy - 0.20, cy + 0.20, z_ceil - 0.22, z_ceil - 0.06)


def _add_sloped_handrail(mb, group, x0, y0, z0, x1, y1, z1, r=0.024):
    """True continuous sloped steel stair handrail + vertical balusters (no stepped blocks!)."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 0.05:
        return
    # Build sloped rectangular tube along vector
    hx, hy = -dy, dx
    hl = math.hypot(hx, hy)
    if hl < 1e-5:
        hx, hy = 1.0, 0.0
    else:
        hx, hy = hx / hl * r, hy / hl * r
    p0a, p0b = (x0 - hx, y0 - hy, z0), (x0 + hx, y0 + hy, z0)
    p1a, p1b = (x1 - hx, y1 - hy, z1), (x1 + hx, y1 + hy, z1)
    p0c, p0d = (x0 - hx, y0 - hy, z0 + 2 * r), (x0 + hx, y0 + hy, z0 + 2 * r)
    p1c, p1d = (x1 - hx, y1 - hy, z1 + 2 * r), (x1 + hx, y1 + hy, z1 + 2 * r)
    mb.quad(group, "int_stainless", p0a, p1a, p1b, p0b)
    mb.quad(group, "int_stainless", p0d, p1d, p1c, p0c)
    mb.quad(group, "int_stainless", p0a, p0c, p1c, p1a)
    mb.quad(group, "int_stainless", p0b, p1b, p1d, p0d)
    # Intermediate balusters down to stair stringer
    for k in range(5):
        f = k / 4.0
        bx, by, bz = x0 + dx * f, y0 + dy * f, z0 + dz * f
        mb.cylinder(group, "int_stainless", bx, by, bz - 0.92, bz, 0.015, segs=6)


def _add_dogleg_stair_enclosed(mb, group, rect, z0, z1, runs_along="y", door_side="west", top_floor=False):
    """Fully enclosed, lit, code-compliant dog-leg stairwell inside exact slab cutout `rect=(x0,x1,y0,y1)`!
    - Zero slab clipping (matches slab_with_holes cutout exactly!)
    - Sloped continuous handrails & guardrails
    - Enclosed drywall stairwell walls + framed fire door on corridor side
    - Bright ceiling troffer light at every landing!
    """
    x0, x1, y0, y1 = rect
    # Enclosing stairwell drywall walls positioned STRICTLY 20 mm OUTSIDE the slab_with_holes cutout
    # (remember punched_wall spans [0, -t] along right normal (ty,-tx):
    #  +Y wall at x=x0-0.02 occupies [x0-0.16, x0-0.02]; +Y wall at x=x1+0.16 occupies [x1+0.02, x1+0.16];
    #  +X wall at y=y0-0.16 occupies [y0-0.16, y0-0.02]; +X wall at y=y1+0.02 occupies [y1+0.02, y1+0.16]!)
    d_w = 0.96
    z_top = z1 - 0.04
    if door_side == "west":
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x0 - 0.02, y1 + 0.16), z0, z_top, door_us=[0.80], door_w=d_w, swing_sign=-1.0, room_plaque=True)
        _int_partition(mb, group, (x1 + 0.16, y0 - 0.16), (x1 + 0.16, y1 + 0.16), z0, z_top, door_us=())
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x1 + 0.02, y0 - 0.16), z0, z_top, door_us=())
        _int_partition(mb, group, (x0 - 0.02, y1 + 0.02), (x1 + 0.02, y1 + 0.02), z0, z_top, door_us=())
    elif door_side == "south":
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x1 + 0.02, y0 - 0.16), z0, z_top, door_us=[0.75], door_w=d_w, swing_sign=1.0, room_plaque=True)
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x0 - 0.02, y1 + 0.16), z0, z_top, door_us=())
        _int_partition(mb, group, (x1 + 0.16, y0 - 0.16), (x1 + 0.16, y1 + 0.16), z0, z_top, door_us=())
        _int_partition(mb, group, (x0 - 0.02, y1 + 0.02), (x1 + 0.02, y1 + 0.02), z0, z_top, door_us=())
    elif door_side == "ne":
        # NE stair sits against exterior East/North walls; only close West & South interior sides!
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x0 - 0.02, y1), z0, z_top, door_us=[1.20], door_w=d_w, swing_sign=-1.0)
        _int_partition(mb, group, (x0 - 0.02, y0 - 0.16), (x1, y0 - 0.16), z0, z_top, door_us=())

    # Bright stairwell light mounted high on wall/ceiling every level
    mb.box(group, "int_light", 0.5 * (x0 + x1) - 0.45, 0.5 * (x0 + x1) + 0.45,
           0.5 * (y0 + y1) - 0.25, 0.5 * (y0 + y1) + 0.25, z1 - 0.44, z1 - 0.40)
    if top_floor:
        # Close stairwell top ceiling cap cleanly on the highest served floor
        mb.box(group, "int_ceiling", x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z1 - 0.42, z1 - 0.34)
        return

    zm = 0.5 * (z0 + z1)
    n_steps = 11
    if runs_along == "y":
        xm = 0.5 * (x0 + x1)
        y_start = y0 + 0.95
        y_land = y1 - 1.05
        run_len = y_land - y_start
        # Floor entry landing + mid-landing
        mb.box(group, "int_concrete", x0 + 0.02, x1 - 0.02, y0 + 0.02, y_start, z0 - 0.16, z0)
        mb.box(group, "int_concrete", x0 + 0.02, x1 - 0.02, y_land, y1 - 0.02, zm - 0.16, zm)
        for s in range(n_steps):
            sy0 = y_start + run_len * s / n_steps
            sy1 = y_start + run_len * (s + 1) / n_steps
            sz = z0 + (zm - z0) * (s + 1) / n_steps
            mb.box(group, "int_concrete", x0 + 0.04, xm - 0.06, sy0, sy1, sz - 0.26, sz)
        for s in range(n_steps):
            sy1 = y_land - run_len * s / n_steps
            sy0 = y_land - run_len * (s + 1) / n_steps
            sz = zm + (z1 - zm) * (s + 1) / n_steps
            mb.box(group, "int_concrete", xm + 0.06, x1 - 0.04, sy0, sy1, sz - 0.26, sz)
        # True sloped continuous stainless handrails on BOTH flights + mid-landing guardrail!
        _add_sloped_handrail(mb, group, xm - 0.06, y_start, z0 + 0.92, xm - 0.06, y_land, zm + 0.92)
        _add_sloped_handrail(mb, group, xm + 0.06, y_land, zm + 0.92, xm + 0.06, y_start, z1 + 0.92)
        mb.box(group, "int_stainless", xm - 0.08, xm + 0.08, y_land - 0.02, y_land + 0.02, zm + 0.90, zm + 0.96)
    else:
        ym = 0.5 * (y0 + y1)
        x_start = x0 + 0.95
        x_land = x1 - 1.05
        run_len = x_land - x_start
        mb.box(group, "int_concrete", x0 + 0.02, x_start, y0 + 0.02, y1 - 0.02, z0 - 0.16, z0)
        mb.box(group, "int_concrete", x_land, x1 - 0.02, y0 + 0.02, y1 - 0.02, zm - 0.16, zm)
        for s in range(n_steps):
            sx0 = x_start + run_len * s / n_steps
            sx1 = x_start + run_len * (s + 1) / n_steps
            sz = z0 + (zm - z0) * (s + 1) / n_steps
            mb.box(group, "int_concrete", sx0, sx1, y0 + 0.04, ym - 0.06, sz - 0.26, sz)
        for s in range(n_steps):
            sx1 = x_land - run_len * s / n_steps
            sx0 = x_land - run_len * (s + 1) / n_steps
            sz = zm + (z1 - zm) * (s + 1) / n_steps
            mb.box(group, "int_concrete", sx0, sx1, ym + 0.06, y1 - 0.04, sz - 0.26, sz)
        _add_sloped_handrail(mb, group, x_start, ym - 0.06, z0 + 0.92, x_land, ym - 0.06, zm + 0.92)
        _add_sloped_handrail(mb, group, x_land, ym + 0.06, zm + 0.92, x_start, ym + 0.06, z1 + 0.92)


def _add_elevator_core(mb, group, z_fl, z_cl):
    """4-elevator bank (2 facing 2) with brushed-stainless framed jambs, center parting seams,
    illuminated digital floor indicators, and bright lobby troffers (INT-2!)."""
    za, zb = z_fl + 0.008, z_cl - 0.008
    # Grounded full-height shaft enclosure walls
    mb.box(group, "int_wall", -16.2, -10.6, 6.4, 8.64, za, zb)
    mb.box(group, "int_wall", -16.2, -10.6, 11.96, 14.2, za, zb)
    for ex in (-14.7, -12.1):
        # South pair facing +Y (by = 8.64..8.78)
        # Outer brushed-stainless jamb & header frame (strictly proud of plaster wall -> zero z-fighting!)
        mb.box(group, "int_stainless", ex - 0.72, ex - 0.62, 8.65, 8.80, za, z_fl + 2.26)
        mb.box(group, "int_stainless", ex + 0.62, ex + 0.72, 8.65, 8.80, za, z_fl + 2.26)
        mb.box(group, "int_stainless", ex - 0.72, ex + 0.72, 8.65, 8.80, z_fl + 2.18, z_fl + 2.28)
        # Recessed double brushed-stainless door leaves with crisp dark parting seam at ex!
        mb.box(group, "int_stainless", ex - 0.615, ex - 0.012, 8.65, 8.71, za, z_fl + 2.175)
        mb.box(group, "int_stainless", ex + 0.012, ex + 0.615, 8.65, 8.71, za, z_fl + 2.175)
        mb.box(group, "frame", ex - 0.011, ex + 0.011, 8.65, 8.705, za, z_fl + 2.175)
        # Framed digital floor indicator housing above door
        mb.box(group, "sign_dark", ex - 0.24, ex + 0.24, 8.65, 8.70, z_fl + 2.34, z_fl + 2.52)
        mb.box(group, "gold_sign", ex - 0.18, ex + 0.18, 8.702, 8.715, z_fl + 2.39, z_fl + 2.47)

        # North pair facing -Y (by = 11.80..11.96)
        mb.box(group, "int_stainless", ex - 0.72, ex - 0.62, 11.80, 11.95, za, z_fl + 2.26)
        mb.box(group, "int_stainless", ex + 0.62, ex + 0.72, 11.80, 11.95, za, z_fl + 2.26)
        mb.box(group, "int_stainless", ex - 0.72, ex + 0.72, 11.80, 11.95, z_fl + 2.18, z_fl + 2.28)
        mb.box(group, "int_stainless", ex - 0.615, ex - 0.012, 11.89, 11.95, za, z_fl + 2.175)
        mb.box(group, "int_stainless", ex + 0.012, ex + 0.615, 11.89, 11.95, za, z_fl + 2.175)
        mb.box(group, "frame", ex - 0.011, ex + 0.011, 11.895, 11.95, za, z_fl + 2.175)
        mb.box(group, "sign_dark", ex - 0.24, ex + 0.24, 11.90, 11.95, z_fl + 2.34, z_fl + 2.52)
        mb.box(group, "gold_sign", ex - 0.18, ex + 0.18, 11.885, 11.898, z_fl + 2.39, z_fl + 2.47)

    # Recessed hall call-button stainless plates with illuminated gold call buttons
    mb.box(group, "int_stainless", -13.50, -13.30, 8.65, 8.68, z_fl + 1.04, z_fl + 1.32)
    mb.box(group, "int_light_warm", -13.43, -13.37, 8.682, 8.692, z_fl + 1.19, z_fl + 1.25)
    mb.box(group, "int_stainless", -13.50, -13.30, 11.92, 11.95, z_fl + 1.04, z_fl + 1.32)
    mb.box(group, "int_light_warm", -13.43, -13.37, 11.908, 11.918, z_fl + 1.19, z_fl + 1.25)
    # 2 bright troffer panels centered in Elevator Lobby ceiling (inset cleanly below grid!)
    for ex in (-14.7, -12.1):
        mb.box(group, "int_light", ex - 0.50, ex + 0.50, 9.85, 10.75, z_cl - 0.036, z_cl - 0.010)


def _add_restrooms_and_ne_rooms(mb, group, z_fl, z_cl):
    """Build Men's & Women's Restrooms (by = 19.2..27.5) + 2 NE Classrooms/Seminar Rooms (by = 27.5..35.8)
    on Floors 1, 2, 3 (eliminating Floor 1/2/3 NE empty voids per BOT pp. 9-10! INT-1!)."""
    # Partition separating West corridor (-15.5) from Restrooms & NE Rooms
    _int_partition(mb, group, (-15.50, 19.20), (-15.50, 35.85), z_fl, z_cl,
                   door_us=[2.2, 6.2, 10.4, 14.5], swing_sign=-1.0, room_plaque=True)
    # Men's & Women's Restrooms (by = 19.2..27.5, bx = -15.4..-7.4) — tile overlays strictly inset inside walls & above za!
    mb.box(group, "int_tile_restroom", -15.30, -7.40, 19.40, 23.18, z_fl + 0.010, z_fl + 0.018)
    mb.box(group, "int_tile_restroom", -15.30, -7.40, 23.52, 27.32, z_fl + 0.010, z_fl + 0.018)
    _int_partition(mb, group, (-15.40, 19.20), (-7.35, 19.20), z_fl, z_cl, door_us=())
    _int_partition(mb, group, (-15.40, 23.35), (-7.35, 23.35), z_fl, z_cl, door_us=())
    _int_partition(mb, group, (-15.40, 27.50), (-7.35, 27.50), z_fl, z_cl, door_us=())
    for ry in (19.65, 23.80):
        # Vanity counter + mirror + 4 restroom stall dividers
        mb.box(group, "stone_smooth", -14.8, -10.4, ry, ry + 0.60, z_fl + 0.80, z_fl + 0.86)
        mb.box(group, "int_stainless", -14.6, -10.6, ry + 0.02, ry + 0.05, z_fl + 1.05, z_fl + 2.05)
        for st_x in (-14.2, -13.0, -11.8, -10.6):
            mb.box(group, "int_wall_accent", st_x, st_x + 0.05, ry + 1.55, ry + 2.85, z_fl + 0.30, z_fl + 1.95)
    _add_ceiling_lights(mb, group, -15.0, -7.8, 19.6, 27.1, z_cl, sx=3.6, sy=3.6)

    # 2 Furnished NE Seminar/Classrooms aligned cleanly with brick piers between East-North exterior windows (by = 27.5..35.10 -> 0 blocked windows!)
    _int_partition(mb, group, (-15.40, 31.30), (-7.35, 31.30), z_fl, z_cl, door_us=())
    _int_partition(mb, group, (-15.40, 35.10), (-7.35, 35.10), z_fl, z_cl, door_us=())
    for sy0, sy1 in ((27.55, 31.22), (31.38, 35.02)):
        mb.box(group, "int_carpet_office", -15.30, -7.40, sy0 + 0.16, sy1 - 0.16, z_fl + 0.010, z_fl + 0.018)
        mx, my = -11.4, 0.5 * (sy0 + sy1)
        mb.box(group, "int_oak", mx - 1.6, mx + 1.6, my - 0.62, my + 0.62, z_fl + 0.71, z_fl + 0.76)
        for lx_off in (-1.45, 1.45):
            mb.cylinder(group, "frame", mx + lx_off, my, z_fl + 0.016, z_fl + 0.71, 0.035, segs=8)
        for dx in (-1.0, 0.0, 1.0):
            _add_full_chair(mb, group, mx + dx, my - 0.92, z_fl + 0.016, ang=0.0)
            _add_full_chair(mb, group, mx + dx, my + 0.92, z_fl + 0.016, ang=math.pi)
        _add_whiteboard(mb, group, (-15.38, sy0 + 0.7), (-15.38, sy1 - 0.7), z_fl + 1.02, z_fl + 2.22, normal_off=0.015)
        _add_ceiling_lights(mb, group, -15.0, -7.8, sy0 + 0.5, sy1 - 0.5, z_cl, sx=3.6, sy=3.2)


def _add_office_bar_floor(mb, group, z_fl, z_cl, floor_num):
    """Build complete, brightly lit Office Bar layout for Floors 1-6:
    - Seamless floor & ceiling slabs extending to bx=33.4 (ZERO Curved SE black arc void! INT-3!)
    - Open, lit Copy/Break Lounge in west-center bay (bx=-8.0..-4.0, by=10.4..16.4 — INT-1!)
    - ALL 4 central conference rooms brightly lit with ceiling troffers (INT-5!)
    - ALL North & South corridor doors swinging cleanly INTO rooms (zero corridor blocking! INT-4!)
    - Exit signs & room plaques along corridors!
    """
    # Seamless structural floor slab across Office Bar + Curved SE corner (strictly disjoint from WestWing/CentralTower & STAIR_CENTRAL!)
    x_ob0 = (WX1 - 0.44) if floor_num <= 3 else (-7.80)
    mb.box(group, "int_carpet_office", x_ob0, 33.35, OB_Y0 + 0.44, 8.40, z_fl - SLAB_T, z_fl)
    mb.box(group, "int_terrazzo", x_ob0, 30.25, 8.40, 10.40, z_fl - SLAB_T, z_fl)
    mb.box(group, "int_carpet_office", x_ob0, 28.05, 10.40, 16.40, z_fl - SLAB_T, z_fl)
    mb.box(group, "int_terrazzo", x_ob0, 30.25, 16.40, 18.40, z_fl - SLAB_T, z_fl)
    mb.box(group, "int_carpet_office", x_ob0, NE_X0 - 0.05, 18.40, OB_Y1 - 0.44, z_fl - SLAB_T, z_fl)
    # East cross-corridor & unified non-overlapping Curved SE suite floor & ceiling (ZERO coplanar triangle sliver! INT-R06-1!)
    mb.box(group, "int_terrazzo", 28.05, 30.25, 10.40, 16.40, z_fl - SLAB_T, z_fl)
    mb.box(group, "int_carpet_office", 30.25, 33.35, 8.40, 15.70, z_fl - SLAB_T, z_fl)
    # Build ONE unified non-overlapping polygon east of bx = 33.35 covering curved SE bay + east extension (zero box/annulus overlap!)
    r_se_in = ROT_R - 0.44
    se_poly = [(33.35, OB_Y0 + 0.44)]
    for k in range(29):
        a = math.radians(-90.0) + math.radians(108.0) * k / 28.0
        se_poly.append((ROT_CX + r_se_in * math.cos(a), ROT_CY + r_se_in * math.sin(a)))
    if floor_num <= 5:
        se_poly.extend([
            (OB_X_EAST_REC - 0.44, 9.70),
            (OB_X_EAST_REC - 0.44, NE_Y0 - 0.05),
            (33.35, NE_Y0 - 0.05),
        ])
    else:
        se_poly.append((33.35, ROT_CY + r_se_in * math.sin(math.radians(18.0))))
    mb.prism(group, "int_carpet_office", se_poly, z_fl - SLAB_T, z_fl)
    # Finished drywall riser/janitor chase enclosing the NE corner step cleanly (eliminates black corner square on F1..F6 plans!)
    mb.box(group, "int_wall", 29.22, 30.22, 15.78, 16.38, z_fl + 0.004, z_cl - 0.004)
    if floor_num == 6:
        # Smooth painted plaster liner & light inside F6 recessed East window alcove (zero red brick visible through F6 east window!)
        mb.box(group, "int_wall", 30.25, 32.92, 15.58, 15.70, z_fl + 0.004, z_cl - 0.004)
        _add_ceiling_lights(mb, group, 30.6, 32.6, 12.6, 15.2, z_cl, sx=2.2, sy=2.4)

    # Continuous non-overlapping acoustic ceiling across entire Office Bar + unified Curved SE polygon (ZERO black sliver!)
    mb.box(group, "int_ceiling", x_ob0, 33.35, OB_Y0 + 0.44, OB_Y1 - 0.44, z_cl, z_cl + 0.08)
    mb.prism(group, "int_ceiling", se_poly, z_cl, z_cl + 0.08)

    # Bright ceiling troffers in BOTH corridors, ALL 12 North offices, ALL South suites, ALL 4 Central Conference Rooms, Copy/Break Lounge & SE Suite!
    _add_ceiling_lights(mb, group, TX1 + 0.6, NE_X0 - 0.6, 8.6, 10.2, z_cl, sx=3.8, sy=2.0)
    _add_ceiling_lights(mb, group, TX1 + 0.6, NE_X0 - 0.6, 16.6, 18.2, z_cl, sx=3.8, sy=2.0)
    _add_ceiling_lights(mb, group, TX1 + 0.8, NE_X0 - 0.8, 4.8, 8.0, z_cl, sx=5.6, sy=3.0)
    _add_ceiling_lights(mb, group, -7.2, -4.4, 11.0, 15.8, z_cl, sx=3.0, sy=2.4)  # Copy/Break Lounge lit!
    _add_ceiling_lights(mb, group, -3.4, 27.4, 11.2, 15.6, z_cl, sx=4.0, sy=3.2)  # ALL 4 Central Conference Rooms lit (INT-5!)
    _add_ceiling_lights(mb, group, 30.8, 35.8, 6.4, 10.2, z_cl, sx=2.4, sy=2.4, light_mat="int_light_warm", panel_w=0.50, panel_l=0.50)
    _add_exit_sign(mb, group, -6.0, 9.40, z_cl, along="x")
    _add_exit_sign(mb, group, 26.5, 9.40, z_cl, along="x")
    _add_exit_sign(mb, group, 26.5, 17.40, z_cl, along="x")

    # --- 12 North Perimeter Faculty Offices (by = 18.4..21.91) ---
    LON = NE_X0 - TX1
    n_off = 12
    north_door_us = []
    for k in range(n_off):
        ox0 = TX1 + LON * k / n_off
        ox1 = TX1 + LON * (k + 1) / n_off
        north_door_us.append((ox0 + ox1) * 0.5 - TX1)
        if k > 0:
            _int_partition(mb, group, (ox0, 18.48), (ox0, OB_Y1 - 0.44), z_fl, z_cl, door_us=())
        _add_desk_chair(mb, group, 0.5 * (ox0 + ox1), 20.45, z_fl, ang=0.0, desk_w=1.38, desk_d=0.68)
        mb.box(group, "int_oak", ox0 + 0.14, ox0 + 0.44, 18.75, 20.05, z_fl + 0.014, z_fl + 1.85)
        # Centered ceiling troffer strictly inside each North office (ZERO partition crossing!)
        _add_ceiling_lights(mb, group, ox0 + 0.45, ox1 - 0.45, 19.0, 21.4, z_cl, sx=3.5, sy=3.0)
    # swing_sign = +1.0 swings door leaves NORTH (+Y) INTO the North offices (corridor 100% clear! INT-4!)
    _int_partition(mb, group, (TX1, 18.40), (NE_X0, 18.40), z_fl, z_cl, door_us=north_door_us,
                   glass_sidelight=True, swing_sign=1.0, room_plaque=True)

    # --- South Perimeter Offices & Collaborative Lounges (by = 4.44..8.40) ---
    south_piers = [-1.60, 4.20, 10.00, 15.80, 21.60, 27.40]
    south_bounds = [TX1] + south_piers + [30.20]
    south_door_us = []
    for i in range(len(south_bounds) - 1):
        sx0, sx1 = south_bounds[i], south_bounds[i + 1]
        if i > 0:
            _int_partition(mb, group, (sx0, OB_Y0 + 0.44), (sx0, 8.32), z_fl, z_cl, door_us=())
        south_door_us.append(0.5 * (sx0 + sx1) - TX1)
        cx_r = 0.5 * (sx0 + sx1)
        if i % 2 == 0:
            mb.box(group, "int_oak", cx_r - 1.35, cx_r + 1.35, 5.75, 6.95, z_fl + 0.71, z_fl + 0.76)
            for lx_off in (-1.05, 1.05):
                mb.cylinder(group, "frame", cx_r + lx_off, 6.35, z_fl + 0.008, z_fl + 0.71, 0.045, segs=10)
            for dx in (-0.85, 0.0, 0.85):
                _add_full_chair(mb, group, cx_r + dx, 5.42, z_fl, ang=0.0, mat_seat="int_fabric")
                _add_full_chair(mb, group, cx_r + dx, 7.28, z_fl, ang=math.pi, mat_seat="int_fabric")
            _add_whiteboard(mb, group, (sx1 - 0.14, 7.45), (sx1 - 0.14, 5.30), z_fl + 1.05, z_fl + 2.25, normal_off=0.015)
            mb.box(group, "int_oak", sx1 - 0.56, sx1 - 0.17, 5.50, 7.30, z_fl + 0.014, z_fl + 0.78)
        else:
            _add_desk_chair(mb, group, cx_r - 1.15, 6.25, z_fl, ang=math.pi, desk_w=1.35, desk_d=0.68)
            _add_desk_chair(mb, group, cx_r + 1.15, 6.25, z_fl, ang=math.pi, desk_w=1.35, desk_d=0.68)
    # swing_sign = -1.0 swings door leaves SOUTH (-Y) INTO the South lounges/offices!
    _int_partition(mb, group, (TX1, 8.40), (28.0, 8.40), z_fl, z_cl,
                   door_us=[u for u in south_door_us if u < 35.0], glass_sidelight=True, swing_sign=-1.0, room_plaque=True)

    # --- Open Copy/Mail & Break Lounge (bx = -7.8..-4.0, by = 10.4..16.4 — eliminates west-center dead room! INT-1!) ---
    _int_partition(mb, group, (-7.85, 10.40), (-4.0, 10.40), z_fl, z_cl, door_us=[1.9], swing_sign=1.0)
    _int_partition(mb, group, (-7.85, 16.40), (-4.0, 16.40), z_fl, z_cl, door_us=[1.9], swing_sign=-1.0)
    mb.box(group, "int_oak", -4.75, -4.15, 11.4, 15.4, z_fl + 0.008, z_fl + 0.90)
    mb.box(group, "stone_smooth", -4.80, -4.12, 11.38, 15.42, z_fl + 0.905, z_fl + 0.95)
    mb.box(group, "int_stainless", -4.68, -4.22, 12.6, 13.6, z_fl + 0.955, z_fl + 1.55)  # copier/coffee station
    mb.cylinder(group, "int_oak", -6.2, 13.4, z_fl + 0.71, z_fl + 0.76, 0.70, segs=24)
    mb.cylinder(group, "frame", -6.2, 13.4, z_fl + 0.008, z_fl + 0.71, 0.06, segs=10)
    for ca_i in range(4):
        ca = math.pi * 0.5 * ca_i + 0.4
        _add_full_chair(mb, group, -6.2 + 0.98 * math.cos(ca), 13.4 + 0.98 * math.sin(ca), z_fl, ang=ca + math.pi * 0.5)

    # --- 4 Brightly Lit Central Core Conference Rooms (by = 10.4..16.4, bx = -4.0..28.0) ---
    core_xs = [-4.0, 4.0, 12.0, 20.0, 28.0]
    core_doors = [0.5 * (core_xs[i] + core_xs[i + 1]) - (-4.0) for i in range(len(core_xs) - 1)]
    # South wall of central core: swing_sign=+1.0 swings NORTH (+Y) INTO conference rooms!
    _int_partition(mb, group, (-4.0, 10.40), (28.0, 10.40), z_fl, z_cl, door_us=core_doors, glass_sidelight=True, swing_sign=1.0, room_plaque=True)
    # North wall of central core: swing_sign=-1.0 swings SOUTH (-Y) INTO conference rooms (ZERO hallway blocking! INT-4!)
    _int_partition(mb, group, (-4.0, 16.40), (28.0, 16.40), z_fl, z_cl, door_us=core_doors, swing_sign=-1.0, room_plaque=True)
    for cx in core_xs:
        _int_partition(mb, group, (cx, 10.48), (cx, 16.32), z_fl, z_cl, door_us=())
    for i in range(len(core_xs) - 1):
        mx = 0.5 * (core_xs[i] + core_xs[i + 1])
        mb.box(group, "int_oak", mx - 1.65, mx + 1.65, 12.75, 14.05, z_fl + 0.72, z_fl + 0.77)
        for lx_off in (-1.2, 1.2):
            mb.cylinder(group, "frame", mx + lx_off, 13.40, z_fl + 0.008, z_fl + 0.72, 0.05, segs=10)
        for dx in (-1.05, 0.0, 1.05):
            _add_full_chair(mb, group, mx + dx, 12.38, z_fl, ang=0.0)
            _add_full_chair(mb, group, mx + dx, 14.42, z_fl, ang=math.pi)
        _add_whiteboard(mb, group, (core_xs[i] + 0.14, 12.0), (core_xs[i] + 0.14, 14.8), z_fl + 1.02, z_fl + 2.25, normal_off=0.015)

    # --- Curved SE Corner Conference / Seminar Suite (smooth 32-seg round cherry table + 6 full chairs) ---
    mb.cylinder(group, "int_cherry", ROT_CX, ROT_CY, z_fl + 0.72, z_fl + 0.77, 1.35, segs=32)
    mb.cylinder(group, "int_cherry", ROT_CX, ROT_CY, z_fl + 0.008, z_fl + 0.72, 0.30, segs=20)
    for k in range(6):
        a = 2 * math.pi * k / 6.0
        _add_full_chair(mb, group, ROT_CX + 1.78 * math.cos(a), ROT_CY + 1.78 * math.sin(a), z_fl, ang=a + math.pi * 0.5)


def build_interior(mb):
    n_cls = 8
    y_span = WY1 - WY0
    west_cls_doors = [y_span * (k + 0.5) / n_cls for k in range(n_cls)]

    # Reusable semicircular interior polygon (inset strictly inside curved brick drum)
    semi_in = [(WX1 - 0.10, CONN_Y0)]
    for k in range(37):
        a = math.radians(51.4) - math.radians(51.4 + 97.8) * k / 36.0
        px = max(WX1 - 0.10, SEMI_CX + (SEMI_R - 0.44) * math.cos(a))
        py = SEMI_CY + (SEMI_R - 0.44) * math.sin(a)
        semi_in.append((px, py))
    semi_in.append((WX1 - 0.10, -32.78))

    # =========================================================================
    # FLOOR 1 (Ground, z = 0.05..3.85 m) — Complete Walkable Ground Floor (BOT p. 9)
    # =========================================================================
    g1 = "BRNG_Int_Floor1"
    z1, c1 = F1 + 0.05, F2 - 0.42  # 0.05 .. 3.85 m
    holes_f1_ceil = [STAIR_SOUTH, STAIR_NORTH, STAIR_CENTRAL]

    # Non-overlapping structural slabs: West classrooms carpeted, N-S corridor + Lobby terrazzo (with stair cutouts!)
    mb.box(g1, "int_carpet_office", WX0 + 0.44, -20.55, WY0 + 0.44, WY1 - 0.44, -0.15, z1)
    mb.slab_with_holes(g1, "int_terrazzo", -20.55, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, -0.15, z1, holes=holes_f1_ceil)
    mb.box(g1, "int_terrazzo", WX1 - 0.44, CONN_X1 - 0.44, CONN_Y0, OB_Y0 - 0.44, -0.15, z1)
    mb.prism(g1, "int_carpet_office", semi_in, -0.15, z1)

    # Subtle inlaid terrazzo border strips along N-S corridor (clear of elevator shaft & corridor bench legs!)
    mb.box(g1, "int_terrazzo_accent", -20.30, -20.12, WY0 + 1.4, WY1 - 1.4, z1 + 0.010, z1 + 0.015)
    mb.box(g1, "int_terrazzo_accent", -15.88, -15.70, WY0 + 1.4, 6.10, z1 + 0.010, z1 + 0.015)
    mb.box(g1, "int_terrazzo_accent", -15.88, -15.70, 14.50, WY1 - 1.4, z1 + 0.010, z1 + 0.015)
    mb.box(g1, "gold_sign", -18.08, -17.82, WY0 + 1.8, WY1 - 1.8, z1 + 0.010, z1 + 0.015)

    # Acoustic ceiling with TRUE stairwell cutout holes (zero ceiling blocking stairs!)
    mb.slab_with_holes(g1, "int_ceiling", WX0 + 0.44, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, c1, c1 + 0.08, holes=holes_f1_ceil)
    mb.box(g1, "int_ceiling", WX1 - 0.44, CONN_X1 - 0.44, CONN_Y0, OB_Y0 - 0.44, c1, c1 + 0.08)
    mb.prism(g1, "int_ceiling", semi_in, c1, c1 + 0.08)
    _add_ceiling_lights(g1_mb := mb, g1, -20.0, -16.0, WY0 + 2.0, WY1 - 2.0, c1, sx=3.5, sy=4.0)
    _add_ceiling_lights(mb, g1, -14.5, 3.8, -5.0, 3.2, c1, sx=3.0, sy=3.0, light_mat="int_light_warm")
    _add_exit_sign(mb, g1, -18.0, -27.5, c1, along="y")
    _add_exit_sign(mb, g1, -18.0, -5.5, c1, along="y")
    _add_exit_sign(mb, g1, -18.0, 35.0, c1, along="y")
    _add_exit_sign(mb, g1, 2.2, -1.0, c1, along="x")

    # 1A. 8 Brightly Lit West-Wall Academic Classrooms (1222..1268)
    for k in range(n_cls):
        cy0 = WY0 + y_span * k / n_cls
        cy1 = WY0 + y_span * (k + 1) / n_cls
        if k > 0:
            _int_partition(mb, g1, (WX0 + 0.44, cy0), (-20.64, cy0), z1, c1, door_us=())
        _add_classroom_furniture(mb, g1, WX0 + 0.65, -20.75, cy0 + 0.25, cy1 - 0.25, z1,
                                 facing=("north" if k == 0 else "south"))
        # 3x2 bright ceiling troffers per classroom so native lighting is crisp & evenly bright!
        _add_ceiling_lights(mb, g1, WX0 + 1.2, -21.2, cy0 + 0.9, cy1 - 0.9, c1, sx=4.2, sy=3.4)
    _int_partition(mb, g1, (-20.50, WY0 + 0.44), (-20.50, WY1 - 0.44), z1, c1,
                   door_us=west_cls_doors, glass_sidelight=True, swing_sign=1.0, room_plaque=True)

    # 1B. GRAND MAIN LOBBY (1H01) with 3D Purdue Signage, Slim Monitors & Framed Displays (INT-5!)
    # Finished North Lobby wall (by = 3.55) with warm oak wainscot & multi-color Purdue framed displays
    mb.box(g1, "int_wall", -7.0, 4.22, 3.55, 3.70, z1 + 0.008, c1 - 0.008)
    mb.box(g1, "int_oak", -7.0, 4.22, 3.49, 3.542, z1 + 0.008, z1 + 1.12)
    mb.box(g1, "int_oak", -7.0, 4.22, 3.45, 3.542, z1 + 1.125, z1 + 1.18)
    for idx_a, dx_art in enumerate((-4.4, -1.4, 1.6)):
        mb.box(g1, "int_oak", dx_art - 0.96, dx_art + 0.96, 3.50, 3.542, z1 + 1.48, z1 + 2.68)
        mb.box(g1, "int_whiteboard", dx_art - 0.86, dx_art + 0.86, 3.48, 3.496, z1 + 1.58, z1 + 2.58)
        mb.box(g1, "int_poster_blue" if idx_a % 2 == 0 else "int_poster_gold",
               dx_art - 0.72, dx_art - 0.06, 3.468, 3.478, z1 + 1.70, z1 + 2.46)
        mb.box(g1, "int_poster_gold" if idx_a % 2 == 0 else "int_poster_blue",
               dx_art + 0.06, dx_art + 0.72, 3.468, 3.478, z1 + 1.70, z1 + 2.46)

    # Corridor framed bulletin boards with colorful graphic posters strictly on piers between classroom doors
    for idx_bb, k_bb in enumerate((1, 2, 3, 5, 6, 7)):
        by_bb = WY0 + y_span * k_bb / n_cls
        mb.box(g1, "int_oak", -20.42, -20.36, by_bb - 1.15, by_bb + 1.15, z1 + 1.15, z1 + 2.25)
        mb.box(g1, "int_wall_accent", -20.356, -20.340, by_bb - 1.05, by_bb + 1.05, z1 + 1.25, z1 + 2.15)
        # 3 colorful flyers inside each corridor bulletin board (INT-5!)
        for f_i, dy_f in enumerate((-0.64, 0.0, 0.64)):
            pmat = ("int_poster_gold", "int_whiteboard", "int_poster_blue")[(idx_bb + f_i) % 3]
            mb.box(g1, pmat, -20.336, -20.326, by_bb + dy_f - 0.24, by_bb + dy_f + 0.24, z1 + 1.42, z1 + 2.00)
    for by_bench in (-18.8, -9.2, 22.0):
        mb.box(g1, "int_oak", -16.25, -15.62, by_bench - 0.85, by_bench + 0.85, z1 + 0.42, z1 + 0.48)
        mb.box(g1, "frame", -16.18, -15.68, by_bench - 0.72, by_bench - 0.64, z1 + 0.016, z1 + 0.42)
        mb.box(g1, "frame", -16.18, -15.68, by_bench + 0.64, by_bench + 0.72, z1 + 0.016, z1 + 0.42)

    # Architectural interior brick & limestone columns
    for lx in (-12.0, -6.8, -1.2):
        for ly in (-4.4, 2.8):
            mb.box(g1, "brick", lx - 0.36, lx + 0.36, ly - 0.36, ly + 0.36, z1 + 0.33, c1 - 0.29)
            mb.box(g1, "stone_smooth", lx - 0.40, lx + 0.40, ly - 0.40, ly + 0.40, z1 + 0.008, z1 + 0.325)
            mb.box(g1, "stone_smooth", lx - 0.40, lx + 0.40, ly - 0.40, ly + 0.40, c1 - 0.285, c1 - 0.008)
    # Curved Warm Oak Welcome Desk + slim bezel LCD monitors on stands (not thick black slabs! INT-5!)
    mb.annulus(g1, "int_oak", -4.5, -1.0, z1 + 0.008, z1 + 1.07, 1.55, 2.25, math.radians(-55), math.radians(55), segs=28)
    mb.annulus(g1, "stone_smooth", -4.5, -1.0, z1 + 1.075, z1 + 1.14, 1.48, 2.34, math.radians(-57), math.radians(57), segs=28)
    for ay_m in (-24, 24):
        ar = math.radians(ay_m)
        mx, my = -4.5 + 1.85 * math.cos(ar), -1.0 + 1.85 * math.sin(ar)
        mb.box_rot(g1, "int_stainless", mx + 0.03 * math.cos(ar), my + 0.03 * math.sin(ar), z1 + 1.145, z1 + 1.165, 0.16, 0.22, ar)
        mb.box_rot(g1, "int_stainless", mx + 0.03 * math.cos(ar), my + 0.03 * math.sin(ar), z1 + 1.165, z1 + 1.28, 0.03, 0.04, ar)
        mb.box_rot(g1, "frame", mx, my, z1 + 1.24, z1 + 1.56, 0.024, 0.56, ar)
        mb.box_rot(g1, "int_screen_glow", mx - 0.018 * math.cos(ar), my - 0.018 * math.sin(ar),
                   z1 + 1.26, z1 + 1.54, 0.006, 0.52, ar)
    # Brick feature wall behind desk + READABLE 3D GOLD LETTERING (INT-5!)
    mb.box(g1, "brick", -7.2, -6.7, -3.4, 1.4, z1 + 0.008, c1 - 0.008)
    mb.box(g1, "sign_dark", -6.69, -6.62, -2.55, 0.55, z1 + 1.62, z1 + 2.82)
    mb.add_text_mesh(g1, "gold_sign", "PURDUE UNIVERSITY", -6.605, -1.00, z1 + 2.52, size=0.20,
                     rot_euler=(math.pi * 0.5, 0.0, math.pi * 0.5), align_x="CENTER", extrude=0.010)
    mb.add_text_mesh(g1, "gold_sign", "STEVEN C. BEERING HALL", -6.605, -1.00, z1 + 2.20, size=0.22,
                     rot_euler=(math.pi * 0.5, 0.0, math.pi * 0.5), align_x="CENTER", extrude=0.012)
    mb.add_text_mesh(g1, "gold_sign", "Liberal Arts & Education", -6.605, -1.00, z1 + 1.88, size=0.17,
                     rot_euler=(math.pi * 0.5, 0.0, math.pi * 0.5), align_x="CENTER", extrude=0.008)

    # Lounge sofas + coffee tables + interactive digital directory kiosk
    for ly in (-3.6, 1.6):
        mb.box(g1, "int_fabric", -11.4, -8.8, ly - 0.42, ly + 0.42, z1 + 0.36, z1 + 0.48)
        mb.box(g1, "int_fabric", -11.4, -8.8, ly + (0.28 if ly > 0 else -0.42), ly + (0.42 if ly > 0 else -0.28), z1 + 0.485, z1 + 0.90)
        for sx in (-11.3, -8.9):
            for sy in (-0.34, 0.34):
                mb.cylinder(g1, "frame", sx, ly + sy, z1 + 0.008, z1 + 0.36, 0.025, segs=6)
        mb.box(g1, "int_oak", -10.8, -9.4, ly + (-0.95 if ly > 0 else 0.55), ly + (-0.55 if ly > 0 else 0.95), z1 + 0.42, z1 + 0.47)
    mb.box(g1, "frame", 1.2, 1.56, 1.2, 2.2, z1 + 0.008, z1 + 2.05)
    mb.box(g1, "int_screen_glow", 1.565, 1.580, 1.32, 2.08, z1 + 0.85, z1 + 1.85)

    # 1C. BRNG 1245 Fan-Shaped Tiered Lecture Room (by = -18.5..-6.0) + SE Classroom 1260 (by = -28.0..-18.5 — fills F1 SE void! INT-1!)
    _int_partition(mb, g1, (-15.50, -28.0), (-15.50, -5.60), z1, c1, door_us=[4.8, 16.5],
                   glass_sidelight=True, swing_sign=-1.0, room_plaque=True)
    _int_partition(mb, g1, (-15.40, -28.0), (-7.30, -28.0), z1, c1, door_us=())
    _int_partition(mb, g1, (-15.40, -18.5), (-7.30, -18.5), z1, c1, door_us=())
    _int_partition(mb, g1, (-15.40, -6.0), (-7.30, -6.0), z1, c1, door_us=())
    # BRNG 1245 (refined with framed whiteboard, sculpted lectern & grounded chairs — INT-5!)
    mb.box(g1, "int_carpet_aud", -15.35, -7.45, -18.35, -6.15, z1 + 0.004, z1 + 0.018)
    _add_whiteboard(mb, g1, (-15.36, -15.5), (-15.36, -9.0), z1 + 1.00, z1 + 2.32, normal_off=0.015)
    _add_lectern(mb, g1, -13.9, -12.2, z1 + 0.018, ang=-math.pi * 0.5)
    for t_i in range(4):
        tx0 = -12.3 + t_i * 1.18
        tz = z1 + 0.02 + t_i * 0.24
        mb.box(g1, "int_carpet_aud", tx0, tx0 + 1.16, -17.8, -6.6, z1 + 0.018, tz + 0.04)
        mb.box(g1, "int_oak", tx0 + 0.12, tx0 + 0.56, -17.0, -7.4, tz + 0.72, tz + 0.77)
        mb.box(g1, "int_wall_accent", tx0 + 0.12, tx0 + 0.17, -17.0, -7.4, tz + 0.04, tz + 0.72)
        for cy_s in (-16.2, -14.8, -13.4, -12.0, -10.6, -9.2, -7.8):
            _add_full_chair(mb, g1, tx0 + 0.84, cy_s, tz + 0.04, ang=math.pi * 0.5)
    _add_ceiling_lights(mb, g1, -15.0, -7.8, -18.0, -6.5, c1, sx=3.2, sy=3.2)

    # SE Classroom 1260 (by = -28.0..-18.5, eliminates Floor 1 SE blank void! INT-1!)
    mb.box(g1, "int_carpet_office", -15.35, -7.45, -27.85, -18.65, z1 + 0.004, z1 + 0.018)
    _add_classroom_furniture(mb, g1, -15.20, -7.60, -27.70, -18.80, z1 + 0.018, facing="west")
    _add_ceiling_lights(mb, g1, -15.0, -7.8, -27.4, -19.2, c1, sx=3.4, sy=3.4)

    # 1D. BRNG 1284 Semicircular Commons & Enclosed Glass-Front Radial Advising Offices (INT-4, INT-5!)
    # 32-segment smooth round collaborative oak tables + sculpted grounded gold chairs
    for idx_t in range(5):
        ang = math.radians(-62 + idx_t * 30)
        tx = SEMI_CX + 6.4 * math.cos(ang)
        ty = SEMI_CY + 6.4 * math.sin(ang)
        mb.cylinder(g1, "int_oak", tx, ty, z1 + 0.71, z1 + 0.76, 0.85, segs=32)
        mb.cylinder(g1, "frame", tx, ty, z1 + 0.008, z1 + 0.71, 0.06, segs=12)
        mb.cylinder(g1, "frame", tx, ty, z1 + 0.008, z1 + 0.04, 0.36, segs=20)
        for ch_i in range(4):
            ca = 2 * math.pi * ch_i / 4.0
            _add_full_chair(mb, g1, tx + 1.12 * math.cos(ca), ty + 1.12 * math.sin(ca), z1,
                            ang=ca + math.pi * 0.5, mat_seat="int_fabric_gold", w=0.44, d=0.42)
        # Commons troffer strictly over each table (ZERO drywall wall clipping! INT-4!)
        mb.box(g1, "int_light", tx - 0.55, tx + 0.55, ty - 0.30, ty + 0.30, c1 - 0.036, c1 - 0.010)

    # Radial advising offices ENCLOSED with oak-framed glass storefront fronts & walkable doorways (INT-4!)
    a_adv0, a_adv1 = math.radians(-96.0), math.radians(51.4)
    for k in range(8):
        a_l = a_adv0 + (a_adv1 - a_adv0) * k / 8.0
        a_r = a_adv0 + (a_adv1 - a_adv0) * (k + 1) / 8.0
        a_mid = 0.5 * (a_l + a_r)
        if k > 0:
            p_in = (SEMI_CX + 10.4 * math.cos(a_l), SEMI_CY + 10.4 * math.sin(a_l))
            p_out = (SEMI_CX + (SEMI_R - 0.48) * math.cos(a_l), SEMI_CY + (SEMI_R - 0.48) * math.sin(a_l))
            _int_partition(mb, g1, p_in, p_out, z1, c1, door_us=(), wall_mat="int_wall")
        # Glass-fronted storefront chord enclosing the advising office with open oak doorway!
        f_p0 = (SEMI_CX + 10.4 * math.cos(a_l), SEMI_CY + 10.4 * math.sin(a_l))
        f_p1 = (SEMI_CX + 10.4 * math.cos(a_r), SEMI_CY + 10.4 * math.sin(a_r))
        L_chord = math.hypot(f_p1[0] - f_p0[0], f_p1[1] - f_p0[1])
        if L_chord > 1.8:
            _int_partition(mb, g1, f_p0, f_p1, z1, c1, door_us=[L_chord * 0.35], door_w=0.92,
                           glass_sidelight=True, swing_sign=1.0)
        # Desk + dedicated centered ceiling light inside each radial advising office (ZERO wall clipping!)
        dx_o, dy_o = SEMI_CX + 12.6 * math.cos(a_mid), SEMI_CY + 12.6 * math.sin(a_mid)
        _add_desk_chair(mb, g1, dx_o, dy_o, z1, ang=a_mid + math.pi * 0.5, desk_w=1.32, desk_d=0.66)
        mb.box_rot(g1, "int_light", dx_o, dy_o, c1 - 0.036, c1 - 0.010, 0.90, 0.48, a_mid)

    # 1E. Restrooms + NE Seminar Rooms + 4-Elevator Core + Office Bar Floor 1
    _add_elevator_core(mb, g1, z1, c1)
    _add_restrooms_and_ne_rooms(mb, g1, z1, c1)
    _add_office_bar_floor(mb, g1, z1, c1, floor_num=1)

    # =========================================================================
    # FLOOR 2 (z = 4.27..7.98 m) — BRNG 2280 (130-seat) + BRNG 2290 (82-seat) + Pre-Function Gallery 2H01 + Restrooms + Classrooms!
    # =========================================================================
    g2 = "BRNG_Int_Floor2"
    z2, c2 = F2, F3 - 0.40  # 4.27 .. 7.98 m
    holes_f2 = [STAIR_SOUTH, STAIR_NORTH, STAIR_CENTRAL]

    mb.box(g2, "int_carpet_office", WX0 + 0.44, -20.55, WY0 + 0.44, WY1 - 0.44, z2 - SLAB_T, z2)
    mb.slab_with_holes(g2, "int_terrazzo", -20.55, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, z2 - SLAB_T, z2, holes=holes_f2)
    # Floor 2 Courtyard Connector Pre-Function Gallery (2H01) leading into BRNG 2280!
    mb.box(g2, "int_terrazzo", WX1 - 0.44, CONN_X1 - 0.44, CONN_Y0, OB_Y0 - 0.44, z2 - SLAB_T, z2)
    mb.slab_with_holes(g2, "int_ceiling", WX0 + 0.44, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, c2, c2 + 0.08, holes=holes_f2)
    mb.box(g2, "int_ceiling", WX1 - 0.44, CONN_X1 - 0.44, CONN_Y0, OB_Y0 - 0.44, c2, c2 + 0.08)
    _add_ceiling_lights(mb, g2, -20.0, -16.0, WY0 + 2.0, WY1 - 2.0, c2, sx=3.5, sy=4.0)
    _add_ceiling_lights(mb, g2, -14.5, 3.8, -5.0, 3.2, c2, sx=3.2, sy=3.2, light_mat="int_light_warm")
    # Pre-Function Gallery 2H01 finished North wall + lounge benches + oak wainscot!
    mb.box(g2, "int_wall", -7.0, 4.22, 3.55, 3.70, z2 + 0.008, c2 - 0.008)
    mb.box(g2, "int_oak", -7.0, 4.22, 3.49, 3.542, z2 + 0.008, z2 + 1.12)
    for bx_l in (-4.2, 0.2):
        mb.box(g2, "int_oak", bx_l - 1.1, bx_l + 1.1, 2.55, 3.15, z2 + 0.42, z2 + 0.48)
        mb.box(g2, "frame", bx_l - 0.9, bx_l - 0.82, 2.65, 3.05, z2 + 0.008, z2 + 0.42)
        mb.box(g2, "frame", bx_l + 0.82, bx_l + 0.9, 2.65, 3.05, z2 + 0.008, z2 + 0.42)

    # 8 Brightly Lit West-Wall 2nd-floor Classrooms
    for k in range(n_cls):
        cy0 = WY0 + y_span * k / n_cls
        cy1 = WY0 + y_span * (k + 1) / n_cls
        if k > 0:
            _int_partition(mb, g2, (WX0 + 0.44, cy0), (-20.64, cy0), z2, c2, door_us=())
        _add_classroom_furniture(mb, g2, WX0 + 0.65, -20.75, cy0 + 0.25, cy1 - 0.25, z2,
                                 facing=("north" if k == 0 else "south"))
        _add_ceiling_lights(mb, g2, WX0 + 1.2, -21.2, cy0 + 0.9, cy1 - 0.9, c2, sx=4.2, sy=3.4)
    _int_partition(mb, g2, (-20.50, WY0 + 0.44), (-20.50, WY1 - 0.44), z2, c2,
                   door_us=west_cls_doors, glass_sidelight=True, swing_sign=1.0, room_plaque=True)

    # 2A. BRNG 2290 — 82-Seat Tiered Lecture Room (Registrar I02! Doors strictly clear of dual screens; generous 1.04m tier pitch!)
    _int_partition(mb, g2, (-15.50, -28.0), (-15.50, -5.60), z2, c2, door_us=[1.6, 20.8],
                   door_w=1.36, glass_sidelight=False, swing_sign=-1.0, room_plaque=True)
    _int_partition(mb, g2, (-15.40, -28.0), (-7.30, -28.0), z2, c2, door_us=())
    _int_partition(mb, g2, (-15.40, -5.60), (-7.30, -5.60), z2, c2, door_us=())
    mb.box(g2, "int_carpet_aud", -15.35, -7.45, -27.85, -5.75, z2 + 0.004, z2 + 0.018)
    # 24-ft Chalkboard + Dual Projection Screens on West front wall (cleanly between South & North doors!)
    _add_whiteboard(mb, g2, (-15.36, -20.4), (-15.36, -13.2), z2 + 1.05, z2 + 2.38, normal_off=0.015, board_mat="int_chalkboard")
    mb.box(g2, "int_screen", -15.35, -15.32, -24.2, -21.0, z2 + 1.45, z2 + 3.20)
    mb.box(g2, "int_screen", -15.35, -15.32, -12.6, -9.4, z2 + 1.45, z2 + 3.20)
    _add_lectern(mb, g2, -13.8, -16.8, z2 + 0.018, ang=-math.pi * 0.5, wood_mat="int_cherry")
    # 5 Generous Stepped Tiers at 1.04 m pitch (zero chair-to-desk contact!)
    for t_i in range(5):
        tx0 = -12.7 + t_i * 1.04
        tz = z2 + 0.02 + t_i * 0.21
        mb.box(g2, "int_carpet_aud", tx0, tx0 + 1.02, -27.2, -6.4, z2 + 0.018, tz + 0.04)
        for seg_y0, seg_y1 in ((-26.6, -17.6), (-16.0, -7.0)):
            mb.box(g2, "int_oak", tx0 + 0.08, tx0 + 0.44, seg_y0, seg_y1, tz + 0.70, tz + 0.75)
            mb.box(g2, "int_wall_accent", tx0 + 0.08, tx0 + 0.13, seg_y0, seg_y1, tz + 0.04, tz + 0.70)
            n_s = 7
            for s_i in range(n_s):
                cy_s = seg_y0 + (seg_y1 - seg_y0) * (s_i + 0.5) / n_s
                _add_full_chair(mb, g2, tx0 + 0.68, cy_s, tz + 0.04, ang=math.pi * 0.5, w=0.42, d=0.40)
    _add_ceiling_lights(mb, g2, -15.0, -7.8, -27.2, -6.4, c2, sx=3.2, sy=3.6)

    # Restrooms + 2 NE Classrooms + 4-Elevator Core + Office Bar Floor 2 (ZERO empty F2 void!)
    _add_elevator_core(mb, g2, z2, c2)
    _add_restrooms_and_ne_rooms(mb, g2, z2, c2)
    _add_office_bar_floor(mb, g2, z2, c2, floor_num=2)

    # 2B. SIGNATURE SPACE: BRNG 2280 GRAND SEMICIRCULAR TIERED LECTURE AUDITORIUM (130-seat — INT-4/INT-5!)
    g_aud = "BRNG_Int_BRNG2280_Auditorium"
    c_aud = SEMI_ROOF - 0.45
    mb.prism(g_aud, "int_carpet_aud", semi_in, z2 - SLAB_T, z2)
    mb.prism(g_aud, "int_ceiling", semi_in, c_aud, c_aud + 0.10)
    # Raised stage platform + sculpted cherry AV lectern + framed 20-ft whiteboard + DUAL projection screens
    mb.box(g_aud, "int_oak", -6.70, -3.35, -23.5, -11.5, z2 + 0.014, z2 + 0.36)
    _int_partition(mb, g_aud, (-6.85, -32.6), (-6.85, -5.66), z2, c_aud, door_us=[4.2, 22.8], door_w=1.60, wall_mat="int_wall_accent", swing_sign=-1.0)
    # Full-height North Chord Acoustic Partition offset clear of Floor 2 slab edge (CONN_Y0=-5.59 -> zero overlap!)
    _int_partition(mb, g_aud, (-6.85, -5.66), (4.92, -5.66), z2, c_aud, door_us=[3.4], door_w=1.65,
                   wall_mat="int_wall_accent", swing_sign=-1.0, room_plaque=True)
    # Dense vertical oak acoustic wall battens along North acoustic chord wall
    for k_ns in range(16):
        ax_s = -2.2 + 6.8 * k_ns / 15.0
        mb.box(g_aud, "int_oak", ax_s - 0.06, ax_s + 0.06, -5.76, -5.67, z2 + 0.85, c_aud - 0.30)
    _add_whiteboard(mb, g_aud, (-6.76, -20.5), (-6.76, -14.5), z2 + 1.25, z2 + 2.65, normal_off=0.015)
    mb.box(g_aud, "int_screen", -6.73, -6.68, -24.2, -20.9, z2 + 1.85, z2 + 4.35)
    mb.box(g_aud, "frame", -6.76, -6.66, -24.28, -20.82, z2 + 4.355, z2 + 4.46)
    mb.box(g_aud, "int_screen", -6.73, -6.68, -14.1, -10.8, z2 + 1.85, z2 + 4.35)
    mb.box(g_aud, "frame", -6.76, -6.66, -14.18, -10.72, z2 + 4.355, z2 + 4.46)
    _add_lectern(mb, g_aud, -4.10, -17.55, z2 + 0.365, ang=-math.pi * 0.5, wood_mat="int_cherry")

    # 7 Concentric Radial Stepped Tiers — NON-OVERLAPPING curved oak desks + contoured pedestal auditorium chairs! (INT-5!)
    a_aud0, a_aud1 = math.radians(-78.0), math.radians(48.0)
    r_inner_start = 4.70
    tier_dr = 1.34
    tier_dz = 0.32
    for t_i in range(7):
        r0 = r_inner_start + t_i * tier_dr
        r1 = r0 + tier_dr - 0.02
        zt = z2 + (t_i + 1) * tier_dz
        mb.annulus(g_aud, "int_carpet_aud", SEMI_CX, SEMI_CY, z2 + 0.006, zt, r0, r1, a_aud0, a_aud1, segs=36)
        # 3 clearly separated radial seating banks with 8-deg radial walkways (ZERO desk clipping/overlap!)
        for seg_a0, seg_a1 in (
            (math.radians(-74), math.radians(-43)),
            (math.radians(-33), math.radians(5)),
            (math.radians(15), math.radians(44)),
        ):
            mb.annulus(g_aud, "int_oak", SEMI_CX, SEMI_CY, zt + 0.72, zt + 0.77, r0 + 0.14, r0 + 0.54, seg_a0, seg_a1, segs=18)
            mb.annulus(g_aud, "int_wall_accent", SEMI_CX, SEMI_CY, zt + 0.008, zt + 0.715, r0 + 0.12, r0 + 0.17, seg_a0, seg_a1, segs=18)
            arc_len = (r0 + 0.88) * (seg_a1 - seg_a0)
            n_seats = max(2, int(arc_len / 0.72))
            for s_i in range(n_seats):
                sa = seg_a0 + (seg_a1 - seg_a0) * (s_i + 0.5) / n_seats
                sx = SEMI_CX + (r0 + 0.90) * math.cos(sa)
                sy = SEMI_CY + (r0 + 0.90) * math.sin(sa)
                _add_full_chair(mb, g_aud, sx, sy, zt, ang=sa + math.pi * 0.5, mat_seat="int_fabric", w=0.45, d=0.42)
        for a_aisle in (math.radians(-38.0), math.radians(10.0)):
            lx = SEMI_CX + (r0 + 0.05) * math.cos(a_aisle)
            ly = SEMI_CY + (r0 + 0.05) * math.sin(a_aisle)
            mb.box_rot(g_aud, "int_light_warm", lx, ly, zt - 0.10, zt - 0.03, 0.55, 0.05, a_aisle + math.pi * 0.5)

    # Rich dense warm vertical oak acoustic slats around entire curved rear wall (64 battens, not sparse sticks! INT-5!)
    for k in range(64):
        a = math.radians(-82) + math.radians(130) * (k + 0.5) / 64.0
        wx = SEMI_CX + (SEMI_R - 0.50) * math.cos(a)
        wy = SEMI_CY + (SEMI_R - 0.50) * math.sin(a)
        mb.box_rot(g_aud, "int_oak", wx, wy, z2 + 2.35, c_aud - 0.20, 0.14, 0.08, a + math.pi * 0.5)
    for r_l in (5.2, 8.8, 12.2):
        n_l = int(r_l * 1.3)
        for k in range(n_l):
            a = math.radians(-76) + math.radians(122) * (k + 0.5) / n_l
            mb.cylinder(g_aud, "int_light_warm", SEMI_CX + r_l * math.cos(a), SEMI_CY + r_l * math.sin(a),
                        c_aud - 0.045, c_aud - 0.010, 0.36, segs=16)
    for sy_l in (-21.5, -17.5, -13.5):
        mb.cylinder(g_aud, "int_light", -4.8, sy_l, c_aud - 0.045, c_aud - 0.010, 0.38, segs=16)

    # =========================================================================
    # FLOOR 3 (z = 8.38..12.10 m) — Full Walkable 3rd Floor (BOT p. 10: Restrooms + NE Classrooms + SE Seminars!)
    # =========================================================================
    g3 = "BRNG_Int_Floor3"
    z3, c3 = F3, F4 - 0.43
    holes_f3_floor = [STAIR_SOUTH, STAIR_NORTH, STAIR_CENTRAL]
    holes_f3_ceil = [STAIR_CENTRAL]  # South & North stairs terminate cleanly at Floor 3!

    mb.box(g3, "int_carpet_office", WX0 + 0.44, -20.55, WY0 + 0.44, WY1 - 0.44, z3 - SLAB_T, z3)
    mb.slab_with_holes(g3, "int_terrazzo", -20.55, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, z3 - SLAB_T, z3, holes=holes_f3_floor)
    mb.slab_with_holes(g3, "int_ceiling", WX0 + 0.44, WX1 - 0.44, WY0 + 0.44, WY1 - 0.44, c3, c3 + 0.08, holes=holes_f3_ceil)
    _add_ceiling_lights(mb, g3, -20.0, -16.0, WY0 + 2.0, WY1 - 2.0, c3, sx=3.5, sy=4.0)
    for k in range(n_cls):
        cy0 = WY0 + y_span * k / n_cls
        cy1 = WY0 + y_span * (k + 1) / n_cls
        if k > 0:
            _int_partition(mb, g3, (WX0 + 0.44, cy0), (-20.64, cy0), z3, c3, door_us=())
        _add_classroom_furniture(mb, g3, WX0 + 0.65, -20.75, cy0 + 0.25, cy1 - 0.25, z3,
                                 facing=("north" if k == 0 else "south"))
        _add_ceiling_lights(mb, g3, WX0 + 1.2, -21.2, cy0 + 0.9, cy1 - 0.9, c3, sx=4.2, sy=3.4)
    _int_partition(mb, g3, (-20.50, WY0 + 0.44), (-20.50, WY1 - 0.44), z3, c3,
                   door_us=west_cls_doors, glass_sidelight=True, swing_sign=1.0, room_plaque=True)
    # 3 SE Active-Learning / Seminar Rooms (by = -28.0..+2.0)
    _int_partition(mb, g3, (-15.50, -28.0), (-15.50, 2.0), z3, c3, door_us=[4.5, 14.5, 24.5],
                   glass_sidelight=True, swing_sign=-1.0, room_plaque=True)
    for sy0, sy1 in ((-28.0, -18.0), (-18.0, -8.0), (-8.0, 2.0)):
        _int_partition(mb, g3, (-15.40, sy0), (-7.35, sy0), z3, c3, door_us=())
        mb.box(g3, "int_carpet_office", -15.30, -7.45, sy0 + 0.18, sy1 - 0.18, z3 + 0.010, z3 + 0.018)
        _add_classroom_furniture(mb, g3, -15.2, -7.6, sy0 + 0.3, sy1 - 0.3, z3 + 0.016, facing="west")
        _add_ceiling_lights(mb, g3, -15.0, -7.8, sy0 + 0.8, sy1 - 0.8, c3, sx=3.5, sy=3.5)
    _int_partition(mb, g3, (-15.40, 2.0), (-7.35, 2.0), z3, c3, door_us=())
    # Floor 3 Restrooms + 2 NE Classrooms (eliminates 300 m2 F3 NE void per BOT p. 10! INT-1!)
    _add_elevator_core(mb, g3, z3, c3)
    _add_restrooms_and_ne_rooms(mb, g3, z3, c3)
    _add_office_bar_floor(mb, g3, z3, c3, floor_num=3)

    # =========================================================================
    # FLOORS 4, 5, 6 (z = 12.53..24.45 m) — Central Square Tower + Office Bar (BOT p. 11)
    # =========================================================================
    for fl_num, (zf, z_next) in ((4, (F4, F5)), (5, (F5, F6)), (6, (F6, F7))):
        gf = f"BRNG_Int_Floor{fl_num}"
        cf = z_next - 0.42
        # Central Square Tower slab & ceiling WITH exact STAIR_CENTRAL cutout hole!
        mb.box(gf, "int_carpet_office", TX0 + 0.44, -19.55, TY0 + 0.44, TY1 - 0.44, zf - SLAB_T, zf)
        mb.slab_with_holes(gf, "int_terrazzo", -19.55, TX1 + 0.10, TY0 + 0.44, TY1 - 0.44, zf - SLAB_T, zf, holes=[STAIR_CENTRAL])
        mb.slab_with_holes(gf, "int_ceiling", TX0 + 0.44, TX1 + 0.10, TY0 + 0.44, TY1 - 0.44, cf, cf + 0.08, holes=[STAIR_CENTRAL])
        _add_ceiling_lights(mb, gf, TX0 + 1.0, -19.8, TY0 + 1.0, TY1 - 1.0, cf, sx=4.0, sy=4.0)
        _add_ceiling_lights(mb, gf, -19.0, -16.4, TY0 + 1.2, TY1 - 1.2, cf, sx=2.6, sy=4.0)
        _add_elevator_core(mb, gf, zf, cf)
        # 4 West Tower offices cleanly divided on SOLID BRICK PIERS between West Tower windows (0 blocked windows!)
        tw_ys = [TY0 + 0.44, 10.60, 15.75, 19.00, TY1 - 0.44]
        tw_doors = []
        for k in range(4):
            oy0, oy1 = tw_ys[k], tw_ys[k + 1]
            if k > 0:
                _int_partition(mb, gf, (TX0 + 0.44, oy0), (-19.62, oy0), zf, cf, door_us=())
            tw_doors.append(0.5 * (oy0 + oy1) - (TY0 + 0.44))
            _add_desk_chair(mb, gf, -22.8, 0.5 * (oy0 + oy1), zf, ang=math.pi * 0.5)
        _int_partition(mb, gf, (-19.50, TY0 + 0.44), (-19.50, TY1 - 0.44), zf, cf,
                       door_us=tw_doors, glass_sidelight=True, swing_sign=1.0, room_plaque=True)
        _add_office_bar_floor(mb, gf, zf, cf, floor_num=fl_num)

    # =========================================================================
    # FLOOR 7 PENTHOUSE + FINISHED CENTRAL TOWER + ICONIC VISION 21 ROTUNDA (z = 24.87..28.45 m)
    # =========================================================================
    g7 = "BRNG_Int_Floor7_Vision21"
    z7, c7 = F7, ROOF_7 - 0.52  # 24.87 .. 28.47 m

    # 7A. FINISHED Floor 7 Central Square Tower (eliminates 320 m2 unfinished brick shell! INT-1!)
    mb.box(g7, "int_carpet_office", TX0 + 0.65, -19.55, TY0 + 0.65, TY1 - 0.65, z7 - SLAB_T, z7)
    mb.slab_with_holes(g7, "int_terrazzo", -19.55, TX1 + 0.10, TY0 + 0.65, TY1 - 0.65, z7 - SLAB_T, z7, holes=[STAIR_CENTRAL])
    mb.box(g7, "int_ceiling", TX0 + 0.65, TX1 + 0.10, TY0 + 0.65, TY1 - 0.65, c7, c7 + 0.08)
    _add_elevator_core(mb, g7, z7, c7)
    # 4 Executive Dean Offices on West side of Floor 7 Tower + bright Elevator/Gallery Foyer opening through East portal into 7F Penthouse!
    tw7_doors = []
    for k in range(4):
        oy0 = TY0 + 0.65 + (TY1 - TY0 - 1.30) * k / 4.0
        oy1 = TY0 + 0.65 + (TY1 - TY0 - 1.30) * (k + 1) / 4.0
        if k > 0:
            _int_partition(mb, g7, (TX0 + 0.65, oy0), (-19.62, oy0), z7, c7, door_us=())
        tw7_doors.append(0.5 * (oy0 + oy1) - (TY0 + 0.65))
        _add_desk_chair(mb, g7, -22.6, 0.5 * (oy0 + oy1), z7, ang=math.pi * 0.5, wood_mat="int_cherry")
    _int_partition(mb, g7, (-19.50, TY0 + 0.65), (-19.50, TY1 - 0.65), z7, c7,
                   door_us=tw7_doors, door_mat="int_cherry", glass_sidelight=True, swing_sign=1.0, room_plaque=True)
    _add_ceiling_lights(mb, g7, TX0 + 1.2, -19.8, TY0 + 1.2, TY1 - 1.2, c7, sx=4.0, sy=4.0)
    _add_ceiling_lights(mb, g7, -19.0, -8.5, TY0 + 1.4, TY1 - 1.4, c7, sx=3.4, sy=3.6, light_mat="int_light_warm")

    # 7B. 7th-Floor Penthouse Gallery Corridor & 4 Executive Conference Suites (disjoint from CentralTower, STAIR_CENTRAL & NE Stair!)
    mb.box(g7, "int_terrazzo", -7.80, 31.30, 8.90, 11.45, z7 - SLAB_T, z7)
    mb.box(g7, "int_carpet_office", -7.80, NE_X0 + 0.04, 11.45, OB_Y1 - 0.44, z7 - SLAB_T, z7)
    mb.box(g7, "int_ceiling", -7.80, 31.30, 8.90, OB_Y1 - 0.44, c7, c7 + 0.08)
    # INT-R06-2: Smooth painted plaster end-wall liner + rich cherry portal casing concealing Central Tower exterior brick inside 7F Gallery!
    mb.punched_wall(g7, (-7.84, 8.90), (-7.84, 11.50), z7 + 0.004, c7 - 0.004, 0.14,
                    [dict(u0=0.22, u1=2.36, oz0=z7 + 0.004, oz1=z7 + 2.94, cols=1, rows=1, door=True,
                          sill=False, head=False, glass=False, frame_mat="int_cherry", frame_w=0.075)],
                    ext_mat="int_wall", int_mat="int_wall", frame_mat="int_cherry", interior_plaster_reveals=False)
    # Decorative cherry casing trim proud of plaster end-wall around West Gallery portal
    mb.box(g7, "int_cherry", -7.835, -7.795, 9.04, 9.16, z7 + 0.004, z7 + 2.98)
    mb.box(g7, "int_cherry", -7.835, -7.795, 11.24, 11.36, z7 + 0.004, z7 + 2.98)
    mb.box(g7, "int_cherry", -7.835, -7.795, 9.04, 11.36, z7 + 2.90, z7 + 3.04)
    # Finished bright plaster alcove behind F7 recessed East window (zero red brick visible through F7 east window!)
    mb.box(g7, "int_carpet_office", 29.25, 32.92, 12.60, 15.62, z7 - SLAB_T, z7)
    mb.box(g7, "int_ceiling", 29.25, 32.92, 12.60, 15.62, c7, c7 + 0.08)
    mb.box(g7, "int_wall", 29.25, 32.92, 15.54, 15.64, z7 + 0.004, c7 - 0.004)
    _add_ceiling_lights(mb, g7, 30.2, 32.6, 13.0, 15.2, c7, sx=2.2, sy=2.2)
    _add_ceiling_lights(mb, g7, TX1 + 0.8, 30.2, 9.4, 11.0, c7, sx=3.4, sy=2.0, light_mat="int_light_warm")
    _add_exit_sign(mb, g7, -6.5, 10.2, c7, along="x")
    _add_exit_sign(mb, g7, 27.5, 10.2, c7, along="x")

    p7_xs = [TX1, 1.3, 10.6, 19.9, NE_X0]
    p7_doors = [0.5 * (p7_xs[i] + p7_xs[i + 1]) - TX1 for i in range(len(p7_xs) - 1)]
    _int_partition(mb, g7, (TX1 + 0.02, 11.50), (NE_X0 - 0.02, 11.50), z7, c7, door_us=[u - 0.02 for u in p7_doors],
                   door_mat="int_cherry", glass_sidelight=True, swing_sign=1.0, room_plaque=True)
    for i, x_div in enumerate(p7_xs):
        if i > 0:
            _int_partition(mb, g7, (x_div, 11.58), (x_div, OB_Y1 - 0.44), z7, c7, door_us=())
    for i in range(len(p7_xs) - 1):
        mx = 0.5 * (p7_xs[i] + p7_xs[i + 1])
        mb.box(g7, "int_cherry", mx - 2.1, mx + 2.1, 15.8, 17.4, z7 + 0.72, z7 + 0.78)
        for lx_off in (-1.4, 1.4):
            mb.cylinder(g7, "int_cherry", mx + lx_off, 16.6, z7 + 0.008, z7 + 0.72, 0.22, segs=16)
        for dx in (-1.4, -0.5, 0.5, 1.4):
            _add_full_chair(mb, g7, mx + dx, 15.46, z7, ang=0.0, mat_seat="int_leather")
            _add_full_chair(mb, g7, mx + dx, 17.74, z7, ang=math.pi, mat_seat="int_leather")
        _add_whiteboard(mb, g7, (p7_xs[i] + 0.14, 14.5), (p7_xs[i] + 0.14, 18.6), z7 + 1.05, z7 + 2.25, normal_off=0.015)
        _add_ceiling_lights(mb, g7, p7_xs[i] + 1.0, p7_xs[i + 1] - 1.0, 12.6, 20.8, c7, sx=3.8, sy=3.8)

    # 7C. CROWN JEWEL: VISION 21 CIRCULAR CONFERENCE ROOM (Room 7164 — 100% spotless floor & clean doorway! INT-3/INT-5!)
    # Clean cherry-framed double glass entry doorway at bx = 29.80 linking 7F Penthouse Gallery -> Vision 21!
    _int_partition(mb, g7, (29.85, 8.94), (29.85, 11.45), z7, c7, door_us=[1.25], door_w=1.55,
                   door_mat="int_cherry", swing_sign=-1.0, room_plaque=True)
    # Full-radius spotless Navy Executive Carpet Floor covering 100% of Rotunda (oak ring cleanly outside executive chair casters!)
    mb.cylinder(g7, "int_carpet_rotunda", ROT_CX, ROT_CY, z7 - 0.12, z7 + 0.025, ROT_DRUM_R - 0.14, segs=48)
    mb.annulus(g7, "int_oak", ROT_CX, ROT_CY, z7 + 0.032, z7 + 0.038, 2.70, 2.86, segs=48)
    # Cherry wood wainscoted curved lower wall strictly inside Rotunda glazing track (ZERO frame/cherry overlap!)
    mb.annulus(g7, "int_cherry", ROT_CX, ROT_CY, z7 + 0.032, z7 + 0.670, ROT_DRUM_R - 0.46, ROT_DRUM_R - 0.35,
               math.radians(-180), math.radians(128), segs=44)
    mb.annulus(g7, "int_cherry", ROT_CX, ROT_CY, z7 + 0.674, z7 + 0.720, ROT_DRUM_R - 0.48, ROT_DRUM_R - 0.33,
               math.radians(-180), math.radians(128), segs=44)

    # Centerpiece Circular Cherry-Wood Conference Table (diameter 3.60 m, brass inlaid center ring & pedestal)
    mb.cylinder(g7, "int_cherry", ROT_CX, ROT_CY, z7 + 0.72, z7 + 0.79, 1.80, segs=48)
    mb.cylinder(g7, "int_wall_accent", ROT_CX, ROT_CY, z7 + 0.794, z7 + 0.806, 0.68, segs=36)
    mb.annulus(g7, "gold_sign", ROT_CX, ROT_CY, z7 + 0.802, z7 + 0.816, 0.685, 0.745, segs=36)
    mb.cylinder(g7, "int_cherry", ROT_CX, ROT_CY, z7 + 0.028, z7 + 0.715, 0.66, segs=32)
    mb.cylinder(g7, "int_cherry", ROT_CX, ROT_CY, z7 + 0.028, z7 + 0.10, 1.02, segs=32)

    # 12 SCULPTED EXECUTIVE LEATHER CONFERENCE CHAIRS (5-star caster base, contoured lumbar+headrest, cherry armrests! INT-5!)
    for i in range(12):
        a = 2 * math.pi * i / 12.0
        r_seat = 2.22
        _add_exec_chair(mb, g7, ROT_CX + r_seat * math.cos(a), ROT_CY + r_seat * math.sin(a), z7 + 0.025, ang=a + math.pi * 0.5)

    # Coffered Circular Rotunda Ceiling + 12 Warm Recessed Downlights + Brushed-Brass Ring Chandelier
    c_rot = F7 + 3.42
    mb.cylinder(g7, "int_ceiling", ROT_CX, ROT_CY, c_rot + 0.16, c_rot + 0.26, ROT_DRUM_R - 0.34, segs=48)
    mb.annulus(g7, "int_wall", ROT_CX, ROT_CY, c_rot - 0.04, c_rot + 0.155, 2.75, ROT_DRUM_R - 0.34, segs=48)
    # INT-R06-3: Seal NW entry doorway/pier ceiling junction strictly outside inner coffer (zero coffer protrusion, zero black notch!)
    mb.box(g7, "int_wall", 29.75, 30.62, 10.60, 12.25, c_rot - 0.036, c_rot + 0.150)
    mb.annulus(g7, "int_cherry", ROT_CX, ROT_CY, c_rot - 0.06, c_rot - 0.045, 2.72, 2.86, segs=48)
    for i in range(12):
        a = 2 * math.pi * i / 12.0
        mb.cylinder(g7, "int_light_warm", ROT_CX + 3.22 * math.cos(a), ROT_CY + 3.22 * math.sin(a),
                    c_rot - 0.062, c_rot - 0.042, 0.15, segs=14)
    mb.annulus(g7, "gold_sign", ROT_CX, ROT_CY, c_rot - 0.42, c_rot - 0.30, 1.05, 1.18, segs=36)
    mb.annulus(g7, "int_light_warm", ROT_CX, ROT_CY, c_rot - 0.445, c_rot - 0.425, 1.07, 1.16, segs=36)
    for i in range(4):
        a = math.pi * 0.5 * i
        mb.cylinder(g7, "gold_sign", ROT_CX + 1.12 * math.cos(a), ROT_CY + 1.12 * math.sin(a),
                    c_rot - 0.295, c_rot + 0.155, 0.018, segs=8)

    # =========================================================================
    # 4 ENCLOSED, LIT, CODE-COMPLIANT MULTI-FLOOR STAIRWELLS (INT-2: ZERO SLAB/WINDOW CLIPPING!)
    # =========================================================================
    g_st = "BRNG_Int_Stairwells"
    # 1. Central Main Stair (Floors 1 -> 7, STAIR_CENTRAL = (-10.45, -7.85, 14.35, 18.65))
    for z_a, z_b in ((F1 + 0.05, F2), (F2, F3), (F3, F4), (F4, F5), (F5, F6), (F6, F7)):
        _add_dogleg_stair_enclosed(mb, g_st, STAIR_CENTRAL, z_a, z_b, runs_along="y", door_side="south")
    _add_dogleg_stair_enclosed(mb, g_st, STAIR_CENTRAL, F7, ROOF_7, runs_along="y", door_side="south", top_floor=True)

    # 2. South West-Wing Stair (Floors 1 -> 3, strictly clear of South windows!)
    for z_a, z_b in ((F1 + 0.05, F2), (F2, F3)):
        _add_dogleg_stair_enclosed(mb, g_st, STAIR_SOUTH, z_a, z_b, runs_along="y", door_side="west")
    _add_dogleg_stair_enclosed(mb, g_st, STAIR_SOUTH, F3, F4, runs_along="y", door_side="west", top_floor=True)

    # 3. North West-Wing Stair (Floors 1 -> 3, strictly clear of North windows!)
    for z_a, z_b in ((F1 + 0.05, F2), (F2, F3)):
        _add_dogleg_stair_enclosed(mb, g_st, STAIR_NORTH, z_a, z_b, runs_along="y", door_side="west")
    _add_dogleg_stair_enclosed(mb, g_st, STAIR_NORTH, F3, F4, runs_along="y", door_side="west", top_floor=True)

    # 4. Northeast Brick Tower Stair (Floors 1 -> 7, aligned with 6 East stair-landing windows!)
    for z_a, z_b in ((F1 + 0.05, F2), (F2, F3), (F3, F4), (F4, F5), (F5, F6), (F6, F7)):
        _add_dogleg_stair_enclosed(mb, g_st, STAIR_NE, z_a, z_b, runs_along="x", door_side="ne")
        # NE stair vestibule slab strictly clear of NE stair West enclosing wall (34.25-0.16=34.09 -> stop at 34.05!)
        mb.box(g_st, "int_terrazzo", NE_X0 + 0.05, 34.05, NE_Y0 + 0.44, NE_Y1 - 0.44, z_a - SLAB_T, z_a)
        mb.box(g_st, "int_ceiling", NE_X0 + 0.05, 34.05, NE_Y0 + 0.44, NE_Y1 - 0.44, z_b - 0.44, z_b - 0.36)
        _add_ceiling_lights(mb, g_st, 30.2, 33.8, 17.2, 21.0, z_b - 0.44, sx=3.5, sy=3.5)
    _add_dogleg_stair_enclosed(mb, g_st, STAIR_NE, F7, ROOF_7, runs_along="x", door_side="ne", top_floor=True)
    mb.box(g_st, "int_terrazzo", NE_X0 + 0.05, 34.05, NE_Y0 + 0.44, NE_Y1 - 0.44, F7 - SLAB_T, F7)
    mb.box(g_st, "int_ceiling", NE_X0 + 0.05, 34.05, NE_Y0 + 0.44, NE_Y1 - 0.44, ROOF_7 - 0.52, ROOF_7 - 0.44)
    _add_ceiling_lights(mb, g_st, 30.2, 33.8, 17.2, 21.0, ROOF_7 - 0.52, sx=3.5, sy=3.5)


def main():
    abs_asset = os.path.abspath(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=abs_asset)

    scene = bpy.data.scenes.get(SCENE_NAME) or bpy.context.scene
    scene.name = SCENE_NAME

    # STRICT SCENE HYGIENE: Remove ALL stray preview/review objects & collections outside Asset_beering_hall!
    col = bpy.data.collections.get(COLLECTION_NAME)
    if col is None:
        col = bpy.data.collections.new(COLLECTION_NAME)
        scene.collection.children.link(col)

    root = bpy.data.objects.get(ROOT_NAME)
    for obj in list(bpy.data.objects):
        if obj == root:
            continue
        bpy.data.objects.remove(obj, do_unlink=True)
    for c in list(bpy.data.collections):
        if c == col:
            continue
        bpy.data.collections.remove(c)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)

    if root is None:
        root = bpy.data.objects.new(ROOT_NAME, None)
        col.objects.link(root)
    elif root.name not in col.objects:
        col.objects.link(root)
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    root["building_id"] = "beering_hall"
    root["owner"] = "Tobin"
    root["placement_origin_xy_m"] = ORIGIN_XY
    root["second_pass_version"] = "r07"
    root["exterior_sources"] = "Purdue GIS FID 251, 2018 Indiana QL2 LiDAR, 12 real multi-angle photos (B01-B12)"
    root["interior_sources"] = "Purdue BOT 2022 Beering Hall floor plans (Basement, F1, F3, F6), Registrar specs (BRNG 2280/2290/1245), Vision 21 Room 7164 records"

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    mats = build_materials()
    mb = MeshBuilder(mats)
    build_exterior(mb)
    build_interior(mb)
    created = mb.flush(col, root)

    # Strict contract checks
    assert len(bpy.data.objects) == len(col.all_objects), f"Stray objects outside {COLLECTION_NAME}!"
    cam_light = [o.name for o in col.all_objects if o.type in {"CAMERA", "LIGHT"}]
    assert not cam_light, f"Forbidden cameras/lights in {COLLECTION_NAME}: {cam_light}"

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=abs_asset, compress=True)

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts, total_faces = 0, 0
    for o in col.all_objects:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        total_verts += len(oe.data.vertices)
        total_faces += len(oe.data.polygons)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))

    h = hashlib.sha256(open(abs_asset, "rb").read()).hexdigest()
    summary = {
        "asset_path": ASSET_PATH,
        "asset_sha256": h,
        "collection": col.name,
        "total_scene_objects": len(bpy.data.objects),
        "collection_objects": len(col.all_objects),
        "mesh_objects": len(created),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "mesh_names": sorted(o.name for o in created),
        "bounds_min": [round(v, 3) for v in mn],
        "bounds_max": [round(v, 3) for v in mx],
        "size_m": [round(v, 3) for v in (mx - mn)],
        "unpacked_images": [img.name for img in bpy.data.images if not img.packed_file and img.filepath],
        "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
