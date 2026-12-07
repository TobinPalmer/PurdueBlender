"""Build Winthrop E. Stone Hall (STON) — Second-Pass 10/10 Exterior + Full Walkable Interior.

Building ID:  massing_stone_hall_ston_d3f479a
Asset path:   modular/buildings/massing_stone_hall_ston_d3f479a.blend
Collection:   Asset_massing_stone_hall_ston_d3f479a
Scene:        Building_massing_stone_hall_ston_d3f479a

Run from repository root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_massing_stone_hall_ston_d3f479a_second_pass.py < /dev/null

Preserves exact campus world coordinates matching Purdue GIS FID 240 (12-vertex ring),
exact exported collection name, portable procedural PBR materials (zero external assets),
exact window bay counts verified against Purdue eArchives 1371-1376 and IndianaMap orthophotos,
and complete walkable 4-level interior (Floors 1-3 + Attic + split-grade stairwells) aligned
strictly to exterior punched openings and pier lines.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import date
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Identity & Coordinate Frame (exact Purdue GIS FID 240 match)
# ---------------------------------------------------------------------------
BUILDING_ID = "massing_stone_hall_ston_d3f479a"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
SCENE_NAME = f"Building_{BUILDING_ID}"

REPO = Path(__file__).resolve().parents[2]
ASSET_PATH = REPO / "modular" / "buildings" / f"{BUILDING_ID}.blend"
SOURCE_GIS = REPO / "audit" / BUILDING_ID / "sources" / "purdue_building_gis_fid240_ston_4326.json"

ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137
MX = 111412.84 * math.cos(math.radians(ORIGIN_LAT))
MY = 111040.0

# Exact local orthogonal basis derived from GIS v10 (SW) -> v9 (SE)
# Verified: v10 = (-170.251278, -332.801721), South length = 55.835m, East = 55.294m
O_XY = (-170.251278, -332.801721)
U_HAT = (0.99976374, 0.02173619)   # East-by-North (+1.246 deg)
V_HAT = (-0.02173619, 0.99976374)  # North-by-West (+91.246 deg)

# Structural dimensions (m) matching exact GIS 12-vertex ring
U_MAX = 55.835      # South facade full width (v10 -> v9)
V_SOUTH_N = 18.685  # South wing depth (v10 -> v11)
U_EAST_W = 38.015   # East wing west wall (v7)
V_EAST_N = 55.294   # East wing full length (v9 -> v8)
U_ANNEX_W = 25.220  # West annex west wall (v4 -> v5)
V_ANNEX_S = 26.845  # West annex south wall (v4)
V_ANNEX_N = 58.140  # West annex north wall (v5 -> v6)
U_CROOK_W = 22.850  # Inner crook west wall (v0 -> v1)
V_CROOK_JOG = 24.592
U_CROOK_JOG = 23.448

WALL_T = 0.42       # Exterior masonry wall thickness

# Vertical elevations (m) grounded directly in Purdue GIS F01-F04 + Extrution=45ft
Z_GRADE = 0.000
Z_F1 = 1.152        # F01 = 3.78 ft
Z_F2 = 4.810        # F02 = 15.78 ft (12.0 ft floor-to-floor)
Z_F3 = 8.467        # F03 = 27.78 ft (12.0 ft floor-to-floor)
Z_F4 = 11.515       # F04 = 37.78 ft (10.0 ft floor-to-floor, attic/eave datum)
Z_RIDGE = 13.716    # Extrution = 45.0 ft (top of terracotta mansard ridge)
Z_DECK = 13.300     # Recessed flat gray central roof deck
Z_ANNEX_ROOF = 11.450  # Flat gray roof of West Annex
Z_CROOK_ROOF = 8.450   # Dark charcoal flat roof of inner L-crook (2-story)

SLAB_T = 0.25
CEIL_F1 = 4.25
CEIL_F2 = 7.90
CEIL_F3 = 11.05

# Exact verified exterior bay centers
SOUTH_WEST_BAYS = [3.40 + i * 3.10 for i in range(9)]       # 9 bays: 3.40 .. 28.20
SOUTH_PORTAL_BAYS = [33.40, 36.20, 39.00]                    # 3-bay limestone portal
SOUTH_EAST_BAYS = [44.20, 47.30, 50.40]                      # 3 bays east of portal
SOUTH_STD_BAYS = SOUTH_WEST_BAYS + SOUTH_EAST_BAYS

EAST_ALL_BAYS = [4.05 + i * 3.05 for i in range(16)]         # 16 bays total
EAST_STAIR_BAY = EAST_ALL_BAYS[2]                            # Bay 3 (10.15m) = East Stairwell
EAST_STD_BAYS = [b for i, b in enumerate(EAST_ALL_BAYS) if i != 2]

NORTH_EAST_BAYS = [40.70, 43.75, 46.80, 49.85, 52.90]        # 5 bays on East wing N wall
NORTH_STAIR_BAY = 46.80                                      # Aligned with East wing corridor
NORTH_STD_BAYS = [b for b in NORTH_EAST_BAYS if b != NORTH_STAIR_BAY]

WEST_SOUTH_BAYS = [3.50, 6.60, 9.70, 12.80, 15.90]           # 5 bays on South wing W wall
WEST_STAIR_BAY = 9.70                                        # Aligned with South wing corridor
WEST_STD_BAYS = [b for b in WEST_SOUTH_BAYS if b != WEST_STAIR_BAY]

INNER_SOUTH_N_BAYS = [3.40, 6.50, 9.60, 12.70, 15.80, 18.90] # 6 bays on South wing N wall
ANNEX_WEST_BAYS = [29.40, 32.90, 36.40, 39.90, 43.40, 46.90, 50.40, 53.90]  # 8 bays
ANNEX_NORTH_BAYS = [28.40, 31.60, 34.80]                     # 3 bays

# Standard opening sizes
WIN_W = 1.72
WIN_F1_Z = (1.85, 4.05)
WIN_F2_Z = (5.50, 7.70)
WIN_F3_Z = (9.28, 10.72)
WIN_B_Z = (0.20, 0.88)


def uvz(u: float, v: float, z: float) -> Vector:
    """Transform building-local (u, v, z) meters to campus world (X, Y, Z)."""
    x = O_XY[0] + u * U_HAT[0] + v * V_HAT[0]
    y = O_XY[1] + u * U_HAT[1] + v * V_HAT[1]
    return Vector((x, y, z))


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% Portable, Blender 5.3)
# ---------------------------------------------------------------------------
def _bsdf(mat):
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return nt, bsdf


def _set_input(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val


def make_materials() -> dict[str, bpy.types.Material]:
    mats = {}

    def new_mat(name, base_rgb, rough=0.7, metal=0.0):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*base_rgb, 1.0)
        nt, p = _bsdf(m)
        _set_input(p, "Base Color", (*base_rgb, 1.0))
        _set_input(p, "Roughness", rough)
        _set_input(p, "Metallic", metal)
        return m, nt, p

    # 1. Main Purdue Red-Brown Running-Bond Brick (rich warm red-brown matching aerial_closeup.png)
    m, nt, p = new_mat("STON_Brick_Main", (0.29, 0.095, 0.062), rough=0.84)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.215
    bt.inputs["Row Height"].default_value = 0.072
    bt.inputs["Mortar Size"].default_value = 0.009
    bt.inputs["Mortar Smooth"].default_value = 0.15
    bt.inputs["Color1"].default_value = (0.33, 0.108, 0.068, 1.0)
    bt.inputs["Color2"].default_value = (0.21, 0.068, 0.044, 1.0)
    bt.inputs["Mortar"].default_value = (0.44, 0.41, 0.36, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.4
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    mats["brick"] = m

    # 2. Soldier/Stacked Brick Spandrel Panel (darker textured brick between F1 & F2)
    m, nt, p = new_mat("STON_Brick_Spandrel", (0.22, 0.075, 0.050), rough=0.86)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.075
    bt.inputs["Row Height"].default_value = 0.22
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.25, 0.085, 0.056, 1.0)
    bt.inputs["Color2"].default_value = (0.17, 0.056, 0.038, 1.0)
    bt.inputs["Mortar"].default_value = (0.36, 0.33, 0.29, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    mats["brick_spandrel"] = m

    # 3. Indiana Limestone (warm cream-buff stone with subtle natural sedimentary grain)
    m, nt, p = new_mat("STON_Limestone", (0.76, 0.72, 0.63), rough=0.72)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.5
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.69, 0.65, 0.56, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.81, 0.77, 0.68, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    mats["limestone"] = m

    # 4. Rich Warm Terracotta-Brown Clay Roof Tile (matching aerial_closeup.png)
    m, nt, p = new_mat("STON_Roof_ClayTile", (0.32, 0.135, 0.088), rough=0.64)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.28
    bt.inputs["Row Height"].default_value = 0.22
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Color1"].default_value = (0.36, 0.155, 0.100, 1.0)
    bt.inputs["Color2"].default_value = (0.26, 0.108, 0.070, 1.0)
    bt.inputs["Mortar"].default_value = (0.16, 0.070, 0.048, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    mats["roof_tile"] = m

    # 5. Flat Gray Membrane Roof (main deck & West Annex)
    m, nt, p = new_mat("STON_Roof_Membrane", (0.34, 0.33, 0.31), rough=0.86)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.65
    n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.26, 0.255, 0.24, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.41, 0.40, 0.38, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    mats["roof_gray"] = m

    # 6. Dark Charcoal EPDM Roof (inner L-crook, matching aerial_closeup.png)
    m, nt, p = new_mat("STON_Roof_Charcoal", (0.13, 0.15, 0.18), rough=0.82)
    mats["roof_dark"] = m

    # 7. Satin Anodized Aluminum (window frames, mullions, doors, louvers, handrails)
    m, nt, p = new_mat("STON_Aluminum", (0.72, 0.74, 0.76), rough=0.28, metal=0.86)
    mats["aluminum"] = m

    # 8. Architectural Transparent Glass (allows daylight into interior + crisp sky reflections)
    m, nt, p = new_mat("STON_Glass", (0.86, 0.92, 0.94), rough=0.04, metal=0.0)
    _set_input(p, "IOR", 1.50)
    _set_input(p, "Transmission Weight", 0.85)
    _set_input(p, "Specular IOR Level", 0.75)
    _set_input(p, "Alpha", 0.36)
    mats["glass"] = m

    # 9. Patinated Bronze / Dark Brass (portal chevron, crest, sconces, plaque)
    m, nt, p = new_mat("STON_Bronze", (0.26, 0.21, 0.14), rough=0.36, metal=0.82)
    mats["bronze"] = m

    # 10. Galvanized Sheet Metal / HVAC Units & Flashing
    m, nt, p = new_mat("STON_GalvSteel", (0.58, 0.60, 0.62), rough=0.42, metal=0.76)
    mats["hvac"] = m

    # 11. Concrete / Steps / Loading Dock / Curbs
    m, nt, p = new_mat("STON_Concrete", (0.64, 0.62, 0.58), rough=0.80)
    mats["concrete"] = m

    # 12. Dark Interior Recess / Blinds / Shadow Backing
    m, nt, p = new_mat("STON_Blinds", (0.78, 0.76, 0.72), rough=0.58)
    mats["blinds"] = m
    m, nt, p = new_mat("STON_DarkMetal", (0.10, 0.105, 0.115), rough=0.45, metal=0.70)
    mats["dark_metal"] = m

    # 13. Safety Yellow Bollards (loading dock)
    m, nt, p = new_mat("STON_SafetyYellow", (0.82, 0.62, 0.05), rough=0.38)
    mats["yellow"] = m

    # --- INTERIOR PBR MATERIALS ---
    # 14. Polished Speckled Terrazzo (Main Lobby, Corridors, Stairwells)
    m, nt, p = new_mat("STON_Int_Terrazzo", (0.78, 0.75, 0.69), rough=0.22)
    _set_input(p, "Coat Weight", 0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 38.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.55, 0.51, 0.45, 1.0)
    ramp.color_ramp.elements[1].position = 0.38
    ramp.color_ramp.elements[1].color = (0.82, 0.79, 0.73, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    mats["terrazzo"] = m

    # 15. Institutional VCT Tile (Classrooms, Labs, Kitchen)
    m, nt, p = new_mat("STON_Int_VCT", (0.72, 0.71, 0.68), rough=0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.45
    bt.inputs["Row Height"].default_value = 0.45
    bt.inputs["Mortar Size"].default_value = 0.005
    bt.inputs["Color1"].default_value = (0.75, 0.74, 0.70, 1.0)
    bt.inputs["Color2"].default_value = (0.69, 0.68, 0.65, 1.0)
    bt.inputs["Mortar"].default_value = (0.55, 0.54, 0.51, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    mats["vct"] = m

    # 16. Academic Woven Carpet (Offices, Dean's Suite, Lounge Rugs, Seminar)
    m, nt, p = new_mat("STON_Int_Carpet", (0.18, 0.21, 0.26), rough=0.92)
    mats["carpet"] = m

    # 17. Warm Off-White Painted Plaster Walls
    m, nt, p = new_mat("STON_Int_Plaster", (0.86, 0.84, 0.79), rough=0.78)
    mats["plaster"] = m

    # 18. Purdue Warm Gold-Taupe Accent Wall
    m, nt, p = new_mat("STON_Int_Accent", (0.58, 0.48, 0.34), rough=0.72)
    mats["accent"] = m

    # 19. 2x4 Acoustic Ceiling Tile Grid (matching ARCH-1375!)
    m, nt, p = new_mat("STON_Int_Ceiling", (0.89, 0.89, 0.87), rough=0.85)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 1.22
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.015
    bt.inputs["Color1"].default_value = (0.91, 0.90, 0.88, 1.0)
    bt.inputs["Color2"].default_value = (0.88, 0.88, 0.86, 1.0)
    bt.inputs["Mortar"].default_value = (0.66, 0.66, 0.65, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    mats["ceiling"] = m

    # 20. Mid-Century Blonde Birch Wood (Doors, Bookshelves, Study Tables, ARCH-1375!)
    m, nt, p = new_mat("STON_Int_Birch", (0.62, 0.46, 0.27), rough=0.38)
    mats["birch"] = m

    # 21. Dark Walnut Wood (Dean's Suite, Conference Table, Trim)
    m, nt, p = new_mat("STON_Int_Walnut", (0.24, 0.14, 0.08), rough=0.32)
    mats["walnut"] = m

    # 22. Lab Black Epoxy Countertops
    m, nt, p = new_mat("STON_Int_Epoxy", (0.06, 0.065, 0.075), rough=0.26)
    mats["epoxy"] = m

    # 23. Brushed Stainless Steel (Metabolic Kitchen, Elevator Doors, Railings)
    m, nt, p = new_mat("STON_Int_Stainless", (0.76, 0.78, 0.80), rough=0.24, metal=0.92)
    mats["stainless"] = m

    # 24. Glossy Dry-Erase Whiteboard & Projection Screen
    m, nt, p = new_mat("STON_Int_Whiteboard", (0.95, 0.96, 0.97), rough=0.12)
    mats["whiteboard"] = m

    # 25. Warm-Neutral Recessed LED Light Troffer (strong native interior illumination!)
    m, nt, p = new_mat("STON_Int_Light", (1.0, 0.98, 0.92), rough=0.20)
    _set_input(p, "Emission Color", (1.0, 0.97, 0.90, 1.0))
    _set_input(p, "Emission Strength", 22.0)
    mats["light"] = m

    # 25a. Crisp Readable Packed-PNG Lobby Directory Board (100% portable, 0 external files!)
    def _make_directory_image():
        W, H = 512, 256
        img = bpy.data.images.new("STON_LobbyDirectory_PNG", width=W, height=H, alpha=False)
        px = [0.055, 0.058, 0.065, 1.0] * (W * H)
        FONT5X7 = {
            "A": ["01110","10001","10001","11111","10001","10001","10001"],
            "B": ["11110","10001","10001","11110","10001","10001","11110"],
            "C": ["01111","10000","10000","10000","10000","10000","01111"],
            "D": ["11110","10001","10001","10001","10001","10001","11110"],
            "E": ["11111","10000","10000","11110","10000","10000","11111"],
            "F": ["11111","10000","10000","11110","10000","10000","10000"],
            "G": ["01111","10000","10000","10111","10001","10001","01110"],
            "H": ["10001","10001","10001","11111","10001","10001","10001"],
            "I": ["01110","00100","00100","00100","00100","00100","01110"],
            "K": ["10001","10010","10100","11000","10100","10010","10001"],
            "L": ["10000","10000","10000","10000","10000","10000","11111"],
            "M": ["10001","11011","10101","10101","10001","10001","10001"],
            "N": ["10001","11001","10101","10011","10001","10001","10001"],
            "O": ["01110","10001","10001","10001","10001","10001","01110"],
            "P": ["11110","10001","10001","11110","10000","10000","10000"],
            "R": ["11110","10001","10001","11110","10100","10010","10001"],
            "S": ["01111","10000","10000","01110","00001","00001","11110"],
            "T": ["11111","00100","00100","00100","00100","00100","00100"],
            "U": ["10001","10001","10001","10001","10001","10001","01110"],
            "V": ["10001","10001","10001","10001","10001","01010","00100"],
            "W": ["10001","10001","10001","10101","10101","11011","10001"],
            "X": ["10001","10001","01010","00100","01010","10001","10001"],
            "Y": ["10001","10001","01010","00100","00100","00100","00100"],
            "0": ["01110","10011","10101","10101","11001","10001","01110"],
            "1": ["00100","01100","00100","00100","00100","00100","01110"],
            "2": ["01110","10001","00001","00110","01000","10000","11111"],
            "3": ["11110","00001","00001","01110","00001","00001","11110"],
            "4": ["00010","00110","01010","10010","11111","00010","00010"],
            "5": ["11111","10000","11110","00001","00001","10001","01110"],
            "6": ["01110","10000","11110","10001","10001","10001","01110"],
            "7": ["11111","00001","00010","00100","01000","01000","01000"],
            ".": ["00000","00000","00000","00000","00000","01100","01100"],
            "-": ["00000","00000","00000","11111","00000","00000","00000"],
            " ": ["00000"]*7,
        }
        def fill_rect(x0, y0, x1, y1, rgb):
            for yy in range(max(0, y0), min(H, y1)):
                row_off = yy * W * 4
                for xx in range(max(0, x0), min(W, x1)):
                    i4 = row_off + xx * 4
                    px[i4], px[i4 + 1], px[i4 + 2] = rgb
        def draw_text(txt, x0, y_top, scale, rgb):
            cx = x0
            for ch in txt.upper():
                g = FONT5X7.get(ch, FONT5X7[" "])
                for r_i, row in enumerate(g):
                    for c_i, bit in enumerate(row):
                        if bit == "1":
                            y_bl = H - 1 - (y_top + (r_i + 1) * scale)
                            fill_rect(cx + c_i * scale, y_bl, cx + (c_i + 1) * scale, y_bl + scale, rgb)
                cx += 6 * scale
        gold = (0.82, 0.68, 0.36)
        cream = (0.90, 0.88, 0.82)
        # Gold header divider line
        fill_rect(26, H - 62, W - 26, H - 57, gold)
        draw_text("WINTHROP E. STONE HALL", 48, 22, 3, gold)
        draw_text("1F  LOBBY  STON 122  DEAN  PCRC", 34, 80, 2, cream)
        draw_text("    METABOLIC KITCHEN  136-140", 34, 102, 2, (0.72, 0.70, 0.65))
        draw_text("2F  CLASSROOMS 215 217  NUTRITION", 34, 136, 2, cream)
        draw_text("    SENSORY LABS  MEDIUMS GALLERY", 34, 158, 2, (0.72, 0.70, 0.65))
        draw_text("3F  ANTHROPOLOGY 301  OFFICES", 34, 192, 2, cream)
        draw_text("    FIELD SIGHTS EXHIBIT GALLERY", 34, 214, 2, (0.72, 0.70, 0.65))
        img.pixels = px
        img.pack()
        return img

    m, nt, p = new_mat("STON_Int_LobbyDirectory", (0.06, 0.06, 0.07), rough=0.30)
    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.image = _make_directory_image()
    nt.links.new(tex_node.outputs["Color"], p.inputs["Base Color"])
    mats["lobby_dir"] = m

    # 25b. Indoor Potted Greenery Foliage & Soil + Exit Sign Green + Fire Pull Red
    m, nt, p = new_mat("STON_Int_Foliage", (0.11, 0.27, 0.09), rough=0.64)
    mats["foliage"] = m
    m, nt, p = new_mat("STON_Int_Soil", (0.14, 0.10, 0.07), rough=0.92)
    mats["soil"] = m
    m, nt, p = new_mat("STON_Int_ExitSign", (0.10, 0.85, 0.30), rough=0.20)
    _set_input(p, "Emission Color", (0.15, 0.95, 0.35, 1.0))
    _set_input(p, "Emission Strength", 6.0)
    mats["exit_sign"] = m
    m, nt, p = new_mat("STON_Int_FireRed", (0.68, 0.06, 0.05), rough=0.35)
    mats["fire_red"] = m

    # 25c. Varied Book Spine & Exhibit Gallery Artwork Materials (eliminates repeated single stripe shader!)
    for bk_name, bk_rgb in [
        ("book_navy", (0.11, 0.17, 0.30)),
        ("book_green", (0.12, 0.26, 0.16)),
        ("book_ochre", (0.58, 0.39, 0.12)),
        ("book_cream", (0.76, 0.72, 0.62)),
    ]:
        m, _, _ = new_mat("STON_Int_" + bk_name, bk_rgb, rough=0.72)
        mats[bk_name] = m

    # Distinct Anthropology Field Sights gallery artworks (4 varied palettes/patterns!)
    for idx_a, (c_a, c_b, c_c, scale_a, pat) in enumerate([
        ((0.12, 0.24, 0.36), (0.78, 0.56, 0.22), (0.58, 0.20, 0.12), 2.8, "VORONOI"),
        ((0.16, 0.30, 0.22), (0.68, 0.62, 0.44), (0.32, 0.18, 0.12), 4.2, "NOISE"),
        ((0.36, 0.16, 0.14), (0.82, 0.66, 0.46), (0.18, 0.22, 0.30), 3.0, "WAVE"),
        ((0.20, 0.20, 0.22), (0.62, 0.60, 0.56), (0.86, 0.84, 0.78), 5.0, "NOISE"),  # B&W field photo!
    ]):
        m, nt, p = new_mat(f"STON_Int_GalleryArt_{idx_a}", c_a, rough=0.42)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if pat == "VORONOI":
            tx = nt.nodes.new("ShaderNodeTexVoronoi")
            tx.inputs["Scale"].default_value = scale_a
            out_sock = tx.outputs["Distance"]
        elif pat == "WAVE":
            tx = nt.nodes.new("ShaderNodeTexWave")
            tx.inputs["Scale"].default_value = scale_a
            tx.inputs["Distortion"].default_value = 3.5
            out_sock = tx.outputs["Fac"]
        else:
            tx = nt.nodes.new("ShaderNodeTexNoise")
            tx.inputs["Scale"].default_value = scale_a
            tx.inputs["Detail"].default_value = 5.0
            out_sock = tx.outputs["Fac"]
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.22
        ramp.color_ramp.elements[0].color = (*c_a, 1.0)
        el = ramp.color_ramp.elements.new(0.54)
        el.color = (*c_b, 1.0)
        ramp.color_ramp.elements[2].position = 0.82
        ramp.color_ramp.elements[2].color = (*c_c, 1.0)
        nt.links.new(out_sock, ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
        mats[f"gallery_art_{idx_a}"] = m

    # 26. Upholstery Fabrics (Purdue Gold-Ochre & Slate Teal)
    m, nt, p = new_mat("STON_Int_FabricGold", (0.64, 0.47, 0.16), rough=0.88)
    mats["fabric_gold"] = m
    m, nt, p = new_mat("STON_Int_FabricTeal", (0.16, 0.34, 0.38), rough=0.88)
    mats["fabric_teal"] = m

    # 27. Anthropology Exhibit Art Panels (Field Sights / Mediums)
    m, nt, p = new_mat("STON_Int_ExhibitArt", (0.52, 0.30, 0.18), rough=0.45)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 3.5
    wv.inputs["Distortion"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.15, 0.28, 0.38, 1.0)
    el = ramp.color_ramp.elements.new(0.55)
    el.color = (0.76, 0.56, 0.24, 1.0)
    ramp.color_ramp.elements[2].position = 0.82
    ramp.color_ramp.elements[2].color = (0.62, 0.22, 0.14, 1.0)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    mats["exhibit_art"] = m

    # 28. Dark Display / Books / Signage Backing
    m, nt, p = new_mat("STON_Int_Books", (0.34, 0.18, 0.14), rough=0.72)
    mats["books"] = m
    m, nt, p = new_mat("STON_Int_SignBlack", (0.07, 0.07, 0.08), rough=0.35)
    mats["sign_black"] = m
    m, nt, p = new_mat("STON_Int_PurdueGold", (0.78, 0.62, 0.22), rough=0.30, metal=0.75)
    mats["purdue_gold"] = m

    return mats


# ---------------------------------------------------------------------------
# BMesh Accumulator with Meter-Scale Box-Projected UVs
# ---------------------------------------------------------------------------
class PartBuilder:
    def __init__(self, name: str, mats_dict: dict[str, bpy.types.Material]):
        self.name = name
        self.mats_dict = mats_dict
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def mid(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def _add_face_uv(self, pts_uvz: list[tuple[float, float, float]], mat_key: str, uv_mode: str = "auto"):
        verts = [self.bm.verts.new(uvz(u, v, z)) for u, v, z in pts_uvz]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = self.mid(mat_key)
        # Compute meter-scale UVs in local (u, v, z) space
        if uv_mode == "uz":
            uvs = [(u, z) for u, v, z in pts_uvz]
        elif uv_mode == "vz":
            uvs = [(v, z) for u, v, z in pts_uvz]
        elif uv_mode == "uv":
            uvs = [(u, v) for u, v, z in pts_uvz]
        else:
            # Auto detect dominant plane in local (u, v, z)
            p0 = Vector(pts_uvz[0])
            p1 = Vector(pts_uvz[1])
            p2 = Vector(pts_uvz[2])
            n = (p1 - p0).cross(p2 - p0)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                uvs = [(u, v) for u, v, z in pts_uvz]
            elif ay >= ax:
                uvs = [(u, z) for u, v, z in pts_uvz]
            else:
                uvs = [(v, z) for u, v, z in pts_uvz]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float, mat_key: str):
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        # 6 outward-oriented faces
        # Bottom (-Z)
        self._add_face_uv([(u0, v0, z0), (u0, v1, z0), (u1, v1, z0), (u1, v0, z0)], mat_key, "uv")
        # Top (+Z)
        self._add_face_uv([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], mat_key, "uv")
        # South (-V)
        self._add_face_uv([(u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)], mat_key, "uz")
        # North (+V)
        self._add_face_uv([(u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1)], mat_key, "uz")
        # West (-U)
        self._add_face_uv([(u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1)], mat_key, "vz")
        # East (+U)
        self._add_face_uv([(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], mat_key, "vz")

    def quad(self, p0, p1, p2, p3, mat_key: str, uv_override=None):
        verts = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = self.mid(mat_key)
        if uv_override:
            for loop, uv in zip(f.loops, uv_override):
                loop[self.uv_layer].uv = uv
        else:
            p0v, p1v, p2v = Vector(p0), Vector(p1), Vector(p2)
            t1 = (p1v - p0v).normalized()
            n = (p1v - p0v).cross(p2v - p0v).normalized()
            t2 = n.cross(t1).normalized()
            for loop, p in zip(f.loops, (p0, p1, p2, p3)):
                d = Vector(p) - p0v
                loop[self.uv_layer].uv = (d.dot(t1), d.dot(t2))

    def quad_uv(self, p0, p1, p2, p3, uvs, mat_key: str):
        self.quad(p0, p1, p2, p3, mat_key, uv_override=uvs)

    def finish(self, collection: bpy.types.Collection) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        return ob


# ---------------------------------------------------------------------------
# True Punched Wall Builder (zero Booleans, zero clipping, exact openings)
# ---------------------------------------------------------------------------
def build_punched_wall(
    pb: PartBuilder,
    axis: str,          # 'u' (wall runs along u, fixed v) or 'v' (wall runs along v, fixed u)
    s0: float,
    s1: float,
    t0: float,          # thickness range along perpendicular axis
    t1: float,
    z0: float,
    z1: float,
    openings: list[tuple[float, float, float, float]],  # (os0, os1, oz0, oz1)
    mat_key: str,
):
    """Build an exact punched rectangular wall on a grid split by all opening edges."""
    s_cuts = sorted({round(s0, 4), round(s1, 4)} |
                    {round(max(s0, min(s1, x)), 4) for o in openings for x in (o[0], o[1])})
    z_cuts = sorted({round(z0, 4), round(z1, 4)} |
                    {round(max(z0, min(z1, x)), 4) for o in openings for x in (o[2], o[3])})

    def is_open(sc: float, zc: float) -> bool:
        for os0, os1, oz0, oz1 in openings:
            if os0 < sc < os1 and oz0 < zc < oz1:
                return True
        return False

    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        if sb - sa < 1e-3:
            continue
        sc = 0.5 * (sa + sb)
        # Merge vertically contiguous solid strips for cleaner geometry
        run_start = None
        for j in range(len(z_cuts) - 1):
            za, zb = z_cuts[j], z_cuts[j + 1]
            if zb - za < 1e-3:
                continue
            zc = 0.5 * (za + zb)
            if not is_open(sc, zc):
                if run_start is None:
                    run_start = za
            else:
                if run_start is not None:
                    if axis == "u":
                        pb.box(sa, sb, t0, t1, run_start, za, mat_key)
                    else:
                        pb.box(t0, t1, sa, sb, run_start, za, mat_key)
                    run_start = None
        if run_start is not None:
            if axis == "u":
                pb.box(sa, sb, t0, t1, run_start, z_cuts[-1], mat_key)
            else:
                pb.box(t0, t1, sa, sb, run_start, z_cuts[-1], mat_key)


# ---------------------------------------------------------------------------
# Exterior Architectural Module Builders (Scholer 1954-57 Stone Hall Style)
# ---------------------------------------------------------------------------
def _place_wall_box(pb: PartBuilder, face: str, s0: float, s1: float, d0: float, d1: float, z0: float, z1: float, mat_key: str):
    """Place a box in face-local coordinates:
    s = coordinate along wall (u for S/N faces, v for E/W faces)
    d = outward distance from exterior wall plane (d > 0 projects outward, d < 0 recessed inward)
    """
    if face == "S":
        pb.box(s0, s1, -d1, -d0, z0, z1, mat_key)
    elif face == "N_south":
        pb.box(s0, s1, V_SOUTH_N + d0, V_SOUTH_N + d1, z0, z1, mat_key)
    elif face == "N_east":
        pb.box(s0, s1, V_EAST_N + d0, V_EAST_N + d1, z0, z1, mat_key)
    elif face == "N_annex":
        pb.box(s0, s1, V_ANNEX_N + d0, V_ANNEX_N + d1, z0, z1, mat_key)
    elif face == "E":
        pb.box(U_MAX + d0, U_MAX + d1, s0, s1, z0, z1, mat_key)
    elif face == "W_south":
        pb.box(-d1, -d0, s0, s1, z0, z1, mat_key)
    elif face == "W_annex":
        pb.box(U_ANNEX_W - d1, U_ANNEX_W - d0, s0, s1, z0, z1, mat_key)
    elif face == "W_crook":
        pb.box(U_CROOK_W - d1, U_CROOK_W - d0, s0, s1, z0, z1, mat_key)


def add_aluminum_window(
    pb_frame: PartBuilder,
    pb_glass: PartBuilder,
    face: str,
    sc: float,
    w: float,
    z0: float,
    z1: float,
    hopper_h: float = 0.52,
    add_blinds: bool = True,
    depth_in: float = -0.18,
    add_plaster_reveal: bool = True,
):
    """Detailed mid-century Scholer satin-aluminum window: non-overlapping perimeter frame,
    lower 2-pane hopper, horizontal meeting rail, upper sash, optional interior Venetian blind valance,
    transparent glass, AND 4-sided smooth interior painted plaster reveals (matching ARCH-1375!)."""
    s0, s1 = sc - w * 0.5, sc + w * 0.5
    ft = 0.055  # outer frame thickness
    d_out, d_in = depth_in + 0.036, depth_in - 0.036
    # Non-overlapping outer aluminum frame (inset 0.004m from masonry jambs to avoid coplanar overlaps)
    eps = 0.004
    _place_wall_box(pb_frame, face, s0 + eps, s1 - eps, d_in, d_out, z0 + 0.014, z0 + ft, "aluminum")
    _place_wall_box(pb_frame, face, s0 + eps, s1 - eps, d_in, d_out, z1 - ft, z1 - 0.014, "aluminum")
    _place_wall_box(pb_frame, face, s0 + eps, s0 + ft, d_in + 0.002, d_out - 0.002, z0 + ft + 0.004, z1 - ft - 0.004, "aluminum")
    _place_wall_box(pb_frame, face, s1 - ft, s1 - eps, d_in + 0.002, d_out - 0.002, z0 + ft + 0.004, z1 - ft - 0.004, "aluminum")

    # Lower 2-pane hopper meeting rail & center vertical mullion (verified in ARCH-1375 & 1376!)
    if (z1 - z0) > 1.0:
        zh = z0 + hopper_h
        _place_wall_box(pb_frame, face, s0 + ft + 0.005, s1 - ft - 0.005, d_in + 0.004, d_out - 0.004, zh - 0.024, zh + 0.024, "aluminum")
        _place_wall_box(pb_frame, face, sc - 0.020, sc + 0.020, d_in + 0.006, d_out - 0.006, z0 + ft + 0.005, zh - 0.029, "aluminum")
        # Crisp interior painted plaster window reveals on ALL 4 sides (left jamb, right jamb, head, sill stool)
        # Strictly >= 6mm disjoint from aluminum frame, limestone stool & exterior brick (ZERO coplanar overlaps!)
        if add_plaster_reveal:
            d_rev_out = d_in - 0.008
            d_rev_in = -WALL_T - 0.032
            rt = 0.018
            # Interior painted limestone/wood window stool projecting slightly into room (top at z0+0.007, 7mm from z0 & 7mm from frame!)
            _place_wall_box(pb_frame, face, s0 - 0.04, s1 + 0.04, d_rev_in - 0.025, d_rev_out, z0 - 0.028, z0 + 0.007, "limestone")
            # Left & right smooth painted plaster jambs
            _place_wall_box(pb_frame, face, s0 + 0.009, s0 + 0.009 + rt, d_rev_in, d_rev_out, z0 + 0.014, z1 - 0.009 - rt - 0.005, "plaster")
            _place_wall_box(pb_frame, face, s1 - 0.009 - rt, s1 - 0.009, d_rev_in, d_rev_out, z0 + 0.014, z1 - 0.009 - rt - 0.005, "plaster")
            # Smooth painted plaster window head soffit
            _place_wall_box(pb_frame, face, s0 + 0.009, s1 - 0.009, d_rev_in, d_rev_out, z1 - 0.009 - rt, z1 - 0.009, "plaster")
    else:
        # Basement 2-pane hopper
        _place_wall_box(pb_frame, face, sc - 0.020, sc + 0.020, d_in + 0.004, d_out - 0.004, z0 + ft + 0.005, z1 - ft - 0.005, "aluminum")

    # Thin transparent glass pane (centered strictly >=9mm inside aluminum frame -> ZERO glass/frame coplanar overlaps!)
    _place_wall_box(pb_glass, face, s0 + ft + 0.009, s1 - ft - 0.009, depth_in - 0.006, depth_in + 0.006, z0 + ft + 0.009, z1 - ft - 0.009, "glass")

    # Subtle interior Venetian blinds at top 25% of upper sash (visible in 1374 & 1375!)
    if add_blinds and (z1 - z0) > 1.2:
        blind_z0 = z1 - (z1 - z0 - hopper_h) * 0.28
        _place_wall_box(pb_frame, face, s0 + ft + 0.018, s1 - ft - 0.018, depth_in - 0.068, depth_in - 0.046, blind_z0, z1 - ft - 0.012, "blinds")


def add_standard_scholer_bay(
    pb_trim: PartBuilder,
    pb_shell: PartBuilder,
    pb_frame: PartBuilder,
    pb_glass: PartBuilder,
    face: str,
    sc: float,
    has_basement: bool = True,
    has_f3: bool = True,
    idx: int = 0,
):
    """Signature Stone Hall vertical bay with strictly non-overlapping limestone trim & reveals."""
    hw = WIN_W * 0.5
    fw = 0.15  # crisp limestone frame jamb width
    # 1. Basement window
    if has_basement:
        _place_wall_box(pb_trim, face, sc - hw - 0.08, sc + hw + 0.08, 0.005, 0.068, WIN_B_Z[0] - 0.09, WIN_B_Z[0] - 0.005, "limestone")
        add_aluminum_window(pb_frame, pb_glass, face, sc, WIN_W - 0.08, WIN_B_Z[0], WIN_B_Z[1], hopper_h=0.0, add_blinds=False, depth_in=-0.22, add_plaster_reveal=False)
        # Clean lightwell box inside basement plinth (strictly non-overlapping!)
        _place_wall_box(pb_shell, face, sc - hw + 0.025, sc + hw - 0.025, -0.95, -0.90, 0.046, 0.88, "plaster")
        _place_wall_box(pb_shell, face, sc - hw - 0.02, sc - hw + 0.014, -0.95, -WALL_T - 0.01, 0.046, 0.88, "plaster")
        _place_wall_box(pb_shell, face, sc + hw - 0.014, sc + hw + 0.02, -0.95, -WALL_T - 0.01, 0.046, 0.88, "plaster")
        _place_wall_box(pb_shell, face, sc - hw + 0.022, sc + hw - 0.022, -0.892, -WALL_T - 0.014, 0.048, 0.08, "concrete")

    # 2. Full 2-story pale limestone surround (z = 1.70 .. 7.85), proud of brick (d=+0.005..+0.084 -> ZERO brick coplanar overlap!)
    z_bot, z_top = WIN_F1_Z[0] - 0.15, WIN_F2_Z[1] + 0.15
    _place_wall_box(pb_trim, face, sc - hw - fw, sc + hw + fw, 0.005, 0.084, z_bot, WIN_F1_Z[0] - 0.005, "limestone")
    _place_wall_box(pb_trim, face, sc - hw - fw, sc + hw + fw, 0.005, 0.084, WIN_F2_Z[1] + 0.005, z_top, "limestone")
    _place_wall_box(pb_trim, face, sc - hw - fw + 0.005, sc - hw - 0.005, 0.005, 0.074, WIN_F1_Z[0], WIN_F2_Z[1], "limestone")
    _place_wall_box(pb_trim, face, sc + hw + 0.005, sc + hw + fw - 0.005, 0.005, 0.074, WIN_F1_Z[0], WIN_F2_Z[1], "limestone")
    # Crisp limestone sill under F2 window inside the tall frame (non-overlapping with jambs)
    _place_wall_box(pb_trim, face, sc - hw + 0.006, sc + hw - 0.006, -0.17, 0.024, WIN_F2_Z[0] - 0.09, WIN_F2_Z[0] - 0.006, "limestone")
    # Recessed soldier-bond brick spandrel panel between F1 head and F2 sill (ARCH-1376!)
    _place_wall_box(pb_shell, face, sc - hw + 0.006, sc + hw - 0.006, -WALL_T + 0.006, -0.10, WIN_F1_Z[1] + 0.006, WIN_F2_Z[0] - 0.096, "brick_spandrel")
    # Interior smooth plaster wall behind spandrel (inset 10mm from brick & 12mm inside opening edges -> ZERO coplanar overlap!)
    _place_wall_box(pb_shell, face, sc - hw + 0.012, sc + hw - 0.012, -WALL_T - 0.030, -WALL_T - 0.010, WIN_F1_Z[1] + 0.012, WIN_F2_Z[0] - 0.012, "plaster")
    # Centered brushed-aluminum horizontal HVAC louver vent in spandrel (ARCH-1376!)
    lv_z0, lv_z1 = 4.62, 4.90
    _place_wall_box(pb_frame, face, sc - 0.46, sc + 0.46, -0.094, -0.034, lv_z0, lv_z1, "aluminum")
    for k in range(5):
        sz = lv_z0 + 0.035 + k * 0.048
        _place_wall_box(pb_frame, face, sc - 0.42, sc + 0.42, -0.028, -0.010, sz, sz + 0.022, "dark_metal")

    # Floor 1 & Floor 2 recessed aluminum windows + 4-sided interior plaster reveals
    add_aluminum_window(pb_frame, pb_glass, face, sc, WIN_W, WIN_F1_Z[0], WIN_F1_Z[1], hopper_h=0.52, add_blinds=(idx % 2 == 0))
    add_aluminum_window(pb_frame, pb_glass, face, sc, WIN_W, WIN_F2_Z[0], WIN_F2_Z[1], hopper_h=0.52, add_blinds=(idx % 3 != 1))

    # 3. Floor 3 square limestone surround + window (proud of brick d=+0.005..+0.084 -> ZERO coplanar overlap!)
    if has_f3:
        z3b, z3t = WIN_F3_Z[0] - 0.14, WIN_F3_Z[1] + 0.14
        _place_wall_box(pb_trim, face, sc - hw - fw, sc + hw + fw, 0.005, 0.084, z3b, WIN_F3_Z[0] - 0.005, "limestone")
        _place_wall_box(pb_trim, face, sc - hw - fw, sc + hw + fw, 0.005, 0.084, WIN_F3_Z[1] + 0.005, z3t, "limestone")
        _place_wall_box(pb_trim, face, sc - hw - fw + 0.005, sc - hw - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        _place_wall_box(pb_trim, face, sc + hw + 0.005, sc + hw + fw - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        add_aluminum_window(pb_frame, pb_glass, face, sc, WIN_W, WIN_F3_Z[0], WIN_F3_Z[1], hopper_h=0.45, add_blinds=(idx % 2 == 1))


def add_stairwell_entrance_bay(
    pb_trim: PartBuilder,
    pb_frame: PartBuilder,
    pb_glass: PartBuilder,
    face: str,
    sc: float,
):
    """Full-height 2-story pale limestone stairwell entrance (verified on East Bay 3 in ARCH-1371 & 1372).
    Includes grade-level double aluminum-glass doors, tall vertical stairwell curtain wall,
    flanking bronze/glass wall sconces, concrete stoop, and Floor 3 window above."""
    w_open = 1.96
    hw = w_open * 0.5
    fw = 0.28
    # Monumental limestone surround proud of brick (d=+0.005..+0.11 -> ZERO brick coplanar overlap!)
    _place_wall_box(pb_trim, face, sc - hw - fw, sc - hw - 0.006, 0.005, 0.11, 0.005, 7.714, "limestone")
    _place_wall_box(pb_trim, face, sc + hw + 0.006, sc + hw + fw, 0.005, 0.11, 0.005, 7.714, "limestone")
    _place_wall_box(pb_trim, face, sc - hw - fw, sc + hw + fw, 0.005, 0.12, 7.72, 7.98, "limestone")

    # Grade-level concrete entry stoop (strictly outward from wall d=0.006..1.35)
    _place_wall_box(pb_trim, face, sc - hw - 0.55, sc + hw + 0.55, 0.006, 1.35, 0.005, 0.08, "concrete")

    # Double aluminum-glass doors at grade (z = 0.08 .. 2.28)
    d_in, d_out = -0.26, -0.18
    _place_wall_box(pb_frame, face, sc - hw + 0.006, sc - hw + 0.07, d_in, d_out, 0.08, 7.714, "aluminum")
    _place_wall_box(pb_frame, face, sc + hw - 0.07, sc + hw - 0.006, d_in, d_out, 0.08, 7.714, "aluminum")
    _place_wall_box(pb_frame, face, sc - 0.035, sc + 0.035, d_in, d_out, 0.08, 2.244, "aluminum")
    # Smooth interior painted plaster jamb & head reveals + FULL-WIDTH lower stairwell dado lining (ZERO exposed red brick!)
    _place_wall_box(pb_frame, face, sc - hw + 0.009, sc - hw + 0.028, -WALL_T - 0.032, d_in - 0.008, 0.09, 7.69, "plaster")
    _place_wall_box(pb_frame, face, sc + hw - 0.028, sc + hw - 0.009, -WALL_T - 0.032, d_in - 0.008, 0.09, 7.69, "plaster")
    _place_wall_box(pb_frame, face, sc - hw + 0.009, sc + hw - 0.009, -WALL_T - 0.032, d_in - 0.008, 7.694, 7.714, "plaster")
    _place_wall_box(pb_frame, face, sc - hw - 0.90, sc - hw - 0.012, -WALL_T - 0.030, -WALL_T - 0.010, 0.08, Z_F1 + 0.016, "plaster")
    _place_wall_box(pb_frame, face, sc + hw + 0.012, sc + hw + 0.90, -WALL_T - 0.030, -WALL_T - 0.010, 0.08, Z_F1 + 0.016, "plaster")
    _place_wall_box(pb_frame, face, sc - hw - 0.04, sc + hw + 0.04, -WALL_T - 0.036, d_in - 0.008, 0.008, 0.084, "terrazzo")
    # Door kickplates, push bars, top rails
    for side in (-1, 1):
        ds0 = sc + (0.041 if side > 0 else -hw + 0.076)
        ds1 = sc + (hw - 0.076 if side > 0 else -0.041)
        _place_wall_box(pb_frame, face, ds0, ds1, d_in, d_out, 0.08, 0.30, "aluminum")
        _place_wall_box(pb_frame, face, ds0, ds1, d_in, d_out, 2.18, 2.244, "aluminum")
        _place_wall_box(pb_frame, face, ds0 + 0.10, ds1 - 0.10, d_out + 0.006, d_out + 0.05, 1.05, 1.11, "stainless")
    # Horizontal curtain-wall transoms & twin vertical mullions up to z = 7.72
    for zt in (2.28, 3.18, 4.08, 4.98, 5.88, 6.78, 7.66):
        _place_wall_box(pb_frame, face, sc - hw + 0.076, sc + hw - 0.076, d_in, d_out, zt - 0.03, zt + 0.03, "aluminum")
    for xm in (sc - 0.34, sc + 0.34):
        _place_wall_box(pb_frame, face, xm - 0.025, xm + 0.025, d_in + 0.004, d_out - 0.004, 2.316, 7.624, "aluminum")
    # Transparent full-height glass (strictly >=6mm inside aluminum frame -> ZERO glass/frame coplanar overlaps!)
    _place_wall_box(pb_glass, face, sc - hw + 0.078, sc + hw - 0.078, -0.228, -0.212, 0.308, 7.622, "glass")

    # Twin vertical rectangular bronze/glass architectural sconces (verified in ARCH-1372!)
    for side in (-1, 1):
        sx = sc + side * (hw + fw + 0.24)
        _place_wall_box(pb_frame, face, sx - 0.09, sx + 0.09, 0.006, 0.14, 1.55, 2.25, "bronze")
        _place_wall_box(pb_frame, face, sx - 0.06, sx + 0.06, 0.144, 0.162, 1.62, 2.18, "light")

    # Floor 3 square window directly above stairwell (strictly non-overlapping trim!)
    hw3 = WIN_W * 0.5
    fw3 = 0.15
    z3b, z3t = WIN_F3_Z[0] - 0.14, WIN_F3_Z[1] + 0.14
    _place_wall_box(pb_trim, face, sc - hw3 - fw3, sc + hw3 + fw3, 0.005, 0.084, z3b, WIN_F3_Z[0] - 0.005, "limestone")
    _place_wall_box(pb_trim, face, sc - hw3 - fw3, sc + hw3 + fw3, 0.005, 0.084, WIN_F3_Z[1] + 0.005, z3t, "limestone")
    _place_wall_box(pb_trim, face, sc - hw3 - fw3 + 0.005, sc - hw3 - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
    _place_wall_box(pb_trim, face, sc + hw3 + 0.005, sc + hw3 + fw3 - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
    add_aluminum_window(pb_frame, pb_glass, face, sc, WIN_W, WIN_F3_Z[0], WIN_F3_Z[1], hopper_h=0.45, add_blinds=False)


def add_south_main_portal(
    pb_portal: PartBuilder,
    pb_trim: PartBuilder,
    pb_frame: PartBuilder,
    pb_glass: PartBuilder,
):
    """Monumental 3-bay South Main Entrance Portal, fluted spandrels, 3D chevron ornament,
    arched relief crest, glazed vestibule, raised stone terrace, split steps, limestone
    balustrades, modern stainless handrails, subtle west ADA ramp, and Purdue monument sign.
    Grounded directly in ARCH-1372, ARCH-1373, ARCH-1374, ARCH-1376, and aerial_closeup.png."""
    u_l, u_r = 31.50, 40.90
    uc = 36.20
    # 1. Monumental pale Indiana limestone surround (z = 1.12 .. 7.98)
    # 4 vertical piers: outer piers (0.68m wide) + 2 inner mullions (0.48m wide)
    pier_spans = [
        (31.50, 32.22),
        (34.56, 35.04),
        (37.36, 37.84),
        (40.18, 40.90),
    ]
    for a, b in pier_spans:
        y_back = 0.30 if a > 32.0 and b < 40.5 else -0.006
        pb_portal.box(a, b, -0.18, y_back, 1.126, 7.654, "limestone")
        pb_portal.box(a + 0.06, b - 0.06, -0.26, -0.186, 1.126, 7.654, "limestone")
    # Heavy limestone portal header / lintel (proud of exterior brick y <= -0.006 -> ZERO brick coplanar overlap!)
    pb_portal.box(u_l, u_r, -0.26, -0.006, 7.662, 7.944, "limestone")
    pb_portal.box(32.226, 40.174, 0.006, 0.30, 7.662, 7.944, "limestone")
    pb_portal.box(u_l - 0.06, u_r + 0.06, -0.28, -0.006, 7.952, 8.05, "limestone")

    # 2. Three portal bays (left: 32.22..34.56, center: 35.04..37.36, right: 37.84..40.18)
    bays = [(32.22, 34.56, False), (35.04, 37.36, True), (37.84, 40.18, False)]
    for b0, b1, is_center in bays:
        bc = 0.5 * (b0 + b1)
        bw = b1 - b0

        # Fluted vertical limestone spandrel between F1 transom (4.05) and F2 sill (5.45)
        pb_portal.box(b0 + 0.004, b1 - 0.004, 0.06, 0.42, 4.05, 5.44, "limestone")
        # Smooth interior plaster backing behind portal spandrel
        pb_portal.box(b0 + 0.004, b1 - 0.004, WALL_T + 0.010, WALL_T + 0.030, 4.05, 5.44, "plaster")
        # Crisp 3D vertical flutes (17 vertical ribs per bay — exact match to ARCH-1373 & 1376!)
        n_ribs = 17
        step = (bw - 0.08) / n_ribs
        for r in range(n_ribs):
            rx = b0 + 0.04 + (r + 0.5) * step
            pb_portal.box(rx - 0.024, rx + 0.024, 0.00, 0.056, 4.08, 5.41, "limestone")

        # Iconic 3D sculpted diagonal zigzag chevron molding: EXACTLY 3 wide gentle peaks (/ \ / \ / \) per bay (ARCH-1373 & 1376!)
        n_zig = 3
        zw = (bw - 0.28) / n_zig
        for k in range(n_zig):
            x0 = b0 + 0.14 + k * zw
            xm = x0 + 0.5 * zw
            x1 = x0 + zw
            th = 0.058
            for (xa, za, xb, zb) in ((x0, 4.19, xm, 4.35), (xm, 4.35, x1, 4.19)):
                y_f, y_b = -0.058, -0.004
                pb_portal.quad((xa, y_f, za), (xb, y_f, zb), (xb, y_f, zb + th), (xa, y_f, za + th), "bronze")
                pb_portal.quad((xa, y_b, za + th), (xb, y_b, zb + th), (xb, y_f, zb + th), (xa, y_f, za + th), "bronze")
                pb_portal.quad((xa, y_f, za), (xb, y_f, zb), (xb, y_b, zb), (xa, y_b, za), "bronze")

        # Center bay iconic arched crest medallion + inscribed horizontal banner (ARCH-1373 & 1376!)
        if is_center:
            pb_portal.box(bc - 0.72, bc + 0.72, -0.062, -0.004, 4.54, 4.74, "bronze")
            pb_portal.box(bc - 0.58, bc + 0.58, -0.078, -0.064, 4.58, 4.70, "limestone")
            pb_portal.box(bc - 0.56, bc + 0.56, -0.060, -0.004, 4.744, 4.86, "bronze")
            r_in, r_out = 0.27, 0.38
            cz = 4.90
            n_arc = 16
            for seg in range(n_arc):
                a0 = math.pi * seg / n_arc
                a1 = math.pi * (seg + 1) / n_arc
                p_in0 = (bc + r_in * math.cos(a0), -0.07, cz + r_in * math.sin(a0))
                p_in1 = (bc + r_in * math.cos(a1), -0.07, cz + r_in * math.sin(a1))
                p_ou1 = (bc + r_out * math.cos(a1), -0.07, cz + r_out * math.sin(a1))
                p_ou0 = (bc + r_out * math.cos(a0), -0.07, cz + r_out * math.sin(a0))
                pb_portal.quad(p_in0, p_ou0, p_ou1, p_in1, "bronze")
                pb_portal.quad((p_ou0[0], -0.004, p_ou0[2]), (p_ou1[0], -0.004, p_ou1[2]), p_ou1, p_ou0, "bronze")
            pb_portal.box(bc - 0.14, bc + 0.14, -0.052, -0.004, 4.864, 5.14, "limestone")
            pb_portal.box(bc - 0.04, bc + 0.04, -0.068, -0.054, 4.88, 5.12, "bronze")

        # Floor 1 glazing/doors
        if is_center:
            # Center double satin-aluminum full-glass entrance doors + tall transom (ARCH-1376!)
            pb_frame.box(b0 + 0.006, b0 + 0.08, 0.18, 0.30, 1.15, 4.04, "aluminum")
            pb_frame.box(b1 - 0.08, b1 - 0.006, 0.18, 0.30, 1.15, 4.04, "aluminum")
            pb_frame.box(b0 + 0.086, b1 - 0.086, 0.18, 0.30, 3.22, 3.32, "aluminum")
            pb_frame.box(b0 + 0.086, b1 - 0.086, 0.18, 0.30, 3.96, 4.04, "aluminum")
            pb_frame.box(bc - 0.04, bc + 0.04, 0.18, 0.30, 1.15, 3.214, "aluminum")
            for side in (-1, 1):
                ds0 = bc + (0.046 if side > 0 else -(bw * 0.5 - 0.086))
                ds1 = bc + ((bw * 0.5 - 0.086) if side > 0 else -0.046)
                pb_frame.box(ds0, ds1, 0.19, 0.29, 1.15, 1.40, "aluminum")
                pb_frame.box(ds0, ds1, 0.19, 0.29, 3.12, 3.214, "aluminum")
                pb_frame.box(ds0 + 0.08, ds1 - 0.08, 0.12, 0.182, 2.12, 2.18, "stainless")
            pb_glass.box(b0 + 0.088, b1 - 0.088, 0.232, 0.248, 1.408, 3.952, "glass")
        else:
            # Flanking large lobby picture windows with lower 2-pane hopper band + smooth interior plaster reveals!
            pb_portal.box(b0 + 0.006, b1 - 0.006, 0.04, 0.414, 1.126, 1.374, "limestone")
            pb_portal.box(b0 + 0.006, b1 - 0.006, WALL_T + 0.010, WALL_T + 0.030, 1.15, 1.374, "plaster")
            add_aluminum_window(pb_frame, pb_glass, "S", bc, bw, 1.38, 4.04, hopper_h=0.68, add_blinds=False, depth_in=-0.24)

        # Floor 2 wide 2-pane lower + upper window
        pb_portal.box(b0 + 0.006, b1 - 0.006, 0.02, 0.32, 5.446, 5.514, "limestone")
        add_aluminum_window(pb_frame, pb_glass, "S", bc, bw, 5.52, 7.654, hopper_h=0.52, add_blinds=True, depth_in=-0.22)

    # 3. Three closely spaced Floor-3 windows directly above the 3 portal bays (ARCH-1372 & 1374!)
    for bc in SOUTH_PORTAL_BAYS:
        hw = WIN_W * 0.5
        fw = 0.15
        z3b, z3t = WIN_F3_Z[0] - 0.14, WIN_F3_Z[1] + 0.14
        _place_wall_box(pb_trim, "S", bc - hw - fw, bc + hw + fw, 0.005, 0.084, z3b, WIN_F3_Z[0] - 0.005, "limestone")
        _place_wall_box(pb_trim, "S", bc - hw - fw, bc + hw + fw, 0.005, 0.084, WIN_F3_Z[1] + 0.005, z3t, "limestone")
        _place_wall_box(pb_trim, "S", bc - hw - fw + 0.005, bc - hw - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        _place_wall_box(pb_trim, "S", bc + hw + 0.005, bc + hw + fw - 0.005, 0.005, 0.074, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        add_aluminum_window(pb_frame, pb_glass, "S", bc, WIN_W, WIN_F3_Z[0], WIN_F3_Z[1], hopper_h=0.45, add_blinds=False)

    # 4. Grand Raised Limestone Entrance Terrace, SPLIT STEPS & Wide Pier Balustrades (ARCH-1373, 1376, aerial_closeup!)
    # Balustrades extend ~1 bay wider past BOTH edges of the portal (u = 27.60 .. 44.80, across Bay 9 on W & Bay 13 on E!)
    t_ul, t_ur = 27.60, 44.80
    # Upper terrace base deck right in front of doors (top at 1.114 strictly disjoint from brick 1.12 & piers 1.126!)
    pb_portal.box(t_ul, t_ur, -2.60, -0.006, 0.006, 1.114, "limestone")
    # Recessed low shrub planter beds with organic sculpted rounded boxwood mounds (ARCH-1373 & 1376!)
    def _add_shrub_mound(uc_s: float, vc_s: float, z_s: float, rx: float, ry: float, rz: float):
        # Smooth organic 10-sided x 5-ring sculpted boxwood dome (replaces blocky green cubes!)
        n_seg, n_ring = 10, 4
        rings = []
        for r_i in range(n_ring + 1):
            phi = (math.pi * 0.5) * (r_i / n_ring)
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for s_i in range(n_seg):
                th = 2.0 * math.pi * s_i / n_seg
                wobble = 1.0 + 0.09 * math.sin(th * 3.0 + uc_s) * math.cos(phi * 2.0)
                ring.append((uc_s + rx * cp * math.cos(th) * wobble, vc_s + ry * cp * math.sin(th) * wobble, z_s + rz * sp * wobble))
            rings.append(ring)
        for r_i in range(n_ring):
            for s_i in range(n_seg):
                sn = (s_i + 1) % n_seg
                pb_portal.quad(rings[r_i][s_i], rings[r_i][sn], rings[r_i + 1][sn], rings[r_i + 1][s_i], "foliage")

    for pl0, pl1 in ((28.00, 34.10), (38.30, 44.40)):
        pb_portal.box(pl0, pl1, -1.15, -0.02, 1.120, 1.24, "soil")
        for s_idx in range(5):
            sx = pl0 + 0.58 + s_idx * ((pl1 - pl0 - 1.16) / 4.0)
            rz = 0.44 + (s_idx % 2) * 0.07
            _add_shrub_mound(sx, -0.58, 1.23, 0.54, 0.42, rz)

    # SPLIT STEPS (exact ARCH-1373 & 1376 layout!):
    # Upper flight: 3 broad stone risers rising from intermediate landing (z=0.52) to upper terrace (z=1.12)
    for i in range(3):
        zv = 1.12 - (i + 1) * 0.20
        vy1 = -2.60 - i * 0.36
        vy0 = vy1 - 0.36
        pb_portal.box(33.40, 39.00, vy0, vy1 - 0.003, 0.00, zv, "limestone")
    # Broad intermediate stone landing / promenade terrace (v = -5.45 .. -3.68, z = 0.52)
    pb_portal.box(32.50, 39.90, -5.45, -3.685, 0.00, 0.52, "limestone")
    # Lower flight: 3 wide front stone risers descending from intermediate landing (z=0.52) to sidewalk (z=0.00)
    for i in range(3):
        zv = 0.52 - (i + 1) * 0.16
        vy1 = -5.45 - i * 0.38
        vy0 = vy1 - 0.38
        pb_portal.box(32.20, 40.20, vy0, vy1 - 0.003, 0.00, max(0.05, zv + 0.04), "limestone")

    # Iconic chunky Indiana limestone pier-and-rail balustrades extending across full widened terrace (ARCH-1373 & 1376!)
    # Front wings flanking the upper 3-step opening (u = 27.60 .. 33.40 and u = 39.00 .. 44.80)
    for b_u0, b_u1 in ((t_ul, 33.40), (39.00, t_ur)):
        # Bottom continuous curb rail sitting atop terrace
        pb_portal.box(b_u0 + 0.01, b_u1 - 0.01, -3.68, -3.32, 0.524, 1.12, "limestone")
        # 4 chunky square stone piers along each widened wing
        for k in range(4):
            pu = b_u0 + 0.24 + k * ((b_u1 - b_u0 - 0.48) / 3.0)
            pb_portal.box(pu - 0.18, pu + 0.18, -3.66, -3.34, 1.124, 1.78, "limestone")
        # Continuous overhanging limestone top coping rail
        pb_portal.box(b_u0 - 0.04, b_u1 + 0.04, -3.74, -3.26, 1.784, 1.94, "limestone")
        # Raised wing floor connecting back to upper terrace
        pb_portal.box(b_u0 + 0.005, b_u1 - 0.005, -3.315, -2.605, 0.00, 1.12, "limestone")

    # Side return balustrades along west & east edges of widened terrace
    for sx in (t_ul, t_ur - 0.36):
        pb_portal.box(sx + 0.004, sx + 0.356, -3.255, -0.01, 1.784, 1.94, "limestone")
        for pv in (-2.70, -1.65, -0.60):
            pb_portal.box(sx + 0.02, sx + 0.34, pv - 0.16, pv + 0.16, 1.124, 1.78, "limestone")

    # Flanking low cheek walls along intermediate landing
    for sx in (32.10, 39.90):
        pb_portal.box(sx + 0.004, sx + 0.396, -5.50, -3.745, 0.00, 0.94, "limestone")
        pb_portal.box(sx - 0.03, sx + 0.43, -5.54, -3.745, 0.944, 1.05, "limestone")

    # Smooth continuous angled brushed stainless-steel tubular handrails down center & sides of split steps
    for hx in (33.70, 36.20, 38.70):
        pb_frame.box(hx - 0.024, hx + 0.024, -2.65, -2.60, 1.124, 2.02, "stainless")
        pb_frame.box(hx - 0.024, hx + 0.024, -3.74, -3.69, 0.524, 1.42, "stainless")
        pb_frame.box(hx - 0.024, hx + 0.024, -5.48, -5.43, 0.524, 1.42, "stainless")
        pb_frame.box(hx - 0.024, hx + 0.024, -6.62, -6.57, 0.004, 0.92, "stainless")
        for (va, za, vb, zb) in ((-2.62, 2.00, -3.72, 1.40), (-3.72, 1.40, -5.45, 1.40), (-5.45, 1.40, -6.60, 0.90)):
            r = 0.022
            pb_frame.quad((hx - r, va, za + r), (hx + r, va, za + r), (hx + r, vb, zb + r), (hx - r, vb, zb + r), "stainless")
            pb_frame.quad((hx - r, va, za - r), (hx - r, vb, zb - r), (hx + r, vb, zb - r), (hx + r, va, za - r), "stainless")
            pb_frame.quad((hx - r, va, za - r), (hx - r, va, za + r), (hx - r, vb, zb + r), (hx - r, vb, zb - r), "stainless")
            pb_frame.quad((hx + r, va, za - r), (hx + r, vb, zb - r), (hx + r, vb, zb + r), (hx + r, va, za + r), "stainless")


# ---------------------------------------------------------------------------
# Continuous Limestone Horizontal Bands (Water Table, Double Belt Course, Stepped Cornice)
# ---------------------------------------------------------------------------
def add_horizontal_bands(pb_trim: PartBuilder, face: str, s0: float, s1: float, skip_water: tuple[float, float] | None = None, is_main_wing: bool = True, ext_s0: float = 0.06, ext_s1: float = 0.06):
    """Exact Scholer horizontal trim profile with strictly non-overlapping depths & corner stops."""
    # Water table (strictly outward from brick face d = 0.004 .. 0.084 to prevent brick coplanar overlaps!)
    if skip_water:
        if skip_water[0] > s0:
            _place_wall_box(pb_trim, face, s0 - ext_s0, skip_water[0], 0.004, 0.084, 0.96, 1.18, "limestone")
        if skip_water[1] < s1:
            _place_wall_box(pb_trim, face, skip_water[1], s1 + ext_s1, 0.004, 0.084, 0.96, 1.18, "limestone")
    else:
        _place_wall_box(pb_trim, face, s0 - ext_s0, s1 + ext_s1, 0.004, 0.084, 0.96, 1.18, "limestone")

    # Double-profile belt course between Floor 2 and Floor 3
    _place_wall_box(pb_trim, face, s0 - ext_s0, s1 + ext_s1, 0.004, 0.104, 8.12, 8.24, "limestone")
    _place_wall_box(pb_trim, face, s0 - ext_s0, s1 + ext_s1, 0.004, 0.134, 8.32, 8.46, "limestone")

    if is_main_wing:
        # Multi-stepped overhanging limestone cornice (non-overlapping vertical steps, clear of 11.08 interior plaster top!)
        _place_wall_box(pb_trim, face, s0 - ext_s0 * 1.5, s1 + ext_s1 * 1.5, 0.005, 0.124, 11.088, 11.194, "limestone")
        _place_wall_box(pb_trim, face, s0 - ext_s0 * 2.5, s1 + ext_s1 * 2.5, 0.005, 0.244, 11.202, 11.374, "limestone")
        _place_wall_box(pb_trim, face, s0 - ext_s0 * 3.8, s1 + ext_s1 * 3.8, 0.005, 0.364, 11.382, 11.556, "limestone")
    else:
        # Clean limestone parapet coping on flat-roofed West Annex
        _place_wall_box(pb_trim, face, s0 - ext_s0, s1 + ext_s1, -0.35, 0.124, Z_ANNEX_ROOF + 0.004, Z_ANNEX_ROOF + 0.14, "limestone")


# ---------------------------------------------------------------------------
# Roof Silhouette (Hipped Terracotta Mansard L-Wing + Annex Flat + Crook Dark + HVAC)
# ---------------------------------------------------------------------------
def build_roof_and_equipment(pb_roof: PartBuilder, pb_equip: PartBuilder):
    """Exact roof composition verified against aerial_closeup.png, ARCH-1371, and ARCH-1372."""
    # 1. L-shaped Main Wing Sloped Terracotta Clay-Tile Hipped Mansard Skirt
    # Outer eave polygon (offset +0.28m past main L-wing walls at z = 11.55m)
    e = 0.28
    # L-wing outer footprint:
    # (0, 0) -> (55.835, 0) -> (55.835, 55.294) -> (38.015, 55.294) -> (38.015, 18.685) -> (0, 18.685)
    outer_pts = [
        (-e, -e),
        (U_MAX + e, -e),
        (U_MAX + e, V_EAST_N + e),
        (U_EAST_W - e, V_EAST_N + e),
        (U_EAST_W - e, V_SOUTH_N + e),
        (-e, V_SOUTH_N + e),
    ]
    # Inner ridge polygon (inset 3.30m horizontally from eave, rising to z = Z_RIDGE = 13.716m)
    r = 3.30
    inner_pts = [
        (-e + r, -e + r),
        (U_MAX + e - r, -e + r),
        (U_MAX + e - r, V_EAST_N + e - r),
        (U_EAST_W - e + r, V_EAST_N + e - r),
        (U_EAST_W - e + r, V_SOUTH_N + e - r),
        (-e + r, V_SOUTH_N + e - r),
    ]
    n = len(outer_pts)
    for i in range(n):
        j = (i + 1) % n
        p0 = (outer_pts[i][0], outer_pts[i][1], 11.55)
        p1 = (outer_pts[j][0], outer_pts[j][1], 11.55)
        p2 = (inner_pts[j][0], inner_pts[j][1], Z_RIDGE)
        p3 = (inner_pts[i][0], inner_pts[i][1], Z_RIDGE)
        pb_roof.quad(p0, p1, p2, p3, "roof_tile")

        # Smooth continuous sloped hip-ridge cap prism along each diagonal hip corner
        o_v = Vector(p0)
        i_v = Vector(p3)
        h_dir = (i_v - o_v).normalized()
        side_v = Vector((-h_dir.y, h_dir.x, 0.0)).normalized() * 0.11
        up_v = Vector((0.0, 0.0, 0.10))
        o_l, o_r, o_t = o_v - side_v, o_v + side_v, o_v + up_v
        i_l, i_r, i_t = i_v - side_v, i_v + side_v, i_v + up_v
        pb_roof.quad(tuple(o_l), tuple(i_l), tuple(i_t), tuple(o_t), "roof_tile")
        pb_roof.quad(tuple(o_t), tuple(i_t), tuple(i_r), tuple(o_r), "roof_tile")

    # Inner parapet flashing around top ridge of mansard down to recessed gray flat roof deck (Z_DECK = 13.30m)
    par_t = 0.32
    inner_deck_pts = [
        (inner_pts[0][0] + par_t, inner_pts[0][1] + par_t),
        (inner_pts[1][0] - par_t, inner_pts[1][1] + par_t),
        (inner_pts[2][0] - par_t, inner_pts[2][1] - par_t),
        (inner_pts[3][0] + par_t, inner_pts[3][1] - par_t),
        (inner_pts[4][0] + par_t, inner_pts[4][1] - par_t),
        (inner_pts[5][0] + par_t, inner_pts[5][1] - par_t),
    ]
    for i in range(n):
        j = (i + 1) % n
        # Parapet top metal coping
        pb_roof.quad(
            (inner_pts[i][0], inner_pts[i][1], Z_RIDGE),
            (inner_pts[j][0], inner_pts[j][1], Z_RIDGE),
            (inner_deck_pts[j][0], inner_deck_pts[j][1], Z_RIDGE),
            (inner_deck_pts[i][0], inner_deck_pts[i][1], Z_RIDGE),
            "hvac",
        )
        # Parapet inside drop down to Z_DECK
        pb_roof.quad(
            (inner_deck_pts[i][0], inner_deck_pts[i][1], Z_RIDGE),
            (inner_deck_pts[j][0], inner_deck_pts[j][1], Z_RIDGE),
            (inner_deck_pts[j][0], inner_deck_pts[j][1], Z_DECK),
            (inner_deck_pts[i][0], inner_deck_pts[i][1], Z_DECK),
            "hvac",
        )

    # Recessed Flat Gray Membrane Roof Deck (2 clean rectangles forming the L-deck at Z_DECK)
    pb_roof.box(inner_deck_pts[0][0], inner_deck_pts[1][0], inner_deck_pts[0][1], inner_deck_pts[5][1], Z_DECK - 0.15, Z_DECK, "roof_gray")
    pb_roof.box(inner_deck_pts[3][0], inner_deck_pts[2][0], inner_deck_pts[4][1], inner_deck_pts[2][1], Z_DECK - 0.15, Z_DECK, "roof_gray")

    # Underside soffit closing the cornice overhang cleanly (no gaps looking up from eye level!)
    pb_roof.box(-e, U_MAX + e, -e, V_SOUTH_N + e, 11.48, 11.56, "limestone")
    pb_roof.box(U_EAST_W - e, U_MAX + e, V_SOUTH_N, V_EAST_N + e, 11.48, 11.56, "limestone")

    # 2. West Annex Flat Gray Roof (z = Z_ANNEX_ROOF = 11.45m, bottom at 11.16 -> strictly disjoint from F3 ceiling 11.10 & brick parapets 11.14!)
    pb_roof.box(U_ANNEX_W + 0.33, U_EAST_W - 0.02, V_ANNEX_S + 0.33, V_ANNEX_N - 0.33, Z_ANNEX_ROOF - 0.29, Z_ANNEX_ROOF - 0.20, "roof_gray")
    # Parapet rim walls around West Annex roof (strictly disjoint from roof membrane -> ZERO membrane/brick overlap!)
    pb_roof.box(U_ANNEX_W, U_ANNEX_W + 0.32, V_ANNEX_S, V_ANNEX_N, Z_ANNEX_ROOF - 0.31, Z_ANNEX_ROOF, "brick")
    pb_roof.box(U_ANNEX_W + 0.326, U_EAST_W - 0.326, V_ANNEX_N - 0.32, V_ANNEX_N, Z_ANNEX_ROOF - 0.31, Z_ANNEX_ROOF, "brick")
    pb_roof.box(U_EAST_W - 0.32, U_EAST_W, V_EAST_N, V_ANNEX_N, Z_ANNEX_ROOF - 0.31, Z_ANNEX_ROOF, "brick")
    pb_roof.box(U_ANNEX_W + 0.326, U_EAST_W - 0.02, V_ANNEX_S, V_ANNEX_S + 0.32, Z_ANNEX_ROOF - 0.31, Z_ANNEX_ROOF, "brick")
    # Crisp limestone parapet coping along South parapet of West Annex (eliminates dark line in roof.png!)
    pb_roof.box(U_ANNEX_W + 0.06, U_EAST_W - 0.02, V_ANNEX_S - 0.04, V_ANNEX_S + 0.36, Z_ANNEX_ROOF + 0.006, Z_ANNEX_ROOF + 0.14, "limestone")

    # Distinctive West Annex North Mechanical Penthouse (verified in aerial_closeup.png!)
    pb_equip.box(29.00, 33.60, 50.20, 54.40, Z_ANNEX_ROOF - 0.192, 13.44, "hvac")
    pb_equip.box(28.90, 33.70, 50.10, 54.50, 13.448, 13.66, "dark_metal")
    # Penthouse intake louvers on east/west sides (proud by 6mm -> ZERO hvac/dark_metal overlap!)
    pb_equip.box(28.94, 28.994, 50.80, 53.80, 12.10, 13.10, "dark_metal")
    pb_equip.box(33.606, 33.66, 50.80, 53.80, 12.10, 13.10, "dark_metal")
    # Long straight N-S galvanized duct/pipe spine running south from penthouse (aerial_closeup.png!)
    pb_equip.box(31.20, 32.10, 28.00, 50.18, Z_ANNEX_ROOF - 0.192, Z_ANNEX_ROOF + 0.42, "hvac")
    for vy in (30.5, 34.0, 37.5, 41.0, 44.5, 48.0):
        pb_equip.box(31.05, 32.25, vy - 0.12, vy + 0.12, Z_ANNEX_ROOF - 0.186, Z_ANNEX_ROOF + 0.50, "dark_metal")
    # Smaller exhaust vents & units on West Annex roof
    for (ux, vy, w, d, h) in [
        (34.6, 33.2, 1.3, 1.5, 0.75),
        (34.8, 41.5, 1.1, 1.2, 0.65),
        (35.0, 44.0, 0.9, 0.9, 0.55),
        (28.2, 30.8, 1.1, 1.1, 0.60),
        (28.2, 34.5, 0.9, 0.9, 0.55),
    ]:
        pb_equip.box(ux - w * 0.5, ux + w * 0.5, vy - d * 0.5, vy + d * 0.5, Z_ANNEX_ROOF - 0.192, Z_ANNEX_ROOF - 0.192 + h, "hvac")

    # 3. Inner L-Crook Stepped Lower Flat Charcoal Roof (z = Z_CROOK_ROOF = 8.45m, sealed tightly under West Annex south wall!)
    pb_roof.box(U_CROOK_W + 0.34, U_EAST_W + 0.08, V_SOUTH_N - 0.05, V_CROOK_JOG - 0.34, Z_CROOK_ROOF - 0.28, Z_CROOK_ROOF - 0.12, "roof_dark")
    pb_roof.box(U_CROOK_JOG + 0.34, U_EAST_W + 0.08, V_CROOK_JOG - 0.334, V_ANNEX_S + 0.04, Z_CROOK_ROOF - 0.28, Z_CROOK_ROOF - 0.12, "roof_dark")
    # Complete clean limestone parapet coping along ALL outer west/jog edges of Inner Crook roof (EXT-4!)
    pb_roof.box(U_CROOK_W - 0.04, U_CROOK_W + 0.334, V_SOUTH_N + 0.02, V_CROOK_JOG + 0.04, Z_CROOK_ROOF - 0.114, Z_CROOK_ROOF + 0.10, "limestone")
    pb_roof.box(U_CROOK_W + 0.34, U_CROOK_JOG + 0.334, V_CROOK_JOG - 0.34, V_CROOK_JOG + 0.04, Z_CROOK_ROOF - 0.114, Z_CROOK_ROOF + 0.10, "limestone")
    pb_roof.box(U_CROOK_JOG - 0.04, U_CROOK_JOG + 0.334, V_CROOK_JOG + 0.046, V_ANNEX_S + 0.04, Z_CROOK_ROOF - 0.114, Z_CROOK_ROOF + 0.10, "limestone")
    pb_roof.box(U_CROOK_JOG + 0.34, U_ANNEX_W + 0.02, V_ANNEX_S - 0.34, V_ANNEX_S + 0.04, Z_CROOK_ROOF - 0.114, Z_CROOK_ROOF + 0.10, "limestone")
    # Small exhaust fan curb on dark roof
    pb_equip.box(30.5, 32.2, 21.0, 22.7, Z_CROOK_ROOF - 0.112, Z_CROOK_ROOF + 0.65, "hvac")

    # 4. Rooftop Mechanical Equipment on Main L-Wing Flat Roof Deck (matched to aerial_closeup.png!)
    # East Wing twin N-S mechanical rows (clearly visible in aerial_closeup.png!)
    east_units = [
        # West row of East wing deck (u ~ 43.2)
        (43.2, 21.5, 3.2, 3.6, 1.15),  # Large AHU near L-junction
        (43.4, 28.5, 1.8, 4.2, 0.90),
        (43.4, 34.5, 1.8, 4.4, 0.90),
        (43.4, 41.0, 2.0, 5.0, 0.95),
        (43.2, 48.0, 2.2, 4.5, 0.95),
        # East row of East wing deck (u ~ 49.0)
        (49.2, 16.0, 1.6, 1.6, 0.75),
        (49.2, 22.5, 1.4, 1.4, 0.70),
        (49.2, 29.0, 1.6, 2.2, 0.80),
        (49.2, 36.0, 1.8, 3.2, 0.85),
        (49.2, 43.0, 1.8, 3.2, 0.85),
        (49.0, 48.8, 2.0, 3.0, 0.90),
    ]
    # South Wing rooftop curbs/exhaust units (matched to aerial_closeup.png!)
    south_units = [
        (8.8, 12.2, 1.8, 1.8, 0.75),
        (16.5, 10.0, 1.4, 1.8, 0.70),
        (22.0, 12.5, 1.6, 1.6, 0.70),
        (24.5, 7.6, 3.2, 1.8, 0.80),
        (30.5, 8.2, 1.5, 1.5, 0.65),
        (35.8, 12.4, 1.6, 1.6, 0.72),
        (39.0, 12.4, 1.6, 1.6, 0.72),
        (44.5, 12.5, 1.8, 1.8, 0.78),
    ]
    for (ux, vy, w, d, h) in east_units + south_units:
        # Curb base + steel unit housing + dark louver top (offset +0.004m above Z_DECK!)
        pb_equip.box(ux - w * 0.5, ux + w * 0.5, vy - d * 0.5, vy + d * 0.5, Z_DECK + 0.004, Z_DECK + 0.218, "dark_metal")
        pb_equip.box(ux - w * 0.48, ux + w * 0.48, vy - d * 0.48, vy + d * 0.48, Z_DECK + 0.222, Z_DECK + h, "hvac")
        pb_equip.box(ux - w * 0.36, ux + w * 0.36, vy - d * 0.36, vy + d * 0.36, Z_DECK + h + 0.004, Z_DECK + h + 0.06, "dark_metal")


# ---------------------------------------------------------------------------
# Exterior Shell Construction (all 8 facades with true punched openings)
# ---------------------------------------------------------------------------
def _pad_openings(ops: list[tuple[float, float, float, float]], pad: float = 0.008) -> list[tuple[float, float, float, float]]:
    return [(a - pad, b + pad, c - pad, d + pad) for a, b, c, d in ops]


def build_exterior(
    pb_shell: PartBuilder,
    pb_trim: PartBuilder,
    pb_frame: PartBuilder,
    pb_glass: PartBuilder,
    pb_portal: PartBuilder,
):
    hw = WIN_W * 0.5

    # 1. SOUTH FACADE (v = 0 .. WALL_T, u = 0 .. U_MAX, z = 0 .. 11.55)
    # Continuous 2-story openings (WIN_F1_Z[0]..WIN_F2_Z[1]) let recessed soldier-brick spandrels & HVAC louvers sit cleanly visible!
    s_openings = []
    for bc in SOUTH_STD_BAYS:
        s_openings.extend([
            (bc - hw + 0.04, bc + hw - 0.04, WIN_B_Z[0], WIN_B_Z[1]),
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    # Main 3-bay South Portal openings punched continuously 1.12 -> 7.66 so fluted limestone spandrels & sill bases show cleanly!
    for b0, b1, is_c in [(32.22, 34.56, False), (35.04, 37.36, True), (37.84, 40.18, False)]:
        s_openings.append((b0, b1, 1.12, 7.66))
    for bc in SOUTH_PORTAL_BAYS:
        s_openings.append((bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]))

    build_punched_wall(pb_shell, "u", 0.0, U_MAX, 0.0, WALL_T, 0.0, 11.55, s_openings, "brick")
    # Clean interior painted plaster lining inset 10mm from masonry & padded 8mm around openings (ZERO brick-vs-plaster z-fighting!)
    build_punched_wall(pb_shell, "u", WALL_T + 0.035, U_MAX - WALL_T - 0.035, WALL_T + 0.010, WALL_T + 0.030, Z_F1 + 0.006, 11.08, _pad_openings(s_openings), "plaster")
    add_horizontal_bands(pb_trim, "S", 0.0, U_MAX, skip_water=(27.55, 44.85), is_main_wing=True)
    for idx, bc in enumerate(SOUTH_STD_BAYS):
        # Bay 9 (u=28.2) & Bay 13 (u=44.2) sit directly behind the widened entrance terrace, so omit basement well there!
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "S", bc, has_basement=(bc < 27.0 or bc > 45.5), has_f3=True, idx=idx)
    add_south_main_portal(pb_portal, pb_trim, pb_frame, pb_glass)

    # 2. EAST FACADE (u = U_MAX - WALL_T .. U_MAX, v = WALL_T .. V_EAST_N, z = 0 .. 11.55)
    e_openings = []
    for bc in EAST_STD_BAYS:
        e_openings.extend([
            (bc - hw + 0.04, bc + hw - 0.04, WIN_B_Z[0], WIN_B_Z[1]),
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    e_openings.append((EAST_STAIR_BAY - 0.98, EAST_STAIR_BAY + 0.98, 0.08, 7.72))
    e_openings.append((EAST_STAIR_BAY - hw, EAST_STAIR_BAY + hw, WIN_F3_Z[0], WIN_F3_Z[1]))

    build_punched_wall(pb_shell, "v", WALL_T + 0.004, V_EAST_N - 0.004, U_MAX - WALL_T, U_MAX, 0.0, 11.55, e_openings, "brick")
    build_punched_wall(pb_shell, "v", WALL_T + 0.035, V_EAST_N - WALL_T - 0.035, U_MAX - WALL_T - 0.030, U_MAX - WALL_T - 0.010, Z_F1 + 0.006, 11.08, _pad_openings(e_openings), "plaster")
    add_horizontal_bands(pb_trim, "E", 0.0, V_EAST_N, skip_water=(EAST_STAIR_BAY - 1.30, EAST_STAIR_BAY + 1.30), is_main_wing=True)
    for idx, bc in enumerate(EAST_STD_BAYS):
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "E", bc, True, True, idx + 3)
    add_stairwell_entrance_bay(pb_trim, pb_frame, pb_glass, "E", EAST_STAIR_BAY)

    # 3. NORTH FACADE OF EAST WING (v = V_EAST_N - WALL_T .. V_EAST_N, u = U_EAST_W .. U_MAX - WALL_T)
    ne_openings = []
    for bc in NORTH_STD_BAYS:
        ne_openings.extend([
            (bc - hw + 0.04, bc + hw - 0.04, WIN_B_Z[0], WIN_B_Z[1]),
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    ne_openings.append((NORTH_STAIR_BAY - 0.98, NORTH_STAIR_BAY + 0.98, 0.08, 7.72))
    ne_openings.append((NORTH_STAIR_BAY - hw, NORTH_STAIR_BAY + hw, WIN_F3_Z[0], WIN_F3_Z[1]))

    build_punched_wall(pb_shell, "u", U_EAST_W + 0.004, U_MAX - WALL_T - 0.004, V_EAST_N - WALL_T, V_EAST_N, 0.0, 11.55, ne_openings, "brick")
    build_punched_wall(pb_shell, "u", U_EAST_W + WALL_T + 0.035, U_MAX - WALL_T - 0.035, V_EAST_N - WALL_T - 0.030, V_EAST_N - WALL_T - 0.010, Z_F1 + 0.006, 11.08, _pad_openings(ne_openings), "plaster")
    # Stop trim cleanly at U_EAST_W (ext_s0=0.0) so zero protruding tab at East-Wing / West-Annex North junction (EXT-4!)
    add_horizontal_bands(pb_trim, "N_east", U_EAST_W + 0.02, U_MAX, skip_water=(NORTH_STAIR_BAY - 1.30, NORTH_STAIR_BAY + 1.30), is_main_wing=True, ext_s0=0.0, ext_s1=0.06)
    for idx, bc in enumerate(NORTH_STD_BAYS):
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "N_east", bc, True, True, idx + 1)
    add_stairwell_entrance_bay(pb_trim, pb_frame, pb_glass, "N_east", NORTH_STAIR_BAY)

    # 4. WEST FACADE OF SOUTH WING (u = 0 .. WALL_T, v = WALL_T .. V_SOUTH_N)
    ws_openings = []
    for bc in WEST_STD_BAYS:
        ws_openings.extend([
            (bc - hw + 0.04, bc + hw - 0.04, WIN_B_Z[0], WIN_B_Z[1]),
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    ws_openings.append((WEST_STAIR_BAY - 0.98, WEST_STAIR_BAY + 0.98, 0.08, 7.72))
    ws_openings.append((WEST_STAIR_BAY - hw, WEST_STAIR_BAY + hw, WIN_F3_Z[0], WIN_F3_Z[1]))

    build_punched_wall(pb_shell, "v", WALL_T + 0.004, V_SOUTH_N - 0.004, 0.0, WALL_T, 0.0, 11.55, ws_openings, "brick")
    build_punched_wall(pb_shell, "v", WALL_T + 0.035, V_SOUTH_N - WALL_T - 0.035, WALL_T + 0.010, WALL_T + 0.030, Z_F1 + 0.006, 11.08, _pad_openings(ws_openings), "plaster")
    add_horizontal_bands(pb_trim, "W_south", 0.0, V_SOUTH_N, skip_water=(WEST_STAIR_BAY - 1.30, WEST_STAIR_BAY + 1.30), is_main_wing=True)
    for idx, bc in enumerate(WEST_STD_BAYS):
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "W_south", bc, True, True, idx + 2)
    add_stairwell_entrance_bay(pb_trim, pb_frame, pb_glass, "W_south", WEST_STAIR_BAY)

    # 5. NORTH FACADE OF SOUTH WING (inner L face: v = V_SOUTH_N - WALL_T .. V_SOUTH_N, u = WALL_T .. U_CROOK_W)
    ns_openings = []
    for bc in INNER_SOUTH_N_BAYS:
        ns_openings.extend([
            (bc - hw + 0.04, bc + hw - 0.04, WIN_B_Z[0], WIN_B_Z[1]),
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    build_punched_wall(pb_shell, "u", WALL_T + 0.004, U_CROOK_W - 0.004, V_SOUTH_N - WALL_T, V_SOUTH_N, 0.0, 11.55, ns_openings, "brick")
    build_punched_wall(pb_shell, "u", WALL_T + 0.035, U_CROOK_W - 0.035, V_SOUTH_N - WALL_T - 0.030, V_SOUTH_N - WALL_T - 0.010, Z_F1 + 0.006, 11.08, _pad_openings(ns_openings), "plaster")
    # Close Floor 3 upper wall of South Wing above the 2-story Inner Crook roof (u = U_CROOK_W .. U_EAST_W, z = 8.45 .. 11.55)
    ns_f3_openings = [(bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]) for bc in (25.10, 28.20, 31.50, 34.80)]
    build_punched_wall(pb_shell, "u", U_CROOK_W, U_EAST_W - 0.004, V_SOUTH_N - WALL_T, V_SOUTH_N, Z_CROOK_ROOF - 0.30, 11.55, ns_f3_openings, "brick")
    build_punched_wall(pb_shell, "u", U_CROOK_W + 0.035, U_EAST_W - 0.035, V_SOUTH_N - WALL_T - 0.030, V_SOUTH_N - WALL_T - 0.010, Z_F3 + 0.006, 11.08, _pad_openings(ns_f3_openings), "plaster")
    add_horizontal_bands(pb_trim, "N_south", 0.0, U_CROOK_W - 0.02, is_main_wing=True, ext_s0=0.06, ext_s1=0.0)
    # Cornice continues cleanly into inner L-corner under mansard roof
    _place_wall_box(pb_trim, "N_south", U_CROOK_W, U_EAST_W - 0.02, 0.004, 0.364, 11.20, 11.556, "limestone")
    for idx, bc in enumerate(INNER_SOUTH_N_BAYS):
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "N_south", bc, True, True, idx)
    for idx, bc in enumerate((25.10, 28.20, 31.50, 34.80)):
        z3b, z3t = WIN_F3_Z[0] - 0.14, WIN_F3_Z[1] + 0.14
        _place_wall_box(pb_trim, "N_south", bc - hw - 0.15, bc + hw + 0.15, -0.17, 0.082, z3b, WIN_F3_Z[0] - 0.004, "limestone")
        _place_wall_box(pb_trim, "N_south", bc - hw - 0.15, bc + hw + 0.15, -0.17, 0.082, WIN_F3_Z[1] + 0.004, z3t, "limestone")
        _place_wall_box(pb_trim, "N_south", bc - hw - 0.146, bc - hw - 0.004, -0.16, 0.072, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        _place_wall_box(pb_trim, "N_south", bc + hw + 0.004, bc + hw + 0.146, -0.16, 0.072, WIN_F3_Z[0], WIN_F3_Z[1], "limestone")
        add_aluminum_window(pb_frame, pb_glass, "N_south", bc, WIN_W, WIN_F3_Z[0], WIN_F3_Z[1], hopper_h=0.45, add_blinds=False)

    # 6. INNER WEST WALL OF EAST WING ABOVE INNER CROOK (u = U_EAST_W .. U_EAST_W + WALL_T, v = V_SOUTH_N .. V_ANNEX_S, z = 8.45 .. 11.55)
    pb_shell.box(U_EAST_W, U_EAST_W + WALL_T, V_SOUTH_N + 0.004, V_ANNEX_S - 0.004, Z_CROOK_ROOF - 0.30, 11.55, "brick")
    pb_shell.box(U_EAST_W + WALL_T + 0.010, U_EAST_W + WALL_T + 0.030, V_SOUTH_N + 0.035, V_ANNEX_S - 0.035, Z_F3 + 0.004, 11.10, "plaster")
    pb_trim.box(U_EAST_W - 0.364, U_EAST_W - 0.004, V_SOUTH_N + 0.02, V_ANNEX_S - 0.02, 11.20, 11.556, "limestone")

    # 7. WEST ANNEX WING (u = U_ANNEX_W .. U_EAST_W, v = V_ANNEX_S .. V_ANNEX_N, z = 0 .. Z_ANNEX_ROOF)
    an_openings = []
    for bc in ANNEX_NORTH_BAYS:
        an_openings.extend([
            (bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]),
            (bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]),
        ])
    build_punched_wall(pb_shell, "u", U_ANNEX_W + 0.004, U_EAST_W - 0.004, V_ANNEX_N - WALL_T, V_ANNEX_N, 0.0, Z_ANNEX_ROOF, an_openings, "brick")
    build_punched_wall(pb_shell, "u", U_ANNEX_W + WALL_T + 0.035, U_EAST_W - 0.035, V_ANNEX_N - WALL_T - 0.030, V_ANNEX_N - WALL_T - 0.010, Z_F1 + 0.006, 11.08, _pad_openings(an_openings), "plaster")
    add_horizontal_bands(pb_trim, "N_annex", U_ANNEX_W, U_EAST_W - 0.02, is_main_wing=False, ext_s0=0.06, ext_s1=0.0)
    for idx, bc in enumerate(ANNEX_NORTH_BAYS):
        add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "N_annex", bc, has_basement=False, has_f3=True, idx=idx)

    # 7b. East Return of West Annex (u = U_EAST_W - WALL_T .. U_EAST_W, v = V_EAST_N .. V_ANNEX_N) — flush clean join!
    pb_shell.box(U_EAST_W - WALL_T, U_EAST_W, V_EAST_N + 0.004, V_ANNEX_N - WALL_T - 0.004, 0.0, Z_ANNEX_ROOF, "brick")
    pb_trim.box(U_EAST_W + 0.004, U_EAST_W + 0.084, V_EAST_N + 0.06, V_ANNEX_N - 0.02, 0.96, 1.18, "limestone")
    pb_trim.box(U_EAST_W + 0.004, U_EAST_W + 0.104, V_EAST_N + 0.06, V_ANNEX_N - 0.02, 8.12, 8.24, "limestone")
    pb_trim.box(U_EAST_W + 0.004, U_EAST_W + 0.134, V_EAST_N + 0.06, V_ANNEX_N - 0.02, 8.32, 8.46, "limestone")
    pb_trim.box(U_EAST_W - 0.35, U_EAST_W + 0.124, V_EAST_N + 0.06, V_ANNEX_N - 0.02, Z_ANNEX_ROOF + 0.004, Z_ANNEX_ROOF + 0.14, "limestone")

    # 7c. West Wall of West Annex (u = U_ANNEX_W .. U_ANNEX_W + WALL_T, v = V_ANNEX_S .. V_ANNEX_N)
    aw_openings = []
    aw_openings.append((36.20, 39.20, 1.15, 3.75))
    aw_openings.append((40.20, 41.30, 1.15, 3.30))
    for bc in ANNEX_WEST_BAYS:
        if not (35.0 <= bc <= 41.5):
            aw_openings.append((bc - hw, bc + hw, WIN_F1_Z[0], WIN_F2_Z[1]))
        else:
            aw_openings.append((bc - hw, bc + hw, WIN_F2_Z[0], WIN_F2_Z[1]))
        aw_openings.append((bc - hw, bc + hw, WIN_F3_Z[0], WIN_F3_Z[1]))

    build_punched_wall(pb_shell, "v", V_ANNEX_S + 0.004, V_ANNEX_N - 0.004, U_ANNEX_W, U_ANNEX_W + WALL_T, 0.0, Z_ANNEX_ROOF, aw_openings, "brick")
    build_punched_wall(pb_shell, "v", V_ANNEX_S + WALL_T + 0.035, V_ANNEX_N - WALL_T - 0.035, U_ANNEX_W + WALL_T + 0.010, U_ANNEX_W + WALL_T + 0.030, Z_F1 + 0.006, 11.08, _pad_openings(aw_openings), "plaster")
    # Stop west annex bands cleanly at V_ANNEX_S + 0.02 (ext_s0=0.0) so ZERO floating trim tab sticks past inner jog!
    add_horizontal_bands(pb_trim, "W_annex", V_ANNEX_S + 0.02, V_ANNEX_N, skip_water=(35.2, 42.4), is_main_wing=False, ext_s0=0.0, ext_s1=0.06)

    for idx, bc in enumerate(ANNEX_WEST_BAYS):
        if not (35.0 <= bc <= 41.5):
            add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "W_annex", bc, has_basement=False, has_f3=True, idx=idx)
        else:
            # Full 4-sided limestone surrounds on Floor 2 & Floor 3 windows above loading dock (proud of brick d=+0.005..+0.084!)
            fw = 0.15
            for (za, zb) in (WIN_F2_Z, WIN_F3_Z):
                _place_wall_box(pb_trim, "W_annex", bc - hw - fw, bc + hw + fw, 0.005, 0.084, za - 0.14, za - 0.005, "limestone")
                _place_wall_box(pb_trim, "W_annex", bc - hw - fw, bc + hw + fw, 0.005, 0.084, zb + 0.005, zb + 0.14, "limestone")
                _place_wall_box(pb_trim, "W_annex", bc - hw - fw + 0.005, bc - hw - 0.005, 0.005, 0.074, za, zb, "limestone")
                _place_wall_box(pb_trim, "W_annex", bc + hw + 0.005, bc + hw + fw - 0.005, 0.005, 0.074, za, zb, "limestone")
                add_aluminum_window(pb_frame, pb_glass, "W_annex", bc, WIN_W, za, zb, hopper_h=0.48, add_blinds=True)

    # Back Loading Dock platform, concrete stairs, overhead sectional roll-up door, canopy & bollards
    pb_trim.box(U_ANNEX_W - 2.20, U_ANNEX_W - 0.006, 35.40, 42.20, 0.006, 1.12, "concrete")
    pb_frame.box(U_ANNEX_W - 2.35, U_ANNEX_W - 0.005, 35.50, 42.10, 3.92, 4.10, "dark_metal")
    pb_frame.box(U_ANNEX_W + 0.12, U_ANNEX_W + 0.24, 36.20, 39.20, 1.15, 3.75, "hvac")
    for k in range(5):
        pb_frame.box(U_ANNEX_W + 0.09, U_ANNEX_W + 0.116, 36.25, 39.15, 1.55 + k * 0.45, 1.59 + k * 0.45, "dark_metal")
    pb_frame.box(U_ANNEX_W + 0.14, U_ANNEX_W + 0.24, 40.20, 41.30, 1.15, 3.30, "dark_metal")
    pb_glass.box(U_ANNEX_W + 0.16, U_ANNEX_W + 0.22, 40.55, 40.95, 2.25, 2.95, "glass")
    for k in range(6):
        pb_trim.box(U_ANNEX_W - 2.20, U_ANNEX_W - 0.80, 42.204 + k * 0.30, 42.50 + k * 0.30, 0.00, 1.12 - (k + 1) * 0.18, "concrete")
    for vy in (35.8, 39.5, 41.8):
        pb_frame.box(U_ANNEX_W - 2.34, U_ANNEX_W - 2.21, vy - 0.09, vy + 0.09, 0.00, 1.05, "yellow")

    # 8. INNER L-CROOK ENCLOSING WALLS (v0->v1->v2->v3->v4, z = 0 .. Z_CROOK_ROOF)
    # Full 2-story pale limestone-framed Scholer window bay (replacing the 2 frameless grey squares, EXT-4!)
    crook_bc = 21.55
    crook_openings = [(crook_bc - hw, crook_bc + hw, WIN_F1_Z[0], WIN_F2_Z[1])]
    build_punched_wall(pb_shell, "v", V_SOUTH_N + 0.004, V_CROOK_JOG - 0.004, U_CROOK_W, U_CROOK_W + WALL_T, 0.0, Z_CROOK_ROOF - 0.124, crook_openings, "brick")
    build_punched_wall(pb_shell, "v", V_SOUTH_N + 0.035, V_CROOK_JOG - WALL_T - 0.035, U_CROOK_W + WALL_T + 0.010, U_CROOK_W + WALL_T + 0.030, Z_F1 + 0.006, Z_CROOK_ROOF - 0.45, _pad_openings(crook_openings), "plaster")
    # Matching water table on W_crook + full 2-story Scholer bay (limestone frame, soldier-brick spandrel, louver, 2-pane hoppers, interior plaster reveals!)
    _place_wall_box(pb_trim, "W_crook", V_SOUTH_N + 0.02, V_CROOK_JOG - 0.02, 0.004, 0.084, 0.96, 1.18, "limestone")
    add_standard_scholer_bay(pb_trim, pb_shell, pb_frame, pb_glass, "W_crook", crook_bc, has_basement=False, has_f3=False, idx=1)
    # Clean stepped GIS jog walls v1->v2->v3->v4 (NO stubbed floating belt-course tab!)
    pb_shell.box(U_CROOK_W + WALL_T + 0.004, U_CROOK_JOG + WALL_T, V_CROOK_JOG - WALL_T, V_CROOK_JOG, 0.0, Z_CROOK_ROOF - 0.12, "brick")
    pb_shell.box(U_CROOK_JOG, U_CROOK_JOG + WALL_T, V_CROOK_JOG + 0.004, V_ANNEX_S - 0.004, 0.0, Z_CROOK_ROOF - 0.12, "brick")
    pb_shell.box(U_CROOK_JOG + WALL_T + 0.004, U_ANNEX_W - 0.004, V_ANNEX_S - WALL_T, V_ANNEX_S, 0.0, Z_CROOK_ROOF - 0.12, "brick")
    # South wall of West Annex above the 2-story Inner Crook roof (z = 8.20 .. Z_ANNEX_ROOF)
    pb_shell.box(U_ANNEX_W + WALL_T + 0.004, U_EAST_W - 0.004, V_ANNEX_S, V_ANNEX_S + WALL_T, Z_CROOK_ROOF - 0.25, Z_ANNEX_ROOF, "brick")
    pb_shell.box(U_ANNEX_W + WALL_T + 0.035, U_EAST_W - 0.035, V_ANNEX_S + WALL_T + 0.010, V_ANNEX_S + WALL_T + 0.030, Z_F3 + 0.004, 11.10, "plaster")


# ---------------------------------------------------------------------------
# Interior Architectural & Furniture Builders (4 Full Walkable Levels)
# ---------------------------------------------------------------------------
def add_interior_door_wall(
    pb_struct: PartBuilder,
    pb_doors: PartBuilder,
    axis: str,
    s0: float,
    s1: float,
    t_center: float,
    z_floor: float,
    z_ceil: float,
    door_centers: list[float],
    wall_thick: float = 0.16,
    door_w: float = 1.05,
    door_h: float = 2.20,
    open_doors: bool = True,
    swing_dir: int = 1,  # +1 swings toward +perp, -1 swings toward -perp (always INTO room, away from corridor!)
):
    """Build an interior corridor/room partition wall with punched doorways, aluminum door frames,
    mid-century birch wood doors swinging cleanly into rooms, brass handles, and room plaques."""
    t0, t1 = t_center - wall_thick * 0.5, t_center + wall_thick * 0.5
    openings = [(dc - door_w * 0.5, dc + door_w * 0.5, z_floor, z_floor + door_h) for dc in door_centers]
    build_punched_wall(pb_struct, axis, s0, s1, t0, t1, z_floor, z_ceil, openings, "plaster")

    # Dark base cove (cut cleanly around EVERY doorway + offset 6mm off plaster -> ZERO coplanar overlaps & flush thresholds!)
    cove_spans = []
    cur = s0 + 0.006
    for dc in sorted(door_centers):
        da, db = dc - door_w * 0.5 - 0.01, dc + door_w * 0.5 + 0.01
        if da > cur + 0.04:
            cove_spans.append((cur, da))
        cur = max(cur, db)
    if s1 - 0.006 > cur + 0.04:
        cove_spans.append((cur, s1 - 0.006))
    for ca, cb in cove_spans:
        if axis == "u":
            pb_struct.box(ca, cb, t0 - 0.018, t0 - 0.006, z_floor + 0.008, z_floor + 0.12, "dark_metal")
            pb_struct.box(ca, cb, t1 + 0.006, t1 + 0.018, z_floor + 0.008, z_floor + 0.12, "dark_metal")
        else:
            pb_struct.box(t0 - 0.018, t0 - 0.006, ca, cb, z_floor + 0.008, z_floor + 0.12, "dark_metal")
            pb_struct.box(t1 + 0.006, t1 + 0.018, ca, cb, z_floor + 0.008, z_floor + 0.12, "dark_metal")

    # Door frames (strictly >=6mm non-overlapping!), room-inward birch doors, stainless handles & high-contrast plaques
    for dc in door_centers:
        da, db = dc - door_w * 0.5, dc + door_w * 0.5
        if axis == "u":
            pb_doors.box(da + 0.006, da + 0.06, t0 - 0.018, t1 + 0.018, z_floor + 0.010, z_floor + door_h - 0.066, "aluminum")
            pb_doors.box(db - 0.06, db - 0.006, t0 - 0.018, t1 + 0.018, z_floor + 0.010, z_floor + door_h - 0.066, "aluminum")
            pb_doors.box(da + 0.006, db - 0.006, t0 - 0.018, t1 + 0.018, z_floor + door_h - 0.06, z_floor + door_h - 0.006, "aluminum")
            if open_doors:
                ly0, ly1 = (t1 + 0.026, t1 + door_w * 0.85) if swing_dir > 0 else (t0 - door_w * 0.85, t0 - 0.026)
                pb_doors.box(da + 0.066, da + 0.11, ly0, ly1, z_floor + 0.026, z_floor + door_h - 0.068, "birch")
                hy = ly1 - 0.12 if swing_dir > 0 else ly0 + 0.12
                pb_doors.box(da + 0.014, da + 0.058, hy - 0.06, hy + 0.06, z_floor + 0.96, z_floor + 1.02, "stainless")
                pb_doors.box(da + 0.118, da + 0.156, hy - 0.06, hy + 0.06, z_floor + 0.96, z_floor + 1.02, "stainless")
            else:
                pb_doors.box(da + 0.066, db - 0.066, t_center - 0.025, t_center + 0.025, z_floor + 0.026, z_floor + door_h - 0.068, "birch")
            # High-contrast black & gold room plaque on corridor side
            py0, py1 = (t0 - 0.030, t0 - 0.006) if swing_dir > 0 else (t1 + 0.006, t1 + 0.030)
            pb_doors.box(db + 0.14, db + 0.36, py0, py1, z_floor + 1.40, z_floor + 1.56, "sign_black")
            pyg0, pyg1 = (py0 - 0.012, py0 - 0.005) if swing_dir > 0 else (py1 + 0.005, py1 + 0.012)
            pb_doors.box(db + 0.18, db + 0.32, pyg0, pyg1, z_floor + 1.46, z_floor + 1.51, "purdue_gold")
        else:
            pb_doors.box(t0 - 0.018, t1 + 0.018, da + 0.006, da + 0.06, z_floor + 0.010, z_floor + door_h - 0.066, "aluminum")
            pb_doors.box(t0 - 0.018, t1 + 0.018, db - 0.06, db - 0.006, z_floor + 0.010, z_floor + door_h - 0.066, "aluminum")
            pb_doors.box(t0 - 0.018, t1 + 0.018, da + 0.006, db - 0.006, z_floor + door_h - 0.06, z_floor + door_h - 0.006, "aluminum")
            if open_doors:
                lx0, lx1 = (t1 + 0.026, t1 + door_w * 0.85) if swing_dir > 0 else (t0 - door_w * 0.85, t0 - 0.026)
                pb_doors.box(lx0, lx1, da + 0.066, da + 0.11, z_floor + 0.026, z_floor + door_h - 0.068, "birch")
                hx = lx1 - 0.12 if swing_dir > 0 else lx0 + 0.12
                pb_doors.box(hx - 0.06, hx + 0.06, da + 0.014, da + 0.058, z_floor + 0.96, z_floor + 1.02, "stainless")
                pb_doors.box(hx - 0.06, hx + 0.06, da + 0.118, da + 0.156, z_floor + 0.96, z_floor + 1.02, "stainless")
            else:
                pb_doors.box(t_center - 0.025, t_center + 0.025, da + 0.066, db - 0.066, z_floor + 0.026, z_floor + door_h - 0.068, "birch")
            px0, px1 = (t0 - 0.030, t0 - 0.006) if swing_dir > 0 else (t1 + 0.006, t1 + 0.030)
            pb_doors.box(px0, px1, db + 0.14, db + 0.36, z_floor + 1.40, z_floor + 1.56, "sign_black")
            pxg0, pxg1 = (px0 - 0.012, px0 - 0.005) if swing_dir > 0 else (px1 + 0.005, px1 + 0.012)
            pb_doors.box(pxg0, pxg1, db + 0.18, db + 0.32, z_floor + 1.46, z_floor + 1.51, "purdue_gold")


def _add_sloped_rail(pb: PartBuilder, p0: tuple[float, float, float], p1: tuple[float, float, float], r: float, mat_key: str):
    """Build a smooth continuous sloped solid-capped tubular handrail prism between two 3D (u,v,z) points."""
    a = Vector(p0)
    b = Vector(p1)
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0.0))
    if side.length < 1e-5:
        side = Vector((1.0, 0.0, 0.0))
    side = side.normalized() * r
    up = Vector((0.0, 0.0, r))
    pb.quad(tuple(a - side + up), tuple(a + side + up), tuple(b + side + up), tuple(b - side + up), mat_key)
    pb.quad(tuple(a - side - up), tuple(b - side - up), tuple(b + side - up), tuple(a + side - up), mat_key)
    pb.quad(tuple(a - side - up), tuple(a - side + up), tuple(b - side + up), tuple(b - side - up), mat_key)
    pb.quad(tuple(a + side - up), tuple(b + side - up), tuple(b + side + up), tuple(a + side + up), mat_key)
    # Solid end-caps (eliminates open dark tube holes at handrail ends!)
    pb.quad(tuple(a - side - up), tuple(a + side - up), tuple(a + side + up), tuple(a - side + up), mat_key)
    pb.quad(tuple(b - side - up), tuple(b - side + up), tuple(b + side + up), tuple(b + side - up), mat_key)


def add_stairwell_core(
    pb_stairs: PartBuilder,
    pb_struct: PartBuilder,
    u0: float, u1: float,
    v0: float, v1: float,
    orient: str,  # 'E', 'W', 'N'
):
    """Full multi-flight walkable terrazzo & steel stairwell climbing smoothly from grade (0.0m)
    -> F1 (1.152m) -> F2 (4.810m) -> F3 (8.467m) -> Attic (11.515m), with solid sloped soffit
    slabs (ZERO light leaks!), continuous sloped stainless handrails + guardrails on BOTH flights
    and mid-landings, and full-height sealed enclosure walls."""
    pb_stairs.box(u0 + 0.015, u1 - 0.015, v0 + 0.015, v1 - 0.015, 0.014, 0.10, "terrazzo")

    def build_flight(z_a: float, z_b: float, run_dir: int, side_slot: int):
        """Build watertight monolithic-soffit terrazzo stair flight + continuous stainless handrails & wall rails."""
        n_steps = max(6, round((z_b - z_a) / 0.17))
        dz = (z_b - z_a) / n_steps
        if orient in ("E", "W"):
            vc = 0.5 * (v0 + v1)
            va, vb = (v0 + 0.06, vc - 0.08) if side_slot == 0 else (vc + 0.08, v1 - 0.06)
            ua_run, ub_run = u0 + 1.16, u1 - 1.16
            du = (ub_run - ua_run) / n_steps
            # Solid continuous sloped terrazzo waist slab seamlessly meeting landing underside (soff_t = 0.28 -> ZERO dark seam slot!)
            u_start = ua_run if run_dir > 0 else ub_run
            u_end = ub_run if run_dir > 0 else ua_run
            u_ext_a = u_start - 0.025 * run_dir
            u_ext_b = u_end + 0.025 * run_dir
            soff_t = 0.28
            za_bot = max(0.016, z_a - soff_t)
            zb_bot = max(0.016, z_b - soff_t)
            pb_stairs.quad((u_ext_a, va, za_bot), (u_ext_b, va, zb_bot), (u_ext_b, vb, zb_bot), (u_ext_a, vb, za_bot), "terrazzo")
            pb_stairs.quad((u_ext_a, va, za_bot), (u_ext_a, va, z_a + 0.04), (u_ext_b, va, z_b + 0.04), (u_ext_b, va, zb_bot), "terrazzo")
            pb_stairs.quad((u_ext_a, vb, za_bot), (u_ext_b, vb, zb_bot), (u_ext_b, vb, z_b + 0.04), (u_ext_a, vb, z_a + 0.04), "terrazzo")
            for k in range(n_steps):
                if run_dir > 0:
                    sx0, sx1 = ua_run + k * du, ua_run + (k + 1) * du
                else:
                    sx0, sx1 = ub_run - (k + 1) * du, ub_run - k * du
                zs = z_a + (k + 1) * dz
                zb_step = max(0.018, z_a + k * dz - 0.02)
                pb_stairs.box(sx0, sx1 - 0.002, va + 0.006, vb - 0.006, zb_step, zs, "terrazzo")
            # Continuous smooth sloped stainless inner handrail + mid guardrail + wall-mounted handrail with 90-deg wall returns!
            rail_v = vb - 0.05 if side_slot == 0 else va + 0.05
            wall_v = va + 0.06 if side_slot == 0 else vb - 0.06
            wall_edge = v0 + 0.008 if side_slot == 0 else v1 - 0.008
            _add_sloped_rail(pb_stairs, (u_start, rail_v, z_a + 0.94), (u_end, rail_v, z_b + 0.94), 0.022, "stainless")
            _add_sloped_rail(pb_stairs, (u_start, rail_v, z_a + 0.50), (u_end, rail_v, z_b + 0.50), 0.014, "stainless")
            _add_sloped_rail(pb_stairs, (u_start, wall_v, z_a + 0.92), (u_end, wall_v, z_b + 0.92), 0.018, "stainless")
            # Neat 90-degree stainless wall-return elbows at both ends of wall-mounted handrail
            pb_stairs.box(u_start - 0.018, u_start + 0.018, min(wall_v, wall_edge), max(wall_v, wall_edge), z_a + 0.902, z_a + 0.938, "stainless")
            pb_stairs.box(u_end - 0.018, u_end + 0.018, min(wall_v, wall_edge), max(wall_v, wall_edge), z_b + 0.902, z_b + 0.938, "stainless")
            for k in range(0, n_steps + 1, 3):
                t = k / n_steps
                px = u_start + t * (u_end - u_start)
                pz = z_a + t * (z_b - z_a)
                pb_stairs.box(px - 0.016, px + 0.016, rail_v - 0.016, rail_v + 0.016, pz + 0.008, pz + 0.914, "stainless")
        else:
            uc = 0.5 * (u0 + u1)
            ua, ub = (u0 + 0.06, uc - 0.08) if side_slot == 0 else (uc + 0.08, u1 - 0.06)
            va_run, vb_run = v0 + 1.16, v1 - 1.16
            dv = (vb_run - va_run) / n_steps
            v_start = va_run if run_dir > 0 else vb_run
            v_end = vb_run if run_dir > 0 else va_run
            v_ext_a = v_start - 0.025 * run_dir
            v_ext_b = v_end + 0.025 * run_dir
            soff_t = 0.28
            za_bot = max(0.016, z_a - soff_t)
            zb_bot = max(0.016, z_b - soff_t)
            pb_stairs.quad((ua, v_ext_a, za_bot), (ub, v_ext_a, za_bot), (ub, v_ext_b, zb_bot), (ua, v_ext_b, zb_bot), "terrazzo")
            pb_stairs.quad((ua, v_ext_a, za_bot), (ua, v_ext_b, zb_bot), (ua, v_ext_b, z_b + 0.04), (ua, v_ext_a, z_a + 0.04), "terrazzo")
            pb_stairs.quad((ub, v_ext_a, za_bot), (ub, v_ext_a, z_a + 0.04), (ub, v_ext_b, z_b + 0.04), (ub, v_ext_b, zb_bot), "terrazzo")
            for k in range(n_steps):
                if run_dir > 0:
                    sy0, sy1 = va_run + k * dv, va_run + (k + 1) * dv
                else:
                    sy0, sy1 = vb_run - (k + 1) * dv, vb_run - k * dv
                zs = z_a + (k + 1) * dz
                zb_step = max(0.018, z_a + k * dz - 0.02)
                pb_stairs.box(ua + 0.006, ub - 0.006, sy0, sy1 - 0.002, zb_step, zs, "terrazzo")
            rail_u = ub - 0.05 if side_slot == 0 else ua + 0.05
            wall_u = ua + 0.06 if side_slot == 0 else ub - 0.06
            wall_edge = u0 + 0.008 if side_slot == 0 else u1 - 0.008
            _add_sloped_rail(pb_stairs, (rail_u, v_start, z_a + 0.94), (rail_u, v_end, z_b + 0.94), 0.022, "stainless")
            _add_sloped_rail(pb_stairs, (rail_u, v_start, z_a + 0.50), (rail_u, v_end, z_b + 0.50), 0.014, "stainless")
            _add_sloped_rail(pb_stairs, (wall_u, v_start, z_a + 0.92), (wall_u, v_end, z_b + 0.92), 0.018, "stainless")
            pb_stairs.box(min(wall_u, wall_edge), max(wall_u, wall_edge), v_start - 0.018, v_start + 0.018, z_a + 0.902, z_a + 0.938, "stainless")
            pb_stairs.box(min(wall_u, wall_edge), max(wall_u, wall_edge), v_end - 0.018, v_end + 0.018, z_b + 0.902, z_b + 0.938, "stainless")
            for k in range(0, n_steps + 1, 3):
                t = k / n_steps
                py = v_start + t * (v_end - v_start)
                pz = z_a + t * (z_b - z_a)
                pb_stairs.box(rail_u - 0.016, rail_u + 0.016, py - 0.016, py + 0.016, pz + 0.008, pz + 0.914, "stainless")

    def build_landing(z_top: float, end_side: int):
        # Match landing depth (0.28m) to sloped waist soffit (0.28m) -> ZERO dark horizontal gap along upper soffit edge!
        if orient in ("E", "W"):
            la, lb = (u0 + 0.018, u0 + 1.168) if end_side == 0 else (u1 - 1.168, u1 - 0.018)
            pb_stairs.box(la, lb, v0 + 0.018, v1 - 0.018, z_top - 0.28, z_top - 0.006, "terrazzo")
            vc = 0.5 * (v0 + v1)
            gx = lb - 0.04 if end_side == 0 else la + 0.04
            pb_stairs.box(gx - 0.02, gx + 0.02, vc - 0.14, vc + 0.14, z_top + 0.91, z_top + 0.96, "stainless")
            pb_stairs.box(gx - 0.015, gx + 0.015, vc - 0.14, vc + 0.14, z_top + 0.48, z_top + 0.52, "stainless")
        else:
            la, lb = (v0 + 0.018, v0 + 1.168) if end_side == 0 else (v1 - 1.168, v1 - 0.018)
            pb_stairs.box(u0 + 0.018, u1 - 0.018, la, lb, z_top - 0.28, z_top - 0.006, "terrazzo")
            uc = 0.5 * (u0 + u1)
            gy = lb - 0.04 if end_side == 0 else la + 0.04
            pb_stairs.box(uc - 0.14, uc + 0.14, gy - 0.02, gy + 0.02, z_top + 0.91, z_top + 0.96, "stainless")
            pb_stairs.box(uc - 0.14, uc + 0.14, gy - 0.015, gy + 0.015, z_top + 0.48, z_top + 0.52, "stainless")

    if orient == "E":
        build_flight(0.08, Z_F1, -1, 0)
        build_landing(Z_F1, 0)
        for za, zb in ((Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4)):
            zm = 0.5 * (za + zb)
            build_flight(za, zm, +1, 1)
            build_landing(zm, 1)
            build_flight(zm, zb, -1, 0)
            build_landing(zb, 0)
    elif orient == "W":
        build_flight(0.08, Z_F1, +1, 0)
        build_landing(Z_F1, 1)
        for za, zb in ((Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4)):
            zm = 0.5 * (za + zb)
            build_flight(za, zm, -1, 1)
            build_landing(zm, 0)
            build_flight(zm, zb, +1, 0)
            build_landing(zb, 1)
    else:  # 'N'
        build_flight(0.08, Z_F1, -1, 0)
        build_landing(Z_F1, 0)
        for za, zb in ((Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4)):
            zm = 0.5 * (za + zb)
            build_flight(za, zm, +1, 1)
            build_landing(zm, 1)
            build_flight(zm, zb, -1, 0)
            build_landing(zb, 0)


def add_chair(pb: PartBuilder, uc: float, vc: float, z: float, facing: str, seat_mat: str = "fabric_teal"):
    """Refined ergonomic university chair (strictly >=6mm disjoint parts -> ZERO coplanar overlaps!)."""
    for du in (-0.19, 0.19):
        for dv in (-0.19, 0.19):
            pb.box(uc + du - 0.016, uc + du + 0.016, vc + dv - 0.016, vc + dv + 0.016, z + 0.008, z + 0.424, "dark_metal")
    # Under-seat support frame + contoured upholstered seat
    pb.box(uc - 0.21, uc + 0.21, vc - 0.21, vc + 0.21, z + 0.430, z + 0.448, "dark_metal")
    pb.box(uc - 0.23, uc + 0.23, vc - 0.23, vc + 0.23, z + 0.454, z + 0.500, seat_mat)
    # Steel backrest uprights stopping cleanly 6mm below lumbar backrest cushion
    if facing == "N":
        for du in (-0.14, 0.14):
            pb.box(uc + du - 0.014, uc + du + 0.014, vc - 0.23, vc - 0.20, z + 0.506, z + 0.614, "dark_metal")
        pb.box(uc - 0.22, uc + 0.22, vc - 0.24, vc - 0.18, z + 0.620, z + 0.87, seat_mat)
    elif facing == "S":
        for du in (-0.14, 0.14):
            pb.box(uc + du - 0.014, uc + du + 0.014, vc + 0.20, vc + 0.23, z + 0.506, z + 0.614, "dark_metal")
        pb.box(uc - 0.22, uc + 0.22, vc + 0.18, vc + 0.24, z + 0.620, z + 0.87, seat_mat)
    elif facing == "E":
        for dv in (-0.14, 0.14):
            pb.box(uc - 0.23, uc - 0.20, vc + dv - 0.014, vc + dv + 0.014, z + 0.506, z + 0.614, "dark_metal")
        pb.box(uc - 0.24, uc - 0.18, vc - 0.22, vc + 0.22, z + 0.620, z + 0.87, seat_mat)
    else:
        for dv in (-0.14, 0.14):
            pb.box(uc + 0.20, uc + 0.23, vc + dv - 0.014, vc + dv + 0.014, z + 0.506, z + 0.614, "dark_metal")
        pb.box(uc + 0.18, uc + 0.24, vc - 0.22, vc + 0.22, z + 0.620, z + 0.87, seat_mat)


def add_table_or_desk(pb: PartBuilder, u0: float, u1: float, v0: float, v1: float, z: float, h: float = 0.74, top_mat: str = "birch", leg_mat: str = "dark_metal"):
    pb.box(u0, u1, v0, v1, z + h - 0.044, z + h, top_mat)
    for lx in (u0 + 0.06, u1 - 0.06):
        for ly in (v0 + 0.06, v1 - 0.06):
            pb.box(lx - 0.022, lx + 0.022, ly - 0.022, ly + 0.022, z + 0.008, z + h - 0.050, leg_mat)


def add_bookcase(pb: PartBuilder, u0: float, u1: float, v0: float, v1: float, z: float, h: float = 1.95, wood_mat: str = "birch", open_side: str = "E"):
    """Open-front mid-century library bookcase with varied multi-colored book clusters (>=6mm disjoint -> ZERO overlaps!)."""
    book_palette = ["books", "book_navy", "book_green", "book_ochre", "book_cream", "fabric_teal"]
    pb.box(u0, u1, v0, v1, z + 0.008, z + 0.06, wood_mat)
    pb.box(u0, u1, v0, v1, z + h - 0.04, z + h, wood_mat)
    if (u1 - u0) >= (v1 - v0):
        pb.box(u0, u0 + 0.036, v0, v1, z + 0.066, z + h - 0.046, wood_mat)
        pb.box(u1 - 0.036, u1, v0, v1, z + 0.066, z + h - 0.046, wood_mat)
        back_v0, back_v1 = (v1 - 0.026, v1) if open_side == "S" else (v0, v0 + 0.026)
        pb.box(u0 + 0.042, u1 - 0.042, back_v0, back_v1, z + 0.066, z + h - 0.046, wood_mat)
        n_sh = max(2, int(h / 0.36))
        for k in range(1, n_sh):
            zs = z + k * (h / n_sh)
            pb.box(u0 + 0.042, u1 - 0.042, v0 + 0.032, v1 - 0.032, zs, zs + 0.026, wood_mat)
            n_cl = max(3, int((u1 - u0) / 0.32))
            cw = (u1 - u0 - 0.14) / n_cl
            for c in range(n_cl):
                if (c + k) % 7 == 0:
                    continue
                bx0 = u0 + 0.07 + c * cw
                bh = 0.18 + ((c * 7 + k * 3) % 4) * 0.028
                pb.box(bx0 + 0.012, bx0 + cw - 0.022, v0 + 0.055, v1 - 0.055, zs + 0.032, zs + 0.032 + bh, book_palette[(c + k * 2) % len(book_palette)])
    else:
        pb.box(u0, u1, v0, v0 + 0.036, z + 0.066, z + h - 0.046, wood_mat)
        pb.box(u0, u1, v1 - 0.036, v1, z + 0.066, z + h - 0.046, wood_mat)
        back_u0, back_u1 = (u0, u0 + 0.026) if open_side == "E" else (u1 - 0.026, u1)
        pb.box(back_u0, back_u1, v0 + 0.042, v1 - 0.042, z + 0.066, z + h - 0.046, wood_mat)
        n_div = max(1, int((v1 - v0) / 1.4))
        for d in range(1, n_div):
            vy = v0 + d * (v1 - v0) / n_div
            pb.box(u0 + 0.032, u1 - 0.008, vy - 0.018, vy + 0.018, z + 0.066, z + h - 0.046, wood_mat)
        n_sh = max(2, int(h / 0.36))
        for k in range(1, n_sh):
            zs = z + k * (h / n_sh)
            pb.box(u0 + 0.032, u1 - 0.008, v0 + 0.042, v1 - 0.042, zs, zs + 0.026, wood_mat)
            n_cl = max(4, int((v1 - v0) / 0.34))
            cw = (v1 - v0 - 0.14) / n_cl
            for c in range(n_cl):
                if (c + k) % 6 == 0:
                    continue
                by0 = v0 + 0.07 + c * cw
                bh = 0.17 + ((c * 5 + k * 3) % 4) * 0.028
                pb.box(u0 + 0.055, u1 - 0.055, by0 + 0.012, by0 + cw - 0.025, zs + 0.032, zs + 0.032 + bh, book_palette[(c + k * 2) % len(book_palette)])


def add_sculpted_planter(pb: PartBuilder, uc: float, vc: float, z: float):
    """Lush architectural indoor planter with tapered walnut pot, dark soil & 2-tier 18-frond curved palm/ficus foliage."""
    pb.box(uc - 0.28, uc + 0.28, vc - 0.28, vc + 0.28, z + 0.008, z + 0.56, "walnut")
    pb.box(uc - 0.32, uc + 0.32, vc - 0.32, vc + 0.32, z + 0.566, z + 0.62, "walnut")
    pb.box(uc - 0.26, uc + 0.26, vc - 0.26, vc + 0.26, z + 0.58, z + 0.612, "soil")
    # 3 slender wooden stems + lush 2-tier arching palm/ficus frond canopy!
    for s_idx, (du, dv, sh) in enumerate([(0.0, 0.0, 1.44), (-0.08, 0.06, 1.18), (0.08, -0.06, 1.06)]):
        pb.box(uc + du - 0.016, uc + du + 0.016, vc + dv - 0.016, vc + dv + 0.016, z + 0.618, z + sh, "walnut")
        for tier_z, tier_r, n_fr in ((0.0, 0.44 - s_idx * 0.04, 6), (-0.22, 0.36 - s_idx * 0.03, 5)):
            for f_idx in range(n_fr):
                ang = math.radians(f_idx * (360.0 / n_fr) + s_idx * 28.0 + tier_z * 90.0)
                ca, sa = math.cos(ang), math.sin(ang)
                pa, pb_perp = -sa * 0.095, ca * 0.095
                r1, r2 = 0.035, tier_r
                z_base = z + sh + tier_z - 0.06
                z_mid = z + sh + tier_z + 0.16
                z_tip = z + sh + tier_z - 0.02
                p0 = (uc + du + ca * r1 - pa * 0.45, vc + dv + sa * r1 - pb_perp * 0.45, z_base)
                p1 = (uc + du + ca * r1 + pa * 0.45, vc + dv + sa * r1 + pb_perp * 0.45, z_base)
                p2 = (uc + du + ca * (r2 * 0.58) + pa, vc + dv + sa * (r2 * 0.58) + pb_perp, z_mid)
                p3 = (uc + du + ca * (r2 * 0.58) - pa, vc + dv + sa * (r2 * 0.58) - pb_perp, z_mid)
                p4 = (uc + du + ca * r2 + pa * 0.22, vc + dv + sa * r2 + pb_perp * 0.22, z_tip)
                p5 = (uc + du + ca * r2 - pa * 0.22, vc + dv + sa * r2 - pb_perp * 0.22, z_tip)
                pb.quad(p0, p1, p2, p3, "foliage")
                pb.quad(p3, p2, p4, p5, "foliage")


def add_office_set(pb: PartBuilder, u0: float, u1: float, v0: float, v1: float, z: float, desk_side: str = "S"):
    """Furnish a complete professor/admin office cleanly inside bounds without touching exterior window."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    if desk_side in ("S", "N"):
        add_table_or_desk(pb, uc - 0.80, uc + 0.80, vc - 0.40, vc + 0.40, z, 0.75, "birch")
        pb.box(uc - 0.28, uc + 0.28, vc - 0.10, vc - 0.04, z + 0.78, z + 1.15, "sign_black")
        pb.box(uc - 0.10, uc + 0.10, vc - 0.12, vc + 0.02, z + 0.75, z + 0.79, "dark_metal")
        add_chair(pb, uc, vc - 0.68 if desk_side == "S" else vc + 0.68, z, "N" if desk_side == "S" else "S", "fabric_teal")
        add_chair(pb, uc - 0.45, vc + 0.85 if desk_side == "S" else vc - 0.85, z, "S" if desk_side == "S" else "N", "fabric_gold")
        add_bookcase(pb, u0 + 0.18, u0 + 0.54, vc - 0.90, vc + 0.90, z, 1.95, "birch", open_side="E")
    else:
        add_table_or_desk(pb, uc - 0.40, uc + 0.40, vc - 0.80, vc + 0.80, z, 0.75, "birch")
        pb.box(uc - 0.08, uc - 0.02, vc - 0.28, vc + 0.28, z + 0.78, z + 1.15, "sign_black")
        add_chair(pb, uc + 0.68 if desk_side == "E" else uc - 0.68, vc, z, "W" if desk_side == "E" else "E", "fabric_teal")
        add_bookcase(pb, uc - 0.85, uc + 0.85, v0 + 0.18, v0 + 0.52, z, 1.95, "birch", open_side="N")


