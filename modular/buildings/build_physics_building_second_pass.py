"""
Second-pass museum-grade architectural + full walkable 4-story interior builder for
Purdue University Physics Building (PHYS, 525 Northwestern Avenue, GIS FID 273).

Rebuilds modular/buildings/physics_building_phys_3bf42f3.blend from baseline while preserving:
  - exact Scene name (`Scene`), exported collection (`Asset_physics_building`), identity AssetRoot
  - exact local coordinate frame (meters, X=east, Y=north, Z=up) centered on manifest placement_origin_xy_m
  - exact 33-vertex Purdue GIS FID 273 footprint (-50.80 deg NW-SE alignment) & 2018 Indiana 3DEP LiDAR heights
  - 100% portable procedural PBR materials (zero external images, zero leaked preview cameras/lights)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --threads 2 --python modular/buildings/build_physics_building_second_pass.py < /dev/null
"""

import hashlib
import json
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BASELINE_BLEND = os.path.abspath("audit/physics_building/second_pass/baseline/physics_building_phys_3bf42f3.blend")
OUTPUT_BLEND = os.path.abspath("modular/buildings/physics_building_phys_3bf42f3.blend")
FOOTPRINT_JSON = os.path.abspath("research/second_pass/buildings/physics_building/sources/purdue_footprint.json")

ORIGIN_X = 20.732372
ORIGIN_Y = 300.324127

# Exact building-aligned axes from FID 273 NE frontage (v09->v12 = -50.80 deg):
#   +u = SE along Northwestern Ave (toward MSEE)
#   +v = NE perpendicular toward Northwestern Ave
ANG_U = math.radians(-50.80)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX

# Exact FID 273 envelope constants in (u, v) meters:
# 1941 Main Block + SE Wing (NE bar u in [-14.68, 53.08], v in [7.23, 25.24]; SE wing u in [39.50, 53.08], v in [-29.92, 7.23])
U_1941_NW = -14.68
U_1941_SE = 53.08
V_NE = 25.20
V_NE_IN = 7.23
U_SE_IN = 39.50
V_SE_SW = -29.92
U_LEC_NW = 15.68   # PHYS 112 / 114 Twin Lecture Hall Block: u in [15.68, 39.50], v in [-29.92, 7.23]

# 1960s NW Research Addition Block:
#   Main NW block: u in [-57.15, -24.46], v in [-21.93, 25.04]
#   Connecting NE-notched neck: u in [-24.46, -14.68], v in [-21.93, 16.52]
#   SW stepped extension: u in [-19.49, -2.38], v in [-27.41, -21.93]
#   Lower SW annex (2-story): u in [-2.38, 10.00], v in [-25.14, 2.88] (stepped per FID 273!)
U_NW_OUT = -57.15
U_NOTCH_NW = -24.46
V_NOTCH_NE = 16.52
V_NW_NE = 25.04
V_NW_SW = -21.93
V_SW_EXT = -27.41

# Vertical floor datums (matched to 2018 Indiana 3DEP LiDAR + GIS F01/F02/F03/R + wiki_phys_2016_01.jpg!)
Z_G = 0.00       # Ground / Basement exposed lab tier (windows 0.55..1.85m, PRIME Lab + Machine Shop)
Z_1 = 2.65       # 1st Floor main public floor (windows 3.15..6.15m, Grand Lobby + PHYS 112/114 + Commons)
Z_2 = 6.75       # 2nd Floor (windows 7.20..10.15m, MSEE Skybridge + PHYS 290 + SPS 236 + Reading Room)
Z_3 = 11.15      # 3rd Floor attic story (windows 11.65..13.55m, CERN CMS Mural + Offices + Seminar)
Z_EAVE = 14.70   # Deep verdigris-copper cornice eave
Z_RIDGE = 17.35  # Low-pitched red clay-tile perimeter hipped roof top (LiDAR tile 30001885 p90=17.60m!)
Z_PENT = 19.85   # 1960s NW central mechanical penthouse top (LiDAR tile 29951885 p99=19.97m!)
Z_LEC_ROOF = 11.30
Z_LEC_PARAPET = 11.85
Z_ANNEX_ROOF = 7.40
Z_ANNEX_PARAPET = 7.95
W_TH = 0.44


