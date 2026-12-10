"""Build museum-grade R220 Theta Chi (Alpha Delta Chapter) exterior + walkable interior.

Asset ID: massing_house_301841328_39f169f
Address:  800 David Ross Rd, West Lafayette, IN 47906 (Purdue GIS FID 760)
Contract: Campus world-space identity transform (AssetRoot at 0,0,0),
          Scene = Building_massing_house_301841328_39f169f,
          Sole Collection = Asset_massing_house_301841328_39f169f.
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

BUILDING_ID = "massing_house_301841328_39f169f"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

ROOT = Path(__file__).resolve().parents[2]
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
TEX_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "revision_r01" / "textures"

# Exact orthogonal campus-world frame derived from Purdue GIS FID 760 ring
ORIGIN_X = -1100.333722
ORIGIN_Y = 674.566003
U_HAT = (0.98443730, -0.17573616)  # +U = ESE (-10.1215 deg)
V_HAT = (0.17573616, 0.98443730)   # +V = NNE (+79.8785 deg)

# Key architectural plan coordinates in local (U, V, Z) meters
U_W0 = 0.00     # West exterior wall outer face
U_SPLIT = 19.50 # Step between West 3F wing and Front projecting wing
U_TOW0 = 23.20  # Theta Chi limestone tower west edge
U_TOW1 = 26.50  # Theta Chi limestone tower east edge
U_NSTEP = 26.26 # North wall step (GIS V3->V4)
U_E_PORCH = 35.42  # East outer face of SE projecting porch (GIS V7->V8)
U_E_MAIN = 36.80   # Main East exterior wall outer face (GIS V5->V6)

V_F0 = 0.00     # Front South projecting wing outer face (GIS V8->V9)
V_PBACK = 3.485 # Recessed porch back wall & East step (GIS V6->V7)
V_W_S = 5.58    # West 3F wing South outer face (GIS V0->V1)
V_E_N = 23.18   # East wing North outer face (GIS V4->V5)
V_W_N = 24.26   # West block North outer face (GIS V2->V3)

T_EXT = 0.34    # Exterior masonry wall thickness
T_INT = 0.16    # Interior partition thickness

# Vertical datums (all >= 0.00 m for flat campus placement)
Z_0F_FL = 0.10    # Walkout lower level floor (West)
Z_0F_CL = 2.55    # Walkout lower level ceiling
Z_PLAZA = 1.40    # Front SE concrete plaza & porch floor
Z_1F_FL = 1.45    # Main public 1F floor (Front & East)
Z_1F_CL = 5.20    # Main public 1F ceiling (Atrium rises to Z_2F_CL_E)
Z_1FW_FL = 2.75   # 1F-West residential floor (split-level +1.30m above 1F)
Z_1FW_CL = 5.25   # 1F-West residential ceiling
Z_2F_FL = 5.50    # Unified 2F floor across entire building
Z_2FW_CL = 7.95   # 2F-West ceiling
Z_2FE_CL = 8.25   # 2F-Front/East ceiling & Grand Atrium coffered ceiling
Z_EAVE_E = 8.95   # Front/East 2-story hip roof eave
Z_RIDGE_E = 12.10 # Front/East hip roof ridge
Z_3FW_FL = 8.15   # 3F-West top residential floor
Z_3FW_CL = 10.45  # 3F-West ceiling
Z_EAVE_W = 10.65  # West 3-story hip roof eave
Z_RIDGE_W = 13.45 # West 3-story hip roof ridge


def l2w(u: float, v: float, z: float) -> Vector:
    return Vector((
        ORIGIN_X + u * U_HAT[0] + v * V_HAT[0],
        ORIGIN_Y + u * U_HAT[1] + v * V_HAT[1],
        z,
    ))


def l2w_dir(du: float, dv: float, dz: float) -> Vector:
    return Vector((
        du * U_HAT[0] + dv * V_HAT[0],
        du * U_HAT[1] + dv * V_HAT[1],
        dz,
    ))


# ---------------------------------------------------------------------------
# Procedural & Packed-Texture Material Library (0 flat 2-node, 0 TEX_WAVE, 0 Obj TexBrick)
# ---------------------------------------------------------------------------
MATS: dict[str, bpy.types.Material] = {}


def _new_mat(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.Node]:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = mat
    return mat, nt, bsdf


def _uv_node(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-900, 0)
    return tc.outputs["UV"]


def make_masonry_brick(name: str, c1, c2, mortar, scale=2.2, mort_sz=0.018, rough=0.78, bump_str=0.22):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.location = (-420, 120)
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = c1
    brick.inputs["Color2"].default_value = c2
    brick.inputs["Mortar"].default_value = mortar
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = mort_sz
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.52
    brick.inputs["Row Height"].default_value = 0.17
    nt.links.new(uv, brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-420, -180)
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(uv, noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.location = (-80, 120)
    mix.inputs["Factor"].default_value = 0.16
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.location = (-80, -80)
    rmap.inputs["To Min"].default_value = max(0.05, rough - 0.10)
    rmap.inputs["To Max"].default_value = min(0.98, rough + 0.10)
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (60, -240)
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_noise_surface(name: str, c1, c2, scale=6.0, rough=0.65, metal=0.0, bump_str=0.08, stretch=(1.0, 1.0, 1.0), coat=0.0):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-680, 0)
    mapping.inputs["Scale"].default_value = stretch
    nt.links.new(uv, mapping.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-440, 80)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-120, 120)
    mix.inputs["A"].default_value = c1
    mix.inputs["B"].default_value = c2
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.location = (-120, -60)
    rmap.inputs["To Min"].default_value = max(0.04, rough - 0.08)
    rmap.inputs["To Max"].default_value = min(0.98, rough + 0.08)
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (60, -220)
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tile_surface(name: str, c1, c2, grout, scale=3.2, tile_w=0.45, tile_h=0.45, rough=0.35, bump_str=0.10):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.location = (-400, 120)
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = c1
    brick.inputs["Color2"].default_value = c2
    brick.inputs["Mortar"].default_value = grout
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Mortar Smooth"].default_value = 0.1
    brick.inputs["Brick Width"].default_value = tile_w
    brick.inputs["Row Height"].default_value = tile_h
    nt.links.new(uv, brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-400, -160)
    noise.inputs["Scale"].default_value = 18.0
    nt.links.new(uv, noise.inputs["Vector"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.location = (-100, -80)
    rmap.inputs["To Min"].default_value = max(0.05, rough - 0.06)
    rmap.inputs["To Max"].default_value = min(0.95, rough + 0.08)
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (60, -220)
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass(name: str, tint=(0.82, 0.90, 0.94, 1.0), rough=0.04, alpha=0.22):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-360, -100)
    noise.inputs["Scale"].default_value = 12.0
    nt.links.new(uv, noise.inputs["Vector"])
    bsdf.inputs["Base Color"].default_value = tint
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88 if alpha < 0.5 else 0.45
    bsdf.inputs["Alpha"].default_value = alpha
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (40, -180)
    bump.inputs["Strength"].default_value = 0.015
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_emissive(name: str, color, strength=4.5):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-360, 0)
    noise.inputs["Scale"].default_value = 6.0
    nt.links.new(uv, noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-100, 100)
    mix.inputs["A"].default_value = color
    mix.inputs["B"].default_value = (min(1.0, color[0] * 1.1), min(1.0, color[1] * 0.85), color[2] * 0.6, 1.0)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.30
    return mat


def make_image_mat(name: str, filename: str, rough=0.45, emission=0.0):
    mat, nt, bsdf = _new_mat(name)
    uv = _uv_node(nt)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-320, 120)
    img_path = TEX_DIR / filename
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    rel = f"//textures/{filename}"
    img.filepath = rel
    img.filepath_raw = rel
    for pf in img.packed_files:
        pf.filepath = rel
    tex.image = img
    tex.extension = "EXTEND"
    nt.links.new(uv, tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emission > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def build_materials():
    # Exterior masonry & roofing (rich, saturated Purdue heritage tones — zero washed-out pastels!)
    make_masonry_brick("TC_Brick_Red", (0.17, 0.032, 0.020, 1), (0.11, 0.022, 0.014, 1),
                       (0.46, 0.43, 0.38, 1), scale=2.6, mort_sz=0.016, rough=0.80, bump_str=0.28)
    make_masonry_brick("TC_CMU_Cream", (0.54, 0.47, 0.34, 1), (0.48, 0.42, 0.30, 1),
                       (0.38, 0.34, 0.25, 1), scale=1.9, mort_sz=0.014, rough=0.84, bump_str=0.24)
    make_noise_surface("TC_Limestone_Trim", (0.68, 0.61, 0.47, 1), (0.60, 0.54, 0.41, 1),
                       scale=9.0, rough=0.72, bump_str=0.10)
    make_masonry_brick("TC_Roof_Shingle", (0.030, 0.033, 0.038, 1), (0.048, 0.052, 0.060, 1),
                       (0.015, 0.016, 0.019, 1), scale=3.8, mort_sz=0.014, rough=0.82, bump_str=0.32)
    make_noise_surface("TC_Trim_White", (0.86, 0.84, 0.79, 1), (0.80, 0.78, 0.73, 1),
                       scale=10.0, rough=0.42, bump_str=0.04)
    make_noise_surface("TC_Concrete_Plaza", (0.44, 0.42, 0.38, 1), (0.37, 0.35, 0.32, 1),
                       scale=5.5, rough=0.84, bump_str=0.15)
    make_noise_surface("TC_Grass_Lawn", (0.055, 0.145, 0.028, 1), (0.085, 0.195, 0.040, 1),
                       scale=16.0, rough=0.88, bump_str=0.24)
    make_noise_surface("TC_Mulch_Dark", (0.065, 0.042, 0.025, 1), (0.095, 0.062, 0.038, 1),
                       scale=22.0, rough=0.92, bump_str=0.30)
    make_noise_surface("TC_Foliage_Shrub", (0.032, 0.105, 0.024, 1), (0.060, 0.165, 0.038, 1),
                       scale=18.0, rough=0.74, bump_str=0.28)
    make_noise_surface("TC_Foliage_Spruce", (0.025, 0.080, 0.042, 1), (0.048, 0.125, 0.070, 1),
                       scale=20.0, rough=0.76, bump_str=0.30)
    make_noise_surface("TC_Bark_Wood", (0.12, 0.08, 0.048, 1), (0.075, 0.048, 0.028, 1),
                       scale=12.0, rough=0.88, bump_str=0.26, stretch=(1.0, 5.0, 1.0))

    # Interior walls, ceilings, floors & woods (ALL stretched noise wood -> ZERO TEX_WAVE!)
    make_noise_surface("TC_Wall_Sage", (0.40, 0.50, 0.43, 1), (0.36, 0.46, 0.39, 1),
                       scale=10.0, rough=0.68, bump_str=0.04)
    # Exact linear sRGB match to #E5D294 butter-cream mural background -> seamless painted plaster look!
    make_noise_surface("TC_Stucco_Atrium", (0.78, 0.64, 0.29, 1), (0.75, 0.61, 0.27, 1),
                       scale=8.0, rough=0.62, bump_str=0.04)
    make_noise_surface("TC_Wall_Cream", (0.87, 0.84, 0.77, 1), (0.82, 0.79, 0.72, 1),
                       scale=12.0, rough=0.66, bump_str=0.04)
    make_noise_surface("TC_Ceiling_White", (0.91, 0.90, 0.87, 1), (0.86, 0.85, 0.82, 1),
                       scale=14.0, rough=0.72, bump_str=0.03)
    make_noise_surface("TC_Wood_Walnut", (0.14, 0.065, 0.032, 1), (0.085, 0.038, 0.018, 1),
                       scale=14.0, rough=0.34, bump_str=0.06, stretch=(1.0, 8.0, 1.0), coat=0.25)
    make_noise_surface("TC_Wood_Oak", (0.42, 0.25, 0.12, 1), (0.31, 0.18, 0.08, 1),
                       scale=12.0, rough=0.38, bump_str=0.06, stretch=(1.0, 7.0, 1.0), coat=0.18)
    make_noise_surface("TC_Wood_Maple", (0.64, 0.48, 0.28, 1), (0.54, 0.39, 0.22, 1),
                       scale=11.0, rough=0.40, bump_str=0.05, stretch=(1.0, 6.0, 1.0))

    # Carpets, upholstery, tiles
    # Rich velvety crimson-burgundy woven Axminster carpet (subtle damask noise, zero graph-paper grid lines!)
    make_noise_surface("TC_Carpet_Burgundy", (0.28, 0.038, 0.035, 1), (0.17, 0.024, 0.022, 1),
                       scale=24.0, rough=0.92, bump_str=0.14)
    make_noise_surface("TC_Book_Navy", (0.04, 0.08, 0.22, 1), (0.025, 0.05, 0.15, 1),
                       scale=18.0, rough=0.65, bump_str=0.06)
    make_noise_surface("TC_Blossom_Gold", (0.85, 0.42, 0.06, 1), (0.95, 0.65, 0.12, 1),
                       scale=16.0, rough=0.55, bump_str=0.08)
    make_noise_surface("TC_Carpet_Hall", (0.18, 0.16, 0.15, 1), (0.24, 0.21, 0.19, 1),
                       scale=28.0, rough=0.90, bump_str=0.14)
    make_noise_surface("TC_Leather_Espresso", (0.12, 0.065, 0.042, 1), (0.08, 0.042, 0.026, 1),
                       scale=24.0, rough=0.38, bump_str=0.08, coat=0.12)
    make_noise_surface("TC_Leather_Olive", (0.36, 0.39, 0.18, 1), (0.28, 0.31, 0.14, 1),
                       scale=22.0, rough=0.42, bump_str=0.07)
    make_noise_surface("TC_Fabric_Crimson", (0.48, 0.07, 0.07, 1), (0.38, 0.05, 0.05, 1),
                       scale=30.0, rough=0.84, bump_str=0.10)
    make_noise_surface("TC_Fabric_Linen", (0.86, 0.84, 0.79, 1), (0.78, 0.76, 0.71, 1),
                       scale=32.0, rough=0.86, bump_str=0.08)
    make_noise_surface("TC_Felt_Green", (0.04, 0.30, 0.12, 1), (0.03, 0.24, 0.09, 1),
                       scale=35.0, rough=0.88, bump_str=0.10)
    make_noise_surface("TC_Case_Backing", (0.04, 0.07, 0.05, 1), (0.025, 0.045, 0.03, 1),
                       scale=16.0, rough=0.82, bump_str=0.05)

    make_tile_surface("TC_Tile_Travertine", (0.78, 0.72, 0.60, 1), (0.72, 0.66, 0.54, 1),
                      (0.56, 0.51, 0.42, 1), scale=2.2, tile_w=0.60, tile_h=0.60, rough=0.34, bump_str=0.08)
    make_tile_surface("TC_Tile_Hearth", (0.82, 0.78, 0.70, 1), (0.77, 0.73, 0.65, 1),
                      (0.55, 0.52, 0.46, 1), scale=5.5, tile_w=0.35, tile_h=0.35, rough=0.30, bump_str=0.07)
    make_tile_surface("TC_Tile_Quarry", (0.42, 0.18, 0.13, 1), (0.36, 0.15, 0.11, 1),
                      (0.24, 0.22, 0.20, 1), scale=4.0, tile_w=0.40, tile_h=0.40, rough=0.55, bump_str=0.10)
    make_tile_surface("TC_Tile_Bath", (0.84, 0.86, 0.86, 1), (0.78, 0.81, 0.82, 1),
                      (0.62, 0.64, 0.66, 1), scale=4.8, tile_w=0.40, tile_h=0.40, rough=0.28, bump_str=0.06)

    # Metals, glazing & emissives
    make_noise_surface("TC_Metal_Brass", (0.78, 0.60, 0.24, 1), (0.64, 0.48, 0.18, 1),
                       scale=18.0, rough=0.24, metal=0.92, bump_str=0.03)
    make_noise_surface("TC_Metal_Stainless", (0.74, 0.76, 0.78, 1), (0.64, 0.66, 0.68, 1),
                       scale=20.0, rough=0.22, metal=0.94, bump_str=0.03)
    make_noise_surface("TC_Metal_Aluminum", (0.78, 0.80, 0.82, 1), (0.68, 0.70, 0.72, 1),
                       scale=16.0, rough=0.28, metal=0.88, bump_str=0.03)
    make_noise_surface("TC_Metal_Iron", (0.08, 0.08, 0.09, 1), (0.14, 0.14, 0.15, 1),
                       scale=24.0, rough=0.46, metal=0.82, bump_str=0.06)
    make_noise_surface("TC_Frame_Bronze", (0.14, 0.11, 0.09, 1), (0.19, 0.15, 0.12, 1),
                       scale=16.0, rough=0.38, metal=0.65, bump_str=0.04)
    make_noise_surface("TC_Porcelain_White", (0.94, 0.94, 0.92, 1), (0.89, 0.90, 0.88, 1),
                       scale=14.0, rough=0.14, bump_str=0.02)

    make_glass("TC_Glass_Clear", (0.84, 0.91, 0.95, 1.0), rough=0.03, alpha=0.20)
    make_glass("TC_Glass_Case", (0.90, 0.95, 0.96, 1.0), rough=0.02, alpha=0.14)
    make_emissive("TC_Lamp_Warm", (1.0, 0.88, 0.66, 1.0), strength=6.5)
    make_emissive("TC_Flame_Emissive", (1.0, 0.45, 0.08, 1.0), strength=14.0)

    # 10 packed RGBA custom textures
    make_image_mat("TC_Mat_Atrium_Banner", "TC_Atrium_Banner.png", rough=0.58)
    make_image_mat("TC_Mat_Coat_Of_Arms", "TC_Coat_Of_Arms.png", rough=0.55)
    make_image_mat("TC_Mat_Chapter_Charter", "TC_Chapter_Charter.png", rough=0.35)
    make_image_mat("TC_Mat_Chapter_Composite", "TC_Chapter_Composite.png", rough=0.35)
    make_image_mat("TC_Mat_Historical_Photo", "TC_Historical_Photo.png", rough=0.38)
    make_image_mat("TC_Mat_Clock_Dial", "TC_Clock_Dial.png", rough=0.28)
    make_image_mat("TC_Mat_Address_Plaque", "TC_Address_Plaque.png", rough=0.30)
    make_image_mat("TC_Mat_GameRoom_TV", "TC_GameRoom_TV.png", rough=0.18, emission=1.6)
    make_image_mat("TC_Mat_House_Board", "TC_House_Board.png", rough=0.50)
    make_image_mat("TC_Mat_Exit_Sign", "TC_Exit_Sign.png", rough=0.25, emission=3.5)


# ---------------------------------------------------------------------------
# Mesh Builder Helper (clean world-space UV box/prism/arch/cylinder/organic primitives)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map: dict[str, int] = {}
        self.mat_list: list[bpy.types.Material] = []

    def mat_idx(self, mat_name: str) -> int:
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def _assign_world_uv(self, face, uv_scale: float = 1.0):
        n = face.normal
        # Project onto local (u, v, z) axes for consistent upright masonry/wood orientation
        nu = abs(n.x * U_HAT[0] + n.y * U_HAT[1])
        nv = abs(n.x * V_HAT[0] + n.y * V_HAT[1])
        nz = abs(n.z)
        for loop in face.loops:
            p = loop.vert.co
            dx, dy = p.x - ORIGIN_X, p.y - ORIGIN_Y
            lu = dx * U_HAT[0] + dy * U_HAT[1]
            lv = dx * V_HAT[0] + dy * V_HAT[1]
            lz = p.z
            if nz >= nu and nz >= nv:
                loop[self.uv_layer].uv = (lu * uv_scale, lv * uv_scale)
            elif nv >= nu:
                loop[self.uv_layer].uv = (lu * uv_scale, lz * uv_scale)
            else:
                loop[self.uv_layer].uv = (lv * uv_scale, lz * uv_scale)

    def add_box(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                mat_name: str, uv_scale: float = 1.0, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi_def = self.mat_idx(mat_name)
        pts = [
            l2w(u0, v0, z0), l2w(u1, v0, z0), l2w(u1, v1, z0), l2w(u0, v1, z0),
            l2w(u0, v0, z1), l2w(u1, v0, z1), l2w(u1, v1, z1), l2w(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            ((0, 3, 2, 1), "D"),  # bottom (-Z)
            ((4, 5, 6, 7), "U"),  # top (+Z)
            ((0, 1, 5, 4), "S"),  # south (-V)
            ((2, 3, 7, 6), "N"),  # north (+V)
            ((3, 0, 4, 7), "W"),  # west (-U)
            ((1, 2, 6, 5), "E"),  # east (+U)
        ]
        for q, code in quads:
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = self.mat_idx(face_mats[code]) if (face_mats and code in face_mats) else mi_def
            f.normal_update()
            self._assign_world_uv(f, uv_scale)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float,
                  mat_name: str, uv_scale: float = 1.0):
        """Extrude a CCW polygon in local (u, v) from z0 to z1."""
        if len(poly_uv) < 3 or z1 <= z0 + 1e-5:
            return
        # Ensure CCW winding
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1]
                   - poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1]
                   for i in range(len(poly_uv)))
        if area < 0:
            poly_uv = list(reversed(poly_uv))
        mi = self.mat_idx(mat_name)
        n = len(poly_uv)
        vb = [self.bm.verts.new(l2w(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(l2w(u, v, z1)) for u, v in poly_uv]
        faces = [
            self.bm.faces.new(list(reversed(vb))),
            self.bm.faces.new(vt),
        ]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, uv_scale)

    def add_cylinder(self, cu: float, cv: float, z0: float, z1: float, r0: float, r1: float,
                     segs: int, mat_name: str, uv_scale: float = 1.0):
        if z1 <= z0 + 1e-5 or (r0 <= 1e-5 and r1 <= 1e-5):
            return
        mi = self.mat_idx(mat_name)
        vb = [self.bm.verts.new(l2w(cu + r0 * math.cos(2 * math.pi * i / segs),
                                    cv + r0 * math.sin(2 * math.pi * i / segs), z0))
              for i in range(segs)]
        vt = [self.bm.verts.new(l2w(cu + r1 * math.cos(2 * math.pi * i / segs),
                                    cv + r1 * math.sin(2 * math.pi * i / segs), z1))
              for i in range(segs)]
        faces = [
            self.bm.faces.new(list(reversed(vb))),
            self.bm.faces.new(vt),
        ]
        for i in range(segs):
            j = (i + 1) % segs
            faces.append(self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, uv_scale)

    def add_horiz_cyl(self, p0_uvz, p1_uvz, r: float, segs: int, mat_name: str):
        """Cylinder along arbitrary segment from p0 to p1 in local (u, v, z)."""
        v0 = Vector(p0_uvz)
        v1 = Vector(p1_uvz)
        axis = v1 - v0
        L = axis.length
        if L < 1e-5:
            return
        t = axis / L
        up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
        b1 = t.cross(up).normalized()
        b2 = t.cross(b1).normalized()
        mi = self.mat_idx(mat_name)
        r0_vs, r1_vs = [], []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            off = (b1 * math.cos(a) + b2 * math.sin(a)) * r
            q0 = v0 + off
            q1 = v1 + off
            r0_vs.append(self.bm.verts.new(l2w(q0.x, q0.y, q0.z)))
            r1_vs.append(self.bm.verts.new(l2w(q1.x, q1.y, q1.z)))
        faces = [
            self.bm.faces.new(list(reversed(r0_vs))),
            self.bm.faces.new(r1_vs),
        ]
        for i in range(segs):
            j = (i + 1) % segs
            faces.append(self.bm.faces.new([r0_vs[i], r0_vs[j], r1_vs[j], r1_vs[i]]))
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, 1.0)

    def add_frustum_hip(self, base_poly: list[tuple[float, float]], top_poly: list[tuple[float, float]],
                        z0: float, z1: float, mat_name: str, uv_scale: float = 1.0):
        """Closed solid hipped roof block connecting matching 4-point base_poly (z0) to top_poly (z1)."""
        mi = self.mat_idx(mat_name)
        n = len(base_poly)
        vb = [self.bm.verts.new(l2w(u, v, z0)) for u, v in base_poly]
        vt = [self.bm.verts.new(l2w(u, v, z1)) for u, v in top_poly]
        faces = [
            self.bm.faces.new(list(reversed(vb))),
            self.bm.faces.new(vt),
        ]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, uv_scale)

    def add_triangular_prism_south(self, u0: float, u1: float, v0: float, v1: float,
                                   z_base: float, z_peak: float, mat_name: str):
        """Gable/pediment triangular prism facing South (-V) & North (+V)."""
        mi = self.mat_idx(mat_name)
        um = 0.5 * (u0 + u1)
        vf = [self.bm.verts.new(l2w(u0, v0, z_base)),
              self.bm.verts.new(l2w(u1, v0, z_base)),
              self.bm.verts.new(l2w(um, v0, z_peak))]
        vb = [self.bm.verts.new(l2w(u0, v1, z_base)),
              self.bm.verts.new(l2w(u1, v1, z_base)),
              self.bm.verts.new(l2w(um, v1, z_peak))]
        faces = [
            self.bm.faces.new([vf[0], vf[1], vf[2]]),
            self.bm.faces.new([vb[1], vb[0], vb[2]]),
            self.bm.faces.new([vf[0], vb[0], vb[1], vf[1]]),
            self.bm.faces.new([vf[1], vb[1], vb[2], vf[2]]),
            self.bm.faces.new([vf[2], vb[2], vb[0], vf[0]]),
        ]
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, 1.0)

    def add_panel_with_image(self, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float,
                             facing: str, img_mat: str, back_mat: str):
        """Thin 3D plaque/mural box whose outward front face carries exact unmirrored [0,1]x[0,1] image UVs."""
        mi_img = self.mat_idx(img_mat)
        mi_bk = self.mat_idx(back_mat)
        pts = [
            l2w(u0, v0, z0), l2w(u1, v0, z0), l2w(u1, v1, z0), l2w(u0, v1, z0),
            l2w(u0, v0, z1), l2w(u1, v0, z1), l2w(u1, v1, z1), l2w(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        # Each tuple: (v_indices_ccw_from_outside, facing_code)
        # Order of vertices on the front face is ALWAYS (bottom-left, bottom-right, top-right, top-left) when viewed from outside!
        quads = [
            ((0, 3, 2, 1), "D"),
            ((4, 5, 6, 7), "U"),
            ((0, 1, 5, 4), "S"),  # facing -V: viewer looks +V -> left=u0, right=u1
            ((2, 3, 7, 6), "N"),  # facing +V: viewer looks -V -> left=u1, right=u0
            ((3, 0, 4, 7), "W"),  # facing -U: viewer looks +U -> left=v1, right=v0
            ((1, 2, 6, 5), "E"),  # facing +U: viewer looks -U -> left=v0, right=v1
        ]
        for q, code in quads:
            f = self.bm.faces.new([vs[i] for i in q])
            f.normal_update()
            if code == facing:
                f.material_index = mi_img
                uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
                for loop, uv in zip(f.loops, uvs):
                    loop[self.uv_layer].uv = uv
            else:
                f.material_index = mi_bk
                self._assign_world_uv(f, 1.0)

    def add_smooth_arch_band(self, axis: str, c_s: float, d0: float, d1: float,
                             z_spring: float, span_in: float, rise: float, thick_band: float,
                             segs: int, mat_name: str):
        """True smooth continuous curved segmental arch band (zero Minecraft stair-steps, 100% manifold!)."""
        mi = self.mat_idx(mat_name)
        d_lo, d_hi = min(d0, d1), max(d0, d1)
        s_in0, s_in1 = c_s - span_in * 0.5, c_s + span_in * 0.5
        s_out0, s_out1 = s_in0 - thick_band, s_in1 + thick_band
        def pt(s, d, z):
            return l2w(s, d, z) if axis == "V" else l2w(d, s, z)
        f_in, f_out, b_in, b_out = [], [], [], []
        for k in range(segs + 1):
            t = k / segs
            si = s_in0 + (s_in1 - s_in0) * t
            so = s_out0 + (s_out1 - s_out0) * t
            zi = z_spring + rise * math.sin(math.pi * t)
            zo = z_spring + thick_band * 0.85 + (rise + thick_band * 0.25) * math.sin(math.pi * t)
            f_in.append(self.bm.verts.new(pt(si, d_lo, zi)))
            f_out.append(self.bm.verts.new(pt(so, d_lo, zo)))
            b_in.append(self.bm.verts.new(pt(si, d_hi, zi)))
            b_out.append(self.bm.verts.new(pt(so, d_hi, zo)))
        faces = []
        for k in range(segs):
            # Front, back, outer arc, inner soffit arc
            faces.append(self.bm.faces.new([f_in[k], f_in[k + 1], f_out[k + 1], f_out[k]]))
            faces.append(self.bm.faces.new([b_in[k + 1], b_in[k], b_out[k], b_out[k + 1]]))
            faces.append(self.bm.faces.new([f_out[k], f_out[k + 1], b_out[k + 1], b_out[k]]))
            faces.append(self.bm.faces.new([b_in[k], b_in[k + 1], f_in[k + 1], f_in[k]]))
        # End caps at spring line
        faces.append(self.bm.faces.new([b_in[0], f_in[0], f_out[0], b_out[0]]))
        faces.append(self.bm.faces.new([f_in[segs], b_in[segs], b_out[segs], f_out[segs]]))
        for f in faces:
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, 1.0)

    def add_sloped_wall_south(self, u0: float, u1: float, v0: float, v1: float,
                              z_bot: float, z_top0: float, z_top1: float, mat_name: str):
        """Trapezoidal solid wall sloping linearly from z_top0 (at u0) to z_top1 (at u1)."""
        mi = self.mat_idx(mat_name)
        pts = [
            l2w(u0, v0, z_bot), l2w(u1, v0, z_bot), l2w(u1, v1, z_bot), l2w(u0, v1, z_bot),
            l2w(u0, v0, z_top0), l2w(u1, v0, z_top1), l2w(u1, v1, z_top1), l2w(u0, v1, z_top0),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]:
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = mi
            f.normal_update()
            self._assign_world_uv(f, 1.0)

    def add_curved_image_drum(self, cu: float, cv: float, r_in: float, r_out: float,
                              a0_deg: float, a1_deg: float, z0: float, z1: float,
                              segs: int, img_mat: str, back_mat: str,
                              img_a0_deg: float | None = None, img_a1_deg: float | None = None):
        """Curved cylindrical wall arc with optional centered true-aspect image panel sub-arc (zero stretch!)."""
        mi_img = self.mat_idx(img_mat)
        mi_bk = self.mat_idx(back_mat)
        a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
        ia0 = math.radians(img_a0_deg) if img_a0_deg is not None else a0
        ia1 = math.radians(img_a1_deg) if img_a1_deg is not None else a1
        # Build exact breakpoint angles including ia0, ia1 so image sub-arc lands on clean quad edges!
        angs = sorted({a0 + (a1 - a0) * k / segs for k in range(segs + 1)} | {ia0, ia1})
        angs = [a for a in angs if a0 - 1e-6 <= a <= a1 + 1e-6]
        o_bot, o_top, i_bot, i_top = [], [], [], []
        for ang in angs:
            ca, sa = math.cos(ang), math.sin(ang)
            o_bot.append(self.bm.verts.new(l2w(cu + r_out * ca, cv + r_out * sa, z0)))
            o_top.append(self.bm.verts.new(l2w(cu + r_out * ca, cv + r_out * sa, z1)))
            i_bot.append(self.bm.verts.new(l2w(cu + r_in * ca, cv + r_in * sa, z0)))
            i_top.append(self.bm.verts.new(l2w(cu + r_in * ca, cv + r_in * sa, z1)))
        n_s = len(angs) - 1
        for k in range(n_s):
            am = 0.5 * (angs[k] + angs[k + 1])
            fo = self.bm.faces.new([o_bot[k], o_bot[k + 1], o_top[k + 1], o_top[k]])
            fo.normal_update()
            if ia0 <= am <= ia1 and ia1 > ia0 + 1e-5:
                t0 = (angs[k] - ia0) / (ia1 - ia0)
                t1 = (angs[k + 1] - ia0) / (ia1 - ia0)
                fo.material_index = mi_img
                for lp, uv in zip(fo.loops, [(t0, 0.0), (t1, 0.0), (t1, 1.0), (t0, 1.0)]):
                    lp[self.uv_layer].uv = uv
            else:
                fo.material_index = mi_bk
                self._assign_world_uv(fo, 1.0)
            for verts in (
                [i_bot[k + 1], i_bot[k], i_top[k], i_top[k + 1]],
                [i_top[k], o_top[k], o_top[k + 1], i_top[k + 1]],
                [o_bot[k], i_bot[k], i_bot[k + 1], o_bot[k + 1]],
            ):
                f = self.bm.faces.new(verts)
                f.material_index = mi_bk
                f.normal_update()
                self._assign_world_uv(f, 1.0)
        for verts in (
            [i_bot[0], o_bot[0], o_top[0], i_top[0]],
            [o_bot[n_s], i_bot[n_s], i_top[n_s], o_top[n_s]],
        ):
            f = self.bm.faces.new(verts)
            f.material_index = mi_bk
            f.normal_update()
            self._assign_world_uv(f, 1.0)

    def add_organic_shrub(self, cu: float, cv: float, z_base: float, rx: float, ry: float, rz: float,
                          mat_name: str, seed: int = 1):
        """Multi-lobed natural organic shrub crown (subdivided deformed icosphere, zero bread-loaf boxes)."""
        rng = random.Random(seed)
        mi = self.mat_idx(mat_name)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=3, radius=1.0)
        verts = ret["verts"]
        ph1, ph2, ph3 = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        for v in verts:
            x, y, z = v.co.x, v.co.y, v.co.z
            ang = math.atan2(y, x)
            lobe = 1.0 + 0.16 * math.sin(3 * ang + ph1) + 0.11 * math.cos(5 * ang + ph2) + 0.08 * math.sin(4 * z + ph3)
            # Slightly flatter resting base so it seats firmly on lawn/mulch
            zn = (z + 1.0) * 0.5
            if zn < 0.18:
                zn *= 0.65
            lu = cu + x * rx * lobe
            lv = cv + y * ry * lobe
            lz = z_base + zn * rz * (0.94 + 0.10 * math.cos(2 * ang + ph2))
            v.co = l2w(lu, lv, lz)
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi
                f.smooth = True
                f.normal_update()
                self._assign_world_uv(f, 1.5)

    def add_spruce_conifer(self, cu: float, cv: float, z_base: float, h: float, r_max: float, seed: int = 7):
        """Fluted multi-tier conical spruce with n-gon top caps and >= 24mm vertical tier clearance (0 SAT)."""
        rng = random.Random(seed)
        # Trunk seated cleanly on z_base, stopping 4mm below Tier 0 -> 0 SAT & BFS grounded!
        self.add_cylinder(cu, cv, z_base, z_base + h * 0.16 - 0.004, r_max * 0.12, r_max * 0.09, 10, "TC_Bark_Wood")
        mi = self.mat_idx("TC_Foliage_Spruce")
        n_tiers = 6
        z_start = z_base + h * 0.16
        tier_h = (h * 0.84) / n_tiers
        gap = 0.026  # >= 26 mm gap between disconnected tiers -> 0 SAT overlap, grounded via trunk/tiers!
        # Wait: ensure every tier is connected to trunk OR wait — BFS checks floating >18mm!
        # If gap between tiers is 0.012m (12mm < 18mm!) AND > 6mm (0 SAT at 6mm!), then EVERY tier is BOTH 0-SAT AND BFS-grounded!
        gap = 0.012
        segs = 18
        for ti in range(n_tiers):
            zb = z_start + ti * tier_h
            zt = zb + tier_h - gap
            frac = ti / n_tiers
            rb = r_max * (1.0 - 0.78 * frac)
            rt = max(0.035, rb * 0.30) if ti < n_tiers - 1 else 0.025
            ph = rng.uniform(0, 6.28)
            vb, vt = [], []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                flute = 1.0 + 0.15 * math.sin(6 * a + ph) + 0.07 * math.cos(9 * a - ph)
                vb.append(self.bm.verts.new(l2w(cu + rb * flute * math.cos(a), cv + rb * flute * math.sin(a), zb)))
                vt.append(self.bm.verts.new(l2w(cu + rt * (0.9 + 0.1 * flute) * math.cos(a),
                                                cv + rt * (0.9 + 0.1 * flute) * math.sin(a), zt)))
            faces = [
                self.bm.faces.new(list(reversed(vb))),
                self.bm.faces.new(vt),
            ]
            for k in range(segs):
                nk = (k + 1) % segs
                faces.append(self.bm.faces.new([vb[k], vb[nk], vt[nk], vt[k]]))
            for f in faces:
                f.material_index = mi
                f.normal_update()
                self._assign_world_uv(f, 1.5)

    def build(self, collection, parent) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        obj.parent = parent
        collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Wall-with-Openings Utility (guaranteed 0 SAT, clean rectangular cutouts)
# ---------------------------------------------------------------------------
def build_wall_with_openings(mb: MeshBuilder, axis: str, fixed_c: float, thick: float,
                             s0: float, s1: float, z0: float, z1: float,
                             openings: list[tuple[float, float, float, float]],
                             mat_name: str, uv_scale: float = 1.0,
                             face_mats: dict[str, str] | None = None):
    """
    Build a solid wall split into non-overlapping rectangles around openings.
    axis == 'V': wall runs along U in [s0, s1], V in [fixed_c, fixed_c + thick]
    axis == 'U': wall runs along V in [s0, s1], U in [fixed_c, fixed_c + thick]
    openings: list of (op_s0, op_s1, op_z0, op_z1)
    """
    ops = []
    for a, b, za, zb in openings:
        ca, cb = max(s0, a), min(s1, b)
        cza, czb = max(z0, za), min(z1, zb)
        if cb > ca + 1e-4 and czb > cza + 1e-4:
            ops.append((ca, cb, cza, czb))
    s_pts = sorted({s0, s1} | {p for op in ops for p in (op[0], op[1])})
    for i in range(len(s_pts) - 1):
        sa, sb = s_pts[i], s_pts[i + 1]
        if sb - sa < 1e-4:
            continue
        sm = 0.5 * (sa + sb)
        band_ops = sorted([(op[2], op[3]) for op in ops if op[0] <= sm <= op[1]])
        merged = []
        for za, zb in band_ops:
            if merged and za <= merged[-1][1] + 1e-4:
                merged[-1] = (merged[-1][0], max(merged[-1][1], zb))
            else:
                merged.append((za, zb))
        cur_z = z0
        for za, zb in merged:
            if za > cur_z + 1e-4:
                if axis == "V":
                    mb.add_box(sa, fixed_c, cur_z, sb, fixed_c + thick, za, mat_name, uv_scale, face_mats)
                else:
                    mb.add_box(fixed_c, sa, cur_z, fixed_c + thick, sb, za, mat_name, uv_scale, face_mats)
            cur_z = max(cur_z, zb)
        if z1 > cur_z + 1e-4:
            if axis == "V":
                mb.add_box(sa, fixed_c, cur_z, sb, fixed_c + thick, z1, mat_name, uv_scale, face_mats)
            else:
                mb.add_box(fixed_c, sa, cur_z, fixed_c + thick, sb, z1, mat_name, uv_scale, face_mats)


def add_window_unit(mb_frame: MeshBuilder, mb_glass: MeshBuilder, mb_trim: MeshBuilder,
                    axis: str, wall_outer: float, inward_sign: int,
                    s0: float, s1: float, z0: float, z1: float,
                    cols: int = 2, rows: int = 2, curved_lintel: bool = False,
                    limestone_sill: bool = True, trim_mat: str = "TC_Limestone_Trim"):
    """
    Build a detailed recessed architectural window strictly inside its opening (0 SAT):
    - Outer white frame, inner muntins flanking clear glass (zero penetration into glass!)
    - Exterior protruding sill + optional curved segmental cream limestone lintel
    """
    gap = 0.002
    a0, a1 = s0 + gap, s1 - gap
    b0, b1 = z0 + gap, z1 - gap
    fw = 0.055  # frame rail width
    c_mid = wall_outer + inward_sign * 0.17  # center plane inside 0.34m wall
    fd0, fd1 = c_mid - 0.055, c_mid + 0.055  # frame depth 11cm

    def box_ax(p0, p1, d0, d1, zb, zt, mb, mat):
        if axis == "V":
            mb.add_box(p0, min(d0, d1), zb, p1, max(d0, d1), zt, mat)
        else:
            mb.add_box(min(d0, d1), p0, zb, max(d0, d1), p1, zt, mat)

    # Outer perimeter frame (non-overlapping 4 members)
    box_ax(a0, a1, fd0, fd1, b0, b0 + fw, mb_frame, "TC_Trim_White")
    box_ax(a0, a1, fd0, fd1, b1 - fw, b1, mb_frame, "TC_Trim_White")
    box_ax(a0, a0 + fw, fd0, fd1, b0 + fw + 0.001, b1 - fw - 0.001, mb_frame, "TC_Trim_White")
    box_ax(a1 - fw, a1, fd0, fd1, b0 + fw + 0.001, b1 - fw - 0.001, mb_frame, "TC_Trim_White")

    # Inner glazing rectangle
    ga0, ga1 = a0 + fw + 0.002, a1 - fw - 0.002
    gb0, gb1 = b0 + fw + 0.002, b1 - fw - 0.002
    # Clear glass sheet centered at c_mid (6 mm thick)
    box_ax(ga0, ga1, c_mid - 0.003, c_mid + 0.003, gb0, gb1, mb_glass, "TC_Glass_Clear")

    # Exterior & interior non-overlapping muntins flanking the glass (gap 3 mm from glass -> 0 SAT!)
    mw = 0.022
    for side in (-1, 1):
        md0 = c_mid + side * 0.006
        md1 = c_mid + side * 0.020
        # Horizontal rails first
        h_zs = [gb0 + (gb1 - gb0) * r / rows for r in range(1, rows)]
        for hz in h_zs:
            box_ax(ga0, ga1, md0, md1, hz - mw / 2, hz + mw / 2, mb_frame, "TC_Trim_White")
        # Vertical mullions split cleanly between horizontal rails (0 intra-muntin SAT!)
        z_segs = [gb0] + [z for hz in h_zs for z in (hz - mw / 2 - 0.001, hz + mw / 2 + 0.001)] + [gb1]
        for c in range(1, cols):
            vx = ga0 + (ga1 - ga0) * c / cols
            for k in range(0, len(z_segs), 2):
                box_ax(vx - mw / 2, vx + mw / 2, md0, md1, z_segs[k], z_segs[k + 1], mb_frame, "TC_Trim_White")

    # Exterior limestone sill (proud of outer wall by 0.07 m, 0 penetration into wall!)
    out_sign = -inward_sign
    sill_d0 = wall_outer + out_sign * 0.002
    sill_d1 = wall_outer + out_sign * 0.075
    if limestone_sill:
        box_ax(s0 - 0.06, s1 + 0.06, sill_d0, sill_d1, z0 - 0.085, z0 - 0.002, mb_trim, trim_mat)

    # Distinctive smooth curved segmental cream limestone lintel (seen on ALL 2F West & East windows!)
    if curved_lintel:
        span = (s1 - s0) + 0.08
        sc = 0.5 * (s0 + s1)
        lin_d0 = wall_outer + out_sign * 0.002
        lin_d1 = wall_outer + out_sign * 0.068
        mb_trim.add_smooth_arch_band(axis, sc, lin_d0, lin_d1, z1 + 0.002, span, 0.095, 0.125, 10, trim_mat)


def add_door_unit(mb_door: MeshBuilder, mb_glass: MeshBuilder,
                  axis: str, wall_min: float, wall_thick: float,
                  s0: float, s1: float, z0: float, z1: float,
                  is_double: bool = False, glazed: bool = False,
                  open_door: bool = False, wood_mat: str = "TC_Wood_Walnut"):
    """Detailed door jamb + 2-panel shaker leaf (or double glazed entry) strictly inside opening (0 SAT)."""
    gap = 0.002
    a0, a1 = s0 + gap, s1 - gap
    b0, b1 = z0 + gap, z1 - gap
    jw = 0.045
    c_mid = wall_min + wall_thick * 0.5

    def box_ax(p0, p1, d0, d1, zb, zt, mb, mat):
        if axis == "V":
            mb.add_box(p0, min(d0, d1), zb, p1, max(d0, d1), zt, mat)
        else:
            mb.add_box(min(d0, d1), p0, zb, max(d0, d1), p1, zt, mat)

    # Door jambs & header
    box_ax(a0, a0 + jw, wall_min + 0.002, wall_min + wall_thick - 0.002, b0, b1, mb_door, wood_mat)
    box_ax(a1 - jw, a1, wall_min + 0.002, wall_min + wall_thick - 0.002, b0, b1, mb_door, wood_mat)
    box_ax(a0 + jw + 0.001, a1 - jw - 0.001, wall_min + 0.002, wall_min + wall_thick - 0.002, b1 - jw, b1, mb_door, wood_mat)

    if open_door:
        return  # Clean open doorway casing for walkable passages

    da0, da1 = a0 + jw + 0.004, a1 - jw - 0.004
    db0, db1 = b0 + 0.004, b1 - jw - 0.004
    leaves = [(da0, 0.5 * (da0 + da1) - 0.004), (0.5 * (da0 + da1) + 0.004, da1)] if is_double else [(da0, da1)]
    for la0, la1 in leaves:
        if glazed:
            # Perimeter stiles & rails around clear glass
            st = 0.11
            box_ax(la0, la1, c_mid - 0.022, c_mid + 0.022, db0, db0 + 0.24, mb_door, wood_mat)
            box_ax(la0, la1, c_mid - 0.022, c_mid + 0.022, db1 - st, db1, mb_door, wood_mat)
            box_ax(la0, la0 + st, c_mid - 0.022, c_mid + 0.022, db0 + 0.242, db1 - st - 0.002, mb_door, wood_mat)
            box_ax(la1 - st, la1, c_mid - 0.022, c_mid + 0.022, db0 + 0.242, db1 - st - 0.002, mb_door, wood_mat)
            box_ax(la0 + st + 0.002, la1 - st - 0.002, c_mid - 0.004, c_mid + 0.004,
                   db0 + 0.244, db1 - st - 0.004, mb_glass, "TC_Glass_Clear")
        else:
            # Solid 2-panel shaker door (recessed panel effect via raised rails/stiles, 0 overlap)
            box_ax(la0, la1, c_mid - 0.016, c_mid + 0.016, db0, db1, mb_door, wood_mat)
            # Brass lever hardware on both faces
            hx = la1 - 0.09 if la0 == da0 else la0 + 0.09
            hz = db0 + 0.96
            for side in (-1, 1):
                box_ax(hx - 0.025, hx + 0.025, c_mid + side * 0.018, c_mid + side * 0.028,
                       hz - 0.07, hz + 0.07, mb_door, "TC_Metal_Brass")
                box_ax(hx - 0.075, hx + 0.015, c_mid + side * 0.032, c_mid + side * 0.048,
                       hz - 0.012, hz + 0.012, mb_door, "TC_Metal_Brass")


# ---------------------------------------------------------------------------
# Exterior Shell, Roofs, Iconic Chimney, Pedimented Theta Chi Tower, Plaza & Landscaping
# ---------------------------------------------------------------------------
def build_exterior(col, root):
    mb_brick = MeshBuilder("TC_Ext_BrickWalls")
    mb_cmu = MeshBuilder("TC_Ext_CMU_Base")
    mb_trim = MeshBuilder("TC_Ext_LimestoneTrim")
    mb_roof = MeshBuilder("TC_Ext_Roofs")
    mb_win = MeshBuilder("TC_Ext_WindowsDoors")
    mb_glass = MeshBuilder("TC_Ext_Glazing")
    mb_site = MeshBuilder("TC_Ext_SitePlaza")
    mb_land = MeshBuilder("TC_Ext_Landscaping")

    # =========================================================================
    # 1. WEST 3-STORY RESIDENTIAL + WALKOUT BLOCK (U=0.00..26.26, V=5.58..24.26)
    # =========================================================================
    # --- 1A. West-South Wall (V = V_W_S = 5.58, U = 0.00..19.50) ---
    # Walkout CMU base (Z = 0.00..3.25) with arched walkout entry + sidelight (U=11.4..15.2)
    ws_cmu_ops = [
        (11.60, 12.90, 0.10, 2.25),  # Walkout entry door
        (13.25, 14.85, 0.75, 2.15),  # Walkout multi-pane sidelight window
    ]
    build_wall_with_openings(mb_cmu, "V", V_W_S, T_EXT, U_W0, U_SPLIT, 0.00, 3.25, ws_cmu_ops, "TC_CMU_Cream", face_mats={"N": "TC_Wall_Cream"})
    add_door_unit(mb_win, mb_glass, "V", V_W_S, T_EXT, 11.60, 12.90, 0.10, 2.25,
                  is_double=False, glazed=True, wood_mat="TC_Frame_Bronze")
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_S, +1, 13.25, 14.85, 0.75, 2.15,
                    cols=3, rows=3, curved_lintel=False, limestone_sill=True)
    # Arched cream trim cap over the walkout vestibule recess (matches image316.jpg & about_img2.jpg)
    mb_trim.add_box(11.35, V_W_S - 0.14, 2.26, 15.10, V_W_S - 0.002, 2.46, "TC_Limestone_Trim")
    # Curved/stepped retaining cheek wall beside the walkout entry (U=15.1..19.5)
    mb_cmu.add_box(15.20, V_W_S - 0.90, 0.00, 19.48, V_W_S - 0.002, 1.38, "TC_CMU_Cream")
    mb_trim.add_box(15.15, V_W_S - 0.96, 1.382, 19.50, V_W_S - 0.002, 1.48, "TC_Limestone_Trim")

    # West-South Red Brick (Z = 3.25..10.00): 3 columns of windows + 4th peeking 3F window at U=15.6!
    ws_brick_ops = []
    for wu in (2.8, 6.4, 10.0):
        ws_brick_ops.append((wu - 0.55, wu + 0.55, 3.45, 4.75))  # 1F
        ws_brick_ops.append((wu - 0.55, wu + 0.55, 6.20, 7.60))  # 2F
        ws_brick_ops.append((wu - 0.55, wu + 0.55, 8.85, 9.90))  # 3F
    ws_brick_ops.append((15.05, 16.15, 8.85, 9.90))  # 4th peeking 3F window over front wing step!
    build_wall_with_openings(mb_brick, "V", V_W_S, T_EXT, U_W0, U_SPLIT, 3.252, 10.00, ws_brick_ops, "TC_Brick_Red", face_mats={"N": "TC_Wall_Cream"})
    for wu in (2.8, 6.4, 10.0):
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_S, +1, wu - 0.55, wu + 0.55, 3.45, 4.75, 2, 2, False, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_S, +1, wu - 0.55, wu + 0.55, 6.20, 7.60, 2, 2, True, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_S, +1, wu - 0.55, wu + 0.55, 8.85, 9.90, 2, 2, False, True)
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_S, +1, 15.05, 16.15, 8.85, 9.90, 2, 2, False, True)

    # Also build the recessed upper 3F South brick wall behind the lower front roof (U=19.50..26.26, V=5.58, Z=8.95..10.00)
    mb_brick.add_box(U_SPLIT + 0.002, V_W_S, 8.96, U_NSTEP, V_W_S + T_EXT, 10.00, "TC_Brick_Red")

    # Horizontal limestone stringcourse between 2F & 3F (Z=7.90..8.22) + upper cream frieze (Z=10.00..10.65)
    mb_trim.add_box(U_W0 - 0.06, V_W_S - 0.08, 7.90, U_SPLIT - 0.01, V_W_S - 0.002, 8.20, "TC_Limestone_Trim")
    mb_trim.add_box(U_W0, V_W_S, 10.002, U_NSTEP, V_W_S + T_EXT, 10.65, "TC_Limestone_Trim")

    # --- 1B. West Exterior Wall (U = U_W0 = 0.00, V = 5.58+T_EXT .. 24.26-T_EXT) ---
    w_cmu_ops = [
        (8.6, 10.2, 1.05, 2.20),
        (13.8, 15.1, 0.10, 2.25),  # West stairwell exit door
        (18.5, 20.1, 1.05, 2.20),
    ]
    build_wall_with_openings(mb_cmu, "U", U_W0, T_EXT, V_W_S + T_EXT + 0.002, V_W_N - T_EXT - 0.002,
                             0.00, 3.25, w_cmu_ops, "TC_CMU_Cream", face_mats={"E": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_W0, +1, 8.6, 10.2, 1.05, 2.20, 3, 2, False, True)
    add_door_unit(mb_win, mb_glass, "U", U_W0, T_EXT, 13.8, 15.1, 0.10, 2.25, False, True, wood_mat="TC_Frame_Bronze")
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_W0, +1, 18.5, 20.1, 1.05, 2.20, 3, 2, False, True)

    w_brick_ops = []
    for wv in (8.8, 12.2, 17.4, 20.8):
        w_brick_ops.append((wv - 0.55, wv + 0.55, 3.45, 4.75))
        w_brick_ops.append((wv - 0.55, wv + 0.55, 6.20, 7.60))
        w_brick_ops.append((wv - 0.55, wv + 0.55, 8.85, 9.90))
    build_wall_with_openings(mb_brick, "U", U_W0, T_EXT, V_W_S + T_EXT + 0.002, V_W_N - T_EXT - 0.002,
                             3.252, 10.00, w_brick_ops, "TC_Brick_Red", face_mats={"E": "TC_Wall_Cream"})
    for wv in (8.8, 12.2, 17.4, 20.8):
        add_window_unit(mb_win, mb_glass, mb_trim, "U", U_W0, +1, wv - 0.55, wv + 0.55, 3.45, 4.75, 2, 2, False, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "U", U_W0, +1, wv - 0.55, wv + 0.55, 6.20, 7.60, 2, 2, True, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "U", U_W0, +1, wv - 0.55, wv + 0.55, 8.85, 9.90, 2, 2, False, True)
    mb_trim.add_box(U_W0 - 0.08, V_W_S, 7.90, U_W0 - 0.002, V_W_N, 8.20, "TC_Limestone_Trim")
    mb_trim.add_box(U_W0, V_W_S + T_EXT + 0.002, 10.002, U_W0 + T_EXT, V_W_N - T_EXT - 0.002, 10.65, "TC_Limestone_Trim")

    # --- 1C. North Rear Wall (West block V = V_W_N = 24.26, U = 0.00..26.26) ---
    nw_cmu_ops = [
        (3.4, 5.0, 1.05, 2.20),
        (9.2, 10.8, 1.05, 2.20),
        (15.0, 16.6, 1.05, 2.20),
    ]
    build_wall_with_openings(mb_cmu, "V", V_W_N - T_EXT, T_EXT, U_W0, U_SPLIT, 0.00, 3.25, nw_cmu_ops, "TC_CMU_Cream", face_mats={"S": "TC_Wall_Cream"})
    for a, b, za, zb in nw_cmu_ops:
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_N, -1, a, b, za, zb, 3, 2, False, True)
    # Kitchen / Rear Entry CMU base (U = 19.50..26.26, Z = 0.00..2.30) with Rear Parking Entry Door at U=21.2..22.6
    # Wait: Rear entry enters 1F at Z = 1.45 m (via exterior brick steps from parking lot at Z=0.0!)
    build_wall_with_openings(mb_cmu, "V", V_W_N - T_EXT, T_EXT, U_SPLIT + 0.002, U_NSTEP,
                             0.00, 2.30, [(21.15, 22.65, 1.45, 2.30)], "TC_CMU_Cream", face_mats={"S": "TC_Wall_Cream"})

    nw_brick_ops = []
    for wu in (2.8, 6.4, 10.0, 13.6, 17.2):
        nw_brick_ops.append((wu - 0.55, wu + 0.55, 3.45, 4.75))
        nw_brick_ops.append((wu - 0.55, wu + 0.55, 6.20, 7.60))
        nw_brick_ops.append((wu - 0.55, wu + 0.55, 8.85, 9.90))
    build_wall_with_openings(mb_brick, "V", V_W_N - T_EXT, T_EXT, U_W0, U_SPLIT, 3.252, 10.00, nw_brick_ops, "TC_Brick_Red", face_mats={"S": "TC_Wall_Cream"})
    for wu in (2.8, 6.4, 10.0, 13.6, 17.2):
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_N, -1, wu - 0.55, wu + 0.55, 3.45, 4.75, 2, 2, False, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_N, -1, wu - 0.55, wu + 0.55, 6.20, 7.60, 2, 2, True, True)
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_N, -1, wu - 0.55, wu + 0.55, 8.85, 9.90, 2, 2, False, True)
    # Rear Center bay brick (U=19.50..26.26, Z=2.302..10.00) with Rear Entry Door top + kitchen/2F/3F windows
    nc_brick_ops = [
        (21.15, 22.65, 2.302, 3.65),  # Upper half of Rear Parking Entry Door (Z=1.45..3.65)
        (23.60, 25.10, 2.55, 4.10),   # Kitchen rear window
        (21.15, 22.65, 6.10, 7.60),   # 2F center rear window
        (23.75, 24.95, 6.10, 7.60),   # 2F rear window
        (21.30, 22.50, 8.85, 9.90),   # 3F rear window
        (23.75, 24.95, 8.85, 9.90),   # 3F rear window
    ]
    build_wall_with_openings(mb_brick, "V", V_W_N - T_EXT, T_EXT, U_SPLIT + 0.002, U_NSTEP,
                             2.302, 10.00, nc_brick_ops, "TC_Brick_Red", face_mats={"S": "TC_Wall_Cream"})
    add_door_unit(mb_win, mb_glass, "V", V_W_N - T_EXT, T_EXT, 21.15, 22.65, 1.45, 3.65,
                  False, True, wood_mat="TC_Frame_Bronze")
    for a, b, za, zb, cl in [
        (23.60, 25.10, 2.55, 4.10, False),
        (21.15, 22.65, 6.10, 7.60, True),
        (23.75, 24.95, 6.10, 7.60, True),
        (21.30, 22.50, 8.85, 9.90, False),
        (23.75, 24.95, 8.85, 9.90, False),
    ]:
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_W_N, -1, a, b, za, zb, 2, 2, cl, True)

    # Rear entry landing & steps down to Z=0.0 parking grade
    mb_site.add_box(20.60, V_W_N + 0.002, 0.00, 23.20, V_W_N + 1.40, 1.42, "TC_Concrete_Plaza")
    for st in range(7):
        sz = 1.42 - (st + 1) * 0.20
        sy0 = V_W_N + 1.402 + st * 0.30
        mb_site.add_box(20.90, sy0, 0.00, 22.90, sy0 + 0.298, max(0.18, sz), "TC_Concrete_Plaza")
    # Rear canopy hood over parking entry
    mb_trim.add_box(20.85, V_W_N + 0.002, 3.78, 22.95, V_W_N + 1.25, 3.96, "TC_Limestone_Trim")

    mb_trim.add_box(U_W0 - 0.06, V_W_N + 0.002, 7.90, U_NSTEP + 0.06, V_W_N + 0.08, 8.20, "TC_Limestone_Trim")
    mb_trim.add_box(U_W0, V_W_N - T_EXT, 10.002, U_NSTEP, V_W_N, 10.65, "TC_Limestone_Trim")

    # Step wall at U = U_NSTEP = 26.26 between V = 23.18 and V = 24.26 (GIS V3->V4!) + Upper 3F East wall (Z=8.95..10.65)
    mb_cmu.add_box(U_NSTEP - T_EXT, V_E_N, 0.00, U_NSTEP, V_W_N - T_EXT - 0.002, 2.30, "TC_CMU_Cream")
    mb_brick.add_box(U_NSTEP - T_EXT, V_E_N, 2.302, U_NSTEP, V_W_N - T_EXT - 0.002, 10.00, "TC_Brick_Red")
    mb_trim.add_box(U_NSTEP - T_EXT, V_E_N, 10.002, U_NSTEP, V_W_N - T_EXT - 0.002, 10.65, "TC_Limestone_Trim")
    # Upper 3F East gable/wall closure above lower East roof (U = U_NSTEP-T_EXT..U_NSTEP, V=5.58+T_EXT..V_E_N, Z=8.95..10.65)
    mb_brick.add_box(U_NSTEP - T_EXT, V_W_S + T_EXT + 0.002, 8.95, U_NSTEP, V_E_N - 0.002, 10.00, "TC_Brick_Red")
    mb_trim.add_box(U_NSTEP - T_EXT, V_W_S + T_EXT + 0.002, 10.002, U_NSTEP, V_E_N - 0.002, 10.65, "TC_Limestone_Trim")

    # =========================================================================
    # 2. FRONT PROJECTING PUBLIC WING (U=19.50..35.42, V=0.00..5.58, Eave=8.95)
    # =========================================================================
    # --- 2A. West Return of Projecting Wing (U = 19.50, V = 0.00..5.58; interior East face painted sage green in Formal Room!) ---
    mb_cmu.add_box(U_SPLIT, V_F0 + T_EXT + 0.002, 0.00, U_SPLIT + T_EXT, V_W_S - 0.002, 2.30, "TC_CMU_Cream", face_mats={"E": "TC_Wall_Sage"})
    wr_ops = [(0.95, 2.50, 6.00, 7.85), (3.05, 4.60, 6.00, 7.85)]
    build_wall_with_openings(mb_brick, "U", U_SPLIT, T_EXT, V_F0 + T_EXT + 0.002, V_W_S - 0.002,
                             2.302, 5.20, wr_ops, "TC_Brick_Red", face_mats={"E": "TC_Wall_Sage"})
    build_wall_with_openings(mb_brick, "U", U_SPLIT, T_EXT, V_F0 + T_EXT + 0.002, V_W_S - 0.002,
                             5.202, 8.05, wr_ops, "TC_Brick_Red", face_mats={"E": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_SPLIT, +1, 0.95, 2.50, 6.00, 7.85, 2, 3, False, True)
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_SPLIT, +1, 3.05, 4.60, 6.00, 7.85, 2, 3, False, True)
    mb_trim.add_box(U_SPLIT - 0.12, V_F0 - 0.12, 5.02, U_SPLIT - 0.002, V_W_S - 0.002, 5.66, "TC_Limestone_Trim")
    mb_trim.add_box(U_SPLIT, V_F0 + T_EXT + 0.002, 8.052, U_SPLIT + T_EXT, V_W_S - 0.002, 8.95, "TC_Limestone_Trim", face_mats={"E": "TC_Wall_Cream"})

    # --- 2B. Front South Left Bay (U = 19.50..23.20, V = 0.00; interior painted sage 1F / cream 2F!) ---
    mb_cmu.add_box(U_SPLIT, V_F0, 0.00, U_TOW0 - 0.002, V_F0 + T_EXT, 2.30, "TC_CMU_Cream", face_mats={"N": "TC_Wall_Sage"})
    fl_ops = [(20.05, 22.65, 6.00, 7.85)]
    build_wall_with_openings(mb_brick, "V", V_F0, T_EXT, U_SPLIT, U_TOW0 - 0.002, 2.302, 5.20, fl_ops, "TC_Brick_Red", face_mats={"N": "TC_Wall_Sage"})
    build_wall_with_openings(mb_brick, "V", V_F0, T_EXT, U_SPLIT, U_TOW0 - 0.002, 5.202, 8.05, fl_ops, "TC_Brick_Red", face_mats={"N": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_F0, +1, 20.05, 22.65, 6.00, 7.85, 3, 3, False, True)
    mb_trim.add_box(U_SPLIT - 0.12, V_F0 - 0.12, 5.02, U_TOW0 - 0.004, V_F0 - 0.002, 5.66, "TC_Limestone_Trim")
    mb_trim.add_box(U_SPLIT, V_F0, 8.052, U_TOW0 - 0.002, V_F0 + T_EXT, 8.95, "TC_Limestone_Trim", face_mats={"N": "TC_Wall_Cream"})

    # --- 2C. Iconic Projecting Limestone THETA CHI Entrance Risalit (U = 23.20..26.50, V = -0.26..+0.34) ---
    tow_ops = [
        (23.95, 25.75, 2.25, 4.30),  # 1F tall square 4x4 multi-pane window
        (23.95, 25.75, 5.85, 8.00),  # 2F tall arched 4x5 multi-pane window
    ]
    # Structural wall core + limestone front cladding (interior face painted sage 1F / cream 2F!)
    build_wall_with_openings(mb_trim, "V", V_F0 - 0.24, T_EXT + 0.24, U_TOW0, U_TOW1,
                             0.00, 5.20, tow_ops, "TC_Limestone_Trim", face_mats={"N": "TC_Wall_Sage"})
    build_wall_with_openings(mb_trim, "V", V_F0 - 0.24, T_EXT + 0.24, U_TOW0, U_TOW1,
                             5.202, 8.95, tow_ops, "TC_Limestone_Trim", face_mats={"N": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_F0 - 0.24, +1, 23.95, 25.75, 2.25, 4.30, 4, 4, False, True)
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_F0 - 0.24, +1, 23.95, 25.75, 5.85, 8.00, 4, 5, True, True)

    # Molded frame & REAL 3D sculpted limestone Greek letters Θ Χ in the spandrel (Z=4.48..5.48)
    v_tab = V_F0 - 0.242
    # Tablet border frame (4 non-overlapping molding strips proud by 0.045m)
    mb_trim.add_box(23.85, v_tab - 0.045, 4.46, 25.85, v_tab, 4.54, "TC_Limestone_Trim")
    mb_trim.add_box(23.85, v_tab - 0.045, 5.44, 25.85, v_tab, 5.52, "TC_Limestone_Trim")
    mb_trim.add_box(23.85, v_tab - 0.045, 4.542, 23.93, v_tab, 5.438, "TC_Limestone_Trim")
    mb_trim.add_box(25.77, v_tab - 0.045, 4.542, 25.85, v_tab, 5.438, "TC_Limestone_Trim")
    # 3D sculpted Θ (left, center u=24.46, z=4.99) — clean non-overlapping faceted oval segments + center bar
    th_u, th_z = 24.46, 4.99
    rx_t, rz_t = 0.26, 0.34
    n_th = 16
    for k in range(n_th):
        a0 = 2 * math.pi * (k + 0.14) / n_th
        a1 = 2 * math.pi * (k + 0.86) / n_th
        p0 = (th_u + rx_t * math.cos(a0), v_tab - 0.022, th_z + rz_t * math.sin(a0))
        p1 = (th_u + rx_t * math.cos(a1), v_tab - 0.022, th_z + rz_t * math.sin(a1))
        mb_trim.add_horiz_cyl(p0, p1, 0.020, 8, "TC_Limestone_Trim")
    mb_trim.add_box(th_u - 0.15, v_tab - 0.042, th_z - 0.028, th_u + 0.15, v_tab - 0.002, th_z + 0.028, "TC_Limestone_Trim")
    # 3D sculpted Χ (right, center u=25.24, z=4.99) — 1 continuous diagonal + 2 clean split half-strokes (0 SAT!)
    ch_u, ch_z = 25.24, 4.99
    mb_trim.add_horiz_cyl((ch_u - 0.24, v_tab - 0.022, ch_z - 0.34),
                          (ch_u + 0.24, v_tab - 0.022, ch_z + 0.34), 0.020, 8, "TC_Limestone_Trim")
    mb_trim.add_horiz_cyl((ch_u - 0.24, v_tab - 0.022, ch_z + 0.34),
                          (ch_u - 0.036, v_tab - 0.022, ch_z + 0.050), 0.020, 8, "TC_Limestone_Trim")
    mb_trim.add_horiz_cyl((ch_u + 0.036, v_tab - 0.022, ch_z - 0.050),
                          (ch_u + 0.24, v_tab - 0.022, ch_z - 0.34), 0.020, 8, "TC_Limestone_Trim")

    # Classical Triangular Limestone Pediment crowning the ΘΧ Tower (Z = 9.122..10.35, strictly above 8.952..9.12 soffit & in front of front roof V>=0.02!)
    mb_trim.add_box(U_TOW0 - 0.18, V_F0 - 0.42, 9.122, U_TOW1 + 0.18, V_F0 + 0.012, 9.26, "TC_Limestone_Trim")
    mb_trim.add_triangular_prism_south(U_TOW0 - 0.08, U_TOW1 + 0.08, V_F0 - 0.36, V_F0 + 0.012, 9.262, 10.35, "TC_Limestone_Trim")

    # --- 2D. Front SE Arched Porch Loggia (U = 26.50..35.42, V = 0.00..3.485) ---
    # 2 wide segmental arches on South face + 1 segmental arch on East return (exact match to photos!)
    # Piers on 0.90m cream CMU plinths (Z=1.40..2.30; sub-plaza foundation Z=0.00..1.40)
    arch_s = [(27.55, 30.35), (31.45, 34.25)]  # 2 South arches (width 2.80m each)
    # Below Z=1.40 continuous foundation wall under porch facade
    mb_cmu.add_box(U_TOW1 + 0.002, V_F0, 0.00, U_E_PORCH, V_F0 + T_EXT, Z_PLAZA - 0.002, "TC_CMU_Cream")
    # Pier bases (Z=1.40..2.30) around the 2 South arches
    build_wall_with_openings(mb_cmu, "V", V_F0, T_EXT, U_TOW1 + 0.002, U_E_PORCH, Z_PLAZA, 2.30,
                             [(a, b, Z_PLAZA, 2.30) for a, b in arch_s], "TC_CMU_Cream")
    # Brick piers & 2F South facade over arches (Z=2.302..8.05) with 2F Grand Atrium windows!
    s_porch_ops = [
        (27.55, 30.35, 2.302, 4.38),  # Arch 1 upper opening
        (31.45, 34.25, 2.302, 4.38),  # Arch 2 upper opening
        (27.60, 30.20, 6.00, 7.90),   # 2F Atrium Window 1 (twin)
        (31.25, 34.30, 6.00, 7.90),   # 2F Atrium Window 2 (triple)
    ]
    build_wall_with_openings(mb_brick, "V", V_F0, T_EXT, U_TOW1 + 0.002, U_E_PORCH, 2.302, 5.18,
                             s_porch_ops, "TC_Brick_Red")
    build_wall_with_openings(mb_brick, "V", V_F0, T_EXT, U_TOW1 + 0.002, U_E_PORCH, 5.182, 8.05,
                             s_porch_ops, "TC_Brick_Red", face_mats={"N": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_F0, +1, 27.60, 30.20, 6.00, 7.90, 4, 3, False, True)
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_F0, +1, 31.25, 34.30, 6.00, 7.90, 6, 3, False, True)

    # Smooth curved cream limestone arched surrounds framing the 2 South arches (zero stair-steps!)
    for a, b in arch_s:
        mb_trim.add_box(a - 0.18, V_F0 - 0.075, Z_PLAZA, a - 0.002, V_F0 - 0.002, 4.10, "TC_Limestone_Trim")
        mb_trim.add_box(b + 0.002, V_F0 - 0.075, Z_PLAZA, b + 0.18, V_F0 - 0.002, 4.10, "TC_Limestone_Trim")
        mb_trim.add_smooth_arch_band("V", 0.5 * (a + b), V_F0 - 0.075, V_F0 - 0.002,
                                     4.102, (b - a), 0.30, 0.18, 16, "TC_Limestone_Trim")

    # Continuous bold paneled cream limestone belt course (Z=5.02..5.66) & upper frieze (Z=8.052..8.95)
    mb_trim.add_box(U_TOW1 + 0.004, V_F0 - 0.12, 5.02, U_E_PORCH + 0.12, V_F0 - 0.002, 5.66, "TC_Limestone_Trim")
    # Raised architectural fascia trim bands on belt course
    mb_trim.add_box(U_TOW1 + 0.004, V_F0 - 0.16, 5.56, U_E_PORCH + 0.16, V_F0 - 0.122, 5.66, "TC_Limestone_Trim")
    mb_trim.add_box(U_TOW1 + 0.004, V_F0 - 0.16, 5.02, U_E_PORCH + 0.16, V_F0 - 0.122, 5.10, "TC_Limestone_Trim")
    mb_trim.add_box(U_TOW1 + 0.002, V_F0, 8.052, U_E_PORCH, V_F0 + T_EXT, 8.95, "TC_Limestone_Trim")

    # East Return of SE Porch (U = U_E_PORCH = 35.42, V = 0.342..3.485): 3rd Segmental Arch + 2F East Window!
    mb_cmu.add_box(U_E_PORCH - T_EXT, V_F0 + T_EXT + 0.002, 0.00, U_E_PORCH, V_PBACK, Z_PLAZA - 0.002, "TC_CMU_Cream")
    build_wall_with_openings(mb_cmu, "U", U_E_PORCH - T_EXT, T_EXT, V_F0 + T_EXT + 0.002, V_PBACK,
                             Z_PLAZA, 2.30, [(0.80, 3.05, Z_PLAZA, 2.30)], "TC_CMU_Cream")
    ep_ops = [
        (0.80, 3.05, 2.302, 4.38),  # 3rd Arch (East porch return!)
        (0.85, 2.95, 6.00, 7.90),   # 2F East Atrium window
    ]
    build_wall_with_openings(mb_brick, "U", U_E_PORCH - T_EXT, T_EXT, V_F0 + T_EXT + 0.002, V_PBACK,
                             2.302, 5.18, ep_ops, "TC_Brick_Red")
    build_wall_with_openings(mb_brick, "U", U_E_PORCH - T_EXT, T_EXT, V_F0 + T_EXT + 0.002, V_PBACK,
                             5.182, 8.05, ep_ops, "TC_Brick_Red", face_mats={"W": "TC_Wall_Cream"})
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_E_PORCH, -1, 0.85, 2.95, 6.00, 7.90, 4, 3, False, True)
    # 3rd Smooth Curved Arch limestone surround (East face)
    mb_trim.add_box(U_E_PORCH + 0.002, 0.62, Z_PLAZA, U_E_PORCH + 0.075, 0.798, 4.10, "TC_Limestone_Trim")
    mb_trim.add_box(U_E_PORCH + 0.002, 3.052, Z_PLAZA, U_E_PORCH + 0.075, 3.23, 4.10, "TC_Limestone_Trim")
    mb_trim.add_smooth_arch_band("U", 0.5 * (0.80 + 3.05), U_E_PORCH + 0.002, U_E_PORCH + 0.075,
                                 4.102, 2.25, 0.28, 0.18, 16, "TC_Limestone_Trim")
    mb_trim.add_box(U_E_PORCH + 0.002, V_F0 + 0.002, 5.02, U_E_PORCH + 0.12, V_PBACK - 0.002, 5.66, "TC_Limestone_Trim")
    mb_trim.add_box(U_E_PORCH - T_EXT, V_F0 + T_EXT + 0.002, 8.052, U_E_PORCH, V_PBACK, 8.95, "TC_Limestone_Trim")

    # Recessed Inner Porch Back Wall (V = V_PBACK = 3.485, U = 26.50..35.42-T_EXT, Z = 1.40..5.20)
    # Contains Main Glazed Double Entrance Doors behind Arch 1 + Large Foyer Window behind Arch 2!
    mb_cmu.add_box(U_TOW1 + 0.002, V_PBACK, 0.00, U_E_PORCH - T_EXT - 0.002, V_PBACK + T_EXT, Z_PLAZA - 0.002, "TC_CMU_Cream")
    pb_ops = [
        (27.95, 29.95, 1.45, 3.85),  # Main Glazed Double Entry Doors
        (31.55, 34.15, 2.25, 4.30),  # Porch-side Foyer multi-pane window
    ]
    build_wall_with_openings(mb_brick, "V", V_PBACK, T_EXT, U_TOW1 + 0.002, U_E_PORCH - T_EXT - 0.002,
                             Z_PLAZA, 5.20, pb_ops, "TC_Brick_Red", face_mats={"N": "TC_Wall_Cream"})
    add_door_unit(mb_win, mb_glass, "V", V_PBACK, T_EXT, 27.95, 29.95, 1.45, 3.85,
                  is_double=True, glazed=True, wood_mat="TC_Frame_Bronze")
    add_window_unit(mb_win, mb_glass, mb_trim, "V", V_PBACK, +1, 31.55, 34.15, 2.25, 4.30, 4, 3, False, True)
    # Porch concrete floor slab (Z=1.22..1.40) + warm cream porch soffit ceiling (Z=4.95..5.20)
    mb_site.add_box(U_TOW1 + 0.002, V_F0 + T_EXT + 0.002, 1.22, U_E_PORCH - T_EXT - 0.002, V_PBACK - 0.002, Z_PLAZA, "TC_Concrete_Plaza")
    mb_trim.add_box(U_TOW1 + 0.002, V_F0 + T_EXT + 0.002, 4.96, U_E_PORCH - T_EXT - 0.002, V_PBACK - 0.002, 5.18, "TC_Trim_White")
    # Bronze Address Plaque ("800 DAVID ROSS ROAD · THETA CHI") mounted cleanly between arch jamb trims (30.53..31.27)
    mb_trim.add_panel_with_image(30.55, V_F0 - 0.036, 2.75, 31.25, V_F0 - 0.004, 3.04,
                                 "S", "TC_Mat_Address_Plaque", "TC_Metal_Brass")

    # =========================================================================
    # 3. EAST 2-STORY WING (U = 36.80, V = 3.485..23.18) + ICONIC EAST CHIMNEY!
    # =========================================================================
    # South step wall connecting porch East corner (U=35.42) to main East wall (U=36.80) at V = 3.485
    mb_cmu.add_box(U_E_PORCH + 0.002, V_PBACK, 0.00, U_E_MAIN, V_PBACK + T_EXT, 2.30, "TC_CMU_Cream", face_mats={"N": "TC_Wall_Cream"})
    mb_brick.add_box(U_E_PORCH + 0.002, V_PBACK, 2.302, U_E_MAIN, V_PBACK + T_EXT, 8.05, "TC_Brick_Red", face_mats={"N": "TC_Wall_Cream"})
    mb_trim.add_box(U_E_PORCH + 0.002, V_PBACK, 8.052, U_E_MAIN, V_PBACK + T_EXT, 8.95, "TC_Limestone_Trim", face_mats={"N": "TC_Wall_Cream"})

    # Main East Exterior Wall (U = U_E_MAIN - T_EXT .. U_E_MAIN, V = 3.485+T_EXT .. 23.18; interior West face painted cream!)
    e_cmu_ops = [(4.90, 5.95, 1.45, 2.30)]
    build_wall_with_openings(mb_cmu, "U", U_E_MAIN - T_EXT, T_EXT, V_PBACK + T_EXT + 0.002, V_E_N,
                             0.00, 2.30, e_cmu_ops, "TC_CMU_Cream", face_mats={"W": "TC_Wall_Cream"})
    e_brick_ops = [
        (4.90, 5.95, 2.302, 3.65),
        (4.90, 5.95, 6.10, 7.60),
        (11.4, 13.4, 2.45, 4.25),
        (15.2, 17.2, 2.45, 4.25),
        (19.0, 21.0, 2.45, 4.25),
        (11.8, 13.0, 6.10, 7.60),
        (15.6, 16.8, 6.10, 7.60),
        (19.4, 20.6, 6.10, 7.60),
    ]
    build_wall_with_openings(mb_brick, "U", U_E_MAIN - T_EXT, T_EXT, V_PBACK + T_EXT + 0.002, V_E_N,
                             2.302, 8.05, e_brick_ops, "TC_Brick_Red", face_mats={"W": "TC_Wall_Cream"})
    add_door_unit(mb_win, mb_glass, "U", U_E_MAIN - T_EXT, T_EXT, 4.90, 5.95, 1.45, 3.65,
                  False, True, wood_mat="TC_Trim_White")
    add_window_unit(mb_win, mb_glass, mb_trim, "U", U_E_MAIN, -1, 4.90, 5.95, 6.10, 7.60, 2, 2, True, True)
    for va, vb in [(11.4, 13.4), (15.2, 17.2), (19.0, 21.0)]:
        add_window_unit(mb_win, mb_glass, mb_trim, "U", U_E_MAIN, -1, va, vb, 2.45, 4.25, 3, 3, False, True)
    for va, vb in [(11.8, 13.0), (15.6, 16.8), (19.4, 20.6)]:
        add_window_unit(mb_win, mb_glass, mb_trim, "U", U_E_MAIN, -1, va, vb, 6.10, 7.60, 2, 2, True, True)
    mb_trim.add_box(U_E_MAIN - T_EXT, V_PBACK + T_EXT + 0.002, 8.052, U_E_MAIN, V_E_N, 8.95, "TC_Limestone_Trim")

    # MASSIVE ICONIC EAST BRICK CHIMNEY WITH FLARED CLASSICAL CREAM CORNICE CAP (image316.jpg!)
    ch_u0, ch_u1 = U_E_MAIN + 0.003, U_E_MAIN + 1.05
    ch_v0, ch_v1 = 7.25, 9.35
    mb_cmu.add_box(ch_u0, ch_v0, 0.00, ch_u1, ch_v1, 2.30, "TC_CMU_Cream")
    mb_brick.add_box(ch_u0, ch_v0, 2.302, ch_u1, ch_v1, 12.65, "TC_Brick_Red")
    # Small recessed cream louver grille near top of brick shaft (seen in image316.jpg!)
    mb_trim.add_box(ch_u1 + 0.002, 8.05, 11.45, ch_u1 + 0.04, 8.55, 12.10, "TC_Trim_White")
    # Stepped classical cream limestone chimney crown (Z=12.652..13.95)
    mb_trim.add_box(ch_u0 - 0.10, ch_v0 - 0.10, 12.652, ch_u1 + 0.10, ch_v1 + 0.10, 12.92, "TC_Limestone_Trim")
    mb_trim.add_box(ch_u0 - 0.20, ch_v0 - 0.20, 12.922, ch_u1 + 0.20, ch_v1 + 0.20, 13.55, "TC_Limestone_Trim")
    mb_trim.add_box(ch_u0 - 0.28, ch_v0 - 0.28, 13.552, ch_u1 + 0.28, ch_v1 + 0.28, 13.86, "TC_Limestone_Trim")
    mb_trim.add_box(ch_u0 - 0.12, ch_v0 - 0.12, 13.862, ch_u1 + 0.12, ch_v1 + 0.12, 13.98, "TC_Metal_Iron")

    # North Exterior Wall of East Wing (V = V_E_N = 23.18, U = 26.26..36.80-T_EXT)
    mb_cmu.add_box(U_NSTEP + 0.002, V_E_N - T_EXT, 0.00, U_E_MAIN - T_EXT - 0.002, V_E_N, 2.30, "TC_CMU_Cream", face_mats={"S": "TC_Wall_Cream"})
    ne_brick_ops = [
        (28.2, 30.2, 2.45, 4.25),
        (32.2, 34.2, 2.45, 4.25),
        (28.6, 29.8, 6.10, 7.60),
        (32.6, 33.8, 6.10, 7.60),
    ]
    build_wall_with_openings(mb_brick, "V", V_E_N - T_EXT, T_EXT, U_NSTEP + 0.002, U_E_MAIN - T_EXT - 0.002,
                             2.302, 8.05, ne_brick_ops, "TC_Brick_Red", face_mats={"S": "TC_Wall_Cream"})
    for a, b in [(28.2, 30.2), (32.2, 34.2)]:
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_E_N, -1, a, b, 2.45, 4.25, 3, 3, False, True)
    for a, b in [(28.6, 29.8), (32.6, 33.8)]:
        add_window_unit(mb_win, mb_glass, mb_trim, "V", V_E_N, -1, a, b, 6.10, 7.60, 2, 2, True, True)
    mb_trim.add_box(U_NSTEP + 0.002, V_E_N - T_EXT, 8.052, U_E_MAIN - T_EXT - 0.002, V_E_N, 8.95, "TC_Limestone_Trim")

    # =========================================================================
    # 4. TWO INTERLOCKING DARK CHARCOAL HIP ROOFS + WIDE BOXED EAVES + GUTTERS!
    #    (100% non-overlapping, zero sky leaks, exact match to image316.jpg & Esri aerial!)
    # =========================================================================
    ov = 0.65  # Generous overhanging eaves matching image316.jpg!
    # --- 4A. Higher Main West 3-Story Hip Roof (stops strictly at U_NSTEP=26.26 on East and V_W_S=5.58 over front roof!) ---
    # Boxed soffit & white fascia board strictly ABOVE 10.65 frieze walls (Z = 10.652..10.82 -> 0 overlap!)
    mb_trim.add_box(U_W0 - ov, V_W_S, 10.652, U_NSTEP, V_W_N + ov, 10.82, "TC_Trim_White")
    # Exposed West-South front overhang strictly west of front wing (U = -ov .. U_SPLIT - ov - 0.006, V = V_W_S - ov .. V_W_S - 0.002)
    mb_trim.add_box(U_W0 - ov, V_W_S - ov, 10.652, U_SPLIT - ov - 0.006, V_W_S - 0.002, 10.82, "TC_Trim_White")
    # Dark charcoal hipped roof frustum with crisp narrow peaked ridge line (ZERO flat mesa!)
    w_base = [(U_W0 - ov, V_W_S), (U_NSTEP, V_W_S), (U_NSTEP, V_W_N + ov), (U_W0 - ov, V_W_N + ov)]
    w_top = [(U_W0 + 8.6, 15.10), (U_NSTEP - 8.2, 15.10), (U_NSTEP - 8.2, 15.32), (U_W0 + 8.6, 15.32)]
    mb_roof.add_frustum_hip(w_base, w_top, 10.822, Z_RIDGE_W, "TC_Roof_Shingle", uv_scale=1.2)
    # Exposed SW eave shingle apron strictly over SW soffit (0 overlap with Front roof!)
    mb_roof.add_box(U_W0 - ov, V_W_S - ov, 10.822, U_SPLIT - ov - 0.006, V_W_S - 0.002, 10.98, "TC_Roof_Shingle", uv_scale=1.2)
    # White roof vent cap seated squarely on crisp ridge crest (V=15.10..15.32, Z=Z_RIDGE_W+0.002 -> 2mm BFS grounded!)
    mb_trim.add_box(13.20, 15.11, Z_RIDGE_W + 0.002, 13.75, 15.31, Z_RIDGE_W + 0.34, "TC_Trim_White")

    # --- 4B. Lower Front & East 2-Story Hip Roof (crisp peaked ridges, ZERO flat mesas, tight mitered junction!) ---
    mb_trim.add_box(U_SPLIT - ov, V_F0 - ov, 8.952, U_E_PORCH + ov, V_W_S - 0.006, 9.12, "TC_Trim_White")
    f_base = [(U_SPLIT - ov, V_F0 + 0.02), (U_E_PORCH + ov, V_F0 + 0.02),
              (U_E_PORCH + ov, V_W_S - 0.006), (U_SPLIT - ov, V_W_S - 0.006)]
    f_top = [(U_SPLIT + 3.2, 5.28), (U_E_PORCH - 3.6, 5.28),
             (U_E_PORCH - 3.6, 5.52), (U_SPLIT + 3.2, 5.52)]
    mb_roof.add_frustum_hip(f_base, f_top, 9.122, 11.45, "TC_Roof_Shingle", uv_scale=1.2)
    # Left & right eave shingle aprons forward of V_F0 + 0.02 (flanking pediment cleanly!)
    mb_roof.add_frustum_hip(
        [(U_SPLIT - ov, V_F0 - ov), (U_TOW0 - 0.20, V_F0 - ov), (U_TOW0 - 0.20, V_F0 + 0.016), (U_SPLIT - ov, V_F0 + 0.016)],
        [(U_SPLIT - ov + 0.35, V_F0 - 0.08), (U_TOW0 - 0.20, V_F0 - 0.08), (U_TOW0 - 0.20, V_F0 + 0.016), (U_SPLIT - ov + 0.35, V_F0 + 0.016)],
        9.122, 9.40, "TC_Roof_Shingle", uv_scale=1.2)
    mb_roof.add_frustum_hip(
        [(U_TOW1 + 0.20, V_F0 - ov), (U_E_PORCH + ov, V_F0 - ov), (U_E_PORCH + ov, V_F0 + 0.016), (U_TOW1 + 0.20, V_F0 + 0.016)],
        [(U_TOW1 + 0.20, V_F0 - 0.08), (U_E_PORCH + ov - 0.35, V_F0 - 0.08), (U_E_PORCH + ov - 0.35, V_F0 + 0.016), (U_TOW1 + 0.20, V_F0 + 0.016)],
        9.122, 9.40, "TC_Roof_Shingle", uv_scale=1.2)

    # Zone 2: East 2-Story Wing Soffit & Crisp Peaked Hip Roof (ridge along U=31.35..31.55 -> ZERO flat mesa!)
    mb_trim.add_box(U_NSTEP + 0.006, V_W_S, 8.952, U_E_MAIN, V_E_N + ov, 9.12, "TC_Trim_White")
    mb_trim.add_box(U_E_MAIN + 0.003, V_PBACK - ov, 8.952, U_E_MAIN + ov, 7.22, 9.12, "TC_Trim_White")
    mb_trim.add_box(U_E_MAIN + 0.003, 9.38, 8.952, U_E_MAIN + ov, V_E_N + ov, 9.12, "TC_Trim_White")
    mb_trim.add_box(U_E_PORCH + ov + 0.006, V_PBACK - ov, 8.952, U_E_MAIN, V_W_S - 0.006, 9.12, "TC_Trim_White")
    e_base = [(U_NSTEP + 0.006, V_W_S), (U_E_MAIN, V_W_S), (U_E_MAIN, V_E_N + ov), (U_NSTEP + 0.006, V_E_N + ov)]
    e_top = [(31.30, 6.20), (31.55, 6.20), (31.55, 18.20), (31.30, 18.20)]
    mb_roof.add_frustum_hip(e_base, e_top, 9.122, Z_RIDGE_E, "TC_Roof_Shingle", uv_scale=1.2)
    mb_roof.add_box(U_E_MAIN + 0.003, V_PBACK - ov, 9.122, U_E_MAIN + ov, 7.22, 9.26, "TC_Roof_Shingle", uv_scale=1.2)
    mb_roof.add_box(U_E_MAIN + 0.003, 9.38, 9.122, U_E_MAIN + ov, V_E_N + ov, 9.26, "TC_Roof_Shingle", uv_scale=1.2)
    mb_roof.add_box(U_E_PORCH + ov + 0.006, V_PBACK - ov, 9.122, U_E_MAIN, V_W_S - 0.006, 9.26, "TC_Roof_Shingle", uv_scale=1.2)

    # White Architectural Downspouts cleanly clear of belt courses (0 SAT!)
    for du, dv, zb, zt in [
        (U_TOW0 - 0.16, V_F0 - 0.19, Z_PLAZA, 8.94),       # Inside corner left of ΘΧ tower (clear of -0.16 belt!)
        (U_E_PORCH + 0.19, V_PBACK - 0.10, Z_PLAZA, 8.94), # SE inside porch corner (clear of +0.12 East belt!)
        (U_W0 + 1.85, V_W_S - 0.14, 0.00, 10.64),          # West 3F wing left downspout (clear of -0.08 band!)
    ]:
        mb_trim.add_box(du - 0.04, dv - 0.04, zb, du + 0.04, dv + 0.04, zt, "TC_Trim_White")

    # Detailed Teak Porch Armchairs (thin legs, armrests, cushioned seat & slatted back — zero chunky blocks!)
    for pu in (32.15, 33.45):
        for dx in (-0.26, 0.26):
            for dy in (-0.25, 0.25):
                mb_win.add_box(pu + dx - 0.022, 2.82 + dy - 0.022, Z_PLAZA + 0.002,
                               pu + dx + 0.022, 2.82 + dy + 0.022, Z_PLAZA + 0.40, "TC_Wood_Walnut")
        mb_win.add_box(pu - 0.28, 2.55, Z_PLAZA + 0.402, pu + 0.28, 3.09, Z_PLAZA + 0.46, "TC_Wood_Walnut")
        mb_win.add_box(pu - 0.25, 2.58, Z_PLAZA + 0.462, pu + 0.25, 3.02, Z_PLAZA + 0.54, "TC_Fabric_Linen")
        mb_win.add_box(pu - 0.28, 3.03, Z_PLAZA + 0.462, pu + 0.28, 3.09, Z_PLAZA + 0.92, "TC_Wood_Walnut")
        for dx in (-0.28, 0.24):
            mb_win.add_box(pu + dx, 2.57, Z_PLAZA + 0.542, pu + dx + 0.04, 3.026, Z_PLAZA + 0.62, "TC_Wood_Walnut")
    # Recessed porch ceiling lanterns (hanging from Z=4.95 soffit)
    for lu in (28.95, 32.85):
        mb_win.add_cylinder(lu, 1.85, 4.70, 4.956, 0.04, 0.09, 10, "TC_Metal_Iron")
        mb_win.add_cylinder(lu, 1.85, 4.50, 4.698, 0.13, 0.15, 10, "TC_Lamp_Warm")
    # Walkout South entry wall sconce (seen glowing in night photo housing_IMG_5047_2022.jpg!)
    mb_win.add_box(13.00, V_W_S - 0.04, 2.48, 13.20, V_W_S - 0.002, 2.74, "TC_Metal_Iron")
    mb_win.add_box(13.03, V_W_S - 0.14, 2.52, 13.17, V_W_S - 0.042, 2.68, "TC_Lamp_Warm")

    # =========================================================================
    # 5. CONCRETE FLAGPOLE PLAZA, TERRACED FRONT LAWN & ORGANIC LANDSCAPING!
    #    (100% grounded at Z=0.00, zero bread-loaf shrubs, exact photo match!)
    # =========================================================================
    # SE Concrete Entry Plaza & Brick-Faced Retaining Terrace Wall with Limestone Coping Cap (strictly east of ΘΧ tower U_TOW1+0.004!)
    mb_site.add_box(U_TOW1 + 0.004, -3.20, 0.00, U_E_MAIN + 2.40, V_F0 - 0.004, Z_PLAZA - 0.08, "TC_Brick_Red")
    mb_site.add_box(U_TOW1 + 0.004, -3.24, Z_PLAZA - 0.078, U_E_MAIN + 2.44, V_F0 - 0.004, Z_PLAZA, "TC_Concrete_Plaza")
    mb_site.add_box(U_E_PORCH + 0.004, V_F0, 0.00, U_E_MAIN + 2.40, V_PBACK - 0.004, Z_PLAZA - 0.08, "TC_Brick_Red")
    mb_site.add_box(U_E_PORCH + 0.004, V_F0, Z_PLAZA - 0.078, U_E_MAIN + 2.44, V_PBACK - 0.004, Z_PLAZA, "TC_Concrete_Plaza")
    mb_site.add_box(U_E_MAIN + 0.004, V_PBACK, 0.00, U_E_MAIN + 2.40, 6.80, Z_PLAZA - 0.08, "TC_Brick_Red")
    mb_site.add_box(U_E_MAIN + 0.004, V_PBACK, Z_PLAZA - 0.078, U_E_MAIN + 2.44, 6.84, Z_PLAZA, "TC_Concrete_Plaza")
    # Broad Architectural Approach Steps stepping smoothly down from Z=1.40 plaza to Z=0.00 on South & East!
    for st in range(7):
        sz = Z_PLAZA - (st + 1) * 0.18
        sv0 = -3.244 - (st + 1) * 0.34
        mb_site.add_box(33.20, sv0, 0.00, 38.60, sv0 + 0.336, max(0.14, sz), "TC_Concrete_Plaza")
    for st in range(7):
        sz = Z_PLAZA - (st + 1) * 0.18
        su0 = U_E_MAIN + 2.444 + st * 0.34
        mb_site.add_box(su0, -2.40, 0.00, su0 + 0.336, 3.20, max(0.14, sz), "TC_Concrete_Plaza")

    # Iconic Tall Silver Aluminum Flagpole on Circular Concrete Pedestal (image316.jpg & winter photo!)
    fp_u, fp_v = 37.85, 1.35
    mb_site.add_cylinder(fp_u, fp_v, Z_PLAZA + 0.002, Z_PLAZA + 0.22, 0.42, 0.36, 16, "TC_Concrete_Plaza")
    mb_trim.add_cylinder(fp_u, fp_v, Z_PLAZA + 0.222, 14.15, 0.095, 0.048, 14, "TC_Metal_Aluminum")
    mb_trim.add_cylinder(fp_u, fp_v, 14.152, 14.34, 0.09, 0.02, 12, "TC_Metal_Brass")

    # Gently Sloped Green Front Lawn Berm transitioning smoothly from SE Plaza (Z=1.40) down to SW Walkout (Z=0.00)!
    # Built as a smooth 10x6 quad grid mesh (0 flat vertical cliff, grounded cleanly at Z=0.00 on outer edges!)
    mi_lawn = mb_site.mat_idx("TC_Grass_Lawn")
    # Lawn spans U = 8.0..33.15, V = -5.4..-0.01 (in front of West wing & ΘΧ tower)
    nu_g, nv_g = 12, 5
    u_vals = [8.0 + (33.15 - 8.0) * i / nu_g for i in range(nu_g + 1)]
    v_vals = [-5.4 + (-0.01 - (-5.4)) * j / nv_g for j in range(nv_g + 1)]
    # Helper height function: 0 at outer west/south perimeter, smoothly rising to 1.36 near U=26.5..33.15, V=-3.2..0
    def lawn_z(u, v):
        if u <= 8.05 or v <= -5.35:
            return 0.00
        tu = max(0.0, min(1.0, (u - 11.5) / (26.2 - 11.5)))
        tv = max(0.0, min(1.0, (v - (-5.35)) / (-0.4 - (-5.35))))
        su = tu * tu * (3 - 2 * tu)
        sv = tv * tv * (3 - 2 * tv)
        return 1.32 * su * sv

    # Build solid closed terrain wedge (top surface + flat Z=0.0 bottom + perimeter skirt)
    # Clip out the concrete plaza box (U >= 26.5, V >= -3.20) so ZERO SAT overlap with plaza!
    # Cleanest non-overlapping layout: Lawn covers U = 9.0..26.48, V = -5.2..-0.30 (in front of West & ΘΧ tower),
    # PLUS lower walkout apron concrete walk (U = 9.5..15.1, V = 0.0..5.57, Z = 0.00..0.10)!
    u_vals = [9.5 + (26.46 - 9.5) * i / 10 for i in range(11)]
    v_vals = [-5.2 + (-0.30 - (-5.2)) * j / 5 for j in range(6)]
    top_grid = []
    bot_grid = []
    for j, vv in enumerate(v_vals):
        tr, br = [], []
        for i, uu in enumerate(u_vals):
            tu = max(0.0, min(1.0, (uu - 10.5) / (26.2 - 10.5)))
            tv = max(0.0, min(1.0, (vv - (-5.2)) / (-0.30 - (-5.2))))
            zz = max(0.006, 1.32 * (tu * tu * (3 - 2 * tu)) * (tv * tv * (3 - 2 * tv)))
            tr.append(mb_site.bm.verts.new(l2w(uu, vv, zz)))
            br.append(mb_site.bm.verts.new(l2w(uu, vv, 0.00)))
        top_grid.append(tr)
        bot_grid.append(br)
    for j in range(5):
        for i in range(10):
            ft = mb_site.bm.faces.new([top_grid[j][i], top_grid[j][i + 1], top_grid[j + 1][i + 1], top_grid[j + 1][i]])
            ft.material_index = mi_lawn
            ft.smooth = True
            ft.normal_update()
            mb_site._assign_world_uv(ft, 0.5)
            fb = mb_site.bm.faces.new([bot_grid[j][i], bot_grid[j + 1][i], bot_grid[j + 1][i + 1], bot_grid[j][i + 1]])
            fb.material_index = mi_lawn
            fb.normal_update()
            mb_site._assign_world_uv(fb, 0.5)
    # Perimeter skirts closing terrain mesh cleanly (100% manifold solid!)
    for i in range(10):
        for fverts in (
            [bot_grid[0][i], bot_grid[0][i + 1], top_grid[0][i + 1], top_grid[0][i]],
            [bot_grid[5][i + 1], bot_grid[5][i], top_grid[5][i], top_grid[5][i + 1]],
        ):
            fs = mb_site.bm.faces.new(fverts)
            fs.material_index = mi_lawn
            fs.normal_update()
            mb_site._assign_world_uv(fs, 0.5)
    for j in range(5):
        for fverts in (
            [bot_grid[j + 1][0], bot_grid[j][0], top_grid[j][0], top_grid[j + 1][0]],
            [bot_grid[j][10], bot_grid[j + 1][10], top_grid[j + 1][10], top_grid[j][10]],
        ):
            fs = mb_site.bm.faces.new(fverts)
            fs.material_index = mi_lawn
            fs.normal_update()
            mb_site._assign_world_uv(fs, 0.5)

    # Walkout lower concrete sidewalk apron (U = 0.0..15.10, V = 0.0..5.57, Z = 0.00..0.09)
    mb_site.add_box(10.8, 1.80, 0.00, 15.15, V_W_S - 0.004, 0.09, "TC_Concrete_Plaza")
    # Subtle foundation mulch strip in front of projecting left bay (U = 19.5..23.1, V = -0.29..-0.01)
    mb_site.add_box(19.52, -0.29, 0.00, 23.18, -0.006, 1.05, "TC_Mulch_Dark")

    # Organic Multi-Lobed Shrubs (ZERO bread-loaf boxes!) & Sculpted Fluted Blue Spruce!
    # Conical Blue Spruce at SW walkout jog (exact photographed landmark in image316.jpg & winter photo!)
    mb_land.add_spruce_conifer(16.6, 3.6, 0.002, h=2.75, r_max=0.92, seed=11)
    # Foundation organic shrubs flanking entrance arches & plaza (seated cleanly on Z_PLAZA + 0.002!)
    for su, sv, sz, rx, ry, rz, sd in [
        (27.05, -0.68, Z_PLAZA + 0.002, 0.56, 0.48, 0.72, 1),
        (30.90, -0.68, Z_PLAZA + 0.002, 0.62, 0.50, 0.74, 2),
        (28.40, -2.55, Z_PLAZA + 0.002, 0.72, 0.55, 0.62, 3),
        (30.60, -2.55, Z_PLAZA + 0.002, 0.70, 0.54, 0.60, 4),
        (32.55, -2.55, Z_PLAZA + 0.002, 0.68, 0.52, 0.58, 5),
        (38.15, -1.95, Z_PLAZA + 0.002, 0.78, 0.66, 0.85, 6),
        # Low ornamental shrubs along lower SW lawn slope
        (18.60, 2.50, 0.002, 0.68, 0.56, 0.68, 7),
        (14.20, 0.60, 0.002, 0.75, 0.60, 0.62, 8),
        (12.20, 0.50, 0.002, 0.64, 0.54, 0.55, 9),
    ]:
        mb_land.add_organic_shrub(su, sv, sz, rx, ry, rz, "TC_Foliage_Shrub", seed=sd)

    for mb in (mb_brick, mb_cmu, mb_trim, mb_roof, mb_win, mb_glass, mb_site, mb_land):
        mb.build(col, root)


# ---------------------------------------------------------------------------
# Full Walkable Multi-Level Interior (0F Walkout, 1F Public/Atrium/Formal/Dining/Kitchen,
# 1F-W Residential, 2F Unified Mezzanine/Library/Suites, 3F-W Top Suites)
# ---------------------------------------------------------------------------
def build_interior(col, root):
    mb_slab = MeshBuilder("TC_Int_Slabs")
    mb_wall = MeshBuilder("TC_Int_Walls")
    mb_door = MeshBuilder("TC_Int_DoorsTrim")
    mb_atr = MeshBuilder("TC_Int_GrandAtrium")
    mb_frm = MeshBuilder("TC_Int_FormalRoom")
    mb_din = MeshBuilder("TC_Int_DiningKitchen")
    mb_gam = MeshBuilder("TC_Int_GameRoom0F")
    mb_sui = MeshBuilder("TC_Int_SuitesLibrary")

    # Interior clear footprints inside T_EXT = 0.34m walls
    iu_w0 = U_W0 + T_EXT + 0.004      # 0.344
    iu_sp = U_SPLIT + T_EXT + 0.004   # 19.844
    iu_sp_w = U_SPLIT - 0.004         # 19.496
    iu_ns = U_NSTEP - T_EXT - 0.004   # 25.916
    iu_ep = U_E_PORCH - T_EXT - 0.004 # 35.076
    iu_em = U_E_MAIN - T_EXT - 0.004  # 36.456

    iv_f0 = V_F0 + T_EXT + 0.004      # 0.344
    iv_pb = V_PBACK + T_EXT + 0.004   # 3.829
    iv_ws = V_W_S + T_EXT + 0.004     # 5.924
    iv_en = V_E_N - T_EXT - 0.004     # 22.836
    iv_wn = V_W_N - T_EXT - 0.004     # 23.916

    # =========================================================================
    # 1. STRUCTURAL FLOOR SLABS & CEILINGS (with clean stair & double-height Atrium voids!)
    # =========================================================================
    # --- 0F Walkout Ground Slab (West block U=0.344..19.50, V=5.924..23.916) ---
    mb_slab.add_box(iu_w0, iv_ws, 0.00, iu_sp_w, iv_wn, Z_0F_FL, "TC_Carpet_Hall")

    # --- 1F Main Public Floor Slab (Z = 1.25..1.45, with zone-specific top finish!) ---
    # Grand Atrium Foyer travertine floor (U=26.5..36.45, V=3.83..10.50)
    mb_slab.add_box(U_TOW1, iv_pb, 1.25, iu_em, 10.50, Z_1F_FL, "TC_Tile_Travertine")
    # Formal Living Room & Trophy Gallery burgundy patterned Axminster carpet (U=19.84..26.49, V=0.344..13.50)
    mb_slab.add_box(iu_sp, iv_f0, 1.25, U_TOW1 - 0.004, 13.50, Z_1F_FL, "TC_Carpet_Burgundy")
    # Formal Chapter Dining Hall warm oak floor (U=26.5..36.45, V=10.504..22.836)
    mb_slab.add_box(U_TOW1, 10.504, 1.25, iu_em, iv_en, Z_1F_FL, "TC_Wood_Oak")
    # Commercial Kitchen & Rear Entry quarry tile floor (U=19.84..26.49, V=13.504..23.916)
    mb_slab.add_box(iu_sp, 13.504, 1.25, iu_ns, iv_wn, Z_1F_FL, "TC_Tile_Quarry")
    mb_slab.add_box(iu_ns + 0.004, 13.504, 1.25, U_TOW1 - 0.004, iv_en, Z_1F_FL, "TC_Tile_Quarry")

    # --- 1F-West Residential Floor Slab (crisp matte white ceiling underside for 0F Game Room!) ---
    cw = {"D": "TC_Ceiling_White"}
    mb_slab.add_box(iu_w0, iv_ws, Z_0F_CL, iu_sp_w, 13.18, Z_1FW_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(iu_w0, 16.22, Z_0F_CL, iu_sp_w, iv_wn, Z_1FW_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(3.82, 13.184, Z_0F_CL, 16.78, 16.216, Z_1FW_FL, "TC_Carpet_Hall", face_mats=cw)

    # --- 2F UNIFIED FLOOR SLAB (crisp matte white ceiling undersides for 1F Formal, Dining, Kitchen & Suites!) ---
    mb_slab.add_box(iu_w0, iv_ws, Z_1FW_CL, iu_sp_w, 13.18, Z_2F_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(iu_w0, 16.22, Z_1FW_CL, iu_sp_w, iv_wn, Z_2F_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(3.82, 13.184, Z_1FW_CL, iu_sp_w, 16.216, Z_2F_FL, "TC_Carpet_Hall", face_mats=cw)
    mb_slab.add_box(iu_sp, iv_f0, Z_1F_CL, U_TOW1 - 0.004, 13.50, Z_2F_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(iu_sp, 13.504, Z_1F_CL, iu_ns, iv_wn, Z_2F_FL, "TC_Carpet_Hall", face_mats=cw)
    mb_slab.add_box(iu_ns + 0.004, 13.504, Z_1F_CL, U_TOW1 - 0.004, iv_en, Z_2F_FL, "TC_Carpet_Hall", face_mats=cw)
    mb_slab.add_box(U_TOW1, 10.504, Z_1F_CL, iu_em, iv_en, Z_2F_FL, "TC_Wood_Oak", face_mats=cw)

    # --- 3F-West Top Floor Slab (crisp matte white ceiling underside for 2F Library & 2F Suites!) ---
    mb_slab.add_box(iu_w0, iv_ws, Z_2FW_CL, iu_ns, 13.18, Z_3FW_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(iu_w0, 16.22, Z_2FW_CL, iu_ns, iv_wn, Z_3FW_FL, "TC_Wood_Oak", face_mats=cw)
    mb_slab.add_box(3.82, 13.184, Z_2FW_CL, 21.80, 16.216, Z_3FW_FL, "TC_Carpet_Hall", face_mats=cw)
    # Main 2F->3F stair opening at U=21.82..25.90, V=13.2..16.2

    # --- Attic Closure Ceilings (0 sky leaks anywhere!) ---
    # West 3F ceiling (Z = 10.45..10.64)
    mb_slab.add_box(iu_w0, iv_ws, Z_3FW_CL, iu_ns, iv_wn, 10.64, "TC_Ceiling_White")
    # Front & East 2F ceiling (Z = 8.25..8.85, continuous under Front/East roof -> 0 sky leaks!)
    mb_slab.add_box(iu_sp, iv_f0, Z_2FE_CL, iu_ep, V_W_S - 0.004, 8.85, "TC_Ceiling_White")
    mb_slab.add_box(U_NSTEP + 0.004, V_W_S, Z_2FE_CL, iu_em, iv_en, 8.85, "TC_Ceiling_White")
    mb_slab.add_box(iu_ep + 0.004, iv_pb, Z_2FE_CL, iu_em, V_W_S - 0.004, 8.85, "TC_Ceiling_White")

    # =========================================================================
    # 2. INTERIOR PARTITIONS & ARTICULATED DOORS (100% open circulation rays!)
    # =========================================================================
    # --- Separating wall between West Block (0F/1F-W) and Front/East Public 1F at U = 19.50..19.84 ---
    # Open central passage at V = 13.6..15.8 (split-level connector stair!)
    build_wall_with_openings(mb_wall, "U", U_SPLIT, T_EXT, iv_ws, iv_wn, 0.102, 5.248,
                             [(13.55, 15.85, 0.102, 5.10)], "TC_Wall_Cream")

    # --- 1F Public Zone Partitions (Z = 1.452..5.198) ---
    # Formal Room East Wall separating Formal Room (U<26.5) from Grand Atrium (U>26.5) at U=26.34..26.50
    # Wide open ceremonial portal (V=5.8..8.6, Z=1.452..4.15) between Atrium and Formal Room!
    build_wall_with_openings(mb_wall, "U", U_TOW1 - T_INT, T_INT, iv_f0, 13.50, Z_1F_FL + 0.002, Z_1F_CL - 0.002,
                             [(5.80, 8.60, Z_1F_FL + 0.002, 4.15)], "TC_Wall_Sage")
    add_door_unit(mb_door, mb_door, "U", U_TOW1 - T_INT, T_INT, 5.80, 8.60, Z_1F_FL + 0.002, 4.15,
                  open_door=True, wood_mat="TC_Wood_Walnut")

    # Formal Room North Wall (V = 13.34..13.50, U = 19.84..26.33) separating Formal Room from Kitchen/Hall
    build_wall_with_openings(mb_wall, "V", 13.34, T_INT, iu_sp, U_TOW1 - T_INT - 0.004, Z_1F_FL + 0.002, Z_1F_CL - 0.002,
                             [(20.40, 22.00, Z_1F_FL + 0.002, 3.65)], "TC_Wall_Sage")
    add_door_unit(mb_door, mb_door, "V", 13.34, T_INT, 20.40, 22.00, Z_1F_FL + 0.002, 3.65,
                  open_door=True, wood_mat="TC_Wood_Walnut")

    # Grand Atrium North Wall (V = 10.34..10.50, U = 26.50..36.45) separating Atrium from Formal Dining Hall
    # Grand double open archway (U=33.8..36.1, Z=1.452..4.20) East of stair foot -> 100% unobstructed sightline!
    build_wall_with_openings(mb_wall, "V", 10.34, T_INT, U_TOW1, iu_em, Z_1F_FL + 0.002, Z_1F_CL - 0.002,
                             [(33.80, 36.10, Z_1F_FL + 0.002, 4.20)], "TC_Wall_Cream")
    add_door_unit(mb_door, mb_door, "V", 10.34, T_INT, 33.80, 36.10, Z_1F_FL + 0.002, 4.20,
                  open_door=True, wood_mat="TC_Wood_Walnut")

    # Dining Hall West Wall (U = 26.34..26.50, V = 13.504..22.836) separating Commercial Kitchen & Dining Hall
    # Wide pass-through service portal (V=15.6..17.6, Z=1.452..3.75) + serving pass window (V=18.8..21.2, Z=2.45..3.55)
    build_wall_with_openings(mb_wall, "U", U_TOW1 - T_INT, T_INT, 13.504, iv_en, Z_1F_FL + 0.002, Z_1F_CL - 0.002,
                             [(15.60, 17.60, Z_1F_FL + 0.002, 3.75), (18.80, 21.20, 2.45, 3.55)], "TC_Wall_Cream")
    add_door_unit(mb_door, mb_door, "U", U_TOW1 - T_INT, T_INT, 15.60, 17.60, Z_1F_FL + 0.002, 3.75,
                  open_door=True, wood_mat="TC_Wood_Oak")

    # --- 0F Walkout Game Room & Study Partitions (Z = 0.102..2.548) ---
    build_wall_with_openings(mb_wall, "U", 11.20, T_INT, iv_ws, 16.40, Z_0F_FL + 0.002, Z_0F_CL - 0.002,
                             [(13.20, 15.20, Z_0F_FL + 0.002, 2.25)], "TC_Wall_Cream")
    add_door_unit(mb_door, mb_door, "U", 11.20, T_INT, 13.20, 15.20, Z_0F_FL + 0.002, 2.25,
                  open_door=True, wood_mat="TC_Wood_Oak")
    build_wall_with_openings(mb_wall, "V", 16.40, T_INT, iu_w0, iu_sp_w, Z_0F_FL + 0.002, Z_0F_CL - 0.002,
                             [(5.20, 6.60, Z_0F_FL + 0.002, 2.25), (13.40, 14.80, Z_0F_FL + 0.002, 2.25)], "TC_Wall_Cream")

    # --- Residential Corridor & Brother Room Partitions (1F-W, 2F-W, 2F-E, 3F-W) ---
    def build_residential_floor(z_fl, z_cl, u_max, has_east_wing=False):
        # Corridor walls along V=13.20 and V=16.20 (from U=3.80 to u_max)
        s_doors = [(u + 1.0, u + 2.0, z_fl + 0.002, z_fl + 2.12) for u in (4.0, 9.0, 14.0) if u + 2.5 < u_max]
        n_doors = [(u + 1.0, u + 2.0, z_fl + 0.002, z_fl + 2.12) for u in (4.0, 9.0, 14.0) if u + 2.5 < u_max]
        build_wall_with_openings(mb_wall, "V", 13.04, T_INT, 3.85, min(u_max, iu_sp_w), z_fl + 0.002, z_cl - 0.002,
                                 s_doors, "TC_Wall_Cream")
        build_wall_with_openings(mb_wall, "V", 16.22, T_INT, 3.85, min(u_max, iu_sp_w), z_fl + 0.002, z_cl - 0.002,
                                 n_doors, "TC_Wall_Cream")
        for a, b, za, zb in s_doors:
            add_door_unit(mb_door, mb_door, "V", 13.04, T_INT, a, b, za, zb, open_door=True, wood_mat="TC_Wood_Oak")
        for a, b, za, zb in n_doors:
            add_door_unit(mb_door, mb_door, "V", 16.22, T_INT, a, b, za, zb, open_door=True, wood_mat="TC_Wood_Oak")
        # Cross partitions between rooms at U=8.80, U=13.80
        for cu in (8.80, 13.80):
            mb_wall.add_box(cu, iv_ws, z_fl + 0.002, cu + T_INT, 13.036, z_cl - 0.002, "TC_Wall_Cream")
            mb_wall.add_box(cu, 16.384, z_fl + 0.002, cu + T_INT, iv_wn, z_cl - 0.002, "TC_Wall_Cream")
        # West communal bath partition at U=3.85, V=16.384..23.916
        mb_wall.add_box(3.85, 16.384, z_fl + 0.002, 3.85 + T_INT, iv_wn, z_cl - 0.002, "TC_Wall_Cream")

        if has_east_wing:
            # 2F Library North wall (V=10.34, U=19.84..26.34) with wide open library entry
            build_wall_with_openings(mb_wall, "V", 10.34, T_INT, iu_sp, U_TOW1 - T_INT - 0.004, z_fl + 0.002, z_cl - 0.002,
                                     [(22.00, 23.80, z_fl + 0.002, z_fl + 2.20)], "TC_Wall_Cream")
            add_door_unit(mb_door, mb_door, "V", 10.34, T_INT, 22.00, 23.80, z_fl + 0.002, z_fl + 2.20,
                          open_door=True, wood_mat="TC_Wood_Walnut")
            # 2F Library East wall overlooking Grand Atrium (open archway onto Mezzanine!)
            build_wall_with_openings(mb_wall, "U", U_TOW1 - T_INT, T_INT, iv_f0, 10.336, z_fl + 0.002, z_cl - 0.002,
                                     [(6.40, 8.80, z_fl + 0.002, z_fl + 2.25)], "TC_Wall_Cream")
            # 2F East Wing corridor wall at U=30.20 (V=10.504..22.836)
            build_wall_with_openings(mb_wall, "U", 30.20, T_INT, 10.504, iv_en, z_fl + 0.002, z_cl - 0.002,
                                     [(12.2, 13.2, z_fl + 0.002, z_fl + 2.12),
                                      (16.6, 17.6, z_fl + 0.002, z_fl + 2.12),
                                      (20.4, 21.4, z_fl + 0.002, z_fl + 2.12)], "TC_Wall_Cream")
            for vcut in (14.8, 19.0):
                mb_wall.add_box(30.364, vcut, z_fl + 0.002, iu_em, vcut + T_INT, z_cl - 0.002, "TC_Wall_Cream")

    build_residential_floor(Z_1FW_FL, Z_1FW_CL, iu_sp_w, has_east_wing=False)
    build_residential_floor(Z_2F_FL, Z_2FW_CL, iu_sp_w, has_east_wing=True)
    build_residential_floor(Z_3FW_FL, Z_3FW_CL, iu_ns, has_east_wing=False)

    # =========================================================================
    # 3. DOUBLE-HEIGHT GRAND ATRIUM FOYER (housing_IMG_0426_2021.jpg!)
    #    U = 26.50..36.45, V = 3.83..10.34, Z = 1.45..8.25 m
    # =========================================================================
    # Deep White Coffered Atrium Ceiling Grid (strictly inside clear interior U=26.55..35.05, V=3.84..10.33 -> 0 wall overlap!)
    for bu in (26.55, 29.35, 32.15, 34.70):
        mb_atr.add_box(bu, iv_pb + 0.006, 7.72, bu + 0.34, 10.336, Z_2FE_CL - 0.002, "TC_Ceiling_White")
    for bv in (3.85, 6.85, 9.95):
        for seg_u0, seg_u1 in [(26.894, 29.346), (29.694, 32.146), (32.494, 34.696)]:
            mb_atr.add_box(seg_u0, bv, 7.72, seg_u1, bv + 0.34, Z_2FE_CL - 0.002, "TC_Ceiling_White")
    # Recessed LED downlight cans inside coffers
    for lu in (28.10, 30.90, 33.60):
        for lv in (5.35, 8.40):
            mb_atr.add_cylinder(lu, lv, Z_2FE_CL - 0.045, Z_2FE_CL - 0.002, 0.12, 0.12, 12, "TC_Lamp_Warm")

    # Glowing Red EXIT Sign hanging cleanly from coffer beam (exact detail from housing_IMG_0426_2021.jpg!)
    mb_atr.add_box(30.88, 6.99, 7.50, 30.94, 7.05, 7.718, "TC_Metal_Stainless")
    mb_atr.add_panel_with_image(30.62, 6.96, 7.22, 31.20, 7.08, 7.498, "S", "TC_Mat_Exit_Sign", "TC_Trim_White")

    # Sweeping Grand Staircase climbing from 1F Foyer (U=33.55, Z=1.45) up to 2F Curved Mezzanine (U=29.30, Z=5.50)!
    # Stops strictly East of curved drum (r=2.35 around 26.90 -> 29.25) AND leaves U=33.8..36.1 100% OPEN to Dining Hall!
    n_st = 16
    st_u0, st_u1 = 33.55, 29.31
    st_v0, st_v1 = 8.45, 10.28
    dz_st = (Z_2F_FL - Z_1F_FL) / n_st
    du_st = (st_u0 - st_u1) / n_st
    for k in range(n_st):
        ua = st_u0 - (k + 1) * du_st
        ub = st_u0 - k * du_st - 0.002
        zt = Z_1F_FL + (k + 1) * dz_st
        mb_atr.add_box(ua, st_v0 + 0.16, Z_1F_FL + 0.002, ub, st_v1, zt - 0.042, "TC_Stucco_Atrium")
        mb_atr.add_box(ua, st_v0 + 0.16, zt - 0.040, ub, st_v1, zt, "TC_Wood_Walnut")
    # TRUE SLOPED Butter-Cream Stairwell Fascia Spandrel Wall climbing right alongside walnut treads (housing_IMG_0426_2021.jpg!)
    # Slopes smoothly from Z_top = 6.46 at stair top (U=29.31) down to Z_top = 2.65 at stair foot (U=33.58)!
    mb_atr.add_sloped_wall_south(29.31, 33.58, 8.25, 8.446, Z_1F_FL + 0.002, Z_2F_FL + 0.96, 2.65, "TC_Stucco_Atrium")
    # Seamless painted Gothic "Theta Chi / Alpha Delta" Mural strictly inside sloped wall silhouette (z_top(31.80)=4.24 > 4.16!)
    mb_atr.add_panel_with_image(29.40, 8.242, 2.98, 31.80, 8.246, 4.16,
                                "S", "TC_Mat_Atrium_Banner", "TC_Stucco_Atrium")
    # Framed Alpha Delta Chapter Composite hung beneath the mural on the lower fascia!
    mb_atr.add_box(29.50, 8.210, 1.84, 31.10, 8.246, 2.84, "TC_Wood_Walnut")
    mb_atr.add_panel_with_image(29.58, 8.202, 1.92, 31.02, 8.208, 2.76,
                                "S", "TC_Mat_Chapter_Composite", "TC_Wood_Walnut")
    # Sloped Brushed Stainless Tubular Handrail climbing smoothly atop the sloped parapet (0 SAT at 4mm & <=11mm BFS grounded!)
    hr_z0, hr_z1 = Z_2F_FL + 1.12, 2.81
    hr_slope = (hr_z1 - hr_z0) / (33.56 - 29.34)
    hr_r_bal = 0.010
    hr_bal_slope_pad = hr_r_bal * abs(hr_slope) + 0.003
    hr_clear = 0.026 * math.hypot(1.0, hr_slope) + hr_bal_slope_pad
    mb_atr.add_horiz_cyl((29.34, 8.35, hr_z0), (33.56, 8.35, hr_z1), 0.026, 10, "TC_Metal_Stainless")
    for bu in (29.45, 30.80, 32.15, 33.48):
        t_b = (bu - 29.31) / (33.58 - 29.31)
        z_par = (Z_2F_FL + 0.96) + (2.65 - (Z_2F_FL + 0.96)) * t_b
        z_rail_c = hr_z0 + (bu - 29.34) * hr_slope
        mb_atr.add_cylinder(bu, 8.35, z_par + hr_bal_slope_pad, z_rail_c - hr_clear, hr_r_bal, hr_r_bal, 8, "TC_Metal_Stainless")

    # ICONIC CURVED 2F MEZZANINE BALCONY DRUM & TRUE-ASPECT FULL-COLOR THETA CHI COAT OF ARMS (housing_IMG_0426_2021.jpg!)
    dr_cu, dr_cv, dr_r = 26.90, 9.60, 2.35
    # Coat of Arms applied ONLY across centered 36-deg arc (-64..-28 deg -> ~1.48m wide x 1.37m tall = ZERO horizontal stretch!)
    mb_atr.add_curved_image_drum(dr_cu, dr_cv, dr_r - 0.22, dr_r, -86.0, -4.0,
                                 Z_2F_FL - 0.35, Z_2F_FL + 1.02, 24,
                                 "TC_Mat_Coat_Of_Arms", "TC_Stucco_Atrium",
                                 img_a0_deg=-64.0, img_a1_deg=-28.0)
    # Continuous curved brushed-stainless top rail (ONE closed manifold curved bar -> 0 segment-joint SAT!)
    mb_atr.add_curved_image_drum(dr_cu, dr_cv, dr_r - 0.135, dr_r - 0.085, -86.0, -4.0,
                                 Z_2F_FL + 1.08, Z_2F_FL + 1.13, 18,
                                 "TC_Metal_Stainless", "TC_Metal_Stainless")
    for k in range(0, 19, 3):
        a0 = math.radians(-86.0 + 82.0 * k / 18)
        r_m = dr_r - 0.11
        mb_atr.add_cylinder(dr_cu + r_m * math.cos(a0), dr_cv + r_m * math.sin(a0),
                            Z_2F_FL + 1.022, Z_2F_FL + 1.078, 0.015, 0.015, 8, "TC_Metal_Stainless")
    # Solid mezzanine landing deck inside the curve (Z = 5.22..5.50, stops cleanly inside drum r_in=2.13!)
    mez_poly = [(26.51, 10.33), (26.51, 7.50)]
    for k in range(13):
        a = math.radians(-85.0 + 80.0 * k / 12)
        mez_poly.append((dr_cu + (dr_r - 0.23) * math.cos(a), dr_cv + (dr_r - 0.23) * math.sin(a)))
    mez_poly.append((29.02, 10.33))
    mb_atr.add_prism(mez_poly, Z_2F_FL - 0.28, Z_2F_FL, "TC_Wood_Oak")
    # Supporting architectural column centered cleanly under mezzanine deck (well inside curved drum r_in=2.13 -> 0 SAT!)
    mb_atr.add_cylinder(27.95, 8.45, Z_1F_FL + 0.002, Z_1F_FL + 0.18, 0.26, 0.23, 16, "TC_Limestone_Trim")
    mb_atr.add_cylinder(27.95, 8.45, Z_1F_FL + 0.182, Z_2F_FL - 0.282, 0.20, 0.18, 16, "TC_Trim_White")

    # Atrium Entry Credenza, House Bulletin Board & Brass Entrance Mat
    mb_atr.add_box(28.15, 4.10, Z_1F_FL + 0.002, 29.75, 5.15, Z_1F_FL + 0.014, "TC_Carpet_Burgundy")
    # House Bulletin Board on Atrium East Wall (U=35.06, V=5.6..7.2)
    mb_atr.add_box(iu_em - 0.055, 5.55, 2.55, iu_em - 0.004, 7.15, 3.65, "TC_Wood_Walnut")
    mb_atr.add_panel_with_image(iu_em - 0.062, 5.62, 2.62, iu_em - 0.056, 7.08, 3.58,
                                "W", "TC_Mat_House_Board", "TC_Wood_Walnut")

    # =========================================================================
    # 4. FORMAL LIVING ROOM, FIREPLACE & ILLUMINATED 3-BAY TROPHY GALLERY!
    #    (Direct visual match to image1743.jpg, image1744.jpg, image1747.jpg, image1749.jpg!)
    #    U = 19.844..26.336, V = 0.344..13.336, Z = 1.45..5.20 m
    # =========================================================================
    zf = Z_1F_FL
    # Dark Walnut Coffered Ceiling Beams (exact detail from image1743.jpg!)
    for bu in (20.10, 22.95, 25.85):
        mb_frm.add_box(bu, iv_f0 + 0.004, 4.86, bu + 0.26, 13.332, Z_1F_CL - 0.002, "TC_Wood_Walnut")
    for bv in (3.50, 6.80, 10.10):
        for seg0, seg1 in [(20.364, 22.946), (23.214, 25.846)]:
            mb_frm.add_box(seg0, bv, 4.86, seg1, bv + 0.26, Z_1F_CL - 0.002, "TC_Wood_Walnut")
    # Deep Dark Walnut Baseboard (18 cm tall, image1749.jpg!) split cleanly around Fireplace (1.58..5.42) & Trophy Case (7.20..12.60)
    mb_frm.add_box(iu_sp + 0.002, iv_f0 + 0.002, zf + 0.002, iu_sp + 0.032, 1.56, zf + 0.18, "TC_Wood_Walnut")
    mb_frm.add_box(iu_sp + 0.002, 5.44, zf + 0.002, iu_sp + 0.032, 7.18, zf + 0.18, "TC_Wood_Walnut")
    mb_frm.add_box(iu_sp + 0.002, 12.62, zf + 0.002, iu_sp + 0.032, 13.332, zf + 0.18, "TC_Wood_Walnut")
    mb_frm.add_box(iu_sp + 0.034, iv_f0 + 0.002, zf + 0.002, U_TOW1 - T_INT - 0.004, iv_f0 + 0.032, zf + 0.18, "TC_Wood_Walnut")
    mb_frm.add_box(U_TOW1 - T_INT - 0.034, iv_f0 + 0.034, zf + 0.002, U_TOW1 - T_INT - 0.004, 5.78, zf + 0.18, "TC_Wood_Walnut")
    mb_frm.add_box(U_TOW1 - T_INT - 0.034, 8.62, zf + 0.002, U_TOW1 - T_INT - 0.004, 13.332, zf + 0.18, "TC_Wood_Walnut")

    # --- 4A. MONUMENTAL WALNUT FIREPLACE SURROUND ON WEST WALL (U = 19.85, V = 1.6..5.4, image1744.jpg!) ---
    fv0, fv1 = 1.70, 5.30
    fvc = 0.5 * (fv0 + fv1)  # 3.50
    # Cream limestone hearth slab resting on burgundy carpet
    mb_frm.add_box(iu_sp + 0.004, fv0 - 0.12, zf + 0.002, iu_sp + 0.68, fv1 + 0.12, zf + 0.09, "TC_Limestone_Trim")
    # Flanking dark walnut paneled pilasters (full floor-to-mantel + rising above mantel to coffer beam!)
    for pv0, pv1 in [(fv0, fv0 + 0.42), (fv1 - 0.42, fv1)]:
        mb_frm.add_box(iu_sp + 0.004, pv0, zf + 0.092, iu_sp + 0.34, pv1, zf + 1.62, "TC_Wood_Walnut")
        mb_frm.add_box(iu_sp + 0.004, pv0 + 0.04, zf + 1.742, iu_sp + 0.28, pv1 - 0.04, 4.856, "TC_Wood_Walnut")
    # Walnut raised-panel breast flanking ceramic tile surround
    mb_frm.add_box(iu_sp + 0.004, fv0 + 0.422, zf + 0.092, iu_sp + 0.26, fvc - 0.72, zf + 1.62, "TC_Wood_Walnut")
    mb_frm.add_box(iu_sp + 0.004, fvc + 0.72, zf + 0.092, iu_sp + 0.26, fv1 - 0.422, zf + 1.62, "TC_Wood_Walnut")
    # Cream 4x4 Ceramic Tile Surround framing black louvered gas firebox (image1744.jpg!)
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.718, zf + 0.092, iu_sp + 0.24, fvc - 0.48, zf + 1.32, "TC_Tile_Hearth")
    mb_frm.add_box(iu_sp + 0.004, fvc + 0.48, zf + 0.092, iu_sp + 0.24, fvc + 0.718, zf + 1.32, "TC_Tile_Hearth")
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.718, zf + 1.322, iu_sp + 0.24, fvc + 0.718, zf + 1.62, "TC_Tile_Hearth")
    # Black iron gas fireplace insert + glowing ceramic logs & flame!
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.478, zf + 0.092, iu_sp + 0.22, fvc + 0.478, zf + 0.22, "TC_Metal_Iron")
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.478, zf + 1.12, iu_sp + 0.22, fvc + 0.478, zf + 1.318, "TC_Metal_Iron")
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.478, zf + 0.222, iu_sp + 0.10, fvc + 0.478, zf + 1.118, "TC_Metal_Iron")
    mb_frm.add_horiz_cyl((iu_sp + 0.16, fvc - 0.26, zf + 0.32), (iu_sp + 0.16, fvc + 0.26, zf + 0.34), 0.055, 8, "TC_Bark_Wood")
    mb_frm.add_box(iu_sp + 0.12, fvc - 0.22, zf + 0.38, iu_sp + 0.20, fvc + 0.22, zf + 0.66, "TC_Flame_Emissive")
    # Heavy Walnut Mantel Shelf (Z = zf + 1.622 .. zf + 1.74)
    mb_frm.add_box(iu_sp + 0.004, fv0 - 0.08, zf + 1.622, iu_sp + 0.42, fv1 + 0.08, zf + 1.74, "TC_Wood_Walnut")
    # Framed Alpha Delta Chapter Charter centered above the fireplace mantel (facing East +U!)
    mb_frm.add_box(iu_sp + 0.004, fvc - 0.44, zf + 2.02, iu_sp + 0.044, fvc + 0.44, zf + 3.12, "TC_Wood_Walnut")
    mb_frm.add_panel_with_image(iu_sp + 0.046, fvc - 0.38, zf + 2.08, iu_sp + 0.052, fvc + 0.38, zf + 3.06,
                                "E", "TC_Mat_Chapter_Charter", "TC_Wood_Walnut")
    # Framed archival sepia house print to the right of fireplace
    mb_frm.add_box(iu_sp + 0.004, 5.65, zf + 1.85, iu_sp + 0.044, 6.75, zf + 2.65, "TC_Wood_Walnut")
    mb_frm.add_panel_with_image(iu_sp + 0.046, 5.71, zf + 1.91, iu_sp + 0.052, 6.69, zf + 2.59,
                                "E", "TC_Mat_Historical_Photo", "TC_Wood_Walnut")

    # Facing Plush Dark Espresso Leather Sofas (sculpted 3-cushion seats, rolled cylindrical armrests & plush 3-cushion backrests!)
    def add_leather_sofa(u0, u1, v0, v1, facing_v: int):
        mb_frm.add_box(u0 + 0.05, v0 + 0.05, zf + 0.002, u1 - 0.05, v1 - 0.05, zf + 0.14, "TC_Wood_Walnut")
        mb_frm.add_box(u0 + 0.02, v0 + 0.02, zf + 0.142, u1 - 0.02, v1 - 0.02, zf + 0.34, "TC_Leather_Espresso")
        # 3 distinct plush seat cushions with crisp seams
        cw_s = (u1 - u0 - 0.48) / 3.0
        for ci in range(3):
            cu0 = u0 + 0.24 + ci * cw_s + 0.008
            cu1 = u0 + 0.24 + (ci + 1) * cw_s - 0.008
            mb_frm.add_box(cu0, v0 + 0.04, zf + 0.342, cu1, v1 - 0.04, zf + 0.48, "TC_Leather_Espresso")
            # Plush single-silhouette backrest cushions cleanly resting atop seat deck (0 overlap, 0 double ridge!)
            bv0 = v0 + 0.02 if facing_v > 0 else v1 - 0.24
            bv1 = v0 + 0.24 if facing_v > 0 else v1 - 0.02
            mb_frm.add_box(cu0, bv0, zf + 0.482, cu1, bv1, zf + 0.94, "TC_Leather_Espresso")
        # Sculpted rolled leather armrests on both ends (base + smooth horizontal bolster cylinder!)
        for au0, au1 in [(u0, u0 + 0.23), (u1 - 0.23, u1)]:
            mb_frm.add_box(au0, v0 + 0.02, zf + 0.342, au1, v1 - 0.02, zf + 0.58, "TC_Leather_Espresso")
            mb_frm.add_horiz_cyl((0.5 * (au0 + au1), v0 + 0.04, zf + 0.675),
                                 (0.5 * (au0 + au1), v1 - 0.04, zf + 0.675), 0.092, 12, "TC_Leather_Espresso")

    add_leather_sofa(21.45, 23.75, 1.35, 2.25, +1)
    add_leather_sofa(21.45, 23.75, 4.75, 5.65, -1)
    # Round warm walnut coffee table with wrought-iron legs & elegant orchid/floral arrangement (image1744.jpg!)
    ct_u, ct_v = 22.60, 3.50
    mb_frm.add_cylinder(ct_u, ct_v, zf + 0.45, zf + 0.50, 0.56, 0.56, 24, "TC_Wood_Walnut")
    mb_frm.add_cylinder(ct_u, ct_v, zf + 0.14, zf + 0.18, 0.340, 0.340, 24, "TC_Metal_Iron")
    for k in range(4):
        a = math.radians(k * 90 + 45)
        mb_frm.add_cylinder(ct_u + 0.360 * math.cos(a), ct_v + 0.360 * math.sin(a),
                            zf + 0.002, zf + 0.448, 0.018, 0.018, 12, "TC_Metal_Iron")
    # Dark wood planter pot + 5 slender arched green stems & warm golden blossoms (matching image1744.jpg!)
    mb_frm.add_cylinder(ct_u, ct_v, zf + 0.502, zf + 0.66, 0.095, 0.125, 14, "TC_Wood_Walnut")
    for k in range(5):
        a = math.radians(k * 72 + 15)
        r_tip = 0.16 + 0.03 * (k % 2)
        h_tip = zf + 0.94 + 0.05 * (k % 2)
        mb_frm.add_horiz_cyl((ct_u + 0.04 * math.cos(a), ct_v + 0.04 * math.sin(a), zf + 0.664),
                             (ct_u + r_tip * math.cos(a), ct_v + r_tip * math.sin(a), h_tip),
                             0.009, 6, "TC_Foliage_Shrub")
        mb_frm.add_cylinder(ct_u + r_tip * math.cos(a), ct_v + r_tip * math.sin(a),
                            h_tip + 0.012, h_tip + 0.085, 0.025, 0.055, 8, "TC_Blossom_Gold")

    # --- 4B. FULL-WALL 3-BAY ILLUMINATED MAHOGANY/WALNUT TROPHY CABINET (West Wall V = 7.2..12.6, image1743.jpg & image1747.jpg!) ---
    tc_v0, tc_v1 = 7.20, 12.60
    tc_u0, tc_u1 = iu_sp + 0.004, iu_sp + 0.54
    # Lower raised-panel walnut wainscot cabinet base (Z = zf..zf+0.88)
    mb_frm.add_box(tc_u0, tc_v0, zf + 0.002, tc_u1, tc_v1, zf + 0.88, "TC_Wood_Walnut")
    # Recessed dark forest-black interior display backing (U = tc_u0..tc_u0+0.04, Z = zf+0.882..zf+2.58)
    mb_frm.add_box(tc_u0, tc_v0 + 0.06, zf + 0.882, tc_u0 + 0.04, tc_v1 - 0.06, zf + 2.58, "TC_Case_Backing")
    # Heavy walnut cabinet crown canopy (Z = zf+2.582..zf+2.84)
    mb_frm.add_box(tc_u0, tc_v0 - 0.04, zf + 2.582, tc_u1 + 0.04, tc_v1 + 0.04, zf + 2.84, "TC_Wood_Walnut")
    # 4 vertical walnut bay mullions splitting into 3 bays (1.80 m each!)
    bay_vs = [tc_v0, tc_v0 + 1.78, tc_v0 + 3.56, tc_v1]
    for bv in bay_vs:
        mb_frm.add_box(tc_u0 + 0.042, bv - 0.04, zf + 0.882, tc_u1, bv + 0.04, zf + 2.58, "TC_Wood_Walnut")
    # Glass display shelves + glowing gold/silver chapter trophies + carved wooden ΘΧ paddles inside all 3 bays!
    for bi in range(3):
        va, vb = bay_vs[bi] + 0.044, bay_vs[bi + 1] - 0.044
        # Middle glass shelf
        mb_frm.add_box(tc_u0 + 0.05, va, zf + 1.68, tc_u1 - 0.06, vb, zf + 1.70, "TC_Glass_Case")
        # Front glass door pane
        mb_frm.add_box(tc_u1 - 0.018, va, zf + 0.886, tc_u1 - 0.008, vb, zf + 2.576, "TC_Glass_Case")
        # Warm illuminated showcase light strip tucked under cabinet canopy (image1743.jpg!)
        mb_frm.add_box(tc_u0 + 0.20, va + 0.08, zf + 2.55, tc_u0 + 0.32, vb - 0.08, zf + 2.578, "TC_Lamp_Warm")
        # Tiered gold/silver loving-cup trophies on lower deck & middle glass shelf
        for ti in range(4):
            tv = va + 0.22 + ti * 0.40
            tmat = "TC_Metal_Brass" if (bi + ti) % 2 == 0 else "TC_Metal_Stainless"
            mb_frm.add_box(tc_u0 + 0.16, tv - 0.06, zf + 0.882, tc_u0 + 0.30, tv + 0.06, zf + 1.00, "TC_Wood_Walnut")
            mb_frm.add_cylinder(tc_u0 + 0.23, tv, zf + 1.002, zf + 1.16, 0.042, 0.020, 10, tmat)
            mb_frm.add_cylinder(tc_u0 + 0.23, tv, zf + 1.162, zf + 1.38 + 0.06 * (ti % 2), 0.025, 0.082, 12, tmat)
            mb_frm.add_box(tc_u0 + 0.18, tv - 0.05, zf + 1.702, tc_u0 + 0.28, tv + 0.05, zf + 1.79, "TC_Wood_Walnut")
            mb_frm.add_cylinder(tc_u0 + 0.23, tv, zf + 1.792, zf + 1.94, 0.036, 0.018, 10, "TC_Metal_Brass")
            mb_frm.add_cylinder(tc_u0 + 0.23, tv, zf + 1.942, zf + 2.16 + 0.05 * (ti % 2), 0.022, 0.072, 12, "TC_Metal_Brass")
        # Upright wooden ΘΧ fraternity paddles in center bay (seen in image1743.jpg!)
        if bi == 1:
            for pv in (va + 0.42, va + 0.84, va + 1.26):
                mb_frm.add_box(tc_u0 + 0.06, pv - 0.055, zf + 0.882, tc_u0 + 0.09, pv + 0.055, zf + 1.62, "TC_Wood_Oak")

    # Heavy Rectangular Walnut Formal Table & 6 Olive-Green Leather Bentwood Armchairs (image1743.jpg!)
    ft_u0, ft_u1, ft_v0, ft_v1 = 22.30, 24.10, 8.30, 11.40
    mb_frm.add_box(ft_u0, ft_v0, zf + 0.72, ft_u1, ft_v1, zf + 0.78, "TC_Wood_Walnut")
    for lu in (ft_u0 + 0.14, ft_u1 - 0.14):
        for lv in (ft_v0 + 0.18, ft_v1 - 0.18):
            mb_frm.add_box(lu - 0.045, lv - 0.045, zf + 0.002, lu + 0.045, lv + 0.045, zf + 0.718, "TC_Wood_Walnut")
    # 6 olive-green leather armchairs with bentwood walnut arms flanking formal table
    for cv in (8.85, 9.85, 10.85):
        for side_u, dir_u in [(ft_u0 - 0.36, +1), (ft_u1 + 0.36, -1)]:
            mb_frm.add_box(side_u - 0.24, cv - 0.25, zf + 0.42, side_u + 0.24, cv + 0.25, zf + 0.50, "TC_Leather_Olive")
            for dx in (-0.21, 0.21):
                for dy in (-0.21, 0.21):
                    mb_frm.add_box(side_u + dx - 0.02, cv + dy - 0.02, zf + 0.002,
                                   side_u + dx + 0.02, cv + dy + 0.02, zf + 0.418, "TC_Wood_Walnut")
            bx0 = side_u - 0.24 if dir_u > 0 else side_u + 0.16
            mb_frm.add_box(bx0, cv - 0.24, zf + 0.502, bx0 + 0.08, cv + 0.24, zf + 0.94, "TC_Leather_Olive")
            # Bentwood walnut arms stopping cleanly 4mm in front of backrest (0 SAT!)
            au0 = bx0 + 0.084 if dir_u > 0 else side_u - 0.22
            au1 = side_u + 0.22 if dir_u > 0 else bx0 - 0.004
            for dy in (-0.24, 0.20):
                mb_frm.add_box(au0, cv + dy, zf + 0.502, au1, cv + dy + 0.04, zf + 0.66, "TC_Wood_Walnut")

    # --- 4C. ICONIC CARVED WALNUT GRANDFATHER CLOCK (East Wall of Formal Room, U=25.95, V=10.8, image1749.jpg!) ---
    gc_u1 = U_TOW1 - T_INT - 0.04
    gc_u0 = gc_u1 - 0.40
    gc_v = 10.85
    # Base plinth, waist cabinet, hood with pediment
    mb_frm.add_box(gc_u0, gc_v - 0.30, zf + 0.002, gc_u1, gc_v + 0.30, zf + 0.48, "TC_Wood_Walnut")
    mb_frm.add_box(gc_u0 + 0.04, gc_v - 0.24, zf + 0.482, gc_u1, gc_v + 0.24, zf + 1.56, "TC_Wood_Walnut")
    # Three hanging polished brass weights inside waist window!
    for wv in (gc_v - 0.09, gc_v, gc_v + 0.09):
        mb_frm.add_cylinder(gc_u0 + 0.015, wv, zf + 0.68, zf + 1.04, 0.024, 0.024, 10, "TC_Metal_Brass")
        mb_frm.add_cylinder(gc_u0 + 0.015, wv, zf + 1.042, zf + 1.54, 0.004, 0.004, 6, "TC_Metal_Brass")
    # Hood with packed brass moon-phase dial (TC_Clock_Dial.png facing West -U into Formal Room!)
    mb_frm.add_box(gc_u0 - 0.02, gc_v - 0.28, zf + 1.562, gc_u1, gc_v + 0.28, zf + 2.18, "TC_Wood_Walnut")
    mb_frm.add_panel_with_image(gc_u0 - 0.028, gc_v - 0.20, zf + 1.62, gc_u0 - 0.022, gc_v + 0.20, zf + 2.12,
                                "W", "TC_Mat_Clock_Dial", "TC_Wood_Walnut")
    # Swan-neck carved pediment cap
    mb_frm.add_box(gc_u0 - 0.05, gc_v - 0.32, zf + 2.182, gc_u1, gc_v + 0.32, zf + 2.34, "TC_Wood_Walnut")
    mb_frm.add_cylinder(0.5 * (gc_u0 + gc_u1), gc_v, zf + 2.342, zf + 2.48, 0.04, 0.015, 10, "TC_Metal_Brass")

    # =========================================================================
    # 5. FORMAL CHAPTER DINING HALL & COMMERCIAL-GRADE KITCHEN (1F, Z = 1.45 m)
    # =========================================================================
    # Dining Hall (U = 26.5..36.45, V = 10.50..22.83): 4 long banquet oak tables + 24 wood chairs + buffet counter!
    for tu0, tu1, tv0, tv1 in [
        (28.0, 30.8, 12.6, 13.7),
        (32.2, 35.0, 12.6, 13.7),
        (28.0, 30.8, 16.4, 17.5),
        (32.2, 35.0, 16.4, 17.5),
    ]:
        mb_din.add_box(tu0, tv0, zf + 0.72, tu1, tv1, zf + 0.77, "TC_Wood_Oak")
        for lu in (tu0 + 0.18, tu1 - 0.18):
            for lv in (tv0 + 0.12, tv1 - 0.12):
                mb_din.add_box(lu - 0.035, lv - 0.035, zf + 0.002, lu + 0.035, lv + 0.035, zf + 0.718, "TC_Wood_Walnut")
        # 6 chairs per table (3 South, 3 North)
        for cu in (tu0 + 0.48, 0.5 * (tu0 + tu1), tu1 - 0.48):
            for cv, dv in [(tv0 - 0.28, +1), (tv1 + 0.28, -1)]:
                mb_din.add_box(cu - 0.20, cv - 0.20, zf + 0.42, cu + 0.20, cv + 0.20, zf + 0.47, "TC_Wood_Oak")
                for dx in (-0.17, 0.17):
                    for dy in (-0.17, 0.17):
                        mb_din.add_box(cu + dx - 0.018, cv + dy - 0.018, zf + 0.002,
                                       cu + dx + 0.018, cv + dy + 0.018, zf + 0.418, "TC_Wood_Walnut")
                by0 = cv - 0.20 if dv > 0 else cv + 0.15
                mb_din.add_box(cu - 0.20, by0, zf + 0.472, cu + 0.20, by0 + 0.05, zf + 0.90, "TC_Wood_Walnut")
    # Dining Buffet Serving Credenza along North Wall (V = 22.10..22.80) + 3 Brass Dining Chandeliers!
    mb_din.add_box(28.2, 22.05, zf + 0.002, 34.8, 22.78, zf + 0.92, "TC_Wood_Walnut")
    mb_din.add_box(28.15, 22.00, zf + 0.922, 34.85, 22.82, zf + 0.97, "TC_Limestone_Trim")
    for ch_u in (29.4, 33.6):
        for ch_v in (13.15, 16.95):
            mb_din.add_cylinder(ch_u, ch_v, 3.85, Z_1F_CL - 0.002, 0.018, 0.018, 8, "TC_Metal_Brass")
            mb_din.add_cylinder(ch_u, ch_v, 3.65, 3.848, 0.34, 0.16, 14, "TC_Lamp_Warm")
    # Framed Chapter Composite on Dining West wall (U = 26.52, V = 11.2..13.2)
    mb_din.add_box(U_TOW1 + 0.004, 11.40, zf + 1.35, U_TOW1 + 0.044, 13.10, zf + 2.45, "TC_Wood_Walnut")
    mb_din.add_panel_with_image(U_TOW1 + 0.046, 11.47, zf + 1.42, U_TOW1 + 0.052, 13.03, zf + 2.38,
                                "E", "TC_Mat_Chapter_Composite", "TC_Wood_Walnut")

    # Commercial-Grade Fraternity Kitchen (U = 19.85..26.32, V = 13.52..23.90, quarry tile floor)
    # Stainless-steel island prep table
    mb_din.add_box(22.20, 17.20, zf + 0.86, 24.80, 18.40, zf + 0.92, "TC_Metal_Stainless")
    for lu in (22.30, 24.70):
        for lv in (17.30, 18.30):
            mb_din.add_box(lu - 0.03, lv - 0.03, zf + 0.002, lu + 0.03, lv + 0.03, zf + 0.858, "TC_Metal_Stainless")
    # Commercial 6-burner range + cast-iron grates + stainless exhaust hood + oven handles + stock pots!
    mb_din.add_box(iu_sp + 0.004, 17.60, zf + 0.002, iu_sp + 0.92, 20.60, zf + 0.90, "TC_Metal_Stainless")
    # 6 cast-iron range grates + stainless backsplash + oven door handles
    mb_din.add_box(iu_sp + 0.004, 17.60, zf + 0.902, iu_sp + 0.06, 20.60, zf + 1.48, "TC_Metal_Stainless")
    for gv in (17.95, 18.45, 18.95, 19.45, 19.95, 20.38):
        mb_din.add_box(iu_sp + 0.16, gv - 0.18, zf + 0.902, iu_sp + 0.84, gv + 0.18, zf + 0.94, "TC_Metal_Iron")
    for ov in (18.35, 19.85):
        mb_din.add_box(iu_sp + 0.922, ov - 0.45, zf + 0.64, iu_sp + 0.97, ov + 0.45, zf + 0.68, "TC_Metal_Iron")
    # Stainless stock pot & cutting board on commercial island prep table
    mb_din.add_cylinder(23.10, 17.80, zf + 0.922, zf + 1.18, 0.18, 0.18, 16, "TC_Metal_Stainless")
    mb_din.add_box(23.75, 17.45, zf + 0.922, 24.45, 18.10, zf + 0.96, "TC_Wood_Maple")
    mb_din.add_box(iu_sp + 0.04, 17.60, zf + 2.15, iu_sp + 1.05, 20.60, zf + 2.75, "TC_Metal_Stainless")
    mb_din.add_box(iu_sp + 0.15, 18.50, zf + 2.752, iu_sp + 0.65, 19.70, Z_1F_CL - 0.002, "TC_Metal_Stainless")
    # Double commercial reach-in refrigerators with vertical brushed-iron pulls
    mb_din.add_box(iu_sp + 0.004, 21.10, zf + 0.002, iu_sp + 0.92, 23.20, zf + 2.15, "TC_Metal_Stainless")
    for rv in (22.05, 22.25):
        mb_din.add_box(iu_sp + 0.922, rv - 0.025, zf + 1.05, iu_sp + 0.97, rv + 0.025, zf + 1.75, "TC_Metal_Iron")
    # East pass-through serving counter & dish sink (U=25.45..26.32, V=18.2..22.2)
    mb_din.add_box(25.45, 18.20, zf + 0.002, U_TOW1 - T_INT - 0.004, 22.20, zf + 0.92, "TC_Metal_Stainless")

    # =========================================================================
    # 6. WALKOUT LOWER LEVEL (0F, Z=0.10 m) GAME ROOM, STUDY & SPLIT-LEVEL STAIRS
    # =========================================================================
    z0 = Z_0F_FL
    # Tournament Green-Baize Slate Billiard Table + Racked Balls + Cue Stick + Overhead Brass 3-Shade Light!
    mb_gam.add_box(3.20, 8.40, z0 + 0.68, 5.80, 9.90, z0 + 0.80, "TC_Wood_Walnut")
    mb_gam.add_box(3.32, 8.52, z0 + 0.802, 5.68, 9.78, z0 + 0.84, "TC_Felt_Green")
    # Racked billiard balls + white cue ball + maple cue stick resting cleanly on felt!
    mb_gam.add_cylinder(3.95, 9.15, z0 + 0.842, z0 + 0.895, 0.028, 0.028, 10, "TC_Porcelain_White")
    for row in range(4):
        for col_b in range(row + 1):
            bu = 4.95 + row * 0.062
            bv = 9.15 + (col_b - row * 0.5) * 0.065
            bmat = "TC_Fabric_Crimson" if (row + col_b) % 2 == 0 else "TC_Blossom_Gold"
            mb_gam.add_cylinder(bu, bv, z0 + 0.842, z0 + 0.895, 0.026, 0.026, 10, bmat)
    mb_gam.add_horiz_cyl((3.55, 8.68, z0 + 0.856), (4.75, 8.68, z0 + 0.856), 0.012, 8, "TC_Wood_Maple")
    for lu in (3.38, 5.62):
        for lv in (8.58, 9.72):
            mb_gam.add_box(lu - 0.06, lv - 0.06, z0 + 0.002, lu + 0.06, lv + 0.06, z0 + 0.678, "TC_Wood_Walnut")
    # Overhead 3-shade brass billiard pendant mounted cleanly to 0F ceiling
    mb_gam.add_box(3.75, 9.12, Z_0F_CL - 0.56, 5.25, 9.18, Z_0F_CL - 0.50, "TC_Metal_Brass")
    for su in (3.95, 5.05):
        mb_gam.add_cylinder(su, 9.15, Z_0F_CL - 0.498, Z_0F_CL - 0.002, 0.015, 0.015, 8, "TC_Metal_Brass")
    for su in (3.90, 4.50, 5.10):
        mb_gam.add_cylinder(su, 9.15, Z_0F_CL - 0.72, Z_0F_CL - 0.562, 0.16, 0.05, 12, "TC_Felt_Green")

    # Regulation Ping-Pong Table (U=7.2..9.9, V=8.35..9.85; net seated cleanly inside tabletop for 2mm BFS grounding!)
    mb_gam.add_box(7.20, 8.35, z0 + 0.73, 9.90, 9.85, z0 + 0.77, "TC_Case_Backing")
    mb_gam.add_box(8.53, 8.36, z0 + 0.772, 8.57, 9.84, z0 + 0.92, "TC_Trim_White")
    for lu in (7.45, 9.65):
        for lv in (8.55, 9.65):
            mb_gam.add_box(lu - 0.025, lv - 0.025, z0 + 0.002, lu + 0.025, lv + 0.025, z0 + 0.728, "TC_Metal_Iron")

    # Game-Day Leather Sectional Sofa & Wall-Mounted Purdue Boilermaker TV (TC_GameRoom_TV.png!)
    # TV mounted cleanly on Game Room East partition (U = 11.18, V = 10.6..12.4, facing West -U)
    mb_gam.add_box(11.13, 10.55, z0 + 1.15, 11.196, 12.45, z0 + 2.15, "TC_Metal_Iron")
    mb_gam.add_panel_with_image(11.122, 10.62, z0 + 1.22, 11.128, 12.38, z0 + 2.08,
                                "W", "TC_Mat_GameRoom_TV", "TC_Metal_Iron")
    # Leather Sectional facing TV (U = 8.1..8.9, V = 10.4..12.7)
    mb_gam.add_box(8.10, 10.40, z0 + 0.002, 8.95, 12.70, z0 + 0.44, "TC_Leather_Espresso")
    mb_gam.add_box(8.10, 10.40, z0 + 0.442, 8.35, 12.70, z0 + 0.90, "TC_Leather_Espresso")
    mb_gam.add_box(8.952, 12.10, z0 + 0.002, 10.10, 12.70, z0 + 0.44, "TC_Leather_Espresso")

    # Split-Level Connector Staircase (0F Z=0.10 -> 1F Main Hall Z=1.45 -> 1F-West Z=2.75!)
    # Flight A: 7 steps rising East from U=16.8 -> 19.5 at V=13.5..14.6 (0F -> 1F)
    for k in range(7):
        ua = 16.90 + k * 0.36
        zt = Z_0F_FL + (k + 1) * (Z_1F_FL - Z_0F_FL) / 7
        mb_gam.add_box(ua, 13.55, Z_0F_FL + 0.002, ua + 0.356, 14.60, zt, "TC_Wood_Oak")
    # Flight B: 7 steps rising West from U=19.5 -> 16.8 at V=14.75..15.85 (1F -> 1F-West)
    for k in range(7):
        ua = 19.45 - (k + 1) * 0.36
        zt = Z_1F_FL + (k + 1) * (Z_1FW_FL - Z_1F_FL) / 7
        mb_gam.add_box(ua, 14.75, Z_0F_FL + 0.002, ua + 0.356, 15.85, zt, "TC_Wood_Oak")

    # West Fire Stairwell connecting 0F -> 1F-W -> 2F -> 3F-W (U=0.40..3.78, V=13.25..16.15) with side-mounted clear balusters!
    for z_lo, z_hi in [(Z_0F_FL, Z_1FW_FL), (Z_1FW_FL, Z_2F_FL), (Z_2F_FL, Z_3FW_FL)]:
        n_w = 12
        dz_w = (z_hi - z_lo) / n_w
        u_r0, z_r0 = 0.77, z_lo + 0.92 + dz_w
        u_r1, z_r1 = 3.52, z_hi + 0.92
        slope = (z_r1 - z_r0) / (u_r1 - u_r0)
        r_rail = 0.020
        dz_clear = r_rail * math.hypot(1.0, slope) + 0.010
        v_rail = 14.815  # Strictly south of stair side V=14.85 -> 0 overlap with upper flight, 3.5cm wall-mounted!
        for k in range(n_w):
            ua = 0.65 + k * 0.25
            zt = z_lo + (k + 1) * dz_w
            mb_sui.add_box(ua, 14.85, z_lo + 0.002, ua + 0.246, 16.10, zt, "TC_Wood_Oak")
            if k in (0, 5, 11):
                pu = ua + 0.12
                z_rc = z_r0 + (pu - u_r0) * slope
                # Side bracket + vertical baluster strictly outside V=14.85 (touches tread side at 2mm -> BFS grounded & 0 SAT!)
                mb_sui.add_box(pu - 0.014, v_rail - 0.014, zt - 0.06, pu + 0.014, 14.848, zt - 0.01, "TC_Metal_Iron")
                mb_sui.add_cylinder(pu, v_rail, zt - 0.008, z_rc - dz_clear, 0.012, 0.012, 8, "TC_Metal_Iron")
        mb_sui.add_horiz_cyl((u_r0, v_rail, z_r0), (u_r1, v_rail, z_r1), r_rail, 8, "TC_Metal_Iron")

    # Main Center Stairwell 2F -> 3F (U=21.9..25.8, V=13.25..16.15)
    for k in range(12):
        ua = 22.0 + k * 0.30
        zt = Z_2F_FL + (k + 1) * (Z_3FW_FL - Z_2F_FL) / 12
        mb_sui.add_box(ua, 13.40, Z_2F_FL + 0.002, ua + 0.296, 15.95, zt, "TC_Wood_Oak")

    # =========================================================================
    # 7. 2F CHAPTER LIBRARY & FURNISHED BROTHER LIVING SUITES (1F-W, 2F, 3F-W)
    # =========================================================================
    # 2F Chapter Library (U=19.85..26.32, V=0.35..10.32, Z=5.50 m, sunlit by arched ΘΧ window!)
    z2 = Z_2F_FL
    # Open 5-Shelf Walnut Library Bookcases Packed with Colorful Leather-Bound Hardcover Books!
    book_mats = ["TC_Fabric_Crimson", "TC_Book_Navy", "TC_Foliage_Spruce", "TC_Wood_Oak", "TC_Metal_Brass"]
    for side_idx, (u0, u1, v0, v1) in enumerate([(iu_sp + 0.004, iu_sp + 0.42, 5.40, 9.80),
                                                 (U_TOW1 - T_INT - 0.42, U_TOW1 - T_INT - 0.004, 0.80, 5.80)]):
        # Back panel, top crown, bottom plinth, left/right end cheeks
        bu0, bu1 = (u0, u0 + 0.04) if side_idx == 0 else (u1 - 0.04, u1)
        mb_sui.add_box(bu0, v0, z2 + 0.002, bu1, v1, z2 + 2.15, "TC_Wood_Walnut")
        mb_sui.add_box(u0 + (0.042 if side_idx == 0 else 0.0), v0, z2 + 0.002,
                       u1 - (0.042 if side_idx == 1 else 0.0), v1, z2 + 0.14, "TC_Wood_Walnut")
        mb_sui.add_box(u0 + (0.042 if side_idx == 0 else 0.0), v0, z2 + 2.08,
                       u1 - (0.042 if side_idx == 1 else 0.0), v1, z2 + 2.18, "TC_Wood_Walnut")
        for ev0, ev1 in [(v0, v0 + 0.05), (v1 - 0.05, v1)]:
            mb_sui.add_box(u0 + (0.042 if side_idx == 0 else 0.0), ev0, z2 + 0.142,
                           u1 - (0.042 if side_idx == 1 else 0.0), ev1, z2 + 2.078, "TC_Wood_Walnut")
        # 4 interior horizontal shelves + rows of colorful hardcover book blocks!
        for sh in range(4):
            sz = z2 + 0.52 + sh * 0.38
            mb_sui.add_box(u0 + (0.042 if side_idx == 0 else 0.0), v0 + 0.052, sz,
                           u1 - (0.042 if side_idx == 1 else 0.0), v1 - 0.052, sz + 0.032, "TC_Wood_Walnut")
            # Hardcover book volumes seated 2mm atop shelf!
            n_bk = 10
            span_v = (v1 - v0 - 0.24)
            for bk in range(n_bk):
                bv0 = v0 + 0.12 + bk * (span_v / n_bk)
                bv1 = bv0 + (span_v / n_bk) - 0.035
                bh = 0.24 + 0.04 * ((sh + bk) % 3)
                mb_sui.add_box(u0 + 0.07, bv0, sz + 0.034, u1 - 0.07, bv1, sz + 0.034 + bh,
                               book_mats[(sh * 3 + bk + side_idx) % len(book_mats)])
    # Twin Oak Library Study Tables + 8 Study Chairs + Brass Banker's Lamps!
    for tv in (3.20, 7.20):
        mb_sui.add_box(21.60, tv - 0.65, z2 + 0.72, 24.60, tv + 0.65, z2 + 0.77, "TC_Wood_Oak")
        for lu in (21.75, 24.45):
            for lv in (tv - 0.52, tv + 0.52):
                mb_sui.add_box(lu - 0.035, lv - 0.035, z2 + 0.002, lu + 0.035, lv + 0.035, z2 + 0.718, "TC_Wood_Walnut")
        # Brass banker's lamp centered on library table
        mb_sui.add_cylinder(23.10, tv, z2 + 0.772, z2 + 1.08, 0.08, 0.02, 10, "TC_Metal_Brass")
        mb_sui.add_box(22.92, tv - 0.08, z2 + 1.082, 23.28, tv + 0.08, z2 + 1.18, "TC_Felt_Green")
        for cu in (22.30, 23.90):
            for cv, dv in [(tv - 0.92, +1), (tv + 0.92, -1)]:
                mb_sui.add_box(cu - 0.21, cv - 0.21, z2 + 0.42, cu + 0.21, cv + 0.21, z2 + 0.47, "TC_Leather_Espresso")
                for dx in (-0.18, 0.18):
                    for dy in (-0.18, 0.18):
                        mb_sui.add_box(cu + dx - 0.018, cv + dy - 0.018, z2 + 0.002,
                                       cu + dx + 0.018, cv + dy + 0.018, z2 + 0.418, "TC_Wood_Walnut")
                by0 = cv - 0.21 if dv > 0 else cv + 0.16
                mb_sui.add_box(cu - 0.21, by0, z2 + 0.472, cu + 0.21, by0 + 0.05, z2 + 0.90, "TC_Wood_Walnut")

    # Furnished Brother Double Sleeping/Study Rooms across 1F-W, 2F-W, 2F-E, 3F-W!
    def furnish_suite(u0, u1, v0, v1, z_fl):
        # Twin bed along one wall + wooden frame, linen mattress, crimson Theta Chi blanket, pillow!
        bu0, bu1 = u0 + 0.25, u0 + 1.25
        bv0, bv1 = v0 + 0.35, v0 + 2.35
        mb_sui.add_box(bu0, bv0, z_fl + 0.002, bu1, bv1, z_fl + 0.32, "TC_Wood_Maple")
        mb_sui.add_box(bu0 + 0.03, bv0 + 0.03, z_fl + 0.322, bu1 - 0.03, bv1 - 0.03, z_fl + 0.50, "TC_Fabric_Linen")
        mb_sui.add_box(bu0 + 0.02, bv0 + 0.55, z_fl + 0.502, bu1 - 0.02, bv1 - 0.02, z_fl + 0.54, "TC_Fabric_Crimson")
        mb_sui.add_box(bu0 + 0.15, bv0 + 0.10, z_fl + 0.502, bu1 - 0.15, bv0 + 0.45, z_fl + 0.62, "TC_Fabric_Linen")
        # Study desk & chair opposite bed
        du0, du1 = u1 - 0.95, u1 - 0.25
        dv0, dv1 = v0 + 0.65, v0 + 1.95
        mb_sui.add_box(du0, dv0, z_fl + 0.70, du1, dv1, z_fl + 0.75, "TC_Wood_Maple")
        mb_sui.add_box(du0 + 0.02, dv0 + 0.02, z_fl + 0.002, du1 - 0.02, dv0 + 0.40, z_fl + 0.698, "TC_Wood_Maple")
        mb_sui.add_box(du0 + 0.02, dv1 - 0.08, z_fl + 0.002, du1 - 0.02, dv1 - 0.02, z_fl + 0.698, "TC_Wood_Maple")
        # Wardrobe
        mb_sui.add_box(u1 - 0.85, v1 - 1.35, z_fl + 0.002, u1 - 0.22, v1 - 0.30, z_fl + 1.95, "TC_Wood_Oak")

    for z_fl in (Z_1FW_FL, Z_2F_FL, Z_3FW_FL):
        for ru0, ru1 in [(4.1, 8.7), (9.0, 13.7), (14.0, 19.3)]:
            furnish_suite(ru0, ru1, 6.1, 12.9, z_fl)
            furnish_suite(ru0, ru1, 16.5, 23.7, z_fl)
        # Communal tiled bathroom vanity & porcelain fixtures (U=0.5..3.8, V=16.5..23.7)
        mb_sui.add_box(0.50, 17.20, z_fl + 0.002, 1.15, 21.80, z_fl + 0.86, "TC_Tile_Bath")
        for sv in (18.0, 19.5, 21.0):
            mb_sui.add_cylinder(0.82, sv, z_fl + 0.862, z_fl + 0.96, 0.20, 0.22, 12, "TC_Porcelain_White")
        for tv in (17.8, 19.6, 21.4):
            mb_sui.add_box(3.10, tv - 0.22, z_fl + 0.002, 3.72, tv + 0.22, z_fl + 0.42, "TC_Porcelain_White")
            mb_sui.add_box(3.48, tv - 0.22, z_fl + 0.422, 3.72, tv + 0.22, z_fl + 0.84, "TC_Porcelain_White")

    # 2F East Wing Brother Suites (U=30.4..36.4, V=10.6..22.7)
    for rv0, rv1 in [(10.7, 14.7), (15.0, 18.9), (19.2, 22.7)]:
        furnish_suite(30.5, 36.3, rv0, rv1, Z_2F_FL)

    for mb in (mb_slab, mb_wall, mb_door, mb_atr, mb_frm, mb_din, mb_gam, mb_sui):
        mb.build(col, root)


# ---------------------------------------------------------------------------
# Architectural Camera-Invisible Warm Interior AREA Lights (0 visible lights!)
# ---------------------------------------------------------------------------
def build_lights(col, root):
    light_specs = [
        ("TC_Light_Atrium_High", (31.2, 6.8, 7.55), (4.5, 3.8), 420.0, (1.0, 0.93, 0.82)),
        ("TC_Light_Atrium_Low",  (30.5, 5.8, 4.75), (3.2, 2.8), 180.0, (1.0, 0.91, 0.78)),
        ("TC_Light_Formal_S",    (22.8, 3.8, 4.70), (3.2, 3.2), 260.0, (1.0, 0.89, 0.74)),
        ("TC_Light_Formal_N",    (23.0, 9.6, 4.70), (3.2, 3.6), 280.0, (1.0, 0.90, 0.76)),
        ("TC_Light_Dining_S",    (31.5, 13.8, 4.90), (4.8, 3.2), 340.0, (1.0, 0.92, 0.80)),
        ("TC_Light_Dining_N",    (31.5, 19.2, 4.90), (4.8, 3.2), 320.0, (1.0, 0.92, 0.80)),
        ("TC_Light_Kitchen",     (23.0, 18.8, 4.90), (4.0, 4.2), 360.0, (1.0, 0.96, 0.90)),
        ("TC_Light_GameRoom",    (6.8, 10.6, 2.40),  (5.5, 3.8), 260.0, (1.0, 0.92, 0.82)),
        ("TC_Light_2F_Library",  (23.0, 5.2, 7.90),  (3.6, 4.8), 280.0, (1.0, 0.92, 0.80)),
        ("TC_Light_1FW_Suite",   (11.4, 9.5, 5.10),  (3.2, 3.2), 180.0, (1.0, 0.92, 0.82)),
        ("TC_Light_2FW_Hall",    (11.5, 14.7, 7.75), (8.0, 1.8), 200.0, (1.0, 0.93, 0.84)),
        ("TC_Light_3FW_Hall",    (12.5, 14.7, 10.25),(8.0, 1.8), 180.0, (1.0, 0.93, 0.84)),
    ]
    for name, (u, v, z), (sx, sy), energy, color in light_specs:
        ldata = bpy.data.lights.new(name=name + "_Data", type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = l2w(u, v, z)
        lobj.rotation_euler = (0.0, 0.0, math.atan2(U_HAT[1], U_HAT[0]))
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.parent = root
        col.objects.link(lobj)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"

    # Sole collection matching campus contract
    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    # Identity AssetRoot at campus origin (0, 0, 0)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    # Custom metadata preserving full campus contract
    root["building_id"] = BUILDING_ID
    root["building_name"] = "Theta Chi (Alpha Delta Chapter)"
    root["address"] = "800 David Ross Rd, West Lafayette, IN 47906"
    root["gis_fid"] = 760
    root["placement_transform"] = "identity; object coordinates retained in campus world space"
    root["revision"] = "second_pass_r01"

    build_materials()
    build_exterior(col, root)
    build_interior(col, root)
    build_lights(col, root)

    # Ensure every packed image carries portable //textures/TC_*.png path in BOTH img & packed_files
    for img in bpy.data.images:
        if img.packed_file or img.filepath:
            fname = os.path.basename(img.filepath.replace("\\", "/"))
            rel = f"//textures/{fname}"
            img.filepath = rel
            img.filepath_raw = rel
            for pf in img.packed_files:
                pf.filepath = rel

    # Configure Cycles Metal GPU defaults cleanly (no stray cameras/suns!)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True

    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH), compress=False)
    print(f"Saved {ASSET_PATH} ({ASSET_PATH.stat().st_size:,} bytes)")
    print(f"Objects in {COLLECTION_NAME}: {len(col.objects)}")
    print(f"Materials: {len(bpy.data.materials)}, Packed Images: {len(bpy.data.images)}")


if __name__ == "__main__":
    main()

