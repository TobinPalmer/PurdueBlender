"""Second-pass Class of 1950 Lecture Hall (CL50) builder (Exterior + Complete Walkable Interior).

Run from the repository root with:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_class_of_1950_second_pass.py < /dev/null

Writes:
  modular/buildings/class_of_1950.blend (collection Asset_class_of_1950, scene Building_class_of_1950)

Grounded in:
  - Purdue GIS FID 230 exact 29-vertex polygon (X=[-30.310, 12.991], Y=[-18.351, 18.975], 43.30 x 37.33 m)
  - 2018 Indiana 3DEP LiDAR (main flat roof 10.174 m median -> parapet 10.96 m; lower NW/NE wings 5.194 m -> parapet 5.60 m)
  - 2023 Esri/Indiana GIO aerial + Purdue Libraries & Slideshare exterior/interior photos (CL50-S1..S12)
  - 2024 Purdue Road School official CL50 floor plan (CL50 224 + rooms 102, 108, 113, 115, 121, 125, 129, 1U01, restrooms, stairs)
  - Purdue e-Archives PPBUC2501 ('1992' inset carved limestone time-capsule stone on SW brick column)
"""

import math
import json
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = ROOT / "modular" / "buildings" / "class_of_1950.blend"

PLACEMENT_ORIGIN_XY = (-107.69000244140625, -116.9949951171875)

# Exact GIS FID 230 Local Geometry Constants (meters, X=east, Y=north, Z=up)
X_WEST = -30.310
X_EAST = 12.991
XC = -8.660            # Exact E-W symmetry axis
Y_STEP_N = 9.550       # North step-in line (wings step inward 0.61 m)
X_WEST_N = -29.650
X_EAST_N = 12.390
Y_NORTH = 18.930

# Lower 1-story NW & NE corner wing X boundaries (matching aerial_cl50_crop.png & LiDAR p05=5.19 m)
X_NAVE_W = -21.20
X_NAVE_E = 3.88
Y_NAVE_N = 16.55       # Tall central auditorium north wall
X_CONN_W = -12.60      # North center Peirce-connector bridge volume
X_CONN_E = -4.72

# Curved South Memorial Mall Arc (exact match to GIS vertices 9..28)
YC_ARC = 29.760
R_OUTER = 48.110       # Outer GIS south curve (reaches Y=-18.35 at XC)
R_COL = 47.450         # Centerline of the 8 massive cylindrical brick columns
R_GLASS = 46.720       # Level 2 curved reflective curtain-wall glass plane
R_L1_WALL = 43.350     # Recessed Level 1 curved brick wall behind covered colonnade

# Exact 8 cylindrical brick column angles (deg, 0=South, -=West, +=East):
# Narrow 1-pane SW end bay + 5 wide 4-pane central bays + narrow 1-pane SE end bay (CL50-S1, CL50-S2, CL50-S10)
COL_ANGLES_DEG = [-26.15, -21.85, -13.11, -4.37, 4.37, 13.11, 21.85, 26.15]

# Vertical Elevations (meters, aligned to 2018 3DEP LiDAR p50=10.174 m & p05=5.194 m!)
Z_GROUND = 0.00
Z_L1_FL = 0.06
Z_L1_CEIL = 3.65
Z_L2_SLAB_BOT = 4.05
Z_L2_FL = 4.25
Z_LOW_ROOF = 5.15
Z_LOW_PARAPET = 5.52
Z_LOW_COPING = 5.60

Z_SPANDREL_BOT = 3.65
Z_SPANDREL_TOP = 4.62
Z_TRANSOM = 5.95
Z_GLASS_TOP = 8.88
Z_L2_CEIL = 8.92
Z_CORNICE_TOP = 9.48
Z_MAIN_ROOF = 10.18
Z_MAIN_PARAPET = 10.88
Z_MAIN_COPING = 10.96


def arc_pt(deg, radius, z=0.0):
    rad = math.radians(deg)
    return Vector((XC + radius * math.sin(rad), YC_ARC - radius * math.cos(rad), z))


def arc_y_at_x(x, radius):
    dx = x - XC
    return YC_ARC - math.sqrt(max(1.0, radius * radius - dx * dx))


# ---------------------------------------------------------------------------
# Scene Initialization
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Building_class_of_1950"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset = bpy.data.collections.new("Asset_class_of_1950")
scene.collection.children.link(asset)
asset.instance_offset = (0.0, 0.0, 0.0)

asset_root = bpy.data.objects.new("AssetRoot_class_of_1950", None)
asset_root.empty_display_type = "PLAIN_AXES"
asset_root.empty_display_size = 1.0
asset_root.location = (0.0, 0.0, 0.0)
asset.objects.link(asset_root)