def add_restroom_suite(pb_struct: PartBuilder, pb_furn: PartBuilder, u0: float, u1: float, v0: float, v1: float, z: float, z_ceil: float):
    """Furnish an institutional restroom suite with tiled stalls, vanity counter, sinks, and mirror."""
    # Vanity counter along east wall (>=6mm disjoint top vs base -> ZERO limestone/birch overlap!)
    pb_furn.box(u1 - 0.65, u1 - 0.08, v0 + 0.40, v1 - 0.40, z + 0.786, z + 0.86, "limestone")
    pb_furn.box(u1 - 0.58, u1 - 0.12, v0 + 0.45, v1 - 0.45, z + 0.008, z + 0.778, "birch")
    pb_furn.box(u1 - 0.10, u1 - 0.06, v0 + 0.50, v1 - 0.50, z + 1.02, z + 1.92, "stainless")
    # 3 toilet stalls along west wall
    st_n = 3
    dv = (v1 - v0 - 0.80) / st_n
    for k in range(st_n):
        vy = v0 + 0.40 + k * dv
        pb_furn.box(u0 + 0.08, u0 + 1.45, vy, vy + 0.04, z + 0.25, z + 1.92, "hvac")
        pb_furn.box(u0 + 1.42, u0 + 1.46, vy + 0.05, vy + dv - 0.06, z + 0.25, z + 1.92, "hvac")
        pb_furn.box(u0 + 0.14, u0 + 0.62, vy + dv * 0.35, vy + dv * 0.65, z + 0.010, z + 0.44, "whiteboard")


