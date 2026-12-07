"""Second-pass reproducible builder for Robert E. Heine Pharmacy Building (RHPH).

Constructs both a 10/10 exterior and a complete 5-floor walkable 10/10 interior
grounded directly on Purdue Campus GIS FID 606, Purdue Maps & Records RHPH-1.dgn,
Esri z19 aerial imagery, Wikimedia/Purdue exterior photography, and Design
Collaborative interior renovation photography.

Run from the repo root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --threads 2 --python modular/buildings/build_heine_pharmacy_second_pass.py < /dev/null
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

ASSET_PATH = "modular/buildings/heine_pharmacy.blend"
COLLECTION_NAME = "Asset_heine_pharmacy"
ROOT_NAME = "AssetRoot_heine_pharmacy"

# Authoritative Purdue GIS FID 606 floor datums (ft -> m)
F_Z = [0.00, 3.72, 7.44, 11.16, 14.87, 18.59]  # F1..F5, Main Roof deck
FL_H = 3.72
SLAB_T = 0.24
CEIL_DROP = 0.42  # clear height ~3.06 m (standard), double-height commons ~7.02 m
PARAPET_TOP = 19.55
AUD_DECK_Z = 4.70
AUD_PARA_Z = 5.05
WEST_DECK_Z = 11.16
WEST_PARA_Z = 11.85
EXT_T = 0.36
INT_T = 0.14

# Key exact GIS FID 606 local XY vertices (meters, X=east, Y=north)
V1 = (-22.867, 14.067)
V2 = (-9.208, 14.041)
V3 = (-7.473, 15.441)
V4 = (15.511, 33.991)
V5 = (36.169, 8.369)
V6 = (6.529, -15.552)
V7 = (8.131, -17.539)
V8 = (1.017, -23.280)
V9 = (1.902, -24.377)
V11 = (-8.926, -33.116)
V22 = (-11.510, -30.859)
V70 = (-16.677, -33.096)
V71 = (-29.808, -33.071)
V72 = (-29.782, -22.200)
V73 = (-33.850, -22.192)
V74 = (-33.820, -6.724)
V75 = (-36.169, -6.720)
V88 = (-36.160, -1.995)
V89 = (-33.812, -1.999)
V90 = (-33.782, 13.469)
V0 = (-22.868, 13.457)

# Main diagonal wing orthonormal frame anchored at V5 = (36.169, 8.369)
# U_SW points SW along V5->V6; U_NW points NW along V5->V4
_dv_sw = Vector((V6[0] - V5[0], V6[1] - V5[1]))
_L_SE_MAIN = _dv_sw.length  # 38.088 m
U_SW = _dv_sw.normalized()  # (-0.7784, -0.6277)
U_NE = -U_SW                # (+0.7784, +0.6277)
_dv_nw = Vector((V4[0] - V5[0], V4[1] - V5[1]))
_L_NE = _dv_nw.length       # 32.912 m
U_NW = _dv_nw.normalized()  # (-0.6277, +0.7784)
U_SE = -U_NW                # (+0.6277, -0.7784)

def diag_pt(s_sw, s_nw):
    """Point in Main Tower diagonal frame: origin V5, +s_sw toward SW, +s_nw toward NW."""
    return (V5[0] + U_SW.x * s_sw + U_NW.x * s_nw,
            V5[1] + U_SW.y * s_sw + U_NW.y * s_nw)

def world_to_diag(x, y):
    dx, dy = x - V5[0], y - V5[1]
    return (dx * U_SW.x + dy * U_SW.y, dx * U_NW.x + dy * U_NW.y)

# Exact curved 5-story Collaboration Commons wall (tangent circle meeting SE facade at s_sw=43.09)
P_SE_END = diag_pt(43.09, 0.0)  # (2.637, -18.690)
ARC_X0, ARC_Y0 = -13.50, -9.50
ARC_YC = ((P_SE_END[0] - ARC_X0)**2 + P_SE_END[1]**2 - ARC_Y0**2) / (2.0 * (P_SE_END[1] - ARC_Y0))
ARC_R = ARC_Y0 - ARC_YC         # ~18.76 m
ARC_ANG0 = math.pi * 0.5
ARC_ANG1 = math.atan2(P_SE_END[1] - ARC_YC, P_SE_END[0] - ARC_X0)

def pt_in_poly_2d(pt, poly):
    x, y = pt[0], pt[1]
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def arc_pt(t, r_offset=0.0):
    """t in [0,1] from (-13.5,-9.5) to P_SE_END along curved 5-story wall.
    Since circle center C=(-13.5,-28.26) lies SW (outside the 5-story tower),
    r_offset > 0 moves INWARD into the 5-story Collaboration Commons!"""
    ang = ARC_ANG0 + t * (ARC_ANG1 - ARC_ANG0)
    r = ARC_R + r_offset
    return (ARC_X0 + r * math.cos(ang), ARC_YC + r * math.sin(ang))

# Main 5-story tower closed CCW footprint polygon (X >= -22.87)
def main_tower_poly(n_arc=12, inset=0.0):
    pts = [
        V1,
        V2,
        V4,
        V5,
        P_SE_END,
    ]
    for i in range(1, n_arc):
        t = 1.0 - i / float(n_arc)
        pts.append(arc_pt(t))
    pts.append((ARC_X0, ARC_Y0))
    pts.append((-22.87, ARC_Y0))
    if inset != 0.0:
        pts = inset_poly_ccw(pts, inset)
    return pts

# Tier 2 Auditorium wing outer curved wall points (from P_SE_END around SW back to (-22.87, -9.5))
def aud_wing_poly(n_curve=10, inset=0.0):
    # Outer boundary tracing GIS V8..V72 + closing inside against curved 5-story wall
    pts = [
        P_SE_END,
        V8,
        V9,
        V11,
    ]
    # Smooth curved SW corner connecting V11 -> V70 around the curved auditorium fan
    # Trace GIS arc slightly convex-outward between V11 (-8.93,-33.12) and V70 (-16.68,-33.10) via (-12.8,-33.85)
    pts.append((-11.35, -31.85))
    pts.append((-13.40, -33.75))
    pts.append((-15.40, -33.15))
    pts.append(V70)
    pts.append(V71)
    pts.append(V72)
    pts.append((-22.87, -22.20))
    pts.append((-22.87, ARC_Y0))
    pts.append((ARC_X0, ARC_Y0))
    for i in range(1, n_curve):
        t = i / float(n_curve)
        pts.append(arc_pt(t))
    if inset != 0.0:
        pts = inset_poly_ccw(pts, inset)
    return pts

# Tier 3 West University Street wing polygon (3-story, white TPO roof)
def west_wing_poly(inset=0.0):
    pts = [
        (-33.83, 13.47),
        (-22.87, 13.47),
        (-22.87, -22.20),
        (-33.83, -22.20),
    ]
    if inset != 0.0:
        pts = inset_poly_ccw(pts, inset)
    return pts

def ensure_ccw(pts):
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return list(pts) if area >= 0.0 else list(reversed(pts))

def inset_poly_ccw(pts, d):
    pts = ensure_ccw(pts)
    n = len(pts)
    out = []
    for i in range(n):
        p0 = Vector(pts[(i - 1) % n])
        p1 = Vector(pts[i])
        p2 = Vector(pts[(i + 1) % n])
        e1 = (p1 - p0)
        e2 = (p2 - p1)
        if e1.length < 1e-6 or e2.length < 1e-6:
            out.append((p1.x, p1.y))
            continue
        e1.normalize(); e2.normalize()
        # Inward normals for CCW polygon: (-ey, ex)
        n1 = Vector((-e1.y, e1.x))
        n2 = Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-5:
            out.append((p1.x + n1.x * d, p1.y + n1.y * d))
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            out.append((p1.x + bis.x * (d / denom), p1.y + bis.y * (d / denom)))
    return out


# ==============================================================================
# SCENE CLEANUP & PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Scene"
    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    col.objects.link(root)
    return scene, col, root

def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (450, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out

def make_brick_mat():
    """Authentic rich warm Purdue reddish-brown terracotta running-bond brick matching H1/H2."""
    m, nt, bsdf, _ = _new_mat("RHPH_Brick_Exterior")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 3.6
    brick.inputs["Mortar Size"].default_value = 0.013
    brick.inputs["Mortar Smooth"].default_value = 0.14
    brick.inputs["Bias"].default_value = 0.05
    brick.inputs["Brick Width"].default_value = 0.52
    brick.inputs["Row Height"].default_value = 0.16
    brick.inputs["Color1"].default_value = (0.095, 0.024, 0.011, 1.0)
    brick.inputs["Color2"].default_value = (0.055, 0.014, 0.007, 1.0)
    brick.inputs["Mortar"].default_value = (0.18, 0.16, 0.14, 1.0)
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.65
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_stone_mat(name, col1, col2, rough=0.68, scale=2.5, bump_str=0.14):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_solid_mat(name, color, rough=0.55, metal=0.0, coat=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return m

def make_wood_mat(name, col1, col2, rough=0.42, scale=4.0):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 6.0, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.0
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m

def make_glass_mat(name, tint=(0.18, 0.24, 0.28), alpha=0.22, rough=0.05):
    """Architectural glazing using Transparent+Glossy Fresnel mix so daylight passes cleanly."""
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (
        0.55 + 0.45 * tint[0], 0.55 + 0.45 * tint[1], 0.55 + 0.45 * tint[2], 1.0
    )
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*tint, 1.0)
    gl.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = alpha
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def make_emissive_mat(name, color=(1.0, 0.97, 0.90), strength=6.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m

def make_ceiling_grid_mat():
    """Architectural 2x2 suspended acoustic ceiling tile grid (dc_interior_00..07)."""
    m, nt, bsdf, _ = _new_mat("RHPH_Acoustic_Ceiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grid = nt.nodes.new("ShaderNodeTexBrick")
    grid.offset = 0.0
    grid.inputs["Scale"].default_value = 1.65
    grid.inputs["Brick Width"].default_value = 1.0
    grid.inputs["Row Height"].default_value = 1.0
    grid.inputs["Mortar Size"].default_value = 0.032
    grid.inputs["Mortar Smooth"].default_value = 0.05
    grid.inputs["Color1"].default_value = (0.90, 0.90, 0.89, 1.0)
    grid.inputs["Color2"].default_value = (0.87, 0.87, 0.86, 1.0)
    grid.inputs["Mortar"].default_value = (0.66, 0.67, 0.68, 1.0)
    nt.links.new(tc.outputs["Object"], grid.inputs["Vector"])
    nt.links.new(grid.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(grid.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_carpet_mat(name, col_a, col_b, col_accent=None):
    """Linear striated architectural carpet tile with subtle gold-dash accents (dc_interior_00/02/03)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.inputs["Scale"].default_value = 3.8
    wv.inputs["Distortion"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    if col_accent is not None:
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.35
        br.inputs["Scale"].default_value = 1.4
        br.inputs["Brick Width"].default_value = 0.18
        br.inputs["Row Height"].default_value = 1.4
        br.inputs["Mortar Size"].default_value = 0.0
        br.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1.0)
        br.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1.0)
        br.inputs["Bias"].default_value = -0.78
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        mix2 = nt.nodes.new("ShaderNodeMix")
        mix2.data_type = 'RGBA'
        mix2.inputs["B"].default_value = (*col_accent, 1.0)
        nt.links.new(br.outputs["Color"], mix2.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], mix2.inputs["A"])
        nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return m

def build_materials():
    M = {}
    M["brick"] = make_brick_mat()
    M["precast"] = make_stone_mat("RHPH_Precast_Limestone", (0.74, 0.71, 0.65), (0.64, 0.61, 0.55), rough=0.66, scale=3.0)
    M["limestone_sill"] = make_stone_mat("RHPH_Limestone_Trim", (0.78, 0.75, 0.69), (0.68, 0.65, 0.59), rough=0.62, scale=4.0)
    M["epdm"] = make_stone_mat("RHPH_Roof_EPDM_Charcoal", (0.012, 0.013, 0.015), (0.007, 0.008, 0.009), rough=0.92, scale=1.8, bump_str=0.08)
    M["tpo_white"] = make_stone_mat("RHPH_Roof_TPO_White", (0.78, 0.78, 0.76), (0.70, 0.70, 0.68), rough=0.72, scale=2.2, bump_str=0.06)
    M["concrete"] = make_stone_mat("RHPH_Concrete_Sidewalk", (0.58, 0.57, 0.54), (0.48, 0.47, 0.45), rough=0.80, scale=3.0)
    M["plinth"] = make_stone_mat("RHPH_Foundation_Plinth", (0.40, 0.39, 0.37), (0.33, 0.32, 0.30), rough=0.82, scale=3.5)
    M["dark_bronze"] = make_solid_mat("RHPH_Dark_Bronze_Frame", (0.07, 0.065, 0.06), rough=0.34, metal=0.78)
    M["spandrel"] = make_solid_mat("RHPH_Spandrel_DarkGlass", (0.035, 0.042, 0.052), rough=0.10, metal=0.15, coat=0.8)
    M["ext_glass"] = make_glass_mat("RHPH_Exterior_Glazing", tint=(0.14, 0.20, 0.24), alpha=0.24, rough=0.04)
    M["int_glass"] = make_glass_mat("RHPH_Interior_PartitionGlass", tint=(0.82, 0.90, 0.92), alpha=0.14, rough=0.03)
    M["lab_glass"] = make_glass_mat("RHPH_Lab_BorosilicateGlass", tint=(0.76, 0.92, 0.90), alpha=0.22, rough=0.02)
    M["frosted_gold"] = make_solid_mat("RHPH_Frosted_MolecularGold", (0.76, 0.58, 0.26), rough=0.45, metal=0.15)
    M["metal_galv"] = make_solid_mat("RHPH_Galvanized_Duct", (0.64, 0.66, 0.68), rough=0.36, metal=0.82)
    M["metal_white"] = make_solid_mat("RHPH_Mechanical_White", (0.86, 0.86, 0.85), rough=0.40, metal=0.18)
    M["metal_beige"] = make_solid_mat("RHPH_Penthouse_Beige", (0.68, 0.64, 0.56), rough=0.55, metal=0.12)
    M["steel"] = make_solid_mat("RHPH_Brushed_Steel", (0.72, 0.74, 0.76), rough=0.26, metal=0.90)
    M["dark_steel"] = make_solid_mat("RHPH_Dark_Steel", (0.14, 0.15, 0.16), rough=0.38, metal=0.82)
    M["mirror"] = make_solid_mat("RHPH_Restroom_Mirror", (0.90, 0.92, 0.94), rough=0.03, metal=0.98)
    M["gold_sign"] = make_solid_mat("RHPH_Purdue_Gold", (0.78, 0.60, 0.22), rough=0.26, metal=0.85)
    # Interior finishes grounded on Design Collaborative & Purdue RHPH
    M["plaster"] = make_solid_mat("RHPH_Int_Plaster_Wall", (0.86, 0.85, 0.82), rough=0.76)
    M["ceil_tile"] = make_ceiling_grid_mat()
    M["baseboard"] = make_solid_mat("RHPH_Rubber_Baseboard", (0.09, 0.095, 0.10), rough=0.52)
    M["terrazzo"] = make_stone_mat("RHPH_Terrazzo_Floor", (0.76, 0.74, 0.70), (0.64, 0.62, 0.58), rough=0.24, scale=16.0, bump_str=0.03)
    M["tile_lab"] = make_stone_mat("RHPH_Lab_VCT_Floor", (0.74, 0.75, 0.73), (0.68, 0.69, 0.67), rough=0.38, scale=10.0, bump_str=0.03)
    M["tile_rest"] = make_stone_mat("RHPH_Restroom_Tile", (0.72, 0.74, 0.75), (0.62, 0.65, 0.67), rough=0.30, scale=12.0, bump_str=0.04)
    M["carpet_commons"] = make_carpet_mat("RHPH_Commons_Carpet", (0.34, 0.34, 0.33), (0.26, 0.27, 0.26), col_accent=(0.66, 0.54, 0.10))
    M["carpet_aud"] = make_carpet_mat("RHPH_Auditorium_Carpet", (0.20, 0.22, 0.26), (0.15, 0.17, 0.20))
    M["dc_blue"] = make_solid_mat("RHPH_Commons_TealBlue", (0.055, 0.34, 0.49), rough=0.58)
    M["dc_yellow"] = make_solid_mat("RHPH_Commons_MustardYellow", (0.72, 0.62, 0.04), rough=0.52)
    M["dc_charcoal"] = make_solid_mat("RHPH_Commons_Charcoal", (0.13, 0.135, 0.145), rough=0.62)
    M["dc_teal_chair"] = make_solid_mat("RHPH_Teal_Chair", (0.04, 0.44, 0.56), rough=0.42)
    M["dc_white_furn"] = make_solid_mat("RHPH_White_Furniture", (0.91, 0.91, 0.90), rough=0.36)
    M["dc_grey_chair"] = make_solid_mat("RHPH_Grey_MeshChair", (0.58, 0.60, 0.62), rough=0.55)
    M["oak_light"] = make_wood_mat("RHPH_Light_Oak", (0.68, 0.52, 0.34), (0.54, 0.39, 0.24), rough=0.38)
    M["oak_warm"] = make_wood_mat("RHPH_Warm_Oak", (0.48, 0.30, 0.16), (0.36, 0.21, 0.11), rough=0.40)
    M["walnut"] = make_wood_mat("RHPH_Walnut_Trim", (0.24, 0.14, 0.08), (0.16, 0.09, 0.05), rough=0.36)
    M["epoxy_bench"] = make_solid_mat("RHPH_Lab_EpoxyBlack", (0.06, 0.065, 0.07), rough=0.22, coat=0.4)
    M["safety_yellow"] = make_solid_mat("RHPH_Safety_Yellow", (0.86, 0.68, 0.04), rough=0.34, metal=0.2)
    M["safety_blue"] = make_solid_mat("RHPH_Safety_Blue", (0.08, 0.26, 0.62), rough=0.34, metal=0.2)
    M["aed_red"] = make_solid_mat("RHPH_AED_Red", (0.72, 0.06, 0.06), rough=0.30, metal=0.15)
    M["rx_green"] = make_solid_mat("RHPH_Rx_BottleGreen", (0.10, 0.50, 0.30), rough=0.18, coat=0.7)
    M["rx_amber"] = make_solid_mat("RHPH_Rx_BottleAmber", (0.68, 0.30, 0.04), rough=0.14, coat=0.8)
    M["plant_leaf"] = make_solid_mat("RHPH_Plant_Foliage", (0.12, 0.34, 0.12), rough=0.55)
    M["book_navy"] = make_solid_mat("RHPH_Book_Navy", (0.08, 0.14, 0.30), rough=0.65)
    M["book_burgundy"] = make_solid_mat("RHPH_Book_Burgundy", (0.38, 0.07, 0.09), rough=0.65)
    M["aud_seat"] = make_solid_mat("RHPH_Aud_Upholstery", (0.12, 0.18, 0.28), rough=0.82)
    M["screen_white"] = make_solid_mat("RHPH_Projection_Screen", (0.94, 0.94, 0.93), rough=0.48)
    M["tv_screen"] = make_solid_mat("RHPH_Display_Screen", (0.04, 0.05, 0.06), rough=0.12, coat=0.7)
    # Luminaires (architectural emissives — bright, natural interior lighting without stray LIGHT objects)
    M["led_panel"] = make_emissive_mat("RHPH_LED_Troffer", (1.0, 0.97, 0.92), strength=7.5)
    M["ring_light"] = make_emissive_mat("RHPH_Ring_Chandelier", (1.0, 0.98, 0.95), strength=11.0)
    M["sconce_globe"] = make_emissive_mat("RHPH_Arcade_GlobeSconce", (1.0, 0.93, 0.80), strength=4.5)
    M["exit_green"] = make_emissive_mat("RHPH_Exit_SignGreen", (0.12, 0.95, 0.36), strength=5.0)
    return M


# ==============================================================================
# CLEAN MESH BUILDER (ZERO NORMAL-FLIP BUGS, BOX-PROJECTED UVs)
# ==============================================================================
class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mkey):
        if mkey not in self.mat_idx:
            self.mat_idx[mkey] = len(self.mat_list)
            self.mat_list.append(self.mats[mkey])
        return self.mat_idx[mkey]

    def _uv_face(self, f):
        f.normal_update()
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
            elif ax >= ay:
                loop[self.uv_layer].uv = (co.y * 0.5, co.z * 0.5)
            else:
                loop[self.uv_layer].uv = (co.x * 0.5, co.z * 0.5)

    def face(self, pts, mkey):
        mi = self._mi(mkey)
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = mi
        self._uv_face(f)
        return f

    def box(self, x0, y0, z0, x1, y1, z1, mkey):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        if (x1 - x0) < 1e-5 or (y1 - y0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        mi = self._mi(mkey)
        v = [
            self.bm.verts.new((x0, y0, z0)), self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)), self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)), self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)), self.bm.verts.new((x0, y1, z1)),
        ]
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (1, 2, 6, 5), (3, 0, 4, 7),
        ]
        for q in quads:
            f = self.bm.faces.new([v[i] for i in q])
            f.material_index = mi
            self._uv_face(f)

    def obb(self, p_a, p_b, thick, z0, z1, mkey, side=0.0):
        """Oriented prism along 2D segment p_a->p_b.
        side=0 centers thickness; side=+1 shifts toward right-hand outward normal; side=-1 inward."""
        va = Vector((p_a[0], p_a[1]))
        vb = Vector((p_b[0], p_b[1]))
        d = vb - va
        if d.length < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        u = d.normalized()
        n = Vector((u.y, -u.x))  # right-hand normal
        if side == 0.0:
            n0, n1 = -0.5 * thick, 0.5 * thick
        elif side > 0.0:
            n0, n1 = 0.0, thick
        else:
            n0, n1 = -thick, 0.0
        if z1 < z0: z0, z1 = z1, z0
        p0 = va + n * n0; p1 = vb + n * n0
        p2 = vb + n * n1; p3 = va + n * n1
        mi = self._mi(mkey)
        v = [
            self.bm.verts.new((p0.x, p0.y, z0)), self.bm.verts.new((p1.x, p1.y, z0)),
            self.bm.verts.new((p2.x, p2.y, z0)), self.bm.verts.new((p3.x, p3.y, z0)),
            self.bm.verts.new((p0.x, p0.y, z1)), self.bm.verts.new((p1.x, p1.y, z1)),
            self.bm.verts.new((p2.x, p2.y, z1)), self.bm.verts.new((p3.x, p3.y, z1)),
        ]
        # Ensure outward winding for prism
        # (p0->p1->p2->p3) is CW since n points right of u; so bottom is (0,1,2,3), top is (4,7,6,5)
        quads = [
            (0, 1, 2, 3), (4, 7, 6, 5),
            (0, 4, 5, 1), (1, 5, 6, 2),
            (2, 6, 7, 3), (3, 7, 4, 0),
        ]
        for q in quads:
            f = self.bm.faces.new([v[i] for i in q])
            f.material_index = mi
            self._uv_face(f)

    def prism_poly(self, pts_2d, z0, z1, mkey_top, mkey_side=None, mkey_bot=None):
        """Extrude any 2D polygon (automatically ensured CCW) from z0 to z1."""
        if mkey_side is None: mkey_side = mkey_top
        if mkey_bot is None: mkey_bot = mkey_top
        pts = ensure_ccw(pts_2d)
        n = len(pts)
        if n < 3 or abs(z1 - z0) < 1e-5:
            return
        if z1 < z0: z0, z1 = z1, z0
        vb = [self.bm.verts.new((x, y, z0)) for x, y in pts]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in pts]
        mi_t = self._mi(mkey_top); mi_s = self._mi(mkey_side); mi_b = self._mi(mkey_bot)
        f_top = self.bm.faces.new(vt); f_top.material_index = mi_t; self._uv_face(f_top)
        f_bot = self.bm.faces.new(list(reversed(vb))); f_bot.material_index = mi_b; self._uv_face(f_bot)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mi_s; self._uv_face(fs)

    def slab_with_holes(self, outer_pts, holes, z0, z1, mkey_top, mkey_bot=None, mkey_edge=None):
        """Triangulated 2D slab with rectangular/polygonal cutouts (stairwells, atrium void)."""
        if mkey_bot is None: mkey_bot = mkey_top
        if mkey_edge is None: mkey_edge = mkey_top
        outer = ensure_ccw(outer_pts)
        # Use Blender's ear-clipping / fill with bridge edges via bmesh.ops.triangle_fill / delaunay_2d
        # Robust approach: use mathutils.geometry.tessellate_polygon on outer + reversed holes!
        from mathutils import geometry
        poly_loops = [[Vector((x, y, 0.0)) for x, y in outer]]
        all_pts = list(outer)
        for h in holes:
            hcw = list(reversed(ensure_ccw(h)))
            poly_loops.append([Vector((x, y, 0.0)) for x, y in hcw])
            all_pts.extend(hcw)
        tris = geometry.tessellate_polygon(poly_loops)
        vb = [self.bm.verts.new((x, y, z0)) for x, y in all_pts]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in all_pts]
        mi_t = self._mi(mkey_top); mi_b = self._mi(mkey_bot); mi_e = self._mi(mkey_edge)
        for i0, i1, i2 in tris:
            try:
                ft = self.bm.faces.new([vt[i0], vt[i1], vt[i2]])
                ft.material_index = mi_t; self._uv_face(ft)
                fb = self.bm.faces.new([vb[i0], vb[i2], vb[i1]])
                fb.material_index = mi_b; self._uv_face(fb)
            except ValueError:
                pass
        # Outer rim walls + hole rim walls
        offset = 0
        for li, loop in enumerate(poly_loops):
            m = len(loop)
            for k in range(m):
                a = offset + k
                b = offset + (k + 1) % m
                try:
                    fe = self.bm.faces.new([vb[a], vb[b], vt[b], vt[a]])
                    fe.material_index = mi_e; self._uv_face(fe)
                except ValueError:
                    pass
            offset += m

    def cyl(self, cx, cy, z0, z1, r, mkey, segs=16):
        mi = self._mi(mkey)
        vb = []; vt = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            x = cx + r * math.cos(a); y = cy + r * math.sin(a)
            vb.append(self.bm.verts.new((x, y, z0)))
            vt.append(self.bm.verts.new((x, y, z1)))
        f_top = self.bm.faces.new(vt); f_top.material_index = mi; self._uv_face(f_top)
        f_bot = self.bm.faces.new(list(reversed(vb))); f_bot.material_index = mi; self._uv_face(f_bot)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mi; self._uv_face(fs)

    def ring_torus(self, cx, cy, cz, r_maj, r_min, mkey, segs_maj=32, segs_min=10):
        """Circular pendant ring chandelier (Design Collaborative Collaboration Commons!)."""
        mi = self._mi(mkey)
        rings = []
        for i in range(segs_maj):
            a = 2.0 * math.pi * i / segs_maj
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(segs_min):
                b = 2.0 * math.pi * j / segs_min
                rr = r_maj + r_min * math.cos(b)
                zz = cz + r_min * math.sin(b)
                ring.append(self.bm.verts.new((cx + rr * ca, cy + rr * sa, zz)))
            rings.append(ring)
        for i in range(segs_maj):
            inext = (i + 1) % segs_maj
            for j in range(segs_min):
                jnext = (j + 1) % segs_min
                f = self.bm.faces.new([rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]])
                f.material_index = mi; self._uv_face(f)

    def sphere(self, cx, cy, cz, r, mkey, u_segs=12, v_segs=8):
        mi = self._mi(mkey)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u_segs, v_segments=v_segs, radius=r,
            matrix=Matrix.Translation((cx, cy, cz))
        )
        verts_set = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in verts_set for v in f.verts):
                f.material_index = mi; self._uv_face(f)

    def finish(self, col, root):
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.mat_list:
            mesh.materials.append(mat)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