def uvz_to_xyz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def ll_to_local_uv(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ORIGIN_X
    y = (lat - 40.4274) * 111040.0 - ORIGIN_Y
    return (x * UX + y * UY, x * VX + y * VY)


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials (zero external dependencies)
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_mat(name, base, rough=0.65, metal=0.0, spec=0.45, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = base
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if emit is not None and emit_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = emit
            bsdf.inputs["Emission Strength"].default_value = emit_str
        m.diffuse_color = base
        return m

    # 1. Purdue 1941 Collegiate Moderne Running-Bond Red-Brown Brick
    brick = bpy.data.materials.new("PHYS_Ext_Brick")
    brick.use_nodes = True
    nt = brick.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(50.80))
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 2.05
    bt.inputs["Brick Width"].default_value = 0.78
    bt.inputs["Row Height"].default_value = 0.25
    bt.inputs["Mortar Size"].default_value = 0.040
    bt.inputs["Mortar Smooth"].default_value = 0.08
    bt.inputs["Color1"].default_value = (0.35, 0.138, 0.092, 1.0)
    bt.inputs["Color2"].default_value = (0.18, 0.072, 0.048, 1.0)
    bt.inputs["Mortar"].default_value = (0.68, 0.64, 0.58, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], bt.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.45
    noise.inputs["Detail"].default_value = 4.0
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.16
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.78
    brick.diffuse_color = (0.28, 0.11, 0.08, 1.0)
    mats["brick"] = brick

    # Darker recessed brick spandrel tone (matches wiki_phys_2016_01.jpg!)
    mats["brick_spandrel"] = new_mat("PHYS_Ext_BrickSpandrel", (0.19, 0.082, 0.060, 1.0), rough=0.80)

    # 2. Pale Indiana Limestone (water table, belts, PHYSICS panel, Art Deco hoods & plaques)
    stone = new_mat("PHYS_Ext_Limestone", (0.74, 0.70, 0.62, 1.0), rough=0.62)
    nt = stone.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.6
    ns.inputs["Detail"].default_value = 5.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["stone"] = stone
    mats["stone_dark"] = new_mat("PHYS_Ext_LimestoneIncised", (0.34, 0.31, 0.27, 1.0), rough=0.72)

    # 3. Verdigris-Patinated Copper Cornice & Downspouts (signature green-bronze in wiki_phys_2016_01.jpg!)
    mats["verdigris"] = new_mat("PHYS_Ext_VerdigrisCopper", (0.16, 0.24, 0.19, 1.0), rough=0.52, metal=0.45)
    mats["dark_metal"] = new_mat("PHYS_Ext_DarkBronze", (0.075, 0.075, 0.080, 1.0), rough=0.38, metal=0.65)
    mats["silver"] = new_mat("PHYS_Metal_Stainless", (0.76, 0.78, 0.80, 1.0), rough=0.22, metal=0.90)
    mats["concrete"] = new_mat("PHYS_Ext_Concrete", (0.64, 0.63, 0.60, 1.0), rough=0.82)
    mats["mech"] = new_mat("PHYS_Ext_MechGray", (0.46, 0.48, 0.50, 1.0), rough=0.52, metal=0.35)
    mats["mem_light"] = new_mat("PHYS_Roof_MembraneLight", (0.72, 0.72, 0.70, 1.0), rough=0.86)
    mats["mem_dark"] = new_mat("PHYS_Roof_MembraneDark", (0.24, 0.25, 0.27, 1.0), rough=0.88)

    # 4. Exterior Clear Architectural Glazing (capped Fresnel reflectance <= 0.25 so grazing angles NEVER turn black!)
    glass = bpy.data.materials.new("PHYS_Ext_Glass")
    glass.use_nodes = True
    nt = glass.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.90, 0.94, 0.97, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.76, 0.86, 0.96, 1.0)
    gl.inputs["Roughness"].default_value = 0.06
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.20
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.05
    mr.inputs["To Max"].default_value = 0.25
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    glass.diffuse_color = (0.20, 0.30, 0.38, 0.4)
    mats["glass"] = glass

    # 5. Crystal-Clear Architectural Interior Glass (constant 6% reflection, NEVER dark mirror!)
    iglass = bpy.data.materials.new("PHYS_Int_Glass")
    iglass.use_nodes = True
    nt = iglass.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.97, 0.99, 1.0, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.92, 0.96, 1.0, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.06
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    iglass.diffuse_color = (0.80, 0.90, 0.96, 0.16)
    mats["int_glass"] = iglass

    # 6. Fluted Translucent Art Deco Glass-Block Tower Material (signature NE 3-column feature!)
    gblk = bpy.data.materials.new("PHYS_Ext_GlassBlock")
    gblk.use_nodes = True
    nt = gblk.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.82, 0.91, 0.89, 1.0)
    bsdf_gb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_gb.inputs["Base Color"].default_value = (0.72, 0.82, 0.80, 1.0)
    bsdf_gb.inputs["Roughness"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_gb = nt.nodes.new("ShaderNodeMapping")
    mp_gb.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(50.80))
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 4.2
    bt.inputs["Brick Width"].default_value = 0.82
    bt.inputs["Row Height"].default_value = 0.82
    bt.inputs["Mortar Size"].default_value = 0.06
    bt.inputs["Color1"].default_value = (0.74, 0.86, 0.84, 1.0)
    bt.inputs["Color2"].default_value = (0.64, 0.78, 0.76, 1.0)
    bt.inputs["Mortar"].default_value = (0.52, 0.56, 0.54, 1.0)
    nt.links.new(tc.outputs["Object"], mp_gb.inputs["Vector"])
    nt.links.new(mp_gb.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf_gb.inputs["Base Color"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(bsdf_gb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    gblk.diffuse_color = (0.68, 0.80, 0.78, 0.7)
    mats["glass_block"] = gblk

    # 7. Scalloped Red Barrel Clay Tile Roof
    tile = bpy.data.materials.new("PHYS_Roof_RedClayTile")
    tile.use_nodes = True
    nt = tile.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_t = nt.nodes.new("ShaderNodeMapping")
    mp_t.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(50.80))
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 4.5
    bt.inputs["Brick Width"].default_value = 0.36
    bt.inputs["Row Height"].default_value = 0.52
    bt.inputs["Mortar Size"].default_value = 0.03
    bt.inputs["Color1"].default_value = (0.48, 0.17, 0.10, 1.0)
    bt.inputs["Color2"].default_value = (0.36, 0.12, 0.075, 1.0)
    bt.inputs["Mortar"].default_value = (0.22, 0.075, 0.045, 1.0)
    nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
    nt.links.new(mp_t.outputs["Vector"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.60
    tile.diffuse_color = (0.44, 0.15, 0.09, 1.0)
    mats["roof_tile"] = tile

    # 8. Interior Architectural Finishes & Signature Physics Materials
    mats["int_white"] = new_mat("PHYS_Int_WhiteWall", (0.86, 0.85, 0.82, 1.0), rough=0.72)
    mats["int_cream"] = new_mat("PHYS_Int_CreamVault", (0.84, 0.80, 0.70, 1.0), rough=0.76)
    mats["int_ceiling"] = new_mat("PHYS_Int_CeilingWhite", (0.91, 0.91, 0.89, 1.0), rough=0.80)
    mats["int_terrazzo"] = new_mat("PHYS_Int_Terrazzo", (0.68, 0.66, 0.61, 1.0), rough=0.28)
    mats["int_lab_floor"] = new_mat("PHYS_Int_LabEpoxy", (0.56, 0.57, 0.55, 1.0), rough=0.40)
    mats["int_oak"] = new_mat("PHYS_Int_OakWood", (0.54, 0.36, 0.19, 1.0), rough=0.46)
    mats["int_dark_wood"] = new_mat("PHYS_Int_WalnutWood", (0.26, 0.15, 0.08, 1.0), rough=0.42)
    mats["int_gold"] = new_mat("PHYS_Int_PurdueGold", (0.76, 0.60, 0.26, 1.0), rough=0.32, metal=0.55)
    mats["int_navy"] = new_mat("PHYS_Int_NavyAccent", (0.10, 0.18, 0.30, 1.0), rough=0.62)
    mats["int_teal"] = new_mat("PHYS_Int_TealAccent", (0.12, 0.42, 0.48, 1.0), rough=0.62)
    mats["int_seat_dark"] = new_mat("PHYS_Int_SeatCharcoal", (0.18, 0.20, 0.23, 1.0), rough=0.82)
    mats["int_seat_red"] = new_mat("PHYS_Int_AuditoriumBurgundy", (0.40, 0.10, 0.11, 1.0), rough=0.82)
    mats["int_fabric_blue"] = new_mat("PHYS_Int_FabricBlue", (0.16, 0.34, 0.54, 1.0), rough=0.84)
    mats["int_leather"] = new_mat("PHYS_Int_LeatherTan", (0.52, 0.31, 0.16, 1.0), rough=0.48)
    mats["int_bench"] = new_mat("PHYS_Int_BenchBlack", (0.15, 0.16, 0.18, 1.0), rough=0.45)
    mats["int_chalkboard"] = new_mat("PHYS_Int_Chalkboard", (0.09, 0.18, 0.13, 1.0), rough=0.74)
    mats["int_whiteboard"] = new_mat("PHYS_Int_Whiteboard", (0.94, 0.95, 0.96, 1.0), rough=0.16)
    mats["int_equip"] = new_mat("PHYS_Int_EquipGray", (0.48, 0.50, 0.54, 1.0), rough=0.40, metal=0.40)

    # Signature PRIME Lab Tandem Accelerator Bright Red-Orange Vessel & Dipole Magnet Blue!
    mats["prime_orange"] = new_mat("PHYS_PrimeLab_AcceleratorRedOrange", (0.86, 0.20, 0.06, 1.0), rough=0.34, metal=0.25)
    mats["prime_blue"] = new_mat("PHYS_PrimeLab_DipoleBlue", (0.10, 0.26, 0.58, 1.0), rough=0.36, metal=0.45)
    mats["prime_yellow"] = new_mat("PHYS_PrimeLab_CraneYellow", (0.88, 0.68, 0.08, 1.0), rough=0.42, metal=0.30)

    # Signature 3rd-Floor CERN CMS Detector Mural Palette!
    mats["cms_red"] = new_mat("PHYS_CMS_ReturnYokeRed", (0.72, 0.11, 0.10, 1.0), rough=0.45)
    mats["cms_green"] = new_mat("PHYS_CMS_ECALGreen", (0.14, 0.52, 0.34, 1.0), rough=0.45)
    mats["cms_blue"] = new_mat("PHYS_CMS_HCALBlue", (0.12, 0.34, 0.66, 1.0), rough=0.45)
    mats["cms_gold"] = new_mat("PHYS_CMS_SolenoidGold", (0.86, 0.68, 0.20, 1.0), rough=0.35, metal=0.50)

    # Procedural Warm Wood-Plank Floor
    wood_fl = bpy.data.materials.new("PHYS_Int_WoodPlank")
    wood_fl.use_nodes = True
    nt = wood_fl.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 3.0
    bt.inputs["Brick Width"].default_value = 1.45
    bt.inputs["Row Height"].default_value = 0.18
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.58, 0.44, 0.28, 1.0)
    bt.inputs["Color2"].default_value = (0.48, 0.35, 0.21, 1.0)
    bt.inputs["Mortar"].default_value = (0.30, 0.22, 0.14, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    wood_fl.diffuse_color = (0.54, 0.40, 0.25, 1.0)
    mats["int_wood_floor"] = wood_fl

    # Procedural Architectural Carpet Tile
    carpet = bpy.data.materials.new("PHYS_Int_CarpetTile")
    carpet.use_nodes = True
    nt = carpet.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.6
    ck.inputs["Color1"].default_value = (0.28, 0.31, 0.35, 1.0)
    ck.inputs["Color2"].default_value = (0.34, 0.37, 0.41, 1.0)
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    carpet.diffuse_color = (0.31, 0.34, 0.38, 1.0)
    mats["int_carpet"] = carpet

    # Matte Architectural Lecture Presentation Screen (clean off-white canvas + dark-navy & gold Purdue header)
    screen = bpy.data.materials.new("PHYS_Int_ProjScreen")
    screen.use_nodes = True
    nt = screen.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.86, 0.88, 0.90, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (0.08, 0.14, 0.24, 1.0)
    eg = ramp.color_ramp.elements.new(0.77)
    eg.color = (0.74, 0.58, 0.22, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.45
    screen.diffuse_color = (0.82, 0.85, 0.88, 1.0)
    mats["int_screen"] = screen

    # Native Architectural Emissive LEDs & Scope Displays (100% self-lit interiors!)
    mats["int_led"] = new_mat("PHYS_Int_LED", (1.0, 0.98, 0.94, 1.0), rough=0.2,
                              emit=(1.0, 0.96, 0.89, 1.0), emit_str=8.5)
    mats["int_led_bright"] = new_mat("PHYS_Int_LED_Bright", (1.0, 0.99, 0.96, 1.0), rough=0.2,
                                     emit=(1.0, 0.97, 0.91, 1.0), emit_str=16.0)
    mats["ext_lamp"] = new_mat("PHYS_Ext_Lamp", (1.0, 0.94, 0.80, 1.0), rough=0.2,
                               emit=(1.0, 0.90, 0.72, 1.0), emit_str=3.5)
    mats["int_scope_wave"] = new_mat("PHYS_Int_ScopeWave", (0.05, 0.24, 0.15, 1.0), rough=0.14,
                                     emit=(0.14, 0.72, 0.40, 1.0), emit_str=2.0)

    return mats


# ---------------------------------------------------------------------------
# Fast Multi-Part BMesh Accumulator
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, col, root, mats, prefix="PHYS"):
        self.col = col
        self.root = root
        self.mats = mats
        self.prefix = prefix
        self.bms = {}

    def bm(self, part, mat_key):
        k = (part, mat_key)
        if k not in self.bms:
            self.bms[k] = bmesh.new()
        return self.bms[k]

    def box_uv(self, part, mat_key, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        b = self.bm(part, mat_key)
        pts = [
            uvz_to_xyz(u0, v0, z0), uvz_to_xyz(u1, v0, z0),
            uvz_to_xyz(u1, v1, z0), uvz_to_xyz(u0, v1, z0),
            uvz_to_xyz(u0, v0, z1), uvz_to_xyz(u1, v0, z1),
            uvz_to_xyz(u1, v1, z1), uvz_to_xyz(u0, v1, z1),
        ]
        vs = [b.verts.new(p) for p in pts]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            b.faces.new([vs[i] for i in f])

    def quad_3d(self, part, mat_key, p0, p1, p2, p3):
        b = self.bm(part, mat_key)
        b.faces.new([b.verts.new(p) for p in (p0, p1, p2, p3)])

    def poly_3d(self, part, mat_key, pts):
        b = self.bm(part, mat_key)
        b.faces.new([b.verts.new(p) for p in pts])

    def cyl_uv(self, part, mat_key, uc, vc, z0, z1, r, segs=12):
        b = self.bm(part, mat_key)
        bot = [b.verts.new(uvz_to_xyz(uc + r * math.cos(2 * math.pi * i / segs),
                                      vc + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [b.verts.new(uvz_to_xyz(uc + r * math.cos(2 * math.pi * i / segs),
                                      vc + r * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            b.faces.new((bot[i], bot[j], top[j], top[i]))
        b.faces.new(list(reversed(bot)))
        b.faces.new(top)

    def horiz_cyl_u(self, part, mat_key, u0, u1, vc, zc, r, segs=16):
        """Horizontal cylinder along +u axis (for spiral HVAC ducts & PRIME Lab accelerator vessel!)."""
        b = self.bm(part, mat_key)
        r0 = [b.verts.new(uvz_to_xyz(u0, vc + r * math.cos(2 * math.pi * k / segs),
                                     zc + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
        r1 = [b.verts.new(uvz_to_xyz(u1, vc + r * math.cos(2 * math.pi * k / segs),
                                     zc + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
        for k in range(segs):
            kn = (k + 1) % segs
            b.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        b.faces.new(list(reversed(r0)))
        b.faces.new(r1)

    def horiz_cyl_v(self, part, mat_key, uc, v0, v1, zc, r, segs=16):
        """Horizontal cylinder along +v axis."""
        b = self.bm(part, mat_key)
        r0 = [b.verts.new(uvz_to_xyz(uc + r * math.cos(2 * math.pi * k / segs), v0,
                                     zc + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
        r1 = [b.verts.new(uvz_to_xyz(uc + r * math.cos(2 * math.pi * k / segs), v1,
                                     zc + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
        for k in range(segs):
            kn = (k + 1) % segs
            b.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        b.faces.new(list(reversed(r0)))
        b.faces.new(r1)

    def prism_uv(self, part, mat_key, pts_uv, z0, z1):
        n = len(pts_uv)
        if n < 3:
            return
        area2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % n][1] - pts_uv[(i + 1) % n][0] * pts_uv[i][1] for i in range(n))
        ring = list(pts_uv) if area2 > 0 else list(reversed(pts_uv))
        b = self.bm(part, mat_key)
        bot = [b.verts.new(uvz_to_xyz(u, v, z0)) for u, v in ring]
        top = [b.verts.new(uvz_to_xyz(u, v, z1)) for u, v in ring]
        for i in range(n):
            j = (i + 1) % n
            b.faces.new((bot[i], bot[j], top[j], top[i]))
        b.faces.new(list(reversed(bot)))
        b.faces.new(top)

    def flush(self):
        created = []
        for (part, mat_key), b in self.bms.items():
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            me = bpy.data.meshes.new(f"{self.prefix}_{part}_{mat_key}")
            b.to_mesh(me)
            b.free()
            ob = bpy.data.objects.new(me.name, me)
            ob.data.materials.append(self.mats[mat_key])
            self.col.objects.link(ob)
            if self.root is not None:
                ob.parent = self.root
            created.append(ob)
        self.bms.clear()
        return created


# ---------------------------------------------------------------------------
# Architectural Wall / Opening / Roof / Signage Primitives
# ---------------------------------------------------------------------------
def add_facade_box(G, part, mat_key, axis, fixed_val, out_sign, s0, s1, d0, d1, z0, z1):
    a, b = min(s0, s1), max(s0, s1)
    p0 = fixed_val + out_sign * d0
    p1 = fixed_val + out_sign * d1
    fa, fb = min(p0, p1), max(p0, p1)
    if axis == "u":
        G.box_uv(part, mat_key, a, b, fa, fb, z0, z1)
    else:
        G.box_uv(part, mat_key, fa, fb, a, b, z0, z1)


def add_punched_wall(G, part, mat_key, axis, fixed_val, s0, s1, z0, z1, thickness, out_sign, openings):
    """Build true punched wall around exact rectangular openings (zero Z-fighting, real reveals!)."""
    xs = sorted({round(s0, 4), round(s1, 4)} |
                {round(x, 4) for o in openings for x in (o["sa"], o["sb"]) if s0 < x < s1})
    zs = sorted({round(z0, 4), round(z1, 4)} |
                {round(z, 4) for o in openings for z in (o["za"], o["zb"]) if z0 < z < z1})
    d0, d1 = -thickness, 0.0
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        xm = 0.5 * (xa + xb)
        if xb - xa < 1e-4:
            continue
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if zb - za < 1e-4:
                continue
            inside = any(o["sa"] - 1e-4 <= xm <= o["sb"] + 1e-4 and o["za"] - 1e-4 <= zm <= o["zb"] + 1e-4 for o in openings)
            if not inside:
                add_facade_box(G, part, mat_key, axis, fixed_val, out_sign, xa, xb, d0, d1, za, zb)


def add_window_unit(G, part, axis, fixed_val, out_sign, sc, w, za, zb,
                    cols=2, rows=3, sill=True, lintel=False, glass_mat="glass"):
    """Detailed deeply-recessed Purdue Collegiate Moderne dark-bronze multi-pane window unit."""
    sa, sb = sc - 0.5 * w, sc + 0.5 * w
    fw = 0.06
    d_in, d_out = -0.26, -0.14
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa, sb, d_in, d_out, za, za + fw)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa, sb, d_in, d_out, zb - fw, zb)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa, sa + fw, d_in, d_out, za + fw, zb - fw)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sb - fw, sb, d_in, d_out, za + fw, zb - fw)
    for c in range(1, cols):
        sm = sa + w * c / cols
        add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sm - 0.024, sm + 0.024, d_in + 0.02, d_out, za + fw, zb - fw)
    for r in range(1, rows):
        zm = za + (zb - za) * r / rows
        add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa + fw, sb - fw, d_in + 0.02, d_out, zm - 0.022, zm + 0.022)
    add_facade_box(G, part, glass_mat, axis, fixed_val, out_sign, sa + fw, sb - fw, d_in + 0.04, d_in + 0.055, za + fw, zb - fw)
    if sill:
        add_facade_box(G, part, "stone", axis, fixed_val, out_sign, sa - 0.06, sb + 0.06, -0.28, 0.08, za - 0.11, za + 0.01)
    if lintel:
        add_facade_box(G, part, "stone", axis, fixed_val, out_sign, sa - 0.06, sb + 0.06, -0.16, 0.05, zb, zb + 0.18)


def add_service_door(G, part, axis, fixed_val, out_sign, sc, w, z0, z1, double=True):
    """Recessed architectural exterior double/single door with dark bronze frame, 30% kickplate, vision lites & silver push-bars."""
    sa, sb = sc - 0.5 * w, sc + 0.5 * w
    d0, d1 = -0.24, -0.11
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa - 0.06, sa + 0.05, d0 - 0.02, 0.03, z0, z1 + 0.06)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sb - 0.05, sb + 0.06, d0 - 0.02, 0.03, z0, z1 + 0.06)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa - 0.06, sb + 0.06, d0 - 0.02, 0.03, z1 - 0.05, z1 + 0.06)
    z_kick = z0 + 0.30 * (z1 - z0)
    z_tr = z1 - 0.44
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa + 0.05, sb - 0.05, d0, d1, z0, z_kick)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa + 0.05, sb - 0.05, d0, d1, z_tr - 0.08, z_tr)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sa + 0.05, sa + 0.16, d0, d1, z_kick, z_tr - 0.08)
    add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sb - 0.16, sb - 0.05, d0, d1, z_kick, z_tr - 0.08)
    add_facade_box(G, part, "glass", axis, fixed_val, out_sign, sa + 0.16, sb - 0.16, d0 + 0.03, d1 - 0.03, z_kick, z_tr - 0.08)
    add_facade_box(G, part, "glass", axis, fixed_val, out_sign, sa + 0.05, sb - 0.05, d0 + 0.03, d1 - 0.03, z_tr, z1 - 0.05)
    if double:
        add_facade_box(G, part, "dark_metal", axis, fixed_val, out_sign, sc - 0.06, sc + 0.06, d0 - 0.01, d1 + 0.02, z0, z_tr)
        add_facade_box(G, part, "silver", axis, fixed_val, out_sign, sc - 0.16, sc - 0.10, d1, d1 + 0.06, z0 + 0.92, z0 + 1.24)
        add_facade_box(G, part, "silver", axis, fixed_val, out_sign, sc + 0.10, sc + 0.16, d1, d1 + 0.06, z0 + 0.92, z0 + 1.24)
    else:
        add_facade_box(G, part, "silver", axis, fixed_val, out_sign, sb - 0.24, sb - 0.12, d1, d1 + 0.06, z0 + 0.96, z0 + 1.02)


def add_3d_text_mesh(col, root, name, body, size, u, v, z, normal_uv, mat, extrude=0.018, space_char=1.5):
    curve = bpy.data.curves.new(name + "_curve", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.space_character = space_char
    curve.resolution_u = 4
    ob = bpy.data.objects.new(name, curve)
    col.objects.link(ob)
    nx = normal_uv[0] * UX + normal_uv[1] * VX
    ny = normal_uv[0] * UY + normal_uv[1] * VY
    n_vec = Vector((nx, ny, 0.0)).normalized()
    up_vec = Vector((0.0, 0.0, 1.0))
    right_vec = up_vec.cross(n_vec).normalized()
    rot_mat = Matrix((right_vec, up_vec, n_vec)).transposed()
    ob.matrix_world = Matrix.Translation(uvz_to_xyz(u, v, z)) @ rot_mat.to_4x4()
    ob.data.materials.append(mat)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.name = name + "_mesh"
    mob = bpy.data.objects.new(name, me)
    mob.matrix_world = ob.matrix_world.copy()
    col.objects.link(mob)
    if root is not None:
        mob.parent = root
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(curve, do_unlink=True)
    return mob


def offset_ortho_poly(poly_uv, d):
    """Exact mitered offset of a CCW axis-aligned polygon by outward distance d (+outward, -inward)."""
    n = len(poly_uv)
    norms = []
    for i in range(n):
        u0, v0 = poly_uv[i]
        u1, v1 = poly_uv[(i + 1) % n]
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        norms.append((dv / L, -du / L))  # right-hand outward normal for CCW polygon
    out = []
    for i in range(n):
        np_ = norms[(i - 1) % n]
        nc_ = norms[i]
        out.append((poly_uv[i][0] + d * (np_[0] + nc_[0]), poly_uv[i][1] + d * (np_[1] + nc_[1])))
    return out


def add_polygon_hipped_tile_roof(G, part, poly_uv, flat_deck_rects, z_eave, z_ridge,
                                 overhang=0.68, skirt_run=3.8, mem_mat="mem_light", dentils=True):
    """Seamless mitered hipped red clay-tile roof around ANY orthogonal CCW polygon (ZERO interior valleys or corner dots!)."""
    n = len(poly_uv)
    outer = offset_ortho_poly(poly_uv, overhang)
    outer_lip = offset_ortho_poly(poly_uv, overhang + 0.10)
    inner = offset_ortho_poly(poly_uv, -skirt_run)
    rim_out = offset_ortho_poly(poly_uv, -(skirt_run - 0.22))
    rim_in = offset_ortho_poly(poly_uv, -(skirt_run + 0.22))

    for i in range(n):
        j = (i + 1) % n
        # 1. Sloped red clay-tile roof skirt quad
        p0 = uvz_to_xyz(outer[i][0], outer[i][1], z_eave)
        p1 = uvz_to_xyz(outer[j][0], outer[j][1], z_eave)
        p2 = uvz_to_xyz(inner[j][0], inner[j][1], z_ridge)
        p3 = uvz_to_xyz(inner[i][0], inner[i][1], z_ridge)
        G.quad_3d(part, "roof_tile", p0, p1, p2, p3)

        # 2. Deep verdigris-patinated copper cornice fascia, drip lip & closed soffit (zero concave N-gon bugs!)
        q0 = uvz_to_xyz(outer[i][0], outer[i][1], z_eave - 0.42)
        q1 = uvz_to_xyz(outer[j][0], outer[j][1], z_eave - 0.42)
        w0 = uvz_to_xyz(poly_uv[i][0], poly_uv[i][1], z_eave - 0.42)
        w1 = uvz_to_xyz(poly_uv[j][0], poly_uv[j][1], z_eave - 0.42)
        G.quad_3d(part, "verdigris", q0, q1, p1, p0)          # outer fascia vertical face
        G.quad_3d(part, "verdigris", w0, w1, q1, q0)          # underside soffit closing cleanly to brick wall!
        l0 = uvz_to_xyz(outer_lip[i][0], outer_lip[i][1], z_eave - 0.16)
        l1 = uvz_to_xyz(outer_lip[j][0], outer_lip[j][1], z_eave - 0.16)
        l2 = uvz_to_xyz(outer_lip[j][0], outer_lip[j][1], z_eave + 0.04)
        l3 = uvz_to_xyz(outer_lip[i][0], outer_lip[i][1], z_eave + 0.04)
        G.quad_3d(part, "verdigris", l0, l1, l2, l3)          # projecting copper crown lip
        G.quad_3d(part, "verdigris", p0, p1, l1, l0)          # underside of crown lip
        G.quad_3d(part, "verdigris", l3, l2, uvz_to_xyz(outer[j][0], outer[j][1], z_eave + 0.04),
                  uvz_to_xyz(outer[i][0], outer[i][1], z_eave + 0.04))

        # 3. Seamless mitered red clay-tile ridge coping ribbon (ZERO overlapping boxes!)
        ro0, ro1 = uvz_to_xyz(rim_out[i][0], rim_out[i][1], z_ridge + 0.10), uvz_to_xyz(rim_out[j][0], rim_out[j][1], z_ridge + 0.10)
        ri0, ri1 = uvz_to_xyz(rim_in[i][0], rim_in[i][1], z_ridge + 0.10), uvz_to_xyz(rim_in[j][0], rim_in[j][1], z_ridge + 0.10)
        rob0, rob1 = uvz_to_xyz(rim_out[i][0], rim_out[i][1], z_ridge - 0.08), uvz_to_xyz(rim_out[j][0], rim_out[j][1], z_ridge - 0.08)
        rib0, rib1 = uvz_to_xyz(rim_in[i][0], rim_in[i][1], z_ridge - 0.08), uvz_to_xyz(rim_in[j][0], rim_in[j][1], z_ridge - 0.08)
        G.quad_3d(part, "roof_tile", ro0, ro1, ri1, ri0)
        G.quad_3d(part, "roof_tile", rob0, rob1, ro1, ro0)
        G.quad_3d(part, "roof_tile", ri0, ri1, rib1, rib0)

        # 4. Verdigris dentil brackets tucked cleanly beneath soffit along every perimeter edge
        if dentils:
            u0, v0 = poly_uv[i]
            u1, v1 = poly_uv[j]
            du, dv = u1 - u0, v1 - v0
            L = math.hypot(du, dv)
            nx, ny = dv / L, -du / L
            cnt = max(2, int(L / 0.88))
            for k in range(cnt):
                f = (k + 0.5) / cnt
                bu, bv = u0 + du * f + nx * 0.24, v0 + dv * f + ny * 0.24
                if abs(du) > abs(dv):
                    G.box_uv(part, "verdigris", bu - 0.07, bu + 0.07, bv - 0.18, bv + 0.18, z_eave - 0.58, z_eave - 0.40)
                else:
                    G.box_uv(part, "verdigris", bu - 0.18, bu + 0.18, bv - 0.07, bv + 0.07, z_eave - 0.58, z_eave - 0.40)

    # 5. Clean non-overlapping flat inner membrane deck rectangles tucked just below ridge rim
    for (ru0, ru1, rv0, rv1) in flat_deck_rects:
        G.box_uv(part, mem_mat, ru0, ru1, rv0, rv1, z_ridge - 0.28, z_ridge - 0.04)


# ---------------------------------------------------------------------------
# EXTERIOR BUILDER (1941 Main Wing + SE Wing + MSEE Skybridge + 1960s NW Block + Twin Lecture Block + SW Annex)
# ---------------------------------------------------------------------------
def build_exterior(G, col, root, mats):
    # =======================================================================
    # 1. 1941 NE MAIN NORTHWESTERN AVE FRONTAGE (v = V_NE = 25.20, u in [-14.68, 53.08], 19 exact bays!)
    # =======================================================================
    u_c = 19.20
    pitch = 3.40
    ne_ops = []
    for k in range(-9, 10):
        bu = u_c + k * pitch
        # 3rd floor attic windows across ALL 19 bays (wiki_phys_2016_01.jpg!)
        ne_ops.append({"sa": bu - 0.90, "sb": bu + 0.90, "za": 11.65, "zb": 13.55})
        if k in (-1, 0, 1):
            # 3 Central Art Deco Portals (Z=0.16..2.65) + 3 soaring 2-story fluted glass-block columns (Z=3.25..10.25)!
            ne_ops.append({"sa": bu - 0.96, "sb": bu + 0.96, "za": 0.16, "zb": 2.65})
            ne_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 3.25, "zb": 10.25})
        else:
            # 8 left + 8 right bays: exposed Ground basement + tall 1F & 2F windows!
            ne_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 0.55, "zb": 1.85})
            ne_ops.append({"sa": bu - 0.90, "sb": bu + 0.90, "za": 3.15, "zb": 6.15})
            ne_ops.append({"sa": bu - 0.90, "sb": bu + 0.90, "za": 7.20, "zb": 10.15})

    add_punched_wall(G, "Ext_NE_1941", "brick", "u", V_NE, U_1941_NW, U_1941_SE, 0.0, Z_EAVE, W_TH, +1, ne_ops)

    for k in range(-9, 10):
        bu = u_c + k * pitch
        add_window_unit(G, "Ext_NE_Win", "u", V_NE, +1, bu, 1.80, 11.65, 13.55, cols=2, rows=2, sill=False)
        if k in (-1, 0, 1):
            # Recessed Art Deco dark-bronze entrance double door
            add_service_door(G, "Ext_NE_Portals", "u", V_NE, +1, bu, 1.92, 0.16, 2.65, double=True)
            # Pale Indiana limestone portal surround jambs + projecting fluted Art Deco entrance hood + crest finial!
            add_facade_box(G, "Ext_NE_Portals", "stone", "u", V_NE, +1, bu - 1.24, bu - 0.94, -0.04, 0.24, 0.16, 2.75)
            add_facade_box(G, "Ext_NE_Portals", "stone", "u", V_NE, +1, bu + 0.94, bu + 1.24, -0.04, 0.24, 0.16, 2.75)
            add_facade_box(G, "Ext_NE_Portals", "stone", "u", V_NE, +1, bu - 1.38, bu + 1.38, -0.04, 0.68, 2.75, 3.18)
            add_facade_box(G, "Ext_NE_Portals", "stone", "u", V_NE, +1, bu - 1.44, bu + 1.44, -0.04, 0.74, 3.10, 3.22)
            add_facade_box(G, "Ext_NE_Portals", "stone", "u", V_NE, +1, bu - 0.42, bu + 0.42, 0.12, 0.56, 3.22, 3.44)  # Art Deco hood crest
            # Soaring 2-story fluted translucent glass-block column (6x20 visual rhythm, wiki_phys_2016_01.jpg!)
            add_facade_box(G, "Ext_NE_GlassBlock", "dark_metal", "u", V_NE, +1, bu - 0.88, bu + 0.88, -0.22, -0.10, 3.25, 3.33)
            add_facade_box(G, "Ext_NE_GlassBlock", "dark_metal", "u", V_NE, +1, bu - 0.88, bu + 0.88, -0.22, -0.10, 10.17, 10.25)
            add_facade_box(G, "Ext_NE_GlassBlock", "glass_block", "u", V_NE, +1, bu - 0.84, bu + 0.84, -0.19, -0.11, 3.33, 10.17)
            for m_r in (4.95, 6.65, 8.40):
                add_facade_box(G, "Ext_NE_GlassBlock", "dark_metal", "u", V_NE, +1, bu - 0.86, bu + 0.86, -0.14, -0.09, m_r - 0.025, m_r + 0.025)
        else:
            add_window_unit(G, "Ext_NE_Win", "u", V_NE, +1, bu, 1.76, 0.55, 1.85, cols=2, rows=1, sill=True)
            add_window_unit(G, "Ext_NE_Win", "u", V_NE, +1, bu, 1.80, 3.15, 6.15, cols=2, rows=3, sill=True)
            add_window_unit(G, "Ext_NE_Win", "u", V_NE, +1, bu, 1.80, 7.20, 10.15, cols=2, rows=3, sill=True)
            # Darker recessed brick spandrel panel between 1F & 2F (matches wiki_phys_2016_01.jpg!)
            add_facade_box(G, "Ext_NE_Trim", "brick_spandrel", "u", V_NE, +1, bu - 0.90, bu + 0.90, -0.08, -0.02, 6.18, 7.08)

    # Vertical 2-story projecting brick piers between every bay on 1F & 2F (u_c + (k+0.5)*pitch)
    for k in range(-10, 10):
        pu = u_c + (k + 0.5) * pitch
        if U_1941_NW + 0.2 <= pu <= U_1941_SE - 0.2:
            add_facade_box(G, "Ext_NE_Trim", "brick", "u", V_NE, +1, pu - 0.42, pu + 0.42, -0.02, 0.11, 2.50, 10.35)

    # Continuous pale Indiana limestone horizontal bands (water table, 2F/3F entablature & 3F sill!)
    p_left = u_c - 1.5 * pitch - 0.10
    p_right = u_c + 1.5 * pitch + 0.10
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, U_1941_NW - 0.08, p_left, -0.02, 0.13, 0.0, 0.42)
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, p_right, U_1941_SE + 0.08, -0.02, 0.13, 0.0, 0.42)
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, U_1941_NW - 0.08, p_left, -0.02, 0.15, 2.05, 2.50)
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, p_right, U_1941_SE + 0.08, -0.02, 0.15, 2.05, 2.50)
    # 2F/3F Entablature + Central PHYSICS Limestone Panel + 4 Art Deco Stepped Crests + 4 Greek-Key Square Plaques!
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, U_1941_NW - 0.08, U_1941_SE + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, U_1941_NW - 0.08, U_1941_SE + 0.08, -0.02, 0.18, 11.35, 11.65)
    add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, p_left - 0.35, p_right + 0.35, -0.02, 0.22, 10.35, 11.65)
    # 4 Art Deco stepped/scalloped stone crests rising above the 4 central piers (wiki_phys_2016_01.jpg!)
    for ck in (-1.5, -0.5, 0.5, 1.5):
        cu = u_c + ck * pitch
        add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, cu - 0.46, cu + 0.46, 0.02, 0.25, 11.65, 11.98)
        add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, cu - 0.28, cu + 0.28, 0.02, 0.25, 11.98, 12.16)
    # 4 Carved Greek-key / spiral square limestone medallions flanking the PHYSICS panel (k in -3,-2,+2,+3)
    for mk in (-3, -2, 2, 3):
        mu = u_c + mk * pitch
        add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, mu - 0.28, mu + 0.28, 0.0, 0.14, 10.76, 11.28)
        add_facade_box(G, "Ext_NE_Trim", "stone_dark", "u", V_NE, +1, mu - 0.18, mu + 0.18, 0.13, 0.155, 10.86, 11.18)
        add_facade_box(G, "Ext_NE_Trim", "stone", "u", V_NE, +1, mu - 0.10, mu + 0.10, 0.145, 0.17, 10.94, 11.10)
    # Crisp 3D Carved "PHYSICS" Sign on Central Limestone Panel
    add_3d_text_mesh(col, root, "PHYS_Sign_Northwestern", "PHYSICS", 0.68, u_c, V_NE + 0.225, 11.02, (0, 1),
                     mats["stone_dark"], extrude=0.018, space_char=1.85)
    # Twin verdigris-copper vertical rain downspouts flanking bays +/-5.5 (facade_detail_review.png)
    for dk in (-5.5, 5.5):
        G.cyl_uv("Ext_NE_Trim", "verdigris", u_c + dk * pitch, V_NE + 0.15, 0.0, Z_EAVE - 0.3, 0.075, 8)
    # Grounded NE Limestone Entrance Plaza (z=-0.18..+0.16m, ZERO floating gap!) + Twin Bronze Lamp Posts
    add_facade_box(G, "Ext_NE_Entry", "concrete", "u", V_NE, +1, p_left - 1.5, p_right + 1.5, 0.0, 5.2, -0.18, 0.16)
    add_facade_box(G, "Ext_NE_Entry", "stone", "u", V_NE, +1, p_left - 1.5, p_right + 1.5, 5.2, 5.65, -0.18, 0.08)
    for lu in (p_left - 0.9, p_right + 0.9):
        G.cyl_uv("Ext_NE_Entry", "dark_metal", lu, V_NE + 1.8, 0.16, 3.20, 0.065, 8)
        G.cyl_uv("Ext_NE_Entry", "ext_lamp", lu, V_NE + 1.8, 3.20, 3.68, 0.14, 8)
        G.cyl_uv("Ext_NE_Entry", "dark_metal", lu, V_NE + 1.8, 3.68, 3.84, 0.18, 8)

    # =======================================================================
    # 2. 1941 SE FACADE FACING MSEE (u = U_1941_SE = 53.08, v in [-29.92, 25.20], 15 exact bays + MSEE Skybridge!)
    # =======================================================================
    se_vs = [22.1 - k * 3.40 for k in range(15)]  # bays 0..4 NE of bridge, bay 5 = v=5.10 (skybridge & SE portal!), bays 6..14 SW
    se_ops = []
    for idx, bv in enumerate(se_vs):
        se_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 11.65, "zb": 13.55})
        if idx == 5:
            # Ground/1F SE Entrance Portal directly below MSEE Skybridge + 2F Skybridge opening (henneman_2019_phys.jpg!)
            se_ops.append({"sa": bv - 1.15, "sb": bv + 1.15, "za": 0.20, "zb": 3.20})
            se_ops.append({"sa": bv - 2.10, "sb": bv + 2.10, "za": Z_2, "zb": Z_2 + 3.15})
        else:
            se_ops.append({"sa": bv - 0.86, "sb": bv + 0.86, "za": 0.55, "zb": 1.85})
            se_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 3.15, "zb": 6.15})
            se_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 7.20, "zb": 10.15})

    add_punched_wall(G, "Ext_SE_1941", "brick", "v", U_1941_SE, V_SE_SW, V_NE, 0.0, Z_EAVE, W_TH, +1, se_ops)
    for idx, bv in enumerate(se_vs):
        add_window_unit(G, "Ext_SE_Win", "v", U_1941_SE, +1, bv, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)
        if idx == 5:
            # Limestone-framed SE Entrance Portal & Stoop directly beneath skybridge (henneman_2019_phys.jpg!)
            add_service_door(G, "Ext_SE_Portal", "v", U_1941_SE, +1, bv, 2.30, 0.20, 3.20, double=True)
            add_facade_box(G, "Ext_SE_Portal", "stone", "v", U_1941_SE, +1, bv - 1.55, bv - 1.15, -0.02, 0.22, 0.20, 3.45)
            add_facade_box(G, "Ext_SE_Portal", "stone", "v", U_1941_SE, +1, bv + 1.15, bv + 1.55, -0.02, 0.22, 0.20, 3.45)
            add_facade_box(G, "Ext_SE_Portal", "stone", "v", U_1941_SE, +1, bv - 1.65, bv + 1.65, -0.02, 0.35, 3.20, 3.65)
            add_facade_box(G, "Ext_SE_Portal", "stone", "v", U_1941_SE, +1, bv - 2.2, bv + 2.2, 0.0, 2.6, -0.18, 0.20)
        else:
            add_window_unit(G, "Ext_SE_Win", "v", U_1941_SE, +1, bv, 1.72, 0.55, 1.85, cols=2, rows=1, sill=True)
            add_window_unit(G, "Ext_SE_Win", "v", U_1941_SE, +1, bv, 1.76, 3.15, 6.15, cols=2, rows=3, sill=True)
            add_window_unit(G, "Ext_SE_Win", "v", U_1941_SE, +1, bv, 1.76, 7.20, 10.15, cols=2, rows=3, sill=True)
            add_facade_box(G, "Ext_SE_Trim", "brick_spandrel", "v", U_1941_SE, +1, bv - 0.88, bv + 0.88, -0.08, -0.02, 6.18, 7.08)

    for k in range(16):
        pv = 23.80 - k * 3.40
        if V_SE_SW + 0.3 <= pv <= V_NE - 0.3:
            add_facade_box(G, "Ext_SE_Trim", "brick", "v", U_1941_SE, +1, pv - 0.40, pv + 0.40, -0.02, 0.10, 2.50, 10.35)
    add_facade_box(G, "Ext_SE_Trim", "stone", "v", U_1941_SE, +1, V_SE_SW - 0.08, V_NE + 0.08, -0.02, 0.13, 0.0, 0.42)
    add_facade_box(G, "Ext_SE_Trim", "stone", "v", U_1941_SE, +1, V_SE_SW - 0.08, V_NE + 0.08, -0.02, 0.15, 2.05, 2.50)
    add_facade_box(G, "Ext_SE_Trim", "stone", "v", U_1941_SE, +1, V_SE_SW - 0.08, V_NE + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_SE_Trim", "stone", "v", U_1941_SE, +1, V_SE_SW - 0.08, V_NE + 0.08, -0.02, 0.18, 11.35, 11.65)
    # Stepped Art Deco crests on central SE bays (wiki_phys_historic_77516.jpg!)
    for idx_c in range(3, 9):
        cv = se_vs[idx_c] + 1.70
        add_facade_box(G, "Ext_SE_Trim", "stone", "v", U_1941_SE, +1, cv - 0.38, cv + 0.38, 0.0, 0.22, 11.65, 11.96)
    G.cyl_uv("Ext_SE_Trim", "verdigris", U_1941_SE + 0.15, V_NE - 0.85, 0.0, Z_EAVE - 0.3, 0.075, 8)

    # 2B. 2ND-FLOOR GLAZED DIAGONAL-TRUSS MSEE PEDESTRIAN SKYBRIDGE (u in [53.08, 69.80], v in [2.6, 7.6], henneman_2019_phys.jpg!)
    v_br_c = se_vs[5]  # 5.10 m!
    u_br0, u_br1 = U_1941_SE - 0.20, 69.60
    # Lower dark bronze deck fascia + walkable interior terrazzo floor + pitched dark patinated standing-seam roof!
    G.box_uv("Ext_Skybridge", "dark_metal", u_br0, u_br1, v_br_c - 2.35, v_br_c + 2.35, Z_2 - 0.58, Z_2 - 0.02)
    G.box_uv("Int_Skybridge", "int_terrazzo", u_br0 - 0.4, u_br1 - 0.1, v_br_c - 2.15, v_br_c + 2.15, Z_2 - 0.02, Z_2 + 0.02)
    G.box_uv("Ext_Skybridge", "verdigris", u_br0, u_br1 + 0.15, v_br_c - 2.48, v_br_c + 2.48, Z_2 + 3.12, Z_2 + 3.36)
    p_l0 = uvz_to_xyz(u_br0, v_br_c - 2.48, Z_2 + 3.36); p_l1 = uvz_to_xyz(u_br1 + 0.15, v_br_c - 2.48, Z_2 + 3.36)
    p_r0 = uvz_to_xyz(u_br0, v_br_c + 2.48, Z_2 + 3.36); p_r1 = uvz_to_xyz(u_br1 + 0.15, v_br_c + 2.48, Z_2 + 3.36)
    p_t0 = uvz_to_xyz(u_br0, v_br_c, Z_2 + 4.10); p_t1 = uvz_to_xyz(u_br1 + 0.15, v_br_c, Z_2 + 4.10)
    G.quad_3d("Ext_Skybridge", "verdigris", p_l0, p_l1, p_t1, p_t0)
    G.quad_3d("Ext_Skybridge", "verdigris", p_r1, p_r0, p_t0, p_t1)
    G.poly_3d("Ext_Skybridge", "verdigris", [p_l1, p_r1, p_t1])
    # Crystal-clear skybridge side glass + sealed glazed MSEE arrival bulkhead & double vestibule doors at far SE end!
    G.box_uv("Ext_Skybridge", "glass", u_br0 + 0.1, u_br1, v_br_c - 2.26, v_br_c - 2.22, Z_2, Z_2 + 3.12)
    G.box_uv("Ext_Skybridge", "glass", u_br0 + 0.1, u_br1, v_br_c + 2.22, v_br_c + 2.26, Z_2, Z_2 + 3.12)
    # Sealed MSEE Arrival Bulkhead Cap at u = u_br1 (dark-bronze framing, double glazed doors, stainless push-bars, EXIT sign & frosted vestibule!)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.14, u_br1 + 0.14, v_br_c - 2.34, v_br_c - 1.05, Z_2 - 0.02, Z_2 + 3.14)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.14, u_br1 + 0.14, v_br_c + 1.05, v_br_c + 2.34, Z_2 - 0.02, Z_2 + 3.14)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.14, u_br1 + 0.14, v_br_c - 1.05, v_br_c + 1.05, Z_2 + 2.22, Z_2 + 2.36)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.14, u_br1 + 0.14, v_br_c - 1.05, v_br_c + 1.05, Z_2 + 3.00, Z_2 + 3.14)
    # Double door leaves (dark-bronze stiles/kickplates + glass vision lites + brushed silver push-bars) + glass transom
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.06, u_br1 + 0.04, v_br_c - 1.05, v_br_c + 1.05, Z_2, Z_2 + 0.55)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.06, u_br1 + 0.04, v_br_c - 0.05, v_br_c + 0.05, Z_2, Z_2 + 2.22)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.06, u_br1 + 0.04, v_br_c - 1.05, v_br_c - 0.92, Z_2 + 0.55, Z_2 + 2.22)
    G.box_uv("Ext_Skybridge", "dark_metal", u_br1 - 0.06, u_br1 + 0.04, v_br_c + 0.92, v_br_c + 1.05, Z_2 + 0.55, Z_2 + 2.22)
    G.box_uv("Ext_Skybridge", "glass_block", u_br1 + 0.02, u_br1 + 0.10, v_br_c - 0.92, v_br_c + 0.92, Z_2 + 0.55, Z_2 + 2.22)
    G.box_uv("Ext_Skybridge", "glass_block", u_br1 + 0.02, u_br1 + 0.10, v_br_c - 1.05, v_br_c + 1.05, Z_2 + 2.36, Z_2 + 3.00)
    G.box_uv("Ext_Skybridge", "silver", u_br1 - 0.12, u_br1 - 0.06, v_br_c - 0.86, v_br_c - 0.12, Z_2 + 0.96, Z_2 + 1.03)
    G.box_uv("Ext_Skybridge", "silver", u_br1 - 0.12, u_br1 - 0.06, v_br_c + 0.12, v_br_c + 0.86, Z_2 + 0.96, Z_2 + 1.03)
    G.box_uv("Int_Skybridge", "int_scope_wave", u_br1 - 0.16, u_br1 - 0.12, v_br_c - 0.24, v_br_c + 0.24, Z_2 + 2.42, Z_2 + 2.62)  # green EXIT sign!
    # Exterior stainless pull handles on far SE MSEE arrival double doors (clean glazed bulkhead from both sides!)
    G.box_uv("Ext_Skybridge", "silver", u_br1 + 0.08, u_br1 + 0.14, v_br_c - 0.18, v_br_c - 0.12, Z_2 + 0.96, Z_2 + 1.28)
    G.box_uv("Ext_Skybridge", "silver", u_br1 + 0.08, u_br1 + 0.14, v_br_c + 0.12, v_br_c + 0.18, Z_2 + 0.96, Z_2 + 1.28)
    n_tr = 6
    du_tr = (u_br1 - u_br0) / n_tr
    for k in range(n_tr + 1):
        uk = u_br0 + k * du_tr
        for sv_s in (v_br_c - 2.28, v_br_c + 2.28):
            G.box_uv("Ext_Skybridge", "dark_metal", uk - 0.08, uk + 0.08, sv_s - 0.08, sv_s + 0.08, Z_2 - 0.05, Z_2 + 3.16)
        if k < n_tr:
            u_next = uk + du_tr
            za_d, zb_d = (Z_2 + 0.05, Z_2 + 3.05) if k % 2 == 0 else (Z_2 + 3.05, Z_2 + 0.05)
            for sv_s in (v_br_c - 2.12, v_br_c + 2.12):
                q0 = uvz_to_xyz(uk, sv_s - 0.07, za_d); q1 = uvz_to_xyz(uk, sv_s + 0.07, za_d)
                q2 = uvz_to_xyz(u_next, sv_s + 0.07, zb_d); q3 = uvz_to_xyz(u_next, sv_s - 0.07, zb_d)
                G.quad_3d("Ext_Skybridge", "dark_metal", q0, q1, q2, q3)
                G.quad_3d("Ext_Skybridge", "dark_metal", q0 + Vector((0, 0, 0.16)), q3 + Vector((0, 0, 0.16)),
                          q2 + Vector((0, 0, 0.16)), q1 + Vector((0, 0, 0.16)))
    # Interior skybridge handrails & linear ceiling LEDs
    G.box_uv("Int_Skybridge", "silver", u_br0, u_br1 - 0.2, v_br_c - 1.98, v_br_c - 1.92, Z_2 + 0.94, Z_2 + 1.00)
    G.box_uv("Int_Skybridge", "silver", u_br0, u_br1 - 0.2, v_br_c + 1.92, v_br_c + 1.98, Z_2 + 0.94, Z_2 + 1.00)
    G.box_uv("Int_Skybridge", "int_ceiling", u_br0, u_br1, v_br_c - 2.20, v_br_c + 2.20, Z_2 + 3.04, Z_2 + 3.12)
    for k in range(3):
        ul = u_br0 + 2.8 + k * 5.2
        G.box_uv("Int_Skybridge_LED", "int_led", ul - 1.3, ul + 1.3, v_br_c - 0.09, v_br_c + 0.09, Z_2 + 2.94, Z_2 + 3.02)

    # =======================================================================
    # 3. 1941 SE SW END + PHYS 112/114 TWIN LECTURE HALL BLOCK (v = V_SE_SW = -29.92, u in [15.68, 53.08])
    # =======================================================================
    # 3A. SE 4-story wing SW end (u in [39.50, 53.08], 4 bays!)
    se_sw_us = [41.5, 44.7, 47.9, 51.1]
    se_sw_ops = []
    for idx, bu in enumerate(se_sw_us):
        if idx == 1:
            se_sw_ops.append({"sa": bu - 1.05, "sb": bu + 1.05, "za": 0.0, "zb": 2.40})
        else:
            se_sw_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 0.55, "zb": 1.85})
        se_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 3.15, "zb": 6.15})
        se_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 7.20, "zb": 10.15})
        se_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 11.65, "zb": 13.55})
    add_punched_wall(G, "Ext_SE_SWEnd", "brick", "u", V_SE_SW, U_SE_IN, U_1941_SE, 0.0, Z_EAVE, W_TH, -1, se_sw_ops)
    for idx, bu in enumerate(se_sw_us):
        if idx == 1:
            add_service_door(G, "Ext_SE_SWEnd", "u", V_SE_SW, -1, bu, 2.10, 0.0, 2.40, double=True)
        else:
            add_window_unit(G, "Ext_SE_Win", "u", V_SE_SW, -1, bu, 1.72, 0.55, 1.85, cols=2, rows=1)
        add_window_unit(G, "Ext_SE_Win", "u", V_SE_SW, -1, bu, 1.76, 3.15, 6.15, cols=2, rows=3)
        add_window_unit(G, "Ext_SE_Win", "u", V_SE_SW, -1, bu, 1.76, 7.20, 10.15, cols=2, rows=3)
        add_window_unit(G, "Ext_SE_Win", "u", V_SE_SW, -1, bu, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)
    add_facade_box(G, "Ext_SE_Trim", "stone", "u", V_SE_SW, -1, U_SE_IN - 0.08, U_1941_SE + 0.08, -0.02, 0.14, 2.05, 2.50)
    add_facade_box(G, "Ext_SE_Trim", "stone", "u", V_SE_SW, -1, U_SE_IN - 0.08, U_1941_SE + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_SE_Trim", "stone", "u", V_SE_SW, -1, U_SE_IN - 0.08, U_1941_SE + 0.08, -0.02, 0.18, 11.35, 11.65)

    # 3B. PHYS 112 & PHYS 114 Twin Lecture Hall Block (u in [15.68, 39.50], v in [-29.92, 7.23], Z=0..11.85m!)
    lec_sw_ops = [
        {"sa": 20.0, "sb": 22.2, "za": 0.0, "zb": 2.45},
        {"sa": 33.2, "sb": 35.4, "za": 0.0, "zb": 2.45},
    ]
    for lu in (19.0, 23.2, 27.4, 31.6, 35.8):
        lec_sw_ops.append({"sa": lu - 1.15, "sb": lu + 1.15, "za": 8.40, "zb": 10.25})
    add_punched_wall(G, "Ext_LecBlock", "brick", "u", V_SE_SW, U_LEC_NW, U_SE_IN, 0.0, Z_LEC_PARAPET, W_TH, -1, lec_sw_ops)
    add_service_door(G, "Ext_LecBlock", "u", V_SE_SW, -1, 21.1, 2.20, 0.0, 2.45, double=True)
    add_service_door(G, "Ext_LecBlock", "u", V_SE_SW, -1, 34.3, 2.20, 0.0, 2.45, double=True)
    for lu in (19.0, 23.2, 27.4, 31.6, 35.8):
        add_window_unit(G, "Ext_LecBlock", "u", V_SE_SW, -1, lu, 2.30, 8.40, 10.25, cols=3, rows=2)
    add_facade_box(G, "Ext_LecBlock", "stone", "u", V_SE_SW, -1, U_LEC_NW, U_SE_IN, -0.02, 0.14, 2.05, 2.50)
    add_facade_box(G, "Ext_LecBlock", "stone", "u", V_SE_SW, -1, U_LEC_NW - 0.06, U_SE_IN + 0.06, -0.46, 0.10, Z_LEC_PARAPET, Z_LEC_PARAPET + 0.16)
    # NW wall of Lecture Block facing open courtyard lightwell (u = U_LEC_NW = 15.68, v in [-29.92, 7.23])
    lec_nw_ops = []
    for lv in (-25.5, -20.5, -15.5, -10.5, -5.5, -0.5, 4.0):
        lec_nw_ops.append({"sa": lv - 1.10, "sb": lv + 1.10, "za": 8.40, "zb": 10.25})
        if lv < -12.0:
            lec_nw_ops.append({"sa": lv - 1.00, "sb": lv + 1.00, "za": 0.55, "zb": 1.95})
    add_punched_wall(G, "Ext_LecBlock", "brick", "v", U_LEC_NW, V_SE_SW, V_NE_IN, 0.0, Z_LEC_PARAPET, W_TH, -1, lec_nw_ops)
    for lv in (-25.5, -20.5, -15.5, -10.5, -5.5, -0.5, 4.0):
        add_window_unit(G, "Ext_LecBlock", "v", U_LEC_NW, -1, lv, 2.20, 8.40, 10.25, cols=3, rows=2)
        if lv < -12.0:
            add_window_unit(G, "Ext_LecBlock", "v", U_LEC_NW, -1, lv, 2.00, 0.55, 1.95, cols=2, rows=1)
    add_facade_box(G, "Ext_LecBlock", "stone", "v", U_LEC_NW, -1, V_SE_SW, V_NE_IN, -0.46, 0.10, Z_LEC_PARAPET, Z_LEC_PARAPET + 0.16)
    # Light-gray flat roof over PHYS 112 & PHYS 114 Twin Lecture Halls (exact match to aerial_world_imagery.png!)
    G.box_uv("Ext_LecRoof", "mem_light", U_LEC_NW + 0.1, U_SE_IN + 0.2, V_SE_SW + 0.1, V_NE_IN + 0.2, Z_LEC_ROOF - 0.25, Z_LEC_ROOF)
    G.box_uv("Ext_LecRoof", "mech", 24.5, 30.5, -15.5, -11.0, Z_LEC_ROOF, Z_LEC_ROOF + 1.15)  # central HVAC deck unit
    G.box_uv("Ext_LecRoof", "mech", 18.2, 21.0, -24.5, -22.2, Z_LEC_ROOF, Z_LEC_ROOF + 0.90)

    # Inner courtyard walls of 1941 NE Bar (v = V_NE_IN = 7.23, u in [-14.68, 39.50]) & SE Wing (u = U_SE_IN = 39.50, v in [-29.92, 7.23])
    ne_in_ops = []
    # Indoor passage openings from NE bar into PHYS 112/114 on 1F (u in [18..22] & [32..36]) & Ground!
    ne_in_ops.append({"sa": 18.0, "sb": 22.0, "za": Z_1, "zb": Z_1 + 2.65})
    ne_in_ops.append({"sa": 31.5, "sb": 35.5, "za": Z_1, "zb": Z_1 + 2.65})
    ne_in_ops.append({"sa": 24.5, "sb": 27.5, "za": 0.0, "zb": 2.40})
    for bu in (-11.0, -7.2, -3.4, 0.4, 4.2, 8.0, 11.8, 17.5, 22.5, 27.5, 32.5, 36.5):
        ne_in_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 11.85, "zb": 13.55})
        if bu < 14.5:
            ne_in_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 7.20, "zb": 10.15})
            if bu > 0.0:
                ne_in_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 3.15, "zb": 6.15})
                ne_in_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 0.55, "zb": 1.85})
    add_punched_wall(G, "Ext_Court_NE", "brick", "u", V_NE_IN, U_1941_NW, U_SE_IN, 0.0, Z_EAVE, W_TH, -1, ne_in_ops)
    for bu in (-11.0, -7.2, -3.4, 0.4, 4.2, 8.0, 11.8, 17.5, 22.5, 27.5, 32.5, 36.5):
        add_window_unit(G, "Ext_Court_Win", "u", V_NE_IN, -1, bu, 1.72, 11.85, 13.55, cols=2, rows=2, sill=False)
        if bu < 14.5:
            add_window_unit(G, "Ext_Court_Win", "u", V_NE_IN, -1, bu, 1.72, 7.20, 10.15, cols=2, rows=3)
            if bu > 0.0:
                add_window_unit(G, "Ext_Court_Win", "u", V_NE_IN, -1, bu, 1.72, 3.15, 6.15, cols=2, rows=3)
                add_window_unit(G, "Ext_Court_Win", "u", V_NE_IN, -1, bu, 1.72, 0.55, 1.85, cols=2, rows=1)
    # SE inner wall above PHYS 112/114 roof (3F windows facing over flat lecture hall roof!) + Ground/1F indoor doorways
    se_in_ops = [
        {"sa": -12.0, "sb": -9.0, "za": 0.0, "zb": 2.40},
        {"sa": -22.0, "sb": -19.0, "za": Z_1, "zb": Z_1 + 2.65},
    ]
    for bv in (-26.0, -21.0, -16.0, -11.0, -6.0, -1.0, 4.0):
        se_in_ops.append({"sa": bv - 0.86, "sb": bv + 0.86, "za": 11.85, "zb": 13.55})
    add_punched_wall(G, "Ext_Court_SE", "brick", "v", U_SE_IN, V_SE_SW, V_NE_IN, 0.0, Z_EAVE, W_TH, -1, se_in_ops)
    for bv in (-26.0, -21.0, -16.0, -11.0, -6.0, -1.0, 4.0):
        add_window_unit(G, "Ext_Court_Win", "v", U_SE_IN, -1, bv, 1.72, 11.85, 13.55, cols=2, rows=2, sill=False)

    # =======================================================================
    # 4. 1960s NW RESEARCH ADDITION BLOCK (u in [-57.15, -14.68], v in [-21.93, 25.04] + NE notch & SW step!)
    # =======================================================================
    # 4A. NW Block NE Street-Facing Wall (v = V_NW_NE = 25.04, u in [-57.15, -24.46], 9 exact bays!)
    nw_ne_us = [-54.2 + k * 3.40 for k in range(9)]
    nw_ne_ops = []
    for bu in nw_ne_us:
        nw_ne_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 0.55, "zb": 1.85})
        nw_ne_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 3.15, "zb": 6.15})
        nw_ne_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 7.20, "zb": 10.15})
        nw_ne_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 11.65, "zb": 13.55})
    add_punched_wall(G, "Ext_NWAdd_NE", "brick", "u", V_NW_NE, U_NW_OUT, U_NOTCH_NW, 0.0, Z_EAVE, W_TH, +1, nw_ne_ops)
    for bu in nw_ne_us:
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_NE, +1, bu, 1.72, 0.55, 1.85, cols=2, rows=1)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_NE, +1, bu, 1.76, 3.15, 6.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_NE, +1, bu, 1.76, 7.20, 10.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_NE, +1, bu, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_NE, +1, U_NW_OUT - 0.08, U_NOTCH_NW + 0.08, -0.02, 0.14, 0.0, 0.42)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_NE, +1, U_NW_OUT - 0.08, U_NOTCH_NW + 0.08, -0.02, 0.15, 2.05, 2.50)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_NE, +1, U_NW_OUT - 0.08, U_NOTCH_NW + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_NE, +1, U_NW_OUT - 0.08, U_NOTCH_NW + 0.08, -0.02, 0.18, 11.35, 11.65)

    # 4B. NE Street Notch walls (u = -24.46, v in [16.52, 25.04]; v = 16.52, u in [-24.46, -14.68]; u = -14.68, v in [16.52, 25.20])
    for wall_nm, ax, fval, osgn, s0, s1, bpos in [
        ("Ext_Notch_W", "v", U_NOTCH_NW, +1, V_NOTCH_NE, V_NW_NE, [19.0, 22.4]),
        ("Ext_Notch_N", "u", V_NOTCH_NE, +1, U_NOTCH_NW, U_1941_NW, [-21.4, -17.8]),
        ("Ext_Notch_E", "v", U_1941_NW, -1, V_NOTCH_NE, V_NE, [19.0, 22.4]),
    ]:
        nops = []
        for bp in bpos:
            nops.append({"sa": bp - 0.85, "sb": bp + 0.85, "za": 3.15, "zb": 6.15})
            nops.append({"sa": bp - 0.85, "sb": bp + 0.85, "za": 7.20, "zb": 10.15})
            nops.append({"sa": bp - 0.85, "sb": bp + 0.85, "za": 11.65, "zb": 13.55})
        add_punched_wall(G, wall_nm, "brick", ax, fval, s0, s1, 0.0, Z_EAVE, W_TH, osgn, nops)
        for bp in bpos:
            add_window_unit(G, "Ext_NWAdd_Win", ax, fval, osgn, bp, 1.70, 3.15, 6.15, cols=2, rows=3)
            add_window_unit(G, "Ext_NWAdd_Win", ax, fval, osgn, bp, 1.70, 7.20, 10.15, cols=2, rows=3)
            add_window_unit(G, "Ext_NWAdd_Win", ax, fval, osgn, bp, 1.70, 11.65, 13.55, cols=2, rows=2, sill=False)
        add_facade_box(G, "Ext_NWAdd_Trim", "stone", ax, fval, osgn, s0, s1, -0.02, 0.15, 2.05, 2.50)
        add_facade_box(G, "Ext_NWAdd_Trim", "stone", ax, fval, osgn, s0, s1, -0.02, 0.16, 10.35, 10.68)
        add_facade_box(G, "Ext_NWAdd_Trim", "stone", ax, fval, osgn, s0, s1, -0.02, 0.18, 11.35, 11.65)

    # 4C. NW End Elevation Facing Armstrong Hall (u = U_NW_OUT = -57.15, v in [-21.93, 25.04], 12 bays + NW ADA Platform-Lift Vestibule!)
    nw_end_vs = [21.8 - k * 3.65 for k in range(12)]
    nw_end_ops = []
    for idx, bv in enumerate(nw_end_vs):
        if idx == 1:
            # NW Corner ADA Accessible Platform-Lift Entrance (verified Purdue Accessibility!) + 1F window above canopy!
            nw_end_ops.append({"sa": bv - 1.10, "sb": bv + 1.10, "za": 0.0, "zb": 2.65})
            nw_end_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 3.65, "zb": 6.15})
        else:
            nw_end_ops.append({"sa": bv - 0.86, "sb": bv + 0.86, "za": 0.55, "zb": 1.85})
            nw_end_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 3.15, "zb": 6.15})
        nw_end_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 7.20, "zb": 10.15})
        nw_end_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 11.65, "zb": 13.55})
    add_punched_wall(G, "Ext_NWAdd_End", "brick", "v", U_NW_OUT, V_NW_SW, V_NW_NE, 0.0, Z_EAVE, W_TH, -1, nw_end_ops)
    for idx, bv in enumerate(nw_end_vs):
        if idx == 1:
            add_service_door(G, "Ext_NWAdd_ADA", "v", U_NW_OUT, -1, bv, 2.20, 0.0, 2.60, double=True)
            add_window_unit(G, "Ext_NWAdd_Win", "v", U_NW_OUT, -1, bv, 1.76, 3.65, 6.15, cols=2, rows=2)
            # Glazed ADA Platform-Lift Vestibule with concrete landing & canopy
            G.box_uv("Ext_NWAdd_ADA", "concrete", U_NW_OUT - 3.6, U_NW_OUT, bv - 2.1, bv + 2.1, -0.18, 0.06)
            G.box_uv("Ext_NWAdd_ADA", "dark_metal", U_NW_OUT - 3.2, U_NW_OUT, bv - 1.8, bv + 1.8, 3.25, 3.55)
            G.box_uv("Ext_NWAdd_ADA", "glass", U_NW_OUT - 3.12, U_NW_OUT - 3.08, bv - 1.72, bv + 1.72, 0.06, 3.25)
            G.box_uv("Ext_NWAdd_ADA", "glass", U_NW_OUT - 3.1, U_NW_OUT, bv - 1.76, bv - 1.72, 0.06, 3.25)
            G.box_uv("Ext_NWAdd_ADA", "glass", U_NW_OUT - 3.1, U_NW_OUT, bv + 1.72, bv + 1.76, 0.06, 3.25)
            for du_v in (0.0, -1.55, -3.10):
                G.box_uv("Ext_NWAdd_ADA", "dark_metal", U_NW_OUT + du_v - 0.06, U_NW_OUT + du_v + 0.06, bv - 1.78, bv - 1.70, 0.06, 3.25)
                G.box_uv("Ext_NWAdd_ADA", "dark_metal", U_NW_OUT + du_v - 0.06, U_NW_OUT + du_v + 0.06, bv + 1.70, bv + 1.78, 0.06, 3.25)
        else:
            add_window_unit(G, "Ext_NWAdd_Win", "v", U_NW_OUT, -1, bv, 1.72, 0.55, 1.85, cols=2, rows=1)
            add_window_unit(G, "Ext_NWAdd_Win", "v", U_NW_OUT, -1, bv, 1.76, 3.15, 6.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "v", U_NW_OUT, -1, bv, 1.76, 7.20, 10.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "v", U_NW_OUT, -1, bv, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "v", U_NW_OUT, -1, V_NW_SW - 0.08, V_NW_NE + 0.08, -0.02, 0.14, 0.0, 0.42)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "v", U_NW_OUT, -1, V_NW_SW - 0.08, V_NW_NE + 0.08, -0.02, 0.15, 2.05, 2.50)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "v", U_NW_OUT, -1, V_NW_SW - 0.08, V_NW_NE + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "v", U_NW_OUT, -1, V_NW_SW - 0.08, V_NW_NE + 0.08, -0.02, 0.18, 11.35, 11.65)

    # 4D. NW Block SW Mall Wall (v = V_NW_SW = -21.93, u in [-57.15, -19.49], 10 bays!)
    nw_sw_us = [-53.8 + k * 3.55 for k in range(10)]
    nw_sw_ops = []
    for bu in nw_sw_us:
        nw_sw_ops.append({"sa": bu - 0.86, "sb": bu + 0.86, "za": 0.55, "zb": 1.85})
        nw_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 3.15, "zb": 6.15})
        nw_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 7.20, "zb": 10.15})
        nw_sw_ops.append({"sa": bu - 0.88, "sb": bu + 0.88, "za": 11.65, "zb": 13.55})
    add_punched_wall(G, "Ext_NWAdd_SW", "brick", "u", V_NW_SW, U_NW_OUT, -19.49, 0.0, Z_EAVE, W_TH, -1, nw_sw_ops)
    for bu in nw_sw_us:
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, bu, 1.72, 0.55, 1.85, cols=2, rows=1)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, bu, 1.76, 3.15, 6.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, bu, 1.76, 7.20, 10.15, cols=2, rows=3)
        add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, bu, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_SW, -1, U_NW_OUT - 0.08, -19.40, -0.02, 0.14, 0.0, 0.42)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_SW, -1, U_NW_OUT - 0.08, -19.40, -0.02, 0.15, 2.05, 2.50)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_SW, -1, U_NW_OUT - 0.08, U_1941_NW + 0.08, -0.02, 0.16, 10.35, 10.68)
    add_facade_box(G, "Ext_NWAdd_Trim", "stone", "u", V_NW_SW, -1, U_NW_OUT - 0.08, U_1941_NW + 0.08, -0.02, 0.18, 11.35, 11.65)
    # Seal upper 2F & 3F SW wall above SW Stepped Pavilion (u in [-19.49, -14.68], Z = Z_ANNEX_ROOF-0.30..Z_EAVE)!
    nw_sw_up_ops = [
        {"sa": -17.98, "sb": -16.22, "za": 8.25, "zb": 10.15},
        {"sa": -17.98, "sb": -16.22, "za": 11.65, "zb": 13.55},
    ]
    add_punched_wall(G, "Ext_NWAdd_SW_Upper", "brick", "u", V_NW_SW, -19.49, U_1941_NW, Z_ANNEX_ROOF - 0.30, Z_EAVE, W_TH, -1, nw_sw_up_ops)
    add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, -17.10, 1.76, 8.25, 10.15, cols=2, rows=2)
    add_window_unit(G, "Ext_NWAdd_Win", "u", V_NW_SW, -1, -17.10, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)

    # 4E. SW Stepped Mall Entrance Pavilion (u in [-19.49, -2.38], v in [-27.41, -21.93], Z=0..Z_ANNEX_PARAPET + White Concrete Canopy!)
    # Matches exact FID 273 edge v30..v31 & aerial_world_imagery.png white SW canopy!
    sw_ent_ops = [
        {"sa": -14.2, "sb": -11.4, "za": 0.0, "zb": 2.65},
        {"sa": -17.6, "sb": -15.6, "za": 3.85, "zb": 6.25},
        {"sa": -13.8, "sb": -11.8, "za": 3.85, "zb": 6.25},
        {"sa": -10.0, "sb": -8.0, "za": 3.85, "zb": 6.25},
        {"sa": -6.2, "sb": -4.2, "za": 3.85, "zb": 6.25},
    ]
    add_punched_wall(G, "Ext_SW_Pavilion", "brick", "u", V_SW_EXT, -19.49, -2.38, 0.0, Z_ANNEX_PARAPET, W_TH, -1, sw_ent_ops)
    add_service_door(G, "Ext_SW_Pavilion", "u", V_SW_EXT, -1, -12.8, 2.80, 0.0, 2.65, double=True)
    for bu in (-16.6, -12.8, -9.0, -5.2):
        add_window_unit(G, "Ext_SW_Pavilion", "u", V_SW_EXT, -1, bu, 2.00, 3.85, 6.25, cols=2, rows=2)
    # White cantilevered concrete entrance canopy cleanly ABOVE doorway (2.75..3.10m) & 64 cm CLEAR below 1F window sills (3.74m)!
    G.box_uv("Ext_SW_Canopy", "concrete", -16.8, -8.8, V_SW_EXT - 3.4, V_SW_EXT + 0.05, 2.75, 3.10)
    G.cyl_uv("Ext_SW_Canopy", "dark_metal", -16.3, V_SW_EXT - 2.9, 0.0, 2.75, 0.11, 10)
    G.cyl_uv("Ext_SW_Canopy", "dark_metal", -9.3, V_SW_EXT - 2.9, 0.0, 2.75, 0.11, 10)
    G.box_uv("Ext_SW_Canopy", "concrete", -17.2, -8.4, V_SW_EXT - 4.0, V_SW_EXT, -0.18, 0.04)
    # Side walls & flat roof of SW stepped pavilion
    add_punched_wall(G, "Ext_SW_Pavilion", "brick", "v", -19.49, V_SW_EXT, V_NW_SW, 0.0, Z_ANNEX_PARAPET, W_TH, -1, [])
    add_punched_wall(G, "Ext_SW_Pavilion", "brick", "v", -2.38, V_SW_EXT, -25.14, 0.0, Z_ANNEX_PARAPET, W_TH, +1, [])
    G.box_uv("Ext_SW_Pavilion", "mem_light", -19.3, -2.38, V_SW_EXT + 0.2, V_NW_SW, Z_ANNEX_ROOF - 0.22, Z_ANNEX_ROOF)
    G.box_uv("Ext_SW_Pavilion", "stone", -19.55, -2.32, V_SW_EXT - 0.06, V_SW_EXT + 0.46, Z_ANNEX_PARAPET, Z_ANNEX_PARAPET + 0.16)
    G.box_uv("Ext_SW_Pavilion", "stone", -19.55, -19.03, V_SW_EXT - 0.06, V_NW_SW + 0.06, Z_ANNEX_PARAPET, Z_ANNEX_PARAPET + 0.16)

    # 4F. 1960s NW Block SE Courtyard Wall (u = -2.38 / -14.68 stepping cleanly to enclose NW block full height!)
    # Full 4-story NW addition terminates along u = -14.68 (v in [-21.93, 16.52]) — seamless junction with 1941 NE bar!
    nw_se_ops = [{"sa": 8.0, "sb": 15.8, "za": 0.0, "zb": 2.45},
                 {"sa": 8.0, "sb": 15.8, "za": Z_1, "zb": Z_1 + 3.6},
                 {"sa": 8.0, "sb": 15.8, "za": Z_2, "zb": Z_2 + 3.6},
                 {"sa": 8.0, "sb": 15.8, "za": Z_3, "zb": Z_3 + 3.0}]
    for bv in (-18.0, -13.5, -9.0, -4.5, 0.0, 4.5):
        nw_se_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 8.20, "zb": 10.15})
        nw_se_ops.append({"sa": bv - 0.88, "sb": bv + 0.88, "za": 11.65, "zb": 13.55})
    add_punched_wall(G, "Ext_NWAdd_SE", "brick", "v", U_1941_NW, V_NW_SW, V_NOTCH_NE, 0.0, Z_EAVE, W_TH, +1, nw_se_ops)
    for bv in (-18.0, -13.5, -9.0, -4.5, 0.0, 4.5):
        add_window_unit(G, "Ext_NWAdd_Win", "v", U_1941_NW, +1, bv, 1.76, 8.20, 10.15, cols=2, rows=2)
        add_window_unit(G, "Ext_NWAdd_Win", "v", U_1941_NW, +1, bv, 1.76, 11.65, 13.55, cols=2, rows=2, sill=False)

    # 4G. Lower 2-Story SW Annex & Loading Dock Wing (u in [-14.68, 10.00], stepped per FID 273 v18..v30!)
    # Main annex block u in [-14.68, 0.11], v in [-25.14, 2.88] + east dock wing u in [0.11, 10.00], v in [-14.49, -2.77]
    # Matches aerial_world_imagery.png & Purdue BEP "Two loading docks are situated on the west side"!
    annex_sw_ops = [
        {"sa": -11.5, "sb": -8.5, "za": 0.0, "zb": 2.85},   # Loading Dock Bay 1 (roll-up door!)
        {"sa": -6.0, "sb": -3.0, "za": 0.0, "zb": 2.85},    # Loading Dock Bay 2 (roll-up door!)
    ]
    for bu in (-11.0, -7.2, -3.4):
        annex_sw_ops.append({"sa": bu - 0.90, "sb": bu + 0.90, "za": 4.20, "zb": 6.15})
    add_punched_wall(G, "Ext_SW_Annex", "brick", "u", -25.14, -2.38, 0.11, 0.0, Z_ANNEX_PARAPET, W_TH, -1, [])
    add_punched_wall(G, "Ext_SW_Annex", "brick", "v", 0.11, -25.14, -17.87, 0.0, Z_ANNEX_PARAPET, W_TH, +1, [])
    add_punched_wall(G, "Ext_SW_Annex", "brick", "u", -17.87, 0.11, 3.96, 0.0, Z_ANNEX_PARAPET, W_TH, -1, [])
    add_punched_wall(G, "Ext_SW_Annex", "brick", "v", 3.96, -17.87, -14.49, 0.0, Z_ANNEX_PARAPET, W_TH, +1, [])
    add_punched_wall(G, "Ext_SW_Annex", "brick", "u", -14.49, 3.96, 10.00, 0.0, Z_ANNEX_PARAPET, W_TH, -1,
                     [{"sa": 5.3, "sb": 8.7, "za": 0.0, "zb": 3.05}])
    # Recessed sectional steel roll-up loading dock door + concrete dock apron + yellow safety bollards!
    G.box_uv("Ext_SW_Annex", "mech", 5.3, 8.7, -14.32, -14.22, 0.0, 3.05)
    for rz in (0.60, 1.20, 1.80, 2.40):
        G.box_uv("Ext_SW_Annex", "dark_metal", 5.32, 8.68, -14.35, -14.20, rz - 0.02, rz + 0.02)
    G.box_uv("Ext_SW_Annex", "concrete", 4.6, 9.4, -16.8, -14.49, -0.18, 0.05)
    for bu_b in (5.0, 9.0):
        G.cyl_uv("Ext_SW_Annex", "prime_yellow", bu_b, -15.2, 0.0, 1.05, 0.08, 8)
    add_punched_wall(G, "Ext_SW_Annex", "brick", "v", 10.00, -14.49, -2.77, 0.0, Z_ANNEX_PARAPET, W_TH, +1,
                     [{"sa": -10.5, "sb": -6.5, "za": 4.20, "zb": 6.15}])
    add_window_unit(G, "Ext_SW_Annex", "v", 10.00, +1, -8.5, 4.00, 4.20, 6.15, cols=4, rows=2)
    add_punched_wall(G, "Ext_SW_Annex", "brick", "u", -2.77, -2.38, 10.00, 0.0, Z_ANNEX_PARAPET, W_TH, +1,
                     [{"sa": 1.0, "sb": 3.2, "za": 4.20, "zb": 6.15}, {"sa": 5.2, "sb": 7.4, "za": 4.20, "zb": 6.15}])
    for bu_a in (2.1, 6.3):
        add_window_unit(G, "Ext_SW_Annex", "u", -2.77, +1, bu_a, 2.20, 4.20, 6.15, cols=2, rows=2)
    add_punched_wall(G, "Ext_SW_Annex", "brick", "v", -2.38, -2.77, 2.88, 0.0, Z_ANNEX_PARAPET, W_TH, +1, [])
    add_punched_wall(G, "Ext_SW_Annex", "brick", "u", 2.88, -14.68, -2.38, 0.0, Z_ANNEX_PARAPET, W_TH, +1, [])
    # Stepped light-gray flat roof over SW Annex (strictly butt-jointed to SW Pavilion, ZERO overlap Z-fighting!)
    G.box_uv("Ext_SW_AnnexRoof", "mem_light", -14.6, 0.05, V_NW_SW, 2.8, Z_ANNEX_ROOF - 0.22, Z_ANNEX_ROOF)
    G.box_uv("Ext_SW_AnnexRoof", "mem_light", -2.38, 0.05, -25.0, V_NW_SW, Z_ANNEX_ROOF - 0.22, Z_ANNEX_ROOF)
    G.box_uv("Ext_SW_AnnexRoof", "mem_light", 0.05, 9.95, -14.4, -2.85, Z_ANNEX_ROOF - 0.22, Z_ANNEX_ROOF)
    G.box_uv("Ext_SW_AnnexRoof", "mem_light", 0.05, 3.90, -17.8, -14.4, Z_ANNEX_ROOF - 0.22, Z_ANNEX_ROOF)
    G.box_uv("Ext_SW_AnnexRoof", "stone", -2.4, 10.05, -2.85, -2.30, Z_ANNEX_PARAPET, Z_ANNEX_PARAPET + 0.16)
    G.box_uv("Ext_SW_AnnexRoof", "stone", 9.55, 10.05, -14.55, -2.70, Z_ANNEX_PARAPET, Z_ANNEX_PARAPET + 0.16)
    G.box_uv("Ext_SW_AnnexRoof", "stone", 3.90, 10.05, -14.55, -14.05, Z_ANNEX_PARAPET, Z_ANNEX_PARAPET + 0.16)
    # Open Central Brick Courtyard Paving (u in [-2.38, 15.68], v in [-2.77, 7.23] & u in [10.0, 15.68], v in [-14.5, -2.77])
    G.box_uv("Ext_Courtyard", "concrete", -2.4, 15.7, -2.8, 7.3, -0.18, 0.00)
    G.box_uv("Ext_Courtyard", "concrete", 10.0, 15.7, -14.6, -2.8, -0.18, 0.00)

    # =======================================================================
    # 5. UNIFIED 12-VERTEX MULTI-WING HIPPED RED CLAY-TILE ROOF & PENTHOUSES
    #    (Seamless mitered L-wings & NE notch, ZERO colliding interior V-valleys — exact match to aerial_world_imagery.png!)
    # =======================================================================
    poly_main = [
        (U_NW_OUT, V_NW_SW),        # 0: NW-SW corner (-57.15, -21.93)
        (U_1941_NW, V_NW_SW),       # 1: (-14.68, -21.93)
        (U_1941_NW, V_NE_IN),       # 2: concave courtyard corner (-14.68, 7.23)
        (U_SE_IN, V_NE_IN),         # 3: concave courtyard/lecture corner (39.50, 7.23)
        (U_SE_IN, V_SE_SW),         # 4: SE wing SW corner (39.50, -29.92)
        (U_1941_SE, V_SE_SW),       # 5: SE wing SE corner (53.08, -29.92)
        (U_1941_SE, V_NE),          # 6: 1941 NE-SE corner (53.08, 25.20)
        (U_1941_NW, V_NE),          # 7: 1941 NE-NW notch corner (-14.68, 25.20)
        (U_1941_NW, V_NOTCH_NE),    # 8: concave NE notch corner (-14.68, 16.52)
        (U_NOTCH_NW, V_NOTCH_NE),   # 9: concave NE notch corner (-24.46, 16.52)
        (U_NOTCH_NW, V_NW_NE),      # 10: NW NE corner (-24.46, 25.04)
        (U_NW_OUT, V_NW_NE),        # 11: NW-NE outer corner (-57.15, 25.04)
    ]
    sr = 3.80
    flat_decks_main = [
        (U_NW_OUT + sr, U_NOTCH_NW - sr, V_NW_SW + sr, V_NW_NE - sr),
        (U_NOTCH_NW - sr, U_1941_NW - sr, V_NW_SW + sr, V_NOTCH_NE - sr),
        (U_1941_NW - sr, U_1941_NW + sr, V_NE_IN + sr, V_NOTCH_NE - sr),
        (U_1941_NW + sr, U_1941_SE - sr, V_NE_IN + sr, V_NE - sr),
        (U_SE_IN + sr, U_1941_SE - sr, V_SE_SW + sr, V_NE_IN + sr),
    ]
    add_polygon_hipped_tile_roof(G, "Ext_Roof_Main", poly_main, flat_decks_main,
                                 Z_EAVE, Z_RIDGE, overhang=0.68, skirt_run=sr, mem_mat="mem_light", dentils=True)
    # Rooftop exhaust hoods & square stair penthouse on 1941 NE & SE flat strips (visible in aerial_world_imagery.png!)
    G.box_uv("Ext_RoofMech", "mech", 15.5, 19.2, 14.0, 17.8, Z_RIDGE - 0.1, Z_RIDGE + 1.35)
    for mu in (-6.0, 2.5, 29.0, 38.0, 45.0):
        G.box_uv("Ext_RoofMech", "mech", mu - 0.9, mu + 0.9, 15.2, 17.0, Z_RIDGE - 0.1, Z_RIDGE + 0.85)
    for mv in (-22.0, -10.0, 0.0):
        G.box_uv("Ext_RoofMech", "mech", 45.2, 47.4, mv - 1.0, mv + 1.0, Z_RIDGE - 0.1, Z_RIDGE + 0.90)

    # 5B. Large Raised Central Mechanical Penthouse on NW Addition flat roof (LiDAR p99=19.97m, exact match to aerial!)
    G.box_uv("Ext_Roof_Pent", "concrete", -47.2, -28.8, -8.5, 11.2, Z_RIDGE - 0.15, Z_PENT)
    G.box_uv("Ext_Roof_Pent", "mem_light", -46.8, -29.2, -8.1, 10.8, Z_PENT - 0.02, Z_PENT + 0.05)
    G.box_uv("Ext_Roof_Pent", "stone", -47.3, -28.7, -8.6, 11.3, Z_PENT - 0.12, Z_PENT + 0.06)
    # Recessed louver banks on penthouse walls
    for pv_l in (-4.0, 1.5, 7.0):
        G.box_uv("Ext_Roof_Pent", "dark_metal", -47.28, -47.18, pv_l - 1.6, pv_l + 1.6, Z_RIDGE + 0.55, Z_PENT - 0.45)
        G.box_uv("Ext_Roof_Pent", "dark_metal", -28.82, -28.72, pv_l - 1.6, pv_l + 1.6, Z_RIDGE + 0.55, Z_PENT - 0.45)
    # Smaller SW stair/elevator penthouse on NW flat deck (aerial_world_imagery.png!)
    G.box_uv("Ext_Roof_Pent", "concrete", -37.5, -33.2, -16.8, -13.0, Z_RIDGE - 0.15, Z_RIDGE + 1.85)
    G.box_uv("Ext_Roof_Pent", "mem_light", -37.3, -33.4, -16.6, -13.2, Z_RIDGE + 1.83, Z_RIDGE + 1.88)


