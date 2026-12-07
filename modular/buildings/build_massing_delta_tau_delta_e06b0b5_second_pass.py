"""Second-pass architectural builder for Delta Tau Delta, Gamma Lambda Chapter
(`massing_delta_tau_delta_e06b0b5`, 400 Northwestern Ave, West Lafayette, IN).

Rebuilds both the historic 1928 Bishop, Knowlton & Carson Tudor Revival house and
the 1970 Woodson C. Immel North Addition from verified Spring 2025 z=20 Esri Wayback
orthophotography, OSM Way 860901808, and primary 1961/1970/contemporary chapter photos,
with a complete 3-floor walkable fraternity interior and 100% native Cycles lighting.

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_massing_delta_tau_delta_e06b0b5_second_pass.py < /dev/null
"""
from __future__ import annotations

import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

BUILDING_ID = "massing_delta_tau_delta_e06b0b5"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
ASSET_PATH = Path("modular/buildings") / f"{BUILDING_ID}.blend"

# ==============================================================================
# VERIFIED METRIC CAMPUS-WORLD COORDINATES (meters, X=east, Y=north, Z=up)
# 100% inside manifest.json bounds: X=[310.64, 336.52], Y=[60.27, 104.30], Z=[0.0, 17.4]
# Aligned cardinally N-S / E-W matching Spring 2025 z=20 orthophoto & OSM Way 860901808!
# ==============================================================================
# Vertical datums (all Z >= 0.0 so sp_render ground plane sits cleanly at grade!)
Z_GRADE = 0.00
Z_PLINTH = 0.60         # Exposed brick & limestone water-table plinth (4 entry steps up to 1F)
Z_FL_1 = 0.60           # 1st Floor: Entry Foyer, Great Room, Dining Hall, Kitchen, Library, Rec & Chapter Rooms
Z_CEIL_1 = 3.80         # 3.20 m tall 1928 Tudor main floor ceilings
Z_FL_2 = 4.00           # 2nd Floor: Chapter Bedroom/Study Suites, Study Lounge & Group Bathrooms
Z_CEIL_2 = 6.90         # 2.90 m 2nd floor ceilings
Z_FL_3 = 7.10           # 3rd Floor: Tudor Attic Dormer Suites & Sleeping Dormitory
Z_CEIL_3 = 9.85         # 2.75 m attic collar-tie ceiling under steep slate ridges
Z_EAVE_1928 = 7.55      # 1928 main N-S house & cross-gable eave
Z_RIDGE_1928 = 14.45    # 1928 steep Tudor slate ridge (~56 deg pitch)
Z_EAVE_ENTRY = 6.80     # 1928 Central Entrance Gable eave
Z_RIDGE_ENTRY = 12.10   # 1928 Central Entrance Gable ridge
Z_EAVE_1970 = 7.90      # 1970 North Addition eave
Z_RIDGE_1970 = 14.80    # 1970 North Addition steep E-W ridge
Z_HYPHEN_ROOF = 7.75    # 2-story flat-roofed brick connector hyphen parapet top
Z_KITCH_ROOF = 4.35     # 1-story East alley commercial kitchen flat roof parapet top
Z_ESTAIR_ROOF = 7.80    # 2-story East stair annex on 1970 North Wing

WALL_T = 0.36           # Exterior masonry wall thickness (0.32 brick + 0.04 interior finish)
INT_T = 0.14            # Interior partition thickness
EPS = 0.004

# Major X/Y wing bounds (measured directly off wayback_202503_z20_xygrid.png!)
# 1928 Main N-S Body
X_M_W, X_M_E = 321.50, 330.80
Y_M_S, Y_M_N = 63.00, 90.80
X_M_RIDGE = 0.5 * (X_M_W + X_M_E)   # 326.15

# 1928 Projecting North Cross-Gable (3-arch 1F Great Room + 4-light 2F band)
X_CG_W = 315.50
Y_CG_S, Y_CG_N = 80.50, 88.20
Y_CG_RIDGE = 0.5 * (Y_CG_S + Y_CG_N)  # 84.35

# 1928 Projecting Central Entrance Gable & Recessed Corbelled Connector
X_EG_W = 317.80
Y_EG_S, Y_EG_N = 73.40, 78.20
Y_EG_RIDGE = 0.5 * (Y_EG_S + Y_EG_N)  # 75.80
X_RC_W = 318.90                      # Recessed blind-arcaded bay (Y=78.20..80.50)

# 1928 SW Stone Patio Terrace
X_TER_W = 315.40
Y_TER_S, Y_TER_N = 61.10, 73.40

# 1928 East 1-Story Flat-Roofed Commercial Kitchen Wing
X_KIT_E = 334.60
Y_KIT_S, Y_KIT_N = 73.20, 87.20

# 2-Story Flat-Roofed Connector Hyphen (1928 -> 1970)
X_HYP_W, X_HYP_E = 315.50, 330.80
Y_HYP_S, Y_HYP_N = 88.20, 93.80

# 1970 Woodson C. Immel North Addition (E-W steep gable wing)
X_N_W, X_N_E = 312.80, 332.50
Y_N_S, Y_N_N = 93.80, 103.80
Y_N_RIDGE = 0.5 * (Y_N_S + Y_N_N)   # 98.80
X_EST_E = 335.00                     # 1970 East 2-story stair annex (Y=95.6..103.6)