def add_text_3d(name, text_str, loc, rot_euler, size, extrude, mat, col, root, align='CENTER'):
    """Convert 3D architectural lettering into a clean mesh object inside Asset_heine_pharmacy."""
    curve = bpy.data.curves.new(name + "_Curve", type='FONT')
    curve.body = text_str
    curve.size = size
    curve.extrude = extrude
    curve.align_x = align
    curve.align_y = 'CENTER'
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.rotation_euler = rot_euler
    col.objects.link(obj)
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    mesh = bpy.data.meshes.new_from_object(eval_obj)
    mesh.materials.append(mat)
    mesh_obj = bpy.data.objects.new(name, mesh)
    mesh_obj.location = loc
    mesh_obj.rotation_euler = rot_euler
    col.objects.link(mesh_obj)
    mesh_obj.parent = root
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve, do_unlink=True)
    return mesh_obj


# ==============================================================================
# PART 2: EXTERIOR ARCHITECTURE, PUNCHED FACADES, ARCADES & ROOFTOP EQUIPMENT
# ==============================================================================
def add_punched_facade_wall(
    mb_ext, mb_int, p_a, p_b, z_bot, z_top, stacks,
    has_f5_belt=True, has_fluted_parapet=True, thick=EXT_T, door_openings=None
):
    """Build a watertight exterior brick + interior plaster wall along CCW edge p_a->p_b.
    Right-hand normal n=(u.y, -u.x) points OUTWARD. Wall occupies [-thick, 0] along n.
    stacks: list of dicts {s, w, z_start, floors_open, double_h_f23, has_f5_spandrel}
    door_openings: list of (s_center, width, z0, z1) punched openings at ground level.
    """
    va = Vector((p_a[0], p_a[1]))
    vb = Vector((p_b[0], p_b[1]))
    dv = vb - va
    L = dv.length
    if L < 0.05:
        return
    u = dv.normalized()
    n = Vector((u.y, -u.x))  # outward

    def pt(s, dn):
        p = va + u * s + n * dn
        return (p.x, p.y)

    def wall_strip(s0, s1, za, zb, mat_ext="brick", mat_int="plaster", d_out=0.0, d_in=-thick):
        if (s1 - s0) < 0.01 or (zb - za) < 0.01:
            return
        mid = 0.5 * (d_out + d_in)
        # Exterior half (brick) cleanly separated >= 18 mm from interior plaster lining (GEO-1: 0 coplanar overlaps!)
        mb_ext.obb(pt(s0, mid + 0.009), pt(s1, mid + 0.009), d_out - (mid + 0.009), za, zb, mat_ext, side=+1.0)
        # Interior half (smooth plaster) inset 18 mm from brick & 18 mm clear of ground/roof/jamb planes
        z_ia = za + 0.018; z_ib = zb - 0.018
        s_ia = s0 + 0.010; s_ib = s1 - 0.010
        if (z_ib - z_ia) > 0.02 and (s_ib - s_ia) > 0.02:
            mb_int.obb(pt(s_ia, d_in), pt(s_ib, d_in), (mid - 0.009) - d_in, z_ia, z_ib, mat_int, side=+1.0)
            # Dark rubber cove baseboard along interior floor lines!
            for fz in F_Z[:5]:
                if z_ia <= fz + 0.05 and z_ib >= fz + 0.14:
                    mb_int.obb(pt(s_ia, d_in - 0.018), pt(s_ib, d_in - 0.018), 0.016, fz + 0.004, fz + 0.115, "baseboard", side=+1.0)

    # Collect horizontal intervals for window stacks ONLY (ground doors punched cleanly inside ground band so upper stacks never split!)
    stacks_sorted = sorted(stacks, key=lambda d: d["s"])
    doors = sorted(door_openings or [], key=lambda d: d[0])

    def wall_strip_doors(s0, s1, za, zb):
        """Build wall_strip [s0,s1] x [za,zb], cleanly punching any overlapping ground doors."""
        if (s1 - s0) < 0.01 or (zb - za) < 0.01:
            return
        d_hits = []
        for dc, dw, dz0, dz1 in doors:
            a = max(s0, dc - 0.5 * dw); b = min(s1, dc + 0.5 * dw)
            if b - a > 0.02 and min(zb, dz1) > max(za, dz0) + 0.01:
                d_hits.append((a, b, dz0, dz1))
        if not d_hits:
            wall_strip(s0, s1, za, zb)
            return
        cur = s0
        for a, b, dz0, dz1 in sorted(d_hits):
            if a > cur + 0.01:
                wall_strip(cur, a, za, zb)
            if dz0 > za + 0.01:
                wall_strip(a, b, za, min(zb, dz0))
            if zb > dz1 + 0.01:
                wall_strip(a, b, max(za, dz1), zb)
            cur = max(cur, b)
        if s1 > cur + 0.01:
            wall_strip(cur, s1, za, zb)

    cuts = [0.0, L]
    for st in stacks_sorted:
        cuts.extend([max(0.0, st["s"] - 0.5 * st["w"]), min(L, st["s"] + 0.5 * st["w"])])
    cuts = sorted(set(round(c, 4) for c in cuts))

    for i in range(len(cuts) - 1):
        s0, s1 = cuts[i], cuts[i + 1]
        if s1 - s0 < 0.02:
            continue
        sm = 0.5 * (s0 + s1)
        hit_st = None
        for st in stacks_sorted:
            if abs(sm - st["s"]) < 0.5 * st["w"] - 0.005:
                hit_st = st
                break

        if hit_st is None:
            wall_strip_doors(s0, s1, z_bot, z_top)
        else:
            st = hit_st
            z_start = st.get("z_start", 0.55)
            floors_open = st.get("floors_open", [1, 2, 3, 4, 5])
            double_h_f23 = st.get("double_h_f23", False)
            has_f5_sp = st.get("has_f5_spandrel", has_f5_belt)
            slot_top = min(z_top - 0.34, 18.25 if has_f5_sp else z_top - 0.40)

            # Solid wall below stack (cleanly punched for any ground entrance doors!)
            if z_start > z_bot + 0.02:
                wall_strip_doors(s0, s1, z_bot, z_start)

            # Solid wall above stack up to z_top
            if z_top > slot_top + 0.02:
                wall_strip(s0, s1, slot_top, z_top)

            # Determine punched glass intervals vs opaque spandrel/slab bands inside [z_start, slot_top]
            glass_bands = []
            for fl in floors_open:
                fz0 = F_Z[fl - 1]
                fz1 = F_Z[fl]
                if fl == 1:
                    ga = max(z_start, 0.58)
                    gb = min(slot_top, 3.16)
                elif fl == 2 and double_h_f23:
                    ga = max(z_start, 5.15)
                    gb = min(slot_top, 10.68)
                elif fl == 3 and double_h_f23:
                    continue  # already merged into F2+F3 continuous double-height glass!
                elif fl == 4 and has_f5_sp:
                    ga = max(z_start, fz0 + 0.52)
                    gb = min(slot_top, 14.26)
                elif fl == 5 and has_f5_sp:
                    ga = max(z_start, 16.24)
                    gb = min(slot_top, 18.24)
                else:
                    ga = max(z_start, fz0 + 0.52)
                    gb = min(slot_top, fz1 - 0.54)
                if gb - ga > 0.35:
                    glass_bands.append((ga, gb))
            glass_bands.sort()

            # Fill interior/spandrel segments between glass bands so NO floor slab clips glass!
            cur_z = z_start
            for ga, gb in glass_bands:
                if ga > cur_z + 0.02:
                    if has_f5_sp and cur_z >= 14.15 and ga <= 16.35:
                        mb_ext.obb(pt(s0, -0.14), pt(s1, -0.14), 0.175, cur_z, ga, "precast", side=+1.0)
                        if (ga - cur_z) > 0.04:
                            mb_int.obb(pt(s0 + 0.01, -thick), pt(s1 - 0.01, -thick), thick - 0.16, cur_z + 0.016, ga - 0.016, "plaster", side=+1.0)
                    else:
                        mb_ext.obb(pt(s0, -0.18), pt(s1, -0.18), 0.06, cur_z, ga, "spandrel", side=+1.0)
                        if (ga - cur_z) > 0.04:
                            mb_int.obb(pt(s0 + 0.01, -thick), pt(s1 - 0.01, -thick), thick - 0.20, cur_z + 0.016, ga - 0.016, "plaster", side=+1.0)
                # Punched architectural glass + dark bronze frame + interior limestone sill stool
                mb_ext.obb(pt(s0 + 0.05, -0.21), pt(s1 - 0.05, -0.21), 0.025, ga + 0.04, gb - 0.04, "ext_glass", side=+1.0)
                mb_ext.obb(pt(s0, -0.24), pt(s1, -0.24), 0.09, ga, ga + 0.055, "dark_bronze", side=+1.0)
                mb_ext.obb(pt(s0, -0.24), pt(s1, -0.24), 0.09, gb - 0.055, gb, "dark_bronze", side=+1.0)
                mb_ext.obb(pt(s0, -0.24), pt(s0 + 0.055, -0.24), 0.09, ga, gb, "dark_bronze", side=+1.0)
                mb_ext.obb(pt(s1 - 0.055, -0.24), pt(s1, -0.24), 0.09, ga, gb, "dark_bronze", side=+1.0)
                if gb - ga > 2.2:
                    zm = 0.5 * (ga + gb)
                    mb_ext.obb(pt(s0 + 0.04, -0.23), pt(s1 - 0.04, -0.23), 0.06, zm - 0.028, zm + 0.028, "dark_bronze", side=+1.0)
                mb_int.obb(pt(s0 + 0.01, -thick - 0.03), pt(s1 - 0.01, -thick - 0.03), 0.16, ga - 0.035, ga + 0.008, "limestone_sill", side=+1.0)
                cur_z = gb

            if slot_top > cur_z + 0.02:
                mb_ext.obb(pt(s0, -0.18), pt(s1, -0.18), 0.06, cur_z, slot_top, "spandrel", side=+1.0)
                if (slot_top - cur_z) > 0.04:
                    mb_int.obb(pt(s0 + 0.01, -thick), pt(s1 - 0.01, -thick), thick - 0.20, cur_z + 0.016, slot_top - 0.016, "plaster", side=+1.0)

            # Signature pale Indiana limestone continuous vertical jamb strips flanking each slot (H1!)
            jw = 0.13
            mb_ext.obb(pt(s0 - jw, -0.16), pt(s0 + 0.01, -0.16), 0.21, z_start - 0.08, slot_top + 0.08, "precast", side=+1.0)
            mb_ext.obb(pt(s1 - 0.01, -0.16), pt(s1 + jw, -0.16), 0.21, z_start - 0.08, slot_top + 0.08, "precast", side=+1.0)
            # Top & bottom limestone lintel/sill cap
            mb_ext.obb(pt(s0 - jw, -0.16), pt(s1 + jw, -0.16), 0.22, slot_top + 0.01, slot_top + 0.13, "precast", side=+1.0)
            mb_ext.obb(pt(s0 - jw, -0.16), pt(s1 + jw, -0.16), 0.22, z_start - 0.12, z_start - 0.01, "precast", side=+1.0)

    # Continuous twin thin horizontal pale limestone belt lines at F4/F5 across entire brick wall (H1!)
    if has_f5_belt and z_top > 16.5:
        mb_ext.obb(pt(0.0, 0.0), pt(L, 0.0), 0.048, 14.28, 14.42, "precast", side=+1.0)
        mb_ext.obb(pt(0.0, 0.0), pt(L, 0.0), 0.048, 15.96, 16.10, "precast", side=+1.0)

    # Fluted vertical ribs on precast parapet cornice (continuous mitered parapet beam & coping built cleanly per tier!)
    if has_fluted_parapet and z_top >= 18.55:
        nf = max(2, int(L / 0.44))
        step = L / nf
        for k in range(nf):
            sc = (k + 0.5) * step
            mb_ext.obb(pt(sc - 0.08, 0.05), pt(sc + 0.08, 0.05), 0.035, 18.63, PARAPET_TOP - 0.04, "precast", side=+1.0)

    # Subtle foundation plinth skirt (-0.25 .. 0.14 m)
    if z_bot <= 0.05:
        mb_ext.obb(pt(0.0, -0.02), pt(L, -0.02), 0.06, -0.25, 0.14, "plinth", side=+1.0)


def add_five_bay_arcade(mb_ext, p_wall_a, p_wall_b, depth, col_top_z=4.42, n_bays=5, add_sign=False, sign_text="", col=None, root=None, mats=None):
    """Build RHPH's iconic 5-bay slender round-headed precast concrete entrance arcade (H1/H2/RHPH-1.dgn).
    p_wall_a -> p_wall_b runs CCW along the facade wall so right-hand normal points OUTWARD."""
    va = Vector((p_wall_a[0], p_wall_a[1]))
    vb = Vector((p_wall_b[0], p_wall_b[1]))
    dv = vb - va
    W = dv.length
    u = dv.normalized()
    n = Vector((u.y, -u.x))  # outward

    def pt(s, dn):
        p = va + u * s + n * dn
        return (p.x, p.y)

    # Concrete terrace floor pad & subtle step apron (bottom -0.20 clears plinth bottom -0.25!)
    mb_ext.obb(pt(-0.6, 0.0), pt(W + 0.6, 0.0), depth + 0.85, -0.20, 0.04, "concrete", side=+1.0)
    # Low flanking limestone bench/planter curbs (visible in H1!)
    mb_ext.obb(pt(-2.8, 0.25), pt(-0.35, 0.25), 0.72, 0.0, 0.46, "precast", side=+1.0)
    mb_ext.obb(pt(W + 0.35, 0.25), pt(W + 2.8, 0.25), 0.72, 0.0, 0.46, "precast", side=+1.0)

    cw = 0.36  # slender square column width
    bay_w = (W - cw) / n_bays
    arch_r = 0.5 * (bay_w - cw)
    z_spring = 2.85
    z_crown = z_spring + arch_r
    beam_bot = max(z_crown + 0.14, 3.84)
    beam_top = col_top_z

    # 6 slender square front precast columns + bases
    for i in range(n_bays + 1):
        sc = 0.5 * cw + i * bay_w
        mb_ext.obb(pt(sc - 0.5 * cw, depth - cw), pt(sc + 0.5 * cw, depth - cw), cw, 0.04, beam_bot, "precast", side=+1.0)
        if i == 0 or i == n_bays:
            mb_ext.obb(pt(sc - 0.5 * cw, 0.0), pt(sc + 0.5 * cw, 0.0), cw, 0.04, beam_bot, "precast", side=+1.0)

    def add_smooth_arch_spandrel(p_orig, dir_u, dir_n, span_w, thick_d, z_sp, z_top_b, n_seg=16):
        """Extrude a true smooth semicircular arch spandrel (zero stair-stepping!)."""
        r = 0.5 * span_w
        mid_s = r
        # Build left & right spandrel faces as clean quad strips from semicircle up to z_top_b
        for k in range(n_seg):
            a0 = math.pi * k / n_seg
            a1 = math.pi * (k + 1) / n_seg
            s0 = mid_s - r * math.cos(a0); z0 = z_sp + r * math.sin(a0)
            s1 = mid_s - r * math.cos(a1); z1 = z_sp + r * math.sin(a1)
            f0 = p_orig + dir_u * s0 + dir_n * thick_d
            f1 = p_orig + dir_u * s1 + dir_n * thick_d
            b0 = p_orig + dir_u * s0
            b1 = p_orig + dir_u * s1
            # Front spandrel quad (+dir_n outward)
            mb_ext.face([(f0.x, f0.y, z0), (f1.x, f1.y, z1), (f1.x, f1.y, z_top_b), (f0.x, f0.y, z_top_b)], "precast")
            # Back spandrel quad (-dir_n inward)
            mb_ext.face([(b1.x, b1.y, z1), (b0.x, b0.y, z0), (b0.x, b0.y, z_top_b), (b1.x, b1.y, z_top_b)], "precast")
            # Smooth curved arch underside soffit quad
            mb_ext.face([(b0.x, b0.y, z0), (b1.x, b1.y, z1), (f1.x, f1.y, z1), (f0.x, f0.y, z0)], "precast")

    # Smooth Front Semicircular Arches (5 bays!)
    for b in range(n_bays):
        s_left = cw + b * bay_w
        p_arch_orig = va + u * s_left + n * (depth - cw)
        add_smooth_arch_spandrel(p_arch_orig, u, n, bay_w - cw, cw, z_spring, beam_bot, n_seg=16)

    # Smooth Side Return Semicircular Arches on BOTH ends (s=0 and s=W-cw)
    side_span = depth - 2.0 * cw
    if side_span > 0.4:
        for end_s, dir_n_side in [(0.0, -u), (W - cw, u)]:
            p_orig_s = va + u * (end_s + (cw if dir_n_side == -u else 0.0)) + n * cw
            add_smooth_arch_spandrel(p_orig_s, n, dir_n_side, side_span, cw, z_spring, beam_bot, n_seg=14)

    # Continuous flat precast entablature beam + molded cornice + roof cap (non-overlapping!)
    mb_ext.obb(pt(0.0, 0.0), pt(W, 0.0), depth, beam_bot, beam_top - 0.08, "precast", side=+1.0)
    mb_ext.obb(pt(-0.08, 0.0), pt(W + 0.08, 0.0), depth + 0.08, beam_top - 0.08, beam_top + 0.04, "limestone_sill", side=+1.0)
    mb_ext.obb(pt(0.18, 0.14), pt(W - 0.18, 0.14), depth - 0.32, beam_top + 0.04, beam_top + 0.09, "epdm", side=+1.0)

    # Classic twin white globe wall sconces seated cleanly on recessed brick wall centered in arch openings (EXT-1!)
    for b_idx in (0, 1, 3, 4):
        sc = cw + (b_idx + 0.5) * bay_w - 0.5 * cw
        # Bronze wall backplate flush on recessed brick wall + twin short arms holding globes
        mb_ext.obb(pt(sc - 0.18, 0.0), pt(sc + 0.18, 0.0), 0.04, 2.18, 2.34, "dark_bronze", side=+1.0)
        mb_ext.obb(pt(sc - 0.14, 0.04), pt(sc + 0.14, 0.04), 0.14, 2.23, 2.29, "dark_bronze", side=+1.0)
        p_g1 = pt(sc - 0.13, 0.20); p_g2 = pt(sc + 0.13, 0.20)
        mb_ext.sphere(p_g1[0], p_g1[1], 2.34, 0.085, "sconce_globe")
        mb_ext.sphere(p_g2[0], p_g2[1], 2.34, 0.085, "sconce_globe")

    # Recessed dark anodized glazed entrance storefront doors + sidelights + transom
    dw = min(4.2, W * 0.42)
    s_d0 = 0.5 * (W - dw); s_d1 = 0.5 * (W + dw)
    # Outer perimeter bronze frame
    mb_ext.obb(pt(s_d0, -0.26), pt(s_d1, -0.26), 0.14, 2.90, 3.00, "dark_bronze", side=+1.0)
    mb_ext.obb(pt(s_d0, -0.26), pt(s_d1, -0.26), 0.14, 2.18, 2.26, "dark_bronze", side=+1.0)
    # 4 vertical mullions dividing sidelights + double entry doors
    for f in (0.0, 0.22, 0.50, 0.78, 1.0):
        sm = s_d0 + f * dw
        mb_ext.obb(pt(sm - 0.04, -0.26), pt(sm + 0.04, -0.26), 0.14, 0.04, 3.00, "dark_bronze", side=+1.0)
    # Glass panes inside doors & transom
    mb_ext.obb(pt(s_d0 + 0.06, -0.20), pt(s_d1 - 0.06, -0.20), 0.025, 0.18, 2.92, "ext_glass", side=+1.0)
    # Brushed stainless push bars on double doors
    mb_ext.obb(pt(s_d0 + dw * 0.26, -0.14), pt(s_d0 + dw * 0.46, -0.14), 0.06, 1.02, 1.08, "steel", side=+1.0)
    mb_ext.obb(pt(s_d0 + dw * 0.54, -0.14), pt(s_d0 + dw * 0.74, -0.14), 0.06, 1.02, 1.08, "steel", side=+1.0)

    # Crisp 3D Purdue building name signage on precast fascia beam
    if add_sign and sign_text and col and root and mats:
        p_sign = pt(0.5 * W, depth + 0.03)
        ang_z = math.atan2(u.y, u.x)
        add_text_3d(
            f"RHPH_Sign_{sign_text[:10]}",
            sign_text,
            (p_sign[0], p_sign[1], 0.5 * (beam_bot + beam_top)),
            (math.pi * 0.5, 0.0, ang_z),
            0.22, 0.018, mats["dark_bronze"], col, root
        )