# ---------------------------------------------------------------------------
# INTERIOR ARCHITECTURAL HELPERS (Smooth Stairs, Doors, Sculpted Furniture, Native LEDs)
# ---------------------------------------------------------------------------
def add_int_wall(G, part, mat_key, axis, fixed_val, s0, s1, z0, z1, doors=None, glass_front=False):
    doors = doors or []
    ops = []
    for ds in doors:
        ops.append({"sa": ds - 0.50, "sb": ds + 0.50, "za": z0, "zb": z0 + 2.15})
    if glass_front:
        segs = [s0] + sorted([x for ds in doors for x in (ds - 0.95, ds + 0.95) if s0 < x < s1]) + [s1]
        for i in range(0, len(segs) - 1, 2):
            ga, gb = segs[i] + 0.35, segs[i + 1] - 0.35
            if gb - ga > 1.2:
                ops.append({"sa": ga, "sb": gb, "za": z0 + 0.88, "zb": min(z1 - 0.28, z0 + 2.45)})
                add_facade_box(G, part + "_Glass", "int_glass", axis, fixed_val, +1, ga, gb, -0.074, -0.066, z0 + 0.90, min(z1 - 0.30, z0 + 2.43))
                add_facade_box(G, part + "_Frame", "dark_metal", axis, fixed_val, +1, ga, gb, -0.10, -0.04, z0 + 0.86, z0 + 0.91)
                add_facade_box(G, part + "_Frame", "dark_metal", axis, fixed_val, +1, ga, gb, -0.10, -0.04, min(z1 - 0.32, z0 + 2.42), min(z1 - 0.27, z0 + 2.47))
    add_punched_wall(G, part, mat_key, axis, fixed_val, s0, s1, z0, z1, thickness=0.14, out_sign=+1, openings=ops)
    for ds in doors:
        add_facade_box(G, part + "_Door", "dark_metal", axis, fixed_val, +1, ds - 0.56, ds - 0.50, -0.16, 0.02, z0, z0 + 2.20)
        add_facade_box(G, part + "_Door", "dark_metal", axis, fixed_val, +1, ds + 0.50, ds + 0.56, -0.16, 0.02, z0, z0 + 2.20)
        add_facade_box(G, part + "_Door", "dark_metal", axis, fixed_val, +1, ds - 0.56, ds + 0.56, -0.16, 0.02, z0 + 2.15, z0 + 2.22)
        # Closed recessed oak door with narrow clear vision lite & brushed silver lever handle
        add_facade_box(G, part + "_Door", "int_oak", axis, fixed_val, +1, ds - 0.50, ds + 0.18, -0.095, -0.045, z0 + 0.01, z0 + 2.14)
        add_facade_box(G, part + "_Door", "int_oak", axis, fixed_val, +1, ds + 0.36, ds + 0.50, -0.095, -0.045, z0 + 0.01, z0 + 2.14)
        add_facade_box(G, part + "_Door", "int_oak", axis, fixed_val, +1, ds + 0.18, ds + 0.36, -0.095, -0.045, z0 + 0.01, z0 + 1.05)
        add_facade_box(G, part + "_Door", "int_oak", axis, fixed_val, +1, ds + 0.18, ds + 0.36, -0.095, -0.045, z0 + 1.92, z0 + 2.14)
        add_facade_box(G, part + "_Glass", "int_glass", axis, fixed_val, +1, ds + 0.18, ds + 0.36, -0.074, -0.066, z0 + 1.05, z0 + 1.92)
        add_facade_box(G, part + "_Door", "silver", axis, fixed_val, +1, ds + 0.34, ds + 0.46, -0.145, -0.095, z0 + 0.96, z0 + 1.00)
        add_facade_box(G, part + "_Door", "silver", axis, fixed_val, +1, ds + 0.34, ds + 0.46, -0.045, 0.005, z0 + 0.96, z0 + 1.00)