def add_corridor_life_safety(pb_exhib: PartBuilder, z_floor: float, z_ceil: float):
    """Add authentic Purdue corridor life-safety & wayfinding fixtures: glowing green EXIT signs,
    red fire alarm pull stations near stairwells, and stainless wall-mounted drinking fountains."""
    # Ceiling-hung glowing green EXIT signs near all 3 stairwells & lobby T-junction
    for (eu, ev) in ((5.4, 9.9), (49.8, 9.9), (36.2, 9.9), (46.8, 12.6), (46.8, 49.4)):
        pb_exhib.box(eu - 0.22, eu + 0.22, ev - 0.04, ev + 0.04, z_ceil - 0.24, z_ceil - 0.04, "sign_black")
        pb_exhib.box(eu - 0.18, eu + 0.18, ev - 0.048, ev + 0.048, z_ceil - 0.21, z_ceil - 0.07, "exit_sign")
    # Red fire alarm pull stations adjacent to stairwell corridor doors
    for (fu, fv) in ((4.75, 8.50), (50.85, 8.50), (45.50, 50.30)):
        pb_exhib.box(fu - 0.06, fu + 0.06, fv - 0.03, fv + 0.03, z_floor + 1.15, z_floor + 1.32, "fire_red")
    # Stainless drinking fountain alcove on South wing corridor north wall (u = 29.8, v = 11.20)
    pb_exhib.box(29.40, 30.20, 11.00, 11.30, z_floor + 0.72, z_floor + 1.05, "stainless")
    pb_exhib.box(29.50, 30.10, 11.25, 11.30, z_floor + 1.05, z_floor + 1.35, "stainless")


