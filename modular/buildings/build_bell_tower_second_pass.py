"""Second-pass Purdue Bell Tower builder (Exterior + Complete Walkable Interior).

Run from the repository root with:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_bell_tower_second_pass.py < /dev/null

Writes:
  modular/buildings/bell_tower.blend  (collection Asset_bell_tower, scene Building_bell_tower)

Preserves:
  - Stable ID: bell_tower (GIS BELL / FID 290)
  - Local coordinate frame centered at (0, 0, Z) in meters, X=east, Y=north, Z=up
  - Verified GIS orientation: 39.36098161999598 deg east-CCW
  - Verified GIS footprint width: 5.486313 m
  - Published overall height: 48.768 m (160 ft)
  - Zero external asset/texture dependencies (100% procedural PBR & geometry)
"""

import math
import json
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

# ---------------------------------------------------------------------------
# Constants (grounded in official GIS FID 290, 2018 LiDAR, and B01-B19 photos)
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = ROOT / "modular" / "buildings" / "bell_tower.blend"

PLACEMENT_ORIGIN_XY = (-31.121594429016113, -12.983627319335938)
ANGLE_DEG = 39.36098161999598
ANGLE_RAD = math.radians(ANGLE_DEG)
ROT_Z = Matrix.Rotation(ANGLE_RAD, 4, "Z")

W = 5.486313026267771  # Outer brick shaft square width (m)
HW = W / 2.0           # 2.7431565 m
H_TOTAL = 48.768       # Published 160 ft (m)

# Vertical landmarks (meters above local ground Z = 0.0)
Z_PAVER_TOP = 0.02
Z_PLINTH_TOP = 1.70
Z_COLLAR_TOP = 1.92
Z_RUST_TOP = 4.50
Z_IMPOST_TOP = 4.92
Z_ARCH_SPRING = 4.92
Z_ARCH_CROWN = 5.945
Z_SPANDREL_TOP = 7.05
Z_BASE_CORNICE_TOP = 7.38

# 4 equal brick tiers separated by 3 intermediate limestone string courses
TIER_H = 5.68
BELT_H = 0.22
Z_TIERS = [
    (7.38, 13.06),   # Tier 1
    (13.28, 18.96),  # Tier 2
    (19.18, 24.86),  # Tier 3
    (25.08, 30.76),  # Tier 4
]
Z_BELTS = [
    (13.06, 13.28),
    (18.96, 19.18),
    (24.86, 25.08),
]

Z_CLK_CORNICE_BOT = 30.76
Z_CLK_CORNICE_TOP = 31.18
Z_CLK_FLOOR = 31.40
Z_CLK_DIAL_Z = 33.78
Z_CLK_WALL_TOP = 35.58
Z_BELFRY_DECK = 35.95

Z_BELFRY_TIE_BOT = 38.70
Z_BELFRY_TIE_TOP = 39.04
Z_BELFRY_ARCH_SPRING = 39.85
Z_BELFRY_ENTAB_TOP = 41.50
Z_ROOF_CORNICE_TOP = 42.15
Z_ROOF_APEX = 47.22
Z_FINIAL_SKIRT_TOP = 47.52


# ---------------------------------------------------------------------------
# Scene Initialization
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Building_bell_tower"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset = bpy.data.collections.new("Asset_bell_tower")
scene.collection.children.link(asset)
asset.instance_offset = (0.0, 0.0, 0.0)

# Root empty matching baseline structure
asset_root = bpy.data.objects.new("AssetRoot_bell_tower", None)
asset_root.empty_display_type = "PLAIN_AXES"
asset_root.empty_display_size = 1.0
asset_root.location = (0.0, 0.0, 0.0)
asset.objects.link(asset_root)


# ---------------------------------------------------------------------------
# Procedural PBR Materials (100% Portable, Zero External Dependencies)
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return m, nt, bsdf


def _mix_rgba(nt, fac, col_a, col_b):
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.blend_type = "MIX"
    if isinstance(fac, (int, float)):
        node.inputs["Factor"].default_value = fac
    else:
        nt.links.new(fac, node.inputs["Factor"])
    if isinstance(col_a, tuple):
        node.inputs["A"].default_value = col_a
    else:
        nt.links.new(col_a, node.inputs["A"])
    if isinstance(col_b, tuple):
        node.inputs["B"].default_value = col_b
    else:
        nt.links.new(col_b, node.inputs["B"])
    return node.outputs["Result"]