def add_stair_flight(G, part, u0, u1, v0, v1, z0, z1, along="v", direction=1, n_steps=12,
                     mat="int_terrazzo", center_rail=False):
    """Walkable staircase with mathematically smooth sloped soffit (ZERO sawtooth underside!) & bronze handrails."""
    dz = (z1 - z0) / n_steps
    for k in range(n_steps):
        f0, f1 = k / n_steps, (k + 1) / n_steps
        zt = z0 + (k + 1) * dz
        zb = z0 + k * dz
        if along == "v":
            va = v0 + (v1 - v0) * (f0 if direction > 0 else 1.0 - f1)
            vb = v0 + (v1 - v0) * (f1 if direction > 0 else 1.0 - f0)
            G.box_uv(part, mat, u0, u1, va, vb, zb, zt)
        else:
            ua = u0 + (u1 - u0) * (f0 if direction > 0 else 1.0 - f1)
            ub = u0 + (u1 - u0) * (f1 if direction > 0 else 1.0 - f0)
            G.box_uv(part, mat, ua, ub, v0, v1, zb, zt)
    soff = dz + 0.14
    z_bot0 = max(0.0, z0 - soff) if z0 <= 0.5 else (z0 - soff)
    z_bot1 = z1 - soff
    if along == "v":
        va_s, vb_s = (v0, v1) if direction > 0 else (v1, v0)
        p00, p10 = uvz_to_xyz(u0, va_s, z_bot0), uvz_to_xyz(u1, va_s, z_bot0)
        p01, p11 = uvz_to_xyz(u0, vb_s, z_bot1), uvz_to_xyz(u1, vb_s, z_bot1)
        t00, t10 = uvz_to_xyz(u0, va_s, z0 + dz), uvz_to_xyz(u1, va_s, z0 + dz)
        t01, t11 = uvz_to_xyz(u0, vb_s, z1), uvz_to_xyz(u1, vb_s, z1)
        G.quad_3d(part, mat, p00, p01, p11, p10)
        G.quad_3d(part, mat, p00, t00, t01, p01)
        G.quad_3d(part, mat, p10, p11, t11, t10)
        G.quad_3d(part, mat, p01, t01, t11, p11)
        for ru in ([u0 + 0.06, u1 - 0.06] + ([0.5 * (u0 + u1)] if center_rail else [])):
            q0, q1 = uvz_to_xyz(ru, va_s, z0 + 0.96), uvz_to_xyz(ru, vb_s, z1 + 0.96)
            G.quad_3d(part, "dark_metal", q0, q1, q1 + Vector((0, 0, 0.055)), q0 + Vector((0, 0, 0.055)))
            for f in (0.05, 0.50, 0.95):
                sv, sz = va_s + (vb_s - va_s) * f, z0 + (z1 - z0) * f
                G.box_uv(part, "dark_metal", ru - 0.025, ru + 0.025, sv - 0.025, sv + 0.025, sz, sz + 0.98)
    else:
        ua_s, ub_s = (u0, u1) if direction > 0 else (u1, u0)
        p00, p10 = uvz_to_xyz(ua_s, v0, z_bot0), uvz_to_xyz(ua_s, v1, z_bot0)
        p01, p11 = uvz_to_xyz(ub_s, v0, z_bot1), uvz_to_xyz(ub_s, v1, z_bot1)
        t00, t10 = uvz_to_xyz(ua_s, v0, z0 + dz), uvz_to_xyz(ua_s, v1, z0 + dz)
        t01, t11 = uvz_to_xyz(ub_s, v0, z1), uvz_to_xyz(ub_s, v1, z1)
        G.quad_3d(part, mat, p00, p01, p11, p10)
        G.quad_3d(part, mat, p00, t00, t01, p01)
        G.quad_3d(part, mat, p10, p11, t11, t10)
        G.quad_3d(part, mat, p01, t01, t11, p11)
        for rv in (v0 + 0.06, v1 - 0.06):
            q0, q1 = uvz_to_xyz(ua_s, rv, z0 + 0.96), uvz_to_xyz(ub_s, rv, z1 + 0.96)
            G.quad_3d(part, "dark_metal", q0, q1, q1 + Vector((0, 0, 0.055)), q0 + Vector((0, 0, 0.055)))
            for f in (0.05, 0.50, 0.95):
                su, sz = ua_s + (ub_s - ua_s) * f, z0 + (z1 - z0) * f
                G.box_uv(part, "dark_metal", su - 0.025, su + 0.025, rv - 0.025, rv + 0.025, sz, sz + 0.98)


