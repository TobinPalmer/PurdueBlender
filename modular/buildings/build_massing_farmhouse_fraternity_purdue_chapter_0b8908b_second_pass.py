"""Second-Pass High-Fidelity Procedural Builder for FarmHouse Fraternity, Purdue Chapter.
Building ID: massing_farmhouse_fraternity_purdue_chapter_0b8908b
Address:     1028 Mitch Daniels Blvd (formerly 1028 W. State St.), West Lafayette, IN 47906
Architect:   KJG Architecture / Shiel Sexton (2016 ground-up rebuild, 26,000 sq ft, 4 stories + basement)
Manifest:    Scene Building_massing_farmhouse_fraternity_purdue_chapter_0b8908b
             Collection Asset_massing_farmhouse_fraternity_purdue_chapter_0b8908b
             Identity campus world space (meters), exact OSM Way 301923755 L-shaped footprint.
"""
import hashlib
import json
import math
import os
import bmesh
import bpy
from mathutils import Matrix, Vector

BUILDING_ID = "massing_farmhouse_fraternity_purdue_chapter_0b8908b"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
OUT_BLEND = f"modular/buildings/{BUILDING_ID}.blend"
TEX_DIR = f"audit/{BUILDING_ID}/second_pass/textures"

# Exact campus world coordinate frame (OSM Way 301923755, +0.55 deg CCW around (-492.66, -319.39))
ORIG_X, ORIG_Y = -492.66, -319.39
THETA = math.radians(0.55)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def to_world(u: float, v: float, z: float) -> Vector:
    return Vector((ORIG_X + u * COS_T - v * SIN_T, ORIG_Y + u * SIN_T + v * COS_T, z))


# Calibrated structural dimensions in local (u, v) frame (m)
T_EXT = 0.36
U_W = -13.88       # West gable end of South Wing
U_SW_J = -7.50     # Step South to South-Center projecting cross-gable
U_SC_E = 0.12      # East edge of South-Center gable / start of SE wrap porch
U_SE_C0 = 7.30     # South end of 45-deg SE brick chamfer
U_E_PORCH = 11.20  # East brick wall behind SE wrap porch (North end of 45-deg chamfer at v=-13.40)
U_E_REC = 11.45    # Mid-East recessed balcony wall
U_E_OUT = 12.20    # Projecting East cross-gable walls (South-Center & NE)
U_IN_E = -1.16     # West courtyard brick wall of East Wing (width = 13.36m, ridge u = +5.52)

V_S_SW = -17.86    # SW flush bay South brick wall
V_S_GC = -18.34    # South-Center projecting cross-gable brick wall
V_S_PORCH = -17.30 # SE porch-backed South brick wall
V_SE_C1 = -13.40   # North end of 45-deg SE brick chamfer
V_E_G1S = -5.76    # South edge of East South-Center cross-gable / North edge of SE wrap porch
V_E_G1N = 1.20     # North edge of East South-Center cross-gable / South edge of Mid-East balcony bay
V_E_G2N = 9.20     # North edge of Mid-East balcony bay / South edge of NE cross-gable
V_N = 15.92        # North brick gable end of East Wing
V_IN_S = -5.24     # North courtyard brick wall of South Wing (depth = 12.62m, ridge v = -11.55)

# Roof ridge axes
U_RIDGE_E = 0.5 * (U_IN_E + U_E_OUT)   # +5.52m
V_RIDGE_S = 0.5 * (V_S_SW + V_IN_S)    # -11.55m

# Vertical floor & roof datums (m, Z = 0.00 = campus ground grade)
Z_BSMT = -3.05
Z_BSMT_CLG = -0.26
Z_F1 = 0.18
Z_C1 = 3.46
Z_F2 = 3.76
Z_C2 = 6.58
Z_F3 = 6.86
Z_C3 = 9.68
Z_F4 = 9.86
Z_EAVE = 12.42
Z_C4 = 12.14
Z_RIDGE = 16.18
Z_GABLE_LG = 15.18
Z_GABLE_MD = 14.68
Z_PORCH_FL = 0.24
Z_PORCH_EAVE = 3.42


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials + Self-Contained Packed RGBA Textures
# ---------------------------------------------------------------------------
def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def _solid_mat(name: str, rgba, rough: float = 0.55, metal: float = 0.0,
               spec: float = 0.5, coat: float = 0.0, emission=None, em_str: float = 0.0):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None and em_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = em_str
    m.diffuse_color = rgba
    return m