def build_floor_slab_with_cutouts(
    pb: PartBuilder,
    z_top: float,
    floor_mat_main: str,
    include_annex: bool = True,
    include_crook: bool = True,
):
    """Build strictly DISJOINT interior floor slabs inset cleanly inside plaster linings (WALL_T + 0.036)
    with clean rectangular cutouts for all 3 stairwells and central elevator shaft (ZERO coplanar overlaps!)."""
    z0 = z_top - SLAB_T
    ins = WALL_T + 0.036
    cutouts = [
        (0.42, 4.40, 8.35, 11.45),
        (51.20, 55.41, 8.35, 11.45),
        (45.25, 48.35, 50.80, 54.87),
        (38.50, 41.40, 12.10, 15.00),
    ]

    def add_slab_rect(ua, ub, va, vb, mat_k):
        u_cuts = sorted({ua, ub} | {max(ua, min(ub, x)) for c in cutouts for x in (c[0], c[1])})
        v_cuts = sorted({va, vb} | {max(va, min(vb, y)) for c in cutouts for y in (c[2], c[3])})
        for i in range(len(u_cuts) - 1):
            sa, sb = u_cuts[i], u_cuts[i + 1]
            if sb - sa < 1e-3:
                continue
            sc = 0.5 * (sa + sb)
            for j in range(len(v_cuts) - 1):
                ta, tb = v_cuts[j], v_cuts[j + 1]
                if tb - ta < 1e-3:
                    continue
                tc = 0.5 * (ta + tb)
                if any(c[0] < sc < c[1] and c[2] < tc < c[3] for c in cutouts):
                    continue
                pb.box(sa + 0.002, sb - 0.002, ta + 0.002, tb - 0.002, z0, z_top, mat_k)

    # Strictly disjoint wing plates!
    add_slab_rect(ins, U_MAX - ins, ins, V_SOUTH_N - ins, floor_mat_main)
    add_slab_rect(U_EAST_W + ins, U_MAX - ins, V_SOUTH_N - ins + 0.004, V_EAST_N - ins, floor_mat_main)
    if include_annex:
        add_slab_rect(U_ANNEX_W + ins, U_EAST_W + ins - 0.006, V_ANNEX_S + ins, V_ANNEX_N - ins, floor_mat_main)
    if include_crook:
        add_slab_rect(U_CROOK_W + ins, U_EAST_W + ins - 0.006, V_SOUTH_N - ins + 0.006, V_CROOK_JOG - ins, floor_mat_main)
        add_slab_rect(U_CROOK_JOG + ins, U_EAST_W + ins - 0.006, V_CROOK_JOG - ins + 0.006, V_ANNEX_S - ins, floor_mat_main)