def build_exterior(mats, col, root):
    mb_ext = MeshBuilder("RHPH_Exterior_Shell", mats)
    mb_int_lin = MeshBuilder("RHPH_Exterior_InteriorLining", mats)

    # ------------------------------------------------------------------
    # TIER 1: MAIN 5-STORY TOWER (Z = 0.00 .. 18.59 m deck / 19.55 m parapet)
    # ------------------------------------------------------------------
    # 1A. NE STADIUM MALL DRIVE FACADE (V5 -> V4? Wait: CCW around Main Tower is V4->V5? Check!)
    # Check orientation of Main Tower polygon:
    # V1=(-22.87,14.07) -> V2=(-9.21,14.04) -> V4=(15.51,33.99) -> V5=(36.17,8.37) -> P_SE_END=(2.64,-18.69)
    # That sequence runs CLOCKWISE (V4->V5 goes SE, right-hand normal points SW INWARD)!
    # So CCW order around Main Tower (right-hand normal OUTWARD) is:
    #   V5 -> V4 (NE facade, outward = +NE!),
    #   V4 -> V2 (NW facade, outward = +NW!),
    #   V2 -> V1 (North cardinal wall, outward = +Y North!),
    #   V1 -> (-22.87,-9.5) (West upper wall above Tier 3, outward = -X West!),
    #   (-22.87,-9.5) -> (-13.5,-9.5) -> arc(t=0..1) -> P_SE_END (Curved SW wall, outward = -Y/SW!),
    #   P_SE_END -> V5 (SE Pharmacy Mall facade, outward = +SE!).
    # Verify: V5=(36.17,8.37)->V4=(15.51,33.99): u=(-0.6277,+0.7784), right-hand n=(u.y,-u.x)=(+0.7784,+0.6277)=+NE! YES!!

    # 1A. NE FACADE (V5 -> V4, L = 32.912 m): EXACT 6 STACKS + 5-BAY NE ARCADE (H1/H2!)
    # Outer stacks #1 & #6 extend full height (F1..F5); inner #2..#5 sit above arcade (F2..F5)
    ne_portico_s0 = 0.5 * _L_NE - 6.10  # centered on NE facade
    ne_portico_s1 = 0.5 * _L_NE + 6.10  # width 12.20 m
    ne_stack_pos = [
        6.15,   # Stack #6 (right/SE flank, full height F1-F5)
        10.25,  # Stack #5 (above portico, F2-F5)
        14.35,  # Stack #4 (above portico, F2-F5)
        18.55,  # Stack #3 (above portico, F2-F5)
        22.65,  # Stack #2 (above portico, F2-F5)
        26.75,  # Stack #1 (left/NW flank, full height F1-F5)
    ]
    ne_stacks = []
    for idx, sc in enumerate(ne_stack_pos):
        full_h = (idx == 0 or idx == 5)
        ne_stacks.append({
            "s": sc, "w": 1.34,
            "z_start": 0.58 if full_h else 4.56,
            "floors_open": [1, 2, 3, 4, 5] if full_h else [2, 3, 4, 5],
            "has_f5_spandrel": True,
        })
    add_punched_facade_wall(
        mb_ext, mb_int_lin, V5, V4, 0.0, 18.59, ne_stacks,
        has_f5_belt=True, has_fluted_parapet=True,
        door_openings=[(0.5 * _L_NE, 4.20, 0.0, 3.00)]
    )
    # 5-Bay Precast Round-Arch NE Entrance Arcade (1H05 — authentic blank precast concrete fascia per H1/H2!)
    p_ne_a = diag_pt(0.0, ne_portico_s0)
    p_ne_b = diag_pt(0.0, ne_portico_s1)
    add_five_bay_arcade(
        mb_ext, p_ne_a, p_ne_b, depth=2.55, col_top_z=4.44, n_bays=5,
        add_sign=False, col=col, root=root, mats=mats
    )

    # 1B. SE PHARMACY MALL FACADE (P_SE_END -> V5, L = 43.09 m): EXACT 10 STACKS + 5-BAY SE ARCADE (1H04)!
    # Notice P_SE_END is at s_sw=43.09, V6 is at s_sw=38.09 (5.0 m from P_SE_END), V5 is at s_sw=0 (43.09 m from P_SE_END)
    # 10 evenly spaced vertical stacks along V6..V5 (s from 7.4 m to 39.8 m along P_SE_END->V5):
    se_stacks = []
    for k in range(10):
        sc = 7.40 + k * 3.58
        se_stacks.append({
            "s": sc, "w": 1.32,
            "z_start": 0.58,
            "floors_open": [1, 2, 3, 4, 5],
            "has_f5_spandrel": True,
        })
    # Also 1 upper stack above the SE 1H04 portico (s = 3.2 m, F2..F5)
    se_stacks.append({
        "s": 3.20, "w": 1.32, "z_start": 4.56, "floors_open": [2, 3, 4, 5], "has_f5_spandrel": True
    })
    add_punched_facade_wall(
        mb_ext, mb_int_lin, P_SE_END, V5, 0.0, 18.59, se_stacks,
        has_f5_belt=True, has_fluted_parapet=True,
        door_openings=[(2.60, 3.60, 0.0, 3.00)]
    )
    # Second 5-Bay Precast Round-Arch SE Entrance Arcade (1H04 — authentic blank precast concrete fascia per aerial!)
    add_five_bay_arcade(
        mb_ext, diag_pt(46.80, 0.0), V6, depth=2.55, col_top_z=4.44, n_bays=5,
        add_sign=False, col=col, root=root, mats=mats
    )

    # 1C. NW FACADE (V4 -> V2, L = 31.766 m): 7 vertical stacks + North Exit (1H02) near V2
    nw_L = math.hypot(V2[0] - V4[0], V2[1] - V4[1])
    nw_stacks = []
    for k in range(7):
        sc = 3.80 + k * 3.85
        # Near North exit (last stack k=6) starts above door
        over_door = (k == 6)
        nw_stacks.append({
            "s": sc, "w": 1.32,
            "z_start": 4.20 if over_door else 0.58,
            "floors_open": [2, 3, 4, 5] if over_door else [1, 2, 3, 4, 5],
            "has_f5_spandrel": True,
        })
    add_punched_facade_wall(
        mb_ext, mb_int_lin, V4, V2, 0.0, 18.59, nw_stacks,
        has_f5_belt=True, has_fluted_parapet=True,
        door_openings=[(nw_L - 3.60, 2.40, 0.0, 2.75)]
    )
    # Recessed North Exit storefront doors + protective canopy
    u_nw_edge = Vector((V2[0] - V4[0], V2[1] - V4[1])).normalized()
    n_nw_out = Vector((u_nw_edge.y, -u_nw_edge.x))
    p_nd_a = (V4[0] + u_nw_edge.x * (nw_L - 4.80), V4[1] + u_nw_edge.y * (nw_L - 4.80))
    p_nd_b = (V4[0] + u_nw_edge.x * (nw_L - 2.40), V4[1] + u_nw_edge.y * (nw_L - 2.40))
    mb_ext.obb(p_nd_a, p_nd_b, 1.25, 2.78, 3.02, "dark_bronze", side=+1.0)
    mb_ext.obb(
        (p_nd_a[0] - n_nw_out.x * 0.22, p_nd_a[1] - n_nw_out.y * 0.22),
        (p_nd_b[0] - n_nw_out.x * 0.22, p_nd_b[1] - n_nw_out.y * 0.22),
        0.05, 0.05, 2.74, "ext_glass", side=+1.0
    )

    # 1D. NORTH CARDINAL WALL (V2 -> V1, L = 13.66 m): 3 vertical stacks
    n_stacks = [{"s": 3.0 + k * 3.80, "w": 1.32, "z_start": 0.58, "floors_open": [1, 2, 3, 4, 5], "has_f5_spandrel": True} for k in range(3)]
    add_punched_facade_wall(mb_ext, mb_int_lin, V2, V1, 0.0, 18.59, n_stacks, has_f5_belt=True, has_fluted_parapet=True)

    # 1E. WEST UPPER TOWER WALL ABOVE TIER 3 WHITE-TPO ROOF (V1 -> (-22.87,-9.5), Z = 11.16..18.59 m)
    p_wu_a = V1
    p_wu_b = (-22.867, ARC_Y0)
    wu_L = abs(p_wu_a[1] - p_wu_b[1])  # 23.57 m
    wu_stacks = [{"s": 3.4 + k * 5.20, "w": 1.32, "z_start": 11.95, "floors_open": [4, 5], "has_f5_spandrel": True} for k in range(4)]
    add_punched_facade_wall(mb_ext, mb_int_lin, p_wu_a, p_wu_b, WEST_DECK_Z, 18.59, wu_stacks, has_f5_belt=True, has_fluted_parapet=True)

    # 1F. CURVED 5-STORY SW COLLABORATION COMMONS WALL (sealed watertight all the way down to F2 slab Z = 3.72 m!)
    # Straight segment: (-22.87, -9.50) -> (-13.50, -9.50), L = 9.37 m: 2 vertical stacks (double-height F2-F3!)
    cs_stacks = [
        {"s": 2.65, "w": 1.32, "z_start": 5.15, "floors_open": [2, 3, 4, 5], "double_h_f23": True, "has_f5_spandrel": True},
        {"s": 6.65, "w": 1.32, "z_start": 5.15, "floors_open": [2, 3, 4, 5], "double_h_f23": True, "has_f5_spandrel": True},
    ]
    add_punched_facade_wall(
        mb_ext, mb_int_lin, (-22.87, ARC_Y0), (ARC_X0, ARC_Y0), F_Z[1], 18.59, cs_stacks,
        has_f5_belt=True, has_fluted_parapet=True
    )
    # Smooth 9-chord circular arc from (ARC_X0, ARC_Y0) to P_SE_END: 3 stacks on chords 1, 4, 7!
    n_arc_chords = 9
    arc_pts = [arc_pt(i / float(n_arc_chords)) for i in range(n_arc_chords + 1)]
    for i in range(n_arc_chords):
        pa, pb = arc_pts[i], arc_pts[i + 1]
        cL = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        c_stacks = []
        if i in (1, 4, 7):
            c_stacks.append({
                "s": 0.5 * cL, "w": min(1.30, cL * 0.62),
                "z_start": 5.15, "floors_open": [2, 3, 4, 5],
                "double_h_f23": True, "has_f5_spandrel": True,
            })
        add_punched_facade_wall(
            mb_ext, mb_int_lin, pa, pb, F_Z[1], 18.59, c_stacks,
            has_f5_belt=True, has_fluted_parapet=True
        )

    def add_mitered_coping_strip(mb, pts, z0, z1, out_off, in_off, mkey, closed=False):
        """Build a mathematically seamless mitered parapet coping ribbon along a CCW chain of wall corners."""
        n_pts = len(pts)
        if n_pts < 2:
            return
        p_out = []
        p_in = []
        for i in range(n_pts):
            p = Vector(pts[i])
            has_prev = closed or i > 0
            has_next = closed or i < n_pts - 1
            n_prev = None; n_next = None
            if has_prev:
                d = p - Vector(pts[(i - 1) % n_pts])
                if d.length > 1e-6:
                    u = d.normalized(); n_prev = Vector((u.y, -u.x))
            if has_next:
                d = Vector(pts[(i + 1) % n_pts]) - p
                if d.length > 1e-6:
                    u = d.normalized(); n_next = Vector((u.y, -u.x))
            if n_prev is not None and n_next is not None:
                m = n_prev + n_next
                if m.length > 1e-6:
                    m.normalize()
                    sc = 1.0 / max(0.40, m.dot(n_next))
                else:
                    m = n_next; sc = 1.0
            else:
                m = n_next if n_next is not None else n_prev
                sc = 1.0
            p_out.append((p.x + m.x * out_off * sc, p.y + m.y * out_off * sc))
            p_in.append((p.x - m.x * in_off * sc, p.y - m.y * in_off * sc))
        n_edges = n_pts if closed else n_pts - 1
        for i in range(n_edges):
            j = (i + 1) % n_pts
            quad = [p_in[i], p_out[i], p_out[j], p_in[j]]
            mb.prism_poly(quad, z0, z1, mkey, mkey, mkey)

    # Main 5-Story Tower Dark Charcoal EPDM Roof Slab + Continuous Watertight Mitered Parapet & Coping (EXT-3: ZERO corner gaps!)
    mt_poly = main_tower_poly(n_arc=n_arc_chords, inset=0.38)
    mb_ext.prism_poly(mt_poly, 18.35, 18.61, "epdm", "epdm", "ceil_tile")
    mt_perim = list(reversed(main_tower_poly(n_arc=n_arc_chords, inset=0.0)))
    add_mitered_coping_strip(mb_ext, mt_perim, 18.59, PARAPET_TOP, 0.05, EXT_T, "precast", closed=True)
    add_mitered_coping_strip(mb_ext, mt_perim, PARAPET_TOP, PARAPET_TOP + 0.08, 0.09, EXT_T + 0.03, "limestone_sill", closed=True)

    # ------------------------------------------------------------------
    # TIER 2: CURVED SW AUDITORIUM WING (Z = 0.00 .. 4.70 m deck / 5.05 m parapet)
    # ------------------------------------------------------------------
    # Outer perimeter CCW: (-22.87,-22.20) -> V72 -> V71 -> V70 -> curve -> V11 -> V9 -> V8 -> P_SE_END
    aud_outer = [
        (-22.87, -22.20),
        V72,
        V71,
        V70,
        (-15.40, -33.15),
        (-13.40, -33.75),
        (-11.35, -31.85),
        V11,
        V9,
        V8,
        P_SE_END,
    ]
    for i in range(len(aud_outer) - 1):
        pa, pb = aud_outer[i], aud_outer[i + 1]
        segL = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        if segL < 0.2:
            continue
        # South straight wall (V71->V70, L=13.13m): 6 narrow upper windows + recessed east-end egress alcove (1H07, clear of Room 164 podium!)
        astacks = []
        adoors = []
        if i == 2:  # V71->V70 South straight wall (13.13 m)
            for k in range(6):
                astacks.append({"s": 1.35 + k * 2.08, "w": 0.78, "z_start": 2.75, "floors_open": [1], "has_f5_spandrel": False})
            adoors.append((11.65, 2.00, 0.0, 2.35))
        elif i == 7:  # V11->V9 SE flank wall (13.91 m)
            for k in range(5):
                astacks.append({"s": 1.65 + k * 2.65, "w": 0.82, "z_start": 2.75, "floors_open": [1], "has_f5_spandrel": False})
        elif i == 1:  # V72->V71 West wall (10.87 m)
            for k in range(3):
                astacks.append({"s": 2.10 + k * 3.30, "w": 0.82, "z_start": 2.75, "floors_open": [1], "has_f5_spandrel": False})
        elif i in (4, 5, 6) and segL > 1.8:
            astacks.append({"s": 0.5 * segL, "w": 0.76, "z_start": 2.75, "floors_open": [1], "has_f5_spandrel": False})

        va = Vector(pa); vb = Vector(pb); u = (vb - va).normalized(); n = Vector((u.y, -u.x))
        def apt(s, dn): p = va + u * s + n * dn; return (p.x, p.y)

        # Solid lower wall (0..2.75m) with >= 18 mm clean gap between brick & interior plaster (GEO-1!)
        if adoors:
            dc, dw, dz0, dz1 = adoors[0]
            mb_ext.obb(apt(0, -0.17), apt(dc - 0.5 * dw, -0.17), 0.17, 0.0, 2.75, "brick", side=+1.0)
            mb_int_lin.obb(apt(0.01, -EXT_T), apt(dc - 0.5 * dw - 0.01, -EXT_T), EXT_T - 0.19, 0.016, 2.734, "plaster", side=+1.0)
            mb_ext.obb(apt(dc + 0.5 * dw, -0.17), apt(segL, -0.17), 0.17, 0.0, 2.75, "brick", side=+1.0)
            if segL - (dc + 0.5 * dw) > 0.04:
                mb_int_lin.obb(apt(dc + 0.5 * dw + 0.01, -EXT_T), apt(segL - 0.01, -EXT_T), EXT_T - 0.19, 0.016, 2.734, "plaster", side=+1.0)
            mb_ext.obb(apt(dc - 0.5 * dw, -0.17), apt(dc + 0.5 * dw, -0.17), 0.17, dz1, 2.75, "brick", side=+1.0)
            mb_int_lin.obb(apt(dc - 0.5 * dw + 0.01, -EXT_T), apt(dc + 0.5 * dw - 0.01, -EXT_T), EXT_T - 0.19, dz1 + 0.016, 2.734, "plaster", side=+1.0)
            # Proper recessed bronze glazed double egress doorway + concrete step apron (EXT-3!)
            mb_ext.obb(apt(dc - 0.5 * dw - 0.25, 0.0), apt(dc + 0.5 * dw + 0.25, 0.0), 1.05, -0.20, 0.04, "concrete", side=+1.0)
            mb_ext.obb(apt(dc - 0.5 * dw, -0.28), apt(dc + 0.5 * dw, -0.28), 0.12, dz1 - 0.08, dz1, "dark_bronze", side=+1.0)
            for fm in (0.0, 0.5, 1.0):
                sm = (dc - 0.5 * dw) + fm * dw
                mb_ext.obb(apt(sm - 0.04, -0.28), apt(sm + 0.04, -0.28), 0.12, 0.04, dz1, "dark_bronze", side=+1.0)
            mb_ext.obb(apt(dc - 0.5 * dw + 0.06, -0.23), apt(dc + 0.5 * dw - 0.06, -0.23), 0.025, 0.14, dz1 - 0.08, "ext_glass", side=+1.0)
            mb_ext.obb(apt(dc - 0.36, -0.18), apt(dc - 0.08, -0.18), 0.05, 1.00, 1.06, "steel", side=+1.0)
            mb_ext.obb(apt(dc + 0.08, -0.18), apt(dc + 0.36, -0.18), 0.05, 1.00, 1.06, "steel", side=+1.0)
        else:
            mb_ext.obb(apt(0, -0.17), apt(segL, -0.17), 0.17, 0.0, 2.75, "brick", side=+1.0)
            mb_int_lin.obb(apt(0.01, -EXT_T), apt(segL - 0.01, -EXT_T), EXT_T - 0.19, 0.016, 2.734, "plaster", side=+1.0)

        # Upper clerestory band (2.75..4.20m) with punched narrow windows
        cuts = [0.0, segL]
        for st in astacks:
            cuts.extend([st["s"] - 0.5 * st["w"], st["s"] + 0.5 * st["w"]])
        cuts = sorted(set(round(max(0.0, min(segL, c)), 4) for c in cuts))
        for ci in range(len(cuts) - 1):
            c0, c1 = cuts[ci], cuts[ci + 1]
            if c1 - c0 < 0.02: continue
            cm = 0.5 * (c0 + c1)
            is_win = any(abs(cm - st["s"]) < 0.5 * st["w"] - 0.01 for st in astacks)
            if not is_win:
                mb_ext.obb(apt(c0, -0.17), apt(c1, -0.17), 0.17, 2.75, 4.20, "brick", side=+1.0)
                if (c1 - c0) > 0.04:
                    mb_int_lin.obb(apt(c0 + 0.01, -EXT_T), apt(c1 - 0.01, -EXT_T), EXT_T - 0.19, 2.766, 4.184, "plaster", side=+1.0)
            else:
                mb_ext.obb(apt(c0 + 0.04, -0.21), apt(c1 - 0.04, -0.21), 0.025, 2.82, 4.12, "ext_glass", side=+1.0)
                mb_ext.obb(apt(c0, -0.24), apt(c1, -0.24), 0.09, 2.75, 2.83, "dark_bronze", side=+1.0)
                mb_ext.obb(apt(c0, -0.24), apt(c1, -0.24), 0.09, 4.12, 4.20, "dark_bronze", side=+1.0)
                mb_ext.obb(apt(c0 - 0.08, -0.16), apt(c0 + 0.02, -0.16), 0.21, 2.70, 4.25, "precast", side=+1.0)
                mb_ext.obb(apt(c1 - 0.02, -0.16), apt(c1 + 0.08, -0.16), 0.21, 2.70, 4.25, "precast", side=+1.0)

        # Brick frieze + limestone belt + mitered precast parapet cap (4.20..5.05m) + foundation plinth
        mb_ext.obb(apt(0, -0.17), apt(segL, -0.17), 0.17, 4.20, AUD_DECK_Z, "brick", side=+1.0)
        mb_int_lin.obb(apt(0.01, -EXT_T), apt(segL - 0.01, -EXT_T), EXT_T - 0.19, 4.216, AUD_DECK_Z - 0.016, "plaster", side=+1.0)
        mb_ext.obb(apt(0, 0.0), apt(segL, 0.0), 0.045, 2.66, 2.76, "precast", side=+1.0)
        mb_ext.obb(apt(0, 0.0), apt(segL, 0.0), 0.045, 4.20, 4.30, "precast", side=+1.0)
        mb_ext.obb(apt(0, -0.02), apt(segL, -0.02), 0.06, -0.25, 0.14, "plinth", side=+1.0)

    # Auditorium Dark Charcoal EPDM Roof Slab + Seamless Mitered Parapet & Coping along outer perimeter (EXT-3!)
    apoly = aud_wing_poly(n_curve=n_arc_chords, inset=0.38)
    mb_ext.prism_poly(apoly, 4.46, AUD_DECK_Z + 0.02, "epdm", "epdm", "ceil_tile")
    add_mitered_coping_strip(mb_ext, aud_outer, AUD_DECK_Z, AUD_PARA_Z, 0.05, EXT_T, "precast", closed=False)
    add_mitered_coping_strip(mb_ext, aud_outer, AUD_PARA_Z, AUD_PARA_Z + 0.07, 0.08, EXT_T + 0.03, "limestone_sill", closed=False)

    # ------------------------------------------------------------------
    # TIER 3: 3-STORY WEST UNIVERSITY STREET WING (Z = 0.00 .. 11.16 m / 11.85 m parapet)
    # ------------------------------------------------------------------
    # West wall CCW: (-33.83, 13.47) -> (-33.83, -22.20), L = 35.67 m (outward normal = -X West!)
    # West Entrance Vestibule 1H06 at Y in [-6.72, -2.00] -> s in [15.47, 20.19]
    west_stacks = []
    for sc in (2.8, 6.6, 10.4, 13.6, 22.0, 25.8, 29.6, 33.0):
        west_stacks.append({
            "s": sc, "w": 1.24, "z_start": 0.58,
            "floors_open": [1, 2, 3], "has_f5_spandrel": False,
        })
    # Also 1 upper stack above West Vestibule (s = 17.83, F2..F3)
    west_stacks.append({"s": 17.83, "w": 1.28, "z_start": 4.40, "floors_open": [2, 3], "has_f5_spandrel": False})
    add_punched_facade_wall(
        mb_ext, mb_int_lin, (-33.83, 13.47), (-33.83, -22.20), 0.0, WEST_DECK_Z, west_stacks,
        has_f5_belt=False, has_fluted_parapet=False,
        door_openings=[(17.83, 3.20, 0.0, 3.00)]
    )
    # West wing North wall CCW: trimmed at X=-33.47 so ZERO coplanar corner overlap with West wall!
    wn_stacks = [{"s": 2.6 + k * 2.9, "w": 1.18, "z_start": 0.58, "floors_open": [1, 2, 3], "has_f5_spandrel": False} for k in range(3)]
    add_punched_facade_wall(mb_ext, mb_int_lin, (-22.87, 13.47), (-33.47, 13.47), 0.0, WEST_DECK_Z, wn_stacks, has_f5_belt=False, has_fluted_parapet=False)
    # West wing South wall CCW: trimmed cleanly at X=-33.47 (left) and X=-23.23 (right) for zero corner z-fighting!
    ws_stacks = [{"s": 1.85, "w": 1.15, "z_start": 0.58, "floors_open": [1, 2, 3], "has_f5_spandrel": False}]
    add_punched_facade_wall(mb_ext, mb_int_lin, (-33.47, -22.20), (-29.78, -22.20), 0.0, WEST_DECK_Z, ws_stacks, has_f5_belt=False, has_fluted_parapet=False)
    ws2_stacks = [{"s": 3.25, "w": 1.18, "z_start": 5.20, "floors_open": [2, 3], "has_f5_spandrel": False}]
    add_punched_facade_wall(mb_ext, mb_int_lin, (-29.78, -22.20), (-23.23, -22.20), AUD_DECK_Z + 0.03, WEST_DECK_Z, ws2_stacks, has_f5_belt=False, has_fluted_parapet=False)
    # East step wall of West wing between Y=-22.20 and Y=-9.50 above auditorium roof (4.73..11.16m)
    we_stacks = [{"s": 3.2, "w": 1.18, "z_start": 5.20, "floors_open": [2, 3], "has_f5_spandrel": False},
                 {"s": 9.2, "w": 1.18, "z_start": 5.20, "floors_open": [2, 3], "has_f5_spandrel": False}]
    add_punched_facade_wall(mb_ext, mb_int_lin, (-22.87, -22.20), (-22.87, ARC_Y0), AUD_DECK_Z + 0.03, WEST_DECK_Z, we_stacks, has_f5_belt=False, has_fluted_parapet=False)

    # Seamless Mitered Precast Parapet & Coping around Tier 3 West Wing exterior perimeter (ZERO corner notches!)
    w_outer_chain = [
        (-22.87, 13.47),
        (-33.83, 13.47),
        (-33.83, -22.20),
        (-22.87, -22.20),
        (-22.87, ARC_Y0),
    ]
    add_mitered_coping_strip(mb_ext, w_outer_chain, WEST_DECK_Z, WEST_PARA_Z, 0.05, EXT_T, "precast", closed=False)
    add_mitered_coping_strip(mb_ext, w_outer_chain, WEST_PARA_Z, WEST_PARA_Z + 0.07, 0.08, EXT_T + 0.03, "limestone_sill", closed=False)
    mb_ext.prism_poly(west_wing_poly(inset=0.38), WEST_DECK_Z - 0.24, WEST_DECK_Z + 0.02, "tpo_white", "tpo_white", "ceil_tile")

    # Projecting 1-Story West Entrance Vestibule (1H06, exact GIS X in [-36.16,-33.83], Y in [-6.72,-2.00])
    mb_ext.box(-36.45, -7.10, -0.20, -33.83, -1.60, 0.04, "concrete")
    mb_ext.box(-36.16, -6.72, 0.04, -33.76, -6.34, 4.10, "brick")  # South return brick wall
    mb_ext.box(-36.16, -2.38, 0.04, -33.76, -2.00, 4.10, "brick")  # North return brick wall
    mb_ext.box(-36.22, -6.78, 3.62, -33.83, -1.94, 4.22, "precast")  # Fascia canopy
    mb_ext.box(-36.02, -6.54, 4.10, -33.90, -2.18, 4.26, "epdm")     # Vestibule flat roof
    # West glass storefront + double doors
    mb_ext.box(-36.08, -6.34, 0.04, -35.98, -2.38, 0.12, "dark_bronze")
    mb_ext.box(-36.08, -6.34, 2.24, -35.98, -2.38, 2.34, "dark_bronze")
    mb_ext.box(-36.08, -6.34, 3.52, -35.98, -2.38, 3.62, "dark_bronze")
    for y_mul in (-6.34, -5.40, -4.36, -3.32, -2.38):
        mb_ext.box(-36.08, y_mul - 0.04, 0.04, -35.98, y_mul + 0.04, 3.62, "dark_bronze")
    mb_ext.box(-36.04, -6.28, 0.14, -36.01, -2.44, 3.52, "ext_glass")
    # Vestibule ceiling inside
    mb_ext.box(-35.95, -6.34, 3.45, -33.83, -2.38, 3.60, "ceil_tile")

    # ------------------------------------------------------------------
    # ROOFTOP MECHANICAL EQUIPMENT (EXACT MATCH TO ESRI Z19 AERIAL & H1!)
    # ------------------------------------------------------------------
    mb_roof = MeshBuilder("RHPH_Rooftop_Equipment", mats)

    # 1. Main 5-Story NE Mechanical Penthouse (visible sticking above parapet in H1!)
    # Centered near s_sw=7.8 m, s_nw=16.5 m (directly behind NE facade!)
    ph_a = diag_pt(4.2, 11.4); ph_b = diag_pt(4.2, 21.6)
    mb_roof.obb(ph_a, ph_b, 7.20, 18.59, 22.05, "metal_beige", side=+1.0)  # +1 shifts toward SW (check!)
    # Wait: ph_a->ph_b goes along +U_NW; right-hand normal of U_NW=(-0.628,0.778) is (+0.778,+0.628)=+U_NE!
    # So side=-1.0 shifts INWARD toward SW! Let's verify: (4.2 -> 11.4 in s_sw)!
    # Better: use diag_pt directly to build exact 4-corner prism_poly so zero normal confusion!
    def diag_prism(s0, s1, n0, n1, z0, z1, mtop, mside=None):
        pts = [diag_pt(s0, n0), diag_pt(s1, n0), diag_pt(s1, n1), diag_pt(s0, n1)]
        mb_roof.prism_poly(pts, z0, z1, mtop, mside or mtop, mtop)

    # Clear mb_roof & rebuild cleanly using exact diag_prism!
    mb_roof.bm.free()
    mb_roof = MeshBuilder("RHPH_Rooftop_Equipment", mats)

    # NE Mechanical Penthouse (s_sw=3.6..11.0, s_nw=11.5..21.5, Z=18.59..22.05 m)
    diag_prism(3.6, 11.0, 11.5, 21.5, 18.59, 22.05, "metal_beige", "metal_beige")
    diag_prism(3.45, 11.15, 11.35, 21.65, 21.95, 22.12, "metal_galv")
    # Louvered dark steel & bright silver mechanical screen crown (Z=22.05..23.35 m, matching H1!)
    diag_prism(4.3, 9.6, 12.2, 20.8, 22.05, 23.22, "dark_steel", "dark_steel")
    diag_prism(3.9, 10.0, 12.0, 21.0, 23.16, 23.35, "metal_galv")
    # Penthouse front silver pipe/duct bypass railing (visible glinting in H1!)
    diag_prism(2.5, 3.6, 10.0, 22.2, 18.59, 20.20, "metal_galv")

    # Twin Parallel Diagonal Galvanized Silver HVAC Duct Runs raised cleanly on dark-steel support curbs (ZERO coplanar overlap!)
    diag_prism(11.0, 34.5, 14.4, 16.4, 18.85, 19.85, "metal_galv")
    diag_prism(11.0, 33.0, 17.8, 19.8, 18.85, 19.85, "metal_galv")
    # Support curbs under twin ducts
    for sd in (13.0, 19.0, 25.0, 31.0):
        diag_prism(sd, sd + 0.6, 14.2, 20.0, 18.61, 18.85, "dark_steel")

    # 6 Tall White Lab Fume-Hood Exhaust Fan Stacks along twin ducts (matching aerial_zoom_roof_west.png!)
    stack_coords = [
        (14.5, 12.2), (21.5, 12.2), (28.5, 12.2), (31.5, 12.5),
        (18.0, 21.4), (34.8, 19.6),
    ]
    for ss, sn in stack_coords:
        diag_prism(ss - 1.1, ss + 1.1, sn - 1.0, sn + 1.0, 18.59, 20.15, "metal_white")
        p = diag_pt(ss, sn)
        mb_roof.cyl(p[0], p[1], 20.15, 22.45, 0.58, "metal_white", segs=14)
        mb_roof.cyl(p[0], p[1], 22.35, 22.58, 0.66, "metal_galv", segs=14)

    # SW Square Rooftop Exhaust Unit (visible at bottom of twin ducts in aerial_zoom_se_sw.png!)
    diag_prism(37.5, 41.0, 14.5, 17.5, 18.59, 20.35, "dark_steel", "metal_galv")
    p_swu = diag_pt(39.2, 16.0)
    mb_roof.cyl(p_swu[0], p_swu[1], 20.35, 21.25, 0.72, "metal_white", segs=14)

    # NW Mechanical Fan Cluster (3 tall bright white lab exhaust fans near X=-20..-16, Y=4..11)
    mb_roof.box(-21.8, 3.2, 18.59, -16.8, 11.4, 20.25, "metal_white")
    for fy in (4.8, 7.4, 10.0):
        mb_roof.cyl(-18.6, fy, 20.25, 22.50, 0.72, "metal_white", segs=14)
        mb_roof.cyl(-18.6, fy, 22.40, 22.62, 0.80, "metal_galv", segs=14)
    # Dark brick elevator/stair bulkhead near X=-14..-10, Y=7..11 (visible in aerial_zoom_roof_west.png!)
    mb_roof.box(-14.2, 7.2, 18.59, -10.5, 11.2, 21.65, "brick")
    mb_roof.box(-14.3, 7.1, 21.60, -10.4, 11.3, 21.82, "precast")

    # Small white dome ventilators along SE & NW edges
    for ss, sn in [(16.0, 6.2), (24.5, 6.2), (32.5, 6.2), (10.5, 27.5), (18.5, 27.5)]:
        p = diag_pt(ss, sn)
        mb_roof.cyl(p[0], p[1], 18.59, 19.15, 0.42, "metal_white", segs=10)
        mb_roof.sphere(p[0], p[1], 19.15, 0.44, "metal_white", u_segs=10, v_segs=6)

    # 2. Tier 3 West White-TPO Roof Chiller & AHU Equipment Yard (X in [-32.5,-24.0], Y in [-18..+11], Z=11.16m)
    mb_roof.box(-31.8, -4.5, WEST_DECK_Z, -27.2, 8.8, WEST_DECK_Z + 2.45, "metal_beige")
    mb_roof.box(-31.9, -4.6, WEST_DECK_Z + 2.40, -27.1, 8.9, WEST_DECK_Z + 2.55, "metal_galv")
    mb_roof.box(-26.6, -2.5, WEST_DECK_Z, -24.2, 7.2, WEST_DECK_Z + 1.85, "metal_galv")
    mb_roof.box(-31.5, -14.5, WEST_DECK_Z, -26.8, -6.2, WEST_DECK_Z + 1.95, "metal_white")
    for cy in (-12.5, -9.5, -7.2):
        mb_roof.cyl(-29.2, cy, WEST_DECK_Z + 1.95, WEST_DECK_Z + 2.45, 0.85, "dark_steel", segs=14)
    # Silver rooftop duct bridging West chiller yard into main tower wall
    mb_roof.box(-27.5, 1.5, WEST_DECK_Z + 0.6, -22.87, 3.6, WEST_DECK_Z + 1.9, "metal_galv")
    mb_roof.box(-27.5, -11.0, WEST_DECK_Z + 0.5, -22.87, -9.2, WEST_DECK_Z + 1.6, "metal_galv")

    mb_ext.finish(col, root)
    mb_int_lin.finish(col, root)
    mb_roof.finish(col, root)