def make_materials():
    mats = {}

    # 1. Variegated Purdue Red/Brown/Charcoal Wire-Cut Brick (B14, B09, B15)
    m, nt, bs = _new_mat("Bell_Purdue_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Object coords mapped cleanly onto brick planes via triplanar normal blend
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], nsep.inputs[0])
    nx_abs = nt.nodes.new("ShaderNodeMath")
    nx_abs.operation = "ABSOLUTE"
    nt.links.new(nsep.outputs["X"], nx_abs.inputs[0])
    # Smooth step to avoid diagonal artifacting after rotation
    osep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], osep.inputs[0])
    uv_xz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(osep.outputs["X"], uv_xz.inputs["X"])
    nt.links.new(osep.outputs["Z"], uv_xz.inputs["Y"])
    uv_yz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(osep.outputs["Y"], uv_yz.inputs["X"])
    nt.links.new(osep.outputs["Z"], uv_yz.inputs["Y"])

    # Use local object normal via Vector Transform Object->World inverse? Better:
    # Since brick objects keep their local axes aligned before final ROT_Z,
    # tc.outputs["Object"] is ALREADY tower-aligned! Use dot with X/Y via abs(Object Normal).
    # Actually in Cycles, Object coords stay in object space! So we just map X+Y -> U cleanly:
    uv_sum = nt.nodes.new("ShaderNodeMath")
    uv_sum.operation = "ADD"
    nt.links.new(osep.outputs["X"], uv_sum.inputs[0])
    nt.links.new(osep.outputs["Y"], uv_sum.inputs[1])
    uv_brick = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(uv_sum.outputs[0], uv_brick.inputs["X"])
    nt.links.new(osep.outputs["Z"], uv_brick.inputs["Y"])

    # Primary variegated red-terracotta brick layer (high-contrast Purdue wire-cut brick per B14 official_shaft_crop.png)
    bt1 = nt.nodes.new("ShaderNodeTexBrick")
    bt1.offset = 0.5
    bt1.inputs["Scale"].default_value = 1.0
    bt1.inputs["Brick Width"].default_value = 0.215
    bt1.inputs["Row Height"].default_value = 0.068
    bt1.inputs["Mortar Size"].default_value = 0.008
    bt1.inputs["Mortar Smooth"].default_value = 0.12
    bt1.inputs["Bias"].default_value = -0.05
    bt1.inputs["Color1"].default_value = (0.41, 0.105, 0.055, 1.0)
    bt1.inputs["Color2"].default_value = (0.15, 0.042, 0.028, 1.0)
    bt1.inputs["Mortar"].default_value = (0.41, 0.385, 0.355, 1.0)
    nt.links.new(uv_brick.outputs[0], bt1.inputs["Vector"])

    # Secondary clinker brick layer (~22% scattered dark charcoal-manganese clinker bricks per B14)
    bt2 = nt.nodes.new("ShaderNodeTexBrick")
    bt2.offset = 0.5
    bt2.inputs["Scale"].default_value = 1.0
    bt2.inputs["Brick Width"].default_value = 0.215
    bt2.inputs["Row Height"].default_value = 0.068
    bt2.inputs["Mortar Size"].default_value = 0.008
    bt2.inputs["Mortar Smooth"].default_value = 0.12
    bt2.inputs["Bias"].default_value = 0.18
    bt2.inputs["Color1"].default_value = (0.028, 0.024, 0.024, 1.0)
    bt2.inputs["Color2"].default_value = (0.38, 0.095, 0.052, 1.0)
    bt2.inputs["Mortar"].default_value = (0.41, 0.385, 0.355, 1.0)
    nt.links.new(uv_brick.outputs[0], bt2.inputs["Vector"])

    # High-frequency clinker brick variation mask so individual dark clinker bricks read clearly at medium distance
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 9.5
    n_var.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    ramp_clink = nt.nodes.new("ShaderNodeValToRGB")
    ramp_clink.color_ramp.elements[0].position = 0.48
    ramp_clink.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_clink.color_ramp.elements[1].position = 0.62
    ramp_clink.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    nt.links.new(n_var.outputs["Fac"], ramp_clink.inputs["Fac"])

    col_brick = _mix_rgba(nt, ramp_clink.outputs["Color"], bt1.outputs["Color"], bt2.outputs["Color"])
    nt.links.new(col_brick, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.78

    # Crisp mortar + wire-cut surface bump
    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 55.0
    n_fine.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])
    bump1 = nt.nodes.new("ShaderNodeBump")
    bump1.inputs["Strength"].default_value = 0.55
    bump1.inputs["Distance"].default_value = 0.012
    nt.links.new(bt1.outputs["Fac"], bump1.inputs["Height"])
    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.16
    bump2.inputs["Distance"].default_value = 0.004
    nt.links.new(n_fine.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.34, 0.11, 0.07, 1.0)
    mats["brick"] = m

    # 2. Pale Warm Indiana Limestone (B02, B03, B09, B14, B15)
    m, nt, bs = _new_mat("Bell_Indiana_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.5
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 38.0
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    col_st = _mix_rgba(nt, n1.outputs["Fac"], (0.64, 0.60, 0.52, 1.0), (0.76, 0.72, 0.63, 1.0))
    nt.links.new(col_st, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.68
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(n2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.72, 0.68, 0.59, 1.0)
    mats["limestone"] = m

    # 3. Weathered Gray-Green Impost Frieze Stone (visible in B14 official_base_crop.png)
    m, nt, bs = _new_mat("Bell_Limestone_Weathered_Band")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 6.0
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_w = _mix_rgba(nt, n1.outputs["Fac"], (0.34, 0.37, 0.34, 1.0), (0.48, 0.49, 0.45, 1.0))
    nt.links.new(col_w, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.74
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.40, 0.42, 0.39, 1.0)
    mats["limestone_frieze"] = m

    # 4. Dark Speckled Gray Battered Granite Plinth (B03 purdue_base_arch.webp)
    m, nt, bs = _new_mat("Bell_Dark_Granite_Plinth")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 65.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 5.0
    n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_g1 = _mix_rgba(nt, vor.outputs["Distance"], (0.14, 0.145, 0.145, 1.0), (0.30, 0.30, 0.29, 1.0))
    col_g2 = _mix_rgba(nt, n1.outputs["Fac"], col_g1, (0.24, 0.245, 0.235, 1.0))
    nt.links.new(col_g2, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.76
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.22, 0.22, 0.21, 1.0)
    mats["granite"] = m

    # 5. Interlocking Gray Stone Pavers under Pavilion (B03, B04)
    m, nt, bs = _new_mat("Bell_Pavilion_Pavers")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.20
    bt.inputs["Row Height"].default_value = 0.16
    bt.inputs["Mortar Size"].default_value = 0.009
    bt.inputs["Color1"].default_value = (0.26, 0.25, 0.24, 1.0)
    bt.inputs["Color2"].default_value = (0.18, 0.175, 0.17, 1.0)
    bt.inputs["Mortar"].default_value = (0.10, 0.095, 0.09, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.82
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.38
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.22, 0.21, 0.20, 1.0)
    mats["pavers"] = m

    # 6. Dark Architectural Reddish-Brown Standing-Seam Metal Roof (B02, B08, B09, B15)
    m, nt, bs = _new_mat("Bell_Bronze_Metal_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 12.0
    n1.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_rf = _mix_rgba(nt, n1.outputs["Fac"], (0.095, 0.042, 0.036, 1.0), (0.155, 0.072, 0.058, 1.0))
    nt.links.new(col_rf, bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value = 0.62
    bs.inputs["Roughness"].default_value = 0.34
    m.diffuse_color = (0.13, 0.06, 0.05, 1.0)
    mats["roof_metal"] = m

    # 7. Pale Cream/Silver Standing-Seam Battens & Finial Metal (B02, B09, B15)
    m, nt, bs = _new_mat("Bell_Roof_Seam_Trim")
    bs.inputs["Base Color"].default_value = (0.78, 0.76, 0.72, 1.0)
    bs.inputs["Metallic"].default_value = 0.45
    bs.inputs["Roughness"].default_value = 0.32
    m.diffuse_color = (0.78, 0.76, 0.72, 1.0)
    mats["roof_trim"] = m

    # 8. Warm Reddish-Brown Interior Roof Underside Decking (visible through belfry arch in B09)
    m, nt, bs = _new_mat("Bell_Roof_Interior_Deck")
    bs.inputs["Base Color"].default_value = (0.34, 0.14, 0.065, 1.0)
    bs.inputs["Metallic"].default_value = 0.25
    bs.inputs["Roughness"].default_value = 0.55
    m.diffuse_color = (0.34, 0.14, 0.065, 1.0)
    mats["roof_interior"] = m

    # 9. Clock Black Metallic Bezel, Numerals, Dots, Hands & Louvers (B16)
    m, nt, bs = _new_mat("Bell_Clock_Black_Bronze")
    bs.inputs["Base Color"].default_value = (0.015, 0.015, 0.017, 1.0)
    bs.inputs["Metallic"].default_value = 0.55
    bs.inputs["Roughness"].default_value = 0.32
    m.diffuse_color = (0.02, 0.02, 0.02, 1.0)
    mats["clock_black"] = m

    # 10. Translucent Backlit Warm-Ivory Clock Dial Acrylic (B06, B16)
    m, nt, bs = _new_mat("Bell_Clock_Backlit_Ivory")
    bs.inputs["Base Color"].default_value = (0.91, 0.87, 0.77, 1.0)
    bs.inputs["Roughness"].default_value = 0.22
    if "Transmission Weight" in bs.inputs:
        bs.inputs["Transmission Weight"].default_value = 0.18
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.96, 0.90, 0.76, 1.0)
        bs.inputs["Emission Strength"].default_value = 0.18
    m.diffuse_color = (0.90, 0.86, 0.76, 1.0)
    mats["clock_ivory"] = m

    # 11. Historic 1895 Cast Bronze Bell with Verdigris Patina & Burnished Highlights (B12)
    m, nt, bs = _new_mat("Bell_Historic_Bronze_Patina")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 9.0
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 28.0
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    # Dark oxidized bronze + greenish patina + warm burnished gold-bronze highlights (B12)
    c_patina = _mix_rgba(nt, n1.outputs["Fac"], (0.075, 0.085, 0.078, 1.0), (0.17, 0.19, 0.145, 1.0))
    ramp_hi = nt.nodes.new("ShaderNodeValToRGB")
    ramp_hi.color_ramp.elements[0].position = 0.56
    ramp_hi.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_hi.color_ramp.elements[1].position = 0.74
    ramp_hi.color_ramp.elements[1].color = (0.90, 0.90, 0.90, 1.0)
    nt.links.new(n1.outputs["Fac"], ramp_hi.inputs["Fac"])
    c_final = _mix_rgba(nt, ramp_hi.outputs["Color"], c_patina, (0.56, 0.39, 0.17, 1.0))
    nt.links.new(c_final, bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value = 0.86
    bs.inputs["Roughness"].default_value = 0.38
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(n2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.18, 0.16, 0.12, 1.0)
    mats["bell_bronze"] = m

    # 12. Warm Gold/Brass-Painted Structural Steel Belfry Bell Frame (B12)
    m, nt, bs = _new_mat("Bell_Belfry_Gold_Frame")
    bs.inputs["Base Color"].default_value = (0.48, 0.36, 0.14, 1.0)
    bs.inputs["Metallic"].default_value = 0.72
    bs.inputs["Roughness"].default_value = 0.36
    m.diffuse_color = (0.48, 0.36, 0.14, 1.0)
    mats["belfry_gold_beam"] = m

    # 13. Aged Cast Bronze Plaque & Raised Brass Lettering (B04)
    m, nt, bs = _new_mat("Bell_Plaque_Bronze")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 18.0
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_pb = _mix_rgba(nt, n1.outputs["Fac"], (0.14, 0.10, 0.055, 1.0), (0.28, 0.21, 0.11, 1.0))
    nt.links.new(col_pb, bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value = 0.82
    bs.inputs["Roughness"].default_value = 0.44
    m.diffuse_color = (0.20, 0.15, 0.08, 1.0)
    mats["plaque_bronze"] = m

    m, nt, bs = _new_mat("Bell_Plaque_Burnished_Brass")
    bs.inputs["Base Color"].default_value = (0.64, 0.49, 0.22, 1.0)
    bs.inputs["Metallic"].default_value = 0.90
    bs.inputs["Roughness"].default_value = 0.28
    m.diffuse_color = (0.64, 0.49, 0.22, 1.0)
    mats["plaque_brass"] = m

    # 14. Interior CMU / Painted Concrete Shaft Wall
    m, nt, bs = _new_mat("Bell_Interior_CMU_Wall")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.40
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.56, 0.54, 0.50, 1.0)
    bt.inputs["Color2"].default_value = (0.50, 0.48, 0.44, 1.0)
    bt.inputs["Mortar"].default_value = (0.38, 0.37, 0.34, 1.0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    s_add = nt.nodes.new("ShaderNodeMath")
    s_add.operation = "ADD"
    nt.links.new(sep.outputs["X"], s_add.inputs[0])
    nt.links.new(sep.outputs["Y"], s_add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(s_add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.53, 0.51, 0.47, 1.0)
    mats["interior_cmu"] = m

    # 15. Interior Concrete Deck / Floor
    m, nt, bs = _new_mat("Bell_Interior_Concrete")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 6.0
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_c = _mix_rgba(nt, n1.outputs["Fac"], (0.34, 0.34, 0.33, 1.0), (0.44, 0.43, 0.41, 1.0))
    nt.links.new(col_c, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.80
    m.diffuse_color = (0.39, 0.39, 0.37, 1.0)
    mats["concrete"] = m

    # 16. Structural Steel (Primed Industrial Gray-Blue / Charcoal)
    m, nt, bs = _new_mat("Bell_Structural_Steel")
    bs.inputs["Base Color"].default_value = (0.14, 0.16, 0.18, 1.0)
    bs.inputs["Metallic"].default_value = 0.82
    bs.inputs["Roughness"].default_value = 0.42
    m.diffuse_color = (0.14, 0.16, 0.18, 1.0)
    mats["steel_struct"] = m

    # 17. Galvanized Steel (Grating, Conduit, Hatches, Ducts)
    m, nt, bs = _new_mat("Bell_Galvanized_Steel")
    bs.inputs["Base Color"].default_value = (0.48, 0.50, 0.52, 1.0)
    bs.inputs["Metallic"].default_value = 0.86
    bs.inputs["Roughness"].default_value = 0.36
    m.diffuse_color = (0.48, 0.50, 0.52, 1.0)
    mats["steel_galv"] = m

    # 18. Safety Yellow Painted Steel (Stair Handrails & Ladder Cage)
    m, nt, bs = _new_mat("Bell_Safety_Yellow_Steel")
    bs.inputs["Base Color"].default_value = (0.76, 0.54, 0.05, 1.0)
    bs.inputs["Metallic"].default_value = 0.25
    bs.inputs["Roughness"].default_value = 0.38
    m.diffuse_color = (0.76, 0.54, 0.05, 1.0)
    mats["safety_yellow"] = m

    # 19. Dark Equipment Cabinet / Bell Yoke Steel
    m, nt, bs = _new_mat("Bell_Dark_Equipment_Steel")
    bs.inputs["Base Color"].default_value = (0.055, 0.06, 0.068, 1.0)
    bs.inputs["Metallic"].default_value = 0.65
    bs.inputs["Roughness"].default_value = 0.38
    m.diffuse_color = (0.06, 0.06, 0.07, 1.0)
    mats["dark_steel"] = m

    # 20. Warm Interior Architectural Light Lens (Pavilion downlights & Clock backlighting)
    m, nt, bs = _new_mat("Bell_Warm_Light_Emissive")
    bs.inputs["Base Color"].default_value = (1.0, 0.94, 0.80, 1.0)
    bs.inputs["Roughness"].default_value = 0.15
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.92, 0.75, 1.0)
        bs.inputs["Emission Strength"].default_value = 26.0
    m.diffuse_color = (1.0, 0.93, 0.78, 1.0)
    mats["light_warm"] = m

    # 20b. High-Output Industrial Vapor-Tight Linear LED Utility Luminaire (native interior shaft & deck lighting)
    m, nt, bs = _new_mat("Bell_Industrial_LED_Luminaire")
    bs.inputs["Base Color"].default_value = (1.0, 0.97, 0.90, 1.0)
    bs.inputs["Roughness"].default_value = 0.12
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.95, 0.84, 1.0)
        bs.inputs["Emission Strength"].default_value = 52.0
    m.diffuse_color = (1.0, 0.96, 0.88, 1.0)
    mats["led_utility"] = m

    # 20c. Matte Dark Iron Spire Apex Seal (zero sky/specular glare inside spire peak)
    m, nt, bs = _new_mat("Bell_Spire_Apex_Matte_Iron")
    bs.inputs["Base Color"].default_value = (0.04, 0.042, 0.045, 1.0)
    bs.inputs["Metallic"].default_value = 0.15
    bs.inputs["Roughness"].default_value = 0.88
    m.diffuse_color = (0.04, 0.04, 0.045, 1.0)
    mats["apex_iron"] = m

    # 21. Control Console Status Green/Amber LED Emissive
    m, nt, bs = _new_mat("Bell_Console_LED_Green")
    bs.inputs["Base Color"].default_value = (0.15, 0.95, 0.35, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.15, 0.95, 0.35, 1.0)
        bs.inputs["Emission Strength"].default_value = 5.0
    mats["led_green"] = m

    m, nt, bs = _new_mat("Bell_Console_Display_Amber")
    bs.inputs["Base Color"].default_value = (0.98, 0.68, 0.15, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.98, 0.68, 0.15, 1.0)
        bs.inputs["Emission Strength"].default_value = 3.5
    mats["led_amber"] = m

    # 22. Wood Workbench Top
    m, nt, bs = _new_mat("Bell_Workbench_Wood")
    bs.inputs["Base Color"].default_value = (0.36, 0.22, 0.10, 1.0)
    bs.inputs["Roughness"].default_value = 0.62
    mats["wood"] = m

    return mats


# ---------------------------------------------------------------------------
# Geometry Helpers (clean bmesh, guaranteed outward normals, zero modifiers needed)
# ---------------------------------------------------------------------------
def finish_mesh(name, bm, mat, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    asset.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def add_box(name, center, size, mat, rot_z=0.0, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0.0 and min(sx, sy, sz) > bevel * 3.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=2,
            affect="EDGES",
            clamp_overlap=True,
        )
    if rot_z:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return finish_mesh(name, bm, mat)


def add_cyl(name, center, r_bot, r_top, depth, mat, segs=48, rot_euler=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r_bot,
        radius2=r_top,
        depth=depth,
    )
    if rot_euler is not None:
        rm = Euler(rot_euler, "XYZ").to_matrix()
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=rm, verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return finish_mesh(name, bm, mat, smooth=smooth)


def add_rod(name, p1, p2, radius, mat, segs=20, smooth=True):
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    if d.length < 1e-6:
        return None
    mid = (v1 + v2) * 0.5
    q = d.to_track_quat("Z", "Y")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=d.length,
    )
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=mid, verts=bm.verts)
    return finish_mesh(name, bm, mat, smooth=smooth)


def add_poly_extrude(name, pts_2d, z0, z1, mat, smooth=False):
    """Extrude a 2D polygon (x, y) from z0 to z1."""
    bm = bmesh.new()
    n = len(pts_2d)
    vb = [bm.verts.new((x, y, z0)) for x, y in pts_2d]
    vt = [bm.verts.new((x, y, z1)) for x, y in pts_2d]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    return finish_mesh(name, bm, mat, smooth=smooth)


def add_hollow_rect_ring(name, outer_hw, inner_hw, z0, z1, mat, outer_hw_top=None):
    """Hollow square ring (open interior) from z0 to z1, optionally sloped on outer edge."""
    if outer_hw_top is None:
        outer_hw_top = outer_hw
    bm = bmesh.new()
    ob = [(-outer_hw, -outer_hw), (outer_hw, -outer_hw), (outer_hw, outer_hw), (-outer_hw, outer_hw)]
    ot = [(-outer_hw_top, -outer_hw_top), (outer_hw_top, -outer_hw_top), (outer_hw_top, outer_hw_top), (-outer_hw_top, outer_hw_top)]
    ib = [(-inner_hw, -inner_hw), (inner_hw, -inner_hw), (inner_hw, inner_hw), (-inner_hw, inner_hw)]
    v_ob = [bm.verts.new((x, y, z0)) for x, y in ob]
    v_ot = [bm.verts.new((x, y, z1)) for x, y in ot]
    v_ib = [bm.verts.new((x, y, z0)) for x, y in ib]
    v_it = [bm.verts.new((x, y, z1)) for x, y in ib]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((v_ob[i], v_ob[j], v_ot[j], v_ot[i]))  # outer
        bm.faces.new((v_it[i], v_it[j], v_ib[j], v_ib[i]))  # inner
        bm.faces.new((v_ot[i], v_ot[j], v_it[j], v_it[i]))  # top
        bm.faces.new((v_ib[i], v_ib[j], v_ob[j], v_ob[i]))  # bottom
    return finish_mesh(name, bm, mat)


def face_pt(side, u, d, z):
    """Side 0=+Y, 1=-X, 2=-Y, 3=+X; u along face, d outward radial, z up."""
    t = side * math.pi / 2.0
    ct, st = math.cos(t), math.sin(t)
    return (ct * u - st * d, st * u + ct * d, z)


def face_box(name, side, u, d, z, w, depth, h, mat, bevel=0.0):
    return add_box(name, face_pt(side, u, d, z), (w, depth, h), mat, rot_z=side * math.pi / 2.0, bevel=bevel)


def add_face_arch(name, side, d_center, total_w, arch_span, z_spring, z_top, depth, mat, segs=32):
    """Build a solid spandrel with an open semicircular arch centered at u=0 on a face."""
    bm = bmesh.new()
    hw = total_w / 2.0
    rad = arch_span / 2.0
    # Profile in (u, z) plane: CCW perimeter
    pts = [(-hw, z_top), (hw, z_top), (hw, z_spring), (rad, z_spring)]
    for k in range(1, segs):
        ang = math.pi * k / segs
        pts.append((rad * math.cos(ang), z_spring + rad * math.sin(ang)))
    pts.append((-rad, z_spring))
    pts.append((-hw, z_spring))
    n = len(pts)
    vf = [bm.verts.new(face_pt(side, u, d_center + depth / 2.0, z)) for u, z in pts]
    vb = [bm.verts.new(face_pt(side, u, d_center - depth / 2.0, z)) for u, z in pts]
    bm.faces.new(vf)
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[i], vb[i], vb[j], vf[j]))
    return finish_mesh(name, bm, mat)


def add_i_beam(name, p1, p2, height, flange_w, thickness, mat):
    """Create a realistic wide-flange structural steel I-beam between p1 and p2."""
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    L = d.length
    if L < 1e-5:
        return None
    # Local cross-section in XY extruded along Z from -L/2 to +L/2
    hw = flange_w / 2.0
    hh = height / 2.0
    tw = thickness / 2.0
    tf = thickness
    pts = [
        (-hw, -hh), (hw, -hh), (hw, -hh + tf), (tw, -hh + tf),
        (tw, hh - tf), (hw, hh - tf), (hw, hh), (-hw, hh),
        (-hw, hh - tf), (-tw, hh - tf), (-tw, -hh + tf), (-hw, -hh + tf),
    ]
    bm = bmesh.new()
    n = len(pts)
    vb = [bm.verts.new((x, y, -L / 2.0)) for x, y in pts]
    vt = [bm.verts.new((x, y, L / 2.0)) for x, y in pts]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    q = d.to_track_quat("Z", "Y")
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(v1 + v2) * 0.5, verts=bm.verts)
    return finish_mesh(name, bm, mat)


def add_font(name, text, loc, size, mat, rot_euler=(0, 0, 0), extrude=0.004, align_x="CENTER"):
    cu = bpy.data.curves.new(name + "_Curve", "FONT")
    cu.body = text
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = extrude
    cu.resolution_u = 6
    ob = bpy.data.objects.new(name, cu)
    asset.objects.link(ob)
    cu.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot_euler
    return ob


# ---------------------------------------------------------------------------
# ZONE A: Ground Vaulted Archway Pavilion (Z = 0.00 to 7.38 m)
# ---------------------------------------------------------------------------
def build_ground_pavilion(mats):
    # 1. Flush Interlocking Stone Paver Pad strictly under tower footprint
    add_box("Pavilion_Paver_Floor", (0, 0, Z_PAVER_TOP / 2.0), (5.64, 5.64, Z_PAVER_TOP), mats["pavers"], bevel=0.005)

    # 2. Circular Bronze Time Capsule Commemorative Plaque (B04 purdue_base_plaque.webp)
    r_plaque = 0.64
    z_pq = Z_PAVER_TOP
    add_cyl("TimeCapsule_Plaque_Base", (0, 0, z_pq + 0.008), r_plaque, r_plaque - 0.006, 0.016, mats["plaque_bronze"], segs=72)
    add_cyl("TimeCapsule_Plaque_InnerRing", (0, 0, z_pq + 0.017), r_plaque - 0.015, r_plaque - 0.018, 0.004, mats["plaque_brass"], segs=72)
    add_cyl("TimeCapsule_Plaque_CenterField", (0, 0, z_pq + 0.018), r_plaque - 0.115, r_plaque - 0.115, 0.004, mats["plaque_bronze"], segs=72)
    # 40 rectangular radial perimeter markers (matching B04)
    for i in range(40):
        ang = 2.0 * math.pi * i / 40.0
        px = 0.575 * math.sin(ang)
        py = 0.575 * math.cos(ang)
        add_box(f"TimeCapsule_Block_{i:02d}", (px, py, z_pq + 0.020), (0.048, 0.068, 0.005), mats["plaque_brass"], rot_z=-ang)
    # Sculpted Gothic bas-relief of historic 1894 Heavilon Hall tower, gabled wings & trees (matching B04 purdue_base_plaque.webp)
    # Base plinth line
    add_box("TimeCapsule_Heavilon_GroundLine", (0.0, 0.285, z_pq + 0.021), (0.44, 0.012, 0.004), mats["plaque_brass"])
    # Central tall Romanesque/Gothic tower body + corner pilasters + stepped cornice
    add_box("TimeCapsule_Heavilon_TowerBody", (0.0, 0.355, z_pq + 0.022), (0.076, 0.135, 0.007), mats["plaque_brass"])
    for px_t in (-0.036, 0.036):
        add_box(f"TimeCapsule_Heavilon_Buttress_{px_t:+.3f}", (px_t, 0.350, z_pq + 0.023), (0.012, 0.130, 0.006), mats["plaque_brass"])
    # Steep peaked Gothic tower roof + miniature spire finial (polygonal triangle relief!)
    add_poly_extrude(
        "TimeCapsule_Heavilon_TowerSpire",
        [(-0.048, 0.418), (0.048, 0.418), (0.018, 0.468), (0.004, 0.502), (-0.004, 0.502), (-0.018, 0.468)],
        z_pq + 0.019,
        z_pq + 0.026,
        mats["plaque_brass"],
    )
    # Recessed dark bronze belfry lancets & clock circle detail on the relief tower
    add_cyl("TimeCapsule_Heavilon_ClockRing", (0.0, 0.382, z_pq + 0.0255), 0.018, 0.018, 0.003, mats["plaque_bronze"], segs=20)
    for lx_b in (-0.016, 0.0, 0.016):
        add_box(f"TimeCapsule_Heavilon_Lancet_{lx_b:+.3f}", (lx_b, 0.335, z_pq + 0.0255), (0.009, 0.028, 0.003), mats["plaque_bronze"])
    # Flanking gabled Heavilon Hall wings with steep pitched roofs & arched windows
    for sw in (-1, 1):
        add_box(f"TimeCapsule_Heavilon_Wing_{sw:+d}", (sw * 0.095, 0.320, z_pq + 0.0215), (0.115, 0.064, 0.006), mats["plaque_brass"])
        add_poly_extrude(
            f"TimeCapsule_Heavilon_WingGable_{sw:+d}",
            [(sw * 0.042, 0.350), (sw * 0.152, 0.350), (sw * 0.098, 0.392)],
            z_pq + 0.019,
            z_pq + 0.0245,
            mats["plaque_brass"],
        )
        for wx_i in (0.068, 0.096, 0.124):
            add_box(f"TimeCapsule_Heavilon_Win_{sw:+d}_{wx_i:.3f}", (sw * wx_i, 0.322, z_pq + 0.0245), (0.012, 0.022, 0.0025), mats["plaque_bronze"])
        # Stylized campus oak tree canopy silhouettes flanking Heavilon Hall (flat-shaded crisp relief per B04!)
        add_cyl(f"TimeCapsule_Heavilon_Tree1_{sw:+d}", (sw * 0.175, 0.345, z_pq + 0.0215), 0.042, 0.040, 0.0045, mats["plaque_brass"], segs=24, smooth=False)
        add_cyl(f"TimeCapsule_Heavilon_Tree2_{sw:+d}", (sw * 0.205, 0.318, z_pq + 0.0215), 0.032, 0.030, 0.0045, mats["plaque_brass"], segs=24, smooth=False)
    # Legible multi-line bronze lettering (B04)
    plaque_lines = [
        ("PURDUE BELL TOWER", 0.23, 0.062),
        ("HEAVILON HALL 1894 - 1956", 0.14, 0.032),
        ("\"THAT TOWER SHALL GO UP ONE BRICK HIGHER!\"", 0.06, 0.026),
        ("THE FOUR HEAVILON HALL BELLS RING AGAIN ABOVE", -0.02, 0.025),
        ("DEDICATED OCTOBER 14, 1995", -0.14, 0.036),
        ("LEADERSHIP GIFT FROM THE CLASS OF 1948", -0.22, 0.027),
        ("TIME CAPSULE BELOW TO BE OPENED IN 2095 A.D.", -0.32, 0.027),
    ]
    for idx, (txt, yy, sz) in enumerate(plaque_lines):
        add_font(f"TimeCapsule_Text_{idx}", txt, (0, yy, z_pq + 0.022), sz, mats["plaque_brass"], extrude=0.002)

    # 3. Four Corner Piers: Battered Dark Gray Granite Plinths + 4 Rusticated Limestone Courses + 2-Tier Imposts
    inner_arch_h = 1.025  # half clear span of 2.05 m archway
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = f"{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
            # Battered granite plinth: inner faces VERTICAL at ±1.025, outer faces slope from ±2.88 at Z=0 to ±2.743 at Z=1.70
            bm = bmesh.new()
            x_in, y_in = sx * inner_arch_h, sy * inner_arch_h
            x_ob, y_ob = sx * 2.88, sy * 2.88
            x_ot, y_ot = sx * HW, sy * HW
            # Order corners consistently
            xs_b = sorted([x_in, x_ob])
            ys_b = sorted([y_in, y_ob])
            xs_t = sorted([x_in, x_ot])
            ys_t = sorted([y_in, y_ot])
            vb = [
                bm.verts.new((xs_b[0], ys_b[0], 0.0)),
                bm.verts.new((xs_b[1], ys_b[0], 0.0)),
                bm.verts.new((xs_b[1], ys_b[1], 0.0)),
                bm.verts.new((xs_b[0], ys_b[1], 0.0)),
            ]
            vt = [
                bm.verts.new((xs_t[0], ys_t[0], Z_PLINTH_TOP)),
                bm.verts.new((xs_t[1], ys_t[0], Z_PLINTH_TOP)),
                bm.verts.new((xs_t[1], ys_t[1], Z_PLINTH_TOP)),
                bm.verts.new((xs_t[0], ys_t[1], Z_PLINTH_TOP)),
            ]
            bm.faces.new(list(reversed(vb)))
            bm.faces.new(vt)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            finish_mesh(f"Base_Granite_Plinth_{tag}", bm, mats["granite"])

            # Stepped pale limestone transition collar (Z = 1.70 to 1.92)
            pier_cx = sx * (inner_arch_h + HW) * 0.5
            pier_cy = sy * (inner_arch_h + HW) * 0.5
            pier_w = HW - inner_arch_h  # 1.718 m
            add_box(f"Base_Collar_Low_{tag}", (pier_cx, pier_cy, 1.76), (pier_w - 0.07, pier_w - 0.07, 0.12), mats["limestone"], bevel=0.008)
            add_box(f"Base_Collar_High_{tag}", (pier_cx, pier_cy, 1.87), (pier_w - 0.13, pier_w - 0.13, 0.10), mats["limestone"], bevel=0.006)

            # 4 Rusticated Indiana Limestone Ashlar Courses separated by deep horizontal shadow reveals (B03, B14)
            z_cur = Z_COLLAR_TOP
            for ci in range(4):
                z_blk_top = z_cur + 0.585
                add_box(
                    f"Base_Rusticated_Course_{tag}_{ci+1}",
                    (pier_cx, pier_cy, (z_cur + z_blk_top) * 0.5),
                    (pier_w, pier_w, 0.585),
                    mats["limestone"],
                    bevel=0.012,
                )
                # Deep shadow reveal channel above each course
                z_rev_top = z_blk_top + 0.06
                add_box(
                    f"Base_Rusticated_Reveal_{tag}_{ci+1}",
                    (pier_cx, pier_cy, (z_blk_top + z_rev_top) * 0.5),
                    (pier_w - 0.12, pier_w - 0.12, 0.06),
                    mats["limestone_frieze"],
                )
                z_cur = z_rev_top

            # 2-Tier Projecting Pier Impost Capital (weathered gray-green frieze + bold projecting cap, B14)
            add_box(
                f"Base_Impost_Frieze_{tag}",
                (pier_cx, pier_cy, 4.61),
                (pier_w - 0.02, pier_w - 0.02, 0.22),
                mats["limestone_frieze"],
                bevel=0.008,
            )
            add_box(
                f"Base_Impost_Cap_{tag}",
                (pier_cx, pier_cy, 4.82),
                (pier_w + 0.16, pier_w + 0.16, 0.20),
                mats["limestone"],
                bevel=0.012,
            )

    # 4. Commemorative Wall Plaques & Architectural Service Access Door inside Ground Pavilion
    # Mounted cleanly on inner archway pier faces at pedestrian eye level (Z = 2.05 - 2.65 m)
    # West-facing inner pier of EN corner -> Class of 1948 plaque
    add_box("Pavilion_WallPlaque_1_Frame", (inner_arch_h - 0.015, 1.88, 2.22), (0.03, 0.86, 0.56), mats["plaque_bronze"], bevel=0.008)
    add_box("Pavilion_WallPlaque_1_Border", (inner_arch_h - 0.032, 1.88, 2.22), (0.008, 0.78, 0.48), mats["plaque_brass"])
    add_font("Pavilion_WallPlaque_1_Title", "CLASS OF 1948", (inner_arch_h - 0.038, 1.88, 2.34), 0.065, mats["plaque_bronze"], rot_euler=(math.pi / 2, 0, -math.pi / 2), extrude=0.002)
    add_font("Pavilion_WallPlaque_1_Sub", "PURDUE BELL TOWER\nDEDICATED OCT 14, 1995", (inner_arch_h - 0.038, 1.88, 2.15), 0.038, mats["plaque_bronze"], rot_euler=(math.pi / 2, 0, -math.pi / 2), extrude=0.002)

    # East-facing inner pier of WS corner -> Heavilon Hall History plaque
    add_box("Pavilion_WallPlaque_2_Frame", (-inner_arch_h + 0.015, -1.88, 2.22), (0.03, 0.86, 0.56), mats["plaque_bronze"], bevel=0.008)
    add_box("Pavilion_WallPlaque_2_Border", (-inner_arch_h + 0.032, -1.88, 2.22), (0.008, 0.78, 0.48), mats["plaque_brass"])
    add_font("Pavilion_WallPlaque_2_Title", "ONE BRICK HIGHER", (-inner_arch_h + 0.038, -1.88, 2.34), 0.058, mats["plaque_bronze"], rot_euler=(math.pi / 2, 0, math.pi / 2), extrude=0.002)
    add_font("Pavilion_WallPlaque_2_Sub", "HEAVILON HALL BELLS\nCAST 1895 - TROY, NY", (-inner_arch_h + 0.038, -1.88, 2.15), 0.038, mats["plaque_bronze"], rot_euler=(math.pi / 2, 0, math.pi / 2), extrude=0.002)

    # Discreet brushed-bronze service/utility panel neatly centered on Course 1 of inner ES pier face (no shadow-groove crossing!)
    add_box("Pavilion_Utility_Panel_Frame", (inner_arch_h - 0.012, -1.88, 2.215), (0.024, 0.58, 0.50), mats["dark_steel"], bevel=0.006)
    add_box("Pavilion_Utility_Panel_Door", (inner_arch_h - 0.023, -1.88, 2.215), (0.012, 0.50, 0.42), mats["plaque_bronze"], bevel=0.004)
    add_cyl("Pavilion_Utility_Panel_Lock", (inner_arch_h - 0.031, -1.68, 2.215), 0.016, 0.016, 0.012, mats["plaque_brass"], rot_euler=(0, math.pi / 2, 0))

    # 5. Four Semicircular Base Arch Spandrels (ZERO corner overlap!), Corner Spandrel Blocks, Inner Vault Reveals & Tapered Keystones (B14)
    spandrel_outer = 2.70
    spandrel_depth = spandrel_outer - inner_arch_h  # 1.675 m
    spandrel_d_mid = (spandrel_outer + inner_arch_h) * 0.5  # 1.8625 m
    spandrel_h = Z_SPANDREL_TOP - Z_ARCH_SPRING
    # 4 Solid non-overlapping corner spandrel pier blocks above impost capitals (ZERO coplanar overlap!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = f"{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
            add_box(
                f"Base_Spandrel_Corner_{tag}",
                (sx * spandrel_d_mid, sy * spandrel_d_mid, (Z_ARCH_SPRING + Z_SPANDREL_TOP) * 0.5),
                (spandrel_depth, spandrel_depth, spandrel_h),
                mats["limestone"],
            )
    for s in range(4):
        # Main spandrel wall spanning strictly between corner blocks (total_w = 2.05 m -> ZERO overlap!)
        add_face_arch(
            f"Base_Arch_Spandrel_{s}",
            s,
            spandrel_d_mid,
            inner_arch_h * 2.0,
            inner_arch_h * 2.0,
            Z_ARCH_SPRING,
            Z_SPANDREL_TOP,
            spandrel_depth,
            mats["limestone"],
            segs=36,
        )
        # Inner stepped arch reveal rib inside the barrel soffit (strictly within clear span -> ZERO overlap!)
        add_face_arch(
            f"Base_Arch_InnerRib_{s}",
            s,
            inner_arch_h + 0.14,
            inner_arch_h * 2.0,
            inner_arch_h * 2.0 - 0.10,
            Z_ARCH_SPRING,
            Z_SPANDREL_TOP - 0.12,
            0.22,
            mats["limestone"],
            segs=36,
        )
        # Bold tapered trapezoidal exterior keystone + soffit drop block (official_base_crop.png)
        bm = bmesh.new()
        kw_bot, kw_top = 0.19, 0.34
        kz_bot, kz_top = Z_ARCH_CROWN - 0.06, Z_SPANDREL_TOP
        d0, d1 = spandrel_outer - 0.02, spandrel_outer + 0.085
        vf = [
            bm.verts.new(face_pt(s, -kw_bot, d1, kz_bot)),
            bm.verts.new(face_pt(s, kw_bot, d1, kz_bot)),
            bm.verts.new(face_pt(s, kw_top, d1, kz_top)),
            bm.verts.new(face_pt(s, -kw_top, d1, kz_top)),
        ]
        vb = [
            bm.verts.new(face_pt(s, -kw_bot, d0, kz_bot)),
            bm.verts.new(face_pt(s, kw_bot, d0, kz_bot)),
            bm.verts.new(face_pt(s, kw_top, d0, kz_top)),
            bm.verts.new(face_pt(s, -kw_top, d0, kz_top)),
        ]
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((vf[i], vb[i], vb[j], vf[j]))
        finish_mesh(f"Base_Arch_Keystone_Ext_{s}", bm, mats["limestone"])
        # Soffit keystone continuation block underneath arch crown
        face_box(f"Base_Arch_Keystone_Soffit_{s}", s, 0, spandrel_d_mid + 0.12, Z_ARCH_CROWN - 0.01, 0.38, 0.92, 0.06, mats["limestone"], bevel=0.008)
        # Matching inner trapezoidal keystone facing into central vault
        bm_i = bmesh.new()
        di0, di1 = inner_arch_h + 0.02, inner_arch_h - 0.05
        vfi = [
            bm_i.verts.new(face_pt(s, -0.17, di1, Z_ARCH_CROWN - 0.03)),
            bm_i.verts.new(face_pt(s, 0.17, di1, Z_ARCH_CROWN - 0.03)),
            bm_i.verts.new(face_pt(s, 0.27, di1, 6.88)),
            bm_i.verts.new(face_pt(s, -0.27, di1, 6.88)),
        ]
        vbi = [
            bm_i.verts.new(face_pt(s, -0.17, di0, Z_ARCH_CROWN - 0.03)),
            bm_i.verts.new(face_pt(s, 0.17, di0, Z_ARCH_CROWN - 0.03)),
            bm_i.verts.new(face_pt(s, 0.27, di0, 6.88)),
            bm_i.verts.new(face_pt(s, -0.27, di0, 6.88)),
        ]
        bm_i.faces.new(vfi)
        bm_i.faces.new(list(reversed(vbi)))
        for i in range(4):
            j = (i + 1) % 4
            bm_i.faces.new((vfi[i], vbi[i], vbi[j], vfi[j]))
        finish_mesh(f"Base_Arch_Keystone_Int_{s}", bm_i, mats["limestone"])

    # 6. Vaulted Coffered Pavilion Ceiling (Z = 6.90 - 7.38 m, directly matching official_base_crop.png!)
    # Structural slab separating pavilion ceiling from shaft lower service deck (with central hatch opening)
    add_hollow_rect_ring("Pavilion_Vault_Ceiling_Slab", 2.68, 0.42, 6.94, 7.38, mats["limestone"])
    # Stepped coffered stone perimeter cornice border inside ceiling
    add_hollow_rect_ring("Pavilion_Ceiling_CofferTrim", 1.04, 0.88, 6.84, 6.94, mats["limestone"])
    # 4 Recessed Circular Downlight Cans in the 4 ceiling corners (official_base_crop.png)
    for lx in (-0.64, 0.64):
        for ly in (-0.64, 0.64):
            add_cyl(f"Pavilion_Downlight_Trim_{lx:.2f}_{ly:.2f}", (lx, ly, 6.925), 0.105, 0.105, 0.04, mats["dark_steel"], segs=28)
            add_cyl(f"Pavilion_Downlight_Lens_{lx:.2f}_{ly:.2f}", (lx, ly, 6.92), 0.082, 0.082, 0.02, mats["light_warm"], segs=28)
    # Central 45-degree rotated stepped louvered maintenance ceiling hatch (official_base_crop.png)
    add_box("Pavilion_CeilingHatch_FrameOuter", (0, 0, 6.90), (0.64, 0.64, 0.07), mats["limestone"], rot_z=math.pi / 4.0, bevel=0.008)
    add_box("Pavilion_CeilingHatch_FrameInner", (0, 0, 6.88), (0.50, 0.50, 0.05), mats["dark_steel"], rot_z=math.pi / 4.0)
    # Louver grille slats inside diamond hatch
    for k in range(-4, 5):
        off = k * 0.048
        add_box(f"Pavilion_CeilingHatch_Louver_{k}", (off * 0.707, -off * 0.707, 6.87), (0.014, 0.42, 0.03), mats["steel_galv"], rot_z=math.pi / 4.0)

    # 7. Base Entablature / Cornice capping the limestone base (Z = 7.05 to 7.38 m)
    add_hollow_rect_ring("Base_Cornice_Lower", HW + 0.06, 2.15, 7.05, 7.16, mats["limestone"])
    add_hollow_rect_ring("Base_Cornice_Upper", HW + 0.20, 2.15, 7.16, 7.38, mats["limestone"], outer_hw_top=HW + 0.16)


# ---------------------------------------------------------------------------
# ZONE B: 4-Tier Hollow Variegated Red-Brick Shaft (Z = 7.38 to 30.76 m)
# ---------------------------------------------------------------------------
def build_brick_shaft(mats):
    h_in = 2.15          # Clear interior half-width (4.30 x 4.30 m walkable shaft)
    recess_hw = 1.00     # Central recessed bay width = 2.00 m (aligned with base arch)
    recess_d = HW - 0.11 # Recessed inward by 11 cm (2.633 m)

    for ti, (z0, z1) in enumerate(Z_TIERS):
        t_h = z1 - z0
        z_mid = (z0 + z1) * 0.5
        t_idx = ti + 1

        # 4 Corner Brick Piers (full thickness from ±h_in to ±HW)
        pier_span = HW - recess_hw  # 1.743 m
        for sx in (-1, 1):
            for sy in (-1, 1):
                tag = f"T{t_idx}_{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
                # Outer brick L-corner built cleanly as 2 non-overlapping legs
                # Leg 1: full corner square from (recess_hw..HW, recess_hw..HW) -> wait inner is h_in=2.15
                # Better: build clean hollow corner L-block in bmesh!
                bm = bmesh.new()
                # 6-point L-polygon in XY for this corner
                pts = [
                    (sx * recess_hw, sy * HW),
                    (sx * HW, sy * HW),
                    (sx * HW, sy * recess_hw),
                    (sx * h_in, sy * recess_hw),
                    (sx * h_in, sy * h_in),
                    (sx * recess_hw, sy * h_in),
                ]
                n = len(pts)
                vb = [bm.verts.new((x, y, z0)) for x, y in pts]
                vt = [bm.verts.new((x, y, z1)) for x, y in pts]
                bm.faces.new(list(reversed(vb)))
                bm.faces.new(vt)
                for i in range(n):
                    j = (i + 1) % n
                    bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
                finish_mesh(f"Shaft_Brick_CornerPier_{tag}", bm, mats["brick"])

        # 4 Recessed Central Vertical Brick Bays + Stone Lintel Headers + Vertical Control Joints
        bay_thick = recess_d - h_in  # 0.483 m
        bay_d_mid = (recess_d + h_in) * 0.5
        for s in range(4):
            # Main recessed brick wall (stopping 0.14 m below tier top for limestone lintel header)
            face_box(
                f"Shaft_Brick_RecessBay_T{t_idx}_S{s}",
                s,
                0.0,
                bay_d_mid,
                (z0 + (z1 - 0.14)) * 0.5,
                recess_hw * 2.0,
                bay_thick,
                t_h - 0.14,
                mats["brick"],
            )
            # Subtle recessed vertical brick shadow control joints (delicate mortar line, not white stripe)
            for ju in (-0.34, 0.34):
                face_box(
                    f"Shaft_Brick_ControlJoint_T{t_idx}_S{s}_{ju:+.2f}",
                    s,
                    ju,
                    recess_d + 0.002,
                    (z0 + (z1 - 0.14)) * 0.5,
                    0.012,
                    0.008,
                    t_h - 0.16,
                    mats["concrete"],
                )
            # Flush recessed pale limestone lintel header right beneath each belt course (B14, B15)
            face_box(
                f"Shaft_Recess_Lintel_T{t_idx}_S{s}",
                s,
                0.0,
                bay_d_mid + 0.015,
                z1 - 0.07,
                recess_hw * 2.0,
                bay_thick + 0.03,
                0.14,
                mats["limestone"],
            )

        # Interior Painted CMU Wall Skin lining the 4 inner shaft walls (clean interior finish)
        for s in range(4):
            face_box(
                f"Shaft_Interior_CMU_T{t_idx}_S{s}",
                s,
                0.0,
                h_in - 0.02,
                z_mid,
                h_in * 2.0,
                0.04,
                t_h + 0.22,
                mats["interior_cmu"],
            )

    # 3 Intermediate Projecting Limestone String Courses (Hollow Perimeter Rings!)
    for bi, (zb0, zb1) in enumerate(Z_BELTS):
        add_hollow_rect_ring(
            f"Shaft_Limestone_Belt_{bi+1}_Drip",
            HW + 0.06,
            h_in,
            zb0 - 0.05,
            zb0,
            mats["limestone"],
        )
        add_hollow_rect_ring(
            f"Shaft_Limestone_Belt_{bi+1}_Main",
            HW + 0.16,
            h_in,
            zb0,
            zb1,
            mats["limestone"],
            outer_hw_top=HW + 0.12,
        )


# ---------------------------------------------------------------------------
# ZONE B-INTERIOR: Steel Structural Frame, Wrap-Around Maintenance Stairs & Systems
# ---------------------------------------------------------------------------
def build_shaft_interior(mats):
    # 1. Four Structural Wide-Flange Steel Corner Columns (Z = 7.38 to 35.80 m)
    col_off = 1.90
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = f"{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
            add_i_beam(
                f"Int_Steel_Column_{tag}",
                (sx * col_off, sy * col_off, 7.38),
                (sx * col_off, sy * col_off, 35.75),
                0.24,
                0.22,
                0.022,
                mats["steel_struct"],
            )

    # 2. Horizontal Perimeter Structural Steel Tie-Beams & Diagonal Bracing per Tier
    beam_zs = [10.45, 13.45, 16.45, 19.45, 22.45, 25.45, 28.45, 31.30]
    for bz in beam_zs:
        for s in range(4):
            p1 = face_pt(s, -col_off, col_off, bz)
            p2 = face_pt(s, col_off, col_off, bz)
            add_i_beam(f"Int_Steel_Girt_{bz:.1f}_S{s}", p1, p2, 0.18, 0.14, 0.016, mats["steel_struct"])
    # Diagonal X-bracing rods in alternating bays on perimeter walls
    for bi in range(0, len(beam_zs) - 1, 2):
        z_a, z_b = beam_zs[bi], beam_zs[bi + 1]
        for s in (0, 2):
            add_rod(f"Int_Steel_BraceA_{bi}_S{s}", face_pt(s, -1.82, 2.04, z_a), face_pt(s, 1.82, 2.04, z_b), 0.022, mats["steel_struct"], segs=12)
            add_rod(f"Int_Steel_BraceB_{bi}_S{s}", face_pt(s, 1.82, 2.04, z_a), face_pt(s, -1.82, 2.04, z_b), 0.022, mats["steel_struct"], segs=12)

    # 3. Lower Service & Electronic Carillon Amplifier Deck (Z = 7.45 m)
    # Concrete deck above pavilion vault with axis-aligned central floor hatch opening (0.88 x 0.88 m)
    add_hollow_rect_ring("Int_Deck_Lower_Concrete", 2.13, 0.44, 7.36, 7.48, mats["concrete"])
    # Raised perimeter steel curb & squarely aligned hinged galvanized floor hatch cover (ZERO corner overhang gaps!)
    add_hollow_rect_ring("Int_Deck_Lower_HatchCurb", 0.50, 0.43, 7.48, 7.52, mats["steel_struct"])
    add_box("Int_Deck_Lower_Hatch", (0, 0, 7.535), (0.98, 0.98, 0.032), mats["steel_galv"], rot_z=0.0, bevel=0.008)
    add_box("Int_Deck_Lower_HatchHandle", (0.34, 0.0, 7.565), (0.04, 0.16, 0.036), mats["safety_yellow"], rot_z=0.0)
    # 2 High-Output Ceiling-Mounted 4-ft Industrial Linear LED Utility Fixtures + 1 West-Wall Sconce illuminating Lower Service Deck natively!
    for l_idx, (lx_d, ly_d) in enumerate(((-0.72, 0.85), (-0.72, -0.75))):
        add_box(f"Int_LowerDeck_LEDHousing_{l_idx}", (lx_d, ly_d, 10.36), (1.10, 0.15, 0.06), mats["steel_galv"])
        add_box(f"Int_LowerDeck_LEDLens_{l_idx}", (lx_d, ly_d, 10.315), (1.04, 0.11, 0.03), mats["led_utility"])
    # West-wall utility luminaire (completely clear of switchgear, carillon rack, conduits & stairs!)
    face_box("Int_LowerDeck_WestLEDHousing", 1, -0.25, 2.09, 9.25, 1.04, 0.06, 0.14, mats["dark_steel"], bevel=0.006)
    face_box("Int_LowerDeck_WestLEDLens", 1, -0.25, 2.045, 9.25, 0.96, 0.035, 0.10, mats["led_utility"])

    # Electronic Carillon Amplifier & Digital Controller Rack Cabinet (East wall of Lower Deck)
    add_box("Int_Carillon_Rack_Cabinet", (1.42, 0.20, 8.48), (0.64, 0.78, 1.96), mats["dark_steel"], bevel=0.012)
    add_box("Int_Carillon_Rack_Face", (1.09, 0.20, 8.52), (0.02, 0.66, 1.72), mats["steel_struct"])
    # Rack LCD display + glowing green/amber status LEDs + amplifier vents
    add_box("Int_Carillon_Rack_LCD", (1.075, 0.20, 8.95), (0.015, 0.32, 0.16), mats["led_amber"])
    for li in range(5):
        add_box(f"Int_Carillon_LED_{li}", (1.075, -0.05 + li * 0.09, 8.76), (0.015, 0.025, 0.025), mats["led_green"])
    for vi in range(4):
        add_box(f"Int_Carillon_AmpUnit_{vi}", (1.08, 0.20, 8.48 - vi * 0.22), (0.02, 0.58, 0.15), mats["dark_steel"], bevel=0.004)

    # Main Electrical Switchgear Panel (North wall of Lower Deck)
    add_box("Int_Electrical_Switchgear", (-0.15, 1.88, 8.65), (0.88, 0.30, 1.38), mats["steel_galv"], bevel=0.01)
    add_box("Int_Electrical_BreakerHandle", (0.22, 1.71, 8.65), (0.04, 0.06, 0.22), mats["safety_yellow"])

    # 4. Continuous Walkable Wrap-Around Industrial Steel Switchback Staircase (Z = 7.48 to 31.40 m)
    # 16 quarter-turn flights climbing around the 4.30 x 4.30 m shaft perimeter:
    # Each flight rises 1.495 m (8 risers x 0.1869 m), width 0.84 m, inner edge at ±1.12 m, outer edge at ±1.96 m!
    # Corner landings (0.96 x 0.96 m) at all 4 corners: (±1.54, ±1.54)
    z_start = 7.48
    n_flights = 16
    flight_rise = (Z_CLK_FLOOR - z_start) / n_flights  # 1.495 m per flight
    # Corner centers going CCW: 0=SW(-,-), 1=SE(+,-), 2=NE(+,+), 3=NW(-,+)
    corners = [(-1.54, -1.54), (1.54, -1.54), (1.54, 1.54), (-1.54, 1.54)]

    for fi in range(n_flights):
        z0 = z_start + fi * flight_rise
        z1 = z0 + flight_rise
        c_idx = fi % 4
        n_idx = (fi + 1) % 4
        cx0, cy0 = corners[c_idx]
        cx1, cy1 = corners[n_idx]

        # Corner landing platform at start of each flight (except fi=0 which starts on concrete deck)
        if fi > 0:
            add_box(f"Int_Stair_Landing_{fi:02d}", (cx0, cy0, z0 - 0.04), (0.96, 0.96, 0.08), mats["steel_galv"], bevel=0.006)
            # Corner inner guardrail post
            icx = math.copysign(1.08, cx0)
            icy = math.copysign(1.08, cy0)
            add_rod(f"Int_Stair_PostCorner_{fi:02d}", (icx, icy, z0), (icx, icy, z0 + 1.05), 0.022, mats["safety_yellow"], segs=12)

        # Flight direction along perimeter wall
        dv = Vector((cx1 - cx0, cy1 - cy0, 0.0))
        u_dir = dv.normalized()
        # Start and end of sloped stair run between corner landings (landing edge at ±1.06)
        p_run0 = Vector((cx0, cy0, z0)) + u_dir * 0.48
        p_run1 = Vector((cx1, cy1, z1)) - u_dir * 0.48
        run_len = (p_run1 - p_run0).xy.length  # 2.12 m
        inward = Vector((-u_dir.y, u_dir.x, 0.0))  # points toward shaft center (0,0)

        # Twin steel channel stringers (inner + outer)
        for side_lbl, off_in in (("Out", -0.40), ("In", 0.40)):
            s_p0 = p_run0 + inward * off_in + Vector((0, 0, -0.06))
            s_p1 = p_run1 + inward * off_in + Vector((0, 0, -0.06))
            add_i_beam(f"Int_Stair_Stringer_{fi:02d}_{side_lbl}", s_p0, s_p1, 0.16, 0.06, 0.012, mats["steel_struct"])

        # 8 Galvanized Steel Diamond-Plate Treads per flight
        n_steps = 8
        ang_z = math.atan2(u_dir.y, u_dir.x)
        tread_depth = run_len / n_steps
        for si in range(n_steps):
            frac = (si + 0.5) / n_steps
            pt = p_run0.lerp(p_run1, frac)
            add_box(
                f"Int_Stair_Tread_{fi:02d}_{si}",
                (pt.x, pt.y, pt.z - 0.015),
                (tread_depth + 0.02, 0.80, 0.032),
                mats["steel_galv"],
                rot_z=ang_z,
                bevel=0.004,
            )

        # Inner safety-yellow tubular handrail (top rail + mid rail + balusters)
        hr_p0 = p_run0 + inward * 0.42 + Vector((0, 0, 1.02))
        hr_p1 = p_run1 + inward * 0.42 + Vector((0, 0, 1.02))
        add_rod(f"Int_Stair_TopRail_{fi:02d}", hr_p0, hr_p1, 0.022, mats["safety_yellow"], segs=12)
        add_rod(f"Int_Stair_MidRail_{fi:02d}", hr_p0 - Vector((0, 0, 0.48)), hr_p1 - Vector((0, 0, 0.48)), 0.016, mats["safety_yellow"], segs=10)
        for bi_s in (0.0, 0.5, 1.0):
            bp = p_run0.lerp(p_run1, bi_s) + inward * 0.42
            add_rod(f"Int_Stair_Baluster_{fi:02d}_{bi_s:.1f}", bp, bp + Vector((0, 0, 1.02)), 0.016, mats["safety_yellow"], segs=10)

        # Intermediate Tier Rest Mezzanine extensions & Bulkhead Sconce Lights every 4 flights
        if fi in (4, 8, 12):
            # Wider grating inspection platform along South side of tier
            add_box(f"Int_Tier_InspectionDeck_{fi:02d}", (0.0, -1.54, z0 - 0.04), (2.12, 0.96, 0.08), mats["steel_galv"], bevel=0.006)
            add_rod(f"Int_Tier_GuardTop_{fi:02d}", (-1.08, -1.08, z0 + 1.05), (1.08, -1.08, z0 + 1.05), 0.022, mats["safety_yellow"], segs=12)
            add_rod(f"Int_Tier_GuardMid_{fi:02d}", (-1.08, -1.08, z0 + 0.55), (1.08, -1.08, z0 + 0.55), 0.016, mats["safety_yellow"], segs=10)

    # 5. Vertical Utility Conduit Risers & 16 High-Output Native Industrial Linear LED Stairwell Luminaires
    for ci, off in enumerate((-0.14, -0.05, 0.05, 0.14)):
        add_rod(f"Int_Conduit_Riser_{ci}", (-2.04, 1.40 + off, 7.48), (-2.04, 1.40 + off, 35.75), 0.024, mats["steel_galv"], segs=12)
    # 15 4-ft vapor-tight industrial LED stairwell fixtures starting at Z=10.23 m (clear of Lower Deck switchgear!) rotating around all 4 CMU walls
    for fi_l in range(1, 16):
        lz = 8.75 + fi_l * 1.48
        s_wall = fi_l % 4
        face_box(f"Int_Shaft_LEDHousing_{fi_l:02d}", s_wall, 0.0, 2.09, lz, 1.08, 0.06, 0.14, mats["dark_steel"], bevel=0.006)
        face_box(f"Int_Shaft_LEDLens_{fi_l:02d}", s_wall, 0.0, 2.045, lz, 1.00, 0.035, 0.10, mats["led_utility"])


# ---------------------------------------------------------------------------
# ZONE C: Clock-Mechanism Enclosure + 4 Backlit Roman Dials + Interior Room
# ---------------------------------------------------------------------------
def build_roman_numeral_strokes(side, u_center, d_face, z_center, txt, r_inner, r_outer, ang_rad, mat):
    """Build bold, tall, crisp architectural Roman numeral geometry matching B16 reference_clock.jpg."""
    # Local 2D numeral coords: x along tangent, y radially outward from dial center
    # Radial span: y from r_inner to r_outer (height = r_outer - r_inner ~ 0.30 m)
    h = r_outer - r_inner
    sw = 0.032  # crisp bold stroke thickness
    char_w = 0.115
    gap = 0.022
    chars = list(txt)
    widths = [0.042 if c == "I" else char_w for c in chars]
    total_w = sum(widths) + gap * (len(chars) - 1)
    # Build segments in (x, y) centered at x=0, y in [r_inner, r_outer]
    bm = bmesh.new()

    def add_bar(x0, y0, x1, y1, w_bar):
        p0 = Vector((x0, y0))
        p1 = Vector((x1, y1))
        dv = p1 - p0
        if dv.length < 1e-5:
            return
        nrm = Vector((-dv.y, dv.x)).normalized() * (w_bar * 0.5)
        quad = [p0 - nrm, p1 - nrm, p1 + nrm, p0 + nrm]
        # Map (qx, qy) -> rotated around dial center by ang_rad (clockwise from 12 o'clock)
        ca, sa = math.cos(ang_rad), math.sin(ang_rad)
        vf, vb = [], []
        for q in quad:
            # Clockwise rotation in viewer plane (+vx = viewer right, +vy = viewer up); u = -vx
            vx = q.x * ca + q.y * sa
            vy = -q.x * sa + q.y * ca
            vf.append(bm.verts.new(face_pt(side, u_center - vx, d_face + 0.012, z_center + vy)))
            vb.append(bm.verts.new(face_pt(side, u_center - vx, d_face - 0.002, z_center + vy)))
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((vf[i], vb[i], vb[j], vf[j]))

    x_cur = -total_w * 0.5
    y0, y1 = r_inner + 0.012, r_outer - 0.012
    for c, cw in zip(chars, widths):
        xc = x_cur + cw * 0.5
        if c == "I":
            add_bar(xc, y0, xc, y1, sw)
            # Subtle top & bottom architectural serifs
            add_bar(xc - 0.026, y1 - 0.008, xc + 0.026, y1 - 0.008, 0.014)
            add_bar(xc - 0.026, y0 + 0.008, xc + 0.026, y0 + 0.008, 0.014)
        elif c == "V":
            add_bar(xc - cw * 0.42, y1, xc, y0 + 0.01, sw * 0.92)
            add_bar(xc + cw * 0.42, y1, xc, y0 + 0.01, sw * 0.92)
            add_bar(xc - cw * 0.52, y1 - 0.008, xc - cw * 0.25, y1 - 0.008, 0.014)
            add_bar(xc + cw * 0.25, y1 - 0.008, xc + cw * 0.52, y1 - 0.008, 0.014)
        elif c == "X":
            add_bar(xc - cw * 0.42, y1, xc + cw * 0.42, y0, sw * 0.92)
            add_bar(xc + cw * 0.42, y1, xc - cw * 0.42, y0, sw * 0.92)
            add_bar(xc - cw * 0.52, y1 - 0.008, xc - cw * 0.25, y1 - 0.008, 0.014)
            add_bar(xc + cw * 0.25, y1 - 0.008, xc + cw * 0.52, y1 - 0.008, 0.014)
            add_bar(xc - cw * 0.52, y0 + 0.008, xc - cw * 0.25, y0 + 0.008, 0.014)
            add_bar(xc + cw * 0.25, y0 + 0.008, xc + cw * 0.52, y0 + 0.008, 0.014)
        x_cur += cw + gap

    return finish_mesh(f"Clock_S{side}_Roman_{txt}", bm, mat)


def build_spade_clock_hand(name, side, d_face, z_center, ang_rad, is_hour, mat):
    """Build graceful pinched-neck pear/spade clock hands with slender spear pointers matching B16 reference_clock.jpg."""
    if is_hour:
        # Counterweight spear -> hub -> smooth swelling shaft -> pinched neck -> rounded pear/spade bulb -> sharp spear tip
        pts = [
            (0.0, -0.22), (0.014, -0.14), (0.012, -0.04),
            (0.038, 0.02), (0.058, 0.16), (0.052, 0.28), (0.032, 0.36),
            (0.018, 0.40),  # graceful pinched neck
            (0.052, 0.44), (0.064, 0.49), (0.050, 0.54), (0.020, 0.58),
            (0.0, 0.65),    # sharp spear pointer reaching past inner chapter ring
            (-0.020, 0.58), (-0.050, 0.54), (-0.064, 0.49), (-0.052, 0.44),
            (-0.018, 0.40),
            (-0.032, 0.36), (-0.052, 0.28), (-0.058, 0.16), (-0.038, 0.02),
            (-0.012, -0.04), (-0.014, -0.14),
        ]
    else:
        # Long graceful tapered minute hand reaching right into the 60 outer minute dots (r = 0.975 m) per reference_clock.jpg!
        pts = [
            (0.0, -0.26), (0.012, -0.17), (0.010, -0.04),
            (0.034, 0.02), (0.044, 0.18), (0.036, 0.42), (0.024, 0.64),
            (0.014, 0.70),  # graceful pinched neck
            (0.042, 0.74), (0.048, 0.79), (0.034, 0.84), (0.015, 0.89),
            (0.0, 0.975),   # crisp needle spear reaching right into outer square minute dots!
            (-0.015, 0.89), (-0.034, 0.84), (-0.048, 0.79), (-0.042, 0.74),
            (-0.014, 0.70),
            (-0.024, 0.64), (-0.036, 0.42), (-0.044, 0.18), (-0.034, 0.02),
            (-0.010, -0.04), (-0.012, -0.17),
        ]
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    bm = bmesh.new()
    vf, vb = [], []
    for x, y in pts:
        vx = x * ca + y * sa
        vy = -x * sa + y * ca
        vf.append(bm.verts.new(face_pt(side, -vx, d_face + 0.018, z_center + vy)))
        vb.append(bm.verts.new(face_pt(side, -vx, d_face, z_center + vy)))
    bm.faces.new(vf)
    bm.faces.new(list(reversed(vb)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[i], vb[i], vb[j], vf[j]))
    return finish_mesh(name, bm, mat)


def build_punched_clock_wall_panel(name, side, u_hw, z0, z1, d_in, d_out, hole_z, hole_r, mat, segs=48):
    """Build a rectangular wall slab with exact 90-deg corners and a cleanly punched circular opening."""
    bm = bmesh.new()
    # Combine uniform circle angles with exact 4 corner angles so outer perimeter hits all 4 corners sharply!
    corner_angles = [
        math.atan2(z1 - hole_z, u_hw),
        math.atan2(z1 - hole_z, -u_hw),
        math.atan2(z0 - hole_z, -u_hw),
        math.atan2(z0 - hole_z, u_hw),
    ]
    angles = [((2.0 * math.pi * k / segs) % (2.0 * math.pi)) for k in range(segs)]
    for ca_raw in corner_angles:
        ca_norm = ca_raw % (2.0 * math.pi)
        # Only add if not already within 0.02 rad of an existing sample
        if all(min(abs(ca_norm - a), 2.0 * math.pi - abs(ca_norm - a)) > 0.02 for a in angles):
            angles.append(ca_norm)
        else:
            # Snap nearest sample to exact corner angle
            nearest_i = min(range(len(angles)), key=lambda i: min(abs(ca_norm - angles[i]), 2.0 * math.pi - abs(ca_norm - angles[i])))
            angles[nearest_i] = ca_norm
    angles.sort()

    r_outer_pts = []
    r_inner_pts = []
    for ang in angles:
        ca, sa = math.cos(ang), math.sin(ang)
        r_inner_pts.append((hole_r * ca, hole_z + hole_r * sa))
        ts = []
        if abs(ca) > 1e-6:
            t_x = (u_hw if ca > 0 else -u_hw) / ca
            if t_x > 0:
                ts.append(t_x)
        if abs(sa) > 1e-6:
            t_z = ((z1 - hole_z) if sa > 0 else (z0 - hole_z)) / sa
            if t_z > 0:
                ts.append(t_z)
        t_min = min(ts)
        r_outer_pts.append((t_min * ca, hole_z + t_min * sa))

    n_pts = len(angles)
    vf_in = [bm.verts.new(face_pt(side, u, d_out, z)) for u, z in r_inner_pts]
    vf_out = [bm.verts.new(face_pt(side, u, d_out, z)) for u, z in r_outer_pts]
    vb_in = [bm.verts.new(face_pt(side, u, d_in, z)) for u, z in r_inner_pts]
    vb_out = [bm.verts.new(face_pt(side, u, d_in, z)) for u, z in r_outer_pts]

    for k in range(n_pts):
        kn = (k + 1) % n_pts
        bm.faces.new((vf_in[k], vf_out[k], vf_out[kn], vf_in[kn]))
        bm.faces.new((vb_in[kn], vb_out[kn], vb_out[k], vb_in[k]))
        bm.faces.new((vf_in[kn], vb_in[kn], vb_in[k], vf_in[k]))
        bm.faces.new((vf_out[k], vb_out[k], vb_out[kn], vf_out[kn]))

    return finish_mesh(name, bm, mat)


def build_clock_enclosure_and_chamber(mats):
    # 1. Two-Step Projecting Clock-Base Cornice (Z = 30.76 to 31.18 m)
    add_hollow_rect_ring("Clock_BaseCornice_Step1", HW + 0.14, 2.10, 30.76, 30.94, mats["limestone"])
    add_hollow_rect_ring("Clock_BaseCornice_Step2", HW + 0.28, 2.10, 30.94, 31.18, mats["limestone"], outer_hw_top=HW + 0.23)

    # 2. Clock Chamber Concrete Floor Deck (Z = 31.26 - 31.40 m) with SW stairwell opening for shaft stairs
    bm_fl = bmesh.new()
    # Floor covers entire 4.24 x 4.24 m interior EXCEPT SW stairwell cutout (-2.05..-1.05, -2.05..-0.15)
    # Build cleanly as 2 non-overlapping rectangular slabs!
    add_box("ClockChamber_Floor_East", (0.55, 0.0, 31.33), (3.16, 4.26, 0.14), mats["concrete"])
    add_box("ClockChamber_Floor_NW", (-1.58, 1.00, 31.33), (1.10, 2.26, 0.14), mats["concrete"])
    # Safety-yellow stairwell guardrail around the SW stair opening on Clock Chamber floor
    add_rod("ClockChamber_StairGuard_Top1", (-1.04, -2.02, 32.45), (-1.04, -0.14, 32.45), 0.022, mats["safety_yellow"], segs=12)
    add_rod("ClockChamber_StairGuard_Mid1", (-1.04, -2.02, 31.92), (-1.04, -0.14, 31.92), 0.016, mats["safety_yellow"], segs=10)
    add_rod("ClockChamber_StairGuard_Top2", (-1.04, -0.14, 32.45), (-2.06, -0.14, 32.45), 0.022, mats["safety_yellow"], segs=12)
    for gp in ((-1.04, -2.02), (-1.04, -1.08), (-1.04, -0.14), (-2.04, -0.14)):
        add_rod(f"ClockChamber_StairPost_{gp[0]:.2f}_{gp[1]:.2f}", (gp[0], gp[1], 31.40), (gp[0], gp[1], 32.45), 0.022, mats["safety_yellow"], segs=12)

    # 3. Four Hollow Clock Chamber Walls with Proud Central Panels, Recessed Louvers, Cantilevered Hoods & Punched Dials
    clk_hw = 2.57          # Corner pilaster outer plane (total width 5.14 m)
    clk_panel_d = 2.615    # Proud central clock panel outer plane (+4.5 cm step, B16)
    clk_in = 2.10          # Inner Clock Chamber wall plane (4.20 x 4.20 m clear room)
    u_seam = 1.58          # Vertical reveal seam separating proud central clock panel from corner pilasters

    # Corner limestone pilasters split cleanly at Z=32.25 and Z=35.15 so recessed horizontal ashlar joints wrap ALL 4 faces continuously (B15)!
    corner_courses = [
        ("Low", Z_CLK_CORNICE_TOP, 32.238, clk_hw),
        ("RevLow", 32.238, 32.262, clk_hw - 0.028),
        ("Mid", 32.262, 35.138, clk_hw),
        ("RevHigh", 35.138, 35.162, clk_hw - 0.028),
        ("Top", 35.162, Z_CLK_WALL_TOP, clk_hw),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = f"{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
            for c_lbl, cz0, cz1, c_out in corner_courses:
                bm = bmesh.new()
                pts = [
                    (sx * u_seam, sy * c_out),
                    (sx * c_out, sy * c_out),
                    (sx * c_out, sy * u_seam),
                    (sx * clk_in, sy * u_seam),
                    (sx * clk_in, sy * clk_in),
                    (sx * u_seam, sy * clk_in),
                ]
                n = len(pts)
                vb = [bm.verts.new((x, y, cz0)) for x, y in pts]
                vt = [bm.verts.new((x, y, cz1)) for x, y in pts]
                bm.faces.new(list(reversed(vb)))
                bm.faces.new(vt)
                for i in range(n):
                    j = (i + 1) % n
                    bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
                c_mat = mats["limestone_frieze"] if "Rev" in c_lbl else mats["limestone"]
                finish_mesh(f"Clock_CornerPilaster_{tag}_{c_lbl}", bm, c_mat)

    for s in range(4):
        # Lower apron flanking the recessed intake louver (Z = 31.18 to 32.24 m)
        # Solid lower sill below louver (Z = 31.18 to 31.70 m)
        face_box(f"Clock_Apron_Low_S{s}", s, 0.0, (clk_hw + clk_in) * 0.5, 31.44, u_seam * 2.0, clk_hw - clk_in, 0.52, mats["limestone"])
        # Left & right cheeks flanking the recessed intake louver (Z = 31.70 to 32.10 m, louver span u = ±0.66 m)
        for sign_u in (-1, 1):
            face_box(
                f"Clock_Apron_Cheek_S{s}_{sign_u:+d}",
                s,
                sign_u * (0.66 + u_seam) * 0.5,
                (clk_hw + clk_in) * 0.5,
                31.90,
                u_seam - 0.66,
                clk_hw - clk_in,
                0.40,
                mats["limestone"],
            )
        # Upper apron lintel above louver (Z = 32.10 to 32.24 m)
        face_box(f"Clock_Apron_Top_S{s}", s, 0.0, (clk_hw + clk_in) * 0.5, 32.17, u_seam * 2.0, clk_hw - clk_in, 0.14, mats["limestone"])

        # Deeply recessed Dark Bronze Louvered Intake Grille + crisp recessed Indiana limestone frame border (ref2016_belfry_crop.png!)
        face_box(f"Clock_Louver_StoneBorderTop_S{s}", s, 0.0, clk_hw - 0.018, 32.125, 1.44, 0.04, 0.05, mats["limestone"], bevel=0.005)
        face_box(f"Clock_Louver_StoneBorderBot_S{s}", s, 0.0, clk_hw - 0.018, 31.675, 1.44, 0.04, 0.05, mats["limestone"], bevel=0.005)
        for sign_u in (-1, 1):
            face_box(f"Clock_Louver_StoneBorderSide_S{s}_{sign_u:+d}", s, sign_u * 0.69, clk_hw - 0.018, 31.90, 0.06, 0.04, 0.40, mats["limestone"], bevel=0.005)
        face_box(f"Clock_Louver_FrameTop_S{s}", s, 0.0, clk_hw - 0.08, 32.085, 1.32, 0.18, 0.03, mats["clock_black"])
        face_box(f"Clock_Louver_FrameBot_S{s}", s, 0.0, clk_hw - 0.08, 31.715, 1.32, 0.18, 0.03, mats["clock_black"])
        for sign_u in (-1, 1):
            face_box(f"Clock_Louver_FrameSide_S{s}_{sign_u:+d}", s, sign_u * 0.645, clk_hw - 0.08, 31.90, 0.03, 0.18, 0.37, mats["clock_black"])
        # 6 angled horizontal dark-bronze louver blades (tilted outward-downward for rain shedding)
        for bi in range(6):
            bz = 31.75 + bi * 0.06
            bm_bl = bmesh.new()
            # Cross-section in (d, z) tilted downward toward exterior (+d)
            bl_prof = [
                (clk_hw - 0.16, bz + 0.022),
                (clk_hw - 0.06, bz - 0.018),
                (clk_hw - 0.06, bz - 0.032),
                (clk_hw - 0.16, bz + 0.008),
            ]
            vl_b = [bm_bl.verts.new(face_pt(s, -0.63, d_b, z_b)) for d_b, z_b in bl_prof]
            vr_b = [bm_bl.verts.new(face_pt(s, 0.63, d_b, z_b)) for d_b, z_b in bl_prof]
            bm_bl.faces.new(list(reversed(vl_b)))
            bm_bl.faces.new(vr_b)
            for i_b in range(4):
                j_b = (i_b + 1) % 4
                bm_bl.faces.new((vl_b[i_b], vl_b[j_b], vr_b[j_b], vr_b[i_b]))
            finish_mesh(f"Clock_Louver_Blade_S{s}_{bi}", bm_bl, mats["clock_black"])
        # Interior galvanized steel intake plenum box inside Clock Chamber directly behind louver
        face_box(f"ClockChamber_IntakePlenum_S{s}", s, 0.0, clk_in - 0.12, 31.90, 1.36, 0.24, 0.44, mats["steel_galv"], bevel=0.006)

        # Cantilevered Sloped Limestone Uplight Wedge Hood directly below louver (B02, B06, B09, B15!)
        bm_hd = bmesh.new()
        hw_hd = 0.84  # 1.68 m wide
        # Side profile in (d, z): flat bottom at 31.34, thick front nose 31.34..31.46 at d=3.13, sloped wash back up to 31.68 at d=2.57
        prof = [(clk_hw - 0.02, 31.34), (clk_hw + 0.56, 31.34), (clk_hw + 0.56, 31.46), (clk_hw - 0.02, 31.68)]
        vl = [bm_hd.verts.new(face_pt(s, -hw_hd, d, z)) for d, z in prof]
        vr = [bm_hd.verts.new(face_pt(s, hw_hd, d, z)) for d, z in prof]
        bm_hd.faces.new(list(reversed(vl)))
        bm_hd.faces.new(vr)
        for i in range(4):
            j = (i + 1) % 4
            bm_hd.faces.new((vl[i], vl[j], vr[j], vr[i]))
        finish_mesh(f"Clock_Cantilevered_Hood_S{s}", bm_hd, mats["limestone"])
        # Linear architectural uplight bar tucked on top of the hood (visible in B06 evening photo)
        face_box(f"Clock_Hood_UplightHousing_S{s}", s, 0.0, clk_hw + 0.28, 31.58, 1.10, 0.08, 0.05, mats["dark_steel"])

        # Proud Central Limestone Clock Panel with CLEANLY PUNCHED CIRCULAR DIAL OPENING (Z = 32.26 to 35.14 m)
        # Note the 2 cm horizontal shadow reveal at Z=32.24..32.26 and Z=35.14..35.16!
        build_punched_clock_wall_panel(
            f"Clock_Punched_DialPanel_S{s}",
            s,
            u_seam - 0.015,  # leaves 1.5 cm crisp vertical reveal shadow gap on each side!
            32.26,
            35.14,
            clk_in,
            clk_panel_d,
            Z_CLK_DIAL_Z,
            1.02,
            mats["limestone"],
            segs=48,
        )
        # Backing shadow strip inside horizontal reveal joints (at d=clk_hw-0.02)
        face_box(f"Clock_RevealBack_Low_S{s}", s, 0.0, (clk_hw - 0.02 + clk_in) * 0.5, 32.25, u_seam * 2.0, clk_hw - 0.02 - clk_in, 0.022, mats["limestone_frieze"])
        face_box(f"Clock_RevealBack_High_S{s}", s, 0.0, (clk_hw - 0.02 + clk_in) * 0.5, 35.15, u_seam * 2.0, clk_hw - 0.02 - clk_in, 0.022, mats["limestone_frieze"])
        # Backing shadow strips closing the 1.5 cm vertical exterior reveal seams (ZERO interior corner light leaks!)
        for sign_u in (-1, 1):
            face_box(f"Clock_RevealBack_Vert_S{s}_{sign_u:+d}", s, sign_u * u_seam, (clk_hw - 0.03 + clk_in) * 0.5, 33.70, 0.06, clk_hw - 0.03 - clk_in, 2.94, mats["limestone_frieze"])
        # Painted CMU Interior Wall Liner around Clock Chamber with cleanly punched circular opening & dark interior bezel collar!
        build_punched_clock_wall_panel(
            f"ClockChamber_InteriorCMU_S{s}",
            s,
            clk_in,
            31.40,
            35.75,
            clk_in - 0.04,
            clk_in + 0.005,
            Z_CLK_DIAL_Z,
            1.04,
            mats["interior_cmu"],
            segs=48,
        )
        # Interior dark-bronze trim collar framing each backlit clock drum cleanly inside the Clock Chamber
        bm_ic = bmesh.new()
        for k in range(48):
            kn = (k + 1) % 48
            a0, a1 = 2 * math.pi * k / 48, 2 * math.pi * kn / 48
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            r0, r1 = 1.015, 1.075
            di0, di1 = clk_in - 0.055, clk_in + 0.02
            v0 = bm_ic.verts.new(face_pt(s, r1 * c0, di0, Z_CLK_DIAL_Z + r1 * s0))
            v1 = bm_ic.verts.new(face_pt(s, r1 * c1, di0, Z_CLK_DIAL_Z + r1 * s1))
            v2 = bm_ic.verts.new(face_pt(s, r0 * c1, di0, Z_CLK_DIAL_Z + r0 * s1))
            v3 = bm_ic.verts.new(face_pt(s, r0 * c0, di0, Z_CLK_DIAL_Z + r0 * s0))
            u0 = bm_ic.verts.new(face_pt(s, r1 * c0, di1, Z_CLK_DIAL_Z + r1 * s0))
            u1 = bm_ic.verts.new(face_pt(s, r1 * c1, di1, Z_CLK_DIAL_Z + r1 * s1))
            u2 = bm_ic.verts.new(face_pt(s, r0 * c1, di1, Z_CLK_DIAL_Z + r0 * s1))
            u3 = bm_ic.verts.new(face_pt(s, r0 * c0, di1, Z_CLK_DIAL_Z + r0 * s0))
            bm_ic.faces.new((v0, v1, v2, v3))
            bm_ic.faces.new((v0, u0, u1, v1))
            bm_ic.faces.new((v2, u2, u3, v3))
            bm_ic.faces.new((u3, u2, u1, u0))
        bmesh.ops.remove_doubles(bm_ic, verts=bm_ic.verts, dist=1e-5)
        finish_mesh(f"ClockChamber_InteriorDialCollar_S{s}", bm_ic, mats["dark_steel"], smooth=True)
        # Upper parapet fascia panel above dial (Z = 35.16 to 35.58 m)
        face_box(f"Clock_Parapet_Panel_S{s}", s, 0.0, (clk_hw + clk_in) * 0.5, 35.37, u_seam * 2.0 - 0.03, clk_hw - clk_in, 0.42, mats["limestone"])

        # --- AUTHENTIC PURDUE CLOCK FACE (B16 reference_clock.jpg) ---
        d_dial = clk_panel_d + 0.015  # 2.63 m
        # 1. Outer thick dark bronze/black circular bezel ring (r_out = 1.14 m, r_in = 1.01 m)
        bm_bz = bmesh.new()
        segs_c = 64
        for k in range(segs_c):
            kn = (k + 1) % segs_c
            a0, a1 = 2 * math.pi * k / segs_c, 2 * math.pi * kn / segs_c
            # 4 vertices at k, kn on inner/outer front/back
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            r0, r1 = 1.01, 1.14
            df0, df1 = clk_panel_d - 0.02, clk_panel_d + 0.068
            v_fo0 = bm_bz.verts.new(face_pt(s, r1 * c0, df1, Z_CLK_DIAL_Z + r1 * s0))
            v_fo1 = bm_bz.verts.new(face_pt(s, r1 * c1, df1, Z_CLK_DIAL_Z + r1 * s1))
            v_fi0 = bm_bz.verts.new(face_pt(s, r0 * c0, df1, Z_CLK_DIAL_Z + r0 * s0))
            v_fi1 = bm_bz.verts.new(face_pt(s, r0 * c1, df1, Z_CLK_DIAL_Z + r0 * s1))
            v_bo0 = bm_bz.verts.new(face_pt(s, r1 * c0, df0, Z_CLK_DIAL_Z + r1 * s0))
            v_bo1 = bm_bz.verts.new(face_pt(s, r1 * c1, df0, Z_CLK_DIAL_Z + r1 * s1))
            v_bi0 = bm_bz.verts.new(face_pt(s, r0 * c0, df0, Z_CLK_DIAL_Z + r0 * s0))
            v_bi1 = bm_bz.verts.new(face_pt(s, r0 * c1, df0, Z_CLK_DIAL_Z + r0 * s1))
            bm_bz.faces.new((v_fi0, v_fo0, v_fo1, v_fi1))
            bm_bz.faces.new((v_fo0, v_bo0, v_bo1, v_fo1))
            bm_bz.faces.new((v_fi1, v_bi1, v_bi0, v_fi0))
            bm_bz.faces.new((v_bi1, v_bo1, v_bo0, v_bi0))
        bmesh.ops.remove_doubles(bm_bz, verts=bm_bz.verts, dist=1e-5)
        finish_mesh(f"Clock_S{s}_OuterBezel", bm_bz, mats["clock_black"], smooth=True)

        # 2. Translucent Warm-Ivory Backlit Acrylic Dial Disk (visible from outside AND inside Clock Chamber!)
        bm_dk = bmesh.new()
        vf = [bm_dk.verts.new(face_pt(s, 1.03 * math.cos(2 * math.pi * k / 64), d_dial, Z_CLK_DIAL_Z + 1.03 * math.sin(2 * math.pi * k / 64))) for k in range(64)]
        vb = [bm_dk.verts.new(face_pt(s, 1.03 * math.cos(2 * math.pi * k / 64), d_dial - 0.03, Z_CLK_DIAL_Z + 1.03 * math.sin(2 * math.pi * k / 64))) for k in range(64)]
        bm_dk.faces.new(vf)
        bm_dk.faces.new(list(reversed(vb)))
        for k in range(64):
            kn = (k + 1) % 64
            bm_dk.faces.new((vf[k], vb[k], vb[kn], vf[kn]))
        finish_mesh(f"Clock_S{s}_BacklitIvoryDial", bm_dk, mats["clock_ivory"])

        # 3. Two Crisp Concentric Black Chapter Rings (r = 0.91 m and r = 0.56 m, matching B16)
        for ring_lbl, r_mid in (("Outer", 0.91), ("Inner", 0.56)):
            bm_rg = bmesh.new()
            r_a, r_b = r_mid - 0.008, r_mid + 0.008
            for k in range(72):
                kn = (k + 1) % 72
                a0, a1 = 2 * math.pi * k / 72, 2 * math.pi * kn / 72
                c0, s0 = math.cos(a0), math.sin(a0)
                c1, s1 = math.cos(a1), math.sin(a1)
                v0 = bm_rg.verts.new(face_pt(s, r_a * c0, d_dial + 0.010, Z_CLK_DIAL_Z + r_a * s0))
                v1 = bm_rg.verts.new(face_pt(s, r_b * c0, d_dial + 0.010, Z_CLK_DIAL_Z + r_b * s0))
                v2 = bm_rg.verts.new(face_pt(s, r_b * c1, d_dial + 0.010, Z_CLK_DIAL_Z + r_b * s1))
                v3 = bm_rg.verts.new(face_pt(s, r_a * c1, d_dial + 0.010, Z_CLK_DIAL_Z + r_a * s1))
                bm_rg.faces.new((v0, v1, v2, v3))
            bmesh.ops.remove_doubles(bm_rg, verts=bm_rg.verts, dist=1e-5)
            finish_mesh(f"Clock_S{s}_ChapterRing_{ring_lbl}", bm_rg, mats["clock_black"])

        # 4. 60 Crisp Square Black Minute Dots around Perimeter Track (r = 0.962 m, matching B16!)
        bm_dots = bmesh.new()
        ds = 0.014  # 2.8 cm square dot
        for k in range(60):
            ang = 2.0 * math.pi * k / 60.0
            ca, sa = math.cos(ang), math.sin(ang)
            pts_d = [(-ds, -ds), (ds, -ds), (ds, ds), (-ds, ds)]
            vf_d, vb_d = [], []
            for qx, qy in pts_d:
                # Rotate dot radially
                rx = qx * ca + (0.962 + qy) * sa
                ry = -qx * sa + (0.962 + qy) * ca
                vf_d.append(bm_dots.verts.new(face_pt(s, rx, d_dial + 0.012, Z_CLK_DIAL_Z + ry)))
                vb_d.append(bm_dots.verts.new(face_pt(s, rx, d_dial - 0.002, Z_CLK_DIAL_Z + ry)))
            bm_dots.faces.new(vf_d)
            bm_dots.faces.new(list(reversed(vb_d)))
            for i in range(4):
                j = (i + 1) % 4
                bm_dots.faces.new((vf_d[i], vb_d[i], vb_d[j], vf_d[j]))
        finish_mesh(f"Clock_S{s}_MinuteSquareDots", bm_dots, mats["clock_black"])

        # 5. 12 Bold Tall Radial Roman Numerals (using IIII per B16 & Purdue tradition!)
        # Positive ang_cw rotates clockwise in viewer plane (+vx = right, u = -vx)
        numerals = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
        for k, txt in enumerate(numerals):
            ang_cw = 2.0 * math.pi * k / 12.0
            build_roman_numeral_strokes(s, 0.0, d_dial, Z_CLK_DIAL_Z, txt, 0.57, 0.90, ang_cw, mats["clock_black"])

        # 6. Ornate Spade-Tipped Clock Hands set cleanly to 10:10 (Hour at -55 deg = up-left; Minute at +60 deg = up-right)
        build_spade_clock_hand(f"Clock_S{s}_HourHand", s, d_dial + 0.018, Z_CLK_DIAL_Z, math.radians(-55.0), True, mats["clock_black"])
        build_spade_clock_hand(f"Clock_S{s}_MinuteHand", s, d_dial + 0.044, Z_CLK_DIAL_Z, math.radians(60.0), False, mats["clock_black"])
        # Central bolted hub cap
        bm_hb = bmesh.new()
        bmesh.ops.create_cone(bm_hb, cap_ends=True, segments=32, radius1=0.088, radius2=0.082, depth=0.085)
        # Rotate cone axis Z -> outward normal of side s
        rot_out = Matrix.Rotation(s * math.pi / 2.0, 3, "Z") @ Matrix.Rotation(-math.pi / 2.0, 3, "X")
        bmesh.ops.rotate(bm_hb, cent=(0, 0, 0), matrix=rot_out, verts=bm_hb.verts)
        bmesh.ops.translate(bm_hb, vec=face_pt(s, 0.0, d_dial + 0.042, Z_CLK_DIAL_Z), verts=bm_hb.verts)
        finish_mesh(f"Clock_S{s}_CentralHub", bm_hb, mats["clock_black"], smooth=True)

        # --- INTERIOR CLOCK DRIVE MECHANISM BEHIND EACH PUNCHED DIAL ---
        # Horizontal galvanized steel mounting bridge spanning across interior of circular dial opening
        face_box(f"ClockChamber_DriveBridge_S{s}", s, 0.0, clk_in + 0.14, Z_CLK_DIAL_Z, 2.26, 0.08, 0.14, mats["steel_struct"])
        # Synchronized Electric Clock Gearbox & Drive Motor Housing
        face_box(f"ClockChamber_Gearbox_S{s}", s, 0.0, clk_in + 0.02, Z_CLK_DIAL_Z, 0.34, 0.24, 0.34, mats["dark_steel"], bevel=0.012)
        face_box(f"ClockChamber_MotorUnit_S{s}", s, 0.26, clk_in - 0.02, Z_CLK_DIAL_Z - 0.08, 0.22, 0.18, 0.18, mats["steel_galv"], bevel=0.01)
        # Brass drive shaft coupling gearbox straight into center of translucent dial
        add_rod(
            f"ClockChamber_DriveShaft_S{s}",
            face_pt(s, 0.0, clk_in + 0.10, Z_CLK_DIAL_Z),
            face_pt(s, 0.0, d_dial, Z_CLK_DIAL_Z),
            0.026,
            mats["plaque_brass"],
            segs=18,
        )
        # Perimeter warm LED backlighting diffuser ring inside each clock drum recess
        for bk in range(8):
            ba = 2.0 * math.pi * bk / 8.0
            bu = 0.94 * math.cos(ba)
            bz = Z_CLK_DIAL_Z + 0.94 * math.sin(ba)
            face_box(f"ClockChamber_BacklightLED_S{s}_{bk}", s, bu, clk_in + 0.24, bz, 0.16, 0.05, 0.05, mats["light_warm"])

    # 4. Stepped & 45°-Chamfered Clock-Box Upper Parapet Shoulder (Z = 35.58 to 35.95 m, matching B02, B09, B15!)
    # Slopes inward cleanly from ±2.57 m at Z=35.58 to ±2.38 m (belfry outer perimeter) at Z=35.95 m
    add_hollow_rect_ring("Clock_Parapet_SlopedShoulder", clk_hw, clk_in, Z_CLK_WALL_TOP, Z_BELFRY_DECK, mats["limestone"], outer_hw_top=2.38)

    # 5. Clock-Mechanism Chamber Interior Equipment, Workbench, Ship's Stair & Roof Hatch
    # Central Master Clock & Electronic Carillon Striker Relay Console
    add_box("ClockChamber_MasterConsole_Base", (0.15, 0.10, 31.95), (1.05, 0.72, 1.10), mats["dark_steel"], bevel=0.012)
    add_box("ClockChamber_MasterConsole_Desk", (0.15, 0.04, 32.56), (1.02, 0.60, 0.18), mats["steel_struct"], bevel=0.01)
    add_box("ClockChamber_MasterConsole_Screen", (0.15, -0.22, 32.66), (0.44, 0.04, 0.18), mats["led_amber"])
    for ki in range(6):
        add_box(f"ClockChamber_Console_LED_{ki}", (-0.28 + ki * 0.11, -0.25, 32.52), (0.03, 0.02, 0.03), mats["led_green"])
    # Vertical steel conduit mast rising from Master Console up to ceiling manifold feeding all 4 clocks & belfry strikers
    add_rod("ClockChamber_MainConduitMast", (0.15, 0.30, 32.50), (0.15, 0.30, 35.75), 0.045, mats["steel_galv"], segs=16)
    for s in range(4):
        add_rod(f"ClockChamber_ConduitBranch_S{s}", (0.15, 0.30, 34.95), face_pt(s, 0.0, clk_in - 0.05, 34.95), 0.022, mats["steel_galv"], segs=12)
        add_rod(f"ClockChamber_ConduitDrop_S{s}", face_pt(s, 0.0, clk_in - 0.05, 34.95), face_pt(s, 0.0, clk_in - 0.05, Z_CLK_DIAL_Z + 0.15), 0.022, mats["steel_galv"], segs=12)

    # Maintenance Workbench neatly positioned in SE corner, 100% clear of BOTH intake louver plenums AND the NE ship's ladder!
    add_box("ClockChamber_Workbench_Top", (1.46, -1.32, 32.28), (0.64, 1.08, 0.06), mats["wood"], bevel=0.008)
    for lx in (1.18, 1.74):
        for ly in (-1.80, -0.84):
            add_box(f"ClockChamber_BenchLeg_{lx:.2f}_{ly:.2f}", (lx, ly, 31.83), (0.05, 0.05, 0.86), mats["steel_struct"])
    add_box("ClockChamber_ToolCabinet", (1.46, -1.52, 31.80), (0.54, 0.54, 0.78), mats["safety_yellow"], bevel=0.01)

    # Industrial Steel Ship's Ladder rising from Clock Chamber floor (Z=31.40) to Belfry Roof Access Hatch well (Z=35.80) in NE quadrant
    p_l0 = Vector((1.25, 0.45, 31.40))
    p_l1 = Vector((1.25, 1.50, 35.78))
    p_h1 = Vector((1.25, 1.32, 35.65))  # Stops cleanly below closed belfry hatch lid (ZERO roof-hatch clipping!)
    for ox in (-0.30, 0.30):
        add_rod(f"ClockChamber_BelfryLadder_Rail_{ox:+.2f}", p_l0 + Vector((ox, 0, 0)), p_l1 + Vector((ox, 0, 0)), 0.024, mats["safety_yellow"], segs=12)
        add_rod(f"ClockChamber_BelfryLadder_Hand_{ox:+.2f}", p_l0 + Vector((ox, -0.22, 0.90)), p_h1 + Vector((ox, -0.22, 0.0)), 0.020, mats["safety_yellow"], segs=10)
    for ri in range(15):
        frac = (ri + 0.5) / 15.0
        rp = p_l0.lerp(p_l1, frac)
        add_box(f"ClockChamber_BelfryLadder_Rung_{ri}", rp, (0.60, 0.14, 0.028), mats["steel_galv"], bevel=0.004)

    # Concrete Belfry Floor / Clock Chamber Ceiling Slab (Z = 35.75 to 35.95 m) with NE roof-hatch cutout (x=0.80..1.70, y=0.95..1.85)
    # Build cleanly as 3 non-overlapping slabs so the hatch well is genuinely open!
    add_box("Belfry_DeckSlab_West", (-0.79, 0.0, 35.85), (3.18, 4.74, 0.20), mats["concrete"])
    add_box("Belfry_DeckSlab_SE", (1.58, -0.71, 35.85), (1.58, 3.32, 0.20), mats["concrete"])
    add_box("Belfry_DeckSlab_NEEdge", (2.04, 1.66, 35.85), (0.66, 1.42, 0.20), mats["concrete"])
    add_box("Belfry_DeckSlab_NorthStrip", (1.25, 2.11, 35.85), (0.94, 0.52, 0.20), mats["concrete"])

    # Clock Chamber High-Output Industrial Ceiling Strip Lights
    for lx in (-0.85, 0.35):
        add_box(f"ClockChamber_CeilLight_Housing_{lx:+.2f}", (lx, -0.25, 35.71), (0.16, 1.45, 0.06), mats["steel_galv"])
        add_box(f"ClockChamber_CeilLight_Lens_{lx:+.2f}", (lx, -0.25, 35.67), (0.12, 1.38, 0.03), mats["led_utility"])


# ---------------------------------------------------------------------------
# ZONE D: True 8-Pier Open-Corner Arched Carillon Belfry + 4 Historic Bronze Bells
# ---------------------------------------------------------------------------
def build_historic_bell(name, center_xyz, scale, mat_bronze, mat_steel, mat_gold, z_frame):
    """Build an authentic cast-bronze Heavilon Hall bell with cast shoulder bands, hollow mouth, clapper, yoke & solenoid striker (B12)."""
    cx, cy, cz = center_xyz
    # Profile (radius, z_offset from bell crown) with exterior contour + inner hollow cavity + 3 raised inscription shoulder rings
    profile = [
        (0.00, 0.04),
        (0.16, 0.02),
        (0.22, -0.05),
        (0.24, -0.10),  # raised shoulder ring 1
        (0.225, -0.12),
        (0.245, -0.16), # raised inscription band top
        (0.245, -0.24), # inscription band
        (0.255, -0.26), # raised shoulder ring 2
        (0.248, -0.29),
        (0.29, -0.44),  # concave waist
        (0.37, -0.62),
        (0.47, -0.77),  # flared sound bow
        (0.54, -0.86),  # lip outer
        (0.535, -0.92), # lip bottom outer
        (0.47, -0.92),  # lip bottom inner
        (0.40, -0.80),  # hollow inner cavity rising up
        (0.30, -0.62),
        (0.21, -0.42),
        (0.16, -0.22),
        (0.12, -0.09),
        (0.00, -0.07),
    ]
    segs = 64
    bm = bmesh.new()
    rings = []
    for rad, zz in profile:
        if rad < 1e-4:
            v = bm.verts.new((cx, cy, cz + zz * scale))
            rings.append([v])
        else:
            ring = [
                bm.verts.new((
                    cx + rad * scale * math.cos(2.0 * math.pi * k / segs),
                    cy + rad * scale * math.sin(2.0 * math.pi * k / segs),
                    cz + zz * scale,
                ))
                for k in range(segs)
            ]
            rings.append(ring)

    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        if len(r0) == 1 and len(r1) > 1:
            for k in range(segs):
                bm.faces.new((r0[0], r1[k], r1[(k + 1) % segs]))
        elif len(r0) > 1 and len(r1) == 1:
            for k in range(segs):
                bm.faces.new((r0[k], r0[(k + 1) % segs], r1[0]))
        elif len(r0) > 1 and len(r1) > 1:
            for k in range(segs):
                kn = (k + 1) % segs
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))

    finish_mesh(name, bm, mat_bronze, smooth=True)

    # Heavy dark-steel box yoke / U-clamp mounting head & vertical hanger up to gold bell frame (B12)
    add_box(f"{name}_YokeHead", (cx, cy, cz + 0.14 * scale), (0.34 * scale, 0.26 * scale, 0.22 * scale), mat_steel, bevel=0.01)
    add_box(f"{name}_HangerPost", (cx, cy, (cz + 0.24 * scale + z_frame) * 0.5), (0.14 * scale, 0.14 * scale, max(0.08, z_frame - (cz + 0.24 * scale))), mat_steel, bevel=0.006)
    # Bolted bracket flange at overhead beam
    add_box(f"{name}_BeamBracket", (cx, cy, z_frame - 0.04), (0.28, 0.28, 0.08), mat_steel, bevel=0.006)

    # Internal Swinging Bronze Clapper (rod + heavy spherical striker ball + flight pin, visibly protruding at mouth in B12!)
    z_ball = cz - 0.86 * scale
    add_rod(f"{name}_ClapperStem", (cx, cy, cz - 0.08 * scale), (cx, cy, z_ball), 0.026 * scale, mat_bronze, segs=16)
    bm_sp = bmesh.new()
    bmesh.ops.create_uvsphere(bm_sp, u_segments=20, v_segments=14, radius=0.095 * scale)
    bmesh.ops.translate(bm_sp, vec=(cx, cy, z_ball), verts=bm_sp.verts)
    finish_mesh(f"{name}_ClapperBall", bm_sp, mat_bronze, smooth=True)
    add_rod(f"{name}_ClapperPin", (cx, cy, z_ball - 0.08 * scale), (cx, cy, z_ball - 0.16 * scale), 0.018 * scale, mat_bronze, segs=12)

    # Compact Electromagnetic Solenoid Hammer Striker mounted on a solid vertical bracket strut from the overhead bell frame (ZERO floating parts!)
    sx_dir = -1 if cx > 0 else 1
    st_x = cx + sx_dir * 0.56 * scale
    st_z = cz - 0.64 * scale
    add_box(f"{name}_StrikerMountArm", (st_x, cy, (st_z + z_frame) * 0.5), (0.045, 0.045, max(0.10, z_frame - st_z)), mat_steel)
    add_box(f"{name}_StrikerTopClamp", ((cx + st_x) * 0.5, cy, z_frame - 0.05), (abs(st_x - cx) + 0.08, 0.08, 0.05), mat_steel)
    add_box(f"{name}_SolenoidStriker", (st_x, cy, st_z), (0.13 * scale, 0.11 * scale, 0.17 * scale), mat_steel, bevel=0.008)
    add_rod(f"{name}_StrikerArm", (st_x - sx_dir * 0.04 * scale, cy, st_z - 0.04 * scale), (cx + sx_dir * 0.50 * scale, cy, cz - 0.80 * scale), 0.015 * scale, mat_gold, segs=12)