def add_ceiling_and_lights(pb_ceil: PartBuilder, z_ceil: float, include_annex: bool = True, include_crook: bool = True):
    """Strictly disjoint 2x4 acoustic drop ceiling grid (inset 8mm further than floor slabs -> ZERO ceiling/slab edge coplanar pairs!)
    + bright recessed LED troffers covering EVERY room (strictly clear of Metabolic Kitchen hoods on F1!) + circular HVAC diffusers."""
    ins = WALL_T + 0.046
    cutouts = [
        (0.41, 4.41, 8.19, 11.61),
        (51.19, 55.42, 8.19, 11.61),
        (45.09, 48.51, 50.79, 54.88),
        (38.49, 41.41, 12.09, 15.01),
    ]

    def add_ceil_rect(ua, ub, va, vb):
        u_cuts = sorted({ua, ub} | {max(ua, min(ub, x)) for c in cutouts for x in (c[0], c[1])})
        v_cuts = sorted({va, vb} | {max(va, min(vb, y)) for c in cutouts for y in (c[2], c[3])})
        for i in range(len(u_cuts) - 1):
            sa, sb = u_cuts[i], u_cuts[i + 1]
            if sb - sa < 1e-3:
                continue
            sc = 0.5 * (sa + sb)
            for j in range(len(v_cuts) - 1):
                ta, tb = v_cuts[j], v_cuts[j + 1]
                if tb - ta < 1e-3:
                    continue
                tc = 0.5 * (ta + tb)
                if any(c[0] < sc < c[1] and c[2] < tc < c[3] for c in cutouts):
                    continue
                pb_ceil.box(sa + 0.002, sb - 0.002, ta + 0.002, tb - 0.002, z_ceil, z_ceil + 0.05, "ceiling")

    add_ceil_rect(ins, U_MAX - ins, ins, V_SOUTH_N - ins)
    add_ceil_rect(U_EAST_W + ins, U_MAX - ins, V_SOUTH_N - ins + 0.004, V_EAST_N - ins)
    if include_annex:
        add_ceil_rect(U_ANNEX_W + ins, U_EAST_W + ins - 0.004, V_ANNEX_S + ins, V_ANNEX_N - ins)
    if include_crook:
        # Strictly stepped inside GIS jog v1->v2->v3->v4 so ceiling NEVER pokes outside brick walls!
        add_ceil_rect(U_CROOK_W + ins, U_EAST_W + ins - 0.006, V_SOUTH_N - ins + 0.006, V_CROOK_JOG - ins)
        add_ceil_rect(U_CROOK_JOG + ins, U_EAST_W + ins - 0.006, V_CROOK_JOG - ins + 0.006, V_ANNEX_S - ins)

    def add_troffer(uc: float, vc: float, w: float = 1.20, d: float = 0.58):
        # Strictly below z_ceil & below partition wall tops (z_ceil - 0.026 .. z_ceil - 0.010 -> ZERO overlaps!)
        pb_ceil.box(uc - w * 0.5, uc + w * 0.5, vc - d * 0.5, vc + d * 0.5, z_ceil - 0.026, z_ceil - 0.010, "light")

    def add_diffuser(uc: float, vc: float):
        # True circular 12-sided concentric round HVAC ceiling diffuser matching ARCH-1375!
        n_s = 12
        for (r_out, r_in, zd, mk) in ((0.27, 0.18, z_ceil - 0.014, "aluminum"), (0.175, 0.105, z_ceil - 0.026, "dark_metal"), (0.10, 0.001, z_ceil - 0.036, "aluminum")):
            for si in range(n_s):
                a0 = 2.0 * math.pi * si / n_s
                a1 = 2.0 * math.pi * (si + 1) / n_s
                p0 = (uc + r_in * math.cos(a0), vc + r_in * math.sin(a0), zd)
                p1 = (uc + r_out * math.cos(a0), vc + r_out * math.sin(a0), zd)
                p2 = (uc + r_out * math.cos(a1), vc + r_out * math.sin(a1), zd)
                p3 = (uc + r_in * math.cos(a1), vc + r_in * math.sin(a1), zd)
                pb_ceil.quad(p0, p3, p2, p1, mk)

    # Dense, even native ceiling troffer grid across EVERY room (incl. SW/NW corners & twin rows in classrooms!)
    # South wing E-W corridor
    for ux in range(6, 51, 4):
        add_troffer(ux, 9.90, 1.20, 0.58)
    # South wing south rooms (twin rows at v=2.65 & v=6.15 so classroom projector at v=4.3 NEVER clips a light!)
    for ux in (2.5, 6.8, 9.8, 13.5, 16.0, 20.5, 24.5, 28.0, 32.5, 36.2, 39.8, 45.2, 52.0):
        add_troffer(ux, 2.65, 1.25, 0.58)
        add_troffer(ux, 6.15, 1.25, 0.58)
        if ux in (13.5, 20.5, 28.0, 36.2):
            add_diffuser(ux, 4.40)
    # South wing north rooms (including NW corner u=2.5!)
    for ux in (2.5, 7.6, 14.2, 20.4, 26.8, 33.8):
        add_troffer(ux, 14.80, 1.25, 0.58)
        if ux in (14.2, 26.8):
            add_diffuser(ux, 16.20)
    # East wing N-S corridor, east rooms & west rooms
    for vy in range(14, 51, 4):
        add_troffer(46.80, vy, 0.58, 1.20)
        add_troffer(51.80, vy, 0.58, 1.25)
        add_troffer(41.80, vy, 0.58, 1.25)
    # West annex rooms & cross-corridor (on F1, place Metabolic Kitchen troffers & diffuser strictly in OPEN AISLES clear of BOTH range hoods!)
    if include_annex:
        if abs(z_ceil - CEIL_F1) < 0.1:
            # Metabolic Kitchen (v = 26.9..37.9): hoods occupy v = 29.22..30.38 & 33.02..34.18 -> place 9 troffers strictly in open aisles!
            for vy in (27.95, 31.70, 35.85):
                for ux in (27.6, 31.5, 35.4):
                    add_troffer(ux, vy, 1.25, 0.58)
            add_diffuser(33.4, 31.70)  # Cleanly centered in open center aisle between both range hoods!
            # Cross-corridor & North Annex Anthropology labs (v >= 39.3)
            for vy in (39.3, 44.5, 49.5, 54.5):
                add_troffer(29.2, vy, 1.25, 0.58)
                add_troffer(34.6, vy, 1.25, 0.58)
                if vy == 44.5:
                    add_diffuser(31.8, vy)
        else:
            for vy in (29.5, 34.0, 39.3, 44.5, 49.5, 54.5):
                add_troffer(29.2, vy, 1.25, 0.58)
                add_troffer(34.6, vy, 1.25, 0.58)
                if vy in (29.5, 44.5):
                    add_diffuser(31.8, vy)
    # Inner L-crook rooms (F1 & F2)
    if include_crook:
        for (ux, vy) in ((28.0, 21.8), (34.5, 21.8), (31.5, 25.0)):
            add_troffer(ux, vy, 1.25, 0.58)