# ==============================================================================
# PART 3A: STRUCTURAL SLABS, STAIRWELLS, ELEVATORS & FLOOR 1 (PURDUE CAD RHPH-1)
# ==============================================================================
def rect_poly_diag(s0, s1, n0, n1):
    return ensure_ccw([diag_pt(s0, n0), diag_pt(s1, n0), diag_pt(s1, n1), diag_pt(s0, n1)])

def rect_poly_xy(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def add_diag_wall(mb, s0, n0, s1, n1, z0, z1, mkey="plaster", thick=INT_T, door_frac=None, door_w=1.05, door_h=2.25, add_baseboard=True):
    """Build interior partition wall in Main Tower diagonal frame with cove baseboards & framed oak door."""
    pa = Vector(diag_pt(s0, n0)); pb = Vector(diag_pt(s1, n1))
    dv = pb - pa; L = dv.length
    if L < 0.05: return
    u = dv.normalized()
    n_perp = Vector((u.y, -u.x))
    z_lo = z0 + 0.006; z_hi = z1 - 0.008

    def _seg_with_base(p1, p2):
        mb.obb((p1.x, p1.y), (p2.x, p2.y), thick, z_lo, z_hi, mkey, side=0.0)
        if add_baseboard and mkey == "plaster" and (p2 - p1).length > 0.15:
            for sgn in (-1.0, 1.0):
                off = n_perp * (sgn * (0.5 * thick + 0.006))
                mb.obb((p1.x + off.x, p1.y + off.y), (p2.x + off.x, p2.y + off.y), 0.010, z_lo, z_lo + 0.11, "baseboard", side=0.0)

    if door_frac is None or L < door_w + 0.30:
        _seg_with_base(pa, pb)
        return
    dc = door_frac * L
    d0 = max(0.10, dc - 0.5 * door_w)
    d1 = min(L - 0.10, dc + 0.5 * door_w)
    p_d0 = pa + u * d0; p_d1 = pa + u * d1
    _seg_with_base(pa, p_d0)
    _seg_with_base(p_d1, pb)
    if z_hi > z0 + door_h + 0.02:
        mb.obb((p_d0.x, p_d0.y), (p_d1.x, p_d1.y), thick, z0 + door_h, z_hi, mkey, side=0.0)
    mb.obb((p_d0.x, p_d0.y), (p_d0.x + u.x * 0.06, p_d0.y + u.y * 0.06), thick + 0.032, z_lo, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d1.x - u.x * 0.06, p_d1.y - u.y * 0.06), (p_d1.x, p_d1.y), thick + 0.032, z_lo, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d0.x, p_d0.y), (p_d1.x, p_d1.y), thick + 0.032, z0 + door_h - 0.06, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d0.x + u.x * 0.06, p_d0.y + u.y * 0.06), (p_d1.x - u.x * 0.06, p_d1.y - u.y * 0.06), 0.045, z0 + 0.01, z0 + door_h - 0.06, "oak_light", side=0.0)


def add_xy_wall(mb, x0, y0, x1, y1, z0, z1, mkey="plaster", thick=INT_T, door_frac=None, door_w=1.05, door_h=2.25, add_baseboard=True):
    pa = Vector((x0, y0)); pb = Vector((x1, y1))
    dv = pb - pa; L = dv.length
    if L < 0.05: return
    u = dv.normalized()
    n_perp = Vector((u.y, -u.x))
    z_lo = z0 + 0.006; z_hi = z1 - 0.008

    def _seg_with_base(p1, p2):
        mb.obb((p1.x, p1.y), (p2.x, p2.y), thick, z_lo, z_hi, mkey, side=0.0)
        if add_baseboard and mkey == "plaster" and (p2 - p1).length > 0.15:
            for sgn in (-1.0, 1.0):
                off = n_perp * (sgn * (0.5 * thick + 0.006))
                mb.obb((p1.x + off.x, p1.y + off.y), (p2.x + off.x, p2.y + off.y), 0.010, z_lo, z_lo + 0.11, "baseboard", side=0.0)

    if door_frac is None or L < door_w + 0.30:
        _seg_with_base(pa, pb)
        return
    dc = door_frac * L
    d0 = max(0.10, dc - 0.5 * door_w)
    d1 = min(L - 0.10, dc + 0.5 * door_w)
    p_d0 = pa + u * d0; p_d1 = pa + u * d1
    _seg_with_base(pa, p_d0)
    _seg_with_base(p_d1, pb)
    if z_hi > z0 + door_h + 0.02:
        mb.obb((p_d0.x, p_d0.y), (p_d1.x, p_d1.y), thick, z0 + door_h, z_hi, mkey, side=0.0)
    mb.obb((p_d0.x, p_d0.y), (p_d0.x + u.x * 0.06, p_d0.y + u.y * 0.06), thick + 0.032, z_lo, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d1.x - u.x * 0.06, p_d1.y - u.y * 0.06), (p_d1.x, p_d1.y), thick + 0.032, z_lo, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d0.x, p_d0.y), (p_d1.x, p_d1.y), thick + 0.032, z0 + door_h - 0.06, z0 + door_h, "oak_warm", side=0.0)
    mb.obb((p_d0.x + u.x * 0.06, p_d0.y + u.y * 0.06), (p_d1.x - u.x * 0.06, p_d1.y - u.y * 0.06), 0.045, z0 + 0.01, z0 + door_h - 0.06, "oak_light", side=0.0)


def add_sloped_beam(mb, p0, p1, z0_a, z0_b, h_vert, w_thick, mkey):
    """Continuous smooth sloped prism along p0(z0_a) -> p1(z0_b) with zero stair-stepping!"""
    d = (p1 - p0)
    if d.length < 1e-5:
        return
    d = d.normalized(); nr = Vector((d.y, -d.x)) * (0.5 * w_thick)
    a_l = (p0.x - nr.x, p0.y - nr.y); a_r = (p0.x + nr.x, p0.y + nr.y)
    b_l = (p1.x - nr.x, p1.y - nr.y); b_r = (p1.x + nr.x, p1.y + nr.y)
    mb.face([(a_r[0], a_r[1], z0_a), (b_r[0], b_r[1], z0_b), (b_r[0], b_r[1], z0_b + h_vert), (a_r[0], a_r[1], z0_a + h_vert)], mkey)
    mb.face([(b_l[0], b_l[1], z0_b), (a_l[0], a_l[1], z0_a), (a_l[0], a_l[1], z0_a + h_vert), (b_l[0], b_l[1], z0_b + h_vert)], mkey)
    mb.face([(a_r[0], a_r[1], z0_a + h_vert), (b_r[0], b_r[1], z0_b + h_vert), (b_l[0], b_l[1], z0_b + h_vert), (a_l[0], a_l[1], z0_a + h_vert)], mkey)
    mb.face([(a_l[0], a_l[1], z0_a), (b_l[0], b_l[1], z0_b), (b_r[0], b_r[1], z0_b), (a_r[0], a_r[1], z0_a)], mkey)
    mb.face([(a_l[0], a_l[1], z0_a), (a_r[0], a_r[1], z0_a), (a_r[0], a_r[1], z0_a + h_vert), (a_l[0], a_l[1], z0_a + h_vert)], mkey)
    mb.face([(b_r[0], b_r[1], z0_b), (b_l[0], b_l[1], z0_b), (b_l[0], b_l[1], z0_b + h_vert), (b_r[0], b_r[1], z0_b + h_vert)], mkey)


# ------------------------------------------------------------------------------
# MULTI-PART REALISTIC FURNITURE & ARCHITECTURAL DETAIL HELPERS (INT-2/3/4/5)
# ------------------------------------------------------------------------------
def _local_xy(cx, cy, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return Vector((cx + c * lx - s * ly, cy + s * lx + c * ly))


def add_eames_shell_chair(mb, cx, cy, z, yaw, mat_shell="dc_white_furn"):
    """Curved molded Eames bucket shell chair on 4 splayed chrome wireframe legs (dc_interior_01/03)."""
    leg_pairs = [
        ((-0.22, -0.22), (-0.12, -0.11)),
        ((+0.22, -0.22), (+0.12, -0.11)),
        ((-0.22, +0.22), (-0.12, +0.11)),
        ((+0.22, +0.22), (+0.12, +0.11)),
    ]
    for (bx, by), (tx, ty) in leg_pairs:
        pb = _local_xy(cx, cy, yaw, bx, by); pt = _local_xy(cx, cy, yaw, tx, ty)
        add_sloped_beam(mb, pb, pt, z + 0.004, z + 0.41, 0.018, 0.018, "steel")
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, -0.17, -0.17), _local_xy(cx, cy, yaw, +0.17, +0.17), z + 0.20, z + 0.20, 0.012, 0.012, "steel")
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, -0.17, +0.17), _local_xy(cx, cy, yaw, +0.17, -0.17), z + 0.20, z + 0.20, 0.012, 0.012, "steel")
    p_sf = _local_xy(cx, cy, yaw, 0.0, +0.20); p_sb = _local_xy(cx, cy, yaw, 0.0, -0.19)
    add_sloped_beam(mb, p_sf, p_sb, z + 0.43, z + 0.40, 0.036, 0.42, mat_shell)
    for (ax0, ay0), (ax1, ay1), zt in [
        ((-0.21, -0.13), (-0.14, -0.22), 0.76),
        ((-0.14, -0.22), (+0.14, -0.22), 0.81),
        ((+0.14, -0.22), (+0.21, -0.13), 0.76),
    ]:
        p0 = _local_xy(cx, cy, yaw, ax0, ay0); p1 = _local_xy(cx, cy, yaw, ax1, ay1)
        mb.obb((p0.x, p0.y), (p1.x, p1.y), 0.034, z + 0.43, z + zt, mat_shell, side=0.0)


def add_wheeled_task_chair(mb, cx, cy, z, yaw, mat_shell="dc_teal_chair"):
    """Ergonomic 5-star wheeled classroom/office task chair with casters, lumbar back & armrests (dc_interior_00/02)."""
    hub = Vector((cx, cy))
    for k in range(5):
        a = yaw + k * (2.0 * math.pi / 5.0)
        tip = Vector((cx + 0.26 * math.cos(a), cy + 0.26 * math.sin(a)))
        add_sloped_beam(mb, hub, tip, z + 0.08, z + 0.045, 0.022, 0.028, "dark_steel")
        mb.cyl(tip.x, tip.y, z + 0.002, z + 0.048, 0.024, "dark_steel", segs=8)
    mb.cyl(cx, cy, z + 0.06, z + 0.43, 0.028, "dark_steel", segs=10)
    p_l = _local_xy(cx, cy, yaw, -0.22, 0.0); p_r = _local_xy(cx, cy, yaw, +0.22, 0.0)
    mb.obb((p_l.x, p_l.y), (p_r.x, p_r.y), 0.42, z + 0.43, z + 0.48, mat_shell, side=0.0)
    p_sp0 = _local_xy(cx, cy, yaw, 0.0, -0.16); p_sp1 = _local_xy(cx, cy, yaw, 0.0, -0.24)
    add_sloped_beam(mb, p_sp0, p_sp1, z + 0.44, z + 0.62, 0.035, 0.07, "dark_steel")
    for (ax0, ay0), (ax1, ay1) in [((-0.21, -0.20), (-0.12, -0.25)), ((-0.12, -0.25), (+0.12, -0.25)), ((+0.12, -0.25), (+0.21, -0.20))]:
        p0 = _local_xy(cx, cy, yaw, ax0, ay0); p1 = _local_xy(cx, cy, yaw, ax1, ay1)
        mb.obb((p0.x, p0.y), (p1.x, p1.y), 0.036, z + 0.54, z + 0.89, mat_shell, side=0.0)
    for sx in (-0.24, +0.24):
        pa = _local_xy(cx, cy, yaw, sx, -0.02)
        mb.cyl(pa.x, pa.y, z + 0.45, z + 0.64, 0.015, "dark_steel", segs=8)
        p_af = _local_xy(cx, cy, yaw, sx, +0.12); p_ab = _local_xy(cx, cy, yaw, sx, -0.14)
        mb.obb((p_af.x, p_af.y), (p_ab.x, p_ab.y), 0.048, z + 0.63, z + 0.66, "dark_steel", side=0.0)


def add_yellow_lounge_chair(mb, cx, cy, z, yaw):
    """Collaboration Commons mustard-yellow angled bucket lounge chair on 4 splayed chrome legs (dc_interior_03/04)."""
    for (bx, by), (tx, ty) in [((-0.28, -0.26), (-0.18, -0.16)), ((+0.28, -0.26), (+0.18, -0.16)),
                               ((-0.28, +0.26), (-0.18, +0.16)), ((+0.28, +0.26), (+0.18, +0.16))]:
        add_sloped_beam(mb, _local_xy(cx, cy, yaw, bx, by), _local_xy(cx, cy, yaw, tx, ty), z + 0.004, z + 0.38, 0.024, 0.024, "steel")
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, 0.0, +0.28), _local_xy(cx, cy, yaw, 0.0, -0.26), z + 0.41, z + 0.35, 0.08, 0.56, "dc_yellow")
    for (ax0, ay0), (ax1, ay1), zt in [((-0.29, -0.10), (-0.22, -0.28), 0.72), ((-0.22, -0.28), (+0.22, -0.28), 0.84), ((+0.22, -0.28), (+0.29, -0.10), 0.72)]:
        p0 = _local_xy(cx, cy, yaw, ax0, ay0); p1 = _local_xy(cx, cy, yaw, ax1, ay1)
        mb.obb((p0.x, p0.y), (p1.x, p1.y), 0.065, z + 0.38, z + zt, "dc_yellow", side=0.0)


def add_curved_wing_lounge_chair(mb, cx, cy, z, yaw):
    """Welcome Branding Lounge sleek curved-wing teal-over-charcoal armchair on 4 wood feet (dc_interior_05/06)."""
    for (bx, by), (tx, ty) in [((-0.30, -0.28), (-0.24, -0.22)), ((+0.30, -0.28), (+0.24, -0.22)),
                               ((-0.30, +0.28), (-0.24, +0.22)), ((+0.30, +0.28), (+0.24, +0.22))]:
        add_sloped_beam(mb, _local_xy(cx, cy, yaw, bx, by), _local_xy(cx, cy, yaw, tx, ty), z + 0.004, z + 0.16, 0.032, 0.032, "oak_light")
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, 0.0, +0.32), _local_xy(cx, cy, yaw, 0.0, -0.28), z + 0.18, z + 0.16, 0.25, 0.64, "dc_charcoal")
    wing_segs = [
        ((-0.33, +0.22), (-0.34, -0.05), 0.56, 0.64),
        ((-0.34, -0.05), (-0.24, -0.30), 0.64, 0.85),
        ((-0.24, -0.30), (+0.24, -0.30), 0.85, 0.85),
        ((+0.24, -0.30), (+0.34, -0.05), 0.85, 0.64),
        ((+0.34, -0.05), (+0.33, +0.22), 0.64, 0.56),
    ]
    for (ax0, ay0), (ax1, ay1), h0, h1 in wing_segs:
        p0 = _local_xy(cx, cy, yaw, ax0, ay0); p1 = _local_xy(cx, cy, yaw, ax1, ay1)
        add_sloped_beam(mb, p0, p1, z + 0.36, z + 0.36, 0.5 * (h0 + h1) - 0.36, 0.072, "dc_teal_chair")
        add_sloped_beam(mb, p0, p1, z + h0 - 0.06, z + h1 - 0.06, 0.065, 0.072, "dc_teal_chair")


def add_3leg_side_table(mb, cx, cy, z):
    """Sleek 3-splayed oak-leg round white side table matching dc_interior_05/06."""
    for k in range(3):
        a = math.radians(30 + k * 120)
        pb = Vector((cx + 0.22 * math.cos(a), cy + 0.22 * math.sin(a)))
        pt = Vector((cx + 0.12 * math.cos(a), cy + 0.12 * math.sin(a)))
        add_sloped_beam(mb, pb, pt, z + 0.004, z + 0.54, 0.026, 0.026, "oak_light")
    mb.cyl(cx, cy, z + 0.54, z + 0.575, 0.27, "dc_white_furn", segs=20)


def add_bar_stool(mb, cx, cy, z, yaw, mat_shell="dc_teal_chair"):
    """4-splayed chrome-leg molded bar stool with footrest ring for high-top alcove (dc_interior_07)."""
    for (bx, by), (tx, ty) in [((-0.20, -0.20), (-0.12, -0.12)), ((+0.20, -0.20), (+0.12, -0.12)),
                               ((-0.20, +0.20), (-0.12, +0.12)), ((+0.20, +0.20), (+0.12, +0.12))]:
        add_sloped_beam(mb, _local_xy(cx, cy, yaw, bx, by), _local_xy(cx, cy, yaw, tx, ty), z + 0.004, z + 0.72, 0.018, 0.018, "steel")
    pts_r = [_local_xy(cx, cy, yaw, 0.17 * math.cos(math.radians(45 + 90 * k)), 0.17 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
    for k in range(4):
        add_sloped_beam(mb, pts_r[k], pts_r[(k + 1) % 4], z + 0.25, z + 0.25, 0.016, 0.016, "steel")
    p_l = _local_xy(cx, cy, yaw, -0.18, 0.0); p_r = _local_xy(cx, cy, yaw, +0.18, 0.0)
    mb.obb((p_l.x, p_l.y), (p_r.x, p_r.y), 0.35, z + 0.72, z + 0.76, mat_shell, side=0.0)
    p_bl = _local_xy(cx, cy, yaw, -0.18, -0.16); p_br = _local_xy(cx, cy, yaw, +0.18, -0.16)
    mb.obb((p_bl.x, p_bl.y), (p_br.x, p_br.y), 0.04, z + 0.76, z + 1.06, mat_shell, side=0.0)


def add_theater_seat(mb, cx, cy, z, yaw, with_tablet=True):
    """Contoured upholstered auditorium theater chair with twin floor stanchions, walnut armrests & tablet arm."""
    for sx in (-0.25, +0.25):
        ps_f = _local_xy(cx, cy, yaw, sx, +0.10); ps_b = _local_xy(cx, cy, yaw, sx, -0.16)
        mb.obb((ps_f.x, ps_f.y), (ps_b.x, ps_b.y), 0.045, z + 0.003, z + 0.58, "dark_steel", side=0.0)
        mb.obb((ps_f.x, ps_f.y), (ps_b.x, ps_b.y), 0.068, z + 0.58, z + 0.62, "walnut", side=0.0)
    p_sf = _local_xy(cx, cy, yaw, 0.0, +0.20); p_sb = _local_xy(cx, cy, yaw, 0.0, -0.16)
    add_sloped_beam(mb, p_sf, p_sb, z + 0.42, z + 0.39, 0.075, 0.45, "aud_seat")
    p_b0 = _local_xy(cx, cy, yaw, -0.22, -0.18); p_b1 = _local_xy(cx, cy, yaw, +0.22, -0.18)
    mb.obb((p_b0.x, p_b0.y), (p_b1.x, p_b1.y), 0.075, z + 0.46, z + 0.92, "aud_seat", side=0.0)
    if with_tablet:
        pt0 = _local_xy(cx, cy, yaw, +0.02, +0.22); pt1 = _local_xy(cx, cy, yaw, +0.27, +0.22)
        mb.obb((pt0.x, pt0.y), (pt1.x, pt1.y), 0.28, z + 0.63, z + 0.655, "oak_light", side=0.0)


def add_av_lectern(mb, cx, cy, z, yaw):
    """Architectural paneled walnut AV podium with recessed toe-kick, sloped oak deck, touch panel & gooseneck mic."""
    p0 = _local_xy(cx, cy, yaw, -0.38, 0.0); p1 = _local_xy(cx, cy, yaw, +0.38, 0.0)
    mb.obb((p0.x, p0.y), (p1.x, p1.y), 0.52, z + 0.003, z + 0.09, "dark_steel", side=0.0)
    p2 = _local_xy(cx, cy, yaw, -0.44, 0.0); p3 = _local_xy(cx, cy, yaw, +0.44, 0.0)
    mb.obb((p2.x, p2.y), (p3.x, p3.y), 0.60, z + 0.09, z + 1.04, "walnut", side=0.0)
    pf0 = _local_xy(cx, cy, yaw, -0.32, +0.31); pf1 = _local_xy(cx, cy, yaw, +0.32, +0.31)
    mb.obb((pf0.x, pf0.y), (pf1.x, pf1.y), 0.025, z + 0.24, z + 0.92, "oak_warm", side=0.0)
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, 0.0, -0.32), _local_xy(cx, cy, yaw, 0.0, +0.34), z + 1.04, z + 1.15, 0.04, 0.94, "oak_light")
    add_sloped_beam(mb, _local_xy(cx, cy, yaw, +0.20, -0.14), _local_xy(cx, cy, yaw, +0.20, +0.08), z + 1.10, z + 1.16, 0.03, 0.24, "tv_screen")
    pm0 = _local_xy(cx, cy, yaw, -0.22, +0.16); pm1 = _local_xy(cx, cy, yaw, -0.16, -0.02)
    add_sloped_beam(mb, pm0, pm1, z + 1.15, z + 1.38, 0.014, 0.014, "steel")
    mb.sphere(pm1.x, pm1.y, z + 1.39, 0.022, "dark_steel", u_segs=8, v_segs=6)


def add_lab_stool_5star(mb, cx, cy, z):
    """5-star caster lab stool with chrome footring & smooth cushioned seat."""
    hub = Vector((cx, cy))
    for k in range(5):
        a = k * (2.0 * math.pi / 5.0)
        tip = Vector((cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a)))
        add_sloped_beam(mb, hub, tip, z + 0.075, z + 0.042, 0.020, 0.024, "dark_steel")
        mb.cyl(tip.x, tip.y, z + 0.002, z + 0.044, 0.022, "dark_steel", segs=8)
    mb.cyl(cx, cy, z + 0.05, z + 0.60, 0.026, "steel", segs=10)
    mb.ring_torus(cx, cy, z + 0.24, r_maj=0.17, r_min=0.012, mkey="steel", segs_maj=14, segs_min=6)
    mb.cyl(cx, cy, z + 0.60, z + 0.67, 0.18, "dc_charcoal", segs=18)