# ==============================================================================
# PROCEDURAL PBR MATERIAL LIBRARY (100% PORTABLE, ZERO EXTERNAL FILES)
# ==============================================================================
def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _obj_coords(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp


def _make_brick_mat(name, c1, c2, mortar, scale=1.9, bump=0.35):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Box/triplanar-like 3D brick via combining XY and XZ/YZ smoothly using object normal!
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_x.inputs[0])
    # For N/S walls (|Nx| small) use (X, Z); for E/W walls (|Nx| large) use (Y, Z)
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(abs_x.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.5
    mix_u = nt.nodes.new("ShaderNodeMix"); mix_u.data_type = "FLOAT"
    nt.links.new(gt.outputs[0], mix_u.inputs["Factor"])
    nt.links.new(sep_p.outputs["X"], mix_u.inputs["A"])
    nt.links.new(sep_p.outputs["Y"], mix_u.inputs["B"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_u.outputs["Result"], comb.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.squash = 1.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.0085
    br.inputs["Mortar Smooth"].default_value = 0.14
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 0.44
    br.inputs["Row Height"].default_value = 0.15
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Macro weathering variation
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 0.65
    noi.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"; mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.18
    nt.links.new(br.outputs["Color"], mix_c.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.78, 0.76, 0.74, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 0.99, 0.97, 1.0)
    nt.links.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_brick_diaper_mat(name, c1, c2, c_dark, mortar, scale=2.0, bump=0.42):
    """Authentic 1928 Tudor diagonal diamond diaper brickwork for Central Entry Gable peak (1961 Cover!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_p.outputs["Y"], comb.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.squash = 1.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.0085
    br.inputs["Mortar Smooth"].default_value = 0.14
    br.inputs["Brick Width"].default_value = 0.44
    br.inputs["Row Height"].default_value = 0.15
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # 45-degree diamond diaper lattice (bold burnt-clinker header lozenges matching 1961 Rainbow Cover!)
    mp1 = nt.nodes.new("ShaderNodeMapping")
    mp1.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt.links.new(comb.outputs["Vector"], mp1.inputs["Vector"])
    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"; w1.bands_direction = "X"; w1.wave_profile = "SAW"
    w1.inputs["Scale"].default_value = 1.35; w1.inputs["Distortion"].default_value = 0.0
    nt.links.new(mp1.outputs["Vector"], w1.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].position = 0.0; r1.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    e1 = r1.color_ramp.elements.new(0.18); e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = r1.color_ramp.elements.new(0.22); e2.color = (0.0, 0.0, 0.0, 1.0)
    r1.color_ramp.elements[-1].position = 1.0; r1.color_ramp.elements[-1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(w1.outputs["Fac"], r1.inputs["Fac"])

    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-45.0))
    nt.links.new(comb.outputs["Vector"], mp2.inputs["Vector"])
    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"; w2.bands_direction = "X"; w2.wave_profile = "SAW"
    w2.inputs["Scale"].default_value = 1.35; w2.inputs["Distortion"].default_value = 0.0
    nt.links.new(mp2.outputs["Vector"], w2.inputs["Vector"])
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].position = 0.0; r2.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    e3 = r2.color_ramp.elements.new(0.18); e3.color = (1.0, 1.0, 1.0, 1.0)
    e4 = r2.color_ramp.elements.new(0.22); e4.color = (0.0, 0.0, 0.0, 1.0)
    r2.color_ramp.elements[-1].position = 1.0; r2.color_ramp.elements[-1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(w2.outputs["Fac"], r2.inputs["Fac"])

    mx_lat = nt.nodes.new("ShaderNodeMath"); mx_lat.operation = "MAXIMUM"
    nt.links.new(r1.outputs["Color"], mx_lat.inputs[0])
    nt.links.new(r2.outputs["Color"], mx_lat.inputs[1])

    # In Blender ShaderNodeTexBrick, Fac is 1 on mortar and 0 on brick -> invert (1 - Fac) to mask ONLY bricks!
    inv_br = nt.nodes.new("ShaderNodeMath"); inv_br.operation = "SUBTRACT"
    inv_br.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv_br.inputs[1])

    br_mask = nt.nodes.new("ShaderNodeMath"); br_mask.operation = "MULTIPLY"
    nt.links.new(mx_lat.outputs[0], br_mask.inputs[0])
    nt.links.new(inv_br.outputs[0], br_mask.inputs[1])

    mix_d = nt.nodes.new("ShaderNodeMix"); mix_d.data_type = "RGBA"
    nt.links.new(br_mask.outputs[0], mix_d.inputs["Factor"])
    nt.links.new(br.outputs["Color"], mix_d.inputs["A"])
    mix_d.inputs["B"].default_value = (*c_dark, 1.0)
    nt.links.new(mix_d.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_stone_mat(name, base, dark, scale=2.2, rough=0.78, bump=0.14):
    m, nt, bsdf, _ = _new_mat(name)
    mp = _obj_coords(nt)
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale; n1.inputs["Detail"].default_value = 6.0; n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*dark, 1.0)
    mix.inputs["B"].default_value = (*base, 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_slate_mat(name):
    """Weathered dark charcoal-blue/grey English Tudor slate roof shingles calibrated for neutral physical daylight."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.0
    br.inputs["Mortar Size"].default_value = 0.020
    br.inputs["Brick Width"].default_value = 0.62
    br.inputs["Row Height"].default_value = 0.34
    br.inputs["Color1"].default_value = (0.016, 0.020, 0.026, 1.0)
    br.inputs["Color2"].default_value = (0.030, 0.036, 0.044, 1.0)
    br.inputs["Mortar"].default_value = (0.008, 0.010, 0.013, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Macro slate roof weathering variation
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 0.75; noi.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"; mix_w.blend_type = "MULTIPLY"
    mix_w.inputs["Factor"].default_value = 0.25
    nt.links.new(br.outputs["Color"], mix_w.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.68, 0.70, 0.74, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_w.inputs["B"])
    nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.38; bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_wood_mat(name, c1, c2, scale=8.0, rough=0.42, grain_axis="X"):
    """Silky organic 3D anisotropic oak grain (ZERO periodic corduroy striping on any face orientation!)."""
    m, nt, bsdf, _ = _new_mat(name)
    mp = _obj_coords(nt)
    mp.inputs["Scale"].default_value = (0.55, 4.5, 4.5) if grain_axis == "X" else (4.5, 0.55, 4.5)
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = scale
    noi.inputs["Detail"].default_value = 8.0
    noi.inputs["Roughness"].default_value = 0.64
    noi.inputs["Distortion"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], noi.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1, 1.0); mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(noi.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.04; bmp.inputs["Distance"].default_value = 0.0025
    nt.links.new(noi.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_wood_plank_floor(name, c1, c2, rough=0.38):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.35
    br.inputs["Scale"].default_value = 2.8
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Brick Width"].default_value = 2.8
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (0.04, 0.025, 0.015, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.09; bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_striated_carpet(name, c1, c2, scale=28.0):
    m, nt, bsdf, _ = _new_mat(name)
    mp = _obj_coords(nt)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 0.25; wv.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1, 1.0); mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.08; bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_tile_mat(name, c1, c2, mortar=(0.35, 0.35, 0.34), scale=3.2, w=0.5, h=0.5, rough=0.35):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.08; bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_glass_mat(name, tint=(0.86, 0.91, 0.95), max_refl=0.22):
    """Architectural transparent glazing with capped Fresnel reflection (zero black grazing panes!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0); gl.inputs["Roughness"].default_value = 0.06
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.14
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.04; mr.inputs["To Max"].default_value = max_refl
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_frosted_glass(name):
    """Translucent frosted privacy glazing letting natural daylight shine softly into bathrooms."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.86, 0.90, 0.93, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.32
    mix.inputs["Fac"].default_value = 0.42
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_solid_mat(name, color, rough=0.65, metal=0.0, emit=0.0, emit_col=None):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0.0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*(emit_col or color), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def _make_books_mat(name):
    """Varied leather-bound Tudor library volumes (burgundy, navy, forest, tan w/ gold spine bands)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 6.5
    br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.16
    br.inputs["Row Height"].default_value = 1.6
    br.inputs["Color1"].default_value = (0.28, 0.06, 0.06, 1.0)
    br.inputs["Color2"].default_value = (0.06, 0.15, 0.10, 1.0)
    br.inputs["Mortar"].default_value = (0.68, 0.52, 0.22, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.58
    return m


def _make_packed_crest_mat(name, title="DELTA TAU DELTA", bg=(0.14, 0.05, 0.22), gold=(0.86, 0.68, 0.22)):
    """Self-contained packed procedural Delt Shield / Coat of Arms texture (0 external files)."""
    W, H = 256, 320
    img = bpy.data.images.new(f"{name}_Img", width=W, height=H, alpha=True)
    px = [0.0] * (W * H * 4)
    for y in range(H):
        ny = (y / H) * 2.0 - 1.0
        for x in range(W):
            nx = (x / W) * 2.0 - 1.0
            r, g, b = bg
            # Gold double border
            if abs(nx) > 0.86 or abs(ny) > 0.88:
                r, g, b = gold
            elif abs(nx) > 0.80 or abs(ny) > 0.83:
                r, g, b = (0.94, 0.92, 0.86)
            else:
                # Shield shape in center
                in_shield = (abs(nx) < 0.55 and ny > -0.15 and ny < 0.62) or (ny <= -0.15 and ny > -0.68 and abs(nx) < 0.55 * (1.0 - ((-0.15 - ny) / 0.55) ** 1.6))
                if in_shield:
                    # Quartered Delt shield (Royal Purple, White, Gold)
                    border = (abs(nx) > 0.49 or ny > 0.56 or (ny < -0.15 and abs(nx) > 0.48 * max(0.0, 1.0 - ((-0.15 - ny) / 0.55) ** 1.6)))
                    if border or abs(nx) < 0.04 or abs(ny - 0.14) < 0.04:
                        r, g, b = gold
                    elif (nx < 0 and ny > 0.14) or (nx > 0 and ny < 0.14):
                        r, g, b = (0.24, 0.07, 0.36)
                    else:
                        r, g, b = (0.95, 0.93, 0.88)
                    # Center white/gold star accent
                    if math.hypot(nx, ny - 0.14) < 0.13:
                        r, g, b = gold
            idx = (y * W + x) * 4
            px[idx:idx + 4] = [r, g, b, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    return m


def _make_persian_rug_mat(name):
    """Rich woven crimson/navy/gold Oriental rug texture for the 1928 Great Room."""
    W, H = 256, 192
    img = bpy.data.images.new(f"{name}_Img", width=W, height=H, alpha=True)
    px = [0.0] * (W * H * 4)
    for y in range(H):
        ny = abs((y / H) * 2.0 - 1.0)
        for x in range(W):
            nx = abs((x / W) * 2.0 - 1.0)
            mxy = max(nx, ny)
            if mxy > 0.92:
                col = (0.76, 0.62, 0.34)
            elif mxy > 0.78:
                col = (0.08, 0.12, 0.24) if ((x // 8 + y // 8) % 2 == 0) else (0.68, 0.52, 0.24)
            elif mxy > 0.72:
                col = (0.86, 0.78, 0.58)
            else:
                d = math.hypot(nx * 1.15, ny * 1.35)
                if d < 0.22:
                    col = (0.82, 0.66, 0.30)
                elif d < 0.42:
                    col = (0.09, 0.13, 0.25)
                else:
                    col = (0.42, 0.08, 0.09) if ((x // 6 + y // 6) % 3 != 0) else (0.50, 0.12, 0.11)
            idx = (y * W + x) * 4
            px[idx:idx + 4] = [*col, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return m


def _make_stone_crest_mat(name):
    """Carved Indiana limestone bas-relief Delta Tau Delta coat-of-arms plaque above the 1928 arched portal."""
    W, H = 256, 256
    img = bpy.data.images.new(f"{name}_Img", width=W, height=H, alpha=True)
    px = [0.0] * (W * H * 4)
    st_hi = (0.72, 0.68, 0.59)
    st_mid = (0.62, 0.58, 0.49)
    st_sh = (0.36, 0.33, 0.27)
    st_dk = (0.24, 0.22, 0.18)
    for y in range(H):
        ny = (y / H) * 2.0 - 1.0
        for x in range(W):
            nx = (x / W) * 2.0 - 1.0
            r, g, b = st_mid
            # Molded outer carved limestone frame border
            mxy = max(abs(nx), abs(ny))
            if 0.84 < mxy < 0.92:
                r, g, b = st_sh
            elif mxy >= 0.92:
                r, g, b = st_hi
            else:
                # Carved Tudor shield relief in center
                in_shield = (abs(nx) < 0.52 and -0.14 < ny < 0.58) or (-0.66 < ny <= -0.14 and abs(nx) < 0.52 * max(0.0, 1.0 - ((-0.14 - ny) / 0.52) ** 1.5))
                if in_shield:
                    edge = (abs(nx) > 0.45 or ny > 0.51 or (ny <= -0.14 and abs(nx) > 0.44 * max(0.0, 1.0 - ((-0.14 - ny) / 0.52) ** 1.5)))
                    if edge:
                        r, g, b = st_dk
                    elif abs(nx) < 0.045 or abs(ny - 0.14) < 0.045:
                        r, g, b = st_sh
                    elif (nx < 0 and ny > 0.14) or (nx > 0 and ny < 0.14):
                        r, g, b = st_hi
                    else:
                        r, g, b = (0.50, 0.46, 0.38)
                    if math.hypot(nx, ny - 0.14) < 0.13:
                        r, g, b = st_hi if math.hypot(nx, ny - 0.14) < 0.09 else st_dk
                # Subtle carved wreath/scroll dots flanking shield
                elif 0.58 < math.hypot(nx, ny) < 0.72 and abs(ny) < 0.48:
                    if int((ny + 1.0) * 14) % 2 == 0:
                        r, g, b = st_sh
            idx = (y * W + x) * 4
            px[idx:idx + 4] = [r, g, b, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.80
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.28; bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(tex.outputs["Color"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_flag_us_mat(name):
    """Packed procedural U.S. flag texture (13 red/white stripes + navy star canton)."""
    W, H = 192, 128
    img = bpy.data.images.new(f"{name}_Img", width=W, height=H, alpha=True)
    px = [0.0] * (W * H * 4)
    for y in range(H):
        fy = y / H
        stripe = int(fy * 13) % 2
        for x in range(W):
            fx = x / W
            if fx < 0.42 and fy > 0.46:
                gx, gy = (fx / 0.42) * 6.0, ((fy - 0.46) / 0.54) * 5.0
                if math.hypot(gx - round(gx), gy - round(gy)) < 0.18:
                    col = (0.94, 0.94, 0.92)
                else:
                    col = (0.05, 0.10, 0.28)
            else:
                col = (0.56, 0.07, 0.08) if stripe == 0 else (0.92, 0.90, 0.86)
            idx = (y * W + x) * 4
            px[idx:idx + 4] = [*col, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    return m


def _make_flag_delt_mat(name):
    """Packed procedural Delta Tau Delta fraternity flag (Royal Purple / White / Gold tricolor + gold badge)."""
    W, H = 192, 128
    img = bpy.data.images.new(f"{name}_Img", width=W, height=H, alpha=True)
    px = [0.0] * (W * H * 4)
    for y in range(H):
        fy = y / H
        for x in range(W):
            fx = x / W
            if fy > 0.67:
                col = (0.20, 0.06, 0.32)
            elif fy > 0.33:
                col = (0.94, 0.92, 0.87)
            else:
                col = (0.76, 0.58, 0.16)
            if math.hypot((fx - 0.5) * 1.4, (fy - 0.5)) < 0.15:
                col = (0.76, 0.58, 0.16) if math.hypot((fx - 0.5) * 1.4, (fy - 0.5)) > 0.08 else (0.20, 0.06, 0.32)
            idx = (y * W + x) * 4
            px[idx:idx + 4] = [*col, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    return m


def build_materials():
    return {
        # Exterior (calibrated for rich authentic 1928 English Tudor clinker brick & weathered dark slate under neutral daylight!)
        "brick": _make_brick_mat("DTD_Brick_Red", (0.115, 0.024, 0.013), (0.048, 0.011, 0.007), (0.115, 0.105, 0.092), scale=2.0, bump=0.42),
        "brick_diaper": _make_brick_diaper_mat("DTD_Brick_Diaper", (0.125, 0.026, 0.014), (0.068, 0.016, 0.009), (0.014, 0.005, 0.004), (0.115, 0.105, 0.092), scale=2.0, bump=0.44),
        "limestone": _make_stone_mat("DTD_Limestone", (0.64, 0.60, 0.51), (0.52, 0.48, 0.40), scale=2.0, rough=0.78, bump=0.14),
        "stone_crest": _make_stone_crest_mat("DTD_Stone_Crest"),
        "stone_terrace": _make_tile_mat("DTD_Stone_Terrace", (0.50, 0.48, 0.43), (0.42, 0.40, 0.36), (0.28, 0.27, 0.24), scale=1.4, w=0.8, h=0.8, rough=0.84),
        "slate": _make_slate_mat("DTD_Slate_Roof"),
        "flat_roof": _make_stone_mat("DTD_Flat_Membrane", (0.42, 0.43, 0.42), (0.30, 0.31, 0.31), scale=9.0, rough=0.90, bump=0.22),
        "stucco": _make_stone_mat("DTD_Stucco_Cream", (0.74, 0.69, 0.59), (0.65, 0.60, 0.50), scale=5.5, rough=0.88, bump=0.18),
        "oak_dark": _make_wood_mat("DTD_Oak_Dark", (0.095, 0.052, 0.028), (0.130, 0.074, 0.040), scale=7.5, rough=0.44, grain_axis="X"),
        "oak_entry": _make_wood_mat("DTD_Oak_Entry", (0.045, 0.022, 0.011), (0.068, 0.034, 0.017), scale=8.0, rough=0.38, grain_axis="Y"),
        "oak_warm": _make_wood_mat("DTD_Oak_Warm", (0.29, 0.175, 0.088), (0.35, 0.220, 0.112), scale=7.5, rough=0.38, grain_axis="Y"),
        "window_frame": _make_solid_mat("DTD_Window_Frame", (0.09, 0.085, 0.08), rough=0.46),
        "window_white": _make_solid_mat("DTD_Window_White", (0.86, 0.84, 0.79), rough=0.45),
        "glass": _make_glass_mat("DTD_Glass_Clear"),
        "glass_frost": _make_frosted_glass("DTD_Glass_Frosted"),
        "copper_dark": _make_solid_mat("DTD_Copper_Dark", (0.16, 0.13, 0.10), rough=0.38, metal=0.75),
        "galv_metal": _make_solid_mat("DTD_Galv_Metal", (0.64, 0.66, 0.68), rough=0.35, metal=0.82),
        "louver_dark": _make_solid_mat("DTD_Louver_Dark", (0.10, 0.11, 0.12), rough=0.55, metal=0.50),
        "brass": _make_solid_mat("DTD_Brass", (0.76, 0.58, 0.24), rough=0.26, metal=0.88),
        "iron": _make_solid_mat("DTD_Iron_Black", (0.07, 0.07, 0.075), rough=0.42, metal=0.80),
        "stainless": _make_solid_mat("DTD_Stainless", (0.56, 0.58, 0.61), rough=0.28, metal=0.90),
        "terracotta": _make_solid_mat("DTD_Clay_Pot", (0.52, 0.22, 0.13), rough=0.78),
        "tile_subway": _make_tile_mat("DTD_Tile_Subway", (0.86, 0.86, 0.84), (0.82, 0.82, 0.80), (0.50, 0.50, 0.48), scale=5.5, w=0.55, h=0.24, rough=0.22),
        # Interior architecture
        "plaster": _make_stone_mat("DTD_Plaster_Warm", (0.88, 0.85, 0.79), (0.83, 0.80, 0.74), scale=4.0, rough=0.85, bump=0.05),
        "plaster_ceil": _make_solid_mat("DTD_Ceiling_Plaster", (0.91, 0.89, 0.85), rough=0.86),
        "wood_floor": _make_wood_plank_floor("DTD_Hardwood_Floor", (0.30, 0.175, 0.088), (0.22, 0.125, 0.062), rough=0.36),
        "foyer_slate": _make_tile_mat("DTD_Foyer_Slate", (0.22, 0.23, 0.24), (0.16, 0.17, 0.18), (0.34, 0.34, 0.33), scale=2.4, w=0.6, h=0.6, rough=0.45),
        "tile_bath": _make_tile_mat("DTD_Tile_Bath", (0.85, 0.84, 0.80), (0.79, 0.78, 0.74), (0.56, 0.55, 0.52), scale=4.8, w=0.4, h=0.4, rough=0.28),
        "tile_kitchen": _make_tile_mat("DTD_Tile_Kitchen", (0.72, 0.71, 0.69), (0.65, 0.64, 0.62), (0.45, 0.45, 0.44), scale=3.6, w=0.45, h=0.45, rough=0.35),
        "carpet_slate": _make_striated_carpet("DTD_Carpet_Slate", (0.24, 0.26, 0.30), (0.18, 0.20, 0.24), scale=26.0),
        "carpet_burgundy": _make_striated_carpet("DTD_Carpet_Burgundy", (0.095, 0.013, 0.018), (0.064, 0.008, 0.012), scale=28.0),
        "carpet_tan": _make_striated_carpet("DTD_Carpet_Tan", (0.52, 0.47, 0.39), (0.45, 0.40, 0.33), scale=28.0),
        "rug_persian": _make_persian_rug_mat("DTD_Persian_Rug"),
        "crest": _make_packed_crest_mat("DTD_Delt_Crest"),
        # Furniture & accents
        "leather_cognac": _make_stone_mat("DTD_Leather_Cognac", (0.32, 0.14, 0.065), (0.24, 0.10, 0.045), scale=8.0, rough=0.42, bump=0.06),
        "leather_dark": _make_stone_mat("DTD_Leather_Dark", (0.11, 0.08, 0.065), (0.08, 0.055, 0.045), scale=8.0, rough=0.40, bump=0.06),
        "fab_purple": _make_solid_mat("DTD_Delt_Purple", (0.20, 0.07, 0.30), rough=0.88),
        "fab_gold": _make_solid_mat("DTD_Delt_Gold", (0.74, 0.56, 0.16), rough=0.82),
        "fab_navy": _make_solid_mat("DTD_Fabric_Navy", (0.08, 0.13, 0.24), rough=0.88),
        "fab_forest": _make_solid_mat("DTD_Fabric_Forest", (0.08, 0.22, 0.12), rough=0.86),
        "fab_cream": _make_solid_mat("DTD_Linen_Cream", (0.88, 0.85, 0.78), rough=0.86),
        "felt_purple": _make_solid_mat("DTD_Pool_Felt_Purple", (0.22, 0.08, 0.34), rough=0.92),
        "pingpong_blue": _make_solid_mat("DTD_PingPong_Blue", (0.06, 0.20, 0.40), rough=0.45),
        "books": _make_books_mat("DTD_Books_Leather"),
        "porcelain": _make_solid_mat("DTD_Porcelain", (0.93, 0.93, 0.92), rough=0.14),
        "mirror": _make_solid_mat("DTD_Mirror", (0.94, 0.96, 0.98), rough=0.02, metal=1.0),
        "screen_dark": _make_solid_mat("DTD_Screen_Dark", (0.04, 0.05, 0.07), rough=0.12),
        "foliage": _make_solid_mat("DTD_Foliage", (0.11, 0.28, 0.09), rough=0.72),
        "lamp_warm": _make_solid_mat("DTD_Lamp_Warm", (1.0, 0.92, 0.74), rough=0.35, emit=14.0, emit_col=(1.0, 0.88, 0.65)),
        "lamp_green": _make_solid_mat("DTD_Banker_Green", (0.018, 0.145, 0.042), rough=0.16, emit=1.1, emit_col=(0.04, 0.30, 0.09)),
        "knob_red": _make_solid_mat("DTD_Range_Knob_Red", (0.48, 0.035, 0.025), rough=0.32),
        "book_red": _make_solid_mat("DTD_Book_Burgundy", (0.24, 0.035, 0.042), rough=0.62),
        "book_navy": _make_solid_mat("DTD_Book_Navy", (0.04, 0.08, 0.18), rough=0.62),
        "book_forest": _make_solid_mat("DTD_Book_Forest", (0.04, 0.15, 0.07), rough=0.62),
        "book_tan": _make_solid_mat("DTD_Book_Tan", (0.34, 0.23, 0.12), rough=0.64),
        "fire_ember": _make_solid_mat("DTD_Fire_Ember", (1.0, 0.36, 0.06), rough=0.60, emit=18.0, emit_col=(1.0, 0.38, 0.06)),
        "exit_green": _make_solid_mat("DTD_Exit_Sign", (0.10, 0.85, 0.28), rough=0.25, emit=8.0, emit_col=(0.10, 0.90, 0.30)),
        "flag_us": _make_flag_us_mat("DTD_Flag_US"),
        "flag_delt": _make_flag_delt_mat("DTD_Flag_Delt"),
    }


# ==============================================================================
# BMESH BANK & GEOMETRY PRIMITIVES
# ==============================================================================
class MeshBank:
    def __init__(self, mats):
        self.mats = mats
        self.groups: dict[tuple[str, str], bmesh.types.BMesh] = {}

    def bm(self, obj_name: str, mat_key: str) -> bmesh.types.BMesh:
        key = (obj_name, mat_key)
        if key not in self.groups:
            self.groups[key] = bmesh.new()
        return self.groups[key]

    def finalize(self, collection, root_obj):
        by_obj: dict[str, list[tuple[str, bmesh.types.BMesh]]] = {}
        for (obj_name, mat_key), bm in self.groups.items():
            if len(bm.verts) == 0:
                bm.free(); continue
            by_obj.setdefault(obj_name, []).append((mat_key, bm))
        created = []
        for obj_name, items in sorted(by_obj.items()):
            mesh = bpy.data.meshes.new(f"{obj_name}_Mesh")
            master_bm = bmesh.new()
            uv_dst = master_bm.loops.layers.uv.new("UVMap")
            for slot_idx, (mat_key, sub_bm) in enumerate(items):
                mesh.materials.append(self.mats[mat_key])
                sub_bm.verts.index_update()
                uv_src = sub_bm.loops.layers.uv.active
                vmap = [master_bm.verts.new(v.co) for v in sub_bm.verts]
                for f in sub_bm.faces:
                    try:
                        nf = master_bm.faces.new([vmap[v.index] for v in f.verts])
                        nf.material_index = slot_idx
                        nf.smooth = f.smooth
                        if uv_src is not None:
                            for l_src, l_dst in zip(f.loops, nf.loops):
                                l_dst[uv_dst].uv = l_src[uv_src].uv
                    except ValueError:
                        pass
                sub_bm.free()
            bmesh.ops.recalc_face_normals(master_bm, faces=master_bm.faces)
            master_bm.to_mesh(mesh)
            master_bm.free()
            mesh.update()
            obj = bpy.data.objects.new(obj_name, mesh)
            obj.parent = root_obj
            collection.objects.link(obj)
            created.append(obj)
        return created


def add_uv_quad(bm, p0, p1, p2, p3):
    """Quad with explicit full-bleed (0,0)-(1,1) UV mapping for crests, artwork & Persian rugs!"""
    uv_layer = bm.loops.layers.uv.verify()
    try:
        f = bm.faces.new([bm.verts.new(p) for p in (p0, p1, p2, p3)])
        for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv
    except ValueError:
        pass


def add_box(bm, x0, x1, y0, y1, z0, z1):
    if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
        return
    vs = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass


def add_quad(bm, p0, p1, p2, p3, smooth=False):
    try:
        f = bm.faces.new([bm.verts.new(p) for p in (p0, p1, p2, p3)])
        f.smooth = smooth
    except ValueError:
        pass


def add_poly(bm, pts, smooth=False):
    if len(pts) < 3:
        return
    try:
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        f.smooth = smooth
    except ValueError:
        pass


def add_sphere(bm, cx, cy, cz, radius=0.03, segs=12, rings=8):
    """Smooth UV sphere primitive (e.g. billiard balls, finial orbs)."""
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius,
                                    matrix=Matrix.Translation((cx, cy, cz)))
    for v in ret["verts"]:
        for f in v.link_faces:
            f.smooth = True


def add_cyl(bm, cx, cy, z0, z1, r0, r1=None, segs=16, smooth=True):
    if r1 is None:
        r1 = r0
    if z1 <= z0 + 1e-5:
        return
    bot = [bm.verts.new((cx + r0 * math.cos(2 * math.pi * i / segs), cy + r0 * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
    top = [bm.verts.new((cx + r1 * math.cos(2 * math.pi * i / segs), cy + r1 * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.smooth = smooth
        except ValueError:
            pass
    try:
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
    except ValueError:
        pass


def add_rod(bm, p0, p1, r=0.018, segs=10):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return
    z = dv.normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.92 else Vector((1, 0, 0))
    x = up.cross(z).normalized()
    y = z.cross(x).normalized()
    ring0 = [bm.verts.new(v0 + (x * math.cos(2 * math.pi * i / segs) + y * math.sin(2 * math.pi * i / segs)) * r) for i in range(segs)]
    ring1 = [bm.verts.new(v1 + (x * math.cos(2 * math.pi * i / segs) + y * math.sin(2 * math.pi * i / segs)) * r) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.smooth = True
        except ValueError:
            pass
    try:
        bm.faces.new(list(reversed(ring0)))
        bm.faces.new(ring1)
    except ValueError:
        pass


def add_local_box(bm, origin, t, n, u0, u1, z0, z1, d0, d1):
    """Box in local 2D frame (origin, tangent t, outward normal n)."""
    ox, oy = origin
    tx, ty = t
    nx, ny = n
    def P(u, d, z):
        return (ox + tx * u + nx * d, oy + ty * u + ny * d, z)
    vs = [bm.verts.new(P(u, d, z)) for z in (z0, z1) for (u, d) in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass


# ==============================================================================
# PUNCHED TUDOR REVIVAL EXTERIOR WALLS & MULTI-STYLE WINDOWS / ARCHES
# ==============================================================================
def add_tudor_wall(bank, origin, tangent, outward, length, z0, z1, openings,
                   brick_mat="brick", int_mat="plaster",
                   trim_out_start=0.0, trim_out_end=0.0,
                   inset_in_start=0.32, inset_in_end=0.32,
                   add_plinth=True, wood_wainscot_floors=()):
    """Punched brick exterior wall with ZERO corner Z-fighting, ZERO interior brick leaks & detailed 3D recessed Tudor windows.
    Each opening is (s0, s1, oz0, oz1, style):
      styles: 'casement_2', 'casement_3', 'casement_4_stone', 'arch_round', 'door_arch', 'door_side', 'frosted_bath'
    """
    bm_br = bank.bm("Ext_Brick", brick_mat)
    bm_st = bank.bm("Ext_Limestone", "limestone")
    bm_fr = bank.bm("Ext_WinFrames", "window_frame")
    bm_gl = bank.bm("Ext_Glass", "glass")
    bm_gf = bank.bm("Ext_Glass", "glass_frost")
    bm_in = bank.bm("Int_Walls", int_mat)
    bm_wd = bank.bm("Int_WoodTrim", "oak_dark")
    bm_dr = bank.bm("Ext_Doors", "oak_entry")
    bm_ir = bank.bm("Ext_Hardware", "iron")
    bm_bs = bank.bm("Ext_Hardware", "brass")

    # Build horizontal grid slices for clean punched openings
    zs = sorted(set([z0, z1] + [z for _, _, a, b, _ in openings for z in (a, b) if z0 < z < z1]))
    ss = sorted(set([0.0, length] + [s for a, b, _, _, _ in openings for s in (a, b) if 0.0 < s < length]))

    def is_open(sm, zm):
        for s0, s1, oz0, oz1, _ in openings:
            if s0 < sm < s1 and oz0 < zm < oz1:
                return True
        return False

    t_br = WALL_T - 0.04   # 0.32 m outer brick
    for iz in range(len(zs) - 1):
        za, zb = zs[iz], zs[iz + 1]
        zm = 0.5 * (za + zb)
        for is_ in range(len(ss) - 1):
            sa, sb = ss[is_], ss[is_ + 1]
            sm = 0.5 * (sa + sb)
            if not is_open(sm, zm):
                # Outer brick shell (strictly butt-jointed at corners via trim_out_start/end -> ZERO Z-fighting!)
                oa = max(sa, trim_out_start)
                ob = min(sb, length - trim_out_end)
                if ob > oa + 0.005:
                    add_local_box(bm_br, origin, tangent, outward, oa, ob, za, zb, -t_br, 0.0)
                # Inner drywall/plaster (meets cleanly at interior corner -> ZERO brick leaks!)
                ia = max(sa, inset_in_start)
                ib = min(sb, length - inset_in_end)
                if ib > ia + 0.005:
                    add_local_box(bm_in, origin, tangent, outward, ia, ib, za, zb, -WALL_T, -t_br)

    # Exposed brick + limestone water-table plinth along grade (Z=0..0.60, inset 12mm at ends -> ZERO SAT overlaps!)
    if add_plinth and z0 <= 0.05:
        door_spans = sorted((s0 - 0.10, s1 + 0.10) for s0, s1, oz0, oz1, st in openings if "door" in st and oz0 < 0.85)
        cur = trim_out_start + 0.012
        s_end = length - trim_out_end - 0.012
        for d0, d1 in door_spans + [(s_end, s_end)]:
            seg_b = min(d0, s_end)
            if seg_b > cur + 0.05:
                add_local_box(bm_br, origin, tangent, outward, cur, seg_b, 0.0, Z_PLINTH - 0.08, 0.008, 0.046)
                add_local_box(bm_st, origin, tangent, outward, cur + 0.008, seg_b - 0.008, Z_PLINTH - 0.072, Z_PLINTH + 0.045, 0.016, 0.078)
            cur = max(cur, d1)

    # Optional interior dark-oak wainscoting along social floor interior face (offset 12mm clear of wall/sill planes!)
    for (wz0, wz1) in wood_wainscot_floors:
        if wz1 <= z0 or wz0 >= z1:
            continue
        wa, wb = max(wz0 + 0.022, z0 + 0.022), min(wz1, z1 - 0.02)
        for is_ in range(len(ss) - 1):
            sa, sb = ss[is_], ss[is_ + 1]
            ia, ib = max(sa, inset_in_start) + 0.014, min(sb, length - inset_in_end) - 0.014
            if ib > ia + 0.02 and not is_open(0.5 * (sa + sb), 0.5 * (wa + wb)):
                add_local_box(bm_wd, origin, tangent, outward, ia, ib, wa, wb - 0.055, -WALL_T - 0.024, -WALL_T - 0.008)
                add_local_box(bm_wd, origin, tangent, outward, ia, ib, wb - 0.052, wb + 0.018, -WALL_T - 0.046, -WALL_T - 0.008)

    # Detailed 3D Tudor openings (recessed stone sills/lintels, casement mullions, arches, doors)
    for (s0, s1, oz0, oz1, style) in openings:
        w = s1 - s0
        h = oz1 - oz0
        sc = 0.5 * (s0 + s1)
        # Interior oak window casing + deep reveal liner (offset 14mm from wall slice planes -> ZERO SAT overlaps & ZERO bathroom window gap!)
        if "door" not in style:
            add_local_box(bm_wd, origin, tangent, outward, s0 - 0.07, s1 + 0.07, oz0 - 0.055, oz0 + 0.014, -WALL_T - 0.055, -0.195)
            add_local_box(bm_wd, origin, tangent, outward, s0 - 0.065, s0 + 0.014, oz0 + 0.016, oz1 - 0.016, -WALL_T - 0.026, -0.195)
            add_local_box(bm_wd, origin, tangent, outward, s1 - 0.014, s1 + 0.065, oz0 + 0.016, oz1 - 0.016, -WALL_T - 0.026, -0.195)
            add_local_box(bm_wd, origin, tangent, outward, s0 - 0.065, s1 + 0.065, oz1 - 0.014, oz1 + 0.055, -WALL_T - 0.026, -0.195)

        if style == "arch_round":
            # 1928 Great Room semicircular round-arched Tudor window (smooth continuous masonry arch matching 1961 Cover!)
            r_in = w * 0.5
            z_spr = oz1 - r_in
            # Projecting cream limestone sill + clean flush impost blocks
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.10, s1 + 0.10, oz0 - 0.12, oz0 - 0.012, -0.22, 0.075)
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.045, s0 + 0.01, z_spr - 0.055, z_spr + 0.015, -0.18, 0.048)
            add_local_box(bm_st, origin, tangent, outward, s1 - 0.01, s1 + 0.045, z_spr - 0.055, z_spr + 0.015, -0.18, 0.048)
            # Semicircular brick arch + symmetric spandrel corner infills (midpoint cosine -> ZERO jagged step!)
            n_seg = 16
            r_out = r_in + 0.19
            for k in range(n_seg):
                a0 = math.pi * k / n_seg
                a1 = math.pi * (k + 1) / n_seg
                c0, s0_ = math.cos(a0), math.sin(a0)
                c1, s1_ = math.cos(a1), math.sin(a1)
                ux = s1 if (c0 + c1) >= 0.0 else s0
                def Pt(su, d, zz):
                    return (origin[0] + tangent[0] * su + outward[0] * d, origin[1] + tangent[1] * su + outward[1] * d, zz)
                if z_spr + r_in * min(s0_, s1_) < oz1 - 0.002:
                    add_poly(bm_br, [Pt(sc + r_in * c0, 0.0, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.0, z_spr + r_in * s1_), Pt(ux, 0.0, oz1)])
                    add_poly(bm_br, [Pt(ux, -t_br, oz1), Pt(sc + r_in * c1, -t_br, z_spr + r_in * s1_), Pt(sc + r_in * c0, -t_br, z_spr + r_in * s0_)])
                # Continuous moulded Tudor red-brick arch ring
                add_quad(bm_br, Pt(sc + r_in * c0, 0.042, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.042, z_spr + r_in * s1_),
                         Pt(sc + r_out * c1, 0.042, z_spr + r_out * s1_), Pt(sc + r_out * c0, 0.042, z_spr + r_out * s0_))
                add_quad(bm_br, Pt(sc + r_out * c0, 0.042, z_spr + r_out * s0_), Pt(sc + r_out * c1, 0.042, z_spr + r_out * s1_),
                         Pt(sc + r_out * c1, 0.008, z_spr + r_out * s1_), Pt(sc + r_out * c0, 0.008, z_spr + r_out * s0_))
                add_quad(bm_br, Pt(sc + r_in * c1, -0.18, z_spr + r_in * s1_), Pt(sc + r_in * c0, -0.18, z_spr + r_in * s0_),
                         Pt(sc + r_in * c0, 0.042, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.042, z_spr + r_in * s1_))
            # Subtle flush Indiana limestone crown keystone (no tall white spike!)
            add_local_box(bm_st, origin, tangent, outward, sc - 0.08, sc + 0.08, oz1 - 0.015, oz1 + 0.145, -0.10, 0.055)
            # Dark bronze/iron casement frame + mullion + transom + clear glass (offset 8mm from wall slices -> ZERO SAT overlaps!)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.008, s0 + 0.06, oz0 + 0.008, z_spr, -0.20, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s1 - 0.06, s1 - 0.008, oz0 + 0.008, z_spr, -0.20, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.008, s1 - 0.008, oz0 + 0.008, oz0 + 0.06, -0.20, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.008, s1 - 0.008, z_spr - 0.03, z_spr + 0.03, -0.20, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, sc - 0.024, sc + 0.024, oz0 + 0.06, oz1 - 0.04, -0.19, -0.13)
            for fm in (0.35, 0.65):
                zm_ = oz0 + (z_spr - oz0) * fm
                add_local_box(bm_fr, origin, tangent, outward, s0 + 0.06, s1 - 0.06, zm_ - 0.014, zm_ + 0.014, -0.175, -0.145)
            add_local_box(bm_gl, origin, tangent, outward, s0 + 0.06, s1 - 0.06, oz0 + 0.06, z_spr - 0.03, -0.165, -0.155)
            pts_f = [(origin[0] + tangent[0] * (sc + (r_in - 0.04) * math.cos(math.pi * k / 12)) + outward[0] * (-0.16),
                      origin[1] + tangent[1] * (sc + (r_in - 0.04) * math.cos(math.pi * k / 12)) + outward[1] * (-0.16),
                      z_spr + (r_in - 0.04) * math.sin(math.pi * k / 12)) for k in range(13)]
            add_poly(bm_gl, pts_f)

        elif style == "casement_4_stone":
            # Iconic 4-light 2F North Cross-Gable limestone-framed window band (1961 Cover & Snowy photo!)
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.24, s1 + 0.24, oz0 - 0.14, oz0 - 0.012, -0.22, 0.08)
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.24, s1 + 0.24, oz1 + 0.012, oz1 + 0.24, -0.22, 0.08)
            for qz in range(4):
                za_q = oz0 + 0.012 + qz * ((h - 0.024) / 4.0)
                zb_q = za_q + (h - 0.024) / 4.0 - 0.022
                qw = 0.24 if qz % 2 == 0 else 0.16
                add_local_box(bm_st, origin, tangent, outward, s0 - qw, s0 - 0.012, za_q, zb_q, 0.008, 0.06)
                add_local_box(bm_st, origin, tangent, outward, s1 + 0.012, s1 + qw, za_q, zb_q, 0.008, 0.06)
            for m_i in (1, 2, 3):
                sm_ = s0 + w * m_i / 4.0
                add_local_box(bm_st, origin, tangent, outward, sm_ - 0.11, sm_ + 0.11, oz0 - 0.010, oz1 + 0.010, -0.24, 0.06)
            for l_i in range(4):
                la = s0 + w * l_i / 4.0 + (0.015 if l_i == 0 else 0.112)
                lb = s0 + w * (l_i + 1) / 4.0 - (0.015 if l_i == 3 else 0.112)
                add_local_box(bm_fr, origin, tangent, outward, la, lb, oz0 + 0.012, oz0 + 0.075, -0.20, -0.13)
                add_local_box(bm_fr, origin, tangent, outward, la, lb, oz1 - 0.075, oz1 - 0.012, -0.20, -0.13)
                add_local_box(bm_fr, origin, tangent, outward, la, lb, oz0 + h * 0.52, oz0 + h * 0.55, -0.19, -0.14)
                add_local_box(bm_gl, origin, tangent, outward, la + 0.02, lb - 0.02, oz0 + 0.076, oz1 - 0.076, -0.17, -0.16)

        elif style in ("casement_2", "casement_3", "frosted_bath"):
            # Classic Tudor limestone-trimmed rectangular casement window (offset >=12mm from wall planes -> ZERO SAT overlaps!)
            n_lights = 3 if style == "casement_3" else 2
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.105, s1 + 0.105, oz0 - 0.12, oz0 - 0.012, -0.22, 0.07)
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.105, s1 + 0.105, oz1 + 0.012, oz1 + 0.18, -0.22, 0.06)
            if n_lights == 3:
                for qz in range(3):
                    za_q = oz0 + 0.012 + qz * ((h - 0.024) / 3.0)
                    qw = 0.16 if qz % 2 == 0 else 0.10
                    add_local_box(bm_st, origin, tangent, outward, s0 - qw, s0 - 0.012, za_q, za_q + (h - 0.024) / 3.0 - 0.022, 0.008, 0.05)
                    add_local_box(bm_st, origin, tangent, outward, s1 + 0.012, s1 + qw, za_q, za_q + (h - 0.024) / 3.0 - 0.022, 0.008, 0.05)
            # Outer perimeter frame (offset 8mm inside opening -> ZERO SAT overlap w/ brick/plaster!)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.008, s0 + 0.058, oz0 + 0.008, oz1 - 0.008, -0.21, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s1 - 0.058, s1 - 0.008, oz0 + 0.008, oz1 - 0.008, -0.21, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.059, s1 - 0.059, oz0 + 0.008, oz0 + 0.058, -0.21, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.059, s1 - 0.059, oz1 - 0.058, oz1 - 0.008, -0.21, -0.12)
            for m_i in range(1, n_lights):
                sm_ = s0 + w * m_i / n_lights
                add_local_box(bm_fr, origin, tangent, outward, sm_ - 0.028, sm_ + 0.028, oz0 + 0.059, oz1 - 0.059, -0.20, -0.12)
            for fm in (0.36, 0.68):
                zm_ = oz0 + h * fm
                add_local_box(bm_fr, origin, tangent, outward, s0 + 0.059, s1 - 0.059, zm_ - 0.014, zm_ + 0.014, -0.18, -0.145)
            g_bm = bm_gf if style == "frosted_bath" else bm_gl
            add_local_box(g_bm, origin, tangent, outward, s0 + 0.06, s1 - 0.06, oz0 + 0.06, oz1 - 0.06, -0.168, -0.158)

        elif style == "door_arch":
            # Iconic 1928 Broad Cream Indiana Limestone Round-Arched Main Entrance Portal (1961 Cover & Snowy photo!)
            r_in = w * 0.5
            z_spr = oz1 - r_in
            r_out = r_in + 0.44
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.44, s0 - 0.012, oz0 - 0.01, z_spr, 0.008, 0.14)
            add_local_box(bm_st, origin, tangent, outward, s1 + 0.012, s1 + 0.44, oz0 - 0.01, z_spr, 0.008, 0.14)
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.012, s0 + 0.02, oz0 - 0.01, z_spr, -0.34, 0.14)
            add_local_box(bm_st, origin, tangent, outward, s1 - 0.02, s1 + 0.012, oz0 - 0.01, z_spr, -0.34, 0.14)
            for qz in range(4):
                za_q = oz0 + qz * ((z_spr - oz0) / 4.0)
                zb_q = za_q + (z_spr - oz0) / 4.0 - 0.03
                ext = 0.56 if qz % 2 == 0 else 0.46
                add_local_box(bm_st, origin, tangent, outward, s0 - ext, s0 - 0.442, za_q, zb_q, 0.008, 0.155)
                add_local_box(bm_st, origin, tangent, outward, s1 + 0.442, s1 + ext, za_q, zb_q, 0.008, 0.155)
            n_seg = 18
            def Pt(su, d, zz):
                return (origin[0] + tangent[0] * su + outward[0] * d, origin[1] + tangent[1] * su + outward[1] * d, zz)
            for k in range(n_seg):
                a0 = math.pi * k / n_seg
                a1 = math.pi * (k + 1) / n_seg
                c0, s0_ = math.cos(a0), math.sin(a0)
                c1, s1_ = math.cos(a1), math.sin(a1)
                add_quad(bm_st, Pt(sc + r_in * c0, 0.14, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.14, z_spr + r_in * s1_),
                         Pt(sc + r_out * c1, 0.14, z_spr + r_out * s1_), Pt(sc + r_out * c0, 0.14, z_spr + r_out * s0_))
                add_quad(bm_st, Pt(sc + r_in * c1, -0.34, z_spr + r_in * s1_), Pt(sc + r_in * c0, -0.34, z_spr + r_in * s0_),
                         Pt(sc + r_in * c0, 0.14, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.14, z_spr + r_in * s1_), smooth=True)
                add_quad(bm_st, Pt(sc + r_out * c0, 0.14, z_spr + r_out * s0_), Pt(sc + r_out * c1, 0.14, z_spr + r_out * s1_),
                         Pt(sc + r_out * c1, 0.008, z_spr + r_out * s1_), Pt(sc + r_out * c0, 0.008, z_spr + r_out * s0_), smooth=True)
                ux = s1 if (c0 + c1) >= 0.0 else s0
                if z_spr + r_in * min(s0_, s1_) < oz1 - 0.002:
                    add_poly(bm_br, [Pt(sc + r_in * c0, 0.0, z_spr + r_in * s0_), Pt(sc + r_in * c1, 0.0, z_spr + r_in * s1_), Pt(ux, 0.0, oz1)])
                    add_poly(bm_br, [Pt(ux, -t_br, oz1), Pt(sc + r_in * c1, -t_br, z_spr + r_in * s1_), Pt(sc + r_in * c0, -t_br, z_spr + r_in * s0_)])
            # Carved Indiana limestone coat-of-arms plaque directly above arch w/ UV bas-relief Delt Shield!
            add_local_box(bm_st, origin, tangent, outward, sc - 0.56, sc + 0.56, oz1 + 0.52, oz1 + 1.48, 0.008, 0.12)
            add_local_box(bm_st, origin, tangent, outward, sc - 0.44, sc + 0.44, oz1 + 0.64, oz1 + 1.36, 0.122, 0.16)
            bm_sc_pl = bank.bm("Ext_StoneCrest", "stone_crest")
            add_uv_quad(bm_sc_pl, Pt(sc - 0.42, 0.168, oz1 + 0.66), Pt(sc + 0.42, 0.168, oz1 + 0.66),
                        Pt(sc + 0.42, 0.168, oz1 + 1.34), Pt(sc - 0.42, 0.168, oz1 + 1.34))
            # Deeply recessed dark-espresso paneled Tudor double doors w/ TRUE punched leaded-glass upper vision lights!
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.02, s1 - 0.02, z_spr - 0.04, z_spr + 0.05, -0.34, -0.24)
            add_local_box(bm_ir, origin, tangent, outward, sc - 0.018, sc + 0.018, oz0 + 0.01, z_spr - 0.04, -0.33, -0.245)
            for side_s, da, db in ((-1, s0 + 0.04, sc - 0.022), (1, sc + 0.022, s1 - 0.04)):
                dm = 0.5 * (da + db)
                # Bottom solid panel rail + lock rail + top rail + left/right stiles (true cutout for glazed vision light!)
                add_local_box(bm_dr, origin, tangent, outward, da, db, oz0 + 0.01, oz0 + 1.05, -0.33, -0.255)
                add_local_box(bm_dr, origin, tangent, outward, da, da + 0.14, oz0 + 1.05, z_spr - 0.04, -0.33, -0.255)
                add_local_box(bm_dr, origin, tangent, outward, db - 0.14, db, oz0 + 1.05, z_spr - 0.04, -0.33, -0.255)
                add_local_box(bm_dr, origin, tangent, outward, da + 0.14, db - 0.14, z_spr - 0.20, z_spr - 0.04, -0.33, -0.255)
                # Raised moulded lower Tudor oak panel relief (outer bevel molding!)
                add_local_box(bm_dr, origin, tangent, outward, da + 0.12, db - 0.12, oz0 + 0.16, oz0 + 0.90, -0.255, -0.232)
                # True punched upper leaded-glass vision pane w/ dark-bronze 4-pane muntin cross!
                va, vb = da + 0.14, db - 0.14
                vza, vzb = oz0 + 1.05, z_spr - 0.20
                add_local_box(bm_gl, origin, tangent, outward, va + 0.01, vb - 0.01, vza + 0.01, vzb - 0.01, -0.295, -0.285)
                add_local_box(bm_fr, origin, tangent, outward, dm - 0.012, dm + 0.012, vza, vzb, -0.305, -0.275)
                add_local_box(bm_fr, origin, tangent, outward, va, vb, 0.5 * (vza + vzb) - 0.012, 0.5 * (vza + vzb) + 0.012, -0.305, -0.275)
            # Wrought-iron Tudor strap hinges & ornate brass pull handles (strictly outboard of raised panel -0.232 -> ZERO SAT overlap!)
            for hz in (oz0 + 0.42, oz0 + 1.48):
                add_local_box(bm_ir, origin, tangent, outward, s0 + 0.05, s0 + 0.48, hz - 0.025, hz + 0.025, -0.228, -0.208)
                add_local_box(bm_ir, origin, tangent, outward, s1 - 0.48, s1 - 0.05, hz - 0.025, hz + 0.025, -0.228, -0.208)
            add_local_box(bm_bs, origin, tangent, outward, sc - 0.12, sc - 0.07, oz0 + 0.92, oz0 + 1.12, -0.228, -0.185)
            add_local_box(bm_bs, origin, tangent, outward, sc + 0.07, sc + 0.12, oz0 + 0.92, oz0 + 1.12, -0.228, -0.185)
            # Semicircular leaded fanlight transom above door
            pts_f = [Pt(sc + (r_in - 0.04) * math.cos(math.pi * k / 14), -0.29, z_spr + (r_in - 0.04) * math.sin(math.pi * k / 14)) for k in range(15)]
            add_poly(bm_gl, pts_f)
            for rad_a in (30, 60, 90, 120, 150):
                ar = math.radians(rad_a)
                add_rod(bm_fr, Pt(sc, -0.28, z_spr + 0.02),
                        Pt(sc + (r_in - 0.03) * math.cos(ar), -0.28, z_spr + (r_in - 0.03) * math.sin(ar)), r=0.016, segs=6)
            # Twin warm glowing Tudor wrought-iron wall lanterns flanking the portal!
            bm_em = bank.bm("Ext_LanternGlow", "lamp_warm")
            for sx in (s0 - 0.68, s1 + 0.68):
                add_local_box(bm_ir, origin, tangent, outward, sx - 0.07, sx + 0.07, oz0 + 2.02, oz0 + 2.16, 0.008, 0.25)
                add_local_box(bm_ir, origin, tangent, outward, sx - 0.06, sx + 0.06, oz0 + 1.62, oz0 + 1.72, 0.008, 0.23)
                add_local_box(bm_ir, origin, tangent, outward, sx - 0.03, sx + 0.03, oz0 + 1.72, oz0 + 2.02, 0.008, 0.06)
                add_local_box(bm_em, origin, tangent, outward, sx - 0.055, sx + 0.055, oz0 + 1.725, oz0 + 2.015, 0.062, 0.22)
            # 4 broad Indiana limestone steps rising cleanly from grade (d=0.018 clear of plinth 0.008 -> ZERO SAT overlaps!)
            for st_i in range(4):
                sz0 = st_i * (Z_FL_1 / 4.0)
                sz1 = (st_i + 1) * (Z_FL_1 / 4.0)
                sd1 = 1.65 - st_i * 0.36
                add_local_box(bm_st, origin, tangent, outward, s0 - 0.55, s1 + 0.55, sz0, sz1, 0.018, sd1)
            for side in (s0 - 0.45, s1 + 0.45):
                add_rod(bm_ir, Pt(side, 1.50, 0.15), Pt(side, 1.50, 1.05), r=0.022)
                add_rod(bm_ir, Pt(side, 0.16, 0.60), Pt(side, 0.16, 1.48), r=0.022)
                add_rod(bm_ir, Pt(side, 1.50, 1.05), Pt(side, 0.16, 1.48), r=0.022)

        elif style == "door_side":
            add_local_box(bm_st, origin, tangent, outward, s0 - 0.12, s1 + 0.12, oz1 + 0.012, oz1 + 0.18, -0.22, 0.06)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.008, s0 + 0.07, oz0 + 0.008, oz1 - 0.008, -0.24, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s1 - 0.07, s1 - 0.008, oz0 + 0.008, oz1 - 0.008, -0.24, -0.12)
            add_local_box(bm_fr, origin, tangent, outward, s0 + 0.071, s1 - 0.071, oz1 - 0.07, oz1 - 0.008, -0.24, -0.12)
            add_local_box(bm_dr, origin, tangent, outward, s0 + 0.072, s1 - 0.072, oz0 + 0.01, oz0 + 1.05, -0.22, -0.16)
            add_local_box(bm_dr, origin, tangent, outward, s0 + 0.072, s0 + 0.22, oz0 + 1.05, oz1 - 0.072, -0.22, -0.16)
            add_local_box(bm_dr, origin, tangent, outward, s1 - 0.22, s1 - 0.072, oz0 + 1.05, oz1 - 0.072, -0.22, -0.16)
            add_local_box(bm_dr, origin, tangent, outward, s0 + 0.22, s1 - 0.22, oz1 - 0.22, oz1 - 0.072, -0.22, -0.16)
            add_local_box(bm_gl, origin, tangent, outward, s0 + 0.22, s1 - 0.22, oz0 + 1.05, oz1 - 0.22, -0.195, -0.185)
            add_local_box(bm_bs, origin, tangent, outward, s1 - 0.20, s1 - 0.12, oz0 + 0.94, oz0 + 1.06, -0.156, -0.11)
            for st_i in range(4):
                add_local_box(bm_st, origin, tangent, outward, s0 - 0.25, s1 + 0.25, st_i * 0.15, (st_i + 1) * 0.15, 0.018, 1.20 - st_i * 0.28)


# ==============================================================================
# DORMERS, GABLE TRIANGLES, HALF-TIMBERING, CHIMNEYS & STEEP TUDOR SLATE ROOFS
# ==============================================================================
def add_gable_triangle_wall(bank, x_or_y, span0, span1, z_eave, z_ridge, axis="X", outward_sign=-1.0,
                            mat="brick", win_span=None, win_z=None, half_timber=False):
    """Punched steep Tudor gable triangle (brick or half-timbered stucco) with limestone verge coping & kneelers."""
    bm_m = bank.bm("Ext_Brick" if mat != "stucco" else "Ext_Stucco", mat)
    bm_st = bank.bm("Ext_Limestone", "limestone")
    bm_in = bank.bm("Int_Walls", "plaster")
    bm_fr = bank.bm("Ext_WinFrames", "window_frame")
    bm_gl = bank.bm("Ext_Glass", "glass")
    bm_ok = bank.bm("Ext_HalfTimber", "oak_dark")

    mid = 0.5 * (span0 + span1)
    half_w = 0.5 * (span1 - span0)
    slope = (z_ridge - z_eave) / half_w
    t_out = 0.30
    d_in = -outward_sign * t_out

    def P(s, d, z):
        if axis == "X":
            return (x_or_y + d, s, z)
        return (s, x_or_y + d, z)

    def z_roof_at(s):
        return z_ridge - abs(s - mid) * slope

    # Build clean horizontal band + optional window cutout so attic windows open directly into 3F rooms!
    if win_span and win_z:
        ws0, ws1 = win_span
        wz0, wz1 = win_z
        # Lower strip below window (z_eave .. wz0)
        if wz0 > z_eave + 0.02:
            sa0 = mid - (z_ridge - wz0) / slope
            sb0 = mid + (z_ridge - wz0) / slope
            for face_d, b_use, rev in ((0.0, bm_m, outward_sign < 0), (d_in, bm_in, outward_sign > 0)):
                pts = [P(span0, face_d, z_eave), P(span1, face_d, z_eave), P(sb0, face_d, wz0), P(sa0, face_d, wz0)]
                add_poly(b_use, list(reversed(pts)) if rev else pts)
        # Left & right cheeks flanking window (wz0 .. wz1)
        sa0 = mid - (z_ridge - wz0) / slope
        sa1 = mid - (z_ridge - wz1) / slope
        sb0 = mid + (z_ridge - wz0) / slope
        sb1 = mid + (z_ridge - wz1) / slope
        for face_d, b_use, rev in ((0.0, bm_m, outward_sign < 0), (d_in, bm_in, outward_sign > 0)):
            pL = [P(sa0, face_d, wz0), P(ws0, face_d, wz0), P(ws0, face_d, wz1), P(sa1, face_d, wz1)]
            pR = [P(ws1, face_d, wz0), P(sb0, face_d, wz0), P(sb1, face_d, wz1), P(ws1, face_d, wz1)]
            add_poly(b_use, list(reversed(pL)) if rev else pL)
            add_poly(b_use, list(reversed(pR)) if rev else pR)
            # Upper apex triangle above window (wz1 .. z_ridge)
            pT = [P(sa1, face_d, wz1), P(sb1, face_d, wz1), P(mid, face_d, z_ridge)]
            add_poly(b_use, list(reversed(pT)) if rev else pT)
        # Window jamb/sill/head reveals & casement mullions (offset 10mm from wall slice planes -> ZERO SAT overlaps!)
        s_a, s_b = ws0 + 0.010, ws1 - 0.010
        z_a, z_b = wz0 + 0.010, wz1 - 0.010
        for (ja, jb, zja, zjb) in ((s_a, s_a + 0.055, z_a, z_b), (s_b - 0.055, s_b, z_a, z_b),
                                   (s_a + 0.056, s_b - 0.056, z_a, z_a + 0.055), (s_a + 0.056, s_b - 0.056, z_b - 0.055, z_b)):
            if axis == "X":
                x0_, x1_ = min(x_or_y, x_or_y + d_in), max(x_or_y, x_or_y + d_in)
                add_box(bm_fr, x0_ + 0.06, x1_ - 0.06, ja, jb, zja, zjb)
            else:
                y0_, y1_ = min(x_or_y, x_or_y + d_in), max(x_or_y, x_or_y + d_in)
                add_box(bm_fr, ja, jb, y0_ + 0.06, y1_ - 0.06, zja, zjb)
        # Limestone sill & lintel + center mullion + glass
        if axis == "X":
            x_out = x_or_y + outward_sign * 0.06
            x_in_s = x_or_y - outward_sign * 0.22
            xa, xb = min(x_out, x_in_s), max(x_out, x_in_s)
            add_box(bm_st, xa, xb, ws0 - 0.10, ws1 + 0.10, wz0 - 0.11, wz0 - 0.012)
            add_box(bm_st, xa, xb, ws0 - 0.10, ws1 + 0.10, wz1 + 0.012, wz1 + 0.14)
            xm = x_or_y - outward_sign * 0.15
            add_box(bm_fr, xm - 0.028, xm + 0.028, 0.5 * (ws0 + ws1) - 0.026, 0.5 * (ws0 + ws1) + 0.026, z_a + 0.056, z_b - 0.056)
            add_box(bm_gl, xm - 0.008, xm + 0.008, s_a + 0.056, s_b - 0.056, z_a + 0.056, z_b - 0.056)
        else:
            y_out = x_or_y + outward_sign * 0.06
            y_in_s = x_or_y - outward_sign * 0.22
            ya, yb = min(y_out, y_in_s), max(y_out, y_in_s)
            add_box(bm_st, ws0 - 0.10, ws1 + 0.10, ya, yb, wz0 - 0.11, wz0 - 0.012)
            add_box(bm_st, ws0 - 0.10, ws1 + 0.10, ya, yb, wz1 + 0.012, wz1 + 0.14)
            ym = x_or_y - outward_sign * 0.15
            add_box(bm_fr, 0.5 * (ws0 + ws1) - 0.026, 0.5 * (ws0 + ws1) + 0.026, ym - 0.028, ym + 0.028, z_a + 0.056, z_b - 0.056)
            add_box(bm_gl, s_a + 0.056, s_b - 0.056, ym - 0.008, ym + 0.008, z_a + 0.056, z_b - 0.056)
    else:
        for face_d, b_use, rev in ((0.0, bm_m, outward_sign < 0), (d_in, bm_in, outward_sign > 0)):
            pts = [P(span0, face_d, z_eave), P(span1, face_d, z_eave), P(mid, face_d, z_ridge)]
            add_poly(b_use, list(reversed(pts)) if rev else pts)

    # Classic Tudor dark-oak half-timbering on South Gable End (strictly clear of win_span so window is 100% unobstructed!)
    if half_timber:
        d_ht0 = outward_sign * 0.005
        d_ht1 = outward_sign * 0.058
        da, db = min(d_ht0, d_ht1), max(d_ht0, d_ht1)
        ws0, ws1 = win_span if win_span else (-1e9, -1e9)
        wz0, wz1 = win_z if win_z else (-1e9, -1e9)
        for zh in (z_eave + 0.05, z_eave + 2.35, z_eave + 4.45):
            sa_h = mid - (z_ridge - zh) / slope
            sb_h = mid + (z_ridge - zh) / slope
            if axis == "Y":
                add_box(bm_ok, sa_h + 0.06, sb_h - 0.06, x_or_y + da, x_or_y + db, zh - 0.09, zh + 0.09)
        n_studs = 9
        for k in range(1, n_studs):
            s_st = span0 + (span1 - span0) * k / n_studs
            zt_st = z_roof_at(s_st) - 0.14
            if zt_st > z_eave + 0.35 and axis == "Y":
                if ws0 - 0.14 <= s_st <= ws1 + 0.14:
                    # Break vertical stud cleanly above & below window!
                    if wz0 > z_eave + 0.25:
                        add_box(bm_ok, s_st - 0.075, s_st + 0.075, x_or_y + da, x_or_y + db, z_eave + 0.05, wz0 - 0.12)
                    if zt_st > wz1 + 0.25:
                        add_box(bm_ok, s_st - 0.075, s_st + 0.075, x_or_y + da, x_or_y + db, wz1 + 0.15, zt_st)
                else:
                    add_box(bm_ok, s_st - 0.075, s_st + 0.075, x_or_y + da, x_or_y + db, z_eave + 0.05, zt_st)
        # Diagonal decorative Tudor braces in upper gable bays (strictly above window!)
        for side in (-1.0, 1.0):
            p0 = P(mid + side * 0.95, outward_sign * 0.035, z_eave + 2.40)
            p1 = P(mid + side * 2.05, outward_sign * 0.035, min(z_eave + 4.25, z_roof_at(mid + side * 2.05) - 0.25))
            if p1[2] > p0[2] + 0.35:
                add_rod(bm_ok, p0, p1, r=0.072, segs=6)

    # Solid 3D stepped Indiana limestone gable parapet verge coping capping masonry gable wall cleanly ABOVE slate edge!
    d_c_out = outward_sign * 0.075
    d_c_in = -outward_sign * 0.305
    for side in (-1.0, 1.0):
        s_e = (span0 - 0.025) if side < 0 else (span1 + 0.025)
        a_bot = P(s_e, d_c_out, z_eave - 0.01)
        a_top = P(s_e, d_c_out, z_eave + 0.17)
        b_bot = P(mid, d_c_out, z_ridge - 0.01)
        b_top = P(mid, d_c_out, z_ridge + 0.17)
        c_bot = P(s_e, d_c_in, z_eave - 0.01)
        c_top = P(s_e, d_c_in, z_eave + 0.17)
        d_bot = P(mid, d_c_in, z_ridge - 0.01)
        d_top = P(mid, d_c_in, z_ridge + 0.17)
        # Outer face, inner face, top sloped cap, bottom soffit, eave end cap
        if (side < 0) ^ (outward_sign < 0):
            add_quad(bm_st, a_bot, b_bot, b_top, a_top)
            add_quad(bm_st, d_bot, c_bot, c_top, d_top)
            add_quad(bm_st, a_top, b_top, d_top, c_top)
            add_quad(bm_st, c_bot, d_bot, b_bot, a_bot)
            add_quad(bm_st, c_bot, a_bot, a_top, c_top)
        else:
            add_quad(bm_st, b_bot, a_bot, a_top, b_top)
            add_quad(bm_st, c_bot, d_bot, d_top, c_top)
            add_quad(bm_st, b_top, a_top, c_top, d_top)
            add_quad(bm_st, d_bot, c_bot, a_bot, b_bot)
            add_quad(bm_st, a_bot, c_bot, c_top, a_top)
        # Stepped limestone kneeler block cleanly supporting gable coping at eave (offset >=10mm clear of brick wall planes!)
        d_k0, d_k1 = min(-outward_sign * 0.28, outward_sign * 0.11), max(-outward_sign * 0.28, outward_sign * 0.11)
        s_k0 = s_e - 0.14 if side < 0 else s_e - 0.34
        s_k1 = s_e + 0.34 if side < 0 else s_e + 0.14
        if axis == "X":
            add_box(bm_st, x_or_y + d_k0, x_or_y + d_k1, s_k0, s_k1, z_eave - 0.38, z_eave - 0.012)
        else:
            add_box(bm_st, s_k0, s_k1, x_or_y + d_k0, x_or_y + d_k1, z_eave - 0.38, z_eave - 0.012)


def add_shed_dormer(bank, cx, cy, z_base, width, depth, h_front, face="W", style="shed", roof_slope=1.42):
    """Roof-slope-trimmed English Tudor low shed dormer w/ dark copper cheeks, level roof cap & multi-pane glazing."""
    bm_sl = bank.bm("Ext_RoofSlate", "slate")
    bm_cp = bank.bm("Ext_Copper", "copper_dark")
    bm_fr = bank.bm("Ext_WinFrames", "window_frame")
    bm_gl = bank.bm("Ext_Glass", "glass")

    frames = {
        "W": ((-1.0, 0.0), (0.0, 1.0)),
        "E": ((1.0, 0.0), (0.0, -1.0)),
        "S": ((0.0, -1.0), (1.0, 0.0)),
        "N": ((0.0, 1.0), (-1.0, 0.0)),
    }
    n, t = frames[face]
    o = (cx, cy)
    hw = width * 0.5
    z_top_f = z_base + h_front
    # Compute exact back intersection depth where gently sloped shed roof meets steep main slate roof!
    shed_slope = 0.18
    d_meet = min(depth, (h_front + 0.08) / max(0.35, roof_slope - shed_slope))
    z_top_b = z_top_f + shed_slope * d_meet

    def Pd(u, d, z):
        return (o[0] + t[0] * u + n[0] * d, o[1] + t[1] * u + n[1] * d, z)

    # Roof-slope-trimmed dark copper triangular wedge cheeks (NEVER poke out or below the slate roof!)
    for side in (-1.0, 1.0):
        u_in = side * hw
        u_out = side * (hw + 0.07)
        # Outer wedge face, inner wedge face, front vertical face
        p_fb = Pd(u_out, 0.0, z_base)
        p_ft = Pd(u_out, 0.0, z_top_f)
        p_bt = Pd(u_out, -d_meet, z_top_b)
        q_fb = Pd(u_in, 0.0, z_base)
        q_ft = Pd(u_in, 0.0, z_top_f)
        q_bt = Pd(u_in, -d_meet, z_top_b)
        if side > 0:
            add_poly(bm_cp, [p_fb, p_bt, p_ft])
            add_poly(bm_cp, [q_fb, q_ft, q_bt])
            add_quad(bm_cp, q_fb, p_fb, p_ft, q_ft)
        else:
            add_poly(bm_cp, [p_fb, p_ft, p_bt])
            add_poly(bm_cp, [q_fb, q_bt, q_ft])
            add_quad(bm_cp, p_fb, q_fb, q_ft, p_ft)

    # Clean level copper sill flashing + dark casement window frame (inset 8mm clear of copper cheeks/fascia -> ZERO SAT overlaps!)
    add_local_box(bm_cp, o, t, n, -hw - 0.07, hw + 0.07, z_base - 0.04, z_base + 0.046, -0.10, 0.05)
    add_local_box(bm_fr, o, t, n, -hw + 0.008, -hw + 0.068, z_base + 0.056, z_top_f - 0.068, -0.10, -0.008)
    add_local_box(bm_fr, o, t, n, hw - 0.068, hw - 0.008, z_base + 0.056, z_top_f - 0.068, -0.10, -0.008)
    add_local_box(bm_fr, o, t, n, -hw + 0.008, hw - 0.008, z_top_f - 0.066, z_top_f - 0.012, -0.10, -0.008)
    n_l = 3 if width >= 1.6 else 2
    for m_i in range(1, n_l):
        um = -hw + width * m_i / n_l
        add_local_box(bm_fr, o, t, n, um - 0.022, um + 0.022, z_base + 0.056, z_top_f - 0.068, -0.095, -0.015)
    add_local_box(bm_fr, o, t, n, -hw + 0.069, hw - 0.069, z_base + h_front * 0.48, z_base + h_front * 0.51, -0.09, -0.02)
    add_local_box(bm_gl, o, t, n, -hw + 0.069, hw - 0.069, z_base + 0.058, z_top_f - 0.068, -0.06, -0.05)

    # Perfectly horizontal, level dark-slate shed roof cap + sleek copper fascia overhang (ov=0.09)
    ov = 0.09
    add_quad(bm_sl, Pd(-hw - ov, ov, z_top_f + 0.02), Pd(hw + ov, ov, z_top_f + 0.02),
             Pd(hw + ov, -d_meet - 0.08, z_top_b + 0.02), Pd(-hw - ov, -d_meet - 0.08, z_top_b + 0.02))
    add_local_box(bm_cp, o, t, n, -hw - ov, hw + ov, z_top_f - 0.06, z_top_f + 0.02, -0.02, ov)


def add_chimney_stack(bank, x0, x1, y0, y1, z0, z1, n_pots=2):
    """Monumental stepped Tudor red-brick chimney stack with limestone weatherings & clay chimney pots."""
    bm_br = bank.bm("Ext_Brick", "brick")
    bm_st = bank.bm("Ext_Limestone", "limestone")
    bm_tc = bank.bm("Ext_ChimneyPots", "terracotta")
    bm_dk = bank.bm("Ext_RoofEquipDark", "louver_dark")

    # Main stepped brick shaft
    add_box(bm_br, x0, x1, y0, y1, z0, z1 - 0.48)
    # Corbelled brick necking + limestone cap
    add_box(bm_br, x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z1 - 0.48, z1 - 0.24)
    add_box(bm_st, x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.12, z1 - 0.24, z1)
    # Clay Tudor chimney pots
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    dx, dy = x1 - x0, y1 - y0
    for k in range(n_pots):
        frac = (k + 0.5) / n_pots - 0.5
        px = cx + (frac * dx * 0.72 if dx >= dy else 0.0)
        py = cy + (frac * dy * 0.72 if dy > dx else 0.0)
        add_cyl(bm_tc, px, py, z1, z1 + 0.46, 0.15, 0.12, segs=12)
        add_cyl(bm_tc, px, py, z1 + 0.40, z1 + 0.48, 0.16, 0.16, segs=12)
        add_cyl(bm_dk, px, py, z1 + 0.46, z1 + 0.49, 0.10, 0.10, segs=10)


def build_exterior_shell(bank):
    """Build complete multi-wing 1928 + 1970 Delta Tau Delta exterior matching V1, V2, V3 & Spring 2025 z=20 aerial."""
    bm_br = bank.bm("Ext_Brick", "brick")
    bm_st = bank.bm("Ext_Limestone", "limestone")
    bm_ter = bank.bm("Ext_Terrace", "stone_terrace")
    bm_sl = bank.bm("Ext_RoofSlate", "slate")
    bm_fm = bank.bm("Ext_FlatRoof", "flat_roof")
    bm_cp = bank.bm("Ext_Copper", "copper_dark")
    bm_al = bank.bm("Ext_RoofEquip", "galv_metal")
    bm_dk = bank.bm("Ext_RoofEquipDark", "louver_dark")
    bm_ir = bank.bm("Ext_Hardware", "iron")
    bm_fg = bank.bm("Ext_FlagUS", "flag_us")
    bm_pu = bank.bm("Ext_FlagDelt", "flag_delt")

    # Window Z bands aligned strictly with 1F (0.60..3.80), 2F (4.00..6.90), 3F (7.10..9.85)
    Z1A, Z1B = 1.45, 3.45     # Tall 1F windows
    Z1_ARC_A, Z1_ARC_B = 1.40, 3.55  # 1F Great Room round-arched windows
    Z2A, Z2B = 4.85, 6.45     # 2F casement windows
    Z3A, Z3B = 8.15, 9.55     # 3F gable attic windows

    # ------------------------------------------------------------------
    # 1. 1928 NORTH CROSS-GABLE WING (X=315.50..321.50, Y=80.50..88.20)
    # ------------------------------------------------------------------
    # West Front Elevation (X=315.50, Y=80.50..88.20, facing West toward Northwestern Ave! Exact 1961 Cover!)
    cg_w_len = Y_CG_N - Y_CG_S  # 7.70 m
    cg_w_ops = [
        # 3 contiguous round-arched 1F windows lighting the Great Room!
        (1.05, 2.35, Z1_ARC_A, Z1_ARC_B, "arch_round"),
        (3.20, 4.50, Z1_ARC_A, Z1_ARC_B, "arch_round"),
        (5.35, 6.65, Z1_ARC_A, Z1_ARC_B, "arch_round"),
        # Iconic 4-light cream limestone-framed 2F casement window band!
        (1.25, 6.45, Z2A, Z2B, "casement_4_stone"),
    ]
    add_tudor_wall(bank, (X_CG_W, Y_CG_N), (0.0, -1.0), (-1.0, 0.0), cg_w_len, 0.0, Z_EAVE_1928, cg_w_ops,
                   inset_in_start=0.0, inset_in_end=0.32, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])
    # Steep West brick gable triangle w/ paired attic window + limestone verge coping & kneelers!
    add_gable_triangle_wall(bank, X_CG_W, Y_CG_S, Y_CG_N, Z_EAVE_1928, Z_RIDGE_1928, axis="X", outward_sign=-1.0,
                            mat="brick", win_span=(Y_CG_RIDGE - 0.90, Y_CG_RIDGE + 0.90), win_z=(8.40, 9.60))

    # South return wall of North Cross-Gable (butt-jointed at X_CG_W via trim_out_start=0.32 -> ZERO black corner band!)
    add_tudor_wall(bank, (X_CG_W, Y_CG_S), (1.0, 0.0), (0.0, -1.0), X_RC_W - X_CG_W, 0.0, Z_EAVE_1928,
                   [(0.95, 2.45, Z1A, Z1B - 0.15, "casement_2"), (0.95, 2.45, Z2A, Z2B, "casement_2")],
                   trim_out_start=0.32, inset_in_start=0.32, inset_in_end=0.0, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])

    # ------------------------------------------------------------------
    # 2. 1928 RECESSED CORBELLED CONNECTOR (X=318.90, Y=78.20..80.50) + SLATE PENT ROOF CAP!
    # ------------------------------------------------------------------
    add_tudor_wall(bank, (X_RC_W, Y_CG_S), (0.0, -1.0), (-1.0, 0.0), Y_CG_S - Y_EG_N, 0.0, Z_EAVE_1928,
                   [(0.82, 1.48, Z1A + 0.35, Z1B - 0.10, "casement_2"), (0.55, 1.75, Z2A, Z2B, "casement_2")],
                   inset_in_start=0.0, inset_in_end=0.0)
    # Dark slate pent roof capping the narrow Recessed Connector bay cleanly to main roof slope!
    add_quad(bm_sl, (X_RC_W - 0.20, Y_EG_N - 0.10, Z_EAVE_1928), (X_M_W + 0.40, Y_EG_N - 0.10, Z_EAVE_1928 + 1.15),
             (X_M_W + 0.40, Y_CG_S + 0.10, Z_EAVE_1928 + 1.15), (X_RC_W - 0.20, Y_CG_S + 0.10, Z_EAVE_1928))
    # Smooth 4-bay semicircular corbelled blind-arcaded brick parapet band between Cross-Gable & Entry Gable (1961 Cover!)
    add_box(bm_br, X_RC_W - 0.14, X_RC_W - 0.008, Y_EG_N + 0.012, Y_CG_S - 0.012, 4.10, 4.82)
    add_box(bm_st, X_RC_W - 0.23, X_RC_W - 0.008, Y_EG_N + 0.012, Y_CG_S - 0.012, 4.822, 4.94)
    # 5 slim brick pilasters + 4 smooth curved semicircular blind-arch voussoir spandrels!
    for ay in range(5):
        y_a = Y_EG_N + 0.14 + ay * 0.48
        add_box(bm_br, X_RC_W - 0.21, X_RC_W - 0.142, y_a, y_a + 0.09, 4.18, 4.62)
        if ay < 4:
            ya_c = y_a + 0.045 + 0.24
            r_b = 0.195
            z_sp = 4.60
            for ks in range(8):
                a0 = math.pi * ks / 8.0
                a1 = math.pi * (ks + 1) / 8.0
                y0_a, z0_a = ya_c + r_b * math.cos(a0), z_sp + r_b * math.sin(a0)
                y1_a, z1_a = ya_c + r_b * math.cos(a1), z_sp + r_b * math.sin(a1)
                add_quad(bm_br, (X_RC_W - 0.21, y0_a, z0_a), (X_RC_W - 0.21, y1_a, z1_a),
                         (X_RC_W - 0.21, y1_a, 4.82), (X_RC_W - 0.21, y0_a, 4.82))
                add_quad(bm_br, (X_RC_W - 0.142, y0_a, z0_a), (X_RC_W - 0.142, y1_a, z1_a),
                         (X_RC_W - 0.21, y1_a, z1_a), (X_RC_W - 0.21, y0_a, z0_a))

    # ------------------------------------------------------------------
    # 3. 1928 CENTRAL ENTRANCE GABLE (X=317.80..321.50, Y=73.40..78.20)
    # ------------------------------------------------------------------
    eg_len = Y_EG_N - Y_EG_S  # 4.80 m
    eg_ops = [
        (eg_len * 0.5 - 0.98, eg_len * 0.5 + 0.98, Z_FL_1 + 0.012, 3.25, "door_arch"),
        (eg_len * 0.5 - 1.25, eg_len * 0.5 + 1.25, Z2A, Z2B, "casement_3"),
    ]
    add_tudor_wall(bank, (X_EG_W, Y_EG_N), (0.0, -1.0), (-1.0, 0.0), eg_len, 0.0, Z_EAVE_ENTRY, eg_ops,
                   inset_in_start=0.32, inset_in_end=0.32, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])
    # Diaper-brick Central Entry Gable triangle w/ limestone verge coping & kneelers!
    add_gable_triangle_wall(bank, X_EG_W, Y_EG_S, Y_EG_N, Z_EAVE_ENTRY, Z_RIDGE_ENTRY, axis="X", outward_sign=-1.0, mat="brick_diaper")
    # Twin angled chapter flagpoles flanking the 2F Entry Gable window (US + Delt Purple/White/Gold flags: Snowy photo!)
    for (fy, f_mat) in ((Y_EG_N - 0.65, bm_fg), (Y_EG_S + 0.65, bm_pu)):
        p0 = (X_EG_W - 0.05, fy, 5.15)
        p1 = (X_EG_W - 1.35, fy, 6.65)
        add_rod(bm_ir, p0, p1, r=0.022)
        add_uv_quad(f_mat, (X_EG_W - 1.22, fy - 0.02, 5.82), (X_EG_W - 0.42, fy - 0.02, 4.92),
                    (X_EG_W - 0.42, fy - 0.02, 5.56), (X_EG_W - 1.22, fy - 0.02, 6.48))
        add_uv_quad(f_mat, (X_EG_W - 0.42, fy + 0.02, 4.92), (X_EG_W - 1.22, fy + 0.02, 5.82),
                    (X_EG_W - 1.22, fy + 0.02, 6.48), (X_EG_W - 0.42, fy + 0.02, 5.56))
    # North & South return walls of Central Entry Gable (butt-jointed at X_EG_W -> ZERO black corner bands!)
    add_tudor_wall(bank, (X_RC_W, Y_EG_N), (-1.0, 0.0), (0.0, 1.0), X_RC_W - X_EG_W, 0.0, Z_EAVE_ENTRY, [],
                   trim_out_end=0.32, inset_in_start=0.0, inset_in_end=0.32)
    add_tudor_wall(bank, (X_EG_W, Y_EG_S), (1.0, 0.0), (0.0, -1.0), X_M_W - X_EG_W, 0.0, Z_EAVE_ENTRY,
                   [(1.10, 2.50, Z1A, Z1B - 0.15, "casement_2"), (1.10, 2.50, Z2A, Z2B, "casement_2")],
                   trim_out_start=0.32, inset_in_start=0.32, inset_in_end=0.0, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])

    # ------------------------------------------------------------------
    # 4. 1928 MAIN SOUTH WING WEST FACADE + SW STONE PATIO TERRACE (X=321.50, Y=63.00..73.40)
    # ------------------------------------------------------------------
    sw_len = Y_EG_S - Y_M_S  # 10.40 m
    sw_ops = []
    for sy in (2.05, 5.20, 8.35):
        sw_ops.append((sy - 0.90, sy + 0.90, Z1A - 0.15, Z1B, "casement_3"))
        sw_ops.append((sy - 0.78, sy + 0.78, Z2A, Z2B - 0.10, "casement_2"))
    add_tudor_wall(bank, (X_M_W, Y_EG_S), (0.0, -1.0), (-1.0, 0.0), sw_len, 0.0, Z_EAVE_1928, sw_ops,
                   inset_in_start=0.0, inset_in_end=0.32, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])
    # Raised SW Stone Patio Terrace with strictly butt-jointed knee-wall & stone coping (25mm clear of plinths -> ZERO SAT!)
    add_box(bm_ter, X_TER_W, X_M_W - 0.025, Y_TER_S, Y_TER_N - 0.025, 0.0, 0.42)
    add_box(bm_br, X_TER_W, X_TER_W + 0.34, Y_TER_S + 0.34, Y_TER_N - 0.025, 0.422, 0.78)
    add_box(bm_st, X_TER_W - 0.04, X_TER_W + 0.38, Y_TER_S + 0.38, Y_TER_N + 0.03, 0.782, 0.88)
    add_box(bm_br, X_TER_W, X_M_E - 0.025, Y_TER_S, Y_TER_S + 0.34, 0.422, 0.78)
    add_box(bm_st, X_TER_W - 0.04, X_M_E + 0.04, Y_TER_S - 0.04, Y_TER_S + 0.38, 0.782, 0.88)
    add_box(bm_ter, X_M_W - 0.025, X_M_E - 0.025, Y_TER_S, Y_M_S - 0.025, 0.0, 0.42)

    # ------------------------------------------------------------------
    # 5. 1928 SOUTH HALF-TIMBERED GABLE END + MONUMENTAL EXTERNAL BRICK CHIMNEY (Y=63.00)
    # ------------------------------------------------------------------
    s_len = X_M_E - X_M_W  # 9.30 m
    s_ops = [
        (1.30, 3.60, Z1A, Z1B, "casement_3"),
        (6.65, 8.25, Z1A, Z1B, "casement_2"),
        (1.30, 3.60, Z2A, Z2B, "casement_3"),
        (6.65, 8.25, Z2A, Z2B, "casement_2"),
    ]
    add_tudor_wall(bank, (X_M_W, Y_M_S), (1.0, 0.0), (0.0, -1.0), s_len, 0.0, Z_EAVE_1928, s_ops,
                   trim_out_start=0.32, trim_out_end=0.32, inset_in_start=0.32, inset_in_end=0.32,
                   wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])
    add_gable_triangle_wall(bank, Y_M_S, X_M_W, X_M_E, Z_EAVE_1928, Z_RIDGE_1928, axis="Y", outward_sign=-1.0,
                            mat="stucco", win_span=(X_M_W + 1.65, X_M_W + 3.45), win_z=(8.25, 9.55), half_timber=True)
    # Monumental stepped exterior red-brick fireplace chimney (strictly exterior Y<=Y_M_S+0.02 -> ZERO interior brick poke!)
    add_box(bm_br, 325.70, 327.90, Y_M_S - 0.85, Y_M_S + 0.02, 0.0, 4.30)
    add_box(bm_st, 325.64, 327.96, Y_M_S - 0.90, Y_M_S + 0.02, 4.30, 4.46)
    add_box(bm_br, 325.92, 327.68, Y_M_S - 0.70, Y_M_S + 0.02, 4.46, 8.60)
    add_box(bm_st, 325.86, 327.74, Y_M_S - 0.74, Y_M_S + 0.02, 8.60, 8.74)
    add_chimney_stack(bank, 326.10, 327.50, Y_M_S - 0.56, Y_M_S + 0.04, 8.74, 16.45, n_pots=2)

    # ------------------------------------------------------------------
    # 6. 1928 EAST FACADE + 1-STORY FLAT-ROOFED COMMERCIAL KITCHEN WING (X=330.80 & 334.60)
    # ------------------------------------------------------------------
    e_s_ops = [
        (2.40, 4.10, Z1A, Z1B, "casement_2"), (6.10, 7.80, Z1A, Z1B, "casement_2"),
        (2.40, 4.10, Z2A, Z2B, "casement_2"), (6.10, 7.80, Z2A, Z2B, "casement_2"),
    ]
    add_tudor_wall(bank, (X_M_E, Y_M_S), (0.0, 1.0), (1.0, 0.0), Y_KIT_S - Y_M_S, 0.0, Z_EAVE_1928, e_s_ops,
                   inset_in_start=0.32, inset_in_end=0.0, wood_wainscot_floors=[(Z_FL_1, Z_FL_1 + 1.15)])
    e_m_ops = [
        (1.60, 3.30, Z2A, Z2B, "casement_2"),
        (5.40, 7.10, Z2A, Z2B, "frosted_bath"),
        (9.20, 11.20, Z2A, Z2B, "casement_3"),
    ]
    add_tudor_wall(bank, (X_M_E, Y_KIT_S), (0.0, 1.0), (1.0, 0.0), Y_KIT_N - Y_KIT_S, Z_KITCH_ROOF - 0.50, Z_EAVE_1928, e_m_ops,
                   add_plinth=False, inset_in_start=0.0, inset_in_end=0.0)
    add_tudor_wall(bank, (X_M_E, Y_KIT_N), (0.0, 1.0), (1.0, 0.0), Y_HYP_N - Y_KIT_N, 0.0, Z_HYPHEN_ROOF,
                   [(1.60, 3.60, Z1A, Z1B, "casement_2"), (1.60, 3.60, Z2A, Z2B, "casement_2")],
                   inset_in_start=0.0, inset_in_end=0.0)

    # 1-Story Flat-Roofed East Commercial Kitchen Wing (butt-jointed corners -> ZERO black bands!)
    kit_e_ops = [
        (1.50, 2.75, Z_FL_1 + 0.012, 2.85, "door_side"),
        (4.80, 6.80, Z1A + 0.35, Z1B - 0.10, "casement_3"),
        (8.60, 10.60, Z1A + 0.35, Z1B - 0.10, "casement_3"),
    ]
    add_tudor_wall(bank, (X_KIT_E, Y_KIT_S), (0.0, 1.0), (1.0, 0.0), Y_KIT_N - Y_KIT_S, 0.0, Z_KITCH_ROOF, kit_e_ops,
                   inset_in_start=0.32, inset_in_end=0.32)
    add_tudor_wall(bank, (X_M_E, Y_KIT_S), (1.0, 0.0), (0.0, -1.0), X_KIT_E - X_M_E, 0.0, Z_KITCH_ROOF, [],
                   trim_out_end=0.32, inset_in_start=0.0, inset_in_end=0.32)
    add_tudor_wall(bank, (X_KIT_E, Y_KIT_N), (-1.0, 0.0), (0.0, 1.0), X_KIT_E - X_M_E, 0.0, Z_KITCH_ROOF, [],
                   trim_out_start=0.32, inset_in_start=0.32, inset_in_end=0.0)
    # Pale membrane flat roof + strictly disjoint 3-sided limestone coping (inner edge 0.345 -> clear of Int_Walls 0.36!)
    add_box(bm_fm, X_M_E - 0.05, X_KIT_E - 0.30, Y_KIT_S + 0.30, Y_KIT_N - 0.30, Z_KITCH_ROOF - 0.36, Z_KITCH_ROOF - 0.16)
    add_box(bm_st, X_KIT_E - 0.345, X_KIT_E + 0.06, Y_KIT_S - 0.06, Y_KIT_N + 0.06, Z_KITCH_ROOF - 0.16, Z_KITCH_ROOF + 0.04)
    add_box(bm_st, X_M_E - 0.04, X_KIT_E - 0.345, Y_KIT_S - 0.06, Y_KIT_S + 0.345, Z_KITCH_ROOF - 0.16, Z_KITCH_ROOF + 0.04)
    add_box(bm_st, X_M_E - 0.04, X_KIT_E - 0.345, Y_KIT_N - 0.345, Y_KIT_N + 0.06, Z_KITCH_ROOF - 0.16, Z_KITCH_ROOF + 0.04)
    # 3 Rooftop HVAC condensers & commercial kitchen mushroom exhaust fan (clearly visible on East flat roof in wayback_202503!)
    for hy in (76.2, 78.8, 81.4):
        add_box(bm_al, 331.70, 333.65, hy - 0.72, hy + 0.72, Z_KITCH_ROOF - 0.16, Z_KITCH_ROOF + 0.68)
        add_box(bm_dk, 333.62, 333.68, hy - 0.52, hy + 0.52, Z_KITCH_ROOF + 0.02, Z_KITCH_ROOF + 0.56)
        add_cyl(bm_dk, 332.68, hy, Z_KITCH_ROOF + 0.66, Z_KITCH_ROOF + 0.73, 0.42, 0.42, segs=16)
    add_cyl(bm_al, 332.60, 84.80, Z_KITCH_ROOF - 0.16, Z_KITCH_ROOF + 0.48, 0.32, 0.32, segs=16)
    add_cyl(bm_al, 332.60, 84.80, Z_KITCH_ROOF + 0.48, Z_KITCH_ROOF + 0.78, 0.52, 0.20, segs=16)

    # ------------------------------------------------------------------
    # 7. 2-STORY FLAT-ROOFED BRICK CONNECTOR HYPHEN + WEST SIDE PORCH (Y=88.20..93.80)
    # ------------------------------------------------------------------
    hyp_w_ops = [
        (3.10, 4.45, Z_FL_1 + 0.012, 2.95, "door_side"),  # West side entry opening under pitched porch canopy (Snowy photo!)
        (0.85, 2.35, Z1A, Z1B, "casement_2"),
        (0.85, 2.35, Z2A, Z2B, "casement_2"),
        (3.05, 4.55, Z2A, Z2B, "casement_2"),
    ]
    add_tudor_wall(bank, (X_HYP_W, Y_HYP_N), (0.0, -1.0), (-1.0, 0.0), Y_HYP_N - Y_HYP_S, 0.0, Z_HYPHEN_ROOF, hyp_w_ops,
                   inset_in_start=0.0, inset_in_end=0.0)
    # Pitched West Side Porch Canopy (clearly visible in Snowy photo & wayback_202503 at X=313.8..315.5, Y=88.4..91.2!)
    py0, py1 = 88.55, 91.15
    pym = 0.5 * (py0 + py1)
    add_quad(bm_sl, (X_HYP_W - 1.55, py0 - 0.15, 3.25), (X_HYP_W - 1.55, pym, 4.15), (X_HYP_W + 0.05, pym, 4.15), (X_HYP_W + 0.05, py0 - 0.15, 3.25))
    add_quad(bm_sl, (X_HYP_W - 1.55, pym, 4.15), (X_HYP_W - 1.55, py1 + 0.15, 3.25), (X_HYP_W + 0.05, py1 + 0.15, 3.25), (X_HYP_W + 0.05, pym, 4.15))
    add_poly(bm_st, [(X_HYP_W - 1.48, py0, 3.25), (X_HYP_W - 1.48, py1, 3.25), (X_HYP_W - 1.48, pym, 4.10)])
    add_box(bm_st, X_HYP_W - 1.50, X_HYP_W - 0.008, py0, py1, 3.10, 3.25)
    for py_c in (py0 + 0.16, py1 - 0.16):
        add_box(bm_st, X_HYP_W - 1.44, X_HYP_W - 1.24, py_c - 0.10, py_c + 0.10, 0.47, 3.10)
        add_box(bm_br, X_HYP_W - 1.52, X_HYP_W - 1.16, py_c - 0.18, py_c + 0.18, 0.0, 0.468)
    add_box(bm_ter, X_HYP_W - 1.55, X_HYP_W - 0.032, py0 - 0.10, py1 + 0.10, 0.0, 0.44)
    # Hyphen pale flat membrane roof (West side X=315.5..323.6) + limestone coping (inner edge 0.345 -> clear of Int_Walls 0.36!)
    add_box(bm_fm, X_HYP_W + 0.30, 323.70, Y_HYP_S - 0.05, Y_HYP_N + 0.05, Z_HYPHEN_ROOF - 0.36, Z_HYPHEN_ROOF - 0.16)
    add_box(bm_st, X_HYP_W - 0.06, X_HYP_W + 0.345, Y_HYP_S - 0.04, Y_HYP_N + 0.04, Z_HYPHEN_ROOF - 0.16, Z_HYPHEN_ROOF + 0.06)
    # East 3F Roof-Level Connecting Gallery (strictly inside Y=88.20..93.72, Z=9.58 -> ZERO collision w/ 1970 South dormers!)
    add_tudor_wall(bank, (323.60, Y_HYP_N - 0.06), (0.0, -1.0), (-1.0, 0.0), (Y_HYP_N - 0.06) - Y_HYP_S, Z_HYPHEN_ROOF, 9.58,
                   [(1.65, 3.65, 7.95, 9.15, "casement_2")], add_plinth=False, inset_in_start=0.0, inset_in_end=0.0)
    add_tudor_wall(bank, (X_HYP_E, Y_HYP_S), (0.0, 1.0), (1.0, 0.0), (Y_HYP_N - 0.06) - Y_HYP_S, Z_HYPHEN_ROOF, 9.58,
                   [(1.65, 3.65, 7.95, 9.15, "casement_2")], add_plinth=False, inset_in_start=0.0, inset_in_end=0.0)
    add_box(bm_fm, 323.94, X_HYP_E - 0.34, Y_HYP_S + 0.02, Y_HYP_N - 0.08, 9.36, 9.54)
    add_box(bm_st, 323.54, 323.94, Y_HYP_S + 0.02, Y_HYP_N - 0.08, 9.54, 9.66)
    add_box(bm_st, X_HYP_E - 0.34, X_HYP_E + 0.06, Y_HYP_S + 0.02, Y_HYP_N - 0.08, 9.54, 9.66)

    # ------------------------------------------------------------------
    # 8. 1970 WOODSON C. IMMEL NORTH ADDITION (butt-jointed corners -> ZERO black bands & ZERO interior brick strips!)
    # ------------------------------------------------------------------
    n_w_ops = [
        (1.85, 3.75, Z1A, Z1B, "casement_2"), (6.25, 8.15, Z1A, Z1B, "casement_2"),
        (1.85, 3.75, Z2A, Z2B, "casement_2"), (6.25, 8.15, Z2A, Z2B, "casement_2"),
    ]
    add_tudor_wall(bank, (X_N_W, Y_N_N), (0.0, -1.0), (-1.0, 0.0), Y_N_N - Y_N_S, 0.0, Z_EAVE_1970, n_w_ops,
                   inset_in_start=0.32, inset_in_end=0.32)
    add_gable_triangle_wall(bank, X_N_W, Y_N_S, Y_N_N, Z_EAVE_1970, Z_RIDGE_1970, axis="X", outward_sign=-1.0,
                            mat="brick", win_span=(Y_N_RIDGE - 1.15, Y_N_RIDGE + 1.15), win_z=(Z3A, Z3B))

    n_n_len = X_N_E - X_N_W  # 19.70 m
    n_n_ops = []
    for k in range(5):
        sx = 2.05 + k * 3.90
        st2 = "frosted_bath" if k == 4 else "casement_2"
        n_n_ops.append((sx - 0.85, sx + 0.85, Z1A, Z1B, "casement_2"))
        n_n_ops.append((sx - 0.85, sx + 0.85, Z2A, Z2B, st2))
    add_tudor_wall(bank, (X_N_E, Y_N_N), (-1.0, 0.0), (0.0, 1.0), n_n_len, 0.0, Z_EAVE_1970, n_n_ops,
                   trim_out_start=0.0, trim_out_end=0.32, inset_in_start=0.0, inset_in_end=0.32)

    add_tudor_wall(bank, (X_N_W, Y_N_S), (1.0, 0.0), (0.0, -1.0), X_HYP_W - X_N_W, 0.0, Z_EAVE_1970,
                   [(0.65, 2.05, Z1A, Z1B, "casement_2"), (0.65, 2.05, Z2A, Z2B, "casement_2")],
                   trim_out_start=0.32, inset_in_start=0.32, inset_in_end=0.0)
    add_tudor_wall(bank, (X_HYP_E, Y_N_S), (1.0, 0.0), (0.0, -1.0), X_N_E - X_HYP_E, 0.0, Z_EAVE_1970, [],
                   trim_out_end=0.32, inset_in_start=0.0, inset_in_end=0.34)

    add_tudor_wall(bank, (X_N_E, Y_N_S), (0.0, 1.0), (1.0, 0.0), 95.60 - Y_N_S, 0.0, Z_EAVE_1970, [],
                   inset_in_start=0.36, inset_in_end=0.0)
    # Seal the 1970 East masonry wall band between 2-story stair annex flat roof (Z=7.80) and East gable eave (Z=7.90) -> ZERO dark gap!
    add_box(bm_br, X_N_E - 0.31, X_N_E - 0.008, 95.62, Y_N_N - 0.36, Z_ESTAIR_ROOF - 0.45, Z_EAVE_1970 - 0.008)
    add_gable_triangle_wall(bank, X_N_E, Y_N_S, Y_N_N, Z_EAVE_1970, Z_RIDGE_1970, axis="X", outward_sign=1.0,
                            mat="brick", win_span=(Y_N_RIDGE - 1.05, Y_N_RIDGE + 1.05), win_z=(Z3A, Z3B))
    # East 2-Story Stair Annex (closed watertight at X_N_E via trim_out_start=0.0 -> ZERO sunlit vertical slit!)
    add_tudor_wall(bank, (X_EST_E, 95.60), (0.0, 1.0), (1.0, 0.0), 8.00, 0.0, Z_ESTAIR_ROOF,
                   [(1.20, 2.40, Z_FL_1 + 0.012, 2.85, "door_side"), (4.60, 6.20, Z1A, Z1B, "casement_2"), (4.60, 6.20, Z2A, Z2B, "casement_2")],
                   inset_in_start=0.32, inset_in_end=0.32)
    add_tudor_wall(bank, (X_N_E, 95.60), (1.0, 0.0), (0.0, -1.0), X_EST_E - X_N_E, 0.0, Z_ESTAIR_ROOF, [],
                   trim_out_start=0.0, trim_out_end=0.32, inset_in_start=0.0, inset_in_end=0.32)
    add_tudor_wall(bank, (X_EST_E, 103.60), (-1.0, 0.0), (0.0, 1.0), X_EST_E - X_N_E, 0.0, Z_ESTAIR_ROOF, [],
                   trim_out_start=0.32, trim_out_end=0.0, inset_in_start=0.32, inset_in_end=0.0)
    add_box(bm_fm, X_N_E - 0.04, X_EST_E - 0.28, 95.88, 103.32, Z_ESTAIR_ROOF - 0.34, Z_ESTAIR_ROOF - 0.14)
    add_box(bm_st, X_EST_E - 0.34, X_EST_E + 0.06, 95.54, 103.66, Z_ESTAIR_ROOF - 0.14, Z_ESTAIR_ROOF + 0.04)
    add_box(bm_st, X_N_E - 0.04, X_EST_E - 0.34, 95.54, 95.94, Z_ESTAIR_ROOF - 0.14, Z_ESTAIR_ROOF + 0.04)
    add_box(bm_st, X_N_E - 0.04, X_EST_E - 0.34, 103.26, 103.66, Z_ESTAIR_ROOF - 0.14, Z_ESTAIR_ROOF + 0.04)

    # ------------------------------------------------------------------
    # 9. STEEP ENGLISH TUDOR SLATE ROOFS, RIDGES, VALLEYS, DORMERS & CHIMNEY
    # ------------------------------------------------------------------
    ov = 0.34
    # (a) 1928 Main N-S Slate Roof: stops cleanly behind South limestone gable coping (Y_M_S+0.02) and terminates cleanly at Y_HYP_S=88.20!
    xw_r, xe_r = X_M_W - ov, X_M_E + ov
    ys_r, yn_r, y_hip = Y_M_S + 0.02, Y_HYP_S, 86.20
    Ze, Zr = Z_EAVE_1928, Z_RIDGE_1928
    bm_in_cl = bank.bm("Int_Ceilings", "plaster_ceil")
    # Strictly planar main West slope mitered cleanly at Cross-Gable valley (ZERO slate cutting into 3F Cross-Gable!) + East slope & North hip
    ycg_s_m = Y_CG_S - ov
    add_quad(bm_sl, (xw_r, ys_r, Ze), (X_M_RIDGE, ys_r, Zr), (X_M_RIDGE, Y_CG_RIDGE, Zr), (xw_r, ycg_s_m, Ze))
    add_quad(bm_sl, (X_M_RIDGE, ys_r, Zr), (xe_r, ys_r, Ze), (xe_r, y_hip, Ze), (X_M_RIDGE, y_hip, Zr))
    # Planar upper-north West valley triangle + East corner hip triangle + clean planar North hip slope stopping strictly at Y_HYP_S=88.20!
    add_poly(bm_sl, [(X_M_RIDGE, Y_CG_RIDGE, Zr), (X_M_RIDGE, y_hip, Zr), (xw_r, yn_r, Ze)])
    add_poly(bm_sl, [(X_M_RIDGE, y_hip, Zr), (xe_r, y_hip, Ze), (xe_r, yn_r, Ze)])
    add_poly(bm_sl, [(xw_r, yn_r, Ze), (xe_r, yn_r, Ze), (X_M_RIDGE, y_hip, Zr)])
    # Interior warm plaster sloped roof lining for 1928 3F attic (West lining stops at Y_CG_S=80.50 so 3F Cross-Gable Suite is 100% open!)
    add_quad(bm_in_cl, (X_M_W + 0.36, Y_M_S + 0.36, 7.12), (X_M_W + 1.88, Y_M_S + 0.36, Z_CEIL_3 + 0.02),
             (X_M_W + 1.88, Y_CG_S, Z_CEIL_3 + 0.02), (X_M_W + 0.36, Y_CG_S, 7.12))
    add_quad(bm_in_cl, (X_M_E - 1.88, Y_M_S + 0.36, Z_CEIL_3 + 0.02), (X_M_E - 0.36, Y_M_S + 0.36, 7.12),
             (X_M_E - 0.36, 87.20, 7.12), (X_M_E - 1.88, 87.20, Z_CEIL_3 + 0.02))
    # Ridge cap & copper eave gutters
    add_box(bm_cp, X_M_RIDGE - 0.11, X_M_RIDGE + 0.11, ys_r, y_hip, Zr - 0.02, Zr + 0.12)
    add_box(bm_cp, xw_r - 0.08, xw_r + 0.03, ys_r, Y_EG_S, Ze - 0.12, Ze + 0.02)
    add_box(bm_cp, xe_r - 0.03, xe_r + 0.08, ys_r, yn_r, Ze - 0.12, Ze + 0.02)

    # (b) 1928 North Cross-Gable Steep Slate Roof (stops cleanly behind West limestone gable coping at X_CG_W+0.02 -> ZERO white slivers!)
    xcg_w = X_CG_W + 0.02
    ycg_s, ycg_n = Y_CG_S - ov, Y_CG_N + ov
    add_quad(bm_sl, (xcg_w, ycg_s, Ze), (xw_r, ycg_s, Ze), (X_M_RIDGE, Y_CG_RIDGE, Zr), (xcg_w, Y_CG_RIDGE, Zr))
    add_quad(bm_sl, (xcg_w, Y_CG_RIDGE, Zr), (X_M_RIDGE, Y_CG_RIDGE, Zr), (xw_r, ycg_n, Ze), (xcg_w, ycg_n, Ze))
    add_box(bm_cp, xcg_w, X_M_RIDGE, Y_CG_RIDGE - 0.10, Y_CG_RIDGE + 0.10, Zr - 0.02, Zr + 0.12)

    # (c) 1928 Central Entrance Gable Steep Slate Roof (stops cleanly behind West limestone gable coping at X_EG_W+0.02!)
    xeg_w = X_EG_W + 0.02
    yeg_s, yeg_n = Y_EG_S - ov, Y_EG_N + ov
    x_eg_hit = xw_r + (Z_RIDGE_ENTRY - Ze) / (Zr - Ze) * (X_M_RIDGE - xw_r)
    add_quad(bm_sl, (xeg_w, yeg_s, Z_EAVE_ENTRY), (xw_r, yeg_s, Z_EAVE_ENTRY), (x_eg_hit, Y_EG_RIDGE, Z_RIDGE_ENTRY), (xeg_w, Y_EG_RIDGE, Z_RIDGE_ENTRY))
    add_quad(bm_sl, (xeg_w, Y_EG_RIDGE, Z_RIDGE_ENTRY), (x_eg_hit, Y_EG_RIDGE, Z_RIDGE_ENTRY), (xw_r, yeg_n, Z_EAVE_ENTRY), (xeg_w, yeg_n, Z_EAVE_ENTRY))
    add_box(bm_cp, xeg_w, x_eg_hit, Y_EG_RIDGE - 0.10, Y_EG_RIDGE + 0.10, Z_RIDGE_ENTRY - 0.02, Z_RIDGE_ENTRY + 0.10)

    # (d) 1928 Central Tall Brick Ridge Chimney (exact 1961 Cover, 1970 Rainbow & wayback_202503!)
    add_chimney_stack(bank, 325.55, 326.85, 82.80, 84.05, 11.80, 16.90, n_pots=3)

    # (e) 7 Low Shed Dormers on 1928 Roofs (roof-slope-trimmed dark copper cheeks -> ZERO cheek protrusion or tilt!)
    for dy in (79.50, 71.20, 66.80):
        add_shed_dormer(bank, X_M_W + 0.36, dy, 8.20, 2.20, 0.90, 1.18, face="W", style="shed", roof_slope=1.40)
    for dy in (82.80, 76.20, 68.80):
        add_shed_dormer(bank, X_M_E - 0.36, dy, 8.20, 2.20, 0.90, 1.18, face="E", style="shed", roof_slope=1.40)
    add_shed_dormer(bank, 318.80, Y_CG_S + 0.40, 8.25, 1.70, 0.85, 1.12, face="S", style="shed", roof_slope=1.65)

    # (f) 1970 North Addition Steep E-W Slate Roof (stops cleanly behind West/East limestone gable copings at X_N_W+0.02..X_N_E-0.02!)
    xn_w, xn_e = X_N_W + 0.02, X_N_E - 0.02
    yn_s, yn_n = Y_N_S - ov, Y_N_N + ov
    Ze7, Zr7 = Z_EAVE_1970, Z_RIDGE_1970
    add_quad(bm_sl, (xn_w, yn_s, Ze7), (xn_e, yn_s, Ze7), (xn_e, Y_N_RIDGE, Zr7), (xn_w, Y_N_RIDGE, Zr7))
    add_quad(bm_sl, (xn_w, Y_N_RIDGE, Zr7), (xn_e, Y_N_RIDGE, Zr7), (xn_e, yn_n, Ze7), (xn_w, yn_n, Ze7))
    add_quad(bm_in_cl, (X_N_W + 0.36, Y_N_S + 0.36, 7.12), (X_N_E - 0.36, Y_N_S + 0.36, 7.12),
             (X_N_E - 0.36, Y_N_S + 1.58, Z_CEIL_3 + 0.02), (X_N_W + 0.36, Y_N_S + 1.58, Z_CEIL_3 + 0.02))
    add_quad(bm_in_cl, (X_N_W + 0.36, Y_N_N - 1.58, Z_CEIL_3 + 0.02), (X_N_E - 0.36, Y_N_N - 1.58, Z_CEIL_3 + 0.02),
             (X_N_E - 0.36, Y_N_N - 0.36, 7.12), (X_N_W + 0.36, Y_N_N - 0.36, 7.12))
    add_box(bm_cp, xn_w, xn_e, Y_N_RIDGE - 0.11, Y_N_RIDGE + 0.11, Zr7 - 0.02, Zr7 + 0.12)
    add_box(bm_cp, xn_w, xn_e, yn_s - 0.08, yn_s + 0.03, Ze7 - 0.12, Ze7 + 0.02)
    add_box(bm_cp, xn_w, xn_e, yn_n - 0.03, yn_n + 0.08, Ze7 - 0.12, Ze7 + 0.02)

    # (g) 10 Low Shed Dormers on 1970 North Addition (Y_N_S+0.70 / Y_N_N-0.70, Z_base=8.85 -> 100% clear of 3F East Gallery & perfectly level!)
    for dx in (315.40, 321.20, 324.20, 327.20, 330.10):
        add_shed_dormer(bank, dx, Y_N_S + 0.70, 8.85, 1.72, 0.88, 1.05, face="S", style="shed", roof_slope=1.38)
    for dx in (315.40, 319.10, 322.80, 326.50, 330.10):
        add_shed_dormer(bank, dx, Y_N_N - 0.70, 8.85, 1.72, 0.88, 1.05, face="N", style="shed", roof_slope=1.38)

    # Copper vertical rainwater downspouts at key corners
    for (ux, uy, zt) in ((X_M_W - 0.08, Y_M_S - 0.08, Ze), (X_M_E + 0.08, Y_M_S - 0.08, Ze),
                         (X_CG_W - 0.08, Y_CG_S - 0.08, Ze), (X_N_W - 0.08, Y_N_N + 0.08, Ze7),
                         (X_N_E + 0.08, Y_N_N + 0.08, Ze7)):
        add_cyl(bm_cp, ux, uy, 0.08, zt - 0.12, 0.055, 0.055, segs=10)


# ==============================================================================
# SCULPTED INTERIOR ARCHITECTURE & FURNITURE PRIMITIVES (ZERO BLOCKY BOX CHAIRS!)
# ==============================================================================
def add_int_wall(bank, x0, x1, y0, y1, z0, z1, door_at=None, door_w=0.92, door_h=2.14,
                 mat="plaster", door_leaf=True, wainscot_h=0.0):
    """Interior partition wall with dark-oak baseboard, optional wainscot, and framed paneled oak door."""
    bm_w = bank.bm("Int_Walls", mat)
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_dr = bank.bm("Int_Doors", "oak_warm")
    bm_bs = bank.bm("Int_Hardware", "brass")

    along_x = (x1 - x0) >= (y1 - y0)
    zw0 = z0 + 0.008
    zw1 = z1 - 0.008

    def _add_trim_x(xa, xb):
        if xb - xa <= 0.024:
            return
        # Strictly offset >=8mm clear of plaster faces, floor plane & end caps -> ZERO SAT coplanar overlaps!
        for (ty0, ty1) in ((y0 - 0.022, y0 - 0.008), (y1 + 0.008, y1 + 0.022)):
            add_box(bm_ok, xa + 0.010, xb - 0.010, ty0, ty1, z0 + 0.022, z0 + 0.13)
        if wainscot_h > 0:
            for (ty0, ty1) in ((y0 - 0.026, y0 - 0.008), (y1 + 0.008, y1 + 0.026)):
                add_box(bm_ok, xa + 0.010, xb - 0.010, ty0, ty1, z0 + 0.132, z0 + wainscot_h)

    def _add_trim_y(ya, yb):
        if yb - ya <= 0.024:
            return
        for (tx0, tx1) in ((x0 - 0.022, x0 - 0.008), (x1 + 0.008, x1 + 0.022)):
            add_box(bm_ok, tx0, tx1, ya + 0.010, yb - 0.010, z0 + 0.022, z0 + 0.13)
        if wainscot_h > 0:
            for (tx0, tx1) in ((x0 - 0.026, x0 - 0.008), (x1 + 0.008, x1 + 0.026)):
                add_box(bm_ok, tx0, tx1, ya + 0.010, yb - 0.010, z0 + 0.132, z0 + wainscot_h)

    if door_at is None:
        add_box(bm_w, x0, x1, y0, y1, zw0, zw1)
        if along_x:
            _add_trim_x(x0, x1)
        else:
            _add_trim_y(y0, y1)
        return

    hd = door_w * 0.5
    zd = min(z0 + door_h, zw1 - 0.08)
    if along_x:
        d0, d1 = max(x0 + 0.08, door_at - hd), min(x1 - 0.08, door_at + hd)
        for (xa, xb) in ((x0, d0), (d1, x1)):
            if xb > xa + 0.02:
                add_box(bm_w, xa, xb, y0, y1, zw0, zw1)
                _add_trim_x(xa, xb)
        add_box(bm_w, d0, d1, y0, y1, zd, zw1)
        add_box(bm_ok, d0 - 0.06, d0 + 0.04, y0 - 0.026, y1 + 0.026, z0 + 0.022, zd - 0.010)
        add_box(bm_ok, d1 - 0.04, d1 + 0.06, y0 - 0.026, y1 + 0.026, z0 + 0.022, zd - 0.010)
        add_box(bm_ok, d0 - 0.06, d1 + 0.06, y0 - 0.026, y1 + 0.026, zd - 0.009, zd + 0.058)
        if door_leaf:
            ym = 0.5 * (y0 + y1)
            add_box(bm_dr, d0 + 0.044, d1 - 0.044, ym - 0.022, ym + 0.022, z0 + 0.022, zd - 0.018)
            add_box(bm_bs, d1 - 0.17, d1 - 0.09, ym - 0.065, ym + 0.065, z0 + 0.96, z0 + 1.02)
    else:
        d0, d1 = max(y0 + 0.08, door_at - hd), min(y1 - 0.08, door_at + hd)
        for (ya, yb) in ((y0, d0), (d1, y1)):
            if yb > ya + 0.02:
                add_box(bm_w, x0, x1, ya, yb, zw0, zw1)
                _add_trim_y(ya, yb)
        add_box(bm_w, x0, x1, d0, d1, zd, zw1)
        add_box(bm_ok, x0 - 0.026, x1 + 0.026, d0 - 0.06, d0 + 0.04, z0 + 0.022, zd - 0.010)
        add_box(bm_ok, x0 - 0.026, x1 + 0.026, d1 - 0.04, d1 + 0.06, z0 + 0.022, zd - 0.010)
        add_box(bm_ok, x0 - 0.026, x1 + 0.026, d0 - 0.06, d1 + 0.06, zd - 0.009, zd + 0.058)
        if door_leaf:
            xm = 0.5 * (x0 + x1)
            add_box(bm_dr, xm - 0.022, xm + 0.022, d0 + 0.044, d1 - 0.044, z0 + 0.022, zd - 0.018)
            add_box(bm_bs, xm - 0.065, xm + 0.065, d1 - 0.17, d1 - 0.09, z0 + 0.96, z0 + 1.02)


def add_tudor_chair(bank, cx, cy, z0, yaw_deg=0.0, wood_mat="oak_dark", seat_mat="leather_cognac"):
    """Sculpted tapered-leg Tudor oak dining/library chair with reclined upholstered backrest."""
    bm_w = bank.bm("Int_FurnWood", wood_mat)
    bm_s = bank.bm("Int_FurnFabric", seat_mat)
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    def P(u, d, z):
        return (cx + t[0] * u + n[0] * d, cy + t[1] * u + n[1] * d, z)
    for su in (-0.21, 0.21):
        add_rod(bm_w, P(su, 0.20, z0), P(su, 0.19, z0 + 0.45), r=0.020, segs=8)
        add_rod(bm_w, P(su, -0.22, z0), P(su, -0.20, z0 + 0.45), r=0.020, segs=8)
        add_rod(bm_w, P(su, -0.20, z0 + 0.45), P(su, -0.27, z0 + 0.95), r=0.020, segs=8)
        add_rod(bm_w, P(su, -0.21, z0 + 0.16), P(su, 0.19, z0 + 0.16), r=0.013, segs=6)
    add_local_box(bm_w, o, t, n, -0.22, 0.22, z0 + 0.41, z0 + 0.455, -0.21, 0.21)
    add_local_box(bm_s, o, t, n, -0.21, 0.21, z0 + 0.455, z0 + 0.505, -0.20, 0.21)
    add_rod(bm_w, P(-0.21, -0.27, z0 + 0.93), P(0.21, -0.27, z0 + 0.93), r=0.024, segs=8)
    add_rod(bm_w, P(-0.21, -0.23, z0 + 0.62), P(0.21, -0.23, z0 + 0.62), r=0.018, segs=8)
    for k in range(4):
        f0, f1 = k / 4.0, (k + 1) / 4.0
        za, zb = z0 + 0.63 + 0.28 * f0, z0 + 0.63 + 0.28 * f1
        da, db = -0.225 - 0.042 * f0, -0.225 - 0.042 * f1
        add_quad(bm_s, P(-0.18, da + 0.03, za), P(0.18, da + 0.03, za), P(0.18, db + 0.03, zb), P(-0.18, db + 0.03, zb), smooth=True)
        add_quad(bm_s, P(0.18, da - 0.02, za), P(-0.18, da - 0.02, za), P(-0.18, db - 0.02, zb), P(0.18, db - 0.02, zb), smooth=True)


def add_swivel_study_chair(bank, cx, cy, z0, yaw_deg=0.0, seat_mat="fab_navy", frame_mat="iron"):
    """Smooth 16-seg ergonomic rolling study swivel chair on 5-star caster base (zero rear seat-rim clipping!)."""
    bm_s = bank.bm("Int_FurnFabric", seat_mat)
    bm_f = bank.bm("Int_FurnFrame", frame_mat)
    bm_al = bank.bm("Int_Hardware", "stainless")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    z_seat = z0 + 0.44
    add_cyl(bm_al, cx, cy, z0 + 0.055, z_seat, 0.024, 0.022, segs=12)
    for k in range(5):
        ang = math.radians(k * 72 + yaw_deg)
        ux, uy = math.cos(ang), math.sin(ang)
        add_local_box(bm_al, (cx, cy), (ux, uy), (-uy, ux), 0.02, 0.27, z0 + 0.05, z0 + 0.075, -0.014, 0.014)
        add_cyl(bm_f, cx + ux * 0.26, cy + uy * 0.26, z0, z0 + 0.05, 0.024, 0.024, segs=8)
    add_cyl(bm_s, cx, cy, z_seat, z_seat + 0.055, 0.23, 0.24, segs=22)
    segs = 16
    ri, ro = 0.205, 0.245
    def Pc(rad, ang_d, z):
        ar = math.radians(ang_d)
        u_, d_ = rad * math.cos(ar), rad * math.sin(ar)
        return (cx + t[0] * u_ + n[0] * d_, cy + t[1] * u_ + n[1] * d_, z)
    for k in range(segs):
        a0 = -152 + 124 * k / segs
        a1 = -152 + 124 * (k + 1) / segs
        zb_k = z_seat + 0.06
        zt0 = z_seat + 0.43 + 0.04 * math.sin(math.pi * k / segs)
        zt1 = z_seat + 0.43 + 0.04 * math.sin(math.pi * (k + 1) / segs)
        add_quad(bm_f, Pc(ro, a0, zb_k), Pc(ro, a1, zb_k), Pc(ro, a1, zt1), Pc(ro, a0, zt0), smooth=True)
        add_quad(bm_f, Pc(ri, a1, zb_k), Pc(ri, a0, zb_k), Pc(ri, a0, zt0), Pc(ri, a1, zt1), smooth=True)
        add_quad(bm_f, Pc(ro, a0, zt0), Pc(ro, a1, zt1), Pc(ri, a1, zt1), Pc(ri, a0, zt0))
    add_local_box(bm_f, o, t, n, -0.038, 0.038, z_seat - 0.035, z_seat + 0.002, -0.262, -0.02)
    add_local_box(bm_f, o, t, n, -0.038, 0.038, z_seat - 0.030, z_seat + 0.14, -0.266, -0.244)
    for side in (-1, 1):
        add_local_box(bm_f, o, t, n, side * 0.24 - 0.014, side * 0.24 + 0.014, z_seat + 0.03, z_seat + 0.19, -0.09, -0.05)
        add_local_box(bm_f, o, t, n, side * 0.24 - 0.018, side * 0.24 + 0.018, z_seat + 0.18, z_seat + 0.21, -0.15, 0.11)


def add_chesterfield_sofa(bank, cx, cy, z0, yaw_deg=0.0, width=2.25, mat="leather_cognac"):
    """Plush rolled-arm leather Chesterfield sofa or armchair on turned oak bun feet."""
    bm_l = bank.bm("Int_FurnFabric", mat)
    bm_w = bank.bm("Int_FurnWood", "oak_dark")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    hw = width * 0.5
    for sx in (-hw + 0.14, hw - 0.14):
        for sy in (-0.34, 0.34):
            px, py = cx + t[0] * sx + n[0] * sy, cy + t[1] * sx + n[1] * sy
            add_cyl(bm_w, px, py, z0, z0 + 0.10, 0.042, 0.052, segs=12)
    add_local_box(bm_l, o, t, n, -hw, hw, z0 + 0.10, z0 + 0.28, -0.44, 0.44)
    n_cush = 3 if width >= 1.9 else (2 if width >= 1.3 else 1)
    cw = (width - 0.46) / n_cush
    for k in range(n_cush):
        u0 = -hw + 0.23 + k * cw + 0.015
        u1 = u0 + cw - 0.03
        add_local_box(bm_l, o, t, n, u0, u1, z0 + 0.28, z0 + 0.46, -0.22, 0.45)
    for side in (-1.0, 1.0):
        ax_ = side * (hw - 0.12)
        add_local_box(bm_l, o, t, n, ax_ - 0.11, ax_ + 0.11, z0 + 0.28, z0 + 0.64, -0.44, 0.39)
        p0 = (cx + t[0] * ax_ + n[0] * (-0.43), cy + t[1] * ax_ + n[1] * (-0.43), z0 + 0.66)
        p1 = (cx + t[0] * ax_ + n[0] * 0.42, cy + t[1] * ax_ + n[1] * 0.42, z0 + 0.66)
        add_rod(bm_l, p0, p1, r=0.118, segs=14)
    add_local_box(bm_l, o, t, n, -hw + 0.08, hw - 0.08, z0 + 0.28, z0 + 0.78, -0.46, -0.22)
    pb0 = (cx + t[0] * (-hw + 0.12) + n[0] * (-0.34), cy + t[1] * (-hw + 0.12) + n[1] * (-0.34), z0 + 0.78)
    pb1 = (cx + t[0] * (hw - 0.12) + n[0] * (-0.34), cy + t[1] * (hw - 0.12) + n[1] * (-0.34), z0 + 0.78)
    add_rod(bm_l, pb0, pb1, r=0.125, segs=14)


def add_tudor_chandelier(bank, cx, cy, z_ceil, drop=0.88, radius=0.46, n_lamps=6):
    """Wrought-iron English Tudor ring chandelier with warm glowing glass candle shades."""
    bm_ir = bank.bm("Int_Hardware", "iron")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")
    bm_bs = bank.bm("Int_Hardware", "brass")
    z_ring = z_ceil - drop
    add_cyl(bm_ir, cx, cy, z_ceil - 0.06, z_ceil, 0.09, 0.12, segs=12)
    add_rod(bm_ir, (cx, cy, z_ceil - 0.04), (cx, cy, z_ring + 0.22), r=0.016, segs=8)
    segs = 18
    for k in range(segs):
        a0, a1 = 2 * math.pi * k / segs, 2 * math.pi * (k + 1) / segs
        add_rod(bm_ir, (cx + radius * math.cos(a0), cy + radius * math.sin(a0), z_ring),
                (cx + radius * math.cos(a1), cy + radius * math.sin(a1), z_ring), r=0.022, segs=8)
    for k in range(4):
        ang = k * math.pi * 0.5 + 0.4
        add_rod(bm_ir, (cx, cy, z_ring + 0.22), (cx + radius * math.cos(ang), cy + radius * math.sin(ang), z_ring), r=0.010, segs=6)
    for k in range(n_lamps):
        ang = 2 * math.pi * k / n_lamps
        lx, ly = cx + radius * math.cos(ang), cy + radius * math.sin(ang)
        add_cyl(bm_bs, lx, ly, z_ring + 0.01, z_ring + 0.06, 0.045, 0.032, segs=10)
        add_cyl(bm_em, lx, ly, z_ring + 0.06, z_ring + 0.22, 0.042, 0.058, segs=12)


def add_ceiling_fixture(bank, cx, cy, z_ceil, style="drum", length=1.20):
    """Physical architectural ceiling light fixture: 'drum' (brass/frosted glass), 'troffer' (2x4 LED), or 'can' (recessed)."""
    bm_bs = bank.bm("Int_Hardware", "brass")
    bm_ss = bank.bm("Int_KitchenSteel", "stainless")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")
    if style == "drum":
        add_cyl(bm_bs, cx, cy, z_ceil - 0.04, z_ceil, 0.22, 0.24, segs=18)
        add_cyl(bm_em, cx, cy, z_ceil - 0.14, z_ceil - 0.04, 0.20, 0.21, segs=18)
        add_cyl(bm_bs, cx, cy, z_ceil - 0.155, z_ceil - 0.14, 0.04, 0.04, segs=10)
    elif style == "troffer":
        hl = length * 0.5
        add_box(bm_ss, cx - 0.28, cx + 0.28, cy - hl, cy + hl, z_ceil - 0.045, z_ceil)
        add_box(bm_em, cx - 0.23, cx + 0.23, cy - hl + 0.05, cy + hl - 0.05, z_ceil - 0.055, z_ceil - 0.04)
    else:
        add_cyl(bm_ss, cx, cy, z_ceil - 0.025, z_ceil, 0.11, 0.12, segs=14)
        add_cyl(bm_em, cx, cy, z_ceil - 0.032, z_ceil - 0.02, 0.085, 0.085, segs=14)


def add_framed_art(bank, cx, cy, z0, w=0.90, h=0.65, face="W", mat_bg="fab_purple", mat_accent="fab_gold"):
    """Framed fraternity composite photo plaque (dark oak frame, colored mat, cream inner border & composite portrait grid)."""
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_bg = bank.bm("Int_FurnFabric", mat_bg)
    bm_cr = bank.bm("Int_FurnFabric", "fab_cream")
    bm_ac = bank.bm("Int_FurnFabric", mat_accent)
    bm_dk = bank.bm("Int_FurnFabric", "fab_navy")
    frames = {"W": ((-1.0, 0.0), (0.0, 1.0)), "E": ((1.0, 0.0), (0.0, -1.0)), "N": ((0.0, 1.0), (-1.0, 0.0)), "S": ((0.0, -1.0), (1.0, 0.0))}
    n, t = frames[face]
    o = (cx, cy)
    hw, hh = w * 0.5, h * 0.5
    add_local_box(bm_ok, o, t, n, -hw, hw, z0 - hh, z0 + hh, 0.008, 0.036)
    add_local_box(bm_bg, o, t, n, -hw + 0.045, hw - 0.045, z0 - hh + 0.045, z0 + hh - 0.045, 0.036, 0.044)
    add_local_box(bm_cr, o, t, n, -hw + 0.085, hw - 0.085, z0 - hh + 0.085, z0 + hh - 0.085, 0.044, 0.049)
    # Classic fraternity composite header crest band + 3x5 portrait grid
    add_local_box(bm_ac, o, t, n, -hw * 0.42, hw * 0.42, z0 + hh - 0.16, z0 + hh - 0.11, 0.049, 0.053)
    for r_i in range(3):
        zr = z0 + hh - 0.23 - r_i * ((h - 0.34) / 2.6)
        for c_i in range(5):
            uc = (-hw + 0.16) + c_i * ((w - 0.32) / 4.0)
            add_local_box(bm_dk, o, t, n, uc - 0.036, uc + 0.036, zr - 0.042, zr + 0.042, 0.049, 0.053)


def add_fireplace_hearth(bank, cx, cy, z0, face="W"):
    """Monumental carved Indiana limestone Tudor fireplace mantel, brick firebox, glowing embers & Delt crest overmantel."""
    bm_st = bank.bm("Int_Stone", "limestone")
    bm_dk = bank.bm("Int_Hardware", "iron")
    bm_em = bank.bm("Int_Lighting", "fire_ember")
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_cr = bank.bm("Int_Crest", "crest")
    bm_br = bank.bm("Int_BrickHearth", "brick")
    frames = {"W": ((-1.0, 0.0), (0.0, 1.0)), "N": ((0.0, 1.0), (-1.0, 0.0)), "E": ((1.0, 0.0), (0.0, -1.0)), "S": ((0.0, -1.0), (1.0, 0.0))}
    n, t = frames[face]
    o = (cx, cy)
    add_local_box(bm_st, o, t, n, -1.33, 1.33, z0 + 0.018, z0 + 0.12, -0.02, 0.65)
    add_local_box(bm_st, o, t, n, -1.16, -0.68, z0 + 0.122, z0 + 1.52, -0.02, 0.42)
    add_local_box(bm_st, o, t, n, 0.68, 1.16, z0 + 0.122, z0 + 1.52, -0.02, 0.42)
    add_local_box(bm_st, o, t, n, -1.18, 1.18, z0 + 1.16, z0 + 1.54, -0.02, 0.44)
    add_local_box(bm_ok, o, t, n, -1.30, 1.30, z0 + 1.542, z0 + 1.66, -0.02, 0.56)
    add_local_box(bm_br, o, t, n, -0.68, 0.68, z0 + 0.122, z0 + 1.16, -0.01, 0.06)
    add_local_box(bm_dk, o, t, n, -0.52, 0.52, z0 + 0.16, z0 + 0.24, 0.08, 0.36)
    add_local_box(bm_em, o, t, n, -0.42, 0.42, z0 + 0.242, z0 + 0.42, 0.12, 0.30)
    add_local_box(bm_ok, o, t, n, -0.48, 0.48, z0 + 0.30, z0 + 0.40, 0.18, 0.32)
    add_local_box(bm_ok, o, t, n, -1.14, 1.14, z0 + 1.662, z0 + 3.14, -0.02, 0.32)
    add_local_box(bm_ok, o, t, n, -0.58, 0.58, z0 + 1.86, z0 + 2.98, 0.32, 0.38)
    # Explicit full-bleed UV-mapped Delt Coat-of-Arms Shield quad on overmantel + twin brass wall sconces!
    bm_bs = bank.bm("Int_Hardware", "brass")
    bm_lw = bank.bm("Int_Lighting", "lamp_warm")
    def Pf(u, d, z):
        return (cx + t[0] * u + n[0] * d, cy + t[1] * u + n[1] * d, z)
    add_uv_quad(bm_cr, Pf(-0.48, 0.395, z0 + 1.94), Pf(0.48, 0.395, z0 + 1.94),
                Pf(0.48, 0.395, z0 + 2.90), Pf(-0.48, 0.395, z0 + 2.90))
    for su in (-0.86, 0.86):
        add_local_box(bm_bs, o, t, n, su - 0.05, su + 0.05, z0 + 2.15, z0 + 2.42, 0.32, 0.36)
        p_s = Pf(su, 0.44, z0 + 2.34)
        add_cyl(bm_bs, p_s[0], p_s[1], z0 + 2.28, z0 + 2.34, 0.035, 0.025, segs=10)
        add_cyl(bm_lw, p_s[0], p_s[1], z0 + 2.34, z0 + 2.52, 0.038, 0.052, segs=12)
    # Wrought-iron fireplace andirons flanking the stacked oak logs
    for su in (-0.44, 0.44):
        p_a = Pf(su, 0.38, z0 + 0.12)
        add_cyl(bm_dk, p_a[0], p_a[1], z0 + 0.12, z0 + 0.56, 0.024, 0.018, segs=10)
        add_sphere(bm_bs, p_a[0], p_a[1], z0 + 0.58, radius=0.042, segs=10, rings=8)


def add_bookshelf_unit(bank, cx, cy, z0, yaw_deg=0.0, width=1.80, height=2.25):
    """Tudor oak bookcase stocked w/ individually varied-height leather volumes, natural shelf gaps & brass bookends!"""
    bm_w = bank.bm("Int_FurnWood", "oak_dark")
    bm_bs = bank.bm("Int_Hardware", "brass")
    b_mats = [bank.bm("Int_Books", k) for k in ("book_red", "book_navy", "book_forest", "book_tan", "oak_dark")]
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    hw = width * 0.5
    add_local_box(bm_w, o, t, n, -hw, hw, z0 + 0.01, z0 + height, -0.34, -0.30)
    add_local_box(bm_w, o, t, n, -hw, -hw + 0.04, z0 + 0.01, z0 + height, -0.298, 0.0)
    add_local_box(bm_w, o, t, n, hw - 0.04, hw, z0 + 0.01, z0 + height, -0.298, 0.0)
    add_local_box(bm_w, o, t, n, -hw - 0.03, hw + 0.03, z0 + height + 0.002, z0 + height + 0.055, -0.35, 0.04)
    for k in range(5):
        zs = z0 + 0.12 + k * ((height - 0.24) / 5.0)
        add_local_box(bm_w, o, t, n, -hw + 0.042, hw - 0.042, zs, zs + 0.03, -0.296, -0.01)
        # Varied-height individual books & clusters with realistic shelf gaps and brass bookends
        u = -hw + 0.07
        u_max = hw - 0.07
        idx = k * 7 + int(round((cx + cy) * 3))
        while u < u_max - 0.06:
            idx += 1
            # Occasional open gap w/ brass bookend
            if (idx % 6 == 0) and (u < u_max - 0.28):
                add_local_box(bm_bs, o, t, n, u, u + 0.016, zs + 0.032, zs + 0.18, -0.22, -0.08)
                u += 0.14 + (idx % 3) * 0.04
                continue
            bw = 0.032 + ((idx * 17) % 5) * 0.012
            if u + bw > u_max:
                break
            bh = 0.19 + ((idx * 23) % 7) * 0.016
            bd = 0.16 + ((idx * 13) % 4) * 0.018
            bm_cur = b_mats[idx % len(b_mats)]
            add_local_box(bm_cur, o, t, n, u, u + bw - 0.004, zs + 0.032, zs + 0.032 + bh, -0.28, -0.28 + bd)
            u += bw


def add_bed_unit(bank, cx, cy, z0, yaw_deg=0.0, blanket_mat="fab_navy", bunk=False):
    """Tudor warm-oak bed w/ mattress, folded duvet cover & softly beveled/rounded pillows (zero boxy brick pillows!)."""
    bm_w = bank.bm("Int_FurnWood", "oak_warm")
    bm_m = bank.bm("Int_FurnFabric", "fab_cream")
    bm_b = bank.bm("Int_FurnFabric", blanket_mat)
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    h_post = 1.88 if bunk else 0.96
    for sx in (-0.48, 0.48):
        for sy in (-0.98, 0.98):
            h_p = h_post if (bunk or sy < 0) else 0.64
            add_local_box(bm_w, o, t, n, sx - 0.035, sx + 0.035, z0 + 0.008, z0 + h_p, sy - 0.035, sy + 0.035)
    for dz_b in ((0.34, 1.32) if bunk else (0.34,)):
        zb = z0 + dz_b
        add_local_box(bm_w, o, t, n, -0.46, 0.46, zb, zb + 0.095, -0.94, 0.94)
        add_local_box(bm_m, o, t, n, -0.44, 0.44, zb + 0.098, zb + 0.275, -0.92, 0.92)
        # Folded duvet cover with soft turn-down cuff
        add_local_box(bm_b, o, t, n, -0.455, 0.455, zb + 0.14, zb + 0.298, -0.38, 0.935)
        add_local_box(bm_m, o, t, n, -0.45, 0.45, zb + 0.276, zb + 0.312, -0.52, -0.36)
        # Softly rounded plush pillow (smooth parametric ellipsoid nestled naturally onto mattress -> zero boxy steps!)
        p_ym = -0.695
        p_zc = zb + 0.332
        rx_p, ry_p, rz_p = 0.34, 0.16, 0.068
        u_seg, v_seg = 14, 7
        rings = []
        v_bot = bm_m.verts.new((cx + n[0] * p_ym, cy + n[1] * p_ym, p_zc - rz_p))
        v_top = bm_m.verts.new((cx + n[0] * p_ym, cy + n[1] * p_ym, p_zc + rz_p))
        for iv in range(1, v_seg):
            phi = -0.5 * math.pi + math.pi * iv / v_seg
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for iu in range(u_seg):
                th = 2.0 * math.pi * iu / u_seg
                lu = rx_p * cp * math.cos(th)
                lv = p_ym + ry_p * cp * math.sin(th)
                lz = p_zc + rz_p * sp
                ring.append(bm_m.verts.new((cx + t[0] * lu + n[0] * lv, cy + t[1] * lu + n[1] * lv, lz)))
            rings.append(ring)
        for iu in range(u_seg):
            inxt = (iu + 1) % u_seg
            for f_vs in ((v_bot, rings[0][inxt], rings[0][iu]), (v_top, rings[-1][iu], rings[-1][inxt])):
                try:
                    f = bm_m.faces.new(f_vs)
                    f.smooth = True
                except ValueError:
                    pass
        for ir in range(len(rings) - 1):
            for iu in range(u_seg):
                inxt = (iu + 1) % u_seg
                try:
                    f = bm_m.faces.new((rings[ir][iu], rings[ir][inxt], rings[ir + 1][inxt], rings[ir + 1][iu]))
                    f.smooth = True
                except ValueError:
                    pass
    add_local_box(bm_w, o, t, n, -0.44, 0.44, z0 + 0.44, z0 + 0.92, -0.995, -0.95)
    if bunk:
        add_local_box(bm_w, o, t, n, 0.45, 0.49, z0 + 1.56, z0 + 1.78, -0.72, 0.72)
        for zr in (0.45, 0.75, 1.05, 1.35):
            add_local_box(bm_w, o, t, n, 0.48, 0.54, z0 + zr, z0 + zr + 0.04, 0.42, 0.84)


def add_desk_station(bank, cx, cy, z0, yaw_deg=0.0, seat_mat="fab_navy"):
    bm_w = bank.bm("Int_FurnWood", "oak_warm")
    bm_dk = bank.bm("Int_Hardware", "iron")
    bm_sc = bank.bm("Int_Screens", "screen_dark")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    o = (cx, cy)
    add_local_box(bm_w, o, t, n, -0.68, 0.68, z0 + 0.72, z0 + 0.76, -0.34, 0.34)
    add_local_box(bm_w, o, t, n, 0.26, 0.66, z0, z0 + 0.72, -0.32, 0.32)
    add_local_box(bm_w, o, t, n, -0.66, -0.60, z0, z0 + 0.72, -0.32, 0.32)
    add_local_box(bm_w, o, t, n, -0.60, 0.26, z0 + 0.40, z0 + 0.72, -0.32, -0.28)
    add_local_box(bm_dk, o, t, n, -0.06, 0.06, z0 + 0.76, z0 + 0.88, -0.22, -0.14)
    add_local_box(bm_dk, o, t, n, -0.28, 0.28, z0 + 0.86, z0 + 1.18, -0.20, -0.16)
    add_local_box(bm_sc, o, t, n, -0.26, 0.26, z0 + 0.88, z0 + 1.16, -0.16, -0.15)
    add_local_box(bm_dk, o, t, n, -0.20, 0.20, z0 + 0.76, z0 + 0.78, 0.02, 0.16)
    px_l, py_l = cx + t[0] * (-0.48) + n[0] * (-0.18), cy + t[1] * (-0.48) + n[1] * (-0.18)
    add_cyl(bm_dk, px_l, py_l, z0 + 0.76, z0 + 1.06, 0.05, 0.015, segs=10)
    add_cyl(bm_em, px_l, py_l, z0 + 1.02, z0 + 1.16, 0.09, 0.06, segs=12)
    add_swivel_study_chair(bank, cx - t[0] * 0.14 + n[0] * 0.56, cy - t[1] * 0.14 + n[1] * 0.56, z0,
                           yaw_deg=yaw_deg + 180.0, seat_mat=seat_mat)


def add_monolithic_stair(bank, x0, y0, width, run_len, z0, z1, dir_axis="+Y"):
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_tr = bank.bm("Int_StairTreads", "oak_warm")
    bm_pl = bank.bm("Int_Walls", "plaster")
    bm_ir = bank.bm("Int_Hardware", "iron")
    n_steps = max(8, int(round((z1 - z0) / 0.185)))
    dz = (z1 - z0) / n_steps
    ds = run_len / n_steps
    dirs = {"+Y": ((0, 1), (1, 0)), "-Y": ((0, -1), (-1, 0)), "+X": ((1, 0), (0, -1)), "-X": ((-1, 0), (0, 1))}
    fwd, right = dirs[dir_axis]
    def Ps(s, w, z):
        return (x0 + fwd[0] * s + right[0] * w, y0 + fwd[1] * s + right[1] * w, z)
    for k in range(n_steps):
        sa, sb = k * ds, (k + 1) * ds
        za, zb = z0 + k * dz, z0 + (k + 1) * dz
        add_local_box(bm_tr, (x0, y0), right, fwd, 0.018, width - 0.018, zb - 0.04, zb - 0.008, sa - 0.02, sb + 0.01)
        add_local_box(bm_ok, (x0, y0), right, fwd, 0.022, width - 0.022, zb - 0.007, zb - 0.001, sa - 0.018, sa + 0.032)
        add_local_box(bm_ok, (x0, y0), right, fwd, 0.020, width - 0.020, za, zb - 0.044, sa, sa + 0.04)
    soff_t = 0.24
    for w_side in (0.0, width):
        p_b0, p_b1 = Ps(0.0, w_side, z0), Ps(run_len, w_side, z1)
        p_s0, p_s1 = Ps(0.0, w_side, max(z0, z0 - soff_t)), Ps(run_len, w_side, z1 - soff_t)
        add_quad(bm_ok, p_b0, p_b1, p_s1, p_s0) if w_side == 0.0 else add_quad(bm_ok, p_b1, p_b0, p_s0, p_s1)
    add_quad(bm_pl, Ps(0.0, width, max(z0, z0 - soff_t)), Ps(0.0, 0.0, max(z0, z0 - soff_t)),
             Ps(run_len, 0.0, z1 - soff_t), Ps(run_len, width, z1 - soff_t))
    for w_s in (0.06, width - 0.06):
        add_local_box(bm_ok, (x0, y0), right, fwd, w_s - 0.05, w_s + 0.05, z0, z0 + 1.05, -0.05, 0.05)
        add_local_box(bm_ok, (x0, y0), right, fwd, w_s - 0.05, w_s + 0.05, z1 - 0.10, z1 + 1.05, run_len - 0.05, run_len + 0.05)
        add_rod(bm_ok, Ps(0.0, w_s, z0 + 0.98), Ps(run_len, w_s, z1 + 0.98), r=0.032, segs=10)
        for k in range(1, n_steps):
            add_rod(bm_ir, Ps((k + 0.5) * ds, w_s, z0 + (k + 0.5) * dz), Ps((k + 0.5) * ds, w_s, z0 + (k + 0.5) * dz + 0.96), r=0.011, segs=6)


def add_bathroom_suite(bank, x0, x1, y0, y1, z0, z_ceil, vanity_side="S"):
    bm_tl = bank.bm("Int_Floors", "tile_bath")
    bm_ok = bank.bm("Int_FurnWood", "oak_warm")
    bm_od = bank.bm("Int_WoodTrim", "oak_dark")
    bm_pr = bank.bm("Int_BathPorcelain", "porcelain")
    bm_mr = bank.bm("Int_Mirror", "mirror")
    bm_st = bank.bm("Int_Hardware", "stainless")
    bm_ir = bank.bm("Int_Hardware", "iron")
    bm_pt = bank.bm("Int_FurnFrame", "carpet_slate")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")
    bm_sw = bank.bm("Int_BathTile", "tile_subway")
    add_box(bm_tl, x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, z0 + 0.008, z0 + 0.022)
    # Recessed LED ceiling downlights in every group bathroom!
    add_ceiling_fixture(bank, 0.5 * (x0 + x1), y0 + 0.35 * (y1 - y0), z_ceil, style="can")
    add_ceiling_fixture(bank, 0.5 * (x0 + x1), y0 + 0.72 * (y1 - y0), z_ceil, style="can")
    # Glazed ceramic subway-tile wall wainscot along vanity wall + dark accent trim strip
    if vanity_side == "S":
        add_box(bm_sw, x0 + 0.04, x1 - 0.04, y0 + 0.008, y0 + 0.028, z0 + 0.022, z0 + 1.18)
        add_box(bm_sw, x0 + 0.04, x1 - 0.04, y1 - 0.020, y1 - 0.004, z0 + 0.022, z0 + 1.18)
    else:
        add_box(bm_sw, x0 + 0.008, x0 + 0.032, y0 + 0.04, y1 - 0.04, z0 + 0.02, z0 + 1.18)
    if vanity_side == "S":
        vy0, vy1 = y0 + 0.04, y0 + 0.62
        # Recessed dark toe-kick + shaker-paneled vanity cabinet w/ doors & brushed-steel pulls!
        add_box(bm_od, x0 + 0.26, x1 - 0.26, vy0, vy1 - 0.08, z0 + 0.022, z0 + 0.11)
        add_box(bm_ok, x0 + 0.25, x1 - 0.25, vy0, vy1, z0 + 0.11, z0 + 0.84)
        n_doors = max(4, int((x1 - x0 - 0.5) / 0.48))
        dw_v = (x1 - x0 - 0.54) / n_doors
        for kd in range(n_doors):
            da = x0 + 0.27 + kd * dw_v + 0.015
            db = x0 + 0.27 + (kd + 1) * dw_v - 0.015
            add_box(bm_ok, da, db, vy1 + 0.002, vy1 + 0.022, z0 + 0.14, z0 + 0.80)
            add_box(bm_od, da + 0.035, db - 0.035, vy1 + 0.022, vy1 + 0.028, z0 + 0.18, z0 + 0.76)
            px_h = db - 0.055 if kd % 2 == 0 else da + 0.055
            add_cyl(bm_st, px_h, vy1 + 0.042, z0 + 0.62, z0 + 0.72, 0.008, 0.008, segs=8)
        add_box(bm_pr, x0 + 0.22, x1 - 0.22, vy0, vy1 + 0.04, z0 + 0.842, z0 + 0.892)
        # Framed vanity mirror w/ dark oak border + brushed-nickel sconces & gooseneck faucets!
        add_box(bm_od, x0 + 0.26, x1 - 0.26, vy0, vy0 + 0.032, z0 + 1.02, z0 + 2.06)
        add_box(bm_mr, x0 + 0.32, x1 - 0.32, vy0 + 0.034, vy0 + 0.044, z0 + 1.08, z0 + 2.00)
        n_s = max(2, int((x1 - x0 - 0.6) / 1.05))
        for k in range(n_s):
            sx = x0 + 0.55 + k * ((x1 - x0 - 1.1) / max(1, n_s - 1))
            add_cyl(bm_pr, sx, vy0 + 0.34, z0 + 0.88, z0 + 0.915, 0.20, 0.22, segs=18)
            add_cyl(bm_ir, sx, vy0 + 0.34, z0 + 0.912, z0 + 0.918, 0.032, 0.032, segs=10)
            add_rod(bm_st, (sx, vy0 + 0.11, z0 + 0.89), (sx, vy0 + 0.11, z0 + 1.07), r=0.014, segs=10)
            add_rod(bm_st, (sx, vy0 + 0.11, z0 + 1.07), (sx, vy0 + 0.24, z0 + 1.03), r=0.012, segs=10)
            add_cyl(bm_st, sx + 0.26, vy0 + 0.14, z0 + 0.89, z0 + 1.04, 0.036, 0.036, segs=10)
            add_cyl(bm_em, sx, vy0 + 0.08, z0 + 2.09, z0 + 2.21, 0.06, 0.06, segs=10)
        n_st = max(2, int((x1 - x0 - 0.3) / 1.15))
        sw = (x1 - x0 - 0.20) / n_st
        for k in range(n_st):
            xa = x0 + 0.10 + k * sw
            if k > 0:
                add_box(bm_pt, xa - 0.02, xa + 0.02, y1 - 1.38, y1 - 0.02, z0 + 0.25, z0 + 2.05)
                add_cyl(bm_st, xa, y1 - 1.34, z0 + 0.02, z0 + 0.26, 0.022, 0.022, segs=8)
            add_box(bm_pt, xa + 0.06, xa + sw - 0.06, y1 - 1.38, y1 - 1.34, z0 + 0.25, z0 + 2.00)
            cx_t = xa + sw * 0.5
            add_cyl(bm_pr, cx_t, y1 - 0.48, z0 + 0.02, z0 + 0.42, 0.18, 0.20, segs=14)
            add_box(bm_pr, cx_t - 0.20, cx_t + 0.20, y1 - 0.26, y1 - 0.06, z0 + 0.42, z0 + 0.82)
    else:
        vx0, vx1 = x0 + 0.04, x0 + 0.62
        add_box(bm_ok, vx0, vx1, y0 + 0.25, y1 - 0.25, z0 + 0.02, z0 + 0.84)
        add_box(bm_pr, vx0, vx1 + 0.03, y0 + 0.22, y1 - 0.22, z0 + 0.84, z0 + 0.89)
        add_box(bm_mr, vx0, vx0 + 0.03, y0 + 0.30, y1 - 0.30, z0 + 1.06, z0 + 2.02)
        n_s = max(2, int((y1 - y0 - 0.6) / 1.05))
        for k in range(n_s):
            sy = y0 + 0.55 + k * ((y1 - y0 - 1.1) / max(1, n_s - 1))
            add_cyl(bm_pr, vx0 + 0.32, sy, z0 + 0.87, z0 + 0.90, 0.20, 0.20, segs=16)
            add_box(bm_st, vx0 + 0.08, vx0 + 0.28, sy - 0.02, sy + 0.02, z0 + 0.98, z0 + 1.02)
            add_box(bm_st, vx0 + 0.08, vx0 + 0.14, sy - 0.02, sy + 0.02, z0 + 0.89, z0 + 1.02)
            add_box(bm_st, vx0 + 0.04, vx0 + 0.12, sy + 0.28, sy + 0.38, z0 + 1.06, z0 + 1.24)  # Soap dispenser!
            add_cyl(bm_em, vx0 + 0.08, sy, z0 + 2.06, z0 + 2.18, 0.06, 0.06, segs=10)
        n_st = max(2, int((y1 - y0 - 0.3) / 1.15))
        sw = (y1 - y0 - 0.20) / n_st
        for k in range(n_st):
            ya = y0 + 0.10 + k * sw
            if k > 0:
                add_box(bm_pt, x1 - 1.38, x1 - 0.02, ya - 0.02, ya + 0.02, z0 + 0.25, z0 + 2.05)
                add_cyl(bm_st, x1 - 1.34, ya, z0 + 0.02, z0 + 0.26, 0.022, 0.022, segs=8)
            add_box(bm_pt, x1 - 1.38, x1 - 1.34, ya + 0.06, ya + sw - 0.06, z0 + 0.25, z0 + 2.00)
            cy_t = ya + sw * 0.5
            add_cyl(bm_pr, x1 - 0.48, cy_t, z0 + 0.02, z0 + 0.42, 0.18, 0.20, segs=14)
            add_box(bm_pr, x1 - 0.26, x1 - 0.06, cy_t - 0.20, cy_t + 0.20, z0 + 0.42, z0 + 0.82)


def add_potted_plant(bank, cx, cy, z0, scale=1.0):
    bm_tc = bank.bm("Int_Plants", "terracotta")
    bm_fg = bank.bm("Int_Plants", "foliage")
    add_cyl(bm_tc, cx, cy, z0, z0 + 0.38 * scale, 0.14 * scale, 0.20 * scale, segs=12)
    add_cyl(bm_fg, cx, cy, z0 + 0.36 * scale, z0 + 0.88 * scale, 0.22 * scale, 0.14 * scale, segs=10)
    add_cyl(bm_fg, cx, cy, z0 + 0.72 * scale, z0 + 1.18 * scale, 0.18 * scale, 0.05 * scale, segs=10)


# ==============================================================================
# COMPLETE 3-FLOOR WALKABLE FRATERNITY CHAPTER HOUSE INTERIOR
# ==============================================================================
def _add_slab_footprint(bm_floor, bm_ceil, z_fl, z_ceil, floor_num=1):
    """Build floor slabs and ceiling planes strictly matching the multi-wing footprint with >=15mm SAT clearance from Int_Walls!"""
    z_bot = 0.02 if floor_num == 1 else z_fl - 0.16
    # (1) 1928 Main N-S Wing (inset 0.345m inside exterior brick -> strictly clear of Int_Walls back=-0.32 & front=-0.36!)
    if floor_num in (2, 3):
        add_box(bm_floor, X_M_W + 0.345, X_M_E - 0.345, Y_M_S + 0.345, 74.76, z_bot, z_fl)
        add_box(bm_floor, X_M_W + 0.345, 323.20, 74.76, 79.40, z_bot, z_fl)
        add_box(bm_floor, 325.40, X_M_E - 0.345, 74.76, 79.40, z_bot, z_fl)
        add_box(bm_floor, X_M_W + 0.345, X_M_E - 0.345, 79.40, 88.17, z_bot, z_fl)
    else:
        add_box(bm_floor, X_M_W + 0.345, X_M_E - 0.345, Y_M_S + 0.345, 88.17, z_bot, z_fl)

    # (2) 1928 North Cross-Gable
    add_box(bm_floor, X_CG_W + 0.345, X_M_W + 0.345, Y_CG_S + 0.345, Y_CG_N - 0.345, z_bot, z_fl)

    # (3) 1928 Central Entry Gable + Recessed Connector (F1 & F2 only)
    if floor_num in (1, 2):
        add_box(bm_floor, X_EG_W + 0.345, X_M_W + 0.345, Y_EG_S + 0.345, Y_EG_N - 0.345, z_bot, z_fl)
        add_box(bm_floor, X_RC_W + 0.345, X_M_W + 0.345, Y_EG_N - 0.345, Y_CG_S + 0.345, z_bot, z_fl)

    # (4) 1928 East 1-Story Kitchen Wing (F1 only!)
    if floor_num == 1:
        add_box(bm_floor, X_M_E - 0.345, X_KIT_E - 0.345, Y_KIT_S + 0.345, Y_KIT_N - 0.345, z_bot, z_fl)

    # (5) Connector Hyphen (F1 & F2 full width; F3 East roof-gallery!)
    if floor_num in (1, 2):
        add_box(bm_floor, X_HYP_W + 0.345, X_HYP_E - 0.345, Y_HYP_S - 0.03, Y_HYP_N + 0.03, z_bot, z_fl)
    else:
        add_box(bm_floor, 323.945, X_HYP_E - 0.345, Y_HYP_S - 0.03, Y_HYP_N - 0.03, z_bot, z_fl)

    # (6) 1970 North Addition + SE step-corner floor fill + East Stair Annex (F1 & F2)
    add_box(bm_floor, X_N_W + 0.345, X_N_E - 0.345, Y_N_S + 0.345, Y_N_N - 0.345, z_bot, z_fl)
    if floor_num in (1, 2):
        add_box(bm_floor, 323.10, X_N_E - 0.345, 93.77, Y_N_S + 0.345, z_bot, z_fl)
    if floor_num == 1:
        add_box(bm_floor, X_N_E - 0.345, X_EST_E - 0.345, 95.945, 103.255, z_bot, z_fl)
    elif floor_num == 2:
        add_box(bm_floor, X_N_E - 0.345, X_EST_E - 0.345, 100.24, 103.255, z_bot, z_fl)

    # Ceilings (strictly inset >=18mm inside floor slab & wall planes -> ZERO Int_Ceilings vs Int_Floors SAT overlaps!)
    if bm_ceil is not None:
        zc0, zc1 = z_ceil, z_ceil + 0.04
        if floor_num in (1, 2):
            add_box(bm_ceil, X_M_W + 0.36, X_M_E - 0.36, Y_M_S + 0.36, 74.80, zc0, zc1)
            add_box(bm_ceil, X_M_W + 0.36, 323.18, 74.80, 79.40, zc0, zc1)
            add_box(bm_ceil, 325.42, X_M_E - 0.36, 74.80, 79.40, zc0, zc1)
            add_box(bm_ceil, X_M_W + 0.36, X_M_E - 0.36, 79.42, 88.14, zc0, zc1)
            add_box(bm_ceil, X_CG_W + 0.36, X_M_W + 0.36, Y_CG_S + 0.36, Y_CG_N - 0.04, zc0, zc1)
            add_box(bm_ceil, X_EG_W + 0.36, X_M_W + 0.36, Y_EG_S + 0.36, Y_EG_N - 0.36, zc0, zc1)
            add_box(bm_ceil, X_RC_W + 0.36, X_M_W + 0.36, Y_EG_N - 0.36, Y_CG_S + 0.36, zc0, zc1)
            add_box(bm_ceil, X_HYP_W + 0.36, X_HYP_E - 0.36, Y_HYP_S + 0.04, Y_HYP_N - 0.04, zc0, zc1)
            # 1970 North Wing ceiling + watertight bridge across SE step-corner & East Stair Annex wall (ZERO daylight ceiling sliver!)
            add_box(bm_ceil, X_N_W + 0.36, X_N_E - 0.36, Y_N_S + 0.37, Y_N_N - 0.36, zc0, zc1)
            add_box(bm_ceil, X_N_E - 0.36, X_N_E - 0.24, 95.55, Y_N_N - 0.36, zc0, zc1)
            add_box(bm_ceil, 323.16, X_N_E - 0.38, Y_HYP_N - 0.04, Y_N_S + 0.37, zc0, zc1)
            if floor_num == 1:
                add_box(bm_ceil, X_M_E - 0.30, X_KIT_E - 0.36, Y_KIT_S + 0.36, Y_KIT_N - 0.36, zc0, zc1)
            elif floor_num == 2:
                # Close the south stairwell ceiling soffit above 2F->3F stair start (leaves descending 2F->3F treads clearly visible!)
                add_box(bm_ceil, 323.18, 325.42, 74.80, 75.55, zc0, zc1)
        else:
            # F3 Collar-tie attic ceilings cleanly inset strictly below outer steep slate roofs (incl. over 3F Grand Stairwell!)
            add_box(bm_ceil, X_M_W + 1.85, X_M_E - 1.85, Y_M_S + 0.36, 87.20, zc0, zc1)
            add_box(bm_ceil, X_CG_W + 0.36, X_M_W + 1.85, Y_CG_S + 1.40, Y_CG_N - 1.40, zc0, zc1)
            add_box(bm_ceil, 323.94, X_HYP_E - 0.36, Y_HYP_S + 0.04, Y_HYP_N - 0.08, 9.28, 9.32)
            add_box(bm_ceil, X_N_W + 0.36, X_N_E - 0.36, Y_N_S + 1.55, Y_N_N - 1.55, zc0, zc1)


def build_floor_1(bank):
    """Floor 1 (Z=0.60..3.80 m): Tudor Entry Foyer & Grand Stair, Great Room, Dining Hall, Commercial Kitchen,
    Wood-Paneled Library, Brotherhood Rec/Game Room, Formal Chapter Room, 1F Restroom & East Stair."""
    z0, zc = Z_FL_1, Z_CEIL_1
    bm_wd_fl = bank.bm("Int_Floors", "wood_floor")
    bm_sl_fl = bank.bm("Int_Floors", "foyer_slate")
    bm_kt_fl = bank.bm("Int_Floors", "tile_kitchen")
    bm_cp_bg = bank.bm("Int_Floors", "carpet_burgundy")
    bm_cp_sl = bank.bm("Int_Floors", "carpet_slate")
    bm_cl = bank.bm("Int_Ceilings", "plaster_ceil")
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_ow = bank.bm("Int_FurnWood", "oak_warm")
    bm_ss = bank.bm("Int_KitchenSteel", "stainless")
    bm_ir = bank.bm("Int_Hardware", "iron")
    bm_bs = bank.bm("Int_Hardware", "brass")
    bm_pr = bank.bm("Int_BathPorcelain", "porcelain")
    bm_rg = bank.bm("Int_Rugs", "rug_persian")
    bm_fp = bank.bm("Int_FurnFabric", "felt_purple")
    bm_pp = bank.bm("Int_FurnFabric", "pingpong_blue")
    bm_cr = bank.bm("Int_Crest", "crest")
    bm_sc = bank.bm("Int_Screens", "screen_dark")
    bm_lg = bank.bm("Int_Lighting", "lamp_green")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")
    bm_ex = bank.bm("Int_Lighting", "exit_green")

    _add_slab_footprint(bm_wd_fl, bm_cl, z0, zc, floor_num=1)

    # ------------------------------------------------------------------
    # A. CENTRAL TUDOR ENTRY FOYER & GRAND OPEN OAK STAIRCASE (X=318.14..326.6, Y=73.4..80.5)
    # ------------------------------------------------------------------
    add_box(bm_sl_fl, X_EG_W + 0.38, 326.60, Y_EG_S + 0.38, Y_CG_S - 0.036, z0 + 0.012, z0 + 0.022)
    # Framed Delt Crest medallion inlaid/hung in Foyer + welcome runner rug + dark oak welcome bench & console + lantern chandelier
    add_box(bm_cp_bg, 318.45, 322.80, 75.10, 76.50, z0 + 0.018, z0 + 0.026)
    add_box(bm_ok, 321.55, 322.15, 73.80, 74.35, z0 + 0.02, z0 + 0.46)
    add_box(bm_ok, 319.80, 321.10, 78.60, 79.10, z0 + 0.02, z0 + 0.78)
    add_potted_plant(bank, 319.10, 74.20, z0 + 0.02, scale=1.05)
    add_potted_plant(bank, 319.10, 77.45, z0 + 0.02, scale=1.05)
    add_tudor_chandelier(bank, 320.90, 75.80, zc, drop=0.85, radius=0.38, n_lamps=4)
    # Clean dark-oak stairwell ceiling fascia trim + plaster soffit skirt around 2F stair cutout (Z=3.74..4.02)
    bm_pl_f = bank.bm("Int_Walls", "plaster")
    add_box(bm_pl_f, 323.16, 323.22, 74.72, 79.48, zc - 0.02, Z_FL_2 + 0.01)
    add_box(bm_pl_f, 325.38, 325.44, 74.72, 79.48, zc - 0.02, Z_FL_2 + 0.01)
    add_box(bm_pl_f, 323.22, 325.38, 74.715, 74.75, zc - 0.02, Z_FL_2 + 0.01)
    add_box(bm_pl_f, 323.22, 325.38, 79.435, 79.48, zc - 0.02, Z_FL_2 + 0.01)
    add_box(bm_ok, 323.12, 325.48, 74.70, 74.84, zc - 0.08, zc)
    add_box(bm_ok, 323.12, 325.48, 79.36, 79.50, zc - 0.08, zc)
    add_box(bm_ok, 323.12, 323.26, 74.84, 79.36, zc - 0.08, zc)
    add_box(bm_ok, 325.34, 325.48, 74.84, 79.36, zc - 0.08, zc)
    # Framed Gamma Lambda chapter composite plaque on East Foyer wall
    add_framed_art(bank, 330.34, 77.60, z0 + 1.85, w=1.40, h=0.90, face="W", mat_bg="fab_purple", mat_accent="fab_gold")
    # Grand Monolithic Tudor Oak Staircase climbing cleanly from 1F (0.60) -> 2F (4.00) along X=323.4..325.2, Y=75.0..79.2!
    add_monolithic_stair(bank, 323.45, 75.00, 1.75, 4.10, z0 + 0.02, Z_FL_2, dir_axis="+Y")
    # Partition separating Foyer/Stair from East Commercial Kitchen (X=330.40, Y=73.4..87.2) with serving pass-through!
    add_int_wall(bank, 330.36, 330.50, 73.40, 87.20, z0, zc, door_at=75.40, door_w=1.05, door_leaf=True, wainscot_h=1.15)
    # Serving pantry divider between Foyer East & Dining Hall
    add_int_wall(bank, 326.60, 330.36, 73.34, 73.48, z0, zc, door_at=328.50, door_w=1.40, door_leaf=False, wainscot_h=1.15)
    # Wide cased Tudor oak archways into Great Room (North) & Dining Hall (South)
    add_int_wall(bank, 325.44, 330.34, 80.44, 80.58, z0, zc, door_at=327.90, door_w=2.40, door_leaf=False, wainscot_h=1.15)
    add_int_wall(bank, X_M_W + 0.34, 326.60, 73.34, 73.48, z0, zc, door_at=324.20, door_w=2.20, door_leaf=False, wainscot_h=1.15)

    # ------------------------------------------------------------------
    # B. GRAND CHAPTER LIVING / GREAT ROOM (1928 North Cross-Gable + Central Hall, Y=80.5..88.2)
    # Lit by the 3 iconic West round-arched windows!
    # ------------------------------------------------------------------
    # Dark oak coffered Tudor ceiling beams running E-W + full-span South header girder strictly inside Y_CG_S+0.36=80.86 (ZERO exterior poke-through!)
    add_box(bm_ok, X_CG_W + 0.38, 330.32, 80.88, 81.10, zc - 0.26, zc - 0.016)
    for by in (82.00, 84.00, 86.00, 87.60):
        add_box(bm_ok, X_CG_W + 0.38, 330.32, by - 0.11, by + 0.11, zc - 0.24, zc - 0.016)
    for bx in (318.96, 322.60, 326.40):
        add_box(bm_ok, bx - 0.10, bx + 0.10, 81.11, 88.08, zc - 0.20, zc - 0.016)
    # Monumental Carved Limestone Tudor Fireplace directly beneath the central brick ridge chimney (X=326.2, Y=83.4)!
    add_box(bm_ok, 325.60, 326.90, 82.26, 84.54, z0 + 0.008, zc - 0.016)  # Structural chimney breast pier
    add_fireplace_hearth(bank, 325.60, 83.40, z0, face="W")
    # Rich woven Persian Oriental Rug centered before the hearth & 3 round-arched windows (explicit UV mapping!)
    add_uv_quad(bm_rg, (317.80, 81.80, z0 + 0.014), (323.80, 81.80, z0 + 0.014),
                (323.80, 86.80, z0 + 0.014), (317.80, 86.80, z0 + 0.014))
    # Paired Cognac-Leather Chesterfield Sofas & Wingback Armchairs (8mm above rug quad -> ZERO SAT overlap!)
    add_chesterfield_sofa(bank, 321.20, 82.45, z0 + 0.024, yaw_deg=0.0, width=2.30, mat="leather_cognac")
    add_chesterfield_sofa(bank, 321.20, 86.25, z0 + 0.024, yaw_deg=180.0, width=2.30, mat="leather_cognac")
    add_chesterfield_sofa(bank, 318.45, 84.35, z0 + 0.024, yaw_deg=-90.0, width=1.10, mat="leather_cognac")
    # Solid oak Tudor coffee table + hardcover books
    add_box(bm_ok, 320.20, 322.20, 83.85, 84.85, z0 + 0.42, z0 + 0.47)
    add_box(bank.bm("Int_FurnFabric", "fab_purple"), 320.80, 321.18, 84.18, 84.48, z0 + 0.47, z0 + 0.51)
    add_box(bank.bm("Int_FurnFabric", "fab_gold"), 320.84, 321.14, 84.22, 84.44, z0 + 0.51, z0 + 0.54)
    # Framed chapter composite & Purdue heritage portraits along North & East Great Room walls
    add_framed_art(bank, 323.00, 88.12, z0 + 1.95, w=1.15, h=0.78, face="S", mat_bg="fab_navy", mat_accent="fab_gold")
    add_framed_art(bank, 330.34, 82.60, z0 + 1.95, w=1.20, h=0.82, face="W", mat_bg="fab_purple", mat_accent="fab_gold")
    for (tx, ty) in ((320.32, 83.95), (322.08, 83.95), (320.32, 84.75), (322.08, 84.75)):
        add_cyl(bm_ok, tx, ty, z0 + 0.024, z0 + 0.42, 0.032, 0.024, segs=10)
    # Baby Grand / Upright Oak Piano + bench on East side of Great Room (X=327.6..329.8, Y=84.4..87.2)
    add_box(bm_ok, 328.40, 329.90, 84.60, 86.40, z0 + 0.02, z0 + 1.24)
    add_box(bm_pr, 328.18, 328.42, 84.72, 86.28, z0 + 0.72, z0 + 0.78)
    add_box(bm_ok, 327.45, 327.95, 85.00, 86.00, z0 + 0.46, z0 + 0.52)
    for (bx, by) in ((327.50, 85.06), (327.90, 85.06), (327.50, 85.94), (327.90, 85.94)):
        add_cyl(bm_ok, bx, by, z0 + 0.010, z0 + 0.46, 0.022, 0.018, segs=8)
    # Built-in trophy/composite oak shelving along North wall (Y=87.74 strictly clear of Y=88.14 wall -> ZERO SAT overlap!)
    add_bookshelf_unit(bank, 319.40, 87.74, z0 + 0.008, yaw_deg=180.0, width=2.40, height=2.25)
    add_tudor_chandelier(bank, 320.80, 84.35, zc, drop=0.86, radius=0.52, n_lamps=6)
    add_tudor_chandelier(bank, 328.20, 84.35, zc, drop=0.86, radius=0.44, n_lamps=6)

    # ------------------------------------------------------------------
    # C. FORMAL FRATERNITY DINING HALL (1928 South Wing, X=321.84..330.46, Y=63.34..73.34)
    # Lit by 3 tall West windows onto SW Stone Terrace + South windows flanking monumental external chimney!
    # ------------------------------------------------------------------
    # Dark oak Tudor beams across Dining Hall ceiling
    for by in (65.20, 67.60, 70.00, 72.20):
        add_box(bm_ok, X_M_W + 0.38, X_M_E - 0.38, by - 0.11, by + 0.11, zc - 0.24, zc - 0.016)
    # 2nd Monumental Limestone Fireplace on South wall directly beneath external South brick chimney (X=326.8, Y=63.42)!
    add_fireplace_hearth(bank, 326.80, Y_M_S + 0.42, z0, face="N")
    # 4 Long Solid-Oak Fraternity Banquet Dining Tables + 32 Sculpted Tudor Oak/Leather Dining Chairs!
    for (tx, ty) in ((324.20, 66.20), (324.20, 70.20), (328.10, 66.20), (328.10, 70.20)):
        add_box(bm_ow, tx - 1.35, tx + 1.35, ty - 0.58, ty + 0.58, z0 + 0.74, z0 + 0.79)
        for lx in (tx - 1.12, tx + 1.12):
            add_box(bm_ok, lx - 0.08, lx + 0.08, ty - 0.44, ty + 0.44, z0, z0 + 0.74)
        for sx in (tx - 0.90, tx - 0.30, tx + 0.30, tx + 0.90):
            add_tudor_chair(bank, sx, ty - 0.88, z0, yaw_deg=0.0, wood_mat="oak_dark", seat_mat="leather_cognac")
            add_tudor_chair(bank, sx, ty + 0.88, z0, yaw_deg=180.0, wood_mat="oak_dark", seat_mat="leather_cognac")
            # Crisp white porcelain dinner plates & gold centerpiece accents along banquet table!
            add_cyl(bm_pr, sx, ty - 0.34, z0 + 0.79, z0 + 0.808, 0.13, 0.14, segs=14)
            add_cyl(bm_pr, sx, ty + 0.34, z0 + 0.79, z0 + 0.808, 0.13, 0.14, segs=14)
        add_cyl(bm_bs, tx, ty, z0 + 0.79, z0 + 0.96, 0.055, 0.032, segs=10)
        add_cyl(bm_em, tx, ty, z0 + 0.96, z0 + 1.06, 0.025, 0.025, segs=10)
    # Oak buffet sideboard along East Dining wall + twin wrought-iron chandeliers
    add_box(bm_ok, X_M_E - 0.92, X_M_E - 0.38, 66.40, 70.00, z0, z0 + 0.90)
    add_tudor_chandelier(bank, 326.15, 66.20, zc, drop=0.88, radius=0.48, n_lamps=6)
    add_tudor_chandelier(bank, 326.15, 70.20, zc, drop=0.88, radius=0.48, n_lamps=6)

    # ------------------------------------------------------------------
    # D. COMMERCIAL CHAPTER KITCHEN & SERVING PANTRY (East 1-Story Annex, X=330.5..334.28, Y=73.5..86.8)
    # ------------------------------------------------------------------
    add_box(bm_kt_fl, 330.52, X_KIT_E - 0.38, Y_KIT_S + 0.38, Y_KIT_N - 0.38, z0 + 0.008, z0 + 0.020)
    # Stainless Steel Commercial 6-Burner Range Line + Crossed Cast-Iron Grates + Red Knobs + Cookware + Exhaust Hood!
    bm_kr = bank.bm("Int_Hardware", "knob_red")
    bm_cpk = bank.bm("Int_Hardware", "copper_dark")
    add_box(bm_ss, 330.56, 331.40, 77.50, 82.80, z0 + 0.022, z0 + 0.88)
    # Recessed oven doors w/ dark gasket frame & brushed handles on front (+X) face
    for oy in (78.5, 80.2, 81.9):
        add_box(bm_ir, 331.40, 331.425, oy - 0.70, oy + 0.70, z0 + 0.10, z0 + 0.68)
        add_box(bm_ss, 331.425, 331.455, oy - 0.66, oy + 0.66, z0 + 0.14, z0 + 0.64)
        add_rod(bm_ir, (331.50, oy - 0.52, z0 + 0.58), (331.50, oy + 0.52, z0 + 0.58), r=0.016, segs=8)
    for idx_b, by in enumerate((78.1, 79.0, 79.9, 80.8, 81.7, 82.4)):
        # Crossed cast-iron spider grates + burner ring + bright red commercial control dials!
        add_box(bm_ir, 330.66, 331.32, by - 0.32, by + 0.32, z0 + 0.882, z0 + 0.905)
        add_box(bm_ir, 330.68, 331.30, by - 0.03, by + 0.03, z0 + 0.905, z0 + 0.935)
        add_box(bm_ir, 330.96, 331.02, by - 0.30, by + 0.30, z0 + 0.905, z0 + 0.935)
        add_cyl(bm_ir, 330.99, by, z0 + 0.905, z0 + 0.935, 0.15, 0.13, segs=12)
        add_cyl(bm_kr, 331.43, by - 0.14, z0 + 0.76, z0 + 0.82, 0.028, 0.024, segs=10)
        add_cyl(bm_ir, 331.43, by + 0.14, z0 + 0.76, z0 + 0.82, 0.026, 0.022, segs=10)
    # Stainless stockpot & dark copper saute skillet sitting on burners!
    add_cyl(bm_ss, 330.99, 79.0, z0 + 0.936, z0 + 1.24, 0.17, 0.17, segs=16)
    add_cyl(bm_ir, 330.99, 79.0, z0 + 1.24, z0 + 1.26, 0.175, 0.175, segs=16)
    add_cyl(bm_cpk, 330.99, 80.8, z0 + 0.936, z0 + 1.03, 0.16, 0.18, segs=16)
    add_rod(bm_ir, (331.16, 80.8, z0 + 1.01), (331.44, 80.8, z0 + 1.06), r=0.014, segs=8)
    # Overhead stainless commercial exhaust hood + stainless backsplash + wall-mounted pot shelf w/ stacked plates + 3 LED troffers!
    add_box(bm_ss, 330.50, 330.56, 77.30, 83.00, z0 + 0.88, z0 + 2.15)
    add_box(bm_ss, 330.54, 331.65, 77.30, 83.00, z0 + 2.15, z0 + 2.75)
    add_box(bm_em, 330.70, 331.45, 77.60, 82.70, z0 + 2.13, z0 + 2.15)
    # Wall-mounted stainless plate/pot shelf along West wall south of range (Y=75.0..77.1)
    add_box(bm_ss, 330.54, 330.94, 75.00, 77.10, z0 + 1.56, z0 + 1.60)
    for py_st in (75.40, 76.00, 76.60):
        add_cyl(bm_pr, 330.74, py_st, z0 + 1.602, z0 + 1.76, 0.13, 0.135, segs=14)
    for ky_l in (76.20, 80.20, 84.20):
        add_ceiling_fixture(bank, 332.55, ky_l, zc, style="troffer", length=1.35)
    # Center Stainless Prep Island + Butcher-Block Cutting Boards & Stainless Stockpots!
    add_box(bm_ss, 332.15, 333.15, 77.80, 82.60, z0 + 0.86, z0 + 0.92)
    add_box(bm_ss, 332.22, 333.08, 77.88, 82.52, z0 + 0.24, z0 + 0.28)
    add_box(bm_ow, 332.35, 332.95, 78.60, 79.40, z0 + 0.922, z0 + 0.962)
    add_box(bm_ow, 332.35, 332.95, 81.00, 81.80, z0 + 0.922, z0 + 0.962)
    add_cyl(bm_ss, 332.65, 80.20, z0 + 0.922, z0 + 1.18, 0.16, 0.16, segs=14)
    for (lx, ly) in ((332.22, 77.88), (333.08, 77.88), (332.22, 82.52), (333.08, 82.52)):
        add_cyl(bm_ss, lx, ly, z0 + 0.022, z0 + 0.86, 0.025, 0.025, segs=8)
    # Twin Stainless Double-Door Commercial Reach-In Refrigerators along North Kitchen wall + clean NW plaster corner cap!
    add_box(bank.bm("Int_Walls", "plaster"), 330.50, 330.86, 86.78, 86.88, z0 + 0.032, zc - 0.016)
    for rx in (331.05, 332.60):
        add_box(bm_ss, rx, rx + 1.30, 85.75, 86.72, z0 + 0.022, z0 + 2.12)
        add_box(bm_ir, rx + 0.62, rx + 0.68, 85.71, 85.75, z0 + 0.15, z0 + 2.02)
    # Recessed Double-Basin Stainless Commercial Dishwashing Sink w/ Splash Guard, Drains & Gooseneck Pre-Rinse Sprayer!
    sx0, sx1 = 333.44, X_KIT_E - 0.37
    # Drainboards North & South + center divider + front/back rims framing 2 REAL recessed basins (Y=79.1..80.1 & 80.3..81.3)!
    add_box(bm_ss, sx0, sx1, 78.20, 79.10, z0 + 0.84, z0 + 0.90)
    add_box(bm_ss, sx0, sx1, 81.30, 82.40, z0 + 0.84, z0 + 0.90)
    add_box(bm_ss, sx0, sx0 + 0.08, 79.10, 81.30, z0 + 0.62, z0 + 0.90)
    add_box(bm_ss, sx1 - 0.10, sx1, 79.10, 81.30, z0 + 0.62, z0 + 0.90)
    add_box(bm_ss, sx0 + 0.08, sx1 - 0.10, 80.14, 80.26, z0 + 0.62, z0 + 0.90)
    # Recessed basin bottoms & dark drain strainers
    add_box(bm_ss, sx0 + 0.08, sx1 - 0.10, 79.10, 80.14, z0 + 0.62, z0 + 0.66)
    add_box(bm_ss, sx0 + 0.08, sx1 - 0.10, 80.26, 81.30, z0 + 0.62, z0 + 0.66)
    add_cyl(bm_ir, 0.5 * (sx0 + sx1), 79.62, z0 + 0.66, z0 + 0.672, 0.055, 0.055, segs=12)
    add_cyl(bm_ir, 0.5 * (sx0 + sx1), 80.78, z0 + 0.66, z0 + 0.672, 0.055, 0.055, segs=12)
    # Stainless backsplash rail + curved gooseneck pre-rinse sprayer & dual tap handles!
    add_box(bm_ss, sx1 - 0.05, sx1, 78.20, 82.40, z0 + 0.90, z0 + 1.06)
    add_cyl(bm_ss, sx1 - 0.07, 80.20, z0 + 0.90, z0 + 1.00, 0.028, 0.024, segs=10)
    add_rod(bm_ss, (sx1 - 0.07, 80.20, z0 + 1.00), (sx1 - 0.09, 80.20, z0 + 1.46), r=0.016, segs=10)
    add_rod(bm_ss, (sx1 - 0.09, 80.20, z0 + 1.46), (sx1 - 0.28, 80.20, z0 + 1.50), r=0.015, segs=10)
    add_rod(bm_ss, (sx1 - 0.28, 80.20, z0 + 1.50), (sx1 - 0.38, 80.20, z0 + 1.30), r=0.015, segs=10)
    add_cyl(bm_ir, sx1 - 0.38, 80.20, z0 + 1.24, z0 + 1.32, 0.032, 0.020, segs=10)
    for ty_h in (80.06, 80.34):
        add_rod(bm_ss, (sx1 - 0.07, ty_h, z0 + 0.96), (sx1 - 0.16, ty_h, z0 + 0.96), r=0.010, segs=8)
    for ly in (78.30, 80.20, 82.30):
        add_cyl(bm_ss, sx0 + 0.06, ly, z0 + 0.022, z0 + 0.84, 0.024, 0.024, segs=8)
        add_cyl(bm_ss, sx1 - 0.06, ly, z0 + 0.022, z0 + 0.84, 0.024, 0.024, segs=8)

    # ------------------------------------------------------------------
    # E. WOOD-PANELED CHAPTER LIBRARY / STUDY & SIDE VESTIBULE (Hyphen, Y=88.2..93.8)
    # ------------------------------------------------------------------
    # Partition separating Great Room from Hyphen w/ wide doorway + North Hyphen wall into 1970 Addition
    add_int_wall(bank, X_HYP_W + 0.34, X_HYP_E - 0.34, 88.14, 88.28, z0, zc, door_at=324.40, door_w=1.80, door_leaf=False, wainscot_h=1.15)
    add_int_wall(bank, X_HYP_W + 0.34, X_HYP_E - 0.34, 93.74, 93.88, z0, zc, door_at=322.90, door_w=1.80, door_leaf=False, wainscot_h=1.15)
    # Separate West Side Vestibule (X=315.84..318.80, Y=88.28..91.30) from Quiet Chapter Library (X=318.80..326.80) & 1F Guest Bath (X=326.80..330.44)!
    add_int_wall(bank, 318.80, 318.94, 88.28, 91.30, z0, zc, door_at=89.80, door_w=1.05, door_leaf=True)
    add_int_wall(bank, 326.70, 326.84, 88.28, 93.74, z0, zc, door_at=91.00, door_w=0.92, door_leaf=True)
    # Quiet Chapter Library (X=318.94..326.70, Y=88.28..93.74): Burgundy carpet, bookshelves (both facing INTO room!), study table!
    add_box(bm_cp_bg, 318.98, 326.66, 88.32, 93.70, z0 + 0.008, z0 + 0.020)
    add_bookshelf_unit(bank, 321.20, 88.62, z0 + 0.016, yaw_deg=0.0, width=3.20, height=2.30)
    add_bookshelf_unit(bank, 322.20, 93.40, z0 + 0.016, yaw_deg=180.0, width=2.80, height=2.30)
    # Long solid-oak Library Study Table + 3 glowing emerald-green banker's lamps + 6 sculpted leather study chairs!
    add_box(bm_ok, 320.20, 324.40, 90.55, 91.75, z0 + 0.74, z0 + 0.79)
    for lx in (320.45, 324.15):
        add_box(bm_ok, lx - 0.08, lx + 0.08, 90.68, 91.62, z0 + 0.016, z0 + 0.74)
    for sx in (320.90, 322.30, 323.70):
        add_tudor_chair(bank, sx, 90.22, z0 + 0.016, yaw_deg=0.0, wood_mat="oak_dark", seat_mat="leather_dark")
        add_tudor_chair(bank, sx, 92.08, z0 + 0.016, yaw_deg=180.0, wood_mat="oak_dark", seat_mat="leather_dark")
        # Classic brass & curved deep-emerald-glass banker's lamp w/ stepped pedestal, arched arm & warm glowing bulb underneath!
        add_cyl(bm_bs, sx, 91.15, z0 + 0.792, z0 + 0.822, 0.072, 0.062, segs=14)
        add_cyl(bm_bs, sx, 91.15, z0 + 0.822, z0 + 1.07, 0.016, 0.014, segs=10)
        add_cyl(bm_bs, sx, 91.15, z0 + 1.07, z0 + 1.11, 0.032, 0.024, segs=10)
        # Curved arched emerald-glass banker's shade (faceted half-cylinder hood oriented along table!) + warm bulb underneath
        add_box(bm_lg, sx - 0.135, sx + 0.135, 91.05, 91.25, z0 + 1.06, z0 + 1.115)
        add_box(bm_lg, sx - 0.125, sx + 0.125, 91.08, 91.22, z0 + 1.115, z0 + 1.148)
        add_box(bm_bs, sx - 0.145, sx - 0.135, 91.06, 91.24, z0 + 1.058, z0 + 1.132)
        add_box(bm_bs, sx + 0.135, sx + 0.145, 91.06, 91.24, z0 + 1.058, z0 + 1.132)
        add_sphere(bm_em, sx, 91.15, z0 + 1.04, radius=0.028, segs=10, rings=8)
    # Twin brass/frosted-glass semi-flush ceiling fixtures in Library + framed composite plaque (strictly clear of Y=91.0 door!)
    add_ceiling_fixture(bank, 321.20, 91.15, zc, style="drum")
    add_ceiling_fixture(bank, 323.60, 91.15, zc, style="drum")
    add_framed_art(bank, 326.68, 89.45, z0 + 1.88, w=1.05, h=0.72, face="W", mat_bg="fab_forest", mat_accent="fab_gold")
    # 1F Guest Restroom / Powder Room (vanity on solid South wall -> West door & East window 100% unobstructed!)
    add_bathroom_suite(bank, 326.86, 330.42, 88.30, 93.72, z0, zc, vanity_side="S")

    # ------------------------------------------------------------------
    # F. 1970 NORTH ADDITION FLOOR 1 — BROTHERHOOD REC ROOM (WEST) & CHAPTER ROOM (EAST)
    # ------------------------------------------------------------------
    add_int_wall(bank, 323.00, 323.14, Y_N_S + 0.34, Y_N_N - 0.34, z0, zc, door_at=98.80, door_w=1.40, door_leaf=True, wainscot_h=1.10)
    # (1) Brotherhood Rec / Game Lounge (X=313.16..323.00, Y=94.16..103.44): Striated slate carpet!
    add_box(bm_cp_sl, X_N_W + 0.38, 322.96, Y_N_S + 0.38, Y_N_N - 0.38, z0 + 0.008, z0 + 0.020)
    # Purdue Purple-Felt Billiard / Pool Table (recessed felt below oak rails, 6 dark pockets, billiard balls, 2 cues!)
    add_box(bm_ok, 315.30, 318.10, 95.90, 97.50, z0 + 0.68, z0 + 0.81)
    add_box(bm_fp, 315.46, 317.94, 96.06, 97.34, z0 + 0.81, z0 + 0.825)
    # 4 raised oak cushion rails surrounding recessed felt!
    add_box(bm_ok, 315.30, 318.10, 95.90, 96.06, z0 + 0.81, z0 + 0.865)
    add_box(bm_ok, 315.30, 318.10, 97.34, 97.50, z0 + 0.81, z0 + 0.865)
    add_box(bm_ok, 315.30, 315.46, 96.06, 97.34, z0 + 0.81, z0 + 0.865)
    add_box(bm_ok, 317.94, 318.10, 96.06, 97.34, z0 + 0.81, z0 + 0.865)
    # 6 corner & side pockets + cue ball & racked balls + 2 cues resting cleanly on rail!
    for (px_p, py_p) in ((315.44, 96.04), (316.70, 96.02), (317.96, 96.04), (315.44, 97.36), (316.70, 97.38), (317.96, 97.36)):
        add_cyl(bm_ir, px_p, py_p, z0 + 0.820, z0 + 0.872, 0.072, 0.072, segs=12)
    add_sphere(bm_pr, 316.05, 96.70, z0 + 0.855, radius=0.030, segs=12, rings=8)
    for row in range(4):
        for col_i in range(row + 1):
            bx_b = 317.20 + row * 0.064
            by_b = 96.70 + (col_i - row * 0.5) * 0.068
            add_sphere(bm_bs if (row + col_i) % 2 == 0 else bm_ir, bx_b, by_b, z0 + 0.855, radius=0.029, segs=12, rings=8)
    add_rod(bm_ow, (315.55, 95.98, z0 + 0.88), (317.05, 95.98, z0 + 0.88), r=0.012, segs=8)
    for (lx, ly) in ((315.48, 96.08), (317.92, 96.08), (315.48, 97.32), (317.92, 97.32)):
        add_cyl(bm_ok, lx, ly, z0 + 0.016, z0 + 0.70, 0.065, 0.055, segs=12)
    # Overhead 3-shade brass billiard light bar SUSPENDED cleanly from ceiling by 2 vertical brass downrods!
    add_rod(bm_bs, (315.90, 96.70, zc - 0.95), (317.50, 96.70, zc - 0.95), r=0.020, segs=8)
    for rx_d in (316.20, 317.20):
        add_rod(bm_bs, (rx_d, 96.70, zc - 0.95), (rx_d, 96.70, zc), r=0.014, segs=8)
        add_cyl(bm_bs, rx_d, 96.70, zc - 0.05, zc, 0.06, 0.08, segs=10)
    for px_b in (316.05, 316.70, 317.35):
        add_cyl(bm_em, px_b, 96.70, zc - 1.15, zc - 0.95, 0.16, 0.07, segs=14)
    # Championship Blue Ping-Pong Table (X=319.4..322.1, Y=95.6..97.2) + White Net
    add_box(bm_pp, 319.35, 322.05, 95.65, 97.18, z0 + 0.74, z0 + 0.78)
    add_box(bm_pr, 320.68, 320.72, 95.60, 97.23, z0 + 0.78, z0 + 0.93)
    for (lx, ly) in ((319.65, 95.85), (321.75, 95.85), (319.65, 96.98), (321.75, 96.98)):
        add_cyl(bm_ir, lx, ly, z0 + 0.016, z0 + 0.74, 0.025, 0.025, segs=8)
    # Dark-Leather TV / Game Lounge Sectional + Wall-Mounted 85" Flat-Screen TV (North side, Y=99.6..103.2)
    add_chesterfield_sofa(bank, 316.80, 100.20, z0 + 0.016, yaw_deg=0.0, width=2.80, mat="leather_dark")
    add_chesterfield_sofa(bank, 314.60, 101.60, z0 + 0.016, yaw_deg=-90.0, width=1.80, mat="leather_dark")
    add_box(bm_ok, 315.80, 317.80, 101.10, 101.85, z0 + 0.40, z0 + 0.45)
    # 75" Flat-Screen TV centered cleanly on pier between North windows (20 cm plaster gap on BOTH sides!)
    add_box(bm_ir, 315.96, 317.64, 103.32, 103.40, z0 + 1.22, z0 + 2.28)
    add_box(bm_sc, 316.02, 317.58, 103.29, 103.33, z0 + 1.28, z0 + 2.22)
    # Oak Snack / Wet Bar Counter along East wall of Rec Room (X=321.4..322.9, Y=99.8..102.8)
    add_box(bm_ok, 321.85, 322.92, 99.80, 102.80, z0 + 0.016, z0 + 1.02)
    add_box(bm_pr, 321.75, 322.96, 99.75, 102.85, z0 + 1.02, z0 + 1.07)
    for sy in (100.35, 101.30, 102.25):
        add_swivel_study_chair(bank, 321.25, sy, z0 + 0.016, yaw_deg=-90.0, seat_mat="fab_purple")
    # Ceiling drum fixtures over Rec Room TV Lounge & Ping-Pong zone (in addition to 3-shade billiard light!)
    add_ceiling_fixture(bank, 316.80, 100.80, zc, style="drum")
    add_ceiling_fixture(bank, 320.70, 96.40, zc, style="drum")
    add_ceiling_fixture(bank, 321.60, 101.30, zc, style="can")

    # (2) Formal Chapter Meeting / Ritual Room (X=323.14..332.14, Y=94.16..103.44): Airtight SE corner, oak dais, Delt crest, contoured benches!
    add_box(bm_cp_bg, 323.18, X_N_E - 0.38, 93.90, Y_N_N - 0.38, z0 + 0.008, z0 + 0.020)
    # Dark-oak perimeter wainscoting + airtight interior plaster SE step-corner closure (ZERO ceiling hole or floor seam!)
    bm_pl = bank.bm("Int_Walls", "plaster")
    add_box(bm_pl, 330.46, X_N_E - 0.34, 94.12, 94.20, z0, zc + 0.02)
    add_box(bm_pl, 330.46, 330.86, 93.78, 94.14, z0, zc + 0.02)
    add_box(bm_pl, X_N_E - 0.38, X_N_E - 0.32, 94.12, 96.00, z0, zc + 0.02)
    add_box(bm_ok, X_N_E - 0.408, X_N_E - 0.384, 94.22, 100.80, z0 + 0.02, z0 + 1.18)
    add_box(bm_ok, 330.456, X_N_E - 0.384, 94.204, 94.224, z0 + 0.02, z0 + 1.18)
    add_box(bm_ok, 330.432, 330.456, 93.88, 94.224, z0 + 0.02, z0 + 1.18)
    # Elevated Oak Officer Dais along East wall + Sloped Officer Lectern + UV-Mapped Delt Coat-of-Arms Shield Banner!
    add_box(bm_ok, 330.20, X_N_E - 0.41, 96.00, 101.60, z0 + 0.02, z0 + 0.24)
    add_box(bm_ok, 330.55, 331.18, 98.45, 99.15, z0 + 0.242, z0 + 1.24)
    add_box(bm_ok, 330.48, 331.26, 98.36, 99.24, z0 + 1.242, z0 + 1.32)
    add_box(bm_bs, 330.515, 330.548, 98.62, 98.98, z0 + 0.78, z0 + 1.12)
    add_box(bm_ok, 331.98, 332.10, 97.60, 100.00, z0 + 1.25, z0 + 2.95)
    add_uv_quad(bm_cr, (331.94, 99.88, z0 + 1.35), (331.94, 97.72, z0 + 1.35),
                (331.94, 97.72, z0 + 2.85), (331.94, 99.88, z0 + 2.85))
    # 3 Rows of Contoured Tudor Oak Chapter Benches w/ angled ergonomic backrests, leather seat pads & sculpted end standards!
    bm_lc = bank.bm("Int_FurnLeather", "leather_cognac")
    for bx_r in (328.40, 326.80, 325.20):
        # Bench seat plank + tufted cognac leather bench cushion + angled top cap rail & curved back slats!
        add_box(bm_ok, bx_r - 0.26, bx_r + 0.28, 95.44, 102.16, z0 + 0.43, z0 + 0.48)
        add_box(bm_lc, bx_r - 0.18, bx_r + 0.25, 95.52, 102.08, z0 + 0.482, z0 + 0.525)
        # Angled contoured oak backrest (stepped back from seat to lumbar to upper rail!) + moulded top cap rail
        add_box(bm_ok, bx_r - 0.27, bx_r - 0.21, 95.44, 102.16, z0 + 0.482, z0 + 0.74)
        add_box(bm_ok, bx_r - 0.30, bx_r - 0.23, 95.44, 102.16, z0 + 0.74, z0 + 0.96)
        add_box(bm_ok, bx_r - 0.32, bx_r - 0.21, 95.40, 102.20, z0 + 0.96, z0 + 1.015)
        # Sculpted Tudor bench end standards + intermediate supports
        for ey in (95.40, 102.20):
            add_box(bm_ok, bx_r - 0.32, bx_r + 0.28, ey - 0.04, ey + 0.04, z0 + 0.02, z0 + 0.98)
            add_box(bm_ok, bx_r - 0.34, bx_r + 0.30, ey - 0.05, ey + 0.05, z0 + 0.02, z0 + 0.08)
        for ly in (97.10, 98.80, 100.50):
            add_box(bm_ok, bx_r - 0.25, bx_r + 0.24, ly - 0.045, ly + 0.045, z0 + 0.02, z0 + 0.43)
    add_tudor_chandelier(bank, 327.40, 98.80, zc, drop=0.82, radius=0.52, n_lamps=6)

    # (3) 1970 East Stair Annex (X=332.5..334.66, Y=95.55..103.28): Fire stair 1F -> 2F + glowing EXIT sign!
    add_int_wall(bank, X_N_E - 0.28, X_N_E - 0.14, 95.55, 103.28, z0, zc, door_at=101.40, door_w=1.00, door_leaf=True)
    add_monolithic_stair(bank, 332.75, 96.40, 1.65, 3.80, z0 + 0.02, Z_FL_2, dir_axis="+Y")
    add_box(bm_ex, X_N_E - 0.42, X_N_E - 0.34, 101.18, 101.62, z0 + 2.34, z0 + 2.54)


def _furnish_bedroom_suite(bank, x0, x1, y0, y1, z0, wall_side="W", blanket="fab_navy", bunk=False, z_ceil=None):
    """Furnish a realistic 2-man fraternity residential suite (beds, study desks w/ monitors & lamps, wardrobe, rug, ceiling fixture)."""
    bm_ow = bank.bm("Int_FurnWood", "oak_warm")
    bm_rg = bank.bm("Int_Floors", "carpet_burgundy")
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if z_ceil is not None:
        add_ceiling_fixture(bank, cx, cy, z_ceil, style="drum")
    # Center accent rug
    add_box(bm_rg, cx - 0.85, cx + 0.85, cy - 0.65, cy + 0.65, z0 + 0.016, z0 + 0.024)
    if wall_side in ("W", "E"):
        # Room oriented E-W: place bed on South wall, study desk on North wall, wardrobe in corner (strictly clear of bed!)
        bx_bed = cx - 0.16 if wall_side == "W" else cx + 0.16
        add_bed_unit(bank, bx_bed, y0 + 0.62, z0 + 0.016, yaw_deg=90.0 if wall_side == "W" else -90.0, blanket_mat=blanket, bunk=bunk)
        add_desk_station(bank, cx, y1 - 0.48, z0 + 0.016, yaw_deg=180.0, seat_mat=blanket)
        wx = x1 - 0.52 if wall_side == "W" else x0 + 0.52
        add_box(bm_ow, wx - 0.42, wx + 0.42, y0 + 0.14, y0 + 0.68, z0 + 0.016, z0 + 1.92)
    else:
        # Room oriented N-S: place bed along West wall, desk along East wall, wardrobe in corner!
        add_bed_unit(bank, x0 + 0.62, cy, z0 + 0.016, yaw_deg=0.0 if wall_side == "S" else 180.0, blanket_mat=blanket, bunk=bunk)
        add_desk_station(bank, x1 - 0.48, cy, z0 + 0.016, yaw_deg=90.0, seat_mat=blanket)
        wy = y0 + 0.48 if wall_side == "N" else y1 - 0.48
        add_box(bm_ow, x0 + 0.14, x0 + 0.98, wy - 0.28, wy + 0.28, z0 + 0.016, z0 + 1.92)


def build_floor_2(bank):
    """Floor 2 (Z=4.00..6.90 m): 1928 & 1970 Residential 2-Man Suites, President's Suite, Quiet Study Lounge, 2 Group Bathrooms & Stairs."""
    z0, zc = Z_FL_2, Z_CEIL_2
    bm_cp = bank.bm("Int_Floors", "carpet_tan")
    bm_cp_c = bank.bm("Int_Floors", "carpet_burgundy")
    bm_cl = bank.bm("Int_Ceilings", "plaster_ceil")
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_ow = bank.bm("Int_FurnWood", "oak_warm")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")

    _add_slab_footprint(bm_cp, bm_cl, z0, zc, floor_num=2)

    # 1928 Central N-S Corridor (X=325.2..327.0, Y=66.8..88.2) w/ burgundy runner carpet & stairwell guardrail!
    add_box(bm_cp_c, 325.32, 326.90, 66.80, 88.12, z0 + 0.008, z0 + 0.020)
    # Guardrail along East edge of Grand Stair opening (X=325.32, Y=74.8..79.4)
    add_box(bm_ok, 325.26, 325.38, 74.80, 79.40, z0 + 0.94, z0 + 1.02)
    for by_g in (75.0, 76.1, 77.2, 78.3, 79.3):
        add_box(bm_ok, 325.28, 325.36, by_g - 0.03, by_g + 0.03, z0, z0 + 0.96)
    # Grand Tudor Oak Staircase continuing cleanly 2F (4.00) -> 3F (7.10)!
    add_monolithic_stair(bank, 323.45, 75.00, 1.75, 4.10, z0 + 0.02, Z_FL_3, dir_axis="+Y")

    # 1928 Corridor Walls + 6 Furnished 2-Man Residential Suites + 2F East Group Bathroom!
    # West side of 1928 corridor (X=325.20):
    add_int_wall(bank, 325.14, 325.28, 63.36, 74.80, z0, zc, door_at=69.20, door_leaf=True)
    add_int_wall(bank, 325.14, 325.28, 79.40, 88.20, z0, zc, door_at=83.80, door_leaf=True)
    # East side of 1928 corridor (X=327.00):
    add_int_wall(bank, 326.94, 327.08, 63.36, 71.20, z0, zc, door_at=67.60, door_leaf=True)
    add_int_wall(bank, 326.94, 327.08, 71.20, 76.60, z0, zc, door_at=73.80, door_leaf=True)
    add_int_wall(bank, 326.94, 327.08, 76.60, 81.80, z0, zc, door_at=79.20, door_leaf=True)  # 2F Group Bath!
    add_int_wall(bank, 326.94, 327.08, 81.80, 88.20, z0, zc, door_at=84.80, door_leaf=True)
    # Cross walls dividing 1928 suites + private partition separating 2F President's Suite from Grand Stairwell!
    add_int_wall(bank, X_M_W + 0.34, 325.14, 68.40, 68.54, z0, zc, door_at=None)
    add_int_wall(bank, X_M_W + 0.34, 325.14, 73.34, 73.48, z0, zc, door_at=324.20, door_leaf=True)
    add_int_wall(bank, 323.02, 323.16, 73.48, 80.44, z0, zc, door_at=79.55, door_w=0.92, door_leaf=True)
    # Start North Cross-Gable interior partition strictly at X_RC_W + 0.34 (ZERO exterior plaster poke-through!)
    add_int_wall(bank, X_RC_W + 0.34, 325.14, 80.44, 80.58, z0, zc, door_at=None)
    add_int_wall(bank, 327.08, X_M_E - 0.34, 71.14, 71.28, z0, zc, door_at=None)
    add_int_wall(bank, 327.08, X_M_E - 0.34, 76.54, 76.68, z0, zc, door_at=None)
    add_int_wall(bank, 327.08, X_M_E - 0.34, 81.74, 81.88, z0, zc, door_at=None)

    # Furnish 1928 Suites (all grounded cleanly, clear of exterior windows, each w/ ceiling drum fixture!)
    _furnish_bedroom_suite(bank, X_M_W + 0.42, 325.06, 63.42, 68.34, z0, wall_side="W", blanket="fab_navy", z_ceil=zc)
    _furnish_bedroom_suite(bank, X_M_W + 0.42, 325.06, 68.60, 73.28, z0, wall_side="W", blanket="fab_purple", z_ceil=zc)
    # Central Entry Gable President's Suite (X=318.20..322.98, Y=73.8..78.0): Executive desk, bed & ceiling drum!
    _furnish_bedroom_suite(bank, X_EG_W + 0.42, 322.96, Y_EG_S + 0.42, Y_EG_N - 0.42, z0, wall_side="W", blanket="fab_gold", z_ceil=zc)
    # Iconic 4-Light North Cross-Gable Corner Suite (X=315.9..325.0, Y=80.65..87.8): 2 beds, 2 desks, club sofa, rug, table, bookcase, drum lights & wall art!
    add_ceiling_fixture(bank, 319.40, 84.30, zc, style="drum")
    add_ceiling_fixture(bank, 322.80, 84.30, zc, style="drum")
    add_framed_art(bank, 320.40, 87.84, z0 + 1.85, w=1.25, h=0.80, face="S", mat_bg="fab_purple", mat_accent="fab_gold")
    add_framed_art(bank, 325.12, 81.95, z0 + 1.85, w=1.05, h=0.72, face="W", mat_bg="fab_navy", mat_accent="fab_gold")
    add_box(bm_cp_c, 319.40, 323.20, 82.60, 86.00, z0 + 0.015, z0 + 0.022)
    add_box(bm_ok, 320.60, 322.10, 83.85, 84.75, z0 + 0.42, z0 + 0.46)
    add_box(bank.bm("Int_FurnFabric", "fab_purple"), 321.10, 321.45, 84.15, 84.42, z0 + 0.46, z0 + 0.50)
    for (tx, ty) in ((320.70, 83.95), (322.00, 83.95), (320.70, 84.65), (322.00, 84.65)):
        add_cyl(bm_ok, tx, ty, z0 + 0.022, z0 + 0.42, 0.028, 0.022, segs=8)
    add_bookshelf_unit(bank, 324.78, 86.20, z0 + 0.016, yaw_deg=90.0, width=1.80, height=2.10)
    add_bed_unit(bank, 317.80, 81.55, z0 + 0.016, yaw_deg=90.0, blanket_mat="fab_purple")
    add_bed_unit(bank, 317.80, 87.00, z0 + 0.016, yaw_deg=90.0, blanket_mat="fab_gold")
    add_desk_station(bank, 321.40, 81.20, z0 + 0.016, yaw_deg=0.0, seat_mat="fab_purple")
    add_desk_station(bank, 321.40, 87.30, z0 + 0.016, yaw_deg=180.0, seat_mat="fab_gold")
    add_chesterfield_sofa(bank, 323.40, 84.30, z0 + 0.016, yaw_deg=90.0, width=1.90, mat="leather_cognac")
    # East 1928 Suites + 2F East Group Bathroom (Y=76.68..81.74, frosted East window!)
    _furnish_bedroom_suite(bank, 327.14, X_M_E - 0.42, 63.42, 71.08, z0, wall_side="E", blanket="fab_forest", z_ceil=zc)
    _furnish_bedroom_suite(bank, 327.14, X_M_E - 0.42, 71.34, 76.48, z0, wall_side="E", blanket="fab_navy", z_ceil=zc)
    add_bathroom_suite(bank, 327.12, X_M_E - 0.38, 76.72, 81.70, z0, zc, vanity_side="S")
    _furnish_bedroom_suite(bank, 327.14, X_M_E - 0.42, 81.94, 88.10, z0, wall_side="E", blanket="fab_purple", z_ceil=zc)

    # Hyphen 2F Quiet Computer & Academic Study Lounge (X=315.9..330.4, Y=88.2..93.8)
    add_int_wall(bank, X_HYP_W + 0.34, X_HYP_E - 0.34, 88.14, 88.28, z0, zc, door_at=326.10, door_w=1.54, door_leaf=False)
    add_int_wall(bank, X_HYP_W + 0.34, X_HYP_E - 0.34, 93.74, 93.88, z0, zc, door_at=326.10, door_w=1.54, door_leaf=False)
    add_ceiling_fixture(bank, 319.60, 91.00, zc, style="drum")
    add_ceiling_fixture(bank, 324.40, 91.00, zc, style="drum")
    add_ceiling_fixture(bank, 328.40, 91.00, zc, style="drum")
    for sx in (318.20, 322.20):
        add_box(bm_ow, sx - 1.25, sx + 1.25, 90.40, 91.50, z0 + 0.72, z0 + 0.76)
        for lx in (sx - 1.05, sx + 1.05):
            add_cyl(bm_ok, lx, 90.95, z0, z0 + 0.72, 0.04, 0.04, segs=10)
        for dx in (-0.65, 0.65):
            add_swivel_study_chair(bank, sx + dx, 90.02, z0, yaw_deg=0.0, seat_mat="fab_navy")
            add_swivel_study_chair(bank, sx + dx, 91.88, z0, yaw_deg=180.0, seat_mat="fab_navy")
    add_bookshelf_unit(bank, 328.40, 88.62, z0, yaw_deg=0.0, width=2.40, height=2.15)
    add_chesterfield_sofa(bank, 328.40, 92.60, z0, yaw_deg=180.0, width=2.10, mat="leather_dark")

    # 1970 North Addition Floor 2 (X=313.16..332.14, Y=94.16..103.44): Central E-W corridor (Y=98.0..99.6) + 6 Suites + 2F North Bath!
    add_box(bm_cp_c, X_N_W + 0.38, X_N_E - 0.38, 98.10, 99.52, z0 + 0.008, z0 + 0.020)
    # Corridor walls South (Y=98.00) & North (Y=99.60) + cross dividers (3 rooms South, 3 rooms + Bath North)
    xs_div = (313.16, 317.80, 322.40, 327.34, X_N_E - 0.34)
    for k in range(4):
        xa, xb = xs_div[k], xs_div[k + 1]
        xm = 0.5 * (xa + xb)
        # South corridor wall (leave open hallway connection at k==2 where Hyphen meets!)
        add_int_wall(bank, xa, xb, 97.94, 98.08, z0, zc, door_at=xm, door_w=1.60 if k == 2 else 0.92, door_leaf=(k != 2))
        add_int_wall(bank, xa, xb, 99.54, 99.68, z0, zc, door_at=xm, door_leaf=True)
        if k > 0:
            add_int_wall(bank, xa - 0.07, xa + 0.07, Y_N_S + 0.34, 97.94, z0, zc, door_at=None)
            add_int_wall(bank, xa - 0.07, xa + 0.07, 99.68, Y_N_N - 0.34, z0, zc, door_at=None)
        # Furnish South & North rooms
        col_b = ("fab_navy", "fab_purple", "fab_forest", "fab_gold")[k]
        if k != 2:
            _furnish_bedroom_suite(bank, xa + 0.14, xb - 0.14, Y_N_S + 0.42, 97.86, z0, wall_side="S", blanket=col_b, z_ceil=zc)
        else:
            # Cozy reading nook in the open transition vestibule (leaving wide walkway along East side!)
            add_ceiling_fixture(bank, 0.5 * (xa + xb), 96.00, zc, style="drum")
            add_bookshelf_unit(bank, xa + 0.36, 95.80, z0 + 0.016, yaw_deg=-90.0, width=1.80, height=2.05)
            add_chesterfield_sofa(bank, xa + 1.55, 95.80, z0 + 0.016, yaw_deg=-90.0, width=1.05, mat="leather_cognac")
        if k == 3:
            # 2F North Group Bathroom (frosted North window!)
            add_bathroom_suite(bank, xa + 0.12, xb - 0.12, 99.72, Y_N_N - 0.38, z0, zc, vanity_side="S")
        else:
            _furnish_bedroom_suite(bank, xa + 0.14, xb - 0.14, 99.74, Y_N_N - 0.42, z0, wall_side="N", blanket=col_b, z_ceil=zc)

    # 1970 East Stair Annex continuing 2F (4.00) -> 3F (7.10) + clean SE step-corner plaster closure!
    add_box(bank.bm("Int_Walls", "plaster"), 330.46, 330.84, 93.84, 94.16, z0 + 0.008, zc - 0.008)
    add_int_wall(bank, X_N_E - 0.28, X_N_E - 0.14, 95.55, 103.28, z0, zc, door_at=101.40, door_w=1.00, door_leaf=True)
    add_monolithic_stair(bank, 332.75, 96.40, 1.65, 3.80, z0 + 0.02, Z_FL_3, dir_axis="+Y")
    # Flush ceiling dome fixtures along both corridors
    for cy_l in (70.0, 74.0, 82.0, 86.0):
        add_cyl(bm_em, 326.10, cy_l, zc - 0.10, zc, 0.14, 0.18, segs=14)
    for cx_l in (316.0, 321.0, 326.0, 330.0):
        add_cyl(bm_em, cx_l, 98.80, zc - 0.10, zc, 0.14, 0.18, segs=14)


def build_floor_3(bank):
    """Floor 3 — Tudor Attic Dormer Level (Z=7.10..9.85 m): 1928 Dormer Suites & Traditional Sleeping Dormitory,
    East 3F Roof Gallery, and 1970 North Addition Dormer Suites + 3F Bathroom."""
    z0, zc = Z_FL_3, Z_CEIL_3
    bm_cp = bank.bm("Int_Floors", "carpet_slate")
    bm_cp_c = bank.bm("Int_Floors", "carpet_burgundy")
    bm_cl = bank.bm("Int_Ceilings", "plaster_ceil")
    bm_ok = bank.bm("Int_WoodTrim", "oak_dark")
    bm_em = bank.bm("Int_Lighting", "lamp_warm")

    _add_slab_footprint(bm_cp, bm_cl, z0, zc, floor_num=3)

    # 1928 Attic Central Corridor (X=325.2..327.0, Y=70.3..94.2) + Open 3-Sided Grand Stairwell Guardrail w/ Iron Balusters!
    bm_ir3 = bank.bm("Int_Hardware", "iron")
    add_box(bm_cp_c, 325.32, 326.90, 70.32, 94.08, z0 + 0.008, z0 + 0.020)
    # 3-sided safety guardrail around open 2F->3F Grand Stairwell cutout (East X=325.32, South Y=74.80, West X=323.22)
    add_box(bm_ok, 325.26, 325.38, 74.74, 79.44, z0 + 0.94, z0 + 1.02)
    add_box(bm_ok, 323.18, 325.38, 74.74, 74.86, z0 + 0.94, z0 + 1.02)
    add_box(bm_ok, 323.18, 323.30, 74.74, 79.44, z0 + 0.94, z0 + 1.02)
    for by_g in (74.80, 75.55, 76.30, 77.05, 77.80, 78.55, 79.35):
        add_box(bm_ir3, 325.30, 325.34, by_g - 0.014, by_g + 0.014, z0 + 0.016, z0 + 0.94)
        add_box(bm_ir3, 323.22, 323.26, by_g - 0.014, by_g + 0.014, z0 + 0.016, z0 + 0.94)
    for bx_g in (323.60, 324.05, 324.50, 324.95):
        add_box(bm_ir3, bx_g - 0.014, bx_g + 0.014, 74.78, 74.82, z0 + 0.016, z0 + 0.94)

    # Traditional Fraternity Cold-Air Sleeping Dormitory (4 single Tudor beds strictly clear of sloped attic ceiling!)
    add_int_wall(bank, X_M_W + 1.88, X_M_E - 1.88, 70.14, 70.28, z0, zc, door_at=326.10, door_w=1.20, door_leaf=True)
    # Center oxblood aisle runner rug + brass/glass ceiling drum fixtures + oak footlockers + South baseboard & framed composite!
    add_box(bm_cp_c, 325.45, 326.80, 64.10, 69.60, z0 + 0.012, z0 + 0.020)
    add_ceiling_fixture(bank, 326.10, 65.40, zc, style="drum")
    add_ceiling_fixture(bank, 326.10, 68.10, zc, style="drum")
    add_box(bm_ok, X_M_W + 0.44, X_M_E - 0.44, Y_M_S + 0.365, Y_M_S + 0.40, z0 + 0.016, z0 + 0.14)
    add_framed_art(bank, 326.80, Y_M_S + 0.38, z0 + 1.68, w=1.20, h=0.72, face="N", mat_bg="fab_purple", mat_accent="fab_gold")
    bm_ow3 = bank.bm("Int_FurnWood", "oak_warm")
    bm_bs3 = bank.bm("Int_Hardware", "brass")
    for (fx, fy, sgn) in ((325.27, 65.20, 1.0), (325.27, 67.80, 1.0), (327.03, 65.20, -1.0), (327.03, 67.80, -1.0)):
        add_box(bm_ow3, fx - 0.16, fx + 0.16, fy - 0.34, fy + 0.34, z0 + 0.016, z0 + 0.44)
        add_box(bm_ok, fx - 0.17, fx + 0.17, fy - 0.36, fy + 0.36, z0 + 0.442, z0 + 0.475)
        xd0, xd1 = fx + sgn * 0.161, fx + sgn * 0.175
        add_box(bm_ok, min(xd0, xd1), max(xd0, xd1), fy - 0.26, fy + 0.26, z0 + 0.26, z0 + 0.40)
        add_cyl(bm_bs3, fx + sgn * 0.184, fy, z0 + 0.315, z0 + 0.345, 0.014, 0.014, segs=8)
    # 4 Single Tudor sleeping beds (headboard Z=8.06 strictly >60 cm clear of sloped attic ceiling everywhere -> ZERO clipping!)
    for (bx, by, yw) in ((324.08, 65.20, 90.0), (324.08, 67.80, 90.0),
                         (328.22, 65.20, -90.0), (328.22, 67.80, -90.0)):
        add_bed_unit(bank, bx, by, z0 + 0.016, yaw_deg=yw, blanket_mat="fab_navy", bunk=False)
    # 1928 North Cross-Gable Attic Suite + East Dormer Suites (all cross-walls strictly inside sloped roof envelope!)
    add_int_wall(bank, 325.14, 325.28, 79.40, 87.20, z0, zc, door_at=84.30, door_leaf=True)
    add_int_wall(bank, 326.94, 327.08, 70.28, 87.20, z0, zc, door_at=76.20, door_leaf=True)
    add_int_wall(bank, 327.08, X_M_E - 1.88, 79.20, 79.34, z0, zc, door_at=None)
    _furnish_bedroom_suite(bank, 317.40, 324.80, 82.00, 86.60, z0, wall_side="W", blanket="fab_purple", z_ceil=zc)
    _furnish_bedroom_suite(bank, 327.16, X_M_E - 1.45, 70.40, 79.00, z0, wall_side="E", blanket="fab_gold", z_ceil=zc)
    _furnish_bedroom_suite(bank, 327.16, X_M_E - 1.45, 79.45, 87.00, z0, wall_side="E", blanket="fab_forest", z_ceil=zc)

    # 1970 North Wing 3F Attic (cross-walls strictly Y_N_S+1.60..Y_N_N-1.60 inside steep roof slopes -> ZERO roof poke-through!)
    add_box(bm_cp_c, X_N_W + 0.42, X_N_E - 0.42, 98.10, 99.52, z0 + 0.008, z0 + 0.020)
    xs_div = (313.20, 318.00, 322.80, 327.60, X_N_E - 0.40)
    for k in range(4):
        xa, xb = xs_div[k], xs_div[k + 1]
        xm = 0.5 * (xa + xb)
        add_int_wall(bank, xa, xb, 97.94, 98.08, z0, zc, door_at=xm, door_w=1.50 if k == 2 else 0.90, door_leaf=(k != 2))
        add_int_wall(bank, xa, xb, 99.54, 99.68, z0, zc, door_at=xm, door_leaf=True)
        if k > 0:
            add_int_wall(bank, xa - 0.07, xa + 0.07, Y_N_S + 1.60, 97.94, z0, zc, door_at=None)
            add_int_wall(bank, xa - 0.07, xa + 0.07, 99.68, Y_N_N - 1.60, z0, zc, door_at=None)
        col_b = ("fab_purple", "fab_navy", "fab_gold", "fab_forest")[k]
        if k != 2:
            _furnish_bedroom_suite(bank, xa + 0.16, xb - 0.16, Y_N_S + 1.55, 97.86, z0, wall_side="S", blanket=col_b, z_ceil=zc)
        else:
            add_ceiling_fixture(bank, 0.5 * (xa + xb), 96.60, zc, style="drum")
            add_bookshelf_unit(bank, xa + 0.36, 96.60, z0 + 0.016, yaw_deg=-90.0, width=1.60, height=1.95)
        if k == 3:
            add_bathroom_suite(bank, xa + 0.14, xb - 0.14, 99.72, Y_N_N - 1.55, z0, zc, vanity_side="S")
        else:
            _furnish_bedroom_suite(bank, xa + 0.16, xb - 0.16, 99.74, Y_N_N - 1.55, z0, wall_side="N", blanket=col_b, z_ceil=zc)
    # Ceiling dome fixtures along 3F corridors
    for cy_l in (73.0, 80.0, 86.0, 91.0):
        add_cyl(bm_em, 326.10, cy_l, zc - 0.10, zc, 0.14, 0.18, segs=14)
    for cx_l in (316.0, 321.0, 326.0, 330.0):
        add_cyl(bm_em, cx_l, 98.80, zc - 0.10, zc, 0.14, 0.18, segs=14)


# ==============================================================================
# 100% NATIVE INVISIBLE CYCLES ARCHITECTURAL LIGHTING
# ==============================================================================
def add_native_lights(collection, root_obj):
    """Add calibrated warm Cycles AREA lights (invisible to camera/glossy/transmission) across every room & floor."""
    specs = [
        # Floor 1 (Z = 3.55)
        ("L_F1_Foyer",      (321.0, 76.2, 3.52), (3.4, 3.8), 260, (1.0, 0.92, 0.78)),
        ("L_F1_GreatW",     (319.8, 84.3, 3.48), (4.6, 5.2), 420, (1.0, 0.91, 0.76)),
        ("L_F1_GreatE",     (328.2, 84.3, 3.48), (3.4, 5.2), 320, (1.0, 0.91, 0.76)),
        ("L_F1_DiningS",    (326.1, 66.2, 3.48), (5.8, 4.2), 420, (1.0, 0.91, 0.76)),
        ("L_F1_DiningN",    (326.1, 70.5, 3.48), (5.8, 4.2), 420, (1.0, 0.91, 0.76)),
        ("L_F1_KitchenS",   (332.4, 77.2, 3.55), (2.4, 4.8), 160, (0.98, 0.98, 1.0)),
        ("L_F1_KitchenN",   (332.4, 83.0, 3.55), (2.4, 4.8), 160, (0.98, 0.98, 1.0)),
        ("L_F1_Library",    (322.6, 91.0, 3.52), (5.4, 3.8), 320, (1.0, 0.91, 0.76)),
        ("L_F1_Vestibule",  (317.2, 90.8, 3.52), (2.0, 3.4), 160, (1.0, 0.93, 0.80)),
        ("L_F1_Bath",       (328.6, 91.0, 3.52), (2.4, 3.6), 220, (1.0, 0.96, 0.90)),
        ("L_F1_RecW",       (316.8, 97.2, 3.55), (5.0, 4.5), 420, (1.0, 0.94, 0.84)),
        ("L_F1_RecN",       (318.0, 101.2, 3.55), (6.0, 3.2), 360, (1.0, 0.94, 0.84)),
        ("L_F1_Chapter",    (327.6, 98.8, 3.52), (6.5, 6.2), 540, (1.0, 0.91, 0.76)),
        ("L_F1_EStair",     (333.6, 99.6, 3.55), (1.4, 4.2), 180, (1.0, 0.95, 0.88)),
        # Floor 2 (Z = 6.68)
        ("L_F2_Corr",       (326.1, 78.0, 6.68), (1.4, 15.0), 340, (1.0, 0.93, 0.82)),
        ("L_F2_SW1",        (323.4, 65.8, 6.68), (2.4, 3.4), 190, (1.0, 0.94, 0.84)),
        ("L_F2_SW2",        (323.4, 71.0, 6.68), (2.4, 3.4), 190, (1.0, 0.94, 0.84)),
        ("L_F2_Pres",       (320.6, 75.8, 6.50), (3.2, 3.2), 220, (1.0, 0.93, 0.82)),
        ("L_F2_CGSuite",    (320.4, 84.3, 6.68), (6.4, 5.2), 380, (1.0, 0.93, 0.82)),
        ("L_F2_SE",         (328.8, 67.2, 6.68), (2.4, 4.8), 220, (1.0, 0.94, 0.84)),
        ("L_F2_E2",         (328.8, 73.8, 6.68), (2.4, 3.6), 190, (1.0, 0.94, 0.84)),
        ("L_F2_BathE",      (328.8, 79.2, 6.68), (2.4, 3.6), 240, (1.0, 0.97, 0.92)),
        ("L_F2_NE",         (328.8, 85.0, 6.68), (2.4, 4.4), 200, (1.0, 0.94, 0.84)),
        ("L_F2_StudyW",     (320.2, 91.0, 6.68), (6.2, 3.6), 340, (1.0, 0.94, 0.84)),
        ("L_F2_StudyE",     (328.0, 91.0, 6.68), (3.8, 3.6), 240, (1.0, 0.94, 0.84)),
        ("L_F2_NCorr",      (322.6, 98.8, 6.68), (16.0, 1.2), 320, (1.0, 0.94, 0.84)),
        ("L_F2_N1S",        (315.5, 96.0, 6.68), (3.2, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_N2S",        (320.1, 96.0, 6.68), (3.2, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_N4S",        (329.8, 96.0, 6.68), (3.2, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_N1N",        (315.5, 101.6, 6.68), (3.2, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_N2N",        (320.1, 101.6, 6.68), (3.2, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_N3N",        (324.9, 101.6, 6.68), (3.4, 2.6), 180, (1.0, 0.94, 0.84)),
        ("L_F2_BathN",      (329.8, 101.6, 6.68), (3.2, 2.6), 240, (1.0, 0.97, 0.92)),
        ("L_F2_EStair",     (333.6, 99.6, 6.68), (1.4, 4.2), 180, (1.0, 0.95, 0.88)),
        # Floor 3 Attic (Z = 9.55)
        ("L_F3_Dorm",       (326.1, 66.8, 9.55), (5.2, 4.6), 320, (1.0, 0.94, 0.84)),
        ("L_F3_Corr",       (326.1, 82.0, 9.55), (1.4, 16.0), 300, (1.0, 0.94, 0.84)),
        ("L_F3_CG",         (321.0, 84.3, 9.55), (5.4, 3.6), 260, (1.0, 0.94, 0.84)),
        ("L_F3_E1",         (328.4, 74.8, 9.55), (2.2, 5.2), 200, (1.0, 0.94, 0.84)),
        ("L_F3_E2",         (328.4, 83.4, 9.55), (2.2, 5.2), 200, (1.0, 0.94, 0.84)),
        ("L_F3_Gallery",    (327.0, 91.0, 9.35), (4.0, 4.2), 220, (1.0, 0.94, 0.84)),
        ("L_F3_NCorr",      (322.6, 98.8, 9.55), (15.0, 1.2), 300, (1.0, 0.94, 0.84)),
        ("L_F3_NW",         (315.6, 96.4, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_NC",         (320.4, 96.4, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_NE",         (329.8, 96.4, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_N1N",        (315.6, 101.2, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_N2N",        (320.4, 101.2, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_N3N",        (325.2, 101.2, 9.55), (3.0, 2.2), 160, (1.0, 0.94, 0.84)),
        ("L_F3_BathN",      (329.8, 101.2, 9.55), (3.0, 2.2), 210, (1.0, 0.97, 0.92)),
    ]
    for name, loc, (sx, sy), energy, col in specs:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root_obj
        collection.objects.link(lo)


# ==============================================================================
# MAIN BUILD & CLEAN PORTABLE ASSET SAVE
# ==============================================================================
def main():
    # Clean factory reset so ZERO stray Camera/Cube/Light/Collection leaks!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root["building_id"] = BUILDING_ID
    root["building_name"] = "Delta Tau Delta, Gamma Lambda Chapter (400 Northwestern Ave)"
    root["coordinate_frame"] = "campus_world_m_identity"
    col.objects.link(root)

    mats = build_materials()
    bank = MeshBank(mats)

    build_exterior_shell(bank)
    build_floor_1(bank)
    build_floor_2(bank)
    build_floor_3(bank)

    meshes = bank.finalize(col, root)
    add_native_lights(col, root)

    # Pack all generated procedural images (Delt crest & Persian rug) for 100% portability
    bpy.ops.file.pack_all()
    scene.render.engine = "CYCLES"
    scene.render.filepath = "//"

    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH.resolve()))
    print(f"SAVED {ASSET_PATH.resolve()}: {len(meshes)} mesh groups, {len(col.all_objects)} total objects in {COLLECTION_NAME}")


if __name__ == "__main__":
    main()