def _pack_png(mat_name: str, filename: str, rough: float = 0.62, metal: float = 0.0,
              em_str: float = 0.0, spec: float = 0.45):
    m, nt, bsdf = _new_mat(mat_name)
    abspath = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(abspath, check_existing=False)
    img.name = mat_name + "_Img"
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if em_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = em_str
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    mats = {}

    # 1. Variegated Purdue Red-Brown Running-Bond Brick (photo-matched to KJG & Street View!)
    m, nt, bsdf = _new_mat("FH_Brick_Red")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Use Object-space XY+Z projection via box mapping or clean UV scale (world meters -> brick courses!)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.22
    bt.inputs["Row Height"].default_value = 0.075
    bt.inputs["Mortar Size"].default_value = 0.010
    bt.inputs["Mortar Smooth"].default_value = 0.15
    bt.inputs["Bias"].default_value = -0.10
    bt.inputs["Color1"].default_value = (0.115, 0.032, 0.022, 1.0)
    bt.inputs["Color2"].default_value = (0.052, 0.015, 0.011, 1.0)
    bt.inputs["Mortar"].default_value = (0.28, 0.26, 0.23, 1.0)
    nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 3.2
    noi.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(noi.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["FH_Brick_Red"] = m

    # 2. Split-Face Indiana Limestone Water-Table Base (1F rusticated stone blocks)
    m, nt, bsdf = _new_mat("FH_Limestone_Split")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.52
    bt.inputs["Row Height"].default_value = 0.24
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Color1"].default_value = (0.56, 0.52, 0.44, 1.0)
    bt.inputs["Color2"].default_value = (0.46, 0.42, 0.35, 1.0)
    bt.inputs["Mortar"].default_value = (0.34, 0.32, 0.28, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["FH_Limestone_Split"] = m

    # 3. Smooth Cut Indiana Limestone Trim (belt courses, quoins, window sills/lintels, medallions)
    m, nt, bsdf = _new_mat("FH_Limestone_Trim")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 4.5
    noi.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.46, 0.42, 0.35, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.55, 0.50, 0.42, 1.0)
    nt.links.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["FH_Limestone_Trim"] = m

    # 4. Dark Charcoal Architectural Asphalt Shingles (photo-matched to drone & aerial)
    m, nt, bsdf = _new_mat("FH_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.36
    bt.inputs["Row Height"].default_value = 0.16
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Color1"].default_value = (0.042, 0.040, 0.039, 1.0)
    bt.inputs["Color2"].default_value = (0.024, 0.023, 0.022, 1.0)
    bt.inputs["Mortar"].default_value = (0.014, 0.014, 0.014, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["FH_Roof_Shingle"] = m

    # 5. Architectural Exterior & Trim Solids
    mats["FH_Trim_White"] = _solid_mat("FH_Trim_White", (0.86, 0.85, 0.82, 1.0), rough=0.38)
    mats["FH_Concrete"] = _solid_mat("FH_Concrete", (0.48, 0.47, 0.44, 1.0), rough=0.84)
    mats["FH_Asphalt_Pad"] = _solid_mat("FH_Asphalt_Pad", (0.14, 0.14, 0.15, 1.0), rough=0.88)
    mats["FH_Wood_Mahogany"] = _solid_mat("FH_Wood_Mahogany", (0.085, 0.028, 0.012, 1.0), rough=0.30, coat=0.28)
    mats["FH_Wood_Walnut"] = _solid_mat("FH_Wood_Walnut", (0.13, 0.068, 0.036, 1.0), rough=0.36, coat=0.15)
    mats["FH_Wood_Oak"] = _solid_mat("FH_Wood_Oak", (0.36, 0.23, 0.12, 1.0), rough=0.42)
    mats["FH_Iron_Black"] = _solid_mat("FH_Iron_Black", (0.045, 0.045, 0.048, 1.0), rough=0.38, metal=0.85)
    mats["FH_Bronze_Dark"] = _solid_mat("FH_Bronze_Dark", (0.09, 0.07, 0.055, 1.0), rough=0.36, metal=0.82)
    mats["FH_Chrome"] = _solid_mat("FH_Chrome", (0.78, 0.80, 0.82, 1.0), rough=0.18, metal=0.95)
    mats["FH_Steel_Brushed"] = _solid_mat("FH_Steel_Brushed", (0.62, 0.64, 0.66, 1.0), rough=0.28, metal=0.88)
    mats["FH_Brass"] = _solid_mat("FH_Brass", (0.74, 0.56, 0.20, 1.0), rough=0.24, metal=0.92)
    mats["FH_Shrub_Green"] = _solid_mat("FH_Shrub_Green", (0.032, 0.088, 0.028, 1.0), rough=0.86)
    mats["FH_Glass_Attic"] = _solid_mat("FH_Glass_Attic", (0.03, 0.045, 0.065, 1.0), rough=0.05, metal=0.10, spec=0.90)
    mats["FH_Porch_Red"] = _solid_mat("FH_Porch_Red", (0.36, 0.055, 0.055, 1.0), rough=0.45)
    mats["FH_Porch_Green"] = _solid_mat("FH_Porch_Green", (0.045, 0.18, 0.085, 1.0), rough=0.45)
    mats["FH_Rim_Orange"] = _solid_mat("FH_Rim_Orange", (0.76, 0.18, 0.03, 1.0), rough=0.35, metal=0.6)

    # 6. Clear Architectural Exterior & Interior Glazing (transparent in Cycles so interiors read crisply!)
    m, nt, bsdf = _new_mat("FH_Glass_Ext")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.84, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.84
    bsdf.inputs["Alpha"].default_value = 0.38
    mats["FH_Glass_Ext"] = m

    m, nt, bsdf = _new_mat("FH_Glass_Clear")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.95, 0.97, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.90
    bsdf.inputs["Alpha"].default_value = 0.24
    mats["FH_Glass_Clear"] = m

    mats["FH_Mirror"] = _solid_mat("FH_Mirror", (0.92, 0.94, 0.96, 1.0), rough=0.02, metal=0.98)

    # 7. Interior Surfaces (photo-matched to KJG Dining Hall & Parlor!)
    mats["FH_Wall_WarmWhite"] = _solid_mat("FH_Wall_WarmWhite", (0.74, 0.70, 0.63, 1.0), rough=0.78)
    mats["FH_Wall_Cream"] = _solid_mat("FH_Wall_Cream", (0.78, 0.75, 0.69, 1.0), rough=0.78)
    mats["FH_Ceiling_White"] = _solid_mat("FH_Ceiling_White", (0.86, 0.85, 0.82, 1.0), rough=0.82)

    # Coffered White ACT Grid Ceiling
    m, nt, bsdf = _new_mat("FH_Ceiling_ACT")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.61
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.016
    bt.inputs["Color1"].default_value = (0.84, 0.83, 0.80, 1.0)
    bt.inputs["Color2"].default_value = (0.82, 0.81, 0.78, 1.0)
    bt.inputs["Mortar"].default_value = (0.64, 0.63, 0.61, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    mats["FH_Ceiling_ACT"] = m

    # Parlor Multi-Toned Dark-Walnut Plank Floor (matching int_f1_parlor_lounge_kjg.jpg!)
    m, nt, bsdf = _new_mat("FH_Floor_WalnutPlank")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.35
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 1.15
    bt.inputs["Row Height"].default_value = 0.14
    bt.inputs["Mortar Size"].default_value = 0.005
    bt.inputs["Color1"].default_value = (0.18, 0.095, 0.048, 1.0)
    bt.inputs["Color2"].default_value = (0.085, 0.042, 0.022, 1.0)
    bt.inputs["Mortar"].default_value = (0.045, 0.024, 0.014, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.30
    mats["FH_Floor_WalnutPlank"] = m

    # Dining Hall Warm Tan Ceramic Tile Floor (matching int_f1_dining_hall_kjg.jpg!)
    m, nt, bsdf = _new_mat("FH_Floor_DiningTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.45
    bt.inputs["Row Height"].default_value = 0.45
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.48, 0.38, 0.28, 1.0)
    bt.inputs["Color2"].default_value = (0.40, 0.31, 0.22, 1.0)
    bt.inputs["Mortar"].default_value = (0.28, 0.23, 0.18, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    mats["FH_Floor_DiningTile"] = m

    # Commercial Kitchen Quarry Tile Floor
    m, nt, bsdf = _new_mat("FH_Floor_KitchenTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.20
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.007
    bt.inputs["Color1"].default_value = (0.28, 0.14, 0.11, 1.0)
    bt.inputs["Color2"].default_value = (0.24, 0.12, 0.095, 1.0)
    bt.inputs["Mortar"].default_value = (0.16, 0.15, 0.15, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.52
    mats["FH_Floor_KitchenTile"] = m

    # Bathroom Porcelain Floor Tile & White Subway Tile Wainscot
    m, nt, bsdf = _new_mat("FH_Bath_FloorTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.30
    bt.inputs["Row Height"].default_value = 0.30
    bt.inputs["Mortar Size"].default_value = 0.006
    bt.inputs["Color1"].default_value = (0.58, 0.56, 0.52, 1.0)
    bt.inputs["Color2"].default_value = (0.52, 0.50, 0.47, 1.0)
    bt.inputs["Mortar"].default_value = (0.36, 0.35, 0.33, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["FH_Bath_FloorTile"] = m

    m, nt, bsdf = _new_mat("FH_Tile_Subway")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.18
    bt.inputs["Row Height"].default_value = 0.09
    bt.inputs["Mortar Size"].default_value = 0.005
    bt.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    bt.inputs["Color2"].default_value = (0.82, 0.82, 0.80, 1.0)
    bt.inputs["Mortar"].default_value = (0.58, 0.58, 0.56, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["FH_Tile_Subway"] = m

    # Interior Carpets, Fabrics, Furniture, Porcelain & Emissives
    mats["FH_Carpet_Corridor"] = _solid_mat("FH_Carpet_Corridor", (0.14, 0.17, 0.15, 1.0), rough=0.92)
    mats["FH_Carpet_Suite"] = _solid_mat("FH_Carpet_Suite", (0.28, 0.25, 0.21, 1.0), rough=0.92)
    mats["FH_Carpet_Green"] = _solid_mat("FH_Carpet_Green", (0.045, 0.088, 0.056, 1.0), rough=0.92)
    mats["FH_Rug_Oriental"] = _solid_mat("FH_Rug_Oriental", (0.24, 0.12, 0.09, 1.0), rough=0.90)
    mats["FH_Fabric_Taupe"] = _solid_mat("FH_Fabric_Taupe", (0.42, 0.36, 0.29, 1.0), rough=0.86)
    mats["FH_Fabric_Brown"] = _solid_mat("FH_Fabric_Brown", (0.22, 0.15, 0.10, 1.0), rough=0.84)
    mats["FH_Leather_Cognac"] = _solid_mat("FH_Leather_Cognac", (0.26, 0.11, 0.045, 1.0), rough=0.38)
    mats["FH_Bed_Green"] = _solid_mat("FH_Bed_Green", (0.065, 0.20, 0.11, 1.0), rough=0.86)
    mats["FH_Bed_Navy"] = _solid_mat("FH_Bed_Navy", (0.06, 0.095, 0.18, 1.0), rough=0.86)
    mats["FH_Bed_Gold"] = _solid_mat("FH_Bed_Gold", (0.58, 0.44, 0.16, 1.0), rough=0.86)
    mats["FH_Pillow_White"] = _solid_mat("FH_Pillow_White", (0.86, 0.85, 0.82, 1.0), rough=0.82)
    mats["FH_Porcelain"] = _solid_mat("FH_Porcelain", (0.90, 0.90, 0.88, 1.0), rough=0.14, coat=0.35)
    mats["FH_Granite_Dark"] = _solid_mat("FH_Granite_Dark", (0.14, 0.13, 0.12, 1.0), rough=0.22, coat=0.25)
    mats["FH_Stall_Partition"] = _solid_mat("FH_Stall_Partition", (0.44, 0.42, 0.39, 1.0), rough=0.45)
    mats["FH_Felt_Pool"] = _solid_mat("FH_Felt_Pool", (0.04, 0.24, 0.11, 1.0), rough=0.92)
    mats["FH_Screen_Dark"] = _solid_mat("FH_Screen_Dark", (0.03, 0.04, 0.06, 1.0), rough=0.10,
                                        emission=(0.08, 0.14, 0.22, 1.0), em_str=0.8)
    mats["FH_Whiteboard"] = _solid_mat("FH_Whiteboard", (0.88, 0.89, 0.88, 1.0), rough=0.18)
    mats["FH_Light_Warm"] = _solid_mat("FH_Light_Warm", (0.98, 0.92, 0.80, 1.0), rough=0.35,
                                       emission=(1.0, 0.90, 0.72, 1.0), em_str=4.5)
    mats["FH_Light_Cool"] = _solid_mat("FH_Light_Cool", (0.96, 0.97, 0.98, 1.0), rough=0.35,
                                       emission=(0.98, 0.97, 0.95, 1.0), em_str=4.0)
    for bi, col in enumerate([
        (0.08, 0.24, 0.12, 1.0), (0.36, 0.08, 0.08, 1.0), (0.10, 0.14, 0.28, 1.0),
        (0.56, 0.40, 0.12, 1.0), (0.28, 0.20, 0.14, 1.0),
    ]):
        mats[f"FH_Book_{bi}"] = _solid_mat(f"FH_Book_{bi}", col, rough=0.70)

    # 8. 10 Packed High-Res TrueType RGBA Textures (0 external links!)
    mats["FH_Tex_Monument"] = _pack_png("FH_Tex_Monument", "FH_Monument_Sign.png", rough=0.76)
    mats["FH_Tex_Belt"] = _pack_png("FH_Tex_Belt", "FH_Belt_FarmHouse.png", rough=0.72)
    mats["FH_Tex_Portico"] = _pack_png("FH_Tex_Portico", "FH_Portico_Pediment.png", rough=0.42)
    mats["FH_Tex_Crest"] = _pack_png("FH_Tex_Crest", "FH_Crest_Shield.png", rough=0.36, metal=0.25)
    mats["FH_Tex_Flag"] = _pack_png("FH_Tex_Flag", "FH_Flag_GreenWhite.png", rough=0.82)
    mats["FH_Tex_Court"] = _pack_png("FH_Tex_Court", "FH_Court_Surface.png", rough=0.68)
    mats["FH_Tex_Banner"] = _pack_png("FH_Tex_Banner", "FH_Chapter_Banner.png", rough=0.80)
    mats["FH_Tex_Composite"] = _pack_png("FH_Tex_Composite", "FH_Composite_Frame.png", rough=0.32)
    mats["FH_Tex_Art"] = _pack_png("FH_Tex_Art", "FH_Landscape_Art.png", rough=0.50)
    mats["FH_Tex_Exit"] = _pack_png("FH_Tex_Exit", "FH_Exit_Sign.png", rough=0.25, em_str=2.6)
    return mats


# ---------------------------------------------------------------------------
# Clean UV-Mapped BMesh Builder (Campus World Space, Zero Coplanar Overlaps)
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}

    def midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def _auto_uv_face(self, f: bmesh.types.BMFace):
        n = f.normal
        # Project local building (u, v, z) into metric UV coordinates for crisp brick/tile courses!
        an = (abs(n.x), abs(n.y), abs(n.z))
        for loop in f.loops:
            p = loop.vert.co
            # Transform back to local building (u, v, z) so brick courses align cleanly with walls
            dx, dy = p.x - ORIG_X, p.y - ORIG_Y
            u = dx * COS_T + dy * SIN_T
            v = -dx * SIN_T + dy * COS_T
            z = p.z
            if an[2] >= an[0] and an[2] >= an[1]:
                loop[self.uv_layer].uv = (u, v)
            elif an[0] >= an[1]:
                loop[self.uv_layer].uv = (v, z)
            else:
                loop[self.uv_layer].uv = (u, z)

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat_name: str, face_mats: dict[int, str] | None = None):
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        mi = self.midx(mat_name)
        vs = [
            self.bm.verts.new(to_world(u0, v0, z0)), self.bm.verts.new(to_world(u1, v0, z0)),
            self.bm.verts.new(to_world(u1, v1, z0)), self.bm.verts.new(to_world(u0, v1, z0)),
            self.bm.verts.new(to_world(u0, v0, z1)), self.bm.verts.new(to_world(u1, v0, z1)),
            self.bm.verts.new(to_world(u1, v1, z1)), self.bm.verts.new(to_world(u0, v1, z1)),
        ]
        # 0:-Z, 1:+Z, 2:-V(South), 3:+V(North), 4:-U(West), 5:+U(East)
        defs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
        for fi, idx in enumerate(defs):
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = self.midx(face_mats[fi]) if (face_mats and fi in face_mats) else mi
            f.normal_update()
            self._auto_uv_face(f)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_name: str,
                  smooth_sides: bool = False, side_mats: dict[int, str] | None = None,
                  top_mat: str | None = None, bot_mat: str | None = None):
        if len(poly_uv) < 3 or abs(z1 - z0) < 1e-5:
            return
        if z1 < z0:
            z0, z1 = z1, z0
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] -
                   poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1] for i in range(len(poly_uv)))
        pts = list(poly_uv) if area >= 0 else list(reversed(poly_uv))
        mi = self.midx(mat_name)
        bot = [self.bm.verts.new(to_world(u, v, z0)) for u, v in pts]
        top = [self.bm.verts.new(to_world(u, v, z1)) for u, v in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = self.midx(side_mats[i]) if (side_mats and i in side_mats) else mi
            f.smooth = smooth_sides
            f.normal_update()
            self._auto_uv_face(f)
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = self.midx(bot_mat) if bot_mat else mi
        fb.normal_update()
        self._auto_uv_face(fb)
        ft = self.bm.faces.new(top)
        ft.material_index = self.midx(top_mat) if top_mat else mi
        ft.normal_update()
        self._auto_uv_face(ft)

    def add_quad(self, pts_uvz: list[tuple[float, float, float]], mat_name: str,
                 uvs: list[tuple[float, float]] | None = None):
        mi = self.midx(mat_name)
        vs = [self.bm.verts.new(to_world(u, v, z)) for u, v, z in pts_uvz]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        f.normal_update()
        if uvs:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            self._auto_uv_face(f)

    def add_poly3d(self, pts_uvz: list[tuple[float, float, float]], mat_name: str):
        mi = self.midx(mat_name)
        vs = [self.bm.verts.new(to_world(u, v, z)) for u, v, z in pts_uvz]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        f.normal_update()
        self._auto_uv_face(f)

    def add_cyl(self, uc: float, vc: float, z0: float, z1: float, r0: float, r1: float,
                segs: int, mat_name: str, smooth: bool = True):
        if abs(z1 - z0) < 1e-5:
            return
        if z1 < z0:
            z0, z1 = z1, z0
            r0, r1 = r1, r0
        mi = self.midx(mat_name)
        bot = [self.bm.verts.new(to_world(uc + r0 * math.cos(2 * math.pi * i / segs),
                                          vc + r0 * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new(to_world(uc + r1 * math.cos(2 * math.pi * i / segs),
                                          vc + r1 * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = smooth
            f.normal_update()
            self._auto_uv_face(f)
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        fb.normal_update()
        self._auto_uv_face(fb)
        ft = self.bm.faces.new(top)
        ft.material_index = mi
        ft.normal_update()
        self._auto_uv_face(ft)

    def add_ellipsoid(self, uc: float, vc: float, zc: float, ru: float, rv: float, rz: float,
                      mat_name: str, segs: int = 16, rings: int = 10):
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        for v in ret["verts"]:
            p = v.co
            v.co = to_world(uc + p.x * ru, vc + p.y * rv, zc + p.z * rz)
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi
                f.smooth = True

    def add_sloped_prism_u(self, u0: float, z0a: float, z0b: float,
                           u1: float, z1a: float, z1b: float,
                           v0: float, v1: float, mat_name: str,
                           top_mat: str | None = None, bot_mat: str | None = None):
        """Extrude quadrilateral cross-section in (u, z) across v0..v1."""
        if u1 < u0:
            u0, u1 = u1, u0
            z0a, z1a = z1a, z0a
            z0b, z1b = z1b, z0b
        if v1 < v0:
            v0, v1 = v1, v0
        mi = self.midx(mat_name)
        p = [
            self.bm.verts.new(to_world(u0, v0, z0a)), self.bm.verts.new(to_world(u1, v0, z1a)),
            self.bm.verts.new(to_world(u1, v0, z1b)), self.bm.verts.new(to_world(u0, v0, z0b)),
            self.bm.verts.new(to_world(u0, v1, z0a)), self.bm.verts.new(to_world(u1, v1, z1a)),
            self.bm.verts.new(to_world(u1, v1, z1b)), self.bm.verts.new(to_world(u0, v1, z0b)),
        ]
        fdefs = [
            ((0, 1, 2, 3), mi),                                     # -V
            ((7, 6, 5, 4), mi),                                     # +V
            ((3, 2, 6, 7), self.midx(top_mat) if top_mat else mi),  # top slope
            ((4, 5, 1, 0), self.midx(bot_mat) if bot_mat else mi),  # bot slope
            ((0, 3, 7, 4), mi),                                     # u0 cap
            ((1, 5, 6, 2), mi),                                     # u1 cap
        ]
        for idx, fm in fdefs:
            f = self.bm.faces.new([p[k] for k in idx])
            f.material_index = fm
            f.normal_update()
            self._auto_uv_face(f)

    def add_sloped_prism_v(self, v0: float, z0a: float, z0b: float,
                           v1: float, z1a: float, z1b: float,
                           u0: float, u1: float, mat_name: str,
                           top_mat: str | None = None, bot_mat: str | None = None):
        """Extrude quadrilateral cross-section in (v, z) across u0..u1."""
        if v1 < v0:
            v0, v1 = v1, v0
            z0a, z1a = z1a, z0a
            z0b, z1b = z1b, z0b
        if u1 < u0:
            u0, u1 = u1, u0
        mi = self.midx(mat_name)
        p = [
            self.bm.verts.new(to_world(u0, v0, z0a)), self.bm.verts.new(to_world(u0, v1, z1a)),
            self.bm.verts.new(to_world(u0, v1, z1b)), self.bm.verts.new(to_world(u0, v0, z0b)),
            self.bm.verts.new(to_world(u1, v0, z0a)), self.bm.verts.new(to_world(u1, v1, z1a)),
            self.bm.verts.new(to_world(u1, v1, z1b)), self.bm.verts.new(to_world(u1, v0, z0b)),
        ]
        fdefs = [
            ((3, 2, 1, 0), mi),                                     # -U
            ((4, 5, 6, 7), mi),                                     # +U
            ((3, 7, 6, 2), self.midx(top_mat) if top_mat else mi),  # top slope
            ((0, 1, 5, 4), self.midx(bot_mat) if bot_mat else mi),  # bot slope
            ((0, 4, 7, 3), mi),                                     # v0 cap
            ((2, 6, 5, 1), mi),                                     # v1 cap
        ]
        for idx, fm in fdefs:
            f = self.bm.faces.new([p[k] for k in idx])
            f.material_index = fm
            f.normal_update()
            self._auto_uv_face(f)

    def add_wall_u_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, inner_side: str = "+V"):
        us = sorted({u0, u1} | {max(u0, min(u1, o[0])) for o in openings} | {max(u0, min(u1, o[1])) for o in openings})
        zs = sorted({z0, z1} | {max(z0, min(z1, o[2])) for o in openings} | {max(z0, min(z1, o[3])) for o in openings})
        in_fi = 3 if inner_side == "+V" else 2
        for i in range(len(us) - 1):
            ua, ub = us[i], us[i + 1]
            if ub - ua < 1e-4:
                continue
            um = 0.5 * (ua + ub)
            for j in range(len(zs) - 1):
                za, zb = zs[j], zs[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < um < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                fm = None
                if inner_mat:
                    fm = {in_fi: inner_mat}
                    if ua > u0 + 1e-4:
                        fm[4] = inner_mat
                    if ub < u1 - 1e-4:
                        fm[5] = inner_mat
                    if za > z0 + 1e-4:
                        fm[0] = inner_mat
                    if zb < z1 - 1e-4:
                        fm[1] = inner_mat
                self.add_box(ua, ub, v0, v1, za, zb, mat_name, face_mats=fm)

    def add_wall_v_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, inner_side: str = "-U"):
        vs = sorted({v0, v1} | {max(v0, min(v1, o[0])) for o in openings} | {max(v0, min(v1, o[1])) for o in openings})
        zs = sorted({z0, z1} | {max(z0, min(z1, o[2])) for o in openings} | {max(z0, min(z1, o[3])) for o in openings})
        in_fi = 4 if inner_side == "-U" else 5
        for i in range(len(vs) - 1):
            va, vb = vs[i], vs[i + 1]
            if vb - va < 1e-4:
                continue
            vm = 0.5 * (va + vb)
            for j in range(len(zs) - 1):
                za, zb = zs[j], zs[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < vm < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                fm = None
                if inner_mat:
                    fm = {in_fi: inner_mat}
                    if va > v0 + 1e-4:
                        fm[2] = inner_mat
                    if vb < v1 - 1e-4:
                        fm[3] = inner_mat
                    if za > z0 + 1e-4:
                        fm[0] = inner_mat
                    if zb < z1 - 1e-4:
                        fm[1] = inner_mat
                self.add_box(u0, u1, va, vb, za, zb, mat_name, face_mats=fm)

    def to_object(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ---------------------------------------------------------------------------
# Architectural Window, Door, Quoin, Column & Roof Helpers (Zero SAT!)
# ---------------------------------------------------------------------------
def add_window_u(ext: UVBuilder, gls: UVBuilder, u0: float, u1: float, z0: float, z1: float,
                 v_out: float, v_in: float, n_mull_x: int = 1, n_mull_z: int = 1,
                 has_stone_trim: bool = True, add_interior_casing: bool = True):
    """Punched wall window along U (normal along -V South if v_out < v_in, else +V North)."""
    sgn = -1.0 if v_out < v_in else 1.0  # outward unit along V
    vm = 0.5 * (v_out + v_in)
    fw = 0.055
    # Exterior cream limestone sill & lintel (offset 6mm clear of wall brick)
    if has_stone_trim:
        vs0, vs1 = (v_out - 0.06, v_out - 0.008) if sgn < 0 else (v_out + 0.008, v_out + 0.06)
        ext.add_box(u0 - 0.07, u1 + 0.07, vs0, vs1, z0 - 0.11, z0 - 0.008, "FH_Limestone_Trim")
        ext.add_box(u0 - 0.07, u1 + 0.07, vs0, vs1, z1 + 0.008, z1 + 0.16, "FH_Limestone_Trim")
    # Crisp 4-sided white interior window casing + sill (zero raw brick indoors!)
    if add_interior_casing:
        ci0, ci1 = (v_in + 0.008, v_in + 0.036) if sgn < 0 else (v_in - 0.036, v_in - 0.008)
        ext.add_box(u0 - 0.08, u1 + 0.08, ci0, ci1, z0 - 0.07, z0 - 0.006, "FH_Trim_White")
        ext.add_box(u0 - 0.08, u1 + 0.08, ci0, ci1, z1 + 0.006, z1 + 0.08, "FH_Trim_White")
        ext.add_box(u0 - 0.08, u0 - 0.006, ci0, ci1, z0 - 0.004, z1 + 0.004, "FH_Trim_White")
        ext.add_box(u1 + 0.006, u1 + 0.08, ci0, ci1, z0 - 0.004, z1 + 0.004, "FH_Trim_White")
    # Outer white window jambs, sill & head frame inside wall depth (clear of masonry jamb by 8mm)
    fd0, fd1 = vm - 0.065, vm + 0.065
    ext.add_box(u0 + 0.008, u1 - 0.008, fd0, fd1, z0 + 0.008, z0 + fw, "FH_Trim_White")
    ext.add_box(u0 + 0.008, u1 - 0.008, fd0, fd1, z1 - fw, z1 - 0.008, "FH_Trim_White")
    ext.add_box(u0 + 0.008, u0 + fw, fd0, fd1, z0 + fw + 0.006, z1 - fw - 0.006, "FH_Trim_White")
    ext.add_box(u1 - fw, u1 - 0.008, fd0, fd1, z0 + fw + 0.006, z1 - fw - 0.006, "FH_Trim_White")
    # Divided-light mullions (placed cleanly in front of glazing plane -> 0 SAT!)
    gu0, gu1 = u0 + fw + 0.006, u1 - fw - 0.006
    gz0, gz1 = z0 + fw + 0.006, z1 - fw - 0.006
    for ix in range(1, n_mull_x):
        mu = gu0 + (gu1 - gu0) * (ix / n_mull_x)
        ext.add_box(mu - 0.018, mu + 0.018, vm - 0.036, vm - 0.012, gz0 + 0.004, gz1 - 0.004, "FH_Trim_White")
        ext.add_box(mu - 0.018, mu + 0.018, vm + 0.012, vm + 0.036, gz0 + 0.004, gz1 - 0.004, "FH_Trim_White")
    for iz in range(1, n_mull_z):
        mz = gz0 + (gz1 - gz0) * (iz / n_mull_z)
        ext.add_box(gu0 + 0.004, gu1 - 0.004, vm - 0.032, vm - 0.012, mz - 0.016, mz + 0.016, "FH_Trim_White")
        ext.add_box(gu0 + 0.004, gu1 - 0.004, vm + 0.012, vm + 0.032, mz - 0.016, mz + 0.016, "FH_Trim_White")
    # Single clean architectural glass pane at center plane vm (8mm clear of mullions!)
    gls.add_box(gu0, gu1, vm - 0.006, vm + 0.006, gz0, gz1, "FH_Glass_Ext")


def add_window_v(ext: UVBuilder, gls: UVBuilder, v0: float, v1: float, z0: float, z1: float,
                 u_out: float, u_in: float, n_mull_y: int = 1, n_mull_z: int = 1,
                 has_stone_trim: bool = True, add_interior_casing: bool = True):
    """Punched wall window along V (normal along +U East if u_out > u_in, else -U West)."""
    sgn = 1.0 if u_out > u_in else -1.0
    um = 0.5 * (u_out + u_in)
    fw = 0.055
    if has_stone_trim:
        us0, us1 = (u_out + 0.008, u_out + 0.06) if sgn > 0 else (u_out - 0.06, u_out - 0.008)
        ext.add_box(us0, us1, v0 - 0.07, v1 + 0.07, z0 - 0.11, z0 - 0.008, "FH_Limestone_Trim")
        ext.add_box(us0, us1, v0 - 0.07, v1 + 0.07, z1 + 0.008, z1 + 0.16, "FH_Limestone_Trim")
    if add_interior_casing:
        ci0, ci1 = (u_in - 0.036, u_in - 0.008) if sgn > 0 else (u_in + 0.008, u_in + 0.036)
        ext.add_box(ci0, ci1, v0 - 0.08, v1 + 0.08, z0 - 0.07, z0 - 0.006, "FH_Trim_White")
        ext.add_box(ci0, ci1, v0 - 0.08, v1 + 0.08, z1 + 0.006, z1 + 0.08, "FH_Trim_White")
        ext.add_box(ci0, ci1, v0 - 0.08, v0 - 0.006, z0 - 0.004, z1 + 0.004, "FH_Trim_White")
        ext.add_box(ci0, ci1, v1 + 0.006, v1 + 0.08, z0 - 0.004, z1 + 0.004, "FH_Trim_White")
    fd0, fd1 = um - 0.065, um + 0.065
    ext.add_box(fd0, fd1, v0 + 0.008, v1 - 0.008, z0 + 0.008, z0 + fw, "FH_Trim_White")
    ext.add_box(fd0, fd1, v0 + 0.008, v1 - 0.008, z1 - fw, z1 - 0.008, "FH_Trim_White")
    ext.add_box(fd0, fd1, v0 + 0.008, v0 + fw, z0 + fw + 0.006, z1 - fw - 0.006, "FH_Trim_White")
    ext.add_box(fd0, fd1, v1 - fw, v1 - 0.008, z0 + fw + 0.006, z1 - fw - 0.006, "FH_Trim_White")
    gv0, gv1 = v0 + fw + 0.006, v1 - fw - 0.006
    gz0, gz1 = z0 + fw + 0.006, z1 - fw - 0.006
    for iy in range(1, n_mull_y):
        mv = gv0 + (gv1 - gv0) * (iy / n_mull_y)
        ext.add_box(um - 0.036, um - 0.012, mv - 0.018, mv + 0.018, gz0 + 0.004, gz1 - 0.004, "FH_Trim_White")
        ext.add_box(um + 0.012, um + 0.036, mv - 0.018, mv + 0.018, gz0 + 0.004, gz1 - 0.004, "FH_Trim_White")
    for iz in range(1, n_mull_z):
        mz = gz0 + (gz1 - gz0) * (iz / n_mull_z)
        ext.add_box(um - 0.032, um - 0.012, gv0 + 0.004, gv1 - 0.004, mz - 0.016, mz + 0.016, "FH_Trim_White")
        ext.add_box(um + 0.012, um + 0.032, gv0 + 0.004, gv1 - 0.004, mz - 0.016, mz + 0.016, "FH_Trim_White")
    gls.add_box(um - 0.006, um + 0.006, gv0, gv1, gz0, gz1, "FH_Glass_Ext")


def add_french_door_pair(ext: UVBuilder, gls: UVBuilder, axis: str, c0: float, c1: float,
                         z0: float, z1: float, p_out: float, p_in: float):
    """White-framed multi-pane double French patio doors with transom (courtyard & porch entries!)."""
    pm = 0.5 * (p_out + p_in)
    cm = 0.5 * (c0 + c1)
    zt = z1 - 0.42
    if axis == "U":
        # Frame + mullions
        ext.add_box(c0 + 0.008, c1 - 0.008, pm - 0.07, pm + 0.07, z1 - 0.06, z1 - 0.008, "FH_Trim_White")
        ext.add_box(c0 + 0.008, c0 + 0.07, pm - 0.07, pm + 0.07, z0 + 0.008, z1 - 0.066, "FH_Trim_White")
        ext.add_box(c1 - 0.07, c1 - 0.008, pm - 0.07, pm + 0.07, z0 + 0.008, z1 - 0.066, "FH_Trim_White")
        ext.add_box(c0 + 0.076, c1 - 0.076, pm - 0.055, pm + 0.055, zt - 0.035, zt + 0.035, "FH_Trim_White")
        ext.add_box(cm - 0.035, cm + 0.035, pm - 0.04, pm + 0.04, z0 + 0.008, zt - 0.04, "FH_Trim_White")
        # Lower solid door kick panels + handles + glazing
        for la, lb in ((c0 + 0.076, cm - 0.042), (cm + 0.042, c1 - 0.076)):
            ext.add_box(la, lb, pm - 0.025, pm + 0.025, z0 + 0.010, z0 + 0.48, "FH_Trim_White")
            gls.add_box(la + 0.02, lb - 0.02, pm - 0.006, pm + 0.006, z0 + 0.49, zt - 0.042, "FH_Glass_Ext")
            hu = lb - 0.06 if la < cm else la + 0.06
            ext.add_box(hu - 0.015, hu + 0.015, pm - 0.07, pm + 0.07, z0 + 0.96, z0 + 1.08, "FH_Chrome")
        gls.add_box(c0 + 0.08, c1 - 0.08, pm - 0.006, pm + 0.006, zt + 0.042, z1 - 0.068, "FH_Glass_Ext")
    else:
        ext.add_box(pm - 0.07, pm + 0.07, c0 + 0.008, c1 - 0.008, z1 - 0.06, z1 - 0.008, "FH_Trim_White")
        ext.add_box(pm - 0.07, pm + 0.07, c0 + 0.008, c0 + 0.07, z0 + 0.008, z1 - 0.066, "FH_Trim_White")
        ext.add_box(pm - 0.07, pm + 0.07, c1 - 0.07, c1 - 0.008, z0 + 0.008, z1 - 0.066, "FH_Trim_White")
        ext.add_box(pm - 0.055, pm + 0.055, c0 + 0.076, c1 - 0.076, zt - 0.035, zt + 0.035, "FH_Trim_White")
        ext.add_box(pm - 0.04, pm + 0.04, cm - 0.035, cm + 0.035, z0 + 0.008, zt - 0.04, "FH_Trim_White")
        for la, lb in ((c0 + 0.076, cm - 0.042), (cm + 0.042, c1 - 0.076)):
            ext.add_box(pm - 0.025, pm + 0.025, la, lb, z0 + 0.010, z0 + 0.48, "FH_Trim_White")
            gls.add_box(pm - 0.006, pm + 0.006, la + 0.02, lb - 0.02, z0 + 0.49, zt - 0.042, "FH_Glass_Ext")
            hv = lb - 0.06 if la < cm else la + 0.06
            ext.add_box(pm - 0.07, pm + 0.07, hv - 0.015, hv + 0.015, z0 + 0.96, z0 + 1.08, "FH_Chrome")
        gls.add_box(pm - 0.006, pm + 0.006, c0 + 0.08, c1 - 0.08, zt + 0.042, z1 - 0.068, "FH_Glass_Ext")


def add_corner_quoins(ext: UVBuilder, uc: float, vc: float, su: float, sv: float,
                      z_bot: float = 0.10, z_top: float = 9.70):
    """Alternating Indiana limestone corner quoin blocks proudly offset 10mm from brick corner."""
    step = 0.56
    z = z_bot
    idx = 0
    while z + 0.28 < z_top:
        # Skip across 1F belt course (3.50..3.80) so zero overlap!
        if 3.44 < z < 3.84 or 3.44 < z + 0.30 < 3.84:
            z += step
            idx += 1
            continue
        lu = 0.44 if idx % 2 == 0 else 0.28
        lv = 0.28 if idx % 2 == 0 else 0.44
        u0 = uc - 0.028 if su < 0 else uc - lu
        u1 = uc + lu if su < 0 else uc + 0.028
        v0 = vc - 0.028 if sv < 0 else vc - lv
        v1 = vc + lv if sv < 0 else vc + 0.028
        ext.add_box(u0, u1, v0, v1, z, z + 0.28, "FH_Limestone_Trim")
        z += step
        idx += 1


def add_porch_column(ext: UVBuilder, uc: float, vc: float, z_fl: float, z_beam: float,
                     plinth_h: float = 0.94, shaft_w: float = 0.30):
    """Authentic FarmHouse Craftsman square tapered white column on red-brick plinth + limestone cap."""
    # Gray concrete base pad
    ext.add_box(uc - 0.27, uc + 0.27, vc - 0.27, vc + 0.27, z_fl + 0.008, z_fl + 0.14, "FH_Concrete")
    # Red-brick pedestal plinth
    ext.add_box(uc - 0.24, uc + 0.24, vc - 0.24, vc + 0.24, z_fl + 0.148, z_fl + plinth_h - 0.10, "FH_Brick_Red")
    # Overhanging cream limestone plinth cap
    ext.add_box(uc - 0.27, uc + 0.27, vc - 0.27, vc + 0.27, z_fl + plinth_h - 0.092, z_fl + plinth_h, "FH_Limestone_Trim")
    # Tapered white Craftsman column shaft + base & capital moldings
    hw0 = 0.5 * shaft_w
    hw1 = 0.43 * shaft_w
    ext.add_box(uc - hw0 - 0.03, uc + hw0 + 0.03, vc - hw0 - 0.03, vc + hw0 + 0.03,
                z_fl + plinth_h + 0.008, z_fl + plinth_h + 0.10, "FH_Trim_White")
    # Tapered 4-sided shaft via custom 8-vert frustum
    za, zb = z_fl + plinth_h + 0.108, z_beam - 0.11
    bpts = [(uc - hw0, vc - hw0), (uc + hw0, vc - hw0), (uc + hw0, vc + hw0), (uc - hw0, vc + hw0)]
    tpts = [(uc - hw1, vc - hw1), (uc + hw1, vc - hw1), (uc + hw1, vc + hw1), (uc - hw1, vc + hw1)]
    mi = ext.midx("FH_Trim_White")
    vb = [ext.bm.verts.new(to_world(x, y, za)) for x, y in bpts]
    vt = [ext.bm.verts.new(to_world(x, y, zb)) for x, y in tpts]
    for k in range(4):
        kn = (k + 1) % 4
        f = ext.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
        f.material_index = mi
    ext.bm.faces.new(list(reversed(vb))).material_index = mi
    ext.bm.faces.new(vt).material_index = mi
    ext.add_box(uc - hw1 - 0.04, uc + hw1 + 0.04, vc - hw1 - 0.04, vc + hw1 + 0.04,
                zb + 0.008, z_beam - 0.008, "FH_Trim_White")


def add_cross_gable_u(ext: UVBuilder, gls: UVBuilder, u0: float, u1: float, v_face: float, v_back: float,
                      z_eave: float, z_peak: float, facing: str = "S",
                      ornament: str = "medallion"):
    """Solid triangular red-brick cross-gable wall + crisp white rake cornice + dual-slope dark shingle roof!"""
    um = 0.5 * (u0 + u1)
    hw = 0.5 * (u1 - u0)
    sgn = -1.0 if facing == "S" else 1.0
    v_in = v_face - sgn * T_EXT
    # Single clean triangular red-brick gable pediment tucked cleanly inside roof soffit -> 0 SAT!
    za = z_eave + 0.014
    z_pk_in = z_peak - 0.22
    vb0, vb1 = (v_face, v_in) if v_face < v_in else (v_in, v_face)
    ext.add_sloped_prism_u(u0 + 0.014, za, za, um - 0.008, za, z_pk_in, vb0, vb1, "FH_Brick_Red")
    ext.add_sloped_prism_u(um + 0.008, za, z_pk_in, u1 - 0.014, za, za, vb0, vb1, "FH_Brick_Red")
    # Clean horizontal white cornice transition return at eave level (strictly within u0..u1 -> 0 wall graze!)
    ext.add_box(u0 + 0.012, u1 - 0.012,
                v_face + sgn * 0.014 if sgn > 0 else v_face + sgn * 0.24,
                v_face + sgn * 0.24 if sgn > 0 else v_face + sgn * 0.014,
                z_eave - 0.14, z_eave - 0.004, "FH_Trim_White")
    # Dual-slope dark architectural shingle cross-gable roof extending back cleanly into main roof
    ov = 0.34
    v_r0 = min(v_face + sgn * ov, v_back)
    v_r1 = max(v_face + sgn * ov, v_back)
    sl = (z_peak - z_eave) / hw
    z_ov = z_eave - sl * ov
    ext.add_sloped_prism_u(u0 - ov, z_ov - 0.18, z_ov, um - 0.008, z_peak - 0.18, z_peak,
                           v_r0, v_r1, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_u(um + 0.008, z_peak - 0.18, z_peak, u1 + ov, z_ov - 0.18, z_ov,
                           v_r0, v_r1, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    zc = z_eave + 0.44 * (z_peak - z_eave)
    vo0, vo1 = (v_face - 0.06, v_face - 0.012) if sgn < 0 else (v_face + 0.012, v_face + 0.06)
    if ornament == "medallion":
        pts = [(um + 0.48 * math.cos(2 * math.pi * k / 24), zc + 0.48 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        mi = ext.midx("FH_Limestone_Trim")
        vf = [ext.bm.verts.new(to_world(u, vo0 if sgn < 0 else vo1, z)) for u, z in pts]
        vb = [ext.bm.verts.new(to_world(u, vo1 if sgn < 0 else vo0, z)) for u, z in pts]
        for k in range(24):
            kn = (k + 1) % 24
            f = ext.bm.faces.new([vb[k], vb[kn], vf[kn], vf[k]] if sgn > 0 else [vf[k], vf[kn], vb[kn], vb[k]])
            f.material_index = mi
        fcap = ext.bm.faces.new(vf if sgn > 0 else list(reversed(vf)))
        fcap.material_index = mi
    elif ornament == "arch_win":
        # True dark-glazed arched fanlight attic window w/ crisp white perimeter frame & center mullion!
        ext.add_box(um - 0.44, um + 0.44, vo0, vo1, zc - 0.56, zc - 0.44, "FH_Limestone_Trim")
        ext.add_box(um - 0.38, um + 0.38, vo0, vo1, zc - 0.43, zc - 0.36, "FH_Trim_White")
        ext.add_box(um - 0.38, um - 0.31, vo0, vo1, zc - 0.35, zc + 0.32, "FH_Trim_White")
        ext.add_box(um + 0.31, um + 0.38, vo0, vo1, zc - 0.35, zc + 0.32, "FH_Trim_White")
        ext.add_box(um - 0.38, um + 0.38, vo0, vo1, zc + 0.33, zc + 0.40, "FH_Trim_White")
        ext.add_box(um - 0.30, um + 0.30, vo0, vo1, zc - 0.35, zc + 0.32, "FH_Glass_Attic")
        vg = v_face - 0.076 if sgn < 0 else v_face + 0.076
        ext.add_box(um - 0.02, um + 0.02, vg - 0.006, vg + 0.006, zc - 0.34, zc + 0.31, "FH_Trim_White")
        ext.add_box(um - 0.29, um + 0.29, vg - 0.006, vg + 0.006, zc - 0.02, zc + 0.02, "FH_Trim_White")


def add_cross_gable_v(ext: UVBuilder, gls: UVBuilder, v0: float, v1: float, u_face: float, u_back: float,
                      z_eave: float, z_peak: float, facing: str = "E",
                      ornament: str = "medallion"):
    """Solid triangular red-brick cross-gable wall facing East (+U) or West (-U) + dual-slope shingle roof."""
    vm = 0.5 * (v0 + v1)
    hw = 0.5 * (v1 - v0)
    sgn = 1.0 if facing == "E" else -1.0
    u_in = u_face - sgn * T_EXT
    za = z_eave + 0.014
    z_pk_in = z_peak - 0.22
    ub0, ub1 = (u_in, u_face) if u_in < u_face else (u_face, u_in)
    ext.add_sloped_prism_v(v0 + 0.014, za, za, vm - 0.008, za, z_pk_in, ub0, ub1, "FH_Brick_Red")
    ext.add_sloped_prism_v(vm + 0.008, za, z_pk_in, v1 - 0.014, za, za, ub0, ub1, "FH_Brick_Red")
    ext.add_box(u_face + sgn * 0.014 if sgn > 0 else u_face + sgn * 0.24,
                u_face + sgn * 0.24 if sgn > 0 else u_face + sgn * 0.014,
                v0 + 0.012, v1 - 0.012, z_eave - 0.14, z_eave - 0.004, "FH_Trim_White")
    ov = 0.34
    u_r0 = min(u_face + sgn * ov, u_back)
    u_r1 = max(u_face + sgn * ov, u_back)
    sl = (z_peak - z_eave) / hw
    z_ov = z_eave - sl * ov
    ext.add_sloped_prism_v(v0 - ov, z_ov - 0.18, z_ov, vm - 0.008, z_peak - 0.18, z_peak,
                           u_r0, u_r1, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_v(vm + 0.008, z_peak - 0.18, z_peak, v1 + ov, z_ov - 0.18, z_ov,
                           u_r0, u_r1, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    zc = z_eave + 0.44 * (z_peak - z_eave)
    uo0, uo1 = (u_face + 0.012, u_face + 0.06) if sgn > 0 else (u_face - 0.06, u_face - 0.012)
    if ornament == "medallion":
        pts = [(vm + 0.48 * math.cos(2 * math.pi * k / 24), zc + 0.48 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        mi = ext.midx("FH_Limestone_Trim")
        vf = [ext.bm.verts.new(to_world(uo1 if sgn > 0 else uo0, v, z)) for v, z in pts]
        vb = [ext.bm.verts.new(to_world(uo0 if sgn > 0 else uo1, v, z)) for v, z in pts]
        for k in range(24):
            kn = (k + 1) % 24
            f = ext.bm.faces.new([vb[k], vb[kn], vf[kn], vf[k]] if sgn < 0 else [vf[k], vf[kn], vb[kn], vb[k]])
            f.material_index = mi
        fcap = ext.bm.faces.new(vf if sgn < 0 else list(reversed(vf)))
        fcap.material_index = mi
    elif ornament == "arch_win":
        ext.add_box(uo0, uo1, vm - 0.44, vm + 0.44, zc - 0.56, zc - 0.44, "FH_Limestone_Trim")
        ext.add_box(uo0, uo1, vm - 0.38, vm + 0.38, zc - 0.43, zc - 0.36, "FH_Trim_White")
        ext.add_box(uo0, uo1, vm - 0.38, vm - 0.31, zc - 0.35, zc + 0.32, "FH_Trim_White")
        ext.add_box(uo0, uo1, vm + 0.31, vm + 0.38, zc - 0.35, zc + 0.32, "FH_Trim_White")
        ext.add_box(uo0, uo1, vm - 0.38, vm + 0.38, zc + 0.33, zc + 0.40, "FH_Trim_White")
        ext.add_box(uo0, uo1, vm - 0.30, vm + 0.30, zc - 0.35, zc + 0.32, "FH_Glass_Attic")
        ug = u_face + 0.076 if sgn > 0 else u_face - 0.076
        ext.add_box(ug - 0.006, ug + 0.006, vm - 0.02, vm + 0.02, zc - 0.34, zc + 0.31, "FH_Trim_White")
        ext.add_box(ug - 0.006, ug + 0.006, vm - 0.29, vm + 0.29, zc - 0.02, zc + 0.02, "FH_Trim_White")


# ---------------------------------------------------------------------------
# Exterior Shell, Roof, Porches, Monument Sign & Courtyard Basketball Court
# ---------------------------------------------------------------------------
def build_exterior(ext: UVBuilder, gls: UVBuilder, grx: UVBuilder):
    # 1. BASEMENT FOUNDATION BOX (strictly 15mm below Z=0.00 so 0 SAT w/ 1F limestone walls!)
    ext.add_box(U_W, U_E_OUT, V_S_SW, V_IN_S, Z_BSMT - 0.20, -0.015, "FH_Concrete")
    ext.add_box(U_IN_E, U_E_OUT, V_IN_S + 0.02, V_N, Z_BSMT - 0.20, -0.015, "FH_Concrete")

    # 2. HELPER FOR MULTI-STORY MASONRY WALLS (Split-face 1F stone 0..1.02 + Red Brick 1.02..Z_EAVE + Belt Courses)
    def build_u_facade(u0, u1, v_out, v_in, openings, belt_label: bool = False):
        sgn = -1.0 if v_out < v_in else 1.0
        va, vb = (v_out, v_in) if v_out < v_in else (v_in, v_out)
        in_side = "+V" if sgn < 0 else "-V"
        # Split-face limestone water table 0.00..1.02
        ext.add_wall_u_punched(u0, u1, va, vb, 0.00, 1.02, openings, "FH_Limestone_Split", "FH_Wall_WarmWhite", in_side)
        # 1F brick 1.02..3.52
        ext.add_wall_u_punched(u0, u1, va, vb, 1.028, 3.52, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)
        # 1F continuous Indiana limestone belt course 3.528..3.76 (protruding 35mm outward!)
        bo0, bo1 = (va - 0.035, vb) if sgn < 0 else (va, vb + 0.035)
        ext.add_box(u0, u1, bo0, bo1, 3.528, 3.76, "FH_Limestone_Trim")
        if belt_label:
            um = 0.5 * (u0 + u1)
            vq = (va - 0.044) if sgn < 0 else (vb + 0.044)
            pts = [(um - 1.45, vq, 3.54), (um + 1.45, vq, 3.54), (um + 1.45, vq, 3.75), (um - 1.45, vq, 3.75)]
            if sgn > 0:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad(pts, "FH_Tex_Belt", [(0, 0), (1, 0), (1, 1), (0, 1)])
        # 2F & 3F brick 3.768..9.72
        ext.add_wall_u_punched(u0, u1, va, vb, 3.768, 9.72, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)
        # 3F continuous Indiana limestone belt course 9.728..9.96
        ext.add_box(u0, u1, bo0, bo1, 9.728, 9.96, "FH_Limestone_Trim")
        # 4F frieze brick 9.968..Z_EAVE
        ext.add_wall_u_punched(u0, u1, va, vb, 9.968, Z_EAVE, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)

    def build_v_facade(v0, v1, u_out, u_in, openings, belt_label: bool = False):
        sgn = 1.0 if u_out > u_in else -1.0
        ua, ub = (u_in, u_out) if u_out > u_in else (u_out, u_in)
        in_side = "-U" if sgn > 0 else "+U"
        ext.add_wall_v_punched(ua, ub, v0, v1, 0.00, 1.02, openings, "FH_Limestone_Split", "FH_Wall_WarmWhite", in_side)
        ext.add_wall_v_punched(ua, ub, v0, v1, 1.028, 3.52, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)
        bo0, bo1 = (ua, ub + 0.035) if sgn > 0 else (ua - 0.035, ub)
        ext.add_box(bo0, bo1, v0, v1, 3.528, 3.76, "FH_Limestone_Trim")
        if belt_label:
            vm = 0.5 * (v0 + v1)
            uq = (ub + 0.044) if sgn > 0 else (ua - 0.044)
            pts = [(uq, vm - 1.45, 3.54), (uq, vm + 1.45, 3.54), (uq, vm + 1.45, 3.75), (uq, vm - 1.45, 3.75)]
            if sgn < 0:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            grx.add_quad(pts, "FH_Tex_Belt", [(0, 0), (1, 0), (1, 1), (0, 1)])
        ext.add_wall_v_punched(ua, ub, v0, v1, 3.768, 9.72, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)
        ext.add_box(bo0, bo1, v0, v1, 9.728, 9.96, "FH_Limestone_Trim")
        ext.add_wall_v_punched(ua, ub, v0, v1, 9.968, Z_EAVE, openings, "FH_Brick_Red", "FH_Wall_WarmWhite", in_side)

    # 3. SOUTH FACADE (3 exact bays matching sv_2026-05_south_front.jpg!)
    # 3A. SW Flush Bay (u = -13.88..-7.50, v_out = -17.86): 2 vertical window columns (1F-4F)
    sw_ops = []
    for cu in (-12.15, -9.25):
        sw_ops += [
            (cu - 0.56, cu + 0.56, 1.08, 3.05),  # 1F tall
            (cu - 0.56, cu + 0.56, 4.60, 6.28),  # 2F tall
            (cu - 0.56, cu + 0.56, 7.70, 9.38),  # 3F tall
            (cu - 0.44, cu + 0.44, 10.48, 11.42),# 4F small square
        ]
    build_u_facade(U_W, U_SW_J, V_S_SW, V_S_SW + T_EXT, sw_ops)
    for o in sw_ops:
        add_window_u(ext, gls, o[0], o[1], o[2], o[3], V_S_SW, V_S_SW + T_EXT, 2, 2 if o[3] < 10.0 else 1)

    # Step wall SW->SC at u = -7.50 (exterior red brick + warm-white interior plaster face, full seal -> 0 daylight slit!)
    ext.add_box(U_SW_J + 0.010, U_SW_J + T_EXT - 0.010, V_S_GC + T_EXT + 0.010, V_S_SW + T_EXT - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Brick_Red", face_mats={5: "FH_Wall_WarmWhite", 3: "FH_Wall_WarmWhite"})

    # 3B. South-Center Projecting Cross-Gable Bay (u = -7.50..+0.12, v_out = -18.34): wide triple/quad windows + FARMHOUSE belt!
    sc_m = 0.5 * (U_SW_J + U_SC_E)  # -3.69
    sc_ops = [
        (sc_m - 1.38, sc_m + 1.38, 1.08, 3.05),
        (sc_m - 1.38, sc_m + 1.38, 4.60, 6.28),
        (sc_m - 1.38, sc_m + 1.38, 7.70, 9.38),
        (sc_m - 1.25, sc_m + 1.25, 10.42, 11.48),
    ]
    build_u_facade(U_SW_J, U_SC_E, V_S_GC, V_S_GC + T_EXT, sc_ops, belt_label=True)
    for o in sc_ops:
        add_window_u(ext, gls, o[0], o[1], o[2], o[3], V_S_GC, V_S_GC + T_EXT, 3, 2 if o[3] < 10.0 else 1)
    add_cross_gable_u(ext, gls, U_SW_J, U_SC_E, V_S_GC, V_RIDGE_S, Z_EAVE, Z_GABLE_LG, "S", "medallion")

    # Step wall SC->SE Porch at u = +0.12 (warm-white plaster interior face!)
    ext.add_box(U_SC_E - T_EXT + 0.010, U_SC_E - 0.010, V_S_GC + T_EXT + 0.010, V_S_PORCH + T_EXT - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Brick_Red", face_mats={4: "FH_Wall_WarmWhite", 3: "FH_Wall_WarmWhite"})

    # 3C. SE Porch-Covered South Bay (u = +0.12..+7.30, v_out = -17.30)
    sep_ops = [
        (1.60, 3.30, 1.08, 3.00), (4.45, 6.15, 1.08, 3.00),
        (1.60, 2.65, 4.60, 6.28), (4.20, 6.15, 4.60, 6.28),
        (1.60, 2.65, 7.70, 9.38), (4.20, 6.15, 7.70, 9.38),
        (1.65, 2.55, 10.50, 11.40), (4.35, 6.00, 10.50, 11.40),
    ]
    build_u_facade(U_SC_E + 0.008, U_SE_C0, V_S_PORCH, V_S_PORCH + T_EXT, sep_ops)
    for o in sep_ops:
        add_window_u(ext, gls, o[0], o[1], o[2], o[3], V_S_PORCH, V_S_PORCH + T_EXT,
                     2 if (o[1] - o[0]) > 1.3 else 1, 2 if o[3] < 10.0 else 1)

    # 4. 45-DEG SE CHAMFERED CORNER WALL ((7.30,-17.30) -> (11.20,-13.40), L=5.515m)!
    # Matches ext_se_entry_portico_kjg.jpg + sv_2026-03_se_corner.jpg + ext_sw_crest_gable_drone.jpg!
    p_c0 = (U_SE_C0, V_S_PORCH)
    p_c1 = (U_E_PORCH, V_SE_C1)
    c_len = math.hypot(p_c1[0] - p_c0[0], p_c1[1] - p_c0[1])
    tx, ty = (p_c1[0] - p_c0[0]) / c_len, (p_c1[1] - p_c0[1]) / c_len  # NE along chamfer
    nx, ny = ty, -tx  # SE outward normal (+0.7071, -0.7071)

    def chamfer_prism(s0, s1, d0, d1, z0, z1, mat_name, inner_plaster: bool = False):
        """Prism along chamfer s in [0..c_len], depth d along outward normal (0=outer wall, -T_EXT=inner)."""
        pts = [
            (p_c0[0] + s0 * tx + d0 * nx, p_c0[1] + s0 * ty + d0 * ny),
            (p_c0[0] + s1 * tx + d0 * nx, p_c0[1] + s1 * ty + d0 * ny),
            (p_c0[0] + s1 * tx + d1 * nx, p_c0[1] + s1 * ty + d1 * ny),
            (p_c0[0] + s0 * tx + d1 * nx, p_c0[1] + s0 * ty + d1 * ny),
        ]
        # add_prism reverses CW pts -> edge 2 (p1->p0) is the interior room-facing wall face at d0 = -T_EXT!
        smats = {2: "FH_Wall_WarmWhite"} if inner_plaster else None
        ext.add_prism(pts, z0, z1, mat_name, side_mats=smats)

    # Close outer 45-deg SE chamfer vertical corner wedges cleanly (Z-inset 10mm per band -> 0 SAT & 100% sealed!)
    for ws0, ws1 in ((0.02, 0.38), (c_len - 0.38, c_len - 0.02)):
        chamfer_prism(ws0, ws1, -0.14, 0.0, 0.012, 1.008, "FH_Limestone_Split")
        chamfer_prism(ws0, ws1, -0.14, 0.0, 1.040, 3.508, "FH_Brick_Red")
        chamfer_prism(ws0, ws1, -0.14, 0.035, 3.540, 3.748, "FH_Limestone_Trim")
        chamfer_prism(ws0, ws1, -0.14, 0.0, 3.780, 9.708, "FH_Brick_Red")
        chamfer_prism(ws0, ws1, -0.14, 0.035, 9.740, 9.948, "FH_Limestone_Trim")
        chamfer_prism(ws0, ws1, -0.14, 0.0, 9.980, Z_EAVE - 0.012, "FH_Brick_Red")
    # Interior warm-white plaster corner fillers at SE chamfer inner joints (strictly per story -> 0 SAT & 100% sealed!)
    for ws0, ws1 in ((0.16, 0.39), (c_len - 0.39, c_len - 0.16)):
        for za, zb in ((Z_F1 + 0.020, Z_C1 - 0.025), (Z_F2 + 0.020, Z_C2 - 0.025),
                       (Z_F3 + 0.020, Z_C3 - 0.025), (Z_F4 + 0.020, Z_C4 - 0.025)):
            chamfer_prism(ws0, ws1, -T_EXT, -0.16, za, zb, "FH_Wall_WarmWhite")
    # Solid 1F flanking piers around grand mahogany main entry doorway (inset 0.40m at ends -> 0 SE corner SAT!)
    s_e0, s_e1 = 0.40, c_len - 0.40
    s_d0, s_d1 = 1.45, c_len - 1.45
    chamfer_prism(s_e0, s_d0, -T_EXT, 0.0, 0.00, 1.02, "FH_Limestone_Split", inner_plaster=True)
    chamfer_prism(s_d1, s_e1, -T_EXT, 0.0, 0.00, 1.02, "FH_Limestone_Split", inner_plaster=True)
    chamfer_prism(s_e0, s_d0, -T_EXT, 0.0, 1.028, 3.52, "FH_Brick_Red", inner_plaster=True)
    chamfer_prism(s_d1, s_e1, -T_EXT, 0.0, 1.028, 3.52, "FH_Brick_Red", inner_plaster=True)
    chamfer_prism(s_d0, s_d1, -T_EXT, 0.0, 3.18, 3.52, "FH_Brick_Red", inner_plaster=True)
    # Grand Mahogany Main Entry Door + Twin Arched-Glass Sidelights + 3-Pane Leaded Transom (ext_se_entry_portico_kjg.jpg!)
    chamfer_prism(s_d0 + 0.01, s_d1 - 0.01, -0.22, -0.06, 3.11, 3.17, "FH_Wood_Mahogany")  # head jamb
    chamfer_prism(s_d0 + 0.01, s_d0 + 0.09, -0.22, -0.06, 0.24, 3.10, "FH_Wood_Mahogany")  # L jamb
    chamfer_prism(s_d1 - 0.09, s_d1 - 0.01, -0.22, -0.06, 0.24, 3.10, "FH_Wood_Mahogany")  # R jamb
    chamfer_prism(s_d0 + 0.095, s_d1 - 0.095, -0.20, -0.08, 2.54, 2.63, "FH_Wood_Mahogany") # transom bar
    # Center mahogany raised-panel door leaf (s = 2.08..3.43) + brushed steel lever & keypad
    sm = 0.5 * c_len
    chamfer_prism(sm - 0.62, sm + 0.62, -0.18, -0.10, 0.248, 2.532, "FH_Wood_Mahogany")
    chamfer_prism(sm - 0.50, sm + 0.50, -0.092, -0.072, 1.38, 2.38, "FH_Wood_Mahogany")  # upper panel relief
    chamfer_prism(sm - 0.50, sm + 0.50, -0.092, -0.072, 0.42, 1.24, "FH_Wood_Mahogany")  # lower panel relief
    chamfer_prism(sm + 0.44, sm + 0.54, -0.068, -0.030, 1.10, 1.22, "FH_Chrome")         # modern silver handle
    # Twin sidelight frames & clear leaded glass panes + 3-pane transom glass
    for sa, sb in ((s_d0 + 0.10, sm - 0.63), (sm + 0.63, s_d1 - 0.10)):
        chamfer_prism(sa, sb, -0.18, -0.10, 0.248, 0.72, "FH_Wood_Mahogany")
        pts_g = [
            (p_c0[0] + (sa + 0.08) * tx - 0.145 * nx, p_c0[1] + (sa + 0.08) * ty - 0.145 * ny),
            (p_c0[0] + (sb - 0.08) * tx - 0.145 * nx, p_c0[1] + (sb - 0.08) * ty - 0.145 * ny),
            (p_c0[0] + (sb - 0.08) * tx - 0.135 * nx, p_c0[1] + (sb - 0.08) * ty - 0.135 * ny),
            (p_c0[0] + (sa + 0.08) * tx - 0.135 * nx, p_c0[1] + (sa + 0.08) * ty - 0.135 * ny),
        ]
        gls.add_prism(pts_g, 0.74, 2.46, "FH_Glass_Ext")
    pts_tg = [
        (p_c0[0] + (s_d0 + 0.10) * tx - 0.145 * nx, p_c0[1] + (s_d0 + 0.10) * ty - 0.145 * ny),
        (p_c0[0] + (s_d1 - 0.10) * tx - 0.145 * nx, p_c0[1] + (s_d1 - 0.10) * ty - 0.145 * ny),
        (p_c0[0] + (s_d1 - 0.10) * tx - 0.135 * nx, p_c0[1] + (s_d1 - 0.10) * ty - 0.135 * ny),
        (p_c0[0] + (s_d0 + 0.10) * tx - 0.135 * nx, p_c0[1] + (s_d0 + 0.10) * ty - 0.135 * ny),
    ]
    gls.add_prism(pts_tg, 2.64, 3.10, "FH_Glass_Ext")

    # 1F belt, 2F/3F paired windows, 3F belt & 4F crest gable on 45-deg SE chamfer!
    chamfer_prism(s_e0, s_e1, -T_EXT, 0.035, 3.528, 3.76, "FH_Limestone_Trim")
    # 2F & 3F masonry around centered paired windows (s = sm-0.95..sm+0.95)
    for z_fl, zw0, zw1 in ((3.768, 4.70, 6.08), (6.868, 7.65, 9.38)):
        z_hi = 6.86 if z_fl < 5.0 else 9.72
        chamfer_prism(s_e0, s_e1, -T_EXT, 0.0, z_fl, zw0, "FH_Brick_Red", inner_plaster=True)
        chamfer_prism(s_e0, s_e1, -T_EXT, 0.0, zw1, z_hi, "FH_Brick_Red", inner_plaster=True)
        chamfer_prism(s_e0, sm - 0.95, -T_EXT, 0.0, zw0 + 0.004, zw1 - 0.004, "FH_Brick_Red", inner_plaster=True)
        chamfer_prism(sm + 0.95, s_e1, -T_EXT, 0.0, zw0 + 0.004, zw1 - 0.004, "FH_Brick_Red", inner_plaster=True)
        # Limestone sill & lintel + white exterior & interior window casing + glass!
        chamfer_prism(sm - 1.02, sm + 1.02, 0.008, 0.06, zw0 - 0.10, zw0 - 0.006, "FH_Limestone_Trim")
        chamfer_prism(sm - 1.02, sm + 1.02, 0.008, 0.06, zw1 + 0.006, zw1 + 0.14, "FH_Limestone_Trim")
        chamfer_prism(sm - 1.02, sm + 1.02, -T_EXT - 0.032, -T_EXT - 0.008, zw0 - 0.07, zw0 - 0.006, "FH_Trim_White")
        chamfer_prism(sm - 1.02, sm + 1.02, -T_EXT - 0.032, -T_EXT - 0.008, zw1 + 0.006, zw1 + 0.07, "FH_Trim_White")
        chamfer_prism(sm - 1.02, sm - 0.955, -T_EXT - 0.032, -T_EXT - 0.008, zw0 - 0.004, zw1 + 0.004, "FH_Trim_White")
        chamfer_prism(sm + 0.955, sm + 1.02, -T_EXT - 0.032, -T_EXT - 0.008, zw0 - 0.004, zw1 + 0.004, "FH_Trim_White")
        chamfer_prism(sm - 0.94, sm + 0.94, -0.22, -0.10, zw0 + 0.006, zw0 + 0.06, "FH_Trim_White")
        chamfer_prism(sm - 0.94, sm + 0.94, -0.22, -0.10, zw1 - 0.06, zw1 - 0.006, "FH_Trim_White")
        chamfer_prism(sm - 0.03, sm + 0.03, -0.20, -0.12, zw0 + 0.066, zw1 - 0.066, "FH_Trim_White")
        pts_cw = [
            (p_c0[0] + (sm - 0.92) * tx - 0.165 * nx, p_c0[1] + (sm - 0.92) * ty - 0.165 * ny),
            (p_c0[0] + (sm + 0.92) * tx - 0.165 * nx, p_c0[1] + (sm + 0.92) * ty - 0.165 * ny),
            (p_c0[0] + (sm + 0.92) * tx - 0.155 * nx, p_c0[1] + (sm + 0.92) * ty - 0.155 * ny),
            (p_c0[0] + (sm - 0.92) * tx - 0.155 * nx, p_c0[1] + (sm - 0.92) * ty - 0.155 * ny),
        ]
        gls.add_prism(pts_cw, zw0 + 0.074, zw1 - 0.074, "FH_Glass_Ext")
    # 3F limestone belt + 4F solid brick panel + ICONIC BRUSHED-SILVER FARMHOUSE COAT-OF-ARMS CREST (tucked cleanly under eave!)
    chamfer_prism(s_e0, s_e1, -T_EXT, 0.035, 9.728, 9.96, "FH_Limestone_Trim")
    chamfer_prism(s_e0, s_e1, -T_EXT, 0.0, 9.968, Z_EAVE, "FH_Brick_Red", inner_plaster=True)
    # Sculpted crest quad proudly offset 35mm off SE chamfer brick face (s = sm-0.95..sm+0.95, z = 10.12..12.26)
    cs0, cs1 = sm - 0.95, sm + 0.95
    cq_pts = [
        (p_c0[0] + cs0 * tx + 0.035 * nx, p_c0[1] + cs0 * ty + 0.035 * ny, 10.12),
        (p_c0[0] + cs1 * tx + 0.035 * nx, p_c0[1] + cs1 * ty + 0.035 * ny, 10.12),
        (p_c0[0] + cs1 * tx + 0.035 * nx, p_c0[1] + cs1 * ty + 0.035 * ny, 12.26),
        (p_c0[0] + cs0 * tx + 0.035 * nx, p_c0[1] + cs0 * ty + 0.035 * ny, 12.26),
    ]
    grx.add_quad(cq_pts, "FH_Tex_Crest", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # 5. EAST FACADE (4 bays along Russell St matching sv_2019-08_east_mid.jpg!)
    # 5A. SE Porch-Covered East Bay (v = -13.40..-5.76, u_out = +11.20)
    ep_ops = [
        (-11.80, -10.10, 1.08, 3.00), (-8.60, -7.25, 1.08, 3.00),
        (-11.80, -10.05, 4.60, 6.28), (-8.50, -7.45, 4.60, 6.28),
        (-11.80, -10.05, 7.70, 9.38), (-8.50, -7.45, 7.70, 9.38),
        (-11.65, -10.15, 10.50, 11.40), (-8.45, -7.55, 10.50, 11.40),
    ]
    build_v_facade(V_SE_C1, V_E_G1S, U_E_PORCH, U_E_PORCH - T_EXT, ep_ops)
    for o in ep_ops:
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_E_PORCH, U_E_PORCH - T_EXT,
                     2 if (o[1] - o[0]) > 1.3 else 1, 2 if o[3] < 10.0 else 1)

    # Step East from U_E_PORCH (11.20) to U_E_OUT (12.20) at v = -5.76 (warm-white plaster interior face!)
    ext.add_box(U_E_PORCH - T_EXT + 0.010, U_E_OUT - T_EXT - 0.010, V_E_G1S + 0.010, V_E_G1S + T_EXT - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Brick_Red", face_mats={3: "FH_Wall_WarmWhite", 4: "FH_Wall_WarmWhite"})

    # 5B. South-Center Projecting East Cross-Gable Bay (v = -5.76..+1.20, u_out = +12.20): FARMHOUSE belt + triple windows!
    eg1_m = 0.5 * (V_E_G1S + V_E_G1N)  # -2.28
    eg1_ops = [
        (eg1_m - 1.38, eg1_m + 1.38, 1.08, 3.05),
        (eg1_m - 1.38, eg1_m + 1.38, 4.60, 6.28),
        (eg1_m - 1.38, eg1_m + 1.38, 7.70, 9.38),
        (eg1_m - 1.25, eg1_m + 1.25, 10.42, 11.48),
    ]
    build_v_facade(V_E_G1S, V_E_G1N, U_E_OUT, U_E_OUT - T_EXT, eg1_ops, belt_label=True)
    for o in eg1_ops:
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_E_OUT, U_E_OUT - T_EXT, 3, 2 if o[3] < 10.0 else 1)
    add_cross_gable_v(ext, gls, V_E_G1S, V_E_G1N, U_E_OUT, U_RIDGE_E, Z_EAVE, Z_GABLE_LG, "E", "medallion")

    # Step back West to Mid-East Recessed Balcony Bay (U_E_REC = 11.45) w/ warm-white plaster interior faces!
    ext.add_box(U_E_REC - T_EXT + 0.010, U_E_OUT - T_EXT - 0.010, V_E_G1N - T_EXT + 0.010, V_E_G1N - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Brick_Red", face_mats={2: "FH_Wall_WarmWhite", 4: "FH_Wall_WarmWhite"})
    ext.add_box(U_E_REC - T_EXT + 0.010, U_E_OUT - T_EXT - 0.010, V_E_G2N + 0.010, V_E_G2N + T_EXT - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Brick_Red", face_mats={3: "FH_Wall_WarmWhite", 4: "FH_Wall_WarmWhite"})

    # 5C. Mid-East Recessed Bay w/ 1F 3-Bay White Colonnade & Iconic 2F WHITE BALUSTRADE BALCONY (sv_2019-08_east_mid.jpg!)
    me_ops = []
    for cv in (2.75, 5.20, 7.65):
        me_ops += [
            (cv - 0.92, cv + 0.92, 1.08, 3.05),  # 1F wide Dining Hall windows inside white colonnade!
            (cv - 0.54, cv + 0.54, 4.60, 6.28),  # 2F tall single windows overlooking white balustrade!
            (cv - 0.54, cv + 0.54, 7.70, 9.38),  # 3F tall single windows
        ]
    build_v_facade(V_E_G1N + 0.008, V_E_G2N - 0.008, U_E_REC, U_E_REC - T_EXT, me_ops)
    for o in me_ops:
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_E_REC, U_E_REC - T_EXT,
                     3 if (o[1] - o[0]) > 1.4 else 1, 2)
    # 1F Projecting White Colonnade & 2F Classical White Balustrade Balcony (12mm clear of wall & belt -> 0 SAT!)
    ext.add_box(U_E_REC + 0.014, U_E_OUT + 0.14, V_E_G1N + 0.02, V_E_G2N - 0.02, 0.00, 1.02, "FH_Limestone_Split")
    ext.add_box(U_E_REC + 0.014, U_E_OUT + 0.18, V_E_G1N + 0.02, V_E_G2N - 0.02, 3.12, 3.74, "FH_Trim_White")
    for cv in (1.42, 3.98, 6.42, 8.98):
        ext.add_box(U_E_OUT - 0.08, U_E_OUT + 0.14, cv - 0.13, cv + 0.13, 1.028, 3.112, "FH_Trim_White")
    # 2F Classical White Balustrade Railing atop the entablature (bottom rail cleanly between posts -> 0 SAT!)
    for pv in (1.42, 3.98, 6.42, 8.98):
        ext.add_box(U_E_OUT - 0.03, U_E_OUT + 0.19, pv - 0.12, pv + 0.12, 3.748, 4.74, "FH_Trim_White")
    for va, vb in ((1.55, 3.85), (4.11, 6.29), (6.55, 8.85)):
        ext.add_box(U_E_OUT + 0.02, U_E_OUT + 0.16, va, vb, 3.756, 3.84, "FH_Trim_White")
        ext.add_box(U_E_OUT + 0.01, U_E_OUT + 0.165, va, vb, 4.58, 4.68, "FH_Trim_White")
    for k in range(36):
        bv = V_E_G1N + 0.25 + k * ((V_E_G2N - V_E_G1N - 0.50) / 35.0)
        if any(abs(bv - pv) < 0.16 for pv in (1.42, 3.98, 6.42, 8.98)):
            continue
        ext.add_box(U_E_OUT + 0.06, U_E_OUT + 0.12, bv - 0.026, bv + 0.026, 3.848, 4.572, "FH_Trim_White")
    add_cross_gable_v(ext, gls, V_E_G1N + 0.10, V_E_G2N - 0.10, U_E_REC, U_RIDGE_E + 2.20, Z_EAVE, Z_GABLE_MD, "E", "arch_win")

    # 5D. North-East Projecting Cross-Gable Bay (v = +9.20..+15.92, u_out = +12.20): paired double windows!
    eg2_m = 0.5 * (V_E_G2N + V_N)  # +12.56
    eg2_ops = [
        (eg2_m - 1.05, eg2_m + 1.05, 1.08, 3.05),
        (eg2_m - 1.05, eg2_m + 1.05, 4.60, 6.28),
        (eg2_m - 1.05, eg2_m + 1.05, 7.70, 9.38),
        (eg2_m - 1.05, eg2_m + 1.05, 10.42, 11.48),
    ]
    build_v_facade(V_E_G2N, V_N, U_E_OUT, U_E_OUT - T_EXT, eg2_ops)
    for o in eg2_ops:
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_E_OUT, U_E_OUT - T_EXT, 2, 2 if o[3] < 10.0 else 1)
    add_cross_gable_v(ext, gls, V_E_G2N, V_N, U_E_OUT, U_RIDGE_E, Z_EAVE, Z_GABLE_LG, "E", "medallion")

    # 6. NORTH FULL RED-BRICK GABLE END (stops 8mm clear of East wall inner face -> 0 NE corner SAT!)
    n_ops = [
        (-0.35, 1.45, 0.24, 2.75),              # 1F North rear service/entry double door under canopy
        (U_RIDGE_E - 0.54, U_RIDGE_E + 0.54, 4.60, 6.28),
        (U_RIDGE_E - 0.54, U_RIDGE_E + 0.54, 7.70, 9.38),
        (U_RIDGE_E - 0.38, U_RIDGE_E + 0.38, 10.50, 11.45),
    ]
    build_u_facade(U_IN_E, U_E_OUT - T_EXT - 0.010, V_N, V_N - T_EXT, n_ops)
    add_french_door_pair(ext, gls, "U", -0.35, 1.45, 0.24, 2.75, V_N, V_N - T_EXT)
    for o in n_ops[1:]:
        add_window_u(ext, gls, o[0], o[1], o[2], o[3], V_N, V_N - T_EXT, 1, 2 if o[3] < 10.0 else 1)
    # Full North triangular brick gable wall rising from Z_EAVE+0.014 to Z_RIDGE-0.22!
    ext.add_sloped_prism_u(U_IN_E + 0.014, Z_EAVE + 0.014, Z_EAVE + 0.014, U_RIDGE_E - 0.008, Z_EAVE + 0.014, Z_RIDGE - 0.22,
                           V_N - T_EXT, V_N, "FH_Brick_Red")
    ext.add_sloped_prism_u(U_RIDGE_E + 0.008, Z_EAVE + 0.014, Z_RIDGE - 0.22, U_E_OUT - T_EXT - 0.014, Z_EAVE + 0.014, Z_EAVE + 0.014,
                           V_N - T_EXT, V_N, "FH_Brick_Red")
    # 1F NE black circular commercial kitchen exhaust louver (sv_2019-08_ne_russell.jpg!)
    ext.add_box(8.80, 9.75, V_N + 0.012, V_N + 0.38, 2.15, 3.05, "FH_Iron_Black")

    # 7. WEST FULL RED-BRICK GABLE END (starts 10mm North of South wall inner face -> 0 SW corner SAT!)
    w_ops = [
        (V_RIDGE_S - 0.54, V_RIDGE_S + 0.54, 4.60, 6.28),
        (V_RIDGE_S - 0.54, V_RIDGE_S + 0.54, 7.70, 9.38),
        (V_RIDGE_S - 0.38, V_RIDGE_S + 0.38, 10.50, 11.45),
    ]
    build_v_facade(V_S_SW + T_EXT + 0.010, V_IN_S, U_W, U_W + T_EXT, w_ops)
    for o in w_ops:
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_W, U_W + T_EXT, 1, 2 if o[3] < 10.0 else 1)
    # Full West triangular brick gable wall rising from Z_EAVE+0.014 to Z_RIDGE-0.22!
    ext.add_sloped_prism_v(V_S_SW + T_EXT + 0.014, Z_EAVE + 0.014, Z_EAVE + 0.014, V_RIDGE_S - 0.008, Z_EAVE + 0.014, Z_RIDGE - 0.22,
                           U_W, U_W + T_EXT, "FH_Brick_Red")
    ext.add_sloped_prism_v(V_RIDGE_S + 0.008, Z_EAVE + 0.014, Z_RIDGE - 0.22, V_IN_S - 0.014, Z_EAVE + 0.014, Z_EAVE + 0.014,
                           U_W, U_W + T_EXT, "FH_Brick_Red")

    # 8. NW INNER COURTYARD BRICK WALLS (14mm clear of adjacent corners -> 0 SAT!)
    cn_ops = [
        (-11.40, -9.80, 1.08, 3.00), (-8.80, -7.20, 1.08, 3.00), (-4.20, -2.40, 0.24, 2.75),
        (-11.80, -10.75, 4.60, 6.28), (-8.80, -7.75, 4.60, 6.28), (-5.20, -4.15, 4.60, 6.28), (-2.60, -1.65, 4.60, 6.28),
        (-11.80, -10.75, 7.70, 9.38), (-8.80, -7.75, 7.70, 9.38), (-5.20, -4.15, 7.70, 9.38), (-2.60, -1.65, 7.70, 9.38),
        (-11.65, -10.90, 10.55, 11.35), (-5.05, -4.30, 10.55, 11.35), (-2.50, -1.75, 10.55, 11.35),
    ]
    build_u_facade(U_W + T_EXT + 0.014, U_IN_E - 0.014, V_IN_S, V_IN_S - T_EXT, cn_ops)
    add_french_door_pair(ext, gls, "U", -4.20, -2.40, 0.24, 2.75, V_IN_S, V_IN_S - T_EXT)
    for o in cn_ops:
        if abs(o[0] - (-4.20)) < 0.01:
            continue
        add_window_u(ext, gls, o[0], o[1], o[2], o[3], V_IN_S, V_IN_S - T_EXT,
                     2 if (o[1] - o[0]) > 1.3 else 1, 2 if o[3] < 10.0 else 1)
    add_cross_gable_u(ext, gls, -11.60, -6.20, V_IN_S, V_RIDGE_S + 2.40, Z_EAVE, Z_GABLE_MD, "N", "arch_win")

    cw_ops = [
        (-3.60, -1.80, 0.24, 2.75), (-0.80, 1.00, 1.08, 3.00), (2.20, 4.00, 0.24, 2.75), (5.00, 6.80, 1.08, 3.00), (9.20, 11.00, 1.08, 3.00),
        (-2.80, -1.75, 4.60, 6.28), (0.80, 1.85, 4.60, 6.28), (4.40, 5.45, 4.60, 6.28), (8.00, 9.05, 4.60, 6.28), (11.80, 12.85, 4.60, 6.28),
        (-2.80, -1.75, 7.70, 9.38), (0.80, 1.85, 7.70, 9.38), (4.40, 5.45, 7.70, 9.38), (8.00, 9.05, 7.70, 9.38), (11.80, 12.85, 7.70, 9.38),
        (-2.65, -1.90, 10.55, 11.35), (0.95, 1.70, 10.55, 11.35), (8.15, 8.90, 10.55, 11.35), (11.95, 12.70, 10.55, 11.35),
    ]
    build_v_facade(V_IN_S + 0.014, V_N - T_EXT - 0.014, U_IN_E, U_IN_E + T_EXT, cw_ops)
    add_french_door_pair(ext, gls, "V", -3.60, -1.80, 0.24, 2.75, U_IN_E, U_IN_E + T_EXT)
    add_french_door_pair(ext, gls, "V", 2.20, 4.00, 0.24, 2.75, U_IN_E, U_IN_E + T_EXT)
    for o in cw_ops:
        if abs(o[0] - (-3.60)) < 0.01 or abs(o[0] - 2.20) < 0.01:
            continue
        add_window_v(ext, gls, o[0], o[1], o[2], o[3], U_IN_E, U_IN_E + T_EXT,
                     2 if (o[1] - o[0]) > 1.3 else 1, 2 if o[3] < 10.0 else 1)
    add_cross_gable_v(ext, gls, 2.40, 8.40, U_IN_E, U_RIDGE_E - 2.40, Z_EAVE, Z_GABLE_MD, "W", "arch_win")
    # Inner courtyard L-corner plaster corner column sealing (-1.16, -5.24) cleanly indoors (0 raw brick indoors!)
    ext.add_box(U_IN_E + 0.010, U_IN_E + T_EXT - 0.010, V_IN_S - T_EXT + 0.010, V_IN_S - 0.010, 0.010, Z_EAVE - 0.010,
                "FH_Wall_WarmWhite")

    # 9. ALTERNATING CREAM INDIANA LIMESTONE CORNER QUOINS ON EVERY PROJECTING CORNER!
    for qu, qv, su, sv in [
        (U_W, V_S_SW, -1, -1), (U_W, V_IN_S, -1, +1),
        (U_SW_J, V_S_GC, -1, -1), (U_SC_E, V_S_GC, +1, -1),
        (U_E_OUT, V_E_G1S, +1, -1), (U_E_OUT, V_E_G1N, +1, +1),
        (U_E_OUT, V_E_G2N, +1, -1), (U_E_OUT, V_N, +1, +1),
        (U_IN_E, V_N, -1, +1),
    ]:
        add_corner_quoins(ext, qu, qv, su, sv)

    # 10. SEAMLESS L-SHAPED MAIN DARK-SHINGLE GABLE ROOF (clean miter at South-Center -> SE Porch step -> ZERO overhang glitch!)
    ov = 0.42
    z_ov_s = Z_EAVE - (Z_RIDGE - Z_EAVE) / (V_RIDGE_S - V_S_SW) * ov
    z_ov_e = Z_EAVE - (Z_RIDGE - Z_EAVE) / (U_E_OUT - U_RIDGE_E) * ov
    # South Wing South slope: SW + South-Center bay up to U_SC_E+0.12 (V_S_SW-ov), then SE porch-backed South slope at V_S_PORCH-ov!
    ext.add_sloped_prism_v(V_S_SW - ov, z_ov_s - 0.22, z_ov_s, V_RIDGE_S - 0.010, Z_RIDGE - 0.22, Z_RIDGE,
                           U_W - ov, U_SC_E + 0.12, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    z_ov_sp = Z_EAVE - (Z_RIDGE - Z_EAVE) / (V_RIDGE_S - V_S_PORCH) * ov
    ext.add_sloped_prism_v(V_S_PORCH - ov, z_ov_sp - 0.22, z_ov_sp, V_RIDGE_S - 0.010, Z_RIDGE - 0.22, Z_RIDGE,
                           U_SC_E + 0.14, U_RIDGE_E - 0.012, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_v(V_RIDGE_S + 0.010, Z_RIDGE - 0.22, Z_RIDGE, V_IN_S + ov, z_ov_s - 0.22, z_ov_s,
                           U_W - ov, U_IN_E - 0.028, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    def add_roof_tri(p0, p1, p2, thick=0.22):
        top = [ext.bm.verts.new(to_world(*p)) for p in (p0, p1, p2)]
        bot = [ext.bm.verts.new(to_world(p[0], p[1], p[2] - thick)) for p in (p0, p1, p2)]
        ft = ext.bm.faces.new(top)
        ft.material_index = ext.midx("FH_Roof_Shingle")
        ft.normal_update()
        if ft.normal.z < 0:
            ft.normal_flip()
        ext._auto_uv_face(ft)
        fb = ext.bm.faces.new(list(reversed(bot)))
        fb.material_index = ext.midx("FH_Trim_White")
        for k in range(3):
            kn = (k + 1) % 3
            fs = ext.bm.faces.new([bot[k], bot[kn], top[kn], top[k]])
            fs.material_index = ext.midx("FH_Trim_White")

    add_roof_tri((U_RIDGE_E - 0.014, V_RIDGE_S + 0.014, Z_RIDGE), (U_IN_E + 0.045, V_RIDGE_S + 0.014, Z_RIDGE), (U_IN_E + 0.045, V_IN_S - 0.045, Z_EAVE))
    add_roof_tri((U_RIDGE_E - 0.014, V_RIDGE_S + 0.014, Z_RIDGE), (U_IN_E + 0.045, V_IN_S - 0.045, Z_EAVE), (U_RIDGE_E - 0.014, V_IN_S - 0.045, Z_RIDGE))

    # East Wing Main Gable Roof (runs N-S from V_IN_S to North gable end V_N+ov!)
    ext.add_sloped_prism_u(U_IN_E - ov, z_ov_e - 0.22, z_ov_e, U_RIDGE_E - 0.010, Z_RIDGE - 0.22, Z_RIDGE,
                           V_IN_S + 0.028, V_N + ov, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_u(U_RIDGE_E + 0.010, Z_RIDGE - 0.22, Z_RIDGE, U_E_OUT + ov, z_ov_e - 0.22, z_ov_e,
                           V_E_G1S - 0.02, V_N + ov, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    # SE East-Porch slope cleanly aligned with U_E_PORCH + ov!
    z_ov_ep = Z_EAVE - (Z_RIDGE - Z_EAVE) / (U_E_PORCH - U_RIDGE_E) * ov
    ext.add_sloped_prism_u(U_RIDGE_E + 0.010, Z_RIDGE - 0.22, Z_RIDGE, U_E_PORCH + ov, z_ov_ep - 0.22, z_ov_ep,
                           V_RIDGE_S + 0.014, V_E_G1S - 0.04, "FH_Trim_White", top_mat="FH_Roof_Shingle")

    # SE Corner Hipped Roof over 45-deg chamfered SE corner (tightly matched to SE porch eaves -> ZERO protruding wing!)
    r_apex = (U_RIDGE_E + 0.016, V_RIDGE_S - 0.016, Z_RIDGE)
    se_eave_ring = [
        (U_RIDGE_E + 0.016, V_S_PORCH - ov, z_ov_sp),
        (U_SE_C0 + 0.16, V_S_PORCH - ov, z_ov_sp),
        (U_E_PORCH + ov, V_SE_C1 - 0.16, z_ov_ep),
        (U_E_PORCH + ov, V_RIDGE_S - 0.016, z_ov_ep),
    ]
    for i in range(len(se_eave_ring) - 1):
        add_roof_tri(r_apex, se_eave_ring[i], se_eave_ring[i + 1])

    # Crisp white continuous eave fascia & gutters around building perimeter
    ext.add_box(U_W - 0.44, U_SC_E + 0.04, V_S_SW - 0.46, V_S_SW - 0.36, z_ov_s - 0.24, z_ov_s + 0.02, "FH_Trim_White")
    ext.add_box(U_E_OUT + 0.36, U_E_OUT + 0.46, V_E_G1S - 0.04, V_N + 0.44, z_ov_e - 0.24, z_ov_e + 0.02, "FH_Trim_White")
    # Small metallic rooftop plumbing vents (seen on SW roof slope in sv_2026-05_south_front.jpg)
    for vu in (-12.8, -12.1, -11.4):
        ext.add_cyl(vu, -16.2, Z_EAVE + 0.4, Z_EAVE + 1.45, 0.045, 0.045, 10, "FH_Steel_Brushed")

    # 11. WRAP-AROUND SE WHITE-COLUMNED PORCH + 45-DEG GABLED ENTRY PORTICO ('FH / 1028') + MONUMENT SIGN!
    # Concrete wrap-around porch floor deck following exact OSM v05..v09 outline (12mm clear of 1F limestone walls!)
    porch_poly = [
        (U_SC_E + 0.02, V_S_PORCH - 0.014), (U_SE_C0 + 0.014, V_S_PORCH - 0.014),
        (U_E_PORCH + 0.014, V_SE_C1 - 0.014), (U_E_PORCH + 0.014, V_E_G1S - 0.014),
        (13.68, V_E_G1S - 0.014), (13.68, -15.22), (9.30, -19.50), (U_SC_E + 0.02, -19.50),
    ]
    ext.add_prism(porch_poly, 0.00, Z_PORCH_FL, "FH_Concrete")
    # Porch fascia beam & shed roof wrapping South, 45-deg SE corner, and East arms (16mm clear of V_E_G1S brick!)
    ext.add_prism([
        (U_SC_E + 0.02, -19.54), (9.32, -19.54), (13.72, -15.20), (13.72, V_E_G1S - 0.016),
        (13.38, V_E_G1S - 0.016), (13.38, -15.06), (9.18, -19.20), (U_SC_E + 0.02, -19.20),
    ], Z_PORCH_EAVE - 0.34, Z_PORCH_EAVE, "FH_Trim_White")
    # Porch white beadboard soffit ceiling (3.20..3.28 -> cleanly above 3.17 entry door head!)
    ext.add_prism([
        (U_SC_E + 0.04, V_S_PORCH - 0.02), (U_SE_C0, V_S_PORCH - 0.02), (U_E_PORCH + 0.02, V_SE_C1),
        (U_E_PORCH + 0.02, V_E_G1S - 0.016), (13.40, V_E_G1S - 0.016), (13.40, -15.08), (9.20, -19.22), (U_SC_E + 0.04, -19.22),
    ], Z_PORCH_EAVE - 0.22, Z_PORCH_EAVE - 0.14, "FH_Trim_White")
    # Sloped dark-shingle shed roof over SE wrap-around porch (Z_PORCH_EAVE=3.42 up to 4.18 against brick wall!)
    ext.add_sloped_prism_v(-19.66, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08, V_S_PORCH - 0.02, 4.10, 4.22,
                           U_SC_E + 0.02, 9.35, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_u(U_E_PORCH + 0.02, 4.10, 4.22, 13.84, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08,
                           -15.26, V_E_G1S - 0.016, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    # 45-deg SE Gabled Entry Portico Roof & Pediment ('FH / 1028', matching ext_se_entry_portico_kjg.jpg!)
    # Centered on chamfer midpoint, projecting SE!
    pm_u = 0.5 * (9.30 + 13.68)  # 11.49
    pm_v = 0.5 * (-19.50 + -15.22)  # -17.36
    # Gable pediment front face at d_out = +0.20 along SE normal (nx, ny)
    gw = 2.65
    z_pe = Z_PORCH_EAVE - 0.04
    z_pp = Z_PORCH_EAVE + 1.85
    # White vertical beadboard gable triangle + textured 'FH / 1028' front face
    p_gl = (pm_u - gw * tx, pm_v - gw * ty)
    p_gr = (pm_u + gw * tx, pm_v + gw * ty)
    p_gt = (pm_u, pm_v)
    # Build solid triangular gable wall 0.24m thick
    g_front = [(p_gl[0] + 0.16 * nx, p_gl[1] + 0.16 * ny, z_pe),
               (p_gr[0] + 0.16 * nx, p_gr[1] + 0.16 * ny, z_pe),
               (p_gt[0] + 0.16 * nx, p_gt[1] + 0.16 * ny, z_pp)]
    g_back = [(p[0] - 0.24 * nx, p[1] - 0.24 * ny, p[2]) for p in g_front]
    ext.add_poly3d(g_front, "FH_Trim_White")
    ext.add_poly3d(list(reversed(g_back)), "FH_Trim_White")
    for k in range(3):
        kn = (k + 1) % 3
        ext.add_quad([g_back[k], g_back[kn], g_front[kn], g_front[k]], "FH_Trim_White")
    # 'FH / 1028' graphic plaque flush 14mm in front of white gable pediment
    grx.add_quad([
        (pm_u - 1.18 * tx + 0.175 * nx, pm_v - 1.18 * ty + 0.175 * ny, z_pe + 0.06),
        (pm_u + 1.18 * tx + 0.175 * nx, pm_v + 1.18 * ty + 0.175 * ny, z_pe + 0.06),
        (pm_u + 1.18 * tx + 0.175 * nx, pm_v + 1.18 * ty + 0.175 * ny, z_pe + 1.18),
        (pm_u - 1.18 * tx + 0.175 * nx, pm_v - 1.18 * ty + 0.175 * ny, z_pe + 1.18),
    ], "FH_Tex_Portico", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Dual-slope dark shingle portico gable roof extending NW back into chamfer brick wall!
    for s_side in (-1.0, 1.0):
        pe = (pm_u + s_side * (gw + 0.28) * tx, pm_v + s_side * (gw + 0.28) * ty)
        z_pe2 = z_pe - (z_pp - z_pe) / gw * 0.28
        a0 = (pe[0] + 0.36 * nx, pe[1] + 0.36 * ny, z_pe2)
        a1 = (pm_u + 0.36 * nx, pm_v + 0.36 * ny, z_pp + 0.04)
        b1 = (pm_u - 3.30 * nx, pm_v - 3.30 * ny, z_pp + 0.04)
        b0 = (pe[0] - 3.30 * nx, pe[1] - 3.30 * ny, z_pe2)
        add_roof_tri(a0, a1, b1, thick=0.16)
        add_roof_tri(a0, b1, b0, thick=0.16)

    # Tapered white Craftsman columns on brick-and-limestone plinths around SE wrap-around porch!
    se_cols = [
        (0.55, -19.22), (3.50, -19.22), (6.45, -19.22), (9.12, -19.22),
        (pm_u - 1.85 * tx, pm_v - 1.85 * ty), (pm_u + 1.85 * tx, pm_v + 1.85 * ty),
        (13.40, -15.05), (13.40, -12.10), (13.40, -9.10), (13.40, -6.10),
    ]
    for cu, cv in se_cols:
        add_porch_column(ext, cu, cv, Z_PORCH_FL, Z_PORCH_EAVE - 0.34)
    # Hanging black cylindrical glass porch lantern centered over front entry door (10mm clear of rod/caps!)
    lu, lv = pm_u - 1.35 * nx, pm_v - 1.35 * ny
    ext.add_cyl(lu, lv, Z_PORCH_EAVE - 0.69, Z_PORCH_EAVE - 0.24, 0.015, 0.015, 8, "FH_Iron_Black")
    ext.add_cyl(lu, lv, Z_PORCH_EAVE - 1.00, Z_PORCH_EAVE - 0.77, 0.11, 0.11, 14, "FH_Light_Warm")
    ext.add_cyl(lu, lv, Z_PORCH_EAVE - 1.07, Z_PORCH_EAVE - 1.01, 0.13, 0.13, 14, "FH_Iron_Black")
    ext.add_cyl(lu, lv, Z_PORCH_EAVE - 0.76, Z_PORCH_EAVE - 0.70, 0.13, 0.13, 14, "FH_Iron_Black")
    # Diagonal green & white FH flag mounted on right portico column (ext_se_monument_flag_purdue.jpg!)
    fu, fv = pm_u + 1.85 * tx, pm_v + 1.85 * ty
    ext.add_cyl(fu + 0.35 * nx, fv + 0.35 * ny, 2.25, 3.15, 0.016, 0.016, 8, "FH_Brass")
    grx.add_quad([
        (fu + 0.35 * nx, fv + 0.35 * ny, 2.30),
        (fu + 0.35 * nx + 0.95 * tx, fv + 0.35 * ny + 0.95 * ty, 2.10),
        (fu + 0.35 * nx + 0.95 * tx, fv + 0.35 * ny + 0.95 * ty, 2.95),
        (fu + 0.35 * nx, fv + 0.35 * ny, 3.10),
    ], "FH_Tex_Flag", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Concrete SE entry steps (strictly outside porch_poly -> 0 SAT!)
    for d0_s, d1_s, zh in ((0.02, 0.44, 0.16), (0.46, 0.88, 0.08)):
        pts_st = [
            (pm_u - 1.55 * tx + d0_s * nx, pm_v - 1.55 * ty + d0_s * ny),
            (pm_u + 1.55 * tx + d0_s * nx, pm_v + 1.55 * ty + d0_s * ny),
            (pm_u + 1.55 * tx + d1_s * nx, pm_v + 1.55 * ty + d1_s * ny),
            (pm_u - 1.55 * tx + d1_s * nx, pm_v - 1.55 * ty + d1_s * ny),
        ]
        ext.add_prism(pts_st, 0.00, zh, "FH_Concrete")
    for side in (-1.45, 1.45):
        for rd in (-0.25, 0.72):
            ext.add_cyl(pm_u + side * tx + rd * nx, pm_v + side * ty + rd * ny, 0.092, 1.06, 0.018, 0.018, 8, "FH_Chrome")
        # Sloped tubular brushed-aluminum handrail bar connecting posts
        p_ra = (pm_u + side * tx - 0.25 * nx, pm_v + side * ty - 0.25 * ny)
        p_rb = (pm_u + side * tx + 0.72 * nx, pm_v + side * ty + 0.72 * ny)
        ext.add_prism([
            (p_ra[0] - 0.02 * tx, p_ra[1] - 0.02 * ty), (p_rb[0] - 0.02 * tx, p_rb[1] - 0.02 * ty),
            (p_rb[0] + 0.02 * tx, p_rb[1] + 0.02 * ty), (p_ra[0] + 0.02 * tx, p_ra[1] + 0.02 * ty),
        ], 1.04, 1.08, "FH_Chrome")
    # Red porch swing/bench on East SE porch & Green porch bench on South SE porch (sv_2019-08_east_mid & sv_2026-05_south_front!)
    ext.add_box(11.65, 12.35, -10.80, -9.20, Z_PORCH_FL + 0.42, Z_PORCH_FL + 0.48, "FH_Porch_Red")
    ext.add_box(11.65, 11.75, -10.80, -9.20, Z_PORCH_FL + 0.488, Z_PORCH_FL + 0.96, "FH_Porch_Red")
    ext.add_box(1.50, 3.10, -18.55, -17.85, Z_PORCH_FL + 0.42, Z_PORCH_FL + 0.48, "FH_Porch_Green")
    ext.add_box(1.50, 3.10, -17.95, -17.85, Z_PORCH_FL + 0.488, Z_PORCH_FL + 0.96, "FH_Porch_Green")

    # ARCHED INDIANA LIMESTONE MONUMENT SIGN ('FarmHouse Fraternity / Purdue Chapter / 1952')!
    # Positioned neatly right in front of the SE porch wing (strictly within compact SE corner, matching ext_se_monument_flag_purdue.jpg!)
    ms_u, ms_v = 13.65, -16.85
    # Flanking red-brick wing walls + arched limestone center tablet
    def mon_prism(s0, s1, d0, d1, z0, z1, mat_name):
        pts = [
            (ms_u + s0 * tx + d0 * nx, ms_v + s0 * ty + d0 * ny),
            (ms_u + s1 * tx + d0 * nx, ms_v + s1 * ty + d0 * ny),
            (ms_u + s1 * tx + d1 * nx, ms_v + s1 * ty + d1 * ny),
            (ms_u + s0 * tx + d1 * nx, ms_v + s0 * ty + d1 * ny),
        ]
        ext.add_prism(pts, z0, z1, mat_name)

    mon_prism(-1.65, 1.65, -0.22, 0.22, 0.00, 0.14, "FH_Concrete")
    mon_prism(-1.58, -0.78, -0.18, 0.18, 0.148, 1.08, "FH_Brick_Red")
    mon_prism(0.78, 1.58, -0.18, 0.18, 0.148, 1.08, "FH_Brick_Red")
    mon_prism(-0.77, 0.77, -0.16, 0.16, 0.148, 1.38, "FH_Limestone_Trim")
    grx.add_quad([
        (ms_u - 0.72 * tx + 0.172 * nx, ms_v - 0.72 * ty + 0.172 * ny, 0.24),
        (ms_u + 0.72 * tx + 0.172 * nx, ms_v + 0.72 * ty + 0.172 * ny, 0.24),
        (ms_u + 0.72 * tx + 0.172 * nx, ms_v + 0.72 * ty + 0.172 * ny, 1.32),
        (ms_u - 0.72 * tx + 0.172 * nx, ms_v - 0.72 * ty + 0.172 * ny, 1.32),
    ], "FH_Tex_Monument", [(0, 0), (1, 0), (1, 1), (0, 1)])

    # 12. NORTH REAR 4-COLUMN GABLED ENTRY CANOPY (OSM v11..v13: u=-3.46..+2.58, v=15.92..19.46, sv_2019-08_north_far.jpg!)
    ext.add_box(-3.46, 2.58, V_N + 0.02, 19.46, 0.00, Z_PORCH_FL, "FH_Concrete")
    ext.add_box(-3.46, 2.58, V_N + 0.04, 19.46, Z_PORCH_EAVE - 0.34, Z_PORCH_EAVE, "FH_Trim_White")
    ext.add_sloped_prism_u(-3.66, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08, -0.44, Z_PORCH_EAVE + 1.05, Z_PORCH_EAVE + 1.18,
                           V_N + 0.02, 19.62, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_u(-0.44, Z_PORCH_EAVE + 1.05, Z_PORCH_EAVE + 1.18, 2.78, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08,
                           V_N + 0.02, 19.62, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    for cu in (-3.18, -0.44, 2.30):
        add_porch_column(ext, cu, 19.16, Z_PORCH_FL, Z_PORCH_EAVE - 0.34, plinth_h=0.84, shaft_w=0.26)
    add_porch_column(ext, -3.18, 16.30, Z_PORCH_FL, Z_PORCH_EAVE - 0.34, plinth_h=0.84, shaft_w=0.26)

    # 13. NW INNER COURTYARD L-SHAPED COVERED PORCH ARCADE + GREEN/GOLD 'FH' BASKETBALL COURT!
    # Matches ext_nw_courtyard_arcade_kjg.jpg & aerial_indiana_6in_osm_overlay.png 1:1!
    ext.add_box(-13.30, -1.18, V_IN_S + 0.02, -2.90, 0.00, Z_PORCH_FL, "FH_Concrete")
    ext.add_box(-3.50, -1.18, -2.89, V_N, 0.00, Z_PORCH_FL, "FH_Concrete")
    # Arcade fascia & dark-shingle shed roofs
    ext.add_box(-13.30, -3.50, -3.22, -2.90, Z_PORCH_EAVE - 0.32, Z_PORCH_EAVE, "FH_Trim_White")
    ext.add_box(-3.50, -3.18, -3.22, V_N, Z_PORCH_EAVE - 0.32, Z_PORCH_EAVE, "FH_Trim_White")
    ext.add_sloped_prism_v(V_IN_S + 0.02, 4.10, 4.22, -2.76, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08,
                           -13.38, -3.20, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    ext.add_sloped_prism_u(-3.64, Z_PORCH_EAVE - 0.04, Z_PORCH_EAVE + 0.08, U_IN_E - 0.02, 4.10, 4.22,
                           -2.90, V_N, "FH_Trim_White", top_mat="FH_Roof_Shingle")
    # Courtyard white Craftsman columns on brick-and-limestone plinths!
    for cu in (-12.95, -9.80, -6.65, -3.35):
        add_porch_column(ext, cu, -3.08, Z_PORCH_FL, Z_PORCH_EAVE - 0.32, plinth_h=0.84, shaft_w=0.26)
    for cv in (0.60, 4.30, 8.00, 11.70, 15.40):
        add_porch_column(ext, -3.35, cv, Z_PORCH_FL, Z_PORCH_EAVE - 0.32, plinth_h=0.84, shaft_w=0.26)

    # Iconic Green & Yellow-Gold 'FH' Courtyard Basketball Court strictly inside NW L-notch!
    ext.add_box(-13.20, -3.70, -2.50, 15.80, 0.00, 0.08, "FH_Concrete")
    grx.add_quad([
        (-12.90, -2.10, 0.092), (-4.00, -2.10, 0.092), (-4.00, 15.40, 0.092), (-12.90, 15.40, 0.092)
    ], "FH_Tex_Court", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Twin Black Steel Goalrilla Basketball Hoops w/ TRUE HOLLOW-FRAME CLEAR TEMPERED GLASS BACKBOARDS!
    for hv, sgn_h in ((-1.85, 1.0), (15.15, -1.0)):
        hc_u = -8.45
        ext.add_box(hc_u - 0.09, hc_u + 0.09, hv - 0.09, hv + 0.09, 0.102, 3.18, "FH_Iron_Black")
        ext.add_box(hc_u - 0.07, hc_u + 0.07, min(hv, hv + sgn_h * 0.90), max(hv, hv + sgn_h * 0.90), 2.96, 3.12, "FH_Iron_Black")
        bv = hv + sgn_h * 0.92
        # 4-sided hollow steel perimeter frame surrounding crystal-clear glass backboard!
        ext.add_box(hc_u - 0.92, hc_u + 0.92, bv - 0.025, bv + 0.025, 2.92, 2.98, "FH_Iron_Black")
        ext.add_box(hc_u - 0.92, hc_u + 0.92, bv - 0.025, bv + 0.025, 3.92, 3.98, "FH_Iron_Black")
        ext.add_box(hc_u - 0.92, hc_u - 0.86, bv - 0.025, bv + 0.025, 2.988, 3.912, "FH_Iron_Black")
        ext.add_box(hc_u + 0.86, hc_u + 0.92, bv - 0.025, bv + 0.025, 2.988, 3.912, "FH_Iron_Black")
        gls.add_box(hc_u - 0.85, hc_u + 0.85, bv - 0.008, bv + 0.008, 2.99, 3.91, "FH_Glass_Clear")
        # White shooter's box lines on clear backboard + orange steel rim!
        sv_sh = bv + sgn_h * 0.024
        ext.add_box(hc_u - 0.28, hc_u + 0.28, sv_sh - 0.005, sv_sh + 0.005, 3.06, 3.09, "FH_Trim_White")
        ext.add_box(hc_u - 0.28, hc_u + 0.28, sv_sh - 0.005, sv_sh + 0.005, 3.44, 3.47, "FH_Trim_White")
        ext.add_box(hc_u - 0.28, hc_u - 0.25, sv_sh - 0.005, sv_sh + 0.005, 3.096, 3.434, "FH_Trim_White")
        ext.add_box(hc_u + 0.25, hc_u + 0.28, sv_sh - 0.005, sv_sh + 0.005, 3.096, 3.434, "FH_Trim_White")
        rv = bv + sgn_h * 0.28
        ext.add_cyl(hc_u, rv, 3.03, 3.07, 0.23, 0.23, 16, "FH_Rim_Orange")

    # 14. ORGANIC MULTI-CLUSTER DARK-EVERGREEN FOUNDATION HEDGES & SLATTED WROUGHT-IRON WEST SERVICE FENCE!
    def add_hedge_run_u(u0, u1, vc):
        u = u0
        idx = 0
        while u <= u1:
            r = 0.36 + (idx % 3) * 0.06
            h = 0.34 + ((idx * 2) % 3) * 0.05
            ext.add_ellipsoid(u, vc + ((idx % 2) - 0.5) * 0.08, h * 0.82, r, r * 0.85, h, "FH_Shrub_Green", 10, 7)
            u += 0.52
            idx += 1

    def add_hedge_run_v(uc, v0, v1):
        v = v0
        idx = 0
        while v <= v1:
            r = 0.36 + (idx % 3) * 0.06
            h = 0.34 + ((idx * 2) % 3) * 0.05
            ext.add_ellipsoid(uc + ((idx % 2) - 0.5) * 0.08, v, h * 0.82, r * 0.85, r, h, "FH_Shrub_Green", 10, 7)
            v += 0.52
            idx += 1

    add_hedge_run_u(-13.3, -8.1, V_S_SW - 0.58)
    add_hedge_run_u(-6.9, -0.5, V_S_GC - 0.50)
    add_hedge_run_v(U_E_OUT + 0.52, -5.2, 0.7)
    add_hedge_run_v(U_E_OUT + 0.52, 2.0, 8.5)
    add_hedge_run_v(U_E_OUT + 0.52, 10.0, 15.2)

    # Slatted black wrought-iron service/dumpster fence enclosing West pad (matching ext_nw_courtyard_arcade_kjg.jpg!)
    ext.add_box(U_W - 1.90, U_W - 0.02, -9.60, -5.30, 0.00, 0.08, "FH_Concrete")
    for pu, pv in ((U_W - 1.86, -9.56), (U_W - 1.86, -7.45), (U_W - 1.86, -5.34), (U_W - 0.14, -9.56), (U_W - 0.14, -5.34)):
        ext.add_box(pu - 0.04, pu + 0.04, pv - 0.04, pv + 0.04, 0.09, 2.08, "FH_Iron_Black")
    for rz in (0.28, 1.98):
        ext.add_box(U_W - 1.88, U_W - 1.84, -9.52, -5.38, rz, rz + 0.04, "FH_Iron_Black")
        ext.add_box(U_W - 1.80, U_W - 0.18, -9.58, -9.54, rz, rz + 0.04, "FH_Iron_Black")
        ext.add_box(U_W - 1.80, U_W - 0.18, -5.36, -5.32, rz, rz + 0.04, "FH_Iron_Black")
    for k in range(28):
        pv = -9.44 + k * (4.00 / 27.0)
        ext.add_box(U_W - 1.87, U_W - 1.85, pv - 0.012, pv + 0.012, 0.328, 1.972, "FH_Iron_Black")
    for k in range(11):
        pu = U_W - 1.72 + k * (1.50 / 10.0)
        ext.add_box(pu - 0.012, pu + 0.012, -9.57, -9.55, 0.328, 1.972, "FH_Iron_Black")
        ext.add_box(pu - 0.012, pu + 0.012, -5.35, -5.33, 0.328, 1.972, "FH_Iron_Black")


# ---------------------------------------------------------------------------
# Interior Furniture, Doors, Stairwells, Bathrooms & Native Lighting Helpers
# ---------------------------------------------------------------------------
def add_fixture_light(coll, root, name: str, u: float, v: float, z: float,
                      sx: float, sy: float, energy: float,
                      color=(1.0, 0.94, 0.84)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo


def add_ceiling_troffer(b: UVBuilder, uc: float, vc: float, z_clg: float, sx: float = 0.60, sy: float = 0.60):
    b.add_box(uc - 0.5 * sx, uc + 0.5 * sx, vc - 0.5 * sy, vc + 0.5 * sy, z_clg - 0.032, z_clg - 0.008, "FH_Trim_White")
    b.add_box(uc - 0.44 * sx, uc + 0.44 * sx, vc - 0.44 * sy, vc + 0.44 * sy, z_clg - 0.046, z_clg - 0.039, "FH_Light_Cool")


def add_drum_bowl_chandelier(b: UVBuilder, uc: float, vc: float, z_clg: float):
    """Photo-matched 1F Dining Hall circular dark-bronze drum bowl chandelier (int_f1_dining_hall_kjg.jpg!)."""
    b.add_cyl(uc, vc, z_clg - 0.05, z_clg - 0.008, 0.08, 0.08, 12, "FH_Bronze_Dark")
    b.add_cyl(uc, vc, z_clg - 0.66, z_clg - 0.05, 0.014, 0.014, 8, "FH_Bronze_Dark")
    # Dark-bronze circular drum ring w/ glowing frosted-glass hemisphere bowl!
    b.add_cyl(uc, vc, z_clg - 0.78, z_clg - 0.64, 0.44, 0.44, 24, "FH_Bronze_Dark")
    b.add_ellipsoid(uc, vc, z_clg - 0.76, 0.40, 0.40, 0.24, "FH_Light_Warm", 20, 10)
    # 8 small glowing warm square accent windows around the dark bronze drum band!
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        b.add_box(uc + 0.44 * math.cos(a) - 0.032, uc + 0.44 * math.cos(a) + 0.032,
                  vc + 0.44 * math.sin(a) - 0.032, vc + 0.44 * math.sin(a) + 0.032,
                  z_clg - 0.74, z_clg - 0.68, "FH_Light_Warm")


def add_2tier_ring_chandelier(b: UVBuilder, uc: float, vc: float, z_clg: float):
    """Photo-matched 1F Grand Parlor 2-tier circular black-iron candle-ring chandelier (int_f1_parlor_lounge_kjg.jpg!)."""
    b.add_cyl(uc, vc, z_clg - 0.05, z_clg - 0.008, 0.09, 0.09, 14, "FH_Iron_Black")
    b.add_cyl(uc, vc, z_clg - 0.75, z_clg - 0.05, 0.016, 0.016, 8, "FH_Iron_Black")
    # Upper ring (R=0.42, 8 glowing candles) + Lower ring (R=0.74, 14 glowing candles)
    for r_ring, z_r, n_c in ((0.42, z_clg - 0.72, 8), (0.74, z_clg - 0.96, 14)):
        segs = 24
        for i in range(segs):
            a0 = 2.0 * math.pi * i / segs
            a1 = 2.0 * math.pi * (i + 1) / segs
            pts = [
                (uc + (r_ring - 0.035) * math.cos(a0), vc + (r_ring - 0.035) * math.sin(a0)),
                (uc + (r_ring + 0.035) * math.cos(a0), vc + (r_ring + 0.035) * math.sin(a0)),
                (uc + (r_ring + 0.035) * math.cos(a1), vc + (r_ring + 0.035) * math.sin(a1)),
                (uc + (r_ring - 0.035) * math.cos(a1), vc + (r_ring - 0.035) * math.sin(a1)),
            ]
            b.add_prism(pts, z_r - 0.045, z_r + 0.045, "FH_Iron_Black")
        for k in range(n_c):
            a = 2.0 * math.pi * k / n_c
            cu, cv = uc + r_ring * math.cos(a), vc + r_ring * math.sin(a)
            b.add_cyl(cu, cv, z_r + 0.058, z_r + 0.168, 0.022, 0.024, 10, "FH_Light_Warm")


def add_cased_door(b: UVBuilder, c0: float, c1: float, p0: float, p1: float, z0: float, z1: float,
                   axis: str = "U", ajar_deg: float = 0.0, mat_leaf: str = "FH_Wood_Oak"):
    """Framed interior door with 4-sided trim casing (10mm clear of wall edges -> 0 SAT!), ajar leaf & brass levers."""
    pm = 0.5 * (p0 + p1)
    if axis == "U":
        for pa, pb in ((p0 - 0.032, p0 - 0.009), (p1 + 0.009, p1 + 0.032)):
            b.add_box(c0 - 0.07, c1 + 0.07, pa, pb, z1 + 0.008, z1 + 0.07, "FH_Wood_Walnut")
            b.add_box(c0 - 0.07, c0 - 0.008, pa, pb, z0 + 0.008, z1 + 0.002, "FH_Wood_Walnut")
            b.add_box(c1 + 0.008, c1 + 0.07, pa, pb, z0 + 0.008, z1 + 0.002, "FH_Wood_Walnut")
        b.add_box(c0 + 0.009, c1 - 0.009, p0 + 0.009, p1 - 0.009, z1 - 0.042, z1 - 0.009, "FH_Wood_Walnut")
        b.add_box(c0 + 0.009, c0 + 0.042, p0 + 0.009, p1 - 0.009, z0 + 0.009, z1 - 0.048, "FH_Wood_Walnut")
        b.add_box(c1 - 0.042, c1 - 0.009, p0 + 0.009, p1 - 0.009, z0 + 0.009, z1 - 0.048, "FH_Wood_Walnut")
        if ajar_deg >= 0.0:
            w_l = (c1 - c0) - 0.11
            rad = math.radians(ajar_deg)
            u_h, v_h = c0 + 0.052, pm
            u_e, v_e = u_h + w_l * math.cos(rad), v_h + w_l * math.sin(rad)
            nx, ny = -math.sin(rad) * 0.022, math.cos(rad) * 0.022
            b.add_prism([(u_h - nx, v_h - ny), (u_e - nx, v_e - ny), (u_e + nx, v_e + ny), (u_h + nx, v_h + ny)],
                        z0 + 0.022, z1 - 0.055, mat_leaf)
            hu, hv = u_h + 0.86 * w_l * math.cos(rad), v_h + 0.86 * w_l * math.sin(rad)
            b.add_box(hu - 0.05, hu + 0.05, hv - 0.065, hv + 0.065, z0 + 0.94, z0 + 0.98, "FH_Brass")
    else:
        for pa, pb in ((p0 - 0.032, p0 - 0.009), (p1 + 0.009, p1 + 0.032)):
            b.add_box(pa, pb, c0 - 0.07, c1 + 0.07, z1 + 0.008, z1 + 0.07, "FH_Wood_Walnut")
            b.add_box(pa, pb, c0 - 0.07, c0 - 0.008, z0 + 0.008, z1 + 0.002, "FH_Wood_Walnut")
            b.add_box(pa, pb, c1 + 0.008, c1 + 0.07, z0 + 0.008, z1 + 0.002, "FH_Wood_Walnut")
        b.add_box(p0 + 0.009, p1 - 0.009, c0 + 0.009, c1 - 0.009, z1 - 0.042, z1 - 0.009, "FH_Wood_Walnut")
        b.add_box(p0 + 0.009, p1 - 0.009, c0 + 0.009, c0 + 0.042, z0 + 0.009, z1 - 0.048, "FH_Wood_Walnut")
        b.add_box(p0 + 0.009, p1 - 0.009, c1 - 0.042, c1 - 0.009, z0 + 0.009, z1 - 0.048, "FH_Wood_Walnut")
        if ajar_deg >= 0.0:
            w_l = (c1 - c0) - 0.11
            rad = math.radians(ajar_deg)
            u_h, v_h = pm, c0 + 0.052
            u_e, v_e = u_h + w_l * math.sin(rad), v_h + w_l * math.cos(rad)
            nx, ny = math.cos(rad) * 0.022, -math.sin(rad) * 0.022
            b.add_prism([(u_h - nx, v_h - ny), (u_e - nx, v_e - ny), (u_e + nx, v_e + ny), (u_h + nx, v_h + ny)],
                        z0 + 0.022, z1 - 0.055, mat_leaf)
            hu, hv = u_h + 0.86 * w_l * math.sin(rad), v_h + 0.86 * w_l * math.cos(rad)
            b.add_box(hu - 0.065, hu + 0.065, hv - 0.05, hv + 0.05, z0 + 0.94, z0 + 0.98, "FH_Brass")


def add_framed_art(g_b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                   facing: str, tex_mat: str, frame_mat: str = "FH_Wood_Walnut", pad: float = 0.05):
    """Walnut-framed artwork/banner/composite cleanly offset from wall -> 0 SAT."""
    g_b.add_box(u0, u1, v0, v1, z0, z1, frame_mat)
    eps = 0.012
    if facing == "S":
        g_b.add_quad([(u0 + pad, v0 - eps, z0 + pad), (u1 - pad, v0 - eps, z0 + pad),
                      (u1 - pad, v0 - eps, z1 - pad), (u0 + pad, v0 - eps, z1 - pad)],
                     tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    elif facing == "N":
        g_b.add_quad([(u1 - pad, v1 + eps, z0 + pad), (u0 + pad, v1 + eps, z0 + pad),
                      (u0 + pad, v1 + eps, z1 - pad), (u1 - pad, v1 + eps, z1 - pad)],
                     tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    elif facing == "E":
        g_b.add_quad([(u1 + eps, v0 + pad, z0 + pad), (u1 + eps, v1 - pad, z0 + pad),
                      (u1 + eps, v1 - pad, z1 - pad), (u1 + eps, v0 + pad, z1 - pad)],
                     tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
    else:  # W
        g_b.add_quad([(u0 - eps, v1 - pad, z0 + pad), (u0 - eps, v0 + pad, z0 + pad),
                      (u0 - eps, v0 + pad, z1 - pad), (u0 - eps, v1 - pad, z1 - pad)],
                     tex_mat, [(0, 0), (1, 0), (1, 1), (0, 1)])


def add_dining_chair(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float, mat="FH_Wood_Walnut"):
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lx, ly):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca)

    for sx, sy in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
        lu, lv = loc(sx, sy)
        b.add_cyl(lu, lv, z0 + 0.015, z0 + 0.45, 0.016, 0.018, 8, mat)
    pts = [loc(-0.20, -0.19), loc(0.20, -0.19), loc(0.20, 0.19), loc(-0.20, 0.19)]
    b.add_prism(pts, z0 + 0.452, z0 + 0.492, mat)
    for sx in (-0.18, 0.18):
        bu, bv = loc(sx, -0.18)
        b.add_cyl(bu, bv, z0 + 0.496, z0 + 0.88, 0.016, 0.016, 8, mat)
    for sz in (0.62, 0.74, 0.85):
        bpts = [loc(-0.19, -0.20), loc(0.19, -0.20), loc(0.19, -0.165), loc(-0.19, -0.165)]
        b.add_prism(bpts, z0 + sz, z0 + sz + 0.042, mat)


def add_dining_table_6(b: UVBuilder, uc: float, vc: float, z0: float):
    """Photo-matched dark-walnut 6-seat FarmHouse dining table w/ 6 espresso slat-back chairs!"""
    b.add_box(uc - 1.05, uc + 1.05, vc - 0.48, vc + 0.48, z0 + 0.72, z0 + 0.77, "FH_Wood_Walnut")
    for lu in (uc - 0.96, uc + 0.90):
        for lv in (vc - 0.42, vc + 0.36):
            b.add_box(lu, lu + 0.06, lv, lv + 0.06, z0 + 0.008, z0 + 0.714, "FH_Wood_Walnut")
    for cu in (uc - 0.68, uc, uc + 0.68):
        add_dining_chair(b, cu, vc - 0.66, z0, 0.0)
        add_dining_chair(b, cu, vc + 0.66, z0, 180.0)


def add_sofa(b: UVBuilder, uc: float, vc: float, z0: float, width: float, facing: str, mat: str = "FH_Fabric_Taupe"):
    depth = 0.88
    if facing in ("N", "S"):
        u0, u1 = uc - 0.5 * width, uc + 0.5 * width
        v0, v1 = vc - 0.5 * depth, vc + 0.5 * depth
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                b.add_cyl(lu, lv, z0 + 0.008, z0 + 0.10, 0.025, 0.028, 8, "FH_Wood_Walnut")
        b.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.108, z0 + 0.28, mat)
        b.add_box(u0, u0 + 0.16, v0 + 0.02, v1 - 0.02, z0 + 0.286, z0 + 0.64, mat)
        b.add_box(u1 - 0.16, u1, v0 + 0.02, v1 - 0.02, z0 + 0.286, z0 + 0.64, mat)
        bv0, bv1 = (v0 + 0.02, v0 + 0.20) if facing == "N" else (v1 - 0.20, v1 - 0.02)
        sv0, sv1 = (v0 + 0.21, v1 - 0.01) if facing == "N" else (v0 + 0.01, v1 - 0.21)
        b.add_box(u0 + 0.168, u1 - 0.168, bv0, bv1, z0 + 0.286, z0 + 0.86, mat)
        b.add_box(u0 + 0.168, u1 - 0.168, sv0, sv1, z0 + 0.286, z0 + 0.45, mat)
    else:
        u0, u1 = uc - 0.5 * depth, uc + 0.5 * depth
        v0, v1 = vc - 0.5 * width, vc + 0.5 * width
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                b.add_cyl(lu, lv, z0 + 0.008, z0 + 0.10, 0.025, 0.028, 8, "FH_Wood_Walnut")
        b.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.108, z0 + 0.28, mat)
        b.add_box(u0 + 0.02, u1 - 0.02, v0, v0 + 0.16, z0 + 0.286, z0 + 0.64, mat)
        b.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.16, v1, z0 + 0.286, z0 + 0.64, mat)
        bu0, bu1 = (u0 + 0.02, u0 + 0.20) if facing == "E" else (u1 - 0.20, u1 - 0.02)
        su0, su1 = (u0 + 0.21, u1 - 0.01) if facing == "E" else (u0 + 0.01, u1 - 0.21)
        b.add_box(bu0, bu1, v0 + 0.168, v1 - 0.168, z0 + 0.286, z0 + 0.86, mat)
        b.add_box(su0, su1, v0 + 0.168, v1 - 0.168, z0 + 0.286, z0 + 0.45, mat)


def add_twin_bed(b: UVBuilder, u0: float, v0: float, z0: float, orient: str = "U",
                 quilt_mat: str = "FH_Bed_Green", bunk: bool = False):
    """Solid oak fraternity twin bed or 2-tier dorm bunk bed (0.98 x 2.02 m)."""
    du, dv = (2.02, 0.98) if orient == "U" else (0.98, 2.02)
    u1, v1 = u0 + du, v0 + dv
    top_post = z0 + (1.88 if bunk else 0.98)
    for pu in (u0 + 0.02, u1 - 0.08):
        for pv in (v0 + 0.02, v1 - 0.08):
            b.add_box(pu, pu + 0.06, pv, pv + 0.06, z0 + 0.008, top_post, "FH_Wood_Oak")
    levels = (0.38, 1.32) if bunk else (0.38,)
    for zl in levels:
        b.add_box(u0 + 0.086, u1 - 0.086, v0 + 0.03, v1 - 0.03, z0 + zl - 0.08, z0 + zl, "FH_Wood_Oak")
        b.add_box(u0 + 0.10, u1 - 0.10, v0 + 0.05, v1 - 0.05, z0 + zl + 0.008, z0 + zl + 0.20, "FH_Pillow_White")
        # Quilt covering foot 75% of mattress + plump pillow at head
        if orient == "U":
            b.add_box(u0 + 0.56, u1 - 0.09, v0 + 0.04, v1 - 0.04, z0 + zl + 0.208, z0 + zl + 0.24, quilt_mat)
            b.add_box(u0 + 0.14, u0 + 0.48, v0 + 0.14, v1 - 0.14, z0 + zl + 0.208, z0 + zl + 0.30, "FH_Pillow_White")
        else:
            b.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.56, v1 - 0.09, z0 + zl + 0.208, z0 + zl + 0.24, quilt_mat)
            b.add_box(u0 + 0.14, u1 - 0.14, v0 + 0.14, v0 + 0.48, z0 + zl + 0.208, z0 + zl + 0.30, "FH_Pillow_White")


def add_study_desk(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float):
    """Oak brother study desk w/ laptop, desk lamp, bookshelf hutch & chair."""
    if abs(yaw_deg % 180) < 1.0:
        u0, u1, v0, v1 = uc - 0.65, uc + 0.65, vc - 0.32, vc + 0.32
        b.add_box(u0, u1, v0, v1, z0 + 0.72, z0 + 0.76, "FH_Wood_Oak")
        b.add_box(u0 + 0.02, u0 + 0.07, v0 + 0.02, v1 - 0.02, z0 + 0.008, z0 + 0.714, "FH_Wood_Oak")
        b.add_box(u1 - 0.38, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.008, z0 + 0.714, "FH_Wood_Oak")
        b.add_box(uc - 0.22, uc + 0.16, vc - 0.14, vc + 0.12, z0 + 0.768, z0 + 0.788, "FH_Iron_Black")
        b.add_box(uc - 0.22, uc + 0.16, vc - 0.14, vc - 0.11, z0 + 0.794, z0 + 1.02, "FH_Screen_Dark")
        b.add_cyl(uc + 0.42, vc - 0.12, z0 + 0.768, z0 + 1.08, 0.07, 0.015, 10, "FH_Brass")
        b.add_cyl(uc + 0.42, vc - 0.12, z0 + 1.088, z0 + 1.22, 0.13, 0.07, 12, "FH_Light_Warm")
        add_dining_chair(b, uc - 0.12, vc + (0.58 if yaw_deg == 0 else -0.58), z0, 180.0 if yaw_deg == 0 else 0.0)
    else:
        u0, u1, v0, v1 = uc - 0.32, uc + 0.32, vc - 0.65, vc + 0.65
        b.add_box(u0, u1, v0, v1, z0 + 0.72, z0 + 0.76, "FH_Wood_Oak")
        b.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v0 + 0.07, z0 + 0.008, z0 + 0.714, "FH_Wood_Oak")
        b.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.38, v1 - 0.02, z0 + 0.008, z0 + 0.714, "FH_Wood_Oak")
        b.add_box(uc - 0.14, uc + 0.12, vc - 0.22, vc + 0.16, z0 + 0.768, z0 + 0.788, "FH_Iron_Black")
        b.add_box(uc - 0.14, uc - 0.11, vc - 0.22, vc + 0.16, z0 + 0.794, z0 + 1.02, "FH_Screen_Dark")
        add_dining_chair(b, uc + (0.58 if yaw_deg == 90 else -0.58), vc - 0.10, z0, -90.0 if yaw_deg == 90 else 90.0)


def add_community_bath(b: UVBuilder, gls: UVBuilder, coll, root, u0: float, u1: float, v0: float, v1: float,
                       z_fl: float, z_clg: float, tag: str):
    """Multi-fixture tiled community bathroom w/ 3 TRUE HOLLOW RECESSED PORCELAIN SINKS, 3 stalls & 3 glass showers!"""
    # Porcelain floor tile + low subway tile wainscot (strictly below z_fl + 1.15 -> NEVER blocks any window!)
    b.add_box(u0 + 0.03, u1 - 0.04, v0 + 0.03, v1 - 0.03, z_fl + 0.006, z_fl + 0.018, "FH_Bath_FloorTile")
    # 3-Basin Granite/Oak Vanity along South wall (v0+0.04..v0+0.64, u = u0+0.30..u0+3.30) w/ 3 TRUE 3D HOLLOW RECESSED SINKS!
    vu0, vu1 = u0 + 0.26, min(u1 - 0.26, u0 + 3.26)
    vw = vu1 - vu0
    b.add_box(vu0, vu1, v0 + 0.04, v0 + 0.62, z_fl + 0.024, z_fl + 0.80, "FH_Wood_Oak")
    # 4 recessed cabinet doors w/ dark bronze pulls on vanity front
    for ci in range(4):
        du0 = vu0 + 0.06 + ci * ((vw - 0.12) / 4.0)
        du1 = du0 + ((vw - 0.12) / 4.0) - 0.05
        b.add_box(du0, du1, v0 + 0.628, v0 + 0.644, z_fl + 0.10, z_fl + 0.74, "FH_Wood_Walnut")
        b.add_box(du0 + 0.04, du0 + 0.06, v0 + 0.650, v0 + 0.670, z_fl + 0.56, z_fl + 0.68, "FH_Chrome")
    # Punched granite countertop surrounding 3 true hollow recessed porcelain sink basins!
    bs_centers = [vu0 + vw * (k + 0.5) / 3.0 for k in range(3)]
    # Back apron & front apron of granite counter (z_fl+0.808..z_fl+0.86)
    b.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.03, v0 + 0.17, z_fl + 0.808, z_fl + 0.86, "FH_Granite_Dark")
    b.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.50, v0 + 0.65, z_fl + 0.808, z_fl + 0.86, "FH_Granite_Dark")
    # Spandrels between basins + hollow recessed porcelain bowl walls & bottom & chrome drain + gooseneck faucet!
    prev_u = vu0 - 0.02
    for bu in bs_centers:
        b.add_box(prev_u, bu - 0.22, v0 + 0.174, v0 + 0.496, z_fl + 0.808, z_fl + 0.86, "FH_Granite_Dark")
        # True 14cm deep hollow recessed porcelain basin!
        b.add_box(bu - 0.21, bu + 0.21, v0 + 0.18, v0 + 0.49, z_fl + 0.68, z_fl + 0.71, "FH_Porcelain")
        b.add_box(bu - 0.21, bu - 0.18, v0 + 0.18, v0 + 0.49, z_fl + 0.714, z_fl + 0.855, "FH_Porcelain")
        b.add_box(bu + 0.18, bu + 0.21, v0 + 0.18, v0 + 0.49, z_fl + 0.714, z_fl + 0.855, "FH_Porcelain")
        b.add_box(bu - 0.176, bu + 0.176, v0 + 0.18, v0 + 0.21, z_fl + 0.714, z_fl + 0.855, "FH_Porcelain")
        b.add_box(bu - 0.176, bu + 0.176, v0 + 0.46, v0 + 0.49, z_fl + 0.714, z_fl + 0.855, "FH_Porcelain")
        b.add_cyl(bu, v0 + 0.33, z_fl + 0.718, z_fl + 0.726, 0.028, 0.028, 10, "FH_Chrome")
        # Chrome gooseneck faucet
        b.add_cyl(bu, v0 + 0.11, z_fl + 0.866, z_fl + 1.06, 0.015, 0.015, 8, "FH_Chrome")
        b.add_box(bu - 0.014, bu + 0.014, v0 + 0.11, v0 + 0.26, z_fl + 1.04, z_fl + 1.068, "FH_Chrome")
        prev_u = bu + 0.22
    b.add_box(prev_u, vu1 + 0.02, v0 + 0.174, v0 + 0.496, z_fl + 0.808, z_fl + 0.86, "FH_Granite_Dark")
    # Large framed vanity mirror + warm vanity light bar
    b.add_box(vu0 + 0.04, vu1 - 0.04, v0 + 0.02, v0 + 0.05, z_fl + 1.12, z_fl + 2.02, "FH_Wood_Walnut")
    b.add_box(vu0 + 0.10, vu1 - 0.10, v0 + 0.056, v0 + 0.068, z_fl + 1.18, z_fl + 1.96, "FH_Mirror")
    b.add_box(vu0 + 0.16, vu1 - 0.16, v0 + 0.05, v0 + 0.12, z_fl + 2.06, z_fl + 2.14, "FH_Light_Warm")
    # 2 Privacy Toilet Stalls along West wall (u0+0.04..u0+1.45, v = v0+1.55..v1-0.20) w/ strictly bounded chrome headrail!
    sv0 = v0 + 1.50
    sv1 = min(v1 - 0.18, sv0 + 2.40)
    svm = 0.5 * (sv0 + sv1)
    for pv in (sv0, svm, sv1):
        b.add_box(u0 + 0.04, u0 + 1.42, pv - 0.02, pv + 0.02, z_fl + 0.30, z_fl + 1.96, "FH_Stall_Partition")
        b.add_box(u0 + 1.38, u0 + 1.46, pv - 0.03, pv + 0.03, z_fl + 0.024, z_fl + 2.04, "FH_Chrome")
    # Strictly bounded overhead stall headrail (zero cantilever!)
    b.add_box(u0 + 1.38, u0 + 1.46, sv0 - 0.03, sv1 + 0.03, z_fl + 2.048, z_fl + 2.09, "FH_Chrome")
    for tc in (0.5 * (sv0 + svm), 0.5 * (svm + sv1)):
        b.add_box(u0 + 0.08, u0 + 0.28, tc - 0.20, tc + 0.20, z_fl + 0.38, z_fl + 0.82, "FH_Porcelain")
        b.add_cyl(u0 + 0.44, tc, z_fl + 0.024, z_fl + 0.40, 0.13, 0.18, 12, "FH_Porcelain")
        b.add_box(u0 + 1.39, u0 + 1.43, tc - 0.34, tc + 0.34, z_fl + 0.32, z_fl + 1.94, "FH_Stall_Partition")
    # 2 Tiled Glass Walk-In Showers along North wall (v1-1.15..v1-0.04, u = u1-2.35..u1-0.15)
    sh_u0 = max(u0 + 1.85, u1 - 2.30)
    sh_u1 = u1 - 0.12
    sh_um = 0.5 * (sh_u0 + sh_u1)
    b.add_box(sh_u0, sh_u1, v1 - 0.06, v1 - 0.02, z_fl + 0.024, z_fl + 2.15, "FH_Tile_Subway")
    for su in (sh_u0, sh_um, sh_u1):
        b.add_box(su - 0.025, su + 0.025, v1 - 1.08, v1 - 0.068, z_fl + 0.024, z_fl + 2.15, "FH_Tile_Subway")
    for sc in (0.5 * (sh_u0 + sh_um), 0.5 * (sh_um + sh_u1)):
        b.add_cyl(sc, v1 - 0.55, z_fl + 0.024, z_fl + 0.032, 0.055, 0.055, 10, "FH_Chrome")
        b.add_cyl(sc, v1 - 0.14, z_fl + 1.95, z_fl + 2.02, 0.06, 0.02, 10, "FH_Chrome")
        gls.add_box(sc - 0.42, sc + 0.42, v1 - 1.10, v1 - 1.088, z_fl + 0.14, z_fl + 2.08, "FH_Glass_Clear")
    add_ceiling_troffer(b, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_clg, 0.72, 0.72)
    add_fixture_light(coll, root, f"L_Bath_{tag}", 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_clg - 0.12, 1.2, 1.2, 220.0)


def add_enclosed_switchback_stair(b: UVBuilder, coll, root, u0: float, u1: float, v0: float, v1: float,
                                  z_levels: list[float], z_top_clg: float, door_side: str, tag: str):
    """Full-height fire-rated switchback stairwell connecting B1->F1->F2->F3->F4 w/ sloped steel stringers & smooth soffits!"""
    # Continuous fire-rated plaster enclosure walls (full shaft height B1..z_top_clg)
    wt = 0.16
    z_bot = z_levels[0] + 0.008
    z_top = z_top_clg - 0.008
    # Door openings on each level along door_side ("S" = v0 wall, "E" = u1 wall)
    d_ops = []
    for zl in z_levels:
        dh = min(zl + 2.24, z_top - 0.16)
        if door_side == "S":
            d_ops.append((u0 + 0.35, u0 + 1.45, zl + 0.008, dh))
        else:
            d_ops.append((v0 + 0.35, v0 + 1.45, zl + 0.008, dh))
    b.add_wall_u_punched(u0, u1, v0, v0 + wt, z_bot, z_top, d_ops if door_side == "S" else [], "FH_Wall_Cream")
    b.add_wall_u_punched(u0, u1, v1 - wt, v1, z_bot, z_top, [], "FH_Wall_Cream")
    b.add_wall_v_punched(u0, u0 + wt, v0 + wt + 0.004, v1 - wt - 0.004, z_bot, z_top, [], "FH_Wall_Cream")
    b.add_wall_v_punched(u1 - wt, u1, v0 + wt + 0.004, v1 - wt - 0.004, z_bot, z_top,
                         d_ops if door_side == "E" else [], "FH_Wall_Cream")
    for zl in z_levels:
        dh = min(zl + 2.24, z_top - 0.16)
        if door_side == "S":
            add_cased_door(b, u0 + 0.35, u0 + 1.45, v0, v0 + wt, zl + 0.008, dh, axis="U", ajar_deg=35.0)
        else:
            add_cased_door(b, v0 + 0.35, v0 + 1.45, u1 - wt, u1, zl + 0.008, dh, axis="V", ajar_deg=35.0)

    # Inside shaft bounds: iu0..iu1 (width ~2.53m), iv0..iv1 (length ~3.68m)
    iu0, iu1 = u0 + wt + 0.01, u1 - wt - 0.01
    iv0, iv1 = v0 + wt + 0.01, v1 - wt - 0.01
    ium = 0.5 * (iu0 + iu1)
    # Flights run along V: Lower flight +V on West half (iu0..ium-0.12), Mid-landing at North (iv1-1.05..iv1),
    # Upper return flight -V on East half (ium+0.12..iu1), Main landing at South (iv0..iv0+1.05)!
    vf0, vf1 = iv0 + 1.05, iv1 - 1.05
    f_v0, f_v1 = vf0 + 0.014, vf1 - 0.014  # 14mm clear of landing slab edges -> ZERO stair SAT!
    n_fl = 7
    dv_st = (f_v1 - f_v0) / n_fl
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        dz_st = (zm - za) / n_fl
        if li > 0:
            b.add_box(iu0, iu1, iv0, vf0, za - 0.16, za - 0.036, "FH_Concrete")
            b.add_box(iu0, iu1, iv0, vf0, za - 0.028, za, "FH_Wood_Oak")
        b.add_box(iu0, iu1, vf1, iv1, zm - 0.16, zm - 0.036, "FH_Concrete")
        b.add_box(iu0, iu1, vf1, iv1, zm - 0.028, zm, "FH_Wood_Oak")
        # Flight 1 (+V): West half iu0+0.02..ium-0.12
        for k in range(n_fl):
            sv0 = f_v0 + k * dv_st
            sv1 = sv0 + dv_st - 0.006
            sz1 = za + (k + 1) * dz_st
            b.add_box(iu0 + 0.02, ium - 0.12, sv0, sv1, max(za + 0.012, sz1 - dz_st - 0.010), sz1 - 0.038, "FH_Concrete")
            b.add_box(iu0 + 0.02, ium - 0.12, sv0, sv1, sz1 - 0.030, sz1, "FH_Wood_Oak")
        # Smooth continuous sloped white plaster soffit (strictly 12mm offset from concrete steps & steel stringers -> 0 SAT!)
        b.add_sloped_prism_v(f_v0 + 0.012, za - 0.04, za + 0.04, f_v1 - 0.012, zm - 0.34, zm - 0.14, iu0 + 0.008, ium - 0.132, "FH_Ceiling_White")
        # Flight 2 (-V): East half ium+0.12..iu1-0.02
        for k in range(n_fl):
            sv1 = f_v1 - k * dv_st
            sv0 = sv1 - dv_st + 0.006
            sz1 = zm + (k + 1) * dz_st
            b.add_box(ium + 0.12, iu1 - 0.02, sv0, sv1, max(zm + 0.012, sz1 - dz_st - 0.010), sz1 - 0.038, "FH_Concrete")
            b.add_box(ium + 0.12, iu1 - 0.02, sv0, sv1, sz1 - 0.030, sz1, "FH_Wood_Oak")
        b.add_sloped_prism_v(f_v1 - 0.012, zm - 0.32, zm - 0.10, f_v0 + 0.012, zb - 0.38, zb - 0.14, ium + 0.132, iu1 - 0.008, "FH_Ceiling_White")
        # Grounded black-steel newel posts + sloped closed stringers + top handrails + dense balusters!
        for ru, z_s, z_e in ((ium - 0.07, za, zm), (ium + 0.07, zb, zm)):
            b.add_box(ru - 0.024, ru + 0.024, vf0 - 0.056, vf0 - 0.010, z_s + 0.008, z_s + 0.98, "FH_Iron_Black")
            b.add_box(ru - 0.024, ru + 0.024, vf1 + 0.010, vf1 + 0.056, z_e + 0.008, z_e + 0.98, "FH_Iron_Black")
            b.add_sloped_prism_v(f_v0, z_s + 0.01, z_s + 0.12, f_v1, z_e - 0.10, z_e + 0.05, ru - 0.035, ru + 0.035, "FH_Iron_Black")
            b.add_sloped_prism_v(f_v0, z_s + 0.90, z_s + 0.96, f_v1, z_e + 0.90, z_e + 0.96, ru - 0.024, ru + 0.024, "FH_Iron_Black")
            for k in range(1, 14):
                f = k / 14.0
                bv = f_v0 + f * (f_v1 - f_v0)
                bz = z_s + f * (z_e - z_s)
                z_st = (z_s + 0.12) + f * ((z_e + 0.05) - (z_s + 0.12))
                b.add_cyl(ru, bv, z_st - 0.02, bz + 0.894, 0.010, 0.010, 6, "FH_Iron_Black")
        add_fixture_light(coll, root, f"L_Stair_{tag}_{li}", ium, 0.5 * (iv0 + iv1), zb - 0.20, 0.8, 1.2, 120.0)
    # Top F4 landing + safety drop-off guardrail + solid airtight shaft ceiling!
    z4 = z_levels[-1]
    b.add_box(iu0, iu1, iv0, vf0, z4 - 0.16, z4 - 0.036, "FH_Concrete")
    b.add_box(iu0, iu1, iv0, vf0, z4 - 0.028, z4, "FH_Wood_Oak")
    b.add_box(iu0 + 0.04, ium - 0.04, vf0 - 0.03, vf0 + 0.03, z4 + 0.92, z4 + 0.98, "FH_Iron_Black")
    for k in range(1, 10):
        bu = iu0 + 0.08 + k * ((ium - iu0 - 0.16) / 10.0)
        b.add_cyl(bu, vf0, z4 + 0.012, z4 + 0.916, 0.010, 0.010, 6, "FH_Iron_Black")
    b.add_box(iu0 - 0.04, iu1 + 0.04, iv0 - 0.04, iv1 + 0.04, z_top_clg - 0.08, z_top_clg, "FH_Ceiling_White")
    add_ceiling_troffer(b, ium, 0.5 * (iv0 + iv1), z_top_clg - 0.08, 0.65, 0.65)
    add_fixture_light(coll, root, f"L_Stair_{tag}_Top", ium, 0.5 * (iv0 + iv1), z_top_clg - 0.24, 0.9, 1.2, 160.0)


# ---------------------------------------------------------------------------
# Complete 5-Level Walkable Fraternity Interior (B1, F1, F2, F3, F4)
# ---------------------------------------------------------------------------
def build_interior(b: UVBuilder, gls: UVBuilder, grx: UVBuilder, coll, root):
    in_w = U_W + T_EXT + 0.008        # -13.512
    in_s = V_S_SW + T_EXT + 0.008     # -17.492
    in_e = U_E_REC - T_EXT - 0.008    # +11.082
    in_n = V_N - T_EXT - 0.008        # +15.552
    in_iw = U_IN_E + T_EXT + 0.008    # -0.792
    in_is = V_IN_S - T_EXT - 0.008    # -5.608

    # Enclosed stairwell & elevator shaft footprints (consistent vertically B1..F4!)
    # West Stairwell: u = -13.45..-10.60, v = -10.20..-6.00 (South door into SW corridor)
    # North Stairwell: u = -0.75..+2.10, v = +11.50..+15.48 (East door into North hall)
    # Elevator Core: u = +4.10..+6.10, v = -5.60..-3.60 (opens South into Parlor & corridors, matching int_f1_parlor_lounge_kjg.jpg!)
    stW = (-13.45, -10.60, -10.20, -6.00)
    stN = (-0.75, 2.10, 11.50, 15.48)
    elev = (4.10, 6.10, -5.60, -3.60)

    def add_level_slabs(z_clg_below: float | None, z_fl: float, mat_s: str, mat_e: str,
                        punch_stairs: bool = True):
        """Non-overlapping L-shaped floor slabs strictly inside exterior wall inner faces -> ZERO wall-slab SAT!"""
        in_sp = V_S_PORCH + T_EXT + 0.012  # -16.928 (inside SE porch brick wall!)
        in_ep = U_E_PORCH - T_EXT - 0.012  # +10.828 (inside East porch brick wall!)
        rects = [
            # 1a) SW & South-Center strip (u = in_w .. U_SC_E-T_EXT-0.01, v = in_s .. -10.21)
            (in_w, U_SC_E - T_EXT - 0.012, in_s, -10.21, mat_s),
            # 1b) SE Porch-backed South strip (u = U_SC_E-T_EXT .. +7.18, v = in_sp .. -10.21)
            (U_SC_E - T_EXT, 7.18, in_sp, -10.21, mat_s),
            (7.19, in_ep, -13.20, -10.21, mat_s),
            # 2) Middle strip East of stW (u = -10.59 .. +4.09, v = -10.20 .. in_is)
            (-10.59, 4.09, -10.20, in_is, mat_s),
            # 3) East of elevator (u = +6.11 .. in_ep, v = -10.20 .. in_is)
            (6.11, in_ep, -10.20, in_is, mat_s),
            # 4) Strip South of elevator (u = +4.10 .. +6.10, v = -10.20 .. -5.61)
            (4.10, 6.10, -10.20, -5.61, mat_s),
            # 5) Projecting South-Center bay fill
            (U_SW_J + T_EXT + 0.012, U_SC_E - T_EXT - 0.012, V_S_GC + T_EXT + 0.012, in_s - 0.012, mat_s),
            # 6a) Flanking strips beside elevator shaft (v = in_is+0.012..-3.59) -> ZERO elevator-slab SAT!
            (in_iw, elev[0] - 0.012, in_is + 0.012, -3.59, mat_e),
            (elev[1] + 0.012, in_e, in_is + 0.012, -3.59, mat_e),
            # 6b) East Wing main deck North of elevator (u = in_iw..in_e, v = -3.58..+11.49)
            (in_iw, in_e, -3.58, 11.49, mat_e),
            # 7) North end East of stN (u = +2.11..in_e, v = +11.50..in_n)
            (2.11, in_e, 11.50, in_n, mat_e),
            # 8) Projecting East Cross-Gable pockets
            (in_e + 0.012, U_E_OUT - T_EXT - 0.012, V_E_G1S + T_EXT + 0.012, V_E_G1N - T_EXT - 0.012, mat_e),
            (in_e + 0.012, U_E_OUT - T_EXT - 0.012, V_E_G2N + T_EXT + 0.012, in_n, mat_e),
        ]
        if not punch_stairs:
            rects.append((stW[0], stW[1], stW[2], stW[3], mat_s))
            rects.append((stN[0], stN[1], stN[2], stN[3], mat_e))
        for u0, u1, v0, v1, fm in rects:
            if z_clg_below is not None:
                b.add_box(u0, u1, v0, v1, z_clg_below, z_clg_below + 0.052, "FH_Ceiling_ACT")
                b.add_box(u0, u1, v0, v1, z_clg_below + 0.068, z_fl, fm)
            else:
                b.add_box(u0, u1, v0, v1, z_fl - 0.14, z_fl, fm)
        tri_se = [(7.19, in_sp + 0.08), (in_ep - 0.08, -13.21), (7.19, -13.21)]
        if z_clg_below is not None:
            b.add_prism(tri_se, z_clg_below, z_clg_below + 0.052, "FH_Ceiling_ACT")
            b.add_prism(tri_se, z_clg_below + 0.068, z_fl, mat_s)
        else:
            b.add_prism(tri_se, z_fl - 0.14, z_fl, mat_s)

    # 1. FLOOR SLABS & CEILINGS FOR ALL 5 LEVELS + AIRTIGHT 4F ATTIC COLLAR CEILING!
    add_level_slabs(None, Z_BSMT, "FH_Carpet_Corridor", "FH_Concrete", punch_stairs=False)
    add_level_slabs(Z_BSMT_CLG, Z_F1, "FH_Floor_WalnutPlank", "FH_Floor_DiningTile", punch_stairs=True)
    add_level_slabs(Z_C1, Z_F2, "FH_Carpet_Corridor", "FH_Carpet_Corridor", punch_stairs=True)
    add_level_slabs(Z_C2, Z_F3, "FH_Carpet_Corridor", "FH_Carpet_Corridor", punch_stairs=True)
    add_level_slabs(Z_C3, Z_F4, "FH_Carpet_Suite", "FH_Carpet_Suite", punch_stairs=True)
    # 4F Airtight Flat Interior Ceiling strictly below Z_EAVE (12.14..12.22 < 12.28 -> ZERO roof bleed!)
    in_sp4 = V_S_PORCH + T_EXT + 0.012
    in_ep4 = U_E_PORCH - T_EXT - 0.012
    b.add_box(in_w, U_SC_E - T_EXT - 0.012, in_s, in_is, Z_C4, Z_C4 + 0.06, "FH_Ceiling_White")
    b.add_box(U_SC_E - T_EXT, 7.18, in_sp4, in_is, Z_C4, Z_C4 + 0.06, "FH_Ceiling_White")
    b.add_box(7.19, in_ep4, -13.20, in_is, Z_C4, Z_C4 + 0.06, "FH_Ceiling_White")
    b.add_prism([(7.19, in_sp4 + 0.08), (in_ep4 - 0.08, -13.21), (7.19, -13.21)], Z_C4, Z_C4 + 0.06, "FH_Ceiling_White")
    b.add_box(in_iw, in_e, in_is + 0.012, in_n, Z_C4, Z_C4 + 0.06, "FH_Ceiling_White")

    # 2. STAINLESS ELEVATOR SHAFT (B1..F4, stops 12mm below Z_C4 -> 0 SAT!)
    e_ops = [(elev[0] + 0.45, elev[1] - 0.45, zl + 0.008, min(zl + 2.20, Z_C4 - 0.06)) for zl in (Z_BSMT, Z_F1, Z_F2, Z_F3, Z_F4)]
    b.add_wall_u_punched(elev[0], elev[1], elev[2], elev[2] + 0.16, Z_BSMT + 0.008, Z_C4 - 0.012, e_ops, "FH_Wall_WarmWhite")
    b.add_wall_u_punched(elev[0], elev[1], elev[3] - 0.16, elev[3], Z_BSMT + 0.008, Z_C4 - 0.012, [], "FH_Wall_WarmWhite")
    b.add_wall_v_punched(elev[0], elev[0] + 0.16, elev[2] + 0.168, elev[3] - 0.168, Z_BSMT + 0.008, Z_C4 - 0.012, [], "FH_Wall_WarmWhite")
    b.add_wall_v_punched(elev[1] - 0.16, elev[1], elev[2] + 0.168, elev[3] - 0.168, Z_BSMT + 0.008, Z_C4 - 0.012, [], "FH_Wall_WarmWhite")
    for zl in (Z_BSMT, Z_F1, Z_F2, Z_F3, Z_F4):
        ehi = min(zl + 2.185, Z_C4 - 0.075)
        b.add_box(elev[0] + 0.46, elev[1] - 0.46, elev[2] + 0.06, elev[2] + 0.12, zl + 0.020, ehi, "FH_Steel_Brushed")
        b.add_box(0.5 * (elev[0] + elev[1]) - 0.01, 0.5 * (elev[0] + elev[1]) + 0.01, elev[2] + 0.045, elev[2] + 0.056, zl + 0.024, ehi - 0.01, "FH_Iron_Black")

    # 3. TWO CODE-COMPLIANT ENCLOSED SWITCHBACK STAIRWELLS (B1 <-> F1 <-> F2 <-> F3 <-> F4!)
    add_enclosed_switchback_stair(b, coll, root, *stW, [Z_BSMT, Z_F1, Z_F2, Z_F3, Z_F4], Z_C4, "S", "West")
    add_enclosed_switchback_stair(b, coll, root, *stN, [Z_BSMT, Z_F1, Z_F2, Z_F3, Z_F4], Z_C4, "E", "North")

    # =========================================================================
    # LEVEL B1 (BASEMENT): CHAPTER RITUAL HALL, BILLIARDS REC LOUNGE & LAUNDRY!
    # =========================================================================
    # Partition dividing B1 Chapter Ritual Hall (u < 0.0) from SE Billiards Lounge (u > 0.0) & North Laundry (v > -5.5)
    b.add_wall_v_punched(-0.16, 0.00, in_s, in_is, Z_BSMT + 0.008, Z_BSMT_CLG - 0.008, [(-13.4, -11.6, Z_BSMT + 0.008, Z_BSMT + 2.30)], "FH_Wall_WarmWhite")
    add_cased_door(b, -13.4, -11.6, -0.16, 0.00, Z_BSMT + 0.008, Z_BSMT + 2.30, axis="V", ajar_deg=35.0)
    b.add_wall_u_punched(in_iw, in_e, -3.40, -3.24, Z_BSMT + 0.008, Z_BSMT_CLG - 0.008, [(1.2, 2.8, Z_BSMT + 0.008, Z_BSMT + 2.30)], "FH_Wall_WarmWhite")
    add_cased_door(b, 1.2, 2.8, -3.40, -3.24, Z_BSMT + 0.008, Z_BSMT + 2.30, axis="U", ajar_deg=35.0)
    # B1 Chapter Ritual Hall (u = -13.4..-0.2, v = -17.4..-10.4): Forest-green carpet, walnut podium, banner & 4 rows of chairs!
    b.add_box(-12.6, -1.0, -16.8, -10.8, Z_BSMT + 0.006, Z_BSMT + 0.018, "FH_Carpet_Green")
    b.add_box(-12.2, -10.8, -15.4, -12.4, Z_BSMT + 0.026, Z_BSMT + 0.24, "FH_Wood_Walnut")  # dais
    b.add_box(-11.7, -11.1, -14.2, -13.6, Z_BSMT + 0.248, Z_BSMT + 1.38, "FH_Wood_Oak")    # oak lectern
    add_framed_art(grx, in_w + 0.02, in_w + 0.08, -15.6, -12.2, Z_BSMT + 1.05, Z_BSMT + 2.45, "E", "FH_Tex_Banner")
    for cu in (-9.2, -7.8, -6.4, -5.0, -3.6):
        for cv in (-15.8, -14.6, -13.4, -12.2):
            add_dining_chair(b, cu, cv, Z_BSMT + 0.020, 90.0)
    for lu in (-9.8, -4.6):
        add_ceiling_troffer(b, lu, -13.8, Z_BSMT_CLG, 0.85, 0.85)
        add_fixture_light(coll, root, f"L_B1_Chap_{int(abs(lu))}", lu, -13.8, Z_BSMT_CLG - 0.14, 1.6, 1.6, 260.0)
    # B1 SE Billiards & Rec Lounge (u = 0.2..10.2, v = -16.8..-6.2): Pool table w/ balls, cues & 3-shade pendant, cognac leather sofas & TV!
    b.add_box(2.4, 5.2, -13.6, -12.1, Z_BSMT + 0.72, Z_BSMT + 0.84, "FH_Wood_Walnut")
    b.add_box(2.55, 5.05, -13.45, -12.25, Z_BSMT + 0.846, Z_BSMT + 0.87, "FH_Felt_Pool")
    # Pool balls & oak cue sticks resting on felt + overhead brass 3-shade billiard light!
    for b_idx, (bu, bv, bm) in enumerate([(3.1, -12.85, "FH_Porcelain"), (4.35, -12.85, "FH_Rim_Orange"),
                                          (4.50, -12.95, "FH_Bed_Navy"), (4.50, -12.75, "FH_Bed_Gold"),
                                          (4.65, -12.85, "FH_Iron_Black")]):
        b.add_ellipsoid(bu, bv, Z_BSMT + 0.905, 0.032, 0.032, 0.032, bm, 8, 6)
    for pu in (3.1, 3.8, 4.5):
        b.add_cyl(pu, -12.85, Z_BSMT_CLG - 0.72, Z_BSMT_CLG - 0.012, 0.012, 0.012, 8, "FH_Brass")
        b.add_cyl(pu, -12.85, Z_BSMT_CLG - 0.92, Z_BSMT_CLG - 0.72, 0.22, 0.08, 14, "FH_Bed_Green")
        b.add_ellipsoid(pu, -12.85, Z_BSMT_CLG - 0.90, 0.08, 0.08, 0.05, "FH_Light_Warm", 10, 6)
    for lu in (2.55, 4.95):
        for lv in (-13.45, -12.25):
            b.add_box(lu, lu + 0.12, lv, lv + 0.12, Z_BSMT + 0.008, Z_BSMT + 0.714, "FH_Wood_Walnut")
    add_sofa(b, 7.6, -11.8, Z_BSMT, 2.30, "W", "FH_Leather_Cognac")
    add_sofa(b, 5.2, -8.2, Z_BSMT, 2.30, "S", "FH_Leather_Cognac")
    b.add_box(0.04, 0.12, -10.4, -8.4, Z_BSMT + 1.15, Z_BSMT + 2.25, "FH_Screen_Dark")
    # Wall cue rack w/ 4 maple cues on West wall of Billiards room
    b.add_box(0.04, 0.10, -15.6, -14.6, Z_BSMT + 0.85, Z_BSMT + 0.92, "FH_Wood_Walnut")
    b.add_box(0.04, 0.10, -15.6, -14.6, Z_BSMT + 2.05, Z_BSMT + 2.12, "FH_Wood_Walnut")
    for cv in (-15.45, -15.20, -14.95, -14.70):
        b.add_cyl(0.08, cv, Z_BSMT + 0.928, Z_BSMT + 2.28, 0.010, 0.015, 8, "FH_Wood_Oak")
    for lu, lv in ((3.8, -12.8), (7.2, -10.5)):
        add_ceiling_troffer(b, lu, lv, Z_BSMT_CLG, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_B1_Rec_{int(lu)}", lu, lv, Z_BSMT_CLG - 0.14, 1.5, 1.5, 240.0)
    # B1 Commercial Laundry Room (East Wing v = -4.5..10.5): 6 front-loading washers/dryers + oak folding tables!
    for k in range(6):
        lv = -2.2 + k * 1.15
        b.add_box(in_e - 0.85, in_e - 0.06, lv, lv + 0.82, Z_BSMT + 0.008, Z_BSMT + 1.02, "FH_Steel_Brushed")
        b.add_cyl(in_e - 0.87, lv + 0.41, Z_BSMT + 0.36, Z_BSMT + 0.76, 0.22, 0.22, 14, "FH_Iron_Black")
    b.add_box(4.2, 6.2, 0.0, 4.5, Z_BSMT + 0.82, Z_BSMT + 0.88, "FH_Wood_Oak")
    for lu in (4.3, 6.0):
        for lv in (0.15, 4.30):
            b.add_box(lu, lu + 0.08, lv, lv + 0.08, Z_BSMT + 0.008, Z_BSMT + 0.814, "FH_Wood_Oak")
    add_ceiling_troffer(b, 5.5, 2.5, Z_BSMT_CLG, 0.90, 0.90)
    add_fixture_light(coll, root, "L_B1_Laundry", 5.5, 2.5, Z_BSMT_CLG - 0.14, 1.8, 2.2, 280.0)

    # =========================================================================
    # LEVEL F1: GRAND PARLOR/TROPHY COMMONS, GRAND DINING HALL, COMMERCIAL KITCHEN & SW LIBRARY!
    # =========================================================================
    # 1F Coffered White Drywall Beams (U-beams & V-beams stepped 10mm vertically -> ZERO crossing Z-fighting!)
    for bu in (0.0, 3.8, 7.6):
        b.add_box(bu - 0.18, bu + 0.18, -16.8, -5.8, Z_C1 - 0.22, Z_C1 - 0.012, "FH_Ceiling_White")
    for bv in (-14.2, -10.4, -6.6):
        b.add_box(-0.6, 10.6, bv - 0.18, bv + 0.18, Z_C1 - 0.208, Z_C1 - 0.024, "FH_Ceiling_White")
    for bv in (-2.0, 1.6, 5.2, 8.6):
        b.add_box(in_iw + 0.06, in_e - 0.06, bv - 0.20, bv + 0.20, Z_C1 - 0.22, Z_C1 - 0.012, "FH_Ceiling_White")
    for bu in (2.8, 7.6):
        b.add_box(bu - 0.20, bu + 0.20, -4.4, 9.2, Z_C1 - 0.208, Z_C1 - 0.024, "FH_Ceiling_White")

    # 1F SE GRAND PARLOR & TROPHY COMMONS (u = -0.5..+10.8, v = -17.0..-5.8, PHOTO-MATCHED TO int_f1_parlor_lounge_kjg.jpg!)
    # Separating wall between SW Study Library (u < -3.6) and Grand Parlor (u > -3.6) w/ wide dark-walnut doorway cleanly between trophy cases!
    b.add_wall_v_punched(-3.76, -3.58, in_s, in_is, Z_F1 + 0.008, Z_C1 - 0.008, [
        (-9.4, -7.4, Z_F1 + 0.008, Z_F1 + 2.45)
    ], "FH_Wall_WarmWhite")
    add_cased_door(b, -9.4, -7.4, -3.76, -3.58, Z_F1 + 0.008, Z_F1 + 2.45, axis="V", ajar_deg=45.0, mat_leaf="FH_Wood_Walnut")
    # Twin OPEN-FRONTED Built-In Illuminated Walnut Glass Trophy Cases stocked w/ gleaming gold & silver Purdue trophies!
    for tv in (-15.5, -12.3):
        # Back panel, top, bottom, left/right stiles (OPEN FRONT -> trophies 100% visible through clear glass, 0 SAT!)
        b.add_box(-3.55, -3.50, tv - 1.17, tv + 1.17, Z_F1 + 0.168, Z_F1 + 2.532, "FH_Wall_Cream")
        b.add_box(-3.56, -3.12, tv - 1.26, tv + 1.26, Z_F1 + 0.08, Z_F1 + 0.152, "FH_Wood_Walnut")
        b.add_box(-3.56, -3.12, tv - 1.26, tv + 1.26, Z_F1 + 2.548, Z_F1 + 2.64, "FH_Wood_Walnut")
        b.add_box(-3.56, -3.12, tv - 1.26, tv - 1.18, Z_F1 + 0.160, Z_F1 + 2.540, "FH_Wood_Walnut")
        b.add_box(-3.56, -3.12, tv + 1.18, tv + 1.26, Z_F1 + 0.160, Z_F1 + 2.540, "FH_Wood_Walnut")
        # Warm hidden LED top accent strip lighting trophies inside cabinet!
        b.add_box(-3.46, -3.22, tv - 1.14, tv + 1.14, Z_F1 + 2.50, Z_F1 + 2.536, "FH_Light_Warm")
        for sz in (0.78, 1.36, 1.92):
            b.add_box(-3.49, -3.16, tv - 1.16, tv + 1.16, Z_F1 + sz, Z_F1 + sz + 0.028, "FH_Wood_Walnut")
            for k in range(5):
                tu = tv - 0.88 + k * 0.44
                tm = "FH_Brass" if (k + int(sz * 10)) % 2 == 0 else "FH_Chrome"
                b.add_cyl(-3.32, tu, Z_F1 + sz + 0.036, Z_F1 + sz + 0.10, 0.07, 0.05, 10, "FH_Wood_Walnut")
                b.add_cyl(-3.32, tu, Z_F1 + sz + 0.106, Z_F1 + sz + 0.36, 0.035, 0.105, 12, tm)
        gls.add_box(-3.13, -3.118, tv - 1.17, tv + 1.17, Z_F1 + 0.165, Z_F1 + 2.535, "FH_Glass_Clear")
    # Solid plastered TV alcove backing wall next to Stainless Elevator Door + Recessed TV over Paneled Walnut Credenza!
    b.add_wall_u_punched(0.85, 4.08, -5.60, -5.44, Z_F1 + 0.008, Z_C1 - 0.008, [], "FH_Wall_WarmWhite")
    b.add_box(1.10, 3.80, -6.12, -5.64, Z_F1 + 0.008, Z_F1 + 0.92, "FH_Wood_Walnut")
    for ci in range(4):
        cu0 = 1.18 + ci * 0.64
        b.add_box(cu0, cu0 + 0.56, -6.142, -6.128, Z_F1 + 0.10, Z_F1 + 0.84, "FH_Wood_Mahogany")
        b.add_box(cu0 + 0.25, cu0 + 0.31, -6.158, -6.148, Z_F1 + 0.62, Z_F1 + 0.74, "FH_Brass")
    b.add_box(1.30, 3.60, -5.76, -5.64, Z_F1 + 1.18, Z_F1 + 2.28, "FH_Screen_Dark")
    # Glowing Red EXIT Sign above NW courtyard white French patio doors!
    grx.add_quad([(-3.55, -5.63, 2.95), (-3.05, -5.63, 2.95), (-3.05, -5.63, 3.18), (-3.55, -5.63, 3.18)],
                 "FH_Tex_Exit", [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Iconic 2-Tier Circular Black-Iron Candle-Ring Chandelier + Plush Sofas, Industrial Console Table & Framed Art!
    add_2tier_ring_chandelier(b, 4.60, -11.40, Z_C1)
    add_2tier_ring_chandelier(b, 8.20, -9.20, Z_C1)
    b.add_box(0.80, 6.20, -14.80, -9.80, Z_F1 + 0.006, Z_F1 + 0.018, "FH_Rug_Oriental")
    add_sofa(b, 2.20, -13.60, Z_F1 + 0.022, 2.35, "N", "FH_Fabric_Brown")
    add_sofa(b, 2.20, -10.80, Z_F1 + 0.022, 2.35, "S", "FH_Fabric_Taupe")
    add_sofa(b, 5.20, -12.20, Z_F1 + 0.022, 2.15, "W", "FH_Fabric_Taupe")
    # Glass-top wood-and-steel console table behind sofa + brass table lamps
    b.add_box(1.15, 3.25, -10.22, -9.68, Z_F1 + 0.74, Z_F1 + 0.77, "FH_Glass_Clear")
    for lu in (1.30, 3.10):
        b.add_box(lu - 0.05, lu + 0.05, -10.16, -9.74, Z_F1 + 0.024, Z_F1 + 0.734, "FH_Bronze_Dark")
    b.add_cyl(1.45, -9.95, Z_F1 + 0.776, Z_F1 + 1.18, 0.08, 0.03, 12, "FH_Brass")
    b.add_cyl(1.45, -9.95, Z_F1 + 1.186, Z_F1 + 1.38, 0.19, 0.14, 14, "FH_Light_Warm")
    # Framed FarmHouse Brother Composite & Indiana Countryside Art in Parlor!
    add_framed_art(grx, 6.40, 8.60, -5.74, -5.66, Z_F1 + 1.25, Z_F1 + 2.55, "S", "FH_Tex_Composite")
    add_framed_art(grx, -3.56, -3.48, -7.00, -5.90, Z_F1 + 1.35, Z_F1 + 2.30, "E", "FH_Tex_Art")
    # Continuous dark-walnut baseboards in 1F Parlor (split cleanly around TV credenza u=1.10..3.80!)
    b.add_box(-3.55, 1.06, -5.65, -5.61, Z_F1 + 0.008, Z_F1 + 0.14, "FH_Wood_Walnut")
    b.add_box(3.84, 10.60, -5.65, -5.61, Z_F1 + 0.008, Z_F1 + 0.14, "FH_Wood_Walnut")
    for lu, lv, en in ((2.6, -12.2, 340.0), (6.4, -12.2, 320.0), (8.4, -9.2, 300.0), (0.8, -8.2, 260.0)):
        add_fixture_light(coll, root, f"L_F1_Parlor_{int(lu+10)}_{int(abs(lv))}", lu, lv, Z_C1 - 0.30, 1.8, 1.8, en)

    # 1F GRAND DINING HALL (u = -0.78..+11.08, v = -4.80..+9.50, PHOTO-MATCHED TO int_f1_dining_hall_kjg.jpg!)
    # Back wall separating Dining Hall (v < 9.45) from Commercial Kitchen (v > 9.45) w/ CENTER WALNUT PASS-THROUGH WINDOW,
    # LEFT RECESSED BEVERAGE/CEREAL ALCOVE & RIGHT DISH-RETURN WINDOW!
    b.add_wall_u_punched(in_iw, in_e, 9.40, 9.58, Z_F1 + 0.008, Z_C1 - 0.008, [
        (0.20, 2.70, Z_F1 + 0.008, Z_F1 + 2.45),   # Left beverage/cereal/ice dispenser alcove!
        (3.50, 7.60, Z_F1 + 0.98, Z_F1 + 2.42),    # Wide centered walnut-trimmed kitchen serving pass-through!
        (8.45, 9.95, Z_F1 + 0.98, Z_F1 + 2.42),    # Right dish-return window!
    ], "FH_Wall_WarmWhite")
    # Dark-walnut framing around kitchen serving pass-through & dish-return windows (12mm clear of wall opening edges -> 0 SAT!)
    for wa, wb in ((3.50, 7.60), (8.45, 9.95)):
        b.add_box(wa - 0.09, wb + 0.09, 9.32, 9.64, Z_F1 + 0.88, Z_F1 + 0.966, "FH_Wood_Walnut")
        b.add_box(wa - 0.09, wb + 0.09, 9.35, 9.62, Z_F1 + 2.434, Z_F1 + 2.52, "FH_Wood_Walnut")
        b.add_box(wa - 0.09, wa - 0.012, 9.35, 9.62, Z_F1 + 0.992, Z_F1 + 2.408, "FH_Wood_Walnut")
        b.add_box(wb + 0.012, wb + 0.09, 9.35, 9.62, Z_F1 + 0.992, Z_F1 + 2.408, "FH_Wood_Walnut")
    # Left Beverage, Cereal & Ice Dispenser Station inside Dining Alcove (u = 0.25..2.65, v = 9.45..10.20)
    b.add_box(0.28, 2.62, 9.45, 10.15, Z_F1 + 0.008, Z_F1 + 0.94, "FH_Steel_Brushed")
    b.add_box(0.45, 1.05, 9.55, 10.05, Z_F1 + 0.948, Z_F1 + 1.65, "FH_Chrome")         # cereal dispensers
    b.add_box(1.15, 1.85, 9.52, 10.10, Z_F1 + 0.948, Z_F1 + 1.88, "FH_Steel_Brushed")  # stainless ice machine
    b.add_box(1.95, 2.55, 9.55, 10.05, Z_F1 + 0.948, Z_F1 + 1.72, "FH_Iron_Black")     # soda fountain
    # 4 ICONIC SUSPENDED CIRCULAR DARK-BRONZE DRUM BOWL CHANDELIERS down the center spine of Dining Hall!
    for dv in (-2.4, 0.4, 3.2, 6.0):
        add_drum_bowl_chandelier(b, 5.20, dv, Z_C1)
        add_fixture_light(coll, root, f"L_F1_Din_{int(dv+10)}", 5.20, dv, Z_C1 - 0.88, 1.6, 1.6, 300.0)
    # 9 Rich Dark-Walnut 6-Seat Dining Tables (54 dining seats!) matching int_f1_dining_hall_kjg.jpg!
    for du in (1.70, 5.20, 8.70):
        for dv in (-1.2, 2.6, 6.2):
            add_dining_table_6(b, du, dv, Z_F1)
    # Warm walnut dining crown rail & baseboards
    b.add_box(in_iw + 0.02, in_e - 0.02, 9.36, 9.39, Z_C1 - 0.14, Z_C1 - 0.02, "FH_Wood_Walnut")

    # 1F COMMERCIAL FRATERNITY KITCHEN (articulated NSF stainless island, 6-burner range w/ knobs & hood, recessed double sink & reach-in cooler!)
    b.add_box(2.68, in_e - 0.02, 9.60, in_n - 0.02, Z_F1 + 0.006, Z_F1 + 0.018, "FH_Floor_KitchenTile")
    # White subway tile kitchen backsplash along North cooking wall
    b.add_box(3.40, 9.80, in_n - 0.04, in_n - 0.012, Z_F1 + 0.94, Z_F1 + 2.08, "FH_Tile_Subway")
    # Stainless serving steam-table counter directly behind pass-through + stacked porcelain plates + warming sneeze guard!
    b.add_box(3.40, 7.80, 9.70, 10.45, Z_F1 + 0.026, Z_F1 + 0.94, "FH_Steel_Brushed")
    for pu in (4.2, 4.7, 5.2, 5.7):
        b.add_cyl(pu, 10.05, Z_F1 + 0.948, Z_F1 + 1.18, 0.14, 0.14, 14, "FH_Porcelain")
    # Articulated Open-Leg NSF Stainless Central Prep Island w/ lower storage shelf!
    b.add_box(4.20, 8.40, 11.80, 12.75, Z_F1 + 0.86, Z_F1 + 0.92, "FH_Steel_Brushed")
    b.add_box(4.26, 8.34, 11.86, 12.69, Z_F1 + 0.24, Z_F1 + 0.28, "FH_Steel_Brushed")
    for lu in (4.28, 6.30, 8.32):
        for lv in (11.88, 12.67):
            b.add_cyl(lu, lv, Z_F1 + 0.026, Z_F1 + 0.854, 0.026, 0.026, 8, "FH_Chrome")
    # 6-Burner Commercial Gas Range (cast-iron grates, red control knobs, oven door w/ tubular handle) & Sloped Stainless Hood!
    b.add_box(4.40, 7.20, 14.55, in_n - 0.06, Z_F1 + 0.026, Z_F1 + 0.94, "FH_Steel_Brushed")
    b.add_box(4.50, 7.10, 14.62, in_n - 0.12, Z_F1 + 0.948, Z_F1 + 0.985, "FH_Iron_Black")
    for bu in (4.85, 5.80, 6.75):
        for bv in (14.84, 15.22):
            b.add_box(bu - 0.18, bu + 0.18, bv - 0.14, bv + 0.14, Z_F1 + 0.992, Z_F1 + 1.018, "FH_Iron_Black")
        b.add_cyl(bu, 14.52, Z_F1 + 0.84, Z_F1 + 0.88, 0.028, 0.028, 10, "FH_Porch_Red")
    for ou0, ou1 in ((4.56, 5.72), (5.88, 7.04)):
        b.add_box(ou0, ou1, 14.52, 14.544, Z_F1 + 0.14, Z_F1 + 0.74, "FH_Chrome")
        b.add_box(ou0 + 0.12, ou1 - 0.12, 14.47, 14.50, Z_F1 + 0.64, Z_F1 + 0.67, "FH_Iron_Black")
    b.add_box(4.25, 7.35, 14.35, in_n - 0.04, Z_F1 + 2.12, Z_F1 + 2.68, "FH_Steel_Brushed")
    b.add_box(4.35, 7.25, 14.45, in_n - 0.10, Z_F1 + 2.09, Z_F1 + 2.114, "FH_Light_Cool")
    # Articulated Twin-Door Stainless Reach-In Cooler w/ vertical tubular handles!
    b.add_box(in_e - 1.15, in_e - 0.06, 13.05, in_n - 0.08, Z_F1 + 0.026, Z_F1 + 2.48, "FH_Steel_Brushed")
    for rv0, rv1 in ((13.14, 14.22), (14.30, 15.38)):
        b.add_box(in_e - 1.18, in_e - 1.158, rv0, rv1, Z_F1 + 0.18, Z_F1 + 2.34, "FH_Chrome")
        hv = rv1 - 0.12 if rv0 < 14.0 else rv0 + 0.12
        b.add_box(in_e - 1.24, in_e - 1.20, hv - 0.016, hv + 0.016, Z_F1 + 1.05, Z_F1 + 1.75, "FH_Iron_Black")
    # Punched Double-Basin Recessed Stainless Commercial Sink w/ curved chrome pre-rinse sprayer along East wall!
    b.add_box(in_e - 0.85, in_e - 0.06, 10.20, 12.60, Z_F1 + 0.026, Z_F1 + 0.62, "FH_Steel_Brushed")
    b.add_box(in_e - 0.85, in_e - 0.72, 10.20, 12.60, Z_F1 + 0.628, Z_F1 + 0.94, "FH_Steel_Brushed")
    b.add_box(in_e - 0.22, in_e - 0.06, 10.20, 12.60, Z_F1 + 0.628, Z_F1 + 0.94, "FH_Steel_Brushed")
    for sv0, sv1 in ((10.20, 10.45), (11.25, 11.55), (12.35, 12.60)):
        b.add_box(in_e - 0.714, in_e - 0.226, sv0, sv1, Z_F1 + 0.628, Z_F1 + 0.94, "FH_Steel_Brushed")
    b.add_cyl(in_e - 0.15, 11.40, Z_F1 + 0.948, Z_F1 + 1.56, 0.018, 0.018, 8, "FH_Chrome")
    b.add_box(in_e - 0.45, in_e - 0.15, 11.38, 11.42, Z_F1 + 1.54, Z_F1 + 1.57, "FH_Chrome")
    for lu in (4.6, 8.6):
        add_ceiling_troffer(b, lu, 12.4, Z_C1, 0.95, 0.95)
        add_fixture_light(coll, root, f"L_F1_Kit_{int(lu)}", lu, 12.4, Z_C1 - 0.12, 1.8, 1.8, 340.0, (0.98, 0.98, 1.0))

    # 1F SW EXECUTIVE STUDY LIBRARY, HOUSE DIRECTOR SUITE & 1F ADA POWDER ROOM (u = -13.5..-3.76, v = -17.5..-5.6)!
    b.add_wall_u_punched(-10.58, -3.77, -10.35, -10.18, Z_F1 + 0.008, Z_C1 - 0.008, [(-7.4, -6.1, Z_F1 + 0.008, Z_F1 + 2.30)], "FH_Wall_WarmWhite")
    add_cased_door(b, -7.4, -6.1, -10.35, -10.18, Z_F1 + 0.008, Z_F1 + 2.30, axis="U", ajar_deg=35.0)
    b.add_wall_v_punched(-9.60, -9.44, in_s, -10.36, Z_F1 + 0.008, Z_C1 - 0.008, [(-13.8, -12.6, Z_F1 + 0.008, Z_F1 + 2.30)], "FH_Wall_WarmWhite")
    add_cased_door(b, -13.8, -12.6, -9.60, -9.44, Z_F1 + 0.008, Z_F1 + 2.30, axis="V", ajar_deg=35.0)
    # SW Executive Study Library (u = -9.42..-3.78, v = -17.4..-10.36): walnut bookcases, conference table, lamps!
    b.add_box(-8.0, -5.0, -14.6, -13.2, Z_F1 + 0.72, Z_F1 + 0.77, "FH_Wood_Walnut")
    for lu in (-7.85, -5.20):
        for lv in (-14.5, -13.35):
            b.add_box(lu, lu + 0.06, lv, lv + 0.06, Z_F1 + 0.008, Z_F1 + 0.714, "FH_Wood_Walnut")
    for cu in (-7.4, -6.5, -5.6):
        add_dining_chair(b, cu, -15.2, Z_F1, 0.0)
        add_dining_chair(b, cu, -12.6, Z_F1, 180.0)
    # OPEN-FRONTED Floor-to-ceiling walnut bookcase along West wall of Study Library (all 5 shelves of books visible!)
    b.add_box(-9.42, -9.36, -16.82, -14.18, Z_F1 + 0.008, Z_F1 + 2.45, "FH_Wood_Walnut")
    b.add_box(-9.35, -8.98, -16.82, -16.74, Z_F1 + 0.008, Z_F1 + 2.45, "FH_Wood_Walnut")
    b.add_box(-9.35, -8.98, -14.26, -14.18, Z_F1 + 0.008, Z_F1 + 2.45, "FH_Wood_Walnut")
    b.add_box(-9.35, -8.98, -16.73, -14.27, Z_F1 + 0.008, Z_F1 + 0.12, "FH_Wood_Walnut")
    b.add_box(-9.35, -8.98, -16.73, -14.27, Z_F1 + 2.38, Z_F1 + 2.45, "FH_Wood_Walnut")
    for sz in range(5):
        bz = Z_F1 + 0.14 + sz * 0.44
        if sz > 0:
            b.add_box(-9.35, -9.00, -16.73, -14.27, bz - 0.032, bz, "FH_Wood_Walnut")
        for k in range(18):
            bh = 0.21 + 0.03 * ((k * 3 + sz) % 4)
            bd = 0.22 + 0.02 * ((k + sz) % 3)
            b.add_box(-9.33, -9.33 + bd, -16.68 + k * 0.132, -16.565 + k * 0.132, bz + 0.008, bz + bh, f"FH_Book_{(sz*3+k)%5}")
    add_ceiling_troffer(b, -6.6, -13.8, Z_C1, 0.80, 0.80)
    add_fixture_light(coll, root, "L_F1_Library", -6.6, -13.8, Z_C1 - 0.14, 1.6, 1.6, 260.0)
    # 1F House Director / Guest Office (u = -13.4..-9.62, v = -17.4..-10.36)
    add_study_desk(b, -11.8, -14.2, Z_F1, 0.0)
    add_sofa(b, -11.5, -11.4, Z_F1, 2.0, "S", "FH_Leather_Cognac")
    add_ceiling_troffer(b, -11.5, -13.8, Z_C1, 0.75, 0.75)
    add_fixture_light(coll, root, "L_F1_Director", -11.5, -13.8, Z_C1 - 0.14, 1.4, 1.4, 220.0)
    # 1F ADA Restroom Suite (u = -10.56..-6.50, v = -10.16..-5.65 — strictly inside, zero blocked windows!)
    add_community_bath(b, gls, coll, root, -10.55, -6.60, -10.15, -5.68, Z_F1, Z_C1, "F1")
    b.add_wall_v_punched(-6.60, -6.44, -10.16, in_is, Z_F1 + 0.008, Z_C1 - 0.008, [(-8.6, -7.5, Z_F1 + 0.008, Z_F1 + 2.28)], "FH_Wall_WarmWhite")
    add_cased_door(b, -8.6, -7.5, -6.60, -6.44, Z_F1 + 0.008, Z_F1 + 2.28, axis="V", ajar_deg=25.0)

    # =========================================================================
    # LEVELS F2 & F3: RESIDENTIAL BROTHER STUDY SUITES, SE STUDY COMMONS & COMMUNITY BATHROOMS!
    # =========================================================================
    for fl_idx, (zf, zc) in enumerate(((Z_F2, Z_C2), (Z_F3, Z_C3)), start=2):
        # L-Shaped Double-Loaded Residential Corridors:
        # South Corridor: v = -12.20 .. -10.40 (u = -10.58 .. +6.40)
        # East Corridor:  u = +3.60 .. +5.40 (v = -10.40 .. +15.40)
        # South Corridor North & South partition walls + cased oak doors w/ brass levers!
        sc_s_ops = [(-9.6, -8.6, zf + 0.008, zf + 2.25), (-5.8, -4.8, zf + 0.008, zf + 2.25),
                    (-1.6, -0.6, zf + 0.008, zf + 2.25), (1.8, 2.8, zf + 0.008, zf + 2.25)]
        sc_n_ops = [(-6.6, -5.6, zf + 0.008, zf + 2.25), (-5.0, -4.0, zf + 0.008, zf + 2.25),
                    (-1.8, -0.8, zf + 0.008, zf + 2.25)]
        b.add_wall_u_punched(-10.58, 3.60, -12.36, -12.20, zf + 0.008, zc - 0.008, sc_s_ops, "FH_Wall_Cream")
        b.add_wall_u_punched(-10.58, 3.60, -10.40, -10.24, zf + 0.008, zc - 0.008, sc_n_ops, "FH_Wall_Cream")
        for c0, c1, za, zb in sc_s_ops:
            add_cased_door(b, c0, c1, -12.36, -12.20, za, zb, axis="U", ajar_deg=20.0)
        for c0, c1, za, zb in sc_n_ops:
            add_cased_door(b, c0, c1, -10.40, -10.24, za, zb, axis="U", ajar_deg=20.0)
        # East Corridor West & East partition walls + cased oak doors w/ brass levers!
        ec_w_ops = [(-2.0, -1.0, zf + 0.008, zf + 2.25), (1.8, 2.8, zf + 0.008, zf + 2.25),
                    (5.6, 6.6, zf + 0.008, zf + 2.25), (9.2, 10.2, zf + 0.008, zf + 2.25)]
        ec_e_ops = [(-2.0, -1.0, zf + 0.008, zf + 2.25), (2.2, 3.2, zf + 0.008, zf + 2.25),
                    (6.0, 7.0, zf + 0.008, zf + 2.25), (10.2, 11.2, zf + 0.008, zf + 2.25),
                    (13.2, 14.2, zf + 0.008, zf + 2.25)]
        b.add_wall_v_punched(3.44, 3.60, -3.50, 11.48, zf + 0.008, zc - 0.008, ec_w_ops, "FH_Wall_Cream")
        b.add_wall_v_punched(5.40, 5.56, -3.50, 15.48, zf + 0.008, zc - 0.008, ec_e_ops, "FH_Wall_Cream")
        for c0, c1, za, zb in ec_w_ops:
            add_cased_door(b, c0, c1, 3.44, 3.60, za, zb, axis="V", ajar_deg=20.0)
        for c0, c1, za, zb in ec_e_ops:
            add_cased_door(b, c0, c1, 5.40, 5.56, za, zb, axis="V", ajar_deg=20.0)

        # Subdivide South Wing South-side suites (stop cleanly inside SE porch brick wall for u >= 0!)
        for sep_u in (-10.2, -6.6, -2.6, 1.0, 4.8):
            sv_start = (V_S_PORCH + T_EXT + 0.014) if sep_u > 0.0 else in_s
            b.add_wall_v_punched(sep_u - 0.08, sep_u + 0.08, sv_start, -12.37, zf + 0.008, zc - 0.008, [], "FH_Wall_Cream")
        # Subdivide East Wing East-side suites (u = 5.56..in_e): 4 furnished suites + F2 Balcony Lounge!
        for sep_v in (0.6, 4.6, 8.6, 12.2):
            b.add_wall_u_punched(5.56, in_e, sep_v - 0.08, sep_v + 0.08, zf + 0.008, zc - 0.008, [], "FH_Wall_Cream")
        # Subdivide East Wing West-side suites (u = in_iw..3.44): 3 furnished courtyard suites!
        for sep_v in (0.2, 4.0, 7.8):
            b.add_wall_u_punched(in_iw, 3.44, sep_v - 0.08, sep_v + 0.08, zf + 0.008, zc - 0.008, [], "FH_Wall_Cream")

        # Furnish ALL 11 Brother Study Suites on each floor (beds, study desks w/ laptops, wardrobes, framed art, lights!)
        quilts = ("FH_Bed_Green", "FH_Bed_Navy", "FH_Bed_Gold")
        suites = [
            # (u0, u1, v0, v1, bed_orient, name)
            (-13.4, -10.3, -17.4, -12.4, "V", f"F{fl_idx}_SW1"),
            (-10.1, -6.7,  -17.4, -12.4, "V", f"F{fl_idx}_SW2"),
            (-6.5,  -2.7,  -17.4, -12.4, "V", f"F{fl_idx}_SC1"),
            (-2.5,  -0.35, -17.4, -12.4, "V", f"F{fl_idx}_SC2"),
            (1.1,    4.7,  -16.85, -12.4, "V", f"F{fl_idx}_SE1"),
            (5.6,   11.0,  -3.4,   0.5,  "U", f"F{fl_idx}_EE1"),
            (5.6,   11.0,   0.7,   4.5,  "U", f"F{fl_idx}_EE2"),
            (5.6,   11.0,   4.7,   8.5,  "U", f"F{fl_idx}_EE3"),
            (5.6,   11.0,   8.7,  12.1,  "U", f"F{fl_idx}_EE4"),
            (5.6,   11.0,  12.3,  15.4,  "U", f"F{fl_idx}_NE1"),
            (-0.7,   3.4,   0.3,   3.9,  "U", f"F{fl_idx}_CW1"),
            (-0.7,   3.4,   4.1,   7.7,  "U", f"F{fl_idx}_CW2"),
            (-0.7,   3.4,   7.9,  11.4,  "U", f"F{fl_idx}_CW3"),
        ]
        for si, (su0, su1, sv0, sv1, bori, sname) in enumerate(suites):
            um, vm = 0.5 * (su0 + su1), 0.5 * (sv0 + sv1)
            q = quilts[(si + fl_idx) % 3]
            if bori == "V":
                add_twin_bed(b, su0 + 0.18, sv1 - 2.30, zf, "V", q)
                add_study_desk(b, su1 - 0.85, sv0 + 1.15, zf, 180.0)
                b.add_box(su1 - 0.62, su1 - 0.08, sv1 - 1.10, sv1 - 0.12, zf + 0.008, zf + 1.98, "FH_Wood_Oak")
                for wv in (sv1 - 1.04, sv1 - 0.56):
                    b.add_box(su1 - 0.638, su1 - 0.626, wv, wv + 0.42, zf + 0.14, zf + 1.88, "FH_Wood_Walnut")
                    b.add_box(su1 - 0.654, su1 - 0.642, wv + 0.19, wv + 0.23, zf + 0.92, zf + 1.10, "FH_Brass")
            else:
                add_twin_bed(b, su0 + 0.20, sv0 + 0.22, zf, "U", q)
                add_study_desk(b, su1 - 1.25, sv1 - 0.96, zf, 0.0)
                # Paneled 2-door Shaker Oak Wardrobe w/ brass pulls!
                b.add_box(su0 + 0.12, su0 + 0.66, sv1 - 1.12, sv1 - 0.14, zf + 0.008, zf + 1.98, "FH_Wood_Oak")
                for wv in (sv1 - 1.06, sv1 - 0.58):
                    b.add_box(su0 + 0.666, su0 + 0.680, wv, wv + 0.42, zf + 0.14, zf + 1.88, "FH_Wood_Walnut")
                    b.add_box(su0 + 0.684, su0 + 0.696, wv + 0.19, wv + 0.23, zf + 0.92, zf + 1.10, "FH_Brass")
                if si == 6:
                    add_framed_art(grx, su0 + 1.4, su0 + 2.8, sv0 + 0.02, sv0 + 0.08, zf + 1.25, zf + 2.15, "N", "FH_Tex_Art")
            add_ceiling_troffer(b, um, vm, zc, 0.62, 0.62)
            if si in (0, 2, 5, 6, 9, 11):
                add_fixture_light(coll, root, f"L_{sname}", um, vm, zc - 0.14, 1.2, 1.2, 190.0)

        # Furnished F2/F3 Brotherhood Elevator Lounge (u = -4.6..+3.2, v = -9.8..-6.0 -> eliminates empty floor void!)
        b.add_box(-3.6, 1.6, -9.4, -6.4, zf + 0.006, zf + 0.018, "FH_Rug_Oriental")
        add_sofa(b, -1.0, -8.8, zf + 0.024, 2.20, "N", "FH_Fabric_Brown")
        add_sofa(b, -1.0, -6.8, zf + 0.024, 2.20, "S", "FH_Fabric_Taupe")
        b.add_box(-1.8, -0.2, -8.1, -7.5, zf + 0.42, zf + 0.47, "FH_Wood_Walnut")
        for lu in (-1.7, -0.35):
            for lv in (-8.0, -7.6):
                b.add_box(lu, lu + 0.05, lv, lv + 0.05, zf + 0.024, zf + 0.414, "FH_Wood_Walnut")
        add_ceiling_troffer(b, -1.0, -7.8, zc, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F{fl_idx}_FlLounge", -1.0, -7.8, zc - 0.14, 1.5, 1.5, 220.0)

        # Dedicated SE Corner Group Academic Study Room (u = 5.0..10.6, v = -16.6..-6.0)!
        b.add_box(6.4, 9.2, -13.2, -11.6, zf + 0.72, zf + 0.77, "FH_Wood_Oak")
        for lu in (6.55, 9.0):
            for lv in (-13.1, -11.75):
                b.add_box(lu, lu + 0.06, lv, lv + 0.06, zf + 0.008, zf + 0.714, "FH_Wood_Oak")
        for cu in (6.9, 7.8, 8.7):
            add_dining_chair(b, cu, -13.8, zf, 0.0)
            add_dining_chair(b, cu, -11.0, zf, 180.0)
        b.add_box(4.86, 4.94, -14.2, -11.4, zf + 1.05, zf + 2.25, "FH_Whiteboard")
        add_ceiling_troffer(b, 7.8, -12.4, zc, 0.80, 0.80)
        add_fixture_light(coll, root, f"L_F{fl_idx}_SEStudy", 7.8, -12.4, zc - 0.14, 1.6, 1.6, 260.0)

        # Multi-Fixture Tiled Community Bathroom on F2 & F3 (u = -10.52..-5.40, v = -10.22..-5.72, 100% clear of windows!)
        b.add_wall_v_punched(-5.40, -5.24, -10.24, in_is, zf + 0.008, zc - 0.008, [], "FH_Wall_Cream")
        add_community_bath(b, gls, coll, root, -10.52, -5.42, -10.22, -5.72, zf, zc, f"F{fl_idx}")

        # Corridor lights (South corridor + East corridor)
        for lu, lv in ((-6.0, -11.3), (0.8, -11.3), (4.5, -2.0), (4.5, 4.8), (4.5, 11.4)):
            add_ceiling_troffer(b, lu, lv, zc, 0.62, 0.62)
            add_fixture_light(coll, root, f"L_F{fl_idx}_Cor_{int(lu+20)}_{int(lv+20)}", lu, lv, zc - 0.14, 1.1, 1.4, 180.0)

    # =========================================================================
    # LEVEL F4 (4TH STORY ATTIC): COLD-AIR & WARM-AIR SLEEPING DORMITORIES + 4F BATH!
    # =========================================================================
    # Partition dividing Cold-Air Dorm (North East Wing v > 0.0) from Warm-Air Dorm (South Wing u < 2.0) & 4F Study/Bath
    b.add_wall_u_punched(in_iw, in_e, -0.16, 0.00, Z_F4 + 0.008, Z_C4 - 0.008, [(3.6, 5.2, Z_F4 + 0.008, Z_C4 - 0.16)], "FH_Wall_Cream")
    add_cased_door(b, 3.6, 5.2, -0.16, 0.00, Z_F4 + 0.008, Z_C4 - 0.16, axis="U", ajar_deg=35.0)
    b.add_wall_v_punched(1.84, 2.00, V_S_PORCH + T_EXT + 0.014, in_is, Z_F4 + 0.008, Z_C4 - 0.008, [(-12.2, -10.8, Z_F4 + 0.008, Z_C4 - 0.16)], "FH_Wall_Cream")
    add_cased_door(b, -12.2, -10.8, 1.84, 2.00, Z_F4 + 0.008, Z_C4 - 0.16, axis="V", ajar_deg=35.0)
    # 4F Cold-Air Sleeping Dormitory (North East Wing u = -0.6..+10.8, v = +0.2..+11.2): 10 solid oak bunk beds (20 beds!)
    for bi, dv in enumerate((1.2, 3.2, 5.2, 7.2, 9.2)):
        add_twin_bed(b, in_iw + 0.35, dv, Z_F4, "U", "FH_Bed_Navy", bunk=True)
        add_twin_bed(b, in_e - 2.38, dv, Z_F4, "U", "FH_Bed_Green", bunk=True)
    for lv in (2.5, 6.5, 9.8):
        add_ceiling_troffer(b, 5.2, lv, Z_C4, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F4_ColdDorm_{int(lv)}", 5.2, lv, Z_C4 - 0.16, 1.6, 1.6, 240.0)
    # 4F Warm-Air Sleeping Dormitory (South Wing West u = -10.4..+1.6, v = -17.2..-10.6): 6 oak bunk beds (12 beds!)
    for bu in (-9.6, -6.8, -4.0, -1.2):
        add_twin_bed(b, bu, -16.8, Z_F4, "V", "FH_Bed_Green", bunk=True)
    for lu in (-8.2, -2.6):
        add_ceiling_troffer(b, lu, -13.4, Z_C4, 0.72, 0.72)
        add_fixture_light(coll, root, f"L_F4_WarmDorm_{int(abs(lu))}", lu, -13.4, Z_C4 - 0.16, 1.6, 1.6, 220.0)
    # 4F SE Quiet Study Commons + 4F Multi-Fixture Bathroom
    add_sofa(b, 6.2, -13.4, Z_F4, 2.2, "N", "FH_Fabric_Taupe")
    add_study_desk(b, 7.8, -10.2, Z_F4, 180.0)
    add_ceiling_troffer(b, 6.8, -11.8, Z_C4, 0.75, 0.75)
    add_fixture_light(coll, root, "L_F4_Study", 6.8, -11.8, Z_C4 - 0.16, 1.6, 1.6, 240.0)
    add_community_bath(b, gls, coll, root, -10.52, -5.42, -10.22, -5.72, Z_F4, Z_C4, "F4")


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
    ext_b = UVBuilder("FH_Exterior_Shell", mats)
    int_b = UVBuilder("FH_Interior_Walkable", mats)
    gls_b = UVBuilder("FH_Glazing", mats)
    grx_b = UVBuilder("FH_Signage_Art", mats)

    build_exterior(ext_b, gls_b, grx_b)
    build_interior(int_b, gls_b, grx_b, coll, root)

    ext_b.to_object(coll, root)
    int_b.to_object(coll, root)
    gls_b.to_object(coll, root)
    grx_b.to_object(coll, root)

    # Purge any orphaned blocks & pack all images (0 external links!)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND), compress=True)

    # Print build summary & exact SHA-256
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