def add_sculpted_club_chair(G, part, uc, vc, z, mat="int_fabric_blue", facing_deg=0):
    a = math.radians(facing_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(x, y, zz):
        return uvz_to_xyz(uc + x * ca - y * sa, vc + x * sa + y * ca, zz)
    def box_rot(du0, du1, dv0, dv1, z0, z1, m):
        pts = [(uc + x * ca - y * sa, vc + x * sa + y * ca)
               for x, y in [(du0, dv0), (du1, dv0), (du1, dv1), (du0, dv1)]]
        G.prism_uv(part, m, pts, z0, z1)
    for lx in (-0.31, 0.31):
        for ly in (-0.28, 0.28):
            G.cyl_uv(part, "dark_metal", uc + lx * ca - ly * sa, vc + lx * sa + ly * ca, z, z + 0.18, 0.020, 8)
    box_rot(-0.36, 0.36, -0.34, 0.34, z + 0.17, z + 0.24, "dark_metal")
    box_rot(-0.34, 0.34, -0.28, 0.36, z + 0.24, z + 0.42, mat)
    box_rot(-0.31, 0.31, -0.25, 0.33, z + 0.42, z + 0.46, mat)
    for (x0, x1, y_b0, y_b1, y_t0, y_t1, zb, zt) in [
        (-0.35, 0.35, -0.32, -0.18, -0.44, -0.30, z + 0.24, z + 0.86),
        (-0.29, 0.29, -0.18, -0.11, -0.30, -0.22, z + 0.44, z + 0.78),
    ]:
        p000, p100, p110, p010 = pt(x0, y_b0, zb), pt(x1, y_b0, zb), pt(x1, y_b1, zb), pt(x0, y_b1, zb)
        p001, p101, p111, p011 = pt(x0, y_t0, zt), pt(x1, y_t0, zt), pt(x1, y_t1, zt), pt(x0, y_t1, zt)
        G.quad_3d(part, mat, p000, p010, p110, p100)
        G.quad_3d(part, mat, p001, p101, p111, p011)
        G.quad_3d(part, mat, p000, p100, p101, p001)
        G.quad_3d(part, mat, p110, p010, p011, p111)
        G.quad_3d(part, mat, p010, p000, p001, p011)
        G.quad_3d(part, mat, p100, p110, p111, p101)
    for (ax0, ax1) in [(-0.39, -0.29), (0.29, 0.39)]:
        box_rot(ax0, ax1, -0.34, 0.28, z + 0.24, z + 0.58, mat)
        box_rot(ax0 + 0.015, ax1 - 0.015, -0.32, 0.26, z + 0.58, z + 0.62, mat)


def add_table_set(G, part, uc, vc, z, w=2.2, d=1.1, chair_mat="int_fabric_blue"):
    G.box_uv(part, "int_oak", uc - 0.5 * w, uc + 0.5 * w, vc - 0.5 * d, vc + 0.5 * d, z + 0.72, z + 0.765)
    for du in (-0.36 * w, 0.36 * w):
        G.cyl_uv(part, "dark_metal", uc + du, vc, z + 0.03, z + 0.72, 0.042, 8)
        G.box_uv(part, "dark_metal", uc + du - 0.26, uc + du + 0.26, vc - 0.32, vc + 0.32, z, z + 0.03)
    n_s = max(1, int(w / 0.90))
    for i in range(n_s):
        cu = uc - 0.35 * w + (0.70 * w * i / max(1, n_s - 1)) if n_s > 1 else uc
        for sgn in (-1, 1):
            cv = vc + sgn * (0.5 * d + 0.38)
            G.box_uv(part, chair_mat, cu - 0.22, cu + 0.22, cv - 0.20, cv + 0.20, z + 0.45, z + 0.51)
            G.box_uv(part, "silver", cu - 0.03, cu + 0.03, cv + sgn * 0.17, cv + sgn * 0.21, z + 0.49, z + 0.72)
            G.box_uv(part, chair_mat, cu - 0.22, cu + 0.22, cv + sgn * 0.18, cv + sgn * 0.24, z + 0.68, z + 0.92)
            for ldu in (-0.18, 0.18):
                for ldv in (-0.17, 0.17):
                    G.box_uv(part, "silver", cu + ldu - 0.014, cu + ldu + 0.014, cv + ldv - 0.014, cv + ldv + 0.014, z, z + 0.45)


def add_physics_lab_bench(G, part, uc, vc, z, optics=False):
    """Physics teaching/research workbench with optical breadboard/oscilloscope, laser rail or monitors & 5-caster chairs."""
    G.box_uv(part, "int_bench", uc - 1.55, uc + 1.55, vc - 0.54, vc + 0.54, z + 0.85, z + 0.92)
    for du in (-1.40, 0.0, 1.40):
        for dv in (-0.45, 0.45):
            G.box_uv(part, "dark_metal", uc + du - 0.035, uc + du + 0.035, vc + dv - 0.035, vc + dv + 0.035, z, z + 0.85)
    if optics:
        # Stainless optical breadboard, dark-metal laser rail, He-Ne red laser head, green beam & circular ring lens mounts!
        G.box_uv(part, "silver", uc - 1.35, uc + 1.35, vc - 0.42, vc + 0.42, z + 0.92, z + 0.98)
        G.box_uv(part, "dark_metal", uc - 1.15, uc + 1.15, vc - 0.055, vc + 0.055, z + 0.98, z + 1.04)
        # Red He-Ne cylindrical laser head at left end + glowing green collimated laser beam line
        G.cyl_uv(part, "dark_metal", uc - 1.02, vc, z + 1.04, z + 1.24, 0.025, 8)
        G.horiz_cyl_u(part, "cms_red", uc - 1.16, uc - 0.80, vc, z + 1.26, 0.048, segs=12)
        G.horiz_cyl_u(part, "int_scope_wave", uc - 0.80, uc + 1.04, vc, z + 1.26, 0.008, segs=6)
        # 3 Circular dark-metal kinematic ring lens mounts with crystal-clear glass optics + photodetector at right end
        for du_o in (-0.42, 0.14, 0.68):
            G.cyl_uv(part, "silver", uc + du_o, vc, z + 1.04, z + 1.17, 0.020, 8)
            G.horiz_cyl_u(part, "dark_metal", uc + du_o - 0.018, uc + du_o + 0.018, vc, z + 1.26, 0.088, segs=14)
            G.horiz_cyl_u(part, "int_glass", uc + du_o - 0.022, uc + du_o + 0.022, vc, z + 1.26, 0.068, segs=14)
        G.cyl_uv(part, "silver", uc + 1.04, vc, z + 1.04, z + 1.20, 0.022, 8)
        G.box_uv(part, "int_equip", uc + 0.98, uc + 1.12, vc - 0.07, vc + 0.07, z + 1.18, z + 1.34)
    else:
        # Instrumentation shelf with oscilloscope + monitor + keyboard
        G.box_uv(part, "int_bench", uc - 1.48, uc + 1.48, vc - 0.22, vc + 0.22, z + 1.36, z + 1.41)
        for du in (-1.38, 1.38):
            G.box_uv(part, "dark_metal", uc + du - 0.025, uc + du + 0.025, vc - 0.03, vc + 0.03, z + 0.92, z + 1.36)
        for du in (-0.85, 0.65):
            G.box_uv(part, "int_equip", uc + du - 0.24, uc + du + 0.24, vc - 0.16, vc + 0.16, z + 1.41, z + 1.66)
            G.box_uv(part, "int_scope_wave", uc + du - 0.19, uc + du + 0.06, vc - 0.175, vc - 0.16, z + 1.47, z + 1.61)
            G.box_uv(part, "dark_metal", uc + du - 0.28, uc + du + 0.28, vc - 0.04, vc + 0.02, z + 1.00, z + 1.31)
            G.box_uv(part, "int_screen", uc + du - 0.25, uc + du + 0.25, vc - 0.05, vc - 0.035, z + 1.03, z + 1.28)
            G.box_uv(part, "dark_metal", uc + du - 0.22, uc + du + 0.22, vc - 0.42, vc - 0.26, z + 0.92, z + 0.945)
    for du in (-0.85, 0.65):
        for sgn in (-1, 1):
            cy = vc + sgn * 0.90
            G.cyl_uv(part, "dark_metal", uc + du, cy, z + 0.05, z + 0.46, 0.030, 8)
            for ak in range(5):
                ar = 2 * math.pi * ak / 5
                G.box_uv(part, "dark_metal", uc + du + 0.12 * math.cos(ar) - 0.028, uc + du + 0.12 * math.cos(ar) + 0.028,
                         cy + 0.12 * math.sin(ar) - 0.028, cy + 0.12 * math.sin(ar) + 0.028, z, z + 0.065)
            G.box_uv(part, "int_seat_dark", uc + du - 0.21, uc + du + 0.21, cy - 0.19, cy + 0.19, z + 0.46, z + 0.52)
            G.box_uv(part, "int_seat_dark", uc + du - 0.20, uc + du + 0.20, cy + sgn * 0.17, cy + sgn * 0.23, z + 0.64, z + 0.94)


def add_ceiling_slab(G, part, u0, u1, v0, v1, z_ceil):
    """Acoustic ceiling plane strictly without blind wing-wide LEDs."""
    G.box_uv(part, "int_ceiling", u0, u1, v0, v1, z_ceil, z_ceil + 0.08)


def add_room_leds(G, part, u0, u1, v0, v1, z_ceil, spiral_duct=False):
    """Place linear ceiling LED fixtures strictly centered inside a room/corridor (>= 0.85m clear of ALL walls!)."""
    su, sv = u1 - u0, v1 - v0
    if su < 1.8 or sv < 1.6:
        return
    bar_half = min(1.10, max(0.35, 0.5 * su - 0.90))
    nu = max(1, int(max(0.1, su - 1.2) / 5.2))
    nv = max(1, int(max(0.1, sv - 1.2) / 4.8))
    u_lo, u_hi = u0 + bar_half + 0.55, u1 - bar_half - 0.55
    v_lo, v_hi = v0 + 0.95, v1 - 0.95
    if u_hi < u_lo:
        us = [0.5 * (u0 + u1)]
    elif nu == 1:
        us = [0.5 * (u0 + u1)]
    else:
        us = [u_lo + (u_hi - u_lo) * i / (nu - 1) for i in range(nu)]
    if v_hi < v_lo or nv == 1:
        vs = [0.5 * (v0 + v1)]
    else:
        vs = [v_lo + (v_hi - v_lo) * j / (nv - 1) for j in range(nv)]
    for uc in us:
        for vc in vs:
            G.box_uv(part + "_LED", "int_led", uc - bar_half, uc + bar_half, vc - 0.08, vc + 0.08, z_ceil - 0.20, z_ceil - 0.13)
            G.box_uv(part, "dark_metal", uc - bar_half - 0.03, uc + bar_half + 0.03, vc - 0.10, vc + 0.10, z_ceil - 0.13, z_ceil - 0.08)
    if spiral_duct and su > 8.0:
        G.horiz_cyl_u(part, "int_ceiling", u0 + 1.0, u1 - 1.0, 0.5 * (v0 + v1), z_ceil - 0.24, 0.18, segs=12)


def add_ceiling_and_leds(G, part, u0, u1, v0, v1, z_ceil, spiral_duct=False):
    add_ceiling_slab(G, part, u0, u1, v0, v1, z_ceil)
    add_room_leds(G, part, u0, u1, v0, v1, z_ceil, spiral_duct=spiral_duct)


def add_sloped_glass_guard(G, part, u_pos, v0, v1, z0, z1, direction=1):
    """Sloped brushed-stainless & crystal-clear glass balustrade + dark-bronze edge stringer along open stair edge!"""
    va, vb = (v0, v1) if direction > 0 else (v1, v0)
    # Dark-bronze architectural edge stringer fascia
    s0 = uvz_to_xyz(u_pos, va, z0 - 0.22); s1 = uvz_to_xyz(u_pos, vb, z1 - 0.22)
    s2 = uvz_to_xyz(u_pos, vb, z1 + 0.04); s3 = uvz_to_xyz(u_pos, va, z0 + 0.04)
    G.quad_3d(part, "dark_metal", s0, s1, s2, s3)
    # Crystal-clear architectural glass balustrade panel
    g0 = uvz_to_xyz(u_pos, va, z0 + 0.04); g1 = uvz_to_xyz(u_pos, vb, z1 + 0.04)
    g2 = uvz_to_xyz(u_pos, vb, z1 + 0.96); g3 = uvz_to_xyz(u_pos, va, z0 + 0.96)
    G.quad_3d(part, "int_glass", g0, g1, g2, g3)
    # Brushed-stainless top handrail bar & 4 upright stanchions
    r0 = uvz_to_xyz(u_pos - 0.03, va, z0 + 0.96); r1 = uvz_to_xyz(u_pos - 0.03, vb, z1 + 0.96)
    r2 = uvz_to_xyz(u_pos + 0.03, vb, z1 + 0.96); r3 = uvz_to_xyz(u_pos + 0.03, va, z0 + 0.96)
    rt0, rt1, rt2, rt3 = [p + Vector((0, 0, 0.06)) for p in (r0, r1, r2, r3)]
    G.quad_3d(part, "silver", r0, r1, rt1, rt0)
    G.quad_3d(part, "silver", r2, r3, rt3, rt2)
    G.quad_3d(part, "silver", rt0, rt1, rt2, rt3)
    for f in (0.02, 0.35, 0.68, 0.98):
        sv, sz = va + (vb - va) * f, z0 + (z1 - z0) * f
        G.box_uv(part, "silver", u_pos - 0.028, u_pos + 0.028, sv - 0.028, sv + 0.028, sz - 0.04, sz + 0.98)


# ---------------------------------------------------------------------------
# COMPLETE WALKABLE 4-FLOOR INTERIOR BUILDER
# ---------------------------------------------------------------------------
def build_interior(G):
    IN = 0.48
    u_st0, u_st1 = 13.6, 24.8  # 1941 Art Deco Grand Lobby & Glass-Block Stairwell bay (behind 3 NE portals!)

    # =======================================================================
    # A. MAIN FLOOR SLABS (strictly inside exterior walls, with open Grand & Secondary Stairwell cutouts!)
    # =======================================================================
    def add_wing_slabs(z_top, thick, mat_ne, mat_nw, include_lec=False, include_annex=False, cut_sec_stairs=False):
        z0, z1 = z_top - thick, z_top
        # 1941 NE Bar split cleanly around Grand Stairwell [u_st0, u_st1] on v >= 16.5!
        G.box_uv("Int_Slabs", mat_ne, U_1941_NW + IN, u_st0, V_NE_IN + IN, V_NE - IN, z0, z1)
        G.box_uv("Int_Slabs", mat_ne, u_st1, U_1941_SE - IN, V_NE_IN + IN, V_NE - IN, z0, z1)
        G.box_uv("Int_Slabs", "int_terrazzo", u_st0, u_st1, V_NE_IN + IN, 16.5, z0, z1)  # rear corridor behind grand stair
        # 1941 SE Wing (cut cleanly around enclosed SE stairwell [39.98..43.2] x [-29.44..-24.0] on upper floors!)
        if cut_sec_stairs:
            G.box_uv("Int_Slabs", mat_ne, 43.2, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, z0, z1)
            G.box_uv("Int_Slabs", mat_ne, U_SE_IN + IN, 43.2, -24.0, V_NE_IN + IN, z0, z1)
        else:
            G.box_uv("Int_Slabs", mat_ne, U_SE_IN + IN, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, z0, z1)
        # 1960s NW Addition Block (cut cleanly around enclosed NW stairwell [-56.67..-53.2] x [14.2..19.8] on upper floors!)
        if cut_sec_stairs:
            G.box_uv("Int_Slabs", mat_nw, -53.2, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, z0, z1)
            G.box_uv("Int_Slabs", mat_nw, U_NW_OUT + IN, -53.2, V_NW_SW + IN, 14.2, z0, z1)
            G.box_uv("Int_Slabs", mat_nw, U_NW_OUT + IN, -53.2, 19.8, V_NW_NE - IN, z0, z1)
        else:
            G.box_uv("Int_Slabs", mat_nw, U_NW_OUT + IN, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, z0, z1)
        G.box_uv("Int_Slabs", mat_nw, U_NOTCH_NW - IN, U_1941_NW + IN, V_NW_SW + IN, V_NOTCH_NE - IN, z0, z1)
        if include_lec:
            G.box_uv("Int_Slabs", "int_lab_floor", U_LEC_NW + IN, U_SE_IN + IN, V_SE_SW + IN, V_NE_IN + IN, z0, z1)
        if include_annex:
            # Strictly non-overlapping, strictly interior FID 273 annex slabs (ZERO overlap Z-fighting or courtyard poke-out!)
            G.box_uv("Int_Slabs", "int_terrazzo" if z_top > 1.0 else "int_lab_floor", -19.0, -2.8, V_SW_EXT + IN, V_NW_SW, z0, z1)
            G.box_uv("Int_Slabs", "int_lab_floor", U_1941_NW + IN, -2.8, V_NW_SW, 2.4, z0, z1)
            G.box_uv("Int_Slabs", "int_lab_floor", -2.8, -0.3, -24.7, -3.2, z0, z1)
            G.box_uv("Int_Slabs", "int_lab_floor", -0.3, 9.5, -14.0, -3.2, z0, z1)

    add_wing_slabs(Z_G, 0.14, "int_terrazzo", "int_lab_floor", include_lec=True, include_annex=True, cut_sec_stairs=False)
    add_wing_slabs(Z_1, 0.20, "int_terrazzo", "int_wood_floor", include_lec=True, include_annex=True, cut_sec_stairs=True)
    add_wing_slabs(Z_2, 0.20, "int_wood_floor", "int_wood_floor", include_lec=False, include_annex=False, cut_sec_stairs=True)
    add_wing_slabs(Z_3, 0.20, "int_carpet", "int_carpet", include_lec=False, include_annex=False, cut_sec_stairs=True)

    # =======================================================================
    # B. 1941 ART DECO MAIN ENTRANCE VESTIBULE, GLASS-BLOCK GRAND LOBBY & STAIRWELL!
    # =======================================================================
    # Vestibule entry landing behind the 3 NE portals (Z = 0.20m)
    G.box_uv("Int_GrandLobby", "int_terrazzo", u_st0, u_st1, 21.8, V_NE - IN, -0.05, 0.20)
    # Wide monumental central terrazzo stair rising UP from entry vestibule (0.20m) to 1st Floor (2.65m)!
    add_stair_flight(G, "Int_GrandLobby", 16.5, 21.9, 16.5, 21.8, 0.20, Z_1, along="v", direction=-1, n_steps=14, center_rail=True)
    # Flanking side stairs descending DOWN from entry vestibule (0.20m) to Ground Floor (0.00m) toward PRIME Lab!
    add_stair_flight(G, "Int_GrandLobby", u_st0 + 0.1, 16.1, 19.6, 21.8, 0.0, 0.20, along="v", direction=1, n_steps=2)
    add_stair_flight(G, "Int_GrandLobby", 22.3, u_st1 - 0.1, 19.6, 21.8, 0.0, 0.20, along="v", direction=1, n_steps=2)
    # Grounded Indiana limestone Art Deco cheek balustrades & bronze-capped newel posts aligned directly INTO central stair handrails!
    for (cu0, cu1) in [(16.36, 16.62), (21.78, 22.04)]:
        G.box_uv("Int_GrandLobby", "stone", cu0, cu1, 16.50, 21.80, 0.0, Z_1 + 0.06)
        G.box_uv("Int_GrandLobby", "stone", cu0 - 0.03, cu1 + 0.03, 16.45, 16.82, 0.0, Z_1 + 0.97)  # 1F Art Deco newel post
        G.box_uv("Int_GrandLobby", "dark_metal", cu0 - 0.05, cu1 + 0.05, 16.43, 16.84, Z_1 + 0.97, Z_1 + 1.03)  # bronze newel cap
        G.box_uv("Int_GrandLobby", "stone", cu0 - 0.03, cu1 + 0.03, 21.55, 21.92, 0.0, 1.16)       # vestibule newel post
        G.box_uv("Int_GrandLobby", "dark_metal", cu0 - 0.05, cu1 + 0.05, 21.53, 21.94, 1.16, 1.22)
    # Connect bronze handrails cleanly from 1F newel posts to outer stair handrails (ZERO detached newel!)
    G.box_uv("Int_GrandLobby", "dark_metal", 16.05, 16.58, 16.58, 16.68, Z_1 + 0.94, Z_1 + 1.00)
    G.box_uv("Int_GrandLobby", "dark_metal", 21.82, 22.35, 16.58, 16.68, Z_1 + 0.94, Z_1 + 1.00)
    # Two full-height dark-bronze structural steel columns supporting BOTH mid-landings from floor to ceiling!
    for col_u in (16.24, 22.16):
        G.box_uv("Int_GrandLobby", "dark_metal", col_u - 0.11, col_u + 0.11, 21.70, 21.92, 0.0, 14.38)
    # Open-center flanking Art Deco switchback flights (1F->2F->3F) + sloped glass guardrails & bronze edge stringers!
    G.box_uv("Int_GrandLobby", "int_terrazzo", u_st0, u_st1, 21.8, V_NE - IN, 4.50, 4.70)  # 1F-2F mid-landing
    G.box_uv("Int_GrandLobby", "dark_metal", u_st0, u_st1, 21.74, 21.84, 4.44, 4.72)     # structural landing fascia beam
    add_stair_flight(G, "Int_GrandLobby", u_st0 + 0.25, 16.10, 16.5, 21.8, Z_1, 4.70, along="v", direction=1, n_steps=11)
    add_stair_flight(G, "Int_GrandLobby", 22.30, u_st1 - 0.25, 16.5, 21.8, 4.70, Z_2, along="v", direction=-1, n_steps=11)
    add_sloped_glass_guard(G, "Int_GrandLobby", 16.12, 16.5, 21.8, Z_1, 4.70, direction=1)
    add_sloped_glass_guard(G, "Int_GrandLobby", 22.28, 16.5, 21.8, 4.70, Z_2, direction=-1)
    G.box_uv("Int_GrandLobby", "int_terrazzo", u_st0, u_st1, 21.8, V_NE - IN, 8.75, 8.95)  # 2F-3F mid-landing
    G.box_uv("Int_GrandLobby", "dark_metal", u_st0, u_st1, 21.74, 21.84, 8.69, 8.97)     # structural landing fascia beam
    add_stair_flight(G, "Int_GrandLobby", u_st0 + 0.25, 16.10, 16.5, 21.8, Z_2, 8.95, along="v", direction=1, n_steps=11)
    add_stair_flight(G, "Int_GrandLobby", 22.30, u_st1 - 0.25, 16.5, 21.8, 8.95, Z_3, along="v", direction=-1, n_steps=11)
    add_sloped_glass_guard(G, "Int_GrandLobby", 16.12, 16.5, 21.8, Z_2, 8.95, direction=1)
    add_sloped_glass_guard(G, "Int_GrandLobby", 22.28, 16.5, 21.8, 8.95, Z_3, direction=-1)
    # Brushed-stainless & crystal-clear architectural glass stairwell overlook guardrails on 1F, 2F & 3F (front + BOTH sides!)
    for gz in (Z_2, Z_3):
        G.box_uv("Int_GrandLobby", "int_glass", 16.15, 22.25, 16.48, 16.52, gz + 0.06, gz + 0.96)
        G.box_uv("Int_GrandLobby", "silver", 16.15, 22.25, 16.45, 16.55, gz + 0.96, gz + 1.03)
        for gp in (16.18, 18.2, 20.2, 22.22):
            G.box_uv("Int_GrandLobby", "silver", gp - 0.03, gp + 0.03, 16.45, 16.55, gz, gz + 1.00)
    # Side overlook glass balustrades separating 1F/2F/3F Student Commons, Help Center & Reading Room from Grand Stairwell!
    for gz in (Z_1, Z_2, Z_3):
        for su_g in (u_st0 + 0.04, u_st1 - 0.04):
            G.box_uv("Int_GrandLobby", "int_glass", su_g - 0.02, su_g + 0.02, 16.52, V_NE - IN - 0.05, gz + 0.06, gz + 0.96)
            G.box_uv("Int_GrandLobby", "silver", su_g - 0.045, su_g + 0.045, 16.50, V_NE - IN - 0.02, gz + 0.96, gz + 1.03)
            for gv in (16.55, 19.2, 21.8, V_NE - IN - 0.06):
                G.box_uv("Int_GrandLobby", "silver", su_g - 0.035, su_g + 0.035, gv - 0.03, gv + 0.03, gz, gz + 1.00)
    # 3F full perimeter guard on left flight opening (u in [u_st0..16.15])
    G.box_uv("Int_GrandLobby", "int_glass", u_st0 + 0.1, 16.15, 16.48, 16.52, Z_3 + 0.06, Z_3 + 0.96)
    G.box_uv("Int_GrandLobby", "silver", u_st0 + 0.1, 16.15, 16.45, 16.55, Z_3 + 0.96, Z_3 + 1.03)
    # Mid-landing open-well glass balustrades at v = 21.80 across central lightwell!
    for lz in (4.70, 8.95):
        G.box_uv("Int_GrandLobby", "int_glass", 16.15, 22.25, 21.78, 21.82, lz + 0.06, lz + 0.96)
        G.box_uv("Int_GrandLobby", "silver", 16.15, 22.25, 21.75, 21.85, lz + 0.96, lz + 1.03)
        for gp in (16.18, 18.2, 20.2, 22.22):
            G.box_uv("Int_GrandLobby", "silver", gp - 0.03, gp + 0.03, 21.75, 21.85, lz, lz + 1.00)
    # Grand Stairwell top ceiling & balanced Art Deco ceiling lights (tucked inward so 3F NE windows NEVER blow out!)
    G.box_uv("Int_GrandLobby", "int_ceiling", u_st0, u_st1, 16.5, V_NE - IN, 14.38, 14.48)
    for pu in (15.8, 19.2, 22.6):
        G.box_uv("Int_GrandLobby_LED", "int_led", pu - 0.75, pu + 0.75, 17.8, 19.4, 14.24, 14.34)
        G.box_uv("Int_GrandLobby", "dark_metal", pu - 0.80, pu + 0.80, 17.76, 19.44, 14.33, 14.38)

    # Hollow Recessed Purdue Physics History & Lark-Horovitz Display Case (mounted flush on south lobby wall v=7.75..8.35, facing +v!)
    G.box_uv("Int_1F_Display", "int_dark_wood", 15.2, 23.2, 7.75, 7.86, Z_1, Z_1 + 2.85)       # rear wall carcass
    G.box_uv("Int_1F_Display", "int_dark_wood", 15.2, 23.2, 7.86, 8.38, Z_1, Z_1 + 0.56)       # base plinth
    G.box_uv("Int_1F_Display", "int_dark_wood", 15.2, 23.2, 7.86, 8.38, Z_1 + 2.48, Z_1 + 2.85)  # top frieze valence
    for mu_d in (15.2, 17.2, 19.2, 21.2, 23.08):
        G.box_uv("Int_1F_Display", "int_dark_wood", mu_d, mu_d + 0.12, 7.86, 8.38, Z_1 + 0.56, Z_1 + 2.48)  # hollow bay stiles
    G.box_uv("Int_1F_Display", "int_cream", 15.32, 23.08, 7.86, 7.91, Z_1 + 0.56, Z_1 + 2.48)  # bright cream backliner
    G.box_uv("Int_1F_Display", "int_glass", 15.32, 23.08, 8.34, 8.355, Z_1 + 0.56, Z_1 + 2.48) # crystal-clear front glass
    G.box_uv("Int_1F_Display", "int_led_bright", 15.40, 23.00, 7.98, 8.26, Z_1 + 2.40, Z_1 + 2.47)  # bright showcase LED
    for sz in (Z_1 + 1.00, Z_1 + 1.54, Z_1 + 2.02):
        G.box_uv("Int_1F_Display", "int_oak", 15.32, 23.08, 7.91, 8.30, sz, sz + 0.035)
        for au in (16.15, 18.15, 20.15, 22.15):
            G.cyl_uv("Int_1F_Display", "int_gold", au - 0.32, 8.12, sz + 0.035, sz + 0.33, 0.10, 12)
            G.box_uv("Int_1F_Display", "int_equip", au + 0.05, au + 0.55, 7.96, 8.24, sz + 0.035, sz + 0.28)
            G.box_uv("Int_1F_Display", "int_scope_wave", au + 0.12, au + 0.42, 8.235, 8.255, sz + 0.10, sz + 0.23)

    # =======================================================================
    # C. PHYS 112 (269-SEAT) & PHYS 114 (276-SEAT) TWIN TIERED LECTURE HALLS!
    #    u in [16.2, 39.0], v in [-29.3, +6.6], Z = 2.65..10.90m (double-height!)
    # =======================================================================
    # Acoustic dividing partition between PHYS 112 (u in [16.2, 27.3]) and PHYS 114 (u in [27.7, 39.0])!
    G.box_uv("Int_LecHalls", "int_white", 27.30, 27.70, V_SE_SW + IN, V_NE_IN - IN, Z_1, Z_LEC_ROOF - 0.30)
    # Shared rear demo prep room partition (v = -23.5) with demo pass-through doors!
    add_int_wall(G, "Int_LecHalls", "int_white", "u", -23.5, U_LEC_NW + IN, U_SE_IN - IN, Z_1, Z_LEC_ROOF - 0.30, doors=[21.5, 33.5])

    for hall_nm, ua_h, ub_h in [("Int_PHYS112", 16.3, 27.2), ("Int_PHYS114", 27.8, 38.9)]:
        uc_h = 0.5 * (ua_h + ub_h)
        # Front raised lecture stage & rolling physics demonstration bench (Van de Graaff sphere + optics rail + oscilloscope!)
        G.box_uv(hall_nm, "int_oak", ua_h + 0.6, ub_h - 0.6, -23.3, -18.8, Z_1, Z_1 + 0.36)
        # Giant 30-foot wide matte Purdue-header AV projection screen + sliding dark-green chalkboard (flanked by framed EXIT doors!)
        G.box_uv(hall_nm, "dark_metal", uc_h - 4.50, uc_h + 4.50, -23.46, -23.34, Z_1 + 3.55, Z_1 + 6.65)
        G.box_uv(hall_nm, "int_screen", uc_h - 4.38, uc_h + 4.38, -23.38, -23.30, Z_1 + 3.65, Z_1 + 6.55)
        G.box_uv(hall_nm, "dark_metal", uc_h - 3.35, uc_h + 3.35, -23.44, -23.34, Z_1 + 1.15, Z_1 + 3.25)
        G.box_uv(hall_nm, "int_chalkboard", uc_h - 3.25, uc_h + 3.25, -23.36, -23.30, Z_1 + 1.22, Z_1 + 3.18)
        # Framed front stage egress/prep doors flanking chalkboard (left & right) with vision lites, silver crash bars & glowing green EXIT signs!
        for du_ex in (ua_h + 1.15, ub_h - 1.15):
            G.box_uv(hall_nm, "dark_metal", du_ex - 0.72, du_ex + 0.72, -23.48, -23.34, Z_1 + 0.36, Z_1 + 2.66)
            G.box_uv(hall_nm, "int_oak", du_ex - 0.64, du_ex - 0.03, -23.42, -23.36, Z_1 + 0.36, Z_1 + 2.58)
            G.box_uv(hall_nm, "int_oak", du_ex + 0.03, du_ex + 0.64, -23.42, -23.36, Z_1 + 0.36, Z_1 + 2.58)
            G.box_uv(hall_nm, "int_glass", du_ex - 0.44, du_ex - 0.16, -23.38, -23.34, Z_1 + 1.55, Z_1 + 2.38)
            G.box_uv(hall_nm, "int_glass", du_ex + 0.16, du_ex + 0.44, -23.38, -23.34, Z_1 + 1.55, Z_1 + 2.38)
            G.box_uv(hall_nm, "silver", du_ex - 0.56, du_ex - 0.10, -23.35, -23.30, Z_1 + 1.32, Z_1 + 1.38)
            G.box_uv(hall_nm, "silver", du_ex + 0.10, du_ex + 0.56, -23.35, -23.30, Z_1 + 1.32, Z_1 + 1.38)
            G.box_uv(hall_nm, "dark_metal", du_ex - 0.24, du_ex + 0.24, -23.40, -23.32, Z_1 + 2.74, Z_1 + 2.98)
            G.box_uv(hall_nm, "int_scope_wave", du_ex - 0.20, du_ex + 0.20, -23.33, -23.30, Z_1 + 2.78, Z_1 + 2.94)
        # Rear concourse double entrance doors opening into 1F NE corridor (v = V_NE_IN - IN)!
        G.box_uv(hall_nm, "dark_metal", uc_h - 0.95, uc_h + 0.95, V_NE_IN - IN - 0.12, V_NE_IN - IN + 0.04, Z_1 + 3.12, Z_1 + 5.42)
        G.box_uv(hall_nm, "int_oak", uc_h - 0.86, uc_h - 0.03, V_NE_IN - IN - 0.08, V_NE_IN - IN, Z_1 + 3.12, Z_1 + 5.34)
        G.box_uv(hall_nm, "int_oak", uc_h + 0.03, uc_h + 0.86, V_NE_IN - IN - 0.08, V_NE_IN - IN, Z_1 + 3.12, Z_1 + 5.34)
        G.box_uv(hall_nm, "silver", uc_h - 0.72, uc_h - 0.14, V_NE_IN - IN - 0.14, V_NE_IN - IN - 0.08, Z_1 + 4.08, Z_1 + 4.14)
        G.box_uv(hall_nm, "silver", uc_h + 0.14, uc_h + 0.72, V_NE_IN - IN - 0.14, V_NE_IN - IN - 0.08, Z_1 + 4.08, Z_1 + 4.14)
        # Physics demonstration bench & instructor AV lectern on stage
        G.box_uv(hall_nm, "int_dark_wood", uc_h - 2.6, uc_h + 1.4, -21.2, -20.1, Z_1 + 0.36, Z_1 + 1.24)
        G.box_uv(hall_nm, "int_bench", uc_h - 2.68, uc_h + 1.48, -21.28, -20.02, Z_1 + 1.24, Z_1 + 1.31)
        # Iconic physics demo apparatus on front bench: stainless Van de Graaff sphere + oscilloscope!
        G.cyl_uv(hall_nm, "silver", uc_h - 1.6, -20.6, Z_1 + 1.31, Z_1 + 1.92, 0.055, 10)
        G.cyl_uv(hall_nm, "silver", uc_h - 1.6, -20.6, Z_1 + 1.90, Z_1 + 2.24, 0.19, 14)
        G.box_uv(hall_nm, "int_equip", uc_h + 0.3, uc_h + 0.85, -20.85, -20.40, Z_1 + 1.31, Z_1 + 1.62)
        G.box_uv(hall_nm, "int_scope_wave", uc_h + 0.36, uc_h + 0.68, -20.42, -20.38, Z_1 + 1.38, Z_1 + 1.56)
        # Instructor AV podium
        G.box_uv(hall_nm, "int_oak", uc_h + 2.0, uc_h + 3.2, -21.0, -20.2, Z_1 + 0.36, Z_1 + 1.32)
        G.box_uv(hall_nm, "int_screen", uc_h + 2.2, uc_h + 2.9, -20.62, -20.56, Z_1 + 1.34, Z_1 + 1.58)
        # Warm oak acoustic wall slat panels strictly BELOW clerestory window sills (top 7.55m = 85 cm clear below 8.40m sills!)
        for s_u, dir_in in [(ua_h + 0.04, +1), (ub_h - 0.04, -1)]:
            for pv in (-17.5, -13.0, -8.5, -4.0, 0.5):
                fa, fb = (s_u, s_u + 0.08) if dir_in > 0 else (s_u - 0.08, s_u)
                oa, ob = (s_u + 0.02, s_u + 0.12) if dir_in > 0 else (s_u - 0.12, s_u - 0.02)
                G.box_uv(hall_nm, "dark_metal", fa, fb, pv - 0.06, pv + 3.26, Z_1 + 1.06, Z_1 + 4.94)
                G.box_uv(hall_nm, "int_oak", oa, ob, pv, pv + 3.2, Z_1 + 1.12, Z_1 + 4.88)
        # 12 Sloped Tiered Auditorium Rows (burgundy upholstered seats, grounded cast-iron pedestals & oak armrests!)
        n_tiers = 12
        for r in range(n_tiers):
            vr0 = -17.6 + r * 1.68
            vr1 = vr0 + 1.68
            zr = Z_1 + (r + 1) * 0.26
            G.box_uv(hall_nm, "int_carpet", ua_h + 0.1, ub_h - 0.1, vr0, vr1, Z_1, zr)
            for (sa_b, sb_b) in [(ua_h + 0.4, uc_h - 0.9), (uc_h + 0.9, ub_h - 0.4)]:
                n_st = int((sb_b - sa_b) / 0.62)
                for si in range(n_st):
                    su = sa_b + (sb_b - sa_b) * (si + 0.5) / n_st
                    sv = vr0 + 0.92
                    G.box_uv(hall_nm + "_Seats", "dark_metal", su - 0.05, su + 0.05, sv - 0.05, sv + 0.12, zr, zr + 0.38)
                    G.box_uv(hall_nm + "_Seats", "int_seat_red", su - 0.23, su + 0.23, sv - 0.20, sv + 0.18, zr + 0.38, zr + 0.46)
                    G.box_uv(hall_nm + "_Seats", "int_seat_red", su - 0.23, su + 0.23, sv + 0.15, sv + 0.23, zr + 0.44, zr + 0.94)
                    G.box_uv(hall_nm + "_Seats", "int_oak", su - 0.25, su - 0.20, sv - 0.18, sv + 0.18, zr, zr + 0.60)
                    G.box_uv(hall_nm + "_Seats", "int_oak", su + 0.20, su + 0.25, sv - 0.18, sv + 0.18, zr, zr + 0.60)
        # Rear wheelchair-accessible level concourse deck + acoustic ceiling clouds & bright native LED strips!
        G.box_uv(hall_nm, "int_carpet", ua_h + 0.1, ub_h - 0.1, 2.55, V_NE_IN - IN, Z_1, Z_1 + 3.12)
        G.box_uv(hall_nm, "int_ceiling", ua_h + 0.1, ub_h - 0.1, -23.4, V_NE_IN - IN, Z_LEC_ROOF - 0.35, Z_LEC_ROOF - 0.25)
        for cv in (-19.5, -13.5, -7.5, -1.5, 4.2):
            G.box_uv(hall_nm, "int_ceiling", ua_h + 0.8, ub_h - 0.8, cv - 1.3, cv + 1.3, Z_LEC_ROOF - 0.95, Z_LEC_ROOF - 0.85)
            G.box_uv(hall_nm + "_LED", "int_led_bright", ua_h + 1.2, ub_h - 1.2, cv - 0.14, cv + 0.14, Z_LEC_ROOF - 1.04, Z_LEC_ROOF - 0.95)

    # =======================================================================
    # D. GROUND FLOOR (Z = 0.00m, Ceiling = 2.45m / High-Bay PRIME Lab!)
    # =======================================================================
    # 1. ICONIC PRIME LAB TANDEM VAN DE GRAAFF ACCELERATOR VAULT (u in [-56.6, -24.8], v in [-21.4, 14.0]!)
    # Matches primelab_interior_w2.jpg & primelab_interior_2.jpg (giant ribbed bright red-orange tank, 34 cm clear below ceiling!)
    add_int_wall(G, "Int_PrimeLab", "int_cream", "u", 14.0, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_G, 2.50, doors=[-38.0], glass_front=True)
    # Interior cream concrete vault liners inside NW & SW outer walls (so vault shows clean cream shielding walls!)
    G.box_uv("Int_PrimeLab", "int_cream", U_NW_OUT + 0.44, U_NW_OUT + 0.54, V_NW_SW + 0.50, 14.0, Z_G, 2.45)
    G.box_uv("Int_PrimeLab", "int_cream", U_NW_OUT + 0.54, U_NOTCH_NW - 0.48, V_NW_SW + 0.44, V_NW_SW + 0.54, Z_G, 2.45)
    # Main Ribbed Red-Orange Tandem Accelerator Pressure Vessel (u in [-48.0, -35.0], v = -4.0, zc = 1.18m, R = 0.84m, ribs 0.90m!)
    G.horiz_cyl_u("Int_PrimeLab", "prime_orange", -48.0, -35.0, -4.0, 1.18, 0.84, segs=24)
    G.horiz_cyl_u("Int_PrimeLab", "prime_orange", -48.7, -48.0, -4.0, 1.18, 0.66, segs=20)
    G.horiz_cyl_u("Int_PrimeLab", "prime_orange", -35.0, -34.3, -4.0, 1.18, 0.66, segs=20)
    for ru in (-47.0, -45.0, -43.0, -41.0, -39.0, -37.0, -35.5):
        G.horiz_cyl_u("Int_PrimeLab", "prime_orange", ru - 0.08, ru + 0.08, -4.0, 1.18, 0.90, segs=24)
    # Heavy bolted steel front flange & tank support saddle pedestals!
    G.horiz_cyl_u("Int_PrimeLab", "silver", -34.3, -34.0, -4.0, 1.18, 0.46, segs=16)
    for su_s in (-45.5, -37.5):
        G.box_uv("Int_PrimeLab", "prime_orange", su_s - 0.55, su_s + 0.55, -4.90, -3.10, 0.0, 0.52)
    # Stainless-steel beamline vacuum pipes + grounded steel support stanchions!
    G.horiz_cyl_u("Int_PrimeLab", "silver", -54.5, -48.7, -4.0, 1.18, 0.10, segs=12)
    G.horiz_cyl_u("Int_PrimeLab", "silver", -34.0, -26.5, -4.0, 1.18, 0.10, segs=12)
    G.horiz_cyl_v("Int_PrimeLab", "silver", -28.0, -14.5, -4.0, 1.18, 0.085, segs=12)
    for bsu in (-50.5, -31.5, -28.0):
        G.cyl_uv("Int_PrimeLab", "dark_metal", bsu, -4.0, 0.0, 1.12, 0.045, 8)
    for bsv in (-7.2, -13.0):
        G.cyl_uv("Int_PrimeLab", "dark_metal", -28.0, bsv, 0.0, 1.12, 0.045, 8)
    # Blue Analyzing Magnet & Switching Magnet blocks!
    G.box_uv("Int_PrimeLab", "prime_blue", -53.8, -51.8, -5.0, -3.0, 0.0, 1.65)
    G.box_uv("Int_PrimeLab", "prime_blue", -29.2, -26.8, -5.2, -2.8, 0.0, 1.72)
    G.box_uv("Int_PrimeLab", "prime_blue", -29.0, -27.0, -11.8, -9.8, 0.0, 1.58)
    # Yellow safety perimeter railing separating viewing/control aisle (v = -1.2) from Tandem Accelerator!
    G.box_uv("Int_PrimeLab", "prime_yellow", -49.5, -33.5, -1.25, -1.17, 0.96, 1.03)
    G.box_uv("Int_PrimeLab", "prime_yellow", -49.5, -33.5, -1.24, -1.18, 0.48, 0.53)
    for pr_u in (-49.5, -46.3, -43.1, -39.9, -36.7, -33.5):
        G.box_uv("Int_PrimeLab", "dark_metal", pr_u - 0.035, pr_u + 0.035, -1.25, -1.17, 0.0, 1.03)
    # Overhead yellow bridge crane rail beams (clear above accelerator top 2.08m!)
    G.box_uv("Int_PrimeLab", "prime_yellow", -55.0, -26.0, -8.5, -8.1, 2.28, 2.40)
    G.box_uv("Int_PrimeLab", "prime_yellow", -55.0, -26.0, 0.5, 0.9, 2.28, 2.40)
    # PRIME Lab Control Console, Sample Prep Benches & Right-Aisle Vault Equipment (grounded in primelab_interior_w2.jpg!)
    for cu_p in (-46.0, -39.0, -32.0):
        add_physics_lab_bench(G, "Int_PrimeLab", cu_p, 7.5, Z_G, optics=False)
    # Two tall High-Voltage & Ion-Source Telemetry Control Racks along north vault aisle (v = 3.6..4.4, u = -43.5, -40.5)
    for ru_r in (-43.8, -40.8):
        G.box_uv("Int_PrimeLab", "int_equip", ru_r - 0.65, ru_r + 0.65, 3.60, 4.45, Z_G, 2.02)
        G.box_uv("Int_PrimeLab", "dark_metal", ru_r - 0.58, ru_r + 0.58, 3.56, 3.62, 0.12, 1.94)
        G.box_uv("Int_PrimeLab", "int_scope_wave", ru_r - 0.46, ru_r + 0.05, 3.54, 3.57, 1.38, 1.72)
        G.box_uv("Int_PrimeLab", "int_screen", ru_r + 0.12, ru_r + 0.50, 3.54, 3.57, 1.38, 1.72)
        G.box_uv("Int_PrimeLab", "int_scope_wave", ru_r - 0.46, ru_r + 0.46, 3.54, 3.57, 0.96, 1.18)
        G.box_uv("Int_PrimeLab", "silver", ru_r - 0.54, ru_r - 0.48, 3.51, 3.56, 0.55, 0.88)
        G.box_uv("Int_PrimeLab", "silver", ru_r + 0.48, ru_r + 0.54, 3.51, 3.56, 0.55, 0.88)
    # Heavy Oak Accelerator Maintenance Workbench + Blue Tool Chest + Vacuum Parts + Freestanding Pegboard Tool Panel (u=-36.5, v=2.8..3.7)
    G.box_uv("Int_PrimeLab", "int_oak", -38.3, -34.7, 2.55, 3.55, 0.86, 0.94)
    for lu_w in (-38.1, -34.9):
        for lv_w in (2.65, 3.45):
            G.box_uv("Int_PrimeLab", "dark_metal", lu_w - 0.04, lu_w + 0.04, lv_w - 0.04, lv_w + 0.04, 0.0, 0.86)
    G.box_uv("Int_PrimeLab", "prime_blue", -37.9, -36.5, 2.68, 3.42, 0.04, 0.84)  # rolling machinist tool chest
    for dz_t in (0.24, 0.44, 0.64):
        G.box_uv("Int_PrimeLab", "silver", -37.75, -36.65, 2.64, 2.69, dz_t, dz_t + 0.03)
    G.cyl_uv("Int_PrimeLab", "silver", -35.6, 3.05, 0.94, 1.18, 0.16, 14)       # stainless vacuum flange spool
    G.cyl_uv("Int_PrimeLab", "int_gold", -36.1, 2.95, 0.94, 1.14, 0.09, 10)     # brass coupling
    # Freestanding Pegboard Tool Panel behind workbench (v = 3.55..3.64)
    G.box_uv("Int_PrimeLab", "dark_metal", -38.35, -34.65, 3.54, 3.64, 0.94, 1.94)
    G.box_uv("Int_PrimeLab", "int_equip", -38.25, -34.75, 3.52, 3.56, 1.00, 1.88)
    for tu in (-37.8, -37.2, -36.6, -36.0, -35.4):
        G.box_uv("Int_PrimeLab", "silver", tu - 0.04, tu + 0.04, 3.48, 3.53, 1.25, 1.72)  # hanging wrenches/tools
    # 3-Cylinder SF6 & Nitrogen Gas Bottle Rack (u = -32.6..-31.4, v = 3.3)
    G.box_uv("Int_PrimeLab", "dark_metal", -32.9, -31.1, 3.05, 3.65, 0.0, 0.06)
    G.box_uv("Int_PrimeLab", "prime_yellow", -32.9, -31.1, 3.05, 3.12, 0.95, 1.02)
    for gu_c, gm_c in [(-32.5, "prime_blue"), (-32.0, "cms_green"), (-31.5, "prime_blue")]:
        G.cyl_uv("Int_PrimeLab", gm_c, gu_c, 3.35, 0.06, 1.48, 0.14, 12)
        G.cyl_uv("Int_PrimeLab", "int_gold", gu_c, 3.35, 1.48, 1.62, 0.05, 8)

    # 1B. Ground Floor NW NE Wing: PURDUE PHYSICS INSTRUMENT & MACHINE SHOP (u in [-53.0, -25.2], v in [14.2, 24.4]!)
    add_int_wall(G, "Int_G_Shop", "int_white", "v", -39.0, 14.0, V_NW_NE - IN, Z_G, 2.50, doors=[18.5])
    # Bridgeport vertical milling machines & engine lathes + heavy machinist benches & tool cabinets
    for mu_m in (-49.5, -44.0):
        G.box_uv("Int_G_Shop", "int_equip", mu_m - 0.65, mu_m + 0.65, 16.5, 18.0, Z_G, 1.85)  # vertical mill column
        G.box_uv("Int_G_Shop", "dark_metal", mu_m - 0.85, mu_m + 0.85, 16.2, 17.2, 0.82, 0.96)  # mill table
        G.box_uv("Int_G_Shop", "prime_blue", mu_m - 0.50, mu_m + 0.50, 21.0, 22.8, Z_G, 1.15)   # metal lathe bed
        G.horiz_cyl_u("Int_G_Shop", "silver", mu_m - 0.45, mu_m + 0.45, 21.9, 1.25, 0.14, 12)   # lathe spindle
    for bu_m in (-35.5, -29.0):
        add_physics_lab_bench(G, "Int_G_Shop", bu_m, 17.5, Z_G, optics=False)
        add_physics_lab_bench(G, "Int_G_Shop", bu_m, 22.0, Z_G, optics=False)
    G.box_uv("Int_G_Shop", "prime_blue", -52.6, -51.8, 15.0, 23.2, Z_G, 1.95)  # steel bar-stock & tool cabinets
    # Ground Connecting Neck (u in [-24.5, -14.8]): Detector Fabrication Lab & Electronics Workshop!
    add_int_wall(G, "Int_G_Neck", "int_white", "u", 0.0, U_NOTCH_NW - IN, U_1941_NW + IN, Z_G, 2.50, doors=[-19.5])
    add_int_wall(G, "Int_G_Neck", "int_white", "u", 4.5, U_NOTCH_NW - IN, -21.35, Z_G, 2.50)
    add_int_wall(G, "Int_G_Neck", "int_white", "u", 4.5, -18.65, U_1941_NW + IN, Z_G, 2.50, doors=[-16.6])
    add_int_wall(G, "Int_G_Neck", "int_white", "u", -10.5, U_NOTCH_NW - IN, U_1941_NW + IN, Z_G, 2.50, doors=[-19.5])
    for nv_g in (-16.0, -5.2, 11.2):
        add_physics_lab_bench(G, "Int_G_Neck", -19.6, nv_g, Z_G, optics=False)

    # Ceiling slabs + strictly room-centered LEDs across Ground NW Wing (ZERO wall clipping!)
    add_ceiling_slab(G, "Int_G_PrimeCeil", -53.2, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, 2.42)
    add_ceiling_slab(G, "Int_G_PrimeCeil", U_NW_OUT + IN, -53.2, V_NW_SW + IN, 14.2, 2.42)
    add_ceiling_slab(G, "Int_G_PrimeCeil", U_NW_OUT + IN, -53.2, 19.8, V_NW_NE - IN, 2.42)
    add_room_leds(G, "Int_G_PrimeCeil", U_NW_OUT + IN, U_NOTCH_NW - IN, V_NW_SW + IN, 13.8, 2.42, spiral_duct=True)
    add_room_leds(G, "Int_G_PrimeCeil", -53.0, -39.2, 14.2, V_NW_NE - IN, 2.42)
    add_room_leds(G, "Int_G_PrimeCeil", -38.8, U_NOTCH_NW - IN, 14.2, V_NW_NE - IN, 2.42)

    # 2. Ground Floor NE & SE Corridors, Machine Shop, Instructional Labs, Under-Lecture Demo Prep & SW Loading/Cryo Wing!
    add_int_wall(G, "Int_G_NE", "int_white", "u", 16.5, U_1941_NW + IN, u_st0, Z_G, 2.50, doors=[-9.5, -1.5, 6.5], glass_front=True)
    add_int_wall(G, "Int_G_NE", "int_white", "u", 16.5, u_st1, U_1941_SE - IN, Z_G, 2.50, doors=[29.5, 38.5, 47.0], glass_front=True)
    for lu in (-5.5, 2.5, 34.0, 43.0):
        add_int_wall(G, "Int_G_NE", "int_white", "v", lu, 16.5, V_NE - IN, Z_G, 2.50)
    for lu in (-10.0, -1.5, 6.5, 29.5, 38.5, 47.5):
        add_physics_lab_bench(G, "Int_G_Furn", lu, 20.8, Z_G, optics=(lu > 25))
    # Partitioned Ground Rooms Under PHYS 112/114 (Demo Prep Workshop, Cryogenics/Helium Liquefier & Equipment Storage!)
    add_int_wall(G, "Int_G_SubLec", "int_white", "u", -8.0, U_LEC_NW + IN, U_SE_IN - IN, Z_G, 2.50, doors=[21.5, 33.5])
    add_int_wall(G, "Int_G_SubLec", "int_white", "v", 27.5, V_SE_SW + IN, V_NE_IN - IN, Z_G, 2.50, doors=[-18.0, 0.5])
    for su_l in (21.5, 33.5):
        for sv_l in (-22.0, -14.0, -2.0, 3.2):
            add_physics_lab_bench(G, "Int_G_SubLec", su_l, sv_l, Z_G, optics=False)
    for dv_c in (-26.0, -24.2, -22.4):
        G.cyl_uv("Int_G_SubLec", "silver", 18.2, dv_c, Z_G, Z_G + 1.55, 0.36, 12)  # Cryogenic liquid-helium dewars!
    # Partitioned Ground SW Annex: Loading/Receiving Bay, Cryo/Machine Shop & SW Entrance Vestibule!
    add_int_wall(G, "Int_G_Annex", "int_white", "v", -0.5, -24.5, 2.2, Z_G, 2.50, doors=[-18.0, -8.5])
    add_int_wall(G, "Int_G_Annex", "int_white", "u", -11.5, U_1941_NW + IN, -0.5, Z_G, 2.50, doors=[-7.5])
    for au_s in (-10.0, -4.5):
        add_physics_lab_bench(G, "Int_G_Annex", au_s, -17.5, Z_G, optics=False)
        add_physics_lab_bench(G, "Int_G_Annex", au_s, -4.5, Z_G, optics=False)
    # Receiving racks & shipping bench by SW roll-up dock (u in [1.0, 9.0], v in [-13.5, -3.5])
    for ru_d in (2.2, 5.0, 7.8):
        G.box_uv("Int_G_Annex", "int_equip", ru_d - 0.35, ru_d + 0.35, -7.8, -4.0, Z_G, Z_G + 2.05)
    add_table_set(G, "Int_G_Annex", 3.5, -10.5, Z_G, w=2.4, d=1.0, chair_mat="int_seat_dark")
    # Ceiling slabs + strictly per-room LEDs for Ground SW Annex, NE, SE, Neck & Under-Lecture (ZERO wall clipping!)
    add_ceiling_slab(G, "Int_G_AnnexCeil", -19.0, -2.8, V_SW_EXT + IN, V_NW_SW, 2.42)
    add_ceiling_slab(G, "Int_G_AnnexCeil", U_1941_NW + IN, -2.8, V_NW_SW, 2.4, 2.42)
    add_ceiling_slab(G, "Int_G_AnnexCeil", -2.8, -0.3, -24.7, -3.2, 2.42)
    add_ceiling_slab(G, "Int_G_AnnexCeil", -0.3, 9.5, -14.0, -3.2, 2.42)
    add_room_leds(G, "Int_G_AnnexCeil", -18.8, -2.9, V_SW_EXT + IN, V_NW_SW - 0.1, 2.42)
    add_room_leds(G, "Int_G_AnnexCeil", U_1941_NW + IN, -0.7, -21.8, -11.7, 2.42)
    add_room_leds(G, "Int_G_AnnexCeil", U_1941_NW + IN, -2.9, -11.3, 2.2, 2.42)
    add_room_leds(G, "Int_G_AnnexCeil", -0.3, 9.4, -13.9, -3.3, 2.42)
    # Enclosed Ground-floor Restrooms (SE corridor side, u in [40.2, 44.5], v in [0.0, 6.8])
    add_int_wall(G, "Int_G_Rest", "int_white", "v", 44.5, 0.0, 6.8, Z_G, 2.50, doors=[1.8, 5.2])
    add_int_wall(G, "Int_G_Rest", "int_white", "u", 0.0, U_SE_IN + IN, 44.5, Z_G, 2.50)
    add_int_wall(G, "Int_G_Rest", "int_white", "u", 3.4, U_SE_IN + IN, 44.5, Z_G, 2.50)
    add_int_wall(G, "Int_G_Rest", "int_white", "u", 6.8, U_SE_IN + IN, 44.5, Z_G, 2.50)
    for sv in (1.2, 2.2, 4.6, 5.6):
        G.box_uv("Int_G_Rest", "int_cream", 40.3, 42.0, sv - 0.03, sv + 0.03, Z_G + 0.25, Z_G + 1.95)
    G.box_uv("Int_G_Rest", "stone", 43.2, 44.0, 0.4, 3.0, Z_G + 0.78, Z_G + 0.86)
    G.box_uv("Int_G_Rest", "stone", 43.2, 44.0, 3.8, 6.4, Z_G + 0.78, Z_G + 0.86)
    # SE Ground Wing Labs & Machine Shop
    add_int_wall(G, "Int_G_SE", "int_white", "v", 45.2, V_SE_SW + IN, 0.0, Z_G, 2.50, doors=[-24.0, -14.0, -5.0])
    for dv in (-19.0, -9.5):
        add_int_wall(G, "Int_G_SE", "int_white", "u", dv, 45.2, U_1941_SE - IN, Z_G, 2.50)
    for rv in (-24.0, -14.0, -5.0):
        add_physics_lab_bench(G, "Int_G_Furn", 49.0, rv, Z_G, optics=False)
    add_ceiling_slab(G, "Int_G_Ceil", U_1941_NW + IN, u_st0, V_NE_IN + IN, V_NE - IN, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", u_st1, U_1941_SE - IN, V_NE_IN + IN, V_NE - IN, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", u_st0, u_st1, V_NE_IN + IN, 16.5, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", 43.2, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", U_SE_IN + IN, 43.2, -24.0, V_NE_IN + IN, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, V_NW_SW + IN, V_NOTCH_NE - IN, 2.42)
    add_ceiling_slab(G, "Int_G_Ceil", U_LEC_NW + IN, U_SE_IN + IN, V_SE_SW + IN, V_NE_IN + IN, 2.42)
    # Per-room LEDs: Ground NE rooms & corridor
    for ra, rb in [(U_1941_NW + IN, -5.6), (-5.4, 2.4), (2.6, u_st0 - 0.1), (u_st1 + 0.1, 33.9), (34.1, 42.9), (43.1, U_1941_SE - IN)]:
        add_room_leds(G, "Int_G_Ceil", ra, rb, 16.6, V_NE - IN, 2.42)
    add_room_leds(G, "Int_G_Ceil", U_1941_NW + IN, U_1941_SE - IN, V_NE_IN + IN, 16.4, 2.42)
    # Per-room LEDs: Ground SE rooms, corridor & restrooms
    for va, vb in [(V_SE_SW + IN, -19.1), (-18.9, -9.6), (-9.4, -0.1), (0.1, V_NE_IN + IN)]:
        add_room_leds(G, "Int_G_Ceil", 45.3, U_1941_SE - IN, va, vb, 2.42)
    add_room_leds(G, "Int_G_Ceil", 40.2, 45.0, -23.9, -0.1, 2.42)
    add_room_leds(G, "Int_G_Ceil", 40.2, 44.3, 0.1, 3.3, 2.42)
    add_room_leds(G, "Int_G_Ceil", 40.2, 44.3, 3.5, 6.7, 2.42)
    # Per-room LEDs: Ground Neck & Under-Lecture
    for va, vb in [(V_NW_SW + IN, -10.6), (-10.4, -0.1), (0.1, 4.4), (7.4, V_NOTCH_NE - IN)]:
        add_room_leds(G, "Int_G_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, va, vb, 2.42)
    for ua, ub in [(U_LEC_NW + IN, 27.4), (27.6, U_SE_IN - IN)]:
        add_room_leds(G, "Int_G_Ceil", ua, ub, V_SE_SW + IN, -8.1, 2.42)
        add_room_leds(G, "Int_G_Ceil", ua, ub, -7.9, V_NE_IN - IN, 2.42)

    # =======================================================================
    # E. FIRST FLOOR (Z = 2.65m, Ceiling = 6.45m — STUDENT COMMONS, ITAP LABS & NW TEACHING LABS!)
    # =======================================================================
    # 1. NE Front Wing: Student Commons (u in [24.8, 39.5]) & ITaP Computer Labs 116/117 (u in [-14.2, 13.6])
    add_int_wall(G, "Int_1F_NE", "int_white", "u", 16.5, U_1941_NW + IN, u_st0, Z_1, 6.50, doors=[-9.5, -1.5, 6.5], glass_front=True)
    add_int_wall(G, "Int_1F_NE", "int_white", "u", 16.5, u_st1, U_1941_SE - IN, Z_1, 6.50, doors=[29.5, 39.0, 47.0], glass_front=True)
    for lu in (-5.5, 2.5, 35.5, 43.5):
        add_int_wall(G, "Int_1F_NE", "int_white", "v", lu, 16.5, V_NE - IN, Z_1, 6.50)
    # Student Commons lounge & collaboration zone (u in [25.0, 35.4], v in [16.8, 24.5])
    G.box_uv("Int_1F_Commons", "int_carpet", 25.2, 35.2, 16.8, 24.5, Z_1, Z_1 + 0.025)
    G.box_uv("Int_1F_Commons", "int_navy", 35.28, 35.42, 16.8, 24.5, Z_1, 6.48)
    G.box_uv("Int_1F_Commons", "int_whiteboard", 35.22, 35.28, 18.2, 23.0, Z_1 + 1.05, Z_1 + 2.35)
    G.cyl_uv("Int_1F_Commons", "int_oak", 28.5, 20.6, Z_1 + 0.44, Z_1 + 0.49, 0.72, 20)
    G.cyl_uv("Int_1F_Commons", "dark_metal", 28.5, 20.6, Z_1, Z_1 + 0.44, 0.12, 12)
    for ang_d in (35, 145, 215, 325):
        ar = math.radians(ang_d)
        add_sculpted_club_chair(G, "Int_1F_Commons", 28.5 + 1.55 * math.cos(ar), 20.6 + 1.55 * math.sin(ar),
                                Z_1, mat="int_fabric_blue", facing_deg=ang_d + 90)
    add_table_set(G, "Int_1F_Commons", 32.8, 20.6, Z_1, w=2.8, d=1.2, chair_mat="int_seat_dark")
    # ITaP Computer Labs & Advising rooms
    for lu in (-10.0, -1.5, 6.5, 39.5, 47.5):
        add_physics_lab_bench(G, "Int_1F_Labs", lu, 20.8, Z_1, optics=False)
    # 1F SE Wing Classrooms & Offices
    add_int_wall(G, "Int_1F_SE", "int_white", "v", 45.2, V_SE_SW + IN, V_NE_IN + IN, Z_1, 6.50, doors=[-24.0, -14.0, -5.0, 3.0], glass_front=True)
    for dv in (-19.0, -9.5, -0.5):
        add_int_wall(G, "Int_1F_SE", "int_white", "u", dv, 45.2, U_1941_SE - IN, Z_1, 6.50)
    for rv in (-24.0, -14.0, -5.0, 3.0):
        add_table_set(G, "Int_1F_SE", 49.0, rv, Z_1, w=2.6, d=1.1, chair_mat="int_fabric_blue")
    # 1F NW Addition Undergraduate Physics Teaching Labs (exposed spiral ducts + bright aisle LEDs!)
    add_int_wall(G, "Int_1F_NW", "int_white", "u", 0.0, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_1, 6.50, doors=[-50.0, -40.0, -30.0], glass_front=True)
    add_int_wall(G, "Int_1F_NW", "int_white", "u", 4.5, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_1, 6.50, doors=[-50.0, -40.0, -30.0], glass_front=True)
    for lu in (-45.0, -35.0):
        add_int_wall(G, "Int_1F_NW", "int_white", "v", lu, V_NW_SW + IN, 0.0, Z_1, 6.50)
        add_int_wall(G, "Int_1F_NW", "int_white", "v", lu, 4.5, V_NW_NE - IN, Z_1, 6.50)
    for lu in (-50.5, -40.0, -30.0):
        for lv in (-16.0, -10.5, -5.0, 10.0, 15.5, 20.5):
            add_physics_lab_bench(G, "Int_1F_NWLabs", lu, lv, Z_1, optics=(lv > 5.0))
    # Framed teaching whiteboard & steel apparatus cabinet inside 1F NW Optics Lab (u = -45.14, facing -u!)
    G.box_uv("Int_1F_NWLabs", "dark_metal", -45.18, -45.08, 13.42, 19.58, Z_1 + 0.98, Z_1 + 2.42)
    G.box_uv("Int_1F_NWLabs", "int_whiteboard", -45.20, -45.15, 13.52, 19.48, Z_1 + 1.06, Z_1 + 2.34)
    G.box_uv("Int_1F_NWLabs", "int_equip", -45.65, -45.10, 7.2, 10.4, Z_1, Z_1 + 2.05)
    # 1F SW Mall Entrance Lobby & Computational Physics / Electronics Annex!
    add_int_wall(G, "Int_1F_Annex", "int_white", "v", -0.5, -24.5, 2.2, Z_1, 6.95, doors=[-18.0, -8.5], glass_front=True)
    add_int_wall(G, "Int_1F_Annex", "int_white", "u", -11.5, U_1941_NW + IN, -0.5, Z_1, 6.95, doors=[-7.5], glass_front=True)
    # SW Mall Welcome Lobby seating & reception counter (u in [-18.5, -3.5], v in [-26.8, -22.2])
    G.box_uv("Int_1F_Annex", "int_oak", -10.5, -6.5, -24.2, -23.4, Z_1, Z_1 + 1.05)
    for sc_sw in (-16.5, -14.2):
        add_sculpted_club_chair(G, "Int_1F_Annex", sc_sw, -24.8, Z_1, mat="int_fabric_blue", facing_deg=0)
    G.box_uv("Int_1F_Annex", "int_oak", -17.0, -13.7, -23.5, -22.8, Z_1 + 0.42, Z_1 + 0.47)
    for au_1 in (-10.0, -4.5):
        add_table_set(G, "Int_1F_Annex", au_1, -17.5, Z_1, w=2.6, d=1.1, chair_mat="int_fabric_blue")
        add_physics_lab_bench(G, "Int_1F_Annex", au_1, -5.0, Z_1, optics=False)
    for au_e in (3.2, 6.8):
        add_physics_lab_bench(G, "Int_1F_Annex", au_e, -8.5, Z_1, optics=False)
    # 1F Connecting Neck Partitions & Seminar/Lab Suites (continuous corridor v=0..4.5, seals SW corner windows!)
    add_int_wall(G, "Int_1F_Neck", "int_white", "u", 0.0, U_NOTCH_NW - IN, U_1941_NW + IN, Z_1, 6.50, doors=[-19.5], glass_front=True)
    add_int_wall(G, "Int_1F_Neck", "int_white", "u", 4.5, U_NOTCH_NW - IN, -21.35, Z_1, 6.50)
    add_int_wall(G, "Int_1F_Neck", "int_white", "u", 4.5, -18.65, U_1941_NW + IN, Z_1, 6.50, doors=[-16.6], glass_front=True)
    add_int_wall(G, "Int_1F_Neck", "int_white", "u", -10.5, U_NOTCH_NW - IN, U_1941_NW + IN, Z_1, 6.50, doors=[-19.5])
    for nv_1 in (-16.0, -5.2, 11.2):
        add_table_set(G, "Int_1F_Neck", -19.6, nv_1, Z_1, w=2.8, d=1.1, chair_mat="int_fabric_blue")
    # 1F Ceilings + strictly per-room & per-corridor LEDs (ZERO LED wall clipping in Optics Lab or anywhere else!)
    add_ceiling_slab(G, "Int_1F_AnnexCeil", -19.0, -2.8, V_SW_EXT + IN, V_NW_SW, 6.95)
    add_ceiling_slab(G, "Int_1F_AnnexCeil", U_1941_NW + IN, -2.8, V_NW_SW, 2.4, 6.95)
    add_ceiling_slab(G, "Int_1F_AnnexCeil", -2.8, -0.3, -24.7, -3.2, 6.95)
    add_ceiling_slab(G, "Int_1F_AnnexCeil", -0.3, 9.5, -14.0, -3.2, 6.95)
    add_room_leds(G, "Int_1F_AnnexCeil", -18.8, -2.9, V_SW_EXT + IN, V_NW_SW - 0.1, 6.95)
    add_room_leds(G, "Int_1F_AnnexCeil", U_1941_NW + IN, -0.7, -21.8, -11.7, 6.95)
    add_room_leds(G, "Int_1F_AnnexCeil", U_1941_NW + IN, -2.9, -11.3, 2.2, 6.95)
    add_room_leds(G, "Int_1F_AnnexCeil", -0.3, 9.4, -13.9, -3.3, 6.95)
    add_ceiling_slab(G, "Int_1F_Ceil", U_1941_NW + IN, u_st0, V_NE_IN + IN, V_NE - IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", u_st1, U_1941_SE - IN, V_NE_IN + IN, V_NE - IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", u_st0, u_st1, V_NE_IN + IN, 16.5, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", 43.2, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", U_SE_IN + IN, 43.2, -24.0, V_NE_IN + IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", -53.2, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", U_NW_OUT + IN, -53.2, V_NW_SW + IN, 14.2, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", U_NW_OUT + IN, -53.2, 19.8, V_NW_NE - IN, 6.42)
    add_ceiling_slab(G, "Int_1F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, V_NW_SW + IN, V_NOTCH_NE - IN, 6.42)
    # 1F Per-room LEDs: NE rooms & corridor
    for ra, rb in [(U_1941_NW + IN, -5.6), (-5.4, 2.4), (2.6, u_st0 - 0.1), (u_st1 + 0.1, 35.4), (35.6, 43.4), (43.6, U_1941_SE - IN)]:
        add_room_leds(G, "Int_1F_Ceil", ra, rb, 16.6, V_NE - IN, 6.42)
    add_room_leds(G, "Int_1F_Ceil", U_1941_NW + IN, U_1941_SE - IN, V_NE_IN + IN, 16.4, 6.42)
    # 1F Per-room LEDs: SE rooms & corridor
    for va, vb in [(V_SE_SW + IN, -19.1), (-18.9, -9.6), (-9.4, -0.6), (-0.4, V_NE_IN + IN)]:
        add_room_leds(G, "Int_1F_Ceil", 45.3, U_1941_SE - IN, va, vb, 6.42)
    add_room_leds(G, "Int_1F_Ceil", 40.2, 45.0, -23.9, V_NE_IN + IN, 6.42)
    # 1F Per-room LEDs: NW main labs (strictly inside each room between u=-45,-35 & v=0,4.5!) + corridor + Neck!
    for ua, ub in [(U_NW_OUT + IN, -45.2), (-44.8, -35.2), (-34.8, U_NOTCH_NW - IN)]:
        add_room_leds(G, "Int_1F_Ceil", ua, ub, V_NW_SW + IN, -0.2, 6.42)
    add_room_leds(G, "Int_1F_Ceil", -53.0, -45.2, 4.7, V_NW_NE - IN, 6.42)
    add_room_leds(G, "Int_1F_Ceil", -44.8, -35.2, 4.7, V_NW_NE - IN, 6.42)
    add_room_leds(G, "Int_1F_Ceil", -34.8, U_NOTCH_NW - IN, 4.7, V_NW_NE - IN, 6.42)
    add_room_leds(G, "Int_1F_Ceil", U_NW_OUT + IN, U_NOTCH_NW - IN, 0.2, 4.3, 6.42, spiral_duct=True)
    for va, vb in [(V_NW_SW + IN, -10.6), (-10.4, -0.2), (0.2, 4.3), (7.4, V_NOTCH_NE - IN)]:
        add_room_leds(G, "Int_1F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, va, vb, 6.42)

    # =======================================================================
    # F. SECOND FLOOR (Z = 6.75m, Ceiling = 10.80m — PHYS 290 HELP CENTER, SPS 236 LOUNGE, READING ROOM, SKYBRIDGE!)
    # =======================================================================
    add_int_wall(G, "Int_2F_NE", "int_white", "u", 16.5, U_1941_NW + IN, u_st0, Z_2, 10.85, doors=[-9.5, -1.5, 6.5], glass_front=True)
    add_int_wall(G, "Int_2F_NE", "int_white", "u", 16.5, u_st1, U_1941_SE - IN, Z_2, 10.85, doors=[29.5, 38.5, 47.0], glass_front=True)
    for lu in (-3.0, 36.5, 44.5):
        add_int_wall(G, "Int_2F_NE", "int_white", "v", lu, 16.5, V_NE - IN, Z_2, 10.85)
    # PHYS 290 Physics Help Center (u in [-2.8, 13.4], v in [16.7, 24.5]): collaborative tables + framed whiteboards & oak credenza!
    G.box_uv("Int_2F_Help", "dark_metal", -2.78, -2.70, 17.42, 23.88, Z_2 + 0.94, Z_2 + 2.52)
    G.box_uv("Int_2F_Help", "int_whiteboard", -2.72, -2.66, 17.50, 23.80, Z_2 + 1.00, Z_2 + 2.45)
    G.box_uv("Int_2F_Help", "int_teal", 13.28, 13.42, 16.7, 24.5, Z_2, 10.82)
    G.box_uv("Int_2F_Help", "int_oak", 12.65, 13.26, 18.2, 23.0, Z_2, Z_2 + 0.86)
    G.box_uv("Int_2F_Help", "int_dark_wood", 12.60, 13.28, 18.15, 23.05, Z_2 + 0.86, Z_2 + 0.91)
    for hu in (0.5, 5.2, 9.8):
        add_table_set(G, "Int_2F_Help", hu, 20.6, Z_2, w=2.8, d=1.2, chair_mat="int_fabric_blue")
    # PHYS 236 SPS Student Lounge (u in [-14.0, -3.2], v in [16.7, 24.5]): sculpted lounge seating & chalkboard!
    G.box_uv("Int_2F_SPS", "int_carpet", -13.8, -3.3, 16.8, 24.5, Z_2, Z_2 + 0.025)
    G.box_uv("Int_2F_SPS", "int_chalkboard", -13.92, -13.85, 18.0, 23.2, Z_2 + 1.0, Z_2 + 2.35)
    for sc_u in (-10.5, -6.5):
        add_sculpted_club_chair(G, "Int_2F_SPS", sc_u, 18.4, Z_2, mat="int_leather", facing_deg=0)
        add_sculpted_club_chair(G, "Int_2F_SPS", sc_u, 22.8, Z_2, mat="int_fabric_blue", facing_deg=180)
    G.box_uv("Int_2F_SPS", "int_oak", -11.2, -5.8, 20.1, 21.1, Z_2 + 0.42, Z_2 + 0.47)
    G.box_uv("Int_2F_SPS", "dark_metal", -10.8, -6.2, 20.4, 20.8, Z_2, Z_2 + 0.42)
    # Former Physics Library / Quiet Reading Room (u in [25.0, 36.3], v in [16.7, 24.5]): oak bookstacks & study tables!
    for bu in (26.2, 28.6, 31.0):
        G.box_uv("Int_2F_Lib", "int_dark_wood", bu - 0.22, bu + 0.22, 17.6, 20.8, Z_2, Z_2 + 2.15)
    add_table_set(G, "Int_2F_Lib", 33.8, 20.6, Z_2, w=3.4, d=1.3, chair_mat="int_seat_dark")
    add_table_set(G, "Int_2F_NE", 40.5, 20.6, Z_2, w=2.8, d=1.1, chair_mat="int_fabric_blue")
    add_table_set(G, "Int_2F_NE", 48.2, 20.6, Z_2, w=2.8, d=1.1, chair_mat="int_seat_dark")
    # 2F SE Wing (connects directly into 2F Glazed MSEE Skybridge at v=5.10!)
    add_int_wall(G, "Int_2F_SE", "int_white", "v", 45.2, V_SE_SW + IN, 1.5, Z_2, 10.85, doors=[-24.0, -14.0, -5.0], glass_front=True)
    for dv in (-19.0, -9.5):
        add_int_wall(G, "Int_2F_SE", "int_white", "u", dv, 45.2, U_1941_SE - IN, Z_2, 10.85)
    for rv in (-24.0, -14.0, -5.0):
        add_table_set(G, "Int_2F_SE", 49.0, rv, Z_2, w=2.6, d=1.1, chair_mat="int_seat_dark")
    # 2F NW Quantum Optics & Condensed Matter Research Labs
    add_int_wall(G, "Int_2F_NW", "int_white", "u", 0.0, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_2, 10.85, doors=[-50.0, -40.0, -30.0], glass_front=True)
    add_int_wall(G, "Int_2F_NW", "int_white", "u", 4.5, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_2, 10.85, doors=[-50.0, -40.0, -30.0], glass_front=True)
    for lu in (-45.0, -35.0):
        add_int_wall(G, "Int_2F_NW", "int_white", "v", lu, V_NW_SW + IN, 0.0, Z_2, 10.85)
        add_int_wall(G, "Int_2F_NW", "int_white", "v", lu, 4.5, V_NW_NE - IN, Z_2, 10.85)
    for lu in (-50.5, -40.0, -30.0):
        for lv in (-14.5, -7.5, 11.5, 18.5):
            add_physics_lab_bench(G, "Int_2F_NWLabs", lu, lv, Z_2, optics=True)
    # 2F Connecting Neck Partitions & Seminar/Research Offices (continuous corridor v=0..4.5, seals SW corner!)
    add_int_wall(G, "Int_2F_Neck", "int_white", "u", 0.0, U_NOTCH_NW - IN, U_1941_NW + IN, Z_2, 10.85, doors=[-19.5], glass_front=True)
    add_int_wall(G, "Int_2F_Neck", "int_white", "u", 4.5, U_NOTCH_NW - IN, -21.35, Z_2, 10.85)
    add_int_wall(G, "Int_2F_Neck", "int_white", "u", 4.5, -18.65, U_1941_NW + IN, Z_2, 10.85, doors=[-16.6], glass_front=True)
    add_int_wall(G, "Int_2F_Neck", "int_white", "u", -10.5, U_NOTCH_NW - IN, U_1941_NW + IN, Z_2, 10.85, doors=[-19.5])
    for nv_2 in (-16.0, -5.2, 11.2):
        add_table_set(G, "Int_2F_Neck", -19.6, nv_2, Z_2, w=2.8, d=1.1, chair_mat="int_seat_dark")
    # 2F Ceilings + strictly per-room & per-corridor LEDs (ZERO LED wall clipping!)
    add_ceiling_slab(G, "Int_2F_Ceil", U_1941_NW + IN, u_st0, V_NE_IN + IN, V_NE - IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", u_st1, U_1941_SE - IN, V_NE_IN + IN, V_NE - IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", u_st0, u_st1, V_NE_IN + IN, 16.5, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", 43.2, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", U_SE_IN + IN, 43.2, -24.0, V_NE_IN + IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", -53.2, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", U_NW_OUT + IN, -53.2, V_NW_SW + IN, 14.2, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", U_NW_OUT + IN, -53.2, 19.8, V_NW_NE - IN, 10.75)
    add_ceiling_slab(G, "Int_2F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, V_NW_SW + IN, V_NOTCH_NE - IN, 10.75)
    for ra, rb in [(U_1941_NW + IN, -3.1), (-2.9, u_st0 - 0.1), (u_st1 + 0.1, 36.4), (36.6, 44.4), (44.6, U_1941_SE - IN)]:
        add_room_leds(G, "Int_2F_Ceil", ra, rb, 16.6, V_NE - IN, 10.75)
    add_room_leds(G, "Int_2F_Ceil", U_1941_NW + IN, U_1941_SE - IN, V_NE_IN + IN, 16.4, 10.75)
    for va, vb in [(V_SE_SW + IN, -19.1), (-18.9, -9.6), (-9.4, 1.4)]:
        add_room_leds(G, "Int_2F_Ceil", 45.3, U_1941_SE - IN, va, vb, 10.75)
    add_room_leds(G, "Int_2F_Ceil", 40.2, 45.0, -23.9, 1.4, 10.75)
    add_room_leds(G, "Int_2F_Ceil", 40.2, U_1941_SE - IN, 1.6, V_NE_IN + IN, 10.75)
    for ua, ub in [(U_NW_OUT + IN, -45.2), (-44.8, -35.2), (-34.8, U_NOTCH_NW - IN)]:
        add_room_leds(G, "Int_2F_Ceil", ua, ub, V_NW_SW + IN, -0.2, 10.75)
    add_room_leds(G, "Int_2F_Ceil", -53.0, -45.2, 4.7, V_NW_NE - IN, 10.75)
    add_room_leds(G, "Int_2F_Ceil", -44.8, -35.2, 4.7, V_NW_NE - IN, 10.75)
    add_room_leds(G, "Int_2F_Ceil", -34.8, U_NOTCH_NW - IN, 4.7, V_NW_NE - IN, 10.75)
    add_room_leds(G, "Int_2F_Ceil", U_NW_OUT + IN, U_NOTCH_NW - IN, 0.2, 4.3, 10.75, spiral_duct=True)
    for va, vb in [(V_NW_SW + IN, -10.6), (-10.4, -0.2), (0.2, 4.3), (7.4, V_NOTCH_NE - IN)]:
        add_room_leds(G, "Int_2F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, va, vb, 10.75)

    # =======================================================================
    # G. THIRD FLOOR (Z = 11.15m, Ceiling = 14.35m — ICONIC CERN CMS DETECTOR MURAL + OFFICES + SEMINAR!)
    # =======================================================================
    add_int_wall(G, "Int_3F_NE", "int_white", "u", 16.5, U_1941_NW + IN, u_st0, Z_3, 14.40, doors=[-9.5, -1.5, 6.5])
    add_int_wall(G, "Int_3F_NE", "int_white", "u", 16.5, u_st1, U_1941_SE - IN, Z_3, 14.40, doors=[29.5, 38.5, 47.0])
    for lu in (-5.5, 2.5, 34.0, 43.0):
        add_int_wall(G, "Int_3F_NE", "int_white", "v", lu, 16.5, V_NE - IN, Z_3, 14.40)

    # ICONIC 3RD-FLOOR CERN CMS PARTICLE DETECTOR MURAL GALLERY (mounted on corridor wall v=16.32, u in [-2.5, 8.5]!)
    # 12-sector segmented red iron muon return yoke, gold solenoid, blue HCAL, green ECAL, glowing beam core & radial particle tracks!
    G.box_uv("Int_3F_CMSMural", "dark_metal", -2.6, 8.6, 16.22, 16.36, Z_3 + 0.14, Z_3 + 3.06)
    G.box_uv("Int_3F_CMSMural", "int_navy", -2.42, 8.42, 16.18, 16.24, Z_3 + 0.24, Z_3 + 2.96)
    uc_m, zc_m = 3.0, Z_3 + 1.60
    # Outer 12-sided segmented red iron muon return yoke (3 concentric rings separated by dark muon chamber gaps!)
    for r_in, r_out, mkey, dv_off in [
        (1.06, 1.30, "cms_red", 0.025),
        (0.92, 1.01, "cms_red", 0.032),
        (0.80, 0.88, "cms_gold", 0.040),
        (0.58, 0.77, "cms_blue", 0.048),
        (0.36, 0.54, "cms_green", 0.056),
        (0.14, 0.33, "int_gold", 0.064),
    ]:
        n_sec = 12
        for k in range(n_sec):
            a0 = 2 * math.pi * k / n_sec + 0.035
            a1 = 2 * math.pi * (k + 1) / n_sec - 0.035
            pts_s = [
                uvz_to_xyz(uc_m + r_in * math.cos(a0), 16.18 - dv_off, zc_m + r_in * math.sin(a0)),
                uvz_to_xyz(uc_m + r_out * math.cos(a0), 16.18 - dv_off, zc_m + r_out * math.sin(a0)),
                uvz_to_xyz(uc_m + r_out * math.cos(a1), 16.18 - dv_off, zc_m + r_out * math.sin(a1)),
                uvz_to_xyz(uc_m + r_in * math.cos(a1), 16.18 - dv_off, zc_m + r_in * math.sin(a1)),
            ]
            G.quad_3d("Int_3F_CMSMural", mkey, pts_s[0], pts_s[3], pts_s[2], pts_s[1])
    # Central glowing proton-proton collision core + 5 colorful reconstructed particle tracks!
    pts_core = [uvz_to_xyz(uc_m + 0.11 * math.cos(2 * math.pi * k / 16), 16.105,
                           zc_m + 0.11 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    G.poly_3d("Int_3F_CMSMural", "int_led", list(reversed(pts_core)))
    for ang_tr, tr_len, tr_mat in [(22, 1.24, "int_scope_wave"), (138, 1.22, "prime_yellow"),
                                   (218, 1.18, "int_scope_wave"), (305, 1.25, "prime_yellow"), (78, 0.95, "cms_gold")]:
        ar = math.radians(ang_tr)
        nx_t, nz_t = -math.sin(ar) * 0.018, math.cos(ar) * 0.018
        p0 = uvz_to_xyz(uc_m + nx_t, 16.098, zc_m + nz_t)
        p1 = uvz_to_xyz(uc_m - nx_t, 16.098, zc_m - nz_t)
        p2 = uvz_to_xyz(uc_m + tr_len * math.cos(ar) - nx_t, 16.098, zc_m + tr_len * math.sin(ar) - nz_t)
        p3 = uvz_to_xyz(uc_m + tr_len * math.cos(ar) + nx_t, 16.098, zc_m + tr_len * math.sin(ar) + nz_t)
        G.quad_3d("Int_3F_CMSMural", tr_mat, p0, p1, p2, p3)
    # Framed explanatory Purdue Physics / CERN LHC museum plaques flanking the CMS detector graphic!
    for pu_p in (-1.1, 7.1):
        G.box_uv("Int_3F_CMSMural", "dark_metal", pu_p - 0.88, pu_p + 0.88, 16.15, 16.20, Z_3 + 0.80, Z_3 + 2.42)
        G.box_uv("Int_3F_CMSMural", "int_cream", pu_p - 0.82, pu_p + 0.82, 16.13, 16.16, Z_3 + 0.86, Z_3 + 2.36)
        G.box_uv("Int_3F_CMSMural", "cms_gold", pu_p - 0.74, pu_p + 0.74, 16.115, 16.135, Z_3 + 2.14, Z_3 + 2.28)
        for tz_l in (Z_3 + 1.92, Z_3 + 1.66, Z_3 + 1.40, Z_3 + 1.14):
            G.box_uv("Int_3F_CMSMural", "int_navy", pu_p - 0.70, pu_p + 0.62, 16.115, 16.135, tz_l, tz_l + 0.09)
    # Subtle glare-free gallery track light bar (replaces blown-out int_led_bright strip!)
    G.box_uv("Int_3F_CMSMural", "dark_metal", -2.2, 8.2, 15.55, 15.72, 14.20, 14.28)
    G.box_uv("Int_3F_CMSMural", "int_led", -2.0, 8.0, 15.58, 15.69, 14.15, 14.20)

    # 3F Faculty Offices, Seminar Room & NW Research Suites (with whiteboards & credenzas!)
    for lu in (-10.0, -1.5, 6.5, 29.5, 38.5, 47.5):
        add_table_set(G, "Int_3F_Furn", lu, 20.6, Z_3, w=2.6, d=1.1, chair_mat="int_fabric_blue")
        G.box_uv("Int_3F_Furn", "dark_metal", lu - 1.4, lu + 1.4, 16.65, 16.72, Z_3 + 1.0, Z_3 + 2.15)
        G.box_uv("Int_3F_Furn", "int_whiteboard", lu - 1.32, lu + 1.32, 16.71, 16.76, Z_3 + 1.06, Z_3 + 2.09)
    add_int_wall(G, "Int_3F_SE", "int_white", "v", 45.2, V_SE_SW + IN, V_NE_IN + IN, Z_3, 14.40, doors=[-24.0, -14.0, -5.0, 3.0])
    for dv in (-19.0, -9.5, -0.5):
        add_int_wall(G, "Int_3F_SE", "int_white", "u", dv, 45.2, U_1941_SE - IN, Z_3, 14.40)
    for rv in (-24.0, -14.0, -5.0, 3.0):
        add_table_set(G, "Int_3F_Furn", 49.0, rv, Z_3, w=2.4, d=1.1, chair_mat="int_seat_dark")
    add_int_wall(G, "Int_3F_NW", "int_white", "u", 0.0, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_3, 14.40, doors=[-50.0, -40.0, -30.0])
    add_int_wall(G, "Int_3F_NW", "int_white", "u", 4.5, U_NW_OUT + IN, U_NOTCH_NW - IN, Z_3, 14.40, doors=[-50.0, -40.0, -30.0])
    for lu in (-45.0, -35.0):
        add_int_wall(G, "Int_3F_NW", "int_white", "v", lu, V_NW_SW + IN, 0.0, Z_3, 14.40)
        add_int_wall(G, "Int_3F_NW", "int_white", "v", lu, 4.5, V_NW_NE - IN, Z_3, 14.40)
    for lu in (-50.5, -40.0, -30.0):
        for lv in (-14.5, -7.5, 11.5, 18.5):
            add_table_set(G, "Int_3F_Furn", lu, lv, Z_3, w=2.6, d=1.1, chair_mat="int_fabric_blue")
    # 3F Connecting Neck Partitions & Faculty/Grad Offices (seals 3F SW corner windows completely against sky leak!)
    add_int_wall(G, "Int_3F_Neck", "int_white", "u", 0.0, U_NOTCH_NW - IN, U_1941_NW + IN, Z_3, 14.40, doors=[-19.5])
    add_int_wall(G, "Int_3F_Neck", "int_white", "u", 4.5, U_NOTCH_NW - IN, -21.35, Z_3, 14.40)
    add_int_wall(G, "Int_3F_Neck", "int_white", "u", 4.5, -18.65, U_1941_NW + IN, Z_3, 14.40, doors=[-16.6])
    add_int_wall(G, "Int_3F_Neck", "int_white", "u", -10.5, U_NOTCH_NW - IN, U_1941_NW + IN, Z_3, 14.40, doors=[-19.5])
    add_int_wall(G, "Int_3F_Neck", "int_white", "v", -19.5, V_NW_SW + IN, -10.5, Z_3, 14.40, doors=[-16.0])
    for nv_3 in (-16.0, -5.2, 11.2):
        add_table_set(G, "Int_3F_Neck", -19.6 if nv_3 > -10.5 else -22.0, nv_3, Z_3, w=2.4, d=1.1, chair_mat="int_fabric_blue")
    add_table_set(G, "Int_3F_Neck", -17.0, -16.0, Z_3, w=2.2, d=1.1, chair_mat="int_seat_dark")
    # 3F Ceilings + strictly per-room & per-corridor LEDs (ZERO LED wall clipping!)
    add_ceiling_slab(G, "Int_3F_Ceil", U_1941_NW + IN, u_st0, V_NE_IN + IN, V_NE - IN, 14.30)
    add_ceiling_slab(G, "Int_3F_Ceil", u_st1, U_1941_SE - IN, V_NE_IN + IN, V_NE - IN, 14.30)
    add_ceiling_slab(G, "Int_3F_Ceil", u_st0, u_st1, V_NE_IN + IN, 16.5, 14.30)
    add_ceiling_slab(G, "Int_3F_Ceil", U_SE_IN + IN, U_1941_SE - IN, V_SE_SW + IN, V_NE_IN + IN, 14.30)
    add_ceiling_slab(G, "Int_3F_Ceil", U_NW_OUT + IN, U_NOTCH_NW - IN, V_NW_SW + IN, V_NW_NE - IN, 14.30)
    add_ceiling_slab(G, "Int_3F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, V_NW_SW + IN, V_NOTCH_NE - IN, 14.30)
    for ra, rb in [(U_1941_NW + IN, -5.6), (-5.4, 2.4), (2.6, u_st0 - 0.1), (u_st1 + 0.1, 33.9), (34.1, 42.9), (43.1, U_1941_SE - IN)]:
        add_room_leds(G, "Int_3F_Ceil", ra, rb, 16.6, V_NE - IN, 14.30)
    add_room_leds(G, "Int_3F_Ceil", U_1941_NW + IN, U_1941_SE - IN, V_NE_IN + IN, 16.4, 14.30)
    for va, vb in [(V_SE_SW + IN, -19.1), (-18.9, -9.6), (-9.4, -0.6), (-0.4, V_NE_IN + IN)]:
        add_room_leds(G, "Int_3F_Ceil", 45.3, U_1941_SE - IN, va, vb, 14.30)
    add_room_leds(G, "Int_3F_Ceil", 40.2, 45.0, -23.9, V_NE_IN + IN, 14.30)
    for ua, ub in [(U_NW_OUT + IN, -45.2), (-44.8, -35.2), (-34.8, U_NOTCH_NW - IN)]:
        add_room_leds(G, "Int_3F_Ceil", ua, ub, V_NW_SW + IN, -0.2, 14.30)
    add_room_leds(G, "Int_3F_Ceil", -53.0, -45.2, 4.7, V_NW_NE - IN, 14.30)
    add_room_leds(G, "Int_3F_Ceil", -44.8, -35.2, 4.7, V_NW_NE - IN, 14.30)
    add_room_leds(G, "Int_3F_Ceil", -34.8, U_NOTCH_NW - IN, 4.7, V_NW_NE - IN, 14.30)
    add_room_leds(G, "Int_3F_Ceil", U_NW_OUT + IN, U_NOTCH_NW - IN, 0.2, 4.3, 14.30)
    add_room_leds(G, "Int_3F_Ceil", U_NOTCH_NW - IN, -19.7, V_NW_SW + IN, -10.6, 14.30)
    add_room_leds(G, "Int_3F_Ceil", -19.3, U_1941_NW + IN, V_NW_SW + IN, -10.6, 14.30)
    for va, vb in [(-10.4, -0.2), (0.2, 4.3), (7.4, V_NOTCH_NE - IN)]:
        add_room_leds(G, "Int_3F_Ceil", U_NOTCH_NW - IN, U_1941_NW + IN, va, vb, 14.30)

    # =======================================================================
    # H. ENCLOSED SECONDARY STAIRWELLS & ELEVATOR CORES (All 4 Floors, ZERO slab/ceiling clipping!)
    # =======================================================================
    for eu, ev, d_sgn in [(-20.0, 5.9, -1), (42.0, 11.0, +1)]:
        G.box_uv("Int_Elev", "int_white", eu - 1.35, eu + 1.35, ev - 1.35, ev + 1.35, Z_G, 14.35)
        dv_face = ev + d_sgn * 1.36
        for fl_z in (Z_G, Z_1, Z_2, Z_3):
            G.box_uv("Int_Elev", "silver", eu - 0.56, eu + 0.56, dv_face - 0.03, dv_face + 0.03, fl_z, fl_z + 2.15)
            G.box_uv("Int_Elev", "dark_metal", eu - 0.02, eu + 0.02, dv_face - 0.05, dv_face + 0.05, fl_z, fl_z + 2.15)

    # Stairwell 1 (NW corner, north of PRIME Lab v=14.0): u in [-56.6, -53.2], v in [14.2, 19.8]
    # Stairwell 2 (SE corner, south of SE corridor): u in [40.0, 43.2], v in [-29.4, -24.0]
    for st_nm, ua_s, ub_s, va_s, vb_s, door_axis, door_wall, door_pos in [
        ("Int_SecStair_NW", -56.60, -53.20, 14.20, 19.80, "v", -53.20, 15.60),
        ("Int_SecStair_SE", 40.00, 43.20, -29.40, -24.00, "u", -24.00, 41.60),
    ]:
        su_mid = 0.5 * (ua_s + ub_s)
        for za, zb in [(Z_G, Z_1), (Z_1, Z_2), (Z_2, Z_3)]:
            zm = 0.5 * (za + zb)
            add_stair_flight(G, st_nm, ua_s + 0.15, su_mid - 0.08, va_s + 1.2, vb_s - 1.2, za, zm, along="v", direction=1, n_steps=8)
            add_stair_flight(G, st_nm, su_mid + 0.08, ub_s - 0.15, va_s + 1.2, vb_s - 1.2, zm, zb, along="v", direction=-1, n_steps=8)
            G.box_uv(st_nm, "int_terrazzo", ua_s + 0.10, ub_s - 0.10, vb_s - 1.2, vb_s - 0.08, zm - 0.16, zm)
            if za > Z_G:
                G.box_uv(st_nm, "int_terrazzo", ua_s + 0.10, ub_s - 0.10, va_s + 0.08, va_s + 1.2, za - 0.16, za)
        G.box_uv(st_nm, "int_terrazzo", ua_s + 0.10, ub_s - 0.10, va_s + 0.08, va_s + 1.2, Z_3 - 0.16, Z_3)
        # Full 4-story drywall enclosure shaft with framed oak vision-lite door on every floor!
        for fl_z, fl_top in [(Z_G, Z_1), (Z_1, Z_2), (Z_2, Z_3), (Z_3, 14.35)]:
            if door_axis == "v":
                add_int_wall(G, st_nm + "_Shaft", "int_white", "v", door_wall, va_s, vb_s, fl_z, fl_top, doors=[door_pos])
                add_int_wall(G, st_nm + "_Shaft", "int_white", "u", va_s, ua_s, ub_s, fl_z, fl_top)
                add_int_wall(G, st_nm + "_Shaft", "int_white", "u", vb_s, ua_s, ub_s, fl_z, fl_top)
            else:
                add_int_wall(G, st_nm + "_Shaft", "int_white", "u", door_wall, ua_s, ub_s, fl_z, fl_top, doors=[door_pos])
                add_int_wall(G, st_nm + "_Shaft", "int_white", "v", ub_s, va_s, vb_s, fl_z, fl_top)


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main():
    print(f"Opening baseline: {BASELINE_BLEND}")
    bpy.ops.wm.open_mainfile(filepath=BASELINE_BLEND)

    # Ensure clean scene with ONLY Asset_physics_building (remove stray Presentation_only preview objects!)
    for c in list(bpy.data.collections):
        if c.name != "Asset_physics_building":
            for o in list(c.all_objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)

    col = bpy.data.collections.get("Asset_physics_building")
    if col is None:
        col = bpy.data.collections.new("Asset_physics_building")
        bpy.context.scene.collection.children.link(col)
    for o in list(col.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.context.scene.collection.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images, bpy.data.cameras, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    # Create clean identity AssetRoot_physics_building
    root = bpy.data.objects.new("AssetRoot_physics_building", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()
    G = MeshGroup(col, root, mats, prefix="PHYS")

    print("Building second-pass Physics Building exterior...")
    build_exterior(G, col, root, mats)

    print("Building complete walkable 4-story Physics Building interior...")
    build_interior(G)

    objs = G.flush()
    col["second_pass_revision"] = "r04"
    col["second_pass_notes"] = (
        "Revision r04: resolves ALL 7 independent verifier-1 review_r03 findings (EXT-1..3 & INT-1..4) — "
        "(EXT-1) SW concrete entrance canopy cleanly lowered to 2.75..3.10m and 1F pavilion windows raised to "
        "3.85..6.25m leaving 64 cm clear brick spandrel; (EXT-2) upgraded PHYS_Ext_Brick scale=2.05/mortar=0.040/"
        "bump=0.45 for crisp running-bond brick across every facade & distance; (EXT-3) sealed far SE end of 2F "
        "MSEE skybridge with dark-bronze glazed double-door arrival bulkhead & partitioned 1F-3F NW Connecting "
        "Neck eliminating 3F SW corner sky leak; (INT-1) replaced all wing-wide LED grids with strictly per-room "
        "& per-corridor LED placement (>=0.85m clear of every partition wall across all 4 levels); (INT-2) lowered "
        "PHYS 112/114 oak acoustic panels 85 cm clear below clerestory windows and added framed double EXIT doors "
        "with vision lites, crash bars & green EXIT signs at stage & rear concourse; (INT-3) connected Grand Lobby "
        "handrails directly into bronze-capped limestone newels and added full-height structural columns + sloped "
        "glass guardrails on all upper stairwell flights; (INT-4) capped grazing-angle glass Fresnel reflectance <=0.25 "
        "(zero pitch-black windows), populated PRIME Lab right aisle (HV telemetry racks, maintenance bench, pegboard, "
        "SF6 gas cylinders), and built Ground NW NE Physics Instrument & Machine Shop."
    )

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND, compress=True)
    print(f"Saved {OUTPUT_BLEND} ({len(objs)} new mesh objects)")

    # Fresh reopen & verify
    bpy.ops.wm.open_mainfile(filepath=OUTPUT_BLEND)
    col2 = bpy.data.collections.get("Asset_physics_building")
    assert col2 is not None, "Reopen failed: Asset_physics_building missing"
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_cnt = 0
    for o in col2.all_objects:
        if o.type == "MESH":
            mesh_cnt += 1
            oe = o.evaluated_get(dg)
            for c_pt in oe.bound_box:
                w = oe.matrix_world @ Vector(c_pt)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))

    ext_imgs = [img.filepath for img in bpy.data.images if img.packed_file is None and img.filepath]
    sha = hashlib.sha256(open(OUTPUT_BLEND, "rb").read()).hexdigest()
    summary = {
        "asset_path": "modular/buildings/physics_building_phys_3bf42f3.blend",
        "asset_sha256": sha,
        "scene": bpy.context.scene.name,
        "collection": col2.name,
        "total_objects": len(col2.all_objects),
        "mesh_objects": mesh_cnt,
        "stray_objects_outside_collection": len(bpy.data.objects) - len(col2.all_objects),
        "bounds_min": [round(x, 3) for x in mn],
        "bounds_max": [round(x, 3) for x in mx],
        "size_m": [round(mx[i] - mn[i], 3) for i in range(3)],
        "unpacked_external_images": ext_imgs,
        "blender": bpy.app.version_string,
    }
    print("VERIFICATION:", json.dumps(summary, indent=2))
    os.makedirs("audit/physics_building/second_pass/revision_r04", exist_ok=True)
    with open("audit/physics_building/second_pass/revision_r04/build_verification.json", "w") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