# ---------------------------------------------------------------------------
# Procedural PBR Materials (100% Portable, Zero External Files, Native Lighting)
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    return m, nt, bs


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

    # 1. CL50 Wire-Cut Purdue Red-Brown Brick (matched to earchives_2690_sw_column_1992.jpg & CL50-S1)
    m, nt, bs = _new_mat("CL50_Purdue_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    s_add = nt.nodes.new("ShaderNodeMath")
    s_add.operation = "ADD"
    nt.links.new(sep.outputs["X"], s_add.inputs[0])
    nt.links.new(sep.outputs["Y"], s_add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(s_add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    bt1 = nt.nodes.new("ShaderNodeTexBrick")
    bt1.offset = 0.5
    bt1.inputs["Scale"].default_value = 1.0
    bt1.inputs["Brick Width"].default_value = 0.215
    bt1.inputs["Row Height"].default_value = 0.068
    bt1.inputs["Mortar Size"].default_value = 0.008
    bt1.inputs["Mortar Smooth"].default_value = 0.15
    bt1.inputs["Bias"].default_value = -0.10
    bt1.inputs["Color1"].default_value = (0.21, 0.040, 0.017, 1.0)
    bt1.inputs["Color2"].default_value = (0.082, 0.017, 0.008, 1.0)
    bt1.inputs["Mortar"].default_value = (0.23, 0.20, 0.17, 1.0)
    nt.links.new(comb.outputs[0], bt1.inputs["Vector"])

    bt2 = nt.nodes.new("ShaderNodeTexBrick")
    bt2.offset = 0.5
    bt2.inputs["Scale"].default_value = 1.0
    bt2.inputs["Brick Width"].default_value = 0.215
    bt2.inputs["Row Height"].default_value = 0.068
    bt2.inputs["Mortar Size"].default_value = 0.008
    bt2.inputs["Mortar Smooth"].default_value = 0.15
    bt2.inputs["Color1"].default_value = (0.028, 0.015, 0.011, 1.0)
    bt2.inputs["Color2"].default_value = (0.19, 0.036, 0.014, 1.0)
    bt2.inputs["Mortar"].default_value = (0.23, 0.20, 0.17, 1.0)
    nt.links.new(comb.outputs[0], bt2.inputs["Vector"])

    nv = nt.nodes.new("ShaderNodeTexNoise")
    nv.inputs["Scale"].default_value = 7.5
    nv.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], nv.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.50
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.65
    rmp.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    nt.links.new(nv.outputs["Fac"], rmp.inputs["Fac"])
    c_br = _mix_rgba(nt, rmp.outputs["Color"], bt1.outputs["Color"], bt2.outputs["Color"])
    nt.links.new(c_br, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.78

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.48
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(bt1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.32, 0.10, 0.06, 1.0)
    mats["brick"] = m

    # 2. Pale Warm Indiana Limestone (Column plinths, capitals, wainscot, cornice, medallions, '1992' stone)
    m, nt, bs = _new_mat("CL50_Indiana_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.0
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_l = _mix_rgba(nt, n1.outputs["Fac"], (0.64, 0.59, 0.50, 1.0), (0.76, 0.72, 0.63, 1.0))
    nt.links.new(col_l, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.68
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (0.72, 0.67, 0.58, 1.0)
    mats["limestone"] = m

    # 3. Dark Bronze Anodized Aluminum (Curtain-wall mullions, lower spandrel, entrance storefronts)
    m, nt, bs = _new_mat("CL50_Dark_Bronze_Aluminum")
    bs.inputs["Base Color"].default_value = (0.085, 0.062, 0.048, 1.0)
    bs.inputs["Metallic"].default_value = 0.72
    bs.inputs["Roughness"].default_value = 0.34
    m.diffuse_color = (0.09, 0.07, 0.05, 1.0)
    mats["bronze_metal"] = m

    # 4. Reflective Blue-Green Architectural Curtain-Wall Glass (transparent into real Level 2 interior + shadow-ray daylight pass!)
    m, nt, bs = _new_mat("CL50_CurtainWall_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.38
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.76, 0.88, 0.90, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.14, 0.36, 0.44, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix_vis.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix_vis.inputs[1])
    nt.links.new(glossy.outputs[0], mix_vis.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs[0], mix_sh.inputs[1])
    nt.links.new(transp.outputs[0], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.16, 0.40, 0.48, 0.45)
    mats["glass_curtain"] = m

    # 5. Clear Interior / Storefront / Projection Booth Glass
    m, nt, bs = _new_mat("CL50_Clear_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.85, 0.92, 0.95, 1.0)
    glossy.inputs["Roughness"].default_value = 0.03
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix_vis.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix_vis.inputs[1])
    nt.links.new(glossy.outputs[0], mix_vis.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs[0], mix_sh.inputs[1])
    nt.links.new(transp.outputs[0], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.75, 0.88, 0.92, 0.25)
    mats["glass_clear"] = m

    # 6. White Commercial Membrane Roof (aerial_cl50_crop.png) & Lower Dark Roof
    m, nt, bs = _new_mat("CL50_White_Roof_Membrane")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.45
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    col_r = _mix_rgba(nt, n1.outputs["Fac"], (0.62, 0.63, 0.62, 1.0), (0.76, 0.77, 0.76, 1.0))
    nt.links.new(col_r, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.78
    mats["roof_white"] = m

    m, nt, bs = _new_mat("CL50_LowWing_Roof_Membrane")
    bs.inputs["Base Color"].default_value = (0.24, 0.25, 0.26, 1.0)
    bs.inputs["Roughness"].default_value = 0.82
    mats["roof_dark"] = m

    # 7. Exterior Sidewalk Concrete & Covered Colonnade Soffit
    m, nt, bs = _new_mat("CL50_Sidewalk_Concrete")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.56, 0.54, 0.50, 1.0), (0.66, 0.64, 0.60, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.80
    mats["concrete_walk"] = m

    m, nt, bs = _new_mat("CL50_Colonnade_Soffit")
    bs.inputs["Base Color"].default_value = (0.78, 0.75, 0.70, 1.0)
    bs.inputs["Roughness"].default_value = 0.72
    mats["soffit"] = m

    # 8. Signature CL50 Interior Cream & Warm-Tan Checkerboard Tile Floor (slideshare_slide3/6.webp!)
    m, nt, bs = _new_mat("CL50_Checkerboard_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 0.75  # ~1.33 m checkerboard pattern matching Slide 6!
    chk.inputs["Color1"].default_value = (0.76, 0.72, 0.62, 1.0)
    chk.inputs["Color2"].default_value = (0.61, 0.54, 0.43, 1.0)
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.24
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.35
    mats["tile_checker"] = m

    # 9. Interior Split-Face Tan Architectural CMU Wall (slideshare_slide3/5/6.webp!)
    m, nt, bs = _new_mat("CL50_SplitFace_Tan_CMU")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    s_add = nt.nodes.new("ShaderNodeMath")
    s_add.operation = "ADD"
    nt.links.new(sep.outputs["X"], s_add.inputs[0])
    nt.links.new(sep.outputs["Y"], s_add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(s_add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.40
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.56, 0.49, 0.39, 1.0)
    bt.inputs["Color2"].default_value = (0.48, 0.42, 0.33, 1.0)
    bt.inputs["Mortar"].default_value = (0.36, 0.32, 0.26, 1.0)
    nt.links.new(comb.outputs[0], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.84
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["tan_cmu"] = m

    # 10. Interior Smooth Cream Plaster Walls, Columns & Acoustic Ceiling Grid
    m, nt, bs = _new_mat("CL50_Interior_Plaster")
    bs.inputs["Base Color"].default_value = (0.82, 0.79, 0.72, 1.0)
    bs.inputs["Roughness"].default_value = 0.74
    mats["plaster"] = m

    m, nt, bs = _new_mat("CL50_Acoustic_Ceiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 1.22
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.014
    bt.inputs["Color1"].default_value = (0.84, 0.82, 0.77, 1.0)
    bt.inputs["Color2"].default_value = (0.81, 0.79, 0.74, 1.0)
    bt.inputs["Mortar"].default_value = (0.58, 0.56, 0.53, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85
    mats["ceiling_grid"] = m

    # 11. Signature CL50 Red Modernist Concourse Bench Metal (slideshare_slide6.webp!)
    m, nt, bs = _new_mat("CL50_Bench_Red_Metal")
    bs.inputs["Base Color"].default_value = (0.44, 0.024, 0.020, 1.0)
    bs.inputs["Metallic"].default_value = 0.28
    bs.inputs["Roughness"].default_value = 0.28
    mats["bench_red"] = m

    # 12. Auditorium Tiered Walnut/Mahogany Writing Tables & Oak Acoustic Wood (slideshare_slide5.webp!)
    m, nt, bs = _new_mat("CL50_Auditorium_Walnut")
    bs.inputs["Base Color"].default_value = (0.105, 0.042, 0.020, 1.0)
    bs.inputs["Roughness"].default_value = 0.34
    mats["walnut"] = m

    m, nt, bs = _new_mat("CL50_Warm_Oak")
    bs.inputs["Base Color"].default_value = (0.38, 0.22, 0.095, 1.0)
    bs.inputs["Roughness"].default_value = 0.42
    mats["oak"] = m

    # 13. Auditorium Burgundy Upholstered Seats & Dark Carpet Aisles (slideshare_slide5.webp!)
    m, nt, bs = _new_mat("CL50_Seat_Burgundy")
    bs.inputs["Base Color"].default_value = (0.20, 0.028, 0.038, 1.0)
    bs.inputs["Roughness"].default_value = 0.84
    mats["seat_burgundy"] = m

    m, nt, bs = _new_mat("CL50_Auditorium_Carpet")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 40.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.14, 0.12, 0.11, 1.0), (0.20, 0.17, 0.15, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.92
    mats["carpet_dark"] = m

    # 14. 50-ft Green Chalkboard & Projection Screen White
    m, nt, bs = _new_mat("CL50_Green_Chalkboard")
    bs.inputs["Base Color"].default_value = (0.045, 0.145, 0.085, 1.0)
    bs.inputs["Roughness"].default_value = 0.62
    mats["chalkboard"] = m

    m, nt, bs = _new_mat("CL50_Projection_Screen")
    bs.inputs["Base Color"].default_value = (0.92, 0.92, 0.91, 1.0)
    bs.inputs["Roughness"].default_value = 0.40
    mats["screen_white"] = m

    # 15. Sculpted Museum Bronze ("The Way It Was" Statue, Donor Plaques) & Burnished Purdue Gold Lettering
    m, nt, bs = _new_mat("CL50_Statue_Bronze")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.055, 0.036, 0.020, 1.0), (0.145, 0.098, 0.048, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value = 0.88
    bs.inputs["Roughness"].default_value = 0.34
    mats["bronze_statue"] = m

    m, nt, bs = _new_mat("CL50_Purdue_Gold")
    bs.inputs["Base Color"].default_value = (0.78, 0.60, 0.22, 1.0)
    bs.inputs["Metallic"].default_value = 0.90
    bs.inputs["Roughness"].default_value = 0.24
    mats["gold"] = m

    # 16. Brushed Aluminum / Stainless (Table legs, handrails, drinking fountain, chalk tray) & Dark Charcoal Baseboard/Mat
    m, nt, bs = _new_mat("CL50_Brushed_Aluminum")
    bs.inputs["Base Color"].default_value = (0.68, 0.70, 0.72, 1.0)
    bs.inputs["Metallic"].default_value = 0.88
    bs.inputs["Roughness"].default_value = 0.30
    mats["aluminum"] = m

    m, nt, bs = _new_mat("CL50_Dark_Trim_Charcoal")
    bs.inputs["Base Color"].default_value = (0.07, 0.065, 0.062, 1.0)
    bs.inputs["Roughness"].default_value = 0.65
    mats["dark_trim"] = m

    # 17. Restroom Ceramic Tile, Porcelain & Mirror
    m, nt, bs = _new_mat("CL50_Restroom_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Brick Width"].default_value = 0.30
    bt.inputs["Row Height"].default_value = 0.30
    bt.inputs["Mortar Size"].default_value = 0.006
    bt.inputs["Color1"].default_value = (0.68, 0.69, 0.67, 1.0)
    bt.inputs["Color2"].default_value = (0.63, 0.64, 0.62, 1.0)
    bt.inputs["Mortar"].default_value = (0.42, 0.42, 0.41, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.28
    mats["restroom_tile"] = m

    m, nt, bs = _new_mat("CL50_Porcelain_White")
    bs.inputs["Base Color"].default_value = (0.90, 0.90, 0.89, 1.0)
    bs.inputs["Roughness"].default_value = 0.14
    mats["porcelain"] = m

    m, nt, bs = _new_mat("CL50_Mirror")
    bs.inputs["Base Color"].default_value = (0.88, 0.90, 0.92, 1.0)
    bs.inputs["Metallic"].default_value = 0.98
    bs.inputs["Roughness"].default_value = 0.03
    mats["mirror"] = m

    # 18. Native High-Output Interior Lighting Emissives (ZERO Blender LIGHT objects in asset!)
    m, nt, bs = _new_mat("CL50_LED_Troffer_Emissive")
    bs.inputs["Base Color"].default_value = (1.0, 0.97, 0.90, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.95, 0.85, 1.0)
        bs.inputs["Emission Strength"].default_value = 38.0
    mats["led_troffer"] = m

    m, nt, bs = _new_mat("CL50_LED_Linear_Concourse")
    bs.inputs["Base Color"].default_value = (1.0, 0.96, 0.88, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.94, 0.82, 1.0)
        bs.inputs["Emission Strength"].default_value = 34.0
    mats["led_linear"] = m

    m, nt, bs = _new_mat("CL50_LED_Warm_Downlight")
    bs.inputs["Base Color"].default_value = (1.0, 0.93, 0.80, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.91, 0.74, 1.0)
        bs.inputs["Emission Strength"].default_value = 28.0
    mats["led_downlight"] = m

    m, nt, bs = _new_mat("CL50_AV_Screen_Glow")
    bs.inputs["Base Color"].default_value = (0.18, 0.55, 0.85, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.22, 0.62, 0.95, 1.0)
        bs.inputs["Emission Strength"].default_value = 4.0
    mats["av_glow"] = m

    m, nt, bs = _new_mat("CL50_Exit_Sign_Green")
    bs.inputs["Base Color"].default_value = (0.04, 0.55, 0.14, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.08, 0.92, 0.25, 1.0)
        bs.inputs["Emission Strength"].default_value = 6.5
    mats["exit_green"] = m

    # 19. Procedural Packed Classic Oil Portrait Canvas for President Steven C. Beering (100% self-contained, 0 external deps!)
    pw, ph = 192, 240
    img = bpy.data.images.new("CL50_Beering_Portrait_Oil_Img", width=pw, height=ph, alpha=False)
    pix = [0.0] * (pw * ph * 4)
    for py in range(ph):
        v = py / (ph - 1.0)  # 0=bottom, 1=top
        for px in range(pw):
            u = px / (pw - 1.0)  # 0=left, 1=right
            # Subtle linen canvas brushstroke grain
            grain = 0.018 * math.sin(px * 0.9) * math.cos(py * 0.9) + 0.012 * math.sin((px + py) * 0.35)
            # Warm dark Rembrandt academic oil backdrop with gentle warm glow behind head
            d_bg = math.hypot((u - 0.50) * 1.15, (v - 0.62) * 1.0)
            glow = max(0.0, 1.0 - d_bg * 1.18) ** 1.6
            r = 0.085 + 0.16 * glow + grain
            g = 0.062 + 0.115 * glow + grain * 0.8
            b = 0.042 + 0.068 * glow + grain * 0.6

            # Dark tailored navy-charcoal academic suit & shoulders (smooth organic silhouette)
            dx_s = (u - 0.50) / 0.41
            dy_s = (v - 0.08) / 0.35
            if v < 0.44 and (dx_s * dx_s + max(0.0, dy_s) ** 2.2) < 1.0:
                shade_s = 0.72 + 0.35 * max(0.0, 1.0 - abs(u - 0.43) * 1.8)
                r, g, b = 0.042 * shade_s + grain * 0.5, 0.048 * shade_s + grain * 0.5, 0.068 * shade_s + grain * 0.5
                # Subtle suit lapels framing shirt V-neck
                v_neck = 0.42 - abs(u - 0.50) * 1.35
                if v > v_neck and abs(u - 0.50) < 0.13:
                    # Warm ivory collared dress shirt
                    sh_w = 0.88 + 0.12 * (1.0 - abs(u - 0.48) * 4.0)
                    r, g, b = 0.78 * sh_w, 0.74 * sh_w, 0.67 * sh_w
                    # Classic Purdue old-gold & navy striped silk tie
                    tie_hw = 0.032 + max(0.0, 0.36 - v) * 0.09
                    if abs(u - 0.50) < tie_hw and v < 0.40:
                        stripe = 1.0 if ((px + py) // 5) % 2 == 0 else 0.35
                        r, g, b = 0.52 * stripe + 0.10, 0.38 * stripe + 0.07, 0.11 * stripe + 0.04

            # Neck with natural shadow under chin
            if 0.39 <= v <= 0.50 and abs(u - 0.50) < 0.085:
                sh_n = 0.68 + 0.25 * (1.0 - (v - 0.39) * 5.0)
                r, g, b = 0.54 * sh_n, 0.39 * sh_n, 0.30 * sh_n

            # Sculpted head & Rembrandt-lit face (directional warm light from upper-left)
            fx_e = (u - 0.50) / 0.165
            fy_e = (v - 0.635) / 0.175
            if fx_e * fx_e + fy_e * fy_e < 1.0:
                nz = math.sqrt(max(0.0, 1.0 - fx_e * fx_e - fy_e * fy_e))
                lit = max(0.32, 0.52 + 0.48 * (-0.38 * fx_e + 0.25 * fy_e + 0.88 * nz))
                r = 0.68 * lit + grain
                g = 0.50 * lit + grain * 0.8
                b = 0.39 * lit + grain * 0.6
                # Subtle eye sockets, brow & smile line for lifelike painted portrait impression
                if 0.63 < v < 0.675 and (abs(u - 0.445) < 0.032 or abs(u - 0.555) < 0.032):
                    r *= 0.68; g *= 0.66; b *= 0.65
                if 0.535 < v < 0.552 and abs(u - 0.50) < 0.055:
                    r *= 0.78; g *= 0.70; b *= 0.68
                # Silver-gray brushed-back hair (matching President Beering in Slide 2!)
                if v > 0.725 + 0.03 * math.cos((u - 0.50) * 14.0) or (v > 0.64 and abs(fx_e) > 0.80):
                    hr = 0.56 * lit + 0.10
                    r, g, b = hr, hr * 0.97, hr * 0.93

            idx = (py * pw + px) * 4
            pix[idx] = max(0.0, min(1.0, r))
            pix[idx + 1] = max(0.0, min(1.0, g))
            pix[idx + 2] = max(0.0, min(1.0, b))
            pix[idx + 3] = 1.0
    img.pixels.foreach_set(pix)
    img.pack()

    m, nt, bs = _new_mat("CL50_Beering_Portrait_Oil")
    tex_im = nt.nodes.new("ShaderNodeTexImage")
    tex_im.image = img
    nt.links.new(tex_im.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.42
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.25
    mats["beering_oil"] = m

    return mats


# ---------------------------------------------------------------------------
# Clean BMesh Batch Builder (fast, zero-z-fighting, clean outward normals)
# ---------------------------------------------------------------------------
class MeshBatch:
    def __init__(self, name, mat, smooth=False):
        self.name = name
        self.mat = mat
        self.smooth = smooth
        self.bm = bmesh.new()

    def box(self, center, size, rot_z=0.0):
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = res["verts"]
        bmesh.ops.scale(self.bm, vec=size, verts=vs)
        if rot_z:
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, "Z"), verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)

    def box_bounds(self, x0, x1, y0, y1, z0, z1):
        if abs(x1 - x0) < 1e-4 or abs(y1 - y0) < 1e-4 or abs(z1 - z0) < 1e-4:
            return
        self.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))

    def cyl(self, center, r1, r2, depth, segs=32, rot_euler=None):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
        vs = res["verts"]
        if rot_euler is not None:
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Euler(rot_euler, "XYZ").to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)

    def sphere(self, center, radius, u_segs=16, v_segs=10, scale_vec=(1.0, 1.0, 1.0)):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=u_segs, v_segments=v_segs, radius=radius)
        vs = res["verts"]
        if scale_vec != (1.0, 1.0, 1.0):
            bmesh.ops.scale(self.bm, vec=scale_vec, verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)

    def rod(self, p1, p2, radius, segs=12):
        v1, v2 = Vector(p1), Vector(p2)
        d = v2 - v1
        if d.length < 1e-5:
            return
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=d.length)
        vs = res["verts"]
        bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=d.to_track_quat("Z", "Y").to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=(v1 + v2) * 0.5, verts=vs)

    def poly_extrude(self, pts_2d, z0, z1):
        n = len(pts_2d)
        if n < 3:
            return
        vb = [self.bm.verts.new((x, y, z0)) for x, y in pts_2d]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in pts_2d]
        try:
            self.bm.faces.new(list(reversed(vb)))
            self.bm.faces.new(vt)
            for i in range(n):
                j = (i + 1) % n
                self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
        except ValueError:
            pass

    def arc_wall(self, deg0, deg1, r_in, r_out, z0, z1, segs=24):
        """Extrude a curved arc strip from deg0 to deg1 between radii r_in and r_out."""
        pts_out = [arc_pt(deg0 + (deg1 - deg0) * i / segs, r_out) for i in range(segs + 1)]
        pts_in = [arc_pt(deg0 + (deg1 - deg0) * i / segs, r_in) for i in range(segs + 1)]
        for i in range(segs):
            quad = [(pts_out[i].x, pts_out[i].y), (pts_out[i + 1].x, pts_out[i + 1].y),
                    (pts_in[i + 1].x, pts_in[i + 1].y), (pts_in[i].x, pts_in[i].y)]
            self.poly_extrude(quad, z0, z1)

    def arc_to_y_strip(self, x_start, x_end, y_north, r_south, z0, z1, segs=24):
        """Extrude a clean non-overlapping strip from curved south arc r_south north to straight line y_north."""
        if x_end - x_start < 1e-4:
            return
        xs = [x_start + (x_end - x_start) * i / segs for i in range(segs + 1)]
        ys = [arc_y_at_x(x, r_south) for x in xs]
        for i in range(segs):
            if ys[i] >= y_north - 1e-3 and ys[i + 1] >= y_north - 1e-3:
                continue
            ya0 = min(ys[i], y_north - 1e-3)
            ya1 = min(ys[i + 1], y_north - 1e-3)
            quad = [(xs[i], ya0), (xs[i + 1], ya1), (xs[i + 1], y_north), (xs[i], y_north)]
            self.poly_extrude(quad, z0, z1)

    def wall_y_with_openings(self, x0, x1, y_start, y_end, z0, z1, openings):
        """Build a N-S wall cleanly cut around openings=[(y_center, width, z_open_bot, z_open_top), ...]."""
        ops = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
        cur_y = y_start
        for yc, w, oz0, oz1 in ops:
            ya = max(y_start, yc - w * 0.5)
            yb = min(y_end, yc + w * 0.5)
            if ya > cur_y + 1e-4:
                self.box_bounds(x0, x1, cur_y, ya, z0, z1)
            if oz0 > z0 + 1e-4:
                self.box_bounds(x0, x1, ya, yb, z0, min(z1, oz0))
            if oz1 < z1 - 1e-4:
                self.box_bounds(x0, x1, ya, yb, max(z0, oz1), z1)
            cur_y = max(cur_y, yb)
        if y_end > cur_y + 1e-4:
            self.box_bounds(x0, x1, cur_y, y_end, z0, z1)

    def wall_x_with_openings(self, x_start, x_end, y0, y1, z0, z1, openings):
        """Build an E-W wall cleanly cut around openings=[(x_center, width, z_open_bot, z_open_top), ...]."""
        ops = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
        cur_x = x_start
        for xc_o, w, oz0, oz1 in ops:
            xa = max(x_start, xc_o - w * 0.5)
            xb = min(x_end, xc_o + w * 0.5)
            if xa > cur_x + 1e-4:
                self.box_bounds(cur_x, xa, y0, y1, z0, z1)
            if oz0 > z0 + 1e-4:
                self.box_bounds(xa, xb, y0, y1, z0, min(z1, oz0))
            if oz1 < z1 - 1e-4:
                self.box_bounds(xa, xb, y0, y1, max(z0, oz1), z1)
            cur_x = max(cur_x, xb)
        if x_end > cur_x + 1e-4:
            self.box_bounds(cur_x, x_end, y0, y1, z0, z1)

    def finish(self):
        if len(self.bm.verts) == 0:
            self.bm.free()
            return None
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        if self.smooth:
            for p in me.polygons:
                p.use_smooth = True
        ob = bpy.data.objects.new(self.name, me)
        asset.objects.link(ob)
        if self.mat:
            ob.data.materials.append(self.mat)
        return ob


def add_font(name, text, loc, size, mat, rot_euler=(0, 0, 0), extrude=0.004):
    cu = bpy.data.curves.new(name + "_Curve", "FONT")
    cu.body = text
    cu.align_x = "CENTER"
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
# 1. EXTERIOR SHELL: Curved South Colonnade, 8 Brick Columns, Curtain Wall, Side/Rear & Roof
# ---------------------------------------------------------------------------
def build_exterior_shell(mats):
    b_brick = MeshBatch("CL50_Exterior_Brick", mats["brick"])
    b_stone = MeshBatch("CL50_Exterior_Limestone", mats["limestone"])
    b_stone_sm = MeshBatch("CL50_Exterior_Limestone_Round", mats["limestone"], smooth=True)
    b_col_brick = MeshBatch("CL50_Exterior_Brick_Columns", mats["brick"], smooth=True)
    b_bronze = MeshBatch("CL50_Exterior_Bronze_Frames", mats["bronze_metal"])
    b_glass = MeshBatch("CL50_Exterior_CurtainWall_Glass", mats["glass_curtain"])
    b_glass_clr = MeshBatch("CL50_Exterior_Door_Glass", mats["glass_clear"])
    b_soffit = MeshBatch("CL50_Exterior_Colonnade_Soffit", mats["soffit"])
    b_walk = MeshBatch("CL50_Exterior_Colonnade_Paving", mats["concrete_walk"])
    b_roof_w = MeshBatch("CL50_Roof_Main_WhiteMembrane", mats["roof_white"])
    b_roof_d = MeshBatch("CL50_Roof_LowWings_DarkMembrane", mats["roof_dark"])
    b_alum = MeshBatch("CL50_Exterior_Hardware_RoofEquip", mats["aluminum"])
    b_led_dn = MeshBatch("CL50_Exterior_Colonnade_Downlights", mats["led_downlight"])

    # --- A. Curved South Memorial Mall Colonnade Paving & Ceiling Soffit ---
    b_walk.arc_wall(-26.8, 26.8, R_L1_WALL - 0.55, R_OUTER + 0.02, 0.00, Z_L1_FL - 0.005, segs=36)
    # Colonnade soffit tucks cleanly BEHIND the dark-bronze spandrel (R_GLASS - 0.06) so ALL 8 brick columns rise 100% uninterrupted!
    b_soffit.arc_wall(-26.4, 26.4, R_L1_WALL - 0.55, R_GLASS - 0.06, Z_L1_CEIL - 0.05, Z_L1_CEIL + 0.01, segs=36)
    # Recessed colonnade ceiling downlights centered in each bay
    for i in range(7):
        d_mid = (COL_ANGLES_DEG[i] + COL_ANGLES_DEG[i + 1]) * 0.5
        for r_dl in (45.2,):
            p = arc_pt(d_mid, r_dl, Z_L1_CEIL - 0.065)
            b_bronze.cyl(p + Vector((0, 0, 0.01)), 0.13, 0.13, 0.03, segs=18)
            b_led_dn.cyl(p, 0.10, 0.10, 0.02, segs=18)

    # --- B. EXACTLY 8 Massive Full-Height Cylindrical Red-Brick Columns (CL50-S1, CL50-S2, CL50-S10) ---
    for ci, deg in enumerate(COL_ANGLES_DEG):
        pc = arc_pt(deg, R_COL)
        rad = math.radians(deg)
        # 1. Smooth cylindrical pale Indiana limestone plinth base (Z = 0.00 to 1.15 m)
        b_stone_sm.cyl((pc.x, pc.y, 0.575), 0.64, 0.635, 1.15, segs=36)
        # 2. Tall cylindrical red-brick shaft (Z = 1.15 to 8.20 m)
        b_col_brick.cyl((pc.x, pc.y, (1.15 + 8.20) * 0.5), 0.615, 0.615, 8.20 - 1.15, segs=36)
        # 3. Pale Indiana limestone cylindrical necking collar (Z = 8.20 to 8.85 m)
        b_stone_sm.cyl((pc.x, pc.y, (8.20 + 8.85) * 0.5), 0.625, 0.63, 0.65, segs=36)
        # 4. Bold projecting square/radial pale Indiana limestone capital block (Z = 8.85 to 9.48 m)
        b_stone.box((pc.x, pc.y, (8.85 + Z_CORNICE_TOP) * 0.5), (1.42, 1.42, Z_CORNICE_TOP - 8.85), rot_z=rad)

        # Official Purdue e-Archives PPBUC2501: carved pale limestone "1992" inset stone on SW column (ci == 0)!
        if ci == 0:
            p_st = arc_pt(deg, R_COL + 0.605, 1.42)
            b_stone.box(p_st, (0.48, 0.06, 0.34), rot_z=rad)
            p_tx = arc_pt(deg, R_COL + 0.642, 1.42)
            add_font("CL50_SW_Column_1992_Text", "1992", p_tx, 0.17, mats["bronze_metal"], rot_euler=(math.pi / 2.0, 0.0, rad), extrude=0.006)

    # --- C. Curved Level 2 Curtain Wall, Dark-Bronze Spandrel, Cornice Band, Brick Parapet & 7 Medallions ---
    # Continuous curved dark-bronze lower spandrel fascia band (Z = 3.65 to 4.62 m, behind columns!)
    b_bronze.arc_wall(-26.5, 26.5, R_GLASS - 0.14, R_GLASS + 0.14, Z_SPANDREL_BOT, Z_SPANDREL_TOP, segs=42)
    # Continuous projecting pale Indiana limestone curved lintel/cornice band (Z = 8.88 to 9.48 m, ends cleanly before East/West side walls!)
    b_stone.arc_wall(-26.45, 26.45, R_GLASS - 0.18, R_OUTER - 0.04, Z_GLASS_TOP, Z_CORNICE_TOP, segs=42)
    # Curved red-brick parapet wall (Z = 9.48 to 10.88 m) + pale limestone coping (10.88 to 10.96 m, butt-jointed inside East/West copings!)
    b_brick.arc_wall(-26.45, 26.45, R_OUTER - 0.48, R_OUTER - 0.04, Z_CORNICE_TOP, Z_MAIN_PARAPET, segs=42)
    b_stone.arc_wall(-26.40, 26.40, R_OUTER - 0.54, R_OUTER + 0.02, Z_MAIN_PARAPET, Z_MAIN_COPING, segs=42)

    # 8 Carved Circular Pale Indiana Limestone Medallions centered directly above the 8 cylindrical brick column axes (EXT-1: slideshare_slide1.jpg!)
    for deg in COL_ANGLES_DEG:
        rad_m = math.radians(deg)
        pm = arc_pt(deg, R_OUTER - 0.015, 10.18)
        b_stone_sm.cyl(pm, 0.24, 0.22, 0.07, segs=24, rot_euler=(math.pi / 2.0, 0.0, rad_m))
        pm_in = arc_pt(deg, R_OUTER + 0.012, 10.18)
        b_stone_sm.cyl(pm_in, 0.14, 0.12, 0.04, segs=24, rot_euler=(math.pi / 2.0, 0.0, rad_m))

    # Curved Curtain-Wall Glazing & Dark-Bronze Aluminum Mullions (1 pane on end bays 0 & 6; 4 equal panes on wide bays 1..5!)
    # Top head rail, bottom sill rail & horizontal transom at Z = 5.95 m
    b_bronze.arc_wall(-26.4, 26.4, R_GLASS - 0.08, R_GLASS + 0.08, Z_SPANDREL_TOP, Z_SPANDREL_TOP + 0.08, segs=42)
    b_bronze.arc_wall(-26.4, 26.4, R_GLASS - 0.07, R_GLASS + 0.07, Z_TRANSOM - 0.045, Z_TRANSOM + 0.045, segs=42)
    b_bronze.arc_wall(-26.4, 26.4, R_GLASS - 0.08, R_GLASS + 0.08, Z_GLASS_TOP - 0.08, Z_GLASS_TOP, segs=42)

    for bi in range(7):
        d0, d1 = COL_ANGLES_DEG[bi], COL_ANGLES_DEG[bi + 1]
        n_panes = 1 if bi in (0, 6) else 4
        # Trim bay edges slightly inside column radii (~0.78 deg clear of column center)
        dd0 = d0 + 0.78
        dd1 = d1 - 0.78
        # Glass ribbon for lower sash & upper sash cleanly separated at transom
        b_glass.arc_wall(dd0, dd1, R_GLASS - 0.015, R_GLASS + 0.015, Z_SPANDREL_TOP + 0.08, Z_TRANSOM - 0.045, segs=max(4, n_panes * 2))
        b_glass.arc_wall(dd0, dd1, R_GLASS - 0.015, R_GLASS + 0.015, Z_TRANSOM + 0.045, Z_GLASS_TOP - 0.08, segs=max(4, n_panes * 2))
        # Vertical dark-bronze mullions dividing the panes (plus jamb mullions)
        for pi in range(n_panes + 1):
            dm = dd0 + (dd1 - dd0) * pi / n_panes
            pm = arc_pt(dm, R_GLASS, (Z_SPANDREL_TOP + Z_GLASS_TOP) * 0.5)
            b_bronze.box(pm, (0.075, 0.16, Z_GLASS_TOP - Z_SPANDREL_TOP), rot_z=math.radians(dm))

    # --- D. Level 1 Curved Recessed Ground Brick Wall (Central 3 Seminar Rooms 121/125/129) + SW/SE Triple-Door Vestibules ---
    # Central curved brick wall spanning Bay 2..4 (deg -13.11 to +13.11) on 1.10 m pale Indiana limestone base wainscot!
    b_stone.arc_wall(-13.2, 13.2, R_L1_WALL - 0.36, R_L1_WALL + 0.04, Z_GROUND, 1.10, segs=24)
    b_brick.arc_wall(-13.2, 13.2, R_L1_WALL - 0.36, R_L1_WALL, 1.10, Z_L1_CEIL, segs=24)
    # Rounded brick end-returns curving into SW & SE triple-door vestibules (matching CL50-S1!)
    for sgn in (-1, 1):
        p_ret = arc_pt(sgn * 13.2, R_L1_WALL - 0.55)
        b_stone_sm.cyl((p_ret.x, p_ret.y, 0.55), 0.58, 0.58, 1.10, segs=24)
        b_col_brick.cyl((p_ret.x, p_ret.y, (1.10 + Z_L1_CEIL) * 0.5), 0.56, 0.56, Z_L1_CEIL - 1.10, segs=24)
    # 3 Dark-bronze slatted exterior campus benches tucked along curved ground wall (CL50-S1!)
    for d_b in (-8.6, 0.0, 8.6):
        pb = arc_pt(d_b, R_L1_WALL + 0.42)
        rb = math.radians(d_b)
        b_bronze.box((pb.x, pb.y, 0.46), (2.10, 0.48, 0.06), rot_z=rb)
        for lx in (-0.82, 0.82):
            pl = arc_pt(d_b, R_L1_WALL + 0.42) + Vector((lx * math.cos(rb), lx * math.sin(rb), 0.0))
            b_bronze.box((pl.x, pl.y, 0.23), (0.08, 0.40, 0.44), rot_z=rb)

    # SW (Bay 1: -21.85..-13.11) & SE (Bay 5: +13.11..+21.85) Recessed Triple-Door Bronze Glazed Entrance Vestibules!
    for v_idx, (d_a, d_b) in enumerate(((-21.6, -13.6), (13.6, 21.6))):
        d_mid = (d_a + d_b) * 0.5
        rad_v = math.radians(d_mid)
        pv = arc_pt(d_mid, R_L1_WALL - 0.55)
        # Outer bronze storefront frame (width 5.4 m, height 3.55 m: 3 glazed doors + sidelights + transom)
        b_bronze.box((pv.x, pv.y, 3.52), (5.60, 0.18, 0.16), rot_z=rad_v)  # head
        b_bronze.box((pv.x, pv.y, 2.38), (5.60, 0.14, 0.10), rot_z=rad_v)  # transom bar
        # Transom glazing
        b_glass_clr.box((pv.x, pv.y, 2.95), (5.44, 0.03, 1.04), rot_z=rad_v)
        # 3 Glass doors + bronze stiles + stainless push bars
        dir_u = Vector((math.cos(rad_v), math.sin(rad_v), 0.0))
        dir_out = Vector((math.sin(rad_v), -math.cos(rad_v), 0.0))
        for k_m in range(7):
            u_off = -2.75 + k_m * (5.50 / 6.0)
            pm = pv + dir_u * u_off
            b_bronze.box((pm.x, pm.y, 1.78), (0.08, 0.16, 3.55), rot_z=rad_v)
        # Door glazing panels & bottom kickplates & push bars
        b_glass_clr.box((pv.x, pv.y, 1.24), (5.44, 0.025, 2.10), rot_z=rad_v)
        b_bronze.box((pv.x, pv.y, 0.12), (5.44, 0.06, 0.22), rot_z=rad_v)
        for d_u in (-1.38, 0.0, 1.38):
            pp = pv + dir_u * d_u + dir_out * 0.08
            b_alum.box((pp.x, pp.y, 1.05), (0.68, 0.04, 0.04), rot_z=rad_v)
        # Gold 'Class of 1950 Lecture Hall' door lettering (matching CL50-S2 bottom-right!)
        p_let = pv + dir_out * 0.05 + Vector((0, 0, 1.65))
        add_font(f"CL50_Entrance_Sign_{v_idx}", "Class of 1950\nLecture Hall", p_let, 0.15, mats["gold"], rot_euler=(math.pi / 2.0, 0.0, rad_v), extrude=0.004)
        # Solid brick side cheek connecting outer corner cleanly flush into vestibule outer jamb + return to West/East exterior wall (100% watertight!)
        if v_idx == 0:
            ca, cb = -26.75, -21.25
            p_end = arc_pt(ca, R_L1_WALL - 0.49)
            b_stone.box_bounds(X_WEST + 0.42, p_end.x + 0.15, p_end.y - 0.22, p_end.y + 0.22, Z_GROUND, 1.10)
            b_brick.box_bounds(X_WEST + 0.42, p_end.x + 0.15, p_end.y - 0.20, p_end.y + 0.20, 1.10, Z_L1_CEIL)
        else:
            ca, cb = 21.25, 26.75
            p_end = arc_pt(cb, R_L1_WALL - 0.49)
            b_stone.box_bounds(p_end.x - 0.15, X_EAST - 0.42, p_end.y - 0.22, p_end.y + 0.22, Z_GROUND, 1.10)
            b_brick.box_bounds(p_end.x - 0.15, X_EAST - 0.42, p_end.y - 0.20, p_end.y + 0.20, 1.10, Z_L1_CEIL)
        b_stone.arc_wall(ca, cb, R_L1_WALL - 0.68, R_L1_WALL - 0.30, Z_GROUND, 1.10, segs=8)
        b_brick.arc_wall(ca, cb, R_L1_WALL - 0.68, R_L1_WALL - 0.30, 1.10, Z_L1_CEIL, segs=8)

    # --- E. East & West Perimeter Exterior Walls (GIS FID 230 Exact Boundaries + Rhythmic Brick Bays + Side Exits + Stairwell Windows!) ---
    # Main high side walls run from South corner (Y = -13.20) to Y_STEP_N = +9.55 (height Z = 0..10.96 m)
    # Lower 1-story NW & NE corner wings run from Y_STEP_N = +9.55 to Y_NORTH = +18.93 (height Z = 0..5.60 m!)
    for side_lbl, x_ext, x_in, x_ext_n, sgn_x in (
        ("West", X_WEST, X_WEST + 0.42, X_WEST_N, -1),
        ("East", X_EAST, X_EAST - 0.42, X_EAST_N, 1),
    ):
        x0, x1 = sorted([x_ext, x_in])
        # Continuous limestone base wainscot (Z = 0..1.10 m) along main side wall (cut at recessed exit doors!)
        # Recessed side exit doors: East at Y=+1.0..+4.2 (per Road School plan!), West at Y=+1.0..+4.2 (symmetric service/exit)
        # Stairwell vertical window bay at Y = -7.6..-5.4 (Z = 1.60..8.30 m, lighting SW & SE grand stairwells!)
        segs_y = [(-13.20, -7.60), (-5.40, 1.00), (4.20, Y_STEP_N)]
        for ya, yb in segs_y:
            b_stone.box_bounds(x0 - (0.03 if sgn_x < 0 else 0), x1 + (0.03 if sgn_x > 0 else 0), ya, yb, Z_GROUND, 1.10)
            b_brick.box_bounds(x0, x1, ya, yb, 1.10, Z_GLASS_TOP)
        # Stairwell window bay wall below & above window (-7.6..-5.4)
        b_stone.box_bounds(x0, x1, -7.60, -5.40, Z_GROUND, 1.10)
        b_brick.box_bounds(x0, x1, -7.60, -5.40, 1.10, 1.65)
        b_brick.box_bounds(x0, x1, -7.60, -5.40, 8.30, Z_GLASS_TOP)
        # Punched Stairwell Bronze Window Frame + Glazing (ZERO wall blocking window!)
        x_gl = x_ext - sgn_x * 0.18
        b_glass.box((x_gl, -6.50, 4.97), (0.03, 2.12, 6.55))
        b_bronze.box((x_gl, -7.56, 4.97), (0.16, 0.08, 6.65))
        b_bronze.box((x_gl, -5.44, 4.97), (0.16, 0.08, 6.65))
        b_bronze.box((x_gl, -6.50, 4.97), (0.14, 0.06, 6.65))  # center vertical mullion
        for wz in (1.69, 3.65, 4.62, 6.45, 8.26):
            b_bronze.box((x_gl, -6.50, wz), (0.16, 2.20, 0.09))
        b_stone.box((x_ext - sgn_x * 0.16, -6.50, 1.60), (0.48, 2.34, 0.12))  # stone sill

        # Recessed Side Triple-Door Exit Alcove (Y = 1.00..4.20, Z = 0..2.55 m; brick wall above Z=2.55..8.88 m!)
        b_brick.box_bounds(x0, x1, 1.00, 4.20, 2.65, Z_GLASS_TOP)
        b_stone.box((x_ext - sgn_x * 0.16, 2.60, 2.62), (0.48, 3.34, 0.14))  # stone lintel
        x_dr = x_ext - sgn_x * 0.24
        b_bronze.box((x_dr, 2.60, 2.50), (0.16, 3.20, 0.12))
        b_glass_clr.box((x_dr, 2.60, 1.32), (0.03, 3.04, 2.16))
        for dy in (1.04, 2.08, 3.12, 4.16):
            b_bronze.box((x_dr, dy, 1.28), (0.16, 0.08, 2.52))
        b_bronze.box((x_dr, 2.60, 0.12), (0.06, 3.08, 0.22))

        # Rhythmic architectural brick pilasters along East/West flanks (protruding strictly outward from x_ext -> ZERO coplanar overlap!)
        for py in (-12.5, -8.2, -4.8, -1.6, 0.6, 4.6, 8.9):
            px_out = x_ext + sgn_x * 0.08
            b_brick.box((px_out, py, 5.00), (0.14, 0.72, 7.75))
            b_stone.box((px_out + sgn_x * 0.015, py, 0.55), (0.13, 0.76, 1.10))

        # Continuous upper limestone cornice band, brick parapet & limestone coping along main side wall (-13.2..+9.55, strictly butt-jointed!)
        b_stone.box_bounds(x0 - (0.08 if sgn_x < 0 else 0), x1 + (0.08 if sgn_x > 0 else 0), -13.20, Y_STEP_N, Z_GLASS_TOP, Z_CORNICE_TOP)
        b_brick.box_bounds(x0, x1, -13.20, Y_STEP_N, Z_CORNICE_TOP, Z_MAIN_PARAPET)
        b_stone.box_bounds(x0 - 0.05, x1 + 0.05, -13.20, Y_STEP_N + 0.05, Z_MAIN_PARAPET, Z_MAIN_COPING)

        # --- Lower 1-Story NW & NE Corner Wings (Y = +9.55 to +18.93, height 5.60 m per LiDAR p05=5.19 m & aerial!) ---
        xn0, xn1 = sorted([x_ext_n, x_ext_n - sgn_x * 0.42])
        b_stone.box_bounds(xn0 - (0.03 if sgn_x < 0 else 0), xn1 + (0.03 if sgn_x > 0 else 0), Y_STEP_N, Y_NORTH - 0.42, Z_GROUND, 1.10)
        b_brick.box_bounds(xn0, xn1, Y_STEP_N, Y_NORTH - 0.42, 1.10, Z_LOW_PARAPET)
        # Start low-wing coping strictly at Y_STEP_N + 0.015 clear of tall West/East brick wall (EXT-2: zero corner notch!)
        b_stone.box_bounds(xn0 - 0.05, xn1 + 0.05, Y_STEP_N + 0.015, Y_NORTH - 0.48, Z_LOW_PARAPET, Z_LOW_COPING)
        # Step-in transition wall at Y = +9.55 from X_ext to X_ext_n (strictly clear of Y_STEP_N coping face!)
        sx_a, sx_b = (x_ext + 0.42, x_ext_n) if sgn_x < 0 else (x_ext_n, x_ext - 0.42)
        b_stone.box_bounds(min(sx_a, sx_b), max(sx_a, sx_b), Y_STEP_N - 0.42, Y_STEP_N - 0.005, Z_GROUND, 1.10)
        b_brick.box_bounds(min(sx_a, sx_b), max(sx_a, sx_b), Y_STEP_N - 0.42, Y_STEP_N - 0.005, 1.10, Z_LOW_PARAPET)

    # --- F. North Exterior Walls: Stepped Tall Central Auditorium Nave + Lower 1-Story NW/NE Wings + Peirce Connector Portal ---
    # 1. Lower 1-story NW wing North wall (X = -29.65..-21.20) & NE wing North wall (X = +3.88..+12.39) at Y = +18.93
    for w_lbl, xa, xb in (("NW", X_WEST_N, X_NAVE_W), ("NE", X_NAVE_E, X_EAST_N)):
        # Recessed North triple-door exit on NW wing (X = -27.4..-24.4) matching Road School plan; solid + clerestory on NE wing
        if w_lbl == "NW":
            b_stone.box_bounds(xa - 0.03, -27.40, Y_NORTH - 0.42, Y_NORTH + 0.03, Z_GROUND, 1.10)
            b_stone.box_bounds(-24.40, xb, Y_NORTH - 0.42, Y_NORTH + 0.03, Z_GROUND, 1.10)
            b_brick.box_bounds(xa, -27.40, Y_NORTH - 0.42, Y_NORTH, 1.10, Z_LOW_PARAPET)
            b_brick.box_bounds(-24.40, xb, Y_NORTH - 0.42, Y_NORTH, 1.10, Z_LOW_PARAPET)
            b_brick.box_bounds(-27.40, -24.40, Y_NORTH - 0.42, Y_NORTH, 2.60, Z_LOW_PARAPET)
            b_stone.box((-25.90, Y_NORTH - 0.14, 2.58), (3.16, 0.48, 0.14))
            b_glass_clr.box((-25.90, Y_NORTH - 0.22, 1.30), (2.90, 0.03, 2.20))
            for dx in (-27.36, -26.38, -25.42, -24.44):
                b_bronze.box((dx, Y_NORTH - 0.22, 1.28), (0.08, 0.16, 2.50))
            b_bronze.box((-25.90, Y_NORTH - 0.22, 2.48), (3.00, 0.16, 0.12))
            b_stone.box_bounds(xa - 0.05, xb, Y_NORTH - 0.48, Y_NORTH + 0.05, Z_LOW_PARAPET, Z_LOW_COPING)
        else:
            b_stone.box_bounds(xa, xb + 0.03, Y_NORTH - 0.42, Y_NORTH + 0.03, Z_GROUND, 1.10)
            # Punch 3 high horizontal restroom/office clerestory windows cleanly through NE brick wall (Z = 3.22..4.08 m)
            ne_ops = [(5.5, 1.44, 3.22, 4.08), (8.1, 1.44, 3.22, 4.08), (10.7, 1.44, 3.22, 4.08)]
            b_brick.wall_x_with_openings(xa, xb, Y_NORTH - 0.42, Y_NORTH, 1.10, Z_LOW_PARAPET, ne_ops)
            for cx_w in (5.5, 8.1, 10.7):
                b_glass.box((cx_w, Y_NORTH - 0.18, 3.65), (1.32, 0.03, 0.74))
                b_bronze.box((cx_w, Y_NORTH - 0.18, 3.26), (1.44, 0.18, 0.08))
                b_bronze.box((cx_w, Y_NORTH - 0.18, 4.04), (1.44, 0.18, 0.08))
                b_bronze.box((cx_w - 0.68, Y_NORTH - 0.18, 3.65), (0.08, 0.18, 0.86))
                b_bronze.box((cx_w + 0.68, Y_NORTH - 0.18, 3.65), (0.08, 0.18, 0.86))
                b_stone.box((cx_w, Y_NORTH - 0.14, 3.18), (1.56, 0.48, 0.10))
            b_stone.box_bounds(xa, xb + 0.05, Y_NORTH - 0.48, Y_NORTH + 0.05, Z_LOW_PARAPET, Z_LOW_COPING)
        # Dark lower wing flat roof (Z = 5.15 m) + pale northern skylight/coping band (visible in aerial_cl50_crop.png!)
        b_roof_d.box_bounds(xa + (0.42 if w_lbl == "NW" else 0.0), xb - (0.0 if w_lbl == "NW" else 0.42), Y_STEP_N, Y_NORTH - 0.42, Z_LOW_ROOF - 0.12, Z_LOW_ROOF)
        b_roof_w.box_bounds(xa + 0.60, xb - 0.60, Y_NORTH - 3.60, Y_NORTH - 0.80, Z_LOW_ROOF + 0.005, Z_LOW_ROOF + 0.18)

    # 2. Tall Main North Walls stepping back at Y_STEP_N (over NW/NE lower roofs) and Y_NAVE_N (central nave) — STRICTLY BUTT-JOINTED!
    # West & East step-back north walls above the lower 1-story roofs (strictly between side walls & nave walls!)
    for xa, xb in ((X_WEST + 0.42, X_NAVE_W), (X_NAVE_E, X_EAST - 0.42)):
        b_brick.box_bounds(xa, xb, Y_STEP_N - 0.42, Y_STEP_N, Z_LOW_ROOF - 0.10, Z_GLASS_TOP)
        b_stone.box_bounds(xa, xb, Y_STEP_N - 0.42, Y_STEP_N + 0.06, Z_GLASS_TOP, Z_CORNICE_TOP)
        b_brick.box_bounds(xa, xb, Y_STEP_N - 0.42, Y_STEP_N, Z_CORNICE_TOP, Z_MAIN_PARAPET)
        b_stone.box_bounds(xa + 0.05, xb - 0.05, Y_STEP_N - 0.46, Y_STEP_N + 0.05, Z_MAIN_PARAPET, Z_MAIN_COPING)
    # Tall side return walls of central auditorium nave above lower roofs (at X = X_NAVE_W and X = X_NAVE_E, Y = Y_STEP_N - 0.42..Y_NAVE_N)
    for xn, sgn in ((X_NAVE_W, -1), (X_NAVE_E, 1)):
        x0, x1 = sorted([xn, xn - sgn * 0.42])
        b_brick.box_bounds(x0, x1, Y_STEP_N - 0.42, Y_NAVE_N, Z_LOW_ROOF - 0.10, Z_GLASS_TOP)
        b_stone.box_bounds(x0 - (0.06 if sgn < 0 else 0), x1 + (0.06 if sgn > 0 else 0), Y_STEP_N - 0.42, Y_NAVE_N + 0.06, Z_GLASS_TOP, Z_CORNICE_TOP)
        b_brick.box_bounds(x0, x1, Y_STEP_N - 0.42, Y_NAVE_N, Z_CORNICE_TOP, Z_MAIN_PARAPET)
        b_stone.box_bounds(x0 - 0.05, x1 + 0.05, Y_STEP_N - 0.46, Y_NAVE_N + 0.05, Z_MAIN_PARAPET, Z_MAIN_COPING)
    # Central Auditorium North Wall at Y = Y_NAVE_N (rises cleanly above lower roof Z_LOW_ROOF..Z_MAIN_COPING so Level 1 North corridor is 100% open!)
    for xa, xb in ((X_NAVE_W + 0.42, X_CONN_W), (X_CONN_E, X_NAVE_E - 0.42)):
        b_brick.box_bounds(xa, xb, Y_NAVE_N - 0.42, Y_NAVE_N, Z_LOW_ROOF - 0.10, Z_GLASS_TOP)
        b_stone.box_bounds(xa, xb, Y_NAVE_N - 0.42, Y_NAVE_N + 0.06, Z_GLASS_TOP, Z_CORNICE_TOP)
        b_brick.box_bounds(xa, xb, Y_NAVE_N - 0.42, Y_NAVE_N, Z_CORNICE_TOP, Z_MAIN_PARAPET)
        b_stone.box_bounds(xa + 0.05, xb - 0.05, Y_NAVE_N - 0.46, Y_NAVE_N + 0.05, Z_MAIN_PARAPET, Z_MAIN_COPING)
        # 1-story flat connector corridor strip between Y_NAVE_N and Y_NORTH (Z = 0..5.60 m, strictly butt-jointed!)
        b_stone.box_bounds(xa - 0.42 if xa < XC else xa, xb if xa < XC else xb + 0.42, Y_NORTH - 0.42, Y_NORTH + 0.03, Z_GROUND, 1.10)
        b_brick.box_bounds(xa - 0.42 if xa < XC else xa, xb if xa < XC else xb + 0.42, Y_NORTH - 0.42, Y_NORTH, 1.10, Z_LOW_PARAPET)
        b_stone.box_bounds(xa - 0.42 if xa < XC else xa, xb if xa < XC else xb + 0.42, Y_NORTH - 0.48, Y_NORTH + 0.05, Z_LOW_PARAPET, Z_LOW_COPING)
        b_roof_d.box_bounds(xa - 0.42 if xa < XC else xa, xb if xa < XC else xb + 0.42, Y_NAVE_N, Y_NORTH - 0.42, Z_LOW_ROOF - 0.12, Z_LOW_ROOF)

    # 3. North Center Peirce-Connector Portal Volume (X = -12.60..-4.72, Y = 16.55..18.93, Z = 0..10.96 m — 100% DISJOINT, ZERO overlap!)
    for xn, sgn in ((X_CONN_W, -1), (X_CONN_E, 1)):
        x0, x1 = sorted([xn, xn - sgn * 0.40])
        b_brick.box_bounds(x0, x1, Y_NAVE_N - 0.42, Y_NORTH - 0.40, Z_LOW_ROOF - 0.10, Z_GLASS_TOP)
        b_stone.box_bounds(x0 - (0.06 if sgn < 0 else 0), x1 + (0.06 if sgn > 0 else 0), Y_NAVE_N - 0.42, Y_NORTH - 0.40, Z_GLASS_TOP, Z_CORNICE_TOP)
        b_brick.box_bounds(x0, x1, Y_NAVE_N - 0.42, Y_NORTH - 0.40, Z_CORNICE_TOP, Z_MAIN_PARAPET)
        b_stone.box_bounds(x0 - 0.05, x1 + 0.05, Y_NAVE_N - 0.46, Y_NORTH - 0.45, Z_MAIN_PARAPET, Z_MAIN_COPING)
    # North connector facade with stacked Level 1 & Level 2 glazed doors built from 4 strictly disjoint masonry blocks (ZERO coplanar overlap!)
    x_dl, x_dr = XC - 1.84, XC + 1.84
    b_stone.box_bounds(X_CONN_W, x_dl, Y_NORTH - 0.40, Y_NORTH + 0.03, Z_GROUND, 1.10)
    b_stone.box_bounds(x_dr, X_CONN_E, Y_NORTH - 0.40, Y_NORTH + 0.03, Z_GROUND, 1.10)
    b_brick.box_bounds(X_CONN_W, x_dl, Y_NORTH - 0.40, Y_NORTH, 1.10, Z_GLASS_TOP)
    b_brick.box_bounds(x_dr, X_CONN_E, Y_NORTH - 0.40, Y_NORTH, 1.10, Z_GLASS_TOP)
    b_brick.box_bounds(x_dl, x_dr, Y_NORTH - 0.40, Y_NORTH, 2.65, 4.45)
    b_brick.box_bounds(x_dl, x_dr, Y_NORTH - 0.40, Y_NORTH, 7.10, Z_GLASS_TOP)
    b_stone.box_bounds(X_CONN_W - 0.06, X_CONN_E + 0.06, Y_NORTH - 0.40, Y_NORTH + 0.06, Z_GLASS_TOP, Z_CORNICE_TOP)
    b_brick.box_bounds(X_CONN_W, X_CONN_E, Y_NORTH - 0.40, Y_NORTH, Z_CORNICE_TOP, Z_MAIN_PARAPET)
    b_stone.box_bounds(X_CONN_W - 0.05, X_CONN_E + 0.05, Y_NORTH - 0.45, Y_NORTH + 0.05, Z_MAIN_PARAPET, Z_MAIN_COPING)
    # Level 1 & Level 2 Peirce-connector glazed double doors
    for z_d0, z_d1 in ((0.06, 2.65), (4.45, 7.10)):
        b_glass_clr.box((XC, Y_NORTH - 0.18, (z_d0 + z_d1) * 0.5), (3.55, 0.03, z_d1 - z_d0 - 0.16))
        for dx in (-10.46, -8.66, -6.84):
            b_bronze.box((dx, Y_NORTH - 0.18, (z_d0 + z_d1) * 0.5), (0.09, 0.16, z_d1 - z_d0))
        b_bronze.box((XC, Y_NORTH - 0.18, z_d1 - 0.05), (3.70, 0.16, 0.10))

    # --- G. Main High White Membrane Roof (Z = 10.18 m, exact LiDAR median 10.174 m!) + Aerial Details ---
    # 1. Curved South roof slab + main rectangular roof deck up to Y_STEP_N (ZERO coplanar overlap!)
    b_roof_w.arc_to_y_strip(X_WEST + 0.38, X_EAST - 0.38, -13.20, R_OUTER - 0.44, Z_MAIN_ROOF - 0.18, Z_MAIN_ROOF, segs=36)
    b_roof_w.box_bounds(X_WEST + 0.38, X_EAST - 0.38, -13.20, Y_STEP_N - 0.38, Z_MAIN_ROOF - 0.18, Z_MAIN_ROOF)
    # 2. Central Auditorium Nave North roof extension (X_NAVE_W..X_NAVE_E, Y_STEP_N..Y_NAVE_N)
    b_roof_w.box_bounds(X_NAVE_W + 0.38, X_NAVE_E - 0.38, Y_STEP_N - 0.40, Y_NAVE_N - 0.38, Z_MAIN_ROOF - 0.18, Z_MAIN_ROOF)
    # 3. North Center Peirce-Connector raised white roof cap (aerial_cl50_crop.png!)
    b_roof_w.box_bounds(X_CONN_W + 0.36, X_CONN_E - 0.36, Y_NAVE_N - 0.40, Y_NORTH - 0.36, Z_MAIN_ROOF + 0.08, Z_MAIN_ROOF + 0.28)
    # 4. Exact 2 N-S Roof Expansion-Joint Divider Seams (visible in aerial_cl50_crop.png at X_NAVE_W & X_NAVE_E!)
    for x_exp in (X_NAVE_W + 0.20, X_NAVE_E - 0.20):
        y_s = arc_y_at_x(x_exp, R_OUTER - 0.55)
        b_alum.box_bounds(x_exp - 0.10, x_exp + 0.10, y_s, Y_STEP_N - 0.40, Z_MAIN_ROOF, Z_MAIN_ROOF + 0.14)
    # 5. 6 Recessed Roof Drains + Compact South Roof Access Hatch + Low Exhaust Vents (aerial_cl50_crop.png!)
    for rx, ry in ((-26.2, -9.0), (-26.2, 4.5), (-15.5, -11.5), (-1.8, -11.5), (-15.5, 13.5), (-1.8, 13.5), (8.4, -9.0), (8.4, 4.5)):
        b_bronze.box((rx, ry, Z_MAIN_ROOF + 0.02), (0.48, 0.48, 0.05))
    # Compact South center roof hatch + small exhaust vent unit (visible in aerial_cl50_crop.png!)
    b_alum.box((-11.8, -12.6, Z_MAIN_ROOF + 0.28), (1.35, 1.95, 0.56))
    b_bronze.box((-11.8, -13.9, Z_MAIN_ROOF + 0.22), (0.95, 0.85, 0.44))

    for b in (b_brick, b_stone, b_stone_sm, b_col_brick, b_bronze, b_glass, b_glass_clr,
              b_soffit, b_walk, b_roof_w, b_roof_d, b_alum, b_led_dn):
        b.finish()


# ---------------------------------------------------------------------------
# 2. WALKABLE INTERIOR: LEVEL 1 (Vestibules, Concourse, 121/125/129, Restrooms, Support, Stairs)
# ---------------------------------------------------------------------------
def build_level1_interior(mats):
    b_tile = MeshBatch("CL50_L1_Floor_CheckerTile", mats["tile_checker"])
    b_rtile = MeshBatch("CL50_L1_Restroom_FloorTile", mats["restroom_tile"])
    b_cmu = MeshBatch("CL50_L1_Walls_TanCMU", mats["tan_cmu"])
    b_brick = MeshBatch("CL50_L1_Walls_Brick", mats["brick"])
    b_plaster = MeshBatch("CL50_L1_Walls_Plaster", mats["plaster"])
    b_col_sm = MeshBatch("CL50_L1_Round_Columns", mats["plaster"], smooth=True)
    b_ceil = MeshBatch("CL50_L1_Ceiling_Grid", mats["ceiling_grid"])
    b_trim = MeshBatch("CL50_L1_Baseboards_Trim", mats["dark_trim"])
    b_oak = MeshBatch("CL50_L1_Doors_Tables_Oak", mats["oak"])
    b_walnut = MeshBatch("CL50_L1_Frames_Walnut", mats["walnut"])
    b_red = MeshBatch("CL50_L1_Red_Concourse_Benches", mats["bench_red"])
    b_ped = MeshBatch("CL50_L1_Bench_Concrete_Pedestals", mats["limestone"], smooth=True)
    b_alum = MeshBatch("CL50_L1_Hardware_Handrails_Fountain", mats["aluminum"])
    b_chalk = MeshBatch("CL50_L1_Classrooms_Chalkboards", mats["chalkboard"])
    b_seat = MeshBatch("CL50_L1_Classroom_Chairs", mats["seat_burgundy"])
    b_porc = MeshBatch("CL50_L1_Restroom_Fixtures", mats["porcelain"])
    b_mir = MeshBatch("CL50_L1_Restroom_Mirrors", mats["mirror"])
    b_bronze = MeshBatch("CL50_L1_Plaques_Bronze", mats["bronze_statue"])
    b_gold = MeshBatch("CL50_L1_Plaques_Gold", mats["gold"])
    b_glass = MeshBatch("CL50_L1_Interior_Glass", mats["glass_clear"])
    b_led_tr = MeshBatch("CL50_L1_LED_Troffers", mats["led_troffer"])
    b_led_dn = MeshBatch("CL50_L1_LED_Downlights", mats["led_downlight"])
    b_exit = MeshBatch("CL50_L1_Exit_Signs", mats["exit_green"])

    # --- A. Level 1 Floor Slab (covers entire interior footprint at Z = 0.00..0.06 m, ZERO coplanar overlap!) ---
    b_tile.arc_to_y_strip(X_WEST + 0.42, X_EAST - 0.42, -13.00, R_L1_WALL - 0.34, 0.00, Z_L1_FL, segs=32)
    b_tile.box_bounds(X_WEST + 0.42, X_EAST - 0.42, -13.00, Y_STEP_N - 0.42, 0.00, Z_L1_FL)
    b_tile.box_bounds(X_WEST_N + 0.42, X_EAST_N - 0.42, Y_STEP_N - 0.42, Y_NORTH - 0.42, 0.00, Z_L1_FL)

    # Interior wall linings inset inside exterior walls (ZERO raw exterior red brick inside ANY room or stairwell!)
    # 1. Main East/West side walls: continuous full-height plaster in stairwell zone (Y=-9.0..-3.45, Z=0.06..8.92) + Level 1 elsewhere!
    for x_p0, x_p1, x_ext_s, sgn_s in (
        (X_WEST + 0.43, X_WEST + 0.49, X_WEST, -1),
        (X_EAST - 0.49, X_EAST - 0.43, X_EAST,  1),
    ):
        # South of stairwell (-12.90..-9.00) & North of stairwell (-3.45..Y_STEP_N-0.44) on Level 1 (up to Z_L1_CEIL+0.02!)
        b_plaster.box_bounds(x_p0, x_p1, -12.90, -9.00, Z_L1_FL, Z_L1_CEIL + 0.02)
        b_plaster.wall_y_with_openings(x_p0, x_p1, -3.45, Y_STEP_N - 0.42, Z_L1_FL, Z_L1_CEIL + 0.02, [(2.60, 3.24, Z_L1_FL, 2.66)])
        # Continuous full-height 2-story stairwell wall lining (-9.00..-3.45, Z_L1_FL..Z_L2_CEIL) cut cleanly around stairwell window!
        b_plaster.wall_y_with_openings(x_p0, x_p1, -9.00, -3.45, Z_L1_FL, Z_L2_CEIL + 0.02, [(-6.50, 2.22, 1.64, 8.30)])
        # 4-sided smooth painted plaster reveal liners + pale limestone sill stool around the punched stairwell window!
        rx0, rx1 = sorted([x_ext_s - sgn_s * 0.24, x_ext_s - sgn_s * 0.49])
        b_plaster.box_bounds(rx0, rx1, -7.62, -7.56, 1.64, 8.32)  # south jamb liner
        b_plaster.box_bounds(rx0, rx1, -5.44, -5.38, 1.64, 8.32)  # north jamb liner
        b_plaster.box_bounds(rx0, rx1, -7.62, -5.38, 8.28, 8.34)  # head liner
        b_ped.box_bounds(rx0, rx1, -7.64, -5.36, 1.60, 1.68)      # limestone sill stool
        # Plaster reveal liners around side triple-door exit alcove (Y = 1.00..4.20)
        b_plaster.box_bounds(rx0, rx1, 0.98, 1.04, Z_L1_FL, 2.66)
        b_plaster.box_bounds(rx0, rx1, 4.16, 4.22, Z_L1_FL, 2.66)
        b_plaster.box_bounds(rx0, rx1, 0.98, 4.22, 2.62, 2.68)
        # Glowing green EXIT sign above side triple-door exit!
        b_exit.box((x_ext_s - sgn_s * 0.65, 2.60, 2.86), (0.06, 0.44, 0.18))
    # 2. Lower 1-story NW & NE wing East/West/Step-in/North interior plaster linings (ZERO raw brick at Y_STEP_N or Y_NORTH!)
    b_plaster.box_bounds(X_WEST_N + 0.43, X_WEST_N + 0.49, Y_STEP_N - 0.42, Y_NORTH - 0.43, Z_L1_FL, Z_L1_CEIL + 0.02)
    b_plaster.box_bounds(X_EAST_N - 0.49, X_EAST_N - 0.43, Y_STEP_N - 0.42, Y_NORTH - 0.43, Z_L1_FL, Z_L1_CEIL + 0.02)
    b_plaster.box_bounds(X_WEST + 0.49, X_WEST_N + 0.43, Y_STEP_N - 0.48, Y_STEP_N - 0.42, Z_L1_FL, Z_L1_CEIL + 0.02)
    b_plaster.box_bounds(X_EAST_N - 0.43, X_EAST - 0.49, Y_STEP_N - 0.48, Y_STEP_N - 0.42, Z_L1_FL, Z_L1_CEIL + 0.02)
    b_plaster.wall_x_with_openings(X_WEST_N + 0.49, X_CONN_W, Y_NORTH - 0.48, Y_NORTH - 0.43, Z_L1_FL, Z_L1_CEIL + 0.02, [(-25.90, 3.04, Z_L1_FL, 2.62)])
    b_plaster.wall_x_with_openings(X_CONN_E, X_EAST_N - 0.49, Y_NORTH - 0.48, Y_NORTH - 0.43, Z_L1_FL, Z_L1_CEIL + 0.02, [(5.5, 1.44, 3.22, 4.08), (8.1, 1.44, 3.22, 4.08), (10.7, 1.44, 3.22, 4.08)])
    # 3. Smooth cream plaster interior lining along curved South wall inside Seminar Rooms 121/125/129 & SW/SE Cheek Walls + returns!
    b_plaster.arc_wall(-13.15, 13.15, R_L1_WALL - 0.42, R_L1_WALL - 0.37, Z_L1_FL, Z_L1_CEIL, segs=24)
    b_trim.arc_wall(-13.15, 13.15, R_L1_WALL - 0.435, R_L1_WALL - 0.42, Z_L1_FL, Z_L1_FL + 0.12, segs=24)
    b_plaster.arc_wall(-26.5, -21.25, R_L1_WALL - 0.74, R_L1_WALL - 0.69, Z_L1_FL, Z_L1_CEIL, segs=8)
    b_plaster.arc_wall(21.25, 26.5, R_L1_WALL - 0.74, R_L1_WALL - 0.69, Z_L1_FL, Z_L1_CEIL, segs=8)
    p_end_w = arc_pt(-26.75, R_L1_WALL - 0.49)
    p_end_e = arc_pt(26.75, R_L1_WALL - 0.49)
    b_plaster.box_bounds(X_WEST + 0.49, p_end_w.x + 0.15, p_end_w.y + 0.21, p_end_w.y + 0.26, Z_L1_FL, Z_L1_CEIL)
    b_plaster.box_bounds(p_end_e.x - 0.15, X_EAST - 0.49, p_end_e.y + 0.21, p_end_e.y + 0.26, Z_L1_FL, Z_L1_CEIL)
    # Glowing green EXIT signs inside SW & SE triple-door vestibules!
    for d_ex in (-17.6, 17.6):
        pe = arc_pt(d_ex, R_L1_WALL - 1.10, 2.82)
        b_exit.box(pe, (0.46, 0.06, 0.18), rot_z=math.radians(d_ex))

    # --- B. Level 1 Ceiling Grid (CUT cleanly around CL50 224 & SW/SE stairwells; extends FULL WIDTH to X_WEST/X_EAST so ZERO plenum brick shows!) ---
    b_ceil.arc_to_y_strip(X_WEST + 0.50, -25.40, -9.00, R_L1_WALL - 0.35, Z_L1_CEIL - 0.06, Z_L1_CEIL, segs=8)
    b_ceil.arc_to_y_strip(-25.40, 8.10, -5.40, R_L1_WALL - 0.35, Z_L1_CEIL - 0.06, Z_L1_CEIL, segs=24)
    b_ceil.arc_to_y_strip(8.10, X_EAST - 0.50, -9.00, R_L1_WALL - 0.35, Z_L1_CEIL - 0.06, Z_L1_CEIL, segs=8)
    # West wing ceiling: wide zone (-3.45..Y_STEP_N-0.44) flush to X_WEST+0.46 + stepped north zone (Y_STEP_N-0.44..Y_NORTH-0.46) flush to X_WEST_N+0.46!
    b_ceil.box_bounds(X_WEST + 0.46, X_NAVE_W + 0.15, -3.45, Y_STEP_N - 0.44, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    b_ceil.box_bounds(X_WEST_N + 0.46, X_NAVE_W + 0.15, Y_STEP_N - 0.44, Y_NORTH - 0.46, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    # East wing ceiling: wide zone (-3.45..Y_STEP_N-0.44) flush to X_EAST-0.46 + stepped north zone (Y_STEP_N-0.44..Y_NORTH-0.46) flush to X_EAST_N-0.46!
    b_ceil.box_bounds(X_NAVE_E - 0.15, X_EAST - 0.46, -3.45, Y_STEP_N - 0.44, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    b_ceil.box_bounds(X_NAVE_E - 0.15, X_EAST_N - 0.46, Y_STEP_N - 0.44, Y_NORTH - 0.46, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    # North corridor behind stage (Y = 14.2..18.4, X = -21.0..+3.7)
    b_ceil.box_bounds(X_NAVE_W + 0.15, X_NAVE_E - 0.15, 14.20, Y_NORTH - 0.46, Z_L1_CEIL - 0.06, Z_L1_CEIL)

    # --- C. Three Curved Ground-Level Seminar Classrooms (CL50 121, 125, 129 per Road School 2024 plan!) ---
    # Span along south curve from deg -13.0 to +13.0, depth R = 38.4 to R_L1_WALL - 0.38 (Y ≈ -8.6..-13.2)
    # Partition curved north corridor wall of rooms 121/125/129 with 3 framed oak classroom doorways!
    room_specs = [
        ("121", -13.0, -4.4, -10.5),
        ("125", -4.4,   4.4,  -1.8),
        ("129",  4.4,  13.0,   6.8),
    ]
    for r_id, d0, d1, d_door in room_specs:
        # North wall of classroom along arc R = 38.4 with door cutout (width ~1.8 deg)
        b_cmu.arc_wall(d0, d_door - 0.9, 38.25, 38.45, Z_L1_FL, Z_L1_CEIL, segs=6)
        b_cmu.arc_wall(d_door + 0.9, d1, 38.25, 38.45, Z_L1_FL, Z_L1_CEIL, segs=6)
        b_cmu.arc_wall(d_door - 0.9, d_door + 0.9, 38.25, 38.45, 2.30, Z_L1_CEIL, segs=2)  # transom wall above door
        # Oak classroom door frame & leaf
        pd = arc_pt(d_door, 38.35)
        rd = math.radians(d_door)
        b_walnut.box((pd.x, pd.y, 2.26), (1.30, 0.24, 0.08), rot_z=rd)
        b_oak.box((pd.x, pd.y, 1.15), (1.14, 0.06, 2.18), rot_z=rd)
        # Room number plaque beside door
        pp = arc_pt(d_door + 1.3, 38.20, 1.55)
        b_bronze.box(pp, (0.24, 0.03, 0.16), rot_z=rd)
        # Classroom interior: green chalkboard on south curved wall, instructor lectern, 3 rows of seminar tables & burgundy chairs, 2 native troffers!
        dm = (d0 + d1) * 0.5
        rm = math.radians(dm)
        p_cb = arc_pt(dm, R_L1_WALL - 0.48, 1.65)
        b_chalk.box(p_cb, (4.20, 0.05, 1.25), rot_z=rm)
        b_alum.box(arc_pt(dm, R_L1_WALL - 0.53, 1.01), (4.24, 0.10, 0.04), rot_z=rm)
        # Sculpted instructor lectern (recessed toe-kick, oak pedestal, sloped writing top & mic)
        p_lec = arc_pt(dm - 1.4, R_L1_WALL - 1.35)
        b_trim.box((p_lec.x, p_lec.y, 0.11), (0.68, 0.46, 0.10), rot_z=rm)
        b_oak.box((p_lec.x, p_lec.y, 0.62), (0.76, 0.50, 0.92), rot_z=rm)
        b_walnut.box((p_lec.x, p_lec.y, 1.10), (0.86, 0.58, 0.05), rot_z=rm)
        b_alum.cyl((p_lec.x + 0.20 * math.cos(rm), p_lec.y + 0.20 * math.sin(rm), 1.24), 0.008, 0.008, 0.24, segs=8)
        # 3 rows of student seminar tables & chairs (slim tubular legs + contoured thin shell chairs!)
        for row_i, r_row in enumerate((41.1, 40.0, 39.0)):
            for col_u in (-1.65, 0.0, 1.65):
                pt = arc_pt(dm, r_row) + Vector((col_u * math.cos(rm), col_u * math.sin(rm), 0.0))
                b_oak.box((pt.x, pt.y, 0.75), (1.42, 0.52, 0.035), rot_z=rm)
                for lu in (-0.60, 0.60):
                    for lv in (-0.18, 0.18):
                        plg = pt + Vector((lu * math.cos(rm) - lv * math.sin(rm), lu * math.sin(rm) + lv * math.cos(rm), 0.0))
                        b_alum.cyl((plg.x, plg.y, 0.40), 0.018, 0.018, 0.68, segs=8)
                # 2 contoured chairs per table with slim steel legs
                for ch_u in (-0.36, 0.36):
                    pc = pt + Vector((ch_u * math.cos(rm) - 0.44 * math.sin(rm), ch_u * math.sin(rm) + 0.44 * math.cos(rm), 0.0))
                    b_seat.box((pc.x, pc.y, 0.46), (0.42, 0.40, 0.035), rot_z=rm)
                    b_seat.box((pc.x - 0.19 * math.sin(rm), pc.y + 0.19 * math.cos(rm), 0.72), (0.40, 0.03, 0.34), rot_z=rm)
                    for clu in (-0.17, 0.17):
                        for clv in (-0.16, 0.16):
                            pl_c = pc + Vector((clu * math.cos(rm) - clv * math.sin(rm), clu * math.sin(rm) + clv * math.cos(rm), 0.0))
                            b_alum.cyl((pl_c.x, pl_c.y, 0.25), 0.012, 0.012, 0.39, segs=6)
        # Native 2x4 ceiling LED troffers inside each seminar room
        for tu in (-1.5, 1.5):
            pl = arc_pt(dm, 40.6) + Vector((tu * math.cos(rm), tu * math.sin(rm), Z_L1_CEIL - 0.07))
            b_led_tr.box(pl, (1.20, 0.58, 0.03), rot_z=rm)

    # Radial divider walls separating rooms 121/125/129 & their side end walls
    for d_div in (-13.0, -4.4, 4.4, 13.0):
        p0 = arc_pt(d_div, 38.35)
        p1 = arc_pt(d_div, R_L1_WALL - 0.36)
        pm = (p0 + p1) * 0.5
        b_plaster.box((pm.x, pm.y, (Z_L1_FL + Z_L1_CEIL) * 0.5), (0.18, (p1 - p0).length, Z_L1_CEIL - Z_L1_FL), rot_z=math.radians(d_div))

    # --- D. Level 1 Curved Concourse Corridor (R = 35.4..38.25, Slides 2, 3, 6!) ---
    # Smooth round cream concrete structural columns along the Level 1 corridor (Slide 6 bottom-left!)
    for d_col in (-14.5, -7.2, 0.0, 7.2, 14.5):
        pc = arc_pt(d_col, 36.85)
        b_col_sm.cyl((pc.x, pc.y, (Z_L1_FL + Z_L1_CEIL) * 0.5), 0.42, 0.42, Z_L1_CEIL - Z_L1_FL, segs=24)
        b_trim.cyl((pc.x, pc.y, Z_L1_FL + 0.06), 0.44, 0.44, 0.12, segs=24)
    # Iconic Red Modernist Benches on Round Pale Concrete Pedestals positioned STRICTLY on solid wall piers clear of doors 121/125/129 (INT-1!)
    # Doors are at -10.5 deg (121), -1.8 deg (125), +6.8 deg (129); solid piers sit cleanly at -6.7 deg, +2.1 deg, +10.6 deg!
    for d_bn in (-6.7, 2.1, 10.6):
        pb = arc_pt(d_bn, 37.75)
        rb = math.radians(d_bn)
        b_red.box((pb.x, pb.y, 0.50), (1.85, 0.52, 0.065), rot_z=rb)
        for su in (-0.78, 0.78):
            pp = pb + Vector((su * math.cos(rb), su * math.sin(rb), 0.0))
            b_ped.cyl((pp.x, pp.y, 0.27), 0.26, 0.26, 0.42, segs=22)

    # Signature Interior Feature Walls along the L1 Curved Concourse (North side = brick auditorium back wall at Y = -5.5 m!):
    b_brick.box_bounds(-21.1, 3.8, -5.65, -5.40, Z_L1_FL, Z_L2_FL)  # spans cleanly through slab zone to Z_L2_FL!
    b_trim.box_bounds(-21.1, 3.8, -5.68, -5.64, Z_L1_FL, Z_L1_FL + 0.12)
    # 1. President Steven C. Beering Framed Oil Portrait & Gold Goethe Quote Wall (INT-3: packed procedural Rembrandt oil portrait!)
    b_gold.box((-13.2, -5.675, 1.85), (1.08, 0.055, 1.38))      # outer stepped gold frame
    b_bronze.box((-13.2, -5.702, 1.85), (0.98, 0.025, 1.28))    # inner frame bevel shadow
    b_plaster.box((-13.2, -5.714, 1.85), (0.92, 0.018, 1.22))   # warm cream linen mat
    b_gold.box((-13.2, -5.722, 1.85), (0.78, 0.012, 1.06))      # gold inner fillet
    # UV-mapped oil portrait canvas mesh cleanly mounted flush inside frame (zero protruding primitives!)
    bm_p = bmesh.new()
    uv_lay = bm_p.loops.layers.uv.new("UVMap")
    cx_p, cy_p, cz_p, hw_p, hh_p = -13.2, -5.730, 1.85, 0.37, 0.51
    vp0 = bm_p.verts.new((cx_p - hw_p, cy_p, cz_p - hh_p))  # bottom-left (West)
    vp1 = bm_p.verts.new((cx_p + hw_p, cy_p, cz_p - hh_p))  # bottom-right (East)
    vp2 = bm_p.verts.new((cx_p + hw_p, cy_p, cz_p + hh_p))  # top-right (East)
    vp3 = bm_p.verts.new((cx_p - hw_p, cy_p, cz_p + hh_p))  # top-left (West)
    fp = bm_p.faces.new((vp0, vp1, vp2, vp3))               # (+X) x (+Z) = -Y (facing South into corridor!)
    for lp, uv in zip(fp.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv_lay].uv = uv
    me_p = bpy.data.meshes.new("CL50_L1_Beering_Portrait_Canvas")
    bm_p.to_mesh(me_p)
    bm_p.free()
    ob_p = bpy.data.objects.new("CL50_L1_Beering_Portrait_Canvas", me_p)
    asset.objects.link(ob_p)
    ob_p.data.materials.append(mats["beering_oil"])
    # Brass portrait nameplate below frame
    b_gold.box((-13.2, -5.675, 1.08), (0.48, 0.025, 0.085))
    add_font("CL50_Beering_Quote", "\"What you can dream you can do!\nBut you must begin!\"\nSTEVEN BEERING - PRESIDENT", (-13.2, -5.70, 2.86), 0.11, mats["gold"], rot_euler=(math.pi / 2.0, 0.0, 0.0), extrude=0.005)
    # 2. Class of 1950 Donors Wall (large oak-framed dark-bronze donor board with engraved gold name rows, Slide 3!) at center (-8.66, -5.68)
    b_oak.box((-8.66, -5.68, 1.88), (2.75, 0.06, 1.55))
    b_bronze.box((-8.66, -5.71, 1.88), (2.52, 0.04, 1.34))
    b_gold.box((-8.66, -5.73, 1.88), (2.42, 0.02, 1.24))
    b_bronze.box((-8.66, -5.74, 1.88), (2.34, 0.02, 1.16))
    for col_dx in (-0.75, 0.0, 0.75):
        for row_dz in (1.44, 1.54, 1.64, 1.74, 1.84):
            b_gold.box((-8.66 + col_dx, -5.752, row_dz), (0.58, 0.01, 0.045))
    add_font("CL50_Donors_Board_Title", "DONORS TO THE\nCLASS OF 1950 LECTURE HALL", (-8.66, -5.755, 2.18), 0.11, mats["gold"], rot_euler=(math.pi / 2.0, 0.0, 0.0), extrude=0.004)
    # 3. Distinguished Visionary Honorees Plaque Grid (Slide 3!) at center-east (-4.2, -5.68)
    for hx in (-5.6, -4.8, -4.0, -3.2, -2.4):
        for hz in (1.42, 1.92, 2.42):
            b_bronze.box((hx, -5.69, hz), (0.36, 0.03, 0.34))
            b_gold.box((hx + 0.08, -5.71, hz), (0.14, 0.02, 0.24))
    # 4. Recessed Stainless Drinking Fountain & Glass Bulletin Display Case (Slide 6!)
    b_alum.box((-17.5, -5.68, 1.02), (0.52, 0.36, 0.72))
    b_walnut.box((-19.4, -5.68, 1.78), (1.80, 0.10, 1.15))
    b_glass.box((-19.4, -5.74, 1.78), (1.68, 0.02, 1.02))

    # Native Ceiling Linear & Downlight Luminaires along entire L1 Curved Corridor & SW/SE Vestibules
    for d_l in range(-22, 24, 4):
        pl = arc_pt(d_l, 36.8, Z_L1_CEIL - 0.07)
        b_led_tr.box(pl, (1.30, 0.36, 0.03), rot_z=math.radians(d_l))
    for vx in (-23.8, 6.5):
        for vy in (-10.8, -7.8):
            b_led_tr.box((vx, vy, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))

    # --- E. SW & SE Grand Public Stairwells (Smooth Monolithic Painted-Plaster Soffits, ZERO Tear/Ridges! INT-2) ---
    def build_switchback_stair(cx, y_bot, y_top, dir_x=1):
        """Two-flight switchback terrazzo/concrete stair rising cleanly from Z_L1_FL (0.06) to Z_L2_FL (4.25)."""
        z_mid = (Z_L1_FL + Z_L2_FL) * 0.5  # 2.155 m
        y_land = y_top - 1.45
        # Mid-landing: smooth painted plaster underside slab + thin terrazzo tile top surface (strictly disjoint Z!)
        b_plaster.box_bounds(cx - 1.56, cx + 1.56, y_land - 0.01, y_top, z_mid - 0.22, z_mid - 0.04)
        b_tile.box_bounds(cx - 1.55, cx + 1.55, y_land, y_top, z_mid - 0.04, z_mid)
        # Flight 1 (outer side, going north from y_bot to y_land, Z: 0.06 -> 2.155)
        n_st = 12
        run_len = y_land - y_bot
        step_d = run_len / n_st
        step_h = (z_mid - Z_L1_FL) / n_st
        fx1 = cx + dir_x * 0.78
        fx2 = cx - dir_x * 0.78
        # Smooth monolithic painted-plaster sloped soffit slabs on b_plaster (0.24 m thick, 10 mm wider than treads -> ZERO step ridges, ZERO coplanar side tear!)
        def add_sloped_plaster_soffit(x_a, x_b, y0, z0, y1, z1, thick=0.24):
            bm = b_plaster.bm
            v0 = bm.verts.new((x_a, y0, z0))
            v1 = bm.verts.new((x_b, y0, z0))
            v2 = bm.verts.new((x_b, y1, z1))
            v3 = bm.verts.new((x_a, y1, z1))
            v4 = bm.verts.new((x_a, y0, max(0.005, z0 - thick)))
            v5 = bm.verts.new((x_b, y0, max(0.005, z0 - thick)))
            v6 = bm.verts.new((x_b, y1, max(0.005, z1 - thick)))
            v7 = bm.verts.new((x_a, y1, max(0.005, z1 - thick)))
            for f_vs in ((v0, v1, v2, v3), (v7, v6, v5, v4), (v0, v4, v5, v1), (v1, v5, v6, v2), (v2, v6, v7, v3), (v3, v7, v4, v0)):
                try:
                    bm.faces.new(f_vs)
                except ValueError:
                    pass
        # Top face sits cleanly at the exact inner tread throat; bottom face is 0.24 m below -> 100% smooth plaster underside!
        add_sloped_plaster_soffit(fx1 - 0.73, fx1 + 0.73, y_bot, Z_L1_FL + 0.01, y_land - 0.012, z_mid - 0.04, thick=0.24)
        add_sloped_plaster_soffit(fx2 - 0.73, fx2 + 0.73, y_land - 0.012, z_mid - 0.02, y_bot, Z_L2_FL - 0.03, thick=0.24)
        for k in range(n_st):
            ya = y_bot + k * step_d
            za = Z_L1_FL + (k + 1) * step_h
            # Treads strictly inset inside soffit X (fx ± 0.705) and strictly ABOVE soffit throat (za - step_h) -> ZERO protrusion or coplanar tear!
            b_tile.box_bounds(fx1 - 0.705, fx1 + 0.705, ya, ya + step_d, max(Z_L1_FL, za - step_h), za)
            # Flight 2 (inner side, returning south from y_land to y_bot, Z: 2.155 -> 4.25)
            yb = y_land - (k + 1) * step_d
            zb = z_mid + (k + 1) * step_h
            b_tile.box_bounds(fx2 - 0.705, fx2 + 0.705, yb, yb + step_d, zb - step_h, zb)
        # Continuous brushed-aluminum handrails + solid vertical stanchion posts grounded onto treads!
        b_alum.rod((cx, y_bot, Z_L1_FL + 0.95), (cx, y_land, z_mid + 0.95), 0.026)
        b_alum.rod((cx, y_land, z_mid + 0.95), (cx, y_bot, Z_L2_FL + 0.95), 0.026)
        b_alum.rod((fx1 + dir_x * 0.66, y_bot, Z_L1_FL + 0.95), (fx1 + dir_x * 0.66, y_land, z_mid + 0.95), 0.026)
        b_alum.rod((fx2 - dir_x * 0.66, y_land, z_mid + 0.95), (fx2 - dir_x * 0.66, y_bot, Z_L2_FL + 0.95), 0.026)
        for frac_p in (0.0, 0.33, 0.67, 1.0):
            yp1 = y_bot + frac_p * run_len
            zp1 = Z_L1_FL + frac_p * (z_mid - Z_L1_FL)
            b_alum.rod((cx, yp1, zp1), (cx, yp1, zp1 + 0.95), 0.018)
            b_alum.rod((fx1 + dir_x * 0.66, yp1, zp1), (fx1 + dir_x * 0.66, yp1, zp1 + 0.95), 0.018)
            yp2 = y_land - frac_p * run_len
            zp2 = z_mid + frac_p * (Z_L2_FL - z_mid)
            b_alum.rod((cx, yp2, zp2), (cx, yp2, zp2 + 0.95), 0.018)
            b_alum.rod((fx2 - dir_x * 0.66, yp2, zp2), (fx2 - dir_x * 0.66, yp2, zp2 + 0.95), 0.018)
        # Stairwell ceiling LED troffer at top
        b_led_tr.box((cx, (y_bot + y_top) * 0.5, Z_L2_CEIL - 0.08), (1.40, 0.60, 0.03))

    # SW Stairwell (X = -29.6..-25.8, Y = -9.2..-3.6) & SE Stairwell (X = +8.5..+12.3, Y = -9.2..-3.6)
    build_switchback_stair(-27.7, -8.8, -3.8, dir_x=-1)
    build_switchback_stair(10.4, -8.8, -3.8, dir_x=1)
    # Stairwell enclosure walls on North side separating stair from side rooms (leaving South open to concourse!)
    b_cmu.box_bounds(X_WEST + 0.45, -25.4, -3.65, -3.45, Z_L1_FL, Z_L2_CEIL)
    b_cmu.box_bounds(8.1, X_EAST - 0.45, -3.65, -3.45, Z_L1_FL, Z_L2_CEIL)

    # --- F. Level 1 East Wing: Rooms 115, 113, 102, Men's & Women's Restrooms, Room 108 (Road School 2024 plan!) ---
    # East Corridor partition wall cleanly punched with framed doorways for Rooms 115, 113 (wide side-exit entry), Women's, Men's, 108!
    east_doors = [
        (-1.50, 1.12, Z_L1_FL, 2.28),  # Room 115
        ( 2.60, 2.60, Z_L1_FL, 2.48),  # Room 113 East Triple-Door Entry Alcove (open portal to corridor!)
        ( 6.00, 1.12, Z_L1_FL, 2.28),  # Women's Restroom
        ( 9.20, 1.12, Z_L1_FL, 2.28),  # Men's Restroom
        (12.50, 1.12, Z_L1_FL, 2.28),  # Room 108
    ]
    b_cmu.wall_y_with_openings(6.40, 6.58, -3.45, 14.20, Z_L1_FL, Z_L1_CEIL, east_doors)
    for dy, dw, dz0, dz1 in east_doors:
        b_walnut.box((6.49, dy, dz1 - 0.04), (0.24, dw + 0.12, 0.08))
        b_walnut.box((6.49, dy - dw * 0.5, (dz0 + dz1) * 0.5), (0.24, 0.08, dz1 - dz0))
        b_walnut.box((6.49, dy + dw * 0.5, (dz0 + dz1) * 0.5), (0.24, 0.08, dz1 - dz0))
        if dw < 1.5:  # Single oak door leaf with brushed aluminum push/pull hardware + bronze room plaque
            b_oak.box((6.49, dy, (dz0 + dz1 - 0.06) * 0.5), (0.05, dw - 0.08, dz1 - dz0 - 0.08))
            b_alum.box((6.43, dy - 0.35, 1.05), (0.05, 0.16, 0.04))
            b_bronze.box((6.38, dy + dw * 0.5 + 0.22, 1.55), (0.03, 0.22, 0.16))
    # Partition walls between East rooms flush to exact exterior wall (X_EAST-0.48 south of Y_STEP_N, X_EAST_N-0.48 north!)
    for py_e in (0.4, 4.4, 7.6):
        b_plaster.box_bounds(6.58, X_EAST - 0.48, py_e - 0.08, py_e + 0.08, Z_L1_FL, Z_L1_CEIL)
    b_plaster.box_bounds(6.58, X_EAST_N - 0.48, 10.8 - 0.08, 10.8 + 0.08, Z_L1_FL, Z_L1_CEIL)
    b_plaster.wall_x_with_openings(6.58, X_EAST_N - 0.48, 14.12, 14.28, Z_L1_FL, Z_L1_CEIL, [(7.80, 1.16, Z_L1_FL, 2.28)])
    b_walnut.box((7.80, 14.20, 2.24), (1.26, 0.24, 0.08))
    b_oak.box((7.80, 14.20, 1.15), (1.08, 0.05, 2.18))
    # Corridor LED troffers along East & West corridors
    for cy_l in (-1.5, 2.0, 5.8, 9.2, 12.6, 16.2):
        b_led_tr.box((5.15, cy_l, Z_L1_CEIL - 0.07), (0.60, 1.25, 0.03))
        b_led_tr.box((-22.45, cy_l, Z_L1_CEIL - 0.07), (0.60, 1.25, 0.03))

    # Men's & Women's Restrooms (Y = 4.4..10.8, full width flush to East wall -> ZERO floor/ceiling gap!)
    b_rtile.box_bounds(6.58, X_EAST - 0.48, 4.48, Y_STEP_N - 0.46, Z_L1_FL + 0.005, Z_L1_FL + 0.025)
    b_rtile.box_bounds(6.58, X_EAST_N - 0.48, Y_STEP_N - 0.46, 10.72, Z_L1_FL + 0.005, Z_L1_FL + 0.025)
    for ry_base in (4.55, 7.68):
        # 3 raised toilet partition stalls (authentic Z = 0.28..2.02 m w/ floor-mounted chrome pilasters, door gaps & chrome latches!)
        for sx_i in range(3):
            sx = 7.4 + sx_i * 1.35
            b_walnut.box((sx, ry_base + 1.98, 1.15), (0.035, 1.42, 1.72))         # side divider panel (raised 28 cm off floor!)
            b_walnut.box((sx + 0.08, ry_base + 1.26, 1.06), (0.14, 0.04, 2.00))  # front pilaster post down to floor
            b_alum.box((sx + 0.08, ry_base + 1.26, 0.12), (0.15, 0.05, 0.12))    # stainless pilaster shoe
            b_walnut.box((sx + 0.70, ry_base + 1.26, 1.15), (0.96, 0.03, 1.70))  # inset stall door w/ crisp reveal gap
            b_alum.box((sx + 1.12, ry_base + 1.23, 1.12), (0.08, 0.03, 0.04))    # chrome latch
            b_porc.cyl((sx + 0.65, ry_base + 2.35, 0.24), 0.18, 0.20, 0.40, segs=14)
            b_porc.box((sx + 0.65, ry_base + 2.58, 0.56), (0.38, 0.18, 0.40))
            b_alum.cyl((sx + 0.65, ry_base + 2.58, 0.84), 0.022, 0.022, 0.22, segs=10)  # chrome flush valve
        # Stone counter vanity + recessed basin rims + chrome gooseneck faucets + framed mirror + soap dispensers!
        b_ped.box((9.2, ry_base + 0.36, 0.86), (3.4, 0.58, 0.08))
        b_ped.box((9.2, ry_base + 0.09, 0.96), (3.4, 0.04, 0.12))  # backsplash
        b_alum.box((9.2, ry_base + 0.075, 1.56), (3.28, 0.025, 1.02))  # brushed aluminum mirror frame
        b_mir.box((9.2, ry_base + 0.092, 1.56), (3.20, 0.015, 0.94))
        for sk_x in (8.0, 9.2, 10.4):
            b_porc.cyl((sk_x, ry_base + 0.38, 0.895), 0.23, 0.23, 0.02, segs=18)
            b_trim.cyl((sk_x, ry_base + 0.38, 0.904), 0.18, 0.18, 0.008, segs=18)  # dark basin depth
            b_alum.cyl((sk_x, ry_base + 0.16, 0.98), 0.018, 0.014, 0.18, segs=10)  # chrome faucet stem
            b_alum.rod((sk_x, ry_base + 0.16, 1.06), (sk_x, ry_base + 0.30, 1.02), 0.012, segs=8)  # spout
            b_alum.box((sk_x + 0.36, ry_base + 0.10, 1.18), (0.09, 0.08, 0.18))   # wall soap dispenser
        b_led_tr.box((9.2, ry_base + 1.45, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))

    # Rooms 115 (Coatroom/Prep, Y=-3.4..0.4), 108 (Classroom/Office, Y=10.8..14.2), 102 (NE Study, Y=14.2..18.4); Room 113 (Y=2.4) stays OPEN for East side triple-door entry!
    for rx_c, ry_c in ((9.2, -1.5), (9.2, 12.5), (9.2, 16.3)):
        b_oak.box((rx_c, ry_c, 0.76), (2.40, 1.10, 0.05))
        for lx in (-1.05, 1.05):
            for ly in (-0.42, 0.42):
                b_alum.box((rx_c + lx, ry_c + ly, 0.40), (0.05, 0.05, 0.70))
        for ch_x in (-0.75, 0.0, 0.75):
            for s_y in (-0.72, 0.72):
                b_seat.box((rx_c + ch_x, ry_c + s_y, 0.46), (0.44, 0.42, 0.05))
                b_seat.box((rx_c + ch_x, ry_c + s_y + (0.19 if s_y > 0 else -0.19), 0.72), (0.42, 0.05, 0.44))
        b_led_tr.box((rx_c, ry_c, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))
    b_led_tr.box((9.2, 2.6, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))  # East Entry Alcove light (unobstructed!)

    # --- G. Level 1 West Wing: Coatroom, Student Commons & 1U01 Lobby/Mechanical Suite (ZERO empty zones!) ---
    west_doors = [
        (-1.50, 1.12, Z_L1_FL, 2.28),  # West Coatroom
        ( 2.60, 2.60, Z_L1_FL, 2.48),  # West Triple-Door Side Entry Alcove (open portal to corridor!)
        ( 6.90, 1.12, Z_L1_FL, 2.28),  # Student Commons
        (11.80, 1.12, Z_L1_FL, 2.28),  # Room 1U01 Suite
    ]
    b_cmu.wall_y_with_openings(-23.80, -23.62, -3.45, 14.20, Z_L1_FL, Z_L1_CEIL, west_doors)
    for dy, dw, dz0, dz1 in west_doors:
        b_walnut.box((-23.71, dy, dz1 - 0.04), (0.24, dw + 0.12, 0.08))
        b_walnut.box((-23.71, dy - dw * 0.5, (dz0 + dz1) * 0.5), (0.24, 0.08, dz1 - dz0))
        b_walnut.box((-23.71, dy + dw * 0.5, (dz0 + dz1) * 0.5), (0.24, 0.08, dz1 - dz0))
        if dw < 1.5:
            b_oak.box((-23.71, dy, (dz0 + dz1 - 0.06) * 0.5), (0.05, dw - 0.08, dz1 - dz0 - 0.08))
            b_alum.box((-23.65, dy - 0.35, 1.05), (0.05, 0.16, 0.04))
            b_bronze.box((-23.60, dy + dw * 0.5 + 0.22, 1.55), (0.03, 0.22, 0.16))
    for py_w in (0.4, 4.4, 9.5):
        b_plaster.box_bounds(X_WEST_N + 0.46, -23.80, py_w - 0.08, py_w + 0.08, Z_L1_FL, Z_L1_CEIL)
    b_plaster.wall_x_with_openings(X_WEST_N + 0.46, -23.80, 14.12, 14.28, Z_L1_FL, Z_L1_CEIL, [(-25.90, 2.20, Z_L1_FL, 2.48)])
    for wx_c, wy_c in ((-26.6, -1.5), (-26.6, 6.9), (-26.6, 11.8)):
        b_oak.cyl((wx_c, wy_c, 0.76), 0.72, 0.72, 0.05, segs=22)
        b_alum.cyl((wx_c, wy_c, 0.40), 0.08, 0.08, 0.70, segs=12)
        for ka in range(4):
            a_ch = ka * math.pi / 2.0 + math.pi / 4.0
            b_seat.box((wx_c + 0.92 * math.cos(a_ch), wy_c + 0.92 * math.sin(a_ch), 0.46), (0.44, 0.44, 0.05), rot_z=a_ch)
        b_led_tr.box((wx_c, wy_c, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))
    # Clear open entry vestibule lights for West & NW entry alcoves (no tables blocking exit doors!)
    b_led_tr.box((-26.6, 2.6, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))
    b_led_tr.box((-25.9, 16.3, Z_L1_CEIL - 0.07), (1.20, 0.58, 0.03))

    # --- H. Level 1 North Corridor & Peirce Connector Hallway (Y = 14.2..18.4, X = -21.2..+3.88) ---
    for nx_l in (-18.0, -13.0, -8.66, -4.0, 0.8):
        b_led_tr.box((nx_l, 16.3, Z_L1_CEIL - 0.07), (1.25, 0.58, 0.03))
    # Benches along North Peirce-Connector Hallway
    for bx_n in (-15.0, -2.5):
        b_red.box((bx_n, 14.75, 0.50), (2.10, 0.52, 0.06))
        b_ped.cyl((bx_n - 0.90, 14.75, 0.27), 0.25, 0.25, 0.42, segs=18)
        b_ped.cyl((bx_n + 0.90, 14.75, 0.27), 0.25, 0.25, 0.42, segs=18)

    for b in (b_tile, b_rtile, b_cmu, b_brick, b_plaster, b_col_sm, b_ceil, b_trim, b_oak, b_walnut,
              b_red, b_ped, b_alum, b_chalk, b_seat, b_porc, b_mir, b_bronze, b_gold, b_glass, b_led_tr, b_led_dn, b_exit):
        b.finish()


# ---------------------------------------------------------------------------
# 3. GIANT TIERED LECTURE AUDITORIUM CL50 224 + REAR PROJECTION BOOTH (Levels 1-2!)
# ---------------------------------------------------------------------------
def build_auditorium_224(mats):
    b_carpet = MeshBatch("CL50_224_Tiered_Carpet_Deck", mats["carpet_dark"])
    b_walnut = MeshBatch("CL50_224_Tiered_Walnut_Tables", mats["walnut"])
    b_seat = MeshBatch("CL50_224_Burgundy_Seats", mats["seat_burgundy"])
    b_alum = MeshBatch("CL50_224_TableLegs_Rails_Trim", mats["aluminum"])
    b_cmu = MeshBatch("CL50_224_Acoustic_SideWalls", mats["tan_cmu"])
    b_oak = MeshBatch("CL50_224_Stage_Wood_Baffles", mats["oak"])
    b_ceil = MeshBatch("CL50_224_Sloped_Acoustic_Ceiling", mats["ceiling_grid"])
    b_chalk = MeshBatch("CL50_224_50ft_Chalkboard", mats["chalkboard"])
    b_screen = MeshBatch("CL50_224_Projection_Screens", mats["screen_white"])
    b_bronze = MeshBatch("CL50_224_Booth_Equipment", mats["bronze_metal"])
    b_glass = MeshBatch("CL50_224_Booth_Windows", mats["glass_clear"])
    b_led_tr = MeshBatch("CL50_224_Ceiling_LED_Troffers", mats["led_troffer"])
    b_av = MeshBatch("CL50_224_AV_Screens", mats["av_glow"])
    b_exit = MeshBatch("CL50_224_Exit_Signs", mats["exit_green"])
    b_gold = MeshBatch("CL50_224_Gold_Emblems", mats["gold"])
    b_trim = MeshBatch("CL50_224_Dark_Trim", mats["dark_trim"])

    # Exact trapezoidal plan of CL50 224 (grounded in Road School 2024 plan + Purdue 50-ft chalkboard spec!)
    # South rear (top row, Z = 4.25 m): Y = -5.40, X in [-21.00, +3.68] (half-width = 12.34 m)
    # North front (stage wall, Z = 0.25 m): Y = +14.00, X in [-16.26, -1.06] (half-width = 7.60 m -> 15.20 m = 50 ft!)
    y_back = -5.40
    y_front = 14.00
    hw_back = 12.34
    hw_front = 7.60

    def half_w_at(y):
        t = max(0.0, min(1.0, (y - y_back) / (y_front - y_back)))
        return hw_back + t * (hw_front - hw_back)

    # --- A. Trapezoidal Acoustic Enclosure Side Walls, Front Stage Wall & Rear Wall ---
    # Angled West & East trapezoidal auditorium walls (full height Z = 0.06..9.95 m) + warm-oak acoustic panels INSIDE + front side exit doors!
    for sgn in (-1, 1):
        p0 = (XC + sgn * hw_back, y_back)
        p1 = (XC + sgn * hw_front, y_front)
        p2 = (XC + sgn * (hw_front + 0.28), y_front)
        p3 = (XC + sgn * (hw_back + 0.28), y_back)
        b_cmu.poly_extrude([p0, p1, p2, p3], Z_L1_FL, 9.95)
        # Vertical slatted warm-oak acoustic wall baffles spaced cleanly INSIDE both angled auditorium walls!
        v_dir = Vector((p1[0] - p0[0], p1[1] - p0[1], 0.0))
        ang_w = math.atan2(v_dir.y, v_dir.x)
        # Inward normal pointing toward XC: for West (sgn=-1), +X; for East (sgn=+1), -X!
        in_nrm = Vector((v_dir.y, -v_dir.x, 0.0)).normalized() * (-sgn)
        for bi in range(8):
            frac = (bi + 0.5) / 9.0
            pb = Vector((p0[0] + v_dir.x * frac, p0[1] + v_dir.y * frac, 0.0)) + in_nrm * 0.06
            z_fl = 4.25 - frac * 3.85
            b_oak.box((pb.x, pb.y, (z_fl + 7.2) * 0.5), (0.72, 0.08, max(2.2, 7.2 - z_fl)), rot_z=ang_w)
        # Framed lower stage-side exit double doors on angled East & West walls near the front stage (clear of 50-ft chalkboard!)
        p_sd = Vector((p0[0] + v_dir.x * 0.90, p0[1] + v_dir.y * 0.90, 0.0)) + in_nrm * 0.04
        b_walnut.box((p_sd.x, p_sd.y, 1.38), (1.76, 0.10, 2.28), rot_z=ang_w)
        b_oak.box((p_sd.x + in_nrm.x * 0.03, p_sd.y + in_nrm.y * 0.03, 1.34), (1.60, 0.05, 2.18), rot_z=ang_w)
        b_trim.box((p_sd.x + in_nrm.x * 0.06, p_sd.y + in_nrm.y * 0.06, 1.34), (0.025, 0.02, 2.16), rot_z=ang_w)
        b_alum.box((p_sd.x + in_nrm.x * 0.08, p_sd.y + in_nrm.y * 0.08, 1.25), (1.28, 0.04, 0.04), rot_z=ang_w)
        b_exit.box((p_sd.x + in_nrm.x * 0.08, p_sd.y + in_nrm.y * 0.08, 2.74), (0.44, 0.06, 0.18), rot_z=ang_w)

    # North Front Stage Wall (Y = +14.00, full height Z = 0.06..9.95 m — 100% clean behind 50-ft chalkboard & dual screens!)
    b_cmu.box_bounds(XC - hw_front - 0.28, XC + hw_front + 0.28, y_front, y_front + 0.30, Z_L1_FL, 9.95)

    # South Rear Wall at Level 2 (Y = -5.40, Z = 4.25..9.45 m — stops cleanly at ceiling coffer 0 -> ZERO black overlap line!):
    rear_ops = [
        (-17.20, 1.92, Z_L2_FL, Z_L2_FL + 2.30),
        ( XC,    7.88, 5.45,    6.85),
        ( -0.10, 1.92, Z_L2_FL, Z_L2_FL + 2.30),
    ]
    b_cmu.wall_x_with_openings(XC - hw_back, XC + hw_back, y_back - 0.24, y_back, Z_L2_FL, 9.45, rear_ops)
    # Twin upper entrance sound-lock oak double doors w/ parting seams, vision lites, stainless push bars & glowing green EXIT signs!
    for dx_e in (-17.20, -0.10):
        b_walnut.box((dx_e, y_back - 0.12, Z_L2_FL + 2.26), (2.02, 0.28, 0.08))
        b_walnut.box((dx_e - 0.96, y_back - 0.12, Z_L2_FL + 1.15), (0.08, 0.28, 2.30))
        b_walnut.box((dx_e + 0.96, y_back - 0.12, Z_L2_FL + 1.15), (0.08, 0.28, 2.30))
        b_oak.box((dx_e - 0.46, y_back - 0.10, Z_L2_FL + 1.11), (0.89, 0.06, 2.20))
        b_oak.box((dx_e + 0.46, y_back - 0.10, Z_L2_FL + 1.11), (0.89, 0.06, 2.20))
        b_trim.box((dx_e, y_back - 0.10, Z_L2_FL + 1.11), (0.025, 0.07, 2.20))  # center parting seam
        for vx_d in (-0.28, 0.28):
            b_bronze.box((dx_e + vx_d, y_back - 0.10, Z_L2_FL + 1.56), (0.20, 0.075, 0.72))  # vision-lite frame
            b_glass.box((dx_e + vx_d, y_back - 0.10, Z_L2_FL + 1.56), (0.14, 0.082, 0.64))
        b_alum.box((dx_e, y_back + 0.02, Z_L2_FL + 1.05), (1.40, 0.04, 0.04))
        b_alum.box((dx_e, y_back - 0.22, Z_L2_FL + 1.05), (1.40, 0.04, 0.04))
        b_exit.box((dx_e, y_back + 0.06, Z_L2_FL + 2.58), (0.46, 0.06, 0.18))

    # --- B. Flat Front Teaching Stage + 50-ft Triple-Tier Green Chalkboard + Dual Projection Screens + Sculpted Crestron Lectern ---
    b_carpet.box_bounds(XC - hw_front, XC + hw_front, 9.60, y_front, Z_L1_FL, 0.25)
    # Raised hardwood instructor teaching stage platform (Y = 11.4..13.95, Z = 0.25..0.46 m) + dark nosing
    b_oak.box_bounds(XC - 6.80, XC + 6.80, 11.45, y_front - 0.05, 0.25, 0.46)
    b_trim.box_bounds(XC - 6.80, XC + 6.80, 11.43, 11.48, 0.43, 0.465)
    # Iconic 50-foot (14.4 m) Triple-Tier Sliding Dark-Green Chalkboard (Purdue CL50 224 signature spec!)
    b_chalk.box((XC, y_front - 0.06, 2.15), (14.40, 0.06, 2.15))
    b_alum.box((XC, y_front - 0.12, 1.06), (14.50, 0.14, 0.06))  # chalk tray
    b_alum.box((XC, y_front - 0.10, 3.24), (14.50, 0.10, 0.06))  # top rail
    for div_x in (-12.26, -8.66, -5.06):
        b_alum.box((div_x, y_front - 0.10, 2.15), (0.05, 0.08, 2.18))
    # Dual Giant Motorized White Projection Screens above chalkboard (Y = 13.72, Z = 3.55..6.45 m!)
    for sx_sc in (XC - 3.65, XC + 3.65):
        b_bronze.box((sx_sc, y_front - 0.22, 6.52), (5.30, 0.16, 0.16))  # screen casing
        b_screen.box((sx_sc, y_front - 0.22, 5.02), (5.10, 0.03, 2.90))
        b_bronze.box((sx_sc, y_front - 0.22, 3.56), (5.14, 0.05, 0.05))
    # Sculpted Instructor Crestron AV Lectern (recessed toe-kick, paneled walnut body, sloped writing lip, monitor, gooseneck mic, gold emblem!)
    lx_p, ly_p = XC - 1.45, 12.15
    b_trim.box((lx_p, ly_p, 0.52), (1.16, 0.62, 0.12))        # recessed toe-kick
    b_walnut.box((lx_p, ly_p, 1.02), (1.28, 0.70, 0.90))      # main walnut cabinet
    b_walnut.box((lx_p, ly_p, 1.50), (1.40, 0.80, 0.05))      # overhanging lectern deck
    b_walnut.box((lx_p, ly_p - 0.36, 1.58), (1.36, 0.05, 0.12))  # front modesty privacy lip
    b_gold.box((lx_p, ly_p - 0.365, 1.12), (0.34, 0.02, 0.26))   # front Purdue gold emblem plaque
    b_av.box((lx_p - 0.25, ly_p + 0.04, 1.56), (0.36, 0.24, 0.04))  # Crestron touchpanel
    b_bronze.box((lx_p + 0.32, ly_p + 0.06, 1.72), (0.48, 0.04, 0.30))  # instructor LCD monitor
    b_av.box((lx_p + 0.32, ly_p + 0.085, 1.72), (0.44, 0.015, 0.26))
    b_alum.cyl((lx_p + 0.32, ly_p + 0.06, 1.55), 0.02, 0.02, 0.12, segs=8)
    b_alum.rod((lx_p - 0.02, ly_p - 0.22, 1.52), (lx_p - 0.02, ly_p + 0.02, 1.82), 0.008, segs=8)  # gooseneck mic
    # Sculpted AV Demo Bench w/ document camera & dark rack front
    b_trim.box((XC + 1.85, 12.25, 0.51), (1.72, 0.64, 0.10))
    b_walnut.box((XC + 1.85, 12.25, 0.88), (1.84, 0.74, 0.66))
    b_walnut.box((XC + 1.85, 12.25, 1.24), (1.94, 0.82, 0.05))
    b_bronze.box((XC + 1.55, 12.25, 1.36), (0.36, 0.36, 0.16))  # doc cam
    b_alum.rod((XC + 1.55, 12.10, 1.44), (XC + 1.55, 12.28, 1.72), 0.014, segs=8)  # doc cam arm

    # --- C. 15 Stepped Seating Tiers + Continuous Walnut Fixed Writing Tables + ~420 Burgundy Seats (Slide 5!) ---
    # Cross-aisle walkway at rear Level 2 (Y = -5.40..-3.90, Z = 4.25 m)
    b_carpet.box_bounds(XC - hw_back, XC + hw_back, y_back, -3.85, 3.90, Z_L2_FL)
    n_tiers = 14
    y_t_start = -3.85
    y_t_end = 9.65
    tier_run = (y_t_end - y_t_start) / n_tiers  # ~0.964 m per tier
    z_t_top = 4.02
    z_t_bot = 0.42
    tier_drop = (z_t_top - z_t_bot) / (n_tiers - 1)  # ~0.277 m per tier

    for ti in range(n_tiers):
        ya = y_t_start + ti * tier_run
        yb = ya + tier_run
        zt = z_t_top - ti * tier_drop
        hw_a = half_w_at(ya) - 0.05
        hw_b = half_w_at(yb) - 0.05
        # Solid stepped carpeted riser deck (no floating thin plates!)
        b_carpet.poly_extrude([(XC - hw_a, ya), (XC + hw_a, ya), (XC + hw_b, yb), (XC - hw_b, yb)], max(Z_L1_FL, zt - 0.38), zt)

        # Divide each tier cleanly into 3 blocks separated by 2 intermediate radial aisles (width 1.15 m) & 2 outer aisles (width 1.15 m)
        hw_use = min(hw_a, hw_b) - 1.10
        aisle_x = hw_use * 0.42  # radial intermediate aisles
        blocks = [
            (XC - hw_use, XC - aisle_x - 0.58),        # Left wing seating block
            (XC - aisle_x + 0.58, XC + aisle_x - 0.58), # Center seating block
            (XC + aisle_x + 0.58, XC + hw_use),         # Right wing seating block
        ]
        y_table = yb - 0.24
        y_seat = ya + 0.34
        for bx0, bx1 in blocks:
            bw = bx1 - bx0
            if bw < 0.70:
                continue
            bxc = (bx0 + bx1) * 0.5
            # Continuous dark walnut writing tabletop + front modesty skirt (matching Slide 5!)
            b_walnut.box((bxc, y_table, zt + 0.74), (bw, 0.38, 0.04))
            b_walnut.box((bxc, y_table + 0.17, zt + 0.50), (bw, 0.03, 0.48))
            # Brushed aluminum table pedestal legs (matching Slide 5!)
            n_legs = max(2, int(bw / 1.6) + 1)
            for li in range(n_legs):
                lx = bx0 + 0.18 + (bw - 0.36) * li / max(1, n_legs - 1)
                b_alum.box((lx, y_table + 0.06, zt + 0.37), (0.045, 0.06, 0.72))
            # Burgundy contoured upholstered fixed auditorium seats (~0.56 m spacing -> ~415 total seats!)
            n_seats = max(1, int(bw / 0.58))
            for si in range(n_seats):
                sx = bx0 + 0.29 + (bw - 0.58) * si / max(1, n_seats - 1) if n_seats > 1 else bxc
                # Seat pedestal + contoured burgundy seat cushion + angled burgundy backrest
                b_alum.cyl((sx, y_seat, zt + 0.22), 0.03, 0.04, 0.42, segs=8)
                b_seat.box((sx, y_seat, zt + 0.45), (0.45, 0.42, 0.06))
                b_seat.box((sx, y_seat - 0.18, zt + 0.70), (0.44, 0.06, 0.46))

    # --- D. Stepped Acoustic Coffered Auditorium Ceiling + 25 Bright Native 2x4 LED Troffers (Slide 5!) ---
    # 5 stepped trapezoidal acoustic ceiling coffers fitted EXACTLY inside CL50 224 (starts at y_back+0.01 -> ZERO black rear wall overlap!)
    for ci in range(5):
        cy0 = (y_back + 0.01 if ci == 0 else y_back + ci * (y_front - y_back) / 5.0)
        cy1 = y_back + (ci + 1) * (y_front - y_back) / 5.0
        cz = 9.45 - ci * 0.36
        hw0 = half_w_at(cy0) + 0.04
        hw1 = half_w_at(cy1) + 0.04
        b_ceil.poly_extrude([(XC - hw0, cy0), (XC + hw0, cy0), (XC + hw1, cy1), (XC - hw1, cy1)], cz, cz + 0.14)
        # Vertical acoustic step riser closing the gap between adjacent ceiling coffers
        if ci > 0:
            b_ceil.box_bounds(XC - hw0, XC + hw0, cy0 - 0.05, cy0 + 0.05, cz + 0.02, cz + 0.38)
        # 5 bright native 2x4 LED troffer panels per coffer row (25 bright auditorium troffers!)
        chw_l = min(half_w_at(cy0), half_w_at(cy1)) - 1.4
        for li in range(5):
            lx = (XC - chw_l) + (2.0 * chw_l) * li / 4.0
            b_led_tr.box((lx, (cy0 + cy1) * 0.5, cz - 0.02), (1.35, 0.65, 0.03))
    # Stage spotlight wash LED bar over 50-ft chalkboard
    b_led_tr.box((XC, 12.90, 7.65), (12.0, 0.35, 0.04))

    # --- E. Rear Elevated Projection & AV Control Booth (Y = -8.0..-5.4, X = -12.6..-4.72, Z = 4.25..7.25 m) ---
    # Walls stop cleanly at Z = 7.25 m directly UNDER the 7.25..7.40 ceiling cap (ZERO black coplanar bar in Level 2 concourse!)
    b_cmu.box_bounds(-12.60, -12.40, -7.90, y_back - 0.24, Z_L2_FL, 7.25)
    b_cmu.box_bounds(-4.92, -4.72, -7.90, y_back - 0.24, Z_L2_FL, 7.25)
    # South booth wall punched with framed technician access door at X = -11.35!
    b_cmu.wall_x_with_openings(-12.60, -4.72, -8.10, -7.90, Z_L2_FL, 7.25, [(-11.35, 1.02, Z_L2_FL, Z_L2_FL + 2.22)])
    b_walnut.box((-11.35, -8.00, Z_L2_FL + 2.18), (1.10, 0.24, 0.08))
    b_oak.box((-11.35, -8.00, Z_L2_FL + 1.09), (0.94, 0.05, 2.14))
    b_alum.box((-11.00, -8.13, Z_L2_FL + 1.02), (0.14, 0.05, 0.04))
    b_ceil.box_bounds(-12.60, -4.72, -8.10, y_back - 0.24, 7.25, 7.40)
    # 3 Projection / Observation Windows looking straight out over the tiered seating onto the stage!
    b_glass.box((XC, y_back - 0.10, 6.15), (7.60, 0.03, 1.32))
    for wx in (-12.50, -10.00, -7.32, -4.82):
        b_bronze.box((wx, y_back - 0.10, 6.15), (0.10, 0.18, 1.42))
    b_bronze.box((XC, y_back - 0.10, 5.48), (7.80, 0.18, 0.08))
    b_bronze.box((XC, y_back - 0.10, 6.82), (7.80, 0.18, 0.08))
    # Inside Booth: Dual detailed 4K cinema projectors (louvered rear cooling grilles, status LCD, handles, telescoping lenses!), AV fader console & dual monitors (INT-3!)
    b_walnut.box((XC, -6.30, Z_L2_FL + 0.85), (5.60, 0.85, 0.06))
    for px in (XC - 1.55, XC + 1.55):
        b_bronze.box((px, -6.10, Z_L2_FL + 1.15), (0.58, 0.72, 0.32))  # main cinema projector chassis
        b_alum.box((px, -6.10, Z_L2_FL + 1.32), (0.54, 0.66, 0.025))   # chamfered silver top lid
        b_trim.box((px, -6.10, Z_L2_FL + 0.94), (0.48, 0.60, 0.08))    # vibration-isolated base mount
        # Rear panel detail facing inside booth (Y = -6.46): cooling exhaust louvers, illuminated touch LCD, status LED & handles!
        for vz_i in range(5):
            b_trim.box((px - 0.12, -6.465, Z_L2_FL + 1.05 + vz_i * 0.042), (0.24, 0.015, 0.022))  # cooling louver fins
        b_trim.box((px + 0.14, -6.465, Z_L2_FL + 1.18), (0.18, 0.015, 0.13))  # rear LCD bezel
        b_av.box((px + 0.14, -6.475, Z_L2_FL + 1.18), (0.14, 0.008, 0.09))    # glowing status touchpanel
        b_exit.box((px + 0.10, -6.472, Z_L2_FL + 1.06), (0.025, 0.01, 0.025)) # green power status LED
        b_alum.box((px + 0.18, -6.472, Z_L2_FL + 1.06), (0.07, 0.02, 0.03))   # SDI/power patch port
        for hx_s in (-0.24, 0.24):
            b_alum.rod((px + hx_s, -6.49, Z_L2_FL + 1.08), (px + hx_s, -6.49, Z_L2_FL + 1.24), 0.010, segs=8)  # rear carry handles
        # Front stepped multi-ring telescoping cinema projection lens facing auditorium
        b_trim.cyl((px, -5.70, Z_L2_FL + 1.15), 0.13, 0.12, 0.10, segs=20, rot_euler=(math.pi / 2.0, 0.0, 0.0))
        b_alum.cyl((px, -5.62, Z_L2_FL + 1.15), 0.105, 0.095, 0.12, segs=20, rot_euler=(math.pi / 2.0, 0.0, 0.0))
        b_glass.cyl((px, -5.55, Z_L2_FL + 1.15), 0.085, 0.085, 0.02, segs=20, rot_euler=(math.pi / 2.0, 0.0, 0.0))
    b_bronze.box((-11.6, -7.20, Z_L2_FL + 1.05), (0.72, 0.72, 2.00))  # AV equipment rack
    b_trim.box((XC, -6.36, Z_L2_FL + 0.93), (1.10, 0.44, 0.08))       # audio mixing fader deck
    for f_i in range(8):
        b_alum.box((XC - 0.42 + f_i * 0.12, -6.38, Z_L2_FL + 0.985), (0.022, 0.18, 0.02))  # console fader sliders
    for mx_b in (XC - 0.36, XC + 0.36):
        b_bronze.box((mx_b, -6.18, Z_L2_FL + 1.16), (0.54, 0.04, 0.34))
        b_av.box((mx_b, -6.205, Z_L2_FL + 1.16), (0.49, 0.015, 0.29))
        b_alum.cyl((mx_b, -6.18, Z_L2_FL + 0.95), 0.02, 0.02, 0.12, segs=8)
    b_led_tr.box((XC, -6.70, 7.20), (2.40, 0.50, 0.03))

    for b in (b_carpet, b_walnut, b_seat, b_alum, b_cmu, b_oak, b_ceil, b_chalk,
              b_screen, b_bronze, b_glass, b_led_tr, b_av, b_exit, b_gold, b_trim):
        b.finish()


# ---------------------------------------------------------------------------
# 4. LEVEL 2 PANORAMIC CURVED GLASS CONCOURSE + "THE WAY IT WAS" STATUE + UPPER GALLERIES
# ---------------------------------------------------------------------------
def build_level2_concourse_and_statue(mats):
    b_tile = MeshBatch("CL50_L2_Floor_CheckerTile", mats["tile_checker"])
    b_ceil = MeshBatch("CL50_L2_Ceiling_Acoustic", mats["ceiling_grid"])
    b_cmu = MeshBatch("CL50_L2_Interior_TanCMU", mats["tan_cmu"])
    b_plaster = MeshBatch("CL50_L2_Interior_Plaster", mats["plaster"])
    b_trim = MeshBatch("CL50_L2_Baseboards", mats["dark_trim"])
    b_red = MeshBatch("CL50_L2_Red_Concourse_Benches", mats["bench_red"])
    b_ped = MeshBatch("CL50_L2_Bench_Concrete_Pedestals", mats["limestone"], smooth=True)
    b_oak = MeshBatch("CL50_L2_Study_Tables_Oak", mats["oak"])
    b_seat = MeshBatch("CL50_L2_Lounge_Chairs", mats["seat_burgundy"])
    b_alum = MeshBatch("CL50_L2_Guardrails_Fixtures", mats["aluminum"])
    b_bronze = MeshBatch("CL50_L2_Statue_TheWayItWas", mats["bronze_statue"], smooth=True)
    b_bench_st = MeshBatch("CL50_L2_Statue_Bench_Plaque", mats["bronze_statue"])
    b_gold = MeshBatch("CL50_L2_Statue_GoldPlaque", mats["gold"])
    b_led_lin = MeshBatch("CL50_L2_Linear_Pendant_LEDs", mats["led_linear"])
    b_led_tr = MeshBatch("CL50_L2_Gallery_Troffers", mats["led_troffer"])

    # --- A. Level 2 Concrete/Checkerboard Floor Slab (EXACT NON-OVERLAPPING CUTOUTS around CL50 224 AND SW/SE Stairwells!) ---
    # 1. Sweeping Panoramic Curved South Concourse Slab:
    #    - West stairwell front landing (X = -29.87..-25.40): curved glass north to Y = -9.00 ONLY (SW stairwell Y=-9.0..-3.45 is 100% OPEN!)
    #    - Central sweeping concourse (X = -25.40..+8.10): curved glass north to Y = -5.40 (right up to auditorium rear wall!)
    #    - East stairwell front landing (X = +8.10..+12.55): curved glass north to Y = -9.00 ONLY (SE stairwell Y=-9.0..-3.45 is 100% OPEN!)
    b_tile.arc_to_y_strip(X_WEST + 0.44, -25.40, -9.00, R_GLASS - 0.04, Z_L2_SLAB_BOT, Z_L2_FL, segs=8)
    b_tile.arc_to_y_strip(-25.40, 8.10, -5.40, R_GLASS - 0.04, Z_L2_SLAB_BOT, Z_L2_FL, segs=26)
    b_tile.arc_to_y_strip(8.10, X_EAST - 0.44, -9.00, R_GLASS - 0.04, Z_L2_SLAB_BOT, Z_L2_FL, segs=8)
    # 2. West & East Upper Concourse Galleries fitted flush against the angled trapezoidal auditorium side walls!
    def _aud_hw(y):
        t = max(0.0, min(1.0, (y - (-5.40)) / (14.00 - (-5.40))))
        return 12.34 + t * (7.60 - 12.34)

    y_g0, y_g1 = -3.45, Y_STEP_N - 0.44
    b_tile.poly_extrude([
        (X_WEST + 0.44, y_g0), (XC - _aud_hw(y_g0) - 0.24, y_g0),
        (XC - _aud_hw(y_g1) - 0.24, y_g1), (X_WEST + 0.44, y_g1)
    ], Z_L2_SLAB_BOT, Z_L2_FL)
    b_tile.poly_extrude([
        (XC + _aud_hw(y_g0) + 0.24, y_g0), (X_EAST - 0.44, y_g0),
        (X_EAST - 0.44, y_g1), (XC + _aud_hw(y_g1) + 0.24, y_g1)
    ], Z_L2_SLAB_BOT, Z_L2_FL)
    # Narrow connecting corridor strip on inner side of SW/SE stairwells (Y = -5.40..-3.45, X = -25.40..-21.0 and +3.7..+8.10)
    b_tile.poly_extrude([
        (-25.40, -5.40), (XC - _aud_hw(-5.40) - 0.24, -5.40),
        (XC - _aud_hw(y_g0) - 0.24, y_g0), (-25.40, y_g0)
    ], Z_L2_SLAB_BOT, Z_L2_FL)
    b_tile.poly_extrude([
        (XC + _aud_hw(-5.40) + 0.24, -5.40), (8.10, -5.40),
        (8.10, y_g0), (XC + _aud_hw(y_g0) + 0.24, y_g0)
    ], Z_L2_SLAB_BOT, Z_L2_FL)
    # 3. North Peirce-Connector Level 2 Hallway (X = -12.2..-5.1, Y = 14.2..18.5)
    b_tile.box_bounds(X_CONN_W + 0.40, X_CONN_E - 0.40, 14.20, Y_NORTH - 0.42, Z_L2_SLAB_BOT, Z_L2_FL)

    # Low dark-bronze architectural perimeter convector sill along bottom of Level 2 curved curtain-wall glass!
    b_trim.arc_wall(-26.0, 26.0, R_GLASS - 0.26, R_GLASS - 0.04, Z_L2_FL, Z_SPANDREL_TOP, segs=36)

    # Interior Level 2 wall plaster linings (stairwell zone Y=-9.0..-3.45 already lined seamlessly by continuous 2-story lining!)
    for xp0, xp1 in ((X_WEST + 0.43, X_WEST + 0.49), (X_EAST - 0.49, X_EAST - 0.43)):
        b_plaster.box_bounds(xp0, xp1, -12.90, -9.00, Z_L2_FL, Z_L2_CEIL + 0.02)
        b_plaster.box_bounds(xp0, xp1, -3.45, Y_STEP_N - 0.44, Z_L2_FL, Z_L2_CEIL + 0.02)
    b_plaster.box_bounds(X_WEST + 0.46, XC - _aud_hw(y_g1) - 0.24, Y_STEP_N - 0.50, Y_STEP_N - 0.44, Z_L2_FL, Z_L2_CEIL + 0.02)
    b_plaster.box_bounds(XC + _aud_hw(y_g1) + 0.24, X_EAST - 0.46, Y_STEP_N - 0.50, Y_STEP_N - 0.44, Z_L2_FL, Z_L2_CEIL + 0.02)

    # Code-compliant brushed-aluminum safety guardrails around the OPEN SW & SE Level 2 stairwell drops (leaving Flight 2 landing open!)
    # SW stair: Flight 1 open drop is X=-29.6..-27.7 at Y=-9.00; inner side guard at X=-25.40 from Y=-9.00..-3.45!
    # SE stair: Flight 1 open drop is X=+10.4..+12.3 at Y=-9.00; inner side guard at X=+8.10 from Y=-9.00..-3.45!
    for gx0, gx1, x_side in ((-29.6, -27.7, -25.40), (10.4, 12.3, 8.10)):
        b_alum.rod((gx0, -9.00, Z_L2_FL + 1.05), (gx1, -9.00, Z_L2_FL + 1.05), 0.025)
        b_alum.rod((gx0, -9.00, Z_L2_FL + 0.55), (gx1, -9.00, Z_L2_FL + 0.55), 0.018)
        for px in (gx0, (gx0 + gx1) * 0.5, gx1):
            b_alum.rod((px, -9.00, Z_L2_FL), (px, -9.00, Z_L2_FL + 1.05), 0.022)
        b_alum.rod((x_side, -9.00, Z_L2_FL + 1.05), (x_side, -3.45, Z_L2_FL + 1.05), 0.025)
        b_alum.rod((x_side, -9.00, Z_L2_FL + 0.55), (x_side, -3.45, Z_L2_FL + 0.55), 0.018)
        for py_r in (-9.00, -7.15, -5.30, -3.45):
            b_alum.rod((x_side, py_r, Z_L2_FL), (x_side, py_r, Z_L2_FL + 1.05), 0.022)

    # --- B. Level 2 Acoustic Ceiling (stops cleanly at South face of rear auditorium wall y = -5.65 -> ZERO black overlap line inside CL50 224!) ---
    b_ceil.arc_to_y_strip(X_WEST + 0.44, X_EAST - 0.44, -5.65, R_GLASS - 0.04, Z_L2_CEIL, Z_L2_CEIL + 0.10, segs=36)
    b_ceil.poly_extrude([
        (X_WEST + 0.44, -5.65), (XC - _aud_hw(-5.40) - 0.24, -5.65),
        (XC - _aud_hw(y_g1) - 0.24, y_g1), (X_WEST + 0.44, y_g1)
    ], Z_L2_CEIL, Z_L2_CEIL + 0.10)
    b_ceil.poly_extrude([
        (XC + _aud_hw(-5.40) + 0.24, -5.65), (X_EAST - 0.44, -5.65),
        (X_EAST - 0.44, y_g1), (XC + _aud_hw(y_g1) + 0.24, y_g1)
    ], Z_L2_CEIL, Z_L2_CEIL + 0.10)
    b_ceil.box_bounds(X_CONN_W + 0.40, X_CONN_E - 0.40, 14.20, Y_NORTH - 0.42, Z_L2_CEIL, Z_L2_CEIL + 0.10)

    # Parallel radial linear pendant LED light bars running perpendicular to the curved glass window wall (Slide 6 top-right!)
    for d_bar in range(-22, 24, 4):
        rb = math.radians(d_bar)
        pb = arc_pt(d_bar, 43.2, Z_L2_CEIL - 0.24)
        b_alum.box(pb + Vector((0, 0, 0.05)), (0.16, 4.60, 0.08), rot_z=rb)
        b_led_lin.box(pb, (0.12, 4.48, 0.04), rot_z=rb)
        # Pendant suspension rods
        for r_rod in (41.4, 45.0):
            pr = arc_pt(d_bar, r_rod)
            b_alum.rod((pr.x, pr.y, Z_L2_CEIL - 0.20), (pr.x, pr.y, Z_L2_CEIL), 0.012)

    # --- C. Iconic Red Modernist Benches on Round Pale Concrete Pedestals along Level 2 Glass Wall (Slide 6!) ---
    for d_bn in (-17.5, -8.8, 8.8, 17.5):
        pb = arc_pt(d_bn, 45.45)
        rb = math.radians(d_bn)
        b_red.box((pb.x, pb.y, Z_L2_FL + 0.45), (3.40, 0.56, 0.07), rot_z=rb)
        for su in (-1.52, 1.52):
            pp = pb + Vector((su * math.cos(rb), su * math.sin(rb), 0.0))
            b_ped.cyl((pp.x, pp.y, Z_L2_FL + 0.22), 0.30, 0.30, 0.44, segs=22)

    # --- D. Iconic 700-lb Bronze Statue "THE WAY IT WAS" (Museum-Sculpted Bronze Figures + Slatted Campus Bench! Slide 4!) ---
    sx, sy, sz = XC, -15.10, Z_L2_FL
    # Low beveled pale limestone plinth base
    b_ped.box((sx, sy, sz + 0.045), (2.75, 1.48, 0.09))
    b_ped.box((sx, sy, sz + 0.095), (2.62, 1.36, 0.03))
    # Authentic Slatted Cast-Bronze Purdue Campus Park Bench (5 seat slats, 4 angled backrest slats, curved armrest scrolls & legs!)
    for i_sl in range(5):
        ys_sl = sy - 0.08 + i_sl * 0.10
        zs_sl = sz + 0.50 - abs(i_sl - 2) * 0.008
        b_bench_st.box((sx, ys_sl, zs_sl), (2.06, 0.075, 0.032))
    for i_bk in range(4):
        yb_sl = sy + 0.34 + i_bk * 0.025
        zb_sl = sz + 0.62 + i_bk * 0.105
        b_bench_st.box((sx, yb_sl, zb_sl), (2.06, 0.032, 0.075))
    for bx in (-0.86, 0.0, 0.86):
        b_bench_st.rod((sx + bx, sy - 0.08, sz + 0.11), (sx + bx, sy - 0.04, sz + 0.50), 0.028, segs=10)
        b_bench_st.rod((sx + bx, sy + 0.34, sz + 0.11), (sx + bx, sy + 0.32, sz + 0.50), 0.028, segs=10)
        b_bench_st.rod((sx + bx, sy + 0.32, sz + 0.50), (sx + bx, sy + 0.42, sz + 0.96), 0.024, segs=10)
    for bx_a in (-0.98, 0.98):
        b_bench_st.rod((sx + bx_a, sy - 0.06, sz + 0.50), (sx + bx_a, sy - 0.06, sz + 0.68), 0.022, segs=10)
        b_bench_st.rod((sx + bx_a, sy - 0.06, sz + 0.68), (sx + bx_a, sy + 0.35, sz + 0.72), 0.024, segs=10)

    # Sculpted Bronze Seated 1950 Female Student (East half of bench, flared pleated skirt, cardigan, bob hair, lap notebook, conversing!)
    fx, fy = sx + 0.46, sy + 0.08
    # Flared pleated 1950s skirt (3 overlapping smooth sculpted volumes for organic drape!)
    b_bronze.cyl((fx, fy - 0.02, sz + 0.58), 0.24, 0.16, 0.22, segs=22)
    b_bronze.cyl((fx, fy + 0.03, sz + 0.75), 0.17, 0.115, 0.20, segs=22)
    b_bronze.sphere((fx, fy - 0.04, sz + 0.56), 0.16, scale_vec=(1.25, 1.15, 0.65))  # lap drape
    # Cinched waist, tailored cardigan bodice & rounded shoulders
    b_bronze.cyl((fx, fy + 0.06, sz + 0.96), 0.11, 0.135, 0.26, segs=20)
    b_bronze.sphere((fx, fy + 0.06, sz + 1.09), 0.145, scale_vec=(1.28, 0.76, 0.72))  # rounded shoulders
    b_bronze.cyl((fx, fy + 0.05, sz + 1.21), 0.048, 0.045, 0.11, segs=14)             # neck
    # Sculpted head turned slightly West toward male classmate + 1950s coiffed wavy bob hair
    b_bronze.sphere((fx - 0.01, fy + 0.04, sz + 1.34), 0.098, scale_vec=(0.90, 1.02, 1.14))
    b_bronze.sphere((fx + 0.02, fy + 0.08, sz + 1.35), 0.105, scale_vec=(1.08, 1.02, 0.96))  # bob hair crown
    b_bronze.sphere((fx + 0.04, fy + 0.08, sz + 1.25), 0.085, scale_vec=(1.15, 0.85, 0.65))  # flipped hair curl
    # Graceful calves & saddle shoes resting on plinth
    b_bronze.rod((fx - 0.07, fy - 0.14, sz + 0.52), (fx - 0.12, fy - 0.26, sz + 0.15), 0.042, segs=12)
    b_bronze.rod((fx + 0.07, fy - 0.14, sz + 0.52), (fx + 0.04, fy - 0.28, sz + 0.15), 0.042, segs=12)
    b_bronze.sphere((fx - 0.13, fy - 0.30, sz + 0.14), 0.05, scale_vec=(0.7, 1.45, 0.6))
    b_bronze.sphere((fx + 0.03, fy - 0.32, sz + 0.14), 0.05, scale_vec=(0.7, 1.45, 0.6))
    # Bent articulated arms + open textbook on her lap
    b_bronze.rod((fx - 0.15, fy + 0.04, sz + 1.10), (fx - 0.25, fy - 0.02, sz + 0.94), 0.036, segs=12)
    b_bronze.rod((fx - 0.25, fy - 0.02, sz + 0.94), (fx - 0.42, fy - 0.06, sz + 1.02), 0.030, segs=12)
    b_bronze.rod((fx + 0.15, fy + 0.04, sz + 1.10), (fx + 0.18, fy - 0.04, sz + 0.90), 0.036, segs=12)
    b_bronze.rod((fx + 0.18, fy - 0.04, sz + 0.90), (fx + 0.02, fy - 0.12, sz + 0.78), 0.030, segs=12)
    b_bench_st.box((fx - 0.02, fy - 0.10, sz + 0.74), (0.28, 0.20, 0.04), rot_z=0.25)  # lap book

    # Sculpted Bronze Standing 1950 Male Student (West side, letterman jacket, cuffed cords, one boot propped naturally on bench!)
    mx, my = sx - 0.58, sy - 0.06
    # Standing West leg + cuffed trousers + shoe
    b_bronze.rod((mx - 0.10, my, sz + 0.15), (mx - 0.09, my, sz + 0.56), 0.062, segs=14)
    b_bronze.rod((mx - 0.09, my, sz + 0.56), (mx - 0.08, my, sz + 0.96), 0.072, segs=14)
    b_bronze.sphere((mx - 0.10, my - 0.05, sz + 0.14), 0.058, scale_vec=(0.75, 1.55, 0.6))
    # Bent East leg with boot propped casually on the park bench seat!
    b_bronze.rod((mx + 0.07, my, sz + 0.94), (mx + 0.26, my + 0.05, sz + 0.86), 0.070, segs=14)
    b_bronze.sphere((mx + 0.26, my + 0.05, sz + 0.86), 0.068)  # bent knee
    b_bronze.rod((mx + 0.26, my + 0.05, sz + 0.86), (mx + 0.30, my + 0.10, sz + 0.56), 0.056, segs=14)
    b_bronze.sphere((mx + 0.33, my + 0.10, sz + 0.54), 0.055, scale_vec=(1.4, 0.75, 0.6))  # boot on bench
    # Pelvis, tapered waist, 1950s varsity letterman jacket torso, shawl collar & rounded shoulders
    b_bronze.sphere((mx, my, sz + 0.96), 0.155, scale_vec=(1.15, 0.82, 0.78))
    b_bronze.cyl((mx + 0.02, my, sz + 1.24), 0.145, 0.175, 0.44, segs=22)
    b_bronze.sphere((mx + 0.02, my, sz + 1.44), 0.17, scale_vec=(1.32, 0.78, 0.68))   # broad shoulders
    b_bronze.cyl((mx + 0.02, my, sz + 1.52), 0.10, 0.085, 0.07, segs=18)              # jacket shawl collar
    b_bronze.cyl((mx + 0.03, my, sz + 1.58), 0.055, 0.052, 0.10, segs=14)             # neck
    # Sculpted head turned East toward female classmate + 1950s side-parted hair
    b_bronze.sphere((mx + 0.04, my, sz + 1.71), 0.105, scale_vec=(0.94, 1.05, 1.15))
    b_bronze.sphere((mx + 0.03, my + 0.02, sz + 1.75), 0.102, scale_vec=(1.02, 1.08, 0.82))
    # Articulated arms: right forearm resting on raised knee, left arm relaxed with open gesturing hand (INT-3: matches slideshare_slide4.webp — zero square box!)
    b_bronze.rod((mx + 0.20, my, sz + 1.42), (mx + 0.28, my + 0.03, sz + 1.14), 0.048, segs=12)
    b_bronze.rod((mx + 0.28, my + 0.03, sz + 1.14), (mx + 0.36, my + 0.06, sz + 0.94), 0.038, segs=12)
    b_bronze.sphere((mx + 0.37, my + 0.06, sz + 0.92), 0.036, scale_vec=(1.1, 0.85, 0.9))
    b_bronze.rod((mx - 0.18, my, sz + 1.42), (mx - 0.25, my - 0.01, sz + 1.14), 0.046, segs=12)
    b_bronze.rod((mx - 0.25, my - 0.01, sz + 1.14), (mx - 0.16, my - 0.06, sz + 0.98), 0.036, segs=12)
    b_bronze.sphere((mx - 0.14, my - 0.07, sz + 0.96), 0.035, scale_vec=(0.95, 1.1, 0.85))  # sculpted open gesturing hand
    # Commemorative Bronze Pedestal Plaque in front of statue
    b_bench_st.box((sx, sy - 0.58, sz + 0.16), (0.76, 0.26, 0.12))
    b_gold.box((sx, sy - 0.58, sz + 0.225), (0.68, 0.20, 0.015))
    add_font("CL50_Statue_Plaque_Text", "THE WAY IT WAS - CLASS OF 1950", (sx, sy - 0.58, sz + 0.236), 0.036, mats["bronze_statue"], extrude=0.002)

    # --- E. Level 2 East & West Upper Concourse Study Galleries (ZERO empty floor space!) ---
    for gx, side_s in ((-25.6, -1), (8.2, 1)):
        for gy in (-1.2, 2.5, 6.2):
            # Student study tables + burgundy lounge chairs + bright native ceiling troffers
            b_oak.box((gx, gy, Z_L2_FL + 0.74), (2.20, 1.05, 0.05))
            for lx in (-0.95, 0.95):
                for ly in (-0.40, 0.40):
                    b_alum.box((gx + lx, gy + ly, Z_L2_FL + 0.37), (0.045, 0.045, 0.72))
            for chx in (-0.65, 0.65):
                for s_y in (-0.72, 0.72):
                    b_seat.box((gx + chx, gy + s_y, Z_L2_FL + 0.44), (0.46, 0.44, 0.05))
                    b_seat.box((gx + chx, gy + s_y + (0.19 if s_y > 0 else -0.19), Z_L2_FL + 0.70), (0.44, 0.05, 0.46))
            b_led_tr.box((gx, gy, Z_L2_CEIL - 0.03), (1.35, 0.62, 0.03))
    # North Level 2 Peirce-Connector hallway troffers
    b_led_tr.box((XC, 16.3, Z_L2_CEIL - 0.03), (1.60, 0.60, 0.03))

    for b in (b_tile, b_ceil, b_cmu, b_plaster, b_trim, b_red, b_ped, b_oak, b_seat,
              b_alum, b_bronze, b_bench_st, b_gold, b_led_lin, b_led_tr):
        b.finish()


# ---------------------------------------------------------------------------
# Assemble, Parent to AssetRoot, Set Metadata & Save
# ---------------------------------------------------------------------------
def main():
    mats = make_materials()
    build_exterior_shell(mats)
    build_level1_interior(mats)
    build_auditorium_224(mats)
    build_level2_concourse_and_statue(mats)

    bpy.context.view_layer.update()

    for ob in list(asset.all_objects):
        if ob is asset_root:
            continue
        ob.parent = asset_root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob["asset_id"] = "class_of_1950"

    asset["source_status"] = (
        "Second-pass exterior and complete walkable multi-level interior reconstruction; "
        "Purdue GIS FID 230, 2018 3DEP LiDAR (10.174 m main roof, 5.194 m lower wings), "
        "2023 Indiana GIO aerial, 2024 Purdue Road School plan, Purdue Libraries/e-Archives/Slideshare photography."
    )
    asset["official_feature"] = "CL50 / FID 230"
    asset["placement_origin_xy_m"] = list(PLACEMENT_ORIGIN_XY)
    asset["coordinate_frame"] = "local; master placement marker supplies XY origin"
    asset["height_m"] = Z_MAIN_COPING
    asset["auditorium_seat_count"] = 470

    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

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