def build_belfry_and_roof(mats):
    bf_hw = 2.38     # Outer perimeter of belfry upper arch entablature & mid-height cantilevered tie ring
    arch_hw = 1.03   # Clear semicircular arch half-span (2.06 m open arch!)
    pier_outer_u = 1.58  # Aligned vertically with clock box vertical cladding seam!
    pier_w = pier_outer_u - arch_hw  # 0.55 m
    pier_u_mid = (arch_hw + pier_outer_u) * 0.5  # 1.305 m
    pier_depth = 0.52
    pier_d_mid = bf_hw - pier_depth * 0.5  # 2.12 m

    # 1. Waterproof Belfry Deck Curb & Low-Profile NE Roof Access Hatch (NO exterior-visible perimeter rail -> pure open belfry silhouette per B09/B15!)
    add_box("Belfry_Hatch_Curb", (1.25, 1.40, Z_BELFRY_DECK + 0.06), (0.96, 0.96, 0.12), mats["steel_galv"], bevel=0.008)
    add_box("Belfry_Hatch_Lid", (1.25, 1.40, Z_BELFRY_DECK + 0.135), (1.00, 1.00, 0.035), mats["steel_galv"], bevel=0.006)
    # Compact interior hatch safety grab-rail tucked strictly around the NE hatch curb (invisible from exterior obliques)
    for hx, hy in ((0.78, 0.94), (0.78, 1.86), (1.72, 0.94)):
        add_rod(f"Belfry_Hatch_GrabPost_{hx:.2f}_{hy:.2f}", (hx, hy, Z_BELFRY_DECK), (hx, hy, Z_BELFRY_DECK + 0.38), 0.015, mats["steel_struct"], segs=10)
    add_rod("Belfry_Hatch_GrabTop1", (0.78, 0.94, Z_BELFRY_DECK + 0.38), (0.78, 1.86, Z_BELFRY_DECK + 0.38), 0.015, mats["steel_struct"], segs=10)
    add_rod("Belfry_Hatch_GrabTop2", (0.78, 0.94, Z_BELFRY_DECK + 0.38), (1.72, 0.94, Z_BELFRY_DECK + 0.38), 0.015, mats["steel_struct"], segs=10)
    # Subtle low stone waterproof curb tucked strictly below parapet sightline
    add_hollow_rect_ring("Belfry_Deck_InnerCurb", 1.84, 1.66, Z_BELFRY_DECK, Z_BELFRY_DECK + 0.14, mats["limestone"])

    # 2. TRUE 8-PIER OPEN-CORNER LIMESTONE BELFRY (2 piers per face flanking arch, OPEN corners! ZERO Z-fighting with mid-tie ring!)
    z_cap_bot = Z_BELFRY_ARCH_SPRING - 0.25  # 39.60 m
    for s in range(4):
        for side_u in (-1, 1):
            u_c = side_u * pier_u_mid
            tag = f"S{s}_{'R' if side_u > 0 else 'L'}"
            # Molded pier base plinth
            face_box(f"Belfry_Pier_Plinth_{tag}", s, u_c, pier_d_mid, Z_BELFRY_DECK + 0.11, pier_w + 0.07, pier_depth + 0.07, 0.22, mats["limestone"], bevel=0.008)
            # Lower pier shaft stopping cleanly at underside of mid-height tie ring (ZERO coplanar overlap!)
            face_box(f"Belfry_Pier_ShaftLow_{tag}", s, u_c, pier_d_mid, (36.17 + Z_BELFRY_TIE_BOT) * 0.5, pier_w, pier_depth, Z_BELFRY_TIE_BOT - 36.17, mats["limestone"], bevel=0.008)
            # Upper pier shaft starting cleanly at top of mid-height tie ring up to capital (ZERO coplanar overlap!)
            face_box(f"Belfry_Pier_ShaftHigh_{tag}", s, u_c, pier_d_mid, (Z_BELFRY_TIE_TOP + z_cap_bot) * 0.5, pier_w, pier_depth, z_cap_bot - Z_BELFRY_TIE_TOP, mats["limestone"], bevel=0.008)
            # 2-Step overhanging rectangular capital right below the arch spring line (matching B15 ref2016_belfry_crop.png!)
            face_box(f"Belfry_Pier_CapLow_{tag}", s, u_c, pier_d_mid, z_cap_bot + 0.06, pier_w + 0.08, pier_depth + 0.08, 0.12, mats["limestone"], bevel=0.008)
            face_box(f"Belfry_Pier_CapHigh_{tag}", s, u_c, pier_d_mid, z_cap_bot + 0.185, pier_w + 0.14, pier_depth + 0.14, 0.13, mats["limestone"], bevel=0.008)
            # Heavy dark-steel anchor bearing plate bolted to the inner pier face carrying the gold steel bell H-frame!
            face_box(f"Belfry_SteelBearingPlate_{tag}", s, u_c, 1.86, (Z_BELFRY_TIE_BOT + Z_BELFRY_TIE_TOP) * 0.5, 0.44, 0.04, 0.30, mats["dark_steel"], bevel=0.006)

    # 3. Continuous Cantilevered Mid-Height Horizontal Limestone Tie-Ring (Z = 38.70 to 39.04 m)
    add_hollow_rect_ring("Belfry_MidHeight_CantileverRing", bf_hw, bf_hw - 0.46, Z_BELFRY_TIE_BOT, Z_BELFRY_TIE_TOP, mats["limestone"])

    # 4. Overhanging Semicircular Arch Entablature (Z = 39.85 to 41.50 m, cantilevers cleanly over open corners!)
    entab_depth = 0.52
    entab_d_mid = bf_hw - entab_depth * 0.5
    z_arch_crown_bf = Z_BELFRY_ARCH_SPRING + arch_hw
    for s in range(4):
        add_face_arch(
            f"Belfry_UpperArch_Spandrel_S{s}",
            s,
            entab_d_mid,
            pier_outer_u * 2.0 - 0.02,
            arch_hw * 2.0,
            Z_BELFRY_ARCH_SPRING,
            Z_BELFRY_ENTAB_TOP,
            entab_depth,
            mats["limestone"],
            segs=36,
        )
        face_box(f"Belfry_UpperArch_CenterJoint_S{s}", s, 0.0, bf_hw - 0.005, (z_arch_crown_bf + Z_BELFRY_ENTAB_TOP) * 0.5, 0.016, 0.016, Z_BELFRY_ENTAB_TOP - z_arch_crown_bf, mats["limestone_frieze"])

    # 4 Overhanging Solid Corner Entablature Blocks
    for sx in (-1, 1):
        for sy in (-1, 1):
            tag = f"{'E' if sx > 0 else 'W'}{'N' if sy > 0 else 'S'}"
            bm_ec = bmesh.new()
            c_in = bf_hw - entab_depth  # 1.86 m
            pts = [
                (sx * pier_outer_u, sy * bf_hw),
                (sx * bf_hw, sy * bf_hw),
                (sx * bf_hw, sy * pier_outer_u),
                (sx * c_in, sy * pier_outer_u),
                (sx * c_in, sy * c_in),
                (sx * pier_outer_u, sy * c_in),
            ]
            n = len(pts)
            vb = [bm_ec.verts.new((x, y, Z_BELFRY_ARCH_SPRING)) for x, y in pts]
            vt = [bm_ec.verts.new((x, y, Z_BELFRY_ENTAB_TOP)) for x, y in pts]
            bm_ec.faces.new(list(reversed(vb)))
            bm_ec.faces.new(vt)
            for i in range(n):
                j = (i + 1) % n
                bm_ec.faces.new((vb[i], vb[j], vt[j], vt[i]))
            finish_mesh(f"Belfry_CornerEntab_Overhang_{tag}", bm_ec, mats["limestone"])

    # 5. Warm Gold/Brass-Painted Structural Steel Bell H-Frame TUCKED CLEANLY INSIDE THE HORIZONTAL STONE TIE-RING! (B12, B09)
    # ZERO floating/protruding beam ends: continuous gold perimeter ring bolted to the 8 inner pier bearing plates + welded inner H-grid!
    z_bframe = (Z_BELFRY_TIE_BOT + Z_BELFRY_TIE_TOP) * 0.5  # 38.87 m (flush inside the mid-height stone tie-ring!)
    add_hollow_rect_ring("Belfry_GoldPerimeterBeamRing", 1.91, 1.73, z_bframe - 0.11, z_bframe + 0.11, mats["belfry_gold_beam"])
    for by in (-0.55, 0.55):
        add_i_beam(f"Belfry_GoldMainBeam_Y{by:+.2f}", (-1.78, by, z_bframe), (1.78, by, z_bframe), 0.20, 0.14, 0.018, mats["belfry_gold_beam"])
    for bx in (-0.55, 0.55):
        add_i_beam(f"Belfry_GoldCrossBeam_X{bx:+.2f}", (bx, -1.78, z_bframe + 0.01), (bx, 1.78, z_bframe + 0.01), 0.18, 0.13, 0.016, mats["belfry_gold_beam"])

    # 6. Four Unequal Historic 1895 Heavilon Hall Cast-Bronze Bells Hung Directly Below the Gold H-Frame (B12, B02, B09)
    bells_spec = [
        ("Heavilon_Bell_1_1200lb", (-0.55, -0.55, 37.64), 1.00),
        ("Heavilon_Bell_2_600lb",  (0.55,   0.55, 37.94), 0.80),
        ("Heavilon_Bell_3_300lb",  (-0.55,  0.55, 38.20), 0.64),
        ("Heavilon_Bell_4_200lb",  (0.55,  -0.55, 38.40), 0.54),
    ]
    for b_name, b_pos, b_scale in bells_spec:
        build_historic_bell(b_name, b_pos, b_scale, mats["bell_bronze"], mats["dark_steel"], mats["belfry_gold_beam"], z_bframe)

    # 7. Multi-Step Overhanging Upper Limestone Roof Cornice (Z = 41.50 to 42.15 m, hollow interior!)
    add_hollow_rect_ring("Roof_Cornice_Step1", 2.52, 1.86, 41.50, 41.70, mats["limestone"])
    add_hollow_rect_ring("Roof_Cornice_Step2", 2.74, 1.92, 41.70, 41.92, mats["limestone"])
    add_hollow_rect_ring("Roof_Cornice_Step3", 2.96, 2.00, 41.92, Z_ROOF_CORNICE_TOP, mats["limestone"], outer_hw_top=2.88)

    # 8. Steep Pyramidal Standing-Seam Dark Reddish-Brown Metal Roof (~60.6 deg pitch, ~0.82x belfry height! B02, B09, B15)
    a_out = 2.86
    a_in = 2.66
    z_eave = Z_ROOF_CORNICE_TOP
    z_apex = Z_ROOF_APEX

    # Exterior roof shell (4 crisp steep pyramidal slopes)
    bm_rf = bmesh.new()
    v_eb = [bm_rf.verts.new((-a_out, -a_out, z_eave)), bm_rf.verts.new((a_out, -a_out, z_eave)),
            bm_rf.verts.new((a_out, a_out, z_eave)), bm_rf.verts.new((-a_out, a_out, z_eave))]
    v_ea = bm_rf.verts.new((0.0, 0.0, z_apex))
    for i in range(4):
        bm_rf.faces.new((v_eb[i], v_eb[(i + 1) % 4], v_ea))
    finish_mesh("Roof_Pyramid_Exterior_Metal", bm_rf, mats["roof_metal"])

    # Interior warm reddish-brown roof decking underside (visibly glimpsed through arches in B09 commons_belfry_crop.png!)
    bm_ri = bmesh.new()
    v_ib = [bm_ri.verts.new((-a_in, -a_in, z_eave - 0.10)), bm_ri.verts.new((a_in, -a_in, z_eave - 0.10)),
            bm_ri.verts.new((a_in, a_in, z_eave - 0.10)), bm_ri.verts.new((-a_in, a_in, z_eave - 0.10))]
    v_ia = bm_ri.verts.new((0.0, 0.0, z_apex - 0.25))
    for i in range(4):
        bm_ri.faces.new((v_ib[(i + 1) % 4], v_ib[i], v_ia))
    finish_mesh("Roof_Pyramid_Interior_Deck", bm_ri, mats["roof_interior"])

    # Visible Interior Structural Steel Roof Framing (4 Hip Rafters + 8 Slope Rafters + Purlin Ring + Sealed Dark Iron Apex Cap!)
    z_apex_cap = 46.38  # Strictly inside interior roof cone (half_w_in=0.32 m, half_w_ext=0.47 m) -> ZERO exterior poke & ZERO interior leak!
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_i_beam(f"Roof_Int_HipRafter_{sx:+d}_{sy:+d}", (sx * 2.52, sy * 2.52, z_eave - 0.20), (0.0, 0.0, z_apex_cap + 0.08), 0.18, 0.12, 0.016, mats["steel_struct"])
    for s in range(4):
        for ru in (-0.90, 0.90):
            add_i_beam(f"Roof_Int_SlopeRafter_S{s}_{ru:+.2f}", face_pt(s, ru, 2.52, z_eave - 0.20), face_pt(s, ru * 0.14, 0.24, z_apex_cap + 0.02), 0.12, 0.08, 0.012, mats["steel_struct"])
        # Horizontal tie-purlin halfway up roof interior
        add_i_beam(f"Roof_Int_Purlin_S{s}", face_pt(s, -1.42, 1.42, 44.35), face_pt(s, 1.42, 1.42, 44.35), 0.12, 0.08, 0.012, mats["steel_struct"])
        # Warm architectural belfry uplight tucked behind upper cornice illuminating bells & roof vault
        face_box(f"Belfry_Uplight_Housing_S{s}", s, 0.0, 1.98, 41.58, 0.56, 0.12, 0.08, mats["dark_steel"])
        face_box(f"Belfry_Uplight_Lens_S{s}", s, 0.0, 1.98, 41.63, 0.48, 0.08, 0.02, mats["light_warm"])
    # Opaque matte dark-iron apex compression ring & closure cap plate cleanly sealed inside the interior roof cone!
    add_cyl("Roof_Int_ApexRing", (0.0, 0.0, z_apex_cap + 0.08), 0.24, 0.19, 0.18, mats["apex_iron"], segs=32)
    add_cyl("Roof_Int_ApexCapPlate", (0.0, 0.0, z_apex_cap), 0.28, 0.28, 0.05, mats["apex_iron"], segs=32)

    # Pale Cream/Silver Roof Eave Flashing, 4 Hip Ridge Caps & EXACTLY 5 Raised Standing Seams per Face (6 Equal Bays! B02, B09, B15)
    add_hollow_rect_ring("Roof_Eave_Flashing", a_out + 0.03, a_out - 0.08, z_eave - 0.02, z_eave + 0.09, mats["roof_trim"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_rod(f"Roof_Hip_Cap_{sx:+d}_{sy:+d}", (sx * (a_out + 0.01), sy * (a_out + 0.01), z_eave + 0.04), (0.0, 0.0, z_apex + 0.02), 0.042, mats["roof_trim"], segs=12)
    for s in range(4):
        for k in range(1, 6):
            frac = -1.0 + 2.0 * k / 6.0
            u_eave = frac * a_out
            add_rod(
                f"Roof_StandingSeam_S{s}_{k}",
                face_pt(s, u_eave, a_out + 0.01, z_eave + 0.04),
                face_pt(s, 0.0, 0.0, z_apex + 0.01),
                0.028,
                mats["roof_trim"],
                segs=8,
            )
        t_hl = 0.52
        z_hl = z_eave + t_hl * (z_apex - z_eave)
        a_hl = a_out * (1.0 - t_hl)
        add_rod(f"Roof_HorizontalLockSeam_S{s}", face_pt(s, -a_hl, a_hl + 0.015, z_hl), face_pt(s, a_hl, a_hl + 0.015, z_hl), 0.012, mats["roof_trim"], segs=8)

    # 9. Sculptural Flared Concave Pyramidal Finial Skirt (open-bottom hollow shell hugging exterior apex -> NEVER pokes inside!)
    bm_fn = bmesh.new()
    fn_levels = [
        (46.60, 0.375),
        (46.86, 0.265),
        (47.12, 0.175),
        (47.34, 0.105),
        (Z_FINIAL_SKIRT_TOP, 0.066),
    ]
    fn_rings = []
    for fz, fw in fn_levels:
        fn_rings.append([
            bm_fn.verts.new((-fw, -fw, fz)),
            bm_fn.verts.new((fw, -fw, fz)),
            bm_fn.verts.new((fw, fw, fz)),
            bm_fn.verts.new((-fw, fw, fz)),
        ])
    for j in range(len(fn_rings) - 1):
        r0, r1 = fn_rings[j], fn_rings[j + 1]
        for i in range(4):
            ni = (i + 1) % 4
            bm_fn.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm_fn.faces.new(fn_rings[-1])
    finish_mesh("Finial_Flared_Skirt", bm_fn, mats["roof_trim"])

    # Slender stepped spire mast with EXACTLY 4 crisp turned ring collars (ref2016_belfry_crop.png) reaching exact 48.768 m!
    add_cyl("Finial_Mast_Lower", (0.0, 0.0, (Z_FINIAL_SKIRT_TOP + 48.24) * 0.5), 0.055, 0.036, 48.24 - Z_FINIAL_SKIRT_TOP, mats["roof_trim"], segs=24)
    add_cyl("Finial_Mast_Upper", (0.0, 0.0, (48.24 + H_TOTAL) * 0.5), 0.032, 0.008, H_TOTAL - 48.24, mats["roof_trim"], segs=24)
    for ri, rz in enumerate((47.62, 47.78, 47.94, 48.10)):
        rad_c = 0.086 - ri * 0.008
        add_cyl(f"Finial_Collar_Ring_{ri+1}", (0.0, 0.0, rz), rad_c, rad_c * 0.92, 0.040, mats["roof_trim"], segs=28)


# ---------------------------------------------------------------------------
# Assemble, Rotate to Verified GIS Orientation, Parent to AssetRoot & Save
# ---------------------------------------------------------------------------
def main():
    mats = make_materials()
    build_ground_pavilion(mats)
    build_brick_shaft(mats)
    build_shaft_interior(mats)
    build_clock_enclosure_and_chamber(mats)
    build_belfry_and_roof(mats)

    bpy.context.view_layer.update()

    # Apply exact verified GIS rotation (39.360982 deg east-CCW) centered at (0, 0, Z)
    # and parent cleanly to AssetRoot_bell_tower (at identity 0,0,0)
    for ob in list(asset.all_objects):
        if ob is asset_root:
            continue
        ob.matrix_world = ROT_Z @ ob.matrix_world
        ob.parent = asset_root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob["asset_id"] = "bell_tower"

    # Preserve canonical manifest/asset collection metadata
    asset["source_status"] = (
        "Second-pass exterior and complete walkable interior reconstruction; "
        "Purdue GIS FID 290, 2018 3DEP LiDAR, multi-angle photography (B01-B19)."
    )
    asset["height_m"] = H_TOTAL
    asset["official_feature"] = "BELL / FID 290"
    asset["orientation_degrees"] = ANGLE_DEG
    asset["plan_width_m"] = W
    asset["placement_origin_xy_m"] = list(PLACEMENT_ORIGIN_XY)
    asset["coordinate_frame"] = "local; master placement marker supplies XY origin"

    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # Print verification summary
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_cnt = 0
    for o in asset.all_objects:
        if o.type in {"MESH", "CURVE", "FONT"}:
            if o.type == "MESH":
                mesh_cnt += 1
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
    summary = {
        "saved_blend": str(OUT_BLEND),
        "collection": asset.name,
        "total_objects": len(asset.all_objects),
        "mesh_objects": mesh_cnt,
        "bounds_min": [round(x, 4) for x in mn],
        "bounds_max": [round(x, 4) for x in mx],
        "size_m": [round(x, 4) for x in (mx - mn)],
    }
    print("BUILD_SUMMARY:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