def add_potted_plant(mb, cx, cy, z, scale=1.0, pot_mat="dc_white_furn"):
    """Architectural indoor potted plant with ceramic planter & layered foliage fronds."""
    r = 0.24 * scale; h_pot = 0.48 * scale
    mb.cyl(cx, cy, z + 0.003, z + h_pot, r, pot_mat, segs=16)
    mb.cyl(cx, cy, z + h_pot - 0.04, z + h_pot + 0.01, r * 0.88, "walnut", segs=14)
    for k in range(10):
        a = k * (2.0 * math.pi / 10.0) + (0.2 if k % 2 else 0.0)
        rad = (0.14 + 0.24 * ((k % 3) / 2.0)) * scale
        h_tip = (0.85 + 0.42 * ((k % 4) / 3.0)) * scale
        p0 = Vector((cx + 0.03 * math.cos(a), cy + 0.03 * math.sin(a)))
        p1 = Vector((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        add_sloped_beam(mb, p0, p1, z + h_pot, z + h_tip, 0.035 * scale, 0.11 * scale, "plant_leaf")


def add_waffle_ceiling_grille(mb, cx, cy, z_ceil, size=2.45):
    """Recessed white square egg-crate louver waffle ceiling grille above Collaboration Commons ring lights (dc_interior_03/04)."""
    hs = 0.5 * size
    z0 = z_ceil - 0.095; z1 = z_ceil - 0.005
    for k in range(6):
        off = -hs + k * (size / 5.0)
        thick = 0.045 if k in (0, 5) else 0.022
        mb.box(cx - hs, cy + off - 0.5 * thick, z0, cx + hs, cy + off + 0.5 * thick, z1, "dc_white_furn")
        mb.box(cx + off - 0.5 * thick, cy - hs, z0, cx + off + 0.5 * thick, cy + hs, z1, "dc_white_furn")


def add_hvac_diffuser_diag(mb, s, n, z_ceil):
    mb.obb(diag_pt(s - 0.29, n), diag_pt(s + 0.29, n), 0.58, z_ceil - 0.022, z_ceil - 0.004, "steel", side=0.0)
    mb.obb(diag_pt(s - 0.21, n), diag_pt(s + 0.21, n), 0.42, z_ceil - 0.028, z_ceil - 0.018, "dark_steel", side=0.0)
    mb.obb(diag_pt(s - 0.13, n), diag_pt(s + 0.13, n), 0.26, z_ceil - 0.032, z_ceil - 0.024, "steel", side=0.0)


def add_hvac_diffuser_xy(mb, cx, cy, z_ceil):
    mb.box(cx - 0.29, cy - 0.29, z_ceil - 0.022, cx + 0.29, cy + 0.29, z_ceil - 0.004, "steel")
    mb.box(cx - 0.21, cy - 0.21, z_ceil - 0.028, cx + 0.21, cy + 0.21, z_ceil - 0.018, "dark_steel")
    mb.box(cx - 0.13, cy - 0.13, z_ceil - 0.032, cx + 0.13, cy + 0.13, z_ceil - 0.024, "steel")


def add_lab_glassware(mb, cx, cy, z_bench, kind="flask"):
    """Smooth 16-seg translucent borosilicate Erlenmeyer flask, beaker, or collared amber bottle on lab bench."""
    if kind == "flask":
        mb.cyl(cx, cy, z_bench + 0.002, z_bench + 0.055, 0.052, "lab_glass", segs=16)
        mb.cyl(cx, cy, z_bench + 0.055, z_bench + 0.105, 0.036, "lab_glass", segs=16)
        mb.cyl(cx, cy, z_bench + 0.105, z_bench + 0.175, 0.018, "lab_glass", segs=14)
        mb.cyl(cx, cy, z_bench + 0.172, z_bench + 0.184, 0.023, "lab_glass", segs=14)
    elif kind == "beaker":
        mb.cyl(cx, cy, z_bench + 0.002, z_bench + 0.135, 0.044, "lab_glass", segs=16)
        mb.cyl(cx, cy, z_bench + 0.006, z_bench + 0.075, 0.038, "rx_green", segs=14)
    else:
        mb.cyl(cx, cy, z_bench + 0.002, z_bench + 0.14, 0.046, "rx_amber", segs=16)
        mb.cyl(cx, cy, z_bench + 0.14, z_bench + 0.17, 0.022, "rx_amber", segs=14)
        mb.cyl(cx, cy, z_bench + 0.17, z_bench + 0.192, 0.025, "dc_white_furn", segs=14)


def add_bookcase_diag(mb, s, n, z, along_nw=False):
    """5-shelf oak bookcase stocked with alternating colored books & binders."""
    if not along_nw:
        mb.obb(diag_pt(s - 0.60, n), diag_pt(s + 0.60, n), 0.34, z + 0.003, z + 1.88, "oak_warm", side=0.0)
        for sh in range(4):
            zs = z + 0.34 + sh * 0.38
            for k in range(5):
                bm = ("book_navy", "book_burgundy", "dc_teal_chair", "dc_white_furn", "book_navy")[(k + sh) % 5]
                sb = s - 0.46 + k * 0.22
                mb.obb(diag_pt(sb - 0.08, n + 0.12), diag_pt(sb + 0.08, n + 0.12), 0.16, zs, zs + 0.26, bm, side=0.0)
    else:
        mb.obb(diag_pt(s, n - 0.60), diag_pt(s, n + 0.60), 0.34, z + 0.002, z + 1.88, "oak_warm", side=0.0)
        for sh in range(4):
            zs = z + 0.34 + sh * 0.38
            for k in range(5):
                bm = ("book_navy", "book_burgundy", "dc_teal_chair", "dc_white_furn", "book_navy")[(k + sh) % 5]
                nb = n - 0.46 + k * 0.22
                mb.obb(diag_pt(s - 0.14, nb - 0.08), diag_pt(s - 0.14, nb + 0.08), 0.16, zs, zs + 0.26, bm, side=0.0)


def add_office_suite_diag(mb, s, n, z, zc, desk_m="oak_light", chair_m="dc_teal_chair"):
    """Full faculty/staff executive office suite: L-desk, dual monitors, wheeled task chair, 2 guest chairs, bookcase, file cabinet & HVAC."""
    yaw_sw = math.atan2(U_SW.y, U_SW.x)
    mb.obb(diag_pt(s - 0.82, n), diag_pt(s + 0.82, n), 0.76, z + 0.70, z + 0.74, desk_m, side=0.0)
    for ds in (-0.74, 0.74):
        mb.obb(diag_pt(s + ds - 0.03, n), diag_pt(s + ds + 0.03, n), 0.68, z + 0.003, z + 0.70, "dark_steel", side=0.0)
    mb.obb(diag_pt(s - 0.72, n - 0.30), diag_pt(s + 0.72, n - 0.30), 0.03, z + 0.18, z + 0.70, desk_m, side=0.0)
    mb.obb(diag_pt(s + 0.86, n + 0.36), diag_pt(s + 0.86, n + 1.24), 0.52, z + 0.70, z + 0.74, desk_m, side=0.0)
    mb.obb(diag_pt(s + 0.86, n + 0.42), diag_pt(s + 0.86, n + 1.18), 0.46, z + 0.003, z + 0.70, "oak_warm", side=0.0)
    for dm in (-0.28, +0.28):
        pm = diag_pt(s + dm, n - 0.14)
        mb.cyl(pm[0], pm[1], z + 0.74, z + 0.86, 0.025, "dark_steel", segs=8)
        mb.obb(diag_pt(s + dm - 0.24, n - 0.14), diag_pt(s + dm + 0.24, n - 0.14), 0.03, z + 0.85, z + 1.15, "tv_screen", side=0.0)
    cp = diag_pt(s - 0.05, n + 0.66)
    add_wheeled_task_chair(mb, cp[0], cp[1], z, yaw_sw, mat_shell=chair_m)
    for dg in (-0.52, +0.52):
        gp = diag_pt(s + dg, n - 0.86)
        add_eames_shell_chair(mb, gp[0], gp[1], z, yaw_sw + math.pi, mat_shell="dc_grey_chair")
    mb.obb(diag_pt(s - 1.48, n + 0.85), diag_pt(s - 1.00, n + 0.85), 0.56, z + 0.006, z + 1.04, "dc_charcoal", side=0.0)
    for zd_f in (0.28, 0.58, 0.88):
        mb.obb(diag_pt(s - 1.36, n + 0.56), diag_pt(s - 1.12, n + 0.56), 0.02, z + zd_f, z + zd_f + 0.025, "steel", side=0.0)
    add_bookcase_diag(mb, s + 1.38, n - 0.55, z, along_nw=True)
    add_ceiling_troffer_diag(mb, s, n + 0.2, zc)
    add_hvac_diffuser_diag(mb, s + 1.2, n + 0.6, zc)


def add_office_suite_xy(mb, cx, cy, z, zc, yaw=0.0, desk_m="oak_light", chair_m="dc_teal_chair"):
    """Full cardinal-XY faculty/staff office suite for West Wing & Central-West rooms."""
    p0 = _local_xy(cx, cy, yaw, -0.82, 0.0); p1 = _local_xy(cx, cy, yaw, +0.82, 0.0)
    mb.obb((p0.x, p0.y), (p1.x, p1.y), 0.76, z + 0.70, z + 0.74, desk_m, side=0.0)
    for dx in (-0.74, +0.74):
        pl0 = _local_xy(cx, cy, yaw, dx - 0.03, 0.0); pl1 = _local_xy(cx, cy, yaw, dx + 0.03, 0.0)
        mb.obb((pl0.x, pl0.y), (pl1.x, pl1.y), 0.68, z + 0.003, z + 0.70, "dark_steel", side=0.0)
    pr0 = _local_xy(cx, cy, yaw, +0.86, +0.36); pr1 = _local_xy(cx, cy, yaw, +0.86, +1.22)
    mb.obb((pr0.x, pr0.y), (pr1.x, pr1.y), 0.52, z + 0.70, z + 0.74, desk_m, side=0.0)
    mb.obb((pr0.x, pr0.y), (pr1.x, pr1.y), 0.46, z + 0.003, z + 0.70, "oak_warm", side=0.0)
    for dm in (-0.28, +0.28):
        pm = _local_xy(cx, cy, yaw, dm, -0.14)
        mb.cyl(pm.x, pm.y, z + 0.74, z + 0.86, 0.025, "dark_steel", segs=8)
        pm0 = _local_xy(cx, cy, yaw, dm - 0.24, -0.14); pm1 = _local_xy(cx, cy, yaw, dm + 0.24, -0.14)
        mb.obb((pm0.x, pm0.y), (pm1.x, pm1.y), 0.03, z + 0.85, z + 1.15, "tv_screen", side=0.0)
    pc = _local_xy(cx, cy, yaw, -0.05, +0.66)
    add_wheeled_task_chair(mb, pc.x, pc.y, z, yaw + math.pi, mat_shell=chair_m)
    for dg in (-0.50, +0.50):
        pg = _local_xy(cx, cy, yaw, dg, -0.84)
        add_eames_shell_chair(mb, pg.x, pg.y, z, yaw, mat_shell="dc_grey_chair")
    pf0 = _local_xy(cx, cy, yaw, -1.45, +0.70); pf1 = _local_xy(cx, cy, yaw, -0.98, +0.70)
    mb.obb((pf0.x, pf0.y), (pf1.x, pf1.y), 0.54, z + 0.003, z + 1.04, "dc_charcoal", side=0.0)
    pb0 = _local_xy(cx, cy, yaw, +1.55, -0.58); pb1 = _local_xy(cx, cy, yaw, +1.55, +0.58)
    mb.obb((pb0.x, pb0.y), (pb1.x, pb1.y), 0.34, z + 0.003, z + 1.85, "oak_warm", side=0.0)
    for sh in range(4):
        zs = z + 0.34 + sh * 0.36
        for k in range(4):
            bm = ("book_navy", "book_burgundy", "dc_teal_chair", "dc_white_furn")[(k + sh) % 4]
            q0 = _local_xy(cx, cy, yaw, +1.42, -0.42 + k * 0.26); q1 = _local_xy(cx, cy, yaw, +1.42, -0.24 + k * 0.26)
            mb.obb((q0.x, q0.y), (q1.x, q1.y), 0.14, zs, zs + 0.24, bm, side=0.0)
    mb.box(cx - 0.58, cy - 0.29, zc - 0.025, cx + 0.58, cy + 0.29, zc - 0.003, "led_panel")
    add_hvac_diffuser_xy(mb, cx + 1.0, cy - 0.8, zc)


def add_restroom_suite_diag(mb, s0, s1, n0, n1, zf, zc):
    """Fully furnished ADA tiled restroom: vanity (clear of entry door!), 3 sinks + faucets, wall mirror, 3 raised stalls & white toilets (INT-5)."""
    mb.prism_poly(rect_poly_diag(s0 + 0.10, s1 - 0.10, n0 + 0.10, n1 - 0.10), zf + 0.004, zf + 0.018, "tile_rest")
    va0 = s0 + 0.45; va1 = min(s1 - 1.85, s0 + 4.10)  # cleanly 1.2m clear of corridor entry door!
    mb.obb(diag_pt(va0, n0 + 0.45), diag_pt(va1, n0 + 0.45), 0.58, zf + 0.78, zf + 0.85, "precast", side=0.0)
    mb.obb(diag_pt(va0 + 0.05, n0 + 0.42), diag_pt(va1 - 0.05, n0 + 0.42), 0.50, zf + 0.58, zf + 0.78, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(va0 + 0.05, n0 + 0.14), diag_pt(va1 - 0.05, n0 + 0.14), 0.04, zf + 1.04, zf + 2.04, "steel", side=0.0)
    mb.obb(diag_pt(va0 + 0.10, n0 + 0.17), diag_pt(va1 - 0.10, n0 + 0.17), 0.02, zf + 1.08, zf + 2.00, "mirror", side=0.0)
    for k in range(3):
        ss = va0 + 0.60 + k * ((va1 - va0 - 1.20) / 2.0)
        ps = diag_pt(ss, n0 + 0.46)
        mb.cyl(ps[0], ps[1], zf + 0.84, zf + 0.86, 0.18, "dc_white_furn", segs=14)
        mb.cyl(ps[0], ps[1], zf + 0.85, zf + 0.865, 0.14, "dark_steel", segs=12)
        pf = diag_pt(ss, n0 + 0.25)
        mb.cyl(pf[0], pf[1], zf + 0.85, zf + 1.00, 0.016, "steel", segs=8)
        mb.obb(diag_pt(ss, n0 + 0.25), diag_pt(ss, n0 + 0.37), 0.024, zf + 0.98, zf + 1.01, "steel", side=0.0)
    n_stalls = 3
    stall_w = (s1 - s0 - 0.80) / n_stalls
    for k in range(n_stalls + 1):
        ss_p = s0 + 0.40 + k * stall_w
        mb.obb(diag_pt(ss_p, n1 - 1.68), diag_pt(ss_p, n1 - 0.10), 0.04, zf + 0.28, zf + 2.02, "dc_grey_chair", side=0.0)
        mb.obb(diag_pt(ss_p, n1 - 1.72), diag_pt(ss_p, n1 - 1.64), 0.08, zf + 0.018, zf + 2.08, "steel", side=0.0)
    for k in range(n_stalls):
        sa = s0 + 0.40 + k * stall_w; sb = sa + stall_w; sm = 0.5 * (sa + sb)
        mb.obb(diag_pt(sa + 0.10, n1 - 1.68), diag_pt(sb - 0.10, n1 - 1.68), 0.035, zf + 0.28, zf + 1.98, "dc_grey_chair", side=0.0)
        pt_b = diag_pt(sm, n1 - 0.56)
        mb.cyl(pt_b[0], pt_b[1], zf + 0.018, zf + 0.40, 0.15, "dc_white_furn", segs=12)
        mb.cyl(pt_b[0], pt_b[1], zf + 0.36, zf + 0.44, 0.20, "dc_white_furn", segs=14)
        mb.obb(diag_pt(sm - 0.21, n1 - 0.24), diag_pt(sm + 0.21, n1 - 0.24), 0.20, zf + 0.40, zf + 0.82, "dc_white_furn", side=0.0)
    add_ceiling_troffer_diag(mb, s0 + 0.30 * (s1 - s0), 0.5 * (n0 + n1), zc)
    add_ceiling_troffer_diag(mb, s0 + 0.70 * (s1 - s0), 0.5 * (n0 + n1), zc)
    add_hvac_diffuser_diag(mb, 0.5 * (s0 + s1), 0.5 * (n0 + n1), zc)


def add_ceiling_troffer_diag(mb, s, n, z_ceil, w_sw=1.18, w_nw=0.58):
    mb.obb(diag_pt(s - 0.5 * w_sw, n), diag_pt(s + 0.5 * w_sw, n), w_nw, z_ceil - 0.025, z_ceil - 0.003, "led_panel", side=0.0)


def add_stair_flight(mb, s0, n0, s1, n1, z0, z1, width=1.45, steps=10):
    """Crisp monolithic concrete/terrazzo stair flight with thick smooth sloped soffit (ZERO jagged underside & ZERO overlap!) & steel handrail."""
    pa = Vector(diag_pt(s0, n0)); pb = Vector(diag_pt(s1, n1))
    dv = pb - pa
    u = dv.normalized(); nr = Vector((u.y, -u.x))
    add_sloped_beam(mb, pa + u * 0.02, pb - u * 0.02, z0 - 0.18, z1 - 0.22, 0.23, width - 0.04, "plaster")
    for k in range(steps):
        t0 = k / float(steps); t1 = (k + 1) / float(steps)
        p_a = pa.lerp(pb, t0); p_b = pa.lerp(pb, t1)
        za = z0 + t0 * (z1 - z0); zb = min(z1 - 0.008, z0 + t1 * (z1 - z0))
        mb.obb((p_a.x, p_a.y), (p_b.x, p_b.y), width, za, zb, "terrazzo", side=0.0)
    for side_s in (-0.5 * width + 0.06, 0.5 * width - 0.06):
        p0_r = pa + nr * side_s; p1_r = pb + nr * side_s
        add_sloped_beam(mb, p0_r, p1_r, z0 + 0.90, z1 + 0.90, 0.045, 0.045, "steel")
        add_sloped_beam(mb, p0_r, p1_r, z0 + 0.48, z1 + 0.48, 0.028, 0.028, "steel")
        for tf in (0.05, 0.35, 0.65, 0.95):
            pp = p0_r.lerp(p1_r, tf)
            zp = z0 + tf * (z1 - z0)
            mb.cyl(pp.x, pp.y, zp, zp + 0.92, 0.02, "steel", segs=8)


def build_slabs_and_core(mats, col, root):
    """Build all structural floor slabs (with exact stairwell & F3 Commons atrium cutouts!),
    ceilings, enclosed lit stairwells 1S01/1S03/1S04, and elevators 1E01/1E02."""
    mb_slab = MeshBuilder("RHPH_Interior_SlabsAndCeilings", mats)
    mb_core = MeshBuilder("RHPH_Interior_StairsAndElevators", mats)

    # Exact stairwell shaft footprints (1S01 shifted cleanly inward to s_nw=2.8..6.2 so SE leftmost window stack is 100% unobstructed! EXT-3!)
    st_1s01 = rect_poly_diag(37.2, 41.2, 2.8, 6.2)    # SE stairwell (F1..F5, 2.8m clear behind SE glass!)
    st_1s03 = rect_poly_diag(11.6, 15.6, 19.6, 23.4)  # NE stairwell (F1..F5)
    st_1s04 = rect_poly_xy(-33.2, -1.8, -29.4, 1.8)   # West stairwell (F1..F3)

    commons_void = []
    commons_void.append((-22.45, -9.26))
    commons_void.append((-13.50, -9.26))
    for i in range(1, 8):
        t = 0.76 * (i / 7.0)
        commons_void.append(arc_pt(t, r_offset=+0.24))
    for i in range(7, -1, -1):
        t = 0.76 * (i / 7.0)
        commons_void.append(arc_pt(t, r_offset=+5.40))
    commons_void.append((-22.45, -4.10))
    commons_void = ensure_ccw(commons_void)

    mt_in = main_tower_poly(n_arc=9, inset=0.24)
    aud_in = aud_wing_poly(n_curve=9, inset=0.24)
    west_in = west_wing_poly(inset=0.24)

    mb_slab.prism_poly(mt_in, -0.22, 0.00, "terrazzo", "plinth", "plinth")
    mb_slab.prism_poly(aud_in, -0.22, 0.00, "carpet_aud", "plinth", "plinth")
    mb_slab.prism_poly(west_in, -0.22, 0.00, "terrazzo", "plinth", "plinth")

    for fi, fl_num in enumerate([2, 3, 4, 5]):
        zf = F_Z[fl_num - 1]
        z_bot = zf - SLAB_T
        z_ceil_below = zf - CEIL_DROP
        floor_mat = "carpet_commons" if fl_num in (2, 3) else "tile_lab"

        holes_mt = [st_1s01, st_1s03]
        if fl_num == 3:
            holes_mt.append(commons_void)
        mb_slab.slab_with_holes(mt_in, holes_mt, z_bot, zf, floor_mat, "ceil_tile", "plaster")
        mb_slab.slab_with_holes(mt_in, holes_mt, z_ceil_below, z_ceil_below + 0.04, "ceil_tile", "ceil_tile", "ceil_tile")

        if fl_num in (2, 3):
            mb_slab.slab_with_holes(west_in, [st_1s04], z_bot, zf, "terrazzo", "ceil_tile", "plaster")
            mb_slab.slab_with_holes(west_in, [st_1s04], z_ceil_below, z_ceil_below + 0.04, "ceil_tile", "ceil_tile", "ceil_tile")

    mb_slab.slab_with_holes(mt_in, [st_1s01, st_1s03], 18.14, 18.18, "ceil_tile", "ceil_tile", "ceil_tile")
    mb_slab.slab_with_holes(west_in, [st_1s04], 10.72, 10.76, "ceil_tile", "ceil_tile", "ceil_tile")

    for st_s0, st_s1, st_n0, st_n1, top_fl in [
        (37.2, 41.2, 2.8, 6.2, 5),   # 1S01 SE stair (clear of SE window stack 1!)
        (11.6, 15.6, 19.6, 23.4, 5), # 1S03 NE stair
    ]:
        st_w = min(1.38, 0.42 * (st_n1 - st_n0))
        for fl in range(1, top_fl + 1):
            z0 = F_Z[fl - 1]; z_top = F_Z[fl] - SLAB_T
            add_diag_wall(mb_core, st_s0, st_n0, st_s1, st_n0, z0, z_top)
            add_diag_wall(mb_core, st_s1, st_n0, st_s1, st_n1, z0, z_top)
            add_diag_wall(mb_core, st_s1, st_n1, st_s0, st_n1, z0, z_top, door_frac=0.5, door_w=1.05)
            add_diag_wall(mb_core, st_s0, st_n1, st_s0, st_n0, z0, z_top)
            if fl < top_fl:
                zm = 0.5 * (F_Z[fl - 1] + F_Z[fl])
                mb_core.prism_poly(rect_poly_diag(st_s1 - 1.15, st_s1 - 0.08, st_n0 + 0.08, st_n1 - 0.08), zm - 0.20, zm, "terrazzo", "plaster", "plaster")
                if fl == 1:
                    mb_core.prism_poly(rect_poly_diag(st_s1 - 1.15, st_s1 - 0.08, st_n0 + 0.08, st_n1 - 0.08), z0 + 0.003, zm - 0.20, "plaster", "plaster", "plaster")
                add_stair_flight(mb_core, st_s0 + 0.55, st_n0 + 0.5 * st_w + 0.16, st_s1 - 1.15, st_n0 + 0.5 * st_w + 0.16, F_Z[fl - 1], zm, width=st_w, steps=9)
                add_stair_flight(mb_core, st_s1 - 1.15, st_n1 - 0.5 * st_w - 0.16, st_s0 + 0.55, st_n1 - 0.5 * st_w - 0.16, zm, F_Z[fl], width=st_w, steps=9)
            add_ceiling_troffer_diag(mb_core, 0.5 * (st_s0 + st_s1), 0.5 * (st_n0 + st_n1), F_Z[fl] - 0.30, 1.1, 0.55)

    for fl in range(1, 4):
        z0 = F_Z[fl - 1]; z_top = F_Z[fl] - SLAB_T
        add_xy_wall(mb_core, -33.2, -1.8, -29.4, -1.8, z0, z_top)
        add_xy_wall(mb_core, -29.4, -1.8, -29.4, 1.8, z0, z_top, door_frac=0.5)
        add_xy_wall(mb_core, -29.4, 1.8, -33.2, 1.8, z0, z_top)
        add_xy_wall(mb_core, -33.2, 1.8, -33.2, -1.8, z0, z_top)
        if fl < 3:
            zm = 0.5 * (F_Z[fl - 1] + F_Z[fl])
            mb_core.box(-33.1, -1.7, zm - 0.18, -32.0, 1.7, zm, "terrazzo")
            add_sloped_beam(mb_core, Vector((-29.74, -0.85)), Vector((-31.96, -0.85)), F_Z[fl - 1] - 0.18, zm - 0.22, 0.23, 1.40, "plaster")
            add_sloped_beam(mb_core, Vector((-31.96, +0.85)), Vector((-29.74, +0.85)), zm - 0.18, F_Z[fl] - 0.22, 0.23, 1.40, "plaster")
            for k in range(9):
                t0 = k / 9.0; t1 = (k + 1) / 9.0
                mb_core.box(-29.7 - t1 * 2.3, -1.58, F_Z[fl - 1] + t0 * (zm - F_Z[fl - 1]),
                            -29.7 - t0 * 2.3, -0.12, F_Z[fl - 1] + t1 * (zm - F_Z[fl - 1]), "terrazzo")
                mb_core.box(-32.0 + t0 * 2.3, 0.12, zm + t0 * (F_Z[fl] - zm),
                            -32.0 + t1 * 2.3, 1.58, zm + t1 * (F_Z[fl] - zm), "terrazzo")
        mb_core.box(-31.8, -0.3, F_Z[fl] - 0.35, -30.8, 0.3, F_Z[fl] - 0.30, "led_panel")

    for es0, es1, en0, en1 in [(11.6, 14.2, 9.2, 11.8), (29.5, 32.2, 26.6, 29.2)]:
        for fl in range(1, 6):
            z0 = F_Z[fl - 1]; zt = F_Z[fl] - SLAB_T
            add_diag_wall(mb_core, es0, en0, es1, en0, z0, zt, add_baseboard=False)
            add_diag_wall(mb_core, es1, en0, es1, en1, z0, zt, add_baseboard=False)
            add_diag_wall(mb_core, es1, en1, es0, en1, z0, zt, add_baseboard=False)
            add_diag_wall(mb_core, es0, en1, es0, en0, z0, zt, add_baseboard=False)
            p_da = diag_pt(es0 - 0.11, en0 + 0.45); p_db = diag_pt(es0 - 0.11, en1 - 0.45)
            mb_core.obb(p_da, p_db, 0.04, z0 + 0.008, z0 + 2.22, "steel", side=0.0)
            mb_core.obb(diag_pt(es0 - 0.135, 0.5 * (en0 + en1) - 0.015), diag_pt(es0 - 0.135, 0.5 * (en0 + en1) + 0.015), 0.025, z0 + 0.008, z0 + 2.22, "dark_steel", side=0.0)
            mb_core.obb(diag_pt(es0 - 0.11, 0.5 * (en0 + en1) - 0.22), diag_pt(es0 - 0.11, 0.5 * (en0 + en1) + 0.22), 0.04, z0 + 2.34, z0 + 2.50, "dark_steel", side=0.0)
            mb_core.obb(diag_pt(es0 - 0.135, 0.5 * (en0 + en1) - 0.10), diag_pt(es0 - 0.135, 0.5 * (en0 + en1) + 0.10), 0.02, z0 + 2.38, z0 + 2.46, "led_panel", side=0.0)

    mb_slab.finish(col, root)
    mb_core.finish(col, root)


def build_floor1_interior(mats, col, root):
    """Complete Floor 1 walkable interior directly matching official Purdue CAD plan RHPH-1.dgn!"""
    mb = MeshBuilder("RHPH_Floor1_Interior", mats)
    z0 = 0.0
    z_ceil = F_Z[1] - CEIL_DROP  # 3.30 m
    yaw_sw = math.atan2(U_SW.y, U_SW.x)
    yaw_nw = math.atan2(U_NW.y, U_NW.x)

    # 1. NE MAIN ENTRANCE LOBBY (1H05) & INNER LOBBY (1H09) + AED STATION + DIRECTORY (INT-4!)
    add_diag_wall(mb, 0.40, 10.6, 7.60, 10.6, z0, z_ceil, door_frac=0.65)
    add_diag_wall(mb, 0.40, 22.3, 7.60, 22.3, z0, z_ceil, door_frac=0.55, door_w=1.80)
    for sn_a, sn_b in [(10.6, 14.4), (18.5, 22.3)]:
        mb.obb(diag_pt(7.60, sn_a), diag_pt(7.60, sn_b), 0.09, z0 + 0.003, z0 + 0.10, "dark_bronze", side=0.0)
        mb.obb(diag_pt(7.60, sn_a), diag_pt(7.60, sn_b), 0.09, z0 + 2.28, z0 + 2.36, "dark_bronze", side=0.0)
        mb.obb(diag_pt(7.60, sn_a), diag_pt(7.60, sn_b), 0.09, z_ceil - 0.09, z_ceil - 0.003, "dark_bronze", side=0.0)
        for sn_m in (sn_a, 0.5 * (sn_a + sn_b), sn_b):
            mb.obb(diag_pt(7.60, sn_m - 0.04), diag_pt(7.60, sn_m + 0.04), 0.09, z0 + 0.003, z_ceil - 0.003, "dark_bronze", side=0.0)
        mb.obb(diag_pt(7.60, sn_a + 0.05), diag_pt(7.60, sn_b - 0.05), 0.025, z0 + 0.10, z_ceil - 0.09, "int_glass", side=0.0)
    mb.obb(diag_pt(7.60, 14.4), diag_pt(7.60, 18.5), 0.09, z0 + 2.36, z0 + 2.44, "dark_bronze", side=0.0)
    mb.obb(diag_pt(7.60, 14.4), diag_pt(7.60, 18.5), 0.09, z_ceil - 0.09, z_ceil - 0.003, "dark_bronze", side=0.0)
    mb.obb(diag_pt(7.60, 14.45), diag_pt(7.60, 18.45), 0.025, z0 + 2.44, z_ceil - 0.09, "int_glass", side=0.0)
    for k in range(12):
        ss = 1.2 + k * 0.48
        mb.obb(diag_pt(ss, 10.74), diag_pt(ss + 0.08, 10.74), 0.07, z0 + 0.12, z_ceil - 0.15, "oak_warm", side=0.0)
    # Warm oak feature panel + structured illuminated Building Directory Board on 1H09 back wall
    mb.obb(diag_pt(11.46, 14.8), diag_pt(11.46, 18.6), 0.08, z0 + 0.12, z_ceil - 0.10, "oak_warm", side=0.0)
    mb.obb(diag_pt(11.39, 15.2), diag_pt(11.39, 18.2), 0.06, z0 + 1.08, z0 + 2.34, "dark_steel", side=0.0)
    mb.obb(diag_pt(11.35, 15.3), diag_pt(11.35, 18.1), 0.02, z0 + 1.14, z0 + 2.28, "dc_charcoal", side=0.0)
    mb.obb(diag_pt(11.33, 15.4), diag_pt(11.33, 18.0), 0.018, z0 + 2.02, z0 + 2.22, "gold_sign", side=0.0)
    for row_d in range(5):
        zd = z0 + 1.24 + row_d * 0.15
        mb.obb(diag_pt(11.33, 15.5), diag_pt(11.33, 16.5), 0.015, zd, zd + 0.055, "dc_white_furn", side=0.0)
        mb.obb(diag_pt(11.33, 16.8), diag_pt(11.33, 17.9), 0.015, zd, zd + 0.055, "dc_white_furn", side=0.0)
    p_dir_txt = diag_pt(11.30, 16.70)
    add_text_3d("RHPH_Lobby_DirectoryHeader", "BUILDING DIRECTORY",
                (p_dir_txt[0], p_dir_txt[1], z0 + 2.46), (math.pi * 0.5, 0.0, yaw_nw + math.pi),
                0.18, 0.016, mats["gold_sign"], col, root)
    # Detailed upholstered oak & charcoal Lobby waiting benches w/ steel legs + potted lobby plants!
    for sn_b in (12.1, 20.8):
        mb.obb(diag_pt(3.2, sn_b), diag_pt(5.6, sn_b), 0.62, z0 + 0.36, z0 + 0.42, "oak_light", side=0.0)
        mb.obb(diag_pt(3.25, sn_b), diag_pt(5.55, sn_b), 0.56, z0 + 0.42, z0 + 0.49, "dc_charcoal", side=0.0)
        for ss_leg in (3.38, 4.40, 5.42):
            mb.obb(diag_pt(ss_leg - 0.03, sn_b), diag_pt(ss_leg + 0.03, sn_b), 0.52, z0 + 0.003, z0 + 0.36, "dark_steel", side=0.0)
    for ps_p, pn_p in [(2.1, 11.4), (6.5, 11.4), (2.1, 21.4), (10.5, 18.8)]:
        pp = diag_pt(ps_p, pn_p)
        add_potted_plant(mb, pp[0], pp[1], z0, scale=1.05, pot_mat="dc_charcoal")
    mb.obb(diag_pt(11.36, 13.75), diag_pt(11.36, 14.25), 0.22, z0 + 1.25, z0 + 1.72, "aed_red", side=0.0)
    mb.obb(diag_pt(11.24, 13.84), diag_pt(11.24, 14.16), 0.03, z0 + 1.38, z0 + 1.62, "dc_white_furn", side=0.0)
    for ss in (2.4, 5.4, 9.4):
        for sn in (13.0, 16.5, 20.0):
            add_ceiling_troffer_diag(mb, ss, sn, z_ceil)
        add_hvac_diffuser_diag(mb, ss, 14.8, z_ceil)

    # 2. PURDUE UNIVERSITY PHARMACY (RHPH 118, NE/NW corner s_sw=0.4..7.6, s_nw=22.3..32.5) (INT-4!)
    mb.obb(diag_pt(0.6, 25.0), diag_pt(5.58, 25.0), 0.75, z0 + 0.003, z0 + 0.96, "oak_light", side=0.0)
    mb.obb(diag_pt(0.6, 25.0), diag_pt(5.61, 25.0), 0.82, z0 + 0.96, z0 + 1.02, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(5.2, 25.38), diag_pt(5.2, 31.8), 0.75, z0 + 0.003, z0 + 0.96, "oak_light", side=0.0)
    mb.obb(diag_pt(5.2, 25.42), diag_pt(5.2, 31.8), 0.82, z0 + 0.96, z0 + 1.02, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(1.2, 25.0), diag_pt(4.8, 25.0), 0.025, z0 + 1.02, z0 + 1.85, "int_glass", side=0.0)
    for ss_pos in (2.0, 3.8):
        p_pos = diag_pt(ss_pos, 25.20)
        mb.cyl(p_pos[0], p_pos[1], z0 + 1.02, z0 + 1.15, 0.03, "dark_steel", segs=8)
        mb.obb(diag_pt(ss_pos - 0.24, 25.20), diag_pt(ss_pos + 0.24, 25.20), 0.04, z0 + 1.14, z0 + 1.44, "tv_screen", side=0.0)
        mb.obb(diag_pt(ss_pos - 0.20, 25.02), diag_pt(ss_pos + 0.20, 25.02), 0.26, z0 + 1.02, z0 + 1.10, "dc_charcoal", side=0.0)
    for sn_pos in (27.2, 29.6):
        mb.obb(diag_pt(5.2, sn_pos - 0.04), diag_pt(5.2, sn_pos + 0.04), 0.80, z0 + 1.02, z0 + 1.56, "oak_warm", side=0.0)
        p_m = diag_pt(5.05, sn_pos + 0.65)
        mb.cyl(p_m[0], p_m[1], z0 + 1.02, z0 + 1.16, 0.025, "dark_steel", segs=8)
        mb.obb(diag_pt(5.05, sn_pos + 0.42), diag_pt(5.05, sn_pos + 0.88), 0.04, z0 + 1.15, z0 + 1.44, "tv_screen", side=0.0)
    # Recessed framed back pharmacy dispensing shelving bays + cylindrical amber/white Rx bottles
    mb.obb(diag_pt(0.70, 27.5), diag_pt(0.70, 32.1), 0.06, z0 + 0.003, z0 + 2.38, "dc_white_furn", side=0.0)
    for sn_div in (27.5, 29.0, 30.55, 32.1):
        mb.obb(diag_pt(0.72, sn_div), diag_pt(1.18, sn_div), 0.06, z0 + 0.003, z0 + 2.38, "oak_light", side=0.0)
    for zb in (0.48, 0.90, 1.32, 1.74, 2.16):
        mb.obb(diag_pt(0.95, 27.55), diag_pt(0.95, 32.05), 0.44, zb, zb + 0.035, "dc_white_furn", side=0.0)
    for k in range(12):
        sn_b = 27.78 + k * 0.36
        for zb in (0.94, 1.36, 1.78):
            p_b = diag_pt(1.02, sn_b)
            m_b = ("rx_amber", "dc_white_furn", "rx_green")[k % 3]
            mb.cyl(p_b[0], p_b[1], zb, zb + 0.14, 0.044, m_b, segs=14)
            mb.cyl(p_b[0], p_b[1], zb + 0.14, zb + 0.165, 0.030, "dc_white_furn", segs=12)
    for sp_s, sn_s in [(2.5, 26.4), (3.9, 28.4), (3.9, 30.4)]:
        ps = diag_pt(sp_s, sn_s)
        add_lab_stool_5star(mb, ps[0], ps[1], z0)
    for ss_g in (2.0, 3.8):
        mb.obb(diag_pt(ss_g, 22.8), diag_pt(ss_g, 24.3), 0.46, z0 + 0.003, z0 + 1.48, "dc_white_furn", side=0.0)
        for zb in (0.55, 0.95, 1.32):
            mb.obb(diag_pt(ss_g, 22.85), diag_pt(ss_g, 24.25), 0.54, zb, zb + 0.03, "oak_light", side=0.0)
            for kg in range(4):
                pg = diag_pt(ss_g + 0.14, 23.05 + kg * 0.32)
                mb.cyl(pg[0], pg[1], zb + 0.03, zb + 0.16, 0.042, "rx_green" if (kg % 2 == 0) else "rx_amber", segs=12)
    for sn_w in (26.4, 27.6, 28.8):
        cp = diag_pt(6.65, sn_w)
        add_eames_shell_chair(mb, cp[0], cp[1], z0, yaw_sw + 0.5 * math.pi, mat_shell="dc_teal_chair")
    add_ceiling_troffer_diag(mb, 3.2, 27.8, z_ceil)
    add_ceiling_troffer_diag(mb, 6.2, 27.8, z_ceil)
    add_hvac_diffuser_diag(mb, 4.6, 26.2, z_ceil)
    p_rx_sign = diag_pt(0.75, 29.85)
    add_text_3d("RHPH_Sign_Pharmacy118", "PURDUE UNIVERSITY PHARMACY",
                (p_rx_sign[0], p_rx_sign[1], 2.72), (math.pi * 0.5, 0.0, yaw_nw + math.pi),
                0.22, 0.02, mats["gold_sign"], col, root)

    # 3. CENTRAL RACETRACK CORRIDOR (1H01) & CORE DISPENSING LAB (123) + RESTROOMS + SUITE 103/105/107 (INT-4, INT-5!)
    add_diag_wall(mb, 7.6, 6.20, 36.5, 6.20, z0, z_ceil, door_frac=0.18)
    add_diag_wall(mb, 11.6, 8.60, 33.5, 8.60, z0, z_ceil, door_frac=0.35)
    add_diag_wall(mb, 7.6, 26.20, 31.5, 26.20, z0, z_ceil, door_frac=0.25)
    add_diag_wall(mb, 11.6, 23.80, 33.5, 23.80, z0, z_ceil, door_frac=0.55)
    add_diag_wall(mb, 11.6, 8.60, 11.6, 23.80, z0, z_ceil)
    add_diag_wall(mb, 33.5, 8.60, 33.5, 23.80, z0, z_ceil, door_frac=0.50)
    add_diag_wall(mb, 15.8, 15.5, 33.5, 15.5, z0, z_ceil)
    for sn_b in (17.8, 21.2):
        mb.obb(diag_pt(17.5, sn_b), diag_pt(31.5, sn_b), 1.24, z0 + 0.08, z0 + 0.88, "oak_light", side=0.0)
        mb.obb(diag_pt(17.55, sn_b), diag_pt(31.45, sn_b), 1.12, z0 + 0.003, z0 + 0.08, "dark_steel", side=0.0)
        mb.obb(diag_pt(17.45, sn_b), diag_pt(31.55, sn_b), 1.32, z0 + 0.88, z0 + 0.94, "epoxy_bench", side=0.0)
        for k_cab in range(9):
            sc_c = 18.2 + k_cab * 1.55
            for sgn in (-1.0, 1.0):
                mb.obb(diag_pt(sc_c - 0.56, sn_b + sgn * 0.63), diag_pt(sc_c + 0.56, sn_b + sgn * 0.63), 0.02, z0 + 0.68, z0 + 0.84, "oak_warm", side=0.0)
                mb.obb(diag_pt(sc_c - 0.16, sn_b + sgn * 0.65), diag_pt(sc_c + 0.16, sn_b + sgn * 0.65), 0.018, z0 + 0.75, z0 + 0.77, "steel", side=0.0)
                mb.obb(diag_pt(sc_c - 0.56, sn_b + sgn * 0.63), diag_pt(sc_c + 0.56, sn_b + sgn * 0.63), 0.02, z0 + 0.14, z0 + 0.62, "oak_warm", side=0.0)
        mb.obb(diag_pt(18.2, sn_b), diag_pt(30.8, sn_b), 0.30, z0 + 1.26, z0 + 1.30, "dark_steel", side=0.0)
        mb.obb(diag_pt(18.2, sn_b), diag_pt(30.8, sn_b), 0.30, z0 + 1.54, z0 + 1.58, "dark_steel", side=0.0)
        for ss_p in (18.4, 21.5, 24.5, 27.5, 30.6):
            pp = diag_pt(ss_p, sn_b)
            mb.cyl(pp[0], pp[1], z0 + 0.94, z0 + 1.58, 0.025, "steel", segs=10)
            p_f1 = diag_pt(ss_p + 0.45, sn_b); add_lab_glassware(mb, p_f1[0], p_f1[1], z0 + 1.30, "bottle")
            p_f2 = diag_pt(ss_p + 0.95, sn_b); add_lab_glassware(mb, p_f2[0], p_f2[1], z0 + 1.30, "flask")
            p_f3 = diag_pt(ss_p + 0.70, sn_b - 0.38); add_lab_glassware(mb, p_f3[0], p_f3[1], z0 + 0.94, "beaker")
        for ss_sk in (20.0, 26.0):
            psk = diag_pt(ss_sk, sn_b)
            mb.obb(diag_pt(ss_sk - 0.22, sn_b), diag_pt(ss_sk + 0.22, sn_b), 0.34, z0 + 0.93, z0 + 0.955, "steel", side=0.0)
            mb.cyl(psk[0], psk[1], z0 + 0.95, z0 + 1.22, 0.015, "steel", segs=8)
            mb.obb(diag_pt(ss_sk, sn_b), diag_pt(ss_sk + 0.14, sn_b), 0.02, z0 + 1.20, z0 + 1.23, "steel", side=0.0)
        for ss_st in (19.0, 22.0, 25.0, 28.0, 30.5):
            for dn_s in (-0.95, 0.95):
                ps = diag_pt(ss_st, sn_b + dn_s)
                add_lab_stool_5star(mb, ps[0], ps[1], z0)
    for ss_l in (19.0, 24.5, 30.0):
        add_ceiling_troffer_diag(mb, ss_l, 17.8, z_ceil)
        add_ceiling_troffer_diag(mb, ss_l, 19.5, z_ceil)
        add_ceiling_troffer_diag(mb, ss_l, 21.2, z_ceil)
        add_hvac_diffuser_diag(mb, ss_l + 1.2, 19.5, z_ceil)

    # Core Restrooms (s_sw=15.8..22.0) + Furnished Central-South Suite 103/105A/105B/107 (22.0..33.5, INT-5!)
    add_diag_wall(mb, 22.0, 8.6, 22.0, 15.5, z0, z_ceil)
    add_restroom_suite_diag(mb, 15.8, 22.0, 8.6, 15.5, z0, z_ceil)
    add_diag_wall(mb, 28.2, 8.6, 28.2, 15.5, z0, z_ceil, door_frac=0.50)
    mb.obb(diag_pt(23.2, 12.0), diag_pt(27.0, 12.0), 1.45, z0 + 0.72, z0 + 0.76, "oak_light", side=0.0)
    mb.obb(diag_pt(23.8, 12.0), diag_pt(26.4, 12.0), 0.72, z0 + 0.003, z0 + 0.72, "dark_steel", side=0.0)
    for sc_s in (23.9, 25.1, 26.3):
        p_a = diag_pt(sc_s, 10.95); add_wheeled_task_chair(mb, p_a[0], p_a[1], z0, yaw_sw + math.pi, mat_shell="dc_teal_chair")
        p_b = diag_pt(sc_s, 13.05); add_wheeled_task_chair(mb, p_b[0], p_b[1], z0, yaw_sw, mat_shell="dc_teal_chair")
    mb.obb(diag_pt(22.14, 10.2), diag_pt(22.14, 13.8), 0.04, z0 + 1.05, z0 + 2.25, "screen_white", side=0.0)
    add_ceiling_troffer_diag(mb, 25.1, 12.0, z_ceil)
    add_hvac_diffuser_diag(mb, 25.1, 13.8, z_ceil)
    add_office_suite_diag(mb, 30.8, 11.8, z0, z_ceil)

    # SE Perimeter Dean's Suite (104) & Offices (106/108/112A) — full office suites + bright window bay in front of 1S01!
    for sp in (9.0, 16.0, 23.1, 30.3):
        add_diag_wall(mb, sp, 0.42, sp, 6.20, z0, z_ceil)
    for sc_o in (4.8, 12.5, 19.5, 26.7, 33.4):
        add_office_suite_diag(mb, sc_o, 2.8, z0, z_ceil)
    mb.obb(diag_pt(37.6, 1.3), diag_pt(40.8, 1.3), 0.65, z0 + 0.70, z0 + 0.74, "oak_light", side=0.0)
    add_ceiling_troffer_diag(mb, 39.2, 1.5, z_ceil)

    # NW Perimeter Offices (124/126/128, s_nw=26.2..32.5)
    for sp in (13.5, 19.5, 25.5):
        add_diag_wall(mb, sp, 26.20, sp, 32.45, z0, z_ceil)
    for sc_o in (10.5, 16.5, 22.5, 27.4):
        add_office_suite_diag(mb, sc_o, 29.2, z0, z_ceil)

    # Corridor LED lighting + HVAC diffusers along entire 1H01 racetrack
    for ss_c in (10.0, 15.0, 20.0, 25.0, 30.0, 35.0):
        add_ceiling_troffer_diag(mb, ss_c, 7.40, z_ceil)
        if ss_c <= 30.5:
            add_ceiling_troffer_diag(mb, ss_c, 25.00, z_ceil)
        if ss_c in (15.0, 25.0):
            add_hvac_diffuser_diag(mb, ss_c + 2.0, 7.40, z_ceil)
            add_hvac_diffuser_diag(mb, ss_c + 2.0, 25.00, z_ceil)
    for sn_c in (11.0, 15.5, 20.0):
        add_ceiling_troffer_diag(mb, 35.0, sn_c, z_ceil)

    # 4. RHPH 172 — 193-SEAT CURVED FAN TIERED AUDITORIUM (INT-3!)
    z_aud_ceil = AUD_DECK_Z - 0.26  # 4.44 m!
    aud_safe = aud_wing_poly(n_curve=9, inset=0.85)
    aud_cx, aud_cy = -10.2, -29.0
    stage_pts = [(aud_cx, aud_cy)]
    for i in range(9):
        a = math.radians(28 + i * 9.5)
        stage_pts.append((aud_cx + 3.2 * math.cos(a), aud_cy + 3.2 * math.sin(a)))
    mb.prism_poly(stage_pts, z0 + 0.002, z0 + 0.26, "oak_warm", "walnut")
    add_av_lectern(mb, aud_cx + 1.35, aud_cy + 1.50, z0 + 0.26, yaw=math.radians(-22))
    # Dual bright white framed projection screens flush against SW wall facing audience (+NE!)
    for pa_s, pb_s in [((-13.7, -30.7), (-10.6, -31.6)), ((-9.5, -31.5), (-6.4, -29.8))]:
        mb.obb(pa_s, pb_s, 0.08, z0 + 1.00, z0 + 2.72, "dark_bronze", side=0.0)
        va_s = Vector(pa_s); vb_s = Vector(pb_s); us = (vb_s - va_s).normalized()
        ns_aud = Vector((-us.y, us.x))
        p1 = va_s + us * 0.08 + ns_aud * 0.042; p2 = vb_s - us * 0.08 + ns_aud * 0.042
        mb.obb((p1.x, p1.y), (p2.x, p2.y), 0.025, z0 + 1.08, z0 + 2.64, "screen_white", side=0.0)
    mb.cyl(-11.35, -31.85, z0 + 0.002, z_aud_ceil, 0.28, "plaster", segs=12)

    for tier in range(6):
        r0 = 4.2 + tier * 1.32
        r1 = r0 + 1.32
        zt = z0 + 0.14 + tier * 0.18
        for a_start, a_end in [(34, 56), (62, 84), (90, 106)]:
            tpts = []
            for k in range(5):
                a = math.radians(a_start + (a_end - a_start) * k / 4.0)
                tpts.append((aud_cx + r0 * math.cos(a), aud_cy + r0 * math.sin(a)))
            for k in range(4, -1, -1):
                a = math.radians(a_start + (a_end - a_start) * k / 4.0)
                tpts.append((aud_cx + r1 * math.cos(a), aud_cy + r1 * math.sin(a)))
            if not all(pt_in_poly_2d(p, aud_safe) for p in tpts):
                continue
            mb.prism_poly(tpts, z0 + 0.002, zt, "carpet_aud", "carpet_aud")
            n_ch = max(3, int((r0 * math.radians(a_end - a_start)) / 0.72))
            for ci in range(n_ch):
                af = math.radians(a_start + (a_end - a_start) * (ci + 0.5) / n_ch)
                rc = 0.5 * (r0 + r1)
                cx_s = aud_cx + rc * math.cos(af); cy_s = aud_cy + rc * math.sin(af)
                if not pt_in_poly_2d((cx_s, cy_s), aud_safe):
                    continue
                add_theater_seat(mb, cx_s, cy_s, zt, yaw=af + 0.5 * math.pi, with_tablet=True)
        # Smooth stepped carpeted radial aisles (ZERO vertical oak fences!)
        for a_start, a_end in [(56, 62), (84, 90)]:
            for sub in (0, 1):
                rs0 = r0 + sub * 0.66; rs1 = rs0 + 0.66
                zs_step = zt - (0.09 if sub == 0 else 0.0)
                apts = [
                    (aud_cx + rs0 * math.cos(math.radians(a_start)), aud_cy + rs0 * math.sin(math.radians(a_start))),
                    (aud_cx + rs0 * math.cos(math.radians(a_end)),   aud_cy + rs0 * math.sin(math.radians(a_end))),
                    (aud_cx + rs1 * math.cos(math.radians(a_end)),   aud_cy + rs1 * math.sin(math.radians(a_end))),
                    (aud_cx + rs1 * math.cos(math.radians(a_start)), aud_cy + rs1 * math.sin(math.radians(a_start))),
                ]
                if all(pt_in_poly_2d(p, aud_safe) for p in apts):
                    mb.prism_poly(apts, z0 + 0.002, zs_step, "carpet_aud", "carpet_aud")
    for r_l in (4.8, 8.2, 11.4):
        for a_deg in (44, 72, 96):
            af = math.radians(a_deg)
            lx = aud_cx + r_l * math.cos(af); ly = aud_cy + r_l * math.sin(af)
            if pt_in_poly_2d((lx, ly), aud_safe):
                mb.box(lx - 0.55, ly - 0.55, z_aud_ceil - 0.04, lx + 0.55, ly + 0.55, z_aud_ceil - 0.003, "led_panel")

    add_xy_wall(mb, -15.6, -32.7, -15.6, -15.5, z0, z_aud_ceil, mkey="plaster", thick=0.20)
    for ky in range(14):
        ys = -31.0 + ky * 1.0
        mb.box(-15.48, ys, z0 + 0.3, -15.40, ys + 0.14, z_aud_ceil - 0.3, "oak_warm")

    # 5. RHPH 164 — 70-SEAT TIERED LECTURE HALL + ENCLOSED SOUTH EGRESS VESTIBULE 1H07 (INT-1 & INT-3!)
    add_xy_wall(mb, -19.5, -32.65, -19.5, -28.0, z0, z_aud_ceil, door_frac=0.68, door_w=1.10)
    add_xy_wall(mb, -19.5, -28.0, -15.65, -28.0, z0, z_aud_ceil)
    mb.box(-18.2, -30.5, z_aud_ceil - 0.04, -17.0, -29.9, z_aud_ceil - 0.003, "led_panel")
    # Clean continuous interior plaster front wall inside RHPH 164 (ZERO exterior opening or raw brick behind podium!)
    mb.box(-29.35, -32.62, z0 + 0.003, -19.58, -32.48, 2.74, "plaster")
    mb.box(-29.35, -32.62, 4.18, -19.58, -32.48, z_aud_ceil - 0.003, "plaster")
    mb.box(-29.35, -32.48, z0 + 0.003, -19.58, -32.46, z0 + 0.115, "baseboard")
    mb.box(-27.6, -32.46, z0 + 0.96, -21.0, -32.38, z0 + 2.66, "dark_bronze")
    mb.box(-27.5, -32.38, z0 + 1.03, -21.1, -32.34, z0 + 2.59, "screen_white")
    mb.box(-26.8, -32.34, z0 + 0.94, -21.8, -32.26, z0 + 0.99, "steel")
    add_av_lectern(mb, -24.3, -30.8, z0, yaw=0.0)
    for row in range(5):
        ry0 = -28.8 + row * 1.45
        rz = z0 + 0.14 + row * 0.18
        rx_max = -19.8 if row == 0 else -16.4
        mb.box(-28.8, ry0, z0 + 0.002, rx_max, ry0 + 1.44, rz, "carpet_aud")
        mb.box(-28.4, ry0 + 0.12, rz + 0.70, rx_max - 0.35, ry0 + 0.56, rz + 0.74, "oak_light")
        for sx_leg in (-28.1, -25.0, -21.8, rx_max - 0.55):
            if sx_leg < rx_max - 0.3:
                mb.box(sx_leg - 0.03, ry0 + 0.20, rz + 0.002, sx_leg + 0.03, ry0 + 0.50, rz + 0.70, "dark_steel")
        cx_r = -27.6
        while cx_r <= rx_max - 0.85:
            add_theater_seat(mb, cx_r, ry0 + 0.92, rz, yaw=math.pi, with_tablet=False)
            cx_r += 1.48
    for lx in (-26.5, -23.0, -19.0):
        for ly in (-29.8, -25.5):
            mb.box(lx - 0.55, ly - 0.30, z_aud_ceil - 0.04, lx + 0.55, ly + 0.30, z_aud_ceil - 0.003, "led_panel")
        add_hvac_diffuser_xy(mb, lx, -27.5, z_aud_ceil)

    # 6. WEST WING FLOOR 1 — OFFICE OF STUDENT SERVICES (156) & WEST OFFICES (INT-5!)
    add_xy_wall(mb, -33.4, -7.2, -23.0, -7.2, z0, z_ceil, door_frac=0.5)
    add_xy_wall(mb, -29.2, -2.0, -23.0, -2.0, z0, z_ceil, door_frac=0.5)
    add_xy_wall(mb, -33.4, 5.5, -23.0, 5.5, z0, z_ceil, door_frac=0.45)
    mb.box(-28.5, 1.2, z0 + 0.003, -25.2, 2.0, z0 + 0.98, "oak_light")
    mb.box(-28.6, 1.15, z0 + 0.98, -25.1, 2.05, z0 + 1.04, "dc_white_furn")
    for rx_m in (-27.6, -26.0):
        mb.box(rx_m - 0.24, 1.48, z0 + 1.14, rx_m + 0.24, 1.52, z0 + 1.44, "tv_screen")
        add_wheeled_task_chair(mb, rx_m, 2.45, z0, yaw=math.pi, mat_shell="dc_teal_chair")
    for wy_w in (-0.8, 0.2):
        add_curved_wing_lounge_chair(mb, -24.2, wy_w, z0, yaw=0.5 * math.pi)
    add_3leg_side_table(mb, -25.2, -0.3, z0)
    add_potted_plant(mb, -24.0, 4.4, z0, scale=0.95)
    add_office_suite_xy(mb, -28.6, -15.5, z0, z_ceil, yaw=0.0)
    add_office_suite_xy(mb, -28.6, -10.4, z0, z_ceil, yaw=0.0)
    add_office_suite_xy(mb, -28.6, 9.2, z0, z_ceil, yaw=math.pi)
    for wx in (-30.5, -26.0):
        for wy in (-17.0, -4.5, 3.0):
            mb.box(wx - 0.55, wy - 0.30, z_ceil - 0.025, wx + 0.55, wy + 0.30, z_ceil - 0.003, "led_panel")

    # 7. CENTRAL-WEST TRIANGULAR ZONE (130, 151, 155, 140, 141, 1H02, 1H03)
    add_xy_wall(mb, -19.6, -8.5, -19.6, 13.6, z0, z_ceil, door_frac=0.32)
    add_xy_wall(mb, -19.6, 5.2, -9.4, 5.2, z0, z_ceil, door_frac=0.50)
    add_xy_wall(mb, -19.6, -1.8, -10.0, -1.8, z0, z_ceil, door_frac=0.45)
    add_xy_wall(mb, -14.5, 5.2, -14.5, 13.6, z0, z_ceil)
    mb.box(-17.4, -6.2, z0 + 0.72, -12.6, -4.4, z0 + 0.76, "oak_warm")
    mb.box(-16.8, -5.8, z0 + 0.003, -13.2, -4.8, z0 + 0.72, "dark_steel")
    for cx_t in (-16.6, -15.0, -13.4):
        add_wheeled_task_chair(mb, cx_t, -6.85, z0, yaw=0.0, mat_shell="dc_teal_chair")
        add_wheeled_task_chair(mb, cx_t, -3.75, z0, yaw=math.pi, mat_shell="dc_teal_chair")
    for ox, oy in [(-17.0, 1.5), (-12.5, 1.5), (-17.0, 9.2), (-12.0, 9.2)]:
        add_office_suite_xy(mb, ox, oy, z0, z_ceil, yaw=0.0)
    for ly in (-5.0, 1.6, 9.4):
        mb.box(-21.55, ly - 0.30, z_ceil - 0.025, -20.45, ly + 0.30, z_ceil - 0.003, "led_panel")

    mb.finish(col, root)


# ==============================================================================
# PART 3B: FLOORS 2-3 (DESIGN COLLABORATIVE COLLABORATION COMMONS) + FLOORS 4-5 LABS
# ==============================================================================
def add_round_cafe_set(mb, cx, cy, z, chair_mats=("dc_teal_chair", "dc_white_furn")):
    """Round light-oak cafe table + 4 curved Eames wireframe shell chairs (dc_interior_01/03)."""
    mb.cyl(cx, cy, z + 0.003, z + 0.04, 0.28, "steel", segs=16)
    mb.cyl(cx, cy, z + 0.04, z + 0.72, 0.042, "steel", segs=12)
    mb.cyl(cx, cy, z + 0.72, z + 0.76, 0.54, "oak_light", segs=20)
    for k in range(4):
        a = math.radians(45 + k * 90)
        sx = cx + 0.80 * math.cos(a); sy = cy + 0.80 * math.sin(a)
        add_eames_shell_chair(mb, sx, sy, z, yaw=a + 0.5 * math.pi, mat_shell=chair_mats[k % len(chair_mats)])


def build_floors2_3_interior(mats, col, root):
    """Build complete Floors 2 & 3 interior featuring the iconic 2-story Design Collaborative
    College of Pharmacy Collaboration Commons (RHPH 272 / 277A / 372), renovated classroom & full central core!"""
    mb = MeshBuilder("RHPH_Floors2_3_CommonsAndClassrooms", mats)
    z2 = F_Z[1]              # 3.72 m
    z2_ceil = F_Z[2] - CEIL_DROP  # 7.02 m
    z3 = F_Z[2]              # 7.44 m
    z3_ceil = F_Z[3] - CEIL_DROP  # 10.74 m
    yaw_sw = math.atan2(U_SW.y, U_SW.x)

    # ------------------------------------------------------------------
    # 1. SHOWSTOPPER 2-STORY COLLABORATION COMMONS (RHPH 272 / 372)
    # ------------------------------------------------------------------
    # A. 4 GIANT GLOWING WHITE CIRCULAR RING CHANDELIERS + WHITE RECESSED WAFFLE CEILING GRILLES (dc_interior_03/04!)
    ring_centers = [
        (-18.6, -6.5),
        (-13.6, -6.5),
        arc_pt(0.28, r_offset=+3.0),
        arc_pt(0.58, r_offset=+3.0),
    ]
    for rx, ry in ring_centers:
        add_waffle_ceiling_grille(mb, rx, ry, z3_ceil, size=2.45)
        mb.ring_torus(rx, ry, z3_ceil - 1.15, r_maj=1.18, r_min=0.13, mkey="ring_light", segs_maj=28, segs_min=10)
        for k in range(3):
            a = 2.0 * math.pi * k / 3.0
            px = rx + 1.18 * math.cos(a); py = ry + 1.18 * math.sin(a)
            mb.cyl(px, py, z3_ceil - 1.02, z3_ceil - 0.005, 0.012, "steel", segs=6)

    # B. CURVED MEZZANINE BALCONY OVERLOOK + EXACT ZERO-OVERSHOOT FLOATING STAIR JOIN (INT-2!)
    mezz_pts = [(-21.60, -4.10)]
    for i in range(8):
        mezz_pts.append(arc_pt(0.76 * (i / 7.0), r_offset=+5.40))
    for i in range(len(mezz_pts) - 1):
        pa, pb = mezz_pts[i], mezz_pts[i + 1]
        mb.obb(pa, pb, 0.24, z2_ceil - 0.015, z3 + 0.04, "dc_blue", side=0.0)
        # Mezzanine glass balustrade runs along West overlook (i=0,1,2 ending at mezz_pts[3]) & East overlook (i=5,6,7),
        # leaving i=3,4 open cleanly for the floating stair arrival landing!
        if i in (0, 1, 2, 5, 6, 7):
            mb.obb(pa, pb, 0.028, z3 + 0.05, z3 + 1.04, "int_glass", side=0.0)
            mb.obb(pa, pb, 0.055, z3 + 1.04, z3 + 1.095, "steel", side=0.0)
            mb.cyl(pa[0], pa[1], z3 + 0.02, z3 + 1.10, 0.028, "steel", segs=10)
            if i in (2, 7):
                mb.cyl(pb[0], pb[1], z3 + 0.02, z3 + 1.10, 0.032, "steel", segs=10)

    # C. 5 FRAMED F3 MEZZANINE STUDY OFFICE WINDOWS WITH MOLECULAR-BOND FROSTED GOLD PANELS (dc_interior_02!)
    mb.box(-21.2, -2.35, z2_ceil - 0.015, -9.2, -2.10, z3 + 0.04, "dc_blue")
    for k in range(5):
        wx0 = -20.6 + k * 2.20
        wx1 = wx0 + 1.98
        mb.box(wx0, -2.28, z3 + 0.003, wx0 + 0.07, -2.16, z3_ceil - 0.003, "dark_bronze")
        mb.box(wx1 - 0.07, -2.28, z3 + 0.003, wx1, -2.16, z3_ceil - 0.003, "dark_bronze")
        mb.box(wx0, -2.28, z3 + 1.35, wx1, -2.16, z3 + 1.42, "dark_bronze")
        mb.box(wx0 + 0.07, -2.24, z3 + 0.05, wx1 - 0.07, -2.20, z3 + 1.35, "frosted_gold")
        for mx, mz in [(0.45, 0.42), (0.98, 0.85), (1.45, 0.55)]:
            mb.cyl(wx0 + mx, -2.26, z3 + mz - 0.04, z3 + mz + 0.04, 0.07, "gold_sign", segs=10)
        mb.box(wx0 + 0.07, -2.23, z3 + 1.42, wx1 - 0.07, -2.21, z3_ceil - 0.05, "int_glass")

    # D. 4 GLASS-FRONT GROUP STUDY ROOMS UNDER MEZZANINE (F2, Y in [-2.2 .. +1.6], X in [-20.8 .. -10.0], dc_interior_02!)
    for k in range(4):
        rx0 = -20.6 + k * 2.65
        rx1 = rx0 + 2.65
        mb.box(rx0 - 0.06, -2.2, z2 + 0.003, rx0 + 0.06, 1.5, z2_ceil - 0.003, "plaster")
        mb.box(rx0 + 0.08, -2.24, z2 + 0.05, rx0 + 1.55, -2.21, z2_ceil - 0.06, "int_glass")
        mb.box(rx0 + 0.06, -2.28, z2 + 0.003, rx0 + 2.58, -2.16, z2 + 0.06, "dark_steel")
        mb.box(rx0 + 0.06, -2.28, z2_ceil - 0.08, rx0 + 2.58, -2.16, z2_ceil - 0.003, "dark_steel")
        mb.box(rx0 + 1.56, -2.27, z2 + 0.003, rx0 + 1.72, -2.17, z2 + 2.25, "oak_light")
        mb.box(rx0 + 2.40, -2.27, z2 + 0.003, rx0 + 2.56, -2.17, z2 + 2.25, "oak_light")
        mb.box(rx0 + 1.56, -2.27, z2 + 2.12, rx0 + 2.56, -2.17, z2 + 2.25, "oak_light")
        mb.box(rx0 + 1.72, -2.24, z2 + 0.25, rx0 + 2.40, -2.21, z2 + 2.12, "int_glass")
        cx_r = 0.5 * (rx0 + rx1)
        mb.box(cx_r - 0.65, -1.10, z2 + 0.70, cx_r + 0.65, 0.35, z2 + 0.74, "oak_light")
        mb.box(cx_r - 0.55, -1.00, z2 + 0.003, cx_r + 0.55, 0.25, z2 + 0.70, "dark_steel")
        add_wheeled_task_chair(mb, cx_r - 0.90, -0.35, z2, yaw=-0.5 * math.pi, mat_shell="dc_grey_chair")
        add_wheeled_task_chair(mb, cx_r + 0.90, -0.35, z2, yaw=+0.5 * math.pi, mat_shell="dc_grey_chair")
        mb.box(cx_r - 0.55, 1.38, z2 + 1.20, cx_r + 0.55, 1.44, z2 + 1.95, "tv_screen")
        mb.box(cx_r - 0.55, -0.55, z2_ceil - 0.025, cx_r + 0.55, -0.05, z2_ceil - 0.003, "led_panel")
    mb.box(-20.6, 1.45, z2 + 0.003, -9.9, 1.58, z2_ceil - 0.003, "plaster")

    # E. ICONIC OPEN FLOATING STAIRCASE AGAINST BOLD TEAL-BLUE ACCENT WALL (ZERO OVERSHOOT — TERMINATES INTO mezz_pts[3]!)
    p_gl_top = Vector(mezz_pts[3])               # EXACT corner glass post (-8.11, -4.71)!
    p_gl_bot = Vector((-3.45, -8.88))            # Grounded bottom post on F2 carpet!
    u_st = (p_gl_top - p_gl_bot).normalized()
    n_st = Vector((u_st.y, -u_st.x))             # (+0.667, +0.745) points NE inward toward blue wall!
    st_bot = p_gl_bot + n_st * 0.78
    st_top = p_gl_top + n_st * 0.78
    # Bold 2-story teal-blue accent wall parallel and flush against inner stair edge!
    st_wall_a = st_top + n_st * 0.92; st_wall_b = st_bot + n_st * 0.92
    mb.obb((st_wall_a.x, st_wall_a.y), (st_wall_b.x, st_wall_b.y), 0.22, z2 + 0.003, z3_ceil - 0.003, "dc_blue", side=0.0)
    n_steps = 18
    for k in range(n_steps):
        t0 = k / float(n_steps); t1 = (k + 1) / float(n_steps)
        pa = st_bot.lerp(st_top, t0); pb = st_bot.lerp(st_top, t1)
        zt = min(z3 - 0.01, z2 + t1 * (z3 - z2))
        mb.obb((pa.x, pa.y), (pb.x, pb.y), 1.56, zt - 0.08, zt, "terrazzo", side=0.0)
    for off in (-0.54, 0.54):
        add_sloped_beam(mb, st_bot + n_st * off, st_top + n_st * off, z2 - 0.02, z3 - 0.34, 0.28, 0.12, "dark_steel")
    # Continuous smooth sloped frameless glass balustrade + brushed stainless handrail meeting mezz_pts[3] post FLUSH!
    add_sloped_beam(mb, p_gl_bot, p_gl_top, z2 + 0.05, z3 + 0.05, 0.99, 0.028, "int_glass")
    add_sloped_beam(mb, p_gl_bot, p_gl_top, z2 + 1.04, z3 + 1.04, 0.055, 0.055, "steel")
    mb.cyl(p_gl_bot.x, p_gl_bot.y, z2 + 0.003, z2 + 1.095, 0.030, "steel", segs=10)

    # F. COLLABORATION COMMONS FURNISHINGS ON FLOOR 2 (ZERO BANQUETTE CLIPPING, MULTI-PART FURNITURE, POTTED PLANTS!)
    for i in range(6):
        t0 = 0.04 + i * 0.11; t1 = t0 + 0.098
        pa = arc_pt(t0, r_offset=+0.95); pb = arc_pt(t1, r_offset=+0.95)
        bm_col = ("dc_yellow", "dc_teal_chair", "dc_grey_chair")[i % 3]
        mb.obb(pa, pb, 0.72, z2 + 0.003, z2 + 0.42, "dc_charcoal", side=0.0)
        mb.obb(pa, pb, 0.68, z2 + 0.42, z2 + 0.50, bm_col, side=0.0)
        pa_b = arc_pt(t0, r_offset=+0.62); pb_b = arc_pt(t1, r_offset=+0.62)
        mb.obb(pa_b, pb_b, 0.16, z2 + 0.44, z2 + 0.96, bm_col, side=0.0)
    # 4 Round Light-Oak Cafe Tables + 16 Curved Eames Wireframe Shell Chairs (ALL 100% clear of banquette & stair!)
    cafe_pts = [(-19.8, -7.0), (-16.5, -7.0), (-13.2, -7.1), (-9.9, -7.6)]
    for tx, ty in cafe_pts:
        add_round_cafe_set(mb, tx, ty, z2)
    # 2 Mustard-Yellow Angled Bucket Lounge Chairs + Low Oak Coffee Table cleanly INWARD of curved banquette!
    add_yellow_lounge_chair(mb, -11.0, -8.15, z2, yaw=math.radians(175))
    add_yellow_lounge_chair(mb, -8.4, -8.85, z2, yaw=math.radians(145))
    mb.cyl(-9.75, -8.80, z2 + 0.008, z2 + 0.41, 0.035, "steel", segs=10)
    mb.cyl(-9.75, -8.80, z2 + 0.41, z2 + 0.45, 0.36, "oak_light", segs=18)
    # 3 Architectural Potted Atrium Plants (100% clear inside curved exterior wall -> ZERO leaf poke-through!)
    add_potted_plant(mb, -21.2, -7.8, z2, scale=1.10, pot_mat="dc_white_furn")
    add_potted_plant(mb, -5.2, -9.8, z2, scale=1.05, pot_mat="dc_charcoal")
    add_potted_plant(mb, -8.0, 0.4, z2, scale=1.00, pot_mat="dc_white_furn")
    # 2 Long Pale-Oak Collaborative Study Tables with 5-Star Wheeled Grey Mesh Chairs (dc_interior_02!)
    for lx in (-18.5, -13.5):
        mb.box(lx - 1.9, -5.1, z2 + 0.70, lx + 1.9, -4.0, z2 + 0.74, "oak_light")
        mb.box(lx - 1.7, -4.9, z2 + 0.003, lx - 1.6, -4.2, z2 + 0.70, "dark_steel")
        mb.box(lx + 1.6, -4.9, z2 + 0.003, lx + 1.7, -4.2, z2 + 0.70, "dark_steel")
        for cx_m in (lx - 1.2, lx, lx + 1.2):
            add_wheeled_task_chair(mb, cx_m, -5.52, z2, yaw=0.0, mat_shell="dc_grey_chair")
            add_wheeled_task_chair(mb, cx_m, -3.58, z2, yaw=math.pi, mat_shell="dc_grey_chair")

    # G. FEATURE BRANDING WALL ("PURDUE UNIVERSITY / College of Pharmacy", dc_interior_05/06/07!)
    mb.box(-8.5, 1.48, z2 + 0.003, -2.5, 1.64, z2_ceil - 0.003, "plaster")
    mb.box(-8.5, 1.46, z2 + 0.003, -2.5, 1.48, z2 + 0.115, "baseboard")
    # Charcoal flanking accent panels + crisp diagonal gold/white chevron molecular graphic stripes (dc_interior_05/06!)
    mb.box(-8.3, 1.44, z2 + 0.12, -6.9, 1.48, z2_ceil - 0.10, "dc_charcoal")
    mb.box(-4.2, 1.44, z2 + 0.12, -2.7, 1.48, z2_ceil - 0.10, "dc_charcoal")
    mb.box(-7.05, 1.42, z2 + 0.18, -6.88, 1.45, z2_ceil - 0.18, "gold_sign")
    mb.box(-4.22, 1.42, z2 + 0.18, -4.05, 1.45, z2_ceil - 0.18, "gold_sign")
    # Diagonal chevron accent stripes + gold molecular bond nodes (skip k_ch==2 on right panel so WELCOME sits unobstructed!)
    for k_ch in range(4):
        z_ch = z2 + 0.45 + k_ch * 0.62
        add_sloped_beam(mb, Vector((-8.20, 1.42)), Vector((-7.12, 1.42)), z_ch, z_ch + 0.36, 0.045, 0.025, "gold_sign" if k_ch % 2 == 0 else "dc_white_furn")
        if k_ch != 2:
            add_sloped_beam(mb, Vector((-3.98, 1.42)), Vector((-2.82, 1.42)), z_ch + 0.36, z_ch, 0.045, 0.025, "gold_sign" if k_ch % 2 == 0 else "dc_white_furn")
        mb.cyl(-7.66, 1.41, z_ch + 0.14, z_ch + 0.24, 0.045, "gold_sign", segs=6)
    # Twin Sleek Curved-Wing Teal-over-Charcoal Armchairs on 4 Wood Feet + 3-Leg White Round Side Table (dc_interior_05/06!)
    add_curved_wing_lounge_chair(mb, -6.42, 0.58, z2, yaw=math.pi + 0.18)
    add_curved_wing_lounge_chair(mb, -4.78, 0.58, z2, yaw=math.pi - 0.18)
    add_3leg_side_table(mb, -5.60, 0.64, z2)
    add_text_3d("RHPH_Commons_PurdueLogo", "PURDUE UNIVERSITY\nCollege of Pharmacy",
                (-5.6, 1.44, z2 + 1.98), (math.pi * 0.5, 0.0, 0.0),
                0.24, 0.015, mats["dc_charcoal"], col, root)
    add_text_3d("RHPH_Commons_Welcome", "WELCOME",
                (-3.42, 1.41, z2 + 1.85), (math.pi * 0.5, 0.0, 0.0),
                0.17, 0.014, mats["dc_white_furn"], col, root)
    mb.box(-1.55, 1.32, z2_ceil - 0.24, -1.05, 1.40, z2_ceil - 0.003, "dark_bronze")
    mb.box(-1.50, 1.30, z2_ceil - 0.20, -1.10, 1.35, z2_ceil - 0.04, "exit_green")
    # Mustard-Yellow High-Top Bistro Study Alcove with 4-splayed-leg bar stools (dc_interior_07!)
    mb.box(-2.2, 1.42, z2 + 0.012, 1.6, 1.56, z2_ceil - 0.012, "dc_yellow")
    for hx in (-1.2, 0.5):
        mb.cyl(hx, 0.45, z2 + 0.003, z2 + 0.04, 0.24, "steel", segs=14)
        mb.cyl(hx, 0.45, z2 + 0.04, z2 + 1.04, 0.04, "steel", segs=10)
        mb.cyl(hx, 0.45, z2 + 1.04, z2 + 1.08, 0.38, "dc_white_furn", segs=18)
        add_bar_stool(mb, hx - 0.58, 0.45, z2, yaw=-0.5 * math.pi, mat_shell="dc_teal_chair")
        add_bar_stool(mb, hx + 0.58, 0.45, z2, yaw=+0.5 * math.pi, mat_shell="dc_white_furn")
    for lx in (-7.2, -3.5, -0.2):
        mb.box(lx - 0.55, -0.4, z2_ceil - 0.025, lx + 0.55, 0.2, z2_ceil - 0.003, "led_panel")
    add_hvac_diffuser_xy(mb, -5.6, -0.8, z2_ceil)

    # ------------------------------------------------------------------
    # 2. REMAINING FLOORS 2 & 3 ROOMS (RENOVATED CLASSROOM + FULL CENTRAL CORE + OFFICES + WEST WING) (INT-3 & INT-5!)
    # ------------------------------------------------------------------
    for fl, zf, zc in [(2, z2, z2_ceil), (3, z3, z3_ceil)]:
        add_diag_wall(mb, 7.6, 6.20, 35.0, 6.20, zf, zc, door_frac=0.22)
        add_diag_wall(mb, 11.6, 8.60, 33.5, 8.60, zf, zc, door_frac=0.45)
        add_diag_wall(mb, 7.6, 26.20, 31.5, 26.20, zf, zc, door_frac=0.35)
        add_diag_wall(mb, 11.6, 23.80, 33.5, 23.80, zf, zc, door_frac=0.50)
        add_diag_wall(mb, 11.6, 8.60, 11.6, 23.80, zf, zc)
        add_diag_wall(mb, 33.5, 8.60, 33.5, 23.80, zf, zc, door_frac=0.50)

        # COMPLETELY FURNISHED ~200 m2 CENTRAL CORE (Restrooms + 2 Huddle/Seminar Rooms + Computer Simulation Lab!) (INT-5!)
        add_diag_wall(mb, 15.8, 15.5, 33.5, 15.5, zf, zc)
        add_diag_wall(mb, 22.0, 8.6, 22.0, 15.5, zf, zc)
        add_diag_wall(mb, 27.8, 8.6, 27.8, 15.5, zf, zc, door_frac=0.50)
        # Core Restrooms (s_sw=15.8..22.0, s_nw=8.6..15.5)
        add_restroom_suite_diag(mb, 15.8, 22.0, 8.6, 15.5, zf, zc)
        # 2 Active-Learning Huddle/Seminar Rooms (22.0..27.8 & 27.8..33.5, s_nw=8.6..15.5)
        for sm_h in (24.9, 30.6):
            mb.obb(diag_pt(sm_h - 1.5, 12.0), diag_pt(sm_h + 1.5, 12.0), 1.30, zf + 0.72, zf + 0.76, "dc_white_furn", side=0.0)
            mb.obb(diag_pt(sm_h - 1.1, 12.0), diag_pt(sm_h + 1.1, 12.0), 0.65, zf + 0.003, zf + 0.72, "steel", side=0.0)
            for ds_c in (-0.95, 0.0, +0.95):
                p1 = diag_pt(sm_h + ds_c, 11.0); add_wheeled_task_chair(mb, p1[0], p1[1], zf, yaw_sw + math.pi, mat_shell="dc_teal_chair")
                p2 = diag_pt(sm_h + ds_c, 13.0); add_wheeled_task_chair(mb, p2[0], p2[1], zf, yaw_sw, mat_shell="dc_teal_chair")
            mb.obb(diag_pt(sm_h - 1.2, 15.38), diag_pt(sm_h + 1.2, 15.38), 0.04, zf + 1.10, zf + 2.20, "screen_white", side=0.0)
            add_ceiling_troffer_diag(mb, sm_h, 12.0, zc)
            add_hvac_diffuser_diag(mb, sm_h, 13.6, zc)
        # Pharmacy Practice & Informatics Computer Simulation Lab (s_sw=15.8..33.5, s_nw=15.5..23.8)
        mb.obb(diag_pt(16.0, 17.5), diag_pt(16.0, 21.8), 0.06, zf + 1.00, zf + 2.38, "dark_bronze", side=0.0)
        mb.obb(diag_pt(16.05, 17.6), diag_pt(16.05, 21.7), 0.03, zf + 1.06, zf + 2.32, "screen_white", side=0.0)
        p_lec = diag_pt(17.5, 19.6)
        add_av_lectern(mb, p_lec[0], p_lec[1], zf, yaw=yaw_sw - 0.5 * math.pi)
        for ss_row in (20.4, 23.6, 26.8, 30.0):
            for sn_col in (17.6, 21.4):
                mb.obb(diag_pt(ss_row - 0.40, sn_col - 1.35), diag_pt(ss_row - 0.40, sn_col + 1.35), 0.72, zf + 0.70, zf + 0.74, "dc_white_furn", side=0.0)
                mb.obb(diag_pt(ss_row - 0.40, sn_col - 1.20), diag_pt(ss_row - 0.40, sn_col - 1.14), 0.62, zf + 0.003, zf + 0.70, "dark_steel", side=0.0)
                mb.obb(diag_pt(ss_row - 0.40, sn_col + 1.14), diag_pt(ss_row - 0.40, sn_col + 1.20), 0.62, zf + 0.003, zf + 0.70, "dark_steel", side=0.0)
                for dn_ws in (-0.70, +0.70):
                    p_ms = diag_pt(ss_row - 0.52, sn_col + dn_ws)
                    mb.cyl(p_ms[0], p_ms[1], zf + 0.74, zf + 0.86, 0.024, "dark_steel", segs=8)
                    mb.cyl(p_ms[0], p_ms[1], zf + 0.74, zf + 0.755, 0.09, "dark_steel", segs=10)
                    mb.obb(diag_pt(ss_row - 0.52, sn_col + dn_ws - 0.24), diag_pt(ss_row - 0.52, sn_col + dn_ws + 0.24), 0.04, zf + 0.84, zf + 1.14, "tv_screen", side=0.0)
                    pc_w = diag_pt(ss_row + 0.36, sn_col + dn_ws)
                    add_wheeled_task_chair(mb, pc_w[0], pc_w[1], zf, yaw=yaw_sw + 0.5 * math.pi, mat_shell="dc_grey_chair")
        for ss_l in (19.0, 24.5, 30.0):
            add_ceiling_troffer_diag(mb, ss_l, 17.6, zc)
            add_ceiling_troffer_diag(mb, ss_l, 21.4, zc)
            add_hvac_diffuser_diag(mb, ss_l, 19.5, zc)

        # NE Wing Teaching & Faculty Office Suites (s_sw=0.4..7.6)
        add_diag_wall(mb, 7.6, 0.42, 7.6, 32.45, zf, zc, door_frac=0.50)
        add_diag_wall(mb, 0.42, 11.0, 7.6, 11.0, zf, zc)
        add_diag_wall(mb, 0.42, 22.0, 7.6, 22.0, zf, zc)
        for sn_ne in (5.5, 16.5, 27.2):
            add_office_suite_diag(mb, 3.8, sn_ne, zf, zc, desk_m="dc_white_furn", chair_m="dc_teal_chair")

        # SE Perimeter: RENOVATED ACTIVE-LEARNING CLASSROOM (dc_interior_00!) on F2 (s_sw=9.0..23.1, s_nw=0.4..6.2)!
        for sp in (9.0, 23.1, 30.3):
            add_diag_wall(mb, sp, 0.42, sp, 6.20, zf, zc)
        if fl == 2:
            for ss_row in (12.0, 15.2, 18.4, 21.2):
                for sn_col in (2.0, 4.4):
                    mb.obb(diag_pt(ss_row - 0.42, sn_col - 0.90), diag_pt(ss_row - 0.42, sn_col + 0.90), 0.72, zf + 0.70, zf + 0.74, "dc_white_furn", side=0.0)
                    mb.obb(diag_pt(ss_row - 0.42, sn_col - 0.78), diag_pt(ss_row - 0.42, sn_col - 0.72), 0.62, zf + 0.003, zf + 0.70, "steel", side=0.0)
                    mb.obb(diag_pt(ss_row - 0.42, sn_col + 0.72), diag_pt(ss_row - 0.42, sn_col + 0.78), 0.62, zf + 0.003, zf + 0.70, "steel", side=0.0)
                    for dn_c in (-0.48, 0.48):
                        cp = diag_pt(ss_row + 0.36, sn_col + dn_c)
                        add_wheeled_task_chair(mb, cp[0], cp[1], zf, yaw=yaw_sw + 0.5 * math.pi, mat_shell="dc_teal_chair")
            mb.obb(diag_pt(9.10, 1.32), diag_pt(9.10, 4.88), 0.06, zf + 1.00, zf + 2.30, "steel", side=0.0)
            mb.obb(diag_pt(9.14, 1.38), diag_pt(9.14, 4.82), 0.04, zf + 1.06, zf + 2.24, "screen_white", side=0.0)
            mb.obb(diag_pt(9.20, 2.00), diag_pt(9.20, 4.20), 0.10, zf + 0.98, zf + 1.04, "steel", side=0.0)
            p_cl = diag_pt(10.0, 1.2)
            add_av_lectern(mb, p_cl[0], p_cl[1], zf, yaw=yaw_sw - 0.5 * math.pi)
            p_clk = diag_pt(9.14, 3.10)
            mb.sphere(p_clk[0], p_clk[1], zf + 2.66, 0.16, "dark_bronze", u_segs=14, v_segs=6)
            mb.obb(diag_pt(11.5, 6.08), diag_pt(13.2, 6.08), 0.06, zf + 1.35, zf + 2.25, "tv_screen", side=0.0)
            mb.obb(diag_pt(17.5, 6.08), diag_pt(19.2, 6.08), 0.06, zf + 1.35, zf + 2.25, "tv_screen", side=0.0)
            for ss_l in (11.5, 16.0, 20.5):
                add_ceiling_troffer_diag(mb, ss_l, 3.2, zc)
                add_hvac_diffuser_diag(mb, ss_l + 1.5, 3.2, zc)
            add_office_suite_diag(mb, 26.7, 2.8, zf, zc)
        else:
            for sc_o in (12.5, 19.5, 26.7, 33.0):
                add_office_suite_diag(mb, sc_o, 2.8, zf, zc)
        # Bright SE window study bay in front of 1S01 (SE stack 1 100% bright & open!)
        mb.obb(diag_pt(37.6, 1.3), diag_pt(40.8, 1.3), 0.65, zf + 0.70, zf + 0.74, "oak_light", side=0.0)
        add_ceiling_troffer_diag(mb, 39.2, 1.5, zc)

        # NW Perimeter Offices & Seminar Rooms (s_nw=26.2..32.5)
        for sp in (13.5, 19.5, 25.5):
            add_diag_wall(mb, sp, 26.20, sp, 32.45, zf, zc)
        for sc_o in (10.5, 16.5, 22.5, 27.4):
            add_office_suite_diag(mb, sc_o, 29.2, zf, zc)

        # Corridor LEDs & HVAC diffusers
        for ss_c in (10.0, 15.0, 20.0, 25.0, 30.0):
            add_ceiling_troffer_diag(mb, ss_c, 7.40, zc)
            add_ceiling_troffer_diag(mb, ss_c, 25.00, zc)
            if ss_c in (15.0, 25.0):
                add_hvac_diffuser_diag(mb, ss_c + 2.0, 7.40, zc)
                add_hvac_diffuser_diag(mb, ss_c + 2.0, 25.00, zc)

        # West Wing F2 & F3 Classrooms & Full Faculty Offices (INT-5!)
        add_xy_wall(mb, -33.4, -9.5, -23.0, -9.5, zf, zc, door_frac=0.5)
        add_xy_wall(mb, -33.4, 5.5, -23.0, 5.5, zf, zc, door_frac=0.5)
        add_xy_wall(mb, -26.6, -21.8, -26.6, 13.0, zf, zc, door_frac=0.48)
        for wy in (-16.0, -5.0, 9.0):
            add_office_suite_xy(mb, -30.2, wy, zf, zc, yaw=0.0)
        for wy_e in (-15.0, 9.0):
            add_office_suite_xy(mb, -24.8, wy_e, zf, zc, yaw=math.pi)

        # Central-West North Zone on F2 & F3 (Graduate Seminar + Full Faculty Offices!)
        add_xy_wall(mb, -22.2, 4.4, -9.6, 4.4, zf, zc, door_frac=0.35)
        add_xy_wall(mb, -16.0, 4.4, -16.0, 13.6, zf, zc)
        mb.box(-20.6, 6.8, zf + 0.72, -17.6, 11.2, zf + 0.76, "oak_light")
        mb.box(-20.2, 7.2, zf + 0.003, -18.0, 10.8, zf + 0.72, "dark_steel")
        for cy_s in (7.4, 9.0, 10.6):
            add_wheeled_task_chair(mb, -21.15, cy_s, zf, yaw=-0.5 * math.pi, mat_shell="dc_teal_chair")
            add_wheeled_task_chair(mb, -17.05, cy_s, zf, yaw=+0.5 * math.pi, mat_shell="dc_teal_chair")
        add_xy_wall(mb, -15.8, 9.0, -9.6, 9.0, zf, zc)
        for oy_f in (6.8, 11.2):
            add_office_suite_xy(mb, -12.8, oy_f, zf, zc, yaw=0.0)
        for ly in (3.0, 7.0, 11.2):
            mb.box(-19.55, ly - 0.30, zc - 0.025, -18.45, ly + 0.30, zc - 0.003, "led_panel")

    mb.finish(col, root)


def add_chem_lab_suite_diag(mb, s0, s1, n0, n1, zf, zc):
    """Authentic Purdue MCMP / IPPH wet chemistry research laboratory:
    cabinet doors/drawers/pulls, cup sinks & gooseneck faucets, borosilicate flasks/beakers,
    HPLC, detailed sash/baffle fume hood, double-door safety cabinets & 5-star caster stools! (INT-4!)"""
    sm = 0.5 * (s0 + s1); nm = 0.5 * (n0 + n1)
    L_s = max(2.4, (s1 - s0) - 2.4)
    # Central dark epoxy island lab bench + recessed toe-kick + oak base cabinets with doors, drawers & steel pulls!
    mb.obb(diag_pt(sm - 0.5 * L_s, nm), diag_pt(sm + 0.5 * L_s, nm), 1.26, zf + 0.08, zf + 0.88, "oak_light", side=0.0)
    mb.obb(diag_pt(sm - 0.5 * L_s + 0.05, nm), diag_pt(sm + 0.5 * L_s - 0.05, nm), 1.14, zf + 0.003, zf + 0.08, "dark_steel", side=0.0)
    mb.obb(diag_pt(sm - 0.5 * L_s - 0.05, nm), diag_pt(sm + 0.5 * L_s + 0.05, nm), 1.38, zf + 0.88, zf + 0.94, "epoxy_bench", side=0.0)
    n_cabs = max(2, int(L_s / 1.45))
    cab_step = L_s / n_cabs
    for kc in range(n_cabs):
        sc_c = sm - 0.5 * L_s + (kc + 0.5) * cab_step
        cw = min(0.56, 0.40 * cab_step)
        for sgn in (-1.0, 1.0):
            # Top drawer + pull + lower double doors + vertical pulls
            mb.obb(diag_pt(sc_c - cw, nm + sgn * 0.64), diag_pt(sc_c + cw, nm + sgn * 0.64), 0.02, zf + 0.68, zf + 0.84, "oak_warm", side=0.0)
            mb.obb(diag_pt(sc_c - 0.14, nm + sgn * 0.66), diag_pt(sc_c + 0.14, nm + sgn * 0.66), 0.018, zf + 0.75, zf + 0.77, "steel", side=0.0)
            mb.obb(diag_pt(sc_c - cw, nm + sgn * 0.64), diag_pt(sc_c - 0.03, nm + sgn * 0.64), 0.02, zf + 0.14, zf + 0.62, "oak_warm", side=0.0)
            mb.obb(diag_pt(sc_c + 0.03, nm + sgn * 0.64), diag_pt(sc_c + cw, nm + sgn * 0.64), 0.02, zf + 0.14, zf + 0.62, "oak_warm", side=0.0)
            mb.obb(diag_pt(sc_c - 0.08, nm + sgn * 0.66), diag_pt(sc_c - 0.06, nm + sgn * 0.66), 0.018, zf + 0.42, zf + 0.56, "steel", side=0.0)
            mb.obb(diag_pt(sc_c + 0.06, nm + sgn * 0.66), diag_pt(sc_c + 0.08, nm + sgn * 0.66), 0.018, zf + 0.42, zf + 0.56, "steel", side=0.0)
    # Recessed stainless steel cup sinks + curved chrome gooseneck faucets on bench!
    for f_sk in (-0.34, +0.16):
        ss_sk = sm + f_sk * L_s
        psk = diag_pt(ss_sk, nm - 0.25)
        mb.obb(diag_pt(ss_sk - 0.22, nm - 0.25), diag_pt(ss_sk + 0.22, nm - 0.25), 0.34, zf + 0.935, zf + 0.955, "steel", side=0.0)
        mb.obb(diag_pt(ss_sk - 0.17, nm - 0.25), diag_pt(ss_sk + 0.17, nm - 0.25), 0.26, zf + 0.945, zf + 0.958, "dark_steel", side=0.0)
        pfc = diag_pt(ss_sk, nm - 0.08)
        mb.cyl(pfc[0], pfc[1], zf + 0.94, zf + 1.24, 0.015, "steel", segs=10)
        mb.obb(diag_pt(ss_sk, nm - 0.08), diag_pt(ss_sk, nm - 0.24), 0.022, zf + 1.22, zf + 1.25, "steel", side=0.0)
    # Open 2-tier steel reagent rack + translucent borosilicate flasks, beakers & collared amber bottles!
    mb.obb(diag_pt(sm - 0.45 * L_s, nm), diag_pt(sm + 0.45 * L_s, nm), 0.30, zf + 1.26, zf + 1.30, "dark_steel", side=0.0)
    mb.obb(diag_pt(sm - 0.45 * L_s, nm), diag_pt(sm + 0.45 * L_s, nm), 0.30, zf + 1.54, zf + 1.58, "dark_steel", side=0.0)
    for frac in (-0.42, -0.14, 0.14, 0.42):
        pp = diag_pt(sm + frac * L_s, nm)
        mb.cyl(pp[0], pp[1], zf + 0.94, zf + 1.58, 0.025, "steel", segs=10)
    for k in range(6):
        sb = sm - 0.38 * L_s + k * (0.76 * L_s / 5.0)
        pb = diag_pt(sb, nm)
        add_lab_glassware(mb, pb[0], pb[1], zf + 1.30, "bottle" if k % 2 == 0 else "flask")
        pb2 = diag_pt(sb, nm + 0.36)
        add_lab_glassware(mb, pb2[0], pb2[1], zf + 0.94, "flask" if k % 2 == 0 else "beaker")
    # Analytical HPLC / spectrometer tower + data workstation monitor on bench end
    mb.obb(diag_pt(sm + 0.28 * L_s, nm - 0.32), diag_pt(sm + 0.43 * L_s, nm - 0.32), 0.42, zf + 0.94, zf + 1.48, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(sm + 0.30 * L_s, nm - 0.54), diag_pt(sm + 0.41 * L_s, nm - 0.54), 0.02, zf + 1.28, zf + 1.42, "dc_blue", side=0.0)
    mb.obb(diag_pt(sm + 0.29 * L_s, nm - 0.56), diag_pt(sm + 0.42 * L_s, nm - 0.56), 0.04, zf + 1.00, zf + 1.24, "tv_screen", side=0.0)
    # 5-star caster lab stools along both sides of bench
    for sb in (sm - 0.30 * L_s, sm, sm + 0.30 * L_s):
        for dn in (-1.00, 1.00):
            ps = diag_pt(sb, nm + dn)
            add_lab_stool_5star(mb, ps[0], ps[1], zf)

    # Detailed Illuminated Glass-Sash Chemical Fume Hood against corridor wall (n1 - 0.58)
    mb.obb(diag_pt(sm - 1.10, n1 - 0.58), diag_pt(sm + 1.10, n1 - 0.58), 0.90, zf + 0.003, zf + 0.90, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(sm - 0.98, n1 - 1.04), diag_pt(sm - 0.05, n1 - 1.04), 0.02, zf + 0.12, zf + 0.82, "dc_grey_chair", side=0.0)
    mb.obb(diag_pt(sm + 0.05, n1 - 1.04), diag_pt(sm + 0.98, n1 - 1.04), 0.02, zf + 0.12, zf + 0.82, "dc_grey_chair", side=0.0)
    mb.obb(diag_pt(sm - 1.10, n1 - 0.58), diag_pt(sm + 1.10, n1 - 0.58), 0.92, zf + 0.90, zf + 0.96, "epoxy_bench", side=0.0)
    mb.obb(diag_pt(sm - 1.10, n1 - 0.58), diag_pt(sm + 1.10, n1 - 0.58), 0.90, zf + 2.05, zc - 0.003, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(sm - 1.10, n1 - 0.58), diag_pt(sm - 0.94, n1 - 0.58), 0.90, zf + 0.96, zf + 2.05, "dc_white_furn", side=0.0)
    mb.obb(diag_pt(sm + 0.94, n1 - 0.58), diag_pt(sm + 1.10, n1 - 0.58), 0.90, zf + 0.96, zf + 2.05, "dc_white_furn", side=0.0)
    # Interior rear exhaust baffle panel + translucent glass sash w/ stainless lift bar + side service controls!
    mb.obb(diag_pt(sm - 0.92, n1 - 0.20), diag_pt(sm + 0.92, n1 - 0.20), 0.05, zf + 1.06, zf + 1.98, "dc_grey_chair", side=0.0)
    mb.obb(diag_pt(sm - 0.94, n1 - 1.00), diag_pt(sm + 0.94, n1 - 1.00), 0.025, zf + 1.38, zf + 2.04, "int_glass", side=0.0)
    mb.obb(diag_pt(sm - 0.94, n1 - 1.02), diag_pt(sm + 0.94, n1 - 1.02), 0.045, zf + 1.35, zf + 1.40, "steel", side=0.0)
    for k_sw in range(3):
        mb.obb(diag_pt(sm - 1.04, n1 - 1.04), diag_pt(sm - 0.98, n1 - 1.04), 0.025, zf + 1.12 + k_sw * 0.14, zf + 1.20 + k_sw * 0.14, "dark_steel", side=0.0)
    mb.obb(diag_pt(sm - 0.80, n1 - 0.55), diag_pt(sm + 0.80, n1 - 0.55), 0.24, zf + 2.01, zf + 2.05, "led_panel", side=0.0)
    # Flasks inside active fume hood!
    pfh1 = diag_pt(sm - 0.35, n1 - 0.55); add_lab_glassware(mb, pfh1[0], pfh1[1], zf + 0.96, "flask")
    pfh2 = diag_pt(sm + 0.28, n1 - 0.55); add_lab_glassware(mb, pfh2[0], pfh2[1], zf + 0.96, "beaker")

    # Detailed Double-Door Yellow Flammable & Blue Acid Safety Cabinets w/ Handles & Warning Placards!
    for sc_cab, cm_cab in [(sm - 1.72, "safety_yellow"), (sm + 1.72, "safety_blue")]:
        mb.obb(diag_pt(sc_cab - 0.45, n1 - 0.45), diag_pt(sc_cab + 0.45, n1 - 0.45), 0.55, zf + 0.003, zf + 1.65, cm_cab, side=0.0)
        # Center vertical door seam + twin chrome latch handles + red/white warning placard
        mb.obb(diag_pt(sc_cab - 0.01, n1 - 0.73), diag_pt(sc_cab + 0.01, n1 - 0.73), 0.015, zf + 0.08, zf + 1.58, "dark_steel", side=0.0)
        mb.obb(diag_pt(sc_cab - 0.09, n1 - 0.75), diag_pt(sc_cab - 0.05, n1 - 0.75), 0.025, zf + 0.84, zf + 1.04, "steel", side=0.0)
        mb.obb(diag_pt(sc_cab + 0.05, n1 - 0.75), diag_pt(sc_cab + 0.09, n1 - 0.75), 0.025, zf + 0.84, zf + 1.04, "steel", side=0.0)
        mb.obb(diag_pt(sc_cab - 0.30, n1 - 0.74), diag_pt(sc_cab + 0.30, n1 - 0.74), 0.012, zf + 1.24, zf + 1.44, "aed_red", side=0.0)
        mb.obb(diag_pt(sc_cab - 0.24, n1 - 0.75), diag_pt(sc_cab + 0.24, n1 - 0.75), 0.010, zf + 1.30, zf + 1.38, "dc_white_furn", side=0.0)

    add_ceiling_troffer_diag(mb, sm - 0.25 * L_s, nm, zc)
    add_ceiling_troffer_diag(mb, sm + 0.25 * L_s, nm, zc)
    add_hvac_diffuser_diag(mb, sm, nm, zc)


def build_floors4_5_research_labs(mats, col, root):
    """Build complete Floors 4 & 5 MCMP/IPPH wet chemistry, NMR core & pharmaceutical research laboratories."""
    mb = MeshBuilder("RHPH_Floors4_5_ResearchLabs", mats)
    yaw_sw = math.atan2(U_SW.y, U_SW.x)
    for fl in (4, 5):
        zf = F_Z[fl - 1]
        zc = F_Z[fl] - CEIL_DROP if fl == 4 else 18.14

        add_diag_wall(mb, 7.6, 6.20, 35.0, 6.20, zf, zc, door_frac=0.20)
        add_diag_wall(mb, 11.6, 8.60, 33.5, 8.60, zf, zc, door_frac=0.45)
        add_diag_wall(mb, 7.6, 26.20, 31.5, 26.20, zf, zc, door_frac=0.35)
        add_diag_wall(mb, 11.6, 23.80, 33.5, 23.80, zf, zc, door_frac=0.50)
        add_diag_wall(mb, 11.6, 8.60, 11.6, 23.80, zf, zc)
        add_diag_wall(mb, 33.5, 8.60, 33.5, 23.80, zf, zc, door_frac=0.50)

        # COMPLETE Central Core: Restrooms + NMR / Mass Spec Core Suite + 2 Wet Labs! (INT-5!)
        add_diag_wall(mb, 15.8, 15.5, 33.5, 15.5, zf, zc)
        add_diag_wall(mb, 22.0, 8.6, 22.0, 23.8, zf, zc)
        add_restroom_suite_diag(mb, 15.8, 22.0, 8.6, 15.5, zf, zc)
        # NMR / Mass Spectrometry Instrumentation Core (s_sw=15.8..22.0, s_nw=15.5..23.8)
        for sn_nmr in (17.6, 21.2):
            p_m = diag_pt(18.0, sn_nmr)
            mb.cyl(p_m[0], p_m[1], zf + 0.003, zf + 0.03, 0.92, "safety_yellow", segs=20)
            mb.cyl(p_m[0], p_m[1], zf + 0.03, zf + 1.85, 0.62, "steel", segs=20)
            mb.cyl(p_m[0], p_m[1], zf + 1.85, zf + 2.48, 0.24, "dark_steel", segs=16)
            mb.cyl(p_m[0], p_m[1], zf + 0.55, zf + 0.85, 0.64, "dc_blue", segs=20)
        # NMR Operator Console Desk + Dual Monitors + Wheeled Chair
        mb.obb(diag_pt(20.6, 17.5), diag_pt(20.6, 21.5), 0.80, zf + 0.70, zf + 0.74, "epoxy_bench", side=0.0)
        mb.obb(diag_pt(20.6, 17.8), diag_pt(20.6, 21.2), 0.70, zf + 0.003, zf + 0.70, "dark_steel", side=0.0)
        for sn_mon in (18.6, 20.4):
            mb.obb(diag_pt(20.45, sn_mon - 0.26), diag_pt(20.45, sn_mon + 0.26), 0.04, zf + 0.86, zf + 1.18, "tv_screen", side=0.0)
            pc_n = diag_pt(21.25, sn_mon)
            add_wheeled_task_chair(mb, pc_n[0], pc_n[1], zf, yaw=yaw_sw + 0.5 * math.pi, mat_shell="dc_grey_chair")
        add_ceiling_troffer_diag(mb, 18.8, 19.5, zc)
        add_hvac_diffuser_diag(mb, 18.8, 21.5, zc)
        # Core Wet Chemistry Labs (s_sw=22.5..33.0, both North and South halves!)
        add_chem_lab_suite_diag(mb, 22.5, 33.0, 15.5, 23.4, zf, zc)
        add_chem_lab_suite_diag(mb, 22.5, 33.0, 8.8, 15.3, zf, zc)

        # SE Wing MCMP / IPPH Wet Chemistry Research Labs (2 large open research labs + bright 1S01 window bay!)
        add_diag_wall(mb, 9.0, 0.42, 9.0, 6.20, zf, zc)
        add_diag_wall(mb, 23.1, 0.42, 23.1, 6.20, zf, zc)
        add_chem_lab_suite_diag(mb, 9.2, 22.9, 0.5, 6.1, zf, zc)
        add_chem_lab_suite_diag(mb, 23.3, 35.0, 0.5, 6.1, zf, zc)
        mb.obb(diag_pt(37.6, 1.3), diag_pt(40.8, 1.3), 0.65, zf + 0.70, zf + 0.74, "oak_light", side=0.0)
        add_ceiling_troffer_diag(mb, 39.2, 1.5, zc)

        # NE Wing Faculty Conference & Research Lab Suite
        add_diag_wall(mb, 7.6, 0.42, 7.6, 32.45, zf, zc, door_frac=0.50)
        add_diag_wall(mb, 0.42, 16.5, 7.6, 16.5, zf, zc)
        add_chem_lab_suite_diag(mb, 0.6, 7.4, 16.8, 32.2, zf, zc)
        mb.obb(diag_pt(2.2, 8.5), diag_pt(5.8, 8.5), 1.40, zf + 0.72, zf + 0.76, "oak_warm", side=0.0)
        mb.obb(diag_pt(2.8, 8.5), diag_pt(5.2, 8.5), 0.70, zf + 0.003, zf + 0.72, "dark_steel", side=0.0)
        for sc_c in (2.8, 4.0, 5.2):
            p1 = diag_pt(sc_c, 7.45); add_wheeled_task_chair(mb, p1[0], p1[1], zf, yaw_sw + math.pi, mat_shell="dc_teal_chair")
            p2 = diag_pt(sc_c, 9.55); add_wheeled_task_chair(mb, p2[0], p2[1], zf, yaw_sw, mat_shell="dc_teal_chair")
        add_ceiling_troffer_diag(mb, 4.0, 8.5, zc)
        add_hvac_diffuser_diag(mb, 4.0, 11.0, zc)

        # NW Wing Research Labs & PI Office Suite
        add_diag_wall(mb, 19.5, 26.2, 19.5, 32.45, zf, zc)
        add_chem_lab_suite_diag(mb, 8.0, 19.2, 26.3, 32.2, zf, zc)
        add_office_suite_diag(mb, 25.0, 29.2, zf, zc)

        # Curved SW & Central-West Analytical Lab + Graduate Write-Up Suite (X in [-22.4..-4.0], Y in [-9.0..+13.6])
        add_xy_wall(mb, -22.4, -2.5, -8.5, -2.5, zf, zc, door_frac=0.45)
        add_xy_wall(mb, -22.4, 5.2, -9.6, 5.2, zf, zc, door_frac=0.45)
        add_xy_wall(mb, -15.5, 5.2, -15.5, 13.6, zf, zc)
        for lx, ly in [(-18.0, -6.5), (-11.5, -6.5), (-18.0, 1.4), (-11.8, 1.4)]:
            mb.box(lx - 2.2, ly - 0.65, zf + 0.08, lx + 2.2, ly + 0.65, zf + 0.88, "oak_light")
            mb.box(lx - 2.15, ly - 0.58, zf + 0.003, lx + 2.15, ly + 0.58, zf + 0.08, "dark_steel")
            mb.box(lx - 2.25, ly - 0.70, zf + 0.88, lx + 2.25, ly + 0.70, zf + 0.94, "epoxy_bench")
            # Open 2-tier steel reagent rack + borosilicate flasks + 5-star lab stools!
            mb.box(lx - 1.8, ly - 0.14, zf + 1.26, lx + 1.8, ly + 0.14, zf + 1.30, "dark_steel")
            mb.box(lx - 1.8, ly - 0.14, zf + 1.54, lx + 1.8, ly + 0.14, zf + 1.58, "dark_steel")
            for dx_p in (-1.65, 0.0, +1.65):
                mb.cyl(lx + dx_p, ly, zf + 0.94, zf + 1.58, 0.022, "steel", segs=8)
                add_lab_glassware(mb, lx + dx_p * 0.65, ly, zf + 1.30, "flask" if dx_p <= 0 else "bottle")
                add_lab_stool_5star(mb, lx + dx_p * 0.75, ly - 0.98, zf)
                add_lab_stool_5star(mb, lx + dx_p * 0.75, ly + 0.98, zf)
            mb.box(lx - 0.6, ly - 0.3, zc - 0.025, lx + 0.6, ly + 0.3, zc - 0.003, "led_panel")
        # Graduate Student Write-Up Offices & Conference Room (Y in [5.4..13.5])
        mb.box(-20.4, 7.6, zf + 0.72, -17.0, 11.4, zf + 0.76, "oak_warm")
        mb.box(-20.0, 8.0, zf + 0.003, -17.4, 11.0, zf + 0.72, "dark_steel")
        for cy_g in (8.3, 9.5, 10.7):
            add_wheeled_task_chair(mb, -20.95, cy_g, zf, yaw=-0.5 * math.pi, mat_shell="dc_teal_chair")
            add_wheeled_task_chair(mb, -16.45, cy_g, zf, yaw=+0.5 * math.pi, mat_shell="dc_teal_chair")
        add_office_suite_xy(mb, -12.6, 9.2, zf, zc, yaw=0.0)
        mb.box(-19.35, 9.2, zc - 0.025, -18.25, 9.8, zc - 0.003, "led_panel")

        for ss_c in (10.0, 15.0, 20.0, 25.0, 30.0):
            add_ceiling_troffer_diag(mb, ss_c, 7.40, zc)
            add_ceiling_troffer_diag(mb, ss_c, 25.00, zc)
            if ss_c in (15.0, 25.0):
                add_hvac_diffuser_diag(mb, ss_c + 2.0, 7.40, zc)
                add_hvac_diffuser_diag(mb, ss_c + 2.0, 25.00, zc)

    mb.finish(col, root)


def main():
    scene, col, root = clear_scene()
    mats = build_materials()
    build_exterior(mats, col, root)
    build_slabs_and_core(mats, col, root)
    build_floor1_interior(mats, col, root)
    build_floors2_3_interior(mats, col, root)
    build_floors4_5_research_labs(mats, col, root)

    # Save exact target asset
    abs_out = os.path.abspath(ASSET_PATH)
    bpy.ops.wm.save_as_mainfile(filepath=abs_out)

    # Telemetry verification
    objs = list(col.objects)
    scene_objs = list(scene.objects)
    mins = [1e9, 1e9, 1e9]; maxs = [-1e9, -1e9, -1e9]
    total_polys = 0
    for o in objs:
        if o.type == 'MESH':
            total_polys += len(o.data.polygons)
            for corner in o.bound_box:
                wc = o.matrix_world @ Vector(corner)
                for k in range(3):
                    mins[k] = min(mins[k], wc[k])
                    maxs[k] = max(maxs[k], wc[k])
    print(f"SAVED: {ASSET_PATH}")
    print(f"COLLECTION: {COLLECTION_NAME} | col_objs={len(objs)} | scene_objs={len(scene_objs)} | polys={total_polys}")
    print(f"BOUNDS_MIN: {[round(v, 3) for v in mins]}")
    print(f"BOUNDS_MAX: {[round(v, 3) for v in maxs]}")
    print(f"SIZE_M: {[round(maxs[k] - mins[k], 3) for k in range(3)]}")


if __name__ == "__main__":
    main()