def build_interior(
    pb_struct: PartBuilder,
    pb_stairs: PartBuilder,
    pb_doors: PartBuilder,
    pb_ceil: PartBuilder,
    pb_furn: PartBuilder,
    pb_exhib: PartBuilder,
    pb_glass: PartBuilder,
):
    """Build complete, richly furnished, walkable multi-floor Stone Hall interior (F1, F2, F3, Attic)
    with ALL room partitions strictly pier-aligned to zero window intersections."""

    # -----------------------------------------------------------------------
    # 0. Structural Slabs, Ceilings, 3 Stairwells, & Central Elevator Shaft
    # -----------------------------------------------------------------------
    # Ground floor solid foundation pad under building footprint (inset 12mm further than floor slabs -> ZERO concrete/terrazzo edge pairs!)
    ins_f = WALL_T + 0.050
    pb_struct.box(ins_f, U_MAX - ins_f, ins_f, V_SOUTH_N - ins_f, 0.008, 0.12, "concrete")
    pb_struct.box(U_EAST_W + ins_f, U_MAX - ins_f, V_SOUTH_N - ins_f + 0.006, V_EAST_N - ins_f, 0.008, 0.12, "concrete")
    pb_struct.box(U_ANNEX_W + ins_f, U_EAST_W + ins_f - 0.006, V_ANNEX_S + ins_f, V_ANNEX_N - ins_f, 0.008, 0.12, "concrete")

    build_floor_slab_with_cutouts(pb_struct, Z_F1, "terrazzo", include_annex=True, include_crook=True)
    build_floor_slab_with_cutouts(pb_struct, Z_F2, "vct", include_annex=True, include_crook=True)
    build_floor_slab_with_cutouts(pb_struct, Z_F3, "vct", include_annex=True, include_crook=False)
    build_floor_slab_with_cutouts(pb_struct, Z_F4, "concrete", include_annex=False, include_crook=False)

    add_ceiling_and_lights(pb_ceil, CEIL_F1, include_annex=True, include_crook=True)
    add_ceiling_and_lights(pb_ceil, CEIL_F2, include_annex=True, include_crook=True)
    add_ceiling_and_lights(pb_ceil, CEIL_F3, include_annex=True, include_crook=False)

    # 3 Full Walkable Multi-Flight Stairwells (East, West, North)
    add_stairwell_core(pb_stairs, pb_struct, 51.20, 55.36, 8.38, 11.42, "E")
    add_stairwell_core(pb_stairs, pb_struct, 0.46, 4.40, 8.38, 11.42, "W")
    add_stairwell_core(pb_stairs, pb_struct, 45.28, 48.32, 50.80, 54.82, "N")

    # Full-height continuous stairwell enclosure side walls (0.12 -> Z_F4 = 11.51m) + clean plaster soffit closures at landing heads!
    pb_struct.box(51.20, 55.36, 8.20, 8.36, 0.124, Z_F4 - 0.01, "plaster")
    pb_struct.box(51.20, 55.36, 11.44, 11.60, 0.124, Z_F4 - 0.01, "plaster")
    pb_struct.box(0.46, 4.40, 8.20, 8.36, 0.124, Z_F4 - 0.01, "plaster")
    pb_struct.box(0.46, 4.40, 11.44, 11.60, 0.124, Z_F4 - 0.01, "plaster")
    pb_struct.box(45.10, 45.26, 50.80, 54.82, 0.124, Z_F4 - 0.01, "plaster")
    pb_struct.box(48.34, 48.50, 50.80, 54.82, 0.124, Z_F4 - 0.01, "plaster")
    # Crisp painted plaster trim closing the step between corridor drop ceiling and stairwell landing underside (ZERO dark seam!)
    for zc_s, zf_next in ((CEIL_F1, Z_F2), (CEIL_F2, Z_F3), (CEIL_F3, Z_F4)):
        pb_struct.box(51.14, 51.23, 8.366, 11.434, zc_s - 0.01, zf_next - 0.27, "plaster")
        pb_struct.box(4.37, 4.46, 8.366, 11.434, zc_s - 0.01, zf_next - 0.27, "plaster")
        pb_struct.box(45.266, 48.334, 50.74, 50.83, zc_s - 0.01, zf_next - 0.27, "plaster")

    # Central Passenger Elevator Shaft (strictly inset >=8mm from slab cutout edges -> ZERO slab/elevator plaster coplanar pairs!)
    pb_stairs.box(38.510, 38.70, 12.110, 14.990, 0.124, 12.60, "plaster")
    pb_stairs.box(41.20, 41.390, 12.110, 14.990, 0.124, 12.60, "plaster")
    pb_stairs.box(38.706, 41.194, 14.80, 14.990, 0.124, 12.60, "plaster")
    pb_stairs.box(38.75, 41.15, 12.35, 14.76, Z_F1, Z_F1 + 0.08, "terrazzo")
    pb_stairs.box(38.75, 41.15, 14.62, 14.74, Z_F1 + 0.084, Z_F1 + 2.40, "walnut")
    # Refined elevator front fascia with recessed stainless jamb frame, dual doors, illuminated floor indicator & call plate!
    for zf, zc in ((Z_F1, CEIL_F1), (Z_F2, CEIL_F2), (Z_F3, CEIL_F3)):
        pb_stairs.box(38.704, 39.28, 12.10, 12.30, zf + 0.004, zc - 0.004, "limestone")
        pb_stairs.box(40.62, 41.196, 12.10, 12.30, zf + 0.004, zc - 0.004, "limestone")
        pb_stairs.box(39.284, 40.616, 12.10, 12.30, zf + 2.26, zc - 0.004, "limestone")
        # Deep brushed-stainless elevator portal jamb reveal + transom header
        pb_stairs.box(39.284, 39.37, 12.08, 12.32, zf + 0.004, zf + 2.256, "stainless")
        pb_stairs.box(40.53, 40.616, 12.08, 12.32, zf + 0.004, zf + 2.256, "stainless")
        pb_stairs.box(39.374, 40.526, 12.08, 12.32, zf + 2.18, zf + 2.256, "stainless")
        # Recessed brushed-stainless sliding elevator doors + dark center seam
        pb_stairs.box(39.374, 39.935, 12.18, 12.26, zf + 0.004, zf + 2.176, "stainless")
        pb_stairs.box(39.965, 40.526, 12.18, 12.26, zf + 0.004, zf + 2.176, "stainless")
        pb_stairs.box(39.938, 39.962, 12.20, 12.25, zf + 0.004, zf + 2.176, "dark_metal")
        # Hall call button stainless plate + glowing button + overhead floor indicator lantern
        pb_stairs.box(40.72, 40.88, 12.06, 12.096, zf + 1.08, zf + 1.38, "stainless")
        pb_stairs.box(40.78, 40.82, 12.05, 12.06, zf + 1.24, zf + 1.29, "light")
        pb_stairs.box(40.78, 40.82, 12.05, 12.06, zf + 1.15, zf + 1.20, "dark_metal")
        pb_stairs.box(39.65, 40.25, 12.06, 12.096, zf + 2.34, zf + 2.52, "sign_black")
        pb_stairs.box(39.88, 40.02, 12.05, 12.06, zf + 2.39, zf + 2.47, "purdue_gold")

    # =======================================================================
    # FLOOR 1 (Z_F1 = 1.152m): MAIN LOBBY, STON 122 LOUNGE, STON 110 DEAN, PCRC & METABOLIC KITCHEN
    # =======================================================================
    z1 = Z_F1
    add_corridor_life_safety(pb_exhib, z1, CEIL_F1)

    # --- Main South Glazed Vestibule with REAL Inner Double Aluminum-Glass Doors (ARCH-1373, INT-4!) ---
    # Vestibule side limestone piers (matching exterior portal piers) + clean glazed inner vestibule partition at v = 2.60
    pb_struct.box(34.56, 35.04, 0.455, 2.66, z1 + 0.004, CEIL_F1 - 0.004, "limestone")
    pb_struct.box(37.36, 37.84, 0.455, 2.66, z1 + 0.004, CEIL_F1 - 0.004, "limestone")
    # Clean flush painted plaster vestibule ceiling soffit at z1 + 2.95 -> CEIL_F1
    pb_struct.box(35.044, 37.356, 0.455, 2.66, CEIL_F1 - 0.12, CEIL_F1 - 0.004, "plaster")
    # Inner glazed aluminum double-door vestibule frame (v = 2.54 .. 2.64)
    pb_doors.box(35.044, 35.12, 2.54, 2.64, z1 + 0.004, CEIL_F1 - 0.124, "aluminum")
    pb_doors.box(37.28, 37.356, 2.54, 2.64, z1 + 0.004, CEIL_F1 - 0.124, "aluminum")
    pb_doors.box(35.124, 37.276, 2.54, 2.64, z1 + 2.18, z1 + 2.28, "aluminum")  # Transom rail
    pb_doors.box(35.124, 37.276, 2.54, 2.64, CEIL_F1 - 0.19, CEIL_F1 - 0.124, "aluminum")
    pb_doors.box(36.17, 36.23, 2.54, 2.64, z1 + 0.004, z1 + 2.176, "aluminum")  # Center meeting stile
    # Inner aluminum glass door kickplates, top rails & brushed stainless push bars!
    for side in (-1, 1):
        ds0 = 36.20 + (0.035 if side > 0 else -1.07)
        ds1 = 36.20 + (1.07 if side > 0 else -0.035)
        pb_doors.box(ds0, ds1, 2.55, 2.63, z1 + 0.004, z1 + 0.26, "aluminum")
        pb_doors.box(ds0, ds1, 2.55, 2.63, z1 + 2.08, z1 + 2.176, "aluminum")
        pb_doors.box(ds0 + 0.08, ds1 - 0.08, 2.635, 2.68, z1 + 0.96, z1 + 1.02, "stainless")
    pb_glass.box(35.124, 36.166, 2.582, 2.598, z1 + 0.264, z1 + 2.076, "glass")
    pb_glass.box(36.234, 37.276, 2.582, 2.598, z1 + 0.264, z1 + 2.076, "glass")
    pb_glass.box(35.124, 37.276, 2.582, 2.598, z1 + 2.284, CEIL_F1 - 0.194, "glass")
    # Recessed dark charcoal walk-off entry mat in vestibule
    pb_furn.box(35.12, 37.28, 0.55, 2.50, z1 + 0.004, z1 + 0.018, "carpet")

    # Warm Indiana limestone lobby walls, dark walnut trim, Purdue directory, sculpted planters & slatted benches
    pb_struct.box(30.35, 30.51, 0.455, 8.316, z1 + 0.004, CEIL_F1 - 0.004, "limestone")
    pb_struct.box(41.97, 42.13, 0.455, 8.316, z1 + 0.004, CEIL_F1 - 0.004, "limestone")
    pb_struct.box(31.00, 38.496, 11.40, 11.60, z1 + 0.004, CEIL_F1 - 0.004, "limestone")
    pb_exhib.box(31.00, 38.496, 11.34, 11.392, z1 + 0.010, z1 + 0.14, "walnut")
    pb_exhib.box(31.00, 38.496, 11.34, 11.392, z1 + 2.82, z1 + 2.94, "walnut")
    for sy in range(8):
        pb_exhib.box(41.404, 41.49, 12.15 + sy * 0.32, 12.28 + sy * 0.32, z1 + 0.004, CEIL_F1 - 0.004, "walnut")
    for bu in (32.5, 36.2, 39.9):
        pb_exhib.box(bu - 0.015, bu + 0.015, 2.70, 11.30, z1 + 0.002, z1 + 0.008, "purdue_gold")
    for bv in (5.0, 8.2):
        pb_exhib.box(30.60, 41.90, bv - 0.015, bv + 0.015, z1 + 0.002, z1 + 0.008, "purdue_gold")
    pb_exhib.box(33.40, 36.60, 11.30, 11.394, z1 + 1.15, z1 + 2.48, "walnut")
    # Crisp readable packed-PNG directory board ("WINTHROP E. STONE HALL / 1F / 2F / 3F") with exact 0..1 UVs!
    pb_exhib.quad_uv(
        (33.54, 11.288, z1 + 1.24),
        (36.46, 11.288, z1 + 1.24),
        (36.46, 11.288, z1 + 2.39),
        (33.54, 11.288, z1 + 2.39),
        [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        "lobby_dir",
    )
    # Sculpted organic multi-frond indoor planters (replacing Minecraft green cubes, INT-6!)
    add_sculpted_planter(pb_furn, 32.15, 10.75, z1)
    add_sculpted_planter(pb_furn, 37.65, 10.75, z1)
    # Refined slatted walnut mid-century benches with tubular steel legs
    for bx in (32.20, 40.20):
        for s_i in range(5):
            sv = 5.20 + s_i * 0.13
            pb_furn.box(bx - 0.95, bx + 0.95, sv, sv + 0.095, z1 + 0.42, z1 + 0.47, "walnut")
        pb_furn.box(bx - 0.84, bx + 0.84, 5.28, 5.76, z1 + 0.37, z1 + 0.416, "dark_metal")
        for ldx in (-0.78, 0.78):
            for ldv in (5.26, 5.76):
                pb_furn.box(bx + ldx - 0.024, bx + ldx + 0.024, ldv - 0.024, ldv + 0.024, z1 + 0.004, z1 + 0.368, "dark_metal")
    # Display vitrine against west lobby wall
    pb_exhib.box(30.52, 31.15, 5.40, 7.60, z1 + 0.004, z1 + 0.80, "walnut")
    pb_glass.box(30.52, 31.15, 5.40, 7.60, z1 + 0.804, z1 + 2.146, "glass")
    pb_exhib.box(30.52, 31.15, 5.40, 7.60, z1 + 2.15, z1 + 2.28, "walnut")
    pb_exhib.box(30.72, 30.98, 6.25, 6.75, z1 + 0.82, z1 + 1.40, "purdue_gold")

    # --- Floor 1 Corridor Walls ---
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 30.34, 8.40, z1 + 0.004, CEIL_F1 - 0.004, [7.5, 14.5, 22.0, 27.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 42.14, 51.19, 8.40, z1 + 0.004, CEIL_F1 - 0.004, [44.5, 49.0], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 30.99, 11.40, z1 + 0.004, CEIL_F1 - 0.004, [7.5, 15.5, 21.0, 26.5, 29.5], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 11.61, 50.79, 48.20, z1 + 0.004, CEIL_F1 - 0.004, [16.0, 22.0, 28.0, 34.0, 40.5, 46.5], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 15.01, 37.91, 45.40, z1 + 0.004, CEIL_F1 - 0.004, [18.5, 24.0, 29.5, 34.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 40.69, 50.79, 45.40, z1 + 0.004, CEIL_F1 - 0.004, [44.0, 48.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 38.00, z1 + 0.004, CEIL_F1 - 0.004, [30.5, 36.0, 41.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 40.60, z1 + 0.004, CEIL_F1 - 0.004, [30.5, 36.0, 41.5], swing_dir=+1)

    # --- STON 122: Public Student Lounge & Reading Room (u = 11.15 .. 30.35, modeled after ARCH-1375!) ---
    pb_struct.box(11.07, 11.23, 0.455, 8.316, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    # Authentic ARCH-1375 open-cubby birch under-window shelving + dark radiator convector grille base (strictly >=6mm disjoint -> ZERO coplanar pairs!)
    pb_furn.box(11.40, 30.10, 0.468, 0.88, z1 + 0.662, z1 + 0.70, "birch")      # Continuous birch top sill shelf
    pb_furn.box(11.404, 30.096, 0.474, 0.86, z1 + 0.142, z1 + 0.18, "birch")    # Bottom shelf above radiator grille
    pb_furn.box(11.412, 30.088, 0.484, 0.84, z1 + 0.008, z1 + 0.134, "dark_metal")  # Recessed radiator convector louver grille
    pb_furn.box(11.408, 30.092, 0.468, 0.496, z1 + 0.186, z1 + 0.656, "birch")  # Back panel
    for sx_d in range(12, 31, 1):
        pb_furn.box(sx_d - 0.018, sx_d + 0.018, 0.492, 0.86, z1 + 0.184, z1 + 0.656, "birch")  # Open cubby vertical dividers!
        if sx_d % 2 == 0 and sx_d < 30:
            pb_furn.box(sx_d + 0.08, sx_d + 0.72, 0.54, 0.78, z1 + 0.184, z1 + 0.42, "book_navy" if sx_d % 4 == 0 else "books")
    add_bookcase(pb_furn, 11.25, 11.72, 1.40, 7.20, z1, 2.05, "birch", open_side="E")
    # Refined mid-century circulation desk (ARCH-1375: walnut front face + overhanging birch worktop + monitor + book stand)
    pb_furn.box(26.20, 29.00, 5.24, 5.96, z1 + 0.004, z1 + 0.74, "walnut")
    pb_furn.box(26.12, 29.08, 5.18, 6.02, z1 + 0.744, z1 + 0.79, "birch")
    pb_furn.box(26.20, 27.60, 5.20, 5.56, z1 + 0.794, z1 + 1.06, "walnut")
    pb_furn.box(26.16, 27.64, 5.16, 5.60, z1 + 1.064, z1 + 1.10, "birch")
    pb_furn.box(28.00, 28.56, 5.52, 5.58, z1 + 0.82, z1 + 1.18, "sign_black")
    add_chair(pb_furn, 27.60, 6.50, z1, "S", "fabric_teal")
    for tx in (14.2, 18.8, 23.4):
        add_table_or_desk(pb_furn, tx - 1.10, tx + 1.10, 2.40, 3.60, z1, 0.74, "birch")
        add_chair(pb_furn, tx - 0.55, 2.05, z1, "N", "fabric_teal")
        add_chair(pb_furn, tx + 0.55, 2.05, z1, "N", "fabric_teal")
        add_chair(pb_furn, tx - 0.55, 3.95, z1, "S", "fabric_gold")
        add_chair(pb_furn, tx + 0.55, 3.95, z1, "S", "fabric_gold")
    pb_furn.box(13.2, 24.8, 5.10, 7.60, z1 + 0.008, z1 + 0.022, "carpet")
    for lx in (15.4, 20.4):
        add_table_or_desk(pb_furn, lx - 0.65, lx + 0.65, 6.05, 6.75, z1, 0.44, "walnut", "walnut")
        for dx in (-1.05, 1.05):
            ax = lx + dx
            for ldx in (-0.36, 0.36):
                for ldy in (-0.36, 0.36):
                    pb_furn.box(ax + ldx - 0.024, ax + ldx + 0.024, 6.40 + ldy - 0.024, 6.40 + ldy + 0.024, z1 + 0.022, z1 + 0.22, "walnut")
            pb_furn.box(ax - 0.42, ax + 0.42, 5.95, 6.85, z1 + 0.224, z1 + 0.46, "fabric_gold")
            pb_furn.box(ax - 0.42, ax + 0.42, 6.62, 6.85, z1 + 0.464, z1 + 0.90, "fabric_gold")
            pb_furn.box(ax - 0.44, ax - 0.34, 5.98, 6.60, z1 + 0.464, z1 + 0.66, "fabric_gold")
            pb_furn.box(ax + 0.34, ax + 0.44, 5.98, 6.60, z1 + 0.464, z1 + 0.66, "fabric_gold")

    # --- STON 101 / HHS Advising Suite (u = 0.46 .. 11.15, v = 0.46 .. 8.31) ---
    pb_struct.box(4.87, 5.03, 0.455, 8.316, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    add_office_set(pb_furn, 0.46, 4.86, 0.46, 8.30, z1, "S")
    add_office_set(pb_furn, 5.04, 11.06, 0.46, 8.30, z1, "S")

    # --- STON 110: HHS Dean's Suite & Conference Room (SE Corner u = 42.13 .. 55.36, v = 0.46 .. 8.31) ---
    pb_furn.box(42.30, 55.20, 0.60, 8.15, z1 + 0.008, z1 + 0.020, "carpet")
    pb_struct.box(48.77, 48.93, 0.455, 8.316, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    pb_furn.box(43.40, 46.20, 5.60, 6.35, z1 + 0.026, z1 + 1.05, "walnut")
    add_chair(pb_furn, 44.80, 5.10, z1 + 0.020, "N", "fabric_teal")
    add_table_or_desk(pb_furn, 50.20, 54.00, 2.80, 4.40, z1 + 0.020, 0.76, "walnut")
    for cx in (50.8, 52.1, 53.4):
        add_chair(pb_furn, cx, 2.35, z1 + 0.020, "N", "fabric_gold")
        add_chair(pb_furn, cx, 4.85, z1 + 0.020, "S", "fabric_gold")
    add_bookcase(pb_furn, 49.00, 49.45, 1.50, 6.50, z1 + 0.020, 2.10, "walnut", open_side="E")

    # --- Purdue Clinical Research Center (PCRC 137-151) along East Wing East (u = 48.28 .. 55.36) ---
    for vp in (17.775, 23.875, 29.975, 36.075, 42.175, 48.275):
        pb_struct.box(48.29, 55.36, vp - 0.08, vp + 0.08, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    for vc in (14.7, 20.8, 26.9, 33.0, 39.1, 45.2):
        pb_furn.box(50.20, 52.40, vc - 0.45, vc + 0.45, z1 + 0.55, z1 + 0.72, "fabric_teal")
        pb_furn.box(50.30, 52.30, vc - 0.40, vc + 0.40, z1 + 0.004, z1 + 0.546, "stainless")
        pb_furn.box(49.20, 54.40, vc + 2.20, vc + 2.85, z1 + 0.004, z1 + 0.88, "birch")
        pb_furn.box(49.18, 54.42, vc + 2.18, vc + 2.87, z1 + 0.884, z1 + 0.94, "epoxy")
        add_chair(pb_furn, 51.0, vc + 1.65, z1, "N", "fabric_gold")

    # --- NEW INT-1: Partition, Door, Light & Furnish F1 Inner L-Crook & East-Wing West Suites (u = 23.3..45.3, v = 15.0..37.9) ---
    # Separates PCRC Clinical Reception, Phlebotomy Lab, DEXA Body-Comp Suite, & Main Restrooms (zero empty floor!)
    pb_struct.box(38.00, 38.16, 15.00, 37.91, z1 + 0.004, CEIL_F1 - 0.004, "plaster")  # Annex/East-wing spine wall
    for vy_p in (21.50, 27.00, 32.50):
        pb_struct.box(38.164, 45.31, vy_p - 0.08, vy_p + 0.08, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    # PCRC Clinical Reception & Waiting Room (u = 38.2..45.3, v = 15.1..21.4)
    pb_furn.box(39.40, 42.60, 17.60, 18.40, z1 + 0.004, z1 + 1.04, "birch")
    add_chair(pb_furn, 41.0, 16.9, z1, "N", "fabric_teal")
    for wx in (39.6, 41.2, 42.8):
        add_chair(pb_furn, wx, 20.4, z1, "S", "fabric_gold")
    # PCRC Phlebotomy & Sample Processing Lab (u = 38.2..45.3, v = 21.6..26.9)
    pb_furn.box(39.20, 44.20, 23.80, 24.90, z1 + 0.004, z1 + 0.88, "birch")
    pb_furn.box(39.15, 44.25, 23.76, 24.94, z1 + 0.884, z1 + 0.94, "epoxy")
    add_chair(pb_furn, 40.5, 22.8, z1, "N", "fabric_teal")
    add_chair(pb_furn, 42.8, 22.8, z1, "N", "fabric_teal")
    # PCRC DEXA Body-Composition Scanner Suite (u = 38.2..45.3, v = 27.1..32.4)
    pb_furn.box(40.20, 42.80, 29.00, 30.20, z1 + 0.010, z1 + 0.72, "whiteboard")
    pb_furn.box(41.20, 41.80, 28.80, 30.40, z1 + 0.724, z1 + 1.48, "aluminum")
    add_table_or_desk(pb_furn, 38.60, 39.80, 28.20, 30.80, z1, 0.74, "birch")
    # Floor 1 Main Restrooms (u = 38.2..45.3, v = 32.6..37.9)
    add_restroom_suite(pb_struct, pb_furn, 38.20, 45.25, 32.65, 37.85, z1, CEIL_F1)
    # Inner L-Crook Dining / Participant Feeding Room (partition starts at U_ANNEX_W + WALL_T + 0.04 = 25.68 -> ZERO exterior poke!)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 37.98, 26.80, z1 + 0.004, CEIL_F1 - 0.004, [31.5], swing_dir=+1)
    pb_struct.box(30.90, 31.06, 11.49, 26.71, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    for dy in (14.5, 19.0, 23.2):
        add_table_or_desk(pb_furn, 25.00, 29.20, dy - 0.55, dy + 0.55, z1, 0.74, "birch")
        add_chair(pb_furn, 26.0, dy - 0.90, z1, "N", "fabric_teal")
        add_chair(pb_furn, 28.2, dy - 0.90, z1, "N", "fabric_teal")
        add_chair(pb_furn, 26.0, dy + 0.90, z1, "S", "fabric_gold")
        add_chair(pb_furn, 28.2, dy + 0.90, z1, "S", "fabric_gold")
    # Walk-in Cooler & Nutrition Storage (u = 31.1..37.9, v = 15.2..26.7)
    for ry in (17.5, 20.8, 24.0):
        pb_furn.box(32.20, 36.80, ry - 0.45, ry + 0.45, z1 + 0.004, z1 + 2.00, "hvac")

    # --- PCRC Metabolic Kitchen (136/140) in West Annex South (u = 25.68 .. 37.98, v = 26.90 .. 37.90) ---
    # Upgraded commercial ranges with cast-iron grates, control knobs, oven doors + BOTH hoods ducted to ceiling (INT-6!)
    for iy in (29.8, 33.6):
        pb_furn.box(27.80, 35.40, iy - 0.58, iy + 0.58, z1 + 0.12, z1 + 0.88, "hvac")
        pb_furn.box(27.70, 35.50, iy - 0.65, iy + 0.65, z1 + 0.884, z1 + 0.94, "stainless")
        pb_furn.box(27.88, 35.32, iy - 0.50, iy + 0.50, z1 + 0.004, z1 + 0.116, "dark_metal")
        for cx in (28.6, 30.2, 31.8, 33.4, 34.8):
            pb_furn.box(cx - 0.015, cx + 0.015, iy - 0.60, iy - 0.582, z1 + 0.14, z1 + 0.86, "dark_metal")
            pb_furn.box(cx - 0.015, cx + 0.015, iy + 0.582, iy + 0.60, z1 + 0.14, z1 + 0.86, "dark_metal")
            # Oven door handles / drawer pulls
            pb_furn.box(cx - 0.50, cx - 0.12, iy - 0.62, iy - 0.585, z1 + 0.72, z1 + 0.76, "dark_metal")
            pb_furn.box(cx - 0.50, cx - 0.12, iy + 0.585, iy + 0.62, z1 + 0.72, z1 + 0.76, "dark_metal")
        # Commercial 6-burner cast-iron range grates + front control knobs + oven frames
        pb_furn.box(28.20, 30.80, iy - 0.48, iy + 0.48, z1 + 0.944, z1 + 0.98, "dark_metal")
        for gx in (28.60, 29.50, 30.40):
            for gy in (iy - 0.22, iy + 0.22):
                # Multi-bar cast iron grate ribs (not flat bricks!)
                for bar in (-0.12, 0.0, 0.12):
                    pb_furn.box(gx - 0.28, gx + 0.28, gy + bar - 0.018, gy + bar + 0.018, z1 + 0.984, z1 + 1.025, "sign_black")
                for cbar in (-0.20, 0.20):
                    pb_furn.box(gx + cbar - 0.018, gx + cbar + 0.018, gy - 0.14, gy + 0.14, z1 + 0.984, z1 + 1.020, "sign_black")
            # Red/black control knobs along front range rail
            pb_furn.box(gx - 0.16, gx - 0.10, iy - 0.66, iy - 0.62, z1 + 0.82, z1 + 0.87, "fire_red")
            pb_furn.box(gx + 0.10, gx + 0.16, iy - 0.66, iy - 0.62, z1 + 0.82, z1 + 0.87, "sign_black")
        # Recessed prep sink + brushed stainless gooseneck faucet
        pb_furn.box(33.20, 34.40, iy - 0.32, iy + 0.32, z1 + 0.942, z1 + 0.96, "dark_metal")
        pb_furn.box(33.76, 33.84, iy + 0.34, iy + 0.42, z1 + 0.944, z1 + 1.32, "stainless")
        pb_furn.box(33.76, 33.84, iy + 0.14, iy + 0.336, z1 + 1.28, z1 + 1.34, "stainless")
        # Overhead stainless range exhaust hood + recessed commercial under-hood LED task light strips + TWIN ceiling ducts!
        pb_furn.box(28.20, 34.80, iy - 0.58, iy + 0.58, z1 + 2.28, z1 + 2.86, "hvac")
        pb_furn.box(28.35, 34.65, iy - 0.44, iy + 0.44, z1 + 2.252, z1 + 2.274, "dark_metal")
        # Bright recessed commercial vapor-tight LED task lighting strips underneath BOTH hoods (100% native kitchen brightness!)
        pb_furn.box(28.55, 34.45, iy - 0.18, iy + 0.18, z1 + 2.234, z1 + 2.246, "light")
        for dx_d in (29.8, 33.2):
            pb_furn.box(dx_d - 0.32, dx_d + 0.32, iy - 0.32, iy + 0.32, z1 + 2.866, CEIL_F1 - 0.006, "hvac")
    for ry in (28.5, 31.0, 33.5, 36.0):
        pb_furn.box(36.80, 37.85, ry - 0.85, ry + 0.85, z1 + 0.004, z1 + 2.15, "hvac")
        pb_furn.box(36.76, 36.796, ry - 0.02, ry + 0.02, z1 + 0.12, z1 + 1.95, "dark_metal")
        pb_furn.box(36.75, 36.796, ry - 0.80, ry + 0.80, z1 + 1.954, z1 + 2.12, "dark_metal")
        pb_furn.box(36.74, 36.796, ry - 0.14, ry - 0.10, z1 + 0.95, z1 + 1.55, "dark_metal")
        pb_furn.box(36.74, 36.796, ry + 0.10, ry + 0.14, z1 + 0.95, z1 + 1.55, "dark_metal")

    # North Annex Anthropology Labs (153-154, u = 25.68 .. 45.31, v = 40.69 .. 57.70)
    pb_struct.box(38.00, 38.16, 40.69, 55.20, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    for ly in (44.0, 48.5, 53.0):
        pb_furn.box(27.50, 35.80, ly - 0.65, ly + 0.65, z1 + 0.004, z1 + 0.88, "birch")
        pb_furn.box(27.45, 35.85, ly - 0.68, ly + 0.68, z1 + 0.884, z1 + 0.94, "epoxy")
        add_chair(pb_furn, 29.5, ly - 1.05, z1, "N", "fabric_teal")
        add_chair(pb_furn, 33.5, ly - 1.05, z1, "N", "fabric_teal")
    add_office_set(pb_furn, 38.25, 45.25, 40.80, 47.00, z1, "E")
    add_office_set(pb_furn, 38.25, 45.25, 47.20, 54.60, z1, "E")

    # --- North-side South Wing Offices (v = 11.49 .. 18.22) ---
    for up in (4.95, 11.15, 17.35, 23.55):
        pb_struct.box(up - 0.08, up + 0.08, 11.49, 18.22, z1 + 0.004, CEIL_F1 - 0.004, "plaster")
    add_office_set(pb_furn, 0.46, 4.86, 11.55, 18.18, z1, "N")
    add_office_set(pb_furn, 5.04, 11.06, 11.55, 18.18, z1, "N")
    add_office_set(pb_furn, 11.24, 17.26, 11.55, 18.18, z1, "N")
    add_office_set(pb_furn, 17.44, 23.46, 11.55, 18.18, z1, "N")

    # =======================================================================
    # FLOOR 2 (Z_F2 = 4.810m): STON 215 & 217 CLASSROOMS, STON 232 SEMINAR, NUTRITION LABS & MEDIUMS EXHIBIT
    # =======================================================================
    z2 = Z_F2
    add_corridor_life_safety(pb_exhib, z2, CEIL_F2)
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 51.19, 8.40, z2 + 0.004, CEIL_F2 - 0.004, [7.5, 16.0, 26.5, 36.2, 44.5, 49.0], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 38.49, 11.40, z2 + 0.004, CEIL_F2 - 0.004, [8.0, 14.5, 20.5, 27.5, 34.5], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 11.61, 50.79, 48.20, z2 + 0.004, CEIL_F2 - 0.004, [16.0, 22.0, 28.0, 34.0, 40.5, 46.5], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 15.01, 37.91, 45.40, z2 + 0.004, CEIL_F2 - 0.004, [19.0, 25.0, 30.5, 35.0], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 40.69, 50.79, 45.40, z2 + 0.004, CEIL_F2 - 0.004, [44.5, 48.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 38.00, z2 + 0.004, CEIL_F2 - 0.004, [31.5, 36.5, 41.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 40.60, z2 + 0.004, CEIL_F2 - 0.004, [31.5, 36.5, 41.5], swing_dir=+1)

    # --- STON 215 & STON 217: Flagship Academic Classrooms (ZERO projector-troffer clipping! Troffers at v=2.65 & 6.15, projector at v=4.3!) ---
    for up in (4.95, 17.35, 30.35, 42.05):
        pb_struct.box(up - 0.08, up + 0.08, 0.455, 8.316, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    # SW Corner Faculty Office (u = 0.46 .. 4.86) — furnished & lit!
    add_office_set(pb_furn, 0.46, 4.86, 0.46, 8.30, z2, "S")
    for (cu0, cu1) in ((4.95, 17.35), (17.35, 30.35)):
        # Dry-erase whiteboard (+8mm clear of plaster wall -> ZERO whiteboard/plaster coplanar pairs!) + marker tray + screen housing
        pb_exhib.box(cu0 + 0.088, cu0 + 0.144, 2.00, 6.60, z2 + 1.05, z2 + 2.35, "whiteboard")
        pb_exhib.box(cu0 + 0.148, cu0 + 0.22, 2.00, 6.60, z2 + 1.01, z2 + 1.046, "aluminum")  # Marker tray!
        pb_exhib.box(cu0 + 0.148, cu0 + 0.22, 3.00, 5.60, z2 + 2.40, z2 + 2.52, "dark_metal")
        # Refined angled birch & walnut teaching lectern/podium + monitor + goose-neck mic
        pb_furn.box(cu0 + 1.15, cu0 + 1.85, 5.05, 6.25, z2 + 0.004, z2 + 1.00, "walnut")
        pb_furn.box(cu0 + 1.10, cu0 + 1.90, 5.00, 6.30, z2 + 1.004, z2 + 1.06, "birch")
        pb_furn.box(cu0 + 1.35, cu0 + 1.55, 5.30, 5.85, z2 + 1.08, z2 + 1.42, "sign_black")
        # Ceiling-mounted LCD projector cleanly centered between troffer rows (v = 4.30 — ZERO light fixture clipping!)
        pb_furn.box(cu0 + 4.35, cu0 + 4.78, 4.10, 4.50, CEIL_F2 - 0.42, CEIL_F2 - 0.28, "dark_metal")
        pb_furn.box(cu0 + 4.54, cu0 + 4.60, 4.27, 4.33, CEIL_F2 - 0.276, CEIL_F2 - 0.004, "aluminum")
        for row in range(5):
            rx = cu0 + 2.90 + row * 1.85
            if rx + 0.6 > cu1 - 0.6:
                break
            add_table_or_desk(pb_furn, rx - 0.34, rx + 0.34, 1.40, 4.10, z2, 0.74, "birch")
            add_table_or_desk(pb_furn, rx - 0.34, rx + 0.34, 4.80, 7.50, z2, 0.74, "birch")
            for cy in (1.95, 2.75, 3.55, 5.35, 6.15, 6.95):
                add_chair(pb_furn, rx + 0.56, cy, z2, "W", "fabric_teal")

    # --- STON 232 Seminar Classroom (above main portal, u = 30.35 .. 42.05) ---
    pb_furn.box(30.60, 41.80, 0.60, 8.15, z2 + 0.008, z2 + 0.020, "carpet")
    add_table_or_desk(pb_furn, 32.80, 39.60, 3.20, 5.20, z2 + 0.020, 0.75, "walnut")
    for cx in (33.5, 34.8, 36.2, 37.6, 38.9):
        add_chair(pb_furn, cx, 2.75, z2 + 0.020, "N", "fabric_gold")
        add_chair(pb_furn, cx, 5.65, z2 + 0.020, "S", "fabric_gold")
    pb_exhib.box(30.456, 30.522, 2.40, 6.00, z2 + 1.05, z2 + 2.30, "whiteboard")
    pb_exhib.box(30.528, 30.60, 2.40, 6.00, z2 + 1.01, z2 + 1.046, "aluminum")

    # --- Nutrition Science Offices (SE Corner u = 42.13 .. 55.36) ---
    pb_struct.box(48.77, 48.93, 0.455, 8.316, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    add_office_set(pb_furn, 42.14, 48.76, 0.46, 8.30, z2, "S")
    add_office_set(pb_furn, 48.94, 55.35, 0.46, 8.30, z2, "S")

    # --- NEW INT-1: Floor 2 North Half of South Wing (u = 0.46 .. 38.49, v = 11.49 .. 18.22) ---
    for up in (4.95, 11.15, 17.35, 23.55, 30.35):
        pb_struct.box(up - 0.08, up + 0.08, 11.49, 18.22, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    # NW Corner Office + 2 Faculty Offices + Nutrition Dietetics Computer Lab + Graduate Seminar!
    add_office_set(pb_furn, 0.46, 4.86, 11.55, 18.18, z2, "N")
    add_office_set(pb_furn, 5.04, 11.06, 11.55, 18.18, z2, "N")
    add_office_set(pb_furn, 11.24, 17.26, 11.55, 18.18, z2, "N")
    # Dietetics Computer / Counseling Lab (u = 17.44..23.46)
    for dy in (13.4, 16.2):
        add_table_or_desk(pb_furn, 18.20, 22.80, dy - 0.40, dy + 0.40, z2, 0.74, "birch")
        for mx in (19.0, 20.5, 22.0):
            pb_furn.box(mx - 0.24, mx + 0.24, dy - 0.05, dy + 0.02, z2 + 0.76, z2 + 1.12, "sign_black")
            add_chair(pb_furn, mx, dy - 0.72, z2, "N", "fabric_teal")
    # Nutrition Graduate Seminar Room (u = 23.64..30.26)
    add_table_or_desk(pb_furn, 24.80, 29.00, 14.00, 15.80, z2, 0.75, "walnut")
    for sx in (25.4, 26.9, 28.4):
        add_chair(pb_furn, sx, 13.55, z2, "N", "fabric_gold")
        add_chair(pb_furn, sx, 16.25, z2, "S", "fabric_gold")
    add_office_set(pb_furn, 30.44, 38.40, 11.55, 18.18, z2, "N")

    # --- Nutrition Science & Sensory Research Labs (East Wing East + Inner L-Crook + Full West Annex, INT-1!) ---
    for vp in (20.825, 29.975, 39.125, 48.275):
        pb_struct.box(48.29, 55.36, vp - 0.08, vp + 0.08, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    for vc in (16.2, 25.4, 34.5, 43.7):
        pb_furn.box(49.60, 54.20, vc - 2.00, vc - 0.80, z2 + 0.004, z2 + 0.88, "birch")
        pb_furn.box(49.55, 54.25, vc - 2.04, vc - 0.76, z2 + 0.884, z2 + 0.94, "epoxy")
        pb_furn.box(49.60, 54.20, vc + 0.80, vc + 2.00, z2 + 0.004, z2 + 0.88, "birch")
        pb_furn.box(49.55, 54.25, vc + 0.76, vc + 2.04, z2 + 0.884, z2 + 0.94, "epoxy")
        pb_furn.box(48.35, 49.25, vc - 0.70, vc + 0.70, z2 + 0.004, z2 + 2.35, "hvac")
        pb_glass.box(49.254, 49.274, vc - 0.60, vc + 0.60, z2 + 1.00, z2 + 1.85, "glass")

    # Floor 2 Inner L-Crook, East-Wing West, & North West Annex (eliminates ~450 m2 bare zone, INT-1!)
    pb_struct.box(38.00, 38.16, 15.00, 37.91, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    pb_struct.box(38.00, 38.16, 40.69, 55.20, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    for vy_p in (22.00, 27.50, 32.80):
        pb_struct.box(38.164, 45.31, vy_p - 0.08, vy_p + 0.08, z2 + 0.004, CEIL_F2 - 0.004, "plaster")
    # F2 Restrooms + Metabolic Assay Lab + Prep Room (u = 38.2..45.3, v = 15.1..37.9)
    add_restroom_suite(pb_struct, pb_furn, 38.20, 45.25, 32.90, 37.85, z2, CEIL_F2)
    for vc_w in (18.5, 24.8, 30.2):
        pb_furn.box(39.40, 44.00, vc_w - 0.65, vc_w + 0.65, z2 + 0.004, z2 + 0.88, "birch")
        pb_furn.box(39.35, 44.05, vc_w - 0.68, vc_w + 0.68, z2 + 0.884, z2 + 0.94, "epoxy")
        add_chair(pb_furn, 40.6, vc_w - 1.05, z2, "N", "fabric_teal")
        add_chair(pb_furn, 42.8, vc_w - 1.05, z2, "N", "fabric_teal")
    # Sensory Testing Booths + Sensory Prep Lab (STON 226) in West Annex South + Inner Crook (starts at u=25.68 -> ZERO exterior poke!)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 37.98, 26.80, z2 + 0.004, CEIL_F2 - 0.004, [31.5], swing_dir=+1)
    for by in (29.0, 31.2, 33.4, 35.6):
        pb_furn.box(26.50, 31.60, by - 0.04, by + 0.04, z2 + 0.004, z2 + 1.65, "birch")
        pb_furn.box(26.50, 27.90, by + 0.044, by + 2.10, z2 + 0.72, z2 + 0.78, "epoxy")
        add_chair(pb_furn, 28.50, by + 1.05, z2, "W", "fabric_teal")
    # Sensory Prep Counter & Island (u = 33.0..37.5, v = 28.5..36.5)
    pb_furn.box(33.40, 36.80, 29.00, 35.80, z2 + 0.004, z2 + 0.88, "hvac")
    pb_furn.box(33.34, 36.86, 28.94, 35.86, z2 + 0.884, z2 + 0.94, "stainless")
    # Inner L-Crook Nutrition Wet Lab (STON 229, u = 23.6..37.9, v = 18.8..26.7)
    for ly in (20.8, 24.4):
        pb_furn.box(25.20, 36.20, ly - 0.65, ly + 0.65, z2 + 0.004, z2 + 0.88, "birch")
        pb_furn.box(25.15, 36.25, ly - 0.68, ly + 0.68, z2 + 0.884, z2 + 0.94, "epoxy")
        add_chair(pb_furn, 28.0, ly - 1.05, z2, "N", "fabric_gold")
        add_chair(pb_furn, 33.0, ly - 1.05, z2, "N", "fabric_gold")
    # North West Annex Analytical Nutrition & Foods Lab (STON 231, u = 25.68..37.98, v = 40.69..57.70)
    for ly in (43.8, 48.2, 52.8):
        pb_furn.box(27.40, 36.20, ly - 0.70, ly + 0.70, z2 + 0.004, z2 + 0.88, "birch")
        pb_furn.box(27.35, 36.25, ly - 0.74, ly + 0.74, z2 + 0.884, z2 + 0.94, "epoxy")
        add_chair(pb_furn, 29.5, ly - 1.10, z2, "N", "fabric_teal")
        add_chair(pb_furn, 34.0, ly - 1.10, z2, "N", "fabric_teal")
    add_office_set(pb_furn, 38.25, 45.25, 40.80, 47.00, z2, "E")
    add_office_set(pb_furn, 38.25, 45.25, 47.20, 54.60, z2, "E")

    # --- "Mediums" Anthropology Exhibit Wall Display Vitrines (strictly centered BETWEEN F2 doors 8.0, 14.5, 20.5, 27.5!) ---
    for idx_m, ex_u in enumerate((11.2, 17.5, 24.0)):
        pb_exhib.box(ex_u - 1.24, ex_u + 1.24, 11.12, 11.316, z2 + 0.92, z2 + 0.996, "walnut")
        pb_exhib.box(ex_u - 1.24, ex_u + 1.24, 11.12, 11.316, z2 + 2.204, z2 + 2.28, "walnut")
        pb_exhib.box(ex_u - 1.24, ex_u - 1.164, 11.12, 11.316, z2 + 1.00, z2 + 2.20, "walnut")
        pb_exhib.box(ex_u + 1.164, ex_u + 1.24, 11.12, 11.316, z2 + 1.00, z2 + 2.20, "walnut")
        pb_exhib.box(ex_u - 1.154, ex_u + 1.154, 11.290, 11.310, z2 + 1.006, z2 + 2.194, "sign_black")
        pb_exhib.box(ex_u - 1.06, ex_u - 0.12, 11.26, 11.286, z2 + 1.12, z2 + 2.08, f"gallery_art_{idx_m % 4}")
        pb_exhib.box(ex_u + 0.08, ex_u + 1.06, 11.26, 11.286, z2 + 1.48, z2 + 2.08, f"gallery_art_{(idx_m + 1) % 4}")
        pb_exhib.box(ex_u + 0.14, ex_u + 0.44, 11.18, 11.28, z2 + 1.00, z2 + 1.28, "limestone")
        pb_exhib.box(ex_u + 0.22, ex_u + 0.36, 11.20, 11.26, z2 + 1.284, z2 + 1.44, "purdue_gold")
        pb_exhib.box(ex_u + 0.62, ex_u + 0.94, 11.18, 11.28, z2 + 1.00, z2 + 1.20, "limestone")
        pb_exhib.box(ex_u + 0.70, ex_u + 0.86, 11.20, 11.26, z2 + 1.204, z2 + 1.40, "roof_tile")
        pb_exhib.box(ex_u - 1.10, ex_u + 1.10, 11.16, 11.24, z2 + 2.16, z2 + 2.20, "light")
        pb_glass.box(ex_u - 1.16, ex_u + 1.16, 11.12, 11.136, z2 + 1.00, z2 + 2.20, "glass")

    # =======================================================================
    # FLOOR 3 (Z_F3 = 8.467m): ANTHROPOLOGY STON 301, INTERDISCIPLINARY STUDIES, OFFICES & "FIELD SIGHTS" GALLERY
    # =======================================================================
    z3 = Z_F3
    add_corridor_life_safety(pb_exhib, z3, CEIL_F3)
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 51.19, 8.40, z3 + 0.004, CEIL_F3 - 0.004, [6.5, 12.7, 18.9, 25.1, 33.4, 39.0, 44.5, 49.0], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 4.40, 38.49, 11.40, z3 + 0.004, CEIL_F3 - 0.004, [6.5, 12.7, 18.9, 26.0, 33.5], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 11.61, 50.79, 48.20, z3 + 0.004, CEIL_F3 - 0.004, [14.7, 20.8, 26.9, 33.0, 39.1, 45.2], swing_dir=+1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 15.01, 37.91, 45.40, z3 + 0.004, CEIL_F3 - 0.004, [18.0, 24.5, 31.5, 35.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "v", 40.69, 50.79, 45.40, z3 + 0.004, CEIL_F3 - 0.004, [44.5, 48.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 38.00, z3 + 0.004, CEIL_F3 - 0.004, [31.5, 36.5, 41.5], swing_dir=-1)
    add_interior_door_wall(pb_struct, pb_doors, "u", 25.68, 45.31, 40.60, z3 + 0.004, CEIL_F3 - 0.004, [31.5, 36.5, 41.5], swing_dir=+1)

    south_f3_piers = [4.95, 11.15, 17.35, 23.55, 30.35, 42.05, 48.85]
    for up in south_f3_piers:
        pb_struct.box(up - 0.08, up + 0.08, 0.455, 8.316, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    pb_furn.box(0.60, 55.20, 0.60, 8.15, z3 + 0.008, z3 + 0.020, "carpet")
    for a, b in zip([0.46] + south_f3_piers, south_f3_piers + [55.36]):
        if (b - a) > 9.0:
            pb_furn.box(32.50, 36.00, 5.40, 6.15, z3 + 0.026, z3 + 1.04, "birch")
            add_table_or_desk(pb_furn, 37.20, 40.60, 2.20, 3.80, z3 + 0.020, 0.74, "walnut")
            for cx in (37.8, 38.9, 40.0):
                add_chair(pb_furn, cx, 1.80, z3 + 0.020, "N", "fabric_gold")
                add_chair(pb_furn, cx, 4.20, z3 + 0.020, "S", "fabric_gold")
            add_bookcase(pb_furn, 30.50, 30.92, 1.50, 6.20, z3 + 0.020, 1.95, "birch", open_side="E")
        else:
            add_office_set(pb_furn, a + 0.08, b - 0.08, 0.46, 8.30, z3 + 0.020, "S")

    # --- NEW INT-1: Floor 3 North Half of South Wing (u = 0.46 .. 38.49, v = 11.49 .. 18.22) ---
    for up in (4.95, 11.15, 17.35, 23.55, 30.35):
        pb_struct.box(up - 0.08, up + 0.08, 11.49, 18.22, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    pb_furn.box(0.60, 38.30, 11.65, 18.10, z3 + 0.008, z3 + 0.020, "carpet")
    add_office_set(pb_furn, 0.46, 4.86, 11.55, 18.18, z3 + 0.020, "N")
    add_office_set(pb_furn, 5.04, 11.06, 11.55, 18.18, z3 + 0.020, "N")
    add_office_set(pb_furn, 11.24, 17.26, 11.55, 18.18, z3 + 0.020, "N")
    # Anthropology Osteology / Archaeology Collections Room (u = 17.44..23.46)
    for dy in (13.4, 16.0):
        pb_furn.box(18.20, 22.80, dy - 0.50, dy + 0.50, z3 + 0.026, z3 + 0.88, "birch")
        pb_furn.box(18.15, 22.85, dy - 0.54, dy + 0.54, z3 + 0.886, z3 + 0.94, "epoxy")
    add_bookcase(pb_furn, 17.50, 17.90, 12.20, 17.40, z3 + 0.020, 2.00, "birch", open_side="E")
    # Anthropology Graduate Seminar Room (u = 23.64..30.26)
    add_table_or_desk(pb_furn, 24.80, 29.00, 14.00, 15.80, z3 + 0.020, 0.75, "walnut")
    for sx in (25.4, 26.9, 28.4):
        add_chair(pb_furn, sx, 13.55, z3 + 0.020, "N", "fabric_teal")
        add_chair(pb_furn, sx, 16.25, z3 + 0.020, "S", "fabric_teal")
    add_office_set(pb_furn, 30.44, 38.40, 11.55, 18.18, z3 + 0.020, "N")

    # East Wing East Faculty Offices & East-Wing West Suites + F3 Restrooms
    east_f3_piers = [17.775, 23.875, 29.975, 36.075, 42.175, 48.275]
    for vp in east_f3_piers:
        pb_struct.box(48.29, 55.36, vp - 0.08, vp + 0.08, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    pb_furn.box(48.42, 55.20, 11.75, 50.50, z3 + 0.008, z3 + 0.020, "carpet")
    for a, b in zip([11.65] + east_f3_piers, east_f3_piers + [50.70]):
        add_office_set(pb_furn, 48.30, 55.34, a + 0.08, b - 0.08, z3 + 0.020, "E")
    pb_struct.box(38.00, 38.16, 26.80, 37.91, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    pb_struct.box(38.00, 38.16, 40.69, 55.20, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    pb_struct.box(38.164, 45.31, 32.80, 32.96, z3 + 0.004, CEIL_F3 - 0.004, "plaster")
    add_restroom_suite(pb_struct, pb_furn, 38.20, 45.25, 33.00, 37.85, z3, CEIL_F3)
    add_office_set(pb_furn, 38.25, 45.25, 27.00, 32.75, z3, "E")
    add_office_set(pb_furn, 38.25, 45.25, 40.80, 47.00, z3, "E")
    add_office_set(pb_furn, 38.25, 45.25, 47.20, 54.60, z3, "E")

    # Graduate Anthropology Research & Artifact Workrooms in West Annex Floor 3
    for ly in (30.5, 35.0, 44.5, 49.5, 54.0):
        add_table_or_desk(pb_furn, 27.60, 35.40, ly - 0.75, ly + 0.75, z3, 0.76, "birch")
        add_chair(pb_furn, 29.5, ly - 1.15, z3, "N", "fabric_teal")
        add_chair(pb_furn, 33.5, ly - 1.15, z3, "N", "fabric_teal")
        add_chair(pb_furn, 31.5, ly + 1.15, z3, "S", "fabric_gold")

    # --- "Field Sights" 3rd-Floor Corridor Rotating Photography & Art Exhibit Gallery (strictly clear of ALL F3 doors!) ---
    for idx_g, ux in enumerate((8.5, 11.0, 15.0, 17.5, 21.5, 23.7, 28.5, 31.0)):
        pb_exhib.box(ux - 0.55, ux + 0.55, 8.488, 8.536, z3 + 1.18, z3 + 2.02, "walnut")
        pb_exhib.box(ux - 0.48, ux + 0.48, 8.542, 8.560, z3 + 1.25, z3 + 1.95, f"gallery_art_{idx_g % 4}")
    for idx_g, vy in enumerate((16.2, 20.2, 22.5, 26.8, 29.2, 33.5)):
        pb_exhib.box(45.488, 45.536, vy - 0.55, vy + 0.55, z3 + 1.18, z3 + 2.02, "walnut")
        pb_exhib.box(45.542, 45.560, vy - 0.48, vy + 0.48, z3 + 1.25, z3 + 1.95, f"gallery_art_{(idx_g + 2) % 4}")
    pb_furn.box(38.80, 41.20, 10.60, 11.20, z3 + 0.42, z3 + 0.48, "walnut")
    pb_furn.box(39.00, 39.10, 10.68, 11.12, z3 + 0.004, z3 + 0.416, "dark_metal")
    pb_furn.box(40.90, 41.00, 10.68, 11.12, z3 + 0.004, z3 + 0.416, "dark_metal")

    # =======================================================================
    # FLOOR 4 / ATTIC MECHANICAL & STORAGE DECK (Z_F4 = 11.515m)
    # =======================================================================
    pb_furn.box(42.0, 46.0, 24.0, 30.0, Z_F4 + 0.004, Z_F4 + 1.55, "hvac")
    pb_furn.box(16.0, 24.0, 7.0, 11.0, Z_F4 + 0.004, Z_F4 + 1.45, "hvac")
    pb_furn.box(24.0, 42.0, 8.5, 9.6, Z_F4 + 0.70, Z_F4 + 1.35, "hvac")


# ---------------------------------------------------------------------------
# Main Build & Verification Entrypoint
# ---------------------------------------------------------------------------
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    mats = make_materials()

    # Exterior parts
    pb_shell = PartBuilder("STON_Exterior_Masonry", mats)
    pb_trim = PartBuilder("STON_Exterior_Limestone_Trim", mats)
    pb_frame = PartBuilder("STON_Exterior_Windows_Frames", mats)
    pb_glass = PartBuilder("STON_Windows_Glazing", mats)
    pb_portal = PartBuilder("STON_South_Main_Portal", mats)
    pb_roof = PartBuilder("STON_Roof_Mansard_And_Decks", mats)
    pb_equip = PartBuilder("STON_Roof_Mechanical_Equipment", mats)

    # Interior parts (separated cleanly so cutaway renders can toggle roofs/floors effortlessly)
    pb_int_struct = PartBuilder("STON_Interior_Slabs_Walls", mats)
    pb_int_stairs = PartBuilder("STON_Interior_Stairs_Elevator", mats)
    pb_int_doors = PartBuilder("STON_Interior_Doors_Frames", mats)
    pb_int_ceil = PartBuilder("STON_Interior_Ceilings_Lights", mats)
    pb_int_furn = PartBuilder("STON_Interior_Furniture_Labs", mats)
    pb_int_exhib = PartBuilder("STON_Interior_Exhibits_Signage", mats)

    build_exterior(pb_shell, pb_trim, pb_frame, pb_glass, pb_portal)
    build_roof_and_equipment(pb_roof, pb_equip)
    build_interior(pb_int_struct, pb_int_stairs, pb_int_doors, pb_int_ceil, pb_int_furn, pb_int_exhib, pb_glass)

    objs = [
        pb_shell.finish(col),
        pb_trim.finish(col),
        pb_frame.finish(col),
        pb_glass.finish(col),
        pb_portal.finish(col),
        pb_roof.finish(col),
        pb_equip.finish(col),
        pb_int_struct.finish(col),
        pb_int_stairs.finish(col),
        pb_int_doors.finish(col),
        pb_int_ceil.finish(col),
        pb_int_furn.finish(col),
        pb_int_exhib.finish(col),
    ]

    # Attach provenance metadata to collection & scene
    col["building_id"] = BUILDING_ID
    col["source_fid"] = 240
    col["source_name"] = "Winthrop E. Stone Hall (STON)"
    col["second_pass_revision"] = "r03"
    col["build_date"] = date.today().isoformat()
    col["architect"] = "Scholer Corporation (1954-1957)"
    col["coordinate_frame"] = "Campus world coordinates (X=east, Y=north, Z=up; meters; exact Purdue GIS FID 240)"
    scene["building_id"] = BUILDING_ID
    scene["full_stable_id"] = BUILDING_ID

    # Remove unused datablocks & save portable asset
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH), compress=True)

    # Reopen saved asset to verify portability, bounds, and exact collection contents
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    col_re = bpy.data.collections.get(COLLECTION_NAME)
    if col_re is None:
        raise RuntimeError(f"Reopened asset missing collection {COLLECTION_NAME}")

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    for o in col_re.all_objects:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))

    ext_imgs = [img.filepath for img in bpy.data.images if img.filepath and not img.packed_file]
    sha = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()

    report = {
        "building_id": BUILDING_ID,
        "revision": "r06",
        "asset_path": str(ASSET_PATH.relative_to(REPO)).replace("\\", "/"),
        "asset_sha256": sha,
        "collection": col_re.name,
        "object_count": len(col_re.all_objects),
        "objects": [o.name for o in col_re.all_objects],
        "total_vertices": total_verts,
        "total_faces": total_faces,
        "bounds_min_m": [round(v, 3) for v in mn],
        "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(v, 3) for v in (mx - mn)],
        "unpacked_external_images": ext_imgs,
        "portable": len(ext_imgs) == 0,
        "blender_version": bpy.app.version_string,
        "built_on": date.today().isoformat(),
    }
    rev_dir = REPO / "audit" / BUILDING_ID / "second_pass" / "revision_r06"
    rev_dir.mkdir(parents=True, exist_ok=True)
    (rev_dir / "build_reopen_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    build()
